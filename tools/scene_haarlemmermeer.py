"""Haarlemmermeer. The steam pumping station De Cruquius on the ring canal, looking east-south-east (110 degrees) from above the old bank.

The engine house stands some 190 m away and shows its west-north-west side: a round neo-Gothic drum of two storeys with eight cast-iron pump beams (the
eleven of older drawings belonged to its sister De Leeghwater) over a raised channel, and a link with the chimney to the rectangular boiler hall. The
canal runs along the dike above the polder that it once drained. Behind it stand, with the angles and distances pressed together: the battery near
Vijfhuizen (75 degrees), Amsterdam's Zuidas (90), the control tower of the airport (112), glasshouses, turbines and one of the bridges with a slanting
mast over the Hoofdvaart (164, in truth far outside the picture).
Not checked: the side on which the boiler hall stands, the outline of the chimney, the colour of the brick and the present bridge. The tongue of land,
the near bank with its houses, the bend of the canal on the right, the fields, the farms, the village churches, the places of the glasshouses and the
turbines, the clouds and all the boats are invented.
"""
from bisect import bisect_right
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13., 190., 3.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

lot = Random(1852)                        # the year in which the lake fell dry
lens = bd.Lens()
KIM, DIEP, peil = .425, 1.9, -.55         # the horizon in the frame. The polder and the canal lie this far below the crest of the dikes
polder = lens.recede(6.,-DIEP,172.,KIM)
TAB = np.arange(-95.,180.,.5)
TOP = np.array([polder(float(d)) for d in TAB])+DIEP
MIST = 30.,.02,172.,.42                   # the air over the polder


def grond(d):
    """The crest of the dikes. It sinks with the polder, so that the canal is the higher of the two everywhere."""
    return float(np.interp(d,TAB,TOP))


def veld(tone, **look):
    return bd._matter(tone,MIST,.1,**look)


def lucht(d):
    return MIST[1]+(MIST[3]-MIST[1])*min(1.,max(0.,(d-MIST[0])/(MIST[2]-MIST[0])))**.75


for name,tone,shade in (
        ('Wit','f5f1e6','dcd6c8'), ('Creme','eadfc6','cdbf9f'), ('Klinkers','96786a','6f5648'), ('Kade','b9b1a5','938c82'), ('Stoep','c6beb2','a29a8f'),
        ('Arduin','a7aaa8','7f8584'), ('Vlonder','a98a68','7b6242'), ('Grind','dccfb2','b9aa8b'), ('Hardsteen','a9aca8','7f8584'), ('Pleister','efe4cd','cdbf9f'),
        ('Pleister licht','f6eedb','dbcfb4'), ('Asfalt','77787c','5d5e63'), ('Fietspad','b0604f','8b4739'), ('Greppel','6d8f45','567638')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','b06a4a','7f4431'), ('Baksteen donker','84503c','5b3327'), ('Baksteen licht','c39065','97683f'), ('Kaaimuur','8d6655','65483c'),
                        ('Ketelsteen','b27858','7f4e3a')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade,course in (('Leien','5b6675','3c4754',.115), ('Lood','7d8893','58636e',.3), ('Riet','8d7a5c','63543e',.16)):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=course)
for name,tone,shade in (('Pannen','c25f3c','8f422d'), ('Pannen donker','8f4a38','643226'), ('Pannen zwart','55565d','383a41')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','333f41',.42,.3), ('Balans','2c4a48',.4,.25), ('Pomp','44575a',.4,.35), ('Rood','c4362a',.5,0.), ('Rubber','26282b',.8,0.), ('Eik','7a5638',.6,0.),
        ('Mast','a9743f',.45,0.), ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.), ('Tanzeil','9a4f30',.75,0.),
        ('Scheepsgroen','2f5a45',.45,.05), ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05),
        ('Mosterd','e0ab3e',.5,0.), ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('Donker','2b2d33',.85,0.), ('Brugwit','f7f5ee',.45,0.), ('Zwartbont','2c2a2c',.7,0.)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Lichtraam','ffb868','8a8378',day=.06,evening=.5,dusk=1.1,night=1.,dawn=.5)
gloed('Kerkraam','ffb45e','2f3b49',day=.0,evening=.13,dusk=.75,night=1.,dawn=.2)
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')


class Vak(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.hoek = turn+(into.hoek if isinstance(into,Vak) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Vak) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def glad(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def stappen(a, b, stap):
    n = max(1,round(abs(b-a)/stap))
    return [a+(b-a)*i/n for i in range(n+1)]


class Oever:
    """A shore as a line of points with the land on its left."""
    def __init__(self, punten, rond=3):
        for _ in range(rond):             # cut the corners until they are round
            punten = [punten[0],*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(punten,punten[1:]) for t in (.25,.75)],punten[-1]]
        self.punten, self.weg = punten, [0.]
        for a,b in zip(punten,punten[1:]):
            self.weg.append(self.weg[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.lengte = self.weg[-1]
        self.A = np.array(punten)

    def at(self, s, o=0.):
        """The point o metres inland after s metres, and the course there."""
        def op(s):
            s = min(max(s,0.),self.lengte)
            i = min(bisect_right(self.weg,s)-1,len(self.punten)-2)
            t = (s-self.weg[i])/max(1e-6,self.weg[i+1]-self.weg[i])
            (x,d), (X,D) = self.punten[i:i+2]
            return x+(X-x)*t, d+(D-d)*t
        (x,d), (X,D), (p,q) = op(s-.3), op(s+.3), op(s)
        a = atan2(D-d,X-x)
        return p-o*sin(a), q+o*cos(a), a

    def bij(self, d=None, x=None, vanaf=0.):
        """How far along the way it first reaches a depth or a distance from the middle."""
        k, doel = (1,d) if x is None else (0,x)
        for a,b,s,t in zip(self.punten,self.punten[1:],self.weg,self.weg[1:]):
            if t > vanaf and min(a[k],b[k]) <= doel <= max(a[k],b[k]) and a[k] != b[k]:
                return s+(t-s)*(doel-a[k])/(b[k]-a[k])
        return min((abs(p[k]-doel),s) for p,s in zip(self.punten,self.weg))[1]

    def ver(self, x, d):
        """Distance from the water, negative beyond the shore. Takes arrays too."""
        P = np.stack(np.broadcast_arrays(x,d),-1).astype(float)
        vorm, P, uit = P.shape[:-1], P.reshape(-1,1,2), []
        a, e = self.A[:-1], self.A[1:]-self.A[:-1]
        for Q in np.array_split(P,1+len(P)//6000):
            t = np.clip(((Q-a)*e).sum(-1)/(e*e).sum(-1),0.,1.)
            r = Q-a-t[...,None]*e
            w = np.hypot(r[...,0],r[...,1])
            kant = e[...,0]*r[...,1]-e[...,1]*r[...,0]
            uit.append(np.take_along_axis(w*np.sign(kant),w.argmin(-1)[:,None],-1)[:,0])
        return np.concatenate(uit).reshape(vorm)


group('09  •  Ringvaart')
ring = Oever([(-66.,44.),(-50.,27.5),(-38.,16.),(-28.,8.),(-20.,2.6),(-14.6,-.6),(-10.4,-2.2),(-6.,-2.5),(0.,-2.5),(5.,-2.5),(8.8,-3.),(12.6,-3.),(15.6,-1.2),(17.2,2.6),(17.6,8.),
              (17.9,16.),(19.,26.),(22.,36.5),(27.6,46.5),(36.,56.),(47.,65.)])
wal = Oever([(58.,58.),(46.,49.),(36.5,39.),(30.,28.),(27.,17.),(26.,7.),(25.2,-1.),(23.4,-8.),(19.8,-13.6),(14.4,-18.4),(8.6,-22.8),(3.,-27.8),(-3.,-34.),(-10.,-41.8),(-19.,-50.8),
             (-30.,-60.5),(-48.,-74.)])
tong = Oever([(-60.,-38.),(-40.,-34.5),(-28.,-31.),(-20.,-26.5),(-14.6,-22.),(-11.8,-18.8),(-12.6,-16.6),(-17.,-14.2),(-24.,-12.2),(-34.,-10.6),(-60.,-9.)])
oprit = Oever([(5.12,-25.2),(4.95,-27.4),(4.95,-29.8),(5.9,-33.),(9.,-36.),(14.,-37.8),(21.,-38.8),(31.,-39.4),(48.,-39.4)])      # the road from the bridge past the houses, which stand on its left
omtrek, eiland = [*ring.punten,*wal.punten], tong.punten
GX, GD, GR, HOF = -.6, 1.6, 3.45, .5      # the middle and the radius of the engine house, and the height of the terrace around it
VT = .03                                  # the parcels slant this much to the right on their way to the horizon
ZON = 7.4                                 # the evening sun stands this far to the right in the frame, the dawn sun to the left


def om(a, r):
    """A point around the engine house. Angle 0 looks to the viewer, positive ones to the right."""
    return GX+r*sin(a), GD-r*cos(a)


DIJK = (-1.4,0.,.9,1.4,3.8,7.7,8.7,400.), (-1.1,-.62,-.04,0.,0.,.05-DIEP,-DIEP,-DIEP)
KANT = (-1.4,0.,.9,1.5,6.4,8.8,9.3,10.1,10.9,11.6,400.), (-1.1,-.62,-.06,0.,0.,-.9,-1.02,-1.4,-1.02,-.9,-.9)
TONG = (-1.4,0.,.8,2.4,400.), (-1.1,-.62,-.3,-.16,-.12)


def hoogte(x, d):
    """How high the land lies above or below the crest of the dike. Takes arrays too."""
    x, d = (np.asarray(v,float) for v in np.broadcast_arrays(x,d))
    o, n, t, w = ring.ver(x,d), wal.ver(x,d), tong.ver(x,d), oprit.ver(x,d)
    buiten = np.minimum(np.hypot(np.maximum(np.abs(x+5.1)-4.5,0.),np.maximum(np.abs(d-4.75)-8.25,0.)),np.maximum(np.hypot(x-GX,d-GD)-7.5,0.))
    dijk = np.maximum(np.interp(o,*DIJK),HOF-buiten/1.6)                                          # the terrace of the engine house and the boiler hall
    wei = np.maximum(np.interp(n,*KANT),np.minimum(np.interp(n,KANT[0],KANT[1][:4]+(0.,)*7),-np.maximum(0.,-w-1.2)/1.7))
    return np.where(n > 0.,np.where(w > 0.,np.interp(n,KANT[0],KANT[1][:4]+(0.,)*7),wei),np.where(o > -.02,dijk,np.where(t > 0.,np.interp(t,*TONG),-1.1)))


def op(x, d, z=0.):
    """The ground at one point."""
    return grond(d)+float(hoogte(x,d))+z


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


VAART = []                                # moving boats: bow, course, length, half width and strength of the wake


def golf(x, d):
    """Ripples, low where the engine house is mirrored and livelier on both sides."""
    h = np.sin(.9*x+.5*d)+.5*np.sin(.3*x-1.1*d)
    kalm = .009*np.cos(1.9*x-.7*d+h)+.005*np.sin(4.1*x+1.3*d+.6*h)+.003*np.sin(2.3*x-6.2*d)
    vlaag = .012*np.sin(.8*x+3.1*d+.7*h)+.008*np.cos(.95*x-4.7*d+.5*h)
    t = np.clip((np.abs(x-GX)-5.5)/5.,0.,1.)
    return kalm+vlaag*t


def schuim(x, d):
    """Foam along the bow waves and behind the stern of the boats under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        boeg = np.exp(-((t-b-.2*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1*L))*(e > 0)
        hek = .8*np.exp(-(t/(.6*b+.05*na))**2)*np.exp(-na/(.9*L))*(e > .9*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    return f


def water_leggen():
    stap = .25
    xs, ds = np.arange(-38.,46.,stap), np.arange(-72.,62.,stap)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    bereik = np.interp(ds,TAB,[lens.reach(float(d))+4. for d in TAB])
    N = nat(X,D,omtrek) & ~nat(X,D,eiland) & (np.abs(X) < bereik)
    cel = N[:-1,:-1]|N[1:,:-1]|N[1:,1:]|N[:-1,1:]
    i, j = np.nonzero(cel)
    n = len(ds)
    hoeken = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(hoeken,return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    F = schuim(x,d)
    points = [xyz(float(a),float(b),grond(float(b))+peil+float(h)) for a,b,h in zip(x,d,golf(x,d)+.02*F)]
    ob = mesh('Ringvaart',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+target-peil)*sin(tilt))
    licht = lambda plek: np.exp(-((u-plek)/(1.1+.035*np.maximum(0.,-d)))**2)*np.clip((d+60.)/40.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(ZON)),('Ochtend',licht(-ZON))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24414a'), color('5b8390')
stil = material('Fjord').copy()           # the ditches and the channel around the engine house lie still
stil.name = 'Stil water'
sloot = bd._fade(stil.copy(),MIST,.1)
sloot.name = 'Sloot'


def knoop(soort, *invoer, **eigen):
    """A shader node with its inputs: numbers, colours or outputs of other nodes."""
    k = nt.nodes.new('ShaderNode'+soort)
    for naam,waarde in eigen.items():
        setattr(k,naam,waarde)
    for i,waarde in enumerate(invoer):
        if hasattr(waarde,'node'):
            nt.links.new(waarde,k.inputs[i])
        elif waarde is not None:
            k.inputs[i].default_value = waarde
    return k


def korrel(maat, laag, hoog):
    """Noise that breaks foam and light into flecks."""
    waar = knoop('VectorMath',knoop('NewGeometry').outputs['Position'],maat,operation='MULTIPLY')
    ruis = knoop('TexNoise',waar.outputs[0])
    ruis.inputs['Scale'].default_value, ruis.inputs['Detail'].default_value = 1., 2.6
    return knoop('MapRange',ruis.outputs[0],laag,hoog).outputs[0]


zonpad = []                               # the low sun leaves a path on the water, on the other side at dawn
for label,deel in (('Avond',dict(evening=1.1,dusk=.12)),('Ochtend',dict(dawn=.7))):
    k = knoop('Math',knoop('Attribute',attribute_name=label).outputs['Fac'],0.,operation='MULTIPLY')
    for f,m in moments:
        key(k.inputs[1],'default_value',deel.get(m,0.),f)
    zonpad.append(k.outputs[0])
nt.links.new(knoop('Math',knoop('Math',*zonpad,operation='ADD').outputs[0],korrel((1.5,4.2,1.),.52,.7),operation='MULTIPLY').outputs[0],shader.inputs['Emission Strength'])
shader.inputs['Emission Color'].default_value = color('ffc98a')
wit = knoop('BsdfDiffuse',color('eef6f5'))
menging = knoop('MixShader',knoop('Math',knoop('Attribute',attribute_name='Schuim').outputs['Fac'],korrel((4.6,4.6,1.),.24,.64),operation='MULTIPLY').outputs[0],shader.outputs[0],wit.outputs[0])
nt.links.new(menging.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


def vlakte(p, binnen, buiten, delen, m, z=0.):
    """Ground between two lines with as many points. m may be a function of (x, d)."""
    for a,A,b,B in zip(binnen,buiten,binnen[1:],buiten[1:]):
        for s,t in zip(delen,delen[1:]):
            q = [(p0+(p1-p0)*k,q0+(q1-q0)*k) for (p0,q0),(p1,q1),k in ((a,A,s),(b,B,s),(b,B,t),(a,A,t))]
            if sum(e[0]*f[1]-f[0]*e[1] for e,f in zip(q,q[1:]+q[:1])) < 0:
                q = q[::-1]
            h = hoogte(*zip(*q))
            p.face([(u,v,grond(v)+float(w)+z) for (u,v),w in zip(q,h)],m)


def strook(p, oever, s0, s1, o0, o1, m, z=.016, stap=.9):
    """A strip along the water between two distances from the edge."""
    ss = stappen(s0,s1,stap)
    vlakte(p,[oever.at(s,o0)[:2] for s in ss],[oever.at(s,o1)[:2] for s in ss],(0.,1.),m,z)


def lap(p, x, d, turn, w, l, m, z=.016):
    """A rectangular patch of ground, cut up so that it follows the slope."""
    q, vs = Vak(None,x,d,0.,turn), stappen(-l/2,l/2,1.4)
    vlakte(p,[q.point(-w/2,v)[:2] for v in vs],[q.point(w/2,v)[:2] for v in vs],(0.,.5,1.) if w > 2. else (0.,1.),m,z)


erf, zerk, wand = city_parts(), city_parts(), city_parts()
GRAS = '86a452'


def bodem():
    """The land from the near bank to the middle of the polder, cut along the shores. The painted plain goes on from there."""
    from mathutils.geometry import delaunay_2d_cdt
    punten, randen = [], []
    for oever in (ring,wal,tong):
        k = len(punten)
        punten.extend(oever.punten)
        randen.extend((k+i,k+i+1) for i in range(len(oever.punten)-1))
    vast = len(punten)
    for oever,afstanden in ((ring,(.45,.9,1.4,2.6,3.8,5.6,7.7,8.7)),(wal,(.45,.9,1.5,3.6,6.4,7.6,8.8,9.3,10.1,10.9,11.6)),(tong,(.4,.8,2.4))):
        for o in afstanden:
            punten.extend(oever.at(s,o)[:2] for s in stappen(0.,oever.lengte,.95))
    for u in (0.,1.85,3.72):              # the edge and the foot of the terrace
        punten.extend((x,d) for x in stappen(-9.6-u,-.6,.9) for d in (-3.5-u,13.+u))
        punten.extend((x,d) for d in stappen(-3.5-u,13.+u,.9) for x in (-9.6-u,-.6))
        punten.extend(om(a*pi/27,7.5+u) for a in range(54))
    for j,d in enumerate(np.arange(-70.,62.,1.55)):
        punten.extend((x+.78*(j%2),d) for x in np.arange(-46.,46.,1.55))
    punten.extend((x,62.) for x in np.arange(-46.,46.,1.55))
    P = np.array(punten)
    ver = np.min([np.abs(oever.ver(P[:,0],P[:,1])) for oever in (ring,wal,tong)],0)
    houd = (ver > .24) & (P[:,1] <= 62.01)
    houd[:vast] = True
    nieuw = np.cumsum(houd)-1
    vs, _, fs, *_ = delaunay_2d_cdt([Vector(p) for p in P[houd]],[(int(nieuw[a]),int(nieuw[b])) for a,b in randen],[],0,1e-4)
    V, F = np.array([v[:] for v in vs]), np.array(fs)
    x, d = V[F].mean(1).T
    water = nat(x,d,omtrek) & ~nat(x,d,eiland)
    bereik = np.interp(d,TAB,[lens.reach(float(e))+4.5 for e in TAB])
    F = F[~water & (np.abs(x) < bereik) & (d < 62.) & (d > -70.)]
    used, back = np.unique(F,return_inverse=True)
    Q = V[used]
    h = np.interp(Q[:,1],TAB,TOP)+hoogte(Q[:,0]*(1.-1e-6),Q[:,1])
    mesh('Road bed',[xyz(float(a),float(b),float(c)) for (a,b),c in zip(Q,h)],back.reshape(-1,3).tolist(),veld(GRAS,shade=.66,grain=.9),True)


group('10  •  Onderdelen')
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


def zijden(q, w, l, grens=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.point(0.,0.)[0]/distance
    for k in range(4):
        a = q.hoek+k*pi/2
        if cos(a)-X*sin(a) > grens:
            yield Vak(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .03
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or lot.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,lijst)
        vlak(f,u+.04*w-.012,u+.04*w+.012,z,z+h,y-.028,lijst)
        vlak(f,u-w/2,u+w/2,z+.58*h,z+.58*h+.026,y-.03,lijst)


def spits(w, h, n=5):
    """Outline of a pointed opening, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def spitsraam(f, w, h, uit=.07, rand=.1, m='Pleister licht', glas='Kerkraam', gat=0.):
    """A pointed window in a raised border of render, its bars of cast iron painted white. The part up to gat stays open for a beam."""
    binnen, buiten = spits(w,h), spits(w+2*rand,h+1.5*rand)
    for i in range(1,len(binnen)):
        (a,b), (A,B), (c,e), (C_,E) = binnen[i], buiten[i], binnen[(i+1)%len(binnen)], buiten[(i+1)%len(binnen)]
        f.face([(A,-uit,B),(C_,-uit,E),(c,-uit,e),(a,-uit,b)],m)
        f.face([(A,-uit,B),(A,.05,B),(C_,.05,E),(C_,-uit,E)],m)
        f.face([(a,-uit,b),(c,-uit,e),(c,.03,e),(a,.03,b)],m)
    f.block(0,-.03,-.05,w+2*rand+.08,.22,.1,m)
    f.face([(u,-.012,z) for u,z in binnen],glas)
    y, top = -.026, h-.866*w
    if gat:
        vlak(f,-w/2,w/2,0.,gat,-.018,'Donker')
        f.block(0,-.04,gat+.03,w,.05,.07,'Wit')
    for u in (-.16*w,.19*w):
        vlak(f,u-.016,u+.016,gat,top+.72*w,y,'Wit')
    for t in (.3,.62,.92):
        z = gat+t*(top-gat)
        vlak(f,-w/2,w/2,z-.014,z+.014,y-.006,'Wit')


def zadel(q, u, v, w, l, h, rise, dak, muur=None, over=.05, turn=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Vak(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],dak)
        if muur:
            r.face([(t*a,t*(b-.02),0),(-t*a,t*(b-.02),0),(0,t*(b-.02),rise)],muur)


def schilddak(q, w, l, h, rise, dak, over=.07):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-.85*b), max(.03,b-.85*a)
    voet = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],
             [(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)


def schouw(q, u, v, z0, z1, w=.24, m='Baksteen donker'):
    """A chimney with a pot."""
    q.block(u,v,(z0+z1)/2,w,w,z1-z0,m)
    q.block(u,v,z1+.02,w+.07,w+.07,.05,'Pleister')
    q.vertical(u,v,z1+.04,z1+.16,.06,'Pannen donker',.05,n=6)


def staaf(q, a, b, dik, hoog, m):
    """A straight bar with a rectangular section, dik across u. It lies in a plane of constant u."""
    (u,v,z), (_,V,Z) = a, b
    n = hypot(V-v,Z-z)
    s, t = -(Z-z)/n*hoog/2, (V-v)/n*hoog/2
    k = dik/2
    ring_ = lambda v,z: [(u-k,v-s,z-t),(u+k,v-s,z-t),(u+k,v+s,z+t),(u-k,v+s,z+t)]
    vs = ring_(v,z)+ring_(V,Z)
    q.add(vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)


def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Pannen donker',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


def mens(q, u, v, z, kleur, h=.55, hoofd=None, zit=False):
    """One person, standing or seated."""
    for s in (-1,1):
        if zit:
            q.tube((u,v+s*.07*h,z+.02*h),(u+.3*h,v+s*.07*h,z+.02*h),.05*h,'293445',n=4)
        else:
            q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    z -= .4*h*zit
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,hoofd or lot.choice(haar),.06*h,n=6)


lichten, vlaggen = [], []


def lantaarn(p, x, d, h=1.3, watt=0., z=None, kap='Gietijzer'):
    """A lamp post with a lantern on top."""
    z = op(x,d) if z is None else z
    p.vertical(x,d,z-.05,z+.14,.045,kap,.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,kap,n=5)
    lathe(p,x,d,[(z+h,.034),(z+h+.13,.064)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.13,.08),(z+h+.2,.012)],kap,4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


group('11  •  Gemaal De Cruquius')
STAP = pi/6                               # twelve bays
BALKEN = [radians(8.)+STAP*(i-3.5) for i in range(8)]      # eight beams on the side of the canal, the rest of the drum adjoins the boiler hall
G0, G1 = BALKEN[0]-radians(23.), BALKEN[-1]+radians(23.)   # the raised channel runs under them
GOOT = 4.45, 6.02, 6.3                    # the near and the far edge of its water, and the outside of its wall


def rond(mat, r):
    """Let the courses of brick run round the drum."""
    g = bd._Graph(mat)
    plek = g.node('SeparateXYZ',g.nt.nodes['Texture Coordinate'].outputs['Object']).outputs
    boog = g.math('MULTIPLY',g.math('ARCTAN2',g.math('SUBTRACT',plek[0],GX),g.math('SUBTRACT',plek[1],GD)),r)
    g.set(g.nt.nodes['Brick Texture'].inputs['Vector'],g.node('CombineXYZ',boog,plek[2]).outputs[0])


for name,tone,shade,r in (('Trommel','b57a59','83503b',3.45), ('Lisenen','a0634a','74432f',3.6), ('Gootmuur','8f6a5b','694c41',6.3)):
    rond(city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014))),r)


