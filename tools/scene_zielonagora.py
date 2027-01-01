"""Zielona Góra. The Palm House on the vineyard hill during the grape harvest festival, seen from the south.

The camera looks along a bearing of 0 degrees, north: x points east, d north. In their true order from left to right stand the observatory tower
on its wooded hill (297 degrees), the town hall (338), the cathedral of Saint Hedwig (342) and, near, the Palm House (20). The Odra crosses the
plain behind everything. The evening sun belongs in the west, on the left.

Moved to fit the frame: the directions are squeezed to about half, the observatory hill comes in from the left, the speedway stadium from the right.
The parade of the festival walks through the vineyard instead of the streets, and the fair stands at the foot of the old town.
Things near the viewer are drawn larger than the town, as if one stood on a ladder among the vines: osoba(d) is the height of a person.
The half-timbered church stands at the near corner of the market and the brick tower of the wall behind the town hall, so that a phone shows both;
in the town they probably lie the other way round, north and south of the market. All shapes, colours and proportions come from memory.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

MIRA, POCHYL = 5.6, radians(14.)
aim_camera(xyz(0.,-focus*cos(POCHYL),MIRA+focus*sin(POCHYL)),14.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,MIRA))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import lathe, polygon, rings, strollers

los, wolne, lens = Random(1222), Plots(), bd.Lens()     # the town got its rights about 1222
HORYZONT = .414                                         # the end of the plain, from the top of the frame


def osoba(d):
    """Height of a grown person at depth d."""
    return .62-.0232*(d+8.) if d < -8. else max(.3,.62-.021*(d+8.))


def skala(d):
    """Metres of the scene for one real metre among the vines and at the fair."""
    return osoba(d)/1.72


# --- Materials -------------------------------------------------------------------------------------------------------


def pasmo(g, wartosc, dol, gora, ile=1.):
    return g.node('MapRange',wartosc,dol,gora,0.,ile).outputs[0]


def tynk(nazwa, ton, cien, plamy=.3):
    """Plaster with faint clouds and streaks of rain."""
    g = bd._Graph(surface(nazwa,ton,.88,texture=(cien,(1.7,1.7,2.2),.008)))
    baza = g.bs.inputs['Base Color']
    out = g.blend(pasmo(g,g.noise(1.,4.,(3.4,3.4,.5)),.56,.8,plamy),baza.links[0].from_socket,color('9a8672'))
    g.set(baza,out)
    return nazwa


def swiecace(nazwa, ton, zgaszone=None, **moc):
    """A surface that shines by itself, with a strength for each time of day. zgaszone is its colour without the light."""
    mat = surface(nazwa,ton,.6 if zgaszone is None else .28,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if zgaszone:
        bs.inputs['Base Color'].default_value = color(zgaszone)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',moc[m],f)


def plotno(nazwa, jasne, ciemne, blask=.3):
    """Cloth. After dark the awnings let the lamplight below them through."""
    g = bd._Graph(surface(nazwa,jasne,.9,texture=(ciemne,(1.7,1.7,.8),.01)))
    if blask:
        g.set(g.bs.inputs['Emission Color'],g.blend(.6,g.bs.inputs['Base Color'].links[0].from_socket,color('ff9f4c'),'MULTIPLY'))
        g.set(g.bs.inputs['Emission Strength'],g.daily({m: blask*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.1,.28,.8,1.))}))


for ton,b,c in (('żółty','f0cd72','cfa24e'), ('róż','e9a996','c98470'), ('zieleń','aecb9c','86a878'), ('błękit','aecbdc','86a9be'), ('krem','f2e4c6','d4bf98'), ('biały','f8f3e8','ddd2c0'),
                ('ochra','dfa75e','b98242'), ('morela','f0bd8c','cf9563'), ('szary','d3cec2','aea696')):
    tynk('Tynk '+ton,b,c)
for nazwa,ton,cien in (('Dachówka','c4573a','8b3524'), ('Dachówka stara','a14c38','6d2f24'), ('Dachówka jasna','d2694a','98412f'), ('Dachówka brąz','8d5342','5e3329')):
    city_pantiles(nazwa,ton,cien)
for nazwa,ton,cien,rzad in (('Cegła','b35c42','86402f',.1), ('Cegła gotycka','ae5a43','7f3d2f',.13), ('Cegła fabryczna','a4523c','78382b',.14)):
    city_bond(surface(nazwa,ton,.86,texture=(cien,(1.3,1.3,1.8),.012)),course=rzad)
for nazwa,ton,cien in (('Kamień','bcae97','8f826e'), ('Kamień jasny','d9cdb8','b3a58c'), ('Płyty','cbbfa9','a89b85'), ('Ziemia szklarni','6c4e36','4c3626')):
    surface(nazwa,ton,.86,texture=(cien,(2.2,2.4,2.8),.014))
for nazwa,ton,cien in (('Drewno','99693f','684427'), ('Drewno jasne','c49a63','966e42'), ('Drewno stare','7d6650','564433'), ('Klepka','b57a45','7f4f2a'), ('Klepka ciemna','98613a','6a4023'), ('Pień','6b5646','46382c'), ('Pień palmy','8f7454','5f4a35'),
                       ('Skóra rzemień','6d452c','4a2e1e'), ('Wiklina','c39a5c','8d6a39'), ('Słoma','dfc27a','b7964d'), ('Belka','3f2f28','2a1f1b')):
    surface(nazwa,ton,.8,texture=(cien,(5.,5.,1.2),.01))
surface('Stal biała','f3f4ef',.4,.05)
surface('Żelazo','33363a',.45,.4)
surface('Miedź','6fae98',.5,.35,('457f70',(2.2,2.2,.8),.01))
surface('Łupek','4a5260',.5,.2,('343a46',(3.,3.,2.),.01))
surface('Złoto','e8b645',.3,.7)
surface('Brąz','a9713d',.34,.72,('6b4524',(5.,5.,5.),.006))
surface('Mrok','2e2a28',.9)
surface('Wnętrze','4a3728',.9)
surface('Rama','f7f3e9',.5)
surface('Skóra','dca27c',.6)
surface('Skóra ogorzała','c48a63',.6)
for nazwa,b,c in (('wino','8c2f3c','6b222d'), ('czerwień','c93f31','a02e24'), ('złoto','ecb23f','cb8f2c'), ('zieleń','4f8a4a','3a6a37'), ('krem','f7efdb','e2d4b5'), ('granat','33507f','253c61'), ('błękit','7fb0cf','5d8fb0'), ('róż','dd8a92','bd6a74'), ('fiolet','77508c','583a69'), ('brąz','7d5638','5c3e28')):
    plotno('Strój '+nazwa,b,c,0.)
    if nazwa in ('wino','czerwień','złoto','zieleń','krem','błękit'):
        plotno('Płótno '+nazwa,b,c)
swiecace('Okno','ffbd6c','4d5a66',day=0.,evening=.1,dusk=1.,night=1.4,dawn=.28)
swiecace('Szyba','ffc680','5d6d78',day=0.,evening=.03,dusk=.28,night=.36,dawn=.08)
swiecace('Żarówka','ffce7a','ffe7b8',day=.35,evening=1.5,dusk=6.5,night=8.,dawn=2.)
swiecace('Zegar','fff0c8','f6efdc',day=0.,evening=.15,dusk=1.1,night=1.5,dawn=.4)
for i,(b,c) in enumerate((('e23b34','b22622'), ('f2b632','cc8f1d'), ('3f8fd0','2b6ba6'), ('5fb35a','3f8a3d'), ('f07fa6','cb5b83'), ('f4f1ea','d8d2c6'), ('8a58b0','673d89'))):
    surface('Balon %d'%i,b,.22,texture=(c,(.6,.6,.6),.0))
lampy = []                                             # (name, place, power, radius, colour) of the lamps

# The panes of the Palm House. The front ones are clear, the back is milky and glows green and gold after dark.
szklo = bd._Graph(material('Low iron glass'))
szklo.bs.inputs['Base Color'].default_value = color('9ed1d2')
szklo.bs.inputs['Roughness'].default_value = .119
# Cycles mixes the bright sky with the palms in linear light. The model puts
# a .167 film over the finished colours. Match the daylight through the roof
# without dulling the green and gold glow of the rear panes after dark.
szklo.set(szklo.nt.nodes['Mix Shader'].inputs[0],szklo.daily(
    dict(day=.081, evening=.092, night=.149, dawn=.119, dusk=.134)))


def mleczne(nazwa, dol, gora, noc_dol, noc_gora, z0, z1, moc):
    """Milky glass: a cloudy wash between two colours, and its glow at night."""
    g = bd._Graph(surface(nazwa,gora,.24,.1))
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    t = g.math('ADD',pasmo(g,z,z0,z1),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(.9,3.),.5),.7),clamp=True)
    g.set(g.bs.inputs['Base Color'],g.blend(t,color(dol),color(gora)))
    g.set(g.bs.inputs['Emission Color'],g.blend(t,color(noc_dol),color(noc_gora)))
    g.set(g.bs.inputs['Emission Strength'],g.daily({m: moc*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.1,.2,.8,1.))}))


mleczne('Szkło mleczne','8fb7a0','cfe4e2','ffc65a','a8d06a',2.7,8.,.95)


# --- Geometry --------------------------------------------------------------------------------------------------------


class Uklad(city_parts):
    """Local axes inside another mesh: u to the right or forward, v away or to the left, w up. k is its scale."""
    def __init__(self, w, x=0., d=0., z=0., obrot=0., k=1.):
        super().__init__()
        self.baza, self.at, self.k = w, (x,d,z), k
        self.kat, self.skala = obrot+getattr(w,'kat',0.), k*getattr(w,'skala',1.)
        self.c, self.s = cos(obrot)*k, sin(obrot)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.baza.punkt(*p) if isinstance(self.baza,Uklad) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.baza.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def korzen(q):
    while isinstance(q,Uklad):
        q = q.baza
    return q


def gladkie(q, od, ile):
    """Note that these faces of a batch belong to a round form."""
    korzen(q).__dict__.setdefault('oble',[]).append((od,od+ile))


def gotowe(q, nazwa):
    """Hand a finished batch to Blender. Only the forms that were noted as round get round shading."""
    ob = q.draw(nazwa,0,0,0)
    if ob and getattr(q,'oble',None):
        gladko = np.zeros(len(ob.data.polygons),bool)
        for a,e in q.oble:
            gladko[a:e] = True
        ob.data.polygons.foreach_set('use_smooth',gladko.tolist())
    return ob


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def czlon(q, droga, promienie, m, n=6, konce=True):
    """A limb or a body round a path. promienie holds the half width across it and its half height."""
    P = np.array(droga,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in promienie],float)
    T = unit(np.gradient(P,axis=0))
    bok = np.array((0.,1.,0.)) if abs(unit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = unit(bok-(T@bok)[:,None]*T)
    B, a, k = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if konce:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    od = len(korzen(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    gladkie(q,od,(k-1)*n)


def toczone(q, u, v, profil, m, n=8, rot=0., **jak):
    """A turned form with round shading."""
    od = len(korzen(q).fs)
    lathe(q,u,v,profil,m,n,rot,**jak)
    gladkie(q,od,(len(profil)-1)*n)


def kula(q, c, r, m, n=8, h=None):
    """A ball round c, or an egg h high."""
    h = h or r
    toczone(q,c[0],c[1],[(c[2]-h,.12*r),(c[2]-.72*h,.7*r),(c[2]-.1*h,r),(c[2]+.5*h,.84*r),(c[2]+.86*h,.5*r),(c[2]+h,.1*r)],m,n)


def belka(q, a, b, l, h, m):
    """A straight beam from a to b, l wide and h high."""
    a, b = np.array(a,float), np.array(b,float)
    t = unit(b-a)
    bok = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = unit(bok-(t@bok)*t)
    B = np.cross(t,A)
    q.add([tuple((p+A*i*l/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))],
          [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def tafla(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def boki(q, w, l):
    """The four sides of a house w wide and l deep, each with its own axes: front, right, back and left."""
    return [(Uklad(q,*p,0.,a),b) for p,a,b in (((0.,-l/2),0.,w), ((w/2,0.),pi/2,l), ((0.,l/2),pi,w), ((-w/2,0.),-pi/2,l))]


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def szum(x, y, seed, oktawy=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,oktawy)


# --- The lie of the land ---------------------------------------------------------------------------------------------
TARAS = (-2.3,10.3,-5.4,7.)                             # the terrace on top of the hill: x from, to, d from, to
PIETRO = 2.72                                           # its level
SRODEK, KROK = (3.2,14.), .0335                         # the rows of vines run together in this point, so many radians apart
RYNEK = (-8.35,7.6,6.5,11.4)                            # the market place: middle, width and depth
PLAC = (-8.3,-9.,4.,3.1)                               # the fair: middle and half axes


def wzgorze(x, d):
    """1 on the terrace of the Palm House, 0 where the hill ends: steep towards the town, gentle on the side of the vines."""
    a, b, c, e = np.maximum(TARAS[0]-x,0.)/2.6, np.maximum(x-TARAS[1],0.)/9., np.maximum(TARAS[2]-d,0.)/6., np.maximum(d-TARAS[3],0.)/5.
    return 1.-suave(np.sqrt((a+b)**2+(c+e)**2))


def teren(x, d):
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    q = d-5.*suave((x-8.)/6.)
    stok = np.where(q < -9.,1.25-.104*(-9.-np.minimum(q,-9.)),1.25*(1.-suave((q+9.)/11.)))
    luzno = suave((-8.-d)/8.)
    fala = luzno*(.2*szum(.09*x,.09*d,5)+.04*szum(.5*x,.5*d,6))
    las = 4.6*np.maximum(0.,np.exp(-((x+19.)/5.4)**2-((d-11.5)/6.)**2)-.08)/.92
    return stok+(1.98-stok)*wzgorze(x,d)+fala+las


class Droga:
    """A path: a smooth line and its half width in real metres."""
    def __init__(self, pol, *punkty):
        w = np.array(bd._walk([tuple(map(float,p)) for p in punkty],.3))
        self.pol, self.p, self.t = pol, w[:,:2], w[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.dlug = float(self.s[-1])

    def at(self, s, o=0.):
        """The point at s along the line and o real metres to the left of it, and the direction there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        o *= skala(d)
        return x-v*o, d+u*o, atan2(v,u)

    def przy(self, d):
        """Where along the line the depth d is reached."""
        return float(np.interp(-d,-self.p[:,1],self.s))

    def od(self, x, d):
        """Distance from the edge of the path, negative on it."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        a, b, out = self.p[:-1], np.diff(self.p,axis=0), []
        for q in np.array_split(np.stack([x.ravel(),d.ravel()],1),max(1,x.size//3000)):
            r = q[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            out.append(np.hypot(*np.moveaxis(r-t[:,:,None]*b,2,0)).min(1))
        return np.concatenate(out).reshape(x.shape)-self.pol*np.vectorize(skala)(d)


ALEJA = Droga(2.6,(-8.2,8.),(-7.8,2.),(-6.6,-3.),(-5.,-8.),(-3.9,-12.5),(-2.5,-17.),(-.2,-21.6),(2.,-26.),(3.,-31.),(2.2,-36.5),(.1,-42.),(-1.9,-48.),(-3.1,-56.),(-3.5,-70.))
SCIEZKA = Droga(1.1,(-3.2,-15.),(-.2,-12.9),(2.3,-10.),(3.,-5.6))
DUKT = Droga(1.7,(2.9,-29.6),(6.,-28.4),(10.,-26.4),(16.,-24.6),(24.,-23.4),(36.,-22.))
MIEDZA = Droga(1.4,(-10.4,-11.),(-13.6,-14.6),(-18.,-17.6),(-25.,-19.6),(-36.,-21.))
DROGI = (ALEJA,SCIEZKA,DUKT,MIEDZA)


def na_placu(x, d):
    """Distance from the edge of the fair, negative on it."""
    a, b, r, t = PLAC
    return (np.hypot((x-a)/r,(d-b)/t)-1.)*min(r,t)


def na_rynku(x, d):
    """Distance from the edge of the market place, negative on it."""
    a, b, w, l = RYNEK
    return np.hypot(np.maximum(np.abs(x-a)-w/2,0.),np.maximum(np.abs(d-b)-l/2,0.))-.25


def koniec(x):
    """How far back our own ground reaches. The town of the kit begins there."""
    return np.interp(x,(-40.,-26.,-13.4,-12.2,-3.4,-2.6,11.,14.,40.),(21.,21.,21.,15.,15.,15.,15.,10.,10.))


class Siatka:
    """A function sampled on a grid once, read between its points ever after."""
    def __init__(self, a, b, krok, fn):
        self.a, self.krok = a, krok
        self.rows = fn(*np.meshgrid(np.arange(a[0],b[0]+krok,krok),np.arange(a[1],b[1]+krok,krok),indexing='ij')).tolist()

    def __call__(self, x, d):
        u, v = [min(n-1.001,max(0.,(p-a)/self.krok)) for p,a,n in zip((x,d),self.a,(len(self.rows),len(self.rows[0])))]
        i, j = int(u), int(v)
        u, v, p, q = u-i, v-j, self.rows[i], self.rows[i+1]
        return (1.-u)*((1.-v)*p[j]+v*p[j+1])+u*((1.-v)*q[j]+v*q[j+1])


grunt = Siatka((-38.,-72.),(38.,24.),.25,teren)
od_drogi = Siatka((-38.,-72.),(38.,24.),.25,lambda x,d: np.minimum(np.min([v.od(x,d) for v in DROGI],0),na_placu(x,d)))


wolne_rzedy = ((-1.3,-36.2,1.8),(-3.2,-35.9,1.7),(-2.4,-38.6,2.3),(-2.7,-42.,2.4),(-3.3,-45.6,2.4),(-3.9,-49.4,2.4),(5.5,-31.5,1.),(-3.3,-7.4,1.1),(-2.8,-9.7,1.15),(-2.1,-11.9,1.1),(-4.35,-19.4,.8))    # places without vines: (x, d, radius)


def uprawa(x, d):
    """Distance inside the planted ground, negative outside. The ways, the fair and the clearings cut into it."""
    gora = np.interp(x,(-40.,-13.,-9.,-4.6,-2.6,10.6,13.,40.),(-17.5,-14.6,-13.6,-9.6,-6.5,-6.5,-4.6,-4.6))
    return np.minimum.reduce([gora-d,np.vectorize(od_drogi)(x,d)-.12]+[np.hypot(np.asarray(x)-a,np.asarray(d)-b)-r for a,b,r in wolne_rzedy])


def gleba():
    """Vineyard soil: mown grass between the rows, bare earth below them, and sandy ways, cobbles and leaf mould where the mesh asks for them."""
    g = bd._Graph(surface('Winnica','8ea552',.93,texture=('66803a',(1.3,1.3,2.2),.02)))
    P = g.node('NewGeometry').outputs['Position']
    x, d = (g.node('VectorMath',P,v,operation='DOT_PRODUCT').outputs['Value'] for v in ((C,-S,0.),(S,C,0.)))
    kat = g.math('ARCTAN2',g.math('SUBTRACT',x,SRODEK[0]),g.math('SUBTRACT',SRODEK[1],d))
    faza = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('ADD',g.math('DIVIDE',kat,KROK),.5)),.5))
    ziarno = g.noise(4.4,4.)
    trawa = g.blend(pasmo(g,g.math('MULTIPLY_ADD',g.noise(2.4,4.),.5,g.math('MULTIPLY',g.noise(.4,2.),.5)),.4,.6),color('6f8c3e'),color('9cb25a'))
    ziemia = g.blend(pasmo(g,g.noise(3.3,4.),.34,.66),color('86603c'),color('b08a5c'))
    pas = g.math('SUBTRACT',1.,pasmo(g,g.math('MULTIPLY_ADD',g.math('SUBTRACT',ziarno,.5),.22,faza),.17,.25))
    cecha = lambda n: g.node('Attribute',attribute_name=n).outputs['Fac']
    out = g.blend(g.math('MULTIPLY',pas,cecha('Rola')),trawa,ziemia)
    for pole,a,b,mocno in (('Las','59603a','7a7046',.9), ('Droga','c9ad7c','e6cf9f',.55), ('Bruk','a89c8c','cfc3b0',.3)):
        ile = g.math('MULTIPLY_ADD',g.math('SUBTRACT',ziarno,.5),mocno,cecha(pole))
        out = g.blend(pasmo(g,ile,.42,.58),out,g.blend(pasmo(g,g.noise(3.1,3.),.36,.64),color(a),color(b)))
    g.set(g.bs.inputs['Base Color'],out)


gleba()


def ziemia():
    """Two sheets that share the row d = 2. Every column of the second one ends at koniec(x)."""
    xs = np.concatenate([np.arange(-37.,-13.,.7),np.arange(-13.,13.,.34),np.arange(13.,37.1,.7)])
    szer = np.vectorize(lens.reach)
    for nazwa,ds in (('Open forum',np.concatenate([np.arange(-70.,-48.,.7),np.linspace(-48.,2.,148)])), ('Castle hill',np.linspace(0.,1.,44))):
        X, D = np.meshgrid(xs,ds,indexing='ij')
        if nazwa == 'Castle hill':
            D = 2.+D*(koniec(X)-1.7)
        zostaje = np.abs(X) < szer(D)+3.5
        zostaje = zostaje[1:,1:]&zostaje[:-1,1:]&zostaje[1:,:-1]&zostaje[:-1,:-1]
        n = X.shape[1]
        i, j = np.nonzero(zostaje)
        uzyte, tylem = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
        Z = teren(X,D)
        ob = mesh(nazwa,[xyz(*p) for p in np.stack((X.ravel()[uzyte],D.ravel()[uzyte],Z.ravel()[uzyte]),1).tolist()],tylem.reshape(-1,4).tolist(),'Winnica',True)
        r = np.minimum(np.min([v.od(X,D) for v in DROGI],0),na_placu(X,D))
        for pole,ile in dict(Rola=suave(uprawa(X,D)/.5+.4),Droga=1.15*suave((.16-r)/.34),Bruk=1.2*suave((.12-na_rynku(X,D))/.3),
                             Las=suave((teren(X,D)-.7)/.8)*suave((-12.6-X)/1.6)*suave((D+3.)/4.)).items():
            ob.data.attributes.new(name=pole,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(ile,0.,1.2).astype(np.float32).ravel()[uzyte])


group('08  •  Winne Wzgórze')
ziemia()

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Palmiarnia')
PAL, SKRET = (3.2,.4), -.13                             # origin and turn of the Palm House
LISCIE_PALM = ('Liść palmy ciemny','Liść palmy','Liść palmy jasny','Liść palmy złoty')
for nazwa,b,c in zip(LISCIE_PALM,('3f6b34','5b8c3e','86ab4c','b3b356'),('28492a','3d6a30','5f8638','878a3c')):
    surface(nazwa,b,.62,texture=(c,(2.2,2.2,2.2),.006))


def wciecie(pts, e):
    """Move all sides of a convex, counterclockwise outline inwards by e."""
    if not e:
        return list(pts)
    linie = []
    for (a,b),(p,q) in zip(pts,pts[1:]+pts[:1]):
        n = hypot(p-a,q-b)
        linie.append((a-(q-b)/n*e,b+(p-a)/n*e,(p-a)/n,(q-b)/n))
    out = []
    for (a,b,u,v),(p,q,s,t) in zip(linie[-1:]+linie[:-1],linie):
        r = ((p-a)*t-(q-b)*s)/(u*t-v*s)
        out.append((a+u*r,b+v*r))
    return out


def sciety(u0, u1, v0, v1, c):
    """A rectangle with cut corners, counterclockwise from its front left."""
    return [(u0+c,v0),(u1-c,v0),(u1,v0+c),(u1,v1-c),(u1-c,v1),(u0+c,v1),(u0,v1-c),(u0,v0+c)]


def hala(q, obrys, stopnie, pole, mur, mleczne_=(3,4,5), r=.026):
    """A glass hall on obrys, a rectangle (u0, u1, v0, v1) and what its corners lose. stopnie are (height, inset) from the floor up through the stepped roof, mur is the number of steps that belong to
    the walls. The sides in mleczne_ have milky panes below the eaves, the others are clear. White ribs stand on every joint."""
    u0, u1, v0, v1, c = obrys
    kregi = [[(*p,w) for p in sciety(u0+e,u1-e,v0+e,v1-e,max(.07,c-.586*e))] for w,e in stopnie]    # the short sides never turn inside out
    obrys = sciety(*obrys)
    m = len(obrys)
    ile = [max(1,round(hypot(p[0]-a[0],p[1]-a[1])/pole)) for a,p in zip(obrys,obrys[1:]+obrys[:1])]
    na = lambda ring,k,t: tuple(a+(b-a)*t for a,b in zip(ring[k],ring[(k+1)%m]))
    for i,(dolny,gorny) in enumerate(zip(kregi,kregi[1:])):
        for k,n in enumerate(ile):
            for j in range(n):
                t, s = j/n, (j+1)/n
                q.face([na(dolny,k,t),na(dolny,k,s),na(gorny,k,s),na(gorny,k,t)],'Szkło mleczne' if k in mleczne_ and i < mur else 'Low iron glass')
                q.tube(na(dolny,k,t),na(gorny,k,t),r*1.5 if j == 0 else r*.8,'Stal biała',n=4)
    for i,ring in enumerate(kregi):
        gruby = 1.9 if i == mur else 1.35 if i in (0,len(kregi)-1) or i > mur else .85
        for k in range(m):
            q.tube(ring[k],ring[(k+1)%m],r*gruby,'Stal biała',n=4)
    q.face(kregi[-1],'Low iron glass')
    q.face([(a,b,.035) for a,b,_ in kregi[0]],'Ziemia szklarni')


def palma(q, u, v, h, r, n=17, pien=.085, w=0., ziarno=1):
    """A feather palm with a ringed stem. r is the reach of its fronds."""
    rr = Random(ziarno)
    kx, ky = rr.uniform(-.06,.06)*h, rr.uniform(-.05,.05)*h
    os = [(u+kx*t*t,v+ky*t*t,w+h*t) for t in (0.,.35,.7,1.)]
    czlon(q,os,[pien*1.25,pien,pien*.9,pien*.8],'Pień palmy',7)
    cu, cv, cw = os[-1]
    for i in range(n):
        t = (i+.5)/n
        a, wznos = 2.39996*i+rr.uniform(-.2,.2), 1.25-1.5*t+rr.uniform(-.12,.12)       # from upright spears in the middle to hanging fronds outside
        c, s, dl = cos(a), sin(a), r*rr.uniform(.86,1.1)*(1. if t > .2 else .8)
        m = LISCIE_PALM[0 if t > .8 else 2 if t < .25 else 1 if i%3 else 2] if i%11 != 7 else LISCIE_PALM[3]
        os_ = []
        for k in range(6):
            l = k/5
            os_.append((cu+c*dl*l*(1.-.12*l),cv+s*dl*l*(1.-.12*l),cw+dl*(wznos*l-(.72+.4*max(0.,wznos))*l*l)+.04))
        for (a0,b0,c0),(a1,b1,c1) in zip(os_,os_[1:]):
            q.add([(a0-s*.012,b0+c*.012,c0),(a0+s*.012,b0-c*.012,c0),(a1+s*.008,b1-c*.008,c1),(a1-s*.008,b1+c*.008,c1)],[(0,1,2,3)],m)
        for k in range(9):                                      # leaflets
            l = .14+.86*(k+.5)/9
            j = min(4,int(l*5))
            f = l*5-j
            p = [os_[j][e]+(os_[j+1][e]-os_[j][e])*f for e in range(3)]
            z = dl*.36*sin(pi*(.16+.78*l))
            for b in (-1,1):
                e = (p[0]+c*.45*z-b*s*z,p[1]+s*.45*z+b*c*z,p[2]-.42*z)
                g = .055*dl
                q.add([(p[0]-c*g*.5,p[1]-s*g*.5,p[2]),(p[0]+c*g*.7,p[1]+s*g*.7,p[2]),e],[(0,1,2) if b < 0 else (2,1,0)],m)


def wachlarz(q, u, v, h, r, n=13, w=0., ziarno=1):
    """A fan palm: round, pleated leaves on long stalks."""
    rr = Random(ziarno)
    czlon(q,[(u,v,w),(u,v,w+.6*h),(u,v,w+h)],[.1,.085,.075],'Pień palmy',7)
    for i in range(n):
        t = (i+.5)/n
        a, e = 2.39996*i, 1.15-1.7*t
        c, s = cos(a), sin(a)
        p = (u+c*r*.5*cos(e),v+s*r*.5*cos(e),w+h+r*.5*sin(e)+.06)
        m = LISCIE_PALM[i%3]
        q.tube((u,v,w+h),p,.013,m,n=3)
        l = r*.56
        rad = [(p[0]+(c*cos(b)*cos(e)-s*sin(b))*l*k,p[1]+(s*cos(b)*cos(e)+c*sin(b))*l*k,p[2]+cos(b)*sin(e)*l*k-.24*l*(1.-cos(b))-.07*l*(j%2))
               for j,(b,k) in enumerate((-1.9+3.8*j/12,1. if j%2 else .74) for j in range(13))]
        for x0,x1 in zip(rad,rad[1:]):
            q.add([p,x0,x1],[(0,1,2)],m)


def bananowiec(q, u, v, h, w=0., ziarno=1):
    """A banana plant: a few broad leaves that arch over."""
    rr = Random(ziarno)
    czlon(q,[(u,v,w),(u,v,w+.55*h)],[.075,.05],'Liść palmy złoty',6)
    for i in range(8):
        a, wznos = 2.39996*i+rr.uniform(-.2,.2), rr.uniform(.7,1.25)
        c, s, dl = cos(a), sin(a), h*rr.uniform(.5,.68)
        os_ = [(u+c*dl*l,v+s*dl*l,w+.5*h+dl*(wznos*1.5*l-1.35*l*l)) for l in (0.,.25,.5,.75,1.)]
        sz = [.02,.13*h,.16*h,.13*h,.01]
        for b in (-1,1):
            for (p,g),(e,o) in zip(zip(os_,sz),zip(os_[1:],sz[1:])):
                f = [p,(p[0]-b*s*g,p[1]+b*c*g,p[2]-.35*g),(e[0]-b*s*o,e[1]+b*c*o,e[2]-.35*o),e]
                q.add(f,[(0,1,2,3) if b < 0 else (3,2,1,0)],LISCIE_PALM[1+(i+b > 3)])


def gestwina(q, obrys, n, h, ziarno):
    """Low plants behind the panes, all round a hall."""
    rr, m = Random(ziarno), len(obrys)
    for _ in range(n):
        k = rr.choice([i for i in range(m)])
        t, e = rr.random(), rr.uniform(.2,.42)
        (a,b), (p,o) = wciecie(obrys,e)[k], wciecie(obrys,e)[(k+1)%m]
        u, v, g = a+(p-a)*t, b+(o-b)*t, h*rr.uniform(.5,1.2)
        for i in range(7):
            c = 2.39996*i+rr.random()
            x, y, z = u+cos(c)*g*.5, v+sin(c)*g*.4, g*rr.uniform(.6,1.15)
            q.add([(u-.03,v,.03),(u+.6*(x-u)-sin(c)*.13*g,v+.6*(y-v)+cos(c)*.13*g,.7*z),(x,y,z),(u+.6*(x-u)+sin(c)*.13*g,v+.6*(y-v)-cos(c)*.13*g,.7*z)],[(0,1,2,3)],rr.choice(LISCIE_PALM[:3]))


def okno(f, u, z, w, h, rama='Rama', szyba=None, podzial=True, gzyms=True):
    """A window with its surround, a pane, bars and a sill. (u, z) is the middle of its lower edge."""
    f.block(u,-.012,z+h/2,w+.09,.05,h+.09,rama)
    tafla(f,u,-.04,z,w,h,szyba or los.choice(('Szyba','Szyba','Okno')))
    if podzial:
        f.block(u,-.046,z+h/2,.024,.02,h,rama)
        f.block(u,-.045,z+.63*h,w,.018,.022,rama)
    if gzyms:
        f.block(u,-.04,z-.05,w+.13,.1,.035,rama)


def dach_dwuspadowy(q, w, l, z, h, m, okap=.1, grub=.05, szczyt=None):
    """A gabled roof with its ridge along u, on a house w wide and l deep. szczyt is the wall of the two gables."""
    s = h/(l/2)
    for b in (-1,1):
        f = [(-w/2-okap,b*(l/2+okap),z-okap*s),(w/2+okap,b*(l/2+okap),z-okap*s),(w/2+okap,0,z+h),(-w/2-okap,0,z+h)]
        g = [(a,y,c+grub) for a,y,c in f]
        q.add(f+g,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)] if b < 0 else [(7,6,5,4),(4,5,1,0),(5,6,2,1),(7,4,0,3)],m)
    if szczyt:
        for a in (-1,1):
            f = [(a*w/2,-l/2,z),(a*w/2,l/2,z),(a*w/2,0,z+h)]
            q.face(f if a > 0 else f[::-1],szczyt)


def dach_czterospadowy(q, w, l, z, h, m, okap=.1, u=0., v=0.):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+okap, l/2+okap
    r, s = (max(.03,a-.8*b),.0) if w >= l else (.0,max(.03,b-.8*a))
    d = [(-a,-b),(a,-b),(a,b),(-a,b)]
    g = [(-r,-s),(r,-s),(r,s),(-r,s)]
    q.add([(u+x,v+y,z) for x,y in d]+[(u+x,v+y,z+h) for x,y in g],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)


surface('Winobranie • owoc','5a356f',.28,.23)
surface('Winobranie • liść','23816a',.38,.28)
surface('Winobranie • bugenwilla','e53662',.52)
swiecace('Klosz','ffc97a','fff4cb',day=.05,evening=.48,dusk=1.9,night=2.65,dawn=1.)


def wejscie(q, m, v):
    """Harvest garlands, an enamel grape cluster and two terrace lanterns."""
    r = Random(1907)
    # A bunch under the coping, with a pair of folded vine leaves.
    for j in range(4):
        for i in range(4-j):
            u = m+.098*(i-1.5+.5*j)
            kula(q,(u,v-.283-.02*sin(i*3+j),1.987-.091*j),.055,
                 'Winobranie • owoc' if (i+j)%3 else 'Złoto',6,.064)
    for s in (-1,1):
        q.tube((m,v-.28,1.99),(m+s*.16,v-.273,2.13),.017,'Złoto',n=5)
        q.tube((m,v-.252,2.24),(m+s*.537,v-.252,1.874),.032,'Złoto',n=5)
        leaf = [(.04,2.049),(.182,2.139),(.194,2.09),(.29,2.095),(.278,2.042),
                (.371,1.963),(.198,1.983),(.192,1.945)]
        q.add([(m+.175*s,v-.326,2.033)]+[(m+s*u,v-.276,z) for u,z in leaf],
              [(0,i+1,(i+1)%len(leaf)+1) for i in range(len(leaf))],'Winobranie • liść')
        # A low garland leaves the feather palms visible above it.
        def at(t):
            return m+s*(.413+1.55*t),v-.103,1.52-.387*sin(pi*t)+.083*t
        for i in range(15):
            u,d,z = at(i/15)
            q.tube((u,d,z),at((i+1)/15),.025,'Brąz',n=4)
            for j in (-1,1):
                x,y,h = u+s*r.uniform(0,.12),d+r.uniform(-.064,.0),z+j*r.uniform(.01,.09)
                q.face([(x-.116,y,h),(x,y-.057,h+.092),(x+.11,y,h+.03),(x+.02,y,h-.092)],
                       r.choice(LISCIE_PALM[:3]))
                if r.random()<.7:
                    kula(q,(x,y-.074,h),r.uniform(.053,.085),
                         'Winobranie • bugenwilla' if i%4 else 'Strój róż',5)
            if i%3==1:
                kula(q,(u,d-.105,z-.109),.039,'Żarówka',5)
        x = m+s*.512
        q.tube((m+s*.37,v-.193,1.453),(x,v-.44,1.453),.025,'Brąz',n=5)
        toczone(q,x,v-.44,[(1.194,.05),(1.379,.092),(1.404,.084)],'Klosz',6)
        toczone(q,x,v-.44,[(1.39,.115),(1.464,.043),(1.522,.012)],'Brąz',6)
        kula(q,(x,v-.44,1.18),.044,'Brąz',5)


def palmiarnia():
    b = city_parts()
    q = Uklad(b,*PAL,PIETRO,SKRET)
    A, B, C_, D_ = (-2.,2.3,.9,5.3,.95), (2.3,5.6,.1,3.9,.75), (-4.9,-2.,1.75,5.2,.6), (5.6,7.,.8,3.1,.32)
    hala(q,A,[(0,0),(1.2,0),(2.4,0),(3.6,0),(4.8,0),(5.35,.55),(6.55,.55),(7.05,1.05),(7.7,1.05),(8.5,2.02)],.62,4)
    hala(q,B,[(0,0),(1.05,0),(2.1,0),(3.15,0),(3.65,.5),(4.4,.5),(5.15,1.5)],.6,3,(2,3,4))
    hala(q,C_,[(0,0),(1.25,0),(2.5,0),(3.75,0),(4.2,.45),(4.85,.45),(5.5,1.3)],.6,3)
    hala(q,D_,[(0,0),(1.05,0),(2.1,0),(2.7,.5),(2.95,.5)],.55,2,(2,3,4),.022)
    for u,v,h,r,n,z in ((.02,3.1,5.75,1.32,20,3),(1.1,3.7,4.45,1.16,18,4),(1.2,2.05,3.4,1.06,17,5),(-1.05,1.95,2.7,.92,16,6),(-1.,3.9,4.2,.98,16,11),(3.45,2.5,3.05,1.05,17,7),(4.7,1.7,2.3,.86,16,8),(-3.85,3.6,3.25,.98,17,9),(-2.95,2.9,2.4,.86,15,10)):
        palma(q,u,v,h,r,n,ziarno=z)
    for u,v,h,r in ((.1,1.75,1.5,.82),(4.05,.98,1.2,.8),(-.55,3.,3.,.95),(-3.6,2.6,1.3,.75),(4.7,2.9,2.55,.82),(6.3,1.7,1.3,.62)):
        wachlarz(q,u,v,h,r)
    for i,(u,v,h) in enumerate(((.95,3.,2.),(3.5,1.35,1.75),(3.9,2.7,1.95),(-.45,3.5,2.3),(-3.65,3.1,1.7),(4.5,1.15,1.3),(6.3,2.2,1.05),(-.75,2.2,1.7),(.75,2.2,1.8))):
        bananowiec(q,u,v,h,ziarno=i)
    for i,(o,n) in enumerate(((A,46),(B,34),(C_,26),(D_,14))):
        gestwina(q,sciety(*o),n,.62,20+i)
    # The veranda in front of the tall hall, with the entrance in a white portal.
    u0, u1, v0, v1 = -1.62,2.42,-.62,.86
    n = 7
    for i in range(n):
        a, c = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        if i != 3:
            for z0,z1 in ((.05,.78),(.78,1.55)):
                q.face([(a,v0,z0),(c,v0,z0),(c,v0,z1),(a,v0,z1)],'Low iron glass')
            q.tube((a,v0,.78),(c,v0,.78),.018,'Stal biała',n=4)
        q.face([(a,v0,1.55),(c,v0,1.55),(c,v1,2.16),(a,v1,2.16)],'Low iron glass')
    for i in range(n+1):
        a = u0+(u1-u0)*i/n
        q.tube((a,v0,0.),(a,v0,1.55),.028,'Stal biała',n=4)
        q.tube((a,v0,1.55),(a,v1,2.16),.024,'Stal biała',n=4)
    for z,v in ((1.55,v0),(2.16,v1)):
        q.tube((u0,v,z),(u1,v,z),.036,'Stal biała',n=4)
    for a in (u0,u1):
        q.face([(a,v0,.03),(a,v1,.03),(a,v1,2.14),(a,v0,1.53)],'Low iron glass')
    m = u0+(u1-u0)*3.5/n
    for s in (-1,1):
        q.block(m+s*.36,v0-.1,.86,.12,.24,1.72,'Tynk biały')
        q.block(m+s*.145,v0+.02,.7,.27,.04,1.36,'Rama')
        tafla(q,m+s*.145,v0-.004,.14,.2,1.12,'Okno')
    q.block(m,v0-.1,1.8,.98,.34,.16,'Tynk biały')
    polygon(q,[(m-.5,1.88),(m+.5,1.88),(m,2.22)],v0-.2,.16,'Tynk biały')
    wejscie(q,m,v0)
    q.face([(u0+.03,v0+.03,.04),(u1-.03,v0+.03,.04),(u1-.03,v1-.02,.04),(u0+.03,v1-.02,.04)],'Drewno jasne')
    gotowe(b,'Palmiarnia')


def domek():
    """The old vintners' house at the corner of the glass halls: brick, two storeys, a steep red roof."""
    b = city_parts()
    q = Uklad(Uklad(b,*PAL,PIETRO,SKRET),-3.3,-.15)
    w, l, h = 2.9,3.1,2.55
    q.block(0,0,h/2-.1,w,l,h+.2,'Cegła')
    q.block(0,0,.12,w+.1,l+.1,.24,'Kamień')
    q.block(0,0,1.3,w+.06,l+.06,.07,'Tynk biały')
    q.block(0,0,h-.02,w+.16,l+.16,.1,'Tynk biały')
    for i,(f,s) in enumerate(boki(q,w,l)):
        if i == 2:
            continue
        for j in range(3):
            u = (j-1)*s*.29
            if i == 0 and j == 1:
                f.block(u,-.03,.62,.62,.1,1.24,'Tynk biały')
                tafla(f,u,-.085,.12,.42,.98,'Drewno')
                tafla(f,u,-.09,.72,.3,.3,'Okno')
                for k in range(3):
                    f.block(u,-.18-.1*(2-k),.04+.07*k,.8,.2+.2*(2-k),.07,'Kamień jasny')
            else:
                okno(f,u,.42,.4,.68,szyba='Okno' if (i+j)%2 else 'Szyba')
            okno(f,u,1.6,.38,.64,szyba='Okno' if (i+j)%3 == 0 else 'Szyba')
    dach_czterospadowy(q,w,l,h+.03,1.75,'Dachówka',.2)
    for s,v in ((-1,-.2),(1,.35)):
        q.block(s*.75,v,h+1.5,.26,.3,1.05,'Cegła')
        q.block(s*.75,v,h+2.05,.34,.38,.08,'Kamień')
    g = Uklad(q,0,-l/2+.42,h+.02)                               # a dormer over the door
    g.block(0,0,.42,.72,.6,.84,'Cegła')
    dach_dwuspadowy(Uklad(g,0,.32,0,pi/2),1.3,.72,.84,.42,'Dachówka',.08,.04)
    polygon(g,[(-.36,.84),(.36,.84),(0,1.26)],-.302,.02,'Cegła')
    okno(Uklad(g,0,-.3),0,.24,.34,.5,szyba='Okno')
    for u,h1 in ((-1.36,1.9),(1.36,2.3)):                       # wild vine at the corners
        lisciaste.append((q,u,-l/2-.04,h1))
    gotowe(b,'Domek Winiarski')


