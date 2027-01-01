"""Halle (Saale) • Giebichenstein Castle on its porphyry cliff, seen from above the river at Kröllwitz.

The view looks south-east (144 degrees), up the Saale: north-east is on the left, south-west on the right. The
bridge of 1928 runs from Kröllwitz on the right to the foot of the castle, with the horse of Gerhard Marcks on its
town side and the cow on the other, both upstream. Behind the castle stand the five towers of the market. The Red
Tower is free, the Hausmann towers are the east end of the Market Church and the Blue Towers its west end. On the
right lie the wooded Peißnitz and the slabs of Halle-Neustadt, on the horizon the plain towards Merseburg.
"""
from functools import lru_cache
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 14., 205., 3.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, sunrise, sunset

NEAR, LEVEL, WASSER = 16.5, 1.25, -.75    # where the far town begins, its ground, and the river
MITTE, QUER = (.2,-9.8), -.767            # the main arch of the bridge, and its bearing towards Kröllwitz
BURG, AXE = (-1.3,2.6), .8                # the upper castle, and the bearing of its river front
lens, plots = bd.Lens(), Plots()


def glatt(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


def steps(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def achse(um, turn):
    """A function from local (u, v) to the ground, u along the bearing and v away from the front."""
    c, s = cos(turn), sin(turn)
    return lambda u, v=0.: (um[0]+u*c-v*s,um[1]+u*s+v*c)


bruecke, burg = achse(MITTE,QUER), achse(BURG,AXE)

# --- Lines on the map ----------------------------------------------------------------------------


class Lauf:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, runden=3):
        for _ in range(runden):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p = np.array(points,float)
        self.e = np.diff(self.p,axis=0)
        self.n = np.hypot(*self.e.T)
        self.s = np.concatenate(([0.],np.cumsum(self.n)))
        self.w = np.unwrap(np.arctan2(self.e[:,1],self.e[:,0]))
        self.length = float(self.s[-1])

    def at(self, s, o=0.):
        """The point (x, d) and the bearing at station s."""
        i = int(min(max(np.searchsorted(self.s,s)-1,0),len(self.n)-1))
        h = float(np.interp(s,.5*(self.s[1:]+self.s[:-1]),self.w))
        x, d = self.p[i]+self.e[i]*(s-self.s[i])/self.n[i]
        return float(x)+o*sin(h), float(d)-o*cos(h), h

    def nah(self, x, d):
        """Station and signed offset of the nearest point, for numbers or arrays."""
        a, b = np.asarray(x,float)[...,None]-self.p[:-1,0], np.asarray(d,float)[...,None]-self.p[:-1,1]
        t = np.clip((a*self.e[:,0]+b*self.e[:,1])/self.n**2,0.,1.)
        r = np.hypot(a-t*self.e[:,0],b-t*self.e[:,1])
        i = np.argmin(r,-1)[...,None]
        def pick(q):
            return np.take_along_axis(np.broadcast_to(q,r.shape),i,-1)[...,0]
        return pick(self.s[:-1]+t*self.n), np.where(pick(a*self.e[:,1]-b*self.e[:,0]) > 0,1.,-1.)*pick(r)


# The Saale from below the bridge upwards, and its western arm behind the Peißnitz.
SAALE = Lauf([(-13.,-84.),(-7.6,-56.),(-5.9,-43.),(-5.2,-33.),(-5.2,-25.5),(-5.,-19.),(-3.96,-14.12),MITTE,(4.36,-5.48),
              (7.3,-1.8),(9.,2.8),(10.6,6.4),(14.2,8.9),(20.,9.9),(28.,10.3),(46.,10.3)])
WILDE = Lauf([(7.4,-1.9),(10.4,-1.3),(14.5,-1.1),(20.,-1.5),(28.,-2.4),(46.,-4.4)])
S0 = float(SAALE.nah(*MITTE)[0])


def halb(m):
    """Half the width of the river, m metres above the bridge."""
    return np.interp(m,(-60.,-25.,-9.,0.,12.,22.,40.),(5.9,5.6,4.9,4.6,4.3,3.6,3.3))


def ufer(m, t, seite=-1):
    """A point t metres inland from the bank, m metres above the bridge. The castle's side is -1."""
    return SAALE.at(S0+m,seite*(float(halb(m))+t))


OSTEN = Lauf([bruecke(-11.),bruecke(-14.),bruecke(-18.,.4),bruecke(-24.,1.6),bruecke(-36.,4.6)])     # into the town
WESTEN = Lauf([bruecke(16.6),bruecke(21.),(20.,-28.6),(27.,-34.),(42.,-43.)])                       # Kröllwitzer Straße
GASSE = Lauf([(17.4,-26.4),(12.,-27.4),(8.6,-30.6),(7.4,-36.),(8.2,-43.),(11.,-52.),(14.,-66.)])    # past the church hill
TAL = Lauf([(15.9,-23.4),(17.6,-19.),(17.4,-13.),(18.6,-8.6),(24.,-6.8),(40.,-9.)])                 # Talstraße
KIRCHE, KREUZ = (14.4,-35.4), -.628                                                                  # St Peter, its choir in the north
HOF = 3.15                                # the court of the upper castle
kirche = achse(KIRCHE,KREUZ)
# Rocks of porphyry: the corners of their tops from the front leftwards round, and the height.
UMRISS = [(-5.7,-1.5),(-4.5,-2.9),(-2.3,-3.4),(.5,-3.15),(2.9,-3.5),(4.9,-2.7),(5.9,-.7),(5.2,1.5),(3.,2.7),(.2,3.),(-2.6,2.9),(-4.8,2.5),(-5.9,.5)]
FELSEN = [([burg(*p) for p in UMRISS],HOF),
          ([kirche(*p) for p in ((-2.2,-3.3),(-1.1,-4.),(1.2,-4.1),(2.5,-3.),(2.7,-.6),(2.3,1.7),(2.1,3.6),(.2,4.2),(-1.9,3.8),(-2.8,2.2),(-2.7,-.6))],3.05),
          ([bruecke(*p) for p in ((12.3,3.5),(14.,2.55),(16.4,2.7),(17.2,4.2),(16.5,5.8),(14.2,6.2),(12.4,5.4))],2.15),
          ([(-15.5,-35.),(-14.9,-32.),(-14.6,-28.6),(-14.9,-25.8),(-16.2,-23.6),(-18.6,-22.4),(-22.5,-23.),(-25.,-27.),(-24.6,-32.),(-20.,-37.),(-17.,-37.4)],3.4)]

town = bd.City('Altstadt',1118,near=NEAR,far=100.,top=.431,level=LEVEL-.03,turn=-.31,shrink=.4,cell=(9.6,7.9),storey=.45,pitch=.36,haze=(.04,.46))


FERN = np.arange(NEAR,24.,.5), np.array([town.base(q)-town.base(NEAR) for q in np.arange(NEAR,24.,.5)])


def treppe(u):
    """Height of the stairs from the bridge down to the river walk."""
    return 1.24-.34*np.clip(u+11.2,0.,3.5)


def boden(x, d):
    """Height of the ground without the rocks, for numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s, o = SAALE.nah(x,d)
    m, r = s-S0, WILDE.nah(x,d)[1]
    t = np.abs(o)-halb(m)
    nass = np.minimum(t,np.abs(r)-1.75)
    insel = (o > 0)&(r < 0)&(x > 8.)
    ost = (np.interp(m,(-50.,-30.,-16.,-7.,-2.,14.,20.,40.),(2.2,2.2,1.9,1.5,1.25,1.25,1.4,1.3))*glatt((t-2.2)/4.5)
           +.9*glatt((t-5.)/7.)*glatt((-m-9.)/8.))
    west = lerp(.06+1.15*glatt((t-10.)/3.2),.08+1.1*glatt((nass-4.2)/4.),glatt((m-1.)/4.))
    west = west+.9*glatt((t-15.)/9.)*glatt((-m-9.)/8.)
    z = np.where(insel,.12+.1*np.sin(.5*x+.4*d),np.where(o < 0,ost,west))
    for weg,h in ((OSTEN,LEVEL),(WESTEN,LEVEL)):
        z = lerp(z,h,glatt((2.7-np.abs(weg.nah(x,d)[1]))/1.4))
    u, v = (x-MITTE[0])*cos(QUER)+(d-MITTE[1])*sin(QUER), (d-MITTE[1])*cos(QUER)-(x-MITTE[0])*sin(QUER)
    z = lerp(z,np.minimum(z,treppe(u)-.16),glatt((1.5-np.abs(v+1.8))/.7)*((u > -11.)&(u < -6.5)))
    z = z+np.interp(d,FERN[0],FERN[1],left=0.)
    kai = ((o < 0)&(m > -26.))|((o > 0)&(m > 1.6)&~insel&(np.abs(r) > np.abs(t)))
    return -1.35+(z+1.35)*np.where(kai,glatt((nass-.3)/.4),glatt((nass+.9)/1.6))


def innen(x, d, rand):
    """Whether a point lies inside an outline."""
    drin = False
    for (a,b),(u,v) in zip(rand,rand[1:]+rand[:1]):
        if (b > d) != (v > d) and x < a+(u-a)*(d-b)/(v-b):
            drin = not drin
    return drin


@lru_cache(None)
def hoehe(x, d):
    """What a tree, a wall or a person stands on."""
    if d >= (20. if x > 1. else NEAR):
        return town.ground(x,d)
    for rand,oben in FELSEN:
        if innen(x,d,rand):
            return oben
    return float(boden(x,d))


# --- Materials --------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Putz creme','f1e3c4','d5c19b'), ('Putz gelb','ebcf8d','cbab64'), ('Putz ocker','dbb277','b68c52'), ('Putz rosa','ddb1a0','bb8a78'),
        ('Putz grau','cfcbc1','aba79d'), ('Putz weiß','f3eee2','d7d0c2'), ('Putz grün','c2ccb1','9da98a'), ('Putz lachs','dba085','b4775f'),
        ('Zierputz','f5eddc','dacdb6'), ('Beton','cdc3b1','a79d8b'), ('Beton hell','ddd5c5','bbb1a0'), ('Kunststein','c9bca6','9c8f7b')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Porphyrmauer','b49c8a','7b665b'), ('Porphyrmauer grau','aba093','776d64'), ('Porphyrmauer rot','ab7663','7b4f43'),
                        ('Sandstein','d8c8a8','b19f7f'), ('Kaistein','a99c90','7c7068'), ('Kaistein hell','cbc0b0','a19584')):
    city_bond(surface(name,tone,.84,texture=(shade,(2.1,2.3,2.8),.022)),True)
for name,tone,shade in (('Klinker','a9563c','773726'), ('Klinker gelb','cfa565','a37d47'), ('Backstein','b5654a','85452f')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.3),.012)))
for name,tone,shade in (('Dachziegel','b5573a','80402c'), ('Dachziegel alt','985241','693a2f'), ('Dachziegel hell','c66c49','964c35'),
                        ('Schiefer','5a6471','3b444f'), ('Schiefer hell','747d88','535c67')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Kupfer','79ab98','4f7f6f'), ('Zink','8f979d','68707a')):
    surface(name,tone,.46,.25,(shade,(1.1,1.1,1.6),.006))
surface('Asphalt','6d6b6c',.9,texture=('59575a',(2.2,2.2,2.2),.006))
surface('Kies','d3bf9b',.92,texture=('b09b75',(2.6,2.6,2.6),.012))
city_paving(surface('Pflaster','bcae9e',.86,texture=('9b8e7e',(2.4,2.4,2.4),.008)),.5,.34,.4)
city_paving(surface('Gehsteig','c9bfae',.86,texture=('a69c8b',(2.6,2.6,2.6),.008)),.44,.32,QUER)
surface('Eisen','3c4347',.42,.5)
surface('Gold','efb94e',.26,.75)
surface('Holz','8b6446',.7,texture=('64452f',(3.,3.,8.),.01))
surface('Fachwerk','5a4133',.7,texture=('3c2a21',(4.,4.,.8),.01))
surface('Laden grün','47705a',.6)
surface('Tram rot','c23a30',.34)
surface('Tram weiß','f3efe6',.36)


def bewachsen(name, tone, shade, moos, gras, von=.93, bis=1.12, ufer=None, bump=.09, scale=(1.7,1.7,3.4)):
    """Stone or earth on steep faces and turf wherever something can root. ufer adds a strand above the water.
    The vertex attribute Kluft darkens the fissures of a rock."""
    g = bd._Graph(surface(name,tone,.9,texture=(shade,scale,bump)))
    out = g.bs.inputs['Base Color'].links[0].from_socket
    rausch, geo = g.noise(1.9,4.), g.node('NewGeometry').outputs
    steil = g.node('SeparateXYZ',geo['Normal']).outputs[2]
    share = g.node('MapRange',g.math('MULTIPLY_ADD',rausch,.7,steil),von,bis,0.,1.).outputs[0]
    turf = g.blend(g.node('MapRange',rausch,.36,.64,0.,1.).outputs[0],color(moos),color(gras))
    if ufer:
        z = g.math('MULTIPLY_ADD',rausch,.5,g.node('SeparateXYZ',geo['Position']).outputs[2])
        out = g.blend(share,out,turf)
        out = g.blend(g.node('MapRange',z,-.42,-.12,1.,0.).outputs[0],out,color(ufer))
    else:
        fleck = g.node('MapRange',g.noise(.84,3.,(1.,1.,.8)),.42,.62,0.,.72).outputs[0]
        out = g.blend(fleck,out,color('877c70'))                       # weathered grey over the red
        out = g.blend(g.math('MULTIPLY',g.node('Attribute',attribute_name='Kluft').outputs['Fac'],.92),out,color('3e2926'))
        out = g.blend(share,out,turf)
    g.set(g.bs.inputs['Base Color'],out)


bewachsen('Porphyr','945e4a','553a38','394724','738238',.79,1.08,bump=.124,scale=(3.,3.,5.3))
bewachsen('Saalewiese','8c9a5c','6a7a40','668239','93ac55',.4,.9,'b9a37c',.02,(1.1,1.1,1.1))


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


def decke(name, X, D, Z, keep, m, **felder):
    """A height field over a grid, without the cells that keep leaves out. felder become vertex attributes."""
    n = X.shape[1]
    idx = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i,j in zip(*np.nonzero(keep))]
    used = np.unique(idx)
    neu = dict(zip(used.tolist(),range(len(used))))
    x, d, z = (q.ravel()[used].tolist() for q in (X,D,Z))
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],[tuple(neu[k] for k in q) for q in idx],m,True)
    for label,werte in felder.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set(
            'value',np.broadcast_to(werte,X.shape).astype(np.float32).ravel()[used])
    return ob


def ecken(q, how=np.maximum):
    """The highest (or lowest) corner of every cell of a grid."""
    return how(how(q[:-1,:-1],q[1:,:-1]),how(q[1:,1:],q[:-1,1:]))


def band(name, linie, s0, s1, quer, m, step=.8):
    """A strip along a line. quer lists (offset, height), either of them a number or a function of the station."""
    ss, vs = steps(s0,s1,step), []
    for s in ss:
        for o,z in quer:
            x, d, _ = linie.at(s,o(s) if callable(o) else o)
            vs.append(xyz(x,d,z(x,d) if callable(z) else z))
    n = len(quer)
    return mesh(name,vs,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(ss)-1) for j in range(n-1)],m,True)


def auf(h):
    return lambda x, d: hoehe(x,d)+h

# --- The ground and the river ----------------------------------------------------------------------------

group('10  •  Gelände und Saale')
X, D = np.meshgrid(np.arange(-34.,34.01,.5),np.concatenate((np.arange(-76.,-57.9,.9),np.arange(-57.5,20.6,.5))),indexing='ij')
Z = boden(X,D)
breit = np.vectorize(lens.reach)(D)+4.
# Slip the far bank beneath the irregular edge of the Altstadt. A half-cell
# overlap leaves daylight along the tramway when the terrain is simplified.
Z -= .12*glatt((D-NEAR-1.75)/1.25)*(X < 1.)
decke('Continuous park',X,D,Z,(ecken(Z) > -1.1)&(ecken(np.abs(X)-breit,np.minimum) < 0.)&((ecken(D) <= NEAR+3.)|(ecken(X) > 1.)),'Saalewiese')
vorsprung = []                                        # places on the ledges where a shrub can root
efeu = []


def klippe(rand, oben, steil=lambda p, q: .9, seed=3, takt=.17):
    """A crag of porphyry below an outline: upright blocks between joints, with ledges. steil is the width of the fall."""
    kreis = rand+rand[:1]
    ps = [(lerp(a,u,t),lerp(b,v,t)) for (a,b),(u,v) in zip(kreis,kreis[1:]) for t in steps(0.,1.,takt/hypot(u-a,v-b))[:-1]]
    n, ns = len(ps), []
    for i in range(n):
        (a,b),(u,v) = ps[i-6],ps[(i+6)%n]
        ns.append(((v-b)/hypot(u-a,v-b),(a-u)/hypot(u-a,v-b)))
    tief = min(float(boden(*p)) for p in ps)-.3
    reihen = max(8,round((oben-tief)/.17))
    S, T = np.meshgrid(np.arange(n)*takt,np.linspace(0.,1.,reihen),indexing='ij')
    H, ring = T*(oben-tief), n*takt
    def naht(f):                                    # the noise meets itself where the outline closes
        k = glatt((S-ring+3.)/3.)
        return f(S)*(1-k)+f(S-ring)*k
    bauch, stufe = naht(lambda s: bd._fractal(s*.45,H*.33,seed+4,2)), naht(lambda s: bd._noise(s*.3,0.*H,seed+6))
    aus_, kluft = .5*bauch, np.zeros(S.shape)
    for breite,hoch,tiefe,k in ((.86,.72,.42,1),(.4,.33,.15,2)):
        z = (H+.2*naht(lambda s: bd._noise(s*.8,0.*H,seed+k)))/hoch
        zeile_ = np.floor(z)
        spalten = round(ring/breite)
        x = (S+breite*(.5*(zeile_%2)+.3*bd._hash(zeile_,3.,seed+k)[0]))/ring*spalten
        block = np.floor(x)
        aus_ = aus_+tiefe*(bd._hash(block%spalten,zeile_,seed+k)[1]-.5)
        fuge = np.minimum(np.minimum(x-block,block+1-x)*breite,1.4*np.minimum(z-zeile_,zeile_+1-z)*hoch)
        kluft = np.maximum(kluft,(1.2-.35*k)*np.clip(1.-fuge/.1,0.,1.))
    wirr, vs = np.random.default_rng(seed).uniform(-.03,.03,(n,reihen,3)), []
    fest = np.minimum(1.,4.*T)
    aus_ = np.maximum(aus_-.12*kluft,-.34)
    for i,((x,d),(p,q)) in enumerate(zip(ps,ns)):
        weit = steil(p,q)
        fuss = float(boden(x+p*(weit+.3),d+q*(weit+.3)))-.3
        for j in range(reihen):
            t, f = T[i,j], fest[i,j]
            aus = weit*(.2*t+.8*t**1.7)+f*aus_[i,j]+sum(.17*glatt((t-k-.2*stufe[i,j])/.04) for k in (.26,.55,.8))-.24*t
            e = f*wirr[i,j]
            vs.append(xyz(x+p*aus+e[0],d+q*aus+e[1],lerp(oben-.02,fuss,t)+e[2]))
            if j in (reihen*3//10,reihen*6//10) and bauch[i,j] > .02 and i%4 == 0 and q*aus < .4:
                vorsprung.append((x+p*aus,d+q*aus,lerp(oben,fuss,t)))
        # Use the actual joints in the river-facing cliff. Follow each
        # shelf outwards as the ivy hangs down from the lip of the crag.
        if seed==3 and q < .4 and i%2==0 and sin(i*.19)+.73*cos(i*.49)+.43*sin(i*.88) > -.19:
            start = 0 if i%10 else reihen//3
            length = 3+round(3.73*(1+sin(i*.317))+.96*cos(i*.97))
            sprigs = [vs[i*reihen+j]+xyz(p,q,0)*.079 for j in range(start,min(start+length,reihen-2))]
            efeu.append((x,d,oben,sprigs))
    ob = mesh('Castle hill',vs,[(i*reihen+j+1,(i+1)%n*reihen+j+1,(i+1)%n*reihen+j,i*reihen+j) for i in range(n) for j in range(reihen-1)],'Porphyr')
    ob.data.attributes.new(name='Kluft',type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(fest*kluft,0.,1.).astype(np.float32).ravel())
    mx, md = sum(x for x,_ in ps)/n, sum(d for _,d in ps)/n
    vs = [xyz(mx+(x-mx)*k,md+(d-md)*k,oben-.02+.1*(1-k)) for k in (1.,.8,.55,.28) for x,d in ps]+[xyz(mx,md,oben+.08)]
    fs = [(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(3) for i in range(n)]+[(3*n+i,3*n+(i+1)%n,4*n) for i in range(n)]
    mesh('Castle slopes and paving',vs,fs,'Saalewiese',True)


klippe(*FELSEN[0],lambda p, q: lerp(.7,1.15,.5+.5*np.clip(1.4*(p*sin(AXE)-q*cos(AXE)),-1.,1.)),3)     # wider towards the river
klippe(*FELSEN[1],lambda p, q: 1.5 if q > .2 else 1.,31,.24)
klippe(*FELSEN[2],lambda p, q: .6,47,.24)
klippe(*FELSEN[3],lambda p, q: .7,59,.22)

# Boats under way: x, d, heading, length, width and the strength of the wake.
FAHRT = [(-3.1,-20.6,-2.02,4.7,1.,1.),(-7.5,-32.4,1.6,3.9,.22,.5),(8.7,.6,1.1,1.5,.3,.35),(-2.9,-39.6,1.42,1.5,.3,.35),(-8.4,-44.8,1.7,1.6,.3,.35)]


def saale():
    """The river: slow swells, foam behind the boats and the light of the low sun."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .1
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('234a4a'),color('5b8785')
    def feld(label):
        return g.node('Attribute',attribute_name=label).outputs['Fac']
    def korn(scale, low, high):
        return g.node('MapRange',g.noise(1.,2.6,scale),low,high,0.,1.).outputs[0]
    ruhe = dict.fromkeys(('day','night','dawn','evening','dusk'),0.)
    glanz = g.math('ADD',g.math('MULTIPLY',feld('Abend'),g.daily({**ruhe,'evening':1.25,'dusk':.16})),
                   g.math('MULTIPLY',feld('Morgen'),g.daily({**ruhe,'dawn':.8})))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',glanz,korn((2.4,2.4,1.),.5,.67)))
    g.bs.inputs['Emission Color'].default_value = color('ffc98a')
    out = g.nt.nodes['Material Output'].inputs['Surface']
    schaum = g.node('BsdfDiffuse',color('eef5f2')).outputs[0]
    g.set(out,g.node('MixShader',g.math('MULTIPLY',feld('Schaum'),korn((5.2,5.2,1.),.2,.6)),out.links[0].from_socket,schaum).outputs[0])

    X, D = np.meshgrid(np.arange(-30.,31.,.36),np.concatenate((np.arange(-70.,-56.,.7),np.arange(-56.,17.2,.36))),indexing='ij')
    s, o = SAALE.nah(X,D)
    nass = np.minimum(np.abs(o)-halb(s-S0),np.abs(WILDE.nah(X,D)[1])-1.75)
    schaum = np.zeros(X.shape)
    for a,b,w,l,q,kraft in FAHRT:
        u, v = (X-a)*cos(w)+(D-b)*sin(w), np.abs((D-b)*cos(w)-(X-a)*sin(w))
        k = np.maximum(0.,-u-.42*l)
        rand = np.exp(-((v-.5*q-.18*np.maximum(0.,.45*l-u))/(.08+.03*k))**2)*(u < .48*l)*np.exp(-np.maximum(0.,.45*l-u)/(1.1*l))
        schaum = np.maximum(schaum,kraft*np.maximum(.8*rand,np.exp(-(v/(.45*q+.05*k))**2)*(u < -.42*l)*np.exp(-k/(.8*l+.6))))
    fern = X*lens.scale(0.)*distance/(distance+D*cos(tilt))
    licht = {label:np.exp(-((fern-ort)/1.7)**2)*np.clip((D+30.)/24.,0.,1.) for label,ort in (('Abend',sunset),('Morgen',sunrise))}
    Z = WASSER+.011*np.sin(1.7*X-2.3*D+np.sin(.8*X))+.005*np.sin(3.9*X+3.1*D)+.02*schaum
    decke('Saale',X,D,Z,(ecken(nass,np.minimum) < .4)&(ecken(np.abs(X)-np.vectorize(lens.reach)(D),np.minimum) < 4.),'Fjord',
          Schaum=np.clip(schaum,0.,1.),**licht)


saale()

# The quays: the Riveufer at the foot of the castle, and the terrace of the inn across the river.
kante = lambda t, seite=-1: lambda s: seite*(float(halb(s-S0))+t)
OBEN = S0+46.
for a,e,o in ((S0-26.,OBEN,-1),(S0+2.2,S0+8.6,1)):
    quer = [(kante(0.,o),-1.3),(kante(0.,o),.05),(kante(-.04,o),.05),(kante(-.04,o),.13),(kante(.3,o),.13),(kante(.3,o),.04)]
    band('Kaimauer',SAALE,a,e,quer if o > 0 else quer[::-1],'Kaistein')
band('Road bed',SAALE,S0-26.,OBEN,[(kante(2.35),.0),(kante(2.3),.06),(kante(.29),.06)],'Pflaster')
band('Towpath',SAALE,S0-68.,S0-25.6,[(kante(2.7),auf(-.06)),(kante(2.6),auf(.05)),(kante(1.7),auf(.05)),(kante(1.6),auf(-.06))],'Kies')
band('Road bed',SAALE,S0+2.2,S0+8.6,[(kante(.29,1),.06),(kante(3.6,1),.07),(kante(3.7,1),.0)],'Kies')
band('Towpath',SAALE,S0-68.,S0+2.6,[(kante(2.4,1),auf(-.06)),(kante(2.5,1),auf(.05)),(kante(3.3,1),auf(.05)),(kante(3.4,1),auf(-.06))],'Kies')


def strasse(linie, s0, s1, w=1.2, gleise=True, weg=.42):
    """A street with raised pavements. Trams run in the middle."""
    band('Road bed',linie,s0,s1,[(-w-.1,auf(-.06)),(-w,auf(.075)),(-w+weg,auf(.075)),(-w+weg,auf(.035))],'Gehsteig')
    band('Road bed',linie,s0,s1,[(w-weg,auf(.035)),(w-weg,auf(.075)),(w,auf(.075)),(w+.1,auf(-.06))],'Gehsteig')
    band('Road bed',linie,s0,s1,[(-w+weg,auf(.036)),(w-weg,auf(.036))],'Asphalt')
    for o in (-.55,-.23,.23,.55) if gleise else ():
        band('Gleise',linie,s0,s1,[(o-.014,auf(.046)),(o+.014,auf(.046))],'Zink',1.6)


strasse(OSTEN,.28,OSTEN.length)
strasse(WESTEN,1.72,WESTEN.length)
strasse(TAL,0.,TAL.length,.85,False,.26)
band('Service lane',GASSE,0.,GASSE.length,[(-.62,auf(-.05)),(-.56,auf(.045)),(.56,auf(.045)),(.62,auf(-.05))],'Pflaster')

# --- The bridge -------------------------------------------------------------------------------------------

group('11  •  Giebichensteinbrücke')
FAHRBAHN, HALB = 1.25, 1.25
b = city_parts()
B = Plot(b,*MITTE,0.,QUER)                     # u runs towards Kröllwitz, the front looks downstream
for u0,u1,kaempfer in ((-10.,-6.,.32),(-5.,5.,-.16),(6.,11.5,.18),(12.5,17.5,.3)):
    c, l, h = (u0+u1)/2, (u1-u0)/2, .94-kaempfer
    r = (l*l+h*h)/(2*h)
    kurve = [(u,.94-r+sqrt(r*r-(u-c)**2)) for u in steps(u0,u1,.42)]
    for (u,z),(w,y) in zip(kurve,kurve[1:]):
        B.face([(u,-HALB,z),(w,-HALB,y),(w,-HALB,FAHRBAHN),(u,-HALB,FAHRBAHN)],'Beton')
        B.face([(w,HALB,y),(u,HALB,z),(u,HALB,FAHRBAHN),(w,HALB,FAHRBAHN)],'Beton')
        B.face([(u,-HALB,z),(u,HALB,z),(w,HALB,y),(w,-HALB,y)],'Beton')
        B.face([(u,-HALB-.06,z),(w,-HALB-.06,y),(w,-HALB-.06,y+.15),(u,-HALB-.06,z+.15)],'Beton hell')   # the ring
        B.face([(u,-HALB-.06,z+.15),(w,-HALB-.06,y+.15),(w,-HALB,y+.15),(u,-HALB,z+.15)],'Beton hell')
        B.face([(u,-HALB,z),(w,-HALB,y),(w,-HALB-.06,y),(u,-HALB-.06,z)][::-1],'Beton hell')
for u,im_fluss in ((-5.5,True),(5.5,True),(12.,False)):
    B.block(u,0,-.1,1.,2*HALB-.004,2.7,'Beton')
    if im_fluss:
        for s in (-1,1):                          # cutwaters, the larger ones upstream against the ice
            v, w, z = HALB, .5, (.42 if s < 0 else .72)
            plan = [(u-w,s*v),(u+w,s*v),(u+w,s*(v+.5+.7*(s > 0))),(u,s*(v+1.+1.*(s > 0))),(u-w,s*(v+.5+.7*(s > 0)))]
            plan = plan if s > 0 else plan[::-1]
            rings(B,[[(u+(a-u)*k,c,y) for a,c in plan] for y,k in ((-1.4,1.12),(z-.12,1.),(z-.12,1.08),(z,1.08))],'Beton hell')
B.block(-10.6,0,.2,1.24,2*HALB,2.1,'Beton')
B.block(18.,0,.2,1.04,2*HALB,2.1,'Beton')
B.block(3.5,0,FAHRBAHN-.02,29.6,2*HALB+.16,.05,'Beton hell')
B.block(3.5,0,FAHRBAHN+.02,29.6,1.62,.032,'Asphalt')
for s in (-1,1):
    B.block(3.5,s*(HALB-.21),FAHRBAHN+.035,29.6,.44,.08,'Gehsteig')
    B.block(3.5,s*(HALB+.02),FAHRBAHN+.13,29.6,.1,.24,'Beton')
    B.block(3.5,s*(HALB+.02),FAHRBAHN+.265,29.6,.16,.04,'Beton hell')
    for u in steps(-11.,18.,2.9):
        B.block(u,s*(HALB+.02),FAHRBAHN+.16,.2,.18,.32,'Beton hell')
    for o in (.23,.55):
        B.block(3.5,s*o,FAHRBAHN+.041,29.6,.028,.012,'Zink')
b.draw('Giebichensteinbrücke',0,0,0)


def leib(q, schnitte, m, n=10):
    """A body lofted along u through ellipses (u, height of the middle, half width, half height)."""
    rings(q,[[(u,y*cos(tau*i/n),z+h*sin(tau*i/n)) for i in range(n)] for u,z,y,h in schnitte],m)


b = city_parts()
for u,s in ((-5.5,-1),(5.5,1)):
    B = Plot(b,*bruecke(u,2.42),.7,QUER)
    B.block(0,0,.1,1.72,.72,.24,'Beton hell')
    q, m = Plot(B,0,0,.21,pi if s < 0 else 0.,1.04), 'Kunststein'
    if s < 0:                                     # the horse, its head towards the town
        leib(q,[(-.66,.93,.05,.08),(-.6,.93,.15,.2),(-.42,.93,.22,.27),(-.1,.88,.22,.25),(.2,.88,.22,.27),(.42,.93,.19,.27),(.54,.98,.1,.16)],m)
        for a,c,r,t in (((.34,0,1.),(.7,0,1.42),.23,.13),((.62,0,1.47),(.98,0,1.24),.125,.075),((-.62,0,1.02),(-.76,0,.42),.07,.04)):
            q.tube(a,c,r,m,t,8)
        for v in (-.06,.06):
            q.tube((.62,v,1.53),(.61,v*1.2,1.625),.032,m,.012,5)
        q.tube((.3,0,1.2),(.6,0,1.58),.05,m,.04,5)
        beine = ((-.46,.13,-.06),(-.36,-.13,.05),(.34,.12,.04),(.44,-.12,-.03))
    else:                                         # the cow, looking out to the country
        leib(q,[(-.76,.9,.06,.1),(-.7,.9,.17,.22),(-.5,.86,.27,.28),(-.1,.79,.3,.31),(.25,.81,.27,.3),(.48,.86,.2,.27),(.6,.88,.11,.17)],m)
        for a,c,r,t in (((.44,0,.92),(.8,0,1.08),.2,.14),((.74,0,1.12),(1.08,0,.86),.14,.09),((-.74,0,.98),(-.82,0,.36),.045,.03)):
            q.tube(a,c,r,m,t,8)
        for v in (-1,1):
            q.tube((.76,.09*v,1.2),(.82,.24*v,1.27),.03,m,.022,5)
            q.tube((.82,.24*v,1.27),(.9,.22*v,1.42),.022,m,.006,5)
            q.tube((.72,.12*v,1.14),(.68,.27*v,1.1),.045,m,.015,5)
        leib(q,[(-.42,.56,.03,.03),(-.3,.53,.13,.1),(-.14,.58,.05,.04)],m,8)
        beine = ((-.56,.15,-.05),(-.44,-.15,.05),(.3,.14,.03),(.42,-.14,-.03))
    for x,v,lauf in beine:
        q.tube((x,v,.84),(x+lauf,v,.4),.1,m,.06,7)
        q.tube((x+lauf,v,.42),(x+1.4*lauf,v,.05),.055,m,.05,7)
        q.block(x+1.4*lauf+.02,v,.04,.15,.12,.09,m)
b.draw('Pferd und Kuh',0,0,0)

# --- The upper castle ----------------------------------------------------------------------------------------

group('12  •  Oberburg')
bau = Random(961)


def mauerzug(p, a, b, z, hoch, fenster=(), m='Porphyrmauer', dick=.28, schroff=.16, tief=.5):
    """A wall between two points of the castle, its outer face to the right of the way. hoch is the height at both ends.
    fenster lists openings that show what lies behind: (place, width, sill, head, pointed)."""
    (x,d), (e,g) = burg(*a), burg(*b)
    L, q = hypot(e-x,g-d), Plot(p,x,d,z,atan2(g-d,e-x))
    us = {round(u,3) for u in steps(0.,L,.34)}
    for c,w,*_ in fenster:
        us = {u for u in us if not c-w/2-.05 < u < c+w/2+.05}|{round(c+w*(i/8-.5),3) for i in range(9)}
    us = sorted(us)
    krone = [lerp(*hoch,u/L)+(bau.uniform(-1,1)*schroff if 0 < i < len(us)-1 else 0.) for i,u in enumerate(us)]
    def kopf(u):
        """The opening above a place on the wall: its sill and its arch."""
        for c,w,s,k,spitz in fenster:
            t = abs(u-c)/(w/2)
            if t < 1.001:
                return s, k-(.62*w*(t**1.7) if spitz else .5*w*(1-sqrt(max(0.,1-t*t))))
    for i,(u,w) in enumerate(zip(us,us[1:])):
        loch, h, k = kopf((u+w)/2), krone[i], krone[i+1]
        stuecke = [(-tief,-tief,h,k)] if not loch else [(-tief,-tief,loch[0],loch[0]),(kopf(u)[1],kopf(w)[1],h,k)]
        for zu,zw,hu,hw in stuecke:
            q.face([(u,0,zu),(w,0,zw),(w,0,hw),(u,0,hu)],m)
            q.face([(w,dick,zw),(u,dick,zu),(u,dick,hu),(w,dick,hw)],m)
        q.face([(u,0,h),(w,0,k),(w,dick,k),(u,dick,h)],'Porphyrmauer grau')
        if loch:
            q.face([(u,0,loch[0]),(w,0,loch[0]),(w,dick,loch[0]),(u,dick,loch[0])],'Sandstein')
            q.face([(u,0,kopf(u)[1]),(u,dick,kopf(u)[1]),(w,dick,kopf(w)[1]),(w,0,kopf(w)[1])],'Sandstein')
    for u,s in ((0.,1),(L,-1)):
        h = krone[0 if s > 0 else -1]
        q.face([(u,0,-tief),(u,0,h),(u,dick,h),(u,dick,-tief)][::s],m)
    for c,w,s,k,spitz in fenster:
        for t in (-1,1):
            u = c+t*w/2
            q.face([(u,0,s),(u,dick,s),(u,dick,kopf(u)[1]),(u,0,kopf(u)[1])][::t],'Sandstein')
            q.block(u+t*.05,-.02,(s+kopf(u)[1])/2,.1,.05,kopf(u)[1]-s+.02,'Sandstein')
        q.block(c,-.03,s-.03,w+.26,.09,.07,'Sandstein')
        rand = [c+w*(i/8-.5) for i in range(9)]
        for u,v in zip(rand,rand[1:]):
            a_, b_ = kopf(u)[1], kopf(v)[1]
            q.face([(u,-.045,a_),(v,-.045,b_),(v,-.045,b_+.11),(u,-.045,a_+.11)],'Sandstein')
    return q


def scharte(f, u, y, z, h=.34, w=.05):
    f.block(u,y-.01,z+h/2,w+.12,.03,h+.12,'Sandstein')
    f.block(u,y-.02,z+h/2,w,.03,h,'reveal')


RING = [(u*(1-.2/abs(u)) if abs(u) > 1. else u,v*(1-.24/abs(v)) if abs(v) > 1. else v) for u,v in UMRISS]     # a step inside the edge
b = city_parts()
BOGEN, SPITZ = (.46,.5,1.24,False), (.44,.5,1.32,True)
zuege = ((12,(1.,1.05),()),(0,(1.05,1.15),()),(1,(1.15,1.5),()),
         (2,(2.,2.15),((.62,*SPITZ),(1.4,*SPITZ),(2.18,*SPITZ))),(3,(2.1,1.7),((.55,*BOGEN),(1.32,*BOGEN))),
         (4,(1.55,1.2),((.8,*BOGEN),)),(5,(1.15,.95),()),(6,(.9,.85),()),(7,(.8,1.),()),(8,(1.,1.1),()),(9,(1.05,1.),()),(10,(1.,1.1),()),(11,(1.,1.),()))
for i,hoch,offen in zuege:
    q = mauerzug(b,RING[i],RING[(i+1)%13],HOF,hoch,offen,'Porphyrmauer')
    if not offen and q.faces():
        L = hypot(RING[(i+1)%13][0]-RING[i][0],RING[(i+1)%13][1]-RING[i][1])
        for u in steps(.45,L-.45,.95):
            scharte(q,u,0.,.34)
b.draw('Ringmauer',0,0,0)

# What is left inside: the palas, the keep and the chapel, knee-high.
b = city_parts()
q = Plot(b,*burg(0.,0.),HOF+.05,AXE)
for u0,v0,u1,v1,h in ((-1.9,-1.7,3.6,-1.7,.32),(3.6,-1.7,3.6,-.4,.26),(-1.9,-.4,3.6,-.4,.24),(-1.9,-1.7,-1.9,-.4,.34),(.9,-1.7,.9,-.4,.2),
                      (3.1,.5,4.6,.5,.42),(3.1,1.8,4.6,1.8,.34),(3.1,.5,3.1,1.8,.36),(4.6,.5,4.6,1.8,.3),(-2.4,.9,-.4,.9,.24),(-2.4,1.9,-.4,1.9,.22),(-.4,.9,-.4,1.9,.2)):
    q.block((u0+u1)/2,(v0+v1)/2,h/2-.05,abs(u1-u0)+.2,abs(v1-v0)+.2,h+.1,'Porphyrmauer grau')
b.draw('Grundmauern',0,0,0)


def zelt(p, x, d, z, w, h, m, l=None, ueber=.14, first=.02, knick=.1):
    """A steep pyramid or hipped roof with a slight flare at the eaves."""
    a, b_ = w/2+ueber, (l or w)/2+ueber
    r, t = max(.02,a-b_)+first, max(.02,b_-a)+first
    p.block(x,d,z-.035,2*a-.04,2*b_-.04,.07,'Zierputz')
    rings(p,[[(x-u,d-v,c),(x+u,d-v,c),(x+u,d+v,c),(x-u,d+v,c)] for u,v,c in
             ((a,b_,z),(a,b_,z+.03),(lerp(a,r,.2),lerp(b_,t,.2),z+.2*h-knick),(r,t,z+h))],m)


def glasfeld(f, u, y, z, w, h, glas, rahmen='Sandstein', k=.045, kreuz=True):
    """A window with its frame, flush on a wall."""
    f.face([(u+a*(w/2+k),y-.014,z+c) for a,c in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],rahmen)
    f.face([(u+a*w/2,y-.024,z+c) for a,c in ((-1,0),(1,0),(1,h),(-1,h))],glas)
    if kreuz:
        g = .011
        f.face([(u-g,y-.031,z),(u+g,y-.031,z),(u+g,y-.031,z+h),(u-g,y-.031,z+h)],rahmen)
        f.face([(u-w/2,y-.033,z+.62*h-g),(u+w/2,y-.033,z+.62*h-g),(u+w/2,y-.033,z+.62*h+g),(u-w/2,y-.033,z+.62*h+g)],rahmen)


b = city_parts()
TURM, TW, TH = (-4.45,1.35), 2.1, 4.
DH = 2.4                                               # the height of its roof
q = Plot(b,*burg(*TURM),0.,AXE)
q.block(0,0,(1.1+HOF+TH)/2,TW,TW,HOF+TH-1.1,'Porphyrmauer')
q.block(0,0,(1.1+HOF)/2-.1,TW+.16,TW+.16,HOF-1.1+.2,'Porphyrmauer grau')
for z,k in ((HOF+1.5,.08),(HOF+2.72,.08),(HOF+TH-.06,.16)):
    q.block(0,0,z,TW+k,TW+k,.09,'Sandstein')
for k in range(4):
    f = Plot(q,0,0,0,k*pi/2)
    if not f.faces():
        continue
    for i in range(int((HOF+TH-1.3)/.26)):           # quoins
        for t in (-1,1):
            f.block(t*(TW/2-(.13 if i%2 else .09)),-TW/2-.006,1.36+.26*i,(.26 if i%2 else .18),.03,.2,'Sandstein')
    for u,z,w,h,glas in ((-.45,2.95,.374,.55,'amber'),(.45,2.95,.374,.55,'honey'),
                         (.1,1.78,.34,.56,'smoke'),(-.2 if k else .32,.55,.26,.5,'curtain')):
        glasfeld(f,u,-TW/2,HOF+z,w,h,glas,'Holz')
        f.block(u,-TW/2-.05,HOF+z-.03,w+.2,.158,.069,'Sandstein')
        f.block(u,-TW/2-.033,HOF+z+h+.061,w+.18,.087,.086,'Sandstein')
        for s in (-1,1):
            f.block(u+s*(w/2+.058),-TW/2-.037,HOF+z+h/2,.066,.091,h+.02,'Sandstein')
zelt(q,0,0,HOF+TH+.02,TW,DH,'Dachziegel',ueber=.17,first=.05,knick=.12)
for k in range(4):
    f = Plot(q,0,0,0,k*pi/2)
    if f.faces():                                    # a dormer in every slope
        z = HOF+TH+.36
        f.block(0,-.72,z+.12,.32,.5,.34,'Zierputz')
        f.face([(-.1,-.98,z),(.1,-.98,z),(.1,-.98,z+.22),(-.1,-.98,z+.22)],'smoke')
        f.face([(-.23,-1.04,z+.26),(.23,-1.04,z+.26),(0,-.5,z+.56)],'Dachziegel')
        f.face([(-.23,-1.04,z+.26),(0,-.5,z+.56),(-.23,-.4,z+.26)],'Dachziegel')
        f.face([(.23,-1.04,z+.26),(.23,-.4,z+.26),(0,-.5,z+.56)],'Dachziegel')
lathe(q,0,0,[(HOF+TH+DH+z,r) for z,r in ((-.07,.09),(.09,.05),(.19,.085),(.27,.03),(.7,.012))],'Gold',8)
b.draw('Torturm',0,0,0)
mast = burg(3.9,-2.1)
b = city_parts()
b.vertical(*mast,HOF,HOF+3.1,.035,'Zierputz',.02,8)
lathe(b,*mast,[(HOF+3.08,.02),(HOF+3.14,.055),(HOF+3.2,.02)],'Gold',8)
b.draw('Fahnenmast',0,0,0)
tricolour('Landesfahne',mast[0]+.03,mast[1],HOF+3.02,1.15,('f0c33c','2f2d31'),.15)      # Saxony-Anhalt

# --- The lower castle, home of the art school -------------------------------------------------------------------

group('13  •  Unterburg')
GRUND = 1.3
lott = Random(1382)
SCHEIBEN = ('cool','smoke','cool','curtain','cool','honey','curtain','cool','amber')
lichter = []                                          # ((x, d, z), watts) of the lamps that light the ground


def giebeldach(q, w, l, h, hoch, m, giebel, ueber=.1, ort=.07, kante='Zierputz', stufen=0):
    """A gabled roof whose ridge runs along u, with plain verges or stepped gables."""
    a, b_, k = w/2, l/2, 2*hoch/l
    A, B, e, top = a+(0. if stufen else ort), b_+ueber, h-k*ueber, h+hoch
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],kante)
        if stufen:
            f = Plot(q,0,0,0,s*pi/2)
            umriss = []
            for i in range(stufen):
                v, z = b_*(1-i/stufen)+.05, h+hoch*(i+1)/stufen+.12
                umriss += [(v,z-hoch/stufen),(v,z)]
            umriss = [(b_+.05,h-.2)]+umriss
            polygon(f,umriss+[(-v,z) for v,z in umriss[::-1]],-a-.05,.2,giebel)
            for i in range(stufen):
                v, z = b_*(1-i/stufen)+.05, h+hoch*(i+1)/stufen+.12
                for t in ((-1,1) if i < stufen-1 else (0,)):
                    f.block(t*(v-b_/stufen/2) if t else 0.,-a+.05,z+.02,(b_/stufen if t else 2*v)+.06,.26,.05,'Dachziegel alt')
            continue
        q.face([(s*a,-s*b_,h),(s*a,s*b_,h),(s*a,0,top)],giebel)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],kante)


