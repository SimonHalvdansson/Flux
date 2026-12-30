"""Paderborn. The springs of the Pader with the old mill, and above the roofs the broad west tower of the cathedral.

The camera looks east, bearing 90 degrees: x runs south, d east, and the evening sun stands on the right. From left to right
follow the imperial palace (83 degrees), the cathedral (90), the Abdinghof church (94, nearer), the springs (106, in front)
and the town hall (117). The west fronts turn towards the viewer. The cathedral is turned by 20 degrees, so that the gables on
its sunny south side can be seen, and the palace beside it by a little more. The Pader leaves the picture at the lower left, to
the north-west.

One metre is about 8.5 m at the cathedral, 6.5 m at the Abdinghof church and 4 m beside the water.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

neigung, ziel = 17., 4.2
kipp = radians(neigung)
aim_camera(xyz(0.,-focus*cos(kipp),ziel+focus*sin(kipp)),neigung,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_paving, city_parts
from city_plots import Plots
from civic import archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

plots, los, lens = Plots(), Random(1870), bd.Lens()
DOM, DW = (-.5,-.3), radians(-20.)             # the middle of its west front, and the turn of its axis
OBEN, UNTEN, GRABEN = -1.15, -1.58, -1.32      # the Pader above and below the weirs, and the race below the mill wheel
sommer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','e8c84f','4f8fa8')

for name,tone,shade in (
        ('Putz weiß','f6f0e2','ddd2bd'), ('Putz creme','f2e0b8','d7be90'), ('Putz gelb','ecc060','cf9c3c'), ('Putz rosa','e3a08c','c07c6c'),
        ('Putz grau','c9c8c2','a5a39c'), ('Putz grün','b8c6a6','93a27e'), ('Putz ocker','dda862','b88548'), ('Putz blau','a9bccb','8499ab'),
        ('Stuck','f4ebda','d8cab0'), ('Pflaster','b8a288','8f7c66'), ('Sockelstein','aa9f90','81776b'), ('Beet','6f8046','53623a'), ('Erde','6b5138','4e3a28'),
        ('Kiesweg','d3bd93','b1986c'), ('Holz','8a6442','614430'), ('Holz hell','bd9465','937047'), ('Holz nass','5b4634','3c2d22')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Domstein','d8ccae','a8997a'), ('Domstein hell','eae0c6','c9bb9a'), ('Domstein dunkel','a59a80','7c7259'), ('Pfalzstein','d5d0c2','a49d8c'),
                        ('Abdinghofstein','cfc09c','9f8f6c'), ('Abdinghofstein hell','e4d8ba','c2b28c'), ('Ratsstein','e2c58c','b8965c'), ('Ratsstein hell','f3e6c9','d3c19a'),
                        ('Bruchstein','b3a78f','847a66')):
    surface(name,tone,.78,texture=(shade,(1.5,1.7,2.4),.016))
for name in ('Domstein','Pfalzstein','Abdinghofstein','Bruchstein'):
    city_bond(material(name),course=.12)
city_bond(surface('Ziegel','a5573e',.78,texture=('7b3d2d',(2.1,2.3,2.6),.012)),course=.1)
for name,tone,shade in (('Pfanne rot','bb5636','86382a'), ('Pfanne hell','c96f4c','974a33'), ('Pfanne braun','8f4b37','62312a'), ('Pfanne alt','a5604a','74402f'),
                        ('Pfanne dunkel','6d5650','4b3b38')):
    city_pantiles(name,tone,shade,rib=.14,course=.1)
for name,tone,shade in (('Schiefer','6b7078','4a4e55'), ('Domdach','78857d','56625b')):
    city_bond(surface(name,tone,.62,texture=(shade,(1.2,1.4,2.1),.016)),course=.11)
city_bond(surface('Turmhelm','83a08f',.55,.12,('5d7a6b',(1.6,1.8,1.4),.014)),course=.16)
city_paving(surface('Domplatz','dcc6a2',.82,texture=('b59c78',(1.5,1.7,2.),.014)),.42,.34,DW)
for name,tone,shade in (('Eiche','3b2d26','271e1a'), ('Eiche braun','5b3b2b','3d271d'), ('Eiche rot','6b3429','482219'), ('Eiche grau','5e5852','403c38'), ('Tür','4f6157','36463e')):
    surface(name,tone,.72,texture=(shade,(4.,4.,.8),.01))
surface('Kupfer','86b8a0',.52,.15,('5b907c',(3.1,3.3,1.4),.012))
surface('Gold','efbd55',.3,.65)
surface('Eisen','30363c',.45,.35)
surface('Schall','4a443e',.85)
surface('Tuch','fbf3e2',.75)
surface('Gummi','2b2c2f',.8)
surface('Zink','8d979d',.45,.3)
surface('Findling','b9ad97',.85,texture=('8b8069',(1.6,1.6,1.6),.03))
surface('Moos','8f9468',.9,texture=('6a7048',(2.4,2.4,2.4),.03))


def leuchtend(name, tone, scheibe, **kraft):
    """Glass that glows by itself, with a strength for each time of day."""
    bs = surface(name,scheibe,.26,.2).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft[phase],frame)


leuchtend('Domglas','ffb765','333a48',night=2.1,dusk=1.5,dawn=.3,day=.01,evening=.1)
leuchtend('Ratsglas','ffbd6e','3a3f45',night=2.6,dusk=1.9,dawn=.4,day=.01,evening=.08)
leuchtend('Leuchte','ffdc9c','ffe9bd',night=5.6,dusk=5.4,dawn=3.,day=.35,evening=3.6)
scheiben = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
laden = ('honey','amber','cool','honey','smoke','honey')


class Lage(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from it, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.winkel = turn+(into.winkel if isinstance(into,Lage) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Lage) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def seiten(q, w, l, grenze=-.12):
    """The walls of a body of w x l that show now or on the last tab: number, frame on the wall, length."""
    blick = q.punkt(0.,0.)[0]/focus
    for k in range(4):
        a = q.winkel+k*pi/2
        if cos(a)-blick*sin(a) > grenze:
            f = Lage(q,0.,0.,0.,k*pi/2)
            yield k, Lage(f,0.,-(w if k%2 else l)/2), l if k%2 else w


def feld(f, u0, u1, z0, z1, y, m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f, a, b, w, y, m):
    """A flat timber of width w from a to b, both (u, z), in the plane v = y."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def bogen(w, h, spitz=False, n=4):
    """Outline of an opening from its right foot over the arch to the left one."""
    if spitz:
        rechts = [(w*cos(pi/3*i/n)-w/2,h-.866*w+w*sin(pi/3*i/n)) for i in range(n+1)]
        return [(w/2,0.),*rechts,*((-u,z) for u,z in rechts[-2::-1]),(-w/2,0.)]
    return [(w/2,0.),*((w/2*cos(pi*i/(2*n)),h-w/2+w/2*sin(pi*i/(2*n))) for i in range(2*n+1)),(-w/2,0.)]


def öffnung(f, u, y, z, w, h, glas, m=None, *, rand=.05, vor=.045, spitz=False, n=4, stäbe=0, bank=True):
    """An arched opening with its moulding, mullions and sill."""
    innen, außen = bogen(w,h,spitz,n), bogen(w+2*rand,h+rand,spitz,n)
    f.face([(u+a,y-.01,z+b) for a,b in innen],glas)
    if not m:
        return
    for a,b,A,B in zip(innen,innen[1:],außen,außen[1:]):
        i, j, I, J = ((u+s,z+t) for s,t in (a,b,A,B))
        v = y-vor
        f.face([(i[0],v,i[1]),(I[0],v,I[1]),(J[0],v,J[1]),(j[0],v,j[1])],m)
        f.face([(i[0],v,i[1]),(j[0],v,j[1]),(j[0],y,j[1]),(i[0],y,i[1])],m)
        f.face([(I[0],v,I[1]),(I[0],y,I[1]),(J[0],y,J[1]),(J[0],v,J[1])],m)
    for i in range(stäbe):
        c = ((i+1)/(stäbe+1)-.47)*w
        f.block(u+c,y-.022,z+(h-.6*w)/2,.034,.024,h-.6*w,m)
    if bank:
        f.block(u,y-vor*.6,z-.025,w+2*rand+.05,vor*1.5,.05,m)


def zwilling(f, u, y, z, w, h, m, glas='Schall'):
    """Two small arches under a blind one, a colonnette between them."""
    öffnung(f,u,y,z-.02,w,h+.18,'Domstein dunkel',m,rand=.04,vor=.05,n=3)
    for s in (-1,1):
        f.face([(u+s*.25*w+a,y-.02,z+b) for a,b in bogen(.38*w,h,n=2)],glas)
    f.vertical(u,y-.035,z,z+h-.16*w,.024,m,n=5)


def zahnfries(f, u0, u1, z, y, m, t=.16, h=.12):
    """The small arches of a corbel table, as teeth."""
    n = max(2,round((u1-u0)/t))
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,y-.03,z,.52*(u1-u0)/n,.06,h,m)


def dach(q, w, l, h, rise, m, wand=None, rand='Stuck', *, über=.1, ort=.07, walm=0., dick=.06):
    """A roof over w x l with its wall plate at h and its ridge along u. walm is the share of the gable that is hipped."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, first = a+ort, b+über, h-k*über, h+rise
    g, z = walm*b, h+(1-walm)*rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*g,z),(s*(A-g),0,first),(-s*(A-g),0,first),(-s*A,-s*g,z)] if walm else
               [(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,first),(-s*A,0,first)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],rand)
        if wand:
            q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,s*g,z),(s*a,-s*g,z)] if walm else [(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,first)],wand)
        if walm:
            q.face([(s*A,-s*g,z),(s*A,s*g,z),(s*(A-g),0,first)],m)
            q.face([(s*A,-s*g,z-dick),(s*A,s*g,z-dick),(s*A,s*g,z),(s*A,-s*g,z)],rand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,-t*s*g,z-dick),(s*A,-t*s*g,z),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rand)
    if not walm:
        q.block(0,0,first+.005,2*A,.09,.05,m)


def knauf(q, u, v, z, h, m='Gold', kreuz=False):
    """A ball and a rod on top of a roof, with a cross if asked."""
    q.vertical(u,v,z-.06,z+h,.02*h+.008,m,.012,n=4)
    lathe(q,u,v,[(z+.1*h,.02),(z+.2*h,.11*h),(z+.3*h,.02)],m,6)
    if kreuz:
        q.block(u,v,z+.74*h,.34*h,.03,.05*h,m)


def pult(q, u0, u1, v0, v1, z0, z1, m):
    """A lean-to roof that climbs from u0 to u1."""
    p = [(u0,v0,z0),(u0,v1,z0),(u1,v1,z1),(u1,v0,z1)]
    q.face(p if u0 > u1 else p[::-1],m)


# --- Water and meadows --------------------------------------------------------------------------------------------------------

group('10  •  Paderquellgebiet')


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def glatt(punkte, n=8):
    """A smooth curve through points of any dimension, as an array."""
    p, t = np.array([punkte[0],*punkte,punkte[-1]],float), np.linspace(0.,1.,n,endpoint=False)[:,None]
    return np.concatenate([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(p,p[1:],p[2:],p[3:])]+[p[-1:]])


def arm(pegel_, *punkte):
    """A reach of the Pader at one level: x, d and half its width."""
    return glatt([(*p,pegel_) for p in punkte])


# The springs lie on the right, the river leaves at the lower left. Where one arm ends and the next begins stands a weir.
ARME = [
    arm(OBEN,(5.2,-17.2,1.45),(5.6,-19.1,1.15),(5.1,-20.9,1.7),(3.5,-22.6,2.8),(1.2,-24.1,3.6),(-.3,-26.2,3.),(-.6,-28.4,1.95),(-.7,-30.4,1.75)),
    arm(UNTEN,(-.7,-30.4,1.75),(-.95,-32.4,1.65),(-1.7,-35.4,1.6),(-3.,-38.8,1.7),(-4.2,-42.6,1.85),(-4.9,-47.,1.95),(-5.2,-54.,2.),(-5.2,-72.,2.)),
    arm(-.92,(1.6,-14.7,1.25),(1.45,-16.2,.95),(1.4,-17.5,.85)),
    arm(OBEN,(1.4,-17.5,.85),(1.2,-19.6,1.),(1.1,-22.,1.6)),
    arm(-.98,(13.,-20.6,1.3),(11.6,-21.3,.75),(10.4,-21.7,.7)),
    arm(OBEN,(10.4,-21.7,.7),(8.6,-22.1,.75),(6.6,-22.6,1.),(4.4,-23.,1.6)),
    arm(-1.25,(36.,-23.6,.95),(27.,-25.2,.95),(20.,-27.,.95),(15.6,-28.8,.9),(13.4,-29.7,.9)),
    arm(UNTEN,(13.4,-29.7,.9),(11.,-30.7,.95),(8.6,-32.,1.),(6.2,-34.,1.),(3.8,-36.9,1.05),(1.4,-39.8,1.15),(-1.4,-42.2,1.3),(-4.2,-44.2,1.7)),
    arm(OBEN,(-1.6,-25.,1.),(-2.6,-25.9,.65),(-3.25,-26.23,.55)),
    arm(GRABEN,(-3.25,-26.23,.55),(-4.9,-26.77,.6),(-6.2,-27.7,.65),(-6.8,-29.2,.7),(-6.85,-30.8,.7)),
    arm(UNTEN,(-6.85,-30.8,.7),(-6.7,-32.5,.8),(-5.7,-35.2,.88),(-4.3,-37.6,1.),(-3.3,-39.2,1.3))]
VON, BIS = (np.concatenate(q) for q in ([a[:-1] for a in ARME],[a[1:] for a in ARME]))
WEHRE = [(*a[-1,:2],atan2(b[2,1]-a[-3,1],b[2,0]-a[-3,0]),a[-1,2],a[-1,3],b[0,3]) for a in ARME for b in ARME if np.allclose(a[-1,:3],b[0,:3])]


def ufer(x, d):
    """Distance from the shore, negative in the water, and the level of the nearest reach."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    q, e = np.stack([x.ravel(),d.ravel()],1), BIS-VON
    n, f, w = (e[:,:2]**2).sum(1), np.empty(len(q)), np.empty(len(q))
    for i in range(0,len(q),4000):
        r = q[i:i+4000,None,:]-VON[None,:,:2]
        t = np.clip((r*e[None,:,:2]).sum(2)/n,0.,1.)
        a = np.hypot(r[...,0]-t*e[:,0],r[...,1]-t*e[:,1])-(VON[:,2]+t*e[:,2])
        k, j = a.argmin(1), np.arange(a.shape[0])
        f[i:i+4000], w[i:i+4000] = a[j,k], VON[k,3]
    f, w = f.reshape(x.shape), w.reshape(x.shape)
    for a,b,h,r,oben,unten in WEHRE:
        s, o = (x-a)*cos(h)+(d-b)*sin(h), np.abs((d-b)*cos(h)-(x-a)*sin(h))
        w = np.where((o < r+.6)&(np.abs(s) < .9),oben+(unten-oben)*weich((s+.1)/.4),w)
    return f, w


def kante(x):
    """Where the paved town begins: nearer on the right, where the town hall stands."""
    return -7.-6.8*weich((np.asarray(x,float)-10.4)/2.6)


def wiese(x, d):
    """The lie of the meadows, from the water up to the town and a little up to both sides."""
    d1 = kante(x)
    hang = weich((d-d1+7.6-3.2*weich((x-10.4)/2.6))/(7.6-3.2*weich((x-10.4)/2.6)))
    z = np.interp(d,(-72.,-50.,-36.,-26.,-15.),(-1.36,-1.24,-1.12,-.98,-.8))+.5*weich((np.abs(x+.5)-10.5)/9.)*(1-hang)
    z = z+.035*np.sin(.9*x+.5*d)*np.sin(.6*d-.3*x)*(1-hang)
    return z*(1-hang)-.05*hang