def schil(p, r, z0, z1, m, a0=0., a1=2*pi, n=96, top=None, binnen=False):
    """A curved wall around the engine house. top is another radius at its upper edge."""
    top = r if top is None else top
    hs = [a0+(a1-a0)*i/n for i in range(n+1)]
    for a,b in zip(hs,hs[1:]):
        q = [(*om(a,r),z0),(*om(b,r),z0),(*om(b,top),z1),(*om(a,top),z1)]
        p.face(q[::-1] if binnen else q,m)


def krans(p, r0, r1, z, m, a0=0., a1=2*pi, n=96, buiten=None):
    """A ring from r0 to r1. buiten is another height for its outer edge."""
    hs = [a0+(a1-a0)*i/n for i in range(n+1)]
    for a,b in zip(hs,hs[1:]):
        w = z if buiten is None else buiten
        p.face([(*om(a,r1),w),(*om(b,r1),w),(*om(b,r0),z),(*om(a,r0),z)],m)


def boogblok(p, a0, a1, r0, r1, z0, z1, m, n=1, schuin=0.):
    """A block that bends with the drum. Its top falls outwards by schuin."""
    schil(p,r1,z0,z1-schuin,m,a0,a1,n)
    schil(p,r0,z0,z1,m,a0,a1,n,binnen=True)
    krans(p,r0,r1,z1,m,a0,a1,n,buiten=z1-schuin)
    for a,k in ((a0,1),(a1,-1)):
        p.face([(*om(a,r0),z0),(*om(a,r1),z0),(*om(a,r1),z1-schuin),(*om(a,r0),z1)][::k],m)


p = city_parts()                          # the drum from the plinth to the battlements
schil(p,GR+.17,HOF-.1,.98,'Hardsteen')
krans(p,GR-.02,GR+.17,1.05,'Hardsteen',buiten=.98)
schil(p,GR,.9,4.36,'Trommel')
schil(p,GR+.12,4.36,4.52,'Pleister')
krans(p,GR-.05,GR+.12,4.6,'Pleister',buiten=4.52)
schil(p,GR+.12,4.3,4.36,'Pleister',top=GR+.12)
schil(p,GR-.03,4.5,6.98,'Trommel')
for i in range(72):                       # a row of corbels under the parapet
    a = BALKEN[0]+STAP/2+2*pi*(i+.5)/72
    boogblok(p,a-.021,a+.021,GR-.06,GR+.17,6.78,7.02,'Pleister')
schil(p,GR+.2,6.99,7.12,'Pleister licht')
krans(p,GR-.1,GR+.2,6.99,'Pleister',n=72)
schil(p,GR+.14,7.12,7.66,'Pleister licht')
krans(p,GR+.13,GR+.2,7.13,'Pleister licht',buiten=7.12)
schil(p,GR-.04,7.1,7.66,'Pleister',binnen=True)
krans(p,GR-.04,GR+.14,7.66,'Pleister licht')
for i in range(36):                       # merlons, three to a bay
    a = BALKEN[0]+STAP/2+2*pi*(i+.5)/36
    boogblok(p,a-.052,a+.052,GR-.03,GR+.13,7.65,8.05,'Pleister licht',schuin=.05)
    boogblok(p,a-.058,a+.058,GR-.05,GR+.16,8.05,8.1,'Pleister',schuin=.03)
krans(p,GR-.9,GR-.03,7.3,'Lood')
lathe(p,GX,GD,[(7.28,GR-.5),(8.42,.72)],'Lood',24)
lathe(p,GX,GD,[(8.36,.7),(8.62,.7),(8.62,.58)],'Pleister licht',12)
lathe(p,GX,GD,[(8.6,.52),(9.02,.52)],'Lichtraam',12)
for i in range(12):
    a = STAP*(i+.5)
    p.vertical(GX+.55*cos(a),GD+.55*sin(a),8.6,9.04,.035,'Wit',n=4)
lathe(p,GX,GD,[(9.02,.7),(9.1,.7),(9.34,.16),(9.4,.05)],'Lood',12)
p.vertical(GX,GD,9.3,10.75,.03,'Wit',.018,n=6)
p.vertical(GX,GD,10.75,10.82,.045,'Goud',n=6)
for i in range(12):
    a = BALKEN[0]+STAP*(i+.5)             # a pilaster and a turret between every two bays
    boogblok(p,a-.047,a+.047,GR-.05,GR+.15,.94,4.32,'Lisenen',schuin=.0)
    boogblok(p,a-.042,a+.042,GR-.08,GR+.09,4.55,6.7,'Lisenen')
    x, d = om(a,GR+.12)
    lathe(p,x,d,[(6.4,.05),(6.62,.2),(6.98,.27),(7.04,.31),(7.12,.31),(7.16,.25),(8.42,.24),(8.47,.31),(8.6,.31),(8.63,.22),(9.12,.035),(9.16,.06),(9.22,.01)],'Pleister licht',8,a+pi/8)
    for t in (-.5,0.,.5):
        f = Vak(p,*om(a,GR+.12),7.6,a+t*pi/2)
        f.face([(u,-.236,z) for u,z in spits(.12,.5,3)],'Donker')
    f = Vak(p,*om(a+STAP/2,GR),0.,a+STAP/2)
    spitsraam(Vak(f,0,0,1.62),.86,2.25)
    balk = i < 7 or i == 11
    spitsraam(Vak(f,0,.03,4.72),.8,2.0,gat=.72 if balk else 0.)
p.draw('De Cruquius • machinegebouw',0,0,0)
vlaggen.append((GX,GD,10.72,1.05,('b3282d','f4f1ea','24458c')))


def balans(p, a):
    """One of the pump beams: two cast-iron lattice plates, deep at the wall and shallow at the end, and the rods of its pump."""
    r0, r1, as_ = GR-.1, 5.62, 5.08
    q = Vak(p,*om(a,0.),as_,a)            # -v points away from the drum
    half = lambda r: .37-.2*((r-r0)/(r1-r0))**1.3
    vak = [r0+(r1-r0)*(i/5)**.94 for i in range(6)]
    for u in (-.15,.15):
        for i,(a_,b_) in enumerate(zip(vak,vak[1:])):
            for t in (-1,1):
                staaf(q,(u,-a_,t*half(a_)),(u,-b_,t*half(b_)),.13,.085,'Balans')
            staaf(q,(u,-a_,-half(a_)),(u,-b_,half(b_)),.05,.05,'Balans')
            staaf(q,(u+.004,-a_,half(a_)),(u+.004,-b_,-half(b_)),.05,.05,'Balans')
            staaf(q,(u-.004,-b_,-half(b_)),(u-.004,-b_,half(b_)),.07,.06,'Balans')
    for b_ in vak[1:-1]:
        q.block(0,-b_,half(b_)+.01,.3,.07,.05,'Balans')
        q.block(0,-b_,-half(b_)-.01,.3,.07,.05,'Balans')
    q.block(0,-r1-.05,0,.46,.16,.42,'Balans')                                 # the head with its pin
    q.tube((-.3,-r1+.12,0),(.3,-r1+.12,0),.075,'Pomp',n=8)
    q.block(0,-GR-.1,-.5,.62,.34,.16,'Pleister')                              # the bracket in the wall
    rp = r1-.12
    for u in (-.25,.25):                                                      # rods down to the crosshead
        q.tube((u,-rp,.05),(u,-rp,2.32-as_),.028,'Pomp',n=5)
    q.block(0,-rp,2.32-as_,.64,.12,.09,'Balans')
    q.tube((0,-rp,2.32-as_),(0,-rp,1.8-as_),.05,'Zink',n=6)
    x, d = om(a,rp)
    lathe(p,x,d,[(.62,.4),(.98,.4),(1.0,.46),(1.07,.46),(1.09,.38),(1.86,.38),(1.88,.45),(1.96,.45),(1.96,.33)],'Pomp',14)
    lathe(p,x,d,[(1.93,.32),(1.965,.32)],'Donker',12)