lisciaste = []
palmiarnia()
domek()

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Taras')


def taras():
    b = city_parts()
    x0, x1, d0, d1 = TARAS
    w, l, x, d = x1-x0, d1-d0, (x0+x1)/2, (d0+d1)/2
    b.block(x,d,1.86,w,l,1.52,'Mur kamienny')
    b.block(x,d,PIETRO-.05,w+.18,l+.18,.1,'Płyty')
    # The stair up from the vines.
    sx = SCIEZKA.at(SCIEZKA.dlug)[0]
    n, z0 = 6, grunt(sx,d0-1.5)-.05
    for i in range(n):
        z = z0+(PIETRO-.012-z0)*(i+1)/n
        b.block(sx,d0-1.42+.115+.23*i+.5*(1.42-.23*(i+1)),z-.4,1.7,.23+1.42-.23*(i+1),.8,'Kamień jasny')
    for s in (-1,1):
        q = Uklad(b,sx+s*.98,d0-.72,0)
        q.block(0,-.02,z0+.3,.22,1.5,1.1,'Mur kamienny')
        q.block(0,-.02,z0+.87,.3,1.58,.07,'Kamień jasny')
        q.block(0,-.7,z0+1.06,.26,.26,.34,'Kamień jasny')
        toczone(q,0,-.7,[(z0+1.22,.144),(z0+1.266,.095),(z0+1.306,.13)],'Brąz')
        kula(q,(0,-.7,z0+1.41),.144,'Klosz')
        toczone(q,0,-.7,[(z0+1.511,.116),(z0+1.547,.052),(z0+1.612,.012)],'Brąz')
    # White railing with flower boxes.
    def porecz(a, c):
        n = max(1,round(hypot(c[0]-a[0],c[1]-a[1])/.62))
        for i in range(n+1):
            t = i/n
            b.vertical(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t,PIETRO,PIETRO+.4,.018,'Stal biała',n=4)
        for z in (.13,.27,.4):
            b.tube((*a,PIETRO+z),(*c,PIETRO+z),.02 if z == .4 else .011,'Stal biała',n=4)
    porecz((x0+.06,d0+.05),(sx-1.1,d0+.05))
    porecz((sx+1.1,d0+.05),(x1-.06,d0+.05))
    porecz((x0+.06,d0+.11),(x0+.06,2.6))
    porecz((x1-.06,d0+.11),(x1-.06,1.6))
    gotowe(b,'Taras')


