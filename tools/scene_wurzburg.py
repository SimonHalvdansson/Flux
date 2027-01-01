"""Würzburg. The grape harvest on the Stein in late September, above the Main and the old town.

The camera looks along a bearing of 167 degrees, south: x points to 257, d to 167. The evening sun belongs in the west, on the right.
From left to right stand Stift Haug and the Residence (137 degrees), the dome of Neumünster and the cathedral (152), the Chapel of Our Lady (157), the tower
of the town hall, the old crane (166) and the Old Main Bridge (167), Saint Burkard (175), the Marienberg fortress (184) and the Käppele (190).

In layers: the vines of our slope with the table of the pickers, the terraces of a spur with the hut, the railway, the Main with its boats, the old town and
the Mainviertel below the fortress, the town and the meadows up the river, the motorway viaduct, five ranges of hills and wind turbines on the plateau.
Things near the viewer are drawn larger than the town: person(d) is the height of a grown person.

Moved to fit the frame: the Käppele comes out from behind the fortress, from memory of the map it stands at about 180 degrees. The bridge has six arches and ten
saints instead of eight and twelve, the river turns in front of us sooner than it does, and the spur on the left is invented. Left out: the modern bridges near
the vineyard and the weir with its lock. All shapes, windows, colours and proportions come from memory, and so do the hills and turbines on the horizon.
"""
from math import atan2, cos, floor, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import Batch, C, S, TreeSpan, aim_camera, color, focus, foliage, key, moments, sunrise, sunset

NEIGUNG, BLICK = 14.5, 10.
_n = radians(NEIGUNG)
aim_camera(xyz(0.,-focus*cos(_n),BLICK+focus*sin(_n)),NEIGUNG,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,BLICK))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour

wurf, linse = Random(1134), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for name,ton,tief in (
        ('Putz creme','f4e7ca','dccaa3'), ('Putz ocker','e8c78c','cba163'), ('Putz weiß','f8f3e8','dfd7c7'), ('Putz rosé','eec8b4','d6a28d'),
        ('Putz gelb','f1d994','d5b865'), ('Putz sand','e3d2b4','c6b18e'), ('Putz grau','dcd7cd','bfb8ac'), ('Putz grün','cdd8bd','adbb98'),
        ('Kalkstein','e2d5ba','c2b292'), ('Schotter','a59a8c','857a6e'), ('Kies','dfcfae','c2ae88'), ('Uferstein','b9ad98','93866f'), ('Kamin','c4a285','9d785c')):
    surface(name,ton,.86,texture=(tief,(1.9,2.1,2.6),.01))
for name,ton,tief in (('Wiese','8ea552','6a853c'), ('Waldboden','66763f','4a5a2e'), ('Burghang','8fa054','6f8540')):
    surface(name,ton,.94,texture=(tief,(1.5,1.5,1.5),.05))
city_paving(surface('Pflaster','c0b29c',.84,texture=('9e907c',(1.8,1.8,2.2),.01)),.5,.32,-.4)
for name,ton,tief in (('Ziegel rot','c0563c','8c3827'), ('Ziegel braun','9a5641','6d392b'), ('Ziegel alt','ab6248','7d4232'), ('Ziegel dunkel','7f5346','593830'), ('Ziegel burg','935b47','663d2f')):
    city_pantiles(name,ton,tief,rib=.115,course=.06)
for name,ton,rauh,metall in (
        ('Schiefer','59606c',.55,.12), ('Eisen','33373a',.45,.35), ('Stahl','aeb4b8',.4,.5), ('Gold','f1bf58',.3,.7), ('Dunkel','2d2a2b',.9,0.), ('Schatten','4a4543',.9,0.), ('Gummi','26282b',.8,0.),
        ('Tuch weiß','fdfaf2',.7,0.), ('Tuch rot','c94a3b',.7,0.), ('Tuch gelb','efc452',.7,0.), ('Tuch grün','5d9471',.7,0.), ('Tuch blau','4d7fa8',.7,0.),
        ('Lack rot','c0382c',.38,.05), ('Lack weiß','fbfaf5',.32,.03), ('Lack grün','3f7350',.38,.05), ('Lack blau','33608f',.36,.06),
        ('Haut','dea27b',.7,0.), ('Flasche','2f6238',.2,.05), ('Etikett','f4e9cf',.7,0.), ('Wein hell','ecd27a',.25,0.), ('Brot','c98f4f',.8,0.)):
    surface(name,ton,rauh,metall)
for name,ton,tief,k in (('Holz','8a6242','62432c',7.), ('Holz hell','c19a68','9a7448',7.), ('Holz grau','9c8f7e','7a6e60',7.), ('Wiege','b98a55','8d6338',14.),
                        ('Trauben hell','c9cc5e','93a03c',12.), ('Trauben dunkel','4c457f','2c2952',12.)):
    surface(name,ton,.8,texture=(tief,(k,k,k),.02))
for name,ton,tief in (
        ('Burgputz','f1e0b9','d8bf8d'), ('Burgweiß','fbf4e4','e6dac0'), ('Domputz','eee0c6','d3bf9c'), ('Marienputz','fbf5e9','e6dcc8'), ('Residenzstein','e9c987','c99f58'),
        ('Rotsandstein','c06a53','984b3b'), ('Werkstein','eee2c8','d3c3a1'), ('Kirchenstein','d9c8a7','b7a17a')):
    surface(name,ton,.86,texture=(tief,(1.7,1.9,2.4),.01))


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Teil(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., dreh=0., k=1.):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), k
        self.dreh = dreh+(i.dreh if isinstance(i,Teil) else 0.)
        self.c, self.s = cos(dreh)*k, sin(dreh)*k

    def ort(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.ort(*p) if isinstance(self.i,Teil) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.i.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Form(city_parts):
    """Bends or tilts whatever is added to it. lage moves a point (u, v, w)."""
    def __init__(self, i, lage):
        super().__init__()
        self.i, self.lage = i, lage

    def add(self, vs, fs, m):
        self.i.add([self.lage(*v) for v in vs],fs,m)


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


class Linie:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, punkte, schritt=.4):
        weg = np.array(bd._walk([tuple(map(float,p)) for p in punkte],schritt))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lang = float(self.s[-1])

    def bei(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def nah(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, weit, lauf = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            fern = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = fern.argmin(1), np.arange(len(r))
            weit.append(fern[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            lauf.append(self.s[k]+t[i,k]*l[k])
        weit, lauf = np.concatenate(weit), np.concatenate(lauf)
        return (float(weit[0]),float(lauf[0])) if np.ndim(x) == 0 else (weit.reshape(np.shape(x)),lauf.reshape(np.shape(x)))

    def längs(self, x, d):
        """How far along the line the point nearest to (x, d) lies."""
        return float(self.s[np.hypot(self.p[:,0]-x,self.p[:,1]-d).argmin()])

    def weg(self, s0=0., s1=None, schritt=.6):
        s1 = self.lang if s1 is None else s1
        return [self.bei(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/schritt)))]


def gelände(name, xs, ds, höhe, gilt, m, glatt=True, saum=(), **merkmale):
    """A height field over a grid, only the cells that gilt allows. Corners beyond a line of saum, (line, offset, side), move onto it."""
    X, Y = np.meshgrid(xs,ds,indexing='ij')
    mitte = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(gilt(mitte(X),mitte(Y)))
    n = X.shape[1]
    zellen = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    X, Y = X.ravel().copy(), Y.ravel().copy()
    for linie,o,k in saum:
        nr = np.unique(zellen)
        s, lauf = linie.nah(X[nr],Y[nr])
        draußen = k*(s-o) < 1e-6
        for e,l in zip(nr[draußen],lauf[draußen]):
            X[e], Y[e], _ = linie.bei(float(l),o)
        weg = np.zeros(len(X),bool)
        weg[nr[draußen]] = True
        zellen = zellen[~weg[zellen].all(1)]
    used, back = np.unique(zellen,return_inverse=True)
    x, d = X[used], Y[used]
    z = np.broadcast_to(höhe(x,d),x.shape)
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,glatt)
    for k,f in merkmale.items():
        ob.data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(np.broadcast_to(f(x,d),x.shape),np.float32))
    return ob


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


# --- Lie of the land --------------------------------------------------------------------------------------------------
PEGEL, HORIZONT = -.9, .412
# The two banks of the Main, both down the river and towards us. Water lies on the left of the town's bank and on the right of the castle's.
OST = Linie([(8.,112.),(3.4,96.),(-1.6,82.),(-5.4,69.),(-7.2,56.),(-6.8,45.),(-5.4,36.),(-4.2,28.),(-4.3,21.),(-4.4,15.),(-3.7,9.8),(-1.,6.),(3.6,3.5),(9.,1.5),(16.,-.9),(24.,-3.7),(36.,-8.),(54.,-14.)])
WEST = Linie([(14.,112.),(8.6,95.),(3.4,81.),(-.4,68.),(-2.,56.),(-1.6,45.),(.6,36.),(3.1,28.),(3.9,22.6),(5.6,18.6),(9.2,15.8),(15.,13.),(24.,9.4),(36.,4.6),(54.,-2.)])
FUSS = Linie([(4.,74.),(1.2,58.),(.1,47.),(.2,40.),(2.,34.),(5.2,29.8),(9.,27.4),(14.,26.),(20.,25.4),(28.,25.8),(40.,28.),(56.,32.)])     # the foot of the castle hill, which rises on its left
GLEIS = Linie([(54.,-16.6),(36.,-10.6),(24.,-6.2),(16.,-3.3),(9.,-.9),(3.6,1.),(-1.2,3.2),(-6.,5.2),(-12.,7.),(-20.,8.4),(-32.,10.),(-50.,11.)])
MULDE = Linie([(-46.,-37.),(-28.,-30.5),(-16.,-25.5),(-9.,-20.5),(-4.4,-14.5),(-1.6,-8.5),(.2,-3.),(1.2,.4)])      # the hollow between the spur and our slope
KAMM = Linie([(-50.,-1.),(-30.,-2.),(-20.,-3.),(-12.,-4.6),(-7.,-6.),(-3.8,-6.6),(-1.2,-5.),(.6,-1.6)])            # the ridge of the spur
senke = linse.recede(27.,0.,100.,HORIZONT)
_d = np.linspace(-110.,130.,700)
_r, _g = np.array([linse.reach(float(d)) for d in _d]), np.array([senke(float(d)) for d in _d])
tal = lambda d: np.interp(d,_d,_g)                  # the valley floor sinks away towards the horizon
sicht = lambda x, d, mehr=3.: np.abs(x) < np.interp(d,_d,_r)+mehr
BURG, HOF, BURGMASS = (7.25,36.6,-.2), 3.35, 1.04     # the place and the turn of the castle, the level of its court, its scale
STUFEN, ANTEIL = 4, .62                             # terraces of the spur, and the share of the walls in its height
NEIG = .32                                          # our slope falls towards the river, a little to the right
hangab = lambda x, d: -(np.asarray(d)+NEIG*(np.asarray(x)-3.))     # distance up our slope from the foot of the vineyard
KANTEN = (13.,29.,46.)                              # the terrace walls of our slope, by that distance
_sohle = [MULDE.längs(*p) for p in ((-46,-37),(-28,-30.5),(-16,-25.5),(-9,-20.5),(-4.4,-14.5),(-1.6,-8.5),(.2,-3),(1.2,.4))], (7.4,5.4,3.7,2.5,1.4,.6,.25,.15)
_grat = [KAMM.längs(*p) for p in ((-50,-1),(-30,-2),(-20,-3),(-12,-4.6),(-7,-6),(-3.8,-6.6),(-1.2,-5),(.6,-1.6))], (9.2,8.8,8.1,6.7,4.9,3.,1.,.15)
_hang = (0.,2.5,5.,9.,12.999,13.,28.999,29.,45.999,46.,54.,66.,78.,100.), (.1,.3,1.,2.3,3.,3.45,5.3,5.85,7.4,8.,8.1,9.7,11.2,13.2)
HÜTTE = (-7.3,-6.3,.34)                             # the winegrower's hut on the nose of the spur


def person(d):
    """Height of a grown person at depth d. Things near the viewer are drawn larger than the town."""
    return max(.3,.6-.02*(d+6.)) if d > -6. else .6+.0165*(-d-6.)


def anteil(x, d):
    """How far up the front of the spur a place lies, 0 in the hollow and 1 on the ridge."""
    m, k = MULDE.nah(x,d)[0], KAMM.nah(x,d)[0]
    return np.where(m <= 0.,0.,np.where(k >= 0.,1.,m/np.maximum(m-k,1e-6)))


def stein(x, d, stufe=None):
    """The vineyard hill: our slope with its terraces, the hollow, and the spur on the left with its walls. stufe holds the terrace of the spur fixed."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    (m,lm), (k,lk) = MULDE.nah(x,d), KAMM.nah(x,d)
    sohle, grat = np.interp(lm,*_sohle), np.interp(lk,*_grat)
    vorn = sohle+(np.interp(hangab(x,d),*_hang)-sohle)*weich(-m/8.5)
    q = np.clip(m/np.maximum(m-k,1e-6),0.,.99999)*STUFEN
    i = np.floor(q) if stufe is None else float(stufe)
    sporn = sohle+np.maximum(grat-sohle,0.)*(i+ANTEIL+(1.-ANTEIL)*np.clip(q-i,0.,1.))/STUFEN
    z = np.where((m <= 0.)&(stufe is None),vorn,np.where((k <= 0.)|(stufe is not None),sporn,grat*(1.-weich(k/9.))))
    a, b, c, s = x-HÜTTE[0], d-HÜTTE[1], cos(HÜTTE[2]), sin(HÜTTE[2])
    platz = weich((1.75-np.abs(c*a+s*b))/.5)*weich((1.35-np.abs(c*b-s*a))/.5)
    z = z+(4.95-z)*platz
    g = np.abs(GLEIS.nah(x,d)[0])
    z = .12+(z-.12)*weich((g-1.1)/1.8)
    return float(z) if z.ndim == 0 else z


def burgberg(x, d):
    """The castle hill, a saddle on its right, and behind that the wooded hill of the pilgrims' church."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    s = FUSS.nah(x,d)[0]
    z = np.where(s > 0,(3.1-1.*weich((x-16.)/7.))*(1.-np.exp(-np.maximum(s,0.)/3.3)),.4*s)
    z = z+4.*weich((x-14.)/10.)*weich((d-41.)/15.)*(1.-.75*weich((d-57.)/12.))*(s > 0)+tal(d)
    return float(z) if z.ndim == 0 else z


def höhenlinie(t):
    """The line on the front of the spur where anteil is t, from the left to the nose."""
    punkte = []
    for q in np.linspace(0.,1.,60):
        (a,b,_), (e,f,_) = MULDE.bei(q*MULDE.lang), KAMM.bei(q*KAMM.lang)
        lo, hi = 0., 1.
        for _ in range(18):
            w = (lo+hi)/2
            lo, hi = (w,hi) if float(anteil(a+w*(e-a),b+w*(f-b))) < t else (lo,w)
        punkte.append((a+hi*(e-a),b+hi*(f-b)))
    return Linie(punkte)


class Raster:
    """A function sampled on a grid once and read between its points ever after."""
    def __init__(self, a, b, schritt, fn):
        self.a, self.schritt = a, schritt
        self.z = fn(*np.meshgrid(np.arange(a[0],b[0]+schritt,schritt),np.arange(a[1],b[1]+schritt,schritt),indexing='ij'))

    def __call__(self, x, d):
        u, v = (np.clip((np.asarray(p,float)-a)/self.schritt,0.,n-1.001) for p,a,n in zip((x,d),self.a,self.z.shape))
        i, j = u.astype(int), v.astype(int)
        u, v, z = u-i, v-j, self.z
        w = (1-u)*((1-v)*z[i,j]+v*z[i,j+1])+u*((1-v)*z[i+1,j]+v*z[i+1,j+1])
        return float(w) if np.ndim(w) == 0 else w


# The ways: the walk past the table down to the river, its branch up the hollow, and the track beside the railway. Offsets in metres.
WEG = Linie([(9.6,-86.),(8.6,-72.),(6.9,-61.),(5.8,-54.),(5.3,-49.),(4.4,-44.),(2.3,-39.),(-.2,-34.6),(-2.2,-30.),(-3.2,-25.5),(-3.7,-20.),(-3.3,-14.5),(-1.6,-9.),(.3,-4.4),(1.6,-1.6)])
HOHLWEG = Linie([(-3.7,-19.),(-6.,-20.2),(-9.6,-22.4),(-16.4,-27.2),(-28.2,-32.),(-46.,-38.6)])
FAHRWEG = Linie([GLEIS.bei(float(s),1.75)[:2] for s in np.linspace(0.,GLEIS.lang-1.,40)])
halb = lambda d: 1.15*np.vectorize(person)(d)/1.72  # half the width of a way


def vom_weg(x, d):
    """Distance from the edge of the nearest way, negative on it."""
    return np.minimum(np.minimum(np.abs(WEG.nah(x,d)[0]),np.abs(HOHLWEG.nah(x,d)[0])),np.abs(FAHRWEG.nah(x,d)[0]))-halb(d)


TISCH = (.1,-50.2,.1)                               # the table in the middle of the third terrace
grund = Raster((-40.,-88.),(40.,12.),.2,stein)
wegnah = Raster((-40.,-88.),(40.,12.),.2,vom_weg)
MAUERN = [höhenlinie(t/STUFEN) for t in range(STUFEN)]
kante = lambda y: Linie([(x,-y-NEIG*(x-3.)) for x in np.arange(38.,-22.,-1.5)])
TERRASSEN = [kante(y) for y in KANTEN]              # their upper side lies on the left

# The vineyards of our slope: from and to by hangab, side of the walk (1 left, -1 right), bearing of the rows from the line of sight, their distance in real metres, ripeness
LAGEN = ((13.,29.,-1,17.7,2.1,.62), (13.,29.,1,-9.,2.1,.35), (29.,46.,-1,17.7,2.1,.34), (29.,46.,1,-15.,2.1,.72), (46.,54.,-1,17.7,2.2,.6), (46.,54.,1,-15.,2.2,.4), (54.,90.,-1,17.7,2.2,.45), (54.,90.,1,-15.,2.2,.66))


def reihenabstand(lage):
    """Distance between the rows of a vineyard in metres of the picture."""
    return lage[4]*person(-min(70.,(lage[0]+lage[1])/2))/1.72


def reihe_in(lage, x, d):
    """Number of the row, with its fraction, that runs through a place."""
    a = radians(lage[3])
    return (np.asarray(x)*cos(a)-np.asarray(d)*sin(a))/reihenabstand(lage)


def pflanzbar(x, d):
    """Distance inside the planted ground of our slope, negative on ways, walls, the terrace of the table and the grass in the hollow."""
    y = hangab(x,d)
    r = np.minimum(wegnah(x,d)-.12,-MULDE.nah(x,d)[0]-1.6)
    for k in KANTEN:
        r = np.minimum(r,np.where(y > k,y-k-.75,k-y-.2))
    v = np.asarray(d)-TISCH[1]
    e = np.hypot((np.asarray(x)-TISCH[0])/5.1,v/np.where(v < 0.,7.6,4.3))
    return np.minimum(r,np.minimum((e-1.)*4.5,y-9.6))


# --- Ground -----------------------------------------------------------------------------------------------------------
def weinbergboden():
    """Vineyard soil: mown grass between the rows, stony earth below them, pale gravel on the ways."""
    g = bd._Graph(surface('Weinberg','8ea552',.94,texture=('66803a',(1.4,1.4,2.2),.02)))
    merk = lambda n: g.node('Attribute',attribute_name=n).outputs['Fac']
    pas = lambda w,a,b: g.node('MapRange',w,a,b,0.,1.).outputs[0]
    korn = g.noise(4.6,4.)
    gras = g.blend(pas(g.math('MULTIPLY_ADD',g.noise(2.6,4.),.55,g.math('MULTIPLY',g.noise(.45,2.),.45)),.4,.6),color('6c8839'),color('a3b259'))
    erde = g.blend(pas(g.noise(3.6,4.),.34,.66),color('8d6b48'),color('bfa074'))
    fern = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',merk('Reihe'),.5)),.5))
    streif = g.math('SUBTRACT',1.,pas(g.math('MULTIPLY_ADD',g.math('SUBTRACT',korn,.5),.24,fern),.15,.25))
    ton = g.blend(g.math('MULTIPLY',streif,merk('Rebe')),gras,erde)
    kies = g.blend(pas(g.noise(3.2,3.),.36,.64),color('d8ab69'),color('f0ce92'))
    ton = g.blend(pas(g.math('MULTIPLY_ADD',g.math('SUBTRACT',korn,.5),.5,merk('Weg')),.42,.58),ton,kies)
    g.set(g.bs.inputs['Base Color'],ton)


weinbergboden()
group('08  •  Gelände')
XS = np.arange(-46.,46.1,.8)
KAI = OST.längs(-3.2,9.)                            # here the quay of the town ends and the bank below the vineyard begins
gelände('Road bed',XS,np.arange(4.,45.1,.8),lambda x,d: tal(d)-.03*(d > 34.5),lambda x,d: (OST.nah(x,d)[0] < np.where(OST.nah(x,d)[1] > KAI+.1,-1.75,.3))&(GLEIS.nah(x,d)[0] < 0.)&(KAMM.nah(x,d)[0] > 9.)&sicht(x,d,5.),'Pflaster',saum=[(OST,-.1,-1)])
gelände('Castle slopes and paving',XS,np.arange(-6.,35.3,.8),lambda x,d: tal(d),lambda x,d: (WEST.nah(x,d)[0] > -.3)&(FUSS.nah(x,d)[0] < 1.)&sicht(x,d,5.),'Pflaster',saum=[(WEST,.1,1)])
gelände('Castle hill',np.arange(-2.,46.1,.5),np.arange(22.,72.,.5),burgberg,lambda x,d: (FUSS.nah(x,d)[0] > -.3)&sicht(x,d,4.),'Burghang')
gelände('Bank',np.arange(-6.,14.,.5),np.arange(34.,62.6,.5),lambda x,d: tal(d)-.02*(d < 35.5),lambda x,d: (WEST.nah(x,d)[0] > -.3)&(FUSS.nah(x,d)[0] < 1.)&sicht(x,d,5.),'Wiese',saum=[(WEST,.1,1)])
fuß = lambda x,d: 1.15*weich((.14-vom_weg(x,d))/.34)
FEIN = np.arange(-40.,40.1,.4)
for i,(a,b) in enumerate(zip((-3.,*KANTEN),(*KANTEN,84.))):      # our slope, one sheet for each terrace
    unten, oben = kante(a) if i else None, kante(b) if i < 3 else None
    saum = ([(oben,0.,-1)] if oben else [])+([(unten,0.,1)] if unten else [])+[(MULDE,-.02,-1)]
    if not i:
        saum.append((OST,-1.4,-1))
    def rebland(x, d, i=i):
        return weich(pflanzbar(x,d)/.4+.3)
    def reihen(x, d, a=a, b=b):
        seite = WEG.nah(x,d)[0] > 0.
        links, rechts = (next(l for l in LAGEN if l[2] == k and l[0] >= max(13.,a)-.1) for k in (1,-1))
        return np.where(seite,reihe_in(links,x,d),reihe_in(rechts,x,d))
    ys = np.arange(-86.,8.,.4)
    gelände('Contour field',FEIN,ys,lambda x,d,a=a,b=b: stein(x,np.where(hangab(x,d) < a+.002,d-.004,np.where(hangab(x,d) > b-.002,d+.004,d))),
            lambda x,d,a=a,b=b: (hangab(x,d) > a-.3)&(hangab(x,d) < b+.3)&(MULDE.nah(x,d)[0] < .3)&(OST.nah(x,d)[0] < .3)&(GLEIS.nah(x,d)[0] > -2.4)&sicht(x,d,5.),
            'Weinberg',saum=saum,Rebe=rebland,Reihe=reihen,Weg=fuß)