p = city_parts()
for a in BALKEN:
    balans(p,a)
p.draw('De Cruquius • balansen',0,0,0)

p = city_parts()                          # the raised channel: a walk along the drum, the water and an outer wall with sluices
n = 84
krans(p,GR+.1,GOOT[0],1.2,'Kade',G0,G1,n)
schil(p,GOOT[0],.55,1.2,'Gootmuur',G0,G1,n)
krans(p,GOOT[0]-.12,GOOT[0]+.05,1.24,'Arduin',G0,G1,n)
schil(p,GOOT[0]+.05,1.16,1.24,'Arduin',G0,G1,n)
schil(p,GOOT[1],.55,1.24,'Gootmuur',G0,G1,n,binnen=True)
schil(p,GOOT[2],-1.15,1.24,'Gootmuur',G0,G1,n)
schil(p,GOOT[2]+.07,1.24,1.36,'Pleister licht',G0,G1,n)
schil(p,GOOT[1]-.05,1.24,1.36,'Pleister licht',G0,G1,n,binnen=True)
krans(p,GOOT[1]-.05,GOOT[2]+.07,1.36,'Pleister licht',G0,G1,n)
krans(p,GOOT[2]-.01,GOOT[2]+.07,1.24,'Pleister',G0,G1,n)
schil(p,GOOT[2]+.1,-1.15,-.3,'Hardsteen',G0,G1,n)
krans(p,GOOT[2]-.01,GOOT[2]+.1,-.24,'Hardsteen',G0,G1,n,buiten=-.3)
for a,k in ((G0,-1),(G1,1)):
    boogblok(p,a-.03+.03*k,a+.03+.03*k,GR+.05,GOOT[2]+.14,-.2,1.44,'Pleister')
for i,a in enumerate(BALKEN):             # piers under the beams, sluices with their hoists between them
    boogblok(p,a-.034,a+.034,GOOT[2]-.02,GOOT[2]+.2,-1.15,1.1,'Lisenen',schuin=.12)
    if 0 < i < 7:
        f = Vak(p,*om(a+STAP/2,GOOT[2]),0.,a+STAP/2)
        w, z0, z1 = .56, -.7, .42
        bog = [(w*cos(t),z1+.3*sin(t)) for t in (pi*j/8 for j in range(9))]
        uit = [((w+.12)*cos(t),z1+.42*sin(t)) for t in (pi*j/8 for j in range(9))]
        f.face([(-w,-.02,z0),(w,-.02,z0),*[(u,-.02,z) for u,z in bog]],'Donker')
        vlak(f,-w+.05,w-.05,-.2,.36,-.035,'Scheepsgroen')
        for (x0,y0),(x1,y1),(X0,Y0),(X1,Y1) in zip(bog,bog[1:],uit,uit[1:]):
            f.face([(X0,-.09,Y0),(X1,-.09,Y1),(x1,-.09,y1),(x0,-.09,y0)],'Pleister')
            f.face([(X0,-.09,Y0),(X0,.03,Y0),(X1,.03,Y1),(X1,-.09,Y1)],'Pleister')
        for s in (-1,1):
            f.block(s*(w+.06),-.03,(z0+z1)/2,.12,.13,z1-z0,'Pleister')
            f.block(s*.34,.14,1.6,.06,.06,.5,'Brugwit')
        f.block(0,.14,1.86,.84,.1,.07,'Brugwit')
        f.tube((0,.14,1.86),(0,.14,1.3),.02,'Gietijzer',n=5)
        f.tube((0,.09,1.98),(0,.19,1.98),.085,'Gietijzer',n=8)
p.draw('De Cruquius • stortgoot',0,0,0)
hs = [G0+(G1-G0)*i/n for i in range(n+1)]
mesh('Stil water • stortgoot',[xyz(*om(a,r),.96) for a in hs for r in (GOOT[0]-.02,(GOOT[0]+GOOT[1])/2,GOOT[1]+.02)],
     [(3*i+j+1,3*i+j+4,3*i+j+3,3*i+j) for i in range(n) for j in (0,1)],stil)


# --- The boiler hall ---

def kantelen(f, span, uit, z, m='Pleister licht', w=.24, h=.26):
    """Battlements along a straight wall: a moulding, a parapet and merlons."""
    f.block(0,-uit-.03,z,span+.1,.14,.12,'Pleister')
    f.block(0,-uit+.01,z+.18,span+.02,.14,.28,m)
    n = max(3,round(span/.5))
    for i in range(n):
        f.block(((i+.5)/n-.5)*(span-.1),-uit+.01,z+.31+h/2,w,.14,h,m)


def spietoren(q, u, v, z0, z1, r=.24):
    """A slender turret on a corner."""
    lathe(q,u,v,[(0.,r+.06),(.5,r+.06),(.56,r),(z0,r),(z0+.05,r+.07),(z0+.16,r+.07),(z0+.2,r-.02),(z1-.62,r-.03),(z1-.56,r+.05),(z1-.44,r+.05),(z1-.4,r-.04),(z1,.02)],'Pleister licht',8,pi/8)


p = city_parts()
LX, LD = om(radians(-142.),5.2)           # the link that carries the chimney
q = Vak(p,LX,LD,HOF,radians(-142.)+pi)
q.block(0,0,1.8,2.5,4.4,3.8,'Ketelsteen')
q.block(0,0,.1,2.62,4.4,.4,'Hardsteen')
for f,span,uit,k in zijden(q,2.5,4.4,-1.1):
    if k%2:
        kantelen(f,span,uit,3.72)
        for u in (-1.3,0.,1.3):
            spitsraam(Vak(f,u,-uit,1.),.56,1.75)
SX, SD = om(radians(-143.),6.75)
s = Vak(p,SX,SD,HOF,radians(-143.)+pi)
s.block(0,0,2.4,1.02,1.02,5.0,'Ketelsteen')
for z,w in ((4.5,1.16),(4.62,1.24)):
    s.block(0,0,z,w,w,.12,'Pleister')
lathe(s,0,0,[(4.66,.56),(5.1,.43),(8.6,.35)],'Ketelsteen',8,pi/8)
for z in (5.2,6.9):
    lathe(s,0,0,[(z,.49-.02*(z-5.2)),(z+.1,.49-.02*(z-5.2))],'Pleister',8,pi/8)
lathe(s,0,0,[(8.5,.36),(8.72,.5),(8.98,.5),(8.98,.36)],'Pleister licht',8,pi/8)
for i in range(8):
    a = i*pi/4+pi/8
    s.block(.43*cos(a),.43*sin(a),9.08,.14,.14,.2,'Pleister licht')
lathe(s,0,0,[(8.9,.35),(9.0,.35)],'Donker',8,pi/8)

HW, HL, HH = 5.2, 3.7, 3.0
hal = Vak(p,-7.0,9.9,HOF,.15)
hal.block(0,0,HH/2-.1,HW,HL,HH+.2,'Ketelsteen')
hal.block(0,0,.12,HW+.16,HL+.16,.44,'Hardsteen')
zadel(Vak(hal,0,0,0,pi/2),0,0,HL-.3,HW-.3,HH+.12,1.0,'Leien','Ketelsteen',0.)
for f,span,uit,k in zijden(hal,HW,HL,-1.1):
    kantelen(f,span,uit,HH-.04)
    n = 3 if k%2 else 5
    for i in range(n):
        u = ((i+.5)/n-.5)*(span-.3)
        if k == 0 and i == 0:             # the entrance
            g = Vak(f,u,-uit,.02)
            spitsraam(g,.74,1.7,glas='Donker')
            for s_ in (-1,1):
                vlak(g,s_*.17-.15,s_*.17+.15,.03,1.02,-.05,'Scheepsgroen')
            f.block(u,-uit-.3,-.02,1.1,.6,.1,'Arduin')
        else:
            spitsraam(Vak(f,u,-uit,.72),.6,1.72)
        if i:
            f.block(((i)/n-.5)*(span-.3),-uit-.04,1.55,.16,.12,2.6,'Lisenen')
for a in (-1,1):
    for b in (-1,1):
        spietoren(hal,a*HW/2,b*HL/2,HH,4.45)
for u in (-1.5,0.,1.5):                   # vents on the ridge
    hal.block(u,0,HH+1.18,.42,.3,.3,'Pleister')
    hal.block(u,0,HH+1.36,.54,.42,.07,'Lood')
p.draw('De Cruquius • ketelhuis',0,0,0)


group('12  •  Dijk en terras')
K0, K1 = ring.bij(x=-12.3), ring.bij(x=9.9)
ss = stappen(K0,K1,.4)                    # the quay of the terrace, its ends sink into the bank
for a,b in zip(ss,ss[1:]):
    (x,d,_), (X,D,_), (p_,q_,_), (P,Q,_) = ring.at(a), ring.at(b), ring.at(a,-.06), ring.at(b,-.06)
    h, H = max(peil-.1,float(hoogte(x,d+.02))), max(peil-.1,float(hoogte(X,D+.02)))
    if hypot((x+X)/2-GX,(d+D)/2-GD) > GOOT[2]-.05:
        wand.face([(x,d,grond(d)-1.15),(X,D,grond(D)-1.15),(X,D,grond(D)+H),(x,d,grond(d)+h)],'Kaaimuur')
        if min(h,H) > -.2:
            zerk.face([(p_,q_,grond(q_)+h-.1),(P,Q,grond(Q)+H-.1),(P,Q,grond(Q)+H+.05),(p_,q_,grond(q_)+h+.05)],'Arduin')
            (i,j,_), (I,J,_) = ring.at(a,.32), ring.at(b,.32)
            zerk.face([(p_,q_,grond(q_)+h+.05),(P,Q,grond(Q)+H+.05),(I,J,grond(J)+H+.05),(i,j,grond(j)+h+.05)],'Arduin')
n = 40
for g0,g1 in ((G0,radians(-52.)),(radians(52.),G1)):                     # gravel around the channel
    hs = [g0+(g1-g0)*i/n for i in range(n+1)]
    for r0,r1 in ((GOOT[2],6.9),(6.9,7.46)):
        for a,b in zip(hs,hs[1:]):
            q4 = [om(a,r1),om(b,r1),om(b,r0),om(a,r0)]
            if min(ring.ver(*zip(*q4))) > .3:
                erf.face([(x,d,HOF+.02) for x,d in q4],'Grind')
lap(erf,-7.35,2.95,0.,3.7,10.1,'Grind',.03)
strook(erf,ring,ring.bij(x=-34.),ring.bij(x=-8.6),1.7,2.8,'Fietspad',.045,.45)
strook(erf,ring,ring.bij(x=7.2),ring.bij(d=54.,vanaf=ring.bij(x=16.)),1.62,3.3,'Asfalt',.035,.45)


group('13  •  Brug')
BA, BB = (5.15,-25.9), (8.5,-2.8)
BL, BT = hypot(BB[0]-BA[0],BB[1]-BA[1]), atan2(BB[1]-BA[1],BB[0]-BA[0])
BW = 2.1


def dek(u):
    """The height of the deck, highest over the passage."""
    return .1+.42*(1-min(1.,abs(2*u/BL))**2)


p = city_parts()                          # a low white drawbridge, plain on purpose: what stands there today could not be checked
brug = Vak(p,(BA[0]+BB[0])/2,(BA[1]+BB[1])/2,0.,BT)
us = stappen(-BL/2-.9,BL/2+.9,.62)
for u,U in zip(us,us[1:]):
    z, Z = dek(u), dek(U)
    for v0,v1,m in ((-BW/2,-BW/2+.1,'Brugwit'),(-BW/2+.1,-.62,'Fietspad'),(-.62,.62,'Asfalt'),(.62,BW/2-.1,'Fietspad'),(BW/2-.1,BW/2,'Brugwit')):
        brug.face([(u,v0,z),(U,v0,Z),(U,v1,Z),(u,v1,z)],m)
    if abs(u+U) < BL:
        for s in (-1,1):                  # girder and railing
            brug.face([(u,s*BW/2,z-.34),(U,s*BW/2,Z-.34),(U,s*BW/2,Z),(u,s*BW/2,z)][::-s],'Brugwit')
            for h,r in ((.2,.014),(.36,.014),(.52,.026)):
                brug.tube((u,s*(BW/2-.06),z+h),(U,s*(BW/2-.06),Z+h),r,'Brugwit',n=3)
            brug.vertical(u,s*(BW/2-.06),z,z+.52,.024,'Brugwit',n=4)
        brug.face([(u,-BW/2,z-.34),(u,BW/2,z-.34),(U,BW/2,Z-.34),(U,-BW/2,Z-.34)],'Scheepsgrijs')
PB = 3.9                                  # the portal stands on the far side of the passage
for u in (-7.4,-3.6,PB,8.):               # piers with fenders
    brug.block(u,0,-.75,.62,BW+.3,1.3,'Kaaimuur')
    brug.block(u,0,-.08,.72,BW+.4,.12,'Arduin')
for u in (-3.05,PB-.55):
    for s in (-1,1):
        for i in range(4):
            brug.vertical(u,s*(BW/2+.3+.5*i),-1.2,.2-.05*i,.07,'Eik',n=6)
        brug.tube((u,s*(BW/2+.2),-.06),(u,s*(BW/2+1.9),-.12),.05,'Eik',n=5)
z = dek(PB)
for s in (-1,1):
    brug.block(PB,s*(BW/2+.12),z+1.3,.17,.17,3.,'Brugwit')
    brug.tube((PB+.75,s*(BW/2+.12),z-.1),(PB,s*(BW/2+.12),z+1.5),.045,'Brugwit',n=4)
    brug.tube((PB,s*(BW/2+.1),z+2.2),(PB,s*(BW/2-.42),z+2.76),.045,'Brugwit',n=4)
    brug.tube((-1.9,s*(BW/2+.02),z+3.16),(PB+2.1,s*(BW/2+.02),z+2.88),.075,'Brugwit',n=4)       # the balance beam
    brug.tube((-1.8,s*(BW/2+.02),z+3.14),(-1.8,s*(BW/2),dek(-1.8)),.016,'Gietijzer',n=4)
brug.block(PB,0,z+2.86,.2,BW+.62,.2,'Brugwit')
brug.block(PB+1.95,0,z+2.9,.46,BW+.12,.3,'Brugwit')
brug.tube((-1.85,-BW/2,z+3.16),(-1.85,BW/2,z+3.16),.045,'Brugwit',n=4)
p.draw('Cruquiusbrug',0,0,0)