def gaube(f, u, y, z, w, h, m, glas, wand='Zierputz'):
    """A dormer with a small shed roof in the slope above y."""
    f.block(u,y+.2,z+h/2-.05,w,.42,h+.1,wand)
    f.face([(u+a,y-.016,z+c) for a,c in ((-.34*w,.14*h),(.34*w,.14*h),(.34*w,.88*h),(-.34*w,.88*h))],glas)
    v = [(u-w/2-.04,y-.05,z+h-.01),(u+w/2+.04,y-.05,z+h-.01),(u+w/2+.04,y+.46,z+h+.12),(u-w/2-.04,y+.46,z+h+.12)]
    f.face(v,m)
    f.face([v[0],v[3],(v[3][0],v[3][1],z+h-.04),(v[0][0],v[0][1],z+h-.05)],m)
    f.face([v[1],(v[1][0],v[1][1],z+h-.05),(v[2][0],v[2][1],z+h-.04),v[2]],m)


def fluegel(p, u, v, turn, w, l, h, hoch, *, wand='Putz creme', dach='Dachziegel', reihen=2, takt=.72, fw=.26, stufen=0, gauben=(5,3), sockel='Porphyrmauer', strebe=0, um=burg, z=GRUND, dreh=AXE):
    """A wing of the lower castle: thick walls, small windows and a tall roof with rows of little dormers."""
    q = Plot(p,*um(u,v),z,dreh+turn)
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,.0,w+.08,l+.08,1.1,sockel)
    for side in range(4):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        span, tief = (l,w/2) if side%2 else (w,l/2)
        n = max(1,round(span/takt))
        for j in range(reihen):
            for i in range(n):
                glasfeld(f,(i+.5)*span/n-span/2,-tief-(.04 if j == 0 and h/reihen < .6 else 0.),.62+j*(h-.62)/reihen,fw,.62*(h-.62)/reihen,lott.choice(SCHEIBEN))
        f.block(0,-tief-.03,h-.03,span+.08,.08,.07,'Sandstein')
        for i in range(strebe if side%2 == 0 else 0):
            c = -span/2+span*(i+.5)/strebe
            f.block(c+.36,-tief-.12,.62,.2,.26,1.3,sockel)
            f.face([(c+.25,-tief-.27,1.25),(c+.47,-tief-.27,1.25),(c+.47,-tief,1.6),(c+.25,-tief,1.6)],'Sandstein')
        if side%2 == 0:
            for j,m_ in enumerate(gauben):
                for i in range(m_):
                    t = (j+.35)/(len(gauben)+.5)
                    gaube(f,(i+.5)*w/m_-w/2,-l/2*(1-t)+.02,h+hoch*t+.02,.24,.2,dach,lott.choice(('smoke','honey','cool')))
        elif not stufen and hoch > 1.:
            for a,zz in ((-.24*l,.24),(0.,.24),(.24*l,.24),(0.,.95)):
                if zz < .7*hoch:
                    glasfeld(f,a,-tief,h+zz-.1,.2,.3,lott.choice(SCHEIBEN),kreuz=False)
    giebeldach(q,w,l,h,hoch,dach,wand,stufen=stufen)
    for i in (-1,1):
        q.block(i*.27*w,.1*i,h+.98*hoch,.24,.3,.5,'Klinker')
        q.block(i*.27*w,.1*i,h+.98*hoch+.26,.3,.36,.05,'Sandstein')
    return q


