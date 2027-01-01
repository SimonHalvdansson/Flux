"""Krefeld. Burg Linn in its moat, from the park to the south-west. The camera looks north-east, bearing about 50 degrees.

The ring wall is a hexagon with six round towers. The keep stands in its south-west corner, nearest to us, and the outer
bailey with the hunting lodge lies to the right. Behind them are the lanes of the flax village, the Rhine harbour with the
swing bridge of 1905 and the river under the Uerdingen bridge. On the Duisburg side the furnaces of Huckingen stand on
the plain. One unit is 3.4 metres at the castle.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from hillside import aim_camera

pitch, distance, target = 16., 200., 3.5
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import Batch, TreeSpan, color, foliage

lens = bd.Lens()
hand = Random(1373)

for name,tone,shade in (
        ('Putz weiß','f7f1e4','ddd4c2'), ('Putz creme','efdfbe','cdb78f'), ('Putz grau','d3ccc0','aca394'), ('Putz rosa','dfb79f','bd9079'),
        ('Sockel','57524d','3b3835'), ('Tuff','bcac90','8f8069'), ('Werkstein','d2c7b2','a99d88'), ('Beton','c9c3b8','98928a'),
        ('Kies','dccba6','b7a47d'), ('Kopfstein','9b8e80','6f665c'), ('Feldweg','cbb48a','a18a63'), ('Sand','e6d4ab','c4ad80'),
        ('Wiese','7f9a47','56743a'), ('Bleiche','97ae58','6d8b43'), ('Acker','bda26f','917a51'), ('Stroh','dfc37f','b39250'),
        ('Leinen','fcf8ee','e9e2d2')):
    surface(name,tone,.8,texture=(shade,(2.3,2.5,2.9),.014))
for name,tone,shade in (('Pfannen rot','b9563b','8c3b2a'), ('Pfannen hell','c96c48','a04c33'), ('Pfannen alt','96594a','693d35'),
                        ('Pfannen schwarz','4d4c50','323237')):
    city_bond(surface(name,tone,.66,texture=(shade,(1.7,1.9,2.6),.02)),course=.115)
city_bond(surface('Schiefer','5c6773',.54,texture=('3b4551',(1.8,2.,2.7),.012)),course=.085)


def ziegel(name, tone, shade, *, row=.088, wide=.24, joint='cbb79d', rund=None, tuff=0., rough=.84):
    """Courses of brick. rund lays them round the axis of the object at this radius, tuff mixes in fields of pale stone."""
    g = bd._Graph(surface(name,tone,rough,texture=(shade,(1.1,1.2,1.6),.012)))
    x, y, z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    along = g.math('MULTIPLY',g.math('ARCTAN2',y,x),round(tau*rund/wide)*wide/tau) if rund else g.math('ADD',x,y)
    at = g.node('CombineXYZ',along,z).outputs[0]
    brick = g.node('TexBrick',at)
    brick.squash, brick.squash_frequency = .5, 2
    for socket,v in (('Scale',1.),('Brick Width',wide),('Row Height',row),('Mortar Size',.07*row),('Mortar Smooth',.6),
                     ('Bias',-.25),('Color1',color('ffffff')),('Color2',color('a78c82'))):
        brick.inputs[socket].default_value = v
    base = g.bs.inputs['Base Color'].links[0].from_socket
    if tuff:
        field = g.node('TexNoise',g.node('VectorMath',at,(.62,1.25,1.),operation='MULTIPLY').outputs[0],None,1.,2.4,.62).outputs[0]
        low = g.node('MapRange',z,.2,3.4,.11,-.06).outputs[0]  # more of the old stone near the ground
        base = g.blend(g.node('MapRange',g.math('ADD',field,low),.66-tuff,.7-tuff,0.,.62).outputs[0],base,color('a08e78'))
    fired = g.blend(.85,base,brick.outputs['Color'],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',brick.outputs['Fac'],.5),fired,color(joint)))


ziegel('Backstein','ab5b42','7f3f30',tuff=.07)
ziegel('Backstein hell','c27a58','9f5c42')
ziegel('Backstein dunkel','814636','5d3128')
ziegel('Bergfried','ae5c43','82412f',rund=1.45,tuff=.045)
ziegel('Rundturm','a65740','7c3e2f',rund=.9,tuff=.07)
ziegel('Kegel','5b6672','3c4652',row=.1,wide=.15,rund=1.3,joint='2c343e',rough=.56)
ziegel('Klinker','a4523d','78392d')
ziegel('Klinker rot','b5604a','8a4334')
surface('Holz','8a6242',.66,texture=('573a26',(4.,4.,.7),.012))
surface('Holz alt','6f5a49',.7,texture=('46372c',(4.,4.,.7),.012))
surface('Fachwerk','4a3a30',.7,texture=('30251f',(4.,4.,.7),.01))
surface('Eisen','2e3336',.45,.4)
surface('Gold','eab95a',.3,.65)
surface('Laden grün','4f6f58',.6)
surface('Laden blau','55758a',.6)
surface('Laden rot','8f4038',.6)
surface('Laterne','ffe0a8',.3,glow=5.2)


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


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def kurve(points, n=7, closed=False):
    """A smooth line through (x, d) points."""
    m = len(points)
    if closed:
        rows = [[points[(i+k)%m] for k in (-1,0,1,2)] for i in range(m)]
    else:
        q = [points[0],*points,points[-1]]
        rows = list(zip(q,q[1:],q[2:],q[3:]))
    out = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*row))
           for row in rows for t in (k/n for k in range(n))]
    return out if closed else out+[points[-1]]


class Umriss:
    """A closed outline. Calling it gives the distance to the line, positive inside. Takes numbers or arrays."""
    def __init__(self, points, n=7):
        self.line = kurve(points,n,True)
        self.p = np.array(self.line)
        self.e = np.roll(self.p,-1,0)-self.p

    def __call__(self, x, d):
        x, d = np.asarray(x,float)[...,None], np.asarray(d,float)[...,None]
        (px,py), (ex,ey) = self.p.T, self.e.T
        a, b = x-px, d-py
        t = np.clip((a*ex+b*ey)/(ex*ex+ey*ey),0.,1.)
        far, side = np.hypot(a-t*ex,b-t*ey).min(-1), ex*b-ey*a
        turns = ((py <= d) & (py+ey > d) & (side > 0)).sum(-1)-((py > d) & (py+ey <= d) & (side < 0)).sum(-1)
        return np.where(turns != 0,far,-far)


# --- The land ------------------------------------------------------------------------------

def _boden():
    """Level ground at the castle. Beyond it the plain climbs the picture and leaves room for each band."""
    rows = [(12.,lens.see(0.,12.,0.)[1]),(20.,.4655),(30.,.4425),(40.,.4305),(48.,.4225),(57.,.4135),(73.,.3965),(86.,.3905),(100.,.3872),(126.,.3845)]
    ds, ts = zip(*rows)
    rates = [(b-a)/(q-p) for p,q,a,b in zip(ds,ds[1:],ts,ts[1:])]
    m = [(lens.see(0.,12.1,0.)[1]-lens.see(0.,11.9,0.)[1])/.2,*(2*a*b/(a+b) for a,b in zip(rates,rates[1:])),rates[-1]*.6]
    d, z = [-300.,12.], [0.,0.]
    for i in range(len(rows)-1):
        h = ds[i+1]-ds[i]
        for k in range(1,17):
            t = k/16
            v = (1+2*t)*(1-t)**2*ts[i]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*ts[i+1]+t*t*(t-1)*h*m[i+1]
            d.append(ds[i]+t*h)
            z.append(lens.at(0.,v,d[-1])[1])
    return lambda x: float(np.interp(x,d,z)) if np.ndim(x) == 0 else np.interp(x,d,z)


boden = _boden()
WASSER = -.5
ecken = [(1.75,-4.6),(5.1,-.3),(3.1,4.5),(-2.4,5.2),(-5.5,1.1),(-3.7,-3.7)]  # of the ring wall, from the keep to the right
HOF = .3                                                                      # level of the castle's island
graben = Umriss([(0,-12.6),(5,-12.),(9.5,-10.4),(14,-8.4),(19,-7.),(25,-6.4),(33,-6.4),(39,-2),(39,20),(28,18),(20,16.2),(13,13.6),(7,11.6),
                 (2,10.),(-3,9.8),(-7.6,8.4),(-11.4,5.6),(-13.5,1.4),(-13.6,-3.8),(-11.6,-8.6),(-6.4,-11.8)])
burginsel = Umriss([(x*1.3,d*1.29) for x,d in ecken],9)
vorburg = Umriss([(8.4,-2.6),(12.5,-3.8),(18,-3.2),(25,-2.8),(33,-2.6),(35,4),(33,13),(27,13.8),(20,12.6),(14,10.8),(9.4,9.8),(7.,8.),(6.9,5.6),(8.2,3.6),(7.9,.2)])


def land(x, d):
    """Metres to the water, positive on dry ground."""
    return np.maximum(-graben(x,d),np.maximum(burginsel(x,d),vorburg(x,d)))


def gelaende(x, d):
    e, b, v = land(x,d), burginsel(x,d), vorburg(x,d)
    top = np.where(b > -.4,HOF,np.where(v > -.4,.1,0.))
    z = -1.2+(1.2+top)*smooth((e+.5)/1.45)
    z = z+smooth((e-1.6)/4.)*(.05*np.sin(.45*x+.31*d)+.04*np.sin(.77*d-.5*x))*(d < 6.)
    z = z+boden(d)
    return float(z) if np.ndim(z) == 0 else z


town = bd.City('Linn',1373,near=12.,far=126.,top=.3845,level=0.,turn=.34,shrink=.36,cell=(8.8,7.4),storey=.56,pitch=.42,
               haze=(.02,.42),paint=112.)
town.base = boden


def u_von(x, d):
    """Metres from the middle of the frame."""
    return x*lens.scale(d,boden(d))


def ort(u, d):
    """The ground at depth d that appears u metres from the middle of the frame."""
    return u/lens.scale(d,boden(d)), d


RHEIN, RW = [(66.,58.),(40.,58.5),(22.,59.),(9.,60.),(1.,63.),(-6.4,70.5),(-13.5,79.),(-21.,90.),(-28.,104.),(-35.,122.)], 14.
HAFEN, HW = [(10.2,59.),(10.,50.),(12.,43.5),(17.5,40.5),(27.,39.),(42.,38.)], 4.2


def ufer(x, d):
    """Metres to the edge of the Rhine or the harbour basin, positive on land."""
    return min(bd._apart(RHEIN,x,d)[0]-RW/2,bd._apart(HAFEN,x,d)[0]-HW/2)


group('09  •  Burggraben und Park')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .014
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .07
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1d4742'), color('4f8779')


def gitter(a, b, step):
    return [a+(b-a)*i/round((b-a)/step) for i in range(round((b-a)/step)+1)]


def decke(name, xs, ds, height, m, keep=None):
    """A smooth sheet over a grid. height takes the arrays, keep says which cells to draw."""
    X, D = np.meshgrid(np.array(xs),np.array(ds),indexing='ij')
    Z, n = height(X,D), len(ds)
    vs = [xyz(float(x),float(d),float(z)) for x,d,z in zip(X.ravel(),D.ravel(),Z.ravel())]
    cells = [(i,j) for i in range(len(xs)-1) for j in range(n-1)]
    if keep is not None:
        mid = keep((X[1:,1:]+X[:-1,:-1])/2,(D[1:,1:]+D[:-1,:-1])/2)
        cells = [(i,j) for i,j in cells if mid[i,j]]
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i,j in cells]
    used = {k: i for i,k in enumerate(sorted({k for f in fs for k in f}))}
    return mesh(name,[vs[k] for k in used],[tuple(used[k] for k in f) for f in fs],m,True)


def spiegel(X, D):
    t = .6*np.sin(.52*D+.7*X)+.5*np.sin(.7*X-.35*D)
    return WASSER+.006*np.sin(.9*X+1.7*D+t)+.004*np.sin(2.1*X-2.6*D+.7*t)+boden(D)


decke('Continuous park',gitter(-30.,-15.2,.8)+gitter(-14.8,12.,.4)+gitter(12.8,32.,.8),gitter(-70.,-14.8,.9)+gitter(-14.4,16.4,.4)+gitter(16.8,19.6,.4),gelaende,'Wiese')
decke('Burggraben',gitter(-14.4,34.,.34),gitter(-13.4,18.,.3),spiegel,'Fjord',lambda x,d: land(x,d) < .75)

group('10  •  Burg Linn')
alt = Random(1200)


def flaeche(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def scharte(f, u, y, z, h=.42, w=.055):
    """An arrow slit in a frame of tuff."""
    flaeche(f,u,y-.012,z-.07,w+.16,h+.14,'Tuff')
    flaeche(f,u,y-.022,z,w,h,'reveal')


scheiben = ('cool','cool','smoke','cool','curtain','cool','honey','cool','amber','smoke')


def fenster(f, u, y, z, w, h, rahmen='Putz weiß', glas=None, laden=None, kreuz=True):
    """A window in the wall v = y with its sill at z."""
    k = .032
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],rahmen)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],glas or hand.choice(scheiben))
    if kreuz:
        f.block(u,y-.03,z+h/2,.022,.014,h,rahmen)
        f.block(u,y-.03,z+.62*h,w,.014,.022,rahmen)
    if laden:
        for s in (-1,1):
            f.block(u+s*(w/2+k+.23*w),y-.02,z+h/2,.42*w,.03,h+.02,laden)


def zinnen(p, L, y, z, m='Backstein', step=.66, share=.62):
    """Battlements on a low parapet along the wall v = y."""
    n = max(2,round(L/step))
    p.block(L/2,y+.12,z+.06,L,.24,.12,m)
    for i in range(n):
        p.block((i+.5)*L/n,y+.12,z+.27,share*L/n,.24,.32,m)
        p.block((i+.5)*L/n,y+.12,z+.445,share*L/n+.05,.3,.04,'Tuff')


def mauer(i, h, slits=(), top=True):
    """The curtain wall from corner i to the next one, its outer face on v = 0. Returns the batch and how to place it."""
    (x,d), (e,g) = ecken[i], ecken[(i+1)%6]
    L = hypot(e-x,g-d)
    p = city_parts()
    p.block(L/2,.28,(h-1)/2,L,.56,h+1,'Backstein')
    p.add([(0,-.2,-1),(L,-.2,-1),(L,-.17,.12),(0,-.17,.12),(L,0,.62),(0,0,.62)],[(0,1,2,3),(3,2,4,5)],'Backstein dunkel')
    p.block(L/2,-.01,h-.03,L,.12,.07,'Tuff')
    if top:
        zinnen(p,L,-.02,h)
    for u in slits:
        scharte(p,u*L,0.,.5*h)
    for j in range(4):
        for k in range(round(L/.95)):  # holes of the scaffolding
            u, z = .5+.95*k+.4*(j%2), .85+.62*j
            if u < L-.4 and z < h-.35:
                flaeche(p,u,-.004,z,.055,.055,'reveal')
    for j in range(26):
        # Repairs in new and old brick and a few blocks of tuff.
        u, z = alt.uniform(.3,L-.3), alt.uniform(.7,h-.4)
        w, k = alt.uniform(.16,.34), alt.uniform(.09,.16)
        flaeche(p,u,-.006-.0014*j,z,w,k,alt.choice(('Tuff','Backstein hell','Backstein dunkel')))
    return p, L, (x,d,HOF,atan2(g-d,e-x))


def kegel(p, x, d, z, r, h, m='Kegel', n=24, ball=.05):
    """A slate cone with a slight flare at the eaves."""
    lathe(p,x,d,[(z-.07,r-.03),(z-.05,r),(z,r),(z+.13*h,.79*r),(z+h,.018)],m,n)
    lathe(p,x,d,[(z+h-.05,.03),(z+h+.05,ball),(z+h+.13,ball),(z+h+.2,.012),(z+h+.55,.008)],'Gold',8)


def rundturm(k, r, h, dach=None, name='Rundturm'):
    """One of the five flanking towers."""
    p = city_parts()
    lathe(p,0,0,[(-1.,r+.22),(.1,r+.18),(.62,r+.02)],'Rundturm',24)
    lathe(p,0,0,[(.5,r),(h,r)],'Rundturm',24)
    lathe(p,0,0,[(h-.1,r+.01),(h-.06,r+.07),(h+.02,r+.07)],'Tuff',24)
    for i,a in enumerate((-1.15,-.25,.65,1.5)):
        f = Plot(p,0,0,0,a)
        scharte(f,0,-r,.42*h+.2*(i%2),.36)
        if dach:
            arch(f,0,-r-.02,h-.62,.2,.36,.1,'cool',6)
            archivolt(f,0,-r-.05,h-.36,.1,.1,.05,.06,'Tuff',6)
    if dach:
        kegel(p,0,0,h+.05,r+.24,dach)
    else:
        for i in range(8):
            f = Plot(p,0,0,0,(i+.5)*tau/8)
            f.block(0,-r+.08,h+.17,.44,.2,.3,'Rundturm')
            f.block(0,-r+.08,h+.34,.5,.27,.04,'Tuff')
    p.draw(name,*ecken[k],HOF,0.)


def satteldach(q, w, l, h, rise, m, wand, traufe=.12, ort_=.07, rand='Holz alt'):
    """A gabled roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+ort_, b+traufe, h-k*traufe, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.07),(s*A,s*-B,e-.07),(s*A,s*-B,e),(-s*A,s*-B,e)],rand)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.07),(s*A,0,top-.07),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rand)
    q.block(0,0,top,2*A,.09,.07,m)