city_bond(surface('Mur kamienny','c0b096',.9,texture=('8e8069',(1.7,1.7,2.),.03)),True,course=.17)
taras()

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Stare Miasto')


def luk(u, z, w, h, n=5, ostry=False):
    """Outline of an opening with a round or pointed head, counterclockwise from its lower left."""
    r, gora = w/2, []
    for i in range(n+1):
        if ostry:
            t = i/n*2-1                                         # from the right spring to the point and down again
            a = (1-abs(t))*pi/3
            x, y = (w*cos(a)-r)*(-1 if t > 0 else 1), w*sin(a)
        else:
            x, y = r*cos(pi*i/n), r*sin(pi*i/n)
        gora.append((u+x,z+h-(w*sin(pi/3) if ostry else r)+y))
    return [(u-r,z),(u+r,z)]+gora


def plaska(f, pts, y, m):
    f.face([(a,y,b) for a,b in pts],m)


def helm(q, z, pietra, m, n=8, rot=pi/8):
    """A baroque helmet: outlines of (height, radius) drawn round the axis."""
    lathe(q,0,0,[(z+a,r/cos(pi/n)) for a,r in pietra],m,n,rot)


def ratusz():
    """The town hall: a white body with a tiled roof, a slender tower and a green helmet with open lanterns."""
    b = city_parts()
    q = Uklad(b)
    w, l, h = 3.7,2.1,1.62
    q.block(0,0,h/2-.1,w,l,h+.2,'Tynk biały')
    q.block(0,0,.09,w+.08,l+.08,.2,'Kamień')
    q.block(0,0,.84,w+.05,l+.05,.05,'Tynk krem')
    q.block(0,0,h-.02,w+.16,l+.16,.09,'Tynk krem')
    dach_czterospadowy(q,w,l,h+.02,1.05,'Dachówka',.12)
    for i,(f,s) in enumerate(boki(q,w,l)):
        if i == 2:
            continue
        n = 6 if i == 0 else 3
        for j in range(n):
            u = ((j+.5)/n-.5)*s*.94
            if i == 0 and abs(u) < .55:
                continue
            okno(f,u,.3,.24,.38)
            okno(f,u,.98,.24,.42)
            f.block(u,-.03,1.5,.34,.07,.04,'Tynk krem')
    t = Uklad(q,0.,-l/2+.18)
    a, H = 1.02,4.6
    t.block(0,0,H/2,a,a,H,'Tynk biały')
    for z in (1.72,2.62,3.6):
        t.block(0,0,z,a+.1,a+.1,.07,'Tynk krem')
    for i,(f,s) in enumerate(boki(t,a,a)):
        if i == 2:
            continue
        for k in (-1,1):
            f.block(k*(a/2-.07),-.01,2.6,.13,.05,4.,'Tynk krem')
        if i == 0:
            f.block(0,-.03,.42,.5,.08,.86,'Tynk krem')
            plaska(f,luk(0,.06,.32,.7),-.075,'Drewno')
        for z in (1.02,1.98,2.88):
            okno(f,0,z,.26,.46)
        f.add([(.3*cos(tau*k/14),-.035,4.1+.3*sin(tau*k/14)) for k in range(14)],[tuple(range(14))],'Zegar')
        for dx,dz,c in ((.0,.11,.03),(.09,-.02,.03)):
            f.block(dx,-.045,4.1+dz,c if dx == 0 else .18,.012,.22 if dx == 0 else c,'Mrok')
    t.block(0,0,H+.03,a+.22,a+.22,.1,'Tynk krem')
    for s,v in ((-1,-1),(1,-1),(1,1),(-1,1)):                   # four small urns on the gallery
        toczone(t,s*.52,v*.52,[(H+.08,.05),(H+.16,.09),(H+.26,.05),(H+.36,.02)],'Tynk krem',6)
    helm(t,H+.08,[(0,.52),(.12,.6),(.34,.55),(.6,.36),(.74,.27)],'Miedź')
    helm(t,H+.82,[(0,.23),(.62,.23)],'Mrok')
    for i in range(8):
        c = pi/8+tau*i/8
        t.tube((.27*cos(c),.27*sin(c),H+.8),(.27*cos(c),.27*sin(c),H+1.46),.035,'Tynk biały',n=4)
    helm(t,H+1.44,[(0,.36),(.05,.39),(.22,.37),(.42,.23),(.52,.17)],'Miedź')
    helm(t,H+1.96,[(0,.14),(.42,.14)],'Mrok')
    for i in range(8):
        c = pi/8+tau*i/8
        t.tube((.17*cos(c),.17*sin(c),H+1.95),(.17*cos(c),.17*sin(c),H+2.4),.024,'Tynk biały',n=4)
    helm(t,H+2.38,[(0,.24),(.04,.26),(.16,.24),(.32,.12),(.5,.05),(1.35,.012)],'Miedź')
    kula(t,(0,0,H+3.2),.08,'Złoto',8)
    t.tube((0,0,H+3.6),(0,0,H+4.),.014,'Złoto',n=4)
    t.face([(0,0,H+3.78),(.24,0,H+3.74),(.2,0,H+3.86),(.24,0,H+3.96),(0,0,H+3.92)],'Złoto')
    return b


def katedra():
    """Saint Hedwig: a broad Gothic hall of brick below one great roof, the square tower at its west end with a dark pointed helmet."""
    b = city_parts()
    m, q = 'Cegła gotycka', Uklad(b)
    L, w, h, r = 3.7,2.5,1.5,1.75
    q.block(L/2,0,h/2-.1,L,w,h+.2,m)
    dach_dwuspadowy(Uklad(q,L/2,0),L,w,h,r,'Dachówka',.03,.05,m)
    toczone(q,L,0,[(0,1.05),(h*.94,1.05)],m,8,pi/8)
    lathe(q,L,0,[(h*.94,1.12),(h+1.2,.05)],'Dachówka',8,pi/8)
    for s in (-1,1):
        f = Uklad(q,L/2,s*w/2,0,0. if s < 0 else pi)
        n = 5
        for j in range(n):
            u = ((j+.5)/n-.5)*L
            plaska(f,luk(u,.3,.3,.98,6,True),-.012,'Mrok')
            f.block(u,-.02,.72,.03,.03,.84,'Kamień')
            for k in (-1,1):
                f.block(u+k*.18,-.02,.74,.04,.04,.86,'Kamień')
        for j in range(n+1):
            u = (j/n-.5)*L
            f.block(u,-.1,.6,.13,.24,1.2,m)
            f.add([(u-.07,-.23,1.2),(u+.07,-.23,1.2),(u+.07,0,1.42),(u-.07,0,1.42)],[(0,1,2,3)],'Dachówka')
    a, H = 1.42,4.45
    t = Uklad(q,-a/2+.1,0)
    t.block(0,0,H/2-.1,a,a,H+.2,m)
    for z in (1.3,2.35,3.4):
        t.block(0,0,z,a+.07,a+.07,.06,'Kamień')
    for i,(f,s) in enumerate(boki(t,a,a)):
        if i == 2:
            continue
        for z,hh in ((1.45,.74),(2.5,.74)):
            for k in (-1,0,1):
                plaska(f,luk(k*.4,z,.24,hh,5,True),-.008,'Tynk krem')
        for k in (-1,1):
            plaska(f,luk(k*.28,3.55,.26,.68,6,True),-.012,'Mrok')
            f.block(k*(a/2-.06),-.03,2.1,.18,.12,4.1,m)
        if i in (0,1):
            f.add([(.2*cos(tau*k/12),-.02,3.15+.2*sin(tau*k/12)) for k in range(12)],[tuple(range(12))],'Zegar')
    t.block(0,0,H+.13,a+.14,a+.14,.1,'Kamień')
    lathe(t,0,0,[(H+.17,.72*a/.7071*.72),(H+.42,.6),(H+2.55,.025)],'Łupek',8,pi/8)
    for s,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        lathe(t,s*.6,v*.6,[(H+.17,.13),(H+.44,.13),(H+.86,.01)],'Łupek',4,pi/4)
    kula(t,(0,0,H+2.6),.07,'Złoto',7)
    t.block(0,0,H+2.86,.03,.03,.46,'Złoto')
    t.block(0,0,H+2.92,.2,.03,.03,'Złoto')
    return b


def szachulec(f, w, z0, z1, n, okna=True, m='Rama'):
    """Timber framing on a wall w wide from z0 to z1: posts, rails, braces and windows."""
    h = z1-z0
    tafla(f,0,-.004,z0,w,h,m)
    for z in (z0+.02,z0+.36*h,z0+.68*h,z1-.02):
        f.block(0,-.012,z,w+.01,.03,.045,'Belka')
    for j in range(n+1):
        f.block((j/n-.5)*w,-.016,z0+h/2,.045,.034,h,'Belka')
    for j in range(n):
        u, c = ((j+.5)/n-.5)*w, w/n
        if okna and j%2:
            tafla(f,u,-.02,z0+.4*h,.44*c,.26*h,'Okno')
        s = 1 if j%2 else -1
        belka(f,(u-s*c*.42,-.013,z0+.04*h),(u+s*c*.42,-.013,z0+.33*h),.03,.03,'Belka')


def szachulcowy(x, d, z, obrot, k):
    """The half-timbered church: a white and black hall under a steep hipped roof, a slim tower with a green helmet."""
    b = city_parts()
    q = Uklad(b,x,d,z,obrot,k)
    w, l, h = 3.,2.,1.5
    q.block(0,0,h/2-.1,w-.02,l-.02,h+.2,'Rama')
    dach_czterospadowy(q,w,l,h,1.15,'Dachówka stara',.12)
    q.block(0,-.35,h*.55,1.1,2.1,h*1.1,'Rama')
    dach_dwuspadowy(Uklad(q,0,-.35,0,pi/2),2.1,1.1,h*1.1,.72,'Dachówka stara',.08,.04,'Rama')
    for i,(f,s) in enumerate(boki(q,w,l)):
        if i != 2:
            szachulec(f,s,0.,h,8 if i == 0 else 5)
    szachulec(Uklad(q,0,-1.4),1.1,0.,h*1.1,4)
    t = Uklad(q,-w/2-.2,-.1)
    a, H = .82,3.3
    t.block(0,0,H/2-.1,a-.02,a-.02,H+.2,'Rama')
    for i,(f,s) in enumerate(boki(t,a,a)):
        if i != 2:
            for k in range(3):
                szachulec(f,s,k*H/3,(k+1)*H/3,3)
    t.block(0,0,H+.03,a+.14,a+.14,.07,'Belka')
    helm(t,H+.05,[(0,.44),(.12,.5),(.36,.42),(.56,.24),(.64,.2)],'Miedź')
    helm(t,H+.68,[(0,.17),(.4,.17)],'Mrok')
    for i in range(8):
        c = pi/8+tau*i/8
        t.tube((.2*cos(c),.2*sin(c),H+.68),(.2*cos(c),.2*sin(c),H+1.1),.026,'Rama',n=4)
    helm(t,H+1.08,[(0,.28),(.05,.3),(.2,.26),(.36,.12),(.5,.05),(1.4,.01)],'Miedź')
    kula(t,(0,0,H+2.),.055,'Złoto',7)
    return b


def baszta():
    """The square brick tower of the town wall, with a plastered top and a small helmet."""
    b = city_parts()
    m, a, H = 'Cegła gotycka',1.06,3.35
    b.block(0,0,H/2-.1,a,a,H+.2,m)
    b.block(0,0,H+.05,a+.1,a+.1,.1,'Kamień')
    b.block(0,0,H+.42,a-.08,a-.08,.66,'Tynk ochra')
    b.block(0,0,H+.79,a+.1,a+.1,.09,'Tynk krem')
    for i,(f,s) in enumerate(boki(b,a,a)):
        if i == 2:
            continue
        for z in (.8,1.75,2.6):
            tafla(f,.1*(1 if z > 1 else -1),-.012,z,.12,.34,'Mrok')
        for k in (-1,1):
            plaska(f,luk(k*.2,H+.16,.2,.42),.025,'Mrok')
    lathe(b,0,0,[(H+.83,.8),(H+1.02,.62),(H+1.35,.3),(H+1.42,.22)],'Dachówka stara',4,pi/4)
    helm(b,H+1.42,[(0,.18),(.3,.18)],'Mrok')
    helm(b,H+1.7,[(0,.24),(.2,.17),(.62,.01)],'Miedź')
    lathe(b,0,0,[(0.,.95*a),(.5,.78*a)],m,4,pi/4)               # its battered foot
    return b


