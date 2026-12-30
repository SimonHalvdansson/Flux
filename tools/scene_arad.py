"""Arad. The star fortress in the bend of the Mureș, and the town with the clock tower of its town hall on the far bank.

The camera hangs high over the river south-east of the fortress and looks north-west, 300 degrees and 25 down. The Mureș comes in
below, runs round the star on the right and behind it, and leaves on the left under the arches of the Traian bridge. From left to
right the far bank shows the bridge, the theatre (289), the dome of Saint Anthony, the town hall (301), the Red Church and the new
cathedral. Behind them the works, the villages and the plain, which is flat as far as Hungary.
"""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tan, tau
from random import Random

import numpy as np

from hillside import aim_camera

INCL = 25.
aim_camera(xyz(0.,-1.-focus*cos(radians(INCL)),focus*sin(radians(INCL))),INCL,480.)
sc['orbit_target'] = tuple(xyz(0.,-7.,.6))

import bpy
import backdrop as bd  # reads the camera above
from civic import arch, archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments
from mathutils.geometry import tessellate_polygon

zar = Random(1763)
APA = -.42                                               # the river, the land lies at 0
PICTAT = 62.                                             # from here on the distance is painted
ORIZONT = .391

# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Rampart','83a548','5f8238'), ('Rampart lit','98b556','769846'), ('Șanț','a3b962','82994e'), ('Gazon','7f9f48','5f8038'),
        ('Potecă','dcc79c','bfa677'), ('Pavaj','c9baa3','a99983'), ('Asfalt','8a857d','6e6961'), ('Nisip','e6d5ab','c9b283'), ('Pământ','94775a','71583f'),
        ('Galben','f0c768','d3a549'), ('Crem','f6e8cb','dfcba6'), ('Alb','f8f4ea','e5dccb'), ('Roz','ecb0a0','d39083'), ('Mentă','b7d6bd','93b89c'),
        ('Albastru','aac7d8','85a6bb'), ('Somon','f1bd97','d39a72'), ('Ocru','e3ab5c','c18a42'), ('Var','f3ede0','ddd2be'), ('Beton','d3ccc0','b3aa9d')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade,rand_ in (('Cărămidă','b9614a','8f4433',.075), ('Cărămidă umbră','a8583f','80402f',.075), ('Cărămidă roșie','ba4f38','8f3726',.06), ('Cărămidă fabrică','b4684c','8d4a35',.07),
                              ('Rustic','f3ecdc','ddd2bd',.12)):
    city_bond(surface(name,tone,.84,texture=(shade,(3.1,3.3,3.7),.014)),course=rand_)
for name,tone,shade in (('Piatră','e9dcc2','cdbc9b'), ('Piatră cheu','c3b69f','9d8f78')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.012)),True)
for name,tone,shade in (('Țiglă','cf6341','9d472d'), ('Țiglă veche','b0593f','83402e'), ('Țiglă deschisă','db7c50','b25938')):
    city_pantiles(name,tone,shade,rib=.12,course=.07)
    city_pantiles(name+' mică',tone,shade,rib=.066,course=.045)
city_bond(surface('Ardezie','66748a',.5,.1,('48566b',(1.4,1.6,2.3),.01)),course=.075)
surface('Tablă','a4b3bd',.42,.4,('7c8d99',(1.4,1.6,.7),.008))
surface('Aramă','79b09c',.48,.25,('528a75',(3.1,3.3,1.4),.01))
surface('Aur','f3c45e',.3,.7)
surface('Fier','39434a',.45,.35)
surface('Oțel','8fa7a4',.45,.3,('6f8886',(3.,3.,3.),.006))
surface('Lemn','a5764b',.68,texture=('765030',(3.,3.,2.2),.008))
surface('Primărie','fbf7ee',.8,texture=('ece5d7',(2.4,2.6,2.9),.008))
surface('Cadran','fff6de',.4,glow=.9)
surface('Bazin','53bccb',.07,texture=('7fd3da',(1.6,1.6,1.6),.005))
surface('Lampion','ffe0a4',.3,glow=4.6)
surface('Gard viu','4f7a35',.9,texture=('3a5e27',(9.,9.,9.),.03))
surface('Fân','d9bd6c',.95,texture=('b8994b',(7.,7.,9.),.02))
surface('Lan','ddb95c',.95,texture=('bf9640',(9.,3.,9.),.02))
surface('Porumb','8f8a4c',.95,texture=('6d7a3a',(6.,6.,6.),.015))
surface('Trifoi','5f8f43',.95,texture=('497537',(8.,8.,8.),.015))
surface('Siaj','8db8ae',.3)
surface('Spumă','f2f8f5',.42)
tigle = 'Țiglă','Țiglă veche','Țiglă deschisă','Țiglă'
geamuri = 'cool','smoke','cool','honey','curtain','cool','amber','smoke','cool','honey'