def walmdach(q, w, l, h, rise, m, over=.12, steil=.8, rand='Putz weiß'):
    """A hipped roof. The ridge follows the longer side."""
    a, b = w/2+over, l/2+over
    s, t = max(.03,a-steil*b), max(.03,b-steil*a)
    if a > b:
        t = .012
    else:
        s = .012
    rings(q,[[(u*a,v*b,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z in (h-.07,h)],rand)
    rings(q,[[(u*a,v*b,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(u*s,v*t,h+rise) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],m)


def gaube(q, u, b, h, k, w, f, wand, dach, glas=None):
    """A gabled dormer on the slope above v = -b. k is the slope of the roof."""
    v = -.74*b
    z, first = h+k*(v+b), f+.45*w
    back, far = v+f/k, v+first/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],wand)
    flaeche(q,u,v-.012,z+.14*f,.62*w,.76*f,glas or hand.choice(scheiben))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    e, o = w/2+.05, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,far,z+first+.02),(u,v-.06,z+first+.02)],dach)
    q.face([(u,v-.06,z+first+.02),(u,far,z+first+.02),(u-e,back,o),(u-e,v-.06,o)],dach)


def esse(q, u, v, z0, z1, w=.24, m='Backstein hell'):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,m)
    q.block(u,v,z1,1.35*w,1.65*w,.05,'Tuff')


def fluegel(p, L, u0, u1, tief, h, rise, bays, gauben=3, floors=2, stacks=(.2,.8)):
    """A range against the inside of the curtain wall between u0 and u1. Its windows look into the court."""
    w = u1-u0
    q = Plot(p,(u0+u1)/2,.56+tief/2-.05,0.,pi)
    q.block(0,0,h/2,w,tief,h,'Backstein')
    q.block(0,.45*tief,h/2,w,.3,h,'Backstein')
    satteldach(q,w,tief+.5,h,rise,'Schiefer','Backstein')
    for j in range(floors):
        for i in range(bays):
            fenster(q,((i+.5)/bays-.5)*w,-tief/2,(j+.26)*h/floors,.34,.52*h/floors,'Werkstein')
        q.block(0,-tief/2-.01,(j+1)*h/floors-.04,w,.06,.05,'Werkstein')
    k = 2*rise/(tief+.5)
    for i in range(gauben):
        gaube(q,((i+.5)/gauben-.5)*w*.94,(tief+.5)/2,h,k,.36,.32,'Putz weiß','Schiefer')
    for t in stacks:
        esse(q,(t-.5)*w,.12*tief,h+.5*rise,h+rise+.45)


# The keep: courses of brick, a frieze of round arches, and the roof raised over a lookout.
R, KRAGEN, BRUST = 1.45, 6.1, 6.85
p = city_parts()
lathe(p,0,0,[(-1.,R+.3),(.15,R+.24),(.8,R+.02)],'Bergfried',48)
lathe(p,0,0,[(.7,R),(KRAGEN+.2,R)],'Bergfried',48)
for z in (2.45,4.45):
    lathe(p,0,0,[(z,R+.004),(z+.02,R+.045),(z+.09,R+.045),(z+.11,R+.004)],'Tuff',48,caps=False)
for i in range(28):
    f = Plot(p,0,0,0,(i+.5)*tau/28)
    f.block(0,-R-.05,KRAGEN,.1,.14,.2,'Tuff')
    f = Plot(p,0,0,0,i*tau/28)
    arch(f,0,-R-.012,KRAGEN-.02,.21,.22,.1,'Backstein dunkel',6)
lathe(p,0,0,[(KRAGEN+.1,R+.12),(KRAGEN+.2,R+.13),(BRUST,R+.13)],'Bergfried',48)
lathe(p,0,0,[(BRUST-.02,R+.13),(BRUST,R+.17),(BRUST+.05,R+.17)],'Tuff',48)
for i in range(12):
    f = Plot(p,0,0,0,(i+.5)*tau/12)
    f.block(0,-R-.02,BRUST+.2,.46,.24,.32,'Bergfried')
    f.block(0,-R-.02,BRUST+.38,.52,.31,.045,'Tuff')
    if i%2 == 0:
        f.vertical(0,-R+.2,BRUST,BRUST+1.08,.045,'Holz alt',n=6)
lathe(p,0,0,[(BRUST+.98,R+.36),(BRUST+1.02,R+.36),(BRUST+1.03,.3)],'Holz',32)
kegel(p,0,0,BRUST+1.09,R+.42,2.75,n=40,ball=.07)
for a in (-.95,.35):
    f = Plot(p,0,0,0,a)
    z, y = BRUST+1.62, -R-.02
    f.add([(-.17,y,z),(.17,y,z),(.17,y,z+.3),(0,y,z+.48),(-.17,y,z+.3),(-.17,y+.62,z+.3),(.17,y+.62,z+.3),(0,y+.8,z+.48)],
          [(0,1,2,3,4),(1,6,2),(0,4,5)],'Holz alt')
    f.face([(.22,y-.05,z+.26),(.22,y+.62,z+.3),(0,y+.86,z+.52),(0,y-.05,z+.52)],'Schiefer')
    f.face([(0,y-.05,z+.52),(0,y+.86,z+.52),(-.22,y+.62,z+.3),(-.22,y-.05,z+.26)],'Schiefer')
    flaeche(f,0,y-.012,z+.04,.2,.26,'honey')
for a,z,w,h in ((-.62,1.5,0,.5),(.5,1.9,0,.5),(-.15,3.1,.26,.5),(1.15,3.1,.24,.46),(-1.2,3.35,0,.44),(.42,4.9,.24,.44),(-.75,5.05,.22,.42),
                (-1.7,1.9,0,.5),(1.75,4.9,.22,.42)):
    f = Plot(p,0,0,0,a)
    if w:
        arch(f,0,-R-.025,z,w,h,w/2,hand.choice(('cool','honey','cool')),8)
        archivolt(f,0,-R-.06,z+h-w/2,w/2,w/2,.07,.07,'Tuff',8)
        for s in (-1,1):
            f.block(s*(w/2+.035),-R-.02,z+(h-w/2)/2,.07,.08,h-w/2,'Tuff')
        f.block(0,-R-.03,z-.03,w+.2,.1,.06,'Tuff')
    else:
        scharte(f,0,-R-.004,z,h)
p.draw('Bergfried',*ecken[0],HOF,0.)

for i,h,slits in ((0,3.1,(.35,.62,.85)),(4,3.1,(.3,.55,.8)),(5,3.1,(.2,.42,.62))):
    p, L, place = mauer(i,h,slits)
    p.draw('Ringmauer',*place)
p, L, place = mauer(2,3.7,(.3,.6),False)
fluegel(p,L,.55,L-.55,1.9,3.7,1.75,7,4)
p.draw('Palas',*place)
p, L, place = mauer(3,3.4,(.3,.6),False)
fluegel(p,L,.5,4.5,1.7,3.4,1.55,5,2,stacks=(.25,))
p.draw('Westflügel',*place)
p, L, place = mauer(1,3.1,(.12,.88))
fluegel(p,L,3.45,4.75,1.6,2.75,1.35,2,0,stacks=(.5,))
tor = Plot(p,2.45,.2)
tor.block(0,0,1.95,1.9,2.3,5.9,'Backstein')
for z in (2.2,4.86):
    tor.block(0,0,z,2.,2.4,.08,'Tuff')
walmdach(tor,1.9,2.3,4.9,1.65,'Schiefer',.16,.75,'Holz alt')
for s in (-1,1):
    lathe(tor,0,s*.32,[(6.5,.02),(6.6,.05),(6.68,.05),(6.75,.012),(7.05,.008)],'Gold',6)
arch(tor,0,-1.17,-.02,1.02,1.75,.5,'reveal',10)
archivolt(tor,0,-1.24,1.23,.51,.5,.16,.12,'Tuff',10)
for s in (-1,1):
    tor.block(s*.59,-1.18,.6,.16,.12,1.26,'Tuff')
    fenster(tor,s*.46,-1.15,3.1,.3,.62,'Werkstein')
flaeche(tor,0,-1.165,2.35,.42,.52,'Putz weiß')
for w,h,o in ((.1,.52,0.),(.42,.1,.24)):
    flaeche(tor,0,-1.172,2.35+o,w,h,'Eisen')  # the black cross of the Electors of Cologne
for side,span in ((pi/2,2.3),(-pi/2,2.3),(pi,1.9)):
    f = Plot(tor,0,0,0,side)
    out = 1.15 if side == pi else .95
    for s in (-1,1):
        fenster(f,s*.24*span,-out,3.1,.28,.6,'Werkstein')
    scharte(f,0.,-out,1.7)
p.draw('Torturm',*place)
for k,r,h,dach in ((1,.85,3.45,None),(2,.9,4.1,2.2),(3,.9,4.2,2.2),(4,.9,3.9,2.1),(5,1.,3.75,2.3)):
    rundturm(k,r,h,dach)