def kamienica(q, w, l, n, mur, dach='Dachówka', forma='szczyt', s=.5, osie=None, parter=None, zakryte=()):
    """A town house with its front at v = -l/2. forma: 'szczyt' shows a gable to the street, 'kalenica' the eaves, 'attyka' a stepped gable."""
    h, osie = n*s+.12, osie or max(2,round(w/.42))
    q.block(0,0,h/2-.25,w,l,h+.5,mur)
    r = (.62 if forma != 'kalenica' else .42)*(w if forma != 'kalenica' else l)*.95
    if forma == 'kalenica':
        dach_dwuspadowy(q,w,l,h,r,dach,.05,.04,mur)
        for j in range(max(1,osie//2)):
            u = ((j+.5)/max(1,osie//2)-.5)*w
            g = Uklad(q,u,-l/2+.3,h+.1)
            g.block(0,0,.13,.26,.36,.34,mur)
            dach_dwuspadowy(Uklad(g,0,.1,0,pi/2),.6,.26,.3,.15,dach,.03,.025)
            tafla(g,0,-.19,.04,.15,.2,'Szyba')
    else:
        dach_dwuspadowy(Uklad(q,0,.03 if forma == 'szczyt' else .06,0,pi/2),l-(.0 if forma == 'szczyt' else .1),w,h,r,dach,.05 if forma == 'szczyt' else .0,.04,mur)
        f = Uklad(q,0,-l/2)
        if forma == 'attyka':
            k = 4
            pts = [(-w/2-.02,h-.02),(w/2+.02,h-.02)]
            for i in range(k):
                x, z = w/2*(1-i/k)+.02, h+(r+.16)*(i+1)/k
                pts += [(x,z-.12 if i else h+(r+.16)/k),(w/2*(1-(i+1)/k)+.02,z)] if i else [(x,z),(w/2*(1-1/k)+.02,z)]
            pts += [(-x,z) for x,z in reversed(pts[2:])]
            polygon(f,pts,-.02,.1,mur)
        for i,(z,k) in enumerate(((h+.1,2 if w > 1. else 1),(h+.1+s*.62,1))):
            if z+.3 < h+r*.8:
                for j in range(k):
                    okno(f,(j-(k-1)/2)*.34*(1. if i == 0 else 0.),z,.15,.24 if i == 0 else .17,podzial=False,gzyms=False)
    for i,(f,sz) in enumerate(boki(q,w,l)):
        if i == 2 or i in zakryte:
            continue
        o = osie if i == 0 else max(2,round(sz/.6))
        f.block(0,-.01,h-.03,sz+.05,.09,.06,'Rama')
        f.block(0,-.01,s+.05,sz+.03,.05,.04,'Rama')
        for k in range(n):
            for j in range(o):
                u = ((j+.5)/o-.5)*sz*.96
                if k == 0:
                    if i:
                        continue
                    if j == osie//2:
                        f.block(u,-.02,.22,.24,.05,.46,'Rama')
                        tafla(f,u,-.05,.02,.16,.38,'Drewno')
                    else:
                        tafla(f,u,-.012,.08,.6*sz/o,.32,'Okno')
                else:
                    okno(f,u,k*s+.13,.17,.29,gzyms=n < 4)
        if i == 0 and parter:
            c, e = ('Płótno '+x for x in parter)
            k = max(4,round(sz/.16))
            for j in range(k):
                a, z = (j/k-.5)*sz*.94, (((j+1)/k-.5)*sz*.94)
                f.face([(a,-.36,.4),(z,-.36,.4),(z,-.02,.55),(a,-.02,.55)],c if j%2 else e)
                f.face([(a,-.365,.33),(z,-.365,.33),(z,-.365,.4),(a,-.365,.4)],c if j%2 else e)
    q.block(w*.24,.1*l,h+r*.8,.13,.16,.5,'Cegła')


def rynek():
    """Coloured houses round the market place, open towards us. The town hall stands in it."""
    b, r = city_parts(), Random(1323)
    x0, x1, d0, d1 = RYNEK[0]-RYNEK[2]/2, RYNEK[0]+RYNEK[2]/2, RYNEK[1]-RYNEK[3]/2, RYNEK[1]+RYNEK[3]/2
    przod = [(1.12,3,'Tynk róż','szczyt'),(1.26,3,'Tynk żółty','attyka'),(1.04,4,'Tynk zieleń','szczyt'),(1.2,3,'Tynk błękit','kalenica'),(1.1,3,'Tynk krem','szczyt'),(1.24,4,'Tynk morela','attyka')]
    x = x0-.2
    for i,(w,n,mur,forma) in enumerate(przod):                  # the far side, which looks at us
        l = r.uniform(1.9,2.2)
        kamienica(Uklad(b,x+w/2,d1+l/2+.05*(i%2),0.),w-.012,l,n,mur,('Dachówka','Dachówka jasna','Dachówka stara')[i%3],forma,.47,None,(('wino','krem'),('zieleń','krem'),None,('czerwień','krem'),('złoto','krem'),None)[i])
        x += w
    lewa = [(1.3,3,'Tynk żółty','kalenica'),(1.24,3,'Tynk błękit','szczyt'),(1.4,4,'Tynk ochra','attyka'),(1.2,3,'Tynk róż','szczyt'),(1.36,3,'Tynk zieleń','kalenica'),(1.3,3,'Tynk krem','szczyt'),(1.2,3,'Tynk morela','kalenica')]
    for s,x,rzad in ((1,x0,lewa),(-1,x1,lewa[3:]+lewa[:3])):    # the two long sides
        d = d0+.3+(.0 if s > 0 else 4.6)
        for i,(w,n,mur,forma) in enumerate(rzad):
            if d+w > d1-.15:
                break
            l = r.uniform(1.8,2.1)
            kamienica(Uklad(b,x-s*(l/2+.04*(i%2)),d+w/2,0.,s*pi/2),w-.012,l,n,mur,('Dachówka jasna','Dachówka','Dachówka brąz')[i%3],forma,.47,None,(('zieleń','krem'),None,('wino','krem'),('złoto','krem'),None,('czerwień','krem'),None)[i])
            d += w
    gotowe(b,'Rynek')
    wolne.reserve(RYNEK[0],RYNEK[1]+.6,RYNEK[2]+4.6,RYNEK[3]+4.4,fixed=True)


rynek()
RATUSZ = (-7.9,9.2)
gotowe(ratusz(),'Ratusz').location = xyz(*RATUSZ,-.02)
KOSCIOL = (-5.25,2.95)
gotowe(szachulcowy(*KOSCIOL,-.02,pi/2-.09,.95),'Kościół szachulcowy')

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Zielona Góra')
miasto = bd.City('Zielona Góra',1222,near=15.,far=104.,top=HORYZONT+.057,level=-.03,turn=.31,shrink=.42,cell=(9.2,7.6),storey=.5,pitch=.36,haze=(.03,.32),start=8.4,paint=70.)


def postaw(parts, u, top, obrot, nazwa, k=1., haze=None, flood=0., przed=0., clear=.25):
    """Stand something in the town where its foot shows at (u, top) in the frame. przed keeps the view to it open for so many metres."""
    x, d = miasto.spot(u,top)
    miasto.put(parts,x,d,obrot,name=nazwa,scale=k,haze=haze,flood=flood,sink=.05,clear=clear)
    if przed:
        w = (max(v[0] for v in parts.vs)-min(v[0] for v in parts.vs))*.9
        miasto.reserve(x*(d-przed/2-lens.d)/(d-lens.d),d-przed/2,w,przed)
    return x, d


def fabryka():
    """The old wool mill: four storeys of red brick with rows of windows, a stair tower, sheds and the tall stack."""
    b = city_parts()
    m = 'Cegła fabryczna'
    w, l, h = 8.4,2.,2.7
    b.block(0,0,h/2-.1,w,l,h+.2,m)
    b.block(0,0,h+.06,w+.12,l+.12,.12,'Kamień')
    b.block(0,0,h+.17,w-.2,l-.2,.12,'Łupek')
    f = Uklad(b,0,-l/2)
    n = 15
    for j in range(n):
        u = ((j+.5)/n-.5)*w*.985
        for k in range(4):
            tafla(f,u,-.02,.16+k*.65,.34,.42,'Okno' if (3*j+5*k)%4 == 0 else 'Szyba')
        f.block(((j+1)/n-.5)*w*.985,-.03,h/2,.09,.08,h,m)
    t = Uklad(b,-w/2+.3,-l/2-.1)
    t.block(0,0,2.,1.1,1.1,4.,m)
    t.block(0,0,4.04,1.24,1.24,.14,'Kamień')
    dach_czterospadowy(t,1.1,1.1,4.1,.7,'Łupek',.05)
    for k in range(5):
        plaska(Uklad(t,0,-.55),luk(0,.3+.74*k,.34,.5),-.015,'Okno' if k%2 else 'Szyba')
    for i in range(7):                                          # sheds with north lights
        x = -w/2+2.+i*1.02
        b.add([(x,-3.6,.0),(x+1.,-3.6,.0),(x+1.,-3.6,.86),(x+.2,-3.6,1.36),(x,-3.6,.86),(x,-1.4,.0),(x+1.,-1.4,.0),(x+1.,-1.4,.86),(x+.2,-1.4,1.36),(x,-1.4,.86)],[(0,1,2,3,4)],m)
        b.face([(x+1.,-3.6,.86),(x+1.,-1.4,.86),(x+.2,-1.4,1.36),(x+.2,-3.6,1.36)],'Dachówka stara')
        b.face([(x+.2,-3.6,1.36),(x+.2,-1.4,1.36),(x,-1.4,.86),(x,-3.6,.86)],'Szyba')
        plaska(b,luk(x+.5,.12,.4,.5),-3.62,'Szyba')
    lathe(b,w/2+.9,.3,[(0,.62),(.7,.62),(.75,.44),(6.9,.27),(7.,.34),(7.2,.34)],m,10)
    return b


def zuzel():
    """The speedway stadium: a red oval of shale round a green field, a white fence, coloured stands and four floodlights.
    Its ground climbs away from us, so that the whole track shows over the roofs."""
    b = city_parts()
    def owal(r, z, a=2.2):
        p = [(a+r*cos(t),r*sin(t)) for t in (-pi/2+pi*i/12 for i in range(13))]+[(a-2*a*i/5,r) for i in range(1,5)]
        p += [(-a+r*cos(t),r*sin(t)) for t in (pi/2+pi*i/12 for i in range(13))]+[(-a+2*a*i/5,-r) for i in range(1,5)]
        return [(x,y,z+.3*(y+3.)) for x,y in p]
    def pas(A, B, m, gdzie=lambda y: True):
        n = len(A)
        for i in range(n):
            k = (i+1)%n
            if gdzie((A[i][1]+A[k][1])/2):
                b.face([A[i],A[k],B[k],B[i]],m if isinstance(m,str) else m[i%len(m)])
    b.face(owal(1.25,.1),'Murawa')
    pas(owal(2.5,.1),owal(1.32,.1),'Szlaka')
    pas(owal(1.32,.11),owal(1.25,.11),'Rama')
    pas(owal(2.5,.1),owal(2.5,.32),'Rama')
    pas(owal(2.56,.32),owal(2.5,.32),'Rama')
    pas(owal(3.7,-.9),owal(2.56,.3),'Murawa',lambda y: y < -.7)
    tyl = lambda y: y >= -.7
    for k in range(4):                                          # four tiers of seats
        r, z = 2.62+.22*k, .34+.165*k
        pas(owal(r,z+.12),owal(r,z),('Krzesła zielone','Krzesła żółte','Krzesła białe','Krzesła zielone','Krzesła białe'),tyl)
        pas(owal(r+.22,z+.165),owal(r,z+.12),'Kamień jasny',tyl)
    pas(owal(3.52,-1.6),owal(3.52,1.02),'Kamień jasny',tyl)
    pas(owal(3.6,1.5),owal(2.9,1.62),'Stal biała',lambda y: y > 2.8)
    pas(owal(3.55,1.),owal(3.6,1.5),'Łupek',lambda y: y > 2.8)
    for x,y in ((-5.2,-2.7),(5.2,-2.7),(-5.4,2.7),(5.4,2.7)):
        z = .3*(y+3.)
        b.vertical(x,y,-.4,z+3.6,.07,'Stal biała',.04,6)
        # Individual reflectors tilted down at the track. A solid emissive
        # panel here used to read as a white rectangle over the treetops.
        head = Uklad(b,x,y,z+3.7,-.32 if x>0 else .32)
        for side in (-1,1):
            head.tube((0,0,-.71),(side*.31,0,-.138),.028,'Stal biała',n=4)
            head.block(0,0,side*.129,.97,.082,.079,'Metal masztu')
            for col in range(-2,3):
                a = col*.201
                head.tube((a,.021,side*.129+.033),(a,-.102,side*.129-.016),
                          .067,'Metal masztu',.098,n=6)
                head.tube((a,-.104,side*.129-.017),(a,-.13,side*.129-.027),
                          .077,'Reflektor',n=6)
    for k,a in enumerate((.2,.5,.95,1.2)):                      # riders on the bend
        x, y = 2.2+1.95*cos(a), 1.95*sin(a)
        b.block(x,y,.24+.3*(y+3.),.2,.2,.24,('Strój czerwień','Strój granat','Strój krem','Strój złoto')[k])
    return b


surface('Murawa','79a24c',.9,texture=('5f873c',(1.6,1.6,1.6),.01))
surface('Szlaka','c4553a',.92,texture=('8c3626',(1.6,1.6,1.6),.01))
for nazwa,ton in (('Krzesła zielone','4f9a55'),('Krzesła żółte','f0c23f'),('Krzesła białe','f1efe6')):
    surface(nazwa,ton,.6)
surface('Metal masztu','5c6c76',.58,.2)
swiecace('Reflektor','f4f6ff','d9dde0',day=.1,evening=.6,dusk=2.6,night=3.,dawn=.8)


def wieza_braniborska():
    """The lookout tower with the observatory: a tall plastered octagon on a square foot, a gallery and a small dome with its slit."""
    b = city_parts()
    b.block(0,0,.5,1.7,1.7,1.2,'Tynk krem')
    b.block(0,0,1.14,1.84,1.84,.1,'Kamień jasny')
    plaska(Uklad(b,0,-.85),luk(0,.04,.4,.78),-.02,'Drewno')
    okr = lambda rows,m,n=8: lathe(b,0,0,[(z,r/cos(pi/n)) for z,r in rows],m,n,pi/n)
    okr([(1.15,.62),(4.9,.52)],'Tynk krem')
    for z in (2.3,3.5):
        okr([(z,.63),(z+.08,.63)],'Kamień jasny')
    for i in range(8):
        a = tau*i/8-pi/2
        for k,z in enumerate((1.6,2.75,3.95)):
            if (i+k)%2 == 0:
                f = Uklad(b,.6*cos(a),.6*sin(a),0,a+pi/2)
                plaska(f,luk(0,z,.16,.46),.0 if k == 0 else .03,'Mrok')
    okr([(4.8,.52),(5.,.74),(5.12,.76)],'Kamień jasny')
    for i in range(16):
        a = tau*i/16
        b.vertical(.7*cos(a),.7*sin(a),5.12,5.42,.02,'Żelazo',n=4)
    for i in range(16):
        a, c = tau*i/16, tau*(i+1)/16
        b.tube((.7*cos(a),.7*sin(a),5.42),(.7*cos(c),.7*sin(c),5.42),.022,'Żelazo',n=4)
    okr([(5.1,.46),(5.62,.46)],'Tynk biały',12)
    toczone(b,0,0,[(5.62,.52),(5.7,.52),(5.86,.49),(6.02,.4),(6.14,.25),(6.2,.06)],'Stal biała',14)
    b.add([(-.07,-.5,5.72),(.07,-.5,5.72),(.07,-.41,6.03),(.07,-.2,6.18),(-.07,-.2,6.18),(-.07,-.41,6.03)],[(0,1,2,5),(5,2,3,4)],'Mrok')
    return b


postaw(katedra(),-3.95,.4985,-.1,'Święta Jadwiga',1.,.05,.4,7.,.2)
postaw(baszta(),-5.7,.5185,.12,'Baszta',.95,.03,.4,2.)
postaw(fabryka(),9.6,.4845,.08,'Polska Wełna',.78,.1,.2,6.)
TOR = postaw(zuzel(),15.9,.4905,-.1,'Żużel',.95,.08,0.,14.)
for u,top,obrot,t in ((-13.2,.4745,.4,'needle'),(3.6,.4705,.3,'onion'),(12.6,.4715,-.3,'helm'),(-18.6,.4735,.3,'helm')):
    postaw(bd.church(4.2,1,wall='f3ead8',head=t,cap='6fae98' if t != 'needle' else '4a5260',roof='a9503b',clock=False,storeys=2),u,top,obrot,'Kościół',1.,flood=.3,przed=3.)


def dzielnica(x, d):
    u, r = x*lens.scale(d,miasto.base(d)), miasto.rng.random()
    if d < 46. and -13. < u < 3.:
        return 'old' if r < .8 else 'quarter' if r < .93 else 'park'
    if d < 34.:
        return 'villas' if r < .5 else 'copse' if r < .72 else 'park' if r < .84 else 'quarter'
    if d < 58.:
        return 'quarter' if r < .4 else 'villas' if r < .72 else 'park' if r < .86 else 'copse'
    if d < 80.:
        return 'estate' if r < .62 else 'copse' if r < .82 else 'quarter' if r < .9 else 'villas'
    return 'copse' if r < .6 else 'field' if r < .86 else 'villas'


miasto.fill(dzielnica,walls=('f1cf80','e9b4a0','b9d0a8','b4cede','f4e8cc','f8f3e8','e6bb82','dcd6ca'),roofs=('b8503a','a2452f','c4604a','8e4a3a','6e6464'),old=('gable','gabled','gable','gabled'),roof=('gable','hip','flat'),
            rise=.44,slabs=(4,5,5,5,8),where=lambda x,d: d > koniec(x)-(1.2 if x > 11. else -.3),fit=True,apron=.4,lamps=4,lit=.32,glow=.6,leafy=1.05,pines=.0,paving='b3a898',lawn='7f9b52',crops=('c9b86a','8fa955','b8ad62','77964b'))
miasto.stats()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Równina i Odra')


def horyzont():
    """From the back: the end of the plain, far pine woods with wind turbines, the meadows of the Odra, the river, woods and sandy hills."""
    h, spok = HORYZONT, dict(detail=.7,sky=.2)
    bd.hills('Kraniec równiny',[(-34,.17),(-25,.23),(-17,.16),(-9,.21),(-2,.15),(6,.2),(13,.15),(21,.22),(34,.17)],d=210.,foot=h+.0046,haze=.5,seed=3,woods=('5b8fc0','74a5cd'),canopy=.0,**{**spok,'detail':.35})
    dalekie = bd.hills('Bory za Odrą',[(-34,.24),(-27,.32),(-19,.2),(-12,.3),(-6,.22),(0,.27),(5,.2),(10,.3),(17,.22),(24,.33),(34,.25)],d=196.,foot=h+.0094,haze=.3,seed=11,woods=('2a6a52','4f8f63'),canopy=.03,**{**spok,'detail':.5})
    for i,(u,k) in enumerate(((-13.6,1.05),(-12.2,.95),(-11.1,1.1),(-1.9,.95),(-.6,1.05),(.5,.9),(6.6,1.1),(7.7,.95),(9.1,1.05),(16.8,1.),(18.2,1.1),(19.3,.95))):
        x, d, z = dalekie.crest(u)
        bd.put(bd.turbine(k/lens.scale(d),angle=.3+.8*i),'Wiatrak',x,d,z-.06,.1*(i%3-1),haze=.3,paint=True)
    bd.hills('Łęgi',[(-34,.4),(-20,.38),(-6,.42),(8,.38),(20,.42),(34,.4)],d=182.,foot=h+.0205,haze=.26,seed=21,woods=('86ad58','b4c46e'),canopy=.0,detail=.45,sky=.14)
    odra()
    bd.hills('Bór sosnowy',[(-34,.42),(-28,.3),(-23,.44),(-18,.24),(-13.6,.3),(-11.6,.12),(-8.,.08),(-5.6,.3),(-3.6,.34),(-1.8,.1),(.8,.06),(3.4,.3),(5.6,.1),(9.6,.07),(12.4,.34),(17,.26),(22,.42),(34,.36)],
             d=158.,foot=h+.0285,haze=.22,seed=33,woods=('2c5a45','4a7852'),canopy=.075,detail=.65,mist=.08)
    bd.hills('Piaszczyste wzgórza',[(-34,.2),(-24,.1),(-21,.32),(-17.6,.06),(-10,.05),(-7.4,.3),(-4.6,.05),(5.6,.05),(8.2,.34),(11.,.06),(14.6,.05),(18.4,.4),(22,.1),(34,.3)],d=140.,foot=h+.0355,haze=.18,seed=40,woods=('e0c283','a9b465'),canopy=.0,detail=.6,mist=.06,lights=(26,-26,26))
    bd.hills('Las Piastowski',[(-34,.75),(-28,.62),(-23,.7),(-18,.5),(-13,.3),(-9.6,.2),(-6.4,.34),(-3.,.22),(0,.3),(4,.24),(7,.3),(10,.2),(13.4,.42),(17.6,.5),(22,.72),(27,.6),(34,.7)],d=122.,foot=h+.0475,haze=.13,seed=52,woods=('2f5f3c','5b8648'),canopy=.13,detail=.75,mist=.06)


def odra():
    """The river as a silver band across the meadows, with poplars on its banks and the long bridge."""
    g = bd._Graph(surface('Odra','6f8fa6',.2))
    ton = g.node('RGB')
    for f,m in moments:
        key(ton.outputs[0],'default_value',color(dict(day='c3e2f6',evening='ffcfa0',dusk='b3abd0',night='5b74b4',dawn='f4dcd8')[m]),f)
    out = g.node('Emission',ton.outputs[0],1.)
    g.nt.links.new(out.outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])
    d, us = 171., np.linspace(-33.,33.,221)
    mid = HORYZONT+.0158+.0016*np.sin(.33*us+.6)+.0009*np.sin(.83*us+2.)
    pol = .0021+.0006*np.sin(.47*us+1.7)+.0003*np.sin(1.7*us)
    vs, fs = [], []
    for u,m,p in zip(us.tolist(),mid.tolist(),pol.tolist()):
        for t in (m+p,m-p):
            x, z = lens.at(u,t,d)
            vs.append(xyz(x,d,z))
    fs = [(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(us)-1)]
    ob = mesh('Valley • Odra',vs,fs,'Odra',True)
    ob.visible_shadow = False
    r, b = Random(5), city_parts()
    for _ in range(150):                                        # poplars and willows in loose rows
        u = r.gauss(r.choice((-26.,-15.,-10.5,-2.,1.4,8.4,14.,21.)),1.5)
        t = float(np.interp(u,us,mid+pol))+r.uniform(.0004,.0022)
        x, z = lens.at(u,t,169.)
        a = r.uniform(.12,.24)/lens.scale(169.)
        s = a*(.16 if r.random() < .7 else .4)
        lathe(b,x,169.,[(z-.02,.4*s),(z+.35*a,s),(z+.8*a,.7*s),(z+a,.05*s)],r.choice(('4f7a4c','6b9152','3f6a48')),5)
    bd.veil(b,.3)
    b.draw('Valley • Topole',0,0,0).visible_shadow = False
    u = 8.15
    x, z = lens.at(u,float(np.interp(u,us,mid))+.0002,168.)
    bd.put(bd.bridge(4.6/lens.scale(168.),.46/lens.scale(168.),'arch',tone='e8e6de',stone='cfc6b6',width=.4,spans=3,deck=.42,lights=True),'Most',x,168.,z-.1,.03,haze=.2,paint=True)


horyzont()

# ---------------------------------------------------------------------------------------------------------------------
group('30  •  Winnica')
ODCIENIE = ('466428','5d8733','7ba243','9bbb58','b6cb6c',                       # 0-4 green vines
            '8f7f2a','bfa239','dcbb4c','ecd170',                                 # 5-8 golden vines
            '74272a','a4382d','c9552f','e0843f',                                 # 9-12 red vines
            '2f5634','487a40','6c9a4c','92b45c',                                 # 13-16 broad-leaved trees
            '2c4c38','3f6a48','5b8455',                                          # 17-19 pines
            '6b8a44','8ea653','b9b765','d2c47e',                                 # 20-23 grass
            '6f9a4a','a7b64c','d8b94a','c98f3c')                                 # 24-27 birches and limes in September
KWIATY = ('2c2850','423c78','67629c','8a86b4',                                   # 0-3 blue grapes
          'a9a33c','cabd52','e6da86',                                            # 4-6 yellow grapes
          'd23b4a','ee8fa3','f7f0e4','f4bd45','8d5bb0','e8703a','4d7a3c')        # 7-13 roses and other flowers
sztuka, GORA = np.random.default_rng(1852), np.array((0.,0.,1.))
MAT_LISCI, MAT_KWIATOW = [foliage('Liść '+h,h) for h in ODCIENIE], [foliage('Kwiat '+h,h) for h in KWIATY]
liscie, grona, pnie = Batch(MAT_LISCI), Batch(MAT_KWIATOW), city_parts()
ZIELONA, ZLOTA, CZERWONA = (0,1,2,3,4), (5,2,6,7,8), (9,9,10,11,12)


def dodaj(partia, rogi, odcienie):
    """Add leaves given as an array (n, 4, 3) in camera-local metres."""
    od, n = len(partia.vs), len(rogi)
    p = rogi.reshape(-1,3)
    partia.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    partia.fs.extend((k,k+1,k+2,k+3) for k in range(od,od+4*n,4))
    partia.ids.extend(np.asarray(odcienie).tolist())


def grono(c, r, odcien):
    """A bunch of grapes: a small pointed body of five sides that hangs from c, or of four plain ones farther away."""
    x, d, z = c
    a0 = sztuka.uniform(0,tau)
    if d > -25. or abs(x) > 12.:
        w = [xyz(x+r*cos(a0+tau*i/4),d+r*sin(a0+tau*i/4),z-.55*r) for i in range(4)]
        for i in range(4):
            grona.face([xyz(x,d,z-2.4*r),w[(i+1)%4],w[i]],odcien[i%2])
            grona.face([w[i],w[(i+1)%4],xyz(x,d,z)],odcien[1+(i+1)%(len(odcien)-1)])
        return
    kregi = [[xyz(x+r*q*cos(a0+tau*i/5),d+r*q*sin(a0+tau*i/5),z-r*h) for i in range(5)] for h,q in ((0.,.45),(.55,1.),(1.45,.7))]
    dno = xyz(x,d,z-2.4*r)
    for k,(a,b) in enumerate(zip(kregi,kregi[1:])):
        for i in range(5):
            grona.face([b[i],b[(i+1)%5],a[(i+1)%5],a[i]],odcien[(i+k)%len(odcien)])
    for i in range(5):
        grona.face([dno,kregi[2][(i+1)%5],kregi[2][i]],odcien[i%2])
    grona.face(kregi[0],odcien[-1])


def krzew_winny(x, d, z, kier, dl, nach, s, paleta, winogrona, ile, bok):
    """One vine on its wires. kier is the direction of the row, dl its length, nach the slope, s metres for a real metre, bok the side towards us."""
    span = TreeSpan(x,d,z,liscie,grona,pnie)
    e = np.array((cos(kier),sin(kier),nach))
    e /= np.linalg.norm(e)
    w = np.array((-sin(kier),cos(kier),0.))*bok
    P0 = np.array((x,d,z))
    pnie.tube(tuple(P0-GORA*.08*s),tuple(P0+GORA*.62*s+e*.05*s),.045*s,'Pień',.035*s,3)
    # A dark core that keeps the light from shining through the wall of leaves.
    g, r = .62+.06*sztuka.random(), []
    for t in (-.5,.5):
        r.append([P0+e*dl*t+w*u*s+GORA*h*s for u,h in ((-.1,.52),(-.19,.95),(-.04,1.52),(.04,1.52),(.19,.95),(.1,.52))])
    for i in range(5):
        liscie.face([xyz(*r[0][i]),xyz(*r[0][i+1]),xyz(*r[1][i+1]),xyz(*r[1][i])],paleta[0])
    n = ile
    t, h = sztuka.uniform(-.54,.54,n), sztuka.random(n)**.85
    b = np.where(sztuka.random(n) < .68,1.,-1.)
    q = P0+e*(t*dl)[:,None]+w*(b*(.27-.15*h)*sztuka.uniform(.8,1.25,n)*s)[:,None]+GORA*((.5+1.25*h+.09*np.sin(9.*t+x))*s)[:,None]
    nor = unit(w*(b*(1.-.55*h))[:,None]+GORA*(.2+.95*h)[:,None]+sztuka.uniform(-.25,.25,(n,3)))
    osb = unit(np.cross(np.broadcast_to(e,nor.shape),nor))
    a = sztuka.uniform(-.7,.7,n)[:,None]
    f, o = unit(e*np.cos(a)+osb*np.sin(a)), None
    o = np.cross(nor,f)
    k = (sztuka.uniform(.13,.2,n)*s)[:,None]
    dodaj(liscie,np.stack((q-f*k*.95-o*k*.25,q-o*k*.95,q+f*k*.95-o*k*.25,q+o*k*.95),1),
          np.array(paleta)[np.where(h < .2,sztuka.integers(0,2,n),np.where(h < .65,sztuka.integers(1,4,n),sztuka.integers(2,5,n)))])
    m = max(1,round(dl/s*(1.9 if d < -25. else 1.6)))                                  # bunches below the leaves, most of them on our side
    for i in range(m):
        v = 1. if sztuka.random() < .8 else -1.
        c = P0+e*dl*((i+sztuka.uniform(.15,.85))/m-.5)+w*v*sztuka.uniform(.2,.29)*s+GORA*sztuka.uniform(.55,.95)*s
        grono(c.tolist(),sztuka.uniform(.1,.135)*s,winogrona)
    span.finish()


def odmiana(k, d, x):
    """Leaves and grapes of row k: each plot has its own vines and its own hour of autumn."""
    lewo = x < ALEJA.at(ALEJA.przy(d))[0]
    if lewo:
        i = (k+60)//3%4
        return ((ZIELONA,(4,5,6)),(ZLOTA,(4,5,6)),(ZIELONA,(0,1,2,3)),(CZERWONA,(0,1,2,3)))[i]
    if x < 50. and d > -26.5+.1*(x-8.):                         # the plot below the terrace
        i = (k+60)//4%3
        return ((ZLOTA,(4,5,6)),(CZERWONA,(0,1,2,3)),(ZIELONA,(4,5,6)))[i]
    i = (k+61)//3%3
    return ((ZIELONA,(0,1,2,3)),(ZLOTA,(4,5,6)),(CZERWONA,(0,1,2,3)))[i]


konce_rzedow, slupki = [], city_parts()                         # the heads of the rows


def rzedy():
    ile = 0
    for k in range(-45,46):
        kat = k*KROK
        c, s_ = cos(kat), sin(kat)
        rr = np.arange(17.,76.,.12)
        X, D = SRODEK[0]+rr*s_, SRODEK[1]-rr*c
        dobre = (uprawa(X,D) > .28)&(D > -57.)&(np.abs(X) < np.vectorize(lens.reach)(D)+1.6)&(D < 0.)
        ciecia = np.flatnonzero(np.diff(np.concatenate([[0],dobre.astype(int),[0]])))
        for a,b in zip(ciecia[::2],ciecia[1::2]):
            r0, r1 = float(rr[a]), float(rr[b-1])
            if r1-r0 < 1. or SRODEK[1]-r0*c < -45.:
                continue
            r, i = r0, 0
            while r < r1-.25:
                sk = skala(SRODEK[1]-r*c)
                dl = min(1.35*sk,r1-r)
                m = r+dl/2
                x, d = SRODEK[0]+m*s_, SRODEK[1]-m*c
                z, z1 = grunt(x,d), grunt(x+s_*.4,d-c*.4)
                paleta, winogrona = odmiana(k,d,x)
                blisko = d < -26. and abs(x) < 13.
                krzew_winny(x,d,z,atan2(-c,s_),dl*1.04,(z1-z)/.4,sk,paleta,winogrona,round((58 if blisko else 44 if abs(x) < 14. else 34)*dl/(1.35*sk)),1. if x < 0. else -1.)
                if i%4 == 2:
                    slupki.vertical(x+.1,d,z-.1,z+1.92*sk,.036*sk,'Drewno stare',n=4)
                r, i, ile = r+dl, i+1, ile+1
            for r,e in ((r0,-1),(r1,1)):
                x, d = SRODEK[0]+(r+.12*e)*s_, SRODEK[1]-(r+.12*e)*c
                z, sk = grunt(x,d), skala(d)
                slupki.vertical(x,d,z-.1,z+2.*sk,.055*sk,'Drewno',n=6)
                g = SRODEK[0]+(r+.12*e+.8*sk*e)*s_, SRODEK[1]-(r+.12*e+.8*sk*e)*c
                slupki.tube((x,d,z+1.75*sk),(*g,grunt(*g)-.03),.014*sk,'Żelazo',n=3)
                konce_rzedow.append((x,d,z,sk,e,k))
    print('KRZEWY',ile,'liście',2*len(liscie.fs),'grona',len(grona.fs),flush=True)


rzedy()
gotowe(slupki,'Słupki winnicy')


def posadzone(co, breeze=.3):
    """Hand over what has been planted so far."""
    if liscie.fs:
        liscie.flush('Crown clusters • '+co)['breeze'] = breeze
    if grona.fs:
        grona.flush('Terrace flowers • '+co)['breeze'] = .16
    if pnie.vs:
        pnie.draw('Bark • '+co,0,0,0)
        pnie.__init__()


posadzone('winorośl',.26)

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Winobranie')
for nazwa,ton,cien in (('Winogrona ciemne','4b3f7c','2f2856'), ('Winogrona jasne','d2c552','a3993a'), ('Girlanda','4f7f35','345a27'), ('Laur','6d8f3c','4b6a2a'), ('Broda','cfc4b4','9f9383')):
    surface(nazwa,ton,.62,texture=(cien,(9.,9.,9.),.02))
for nazwa,ton,cien in (('Koń siwy','efe8da','cfc4b2'), ('Koń gniady','8a5232','613821'), ('Koń kasztan','a8683c','7a4727')):
    surface(nazwa,ton,.55,texture=(cien,(3.,3.,3.),.004))
surface('Wino','5d1a30',.25)
surface('Szkło butelek','35553a',.2)
KOLORY = ('wino','czerwień','złoto','zieleń','granat','błękit','róż','fiolet')
WLOSY = ('Drewno stare','Mrok','Skóra rzemień','Drewno jasne','Słoma')


def realny(b, x, d, obrot=0., k=1., z=None):
    """Axes in real metres for something that stands at (x, d). obrot is where it looks: 0 to the right, pi/2 away from us."""
    return Uklad(b,x,d,grunt(x,d) if z is None else z,obrot,k*skala(d))


def postac(q, stroj, dol='Strój brąz', rekaw=None, spodnica=None, lamowka=None, fartuch=None, wlosy='Drewno stare', rece=None, czapka=None, wianek=None, siedzi=False, krok=.12, w=0., skora='Skóra', brzuch=0.):
    """A person of 1.72 m who looks along u. rece are the places of the right and the left hand, spodnica the colour of a long skirt."""
    j = w+(.45 if siedzi else .88)
    if siedzi:
        for v in (-.11,.11):
            czlon(q,((0,v,j+.05),(.44,1.1*v,j+.07),(.5,1.1*v,j-.4)),(.11,.09,.06),spodnica or dol,4)
    elif spodnica:
        toczone(q,0,0,[(w+.1,.36),(w+.4,.27),(w+.74,.17),(j+.12,.125)],spodnica,8,pi/8,caps=False)
        for v in (-.1,.1):
            q.block(.06,v,w+.06,.22,.09,.12,'Skóra rzemień')
        if lamowka:
            toczone(q,0,0,[(w+.09,.372),(w+.22,.336)],lamowka,8,pi/8,caps=False)
        if fartuch:
            q.face([(.33,-.12,w+.18),(.33,.12,w+.18),(.15,.07,j+.05),(.15,-.07,j+.05)][::-1],fartuch)
    else:
        for v,s in ((-.1,1),(.1,-1)):
            czlon(q,((0,v,j+.05),(s*krok*.6,1.1*v,j-.4),(s*krok,1.2*v,w)),(.1,.075,.06),dol,4)
        toczone(q,0,0,[(j-.28,.19),(j-.05,.17),(j+.12,.125)],stroj,7,.3,stretch=1.2,caps=False)
    toczone(q,0,0,[(j+.08,.12),(j+.3,.13),(j+.5,.13),(j+.6,.05)],stroj,7,.3,stretch=1.42,caps=False)
    if brzuch:
        kula(q,(.05+.4*brzuch,0,j+.2),.13+brzuch,stroj,8,.2+.6*brzuch)
    for i,v in enumerate((-1,1)):
        m = (rece or ((.2,-.27,j+.06),(.12,.28,j+.03)))[i]
        o = (0,.2*v,j+.52)
        czlon(q,(o,((o[0]+m[0])/2-.02,(o[1]+m[1])/2+.09*v,(o[2]+m[2])/2-.04),m),(.062,.054,.045),rekaw or stroj,4)
        q.block(m[0],m[1],m[2],.075,.07,.085,skora)
    toczone(q,.01,0,[(j+.55,.05),(j+.64,.075),(j+.72,.105),(j+.8,.11),(j+.86,.08)],skora,7)
    toczone(q,-.03,0,[(j+.68 if not spodnica else j+.56,.1),(j+.8,.118),(j+.88,.092),(j+.92,.03)],wlosy,7)
    if czapka:
        toczone(q,-.01,0,[(j+.84,.21),(j+.865,.215),(j+.885,.125),(j+.99,.09),(j+1.,.02)],czapka,8)
    if wianek:
        toczone(q,0,0,[(j+.81,.125),(j+.85,.15),(j+.89,.12)],'Girlanda',8,caps=False)
        for a in (-1.,0.,1.):
            q.block(.145*cos(a),.145*sin(a),j+.86,.06,.06,.06,wianek)


LUDZIE = [city_parts() for _ in range(4)]                       # people in front, in the middle, behind and on the terrace
ilu = [0]


def ktos(x, d, wzrok=0., z=None, k=1., r=los, **jak):
    """Somebody in clothes of their own at (x, d). wzrok is where they look."""
    pani = jak.pop('pani',r.random() < .5)
    kolor = r.choice(KOLORY)
    jak.setdefault('stroj','Strój '+r.choice(KOLORY+('krem','krem')))
    if pani:
        jak.setdefault('spodnica','Strój '+kolor)
    jak.setdefault('dol',r.choice(('Strój brąz','Strój granat','Drewno stare','Strój granat')))
    jak.setdefault('wlosy',r.choice(WLOSY))
    if not pani and r.random() < .35:
        jak.setdefault('czapka',r.choice(('Słoma','Strój brąz','Słoma')))
    ilu[0] += 1
    postac(realny(LUDZIE[3 if z is not None else 0 if d < -30. else 1 if d < -16. else 2],x,d,wzrok,k*r.uniform(.96,1.05),z),**jak)


def kolo(q, u, v, z, r, m='Drewno', szpryca='Drewno jasne', n=14):
    """A spoked wheel with an iron tyre in the plane v = const."""
    R = [[(u+a*cos(tau*i/n),v+b,z+a*sin(tau*i/n)) for i in range(n)] for a,b in ((r,-.05),(r,.05),(.84*r,.05),(.84*r,-.05))]
    for k,(a,b) in enumerate(zip(R,R[1:]+R[:1])):
        q.add(a+b,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],'Żelazo' if k == 0 else m)
    for i in range(5):
        c, s = .86*r*cos(pi*i/5), .86*r*sin(pi*i/5)
        belka(q,(u-c,v,z-s),(u+c,v,z+s),.045,.05,szpryca)
    q.block(u,v,z,.2*r+.05,.17,.2*r+.05,m)


def beczka(q, u, v, w=0., r=.27, h=.8, m='Klepka', wieko='Klepka ciemna'):
    """A standing barrel."""
    toczone(q,u,v,[(w,.82*r),(w+.25*h,.97*r),(w+.5*h,r),(w+.75*h,.97*r),(w+h,.82*r),(w+h-.03,.72*r)],m,10)
    for t in (.1,.3,.68,.88):
        s = 1.-.18*(2*t-1)**2
        lathe(q,u,v,[(w+(t-.028)*h,(s+.012)*r),(w+(t+.028)*h,(s+.012)*r)],'Żelazo',10,caps=False)


def beczka_lezaca(q, u0, u1, v, z, r, m='Klepka', n=16, obrecze='Miedź'):
    """A barrel that lies along u, with hoops and a sunken head at both ends."""
    os = [(t,r*(1.-.17*(2*t-1)**2)) for t in (0.,.16,.33,.5,.67,.84,1.)]
    P = lambda t,a: [(u0+(u1-u0)*t,v+a*cos(tau*i/n),z+a*sin(tau*i/n)) for i in range(n)]
    od = len(korzen(q).fs)
    for (t,a),(s,b) in zip(os,os[1:]):
        q.add(P(t,a)+P(s,b),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    gladkie(q,od,len(korzen(q).fs)-od)
    for t,e in ((0.,-1),(1.,1)):
        g = P(t+.025*(-e),.83*r*.93)
        q.face(g if e > 0 else g[::-1],'Klepka ciemna')
        a, b = P(t,.83*r), g
        q.add(a+b,[(i,(i+1)%n,n+(i+1)%n,n+i)[::e] for i in range(n)],m)
    for t in (.05,.24,.76,.95):
        a = r*(1.-.17*(2*t-1)**2)+.018*r
        q.add(P(t-.02,a)+P(t+.02,a),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],obrecze)


def kisc(q, c, r, m='Winogrona ciemne'):
    """A big bunch of grapes: a pointed body with single berries round it, and a leaf on top."""
    u, v, w = c
    toczone(q,u,v,[(w-2.3*r,.18*r),(w-1.5*r,.62*r),(w-.7*r,.95*r),(w-.1*r,.9*r),(w+.15*r,.3*r)],m,7)
    for i in range(9):
        a, t = 2.39996*i, (i+.5)/9
        g = r*(.98-.62*abs(t-.25)*1.1)
        kula(q,(u+g*cos(a),v+g*sin(a),w-2.*r*t),.3*r,m,5)
    for a in (.4,2.6):
        q.face([(u,v,w+.2*r),(u+.9*r*cos(a)-.5*r*sin(a),v+.9*r*sin(a)+.5*r*cos(a),w+.35*r),(u+1.5*r*cos(a),v+1.5*r*sin(a),w+.05*r),(u+.9*r*cos(a)+.5*r*sin(a),v+.9*r*sin(a)-.5*r*cos(a),w+.35*r)],'Laur')


def girlanda(q, punkty, r=.06, kwiaty=('Strój czerwień','Strój złoto','Strój krem'), co=1):
    """A rope of leaves with flowers along the given points."""
    czlon(q,punkty,[r]*len(punkty),'Girlanda',5)
    for i,p in enumerate(punkty[::co]):
        q.block(p[0],p[1]-.6*r,p[2]+.3*r,1.9*r,1.9*r,1.9*r,kwiaty[i%len(kwiaty)])


def zwis(a, b, dol, n=6):
    """Points of a rope that hangs between a and b."""
    return [tuple(p+(o-p)*i/n-(dol*4*(i/n)*(1-i/n) if e == 2 else 0.) for e,(p,o) in enumerate(zip(a,b))) for i in range(n+1)]


STOI = (((-.85,-.17,1.22),(-.82,-.19,.78),(-.98,-.19,.44),(-.94,-.19,.1)), ((-.85,.17,1.22),(-.72,.19,.78),(-.86,.19,.44),(-.76,.19,.1)),
        ((.72,-.16,1.14),(.82,-.17,.72),(.84,-.17,.42),(.96,-.17,.12)), ((.72,.16,1.14),(.76,.17,.7),(.68,.17,.4),(.62,.17,.1)))


def kon(q, siersc, grzywa, uprzaz='Strój wino', ogon=(-1.6,0.,.62)):
    """A walking draught horse, 1.6 m at the withers, that looks along u, with collar, girth and blanket."""
    czlon(q,((-1.14,0,1.34),(-.98,0,1.31),(-.58,0,1.25),(0.,0,1.21),(.5,0,1.25),(.84,0,1.36),(1.02,0,1.43)),((.1,.14),(.28,.33),(.33,.37),(.34,.38),(.31,.38),(.24,.31),(.14,.2)),siersc,10)
    czlon(q,((.7,0,1.42),(1.,0,1.78),(1.26,0,2.06)),((.18,.33),(.135,.24),(.105,.17)),siersc,8)
    czlon(q,((1.17,0,2.14),(1.37,0,2.02),(1.63,0,1.76),(1.75,0,1.63)),((.085,.115),(.115,.17),(.08,.105),(.066,.08)),siersc,8)
    for v in (-.07,.07):
        q.tube((1.21,v,2.17),(1.18,1.35*v,2.36),.045,siersc,.01,4)
    grz = [(.72,1.72),(1.,2.04),(1.2,2.26),(1.29,2.22),(1.08,1.92),(.86,1.62)]
    q.add([(u,v,w) for v in (-.045,.045) for u,w in grz],[tuple(range(6)),tuple(range(11,5,-1))]+[(i,6+i,6+(i+1)%6,(i+1)%6) for i in range(6)],grzywa)
    czlon(q,((-1.1,0,1.44),(-1.32,0,1.36),(-1.5,.02,1.05),ogon),(.05,.09,.11,.03),grzywa,6)
    for i,p in enumerate(STOI):
        g = .17 if i < 2 else .13
        czlon(q,p,(g,.09,.06,.065),siersc,6)
        q.block(p[-1][0]+.03,p[-1][1],.06,.17,.14,.12,'Mrok')
    # Harness: a padded collar, a girth and a blanket with a golden hem.
    czlon(q,((.78,0,1.04),(.7,-.3,1.3),(.72,-.25,1.66),(.76,0,1.84),(.72,.25,1.66),(.7,.3,1.3),(.78,0,1.04)),(.06,.075,.075,.06,.075,.075,.06),uprzaz,5)
    for m,a,b in ((uprzaz,.42,.4),('Strój złoto',.445,.05)):
        for s in (-1,1):
            f = [(-.62,s*a,.98 if m == uprzaz else .93),(.34,s*a,.98 if m == uprzaz else .93),(.34,s*a,.98+b*.5),(-.62,s*a,.98+b*.5)]
            q.face(f if s < 0 else f[::-1],m)
    for s in (-1,1):
        f = [(-.62,s*.42,1.17),(.34,s*.42,1.17),(.34,s*.2,1.58),(-.62,s*.2,1.6)]
        q.face(f if s < 0 else f[::-1],uprzaz)
    q.face([(-.62,-.2,1.6),(.34,-.2,1.58),(.34,.2,1.58),(-.62,.2,1.6)],uprzaz)
    for s in (-1,1):
        q.tube((.7,s*.32,1.3),(-1.9,s*.4,.95),.022,'Skóra rzemień',n=3)
        q.tube((1.62,s*.1,1.76),(.72,s*.26,1.72),.016,'Skóra rzemień',n=3)
    q.block(1.36,0,2.06,.05,.26,.05,uprzaz)
    toczone(q,1.2,0,[(2.2,.03),(2.34,.09),(2.5,.06),(2.6,.01)],'Strój czerwień',6)


def bachus(q, m=None, reka=(.42,-.62,1.92), druga=(.42,.5,1.05), siedzi=True, w=0.):
    """The god of wine: a round man with a beard, a toga, a wreath of laurel, a goblet and grapes. m makes him of one material."""
    t = lambda nazwa: m or nazwa
    j = w+(.45 if siedzi else .82)
    nogi = ((0,.13,j+.08),(.5,.24,j+.1),(.58,.26,j-.38)) if siedzi else ((0,.13,j+.05),(.08,.17,j-.38),(.02,.18,w))
    for s in (-1,1):
        czlon(q,[(a,s*v,c) for a,v,c in nogi],(.17,.12,.085),t('Skóra'),6)
        q.block(nogi[-1][0]+.07,s*nogi[-1][1],nogi[-1][2]-.02,.27,.12,.1,t('Skóra rzemień'))
    toczone(q,0,0,[(j-.12,.34),(j+.1,.37),(j+.34,.36),(j+.56,.29),(j+.68,.12)],t('Strój krem'),10,stretch=1.1)      # a big belly under the toga
    kula(q,(.17,0,j+.2),.29,t('Strój krem'),10,.27)
    czlon(q,((-.2,.36,j+.6),(.16,.2,j+.56),(.38,-.06,j+.3),(.26,-.36,j+.0),(-.1,-.38,j-.1)),(.1,.1,.09,.1,.08),t('Strój wino'),6)     # the sash
    czlon(q,((-.24,.3,j+.62),(-.36,.0,j+.2),(-.4,-.08,j-.2)),((.16,.05),(.42,.06),(.5,.05)),t('Strój wino'),6)
    for s,h in ((-1,reka),(1,druga)):
        o = (0,.31*s,j+.55)
        czlon(q,(o,((o[0]+h[0])/2,(o[1]+h[1])/2+.13*s,(o[2]+h[2]+w)/2-.05),(h[0],h[1],h[2]+w)),(.105,.09,.065),t('Skóra'),6)
        kula(q,(h[0],h[1],h[2]+w),.08,t('Skóra'),6)
    kula(q,(.02,0,j+.88),.165,t('Skóra'),9,.19)
    kula(q,(.12,0,j+.78),.13,t('Broda'),8,.17)
    kula(q,(.18,0,j+.9),.036,t('Skóra ogorzała'),5)
    for i in range(11):                                         # the wreath
        a = tau*i/11
        c, s = cos(a), sin(a)
        q.face([(.02+.15*c,.15*s,j+.95),(.02+.23*c-.06*s,.23*s+.06*c,j+1.),(.02+.25*c,.25*s,j+1.12),(.02+.23*c+.06*s,.23*s-.06*c,j+1.)],t('Laur'))
    toczone(q,.02,0,[(j+.93,.16),(j+.98,.2),(j+1.03,.16)],t('Girlanda'),9,caps=False)
    u, v, z = reka[0],reka[1],reka[2]+w
    toczone(q,u,v,[(z+.02,.07),(z+.05,.02),(z+.14,.025),(z+.2,.09),(z+.38,.12)],t('Złoto'),8,caps=False)      # the goblet
    q.face([(u+.105*cos(tau*i/8),v+.105*sin(tau*i/8),z+.35) for i in range(8)],t('Wino'))
    kisc(q,(druga[0]+.02,druga[1]+.02,druga[2]+w),.13,t('Winogrona ciemne'))


def rydwan(b, s):
    """The carriage of the parade: a huge barrel on four wheels with the god of wine on top, drawn by two greys."""
    x, d, kat = ALEJA.at(s)
    q = realny(b,x,d,kat,1.22)
    for u in (-1.25,1.2):
        for v in (-.9,.9):
            kolo(q,u,v,.52,.52,'Strój czerwień','Strój złoto')
        q.block(u,0,.52,.12,1.8,.12,'Drewno')
    q.block(0,0,.78,3.7,1.5,.14,'Drewno')
    for v in (-.77,.77):
        q.block(0,v,.8,3.74,.06,.26,'Strój czerwień')
        q.block(0,v*1.03,.8,3.74,.03,.07,'Strój złoto')
        girlanda(q,[p for i in range(5) for p in zwis((-1.75+.7*i,v*1.09,.92),(-1.05+.7*i,v*1.09,.92),.24,4)[:4 if i < 4 else 5]],.055,co=2)
    beczka_lezaca(q,-1.45,1.4,0.,1.82,1.02)
    for u in (-.95,.9):                                         # the cradle
        for v in (-.62,.62):
            belka(q,(u,v,.8),(u,v*1.25,1.45),.14,.12,'Drewno')
    kisc(q,(1.42,0,2.2),.27,'Winogrona ciemne')                 # carved grapes on the head of the barrel
    toczone(q,.9,0,[(2.62,.05),(2.78,.05),(2.8,.09),(2.86,.09)],'Drewno',6)
    girlanda(q,[(1.4+.04*cos(3*a),.86*cos(a),1.82+.86*sin(a)) for a in [tau*i/12 for i in range(13)]],.06,co=2)
    q.block(-.32,0,2.86,.95,.86,.18,'Strój czerwień')           # his seat
    q.block(-.78,0,3.3,.12,.92,.95,'Strój czerwień')
    q.block(-.78,0,3.8,.15,1.02,.1,'Strój złoto')
    bachus(Uklad(q,-.3,0,2.86,0.,1.25))
    luk_ = [(-1.05,1.0*cos(pi*i/10),2.3+2.45*sin(pi*i/10)) for i in range(11)]
    girlanda(q,luk_,.085,('Strój złoto','Strój czerwień','Winogrona ciemne'))
    for i in (2,4,6,8):
        kisc(q,(luk_[i][0],luk_[i][1]*.93,luk_[i][2]-.08),.12,('Winogrona jasne','Winogrona ciemne')[i//2%2])
    for v,m in ((-.55,'Strój krem'),(.5,'Strój złoto')):        # two girls with baskets on the back of the carriage
        postac(Uklad(q,-1.62,v,.86,(1. if v > 0 else -1.)*pi/2,.92),m,spodnica='Strój '+('wino' if v < 0 else 'zieleń'),wianek='Strój czerwień',rece=((.3,-.2,1.02),(.3,.2,1.02)))
    q.tube((1.8,0,.72),(5.6,0,.92),.045,'Drewno',n=5)
    for v in (-.52,.52):
        kon(Uklad(q,4.05,v,0,0.,1.02),'Koń siwy','Broda')
        girlanda(Uklad(q,4.05,v,0,0.,1.02),[(.86,.33*cos(a),1.42+.42*sin(a)) for a in [pi+pi*i/7 for i in range(8)]],.05,co=2)
    ktos(*ALEJA.at(s+4.2*skala(d)*1.22,-1.9)[:2],kat,pani=False,stroj='Strój wino',rekaw='Strój krem',dol='Strój krem',czapka='Strój wino')
    return q.punkt(0,0,3.6)


def woz(b, x, d, kat, k=1.12):
    """A cart with barrels and two brown horses, and the driver on its front."""
    q = realny(b,x,d,kat,k)
    for u in (-1.05,1.05):
        for v in (-.72,.72):
            kolo(q,u,v,.46 if u > 0 else .54,.46 if u > 0 else .54)
        q.block(u,0,.5,.1,1.44,.1,'Drewno')
    q.block(0,0,.76,3.1,1.25,.1,'Drewno jasne')
    for v in (-.62,.62):
        for z in (.9,1.12):
            q.block(-.15,v,z,2.8,.05,.13,'Drewno')
        for u in (-1.5,-.6,.35,1.2):
            q.block(u,1.06*v,.98,.07,.06,.5,'Drewno stare')
    for i,(u,v) in enumerate(((-1.2,-.3),(-1.2,.3),(-.58,-.3),(-.58,.3),(.04,-.3),(.04,.3))):
        beczka(q,u,v,.81,.29,.86)
    beczka_lezaca(q,-1.1,-.12,0.,1.98,.31,n=12,obrecze='Żelazo')
    q.block(.98,0,1.12,.34,1.1,.08,'Drewno')
    postac(Uklad(q,.95,-.2,.7,0.),'Strój błękit',dol='Strój brąz',siedzi=True,czapka='Słoma',rece=((.45,-.15,.75),(.45,.15,.75)))
    q.tube((1.5,0,.62),(4.5,0,.95),.04,'Drewno',n=5)
    for v,m in ((-.46,'Koń gniady'),(.46,'Koń kasztan')):
        kon(Uklad(q,3.4,v,0,0.),m,'Mrok','Strój zieleń')


def balonik(q, reka, kolor, h=1.15):
    """A balloon on a string from the hand."""
    u, v, w = reka
    g = (u-.1,v+.06,w+h)
    q.tube(reka,g,.007,'Strój krem',n=3)
    kula(q,(g[0],g[1],g[2]+.24),.21,'Balon %d'%kolor,9,.26)


def dziecko(x, d, wzrok, kolor, k=.68, r=los, balony=1):
    """A child with one balloon or more."""
    b = LUDZIE[0 if d < -30. else 1 if d < -16. else 2]
    q = realny(b,x,d,wzrok,k*r.uniform(.94,1.06))
    pani = r.random() < .5
    h = (.16,-.3,1.42)
    postac(q,'Strój '+r.choice(KOLORY),spodnica='Strój '+r.choice(KOLORY) if pani else None,dol='Strój '+r.choice(('granat','brąz')),wlosy=r.choice(WLOSY),rece=(h,(.2,.26,.9)),krok=.16)
    for i in range(balony):
        balonik(Uklad(q,0,0,0),(h[0],h[1]+.0*i,h[2]),(kolor+i)%7,1.1+.34*(i%3)) if balony == 1 else balonik(q,(h[0]-.16*(i%2),h[1]+.26*(i-(balony-1)/2),h[2]),(kolor+i)%7,1.05+.3*(i%3))
    ilu[0] += 1


def koszyk(q, u, v, w, r=.24, m='Winogrona ciemne', h=.26):
    """A basket of grapes."""
    toczone(q,u,v,[(w,.72*r),(w+.55*h,.92*r),(w+h,r),(w+h-.04,.88*r)],'Wiklina',8)
    toczone(q,u,v,[(w+h-.06,.86*r),(w+h+.08,.62*r),(w+h+.15,.2*r)],m,7)
    for i in range(5):
        a = 1.3*i+u
        kula(q,(u+.5*r*cos(a),v+.5*r*sin(a),w+h+.08),.05,m,5)


def zbieracz(x, d, wzrok, m='Winogrona ciemne', zrywa=True, r=los, k=1.):
    """A picker with a tall basket on the back, busy at the vine or walking down the alley."""
    q = realny(LUDZIE[0 if d < -30. else 1],x,d,wzrok,k*r.uniform(.97,1.05))
    pani = r.random() < .5
    kolor = r.choice(('czerwień','błękit','złoto','zieleń','róż','granat'))
    rece = ((.42,-.12,1.16),(.44,.1,1.3)) if zrywa else ((.24,-.2,1.3),(.24,.2,1.3))
    postac(q,'Strój '+kolor if not pani else 'Strój krem',rekaw='Strój krem' if r.random() < .5 else None,spodnica='Strój '+r.choice(('wino','granat','zieleń','czerwień')) if pani else None,fartuch='Strój krem' if pani else None,
           wlosy=r.choice(WLOSY),czapka='Słoma' if not pani or r.random() < .5 else None,rece=rece)
    j = .88
    toczone(q,-.33,0,[(j-.02,.13),(j+.3,.2),(j+.62,.27),(j+.66,.27),(j+.63,.23)],'Wiklina',8)
    toczone(q,-.33,0,[(j+.6,.23),(j+.72,.18),(j+.8,.06)],m,7)
    for v in (-.12,.12):
        q.tube((-.12,v,j+.12),(-.16,v,j+.56),.02,'Skóra rzemień',n=3)
    if zrywa:
        kisc(q,(.5,.1,1.3),.075,m)
    ilu[0] += 1


def beben(q, j=.88):
    """A drum on a strap before the belly."""
    toczone(q,.36,0,[(j-.1,.25),(j+.24,.25)],'Strój czerwień',10)
    for z in (j-.1,j+.2):
        lathe(q,.36,0,[(z,.262),(z+.045,.262)],'Złoto',10,caps=False)
    q.face([(.36+.24*cos(tau*i/10),.24*sin(tau*i/10),j+.245) for i in range(10)],'Strój krem')
    q.tube((.3,-.24,j+.4),(.42,-.05,j+.27),.014,'Drewno jasne',n=3)
    q.tube((.3,.24,j+.46),(.42,.06,j+.3),.014,'Drewno jasne',n=3)


def grajek(x, d, kat, co, k=1.):
    """A musician of the band in wine red and cream, with a drum, a horn or a tuba."""
    q = realny(LUDZIE[0 if d < -30. else 1],x,d,kat,k)
    j = .88
    rece = {'beben':((.3,-.24,j+.4),(.3,.24,j+.46)), 'trabka':((.4,-.08,j+.6),(.46,.1,j+.58)), 'tuba':((.3,-.16,j+.3),(.26,.2,j+.42))}[co]
    postac(q,'Strój wino',dol='Strój krem',rekaw='Strój wino',czapka='Strój wino',rece=rece,wlosy=los.choice(WLOSY),krok=.17)
    if co == 'beben':
        beben(q)
    elif co == 'trabka':
        czlon(q,((.14,0,j+.66),(.5,0,j+.66),(.72,0,j+.67),(.84,0,j+.67)),(.018,.022,.05,.13),'Złoto',7)
    else:
        czlon(q,((.16,0,j+.62),(.3,.05,j+.1),(.34,.12,j+.3),(.3,.18,j+.8),(.3,.2,j+1.06)),(.02,.06,.09,.11,.27),'Złoto',8)
    ilu[0] += 1


def tancerze(s, k=1.1, i=0):
    """Two dancers side by side under an arch of leaves and flowers."""
    x, d, kat = ALEJA.at(s)
    q = realny(LUDZIE[0 if d < -30. else 1],x,d,kat,k)
    barwy = ('czerwień','zieleń','granat','wino','błękit')
    a, e = barwy[i%5], barwy[(i+2)%5]
    postac(Uklad(q,0,-.72,0,.12),'Strój '+a,rekaw='Strój krem',spodnica='Strój '+e,lamowka='Strój złoto',fartuch='Strój krem',wianek='Strój czerwień',wlosy='Słoma' if i%2 else 'Skóra rzemień',rece=((.12,-.5,.98),(.1,.32,1.86)))
    if i%2:
        postac(Uklad(q,0,.72,0,-.12),'Strój '+e,rekaw='Strój krem',dol='Strój granat',czapka='Strój czerwień',wlosy='Drewno stare',rece=((.1,-.32,1.86),(.1,.42,.98)),krok=.17)
    else:
        postac(Uklad(q,0,.72,0,-.12),'Strój '+e,rekaw='Strój krem',spodnica='Strój '+a,lamowka='Strój krem',fartuch='Strój złoto',wianek='Strój złoto',wlosy='Mrok',rece=((.1,-.32,1.86),(.12,.5,.98)))
    girlanda(q,[(.1,-.42+.84*t/8,1.9+.62*sin(pi*t/8)) for t in range(9)],.055)
    ilu[0] += 2


def zarowka(q, p, r=.05):
    """A bulb with eight faces."""
    u, v, w = p
    s = [(u+r*c,v+r*e,w) for c,e in ((1,0),(0,1),(-1,0),(0,-1))]
    q.add(s+[(u,v,w+r),(u,v,w-r)],[f for i in range(4) for f in ((i,(i+1)%4,4),((i+1)%4,i,5))],'Żarówka')


def towar(q, w, co, r):
    """What a stand sells, on a counter w wide at a height of .9 m."""
    n = int(w/.3)
    for i in range(n):
        for v in (-.66,-.36):
            u = -w/2+.2+(i+.5*(v > -.5))*(w-.4)/n+r.uniform(-.03,.03)
            if co == 'wino':
                toczone(q,u,v,[(.92,.05),(1.12,.05),(1.18,.02),(1.28,.02)],'Szkło butelek' if (i+(v > -.5))%3 else 'Wino',5)
            elif co == 'grona':
                if i%2 == 0:
                    koszyk(q,u+.1,v,.92,.17,'Winogrona '+r.choice(('ciemne','jasne')),.14)
            elif co == 'miód':
                toczone(q,u,v,[(.92,.075),(1.06,.08),(1.09,.06)],r.choice(('Balon 1','Strój złoto','Tynk ochra')),6)
                q.block(u,v,1.1,.12,.12,.03,'Strój krem')
            elif co == 'dzbany':
                h = r.uniform(.18,.34)
                toczone(q,u,v,[(.92,.05),(.92+.35*h,.1),(.92+.75*h,.055),(.92+h,.075)],r.choice(('Tynk ochra','Strój błękit','Cegła')),6)
            else:
                toczone(q,u,v,[(.92,.1),(.98,.13),(1.04,.09),(1.06,.02)],r.choice(('Słoma','Tynk ochra','Skóra ogorzała')),7)


def kram(b, x, d, obrot, a, e, co, w=3.2, l=2.2, k=1.22, n=8):
    """A stand with a striped awning, a row of bulbs, a counter and somebody behind it. It looks along -v."""
    q = realny(b,x,d,obrot,k)
    z, h, m = 2.05,.62,('Płótno '+a,'Płótno '+e)
    for i in (-1,1):
        for v in (-1,1):
            q.vertical(i*(w/2-.08),v*(l/2-.08),-.2,z,.05,'Drewno jasne',n=5)
    for i in range(n):
        u, r = -w/2+i*w/n, w/n
        c = m[i%2]
        q.face([(u,-l/2-.12,z),(u+r,-l/2-.12,z),(u+r,.1,z+h),(u,.1,z+h)],c)
        q.face([(u,.1,z+h),(u+r,.1,z+h),(u+r,l/2+.1,z+.05),(u,l/2+.1,z+.05)],c)
        q.face([(u,-l/2-.13,z-.16),(u+r/2,-l/2-.13,z-.3),(u+r,-l/2-.13,z-.16),(u+r,-l/2-.13,z+.02),(u,-l/2-.13,z+.02)],c)
        zarowka(q,(u+r/2,-l/2-.2,z-.02),.055)
    for i,s in ((0,-1),(1,1)):
        f = [(s*w/2,-l/2-.12,z),(s*w/2,.1,z+h),(s*w/2,l/2+.1,z+.05)]
        q.face(f if s < 0 else f[::-1],m[i])
    q.block(0,-.52,.88,w-.3,.8,.08,'Drewno jasne')
    g = 7
    for i in range(g):
        u, r = -(w-.32)/2+i*(w-.32)/g, (w-.32)/g
        q.face([(u,-.9,.06),(u+r,-.9,.06),(u+r,-.9,.86),(u,-.9,.86)],m[(i+1)%2])
    for s in (-1,1):
        q.block(s*(w/2-.2),-.52,.42,.08,.74,.84,'Drewno')
    towar(q,w-.3,co,los)
    for u in (-.7,.65):
        if u < 0 or los.random() < .5:
            x1, d1, z1 = q.punkt(u+los.uniform(-.2,.2),.35)
            ktos(x1,d1,obrot-pi/2+los.uniform(-.3,.3),stroj='Strój krem',rece=((.42,-.2,1.05),(.42,.2,1.05)))
    wolne.reserve(*q.punkt(0,0)[:2],w*q.skala+.15,l*q.skala+.15,obrot,fixed=True)
    lampy.append(('Kram',q.punkt(0,-.25,1.85),13.,.16,'ffb765'))
    return q


def konik(q, u, v, w, kat, m, siodlo, k=1.):
    """A carousel horse."""
    c = Uklad(q,u,v,w,kat,k)
    czlon(c,((-.5,0,.72),(-.2,0,.7),(.2,0,.7),(.46,0,.78)),((.12,.15),(.17,.2),(.17,.2),(.12,.16)),m,6)
    czlon(c,((.4,0,.8),(.6,0,1.1),(.72,0,1.26)),((.1,.15),(.07,.11),(.05,.08)),m,5)
    czlon(c,((.66,0,1.3),(.82,0,1.16),(.94,0,1.04)),((.055,.08),(.055,.07),(.035,.045)),m,5)
    for a,s,e in ((-.42,-1,-.66),(-.38,1,-.12),(.36,-1,.72),(.4,1,.52)):
        c.tube((a,s*.09,.66),(e,s*.1,.3),.055,m,.035,4)
    c.tube((-.52,0,.8),(-.78,0,.42),.05,'Strój złoto',.015,3)
    c.block(-.04,0,.9,.36,.32,.09,siodlo)
    c.vertical(0,0,.0,2.5,.022,'Złoto',n=4)


def karuzela(b, x, d, k=1.1):
    """The carousel of the fair: a striped canopy with bulbs, a painted drum with mirrors, and horses in two rings."""
    q = realny(b,x,d,.2,k)
    R, H, n = 3.4,2.95,24
    toczone(q,0,0,[(-.3,R+.22),(.16,R+.22),(.17,R+.05)],'Strój wino',n)
    toczone(q,0,0,[(.17,R),(.3,R),(.31,R-.1)],'Strój krem',n)
    q.face([((R-.08)*cos(tau*i/n),(R-.08)*sin(tau*i/n),.315) for i in range(n)],'Drewno jasne')
    toczone(q,0,0,[(.31,1.),(.5,.9),(H-.3,.9),(H,1.15)],'Tynk krem',12)
    for i in range(12):
        f = Uklad(q,0,0,0,tau*(i+.5)/12)
        c = .9*cos(pi/12)+.012
        for z,h,m in ((.62,.66,('Balon 3','Balon 0','Balon 2')[i%3]),(1.42,.98,'Szyba')):
            f.face([(c,-.17,z),(c,.17,z),(c,.17,z+h),(c,-.17,z+h)],m)
    P = lambda r,z,i: (r*cos(tau*i/n),r*sin(tau*i/n),z)
    for i in range(n):
        m = ('Płótno wino','Płótno krem')[i%2]
        for (r0,z0),(r1,z1) in (((R+.25,H),(.6*R,H+.62)),((.6*R,H+.62),(.14*R,H+1.5))):
            q.face([P(r0,z0,i),P(r0,z0,i+1),P(r1,z1,i+1),P(r1,z1,i)],m)
        q.face([P(R+.25,H,i),P(R+.25,H,i+1),P(.9,H-.06,i+1),P(.9,H-.06,i)][::-1],'Płótno krem')
        q.face([P(R+.27,H-.34,i),P(R+.27,H-.46,i+.5),P(R+.27,H-.34,i+1),P(R+.27,H+.08,i+1),P(R+.27,H+.08,i)],('Strój złoto','Strój wino')[i%2])
        zarowka(q,P(R+.34,H+.08,i),.085)
        if i%2 == 0:
            zarowka(q,P(.6*R+.04,H+.7,i),.075)
            zarowka(q,P(R-.3,H-.14,i+.5),.07)
    toczone(q,0,0,[(H+1.44,.15*R),(H+1.56,.4),(H+1.8,.36),(H+2.,.1),(H+2.16,.17),(H+2.3,.17),(H+2.42,.03)],'Złoto',10)
    r = Random(77)
    for ring,(a,ile) in enumerate(((.8*R,11),(.52*R,6))):
        for i in range(ile):
            t = tau*(i+.35*ring)/ile
            konik(q,a*cos(t),a*sin(t),.34+.32*r.random(),t+pi/2,r.choice(('Koń siwy','Koń siwy','Koń gniady','Rama','Koń kasztan')),'Strój '+r.choice(('czerwień','błękit','zieleń','złoto')),1.02-.1*ring)
            if ring == 0 and i%2:
                postac(Uklad(q,a*cos(t),a*sin(t),.62,t+pi/2,.66),'Strój '+r.choice(KOLORY),siedzi=True,dol='Strój granat',wlosy=r.choice(WLOSY),rece=((.2,-.05,.9),(.2,.05,1.)))
    lampy.append(('Karuzela',q.punkt(0,-1.6,2.5),26.,.25,'ffbe6e'))
    lampy.append(('Karuzela',q.punkt(1.6,-3.6,2.6),16.,.3,'ffb765'))
    wolne.reserve(x,d,8.*q.skala,8.*q.skala,fixed=True)


def glaz(q, r, h, m='Kamień', ziarno=3):
    """A boulder: a rough lump of stone, flat on top."""
    rr = Random(ziarno)
    n = 9
    kregi = [[(r*e*(1.+rr.uniform(-.12,.12))*cos(tau*i/n+.2*k),r*e*(1.+rr.uniform(-.12,.12))*sin(tau*i/n+.2*k),h*z) for i in range(n)] for k,(z,e) in enumerate(((-.3,1.08),(.25,1.1),(.7,.94),(1.,.62)))]
    rings(q,kregi,m)


def bachusik(b, x, d, wzrok, k, na='glaz', ziarno=1, siedzi=True):
    """One of the small bronze figures of the town: a merry Bacchus with goblet and grapes on a boulder or a post."""
    q = realny(b,x,d,wzrok,1.)
    if na == 'glaz':
        glaz(q,.95*k,.62*k,ziarno=ziarno)
        h = .6*k
        q.block(.86*k,0,.3*k,.05,.42*k,.2*k,'Brąz')              # a bronze plate without writing
    elif na == 'słup':
        q.block(0,0,.5,.44,.44,1.1,'Kamień jasny')
        q.block(0,0,1.08,.56,.56,.09,'Kamień jasny')
        h = 1.12
    else:
        h = 0.
    f = Uklad(q,0,0,h,0.,k)
    if siedzi:
        beczka(f,-.06,0,0.,.33,.46,'Brąz','Brąz')
        bachus(f,'Brąz',(.3,-.52,1.92),(.42,.44,.95))
    else:
        bachus(f,'Brąz',(.34,-.5,2.),(.4,.46,1.2),False)
    wolne.reserve(x,d,1.4*q.skala,1.4*q.skala,fixed=True)
    return q


def parasol(q, u, v, ton, r=1.35, h=2.35):
    q.vertical(u,v,0.,h+.12,.035,'Drewno jasne',n=5)
    n = 8
    P = [(u+r*cos(tau*i/n+.2),v+r*sin(tau*i/n+.2),h-.42) for i in range(n)]
    for i in range(n):
        a, c = P[i], P[(i+1)%n]
        q.face([a,c,(u,v,h)],'Płótno '+ton)
        q.face([c,a,(u,v,h-.03)],'Płótno '+ton)
        e, o = (a[0],a[1],a[2]-.18), (c[0],c[1],c[2]-.18)
        q.face([e,o,c,a],'Płótno '+('krem' if ton != 'krem' else 'wino'))


def stolik(b, x, d, ton, z=PIETRO, goscie=3, r=los, parasol_=True):
    """A table under a parasol with guests round it."""
    q = realny(b,x,d,r.uniform(0,tau),1.,z)
    toczone(q,0,0,[(.7,.5),(.74,.52),(.76,.5)],'Strój krem',10)
    q.vertical(0,0,0.,.7,.05,'Drewno',n=5)
    if parasol_:
        parasol(q,0,0,ton)
    for i in range(2):
        toczone(q,.2*cos(3.*i+.6),.2*sin(3.*i+.6),[(.76,.05),(.98,.045),(1.04,.02),(1.12,.02)],'Szkło butelek' if i else 'Wino',5)
    for i in range(goscie):
        a = tau*i/max(goscie,1)+r.uniform(-.25,.25)
        c, s = cos(a), sin(a)
        g = Uklad(q,.92*c,.92*s,0.,a+pi)
        g.block(-.02,0,.42,.42,.42,.06,'Drewno jasne')
        g.block(-.22,0,.68,.05,.42,.5,'Drewno jasne')
        for m in (-.17,.17):
            g.block(.15,m,.2,.05,.05,.4,'Drewno')
            g.block(-.2,m,.2,.05,.05,.4,'Drewno')
        postac(g,'Strój '+r.choice(KOLORY+('krem',)),dol='Strój '+r.choice(('granat','brąz','wino')),wlosy=r.choice(WLOSY),siedzi=True,rece=((.42,-.16,.84),(.4,.16,.84)))
        ilu[0] += 1


def sznur(b, a, c, dol, n=11, r=.034):
    """A string of bulbs between two points."""
    p = zwis(a,c,dol,n)
    for u,v in zip(p,p[1:]):
        b.tube(u,v,.008,'Mrok',n=3)
    for u in p[1:-1]:
        zarowka(b,(u[0],u[1],u[2]-r),r)


# --- The places of the festival ---
F = [city_parts() for _ in range(3)]                            # carts in front, stands and carousel, terrace
BACHUS = rydwan(F[0],ALEJA.przy(-22.1))
woz(F[0],7.15,-27.95,atan2(-1.6,-3.6)+.05,1.)
karuzela(F[1],-7.1,-9.05)
for x,d,obrot,a,e,co in ((-3.5,-7.3,-.8,'czerwień','krem','wino'), (-2.92,-9.65,-.78,'złoto','krem','grona'), (-2.3,-11.95,-.72,'zieleń','krem','miód'), (-6.5,-12.35,.62,'wino','krem','wino'),
                         (-10.9,-7.6,.35,'zieleń','krem','dzbany'), (-9.2,-5.7,.12,'czerwień','krem','ciasto'), (-11.9,-9.6,.75,'złoto','krem','grona')):
    kram(F[1],x,d,obrot,a,e,co)

for i,(d,o,ile) in enumerate(((-44.6,-1.1,1),(-43.4,1.0,1),(-41.9,-.3,1),(-41.,1.6,1),(-40.,-1.7,1),(-39.2,.2,1),(-38.3,1.75,3),(-37.6,-.9,1),(-37.1,.7,1),(-36.7,-1.9,1))):
    x, d, kat = ALEJA.at(ALEJA.przy(d),o)
    dziecko(x,d,kat+los.uniform(-.25,.25),i,balony=ile)
for d,o,co in ((-35.4,-.95,'beben'),(-35.4,.95,'beben'),(-34.2,-.95,'beben'),(-34.2,.95,'beben'),(-33.,-1.,'trabka'),(-33.,0.,'trabka'),(-33.,1.,'trabka'),(-31.9,-.8,'tuba'),(-31.9,.8,'tuba')):
    x, d, kat = ALEJA.at(ALEJA.przy(d),o)
    grajek(x,d,kat,co,1.08)
for i,d in enumerate((-30.6,-29.1,-27.6,-18.7,-17.4,-16.1)):
    tancerze(ALEJA.przy(d),1.1,i)
for i,(d,o) in enumerate(((-20.4,-1.4),(-20.2,1.5),(-19.8,0.),(-15.,-1.1),(-14.9,.9),(-14.,0.),(-13.7,-1.5),(-13.5,1.6),(-12.6,-.7),(-12.4,.9))):    # wine growers with their baskets
    x, d, kat = ALEJA.at(ALEJA.przy(d),o)
    zbieracz(x,d,kat+los.uniform(-.1,.1),('Winogrona ciemne','Winogrona jasne')[i%2],False,k=1.05)

# The figure on the boulder at the lower left, with vat, barrels and baskets beside it.
bachusik(F[0],-1.75,-36.3,-1.12,1.12,'glaz',5)
q = realny(F[0],-3.75,-35.1,.2,1.)
toczone(q,0,0,[(-.1,.72),(.9,.86),(.92,.8)],'Klepka',14)
for z in (.12,.68):
    lathe(q,0,0,[(z,.752+.14*z),(z+.08,.76+.14*z)],'Żelazo',14,caps=False)
toczone(q,0,0,[(.8,.78),(.98,.5),(1.04,.1)],'Winogrona ciemne',12)
for i in range(16):
    a, e = 2.39996*i, .7*sqrt((i+.5)/16)
    kula(q,(e*cos(a),e*sin(a),1.02-.18*e),.1,'Winogrona ciemne',5)
zbieracz(*q.punkt(-1.25,.1)[:2],.1,'Winogrona ciemne',False)
x, d, _ = q.punkt(.5,1.3)
ktos(x,d,-1.9,stroj='Strój krem',pani=False,czapka='Słoma',rece=((.34,-.12,1.15),(.34,.12,1.15)))
q = realny(F[0],-3.75,-37.4,.4,1.)
beczka(q,0,0,0.,.36,1.)
beczka(q,.82,.16,0.,.36,1.)
beczka_lezaca(q,-.2,.85,-.85,.34,.34,n=12,obrecze='Żelazo')
koszyk(q,-.8,-.4,-.03,.3,'Winogrona jasne',.3)
koszyk(q,1.5,-.55,-.03,.32,'Winogrona ciemne',.32)
q = realny(F[0],-2.7,-41.4,-.2,1.)                              # more baskets and crates below, for a taller frame
for u,v,m in ((0.,0.,'Winogrona jasne'),(.75,.2,'Winogrona ciemne'),(-.7,.3,'Winogrona ciemne')):
    q.block(u,v,.17,.62,.42,.3,'Drewno jasne')
    toczone(q,u,v,[(.3,.24),(.42,.16),(.45,.04)],m,7,stretch=.8)
for x,d,r in ((-3.75,-35.1,1.7),(-3.6,-37.4,2.),(-2.7,-41.4,1.8)):
    wolne.reserve(x,d,r,r,fixed=True)
bachusik(F[0],5.5,-31.4,-2.5,.72,'słup',2)
bachusik(F[0],-4.35,-19.4,-1.0,.7,'słup',3,False)
bachusik(F[1],-5.7,-4.2,-1.2,.74,'glaz',4,False)
bachusik(F[1],1.62,-6.15,-1.5,.6,'glaz',6)
bachusik(F[1],-10.4,-12.3,-1.2,.72,'glaz',7)


def miedzy(k, r, o=0.):
    """A place in the alley beside row k, r from the point where the rows meet."""
    return SRODEK[0]+r*sin(k*KROK)+o*cos(k*KROK), SRODEK[1]-r*cos(k*KROK)+o*sin(k*KROK)


for i,(k,r,zrywa) in enumerate(((-6.5,52.6,True),(-7.5,49.,True),(-5.5,47.6,True),(-8.5,44.6,False),(-6.5,43.4,True),(-9.5,41.5,True),(-4.5,42.8,True),(-11.5,45.,True),(-13.5,42.,True),(-10.5,37.6,False),(-16.5,40.,True),(-15.5,46.,False),
                                 (1.5,49.4,True),(2.5,53.,True),(.5,53.4,True),(3.5,48.2,True),(5.5,50.4,False),(7.5,48.,True),(4.5,55.,True),
                                 (1.5,35.,True),(3.5,32.4,True),(5.5,36.4,True),(4.5,29.,False),(7.5,31.6,True),(-.5,31.6,True),(9.5,35.,True),(12.5,32.,True),(-7.5,55.8,True),(8.5,26.6,True),(2.5,27.2,True),(-3.5,24.4,True))):
    x, d = miedzy(k,r)
    bok = 1 if i%2 else -1
    if od_drogi(x,d) < .35:
        print('NA DRODZE',k,r,flush=True)
        continue
    m = 'Winogrona ciemne' if 0 in odmiana(round(k+.5*bok),d,x)[1] else 'Winogrona jasne'
    wzdluz = atan2(-cos(k*KROK),sin(k*KROK))
    x, d = miedzy(k,r,.12*bok*skala(d))
    zbieracz(x,d,wzdluz+(bok*pi/2 if zrywa else pi if i%3 else 0.)+los.uniform(-.25,.25),m,zrywa)
    x1, d1 = miedzy(k,r-.95*skala(d))
    q = realny(F[0],x1,d1,wzdluz+.1,1.)
    if i%3 == 0:
        koszyk(q,0,0,0.,.3,m,.32)
    else:                                                       # a crate
        q.block(0,0,.17,.62,.42,.3,'Drewno jasne')
        toczone(q,0,0,[(.3,.24),(.42,.16),(.45,.04)],m,7,stretch=.8)

for i in range(46):                                             # those who watch the parade
    d = -45.+31.*(i//2+.5)/23+los.uniform(-.3,.3)
    s = 1 if i%2 else -1
    x, d1, kat = ALEJA.at(ALEJA.przy(d),s*(2.6+los.uniform(.0,.3)))
    if na_placu(x,d1) < .2 or DUKT.od(x,d1) < .3 and s < 0 or (s > 0 and -39.4 < d < -34.4) or SCIEZKA.od(x,d1) < .2 or not wolne.fits(x,d1,.2,.2):
        continue
    if i%7 == 3:
        dziecko(x,d1,kat-s*pi/2,i,balony=1)
    else:
        ktos(x,d1,kat-s*pi/2+los.uniform(-.4,.4),rece=((.3,-.12,1.25),(.3,.12,1.28)) if i%3 == 0 else None)
for _ in range(400):                                            # the crowd between the stands and up to the market
    d = los.uniform(-13.5,1.5)
    x = los.uniform(-11.8,-2.6)
    if ilu[0] > 168 or min(ALEJA.od(x,d),na_placu(x,d)) > -.15 or not wolne.fits(x,d,.26,.26) or (-8. > d or los.random() < .5) and ALEJA.od(x,d) < -.5 and d < -12.:
        continue
    wolne.reserve(x,d,.24,.24,fixed=True)
    if los.random() < .14:
        dziecko(x,d,los.uniform(0,tau),ilu[0],balony=1)
    else:
        ktos(x,d,los.uniform(0,tau))
x, d, kat = ALEJA.at(ALEJA.przy(-24.2),2.95)                     # the man with the balloons
q = realny(LUDZIE[1],x,d,kat-pi/2,1.05)
postac(q,'Strój błękit',dol='Strój granat',czapka='Strój czerwień',rece=((.2,-.2,1.5),(.2,.24,1.3)))
for i in range(13):
    a, e = 2.39996*i, .5*sqrt((i+.5)/13)
    g = (.2+e*cos(a),-.2+e*sin(a),2.95+.42*(1.-(e/.5)**2)-.1*(i%3))
    q.tube((.2,-.2,1.5),g,.006,'Strój krem',n=3)
    kula(q,(g[0],g[1],g[2]+.2),.2,'Balon %d'%(i%7),8,.25)

# The terrace of the Palm House.
donice = []
for i,(x,d,ton) in enumerate(((-1.45,-4.25,'krem'),(.45,-4.2,'wino'),(1.62,-2.75,'krem'),(4.85,-4.25,'zieleń'),(6.55,-3.75,'krem'),(8.1,-4.35,'wino'),(9.45,-3.2,'krem'),(7.75,-2.35,'zieleń'),(5.75,-2.2,'wino'))):
    stolik(F[2],x,d,ton,goscie=2+i%3)
for x,d in ((-2.0,-5.1),(1.75,-5.1),(4.2,-5.1),(5.7,-5.1),(7.3,-5.1),(9.95,-5.1),(1.85,-1.35),(3.95,-1.55),(9.9,-1.1)):
    donice.append((x,d))
    q = realny(F[2],x,d,0.,1.,PIETRO)
    q.block(0,0,.24,.8,.8,.48,'Drewno')
    q.block(0,0,.49,.9,.9,.06,'Drewno jasne')
for x,d,wzrok in ((2.6,-3.6,1.2),(3.3,-3.2,1.4),(3.1,-2.1,-1.4),(3.6,-4.6,1.8),(2.9,-4.9,-1.6),(6.,-1.2,.3),(-.6,-2.6,2.),(.3,-2.7,1.)):
    ktos(x,d,wzrok,PIETRO)

def proporzec(x, d, z, w, h, kolor, n=8):
    """A pennant on a pole at (x, d) with its upper corner at z. The west wind blows it to the right."""
    b, vs = city_parts(), []
    for i in range(n+1):
        u = i/n
        for j in range(3):
            fala = sin(7.6*u+.5*j+3.*x+d)+.3*sin(15.*u-j)
            vs.append((w*(.95+.02*fala)*u,.11*w*u*fala,-h/2+(h/2-h*j/2)*(1.-.96*u)-w*u*(.07+.05*fala)))
    b.add(vs,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(n) for j in (0,1)],'Strój '+kolor)
    b.draw('Proporzec',x,d,z)['breeze'] = 1.


# Poles with strings of bulbs across the lane and round the fair.
slup = []
for d in (-4.4,-8.3,-12.3,-16.4,-20.6):
    para = []
    for s in (1,-1):
        x, d1, _ = ALEJA.at(ALEJA.przy(d),s*2.95)
        z, sk = grunt(x,d1), skala(d1)
        F[1].vertical(x,d1,z-.1,z+4.95*sk,.05*sk,'Drewno',.03*sk,6)
        kula(F[1],(x,d1,z+5.*sk),.09*sk,'Złoto',6)
        proporzec(x,d1,z+4.88*sk,1.55*sk,.62*sk,('wino','złoto','zieleń','czerwień')[len(slup)*2%4+(s > 0)])
        para.append((x,d1,z+3.92*sk))
    slup.append(para)
for (a,c),(e,g) in zip(slup,slup[1:]):
    sznur(F[1],a,c,.24)
    sznur(F[1],a,g,.3)
    sznur(F[1],c,e,.3)
sznur(F[1],*slup[-1],.26)
for a,c in zip([(x,-5.32) for x in (-2.2,.1,2.0)]+[(x,-5.32) for x in (4.15,6.2,8.2)],[(x,-5.32) for x in (.1,2.0)]+[None]+[(x,-5.32) for x in (6.2,8.2,10.2)]):
    F[2].vertical(*a,PIETRO,PIETRO+1.22,.02,'Stal biała',n=5)
    if c:
        sznur(F[2],(*a,PIETRO+1.2),(*c,PIETRO+1.2),.14,9,.026)
F[2].vertical(10.2,-5.32,PIETRO,PIETRO+1.22,.02,'Stal biała',n=5)
sznur(F[2],(2.0,-5.32,PIETRO+1.2),(4.15,-5.32,PIETRO+1.2),.12,8,.026)

for i,(x,d,ton) in enumerate(((-11.35,3.1,'krem'),(-11.3,4.5,'wino'),(-11.35,5.9,'krem'),(-10.2,3.8,'zieleń'),(-10.3,5.3,'krem'),(-6.35,5.9,'wino'),(-6.45,7.2,'krem'))):
    stolik(F[2],x,d,ton,-.02,2+i%2)
kram(F[1],-9.35,6.35,.2,'zieleń','krem','dzbany',2.6,2.,1.15,6)
kram(F[1],-8.55,2.3,-.25,'złoto','krem','grona',2.6,2.,1.15,6)
r = Random(8)                                                   # the market place, people small in the distance
strollers('Spacerowicze',1323,[(r.uniform(-11.4,-4.6),d,-.02,r.choice((1,2,2,3))) for d in (3.2,3.6,4.1,4.5,5.,5.4,5.8,6.3,6.8,3.8,4.8,6.,7.2,7.6)],['Strój '+k for k in KOLORY+('krem','krem')],.4)
strollers('Na alei',1222,[(ALEJA.at(ALEJA.przy(d),r.uniform(-1.6,1.6))[:2]+(grunt(*ALEJA.at(ALEJA.przy(d),0.)[:2]),r.choice((1,2,2,3)))) for d in (1.6,.4,-.8,-2.2,-3.4,-4.6)],['Strój '+k for k in KOLORY+('krem','krem')],.45,ground=lambda x,d,z: grunt(x,d))

# Lanterns: posts beside the ways and in the vineyard, and paper lanterns at the ends of the rows.
swiecace('Lampion','ffa03e','f3b46a',day=.12,evening=.8,dusk=3.2,night=4.,dawn=1.)


def latarnia(x, d, moc, wys=2.75, r=.17, ton='ffb35c'):
    """A post with a glowing globe. moc is the power of its lamp."""
    q = realny(F[0 if d < -16. else 1],x,d,0.,1.)
    q.vertical(0,0,-.15,wys-.12,.05,'Żelazo',.035,5)
    toczone(q,0,0,[(wys-.16,.05),(wys-.1,.13),(wys-.06,.13)],'Żelazo',6)
    kula(q,(0,0,wys+.08),r,'Żarówka',8)
    toczone(q,0,0,[(wys+.22,.1),(wys+.3,.02)],'Żelazo',6)
    lampy.append(('Latarnia',q.punkt(0,0,wys+.55),moc,.2,ton))
    wolne.reserve(x,d,.3,.3,fixed=True)


for d,s,moc in ((-23.6,1,64.),(-26.2,-1,64.),(-29.4,1,78.),(-32.2,-1,82.),(-34.,1,80.),(-37.6,-1,100.),(-41.4,1,104.),(-44.4,-1,110.)):
    latarnia(*ALEJA.at(ALEJA.przy(d),s*3.1)[:2],moc)
for x,moc in ((11.6,66.),(16.4,66.),(22.4,66.)):
    latarnia(x,float(np.interp(x,DUKT.p[:,0],DUKT.p[:,1]))+1.35*skala(-25.)*1.35,moc)
for x,moc in ((-13.4,44.),(-18.6,48.),(-24.6,52.)):
    latarnia(x,float(np.interp(-x,-MIEDZA.p[:,0],MIEDZA.p[:,1]))+.75,moc)
for k,r,moc in ((-6.,46.4,74.),(-10.,49.5,78.),(-14.,45.,70.),(-9.,40.,60.),(-7.,57.,90.),(-13.,54.,82.),(-18.,49.,74.),(3.,50.6,78.),(6.,53.,82.),(9.,49.,74.),(4.,34.,50.),(8.,35.,50.),(12.,35.5,50.),(1.,29.2,38.),(6.,28.6,38.),(16.,34.,50.)):
    x, d = SRODEK[0]+r*sin(k*KROK), SRODEK[1]-r*cos(k*KROK)
    latarnia(x,d,moc,2.5,.15,'ffac50')
latarnia(-3.05,-34.3,64.,2.5)
for x,d,z,sk,e,k in konce_rzedow:
    if e > 0 and -46. < d and abs(x) < lens.reach(d)+.5:
        q = Uklad(F[0 if d < -16. else 1],x,d,z,0.,sk)
        toczone(q,0,0,[(2.02,.05),(2.07,.13),(2.19,.16),(2.31,.13),(2.36,.05)],'Lampion',7)

for i,b in enumerate(LUDZIE):
    gotowe(b,('Korowód','Winiarze','Goście jarmarku','Goście tarasu')[i])
for b,nazwa in zip(F,('Wozy','Jarmark','Parasole')):
    gotowe(b,nazwa)
print('LUDZIE',ilu[0],flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('31  •  Drzewa')
LIPY, DEBY, BRZOZY, SOSNY, JESIENNE, KRZEWY, TRAWY = (13,14,15,15,16), (13,14,14,15), (24,24,25,26), (17,18,18,19), (24,25,26,27), (13,14,14,15), (20,20,21,21,22,23)
for nazwa,ton,cien,uklad in (('Kora','6a5646','453629',(3.,3.,1.)), ('Kora brzozy','ebe7dc','8d877c',(1.5,1.5,7.)), ('Kora sosny','a5663f','6d4029',(3.,3.,1.2))):
    surface(nazwa,ton,.88,texture=(cien,uklad,.015))


def rozety(c, r, h, n, tony, nitki=2, srodek=.3, zwis=0.):
    """Tufts of pointed leaves that spread from their centres c (m, 3), each r wide and h high. zwis lets them hang."""
    c, tony, m = np.asarray(c,float), np.array(tony), len(c)
    r, h = (np.broadcast_to(np.asarray(q,float),(m,))[:,None,None] for q in (r,h))
    a = sztuka.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1.-2.*(np.arange(n)+.5)/n)[None,:]+sztuka.uniform(-.1,.1,(m,n))
    na, bok, U, p = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1), u[...,None], c[:,None,:]
    czubek = p+na*r*np.sqrt(np.clip(1.-.8*U*U,0.,1.))+GORA*h*(U-zwis)
    dol = p+(czubek-p)*srodek
    mid, t = dol+(czubek-dol)*.52+GORA*.1*h*(1.-srodek), bok*r*(1.-.8*srodek)*sztuka.uniform(.2,.33,(m,n,1))
    dodaj(liscie,np.stack((dol,mid-t,czubek,mid+t),-2).reshape(-1,4,3),np.where(u > .12,sztuka.choice(tony[1:],(m,n)),sztuka.choice(tony[:2],(m,n))).ravel())
    for _ in range(nitki):
        q = p+(czubek-p)*sztuka.uniform(.35,1.05,(m,n,1))
        e = q+(na*.3+bok*sztuka.choice((-.42,.42),(m,n,1))+GORA*(sztuka.uniform(-.3,.24,(m,n,1))-.7*zwis))*r
        w, k = unit(np.cross(e-q,GORA))*r*sztuka.uniform(.1,.17,(m,n,1)), q+(e-q)*.6+GORA*.05*r
        dodaj(liscie,np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,sztuka.choice(tony[1:],(m,n)),sztuka.choice(tony[:2],(m,n))).ravel())


def rdzen(x, d, z, h, r, jos, ton):
    """The dark heart of a crown, so that the light does not shine straight through."""
    w = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for a,b in zip(w,w[1:]):
        for j in range(6):
            liscie.face([a[j],a[(j+1)%6],b[(j+1)%6],b[j]],ton)
    liscie.face(w[2],ton)


def drzewo(x, d, h, tony=LIPY, szer=1., k=22, kora='Kora', owoce=0):
    """A broad crown on a short stem that forks low: a lime, an oak, a chestnut or an apple tree."""
    z = grunt(x,d)
    span = TreeSpan(x,d,z,liscie,grona,pnie)
    pnie.tube((x,d,z-.15),(x+.02*h,d,z+.34*h),.036*h,kora,.024*h,6)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+sztuka.uniform(0,tau)
    w = szer*h*.38*np.sin(pi*(.2+.72*t))*np.where(j%4,1.,.5)*sztuka.uniform(.8,1.16,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.3+.58*t)),1)
    for i in range(0,k,5):
        pnie.tube((x+.02*h,d,z+.27*h),tuple(c[i].tolist()),.015*h,kora,.005*h,3)
    rdzen(x,d,z,h,.31*h*szer,.26,tony[0])
    e = h*sztuka.uniform(.125,.175,k)*(22./k)**.4
    rozety(c,e*szer*1.1,e,8,tony,1 if x < -12. else 2,.34)
    for i in range(owoce):
        p = c[i%k]+np.array((cos(2.4*i)*e[i%k]*.8,-abs(sin(2.4*i))*e[i%k]*.95,-.3*e[i%k]))
        r = .034*h
        w = [xyz(*(p+np.array((r*cos(tau*q/4),r*sin(tau*q/4),0.)))) for q in range(4)]
        for q in range(4):
            grona.face([xyz(*(p-GORA*r)),w[(q+1)%4],w[q]],7 if i%3 else 12)
            grona.face([w[q],w[(q+1)%4],xyz(*(p+GORA*r*.8))],7 if i%3 else 10)
    span.finish()