def boden(x, d):
    """The height of the ground."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    f, w = ufer(x,d)
    g = np.maximum(wiese(x,d),w+.16)
    z = np.where(f > 0.,w+.05*weich(f/.14)+(g-w-.05)*weich(f/.95),w-.05-.4*weich(-f/.6))
    return float(z) if z.ndim == 0 else z


def welle(x, d):
    return .008*np.sin(1.9*x-2.6*d+np.sin(.8*x))+.005*np.sin(4.1*x+3.3*d)


def raster(*teile):
    q = np.unique(np.round(np.concatenate([np.arange(*p) for p in teile]),3))
    return q[np.concatenate([[True],np.diff(q) > .1])]


def netz(name, X, D, Z, keep, m, **felder):
    """A height field without the cells that keep leaves out. felder become vertex attributes."""
    n = X.shape[1]
    idx = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i,j in zip(*np.nonzero(keep))]
    used = np.unique(idx)
    new = dict(zip(used.tolist(),range(len(used))))
    ob = mesh(name,[xyz(*p) for p in zip(*(q.ravel()[used].tolist() for q in (X,D,Z)))],[tuple(new[k] for k in q) for q in idx],m,True)
    for label,values in felder.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.broadcast_to(values,X.shape).astype(np.float32).ravel()[used])
    return ob


def ecken(q, how):
    """The highest or lowest corner of every cell."""
    return how(how(q[:-1,:-1],q[1:,:-1]),how(q[1:,1:],q[:-1,1:]))


def rasen():
    """Turf with clover and daisies, and gravel where the attribute Kies says so."""
    g = bd._Graph(surface('Rasen','8fa650',.92,texture=('5f7f39',(1.3,1.3,2.2),.02)))
    gras = g.blend(g.node('MapRange',g.math('MULTIPLY_ADD',g.noise(3.4,4.),.55,g.math('MULTIPLY',g.noise(.36,2.),.45)),.36,.64,0.,1.).outputs[0],color('587a36'),color('8aa44c'))
    dicht = g.node('MapRange',g.noise(.55,2.),.46,.6,0.,1.).outputs[0]
    blüten = g.math('MULTIPLY',dicht,g.node('MapRange',g.noise(9.5,1.),.665,.7,0.,.85).outputs[0])
    gras = g.blend(blüten,gras,color('f4f1e2'))
    kies = g.blend(g.node('MapRange',g.noise(6.5,2.),.4,.6,0.,1.).outputs[0],color('cdbf9c'),color('8a7c62'))
    anteil = g.math('MULTIPLY_ADD',g.noise(1.9,4.),.7,g.math('SUBTRACT',g.node('Attribute',attribute_name='Kies').outputs['Fac'],.35))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',anteil,.42,.62,0.,1.).outputs[0],gras,kies))


rasen()
XS = raster((-34.,-13.,.8),(-13.,14.,.3),(14.,34.1,.8))
DS = raster((-74.,-47.,.7),(-47.,-13.2,.3),(-13.2,-5.4,.6))
X, D = np.meshgrid(XS,DS,indexing='ij')
f, _ = ufer(X,D)                                               # corners near the shore move onto it
e = .02
gx, gd = ((ufer(X+a,D+b)[0]-ufer(X-a,D-b)[0])/(2*e) for a,b in ((e,0.),(0.,e)))
nah = (np.abs(f) < .16)&(X > XS[0])&(X < XS[-1])
X, D = X-np.where(nah,f*gx,0.), D-np.where(nah,f*gd,0.)
f, _ = ufer(X,D)
keep = (ecken(D-kante(X),np.minimum) < .5)&(ecken(f,np.maximum) > -1.5)
netz('Continuous park',X,D,boden(X,D),keep,'Rasen',Kies=np.clip(1.25-f/(.2+.16*np.sin(1.1*X+.7*D)**2),0.,1.)*(f < 1.))

QUELLEN = [(5.3,-17.1,.7),(4.6,-18.2,.5),(1.2,-14.75,.6),(2.15,-15.1,.5),(13.1,-20.4,.65),(12.5,-21.1,.45),(3.2,-21.6,.75),(4.6,-22.9,.55),(.2,-22.6,.6),(1.9,-24.9,.8),(-1.1,-25.4,.6),(3.6,-24.4,.5)]
STEINE = [(4.68+1.32*i/4+.05*sin(2.3*i),-34.55-1.06*i/4+.05*cos(3.1*i)) for i in range(5)]        # stepping stones over the Warme Pader


def wasser():
    """Clear, shallow water: pebbles near the banks, weeds in the middle, foam below the weirs."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .11
    g.bs.inputs['Metallic'].default_value = .1
    base = g.bs.inputs['Base Color']
    tief = base.links[0].from_socket
    rampe = tief.node.color_ramp
    rampe.elements[0].color, rampe.elements[1].color = color('2f7565'),color('6fb096')
    merkmal = lambda name: g.node('Attribute',attribute_name=name).outputs['Fac']
    kraut = g.math('MULTIPLY',merkmal('Kraut'),g.node('MapRange',g.noise(1.5,3.,(1.7,.7,1.)),.5,.62,0.,.85).outputs[0])
    farbe = g.blend(kraut,tief,color('2f5a35'))
    kiesel = g.blend(g.node('MapRange',g.noise(5.4,3.,(1.,1.6,1.)),.36,.64,0.,1.).outputs[0],color('74845a'),color('c5c096'))
    farbe = g.blend(merkmal('Flach'),farbe,kiesel)
    g.set(base,g.blend(merkmal('Quell'),farbe,color('d8f0e4')))
    aus = g.nt.nodes['Material Output'].inputs['Surface']
    flocken = g.node('MapRange',g.noise(1.,2.8,(6.4,4.2,1.)),.26,.56,0.,1.).outputs[0]
    g.set(aus,g.node('MixShader',g.math('MULTIPLY',merkmal('Gischt'),flocken),aus.links[0].from_socket,g.node('BsdfDiffuse',color('eff5f1')).outputs[0]).outputs[0])

    X, D = np.meshgrid(np.arange(-9.6,36.,.2),np.arange(-72.,-13.3,.2),indexing='ij')
    f, w = ufer(X,D)
    keep = ecken(f,np.minimum) < .12
    for x,d,r in QUELLEN:                                      # each spring head has a finer disc of its own
        keep &= np.hypot(X[:-1,:-1]+.1-x,D[:-1,:-1]+.1-d) > r-.24
    gischt = np.zeros_like(X)
    for a,b,h,r,oben,unten in WEHRE:
        s, o = (X-a)*cos(h)+(D-b)*sin(h), (D-b)*cos(h)-(X-a)*sin(h)
        fall = np.clip(2.1*np.exp(-(np.maximum(0.,s)/(.75*r))**1.1)*weich((s+.26)/.2),0.,1.)
        bahnen = .5+.5*np.sin(5.3*o+1.4*np.sin(1.1*s))
        fall = np.maximum(fall,.8*bahnen*np.exp(-(np.maximum(0.,s-.6)/(1.7*r))**2)*(s > .4))
        gischt = np.maximum(gischt,fall*(np.abs(o) < r+.25)*(s > -.4)*(s < 6.*r))
    for x,d in STEINE:
        gischt = np.maximum(gischt,.5*np.exp(-((X-x-.05)**2+(D-d+.14)**2)/.04))
    gischt = np.maximum(gischt,.24*np.exp(-(f/.07)**2)*(.5+.5*np.sin(3.1*X+2.*D)))
    netz('Pader',X,D,w+welle(X,D)+.03*gischt*np.sin(9.*X+5.*D)*(gischt > .5),keep,'Fjord',Gischt=gischt,Flach=.92*weich(1.+f/(.55+.4*np.sin(.8*X-.5*D)**2)),Kraut=weich((-f-.35)/.5),Quell=0.)
    n, k = 12, 24
    for x,d,r in QUELLEN:
        R, A = np.meshgrid(r*np.linspace(0.,1.,n+1),np.linspace(0.,tau,k+1),indexing='ij')
        X, D, t = x+R*np.cos(A), d+R*np.sin(A), R/r
        f, w = ufer(X,D)
        ring = .5+.5*np.cos(tau*R/.19)
        Z = w+welle(X,D)+.009*(1-t)+.055*np.exp(-(R/.13)**2)+.013*ring*(1-t)
        netz('Quelltopf',X,D,Z,np.ones((n,k),bool),'Fjord',Gischt=.5*np.exp(-(R/.1)**2),Flach=.92*weich(1.+f/.6)*.6,Kraut=0.,Quell=np.clip((.34+.5*ring)*(1-t)**.7+.3*np.exp(-(R/.2)**2),0.,.9))


wasser()


def platte(name, m, *flächen, z=.0):
    """Flat ground of one paving, every area a polygon of (x, d), counterclockwise."""
    b = city_parts()
    for q in flächen:
        b.face([(x,d,z) for x,d in q],m)
    b.draw(name,0,0,0)


b = city_parts()                                               # the paved town
xs = [-36.,-30.,-24.,-18.,-12.,-6.,-1.,.25,2.,6.,10.4,11.,11.6,12.2,12.8,13.4,18.,24.,30.,36.]
for u,v in zip(xs,xs[1:]):
    reihen = [[float(kante(x))-.25+(17.9-float(kante(x)))*i/6 for i in range(7)] for x in (u,v)]
    for (a,e),(b_,c) in zip(zip(reihen[0],reihen[0][1:]),zip(reihen[1],reihen[1][1:])):
        b.face([(u,a,0.),(v,b_,0.),(v,c,0.),(u,e,0.)],'Pflaster')
b.draw('Road bed',0,0,0)


def weg(name, m, linie, b, höhe=.045, n=8):
    """A path of width b along points in the park. It follows the ground."""
    q = glatt(linie,n)
    t = np.gradient(q,axis=0)
    t /= np.hypot(*t.T)[:,None]
    P = np.stack([q+o*b/2*np.stack([t[:,1],-t[:,0]],1) for o in (-1.12,-1.,0.,1.,1.12)],1)
    Z = boden(P[...,0],P[...,1])
    mitte = Z[:,1:4].mean(1)[:,None]
    Z = np.concatenate([Z[:,:1]-.06,mitte*.7+Z[:,1:4]*.3+höhe,Z[:,4:]-.06],1)
    vs = [xyz(*p) for p in np.concatenate([P,Z[...,None]],2).reshape(-1,3).tolist()]
    mesh(name,vs,[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(len(q)-1) for j in range(4)],m,True)
    return q


LINKS = weg('Towpath','Kiesweg',[(-8.6,-72.),(-8.5,-54.),(-8.4,-46.),(-8.8,-41.),(-9.7,-36.5),(-10.2,-32.4),(-9.9,-28.),(-9.2,-24.),(-7.6,-21.2),(-5.,-19.8),(-2.6,-18.4),(-1.2,-16.),(-1.15,-13.2),(-1.2,-10.4),(-1.1,-7.4)],.95)
RECHTS = weg('Towpath','Kiesweg',[(5.6,-72.),(5.4,-54.),(5.,-47.),(5.3,-43.),(7.2,-39.6),(9.4,-36.4),(10.9,-33.2)],.95)
weg('Towpath','Kiesweg',[(11.2,-28.6),(11.2,-26.),(10.5,-23.4)],.9)
weg('Towpath','Kiesweg',[(9.9,-20.5),(9.9,-18.6),(9.,-16.8),(8.1,-15.5)],.9)
weg('Towpath','Kiesweg',[(-9.9,-34.6),(-8.6,-34.9),(-7.2,-34.95)],.62)
weg('Towpath','Kiesweg',[(-4.8,-34.9),(-4.3,-34.85),(-3.6,-34.75)],.62)
weg('Towpath','Kiesweg',[(.6,-34.3),(1.9,-33.7),(3.2,-33.6),(4.,-33.9),(4.5,-34.36)],.62)
weg('Towpath','Kiesweg',[(6.18,-35.84),(7.1,-36.7),(8.5,-37.6)],.62)


# --- The cathedral ------------------------------------------------------------------------------------------------------------

group('11  •  Dom')


def turm(q, w, l, h, simse, m, hell, sockel=.3):
    """The shaft of a tower with its plinth and string courses."""
    q.block(0,0,h/2,w,l,h,m)
    q.block(0,0,sockel/2,w+.16,l+.16,sockel,hell)
    for z,o,t in simse:
        q.block(0,0,z,w+o,l+o,t,hell)


quadrat = lambda r,s: [(r*max(-1,min(1,s*cos(pi/8+i*pi/4))),r*max(-1,min(1,s*sin(pi/8+i*pi/4)))) for i in range(8)]


def dom(q):
    """The cathedral. u runs south along the west front, v east along the nave. One unit is 8.5 m."""
    m, hell, dunkel, dach_ = 'Domstein', 'Domstein hell', 'Domstein dunkel', 'Domdach'
    T, H = 2.75, 6.6
    t = Lage(q,0,T/2)
    turm(t,T,T,H,((1.15,.1,.08),(2.35,.08,.07),(3.45,.1,.08),(4.45,.08,.07),(5.45,.08,.07),(H,.24,.18)),m,hell,.34)
    for k in (0,1,3):
        f = Lage(Lage(t,0,0,0,k*pi/2),0,-T/2)
        for s in (-1,1):
            f.block(s*(T/2-.17),-.03,H/2,.3,.08,H-.02,m)
        zahnfries(f,-1.02,1.02,H-.2,0,hell,.17,.14)
        for z,n in ((3.6,3),(4.6,3),(5.6,3)):                  # the rows of coupled openings
            for i in range(n):
                zwilling(f,(i-(n-1)/2)*.68,0,z,.5,.56,hell)
        for u in (-.5,.5):
            zwilling(f,u,0,2.52,.46,.54,hell)
        if k == 0:
            öffnung(f,0,0,1.36,.4,.72,'Domglas',hell,rand=.07,n=4)
            for w,h,vor in ((1.06,1.02,.12),(.78,.86,.075)):
                öffnung(f,0,-.008*(w < 1.),.03,w,h,'Eiche braun' if w < 1. else dunkel,hell,rand=.08,vor=vor,bank=False)
    for s in (-1,1):                                           # the round stair towers
        u, v = s*(T/2+.27), .66
        lathe(q,u,v,[(0,.5),(.3,.5),(.33,.46),(4.05,.46)],m,16)
        for z in (1.15,2.35,3.45):
            lathe(q,u,v,[(z-.035,.49),(z+.035,.49)],hell,16)
        lathe(q,u,v,[(4.,.5),(4.1,.55),(4.16,.55)],hell,16)
        lathe(q,u,v,[(4.16,.58),(4.4,.42),(5.3,.02)],'Turmhelm',16)
        knauf(q,u,v,5.27,.34)
        for i,z in enumerate((.75,1.6,2.8,3.62)):
            a = Lage(q,u,v,0,s*(.18+.2*(i%2)))
            feld(a,-.05,.05,z,z+.34,-.475,'Schall')
    rings(t,[[(u,v,z) for u,v in quadrat(r,s)] for z,r,s in ((H+.09,1.5,2.6),(H+.2,1.42,2.6),(H+.62,1.08,1.5),(H+1.,.9,1.08),(10.15,.03,1.08))],'Turmhelm')
    for a in (-1,1):                                           # four ornamental turrets around the spire
        for b in (-1,1):
            u, v = a*(T/2-.2), b*(T/2-.2)
            lathe(t,u,v,[(H+.05,.25),(H+.82,.25)],hell,8,pi/8)
            lathe(t,u,v,[(H+.8,.31),(H+.88,.31)],m,8,pi/8)
            lathe(t,u,v,[(H+.88,.31),(H+1.75,.015)],'Turmhelm',8,pi/8)
            knauf(t,u,v,H+1.72,.26)
            for i in range(8):
                feld(Lage(t,u,v,0,i*pi/4),-.05,.05,H+.3,H+.7,-.236,'Schall')
    for k in (0,1,3):                                          # hatches in the spire
        f = Lage(t,0,0,0,k*pi/2)
        for z in (8.05,9.):
            r = .9*(10.15-z)/2.55*cos(pi/8)+.03
            f.block(0,-r+.02,z+.09,.17,.18,.2,hell)
            feld(f,-.05,.05,z+.02,z+.17,-r-.075,'Schall')
            polygon(f,[(-.12,z+.19),(.12,z+.19),(0,z+.36)],-r-.09,.24,'Turmhelm')
    lathe(t,0,0,[(10.06,.03),(10.12,.1),(10.22,.1),(10.28,.03)],'Gold',8)        # the double cross
    t.block(0,0,10.62,.05,.05,.76,'Gold')
    t.block(0,0,10.62,.42,.045,.05,'Gold')
    t.block(0,0,10.8,.26,.045,.05,'Gold')

    h, rise = 2.7, 1.72
    def querhaus(v, breit, tief):
        q.block(0,v,h/2,breit,tief,h,m)
        dach(Lage(q,0,v),breit,tief,h,rise,dach_,m,hell,ort=.05,über=.07)
        for s,k in ((1,1),(-1,3)):
            f = Lage(Lage(q,0,v,0,k*pi/2),0,-breit/2)
            f.block(0,-.04,.14,tief+.05,.1,.28,hell)
            f.block(0,-.03,1.05,tief-.3,.07,.07,hell)
            for e in (-1,1):
                f.block(e*(tief/2-.1),-.07,h/2,.22,.18,h,m)
                f.vertical(e*(tief/2-.1),-.07,h,h+.5,.09,hell,.01,n=4)
            öffnung(f,0,0,1.16,.92,1.62,'Domglas',hell,rand=.08,vor=.07,spitz=True,stäbe=2)
            archivolt(f,0,-.05,3.36,.24,.24,.06,.06,hell,14,0,2*pi)
            f.face([(.24*cos(i*pi/6),-.012,3.36+.24*sin(i*pi/6)) for i in range(12)],'Domglas')
    v0 = T+1.02
    querhaus(v0,5.3,2.04)
    f = Lage(q,0,T)
    for s in (-1,1):
        öffnung(f,s*2.41,0,.95,.26,1.3,'Domglas',hell,rand=.05,spitz=True)
        f.block(s*2.4,-.03,h-.05,.5,.08,.09,hell)
    n, b = 3, 1.6
    v1 = v0+1.02
    q.block(0,v1+n*b/2,h/2,4.1,n*b,h,m)
    dach(Lage(q,0,v1+n*b/2,0,pi/2),n*b+.1,4.1,h,rise,dach_,None,hell,ort=0.,über=.07)
    for s,k in ((1,1),(-1,3)):                                 # a gable over every bay of the hall
        f = Lage(Lage(q,0,v1+n*b/2,0,k*pi/2),0,-2.05)
        f.block(0,-.035,.14,n*b,.09,.28,hell)
        for i in range(n):
            c = (i-1)*b
            polygon(f,[(c-.7,h-.06),(c+.7,h-.06),(c,h+1.24)],-.06,.12,m)
            for e in (-1,1):
                balken(f,(c+e*.76,h-.08),(c,h+1.32),.09,-.075,hell)
                v = [(c+e*.74,-.02,h),(c,-.02,h+1.25),(c,1.49,h+1.25),(c+e*.74,0,h)]
                f.face(v if e > 0 else v[::-1],dach_)
            öffnung(f,c,0,.62,.86,1.98,'Domglas',hell,rand=.07,vor=.06,spitz=True,stäbe=2)
            archivolt(f,c,-.09,h+.42,.17,.17,.05,.05,hell,12,0,2*pi)
            f.face([(c+.17*cos(j*pi/5),-.068,h+.42+.17*sin(j*pi/5)) for j in range(10)],dunkel)
            knauf(f,c,-.01,h+1.26,.3,hell)
        for i in range(n+1):
            c = (i-1.5)*b
            f.block(c,-.16,1.15,.2,.34,2.3,m)
            f.face([(c-.1,-.33,2.3),(c+.1,-.33,2.3),(c+.1,0,2.66),(c-.1,0,2.66)],hell)
    v2 = v1+n*b+.98
    querhaus(v2,5.6,1.96)
    q.block(0,v2+.98+.95,h/2-.05,3.,1.9,h-.1,m)
    dach(Lage(q,0,v2+1.93,0,pi/2),1.9,3.,h-.1,1.5,dach_,m,hell,ort=.05)
    f = Lage(Lage(q,0,v2+1.93,0,pi/2),0,-1.5)
    for c in (-.45,.45):
        öffnung(f,c,0,.7,.42,1.5,'Domglas',hell,spitz=True,stäbe=1,rand=.05)
    g = Lage(q,3.1,v0,0,pi/2)                                  # the porch on the south side
    g.block(0,0,.5,1.7,.95,1.,m)
    dach(g,1.7,.95,1.,.55,dach_,m,hell,ort=.04)
    for c in (-.42,.42):
        öffnung(g,c,-.475,.05,.5,.76,dunkel,hell,rand=.06)