def fahne(name, x, d, z, w, h, turn, streifen):
    """Three stripes, the first on top. The first points are at the pole."""
    b, n, m = city_parts(), 16, 9
    P = [[(w*i/n*.97,.09*w*(i/n)*sin(7.*i/n+.5*j/m),-h*j/m-.09*h*(i/n)**1.5) for j in range(m+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(m):
            b.face([P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]],streifen[j//3])
    ob = b.draw(name,x,d,z,turn)
    ob['breeze'] = 1.


p = city_parts()
x, d = ecken[1]
p.vertical(x,d,HOF+3.4,HOF+6.7,.035,'Holz',.022,n=6)
lathe(p,x,d,[(HOF+6.68,.02),(HOF+6.74,.06),(HOF+6.82,.02)],'Gold',8)
p.draw('Fahnenmast',0,0,0)
for stoff,farbe in (('Fahnengrün','2f9a55'),('Fahnenweiß','fbf8f0'),('Fahnenrot','d33a34')): surface(stoff,farbe,.8)
fahne('Landesfahne',x+.03,d,HOF+6.6,1.7,1.05,.12,('Fahnengrün','Fahnenweiß','Fahnenrot'))  # North Rhine-Westphalia

group('11  •  Vorburg')
norm = atan2(ecken[2][1]-ecken[1][1],ecken[2][0]-ecken[1][0])-pi/2      # the way out of the gate
mitte = [a+(b-a)*2.45/hypot(ecken[2][0]-ecken[1][0],ecken[2][1]-ecken[1][1]) for a,b in zip(ecken[1],ecken[2])]
p = city_parts()
q = Plot(p,mitte[0]+cos(norm)*.95,mitte[1]+sin(norm)*.95,HOF,norm)
STEG = 4.2
for i in range(round(STEG/.16)):
    q.block((i+.5)*.16,0,-.03,.145,1.12,.06,'Holz')
for s in (-1,1):
    q.block(STEG/2,s*.46,-.12,STEG,.12,.14,'Holz alt')
    q.block(STEG/2,s*.53,.4,STEG,.05,.05,'Holz alt')
    q.block(STEG/2,s*.53,.22,STEG,.035,.035,'Holz alt')
    for i in range(8):
        q.block(.1+i*(STEG-.2)/7,s*.53,.18,.07,.07,.5,'Holz alt')
for i in range(3):
    for s in (-1,1):
        q.vertical(.75+1.35*i,s*.42,-1.7,-.1,.07,'Holz alt',n=7)
    q.block(.75+1.35*i,0,-.24,.12,1.1,.12,'Holz alt')
p.draw('Holzbrücke',0,0,0)


def jagdschloss():
    """The hunting lodge that Clemens August had made from the brewhouse about 1740."""
    p = city_parts()
    w, l, h = 5.8, 2.5, 2.25
    p.block(0,0,h/2-.3,w,l,h+.6,'Putz weiß')
    p.block(0,0,.08,w+.06,l+.06,.3,'Sockel')
    p.block(0,0,h-.06,w+.14,l+.14,.12,'Werkstein')
    for side,span,out in ((0,w,l/2),(-pi/2,l,w/2),(pi/2,l,w/2)):
        f = Plot(p,0,0,0,side)
        n = 9 if side == 0 else 3
        for j in range(2):
            for i in range(n):
                if j == 0 and side == 0 and i == 4:
                    continue
                fenster(f,((i+.5)/n-.5)*span*.96,-out,.3+1.02*j,.26,.6,'Werkstein',laden='Laden grün')
    walmdach(p,w,l,h,1.45,'Schiefer',.16,.85)
    for u in (-1.7,-.55,.55,1.7):
        gaube(p,u,l/2+.16,h,1.45/(l/2+.16),.34,.34,'Putz weiß','Schiefer')
    p.block(0,-l/2-.05,.62,.5,.1,1.24,'Werkstein')
    flaeche(p,0,-l/2-.11,.1,.36,1.,'Laden grün')
    for i in range(3):
        p.block(0,-l/2-.16-.14*i,.06-.07*i,.9+.2*i,.3,.14,'Werkstein')
    for u in (-2.,2.):
        esse(p,u,.1,h+.8,h+1.75)
    p.block(0,0,h+1.55,.5,.5,.6,'Putz weiß')
    lathe(p,0,0,[(h+1.84,.42),(h+1.9,.42),(h+2.12,.2),(h+2.3,.17),(h+2.55,.02),(h+2.95,.01)],'Schiefer',8,pi/8)
    for a in range(4):
        flaeche(Plot(p,0,0,0,a*pi/2),0,-.256,h+1.42,.2,.32,'honey')
    return p


jagdschloss().draw('Jagdschloss',10.4,7.4,.1,-.2)


def scheune(w, l, h, rise, wand, dach, tore=2):
    """A brick barn with stepped gables."""
    p = city_parts()
    p.block(0,0,h/2-.3,w,l,h+.6,wand)
    satteldach(p,w,l,h,rise,dach,wand,.14,-.04)
    for s in (-1,1):
        f, top = Plot(p,0,0,0,s*pi/2), [(l/2+.06,h-.15)]
        for i in range(5):
            u, z = (l/2+.06)*(1-(i+.5)/5), h+(rise+.2)*(i+1)/5
            top += [(top[-1][0],z),(u,z)]
        polygon(f,top+[(-u,z) for u,z in top[::-1]],-w/2-.06,.18,wand)
        for i in range(3):
            fenster(f,(i-1)*l*.24,-w/2,.55,.24,.4,'Werkstein',kreuz=False)
        fenster(f,0,-w/2-.06,h+.35*rise,.26,.44,'Werkstein',kreuz=False)
    for i in range(tore):
        u = ((i+.5)/tore-.5)*w*.7
        arch(p,u,-l/2-.02,0,.9,1.25,.3,'Laden grün',8)
        archivolt(p,u,-l/2-.06,.95,.45,.3,.1,.08,'Tuff',8)
    for i in range(round(w/.7)):
        scharte(p,(i+.5)*.7-w/2,-l/2,1.45,.26)
    return p


scheune(6.2,2.6,1.9,1.9,'Klinker','Pfannen alt').draw('Zehntscheune',17.2,8.2,.1,-1.15)

def balken(f, u0, u1, y, z0, z1, n, streben=True):
    """Timber framing in white panels."""
    for z in (z0+.03,(z0+z1)/2,z1-.03):
        f.block((u0+u1)/2,y-.008,z,u1-u0,.02,.055,'Fachwerk')
    for i in range(n+1):
        f.block(u0+.03+(u1-u0-.06)*i/n,y-.01,(z0+z1)/2,.055,.028,z1-z0,'Fachwerk')
    if streben:
        t = (u1-u0)/n
        for a,b in ((u0,u0+t),(u1,u1-t)):
            f.tube((a,y-.01,z0+.04),(b,y-.01,z1-.04),.022,'Fachwerk',n=4)


# The outer bailey: a leaning tower, the bakehouse, the coach house and the bridge to the park.
p = city_parts()
q = Plot(p,14.5,10.4,.1,.25)
lathe(q,0,0,[(-.5,.92),(.2,.86),(2.5,.74)],'Rundturm',20)
lathe(q,0,0,[(2.44,.78),(2.52,.8),(2.58,.8)],'Tuff',20)
kegel(q,0,0,2.62,.95,1.5,n=20)
for a in (-.7,.5):
    fenster(Plot(q,0,0,0,a),0,-.78,1.5,.2,.32,'Werkstein',kreuz=False)
q = Plot(p,22.4,4.6,.1,-.25)
q.block(0,0,.6,2.5,1.7,1.8,'Putz weiß')
satteldach(q,2.5,1.7,1.5,1.15,'Pfannen rot','Putz weiß')
balken(q,-1.25,1.25,-.85,.1,1.5,5)
for s in (-1,1):
    f = Plot(q,0,0,0,s*pi/2)
    balken(f,-.85,.85,-1.25,.1,1.5,3)
    f.tube((-.8,-1.26,1.54),(0,-1.26,2.5),.03,'Fachwerk',n=4)
    f.tube((.8,-1.26,1.54),(0,-1.26,2.5),.03,'Fachwerk',n=4)
for u in (-.75,.75):
    fenster(q,u,-.86,.62,.3,.44,'Putz weiß',laden='Laden grün')
flaeche(q,0,-.875,.1,.42,1.02,'Laden grün')
esse(q,.9,.2,1.8,3.2,.34)
q = Plot(p,27.4,9.4,.1,-.42)
q.block(0,0,.75,6.4,2.3,2.1,'Backstein hell')
satteldach(q,6.4,2.3,1.8,1.35,'Pfannen alt','Backstein hell')
for i in range(5):
    u = (i-2)*1.22
    arch(q,u,-1.17,.05,.92,1.35,.4,'Laden grün',8)
    archivolt(q,u,-1.2,1.,.46,.4,.1,.07,'Tuff',8)
p.draw('Vorburghof',0,0,0)
p = city_parts()
q = Plot(p,16.9,-5.5,0.,.12)
for i in range(3):
    # Low brick arches carry the drive to the outer bailey.
    a = (i-1)*1.7
    archivolt(Plot(q,0,0,0,pi/2),a,-.86,-.62,.62,.52,.16,1.72,'Backstein dunkel',10)
    for s in (-1,1):
        q.block(0,a+s*.85,-.7,1.72,.34,1.1,'Backstein dunkel')
q.block(0,0,-.02,1.76,6.4,.16,'Backstein')
q.block(0,0,.07,1.4,6.4,.03,'Kopfstein')
for s in (-1,1):
    q.block(s*.82,0,.28,.16,6.4,.5,'Backstein')
    q.block(s*.82,0,.55,.24,6.44,.06,'Tuff')
    for v in (-3.2,3.2):
        q.block(s*.84,v,.4,.36,.36,.82,'Backstein')
        q.block(s*.84,v,.84,.44,.44,.07,'Tuff')
p.draw('Vorburgbrücke',0,0,0)

group('12  •  Dorf Linn')
wande = ('Putz weiß','Putz weiß','Putz weiß','Backstein hell','Putz creme','Klinker rot')
daecher = ('Pfannen rot','Pfannen alt','Pfannen schwarz','Pfannen hell')


def haus(p, x, d, turn, w=2.3, l=2., h=1.62, wand='Putz weiß', dach='Pfannen rot', *, quer=False, laden='Laden grün', holz=False, bays=None, gauben=0):
    """A house of the flax village, w along the lane and l deep. quer turns the gable to the street."""
    q = Plot(p,x,d,gelaende(x,d) if d < 12 else boden(d),turn)
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,.02,w+.05,l+.05,.26,'Sockel')
    rise = .52*(w if quer else l)+.12
    if quer:
        satteldach(Plot(q,0,0,0,pi/2),l,w,h,rise,dach,wand)
    else:
        satteldach(q,w,l,h,rise,dach,wand)
    n = bays or max(2,round(w/.72))
    tuer = n//2 if n%2 else hand.randrange(n)
    for side,span,out in ((0,w,l/2),(pi/2,l,w/2),(-pi/2,l,w/2)):
        if side and cos(turn+side) < .05:
            continue
        f, k = Plot(q,0,0,0,side), n if side == 0 else max(2,round(span/.8))
        for i in range(k):
            u = ((i+.5)/k-.5)*span*.94
            for j in range(2):
                if side == 0 and j == 0 and i == tuer:
                    f.block(u,-out-.02,.42,.4,.05,.98,'Werkstein')
                    flaeche(f,u,-out-.05,.02,.28,.8,laden)
                    f.block(u,-out-.14,.0,.5,.3,.14,'Werkstein')
                else:
                    fenster(f,u,-out,.3+.8*j,.24,.44,'Putz weiß' if wand != 'Putz weiß' else 'Werkstein',laden=laden if side == 0 else None)
        if (side == 0) == quer:
            fenster(f,0,-out,h+.24*rise,.26,.36,'Putz weiß' if wand != 'Putz weiß' else 'Werkstein')
            if holz:
                balken(f,-span/2,span/2,-out,.82*h/1.62,h,max(3,n),False)
                for s in (-1,1):
                    f.tube((s*.48*span,-out-.01,h),(0,-out-.01,h+.94*rise),.03,'Fachwerk',n=4)
                    f.tube((s*.24*span,-out-.01,h),(s*.24*span,-out-.01,h+.48*rise),.026,'Fachwerk',n=4)
                f.block(0,-out-.01,h+.2*rise,.72*span,.02,.05,'Fachwerk')
    k = 2*rise/(w if quer else l)
    for i in range(gauben if not quer else 0):
        gaube(q,((i+.5)/gauben-.5)*w*.8,l/2,h,k,.34,.32,wand,dach)
    esse(q,.3*w if not quer else .1*w,.1 if not quer else .22*l,h+.4*rise,h+rise+.38,.2,hand.choice(('Backstein hell','Putz weiß')))


p = city_parts()
for x,d,turn,w,l,h,wand,dach,mehr in (
        (-24.6,-2.2,.42,3.,2.2,1.62,0,2,{}),(-21.4,-.4,.46,2.5,2.1,1.62,3,0,dict(quer=True)),(-18.7,1.7,.5,2.7,2.,1.66,0,0,dict(gauben=2)),
        (-16.4,4.3,.62,2.2,2.3,1.62,1,2,dict(quer=True,holz=True,laden='Laden rot')),(-14.6,7.3,.66,2.8,2.,1.6,3,1,dict(laden='Laden blau')),
        (-12.1,10.1,.5,2.3,2.2,1.7,0,0,dict(quer=True)),(-9.4,11.9,.34,2.6,2.,1.6,0,3,dict(gauben=2,laden='Laden blau')),
        (-6.6,12.9,.22,2.2,2.2,1.7,4,1,dict(quer=True,laden='Laden rot')),(-3.8,13.4,.1,2.7,2.,1.6,0,0,dict(gauben=1)),
        (-.9,13.7,.04,2.4,2.1,1.62,5,2,{}),(2.1,14.,.1,2.4,2.,1.7,0,1,dict(quer=True)),(5.,14.7,.2,2.5,2.,1.6,2,0,{}),
        (7.9,15.6,.24,2.4,2.1,1.66,0,2,dict(quer=True,holz=True)),(10.7,16.5,.26,2.6,2.,1.6,3,3,dict(gauben=2)),(13.6,17.4,.28,2.4,2.,1.62,0,0,{}),
        (16.5,18.4,.3,2.7,2.1,1.6,1,1,dict(quer=True,laden='Laden blau')),(19.6,19.4,.26,2.6,2.,1.62,5,0,{}),(23.,20.3,.2,2.8,2.,1.6,0,2,dict(gauben=2)),
        (-27.4,3.,.5,2.6,2.1,1.62,4,0,{}),(-24.2,4.,.5,2.4,2.,1.62,0,1,dict(quer=True)),(-21.4,6.2,.55,2.6,2.,1.6,2,2,{}),
        (-19.,9.,.6,2.3,2.1,1.62,0,0,dict(quer=True)),(-16.8,12.2,.55,2.6,2.,1.62,3,1,{})):
    haus(p,x,d,turn,w,l,h,wande[wand],daecher[dach],**mehr)
p.draw('Häuser am Burggraben',0,0,0)


def rand(offset, a, b):
    """The bank of the outer moat, offset metres from the water, between two shares of its length."""
    n, out = len(graben.line), []
    for i in range(int(a*n),int(b*n)+1):
        (x,d), (e,f), (g,h) = (graben.line[(i+k)%n] for k in (0,-1,1))
        k = offset/hypot(g-e,h-f)
        out.append((x+(h-f)*k,d-(g-e)*k))
    return out[::3]+[out[-1]]


def weg(p, points, width, m, lift=.03, across=4):
    """A walk that follows the ground."""
    way = bd._walk(points,.45)
    rows = [[(x-v*o,d+u*o) for o in ((k/across-.5)*width for k in range(across+1))] for x,d,u,v in way]
    X, D = np.array([[q[0] for q in row] for row in rows]), np.array([[q[1] for q in row] for row in rows])
    Z = gelaende(X,D)+lift
    for i in range(len(rows)-1):
        for k in range(across):
            p.face([(*rows[a][c],float(Z[a,c])) for a,c in ((i,k+1),(i+1,k+1),(i+1,k),(i,k))],m)


hauptweg = [(-4.4,-72.),(-3.8,-62.),(-2.2,-51.),(-.2,-42.),(.9,-34.),(.3,-26.),(-1.6,-19.6),(-3.,-14.1)]
marktweg = [(.9,-34.),(5.2,-29.4),(10.,-25.6),(15.,-21.6),(19.,-16.4),(18.,-10.4),(17.4,-8.6)]
flachsweg = [(.4,-26.6),(-5.,-24.2),(-11.,-23.4),(-18.,-24.6),(-27.,-28.)]
hofweg = [(16.4,-2.6),(16.2,.6),(14.2,3.4),(11.4,4.4),(8.5,3.9)]
gasse = rand(2.05,.475,.87)
wege = [(hauptweg,1.5),(marktweg,1.3),(flachsweg,1.1),(rand(1.75,.83,1.36),1.15)]
p = city_parts()
for k,(points,width) in enumerate(wege):
    weg(p,points,width,'Kies',.03+.004*k)
p.draw('Gravel',0,0,0)
p = city_parts()
weg(p,gasse,1.25,'Kopfstein',.05)
weg(p,hofweg,1.5,'Kopfstein',.03)
weg(p,[(14.2,3.4),(18.,3.2),(22.,2.6),(26.,4.4)],1.6,'Kopfstein',.036)
p.draw('Road bed',0,0,0)

group('14  •  Rhein und Hafen')
gras = bd._matter('7d9150',town.haze,town.sky,shade=.7,grain=.9)


def ebene(X, D):
    dry = np.vectorize(ufer)(X,D)
    return boden(D)-.05-1.3*(1-smooth((dry+.2)/1.6))


decke('Plain',gitter(-64.,64.,1.6),gitter(15.8,107.,1.4),ebene,gras)
# From here on the town is painted on the card, and the ground below it has to go along.
decke('Valley • Plain',gitter(-64.,64.,1.6),gitter(107.,125.,1.4),ebene,gras)
rhein = material('Fjord').copy()
rhein.name = 'Seine'
bd._fade(rhein,(12.,.02,126.,.34),town.sky)


def pegel(d):
    """The level of the Rhine and the harbour. The plain rises with the picture, and so does the river."""
    return boden(d)-.42*town.size(d)


def wasserband(name, line, width):
    way, n = bd._walk(line,1.), 16
    vs = []
    for x,d,u,v in way:
        for j in range(n+1):
            o = width*(j/n-.5)
            a, b = x-v*o, d+u*o
            vs.append(xyz(a,b,pegel(b)+.012*sin(1.3*a+2.*b)+.008*sin(3.1*a-1.7*b)))
    k = n+1
    return mesh(name,vs,[(i*k+j+k,i*k+j+k+1,i*k+j+1,i*k+j) for i in range(len(way)-1) for j in range(n)],rhein,True)


wasserband('Rhein',RHEIN,RW+.6)
wasserband('Hafenbecken',HAFEN,HW+.6)


def streifen(p, line, a, b, hoch, m, step=1.):
    """A band beside a line, from a to b metres to its left, on ground given by hoch."""
    way = bd._walk(line,step)
    for (x,d,u,v),(e,f,g,h) in zip(way,way[1:]):
        p.face([(q,w,hoch(q,w)) for q,w in ((x-v*a,d+u*a),(e-h*a,f+g*a),(e-h*b,f+g*b),(x-v*b,d+u*b))][::1 if b > a else -1],m)


beton = bd._matter('c4bdb0',town.haze,town.sky,shade=.84,grain=1.2)
pflaster = bd._matter('a39a8f',town.haze,town.sky,shade=.86,grain=1.4,pools=.5)
p = city_parts()
for s in (-1,1):
    # Quays of the harbour basin.
    a = s*HW/2
    streifen(p,HAFEN,a,a+s*1.5,lambda x,d: boden(d)+.02,pflaster)
    way = bd._walk(HAFEN,1.)
    for (x,d,u,v),(e,f,g,h) in zip(way,way[1:]):
        q, r = (x-v*a,d+u*a), (e-h*a,f+g*a)
        wand = [(*q,boden(q[1])+.05),(*r,boden(r[1])+.05),(*r,boden(r[1])-.9),(*q,boden(q[1])-.9)]
        p.face(wand[::s],beton)
p.draw('Hafenmauern',0,0,0)
felder = [bd._matter(t,town.haze,town.sky,shade=.86,grain=1.3) for t in ('c9b56a','8fa352','a8935e','6f8b48','d3c27c','95aa5c','b7a26a')]


def feld(p, u0, u1, d0, d1, m, lean=0.):
    """A field in the meadows before the Rhine, laid over the rising plain."""
    n = max(1,round((d1-d0)/1.5))
    for i in range(n):
        a, b = d0+(d1-d0)*i/n, d0+(d1-d0)*(i+1)/n
        k = [(ort(u0,a)[0]+lean*(a-d0),a),(ort(u1,a)[0]+lean*(a-d0),a),(ort(u1,b)[0]+lean*(b-d0),b),(ort(u0,b)[0]+lean*(b-d0),b)]
        p.face([(x,d,boden(d)+.02) for x,d in k],m)


p = city_parts()
for i,(u0,u1,d0,d1,k,lean) in enumerate(((-9.,-5.4,28.4,34.2,5,.03),(-5.1,-1.4,28.,34.4,0,.03),(-1.1,4.2,28.4,34.4,3,.03),(-9.,-5.2,35.4,40.,0,.05),(-4.9,-1.2,35.,41.,1,.05),(-.9,3.,35.4,40.4,4,.05),(-8.8,-3.8,40.7,45.6,3,.02),
                                        (-3.5,.2,41.7,46.4,2,.02),(.5,3.6,41.2,46.,5,.02),(-8.6,-4.6,46.3,50.4,6,0.),(-4.3,-.4,47.,50.6,5,0.),
                                        (5.6,7.4,28.6,33.,1,0.),(7.7,9.8,28.4,33.6,4,0.))):
    feld(p,u0,u1,d0,d1,felder[k],lean)
p.draw('Rheinwiesen',0,0,0)
for i,(a,b) in enumerate((((-8.7,40.4),(3.4,40.7)),((-4.1,46.6),(3.6,46.2)),((-1.05,35.),(-.15,41.)),((-9.2,28.),(-8.9,50.)),((-9.,34.8),(4.2,34.9)))):
    # Low hedges between the fields.
    for k in range(16):
        t = (k+hand.random())/16
        u, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        town.tree(ort(u,d)[0],d,hand.choice((.12,.15,.2,.3)))


def rheinbruecke():
    """The Uerdingen bridge of 1936. Chains of steel girders hang from two riveted portals. The water line is z = 0."""
    b = city_parts()
    m, dunkel, a, w, deck, h, zu = '6e8892', '4c626b', 4.2, 1.25, .74, 2.62, 3.4
    for x0,x1,t in ((-2*a,2*a,.17),(-2*a-zu,-2*a,.12)):
        b.block((x0+x1)/2,0,deck-t/2,x1-x0,w,t,m)
        b.block((x0+x1)/2,0,deck+.012,x1-x0,.8*w,.024,'6b6a6c')
        for y in (-.5*w,.5*w):
            b.block((x0+x1)/2,y,deck+.1,x1-x0,.02,.02,m)
    for s in (-1,1):
        for x in (2*a,) if s > 0 else (-2*a,-2*a-zu/2,-2*a-zu):
            b.block(x,0,deck/2-.4,.2,.86*w,deck+.6,'b3a793')
        rings(b,[[(s*a+u*k,v*k,z) for u,v in ((-.24,-.8),(0,-1.),(.24,-.8),(.24,.8),(0,1.),(-.24,.8))] for z,k in ((-.6,1.12),(.34,1.),(.38,1.08),(.46,1.08))],'b3a793')
        for y in (-.5*w,.5*w):
            frieze(b,s*a,y,[(.46,.23,.19),(h,.15,.14),(h+.02,.22,.2),(h+.09,.22,.2)],m)
            for i in range(9):
                b.block(s*a,y,.62+.22*i,.225-.009*i,.19-.006*i,.026,dunkel)
            for c in (-1,1):
                # Each chain is a polygon that runs down to the stiffening girder.
                far = .97 if c*s > 0 else .8
                kette = [(s*a+c*a*far*t,y,h-.02-(h-.02-deck)*(1.42*t-.42*t*t)) for t in (0.,.18,.36,.54,.72,.88,1.)]
                for q,r in zip(kette,kette[1:]):
                    b.tube(q,r,.058,dunkel,n=4)
                for q in kette[1:-1]:
                    b.tube(q,(q[0],y,deck),.022,dunkel,n=3)
        b.block(s*a,0,h-.13,.13,w,.24,m)
        b.block(s*a,0,h-.5,.09,w,.09,m)
        b.block(s*a,0,h+.1,.05,.05,.05,bd._spark('ff4a30',9.))
    for i in range(33):
        for y in (-.5*w,.5*w):
            x = -2*a-zu+(4*a+zu)*i/32
            b.block(x,y,deck+.06,.016,.016,.12,dunkel)
            if i%2:
                b.block(x,.92*y,deck+.36,.06,.06,.05,bd._spark('ffd9a0',8.))
                b.block(x,.92*y,deck+.2,.016,.016,.34,dunkel)
    for x,y,t,l in ((-6.6,-.26,'c9503f',.34),(-2.7,-.26,'f1efe8',.62),(1.1,-.26,'3f6a8f',.34),(4.6,.26,'e9b53a',.34),(-4.9,.26,'eceae4',.34),
                    (7.4,.26,'5a6a72',.66),(-9.6,-.26,'e9b53a',.34),(-.6,.26,'b8402f',.34)):
        b.block(x,y,deck+.1,l,.17,.16 if l < .5 else .24,t)
    return b


def mitgehen(b, d0, turn, k=1.):
    """Bend a long model to the fall of the plain, which drops away with the distance."""
    b.vs = [(x,y,z+(pegel(d0+k*(x*sin(turn)+y*cos(turn)))-pegel(d0))/k) for x,y,z in b.vs]
    return b


bridge_at, bridge_turn, k = (-6.9,69.5), .74, 1.14
bd.put(mitgehen(rheinbruecke(),bridge_at[1],bridge_turn,k),'Uerdinger Rheinbrücke',*bridge_at,pegel(bridge_at[1]),bridge_turn,haze=.1,sky=town.sky,flood=.3,scale=k)
p = city_parts()
kopf = Plot(p,*bridge_at,0.,bridge_turn)
for i in range(9):
    # The road leaves the bridge on a dam that runs out into the plain.
    ring = []
    for q in (i,i+1):
        x, d, _ = kopf.point(9.5+q,0)
        ring.append((9.5+q,max(boden(d)+.03,pegel(d)+.74*k+.01-(.1*q)**1.5*.9)))
    for y0,y1,m in ((-.62,.62,pflaster),(-1.7,-.62,gras),(.62,1.7,gras)):
        punkte = []
        for (u,z),v in ((ring[0],y0),(ring[1],y0),(ring[1],y1),(ring[0],y1)):
            x, d, _ = kopf.point(u,v)
            punkte.append((x,d,z if abs(v) < 1. else boden(d)-.06))
        p.face(punkte,m)
p.draw('Brückendamm',0,0,0)


def drehbruecke():
    """The swing bridge of 1905 on its round pier: two arms of steel lattice that rise to the middle."""
    b, L, w, z, n = city_parts(), 2.85, .78, .46, 7
    m, dunkel = '6d8a7f', '546e66'
    lathe(b,0,0,[(-.8,.62),(.14,.55),(.18,.62),(.26,.62)],'b3a793',20)
    lathe(b,0,0,[(.26,.42),(.36,.42)],dunkel,16)
    b.block(0,0,z-.05,2*L,w,.1,m)
    b.block(0,0,z+.008,2*L,.8*w,.03,'6b6a6c')

    def oben(i):
        return z+.24+.86*(1-i/n)**1.35

    for y in (-.5*w,.5*w):
        b.tube((-L,y,z),(L,y,z),.04,m,n=4)
        for c in (-1,1):
            for i in range(n):
                p, q = (c*L*i/n,y,oben(i)), (c*L*(i+1)/n,y,oben(i+1))
                b.tube(p,q,.042,m,n=4)
                b.tube((q[0],y,z),q,.026,m,n=4)
                b.tube((q[0],y,z),p,.02,dunkel,n=3)
        b.tube((0,y,z),(0,y,oben(0)+.1),.05,m,n=4)
    for i in range(4):
        for c in (-1,1) if i else (1,):
            b.tube((c*L*i/n,-.5*w,oben(i)),(c*L*i/n,.5*w,oben(i)),.028,m,n=4)
    for x in (-L+.2,-.9,.9,L-.2):
        b.block(x,-.5*w-.05,z+.42,.05,.05,.05,bd._spark('ffd9a0',8.))
    b.block(-1.5,-.12,z+.12,.42,.17,.17,'e9b53a')
    return b


bd.put(mitgehen(drehbruecke(),50.4,.06),'Drehbrücke',10.05,50.4,pegel(50.4),.06,haze=.08,sky=town.sky,flood=.15)


def muehle():
    """The harbour mill of 1907 with its tower, and the concrete silo beside it."""
    b, wand = city_parts(), bd.facade('a45c46',.2,.23,pane=(.42,.55),frame='c98f72',lit=.3)
    for u,v,w,l,h in ((0.,0.,2.1,1.05,1.36),(-.62,.02,.74,1.17,1.72)):
        b.block(u,v,h/2,w,l,h,wand)
        b.block(u,v,h+.02,w+.06,l+.06,.06,'cdb594')
        satteldach(Plot(b,u,v),w,l,h+.03,.42,'6a5a54','a45c46',.04,.04,'cdb594')
    b.block(.72,-.1,.88,.56,1.1,1.76,wand)
    walmdach(Plot(b,.72,-.1),.56,1.1,1.78,.36,'6a5a54',.05,.8,'cdb594')
    for i in range(4):
        for v in (-.28,.28):
            b.vertical(1.52+.5*i,v,0,1.86,.265,'cfc9bd',n=14)
    b.block(2.27,0,1.94,2.14,1.2,.16,'c6c0b3')
    b.block(1.72,0,2.2,.7,.7,.42,'d6d0c4')
    b.block(2.5,.1,2.08,1.,.5,.16,'bdb7aa')
    b.tube((1.45,0,2.2),(.75,0,1.9),.06,'8d9294',n=4)
    b.block(2.27,-.57,.62,.06,.1,1.3,'8d9294')
    b.block(1.72,0,2.45,.05,.05,.06,bd._spark('ff4a30',9.))
    return b


town.put(muehle(),*ort(3.95,47.6),-.1,name='Hafenmühle',haze=.1,flood=.2)


def silos(n, h, r, m='e6e2d8', haus=True):
    """A row of round storage bins with a gallery on top."""
    b = city_parts()
    for i in range(n):
        u = (i-(n-1)/2)*2.06*r
        lathe(b,u,0,[(0,r),(h,r),(h+.3*r,.3*r)],m,14)
    b.block(0,0,h+.34*r,2.06*r*(n-.4),.4*r,.3*r,'9aa0a0')
    if haus:
        b.block(-(n/2+.32)*2.06*r,0,.62*h,.9*r,1.3*r,1.24*h,'b9bcb8')
    return b


def speicherhalle(w, l, h, wand, dach):
    b = city_parts()
    b.block(0,0,h/2,w,l,h,wand)
    satteldach(b,w,l,h,.3*l,dach,wand,.03,.03,dach)
    for i in range(round(w/.5)):
        b.block((i+.5)*.5-w/2,-l/2-.01,.3*h,.26,.03,.55*h,'8a8f8e')
    return b


for i,(u,d,parts,turn) in enumerate((
        (13.6,47.6,silos(5,1.5,.3),.12),(17.4,47.,silos(3,1.9,.36,'d9d4c6'),.1),(11.6,48.4,speicherhalle(2.4,1.2,.62,'c9c3b6','8f9aa0'),.1),
        (20.4,47.4,speicherhalle(3.,1.4,.7,'b9705a','7b5a52'),.1),(15.4,48.6,speicherhalle(2.2,1.2,.6,'dcd6c8','a4553f'),.12),
        (11.,46.,bd.crane(1.9,'slewing',tone='3f7f8f'),.4),(13.,45.4,bd.crane(2.,'slewing',tone='c9503f'),2.5),
        (15.9,44.6,bd.crane(2.1,'harbour',tone='3c6e8f'),-1.45),(18.9,44.2,bd.crane(2.1,'harbour',tone='3c6e8f'),-1.45),
        (7.35,55.6,bd.crane(1.6,'slewing',tone='d9a13a'),.5))):
    town.put(parts,*ort(u,d),turn,name=f'Rheinhafen {i+1}',haze=.12,flood=.12,clear=.05)
p, r = city_parts(), Random(77)
for i in range(64):
    # Containers on the harbour peninsula.
    u, d, k = 16.4+(i%16)*.27, 45.6+.42*(i//16%2), i//32
    x = ort(u,d)[0]
    if r.random() < .85:
        p.block(x,d,boden(d)+.1+.19*k,.31,.32,.18,r.choice(('b5502f','3f6d8a','c9a23c','5f7f57','8d8a86','a23a35','e6e2d8')))
p.draw('Container',0,0,0)


def frachter(L, ladung, m='2f4048'):
    """A Rhine barge, low in the water with its wheelhouse astern. The bow points to +x."""
    b, w = city_parts(), .105*L
    plan = ((-.5,-.4),(-.46,-.5),(.4,-.5),(.47,-.3),(.5,0),(.47,.3),(.4,.5),(-.46,.5),(-.5,.4))
    rings(b,[[(x*L*k,y*w*k,z) for x,y in plan] for z,k in ((-.06,.95),(.03,.98),(.05*L,1.))],m)
    for s in (-1,1):
        b.block(.04*L,s*.4*w,.06*L,.72*L,.05*w,.025*L,'c9c3b6')
    if ladung == 'container':
        r = Random(round(97*L))
        for i in range(9):
            for v in (-.2,.2):
                for k in range(r.randint(1,2)):
                    b.block((-.28+.078*i)*L,v*w,(.062+.028*k)*L,.072*L,.36*w,.026*L,r.choice(('b5502f','3f6d8a','c9a23c','5f7f57','8d8a86','e6e2d8')))
    else:
        for i in range(8):
            b.add([((-.31+.088*i)*L,-.36*w,.062*L),((-.225+.088*i)*L,-.36*w,.062*L),((-.225+.088*i)*L,.36*w,.062*L),((-.31+.088*i)*L,.36*w,.062*L),
                   ((-.268+.088*i)*L,0,.092*L)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],ladung)
    b.block(-.43*L,0,.075*L,.1*L,.72*w,.05*L,'ece8de')
    b.block(-.42*L,0,.115*L,.05*L,.52*w,.035*L,'ece8de')
    b.block(-.394*L,0,.118*L,.004*L,.46*w,.02*L,'26323e')
    b.block(-.42*L,0,.135*L,.06*L,.6*w,.006*L,'c9503f')
    b.vertical(-.44*L,0,.13*L,.18*L,.004*L,'ece8de',n=4)
    b.block(.45*L,0,.075*L,.012*L,.012*L,.03*L,bd._spark('ffe2b0',7.))
    return b


strecke, hafenweg = bd._walk(RHEIN,.5), bd._walk(HAFEN,.5)
mitte_ = min(range(len(strecke)),key=lambda i: abs(strecke[i][0]+1.4))/(len(strecke)-1)
schaum = surface('Schaum','eef2ef',.7)
kiel = city_parts()
for i,(way,t,o,L,ladung,s) in enumerate(((strecke,mitte_,-1.6,5.4,'3b3734',1),(strecke,.33,2.2,4.6,'container',-1),(strecke,.225,-1.8,5.,'8b5a42',1),
                                         (strecke,.15,2.4,4.6,'c9b27a',-1),(strecke,.62,2.6,4.,'3b3734',-1),(hafenweg,.36,1.25,3.6,'c9b27a',1),
                                         (hafenweg,.6,-1.2,3.8,'container',1))):
    x, d, u, v = way[int(t*(len(way)-1))]
    x, d, a = x-v*o, d+u*o, atan2(v,u)+(0. if s > 0 else pi)
    bd.put(frachter(L*town.size(d)*1.18,ladung),f'Rheinschiff {i+1}',x,d,pegel(d)+.02,a,haze=town.air(d)*.8,sky=town.sky)
    if way is strecke:
        k = L*town.size(d)*1.18
        for j in range(26):
            # Broken wash astern.
            e, g = -.5*k-hand.random()**1.6*1.5*k, hand.uniform(-.09,.09)*k
            w, l = hand.uniform(.05,.12), hand.uniform(.16,.4)
            ring = [(x+cos(a)*(e+p_*l)-sin(a)*(g+q_*w),d+sin(a)*(e+p_*l)+cos(a)*(g+q_*w)) for p_,q_ in ((-1,-.5),(.6,-1),(1,.2),(-.2,1))]
            kiel.face([(p_,q_,pegel(q_)+.035) for p_,q_ in ring],schaum)
kiel.draw('Kielwasser',0,0,0).visible_shadow = False

group('16  •  Uerdingen und Chempark')


def chemie(seed, wide=5., n=9, hoch=1.):
    """Distillation columns, tanks, reactors in their frames and pipe racks."""
    b, r = city_parts(), Random(seed)
    hell = bd._spark('ffe0b0',8.)
    for i in range(n):
        u, h, k = wide*((i+.5)/n-.5)+r.uniform(-.15,.15), hoch*r.uniform(.7,1.75), r.uniform(.05,.09)
        v = r.uniform(-.2,.5)
        b.vertical(u,v,0.,h,k,('e8e6e0','b9c0c2','d8d2c6')[i%3],.8*k,8)
        for j in range(int(h/.28)):
            z = .26+.28*j
            b.vertical(u,v,z,z+.02,k+.04,'7c868a',n=8)
            if j%2 == 0:
                b.block(u+r.choice((-1,1))*(k+.05),v-.06,z+.06,.045,.045,.045,hell)
    for i in range(round(wide/1.1)):
        # Reactors in open steel frames.
        u, w, h = wide*((i+.5)*1.1/wide-.5), r.uniform(.5,.8), hoch*r.uniform(.4,.85)
        for x in (-1,1):
            for y in (-1,1):
                b.vertical(u+x*w/2,-.25+y*.25,0,h,.018,'8a9498',n=4)
        for z in (.33*h,.66*h,h):
            b.block(u,-.25,z,w+.06,.56,.025,'8a9498')
            b.block(u+r.uniform(-.2,.2),-.52,z+.05,.045,.045,.045,hell)
        b.vertical(u-.12,-.25,.05,.8*h,.09,'d7dbda',n=8)
        b.vertical(u+.16,-.2,.05,.6*h,.07,'c98d4a',n=8)
    b.block(0,-.66,.34,wide,.1,.03,'8a9498')
    for i,z in enumerate((.37,.4)):
        b.block(0,-.69+.05*i,z,wide,.03,.03,('d9d4c8','c98d4a')[i])
    for i in range(round(wide/.45)):
        b.block(-wide/2+.45*i,-.66,.17,.025,.025,.34,'7c868a')
    for i in range(3):
        u = wide*(.18+.12*i)
        lathe(b,u,-1.05,[(.08,.04),(.14,.15),(.27,.21),(.4,.15),(.46,.04)],'e8e6e0',12)
        for a in range(5):
            b.vertical(u+.17*cos(a*tau/5),-1.05+.17*sin(a*tau/5),0.,.24,.012,'8a9498',n=4)
    for i in range(4):
        u, k = -wide*(.1+.11*i), r.uniform(.19,.27)
        lathe(b,u,-1.05,[(0.,k),(.34,k),(.4,.02)],('e8e6e0','cfd4d2')[i%2],14)
    return b


for i,(u,d,parts,turn) in enumerate((
        (-9.6,88.,chemie(3,5.4,11),.1),(-14.2,91.,chemie(8,5.6,10,1.1),.06),(-18.8,93.,chemie(21,5.,9),.1),
        (-8.1,92.5,bd.chimney(2.6,r=.1,tone='a45f48',bands=None,steam=1.5),0.),(-11.4,95.,bd.chimney(2.1,r=.08,steam=1.3),0.),
        (-15.9,96.,bd.chimney(2.9,r=.1),0.),(-20.2,95.,bd.chimney(2.3,r=.09,tone='a45f48',bands=None),0.),
        (-12.6,96.5,bd.cooling_tower(1.5,steam=1.2),0.))):
    town.put(parts,*ort(u,d),turn,name=f'Chempark {i+1}',clear=.1)
town.put(bd.church(3.1,1,wall='brick',roof='slate',cap='slate',head='spire',crossing='turret'),*ort(-12.4,57.),.75,name='St. Peter Uerdingen',flood=.35)

group('17  •  Duisburg')


def hochofen(glut):
    """A blast furnace with its skip hoist, cast house and three hot stoves."""
    b = city_parts()
    m, rost = '7d6a60', '5f5550'
    b.block(0,0,.3,.95,.8,.6,'8b6f60')
    lathe(b,0,0,[(.5,.2),(.72,.25),(1.25,.15),(1.36,.15),(1.45,.07),(1.72,.07)],m,14)
    for z in (.8,1.05,1.3,1.5):
        lathe(b,0,0,[(z,.3),(z+.025,.3)],rost,12)
    for a in range(4):
        b.vertical(.3*cos(a*pi/2+pi/4),.3*sin(a*pi/2+pi/4),.5,1.62,.022,rost,n=4)
    b.block(0,0,1.66,.5,.5,.03,rost)
    b.tube((-1.15,-.1,.05),(-.05,-.1,1.72),.045,rost,n=4)
    b.tube((.02,0,1.7),(.4,.1,1.86),.05,m,n=6)
    b.tube((.4,.1,1.86),(.8,.15,1.),.06,m,n=6)
    lathe(b,.8,.15,[(0,.1),(.5,.16),(.9,.16),(1.05,.06)],m,10)
    for i in range(3):
        lathe(b,1.2+.3*i,0,[(0,.12),(1.05,.12),(1.13,.09),(1.18,.02)],'a59a8c',12)
    b.vertical(2.2,.1,0,1.75,.06,'b9705a',.045,n=8)
    b.block(2.2,.1,1.77,.05,.05,.05,bd._spark('ff4a30',9.))
    b.block(.1,-.41,.22,.7,.02,.2,bd._spark('ff5a20' if glut else 'ffb060',9. if glut else 3.))
    if glut:
        for x,z in ((-.1,.68),(.12,.9),(0,1.2)):
            b.block(x,-.27,z,.2,.03,.09,bd._spark('ff4a1c',9.))
    for z in (.9,1.33,1.75):
        b.block(.26,-.26,z,.045,.045,.045,bd._spark('ffd9a0',8.))
    return b


def walzwerk(w):
    """Long halls of the steelworks with lanterns on the roofs."""
    b = city_parts()
    for i,(t,h) in enumerate((('8fa0a6',.42),('a9b0ae',.5),('7d8f98',.36))):
        b.block(0,.55*i,h/2,w*(1-.1*i),.52,h,t)
        b.block(0,.55*i,h+.03,.86*w,.16,.08,'c9cdca')
        b.block(0,.55*i-.265,.62*h,.94*w,.01,.05,bd._spark('ffc987',3.))
    return b


for i,(u,d,parts,turn,s) in enumerate((
        (5.1,88.,hochofen(True),-.06,1.42),(8.,90.,hochofen(False),-.06,1.3),(6.9,83.5,walzwerk(5.6),.05,1.1),(12.2,89.,walzwerk(4.6),.05,1.1),
        (10.3,93.,bd.chimney(2.6,r=.09,steam=1.5),0.,1.),(11.2,94.,bd.chimney(2.1,r=.08),0.,1.),(4.1,94.,bd.chimney(2.1,r=.075),0.,1.),
        (13.4,95.,bd.cooling_tower(1.5,steam=1.3),0.,1.),(14.8,96.,bd.chimney(2.5,r=.085),0.,1.),
        (17.4,97.,bd.gasometer(1.3,tone='8a8f8c'),0.,1.),(19.4,98.,bd.chimney(2.1,r=.075),0.,1.))):
    town.put(parts,*ort(u,d),turn,name=f'Huckingen {i+1}',clear=.1,scale=s)

def greiffenhorst():
    """The hunting lodge in its park: an octagon of three floors with four lower wings in the form of a cross."""
    b = city_parts()
    lathe(b,0,0,[(0,.9),(2.5,.9)],'Putz creme',8,pi/8)
    for z in (.84,1.66,2.46):
        lathe(b,0,0,[(z,.95),(z+.06,.95)],'Putz weiß',8,pi/8)
    lathe(b,0,0,[(2.5,.98),(2.62,.98),(2.78,.5)],'8b9296',8,pi/8)
    for i in range(8):
        f = Plot(b,0,0,0,i*pi/4)
        for z in (.2,1.02,1.86):
            fenster(f,0,-.84,z,.26,.48,'Putz weiß','honey' if (i+int(z)) % 3 == 0 else 'cool',kreuz=False)
        for z in (2.84,3.):
            f.block(0,-.44,z,.38,.015,.015,'Eisen')
        f.block(.19,-.44,2.9,.015,.015,.24,'Eisen')
    for i in range(4):
        f = Plot(b,0,0,0,i*pi/2+pi/4)
        f.block(0,-1.35,.82,.95,1.2,1.64,'Putz creme')
        f.block(0,-1.35,1.59,.99,1.24,.06,'Putz weiß')
        walmdach(Plot(f,0,-1.35),.95,1.2,1.7,.36,'8b9296',.04,.8,'Putz weiß')
        for z in (.2,1.02):
            for u in (-.24,.24):
                fenster(f,u,-1.95,z,.22,.46,'Putz weiß','cool' if u > 0 else 'honey',kreuz=False)
            for s in (-1,1):
                g = Plot(f,0,-1.35,0,s*pi/2)
                for u in (-.28,.28):
                    fenster(g,u,-.475,z,.22,.46,'Putz weiß','cool',kreuz=False)
    return b


town.put(greiffenhorst(),*ort(16.3,31.),.3,name='Haus Greiffenhorst',haze=.07,flood=.35,clear=1.6,scale=.92)


def margareta(h):
    """St. Margareta in Linn: a brick hall church with half of its tower set into the front."""
    b = city_parts()
    w = .36*h
    b.block(0,0,.19*h,.5*h,.86*h,.38*h,'Klinker')
    satteldach(Plot(b,0,0,0,pi/2),.86*h,.5*h,.38*h,.24*h,'Schiefer','Klinker',.05,.03)
    lathe(b,0,.43*h,[(0,.2*h),(.36*h,.2*h),(.52*h,.02*h)],'Klinker',10)
    for s in (-1,1):
        f = Plot(b,0,0,0,s*pi/2)
        for i in range(5):
            arch(f,(i-2)*.16*h,-.25*h-.012,.1*h,.07*h,.21*h,.035*h,'honey' if i%2 else 'cool',6)
            f.block((i-1.5)*.16*h,-.26*h,.17*h,.025*h,.03*h,.34*h,'Klinker')
    y = -.43*h
    b.block(0,y,.3*h,.22*h,.22*h,.6*h,'Klinker')
    for z in (.2,.4,.6):
        b.block(0,y,z*h,.24*h,.24*h,.018*h,'Werkstein')
    for i in range(4):
        f = Plot(b,0,y,0,i*pi/2)
        for u in (-.045,.045):
            arch(f,u*h,-.112*h,.45*h,.05*h,.11*h,.025*h,'smoke',6)
        archivolt(f,0,-.112*h,.33*h,.036*h,.036*h,.012*h,.02*h,'Werkstein',10,0,tau)
    lathe(b,0,y,[(.61*h,.165*h),(.63*h,.168*h),(.69*h,.12*h),(.735*h,.066*h),(.76*h,.05*h)],'Schiefer',8,pi/8)
    lathe(b,0,y,[(.75*h,.045*h),(.82*h,.045*h)],'Putz weiß',8,pi/8)
    lathe(b,0,y,[(.82*h,.058*h),(.84*h,.055*h),(.88*h,.02*h),(.93*h,.008*h),(1.*h,.003*h)],'Schiefer',8,pi/8)
    b.block(0,y,1.01*h,.05*h,.008*h,.03*h,'Gold')
    return b


town.put(margareta(5.),*ort(12.2,24.),-.55,name='St. Margareta',haze=.05,flood=.4,clear=.5)
town.avenue([(ort(-14.,36.)),(ort(-13.4,50.)),(-15.8,62.8),(-15.6,63.)],1.,trees=True)
town.avenue([(2.7,78.),(8.,83.),(18.,90.),(34.,99.)],.9,trees=True)


def bezirk(x, d):
    r, u = town.rng.random(), u_von(x,d)
    if d < 34 and u < 10.8:
        return 'old' if r < .84 else 'villas' if r < .94 else 'park'
    if u >= 10.8 and d < 37:
        return 'villas' if r < .5 else 'park' if r < .8 else 'copse'
    if u > 10. and d < 53:
        return 'industry'
    if u < -9. and d < 74:
        return 'quarter' if r < .62 else 'old' if r < .86 else 'park'
    if u < -6.5 and d < 100:
        return 'industry' if r < .7 else 'copse'
    if ufer(x,d) < 7.:
        return 'field' if r < .8 else 'copse'
    return ('field','field','copse','field','village','villas','field','field')[int(8*r)]


def bebaut(x, d):
    u = u_von(x,d)
    if ufer(x,d) < 1.5 or d < np.interp(x,(-30.,-22.,-17.,-10.,-5.,5.,14.,24.,32.),(7.,9.6,14.,15.8,16.8,17.8,20.6,23.4,24.)):
        return False
    if 3.6 < u < 10.9 and 66. < d < 95. or -.6 < u < 3.6 and 70. < d < 80.:
        return False
    return not (-9.2 < u < 10.9 and (25. if u > 4.6 else 26.6) < d < 64.)


town.fill(bezirk,where=bebaut,lamps=5,leafy=.8,lit=.34,
          walls=('f1e8d8','e9dcc4','b9705a','a9583f','dcb48c','f6f0e4'),roofs=('a4553f','8c4c3a','5a5a60','7b5a52','6a666a'))
town.stats()
bd.plain('Duisburger Süden',7,near=104.,far=190.,level=boden(104.)-.12,top=.3843,haze=(.36,.56),shrink=.5,leafy=.55)
bd.hills('Bergisches Land',[(-40,.2),(-24,.25),(-12,.3),(-4,.42),(3,.6),(9,.85),(14,1.),(19,1.2),(25,1.15),(40,1.4)],d=184.,foot=.3843,haze=.58,canopy=.05,seed=3)
bd.hills('Duisburger Wald',[(-40,.22),(-26,.3),(-17,.24),(-10,.34),(-3,.3),(4,.42),(10,.36),(17,.52),(24,.46),(40,.5)],d=160.,foot=.3845,haze=.42,canopy=.08,seed=5)

group('13  •  Flachsmarkt und Bleiche')


def kahn(p, x, d, turn, L=1.9, m='Holz', ruderer=None):
    """A rowing boat, on its own or with somebody at the oars."""
    q = Plot(p,x,d,WASSER,turn)
    form = ((-.5,.62),(-.3,.92),(0,1.),(.24,.84),(.4,.46),(.5,.03))
    b, rows = .17*L, []
    for z,k in ((-.06,.6),(.07,.88),(.2,1.),(.22,1.07)):
        rand_ = [(u*L*(1+.08*k),-v*b*k,z+.09*max(0,u)) for u,v in form]
        rows.append(rand_+[(u,-v,w) for u,v,w in rand_[::-1]])
    rings(q,rows[:3],m,False)
    rings(q,rows[2:],'Putz weiß',False)
    q.face([(u,v,.09) for u,v,_ in rows[1]],'Holz alt')
    for u in (-.27,-.02,.22):
        q.block(u*L,0,.15,.07*L,1.5*b,.025,'Holz')
    if ruderer:
        q.vertical(-.02*L,0,.15,.42,.06,ruderer,.045,n=7)
        lathe(q,-.02*L,0,[(.4,.02),(.44,.045),(.49,.045),(.53,.015)],'c1845a',7)
        for s in (-1,1):
            q.tube((-.02*L+.05,s*.05,.34),(-.02*L+.2,s*(b+.42),.04),.012,'Holz',n=4)


def schwan(p, x, d, turn, k=1.25, m='Leinen'):
    q = Plot(p,x,d,WASSER,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),b*sin(j*pi/4),z) for j in range(8)] for u,a,b,z in
             ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],m)
    for a,b in zip(((.14,.08),(.2,.2),(.17,.31),(.2,.37)),((.2,.2),(.17,.31),(.2,.37),(.28,.35))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.026,m,.024,n=6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'d9762e',.006,n=5)