def rundturm(p, u, v, r, h, dach, m='Porphyrmauer'):
    x, d = burg(u,v)
    lathe(p,x,d,[(.2,r+.14),(GRUND+.5,r+.02),(GRUND+h,r)],m,20)
    lathe(p,x,d,[(GRUND+h-.12,r+.04),(GRUND+h,r+.09),(GRUND+h+.03,r+.09)],'Sandstein',20)
    lathe(p,x,d,[(GRUND+h+.03,r+.2),(GRUND+h+.06,r+.2),(GRUND+h+.2*dach,.72*r+.05),(GRUND+h+dach,.03)],'Dachziegel alt',20)
    lathe(p,x,d,[(GRUND+h+dach-.05,.04),(GRUND+h+dach+.08,.055),(GRUND+h+dach+.34,.01)],'Gold',6)
    for i in range(6):
        f = Plot(p,x,d,GRUND,AXE-pi/2+(i-2.5)*.55)
        scharte(f,0,-r-.01,.62*h,.28)


b = city_parts()
fluegel(b,-4.75,10.4,-pi/2,5.4,2.5,1.95,2.1,wand='Putz creme',dach='Dachziegel alt',reihen=2,takt=.78,gauben=(6,5,4),strebe=5)       # the granary
fluegel(b,1.,12.2,0.,6.4,2.2,1.75,1.55,wand='Putz gelb',dach='Dachziegel',reihen=2,takt=.7,gauben=(6,4),stufen=0)
fluegel(b,5.2,8.4,pi/2,4.8,1.9,1.5,1.3,wand='Putz weiß',dach='Dachziegel hell',gauben=(4,))
T = fluegel(b,-5.25,6.25,-pi/2,1.7,1.9,2.55,1.5,wand='Porphyrmauer rot',dach='Dachziegel',reihen=3,takt=.7,gauben=(),stufen=4)          # the gatehouse
f = Plot(T,0,-.95)                                      # its passage towards the road
arch(f,0,-.05,.0,.82,1.3,.41,'reveal')
archivolt(f,0,-.1,.89,.41,.41,.11,.1,'Sandstein')
for s in (-1,1):
    f.block(s*.465,-.05,.44,.11,.1,.9,'Sandstein')