p = city_parts()
dom(Lage(p))
p.draw('Dom',*DOM,0.,DW)


def dort(a, b):
    """A place in the grid of the cathedral: a to the south of the middle of its west front, b to the east."""
    return DOM[0]+a*cos(DW)-b*sin(DW), DOM[1]+a*sin(DW)+b*cos(DW)


plots.reserve(*dort(.1,6.6),7.,14.6,DW,fixed=True)


group('12  •  Kaiserpfalz')


def pfalz(q):
    """The hall of the imperial palace, rebuilt on its old walls: long, plain, with small round arches. u runs along the hall."""
    m, hell, w, l, h = 'Pfalzstein', 'Domstein hell', 5.6, 2., 1.85
    q.block(0,0,h/2,w,l,h,m)
    q.block(0,0,.08,w+.08,l+.08,.16,hell)
    dach(q,w,l,h,1.12,'Pfanne alt',m,hell,ort=.06,über=.09)
    for k in (0,3,1):
        f = Lage(Lage(q,0,0,0,k*pi/2),0,-(l if k == 0 else w)/2)
        if k == 0:
            for i in range(7):
                u = (i-3)*.76
                zwilling(f,u,0,1.02,.4,.46,hell,'Domglas')
                if i in (0,2,6):
                    öffnung(f,u,0,.34,.16,.34,'Domglas',hell,rand=.04,n=3)
            öffnung(f,.76,0,.02,.34,.6,'Eiche braun',hell,rand=.06,bank=False)
        else:
            for u,h_ in ((-.5,.5),(0,.62),(.5,.5)):
                öffnung(f,u,0,1.,.24,h_,'Domglas',hell,rand=.05,n=3)
            öffnung(f,0,0,2.1,.2,.4,'Domglas',hell,rand=.05,n=3)
            öffnung(f,0,0,.02,.4,.66,'Eiche braun',hell,rand=.07,bank=False)


def kapelle(q):
    """The small chapel of St Bartholomew between palace and cathedral."""
    q.block(0,0,.5,1.7,1.1,1.,'Pfalzstein')
    dach(q,1.7,1.1,1.,.6,'Schiefer','Pfalzstein','Domstein hell',ort=.04)
    for k,s in ((0,1.1),(3,1.7)):
        f = Lage(Lage(q,0,0,0,k*pi/2),0,-s/2)
        for u in ((-.5,0,.5) if k == 0 else (0,)):
            öffnung(f,u,0,.42,.16,.34,'Domglas','Domstein hell',rand=.04,n=3)


p = city_parts()
PFALZ, PW = (-6.9,4.3), radians(56.)
pfalz(Lage(p,*PFALZ,0.,PW))
kapelle(Lage(p,-4.2,3.9,0.,radians(66.)))
p.draw('Kaiserpfalz',0,0,0)
plots.reserve(*PFALZ,6.2,2.6,PW,fixed=True)
plots.reserve(-4.2,3.9,2.,1.5,radians(66.),fixed=True)


group('13  •  Abdinghofkirche')


def pyramide(q, u, v, z, a, h, m='Schiefer', kreuz=True):
    """The pointed roof of a square tower."""
    rings(q,[[(u+s*r,v+t*r,z_) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z_,r in ((z,a+.09),(z+.07,a+.07),(z+.3,a-.12),(z+h,.02))],m)
    knauf(q,u,v,z+h-.03,.42,kreuz=kreuz)


def abdinghof(q):
    """The Abdinghof church, a plain basilica behind two square towers. u runs south, v east. One unit is 6.5 m."""
    m, hell, a = 'Abdinghofstein', 'Abdinghofstein hell', 1.16
    for s in (-1,1):
        t = Lage(q,s*1.2,a/2)
        turm(t,a,a,4.05,((1.35,.07,.06),(2.45,.07,.06),(3.2,.07,.06),(4.05,.16,.12)),m,hell,.24)
        for k in (0,1,3):
            f = Lage(Lage(t,0,0,0,k*pi/2),0,-a/2)
            for e in (-1,1):
                f.block(e*(a/2-.07),-.02,2.02,.13,.05,4.,m)
            for u in (-.24,.24):
                zwilling(f,u,0,3.32,.34,.5,hell)
            zwilling(f,0,0,2.58,.38,.46,hell)
            for z in (1.6,.7):
                öffnung(f,0,0,z,.11,.36,'Schall',hell,rand=.035,n=3)
        pyramide(t,0,0,4.1,a/2,1.72)
    f = Lage(q,0,.12)
    f.block(0,.3,1.3,1.24,.6,2.6,m)
    polygon(f,[(-.62,2.6),(.62,2.6),(0,3.36)],0.,.6,m)
    for s in (-1,1):
        balken(f,(s*.62,2.6),(0,3.42),.08,-.02,hell)
    for w,h,vor in ((.74,1.,.1),(.52,.86,.06)):
        öffnung(f,0,-.008*(w < .7),.03,w,h,'Eiche rot' if w < .7 else 'Domstein dunkel',hell,rand=.06,vor=vor,bank=False)
    for u,h in ((-.32,.52),(0,.66),(.32,.52)):
        öffnung(f,u,0,1.42,.2,h,'Domglas',hell,rand=.04,n=3)
    archivolt(f,0,-.05,2.55,.15,.15,.05,.05,hell,12,0,2*pi)
    f.face([(.15*cos(i*pi/5),-.012,2.55+.15*sin(i*pi/5)) for i in range(10)],'Domglas')
    q.block(0,4.2,1.15,2.3,6.2,2.3,m)
    dach(Lage(q,0,4.2,0,pi/2),6.2,2.3,2.3,1.02,'Schiefer',m,hell,ort=.03,über=.07)
    q.block(0,4.3,.55,3.9,6.,1.1,m)
    for s in (-1,1):
        pult(q,s*2.02,s*1.15,1.3,7.3,1.07,1.66,'Schiefer')
        f = Lage(Lage(q,0,4.3,0,s*pi/2),0,-1.95)
        g = Lage(Lage(q,0,4.3,0,s*pi/2),0,-1.15)
        for i in range(5):
            öffnung(f,(i-2)*1.1,0,.42,.22,.46,'Domglas',hell,rand=.04,n=3)
            öffnung(g,(i-2)*1.1,0,1.76,.2,.4,'Domglas',hell,rand=.04,n=3)
        zahnfries(g,-3.,3.,2.2,0,hell,.18,.1)
    q.block(0,8.1,1.1,4.1,1.7,2.2,m)
    dach(Lage(q,0,8.1),4.1,1.7,2.2,.95,'Schiefer',m,hell,ort=.05)
    f = Lage(Lage(q,0,8.1,0,pi/2),0,-2.05)
    for u in (-.36,.36):
        öffnung(f,u,0,.9,.24,.7,'Domglas',hell,rand=.05,n=3)
    lathe(q,0,8.95,[(0,1.),(1.9,1.)],m,12)
    lathe(q,0,8.95,[(1.86,1.08),(2.7,.04)],'Schiefer',12)


p = city_parts()
ABDINGHOF, AW = (6.3,-9.7), radians(-7.)
abdinghof(Lage(p,*ABDINGHOF,0.,AW))
p.draw('Abdinghofkirche',0,0,0)
plots.reserve(ABDINGHOF[0]-4.8*sin(AW),ABDINGHOF[1]+4.8*cos(AW),4.4,10.4,AW,fixed=True)


group('14  •  Rathaus und Gaukirche')


def schweifgiebel(f, w, z, rise, y, dick, wand, rand, stufen=3):
    """A gable of the Weser Renaissance: storeys that step in with scrolls, obelisks on their shoulders and a small pediment."""
    a, breit, r = w/2, (1.,.7,.42,.17)[-stufen-1:] if stufen == 3 else (1.,.56,.2), [(w/2,z)]
    hoch = .9*rise/stufen
    for i in range(stufen):
        b, c, h = a*breit[i], a*breit[i+1], z+i*hoch
        r += [(b,h+.34*hoch)]+[(c+(b-c)*(1-sin(t*pi/8)),h+(.34+.66*(1-cos(t*pi/8)))*hoch) for t in range(1,5)]
        for s in (-1,1):
            f.vertical(s*(b-.055),y+dick/2,h+.34*hoch,h+.34*hoch+.4,.055,rand,.012,n=4)
            kurve_ = [(b,h+.34*hoch)]+r[-4:]
            for p_,q_ in zip(kurve_,kurve_[1:]):
                f.tube((s*p_[0],y+.02,p_[1]),(s*q_[0],y+.02,q_[1]),.032,rand,n=4)
        f.block(0,y-.02,h+hoch,2*c+.14,.07,.05,rand)
        f.block(0,y-.015,h+.03,2*b+.03,.05,.06,rand)
    polygon(f,[*r,*((-u,h) for u,h in r[::-1])],y,dick,wand)
    polygon(f,[(-a*breit[-1]-.07,z+.9*rise),(a*breit[-1]+.07,z+.9*rise),(0,z+rise)],y-.03,dick+.06,rand)
    f.vertical(0,y+dick/2,z+.98*rise,z+rise+.36,.05,rand,.01,n=4)


def kreuzfenster(f, u, y, z, w, h, rand='Ratsstein hell', glas='Ratsglas'):
    """A mullioned window of the town hall."""
    feld(f,u-w/2-.035,u+w/2+.035,z-.035,z+h+.035,y-.012,rand)
    feld(f,u-w/2,u+w/2,z,z+h,y-.021,glas if los.random() < .75 else 'smoke')
    feld(f,u+.02*w-.014,u+.02*w+.014,z,z+h,y-.029,rand)
    feld(f,u-w/2,u+w/2,z+.6*h-.013,z+.6*h+.013,y-.0295,rand)
    f.block(u,y-.035,z-.05,w+.12,.08,.035,rand)


def rathaus(q):
    """The town hall with its three gables: the great one, and one over each of the two bays on their arcades."""
    m, hell, s, w, l = 'Ratsstein', 'Ratsstein hell', .74, 4.7, 4.8
    h = 3*s
    q.block(0,0,h/2,w,l,h,m)
    q.block(0,0,.08,w+.08,l+.08,.16,'Sockelstein')
    dach(Lage(q,0,.12,0,pi/2),l-.24,w,h,2.5,'Pfanne braun',m,hell,ort=0.,über=.08)
    for k,f,span in seiten(q,w,l):
        for j in (1,2):
            f.block(0,-.02,j*s,span+.04,.07,.06,hell)
        f.block(0,-.03,h,span+.08,.09,.08,hell)
        if k == 0:
            schweifgiebel(f,w,h,3.1,-.03,.24,m,hell)
            for i,u in enumerate((-1.35,-.45,.45,1.35)):
                kreuzfenster(f,u,-.03,h+.24,.4,.52)
            for u in (-.62,0.,.62):
                kreuzfenster(f,u,-.03,h+1.16,.32,.48)
            kreuzfenster(f,0.,-.03,h+2.05,.3,.4)
            for j in (1,2):
                for u in (-.42,.42):
                    kreuzfenster(f,u,0.,(j+.22)*s,.42,.42)
            öffnung(f,0,0,.03,.56,.62,'Eiche braun',hell,rand=.09,vor=.08,bank=False)
        else:
            for j in range(3):
                for i in range(5):
                    kreuzfenster(f,(i-2)*.88,0.,(j+.24)*s,.36,.42)
    for t in (-1,1):
        g = Lage(q,t*1.5,-l/2-.34)
        b, tief = 1.45, .7
        g.block(0,0,(h+s)/2,b,tief,h-s,m)
        g.block(0,.2,s/2,b-.2,.2,s,'6b5a46')
        for u in (-b/2+.1,0.,b/2-.1):                          # the arcade below the bay
            lathe(g,u,-tief/2+.1,[(0,.1),(.06,.1),(.08,.07),(s-.2,.06),(s-.16,.1),(s-.08,.1)],hell,8)
        f = Lage(g,0,-tief/2)
        f.block(0,.05,s-.03,b+.04,.14,.12,hell)
        for u in (-.33,.33):
            archivolt(f,u,-.02,s-.3,.25,.2,.05,.1,hell,8)
        for j in (1,2):
            for u in (-.44,0.,.44):
                kreuzfenster(f,u,0.,(j+.22)*s,.3,.42)
            f.block(0,-.015,(j+.04)*s,b+.03,.05,.06,hell)
        f.block(0,-.03,h,b+.08,.09,.08,hell)
        schweifgiebel(f,b,h,1.5,-.02,.16,m,hell,2)
        kreuzfenster(f,0.,-.02,h+.2,.34,.42)
        r = Lage(g,0,.3,0,pi/2)
        dach(r,1.1,b,h,.95,'Pfanne braun',None,hell,ort=0.,über=.05)
    for u in (-.9,1.1):
        q.block(u,.9,h+1.9,.24,.34,1.5,'Ziegel')
        q.block(u,.9,h+2.67,.3,.4,.06,'Sockelstein')


def gaukirche(q):
    """The Gaukirche on the south side of the cathedral square, with its eight-sided tower."""
    m, hell = 'Pfalzstein', 'Domstein hell'
    q.block(0,2.3,.85,2.4,4.6,1.7,m)
    dach(Lage(q,0,2.3,0,pi/2),4.6,2.4,1.7,1.25,'Pfanne alt',m,hell,ort=.05)
    q.block(0,3.6,.85,3.7,1.4,1.7,m)
    dach(Lage(q,0,3.6),3.7,1.4,1.7,1.1,'Pfanne alt',m,hell,ort=.05)
    lathe(q,0,3.6,[(1.8,.86),(4.,.86)],m,8,pi/8)
    for z in (3.1,4.):
        lathe(q,0,3.6,[(z-.04,.91),(z+.04,.91)],hell,8,pi/8)
    for i in range(8):
        zwilling(Lage(q,0,3.6,0,i*pi/4),0,-.86*cos(pi/8),3.28,.4,.46,hell)
    lathe(q,0,3.6,[(4.04,.98),(4.14,.94),(5.6,.03)],'Schiefer',8,pi/8)
    knauf(q,0,3.6,5.56,.5,kreuz=True)
    f = Lage(q,0,0)
    öffnung(f,0,0,.03,.5,.86,'Eiche braun',hell,rand=.09,vor=.08,bank=False)
    öffnung(f,0,0,1.16,.42,.7,'Domglas',hell,rand=.07)
    for u in (-.75,.75):
        öffnung(f,u,0,.7,.22,.7,'Domglas',hell,rand=.05,n=3)
        f.block(u*1.5,-.03,.85,.14,.08,1.7,hell)
    f.block(0,-.03,1.68,2.5,.09,.09,hell)


RATHAUS, RW = (17.6,-8.4), radians(-13.)
p = city_parts()
rathaus(Lage(p,*RATHAUS,0.,RW))
p.draw('Rathaus',0,0,0)
plots.reserve(*RATHAUS,5.4,6.4,RW,fixed=True)
GAU, GW = (11.2,2.6), radians(-10.)
p = city_parts()
gaukirche(Lage(p,*GAU,0.,GW))
p.draw('Gaukirche',0,0,0)
plots.reserve(GAU[0]-2.4*sin(GW),GAU[1]+2.4*cos(GW),4.2,5.4,GW,fixed=True)


# --- Houses -------------------------------------------------------------------------------------------------------------------

group('15  •  Fachwerk am Wasser')
gefache = ('Putz weiß','Putz weiß','Putz creme','Putz weiß','Putz creme','Putz ocker','Ziegel','Putz weiß')
putze = ('Putz creme','Putz weiß','Putz ocker','Putz grau','Putz rosa','Putz grün','Putz gelb','Putz blau','Ziegel','Putz creme')
hölzer = ('Eiche','Eiche','Eiche','Eiche braun','Eiche rot','Eiche grau')
pfannen = ('Pfanne rot','Pfanne rot','Pfanne hell','Pfanne braun','Pfanne alt','Pfanne hell','Pfanne rot','Pfanne dunkel')
farben = ('b5452f','d8a13c','3f6f62','8f4c39','3d5f86')


def fenster(f, u, y, z, w, h, rahmen='Stuck', fein=True, glas=None):
    """A window in the wall v = y, with sash bars if there is time."""
    feld(f,u-w/2-.028,u+w/2+.028,z-.03,z+h+.028,y-.011,rahmen)
    feld(f,u-w/2,u+w/2,z,z+h,y-.02,glas or los.choice(scheiben))
    if fein:
        feld(f,u+.04*w-.01,u+.04*w+.01,z,z+h,y-.027,rahmen)
        feld(f,u-w/2,u+w/2,z+.6*h-.01,z+.6*h+.01,y-.0275,rahmen)


def dachhaus(q, u, v, z, w, f, k, dach_, wand, glas=None, pult_=False):
    """A dormer whose front foot stands at (u, v, z) on a slope of pitch k that climbs along v."""
    back, crest = v+f/k, f+.55*w
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wand)
    feld(q,u-.33*w,u+.33*w,z+.14*f,z+.88*f,v-.012,glas or los.choice(scheiben))
    feld(q,u+.03*w-.01,u+.03*w+.01,z+.14*f,z+.88*f,v-.019,'Stuck')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    e = w/2+.05
    if pult_:
        # A shed dormer: its roof is a flatter piece of the slope.
        t = f/(k-.5*k)
        q.face([(u-e,v-.07,z+f),(u+e,v-.07,z+f),(u+e,v+t,z+f+.5*k*t+.02),(u-e,v+t,z+f+.5*k*t+.02)],dach_)
        q.face([(u-e,v-.07,z+f-.05),(u+e,v-.07,z+f-.05),(u+e,v-.07,z+f),(u-e,v-.07,z+f)],'Stuck')
        for s in (-1,1):
            p = [(u+s*w/2,v,z+f),(u+s*w/2,back,z+f),(u+s*w/2,v+t,z+f+.5*k*t)]
            q.face(p if s > 0 else p[::-1],wand)
        return
    q.face([(u-w/2,v,z+f),(u+w/2,v,z+f),(u,v,z+crest-.02)],wand)
    o, ridge = z+f-.05, v+crest/k
    q.face([(u+e,v-.07,o),(u+e,back,o),(u,ridge,z+crest),(u,v-.07,z+crest)],dach_)
    q.face([(u,v-.07,z+crest),(u,ridge,z+crest),(u-e,back,o),(u-e,v-.07,o)],dach_)