p = city_parts()
for x,d,turn in ((-9.4,-4.6,.5),(-8.4,-5.7,.3),(-10.2,-2.2,-.4),(5.3,-8.9,2.8),(6.6,-8.1,2.6),(-4.6,-9.6,.1),(10.4,-6.,3.),(-10.6,3.4,-.9),(24.,-4.6,3.1)):
    schwan(p,x,d,turn,hand.uniform(1.1,1.35))
for i in range(4):
    schwan(p,6.2-.34*i,-9.7-.1*(i%2),2.8,.55,'c9bda8')   # cygnets
p.draw('Schwäne',0,0,0)
p = city_parts()
steg = Plot(p,-7.7,-12.2,-.12,1.32)
for i in range(16):
    steg.block(-.5+.16*i,0,0,.145,.9,.05,'Holz')
for i in range(3):
    for s in (-1,1):
        steg.vertical(.2+.85*i,s*.4,-1.1,.34 if i%2 == 0 else .04,.045,'Holz alt',n=6)
kahn(p,-8.9,-10.2,1.5,1.9,'c9503f')
kahn(p,-6.,-10.6,1.2,1.9,'3f6a8f')
kahn(p,-8.3,-.7,-1.1,1.8,'Holz','c9503f')
p.draw('Kähne',0,0,0)