def brzoza(x, d, h, tony=BRZOZY):
    """A birch: a slender white stem and thin twigs that hang."""
    z = grunt(x,d)
    span = TreeSpan(x,d,z,liscie,grona,pnie)
    os = lambda t: (x+.035*h*sin(3.*t+x),d,z+t*h)
    for a,b in ((0.,.3),(.3,.6),(.6,.92)):
        pnie.tube((os(a)[0],d,z+a*h-.1*(a == 0)),os(b),.017*h*(1.05-a),'Kora brzozy',.017*h*(1.05-b),6)
    k = 20
    j = np.arange(k)
    t, a = .3+.68*(j+.5)/k, 2.39996*j+sztuka.uniform(0,tau)
    w = h*.17*np.sin(pi*np.clip((t-.2)/.86,0.,1.))**.7*sztuka.uniform(.6,1.2,k)
    c = np.stack(([os(q)[0] for q in t]+w*np.cos(a),d+w*np.sin(a),z+h*t),1)
    rozety(c,h*sztuka.uniform(.07,.1,k),h*sztuka.uniform(.06,.09,k),8,tony,2,.2,.5)
    span.finish()


def sosna(x, d, h):
    """A pine: a bare reddish stem under a loose crown in flat storeys."""
    z = grunt(x,d)
    span = TreeSpan(x,d,z,liscie,grona,pnie)
    lean = .03*h*sin(3.*x)
    pnie.tube((x,d,z-.1),(x+lean,d,z+.9*h),.02*h,'Kora sosny',.007*h,6)
    k = 15
    j = np.arange(k)
    t = j/(k-1)
    w, a = h*(.2-.13*t)*sztuka.uniform(.7,1.15,k), 2.39996*j+sztuka.uniform(0,tau)
    c = np.stack((x+lean*(.5+.5*t)+w*np.cos(a),d+w*np.sin(a),z+h*(.5+.47*t)),1)
    for i in range(0,k-3,3):
        pnie.tube((x+lean*.7,d,float(c[i][2])-.03*h),tuple(c[i].tolist()),.007*h,'Kora sosny',.003*h,3)
    rozety(c,h*(.12-.04*t),h*(.06+.01*t),10,SOSNY,1,.25)
    span.finish()