group('14  •  Polder')
KOLOMMEN = (-37.,-31.,-25.5,-20.6,-16.2,-12.2,-8.4,-4.8,-1.4,1.9,4.7,7.5,10.3,14.,18.,23.,30.)
RIJEN = (7.,22.4,41.4,62.,84.,112.)        # the first three rows are modelled, the last two painted
ERVEN = ((-18.3,33.2,2.5,3.4),(-10.1,47.6,2.3,3.2),(9.3,49.5,2.2,3.2),(17.6,50.6,2.4,3.4),(-29.4,29.4,2.5,3.2),(-23.,51.,4.4,4.6))      # farmyards and the battery, x, d and half their size
TULP = ('d8394a','f2c23a','f4efe2','e4637c','7a3a86','ee7b36','b52a3c','f3a7b4')
akkers, verre = city_parts(), city_parts()
bloemen = []                              # beds of tulips near enough to show their flowers


def vrij(x, d):
    """Whether a point lies on the level bottom of the polder, clear of the dike and the terrace."""
    return ring.ver(x,d) > 8.7 and float(hoogte(x,d)) < .04-DIEP and not any(abs(x-X) < b and abs(d-D) < l for X,D,b,l in ERVEN)


def bed(u0, u1, d0, d1, m, h, stap=2.4, schuin=.16):
    """One raised bed along a parcel. Returns the stretches that dike, terrace and farmyards leave free."""
    if d0 > 61.:
        ds = stappen(d0,d1,stap)
        for a,b in zip(ds,ds[1:]):
            verre.face([(u+VT*d,d,polder(d)+.05) for u,d in ((u0,a),(u1,a),(u1,b),(u0,b))],m)
        return [(d0,d1)]
    vrije, goed, k = [], [], schuin*(u1-u0)
    for d in (*stappen(d0,d1,.25),None):
        if d is not None and all(vrij(u+VT*d,d) for u in (u0,u1)):
            goed.append(d)
            continue
        if goed and goed[-1]-goed[0] > 2.8:
            vrije.append((goed[0],goed[-1]))
        goed = []
    for a,b in vrije:
        rug = [(a,.013),(a+.3,h),*((d,h) for d in stappen(a,b,stap)[1:])]                    # the near end slopes up from the ground
        dwars = [[(u+VT*d,d,polder(d)+w) for u,w in ((u0,.012),(u0+k,top),(u1-k,top),(u1,.012))] for d,top in rug]
        for voor,na in zip(dwars,dwars[1:]):
            for i in range(3):
                akkers.face([voor[i],voor[i+1],na[i+1],na[i]],m)
    return vrije


def perceel(u0, u1, d0, d1, gewas, seed):
    """A parcel between its ditches. gewas names what grows there."""
    r = Random(seed)
    fijn = 1.+.7*(d0 > 61.)
    if gewas == 'tulp':
        n = max(4,round((u1-u0)/.42/fijn))
        kleuren, i = r.sample(TULP,3), 0
        while i < n:
            kleur, breed = kleuren[(i//2)%3], r.choice((1,1,2))
            for _ in range(breed):
                if i < n:
                    a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+.88)/n
                    for v0,v1 in bed(a,b,d0,d1,veld(kleur,shade=.8,grain=2.6),.13):
                        if v0 < 40.:
                            bloemen.append((a+.05,b-.05,v0+.15,v1,TULP.index(kleur)))
                    i += 1
    elif gewas == 'aardappel':
        n = max(4,round((u1-u0)/.34/fijn))
        for i in range(n):
            bed(u0+(u1-u0)*i/n,u0+(u1-u0)*(i+.94)/n,d0,d1,veld('5d8440',shade=.7,grain=3.2),.12,schuin=.24)
    elif gewas == 'tarwe':
        n = max(2,round((u1-u0)/1.7))
        for i in range(n):
            bed(u0+(u1-u0)*i/n,u0+(u1-u0)*(i+.95)/n,d0,d1,veld('dcb558',shade=.8,grain=2.2),.16,schuin=.03)
    else:
        bed(u0,u1,d0,d1,veld({'gras':'8fb256','kool':'7fa58a','klaver':'739a4a'}[gewas],shade=.78,grain=1.6),.05,schuin=.02)


GEWAS = (('gras','tarwe','tulp','aardappel','tulp','klaver','tulp','gras','tarwe','tulp','tulp','tulp','gras','aardappel','tulp','gras'),
         ('tarwe','tulp','gras','tulp','tarwe','tulp','aardappel','tulp','gras','aardappel','tulp','tulp','tarwe','gras','tarwe','tulp'),
         ('tulp','aardappel','tarwe','gras','tulp','tarwe','tulp','tarwe','tulp','tulp','tulp','aardappel','tarwe','gras','gras','tarwe'),
         ('gras','tulp','tulp','tarwe','aardappel','tulp','gras','tulp','tarwe','tulp','gras','tulp','aardappel','tarwe','tulp','gras'),
         ('tarwe','gras','aardappel','tulp','gras','tarwe','tulp','gras','tulp','aardappel','tulp','gras','tulp','gras','tarwe','tulp'))
for j,(d0,d1) in enumerate(zip(RIJEN,RIJEN[1:])):
    for i,(u0,u1) in enumerate(zip(KOLOMMEN,KOLOMMEN[1:])):
        perceel(u0+.36,u1-.36,d0+.42,d1-.42,GEWAS[j][i],100*j+i)
akkers.draw('Crop rotation',0,0,0)
verre.draw('Valley • bollenvelden',0,0,0).visible_shadow = False

p = city_parts()                          # ditches along and between the parcels
def sloten(stukken):
    """The free pieces of one ditch, without loose puddles. Each piece is (u0, u1, d0, d1)."""
    reeks = []
    for stuk in (*stukken,None):
        if stuk and all(vrij(u+VT*d,d) for u in stuk[:2] for d in stuk[2:]):
            reeks.append(stuk)
            continue
        if sum(hypot(u1-u0,d1-d0) for u0,u1,d0,d1 in reeks) > 3.4:
            for u0,u1,d0,d1 in reeks:
                p.face([(u+VT*d,d,polder(d)+.03) for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1))],sloot)
        reeks = []


for u in KOLOMMEN:
    ds = stappen(RIJEN[0],RIJEN[3],1.6)
    sloten([(u-.15,u+.15,a,b) for a,b in zip(ds,ds[1:])])
for d in RIJEN[1:3]:
    sloten([(a,b,d-.14,d+.14) for u,v in zip(KOLOMMEN,KOLOMMEN[1:]) for us in [stappen(u+.16,v-.16,1.)] for a,b in zip(us,us[1:])])
p.draw('Sloten',0,0,0)


group('15  •  Verte')
def plek(u, d):
    """The place on the plain that shows u metres from the middle of the frame."""
    return u/lens.scale(d,polder(d))+lens.x, d


def verte(name, u, d, parts, turn=0., haze=None, sink=.05, **look):
    """Paint a thing on the plain."""
    x, d = plek(u,d)
    bd.put(parts,name,x,d,polder(d)-sink,turn,haze=lucht(d) if haze is None else haze,paint=True,**look)


land = bd.plain('Polder',1852,near=112.,far=172.,level=polder(112.),top=KIM,turn=.05,shrink=.5,cell=(8.4,15.),haze=(.15,.42),paint=60.,fill=False)
land.base, land.haze = polder, MIST
kies = Random(5)
bloem = ('c8485a','d9b14a','8fae5c','d6c27a','7f9f55','e3dccb','a9b765','c96a86')
land.fill(kinds=lambda x,d: kies.choices(('field','copse','village'),(.84,.1,.06))[0],crops=bloem,lamps=0,glow=.12,paving='7d9150',
          leafy=.5,walls=('efe6d6','e6d3b0','d9b48e'),roofs=('a65a41','8c4c3a','6b5a52'),trees=('5b7444','6f8850','4d6638'))
xs = np.arange(-40.,40.,2.)               # the ground of the painted fields, and a little of it below the end of the modelled polder
p = city_parts()
for a in xs:
    for d,D in ((44.,50.),(50.,56.),(56.,62.),(62.,70.),(70.,80.),(80.,91.),(91.,102.),(102.,113.)):
        hoek = [(a,d),(a+2.,d),(a+2.,D),(a,D)]
        if min(float(ring.ver(x,e)) for x,e in hoek) > 9.5:
            p.face([(x,e,polder(e)-.03-.27*glad((62.-e)/6.)) for x,e in hoek],veld(GRAS,shade=.66,grain=.9))
p.draw('Valley • Polder ondergrond',0,0,0).visible_shadow = False

for i,(u,h,w,stijl,kroon,toon) in enumerate((                             # the Zuidas, 90 degrees
        (-9.9,1.5,.9,'ribbon','flat',None),(-9.5,2.3,.75,'glass','flat',None),(-9.1,1.8,.9,'fins','steps',None),(-8.72,2.8,.75,'stone','flat','c9b9a4'),(-8.36,2.2,.7,'glass','slope',None),
        (-8.,3.1,.75,'glass','flat','8597a8'),(-7.6,2.3,.95,'ribbon','notch',None),(-7.2,1.7,.8,'stone','flat',None),(-6.8,2.,.7,'glass','flat',None),(-6.3,1.2,1.2,'fins','flat',None))):
    verte('Zuidas %d'%(i+1),u,156.+2.*(i%3),bd.skyscraper(h,w,w*.8,style=stijl,crown=kroon,tone=toon,pitch=.17,storey=.2,lit=.3,podium=False),.3+.1*(i%3),.52,sky=.25)


def verkeerstoren(h):
    """The control tower of the airport: a slender shaft with a wide cab under a flat roof."""
    b = city_parts()
    lathe(b,0,0,[(0.,.05*h),(.72*h,.04*h),(.78*h,.1*h),(.8*h,.12*h)],'e9ebec',14)
    lathe(b,0,0,[(.8*h,.115*h),(.875*h,.135*h)],'Lichtraam',14)
    lathe(b,0,0,[(.875*h,.145*h),(.9*h,.145*h),(.915*h,.07*h),(.95*h,.05*h)],'e9ebec',14)
    b.vertical(0,0,.95*h,1.12*h,.008*h,'e9ebec',n=4)
    b.block(0,0,1.12*h,.02*h,.02*h,.02*h,bd._spark('ff4a30',9.))
    return b


def vliegtuig(L):
    """A plain white airliner, L metres long, with its nose towards +u."""
    b = city_parts()
    w = lambda *q: tuple(L*v for v in q)
    romp_ = ((-.5,.03,.012),(-.3,.0,.045),(-.16,0.,.056),(.3,0.,.056),(.42,-.004,.044),(.5,-.012,.008))
    rings(b,[[w(u,r*cos(t),.11+z+r*sin(t)) for t in (pi*i/5 for i in range(10))] for u,z,r in romp_],'f4f5f6')
    for s in (-1,1):
        for z in (.0,.008):               # wing and tailplane, their upper and their lower side
            wing = [w(.12,s*.04,.09+z),w(-.12,s*.5,.125+z),w(-.17,s*.5,.125+z),w(-.1,s*.04,.09+z)]
            stab = [w(-.38,s*.02,.14+z),w(-.47,s*.17,.15+z),w(-.5,s*.17,.15+z),w(-.47,s*.02,.14+z)]
            for vorm in (wing,stab):
                b.face(vorm if (s < 0) == (z > 0) else vorm[::-1],'e6e9ec')
        b.tube(w(.07,s*.17,.066),w(-.05,s*.17,.066),.03*L,'c9ced3',.022*L,n=7)
    for s in (-1,1):
        b.face([w(*q) for q in ((-.34,s*.006,.15),(-.46,s*.006,.31),(-.51,s*.006,.31),(-.49,s*.006,.13))][::s],'e6e9ec')
    return b


def pier(l, n):
    """A low white pier of the terminal with a band of windows."""
    b = city_parts()
    b.block(0,0,.2,l,.9,.4,'d9dde0')
    b.block(0,0,.48,l-.1,.8,.2,'Lichtraam')
    b.block(0,0,.62,l+.2,1.1,.09,'f1f3f4')
    for i in range(n):
        b.block(((i+.5)/n-.5)*l,-.85,.36,.2,.9,.16,'d9dde0')
    return b


p = city_parts()                          # the apron with parked aircraft in front of the piers
for u0,u1 in zip(stappen(2.6,11.,.7),stappen(2.6,11.,.7)[1:]):
    p.face([(*plek(u,d),polder(d)+.12) for u,d in ((u0,97.5),(u1,97.5),(u1,116.),(u0,116.))],bd._matter('a9adb3',MIST,.1,shade=.88))
p.draw('Valley • platform',0,0,0).visible_shadow = False
verte('Luchthaven • terminal',7.4,121.,pier(9.4,6),.04)
verte('Luchthaven • pier A',4.7,116.,pier(5.,4),.1)
verte('Luchthaven • pier B',9.,115.,pier(5.4,5),-.06)
verte('Luchthaven • hal',10.8,125.,bd.hall(3.4,2.4,1.5,wall='dfe3e6',roof='c6ccd1',trim='f1f3f4',glass='honey'),.2)
verte('Luchthaven • verkeerstoren',5.7,119.,verkeerstoren(4.7),.2)
for i,(u,d,a) in enumerate(((3.7,103.,2.5),(5.5,105.,.75),(7.3,102.,2.6),(9.1,105.,.6),(10.7,103.,2.4))):
    verte('Luchthaven • toestel %d'%(i+1),u,d,vliegtuig(2.5),a,sink=-.1)
x, z = lens.at(3.75,.392,118.)
bd.put(vliegtuig(1.7),'Luchthaven • nadering',x,118.,z,.2,haze=.2,paint=True)


bosrand = Random(8)


def kassen(n, w, l):
    """Glasshouses side by side, lit at night."""
    b = city_parts()
    for i in range(n):
        u, h = (i-(n-1)/2)*w, .24
        gevel = bosrand.choice(('Kas','Kas','Kas donker','Kas licht'))
        for s,m in ((-1,bosrand.choice(('Kas','Kas donker'))),(1,bosrand.choice(('Kas licht','Kas donker')))):
            b.face([(u+s*w/2,-l/2,h),(u+s*w/2,l/2,h),(u,l/2,h+.1),(u,-l/2,h+.1)][::s],m)
        b.face([(u-w/2,-l/2,0),(u+w/2,-l/2,0),(u+w/2,-l/2,h),(u,-l/2,h+.1),(u-w/2,-l/2,h)],gevel)
    b.face([(-n*w/2,l/2,0),(-n*w/2,-l/2,0),(-n*w/2,-l/2,.24),(-n*w/2,l/2,.24)],'Kas')
    return b


for name,tone,glas,k in (('Kas','ffa844','7f9fae',.62),('Kas licht','ffbe62','a9c3cd',.4),('Kas donker','d98a3c','6f8f9e',.16)):
    gloed(name,tone,glas,day=0.,evening=.1*k,dusk=.8*k,night=k,dawn=.2*k)
for i,(u,d,n,l) in enumerate(((12.9,98.,22,9.),(-14.2,100.,20,8.))):
    verte('Kassen %d'%(i+1),u,d,kassen(n,.34,l),.06)
for i,(u,d,h,a) in enumerate(((10.9,128.,5.4,.3),(12.7,134.,5.6,1.),(14.5,140.,5.6,.6),(21.4,146.,5.8,1.4),(-12.6,140.,5.,.8),(-14.8,146.,5.2,.2),(-17.2,152.,5.2,1.2))):
    verte('Windturbine %d'%(i+1),u,d,bd.turbine(h,angle=a),.1,sky=.2)


def tuibrug(l, h):
    """A road bridge that hangs from one slanting white mast."""
    b = city_parts()
    b.block(0,0,.5,l,.5,.1,'f4f5f6')
    voet, top = (-.18*l,0,.5), (-.42*l,0,h)
    b.tube(voet,top,.13,'f8f9fa',.05,n=7)
    for i in range(11):
        t = .22+.075*i
        b.tube(tuple(p+(q-p)*t for p,q in zip(voet,top)),(-.1*l+.056*i*l,0,.55),.016,'f1f3f4',n=3)
    for s in (-1,1):
        b.block(s*.44*l,0,.24,.3,.6,.5,'d9dde0')
    return b