surface('Leinen roh','c6b594',.85,texture=('a4926f',(3.,3.,3.),.02))
surface('Leinen halb','e6dcc4',.85,texture=('cbbd9f',(3.,3.,3.),.02))
stoffe = [surface('Stoff '+t,t,.8) for t in ('c8443a','3f6f9a','dba03c','4f8058','f6f0e2','9a5a86','d9805a')]
waren = ['c9803f','b9553a','e2c27a','8f6a48','d8d0c0','5f7f8f','a9b26a','ddb9a0']


def stand(p, x, d, turn, k, w=1.75, l=1.1):
    """A market stall under a striped awning."""
    q = Plot(p,x,d,gelaende(x,d),turn)
    for u in (-w/2,w/2):
        for v,h in ((-l/2,.98),(l/2,1.12)):
            q.vertical(u,v,-.05,h,.028,'Holz',n=5)
    n = 8
    for i in range(n):
        a, b, m = (i/n-.5)*(w+.2), ((i+1)/n-.5)*(w+.2), stoffe[k%7] if i%2 else 'Leinen'
        rows = [(-l/2-.2,.82),(-l/2-.18,.97),(0,1.45),(l/2+.16,1.08)]
        for (v,z),(e,f) in zip(rows,rows[1:]):
            q.face([(a,v,z),(b,v,z),(b,e,f),(a,e,f)],m)
    for s in (-1,1):
        q.face([(s*(w/2+.1),-l/2-.18,.97),(s*(w/2+.1),l/2+.16,1.08),(s*(w/2+.1),0,1.45)][::s],'Leinen')
    q.block(0,-l/2+.12,.24,w*.94,.42,.48,'Holz')
    q.block(0,-l/2+.12,.5,w,.5,.04,'Holz alt')
    q.face([(-w*.48,-l/2-.1,.06),(w*.48,-l/2-.1,.06),(w*.48,-l/2-.1,.48),(-w*.48,-l/2-.1,.48)],stoffe[(k+4)%7])
    r = Random(k*7+3)
    for i in range(11):
        u, v, t = (i/10-.5)*w*.86, -l/2+r.uniform(-.02,.24), r.choice(waren)
        if k%3 == 0:
            lathe(q,u,v,[(.52,.05),(.58,.075),(.65,.045),(.68,.055)],t,8)          # pottery
        elif k%3 == 1:
            q.block(u,v,.56,.12,.2,.09,r.choice(('Leinen','e8dcc4','c4d0d8','d9c8a8')))   # bolts of linen
        else:
            lathe(q,u,v,[(.52,.055),(.6,.075),(.61,.02)],t,8)                      # baskets and bread
    q.vertical(.2*w,.12,.0,.62,.09,stoffe[(k+2)%7],.075,n=7)
    lathe(q,.2*w,.12,[(.62,.03),(.67,.055),(.74,.055),(.79,.02)],'c1845a',7)
    if k%2:
        # Hang the day's weaving under the back eave facing the green.
        q.tube((-.81,.55,.94),(.81,.55,.94),.02,'Holz',n=5)
        for j in range(4):
            u = .39*(j-1.5)
            lo = .28+.09*((j+k)%3)
            q.face([(a,.56,h) for a,h in ((u-.16,.95),(u+.16,.95),(u+.16,lo),(u-.16,lo))],
                   stoffe[(j+k)%7])
            q.block(u,.574,lo+.062,.319,.012,.035,'Leinen')