def markise(f, u, y, z, w, tief, farbe, hell='Tuch', n=None):
    """A striped awning over a shop or a stall."""
    n = n or max(3,round(w/.17))
    for i in range(n):
        a, b, m = u+w*(i/n-.5), u+w*((i+1)/n-.5), farbe if i%2 else hell
        f.face([(a,y-tief,z-.2),(b,y-tief,z-.2),(b,y,z),(a,y,z)],m)
        f.face([(a,y-tief,z-.29),(b,y-tief,z-.29),(b,y-tief,z-.2),(a,y-tief,z-.2)],m)


def kasten(f, u, y, z, w):
    """A window box with flowers."""
    f.block(u,y-.05,z-.05,w,.08,.07,'Eiche braun')
    for i in range(max(3,round(w/.07))):
        c = u+((i+.5)/max(3,round(w/.07))-.5)*w
        f.block(c,y-.055+.02*(i%2),z+.01+.012*(i%3),.055,.055,.05,los.choice(('d8404e','e86a78','f3d9e0','c9384a','5d8a45','5d8a45')))


def haustür(f, u, y, h=.46, w=.24, m=None):
    feld(f,u-w/2-.04,u+w/2+.04,.03,h+.17,y-.018,'Stuck')
    feld(f,u-w/2,u+w/2,.05,h,y-.0225,m or los.choice(('Tür','Eiche rot','Eiche braun','2f4a5c')))
    feld(f,u-w/2,u+w/2,h+.03,h+.13,y-.0225,'honey')
    f.block(u,y-.07,.025,w+.16,.14,.05,'Sockelstein')


def schaufenster(f, L, y, s, rahmen, farbe=None):
    """A ground floor of shop windows, under an awning if it has a colour."""
    n = max(2,round(L/.62))
    for i in range(n):
        u, t = (i+.5)*L/n-L/2, L/n
        feld(f,u-.44*t,u+.44*t,.03,.82*s,y-.012,rahmen)
        feld(f,u-.38*t,u+.38*t,.1*s if i != n//2 else .03,.76*s,y-.021,los.choice(laden))
    if farbe:
        markise(f,0,y-.02,.92*s,.86*L,.4,farbe)


def fachwerk(f, L, y, z, s, n, holz, muster=0, zier=None, fein=True):
    """One storey of timber framing on the wall v = y: sill, rail, plate and posts, braces, crosses or painted fans below the windows."""
    t = L/n
    for lo,hi in ((0.,.085),(.34*s,.34*s+.045),(s-.055,s)):
        feld(f,-L/2,L/2,z+lo,z+hi,y-.012,holz)
    for i in range(n+1):
        u = min(L/2-.03,max(-L/2+.03,-L/2+i*t))
        feld(f,u-.03,u+.03,z,z+s,y-.0155,holz)
    for i in range(n):
        u, w = -L/2+(i+.5)*t, min(.36,.56*t)
        fenster(f,u,y,z+.46*s,w,.4*s,fein=fein)
        lo, hi, e = z+.085, z+.34*s, t/2-.03
        if zier:
            r = min(.86*e,1.5*(hi-lo))
            for k,m in ((1.,zier[i%len(zier)]),(.64,'ead9a8'),(.32,zier[(i+1)%len(zier)])):
                f.face([(u+k*r*cos(c*pi/6),y-.013-.004*(1.1-k),lo+k*(hi-lo-.01)*sin(c*pi/6)) for c in range(7)],m)
        elif muster == 1 and i%2 == 0:
            balken(f,(u-e,lo),(u+e,hi),.042,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.042,y-.0143,holz)
        elif muster == 2:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.2*e,lo),.046,y-.013,holz)
        elif i in (0,n-1):
            c = -1 if i == 0 else 1
            balken(f,(u+c*e,z+s-.06),(u+c*(e-.3*t),z+.36*s),.046,y-.0138,holz)
        feld(f,u-.016,u+.016,lo,hi,y-(.0195 if zier else .0148),holz)


def lehnt(f, L, h, rise, holz, wand, s, zier=None, fein=True):
    """A framed gable whose loft floors lean out one over the other. Returns how far the last one stands proud."""
    j, z, vor = 0, 0., 0.
    L, rise = L-.07, rise-.05                 # a little inside the roof
    while z < .86*rise:
        o = min(rise,z+s)
        a, b = L/2*(1-z/rise), L/2*(1-o/rise)
        vor = .015+.05*j
        polygon(f,[(-a,h+z),(a,h+z),(b,h+o),(-b,h+o)] if b > .04 else [(-a,h+z),(a,h+z),(0,h+rise)],-vor,vor+.03,wand)
        y = -vor
        feld(f,-a,a,h+z,h+z+.085,y-.012,holz)
        if b > .2:
            feld(f,-b,b,h+o-.05,h+o,y-.012,holz)
        n = max(1,round(2*b/.5))
        if b > .16:
            t = 2*b/n
            for i in range(n+1):
                u = min(b-.025,max(-b+.025,-b+i*t))
                feld(f,u-.026,u+.026,h+z,h+o,y-.0155,holz)
            for i in range(n):
                u = -b+(i+.5)*t
                fenster(f,u,y,h+z+.42*(o-z),min(.3,.6*t),.4*(o-z),fein=fein)
                feld(f,u-t/2,u+t/2,h+z+.33*(o-z),h+z+.33*(o-z)+.035,y-.0135,holz)
        for c in (-1,1):
            balken(f,(c*(a-.03),h+z),(c*max(.0,b-.03),h+o),.06,y-.0145,holz)
        z, j = o, j+1
    return vor


def haus(p, x, d, turn, w, l, stock, *, s=.64, holz=None, wand='Putz creme', dach_='Pfanne rot', first=None, front=False, walm=0., zwerch=False,
         gauben=0, laden_=None, zier=None, muster=0, kamine=1, blumen=0., fein=True, z=0., erker=False):
    """A town house of w x l, its door towards -v. holz names the timber of a framed one, front turns the gable to the street.

    A framed house leans out a little with every storey. laden_ is the colour of an awning over shop windows.
    """
    q = Lage(p,x,d,z,turn)
    über = .055 if holz else 0.
    top = stock*s
    tief = [l+2*über*j for j in range(stock)]
    trimm = holz or 'Stuck'
    for j,L in enumerate(tief):
        q.block(0,0,(j+.5)*s,w,L,s,wand)
    breite, länge = (tief[-1],w) if front else (w,tief[-1])      # along the ridge and across it
    first = first or .6*länge
    ort = .08
    for k,_,_ in seiten(q,w,l):
        quer = k%2 == 0
        g = Lage(q,0,0,0,k*pi/2)
        for j,L in enumerate(tief):
            span, y = (w,-L/2) if quer else (L,-w/2)
            n = max(2,round(span/(.66 if quer else .8)))
            fertig = fein and (quer or j)
            if j == 0:
                feld(g,-span/2,span/2,0.,.1*s,y-.013,'Sockelstein')
                if laden_ and k == 0:
                    schaufenster(g,span,y,s,trimm,laden_ if laden_ != 'glas' else None)
                    continue
                tür = los.randrange(n) if k == 0 else -1
                for i in range(n):
                    u = (i+.5)*span/n-span/2
                    if i == tür:
                        haustür(g,u,y,.68*s)
                    else:
                        fenster(g,u,y,.28*s,min(.32,.48*span/n),.46*s,fein=fertig)
                if holz:
                    for i in range(n+1):
                        u = min(span/2-.03,max(-span/2+.03,-span/2+i*span/n))
                        feld(g,u-.03,u+.03,.1*s,s,y-.0145,holz)
                    feld(g,-span/2,span/2,s-.06,s,y-.012,holz)
            elif holz:
                fachwerk(g,span,y,j*s,s,n,holz,muster,zier if quer and j == stock-1 else None,fertig)
                if quer:                                         # the heads of the joists below the overhang
                    for i in range(2*n+1):
                        u = min(span/2-.035,max(-span/2+.035,-span/2+i*span/(2*n)))
                        g.block(u,y+.03,j*s-.045,.06,.08,.085,holz)
            else:
                for i in range(n):
                    fenster(g,(i+.5)*span/n-span/2,y,(j+.22)*s,min(.32,.46*span/n),.56*s,fein=fertig)
                g.block(0,y-.015,j*s,span+.03,.04,.045,'Stuck')
            if blumen and quer and j and los.random() < blumen:
                u = (los.randrange(n)+.5)*span/n-span/2
                kasten(g,u,y,(j+.4)*s,min(.4,.6*span/n))
        if quer == front:
            y = -länge_halb(tief[-1],w,quer)
            f = Lage(g,0,y)
            if holz and not walm:
                ort = max(ort,.09+lehnt(f,länge,top,first,holz,wand,.92*s,fein=fein))
            else:
                hoch = first*(1-walm)
                for u,t,b in ((-.16*länge,.1,.26),(.16*länge,.1,.26),(0,.5,.22)) if länge > 1.8 else ((0,.14,.26),):
                    b = min(b,.92-walm-t) if walm else b          # below the hip
                    if b > .1:
                        fenster(f,u,0,top+t*first,min(.3,.12*länge),b*first,fein=fein)
                if holz:
                    feld(f,-länge/2,länge/2,top,top+.07,-.012,holz)
                    for t in (.4,.76):
                        if t < 1-walm:
                            e = länge/2*(1-t)
                            feld(f,-e,e,top+t*first,top+t*first+.045,-.012,holz)
                    for c in (-1,1):
                        balken(f,(c*(länge/2-.02),top),(c*länge/2*walm,top+hoch),.07,-.0145,holz)
                        balken(f,(c*.34*länge,top+.05),(c*.24*länge,top+.4*first),.045,-.0135,holz)
                        feld(f,c*.05*länge-.02,c*.05*länge+.02,top,top+min(.76*first,hoch),-.0138,holz)
    r = Lage(q,0,0,0,pi/2) if front else q
    dach(r,breite,länge,top,first,dach_,wand,trimm,ort=ort,walm=walm)
    k = 2*first/länge
    if not front:
        for g,sicht in ((q,cos(q.winkel)),(Lage(q,0,0,0,pi),-cos(q.winkel))):
            if sicht < .05:
                continue
            if zwerch:
                b = .46*w
                f = Lage(g,0,-länge/2)
                hoch = .34*first+.18
                polygon(f,[(-b/2,top-.02),(b/2,top-.02),(b/2,top+hoch-.05),(0,top+hoch+.42*b-.05),(-b/2,top+hoch-.05)],-.02,.3,wand)
                for s_ in (-1,1):
                    v = [(s_*(b/2+.06),-.1,top+hoch-.05),(0,-.1,top+hoch+.42*b+.02),(0,(hoch+.42*b)/k+.05,top+hoch+.42*b+.02),(s_*(b/2+.06),hoch/k,top+hoch-.05)]
                    f.face(v if s_ > 0 else v[::-1],dach_)
                    w0 = [(s_*(b/2-.006),-.02,top),(s_*(b/2-.006),hoch/k,top+hoch),(s_*(b/2-.006),-.02,top+hoch)]
                    f.face(w0 if s_ > 0 else w0[::-1],wand)
                fenster(f,0,-.02,top+.1,min(.42,.4*b),.6*hoch,fein=fein)
                if holz:
                    feld(f,-b/2,b/2,top,top+.06,-.033,holz)
                    feld(f,-b/2,b/2,top+hoch-.05,top+hoch,-.033,holz)
                    for c in (-1,1):
                        feld(f,c*(b/2-.03)-.03,c*(b/2-.03)+.03,top,top+hoch,-.036,holz)
                        balken(f,(c*b/2,top+hoch),(0,top+hoch+.42*b),.06,-.0345,holz)
            for i in range(gauben):
                u = ((i+.5)/gauben-.5)*.88*w
                if not (zwerch and abs(u) < .33*w):
                    v = -länge/2+.24*länge/2
                    dachhaus(g,u,v,top+k*(v+länge/2),min(.36,.5*w/gauben),.3*s+.08,k,dach_,wand,pult_=muster == 1)
    for i in range(kamine):
        u, v = (.32 if i else -.3)*breite*los.uniform(.7,1.05), los.choice((-1,1))*los.uniform(.06,.16)*länge
        c = top+first+los.uniform(.12,.3)
        r.block(u,v,(top+.3*first+c)/2,.2,.27,c-top-.3*first,'Ziegel')
        r.block(u,v,c,.26,.33,.05,'Sockelstein')
        for e in (-.06,.06):
            r.vertical(u,v+e,c+.02,c+.13,.032,'Pfanne hell',.026,n=5)
    if erker:
        # A bay on brackets over the door
        f = Lage(q,0,-l/2-über*(stock-1))
        rings(f,[[(a*.42,-.02,h_),(-a*.42,-.02,h_)][::-1]+[(a*.3,-b,h_),(-a*.3,-b,h_)] for a,b,h_ in ((.5,.06,s*.86),(1.,.3,s*1.02),(1.,.3,top-.1))],wand)
        rings(f,[[(-a*.46,.02,h_),(-a*.34,-b,h_),(a*.34,-b,h_),(a*.46,.02,h_)] for a,b,h_ in ((1.,.36,top-.1),(.05,.02,top+.42))],'Kupfer')
        for j in range(1,stock):
            fenster(f,0,-.3,(j+.32)*s,.34,.46*s,trimm,glas='honey')
    return q