verte('Brug over de Hoofdvaart',18.4,88.,tuibrug(7.4,4.6),-.1,sink=.1)
p = city_parts()                          # low woods along the horizon
u = -34.
while u < 34.:
    w = bosrand.uniform(.8,2.6)
    x, d = plek(u,166.)
    lathe(p,x,d,[(polder(d)-.2,w),(polder(d)+.25*bosrand.uniform(.5,1.4),.85*w),(polder(d)+.5*bosrand.uniform(.5,1.3),.3*w)],bd._matter('6b8052',MIST,.1),7,bosrand.uniform(0,1),stretch=.4)
    u += w*bosrand.uniform(.5,2.2)
p.draw('Valley • bosrand',0,0,0).visible_shadow = False


def wolk(name, tops, base, d, seed, share, haze=.5, low=.65, lobe=.3, foot=.3):
    """A cloud with a level base. tops are (u, h) points of its outline, base its height above the horizon. The base fades out over the share foot of its height."""
    r = Random(seed)
    us, hs = zip(*tops)
    left, right, tall, step = us[0]-lobe, us[-1]+lobe, max(hs)-base, .014+.086*lobe
    n, m = round((right-left)/step), max(12,round(1.35*tall/step/.7))
    U, H = np.meshgrid(np.linspace(left,right,n+1),np.linspace(base-.22*tall,base+1.13*tall,m+1),indexing='ij')
    a, b = U+.2*lobe*bd._fractal(U*2.6,H*2.6,seed,4,.6), H+.2*lobe*bd._fractal(U*2.6+7.,H*2.6,seed+1,4,.6)

    def dak(u):
        return float(np.mean(np.interp([u+k*lobe for k in (-.5,-.25,0,.25,.5)],us,hs)))-base
    koppen, u = [], us[0]                 # heads piled up under the outline, a row of them along the crown
    while u < us[-1]:
        maat = r.uniform(.5,1.05)
        koppen.append((u,maat,1.))
        u += 1.1*lobe*maat
    vlak_ = sum((q-p)*(g+h-2*base)/2 for (p,g),(q,h) in zip(tops,tops[1:]))
    koppen += [(r.uniform(us[0],us[-1]),r.uniform(.7,1.3),r.random()**.8) for _ in range(round(3.2*vlak_/lobe/lobe))]
    vast = np.clip((np.array([dak(u) for u in U[:,0]])[:,None]+base-H)/lobe-.5,0,1)
    bol = np.zeros_like(U)
    for u,maat,t in koppen:
        ruimte = dak(u)
        q = lobe*maat*min(1.,.3+ruimte/lobe/2.,.2+.5*min(u-us[0],us[-1]-u)/lobe)
        koepel = np.clip(1-((a-u)**2+(1.1*(b-base-t*max(0.,ruimte-.7*q)))**2)/(q*q),0,1)
        vast = np.maximum(vast,koepel)
        bol = np.maximum(bol,np.where(koepel > 0,q*np.sqrt(koepel)+.5*lobe*r.random(),0))

    def zacht(t):
        t = np.clip(t,0,1)
        return t*t*(3-2*t)
    bol, hoog = bd._blur(bol,1), np.clip((H-base)/tall,0,1)
    dekking = share*zacht(bd._blur(vast,1)/.5)*zacht((H-base)/(foot*tall)+.33+.33*bd._fractal(U*.6,0*U+4.,seed+5,3))
    gu, gh = np.gradient(bol,U[:,0],H[0])
    licht = [np.clip((-1.3*gu*x-1.1*gh*z+w)/np.sqrt(gu*gu+gh*gh+1),0,1)**1.4*(.5+.5*hoog) for x,w,z in (bd._suns()[q] for q in ('evening','dawn','day'))]
    mat = bd._painted(name,haze,low,(3.,.02),'f4f2f4')
    boom_ = mat.node_tree
    eind = boom_.nodes['Material Output'].inputs['Surface']
    toon, open_, deel = (boom_.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    deel.attribute_name = 'Cover'
    g = bd._Graph(mat)                    # thinner in the dark, where nothing lights them
    g.set(toon.inputs[0],g.math('MULTIPLY',deel.outputs['Fac'],g.daily(dict(night=.5,dusk=.42,dawn=1.,day=1.,evening=1.))))
    boom_.links.new(open_.outputs[0],toon.inputs[1])
    boom_.links.new(eind.links[0].from_socket,toon.inputs[2])
    boom_.links.new(toon.outputs[0],eind)
    x, z = lens.at(U,KIM-H/lens.rise,d)
    i, j = np.meshgrid(np.arange(n),np.arange(m),indexing='ij')
    k = (i*(m+1)+j)[np.maximum(np.maximum(dekking[1:,1:],dekking[:-1,:-1]),np.maximum(dekking[1:,:-1],dekking[:-1,1:])) > .004]
    ob = mesh('Valley • '+name,np.stack((C*x+S*d,-S*x+C*d,z),-1).reshape(-1,3).tolist(),np.stack((k,k+m+1,k+m+2,k+1),1).tolist(),mat,True)
    ones = np.ones_like(U)
    for label,soort,slot,data in (('Sunlight','FLOAT_COLOR','color',np.stack((1.5*licht[0],1.5*licht[1],2.1*licht[2],ones),-1)),
                                  ('Tint','FLOAT_COLOR','color',np.stack((.93*ones,.92*ones,.94*ones,ones),-1)),
                                  ('Openness','FLOAT','value',.6+.4*hoog),('Mist','FLOAT','value',np.clip(haze+.35*(1-hoog)*(1-haze),0,.95)),('Cover','FLOAT','value',dekking)):
        ob.data.attributes.new(label,soort,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


for i,(base,lobe,tops) in enumerate((     # heaps of cloud over the flat land, clear of the sun on both sides
        (2.3,.42,[(1.,2.3),(1.2,2.75),(1.8,2.95),(2.3,3.4),(3.,3.75),(3.7,3.65),(4.2,3.2),(4.8,3.),(5.1,2.65),(5.3,2.3)]),
        (1.7,.66,[(10.4,1.7),(10.7,2.7),(11.8,3.1),(12.5,4.3),(13.6,5.3),(14.8,5.2),(15.7,4.3),(16.8,4.5),(17.7,3.6),(18.7,2.9),(19.4,1.7)]),
        (1.4,.6,[(-21.4,1.4),(-21.,2.6),(-19.8,3.),(-19.1,4.3),(-17.8,5.2),(-16.5,5.),(-15.6,3.9),(-14.5,4.1),(-13.4,3.2),(-12.4,2.6),(-11.6,1.4)]),
        (2.6,.7,[(19.2,2.6),(19.7,3.8),(20.9,4.3),(21.9,5.5),(23.4,5.8),(24.8,5.),(26.,4.4),(27.,2.6)]),
        (.62,.17,[(8.7,.62),(8.9,.86),(9.6,.92),(10.1,1.1),(10.8,1.04),(11.3,.82),(11.7,.62)]),
        (.7,.18,[(-13.4,.7),(-13.2,.96),(-12.5,1.),(-12.1,1.2),(-11.3,1.12),(-10.8,.9),(-10.4,.7)]),
        (1.9,.3,[(-6.1,1.9),(-5.9,2.3),(-5.3,2.45),(-4.9,2.8),(-4.,2.9),(-3.2,2.6),(-2.7,2.3),(-2.5,1.9)]))):
    wolk('Wolkenbank %d'%(i+1),tops,base,250.-.1*i,31+i,.86,.48-.12*(base > 1.),lobe=lobe,foot=.16)


group('16  •  Oude oever')
W0, W1 = wal.bij(x=26.2), wal.bij(x=-20.)
WB = wal.bij(x=5.1)                       # where the bridge lands
o_pad = 3.5, 5.05
strook(erf,wal,W0,W1,*o_pad,'Fietspad',.018,.7)
for s in np.arange(W0,W1,1.25):           # dashes on the cycle path
    if abs(s-WB) > 1.6:
        strook(erf,wal,s,s+.55,sum(o_pad)/2-.03,sum(o_pad)/2+.03,'Wit',.024,.6)
strook(erf,wal,wal.bij(x=-9.),wal.bij(x=1.6),1.3,2.1,'Grind',.018,.7)       # a trodden path along the water
for a,b in zip(stappen(0.,oprit.lengte-8.,.7),stappen(0.,oprit.lengte-8.,.7)[1:]):
    for o0,o1,m,z in ((-.98,.98,'Asfalt',.034),(.99,1.32,'Stoep',.06)):
        if m == 'Stoep' and a < 4.:
            continue
        q = [oprit.at(e,o)[:2] for e,o in ((a,o0),(b,o0),(b,o1),(a,o1))]
        erf.face([(x,d,grond(d)+z) for x,d in q],m)
for a in np.arange(3.8,oprit.lengte-9.,1.5):
    q = [oprit.at(e,o)[:2] for e,o in ((a,-.03),(a+.7,-.03),(a+.7,.03),(a,.03))]
    erf.face([(x,d,grond(d)+.041) for x,d in q],'Wit')
for (x,d),k in ((BA,-1),(BB,1)):          # the abutments of the bridge
    q = Vak(wand,x,d,grond(d),BT)
    q.block(k*.35,0,-.62,.9,BW+.36,1.24,'Kaaimuur')
    q.block(k*.35,0,.03,1.,BW+.46,.1,'Arduin')


ss = stappen(WB+2.,wal.lengte-9.,.7)      # a still ditch between the bank and the meadow, and shallow drains in the grass
nat_ = city_parts()
for a,b in zip(ss,ss[1:]):
    q = [wal.at(e,o)[:2] for e,o in ((a,9.2),(b,9.2),(b,11.),(a,11.))]
    if max(oprit.ver(*zip(*q))) < -1.9:
        nat_.face([(x,d,grond(d)-1.12) for x,d in q],stil)
nat_.draw('Weisloot',0,0,0)
for o in np.arange(14.,32.,2.6):
    for a,b in zip(ss,ss[1:]):
        q = [wal.at(e,o+k)[:2] for e,k in ((a,-.07),(b,-.07),(b,.07),(a,.07))]
        if max(oprit.ver(*zip(*q))) < -2.6 and q[0][1] > -66.:
            erf.face([(x,d,grond(d)-.9+.012) for x,d in q],'Greppel')


def bankje(p, x, d, a):
    q = Vak(p,x,d,op(x,d),a,1.35)
    q.block(0,0,.13,.62,.2,.03,'Eik')
    q.block(0,.1,.24,.62,.025,.12,'Eik')
    for u in (-.24,.24):
        q.block(u,.02,.07,.04,.2,.14,'Gietijzer')


def fiets(p, x, d, a, z=None, k=1.65, rijder=None):
    """A bicycle, with someone upright in the saddle if rijder names a coat."""
    q = Vak(p,x,d,op(x,d,.02) if z is None else z,a,k)
    m = rijder and '2f3a4c' or lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','23262b','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Rubber',n=8)
    for a_,b_ in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(a_,b_,.008,m,n=3)
    if not rijder:
        q.block(-.045,0,.158,.05,.03,.016,'Rubber')
        return
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,rijder,n=4)
    q.vertical(-.032,0,.14,.27,.034,rijder,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,lot.choice(haar),.016,n=6)


def auto(p, x, d, a, kleur=None, z=None, k=1.3):
    q, kleur = Vak(p,x,d,op(x,d,.05) if z is None else z,a,k), kleur or lot.choice(('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce'))
    def bak(rows, m):
        rings(q,[[(o+c*l,e*w,h) for c,e in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,h in rows],m)
    bak([(0,.44,.18,.05),(0,.45,.185,.12),(-.01,.42,.175,.18)],kleur)
    bak([(-.05,.31,.16,.18),(-.07,.21,.135,.29)],'cool')
    q.block(-.07,0,.297,.41,.26,.016,kleur)
    for s in (-1,1):
        q.block(.445*s,.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        q.block(.445*s,-.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        for u in (-.28,.28):
            q.block(u,.17*s,.055,.16,.045,.11,'Rubber')


def koe(p, x, d, a, graast=True, vlekken=0, k=1.):
    """A black and white Frisian cow. Every number of vlekken gives another pattern."""
    q, r = Vak(p,x,d,op(x,d),a,k), Random(40+vlekken)
    vlek = [(r.uniform(-.32,.3),r.uniform(0.,2*pi),r.uniform(.085,.15)) for _ in range(8)]
    ringen, n = ((-.35,.43,.05),(-.33,.42,.115),(-.24,.41,.15),(-.12,.4,.15),(0.,.4,.155),(.12,.41,.15),(.23,.43,.145),(.32,.45,.11),(.37,.47,.07)), 12
    punt = lambda i,j: (ringen[i][0],.92*ringen[i][2]*cos(2*pi*j/n),ringen[i][1]+1.08*ringen[i][2]*sin(2*pi*j/n))
    for i in range(len(ringen)-1):
        for j in range(n):
            u, t = (ringen[i][0]+ringen[i+1][0])/2, 2*pi*(j+.5)/n
            zwart = any(hypot(u-U,.15*((t-T+pi)%(2*pi)-pi)) < R for U,T,R in vlek)
            q.face([punt(i,j),punt(i,j+1),punt(i+1,j+1),punt(i+1,j)][::-1],'Zwartbont' if zwart else 'Wit')
    q.face([punt(0,j) for j in range(n)],'Wit')
    kop, snuit = ((.47,0,.3),(.57,0,.1)) if graast else ((.49,0,.56),(.64,0,.5))
    q.tube((.33,0,.47),kop,.09,'Zwartbont' if vlekken%2 else 'Wit',.06,n=7)
    q.tube(kop,snuit,.066,'Zwartbont',.045,n=7)
    for s in (-1,1):
        q.tube((kop[0]-.01,s*.05,kop[2]+.05),(kop[0]-.04,s*.13,kop[2]+.07),.022,'Zwartbont',n=4)
        for u in (-.26,.25):
            q.tube((u,s*.075,.34),(u+.01,s*.08,0),.036,'Wit' if (u > 0) == bool(vlekken%2) else 'Zwartbont',.024,n=5)
    q.tube((-.2,0,.27),(-.08,0,.27),.06,'d9a79a',n=6)
    q.tube((-.35,0,.5),(-.38,0,.18),.012,'Zwartbont',.02,n=4)


def schaap(p, x, d, a, k=1.):
    q = Vak(p,x,d,op(x,d),a,k)
    q.tube((-.16,0,.21),(.14,0,.22),.1,'Creme',.095,n=7)
    q.tube((-.2,0,.21),(-.16,0,.21),.05,'Creme',.1,n=7)
    q.tube((.13,0,.24),(.25,0,.2),.05,'Creme',.033,n=6)
    for s in (-1,1):
        for u in (-.11,.09):
            q.tube((u,s*.05,.14),(u,s*.05,0),.018,'3b3431',n=4)


def hek(p, punten, h=.42, m='Eik', palen=.8):
    """A post-and-rail fence."""
    for (x,d),(X,D) in zip(punten,punten[1:]):
        n = max(1,round(hypot(X-x,D-d)/palen))
        rij = [(x+(X-x)*i/n,d+(D-d)*i/n) for i in range(n+1)]
        for i,(u,v) in enumerate(rij):
            z = op(u,v)
            p.vertical(u,v,z-.1,z+h,.03,m,n=5)
            if i:
                for t in (.45,.86):
                    p.tube((a,b,c+t*h),(u,v,z+t*h),.018,m,n=4)
            a, b, c = u, v, z


def huis(p, x, d, turn, w, l, h, rise, muur, dak, dwars=False, ramen=2, z=None, erker=False):
    """A brick house of one storey under a tall roof, l metres deep. The gable faces the street, or the eaves with dwars."""
    q = Vak(p,x,d,op(x,d) if z is None else z,turn)
    q.block(0,0,h/2-.25,w,l,h+.5,muur)
    q.block(0,0,.05,w+.06,l+.06,.22,'Hardsteen')
    if dwars:
        zadel(Vak(q,0,0,0,pi/2),0,0,l,w,h,rise,dak,muur,.12)
    else:
        zadel(q,0,0,w,l,h,rise,dak,muur,.12)
    for f,span,uit,k in zijden(q,w,l):
        n = ramen if k%2 == 0 else max(2,round(span/1.1))
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            if k == 0 and i == n-1:
                vlak(f,u-.2,u+.2,.04,.92,-uit-.014,'Wit')
                vlak(f,u-.16,u+.16,.06,.72,-uit-.024,'Scheepsgroen')
                vlak(f,u-.16,u+.16,.75,.89,-uit-.024,'Lichtraam')
                f.block(u,-uit-.16,.02,.6,.32,.08,'Arduin')
            else:
                raam(f,u,-uit,.34,.5*span/n,.62,'Wit',2,lot.choice(('Lichtraam','cool','Lichtraam','honey')))
        if (k%2 == 0) != dwars:           # windows in the gable
            for u in ((-.36,.36) if rise > 1.3 else (0.,)):
                raam(f,u,-uit,h+.24*rise,.42,.52,'Wit',2,lot.choice(('Lichtraam','smoke')))
            vlak(f,-.07,.07,h+.7*rise,h+.7*rise+.2,-uit-.012,'Wit')
    schouw(q,-.22*w if dwars else .16*w,.1*l,h+.55*rise,h+rise+.34)
    return q


p = city_parts()                          # the houses of the old village along the road
huis(p,10.4,-30.3,-.62,2.3,2.5,1.35,1.25,'Wit','Pannen',ramen=2)          # the bridge keeper lives by the water
huis(p,14.,-33.4,-.12,2.7,3.5,1.5,1.7,'Baksteen','Pannen zwart')
huis(p,18.6,-34.9,-.02,3.4,2.7,1.45,1.5,'Baksteen licht','Pannen',dwars=True,ramen=3)
huis(p,23.2,-35.,-.04,2.6,3.4,1.5,1.7,'Baksteen donker','Pannen donker')
p.draw('Dorp • huizen',0,0,0)
for x,d,a,l in ((9.,-32.6,-.62,1.9),(14.5,-36.1,0.,1.7),(19.6,-37.,0.,1.5),(23.9,-37.5,0.,1.4)):         # paths to the front doors
    lap(erf,x,d,a,.5,l,'Klinkers',.03)

p = city_parts()                          # a landing with two sloops and an angler
LS = wal.bij(x=-1.9)
lx, ld, la = wal.at(LS)
steiger = Vak(p,lx,ld,grond(ld),la)       # +v leads inland, -v over the water
steiger.block(0,-.725,-.18,1.,2.95,.08,'Vlonder')
steiger.block(0,-2.6,-.18,3.6,.8,.08,'Vlonder')
for u,v in ((-.45,-1.9),(.45,-1.9),(-1.75,-2.95),(1.75,-2.95),(-1.75,-2.25),(1.75,-2.25),(-.45,-.4),(.45,-.4),(0.,-2.95)):
    steiger.vertical(u,v,-1.3,.16,.06,'Eik',n=6)
for i in range(3):
    steiger.block(0,.95+.22*i,-.12+.06*i,1.,.24,.08,'Vlonder')
bankje(p,*wal.at(LS+3.2,2.75)[:2],la)
bankje(p,*wal.at(LS-4.4,2.75)[:2],la)
bankje(p,*wal.at(wal.bij(x=-8.3),2.75)[:2],la)
bankje(p,*wal.at(wal.bij(x=17.4),2.75)[:2],wal.at(wal.bij(x=17.4))[2])
p.draw('Steiger',0,0,0)


group('17  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
MATEN = {'tjalk':(5.6,1.62),'bol':(4.4,1.66),'luxe':(6.4,1.32)}
SCHAAL = 1.32                             # a barge is this much larger than in the measures above


def romp(q, L, B, kleur, boord, boeg, hek, achter, band='Mosterd', dek='Eik', onder='Scheepsrood'):
    """A hull with its bow towards +u. boord is the height of the gunwale at the stern, in the waist and at the bow."""
    def breed(t):
        if t > .5-boeg:
            return max(.05,(1-((t-.5+boeg)/boeg)**2.3)**.6)
        return 1-(1-achter)*max(0.,(-.5+hek-t)/hek)**1.8

    def hoog(t):
        return boord[1]+(boord[2]-boord[1])*max(0.,(t-.05)/.45)**2+(boord[0]-boord[1])*max(0.,(-.1-t)/.4)**2

    def ring_(k, z, g=1.):
        zij = [(t*L*g,.5*B*breed(t)*k,z(t)) for t in SPANT]
        return [(u,-v,h) for u,v,h in zij]+[(u,v,h) for u,v,h in zij[::-1]]
    rings(q,[ring_(.7,lambda t: -.2,.95),ring_(.93,lambda t: .02,.975)],onder,False)
    rings(q,[ring_(.93,lambda t: .02,.975),ring_(1.,lambda t: hoog(t)-.07)],kleur,False)
    rings(q,[ring_(1.,lambda t: hoog(t)-.07),ring_(1.05,lambda t: hoog(t)-.05,1.005),ring_(1.05,hoog,1.005),ring_(.92,hoog,.99)],band,False)
    for a,b in zip(SPANT,SPANT[1:]):
        q.face([(t*L*.99,s*.47*B*breed(t),hoog(t)-.05) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],dek)
    return hoog


def luiken(q, u0, u1, b, z, m, rand='Teer'):
    """A hold under hatches that slope to both sides."""
    q.block((u0+u1)/2,0,z+.06,u1-u0,b,.18,rand)
    n, h = max(2,round((u1-u0)/.36)), b/2+.03
    for i in range(n):
        a, c, e = u0+(u1-u0)*i/n+.014, u0+(u1-u0)*(i+1)/n-.014, z+.16+.008*(i%2)
        q.face([(a,-h,e),(c,-h,e),(c,0,e+.09),(a,0,e+.09)],m)
        q.face([(c,h,e),(a,h,e),(a,0,e+.09),(c,0,e+.09)],m)
    q.face([(u0+.01,h,z+.15),(u0+.01,-h,z+.15),(u0+.01,0,z+.25)],rand)
    q.face([(u1-.01,-h,z+.15),(u1-.01,h,z+.15),(u1-.01,0,z+.25)],rand)


def hut(q, u, z, l, b, h, m, dak, glas='Lichtraam', over=.08):
    """A wheelhouse with windows all round."""
    q.block(u,0,z+.22*h,l,b,.44*h,m)
    q.block(u,0,z+.65*h,l-.04,b-.04,.42*h,glas)
    q.block(u,0,z+.93*h,l,b,.14*h,m)
    for s in (-1,.12,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.045,.045,.44*h,m)
    for s in (-1,1):
        q.block(u+s*(l/2-.02),.03,z+.65*h,.045,.045,.44*h,m)
    q.block(u,0,z+h+.02,l+2*over,b+2*over,.05,dak)


def roef(q, u0, u1, b, z, h, m, dak, n=3, lijst='Eik'):
    """A low cabin with small windows."""
    u, l = (u0+u1)/2, u1-u0
    q.block(u,0,z+h/2,l,b,h,m)
    q.block(u,0,z+h+.02,l+.08,b+.1,.045,dak)
    for k in range(4):
        f, m_, uit = Vak(q,u,0,z,k*pi/2), (1 if k%2 else n), (l if k%2 else b)/2
        for i in range(m_):
            raam(f,((i+.5)/m_-.5)*(.7*b if k%2 else .92*l),-uit,.34*h,min(.26,.5*l/n),.4*h,lijst,1,lot.choice(('Lichtraam','cool','Lichtraam')))


def zwaard(q, u, b, z):
    """The leeboards of a flat-bottomed ship."""
    for s in (-1,1):
        pts = [(u+.62*(1-cos(a))/2*1.5-.1,z-.36*sin(a)*(.6+.4*(1-cos(a))/2)) for a in (pi*i/8 for i in range(9))]
        q.face([(x,s*(b+.05),h) for x,h in (pts if s < 0 else pts[::-1])],'Eik')
        q.face([(x,s*(b+.015),h) for x,h in (pts[::-1] if s < 0 else pts)],'Eik')


def vlag_achter(q, u, z, w=.6, m=('b3282d','f4f1ea','24458c')):
    q.tube((u+.04,0,z-.02),(u-.12,0,z+.72),.014,'Eik',n=4)
    x, d, h = q.point(u-.12,0,z+.7)
    vlaggen.append((x,d,h,w,m))


def schip(p, x, d, a, soort, kleur, band='Mosterd', luik='Scheepsgroen', vlag=True, k=SCHAAL):
    """One of the old barges."""
    L, B = MATEN[soort]
    q = Vak(p,x,d,grond(d)+peil,a,k)
    if soort == 'luxe':
        hoog = romp(q,L,B,kleur,(.46,.26,.74),.2,.2,.5,band)
        luiken(q,-.1*L,.29*L,.9,.2,luik)
        hut(q,-.19*L,.24,.66,.88,.7,'Eik','Wit')
        roef(q,-.45*L,-.26*L,.82,.32,.32,'Wit',luik,3)
        q.vertical(.34*L,0,.3,2.1,.034,'Mast',.018,n=6)
        q.tube((.4*L,-.22,.6),(.4*L,.22,.6),.08,'Gietijzer',n=8)
        q.block(-.36*L,0,.74,.5,.3,.12,'Scheepsblauw')
        fiets(q,-.27*L,.25,0.,.69,1.2)
    else:
        hoog = romp(q,L,B,kleur,(.46,.26,.54),.32,.3,.4,band)
        roef(q,-.4*L,-.14*L,.6*B,.24,.4,'Wit',luik,3)
        luiken(q,-.1*L,.22*L,.62*B,.2,luik)
        u, H, G = .29*L, {'tjalk':3.1,'bol':2.7}[soort], .5*L
        q.vertical(u,0,.2,.2+H,.04,'Mast',.018,n=6)
        q.vertical(u,0,.2+H,.27+H,.026,'Goud',n=6)
        q.tube((u-.08,0,.82),(u-G,0,1.02),.024,'Mast',n=5)
        q.tube((u-.12,0,.93),(u-.94*G,0,1.12),.075,'Tanzeil',.05,n=7)       # the sail is furled on the boom
        q.tube((u-G,0,1.02),(u,0,.12+H),.006,'Rubber',n=3)
        for b,c in ((.49*L,0.),(u-.4,.44*B),(u-.4,-.44*B)):
            q.tube((u,0,.1+H),(b,c,.3),.006,'Rubber',n=3)
        zwaard(q,-.02*L,.52*B,.36)
        q.tube((-.5*L,0,.5),(-.4*L,0,.62),.03,'Eik',n=5)
        q.face([(-.53*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.56),(-.53*L,.0,.5)],'Eik')
        pot(q,-.12*L,-.2*B,.24,.8)
    if vlag:
        vlag_achter(q,-.5*L,hoog(-.5))
    return q


def bootje(q, L, kleur, soort, volk=5):
    """A cruiser or an open sloop with people."""
    B = .37*L
    romp(q,L,B,kleur,(.22,.18,.32),.42,.1,.84,'Eik' if kleur == 'Wit' else 'Wit','Vlonder','Scheepsblauw' if kleur == 'Wit' else 'Scheepsrood')
    if soort == 'kruiser':
        q.block(.1*L,0,.25,.34*L,.66*B,.2,'Wit')
        voet, dak = [(-.09*L,-.31*B),(.17*L,-.29*B),(.17*L,.29*B),(-.09*L,.31*B)], [(-.09*L,-.27*B),(.08*L,-.25*B),(.08*L,.25*B),(-.09*L,.27*B)]
        rings(q,[[(u,v,.35) for u,v in voet],[(u,v,.52) for u,v in dak]],'cool')
        rings(q,[[(1.06*u,1.06*v,.52) for u,v in dak],[(1.06*u,1.06*v,.555) for u,v in dak]],'Wit')
        q.block(-.27*L,0,.2,.12*L,.6*B,.12,lot.choice(('Scheepsblauw','Rood','Creme')))
    else:
        q.block(0,0,.13,.72*L,.62*B,.06,'Eik')
        q.block(-.05*L,0,.24,.12*L,.2*B,.2,'Wit')
        for u,v,m in ((-.25,.12,'c9503f'),(-.24,-.14,'3f6a8f'),(.14,.13,'e2ad55'),(.16,-.13,'5e7f63'),(.3,.0,'f1e6d2'))[:volk]:
            q.vertical(u*L,v*L,.16,.36,.056,m,.068,n=6)
            q.vertical(u*L,v*L,.37,.46,.04,'d9a27c',.044,n=6)
            q.vertical(u*L,v*L,.44,.5,.05,lot.choice(haar),.03,n=6)


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def roeiboot(p, x, d, a, n=8, hemd='f4f1ea', blad='c8392c', kleur='f3efe4', k=1.25):
    """A rowing eight or four with its cox, the blades in the water."""
    L = 1.3+.6*n
    q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(x,d,a,k*L,.28,.45)),k)
    rings(q,[[(u*L,v*b,z) for v,z in ((-1.,.1),(-.6,0.),(.6,0.),(1.,.1),(0.,.12))] for u,b in ((-.5,.008),(-.36,.08),(0.,.115),(.36,.08),(.5,.008))],kleur)
    for i in range(n):
        u, s = (i-(n-1)/2)*.6-.12, (-1)**i
        q.vertical(u,0,.1,.34,.06,hemd,.075,n=6)
        q.vertical(u,0,.34,.44,.04,'d9a27c',.048,n=6)
        q.vertical(u,0,.42,.48,.05,lot.choice(haar),.03,n=6)
        q.tube((u+.14,s*.05,.24),(u+.34,s*1.18,.05),.013,'f1e6d2',n=4)
        q.face([(u+.3,s*1.,.075),(u+.4,s*1.02,.075),(u+.42,s*1.3,.035),(u+.31,s*1.3,.035)][::s],blad)
        for t in (-1,1):
            q.tube((u+.02,t*.06,.3),(u+.15,s*.13,.25),.02,'d9a27c',n=4)
        q.tube((u,.03,.14),(u+.3,.03,.18),.034,'293445',n=4)
    u = (n/2+.02)*.6+.1
    q.vertical(u,0,.08,.3,.06,'27384e',.068,n=6)
    q.vertical(u,0,.3,.43,.044,'d9a27c',.048,n=6)
    q.vertical(u,0,.41,.47,.052,'c8392c',.03,n=6)


def zwaan(p, x, d, h, k=1.3):
    q = Vak(p,x,d,grond(d)+peil,h,k)
    q.tube((-.12,0,.045),(.09,0,.05),.065,'Wit',.045,n=6)
    q.tube((-.16,0,.1),(-.02,0,.07),.03,'Wit',.05,n=5)
    q.tube((.09,0,.06),(.14,0,.2),.017,'Wit',n=5)
    q.tube((.14,0,.2),(.195,0,.18),.019,'e07f3f',.009,n=5)


p = city_parts()
x, d, a = vaar(-8.1,-8.7,pi-.22,MATEN['luxe'][0]*SCHAAL,MATEN['luxe'][1]*SCHAAL,.9)      # a barge on its way to the Spaarne
schip(p,x,d,a,'luxe','Scheepsblauw',band='Wit',luik='Scheepsgrijs')
schip(p,-17.6,-27.2,.52,'tjalk','Teer',luik='Creme')                                     # moored along the tongue of land
schip(p,*ring.at(ring.bij(x=-19.4),-1.35)[:2],ring.at(ring.bij(x=-19.4))[2],'bol','Scheepsgroen',band='Creme',luik='Scheepsrood',vlag=False)
schip(p,*wal.at(wal.bij(x=23.8),-1.3)[:2],wal.at(wal.bij(x=23.8))[2],'tjalk','Scheepsrood',band='Creme',luik='Scheepsgrijs')
p.draw('Ringvaart • schepen',0,0,0)
p = city_parts()
roeiboot(p,.2,-18.6,pi-.62)
p.draw('Roeiers • acht',0,0,0)
p = city_parts()                          # sloops and cruisers, under way and moored
for x,d,a,L,kleur,soort in ((-9.4,-27.6,.5,3.,'Scheepsblauw','sloep'),(12.6,-11.2,.42,2.9,'Wit','kruiser'),(21.4,9.4,1.62,2.8,'Scheepsgroen','sloep'),(-13.2,-38.6,.72,2.9,'Creme','sloep'),(16.2,-8.8,3.6,2.7,'Scheepsrood','sloep')):
    x, d, a = vaar(x,d,a,L,.37*L,1.)
    bootje(Vak(p,x,d,grond(d)+peil,a),L,kleur,soort)
for u,v,t,kleur,soort in ((1.9,-1.35,.06,'Wit','kruiser'),(-1.9,-1.2,pi,'Scheepsgroen','sloep'),(.2,-3.65,.0,'Scheepsblauw','sloep')):
    x, d, _ = steiger.point(u,v)
    bootje(Vak(p,x,d,grond(d)+peil,la+pi/2*(abs(v) < 2)+t),2.5,kleur,soort,0)
for oever,s,L,kleur,soort in ((ring,ring.bij(x=-12.9),2.6,'Wit','kruiser'),(ring,ring.bij(x=11.6),2.5,'Scheepsrood','sloep'),(ring,ring.bij(d=12.,vanaf=ring.bij(x=17.)),2.6,'Wit','kruiser'),
                              (wal,wal.bij(x=17.6),2.6,'Scheepsgroen','sloep')):
    x, d, a = oever.at(s,-.75)
    bootje(Vak(p,x,d,grond(d)+peil,a),L,kleur,soort,0)
for x,d,h in ((-15.4,-40.2,.4),(-16.6,-41.2,.9),(-14.4,-42.,.2),(6.8,-20.6,2.),(7.8,-19.6,2.6),(-20.4,-33.8,3.)):
    zwaan(p,x,d,h)
p.draw('Sloepen en zwanen',0,0,0)


group('18  •  Boerderijen en batterij')
def stolp(p, x, d, turn, w=3.1, h=.8, rise=2.35, muur='Baksteen', dak='Riet', pannen='Pannen'):
    """A farmhouse under one pyramid roof, a field of tiles in the thatch above the front door."""
    q = Vak(p,x,d,polder(d),turn)
    q.block(0,0,h/2-.1,w,w,h+.2,muur)
    schilddak(q,w,w,h,rise,dak,.12)
    schouw(q,0,0,h+rise-.4,h+rise+.22,.3)
    a = w/2+.12
    for f,span,uit,k in zijden(q,w,w):
        f.face([(s*.6*a*(1-t),-a*(1-t)-.03,h+rise*t+.012) for s,t in ((-1,.0),(1,.0),(1,.46),(-1,.46))],pannen if k == 0 else dak)
        for i in range(3):
            if k == 0 and i == 1:
                vlak(f,-.22,.22,.02,.66,-uit-.014,'Wit')
                vlak(f,-.16,.16,.04,.6,-uit-.024,'Scheepsgroen')
            else:
                raam(f,(i-1)*.32*w,-uit,.22,.4,.42,'Wit',1,lot.choice(('Lichtraam','cool')))


def schuur(p, x, d, turn, w, l, h, rise, muur='Teer', dak='Pannen'):
    q = Vak(p,x,d,polder(d),turn)
    q.block(0,0,h/2-.1,w,l,h+.2,muur)
    zadel(q,0,0,w,l,h,rise,dak,muur,.1)
    for f,span,uit,k in zijden(q,w,l):
        vlak(f,-.18*span,.18*span,0.,.78*h,-uit-.014,'Scheepsgroen' if k%2 == 0 else 'Wit')


for i,((X,D,b,l),t,muur,dak,pan) in enumerate(zip(ERVEN,(.12,-.2,.16,-.1,.1),('Baksteen','Wit','Baksteen donker','Baksteen','Wit'),('Riet','Riet','Pannen zwart','Riet','Pannen'),
                                                   ('Pannen','Pannen donker','Pannen','Pannen zwart','Pannen'))):
    p, air = city_parts(), lucht(D)
    for u0,u1,v0,v1 in ((-b,b,-l,l),):    # the yard, a lawn with a drive of gravel
        ds = stappen(D+v0,D+v1,1.7)
        for a,c in zip(ds,ds[1:]):
            for q0,q1,m,z in ((u0,u1,'86a452',.05),(-.45,.45,'d8cbb0',.07)):
                p.face([(X+u+VT*(e-D),e,polder(e)+z) for u,e in ((q0,a),(q1,a),(q1,c),(q0,c))],m)
    stolp(p,X-.1,D+.3,t,muur=muur,dak=dak,pannen=pan)
    schuur(p,X+(1.3 if i%2 else -1.3),D+2.4,t+(.1 if i%2 else pi/2),1.3,2.1,.7,.7,'Teer' if i%2 else 'Baksteen donker','Pannen' if i%2 else 'Pannen zwart')
    bd.veil(p,air,sky=.1).draw('Boerderij %d'%(i+1),0,0,0)

p = city_parts()                          # the battery near Vijfhuizen: a low bank under grass behind a moat, bays of concrete in its front
X, D, b, l = ERVEN[5]
Z = lambda d: polder(d)
gras_ = '7f9d4e'
hoeken = [(1.0,-.62),(1.0,.5),(.55,.95),(-.55,.95),(-1.0,.5),(-1.0,-.62)]
laag = lambda k,z: [(X+k*3.*u,D+k*3.3*v,Z(D+k*3.3*v)+z) for u,v in hoeken]
rings(p,[laag(1.34,.03),laag(1.12,.04)],'4d6a72',False)
rings(p,[laag(1.1,.05),laag(1.08,.1),laag(.8,.86),laag(.66,.92),laag(.5,.5)],gras_,False)
p.face(laag(.5,.5),gras_)
q = Vak(p,X,D-.62*3.3*.98,Z(D-2.),0.)
q.block(0,.35,.36,3.9,.7,.72,'cfcabd')
q.block(0,.3,.76,4.1,.9,.1,gras_)
for i in range(6):
    vlak(q,-1.7+.6*i,-1.36+.6*i,.1,.5,-.014,'3a3d43')
bd.veil(p,lucht(D),sky=.1).draw('Batterij',0,0,0)


group('19  •  Groen')
TINTEN = ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','8f9f5a','b9a35a','6b7f4a')
crowns = Batch([foliage('Blad '+h,h) for h in TINTEN])
waas = Batch([bd._fade(foliage('Waas '+h,h),MIST,.1) for h in TINTEN])       # for the trees in the polder
twigs, wood = city_parts(), Random(5038)
kern = city_parts()
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c',*TULP)])
iep, linde, wilg, els, berk, peppel = (0,1,2,3), (1,2,3,4), (5,6,7,8), (0,9,10,2), (10,3,4,7), (9,10,3,6)


def twijg(p, w, h, tint, n, leaf=1., into=None):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    into = into or crowns
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        into.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            into.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=20, n=11, leaf=.8, into=None):
    z = op(x,d)
    span = TreeSpan(x,d,z,into or crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf,into)
    span.finish()


def populier(x, d, h, takken=26, n=9, into=None):
    """A slender poplar."""
    z = op(x,d)
    span = TreeSpan(x,d,z,into or waas,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.8*h),.018*h,'Bark',.005*h,5)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.3,.3)
        w = h*(.03+.07*sin(pi*min(1.,.16+.9*t)))*(1. if j%3 else .3)
        twijg(xyz(x+w*cos(a),d+w*sin(a),z+h*(.1+.83*t)),h*.088*(1.12-.55*t),h*.085,peppel,n,.95,into or waas)
    span.finish()