rundturm(b,-5.75,3.75,.82,1.85,1.35)
rundturm(b,-5.9,13.9,.7,2.35,1.4)
for v0,v1,h in ((5.4,4.4,1.3),(7.75,7.1,1.4),(13.4,13.,1.4)):
    mauerzug(b,(-6.1,v0),(-6.1,v1),GRUND,(h,h),(),'Porphyrmauer',schroff=0.)
b.draw('Unterburg',0,0,0)

# --- Houses, villas and inns ------------------------------------------------------------------------------------

group('14  •  Häuser und Villen')
WAENDE = ('Putz creme','Putz gelb','Putz rosa','Putz weiß','Putz ocker','Klinker','Putz creme','Putz grau','Putz grün','Klinker gelb','Putz lachs','Putz weiß')
ZIEGEL = ('Dachziegel','Dachziegel alt','Dachziegel','Dachziegel hell','Schiefer','Dachziegel alt')


def walmdach(q, w, l, h, hoch, m, ueber=.13, steil=.8, kante='Zierputz'):
    a, b_ = w/2+ueber, l/2+ueber
    r, t = max(.03,a-steil*b_), max(.03,b_-steil*a)
    q.block(0,0,h-.035,2*a-.02,2*b_-.02,.07,kante)
    rings(q,[[(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)] for u,v,z in ((a,b_,h),(a,b_,h+.02),(r,t,h+hoch))],m)


def haus(p, x, d, z, turn, w, l, n, *, wand='Putz creme', dach='sattel', ziegel='Dachziegel', hoehe=.44, achse=.54, hoch=.8,
         laden=False, kamine=2, sockel=.2, risalit=0., rahmen='Zierputz', gruen=False, licht=SCHEIBEN):
    """A house of n floors. Returns its plot and the height of the eaves."""
    q, g = Plot(p,x,d,z,turn), .62 if laden else sockel
    h = g+n*hoehe+.1
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,sockel/2-.3,w+.05,l+.05,sockel+.6,'Kaistein')
    vor = .16 if risalit else 0.
    if risalit:                                       # a middle bay with a gable of its own
        q.block(0,-l/2-vor/2+.05,h/2-.3,risalit,vor+.1,h+.6,wand)
        polygon(q,[(-risalit/2-.07,h-.02),(risalit/2+.07,h-.02),(0,h+.62*risalit)],-l/2-vor-.03,.5,wand)
        for t in (-1,1):
            k = [(t*(risalit/2+.14),-l/2-vor-.1,h-.1),(0,-l/2-vor-.1,h+.62*risalit+.06),(0,-l/2+min(.45*l,.9),h+.62*risalit+.06),(t*(risalit/2+.14),-l/2+min(.45*l,.9),h-.1)]
            q.face(k if t < 0 else k[::-1],ziegel)
        glasfeld(q,0,-l/2-vor-.03,h+.02,.26,.3,lott.choice(licht),rahmen)
    for side in range(4):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        span, tief = (l,w/2) if side%2 else (w,l/2)
        k = max(2,round(span/achse))
        s = span/k
        for i in range(k):
            u = (i+.5)*s-span/2
            y = -tief-(vor if side == 0 and abs(u) < risalit/2 else 0.)
            if laden:
                f.face([(u+c,y-.02,e) for c,e in ((-.36*s,.08),(.36*s,.08),(.36*s,.52),(-.36*s,.52))],'Eisen')
                f.face([(u+c,y-.032,e) for c,e in ((-.32*s,.12),(.32*s,.12),(.32*s,.48),(-.32*s,.48))],lott.choice(('honey','smoke','amber','cool')))
            for j in range(n):
                glasfeld(f,u,y,g+(j+.2)*hoehe,.4*s,.6*hoehe,lott.choice(licht),rahmen,.03)
                if gruen:
                    for t in (-1,1):
                        f.block(u+t*.31*s,y-.02,g+(j+.5)*hoehe,.16*s,.025,.62*hoehe,'Laden grün')
        f.block(0,-tief-.03,h-.03,span+.1,.09,.08,rahmen)
        if n > 2:
            f.block(0,-tief-.02,g+hoehe-.02,span+.04,.05,.05,rahmen)
    top = h+.55*hoch
    if dach == 'sattel':
        giebeldach(q,w,l,h,hoch,ziegel,wand)
        top = h+.72*hoch
        for side in (0,2):
            if q.faces(side*pi/2) and not (risalit and side == 0):
                f, k = Plot(q,0,0,0,side*pi/2), max(1,round(w/1.2))
                for i in range(k):
                    gaube(f,(i+.5)*w/k-w/2,-.36*l,h+.2*hoch,.26,.24,ziegel,lott.choice(licht))
    elif dach == 'mansard':
        rings(q,[[(-u,-v,c),(u,-v,c),(u,v,c),(-u,v,c)] for u,v,c in
                 ((w/2+.1,l/2+.1,h),(w/2+.1,l/2+.1,h+.03),(w/2-.12,l/2-.12,h+.46),(max(.03,w/2-.75),max(.03,l/2-.8),h+.46+.55*hoch))],ziegel)
        for side in range(4):
            if q.faces(side*pi/2) and not (risalit and side == 0):
                span, tief = (l,w/2) if side%2 else (w,l/2)
                f, k = Plot(q,0,0,0,side*pi/2), max(1,round(span/1.05))
                for i in range(k):
                    gaube(f,(i+.5)*span/k-span/2,-tief+.02,h+.1,.28,.28,ziegel,lott.choice(licht))
        top = h+.5
    else:
        walmdach(q,w,l,h,hoch,ziegel)
        for side in range(4):
            span, tief = (l,w/2) if side%2 else (w,l/2)
            if q.faces(side*pi/2) and span > 1.7 and not (risalit and side == 0):
                gaube(Plot(q,0,0,0,side*pi/2),0,-tief+.3,h+.17*hoch,.34,.26,ziegel,lott.choice(licht))
    for i in range(kamine):
        u, v = ((i+.5)/kamine-.5)*.6*w, (.1,-.08,.05)[i%3]*l
        q.block(u,v,top+.16,.18,.26,.42,'Klinker')
        q.block(u,v,top+.38,.22,.3,.04,'Kaistein hell')
    return q, h


def stehen(x, d, w, l, turn, rand=0.):
    """Reserve a plot if it is still free."""
    if not plots.fits(x,d,w-.1,l-.1,turn):
        return False
    plots.reserve(x,d,w+rand,l+rand,turn,fixed=True)
    town.reserve(x,d,w+.5,l+.5,turn)
    return True


def grund(x, d, w, l, turn):
    """The lowest ground under a house."""
    p = achse((x,d),turn)
    return min(hoehe(*p(a*w/2,c*l/2)) for a in (-1,1) for c in (-1,1))


zeilen = [0]


def zeile(x, d, turn, laenge, geschosse, tief=2.1, *, breite=(2.1,3.1), dach=('sattel','sattel','mansard'), waende=WAENDE, laden=.3, hoehe=(.42,.47)):
    """A row of houses along a line that starts at (x, d). The fronts face -v."""
    u, b, ort = 0., city_parts(), achse((x,d),turn)
    while u < laenge-.9:
        w = min(lott.uniform(*breite),laenge-u)
        w = laenge-u if laenge-u-w < 1.3 else w
        l = tief*lott.uniform(.94,1.06)
        X, D = ort(u+w/2,l/2)
        if stehen(X,D,w,l,turn):
            haus(b,X,D,grund(X,D,w,l,turn),turn,w-.015,l,lott.choice(geschosse),wand=lott.choice(waende),ziegel=lott.choice(ZIEGEL),dach=lott.choice(dach),
                 hoehe=lott.uniform(*hoehe),achse=lott.uniform(.5,.6),hoch=lott.uniform(.7,.95),laden=lott.random() < laden)
        u += w
    zeilen[0] += 1
    b.draw(f'Häuserzeile {zeilen[0]:02d}',0,0,0)


def villa(x, d, turn, w=2.5, l=2.2, n=2, turm=0, **mehr):
    """A detached house in its garden, with a gable, a veranda and perhaps a corner turret."""
    if not stehen(x,d,w+.3,l+.5,turn):
        return
    b, z = city_parts(), grund(x,d,w,l,turn)
    art = dict(dict(wand=lott.choice(WAENDE),ziegel=lott.choice(ZIEGEL),dach=lott.choice(('walm','mansard','walm','sattel')),risalit=.4*w,
                    hoehe=lott.uniform(.46,.52),hoch=lott.uniform(.95,1.2),sockel=.28),**mehr)
    q, h = haus(b,x,d,z,turn,w,l,n,**art)
    s = lott.choice((-1,1))
    if turm:
        s = turm
        X, D = -s*(w/2-.08), -l/2+.1
        lathe(q,X,D,[(-.3,.42),(h+.5,.42)],art['wand'],8,pi/8)
        lathe(q,X,D,[(h+.44,.47),(h+.52,.5),(h+.56,.5),(h+.8,.36),(h+1.75,.02)],art['ziegel'],8,pi/8)
        for k in range(8):
            f = Plot(q,X,D,0,k*pi/4)
            if f.faces():
                for j in range(n+1):
                    glasfeld(f,0,-.39,.42+j*art['hoehe']*1.04,.17,.3,lott.choice(SCHEIBEN),kreuz=False)
    V = Plot(q,s*(w/2-.42*w/2),-l/2)                    # the veranda beside the gable
    V.block(0,-.3,.12,.36*w,.6,.5,'Kaistein hell')
    V.block(0,-.3,.62,.34*w,.54,.5,lott.choice(('honey','smoke','amber')))
    for a in (-1,0,1):
        V.block(a*.165*w,-.57,.62,.05,.05,.5,'Zierputz')
    V.block(0,-.3,.9,.38*w,.64,.07,'Zierputz')
    b.draw('Villa',0,0,0)
    return q


# Along the road into the town, and behind the lower castle.
zeile(*bruecke(-19.4,-2.5),QUER-pi,10.5,(3,3,2),2.1)
for m,t,k,o in ((21.,4.4,.1,dict(wand='Putz gelb',ziegel='Dachziegel',turm=1)),(25.6,4.6,-.1,dict(wand='Putz weiß',ziegel='Schiefer')),
                (29.2,4.5,.1,dict(wand='Klinker',ziegel='Dachziegel alt',turm=-1)),(32.8,4.7,0.,dict(wand='Putz creme',ziegel='Dachziegel hell')),
                (36.4,4.6,.1,dict(wand='Putz rosa',ziegel='Dachziegel'))):
    x, d, h = ufer(m,t)
    villa(x,d,h+k,**o)

# The Krug zum grünen Kranze, half timber over plaster, and its garden by the water.
b = city_parts()
KRUG = ufer(6.4,5.9,1)
KD = KRUG[2]+pi                                          # its front looks at the river
q, h = haus(b,*KRUG[:2],hoehe(*KRUG[:2]),KD,3.9,2.1,2,wand='Putz weiß',ziegel='Dachziegel',dach='sattel',hoch=1.25,hoehe=.5,gruen=True,achse=.5)
for side in range(4):
    f = Plot(q,0,0,0,side*pi/2)
    if f.faces():                                       # the timber of the upper floor and the gables
        span, tief = (2.1,1.95) if side%2 else (3.9,1.05)
        for z in (.7,h-.08):
            f.block(0,-tief-.02,z,span+.05,.05,.07,'Fachwerk')
        for u in steps(-span/2,span/2,.5):
            f.block(u,-tief-.018,(.7+h)/2,.055,.045,h-.72,'Fachwerk')
        if side%2:
            for u,z in ((0.,1.),(-.42,.6),(.42,.6)):
                f.block(u,-tief-.018,h+z/2,.055,.045,z,'Fachwerk')
            f.block(0,-tief-.018,h+.42,1.36,.045,.055,'Fachwerk')
stehen(*KRUG[:2],4.2,2.4,KD)
b.draw('Krug zum grünen Kranze',0,0,0)

# The Bergschenke on its rock beside the bridge.
b = city_parts()
SCHENKE = bruecke(14.7,4.6)
q, h = haus(b,*SCHENKE,2.1,QUER,2.9,1.8,2,wand='Putz gelb',ziegel='Schiefer',dach='mansard',hoch=.8,hoehe=.46,risalit=1.)
q.block(-2.,-.1,.42,1.1,1.5,.9,'Zierputz')                # the glazed hall towards the river
for side,(u,v,w_) in ((0,(-2.,-.86,1.1)),(3,(-2.56,-.1,1.5))):
    f = Plot(q,u,v,0,side*pi/2)
    for i in range(3 if side == 0 else 4):
        glasfeld(f,(i+.5)*w_/(3 if side == 0 else 4)-w_/2,0,.24,.26,.5,('honey','amber','honey')[i%3],k=.03)
q.block(-2.,-.1,.9,1.24,1.64,.07,'Zink')
b.draw('Bergschenke',0,0,0)
stehen(*SCHENKE,4.6,2.2,QUER)

# --- St Peter in Kröllwitz -----------------------------------------------------------------------------------------

group('15  •  Petruskirche')
b = city_parts()
K = Plot(b,*KIRCHE,3.,KREUZ)                             # the front is the north gable, u runs west
NL, NW, NH, NR = 3.5, 2.6, 1.85, 1.95                     # nave: length, width, eaves, roof
K.block(0,-.1,NH/2-.4,NW,NL,NH+.8,'Klinker')
K.block(0,-.1,-.1,NW+.1,NL+.1,.9,'Porphyrmauer grau')
giebeldach(Plot(K,0,-.1,0,pi/2),NL,NW,NH,NR,'Dachziegel alt','Klinker',ueber=.12,stufen=6,kante='Sandstein')


def spitzfenster(f, u, y, z, w, h, glas='smoke', ram='Sandstein', k=.06):
    """A pointed window with its frame and a mullion."""
    def bogen(a, c):
        s = z+h-.8*w
        return [(u-a,y-c,z-k*(a > w/2)),(u+a,y-c,z-k*(a > w/2))]+[(u+t*a*sqrt(1-(i/5)**1.8),y-c,s+(.8*w+k*(a > w/2))*i/5) for t,ii in ((1,range(6)),(-1,range(4,-1,-1))) for i in ii]
    f.face(bogen(w/2+k,.014),ram)
    f.face(bogen(w/2,.026),glas)
    f.block(u,y-.03,z+.38*h,.028,.012,.76*h,ram)


for s in (-1,1):
    f = Plot(K,0,-.1,0,s*pi/2)
    if f.faces():
        for i in range(4):
            u = (i+.5)*NL/4-NL/2
            spitzfenster(f,u,-NW/2,.62,.36,1.02,('amber','smoke')[i%2])
        for i in range(5):
            u = i*NL/4-NL/2
            f.block(u,-NW/2-.1,.62,.17,.24,1.9,'Klinker')
            f.face([(u-.1,-NW/2-.24,1.56),(u+.1,-NW/2-.24,1.56),(u+.1,-NW/2,1.86),(u-.1,-NW/2,1.86)],'Sandstein')
for u in (-.95,.95):
    spitzfenster(K,u,-NL/2-.15,.7,.3,.95,'amber')
for u,z,h in ((-.62,NH+.12,.72),(0.,NH+.34,1.05),(.62,NH+.12,.72)):            # blind niches in the stepped gable
    spitzfenster(K,u,-NL/2-.17,z,.3,h,'Putz weiß','Backstein',.05)
lathe(K,0,-NL/2-.35,[(-.8,.92),(1.42,.92)],'Klinker',8,pi/8)
lathe(K,0,-NL/2-.35,[(1.38,1.),(1.46,1.02),(1.5,1.02),(2.3,.05)],'Dachziegel alt',8,pi/8)
for k in (-2,-1,0,1,2):
    f = Plot(K,0,-NL/2-.35,0,k*pi/4)
    if f.faces():
        spitzfenster(f,0,-.85,.42,.26,.86,('honey','amber')[k%2])
        f = Plot(K,0,-NL/2-.35,0,(k+.5)*pi/4)
        f.block(0,-.98,.4,.14,.16,1.7,'Klinker')