def länge_halb(tiefe, w, quer):
    return (tiefe if quer else w)/2


def anwesen(p, x, d, a, w, l, stock, **look):
    """A house on the meadow: it stands on a plinth that reaches into the slope, and keeps its ground free."""
    a = radians(a)
    z = max(float(boden(x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a))) for u in (-w/2,w/2) for v in (-l/2,l/2))+.03
    q = haus(p,x,d,a,w,l,stock,z=z,**look)
    q.block(0,0,-.35,w+.05,l+.05,.7,'Bruchstein')
    plots.reserve(x,d,w,l,a,fixed=True)
    return q


def zeile(p, seed, start, ende, *, w=(1.7,2.6), l=(2.1,2.6), stock=(2,3,3), s=.6, fach=.5, laden_=0., front=.36, lücke=.05, first=.6, fein=True,
          walm=.3, blumen=0., versatz=.16, dreh=.05):
    """Houses side by side from start to ende, both (x, d). Their fronts look to the right of that walk."""
    r = Random(seed)
    lang = hypot(ende[0]-start[0],ende[1]-start[1])
    turn = atan2(ende[1]-start[1],ende[0]-start[0])
    t, zuletzt = 0., (None,None)
    while t < lang-1.3:
        b, m = min(r.uniform(*w),lang-t), r.uniform(*l)
        a, o = turn+r.uniform(-dreh,dreh), m/2+r.uniform(0.,versatz)
        x = start[0]+cos(turn)*(t+b/2)-o*sin(turn)
        d = start[1]+sin(turn)*(t+b/2)+o*cos(turn)
        t += b+(r.uniform(.8,1.6) if r.random() < lücke else .03)
        if abs(x) > lens.reach(d) or not plots.fits(x,d,.92*b,.9*m,a):
            continue
        plots.reserve(x,d,b,m,a,fixed=True)
        holz = r.choice(hölzer) if r.random() < fach else None
        zuletzt = (r.choice([m_ for m_ in (gefache if holz else putze) if m_ != zuletzt[0]]),r.choice([m_ for m_ in pfannen if m_ != zuletzt[1]]))
        vorn, n = r.random() < front, r.choice(stock)
        z = 0. if d-m/2 > kante(x)-.2 else max(float(boden(x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a))) for u in (-b/2,b/2) for v in (-m/2,m/2))+.03
        q = haus(p,x,d,a,b-.05,m,n,s=s*r.uniform(.94,1.08),holz=holz,wand=zuletzt[0],dach_=zuletzt[1],first=first*(b if vorn else m)*r.uniform(.92,1.14),
                 front=vorn,walm=r.choice((.3,.36)) if r.random() < walm else 0.,zwerch=not vorn and b > 2. and r.random() < .3,gauben=r.choice((0,2,2,3)),
                 laden_=r.choice(farben+('glas',)) if r.random() < laden_ else None,zier=r.sample(farben,2) if holz and r.random() < .24 else None,
                 muster=r.randrange(3),kamine=r.choice((1,1,2)),blumen=blumen,fein=fein,z=z)
        if z:
            q.block(0,0,-.35,b,m+.03,.7,'Bruchstein')


def block(name, seed, ecken_, zeigen='0123', **stil):
    """The rows around a block, given by its corners counterclockwise from the near left one."""
    p = city_parts()
    for i,(a,b) in enumerate(zip(ecken_,ecken_[1:]+ecken_[:1])):
        if str(i) in zeigen:
            zeile(p,seed+i,a,b,**stil)
    p.draw(name,0,0,0)


def wasserrad(q, u, v, z, r, b, n=20):
    """An undershot wheel, seen from the front: two rims, their spokes and the boards between them."""
    k = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
    for s in (-1,1):
        c = v+s*b/2
        q.add([(u+rr*r*a,c+t,z+rr*r*e) for t in (-.035,.035) for rr in (.82,1.) for a,e in k],
              [f for i in range(n) for j in ((i+1)%n,) for f in ((i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i),(n+i,3*n+i,3*n+j,n+j),(i,j,2*n+j,2*n+i))],'Holz')
        for i in range(8):
            a = tau*(i+.3)/8
            q.tube((u,c,z),(u+.86*r*cos(a),c,z+.86*r*sin(a)),.034,'Holz hell',n=4)
        q.tube((u,c-.05,z),(u,c+.05,z),.13,'Eisen',n=10)
    for i in range(18):
        a = tau*(i+.15)/18
        c, s = cos(a), sin(a)
        f = [(u+.76*r*c,v-b/2,z+.76*r*s),(u+1.07*r*c,v-b/2,z+1.07*r*s),(u+1.07*r*c,v+b/2,z+1.07*r*s),(u+.76*r*c,v+b/2,z+.76*r*s)]
        q.face(f,'Holz hell')
        q.face([(x+.02*s,y,h-.02*c) for x,y,h in f[::-1]],'Holz')
    q.tube((u,v-b/2-.25,z),(u,v+b/2+.4,z),.05,'Eisen',n=8)


# The mill stands on the race that leaves the great basin on its left. Its front looks a little to the right.
RAD, MW = (-4.45,-26.62), radians(18.)
p = city_parts()
q0 = Lage(p,*RAD,0.,MW)
MÜHLE = q0.punkt(-.72,1.78)[:2]
q = haus(p,*MÜHLE,MW,3.7,2.7,3,s=.68,holz='Eiche',wand='Putz weiß',dach_='Pfanne rot',first=1.62,walm=.32,zwerch=True,gauben=2,muster=1,kamine=1,blumen=.4,z=-.98)
q.block(0,0,-.2,3.78,2.78,1.72,'Bruchstein')                   # ground floor and foundation of quarry stone
for k,f,span in seiten(q,3.78,2.78):
    f.block(0,-.02,.67,span+.05,.07,.06,'Sockelstein')
    for i in range(5 if k%2 == 0 else 3):
        u = (i-(2 if k%2 == 0 else 1))*(.72 if k%2 == 0 else .8)
        if k == 0 and i == 0:
            haustür(f,u,0,.5,.3,'Eiche rot')
        elif k or i in (1,4):
            öffnung(f,u,0,.18,.26,.32,'honey','Sockelstein',rand=.04,vor=.03,n=2)
f = Lage(q,0,-1.35-.11)                                        # the hoist under the cross gable
q.tube((0,-1.42,3.02),(0,-2.05,3.02),.045,'Eiche',n=5)
q.tube((0,-1.98,3.),(0,-1.98,2.2),.012,'Tuch',n=3)
lathe(q,0,-1.98,[(1.94,.05),(1.98,.13),(2.14,.12),(2.2,.03)],'Kiesweg',7)
wasserrad(q0,0.,0.,-.21,1.18,.5)
for u in (-.34,.34):                                           # the trestle that carries the outer end of the axle
    q0.tube((u,-.6,-1.3),(.12*u,-.46,-.24),.04,'Holz nass',n=5)
q0.block(0,-.46,-.22,.16,.12,.14,'Eisen')
g = Lage(q0,1.28,.02,0.,0.)                                    # the sluice between the basin and the wheel
for s in (-1,1):
    g.block(0,s*.42,-.88,.12,.12,1.15,'Eiche')
g.block(0,0,-.32,.1,1.05,.09,'Eiche')
g.block(0,0,-.98,.05,.76,.36,'Holz nass')
g.tube((0,0,-.8),(0,0,-.14),.018,'Eisen',n=4)
for v,oben in ((-.74,-1.22),(.7,-.92)):                        # the walls of the race, the front one low
    q0.block(.1,v,(oben-1.7)/2,3.2,.2,oben+1.7,'Bruchstein')
    q0.block(.1,v,oben+.025,3.26,.27,.05,'Sockelstein')
for u,v,h in ((-1.95,-1.72,0.),(-1.62,-1.8,0.),(-1.8,-1.74,.17)):
    q.tube((u-.13,v,h+.12),(u+.13,v,h+.12),.1,'Kiesweg',n=7)
p.draw('Alte Mühle',0,0,0)
plots.reserve(*MÜHLE,4.1,3.1,MW,fixed=True)
plots.reserve(*RAD,3.4,1.5,MW,fixed=True)