def knotwilg(x, d, h=2.4, roeden=84):
    """A pollard willow: a stout trunk with a knob from which the young rods shoot up."""
    z, s = op(x,d), .46*h
    span = TreeSpan(x,d,z,crowns,twigs)
    X = x+wood.uniform(-.06,.06)*h
    twigs.tube((x,d,z-.1),(X,d,z+s),.088*h,'Bark',.068*h,9)
    lathe(twigs,X,d,[(z+s-.08*h,.07*h),(z+s-.01*h,.115*h),(z+s+.05*h,.105*h),(z+s+.09*h,.03*h)],'Bark',9)
    for j in range(roeden):
        a, e = 2.4*j+wood.uniform(-.2,.2), .16+1.2*sqrt((j+.5)/roeden)
        L = h*(.6-.13*(e/1.36)**2)*wood.uniform(.84,1.12)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        p0 = xyz(X,d,z+s)+out*.07*h*sin(e)+up*.05*h*cos(e)
        p1 = p0+(out*sin(e)+up*cos(e))*L*.55
        p2 = p1+(out*sin(e+.32)+up*cos(e+.32))*L*.45
        for a_,b_,r0,r1 in ((p0,p1,.009*h,.006*h),(p1,p2,.006*h,.002*h)):
            plat = lambda p: (C*p.x-S*p.y,S*p.x+C*p.y,p.z)
            twigs.tube(plat(a_),plat(b_),r0,'Bark',r1,3)
        for i in range(21):
            t = .16+.84*(i+.5)/21
            q = p0.lerp(p1,t/.55) if t < .55 else p1.lerp(p2,(t-.55)/.45)
            r = (out*wood.uniform(-.2,.9)+side*wood.uniform(-1.,1.)+up*wood.uniform(-.7,.6)).normalized()*.115*h*wood.uniform(.75,1.15)
            w = r.cross(up).normalized()*.02*h
            crowns.face([q,q+r*.5-w,q+r,q+r*.5+w],wood.choice(wilg if t > .45 else wilg[:3]))
    span.finish()