REIHE_SPORN = .86                                   # distance between the rows on the spur
for i in range(STUFEN):                             # the terraces of the spur and its ridge
    oben = MAUERN[i+1] if i < STUFEN-1 else KAMM
    gelände('Contour field',np.arange(-40.,2.,.3),np.arange(-40.,1.,.3),lambda x,d,i=i: stein(x,d,i),
            lambda x,d,i=i: (MAUERN[i].nah(x,d)[0] > -.25)&(oben.nah(x,d)[0] < .25)&sicht(x,d,5.),'Weinberg',saum=[(MAUERN[i],.0,1),(oben,.0,-1)],
            Rebe=lambda x,d,i=i: weich((MAUERN[i].nah(x,d)[0]-.2)/.2)*weich((-oben.nah(x,d)[0]-.15)/.2)*weich((np.hypot(np.asarray(x)-HÜTTE[0],np.asarray(d)-HÜTTE[1])-1.9)/.4),
            Reihe=lambda x,d,i=i: MAUERN[i].nah(x,d)[1]/REIHE_SPORN,Weg=lambda x,d: fuß(x,d))
gelände('Contour field',np.arange(-48.,3.,.5),np.arange(-9.,12.,.5),stein,lambda x,d: (KAMM.nah(x,d)[0] > -.25)&(KAMM.nah(x,d)[0] < 12.)&(OST.nah(x,d)[0] < .3)&(GLEIS.nah(x,d)[0] > -2.4)&sicht(x,d,5.)&(x < 1.2),
        'Weinberg',saum=[(KAMM,0.,1),(OST,-1.4,-1)],Rebe=lambda x,d: 0.*x,Reihe=lambda x,d: 0.*x,Weg=fuß)
gelände('Contour field',np.arange(-1.2,3.1,.2),np.arange(-3.9,1.3,.2),lambda x,d: stein(x,d)-.005,lambda x,d: x > -9.,'Weinberg',Rebe=lambda x,d: 0.*x,Reihe=lambda x,d: 0.*x,Weg=fuß)      # below the seam where the spur runs out


# --- Dry stone walls --------------------------------------------------------------------------------------------------
def bruchstein(name, ton, tief, hell, dunkel, b=.2, h=.085, fuge='8d7f68'):
    """Rubble laid without mortar: courses of flat stones in many shades with dark joints."""
    g = bd._Graph(surface(name,ton,.92,texture=(tief,(2.6,2.6,3.4),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ort = g.node('CombineXYZ',g.math('ADD',q[0],g.math('MULTIPLY',q[1],.9)),q[2]).outputs[0]
    welle = g.node('VectorMath',g.node('TexNoise',ort,None,3.4,2.).outputs[1],(.09,.06,0.),operation='MULTIPLY').outputs[0]
    steine = g.node('TexBrick',g.node('VectorMath',ort,welle,operation='ADD').outputs[0],color(hell),color(dunkel),color(fuge),1.,.012,.4,-.1,b,h,squash=.6,squash_frequency=3)
    mix = g.blend(.75,g.bs.inputs['Base Color'].links[0].from_socket,steine.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',steine.outputs[1],.7),mix,color(fuge)))
    beule = g.node('Bump')
    beule.invert = True
    beule.inputs['Distance'].default_value, beule.inputs['Strength'].default_value = .03,.6
    g.nt.links.new(steine.outputs[1],beule.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,beule.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


bruchstein('Trockenmauer','e4d9c0','bba988','fffaf0','c9b797')
surface('Deckstein','ebe2cd',.88,texture=('c9bb9e',(3.4,3.4,3.4),.02))


def mauer(p, linie, s0, s1, unten, oben, dick=.24, schritt=.55, frei=()):
    """A retaining wall along a line, the ground behind it on the left. unten and oben are heights at (x, d), frei are gaps (from, to) for stairs."""
    s, stein_ = s0, Random(round(s0*7)+round(linie.lang*13))
    while s < s1-.05:
        e = min(s1,s+schritt*stein_.uniform(.7,1.3))
        lücke = next((g for g in frei if g[0]-.02 < s < g[1]-.02),None)
        if lücke:
            s = lücke[1]
            continue
        e = min([e]+[g[0] for g in frei if s < g[0] < e])
        (x,d,a), (X,D,A) = linie.bei(s), linie.bei(e)
        reihe = []
        hoch = stein_.uniform(-.012,.02)
        for q,r,b in ((x,d,a),(X,D,A)):
            o_, u_ = float(oben(q,r)), float(unten(q,r))
            if o_-u_ < .012:
                break
            reihe.append([(q-sin(b)*o,r+cos(b)*o,z) for o,z in ((-.03,u_-.22),(.03,o_+.03),(-.02,o_+.03),(-.02,o_+.1+hoch),(dick,o_+.1+hoch),(dick,o_-.12))])
        if len(reihe) == 2:
            U, V = reihe
            for j in range(5):
                p.face([V[j],U[j],U[j+1],V[j+1]],'Trockenmauer' if j == 0 else 'Deckstein')
            p.face(U,'Deckstein')
            p.face(V[::-1],'Deckstein')
        s = e


group('10  •  Weinbergsmauern')
p = city_parts()
kreuzung = lambda linie: linie.längs(*min(((x,d) for x,d,_ in WEG.weg(0.,None,.2)),key=lambda q: abs(linie.nah(*q)[0])))
TREPPEN = []                                        # stairs: x, d, course upwards, width, foot, top
for linie,y in zip(TERRASSEN,KANTEN):
    s, b = kreuzung(linie), 0.
    x, d, a = linie.bei(s)
    b = float(halb(d))
    unter = lambda q,r,y=y: float(stein(q,-y+.02-NEIG*(q-3.)))
    ober = lambda q,r,y=y: float(stein(q,-y-.02-NEIG*(q-3.)))
    mauer(p,linie,0.,linie.längs(*MULDE.bei(MULDE.längs(*min(((x_,d_) for x_,d_,_ in linie.weg(0.,None,.2)),key=lambda q: abs(MULDE.nah(*q)[0]))))[:2]),unter,ober,frei=[(s-b,s+b)])
    TREPPEN.append((x,d,a+pi/2,2*b,unter(x,d),ober(x,d)))
for i,linie in enumerate(MAUERN):
    unter = (lambda q,r: float(stein(q+.02,r-.03))) if i == 0 else (lambda q,r,i=i: float(stein(q,r,i-1)))
    mauer(p,linie,2.,linie.lang-.6,unter,lambda q,r,i=i: float(stein(q,r,i)))
p.draw('Weinbergsmauern',0,0,0)


# --- Light ------------------------------------------------------------------------------------------------------------
def leuchten(name, ton, glas=None, **kraft):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,ton,.6 if glas is None else .22,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if glas:
        bs.inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft[m],f)


def anstrahlen(name, unten, oben, kraft, ton='ffdcb0'):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    farbe = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    flach = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,unten,oben,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flach,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,farbe,color(ton),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.015,dusk=.2*kraft,night=.27*kraft,dawn=.03))))