TT, TK, TS = NL/2+.6, 1.42, 4.35                         # the tower in the south: centre, width, height to the gables
K.block(0,TT,TS/2-.4,TK,TK,TS+.8,'Klinker')
for u in (-1.,1.):
    lathe(K,u,TT-.42,[(-.6,.32),(2.9,.32)],'Klinker',10)
    lathe(K,u,TT-.42,[(2.88,.38),(2.95,.38),(3.75,.02)],'Schiefer',10)
    for z in (.7,1.5,2.3):
        for a in range(4):
            f = Plot(K,u,TT-.42,0,a*pi/2)
            if f.faces():
                f.face([(c*.04,-.325,z+e) for c,e in ((-1,0),(1,0),(1,.34),(-1,.34))],'reveal')
for k in range(4):
    f = Plot(K,0,TT,0,k*pi/2)
    if not f.faces():
        continue
    for z in (2.,3.05,TS-.02):
        f.block(0,-TK/2-.02,z,TK+.08,.07,.07,'Sandstein')
    for u in (-.27,.27):
        spitzfenster(f,u,-TK/2,3.2,.27,.92,'reveal')
    spitzfenster(f,0,-TK/2,2.14,.26,.72,'smoke')
    polygon(f,[(-TK/2,TS),(TK/2,TS),(0,TS+.95)],-TK/2-.03,.14,'Klinker')
    for t in (-1,1):
        v = [(t*TK/2+t*.05,-TK/2-.05,TS-.02),(0,-TK/2-.05,TS+1.02),(0,0,TS+1.02),(t*TK/2+t*.05,-TK/2+.12,TS-.02)]
        f.face(v if t < 0 else v[::-1],'Schiefer')
    for r,y,m in ((.19,.05,'Sandstein'),(.16,.056,'Putz weiß')):
        f.face([(r*cos(tau*i/14),-TK/2-y,TS+.32+r*sin(tau*i/14)) for i in range(14)],m)
    for x,z in ((.075,.06),(-.03,.12)):                # ten past eleven
        f.tube((0,-TK/2-.062,TS+.32),(x,-TK/2-.062,TS+.32+z),.011,'Eisen',n=3)
lathe(K,0,TT,[(TS+.1,.66),(TS+.6,.6),(TS+2.75,.03)],'Schiefer',8,pi/8)
lathe(K,0,TT,[(TS+2.7,.05),(TS+2.78,.075),(TS+2.86,.02),(TS+3.15,.01)],'Gold',6)
b.draw('Petruskirche',0,0,0)
stehen(*KIRCHE,4.6,6.4,KREUZ)

# Kröllwitz between the church, the lane and the road.
for x,d,k,o in ((5.9,-33.8,.45,dict(wand='Putz creme',ziegel='Dachziegel',dach='sattel')),(5.4,-39.6,.35,dict(wand='Klinker',ziegel='Schiefer',dach='walm')),
                (5.8,-45.8,.3,dict(wand='Putz gelb',ziegel='Dachziegel alt',dach='mansard')),(11.4,-43.4,-2.3,dict(wand='Putz weiß',ziegel='Dachziegel',dach='sattel')),
                (13.6,-49.8,-2.4,dict(wand='Putz rosa',ziegel='Dachziegel hell',dach='walm')),(8.4,-25.4,-.5,dict(wand='Putz weiß',ziegel='Dachziegel hell',dach='mansard')),
                (17.8,-42.4,-2.4,dict(wand='Putz ocker',ziegel='Dachziegel',dach='walm')),
                (20.4,-17.,1.4,dict(wand='Putz weiß',ziegel='Dachziegel',turm=1)),(20.6,-12.6,1.5,dict(wand='Klinker gelb',ziegel='Schiefer')),(14.6,-9.8,1.5,dict(wand='Putz lachs',ziegel='Dachziegel alt')),
                (17.2,-5.,-.1,dict(wand='Putz creme',ziegel='Dachziegel')),(21.6,-4.8,-.2,dict(wand='Putz grün',ziegel='Dachziegel hell')),(20.8,-23.,-.75,dict(wand='Putz grau',ziegel='Dachziegel'))):
    villa(x,d,k,**o)

# --- Trams and boats --------------------------------------------------------------------------------------------

group('16  •  Straßenbahn und Schiffe')
liv = Random(1866)


def strassenbahn(p, x, d, z, turn, wagen=3):
    """A low-floor tram, white over red."""
    q = Plot(p,x,d,z,turn)
    for i in range(wagen):
        u = (i-(wagen-1)/2)*1.12
        q.block(u,0,.15,1.07,.44,.2,'Tram rot')
        q.block(u,0,.36,1.07,.43,.24,'smoke')
        q.block(u,0,.36,1.075,.3,.2,'smoke')
        q.block(u,0,.52,1.07,.44,.1,'Tram weiß')
        q.block(u,0,.59,.7,.3,.06,'Zink')
        for a in (-.36,-.12,.12,.36):
            for s in (-1,1):
                q.block(u+a,s*.212,.36,.045,.02,.24,'Tram weiß')
        for s in (-1,1):
            for k in range(3):
                if (i+k)%4:
                    q.block(u+.24*(k-1),s*.216,.37,.181,.009,.159,'honey')
            q.block(u-.433,s*.221,.237,.105,.014,.354,'Eisen')
            q.block(u-.433,s*.231,.263,.074,.012,.285,'smoke')
        if i==0 or i==wagen-1:
            nose = u+(.549 if i else -.549)
            for s in (-1,1):
                q.block(nose,s*.14,.183,.036,.069,.059,'honey' if i else 'Tram rot')
            q.block(nose,0,.476,.038,.234,.054,'Eisen')
        q.block(u,0,.05,.6,.36,.09,'Eisen')
        if i < wagen-1:
            q.block(u+.56,0,.33,.07,.38,.38,'Eisen')
    for a,c in (((0,0,.62),(.15,0,.78)),((.15,0,.78),(0,0,.93)),((0,-.15,.93),(0,.15,.93))):
        q.tube(a,c,.011,'Eisen',n=4)


b = city_parts()
strassenbahn(b,*bruecke(-.5,-.39),FAHRBAHN+.04,QUER,wagen=4)
x, d, h = WESTEN.at(8.4,.39)
strassenbahn(b,x,d,hoehe(x,d)+.04,h)
b.draw('Straßenbahn',0,0,0)


def rumpf(q, l, b_, z0, z1, m, bug=.2, eng=.95):
    """A hull along u with its bow at +u."""
    plan = ((-.5,-.36),(-.46,-.5),(.5-bug,-.5),(.5-.42*bug,-.3),(.5,0),(.5-.42*bug,.3),(.5-bug,.5),(-.46,.5),(-.5,.36))
    rings(q,[[(l*u*k,b_*v*k,z) for u,v in plan] for z,k in ((z0,eng),(z1,1.))],m)


def mensch(q, u, v, z, kleid, k=1.):
    """Someone who sits."""
    q.vertical(u,v,z,z+.2*k,.048*k,kleid,.062*k,6)
    q.vertical(u,v,z+.2*k,z+.31*k,.03*k,'ebad87',.042*k,6)


KLEIDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','39506a')


def schiff(p, x, d, turn, l, w, streifen='35607f', oben=True):
    """An excursion boat with a glazed saloon and seats on the roof."""
    q = Plot(p,x,d,WASSER,turn)
    rumpf(q,l,w,-.2,.1,streifen,.24)
    rumpf(q,l,1.02*w,.1,.27,'Tram weiß',.24,1.)
    rumpf(q,.985*l,.96*w,.27,.29,'Holz',.24,1.)
    L = .66*l
    q.block(-.07*l,0,.46,L,.82*w,.36,'honey')
    for i in range(round(L/.34)+1):
        for s in (-1,1):
            q.block(-.07*l-L/2+i*L/round(L/.34),s*.412*w,.46,.045,.02,.36,'Tram weiß')
    q.block(-.07*l,0,.31,L+.02,.84*w,.08,'Tram weiß')
    q.block(-.07*l,0,.66,L+.24,.94*w,.05,'Tram weiß')
    for s in (-1,1) if oben else ():
        q.tube((-.07*l-L/2,s*.44*w,.86),(-.07*l+L/2,s*.44*w,.86),.012,'Tram weiß',n=4)
        for i in range(round(L/.5)+1):
            q.block(-.07*l-L/2+i*L/round(L/.5),s*.44*w,.77,.018,.018,.18,'Tram weiß')
    for i in range(round(L/.36)-1) if oben else ():
        for s in (-1,1):
            u = -.07*l-L/2+.36*(i+.9)
            q.block(u,s*.22*w,.74,.16,.24,.05,'Holz')
            if liv.random() < .7:
                mensch(q,u,s*.22*w,.74,liv.choice(KLEIDER),.9)
    q.block(.31*l,0,.52,.09*l,.62*w,.44,'Tram weiß')
    q.block(.312*l,0,.6,.093*l,.64*w,.18,'smoke')
    q.vertical(-.46*l,0,.28,.92,.014,'Zierputz',n=5)
    for i,m in enumerate(('2f2d31','c23a30','e9b43f')):
        q.block(-.46*l-.17,0,.86-.075*i,.32,.012,.075,m)


def kahn(p, x, d, turn, l, m, leute=1, paddel=True, z=WASSER):
    q = Plot(p,x,d,z,turn)
    rings(q,[[(l/2*c*k,.13*s*k,z) for c,s in ((-1,0),(-.6,-.8),(0,-1),(.6,-.8),(1,0),(.6,.8),(0,1),(-.6,.8))] for z,k in ((-.05,.85),(.1,1.),(.11,.7))],m)
    for i in range(leute):
        u = (i-(leute-1)/2)*.62
        mensch(q,u,0,.07,liv.choice(KLEIDER))
        if paddel:
            q.tube((u+.05,-.42,.1),(u+.1,.42,.32),.01,'Zierputz',n=3)


b = city_parts()
for (x,d,w,l,q_,_),paint in zip(FAHRT[:1],('35607f',)):
    schiff(b,x,d,w,l,q_,paint)
x, d, h = ufer(19.6,-.66)
schiff(b,x,d,h,4.6,.98,'8f3a34')
x, d, h = ufer(27.,-.6)
schiff(b,x,d,h+pi,3.8,.9,'3f6f58')
b.draw('Ausflugsschiffe',0,0,0)
b = city_parts()
x, d, w = FAHRT[1][:3]                                    # the rowing eight and its cox
q = Plot(b,x,d,WASSER,w)
rings(q,[[(1.95*c*k,.095*s*k,z) for c,s in ((-1,0),(-.7,-.7),(0,-1),(.7,-.7),(1,0),(.7,.7),(0,1),(-.7,.7))] for z,k in ((-.04,.9),(.08,1.),(.09,.7))],'e9b43f')
for i in range(9):
    u = -1.4+.335*i
    mensch(q,u,0,.06,'f3efe6' if i else '3f6a8f',.95)
    if i:
        s = (-1)**i
        q.tube((u+.05,s*.03,.17),(u+.24,s*.82,.03),.011,'Zierputz',n=3)
        q.block(u+.26,s*.88,.02,.07,.16,.02,'b8483a')
for x,d,w,l,*_ in FAHRT[2:]:
    kahn(b,x,d,w,l,liv.choice(('c9503f','e2ad55','3f6a8f')),liv.choice((1,2)))
b.draw('Ruderachter und Kajaks',0,0,0)

b = city_parts()                                           # landing stages on the Riveufer
for m in (19.6,27.):
    x, d, h = ufer(m,-.08)
    q = Plot(b,x,d,0.,h)
    q.block(0,-.02,-.12,3.,.36,.1,'Holz')
    for u in (-1.3,0.,1.3):
        q.vertical(u,-.16,-1.2,.5,.035,'Eisen',n=6)
b.draw('Anleger',0,0,0)

# --- The park, the gardens and the banks ---------------------------------------------------------------------------

group('17  •  Amtsgarten und Uferwege')
wege = []


def weg(points, halb_, m='Kies', z=.05):
    """A path along a line, halb_ metres to either side."""
    way = Lauf(points)
    wege.append((way,halb_))
    band('Towpath',way,0.,way.length,[(-halb_-.05,auf(-.06)),(-halb_,auf(z)),(halb_,auf(z)),(halb_+.05,auf(-.06))],m,.5)


for o,b_ in ((-2.15,.5),(2.9,.42)):                        # the walks by the river, already paved
    wege.append((Lauf([ufer(m,abs(o),1 if o > 0 else -1)[:2] for m in steps(-60.,44. if o < 0 else 8.,2.)],1),b_))
RONDELL, PAVILLON = (-15.9,-9.4), (-17.7,-15.3)
weg([ufer(-9.6,2.3)[:2],(-14.,-15.4),(-15.2,-12.9),(-14.1,-9.6),(-12.,-6.6),(-10.4,-3.6),bruecke(-13.,-1.3)],.3)
weg([(-14.9,-13.6),(-17.,-13.3),(-19.4,-11.8),(-24.,-11.)],.27)
weg([(-13.6,-15.7),(-15.8,-17.8),(-18.,-19.4),(-23.,-20.)],.27)
weg([ufer(-19.,2.3)[:2],(-15.2,-22.2),(-16.6,-20.6),(-17.4,-19.)],.24)
weg([(-12.9,-7.8),(-15.,-6.2),(-18.,-3.4),(-21.,-2.4),(-25.,-2.6)],.25)
weg([ufer(4.6,3.4,1)[:2],(10.9,-14.4),(12.4,-17.),(14.6,-19.),(16.6,-20.6)],.3)                          # from the inn up to the street
weg([(8.9,-30.),(10.6,-31.6),(11.2,-34.),(12.6,-38.6),kirche(.2,-3.4)],.26)                              # and to the church


def gelaender(p, pts, h=.28, tat=.3, m='Eisen'):
    """A railing through (x, d, z) points."""
    for (x,y,z),(X,Y,Z) in zip(pts,pts[1:]):
        n = hypot(X-x,Y-y)
        for k,r in ((1.,.013),(.5,.007)):
            p.tube((x,y,z+k*h),(X,Y,Z+k*h),r,m,n=3)
        k = max(1,round(n/tat))
        for i in range(k):
            p.block(lerp(x,X,i/k),lerp(y,Y,i/k),lerp(z,Z,i/k)+h/2,.014,.014,h,m)


def bank(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.11,.42,.13,.025,'Holz')
    q.block(0,.07,.2,.42,.02,.1,'Holz')
    for u in (-.15,.15):
        q.block(u,0,.05,.03,.13,.1,'Eisen')


def schirm(p, x, d, z, m, r=.34, h=.6):
    """A parasol over a table with its chairs."""
    p.vertical(x,d,z,z+h,.013,'Zierputz',n=5)
    lathe(p,x,d,[(z+h-.1,r),(z+h-.085,r),(z+h+.05,.03)],m,8,liv.uniform(0,1))
    lathe(p,x,d,[(z+.19,.13),(z+.21,.13)],'Holz',8)
    a0 = liv.uniform(0,3)
    for i in range(4):
        a = a0+i*pi/2
        p.block(x+.24*cos(a),d+.24*sin(a),z+.07,.1,.1,.14,'Holz')
        if liv.random() < .75:
            mensch(p,x+.24*cos(a),d+.24*sin(a),z+.13,liv.choice(KLEIDER),.85)


b = city_parts()
x, d = PAVILLON                                              # the bandstand
z = hoehe(x,d)
lathe(b,x,d,[(z-.4,1.02),(z+.16,1.02)],'Kaistein hell',8,pi/8)
for k in range(8):
    a = pi/8+k*pi/4
    b.vertical(x+.88*cos(a),d+.88*sin(a),z+.16,z+1.06,.03,'Zierputz',n=6)
gelaender(b,[(x+.88*cos(pi/8+k*pi/4),d+.88*sin(pi/8+k*pi/4),z+.16) for k in range(9) if k != 7],.2,.2,'Zierputz')
lathe(b,x,d,[(z+1.03,1.12),(z+1.1,1.12),(z+1.32,.72),(z+1.62,.16),(z+1.76,.13),(z+1.86,.05),(z+2.06,.015)],'Kupfer',8,pi/8)
b.draw('Musikpavillon',0,0,0)
plots.reserve(x,d,2.3,2.3,0.,fixed=True)
b = city_parts()
x, d = RONDELL                                               # a round bed with a sculpture from the school
z = hoehe(x,d)
lathe(b,x,d,[(z-.4,1.),(z+.1,1.),(z+.1,.9)],'Kaistein hell',20)
lathe(b,x,d,[(z+.09,.3),(z+.32,.24)],'Beton hell',4,pi/4)
for i,m in enumerate(('d2503f','e9b43f','3f6a8f')):
    a = i*tau/3+.4
    b.tube((x+.13*cos(a),d+.13*sin(a),z+.32),(x+.3*cos(a+1.6),d+.3*sin(a+1.6),z+1.02),.055,m,.055,4)
b.tube((x-.26,d,z+1.02),(x+.26,d,z+1.02),.05,'f3efe6',n=4)
b.draw('Rondell mit Plastik',0,0,0)
plots.reserve(x,d,2.1,2.1,0.,fixed=True)