def krzak(x, d, r, tony=KRZEWY, wys=1.1, kwiat=None, z=None):
    """A shrub, or a rose bush when it has flowers."""
    z = grunt(x,d) if z is None else z
    span = TreeSpan(x,d,z,liscie,grona,pnie)
    k = 7 if r < .42 else 11
    j = np.arange(k)
    t = (j+.5)/k
    w, a = r*.7*np.sin(pi*(.24+.7*t)), 2.39996*j+sztuka.uniform(0,tau)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+r*wys*(.24+1.05*t)),1)
    rdzen(x,d,z-.12*r,1.3*r*wys,.62*r,0.,tony[0])
    rozety(c,.5*r,.44*r,8,tony,1,.3)
    if kwiat:
        v = unit(np.stack((np.cos(a),np.sin(a)-.35,.45+.8*t),1))
        for o in (0.,1.3):
            for q in (c+v*r*.46+np.stack((np.cos(a+o),np.sin(a+o),0*a),1)*r*.24*o).tolist():
                g = .13*r*sztuka.uniform(.8,1.25)
                w = [xyz(q[0]+g*cos(tau*i/5),q[1]+g*sin(tau*i/5),q[2]) for i in range(5)]
                for i in range(5):
                    grona.face([w[i],w[(i+1)%5],xyz(q[0],q[1],q[2]+g*.8)],kwiat[i%len(kwiat)])
                    grona.face([w[(i+1)%5],w[i],xyz(q[0],q[1],q[2]-g*.7)],kwiat[0])
    span.finish()