# --- Geometry ----------------------------------------------------------------------------
class Loc(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Loc) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Linie:
    """A smooth line through points (x, d). Offsets to its left are positive."""
    def __init__(self, points, n=8):
        q, out = [points[0],*points,points[-1]], []
        for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
            for t in (i/n for i in range(n)):
                out.append([.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)])
        self.p = np.array([*out,points[-1]],float)
        v = np.diff(self.p,axis=0)
        self.l = np.hypot(*v.T)
        self.e, self.s = v/self.l[:,None], np.concatenate(([0.],np.cumsum(self.l)))
        self.long = float(self.s[-1])

    def at(self, s, o=0.):
        """x, d and the bearing at s metres along the line and o metres to its left."""
        x, d = (float(np.interp(s,self.s,self.p[:,k])) for k in (0,1))
        a, b = (float(np.interp(s,.5*(self.s[1:]+self.s[:-1]),self.e[:,k])) for k in (0,1))
        n = hypot(a,b)
        return x-o*b/n, d+o*a/n, atan2(b,a)

    def near(self, x, d):
        """Offset to the left, and the distance along the line of its nearest point. Takes arrays."""
        q = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
        flat, o, s = q.reshape(-1,2), [], []
        for part in np.array_split(flat,max(1,len(flat)//4000)):
            r = part[:,None]-self.p[None,:-1]
            t = np.clip((r*self.e).sum(-1),0.,self.l)
            g = r-t[...,None]*self.e
            far = np.hypot(g[...,0],g[...,1])
            i, n = np.argmin(far,1), np.arange(len(part))
            o.append(far[n,i]*np.where(self.e[i,0]*r[n,i,1]-self.e[i,1]*r[n,i,0] < 0,-1.,1.))
            s.append(self.s[i]+t[n,i])
        o, s = (np.concatenate(v).reshape(q.shape[:-1]) for v in (o,s))
        return (float(o),float(s)) if o.ndim == 0 else (o,s)


def lin(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def decalat(pts, o):
    """Move every side of a counterclockwise outline outwards by o."""
    out, n = [], len(pts)
    for i in range(n):
        (a,b),(c,e),(f,g) = pts[i-1],pts[i],pts[(i+1)%n]
        u, v = (c-a,e-b), (f-c,g-e)
        p, q = hypot(*u), hypot(*v)
        u, v = (u[0]/p,u[1]/p), (v[0]/q,v[1]/q)
        k = o/(1+u[0]*v[0]+u[1]*v[1])
        out.append((c+(u[1]+v[1])*k,e-(u[0]+v[0])*k))
    return out


def val(p, pts, rows, skip=()):
    """Sweep a section round an outline. rows are (offset, height, finish), the finish covers the strip that ends there."""
    n = len(pts)
    rings_ = [[(x,d,z) for x,d in decalat(pts,o)] for o,z,_ in rows]
    for low,high,(_,_,m) in zip(rings_,rings_[1:],rows[1:]):
        p.add(low+high,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n) if i not in skip],m)


def rotund(pts, o, n=5):
    """The outline moved outwards by o, with an arc round every point that stands out."""
    out, k = [], len(pts)
    for i in range(k):
        (a,b),(c,e),(f,g) = pts[i-1],pts[i],pts[(i+1)%k]
        u, v = atan2(e-b,c-a)-pi/2, atan2(g-e,f-c)-pi/2
        t = (v-u+pi)%tau-pi
        if t > 0:
            out += [(c+o*cos(u+t*j/(n-1)),e+o*sin(u+t*j/(n-1))) for j in range(n)]
        else:
            out.append((c+o*cos(u+t/2)/cos(t/2),e+o*sin(u+t/2)/cos(t/2)))
    return out


def val_rotund(p, pts, rows):
    """The same for a rounded section, from the outside inwards."""
    rings_ = [[(x,d,z) for x,d in rotund(pts,o)] for o,z,_ in rows]
    n = len(rings_[0])
    for low,high,(_,_,m) in zip(rings_,rings_[1:],rows[1:]):
        for i in range(n):
            face = [low[i],low[(i+1)%n],high[(i+1)%n],high[i]]
            face = [q for q,r in zip(face,face[1:]+face[:1]) if hypot(q[0]-r[0],q[1]-r[1],q[2]-r[2]) > 1e-5]
            if len(face) > 2:
                p.face(face,m)


def placa(p, outline, z, m, holes=()):
    """A level floor with holes in it."""
    loops = [[Vector((x,d,0.)) for x,d in loop] for loop in (outline,*holes)]
    flat = [q for loop in loops for q in loop]
    fs = []
    for a,b,c in tessellate_polygon(loops):
        up_ = (flat[b]-flat[a]).cross(flat[c]-flat[a]).z > 0
        fs.append((a,b,c) if up_ else (a,c,b))
    p.add([(q.x,q.y,z) for q in flat],fs,m)


def inauntru(pts, x, d):
    """Whether points lie inside an outline. Takes arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    inside = np.zeros(np.broadcast(x,d).shape,bool)
    for (a,b),(c,e) in zip(pts,[*pts[1:],pts[0]]):
        with np.errstate(divide='ignore',invalid='ignore'):
            inside ^= ((b > d) != (e > d)) & (x < (c-a)*(d-b)/(e-b)+a)
    return inside


def teren(name, xs, ds, z, seen, mat, smooth=True):
    """Ground over a grid of lines, where seen(x, d) is true."""
    X, D = np.meshgrid(np.asarray(xs,float),np.asarray(ds,float),indexing='ij')
    Z = z(X,D)
    a, b = .5*(X[1:,1:]+X[:-1,:-1]), .5*(D[1:,1:]+D[:-1,:-1])
    i, j = np.nonzero(seen(a,b))
    n = X.shape[1]
    f = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, f = np.unique(f,return_inverse=True)
    vs = [tuple(xyz(*p)) for p in np.stack((X,D,Z),-1).reshape(-1,3)[used].tolist()]
    return mesh(name,vs,f.reshape(-1,4).tolist(),mat,smooth)


def banda(name, line, s0, s1, rows, m, z=lambda x,d: 0., step=.6):
    """Sweep a section of (offset, height) points along a line, from left to right."""
    n = max(2,round((s1-s0)/step))
    def vertex(i, j):
        o, h = rows[len(rows)-1-j]
        x, d, _ = line.at(s0+(s1-s0)*i/n,o)
        return xyz(x,d,z(x,d)+h)
    return grid_mesh(name,n,len(rows)-1,vertex,m)


# --- The lie of the land -------------------------------------------------------------------
oras = bd.City('Arad',1834,near=4.,far=92.,top=.408,level=0.,turn=.13,shrink=.42,cell=(7.2,6.),storey=.44,pitch=.33,street=.5,
               haze=(.02,.4),paint=PICTAT,start=5.)
lens = oras.lens
_d = np.linspace(-120.,130.,900)
_v = np.array([oras.base(float(d)) for d in _d])
_portee = np.array([lens.reach(float(d)) for d in _d])
vale = lambda d: np.interp(d,_d,_v)
in_cadru = lambda x, d, mas=3.: np.abs(x) < np.interp(d,_d,_portee)+mas

# The bank below the fortress, and the outer bank with the town. Both run upstream to downstream.
MAL = Linie([(-13.,-64.),(-9.8,-51.),(-6.,-41.8),(-1.,-36.2),(4.4,-32.),(8.9,-27.8),(12.1,-22.4),(13.1,-16.2),(11.6,-10.4),(7.6,-6.8),(1.4,-5.3),(-6.,-4.9),(-14.,-4.9),(-22.,-5.8),(-31.,-8.),(-46.,-13.)])
URB = Linie([(1.,-66.),(4.2,-52.),(8.4,-43.),(12.6,-36.8),(15.9,-30.2),(17.8,-23.2),(18.1,-16.2),(16.6,-9.4),(13.6,-4.4),(10.4,-1.7),(8.,-.75),(6.,-.6),(-2.,-.6),(-10.,-.6),(-17.,-.7),(-24.,-1.5),(-32.,-3.8),(-46.,-9.)])
CHEI = -16.6, 8.2                                        # the quay runs between these
grinduri = [(11.9,-13.4,1.6,.75,1.45,.3), (9.9,-25.4,2.1,.8,.95,.3), (3.,-34.4,2.2,.8,.7,.32), (9.4,-37.4,1.5,.55,.85,.26), (-12.5,-3.6,1.7,.4,.03,.26)]


def malul(x, d):
    """The ground on both sides of the river, and its bed."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    jos = [-3.,-1.2,-.4,.2,.8,1.8,3.4], [-1.9,-1.2,-.72,-.36,-.14,-.03,0.]
    z = np.maximum(np.interp(MAL.near(x,d)[0],*jos),np.interp(-URB.near(x,d)[0],*jos))
    for a,b,l,w,turn,h in grinduri:
        u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
        z = np.maximum(z,APA-.3+(.3+.5*h)*np.clip(1.25-(u/l)**2-(v/w)**2,0.,1.)**.6)
    return z+vale(d)


# --- The star ------------------------------------------------------------------------------
CX, CD, R = -.5, -17.4, 8.5
A0 = radians(98.)                                        # the bearing of the bastion that points at the town


def polar(r, a):
    return CX+r*cos(a), CD+r*sin(a)


def pe_ax(a, *points):
    """Points given as (distance along the bearing a, distance to its left), in shares of the radius."""
    return [(CX+R*(p*cos(a)-q*sin(a)),CD+R*(p*sin(a)+q*cos(a))) for p,q in points]


BASTIOANE = [A0+k*pi/3 for k in range(6)]
RAVELINE = [a+pi/6 for a in BASTIOANE]
POARTA = 2                                               # the ravelin before the main gate, at 248 degrees
zid = [q for a in BASTIOANE for q in pe_ax(a,(.565,-.155),(.665,-.155),(.655,-.25),(1.,0.),(.655,.25),(.665,.155),(.565,.155))]
sageti = [pe_ax(a,(.915,0.),(.865,-.15),(1.085,-.03) if k == POARTA else (1.09,0.),*(((1.085,.03),) if k == POARTA else ()),(.865,.15)) for k,a in enumerate(RAVELINE)]


def taie(p, q, r, s):
    """Where the lines pq and rs meet."""
    a, b, c, e = q[0]-p[0], q[1]-p[1], s[0]-r[0], s[1]-r[1]
    t = ((r[0]-p[0])*e-(r[1]-p[1])*c)/(a*e-b*c)
    return p[0]+a*t, p[1]+b*t


def contraescarpa(m, n):
    """The outer edge of the ditch: a star with twelve points, m metres off the bastions and n off the ravelins."""
    out = []
    for k in range(6):
        b = decalat(pe_ax(BASTIOANE[k],(.655,-.25),(1.,0.),(.655,.25)),m)
        s = decalat(pe_ax(RAVELINE[k],(.865,-.15),(1.09,0.),(.865,.15)),n)
        t = decalat(pe_ax(BASTIOANE[(k+1)%6],(.655,-.25),(1.,0.),(.655,.25)),m)
        out += [b[1],taie(b[1],b[2],s[1],s[0]),s[1],taie(s[1],s[2],t[1],t[0])]
    return out


SANT = contraescarpa(1.25,1.)
CURTE = [polar(R*.5655*.985-1.28+.62,a) for a in BASTIOANE]


def pe_drum(b, r, s):
    """A point r metres out from the middle on the bearing b, and s to its left."""
    x, d = polar(r,b)
    return x-s*sin(b), d+s*cos(b)


def gazonul(k):
    """The lawn of the square before bastion k, between the paths to the middles of two barracks."""
    a, latime = BASTIOANE[k], lambda i: {POARTA:.3, 5:.68}.get(i%6,.15)
    st, dr = latime(k), latime(k-1)
    return [pe_drum(a-pi/6,1.5,dr),pe_drum(a-pi/6,2.2,dr),polar(2.2/cos(pi/6),a),pe_drum(a+pi/6,2.2,-st),pe_drum(a+pi/6,1.5,-st)]


GAZOANE = [gazonul(k) for k in range(6)]
PIATA = [polar(1.47,a) for a in RAVELINE]                 # the pavement round the church


group('09  •  Mureșul și lunca')
w = bd._Graph(material('Fjord'))
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampa.elements[0].color, rampa.elements[1].color = color('2a5a45'),color('6b9c78')
w.bs.inputs['Roughness'].default_value = .1
w.nt.nodes['Bump'].inputs['Distance'].default_value = .03
teren('Mureș',np.arange(-48.,34.,.42),np.arange(-70.,8.,.42),
      lambda x,d: APA+.007*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.005*np.sin(2.9*x+2.3*d),
      lambda x,d: (MAL.near(x,d)[0] < .7)&(URB.near(x,d)[0] > -.7)&in_cadru(x,d,5.),'Fjord')
g = bd._Graph(surface('Luncă','8fac50',.9,texture=('6c8d3d',(1.3,1.5,1.7),.016)))
iarba = g.blend(g.node('MapRange',g.noise(.3,3.),.4,.68).outputs[0],g.bs.inputs['Base Color'].links[0].from_socket,color('9cb054'))
iarba = g.blend(g.node('MapRange',g.noise(3.4,2.),.5,.74).outputs[0],iarba,color('7f9f47'))
nisip = g.node('Attribute',attribute_name='Nisip').outputs['Fac']
g.set(g.bs.inputs['Base Color'],g.blend(nisip,iarba,g.blend(g.noise(1.7,3.),color('cdb78c'),color('efdfb8'))))
glacis = rotund(SANT,1.15)
lunca = teren('Continuous park',np.arange(-48.,42.,.42),np.arange(-66.,8.01,.42),malul,
              lambda x,d: ~inauntru(glacis,x,d)&in_cadru(x,d,4.)&~((x > CHEI[0]+.3)&(x < CHEI[1]-.3)&(d > -.9))&(malul(x,d)-vale(d) > -1.6),'Luncă')
co = np.empty(3*len(lunca.data.vertices),np.float32)
lunca.data.vertices.foreach_get('co',co)
co = co.reshape(-1,3)
x, d = C*co[:,0]-S*co[:,1], S*co[:,0]+C*co[:,1]
h = co[:,2]-vale(d)
o, s = MAL.near(x,d)
q, t = URB.near(x,d)
ondula = .5+.5*np.sin(.83*x+.4*d+1.7*np.sin(.31*x-.47*d))
plaja = lambda line,a,b,l: np.exp(-((line-a)/b)**4)*l
langa = lambda x,d: MAL.near(x,d)[1]
mult = np.maximum.reduce([plaja(s,langa(13.1,-17.),9.5,1.),plaja(s,langa(-17.5,-5.),5.5,1.),plaja(s,langa(1.,-34.8),5.,.8),plaja(s,langa(-9.,-49.),5.,.9),.5*ondula-.12])
mult = np.where(np.abs(o) < np.abs(q),mult,np.maximum(.62*ondula-.16,plaja(t,URB.near(9.4,-1.2)[1],2.2,.9)))
prund = np.zeros_like(x)
for a,b,l,w,turn,_ in grinduri:
    u, v = (x-a)*cos(turn)+(d-b)*sin(turn), (d-b)*cos(turn)-(x-a)*sin(turn)
    prund = np.maximum(prund,np.clip(2.6-(u/l)**2-(v/w)**2,0.,1.))
prag = -.06-.2*(1.-np.clip(mult,0.,1.))                    # how far down the grass comes
lunca.data.attributes.new('Nisip','FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(np.maximum(prund*(h < -.12),lin((prag-h)/.13)),np.float32))

group('10  •  Cetatea')
p = city_parts()
placa(p,SANT,-.5,'Șanț',[decalat(zid,.02),*(decalat(s,.02) for s in sageti)])
p.draw('Continuous park',0,0,0)
p = city_parts()
val_rotund(p,SANT,[(1.9,-.07,None),(1.1,.04,'Rampart'),(.5,.2,'Rampart'),(.42,.05,'Rampart lit'),(.07,.045,'Potecă')])
for s in sageti:
    e = -.1 if s is sageti[POARTA] else -.42
    val(p,s,[(-.05,.37,None),(-.1,.375,'Rampart')] if s is sageti[POARTA] else [(-.05,.37,None),(-.2,.5,'Rampart lit'),(-.38,.44,'Rampart'),(-.42,.34,'Rampart')])
    placa(p,decalat(s,e),.375 if s is sageti[POARTA] else .34,'Rampart')
val(p,zid,[(-.06,.65,None),(-.24,.84,'Rampart lit'),(-.46,.78,'Rampart lit'),(-.54,.64,'Rampart'),(-.82,.63,'Potecă')])
placa(p,decalat(zid,-.82),.63,'Rampart',[CURTE])
val(p,CURTE,[(0.,.63,None),(-.4,.3,'Rampart')])
placa(p,decalat(CURTE,-.4),.3,'Potecă',[*GAZOANE,PIATA])
placa(p,PIATA,.3,'Pavaj')
for g_ in GAZOANE:
    placa(p,g_,.3,'Gazon')
p.draw('Castle hill',0,0,0)
p = city_parts()
val(p,SANT,[(0.,.03,None),(-.03,-.52,'Cărămidă umbră')])
val(p,SANT,[(.07,.03,None),(.07,.08,'Piatră'),(-.02,.085,'Piatră'),(-.02,.03,'Piatră')])
for s in sageti:
    val(p,s,[(.06,-.52,None),(0.,.3,'Cărămidă'),(.035,.3,'Piatră'),(.035,.36,'Piatră'),(-.05,.37,'Piatră')])
val(p,zid,[(.1,-.52,None),(0.,.56,'Cărămidă'),(.045,.56,'Piatră'),(.045,.64,'Piatră'),(-.06,.65,'Piatră')])
p.draw('Cetate • ziduri',0,0,0)

# --- Buildings -----------------------------------------------------------------------------
def plat(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y, centred on u, from z up."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def geam(f, u, y, z, w, h, rama='Alb', m=None, arc=False, glaf=False):
    """A window in the front v = y, its sill at z."""
    m, e = m or zar.choice(geamuri), .15*w
    if arc:
        arch(f,u,y-.006,z-.5*e,w+2*e,h+1.5*e,w/2+e,rama,6)
        arch(f,u,y-.012,z,w,h,w/2,m,6)
    else:
        plat(f,u,y-.006,z-.5*e,w+2*e,h+1.5*e,rama)
        plat(f,u,y-.012,z,w,h,m)
    if glaf:
        f.block(u,y-.022,z-.7*e,w+3.4*e,.044,.6*e,rama)


def sir(w, n, margine=.12):
    """The middles of n bays across a front w wide."""
    return [(i+.5)/n*(w-2*margine)-w/2+margine for i in range(n)]


def fata(q, k, w, l):
    """The front k of a block, counted to the right, with its width and its plane."""
    return Loc(q,0,0,0,k*pi/2), (w,l)[k%2], -(l,w)[k%2]/2


def acoperis(q, w, l, h, r, m, forma='patru', o=.06, zid=None, y=0.):
    """A roof over the walls w x l, from the eaves at h up to h+r."""
    a, b = w/2+o, l/2+o
    q.block(0,y,h+.012,2*a,2*b,.04,'Alb')
    h += .032
    def rand(i, j, z):
        return [(-i,y-j,z),(i,y-j,z),(i,y+j,z),(-i,y+j,z)]
    if forma == 'patru':
        c = (max(.03,a-.85*b),.012) if a >= b else (.012,max(.03,b-.85*a))
        rings(q,[rand(a,b,h),rand(*c,h+r)],m)
    elif forma == 'mansardă':
        i, j = a-.13, b-.13
        c = (max(.03,i-.9*j),.012) if i >= j else (.012,max(.03,j-.9*i))
        rings(q,[rand(a,b,h),rand(i,j,h+.68*r),rand(*c,h+r)],m)
    elif forma == 'două':                                # the gables look left and right
        v = [(-a,y-b,h),(a,y-b,h),(a,y+b,h),(-a,y+b,h),(-a,y,h+r),(a,y,h+r)]
        q.add(v,[(0,1,5,4),(2,3,4,5)],m)
        q.add([(e*(w/2+.004),y+g,z) for e in (-1,1) for g,z in ((-l/2,h-.01),(l/2,h-.01),(0.,h+r-.05))],[(1,0,2),(3,4,5)],zid or 'Alb')
    else:                                                # 'fronton', the gables look to the front and back
        v = [(-a,y-b,h),(a,y-b,h),(a,y+b,h),(-a,y+b,h),(0,y-b,h+r),(0,y+b,h+r)]
        q.add(v,[(1,2,5,4),(3,0,4,5)],m)
        q.add([(g,y+e*(l/2+.004),z) for e in (-1,1) for g,z in ((-w/2,h-.01),(w/2,h-.01),(0.,h+r-.05))],[(0,1,2),(4,3,5)],zid or 'Alb')


def cos_(q, u, v, z0, z1, m='Cărămidă umbră', w=.09):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,m)
    q.block(u,v,z1+.012,w+.035,1.3*w+.035,.024,'Piatră')


def lucarna(q, u, y, z, w=.17, h=.17, m='Țiglă', zid='Alb', adanc=.3, glas=None):
    """A dormer whose front stands in the plane v = y, looking towards -v."""
    q.block(u,y+adanc/2,z+h/2,w,adanc,h,zid)
    plat(q,u,y-.006,z+.025,.62*w,.72*h,glas or zar.choice(geamuri))
    a = w/2+.025
    v = [(u-a,y-.03,z+h),(u+a,y-.03,z+h),(u+a,y+adanc,z+h),(u-a,y+adanc,z+h),(u,y-.03,z+h+.45*w),(u,y+adanc,z+h+.45*w)]
    q.add(v,[(1,2,5,4),(3,0,4,5),(0,1,4),(0,3,2,1)],m)


def casa(q, w, l, h, etaje, zid, m, forma='patru', r=.42, *, fete=(0,1,3), n=None, cosuri=1, lucarne=0, usa=True, soclu='Piatră', jos=.3):
    """A plastered house. jos is how far its walls reach into the ground."""
    pas = h/etaje
    q.block(0,0,(h-jos)/2,w,l,h+jos,zid)
    q.block(0,0,(.09-jos)/2,w+.03,l+.03,.09+jos,soclu)
    for k in fete:
        f, W, y = fata(q,k,w,l)
        us = sir(W,n if n and k == 0 else max(1,round(W/.36)))
        for e in range(etaje):
            for i,u in enumerate(us):
                if usa and k == 0 and e == 0 and i == len(us)//2:
                    plat(f,u,y-.018,0.,.2,.36,'Alb')
                    plat(f,u,y-.024,0.,.15,.32,'Lemn')
                else:
                    geam(f,u,y,e*pas+.3*pas,.13,.46*pas)
    acoperis(q,w,l,h,r,m,forma,zid=zid)
    for i in range(cosuri):
        cos_(q,(-.27,.3)[i%2]*w,(.12,-.1)[i%2]*l,h+.3*r,h+1.12*r)
    for u in sir(w,lucarne) if lucarne else ():
        lucarna(q,u,-l/2+.1,h+.06,m=m,zid=zid)


# --- The garrison ----------------------------------------------------------------------------
def biserica(q):
    """The church in the middle of the square: two towers with onion domes before a short nave."""
    q.block(0,.32,.5,1.04,1.96,1.04,'Crem')
    q.block(0,.32,.05,1.1,2.02,.14,'Piatră')
    lathe(q,0,1.3,[(-.02,.43),(.92,.43),(.93,.48),(.98,.48),(1.3,.06)],'Crem',10,pi/10)
    lathe(q,0,1.3,[(.985,.49),(1.34,.05)],'Țiglă mică',10,pi/10)
    acoperis(q,1.04,1.96,1.02,.62,'Țiglă mică','fronton',.05,'Crem',.32)
    for k,s in ((1,1),(3,-1)):                            # the long sides
        f = Loc(q,s*.52,.32,0,k*pi/2)
        for u in (-.72,-.24,.24,.72):
            geam(f,u,0.,.3,.17,.46,arc=True,m='curtain')
        for u in (-.96,-.48,0.,.48,.96):
            f.block(u,-.012,.54,.07,.024,.94,'Alb')
    q.block(0,-.86,.66,.56,.42,1.34,'Crem')
    f = Loc(q,0,-1.07,0)
    polygon(f,[(-.29,1.33),(.29,1.33),(.29,1.42),(.22,1.46),(.2,1.58),(.12,1.7),(0,1.75),(-.12,1.7),(-.2,1.58),(-.22,1.46),(-.29,1.42)],0.,.12,'Crem')
    archivolt(f,0,-.03,.28,.13,.13,.045,.03,'Piatră',8)
    arch(f,0,-.012,0.,.26,.41,.13,'Lemn',8)
    geam(f,0,0.,.68,.2,.42,arc=True,m='honey',glaf=True)
    for z,w in ((.56,.62),(1.32,.66)):
        q.block(0,-.88,z,w,.46,.045,'Alb')
    for s in (-1,1):
        t = Loc(q,s*.48,-.92,0)
        t.block(0,0,.94,.44,.44,1.92,'Crem')
        t.block(0,0,.05,.5,.5,.14,'Piatră')
        for z,w in ((.56,.49),(1.2,.51),(1.9,.55)):
            t.block(0,0,z,w,w,.05,'Alb')
        for k in range(4):
            f = Loc(t,0,0,0,k*pi/2)
            for u in (-.19,.19):
                f.block(u,-.226,.92,.07,.024,1.84,'Alb')
            geam(f,0,-.22,1.36,.15,.38,arc=True,m='smoke')
            geam(f,0,-.22,.74,.1,.26,m='smoke')
        lathe(t,0,0,[(1.92,.27),(1.96,.3),(2.02,.24),(2.09,.19),(2.18,.25),(2.29,.285),(2.4,.25),(2.5,.15),(2.58,.075),(2.65,.09),(2.72,.06),(2.79,.018),(2.98,.008)],'Aramă',12,pi/12)
        t.block(0,0,3.05,.02,.02,.2,'Aur')
        t.block(0,0,3.08,.11,.02,.02,'Aur')


def cazarma(q, L, W=.56, h=.76, m='Țiglă mică'):
    """Long yellow barracks with two storeys."""
    q.block(0,0,(h-.1)/2,L,W,h+.1,'Galben')
    q.block(0,0,.02,L+.03,W+.03,.14,'Piatră')
    q.block(0,0,.4,L+.025,W+.025,.03,'Alb')
    for k in range(4):
        f, w, y = fata(q,k,L,W)
        for u in sir(w,max(2,round(w/.225)),.06):
            geam(f,u,y,.17,.085,.16)
            geam(f,u,y,.5,.085,.16)
    acoperis(q,L,W,h,.32,m)
    f = Loc(q,0,-W/2,0)                                    # the middle steps forward under a gable
    f.block(0,0.,h/2,.52,.09,h,'Galben')
    polygon(f,[(-.31,h+.02),(.31,h+.02),(0,h+.2)],-.07,.2,'Alb')
    polygon(f,[(-.2,h+.045),(.2,h+.045),(0,h+.16)],-.078,.01,'Galben')
    archivolt(f,0,-.062,.2,.08,.08,.03,.02,'Piatră',6)
    arch(f,0,-.05,0.,.16,.28,.08,'Lemn',6)
    for u in (-.17,0.,.17):
        geam(f,u,-.045,.5,.085,.17)
    for s in (-1,1):
        for t in (.2,.36):
            lucarna(q,s*t*L,-W/2+.05,h+.05,.11,.1,m,'Galben',.2)
        cos_(q,s*.29*L,.03,h+.18,h+.42,w=.06)


def poarta(q):
    """The main gate, a vaulted passage through the curtain. Its front stands at v = 0."""
    q.block(0,.62,.34,1.5,1.24,1.76,'Galben')
    q.block(0,.62,-.1,1.56,1.3,.9,'Piatră')
    for k,y,z in ((0,0.,0.),(2,1.24,0.)):
        f = Loc(q,0,y,.3,k*pi/2)
        arch(f,0,-.045,0.,.44,.58,.22,'reveal',10)
        archivolt(f,0,-.07,.36,.22,.22,.07,.07,'Piatră',10)
        for s in (-1,1):
            f.block(s*.255,-.035,.18,.07,.07,.36,'Piatră')
            for u in (.42,.66):
                f.block(s*u,-.045,.42,.11,.09,.84,'Alb')
            geam(f,s*.54,0.,.3,.08,.24,m='honey')
        f.block(0,-.05,.88,1.6,.16,.1,'Alb')
        polygon(f,[(-.8,.93),(.8,.93),(0,1.26)],-.12,.2,'Alb')
        polygon(f,[(-.6,.965),(.6,.965),(0,1.2)],-.13,.012,'Galben')
        lathe(Loc(f,0,-.15,1.05,0),0,0,[(-.05,.03),(0,.07),(.05,.03)],'Aur',8)
    acoperis(q,1.5,1.24,1.22,.34,'Țiglă mică',y=.62)
    q.block(0,.62,1.62,.3,.3,.3,'Alb')
    for k in range(4):
        geam(Loc(q,0,.62,0,k*pi/2),0,-.15,1.55,.11,.17,arc=True,m='amber')
    lathe(q,0,.62,[(1.77,.22),(1.82,.23),(1.9,.17),(1.99,.16),(2.08,.07),(2.2,.012),(2.34,.008)],'Aramă',10)


def pod_de_piatra(q, a, b, za, zb, w=.44, arce=3, jos=-.55):
    """A stone bridge over the ditch, along u from a to b."""
    L = b-a
    z = lambda u: za+(zb-za)*(u-a)/L
    pas = L/arce
    for s in (-1,1):
        for i in range(arce):
            u0, r = a+(i+.5)*pas, .38*pas
            top = [(u0+r*cos(pi*j/8),min(.0,z(u0)-.14-r)+r*sin(pi*j/8)) for j in range(9)]
            out = [(a+i*pas,jos),(u0-r,jos),*top[::-1],(u0+r,jos),(a+(i+1)*pas,jos),(a+(i+1)*pas,z(a+(i+1)*pas)),(a+i*pas,z(a+i*pas))]
            # Pier and spandrel in strips, so that no face has a hollow.
            left, right = [(u0-r,jos)]+top[::-1][:5], top[:5][::-1]+[(u0+r,jos)]
            y = s*w/2
            for part, edge in ((left,a+i*pas),(right,a+(i+1)*pas)):
                for (p_,h_),(c_,e_) in zip(part,part[1:]):
                    lo, hi = (edge,h_), (edge,e_)
                    face = [(p_,y,h_),(c_,y,e_),(hi[0],y,hi[1]),(lo[0],y,lo[1])] if part is right else [(lo[0],y,lo[1]),(hi[0],y,hi[1]),(c_,y,e_),(p_,y,h_)]
                    q.face(face[::-s] if part is right else face[::s],'Piatră cheu')
            crown = top[4][1]
            face = [(a+i*pas,y,crown),(a+(i+1)*pas,y,crown),(a+(i+1)*pas,y,z(a+(i+1)*pas)),(a+i*pas,y,z(a+i*pas))]
            q.face(face[::-s],'Piatră cheu')
    for i in range(arce):                                 # the vaults from below, and the piers across
        u0, r = a+(i+.5)*pas, .38*pas
        top = [(u0+r*cos(pi*j/8),min(.0,z(u0)-.14-r)+r*sin(pi*j/8)) for j in range(9)]
        way = [(u0+r,jos),*top,(u0-r,jos)]
        for (p_,h_),(c_,e_) in zip(way,way[1:]):
            q.face([(p_,-w/2,h_),(p_,w/2,h_),(c_,w/2,e_),(c_,-w/2,e_)],'Piatră cheu')
    def banda_(y0, y1, up_, m):
        q.add([(u,y,z(u)+h) for h in (-.02,up_) for y in (y0,y1) for u in (a-.03,b+.03)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)
    banda_(-w/2+.05,w/2-.05,.012,'Pavaj')
    for s in (-1,1):
        banda_(min(s*(w/2-.05),s*(w/2+.02)),max(s*(w/2-.05),s*(w/2+.02)),.11,'Piatră')


def colturi(p, pts, sus, panta=.1, jos=-.5, pas=.133):
    """Cut stone at the corners that stand out, long and short in turn."""
    n = len(pts)
    for i in range(n):
        (a,b),(c,e),(f,g) = pts[i-1],pts[i],pts[(i+1)%n]
        u, v = (c-a,e-b), (f-c,g-e)
        lu, lv = hypot(*u), hypot(*v)
        u, v = (u[0]/lu,u[1]/lu), (v[0]/lv,v[1]/lv)
        if u[0]*v[1]-u[1]*v[0] < .2:
            continue
        rows = max(1,round((sus-jos)/pas))
        for j in range(rows):
            z0, z1 = jos+(sus-jos)*j/rows, jos+(sus-jos)*(j+1)/rows-.008
            def colt(z):
                o = panta*(sus-z)/(sus-jos)+.014
                k = o/(1+u[0]*v[0]+u[1]*v[1])
                return c+(u[1]+v[1])*k, e-(u[0]+v[0])*k
            (x0,y0), (x1,y1) = colt(z0), colt(z1)
            m, r = (.24,.13) if j%2 else (.13,.24)
            p.face([(x0-u[0]*m,y0-u[1]*m,z0),(x0,y0,z0),(x1,y1,z1),(x1-u[0]*m,y1-u[1]*m,z1)],'Piatră')
            p.face([(x0,y0,z0),(x0+v[0]*r,y0+v[1]*r,z0),(x1+v[0]*r,y1+v[1]*r,z1),(x1,y1,z1)],'Piatră')


def cazemate(p, pts, sus, z, pas, w=.075, h=.13, panta=.1, jos=-.52, skip=()):
    """Small vaulted openings in a battered wall, some of them lit at night."""
    n = len(pts)
    for i in range(n):
        if i in skip:
            continue
        (a,b),(c,e) = pts[i],pts[(i+1)%n]
        L = hypot(c-a,e-b)
        k = int((L-.34)/pas)
        u, m = ((c-a)/L,(e-b)/L), zar.choice(('honey','reveal'))
        for j in range(k):
            s = L/2+(j-(k-1)/2)*pas
            def pe_zid(t, q):
                o = panta*(sus-q)/(sus-jos)
                return a+u[0]*(s+t)+u[1]*(o+.007), b+u[1]*(s+t)-u[0]*(o+.007), q
            for e_,m_,lift in ((.022,'Piatră',0.),(0.,'honey' if (i+j)%3 == 0 else 'reveal',.004)):
                r = w/2+e_
                out = [pe_zid(-r,z-e_),pe_zid(r,z-e_)]+[pe_zid(r*cos(pi*t/5),z+h-w/2+r*sin(pi*t/5)) for t in range(6)]
                p.face([(x+u[1]*lift,y-u[0]*lift,q) for x,y,q in out],m_)


group('11  •  Garnizoana')
def spre(a, r, z=0., into=None):
    """Axes on the bearing a, r metres from the middle of the star, with the front looking outwards."""
    x, d = polar(r,a)
    return Loc(into if into is not None else p,x,d,z,a+pi/2)


p = city_parts()
biserica(Loc(p,CX,CD,.3,radians(-22.)))
p.draw('Biserica cetății',0,0,0)
p = city_parts()
for k,m in ((0,'Țiglă mică'),(1,'Țiglă deschisă mică'),(5,'Țiglă veche mică'),(4,'Țiglă mică')):
    cazarma(Loc(spre(RAVELINE[k],2.74,.3),0,0,0,pi),2.42,m=m)
q = spre(RAVELINE[3],2.72,.3)                             # low officers' lodgings on the side of the viewer
casa(Loc(q,0,0,0,pi),1.7,.5,.4,1,'Galben','Țiglă veche mică',r=.26,fete=(0,1,2,3),n=5,jos=.1)
for s in (-1,1):                                          # guardhouses beside the gate
    casa(Loc(spre(RAVELINE[2],2.74,.3),s*.92,0,0,pi),.62,.46,.4,1,'Galben','Țiglă mică',r=.24,fete=(0,1,2,3),jos=.1)
poarta(spre(RAVELINE[2],5.02))
p.draw('Cazărmile',0,0,0)
p = city_parts()
q = spre(RAVELINE[2],0.)
pod = Loc(q,0,0,0,-pi/2)                                   # u runs outwards from the gate
pod_de_piatra(pod,5.02,.915*R+.02,.3,.375)
varf = 1.09*R+1./sin(atan2(.15,.225))                     # the tip of the ditch on the axis of a ravelin
pod_de_piatra(pod,1.085*R-.04,varf+.06,.375,.13,arce=2)
pod.add([(u,v,z) for u,z in ((.915*R,.385),(1.085*R,.385)) for v in (-.17,.17)],[(0,2,3,1)],'Pavaj')
for u in (.95*R,1.05*R):
    for v in (-.26,.26):
        pod.block(u,v,.46,.1,.1,.2,'Piatră')
        lathe(pod,u,v,[(.56,.07),(.59,.07),(.66,.01)],'Piatră',6)
colturi(p,zid,.56)
for s in sageti:
    colturi(p,s,.3,.06)
cazemate(p,zid,.56,.06,.5,skip=[7*POARTA+6])
for s in sageti:
    cazemate(p,s,.3,-.12,.52,h=.12,panta=.06)
for k in (0,1,3,4,5):                                     # a small gate at the foot of every other curtain
    q = spre(RAVELINE[k],.5625*R+.1)
    q.block(0,.06,-.18,.44,.2,.66,'Piatră')
    arch(q,0,-.046,-.5,.24,.44,.12,'reveal',8)
    q.block(0,.02,.17,.52,.3,.05,'Piatră')
p.draw('Cetate • porți și poduri',0,0,0)

group('12  •  Primăria')
def ceas(f, u, y, z, r):
    """A clock face in the plane v = y."""
    for k,m,e in ((1.16,'Fier',0.),(1.,'Cadran',.006)):
        f.face([(u+k*r*cos(tau*i/20),y-e,z+k*r*sin(tau*i/20)) for i in range(20)],m)
    for i in range(12):
        a, l = tau*i/12, .2 if i%3 == 0 else .1
        c, e = cos(a), sin(a)
        f.face([(u+r*(q*c-t*e),y-.011,z+r*(q*e+t*c)) for q,t in ((.94-l,-.035),(.94,-.035),(.94,.035),(.94-l,.035))],'Fier')
    for a,l,t in ((2.2,.52,.055),(.62,.8,.04)):           # nine minutes past ten
        c, e = cos(a), sin(a)
        f.face([(u+r*(q*c-g*e),y-.015,z+r*(q*e+g*c)) for q,g in ((-.12,-t),(l,-t*.6),(l,t*.6),(-.12,t))],'Fier')


def balustrada(f, a, b, y, z, h=.15, m='Alb', pas=.085):
    f.block((a+b)/2,y,z+h-.014,b-a,.05,.028,m)
    f.block((a+b)/2,y,z+.01,b-a,.05,.02,m)
    n = max(1,round((b-a)/pas))
    for i in range(n+1):
        f.block(a+(b-a)*i/n,y,z+h/2,.024,.028,h-.03,m)


def coloana(f, u, y, z, h, r, m='Alb'):
    lathe(f,u,y,[(z,1.35*r),(z+.05*h,1.35*r),(z+.06*h,1.05*r),(z+.9*h,.86*r),(z+.92*h,1.15*r),(z+h,1.35*r)],m,8,pi/8)


def franc(q, u, v, w, l, h, r, m='Ardezie', top=.62):
    """A steep pavilion roof with a railing round its flat top."""
    a, b = w/2+.06, l/2+.06
    q.block(u,v,h+.02,2*a,2*b,.05,'Alb')
    c, e = a-.2*r/.6, b-.2*r/.6
    rings(q,[[(u-i,v-j,z),(u+i,v-j,z),(u+i,v+j,z),(u-i,v+j,z)] for i,j,z in ((a,b,h+.045),(a-.09,b-.09,h+.35*r),(c,e,h+r))],m)
    q.block(u,v,h+r+.012,2*c+.05,2*e+.05,.03,'Tablă')
    rings(q,[[(u-i,v-j,z),(u+i,v-j,z),(u+i,v+j,z),(u-i,v+j,z)] for i,j,z in ((c-.04,e-.04,h+r+.027),(max(.03,c-.8*e),.2*e,h+r+.17))],m)
    for i in (-1,1):
        for j in (-1,1):
            q.vertical(u+i*c,v+j*e,h+r,h+r+.2,.018,'Aur',.004,5)
    for s in (-1,1):
        q.block(u,v+s*e,h+r+.07,2*c,.012,.02,'Fier')
        q.block(u+s*c,v,h+r+.07,.012,2*e,.02,'Fier')
    n = max(2,round(2*c/.12))
    for i in range(n+1):
        q.block(u-c+2*c*i/n,v-e,h+r+.05,.012,.012,.07,'Fier')
    ov = Loc(q,u,v-b+.13,h)                                # a round window in the slope
    ov.block(0,.08,.27*r+.08,.26,.3,.24,'Alb')
    lathe(Loc(ov,0,0,0),0,.08,[(.27*r+.2,.13),(.27*r+.27,.07),(.27*r+.29,.01)],m,8,pi/8)
    ov.face([(.075*cos(tau*i/10),-.076,.27*r+.09+.075*sin(tau*i/10)) for i in range(10)],'honey')


def primaria(q):
    """The town hall, white under slate. Its main front stands at v = 0, the portico comes forward from it."""
    W, m = 7.3, 'Primărie'
    q.block(0,.75,.45,W,1.5,3.3,m)
    for s in (-1,1):
        q.block(s*3.,2.6,.45,1.3,2.4,3.3,m)                # the wings run back round the court
        acoperis(Loc(q,s*3.,2.6,0),1.3,2.4,2.1,.55,'Ardezie')
    acoperis(q,W-1.4,1.5,2.1,.62,'Ardezie','două',.05,m,.75)
    q.block(0,.73,.0,W+.04,1.54,1.36,'Rustic')
    for z,h,e in ((.7,.05,.07),(1.42,.035,.05),(2.06,.09,.1)):
        q.block(0,.75,z,W+e,1.5+e,h,'Alb')
    for s in (-1,1):                                       # between the middle and the pavilions
        us = [s*(1.27+.3*i) for i in range(4)]
        for u in us:
            geam(q,u,-.02,.2,.15,.36,arc=True,m='honey' if zar.random() < .4 else 'cool')
            geam(q,u,0.,.86,.14,.4,glaf=True)
            polygon(q,[(u-.12,1.31),(u+.12,1.31),(u,1.38)],-.04,.04,'Alb')
            geam(q,u,0.,1.55,.13,.32)
        for u in us[1::2]:
            lucarna(q,u-s*.15,.12,2.22,.2,.2,'Ardezie','Alb',.3)
        # the corner pavilions
        a = s*3.02
        q.block(a,.7,.55,1.38,1.86,3.5,m)
        q.block(a,.7,.0,1.42,1.9,1.36,'Rustic')
        for z,h,e in ((.7,.05,.07),(1.42,.035,.05),(2.27,.08,.1)):
            q.block(a,.7,z,1.38+e,1.86+e,h,'Alb')
        for k in (0,1 if s > 0 else 3):
            f = Loc(q,a,.7,0,k*pi/2)
            y = -.93 if k == 0 else -.69
            for u in ((-.36,0.,.36) if k == 0 else (-.55,0.,.55)):
                geam(f,u,y-.02,.2,.16,.36,arc=True)
                geam(f,u,y,.84,.16,.44,glaf=True,arc=u == 0.)
                geam(f,u,y,1.56,.14,.4)
            for u in ((-.62,-.18,.18,.62) if k == 0 else (-.82,-.28,.28,.82)):
                f.block(u,y-.018,1.48,.075,.036,1.5,'Alb')
        franc(q,a,.7,1.38,1.86,2.3,.78)
    # the middle with its portico, a balcony and a gable
    q.block(0,.62,.55,2.2,1.9,3.6,m)
    q.block(0,.62,.0,2.24,1.94,1.36,'Rustic')
    q.block(0,-.52,.02,2.1,.44,.1,'Piatră')
    q.block(0,-.72,0,2.3,.3,.08,'Piatră')
    q.block(0,-.52,.71,2.16,.46,.08,'Alb')
    for u in (-.96,-.34,.34,.96):
        coloana(q,u,-.64,.06,.61,.052)
        coloana(q,u,-.4,.79,.72,.045)
    for u in (-.65,0.,.65):
        arch(q,u,-.352,.05,.36,.56,.18,'reveal',8)
        archivolt(q,u,-.37,.42,.18,.18,.045,.03,'Alb',8)
        geam(q,u,-.33,.84,.26,.6,arc=True,m='honey')
        geam(q,u,-.33,1.72,.18,.36,m=('cool','honey','cool')[round(u/.65)+1])
    balustrada(q,-1.06,1.06,-.72,.75)
    for s in (-1,1):
        balustrada(Loc(q,s*1.06,-.54,0,pi/2),-.17,.17,0.,.75)
    q.block(0,.62,1.56,2.28,2.,.06,'Alb')
    q.block(0,.62,2.34,2.32,2.04,.1,'Alb')
    q.block(0,-.1,2.5,1.5,.44,.26,m)
    polygon(q,[(-.86,2.62),(.86,2.62),(0,2.98)],-.38,.3,'Alb')
    polygon(q,[(-.62,2.66),(.62,2.66),(0,2.92)],-.386,.01,m)
    lathe(Loc(q,0,-.4,2.76),0,0,[(-.075,.03),(0.,.075),(.075,.03)],'Aur',8)
    for s in (-1,1):
        q.block(s*1.0,-.22,2.46,.16,.16,.16,'Alb')
        lathe(q,s*1.0,-.22,[(2.54,.05),(2.6,.075),(2.68,.06),(2.72,.02),(2.78,.012)],'Alb',7)
    # the clock tower
    t = Loc(q,0,.72,0)
    w = 1.02
    t.block(0,0,2.9,w,w,1.95,m)
    for z,h,e in ((2.6,.04,.06),(3.0,.04,.06),(3.82,.08,.14)):
        t.block(0,0,z,w+e,w+e,h,'Alb')
    for k in range(4):
        f = Loc(t,0,0,0,k*pi/2)
        for u in (-.45,.45):
            f.block(u,-w/2-.014,3.16,.1,.028,1.3,'Alb')
        for u in (-.13,.13):
            geam(f,u,-w/2,2.66,.14,.28,arc=True,m='honey')
        ceas(f,0,-w/2-.012,3.41,.27)
        balustrada(f,-.46,.46,-.5,3.86,.14)
        f.block(-.5,-.5,3.96,.09,.09,.2,'Alb')
        lathe(f,-.5,-.5,[(4.06,.055),(4.1,.055),(4.32,.008)],'Alb',6)
        # the belfry
        geam(f,0,-.38,4.0,.26,.5,arc=True,m='amber')
        for u in (-.31,.31):
            coloana(f,u,-.4,3.9,.66,.04)
    t.block(0,0,4.24,.76,.76,.8,m)
    t.block(0,0,4.62,.92,.92,.07,'Alb')
    rings(t,[[(i*a,j*a,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a in ((4.655,.49),(4.72,.47),(4.86,.36),(5.06,.27),(5.3,.17),(5.42,.13))],'Ardezie')
    for k in range(4):
        lucarna(Loc(t,0,0,0,k*pi/2),0,-.41,4.72,.17,.16,'Ardezie','Alb',.2,'Cadran')
    t.block(0,0,5.44,.32,.32,.04,'Alb')
    lathe(t,0,0,[(5.46,.1),(5.62,.1),(5.63,.14),(5.67,.13),(5.74,.05),(5.82,.012)],'Aramă',8,pi/8)
    t.vertical(0,0,5.8,6.42,.012,'Fier',.008,5)


PX, PD = .72, 3.95                                        # the middle of the portico
TURN = .06                                               # the boulevard against the picture plane
p = city_parts()
primaria(Loc(p,PX,PD,-.02,TURN))
p.draw('Primăria',0,0,0)
steag = Loc(city_parts(),PX,PD,-.02,TURN).point(0,.72,6.4)


def tricolor(label, x, d, z, w, rot=0.):
    """Blue, yellow and red cloth."""
    return tricolour(label,x,d,z,w,['2b4f9e','f2c53d','cf3a35'],rot,vertical=True)


tricolor('Steag • Primăria',*steag,.62,.1)

group('13  •  Bulevardul')
def teatru(q):
    """The theatre of 1874: a portico with six columns before a plain, long house. Its front stands at v = 0."""
    q.block(0,2.3,.4,2.5,3.6,2.4,'Crem')
    q.block(0,2.3,-.1,2.56,3.66,.5,'Piatră')
    acoperis(q,2.5,3.6,1.58,.52,'Țiglă veche','fronton',.07,'Crem',2.3)
    q.block(0,3.3,1.1,2.2,1.3,2.2,'Crem')                  # the stage house
    acoperis(Loc(q,0,3.3,0),2.2,1.3,2.2,.34,'Tablă')
    for i in range(3):
        q.block(0,.12-.05*i,.05+.05*i-.1,2.5+.24*(2-i),.9-.1*i,.06,'Piatră')
    q.block(0,.14,.1,2.44,.74,.06,'Piatră')
    for i in range(6):
        coloana(q,-1.08+.432*i,-.1,.12,1.12,.075)
    q.block(0,.16,1.31,2.5,.68,.14,'Alb')
    q.block(0,.16,1.42,2.6,.76,.06,'Alb')
    polygon(q,[(-1.3,1.45),(1.3,1.45),(0,1.98)],-.2,.75,'Alb')
    polygon(q,[(-1.,1.5),(1.,1.5),(0,1.9)],-.21,.012,'Ocru')
    for u in (-.86,-.43,0.,.43,.86):
        geam(q,u,.5,.12 if abs(u) < .5 else .3,.2,.52 if abs(u) < .5 else .34,arc=True,m='honey')
        geam(q,u,.5,.88,.16,.24,m='honey')
    for s,k in ((1,1),(-1,3)):
        f = Loc(q,s*1.25,2.3,0,k*pi/2)
        for i in range(8):
            u = -1.54+.44*i
            geam(f,u,0.,.28,.2,.42,arc=True)
            geam(f,u,0.,.96,.16,.32)
            f.block(u-.22,-.015,.86,.07,.03,1.36,'Alb')
        f.block(0,-.02,.82,3.6,.04,.05,'Alb')


def ascutit(f, u, y, z, w, h, m, n=4):
    """A pointed pane, h to its tip."""
    r, side = h-.87*w, []
    for i in range(n+1):
        a = pi/3*i/n
        side.append((u+w/2-w*(1-cos(a)),z+r+w*sin(a)))
    f.face([(u-w/2,y,z),(u+w/2,y,z),*[(a,y,b) for a,b in side],*[(2*u-a,y,b) for a,b in side[-2::-1]]],m)


def biserica_rosie(q):
    """The Red Church: Gothic revival in brick, the sharp spire over the door. The tower's front stands at v = 0."""
    b, t = 'Cărămidă roșie', 'Piatră'
    q.block(0,1.75,.35,1.16,2.5,2.1,b)
    q.block(0,1.75,-.1,1.22,2.56,.44,t)
    acoperis(q,1.16,2.5,1.4,.98,'Ardezie','fronton',.06,b,1.75)
    lathe(q,0,3.,[(-.6,.5),(1.2,.5),(1.24,.54),(1.28,.54),(1.9,.02)],b,8,pi/8)
    for s,k in ((1,1),(-1,3)):
        f = Loc(q,s*.58,1.75,0,k*pi/2)
        for i in range(5):
            u = -.96+.48*i
            ascutit(f,u,-.006,.36,.25,.84,t)
            ascutit(f,u,-.012,.4,.18,.76,('curtain','honey','cool')[i%3])
        for i in range(6):
            u = -1.2+.48*i
            f.block(u,-.08,.42,.1,.18,1.3,b)
            f.add([(u+a,-.17+c,1.07+e) for e,cs in ((0.,(0.,.17)),(.18,(.15,.17))) for c in cs for a in (-.05,.05)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),t)
    q.block(0,.34,1.2,.72,.7,3.0,b)                         # the tower
    q.block(0,.34,-.1,.8,.78,.5,t)
    for z in (1.12,1.86,2.7):
        q.block(0,.34,z,.78,.76,.05,t)
    for k in range(4):
        f = Loc(q,0,.34,0,k*pi/2)
        f.block(-.36,-.36,.95,.11,.11,2.0,b)
        lathe(f,-.36,-.36,[(1.95,.085),(1.98,.085),(2.2,.01)],t,4,pi/4)
        ascutit(f,0,-.362,2.0,.3,.62,t)
        ascutit(f,0,-.37,2.04,.22,.54,'smoke')
        ascutit(f,0,-.362,1.24,.22,.5,t)
        ascutit(f,0,-.37,1.28,.15,.42,'honey')
        polygon(f,[(-.38,2.73),(.38,2.73),(0,3.32)],-.37,.05,b)
        for s in (-1,1):
            f.tube((s*.39,-.38,2.72),(0,-.38,3.34),.022,t,n=4)
        ceas(f,0,-.376,2.96,.1)
        lathe(f,-.36,-.36,[(2.72,.075),(3.0,.075),(3.02,.1),(3.4,.006)],t,6)
    ascutit(q,0,-.018,.0,.42,.86,t)
    ascutit(q,0,-.026,.0,.3,.7,'Lemn')
    polygon(q,[(-.3,.82),(.3,.82),(0,1.2)],-.05,.06,t)
    lathe(q,0,.34,[(2.76,.43),(3.2,.33),(4.75,.012),(4.95,.008)],'Ardezie',8,pi/8)
    q.block(0,.34,4.98,.018,.018,.2,'Aur')
    q.block(0,.34,5.0,.1,.018,.018,'Aur')


def cupola(q, u, v, z, r, m='Aramă', h=1., lanterna=True, n=12):
    lathe(q,u,v,[(z,1.06*r),(z+.05*r,1.1*r),(z+.12*r,r),(z+.4*h*r,.97*r),(z+.75*h*r,.8*r),(z+1.02*h*r,.52*r),(z+1.16*h*r,.24*r),(z+1.2*h*r,.17*r)],m,n)
    if lanterna:
        lathe(q,u,v,[(z+1.19*h*r,.16*r),(z+1.5*h*r,.16*r),(z+1.52*h*r,.22*r),(z+1.64*h*r,.16*r),(z+1.78*h*r,.04*r),(z+2.05*h*r,.015*r)],m,8)


def sfantul_anton(q):
    """The Catholic church on the boulevard, seen from the back: apse, crossing and a tall dome."""
    q.block(0,0,.4,1.7,2.6,2.6,'Crem')
    acoperis(q,1.7,2.6,1.7,.5,'Țiglă veche','fronton',.06,'Crem')
    q.block(0,0,.4,2.5,1.1,2.6,'Crem')
    acoperis(q,2.5,1.1,1.7,.36,'Țiglă veche','două',.06,'Crem')
    lathe(q,0,-1.3,[(-.5,.62),(1.3,.62),(1.34,.68),(1.4,.68),(1.72,.05)],'Crem',12)
    for a in (-1.,-.5,0.,.5,1.):
        geam(Loc(q,0,-1.3,0,a),0,-.61,.6,.16,.44,arc=True,m='honey')
    for s in (-1,1):
        geam(q,s*.98,-.55,.7,.24,.66,arc=True,m='curtain')
    lathe(q,0,0,[(1.6,.78),(2.05,.78),(2.08,.68),(2.72,.68),(2.75,.78),(2.82,.78)],'Alb',16)
    for i in range(12):
        geam(Loc(q,0,0,0,tau*i/12),0,-.672,2.16,.15,.42,arc=True,m='honey' if i%2 else 'curtain',rama='Crem')
    cupola(q,0,0,2.82,.74,'Aramă',1.05,n=16)
    for i in range(8):
        a = tau*i/8
        for z0,r0,z1,r1 in ((2.9,.745,3.25,.72),(3.25,.72,3.52,.6),(3.52,.6,3.72,.4)):
            q.tube((r0*cos(a),r0*sin(a),z0),(r1*cos(a),r1*sin(a),z1),.022,'Tablă',n=4)
    q.block(0,0,4.42,.02,.02,.2,'Aur')
    q.block(0,0,4.45,.1,.02,.02,'Aur')


def catedrala(q):
    """The new Orthodox cathedral: white, with a great cupola in the middle and smaller ones round it."""
    q.block(0,0,.5,2.6,3.,3.,'Var')
    q.block(0,0,2.03,2.7,3.1,.09,'Alb')
    q.block(0,0,.4,3.4,1.3,2.8,'Var')
    for s in (-1,1):
        lathe(q,s*1.7,0,[(-1.,.6),(1.7,.6),(1.74,.66),(1.8,.66),(2.2,.05)],'Var',12)
        t = Loc(q,s*.95,-1.35,0)
        t.block(0,0,1.,.82,.7,4.,'Var')
        for z in (1.3,2.96):
            t.block(0,0,z,.92,.8,.07,'Alb')
        lathe(t,0,0,[(3.,.3),(3.4,.3),(3.43,.36)],'Var',10)
        for k in range(4):
            geam(Loc(t,0,0,0,k*pi/2),0,-.355 if k%2 == 0 else -.415,2.1,.22,.6,arc=True,m='smoke')
        cupola(t,0,0,3.44,.34,'Tablă',1.15,False,10)
        t.block(0,0,4.0,.024,.024,.36,'Aur')
        t.block(0,0,4.04,.13,.024,.024,'Aur')
        lathe(q,s*.95,1.1,[(2.0,.3),(2.5,.3),(2.53,.36)],'Var',10)
        cupola(q,s*.95,1.1,2.54,.34,'Tablă',1.15,False,10)
    lathe(q,0,.1,[(2.,.86),(2.3,.86),(2.32,.74),(3.05,.74),(3.09,.84)],'Var',16)
    for i in range(12):
        geam(Loc(q,0,.1,0,tau*i/12),0,-.73,2.42,.14,.5,arc=True,m='honey',rama='Alb')
    cupola(q,0,.1,3.1,.8,'Tablă',1.12,False,16)
    q.block(0,.1,4.28,.03,.03,.6,'Aur')
    q.block(0,.1,4.36,.2,.03,.03,'Aur')
    arch(q,0,-1.506,0.,.8,1.5,.4,'honey',10)
    archivolt(q,0,-1.54,1.1,.4,.4,.08,.05,'Alb',10)


def fronton_curb(f, u, y, z, a, h, fel, zid, gr=.14):
    """The gable of a town palace: curved, stepped or round."""
    if fel == 'val':
        pts = [(-a,0.),(a,0.),(a,.12*h),(.82*a,.26*h),(.72*a,.55*h),(.45*a,.66*h),(.34*a,.9*h),(0,h),(-.34*a,.9*h),(-.45*a,.66*h),(-.72*a,.55*h),(-.82*a,.26*h),(-a,.12*h)]
    elif fel == 'arc':
        pts = [(-a,0.),(a,0.)]+[(a*cos(pi*i/10),.12*h+.88*h*sin(pi*i/10)) for i in range(11)]
    else:
        pts = [(-a,0.),(a,0.),(a,.3*h),(.7*a,.3*h),(.7*a,.62*h),(.36*a,.62*h),(.36*a,h),(-.36*a,h),(-.36*a,.62*h),(-.7*a,.62*h),(-.7*a,.3*h),(-a,.3*h)]
    polygon(f,[(u+1.07*p_,z+1.06*q_) for p_,q_ in pts],y+.012,gr,'Alb')
    polygon(f,[(u+.92*p_,z+.93*q_+.004) for p_,q_ in pts],y,gr,zid)
    f.face([(u+.15*a*cos(tau*i/10),y-.006,z+.46*h+.15*a*sin(tau*i/10)) for i in range(10)],'honey')


def palat(q, w, l, etaje, zid, m='Țiglă', *, fel='val', colt=0, forma='mansardă', r=.62, erker=(0.,), n=None, dachm='Aramă', lat=(1,3), parter=.62, et=.56, magazin=True):
    """A town palace of the years round 1900. Its front stands at v = 0."""
    h = parter+et*(etaje-1)+.08
    b = Loc(q,0,l/2,0)
    b.block(0,0,h/2-.6,w,l,h+1.2,zid)
    b.block(0,0,parter/2-.6,w+.03,l+.03,parter+1.16,'Piatră')
    for z,g,e in ((parter+.02,.05,.08),(h-.03,.09,.13)):
        b.block(0,0,z,w+e,l+e,g,'Alb')
    acoperis(b,w,l,h,r,m,forma,.05,zid)
    us = sir(w,n or max(3,round(w/.36)))
    for u in us:                                           # shops under arches, some with an awning
        if magazin:
            geam(q,u,-.015,.05,.24,.48,arc=True,m=zar.choice(('honey','amber','honey','cool')))
        else:
            geam(q,u,-.015,.16,.16,.34,arc=True)
    if magazin:
        c = zar.choice(('b8443a','3e7a63','d9a23e','35618f'))
        for u in us[::2]:
            q.add([(u-.15,-.02,.5),(u+.15,-.02,.5),(u+.16,-.24,.38),(u-.16,-.24,.38)],[(3,2,1,0),(0,1,2,3)],c)
    for e in range(1,etaje):
        z = parter+et*(e-1)+.12
        for u in us:
            if not any(abs(u-c) < .22 for c in erker):
                geam(q,u,0.,z,.15,.34,glaf=e == 1,arc=e == etaje-1 and fel == 'arc')
                if e == 1:
                    polygon(q,[(u-.12,z+.4),(u+.12,z+.4),(u,z+.46)],-.03,.03,'Alb')
    for k in lat:
        f = Loc(b,0,0,0,k*pi/2)
        for u in sir(l,max(2,round(l/.42))):
            for e in range(1,etaje):
                geam(f,u,-w/2,parter+et*(e-1)+.12,.15,.34)
            geam(f,u,-w/2-.015,.16,.15,.32)
    for c in erker:                                        # bay windows with a balcony on top
        z0, z1 = parter+.02, h-et+.02 if etaje > 3 else h-.1
        q.block(c,-.08,(z0+z1)/2,.42,.18,z1-z0,zid)
        q.block(c,-.08,z0,.5,.24,.05,'Alb')
        q.block(c,-.08,z1,.5,.24,.05,'Alb')
        for e in range(1,etaje if etaje <= 3 else etaje-1):
            for t in (-.1,.1):
                geam(q,c+t,-.17,parter+et*(e-1)+.13,.13,.34)
        if etaje > 3:
            balustrada(q,c-.23,c+.23,-.18,z1+.02,.12)
        if fel:
            fronton_curb(q,c,-.05,h+.02,.44,.62,fel,zid)
    for u in us:
        if forma == 'mansardă' and not any(abs(u-c) < .45 for c in erker) and (not colt or abs(u-colt*w/2) > .4):
            lucarna(q,u,.02,h+.08,.18,.2,m,'Alb',.24)
    for s in (-1,1):
        cos_(q,s*.3*w,.62*l,h+.5*r,h+1.25*r)
    if colt:                                               # a round corner turret under its own cupola
        x = colt*w/2
        lathe(q,x,.04,[(parter,.05),(parter+.12,.27),(h+.1,.27),(h+.13,.33),(h+.18,.33),(h+.18,.27),(h+.52,.27),(h+.54,.33),(h+.58,.33)],zid,12)
        for a in (-1.1,-.4,.3) if colt < 0 else (-.3,.4,1.1):
            t = Loc(q,x,.04,0,a)
            for e in range(1,etaje):
                geam(t,0,-.268,parter+et*(e-1)+.14,.11,.32)
            geam(t,0,-.268,h+.24,.1,.2,arc=True,m='honey')
        cupola(q,x,.04,h+.58,.29,dachm,1.25)


p = city_parts()
teatru(Loc(p,-6.75,1.75,0.,.95))
p.draw('Teatrul',0,0,0)
p = city_parts()
biserica_rosie(Loc(p,5.95,2.75,0.,TURN+.05))
p.draw('Biserica Roșie',0,0,0)
p = city_parts()
for x,d,w,l,e,ton,m,look in (
        (-4.55,1.5,1.9,1.5,3,'Galben','Țiglă',dict(fel='val',colt=1)),
        (8.35,1.35,2.2,1.6,3,'Roz','Țiglă veche',dict(fel='arc',erker=(-.1,),colt=-1)),
        (10.75,1.2,2.2,1.6,3,'Mentă','Ardezie',dict(fel='trepte')),
        (13.2,.8,2.1,1.5,3,'Var','Țiglă',dict(fel='val',colt=1)),
        (-11.1,1.5,2.2,1.6,3,'Somon','Țiglă',dict(fel='arc')),
        (-13.5,1.4,2.2,1.6,3,'Albastru','Ardezie',dict(fel='val',colt=-1)),
        (-16.,1.5,2.3,1.6,3,'Crem','Țiglă veche',dict(fel='trepte',erker=(-.5,.5)))):
    palat(Loc(p,x,d,0.,TURN+(.06 if x > 9 else 0.)),w,l,e,ton,m,**look)
p.draw('Palate',0,0,0)

group('14  •  Faleza')
S0, S1 = -3.4, 4.9                                       # the steps down to the water
FAL = -.6
C0, C1 = CHEI
sta = lambda x, d: float(malul(x,d))                      # the ground at a point
p = city_parts()
for a,b in ((C0,S0),(S1,C1)):
    p.block((a+b)/2,FAL+.2,-.62,b-a,.4,1.24,'Piatră cheu')
    p.block((a+b)/2,FAL+.17,.03,b-a,.46,.08,'Piatră')
p.block(C1-.2,.5,-.62,.4,2.,1.24,'Piatră cheu')
p.block(C1-.17,.46,.03,.46,1.66,.08,'Piatră')
p.block((S0+S1)/2,FAL+.16,-.624,S1-S0,.34,1.24,'Piatră')
for i in range(6):
    p.block((S0+S1)/2,FAL-.14-.3*i,-.06-.09*i-.6,S1-S0,.34,1.24,'Piatră')
for x in (S0,S1):
    p.block(x,FAL-.75,-.5,.24,2.2,1.24,'Piatră cheu')
    p.block(x,FAL-.75,.15,.3,2.26,.06,'Piatră')
    lathe(p,x,FAL-1.75,[(.18,.13),(.22,.15),(.26,.06),(.36,.16),(.42,.17),(.43,.13)],'Piatră',10)
p.draw('Cheu',0,0,0)

# The paving, all at one height: promenade, embankment road with the tram, and the square before the town hall.
DR0, DR1 = .3, 1.12
AX = PX+.06                                              # the axis of the square
peluze = [[(-3.05,1.45),(AX-.95,1.45),(AX-.7,1.7),(AX-.7,2.4),(AX-.95,2.72),(-3.05,2.72)],
          [(AX+.95,1.45),(4.35,1.45),(4.35,2.72),(AX+.95,2.72),(AX+.7,2.4),(AX+.7,1.7)]]
p = city_parts()
placa(p,[(C0,FAL+.33),(S0+.1,FAL+.33),(S0+.1,FAL+.02),(S1-.1,FAL+.02),(S1-.1,FAL+.33),(C1-.35,FAL+.33),(C1-.35,DR0),(C0,DR0)],0.,'Pavaj')
placa(p,[(C0,DR0),(C1+.05,DR0),(C1+.05,DR1),(C0,DR1)],0.,'Asfalt')
placa(p,[(C0,DR1),(C1+.05,DR1),(C1+.05,4.),(C0,4.)],0.,'Pavaj',peluze)
for q in peluze:
    placa(p,q,0.,'Gazon')
p.draw('Road bed',0,0,0)
teren('Road bed',np.linspace(C0,C1+.05,50),np.linspace(4.,8.,12),lambda x,d: vale(d)+0*x,lambda x,d: x < 99.,'Pavaj')

STR = Linie([(-47.,-8.),(-33.,-2.9),(-25.,-.6),(-20.5,.35),(-17.4,.71),(-14.,.71),(0.,.71),(8.,.71),(9.6,.55),(11.,.02),(13.3,-1.45),(15.9,-4.2),(18.5,-9.),(20.1,-16.),(19.9,-23.4),(18.1,-31.),(14.9,-37.9),(10.7,-44.),(6.4,-53.),(3.2,-68.)],6)
sC0, sC1 = STR.near(C0,.71)[1], STR.near(C1,.71)[1]
for a,b in ((0.,sC0+.02),(sC1-.02,STR.long)):
    banda('Road bed',STR,a,b,[(-.41,.014),(.41,.014)],'Asfalt',malul,.5)
    for o in (-.55,.55):
        banda('Road bed',STR,a,b,[(o-.13,.014),(o+.13,.014)],'Potecă',malul,.5)
for o in (-.21,.21):                                      # two tracks, four rails
    for t in (-.065,.065):
        banda('Șine',STR,6.,sC1+17.,[(o+t-.011,.0),(o+t-.011,.022),(o+t+.011,.022),(o+t+.011,.0)],'Fier',malul,.5)


def tramvai(p, s0, o, sens=1, n=3, m='c9382f', d2='f6ead0'):
    """A tram of short sections that follow the bend of the track. No lettering."""
    for i in range(n):
        x, d, t = STR.at(s0+.92*i,o)
        q = Loc(p,x,d,sta(x,d)+.022,t)
        q.block(0,0,.16,.88,.29,.2,m)
        q.block(0,0,.045,.6,.24,.07,'Fier')
        q.block(0,0,.335,.87,.28,.17,'smoke')
        q.block(0,0,.345,.885,.2,.12,'honey')
        q.block(0,0,.445,.89,.3,.07,d2)
        q.block(0,0,.25,.885,.3,.03,d2)
        q.block(0,0,.5,.5,.18,.05,'c8c4ba')
        for a in (-.42,-.17,.08,.33):
            for e in (-1,1):
                q.block(a,e*.141,.335,.045,.014,.17,d2)
        if i < n-1:
            q.block(.46,0,.28,.06,.23,.36,'Fier')
        for e in ((-1,) if i == 0 else (1,) if i == n-1 else ()):
            q.face([(e*.447,-e*.12,.26),(e*.447,e*.12,.26),(e*.45,e*.12,.42),(e*.45,-e*.12,.42)],'smoke')
            for v in (-.09,.09):
                q.block(e*.445,v,.14,.02,.045,.035,'Lampion')
        if i == n//2:
            for a,b in (((0,.52),(.11,.64)),((.11,.64),(0,.76))):
                q.tube((a[0],0,a[1]),(b[0],0,b[1]),.009,'Fier',n=4)
            q.tube((0,-.11,.76),(0,.11,.76),.009,'Fier',n=4)


p = city_parts()
tramvai(p,STR.near(2.6,.71)[1],-.21)
tramvai(p,STR.near(-13.2,.71)[1],.21,m='3f6f9e')
tramvai(p,STR.near(16.6,-5.2)[1],.21)
p.draw('Tramvaie',0,0,0)
p = city_parts()
for i in range(round((STR.long-6.-sC1-17.5)/.62)):        # the middle of the road where the tracks have ended
    a = sC1+17.5+.62*i
    q = [STR.at(a+e,o)[:2] for e,o in ((0.,-.014),(.3,-.014),(.3,.014),(0.,.014))]
    p.face([(x,d,sta(x,d)+.021) for x,d in q],'Alb')
p.draw('Marcaj',0,0,0)
for x,o,c,turn in ((-1.6,.21,'e9e6df',pi),(.4,-.21,'35557a',0.),(-7.4,-.21,'d9b04a',0.),(-9.7,.21,'a8322c',pi),(7.1,.21,'4c7a5a',pi),(-17.6,-.21,'e9e6df',0.),(13.4,-.21,'5d7f9e',0.),(18.9,.21,'d9d4c8',pi),(19.9,-.21,'b8443a',0.)):
    x, d, t = STR.at(STR.near(x,.71 if x < 9 else -1.5 if x < 14 else -10. if x < 19 else -20.)[1],o)
    saloon('Mașină',x,d,sta(x,d)+.02,.5,t+turn,c)


def felinar(p, x, d, z, h=.62, dublu=False, turn=0.):
    q = Loc(p,x,d,z,turn)
    q.vertical(0,0,-.04,.06,.03,'Fier',.024,6)
    q.vertical(0,0,.05,h,.013,'Fier',.01,5)
    for u in ((-.1,.1) if dublu else (0.,)):
        if u:
            q.tube((0,0,h-.08),(u,0,h-.02),.009,'Fier',n=4)
        lathe(q,u,0,[(h-.02,.02),(h+.01,.036),(h+.045,.036),(h+.07,.018)],'Lampion',7)
        lathe(q,u,0,[(h+.068,.04),(h+.1,.008)],'Fier',7)


def banca(p, x, d, z, turn):
    q = Loc(p,x,d,z,turn)
    q.block(0,0,.075,.34,.1,.018,'Lemn')
    q.block(0,.05,.14,.34,.016,.07,'Lemn')
    for u in (-.13,.13):
        q.block(u,0,.035,.022,.09,.07,'Fier')


def balustru(p, x0, x1, d, z=.07, h=.17, pas=.2):
    """An iron railing along the edge of the quay."""
    n = max(1,round((x1-x0)/pas))
    for i in range(n+1):
        p.block(x0+(x1-x0)*i/n,d,z+h/2,.016,.016,h,'Fier')
    for w,r in ((h,.013),(.55*h,.007)):
        p.block((x0+x1)/2,d,z+w,x1-x0,2*r,2*r,'Fier')


POM_CHEI = [x for x in np.arange(C0+.7,S0-.2,1.12)]+[x for x in np.arange(S1+.55,C1-.3,1.05)]
POM_CHEI = [float(x) for x in POM_CHEI if abs(x+6.3) > .55 and abs(x+14.8) > .8]
p = city_parts()
balustru(p,C0+.1,-15.35,FAL+.05)
balustru(p,-14.25,-6.65,FAL+.05)
balustru(p,-5.95,S0-.16,FAL+.05)
balustru(p,S1+.16,C1-.1,FAL+.05)
for x in POM_CHEI:
    felinar(p,x+.54,-.14,0.,.66)
    if zar.random() < .7:
        banca(p,x+.28,-.02,0.,0.)
for x in (S0+.05,S1-.05,-1.4,2.9):
    felinar(p,x,.16,0.,.74,True)
for q in peluze:                                          # clipped hedges, and beds of roses in the lawns
    for (a,b),(c,e) in zip(q,q[1:]+q[:1]):
        L, t = hypot(c-a,e-b), atan2(e-b,c-a)
        Loc(p,(a+c)/2-.06*sin(t),(b+e)/2+.06*cos(t),0.,t).block(0,0,.04,L-.12,.07,.09,'Gard viu')
    m = sum(a for a,_ in q)/len(q)+(.12 if q is peluze[0] else -.12)*-1.
    for t,c in ((0.,'c8423f'),(.28,'f0c04a'),(-.28,'d9698a')):
        f = Loc(p,m,2.02+t*.9,.0)
        rings(f,[[(a*w*cos(tau*i/14),b*w*sin(tau*i/14),z) for i in range(14)] for w,z in ((1.,0.),(1.,.03),(.8,.06),(.3,.07)) for a,b in ((.62,.09),)],c)
f = Loc(p,AX,2.05,0.)                                     # the fountain
lathe(f,0,0,[(-.02,.52),(.1,.52),(.12,.55),(.15,.55),(.15,.47),(.09,.46)],'Piatră',20)
lathe(f,0,0,[(.09,.462),(.112,.462)],'Bazin',20)
lathe(f,0,0,[(.09,.09),(.3,.06),(.32,.1),(.36,.23),(.4,.25),(.4,.21),(.37,.2)],'Piatră',12)
lathe(f,0,0,[(.37,.2),(.385,.2)],'Bazin',12)
lathe(f,0,0,[(.38,.05),(.5,.035),(.53,.07),(.56,.08),(.6,.02)],'Piatră',8)
for x,d,t in ((-2.5,1.28,0.),(-1.2,1.28,0.),(2.6,1.28,0.),(3.7,1.28,0.),(-1.9,2.88,pi),(3.2,2.88,pi)):
    banca(p,x,d,0.,t)
p.draw('Faleza • mobilier',0,0,0)

group('15  •  Podurile')
def bara(q, a, b, r, m='Oțel', n=4):
    q.tube(a,b,r,m,n=n)


def podul_traian(q, L, w=.86, deschideri=3, z0=.3, h=1.02):
    """Three bowstring trusses of riveted steel on stone piers. u runs from bank to bank."""
    span, n = L/deschideri, 8
    q.block(L/2,0,z0-.05,L,w-.06,.09,'Oțel')
    q.block(L/2,0,z0,L+.6,w-.34,.03,'Asfalt')
    for s in (-1,1):
        q.block(L/2,s*(w/2+.13),z0-.01,L,.2,.03,'Beton')
        q.block(L/2,s*(w/2+.22),z0+.15,L,.014,.016,'Oțel')
        for i in range(round(L/.3)+1):
            q.block(i*L/round(L/.3),s*(w/2+.22),z0+.07,.014,.014,.15,'Oțel')
    for k in range(deschideri+1):                          # the piers, pointed against the current
        u, half = k*span, .17 if 0 < k < deschideri else .3
        out = [(u-half,-.62),(u,-.62-half),(u+half,-.62),(u+half,.62),(u,.62+half),(u-half,.62)]
        rings(q,[[(u+(a-u)*e,b*e,z) for a,b in out] for z,e in ((-1.4,1.12),(APA+.1,1.04),(z0-.18,.96),(z0-.17,1.08),(z0-.09,1.08))],'Piatră cheu')
    for k in range(deschideri):
        a = k*span+.07
        l = span-.14
        sus = [(a+l*i/n,z0+.06+h*(1-(2*i/n-1)**2)**.8) for i in range(n+1)]
        for s in (-1,1):
            v = s*w/2
            q.block(a+l/2,v,z0+.03,l,.07,.1,'Oțel')
            for (u0,z),(u1,y) in zip(sus,sus[1:]):
                bara(q,(u0,v,z),(u1,v,y),.034,n=5)
            for i in range(1,n):
                bara(q,(sus[i][0],v,z0+.06),(sus[i][0],v,sus[i][1]),.017)
            for i in range(1,n-1):
                (u0,z),(u1,y) = sus[i],sus[i+1]
                bara(q,(u0,v+.004*s,z0+.06),(u1,v+.004*s,y),.011)
                bara(q,(u0,v-.004*s,z),(u1,v-.004*s,z0+.06),.011)
        for i in range(2,n-1):
            bara(q,(sus[i][0],-w/2,sus[i][1]),(sus[i][0],w/2,sus[i][1]),.02)
        for i in range(2,n-2):
            for s in (-1,1):
                bara(q,(sus[i][0],-s*w/2,sus[i][1]+.003*s),(sus[i+1][0],s*w/2,sus[i+1][1]+.003*s),.01)


P0, P1 = (-15.05,.02), (-21.3,-7.1)
p = city_parts()
TR = Loc(p,*P0,0.,atan2(P1[1]-P0[1],P1[0]-P0[0]))
TRL = hypot(P1[0]-P0[0],P1[1]-P0[1])
podul_traian(TR,TRL)
for u0,u1 in ((-.95,0.),(TRL,TRL+1.6)):                   # the ramps
    za, zb = (.03,.315) if u1 <= 0 else (.315,.02)
    for v0,v1,m in ((-.26,.26,'Asfalt'),(-.62,-.26,'Beton'),(.26,.62,'Beton')):
        TR.add([(u0,v0,za),(u1,v0,zb),(u1,v1,zb),(u0,v1,za)],[(0,1,2,3)],m)
    for s in (-1,1):
        TR.add([(u0,s*.63,-.3),(u1,s*.63,-.3),(u1,s*.63,zb+.05),(u0,s*.63,za+.05)],[(0,1,2,3)[::-s]],'Piatră cheu')
p.draw('Podul Traian',0,0,0)
x, d, _ = (*TR.point(TRL+1.5,0)[:2],0)
sosea = Linie([(x,d),(x-1.1,d-1.6),(x-1.7,d-4.2),(x-1.4,d-7.6),(x+.3,d-12.),(x+1.2,d-18.),(x-.3,d-25.),(x-3.,d-32.)],6)
banda('Road bed',sosea,0.,sosea.long,[(-.4,.016),(.4,.016)],'Asfalt',malul,.5)


def pasarela(q, L, w=.4, h=1.55):
    """The footbridge to the swimming park: two portals, two cables and a slim, cambered deck."""
    cale = lambda u: .07+.36*max(0.,4*u/L*(1-u/L))
    a, b, n = .16*L, .84*L, 16
    for i in range(n):
        u0, u1 = L*i/n, L*(i+1)/n
        za, zb = cale(u0), cale(u1)
        q.add([(u,v,z+e) for e in (-.05,0.) for v in (-w/2,w/2) for u,z in ((u0,za),(u1,zb))],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Lemn')
        for s in (-1,1):
            q.tube((u0,s*w/2,za+.2),(u1,s*w/2,zb+.2),.011,'Alb',n=4)
            q.tube((u0,s*w/2,za-.03),(u1,s*w/2,zb-.03),.026,'Oțel',n=4)
            q.block(u0,s*w/2,za+.09,.014,.014,.2,'Alb')
    for u in (a,b):
        for s in (-1,1):
            q.tube((u,s*(w/2+.13),-1.1),(u,s*(w/2+.05),cale(u)+h),.042,'Alb',.03,6)
            q.block(u,s*(w/2+.12),-.62,.3,.24,.9,'Piatră cheu')
        for z in (cale(u)-.07,cale(u)+.62*h,cale(u)+h-.05):
            q.tube((u,-w/2-.09,z),(u,w/2+.09,z),.024,'Alb',n=5)
    for s in (-1,1):
        v, sus = s*(w/2+.055), lambda u: cale(a)+h
        def cablu(u):
            if a <= u <= b:
                t = (2*u-a-b)/(b-a)
                return cale(L/2)+.24+(cale(a)+h-cale(L/2)-.24)*t*t
            t = (u+.35)/(a+.35) if u < a else (L+.35-u)/(L+.35-b)
            return .02+(cale(a)+h-.02)*t
        us = [-.35,a/2,*[a+(b-a)*i/14 for i in range(15)],(b+L)/2,L+.35]
        for u0,u1 in zip(us,us[1:]):
            q.tube((u0,v,cablu(u0)),(u1,v,cablu(u1)),.015,'Oțel',n=4)
        for u in us[1:-1]:
            if u not in (a,b) and 0 < u < L:
                q.tube((u,v,cablu(u)),(u,v,cale(u)),.006,'Oțel',n=3)


PA0, PA1 = (-6.3,-.62), (-7.15,-5.35)
p = city_parts()
PA = Loc(p,*PA0,0.,atan2(PA1[1]-PA0[1],PA1[0]-PA0[0]))
PAL = hypot(PA1[0]-PA0[0],PA1[1]-PA0[1])
pasarela(PA,PAL)
p.draw('Pasarela ștrandului',0,0,0)

group('16  •  Ștrandul')
p = city_parts()
SP = Loc(p,-16.4,-10.1,0.,.1)                              # u along the river, v towards it


def cadru(w, l, r=0., n=6):
    """A rectangle with round corners, counterclockwise."""
    if not r:
        return [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]
    return [(i*(w/2-r)+r*cos(a+pi/2*k/n),j*(l/2-r)+r*sin(a+pi/2*k/n)) for i,j,a in ((1,-1,-pi/2),(1,1,0.),(-1,1,pi/2),(-1,-1,pi)) for k in range(n+1)]


def bazin(q, forma, margine, lat=.12):
    """A pool in a low deck. forma is its outline, margine how far the paving reaches."""
    out, val_, n = decalat(forma,margine), decalat(forma,lat), len(forma)
    placa(q,out,.07,'Pavaj',[val_])
    for (a,b),(c,e),za,zb,m in [(u,v,-.05,.07,'Piatră') for u,v in zip(out,out[1:]+out[:1])]:
        q.face([(a,b,za),(c,e,za),(c,e,zb),(a,b,zb)],m)
    for lo,hi,za,zb,m in ((val_,val_,.06,.085,'Alb'),(val_,forma,.085,.085,'Alb'),(forma,forma,.085,.0,'Bazin')):
        q.add([(*u,za) for u in lo]+[(*u,zb) for u in hi],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    q.face([(*u,.035) for u in forma],'Bazin')


b1 = Loc(SP,-.5,.7)
bazin(b1,cadru(6.2,2.2),.5)
for i in range(1,6):                                      # lane ropes and starting blocks
    v = -1.1+2.2*i/6
    for j in range(20):
        b1.tube((-3.05+.305*j,v,.043),(-2.75+.305*j,v,.043),.014,('c93d35','f4f1e8')[j%2],n=4)
for i in range(6):
    b1.block(-3.32,-.92+2.2*i/6,.13,.16,.17,.12,'Alb')
    b1.block(-3.32,-.92+2.2*i/6,.2,.2,.19,.02,'3f7fb5')
b2 = Loc(SP,4.55,.75)
bazin(b2,[(1.0*cos(tau*i/28),1.0*sin(tau*i/28)) for i in range(28)],.42)
lathe(b2,0,0,[(.0,.05),(.5,.05),(.52,.36),(.56,.42),(.66,.36),(.74,.12)],'d8493c',14)
for i in range(6):
    lathe(b2,.3*cos(i),.3*sin(i),[(.6+.02*(i%2),.05),(.69-.02*(i%2),.03)],'f4f1e8',7)
b3 = Loc(SP,-3.6,-2.45)
bazin(b3,cadru(2.9,1.5,.5),.42)
b3.block(-2.5,-.15,.66,.5,.5,.06,'Lemn')                  # the tower of the slides
for i in (-1,1):
    for j in (-1,1):
        b3.vertical(-2.5+.21*i,-.15+.21*j,-.05,1.32,.026,'Alb',n=5)
b3.block(-2.5,-.15,1.3,.56,.56,.05,'Lemn')
rings(b3,[[(-2.5+i*e,-.15+j*e,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,e in ((1.72,.36),(1.95,.02))],'d8493c')
for i in (-1,1):
    for j in (-1,1):
        b3.vertical(-2.5+.24*i,-.15+.24*j,1.3,1.72,.015,'Alb',n=4)
for i in range(9):                                        # the stairs up
    b3.block(-2.92-.075*(8-i),-.15,.09+.145*i,.09,.3,.03,'Lemn')
for m,puncte in (('f0b93c',((-2.2,-.05,1.36),(-1.7,.25,1.22),(-1.35,.75,1.05),(-1.75,1.15,.88),(-2.3,.95,.72),(-2.25,.5,.56),(-1.7,.3,.4),(-1.15,.25,.22),(-.85,.22,.08))),
                 ('3f8cc4',((-2.2,-.25,1.36),(-1.7,-.6,1.2),(-1.2,-1.,1.0),(-.75,-1.05,.8),(-.45,-.8,.58),(-.42,-.5,.36),(-.4,-.3,.2),(-.38,-.1,.08)))):
    way = Linie([(a,b) for a,b,_ in puncte],3)
    hs = np.interp(np.linspace(0,len(puncte)-1,len(way.p)),range(len(puncte)),[c for *_,c in puncte])
    for (a,b),(c,e),z0,z1 in zip(way.p,way.p[1:],hs,hs[1:]):
        b3.tube((a,b,z0),(c,e,z1),.105,m,n=8)
# Changing cabins, the buffet, and the entrance beside the footbridge.
for i in range(13):
    c = Loc(SP,-1.3+.46*i,-3.75)
    c.block(0,0,.24,.44,.4,.56,('f6efe0','9cc7cf','f3d58c','f6efe0','e7a08c')[i%5])
    c.block(0,-.205,.2,.18,.012,.38,'Lemn')
    c.add([(-.226,-.3,.5),(.226,-.3,.5),(.226,.25,.62),(-.226,.25,.62),(-.226,-.3,.53),(.226,-.3,.53),(.226,.25,.65),(-.226,.25,.65)],((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),'Alb' if i%2 else 'c8584a')
bf = Loc(SP,2.3,-2.2)
bf.block(0,0,.32,1.9,.9,.7,'Alb')
acoperis(bf,2.1,1.2,.66,.42,'Țiglă deschisă mică',o=.12)
for u in (-.72,-.24,.24,.72):
    geam(bf,u,-.45,.1,.36,.42,m='honey')
for u in (-1.08,-.36,.36,1.08):
    bf.vertical(u,-.62,-.05,.68,.02,'Alb',n=5)
bf.block(0,-1.0,.03,2.6,.9,.08,'Beton')
umbrele = [(-3.6+.62*i,2.42) for i in range(12) if i not in (3,8)]+[(1.7+.52*i,-3.05) for i in range(3)]+[(-5.6,1.6),(-5.7,.5),(-5.5,-.7),(6.35,-.7),(6.5,.6),(6.2,1.9),(2.95,-.5),(3.2,2.2)]
c = ('d8493c','f4f1e8','f0b93c','3f8cc4','6aa85a','e88a4a')
for i,(u,v) in enumerate(umbrele):
    f = Loc(SP,u+.05*sin(7*i),v+.07*cos(5*i))
    f.vertical(0,0,-.02,.42,.011,'Alb',n=4)
    for k in range(8):
        a, b = tau*k/8, tau*(k+1)/8
        f.add([(.27*cos(a),.27*sin(a),.36),(.27*cos(b),.27*sin(b),.36),(0,0,.46)],[(0,1,2),(2,1,0)],c[i%6] if k%2 else c[(i+1)%6] if i%3 == 0 else 'f4f1e8')
    for k in range(2):
        a = Loc(f,.2-.4*k,-.2,0,.2*sin(3*i+k))
        a.block(0,0,.05,.12,.3,.02,('f4f1e8','6fb1c9','f0c867')[(i+k)%3])
        a.add([(-.06,.14,.05),(.06,.14,.05),(.06,.24,.13),(-.06,.24,.13)],[(0,1,2,3),(3,2,1,0)],('f4f1e8','6fb1c9','f0c867')[(i+k)%3])
        if (i+k)%2:                                        # somebody in the sun
            a.tube((0,-.12,.075),(0,.07,.08),.024,'c98d62',.03,5)
            lathe(a,0,.12,[(.06,.02),(.09,.028),(.115,.012)],'4a352a',6)
for u,v,m in ((-1.9,1.25,'49342a'),(.6,.35,'d8493c'),(1.6,1.6,'f4f1e8'),(-2.6,.1,'49342a'),(-.2,1.05,'3f8cc4'),(4.0,.9,'c9a279'),(5.1,.3,'49342a'),(4.9,1.3,'d8493c'),(-3.4,-2.5,'49342a'),(-2.9,-2.2,'c9a279')):
    f = Loc(SP,u,v)                                        # swimmers
    lathe(f,0,0,[(.02,.03),(.06,.036),(.085,.014)],m,7)
    f.tube((-.05,.02,.04),(-.17,.04,.035),.026,'c98d62',.018,5)
    f.tube((.02,-.03,.045),(.1,-.07,.045),.012,'c98d62',n=4)
p.draw('Ștrandul',0,0,0)
alee = Linie([(-7.15,-5.5),(-7.75,-6.05),(-9.2,-6.35),(-10.6,-6.9),(-11.5,-8.),(-12.4,-11.4),(-14.4,-14.6),(-18.2,-15.6),(-22.8,-14.8)],8)
banda('Road bed',alee,0.,alee.long,[(-.2,.02),(.2,.02)],'Potecă',malul,.35)

group('17  •  Subcetate')
drum = Linie([polar(varf+.02,RAVELINE[POARTA]),polar(varf+1.6,RAVELINE[POARTA]),(-6.3,-30.9),(-8.,-34.),(-10.3,-38.4),(-13.3,-44.4),(-16.6,-52.),(-21.,-68.)],8)
_r = np.array([0.,varf+.02,varf+.42,varf+.56,varf+1.1,varf+1.6,99.])
_z = np.array([.142,.142,.225,.23,.085,.022,.022])
peste = lambda x, d: malul(x,d)+np.interp(np.hypot(np.asarray(x)-CX,np.asarray(d)-CD),_r,_z)
banda('Road bed',drum,0.,drum.long,[(-.24,-.06),(-.2,0.),(.2,0.),(.24,-.06)],'Potecă',peste,.3)
sJ = drum.near(-9.2,-36.3)[1]
xj, dj, _ = drum.at(sJ)
ulita = Linie([(xj,dj),(-11.2,-34.9),(-14.6,-33.7),(-19.,-33.2),(-25.,-33.4),(-34.,-35.)],8)
banda('Road bed',ulita,.1,ulita.long,[(-.22,.021),(.22,.021)],'Potecă',malul,.4)
pomi, tufe, porumb = [], [], []                          # planted further down
sat = Random(248)
ZIDURI = 'Var','Galben','Crem','Mentă','Albastru','Somon','Var','Roz'


def gard(q, pts, h=.17, m='Lemn'):
    """A paling fence through local points."""
    for (a,b),(c,e) in zip(pts,pts[1:]):
        L, t = hypot(c-a,e-b), atan2(e-b,c-a)
        f = Loc(q,a,b,0.,t)
        n = max(1,round(L/.085))
        for i in range(n):
            f.block((i+.5)*L/n,0,h/2-.02,.05,.014,h+.04,m)
        for w in (.3*h,.75*h):
            f.block(L/2,.012,w,L,.012,.02,m)


def capita(q, u, v, k=1.):
    """A haystack round its pole."""
    lathe(q,u,v,[(-.03,.2*k),(.08*k,.25*k),(.22*k,.24*k),(.38*k,.17*k),(.5*k,.07*k),(.54*k,.015)],'Fân',11)
    q.vertical(u,v,.5*k,.64*k,.01,'Lemn',n=4)


def gospodarie(p, line, s, o, r, larg=2.5):
    """A farmhouse with its gable to the lane, a porch along the yard, a shed at the back, vegetables and fruit trees."""
    x, d, t = line.at(s,o)
    a = t if o > 0 else t+pi
    q = Loc(p,x,d,sta(x,d),a)
    e = 1 if o > 0 else -1                                 # the side of the yard
    w, l, h = r.uniform(.98,1.16), r.uniform(1.75,2.2), r.uniform(.52,.6)
    zid, m = r.choice(ZIDURI), r.choice(tigle)+' mică'
    c = -e*(larg/2-w/2-.06)
    f = Loc(q,c,l/2+.1,0.)
    casa(f,w,l,h,1,zid,m,'fronton',r=.52*w,fete=(0,1,2,3),n=2,usa=False,cosuri=1,jos=.2)
    geam(f,0,-l/2-.006,h+.1,.13,.16,arc=True,m='cool')
    for i in range(5):                                     # the porch
        f.vertical(e*(w/2+.17),-l/2+.3+(l-.5)*i/4,-.02,h-.03,.018,'Alb',n=5)
    f.add([(e*(w/2-.03),-l/2+.12,h+.06),(e*(w/2+.26),-l/2+.12,h-.045),(e*(w/2+.26),l/2-.05,h-.045),(e*(w/2-.03),l/2-.05,h+.06)],[(0,1,2,3)[::e],(3,2,1,0)[::e]],m)
    f.block(e*(w/2+.13),.03,.02,.28,l-.2,.05,'Beton')
    b = Loc(q,-c*.9,l+1.35,0.)                   # the shed
    casa(b,1.05,.62,.36,1,r.choice(('Lemn','Var','Lemn')),r.choice(tigle)+' mică','două',r=.24,fete=(0,),n=2,cosuri=0,jos=.2)
    if r.random() < .8:
        capita(q,c+.1,l+1.2+r.uniform(0,.5),r.uniform(.8,1.1))
    gard(q,[(c+e*(w/2+.02),.1),(e*larg/2,.1),(e*larg/2,l+1.9)],m=r.choice(('Lemn','Lemn','Alb')))
    q.block(e*(larg/2-.42),.085,.13,.42,.03,.28,r.choice(('Gard viu','Lemn','3f7fb5')))
    for i in range(3):                                     # beds
        q.block(-c*.62+(i-1)*.24+.013,l*.62,.004,.14,1.1,.05,('Gard viu','Rampart lit','Pământ')[i])
    for _ in range(r.choice((1,2,2))):
        u, v = -c*r.uniform(.45,1.05), r.uniform(.35,.6)*l if r.random() < .4 else l+r.uniform(.45,.75)
        X, D, Z = q.point(u,v)
        pomi.append((X,D,Z,r.uniform(.62,.95)))


p = city_parts()
for s,o in ((4.6,-.42),(7.3,-.42),(10.,-.42),(12.7,-.42),(5.9,.42),(8.7,.42),(11.4,.42)):
    gospodarie(p,ulita,s,o,sat)
for s,o in ((sJ+4.6,-.42),(sJ+7.2,-.42),(sJ+9.8,-.42),(sJ+12.5,-.42),(sJ+6.2,.42),(sJ+8.9,.42),(sJ+11.6,.42)):
    gospodarie(p,drum,s,o,sat)
p.draw('Subcetate',0,0,0)

# Strips of field between the village and the park.
LANURI = ('grâu','porumb','floarea','cartofi','grâu','trifoi','porumb')
for i,fel in enumerate(LANURI):
    x0, w = -14.7-1.32*i, 1.24
    d0, d1 = -27.6+.12*i, -17.2+.1*i
    m = {'grâu':'Lan','porumb':'Porumb','floarea':'Porumb','cartofi':'Rampart','trifoi':'Trifoi'}[fel]
    n, k = 24, 12
    h = {'grâu':.075,'porumb':.03,'floarea':.05,'cartofi':.05,'trifoi':.03}[fel]
    def la(i_, j, x0=x0, w=w, d0=d0, d1=d1, h=h):
        u, v = x0-w+w*i_/n, d0+(d1-d0)*j/k
        x = u+.1*(v+22.)
        return xyz(x,v,sta(x,v)+(.02+h*(.5+.5*cos(pi*i_)) if 0 < i_ < n else -.02)+.006*sin(3*u+2*v))
    grid_mesh('Field',n,k,la,m)
    if fel in ('porumb','floarea'):
        for a in range(8):
            for b in range(int((d1-d0)/.24)):
                v = d0+.12+.24*b+sat.uniform(-.04,.04)
                porumb.append((x0-w+w*(a+.5)/8+.1*(v+22.)+sat.uniform(-.02,.02),v,fel))

group('18  •  Clubul de canotaj')
CL_S = MAL.near(-3.7,-39.2)[1]
x, d, t = MAL.at(CL_S,1.95)
p = city_parts()
Q = Loc(p,x,d,0.,t)                                        # u up the river, the front looks at the water
casa(Loc(Q,0,0,0.),2.5,1.25,.62,1,'Albastru','Țiglă mică','două',r=.46,fete=(1,2,3),cosuri=0,usa=False,soclu='Piatră',jos=.3)
for i in range(4):                                        # four gates, two of them open
    u = -.9+.6*i
    plat(Q,u,-.635,0.,.46,.46,'Alb')
    plat(Q,u,-.641,0.,.4,.42,'reveal' if i in (1,2) else 'Lemn')
    if i in (1,2):
        for j,c in enumerate(('d8493c','f0b93c','f4f1e8')):
            Q.tube((u-.12,-.655,.1+.12*j),(u+.12,-.655,.1+.12*j),.035,c,n=7)
Q.block(0,-1.02,.02,2.9,.8,.09,'Lemn')
lucarna(Q,0,-.36,.72,.7,.24,'Țiglă mică','Alb',.5,'honey')
balustrada(Q,-1.42,1.42,-1.4,.06,.14,'Alb',.12)
for i,c in enumerate(('d8493c','f0b93c','3f8cc4','6aa85a','f4f1e8','d8493c')):  # pennants without a device
    u = -1.4+.56*i
    Q.vertical(u,-1.36,.05,1.05,.01,'Alb',n=4)
for k,(u,c) in enumerate(((-2.15,'d8493c'),(-2.5,'f0b93c'),(-2.85,'3f8cc4'))):  # boats drying on trestles
    for v in (-.35,.45):
        Q.block(u,v,.1,.3,.04,.24,'Lemn')
    Q.tube((u,-.8,.26),(u,.05,.27),.03,c,.07,7)
    Q.tube((u,.05,.27),(u,.95,.26),.07,c,.02,7)
x, d, t = MAL.at(CL_S-.3,-1.35)
PONT, PONT_T = Loc(p,x,d,APA,t), t
PONT.block(0,0,.07,3.6,.62,.09,'Lemn')
for i in range(7):
    PONT.tube((-1.65+.55*i,-.26,.0),(-1.65+.55*i,.26,.0),.06,'3f7fb5',n=7)
for i in range(4):
    PONT.block(-1.7+1.13*i,-.28,.17,.03,.03,.24,'Alb')
G = Loc(p,*PONT.point(.3,.3)[:2],0.,t)
G.add([(u,v,z) for v,z in ((0.,APA+.13),(1.75,.06)) for u in (-.17,.17)],[(0,1,3,2),(2,3,1,0)],'Lemn')
for s in (-1,1):
    G.tube((s*.18,0.,APA+.3),(s*.18,1.75,.24),.011,'Alb',n=4)
    for i in range(6):
        G.vertical(s*.18,.35*i,APA+.13+(.06-APA-.13)*i/5,APA+.3+(.24-APA-.3)*i/5,.009,'Alb',n=4)
p.draw('Clubul de canotaj',0,0,0)
for i,c in enumerate(('d8493c','f0b93c','3f8cc4','6aa85a','f4f1e8','d8493c')):
    x, d, z = Q.point(-1.4+.56*i,-1.36,1.03)
    ob = bd.city_parts()
    ob.add([(0,0,0),(0,0,-.14),(.3,.02,-.07)],[(0,1,2),(2,1,0)],c)
    ob.draw('Fanion',x,d,z,.35)['breeze'] = 1.
s0 = drum.near(-9.9,-37.7)[1]
x, d, _ = drum.at(s0)
banda('Road bed',Linie([(x,d),(-8.4,-38.),(-6.9,-38.5),Q.point(-.4,-.55)[:2]],6),.1,4.6,[(-.17,.021),(.17,.021)],'Potecă',malul,.3)

group('19  •  Malul drept')
dr = Random(515)


def vila(p, line, s, o, r, larg=2.1):
    """A town villa in its garden, two storeys under a hipped or mansard roof."""
    x, d, t = line.at(s,o)
    q = Loc(p,x,d,sta(x,d),t if o > 0 else t+pi)
    w, l, h = r.uniform(1.12,1.4), r.uniform(1.0,1.25), r.uniform(.86,.98)
    zid, m = r.choice(ZIDURI), r.choice(('Țiglă mică','Țiglă veche mică','Țiglă deschisă mică','Țiglă mică','Ardezie'))
    forma = r.choice(('patru','mansardă','patru','două'))
    f = Loc(q,r.uniform(-.2,.2),l/2+.42,0.)
    casa(f,w,l,h,2,zid,m,forma,r=.5 if forma != 'două' else .46,fete=(0,1,2,3),n=3,cosuri=2,lucarne=1 if forma == 'mansardă' else 0,jos=.3)
    u = r.choice((-1,1))*.3*w                              # a bay with its own gable, and the steps to the door
    f.block(u,-l/2-.09,.46,.4,.2,.92,zid)
    for z in (.14,.58):
        geam(f,u,-l/2-.19,z,.2,.24)
    f.block(u,-l/2-.09,.93,.48,.28,.04,'Alb')
    lucarna(f,u,-l/2-.185,.94,.38,.14,m,zid,.62)
    f.block(0,-l/2-.12,-.0,.3,.24,.1,'Piatră')
    gard(q,[(-larg/2,2.1),(-larg/2,.04),(-.2,.04)],.15,'Alb')
    gard(q,[(.2,.04),(larg/2,.04)],.15,'Alb')
    for a in (-1,1):
        q.block(a*(larg/2-.45),.16,.05,.55,.13,.14,'Gard viu')
    for _ in range(2):
        X, D, Z = q.point(r.choice((-1,1))*larg*.42,r.uniform(.3,2.6))
        pomi.append((X,D,Z,r.uniform(.7,1.15)))


p = city_parts()
s = STR.near(14.6,-2.8)[1]
while s < STR.long-13.:
    x, d, _ = STR.at(s,1.)
    if in_cadru(x,d,.6):
        vila(p,STR,s,.88,dr)
    s += 2.25
s = STR.near(17.6,-32.2)[1]
while s < STR.long-13.:                                    # a second row, back to back with the first
    x, d, _ = STR.at(s,5.2)
    if in_cadru(x,d,.6):
        q = Loc(p,x,d,sta(x,d),STR.at(s)[2]+pi)
        casa(Loc(q,0,-.5,0.),dr.uniform(1.2,1.7),1.05,.58,1,dr.choice(ZIDURI),dr.choice(('Țiglă mică','Țiglă veche mică','Țiglă deschisă mică')),'două',r=.5,fete=(0,1,2,3),cosuri=1,jos=.3)
        for _ in range(2):
            X, D, Z = q.point(dr.uniform(-1.,1.),dr.uniform(.6,1.4))
            pomi.append((X,D,Z,dr.uniform(.7,1.1)))
    s += 2.4
p.draw('Vile',0,0,0)

group('20  •  Orașul')
# The streets on both flanks of the square, up to where the kit takes over.
fl = Random(1896)
p = city_parts()
for a,b,d0,d1 in ((8.25,25.,3.3,6.9),(15.6,25.,.4,3.3),(18.4,25.,-2.2,.4),(-25.,C0,3.3,6.9),(-25.,-17.2,1.2,3.3)):
    placa(p,[(a,d0),(b,d0),(b,d1),(a,d1)],.012,'Pavaj')
p.draw('Road bed',0,0,0)
p = city_parts()
n = 0
for d,xs in ((4.75,(-23.2,-20.9,-18.6,-16.3,-14.,-11.7,9.9,12.2,14.5,16.8,19.1,21.4,23.6)),(2.05,(-22.8,-20.5,-18.4,16.9,19.2,21.5,23.7)),(-.75,(19.6,21.9,24.))):
    for x in xs:
        n += 1
        fel, forma = (None,'arc',None,'val',None,'trepte')[n%6], ('patru','mansardă','două','mansardă','patru')[n%5]
        palat(Loc(p,x,d,vale(d+.8)-.03,TURN*(1. if x > 0 else .6)+fl.uniform(-.03,.03)),fl.uniform(1.95,2.2),fl.uniform(1.35,1.55),fl.choice((2,2,3)) if d > 3 else fl.choice((2,3,3)),
              ('Crem','Roz','Var','Galben','Mentă','Somon','Albastru','Crem')[n*3%8],fl.choice(('Țiglă mică','Țiglă veche mică','Țiglă deschisă mică','Ardezie','Țiglă mică')),
              fel=fel or 'val',erker=(0.,) if fel else (),forma=forma,r=fl.uniform(.5,.66),magazin=n%3 == 0,lat=(1,) if x < 0 else (3,))
p.draw('Orașul • fronturi',0,0,0)
def singur(cladire):
    """A building from this file as a batch of its own, for the kit."""
    q = Loc(city_parts())
    cladire(q)
    return q.into


oras.put(singur(sfantul_anton),-4.7,6.6,-.1,name='Sfântul Anton',haze=.03,flood=.12)
oras.put(singur(catedrala),8.7,8.4,-.12,name='Catedrala',haze=.06,flood=.15)


def turn_de_apa():
    """An old water tower of brick, wider at the top."""
    b = city_parts()
    lathe(b,0,0,[(-.4,.62),(.3,.6),(.34,.56),(2.5,.5),(2.7,.68),(3.5,.68),(3.56,.76),(3.64,.76)],'Cărămidă fabrică',12,pi/12)
    lathe(b,0,0,[(3.64,.8),(4.4,.16),(4.42,.2),(4.62,.2),(4.86,.02)],'Tablă',12,pi/12)
    for i in range(12):
        f = Loc(b,0,0,0,tau*i/12)
        geam(f,0,-.665,2.86,.16,.4,arc=True,m='honey' if i%3 else 'curtain',rama='Piatră')
        if i%3 == 0:
            for z in (.7,1.5):
                geam(f,0,-.54,z,.13,.32,arc=True,m='smoke',rama='Piatră')
    return b


def uzina(cosuri=((-2.1,1.7,5.4),(2.9,1.9,4.6))):
    """The works behind the town: halls with saw-tooth roofs, and stacks of brick."""
    b = city_parts()
    for x,w,n in ((-1.6,3.6,5),(2.6,3.2,4)):
        b.block(x,0,.5,w,2.4,1.6,'Cărămidă fabrică')
        for i in range(n):
            u0, u1 = x-w/2+w*i/n, x-w/2+w*(i+1)/n
            b.add([(u0,-1.2,1.3),(u1,-1.2,1.3),(u0,-1.2,1.86),(u0,1.2,1.3),(u1,1.2,1.3),(u0,1.2,1.86)],[(0,1,2),(4,3,5)],'Cărămidă fabrică')
            b.add([(u0,-1.2,1.86),(u1,-1.2,1.3),(u1,1.2,1.3),(u0,1.2,1.86)],[(0,1,2,3)],'Tablă')
            b.add([(u0,-1.2,1.3),(u0,-1.2,1.86),(u0,1.2,1.86),(u0,1.2,1.3)],[(0,1,2,3)],'honey')
        for u in sir(w,2*n):
            plat(b,x+u,-1.206,.35,.2,.6,'honey' if fl.random() < .5 else 'smoke')
    for x,y,h in cosuri:
        lathe(b,x,y,[(-.3,.3),(.5,.27),(h,.15),(h+.02,.19),(h+.2,.19)],'Cărămidă fabrică',10)
        lathe(b,x,y,[(.8*h,.181),(.86*h,.176)],'Alb',10)
    return b


def la(u, t):
    """Where the ground of the town shows at u and t in the frame, and the size of things there."""
    x, d = oras.spot(u,t)
    return x, d, oras.size(d)


for parts,u,t,turn,name,k,flood in (
        (turn_de_apa(),-8.55,.443,0.,'Turnul de apă',1.,.2),
        (uzina(),-12.4,.4235,.18,'Uzina • apus',1.15,.05),
        (uzina(((-2.3,1.4,5.2),(.6,1.8,6.2),(3.1,1.6,4.8))),13.4,.4215,-.12,'Uzina • răsărit',1.15,.05),
        (bd.church(3.6,1,wall='cream',head='onion',cap='copper'),-10.9,.4375,.7,'Biserica cu bulb',1.,.2),
        (bd.church(4.2,2,wall='white',head='helm',cap='copper'),12.9,.4395,.6,'Biserica cu două turnuri',1.,.2),
        (bd.church(3.9,1,wall='white',head='needle',cap='slate'),4.95,.424,.6,'Biserica din parc',1.05,.2),
        (bd.church(3.6,1,wall='cream',head='onion',cap='copper'),-2.95,.4185,.6,'Biserica dinspre câmp',1.05,.2),
        (bd.church(3.8,1,wall='cream',head='helm',cap='copper'),17.4,.434,.7,'Biserica din cartier',1.,.2)):
    x, d, k_ = la(u,t)
    oras.put(parts,x,d,turn,name=name,flood=flood,scale=k*k_)


def cartier(x, d):
    """What stands where: old quarters first, blocks of flats in places, gardens at the edge."""
    t = (d-4.)/88.
    r = fl.random()
    if r < .09:
        return 'park'
    if t > .42 and r > .88:
        return 'copse'
    if .27 < t < .6 and (sin(.115*x+1.9) > .55 or sin(.115*x+1.9) < -.8):
        return 'estate'
    return 'quarter' if t < .3 else 'villas'


oras.fill(cartier,walls=('f0dcb8','e8c294','efe6d6','ebcfae','dfa884','d3dcc4','c9d9df','f1d58e'),roofs=('b05f43','964f3b','bb7152','a8573d','7c574c'),slabs=(3,4,4,5),floors=(2,2,3),where=lambda x,d: d > 6.4,lamps=0,leafy=.75,lit=.42)
oras.stats()

group('21  •  Câmpia Aradului')
campie = bd.plain('Câmpia Aradului',9,near=78.,far=172.,level=oras.base(78.)-.05,top=ORIZONT,turn=.09,cell=(2.4,17.),haze=(.1,.42),paint=60.,woods=.05,villages=.045,fill=False)


def siloz(n=6):
    """Grain silos with their lift."""
    b = city_parts()
    for i in range(n):
        for y in (-.5,.5):
            lathe(b,(i-n/2+.5)*.86,y,[(-.3,.42),(2.7,.42),(2.95,.06)],'e6e0d2',12)
    b.block(-n*.43-.5,0,1.7,.8,1.5,4.,'e0d8c8')
    b.block(0,0,3.1,n*.86,.4,.3,'cfc8ba')
    return b


def vantoaica(h):
    """A wind pump: a lattice mast and a wheel of many blades."""
    b = city_parts()
    for i in (-1,1):
        for j in (-1,1):
            b.tube((i*.12*h,j*.12*h,-.05*h),(0,0,.86*h),.012*h,'9a948a',n=3)
    for i in range(14):
        a = tau*i/14
        c, s_ = cos(a), sin(a)
        b.face([(.05*h*c,-.05*h,.88*h+.05*h*s_),(.24*h*c+.03*h*s_,-.05*h,.88*h+.24*h*s_-.03*h*c),(.24*h*c-.03*h*s_,-.05*h,.88*h+.24*h*s_+.03*h*c)],'e6e2d8')
    b.face([(0,.02*h,.86*h),(.02*h,.2*h,.8*h),(.02*h,.2*h,.96*h)],'c8584a')
    return b


for parts,u,t,turn,name,k in ((siloz(),-3.7,.4035,.15,'Silozuri',.62),(siloz(4),9.8,.4015,-.2,'Silozuri • răsărit',.6),(siloz(5),-17.4,.402,.2,'Silozuri • apus',.62),
                              (vantoaica(2.6),6.7,.4085,0.,'Vântoaică',.62),(vantoaica(2.6),-10.2,.407,0.,'Vântoaică • apus',.62),(vantoaica(2.6),15.6,.4075,0.,'Vântoaică • răsărit',.62)):
    x, d = campie.spot(u,t)
    campie.put(parts,x,d,turn,name=name,scale=k)
campie.fill(kinds=campie.farmland,leafy=.6,paving='a39a63',lamps=0,glow=.12,crops=('e0bf62','8ea750','e6c94f','d8c184','78994c','a98a62','e0bf62','9fae58'),roofs=('b05f43','964f3b','8a564a'),walls=('efe6d6','e6d3b0','e2bd96'))
bd.hills('Zare',[(-40,.1),(-20,.16),(-9,.1),(2,.2),(12,.14),(22,.24),(40,.16)],d=188.,foot=ORIZONT+.0006,haze=.5,sky=.18,detail=.4)

# --- Planting ----------------------------------------------------------------------------------
group('22  •  Tei, sălcii și plopi')
frunze = Batch([foliage('Frunză '+h,h) for h in
                ('35552d','486f34','618d3e','82a74a','a8bb5e','557c4d','839f60','a9b86f','c6c485','3c643c','708f43','a99a4e','d2a85a','8c3f36','b65f4a','f2c531')])
lemn, verde = city_parts(), Random(1168)
TEI, CASTAN, PLOP, SALCIE, STEJAR, POM = (1,2,3,4), (1,1,2,3), (1,9,2,3), (5,6,7,6), (9,1,10,3), (1,2,3,3)


def manunchi(p, r, h, ton, n, leaf=1., desime=3):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+verde.uniform(-.4,.4), verde.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-leaf)
        mid, t = base.lerp(end,.52)+up*.1*h*leaf, side*r*leaf*verde.uniform(.22,.35)
        frunze.face([base,mid-t,end,mid+t],verde.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(desime):
            q = p.lerp(end,verde.uniform(.35,1.05))
            e = q+(out*.3+side*verde.choice((-.42,.42))+up*verde.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*verde.uniform(.11,.18)
            m = q.lerp(e,.6)+up*.05*r*leaf
            frunze.face([q,m-w,e,m+w],verde.choice(ton[1:] if u > -.1 else ton[:2]))


def copac(x, d, z, h, lat=1., ton=TEI, ramuri=20, n=10, leaf=.82, trunchi=.4):
    """A broad crown in tufts round its branches."""
    span = TreeSpan(x,d,z,frunze,lemn)
    lemn.tube((x,d,z-.1),(x,d,z+trunchi*h),.028*h,'Bark',.015*h,6)
    for j in range(ramuri):
        t, a = (j+.5)/ramuri, 2.4*j+verde.uniform(-.2,.2)
        w = lat*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(trunchi-.1+.54*t)
        if j%3 == 0 and h > .9:
            lemn.tube((x,d,z+(trunchi-.06)*h),c,.011*h,'Bark',.004*h,4)
        k = h*verde.uniform(.16,.2)*(18/ramuri)**.36
        manunchi(xyz(*c),k*lat,k,ton,n,leaf*(1. if h > 1.25 else 1.1),3 if h > 1.25 else 2)
    span.finish()


def plopul(x, d, z, h, ramuri=34, n=7):
    span = TreeSpan(x,d,z,frunze,lemn)
    lemn.tube((x,d,z-.1),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(ramuri):
        t, a = (j+.5)/ramuri, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        manunchi(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.072*(1.15-.6*t),h*.092,PLOP,n)
    span.finish()


def salcia(x, d, z, h, lean=0., suvite=110, dens=22, n=11):
    """A willow by the water, its strands hanging low."""
    span = TreeSpan(x,d,z,frunze,lemn)
    X, D = x+lean*h*.5, d+.04*h
    lemn.tube((x,d,z-.14),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(dens):
        a, w = 2.4*j, h*.34*sqrt((j+.5)/dens)
        c = X+w*cos(a), D+w*sin(a), z+h*(.92-1.*(w/h)**1.6)
        if j%3 == 0:
            lemn.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        manunchi(xyz(*c),.13*h,.11*h,SALCIE,n,.85)
    for j in range(suvite):
        a, w = 2.4*j+verde.uniform(-.2,.2), h*(.15+.29*sqrt(verde.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.94-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        ton = verde.choice(SALCIE)
        for i in range(verde.randint(5,8)):
            e = q-up*.07*h+out*verde.uniform(-.004,.012)*h+side*verde.uniform(-.01,.01)*h
            for s_ in (-1,1):
                t = e+side*s_*.034*h-up*.034*h
                frunze.face([q,q.lerp(t,.5)-out*.013*h-side*.004*h,t,q.lerp(t,.5)+out*.013*h+side*.004*h],ton if i%3 else verde.choice(SALCIE))
            q = e
    span.finish()


def tufa(x, d, z, r, ton=None, n=11, m=9):
    span = TreeSpan(x,d,z,frunze)
    ton = ton or verde.choice((TEI,SALCIE,STEJAR))
    for j in range(n):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/n)
        manunchi(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*verde.uniform(.7,1.)),.44*r,.38*r,ton,m,.85)
    span.finish()


def crang(name='Crown clusters'):
    global lemn
    lemn.draw('Crown clusters • crengi',0,0,0)
    lemn = city_parts()
    ob = frunze.flush(name)
    if ob:
        ob['breeze'] = .34


def rogoz(x, d, z, h, n=11, lat=.2):
    """Reeds at the edge of the water."""
    for _ in range(n):
        a, b, k = x+verde.uniform(-lat,lat), d+verde.uniform(-.8*lat,.8*lat), h*verde.uniform(.6,1.15)
        root, w = xyz(a,b,z-.05), xyz(1,verde.uniform(-.6,.6),0)*.018
        frunze.face([root-w,root+w,root+up*k+xyz(verde.uniform(-.08,.16)*k,verde.uniform(-.1,.1)*k,0)],verde.choice((1,2,3,6,7,10,11)))


# The lime trees of the square inside the fortress.
for k in range(6):
    a = BASTIOANE[k]
    for b,e,first in ((a-pi/6,1.,k-1),(a+pi/6,-1.,k)):
        for o in (.42,.82):
            if first%6 != 5 or o > .6:
                x, d = pe_drum(b,2.0,e*o)
                copac(x,d,.3,verde.uniform(.5,.6),.95,TEI,8,8,.95,.42)
    copac(*polar(2.0/cos(pi/6)-.04,a),.3,verde.uniform(.52,.62),.95,TEI,8,8,.95,.42)
crang('Lime trees')


def cota(x, d):
    """The top of whatever part of the fortress stands at a point."""
    if inauntru(zid,x,d):
        return .3 if inauntru(CURTE,x,d) else .82
    if any(inauntru(q,x,d) for q in sageti):
        return .48
    return -.5 if inauntru(SANT,x,d) else .2 if inauntru(GLACIS,x,d) else 0.


GLACIS = rotund(SANT,.6)
SCARPA, SCARPE, MARGINE = decalat(zid,.34), [decalat(q,.3) for q in sageti], decalat(SANT,-.3)
la_vedere = lambda x, d, z=-.38: all(cota(x-.06*t*np.sign(x)*min(1.,abs(x)/10.),d-t) < z+.466*t for t in np.arange(.12,3.2,.12))
livada, turma, r = [], [], Random(77)
TURME = (-7.23,-17.5), (6.48,-13.), (7.9,-20.), (-6.65,-9.95), (5.75,-22.4)
FARURI = []                                               # floodlights in the ditch, before the faces that look at the viewer
for i in range(42):
    if i%7 in (2,3):
        (a,b),(c,e) = zid[i],zid[(i+1)%42]
        L = hypot(c-a,e-b)
        nx, nd = (e-b)/L, -(c-a)/L
        if nd < -.25:
            x, d = (a+c)/2, (b+e)/2
            FARURI.append(((x+.95*nx,d+.95*nd,-.44),(x,d,.42)))
for _ in range(5200):
    x, d = CX+r.uniform(-11.6,11.6), CD+r.uniform(-11.2,11.2)
    if not inauntru(MARGINE,x,d) or inauntru(SCARPA,x,d) or any(inauntru(q,x,d) for q in SCARPE) or not la_vedere(x,d):
        continue
    if hypot(*(a-b for a,b in zip((x,d),polar(8.,RAVELINE[POARTA])))) < 1.3:
        continue
    if any(hypot(x-a,d-b) < .95 for a,b in TURME):
        if len(turma) < 48 and all(hypot(x-a,d-b) > .21 for a,b in turma):
            turma.append((x,d))
    elif len(livada) < 40 and all(hypot(x-a,d-b) > .55 for a,b in livada) and all(hypot(x-a[0],d-a[1]) > .75 for a,_ in FARURI):
        livada.append((x,d))
for x,d in livada:                                        # orchards in the dry ditch
    copac(x,d,-.5,verde.uniform(.4,.52),1.2,POM,7,7,1.,.34)
crang('Orchard canopies')

# The quay and the square.
for x in POM_CHEI:
    copac(x,-.16,0.,verde.uniform(.92,1.06),1.,TEI,14,9,.88,.42)
for q in peluze:
    a, b = min(u for u,_ in q)+.32, max(u for u,_ in q)-.42
    for i in range(4):
        copac(a+(b-a)*i/3,2.5,0.,verde.uniform(.84,1.),.95,CASTAN if i%2 else TEI,14,9,.88,.38)
for x in (-9.8,-12.3,-14.7,9.55,12.):
    copac(x,1.36 if x < 9 else .92 if x < 10 else .1,0. if x < 9 else sta(x,.5),.86,.85,TEI,12,9,.88,.42)
crang('Lime avenue')

# The swimming park and the path to it.
for u,v,h in ((-5.9,-3.6,1.7),(-4.6,-4.4,1.9),(-3.2,-4.6,1.6),(-1.4,-4.75,1.8),(.4,-4.7,1.95),(2.2,-4.7,1.7),(4.1,-4.5,1.9),(5.6,-3.9,1.7),(6.6,-2.4,1.8),(4.6,-2.4,1.35),(7.4,-.6,1.5),(7.3,1.3,1.4),(6.3,3.1,1.3),
              (-6.7,2.7,1.5),(-6.9,.2,1.8),(-7.1,-1.9,1.9),(3.6,3.1,1.1),(-1.9,3.1,1.05),(8.2,3.1,1.2),(9.1,3.5,1.35)):
    x, d, _ = SP.point(u,v)
    copac(x,d,sta(x,d),h,1.1,CASTAN if h > 1.3 else TEI,24 if h > 1.3 else 14,10,.85,.34)
crang('Chestnut canopy')

# Village gardens, and the maize and the sunflowers in the strips behind it.
for x,d,z,h in pomi:
    if in_cadru(x,d,.8):
        copac(x,d,z,h,1.05,verde.choice((POM,POM,TEI,CASTAN)),10 if h < .85 else 13,7,1.,.32)
crang('Orchards')
for x,d,fel in porumb:
    if not in_cadru(x,d,.3):
        continue
    z, k = sta(x,d)+.04, verde.uniform(.85,1.15)
    if fel == 'porumb':
        for j in range(4):
            a = 1.7*j+x*7
            q = xyz(x,d,z+.03*j)
            e = q+xyz(cos(a),sin(a),0)*.1*k+up*.16*k
            w = xyz(-sin(a),cos(a),0)*.022
            frunze.face([q,q.lerp(e,.6)-w+up*.02,e,q.lerp(e,.6)+w+up*.02],verde.choice((1,2,2,3)))
    else:
        q = xyz(x,d,z+.18*k)
        a, b = xyz(.045,0,0), xyz(0,.024,.036)
        frunze.face([q-a,q-.6*a-.8*b,q+.6*a-.8*b,q+a,q+.6*a+.8*b,q-.6*a+.8*b],15)
        for j in range(2):
            a = 2.6*j+x*5
            e = xyz(x+.09*cos(a),d+.09*sin(a),z+.07)
            frunze.face([xyz(x,d,z),xyz(x+.05*cos(a+.5),d+.05*sin(a+.5),z+.08),e,xyz(x+.05*cos(a-.5),d+.05*sin(a-.5),z+.08)],verde.choice((1,2,10)))
crang('Crown clusters • lan')

# Both banks: willows and reeds at the water, poplars along the roads, single trees on the meadow.
def pe_mal(line, s, o):
    x, d, _ = line.at(s,o)
    return x, d, sta(x,d)


for x,d,h,lean in ((-9.75,-5.65,1.25,.05),(-12.9,-5.5,1.5,0.),(-23.,-7.3,1.7,0.),(12.3,-12.3,1.0,.1),(12.35,-20.2,1.15,.08),(10.6,-24.2,1.05,.1),(3.4,-31.4,1.25,.12),(.35,-33.7,1.45,.1),
                   (-7.7,-43.2,2.1,.1),(-9.4,-46.9,2.5,.1),
                   (9.35,-.45,1.2,-.1),(12.5,-2.75,1.35,-.1),(15.6,-6.1,1.45,-.1),(18.3,-13.2,1.6,-.1),(18.45,-19.,1.7,-.1),(17.8,-26.2,1.8,-.12),(15.9,-31.8,1.9,-.12),(13.35,-37.2,2.1,-.1),(9.75,-42.9,2.3,-.12),(7.3,-47.4,2.6,-.1),
                   (-18.,-.15,1.3,0.),(-21.6,-.75,1.5,0.)):
    if in_cadru(x,d,1.):
        salcia(x,d,sta(x,d),h,lean,52 if h < 1.6 else 84,14 if h < 1.6 else 19)
crang('Crown clusters • sălcii')
for i in range(6):                                        # poplars along the road to the fortress
    x, d, _ = drum.at(2.6+1.12*i,-.95)
    plopul(x,d,sta(x,d),1.75+.12*sin(5*i),24,7)
for s,h in ((sJ+2.2,2.2),(sJ+3.4,2.3)):
    x, d, _ = drum.at(s,.95)
    plopul(x,d,sta(x,d),h,26,7)
for x,d,h in ((16.2,-7.3,2.),(17.1,-8.9,2.1),(18.55,-16.1,2.3),(18.55,-22.3,2.3),(17.2,-28.9,2.4),(14.7,-34.6,2.5),(11.7,-40.2,2.7),(-19.6,-16.6,2.),(-21.,-16.7,2.1),(-22.4,-16.6,2.),(-13.9,-28.9,1.8),(-13.1,-29.5,1.9)):
    if in_cadru(x,d,.8):
        plopul(x,d,sta(x,d),h,28,7)
crang('Riverside avenue')
for x,d,h,ton in ((-9.6,-28.2,1.35,STEJAR),(-11.4,-26.4,1.5,CASTAN),(-12.6,-28.6,1.2,TEI),(-1.7,-33.2,1.35,STEJAR),(-12.9,-22.6,1.3,TEI),(-13.6,-24.6,1.5,STEJAR),(-13.1,-13.,1.35,CASTAN),(-11.6,-30.6,1.2,TEI),
                  (-9.0,-7.3,1.15,CASTAN),(-9.9,-8.2,1.45,CASTAN),(-10.9,-9.8,1.4,TEI),(-11.6,-11.6,1.3,CASTAN),(4.6,-6.35,.75,TEI),(6.8,-7.6,.8,STEJAR),(9.2,-10.1,.8,TEI),
                  (8.9,-26.2,.8,STEJAR),(-7.4,-36.5,1.3,CASTAN),(-6.9,-40.9,1.4,TEI),
                  (14.6,1.55,1.15,TEI),(15.4,.4,1.2,CASTAN),(13.9,-.2,1.05,TEI),(16.9,-.9,1.2,TEI),(14.9,2.6,1.2,CASTAN),(17.9,-2.4,1.3,TEI),(-17.6,2.4,1.2,TEI),(-19.4,1.5,1.15,CASTAN),(-22.2,1.,1.3,TEI),
                  (14.9,-43.4,2.2,CASTAN),(12.6,-47.4,2.3,TEI),(17.4,-41.,2.,TEI),(-16.2,-47.6,2.3,CASTAN),(-20.4,-41.5,2.1,TEI),(-20.6,-29.6,1.6,CASTAN)):
    if in_cadru(x,d,1.):
        copac(x,d,sta(x,d),h,1.12,ton,17 if h < 1. else 24 if h < 1.7 else 40,10 if h < 1.7 else 12,.85 if h < 1.7 else .74,.32)
crang()
stuf = Random(55)
for line,semn,din in ((MAL,1.,((2.,96.),)),(URB,-1.,((2.,40.),(75.,98.)))):
    for a,b in din:
        s_ = a
        while s_ < b:
            s_ += stuf.uniform(.5,2.1)
            x, d, _ = line.at(min(s_,line.long-.1),semn*stuf.uniform(-.35,.25))
            if not in_cadru(x,d,.4) or C0-.6 < x < C1+.5 and d > -1.4 or abs(x-PA1[0]) < .7 and d > -6.4 or hypot(x-PONT.at[0],d-PONT.at[1]) < 2.4:
                continue
            if stuf.random() < .62:
                rogoz(x,d,sta(x,d),stuf.uniform(.28,.5),stuf.randint(9,20),stuf.uniform(.16,.34))
            else:
                x, d, _ = line.at(min(s_,line.long-.1),semn*stuf.uniform(.5,1.1))
                tufa(x,d,sta(x,d),stuf.uniform(.16,.34),verde.choice((SALCIE,TEI,STEJAR)))
for a,b,l,w,turn,h in grinduri:
    for _ in range(3):
        u, v = stuf.uniform(-.5,.45)*l, stuf.uniform(-.25,.3)*w
        x, d = a+u*cos(turn)-v*sin(turn), b+u*sin(turn)+v*cos(turn)
        tufa(x,d,sta(x,d)-.02,stuf.uniform(.14,.26),SALCIE,9,8)
    for _ in range(6):
        q, t = stuf.uniform(.85,1.05), stuf.uniform(0,tau)
        x, d = a+q*l*cos(t)*cos(turn)-q*w*sin(t)*sin(turn), b+q*l*cos(t)*sin(turn)+q*w*sin(t)*cos(turn)
        rogoz(x,d,max(APA-.03,sta(x,d)),stuf.uniform(.16,.3),6,.12)
crang('Crown clusters • stuf')

# --- On the water ------------------------------------------------------------------------------
group('23  •  Bărci, lebede și oameni')
unda = lambda x, d: APA+.007*cos(1.3*x-1.1*d+sin(.7*x+.9*d))+.005*sin(2.9*x+2.3*d)
rau = Random(38)


def carena(q, L, B, H, m, inauntru_=None):
    """The hull of a slim boat along u, open from above."""
    form = ((-.5,.05),(-.4,.5),(-.22,.86),(0.,1.),(.2,.86),(.38,.5),(.5,.03))
    def inel(k, z, sus):
        side = [(u*L*(.92+.08*k),v*B/2*k,z+sus*(2*u)**4) for u,v in form]
        return [(u,-v,w) for u,v,w in side]+[(u,v,w) for u,v,w in side[::-1]]
    rings(q,[inel(.5,-.05,.02),inel(.9,.3*H,.03),inel(1.,H,.05)],m,False)
    rings(q,[inel(1.,H,.05),inel(.8,H-.005,.05),inel(.6,.25*H,.03)],inauntru_ or 'Lemn',False)
    ring = inel(.6,.25*H,.03)
    q.face(ring,inauntru_ or 'Lemn')


def dara(p, x, d, turn, L, b, seed, lung=1.3):
    """The quiet wash behind a boat."""
    r = Random(seed)
    for i in range(20):
        t = i/20
        for s_ in (-1,1):
            u, v = -.5*L-lung*t-r.uniform(0,.08), s_*(b+.2*t+r.uniform(-.03,.03))
            a, w = r.uniform(.05,.12)*(1.1-t), r.uniform(.008,.015)*(1.2-t)
            pts = [(u+e*a,v+f*w-s_*e*a*.16) for e,f in ((-1,-.5),(0,-1.),(1,0.),(0,1.),(-.8,.6))]
            line = [(x+m*cos(turn)-n*sin(turn),d+m*sin(turn)+n*cos(turn)) for m,n in pts]
            p.face([(e,f,unda(e,f)+.012) for e,f in line],'Siaj' if i%3 else 'Spumă')


def om_in_barca(q, u, z, haina, cap='49342a', v=0., lean=.02):
    q.tube((u,v,z),(u+lean,v,z+.115),.034,haina,.044,6)
    q.tube((u+lean,v,z+.115),(u+lean,v,z+.14),.016,'c98d62',n=5)
    lathe(q,u+lean,v,[(z+.132,.02),(z+.155,.03),(z+.18,.024),(z+.192,.006)],cap,7)


def caiac(p, x, d, turn, c, haina, bate=1, k=1.):
    q = Loc(p,x,d,unda(x,d),turn,k)
    carena(q,.72,.12,.05,c,c)
    om_in_barca(q,-.03,.03,haina)
    lo, hi = (.06,-.24*bate,.03), (.02,.22*bate,.19)
    q.tube(lo,hi,.006,'Fier',n=4)
    for a,b in ((lo,-1),(hi,1)):
        q.block(a[0],a[1]+.02*bate*b,a[2],.012,.09,.035,c)
    for s_,t in ((-1,.3),(1,.68)):
        q.tube((-.02,s_*.035,.13),tuple(a+(b-a)*(t if bate > 0 else 1-t) for a,b in zip(lo,hi)),.011,'c98d62',n=4)


def patru_rame(p, x, d, turn, c, haina, k=1.):
    """A coxed four, the blades just out of the water."""
    q = Loc(p,x,d,unda(x,d),turn,k)
    carena(q,2.1,.13,.05,c,'f4efe2')
    for i in range(4):
        u, s_ = -.42+.3*i, (-1,1)[i%2]
        om_in_barca(q,u,.035,haina,('49342a','c9a279','322a23','6a4a34')[i],lean=.05)
        q.tube((u-.09,-s_*.05,.12),(u-.02,s_*.62,.045),.007,'e9dfc8',n=4)
        q.block(u-.018,s_*.6,.045,.045,.15,.012,c)
        for e in (-1,1):
            q.tube((u+.05,e*.035,.13),(u-.085,-s_*.03+e*.02,.115),.011,'c98d62',n=4)
    om_in_barca(q,-.76,.03,'f4f1e8','d8493c')


def barca(p, x, d, turn, c, oameni=1, undita=True, k=1.):
    """A flat-bottomed fishing boat."""
    q = Loc(p,x,d,unda(x,d),turn,k)
    carena(q,.86,.3,.1,c,'Lemn')
    for u in (-.2,.12):
        q.block(u,0,.075,.07,.24,.016,'Lemn')
    for i in range(oameni):
        om_in_barca(q,-.2+.32*i,.08,('4f6f8f','8a7a4a')[i%2],'d9c07a')
    if undita:
        q.tube((-.12,.04,.17),(.2,.5,.42),.005,'Lemn',n=3)


def lebada(p, x, d, turn, k=1.):
    q = Loc(p,x,d,unda(x,d)-.012,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),b*sin(j*pi/4),h+.03*max(0.,-cos(j*pi/4))*(i > 1)) for j in range(8)] for i,(u,a,b,h) in enumerate(((0.,.11,.055,-.02),(0.,.155,.08,.04),(-.02,.14,.07,.085),(-.04,.08,.04,.115)))],'fbfaf5')
    neck = ((.12,.05),(.17,.12),(.155,.2),(.17,.26),(.205,.265))
    for (a,b),(c,e) in zip(neck,neck[1:]):
        q.tube((a,0,b),(c,0,e),.021,'fbfaf5',.018,n=6)
    q.tube((.205,0,.265),(.25,0,.25),.015,'e58a3c',.005,n=4)


def rata(p, x, d, turn, k=1., m='b9b3a8'):
    q = Loc(p,x,d,unda(x,d)-.008,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.06,.03,-.01),(0.,.08,.04,.018),(-.01,.05,.025,.05))],m)
    q.tube((.05,0,.03),(.065,0,.07),.016,m,.014,n=5)
    lathe(q,.066,0,[(.06,.01),(.078,.021),(.1,.006)],'2f6b4a' if m == 'b9b3a8' else '7d6446',6)


def pescarus(p, x, d, z, turn, k=1.):
    """A gull gliding on spread wings."""
    q = Loc(p,x,d,z,turn,k)
    q.tube((-.09,0,0),(.09,0,.01),.022,'f7f5ef',.012,6)
    for s_ in (-1,1):
        a, b, c = [(-.03,s_*.02,.01),(.05,s_*.02,.012)], [(-.02,s_*.15,.06),(.05,s_*.15,.062)], (-.035,s_*.3,.035)
        q.add([*a,*b,c],[(0,1,3,2),(2,3,4),(2,3,1,0),(4,3,2)],'e9ebec')


p = city_parts()
for i,(x,d,turn,c,haina,b) in enumerate(((7.2,-33.6,.86,'d8493c','f0b93c',1),(8.7,-32.2,.9,'3f8cc4','d8493c',-1),(6.4,-36.2,.84,'f0b93c','3f8cc4',1),(-1.9,-2.7,3.1,'6aa85a','f4f1e8',-1),(-3.3,-3.3,3.16,'d8493c','f0b93c',1),(6.4,-3.2,-.16,'f0b93c','3f8cc4',1),
                                        (15.2,-20.6,1.62,'8a5fb0','f0b93c',1),(10.,-4.6,-.62,'3f8cc4','f4f1e8',-1),(-11.6,-2.2,3.1,'f0b93c','d8493c',1))):
    caiac(p,x,d,turn,c,haina,b)
    dara(p,x,d,turn,.72,.05,60+i,.9)
for i,(x,d,turn,c,haina) in enumerate(((2.5,-38.7,.86,'f6efe0','d8493c'),(15.3,-13.2,1.66,'d8493c','f4f1e8'))):
    patru_rame(p,x,d,turn,c,haina)
    dara(p,x,d,turn,2.1,.06,80+i,1.5)
for x,d,turn,c,n in ((12.6,-29.4,.5,'5f8f6a',2),(4.7,-41.6,1.9,'4f7fa5',1),(-13.6,-2.5,.3,'8a5a3a',1)):
    barca(p,x,d,turn,c,n)
for i,(u,c) in enumerate(((-1.35,'3f8cc4'),(-.3,'f4f1e8'),(1.2,'d8493c'))):     # moored at the pontoon
    x, d, _ = PONT.point(u,-.5)
    barca(p,x,d,PONT_T+pi*(i%2),c,0,False)
for x,d,turn,k in ((10.4,-36.4,2.6,1.1),(10.9,-37.,2.2,1.1),(8.2,-38.6,.6,1.05),(1.4,-35.7,.4,1.),(-9.3,-3.1,.2,.95)):
    lebada(p,x,d,turn,k)
for x,d,turn,n in ((4.9,-34.4,.5,5),(9.9,-27.4,1.1,4),(13.9,-24.4,1.9,4),(.4,-41.2,.8,5),(3.6,-4.2,.1,4),(15.9,-9.8,2.2,4),(-17.6,-3.9,.2,4)):
    for i in range(n):
        rata(p,x-.2*i*cos(turn)+rau.uniform(-.08,.08),d-.2*i*sin(turn)+rau.uniform(-.12,.12),turn+rau.uniform(-.3,.3),rau.uniform(.95,1.25),'b9b3a8' if i%2 else '8f7352')
for x,d,z,turn,k in ((3.6,-31.2,1.7,.5,1.1),(5.1,-30.,2.1,.9,1.),(6.6,-34.6,1.5,.2,1.15),(-5.2,-3.6,1.25,2.6,.9),(12.4,-17.6,1.9,1.4,1.),(13.6,-19.6,1.5,1.9,1.),(-17.8,-3.4,1.6,.4,1.)):
    pescarus(p,x,d,z,turn,k)
p.draw('Bărci și păsări de apă',0,0,0)

# The flock on the meadow and in the ditch, the shepherd, his dog and the well with its beam.
p = city_parts()


def oaie(p, x, d, z, turn, k=1., ton='efe8d8'):
    q = Loc(p,x,d,z,turn,k)
    rings(q,[[(u,r*cos(j*pi/4),.115+r*sin(j*pi/4)) for j in range(8)] for u,r in ((-.11,.02),(-.092,.058),(-.02,.072),(.055,.066),(.09,.04),(.1,.01))],ton)
    q.tube((.08,0,.135),(.155,0,.085),.028,'3a322c' if ton != '4a4038' else '2b2522',.017,n=5)
    for u in (-.06,.055):
        for v in (-.034,.034):
            q.tube((u,v,.08),(u,v,-.01),.01,'3a322c',n=3)


for x,d in turma:
    oaie(p,x,d,-.5,rau.uniform(0,tau),.95)
for i in range(34):
    a, w = 2.4*i+rau.uniform(-.3,.3), 1.75*sqrt((i+.5)/34)
    x, d = -3.7+1.25*w*cos(a), -31.35+.72*w*sin(a)
    if abs(drum.near(x,d)[0]) > .5:
        oaie(p,x,d,sta(x,d),.4+rau.uniform(-.9,.9),rau.uniform(.92,1.12),'4a4038' if i%11 == 5 else 'efe8d8')
q = Loc(p,-1.55,-31.9,sta(-1.55,-31.9),0.)
q.tube((0,0,0),(0,0,.17),.05,'5a4a3a',.055,7)
q.tube((0,0,.15),(0,0,.3),.062,'e6dcc4',.036,7)
lathe(q,0,0,[(.3,.02),(.325,.033),(.36,.026)],'c98d62',7)
lathe(q,0,0,[(.35,.055),(.37,.045),(.43,.018)],'3a322c',8)
q.tube((.08,.0,0),(.07,0,.36),.007,'Lemn',n=4)
q = Loc(p,-1.95,-31.5,0.,2.5)
q.tube((-.07,0,.075),(.06,0,.085),.026,'3a322c',n=6)
q.tube((.06,0,.09),(.12,0,.12),.02,'3a322c',.012,5)
for u in (-.055,.045):
    for v in (-.016,.016):
        q.tube((u,v,.07),(u,v,0),.008,'3a322c',n=3)
q = Loc(p,-5.55,-33.35,0.,.35)                             # the well
q.tube((0,0,-.1),(0,0,.72),.03,'Lemn',.024,6)
for s_ in (-1,1):
    q.tube((0,0,.66),(0,s_*.06,.86),.02,'Lemn',.014,4)
q.tube((-.72,0,.5),(.68,0,1.16),.028,'Lemn',.013,6)
q.block(-.66,0,.49,.18,.1,.1,'8f8a80')
q.tube((.68,0,1.16),(.68,0,.24),.007,'Lemn',n=4)
lathe(q,.68,0,[(-.02,.17),(.15,.17),(.15,.13),(.02,.13)],'Var',12,caps=False)
lathe(q,.68,0,[(.15,.18),(.17,.18),(.17,.12),(.15,.12)],'Piatră',12,caps=False)
q.block(1.42,-.1,.07,.84,.17,.1,'Lemn')
q.block(1.42,-.1,.123,.78,.11,.006,'Bazin')
for x,d,k in ((-7.3,-31.0,1.1),(-6.7,-30.2,.95),(-2.,-29.9,1.)):
    capita(Loc(p,x,d,sta(x,d)),0,0,k)
def vaca(q, ton, pasc=True):
    """A cow, grazing or looking up."""
    rings(q,[[(u,r_*cos(j*pi/4),z+1.2*r_*sin(j*pi/4)) for j in range(8)] for u,r_,z in ((-.17,.03,.2),(-.15,.062,.19),(-.02,.07,.18),(.1,.064,.19),(.15,.035,.21))],ton)
    a = (.24,0,.06) if pasc else (.235,0,.25)
    q.tube((.13,0,.21),a,.036,ton,.024,6)
    q.tube(a,(a[0]+.05,0,a[2]-.025),.024,'e9dcc8',.017,5)
    for u in (-.12,.1):
        for v in (-.036,.036):
            q.tube((u,v,.13),(u,v,-.01),.014,ton,.01,4)


for i,(x,d,t) in enumerate(((-11.6,-23.4,.3),(-12.2,-24.3,2.4),(-11.,-24.9,.9),(-12.6,-26.,.2),(-11.7,-27.3,2.9),(-10.6,-26.3,3.4),(-13.3,-20.6,1.2))):
    vaca(Loc(p,x,d,sta(x,d),t,1.1),('8a5a3c','e6ddcb','5c4334','a8734a')[i%4],i%3 > 0)
x, d, t = drum.at(3.7,.0)                                  # a cart with hay on its way to the gate
q = Loc(p,x,d,float(peste(x,d)),t+pi)
for u in (-.2,.16):
    for s_ in (-1,1):
        q.tube((u,s_*.115,.085),(u,s_*.135,.085),.085,'Lemn',n=10)
q.block(-.02,0,.14,.56,.2,.03,'Lemn')
rings(q,[[(-.02+i*a,j*b,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((.27,.1,.155),(.33,.16,.3),(.26,.13,.4),(.12,.05,.44))],'Fân')
q.tube((.26,0,.13),(.62,0,.13),.01,'Lemn',n=4)
rings(q,[[(u,r*cos(j*pi/4),z+1.15*r*sin(j*pi/4)) for j in range(8)] for u,r,z in ((.44,.03,.19),(.47,.058,.19),(.6,.054,.185),(.7,.062,.2),(.74,.03,.22))],'6b4630')
q.tube((.71,0,.22),(.79,0,.33),.036,'6b4630',.026,6)
q.tube((.79,0,.335),(.87,0,.29),.026,'6b4630',.017,6)
for u in (.49,.69):
    for s_ in (-1,1):
        q.tube((u,s_*.032,.17),(u+.01,s_*.032,0),.014,'4f3323',.011,4)
p.draw('Turma, fântâna și căruța',0,0,0)

HAINE = ('c8483a','3f6fa8','e8c14a','f3efe4','4f8a5b','8a5a9a','d98a4a','e9a0a8')
strollers('Oameni • cetate',5,[(*polar(1.75,a),.3,n) for a,n in ((radians(246),3),(radians(188),2),(radians(308),3),(radians(8),2),(radians(272),2))]+[(*polar(r_,RAVELINE[POARTA]),z,2) for r_,z in ((3.6,.3),(8.6,.39))],HAINE,.2)
strollers('Oameni • faleză',6,[(x,-.02,0.,n) for x,n in ((-15.8,2),(-12.7,3),(-10.6,2),(-8.6,2),(-5.2,3),(-4.1,2),(-2.4,2),(-.6,3),(1.4,2),(3.4,4),(5.7,2),(7.6,2))]
          +[(x,FAL-.14-.3*i,-.04-.09*i,n) for x,i,n in ((-2.6,1,2),(-1.7,3,2),(-.4,0,3),(.6,2,2),(1.7,4,1),(2.5,1,2),(3.8,2,3),(-2.9,4,1),(.1,4,2))]
          +[(x,d,0.,n) for x,d,n in ((-.2,1.35,2),(1.6,1.35,3),(-.1,2.9,3),(1.7,2.9,2),(-3.3,2.1,2),(4.75,2.0,3),(5.4,1.5,2),(6.6,1.7,2),(-5.3,1.2,2),(-7.9,1.25,3),(-9.9,1.25,2),(-13.,1.25,2),(-3.2,3.1,2),(4.9,3.2,2))],HAINE,.2)
strollers('Oameni • ștrand',7,[(*SP.point(u,v)[:2],.07,n) for u,v,n in ((-3.,-.7,2),(-.6,-.65,3),(2.2,-.62,2),(3.1,.2,2),(-4.,.9,1),(-2.,2.05,2),(1.2,2.05,2),(5.8,.2,2),(4.2,-.55,2),(-2.2,-1.45,2),(-4.6,-3.45,2))]
          +[(*SP.point(u,v)[:2],.01,n) for u,v,n in ((.2,-2.6,3),(3.6,-3.3,2),(-6.,2.2,2),(6.9,1.2,2),(5.6,-1.6,3),(-.6,2.9,2),(7.4,2.6,2))],('d8493c','f0b93c','3f8cc4','f4f1e8','c98d62','c98d62','6aa85a'),.2)
strollers('Oameni • maluri',8,[(-7.3,-5.75,.02,2),(-8.6,-6.25,.02,2),(-10.3,-6.75,.02,3),(-6.75,-37.6,.02,2),(-3.9,-37.4,.05,2),(*drum.at(7.2)[:2],.03,2),(*drum.at(sJ+3.,.1)[:2],.03,3),(*ulita.at(3.1)[:2],.03,2),(*ulita.at(8.6)[:2],.03,2)]
          +[(*PONT.point(u,.05)[:2],APA+.115,n) for u,n in ((-1.2,2),(.9,3))]+[(*STR.at(s_,-.62)[:2],.02,2) for s_ in (sC1+3.,sC1+7.4,sC1+13.,sC1+21.,sC1+30.,sC1+38.)],HAINE,.2)

# --- Lamps -------------------------------------------------------------------------------------
group('24  •  Lumini')
def lumina(name, x, d, z, w, tint='ffc47c', size=.08):
    ob = lamp(name,xyz(x,d,z),w,size,tint)
    ob.visible_glossy = False
    return ob


def reflector(a, b, w, size=.22, tint='ffd2a0'):
    lamp('Reflector',xyz(*a),w,size,tint,xyz(*b)).visible_glossy = False


p = city_parts()
for i,(x,d) in enumerate(decalat(zid,-.68)):               # the path on the ramparts, so that the star shows at night
    if i%7 in (0,2,3,4,6):
        felinar(p,x,d,.63,.2)
for u in np.arange(.25,PAL,.36):
    for s_ in (-1,1):
        x, d, z = PA.point(u,s_*.2,.07+.36*4*u/PAL*(1-u/PAL)+.225)
        lathe(p,x,d,[(z-.02,.01),(z,.02),(z+.02,.01)],'Lampion',5)
for u in np.arange(.5,TRL,TRL/9):
    for s_ in (-1,1):
        x, d, z = TR.point(u,s_*.65,.3)
        felinar(p,x,d,z,.5)
STALPI = np.arange(1.6,STR.long-8.,2.2)
for s_ in STALPI:
    if not sC0-.6 < s_ < sC1+.4:
        x, d, _ = STR.at(s_,-.52)
        if in_cadru(x,d,.3) and hypot(x-P0[0],d-P0[1]) > 1.2:
            felinar(p,x,d,sta(x,d),.66)
SAT = [drum.at(s_,.32) for s_ in (5.2,sJ-.7,sJ+3.6,sJ+8.)]+[ulita.at(s_,-.32) for s_ in (3.4,6.,8.7,11.4)]+[alee.at(s_,.3) for s_ in (.9,3.4,6.4,9.6,13.2)]
for x,d,_ in SAT:
    felinar(p,x,d,sta(x,d),.62)
for x,d in ((-19.4,3.45),(-15.2,3.45),(11.1,3.45),(15.6,3.45),(20.2,3.45),(18.2,.62),(21.,.62)):
    felinar(p,x,d,.012,.66)
p.draw('Felinare',0,0,0)

for x in (-15.6,-12.7,-9.9,-7.4,-4.4,-1.4,2.9,5.7,7.8):
    lumina('Faleză • felinar',x,.12,.78,11.)
for x in (-2.1,AX,3.4):
    lumina('Piață • felinar',x,2.05,.92,7.)
PH = Loc(city_parts(),PX,PD,-.02,TURN)
for a,b,w in (((-3.05,-1.12,.05),(-3.05,-.2,1.7),13.),((3.05,-1.12,.05),(3.05,-.2,1.7),13.),((-1.75,-.95,.05),(-1.75,0.,1.5),9.),((1.75,-.95,.05),(1.75,0.,1.5),9.),((0.,-2.,.1),(0.,-.4,1.9),13.),
              ((-1.05,-.35,2.75),(-.25,.4,3.9),8.),((1.05,-.35,2.75),(.25,.4,3.9),8.),((0.,-.6,3.),(0.,.4,5.2),7.)):
    reflector(PH.point(*a),PH.point(*b),w)
TE = Loc(city_parts(),-6.75,1.75,0.,.95)
BR = Loc(city_parts(),5.95,2.75,0.,TURN+.05)
BI = Loc(city_parts(),CX,CD,.3,radians(-22.))
for q,a,b,w in ((TE,(-.7,-1.2,.05),(-.5,.1,1.1),8.),(TE,(.7,-1.2,.05),(.5,.1,1.1),8.),(BR,(-.85,-1.05,.05),(-.15,.2,2.3),11.),(BR,(.85,-1.05,.05),(.15,.2,2.3),11.),
                (BI,(-1.,-2.05,.05),(-.35,-1.,1.4),7.),(BI,(1.,-2.05,.05),(.35,-1.,1.4),7.),(BI,(1.45,.5,.05),(.5,.3,.9),4.)):
    reflector(q.point(*a),q.point(*b),w)
for x,d in ((-4.55,.45),(8.35,.3),(10.8,.1),(-11.1,.45),(-13.5,.4),(-16.,.45)):
    reflector((x,d,.06),(x,d+1.1,1.5),8.,.4)
reflector((-5.9,4.9,2.2),(-4.8,6.6,3.3),12.,.3,'fff0d8')
reflector((7.4,6.2,2.3),(8.6,8.3,3.4),16.,.3,'fff0d8')
for a,b in FARURI:
    reflector(a,b,15.,.5,'ffc98e')
g = spre(RAVELINE[POARTA],0.)
reflector(g.point(.0,-7.1,.5),g.point(0,-5.1,1.0),8.)
lumina('Poartă',*g.point(0,-4.4,.75),2.5)
for a in (188.,308.,68.):
    lumina('Curte • felinar',*polar(2.1,radians(a+20.)),.95,4.5)
for u in (1.4,TRL/2,TRL-1.4):
    lumina('Podul Traian',*TR.point(u,-.75,1.05),7.,'ffd8a8')
for u in (.16*PAL,.84*PAL):
    lumina('Pasarelă',*PA.point(u,0.,1.35),4.,'ffe6c4')
lumina('Bazin',*SP.point(-1.9,.7,.5),6.,'9be6ee',.4)
lumina('Bazin',*SP.point(1.2,.7,.5),6.,'9be6ee',.4)
lumina('Bazin rotund',*SP.point(4.5,.2,.4),3.5,'9be6ee',.3)
lumina('Tobogane',*SP.point(-4.,-3.2,1.2),5.)
for i in (0,2,3,5,6,8,10):
    lumina('Sat • felinar',SAT[i][0],SAT[i][1],.74,7.)
lumina('Club',*Q.point(-.6,-1.,.55),4.)
lumina('Club',*Q.point(.8,-1.,.55),4.)
lumina('Ponton',*PONT.point(-1.3,0.,.75),3.)
for x,d in ((9.4,-.1),(12.9,-1.7),(15.9,-5.),(18.,-9.4),(18.2,-29.),(16.2,-34.),(13.4,-39.),(10.6,-43.)):
    lumina('Mal drept • felinar',x,d,.85,8.)
for x,d in ((-19.4,3.3),(12.4,3.2),(18.2,.4)):
    lumina('Străzi • felinar',x,d,.85,8.)