def ritterzelt(p, x, d, r, h, k):
    """A round tent for the knights' camp, its walls in stripes."""
    z = gelaende(x,d)
    q, n = Plot(p,x,d,z), 16
    for i in range(n):
        a, b, m = i*tau/n, (i+1)*tau/n, stoffe[k] if i%2 else 'Leinen'
        ring = lambda s, w: ((s*cos(a),s*sin(a),w),(s*cos(b),s*sin(b),w))
        (c,e), (f,g), (i0,i1), (j0,j1) = ring(r,-.05), ring(.94*r,.52*h), ring(1.04*r,.5*h), ring(.02,h)
        q.face([c,e,g,f],m)
        q.face([i0,i1,j1,j0],m)
    q.vertical(0,0,h-.05,h+.5,.018,'Holz',n=5)
    f = Plot(q,0,0,0,.35)
    f.face([(-.24,-.96*r,0),(.24,-.96*r,0),(0,-.95*r,.5*h)],'Sockel')
    return x, d, z+h+.47


def wimpel(name, x, d, z, L, m, turn=.12, tief=.34, kreuz=None):
    """A pennon that tapers to its tip. The first points are at the pole."""
    b, n = city_parts(), 12
    punkte = [[(L*i/n,.07*L*i/n*sin(6.4*i/n+.6*j),-(.5*tief*L*(1-(1-.94*i/n)*(1-2*j/3)))-.1*L*(i/n)**2) for j in range(4)] for i in range(n+1)]
    for i in range(n):
        for j in range(3):
            b.face([punkte[i][j],punkte[i+1][j],punkte[i+1][j+1],punkte[i][j+1]],kreuz if kreuz and (j == 1 or i in (3,4)) else m)
    ob = b.draw(name,x,d,z,turn)
    ob['breeze'] = 1.
    return ob


p = city_parts()
markt = bd._walk(marktweg,.5)
for i,(t,s) in enumerate(((.10,1),(.165,-1),(.19,1),(.265,-1),(.285,1),(.36,-1),(.375,1),(.455,-1),(.47,1),(.55,1),(.555,-1),(.64,-1))):
    x, d, u, v = markt[int(t*len(markt))]
    stand(p,x-s*v*1.55,d+s*u*1.55,atan2(v,u)+(0. if s > 0 else pi),i)
for i,(x,d,turn) in enumerate(((3.6,-24.,.3),(6.6,-21.6,.3),(9.4,-19.4,.2),(6.,-18.2,.1))):
    stand(p,x,d,turn,12+i)
spitzen = [ritterzelt(p,x,d,r,h,k) for x,d,r,h,k in ((13.8,-30.6,1.25,2.3,0),(17.,-28.6,1.1,2.05,1),(16.4,-33.4,1.05,1.95,2))]
p.draw('Marktstände',0,0,0)
for i,(x,d,z) in enumerate(spitzen):
    wimpel('Wimpel %d'%i,x,d,z,1.15,stoffe[(0,1,2)[i]])

# The tilt yard of the knights: a barrier hung with cloth between two rows of pennons.
p = city_parts()
for i in range(12):
    q = Plot(p,8.4,-35.4,gelaende(8.4,-35.4),.22)
    u = (i-5.5)*.56
    q.block(u,0,.5,.56,.06,.34,stoffe[1] if i%2 else 'Leinen')
    q.face([(u-.28,-.03,.33),(u,-.03,.1),(u+.28,-.03,.33)],stoffe[1] if i%2 else 'Leinen')
    q.face([(u-.28,.03,.33),(u+.28,.03,.33),(u,.03,.1)],stoffe[1] if i%2 else 'Leinen')
for i in range(7):
    q.vertical((i-3)*1.12,0,-.05,.74,.035,'Holz',n=5)
stangen = [(u,v) for v in (-1.9,1.9) for u in (-3.6,0.,3.6)]
for u,v in stangen:
    q.vertical(u,v,-.05,1.72,.024,'Holz',n=5)
for v in (-1.9,1.9):
    q.block(0,v,.34,7.2,.03,.03,'Holz')