GATUNKI = dict(lipa=(LIPY,1.),dab=(DEBY,1.12),zlota=(JESIENNE,1.),jablon=(LIPY,1.12))
posadzone_drzewa = []


def posadz(gatunek, x, d, h, odstep=None, zawsze=False, **jak):
    """Note a tree. It is left out where something stands already."""
    r = .4*h if odstep is None else odstep
    if not zawsze and (not wolne.fits(x,d,r,r) or od_drogi(x,d) < .1 or na_rynku(x,d) < .15 or d > koniec(x)-.3):
        return False
    wolne.reserve(x,d,.8*r,.8*r,fixed=True)
    posadzone_drzewa.append((d,x,gatunek,h,jak))
    return True


WIEZA = (-18.7,10.8)                                            # the lookout tower on its hill
wieza = gotowe(wieza_braniborska(),'Wieża Braniborska')
wieza.location, wieza.scale = xyz(*WIEZA,teren(*WIEZA)-.25), (1.06,1.06,1.06)
wolne.reserve(TARAS[0]/2+TARAS[1]/2,TARAS[2]/2+TARAS[3]/2,TARAS[1]-TARAS[0]+.5,TARAS[3]-TARAS[2]+.5,fixed=True)
wolne.reserve(*WIEZA,2.2,2.2,fixed=True)
wolne.reserve(WIEZA[0]+.5,WIEZA[1]-2.4,1.5,3.,fixed=True)         # the view to its foot