b = city_parts()                                             # the Eichendorff bench on its crag
x, d, z = -16.3,-29.6,hoehe(-16.3,-29.6)
for i in range(9):
    a = radians(-20.+20.*i)+.45
    q = Plot(b,x+.95*cos(a),d+.95*sin(a),z,a-pi/2)
    q.block(0,-.06,.14,.36,.26,.05,'Kaistein hell')
    q.block(0,-.04,.05,.3,.16,.16,'Kaistein')
    q.block(0,.1,.24,.36,.09,.36,'Kaistein hell')
q = Plot(b,x+1.05*cos(1.85),d+1.05*sin(1.85),z,1.85-pi/2)
q.block(0,.1,.4,.62,.16,.8,'Kaistein hell')
q.block(0,.1,.83,.74,.24,.07,'Kaistein')
rand = [(px,pd,z) for px,pd in ((-15.6,-34.4),(-15.1,-31.8),(-14.85,-28.8),(-15.1,-26.2),(-16.3,-24.))]
gelaender(b,rand,.3,.36)
b.draw('Eichendorffbank',0,0,0)
plots.reserve(x,d+.4,2.4,2.,0.,fixed=True)

b = city_parts()                                             # stairs from the bridge, railings, benches and the tram stop
for i in range(11):
    u, z = -11.04+.32*i, float(treppe(-11.04+.32*i))
    b_ = Plot(b,*bruecke(u,-1.8),0.,QUER)
    b_.block(0,0,z/2-.25,.325,.8,z+.5,'Kaistein hell')
q = Plot(b,*MITTE,0.,QUER)
q.block(-11.5,-1.8,.99,.6,1.,.6,'Kaistein hell')
q.block(-7.35,-1.8,-.06,.66,.9,.26,'Kaistein hell')
polygon(q,[(-11.8,.2),(-7.5,-.4),(-7.5,.24),(-11.2,1.5),(-11.8,1.5)],-2.32,.12,'Kaistein')
gelaender(b,[(*bruecke(u,-2.26),float(z)) for u,z in ((-11.8,1.5),(-11.2,1.5),(-7.5,.24))],.2,.36)
gelaender(b,[(*ufer(m,.16)[:2],.12) for m in steps(-25.5,-3.,1.4)],.27,.5)
gelaender(b,[(*ufer(m,.16)[:2],.12) for m in steps(2.6,17.,1.2)],.27,.5)
gelaender(b,[(*ufer(m,.16)[:2],.12) for m in steps(29.,40.,1.6)],.27,.5)
for m in steps(-24.,-5.,3.1)+steps(3.4,15.6,2.4):
    x, d, h = ufer(m,2.1)
    bank(b,x,d,.06,h)
for u,v in ((-17.6,-1.02),(-18.2,1.02)):
    q = Plot(b,*bruecke(u,v*1.02),LEVEL+.07,QUER+(pi if v > 0 else 0.))
    for a in (-.6,.6):
        q.block(a,.1,.32,.03,.03,.64,'Eisen')
    q.block(0,.05,.66,1.5,.36,.035,'Eisen')
    q.block(0,.12,.34,1.24,.02,.44,'cool')
    q.block(0,.02,.13,.9,.12,.03,'Holz')
q = Plot(b,*ufer(-25.9,1.3)[:2],0.,ufer(-25.9,1.3)[2]+pi/2)     # where the quay ends
q.block(0,0,-.6,2.7,.34,1.54,'Kaistein')
b.draw('Treppe, Geländer und Bänke',0,0,0)

b = city_parts()                                             # the garden of the Krug, and the terrace of the Bergschenke
for m,t in ((3.2,1.5),(4.4,1.1),(4.6,2.5),(5.8,1.4),(6.2,2.7),(7.2,1.3),(7.8,2.6)):
    x, d, _ = ufer(m,t,1)
    schirm(b,x,d,.08,('f3ead6','c9503f','f3ead6')[int(m*3)%3])
for (m,t),(n,u) in (((3.,.7),(5.3,.7)),((5.3,.7),(7.8,.7)),((3.4,3.2),(5.6,3.3)),((5.6,3.3),(8.,3.2))):       # strings of lights
    (x,d,_), (X,D_,_) = ufer(m,t,1), ufer(n,u,1)
    b.vertical(x,d,.05,1.12,.014,'Eisen',n=5)
    for i in range(11):
        k, l_ = i/11, (i+1)/11
        p_, r_ = ((lerp(x,X,q_),lerp(d,D_,q_),1.1-.5*q_*(1-q_)) for q_ in (k,l_))
        b.tube(p_,r_,.005,'Eisen',n=3)
        b.block(p_[0],p_[1],p_[2]-.035,.05,.05,.06,'opal')
for u,v in ((12.8,3.7),(13.7,3.1),(14.7,3.2),(15.8,3.1)):
    schirm(b,*bruecke(u,v),2.15,('f3ead6','5e7f63')[int(u)%2])
b.draw('Biergarten',0,0,0)

group('18  •  Gärten in Kröllwitz')
for pts in ([(6.45,-35.1),(7.15,-36.)],[(5.8,-40.8),(6.6,-41.6),(7.5,-41.9)],[(6.2,-47.1),(7.6,-47.9),(9.1,-48.2)],[(8.7,-42.1),(10.1,-42.5)],[(10.8,-50.1),(12.3,-49.5)]):
    weg(pts,.17,'Gehsteig')
BEETE = ((4.95,-36.1,1.3,.62,.1),(6.35,-42.65,1.2,.6,.1),(5.75,-48.9,1.5,.62,.05),(5.9,-49.75,1.5,.6,.05),(11.5,-45.4,1.5,.62,-.1),(7.,-31.95,1.1,.5,.2),(13.4,-53.,1.6,.62,.2),(13.7,-54.,1.6,.62,.2))
b = city_parts()
for von,bis,o in ((12.6,15.4,.8),(16.4,21.2,.8),(22.1,27.4,.8),(28.4,32.6,.8),(19.6,21.4,-.8),(22.3,29.4,-.8),(30.5,36.,-.8)):    # picket fences along the lane
    gelaender(b,[(x,d,hoehe(x,d)) for x,d,_ in (GASSE.at(s,o) for s in steps(von,bis,.9))],.21,.13,'Zierputz')
for x,d,l,w,k in BEETE:
    q = Plot(b,x,d,hoehe(x,d),k)
    q.block(0,0,-.02,l,w,.12,'Holz')
    q.block(0,0,-.01,l-.07,w-.07,.12,'665041')
    plots.reserve(x,d,l+.7,w+.7,k,fixed=True)
q = Plot(b,4.45,-49.3,hoehe(4.45,-49.3),.05)                 # a greenhouse, and a shed at the bottom of the next garden
q.block(0,0,.02,1.,1.3,.2,'Kaistein hell')
q.block(0,0,.3,.94,1.24,.44,'9dbcb8')
for s in (-1,1):
    q.face([(s*.5,-s*.65,.52),(s*.5,s*.65,.52),(0,s*.65,.82),(0,-s*.65,.82)],'b3cfca')
    q.face([(s*.47,s*.62,.5),(-s*.47,s*.62,.5),(0,s*.62,.8)],'9dbcb8')
    for v in (-.62,-.31,0.,.31,.62):
        q.tube((s*.5,v,.52),(0,v,.83),.016,'Zierputz',n=4)
        q.block(s*.475,v,.31,.03,.03,.42,'Zierputz')
    for u in (-.24,0.,.24):
        q.block(u,s*.625,.36,.025,.025,.5,'Zierputz')
    q.block(s*.5,0,.52,.04,1.34,.04,'Zierputz')
q.block(0,0,.83,.04,1.34,.04,'Zierputz')
plots.reserve(4.45,-49.3,1.8,2.1,.05,fixed=True)
plots.reserve(15.4,-53.2,2.,1.7,-.5,fixed=True)
q = Plot(b,15.4,-53.2,hoehe(15.4,-53.2),-.5)
q.block(0,0,.3,1.2,.9,.8,'Holz')
giebeldach(q,1.2,.9,.68,.34,'Dachziegel alt','Holz',kante='Holz')
q.face([(a,-.46,c) for a,c in ((-.42,.08),(-.12,.08),(-.12,.56),(-.42,.56))],'Laden grün')
q.face([(a,-.46,c) for a,c in ((.14,.3),(.42,.3),(.42,.54),(.14,.54))],'honey')
for x,d,m in ((4.6,-42.4,'c9503f'),(13.5,-45.5,'f3ead6'),(8.3,-49.4,'5e7f63'),(20.2,-19.3,'f3ead6'),(14.9,-12.4,'e2ad55')):
    schirm(b,x,d,hoehe(x,d)+.01,m)
for i,m in enumerate(('e2ad55','7d9ab0','f1ece0','b8483a')):    # beehives in the orchard
    x, d = 15.6+.42*i,-58.9-.12*i
    b.block(x,d,hoehe(x,d)+.15,.24,.22,.3,m)
    b.block(x,d,hoehe(x,d)+.31,.3,.28,.04,'Zink')
for i,m in enumerate(('c9503f','f1ece0','3f6a8f')):            # rowing boats drawn up on the bank
    x, d, h = ufer(-42.8-.75*i,.8,1)
    kahn(b,x,d,h+pi/2+.15,1.35,m,0,z=hoehe(x,d)+.05)
b.draw('Zäune, Beete und Schuppen',0,0,0)
for linie,s,o,z,m in ((GASSE,10.6,.34,.045,'b8483a'),(GASSE,18.4,-.36,.045,'e8e2d4'),(GASSE,25.4,-.36,.045,'3f6a8f'),(GASSE,33.6,.36,.045,'c9a24a'),(GASSE,35.,.36,.045,'8f9aa0'),
                      (TAL,6.4,.36,.036,'e8e2d4'),(TAL,7.8,.36,.036,'7d9a86'),(TAL,14.6,-.36,.036,'b8483a'),(OSTEN,9.6,-.42,.036,'3f5f7f')):
    x, d, h = linie.at(s,o)
    saloon('Kleinwagen',x,d,hoehe(x,d)+z,.95,h,m)

# --- Trees ------------------------------------------------------------------------------------------------------------

group('20  •  Bäume')
kronen = Batch([foliage('Laub '+h,h) for h in
                ('35582d','4b7530','658f3c','84a446','a0b858','587f3a','8dac50','b4c668','72883f','99ad6c',
                 '5a3034','74403f','8d5149','a7675a','f3eedf','efc552','d2543f','7388c6','dd8fa8','2e4a34','3f6141','55784a')])
zweige, wuchs = city_parts(), Random(1926)
LINDE, AHORN, WEIDE, BLUTBUCHE, EICHE, FICHTE = (0,1,2,3,4), (5,2,6,7), (5,8,9,7), (10,11,12,13), (0,5,8,9), (19,20,21)
WEISS, GELB, MOHN, BLAU, ROSA = range(14,19)


def tuff(p, r, h, ton, n, blatt=.78):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+wuchs.uniform(-.4,.4), wuchs.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blatt)
        mid, t = base.lerp(tip,.52)+up*.1*h*blatt, side*r*blatt*wuchs.uniform(.2,.33)
        kronen.face([base,mid-t,tip,mid+t],wuchs.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(tip,wuchs.uniform(.35,1.05))
            e = q+(out*.3+side*wuchs.choice((-.42,.42))+up*wuchs.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*wuchs.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blatt
            kronen.face([q,m-w,e,m+w],wuchs.choice(ton[1:] if u > -.1 else ton[:2]))


def baum(x, d, h, ton=LINDE, breit=1., aeste=19, n=11, z=None, blatt=.78):
    """A lime or maple: a short stem and a full, domed crown."""
    z = hoehe(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(aeste):
        t, a = (j+.5)/aeste, 2.4*j+wuchs.uniform(-.2,.2)
        w = breit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            zweige.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wuchs.uniform(.17,.21)*(18/aeste)**.36
        tuff(xyz(*c),k*breit,k,ton,n,blatt)
    span.finish()


def weide(x, d, h):
    """An old willow by the water, with hanging twigs."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x+.03*h,d,z+.4*h),.04*h,'Bark',.026*h,7)
    for j in range(24):
        t, a = (j+.5)/24, 2.4*j+wuchs.uniform(-.2,.2)
        w = h*(.1+.27*sin(pi*(.2+.6*t)))
        c = x+w*cos(a), d+w*sin(a), z+h*(.5+.38*t)
        if j%2 == 0:
            zweige.tube((x+.03*h,d,z+.38*h),c,.012*h,'Bark',.004*h,4)
        tuff(xyz(*c),.15*h,.12*h,WEIDE,6)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for i in range(3):
            q = xyz(*c)+out*.05*h*(i+1)+side*wuchs.uniform(-.07,.07)*h
            for k in range(4):
                e = q-up*.075*h+out*.006*h
                kronen.face([q,q.lerp(e,.5)-side*.017*h,e,q.lerp(e,.5)+side*.017*h],wuchs.choice(WEIDE))
                q = e+up*.012*h
    span.finish()


def pappel(x, d, h):
    """A Lombardy poplar."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.8*h),.018*h,'Bark',.005*h,6)
    for j in range(32):
        t, a = (j+.5)/32, 2.4*j
        w = h*.08*sin(pi*(.16+.8*t))**.7
        tuff(xyz(x+w*cos(a),d+w*sin(a),z+h*(.12+.82*t)),.1*h,.075*h,LINDE,12,.74)
    span.finish()


def fichte(x, d, h):
    """A spruce in tiers."""
    z = hoehe(x,d)
    span = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.05),(x,d,z+.9*h),.02*h,'Bark',.005*h,6)
    for j in range(38):
        t, a = ((j+.5)/38)**.86, 2.4*j
        r = .27*h*(1-t)**.85
        c = x+.62*r*cos(a), d+.62*r*sin(a), z+h*(.1+.86*t)
        tuff(xyz(*c),.6*r+.02*h,.05*h,FICHTE,7,.8)
    span.finish()


def busch(x, d, h, z=None, ton=LINDE, dicht=8):
    z = hoehe(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronen)
    for j in range(7):
        a, w = 2.4*j, .32*h*(j > 0)
        tuff(xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58)),.33*h,.3*h,ton,dicht)
    span.finish()


STRASSEN = (OSTEN,1.25), (WESTEN,1.25), (TAL,.9), (GASSE,.6)


def hecke(points, h=.38, ton=LINDE):
    """A clipped hedge along points."""
    for (a,b_),(u,v) in zip(points,points[1:]):
        for t in steps(0.,1.,.21/max(.1,hypot(u-a,v-b_)))[:-1]:
            x, d = lerp(a,u,t), lerp(b_,v,t)
            if plots.fits(x,d,.3,.3) and all(abs(float(w.nah(x,d)[1])) > k+.12 for w,k in (*STRASSEN,*wege)):
                span = TreeSpan(x,d,hoehe(x,d),kronen)
                tuff(xyz(x,d,hoehe(x,d)+.5*h),.23,.55*h,ton,9,.8)
                span.finish()


def beet(x, d, l, w, turn, n, ton, z=.05, hoch=.1, natur=True):
    """Flowers: a drift in the meadow, denser in the middle, or a planted bed."""
    span, ort = TreeSpan(x,d,hoehe(x,d),kronen), achse((x,d),turn)
    for _ in range(n):
        u, v = (wuchs.gauss(0,.42)*l/2,wuchs.gauss(0,.42)*w/2) if natur else (wuchs.uniform(-.5,.5)*l,wuchs.uniform(-.5,.5)*w)
        X, D = ort(u,v)
        if natur and not frei(X,D,.05):
            continue
        a, r = wuchs.uniform(0,6.), wuchs.uniform(.03,.055)
        p, e, f = xyz(X,D,hoehe(X,D)+z+wuchs.uniform(.02,hoch)), xyz(r*cos(a),r*sin(a),.3*r), xyz(-r*sin(a),r*cos(a),0)
        kronen.face([p-e,p-f,p+e,p+f],wuchs.choice(ton))
    span.finish()


def pflanzen():
    """Hand the finished trees over to Blender."""
    global zweige
    zweige.draw('Crown clusters • branches',0,0,0)
    zweige = city_parts()
    if kronen.vs:
        kronen.flush('Crown clusters')['breeze'] = .34


def land(x, d):
    """Metres from the nearest water."""
    s, o = SAALE.nah(x,d)
    return float(min(abs(o)-halb(s-S0),abs(WILDE.nah(x,d)[1])-1.75))


def frei(x, d, r=.7):
    """Whether a tree of this breadth finds room: no house, no way, no water and no cliff."""
    return (plots.fits(x,d,r,r) and abs(x) < lens.reach(d)+1.2 and land(x,d) > .5*r+.1
            and all(abs(float(w.nah(x,d)[1])) > b_+.35*r for w,b_ in (*STRASSEN,*wege)))


gepflanzt = []