for u,v,k in ((-4.9,1.2,1),(5.5,-1.5,2),(-5.9,1.,3)):
    # Shields on their stands.
    f = Plot(q,u,v)
    f.vertical(0,0,-.05,.7,.03,'Holz',n=5)
    f.face([(a,-.05,.5+b) for a,b in ((0,-.26),(.17,-.08),(.19,.2),(-.19,.2),(-.17,-.08))],stoffe[k])
    f.face([(a,-.06,.5+b) for a,b in ((-.035,-.2),(.035,-.2),(.035,.19),(-.035,.19))],'Leinen')


def ross(q, u, v, turn, fell, tuch, k=1.):
    """A rider leans forward, aiming for the little ring hanging beside the rail."""
    f = Plot(q,u,v,0.,turn,k)
    rings(f,[[(x,w*cos(j*pi/4),z+h*sin(j*pi/4)) for j in range(8)] for x,z,w,h in
             ((-.37,.52,.03,.04),(-.33,.53,.11,.13),(-.12,.5,.125,.14),(.12,.5,.12,.14),(.28,.55,.1,.13),(.36,.6,.05,.08))],fell)
    f.tube((.28,0,.6),(.46,0,.84),.09,fell,.06,n=7)
    f.tube((.43,0,.86),(.63,0,.74),.06,fell,.035,n=6)
    for y in (-.045,.045):
        f.tube((.46,y,.88),(.48,y*1.35,.964),.021,fell,.004,n=4)
    for x,y,knee,foot,h in ((-.28,-.07,-.35,-.26,.095),(-.28,.07,-.33,-.5,0.),
                            (.24,-.07,.39,.52,0.),(.24,.07,.33,.18,.18)):
        f.tube((x,y,.46),(knee,y,.27),.044,fell,.031,n=5)
        f.tube((knee,y,.27),(foot,y,h+.033),.029,fell,.019,n=5)
        f.vertical(foot,y,h,h+.048,.036,'382e2a',.024,n=5)
    f.tube((-.36,0,.56),(-.64,.05,.42),.055,'443b3a',.019,n=5)
    for y in (-1,1):
        f.face([(-.36,y*.14,.62),(.26,y*.14,.62),(.3,y*.16,.23),(-.46,y*.16,.23)][::y],tuch)
        for i in range(5):
            a = -.46+.152*i
            f.face([(a,y*.16,.23),(a+.152,y*.16,.23),(a+.076,y*.162,.15)][::y],
                   stoffe[2] if i%2 else 'Leinen')
        f.tube((-.02,y*.09,.66),(.06,y*.17,.36),.04,'8d9294',n=5)
    f.face([(-.36,-.14,.62),(.26,-.14,.62),(.26,.14,.67),(-.36,.14,.67)],tuch)
    f.vertical(-.02,0,.62,.95,.08,tuch,.1,n=7)
    lathe(f,-.02,0,[(.94,.03),(.97,.06),(1.05,.062),(1.1,.02)],'b9c0c2',8)
    f.tube((-.01,0,1.07),(-.18,.02,1.24),.049,tuch,.067,n=6)
    f.tube((-.18,.02,1.24),(-.32,.05,1.17),.067,tuch,.008,n=5)
    f.tube((-.02,.09,.88),(.13,.16,.85),.034,'b9c0c2',n=5)
    f.tube((-.02,-.09,.88),(.17,-.17,.78),.034,'b9c0c2',n=5)
    f.tube((.17,-.17,.78),(.47,-.075,.77),.009,'Holz',n=4)
    def shaft(j):
        return -.43+.25*j,.16,.78+.03*j
    for i in range(9):
        f.tube(shaft(i),shaft(i+1),.028-.002*i,'Leinen' if i%2 else tuch,n=5)


ross(q,-2.18,-.83,.032,'6b4a35',stoffe[1],1.17)
ross(q,2.65,.85,pi+.02,'d9d2c6',stoffe[0],1.17)
q.vertical(0,0,.69,1.92,.036,'Holz',n=6)
q.block(0,0,1.88,.061,1.44,.067,'Holz')
for side in (-1,1):
    v = side*.58
    q.vertical(0,v,1.43,1.89,.015,'Holz',n=4)
    for i in range(14):
        a, b = tau*i/14, tau*(i+1)/14
        q.tube((.05*cos(a),v+.155*cos(a),1.28+.155*sin(a)),
               (.05*cos(b),v+.155*cos(b),1.28+.155*sin(b)),.022,'e9b747',n=5)
p.draw('Turnierplatz',0,0,0)
for i,(u,v) in enumerate(stangen):
    x, d, z = q.point(u,v,1.68)
    wimpel(f'Wimpel am Turnierplatz {i}',x,d,z,.85,stoffe[(0,1,2,3,0,1)[i]],.2)

# Blue flax beside the path, and linen laid out to bleach on the grass.
surface('Flachs','7a964c',.85,texture=('57733c',(1.6,2.4,1.6),.03))
surface('Fahrgasse','8d9a62',.85,texture=('6f7d4a',(2.,2.,2.),.02))


def saum(line, x):
    xs, ds = zip(*sorted(line))
    return float(np.interp(x,xs,ds))


def xweg(line, d):
    ds, xs = zip(*sorted((b,a) for a,b in line))
    return float(np.interp(d,ds,xs))


hauptkurve, flachskurve = kurve(hauptweg), kurve(flachsweg)


def ackerrand(d):
    """The far left side of the field."""
    return -19.4+.145*(-26.-d)


ecke = next(d for d in (-22.-.05*i for i in range(200)) if d < saum(flachskurve,xweg(hauptkurve,d)-1.35)-1.1)


def acker(s, t):
    """A point of the field: s across from the left, t from the front to the path behind it."""
    d = -72.+(ecke+72.)*t
    x0, x1 = ackerrand(d), xweg(hauptkurve,d)-1.35
    x = x0+(x1-x0)*s
    return x, d+t**3*(saum(flachskurve,x)-saum(flachskurve,x1))