for gatunek,x,d,h in (                                          # round the terrace, along the market and on the right shoulder of the hill
        ('zlota',-3.7,3.4,1.9), ('lipa',-3.15,.9,1.35), ('lipa',-3.,-2.5,1.3), ('lipa',12.5,4.6,2.3), ('zlota',14.3,2.7,2.2), ('dab',12.3,8.2,2.7), ('dab',14.6,6.9,2.8), ('lipa',16.6,5.2,2.6), ('zlota',18.8,3.4,2.5),
        ('dab',17.,8.3,3.), ('lipa',19.4,7.2,3.), ('dab',21.6,5.,2.9), ('lipa',24.,3.,2.8), ('zlota',22.,8.6,3.), ('dab',24.6,7.2,3.2), ('lipa',27.2,5.,3.), ('lipa',12.1,.4,1.8), ('dab',11.8,-2.6,1.7),
        ('lipa',-13.1,3.4,2.2), ('zlota',-13.4,.4,2.1), ('dab',-12.9,6.4,2.3), ('lipa',-13.3,-2.6,2.2), ('dab',-24.6,-3.4,2.9), ('lipa',-26.8,-7.2,3.), ('zlota',-22.4,.2,2.7), ('dab',-27.,-11.6,3.1)):
    posadz(gatunek,x,d,h,.3*h)
for i in range(4):                                              # an orchard on the lawn left of the fair
    for j in range(5):
        x, d = -14.8-2.15*j+.35*(i%2)+los.uniform(-.12,.12), -3.6-2.75*i-.5*j+los.uniform(-.12,.12)
        if not MIEDZA.od(x,d) < .5:
            posadz('jablon',x,d,1.55-.035*(d+4.),.5,owoce=14)
for x,d,h in ((-15.4,.9,2.5), (-20.4,1.6,2.7), (15.9,.3,2.4), (11.2,6.3,2.3), (21.,.9,2.5), (-3.55,5.3,2.)):
    posadz('brzoza',x,d,h,.3*h)
for x,d,r in ((-3.1,-4.6,.42), (-3.6,-3.4,.4), (-2.95,-3.3,.42), (-4.1,-.6,.4), (-3.,-.7,.4), (-4.1,1.6,.42), (-3.,2.2,.4), (-3.1,4.6,.42), (10.9,-4.2,.42), (11.1,-1.3,.42), (11.3,1.9,.42), (11.2,3.5,.44), (13.4,-.6,.5), (13.2,1.2,.46)):
    posadz('krzak',x,d,r,.4*r)
for _ in range(900):                                            # the woods round the lookout tower
    x, d = los.uniform(-31.,-12.6), los.uniform(2.6,18.)
    if abs(x) > lens.reach(d)+2.5 or teren(x,d) < .75:
        continue
    b = hypot(x-WIEZA[0],d-WIEZA[1])
    g = 'sosna' if szum(.16*x,.16*d,8) > .02 else 'zlota' if los.random() < .22 else 'dab' if los.random() < .5 else 'lipa'
    posadz(g,x,d,(los.uniform(2.3,2.9) if g == 'sosna' else los.uniform(1.6,2.2))*(.86 if b < 3.4 else 1.),.95)
for _ in range(160):
    x, d = los.uniform(-29.,-12.8), los.uniform(1.6,9.)
    if abs(x) < lens.reach(d)+2. and teren(x,d) > .6:
        posadz('krzak',x,d,los.uniform(.3,.5),.5)
for d,x,g,h,jak in sorted(posadzone_drzewa,key=lambda p: -p[0]):
    if g == 'brzoza':
        brzoza(x,d,h)
    elif g == 'sosna':
        sosna(x,d,h)
    elif g == 'krzak':
        krzak(x,d,h,**jak)
    else:
        drzewo(x,d,h,*GATUNKI[g],k=16 if x < -12. and d > 4. else 22,**jak)
for x,d,z,sk,e,k in konce_rzedow:                               # roses at the lower ends of the rows
    if e > 0 and -45. < d and abs(x) < lens.reach(d) and od_drogi(x+.6*(x-SRODEK[0])/40.,d-.6) > -.05:
        krzak(x+(x-SRODEK[0])*.55*sk/45.,d-.55*sk,.3*sk,KRZEWY,1.25,((7,8,8),(9,9,10),(7,7,12),(8,9,8))[k%4])


for i,(x,d) in enumerate(donice):
    krzak(x,d,.2,KRZEWY,1.25,((7,8,8),(9,9,10),(12,10,7))[i%3],PIETRO+.13)


def dzikie_wino():
    """Wild vine on the corners of the brick house, red in September, and ivy on the wall of the terrace."""
    for q,u,v,h in lisciaste:
        p = []
        for _ in range(170):
            z = h*los.random()**.8
            w = los.uniform(-.34,.34)*(1.-.55*z/h)
            p.append(q.punkt(max(-1.42,min(1.42,u+w)),v-.03*los.random(),z))
        rozety(p,.095,.085,4,(9,10,10,11,12),0,.1,.3)
    p = []
    for _ in range(420):
        x = los.choice((los.uniform(-2.2,1.2),los.uniform(5.,10.2),los.uniform(7.6,10.2)))
        t = szum(.8*x,0.,14)
        p.append((x,TARAS[2]-.05-.05*los.random(),PIETRO-.1-1.15*los.random()*max(.12,.5+1.6*t)))
    rozety(p,.11,.1,4,(14,15,16,11,14),0,.1,.35)


dzikie_wino()


def trawa():
    """Tufts of grass and small flowers beside the ways and on the slopes."""
    p, r = [], Random(41)
    for _ in range(9000):
        d = r.uniform(-47.,8.)
        x = r.uniform(-1.,1.)*(lens.reach(d)+.8)
        g = od_drogi(x,d)
        if g < .05 or uprawa(x,d) > .55 or na_rynku(x,d) < .1 or not wolne.fits(x,d,.05,.05) or r.random() > (1. if g < .5 else .34):
            continue
        p.append((x,d,grunt(x,d)))
    P, k = np.array(p[:2300]), 4
    n = len(P)
    a = sztuka.uniform(0,tau,(n,k))
    na, bok = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
    w = sztuka.uniform(.16,.34,(n,1,1))*np.vectorize(skala)(P[:,1])[:,None,None]
    dol = P[:,None,:]+na*.35*w-GORA*.02
    czubek = P[:,None,:]+na*w*sztuka.uniform(.6,1.1,(n,k,1))+GORA*w*sztuka.uniform(.9,1.6,(n,k,1))
    mid = (dol+czubek)/2+GORA*.12*w
    dodaj(liscie,np.stack((dol-bok*.12*w,dol+bok*.12*w,mid+bok*.13*w,czubek),-2).reshape(-1,4,3),sztuka.choice(TRAWY,(n,k)).ravel())
    for x,d,z in P[::3].tolist():
        g = .055*skala(d)*r.uniform(.8,1.4)
        z += .34*skala(d)
        t = r.choice((9,9,10,11,8,12))
        grona.face([xyz(x-g,d,z),xyz(x,d-.4*g,z-g),xyz(x+g,d,z),xyz(x,d+.4*g,z+g)],t)


trawa()
print('DRZEWA',len(posadzone_drzewa),'liście',2*len(liscie.fs),'kwiaty',len(grona.fs),flush=True)
liscie.flush('Crown clusters • drzewa')['breeze'] = .3
grona.flush('Terrace flowers • róże')['breeze'] = .2
pnie.draw('Crown clusters • pnie',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('40  •  Żurawie i światła')
surface('Żuraw','6d6975',.7)
surface('Lotki','3b3840',.7)


def zurawie(u0, top, d=58.):
    """Cranes on their way south: a wedge of slender birds that comes towards us."""
    b, r = city_parts(), Random(9)
    x0, z0 = lens.at(u0,top,d)
    g = 1./lens.scale(d)
    for i in range(11):
        s, k = (1 if i%2 else -1), (i+1)//2
        x, z = x0+(s*.43*k+r.uniform(-.03,.03))*g, z0+(.13*k*(1.2 if s > 0 else .75)+r.uniform(-.02,.02))*g
        q = Uklad(b,x,d+1.1*k*g,z,.12*s,.37*g*(1.-.02*k))
        bije = (.55,.2,-.15,.4)[i%4]                            # how far the wings are up
        q.add([(-.05,-.75,.06),(.05,-.75,.06),(.075,0,-.02),(-.075,0,-.02),(.03,.75,-.03),(-.03,.75,-.03),(0,0,.09)],[(0,1,6),(1,2,6),(2,4,6),(4,5,6),(5,3,6),(3,0,6),(3,2,1,0),(5,4,2,3)],'Żuraw')
        for e in (-1,1):
            p = [(0,-.2,.04),(0,.18,.04),(e*.5,.12,.04+.42*bije),(e*.5,-.17,.05+.42*bije),(e*1.05,.16,.02+.62*bije),(e*1.02,-.05,.03+.62*bije)]
            for f,m in (((0,1,2,3),'Żuraw'),((3,2,4,5),'Lotki')):
                q.face([p[t] for t in f],m)
                q.face([p[t] for t in f[::-1]],m)
    gotowe(b,'Żurawie')


zurawie(7.05,.39)
for nazwa,p,moc,r,ton in lampy:
    lamp(nazwa+' • Światło',xyz(*p),moc,r,ton)
fazy = dict(night=1.,dusk=.85,evening=.1,dawn=.4,day=.01)


def reflektor(nazwa, p, q, moc, r, ton='ffca8c'):
    """A floodlight from p towards q. It is off by day."""
    ob = lamp(nazwa+' • Światło',xyz(*p),moc,r,ton,xyz(*q))
    for klatka,pora in moments:
        key(ob.data,'energy',moc*fazy[pora],klatka)


pal = Uklad(city_parts(),*PAL,PIETRO,SKRET)
for (u,v,w),moc,ton in (((-.4,2.6,.9),44.,'c8e070'),((1.1,2.5,2.9),40.,'ffcf62'),((-.5,3.6,4.6),40.,'d4e070'),((.4,3.,6.6),26.,'ffd36a'),((4.2,1.6,.9),30.,'c4de6c'),((3.7,2.6,3.2),28.,'ffcb5e'),
                        ((-3.4,3.3,1.1),20.,'c4de6c'),((-3.4,3.5,3.4),22.,'ffcb5e'),((6.3,1.9,1.4),12.,'d4e070'),((.4,.1,1.1),10.,'ffc25a')):
    lamp('Palmiarnia • Światło',xyz(*pal.punkt(u,v,w)),moc,.22,ton).visible_glossy=False
lamp('Palmiarnia • Winobranie',xyz(*pal.punkt(.4,-1.56,1.52)),13.,.37,'ffb96c').visible_glossy=False
lamp('Taras • Schody',xyz(SCIEZKA.at(SCIEZKA.dlug)[0],TARAS[2]-1.5,PIETRO+.81),
     14.,.46,'ffc577').visible_glossy=False
for x,d,moc in ((-1.2,-3.4,15.),(1.4,-3.7,14.),(3.6,-4.,13.),(5.7,-3.2,15.),(8.,-3.5,15.),(9.7,-2.2,11.)):
    lamp('Taras • Światło',xyz(x,d,PIETRO+.95),moc,.16,'ffb765')
for (a,c),moc in zip(slup,(16.,22.,22.,22.,24.)):
    lamp('Sznur • Światło',xyz((a[0]+c[0])/2,(a[1]+c[1])/2,(a[2]+c[2])/2-.3),moc,.2,'ffb765')
for x,d,moc in ((-10.9,4.3,15.),(-6.2,1.5,13.),(-9.4,1.9,13.),(-10.9,8.6,13.),(-5.4,6.6,12.),(-8.,12.2,10.)):
    lamp('Rynek • Światło',xyz(x,d,1.25),moc,.14,'ffb765')
for p,q,moc,r in (((-9.3,4.6,.3),(-8.,8.4,3.2),60.,.4), ((-6.7,4.4,.3),(-7.8,8.4,3.6),60.,.4), ((-7.9,6.9,2.2),(-7.9,8.6,5.6),18.,.2),
                  ((-5.2,-1.6,.6),(-5.3,1.2,2.4),26.,.3), ((-4.,.2,1.6),(-4.7,2.8,1.4),14.,.3)):
    reflektor('Stare Miasto',p,q,moc,r)
reflektor('Domek Winiarski',pal.punkt(-3.1,-4.,.25),pal.punkt(-3.3,-1.6,1.7),20.,.3)
x, d, z = BACHUS
reflektor('Rydwan',(x+1.1,d-3.4,z+.5),(x,d,z-.6),34.,.25)
reflektor('Rydwan',(x+2.4,d-5.6,z-.9),(x+.9,d-2.6,z-1.6),26.,.25)
for e in (-1,1):
    reflektor('Żużel',(TOR[0]+3.4*e,TOR[1]-1.4,6.2),(TOR[0]+1.4*e,TOR[1],1.),150.,.5,'f2f4ff')
    reflektor('Wieża Braniborska',(WIEZA[0]+1.6*e,WIEZA[1]-2.3,teren(*WIEZA)+.3),(*WIEZA,teren(*WIEZA)+3.4),34.,.3)
print('LAMPY',sum(o.type == 'LIGHT' for o in sc.objects),flush=True)