def gruppe(orte, hoch, arten=(LINDE,LINDE,AHORN,EICHE), breit=1.05, aeste=19, n=11, abstand=1.1, blatt=.78):
    """Trees at every place in the list that is still free."""
    for x,d in orte:
        if frei(x,d,.8) and all(hypot(x-a,d-c) > abstand for a,c in gepflanzt):
            h = wuchs.uniform(*hoch)
            art = wuchs.choice(arten)
            if art is FICHTE:
                fichte(x,d,1.15*h)
            else:
                baum(x,d,h,art,breit,aeste,n,blatt=blatt)
            gepflanzt.append((x,d))


def streu(x0, x1, d0, d1, takt, wo=lambda x, d: True):
    """Jittered places over a rectangle."""
    return [(x,d) for a in np.arange(x0,x1,takt) for c in np.arange(d0,d1,takt)
            for x,d in ((float(a)+wuchs.uniform(-.42,.42)*takt,float(c)+wuchs.uniform(-.42,.42)*takt),) if wo(x,d)]


def ostufer(x, d):
    return SAALE.nah(x,d)[1] < 0


plots.reserve(*burg(0.,0.),14.6,9.4,AXE,fixed=True)
plots.reserve(*burg(-.2,8.8),13.4,12.4,AXE,fixed=True)
for m in steps(-24.6,-4.6,2.1):                              # limes along the walk below the park
    x, d, _ = ufer(m,1.95)
    baum(x,d,wuchs.uniform(1.35,1.6),LINDE,1.,17,10,z=.05)
    gepflanzt.append((x,d))
pflanzen()
gruppe(streu(-25.,-17.6,-22.,-2.,1.5,ostufer),(2.3,3.2),(LINDE,EICHE,AHORN,FICHTE,LINDE,BLUTBUCHE),1.05,20,12,1.3)
pflanzen()
gruppe([(-17.8,-34.6),(-16.9,-33.4),(-18.,-32.),(-17.9,-27.4),(-17.4,-25.6),(-16.2,-25.),(-19.4,-29.),(-19.,-25.),(-18.8,-23.2),(-17.2,-36.6),(-18.6,-35.8)],
       (2.3,3.1),(EICHE,LINDE,FICHTE,EICHE),1.05,26,13,1.,.74)
gruppe(streu(-19.,-13.,-58.,-38.4,1.9,ostufer),(2.,2.9),(LINDE,EICHE,AHORN,LINDE),1.1,21,12,1.4)
pflanzen()
gruppe([(-16.6,-18.9),(-14.9,-19.6),(-14.2,-18.),(-16.9,-11.2),(-13.4,-11.4),(-12.2,-9.),(-13.9,-7.9),(-16.4,-7.7),(-17.4,-5.6),(-11.2,-7.8),(-15.6,-4.6),(-13.4,-4.4),(-12.4,-13.4),(-16.,-16.4)],
       (1.7,2.3),(LINDE,AHORN,BLUTBUCHE,EICHE,LINDE),1.1,20,12)
gruppe([bruecke(u,-1.75) for u in steps(-14.6,-18.8,1.4)]+[bruecke(u,1.8) for u in (-27.,-29.4)],(1.35,1.6),(LINDE,),.95,16,10)
pflanzen()
for m,t,h in ((-29.,.5,1.9),(-33.4,.4,2.1),(-38.,.5,2.2),(-42.6,.5,2.1)):
    weide(*ufer(m,t)[:2],h)
for m,t,h in ((-9.4,1.2,1.7),(-15.,1.1,1.9),(-20.,1.3,2.),(-27.2,1.2,2.2),(-33.,1.2,2.2),(-39.4,1.2,2.3)):
    weide(*ufer(m,t,1)[:2],h)
pflanzen()
for m,t,h in ((-24.,4.6,2.9),(-25.2,4.7,3.1),(-26.4,4.6,2.8),(-41.,4.8,2.9),(-42.2,4.9,3.1)):
    pappel(*ufer(m,t,1)[:2],h)
gruppe(streu(-1.,20.,-58.,-26.5,2.7,lambda x, d: not ostufer(x,d) and land(x,d) > 3.9),(1.5,2.3),(LINDE,AHORN,EICHE,LINDE,FICHTE),1.1,19,11,1.5)
pflanzen()
gruppe([ufer(m,t,1)[:2] for m,t in ((3.7,1.9),(5.2,2.),(6.7,2.),(8.4,1.7),(9.8,3.4),(9.2,5.4),(3.4,5.),(2.6,3.6))],(1.45,1.8),(LINDE,AHORN),1.1,19,11,1.)
gruppe(streu(11.,24.,-24.,-3.2,1.75,lambda x, d: not ostufer(x,d) and land(x,d) > .6 and not innen(x,d,FELSEN[2][0])),(1.5,2.2),(LINDE,AHORN,EICHE,LINDE,FICHTE),1.1,18,11,1.3)
pflanzen()
gruppe(streu(9.,26.,-1.,11.,1.5,lambda x, d: not ostufer(x,d) and WILDE.nah(x,d)[1] < 0 and land(x,d) > .5),(2.,2.9),(LINDE,EICHE,AHORN,WEIDE,LINDE),1.1,17,10,1.1)   # the Peißnitz
pflanzen()
for m in steps(17.4,36.,2.):                                 # the Riveufer above the castle
    x, d, _ = ufer(m,2.55)
    if frei(x,d,.3) or m > 18.:
        baum(x,d,wuchs.uniform(1.2,1.5),LINDE,1.,15,9)
gruppe(streu(1.5,24.,9.,19.,1.7,lambda x, d: ostufer(x,d) and land(x,d) > 3.2),(1.4,2.),(LINDE,AHORN,LINDE,FICHTE),1.1,16,10,1.2)
gruppe([burg(-.6,1.75),burg(4.,.9)],(1.5,1.9),(LINDE,),1.1,20,11)
for u,v,h in ((-1.6,1.9,1.7),(4.1,1.1,1.3),(-2.6,8.4,2.),(1.6,8.6,1.8),(-1.,9.6,1.7),(3.4,9.4,1.6),(-3.4,4.6,1.5),(1.4,5.,1.6),(-1.,5.2,1.5)):
    baum(*burg(u,v),h,LINDE,1.05,18,11,HOF if abs(v) < 3 else 1.3)
pflanzen()
for x,d,z in vorsprung:                                      # shrubs and ivy on the ledges
    if wuchs.random() < .62:
        span = TreeSpan(x,d,z,kronen)
        for k in range(wuchs.choice((1,2,2,3))):
            tuff(xyz(x+wuchs.uniform(-.2,.2),d+wuchs.uniform(-.1,.1),z+wuchs.uniform(-.1,.12)),wuchs.uniform(.13,.22),wuchs.uniform(.12,.2),wuchs.choice((LINDE,EICHE,AHORN)),7,.8)
        span.finish()
for rand,oben in FELSEN[1:]:                                 # and along the upper edges of the crags
    for (a,b_),(u,v) in zip(rand,rand[1:]+rand[:1]):
        for t in (.2,.55,.85):
            if wuchs.random() < .6:
                busch(lerp(a,u,t),lerp(b_,v,t),wuchs.uniform(.36,.62),oben-.04,wuchs.choice((LINDE,AHORN,EICHE)))
# Castle garden. A copper beech and limes break up the hard line
# between the roof of the art school and the tops of the ruined walls.
state = wuchs.getstate()
for u,v,h,ton in ((-2.,.46,2.21,BLUTBUCHE),(.69,1.71,2.18,LINDE),(4.69,-.53,1.82,EICHE)):
    baum(*burg(u,v),h,ton,1.32,24,12,HOF)
for x,d,z,sprigs in efeu:
    span = TreeSpan(x,d,z,kronen)
    ton = wuchs.choice((FICHTE,EICHE,LINDE))
    for i,point in enumerate(sprigs):
        r = wuchs.uniform(.206,.344)*(1-.57*i/len(sprigs))
        tuff(point,r,.923*r,ton,9,.96)
    span.finish()
wuchs.setstate(state)
pflanzen()
for m in steps(-24.,-4.,1.):                                 # a hedge between the walk and the park
    if abs(m+9.6) > .9 and abs(m+19.) > .7:
        x, d, _ = ufer(m,2.75)
        busch(x,d,wuchs.uniform(.4,.6),None,wuchs.choice((LINDE,AHORN)))
hecke([ufer(m,4.05,1)[:2] for m in steps(-51.,-23.,2.)])       # the gardens of Kröllwitz
gruppe([(14.1,-59.4),(15.2,-57.4),(16.9,-60.6),(14.7,-62.4),(17.2,-56.8),(12.9,-60.9),(9.,-61.8),(7.4,-60.2),(5.4,-61.2),(3.9,-60.4)],(1.35,1.7),(LINDE,AHORN),1.15,16,11,1.)
weide(*ufer(-48.6,1.2,1)[:2],2.2)
for pts in ([(4.3,-37.2),(7.1,-37.)],[(3.8,-43.5),(7.5,-43.3)],[(3.4,-50.6),(9.7,-50.9)],[(4.4,-31.),(7.5,-30.9)],[(9.5,-46.5),(13.,-46.6),(17.6,-46.4)],[(13.2,-56.),(17.,-54.8),(21.,-54.6)]):
    hecke(pts,.42,AHORN)
for (x,d,l,w,k),ton in zip(BEETE,((9,7,17),(9,3,16),(9,7,3),(3,7,18),(16,15,9),(18,14,9),(9,7,3),(3,9,15))):
    beet(x,d,l-.14,w-.14,k,70,ton,.07,.1,False)
beet(*RONDELL,1.7,1.7,0.,260,(MOHN,GELB,WEISS),.12,.1,False)
for x,d,l,w,k,n,ton in ((-13.6,-13.2,2.6,1.,.9,150,(ROSA,WEISS)),(-15.6,-13.9,2.,.8,.3,110,(MOHN,GELB)),(-12.4,-10.6,2.4,.8,1.,130,(WEISS,BLAU)),(-14.4,-5.6,2.4,.8,.6,120,(GELB,WEISS)),
                        (.9,-27.6,4.,1.3,1.5,190,(WEISS,GELB)),(1.4,-35.,4.6,1.4,1.5,200,(MOHN,WEISS)),(1.,-41.,4.,1.3,1.5,180,(GELB,WEISS)),(2.6,-21.6,2.6,1.,1.1,120,(WEISS,BLAU)),
                        (8.2,-60.4,3.4,1.2,-.3,150,(MOHN,WEISS)),(15.,-61.4,2.8,1.2,.4,130,(GELB,WEISS)),(.5,-55.2,3.,.9,1.5,120,(WEISS,BLAU))):
    beet(x,d,l,w,k,n,ton)
hecke([(-22.,15.4),(-17.,15.9),(-11.,15.5)],.52,AHORN)   # lower edge of the water tower gardens
pflanzen()

# --- People and lamps ------------------------------------------------------------------------------------------------------

group('21  •  Leute')
r = Random(1631)
kleider = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
leute = []
for m in steps(-24.,-3.,1.2)+steps(3.,16.,1.1)+steps(18.,36.,1.4):    # on the walks by the river
    if r.random() < .75:
        x, d, _ = ufer(m+r.uniform(-.4,.4),r.uniform(.6,1.5))
        leute.append((x,d,.065,r.choice((1,1,2,2,3))))
for u in steps(-10.,17.,1.5):                                  # on the bridge
    for s in (-1,1):
        if r.random() < .62 and not (s < 0 and -8. < u < -5.6):
            leute.append((*bruecke(u+r.uniform(-.4,.4),s*1.04),FAHRBAHN+.075,r.choice((1,2,2))))
for linie,o,von,bis in ((OSTEN,1.03,1.4,22.),(WESTEN,1.03,2.,17.)):
    for s in steps(von,bis,1.7):
        for t in (-1,1):
            if r.random() < .5:
                x, d, _ = linie.at(s+r.uniform(-.5,.5),t*o)
                leute.append((x,d,hoehe(x,d)+.075,r.choice((1,2))))
for w,b_ in wege[1:]:
    for s in steps(.8,w.length-.8,2.3):
        if r.random() < .55:
            x, d, _ = w.at(s,r.uniform(-.6,.6)*b_)
            if abs(x) < 22.:
                leute.append((x,d,hoehe(x,d)+.05,r.choice((1,2,2,3))))
for u,v in ((-2.6,.2),(-1.2,.5),(1.9,.4),(2.4,1.9),(-3.,-1.6),(4.6,-.6),(.2,-2.3),(1.6,-2.4),(3.4,-2.6)):
    leute.append((*burg(u,v),HOF+.04,r.choice((1,2,2,3))))
for u,v in ((-3.2,6.),(-1.4,7.),(.4,6.4),(2.2,7.4),(-2.2,8.8)):
    leute.append((*burg(u,v),1.33,r.choice((2,2,3))))
for x,d,n in ((-13.7,-14.1,3),(-14.9,-11.4,2),(-12.9,-12.4,3),(-13.1,-9.6,2),(-15.,-7.9,3),(-14.7,-9.1,2),(-15.9,-14.8,2),(-16.,-28.4,2),(-16.6,-28.8,2),
              (1.1,-24.6,3),(1.6,-28.6,2),(.9,-31.4,3),(1.7,-37.4,2),(1.2,-44.,3),(2.3,-19.4,2),(-13.9,-42.,2),(-14.6,-46.,3),(14.9,-59.4,2),(8.6,-59.6,3),(1.1,-52.6,2)):
    leute.append((x,d,hoehe(x,d)+.02,n))
strollers('Hallenser',11,leute,kleider,.36)


def radler(p, x, d, z, turn, m):
    """Someone on the Saale cycle path."""
    q = Plot(p,x,d,z,turn)
    for u in (-.14,.14):
        q.tube((u,-.006,.08),(u,.006,.08),.08,'Eisen',n=9)
    for a,c in (((-.14,0,.08),(-.02,0,.2)),((-.02,0,.2),(.11,0,.19)),((-.01,0,.07),(.11,0,.19)),((.11,0,.19),(.14,0,.08)),((-.02,0,.2),(-.01,0,.07))):
        q.tube(a,c,.01,m,n=4)
    q.tube((-.03,0,.23),(.05,0,.4),.045,m,.05,6)
    q.tube((-.02,.02,.23),(.03,.02,.09),.022,'293445',n=4)
    q.tube((.05,0,.36),(.12,0,.25),.016,m,n=4)
    q.vertical(.065,0,.4,.49,.03,'ebad87',.034,6)
    q.vertical(.065,0,.46,.52,.045,('f1e6d2','c9503f')[int(10*abs(x))%2],.02,6)


def schwan(p, x, d, turn, k=1.):
    q = Plot(p,x,d,WASSER,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),b_*sin(j*pi/4),z) for j in range(8)] for u,a,b_,z in
             ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],'Tram weiß')
    for a,c in (((.14,.08),(.2,.2)),((.2,.2),(.17,.31)),((.17,.31),(.2,.37)),((.2,.37),(.28,.35))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.026,'Tram weiß',.024,n=6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'d9762e',.006,n=5)


b = city_parts()
for m,s in ((-16.,1),(-28.,-1),(-29.2,-1),(-36.,1)):
    x, d, h = ufer(m,2.9,1)
    radler(b,x,d,hoehe(x,d)+.05,h+(0. if s > 0 else pi),r.choice(('b8483a','35557a','e2ad55','5e7f63')))
for m,s in ((-20.,1),(-12.,-1),(8.,1),(23.,-1)):
    x, d, h = ufer(m,1.1)
    radler(b,x,d,.065,h+(0. if s > 0 else pi),r.choice(('b8483a','35557a','e2ad55')))
for x,d,k in ((-13.2,-12.9,.3),(1.6,-24.,1.),(1.2,-33.4,.6),(1.9,-39.2,.1),(-14.2,-48.6,.4)):        # on the grass
    q = Plot(b,x,d,hoehe(x,d)+.02,k)
    q.block(0,0,.008,.62,.5,.016,r.choice(('b8483a','35557a','e2ad55')))
    for a in range(3):
        c = 2.1*a+k
        mensch(q,.2*cos(c),.17*sin(c),.02,r.choice(kleider))
for x,d,k in ((-.7,-24.2,2.2),(-.4,-25.,1.7),(-.9,-26.,2.4),(6.4,-7.2,.6),(5.8,-6.4,1.2),(-10.,-37.,.4),(-10.3,-38.1,.9)):
    schwan(b,x,d,k,r.uniform(1.05,1.25))
q = Plot(b,*ufer(5.6,-.7,1)[:2],0.,ufer(5.6,0.,1)[2])            # the jetty of the Krug with its rowing boats
q.block(0,0,-.16,2.2,.5,.08,'Holz')
for u in (-1.,0.,1.):
    q.vertical(u,.2,-1.2,.2,.04,'Holz',n=6)
for u,m in ((-.7,'c9503f'),(.75,'f1ece0')):
    x, d = q.point(u,.55)[:2]
    kahn(b,x,d,q.turn+.1*u,1.4,m,0)
b.draw('Radler, Schwäne und Boote',0,0,0)

group('22  •  Laternen')


