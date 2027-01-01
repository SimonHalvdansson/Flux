"""Solingen. The Müngsten Bridge over the wooded gorge of the Wupper, seen from a slope above the bridge park.

The camera looks north, along a bearing of 350 degrees: x runs to 80 degrees, d to 350. The railway comes from Schaberg station on the
left rim (332 degrees) and goes on to Remscheid, whose hill closes the picture far on the right (48 degrees). The Wupper flows south,
towards the viewer. The evening sun stands on the left.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 13., 190., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import lathe, rings, strollers
from hillside import TreeSpan, color, foliage

K, NULL = .083, -.3             # scene metres to a real metre of the bridge, and the river below it
DREH = -.055                    # the right-hand end of the bridge stands a little nearer
OBEN, UNTEN = -.3, -.82         # the river above and below the weir
DUNST = 4.,0.,26.,.13           # the air over the gorge behind the bridge
los = Random(1897)
lens = bd.Lens()

for name,tone,shade in (
        ('Weg','d6c6a6','b5a27f'), ('Schotter','8f867d','68615b'), ('Beton','c9c2b4','a59e90'), ('Beton dunkel','a39c8f','7f786c'), ('Werkstein','cbc1ae','a79b89'),
        ('Sand','dcc99f','bfa97e'), ('Putz','f4efe5','dcd4c5'),
        ('Putz creme','efe3c9','d5c5a2'), ('Ufer','8b815f','666a41'), ('Hecke','41602f','2c4522'), ('Asphalt','85817c','6a6662')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
surface('Stahl','97a4a9',.5,.2,('747f85',(1.7,1.7,1.7),.004))
surface('Stahl hinten','69777f',.55,.2,('515d64',(1.7,1.7,1.7),.004))
surface('Schiene','a59c94',.4,.5)
surface('Eisen','33393c',.5,.3)
surface('Cortenstahl','a4552e',.75,.1,('6f3520',(1.1,1.1,.5),.006))
surface('Cortenstahl dunkel','7c3f26',.75,.1,('562a1b',(1.1,1.1,.5),.006))
city_bond(surface('Bruchstein','a99c88',.8,texture=('7f7362',(3.1,3.3,4.),.02)),True)
city_bond(surface('Bruchstein dunkel','857c70',.8,texture=('5f574d',(3.1,3.3,4.),.02)),True)
for name,tone,shade,lage in (('Schieferdach','66717d','4a535f',.075), ('Schieferdach alt','757a80','565c65',.075), ('Schieferdach blau','596779','3f4b5b',.075),
                             ('Schieferwand','687482','4a5563',.055), ('Schieferwand hell','7a8692','5a6673',.055)):
    city_bond(surface(name,tone,.55,texture=(shade,(2.2,2.3,2.9),.009)),course=lage)
for name,tone,shade in (('Hohlpfanne','a9573d','7c3d2b'), ('Hohlpfanne alt','8f5341','673a2e')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
for name,tone,shade in (('Fachwerk','2f2825','1f1a18'), ('Holz','8a6442','614430'), ('Holz hell','bd9465','937047'), ('Holz nass','54402f','382a20')):
    surface(name,tone,.7,texture=(shade,(4.,4.,.8),.01))
surface('Weiß','f8f5ed',.5)
surface('Stroh','d9b860',.9,texture=('b08f3f',(5.,5.,5.),.02))
surface('Laden','2e7049',.55)
surface('Laden hell','4f8d5f',.55)
surface('First','434c57',.5)
surface('Ziegelstein','96594a',.8,texture=('6d3f35',(3.,3.,4.),.01))
surface('Zug rot','cb2a2c',.35)
surface('Seil','4a5054',.45,.4)
surface('Gelb','f0b832',.5)
surface('Rot','cf3f34',.55)
surface('Blau','3573b0',.55)
surface('Laterne','ffdd9e',.3,glow=3.4)
surface('Weißwasser','f3f9f8',.5,texture=('dcebea',(5.,5.,5.),.02))
surface('Wehrwasser','86b0a6',.2)
scheiben = ('cool','smoke','cool','curtain','honey','cool','smoke','amber','curtain','honey')
jacken = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','e07b3c']


class Platz(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at_, self.turn = into, (x,d,z), turn+(into.turn if isinstance(into,Platz) else 0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def local(self, u, v, w=0.):
        x, d, z = self.at_
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.local(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Platz) else p

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)


class Linie:
    """A smooth line through (x, d) points. bei(s, o) lies s metres along it and o metres to its left."""
    def __init__(self, punkte, schritt=.5):
        weg = np.array(bd._walk(punkte,schritt))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])

    def bei(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def lot(self, x, d):
        """The signed distance from the line, positive on its left, and the station of the nearest point."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        off, way = [], []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            weit = np.hypot(*np.moveaxis(r-t[:,:,None]*b,2,0))
            k, i = weit.argmin(1), np.arange(len(part))
            off.append(weit[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            way.append(self.s[k]+t[i,k]*(self.s[k+1]-self.s[k]))
        off, way = np.concatenate(off), np.concatenate(way)
        return (float(off[0]),float(way[0])) if np.ndim(x) == 0 else (off.reshape(np.shape(x)),way.reshape(np.shape(x)))

    def tiefe(self, d):
        """The station where a line that runs along the valley passes the depth d."""
        return float(self.s[int(np.argmin(np.abs(self.p[:,1]-d)))])


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- The lie of the land --------------------------------------------------------------------------------------------------

# The river from below the picture upstream. Its left side is the Solingen bank, on the left in the picture as well.
LAUF = [(-1.,-96.),(-1.,-74.),(-1.4,-60.),(-2.7,-50.),(-4.5,-42.5),(-5.5,-36.4),(-5.,-31.6),(-3.3,-28.5),(-.4,-27.1),(2.5,-25.9),(4.4,-23.8),(5.,-20.6),(4.5,-16.6),
        (3.2,-12.6),(1.8,-8.6),(.6,-4.2),(.1,-.6),(.3,2.4)]
wupper = Linie([*LAUF,(1.8,6.2),(4.6,8.8),(8.6,10.6),(14.,12.4),(22.,15.),(34.,20.)])
WEHR = wupper.tiefe(-13.2)
PAVILLON = -3.5,-20.4,.38       # Haus Müngsten and the way its front is turned
KOTTEN = 7.4,-15.7,.8
SPIEL = 3.1,-47.7
# Houses: place, turn, width, depth, storeys, walls, roof, and the height their ground is levelled to, or None.
HÄUSER = [
    (6.7,-45.6,-.32,3.,2.1,2,'schiefer','mansarde',None), (9.1,-37.6,-.5,2.5,1.9,2,'fachwerk','krüppel',.1), (12.,-43.6,-.42,2.6,2.,2,'schiefer','sattel',1.15),
    (11.2,-31.,-.62,2.5,1.9,2,'schiefer','krüppel',1.), (14.3,-36.6,-.5,2.6,2.,2,'fachwerk','sattel',2.35),
    (-6.9,-13.6,.3,2.6,1.9,2,'schiefer','krüppel',None), (-9.5,-16.4,.2,2.4,1.9,2,'fachwerk','sattel',None), (-13.4,-13.8,.32,2.5,1.9,2,'schiefer','sattel',None),
    (-16.6,-21.6,.2,2.7,2.,2,'fachwerk','krüppel',None), (-10.7,-27.1,.62,2.5,1.9,2,'schiefer','sattel',None), (-16.2,-27.4,.75,2.4,1.9,2,'schiefer','mansarde',None),
    (-11.,-33.4,-.95,2.7,1.9,1,'scheune','sattel',None), (-16.4,-34.4,.35,2.7,2.,3,'schiefer','krüppel',None), (-11.2,-39.6,.42,2.5,1.9,2,'schiefer','mansarde',None),
    (-16.3,-42.2,.72,2.4,1.9,2,'fachwerk','sattel',None), (-10.7,-48.6,.22,2.7,2.,2,'fachwerk','krüppel',None), (-15.8,-50.6,.5,2.6,1.9,2,'schiefer','sattel',None),
    (-4.5,-3.9,.35,2.3,1.7,2,'fachwerk','sattel',None), (-6.4,-6.8,.5,2.5,1.8,2,'schiefer','sattel',None), (4.9,-4.4,-.4,2.2,1.7,2,'schiefer','sattel',None)]


def größe(d):
    """Trees, houses and people get smaller towards the bridge, which is drawn at a smaller scale than the park."""
    return float(np.interp(d,(-50.,-32.,-16.,-6.,5.),(1.,.93,.8,.68,.52)))


def halb(s):
    """Half the width of the river at a station."""
    return np.interp(np.asarray(s)-WEHR,(-80.,-54.,-42.,-30.,-18.,-9.,-2.,0.,4.,7.,13.,20.,28.,44.),(2.8,2.6,2.4,2.25,2.1,2.1,2.2,2.15,1.95,1.6,1.3,1.2,1.1,1.05))


def spiegel(s):
    """The level of the water at a station."""
    return np.where(np.asarray(s) > WEHR,OBEN,UNTEN)


def hang(t):
    """The section of the gorge below the bridge, t metres from the foot of the slope."""
    return np.interp(t,(0.,1.,2.,3.8,5.,8.6,9.8,13.3,14.5,16.,17.6,20.,28.),(0.,.2,.68,1.5,2.1,4.2,4.85,6.5,7.,7.7,8.05,8.2,8.3))


def fuss_links(d):
    return np.interp(d,(-70.,-50.,-36.,-24.,-17.,-12.,-8.,-4.,0.,6.),(-12.6,-12.2,-12.,-11.4,-10.6,-8.,-5.8,-4.,-3.3,-2.6))


def fuss_rechts(d):
    return np.interp(d,(-70.,-50.,-40.,-32.,-24.,-17.,-12.,-8.,-4.,0.,6.),(9.2,9.,8.8,8.8,9.4,9.6,7.9,5.8,4.2,3.4,3.1))


def brückenplan(x, d):
    """Place in the axes of the bridge, in scene metres."""
    return x*cos(DREH)+d*sin(DREH), d*cos(DREH)-x*sin(DREH)


def im_plan(x, d, ort):
    """Place in the axes of a building."""
    a, b, t = ort
    return (x-a)*cos(t)+(d-b)*sin(t), (d-b)*cos(t)-(x-a)*sin(t)


BAHN = 8.46                     # the formation of the railway on both rims


def relief(x, d):
    """The height of the ground."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    o, s = wupper.lot(x,d)
    a = np.abs(o)-halb(s)
    # On the Solingen side the gorge opens in front of the bridge and lets the evening sun in. The other side stays steep.
    links = np.interp(d,(-70.,-45.,-30.,-20.,-12.,-6.,-1.,9.,13.,17.),(.3,.3,.27,.27,.42,.76,1.,1.,.85,.7))*hang(fuss_links(d)-x)
    links = np.maximum(links,.85*hang(a-1.2)*weich((d-3.)/3.)*(o > 0.))
    rechts = np.interp(d,(-70.,-48.,-36.,-24.,-12.,0.,9.),(.5,.56,.72,.88,.97,1.,.9))*hang(x-fuss_rechts(d))
    z = np.interp(d,(-70.,-45.,-24.,-15.,-11.,-4.,6.),(-.36,-.3,-.22,-.12,.06,.28,.32))+np.maximum(links,rechts)
    z = z+.05*np.sin(.7*x+.4*d)*np.sin(.5*d-.3*x)
    # The railway runs out onto both rims.
    u, v = brückenplan(x,d)
    damm = BAHN-np.hypot(np.maximum(0.,19.1-np.abs(u)),np.maximum(0.,np.abs(v)-.75))/1.2
    z = np.maximum(z,damm)
    for ort,breit,tief,höhe in EBEN:
        u, v = im_plan(x,d,ort)
        w = weich(1-np.hypot(np.maximum(0.,np.abs(u)-breit/2),np.maximum(0.,np.abs(v)-tief/2))/1.1)
        z = z*(1-w)+höhe*w
    ufer = spiegel(s-.4)-.05
    t = weich(a/1.15)
    z = np.where(a > 0.,ufer*(1-t)+z*t,ufer+np.maximum(.9*a,-.7))
    # The broad steps by the pavilion are cut into the bank.
    u, v = im_plan(x,d,PAVILLON)
    return np.where((np.abs(u) < 3.75) & (v < -2.7) & (v > -5.9),np.minimum(z,-1.05),z)


EBEN = []
EBEN = [((x,d,t),w*größe(d)+.5,l*größe(d)+.5,float(relief(x,d)) if höhe is None else höhe) for x,d,t,w,l,_,_,_,höhe in HÄUSER]
EBEN += [(PAVILLON,7.4,5.,-.12), ((-7.6,-22.6,.38),2.6,3.6,-.12), (KOTTEN,2.6,2.6,-.05), ((-6.93,-.75,DREH),1.5,1.3,1.2), ((6.93,-1.5,DREH),1.5,1.3,1.2)]


def raster(*teile):
    q = np.unique(np.round(np.concatenate([np.arange(*p) for p in teile]),3))
    return q[np.concatenate([[True],np.diff(q) > .15])]


# The sheet of ground ends behind the first wooded crest, a little farther away in the middle than under the rims.
XS = raster((-30.,-18.,.66),(-18.,-9.,.42),(-9.,9.,.34),(9.,16.,.45),(16.,30.,.66))
DS = raster((-66.,-28.,.46),(-28.,-10.,.34),(-10.,4.01,.4))
ENDE = np.interp(XS,(-30.,-16.,-10.,-6.,-3.,0.,3.,5.4,7.6,9.,14.,30.),(7.,6.6,6.2,7.4,10.,12.2,12.8,12.6,9.6,7.4,6.2,6.))
HINTEN = 26
DD = np.array([np.concatenate([DS,DS[-1]+(e-DS[-1])*np.arange(1,HINTEN+1)/HINTEN]) for e in ENDE])
XX = np.repeat(XS[:,None],DD.shape[1],1)
ZZ = relief(XX,DD)


def grund(x, d):
    """The height of the ground."""
    return float(relief(x,d)) if np.ndim(x) == 0 else relief(x,d)


FELSEN = (11.9,-13.6,1.), (15.4,-10.6,1.3), (12.6,-24.8,.95), (18.6,-18.,1.3), (-9.4,-8.6,.95), (-14.4,-9.4,1.2), (10.4,-4.8,.8), (-19.2,-12.,1.2)   # slate outcrops: place and size
LICHTUNG = (-20.6,.2,2.5,2.3), (13.6,-19.6,2.3,2.7), (17.4,-28.,2.,2.4), (-12.4,-5.2,1.5,1.2), *((x,d-.3*g,1.25*g,1.1*g) for x,d,g in FELSEN)


def waldig(x, d):
    """1 where the woods stand, 0 on meadows and in clearings."""
    o, s = wupper.lot(x,d)
    links, rechts = fuss_links(d)-x, x-fuss_rechts(d)
    w = np.where(d > 3.6,weich((np.abs(o)-halb(s)-1.)/.6),np.maximum(weich((rechts-.7)/.9),weich((links-.7)/.9)*weich((d+13.6)/1.6)))
    w = np.maximum(w,weich((-17.2-x)/1.2)*weich((d+58.)/3.))
    for a,b,p,q in LICHTUNG:
        w = w*weich((np.hypot((x-a)/p,(d-b)/q)-.8)/.4)
    u, v = brückenplan(x,d)
    return w*np.where(np.abs(u) < 19.6,1-weich((v+2.2)/.5)*weich((1.6-v)/.5),1.)


# --- Ground and water -----------------------------------------------------------------------------------------------------

group('09  •  Tal der Wupper')


def boden():
    """Meadow with drier patches, and the brown floor of the woods."""
    g = bd._Graph(surface('Grund','7e9b4c',.92,texture=('5a7639',(2.4,2.6,3.),.025)))
    base = g.bs.inputs['Base Color']
    trocken = g.node('MapRange',g.noise(.35,4.),.42,.7,0.,.7).outputs[0]
    wiese = g.blend(trocken,base.links[0].from_socket,color('a8a65a'))
    laubboden = g.blend(g.node('MapRange',g.noise(1.,4.,(2.2,2.2,2.2)),.34,.66).outputs[0],color('4a4a2c'),color('6e7040'))
    g.set(base,g.blend(g.node('Attribute',attribute_name='Wald').outputs['Fac'],wiese,laubboden))
    bd._fade(material('Grund'),DUNST,.1)


boden()
n = DD.shape[1]+1
XG, DG, ZG = (np.concatenate([A,A[:,-1:]+plus],1) for A,plus in ((XX,0.),(DD,.8),(ZZ,-2.4)))
land = mesh('Gorge',[xyz(*q) for q in zip(XG.ravel().tolist(),DG.ravel().tolist(),ZG.ravel().tolist())],
            [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i in range(len(XS)-1) for j in range(n-1)],'Grund',True)
land.data.attributes.new('Wald','FLOAT','POINT').data.foreach_set('value',waldig(XG,DG).astype(np.float32).ravel())


def welle(x, d):
    t = .6*np.sin(.52*d+.7*x)+.5*np.sin(.7*x-.35*d)
    return .012*np.sin(.9*x+2.1*d+t)+.008*np.cos(1.7*x-3.1*d+.7*t)+.004*np.sin(5.2*d+1.6*x+t)


def kante(o):
    """The crest of the weir, a shallow bow that points upstream."""
    return WEHR+.75*(1-(np.asarray(o)/2.2)**2)


def wasser():
    """Two sheets, above and below the weir. Gravel shows near the banks, white water below the weir."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .1
    base = g.bs.inputs['Base Color']
    tief = base.links[0].from_socket
    tief.node.color_ramp.elements[0].color, tief.node.color_ramp.elements[1].color = color('27524a'), color('6f9d88')
    g.set(base,g.blend(g.node('Attribute',attribute_name='Untiefe').outputs['Fac'],tief,color('9a9270')))
    aus = g.nt.nodes['Material Output'].inputs['Surface']
    flocken = g.node('MapRange',g.noise(1.,2.6,(5.2,4.4,1.)),.3,.52,0.,1.).outputs[0]
    anteil = g.node('Attribute',attribute_name='Gischt').outputs['Fac']
    weiss = g.math('MULTIPLY',anteil,g.math('ADD',flocken,g.node('MapRange',anteil,.75,.95,0.,1.).outputs[0],clamp=True),clamp=True)
    g.set(aus,g.node('MixShader',weiss,aus.links[0].from_socket,g.node('BsdfDiffuse',color('f3f8f7')).outputs[0]).outputs[0])
    k = np.linspace(-1.,1.,19)
    for name,reihen in (('Wupper oberhalb',np.concatenate([np.linspace(0.,1.,6)[:-1]*2.,np.arange(2.,wupper.s[-1]-16.-WEHR,.3)])),
                        ('Wupper unterhalb',-np.concatenate([np.linspace(0.,1.,6)[:-1]*2.,np.arange(2.,WEHR-wupper.tiefe(-65.8),.3)]))):
        X, D, S = (np.empty((len(reihen),len(k))) for _ in range(3))
        for i,t in enumerate(reihen):
            for j,q in enumerate(k):
                o = q*(float(halb(WEHR+t))+.42)
                s = WEHR+t+(float(kante(min(2.4,abs(o))))-WEHR-(.45 if t <= 0. else 0.))*max(0.,1-abs(t)/2.)
                X[i,j], D[i,j], _ = wupper.bei(s,o)
                S[i,j] = t
        O = k[None,:]*(halb(WEHR+reihen)+.42)[:,None]
        rand = halb(WEHR+S)-np.abs(O)
        gischt = np.where(S <= 0.,np.exp(-(np.maximum(0.,-S-.5)/2.)**1.3),0.)*(.55+.45*np.clip(1.4+np.sin(4.6*O+1.3*np.sin(1.2*S))+.3*np.minimum(0.,S+1.),0.,1.))
        Z = (OBEN if reihen[1] > 0. else UNTEN)+welle(X,D)
        n = len(k)
        auf = reihen[1] > 0.
        ob = mesh(name,[xyz(*q) for q in zip(X.ravel().tolist(),D.ravel().tolist(),Z.ravel().tolist())],
                  [((i*n+j+1,i*n+j,i*n+n+j,i*n+n+j+1) if auf else (i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j)) for i in range(len(reihen)-1) for j in range(n-1)],'Fjord',True)
        for label,werte in (('Gischt',gischt),('Untiefe',.7*weich(1-rand/.55))):
            ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',werte.astype(np.float32).ravel())


wasser()


def pegel(x, d):
    """The surface of the water where a boat or a bird sits."""
    return float(spiegel(wupper.lot(x,d)[1]))+float(welle(x,d))


def streifen(name, linie, s0, s1, ränder, höhe, m, n=4, schritt=.32):
    """A strip along a line. ränder gives its right and left edge at a station, höhe the height at places, a share across and a station."""
    k = max(2,round((s1-s0)/schritt))
    S, T = np.meshgrid(np.linspace(s0,s1,k+1),np.linspace(0.,1.,n+1),indexing='ij')
    a, b = ränder(S)
    O = a+(b-a)*T
    x, d, u, v = (np.interp(S,linie.s,q) for q in (*linie.p.T,*linie.t.T))
    X, D = x-v*O, d+u*O
    Z = höhe(X,D,T,S)
    return mesh(name,[xyz(*q) for q in zip(X.ravel().tolist(),D.ravel().tolist(),Z.ravel().tolist())],
                [(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1)[::-1] for i in range(k) for j in range(n)],m,True)


def ufer(seite, s0, s1):
    """A bank of bare earth hides the seam between turf and water."""
    def säume(s):
        a, b = seite*(halb(s)-.16), seite*(halb(s)+.42+.07*np.sin(1.7*s)+.04*np.sin(4.1*s))
        return np.minimum(a,b), np.maximum(a,b)
    def lehne(x, d, t, s):
        w, g, t = spiegel(s), relief(x,d), t if seite > 0 else 1-t
        stufen = (w-.16,w+.05,np.maximum(w+.1,g+.02),g-.04)
        z = stufen[0]
        for (t0,t1),a,b in zip(((0.,.3),(.3,.62),(.62,1.)),stufen,stufen[1:]):
            z = np.where(t > t0,a+(b-a)*np.clip((t-t0)/(t1-t0),0.,1.),z)
        return z
    streifen('Bank',wupper,s0,s1,säume,lehne,'Ufer',5)


def am_pavillon(u, v, w=0.):
    x, d, t = PAVILLON
    return x+u*cos(t)-v*sin(t), d+u*sin(t)+v*cos(t), w


TREPPE = sorted(wupper.lot(*am_pavillon(u,-5.4)[:2])[1] for u in (-3.75,3.75))
for seite,strecken in ((-1,((-65.6,None),)),(1,((-65.6,TREPPE[0]),(TREPPE[1],None)))):
    for a,b in strecken:
        ufer(seite,wupper.tiefe(a) if a < 0. else a,b or WEHR-.2)
    ufer(seite,WEHR+.5,wupper.s[-1]-17.)


# --- The bridge -----------------------------------------------------------------------------------------------------------

group('10  •  Müngstener Brücke')
FELD, WEITE = 7.15, 84.         # one panel of the girder, half the span of the arch, in real metres
GURT, TRÄGER = 100., 106.4      # bottom and top of the girder above the river


def ebene(w):
    """Half the distance between the two leaning planes of arch and piers, w metres above the river."""
    return 2.7+(GURT-w)/7


def knoten(u, w, seite):
    """A node of the lattice in the axes of the bridge."""
    return u*K, seite*ebene(w)*K, NULL+w*K


def stab(p, a, b, breit, tief, m, n=(0,1,0), vor=0.):
    """A bar from a to b, breit in the plane with the normal n and tief across it. vor moves it against the normal."""
    a, b, n = Vector(a), Vector(b), Vector(n)
    l = (b-a).normalized()
    n = (n-l*n.dot(l)).normalized()
    s = l.cross(n)*breit/2
    ring = [s-n*(tief/2+vor),-s-n*(tief/2+vor),-s+n*(tief/2-vor),s+n*(tief/2-vor)]
    p.add([tuple(q+r) for q in (a,b) for r in ring],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)


def zug(p, punkte, breit, tief, m, n=(0,1,0)):
    """A bent chord with mitred joints."""
    ps, n, ringe = [Vector(q) for q in punkte], Vector(n), []
    for i,q in enumerate(ps):
        l = [(b-a).normalized() for a,b in zip(ps[max(0,i-1):i+1],ps[max(1,i):i+2])]
        t = sum(l,Vector()).normalized()
        e = (n-t*n.dot(t)).normalized()
        s = t.cross(e)*breit/2/max(.5,t.dot(l[0]))
        ringe.append([tuple(q+s-e*tief/2),tuple(q-s-e*tief/2),tuple(q-s+e*tief/2),tuple(q+s+e*tief/2)])
    p.add([v for r in ringe for v in r],[(4*j+i,4*j+(i+1)%4,4*j+(i+1)%4+4,4*j+i+4) for j in range(len(ringe)-1) for i in range(4)],m)


def kreuz(p, a, b, c, e, m, n=(0,1,0), breit=.052, tief=.026, vor=.012):
    """Two diagonals a-c and b-e. One passes in front of the other."""
    stab(p,a,c,breit,tief,m,n,vor)
    stab(p,b,e,breit,tief,m,n,vor-.032)


def unten(u):
    return 94.5-70.5*(u/WEITE)**2


def oben(u):
    return 99.-56.*(u/WEITE)**2


def pfeiler(p, u0, u1, w0, w1=GURT, felder=None):
    """A trestle: four legs in the two leaning planes, struts and crosses on all sides. w0 gives the foot of each leg."""
    felder = felder or max(1,round((w1-min(w0))/10.5))
    def höhe(i, j):
        return w0[i]+(w1-w0[i])*j/felder
    for s in (1,-1):
        m, n = ('Stahl','Stahl hinten')[s > 0], (0,1,s/7)
        for i,u in enumerate((u0,u1)):
            stab(p,knoten(u,w0[i]-1.,s),knoten(u,w1,s),.1,.1,m,n)
        for j in range(felder):
            if j:
                stab(p,knoten(u0,höhe(0,j),s),knoten(u1,höhe(1,j),s),.062,.05,m,n)
            kreuz(p,knoten(u0,höhe(0,j),s),knoten(u1,höhe(1,j),s),knoten(u1,höhe(1,j+1),s),knoten(u0,höhe(0,j+1),s),m,n)
    for i,u in enumerate((u0,u1)):
        for j in range(felder):
            if j:
                stab(p,knoten(u,höhe(i,j),-1),knoten(u,höhe(i,j),1),.06,.05,'Stahl hinten',(1,0,0))
            kreuz(p,knoten(u,höhe(i,j),-1),knoten(u,höhe(i,j),1),knoten(u,höhe(i,j+1),1),knoten(u,höhe(i,j+1),-1),'Stahl hinten',(1,0,0),.05)


def bogen(p):
    """The arch: two ribs that lean towards each other, deep at the springing and slim at the crown."""
    us = [-WEITE,*(FELD*i for i in range(-11,12)),WEITE]
    for s in (1,-1):
        m, n = ('Stahl','Stahl hinten')[s > 0], (0,1,s/7)
        for f in (unten,oben):
            zug(p,[knoten(u,f(u),s) for u in us],.115,.11,m,n)
        for a,b in zip(us,us[1:]):
            kreuz(p,knoten(a,unten(a),s),knoten(b,unten(b),s),knoten(b,oben(b),s),knoten(a,oben(a),s),m,n)
        for u in us:
            stab(p,knoten(u,unten(u),s),knoten(u,oben(u),s),.064,.058,m,n)
    for f,quer in ((oben,True),(unten,False)):
        for u in us:
            stab(p,knoten(u,f(u),-1),knoten(u,f(u),1),.06,.06,'Stahl hinten',(0,0,1))
        for a,b in zip(us,us[1:]):
            if quer:
                kreuz(p,knoten(a,f(a),-1),knoten(b,f(b),-1),knoten(b,f(b),1),knoten(a,f(a),1),'Stahl hinten',(0,0,1),.05)


def träger(p):
    """The parallel girder below the track, one cross to every panel."""
    n, v = 32, 2.7*K
    for s in (1,-1):
        m = ('Stahl','Stahl hinten')[s > 0]
        z0, z1 = NULL+GURT*K, NULL+TRÄGER*K
        for z in (z0,z1):
            stab(p,(-n*FELD*K,s*v,z),(n*FELD*K,s*v,z),.085,.085,m)
        for i in range(-n,n+1):
            stab(p,(i*FELD*K,s*v,z0),(i*FELD*K,s*v,z1),.055,.055,m)
        for i in range(-n,n):
            a, b = i*FELD*K, (i+1)*FELD*K
            kreuz(p,(a,s*v,z0),(b,s*v,z0),(b,s*v,z1),(a,s*v,z1),m,breit=.05)


def fahrbahn(p):
    """The deck: a trough of ballast for two tracks, with a walkway and a railing on both sides."""
    L, z = 233.*K, NULL+TRÄGER*K+.06
    p.block(0,0,z+.02,2*L,.8,.07,'Stahl')
    p.block(0,0,z+.07,2*L,.6,.04,'Schotter')
    for v in (-.17,.17):
        for s in (-.052,.052):
            p.block(0,v+s,z+.1,2*L,.024,.03,'Schiene')
    for s in (-1,1):
        n = round(2*L/.6)
        for i in range(n+1):
            p.block(-L+2*L*i/n,s*.375,z+.135,.04,.036,.17,'Stahl')
        p.block(0,s*.375,z+.225,2*L,.045,.045,'Stahl')
    return z+.115


def widerlager(p, s):
    """The stone abutment on the rim, where the girder ends."""
    a, w, oben = s*(233.*K+1.), NULL+97.*K, NULL+TRÄGER*K
    p.block(a,0,w-.3,2.,1.02,2*(oben-w)+.02,'Bruchstein')
    p.block(a,0,oben-.24,2.06,1.08,.07,'Werkstein')
    for v in (-.47,.47):
        p.block(a,v,oben+.13,2.06,.12,.28,'Bruchstein')
        p.block(a,v,oben+.295,2.12,.18,.05,'Werkstein')
    for t in (-.93,.93):
        p.block(a+t,-.55,w-.3,.26,.13,2*(oben-w)+.02,'Werkstein')


brücke, sockel = city_parts(), city_parts()
Q, QS = Platz(brücke,0.,0.,0.,DREH), Platz(sockel,0.,0.,0.,DREH)
bogen(Q)
träger(Q)
SOK = fahrbahn(Q)               # top of the rails
boden_w = lambda u, v=0.: (grund(*Q.local(u*K,v*K)[:2])-NULL)/K


def fundament(u, w, s, breit, tief, über=.07):
    """A block of quarry stone under a foot, from below the ground to a little above the end of the steel."""
    x, v, z = knoten(u,w,s)
    unterkante = min(grund(*Q.local(x+a*breit/2,v+b*tief/2)[:2]) for a in (-1,1) for b in (-1,1))-.12
    QS.block(x,v,(z+über+unterkante)/2,breit,tief,z+über-unterkante,'Bruchstein')
    QS.block(x,v,z+über+.025,breit+.07,tief+.07,.05,'Werkstein')


for s in (-1,1):
    for a,b in ((12,14),(20,22),(28,30)):
        u0, u1 = sorted((s*a*FELD,s*b*FELD))
        fuss = [max(boden_w(u,t*8.) for t in (-1,0,1))+4. for u in (u0,u1)]
        pfeiler(Q,u0,u1,fuss)
        for u,w in zip((u0,u1),fuss):
            for t in (-1,1):
                fundament(u,w,t,.3,.3)
    u0, u1 = sorted((s*6*FELD,s*8*FELD))
    pfeiler(Q,u0,u1,[oben(u) for u in (u0,u1)],GURT,2)
    for t in (-1,1):
        fundament(s*(WEITE+3.),unten(WEITE),t,.78,.56,.1)
    widerlager(QS,s)
brücke.draw('Müngstener Brücke',0,0,0)
sockel.draw('Müngstener Brücke • Mauerwerk',0,0,0)


def gleise(s):
    """The two tracks on the embankment behind an abutment."""
    a, b = s*(233.*K+1.9), s*30.
    grid_mesh('Gravel',14,2,lambda i,j: xyz(*Q.local(a+(b-a)*i/14,-.42+.42*j,BAHN+(.13 if j == 1 else .1))),'Schotter')
    p = city_parts()
    q = Platz(p,0,0,0,DREH)
    for v in (-.17,.17):
        for t in (-.052,.052):
            q.block((a+b)/2,v+t,BAHN+.16,abs(b-a),.024,.07,'Schiene')
    p.draw('Gleise',0,0,0)


gleise(-1)
gleise(1)
surface('Kesselschwarz','242830',.44,.29)
surface('Flaschengrün','205345',.52,.14)
surface('Messing','e0a954',.39,.59)
surface('Elfenbein','f9eed4',.57)
glas = surface('Abteilfenster','374a5c',.22,.26,glow=1.71)
glas.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffd080')


def dampflok(q):
    """A tank engine on an excursion to Schaberg. Three coupled drivers and a bogie at either end."""
    schwarz, rot = 'Kesselschwarz', 'Zug rot'
    q.block(0,0,.117,1.54,.272,.058,rot)
    q.block(0,0,.164,1.51,.29,.045,schwarz)
    # Smokebox, boiler bands, water tanks and coal bunker.
    q.tube((-.717,0,.287),(.298,0,.287),.131,schwarz,n=14)
    for u in (-.574,-.318,-.006,.249):
        q.tube((u,0,.287),(u+.016,0,.287),.137,'Stahl hinten',n=12)
    q.tube((-.741,0,.287),(-.709,0,.287),.097,'Eisen',n=12)
    q.block(.44,0,.276,.58,.266,.205,schwarz)
    q.block(.438,0,.386,.36,.237,.128,'Abteilfenster')
    q.block(.438,0,.472,.414,.314,.039,schwarz)
    for s in (-1,1):
        q.block(.022,s*.104,.251,.627,.077,.134,schwarz)
        q.block(.023,s*.143,.297,.614,.008,.012,'Messing')
        for u in (.276,.456,.595):
            q.block(u,s*.122,.396,.026,.041,.134,schwarz)
        q.block(-.549,s*.117,.127,.207,.082,.118,'Eisen')
        q.block(-.766,s*.094,.212,.05,.048,.049,'Laterne')
        q.block(-.791,s*.098,.115,.043,.061,.057,schwarz)
    lathe(q,-.59,0,[(.382,.077),(.443,.05),(.516,.058),(.538,.078)],schwarz,10)
    for u in (-.372,-.115,.095):
        lathe(q,u,0,[(.39,.068),(.444,.063),(.459,.041)],'Messing' if u>0 else schwarz,8)
    for i,u in enumerate((-.694,-.538,-.264,-.041,.182,.504,.646)):
        r=.097 if 2<=i<=4 else .059
        q.tube((u,-.119,r),(u,.119,r),r,'Eisen',n=12)
        for s in (-1,1):
            q.tube((u,s*.111,r),(u,s*.129,r),r*.83,rot,n=10)
            q.tube((u,s*.123,r),(u,s*.147,r),r*.271,'Stahl',n=6)
    for s in (-1,1):
        q.tube((-.598,s*.152,.109),(.193,s*.152,.091),.014,'Stahl',n=4)
    lamp('Lok • Spitzenlicht',xyz(*q.point(-.82,0,.242)),6.,.085,'ffdaa6',xyz(*q.point(-1.89,0,.036)))
    bd.plume('Sonderzug • steam',*q.point(-.59,0,.535),1.63,mouth=.056,lean=2.23,wide=.235,haze=.06,seed=79,paint=False)


def abteilwagen(q, i):
    """Green coaches, arched silver roofs and a dining car with a cream window band."""
    q.block(0,0,.239,1.73,.295,.288,'Flaschengrün')
    q.block(0,0,.177,1.744,.299,.018,'Messing')
    if i==2:
        q.block(0,0,.284,1.735,.308,.166,'Elfenbein')
    roof=[(x,.167*cos(a*pi/8),.378+.079*sin(a*pi/8)) for x in (-.896,.896) for a in range(9)]
    q.add(roof,[(j,j+1,j+10,j+9) for j in range(8)]+[tuple(range(8,-1,-1)),tuple(range(9,18))],'Stahl')
    for s in (-1,1):
        q.block(s*.581,0,.062,.394,.231,.123,'Eisen')
        q.block(s*.735,0,.246,.172,.32,.281,'Flaschengrün')
        q.block(s*.735,0,.285,.119,.334,.116,'Abteilfenster')
        if i==3:
            q.block(.869,s*.106,.168,.029,.04,.047,'Rot')
    for j in range(8):
        q.block((j-3.5)*.159,0,.282,.121,.317,.118,'Abteilfenster' if (j+2*i)%5 else 'cool')
    q.block(-.907,0,.191,.091,.156,.177,'Eisen')


zug_ = city_parts()
T = Platz(zug_,0,0,0,DREH)
dampflok(Platz(T,-2.16,-.17,SOK))
for i in range(4):
    abteilwagen(Platz(T,-.5+1.819*i,-.17,SOK),i)
zug_.draw('Sonderzug zum Brückenfest',0,0,0)


# --- Ridges behind the bridge ---------------------------------------------------------------------------------------------

group('20  •  Bergisches Land')


def rücken(name, profil, d, fuss, **was):
    """Hills whose profile is given in frame metres above the centre of the picture."""
    top = .5-fuss/lens.rise
    return bd.hills(name,[(u,v-fuss) for u,v in profil],d,top,**dict(dict(mist=.07),**was))


ferne = rücken('Bergisches Land',[(-30,5.6),(-22,5.7),(-15,5.35),(-9,5.05),(-4,5.15),(1,4.95),(6,5.05),(11,4.9),(17,5.2),(30,5.4)],170.,3.4,haze=.56,seed=3,detail=.7,canopy=.05,
               woods=('4a6a62','7f9a78'))
remscheid = rücken('Remscheid',[(-30,4.9),(-18,4.7),(-10,4.2),(-3,3.7),(2,3.75),(8,4.4),(11.5,5.2),(15,6.2),(18.5,6.4),(22,6.),(30,5.4)],135.,2.2,haze=.4,seed=8,detail=.7,canopy=.07,
                   woods=('41604a','7b9860'))
mitte = rücken('Wupperberge',[(-30,4.7),(-14,4.1),(-8,3.6),(-4,2.9),(-.5,2.2),(3,2.6),(8,3.6),(15,4.4),(30,4.8)],100.,.6,haze=.27,seed=13,detail=.7,canopy=.1,woods=('38573c','7a9450'))
sporn = rücken('Talsporn rechts',[(-30,-1.4),(-6,-1.4),(-1.5,-.1),(1.,1.),(4,2.),(9,3.1),(15,3.9),(30,4.2)],70.,-2.6,haze=.15,seed=21,detail=.7,canopy=.12,woods=('335031','6f8a42'))
gegenüber = rücken('Talsporn links',[(-30,4.5),(-15,3.9),(-10,3.2),(-6.4,2.1),(-3.4,.9),(-.6,-.2),(3,-1.2),(30,-1.4)],82.,-2.6,haze=.19,seed=34,detail=.7,canopy=.12,woods=('33502f','78914a'))


def krone(p, x, d, z, h, m, spitz):
    """A tree far away: a cone or a rough ball."""
    a, r = los.uniform(0,6.), (.2 if spitz else .4)*h
    reihen = ((0.,.9),(.35,1.),(1.,.05)) if spitz else ((.1,.55),(.42,1.),(.78,.78),(1.,.2))
    rings(p,[[(x+r*k*los.uniform(.8,1.15)*cos(a+tau*i/6),d+r*k*los.uniform(.8,1.15)*sin(a+tau*i/6),z+h*(t-.12)) for i in range(6)] for t,k in reihen],m,False)


FERNWALD = [surface('Fernwald '+h,h,.95,texture=(k,(2.4,2.6,2.8),.03)).name for h,k in
            (('5f7c3d','42592c'),('7a9448','56702f'),('48683c','314a2a'),('93a352','6c7c38'),('355640','243d2e'),('80793f','5f5729'))]


def fernwald(name, kamm, anzahl, links, rechts, h, dunst, unten=.8):
    """Single crowns on a painted ridge, denser along its crest."""
    p, r = city_parts(), Random(7)
    k = kamm.lens.scale(kamm.points[0,0,1])
    for _ in range(anzahl):
        u, t = r.uniform(links,rechts), unten*r.random()**1.5
        if sin(1.1*u+2.*t)+sin(9.*t-.6*u) > 1.15:
            continue            # meadows between the woods
        x, d, z = kamm.slope(u,t)
        spitz = r.random() < .3
        krone(p,x,d,z,r.uniform(.7,1.2)*h/k*(1.2 if spitz else 1.),FERNWALD[4 if spitz else r.choice((0,0,1,1,2,3,5))],spitz)
    bd.put(p,name,0,0,0,haze=dunst,paint=True)


fernwald('Wald am Talsporn',sporn,820,-3.5,15.,.6,.15,1.)
fernwald('Wald gegenüber',gegenüber,820,-18.,2.6,.54,.19,1.)
fernwald('Wald an der Wupper',mitte,1100,-20.,17.,.4,.27,.7)


def gebäude(p, x, d, z, turn, w, l, h, wand, dach, licht):
    """A house far away, with a gable roof and one lit window."""
    q = Platz(p,x,d,z,turn)
    q.block(0,0,h/2-.3*h,w,l,1.6*h,wand)
    for s in (-1,1):
        r = [(-.54*w,s*.56*l,1.08*h),(.54*w,s*.56*l,1.08*h),(.54*w,0,1.08*h+.5*l),(-.54*w,0,1.08*h+.5*l)]
        q.face(r if s < 0 else r[::-1],dach)
        g = [(s*w/2,-l/2,1.1*h),(s*w/2,l/2,1.1*h),(s*w/2,0,1.1*h+.45*l)]
        q.face(g if s > 0 else g[::-1],wand)
    if licht:
        for u in (-.24,.2):
            q.face([(u*w-.09*w,-l/2-.02,.35*h),(u*w+.09*w,-l/2-.02,.35*h),(u*w+.09*w,-l/2-.02,.75*h),(u*w-.09*w,-l/2-.02,.75*h)],'honey')


def stadt_auf_dem_berg():
    """Remscheid: roofs, the tower of the town hall, a water tower, churches and a few blocks of flats on their hill."""
    p, r, k = city_parts(), Random(1808), remscheid.lens.scale(131.)
    for _ in range(230):
        u, t = r.gauss(16.8,2.6), abs(r.gauss(.02,.2))
        if not 11.6 < u < 22.6 or t > .62:
            continue
        x, d, z = remscheid.slope(u,t)
        gebäude(p,x,d,z,r.uniform(-.5,.5),r.uniform(.24,.46)/k,r.uniform(.2,.3)/k,r.uniform(.14,.26)/k,r.choice(('Putz','Putz creme','Schieferwand hell','Putz')),
                r.choice(('Schieferdach','Schieferdach alt','Schieferdach blau','Hohlpfanne','Hohlpfanne alt')),r.random() < .6)
    for u,t,b,h in ((13.6,.03,.5,.75),(14.3,.08,.6,.6),(20.4,.05,.55,.8)):
        x, d, z = remscheid.slope(u,t)
        q = Platz(p,x,d,z,.2)
        q.block(0,0,.4*h/k,b/k,.24/k,1.2*h/k,'Putz')
        for i in range(4):
            for j in range(5):
                m = ('smoke','honey')[r.random() < .4]
                q.face([((-.4+.2*j+a)*b/k,-.13/k,(.18+.2*i+c)*h/k) for a,c in ((0,0),(.12,0),(.12,.11),(0,.11))],m)
    bd.put(p,'Remscheid',0,0,0,haze=.34,paint=True)
    x, d, z = remscheid.slope(16.7,.02)
    bd.put(bd.tower(1.75/k,.34/k,wall='cream',trim='stone',head='tent',cap='copper',storeys=5),'Rathausturm',x,d,z-.2,.15,haze=.32,flood=.7,paint=True)
    x, d, z = remscheid.slope(19.,.02)
    bd.put(bd.tower(1.3/k,.36/k,wall='cream',cap='slate',sides=16,top=1.4,clock=False),'Wasserturm',x,d,z-.2,0,haze=.34,flood=.4,paint=True)
    for u,h in ((15.1,1.15),(18.1,1.05)):
        x, d, z = remscheid.slope(u,.05)
        bd.put(bd.church(h/k,wall='cream',roof='slate',cap='slate',head='needle'),'Stadtkirche',x,d,z-.2,.3,haze=.34,flood=.5,paint=True)


stadt_auf_dem_berg()
for u,h,a in ((-10.6,1.55,.3),(-9.,1.4,1.1),(-7.6,1.5,.7),(-15.8,1.6,.2),(-17.8,1.45,.9),(9.5,1.4,.5)):
    x, d, z = ferne.crest(u)
    bd.put(bd.turbine(h/ferne.lens.scale(d),angle=a),'Windrad',x,d+.3,z-.25,0,haze=.3,paint=True)


def sendemast(h):
    """A lattice mast with red and white bands and a light on top."""
    p = city_parts()
    for i in range(6):
        z0, z1, r0, r1 = i*h/6, (i+1)*h/6, .035*h*(1-.12*i), .035*h*(.88-.12*i)
        p.vertical(0,0,z0,z1,r0,('Rot','Weiß')[i%2],r1,n=5)
    for z in (.5,.62,.74):
        p.block(0,-.03*h,z*h,.09*h,.03*h,.05*h,'Weiß')
    p.vertical(0,0,h,1.2*h,.006*h,'Weiß',n=4)
    return p


x, d, z = remscheid.crest(10.9)
bd.put(sendemast(1.5/remscheid.lens.scale(d)),'Sendemast',x,d,z-.2,0,haze=.34,paint=True)


# --- The woods ------------------------------------------------------------------------------------------------------------

group('30  •  Buchen, Eichen und Fichten')
GRÜN = ('2f4a2d','41662f','5b8238','7aa042','9dba55','4a6a49','6d8f58','8fae6d','b9c062','2a4438','3a5b48','77823d','98994a','6a3730','8d4a3a','a96a48','b7a24c','c9d08a')
laub = Batch([foliage('Laub '+h,h) for h in GRÜN]+[foliage('Krone '+h,h,(k,(7.,7.,7.),.05)) for h,k in
             (('47692f','2c4526'),('3c5b3f','263c2b'),('5c6a33','3d4826'),('5a2f2a','381d1b'),('638b3c','43642a'),('2d4a3b','1c3027'))])
äste, wind = city_parts(), Random(1897)
ARTEN = dict(buche=(0,1,2,3,4,18),eiche=(1,11,11,12,3,20),ahorn=(1,2,3,4,8,22),erle=(9,5,6,6,7,19),birke=(6,7,4,8,17,22),linde=(0,1,2,3,3,18),
             blutbuche=(13,13,14,15,14,21),herbst=(11,12,16,16,8,20),obst=(1,2,3,4,8,22),fichte=(9,10,10,5,5,23))


def büschel(p, r, h, töne, n, blatt, neben):
    """Leaves round the end of a branch, the lit ones on top."""
    for j in range(n):
        a, u = 2.4*j+wind.uniform(-.4,.4), wind.uniform(-.85,1.)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        spitze = p+aus*r*sqrt(1-.8*u*u)+up*h*u
        fuss = p.lerp(spitze,1.08-blatt)
        mitte, t = fuss.lerp(spitze,.52)+up*.1*h*blatt, quer*r*blatt*wind.uniform(.2,.33)
        laub.face([fuss,mitte-t,spitze,mitte+t],wind.choice(töne[1:5] if u > .15 else töne[:2]))
        for _ in range(neben):
            q = p.lerp(spitze,wind.uniform(.35,1.05))
            e = q+(aus*.3+quer*wind.choice((-.42,.42))+up*wind.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*wind.uniform(.13,.2)
            m = q.lerp(e,.34)
            laub.face([m-w,e,m+w],wind.choice(töne[1:5] if u > -.1 else töne[:2]))


def kern(x, d, z, r, h, ton):
    """The dark inside of a crown, so that few leaves close it."""
    n, reihen, dreh = 7, [], wind.random()
    for t in (-.95,-.45,.15,.68,.97):
        reihen.append([xyz(x+r*sqrt(1-t*t)*q*cos(tau*(j+dreh)/n),d+r*sqrt(1-t*t)*q*sin(tau*(j+dreh)/n),z+h*t*(.9+.2*q)) for j in range(n) for q in (wind.uniform(.8,1.16),)])
    for a,b in zip(reihen,reihen[1:]):
        for j in range(n):
            laub.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],ton)


# Sprays, leaves to a spray, their size and the small ones beside them: near, middle and far trees.
FEIN = (18,10,.8,3), (12,8,.9,2), (8,7,1.,2)


def baum(x, d, h, art='buche', breit=1., stufe=1, tief=.32, z=None, stamm='Bark'):
    z = grund(x,d) if z is None else z
    töne, (zweige,n,blatt,neben) = ARTEN[art], FEIN[stufe]
    span = TreeSpan(x,d,z,laub,äste)
    äste.tube((x,d,z-.15),(x,d,z+.44*h),.026*h,stamm,.014*h,5)
    for j in range(zweige):
        t, a = (j+.5)/zweige, 2.4*j+wind.uniform(-.2,.2)
        w = breit*h*.31*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
        c = x+w*cos(a), d+w*sin(a), z+h*(tief+(.88-tief)*t)
        if j%3 == 0 and stufe < 2:
            äste.tube((x,d,z+.36*h),c,.011*h,stamm,.004*h,3)
        k = h*wind.uniform(.16,.2)*(18/zweige)**.36
        büschel(xyz(*c),k*breit,k,töne,n,blatt,neben)
    kern(x,d,z+h*(.5*tief+.45),.225*breit*h,(.45-.5*tief)*h,töne[5])
    span.finish()


def fichte(x, d, h, stufe=1, z=None):
    """A spruce: tiers of drooping boughs round a dark core."""
    z, etagen = grund(x,d) if z is None else z, (9,8,6)[stufe]
    span = TreeSpan(x,d,z,laub,äste)
    äste.tube((x,d,z-.15),(x,d,z+.9*h),.02*h,'Bark',.004*h,5)
    for i in range(etagen):
        t = i/etagen
        r, y = .23*h*(1-t)**.85+.02*h, z+h*(.1+.82*t)
        m = 9 if i < etagen-2 else 6
        for j in range(m):
            a = tau*(j+.5*(i%2))/m+wind.uniform(-.12,.12)
            aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            p = xyz(x,d,y+.09*h)
            e = p+aus*r+up*(-.55*r-.03*h)
            mitte, s = p.lerp(e,.62)+up*.035*h, quer*r*.36
            laub.face([p,mitte-s,e,mitte+s],wind.choice((9,9,10,10,5)))
            if stufe < 2:
                laub.face([p+up*.03*h,mitte+up*.05*h-s*.5,p.lerp(e,.8)+up*.05*h,mitte+up*.05*h+s*.5],10 if j%2 else 5)
    span.finish()


def ernte(name='Crown clusters'):
    global äste
    äste.draw(name+' • Äste',0,0,0)
    äste = city_parts()
    blätter = laub.flush(name)
    if blätter:
        blätter['breeze'] = .3


class Streuung:
    """Places that keep their distance from each other."""
    def __init__(self, seed):
        self.r, self.netz = Random(seed), {}

    def frei(self, x, d, r):
        i, j = int(x//1.5), int(d//1.5)
        return all(hypot(x-a,d-b) >= .5*(r+q) for k in range(-2,3) for l in range(-2,3) for a,b,q in self.netz.get((i+k,j+l),()))

    def setze(self, x, d, r):
        self.netz.setdefault((int(x//1.5),int(d//1.5)),[]).append((x,d,r))


streu = Streuung(350)

# The paths of the park: name of the ground, how high it lies, half its width, and its points.
WEGE = [('Towpath',.05,.42,[(4.4,-5.5),(4.7,-6.9),(6.6,-9.4),(9.1,-12.4),(9.9,-16.),(9.1,-20.4),(7.8,-24.3),(5.2,-28.2),(1.6,-30.7),(-1.1,-33.4),(-2.1,-37.5),(-1.3,-43.5),(.8,-50.),(2.2,-58.),(2.6,-70.)]),
        ('Towpath',.056,.34,[(5.2,-28.2),(6.6,-31.6),(6.9,-36.6),(6.1,-40.6),(3.6,-43.2),(1.,-43.9),(-1.2,-43.3)]),
        ('Towpath',.062,.36,[(5.4,12.6),(3.4,11.2),(1.4,9.4),(-.8,6.8),(-2.,3.4),(-2.,-1.6),(-1.7,-6.),(-.9,-11.),(-.3,-15.),(-.6,-18.6)]),
        ('Towpath',.05,.38,[(-13.7,-22.3),(-10.6,-23.),(-9.1,-24.9),(-8.7,-28.4),(-8.9,-33.),(-9.1,-37.6),(-8.2,-42.6),(-7.3,-46.8),(-5.8,-54.),(-5.,-70.)]),
        ('Road bed',.066,.5,[(-31.,-7.),(-24.,-10.2),(-18.4,-14.4),(-13.8,-19.4),(-13.1,-25.),(-13.3,-32.),(-13.4,-40.),(-13.1,-47.),(-12.4,-55.),(-11.8,-70.)]),
        ('Towpath',.056,.4,[(-14.4,-19.9),(-10.4,-19.4),(-7.4,-18.7),(-3.6,-17.4),(-.8,-16.6)])]
wege = [(m,h,b,Linie(q)) for m,h,b,q in WEGE]


def wegrand(x, d):
    """The distance to the edge of the nearest path."""
    return np.min([np.abs(l.lot(x,d)[0])-b for _,_,b,l in wege],0)


def hausrand(x, d):
    """The distance to the nearest building."""
    q = [np.maximum(np.abs(u)-w/2-.25,np.abs(v)-l/2-.25) for (x0,d0,t),w,l,_ in EBEN for u,v in (im_plan(x,d,(x0,d0,t)),)]
    return np.min(q,0)


# Where the floodlights of the bridge stand, in its axes: place, height above the ground, power and target.
STRAHLER = [(s*u,v,h,w,(s*a,b,c)) for s in (-1,1) for u,v,h,w,(a,b,c) in
            ((6.1,-3.4,.35,150.,(4.9,-.8,5.2)), (2.65,-4.4,.5,210.,(1.9,-.5,7.3)), (8.9,-3.,.35,120.,(8.,-.7,5.6)), (13.4,-2.7,.4,80.,(12.6,-.5,7.)), (6.4,1.9,.3,90.,(5.4,.9,5.2)))]
r, wald = streu.r, []
kandidaten = np.array([(r.uniform(-27.,27.),r.uniform(-58.,13.)) for _ in range(16000)])
o, s = wupper.lot(*kandidaten.T)
gut = (np.abs(kandidaten[:,0]) < np.array([lens.reach(d)+1. for d in kandidaten[:,1]])) & (kandidaten[:,1] < np.interp(kandidaten[:,0],XS,ENDE)-.5)
for u,v,*_ in STRAHLER:
    x, d, _ = Q.local(u,v)
    gut &= np.hypot(kandidaten[:,0]-x,kandidaten[:,1]-d) > 1.
gut &= (waldig(*kandidaten.T) > .55) & (np.abs(o)-halb(s) > 1.) & (wegrand(*kandidaten.T) > .55) & (hausrand(*kandidaten.T) > .75)
for x,d in kandidaten[gut].tolist():
    u, v = brückenplan(x,d)
    k = größe(d)
    h = r.uniform(2.1,3.)*k
    if abs(u) < 19.6 and -5. < v < 0.:
        h = min(h,1.05)         # the feet of the piers stay in sight
    if x < 0. and d > -13.:
        h *= .85
    abstand = .56*h+.12
    if not streu.frei(x,d,abstand):
        continue
    streu.setze(x,d,abstand)
    fleck = sin(.42*x+1.3)+sin(.37*d-.5*x)+r.uniform(-.9,.9)
    art = ('fichte' if r.random() < (.55 if fleck > 1.45 else .07) else r.choice(('eiche','eiche','herbst','birke')) if fleck > .7
           else r.choice(('buche','buche','ahorn','linde')) if fleck > -.7 else r.choice(('erle','buche','erle','blutbuche','birke')))
    wald.append((x,d,h,art))
wald.sort(key=lambda q: q[1])
for i,(x,d,h,art) in enumerate(wald):
    stufe = 0 if d < -26. else 1 if d < -7. else 2
    if art == 'fichte':
        fichte(x,d,1.3*h,stufe)
    else:
        baum(x,d,h,art,r.uniform(.95,1.15),stufe)
    if i%40 == 39:
        ernte()
ernte()
print('BÄUME',len(wald),flush=True)


# --- The river ------------------------------------------------------------------------------------------------------------

group('12  •  Wehr und Schwebefähre')


def wehr():
    """The weir: a smooth sheet bends over the crest, then it breaks up into white water."""
    profil = ((.07,.014),(-.01,.012),(-.1,-.03),(-.2,-.15),(-.32,-.3),(-.46,-.41),(-.7,-.39),(-1.05,-.45),(-1.6,-.5))
    n, b = 44, float(halb(WEHR))+.25
    def ecke(i, j):
        o = -b+2*b*i/n
        t, z = profil[j]
        wild, faden = min(1.,max(0.,(j-2)/3)), sin(6.1*o)+.7*sin(12.7*o+1.1)+.5*sin(21.*o+.4)
        t -= .03*faden*wild*(1. if j < 6 else 2.4)
        x, d, _ = wupper.bei(float(kante(o))+t,o)
        return xyz(x,d,OBEN+z+(1-wild)*float(welle(x,d))+(.014*faden+.028*sin(8.*o+5.*t)*sin(15.*o-3.*t))*wild)
    grid_mesh('Wehr • Überfall',n,3,ecke,'Wehrwasser')
    grid_mesh('Wehr • Weißwasser',n,len(profil)-4,lambda i,j: ecke(i,j+3),'Weißwasser')
    p, r = city_parts(), Random(24)
    for _ in range(95):
        # Flakes of foam drift away from the foot of the weir.
        t = r.random()**1.4
        s, o = WEHR-1.1-6.*t, r.uniform(-1.,1.)*1.9
        a, w = r.uniform(.2,.6)*(1-.5*t), r.uniform(.05,.15)*(1-.55*t)
        pts = [wupper.bei(s+e*a/2,o+f*w/2)[:2] for e,f in ((-1,-.7),(-.2,-1.1),(1,-.2),(.7,.6),(0,1.),(-.9,.5))]
        p.face([(x,d,UNTEN+float(welle(x,d))+.014) for x,d in pts],'Weißwasser')
    p.draw('Wehr • Schaum',0,0,0)


def stein(p, x, d, z, r, h, m='Bruchstein dunkel'):
    a, rr = los.uniform(0,6.), [r*los.uniform(.75,1.2) for _ in range(7)]
    def ring(k, c):
        return [(x+k*q*cos(a+tau*i/7),d+k*q*sin(a+tau*i/7),z+c*los.uniform(.85,1.1)) for i,q in enumerate(rr)]
    rings(p,[ring(1.,-.2),ring(.94,.55*h),ring(.55,h)],m)


for name,tone,shade in (('Fels','8e8a80','6a665e'),('Fels hell','aaa598','868174'),('Fels moosig','76805c','56603f')):
    surface(name,tone,.88,texture=(shade,(2.4,2.6,3.2),.03))
wehr()
p = city_parts()
for side in (-1,1):
    # A wing wall of quarry stone at either end of the weir.
    b = side*(float(halb(WEHR))+.3)
    (x0,d0,_), (x1,d1,_) = wupper.bei(WEHR+1.2,b), wupper.bei(WEHR-1.9,b+side*.1)
    q = Platz(p,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0))
    l = hypot(x1-x0,d1-d0)
    q.block(0,0,-.55,l,.34,1.2,'Bruchstein')
    q.block(0,0,.085,l+.08,.44,.07,'Werkstein')
for i in range(64):
    # Boulders on the gravel below the weir and along both banks.
    s = WEHR+(los.uniform(-7.,-2.2) if i < 34 else los.uniform(-46.,14.))
    if TREPPE[0]-.4 < s < TREPPE[1]+.4 or abs(s-WEHR) < 2.1:
        continue
    o = los.choice((-1,1))*(float(halb(s))-los.uniform(-.15,.35))
    x, d, _ = wupper.bei(s,o)
    stein(p,x,d,float(spiegel(s))-.05,los.uniform(.12,.3),los.uniform(.12,.3),los.choice(('Fels','Fels hell','Fels moosig')))
for t,o,r in ((-1.5,-1.3,.2),(-1.9,.5,.25),(-2.4,-.4,.17),(-3.1,1.3,.24),(-2.9,-1.5,.2),(-12.4,-1.2,.26),(-12.9,-.9,.17)):
    x, d, _ = wupper.bei(WEHR+t,o)
    stein(p,x,d,UNTEN-.06,r,1.1*r,'Fels')
p.draw('Wehr • Steine',0,0,0)


def schwebefähre():
    """The suspended ferry: an open gondola that its passengers pull across the river, hanging from two cables between portals."""
    p, s = city_parts(), wupper.tiefe(-6.5)
    x, d, a = wupper.bei(s)
    q = Platz(p,x,d,0.,a-pi/2)
    b, oben = float(halb(s))+1., 1.72
    for side in (-1,1):
        u = side*b
        g = grund(*q.local(u,0)[:2])
        for v in (-1,1):
            stab(q,(u,v*.46,g-.2),(u,v*.24,oben),.075,.075,'Rot',(1,0,0))
            stab(q,(u+side*.8,v*.46,g-.2),(u,v*.24,oben-.05),.05,.05,'Rot',(0,1,0))
        stab(q,(u,-.33,oben),(u,.33,oben),.08,.09,'Rot',(1,0,0))
        # The landing stage with its steps.
        q.block(u-side*.42,0,.3,.74,.9,.06,'Holz hell')
        for i in range(3):
            q.block(u-side*(.02-.16*i),0,.22-.09*i,.18,.8,.05,'Holz hell')
        for v in (-1,1):
            for t in (.12,.74):
                q.vertical(u-side*t,v*.41,-.7,.62,.025,'Holz',n=5)
            stab(q,(u-side*.1,v*.41,.6),(u-side*.76,v*.41,.6),.03,.03,'Holz')
    for v in (-.24,.24):
        kette = [(-b+2*b*i/8,v,oben-.02-.09*sin(pi*i/8)) for i in range(9)]
        for e,f in zip(kette,kette[1:]):
            q.tube(e,f,.026,'Seil',n=4)
    c, z = -.28, .34
    q.block(c,0,z,1.62,.72,.07,'Holz hell')
    q.block(c,0,z-.05,1.66,.76,.05,'Eisen')
    for v in (-.35,.35):
        for u in (-.79,-.27,.27,.79):
            q.vertical(c+u,v,z,z+.3,.02,'Gelb',n=5)
        for h in (.16,.3):
            stab(q,(c-.79,v,z+h),(c+.79,v,z+h),.035,.03,'Gelb')
    for u in (-.79,.79):
        for v in (-.24,.24):
            q.tube((c+u,v*1.45,z+.3),(c+.8*u,v,oben-.12),.024,'Eisen',n=4)
            q.block(c+.8*u,v,oben-.09,.16,.05,.09,'Eisen')
    q.tube((-b,-.05,z+.42),(b,-.05,z+.42),.02,'Seil',n=4)
    p.draw('Schwebefähre',0,0,0)
    return [q.local(c+u,v,z+.035) for u,v in ((-.55,.05),(-.2,-.12),(.15,.12),(.52,-.05))]


gäste = schwebefähre()


# --- Paths ----------------------------------------------------------------------------------------------------------------

group('13  •  Wege im Brückenpark')
for name,h,b,l in wege:
    streifen(name,l,0.,l.s[-1],lambda s,b=b: (-b-.03*np.sin(2.3*s),b+.03*np.sin(1.9*s+1.)),lambda x,d,t,s,h=h: relief(x,d)+h-.05*np.maximum(0.,np.abs(2*t-1)-.6)/.4,
             'Weg' if name == 'Towpath' else 'Asphalt',6,.34)


# --- Building -------------------------------------------------------------------------------------------------------------

def flach(f, u, y, z, w, h, m):
    """A rectangle in the wall v = y. It stands on z."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def leiste(f, a, b, t, y, m='Fachwerk'):
    """A board from a to b, both (u, z), in the wall v = y."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n, e = -(b[1]-a[1])/l*t/2, (b[0]-a[0])/l*t/2
    f.face([(a[0]-n,y,a[1]-e),(b[0]-n,y,b[1]-e),(b[0]+n,y,b[1]+e),(a[0]+n,y,a[1]+e)],m)


def wände(q, w, l):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length, and the plane of the wall."""
    for k in range(4):
        f = Platz(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,-1)
        if (b[0]-a[0])*(0.-a[0])+(b[1]-a[1])*(-185.-a[1]) > 4.*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, l if k%2 else w, -(w if k%2 else l)/2


def fenster(f, u, y, z, w=.2, h=.3, laden='Laden', rahmen='Weiß', glas=None):
    """A casement with a cross, a surround, a sill and a pair of shutters."""
    glas = glas or los.choice(scheiben)
    flach(f,u,y-.012,z-.025,w+.06,h+.05,rahmen)
    for s in (-1,1):
        for a,b in ((0.,.6),(.66,.34)):
            flach(f,u+s*(w/4+.006),y-.02,z+a*h,w/2-.012,b*h,glas)
    f.block(u,y-.035,z-.035,w+.1,.06,.025,rahmen)
    if laden:
        for s in (-1,1):
            f.block(u+s*(.75*w+.045),y-.022,z+h/2,.46*w,.026,h+.03,laden)


def haustür(f, u, y, m='Laden', w=.27, h=.44):
    f.block(u,y-.02,.06+(h+.14)/2,w+.12,.06,h+.14,'Weiß')
    flach(f,u,y-.056,.08,w,h,m)
    flach(f,u,y-.062,.08+.52*h,.6*w,.34*h,'honey')
    flach(f,u,y-.056,.1+h,w,.07,'honey')
    f.block(u,y-.14,.03,w+.26,.24,.1,'Werkstein')
    f.block(u,y-.3,-.02,w+.36,.18,.1,'Werkstein')


def fachwerk(f, l, y, z, h, n, t=.055):
    """The timbers of one storey: sill, rail, plate, posts, and braces at both ends."""
    for k in (t/2,.44*h,h-t/2):
        flach(f,0.,y-.01,z+k-t/2,l,t,'Fachwerk')
    for i in range(n+1):
        flach(f,min(l/2-t/2,max(-l/2+t/2,-l/2+i*l/n)),y-.014,z,t,h,'Fachwerk')
    for i in range(n):
        a, e = -l/2+i*l/n+.6*t, -l/2+(i+1)*l/n-.6*t
        if i in (0,n-1):
            leiste(f,*(((e,z+.03),(a,z+h-.03)) if i == 0 else ((a,z+.03),(e,z+h-.03))),.9*t,y-.012)
        elif i%3 == 1:
            leiste(f,(a,z+.03),(e,z+.42*h),.8*t,y-.012)
            leiste(f,(e,z+.03),(a,z+.42*h),.8*t,y-.0125)


def satteldach(q, w, l, z, rise, m, wand, walm=0., o=.1):
    """A gable roof with its ridge along u. walm clips this share of the gables, as on a half-hipped roof."""
    a, b, z1 = w/2+.7*o, l/2+o, z+rise
    z0 = z-rise*o/(l/2)
    vc, zc = b*walm, z1-(z1-z0)*walm
    e = a-.8*vc
    for s in (-1,1):
        r = [(-a,s*b,z0),(a,s*b,z0),(a,s*vc,zc)]+([(e,0.,z1),(-e,0.,z1),(-a,s*vc,zc)] if walm else [(-a,0.,z1)])
        q.face(r if s < 0 else r[::-1],m)
        tief = [(-a,s*b,z0-.05),(a,s*b,z0-.05),(a,s*vc,zc-.05),(-a,s*vc,zc-.05)]
        q.face(tief[::-1] if s < 0 else tief,'Holz')
        rand = [tief[0],tief[1],(a,s*b,z0),(-a,s*b,z0)]
        q.face(rand if s < 0 else rand[::-1],'Weiß')
        for u in (-a,a):
            f = [(u,s*b,z0-.05),(u,s*b,z0),(u,s*vc,zc),(u,s*vc,zc-.05)]
            q.face(f if s*u < 0 else f[::-1],'Weiß')
        if walm:
            t = [(s*a,-vc,zc),(s*a,vc,zc),(s*e,0.,z1)]
            q.face(t if s > 0 else t[::-1],m)
            t = [(s*a,-vc,zc-.05),(s*a,vc,zc-.05),(s*a,vc,zc),(s*a,-vc,zc)]
            q.face(t if s > 0 else t[::-1],'Weiß')
        c = min(1.,(zc-z)/rise)
        g = [(s*w/2,-l/2,z),(s*w/2,l/2,z)]+([(s*w/2,l/2*(1-c),z+c*rise),(s*w/2,-l/2*(1-c),z+c*rise)] if walm else [(s*w/2,0.,z1)])
        q.face(g if s > 0 else g[::-1],wand)
        if walm:
            q.tube((s*a,-vc,zc+.004),(s*e,0.,z1),.024,'First',n=4)
            q.tube((s*a,vc,zc+.004),(s*e,0.,z1),.024,'First',n=4)
    q.tube((-e,0,z1+.005),(e,0,z1+.005),.032,'First',n=5)


def mansarde(q, w, l, z, low, high, m, o=.1):
    """A mansard: a steep lower part of height low and a flat hip above it."""
    a, b = w/2+o, l/2+o
    i = .4*low
    e = max(.03,a-i-.8*(b-i))
    reihen = [(a,b,z-.05),(a,b,z),(a-i,b-i,z+low),(a-i+.035,b-i+.035,z+low+.012),(e,.01,z+low+high)]
    rings(q,[[(-p,-r,h),(p,-r,h),(p,r,h),(-p,r,h)] for p,r,h in reihen],m)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*a,t*b,z+.005),(s*(a-i),t*(b-i),z+low),.024,'First',n=4)
            q.tube((s*(a-i),t*(b-i),z+low),(s*e,0.,z+low+high),.024,'First',n=4)
        q.block(0,s*(b+.004),z-.02,2*a,.03,.05,'Weiß')
        q.block(s*(a+.004),0,z-.02,.03,2*b,.05,'Weiß')
    q.tube((-e,0,z+low+high),(e,0,z+low+high),.032,'First',n=5)


def gaube(q, u, y, z, wand, dach, w=.32, h=.27, tief=.5):
    """A gabled dormer whose window stands in the plane v = y."""
    q.block(u,y+tief/2,z+h/2,w,tief,h,wand)
    flach(q,u,y-.01,z+.02,.72*w,h-.01,'Weiß')
    flach(q,u,y-.018,z+.05,.52*w,h-.07,los.choice(('smoke','cool','honey')))
    r = .6*w
    for s in (-1,1):
        t = [(u+s*(w/2+.05),y-.06,z+h-.03),(u+s*(w/2+.05),y+tief+.1,z+h-.03),(u,y+tief+.1,z+h+r-.03),(u,y-.06,z+h+r-.03)]
        q.face(t if s > 0 else t[::-1],dach)
    q.face([(u-w/2,y-.004,z+h-.01),(u+w/2,y-.004,z+h-.01),(u,y-.004,z+h+.78*r)],'Weiß')


def kamin(q, u, v, z0, z1, m='Ziegelstein', w=.15):
    q.block(u,v,(z0+z1)/2,1.2*w,w,z1-z0,m)
    q.block(u,v,z1+.02,1.5*w,1.3*w,.04,'First')
    q.block(u,v,z1+.07,.6*w,.5*w,.08,'Eisen')


def haus(p, x, d, z, turn, w, l, n, art, dach, k):
    """A house of the Bergisches Land: slate or black and white timber framing, white frames, green shutters and a slate roof."""
    q = Platz(p,x,d,z,turn,k)
    s, laden = .53, los.choice(('Laden','Laden','Laden hell'))
    h, wand = .1+s*n, 'Putz' if art == 'fachwerk' else los.choice(('Schieferwand','Schieferwand hell'))
    q.block(0,0,h/2-.3,w,l,h+.6,wand)
    q.block(0,0,-.32,w+.06,l+.06,.86,'Bruchstein')
    ziegel = los.choice(('Schieferdach','Schieferdach alt','Schieferdach blau'))
    rise = .56*l
    sockel_weiß = art == 'schiefer' and los.random() < .5
    if sockel_weiß:
        q.block(0,0,.11+s/2,w+.03,l+.03,s,'Putz')
        q.block(0,0,.13+s,w+.07,l+.07,.045,'Weiß')
    if art == 'schiefer':
        for a in (-1,1):
            for b in (-1,1):
                q.block(a*(w/2-.02),b*(l/2-.02),h/2+.06,.09,.09,h-.13,'Weiß')
        q.block(0,0,h-.03,w+.05,l+.05,.06,'Weiß')
    for j,f,lang,y in wände(q,w,l):
        m = max(2,round(lang/.62))
        if j == 0 and m%2 == 0:
            m += 1
        if art == 'fachwerk':
            for e in range(n):
                fachwerk(f,lang,y,.11+s*e,s-.01,m+1)
        y -= .016
        for e in range(n):
            for i in range(m):
                c = ((i+.5)/m-.5)*lang
                if e == 0 and j == 0 and i == m//2:
                    haustür(f,c,y-.004,laden)
                else:
                    fenster(f,c,y,.26+s*e,laden=laden)
                    if e == 0 and j == 0 and i in (0,m-1):
                        f.block(c,y-.09,.215,.3,.1,.08,'Holz')
                        kasten.append((f.point(c,y-.09,.27),.13*k,.32*k))
        if j%2 and dach != 'mansarde':
            fenster(f,0.,y,h+.1,.18,.26,None if art == 'fachwerk' else laden)
            if art == 'fachwerk':
                for t in (-1,1):
                    leiste(f,(t*lang/2,h+.02),(t*.12,h+.76*rise),.045,y+.004)
                flach(f,0.,y+.0015,h-.02,lang,.045,'Fachwerk')
    giebel = 'Putz' if art == 'fachwerk' else wand
    if dach == 'mansarde':
        mansarde(q,w,l,h,.46*l,.24*l,ziegel)
    else:
        satteldach(q,w,l,h,rise,ziegel,giebel,.4 if dach == 'krüppel' else 0.)
    m = max(1,round(w/1.05))
    for i in range(m):
        gaube(q,((i+.5)/m-.5)*w*.9,-l/2+(-.07 if dach == 'mansarde' else .3),h+(.07 if dach == 'mansarde' else .3),giebel,ziegel)
    kamin(q,los.choice((-1,1))*.27*w,.12*l,h+.5*rise,h+rise+.24)
    return q


# --- Haus Müngsten ----------------------------------------------------------------------------------------------------------

group('14  •  Haus Müngsten')


def schirm(p, x, d, z, m, k=1.):
    q = Platz(p,x,d,z,los.uniform(0,1.),k)
    q.vertical(0,0,0,.98,.018,'Holz hell',n=5)
    lathe(q,0,0,[(.8,.56),(.83,.55),(1.03,.03)],m,8,pi/8)
    q.vertical(0,0,0,.05,.13,'Eisen',n=8)


def tisch(p, x, d, z, k=1., m='Holz hell'):
    q = Platz(p,x,d,z,los.uniform(0,1.5),k)
    q.vertical(0,0,0,.26,.025,'Eisen',n=5)
    lathe(q,0,0,[(.26,.19),(.29,.19)],m,10)
    for a in range(4):
        c, s = cos(a*pi/2), sin(a*pi/2)
        q.block(.32*c,.32*s,.15,.13,.13,.025,'Eisen')
        q.vertical(.32*c,.32*s,0,.15,.03,'Eisen',n=4)
        q.block(.39*c,.39*s,.24,.02+.11*abs(s),.02+.11*abs(c),.18,'Eisen')


def pavillon():
    """The flat pavilion of rusty steel and glass, its terrace, and the broad steps down to the Wupper."""
    p, o = city_parts(), .1
    q = Platz(p,*PAVILLON[:2],0.,PAVILLON[2])
    q.block(0,-.7,o-.55,7.,4.4,1.1,'Beton')
    q.block(-4.62,-.52,o-.35,2.23,3.3,.7,'Holz hell')
    for i in range(6):
        q.block(0,-3.15-.5*i,o-.17*(i+1)-.5,7.,.5,1.,('Werkstein','Beton')[i%2])
        q.block(0,-2.93-.5*i,o-.17*i-.02,7.02,.07,.05,'Beton dunkel')
    for u,i,l in ((-2.3,1,1.5),(.4,2,1.9),(2.4,1,1.2),(-.9,3,1.3),(2.1,4,1.6),(-2.6,4,1.2)):
        q.block(u,-3.12-.5*i,o-.17*(i+1)+.03,l,.3,.06,'Holz hell')
    for s in (-1,1):
        q.block(s*3.74,-4.25,o-.55,.46,2.7,1.1,'Bruchstein')
        q.block(s*3.74,-4.25,o+.03,.54,2.78,.06,'Werkstein')
    # The house: three closed walls, a glass front with its middle doors open, and a floor of oak.
    h = 1.14
    q.block(0,.02,o+.01,5.94,2.34,.03,'Holz')
    q.block(0,1.2,o+h/2,6.04,.1,h,'Cortenstahl')
    q.block(0,1.142,o+.62,5.7,.012,.98,'Putz creme')
    for s in (-1,1):
        q.block(s*2.97,0.,o+h/2,.1,2.3,h,'Cortenstahl')
        f = Platz(q,0,0,0,s*pi/2)
        for c in (-.55,.1):
            flach(f,c,-3.024,o+.2,.34,.8,'honey')
    for i in range(11):
        u = -2.92+.584*i
        q.block(u,-1.14,o+h/2,.05,.07,h,'Cortenstahl dunkel')
        if i in (0,1,4,8,9):
            flach(q,u+.292,-1.13,o+.05,.534,.95,('cool','honey','cool','honey','cool')[i%5])
            q.block(u+.292,-1.14,o+.36,.534,.05,.035,'Cortenstahl dunkel')
    q.block(0,-1.14,o+1.05,5.9,.1,.18,'Cortenstahl')
    q.block(0,-.35,o+h+.09,7.,3.7,.18,'Cortenstahl')
    q.block(0,-.35,o+h+.006,6.8,3.5,.02,'Holz hell')
    q.block(0,-.35,o+h+.185,6.76,3.46,.03,'Schotter')
    for u in (-2.2,0.,2.2):
        q.block(u,.3,o+h+.25,.9,.7,.14,'Cortenstahl dunkel')
        q.block(u,.3,o+h+.33,.8,.6,.02,'cool')
    for u in (-3.2,-1.6,1.6,3.2):
        q.vertical(u,-2.02,o,o+h+.01,.032,'Cortenstahl dunkel',n=6)
    # Inside: a counter with shelves, tables and hanging lamps.
    q.block(1.5,.62,o+.21,2.,.3,.4,'Holz')
    q.block(1.5,.62,o+.43,2.1,.38,.04,'Holz hell')
    for z in (.62,.82):
        q.block(1.5,1.06,o+z,1.8,.14,.025,'Holz')
        for i in range(13):
            q.block(.7+.135*i,1.05,o+z+.06,.05,.05,.09,los.choice(('Laden','Gelb','Rot','Weiß','honey')))
    for u,v in ((-2.3,.2),(-1.2,.6),(-.5,-.3)):
        tisch(q,u,v,o+.03,.9)
    for i in range(6):
        q.vertical(-2.4+.95*i,-.2,o+.92,o+h,.008,'Eisen',n=3)
        lathe(q,-2.4+.95*i,-.2,[(o+.82,.05),(o+.88,.085),(o+.94,.03)],'Laterne',8)
    for u,v,m in ((-5.2,.5,'Rot'),(-4.1,-.2,'Putz'),(-5.1,-1.3,'Putz'),(-4.05,-1.6,'Rot')):
        tisch(q,u,v,o)
        schirm(q,u+.02,v+.02,o,m,1.12)
    for u in (-2.5,-.7,.9,2.6):
        tisch(q,u,-1.75+.12*sin(5*u),o,.95)
    for s in (-1,1):
        q.block(s*3.1,-2.62,o+.14,.6,.4,.28,'Cortenstahl')
        beete.append((q.point(s*3.1,-2.62,o+.28),.26,.34))
    p.draw('Haus Müngsten',0,0,0)
    return q


kasten, beete = [], []          # flower boxes and beds, planted below
Q_HAUS = pavillon()


# --- The grinding cottage ---------------------------------------------------------------------------------------------------

group('15  •  Schleifkotten')


def wasserrad(q, u, v, z, r, b):
    """A water wheel on an axle along u."""
    n = 20
    k = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
    for s in (-1,1):
        c = u+s*b/2
        q.add([(c+t,v+rr*r*a,z+rr*r*e) for t in (-.03,.03) for rr in (.8,1.) for a,e in k],
              [f for i in range(n) for j in ((i+1)%n,) for f in ((2*n+i,3*n+i,3*n+j,2*n+j),(j,n+j,n+i,i),(n+i,n+j,3*n+j,3*n+i),(j,i,2*n+i,2*n+j))],'Holz nass')
        for i in range(8):
            a = tau*(i+.3)/8
            stab(q,(c,v,z),(c,v+.82*r*cos(a),z+.82*r*sin(a)),.06,.04,'Holz',(1,0,0))
    for i in range(18):
        a = tau*(i+.15)/18
        c, s = cos(a), sin(a)
        f = [(u-b/2,v+.74*r*c,z+.74*r*s),(u+b/2,v+.74*r*c,z+.74*r*s),(u+b/2,v+1.05*r*c,z+1.05*r*s),(u-b/2,v+1.05*r*c,z+1.05*r*s)]
        q.face(f,'Holz hell')
        q.face([(x,y+.02*s,h-.02*c) for x,y,h in f[::-1]],'Holz')
    q.tube((u-b/2-.14,v,z),(u+b/2+.35,v,z),.055,'Eisen',n=7)


def schleifkotten():
    """A half-timbered grinding cottage on a storey of quarry stone, with its wheel in the Wupper."""
    p, k = city_parts(), .84
    x, d, t = KOTTEN
    q = Platz(p,x,d,0.,t,k)
    w, l, h0, h = 2.7,2.1,.62,1.2
    q.block(0,0,(h0-1.1)/2,w,l,h0+1.1,'Bruchstein')
    q.block(0,0,(h0+h)/2,w-.06,l-.06,h-h0,'Putz')
    for j,f,lang,y in wände(q,w-.06,l-.06):
        fachwerk(f,lang,y,h0,h-h0,5 if j%2 == 0 else 4)
        for i in range(3 if j%2 else 4):
            c = (i-(1. if j%2 else 1.5))*lang/(3.4 if j%2 else 4.2)
            fenster(f,c,y-.016,h0+.16,.2,.26,None)
            if (j,i) != (3,1) and (j,i) != (0,1):
                fenster(f,c,y-.03,.12,.2,.3,None,'Werkstein')
        if j == 0:
            haustür(f,-lang/8.4,y-.03,'Laden')
            for c,s in ((.86,.27),(.45,.2)):
                # Worn grindstones lean on the wall.
                f.tube((c,y-.2,s-.02),(c,y-.13,s+.01),s,'Werkstein',n=14)
                f.tube((c,y-.206,s-.02),(c,y-.2,s-.02),.05,'Eisen',n=6)
        if j%2:
            fenster(f,0.,y-.01,h+.14,.18,.24,None)
            flach(f,0.,y-.013,h-.03,lang,.06,'Fachwerk')
            flach(f,0.,y-.012,h+.42,.62*lang,.05,'Fachwerk')
            for s in (-1,1):
                leiste(f,(s*.42*lang,h+.03),(s*.2,h+.42),.05,y-.01)
    satteldach(q,w,l,h,1.12,'Hohlpfanne alt','Putz',.32,.13)
    gaube(q,-.6,-l/2+.34,h+.34,'Putz','Hohlpfanne alt',.36,.28)
    gaube(q,.6,-l/2+.34,h+.34,'Putz','Hohlpfanne alt',.36,.28)
    kamin(q,.75,.3,h+.5,h+1.5)
    wasserrad(q,-w/2-.34,-.1,-.06,.98,.42)
    q.block(-w/2-.64,-.1,-.62,.12,.5,1.1,'Bruchstein')
    p.draw('Schleifkotten',0,0,0)
    # The race leaves the river above the weir and runs behind a low wall to the wheel.
    b = -float(halb(WEHR))
    weg = [wupper.bei(WEHR+1.5,b-.45)[:2],wupper.bei(WEHR-.4,b-.62)[:2],wupper.bei(WEHR-1.9,b-.6)[:2],q.local(-w/2-.34,.8)[:2]]
    p = city_parts()
    for (a0,b0),(a1,b1) in zip(weg,weg[1:]):
        l, r = hypot(a1-a0,b1-b0), atan2(b1-b0,a1-a0)
        g = Platz(p,(a0+a1)/2,(b0+b1)/2,0.,r)
        for s in (-1,1):
            g.block(0,s*.3,-.52,l+.1,.15,.9,'Bruchstein')
            g.block(0,s*.3,-.05,l+.14,.2,.05,'Werkstein')
        g.block(0,0,-.55,l+.04,.46,.62,'Wehrwasser')
    a, b = weg[1]
    g = Platz(p,a,b,0.,atan2(weg[2][1]-b,weg[2][0]-a)+pi/2)
    for s in (-1,1):
        g.block(s*.3,0,.18,.08,.1,.62,'Holz')
    g.block(0,0,.5,.8,.12,.08,'Holz')
    g.block(0,0,.02,.5,.05,.5,'Holz hell')
    p.draw('Schleifkotten • Graben',0,0,0)
    return q


Q_KOTTEN = schleifkotten()
bd.plume('Schleifkotten • steam',*Q_KOTTEN.local(.75,.3,2.84),1.7,mouth=.05,lean=.55,wide=.13,haze=0.,seed=5,paint=False)


def scheune(p, x, d, z, turn, w, l, k):
    """A timber-framed barn with boarded gables, a tall door and a tiled roof."""
    q = Platz(p,x,d,z,turn,k)
    h, rise = 1.02, .95
    q.block(0,0,h/2-.3,w,l,h+.6,'Putz')
    q.block(0,0,-.3,w+.06,l+.06,.84,'Bruchstein')
    for j,f,lang,y in wände(q,w,l):
        fachwerk(f,lang,y,.12,h-.13,5 if j%2 == 0 else 4)
        if j%2 == 0:
            f.block(.1,y-.03,.46,.78,.05,.86,'Holz')
            for s in (-1,1):
                f.block(.1+s*.19,y-.05,.45,.35,.03,.8,'Laden')
                leiste(f,(.1+s*.05,.1),(.1+s*.33,.8),.04,y-.068,'Weiß')
        else:
            f.block(0,y-.03,.44,.6,.05,.78,'Laden')
            flach(f,0.,y-.02,h+.1,.34,.34,'Holz')
            for t in (-1,1):
                leiste(f,(t*lang/2,h+.02),(0.,h+rise-.03),.05,y-.012)
    satteldach(q,w,l,h,rise,'Hohlpfanne','Putz',0.,.13)
    q.block(0,-l/2-.62,.05,.7,.5,.12,'Holz')
    for u,s in ((-.95,1.),(-.72,.8),(-.84,.9)):
        q.tube((u-.12,-l/2-.3,.13*s+(.2 if u == -.84 else 0.)),(u+.12,-l/2-.3,.13*s+(.2 if u == -.84 else 0.)),.13*s,'Stroh',n=9)


# --- Houses -----------------------------------------------------------------------------------------------------------------

group('16  •  Bergische Häuser')
stadt = city_parts()
for (x,d,t,w,l,n,art,dach,_),(_,_,_,z) in zip(HÄUSER,EBEN):
    if art == 'scheune':
        scheune(stadt,x,d,z+.02,t,w,l,größe(d))
    else:
        haus(stadt,x,d,z+.02,t,w,l,n,art,dach,größe(d))
stadt.draw('Bergische Häuser',0,0,0)


# --- Gardens and meadows ------------------------------------------------------------------------------------------------------

group('31  •  Gärten, Wiesen und Felsen')
BLÜTEN = dict(rot='d2413a',gelb='f1c43a',weiß='f6f1e4',rosa='e58aa8',blau='6f7fc4',lila='9a6bb0',halm='8f9c4c',blatt='5f8a3c',schilf='8a9a4e',kolben='7c5a34')
blüten = Batch([foliage('Blume '+k,v) for k,v in BLÜTEN.items()])
FARBE = {k: i for i,k in enumerate(BLÜTEN)}


def blumen(x, d, z, r, töne, n=26, h=.12, grün=.5, tief=None):
    """A flower bed: green tufts with small petals that face up and to the viewer."""
    for _ in range(n):
        a, q = wind.uniform(0,tau), sqrt(wind.random())
        u, v = x+r*q*cos(a), d+(tief or r)*q*sin(a)
        c, s = cos(a*3.), sin(a*3.)
        y = z+h*wind.uniform(.6,1.15)
        if wind.random() < grün:
            blüten.face([xyz(u-.05*c,v-.05*s,z-.02),xyz(u+.05*c,v+.05*s,z-.02),xyz(u+.03*s,v,y*.9+z*.1)],FARBE['blatt'])
        e = .3*h+.012
        blüten.face([xyz(u-e*c,v-e*s,y),xyz(u+e*s,v-e*c-.01,y-.015),xyz(u+e*c,v+e*s,y+.012),xyz(u-e*s,v+e*c+.01,y+.022)],FARBE[wind.choice(töne)])


def büschelgras(x, d, z, h, ton='halm', n=5):
    for _ in range(n):
        a, k = wind.uniform(0,tau), wind.uniform(.6,1.1)
        c, s = cos(a), sin(a)
        blüten.face([xyz(x-.022*s,d+.022*c,z-.03),xyz(x+.022*s,d-.022*c,z-.03),xyz(x+.38*h*c*k,d+.38*h*s*k,z+h*k)],FARBE[ton])


def zaun(p, a, b, h=.2, m='Weiß', schritt=.11):
    """A picket fence between two places on the meadow."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n = max(2,round(l/schritt))
    ps = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    zs = [grund(*q) for q in ps]
    t = atan2(b[1]-a[1],b[0]-a[0])
    for i,((x,d),z) in enumerate(zip(ps,zs)):
        q = Platz(p,x,d,z,t)
        q.block(0,0,h/2-.04,.045 if i%5 == 0 else .03,.04 if i%5 == 0 else .018,h+(.14 if i%5 == 0 else .08),m)
    for k in range(0,n,2):
        j = min(n,k+2)
        for w in (.3,.75):
            p.tube((*ps[k],zs[k]+w*h),(*ps[j],zs[j]+w*h),.014,m,n=4)


def hecke(p, a, b, h=.24, t=.17):
    """A clipped hedge with leaves on its faces."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n, c, s = max(1,round(l/.6)), (b[0]-a[0])/l, (b[1]-a[1])/l
    for i in range(n):
        x, d = a[0]+(b[0]-a[0])*(i+.5)/n, a[1]+(b[1]-a[1])*(i+.5)/n
        z = grund(x,d)
        Platz(p,x,d,z,atan2(s,c)).block(0,0,h/2-.08,l/n+.01,t,h+.16,'Hecke')
        for _ in range(round(46*l/n)):
            u, v, w = wind.uniform(-.5,.5)*l/n, wind.choice((-.52,-.52,wind.uniform(-.5,.5)))*t, wind.uniform(.1,1.)*h
            if v > -.5*t:
                w = h
            q, r = xyz(x+u*c-v*s,d+u*s+v*c,z+w), wind.uniform(.03,.055)
            k = wind.uniform(0,tau)
            laub.face([q+xyz(r*cos(k),0,r*sin(k)),q+xyz(-r*sin(k),-.02,r*cos(k)),q+xyz(-r*cos(k),-.01,-r*sin(k))],wind.choice((1,2,2,3,6)))


zäune, r = city_parts(), Random(1374)
for i,((x,d,t,w,l,n,art,dach,_),(_,_,_,z)) in enumerate(zip(HÄUSER,EBEN)):
    if art == 'scheune':
        continue
    # Front gardens with a gate, beds along the wall, and a fruit tree beside the house.
    k = größe(d)
    q = Platz(None,x,d,z,t,k)
    ort = lambda u, v: q.local(u,v)[:2]
    vorn, seite = -l/2-.85, w/2+.36
    for s in (-1,1):
        ecken = [ort(s*.26,vorn),ort(s*seite,vorn),ort(s*seite,-.1*l)]
        if min(float(wegrand(*e)) for e in ecken) < .06 or min(abs(float(wupper.lot(*e)[0]))-float(halb(wupper.lot(*e)[1])) for e in ecken) < .5:
            continue
        for a,b in zip(ecken,ecken[1:]):
            if (i+(s > 0))%3 == 0:
                hecke(zäune,a,b,.27*k,.18*k)
            else:
                zaun(zäune,a,b,.24*k,'Weiß' if i%3 else 'Holz')
        for j in range(3):
            u = s*(.42+.36*j)
            if u*s < seite-.1:
                a, b = ort(u,-l/2-.26)
                blumen(a,b,grund(a,b)+.02,.2*k,r.choice((('rot','weiß'),('gelb','rosa'),('blau','weiß','rosa'),('rot','gelb'),('lila','weiß'))),20,.13*k)
        a, b = ort(s*(.62+.3*r.random()),vorn+.2)
        if r.random() < .6:
            blumen(a,b,grund(a,b)+.01,.16*k,('rosa','weiß','lila') if r.random() < .5 else ('gelb','rot'),16,.12*k)
zäune.draw('Zäune und Hecken',0,0,0)
for (x,d,z),tief,breit in kasten:
    blumen(x,d,z,breit*.5,('rot','rot','weiß') if los.random() < .6 else ('rosa','rot'),14,.09,.7,.04)
for (x,d,z),tief,breit in beete:
    blumen(x,d,z,breit*.9,('gelb','lila','weiß'),40,.16,.7,tief*.6)


# --- Trees of the park ----------------------------------------------------------------------------------------------------------

def frei(x, d, rand=.35):
    """True if a tree can stand here: off the paths, the houses and the water."""
    o, s = wupper.lot(x,d)
    u, v = im_plan(x,d,PAVILLON)
    return float(wegrand(x,d)) > rand and float(hausrand(x,d)) > rand and abs(o)-float(halb(s)) > .6 and not (abs(u) < 4.1 and -6.2 < v < 1.9 or -6.2 < u < -3.4 and -2.6 < v < 1.5)


SOLITÄR = [(2.4,-36.6,3.3,'eiche'), (4.4,-34.,2.,'obst'), (-5.,-16.,2.3,'linde'), (-2.3,-15.6,2.1,'ahorn'), (-7.7,-16.9,2.,'buche'), (9.6,-13.6,2.4,'linde'), (8.9,-18.4,1.7,'birke'),
           (-10.,-13.2,2.2,'birke'), (-11.6,-15.8,2.4,'eiche'), (-15.6,-17.4,2.2,'obst'), (-19.4,-18.6,2.6,'buche'), (-12.6,-29.6,1.9,'obst'), (-9.3,-29.7,1.8,'obst'),
           (-9.2,-35.4,2.,'birke'), (-13.,-35.4,2.1,'linde'), (-18.6,-30.4,2.7,'eiche'), (-18.9,-37.2,2.6,'buche'), (-13.2,-43.4,2.5,'linde'), (-18.4,-45.2,2.7,'ahorn'), (-9.,-43.4,2.2,'obst'),
           (-9.6,-52.,2.7,'erle'), (9.7,-42.2,2.2,'linde'), (9.6,-47.6,2.8,'linde'), (6.2,-51.2,2.,"obst"), (4.4,-44.4,2.1,'birke'), (10.6,-34.6,2.,'obst'), (13.6,-33.4,2.3,'ahorn'), (8.6,-34.2,1.8,'obst'),
           (8.9,-28.2,2.,'birke'), (10.6,-27.6,2.2,'buche'), (11.6,-21.,2.3,'linde'), (-3.4,-1.2,1.3,'birke'), (-6.8,-4.2,1.4,'obst'), (3.6,-1.8,1.2,'erle'), (6.6,-5.2,1.4,'birke'), (-3.7,-8.9,1.6,'linde'),
           (-4.9,-10.4,1.7,'ahorn'), (-8.,-11.2,1.9,'buche'), (-3.6,-12.2,1.5,'obst'),
           (-14.7,-24.3,1.9,'obst'), (-18.6,-24.8,2.4,'buche'), (-9.4,-21.2,1.8,'birke'), (-14.7,-31.,1.8,'obst'), (-14.9,-38.2,1.9,'obst'), (-18.2,-54.,2.6,'eiche'), (-14.4,-46.4,1.8,'obst'),
           (-9.5,-41.6,1.7,'birke'), (-8.6,-54.5,2.,'obst')]
for i,(x,d,h,art) in enumerate(SOLITÄR):
    if not frei(x,d,.2):
        print('BAUM im Weg',x,d,flush=True)
        continue
    baum(x,d,h,art,1.12,0 if d < -20. else 1)
    if i%14 == 13:
        ernte()
ernte()


def weide(x, d, h):
    """A willow: its long twigs hang down to the bank."""
    z = grund(x,d)
    span = TreeSpan(x,d,z,laub,äste)
    äste.tube((x,d,z-.15),(x+.05*h,d,z+.5*h),.036*h,'Bark',.02*h,6)
    for i in range(74):
        a, q = 2.4*i, sqrt((i+.5)/74)
        r0, y = .43*h*q, z+h*(.98-.32*q*q)
        fuss = xyz(x+.05*h+r0*cos(a),d+r0*sin(a),y)
        l = h*wind.uniform(.34,.52)*(.5+.6*q)
        quer = xyz(-sin(a),cos(a),0)
        for j in range(3):
            p0 = fuss+xyz(cos(a),sin(a),0)*(.03*h*j)-up*l*j/3
            p1 = p0-up*l/2.6+xyz(cos(a),sin(a),0)*.03*h
            m = p0.lerp(p1,.4)
            b = quer*h*.032*(1.2-.2*j)
            laub.face([p0,m-b,p1,m+b],wind.choice((3,4,7,6,8) if j < 2 else (2,3,6)))
            laub.face([p0+b,m+b*2.1-up*.04*h,p1+b*1.6],wind.choice((3,6,7,17)))
    kern(x+.05*h,d,z+.7*h,.32*h,.25*h,22)
    span.finish()


for x,d,h in ((-8.6,-49.6,2.7),(7.7,-22.,2.),(-2.2,-10.,1.6),(3.9,-9.4,1.5),(-8.6,-30.6,1.9),(.8,-34.4,1.9)):
    if frei(x,d,.1):
        weide(x,d,h)
    else:
        print('WEIDE im Weg',x,d,flush=True)
ernte()

# Reeds and tall grass along the banks, and flowers in the meadows.
r = Random(51)
for _ in range(1000):
    s = r.uniform(wupper.tiefe(-62.),wupper.s[-1]-22.)
    if TREPPE[0]-.3 < s < TREPPE[1]+.3 or abs(s-WEHR) < 2. or sin(.9*s)+sin(.37*s+1.) < .1:
        continue
    o = r.choice((-1,1))*(float(halb(s))+r.uniform(-.1,.42))
    x, d, _ = wupper.bei(s,o)
    büschelgras(x,d,max(float(spiegel(s))-.02,grund(x,d)),r.uniform(.2,.42)*größe(d),r.choice(('schilf','schilf','blatt','halm')),5)
    if r.random() < .16:
        büschelgras(x,d,max(float(spiegel(s)),grund(x,d))+.05,.42*größe(d),'kolben',1)
punkte = np.array([(r.uniform(-19.,11.),r.uniform(-57.,3.)) for _ in range(5200)])
o, s = wupper.lot(*punkte.T)
z = relief(*punkte.T)
gut = (np.abs(o)-halb(s) > .6) & (wegrand(*punkte.T) > .1) & (hausrand(*punkte.T) > .5) & (waldig(*punkte.T) < .3)
wiese = np.sin(.8*punkte[:,0]+.5)+np.sin(.7*punkte[:,1]+.6*punkte[:,0])
for (x,d),h,f in zip(punkte[gut].tolist(),z[gut].tolist(),wiese[gut].tolist()):
    if im_plan(x,d,PAVILLON)[1] < 1.6 and abs(im_plan(x,d,PAVILLON)[0]+1.) < 5.2 and im_plan(x,d,PAVILLON)[1] > -6. or hypot(x-SPIEL[0],d-SPIEL[1]) < 2.:
        continue
    if f > .2 or r.random() < .2:
        büschelgras(x,d,h,r.uniform(.09,.17)*größe(d),r.choice(('blatt','blatt','halm')),4)
        if f > .8:
            blumen(x,d,h,.16,(('weiß','gelb'),('gelb','rot'),('weiß','lila'))[int(x+40)%3],3,.13*größe(d),0.)
blumenmeer = blüten.flush('Quayside planting • Gärten und Wiesen')
if blumenmeer:
    blumenmeer['breeze'] = .25
ernte('Crown clusters • Hecken')


# --- Slate outcrops ---------------------------------------------------------------------------------------------------------------

for name,tone,shade in (('Schieferfels','7d8288','5a5f66'),('Schieferfels hell','9a9d9d','74787a'),('Schieferfels braun','938873','6c6353')):
    surface(name,tone,.8,texture=(shade,(1.4,1.6,5.),.05))


def felsen(p, x, d, k):
    """Tilted beds of slate that break out of the slope."""
    r = Random(int(100*x-10*d))
    kipp = (-1. if x > 0. else 1.)*r.uniform(.22,.4)
    for i in range(11):
        a, b = (-.95+.19*i+r.uniform(-.08,.08))*k, r.uniform(-.5,.45)*k
        x0, d0 = x+a, d+b
        h, w, l = r.uniform(.45,1.)*k*(1.05-.55*abs(a)/k), r.uniform(.17,.3)*k, r.uniform(.24,.42)*k
        q = Platz(p,x0,d0,grund(x0,d0)-.3*k,r.uniform(-.35,.35))
        ecken = [(-w,-l*r.uniform(.8,1.)),(w*r.uniform(.8,1.),-l),(w,l),(-w*r.uniform(.8,1.),l*.9)]
        def lage(t, s, schräg=0.):
            return [(u*s+kipp*t,v*s,t+schräg*u) for u,v in ecken]
        m = r.choice(('Schieferfels','Schieferfels','Schieferfels hell','Schieferfels braun'))
        rings(q,[lage(0.,1.),lage(.3*k+.55*h,.97),lage(.3*k+.57*h,.86),lage(.3*k+h,.8,-.5*kipp)],m)


p = city_parts()
for x,d,k in FELSEN:
    felsen(p,x,d,k)
p.draw('Schieferfelsen',0,0,0)


# --- Schaberg station -----------------------------------------------------------------------------------------------------------

group('17  •  Haltepunkt Schaberg')


def haltepunkt():
    """A slate-clad station house on the left rim, with a platform, a canopy and lamps."""
    p = city_parts()
    q = Platz(p,*Q.local(-20.4,1.35)[:2],BAHN+.02,DREH+.06,.8)
    haus(p,*q.local(-.4,.35)[:2],BAHN+.02,DREH+.06,2.1,1.2,1,'schiefer','sattel',.8)
    q.block(.6,-.72,.06,5.2,.62,.16,'Werkstein')
    for i in range(4):
        q.vertical(-1.4+.95*i,-.78,.1,.78,.025,'Laden',n=5)
    q.block(0.,-.66,.8,3.4,.72,.05,'Schieferdach')
    q.block(0.,-1.02,.79,3.44,.04,.09,'Weiß')
    p.draw('Haltepunkt Schaberg',0,0,0)


haltepunkt()


# --- Life in the park ---------------------------------------------------------------------------------------------------------------

group('40  •  Leben im Brückenpark')
haut, haare = ('c1845a','d9a57c','b87a52','ebbb98','8a5a3c'), ('49342a','c9a279','322a23','8d5a34','d8d2c6')


def mensch(p, x, d, z, turn, k, hemd=None, sitzt=False, arme=0.):
    """Somebody standing or seated. turn is the direction of the gaze, arme lifts the arms forward."""
    q = Platz(p,x,d,z,turn,k)
    hemd, hose, h = hemd or los.choice(jacken), los.choice(('293445','443b3a','4a595f','594236','6b7f95')), .27 if sitzt else .45
    if sitzt:
        for s in (-.05,.05):
            q.tube((0,s,.05),(.2,s,.07),.042,hose,n=4)
            q.tube((.2,s,.07),(.23,s,-.13),.036,hose,n=4)
        h = .04
    else:
        for s in (-1,1):
            q.tube((s*.05,s*.04,0),(0,s*.028,.46),.042,hose,.05,4)
    q.vertical(0,0,h-.01,h+.36,.092,hemd,.112,n=6)
    lathe(q,.01,0,[(h+.36,.04),(h+.41,.075),(h+.5,.075),(h+.56,.03)],los.choice(haut),6)
    lathe(q,-.012,0,[(h+.46,.083),(h+.54,.074),(h+.59,.02)],los.choice(haare),6,caps=False)
    for s in (-1,1):
        q.tube((0,s*.11,h+.33),(.06+.2*arme,s*.13,h+.08+.18*arme),.03,hemd,n=4)


def bank(p, x, d, z, turn, k=1., besetzt=0):
    """A park bench. Its front looks along turn."""
    q = Platz(p,x,d,z,turn-pi/2,k)
    for u in (-.3,.3):
        q.block(u,0,.07,.05,.22,.24,'Eisen')
        q.tube((u,-.1,.18),(u,-.16,.44),.02,'Eisen',n=4)
    for v in (-.07,.0,.07):
        q.block(0,v,.2,.8,.055,.03,'Holz hell')
    for h,v in ((.3,-.125),(.4,-.15)):
        q.block(0,v,h,.8,.026,.07,'Holz hell')
    for i in range(besetzt):
        mensch(q,-.2+.4*i,.0,.19,pi/2,.8,sitzt=True)


def picknick(p, x, d, farbe, leute, turn):
    """A blanket with friends, a basket and plates."""
    k, z = größe(d), grund(x,d)+.02
    q = Platz(p,x,d,z,turn,k)
    q.block(0,0,.012,1.25,.95,.03,farbe)
    for v in (-.28,.0,.28):
        q.block(0,v,.029,1.25,.07,.008,'Putz')
    q.block(.12,.12,.12,.28,.18,.17,'Holz hell')
    q.tube((.0,.12,.2),(.12,.12,.33),.012,'Holz',n=4)
    q.tube((.12,.12,.33),(.24,.12,.2),.012,'Holz',n=4)
    for u,v,m in ((-.2,-.12,'Weiß'),(.05,-.22,'Weiß'),(-.12,.16,'Gelb')):
        lathe(q,u,v,[(.03,.07),(.05,.085)],m,8)
    for i in range(leute):
        a = tau*(i+.3)/leute
        mensch(q,.56*cos(a),.42*sin(a),.0,a+pi+los.uniform(-.4,.4),.8,sitzt=True,arme=los.random())


def radfahrer(p, x, d, z, turn, hemd, k=1.):
    q = Platz(p,x,d,z,turn,k)
    for u in (-.2,.2):
        n = 12
        ring = [(u+.13*cos(tau*i/n),.13+.13*sin(tau*i/n)) for i in range(n)]
        for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
            q.tube((a,0,b),(c,0,e),.014,'Eisen',n=3)
        for i in range(3):
            a = pi*i/3
            q.tube((u-.12*cos(a),0,.13-.12*sin(a)),(u+.12*cos(a),0,.13+.12*sin(a)),.004,'Stahl',n=3)
    for a,b in (((-.2,.13),(-.06,.32)),((-.06,.32),(.15,.34)),((-.02,.13),(.15,.34)),((.2,.13),(.14,.42)),((-.02,.13),(-.08,.38)),((-.2,.13),(-.02,.13))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.015,hemd,n=4)
    q.tube((-.08,0,.37),(.04,0,.63),.085,hemd,.1,6)
    for s in (-1,1):
        q.tube((.03,s*.08,.6),(.15,s*.08,.44),.026,hemd,n=4)
        q.tube((-.07,s*.045,.38),(.06,s*.05,.25+.04*s),.04,'293445',n=4)
        q.tube((.06,s*.05,.25+.04*s),(-.01,s*.05,.11+.03*s),.034,'293445',n=4)
    lathe(q,.07,0,[(.64,.035),(.69,.068),(.77,.066),(.82,.02)],'c1845a',7)
    lathe(q,.06,0,[(.75,.08),(.81,.07),(.86,.02)],los.choice(('Rot','Weiß','Blau')),7)


def hund(p, x, d, z, turn, m, k=1.):
    q = Platz(p,x,d,z,turn,k)
    q.tube((-.12,0,.17),(.1,0,.19),.05,m,.06,6)
    q.tube((.1,0,.21),(.17,0,.29),.036,m,n=5)
    q.tube((.14,0,.29),(.26,0,.26),.042,m,.02,5)
    q.tube((-.12,0,.19),(-.22,0,.29),.016,m,.007,4)
    for u in (-.1,.08):
        for s in (-.03,.03):
            q.tube((u,s,.16),(u,s,0),.016,m,n=4)


def kanu(p, x, d, a, farbe, leute=2):
    """An open canoe. The bow points along a."""
    k = 1.15*größe(d)
    q = Platz(p,x,d,pegel(x,d)-.02,a,k)
    L = 1.75
    rings(q,[[(u*L,v*b,h+e) for v,h in ((-1.,.17),(-.7,-.02),(.7,-.02),(1.,.17))] for u,b,e in ((-.5,.012,.07),(-.36,.13,.02),(0.,.19,0.),(.36,.13,.02),(.5,.012,.07))],farbe)
    q.face([(u*L,v*b*.86,.175) for u,b,v in ((-.42,.09,-1),(-.2,.17,-1),(.2,.17,-1),(.42,.09,-1),(.42,.09,1),(.2,.17,1),(-.2,.17,1),(-.42,.09,1))],'Holz nass')
    for i in range(leute):
        u, s = (-.4,.42)[i] if leute == 2 else -.2, (-1)**i
        q.vertical(u,0,.1,.44,.085,('Rot','Gelb','Blau')[(i+int(7*abs(x)))%3],.105,n=6)
        lathe(q,u,0,[(.44,.035),(.49,.07),(.57,.068),(.62,.02)],los.choice(haut),6)
        lathe(q,u-.01,0,[(.54,.078),(.61,.066),(.65,.02)],los.choice(haare),6,caps=False)
        q.tube((u+.2,s*.3,.02),(u+.08,s*.06,.52),.014,'Holz hell',n=4)
        q.block(u+.21,s*.32,-.0,.05,.09,.2,'Holz hell')
        q.tube((u,s*.09,.4),(u+.12,s*.13,.32),.03,'c1845a',n=4)


def ente(p, x, d, turn, k=.26, schwan=False):
    q = Platz(p,x,d,pegel(x,d),turn,k*(1.9 if schwan else 1.))
    umriss = ((-.55,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    m = 'Weiß' if schwan else los.choice(('9a7d5c','b9b2a8'))
    rings(q,[[(s*u+v,s*w,z) for u,w in umriss] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.34,.3,-.12))],m)
    if schwan:
        for a,b in zip(((.36,.12),(.5,.4),(.42,.66)),((.5,.4),(.42,.66),(.5,.84))):
            q.tube((a[0],0,a[1]),(b[0],0,b[1]),.075,'Weiß',.06,6)
        q.tube((.48,0,.86),(.62,0,.82),.08,'Weiß',.05,6)
        q.tube((.62,0,.82),(.74,0,.78),.035,'Gelb',.015,4)
    else:
        q.tube((.3,0.,.12),(.45,0.,.42),.13,'7a5f43',.08,6)
        lathe(q,.47,0.,[(.36,.05),(.44,.12),(.54,.105),(.6,.03)],los.choice(('8a6c4c','2f6d4c')),6)
        q.block(.63,0.,.46,.15,.09,.045,'Gelb')


def spielplatz(x, d):
    """The playground: a rope pyramid, a tower with a slide, swings and a seesaw on sand."""
    p, z = city_parts(), max(grund(x+1.6*cos(a),d+1.6*sin(a)) for a in (0.,1.5,3.,4.5))+.02
    q = Platz(p,x,d,z,.18)
    rand = [(2.*(1+.06*sin(3*a+1.))*cos(a),1.72*(1+.06*sin(2*a))*sin(a)) for a in (tau*i/28 for i in range(28))]
    rings(q,[[(u*s,v*s,w) for u,v in rand] for s,w in ((1.,-.4),(1.,.05),(.96,.06),(.95,.015))],'Holz hell',False)
    q.face([(u*.955,v*.955,.02) for u,v in rand],'Sand')
    c, v, h = -1.02, .52, 1.75
    q.vertical(c,v,0,h+.06,.045,'Rot',n=7)
    lathe(q,c,v,[(h+.02,.03),(h+.09,.08),(h+.16,.03)],'Gelb',8)
    unten_ = [(c+.82*cos(tau*i/8),v+.82*sin(tau*i/8)) for i in range(8)]
    for i,(a,b) in enumerate(unten_):
        q.tube((a,b,.02),(c,v,h),.02,'Blau',n=4)
        for t in (.22,.45,.67):
            e, f = unten_[(i+1)%8]
            q.tube((a+(c-a)*t,b+(v-b)*t,h*t),(e+(c-e)*t,f+(v-f)*t,h*t),.018,'Blau',n=4)
    # The tower stands on the right, its slide comes towards the viewer.
    a, b = 1.05,.55
    for i in (-1,1):
        for j in (-1,1):
            q.vertical(a+.3*i,b+.3*j,0,1.3,.04,'Holz hell',n=5)
    q.block(a,b,.66,.68,.68,.06,'Holz hell')
    for s in (-1,1):
        q.block(a+s*.31,b,.86,.03,.56,.26,'Holz')
    q.block(a,b+.31,.86,.56,.03,.26,'Holz')
    rings(q,[[(a+s*.46*u,b+s*.46*v_,w) for u,v_ in ((-1,-1),(1,-1),(1,1),(-1,1))] for s,w in ((1.,1.3),(.03,1.78))],'Rot')
    q.face([(a-.17,b-.34,.7),(a-.17,b-1.5,.09),(a+.17,b-1.5,.09),(a+.17,b-.34,.7)][::-1],'Gelb')
    for s in (-.18,.18):
        q.tube((a+s,b-.34,.76),(a+s,b-1.52,.14),.028,'Gelb',n=5)
    for i in range(5):
        q.block(a+.42+.05*i,b+.05,.56-.12*i,.05,.4,.03,'Holz')
    # Swings, with one child on them.
    s0, s1, v = -.55,.55,-.72
    for u in (s0-.12,s1+.12):
        for s in (-1,1):
            q.tube((u,v+s*.3,0),(u,v,1.02),.032,'Holz hell',n=5)
    q.tube((s0-.2,v,1.02),(s1+.2,v,1.02),.036,'Holz hell',n=5)
    for u in (-.28,.28):
        for s in (-.1,.1):
            q.tube((u+s,v,1.),(u+s,v,.3),.01,'Eisen',n=3)
        q.block(u,v,.29,.26,.13,.03,'Rot')
    mensch(q,-.28,v,.31,-pi/2,.62,'e2ad55',sitzt=True)
    mensch(q,-.28,v+.45,.02,-pi/2,.95,'3f6a8f',arme=1.)
    q.tube((.2,1.25,.12),(1.25-1.9,1.05,.34),.034,'Gelb',n=6)
    q.vertical(-.22,1.15,0,.22,.06,'Holz',n=6)
    mensch(q,.12,1.24,.17,pi,.6,'c9503f',sitzt=True)
    for u,v,t,k in ((.1,.2,1.,.62),(1.7,-.6,2.6,.95),(-.35,.35,2.,.55),(1.25,-1.15,.6,.6),(-1.5,-.35,.4,.95)):
        mensch(q,u,v,.02,t,k)
    p.draw('Spielplatz',0,0,0)


spielplatz(*SPIEL)
p, r = city_parts(), Random(87)
for x,d,z in gäste:
    mensch(p,x,d,z,r.uniform(-2.2,-.6),.62,arme=.8)
for u,i in ((-3.,0),(-2.6,0),(-1.7,2),(-1.3,2),(-.4,1),(.3,3),(.7,3),(1.6,0),(2.,0),(2.7,2),(3.,2),(-2.4,4),(1.4,4),(1.8,4)):
    mensch(p,*Q_HAUS.local(u+r.uniform(-.1,.1),-3.12-.5*i,.1-.17*(i+1)+.03),PAVILLON[2]-pi/2+r.uniform(-.5,.5),.74,sitzt=True)
for u,v in ((-5.2,.5),(-4.1,-.2),(-5.1,-1.3),(-4.05,-1.6),(-2.5,-1.7),(-.7,-1.78),(2.6,-1.7),(-2.3,.2),(-1.2,.6)):
    for a in (r.uniform(0,1.),r.uniform(2.6,3.6)):
        mensch(p,*Q_HAUS.local(u+.34*cos(a),v+.34*sin(a),.26),PAVILLON[2]+a+pi,.72,sitzt=True)
for u,v,a in ((.6,-2.3,-1.),(1.1,-2.45,2.4),(-3.1,-2.2,.3),(3.,-1.4,-2.),(1.2,.25,1.5),(1.8,.3,1.4),(1.5,.9,-1.6)):
    mensch(p,*Q_HAUS.local(u,v,.13),PAVILLON[2]+a,.76)
for x,d,farbe,n,t in ((1.05,-45.05,'Rot',4,.4),(5.6,-31.,'Blau',3,-.3),(.6,-39.6,'Rot',4,1.),(-2.6,-13.4,'Gelb',3,.5),(4.6,-39.,'Gelb',3,.2),(-7.,-8.9,'Rot',3,.8)):
    if frei(x,d,.1) or d < -45.:
        picknick(p,x,d,farbe,n,t)
for i,(k,s,t,farbe) in enumerate(((0,.3,1,'c9503f'),(0,.62,-1,'3f6a8f'),(3,.42,1,'e2ad55'),(3,.7,-1,'2e7049'),(2,.35,1,'c9503f'),(4,.52,1,'3573b0'))):
    l = wege[k][3]
    for j in range(1+i%2):
        x, d, a = l.bei(l.s[-1]*s+.9*j,-t*.14)
        radfahrer(p,x,d,grund(x,d)+.06,a if t > 0 else a+pi,farbe,.92*größe(d))
for i,(k,s,o) in enumerate(((0,.2,.62),(0,.36,-.66),(0,.47,.7),(0,.585,-.7),(0,.7,-.72),(1,.45,.6),(2,.4,-.62),(2,.8,.62),(3,.3,-.64),(3,.5,-.66),(3,.67,-.66),(5,.6,.66),(0,.79,.74))):
    l = wege[k][3]
    x, d, a = l.bei(l.s[-1]*s,o)
    if abs(wupper.lot(x,d)[0])-float(halb(wupper.lot(x,d)[1])) > .5:
        bank(p,x,d,grund(x,d)+.01,a+(-pi/2 if o > 0 else pi/2),.95*größe(d),i%3)
for x,d,a,m in ((.2,-46.5,1.2,'8d6240'),(-8.6,-41.,-.6,'3a3230'),(6.5,-37.5,2.,'d9c4a0'),(-1.6,-9.,.8,'3a3230'),(-1.1,-35.,2.,'b98a5a')):
    hund(p,x,d,grund(x,d)+.05,a,m,.95*größe(d))
for x,d,a,farbe,n in ((-3.6,-47.4,-1.25,'Rot',2),(-4.9,-41.,-1.75,'Gelb',2),(-2.3,-51.6,-1.1,'Blau',1),(-6.1,-34.6,-1.7,'Laden hell',2),(1.6,-26.9,-2.7,'Rot',2),(4.9,-20.6,-1.6,'Gelb',1),(.5,-3.6,-1.2,'Blau',2)):
    kanu(p,x,d,a,farbe,n)
for x,d,a,s in ((-1.7,-46.2,1.,0),(-1.5,-46.7,1.3,0),(-2.,-46.9,.8,0),(-4.7,-49.8,2.,1),(-5.,-50.5,1.6,1),(-3.8,-32.8,.4,0),(-3.5,-33.3,.6,0),(3.4,-22.3,2.6,1),(3.8,-22.9,2.2,1),(1.6,-9.6,2.,0),(1.9,-9.2,2.3,0),(-3.9,-44.2,2.,0)):
    ente(p,x,d,a,.27*größe(d)/.9,bool(s))
p.draw('Leben im Park',0,0,0)
gruppen = []
for k,(name,h,b,l) in enumerate(wege):
    for i in range((13,6,6,9,7,5)[k]):
        s, o = r.uniform(.04,.93)*l.s[-1], r.uniform(-.6,.6)*b
        x, d, _ = l.bei(s,o)
        if abs(x) < lens.reach(d) and d > -60.:
            gruppen.append((x,d,0.,r.choice((1,2,2,2,3,4))))
nah, fern = [g for g in gruppen if g[1] < -30.], [g for g in gruppen if g[1] >= -30.]
strollers('Spaziergänger',5,nah,jacken,.74,ground=lambda x,d,z: grund(x,d)+.05)
strollers('Spaziergänger hinten',6,fern,jacken,.58,ground=lambda x,d,z: grund(x,d)+.05)


def reh(p, x, d, turn, k=1.):
    q = Platz(p,x,d,grund(x,d),turn,k)
    q.tube((-.2,0,.38),(.18,0,.4),.085,'9a6a42',.1,6)
    q.tube((.18,0,.42),(.32,0,.66),.055,'9a6a42',.04,5)
    q.tube((.3,0,.68),(.45,0,.62),.05,'9a6a42',.02,5)
    for s in (-1,1):
        q.tube((.3,s*.03,.7),(.27,s*.09,.8),.014,'6d4a30',n=3)
        for u in (-.16,.14):
            q.tube((u,s*.045,.36),(u,s*.045,0),.02,'83583a',n=4)


def hochsitz(p, x, d, k):
    """A raised hide at the edge of a clearing."""
    q = Platz(p,x,d,grund(x,d)-.05,.5,k)
    for i in (-1,1):
        for j in (-1,1):
            q.tube((.34*i,.34*j,0),(.22*i,.22*j,1.2),.035,'Holz',n=4)
    q.block(0,0,1.2,.6,.6,.05,'Holz')
    q.block(0,.0,1.42,.56,.56,.4,'Holz hell')
    q.block(0,-.285,1.5,.4,.02,.16,'Eisen')
    q.face([(-.38,-.38,1.62),(.38,-.38,1.62),(.38,.38,1.8),(-.38,.38,1.8)],'First')
    for i in range(6):
        q.block(-.3,-.5+.03*i,.1+.18*i,.26,.03,.03,'Holz')


p = city_parts()
hochsitz(p,14.6,-18.2,.95)
for x,d,a in ((13.3,-19.8,2.7),(13.8,-20.3,.4),(17.2,-28.2,2.4),(17.8,-27.8,.6)):
    reh(p,x,d,a,.8)
p.draw('Wild auf der Lichtung',0,0,0)


def milan(p, x, d, z, turn, neigung, k=1.):
    """A red kite that glides over the gorge."""
    q = Platz(p,x,d,z,turn,k)
    q.tube((-.16,0,0),(.12,0,.01),.03,'Hohlpfanne alt',.035,5)
    q.tube((.12,0,.01),(.19,0,.0),.03,'Putz creme',.01,5)
    for s in (-1,1):
        h = lambda v: .05+.13*v+s*neigung*v
        for r in ([(.1,s*.02,.02),(.13,s*.3,h(.3)),(-.05,s*.3,h(.3)),(-.08,s*.02,.02)],[(.13,s*.3,h(.3)),(.03,s*.68,h(.62)),(-.05,s*.62,h(.58)),(-.05,s*.3,h(.3))]):
            q.face(r,'Hohlpfanne alt')
            q.face([(a,b,c-.006) for a,b,c in r[::-1]],'Holz')
        r = [(-.14,s*.01,.01),(-.36,s*.11,.02),(-.31,s*.0,.012)]
        q.face(r,'Hohlpfanne')
        q.face([(a,b,c-.006) for a,b,c in r[::-1]],'Hohlpfanne')


p = city_parts()
for x,d,z,t,n in ((1.7,-1.5,10.35,.5,.35),(3.1,-.6,10.75,2.6,-.3),(-12.8,-2.,11.3,1.,.3)):
    milan(p,x,d,z,t,n,.8)
p.draw('Rotmilane',0,0,0)


# --- Lamps ----------------------------------------------------------------------------------------------------------------------------

group('50  •  Licht')


def laterne(p, x, d, z, k):
    q = Platz(p,x,d,z,0.,k)
    lathe(q,0,0,[(-.1,.06),(.07,.055),(.12,.03),(1.3,.02)],'Eisen',6)
    lathe(q,0,0,[(1.28,.045),(1.32,.085),(1.4,.095),(1.47,.075)],'Laterne',8)
    lathe(q,0,0,[(1.47,.12),(1.53,.025)],'Eisen',8)


p, licht = city_parts(), []
for k,o,stellen in ((0,.58,(.085,.17,.245,.32,.395,.47,.545,.62,.69,.75,.81)), (1,-.52,(.3,.62)), (2,.56,(.42,.6,.78,.93)), (3,.56,(.16,.29,.42,.55,.67,.78)),
                    (4,-.72,(.13,.25,.36,.47,.57,.67,.77)), (5,-.56,(.3,.62))):
    l = wege[k][3]
    for i,t in enumerate(stellen):
        x, d, _ = l.bei(l.s[-1]*t,o)
        if float(hausrand(x,d)) < .0 or abs(wupper.lot(x,d)[0])-float(halb(wupper.lot(x,d)[1])) < .3:
            continue
        g = größe(d)
        laterne(p,x,d,grund(x,d),g)
        licht.append((x,d-.14*g,grund(x,d)+1.22*g,52.*g*g))
p.draw('Laternen',0,0,0)
for x,d,z,watt in licht:
    lamp('Park • Laterne',xyz(x,d,z),watt,.1,'ffc47c')


def strahler(q, u, v, z, watt, ziel, größe_=.3, ton='ffd2a0'):
    lamp('Strahler',xyz(*q.local(u,v,z)),watt,größe_,ton,xyz(*q.local(*ziel))).visible_glossy = False


for u in (-2.2,-.2,1.9):
    lamp('Haus Müngsten • Saal',xyz(*Q_HAUS.local(u,-.1,.92)),34.,.12,'ffc98a').visible_glossy = False
for u in (-2.4,2.4):
    lamp('Haus Müngsten • Terrasse',xyz(*Q_HAUS.local(u,-1.75,1.08)),18.,.1,'ffc98a').visible_glossy = False
lamp('Haus Müngsten • Garten',xyz(*Q_HAUS.local(-4.6,-.5,.95)),16.,.1,'ffc98a').visible_glossy = False
strahler(Q_HAUS,-.2,-6.2,1.6,60.,(0.,-3.6,-.4),.4)
strahler(Q_KOTTEN,-2.7,-2.6,.35,46.,(-1.1,-.6,.9))
strahler(Q_KOTTEN,.9,-2.9,.3,34.,(.3,-1.,.9))
for x,d,t,w,l in [h[:5] for h in HÄUSER if h[0] > 4. or h[1] < -30. or h[0] > -8.]:
    # The light over the front door.
    g = größe(d)
    q = Platz(None,x,d,grund(x,d),t,g)
    lamp('Haustür',xyz(*q.local(.3,-l/2-.28,.72)),12.*g*g,.06,'ffbe78').visible_glossy = False
for u,v,über,watt,ziel in STRAHLER:
    # Modest warm floodlights below the arch and beside the piers.
    x, d, _ = Q.local(u,v)
    strahler(Q,u,v,max(OBEN+.4,grund(x,d)+über),watt,ziel,.4)
# Grazing light under the lattice follows the lower chord. Keep the river
# and the woods behind it in shadow so the arch remains readable at night.
for u in range(-72,73,18):
    x,v,z = knoten(u,unten(u),-1)
    strahler(Q,x,v-.47,z-.28,5.8,(x,v+.04,z+.145),.42,'ffcf95')
lamp('Haltepunkt',xyz(*Q.local(-20.2,.5,BAHN+.85)),20.,.1,'ffc98a').visible_glossy = False