p = city_parts()
for i in range(44):
    for j in range(90):
        k = [acker(a/44,b/90) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        p.face([(x,d,gelaende(x,d)+.045) for x,d in k],'Fahrgasse' if i in (13,15,30,32) else 'Flachs')
p.draw('Field',0,0,0)
halme = Batch([foliage('Flachs '+h,h) for h in ('6f8f4e','86a35c','587a42','98abe0','b0c0ee','8299d6','d0dbf6')])
r = Random(88)
for _ in range(11600):
    # Sown in drills, with the tracks of the tractor left open.
    s, t = (r.randrange(58)+.5+r.uniform(-.24,.24))/58, r.random()
    x, d = acker(s,t)
    if d < -62. or abs(x) > 21.6*(200+d)/200+1. or any(abs(44*s-k) < .62 for k in (13.5,15.5,30.5,32.5)):
        continue
    z, h = gelaende(x,d), r.uniform(.3,.46)
    a, b = xyz(x,d,z), xyz(x+r.uniform(-.06,.1),d+r.uniform(-.04,.04),z+h)
    for _ in range(2):
        e = xyz(cos(t := r.uniform(0,pi)),sin(t),0)*.034
        halme.face([a-e,a+e,b+e*r.uniform(-3,3)],r.choice((0,1,2)))
    for _ in range(2):
        c, k, t = b+xyz(r.uniform(-.1,.1),r.uniform(-.1,.1),r.uniform(-.03,.04)), r.uniform(.045,.075), r.uniform(0,pi)
        e, f = xyz(cos(t),sin(t),.2)*k, xyz(-sin(t),cos(t),-.1)*k
        halme.face([c+e,c+f,c-e,c-f],r.choice((3,3,4,4,5,6)))
halme.flush('Ground cover • Flachs')
p = city_parts()
for i in range(9):
    # Strips of linen on the bleaching green, from the raw grey to the finished white.
    x, d, l = 5.3+1.36*i, -47.4+.5*i, 9.4-.7*(i%3)
    n, c, s = 24, cos(1.24), sin(1.24)
    schwung = lambda t: .05*sin(3.1*t+1.7*i)+.025*sin(9.*t+i)
    for j in range(n):
        ring = [(x+c*(u-.5)*l-s*(v+schwung(u)),d+s*(u-.5)*l+c*(v+schwung(u))) for u,v in ((j/n,.4),(j/n,-.4),((j+1)/n,-.4),((j+1)/n,.4))]
        p.face([(a,b,gelaende(a,b)+.035) for a,b in ring],('Leinen roh','Leinen halb','Leinen')[i//3])
p.draw('Ground cover • Leinen',0,0,0)
p = city_parts()
for i in range(9):
    # The rest of each strip is still on its roll.
    x, d, l, m = 5.3+1.36*i, -47.4+.5*i, 9.4-.7*(i%3), ('Leinen roh','Leinen halb','Leinen')[i//3]
    c, s = cos(1.24), sin(1.24)
    a, b = x+c*(.5*l+.1), d+s*(.5*l+.1)
    q = Plot(p,a,b,gelaende(a,b)+.17,1.24-pi/2)
    q.tube((-.42,0,0),(.42,0,0),.17,m,n=12)
    q.tube((-.5,0,0),(.5,0,0),.03,'Holz',n=5)
for x,d,m in ((3.4,-41.2,'Leinen roh'),(4.1,-40.8,'Leinen halb'),(17.4,-39.4,'Leinen'),(16.8,-39.,'Leinen halb')):
    lathe(p,x,d,[(gelaende(x,d)-.02,.2),(gelaende(x,d)+.24,.28)],'c49a62',12)      # baskets of cloth
    lathe(p,x,d,[(gelaende(x,d)+.2,.24),(gelaende(x,d)+.32,.18),(gelaende(x,d)+.36,.04)],m,10)
p.draw('Leinenrollen',0,0,0)

# A dyer's frame with indigo prints next to the unbleached linen. Each
# pattern follows the folds of a single piece of cloth hung over the bar.
p = city_parts()
x, d = 8.95,-40.44
rahmen = t = Plot(p,x,d,gelaende(x,d),.16)
for s in (-1,1):
    t.vertical(s*2.21,0,-.14,1.32,.043,'Holz',n=6)
    t.tube((s*2.21,0,.85),(s*2.21,-.46,-.05),.033,'Holz',n=5)
t.tube((-2.35,0,1.26),(2.35,0,1.26),.037,'Holz',n=6)
for sign in (-1,1):
    t.vertical(sign*2.21,0,1.31,1.5,.077,'Laterne',.064,n=6)
    t.vertical(sign*2.21,0,1.5,1.56,.093,'Eisen',.023,n=6)
for i in range(5):
    def cloth(u,v):
        return (.84*(i-2)+.75*u,-.06+.053*sin(9*u+i)*v-.12*v*v,1.29-v*(.87+.06*(i%3)))
    for j in range(8):
        for k in range(10):
            border = k in (1,9) or j in (0,7)
            motif = abs(j-3.5)+abs(k-5)==2.5 if i%2 else (j+k)%4 == 0
            m = 'Leinen' if (border and (k+j)%2) or (not border and motif) else ('25466d','396491','285375')[i%3]
            t.face([cloth(jj/8-.5,kk/10) for jj,kk in ((j,k),(j,k+1),(j+1,k+1),(j+1,k))],m)
    for sign in (-1,1):
        t.block(.84*(i-2)+sign*.27,-.055,1.276,.042,.057,.157,'bf9865')
p.draw('Flachsmarkt • Blaudruck',0,0,0)

group('18  •  Eichen, Linden und Kopfweiden')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2b462b','3a5a31','517a38','6d9540','92aa4b','4a6e44','7b9e55','a2b664','c2c878','345a3b','577e3e')])
twigs, wood = city_parts(), Random(5150)
linde, pappel, weide, eiche, obst = (0,1,2,3), (1,10,2,3), (5,6,7,8), (0,9,1,10), (2,3,4,7)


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


def hoehe(x, d):
    return gelaende(x,d) if d < 12 else boden(d)


def baum(x, d, h, spread=1., shade=linde, sprigs=32, n=15, leaf=.7, z=None):
    """An upright tree with a full crown."""
    z = hoehe(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def alteiche(x, d, h, weit=1., shade=eiche, dicht=1.):
    """An old oak: a short thick trunk, limbs that reach far out and a crown in separate clouds."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    a0 = wood.uniform(0,tau)
    fork = x+.03*h, d, z+.24*h
    twigs.tube((x,d,z-.15),(x,d,z+.05*h),.075*h,'Bark',.05*h,8)
    twigs.tube((x,d,z+.05*h),fork,.05*h,'Bark',.042*h,8)
    clouds = [(0.,.1,.86)]+[(tau*i/5+.3,.27,.72) for i in range(5)]+[(tau*i/8,.4,.5+.06*(i%2)) for i in range(8)]
    for a,w,e in clouds:
        a, w = a+a0+wood.uniform(-.2,.2), w*h*weit*wood.uniform(.9,1.1)
        c = x+w*cos(a), d+w*sin(a), z+h*(e+wood.uniform(-.03,.03))
        knie = x+.5*w*cos(a+.2), d+.5*w*sin(a+.2), z+h*(.26+.42*(e-.26))
        twigs.tube(fork,knie,.028*h,'Bark',.018*h,5)
        twigs.tube(knie,c,.018*h,'Bark',.006*h,5)
        k = .155*h
        for j in range(round(5*dicht)):
            b, s = 2.4*j+a, (0. if j == 0 else .62*k)
            q = c[0]+s*cos(b)*weit, c[1]+s*sin(b)*weit, c[2]+(.35*k if j == 0 else wood.uniform(-.3,.3)*k)
            zweig(xyz(*q),.92*k*weit,.66*k,shade,14,.62)
    span.finish()


def kopfweide(x, d, h):
    """A pollard willow of the Lower Rhine: a stout trunk with a head of straight young shoots."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x+.03*h,d,z+.36*h),.07*h,'Bark',.055*h,8)
    lathe(twigs,x+.03*h,d,[(z+.33*h,.05*h),(z+.39*h,.095*h),(z+.46*h,.1*h),(z+.5*h,.055*h)],'Bark',8)
    for i in range(34):
        a, lean = 2.4*i, .12+.75*sqrt(i/34)
        root = xyz(x+.03*h+.05*h*cos(a),d+.05*h*sin(a),z+.47*h)
        way = xyz(cos(a)*lean,sin(a)*lean,1.).normalized()
        l = h*wood.uniform(.42,.58)
        tip = root+way*l-up*.12*h*lean*lean
        e = way.cross(up).normalized()*.009*h
        crowns.face([root-e,root+e,tip],8)
        for j in range(12):
            p = root.lerp(tip,.1+.082*j)
            side = xyz(cos(a+j*2.1),sin(a+j*2.1),.35)
            e = p+side*.105*h
            w = side.cross(up).normalized()*.02*h
            crowns.face([p,p.lerp(e,.5)-w,e,p.lerp(e,.5)+w],wood.choice(weide))
    span.finish()


def trauerweide(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(16):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/16)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        zweig(xyz(*c),.13*h,.1*h,weide,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = wood.choice(weide)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            shade if i%3 else wood.choice(weide))
            q = e
    span.finish()


def busch(x, d, r, shade=None):
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(5):
        a = 2.4*j
        zweig(xyz(x+.5*r*cos(a),d+.5*r*sin(a),z+r*wood.uniform(.35,.7)),.7*r,.6*r,shade or wood.choice((linde,weide,eiche)),8)
    span.finish()


def hain():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x,d,h,weit in ((-11.8,-17.8,6.4,1.),(-20.6,-16.6,6.8,1.05),(12.7,-13.9,5.,.95),(23.4,-15.4,6.4,1.05),(21.6,-29.6,6.8,1.),(16.4,-48.6,7.6,1.05),
                   (-19.4,-48.,7.4,1.)):
    alteiche(x,d,h,weit)
hain()
for x,d,h,spread,shade in ((-16.2,-20.2,4.8,1.05,linde),(-24.,-21.,5.4,1.1,linde),(18.6,-22.4,4.4,1.05,linde),(24.4,-21.6,5.6,1.1,obst),
                           (2.4,-46.8,3.3,1.1,linde),(.7,-54.4,3.8,1.1,linde),(20.6,-39.,5.6,1.05,linde),
                           (20.6,11.7,4.9,1.05,linde),(23.8,12.2,4.6,1.1,obst),(28.6,-.4,4.8,1.1,linde),(26.,-1.,3.4,1.1,obst),
                           (30.4,5.4,5.2,1.1,linde),(-.9,1.4,3.7,1.,linde)):
    baum(x,d,h,spread,shade)
hain()
trauerweide(-11.9,-9.8,3.7,.12)
trauerweide(11.2,-2.7,2.7,-.1)
trauerweide(22.6,-3.2,3.,-.1)
for (x,d),h in zip(rand(.75,.50,.93)[1::3],(2.,1.8,2.1,1.7,1.9,2.,1.8,2.1,1.8,2.,1.9)):
    kopfweide(x,d,h)
for x,d,h in ((-20.4,-27.6,2.7),(-19.4,-33.8,2.9),(-18.4,-40.2,3.),(26.2,-8.8,2.4),(30.,-9.,2.6)):
    kopfweide(x,d,h)
hain()
for x,d,h in ((-22.9,1.4,1.9),(-20.1,3.9,2.),(-17.6,7.4,1.8),(-13.6,12.8,2.1),(-10.9,14.3,1.9),(-8.1,14.7,2.),(-5.2,15.4,1.9),(.6,15.6,1.8),(3.5,16.2,1.9),
              (6.4,16.9,1.9),(9.4,17.9,2.),(12.2,18.8,1.9),(15.,19.7,2.),(18.,20.7,2.1),(21.4,21.7,2.),(25.6,21.2,2.3),(28.,19.6,2.6),
              (9.6,-1.,1.3),(12.8,.7,1.35),(14.4,-1.6,1.4),(19.4,.6,1.5),(21.2,-.9,1.4),(24.4,1.2,1.5)):
    baum(x,d,h,1.25,obst if wood.random() < .6 else linde,16,10,.8)
hain()
for x,d,r in ((-15.4,-14.4,.6),(-17.6,-13.6,.7),(-7.2,-18.6,.5),(-9.4,-20.8,.55),(15.2,-12.4,.55),(20.6,-11.9,.6),(-3.3,-6.4,.34),(-5.9,-1.9,.36),(-6.6,.4,.4),
              (5.9,-2.5,.36),(4.3,-4.9,.34),(-6.6,2.9,.4),(6.4,1.5,.3),(-21.4,-41.,.8),(-17.4,-52.,.9),(14.,-53.6,.9),(19.,-44.6,.8),(18.7,-33.4,.7),
              (19.8,-25.9,.6),(13.3,8.9,.5),(7.3,6.5,.4),(24.8,7.3,.5),(19.8,5.2,.45),(-22.8,-24.,.7)):
    busch(x,d,r)
hain()


def schilf(x, d):
    """A clump of reeds at the water's edge."""
    for _ in range(12):
        a, b, h = x+wood.uniform(-.3,.3), d+wood.uniform(-.26,.26), wood.uniform(.35,.72)
        root = xyz(a,b,max(WASSER,gelaende(a,b))-.05)
        bend, w = xyz(wood.uniform(-.1,.14),wood.uniform(-.08,.08),0), xyz(1,wood.uniform(-.6,.6),0)*.022
        crowns.face([root-w,root+w,root+up*h+bend],wood.choice((3,4,6,7,8)))


def uferlinie(form, k):
    """Points of an outline, moved outwards by k metres."""
    line, n = form.line, len(form.line)
    for i in range(n):
        (e,f), (g,h) = line[i-1], line[(i+1)%n]
        l = hypot(g-e,h-f)
        yield line[i][0]+(h-f)*k/l, line[i][1]-(g-e)*k/l


for form,k,share in ((graben,.12,.34),(vorburg,.3,.42),(burginsel,.3,.2)):
    for x,d in uferlinie(form,k):
        if abs(x) < 27. and hypot(x+7.7,d+12.2) > 1.3 and hypot(x-16.9,(d+5.5)*.4) > 1.4 and hypot(x-7.4,d-3.) > 1.6 and wood.random() < share:
            schilf(x,d)
crowns.flush('Crown clusters • Schilf')['breeze'] = .3

blueten = Batch([foliage('Blüte '+h,h) for h in ('d8412f','f4c534','f7efdf','d86f94','8a62a8','4f7d39','6f9943','4a7a4c','6f9a5c')])
for (x,d),n in (((-11.6,-1.6),9),((-10.8,-6.4),8),((9.4,-7.7),8),((14.,-6.2),7),((-4.4,7.3),9),((3.4,7.9),7),((27.4,-4.7),8),((-9.,6.2),8)):
    # Water lilies.
    for i in range(n):
        a, w = 2.4*i, .24*sqrt(i+.3)
        c, r = xyz(x+w*cos(a)*1.4,d+w*sin(a),WASSER+.03), wood.uniform(.12,.18)
        blueten.face([c+xyz(cos(t),sin(t),0)*r for t in (a+.2+k*(tau-.4)/7 for k in range(8))],wood.choice((7,8)))
        if i%3 == 0:
            for t in range(5):
                e = xyz(cos(t*tau/5),sin(t*tau/5),.9)*.07
                blueten.face([c+up*.02,c+e*.7+xyz(-sin(t*tau/5),cos(t*tau/5),0)*.03,c+e+up*.02,c+e*.7-xyz(-sin(t*tau/5),cos(t*tau/5),0)*.03],2 if i%2 else 3)


def beet(line, width, tones, per=70, h=.13):
    """A flower bed along a line."""
    for x,d,u,v in bd._walk(line,.25):
        for _ in range(round(.25*per)):
            o, t, r, turn = wood.uniform(-.5,.5)*width, wood.uniform(-.13,.13), wood.uniform(.035,.06), wood.uniform(0,pi)
            a, b = x+u*t-v*o, d+v*t+u*o
            p, tilt = xyz(a,b,hoehe(a,b)+wood.uniform(.3,1.)*h), up*wood.uniform(-.5,.5)*r
            e, f = xyz(cos(turn),sin(turn),0)*r, xyz(-sin(turn),cos(turn),0)*r
            blueten.face([p+e+tilt,p+f-tilt,p-e+tilt,p-f-tilt],wood.choice(tones))


for line,tones in (([(7.9,5.9),(9.6,5.5)],(0,2,5,6)),([(11.2,5.),(13.3,4.7)],(3,2,5,6)),([(9.6,2.7),(12.4,2.1)],(1,2,4,5)),([(-3.3,-18.),(-2.6,-21.)],(0,1,5,6)),
                   ([(2.,-20.6),(2.2,-24.4)],(4,2,5,6)),([(-19.4,-2.7),(-16.6,-.4)],(0,2,3,5)),([(-15.5,2.),(-13.9,4.9)],(1,2,0,5)),([(-12.7,7.9),(-10.4,9.7)],(3,2,4,5))):
    beet(line,.42,tones)
blueten.flush('Quayside planting • Beete und Seerosen')['breeze'] = .2

wiese = Batch([foliage('Wiesenblume '+h,h) for h in ('fbf6ea','f4d34c','f3ead6','d9b7d8')])
for _ in range(3600):
    # Daisies and buttercups in drifts.
    x, d = wood.uniform(-24.,24.), wood.uniform(-64.,8.)
    if land(x,d) < .6 or sin(.6*x+.3*d)+sin(.41*d-.7*x)+wood.uniform(-1,1) < .5 or (d < -23. and ackerrand(d)-.4 < x < xweg(hauptkurve,d)-1.):
        continue
    if d > -5. and x < -14.5:
        continue
    c, k = xyz(x,d,gelaende(x,d)+.05), wood.uniform(.035,.06)
    wiese.face([c+xyz(cos(t),sin(t),.2)*k for t in (0.,1.57,3.14,4.71)],wood.choice((0,0,1,1,2,3)))
wiese.flush('Ground cover • Wiesenblumen')

group('19  •  Leute und Licht')
sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
r = Random(404)


def leute(points, width, count, a=0., b=1.):
    way = bd._walk(points,.4)
    for _ in range(count):
        x, d, u, v = way[int((a+(b-a)*r.random())*(len(way)-1))]
        o = r.uniform(-.38,.38)*width
        yield x-v*o, d+u*o, 0., r.choice((1,2,2,3))


gaeste = [*leute(hauptweg,1.5,16,.2),*leute(marktweg,1.3,46,.02,.86),*leute(flachsweg,1.1,7),*leute(rand(1.75,.83,1.36),1.15,22),*leute(gasse,1.2,18),
          *leute(hofweg,1.4,9)]
gaeste += [(r.uniform(3.2,11.5),r.uniform(-27.,-17.5),0.,r.choice((1,2,2,3))) for _ in range(34)]
gaeste += [(r.uniform(11.6,19.),r.uniform(-34.,-26.6),0.,r.choice((1,2))) for _ in range(8)]
yard = Plot(city_parts(),8.4,-35.4,0.,.22)
gaeste += [(*yard.point(r.uniform(-4.,4.),r.choice((-2.3,2.35,2.5)))[:2],0.,r.choice((1,2,3))) for _ in range(20)]
gaeste += [(r.uniform(4.,16.),r.uniform(-46.,-41.6),0.,1) for _ in range(5)]
gaeste += [(r.uniform(12.,24.),r.uniform(1.,4.6),0.,r.choice((1,2,3))) for _ in range(8)]
strollers('Besucher',9,gaeste,sommer,.48,ground=lambda x,d,z: hoehe(x,d)+.04)
q = Plot(city_parts(),mitte[0]+cos(norm)*.95,mitte[1]+sin(norm)*.95,HOF,norm)
strollers('Auf der Holzbrücke',4,[(*q.point(u,v)[:2],HOF,n) for u,v,n in ((.8,.1,2),(2.3,-.12,1),(3.4,.1,2))],sommer,.48)
strollers('Auf dem Bergfried',5,[(ecken[0][0]+1.05*sin(a),ecken[0][1]-1.05*cos(a),HOF+BRUST+.02,n) for a,n in ((-.75,2),(.2,1),(1.1,2))],sommer,.48)


def laterne(p, x, d, z):
    lathe(p,x,d,[(z-.1,.05),(z+.07,.045),(z+.12,.025),(z+1.02,.016)],'Eisen',6)
    lathe(p,x,d,[(z+1.,.04),(z+1.03,.08),(z+1.11,.092),(z+1.18,.072)],'Laterne',8)
    lathe(p,x,d,[(z+1.18,.105),(z+1.24,.024)],'Eisen',8)


def bank(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Eisen')
    q.block(0,0,.15,.62,.19,.03,'Holz')
    q.block(0,.1,.27,.62,.03,.14,'Holz')


lichter, p = [], city_parts()
for points,width,step,side in ((hauptweg,1.5,13,1),(marktweg,1.3,15,-1),(flachsweg,1.1,16,1),(rand(1.75,.83,1.36),1.15,11,-1),(gasse,1.25,9,-1),(hofweg,1.5,10,1)):
    way = bd._walk(points,.4)
    for i in range(step//2,len(way),step):
        x, d, u, v = way[i]
        a, b = x+v*side*(width/2+.25), d-u*side*(width/2+.25)
        laterne(p,a,b,hoehe(a,b))
        lichter.append((a,b,hoehe(a,b)+1.1))
        a, b = x+v*side*(width/2+.32)+1.2*u, d-u*side*(width/2+.32)+1.2*v
        if points is not gasse and points is not hofweg and i%2:
            bank(p,a,b,hoehe(a,b),atan2(v,u)+(pi if side > 0 else 0.))
p.draw('Laternen',0,0,0)
for i,(x,d,z) in enumerate(lichter):
    if i%2 == 0 and abs(x) < 24.:
        lamp('Laterne',xyz(x,d,z),190.,.1,'ffc47c')
X, D = ecken[0]
for a,far,power in ((-.75,6.6,620.),(.3,7.2,540.),(.95,5.6,420.)):
    # Floodlights on the outer bank wash the keep across the water.
    x, d = X+(R+far)*sin(a), D-(R+far)*cos(a)
    lamp('Bergfried • Strahler',xyz(x,d,gelaende(x,d)+.5),power,.5,'ffcf98',xyz(X+.6*R*sin(a),D-.6*R*cos(a),4.6))
lamp('Bergfried • Ausguck',xyz(X,D,HOF+BRUST+.8),70.,.3,'ffb866')
for i,(t,s) in enumerate(((.12,1),(.23,-1),(.33,1),(.42,-1),(.52,1))):
    x, d, u, v = markt[int(t*len(markt))]
    lamp('Markt • Laterne',xyz(x-s*v*.9,d+s*u*.9,gelaende(x,d)+1.35),230.,.25,'ffb765')
for x,d in ((4.4,-22.6),(8.,-20.6)):
    lamp('Markt • Laterne',xyz(x,d,gelaende(x,d)+1.4),230.,.25,'ffb765')
for u in (-2.4,2.4):
    for place,power in ((yard.point(u,-1.72,1.82),98.),(rahmen.point(u,-.22,1.43),32.)):
        lamp('Ritterwiese',xyz(*place),power,.21,'ffca82')
for x,d,z,goal,power in ((-7.9,-1.8,.1,(-5.5,1.1,2.8),80.),(-5.9,-7.,.1,(-3.7,-3.7,2.8),85.),(7.4,-2.2,.1,(5.1,-.3,2.6),70.),(9.3,1.6,.35,(9.6,6.2,1.5),80.),(12.6,1.2,.35,(12.,5.8,1.5),80.),
                         (15.6,3.2,.4,(17.4,6.,1.8),110.)):
    lamp('Burg • Strahler',xyz(x,d,z),power,.35,'ffcf98',xyz(*goal))