def laterne(p, x, d, z, h=1.2, watt=0., r_=.07, m='Eisen'):
    """A street lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.09*h,.04,m,.026,8)
    p.vertical(x,d,z+.09*h,z+.88*h,.018,m,.012,6)
    lathe(p,x,d,[(z+.86*h,.35*r_),(z+.89*h,.85*r_),(z+.89*h+1.15*r_,r_),(z+.89*h+1.9*r_,.75*r_)],'opal',8)
    lathe(p,x,d,[(z+.89*h+1.9*r_,1.1*r_),(z+.89*h+2.5*r_,.3*r_)],m,8)
    if watt:
        lichter.append(((x,d-.02,z+.84*h),watt))


b = city_parts()
for u in (-9.4,-3.4,2.8,9.,15.2):
    for s in (-1,1):
        laterne(b,*bruecke(u+.7*s,s*.96),FAHRBAHN+.075,1.15,24. if s > 0 or u in (-3.4,9.) else 0.)
for i,m in enumerate(steps(-23.6,-4.4,3.2)):
    x, d, _ = ufer(m,.55)
    laterne(b,x,d,.06,1.1,24. if i%2 == 0 else 0.)
for i,m in enumerate(steps(4.4,15.4,2.75)):
    x, d, _ = ufer(m,.5)
    laterne(b,x,d,.06,1.05,24. if i%2 == 0 else 0.)
for i,m in enumerate(steps(18.6,36.,3.4)):
    x, d, _ = ufer(m,.5)
    laterne(b,x,d,.06,1.05,22. if i in (1,3) else 0.)
for i,m in enumerate(steps(-46.,-12.,5.4)):
    x, d, _ = ufer(m,3.75,1)
    laterne(b,x,d,hoehe(x,d)+.02,1.2,26. if i%2 else 0.)
for m in (-31.,-38.,-45.):
    x, d, _ = ufer(m,2.9)
    laterne(b,x,d,hoehe(x,d)+.02,1.2,26. if m > -40. else 0.)
for x,d in ((-14.5,-16.6),(-15.7,-12.4),(-13.5,-8.6),(-18.3,-13.),(-18.6,-3.9),(-11.3,-5.2)):
    laterne(b,x,d,hoehe(x,d)+.03,1.15,24.)
for linie,von,bis,o in ((OSTEN,3.5,22.,1.05),(WESTEN,4.,16.,1.05)):
    for i,s in enumerate(steps(von,bis,3.1)):
        x, d, _ = linie.at(s,o*(-1)**i)
        laterne(b,x,d,hoehe(x,d)+.07,1.3,26. if i%2 == 0 else 0.)
for i,s in enumerate(steps(3.,32.,4.2)):
    x, d, _ = GASSE.at(s,.72*(-1)**i)
    laterne(b,x,d,hoehe(x,d)+.02,1.15,26. if i%2 == 0 else 0.)
for i,s in enumerate(steps(2.,20.,4.4)):
    x, d, _ = TAL.at(s,.8*(-1)**i)
    laterne(b,x,d,hoehe(x,d)+.07,1.15,26. if i%2 else 0.)
for u,v,z in ((-2.6,-.4,HOF),(2.6,1.6,HOF),(-3.4,7.4,1.3),(-.6,6.8,1.3)):
    laterne(b,*burg(u,v),z+.04,1.,22.)
b.draw('Laternen',0,0,0)
for p_,watt in lichter:
    lamp('Saale • Laterne',xyz(*p_),watt,.1,'ffc47c')


def strahler(name, von, auf_, watt, size=.3, tint='ffcf9c'):
    lamp(name,xyz(*von),watt,size,tint,xyz(*auf_))


for (m,t),(u,v,z),watt in (((4.6,.2),(-3.8,-2.8,4.4),52.),((8.,.15),(-.6,-3.2,4.6),62.),((11.4,.15),(2.4,-3.3,4.6),38.),((14.4,.2),(4.6,-2.6,4.6),32.)):
    x, d, _ = ufer(m,t)
    strahler('Burg • Strahler',(x,d,1.3),(*burg(u,v),z),watt)
strahler('Burg • Strahler',(*burg(-7.6,-3.4),1.6),(*burg(-4.6,1.),6.2),90.)
strahler('Burg • Strahler',(*burg(-2.4,-1.6),HOF+.3),(*burg(-4.1,1.),7.4),40.)
strahler('Burg • Strahler',(*burg(1.4,.4),HOF+.2),(*burg(1.4,-3.),HOF+1.4),34.)
strahler('Burg • Fenster',(*burg(.1,-4.35),HOF+.13),(*burg(1.21,-3.),HOF+1.34),11.,.44,'ffcd93')
strahler('Burg • Tor',(*burg(-4.67,-1.54),HOF+.23),(*burg(-4.59,.41),HOF+2.71),17.,.33,'ffdaae')
strahler('Burg • Strahler',(*burg(-8.6,9.),1.6),(*burg(-5.,10.4),3.6),60.)
strahler('Petrus • Strahler',(*kirche(-2.,-3.2),3.2),(*kirche(-.6,-1.7),5.4),42.)
strahler('Petrus • Strahler',(*kirche(2.5,.2),3.2),(*kirche(1.,1.6),6.),42.)
for x,d,z in ((*ufer(4.8,1.8,1)[:2],1.),(*ufer(7.2,1.9,1)[:2],1.),(*bruecke(14.4,3.),3.1)):
    lamp('Biergarten • Licht',xyz(x,d,z),26.,.25,'ffc27a')

# --- The town, Halle-Neustadt and the plain -----------------------------------------------------------------------

group('30  •  Altstadt und Paulusviertel')


def roter_turm(k):
    """The free-standing Red Tower, 84 m: a square shaft, two octagons for the bells and a spire in steps."""
    b = city_parts()
    q = Plot(b,0,0,0,0,k)
    q.block(0,0,17.,13.,13.,36.,'c9b699')
    for z in (12.,24.,35.):
        q.block(0,0,z,14.,14.,1.1,'ddceb2')
    for s in range(4):
        f = Plot(q,0,0,0,s*pi/2)
        for z,h in ((15.,7.),(26.4,7.)):
            f.face([(a,-6.62,z+c) for a,c in ((-1.3,0),(1.3,0),(1.3,.75*h),(0,h),(-1.3,.75*h))],'smoke')
        for t in (-1,1):
            f.block(t*5.9,-6.7,17.,1.6,.9,34.,'b8a486')
    r = 5.6/cos(pi/8)
    lathe(q,0,0,[(35.,r),(48.,r)],'cbb798',8,pi/8)
    lathe(q,0,0,[(41.2,r+.7),(42.2,r+.7)],'ddceb2',8,pi/8)
    lathe(q,0,0,[(47.4,r+1.1),(48.6,r+1.1)],'ddceb2',8,pi/8)
    for s in range(8):
        f = Plot(q,0,0,0,s*pi/4)
        for z in (36.4,42.8):
            f.face([(a,-5.72,z+c) for a,c in ((-1.2,0),(1.2,0),(1.2,3.),(0,4.3),(-1.2,3.))],'honey')
    lathe(q,0,0,[(48.6,r+.3),(53.,.66*r),(53.6,.74*r),(58.,.5*r),(58.6,.58*r),(63.,.36*r),(63.6,.42*r),(78.,.5)],'Kupfer',8,pi/8)
    for s in range(4):
        a = pi/4+s*pi/2
        x, y = 7.*cos(a), 7.*sin(a)
        lathe(q,x,y,[(34.,1.5),(41.,1.5),(41.6,2.),(54.,.12)],'Kupfer',6)
    lathe(q,0,0,[(77.,.6),(78.6,1.7),(80.2,.6),(84.,.12)],'Gold',8)
    return b


def marktkirche(k):
    """The Market Church: u runs west. The Blue Towers stand in the west, the Hausmann towers with their bridge in the east."""
    b = city_parts()
    q = Plot(b,0,0,0,0,k)
    q.block(0,0,11.,62.,25.,24.,'d8c7a6')
    for s in (-1,1):
        q.face([(-31.*s,-s*13.6,22.4),(31.*s,-s*13.6,22.4),(31.*s,0,42.),(-31.*s,0,42.)],'a2523a')
        q.face([(s*31.,-s*12.5,22.),(s*31.,s*12.5,22.),(s*31.,0,42.)],'d8c7a6')
        f = Plot(q,0,0,0,0 if s > 0 else pi)
        for i in range(8):
            f.face([(-26.6+7.6*i+a,-12.7,c) for a,c in ((-1.5,6.),(1.5,6.),(1.5,16.),(0,19.),(-1.5,16.))],'amber')
    for v in (-10.5,10.5):
        q.block(36.,v,20.,9.4,9.4,42.,'cdbb9b')                       # the Blue Towers
        r = 4.5/cos(pi/8)
        lathe(q,36.,v,[(40.,r),(53.,r)],'b9694c',8,pi/8)
        for z in (21.,40.6,52.6):
            lathe(q,36.,v,[(z,6.9 if z < 41. else r+.6),(z+1.,6.9 if z < 41. else r+.6)],'e3d6bb',4 if z < 41. else 8,pi/4 if z < 41. else pi/8)
        lathe(q,36.,v,[(53.4,r+.35),(58.,.72*r),(83.,.2)],'5c6b82',8,pi/8)
        lathe(q,36.,v,[(81.,.5),(82.6,1.),(84.2,.3),(87.,.1)],'Gold',6)
        q.block(-36.,v,20.,9.,9.,42.,'d3c2a2')                        # the Hausmann towers
        r = 4.3/cos(pi/8)
        lathe(q,-36.,v,[(40.,r),(49.,r)],'efe3cb',8,pi/8)
        lathe(q,-36.,v,[(40.6,6.8),(41.6,6.8)],'e3d6bb',4,pi/4)
        lathe(q,-36.,v,[(48.6,r+.7),(49.4,r+.7),(51.6,r+.3),(54.4,.5*r),(55.2,.42*r),(58.4,.42*r),(58.8,.62*r),(61.,.3*r),(66.,.1)],'Kupfer',8,pi/8)
        for x,z0 in ((36.,42.4),(-36.,41.8)):
            for s in range(8):
                f = Plot(q,x,v,0,s*pi/4)
                f.face([(a,-4.62,z0+c) for a,c in ((-1.,0),(1.,0),(1.,4.4),(0,6.),(-1.,4.4))],'honey')
    q.block(-36.,0,41.7,3.,13.,1.4,'e3d6bb')                          # the bridge of the watchman
    for t in (-1,1):
        q.block(-36.+t*1.4,0,43.,.3,13.,1.4,'cdbb9b')
    return b


def pauluskirche(k):
    """Brick Gothic with a stout tower over the crossing and four round stair turrets."""
    b = city_parts()
    q = Plot(b,0,0,0,0,k)
    for w,l in ((34.,14.),(14.,30.)):
        q.block(0,0,6.,w,l,13.,'a9583e')
        t = Plot(q,0,0,0,0 if w > l else pi/2)
        a, c = max(w,l)/2, min(w,l)/2
        for s in (-1,1):
            t.face([(-s*a,-s*(c+.6),12.2),(s*a,-s*(c+.6),12.2),(s*a,0,21.),(-s*a,0,21.)],'6d5049')
            t.face([(s*a,-s*c,12.),(s*a,s*c,12.),(s*a,0,21.)],'a9583e')
            f = Plot(t,0,0,0,0 if s > 0 else pi)
            for i in range(5):
                f.face([((i-2)*a*.38+e,-c-.1,3.+g) for e,g in ((-1.,0),(1.,0),(1.,5.4),(0,7.),(-1.,5.4))],'amber')
    q.block(0,0,20.,12.,12.,30.,'a9583e')
    for s in range(4):
        f = Plot(q,0,0,0,s*pi/2)
        for u in (-2.6,2.6):
            f.face([(u+a,-6.1,23.+c) for a,c in ((-1.1,0),(1.1,0),(1.1,6.),(0,8.),(-1.1,6.))],'smoke')
        a = pi/4+s*pi/2
        x, y = 7.8*cos(a), 7.8*sin(a)
        lathe(q,x,y,[(0.,1.9),(38.,1.9)],'b5644a',8)
        lathe(q,x,y,[(38.,2.3),(46.,.1)],'5e7468',8)
    lathe(q,0,0,[(35.,9.),(60.,.2)],'5e7468',4,pi/4)
    return b


def wasserturm(k):
    """The water tower of 1899: red stone below, yellow brick above, a slate head with a lantern."""
    b = city_parts()
    q = Plot(b,0,0,0,0,k)
    lathe(q,0,0,[(0.,8.6),(8.,7.8)],'a9604a',16)
    lathe(q,0,0,[(8.,7.6),(31.,6.2)],'d3a868',16)
    lathe(q,0,0,[(30.,6.4),(34.,9.),(42.,9.2)],'c08a5a',16)
    lathe(q,0,0,[(41.8,9.9),(42.6,9.9),(47.,5.4),(48.,2.6),(51.,2.6),(54.4,.1)],'5b6470',16)
    for s in range(16):
        f = Plot(q,0,0,0,s*tau/16)
        f.face([(a,-9.2,36.+c) for a,c in ((-.8,0),(.8,0),(.8,3.),(-.8,3.))],'honey')
        if s%2 == 0:
            for z in (12.,20.):
                f.face([(a,-7.5+.06*(z-12.),z+c) for a,c in ((-.6,0),(.6,0),(.6,3.),(-.6,3.))],'smoke')
    return b


def stelle(u, top):
    return town.spot(u,top)


town.hill(-24.,36.,9.5,3.4,8.5)                             # the Reilsberg with the zoo
town.put(roter_turm(.0755),*stelle(2.8,.4585),.2,name='Roter Turm',flood=.34,haze=.1)
town.put(marktkirche(.075),*stelle(5.8,.454),QUER-.17,name='Marktkirche',flood=.34,haze=.12)
town.put(pauluskirche(.084),*stelle(-12.3,.452),.5,name='Pauluskirche',flood=.14,haze=.1)
town.put(wasserturm(.07),*stelle(-16.4,.462),0.1,name='Wasserturm Nord',flood=.3,haze=.12)
for i in range(5):
    town.put(bd.skyscraper(4.5,1.,3.,style='slab',tone='e0dacd'),*stelle(12.6+1.75*i,.4465-.0006*i),.5,name=f'Neustadt • Scheibe {i+1}',haze=.2)


def viertel(x, d):
    u = x*lens.scale(d)
    if hypot((x+24.)/9.5,(d-36.)/8.5) < 1.05:
        return 'copse'
    if u > 12.:
        return 'copse' if d < 32. or 80. < d < 88. else 'estate'
    if d < 30.:
        return 'villas' if u > 2. else ('quarter','villas','quarter','park')[(round(x*.21)+2*round(d*.17))%4]
    if d < 78.:
        return 'old' if 1. < u < 10. and d > 40. else 'quarter'
    return ('estate','villas','park')[round(x*.1+d*.13)%3]


def trocken(x, d):
    return d > (19.8 if x > .6 else NEAR+.2)


town.avenue([(-7.,17.),(-6.4,40.),(-3.,70.),(1.,100.)],2.2)
town.avenue([(-20.,18.),(-13.,42.),(-5.,66.),(6.,96.)],2.2)
town.fill(kinds=viertel,walls=('f1e4c8','e6c993','d9a584','efe7d8','cfc7b8','c98f72','e2dccf'),roofs=('a5533b','8b4a39','b76a4a','5b626b','75645c'),
          roof=('gable','mansard','hip','gable'),leafy=1.5,lit=.3,lamps=4,slabs=(4,5,5,6),where=trocken,apron=.12,fit=True)
town.stats()

group('31  •  Ebene')
bd.plain('Saaleaue',936,near=96.,far=172.,level=town.base(96.)-.05,top=.4015,haze=(.14,.38),paint=60.,cell=(13.,8.),woods=.1,villages=.06,leafy=.7,
         crops=('6a5647','c7b168','7d6551','8f9d54','5d4c40','b8a85f','75894c'))
rand = bd.hills('Merseburger Hügel',[(-31,.3),(-22,.44),(-14,.3),(-6,.2),(2,.28),(9,.2),(16,.3),(24,.42),(31,.34)],d=184.,foot=.402,haze=.42,seed=4)
for u,h,dampf in ((10.1,1.25,1.9),(10.95,1.25,2.2)):          # the power station at Schkopau
    bd.put(bd.cooling_tower(h,steam=dampf),f'Schkopau • Kühlturm {u}',*rand.crest(u)[:2],rand.crest(u)[2]-.25,haze=.3,paint=True)
bd.put(bd.chimney(1.9,bands=None),'Schkopau • Schornstein',*rand.crest(11.7)[:2],rand.crest(11.7)[2]-.2,haze=.3,paint=True)
los = Random(22)
for k,(u,h) in enumerate(((-19.4,1.5),(-18.,1.7),(-16.8,1.4),(-8.4,1.6),(-7.2,1.4),(-1.6,1.5),(-.3,1.7),(1.,1.4),(11.2,1.5),(12.4,1.7),(18.6,1.5),(19.8,1.7))):
    x,d,z = rand.crest(u)
    bd.put(bd.turbine(1.5*h,angle=los.uniform(0,2)),f'Ebene • Windrad {k}',x,d,z-.3,haze=.17,paint=True)