leuchten('Fensterlicht','ffb765','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
leuchten('Schaufenster','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
leuchten('Zugfenster','ffe2ae','39464e',day=.02,evening=.28,dusk=.95,night=1.2,dawn=.3)
leuchten('Schlusslicht','ff3322','93212a',day=.36,evening=1.3,dusk=2.8,night=3.6,dawn=1.2)
leuchten('Richtung','ffb834','51422a',day=.44,evening=.75,dusk=1.7,night=2.,dawn=.59)
leuchten('Laternenglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
SCHEIBEN = ('cool','smoke','Fensterlicht','cool','smoke','Fensterlicht','smoke','cool','smoke','Fensterlicht')
KLEIDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HAAR = ('49342a','322a23','c9a279','dcc08a','8a5a3a')
lampen, leute = [], []                              # (place, watt[, tone]) and (x, d, z, number of people)

# --- Plants -----------------------------------------------------------------------------------------------------------
grün, saat, auf, HOCH = Random(1134), np.random.default_rng(1134), xyz(0,0,1)-xyz(0,0,0), np.array((0.,0.,1.))
TÖNE = ('3c552b','4f7a2c','6a963a','8bb045','a8c04a','c3ca4e','d9cf4e','ead04e','ecc044','dda83e',                                # 0-9 vines from green to gold
        '2f4e2a','487234','668a3c','89ae4b','a8c55b', '4b5a2b','7d8a38','b0a041','d6b44e','e3c65f', '28442a','3a5f33','557f42','7b9c50',     # 10 limes, 15 walnuts that turn, 20 woods
        '24402c','34583a','4b7048', '33562e','4f7d3d','6f9f4f')                                                                    # 24 yews, 27 roses and hedges
LINDE, WALNUSS, WALD, EIBE, HECKE = (10,11,12,13,14), (15,16,17,18,19), (20,21,22,23), (24,25,26,25), (27,28,29,28)
HERBST = ('d27632','b74926','e59029')
laub = Batch([foliage('Laub '+h,h) for h in TÖNE+HERBST])
blüte = Batch([foliage('Blüte '+h,h) for h in ('47743c','c8323a','e889a0','fbf3e6','f3c34e','ee8c62', '9caa3e','c3c757','e4df8c', '2d2b54','47427f','7470aa')])
ROT, ROSA, WEISS, GELB, LACHS = range(1,6)
HELL, BLAU = (6,7,8), (9,10,11)                     # white and blue grapes
holz = city_parts()


def gepflanzt(was, brise=.3):
    """Hand over what has been planted so far."""
    if laub.fs:
        laub.flush('Crown clusters • '+was)['breeze'] = brise
    if blüte.fs:
        blüte.flush('Terrace flowers • '+was)['breeze'] = .16
    if holz.vs:
        holz.draw('Bark • '+was,0,0,0)
        holz.__init__()


def blätter(ecken, töne):
    """Add leaves given as an array (n, 4, 3) in metres of the picture."""
    od, n = len(laub.vs), len(ecken)
    p = ecken.reshape(-1,3)
    laub.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    laub.fs.extend((k,k+1,k+2,k+3) for k in range(od,od+4*n,4))
    laub.ids.extend(np.asarray(töne).tolist())


einheit = lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def traube(x, d, z, r, ton, fein=False):
    """A bunch of grapes that hangs from a point."""
    a0 = grün.uniform(0.,tau)
    if fein:
        ringe = [[xyz(x+r*w*cos(a0+tau*i/5),d+r*w*sin(a0+tau*i/5),z-r*h) for i in range(5)] for h,w in ((.1,.7),(.75,1.),(1.6,.62))]
        for a,b in zip(ringe,ringe[1:]):
            for i in range(5):
                blüte.face([b[i],b[(i+1)%5],a[(i+1)%5],a[i]],grün.choice(ton))
        for i in range(5):
            blüte.face([xyz(x,d,z-2.5*r),ringe[2][(i+1)%5],ringe[2][i]],ton[0])
        return
    w = [xyz(x+r*cos(a0+tau*i/4),d+r*sin(a0+tau*i/4),z-.6*r) for i in range(4)]
    for i in range(4):
        blüte.face([xyz(x,d,z-2.4*r),w[(i+1)%4],w[i]],ton[i%2])
        blüte.face([w[i],w[(i+1)%4],xyz(x,d,z)],ton[1+i%2])


def rebstock(x, d, z, kurs, dl, nach, s, reife, n, bok, trauben, ton, fein, kern=0):
    """One vine on its wires. kurs is the course of the row, dl its length, nach the slope, s metres for a real one, bok the side towards us."""
    span = TreeSpan(x,d,z,laub,blüte,holz)
    e = einheit(np.array((cos(kurs),sin(kurs),nach)))
    w, P = np.array((-sin(kurs),cos(kurs),0.))*bok, np.array((x,d,z))
    if fein:
        holz.tube(tuple(P-HOCH*.08*s),tuple(P+HOCH*.7*s+e*.06*s),.045*s,'Bark',.034*s,3)
    r = [[P+e*dl*t+w*u*s+HOCH*h*s for u,h in ((-.11,.5),(-.2,1.),(-.05,1.62),(.05,1.62),(.2,1.),(.11,.5))] for t in (-.5,.5)]
    for i in range(0 if fein else 1,5):              # a dark core keeps the light from shining through the wall of leaves
        laub.face([xyz(*r[0][i]),xyz(*r[0][i+1]),xyz(*r[1][i+1]),xyz(*r[1][i])],kern)
    t, h = saat.uniform(-.54,.54,n), saat.random(n)**.8
    b = np.where(saat.random(n) < .7,1.,-1.)
    q = P+e*(t*dl)[:,None]+w*(b*(.28-.17*h)*saat.uniform(.8,1.25,n)*s)[:,None]+HOCH*((.5+1.36*h+.12*np.sin(9.*t+x+3.*d)*h)*s)[:,None]
    nor = einheit(w*(b*(1.-.55*h))[:,None]+HOCH*(.2+.95*h)[:,None]+saat.uniform(-.28,.28,(n,3)))
    osb, a = einheit(np.cross(np.broadcast_to(e,nor.shape),nor)), saat.uniform(-.7,.7,n)[:,None]
    f = einheit(e*np.cos(a)+osb*np.sin(a))
    o = np.cross(nor,f)
    k = (saat.uniform(.13,.2,n)*s*(1.139 if fein else 1.22))[:,None]
    gold = .82*reife+.1*h+saat.uniform(-.2,.2,n)
    töne = 1+np.clip(gold*9,0,8.99).astype(int)
    if d < -12.:
        # Colour turns in small groups, starting on exposed canes.
        rust = (gold+.18*sin(x+.32*d)>.89)&(h>.27)
        töne[rust] = len(TÖNE)+(np.arange(n)[rust]+int(d))%len(HERBST)
    blätter(np.stack((q-f*k*.95-o*k*.3,q-o*k*.95,q+f*k*.95-o*k*.2,q+o*k*.95),1),töne)
    for i in range(trauben):                         # the grapes hang below the leaves, most of them on our side
        v = 1. if saat.random() < .85 else -1.
        c = P+e*dl*((i+saat.uniform(.15,.85))/trauben-.5)+w*v*saat.uniform(.22,.31)*s+HOCH*saat.uniform(.66,1.)*s
        traube(*c.tolist(),saat.uniform(.1,.135)*s*(1. if fein else 1.15),ton,fein)
    span.finish()


stickel = city_parts()                              # the posts
ZEILENENDE = []                                     # both ends of every row: x, d, course outwards, scale


def zeile(x, d, kurs, lang, reife, bok, blatt, trauben, ton=HELL, fein=False, hoch=1.):
    """A row of vines that starts at (x, d)."""
    c, e = cos(kurs), sin(kurs)
    s = person(d+.5*lang*e)/1.72*hoch
    n = max(1,round(lang/(1.35*s)))
    dl = lang/n
    for i in range(n):
        m = (i+.5)*dl
        X, Y = x+m*c, d+m*e
        z = grund(X,Y)
        g = reife+.16*sin(.45*X+.31*Y)+.1*sin(1.3*X-.9*Y)+saat.uniform(-.09,.09)
        rebstock(X,Y,z,kurs,dl*1.03,(grund(X+.3*c,Y+.3*e)-grund(X-.3*c,Y-.3*e))/.6,s,g,blatt,bok,trauben,ton,fein)
        if i%4 == 2:
            stickel.vertical(X+.05*s,Y,z-.1,z+2.05*s,.034*s,'Holz grau',n=4)
    for m,k in ((-.06*s,-1),(lang+.06*s,1)):
        X, Y = x+m*c, d+m*e
        z = grund(X,Y)
        stickel.vertical(X,Y,z-.1,z+2.05*s,.05*s,'Holz grau',n=5 if fein else 4)
        if fein:
            g = X+k*.75*s*c, Y+k*.75*s*e
            stickel.tube((X,Y,z+1.8*s),(*g,grund(*g)-.03),.014*s,'Stahl',n=3)
        ZEILENENDE.append((X,Y,kurs+(0. if k > 0 else pi),s))


group('20  •  Weinberg')
for lage in LAGEN:                                  # our slope
    y0, y1, seite, winkel, _, reife = lage
    a, b = radians(winkel), reihenabstand(lage)
    t = np.arange(-20.,84.,.1)
    for nr in range(-46,47):
        X, Y = nr*b*cos(a)-t*sin(a), -nr*b*sin(a)-t*cos(a)      # towards us
        gut = (hangab(X,Y) > y0) & (hangab(X,Y) < y1) & (Y > -77.) & sicht(X,Y,1.4)
        if not gut.any():
            continue
        i = np.flatnonzero(gut)
        X, Y = X[i], Y[i]
        gut = (pflanzbar(X,Y) > .28) & (np.where(WEG.nah(X,Y)[0] > 0.,1,-1) == seite) & (np.diff(i,prepend=i[0]-1) == 1)
        wechsel = np.flatnonzero(np.diff(np.concatenate([[0],gut.astype(int),[0]])))
        for p0,p1 in zip(wechsel[::2],wechsel[1::2]):
            lang = .1*(p1-p0-1)
            if lang > 1.:                            # from the lower end up the slope
                nah = y0 > 45.
                zeile(float(X[p1-1]),float(Y[p1-1]),pi/2-a,lang,reife,-1. if a > 0. else 1.,76 if y0 > 50. else 66 if nah else 46 if y0 > 28. else 32,3 if nah else 2 if y0 > 28. else 0,BLAU if lage is LAGEN[3] else HELL,nah)
for i in range(STUFEN-1):                           # the terraces of the spur, their rows run up the slope
    linie, oben = MAUERN[i], MAUERN[i+1] if i < STUFEN-1 else KAMM
    for nr in range(1,int(linie.lang/REIHE_SPORN)):
        x, d, a = linie.bei(nr*REIHE_SPORN,.34)
        if not sicht(x,d,1.) or linie.lang-nr*REIHE_SPORN < 1.:
            continue
        lang = 0.
        while lang < 9. and oben.nah(x+(lang+.62)*cos(a+pi/2),d+(lang+.62)*sin(a+pi/2))[0] < 0.:
            lang += .1
        e = x+.5*lang*cos(a+pi/2), d+.5*lang*sin(a+pi/2)
        if lang < .5 or hypot(e[0]-HÜTTE[0],e[1]-HÜTTE[1]) < 2.3:
            continue
        zeile(x,d,a+pi/2,lang,(.5,.68,.36,.58)[i],-1.,32,0,HELL,False,.94)
linie = MAUERN[-1]                                  # along the highest terrace they follow the wall
for reihe,o in enumerate(np.arange(.5,6.,.82)):
    lauf = [linie.bei(float(s),float(o)) for s in np.arange(.4,linie.lang-1.,.66)]
    lauf = [q if KAMM.nah(q[0],q[1])[0] < -.12 and hypot(q[0]-HÜTTE[0],q[1]-HÜTTE[1]) > 2.4+.5*sin(7.*o) and sicht(q[0],q[1],1.) else None for q in lauf]
    for j,(a,b) in enumerate(zip(lauf,lauf[1:])):
        if a and b:
            x, d = (a[0]+b[0])/2, (a[1]+b[1])/2
            s, z = .92*person(d)/1.72, grund(x,d)
            rebstock(x,d,z,atan2(b[1]-a[1],b[0]-a[0]),1.04*hypot(b[0]-a[0],b[1]-a[1]),(grund(*b[:2])-grund(*a[:2]))/hypot(b[0]-a[0],b[1]-a[1]),s,(.36,.66,.5)[reihe%3]+.16*sin(.5*x+o),42,-1.,0,HELL,False,2)
            if j%4 == 1:
                stickel.vertical(x,d,z-.1,z+2.05*s,.034*s,'Holz grau',n=4)
stickel.draw('Stickel',0,0,0)
print('REBEN Blätter',2*len(laub.fs),'Trauben',2*len(blüte.fs),flush=True)
gepflanzt('Reben',.26)

# --- Stairs in the walls ----------------------------------------------------------------------------------------------
p = city_parts()
for x,d,auf_,breit,unten,oben in TREPPEN:            # the walk climbs through a gap in every terrace wall
    s, n = person(d)/1.72, 5
    q = Teil(p,x,d,unten,auf_-pi/2)                 # its own axes: v runs up the slope
    h, t = (oben-unten)/n, .34*s
    for k in range(n):
        v = -(n-k-.5)*t+.12
        q.block(0.,v,(k+1)*h/2-.1+.004*k,breit-.02,t+.012*(k%2),(k+1)*h+.2,'Deckstein')
    for k in (-1,1):                                # its cheeks
        u0, u1, v0, v1 = k*breit/2, k*(breit/2+.26*s), .2, -n*t-.06
        f = [(u0,v0,oben-unten+.1),(u0,v1,.12),(u1,v1,.12),(u1,v0,oben-unten+.1)]
        q.face(f if k < 0 else f[::-1],'Deckstein')
        for u,r in ((u0,1),(u1,-1)):
            f = [(u,v0,-.3),(u,v1,-.3),(u,v1,.12),(u,v0,oben-unten+.1)]
            q.face(f if k*r > 0 else f[::-1],'Trockenmauer')
        f = [(u0,v1,-.3),(u1,v1,-.3),(u1,v1,.12),(u0,v1,.12)]
        q.face(f if k < 0 else f[::-1],'Trockenmauer')
for i,linie in enumerate(MAUERN):                   # steps along the walls of the spur, a flight for each terrace
    s0 = linie.lang-(5.3,4.4,3.7,2.9)[i]
    x, d, a = linie.bei(s0)
    unten, oben = float(stein(x,d,i-1)) if i else float(stein(x+.02,d-.03)), float(stein(x,d,i))
    n = 7
    for k in range(n):
        X, D, A = linie.bei(s0-.17*k,-.2)
        h = (oben-unten+.1)*(k+1)/n
        Teil(p,X,D,unten-.25,A).block(0.,0.,(h+.25)/2,.176-.004*(k%2),.36,h+.25,'Deckstein')
p.draw('Weinbergstreppen',0,0,0)

# --- People -----------------------------------------------------------------------------------------------------------
HOSEN = ('3b4a5e','4f4436','2f3a4b','6a5a45','55624c')
echt = lambda p, x, d, dreh=0., k=1., z=None: Teil(p,x,d,grund(x,d) if z is None else z,dreh,k*person(d)/1.72)     # axes in real metres


def glied(q, punkte, radien, m, n=5):
    for a,b,r,s in zip(punkte,punkte[1:],radien,radien[1:]):
        q.tube(a,b,r,m,s,n)


def mensch(q, hemd=None, hose=None, haar=None, hut=None, rock=None, schürze=None, sitzt=False, hände=None, schritt=.1, beugt=0.):
    """A person of 1.75 m who looks along -v. hände are the places of the left and the right hand."""
    hemd, hose, haar = hemd or wurf.choice(KLEIDER), hose or wurf.choice(HOSEN), haar or wurf.choice(HAAR)
    j = .47 if sitzt else .9
    for s in (-1,1):
        fuß = ((s*.09,.02,j+.06),(s*.12,-.44,j+.07),(s*.12,-.47,.06)) if sitzt else ((s*.09,0.,.93),(s*.1,s*schritt*.5-.03,.48),(s*.1,s*schritt,.06))
        glied(q,fuß,(.1,.075,.055),hose)
        q.block(fuß[2][0],fuß[2][1]-.05,.045,.1,.26,.09,'4a3a2e')
    if rock:
        rings(q,[rekt(.24,.3,j-.12,0.,-.24),rekt(.17,.22,j+.13,0.,-.12)],rock) if sitzt else lathe(q,0.,0.,[(.3,.3),(.62,.235),(.97,.145)],rock,8,stretch=.86,caps=False)
    if schürze:
        q.face([(-.17,-.27,.42),(.17,-.27,.42),(.12,-.17,.98),(-.12,-.17,.98)],schürze)
    o = q
    if beugt:                                       # leaning forward from the hips
        c, s = cos(beugt), sin(beugt)
        o = Form(q,lambda u,v,w: (u,c*v-s*(w-j),j+c*(w-j)+s*v) if w > j else (u,v,w))
    lathe(o,0.,0.,[(j-.03,.15),(j+.18,.14),(j+.42,.19),(j+.55,.165),(j+.62,.06)],hemd,8,stretch=.66)
    lathe(o,0.,-.01,[(j+.58,.052),(j+.66,.08),(j+.74,.1),(j+.82,.088),(j+.87,.03)],'Haut',8)
    lathe(o,0.,.018,[(j+.7,.1),(j+.78,.112),(j+.86,.09),(j+.905,.015)],haar,8)
    if hut:
        lathe(o,0.,0.,[(j+.82,.21),(j+.838,.21),(j+.842,.115),(j+.95,.095),(j+.965,.01)],hut,9)
    for s,h in zip((-1,1),hände or ((-.27,-.06,j-.05),(.27,-.06,j-.05))):
        a = (s*.2,0.,j+.53)
        m = (a[0]+h[0])/2+s*.06, (a[1]+h[1])/2+.05, (a[2]+h[2])/2-.05
        glied(o,(a,m,h),(.062,.05,.036),hemd if wurf.random() < .6 else 'Haut',4)
        o.vertical(*h[:2],h[2]-.05,h[2]+.05,.036,'Haut',.045,n=5)


def haufen(q, b, l, z, ton, n, r=.075, zweiter=None):
    """Bunches of grapes heaped over an area of b x l."""
    for i in range(n):
        a, k = 2.4*i, sqrt((i+.5)/n)
        u, v, h = .46*b*k*cos(a), .46*l*k*sin(a), z+.55*r+1.1*r*(1.-k*k)*(n > 14)
        lathe(q,u+wurf.uniform(-.02,.02),v+wurf.uniform(-.02,.02),[(h-1.1*r,.7*r),(h,r*wurf.uniform(.95,1.15)),(h+.75*r,.66*r),(h+1.1*r,.12*r)],zweiter if zweiter and i%5 == 2 else ton,6,i)


def kiste(q, u, v, w, ton=None, a=0., b=.6, l=.4, h=.28, m=None):
    """A crate, full of grapes if ton is given."""
    k = Teil(q,u,v,w,a)
    m = m or wurf.choice(('Lack rot','Lack rot','Lack grün','Tuch gelb'))
    rings(k,[rekt(b/2-.03,l/2-.03,0.),rekt(b/2,l/2,h),rekt(b/2+.02,l/2+.02,h),rekt(b/2+.02,l/2+.02,h+.03),rekt(b/2-.03,l/2-.03,h+.03),rekt(b/2-.04,l/2-.04,h-.12)],m,caps=True)
    if ton:
        haufen(k,b,l,h-.01,ton,13)


def butte(q, ton='Trauben hell'):
    """The tall hod that a picker carries on the back."""
    lathe(q,0.,.27,[(.86,.13),(1.2,.18),(1.58,.24)],'Holz hell',9,stretch=.8,caps=False)
    for w,r in ((.98,.152),(1.4,.218)):
        lathe(q,0.,.27,[(w,r),(w+.045,r+.008)],'Eisen',9,stretch=.8,caps=False)
    lathe(q,0.,.27,[(1.52,.225),(1.63,.17),(1.68,.04)],ton,8,stretch=.8)


def korb(q, u, v, w, ton='Trauben hell', r=.24):
    lathe(q,u,v,[(w,.72*r),(w+.17,.95*r),(w+.26,r),(w+.24,.86*r)],'Holz hell',9)
    haufen(Teil(q,u,v),1.9*r,1.9*r,w+.22,ton,10,.068)
    archivolt(q,u,v,w+.24,.92*r,.3,.02,.025,'Holz',7)


def bocksbeutel(q, u, v, w, k=1., a=0.):
    """A flat, round-bellied bottle with a plain label."""
    f = Teil(q,u,v,w,a,k)
    lathe(f,0.,0.,[(0.,.07),(.02,.1),(.08,.128),(.14,.118),(.19,.06),(.215,.027),(.29,.025)],'Flasche',10,stretch=.5)
    lathe(f,0.,0.,[(.25,.031),(.297,.031)],'Gold',7)
    f.face([(.062*cos(tau*i/8),-.0645,.09+.045*sin(tau*i/8)) for i in range(8)],'Etikett')


def glas(q, u, v, w, k=1.):
    f = Teil(q,u,v,w,0.,k)
    lathe(f,0.,0.,[(0.,.036),(.008,.03),(.012,.008),(.1,.008),(.12,.032),(.165,.043),(.21,.036)],'Wein hell',7)


def licht(x, d, z, watt, ton=None):
    lampen.append(((x,d,z),watt,ton) if ton else ((x,d,z),watt))


# --- The table --------------------------------------------------------------------------------------------------------
group('21  •  Winzerfest')
p = city_parts()
q = echt(p,*TISCH,1.16)
tuch = [(-2.12+4.24*i/22,(.022,-.012,.03,-.02)[i%4]) for i in range(23)]
q.block(0.,0.,.755,4.2,.84,.035,'Tuch weiß')
for (a,e),(b,f) in zip(tuch,tuch[1:]):              # the cloth hangs in folds
    for s in (-1,1):
        w = [(a,s*(.425+e),.42+.03*((round(a*7))%2)),(b,s*(.425+f),.42+.03*((round(b*7))%2)),(b,s*.421,.772),(a,s*.421,.772)]
        q.face(w if s < 0 else w[::-1],'Tuch weiß')
for s in (-1,1):
    w = [(s*2.12,-.42,.44),(s*2.12,.42,.44),(s*2.1,.42,.772),(s*2.1,-.42,.772)]
    q.face(w if s > 0 else w[::-1],'Tuch weiß')
    q.block(0.,s*.78,.43,4.1,.3,.05,'Holz hell')
    for u in (-1.8,1.8):
        q.block(u,s*.78,.2,.08,.26,.41,'Holz')
heben = lambda s: ((-.3,-.3,.8),(.3,-.44,1.42)) if s > 0 else ((-.34,-.42,1.4),(.27,-.34,.8))
for u,m,hut,rock,h in ((-1.62,'3f6a8f',None,None,None),(-.78,'c9503f','Holz hell',None,1),(.12,'f1e6d2',None,'5e7f63',None),(1.04,'e2ad55',None,None,-1),(1.74,'5e7f63','Holz hell',None,None)):
    mensch(Teil(q,u,.8,0.,.04*u),m,hut=hut,rock=rock,sitzt=True,hände=heben(h) if h else ((-.25,-.36,.82),(.25,-.38,.82)))          # they look at us
for u,m,hut,rock,h in ((-1.3,'eff0ea',None,'8d5f86',1),(-.42,'39506a',None,None,None),(.62,'d98a70','Holz hell',None,None),(1.5,'f1e6d2',None,'c9503f',-1)):
    mensch(Teil(q,u,-.8,0.,pi+.06*u),m,hut=hut,rock=rock,sitzt=True,hände=heben(h) if h else ((-.25,-.36,.82),(.25,-.38,.82)))
for u in (-1.75,-1.2,-.72,-.25,.2,.72,1.12,1.68):
    glas(q,u,.2+.05*sin(9*u),.773,1.35)
    glas(q,u+.13,-.22+.05*sin(7*u),.773,1.35)
for u,v,a in ((-1.45,.02,.2),(-.5,-.03,-.3),(.45,.05,.1),(1.35,0.,.4)):
    bocksbeutel(q,u,v,.773,1.55,a)
for u,v,b in ((-.95,.02,.34),(.9,-.02,.36)):        # bread and cheese on boards
    q.block(u,v,.785,b,.26,.024,'Holz')
    lathe(Teil(q,u-.05,v,.797,.4,1.),0.,0.,[(0.,.09),(.05,.1),(.09,.05)],'Brot',7,stretch=.62)
    q.block(u+.1,v+.03,.82,.09,.07,.045,'Tuch gelb')
korb(Teil(q,0.,.02,.772,0.,.8),0.,0.,0.,'Trauben dunkel')
w = Teil(q,2.55,.35,0.,-.95)                        # the winegrower pours, a woman lifts her glass
mensch(w,'eff0ea','2f3a4b',haar='49342a',schürze='Tuch grün',hände=((-.2,-.3,1.18),(.18,-.42,1.3)))
bocksbeutel(w,.18,-.5,1.24,1.5,1.2)
w = Teil(q,-2.62,.5,0.,.9)
mensch(w,'c9503f',rock='39506a',haar='c9a279',hände=((-.26,-.12,.95),(.3,-.34,1.6)))
glas(w,.3,-.36,1.62,1.35)
for s in (-1,1):                                    # a string of lights between two poles
    q.vertical(s*3.05,.95,-.1,2.9,.045,'Holz',.035,n=6)
    for i in range(8):
        a = s*2.4*i
        u,v,w_ = s*3.05+.066*cos(a),.95+.066*sin(a),2.71-.135*i
        q.face([(u-.17,v,w_+.03),(u,v-.08,w_+.135),(u+.15,v,w_-.018),
                (u-.021,v-.06,w_-.123)],'Tuch grün' if i%3 else 'Tuch gelb')
        if i%3==1:
            lathe(q,u,.82,[(w_-.21,.019),(w_-.073,.091),(w_,.06)],'Trauben dunkel',6)
# A third post behind the bench supports the two swags and the wreath.
q.vertical(0.,1.184,-.113,2.85,.052,'Holz',.041,n=6)
q.tube((0.,1.184,2.829),(0.,.933,2.829),.032,'Eisen',n=5)
kette_mitte = Teil(q,0.,.95,2.83)
for j in range(24):
    a,b = j*pi/12,(j+1)*pi/12
    kette_mitte.tube((.334*cos(a),0,.334*sin(a)),(.334*cos(b),0,.334*sin(b)),
                      .068,'Tuch grün' if j%4 else 'Tuch gelb',n=5)
lathe(kette_mitte,0.,-.021,[(-.22,.027),(.04,.134),(.13,.117)],'Trauben dunkel',8)
kette = [(-3.05+6.1*i/18,.95,2.82-.52*(1-(2*((i%9)/9 if i < 18 else 1.)-1)**2 if i%9 else 0.)) for i in range(19)]
for a,b in zip(kette,kette[1:]):
    q.tube(a,b,.011,'Dunkel',n=3)
for i,(u,v,w_) in enumerate(kette[1:-1]):
    lathe(q,u,v,[(w_-.17,.012),(w_-.13,.05),(w_-.08,.058),(w_-.03,.02)],'Laternenglas',6)
for u,v,a,t in ((2.95,-.55,.3,'Trauben hell'),(2.9,-1.1,-.15,'Trauben dunkel'),(-3.1,-.35,.1,'Trauben hell'),(-3.05,-.95,.5,None)):
    kiste(q,u,v,0.,t,a)
korb(q,-2.35,-1.2,0.,'Trauben dunkel',.28)
x, d, z = q.ort(0.,.6,2.3)
licht(x,d,z,85.)
for u in (-2.2,2.2):
    x, d, z = q.ort(u,.6,2.2)
    licht(x,d,z,38.)
p.draw('Winzertafel',0,0,0)

# --- The harvest ------------------------------------------------------------------------------------------------------
group('22  •  Weinlese')


def gasse(x, d):
    """The nearest place between two rows, and the course of the rows down the slope."""
    y, seite = float(hangab(x,d)), 1 if WEG.nah(x,d)[0] > 0. else -1
    lage = next(l for l in LAGEN if l[2] == seite and l[0] <= y < l[1])
    r = float(reihe_in(lage,x,d))
    a, weg = radians(lage[3]), (floor(r)+.5-r)*reihenabstand(lage)
    return x+weg*cos(a), d-weg*sin(a), pi/2-a


def rad(q, u, v, r, b, m='Gummi', felge='Tuch gelb'):
    """A wheel that rolls along u."""
    for i in range(12):
        a, e = tau*i/12, tau*(i+1)/12
        A, B = (r*cos(a),r*sin(a)), (r*cos(e),r*sin(e))
        q.face([(u+A[0],v-b/2,r+A[1]),(u+B[0],v-b/2,r+B[1]),(u+B[0],v+b/2,r+B[1]),(u+A[0],v+b/2,r+A[1])][::-1],m)
    for s in (-1,1):
        for k,c,e in ((1.,m,0.),(.6,felge,.012)):
            f = [(u+k*r*cos(tau*i/12),v+s*(b/2+e),r+k*r*sin(tau*i/12)) for i in range(12)]
            q.face(f if s < 0 else f[::-1],c)


def schlepper(q, lack='Lack blau'):
    """A narrow vineyard tractor that drives along u."""
    for s in (-1,1):
        rad(q,-.72,s*.46,.56,.3)
        rad(q,.98,s*.44,.37,.22)
        rings(q,[[(-1.22,s*.46-.17,z),(-.2,s*.46-.17,z),(-.2,s*.46+.17,z),(-1.22,s*.46+.17,z)] for z in (1.17,1.22)],lack)
        q.block(-.18,s*.46,.98,.05,.34,.42,lack)
    rings(q,[[(.05,-.25,.62),(1.42,-.23,.62),(1.42,.23,.62),(.05,.25,.62)],[(.05,-.25,1.12),(1.42,-.21,1.02),(1.42,.21,1.02),(.05,.25,1.12)],[(.05,-.17,1.2),(1.36,-.15,1.09),(1.36,.15,1.09),(.05,.17,1.2)]],lack)
    q.block(1.44,0.,.82,.04,.36,.3,'Dunkel')
    for s in (-1,1):
        q.tube((1.42,s*.13,.98),(1.475,s*.13,.98),.045,'Laternenglas',n=6)
        for a,b in (((-1.1,1.2),(-1.02,2.02)),((.02,1.12),(-.1,2.02))):
            q.tube((a[0],s*.42,a[1]),(b[0],s*.4,b[1]),.026,'Dunkel',n=4)
    q.block(-.56,0.,2.06,1.24,.98,.07,'Lack weiß')
    q.block(-.5,0.,.72,1.1,.52,.32,'Dunkel')
    q.block(-.62,0.,.98,.42,.44,.12,'Dunkel')
    q.tube((.55,.16,1.1),(.55,.16,1.75),.025,'Eisen',n=5)
    q.tube((-.02,0.,1.16),(-.18,0.,1.42),.015,'Eisen',n=4)
    lathe(Form(q,lambda u,v,w: (-.18+.3*(w-1.42)+u,v,1.42+(w-1.42)-.35*u)),0.,0.,[(1.42,.17),(1.44,.17)],'Dunkel',9)
    mensch(Teil(q,-.6,0.,.56,pi/2),'e2ad55','3b4a5e',hut='Holz hell',sitzt=True,hände=((-.16,-.4,.88),(.16,-.4,.88)))


def anhänger(q, ton='Trauben hell'):
    """A trailer with a tub of grapes behind the tractor."""
    for s in (-1,1):
        rad(q,-2.75,s*.5,.34,.2)
    q.block(-2.7,0.,.6,1.9,.72,.08,'Eisen')
    q.tube((-1.75,0.,.55),(-1.05,0.,.5),.04,'Eisen',n=5)
    rings(q,[rekt(.8,.38,.64,-2.75),rekt(.98,.56,1.22,-2.75),rekt(1.02,.6,1.22,-2.75),rekt(1.02,.6,1.29,-2.75),rekt(.95,.53,1.29,-2.75),rekt(.9,.48,1.1,-2.75)],'Lack grün')
    haufen(Teil(q,-2.75,0.),1.86,1.0,1.2,ton,46,.1,'Trauben dunkel')


p = city_parts()
s = WEG.längs(5.75,-52.2)                           # the tractor waits on the walk where the crates come up the steps
x, d, a = WEG.bei(s)
schlepper(echt(p,x,d,a,1.08))
X, D, A = WEG.bei(s-2.1)
anhänger(Teil(p,x,d,grund(x,d),atan2(d-D,x-X),1.08*person(d)/1.72))
p.draw('Schlepper',0,0,0)
p = city_parts()
q = echt(p,6.95,-49.4,0.,1.05)                      # crates at the head of the steps
for u,v,w,a,t in ((0.,0.,0.,.1,'Trauben hell'),(.72,.05,0.,-.05,'Trauben dunkel'),(.05,.5,0.,.2,'Trauben hell'),(.4,.02,.3,.02,'Trauben hell'),(.8,.55,0.,.3,None)):
    kiste(q,u,v,w,t,a)
mensch(Teil(q,-.75,.1,0.,-1.3),'e2ad55','4f4436',hut='Holz hell',hände=((-.24,-.36,.98),(.24,-.36,.98)),beugt=.12)
kiste(Teil(q,-.75,.1,0.,-1.3),0.,-.46,.82,'Trauben hell')
PFLÜCKER = ((-6.9,-55.2,1,'c9503f',1),(-8.3,-51.6,-1,'f1e6d2',0),(-5.6,-60.6,-1,'3f6a8f',0),(9.7,-55.6,1,'d98a70',1),(11.4,-60.3,-1,'eff0ea',0),(-9.8,-43.4,1,'e2ad55',1),(-6.6,-38.6,-1,'c9503f',0),(-3.9,-36.2,1,'eff0ea',2),
            (4.8,-37.6,-1,'c9503f',1),(8.2,-33.4,1,'f1e6d2',0),(6.1,-29.2,-1,'3f6a8f',2),(3.1,-24.,1,'e2ad55',0),(9.9,-24.6,-1,'c9503f',1),(14.4,-37.,1,'5e7f63',0),(-13.9,-49.,1,'eff0ea',0),(16.4,-46.6,-1,'f1e6d2',2),(-12.2,-60.,1,'5e7f63',2))
for i,(x,d,seite,hemd,was) in enumerate(PFLÜCKER):
    x, d, a = gasse(x,d)
    u = seite*.42*person(d)/1.72
    q = echt(p,x+u*sin(a),d-u*cos(a),a+(pi if seite > 0 else 0.)*1.,1.06)                 # towards one of the two rows
    frau, ton = i%2 == 0, 'Trauben dunkel' if i in (5,6,7) else 'Trauben hell'
    if was == 2:                                    # on the way with a full hod
        q = echt(p,x,d,a+pi/2+pi*(i%3 == 0),1.06)
        mensch(q,hemd,hut='Holz hell',hände=((-.2,-.16,1.38),(.2,-.16,1.38)),schritt=.16)
        butte(q,ton)
        continue
    mensch(q,hemd,rock=('8d5f86','39506a','5e7f63')[i%3] if frau and was else None,hut='Holz hell' if i%3 else 'Tuch rot',hände=((-.16,-.48,1.05),(.18,-.46,1.2)),beugt=.16)
    if was:
        kiste(q,.55,.16,0.,ton,.2)
    else:
        korb(q,-.48,-.05,0.,ton)
for x,d,t in ((-6.1,-46.7,'Trauben hell'),(-10.2,-53.6,'Trauben hell'),(8.3,-58.8,'Trauben hell'),(12.7,-52.6,'Trauben hell'),(-2.4,-40.4,'Trauben dunkel'),(4.4,-33.4,'Trauben hell'),(8.4,-28.4,'Trauben hell')):
    x, d, a = gasse(x,d)
    q = echt(p,x,d,a,1.05)
    kiste(q,0.,0.,0.,t,.1)
    kiste(q,.72,.03,0.,t if x > 0. else None,-.08)
for i,(x,d) in enumerate(((-12.4,-6.9),(-15.1,-7.4),(-10.6,-8.6),(-13.3,-11.4),(-17.4,-12.6),(-9.2,-12.6),(-20.2,-9.2))):      # on the terraces of the spur
    q = echt(p,x,d,.4*(-1)**i,1.1)
    mensch(q,KLEIDER[(3*i)%10],hut='Holz hell' if i%2 else None,hände=((-.2,-.4,1.1),(.2,-.36,1.)),beugt=.2)
    if i%2:
        butte(q)
    else:
        kiste(q,.5,.1,0.,'Trauben hell')
p.draw('Weinlese',0,0,0)

# --- Walkers and the shrine at the crossing ---------------------------------------------------------------------------
p = city_parts()
for x,d,k,paare in ((2.7,-40.,1,(('3f6a8f',None),('f1e6d2','c9503f'))),(-2.9,-27.6,-1,(('e2ad55',None),('8d5f86','39506a'),('c9503f',None))),(-3.5,-15.4,1,(('eff0ea',None),('5e7f63',None))),(8.3,-67.6,1,(('d98a70','39506a'),('39506a',None))),(-1.9,-9.8,-1,(('c9503f',None),('eff0ea','8d5f86')))):
    x, d, a = WEG.bei(WEG.längs(x,d))
    for i,(m,rock) in enumerate(paare):
        o = (i-(len(paare)-1)/2)*.62*person(d)/1.72
        klein = .62 if i == 2 else 1.
        mensch(echt(p,x-o*sin(a),d+o*cos(a),a+(pi/2 if k > 0 else -pi/2),1.05*klein),m,rock=rock,schritt=.17*(1 if i%2 else -1),hut='Holz hell' if i == 1 else None)
x, d = -4.9,-21.9                                   # a wayside shrine of red sandstone, as they stand all over Franconia
q = echt(p,x,d,.5,1.2)
rings(q,[rekt(.42,.34,-.1),rekt(.42,.34,.22),rekt(.3,.24,.26),rekt(.3,.24,.52)],'Rotsandstein')
rings(q,[rekt(.13,.11,.5),rekt(.11,.095,1.75)],'Rotsandstein')
rings(q,[rekt(.16,.13,1.72),rekt(.27,.17,1.86),rekt(.27,.17,2.5),rekt(.33,.21,2.54),rekt(.33,.21,2.6),rekt(.2,.13,2.8),rekt(.03,.03,2.92)],'Rotsandstein')
arch(q,0.,-.176,1.93,.36,.5,.18,'Werkstein',8)
lathe(q,0.,-.17,[(1.96,.09),(2.1,.075),(2.24,.085),(2.3,.04),(2.32,.055),(2.4,.03)],'Rotsandstein',7,stretch=.5)
q.block(0.,0.,3.05,.035,.03,.26,'Gold')
q.block(0.,.002,3.08,.16,.026,.035,'Gold')
for x,d,k in ((7.4,-62.4,-1),(4.7,-45.2,-1),(.9,-36.6,1),(-2.8,-27.,-1),(-3.6,-17.6,1)):      # lanterns on oak posts along the walk
    x, d, a = WEG.bei(WEG.längs(x,d),k*(float(halb(d))+.05))
    q = echt(p,x,d,a)
    q.vertical(0.,0.,-.1,1.5,.05,'Holz',.042,n=5)
    lathe(q,0.,0.,[(1.5,.07),(1.52,.09),(1.55,.09)],'Eisen',6)
    lathe(q,0.,0.,[(1.55,.06),(1.6,.085),(1.74,.075)],'Laternenglas',6)
    lathe(q,0.,0.,[(1.74,.11),(1.82,.05),(1.86,.012)],'Eisen',6)
    licht(*q.ort(0.,0.,2.),38.)
p.draw('Spaziergänger im Weinberg',0,0,0)

# Thirteen open book spines at a bend of the trail. A small variation on
# the Literaturbalkon, set lower on the vineyard to keep the view open.
surface('Kupfer am Pfad','ac5428',.43,.39)
p = city_parts()
for i in range(13):
    x = 1.14+i*.215
    d = -3.58-.446*(x-1.14)-.22*sin(pi*i/12.)
    z = grund(x,d)
    q = Teil(p,x,d,z,-.33+.047*(i-6))
    h = .76+.086*cos(i*1.03)
    q.block(0.,0.,.036,.224,.235,.179,'Werkstein')
    q.block(0.,0.,h/2,.147,.066,h,'Kupfer am Pfad')
    q.block(-.056,-.039,h*.52,.017,.027,h*.914,'Gold')
    for j in range(4):
        q.block(.013,-.036,h-.14-.037*j,.062+.027*sin(i+2*j),.024,.013,'Tuch weiß')
    if i%4==0:
        q.block(.0,-.071,.144,.111,.045,.039,'Laternenglas')
        licht(*q.ort(.01,-.248,.239),4.7)
p.draw('Stein • Literaturweg',0,0,0)


def blütenkopf(x, d, z, m, k):
    """A rose: three tilted petals over a calyx."""
    a = grün.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z)
    for i,(g,h) in enumerate(((1.1,0.),(.8,.05),(.5,.09))):
        blüte.face([q-s*g-auf*.02+auf*h,q-t*g+auf*h,q+s*g+auf*(h+.015),q+t*g+auf*(h+.01)],m)


def rosenstock(x, d, z, h, m, blüten=9, blätter_=20):
    """A rose bush at the head of a row."""
    span = TreeSpan(x,d,z,laub,blüte,holz)
    holz.tube((x,d,z-.05),(x,d,z+.5*h),.02*h,'Bark',.012*h,4)
    n = blätter_
    a, w = saat.uniform(0.,tau,n), saat.uniform(.15,1.,n)
    q = np.stack((x+.36*h*w*np.cos(a),d+.36*h*w*np.sin(a),z+h*(.28+.62*saat.random(n)*(1.1-.4*w))),1)
    e = einheit(np.stack((np.cos(a),np.sin(a),saat.uniform(-.2,.9,n)),1))
    f = einheit(np.cross(e,HOCH+saat.uniform(-.4,.4,(n,3))))
    k = saat.uniform(.1,.16,n)[:,None]*h
    blätter(np.stack((q-e*k,q-f*k*.8,q+e*k,q+f*k*.8),1),saat.choice(HECKE,n))
    for i in range(blüten):
        b, r = 2.4*i, .4*h*sqrt((i+.5)/blüten)
        blütenkopf(x+r*cos(b),d+r*sin(b),z+h*(1.02-.42*(r/(.4*h))**2)*grün.uniform(.92,1.06),m,.082*h)
    span.finish()


gesetzt = []
for i,(x,d,a,s) in enumerate(ZEILENENDE):           # roses at the ends of the rows
    X, D = x+.42*s*cos(a), d+.42*s*sin(a)
    if d > -27. or hypot(X-TISCH[0],(D-TISCH[1])*1.4) < 3.4 or wegnah(X,D) < .1 or any(hypot(X-u,D-v) < .75 for u,v in gesetzt):
        continue
    gesetzt.append((X,D))
    rosenstock(X,D,grund(X,D),1.08*s,(ROT,ROSA,ROT,LACHS,ROT,GELB,WEISS)[i%7],9 if d < -44. else 6,20 if d < -44. else 12)
gepflanzt('Rosen',.2)
print('ROSEN',len(gesetzt),flush=True)

# --- The winegrower's hut ---------------------------------------------------------------------------------------------
def arkade(q, u0, u1, y, dick, unten, oben, bögen, m, leibung=None, n=8, rück=True, flach=1.):
    """A wall with arches from u0 to u1, its front at v = y. bögen are (middle, half width, springing), oben a height or a function of u."""
    hoch = oben if callable(oben) else lambda u: oben
    grenzen = [u0]+[(a[0]+a[1]+b[0]-b[1])/2 for a,b in zip(bögen,bögen[1:])]+[u1]
    for (u,r,z),a,b in zip(bögen,grenzen,grenzen[1:]):
        bogen = [(u+r*cos(pi-pi*i/n),z+flach*r*sin(pi*i/n)) for i in range(n+1)]
        h = n//2
        for form in ([(a,unten),(u-r,unten),*bogen[:h+1],(u,hoch(u)),(a,hoch(a))], [(u+r,unten),(b,unten),(b,hoch(b)),(u,hoch(u)),*bogen[h:]]):
            q.face([(e,y,w) for e,w in form],m)
            if rück:
                q.face([(e,y+dick,w) for e,w in form][::-1],m)
        rand = [(u-r,unten),*bogen,(u+r,unten)]
        for (a_,w),(b_,x) in zip(rand,rand[1:]):
            q.face([(a_,y,w),(a_,y+dick,w),(b_,y+dick,x),(b_,y,x)],leibung or m)
        q.face([(a,y,hoch(a)),(u,y,hoch(u)),(u,y+dick,hoch(u)),(a,y+dick,hoch(a))],m)
        q.face([(u,y,hoch(u)),(b,y,hoch(b)),(b,y+dick,hoch(b)),(u,y+dick,hoch(u))],m)
    for u,k in ((u0,1),(u1,-1)):
        q.face([(u,y+dick,unten),(u,y,unten),(u,y,hoch(u)),(u,y+dick,hoch(u))][::k],m)


def tafel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


group('23  •  Weinbergshaus')
p = city_parts()
q = Teil(p,HÜTTE[0],HÜTTE[1],4.95,HÜTTE[2])
B, L, H1, H = 1.16, .92, .78, 1.72                 # half width and half depth, level of the loggia, eaves
rings(q,[rekt(B+.03,L+.03,-.5),rekt(B,L,H1)],'Trockenmauer')
rings(q,[rekt(B,.44,H1,0.,.48),rekt(B,.44,H,0.,.48)],'Trockenmauer')
rings(q,[rekt(B+.05,L+.05,H1-.05),rekt(B+.05,L+.05,H1+.004)],'Deckstein')
arkade(q,-B,B,-L,.13,H1+.004,H-.06,((-.74,.27,H1+.52),(0.,.27,H1+.52),(.74,.27,H1+.52)),'Kalkstein')
for s in (-1,1):                                    # its short sides with one arch each
    f = Teil(q,s*B,-.44,0.,s*pi/2)
    arkade(f,-.35 if s > 0 else -.35,.35 if s > 0 else .35,0.,.12,H1+.004,H-.06,((0.,.22,H1+.52),),'Kalkstein')
for u in (-.74,0.,.74):                             # the parapet between the pillars
    q.block(u,-L+.07,H1+.12,.56,.07,.24,'Deckstein')
q.block(0.,-L+.06,H-.03,2*B+.04,.17,.055,'Deckstein')
tafel(q,-.9,.9,H1+.06,H-.1,.034,'Schaufenster')     # the lit back wall
for u in (-.45,.45):
    tafel(q,u-.02,u+.02,H1+.06,H-.1,.026,'Holz')
arch(q,-.55,-L-.045,-.12,.44,.76,.22,'Deckstein',8)
arch(q,-.55,-L-.055,-.12,.34,.68,.17,'Holz',8)
tafel(q,.42,.74,.22,.52,-L-.028,'Deckstein')
tafel(q,.46,.7,.26,.48,-L-.036,'Fensterlicht')
rings(q,[rekt(B+.2,L+.2,H-.02),rekt(B+.2,L+.2,H+.03),rekt(max(.03,B-.55*L),.03,H+.98)],'Ziegel rot')
q.vertical(0.,0.,H+.96,H+1.22,.016,'Eisen',n=4)
q.face([(0.,0.,H+1.12),(.2,0.,H+1.08),(.2,0.,H+1.2),(0.,0.,H+1.2)],'Gold')
q.face([(0.,0.,H+1.2),(.2,0.,H+1.2),(.2,0.,H+1.08),(0.,0.,H+1.12)],'Gold')
q.block(.72,.4,H+.62,.2,.18,.6,'Kalkstein')
s = person(HÜTTE[1])/1.72
for u,m,a in ((-.36,'c9503f',.4),(.42,'f1e6d2',-.5)):
    mensch(Teil(q,u,-.42,H1+.01,a,s),m,sitzt=True)
mensch(Teil(q,1.55,-.95,-.02,.5,s),'39506a',hut='Holz hell')
mensch(Teil(q,1.85,-.8,-.02,-.3,s),'e2ad55',rock='8d5f86')
x, d, z = q.ort(0.,-.35,H-.12)
licht(x,d,z,12.)
x, d, z = q.ort(.2,-1.5,1.)
licht(x,d,z,9.)
p.draw('Weinbergshaus',0,0,0)
for u,v,m in ((-1.35,-.75,ROT),(-1.4,-.2,ROSA),(1.38,-.3,ROT),(-.05,-1.12,ROT),(.95,-1.12,ROSA)):
    x, d, z = q.ort(u,v,-.03)
    rosenstock(x,d,z,.42,m,9,18)
gepflanzt('Hausrosen',.2)

# --- The railway ------------------------------------------------------------------------------------------------------
def band(name, linie, s0, s1, profil, stoffe, schritt=.5, welle=0., glatt=True, tiefe=tal):
    """A sheet with a cross-section of (offset, height, number of its material) swept along a line. A height can be a function of (x, d)."""
    n, ss, vs = len(profil), np.linspace(s0,s1,max(2,round((s1-s0)/schritt))), []
    for s in ss:
        for j,(o,z,_) in enumerate(profil):
            x, d, _ = linie.bei(float(s),o+(welle*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z(x,d) if callable(z) else z+float(tiefe(d))))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(name,vs,fs,stoffe,glatt,[profil[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


def balken(p, punkte, b, h, m, enden=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, reihe = len(punkte), []
    for i,(x,d,z) in enumerate(punkte):
        (a,c,_), (e,f,_) = punkte[max(0,i-1)], punkte[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        reihe.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(reihe,reihe[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if enden:
        p.face([reihe[0][j] for j in (0,3,2,1)],m)
        p.face(reihe[-1],m)


group('12  •  Mainbahn')
GL0, GL1 = GLEIS.längs(40.,-12.), GLEIS.längs(-9.,6.1)
eben = lambda d: 0.
band('Gravel',GLEIS,GL0,GL1,[(-.74,.02,0),(-.5,.2,0),(.5,.2,0),(.74,.02,0)][::-1],['Schotter'],.6,0.,False,eben)
p = city_parts()
for s in np.arange(GLEIS.längs(26.,-7.),GL1,.32):
    x, d, a = GLEIS.bei(float(s))
    Teil(p,x,d,.2,a).block(0.,0.,.012,.1,.72,.05,'Holz grau')
for o in (-.2,.2):
    balken(p,[(*GLEIS.bei(float(s),o)[:2],.232) for s in np.arange(GL0,GL1,.7)],.035,.045,'Stahl')
masten = [float(s) for s in np.arange(GLEIS.längs(27.,-7.4),GL1,4.6)]
for s in masten:                                    # the masts of the contact line, on the side of the vineyard
    x, d, a = GLEIS.bei(s,.62)
    q = Teil(p,x,d,.05,a)
    q.vertical(0.,0.,0.,2.,.035,'Stahl',.024,n=5)
    q.tube((0.,0.,1.72),(0.,-.74,1.78),.013,'Stahl',n=4)
    q.tube((0.,0.,1.92),(0.,-.6,1.76),.01,'Stahl',n=4)
    q.vertical(0.,-.62,1.5,1.77,.01,'Stahl',n=4)
draht = [(*GLEIS.bei(float(s))[:2],1.55) for s in np.linspace(masten[0],masten[-1],22)]
for a,b in zip(draht,draht[1:]):
    p.tube(a,b,.008,'Eisen',n=3)


def wagen(q, L=3.1, kopf=0):
    """A coach of a red local train along u. kopf is the end with a driver's cab, -1 or 1."""
    B, U, H = .3, .2, .98
    u0, u1 = -L/2+(.16 if kopf < 0 else 0.), L/2-(.16 if kopf > 0 else 0.)
    ringe = []
    for v,w,k in ((-B,U,1.),(-B,.72,1.),(-.27,.88,.9),(-.17,H,.8),(.17,H,.8),(.27,.88,.9),(B,.72,1.),(B,U,1.)):
        e = (1.-k)*.5
        ringe.append(((u0-(.16*(.72-w)/.5 if kopf < 0 and w < .72 else 0.)+e*(kopf < 0),v,w),(u1+(.16*(.72-w)/.5 if kopf > 0 and w < .72 else 0.)-e*(kopf > 0),v,w)))
    for i,(a,b) in enumerate(zip(ringe,ringe[1:])):
        q.face([a[0],a[1],b[1],b[0]],('Lack rot','Lack rot','Stahl','Stahl','Stahl','Lack rot','Lack rot')[i])
    q.face([a[0] for a in ringe],'Lack rot')
    q.face([a[1] for a in ringe][::-1],'Lack rot')
    q.block(0.,0.,.19,L-.5,.46,.16,'Dunkel')
    for u in (-.33*L,.33*L):
        for v in (-.24,.24):
            for e in (-.13,.13):
                q.tube((u+e,v-.02,.13),(u+e,v+.02,.13),.085,'Eisen',n=8)
    for s in (-1,1):                                # windows and doors on both sides
        f = Teil(q,0.,0.,0.,0. if s < 0 else pi)
        a, b = (u0+.1,u1-.1) if s < 0 else (-u1+.1,-u0-.1)
        f.face([(a,-B-.008,.47),(b,-B-.008,.47),(b,-B-.008,.7),(a,-B-.008,.7)],'Zugfenster')
        f.face([(a,-B-.006,.24),(b,-B-.006,.24),(b,-B-.006,.29),(a,-B-.006,.29)],'Lack weiß')
        for i in range(9):
            u = a+(b-a)*i/8
            f.face([(u-.018,-B-.014,.47),(u+.018,-B-.014,.47),(u+.018,-B-.014,.7),(u-.018,-B-.014,.7)],'Lack rot')
            if i in (0,3,4,7):
                for j in range(1+(i==3)):
                    x = u+.086+.12*j
                    f.block(x,-B-.017,.505,.082,.014,.065,'Schatten')
                    f.vertical(x-.01,-B-.017,.537,.602,.029,'Dunkel',n=6)
        for u in (-.24*L,.24*L):
            f.face([(u-.16,-B-.018,.24),(u+.16,-B-.018,.24),(u+.16,-B-.018,.74),(u-.16,-B-.018,.74)],'Lack weiß')
            for e in (-.075,.075):
                f.face([(u+e-.055,-B-.024,.44),(u+e+.055,-B-.024,.44),(u+e+.055,-B-.024,.7),(u+e-.055,-B-.024,.7)],'Zugfenster')
    if kopf:
        e = L/2-.155
        f = Teil(q,0.,0.,0.,kopf*pi/2)
        f.face([(-.249,-e-.093,.474),(.249,-e-.093,.474),(.21,-e+.013,.8),(-.21,-e+.013,.8)],'Schiefer')
        f.block(0.,-e-.021,.732,.269,.029,.047,'Richtung')
        for v in (-.2,.2):
            f.block(v,-e-.137,.362,.102,.047,.073,'Laternenglas' if kopf>0 else 'Schlusslicht')
        if kopf>0:
            f.block(0.,-e+.043,.854,.073,.061,.054,'Laternenglas')
            licht(*f.ort(0.,-e-.281,.396),3.7,'ffe9b6')
    else:
        # A sprung pantograph meeting the contact wire above the middle car.
        for v in (-.11,.11):
            q.tube((.27,v,H),(-.06,v,1.164),.019,'Eisen',n=5)
            q.tube((-.06,v,1.164),(.193,v,1.278),.015,'Eisen',n=5)
        q.block(.193,0.,1.293,.067,.412,.022,'Dunkel')
    q.block(-.2*L,0.,H+.02,.7,.3,.06,'Stahl')


ZUG = GLEIS.längs(5.9,.1)
for i in range(3):
    x, d, a = GLEIS.bei(ZUG+3.2*(i-1))
    wagen(Teil(p,x,d,.245,a),3.1,(-1,0,1)[i])
p.draw('Zug',0,0,0)

# --- Banks and quays --------------------------------------------------------------------------------------------------
def mauerwerk(name, ton, tief, hell, dunkel, b=.36, h=.15, fuge='a3957c', stärke=.55):
    """Ashlar in courses with narrow joints."""
    g = bd._Graph(surface(name,ton,.88,texture=(tief,(1.7,1.9,2.4),.012)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ort = g.node('CombineXYZ',g.math('ADD',q[0],g.math('MULTIPLY',q[1],.85)),q[2]).outputs[0]
    stein_ = g.node('TexBrick',ort,color(hell),color(dunkel),color(fuge),1.,.012,.35,-.05,b,h,squash=.8,squash_frequency=2)
    g.set(g.bs.inputs['Base Color'],g.blend(stärke,g.bs.inputs['Base Color'].links[0].from_socket,stein_.outputs[0],'MULTIPLY'))
    beule = g.node('Bump')
    beule.invert = True
    beule.inputs['Distance'].default_value, beule.inputs['Strength'].default_value = .012,.4
    g.nt.links.new(stein_.outputs[1],beule.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,beule.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


mauerwerk('Quaderstein','d3c5a8','ad9b7a','fff8ea','cdbd9c')
mauerwerk('Brückenstein','dccfb3','b5a380','fff8ea','d2c2a2',.3,.12)
mauerwerk('Basteistein','e3d3af','bba57c','fff8e8','d6c49e',.42,.17)
anstrahlen('Brückenstein',-1.2,1.6,.95)

group('13  •  Ufer')
FREI = WEST.längs(26.4,8.4)                         # here, outside the frame, the quay of the Mainviertel ends
steigt = lambda x, d, z: -.1+(z+.1)*float(weich((OST.nah(x,d)[1]-KAI-.35)/.8))         # the grass comes up from under the paving
band('Bank',OST,KAI+.15,OST.lang-.5,[(-3.6,-.1,1),(-1.75,-.1,1),(-1.4,lambda x,d: steigt(x,d,float(stein(x,d))+.008),1),(-1.1,lambda x,d: steigt(x,d,.07),1),(-.75,-.2,1),(-.45,-.58,0),(-.1,-.98,0),(.5,-1.5,0),(1.6,-2.1,0)],['Uferstein','Wiese'],.5,.05,True,eben)
band('Road bed',OST,KAI-1.6,KAI+.58,[(-4.4,-.006,0),(-.1,-.006,0)],['Pflaster'],.3,0.,False)
band('Bank',WEST,FREI-.3,WEST.lang-.5,[(-1.6,-2.1,0),(-.6,-1.5,0),(-.1,-1.,0),(.25,-.62,0),(.6,-.24,1),(1.,.03,1),(1.5,.05,1),(2.,-.06,1)],['Uferstein','Wiese'],.5,.05)


def kaimauer(p, linie, s0, s1, k, tief=-1.6):
    """A quay wall with its coping. The water lies on the side k of the line, 1 for its left."""
    weg = linie.weg(s0,s1,.6)
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        U, V = [[(q-sin(b)*k*o,e+cos(b)*k*o,z+float(tal(e))) for o,z in ((.12,tief),(0.,-.07),(.06,-.07),(.06,.045),(-.24,.045),(-.24,-.12))] for q,e,b in ((x,d,a),(X,D,A))]
        for j in range(5):
            p.face([V[j],U[j],U[j+1],V[j+1]][::k],'Quaderstein' if j == 0 else 'Werkstein')


p = city_parts()
kaimauer(p,OST,OST.längs(-7.,60.),KAI+.6,1)
q = Teil(p,*OST.bei(KAI+.6)[:2],0.,OST.bei(KAI+.6)[2])
q.face([(0.,-1.05,-1.6),(0.,.12,-1.6),(0.,0.,-.07),(0.,-1.05,-.07)],'Quaderstein')
q.block(-.1,-.5,-.012,.3,1.12,.12,'Werkstein')
kaimauer(p,WEST,WEST.längs(-1.2,60.),FREI,-1)
q = Teil(p,*WEST.bei(FREI)[:2],0.,WEST.bei(FREI)[2]) # the head of the wall
q.face([(0.,-.12,-1.6),(0.,.24,-1.6),(0.,.24,.045),(0.,-.06,.045)],'Quaderstein')
LÄNDE = WEST.längs(9.,15.9)                         # a landing stage with stairs below the wall
x, d, a = WEST.bei(LÄNDE)
q = Teil(p,x,d,0.,a)
rings(q,[rekt(1.9,.34,-1.7,0.,-.44),rekt(1.9,.34,-.68,0.,-.44)],'Quaderstein')
for i in range(6):
    q.block(1.45-.17*i,-.2,-.68+(i+1)*.057,.17,.3,(i+1)*.114,'Werkstein')
p.draw('Kaimauern',0,0,0)

# --- The Old Main Bridge ----------------------------------------------------------------------------------------------
group('11  •  Alte Mainbrücke')
surface('Heiligenstein','e9dcc0',.85,texture=('b9a888',(5.,5.,5.),.02))
BRÜCKE, LANG, BREIT, BÖGEN = (-.5,28.), 7.5, .56, 6
bahn = lambda u: .66+.32*max(0.,1.-(2*u/LANG)**2)    # the camber of the roadway


def heiliger(q, u, v, w, k, art):
    """A baroque saint of stone on a pedestal, in a wide cloak, with a mitre, a crown or a halo."""
    s = Teil(q,u,v,w,0.,k)
    rings(s,[rekt(a,a,z) for a,z in ((.13,0.),(.13,.05),(.1,.08),(.1,.26),(.13,.29),(.13,.33))],'Werkstein')
    f = Form(s,lambda a,b,c: (a+.05*sin(3.4*(c-.33))*(1 if art%2 else -1),b,c))
    lathe(f,0.,0.,[(.33,.105),(.42,.115),(.62,.085),(.8,.1),(.9,.075),(.93,.035)],'Heiligenstein',8,art*.4,stretch=.8)
    lathe(f,0.,0.,[(.92,.03),(.96,.05),(1.03,.048),(1.07,.02)],'Heiligenstein',7)
    if art%3 == 0:
        lathe(f,0.,0.,[(1.03,.05),(1.1,.055),(1.2,.008)],'Heiligenstein',4,.8)
    elif art%3 == 1:
        lathe(f,0.,.03,[(1.0,.085),(1.012,.085)],'Gold',9)
    e = 1 if art%2 else -1
    for a,b in (((e*.09,0.,.84),(e*.2,-.06,.78)),((e*.2,-.06,.78),(e*.23,-.09,.95)),((-e*.09,0.,.84),(-e*.13,-.09,.7))):
        f.tube(a,b,.032,'Heiligenstein',n=5)
    if art%4 in (0,1):                              # a crozier or a sword
        f.tube((e*.235,-.09,.34),(e*.235,-.09,1.18),.012,'Gold' if art%4 else 'Heiligenstein',n=4)


p = city_parts()
q = Teil(p,*BRÜCKE,0.,0.)
feld_, bögen = LANG/BÖGEN, []
for i in range(BÖGEN):
    u = (i+.5-BÖGEN/2)*feld_
    bögen.append((u,.48,bahn(u)-.18-.48))
arkade(q,-LANG/2-.5,LANG/2+.5,-BREIT,2*BREIT,-1.6,lambda u: bahn(u)-.05,bögen,'Brückenstein','Brückenstein',12)
for y,k in ((-BREIT,1),(BREIT,-1)):                 # rings of voussoirs
    f = Teil(q,0.,0.,0.,0. if k > 0 else pi)
    for u,r,z in bögen:
        archivolt(f,k*u,-BREIT-.014,z,r,r,.07,.02,'Werkstein',12)
us = np.linspace(-LANG/2-.5,LANG/2+.5,34)
for a,b in zip(us,us[1:]):
    q.face([(a,-BREIT,bahn(a)),(b,-BREIT,bahn(b)),(b,BREIT,bahn(b)),(a,BREIT,bahn(a))],'Pflaster')
for i in range(1,BÖGEN):                            # the pointed piers grow up into bays for the saints
    u = (i-BÖGEN/2)*feld_
    for s in (-1,1):
        spitze = [(u-.23,s*(BREIT-.02)),(u-.23,s*(BREIT+.05)),(u,s*(BREIT+.42)),(u+.23,s*(BREIT+.05)),(u+.23,s*(BREIT-.02))][::-s]
        größer = lambda k,z: [(u+(a-u)*k,s*BREIT+(b-s*BREIT)*k,z) for a,b in spitze]
        rings(q,[größer(1.12,-1.6),größer(1.12,-.62),größer(1.,-.54),größer(1.,bahn(u)-.07)],'Brückenstein',caps=False)
        rings(q,[größer(1.08,bahn(u)-.07),größer(1.08,bahn(u)-.004)],'Werkstein')
        rings(q,[größer(1.,bahn(u)-.01),größer(1.,bahn(u)+.2)],'Brückenstein')
        rings(q,[größer(1.1,bahn(u)+.2),größer(1.1,bahn(u)+.245)],'Werkstein')
        heiliger(q,u,s*(BREIT+.09),bahn(u)+.24,.86,3*i+s+4)
for s in (-1,1):                                    # the parapet between the bays
    for i in range(BÖGEN+1):
        a, b = max(-LANG/2-.5,(i-BÖGEN/2)*feld_+.24), min(LANG/2+.5,(i+1-BÖGEN/2)*feld_-.24)
        if i == 0:
            a, b = -LANG/2-.5, (1-BÖGEN/2)*feld_-.24
        elif i == BÖGEN:
            continue
        elif i == BÖGEN-1:
            b = LANG/2+.5
        n = 4
        punkte = [(a+(b-a)*j/n,s*(BREIT-.04)) for j in range(n+1)]
        balken(q,[(e,f,bahn(e)-.02) for e,f in punkte],.09,.215,'Brückenstein')
        balken(q,[(e,f,bahn(e)+.194) for e,f in punkte],.13,.04,'Werkstein')
    for i in (0,2,3,5):                             # lanterns
        u = (i+.5-BÖGEN/2)*feld_
        q.vertical(u,s*(BREIT-.04),bahn(u)+.23,bahn(u)+.86,.014,'Eisen',n=5)
        lathe(q,u,s*(BREIT-.04),[(bahn(u)+.86,.035),(bahn(u)+.98,.062)],'Laternenglas',6)
        lathe(q,u,s*(BREIT-.04),[(bahn(u)+.98,.078),(bahn(u)+1.05,.01)],'Eisen',6)
        if s < 0 and i in (0,3) or s > 0 and i in (2,5):
            x, d, z = q.ort(u,s*(BREIT-.04),bahn(u)+.8)
            licht(x,d,z,24.)
for k,l in ((-1,2.9),(1,2.6)):                      # the ramps down into both parts of the town
    us = np.linspace(0.,l,7)
    ende = bahn(LANG/2+.5)
    fahr = lambda u: ende+(.02-ende)*float(weich(u/l))
    for a,b in zip(us,us[1:]):
        A, B = k*(LANG/2+.5+a-.03*(a == 0.)), k*(LANG/2+.5+b)
        w = [(A,-BREIT,fahr(a)),(B,-BREIT,fahr(b)),(B,BREIT,fahr(b)),(A,BREIT,fahr(a))]
        q.face(w if k > 0 else w[::-1],'Pflaster')
        for s in (-1,1):
            for o,r in ((.01,1),(-.09,-1)):
                y = s*(BREIT+o)
                w = [(A,y,-.3),(B,y,-.3),(B,y,fahr(b)+.2),(A,y,fahr(a)+.2)]
                q.face(w[::-s*r*k],'Brückenstein')
    for s in (-1,1):
        balken(q,[(k*(LANG/2+.5+float(a)),s*(BREIT-.04),fahr(float(a))+.197) for a in us],.14,.04,'Werkstein')
p.draw('Alte Mainbrücke',0,0,0)
for i,u in enumerate(np.arange(-5.6,6.,.42)):       # it is full of people
    u += wurf.uniform(-.12,.12)
    if abs(u) < LANG/2+.45:
        leute.append((BRÜCKE[0]+u,BRÜCKE[1]+wurf.uniform(-.36,.36),bahn(u),wurf.choice((1,2,2,3))))
FLUT = 'ffd9a0'
for i in range(4):                                  # floodlights at the piers
    x, d, z = q.ort((i-1.5)*2.1,-2.2,-.5)
    licht(x,d,z,20.,FLUT)

# --- The fortress -----------------------------------------------------------------------------------------------------
group('10  •  Festung Marienberg')
for name,unten,oben,kraft in (('Burgputz',2.4,8.6,1.15), ('Burgweiß',3.,10.,1.15), ('Basteistein',1.6,5.6,.95)):
    anstrahlen(name,unten,oben,kraft)


def seiten(q, w, l, u=0., v=0.):
    """The four walls of a body of w x l: a frame for each, its length and its distance from the middle."""
    for k in range(4):
        yield Teil(q,u,v,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2


def zugewandt(q, grenze=.08):
    """True if the front of these axes, their -v, looks towards the viewer."""
    return cos(q.dreh) > grenze


def fenster(f, u, y, z, w, h, rahmen='Rotsandstein', fein=1, glas=None):
    """A window in the wall v = y. fein = 2 adds a sill and sash bars."""
    e = min(.03,.2*w)
    tafel(f,u-w/2-e,u+w/2+e,z-e,z+h+e,y-.012,rahmen)
    tafel(f,u-w/2,u+w/2,z,z+h,y-.021,glas or wurf.choice(SCHEIBEN))
    if fein > 1:
        f.block(u,y-.03,z-.042,w+.1,.05,.026,rahmen)
        tafel(f,u+.03*w-.01,u+.03*w+.01,z,z+h,y-.029,'Lack weiß')
        tafel(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.018,y-.028,'Lack weiß')


def walm(q, w, l, h, hoch, dach, über=.08, u=0., v=0., steil=1.):
    """A hipped roof over a body of w x l. steil below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-steil*b),.03) if w > l else (.03,max(.03,b-steil*a))
    rings(q,[rekt(a+über,b+über,h-.05,u,v),rekt(a+über,b+über,h,u,v),rekt(e,f,h+hoch,u,v)],dach)


def sattel(q, w, l, h, hoch, dach, giebel=None, über=.07, dreh=0., u=0., v=0., ort='Werkstein'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Teil(q,u,v,h,dreh)
    a, b, k = w/2, l/2, 2*hoch/w
    for t in (-1,1):
        r.face([(t*(a+über),-t*(b+über),-k*über),(t*(a+über),t*(b+über),-k*über),(0,t*(b+über),hoch),(0,-t*(b+über),hoch)],dach)
        r.face([(t*(a+über),-t*(b+über),-k*über-.05),(0,-t*(b+über),hoch-.05),(0,t*(b+über),hoch-.05),(t*(a+über),t*(b+über),-k*über-.05)],ort)
        if giebel:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,hoch)],giebel)
        for e in (-1,1):
            y = e*(b+über)
            f = [(t*(a+über),y,-k*über-.07),(0,y,hoch-.07),(0,y,hoch+.012),(t*(a+über),y,-k*über+.012)]
            r.face(f[::-1] if t*e < 0 else f,ort)


def gaube(q, u, v, z, m, dach, dreh=0., b=.24):
    """A dormer whose front stands at v and looks towards -v of its own axes."""
    f = Teil(q,u,v,z,dreh)
    f.face([(-b/2,0,0),(b/2,0,0),(b/2,0,b),(0,0,1.5*b),(-b/2,0,b)],m)
    tafel(f,-.29*b,.29*b,.2*b,.92*b,-.012,'Fensterlicht' if wurf.random() < .3 else 'smoke')
    for s in (-1,1):
        e = [(s*b/2,0,0.),(s*b/2,1.4*b,1.25*b),(s*b/2,0,b)]
        f.face(e if s > 0 else e[::-1],m)
        e = [(s*.64*b,-.15*b,.9*b),(0,-.15*b,1.6*b),(0,1.75*b,1.6*b),(s*.64*b,1.5*b,.9*b)]
        f.face(e[::-1] if s > 0 else e,dach)


def flügel(q, u, v, w, l, h, hoch, dreh=0., achsen=8, reihen=2, putz='Burgputz', dach='Ziegel burg', unten=-1.2, gauben=0, b=.13, hh=.25, ende='walm'):
    """A wing of the castle with windows on every wall that can be seen."""
    f = Teil(q,u,v,0.,dreh)
    rings(f,[rekt(w/2,l/2,unten),rekt(w/2,l/2,h)],putz,caps=False)
    rings(f,[rekt(w/2+.005,l/2+.005,h-.1),rekt(w/2+.05,l/2+.05,h-.02),rekt(w/2+.05,l/2+.05,h)],'Werkstein',caps=False)
    if ende == 'walm':
        walm(f,w,l,h,hoch,dach,.1,steil=.55)
    else:
        sattel(f,l,w,h,hoch,dach,putz,.06,pi/2)
    for g,lang,aus in seiten(f,w,l):
        if not zugewandt(g):
            continue
        n = max(1,round(achsen*lang/w))
        for i in range(n):
            for k in range(reihen):
                fenster(g,(i-(n-1)/2)*(lang-.3)/n,-aus,.22+(h-.35)*k/reihen,b,hh*(1. if k < reihen-1 else .8),'Rotsandstein')
    for i in range(gauben):
        x = ((i+.5)/gauben-.5)*(w-.9)
        gaube(f,x,-l/2+.18,h+.36*hoch*.72,putz,dach,0.,.22)
        if i%3 == 1:
            f.block(x+.3,.1,h+.95*hoch,.2,.15,.5,'Kalkstein')
    return f


def eckturm(q, u, v, r, h, putz='Burgweiß', reihen=(-.3,.55,1.4,2.2), haube=1., unten=-1.75):
    """A round tower with a curved slate hood and a lantern."""
    lathe(q,u,v,[(unten,1.16*r),(-.35,1.04*r),(h,r)],putz,20,caps=False)
    for z in (-.35,h-.62,h-.06):
        lathe(q,u,v,[(z,1.03*r),(z,1.1*r),(z+.07,1.1*r),(z+.07,1.03*r)],'Rotsandstein',20,caps=False)
    lathe(q,u,v,[(h,1.2*r),(h+.06*haube,1.22*r),(h+.2*haube,1.17*r),(h+.42*haube,.92*r),(h+.6*haube,.58*r),(h+.72*haube,.4*r),(h+.78*haube,.36*r)],'Schiefer',20)
    lathe(q,u,v,[(h+.78*haube,.3*r),(h+1.02*haube,.3*r)],'Burgweiß',8,caps=False)
    for k in range(8):
        a = Teil(q,u,v,0.,k*pi/4+.2)
        if zugewandt(a):
            tafel(a,-.07*r,.07*r,h+.82*haube,h+.98*haube,-.3*r-.012,'Schatten')
    lathe(q,u,v,[(h+1.02*haube,.42*r),(h+1.1*haube,.38*r),(h+1.24*haube,.2*r),(h+1.36*haube,.07*r),(h+1.62*haube,.012)],'Schiefer',12)
    q.vertical(u,v,h+1.56*haube,h+1.68*haube,.032,'Gold',n=6)
    for a in (-1.15,-.55,.05,.65,1.2):
        f = Teil(q,u,v,0.,a-q.dreh)
        for z in reihen:
            y = -r*(1.045 if z < 0 else 1.03)
            tafel(f,-.085,.085,z-.03,z+.29,y-.012,'Rotsandstein')
            tafel(f,-.055,.055,z,z+.26,y-.022,wurf.choice(SCHEIBEN))


def bastei(q, ecken, oben, unten, anzug=.2, m='Basteistein', brüstung=.17):
    """A platform behind walls that lean back. ecken run counterclockwise."""
    n = len(ecken)
    mitte = sum(e[0] for e in ecken)/n, sum(e[1] for e in ecken)/n
    weiter = lambda k, z: [(u+k*(u-mitte[0])/hypot(u-mitte[0],v-mitte[1]),v+k*(v-mitte[1])/hypot(u-mitte[0],v-mitte[1]),z) for u,v in ecken]
    rings(q,[weiter(anzug,unten),weiter(0.,oben-.1)],m,caps=False)
    rings(q,[weiter(.045,oben-.1),weiter(.045,oben-.03),weiter(0.,oben-.03)],'Werkstein',caps=False)
    rings(q,[weiter(-.01,oben-.04),weiter(-.01,oben+brüstung)],m,caps=False)
    rings(q,[weiter(.02,oben+brüstung),weiter(.02,oben+brüstung+.035),weiter(-.13,oben+brüstung+.035),weiter(-.13,oben)],'Werkstein',caps=False)


def erker(q, u, v, z, r=.17):
    """A sentry turret on the corner of a bastion."""
    lathe(q,u,v,[(z-.42,.02),(z-.1,r),(z-.1,1.12*r),(z-.05,1.12*r),(z-.05,r),(z+.42,r)],'Werkstein',8)
    lathe(q,u,v,[(z+.42,1.25*r),(z+.46,1.25*r),(z+.6,.7*r),(z+.78,.05*r)],'Schiefer',8)
    f = Teil(q,u,v,0.,-q.dreh)
    tafel(f,-.025,.025,z+.1,z+.3,-r-.012,'Schatten')


surface('Burghof','cdbd9c',.9,texture=('ab9a7a',(1.6,1.6,1.6),.02))
p = city_parts()
burg_ = q = Teil(p,*BURG[:2],HOF,BURG[2],BURGMASS)
TERRASSE = [(-4.75,-3.35),(-3.4,-4.1),(4.4,-4.1),(5.05,-3.3),(5.05,3.3),(-4.75,3.3)]
VORBURG = [(5.02,-3.0),(6.9,-4.2),(9.3,-3.3),(11.1,-1.9),(11.1,2.3),(5.02,2.9)]
bastei(q,TERRASSE,-.02,-3.3)
q.face([(u,v,-.03) for u,v in TERRASSE],'Burghof')
bastei(q,VORBURG,-.38,-3.)
q.face([(u,v,-.39) for u,v in VORBURG],'Burghof')
for u,v,z in ((-3.4,-4.1,-.02),(4.4,-4.1,-.02),(6.9,-4.2,-.38),(11.1,-1.9,-.38),(-4.75,-3.35,-.02)):
    erker(q,u,v,z)
flügel(q,0.,2.1,7.3,1.15,2.35,1.05,achsen=12,reihen=1,gauben=4,unten=-.1)                          # the south wing, seen over the others
flügel(q,-3.1,0.,1.15,4.4,2.3,1.,0.,achsen=2,reihen=2,unten=-.6)                                 # the wing of the prince-bishops above the river
flügel(q,3.15,.1,1.15,4.6,2.1,.95,0.,achsen=2,reihen=2,unten=-.3)
flügel(q,0.,-1.95,7.2,1.15,2.05,.98,achsen=14,reihen=3,gauben=8,unten=-.6,hh=.27)                    # the north wing towards us
for u in (-1.4,1.55):                               # two shaped gables on it
    f = Teil(q,u,-2.55)
    polygon(f,[(-.42,1.95),(.42,1.95),(.42,2.2),(.3,2.26),(.28,2.5),(.16,2.56),(.12,2.76),(0.,2.84),(-.12,2.76),(-.16,2.56),(-.28,2.5),(-.3,2.26),(-.42,2.2)],-.03,.12,'Burgputz')
    fenster(f,0.,-.03,2.12,.12,.22)
eckturm(q,-3.75,-2.5,.6,2.75)
eckturm(q,3.8,-2.45,.66,3.0)
eckturm(q,3.75,2.5,.56,3.0,reihen=(1.5,2.3))
eckturm(q,-3.7,2.55,.5,3.05,reihen=(2.3,))
lathe(q,-.55,.1,[(0.,.62),(3.9,.6)],'Burgweiß',22,caps=False)                              # the keep
lathe(q,-.55,.1,[(3.9,.6),(4.06,.7),(4.12,.7),(4.12,.67),(4.42,.67)],'Burgweiß',22,caps=False)
for i in range(11):
    a = tau*i/11
    Teil(q,-.55+.64*cos(a),.1+.64*sin(a),4.5,a+pi/2).block(0.,0.,0.,.2,.1,.2,'Burgweiß')
lathe(q,-.55,.1,[(4.42,.56),(4.62,.57),(4.98,.3),(5.22,.03)],'Schiefer',18)
q.vertical(-.55,.1,5.18,5.5,.012,'Eisen',n=4)
for a in (-.9,-.2,.5,1.1):
    f = Teil(q,-.55,.1,0.,a-q.dreh)
    for z in (2.6,3.35):
        tafel(f,-.035,.035,z,z+.26,-.614,'Schatten')
lathe(q,1.35,.15,[(0.,.72),(1.95,.72),(1.95,.78),(2.05,.78)],'Burgweiß',16,caps=False)      # the round church of Our Lady in the court
lathe(q,1.35,.15,[(2.05,.8),(2.3,.72),(2.62,.5),(2.8,.24),(2.86,.2)],'Schiefer',16)
lathe(q,1.35,.15,[(2.86,.17),(3.12,.17)],'Burgweiß',8,caps=False)
lathe(q,1.35,.15,[(3.12,.24),(3.2,.2),(3.34,.06),(3.6,.01)],'Schiefer',8)
flügel(q,8.35,-1.35,4.1,1.25,.95,1.05,.05,achsen=9,reihen=2,putz='Burgputz',dach='Ziegel burg',unten=-.6,gauben=5,hh=.2)       # the arsenal in the outer bailey
flügel(q,8.6,1.35,4.2,1.1,1.15,1.,-.04,achsen=8,reihen=1,putz='Burgweiß',dach='Ziegel burg',unten=-.6,gauben=4,hh=.2)
flügel(q,5.75,-.1,.9,1.7,1.35,.7,0.,achsen=2,reihen=2,putz='Burgweiß',dach='Ziegel burg',unten=-.6,ende='giebel')          # the gate between two towers
for v in (-1.05,.85):
    eckturm(q,5.75,v,.3,1.55,reihen=(.1,.9),haube=.62,unten=-1.)
eckturm(q,10.75,-1.75,.42,1.35,reihen=(-.2,.6),haube=.75,unten=-2.2)
p.draw('Festung Marienberg',0,0,0)
for u,v,w,watt in ((-2.4,-6.6,.2,34.),(2.2,-6.6,.2,34.),(8.2,-6.4,.1,30.),(-.55,-1.1,3.1,16.),(-6.2,-1.8,.2,20.)):
    x, d, z = q.ort(u,v,w)
    licht(x,d,z,watt,FLUT)
x, d, z = q.ort(0.,0.,1.)
licht(x,d,z,20.)

# --- The old town -----------------------------------------------------------------------------------------------------
group('14  •  Altstadt')
STOCK = .42                                         # the height of a storey
FARBEN = ('Putz creme','Putz ocker','Putz weiß','Putz rosé','Putz sand','Putz creme','Putz gelb','Putz grau','Putz grün','Putz weiß','Putz creme','Putz sand')
DÄCHER = ('Ziegel rot','Ziegel braun','Ziegel alt','Ziegel rot','Ziegel braun','Ziegel dunkel')
LÄDEN = ('4f6b58','7b8f86','8a4f3f','5f6f7c','a08a6c')
plan, häuser = Plots(), Random(704)
for name,unten,oben,kraft in (('Domputz',.2,6.,.85), ('Marienputz',.2,5.2,.95), ('Rotsandstein',.2,6.4,.7), ('Residenzstein',-.4,2.6,.8), ('Kirchenstein',.2,4.,.85)):
    anstrahlen(name,unten,oben,kraft)


def fassade(f, w, y, n, g, ab, laden, läden, achse, fein, hh=.56):
    """Windows in rows, some with shutters, over a ground floor with shops. ab is the first storey that can be seen."""
    m = max(1,round((w-.12)/achse))
    t = (w-.14)/m
    b, hoch = min(.17,.42*t), g*hh
    for k in range(max(1,ab),n):
        for i in range(m):
            u, z = (i-(m-1)/2)*t, k*g+.1+.16*g
            h = hoch if k < n-1 or n < 4 else .78*hoch
            fenster(f,u,y,z,b,h,'Werkstein' if fein > 1 else 'Putz weiß',fein)
            if läden:
                for s in (-1,1):
                    tafel(f,u+s*(b/2+.055)-.034,u+s*(b/2+.055)+.034,z-.01,z+h+.01,y-.018,läden)
    if ab > 0:
        return
    tür = häuser.randrange(m)
    for i in range(m):
        u = (i-(m-1)/2)*t
        if laden:
            arch(f,u,y-.012,0.,.64*t,.8*g,min(.3*t,.3*g),'Dunkel' if i == tür else 'Schaufenster',6)
        elif i != tür:
            fenster(f,u,y,.26*g,b,hoch,'Werkstein',1)
        if i == tür:
            arch(f,u,y-.02,0.,.42*t,.7*g,.2*t,'Holz',6)
    if laden and häuser.random() < .5:              # an awning
        u0, u1, m_ = -w/2+.12, w/2-.12, häuser.choice(('Tuch rot','Tuch gelb','Tuch grün','Tuch weiß'))
        f.face([(u0,y-.26,.8*g),(u1,y-.26,.8*g),(u1,y-.02,.98*g),(u0,y-.02,.98*g)],m_)
        f.face([(u0,y-.02,.96*g),(u1,y-.02,.96*g),(u1,y-.26,.78*g),(u0,y-.26,.78*g)],m_)


def haus(p, x, d, z, dreh, w, l, n, putz, form='traufe', ab=0, laden=True, fein=1, g=STOCK, dach=None, steil=1.):
    """A town house under a steep tiled roof, with windows on the walls that can be seen."""
    q = Teil(p,x,d,z,dreh)
    a, b, h = w/2, l/2, n*g+.1
    dach, läden = dach or häuser.choice(DÄCHER), häuser.choice(LÄDEN) if häuser.random() < .4 and fein else None
    rings(q,[rekt(a,b,-.6),rekt(a,b,h)],putz,caps=False)
    rings(q,[rekt(a+.008,b+.008,-.6),rekt(a+.008,b+.008,.13)],'Werkstein',caps=False)
    rings(q,[rekt(a+.008,b+.008,h-.07),rekt(a+.045,b+.045,h-.01)],'Werkstein',caps=False)
    for i,(f,lang,aus) in enumerate(seiten(q,w,l)):
        if zugewandt(f,.15):
            fassade(f,lang,-aus,n,g,ab if i == 0 else max(1,ab),laden and i == 0,läden if i == 0 else None,.42 if i == 0 else .52,fein)
            if form == 'giebel' and i in (0,2) or form == 'traufe' and i in (1,3):       # windows in the gable
                k = (.66*w if form == 'giebel' else .62*l)*steil
                for e in ((-.21,.21) if lang > 1.5 else (0.,)):
                    fenster(f,e,-aus,h+.12,.14,.21,'Putz weiß',1)
                fenster(f,0.,-aus,h+.52*k,.12,.17,'Putz weiß',1)
    if form == 'giebel':                            # a gable to the street
        k = .66*w*steil
        sattel(q,w,l,h,k,dach,putz,.07)
        for s in (-1,1):
            if häuser.random() < .6 and cos(q.dreh+s*pi/2) > .15:
                gaube(q,s*a*.62,-.1*l*s,h+.34*k,putz,dach,s*pi/2)
    elif form == 'mansard':
        rings(q,[rekt(a+.07,b+.07,h-.02),rekt(a+.07,b+.07,h),rekt(a-.2,b-.22,h+.55),rekt(max(.03,a-.75*b),.03,h+.55+.28*l)],dach)
        for f,lang,aus in seiten(q,w,l):
            if zugewandt(f,.15):
                m = max(1,round(lang/.62))
                for i in range(m):
                    u = ((i+.5)/m-.5)*(lang-.3)
                    f.block(u,-aus+.06,h+.28,.2,.14,.32,'Werkstein')
                    tafel(f,u-.062,u+.062,h+.16,h+.4,-aus-.016,'Fensterlicht' if häuser.random() < .35 else 'smoke')
                    f.block(u,-aus+.05,h+.455,.26,.2,.035,dach)
    elif form == 'walm':
        walm(q,w,l,h-.01,.56*l*steil,dach,.09,steil=.8)
        if w > 1.8 and zugewandt(q,.15):
            gaube(q,0.,-b+.16,h+.12,putz,dach)
    else:                                           # the ridge runs along the street
        k = .62*l*steil
        sattel(q,l,w,h,k,dach,putz,.07,pi/2)
        m = häuser.choice((0,1,2,2,3)) if w > 1.5 else häuser.choice((0,1))
        for s in (0.,pi):
            f = Teil(q,0.,0.,0.,s)
            for i in range(m if zugewandt(f,.15) else 0):
                gaube(f,((i+.5)/m-.5)*(w-.3),-b*(.72 if k > .9 else .6),h+.28*k,putz,dach)
    for i in range(1+(w > 1.9)):
        u, v = häuser.uniform(-.62,.62)*a, häuser.uniform(.05,.4)*b
        q.block(u,v,h+.5*l,.2,.16,.62,'Kamin')
        q.block(u,v,h+.5*l+.32,.25,.21,.04,'Werkstein')
    return q


def helm(q, u, v, z, a, h, m='Schiefer', n=4, dreh=0., gold=True):
    """A pointed roof over a tower of half width a, slightly flared at its foot."""
    if n == 4:
        rings(q,[rekt(a*1.16,a*1.16,z-.03,u,v),rekt(a*1.16,a*1.16,z,u,v),rekt(a*.86,a*.86,z+.16*h,u,v),rekt(.012,.012,z+h,u,v)],m)
    else:
        lathe(q,u,v,[(z-.03,a*1.16),(z,a*1.16),(z+.14*h,a*.84),(z+h,.012)],m,n,dreh)
    if gold:
        q.vertical(u,v,z+h-.03,z+h+.1,.024,'Gold',n=6)
        q.vertical(u,v,z+h+.08,z+h+.26,.008,'Gold',n=4)


def romanisch(q, u, v, a, h, putz, spitze, stufen=4, unten=-1.):
    """A square tower with pilaster strips, string courses and pairs of round windows."""
    rings(q,[rekt(a,a,unten,u,v),rekt(.95*a,.95*a,h,u,v)],putz,caps=False)
    for f,_,aus in seiten(q,2*a,2*a,u,v):
        for e in (-.94,.94) if zugewandt(f) else ():
            f.block(e*a,-aus,(unten+h)/2,.11*a,.05,h-unten-.1,'Werkstein')
    for k in range(1,stufen+1):
        z = h*(.34+.66*k/stufen)
        rings(q,[rekt(a*.98,a*.98,z-.06,u,v),rekt(a*1.07,a*1.07,z-.02,u,v),rekt(a*1.07,a*1.07,z+.01,u,v)],'Werkstein')
        for f,_,aus in seiten(q,2*a,2*a,u,v):
            if not zugewandt(f):
                continue
            z0 = h*(.34+.66*(k-1)/stufen)+.1
            hoch = h*.66/stufen-.24
            for e in ((-.4*a,.4*a) if k > 1 else (0.,)):
                arch(f,e,-aus-.012,z0-.02,.46*a,hoch+.05,.23*a,'Werkstein',6)
                arch(f,e,-aus-.022,z0,.3*a,hoch,.15*a,'Schatten',6)
    helm(q,u,v,h+.01,a,spitze)


p = city_parts()
q = dom = Teil(p,-9.75,34.,0.,-.58)                   # the cathedral of Saint Kilian: long and Romanesque, its west front towards the bridge
HAUS_D = 'Ziegel rot'
rings(q,[rekt(2.95,1.02,-1.,.25),rekt(2.95,1.02,1.15,.25)],'Domputz',caps=False)
for s in (-1,1):                                    # aisles under their lean-to roofs
    f = Teil(q,0.,0.,0.,0. if s < 0 else pi)
    w = [(-2.75,-1.1,1.12),(3.25,-1.1,1.12),(3.25,-.5,1.6),(-2.75,-.5,1.6)] if s < 0 else [(-3.25,-1.1,1.12),(2.75,-1.1,1.12),(2.75,-.5,1.6),(-3.25,-.5,1.6)]
    f.face(w,HAUS_D)
rings(q,[rekt(3.05,.52,1.,.2),rekt(3.05,.52,2.25,.2)],'Domputz',caps=False)
rings(q,[rekt(3.044,.56,2.18,.2),rekt(3.044,.6,2.25,.2)],'Werkstein',caps=False)
sattel(q,1.04,6.1,2.25,.82,HAUS_D,'Domputz',.07,pi/2,u=.2)
f = Teil(q,-2.05,0.)                                # transept
rings(f,[rekt(.5,1.5,-1.),rekt(.5,1.5,2.25)],'Domputz',caps=False)
sattel(f,1.,3.,2.25,.82,HAUS_D,'Domputz',.07)
arch(f,0.,-1.512,.9,.34,1.,.17,'Werkstein',8)
arch(f,0.,-1.522,.95,.24,.9,.12,'smoke',8)
f.tube((0.,-1.48,2.6),(0.,-1.525,2.6),.13,'Werkstein',n=10)
f.tube((0.,-1.48,2.6),(0.,-1.535,2.6),.09,'smoke',n=10)
rings(q,[rekt(.75,.5,-1.,-3.15),rekt(.75,.5,2.1,-3.15)],'Domputz',caps=False)
sattel(q,1.,1.5,2.1,.8,HAUS_D,'Domputz',.05,pi/2,u=-3.15)
lathe(q,-3.9,0.,[(-1.,.46),(1.75,.46)],'Domputz',14,caps=False)
lathe(q,-3.9,0.,[(1.75,.52),(1.8,.52),(2.3,.05)],HAUS_D,14)
f = Teil(q,0.,0.)
for i in range(9):                                  # round windows of the aisle and the upper wall
    u = -1.3+.52*i
    arch(f,u,-1.032,.42,.2,.5,.1,'Werkstein',6)
    arch(f,u,-1.042,.45,.13,.44,.065,wurf.choice(('smoke','Fensterlicht')),6)
    arch(f,u,-.532,1.68,.17,.42,.085,'Werkstein',6)
    arch(f,u,-.542,1.71,.11,.36,.055,'smoke',6)
g = Teil(q,3.2,0.,0.,pi/2)                          # the west front between the towers
g.face([(-.62,0.,-1.),(.62,0.,-1.),(.62,0.,2.45),(0.,0.,3.3),(-.62,0.,2.45)],'Domputz')
arch(g,0.,-.014,0.,.5,1.05,.25,'Werkstein',10)
arch(g,0.,-.026,0.,.36,.94,.18,'Holz',10)
for u in (-.3,0.,.3):
    arch(g,u,-.014,1.4,.16,.55,.08,'Werkstein',6)
    arch(g,u,-.024,1.43,.1,.48,.05,'smoke',6)
g.tube((0.,.02,2.62),(0.,-.02,2.62),.15,'Werkstein',n=12)
g.tube((0.,.0,2.62),(0.,-.032,2.62),.11,'smoke',n=12)
romanisch(q,3.05,-.88,.37,4.35,'Domputz',1.75)
romanisch(q,3.05,.88,.37,4.35,'Domputz',1.75)
romanisch(q,-2.95,-.86,.31,4.1,'Domputz',1.85)
romanisch(q,-2.95,.86,.31,4.1,'Domputz',1.85)
p.draw('Dom Sankt Kilian',0,0,0)

p = city_parts()
q = neumünster = Teil(p,-11.1,31.6,0.,-.5)          # the Neumünster: a baroque front of red sandstone before a high dome
rings(q,[rekt(1.5,.5,-1.,-1.9),rekt(1.5,.5,1.7,-1.9)],'Domputz',caps=False)
sattel(q,1.,3.,1.7,.75,'Ziegel rot','Domputz',.06,pi/2,u=-1.9)
for i in range(5):
    arch(q,-3.+.5*i,-.512,.6,.18,.7,.09,'Werkstein',6)
    arch(q,-3.+.5*i,-.522,.63,.11,.62,.055,'smoke',6)
lathe(q,.1,0.,[(-1.,.98),(1.75,.98),(1.75,1.06),(1.85,1.06)],'Domputz',8,pi/8,caps=False)
lathe(q,.1,0.,[(1.85,.82),(2.75,.8),(2.75,.9),(2.86,.92)],'Marienputz',8,pi/8)
lathe(q,.1,0.,[(1.83,1.08),(1.86,1.08),(2.02,.82)],'Schiefer',8,pi/8)
for k in range(8):
    f = Teil(q,.1,0.,0.,k*pi/4)
    if zugewandt(f):
        arch(f,0.,-.77,2.,.26,.6,.13,'Werkstein',7)
        arch(f,0.,-.78,2.04,.18,.52,.09,'Fensterlicht' if k%2 else 'smoke',7)
        arch(f,0.,-.918,.6,.26,.8,.13,'Werkstein',7)
        arch(f,0.,-.928,.64,.18,.72,.09,'smoke',7)
lathe(q,.1,0.,[(2.86,.94),(3.06,.9),(3.36,.76),(3.62,.52),(3.78,.28),(3.82,.24)],'Schiefer',16)
lathe(q,.1,0.,[(3.82,.18),(4.12,.18)],'Marienputz',8,pi/8,caps=False)
lathe(q,.1,0.,[(4.12,.25),(4.2,.22),(4.34,.08),(4.6,.012)],'Schiefer',8,pi/8)
q.vertical(.1,0.,4.56,4.7,.03,'Gold',n=6)
g = Teil(q,1.35,0.,0.,pi/2)
polygon(g,[(-.95,-1.),(.95,-1.),(.95,1.35),(.66,1.45),(.6,2.1),(.42,2.2),(.3,2.5),(0.,2.68),(-.3,2.5),(-.42,2.2),(-.6,2.1),(-.66,1.45),(-.95,1.35)],-.02,.3,'Rotsandstein')
for u in (-.82,-.4,.4,.82):
    g.block(u,-.05,.45,.12,.08,1.75,'Werkstein')
g.block(0.,-.06,1.36,1.98,.12,.08,'Werkstein')
arch(g,0.,-.04,0.,.42,.95,.21,'Holz',8)
arch(g,0.,-.04,1.5,.36,.6,.18,'Fensterlicht',8)
rings(q,[rekt(.3,.3,-1.,-3.05,.72),rekt(.28,.28,2.9,-3.05,.72)],'Kirchenstein',caps=False)
helm(q,-3.05,.72,2.9,.28,1.1,'Schiefer',8,pi/8)
p.draw('Neumünster',0,0,0)

p = city_parts()
q = marienkapelle = Teil(p,-6.7,25.7,0.,-.4)        # the Chapel of Our Lady on the market: late Gothic, white and red
rings(q,[rekt(1.2,.62,-1.),rekt(1.2,.62,1.95)],'Marienputz',caps=False)
rings(q,[rekt(1.21,.63,1.86),rekt(1.26,.68,1.95),rekt(1.26,.68,1.99)],'Rotsandstein')
sattel(q,1.24,2.4,1.99,1.3,'Ziegel braun','Marienputz',.05,pi/2)
lathe(q,-1.35,0.,[(-1.,.56),(1.85,.56)],'Marienputz',8,pi/8,caps=False)
lathe(q,-1.35,0.,[(1.78,.57),(1.85,.62),(1.89,.62)],'Rotsandstein',8,pi/8)
lathe(q,-1.35,0.,[(1.89,.61),(3.12,.03)],'Ziegel braun',8,pi/8)
for i in range(4):                                  # tall windows between red buttresses
    u = -.86+.56*i
    arch(q,u,-.634,.42,.28,1.28,.26,'Rotsandstein',8)
    arch(q,u,-.644,.47,.2,1.18,.2,'Fensterlicht' if i%2 else 'smoke',8)
    tafel(q,u-.012,u+.012,.47,1.55,-.652,'Werkstein')
for i in range(5):
    u = -1.14+.56*i
    if i < 4:
        q.block(u,-.7,.4,.09,.17,2.6,'Rotsandstein')
        rings(q,[rekt(.045,.06,1.7,u,-.7),rekt(.045,.02,1.92,u,-.65)],'Rotsandstein')
        q.vertical(u,-.7,1.72,2.18,.03,'Rotsandstein',.004,n=4)
for k in range(8):
    f = Teil(q,-1.35,0.,0.,k*pi/4)
    if zugewandt(f):
        arch(f,0.,-.53,.42,.24,1.2,.22,'Rotsandstein',8)
        arch(f,0.,-.54,.47,.16,1.1,.16,'smoke',8)
f = Teil(q,1.21,.1,0.,pi/2)                         # the west front with its great portal
arch(f,0.,-.012,0.,.44,1.15,.34,'Rotsandstein',8)
arch(f,0.,-.024,0.,.28,.95,.22,'Holz',8)
t = Teil(q,1.02,-.68)                               # the tower with its eight-sided storey and the openwork spire
rings(t,[rekt(.27,.27,-1.),rekt(.26,.26,2.7)],'Marienputz',caps=False)
for a in (-1,1):
    for b in (-1,1):
        t.block(a*.25,b*.25,.85,.09,.09,3.7,'Rotsandstein')
        t.vertical(a*.25,b*.25,2.68,3.2,.045,'Rotsandstein',.005,n=4)
for z in (.75,1.75,2.62):
    rings(t,[rekt(.28,.28,z),rekt(.315,.315,z+.04),rekt(.315,.315,z+.07)],'Rotsandstein')
for f,_,aus in seiten(t,.53,.53):
    if zugewandt(f):
        for z in (.95,1.92):
            arch(f,0.,-aus-.012,z,.2,.62,.17,'Rotsandstein',7)
            arch(f,0.,-aus-.022,z+.03,.12,.54,.11,'Schatten',7)
lathe(t,0.,0.,[(2.69,.24),(3.5,.23)],'Marienputz',8,pi/8,caps=False)
lathe(t,0.,0.,[(3.46,.25),(3.52,.28),(3.56,.28)],'Rotsandstein',8,pi/8)
for k in range(8):
    f = Teil(t,0.,0.,0.,k*pi/4)
    if zugewandt(f):
        arch(f,0.,-.23,2.82,.11,.58,.1,'Schatten',6)
    a = (k+.5)*pi/4                                 # eight ribs with crockets, joined by rings
    t.tube((.22*cos(a),.22*sin(a),3.55),(.012*cos(a),.012*sin(a),5.35),.024,'Rotsandstein',.012,4)
    for i in range(3):
        c, e = 1-(.45+.5*i)/1.8, 3.55+.45+.5*i
        t.vertical(.24*c*cos(a),.24*c*sin(a),e-.03,e+.05,.02,'Rotsandstein',.004,n=4)
for z,r in ((3.95,.175),(4.35,.13),(4.75,.085)):
    lathe(t,0.,0.,[(z,r),(z,r+.022),(z+.035,r+.018),(z+.035,r-.004)],'Rotsandstein',8,pi/8,caps=False)
lathe(t,0.,0.,[(3.56,.13),(5.2,.004)],'Schatten',8,pi/8)
lathe(t,0.,0.,[(5.33,.03),(5.42,.055),(5.58,.04),(5.68,.045),(5.74,.01)],'Gold',7)
p.draw('Marienkapelle',0,0,0)

p = city_parts()
q = Teil(p,-4.95,30.2,0.,-.05)                        # the town hall with its old tower at the head of the bridge
rings(q,[rekt(.33,.33,-.6),rekt(.32,.32,3.45)],'Putz ocker',caps=False)
for a in (-1,1):
    q.block(a*.3,-.3,1.45,.09,.09,4.05,'Rotsandstein')
for z in (.95,1.8,2.65,3.38):
    rings(q,[rekt(.335,.335,z),rekt(.375,.375,z+.04),rekt(.375,.375,z+.07)],'Rotsandstein')
for z in (1.15,2.):
    for e in (-.12,.12):
        arch(q,e,-.345,z,.13,.42,.065,'Werkstein',6)
        arch(q,e,-.355,z+.02,.08,.36,.04,'smoke',6)
q.tube((0.,-.3,3.03),(0.,-.345,3.03),.2,'Gold',n=14)
q.tube((0.,-.3,3.03),(0.,-.355,3.03),.17,'Putz weiß',n=14)
q.block(0.,-.36,3.085,.018,.006,.12,'Dunkel')
q.block(.04,-.364,3.03,.09,.006,.018,'Dunkel')
helm(q,0.,0.,3.46,.34,1.35,'Ziegel braun')
flügel(q,-1.25,.15,1.7,1.2,1.75,.95,0.,achsen=5,reihen=3,putz='Rotsandstein',dach='Ziegel rot',unten=-.6,gauben=2,ende='giebel',hh=.24)
p.draw('Rathaus',0,0,0)

p = city_parts()
KRAN = (-5.55,19.6)                                 # the old crane: a round tower of stone, two arms under one curved roof
q = Teil(p,*KRAN,0.,-.15,1.12)
lathe(q,0.,0.,[(-.3,.84),(.14,.84),(.18,.78),(1.18,.74)],'Kirchenstein',24,caps=False)
for z,r in ((.62,.77),(1.12,.75)):
    lathe(q,0.,0.,[(z,r),(z,r+.05),(z+.06,r+.05),(z+.06,r)],'Werkstein',24,caps=False)
for k in range(12):
    f = Teil(q,0.,0.,0.,k*tau/12)
    if zugewandt(f):
        f.block(.2,-.755,.66,.09,.06,1.,'Werkstein')
        arch(f,0.,-.782,.16 if k%3 else .0,.2,.36 if k%3 else .5,.1,'Schatten' if k%3 else 'Holz',7)
        arch(f,0.,-.765,.74,.17,.3,.085,'Fensterlicht' if k%2 else 'smoke',7)
lathe(q,0.,0.,[(1.18,.94),(1.23,.95),(1.36,.9),(1.52,.74),(1.64,.62),(1.7,.6),(1.86,.56),(2.1,.4),(2.32,.2),(2.42,.11)],'Schiefer',24)
lathe(q,0.,0.,[(2.42,.09),(2.56,.09)],'Werkstein',8)
lathe(q,0.,0.,[(2.56,.13),(2.62,.1),(2.74,.03),(2.95,.008)],'Schiefer',8)
q.vertical(0.,0.,2.9,3.,.03,'Gold',n=6)
for s in (-1,1):                                    # both arms reach over the quay, a chain hangs from each
    a, b = (.42,s*.34,1.5), (2.05,s*.62,2.34)
    for e in (-.055,.055):
        q.tube((a[0],a[1]+e,a[2]),(b[0],b[1]+e,b[2]),.034,'Holz',n=4)
    q.tube((.5,s*.36,1.18),(1.35,s*.5,1.92),.03,'Holz',n=4)
    w = [(a[0]-.05,a[1]-.13,a[2]+.09),(b[0]+.12,b[1]-.13,b[2]+.1),(b[0]+.12,b[1],b[2]+.2),(a[0]-.05,a[1],a[2]+.2)]
    q.face(w,'Schiefer')
    q.face([(u,2*a[1]-v if i in (0,3) else 2*b[1]-v,z) for i,(u,v,z) in enumerate(w)][::-1],'Schiefer')
    q.tube((b[0]+.02,b[1]-.05,b[2]-.02),(b[0]+.02,b[1]+.05,b[2]-.02),.075,'Eisen',n=9)
    q.tube((b[0]+.09,b[1],b[2]-.04),(b[0]+.09,b[1],.95 if s < 0 else 1.3),.011,'Eisen',n=4)
    q.vertical(b[0]+.09,b[1],.86 if s < 0 else 1.21,.97 if s < 0 else 1.32,.04,'Eisen',n=6)
p.draw('Alter Kranen',0,0,0)

for x,d,w,l,a in ((dom.ort(-.2,0.)[0],dom.ort(-.2,0.)[1],8.2,3.1,-.58),(*neumünster.ort(-.9,0.)[:2],5.1,2.2,-.5),(*neumünster.ort(2.2,0.)[:2],1.5,1.8,-.5),(*marienkapelle.ort(-.25,-.1)[:2],3.6,1.9,-.4),(*marienkapelle.ort(.4,-1.6)[:2],2.9,1.2,-.4),
                 (-5.85,30.3,3.2,1.6,-.05),(*KRAN,2.6,2.6,0.),(-3.4,18.9,2.6,3.2,0.),(-5.7,28.,4.2,1.35,0.),(-8.3,29.1,3.,1.,-.35),(-9.,21.5,2.6,1.6,.3)):
    plan.reserve(x,d,w,l,a,fixed=True)
bauten = []


def setzen(x, d, a, w, l, reihe, gilt, eng=0.):
    """Remember a house where the ground is free."""
    c, s = cos(a), sin(a)
    ecken = [(x+c*u-s*v,d+s*u+c*v) for u in (-w/2,w/2) for v in (-l/2,l/2)]
    if not sicht(x,d,1.8) or not all(gilt(*e) for e in ecken) or not plan.fits(x,d,w-.02+eng,l+.04+eng,a):
        return False
    plan.reserve(x,d,w-.02,l+.04,a,fixed=True)
    bauten.append((reihe,x,d,a,w,l))
    return True


ALTSTADT = lambda x, d: d < 33.6 and x > -17.-.12*d and OST.nah(x,d)[0] < -1.55 and GLEIS.nah(x,d)[0] < -1.3 and KAMM.nah(x,d)[0] > 10.
S0, S1 = OST.längs(-5.4,34.), OST.längs(-3.5,9.4)
for reihe in range(6):                              # streets along the river
    s = S1-.4
    while s > S0:
        w = häuser.choice((1.35,1.6,1.8,2.1,1.5))
        l = häuser.uniform(1.75,2.)
        x, d, a = OST.bei(s-w/2,-(2.75+2.7*reihe))
        s -= w+.02 if setzen(x,d,a+pi+häuser.uniform(-.03,.03),w,l,reihe,ALTSTADT) else .3
for o in np.arange(2.6,17.,.5):                     # smaller houses in what is left over
    for s in np.arange(S0,S1,.5):
        x, d, a = OST.bei(float(s),-float(o))
        for w,l in ((1.7,1.6),(1.25,1.35)):
            if setzen(x,d,a+pi,w,l,6,ALTSTADT,.22):
                break
for reihe in range(7):
    p = city_parts()
    for r,x,d,a,w,l in bauten:
        if r == reihe:
            form = häuser.choice(('traufe','traufe','traufe','giebel','giebel','mansard','walm') if w < 2.05 else ('traufe','traufe','mansard','walm'))
            haus(p,x,d,float(tal(d)),a,w,l,häuser.choice((3,3,4,3)) if reihe else häuser.choice((3,4,3,2)),häuser.choice(FARBEN),form,0 if r == 0 or d < 21. else 1,r == 0 and häuser.random() < .6,steil=häuser.uniform(.9,1.08))
    if p.vs:
        p.draw(f'Altstadt • Zeile {reihe+1}',0,0,0)
print('ALTSTADT',len(bauten),'Häuser',flush=True)
gassen = []                                         # lamps in the lanes between the houses
for _ in range(4000):
    x, d = häuser.uniform(-17.,-5.), häuser.uniform(12.,33.)
    if len(gassen) < 13 and ALTSTADT(x,d) and plan.fits(x,d,.34,.34) and all(hypot(x-a,d-b) > 3.4 for a,b in gassen):
        gassen.append((x,d))
        licht(x,d,.85,13.)
x, d, z = dom.ort(4.4,-.4,1.6)
licht(x,d,z,22.,FLUT)
x, d, z = marienkapelle.ort(2.1,-1.6,1.1)
licht(x,d,z,16.,FLUT)
licht(KRAN[0]+.2,KRAN[1]-1.9,.8,16.,FLUT)

# --- The Mainviertel and the castle hill ------------------------------------------------------------------------------
group('15  •  Mainviertel')
wuchs = Random(29)


def knolle(c, r, h, ton, n):
    """One mass of a crown: a dented ball, dark below and light above, with n sprays of leaves on it."""
    dreh = grün.uniform(0.,tau)
    ringe = [[c+xyz(r*w*k*cos(dreh+t+i*tau/6),r*w*k*sin(dreh+t+i*tau/6),h*(t+grün.uniform(-.1,.1))) for i in range(6) for k in (grün.uniform(.84,1.16),)] for t,w in ((-.55,.72),(.02,1.),(.58,.7))]
    unten, oben = c-auf*h*.92, c+auf*h*1.02
    for i in range(6):
        j = (i+1)%6
        laub.face([unten,ringe[0][j],ringe[0][i]],ton[0])
        laub.face([ringe[0][i],ringe[0][j],ringe[1][j],ringe[1][i]],ton[grün.random() < .35])
        laub.face([ringe[1][i],ringe[1][j],ringe[2][j],ringe[2][i]],grün.choice(ton[1:3]))
        laub.face([ringe[2][i],ringe[2][j],oben],grün.choice(ton[1:]))
    for i in range(n):
        a, t = i*2.399+dreh, -.6+1.62*(i+.5)/n
        w = sqrt(max(.04,1-min(1.,t)*t))
        aus, quer = xyz(cos(a)*w,sin(a)*w,0)*r+auf*h*t, xyz(-sin(a),cos(a),0)
        q = c+aus*grün.uniform(.94,1.1)
        s, k = grün.uniform(-.6,.6), r*grün.uniform(.2,.36)
        hoch = (auf*(.9-.5*t)+xyz(cos(a),sin(a),0)*(.25+.7*max(0.,t))).normalized()
        e, f = quer*k*cos(s)+hoch*k*sin(s), hoch*k*cos(s)*.92-quer*k*sin(s)
        laub.face([q-e*.8-f*.35,q+f*-.75,q+e*.85-f*.2,q+f],grün.choice(ton[1:] if t > -.1 else ton[:2]))


def baum(x, d, z, h, ton=LINDE, weit=1., n=9, massen=4):
    """A broadleaf tree of the town: a few masses of leaves round a trunk."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.12),(x,d,z+.42*h),.03*h,'Bark',.018*h,n=5)
    dreh = grün.uniform(0,tau)
    for i,(aus,hoch,r) in enumerate([(.18,.5,.23)]*massen+[(.02,.76,.23)]):
        a = dreh+i*tau/massen+grün.uniform(-.25,.25)
        aus, r = aus*h*weit*grün.uniform(.85,1.15), r*h*weit*grün.uniform(.88,1.14)
        knolle(xyz(x+aus*cos(a),d+aus*sin(a),z+h*hoch*grün.uniform(.95,1.05)),r,1.02*r/weit,ton,n)
    span.finish()


def busch(x, d, z, r, ton=HECKE, n=7):
    span = TreeSpan(x,d,z,laub)
    knolle(xyz(x,d,z+.45*r),r,.75*r,ton,n)
    span.finish()


def kegel(x, d, z, h, r, ton=EIBE):
    """A clipped yew."""
    span = TreeSpan(x,d,z,laub)
    ringe = [[xyz(x+r*w*cos(tau*i/7),d+r*w*sin(tau*i/7),z+h*t) for i in range(7)] for t,w in ((0.,.9),(.12,1.),(.55,.6),(1.,.04))]
    for a,b in zip(ringe,ringe[1:]):
        for i in range(7):
            laub.face([a[i],a[(i+1)%7],b[(i+1)%7],b[i]],ton[(i+len(laub.fs))%3])
    span.finish()


p = city_parts()
q = burkard = Teil(p,4.75,30.9,float(burgberg(4.75,30.9))-.1,.12)                       # Saint Burkard: Romanesque nave, two towers, a taller Gothic choir by the river
rings(q,[rekt(.95,.4,-1.2,.75),rekt(.95,.4,.95,.75)],'Kirchenstein',caps=False)
sattel(q,.8,1.9,.95,.52,'Ziegel braun','Kirchenstein',.05,pi/2,u=.75)
rings(q,[rekt(.95,.2,-1.2,.75,-.55),rekt(.95,.2,.5,.75,-.55)],'Kirchenstein',caps=False)
q.face([(-.24,-.79,.5),(1.74,-.79,.5),(1.74,-.4,.76),(-.24,-.4,.76)],'Ziegel braun')
rings(q,[rekt(.5,.42,-1.4,-1.),rekt(.5,.42,1.2,-1.)],'Kirchenstein',caps=False)
sattel(q,.84,1.,1.2,.72,'Ziegel braun','Kirchenstein',.05,pi/2,u=-1.)
lathe(q,-1.5,0.,[(-1.4,.42),(1.2,.42)],'Kirchenstein',8,pi/8,caps=False)
lathe(q,-1.5,0.,[(1.2,.47),(1.9,.02)],'Ziegel braun',8,pi/8)
for i in range(4):
    arch(q,.05+.44*i,-.762,.08,.14,.28,.07,'Schatten',6)
    arch(q,.05+.44*i,-.412,.8,.1,.1,.05,'Schatten',5)
for u in (-1.55,-1.12,-.72):
    arch(q,u,-.434,.2,.2,.86,.18,'Werkstein',7)
    arch(q,u,-.444,.24,.13,.78,.12,'Fensterlicht' if u == -1.12 else 'smoke',7)
for v in (-.52,.52):
    rings(q,[rekt(.2,.2,-1.2,-.36,v),rekt(.19,.19,1.45,-.36,v)],'Kirchenstein',caps=False)
    lathe(q,-.36,v,[(1.45,.19),(1.95,.185)],'Kirchenstein',8,pi/8,caps=False)
    lathe(q,-.36,v,[(1.42,.25),(1.47,.25)],'Werkstein',8,pi/8)
    helm(q,-.36,v,1.95,.19,1.05,'Schiefer',8,pi/8)
    for z,b in ((.75,.09),(1.1,.09),(1.56,.08)):
        arch(q,-.36,v-.206,z,b,.24,b/2,'Schatten',6)
p.draw('Sankt Burkard',0,0,0)

for x,d,w,l,a in ((*burkard.ort(-.1,0.)[:2],4.2,1.9,.12),(5.1,28.1,3.6,1.7,0.),(4.6,26.,1.5,2.4,0.)):
    plan.reserve(x,d,w,l,a,fixed=True)
bauten.clear()
MAINVIERTEL = lambda x, d: d < 33. and x < 27.5 and WEST.nah(x,d)[0] > 2.05 and FUSS.nah(x,d)[0] < .55
W0, W1 = WEST.längs(4.,22.4), WEST.längs(27.,8.4)
for reihe in range(4):
    s = W0
    while s < W1:
        w, l = wuchs.choice((1.4,1.6,1.8,2.1,1.5)), wuchs.uniform(1.65,1.9)
        x, d, a = WEST.bei(s+w/2,3.15+2.75*reihe)
        s += w+.02 if setzen(x,d,a+wuchs.uniform(-.03,.03),w,l,reihe,MAINVIERTEL) else .3
for o in np.arange(3.,12.,.5):
    for s in np.arange(W0,W1,.5):
        x, d, a = WEST.bei(float(s),float(o))
        for w,l in ((1.7,1.5),(1.25,1.3)):
            if setzen(x,d,a,w,l,4,MAINVIERTEL,.24):
                break
for reihe in range(5):
    p = city_parts()
    for r,x,d,a,w,l in bauten:
        if r == reihe:
            form = häuser.choice(('traufe','traufe','giebel','giebel','mansard','walm'))
            haus(p,x,d,max(float(tal(d)),float(burgberg(x,d))-.05 if FUSS.nah(x,d)[0] > 0. else -9.),a,w,l,häuser.choice((2,3,3,3,4)) if reihe == 0 else häuser.choice((2,3,3)),häuser.choice(FARBEN),form,0 if r == 0 else 1,r == 0 and häuser.random() < .5,steil=häuser.uniform(.9,1.08))
    if p.vs:
        p.draw(f'Mainviertel • Zeile {reihe+1}',0,0,0)
print('MAINVIERTEL',len(bauten),'Häuser',flush=True)


def bank(p, x, d, z, dreh, gäste=0, h=.32, m='Holz'):
    """A bench that looks along -v of its own axes."""
    q = Teil(p,x,d,z,dreh)
    for u in (-.2,.2):
        q.block(u,0.,.05,.03,.14,.1,'Eisen')
    q.block(0.,0.,.11,.56,.15,.02,m)
    q.block(0.,.08,.2,.56,.02,.1,m)
    for i in range(gäste):
        sitzt(q,(i-(gäste-1)/2)*.2,-.01,.12,wurf.choice(KLEIDER),h)


def sitzt(q, u, v, z, m, h=.32):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Haut',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,wurf.choice(HAAR),.06*h,n=6)


def schirm(p, x, d, z, m, r=.42, h=.62, n=8, zweite='Tuch weiß'):
    """A parasol with panels in two colours."""
    p.tube((x,d,z),(x,d,z+h),.013,'Holz',n=4)
    kante_ = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.12) for i in range(n)]
    for i in range(n):
        t = m if i%2 else zweite
        p.face([kante_[i],kante_[(i+1)%n],(x,d,z+h+.04)],t)
        p.face([kante_[(i+1)%n],kante_[i],(x,d,z+h+.025)],t)


def tisch(p, x, d, z, dreh, gäste=3, h=.32):
    q = Teil(p,x,d,z,dreh)
    q.vertical(0.,0.,0.,.16,.013,'Eisen',n=5)
    q.vertical(0.,0.,.16,.178,.14,'Lack weiß',n=9)
    for i in range(gäste):
        a = tau*i/gäste
        q.block(.23*cos(a),.23*sin(a),.06,.09,.09,.12,'Holz')
        sitzt(q,.23*cos(a),.23*sin(a),.12,wurf.choice(KLEIDER),h)


def laterne(p, x, d, z, h=.86, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.12,.036,'Eisen',.022,n=6)
    p.vertical(x,d,z+.12,z+h,.016,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.034),(z+h+.12,.06)],'Laternenglas',6,pi/6)
    lathe(p,x,d,[(z+h+.12,.077),(z+h+.19,.01)],'Eisen',6,pi/6)
    if watt:
        licht(x,d,z+h-.07,watt)


p = city_parts()                                    # both promenades
for i,s in enumerate(np.arange(WEST.längs(4.2,21.8),FREI+3.,1.75)):
    x, d, a = WEST.bei(float(s),.62)
    if i%3 == 1:
        laterne(p,x,d,float(tal(d)),watt=20. if i%2 else 0.)
    elif i%3 == 2:
        bank(p,x,d,float(tal(d)),a,i%4)
    if abs(float(s)-LÄNDE) > 1.6:
        x, d, _ = WEST.bei(float(s)+.8,1.02)
        baum(x,d,float(tal(d)),wuchs.uniform(1.15,1.5),wuchs.choice((LINDE,LINDE,WALNUSS)),1.12,18)
for i,s in enumerate(np.arange(OST.längs(-5.6,37.),KAI-1.,1.7)):
    x, d, a = OST.bei(float(s),-.42)
    if abs(d-28.) < 1.2:
        continue
    if i%3 == 0:
        laterne(p,x,d,float(tal(d)),watt=20. if i%2 else 0.)
    elif i%3 == 1:
        bank(p,x,d,float(tal(d)),a+pi,i%4)
    if hypot(x-KRAN[0],d-KRAN[1]) > 2.3 and i%2:
        x, d, _ = OST.bei(float(s)+.8,-.82)
        baum(x,d,float(tal(d)),wuchs.uniform(1.,1.3),LINDE,1.1,18)
for i,(u,v) in enumerate(((1.3,-1.1),(1.9,-.7),(1.35,.9),(2.,1.3),(1.6,1.9),(1.,-1.75))):                  # tables under parasols beside the crane
    x, d = KRAN[0]+.6*u, KRAN[1]+v
    if OST.nah(x,d)[0] < -.3:
        tisch(p,x,d,0.,i,3)
        schirm(p,x,d,.14,('Tuch rot','Tuch gelb','Tuch grün')[i%3])
garten = []                                         # a wine garden on the square beside the ramp of the bridge
for x,d in ((4.7,26.75),(5.75,26.6),(6.75,26.7),(4.5,25.6),(5.45,25.45),(6.4,25.6),(4.75,24.5),(5.7,24.3)):
    if WEST.nah(x,d)[0] > 1.05 and all(hypot(x-b[1],d-b[2]) > 1.5 for b in bauten):
        i = len(garten)
        tisch(p,x,d,0.,.5*i,3+i%2)
        schirm(p,x,d,.14,('Tuch rot','Tuch gelb','Tuch grün')[i%3],.46)
        garten.append((x,d))
print('GARTEN',garten,flush=True)
for x,d,h in ((5.2,27.1,1.3),(4.2,24.9,1.2)):
    baum(x,d,0.,h,LINDE,1.12,18)
laterne(p,5.2,26.05,0.,watt=24.)
p.draw('Uferpromenaden',0,0,0)
for s in np.arange(WEST.längs(4.,22.4),FREI+4.,.85):
    x, d, _ = WEST.bei(float(s)+wuchs.uniform(-.3,.3),wuchs.uniform(.7,1.7))
    leute.append((x,d,float(tal(d)),wuchs.choice((1,2,2,3))))
for s in np.arange(OST.längs(-5.4,34.),KAI,.95):
    x, d, _ = OST.bei(float(s)+wuchs.uniform(-.3,.3),-wuchs.uniform(.6,1.4))
    if hypot(x-KRAN[0],d-KRAN[1]) > 1.2 and abs(d-28.) > .9:
        leute.append((x,d,float(tal(d)),wuchs.choice((1,2,2,3))))
for linie,k,s0,s1 in ((WEST,1,WEST.längs(-1.4,60.),WEST.längs(3.6,25.4)),(OST,-1,OST.längs(-6.8,50.),OST.längs(-5.4,36.))):
    for s in np.arange(s0,s1,1.25):                 # rows of trees along the river above the bridge
        x, d, _ = linie.bei(float(s)+wuchs.uniform(-.2,.2),k*.75)
        baum(x,d,float(tal(d)),wuchs.uniform(.95,1.2)*(1. if d < 46. else .85),wuchs.choice((LINDE,LINDE,WALNUSS)),1.1,5,3)
gassen = []                                         # lamps in the lanes of the Mainviertel
for _ in range(4000):
    x, d = häuser.uniform(6.,22.), häuser.uniform(12.,26.)
    if len(gassen) < 5 and MAINVIERTEL(x,d) and WEST.nah(x,d)[0] > 3.6 and plan.fits(x,d,.34,.34) and all(hypot(x-a,d-b) > 3.4 for a,b in gassen):
        gassen.append((x,d))
        licht(x,d,.85,13.)
gepflanzt('Ufer')

group('16  •  Schlossberg')
frei = lambda x, d, r=0.: not (lambda u,v: -5.6-r < u < 11.8+r and -4.9-r < v < 4.3+r)(*((lambda a,b,c,e: ((c*a+e*b)/BURGMASS,(c*b-e*a)/BURGMASS))(x-BURG[0],d-BURG[1],cos(BURG[2]),sin(BURG[2]))))
for x0,x1,d0,d1,winkel,reife in ((6.6,14.6,27.8,33.,.2,.5),(15.4,24.4,27.,35.4,-.12,.7)):      # vines on the flank of the hill, their rows run straight up
    c, s_, b = cos(winkel), sin(winkel), .5
    for i in range(int((x1-x0)/b)):
        for k in range(int((d1-d0)/.56)):
            X, D = x0+i*b+s_*k*.56, d0+k*.56
            f = float(FUSS.nah(X,D)[0])
            if .75 < f and frei(X,D,.2) and plan.fits(X,D,.35,.5):
                z = float(burgberg(X,D))
                rebstock(X,D,z,pi/2-winkel,.58,(float(burgberg(X+.2*s_,D+.2))-float(burgberg(X-.2*s_,D-.2)))/.4,.21,reife+.12*sin(X+.7*D),22,-1.,0,HELL,False)
gepflanzt('Schlossberg • Reben',.2)
belegt = []


def wald(x0, x1, d0, d1, gilt, zahl, h0, h1, abstand=.5, n=5, tone=(WALD,LINDE,WALNUSS), massen=3):
    """Trees at random places that gilt allows, no two crowns inside each other."""
    stehen = 0
    for _ in range(zahl*30):
        if stehen >= zahl:
            return
        x, d = wuchs.uniform(x0,x1), wuchs.uniform(d0,d1)
        h = wuchs.uniform(h0,h1)
        if sicht(x,d,1.) and gilt(x,d) and all((x-a)**2+(d-b)**2 > (abstand*(h+g)*.5)**2 for a,b,g in belegt):
            belegt.append((x,d,h))
            baum(x,d,float(burgberg(x,d)),h,wuchs.choice(tone),1.15,n,massen)
            stehen += 1


hang = lambda x, d: float(FUSS.nah(x,d)[0])
rebfrei = lambda x, d: not (6.2 < x < 25. and 26.6 < d < 35.6 and x > 14.9 or 6.2 < x < 15.6 and d < 33.4)
wald(-1.,6.4,29.,60.,lambda x,d: hang(x,d) > .5 and frei(x,d,.35) and plan.fits(x,d,.5,.5),46,.9,1.4,.62,6)              # the steep side above the river
wald(4.,20.,31.,34.6,lambda x,d: hang(x,d) > .6 and frei(x,d,.3) and rebfrei(x,d),14,.7,1.,.6,6)
wald(19.,34.,30.,44.,lambda x,d: hang(x,d) > .6 and frei(x,d,.6) and rebfrei(x,d) and sin(.55*x+.8)*cos(.42*d) > -.25,46,.9,1.5,.6,6)
wald(13.,40.,44.,60.,lambda x,d: frei(x,d,.5) and not (21.6 < x < 28.4 and d < 52.2),150,1.1,1.7,.52,5,(WALD,WALD,LINDE,WALNUSS))
gepflanzt('Schlossberg')

p = city_parts()                                    # a walk up to the gate, a few houses on the saddle
AUFGANG = Linie([(12.6,26.2),(14.4,28.6),(15.2,31.4),(16.6,33.6),(19.6,34.9),(21.4,36.6),(20.4,38.8),(18.,39.8)])
for (x,d,a),(X,D,A) in zip(AUFGANG.weg(),AUFGANG.weg()[1:]):
    w = [(q-sin(b)*o,e+cos(b)*o,0.) for q,e,b in ((x,d,a),(X,D,A)) for o in (-.26,.26)]
    w = [(q,e,float(burgberg(q,e))+.035) for q,e,_ in w]
    p.face([w[0],w[2],w[3],w[1]],'Kies')
p.draw('Gravel',0,0,0)
p = city_parts()
for i,(x,d,a,w,l) in enumerate(((20.2,41.,.3,1.5,1.3),(22.6,40.2,-.2,1.7,1.4),(24.8,41.8,.4,1.5,1.3),(27.2,40.6,0.,1.8,1.4),(29.4,42.4,-.3,1.5,1.3),(26.,38.2,.2,1.4,1.2),(30.,38.8,.2,1.6,1.3))):
    haus(p,x,d,float(burgberg(x,d)),a,w,l,2,häuser.choice(FARBEN),('giebel','walm')[i%2],0,False,dach=('Ziegel rot','Ziegel braun')[i%2])
p.draw('Höfe am Sattel',0,0,0)

group('17  •  Käppele')
p = city_parts()
KÄPPELE = (24.4,50.4)
kz = float(burgberg(*KÄPPELE))+.05
q = Teil(p,*KÄPPELE,kz,-.1,1.12)                    # the pilgrims' church with its onion domes on a terrace
bastei(q,[(-2.1,-1.6),(2.1,-1.6),(2.1,1.6),(-2.1,1.6)],-.02,-2.4,.12,'Basteistein',.12)
q.face([(-2.1,-1.6,-.03),(2.1,-1.6,-.03),(2.1,1.6,-.03),(-2.1,1.6,-.03)],'Burghof')
rings(q,[rekt(.92,.55,-.1,0.,.35),rekt(.92,.55,1.3,0.,.35)],'Marienputz',caps=False)
walm(q,1.84,1.1,1.3,.55,'Schiefer',.08,0.,.35)
lathe(q,0.,.35,[(-.1,.62),(1.75,.62),(1.75,.68),(1.82,.68)],'Marienputz',8,pi/8,caps=False)
lathe(q,0.,.35,[(1.82,.72),(1.98,.74),(2.2,.66),(2.4,.44),(2.52,.24),(2.58,.17)],'Schiefer',16)
lathe(q,0.,.35,[(2.58,.13),(2.8,.13)],'Marienputz',8,caps=False)
lathe(q,0.,.35,[(2.8,.17),(2.88,.19),(2.98,.13),(3.06,.05),(3.3,.01)],'Schiefer',10)
q.vertical(0.,.35,3.26,3.4,.03,'Gold',n=6)
q.face([(-.42,-.62,-.1),(.42,-.62,-.1),(.42,-.62,1.35),(0.,-.62,1.75),(-.42,-.62,1.35)],'Marienputz')
q.block(0.,-.42,.62,.84,.38,1.44,'Marienputz')
arch(q,0.,-.634,0.,.26,.6,.13,'Rotsandstein',8)
arch(q,0.,-.644,0.,.19,.53,.1,'Holz',8)
arch(q,0.,-.634,.8,.2,.4,.1,'Fensterlicht',8)
for s in (-1,1):
    t = Teil(q,s*.66,-.42)
    rings(t,[rekt(.23,.23,-.1),rekt(.22,.22,1.85)],'Marienputz',caps=False)
    for z in (.95,1.78):
        rings(t,[rekt(.23,.23,z),rekt(.265,.265,z+.03),rekt(.265,.265,z+.06)],'Rotsandstein')
    for z in (.4,1.2):
        arch(t,0.,-.236,z,.14,.36,.07,'Werkstein',6)
        arch(t,0.,-.246,z+.02,.09,.31,.045,'Schatten',6)
    lathe(t,0.,0.,[(1.84,.26),(1.9,.29),(2.04,.31),(2.2,.27),(2.34,.16),(2.42,.1),(2.52,.09),(2.6,.11),(2.68,.07),(2.8,.02),(3.0,.008)],'Schiefer',12)
    t.vertical(0.,0.,2.95,3.08,.026,'Gold',n=6)
x0, d0 = q.ort(0.,-1.9)[:2]                         # the stair with its chapels climbs the slope in flights
stufen_ = Linie([(20.6,42.6),(21.6,44.2),(22.9,45.4),(23.4,46.8),(x0,d0)])
weg = stufen_.weg(0.,None,.2)
for i,((x,d,a),(X,D,A)) in enumerate(zip(weg,weg[1:])):
    z = float(burgberg(x,d))+(kz-.08-float(burgberg(x0,d0)))*float(weich(i/len(weg)))**2
    Teil(p,x,d,z-.5,a).block(0.,0.,.28,.215,.62,.6,'Werkstein' if i%2 else 'Deckstein')
for i,t in enumerate((.12,.34,.55,.76)):
    for s in (-1,1):
        x, d, a = stufen_.bei(t*stufen_.lang,s*.72)
        k = Teil(p,x,d,float(burgberg(x,d)),0.,.9)
        rings(k,[rekt(.22,.2,-.4),rekt(.22,.2,.5)],'Marienputz',caps=False)
        arch(k,0.,-.212,.08,.2,.34,.1,'Schatten',7)
        rings(k,[rekt(.27,.25,.49),rekt(.27,.25,.53),rekt(.18,.16,.66),rekt(.07,.06,.74),rekt(.08,.07,.8),rekt(.01,.01,.92)],'Schiefer')
p.draw('Käppele',0,0,0)
for u,v,w,watt in ((-1.2,-2.6,.6,18.),(1.4,-2.6,.6,18.)):
    x, d, z = q.ort(u,v,w)
    licht(x,d,z,watt,FLUT)

group('18  •  Residenz')
p = city_parts()
RESIDENZ = (-20.6,40.6,.62)
q = residenz = Teil(p,*RESIDENZ[:2],float(tal(40.6)),RESIDENZ[2],1.12)                         # its court opens towards the town
R = 'Residenzstein'


def palast(u0, u1, v0, v1, h, hoch, dach='Schiefer'):
    """A wing with two storeys of round windows, pilasters, a balustrade and a mansard roof."""
    u, v, w, l = (u0+u1)/2, (v0+v1)/2, u1-u0, v1-v0
    rings(q,[rekt(w/2,l/2,-.8,u,v),rekt(w/2,l/2,h,u,v)],R,caps=False)
    for z in (.62,h-.06):
        rings(q,[rekt(w/2+.005,l/2+.005,z-.04,u,v),rekt(w/2+.05,l/2+.05,z,u,v),rekt(w/2+.05,l/2+.05,z+.045,u,v),rekt(w/2+.005,l/2+.005,z+.05,u,v)],'Werkstein',caps=False)
    a, b = w/2, l/2
    k = min(a,b)
    rings(q,[rekt(a+.03,b+.03,h,u,v),rekt(a-.12*k,b-.12*k,h+.55*hoch,u,v),rekt(max(.03,a-.85*k),max(.03,b-.85*k),h+hoch,u,v)],dach)
    for f,lang,aus in seiten(q,w,l,u,v):
        if not zugewandt(f):
            continue
        n = max(1,round(lang/.42))
        for i in range(n):
            x = (i-(n-1)/2)*lang/n
            arch(f,x,-aus-.012,.1,.2,.4,.1,'Werkstein',6)
            arch(f,x,-aus-.022,.12,.13,.36,.065,wurf.choice(SCHEIBEN),6)
            fenster(f,x,-aus,.76,.13,.34,'Werkstein')
            f.block(x+.5*lang/n,-aus-.012,h/2,.05,.03,h-.1,'Werkstein')


palast(-4.3,4.3,0.,1.25,1.42,.7)
palast(-4.3,-2.2,-1.9,.02,1.36,.66)
palast(2.2,4.3,-1.9,.02,1.36,.66)
for s in (-1,1):                                    # raised pavilions in the middle of both sides
    lathe(q,s*4.3,.62,[(-.8,.62),(1.62,.62),(1.62,.68),(1.68,.68)],R,8,pi/8,caps=False)
    lathe(q,s*4.3,.62,[(1.68,.7),(2.05,.58),(2.3,.3),(2.36,.05)],'Schiefer',8,pi/8)
g = Teil(q,0.,-.02)                                 # the centre of the court with its gable
rings(g,[rekt(.95,.1,-.8),rekt(.95,.1,1.75)],R,caps=False)
polygon(g,[(-1.,1.75),(1.,1.75),(.6,1.98),(0.,2.14),(-.6,1.98)],-.12,.16,'Werkstein')
rings(g,[rekt(.9,.6,1.74,0.,.62),rekt(.7,.45,2.3,0.,.62),rekt(.4,.06,2.52,0.,.62)],'Schiefer')
for i in range(3):
    arch(g,(i-1)*.52,-.115,.02,.32,.56,.16,'Dunkel' if i == 1 else 'Schaufenster',7)
    arch(g,(i-1)*.52,-.115,.78,.26,.66,.13,'Fensterlicht',7)
lathe(q,0.,-2.3,[(-.2,.42),(.1,.42),(.1,.36)],'Werkstein',14)       # the fountain on the square
lathe(q,0.,-2.3,[(.0,.14),(.34,.12),(.36,.2),(.4,.2),(.42,.07),(.8,.06),(.86,.02)],'Heiligenstein',8)
p.draw('Residenz',0,0,0)
p = city_parts()
p.face([residenz.ort(u,v,.012) for u,v in ((-4.6,-4.4),(4.6,-4.4),(4.6,0.),(-4.6,0.))],'Pflaster')
p.draw('Road bed',0,0,0)
for u,v,watt in ((0.,-1.4,26.),(-3.2,-3.,18.),(3.2,-3.,18.)):
    licht(*residenz.ort(u,v,.8),watt,FLUT)
platz, würfel = [(0.,-2.3)], Random(77)             # people on its square
while len(platz) < 17:
    u, v = würfel.uniform(-4.3,4.3), würfel.uniform(-4.3,-2.1)
    if all(hypot(u-a,v-b) > .72 for a,b in platz):
        platz.append((u,v))
        leute.append((*residenz.ort(u,v,.012),würfel.choice((1,2,2,3))))
p = city_parts()
for u,v in ((-3.9,-4.),(-1.6,-3.6),(1.6,-3.6),(3.9,-4.)):
    laterne(p,*residenz.ort(u,v,.012),.8)
p.draw('Residenzplatz',0,0,0)
for u in np.arange(-6.6,7.,.8):                     # the court garden behind it
    for v in (1.9,2.7,3.5):
        x, d, z = residenz.ort(float(u),v,0.)
        if sicht(x,d,1.):
            (kegel(x,d,z,.62,.17) if v < 3. else baum(x,d,z,1.05,LINDE,1.1,5,3))
gepflanzt('Hofgarten')

# --- Boats ------------------------------------------------------------------------------------------------------------
group('08  •  Schiffe')
FAHRT = []                                          # boats under way, for their wakes


def rumpf(q, L, W, bord, farbe, streif, m='Holz', heck=.72, tief=.05):
    """A hull with its bow towards +u and the waterline at w = 0. bord is the height of the rail aft, amidships and at the bow."""
    breit = lambda t: (1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-(1-heck)*((-.1-t)/.4)**2
    höhe = lambda t: bord[1]+(bord[2]-bord[1])*max(0.,t/.5)**2+(bord[0]-bord[1])*max(0.,(-.1-t)/.4)**2
    spant = []
    for t in (-.5,-.46,-.36,-.2,-.02,.16,.3,.4,.465,.505):
        b, h = max(.012,breit(t))*W/2, höhe(t)
        spant.append([(t*L*g,b*k,w) for g,k,w in ((.93,.7,-.12),(.965,.9,.035),(.985,.98,.6*h),(1.,1.03,.6*h+.04),(1.,1.,h))])
    for s in (-1,1):
        for a,b in zip(spant,spant[1:]):
            for j,ton in enumerate(('Dunkel',farbe,streif,farbe)):
                f = [(a[j][0],s*a[j][1],a[j][2]),(b[j][0],s*b[j][1],b[j][2]),(b[j+1][0],s*b[j+1][1],b[j+1][2]),(a[j+1][0],s*a[j+1][1],a[j+1][2])]
                q.face(f if s < 0 else f[::-1],ton)
    a = spant[0]
    for j,ton in enumerate(('Dunkel',farbe,streif,farbe)):
        q.face([(a[j][0],a[j][1],a[j][2]),(a[j][0],-a[j][1],a[j][2]),(a[j+1][0],-a[j+1][1],a[j+1][2]),(a[j+1][0],a[j+1][1],a[j+1][2])],ton)
    for a,b in zip(spant,spant[1:]):
        q.face([(a[4][0],-a[4][1],a[4][2]-tief),(b[4][0],-b[4][1],b[4][2]-tief),(b[4][0],b[4][1],b[4][2]-tief),(a[4][0],a[4][1],a[4][2]-tief)],m)


def fahrt(x, d, a, L, W, kraft):
    """A boat under way: its wake follows the bow."""
    FAHRT.append((x+L/2*cos(a),d+L/2*sin(a),a,L,W/2,kraft))


def ausflugsschiff(p, x, d, a, L=3.8, W=.95):
    """The excursion boat: a flat white hull, a long glass saloon and benches on the roof."""
    q = Teil(p,x,d,PEGEL+float(tal(d)),a)
    rumpf(q,L,W,(.3,.27,.42),'Lack weiß','Lack blau',heck=.86)
    form = lambda k, z: [(u*L,k*v*W,z) for u,v in ((-.3,-.41),(.2,-.41),(.31,-.28),(.355,0.),(.31,.28),(.2,.41),(-.3,.41))]
    rings(q,[form(1.,.2),form(1.,.32)],'Lack weiß',caps=False)
    rings(q,[form(.99,.32),form(.94,.56)],'Schaufenster')
    rings(q,[form(1.,.56),form(1.02,.59),form(1.,.62)],'Lack weiß')
    for i in range(10):
        u = (-.29+.056*i)*L
        for s in (-1,1):
            q.tube((u,s*.413*W,.32),(u,s*.392*W,.57),.011,'Lack weiß',n=4)
    for s in (-1,1):                                # the open upper deck
        q.tube((-.3*L,s*.38*W,.84),(.17*L,s*.38*W,.84),.011,'Stahl',n=4)
        for i in range(9):
            q.vertical((-.3+.0588*i)*L,s*.38*W,.6,.84,.009,'Stahl',n=4)
    for i in range(6):
        u = (-.26+.062*i)*L
        for s in (-1,1):
            q.block(u,s*.19*W,.7,.07,.28*W,.03,'Holz')
            if (i*3+s)%4:
                sitzt(q,u,s*(.12+.11*(i%2))*W,.71,wurf.choice(KLEIDER),.34)
    q.block(.235*L,0,.72,.32,.36,.2,'Lack weiß')
    q.block(.235*L+.02,0,.76,.32,.38,.09,'smoke')
    q.vertical(-.495*L,0,.25,.75,.012,'Lack weiß',n=4)
    x, d, z = q.ort(-.495*L,0.,.76)
    tricolour('Fahne am Heck',x,d,z,.34,('2b2a2d','c5362a','efc452'),a+pi*.92)


def frachter(p, x, d, a, L=6., W=1.02):
    """A river barge with gravel in its hold."""
    fahrt(x,d,a,L,W,.62)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.24,.17,.3),'3c4c5c','Lack weiß','Lack grün',.88,.03)
    for s in (-1,1):
        q.block(-.02*L,s*.38*W,.23,.6*L,.04,.16,'Lack grün')
    for u in (-.32,.28):
        q.block(u*L,0.,.23,.04,.8*W,.16,'Lack grün')
    for i,(u,r) in enumerate(((-.235,.36),(-.09,.38),(.05,.37),(.19,.36))):
        rings(q,[[(u*L+k*r*1.15*cos(tau*j/12),k*r*.98*sin(tau*j/12),z) for j in range(12)] for k,z in ((1.,.16),(.62,.31),(.08,.4))],'Kies')
    q.block(-.395*L,0,.34,.62,.7,.34,'Lack weiß')
    q.block(-.385*L,0,.62,.4,.54,.26,'Lack weiß')
    q.block(-.385*L,0,.65,.42,.56,.12,'smoke')
    q.block(-.385*L,0,.77,.5,.64,.03,'Lack weiß')
    for s in (-1,1):
        for i in range(3):
            q.block(-.395*L-.2+.2*i,s*.352,.36,.1,.012,.1,'Fensterlicht')
    q.vertical(-.385*L,0,.78,1.12,.012,'Stahl',n=4)
    q.vertical(.42*L,0,.2,.62,.014,'Stahl',n=4)


def achter(p, x, d, a, L=3.7, männer=8):
    """A rowing boat in the middle of its stroke, with its cox."""
    fahrt(x,d,a,L,.22,.42)
    q = Teil(p,x,d,PEGEL,a)
    n = 14
    b = lambda t: .12*(1-abs(2*t-1)**2.6)+.004
    ps = [(-L/2+L*i/n,b(i/n)) for i in range(n+1)]
    for (u,r),(v,s) in zip(ps,ps[1:]):
        for t in (-1,1):
            w = [(u,t*r*.6,-.05),(v,t*s*.6,-.05),(v,t*s,.075),(u,t*r,.075)]
            q.face(w if t < 0 else w[::-1],'Holz hell')
        q.face([(u,-r,.075),(v,-s,.075),(v,s,.075),(u,r,.075)],'Dunkel' if .16 < (u/L+.5) < .86 else 'Lack weiß')
    for i in range(männer):                         # they face the stern and lean back together
        u, t = (.3-.62*i/männer)*L, 1 if i%2 else -1
        q.tube((u,0,.1),(u+.075,0,.28),.045,'Lack weiß',.052,6)
        q.vertical(u+.085,0,.28,.38,.03,'Haut',.036,n=6)
        q.vertical(u+.088,0,.35,.4,.04,wurf.choice(HAAR),.024,n=6)
        q.tube((u+.05,t*.03,.25),(u-.07,t*.1,.2),.014,'Haut',n=4)
        q.tube((u-.07,t*.07,.2),(u+.09,t*.98,.045),.01,'Lack weiß',n=4)
        q.block(u+.1,t*1.03,.035,.075,.17,.018,'Lack rot')
    q.tube((-.365*L,0,.09),(-.365*L,0,.25),.045,'Tuch blau',.05,6)
    q.vertical(-.365*L,0,.25,.35,.03,'Haut',.036,n=6)


def ruderboot(p, x, d, a, m, gäste=0):
    if gäste:
        fahrt(x,d,a,1.1,.38,.34)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,1.1,.38,(.17,.14,.2),m,'Lack weiß','Holz',.7,.09)
    for u in (-.3,.02,.28):
        q.block(u,0,.12,.1,.32,.025,'Holz hell')
    if gäste:
        sitzt(q,.02,0.,.12,wurf.choice(KLEIDER),.34)
        for s in (-1,1):
            q.tube((-.06,s*.12,.27),(.02,s*.62,.04),.011,'Holz',n=4)
            q.block(.03,s*.68,.03,.05,.13,.014,'Holz')
    if gäste > 1:
        sitzt(q,-.32,0.,.12,wurf.choice(KLEIDER),.34)


p = city_parts()
frachter(p,2.7,12.6,radians(-47.))
x, d, a = 10.4,9.3,radians(158.)
fahrt(x,d,a,3.8,.95,.7)
ausflugsschiff(p,x,d,a)
achter(p,-1.1,20.4,radians(-83.))
ruderboot(p,5.1,8.2,2.4,'Lack grün',2)
ruderboot(p,15.6,5.9,2.7,'Lack rot',2)
for i,o in enumerate((-1.45,-.75,-.05,.65)):        # hire boats at the landing stage
    x, d, a = WEST.bei(LÄNDE+o,-1.12)
    ruderboot(p,x,d,a-pi/2+wuchs.uniform(-.08,.08),('Lack rot','Lack blau','Lack weiß','Lack grün')[i])
p.draw('Schiffe',0,0,0)

# --- The town of the kit and the valley behind it ---------------------------------------------------------------------
group('30  •  Stadt und Maintal')
stadt = bd.City('Würzburg',1134,near=27.,start=9.,far=100.,top=HORIZONT,level=-.02,turn=.3,shrink=.42,cell=(8.4,7.),storey=.42,pitch=.33,street=.44,haze=(.04,.46),paint=60.)
for a_ in ((*dom.ort(-.2,0.)[:2],8.6,3.4,-.58),(*residenz.ort(0.,-1.)[:2],10.6,7.4,RESIDENZ[2])):
    stadt.reserve(*a_)
stadt.put(bd.church(5.,2,wall='Domputz',trim='Rotsandstein',roof='Ziegel rot',cap='slate',head='onion',crossing='dome',slim=.95),-22.6,28.6,-.95,flood=.3)          # Stift Haug
haug = stadt.plots.plots[-1]
for x,d,h,a,kopf in ((-13.5,56.,3.1,.6,'onion'),(-24.,58.,3.,.9,'spire'),(-9.6,74.,2.3,.7,'spire'),(-20.5,84.,2.1,.5,'needle'),(-2.6,88.5,1.7,.8,'spire'),(6.4,79.,2.1,-.7,'spire')):
    stadt.put(bd.church(h,1,wall='cream',roof='redtile',cap='slate',head=kopf),x,d,a,flood=.2)


def baugrund(x, d):
    if OST.nah(x,d)[0] < -1.4 and KAMM.nah(x,d)[0] > 10. and GLEIS.nah(x,d)[0] < -1.5:
        return d > 34.5 or x < -17.6-.12*d
    return d > 64. and WEST.nah(x,d)[0] > 1.4 and FUSS.nah(x,d)[0] < -.8


land = Random(5)
aue = bd._matter('8c9a5a',stadt.haze,stadt.sky,grain=1.2)                               # the meadows on both banks up the river, as hazy as the town beside them
for name,d0,d1 in (('Bank',44.4,60.4),('Valley • Aue',59.6,104.)):
    gelände(name,np.arange(-30.,24.,.6),np.arange(d0,d1,.6),lambda x,d: tal(d)-.025,lambda x,d: ((OST.nah(x,d)[0] < .3)&(OST.nah(x,d)[0] > -7.)|(WEST.nah(x,d)[0] > -.3)&(WEST.nah(x,d)[0] < 9.)&(FUSS.nah(x,d)[0] < 1.)&(d > 59.))&sicht(x,d,3.),aue,saum=[(OST,-.05,-1)])
for linie,k,s0,s1 in ((OST,-1,OST.längs(6.,104.),OST.längs(-6.8,50.)),(WEST,1,WEST.längs(11.,104.),WEST.längs(-1.4,61.))):                             # trees along them
    for s in np.arange(s0,s1,1.15):
        x, d, _ = linie.bei(float(s)+land.uniform(-.4,.4),k*land.uniform(.5,.95))
        stadt.tree(x,d,stadt.size(d)*land.uniform(.34,.52))
funke = stadt.spark
stadt.spark = lambda x, d, *hoch: funke(x,d,*hoch) if baugrund(x,d) else None
stadt.fill(kinds=lambda x,d: 'old' if d < 44. else 'quarter' if d < 58. else 'villas' if d < 68. else land.choice(('villas','field','field','copse')) if d < 78. else land.choices(('field','copse','village'),(6,3,2))[0],
           where=baugrund,fit=True,roofs=('b0583f','9a5641','ab6248','8a4c3a','c0694a'),crops=('8a9a54','b8b05a','a9a85a','6f8a4c','c9b85e'),lamps=4)
allee, (hu,hv,hw,hl,hc,hs) = [], haug               # trees and walkers between the town and Stift Haug, on the way to the Residence
for x,d in ((x,d) for d in np.arange(24.,34.,.28) for x in np.arange(-21.8,-18.4,.16)):
    neben = max(abs(hc*(x-hu)+hs*(d-hv))-hw,abs(hc*(d-hv)-hs*(x-hu))-hl)
    if neben > -.1 and x < -18.9 and plan.fits(x,d,.5,.5) and all(hypot(x-a,d-b) > .94 for a,b in allee):
        allee.append((float(x),float(d)))
        if len(allee)%3:
            baum(*allee[-1],float(tal(d)),land.uniform(.8,1.),land.choice((LINDE,LINDE,WALNUSS)),1.08,9,3)
        else:
            leute.append((*allee[-1],float(tal(d)),land.choice((2,3))))
gepflanzt('Allee')
print('ALLEE',len(allee),flush=True)
gau = bd.hills('Ochsenfurter Gau',[(-40,1.),(-24,1.12),(-15,.92),(-8,1.02),(-2,.84),(4,.92),(10,.84),(18,1.),(26,.94),(40,1.)],d=214.,foot=HORIZONT-.001,haze=.62,sky=.2,seed=4,detail=.5,woods=('8f9a5e','c2b478'),canopy=0.)
katz = bd.hills('Randersackerer Höhe',[(-40,1.7),(-26,1.55),(-18,1.3),(-11,1.),(-6.5,.62),(-2,.26),(2,.1),(6,.35),(10,1.1),(18,1.5),(40,1.4)],d=172.,foot=HORIZONT+.002,haze=.44,sky=.13,seed=9,detail=.5,woods=('5c7450','a3a35c'))
heid = bd.hills('Heidingsfelder Höhe',[(-40,-1.),(-9,-.8),(-5,-.3),(-2.6,.24),(0,.42),(3,.62),(8,1.2),(14,1.7),(40,1.8)],d=150.,foot=HORIZONT+.004,haze=.33,sky=.1,seed=12,detail=.5)
bd.hills('Abtsleite',[(-40,2.4),(-27,2.2),(-21,1.9),(-15,1.35),(-9.5,.55),(-5.5,-.1),(0,-.6),(40,-.8)],d=128.,foot=HORIZONT+.007,haze=.24,sky=.08,seed=6,detail=.55)
bd.hills('Nikolausberg',[(-40,-.8),(2,-.5),(5,.2),(8,1.),(12,2.2),(16,2.7),(20,2.6),(27,2.2),(40,2.)],d=118.,foot=HORIZONT+.012,haze=.16,sky=.05,seed=7,detail=.5,canopy=.12)
for i,(u,h) in enumerate(((-13.2,1.75),(-11.4,1.6),(-9.9,1.7),(-5.3,1.5),(-4.1,1.62),(12.8,1.6),(-21.5,1.7),(-19.8,1.6))):                                # wind turbines on the plateau
    x, d, z = gau.crest(u)
    bd.put(bd.turbine(h/linse.scale(d),angle=.3+.7*i),f'Windrad {i+1}',x,d,z-.12,0.,haze=.52,paint=True,sky=.18)
TALBRÜCKE = 76.                                     # the motorway crosses the valley on tall piers
x0, z0 = linse.at(-7.4,.4165,TALBRÜCKE)
x1, z1 = linse.at(3.2,.4145,TALBRÜCKE)
p = city_parts()
for i in range(11):
    t = i/10
    x, z = x0+(x1-x0)*t, z0+(z1-z0)*t
    tief = float(tal(TALBRÜCKE))-1.
    p.block(x,TALBRÜCKE,(z+tief)/2-.03,.13,.2,z-tief-.06,'ddd8cc')
p.add([(x,TALBRÜCKE+v,z+w) for x,z in ((x0-1.5,z0-.02),(x1+1.5,z1+.02)) for v,w in ((-.22,-.07),(.22,-.07),(.22,.05),(-.22,.05))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'ddd8cc')
bd.put(p,'Autobahnbrücke',0.,0.,0.,0.,haze=.3,paint=True,sky=.1)

# --- The river, drawn last because the boats leave their wakes on it ---------------------------------------------------
group('09  •  Main')


def gischt(x, d):
    """Where the wakes foam, and a little white round the piers of the bridge."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kraft in FAHRT:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        nach = np.maximum(e-L,0.)
        bug = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        heck = .9*np.exp(-(t/(.7*b+.05*nach))**2)*np.exp(-nach/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bug,heck))
    for i in range(1,BÖGEN):
        u = BRÜCKE[0]+(i-BÖGEN/2)*LANG/BÖGEN
        f = np.maximum(f,.5*np.exp(-((x-u)/.34)**2)*np.exp(-np.abs(d-BRÜCKE[1]+BREIT+.5)/.7))
    return f


def fluss():
    ob = gelände('Main',np.arange(-46.,46.,.4),np.arange(-22.,104.,.4),lambda x,d: PEGEL+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)+tal(d),
                 lambda x,d: (OST.nah(x,d)[0] > -.55)&(WEST.nah(x,d)[0] < .7+1.2*(WEST.nah(x,d)[1] > FREI))&sicht(x,d,4.),'Fjord')
    n = len(ob.data.vertices)
    co = np.empty(3*n,np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)
    x, d = C*co[:,0]-S*co[:,1], S*co[:,0]+C*co[:,1]
    rand = np.minimum(np.maximum(0.,OST.nah(x,d)[0]),np.maximum(0.,-WEST.nah(x,d)[0]))
    u = x*np.array([linse.scale(float(e),PEGEL) for e in d])
    sonne = {name: np.exp(-((u-s)/(.5+.05*np.maximum(0.,60.-d)))**2)*weich(rand/1.6) for name,s in (('Abendglanz',sunset),('Morgenglanz',sunrise))}
    for name,w in dict(Gischt=gischt(x,d),Seicht=np.exp(-rand/.8),**sonne).items():
        ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


w = bd._Graph(material('Fjord'))
rampe = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('3b625c'),color('74a08e')
w.bs.inputs['Roughness'].default_value = .12
merk = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
korn = w.noise(3.2,2.6)
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',merk('Seicht'),.5),w.bs.inputs['Base Color'].links[0].from_socket,color('a3a982')))
glanz = w.math('ADD',w.math('MULTIPLY',merk('Abendglanz'),w.daily(dict(day=0.,evening=1.05,dusk=.16,night=0.,dawn=0.))),w.math('MULTIPLY',merk('Morgenglanz'),w.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.75))))
w.set(w.bs.inputs['Emission Strength'],w.math('MULTIPLY',glanz,w.node('MapRange',w.noise(1.,4.,(1.7,5.4,1.)),.5,.68).outputs[0]))
w.bs.inputs['Emission Color'].default_value = color('ffcf96')
weiß = w.math('MULTIPLY_ADD',merk('Gischt'),1.35,w.math('SUBTRACT',w.node('MapRange',korn,.3,.62).outputs[0],.95))
weiß = w.math('MINIMUM',w.math('DIVIDE',weiß,.36,clamp=True),w.math('MULTIPLY',merk('Gischt'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',weiß,w.bs.outputs[0],w.node('BsdfDiffuse',color('e4efec')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
fluss()
for (x,d,z),watt,*ton in lampen:
    licht_ = lamp('Laterne',xyz(x,d,z),watt,.12,*(ton or ('ffbe78',)))
    licht_.visible_glossy = not ton                 # the river shows the lanterns, not the floodlights
strollers('Spaziergänger • Brücke',6,[q for q in leute if q[2] > .3],KLEIDER,.3)
strollers('Spaziergänger',7,[q for q in leute if q[2] <= .3],KLEIDER,.32)