# The nearest houses, one by one: x, d, bearing, width, depth, storeys and their looks
p = city_parts()
for x,d,a,w,l,stock,look in (
        (-12.5,-19.6,10,2.6,2.6,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne rot',front=True,muster=1,blumen=.5)),
        (-15.9,-20.8,6,3.,2.5,2,dict(holz='Eiche braun',wand='Putz creme',dach_='Pfanne alt',gauben=2,zier=('b5452f','3f6f62'))),
        (-19.4,-21.6,9,2.6,2.6,3,dict(holz=None,wand='Putz gelb',dach_='Pfanne hell',front=True)),
        (-13.2,-25.6,16,2.9,2.5,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne braun',zwerch=True,gauben=2,blumen=.5)),
        (-17.4,-27.6,8,2.6,2.7,2,dict(holz='Eiche rot',wand='Putz ocker',dach_='Pfanne rot',front=True,walm=.32)),
        (-13.1,-31.8,14,2.5,2.7,2,dict(holz='Eiche',wand='Putz creme',dach_='Pfanne rot',front=True,zier=('d8a13c','b5452f'),blumen=.6)),
        (-17.2,-34.2,4,3.,2.5,2,dict(holz=None,wand='Putz rosa',dach_='Pfanne alt',gauben=3,walm=.34)),
        (-12.6,-38.6,9,2.9,2.6,2,dict(holz='Eiche braun',wand='Putz weiß',dach_='Pfanne hell',gauben=2,muster=2,blumen=.5)),
        (-16.4,-41.2,12,2.6,2.7,2,dict(holz='Eiche',wand='Ziegel',dach_='Pfanne rot',front=True)),
        (-12.,-46.2,6,2.6,2.7,2,dict(holz='Eiche',wand='Putz ocker',dach_='Pfanne braun',front=True,muster=1,blumen=.5)),
        (-15.4,-49.4,10,2.8,2.6,2,dict(holz='Eiche rot',wand='Putz weiß',dach_='Pfanne rot',gauben=2)),
        (13.6,-25.4,-14,2.8,2.5,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne rot',zwerch=True,gauben=2,zier=('3f6f62','d8a13c'),blumen=.5)),
        (17.2,-23.4,-8,2.6,2.6,2,dict(holz='Eiche braun',wand='Putz creme',dach_='Pfanne hell',front=True,muster=1)),
        (20.8,-22.2,-12,3.,2.5,3,dict(holz=None,wand='Putz weiß',dach_='Pfanne alt',gauben=3,walm=.34)),
        (13.2,-35.6,-10,2.7,2.7,2,dict(holz='Eiche',wand='Putz creme',dach_='Pfanne rot',front=True,zier=('b5452f','3d5f86'),blumen=.6)),
        (17.,-33.4,-16,2.9,2.5,2,dict(holz=None,wand='Putz gelb',dach_='Pfanne braun',zwerch=True,gauben=2)),
        (20.6,-31.4,-9,2.6,2.7,2,dict(holz='Eiche rot',wand='Putz weiß',dach_='Pfanne rot',front=True,muster=2)),
        (10.6,-41.6,-12,2.8,2.6,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne hell',gauben=2,muster=1,blumen=.6)),
        (14.6,-40.4,-6,2.6,2.7,2,dict(holz='Eiche braun',wand='Putz ocker',dach_='Pfanne rot',front=True,walm=.3)),
        (18.4,-38.6,-10,2.9,2.6,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne alt',gauben=3)),
        (9.8,-48.4,-6,2.6,2.7,2,dict(holz='Eiche',wand='Putz creme',dach_='Pfanne rot',front=True,blumen=.5)),
        (13.6,-46.8,-12,2.9,2.6,2,dict(holz=None,wand='Putz weiß',dach_='Pfanne braun',gauben=2)),
        (17.9,-46.6,-8,2.6,2.7,2,dict(holz='Eiche',wand='Putz creme',dach_='Pfanne hell',front=True,muster=1)),
        (21.5,-45.2,-14,2.9,2.6,2,dict(holz='Eiche braun',wand='Putz weiß',dach_='Pfanne rot',gauben=2)),
        (18.6,-52.4,-10,2.9,2.6,2,dict(holz='Eiche',wand='Putz weiß',dach_='Pfanne rot',gauben=2))):
    anwesen(p,x,d,a,w,l,stock,s=.68,**look)
p.draw('Fachwerkhäuser',0,0,0)


group('16  •  Altstadt')
p = city_parts()
zeile(p,300,(-9.9,-12.6),(-2.15,-11.5),w=(1.9,2.4),l=(2.3,2.6),stock=(2,2,3),s=.62,fach=1.,front=.6,lücke=0.,blumen=.5,walm=.2)
zeile(p,310,(-10.4,-7.2),(-3.4,-6.4),w=(1.8,2.3),l=(2.1,2.4),stock=(2,),fach=.7,lücke=.1,laden_=.3)
p.draw('Am Stadelhof',0,0,0)
block('Spitalmauer',320,[(-22.6,-14.),(-11.2,-12.4),(-11.8,-4.8),(-23.,-6.4)],fach=.6,blumen=.2)
block('Bachstraße',340,[(-24.6,-4.),(-12.6,-2.4),(-12.9,5.6),(-25.,4.)],fach=.45)
block('Thisaut',360,[(-26.,6.4),(-12.8,8.2),(-13.2,15.6),(-26.4,13.8)],fach=.3)
block('Hathumarstraße',380,[(-11.2,9.4),(-4.9,10.6),(-5.6,16.2),(-11.8,15.)],fach=.3)
block('Schildern',400,[(12.9,-3.),(27.,-1.),(26.6,6.4),(14.6,4.6)],fach=.4,laden_=.4)
block('Kamp',420,[(14.8,7.4),(28.,9.2),(27.6,16.2),(14.4,14.6)],fach=.3)
block('Marienplatz',440,[(22.6,-13.),(30.,-11.8),(29.6,-3.6),(22.2,-4.8)],'03',fach=.4,laden_=.5)
block('Grube',460,[(12.2,-12.),(13.9,-11.9),(13.7,-5.),(12.,-5.1)],'0',w=(1.6,1.8),l=(2.2,2.4),stock=(3,),fach=1.)
block('Am Bogen',480,[(5.6,12.6),(12.6,13.6),(12.2,16.4),(5.4,15.4)],fach=.3)


# --- Walls, bridges and small things in the park --------------------------------------------------------------------------------

group('17  •  Terrasse, Stege und Wehre')
p, glows = city_parts(), []


def terrasse():
    """The wall below the Abdinghof church. The water of two springs runs out through its arches."""
    x0, x1, d0 = .25, 10.5, -13.5
    bögen = [(1.05,.62),(2.15,.62)]
    grenzen = [x0]+[v for c,w in bögen for v in (c-w/2,c+w/2)]+[x1]
    for a,b in zip(grenzen[::2],grenzen[1::2]):
        p.block((a+b)/2,d0+.3,-.62,b-a,.6,1.22,'Bruchstein')
    for c,w in bögen:
        kopf = -.42
        for i in range(6):                                     # the wall above the arch, in upright strips
            a, b = c+w*(i/6-.5), c+w*((i+1)/6-.5)
            z0 = kopf+sqrt(max(0.,(w/2)**2-((a+b)/2-c)**2))
            p.block((a+b)/2,d0+.3,(z0-.01)/2,b-a,.6,-z0-.01,'Bruchstein')
        archivolt(p,c,d0-.03,kopf,w/2-.02,w/2-.02,.09,.09,'Sockelstein',10)
        p.block(c,d0+.5,-.7,w,.1,1.3,'Schall')
        p.block(c,d0+.2,-1.,w,.6,.3,'Bruchstein')
        p.face([(c-.4*w,d0-.1,-.93),(c+.4*w,d0-.1,-.93),(c+.36*w,d0+.05,-.8),(c-.36*w,d0+.05,-.8)],'d8efe6')
        p.face([(c-.36*w,d0+.05,-.8),(c+.36*w,d0+.05,-.8),(c+.36*w,d0+.4,-.78),(c-.36*w,d0+.4,-.78)],'9fc4b4')
    p.block(x0+.3,-10.4,-.62,.6,5.6,1.22,'Bruchstein')
    for a,b in ((x0,7.1),(9.1,x1)):                            # parapet, open at the stair
        p.block((a+b)/2,d0+.13,.13,b-a,.22,.3,'Bruchstein')
        p.block((a+b)/2,d0+.13,.3,b-a+.06,.3,.05,'Sockelstein')
    p.block(x0+.13,-10.5,.13,.22,5.4,.3,'Bruchstein')
    p.block(x0+.13,-10.5,.3,.3,5.4,.05,'Sockelstein')
    for i in range(7):                                         # and the stair down to the springs
        p.block(8.1,d0-.14-.29*i,-.62-.055*i,1.9,.3,1.1-.11*i,'Domstein hell' if i%2 else 'Sockelstein')
    for s in (-1,1):
        p.block(8.1+s*1.05,d0-.95,-.55,.2,1.9,1.,'Bruchstein')
        p.block(8.1+s*1.05,d0-.95,-.03,.27,1.98,.05,'Sockelstein')


terrasse()
for u,v in zip(xs,xs[1:]):                                     # the kerb in front of the paving, beside the terrace
    if v < .3 or u > 10.3:
        a, e = float(kante(u)), float(kante(v))
        p.face([(u,a-.4,.02),(v,e-.4,.02),(v,e-.2,.02),(u,a-.2,.02)],'Sockelstein')
        p.face([(u,a-.4,-.34),(v,e-.4,-.34),(v,e-.4,.02),(u,a-.4,.02)],'Sockelstein')


def wehr(x, d, h, r, oben, unten, seed):
    """A low sill of cut stones with gaps for the water, boulders at its foot and a wing wall on either side."""
    w, g = Random(seed), Lage(p,x,d,oben,h+pi/2)               # u across the stream, v upstream
    n = max(4,round(2*r/.3))
    for i in range(n):
        u, tief_ = (i+.5)*2*r/n-r, i%3 == 1
        g.block(u,.16,-.24+(-.035 if tief_ else .035),2*r/n+.015,.24,.46,'Moos' if tief_ else 'Sockelstein')
    for s in (-1,1):
        g.block(s*(r+.13),.12,-.22,.26,1.1,.86,'Bruchstein')
        g.block(s*(r+.13),.12,.23,.32,1.16,.05,'Sockelstein')
    for i in range(int(9*r)):
        u, v, k = w.uniform(-r,r), -w.uniform(.3,1.2+r*.5), w.uniform(.05,.12)
        lathe(g,u,v,[(unten-oben-.15,1.1*k),(unten-oben+.35*k,k),(unten-oben+.8*k,.62*k),(unten-oben+k,.15*k)],w.choice(('Findling','Sockelstein','Moos')),7,w.uniform(0,3),stretch=w.uniform(.6,.95))


for i,w in enumerate(WEHRE):
    if w[3] > .55:                                             # the sluice of the mill has its own gate
        wehr(*w,60+i)


def uferlinie(schritt=.42):
    """Points along all shores with the arm they belong to: x, d and the outward direction."""
    for a in ARME:
        e = np.diff(a[:,:2],axis=0)
        s = np.concatenate([[0.],np.cumsum(np.hypot(*e.T))])
        for t in np.arange(.1,s[-1],schritt):
            x, d, r = (float(np.interp(t,s,q)) for q in a.T[:3])
            i = min(len(e)-1,int(np.searchsorted(s,t)))
            h = atan2(e[i-1 if i else 0,1],e[i-1 if i else 0,0])
            for o in (-1,1):
                X, D = x-o*r*sin(h), d+o*r*cos(h)
                f, w = ufer(X,D)
                if abs(float(f)) < .07:
                    yield X, D, h+o*pi/2, float(w), float(f)


UFER = list(uferlinie())
r = Random(431)
for x,d,h,w,_ in UFER:                                         # boulders along the water
    if d > -58. and r.random() < .5:
        k, o = r.uniform(.05,.14), r.uniform(-.16,.12)
        lathe(p,x+o*cos(h),d+o*sin(h),[(w-.16,1.1*k),(w+.3*k,k),(w+.75*k,.6*k),(w+.95*k,.12*k)],r.choice(('Findling','Findling','Sockelstein','Moos')),6,r.uniform(0,3),stretch=r.uniform(.6,1.))
for i,(x,d) in enumerate(STEINE):
    lathe(p,x,d,[(UNTEN-.2,.25),(UNTEN+.05,.24),(UNTEN+.11+.012*(i%3),.2)],'Sockelstein',8,r.uniform(0,3),stretch=r.uniform(.76,.95))


def holzsteg(a, b, w, hub, m='Holz hell'):
    """A wooden footbridge with a gentle hump between two banks, with rails and posts. a and b are (x, d)."""
    L, za, zb = hypot(b[0]-a[0],b[1]-a[1]), float(boden(*a))+.05, float(boden(*b))+.05
    q, n = Lage(p,*a,0.,atan2(b[1]-a[1],b[0]-a[0])), max(8,round(L/.3))
    hoch = lambda u: za+(zb-za)*u/L+hub*(1-(2*u/L-1)**2)
    for i in range(n):
        u, v = L*i/n, L*(i+1)/n
        q.face([(u,-w/2,hoch(u)),(v-.02,-w/2,hoch(v)),(v-.02,w/2,hoch(v)),(u,w/2,hoch(u))],m if i%2 else 'Holz')
        for s in (-1,1):
            y = s*(w/2+.02)
            k = [(u,y,hoch(u)-.15),(v,y,hoch(v)-.15),(v,y,hoch(v)+.012),(u,y,hoch(u)+.012)]
            q.face(k if s < 0 else k[::-1],'Eiche braun')
    m_ = max(4,round(L/.62))
    for s in (-1,1):
        y = s*(w/2-.03)
        for i in range(m_+1):
            u = L*i/m_
            q.vertical(u,y,hoch(u)-.1,hoch(u)+.38,.026,'Holz hell',n=5)
            if i:
                v = L*(i-1)/m_
                q.tube((v,y,hoch(v)+.38),(u,y,hoch(u)+.38),.028,'Holz hell',n=5)
                q.tube((v,y,hoch(v)+.2),(u,y,hoch(u)+.2),.014,'Holz',n=4)
    for t in (.28,.72):                                        # trestles in the stream
        for s in (-1,1):
            q.vertical(t*L,s*(w/2-.1),UNTEN-.4,hoch(t*L)-.04,.045,'Holz nass',n=6)
    return lambda t, o=0.: (*q.punkt(t*L,o)[:2],hoch(t*L)+.01)


STEG = holzsteg((-3.55,-34.75),(.35,-34.3),.72,.3)
MÜHLSTEG = holzsteg((-7.2,-34.95),(-4.65,-34.9),.62,.2)
QUELLSTEG = holzsteg((10.4,-23.2),(9.95,-20.6),.66,.22)


def steinbrücke(a, b, w, hub=.24, n=14):
    """A small stone bridge with one arch and low parapets."""
    L, z0 = hypot(b[0]-a[0],b[1]-a[1]), UNTEN-.2
    q = Lage(p,*a,0.,atan2(b[1]-a[1],b[0]-a[0]))
    za, zb = float(boden(*a))+.05, float(boden(*b))+.05
    hoch = lambda u: za+(zb-za)*u/L+hub*(1-(2*u/L-1)**2)
    R = .33*L
    bogen_ = lambda u: UNTEN+.02+.68*sqrt(max(0.,R*R-(u-L/2)**2)) if abs(u-L/2) < R else z0
    for i in range(n):
        u, v = L*i/n, L*(i+1)/n
        q.face([(u,-w/2,hoch(u)),(v,-w/2,hoch(v)),(v,w/2,hoch(v)),(u,w/2,hoch(u))],'Sockelstein')
        for s in (-1,1):
            y, t = s*(w/2+.09), s*w/2
            k = [(u,y,bogen_((u+v)/2)),(v,y,bogen_((u+v)/2)),(v,y,hoch(v)+.24),(u,y,hoch(u)+.24)]
            q.face(k if s < 0 else k[::-1],'Bruchstein')
            k = [(u,t,hoch(u)),(v,t,hoch(v)),(v,t,hoch(v)+.24),(u,t,hoch(u)+.24)]
            q.face(k[::-1] if s < 0 else k,'Bruchstein')
            k = [(u,y-s*-.03,hoch(u)+.245),(v,y-s*-.03,hoch(v)+.245),(v,t-s*.03,hoch(v)+.245),(u,t-s*.03,hoch(u)+.245)]
            q.face(k if s < 0 else k[::-1],'Domstein hell')
    return lambda t, o=0.: (*q.punkt(t*L,o)[:2],hoch(t*L)+.01)


BRÜCKE = steinbrücke((10.95,-32.7),(11.2,-28.8),.95)
p.draw('Terrasse, Stege und Wehre',0,0,0)


# --- Squares, lamps and people -------------------------------------------------------------------------------------------------

group('18  •  Plätze und Leben')
D = dort
platte('Road bed','Domplatz',[(.25,-13.5),(10.5,-13.5),(10.5,-7.25),(.25,-7.25)])
platte('Open forum','Domplatz',[(-4.4,-6.2),(3.6,-6.6),(3.9,-2.),D(3.05,0.),D(3.05,2.55),D(1.4,2.55),D(1.4,.02),D(-1.4,.02),D(-1.4,2.55),D(-3.05,2.55),(-4.9,2.)],
       [D(4.1,2.),(9.3,.6),(9.6,8.6),(12.,9.),(11.4,12.6),D(2.95,12.6),D(2.95,9.6),D(2.1,9.4),D(2.1,4.9),D(4.1,4.4)],[(13.6,-13.6),(23.,-12.4),(22.4,-10.6),(20.6,-11.2),(14.9,-12.6),(14.6,-9.8),(13.9,-9.8)],z=.03)
p = city_parts()


def leuchte(x, d, h=1.1, k=1., z=None):
    z = (0.03 if d > float(kante(x)) or (.25 < x < 10.5 and d > -13.5) else float(boden(x,d))) if z is None else z
    p.vertical(x,d,z-.05,z+h-.16,.022,'Eisen',.015,n=6)
    p.vertical(x,d,z,z+.1,.045,'Eisen',n=6)
    p.vertical(x,d,z+h-.16,z+h-.02,.05,'Leuchte',.075,n=6)
    p.vertical(x,d,z+h-.02,z+h+.05,.085,'Eisen',.02,n=6)
    if k:
        glows.append(((x,d,z+h+.06),k))


def mensch(x, d, z, turn, k=.42, hemd=None, sitzt=False, arm_=0.):
    """Somebody standing or seated. turn is the direction of the gaze, arm_ lifts the arms."""
    q = Lage(p,x,d,z,turn,k)
    hemd, hose, h = hemd or los.choice(sommer), los.choice(('293445','443b3a','4a595f','594236','6b7f95')), .04 if sitzt else .45
    for s in (-1,1):
        if sitzt:
            q.tube((0,s*.05,.05),(.2,s*.05,.07),.042,hose,n=4)
            q.tube((.2,s*.05,.07),(.23,s*.05,-.13),.036,hose,n=4)
        else:
            q.tube((s*.05,s*.04,0),(0,s*.028,.46),.042,hose,.05,4)
        q.tube((0,s*.11,h+.33),(.06+.2*arm_,s*.13,h+.08+.3*arm_),.03,hemd,n=4)
    q.vertical(0,0,h-.01,h+.36,.092,hemd,.112,n=6)
    lathe(q,.01,0,[(h+.36,.04),(h+.41,.075),(h+.5,.075),(h+.56,.03)],los.choice(('c1845a','d9a57c','b87a52','ebbb98','8a5a3c')),6)
    lathe(q,-.012,0,[(h+.46,.083),(h+.54,.074),(h+.59,.02)],los.choice(('49342a','c9a279','322a23','8d5a34','d8d2c6')),6,caps=False)


def rad(x, d, a, hemd, z=None, k=.5):
    """Somebody on a bicycle."""
    q = Lage(p,x,d,float(boden(x,d))+.05 if z is None else z,a,k)
    for u in (-.2,.2):
        ring = [(u+.13*cos(tau*i/12),.13+.13*sin(tau*i/12)) for i in range(12)]
        for (a_,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
            q.tube((a_,0,b),(c,0,e),.016,'Gummi',n=3)
    for a_,b in (((-.2,.13),(-.06,.32)),((-.06,.32),(.15,.34)),((-.02,.13),(.15,.34)),((.2,.13),(.14,.42)),((-.02,.13),(-.08,.38)),((-.2,.13),(-.02,.13))):
        q.tube((a_[0],0,a_[1]),(b[0],0,b[1]),.017,'Eisen',n=4)
    q.tube((-.08,0,.37),(.04,0,.63),.085,hemd,.1,6)
    for s in (-1,1):
        q.tube((.03,s*.08,.6),(.15,s*.08,.44),.026,hemd,n=4)
        q.tube((-.07,s*.045,.38),(.06,s*.05,.25+.04*s),.04,'39465a',n=4)
        q.tube((.06,s*.05,.25+.04*s),(-.01,s*.05,.11+.03*s),.034,'39465a',n=4)
    lathe(q,.07,0,[(.64,.035),(.69,.068),(.77,.066),(.82,.02)],'c1845a',7)
    lathe(q,.06,0,[(.75,.08),(.81,.07),(.86,.02)],los.choice(('b5452f','f4ebda','3d5f86','49342a')),7)


def bank(x, d, a, besetzt=0):
    """A park bench that looks along a."""
    q = Lage(p,x,d,(0.03 if d > float(kante(x)) or (.25 < x < 10.5 and d > -13.5) else float(boden(x,d))+.02),a+pi/2,.62)
    for u in (-.3,.3):
        q.block(u,0,.07,.05,.22,.24,'Eisen')
        q.tube((u,.1,.18),(u,.16,.44),.02,'Eisen',n=4)
    for v in (-.07,.0,.07):
        q.block(0,v,.2,.8,.055,.03,'Holz hell')
    for h,v in ((.3,.125),(.4,.15)):
        q.block(0,v,h,.8,.026,.07,'Holz hell')
    for i in range(besetzt):
        mensch(*q.punkt(-.2+.4*i,0.,.21),a,.36,sitzt=True)


def picknick(x, d, farbe, leute, turn):
    z = float(boden(x,d))+.03
    q = Lage(p,x,d,z,turn)
    q.block(0,0,.0,.78,.6,.04,farbe)
    for v in (-.18,0,.18):
        q.block(0,v,.012,.78,.045,.022,'Tuch')
    q.block(.08,.08,.07,.17,.12,.1,'Holz hell')
    for i in range(leute):
        a = tau*(i+.3)/leute
        mensch(*q.punkt(.36*cos(a),.28*sin(a),.04),turn+a+pi+los.uniform(-.4,.4),.38,sitzt=True,arm_=los.random())


def ente(x, d, turn, k=.15, schwan=False):
    """A mallard, or a swan."""
    f, w = ufer(x,d)
    if float(f) > -.12:
        return
    q = Lage(p,x,d,float(w)+float(welle(x,d)),turn,k*(1.9 if schwan else 1.))
    umriss = ((-.55,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    m = 'Tuch' if schwan else los.choice(('9a7d5c','b9b2a8','8f7352'))
    rings(q,[[(s*u+v,s*w_,z) for u,w_ in umriss] for z,s,v in ((-.12,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.34,.3,-.12))],m)
    if schwan:
        for a,b in (((.36,.12),(.5,.4)),((.5,.4),(.42,.66)),((.42,.66),(.5,.84))):
            q.tube((a[0],0,a[1]),(b[0],0,b[1]),.075,'Tuch',.06,6)
        q.tube((.48,0,.86),(.62,0,.82),.08,'Tuch',.05,6)
        q.tube((.62,0,.82),(.74,0,.78),.035,'d8903a',.015,4)
    else:
        q.tube((.3,0.,.12),(.45,0.,.42),.13,'7a5f43',.08,6)
        lathe(q,.47,0.,[(.36,.05),(.44,.12),(.54,.105),(.6,.03)],los.choice(('8a6c4c','2f6d4c','2f6d4c')),6)
        q.block(.63,0.,.46,.15,.09,.045,'e0a93c')


def zaun(punkte, h=.3, m='Holz hell', schritt=.17):
    """A picket fence along points on the ground."""
    for (x,d),(X,Y) in zip(punkte,punkte[1:]):
        L, a = hypot(X-x,Y-d), atan2(Y-d,X-x)
        n = max(1,round(L/schritt))
        for i in range(n+1):
            u, v = x+(X-x)*i/n, d+(Y-d)*i/n
            z = float(boden(u,v))
            Lage(p,u,v,z,a).block(0,0,h/2-.03,.05,.02,h+.04,m)
        for t in (.3,.75):
            p.tube((x,d,float(boden(x,d))+t*h),(X,Y,float(boden(X,Y))+t*h),.012,m,n=3)


def garten(x, d, a, w, l, seed):
    """Vegetable beds between the houses: dark earth with rows of green and a few flowers."""
    r, q = Random(seed), Lage(p,x,d,float(boden(x,d))+.02,a)
    n = max(2,round(l/.42))
    for i in range(n):
        v, m = (i+.5)*l/n-l/2, r.choice(('6f9a43','4f7d3a','87a94e','5d8a45'))
        q.block(0,v,.0,w,.27,.07,'Erde')
        for j in range(round(w/.17)):
            u = -w/2+.09+.17*j
            if r.random() < .9:
                k = r.uniform(.05,.08)
                lathe(q,u,v+r.uniform(-.03,.03),[(.02,k*.7),(.02+k,k),(.02+2.1*k,.2*k)],m if r.random() < .84 else r.choice(('d8404e','e2b13c','f3d9e0','8d4a86')),5,r.uniform(0,3))


# People on the paths, the bridges and the squares, children by the water
for t,o in ((.2,.12),(.42,-.14),(.55,.1),(.83,-.1)):
    mensch(*STEG(t,o),los.choice((0.,pi,-pi/2,-1.2)),.44)
mensch(*STEG(.6,-.16),-pi/2,.34)
mensch(*STEINE[2],UNTEN+.12,-.6,.33,'e8c84f',arm_=1.)
mensch(*STEINE[4],UNTEN+.12,2.5,.32,'c9503f',arm_=.8)
for x,d,a,k,c in ((2.55,-29.3,2.6,.32,'e2ad55'),(2.9,-29.6,2.3,.3,'4f8fa8'),(3.35,-29.55,2.4,.43,None),(-2.7,-29.2,.4,.31,'c9503f'),(6.9,-19.5,3.3,.32,'e8c84f'),(7.3,-19.2,3.2,.43,None),(4.9,-26.5,2.6,.3,'d98a70'),(5.3,-26.7,2.8,.42,None),(-3.4,-22.6,-.6,.3,'f1e6d2'),(-3.8,-22.2,-.5,.42,None)):
    if float(ufer(x,d)[0]) > .08:
        mensch(x,d,float(boden(x,d)),a,k,c,arm_=.6 if k < .4 else 0.)
picknick(3.1,-31.6,'b5452f',3,.3)
picknick(6.6,-28.6,'3f6a8f',4,-.4)
picknick(-4.6,-31.6,'d8a13c',2,.8)
for t,a,c in ((.36,1.,'c9503f'),(.5,-1.,'3f6a8f'),(.62,1.,'e2ad55'),(.78,-1.,'5e7f63')):
    i = int(t*(len(LINKS)-1))
    (x,d), (X,Y) = LINKS[i], LINKS[i+1]
    h = atan2(Y-d,X-x)
    rad(x-.2*a*sin(h),d+.2*a*cos(h),h+(0. if a > 0 else pi),c)
for t,a,c in ((.5,1.,'d98a70'),(.72,-1.,'39506a'),(.9,1.,'c9503f')):
    i = int(t*(len(RECHTS)-1))
    (x,d), (X,Y) = RECHTS[i], RECHTS[i+1]
    h = atan2(Y-d,X-x)
    rad(x-.2*a*sin(h),d+.2*a*cos(h),h+(0. if a > 0 else pi),c)
for x,d,a,n in ((-8.95,-30.6,-.2,2),(-4.2,-20.6,-.9,2),(3.2,-19.4,-2.4,1),(8.6,-17.9,3.3,2),(-4.9,-33.7,-.4,1),(6.4,-32.2,-2.6,2),(1.9,-12.6,-pi/2,2),(4.,-12.6,-pi/2,1),(9.9,-12.6,-pi/2,2),(10.2,-27.,3.1,1),(8.,-41.3,2.2,1)):
    bank(x,d,a,n)
w = Random(9)
for x,d,n in ((1.8,-23.2,4),(.2,-27.6,3),(4.2,-21.8,3),(-1.7,-33.6,2),(-2.7,-37.2,4),(3.2,-37.4,3),(7.8,-32.6,2),(-6.2,-33.6,2),(18.,-27.6,3),(-4.6,-44.2,4),(11.9,-21.2,1),(24.,-26.1,3)):
    a = w.uniform(0,tau)
    for i in range(n):
        ente(x-.34*i*cos(a)+w.uniform(-.1,.1),d-.34*i*sin(a)+w.uniform(-.14,.14),a+w.uniform(-.3,.3),w.uniform(.14,.18))
for x,d,a in ((.6,-25.9,.4),(1.35,-26.3,2.7)):
    ente(x,d,a,.17,True)
for x,d,a,b,l,s in ((-10.9,-22.6,.2,1.6,1.7,1),(-15.2,-24.2,.15,2.2,1.4,2),(-15.,-31.2,.1,1.3,2.2,3),(-14.6,-36.2,.1,2.4,1.5,4),(-14.4,-44.,.1,1.6,1.9,5),(15.4,-37.6,-.1,2.,1.4,6),(11.6,-38.6,-.15,1.7,1.3,7),(12.6,-44.,-.1,2.2,1.2,8),(17.6,-30.4,-.2,2.,1.1,9),(17.4,-20.4,-.1,2.2,1.4,10),(20.,-35.,-.1,2.,1.5,11)):
    garten(x,d,a,b,l,s)
for q_ in ([(-10.7,-43.6),(-10.9,-40.4),(-11.,-36.6)],[(-11.4,-29.6),(-11.3,-26.),(-10.9,-23.9)],[(11.6,-37.),(9.6,-39.4),(8.9,-43.2)],[(12.2,-23.6),(15.6,-26.9),(19.4,-25.6)]):
    zaun(q_)
for x,d,k in ((-8.2,-41.8,1),(-9.2,-37.8,1),(-10.9,-32.8,1),(-10.5,-28.6,1),(-8.6,-22.4,1),(-5.8,-19.2,1),(-2.8,-17.6,1),(-1.9,-13.6,1),(6.4,-40.6,1),(8.9,-36.2,1),(10.3,-33.2,1),(11.9,-28.6,1),(11.1,-24.4,1),(9.3,-19.4,1),(9.2,-15.6,1),(7.,-15.6,1),
              (1.1,-13.1,1),(3.1,-13.1,1),(5.2,-13.1,1),(10.1,-13.1,1),(-4.4,-34.2,1),(1.1,-33.6,1),(-3.9,-6.,1),(2.9,-6.2,1),(-3.2,-2.4,1),(2.8,-1.9,1),(6.6,1.6,1),(7.4,4.9,1),(8.6,8.6,1),(14.4,-12.8,1),(17.,-12.9,1),(20.6,-12.3,1),(13.2,-6.,1)):
    leuchte(x,d,k=k)
for x,d,a,farbe in ((-10.6,-5.6,8,'b8c4cc'),(-12.4,2.,97,'8f3230'),(12.4,-2.,82,'39506a'),(24.,-14.6,8,'d9d4c8')):
    if plots.fits(x,d,.9,.5):
        saloon('Auto',x,d,.01,1.05,radians(a),farbe)


def stand(x, d, a, farbe, w_=1.):
    """A market stall on the cathedral square."""
    q = Lage(p,x,d,.03,a)
    q.block(0,-.04,.13,.9*w_,.42,.26,'Eiche braun')
    for i in range(6):
        for j in range(2):
            q.block((i-2.5)*.15*w_,-.17+.17*j,.29+.05*j,.13*w_,.15,.07,los.choice(('c8402f','e2a23a','6f9a43','e8cf5a','8d4a86','f0e4d0')))
    for s in (-1,1):
        for v,h in ((-.36,.6),(.3,.6)):
            q.vertical(s*.46*w_,v,0,h,.014,'Tuch',n=4)
    markise(q,0,-.02,.8,w_,.4,farbe,n=7)
    markise(Lage(q,0,0,0,pi),0,-.02,.8,w_,.34,farbe,n=7)


def schirm(x, d, farbe, gäste=2, z=.03):
    """A café table under a striped parasol."""
    p.vertical(x,d,z,z+.98,.016,'Tuch',n=5)
    for i in range(10):
        a, e = tau*i/10, tau*(i+1)/10
        rund = [(x+.46*cos(a),d+.46*sin(a),z+.76),(x+.46*cos(e),d+.46*sin(e),z+.76)]
        p.face([*rund,(x,d,z+.99)],farbe if i%2 else 'Tuch')
        p.face([(u,v,w-.05) for u,v,w in rund]+rund[::-1],farbe if i%2 else 'Tuch')
    p.vertical(x,d,z+.25,z+.28,.19,'Holz hell',n=10)
    for i in range(gäste):
        a = tau*i/gäste+1.7*x
        u, v = x+.35*cos(a), d+.35*sin(a)
        Lage(p,u,v,z,a).block(0,0,.08,.14,.15,.16,'Eiche braun')
        mensch(u,v,z+.16,a+pi,.38,sitzt=True)


for x,d,c,n,z in ((-3.3,-5.2,'b5452f',3,.03),(-2.5,-4.1,'d8a13c',2,.03),(-4.2,-1.7,'b5452f',2,.03),(3.,-9.8,'3f6f62',3,0.),(3.9,-10.9,'3f6f62',2,0.),(2.3,-9.2,'d8a13c',2,0.),(9.3,-10.9,'b5452f',3,0.)):
    schirm(x,d,c,n,z)
for i,(x,d) in enumerate(((6.4,3.8),(7.9,4.2),(6.9,5.8),(8.4,6.3),(6.6,7.8),(8.1,8.2))):
    stand(x,d,radians(-12),farben[i%5])
p.draw('Leben am Wasser',0,0,0)
for i,(x,d) in enumerate(((15.2,-12.2),(19.8,-11.3))):
    b = city_parts()
    b.vertical(x,d,.03,2.6,.026,'Tuch',.016,n=6)
    b.draw('Fahnenmast',0,0,0)
    tricolour('Fahne %d'%(i+1),x,d,2.55,.9,('b8352c','e2b13c'),pi+.2)

g = Random(44)
gruppen = []
for q_,n in ((LINKS,15),(RECHTS,9)):
    for i in range(n):
        x, d = q_[int((.24+.74*(i+g.random())/n)*(len(q_)-1))]
        gruppen.append((x+g.uniform(-.25,.25),d,float(boden(x,d))+.045,g.choice((1,2,2,3))))
gruppen += [(x+g.uniform(-.1,.1),d,.04,n) for x,d,n in ((1.2,-12.9,2),(2.9,-12.,3),(3.7,-12.6,2),(6.2,-11.4,2),(7.2,-12.5,2),(9.6,-11.2,2),(-.9,-5.6,2),(.4,-5.,3),(-2.2,-4.4,2),(1.6,-3.4,2),(-1.4,-2.2,2),(.6,-1.6,2),(2.6,-4.6,1),(-3.6,-3.2,2),
                                                        (6.2,2.8,2),(7.2,3.,3),(8.6,3.2,2),(6.1,5.,2),(7.8,5.3,2),(9.,5.2,2),(7.4,7.,3),(6.2,8.8,2),(8.8,9.4,2),(5.6,10.4,2),(10.2,10.4,2),(15.,-13.1,2),(16.6,-12.9,3),(18.4,-12.7,2),(19.6,-12.6,2),(21.4,-12.2,2),(14.2,-11.2,1),(14.4,-7.4,2))]
strollers('Paderborner',12,gruppen,sommer,.42)


# --- Trees, reeds and flowers ----------------------------------------------------------------------------------------------------

group('19  •  Weiden und Linden')
crowns = Batch([foliage('Laub '+h,h) for h in ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','f4f1e4','efc552','d8567a')])
twigs, wood = city_parts(), Random(1166)
linde, ahorn, kastanie, weide_ = (1,2,3,4), (9,10,2,3), (0,5,1,10), (2,6,7,8)
WEISS, GELB, ROT = 11, 12, 13


def zweig(p, r, h, shade, n, leaf=1.):
    """A spray of leaves that fans out from p."""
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


def baum(x, d, h, spread=1., shade=linde, sprigs=30, n=12, leaf=1., z=0.):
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


def grund(x, d):
    """What a tree stands on."""
    return 0. if d > float(kante(x))-.3 or (.25 < x < 10.5 and d > -13.4) else float(boden(x,d))


def linden(places, spread=1.1, sprigs=27, n=11, prüfen=True):
    for x,d,h,art in places:
        if not prüfen or plots.fits(x,d,.5,.5):
            baum(x,d,h,spread,art,sprigs,n,z=grund(x,d))


def weide(x, d, h, lean=0., vorhang=230):
    """A weeping willow: a few great boughs, each with a curtain of strands of uneven length."""
    z = grund(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, Y, a0 = x+lean*h*.5, d+.03*h, wood.uniform(0,6.)
    twigs.tube((x,d,z-.1),(X,Y,z+.46*h),.036*h,'Bark',.024*h,7)
    äste = [(0.,0.,.96,.19)]+[(wood.uniform(.2,.29)*cos(a0+tau*j/7),wood.uniform(.2,.29)*sin(a0+tau*j/7),wood.uniform(.72,.92),wood.uniform(.12,.17)) for j in range(7)]
    for u,v,top,r_ in äste:
        c = X+u*h, Y+v*h, z+(top-.07)*h
        twigs.tube((X,Y,z+.44*h),c,.014*h,'Bark',.005*h,4)
        for j in range(4):
            a = 2.4*j+a0
            zweig(xyz(c[0]+.45*r_*h*cos(a)*(j > 0),c[1]+.45*r_*h*sin(a)*(j > 0),c[2]+(.0 if j else .03)*h),.8*r_*h,.07*h,weide_,8,.5)
    for j in range(vorhang):
        u, v, top, r_ = äste[j%8]
        a, w = 2.4*j+wood.uniform(-.3,.3), r_*(.35+.65*sqrt(wood.random()))
        q = xyz(X+(u+w*cos(a))*h,Y+(v+w*sin(a))*h,z+(top-.05-.67*w*w/r_)*h)
        weit = hypot(u+w*cos(a),v+w*sin(a))
        tief = wood.uniform(.05,.2) if weit > .22 else wood.uniform(.25,.5)
        tief += .1*sin(3.*a0+5.*atan2(v+w*sin(a),u+w*cos(a)))  # gaps between the curtains
        out, side, ton = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), wood.choice(weide_)
        for i in range(max(3,round((top-.06-tief)/.08))):
            e = q-up*.08*h+out*(.008 if i < 3 else -.002)*h+side*wood.uniform(-.01,.01)*h
            s = 1 if (i+j)%2 else -1
            m = q.lerp(e,.5)+side*s*.016*h
            crowns.face([q,m-side*.01*h,e+side*s*.012*h,m+side*.01*h],ton if i%3 else wood.choice(weide_))
            q = e
    span.finish()


def busch(x, d, h, ton=linde, breit=1., dicht=7):
    z = grund(x,d)
    span = TreeSpan(x,d,z,crowns)
    for j in range(6):
        a, w = 2.4*j, .32*h*breit*(j > 0)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58)),.34*h*breit,.3*h,ton,dicht)
    span.finish()


def schilf(x, d, z, h, n=8):
    """Sedge at the water."""
    for _ in range(n):
        a, c, k = x+wood.uniform(-.15,.15), d+wood.uniform(-.12,.12), h*wood.uniform(.6,1.15)
        fuß, w = xyz(a,c,z-.06), xyz(1,wood.uniform(-.6,.6),0)*.016
        crowns.face([fuß-w,fuß+w,fuß+up*k+xyz(wood.uniform(-.08,.16)*k,wood.uniform(-.1,.1)*k,0)],wood.choice((1,2,3,6,7,10)))


def blüten(x, d, l, b, turn, n, farben_, hoch=.09):
    """A drift of daisies or other flowers in the meadow, denser in the middle."""
    span, c, s = TreeSpan(x,d,grund(x,d),crowns), cos(turn), sin(turn)
    for _ in range(n):
        u, v = wood.gauss(0,.42)*l/2, wood.gauss(0,.42)*b/2
        X, Y = x+u*c-v*s, d+u*s+v*c
        if float(ufer(X,Y)[0]) < .1 or not plots.fits(X,Y,.05,.05):
            continue
        a, k = wood.uniform(0,6.), wood.uniform(.028,.05)
        p_, e, f = xyz(X,Y,float(boden(X,Y))+.03+wood.uniform(.01,hoch)), xyz(k*cos(a),k*sin(a),.3*k), xyz(-k*sin(a),k*cos(a),0)
        crowns.face([p_-e,p_-f,p_+e,p_+f],wood.choice(farben_))
    span.finish()


def pflanzen(name='Crown clusters', wind=.34):
    """Hand the finished plants over to Blender."""
    global twigs
    if twigs.vs:
        twigs.draw(name+' • branches',0,0,0)
        twigs = city_parts()
    if crowns.vs:
        crowns.flush(name)['breeze'] = wind


for x,d,h,lean,n in ((-2.9,-21.4,3.5,.07,260),(7.9,-26.2,4.3,-.07,290),(3.6,-18.7,2.7,-.05,190),(9.3,-34.2,3.9,-.07,270),(-8.5,-41.,3.7,.03,260),(8.9,-44.8,4.2,-.05,270),(16.6,-29.6,3.9,-.05,240),(23.4,-28.4,3.6,.05,220),(-8.9,-29.4,2.9,.03,200),(12.6,-18.9,3.1,.05,200),(-9.4,-48.6,4.2,.04,240)):
    weide(x,d,h,lean,n)
pflanzen()
linden([(x,d,h,a) for x,d,h,a in ((-4.1,-4.8,1.55,linde),(-4.6,-3.,1.6,ahorn),(-2.3,-6.2,1.5,linde),(1.5,-5.9,1.4,ahorn),(3.7,-4.4,1.5,linde),(-5.4,-1.2,1.8,kastanie),(-6.1,.2,1.6,linde),(4.9,-2.3,1.6,ahorn),(5.6,.4,1.8,linde),(9.6,1.2,1.7,kastanie),(9.4,3.6,1.8,linde),(5.2,6.6,1.8,linde),(9.6,7.6,1.9,ahorn),(5.,9.2,1.9,linde),
        (4.,-12.2,1.5,linde),(9.7,-9.4,1.9,kastanie),(9.9,-7.4,2.,linde),(1.1,-10.6,1.8,ahorn),(2.6,-11.6,1.5,linde),(1.2,-8.4,1.9,linde),(3.2,-8.2,1.8,kastanie),(14.2,-13.2,1.6,linde),(21.8,-11.6,1.9,linde),(20.9,-9.2,2.,ahorn),(13.4,-8.,1.8,linde),
        (-10.6,-1.,2.,linde),(-10.8,2.4,2.1,ahorn),(-10.6,6.,2.,kastanie),(-9.4,7.8,2.1,linde),(-3.6,7.6,2.,linde),(-4.2,9.8,2.,ahorn),(13.2,8.6,2.1,linde),(12.4,.2,1.8,linde))])
pflanzen()
linden([(-10.3,-17.6,2.6,kastanie),(-6.4,-16.6,2.3,linde),(-9.2,-15.2,2.4,ahorn),(-4.2,-15.4,2.,linde),(-13.8,-16.6,2.5,linde),(-17.4,-17.8,2.7,kastanie),(-21.,-18.,2.6,linde),(-10.8,-24.8,2.1,ahorn),(-15.4,-25.9,2.5,linde),(-20.6,-25.4,2.8,kastanie),(-14.9,-29.4,2.4,ahorn),(-19.6,-31.4,2.8,linde),(-10.9,-34.9,2.2,linde),
        (-14.9,-37.2,2.5,kastanie),(-18.6,-38.,2.8,linde),(-10.5,-42.2,2.3,ahorn),(-14.2,-43.6,2.6,linde),(-18.4,-44.6,2.9,kastanie),(-10.4,-50.6,2.8,linde),(-13.4,-53.,3.,ahorn),(-17.6,-52.6,3.,linde)],1.14)
linden([(11.4,-16.8,2.3,linde),(14.6,-17.6,2.5,ahorn),(18.2,-18.6,2.7,kastanie),(22.4,-18.4,2.7,linde),(15.4,-21.4,2.3,linde),(11.9,-25.9,2.,ahorn),(15.9,-26.9,2.4,linde),(23.8,-24.4,2.7,kastanie),(12.4,-32.2,2.2,linde),(15.2,-31.4,2.4,kastanie),(18.8,-29.,2.4,ahorn),(22.6,-33.6,2.9,linde),(11.4,-37.4,2.2,ahorn),(15.8,-36.4,2.4,linde),(20.6,-35.6,2.8,kastanie),
        (8.4,-44.6,2.4,linde),(12.3,-43.8,2.5,kastanie),(16.6,-43.,2.8,linde),(20.6,-41.4,2.9,ahorn),(7.7,-51.4,2.8,ahorn),(11.6,-51.,2.9,linde),(16.,-49.6,3.,kastanie)],1.14)
pflanzen()
for x,d,h,w,_ in UFER:                                          # sedge and shrubs on the banks
    if d < -56. or any(hypot(x-a,d-b) < 1.1 for a,b in ((-1.6,-34.5),(5.2,-35.),(11.,-30.7),(-5.9,-34.9),(10.2,-21.9))) or (x < 3. and d > -15.4) or not plots.fits(x,d,.1,.1):
        continue
    if wood.random() < .6:
        schilf(x+.06*cos(h),d+.06*sin(h),w,wood.uniform(.2,.42))
    if wood.random() < .1 and d > -50.:
        busch(x+.5*cos(h),d+.5*sin(h),wood.uniform(.2,.4),wood.choice((weide_,ahorn,linde)),1.25,6)
pflanzen('Crown clusters • Schilf')
for x,d,l,b,t,n,c in ((2.6,-32.6,2.6,1.1,.2,170,(WEISS,WEISS,GELB)),(6.2,-30.2,3.2,1.6,-.4,220,(WEISS,WEISS,GELB)),(-4.6,-30.2,2.4,1.8,.3,170,(WEISS,GELB)),(-4.4,-32.8,2.4,1.2,.1,130,(WEISS,WEISS,ROT)),(8.4,-24.2,1.8,1.2,.2,90,(GELB,WEISS)),(-5.6,-18.4,3.,1.2,-.3,150,(WEISS,GELB)),
                      (3.6,-15.4,2.2,.8,0.,90,(WEISS,GELB)),(-9.6,-20.2,2.,1.2,.4,90,(WEISS,ROT)),(1.4,-46.,4.,2.4,.2,240,(WEISS,WEISS,GELB)),(2.,-52.,4.,2.4,.2,200,(WEISS,GELB)),(7.4,-34.6,1.8,.8,-.6,70,(WEISS,ROT)),(16.,-24.6,2.4,1.2,0.,80,(WEISS,GELB)),(-7.9,-43.6,1.2,2.4,0.,90,(WEISS,GELB)),(-1.,-49.4,3.,2.4,0.,180,(WEISS,WEISS,GELB))):
    blüten(x,d,l,b,t,n,c)
pflanzen('Quayside planting')


# --- The city, the plain and the Egge hills ----------------------------------------------------------------------------------------

group('20  •  Stadt')
town = bd.City('Stadt',950,near=17.6,far=104.,top=.4215,level=-.03,turn=.27,shrink=.42,cell=(9.2,8.),storey=.56,pitch=.41,haze=(.05,.5),start=15.6,paint=64.)
town.avenue([(5.,17.),(9.,30.),(15.,48.),(22.,72.)],1.1)
town.put(bd.church(4.6,1,wall='sandstone',trim='stone',head='pyramid',cap='slate',roof='redtile'),*town.spot(6.4,.4575),radians(-16),name='Busdorfkirche',flood=.3,haze=.1)
town.put(bd.church(4.4,1,wall='sandstone',head='spire',cap='copper',roof='slate'),*town.spot(-4.6,.4475),.5,name='Kirche im Osten',flood=.3,haze=.18)
town.put(bd.church(4.2,1,wall='redbrick',head='needle',cap='slate',roof='redtile'),*town.spot(-12.4,.4415),.5,name='Kirche im Norden',flood=.3,haze=.2)
town.put(bd.church(4.4,1,wall='redbrick',head='spire',cap='copper',roof='redtile'),*town.spot(14.6,.4395),.4,name='Kirche im Süden',flood=.3,haze=.22)
for u,t,h,w in ((9.,.4415,3.,3.4),(10.6,.4385,3.6,2.4)):
    town.put(bd.skyscraper(h,w,1.4,style='slab',tone='e6e0d4'),*town.spot(u,t),.2,name='Krankenhaus',haze=.2)
for u,t,h in ((-8.6,.4345,3.4),(-9.7,.436,3.),(17.6,.4335,3.6)):
    town.put(bd.skyscraper(h,1.9,1.5,style='slab'),*town.spot(u,t),.3,name='Wohnhochhaus',haze=.24)
town.put(bd.chimney(4.2,bands=None,tone='b98a72'),*town.spot(-16.8,.4395),name='Schlot',haze=.24)


def viertel(x, d):
    r = town.rng.random()
    if d < 32.:
        return 'old' if r < .6 else 'quarter' if r < .92 else 'park'
    if d < 66.:
        return 'quarter' if r < .46 else 'villas' if r < .8 else 'park' if r < .93 else 'industry'
    return 'field' if r < .46 else 'copse' if r < .72 else 'village' if r < .88 else 'villas'


town.fill(viertel,roofs=('a3523c','8f4736','b8664a','6b625e','a85a42','7d4032','5d5f66'),walls=('efe4cf','e4d3b0','f3ead9','d9d3c8','d8b48c','ead9c6','c9c6c0'),
          roof=('gable','gable','hip','flat'),lamps=5,lit=.34,glow=1.1,leafy=2.4,parks=0.,squares=.02)


group('21  •  Eggegebirge')
bd.air(day='a3c1e2',evening='b3a5bf')
horizont = .4105
bd.plain('Feldmark',77,near=104.,far=172.,level=town.base(104.)-.05,top=horizont,haze=(.2,.4),paint=60.,shrink=.3,woods=.16,villages=.08,leafy=.8,
         crops=('8a9a54','d9bd62','a9ab55','7c964c','d6c07a','8f8a5c'))
bd.hills('Eggegebirge',[(-34,1.9),(-28,2.15),(-23,1.7),(-19,2.),(-15,1.55),(-12,1.8),(-9.4,1.5),(-6.5,1.12),(-4,1.4),(-1.4,1.72),(1.2,1.45),(3.6,1.55),(6.5,1.05),(9.2,1.3),(12.4,1.66),(15.4,1.3),(18.,1.04),(21.4,1.3),(25.,.95),(34,.8)],
         d=206.,foot=horizont-.001,haze=.46,sky=.08,mist=.1,seed=5,detail=.8,rugged=.25,canopy=.04,woods=('45627a','6a8398'))
rand = bd.hills('Paderborner Hochfläche',[(-34,1.),(-27,.78),(-21,1.02),(-16,.66),(-11,.86),(-6.6,.46),(-3.,.66),(1.,.52),(3.6,.64),(6.6,.4),(10.2,.68),(14.2,.94),(18.4,.7),(23,1.05),(34,1.2)],
                d=190.,foot=horizont-.001,haze=.28,mist=.1,seed=14,detail=.8,rugged=.25,canopy=.06,lights=30,woods=('3c5a4c','66805a'))
# The turbines leave the places of the evening sun and of the dawn free.
for i,(u,h) in enumerate(((-4.6,2.),(-3.2,1.8),(2.7,1.8),(4.1,2.),(9.3,2.1),(10.7,2.3),(12.6,2.2),(14.3,2.4),(16.,2.2),(17.8,2.4),(19.6,2.2),(-9.6,2.2),(-11.2,2.),(-18.6,2.2),(-20.4,2.))):
    x, d, z = rand.crest(u)
    bd.put(bd.turbine(h/rand.lens.scale(d,z),angle=.35+.7*i),'Windrad %d'%(i+1),x,d,z-.12,.15,haze=.2,paint=True)


group('22  •  Licht')
for (x,d,z),k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),62.*k,.16,'ffb868').visible_glossy = False      # no white smears in the water
for x,d,z,kraft,tx,td,tz in ((-3.6,-5.8,.5,300,*D(-.6,0.)[:2],4.6),(2.9,-6.,.5,300,*D(.6,0.)[:2],5.),(*D(4.6,.4),.5,190,*D(1.4,1.4),5.4),(*D(4.4,6.),.4,150,*D(1.9,6.),2.4),(*D(4.3,3.6),.4,90,*D(3.,3.6),2.8),
                             (4.6,-12.8,.4,130,5.2,-9.4,3.4),(8.4,-12.6,.4,130,7.4,-9.4,3.4),(-5.,.2,.4,130,-6.6,3.8,1.6),(15.4,-12.6,.4,130,16.8,-10.8,2.8),(19.4,-12.4,.4,130,18.2,-10.8,2.8),(1.6,-15.6,-.6,26,1.6,-13.4,-.4),(-2.7,-28.7,.1,46,-4.6,-26.2,.5),(-6.2,-29.6,-.5,80,-6.2,-26.4,1.2)):
    lamp('Strahler',xyz(x,d,z),kraft,.35,'ffd3a0',xyz(tx,td,tz))