def treurwilg(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = op(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        twijg(xyz(*c),.13*h,.1*h,wilg,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wood.choice(wilg)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],tint if i%3 else wood.choice(wilg))
            q = e
    span.finish()


def riet(x, d, n, b, h=.95, diep=.5):
    """Reeds in the shallow water, with brown plumes."""
    span = TreeSpan(x,d,grond(d),crowns,twigs)
    for _ in range(n):
        X, D, k = x+wood.gauss(0,b), d+wood.gauss(0,diep*b), h*wood.uniform(.55,1.15)
        q, a = xyz(X,D,grond(D)+peil-.05), wood.uniform(0,pi)
        s, tip = xyz(cos(a),sin(a),0)*.024, q+up*k+xyz(wood.uniform(-.2,.06),wood.uniform(-.06,.1),0)*k
        crowns.face([q-s,q+s,tip+s*.2,tip-s*.2],wood.choice((2,3,4,7,11)))
        if k > .92*h:
            v = (tip-q)*.2
            crowns.face([tip-v*.2-s*.4,tip-v*.2+s*.4,tip+v+s*.9,tip+v*1.4,tip+v-s*.9],12)
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')
    waas.flush('Crown clusters • polder')


def haag(punten, h=.4, b=.26, tint=(5,2,1,3), dicht=60):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(punten,punten[1:]):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = op((x0+x1)/2,(d0+d1)/2)
        Vak(kern,x0,d0,z,a).block(L/2,0,.42*h,L,.84*b,.96*h,'Haag')
        for _ in range(round(L*dicht)):
            t, s = wood.random(), wood.choice((-1,0,0,1))
            w, y = (wood.uniform(-.5,.5)*b, h*wood.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*wood.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*wood.uniform(.05,.09)
            f = e.orthogonal().normalized()*e.length*.6
            crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))


def perk(x, d, a, b, n, kleuren, turn=0., z=.0, maat=1.):
    """A bed of flowers, or a loose drift of them in the grass."""
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,op(X,D)+z)
        h, w = maat*wood.uniform(.1,.2), maat*wood.uniform(.034,.055)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(4):
            s = (e,f,-e,-f)[i]*w
            bloei.face([q-(f,e,f,e)[i]*w*.4,q+(f,e,f,e)[i]*w*.4,q+s*wood.uniform(1.2,2.6)+up*h*wood.uniform(.45,.85)],wood.choice((5,6,6)))
        top = q+up*h
        bloei.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],wood.choice(kleuren))


def gras(x, d, a, b, n, turn=0., h=.3):
    """Longer grass in tufts."""
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,op(X,D)-.02)
        for i in range(5):
            r = wood.uniform(0,2*pi)
            s, tip = xyz(-sin(r),cos(r),0)*.022, q+up*h*wood.uniform(.6,1.1)+xyz(cos(r),sin(r),0)*h*wood.uniform(.1,.5)
            crowns.face([q-s,q+s,tip],wood.choice((3,4,6,7)))


for x0,h in ((-15.2,2.5),(-10.2,2.6),(-5.6,2.4),(.9,2.5)):                 # pollard willows on the near bank
    knotwilg(*wal.at(wal.bij(x=x0),1.75)[:2],h)
bos()
for x0,h in ((11.9,2.2),(16.1,2.4),(20.7,2.4),(24.4,2.3)):
    knotwilg(*wal.at(wal.bij(x=x0),1.75)[:2],h)
bos()
s = W0                                    # reeds along the shores
while s < wal.lengte-14.:
    x, d, a = wal.at(s,-.25)
    if abs(s-WB) > 2.6 and abs(s-LS) > 3. and wood.random() < .82:
        riet(x,d,wood.randint(46,90),.55,wood.uniform(.75,1.15))
    s += wood.uniform(.9,1.7)
bos()
for x,d,h in ((-16.4,-18.4,3.4),(-21.6,-19.8,3.9)):
    treurwilg(x,d,h,.2)
for x,d,h in ((-14.3,-19.4,1.9),(-19.,-23.6,2.2),(-24.4,-25.4,2.3)):
    knotwilg(x,d,h,56)
s = 26.
while s < tong.lengte-28.:
    if not 41. < s < 47.5 or wood.random() < .3:
        x, d, a = tong.at(s,-.2)
        riet(x,d,wood.randint(36,70),.5,wood.uniform(.7,1.05))
    s += wood.uniform(.9,1.6)
bos()
for s0,s1 in ((ring.bij(x=-36.),ring.bij(x=-20.8)),(ring.bij(x=-17.4),ring.bij(x=-14.4)),(ring.bij(x=13.6),ring.bij(d=9.,vanaf=ring.bij(x=17.))),(ring.bij(d=15.,vanaf=ring.bij(x=17.)),ring.bij(d=48.,vanaf=ring.bij(x=17.)))):
    s = s0
    while s < s1:
        x, d, a = ring.at(s,-.18)
        riet(x,d,wood.randint(18,36),.45,wood.uniform(.5,.8))
        s += wood.uniform(.9,1.9)
bos()
for x,d,h,t in ((-9.9,14.6,3.3,linde),(-11.4,9.2,3.1,iep),(-12.,4.4,2.7,linde),(-4.4,14.4,3.,iep)):       # around the engine house
    boom(x,d,h,1.05,t,36,14)
for a,b in (((-9.35,.7),(-9.35,7.6)),*(((om(radians(a),7.25)),(om(radians(a+9.),7.25))) for a in range(72,150,9))):
    haag([a,b],.34,.26)
for x,d,a,b,k in ((-8.95,3.6,.2,2.6,(0,2,4)),(-8.9,8.6,.4,.6,(0,1,2))):
    perk(x,d,a,b,70,k)
bos()
for j,d in enumerate(np.arange(21.,60.5,2.65)):                             # poplars along the ditches
    populier(10.3+VT*d+wood.uniform(-.1,.1),float(d),wood.uniform(4.1,4.9))
bos()
for d in np.arange(23.4,61.,2.8):
    populier(-16.2+VT*d+wood.uniform(-.1,.1),float(d),wood.uniform(4.,4.8))
for x in np.arange(-33.,-17.4,2.3):
    populier(float(x),41.4+wood.uniform(-.1,.1),wood.uniform(3.7,4.5))
for x in np.arange(18.8,31.,2.3):
    populier(float(x),41.4+wood.uniform(-.1,.1),wood.uniform(3.7,4.5))
bos()
for (X,D,b,l),n in zip(ERVEN[:5],(7,6,6,7,7)):                             # the yards
    for i in range(n):
        u, v = ((-b+.35,l-.3),(b-.35,l-.4),(-b+.3,.9),(b-.3,.2),(-b+.3,-l+.6),(b-.35,-l+.5),(-.2,l-.2))[i]
        boom(X+u+VT*v,D+v,wood.uniform(1.7,2.7),1.,(linde,iep,els)[i%3],13,8,.8,waas)
bos()
for x,d,h,t in ((7.3,-25.2,1.8,els),(13.3,-29.9,2.,linde),(16.3,-32.6,2.1,berk),(21.2,-32.8,2.4,linde),(25.6,-33.6,2.6,iep),(16.4,-28.9,1.8,berk),(20.2,-28.6,2.1,linde),(24.4,-29.6,2.4,iep),(26.8,-37.4,2.2,linde)):
    boom(x,d,h,1.05,t,34,14)
for punten in (((12.1,-35.6),(12.1,-32.2)),((16.2,-36.9),(16.2,-33.6)),((21.2,-37.4),(21.2,-33.8)),((12.1,-35.6),(14.1,-36.4)),((14.9,-36.6),(16.2,-36.9)),((16.2,-36.9),(19.2,-37.3)),((20.,-37.35),(21.2,-37.4))):
    haag(punten,.4,.26)
for x,d,a,b,k in ((13.1,-35.6,.6,.24,(0,1,2)),(15.6,-36.,.4,.3,(3,2,4)),(17.3,-36.8,.7,.2,(1,4,2)),(20.6,-36.8,.4,.2,(0,2,3)),(22.6,-37.2,.6,.2,(1,0,2)),(9.6,-31.9,.3,.5,(0,4,2))):
    perk(x,d,a,b,60,k)
bos()
def berm(n, s0, s1, o0, o1, bloemen, h=.26, z=0.):
    """Loose grass and wild flowers along the near bank."""
    for i in range(n):
        s, o = wood.uniform(s0,s1), wood.uniform(o0,o1)
        x, d, a = wal.at(s,o)
        if abs(s-WB) < 1.6 and o < 7. or -2. < float(oprit.ver(x,d)) < 1.5 or d < -66.:
            continue
        gras(x,d,.16,.12,1,0.,h)
        if i%3 == 0:
            perk(x,d,.22,.16,wood.choice((1,1,2,4)),bloemen,a,maat=1.05)


berm(1500,W0,W1,1.3,3.3,(2,1,1,2,0),.24)
berm(2000,WB,wal.lengte-10.,5.25,8.9,(2,2,1,3,2,0),.3)
berm(260,W0,WB,5.3,6.6,(2,1,1,2),.24)
berm(520,WB,wal.lengte-10.,8.5,9.3,(2,1,2),.4)
berm(520,WB,wal.lengte-10.,10.9,11.9,(2,1,2),.4)
berm(2200,WB,wal.lengte-8.,12.,31.,(1,1,2),.17)
for s in np.arange(WB+7.,wal.lengte-14.,1.9):                              # reeds and yellow flags along the ditch
    x, d, a = wal.at(s,wood.choice((9.35,10.85)))
    span = TreeSpan(x,d,grond(d),crowns,twigs)
    for _ in range(wood.randint(16,34)):
        X, D, k = x+wood.gauss(0,.3), d+wood.gauss(0,.12), wood.uniform(.35,.75)
        q, t = xyz(X,D,grond(D)-1.16), wood.uniform(0,pi)
        e, tip = xyz(cos(t),sin(t),0)*.022, q+up*k+xyz(wood.uniform(-.2,.1),wood.uniform(-.06,.1),0)*k
        crowns.face([q-e,q+e,tip+e*.2,tip-e*.2],wood.choice((2,3,4,7,11)))
    span.finish()
bos()
for x,d,h in ((18.6,-46.6,2.3),(14.6,-54.,2.6),(-15.8,-62.4,2.5)):
    knotwilg(x,d,h,72)
bos()
kern.draw('Heggen',0,0,0)
bloei.flush('Terrace flowers')['breeze'] = .3
for u0,u1,d0,d1,k in bloemen:
    for _ in range(round((u1-u0)*(d1-d0)*(62. if d0 < 20. else 27.))):
        u, d = wood.uniform(u0,u1), wood.uniform(d0,d1)
        q, t = xyz(u+VT*d,d,polder(d)+.12), wood.uniform(0,pi)
        e, f, h = xyz(cos(t),sin(t),0)*.023, xyz(-sin(t),cos(t),0)*.023, wood.uniform(.03,.1)
        for s in (e,f):
            bloei.face([q+up*h-s*.5,q+up*h+s*.5,q+up*(h+.05)+s,q+up*(h+.07),q+up*(h+.05)-s],7+k)
bloei.flush('Terrace flowers • tulpen')['breeze'] = .2


group('20  •  Mensen en dieren')
r = Random(1613)
p = city_parts()
for i,(x,d,a,g) in enumerate(((.8,-50.2,.3,1),(3.6,-46.9,2.7,1),(5.9,-43.7,-.5,0),(9.2,-45.4,3.4,1),(-2.4,-53.4,.1,1),(6.2,-52.8,.8,1),(13.4,-43.8,2.2,1),(-6.6,-58.4,-.4,0),(11.,-50.8,-.2,1))):
    koe(p,x,d,a,g,i)
p.draw('Koeien',0,0,0)
p = city_parts()
for x,d,a in ((-15.6,5.4,.3),(-16.8,6.,1.2),(-18.2,7.2,2.8),(-19.4,8.,-.4),(-13.8,4.6,.9),(-22.6,10.,2.2),(-21.2,9.,.4),(12.6,3.6,.8),(13.6,5.4,2.5),(12.2,6.2,-.6),(13.9,9.,1.6),(12.9,11.6,.2),(-17.4,-15.6,.4),(-19.,-16.6,2.)):
    schaap(p,x,d,a)
hek(p,((-9.4,-53.6),(-5.8,-49.4)),.44)
hek(p,((6.8,-41.4),(12.,-41.8),(18.6,-42.2)),.44)
p.draw('Schapen en hekken',0,0,0)
p = city_parts()                          # cyclists
for s,o,k in ((wal.bij(x=-12.2),3.9,1),(wal.bij(x=-8.9),4.7,-1),(wal.bij(x=-8.2),3.9,1),(wal.bij(x=-3.6),4.65,-1),(wal.bij(x=-2.7),3.9,1),(wal.bij(x=2.3),4.65,-1),(wal.bij(x=11.6),3.9,1),(wal.bij(x=18.8),4.65,-1),(wal.bij(x=22.6),3.9,1)):
    x, d, a = wal.at(s,o)
    fiets(p,x,d,a+(0. if k > 0 else pi),rijder=r.choice(zomer))
for u,v,k in ((-8.4,.82,1),(-1.6,-.84,-1),(6.1,.82,1)):                    # on the bridge
    x, d, z = brug.point(u,v,dek(u)+.02)
    fiets(p,x,d,BT+(0. if k > 0 else pi),z,rijder=r.choice(zomer))
for s,o,k in ((ring.bij(x=-15.4),2.2,1),(ring.bij(x=-24.),2.4,-1),(ring.bij(x=13.4),2.1,1),(ring.bij(d=14.,vanaf=ring.bij(x=17.)),2.9,-1)):
    x, d, a = ring.at(s,o)
    fiets(p,x,d,a+(0. if k > 0 else pi),rijder=r.choice(zomer),k=1.5)
for i in range(9):
    fiets(p,*om(radians(64.+2.1*i),7.05),radians(64.+2.1*i)-pi/2+r.uniform(-.1,.1),k=1.4)
for x,d,a,k in ((8.,-34.9,-.62,None),(23.6,-38.4,3.1,None),(28.,-39.8,-.05,None)):
    auto(p,x,d,a)
x, d, z = brug.point(2.2,.3,dek(2.2)+.01)
auto(p,x,d,BT,'e9e6df',z)
for s,o,k in ((ring.bij(x=15.),2.1,1),(ring.bij(d=25.,vanaf=ring.bij(x=17.)),2.9,-1)):
    x, d, a = ring.at(s,o)
    auto(p,x,d,a+(0. if k > 0 else pi),k=1.2)
x, d, _ = steiger.point(1.1,-2.7)         # the angler
mens(p,x,d,grond(d)-.14,'5e7f63',.58,'5b4a35')
p.tube((x+.1,d,grond(d)+.24),(x-.9,d+1.9,grond(d)+.75),.013,'Mast',.006,n=4)
p.draw('Fietsers en auto’s',0,0,0)
wandel = []
for n,oever,s0,s1,o0,o1 in ((9,wal,wal.bij(x=1.2),W1-4.,1.5,2.),(5,wal,W0+3.,WB-3.,2.,3.1),(6,ring,ring.bij(x=-26.),ring.bij(x=-12.),1.8,2.7)):
    for _ in range(n):
        x, d, _a = oever.at(r.uniform(s0,s1),r.uniform(o0,o1))
        wandel.append((x,d,op(x,d,.02),r.choice((1,2,2,3))))
for x,d,n in ((-8.5,-1.3,2),(-8.4,.9,3),(-8.7,3.6,2),(-8.2,6.6,2),(-6.9,-1.6,2),(-9.4,-1.9,1),(*om(radians(60.),6.9),2),(*om(radians(84.),6.8),2),(*om(radians(112.),6.8),3),(*om(radians(128.),6.8),2),(-8.6,5.2,1),(14.5,-36.9,2),(19.6,-37.8,1),(8.7,-33.,1)):
    wandel.append((x,d,op(x,d,.03),n))
for a in (-128.,-88.,-52.,-22.,38.,68.,98.,128.):                          # on the walk along the drum
    wandel.append((*om(radians(a),4.05),1.2,2 if a%4 else 1))
for u,v in ((-5.2,-.8),(4.6,-.84),(9.,.8)):
    x, d, z = brug.point(u,v,dek(u))
    wandel.append((x,d,z,2))
strollers('Bezoekers',9,wandel,zomer,.55)


def parasol(p, x, d, m, s=.55, h=1.05):
    """A table with two guests under a parasol."""
    z = op(x,d,.03)
    p.vertical(x,d,z,z+h,.02,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h-.2,s),(z+h-.15,s),(z+h+.03,.03)],m,8,pi/8,caps=False)
    p.vertical(x,d,z+.27,z+.3,.2,'Wit',n=9)
    for t in (-1,1):
        mens(p,x+.32*t,d-.05*t,z+.2,r.choice(zomer),.55,None,True)


def meeuw(p, x, d, z, a, k=1.):
    """A gull on stretched wings."""
    q = Vak(p,x,d,z,a,k)
    q.tube((-.13,0,0),(.1,0,.015),.03,'Wit',.02,n=6)
    q.tube((.1,0,.015),(.15,0,.005),.014,'e0a13f',.004,n=4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.03,.02,.02),(.05,.2,.075),.1,.09,'Wit'),((.05,.2,.075),(-.06,.43,.05),.09,.02,'b9bfc6')):
            vorm = [(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)]
            q.face(vorm[::s],m)
            q.face([(u,v,w-.006) for u,v,w in vorm[::-s]],'Wit')


p = city_parts()
for i,(x,d) in enumerate(((-8.3,5.7),(-7.2,4.9),(-8.5,3.9))):
    parasol(p,x,d,('Zeil','Scheepsgroen')[i%2])
for x,d,z,a,k in ((-3.6,-13.,3.4,2.4,1.5),(-2.4,-12.2,4.1,2.7,1.4),(-10.6,-14.6,2.6,.3,1.5),(3.4,-20.6,3.2,2.1,1.6),(12.6,-5.6,3.6,.7,1.4),(-15.2,-31.,2.8,1.2,1.6),(-5.,-24.6,2.2,.4,1.6)):
    meeuw(p,x,d,z,a,k)
x, d, a = wal.at(wal.bij(x=-6.9),.35)                                     # a heron waits in the shallows
q = Vak(p,x,d,op(x,d),2.6,1.3)
for s in (-1,1):
    q.tube((0,s*.025,0),(-.02,s*.02,.26),.008,'c9a25a',n=4)
q.tube((-.16,0,.25),(.07,0,.34),.05,'9aa6b0',.045,n=7)
q.tube((.06,0,.34),(.05,0,.5),.022,'dfe3e6',.016,n=6)
q.tube((.05,0,.5),(.1,0,.56),.022,'dfe3e6',.022,n=6)
q.tube((.1,0,.56),(.25,0,.53),.012,'e0a13f',.003,n=5)
p.draw('Terras en vogels',0,0,0)


group('21  •  Licht')
p = city_parts()
for s in np.arange(W0+3.,W1,6.2):
    if abs(s-WB) > 2.:
        lantaarn(p,*wal.at(s,5.4)[:2],1.5,1.15)
for s in (*stappen(ring.bij(x=-27.),ring.bij(x=-13.),5.2),*stappen(ring.bij(x=12.4),ring.bij(d=40.,vanaf=ring.bij(x=17.)),6.6)):
    lantaarn(p,*ring.at(s,3.55)[:2],1.35,.9)
for x,d in ((-9.,-1.9),(-6.9,-.6),(-9.1,4.6),om(radians(62.),7.2),om(radians(101.),7.),om(radians(141.),7.),(-6.6,6.9)):
    lantaarn(p,x,d,1.25,1.)
for u in (-9.6,-1.2,9.4):
    for s in (-1,1):
        x, d, z = brug.point(u,s*(BW/2-.02),dek(u))
        lantaarn(p,x,d,1.25,.8 if s > 0 else 0.,z,'Brugwit')
for a in (6.5,12.,18.):
    lantaarn(p,*oprit.at(a,1.55)[:2],1.5,1.1)
x, d, _ = steiger.point(-1.6,-2.4)
lantaarn(p,x,d,1.1,.8,grond(d)-.14)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Cruquius • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for a in (-97.,-67.,-37.,-7.,23.,53.,83.):                                # floodlights on the walk
    (x,d), (X,D) = om(radians(a+15.),4.42), om(radians(a+15.),2.6)
    lamp('Schijnwerper',xyz(x,d,1.35),70.,.25,'ffd9a6',xyz(X,D,6.)).visible_glossy = False
for a in (-52.,-22.,8.,38.,68.):          # and on the string course, for the battlements
    (x,d), (X,D) = om(radians(a),4.3), om(radians(a),3.5)
    lamp('Schijnwerper',xyz(x,d,4.9),22.,.2,'ffd9a6',xyz(X,D,7.6)).visible_glossy = False
for (x,d,z),(X,D,Z),k in (((-9.2,6.2,.9),(-7.4,9.,3.),70.),((-6.4,4.6,.9),(-5.,7.2,6.),90.),((-7.4,-4.4,3.),(-4.6,-2.6,.2),60.)):
    lamp('Schijnwerper',xyz(x,d,z),k,.3,'ffd9a6',xyz(X,D,Z)).visible_glossy = False


# The ground and the water come last: the wakes are known now.
bodem()
erf.draw('Compacted gravel',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
water_leggen()
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.2)
