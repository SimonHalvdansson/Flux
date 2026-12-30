"""Aix-en-Provence. Montagne Sainte-Victoire from the painters' garden on the hill of Les Lauves.

The camera looks east, bearing 95 degrees: x points to 185, d to 95. True order from left to right: the long ridge that falls to the north, the
dam of Bimont (93 degrees, 7.4 km), the far, highest part of the ridge (94, 14.5 km), the Croix de Provence on the western summit (98, 11 km), the
steep drop to the south. The evening sun belongs in the west and stands on the right.

Changed for the picture: some 45 degrees of the horizon are gathered in a narrow frame. The mountain is therefore two to three times too steep, as the
painters drew it, and the cross is about three times too large.
Taken from the research notes: the bearings, limestone, 948 and 1011 m, the arch of the dam (180 m long, 87.5 m high), terraces with olives, cypresses and broom.
Drawn from memory and not checked: the outline and the ribs of the mountain, the shelf of the Cengle at its right foot, the ochre quarries of Bibémus and
their place, the ranges behind, the iron cage on the village tower, the colours of roofs and fields.
Invented: the layout of the garden, its people and their pictures, the stone hut, the country house with its basin, the square with its fountain and market,
the road with its plane trees, the farms, the site of the village.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pente, cible = 13.5, 4.6
aim_camera(xyz(0.,-focus*cos(radians(pente)),cible+focus*sin(radians(pente))),pente,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from civic import lathe, rings
from hillside import TreeSpan, color, foliage, key, lamp, moments

lens, hasard = bd.Lens(), Random(1902)              # the year in which Cézanne moved into his studio on this hill
PLAINE, PROCHE, LOIN, FIN = -5., 13., 64., 92.      # level of the plain, where it begins to recede, where things have shrunk to a quarter, its end
PEINT = 54.                                         # behind this the countryside belongs to the painted sky
PIED, HORIZON = .512, .518                          # rows of the frame: foot of the mountain, end of the plain
AIR = (14.,0.,FIN,.26)                              # the air over the fields


def lisse(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- Materials --------------------------------------------------------------------------------------------------------

for n,a,b in (('Enduit ocre','e6b56e','c99250'), ('Enduit jaune','efcb86','d3a862'), ('Enduit rose','dda27f','bd7d5c'), ('Enduit crème','f1dfbb','d6bf96'), ('Enduit pêche','e8bb92','cb966b'), ('Enduit brique','cf8660','ab6443'),
              ('Pierre claire','e6d8bb','c6b290'), ('Pierre moulurée','f1e6cd','d3c4a4'), ('Calcaire','dccdb0','b5a283'), ('Mousse','6f8a45','46602c'), ('Bois','a87c50','7d5834'), ('Bois gris','a2917a','77674f'), ('Vieux fer','4a4b4a','34332f'),
              ('Écorce','938879','5f554a'), ('Écorce de pin','a1694a','6d4530'), ('Écorce de platane','cbbf9f','97906c'), ('Terre cuite','c97a52','9c5636'), ('Paille','e6c884','c5a05a'), ('Osier','c39a62','8f6a3c'),
              ('Grès ocre','dba56c','bc7f48'), ('Grès orange','cf8f5c','ab6b3a'), ('Grès jaune','e8cb9c','cda271'), ('Béton','d3cfc6','b3ada2')):
    surface(n,a,.88,texture=(b,(2.2,2.4,2.8),.012))
PIERRES = ('Moellon clair','Moellon gris','Moellon doré','Moellon roux','Moellon pâle')
for n,a,b in zip(PIERRES,('d6cdba','bcb5a6','cbbb9c','c4ab8c','e6dfcf'),('ada18b','8f887a','a18d6c','9c8064','c3b9a4')):
    surface(n,a,.92,texture=(b,(4.2,4.4,5.),.03))
surface('Joint','6b5b47',.95,texture=('43382b',(5.,5.,5.),.03))
for n,a,b,k,c in (('Herbe sèche','bcae69','85874a',1.1,.06), ('Garrigue','9a9a58','71793f',1.2,.05), ('Prairie','9fae5c','768a42',1.3,.05), ('Terre du jardin','b98a5e','936843',2.4,.04), ('Gravier','e3d2b0','c4ae88',5.,.03), ('Dalles de la place','dccbaa','baa684',1.8,.01)):
    surface(n,a,.94,texture=(b,(k,)*3,c))
city_paving(material('Dalles de la place'),.42,.3,.2)
TUILES = ('Tuiles roses','Tuiles rousses','Tuiles paille','Tuiles vieilles')
for n,a,b in zip(TUILES,('cf8f68','c07650','d9a878','a97459'),('a3623f','8d5033','ab7a4c','7c5040')):
    city_pantiles(n,a,b,rib=.13,course=.09)
for n,a,r,m in (('Blanc','fbf6ea',.6,0.), ('Volet bleu','8fb0bd',.6,0.), ('Volet gris','b4bfb8',.6,0.), ('Volet vert','6f9078',.6,0.), ('Volet lavande','9c9cc0',.6,0.), ('Volet brun','8a6044',.6,0.), ('Porte','6d4a33',.6,0.), ('Creux','4b3d33',.95,0.),
                ('Peau','d89f78',.7,0.), ('Cheveux','4a3a30',.8,0.), ('Barbe','d8d2c6',.85,0.), ('Fer','33383a',.45,.4), ('Bronze','8d7443',.4,.6), ('Toile rouge','d1493a',.7,0.), ('Toile blanche','fbf5e6',.7,0.), ('Toile jaune','f0bf4b',.7,0.),
                ('Toile verte','5a9273',.7,0.), ('Toile bleue','4b83b0',.7,0.), ('Blouse bleue','6f93b8',.8,0.), ('Blouse écrue','efe3c8',.8,0.), ('Velours','5b5348',.85,0.), ('Marine','37485f',.85,0.), ('Ruban','3c3330',.8,0.)):
    surface(n,a,r,m)


def lueur(nom, ton, eteint, **heures):
    """A surface with a light of its own at each hour. eteint is its colour without it."""
    bs = surface(nom,ton,.24,0,None,1.).node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = color(eteint)
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',heures[phase],f)


lueur('Fenêtre','ffb562','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
lueur('Vitre','ffb562','51626b',day=0.,evening=.05,dusk=.1,night=.1,dawn=.05)
lueur('Lampe','ffdc9c','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
lueur('Guirlande','ffd48a','f4e6c8',day=.05,evening=.9,dusk=2.2,night=3.,dawn=.5)
VOLETS = ('Volet bleu','Volet gris','Volet vert','Volet lavande','Volet brun')
ENDUITS = ('Enduit ocre','Enduit jaune','Enduit rose','Enduit crème','Enduit pêche','Enduit brique')


# --- Geometry ---------------------------------------------------------------------------------------------------------

class Repere(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, en, x=0., d=0., z=0., tour=0., k=1.):
        super().__init__()
        self.en, self.lieu, self.k = en, (x,d,z), k
        self.c, self.s = cos(tour)*k, sin(tour)*k

    def point(self, u, v, w=0.):
        x, d, z = self.lieu
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.en.point(*p) if isinstance(self.en,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.lieu
        self.en.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Voie:
    """A smooth way through (x, d) points. Offsets count to its left."""
    def __init__(self, points, pas=.4):
        via = np.array(bd._walk(points,pas))
        self.p, self.t = via[:,:2], via[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.long = float(self.s[-1])

    def en(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def loin(self, x, d):
        """Distance from the way."""
        x, d = np.asarray(x,float), np.asarray(d,float)
        best = np.full(x.shape,1e9)
        for (a,b),(p,q) in zip(self.p[:-1:2],np.vstack((self.p[2::2],self.p[-1:]))):
            n = (p-a)**2+(q-b)**2
            if n > 1e-9:
                t = np.clip(((x-a)*(p-a)+(d-b)*(q-b))/n,0,1)
                best = np.minimum(best,np.hypot(x-a-t*(p-a),d-b-t*(q-b)))
        return best


def maille(nom, V, F, mats, ids=None, lisse_=True):
    """A mesh from arrays of camera-local corners."""
    V = np.asarray(V,float)
    w = np.stack((C*V[:,0]+S*V[:,1],-S*V[:,0]+C*V[:,1],V[:,2]),1)
    return mesh(nom,w.tolist(),np.asarray(F).tolist(),mats,lisse_,None if ids is None else [int(i) for i in ids])


def nappe(nom, xs, ds, haut, m, garde=None):
    """Ground over a grid. ds may be a function of (x, share) for a strip between two curves; garde(x, d) keeps a cell."""
    if callable(ds):
        n, f = ds.n, ds
        X = np.repeat(np.asarray(xs)[:,None],n+1,1)
        D = np.stack([f(np.asarray(xs),j/n) for j in range(n+1)],1)
    else:
        X, D = np.meshgrid(xs,ds,indexing='ij')
    n = X.shape[1]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(X.shape[0]-1),np.arange(n-1),indexing='ij'))
    k = i*n+j
    F = np.stack((k,k+n,k+n+1,k+1),1)
    if garde is not None:
        F = F[garde((X[:-1,:-1]+X[1:,1:]).ravel()/2,(D[:-1,:-1]+D[1:,1:]).ravel()/2)]
    use, F = np.unique(F,return_inverse=True)
    x, d = X.ravel()[use], D.ravel()[use]
    return maille(nom,np.stack((x,d,haut(x,d)),1),F.reshape(-1,4),m)


def entre(a, b, n):
    """Rows between two curves over x, for nappe()."""
    f = lambda x,t: a(x)*(1-t)+b(x)*t
    f.n = n
    return f


def ruban(nom, via, large, haut, m, s0=0., s1=None, pas=.6):
    """A path on the ground, three strips wide so that it follows a slope."""
    s = np.linspace(s0,via.long if s1 is None else s1,max(3,round(((via.long if s1 is None else s1)-s0)/pas)))
    w = large if callable(large) else lambda q: large
    P = np.array([[via.en(q,o*w(q))[:2] for o in (.5,.17,-.17,-.5)] for q in s])
    V = np.concatenate((P.reshape(-1,2),haut(P[...,0].ravel(),P[...,1].ravel())[:,None]),1)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(len(s)-1),np.arange(3),indexing='ij'))
    k = i*4+j
    return maille(nom,V,np.stack((k,k+1,k+5,k+4),1),m)


def vitre(q, u0, u1, z0, z1, v, m):
    """An upright pane that faces the front."""
    q.face([(u0,v,z0),(u1,v,z0),(u1,v,z1),(u0,v,z1)],m)


def deux_pans(q, w, l, h, monte, tuile, pignon, saillie=.12, z=0.):
    """A saddle roof whose ridge runs along the front, over a body of w x l and height h."""
    a, b, k = w/2, l/2, 2*monte/l
    for t in (-1,1):
        e = [(-a-saillie,t*(b+saillie)),(a+saillie,t*(b+saillie))]
        r = [(-a-saillie,0.),(a+saillie,0.)]
        lo, hi = z+h-k*saillie, z+h+monte
        f = [(*e[0],lo+.05),(*e[1],lo+.05),(*r[1],hi+.05),(*r[0],hi+.05)]
        g = [(*e[0],lo),(*e[1],lo),(*r[1],hi),(*r[0],hi)]
        q.face(f if t < 0 else f[::-1],tuile)
        q.face(g[::-1] if t < 0 else g,'Terre cuite')
        q.face([g[0],g[1],f[1],f[0]][::-t],'Terre cuite')
        for s in (0,1):
            q.face([g[s],f[s],f[3-s],g[3-s]][::t*(1-2*s)],'Terre cuite')
    for s in (-1,1):
        q.face([(s*a,-s*b,z+h),(s*a,s*b,z+h),(s*a,0.,z+h+monte)],pignon)


def quatre_pans(q, w, l, h, monte, tuile, saillie=.12, z=0.):
    """A hipped roof over a body of w x l."""
    a, b = w/2, l/2
    e, f = (max(.03,a-.9*b),.03) if w > l else (.03,max(.03,b-.9*a))
    r = lambda p, o, t: [(-p,-o,t),(p,-o,t),(p,o,t),(-p,o,t)]
    rings(q,[r(a+saillie,b+saillie,z+h-.02),r(a+saillie,b+saillie,z+h+.05),r(e,f,z+h+monte)],tuile)


def reverbere(p, x, d, z, h=1.15, watt=0.):
    """A lamp post with one lantern."""
    p.vertical(x,d,z-.02,z+.1*h,.036*h,'Fer',.026*h,6)
    p.vertical(x,d,z+.1*h,z+.84*h,.016*h,'Fer',.012*h,5)
    p.vertical(x,d,z+.84*h,z+.96*h,.034*h,'Lampe',.056*h,6)
    p.vertical(x,d,z+.96*h,z+1.04*h,.066*h,'Fer',.01*h,6)
    if watt:
        x, d, z = p.point(x,d,z+.78*h) if isinstance(p,Repere) else (x,d,z+.78*h)
        lamp('Réverbère',xyz(x,d-.09*h,z),watt,.1*h,'ffc27c')


def lanterne(p, x, d, z, watt=0., h=.42):
    """A lantern that stands on a wall."""
    p.block(x,d,z+.03*h,.5*h,.5*h,.1*h,'Fer')
    p.block(x,d,z+.42*h,.38*h,.38*h,.66*h,'Lampe')
    p.vertical(x,d,z+.75*h,z+h,.36*h,'Fer',.05*h,4)
    if watt:
        lamp('Lanterne',xyz(x,d-.34*h,z+.7*h),watt,.14,'ffc27c')


def guirlande(p, a, b, fleche=.35, n=12):
    """A string of bulbs between two points."""
    pts = [tuple(a[k]+(b[k]-a[k])*t-(4*fleche*t*(1-t) if k == 2 else 0.) for k in range(3)) for t in np.linspace(0.,1.,n+1)]
    for f,g in zip(pts,pts[1:]):
        p.tube(f,g,.007,'Fer',n=3)
    for u,v,w in pts[1:-1]:
        p.vertical(u,v,w-.08,w-.012,.022,'Guirlande',.034,5)


# --- Lie of the land --------------------------------------------------------------------------------------------------

_ds = np.linspace(-90.,170.,1041)
_base = lens.recede(PROCHE,PLAINE,FIN,HORIZON)
_zs = np.array([_base(float(d)) for d in _ds])
base = lambda d: np.interp(d,_ds,_zs)
ROUTE = Voie([(1.,-9.),(1.,2.),(1.,10.),(1.,18.),(1.1,25.),(1.7,31.),(2.3,37.),(1.9,43.),(.3,49.),(-1.5,55.),(-2.,62.),(-1.2,70.),(-2.,79.),(-2.8,92.)])
COLLINES = (  # rolling ground: middle, half widths, height, how much it leans in depth over x
    (-19.,24.,10.5,5.2,2.1,.1), (16.5,27.,10.,5.8,2.3,-.12), (-7.8,42.5,6.4,4.6,2.,.05), (12.6,43.5,8.6,5.6,2.9,-.05), (-28.,47.,11.,7.,3.,.1),
    (30.,49.,11.,7.,3.,-.1), (2.,60.,9.,4.6,1.6,.1), (-18.,63.,10.,5.4,2.4,-.1), (20.,64.,11.,5.4,2.5,.1), (-3.,82.,14.,5.,1.6,0.), (-34.,80.,14.,6.,2.6,0.), (32.,81.,13.,6.,2.6,0.))


def plaine(x, d):
    """The countryside below the hill."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = base(d)
    haut = np.zeros(np.broadcast(x,d).shape)
    for a,b,p,q,h,k in COLLINES:
        haut = haut+h*np.exp(-((x-a)/p)**2-((d-b-k*(x-a))/q)**2)
    val = 1-.8*np.exp(-(ROUTE.loin(x,d)/3.4)**2)
    return z+haut*np.where(d > 12.,val,1.)*lisse((d-10.)/6.)


GRADINS = ((-53.5,.7,.16,.4,1.2,.035), (-45.2,.8,.14,2.,2.5,.035), (-37.6,.6,.17,1.,3.75,.008))   # walls: depth, wave, level on top and slope behind
mur = lambda k: lambda x: GRADINS[k][0]+GRADINS[k][1]*np.sin(GRADINS[k][2]*np.asarray(x,float)+GRADINS[k][3])
bord = lambda x: -30.2-.011*np.asarray(x,float)**2          # where the garden ends
MARCHES = ((3.1,0),(-2.5,1),(1.3,2))                        # the three flights of steps: x and wall


def jardin(x, d):
    """The three terraces of the garden."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = .02*(d+62.)
    for k,(*_,h,p) in enumerate(GRADINS):
        z = np.where(d > mur(k)(x),h+p*(d-mur(k)(x)),z)
    return z+.035*bd._noise(x*.6,d*.6,5)


def sol(x, d):
    """Any ground in front of the painted distance."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    t = lisse((d-bord(x))/14.)
    return np.where(d <= bord(x),jardin(x,d),(1-t)*3.8+t*plaine(x,d))


z_en = lambda x, d: float(sol(x,d))
taille = lambda d: exp(-RETRAIT*max(0.,min(1.2,(d-PROCHE)/(LOIN-PROCHE))))   # forced perspective behind the bastide
RETRAIT = 1.35


# --- Sainte-Victoire --------------------------------------------------------------------------------------------------
group('09  •  Sainte-Victoire')
CRETE = ((-26.,.7), (-23.5,1.2), (-21.,1.75), (-18.5,2.35), (-16.5,2.95), (-14.6,3.25), (-12.6,3.85), (-10.8,4.45), (-9.4,4.7), (-8.,5.15), (-6.9,5.4), (-5.8,5.85), (-4.8,6.35), (-3.9,6.55), (-3.,7.05), (-2.2,7.55), (-1.4,7.78), (-.5,7.82), (.3,8.02),
         (1.,8.45), (1.5,8.8), (2.,8.9), (2.35,8.75), (2.65,8.2), (2.95,7.4), (3.35,6.95), (3.9,6.75), (4.35,6.25), (4.75,5.35), (5.2,4.55), (5.75,3.95), (6.4,3.3), (7.2,2.65), (8.2,2.1), (9.4,1.7), (11.,1.3), (13.,1.), (16.,.7), (20.,.45), (26.,.2))
ARETES = (  # ribs from the crest to the foot: points (u, w, h), then how fast the ground falls to the left and to the right of them
    (((2.,0.,8.85),(1.65,.6,7.9),(.9,1.5,6.7),(.45,2.6,5.6),(-.35,4.1,4.1),(-1.1,5.9,2.6),(-1.9,8.,1.2),(-2.4,10.,.1)),1.35,.95),
    (((-1.4,0.,7.7),(-2.2,1.1,6.6),(-3.6,2.6,5.2),(-4.6,4.4,3.7),(-6.1,6.5,2.1),(-7.2,8.6,.7)),1.25,.85),
    (((-4.8,0.,6.3),(-6.1,1.4,5.2),(-7.7,3.2,3.9),(-9.,5.3,2.4),(-10.4,7.6,1.)),1.1,.8),
    (((-8.,0.,5.1),(-9.8,1.8,4.),(-11.6,4.,2.7),(-13.2,6.6,1.3)),1.,.7),
    (((-12.6,0.,3.8),(-14.4,2.1,2.9),(-16.2,4.8,1.7),(-17.6,7.4,.7)),.85,.6),
    (((-16.5,0.,2.9),(-18.6,2.4,2.),(-20.6,5.4,.9)),.75,.55),
    (((-21.,0.,1.7),(-23.,2.6,1.),(-24.6,5.6,.4)),.6,.5),
    (((2.95,0.,7.35),(3.2,1.,6.2),(3.65,2.3,4.9),(3.75,4.,3.6),(4.2,6.1,2.2),(4.6,8.4,.8)),1.4,1.05),
    (((4.35,0.,6.2),(4.8,1.1,4.8),(5.5,2.7,3.5),(6.,4.7,2.2),(6.8,7.2,.9)),1.4,.9),
    (((6.4,0.,3.25),(7.4,1.7,2.4),(8.3,3.8,1.6),(9.4,6.3,.6)),1.1,.7),
    (((9.4,0.,1.65),(10.8,2.2,1.1),(12.,5.,.5)),.7,.5))


def eperons(forme, us, ws, traits, pas, ecart, long_, saut, large, rng):
    """Spurs that branch off to both sides of the lines in traits: sharp on top, creased where two of them meet. Adds them to forme and returns their own lines."""
    du, dw, fils = us[1]-us[0], ws[1]-ws[0], []
    for ligne in traits:
        reste, cote = pas*rng.uniform(.3,.9), rng.choice((-1,1))
        for (a,b),(c,d) in zip(ligne,ligne[1:]):
            l = hypot(c-a,d-b)
            while reste < l:
                t = reste/l
                u, w, cap = a+(c-a)*t, b+(d-b)*t, atan2(d-b,c-a)+cote*rng.uniform(*ecart)
                cap = min(max(cap,.18),pi-.18)              # always towards the foot
                L = long_*rng.uniform(.7,1.3)
                m = (u+.5*L*cos(cap),w+.5*L*sin(cap))
                cap += rng.uniform(-.1,.3)*(1 if cap < pi/2 else -1)
                fils.append(((u,w),m,(m[0]+.5*L*cos(cap),m[1]+.5*L*sin(cap))))
                cote = -cote
                reste += pas*rng.uniform(.35,.75)
            reste -= l
    plus = np.zeros((len(us),len(ws)))
    for ligne in fils:
        h, e = saut*rng.uniform(.6,1.25), large*rng.uniform(.8,1.2)
        for k,((a,b),(c,d)) in enumerate(zip(ligne,ligne[1:])):
            i = slice(max(0,int((min(a,c)-e-us[0])/du)),int((max(a,c)+e-us[0])/du)+2)
            j = slice(max(0,int((min(b,d)-e)/dw)),max(0,int((max(b,d)+e)/dw)+2))
            x, y = us[i][:,None]-a, ws[j][None]-b
            if not x.size or not y.size:
                continue
            t = np.clip((x*(c-a)+y*(d-b))/((c-a)**2+(d-b)**2),0,1)
            s = (k+t)/2
            p = h*np.minimum(1.,3.*s+.25)*(1-s)**.8
            plus[i,j] = np.maximum(plus[i,j],p-h*np.hypot(x-t*(c-a),y-t*(d-b))/e)
    return forme+plus, fils


def relief():
    """Height, colour and light of the mountain over (u, w), in frame metres: u across, w from the crest towards the viewer."""
    left, right, fond_ = -26., 26., 10.
    us, ws = np.linspace(left,right,694), np.linspace(0.,fond_,301)
    du, dw = us[1]-us[0], ws[1]
    px, ph = np.array([p[0] for p in CRETE]), np.array([p[1] for p in CRETE])
    line = sum(np.interp(us+o,px,ph) for o in (-.12,-.06,0.,.06,.12))/5.
    line = line+np.clip(line/3.,.2,1.)*(.07*bd._fractal(us*.9,us*0+2.7,5,3)+.045*bd._fractal(us*3.3,us*0+7.1,9,4,.6))
    U, W = np.meshgrid(us,ws,indexing='ij')
    F = W/fond_
    # Everything wanders a little, more towards the foot.
    Q = U+(.55*bd._noise(U*.33,W*.42+2.,21)+.2*bd._noise(U*.9,W*1.1+5.,22))*np.minimum(1.,2.2*F)
    faces = [np.interp(Q,us,line)*(1-F)**1.7]
    for pts,kl,kr in ARETES:
        best = np.full(U.shape,-9.)
        for (a,b,h),(c,d,g) in zip(pts,pts[1:]):
            x, y = c-a, d-b
            t = np.clip(((Q-a)*x+(W-b)*y)/(x*x+y*y),0,1)
            e, f = Q-a-x*t, W-b-y*t
            best = np.maximum(best,h+(g-h)*t-np.where(x*f-y*e > 0,1.7*kl,1.1*kr)*np.hypot(e,f*.75)**1.06)
        faces.append(best)
    haut = np.log(sum(np.exp(9.*np.clip(t,-4,None)) for t in faces))/9.
    plein = np.clip(haut/2.2,0.,1.)
    # Spurs off the ribs and off the crest, then smaller ones off those.
    rng = Random(1839)
    traits = [[(u,w) for u,w,_ in pts] for pts,_,_ in ARETES]+[[(-25.,0.),(-8.,0.),(1.8,0.)],[(26.,0.),(2.2,0.)]]
    plus, fils = eperons(np.zeros_like(haut),us,ws,traits,1.15,(.55,1.),2.3,SAUT[0],.62,rng)
    menu, petits = eperons(np.zeros_like(haut),us,ws,fils,.5,(.5,1.),.95,SAUT[1],.26,rng)
    glisse = np.clip((us[:,None]+0*W+.16*bd._noise(U*1.9,W*1.7,23)-us[0])/du,0,len(us)-1.001)     # their lines waver
    i, t = glisse.astype(int), glisse%1.
    j = np.arange(len(ws))[None]
    plus = plus+menu
    plus = plus[i,j]*(1-t)+plus[i+1,j]*t
    haut = np.minimum(haut+plus*(.25+.75*plein)*np.clip((1-F)*2.6,0,1),line[:,None]-.35*np.minimum(W,.3))
    # Beds of limestone that dip to the left with the long ridge, folded in the middle.
    cote = haut-.3*U+.6*np.sin(.5*U+.3*W+1.1)*np.exp(-((U+1.)/7.)**2)+.9*bd._fractal(U*.21,W*.26,51,3)
    q = cote/.95+.25*bd._noise(U*.5,cote*1.3,53)
    n, r = np.floor(q), q-np.floor(q)
    longueur = np.clip(.3+1.9*bd._fractal(U*.42+3.1*n,W*.5+n*1.7,57,3),0,1)
    force = longueur*lisse((haut-1.6)/1.6)*lisse(F/.04)*(.62+.38*lisse((U-1.)/4.))
    haut = haut+.95*(n+lisse((r-.5)/.36)-q)*force*.75
    falaise = np.exp(-((r-.68)/.16)**2)*force
    L_ = W+.9*haut                                  # along the face, so that nothing smears down a cliff
    haut = haut+np.clip(F*9,0.,1.)*(.3+.7*plein)*(.05*bd._fractal(U*2.3,L_*2.1,41,4,.6)+.03*bd._fractal(U*7.1,L_*6.3,43,2))
    gu, gw = np.gradient(haut,us,ws)
    raide = np.sqrt(gu*gu+gw*gw)
    fond = np.clip((bd._blur(haut,7)-haut)/.16,0,1)
    # Bare on top and on the right, scrub in the hollows and on the left, pines below.
    tache, fin = bd._fractal(U*1.05,L_*1.1,61,4), bd._fractal(U*5.1,L_*5.2,63,3,.6)
    nord = lisse((1.5-U)/9.)
    garrigue = np.clip(.5+(4.3+1.15*nord+.9*tache-haut)/2.2+.75*fond+.5*fin-.55*np.clip(raide-1.1,0,1)-.5*falaise,0,1)*.86
    pins = np.clip((1.75+.75*nord+1.*tache+.75*fond-haut)/.5,0,1)*(1-.55*np.clip(raide-1.5,0,1))
    haut = haut+.06*pins*(.5+.75*bd._noise(U*6.3,W*7.3,71)+.45*bd._noise(U*12.9,W*14.7,73))+.02*garrigue*fin
    gu, gw = np.gradient(haut,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    soleil, suns = [], bd._suns()
    for phase in ('evening','dawn','day'):
        x, w, z = suns[phase]
        soleil.append(np.clip((-gu*x-gw*w+z)/norm,0,1)*bd._shadow(haut,du,dw,suns[phase]))
    soleil = [k*t for k,t in zip((.92,.95,.78),soleil)]         # held back, or the light rock loses its colour
    ouvert = np.clip(1.-(bd._blur(haut,5)-haut)/.2*.6,.35,1.35)*(.56+.26/norm)
    ton = lambda h: np.array(color(h)[:3])
    a = np.clip(.5+.9*bd._fractal(U*1.3,cote*2.2,81,4),0,1)[...,None]
    pierre = ton('efd3ad')*a+ton('c29f8a')*(1-a)
    b = np.clip(1.5*bd._fractal(U*2.6+.4*cote,cote*.7,83,3)-.1,0,1)[...,None]
    pierre = pierre*(1-.42*b)+ton('c98c60')*.42*b
    pierre = pierre*(1-.3*(np.exp(-((r-.42)/.09)**2)*np.clip(longueur*1.4,0,1)*force)[...,None])
    m = np.clip(.5+1.2*bd._noise(U*.8,L_*1.2,87),0,1)[...,None]
    vert = ton('5f7348')*m+ton('87875a')*(1-m)
    m = np.clip(.5+1.3*bd._noise(U*2.9,W*3.3,89),0,1)[...,None]
    foret = ton('33503a')*m+ton('4d6f45')*(1-m)
    # As the painters saw it: violet where the evening sun does not reach.
    ombre = np.clip(1.-soleil[0]/.42,0,1)[...,None]
    pierre = pierre*(1-.6*ombre)+ton('b3a9cf')*.6*ombre
    vert = vert*(1-.35*ombre)+ton('54667a')*.35*ombre
    g, t = garrigue[...,None], pins[...,None]
    return us, ws, line, haut, (pierre*(1-g)+vert*g)*(1-t)+foret*t, ouvert, soleil


SAUT = (.32,.2)                                             # height of the spurs and of the small ones


def victoire(d=168., brume_=.1, nw=92, echelle=.92):
    """The mountain in the painted sky layer, lit by hand. Returns a Range for things on top."""
    us, ws, line, haut, teinte, ouvert, soleil = relief()
    # Full detail in the middle, every other column on the long flanks.
    garde = np.nonzero((np.abs(us) < 11.4) | (np.arange(len(us))%2 == 0) | (np.arange(len(us)) == len(us)-1))[0]
    us, line, haut, teinte, ouvert, soleil = us[garde], echelle*line[garde], echelle*haut[garde], teinte[garde], ouvert[garde], [t[garde] for t in soleil]
    nf, fond_, grand, monte = len(ws)-1, ws[-1], float(line.max()), .3
    # Rows of the mesh stand closer together on the cliffs.
    pas = np.sqrt(np.diff(ws)**2+np.mean(np.abs(np.diff(haut[(us > -9.) & (us < 9.)],axis=1)),0)**2)
    arc = np.concatenate(((0.,),np.cumsum(pas)))
    rang = np.interp(np.linspace(0.,arc[-1],nw+1),arc,np.arange(nf+1.))
    lo = np.minimum(nf-1,rang.astype(int))
    part = rang-lo

    def pris(v):
        t = part[None,:,None] if v.ndim == 3 else part[None]
        return v[:,lo]*(1-t)+v[:,lo+1]*t
    haut, teinte, ouvert, *soleil = (pris(v) for v in (haut,teinte,ouvert,*soleil))
    ws = np.interp(rang,np.arange(nf+1.),ws)
    points = np.empty((len(us),nw+1,3))
    for j,w in enumerate(ws):
        a = d-w/lens.scale(d)*.9-lens.d
        v = (.5-PIED)*lens.rise+monte*(1-w/fond_)+haut[:,j]*(1-monte/grand)-1.2*max(0.,w/fond_-.92)/.08
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j,0], points[:,j,1], points[:,j,2] = lens.x+us*(a*lens.c-b*lens.s)/focus, a+lens.d, lens.z+b
    brume = np.clip(brume_+.24*(1-np.clip(haut/3.4,0,1))**1.4*(1-brume_),0,.97)
    # The foot goes on below the woods, for the last tab.
    pied = points[:,-1:].copy()
    pied[:,0,2] -= bd.SKIRT/lens.scale(d)
    points = np.concatenate((points,pied),1)
    teinte, ouvert, brume, *soleil = (np.concatenate((v,v[:,-1:]),1) for v in (teinte,ouvert,brume,*soleil))
    n = nw+2
    i, j = np.meshgrid(np.arange(len(us)-1),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    tone = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in teinte.reshape(-1,3).mean(0))
    ob = maille('Valley • Sainte-Victoire',points.reshape(-1,3),np.stack((k,k+1,k+n+1,k+n),1),bd._painted('Sainte-Victoire',brume_,.05,(11.,.1),tone))

    def attribut(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    rgba = np.ones((len(us),n,4))
    rgba[...,:3] = np.stack(soleil,-1)
    attribut('Sunlight','FLOAT_COLOR','color',rgba)
    rgba = rgba.copy()
    rgba[...,:3] = teinte
    attribut('Tint','FLOAT_COLOR','color',rgba)
    attribut('Openness','FLOAT','value',ouvert)
    attribut('Mist','FLOAT','value',brume)
    ob.visible_shadow = ob.visible_diffuse = False
    return bd.Range(lens,us,line,nw,points)


MONT = victoire()
bd.mountains('Préalpes',[(-31.,3.4),(-27.,4.1),(-23.5,4.9),(-20.5,4.4),(-18.,4.9),(-15.,4.2),(-12.,3.4),(-6.,2.6),(3.,2.8),(5.,3.7),(6.8,4.5),(8.4,4.8),(10.4,4.4),(12.4,4.9),(15.,4.5),(18.,5.),(21.,4.6),(24.,4.9),(31.,4.2)],
             256.,PIED,haze=.78,sky=.55,rugged=.5,treeline=.4,rock=('a7a4b4','7d7f98'),cover=('75859a','8b97a4'),seed=33,detail=.36,mist=.14)
bd.mountains('Sainte-Baume',[(-31.,.3),(2.,.4),(4.6,1.6),(6.2,2.9),(8.,3.6),(9.6,3.85),(12.,4.),(15.,3.75),(18.,4.),(21.5,3.6),(25.,2.9),(31.,2.2)],
             232.,PIED,haze=.6,sky=.32,rugged=.35,treeline=.75,rock=('b9b1b3','938e9c'),cover=('667b84','7f8f96'),seed=12,detail=.42,mist=.16)
bd.mountains('Concors',[(-31.,3.4),(-27.,3.8),(-23.,3.4),(-19.5,3.8),(-16.5,3.3),(-14.,2.7),(-11.,1.9),(-8.,1.2),(-4.,.7),(0.,.3),(31.,.2)],
             226.,PIED,haze=.56,sky=.28,rugged=.35,treeline=1.1,rock=('b3abaa','8f8a96'),cover=('5f7872','7a8b80'),seed=27,detail=.42,mist=.16)
bd.mountains('Aurélien',[(-31.,.1),(3.,.3),(5.4,1.3),(7.2,2.3),(8.8,2.75),(10.8,2.5),(13.,2.8),(16.,2.4),(18.5,2.6),(21.5,2.9),(25.,2.6),(31.,1.8)],
             208.,PIED,haze=.42,sky=.14,rugged=.5,treeline=.98,rock=('b7a592','8f8583'),cover=('4d6a57','6c8060'),seed=44,detail=.5,mist=.18)
bd.mountains('Ubacs',[(-31.,2.6),(-27.,2.3),(-23.,2.6),(-19.,2.),(-15.5,1.5),(-12.,1.),(-8.,.6),(-3.,.3),(31.,.2)],
             200.,PIED,haze=.38,sky=.12,rugged=.4,treeline=1.2,rock=('c0b5a8','9a928f'),cover=('4b6954','6c8059'),seed=52,detail=.45,mist=.18)


def croix():
    """The cross on the western summit."""
    x, d, z = MONT.crest(2.)
    e = 1./lens.scale(d)
    p = city_parts()
    fer, socle = bd._matter('4c5160',.12,.05), bd._matter('d8cdbd',.12,.05)
    p.block(x,d-.3,z+.02*e,.19*e,.19*e,.14*e,socle)
    p.block(x,d-.3,z+.33*e,.056*e,.056*e,.56*e,fer)
    p.block(x,d-.31,z+.42*e,.3*e,.05*e,.056*e,fer)
    p.draw('Valley • Croix de Provence',0,0,0).visible_shadow = False


croix()
bd.mountains('Cengle',[(-31.,.05),(5.6,.05),(6.6,.5),(7.8,1.15),(9.2,1.5),(11.,1.62),(13.5,1.6),(16.,1.68),(19.,1.62),(22.,1.7),(26.,1.6),(31.,1.5)],
             150.,PIED,haze=.22,sky=.06,rugged=.6,treeline=.97,rock=('cfae8a','a98a70'),cover=('5d7450','84905a'),seed=61,detail=.65,mist=.14)
BOIS = bd.hills('Bois de Bimont',[(-31.,1.5),(-26.,1.2),(-22.,1.5),(-18.,1.1),(-15.,1.35),(-12.,.95),(-9.6,1.2),(-7.4,.9),(-5.6,1.05),(-4.4,.7),(-3.6,.4),(-2.7,.3),(-1.9,.4),(-1.1,.7),(.2,.85),(2.2,.62),(4.4,.9),(6.6,.7),(9.,1.),(12.,.8),(15.5,1.1),(19.,.85),(23.,1.2),(31.,1.)],
                134.,HORIZON-.002,haze=.18,woods=('41603f','6d8450'),canopy=.13,detail=.75,seed=71,mist=.1,lights=(26,-16.,16.))


def barrage(u=-2.7, large=2.2, haut=1.42):
    """The arch dam of Bimont, tiny in its gorge below the ridge. We see the hollow side."""
    d = 138.
    x, z = lens.at(u,HORIZON-.0025,d)
    e = 1./lens.scale(d,z)
    beton, clair, ombre = bd._matter('a99e8e',.14,.05,shade=.78,grain=.8), bd._matter('dcd0bc',.12,.05,shade=.9), bd._matter('6f6a68',.14,.05)
    p, n = city_parts(), 18
    def arc(i, k=1., t=0.):
        a = radians(-38.+76.*i/n)
        r = .5*large*e*k/sin(radians(38.))
        return x+r*sin(a), d+r*(cos(a)-cos(radians(38.)))-t
    for i in range(n):
        for j in range(4):                                  # the wall leans back a little towards its crest
            (a,b), (c,g) = (arc(q,.93+.07*j/4) for q in (i,i+1))
            (f,h), (k,l) = (arc(q,.93+.07*(j+1)/4) for q in (i,i+1))
            z0, z1 = z+haut*e*j/4, z+haut*e*(j+1)/4
            p.face([(a,b,z0),(c,g,z0),(k,l,z1),(f,h,z1)],beton)
        (a,b), (c,g) = arc(i,1.,.12), arc(i+1,1.,.12)
        p.face([(a,b,z+.93*haut*e),(c,g,z+.93*haut*e),(c,g,z+haut*e),(a,b,z+haut*e)],clair)
        p.face([(a,b-.05,z+.885*haut*e),(c,g-.05,z+.885*haut*e),(c,g-.05,z+.93*haut*e),(a,b-.05,z+.93*haut*e)],ombre)
        (f,h), (k,l) = arc(i,1.,-.7), arc(i+1,1.,-.7)
        p.face([(a,b,z+haut*e),(c,g,z+haut*e),(k,l,z+haut*e),(f,h,z+haut*e)],clair)
    for i in (7,8,9,10):                                    # the openings of the spillway
        (a,b), (c,g) = arc(i+.25,1.,.16), arc(i+.75,1.,.16)
        p.face([(a,b,z+.72*haut*e),(c,g,z+.72*haut*e),(c,g,z+.82*haut*e),(a,b,z+.82*haut*e)],ombre)
    p.draw('Valley • Barrage de Bimont',0,0,0).visible_shadow = False


barrage()
bd.mountains('Gorges',[(-6.4,.0),(-5.7,.35),(-4.9,1.),(-4.2,1.42),(-3.75,1.62),(-3.42,1.1),(-3.12,.45),(-2.9,.12),(-2.5,.1),(-2.28,.5),(-1.98,1.15),(-1.68,1.66),(-1.2,1.42),(-.5,1.),(.3,.4),(1.1,0.),(6.4,0.)],
             136.,HORIZON-.002,haze=.17,sky=.05,rugged=.35,spread=2.2,treeline=.78,canopy=.1,rock=('cdb594','a68e78'),cover=('3f5e3f','647c4c'),seed=77,detail=1.,mist=.08,extent=6.4)


# --- The countryside --------------------------------------------------------------------------------------------------
group('10  •  Campagne')
CULTURES = {  # crop: colour, shade, grain
    'blé': ('e2bd68','c99d48',2.2), 'chaume': ('ecd39c','d3b276',2.2), 'terre rouge': ('c26c43','9d4e2f',1.6), 'labour': ('ad7550','885639',2.), 'vigne': ('c98a5c','a9683f',1.8), 'lavande': ('c4a98c','a3876c',1.8),
    'pré': ('a3b05b','7f9247',1.2), 'luzerne': ('759653','587a3e',1.2), 'oliviers': ('c4ac7c','a78f5f',1.6), 'friche': ('b7ab68','96904f',1.3), 'bois': ('7c8450','5a663a',1.2), 'verger': ('b5a765','8f8a4a',1.4), 'tournesol': ('a98a55','8a6a3e',1.8)}
for n,(a,b,k) in CULTURES.items():
    bd._fade(surface('Champ • '+n,a,.95,texture=(b,(k,)*3,.03)),AIR,.05)
RANGS = {'vigne': ('4f7434','86a84c'), 'lavande': ('7f6796','bfa6c4'), 'blé': ('d0a650','edca7a')}
for n,(a,b) in RANGS.items():
    bd._fade(surface('Rangs • '+n,b,.95,texture=(a,(5.5,)*3,.05)),AIR,.05)
bd._fade(surface('Chemin','e6d2ab',.94,texture=('c9b087',(1.8,)*3,.02)),AIR,.05)
PLAN = (LOIN-PROCHE)/RETRAIT


def place(u, v):
    """From the even plan on which the fields are laid out to their place: they shrink with the distance."""
    u, v = np.asarray(u,float), np.asarray(v,float)
    k = np.maximum(1.,1.+v/PLAN)
    return u/k, np.where(v < 0.,PROCHE+v,PROCHE+PLAN*np.log(k))


def coin(i, j):
    """A corner of the crooked lattice of fields."""
    r = Random(i*7919+j*104729)
    u, v = 6.6*i+.22*11.*j+r.uniform(-1.4,1.4), 11.*j+r.uniform(-2.4,2.4)+1.6*sin(.6*i+j)
    return u, v


LIBRE = lambda x, d: (x > -11.) & (x < 13.) & (d < 12.6)     # kept for the country house and the square
PINS, OLIVIERS, CYPRES, BUISSONS, BALLES, SOLEILS = [], [], [], [], [], []      # trees of the plain, bales of straw, sunflowers: x, d, height
PIN_LIBRE = 0
MAS = ((-17.5,20.5,.35,1.), (17.,21.5,-.3,1.), (8.6,30.5,-.2,.95), (-6.8,32.,.5,.9), (24.,40.5,-.3,1.), (-24.,41.,.3,1.), (6.2,53.5,.2,.9), (-17.,57.,-.2,1.), (15.5,57.5,.3,1.), (-3.6,66.,.1,.9))


CHOISIS = {(-3,-1): 'tournesol', (-2,0): 'lavande', (-3,1): 'blé', (-2,1): 'vigne', (-1,1): 'pré', (-1,2): 'luzerne', (-4,2): 'lavande', (0,2): 'lavande', (-2,3): 'chaume', (0,3): 'vigne', (1,3): 'blé'}   # chosen by hand


def champs():
    """The patchwork: every field a crooked quadrilateral that follows the ground."""
    V, F, ids, slots, W, G, gid = [], [], [], {}, [], [], []
    pV, pF, pid = [], [], []
    noms = list(CULTURES)
    dernier = {}
    poids = {'blé': 13, 'chaume': 11, 'terre rouge': 12, 'labour': 5, 'vigne': 17, 'lavande': 9, 'pré': 10, 'luzerne': 7, 'oliviers': 9, 'friche': 5, 'bois': 10, 'verger': 5, 'tournesol': 0}
    rangs = {k: ([],[]) for k in RANGS}
    for j in range(-3,16):
        for i in range(-60,61):
            q = np.array([coin(i,j),coin(i+1,j),coin(i+1,j+1),coin(i,j+1)])
            n0, m0 = (3,4) if place(0.,11.*j+5.5)[1] > PEINT else (5,6)
            s, t = np.meshgrid(np.linspace(0,1,n0+1),np.linspace(0,1,m0+1),indexing='ij')
            uv = [(q[0,k]*(1-s)+q[1,k]*s)*(1-t)+(q[3,k]*(1-s)+q[2,k]*s)*t for k in (0,1)]
            x, d = place(*uv)
            cx, cd = float(x.mean()), float(d.mean())
            if cd > FIN+3. or np.abs(x).min() > lens.reach(cd)+3. or cd < -15. or LIBRE(x,d).any():
                continue
            r = Random(i*131+j*4099+17)
            libre = [k for k in noms if k not in (dernier.get((i-1,j)),dernier.get((i,j-1)))]
            genre = r.choices(libre,[poids[k] for k in libre])[0]
            sommet = float(plaine(cx,cd))-float(base(cd))
            if sommet > 1.15 and r.random() < .75:
                genre = 'bois'
            dernier[i,j] = genre
            genre = CHOISIS.get((i,j),genre)
            z = sol(x,d)
            if (i,j-1) not in dernier:              # an open front edge gets a skirt
                x, d, z = (np.concatenate((v[:,:1]-e,v),1) for v,e in ((x,0.),(d,.01),(z,.4)))
                m0 += 1
            loin = cd > PEINT
            v_, f_, i_ = (pV,pF,pid) if loin else (V,F,ids)
            a = sum(map(len,v_))
            v_.append(np.stack((x.ravel(),d.ravel(),z.ravel()),1))
            k = (np.arange(n0)[:,None]*(m0+1)+np.arange(m0)[None]).ravel()+a
            f_.append(np.stack((k,k+m0+1,k+m0+2,k+1),1))
            i_ += [slots.setdefault(genre,len(slots))]*len(k)
            ech = taille(cd)
            def en(s_, t_):
                u, v = ((q[0,k]*(1-s_)+q[1,k]*s_)*(1-t_)+(q[3,k]*(1-s_)+q[2,k]*s_)*t_ for k in (0,1))
                a, b = place(u,v)
                return float(a), float(b)
            if genre in RANGS and not loin:
                rv, rf = rangs[genre]
                n = r.choice((8,9,10)) if genre != 'blé' else 5
                dos = {'vigne': .3, 'lavande': .22, 'blé': .05}[genre]*max(.45,ech)
                long_ = r.random() < .72 or (i,j) in CHOISIS
                for a_ in range(n):
                    c, w = (a_+.5)/n, {'vigne': .27, 'lavande': .33, 'blé': .16}[genre]/n
                    ligne = np.linspace(.035,.965,34 if cd < 14. and genre != 'blé' else 18 if cd < 24. else 10 if cd < 30. else 6)
                    b0 = len(rv)
                    for t_ in ligne:
                        touffe = 0. if t_ in (ligne[0],ligne[-1]) else r.uniform(.62,1.3) if len(ligne) > 10 else 1.
                        for o,h in ((-w*max(.5,touffe),0.),(r.uniform(-.3,.3)*w*(len(ligne) > 10),dos*touffe),(w*max(.5,touffe),0.)):
                            a, b = en(c+o,t_) if long_ else en(t_,c+o)
                            libre_ = abs(a-float(np.interp(b,ROUTE.p[:,1],ROUTE.p[:,0]))) > .9*ech+.12
                            rv.append((a,b,z_en(a,b)+(.012+h if libre_ else -.1)))      # nothing grows on the road
                    for h in range(len(ligne)-1):
                        for o in (0,1):
                            f = [b0+3*h+o,b0+3*h+o+1,b0+3*h+o+4,b0+3*h+o+3]
                            rf.append(f if long_ else f[::-1])
            # What grows there.
            if genre == 'bois':
                for _ in range(r.randint(15,22)):
                    a, b = en(r.uniform(.03,.97),r.uniform(.03,.97))
                    PINS.append((a,b,2.5*ech*r.uniform(.75,1.2)))
            elif genre in ('oliviers','verger'):
                for a_ in range(5):
                    for b_ in range(5):
                        if r.random() < .93:
                            a, b = en((a_+.5)/5+r.uniform(-.03,.03),(b_+.5)/5+r.uniform(-.03,.03))
                            OLIVIERS.append((a,b,1.25*ech*r.uniform(.85,1.15),genre))
            elif genre == 'tournesol':
                for a_ in range(11):
                    for b_ in range(17):
                        SOLEILS.append((*en((a_+.5)/11+r.uniform(-.008,.008),(b_+.5)/17+r.uniform(-.014,.014)),.62*r.uniform(.85,1.12)))
            elif genre == 'chaume' and 13. < cd < 47.:
                for _ in range(9):
                    BALLES.append((*en(r.uniform(.08,.92),r.uniform(.08,.92)),ech))
            if r.random() < .3:                     # a windbreak of cypresses along one side
                n = r.randint(7,11)
                for k in range(n):
                    a, b = en(.02,(k+.5)/n)
                    CYPRES.append((a,b,2.3*ech*r.uniform(.8,1.15)))
            elif r.random() < (.75 if cd < 22. else .5):       # a hedge along the near side
                n = r.randint(5,10)
                for k in range(n):
                    a, b = en((k+r.random())/n,.02)
                    BUISSONS.append((a,b,.85*ech*r.uniform(.6,1.4)))
    mats = [material('Champ • '+k) for k in slots]
    maille('Farm parcels',np.concatenate(V),np.concatenate(F),mats,ids)
    maille('Valley • Campagne',np.concatenate(pV),np.concatenate(pF),mats,pid).visible_shadow = False
    for k,(rv,rf) in rangs.items():
        maille('Ground cover • rangs de '+k,rv,rf,material('Rangs • '+k))


champs()


nappe('Field',np.arange(-44.,44.1,1.),np.arange(-29.,17.,1.),lambda x,d: sol(x,d)-.015-.035*lisse((d-11.)/2.),'Garrigue',lambda x,d: (d > bord(x)-.6)&(np.abs(x) < 34.+.1*d))
s_ = next(float(q) for q in np.arange(40.,ROUTE.long,.5) if ROUTE.en(q)[1] > PEINT+1.5)
large_ = lambda s: (1.5-.5*float(lisse((s-34.)/6.)))*taille(ROUTE.en(s)[1])          # narrower behind the avenue
ruban('Gravel',ROUTE,large_,lambda x,d: sol(x,d)+.03,'Chemin',0.,s_)
ruban('Valley • Chemin',ROUTE,large_,lambda x,d: sol(x,d)+.03,'Chemin',s_,ROUTE.long).visible_shadow = False


# --- Houses -----------------------------------------------------------------------------------------------------------

def fenetre(q, u, z, w, h, v, volet, allume, fin=True):
    """A window in a wall that faces -v: lime surround, glass, bars off the middle, open shutters."""
    if fin:
        q.block(u,v-.012,z+h/2,w+.1,.03,h+.1,'Pierre moulurée')
        q.block(u,v-.045,z-.045,w+.17,.09,.04,'Pierre moulurée')
    vitre(q,u-w/2,u+w/2,z,z+h,v-.03,'Fenêtre' if allume else 'Vitre')
    if fin:
        q.block(u+.03*w,v-.036,z+h/2,.018,.012,h,'Blanc')
        q.block(u,v-.037,z+.62*h,w,.012,.016,'Blanc')
    if volet:
        for t in (-1,1):
            q.block(u+t*(.77*w+.055),v-.022,z+h/2,.5*w,.03,h+.03,volet)
            if fin:
                q.block(u+t*(.77*w+.055),v-.04,z+.78*h,.42*w,.008,.03,'Blanc')


def porte(q, u, w, h, v, m='Porte', cintre=False):
    q.block(u,v-.015,h/2,w+.14,.04,h+.09,'Pierre moulurée')
    q.block(u,v-.036,h/2-.01,w,.012,h-.02,m)
    q.block(u,v-.044,.42*h,.72*w,.008,.5*h,'Porte')
    if cintre:
        vitre(q,u-.4*w,u+.4*w,.78*h,.95*h,v-.045,'Fenêtre')


def genoise(q, w, l, h, rangs=2):
    """Rows of half tiles under the eaves, the Provençal cornice."""
    for k in range(rangs):
        q.block(0.,0.,h-.045-.07*(rangs-1-k),w+.07+.09*k,l+.07+.09*k,.05,('Terre cuite','Pierre moulurée')[k%2])


def maison(p, x, d, tour, w, l, niveaux, mur_, tuile, volet, baies, k=1., etage=.74, toit='long', rng=hasard, fin=True, z=None, commerce=None):
    """A Provençal house: plastered walls, shutters, a double génoise and a low roof of canal tiles."""
    z = min(z_en(x+a*k*w/2*cos(tour),d+a*k*w/2*sin(tour)) for a in (-1,0,1)) if z is None else z
    q = Repere(p,x,d,z,tour,k)
    h = niveaux*etage+.12
    q.block(0.,0.,h/2-.5,w,l,h+1.,mur_)
    if fin:
        q.block(0.,0.,.03,w+.05,l+.05,.2,'Calcaire')
        genoise(q,w,l,h)
    if toit == 'croupe':
        quatre_pans(q,w,l,h,.23*min(w,l),tuile)
    elif toit == 'pignon':
        deux_pans(Repere(q,0.,0.,0.,pi/2),l,w,h,.2*w,tuile,mur_)
    else:
        deux_pans(q,w,l,h,.21*l,tuile,mur_)
    for face,(large,v,n) in enumerate(((w,-l/2,baies),(l,-w/2,max(1,round(baies*l/w))),(l,-w/2,max(1,round(baies*l/w))))):
        f = q if face == 0 else Repere(q,0.,0.,0.,pi/2 if face == 1 else -pi/2)
        pas = large/(n+.25)
        for e in range(niveaux):
            for b in range(n):
                u = (b-(n-1)/2)*pas
                if e == 0 and face == 0 and commerce and b != n//2:
                    f.block(u,v-.02,.34*etage,.72*pas,.05,.62*etage,'Pierre moulurée')
                    vitre(f,u-.31*pas,u+.31*pas,.08*etage,.6*etage,v-.05,'Fenêtre')
                    continue
                if e == 0 and face == 0 and b == n//2:
                    porte(f,u,.3,.6*etage+.05,v,volet,True)
                    continue
                if face and rng.random() < .25:
                    continue
                fenetre(f,u,(e+.3)*etage,min(.27,.36*pas),(.44 if e < niveaux-1 or niveaux < 3 else .34)*etage,v,volet if pas > .55 or fin else None,rng.random() < .36,fin)
        if face == 0 and commerce:
            f.add([(-.46*w,v-.03,.78*etage),(.46*w,v-.03,.78*etage),(.46*w,v-.42,.6*etage),(-.46*w,v-.42,.6*etage)],[(3,2,1,0)],commerce)
            f.add([(-.46*w,v-.42,.6*etage),(.46*w,v-.42,.6*etage),(.46*w,v-.42,.52*etage),(-.46*w,v-.42,.52*etage)],[(3,2,1,0)],'Toile blanche')
    for _ in range(1+(rng.random() < .5)):
        u = rng.uniform(-.35,.35)*w
        q.block(u,.1*l,h+.24*min(w,l),.17,.2,.42,mur_)
        q.block(u,.1*l,h+.24*min(w,l)+.23,.23,.26,.04,'Terre cuite')
    return q


def mas(p, x, d, tour, k, rng):
    """A farmhouse with a lower barn on its side and a wall round the yard."""
    e = taille(d)*k
    ton, tuile = rng.choice(ENDUITS[:5]), rng.choice(TUILES)
    q = maison(p,x,d,tour,2.9,1.7,2,ton,tuile,rng.choice(VOLETS),4,e,.72,rng=rng,fin=d < 26.)
    g = Repere(q,2.2,.12)
    g.block(0.,0.,.1,1.6,1.4,1.4,rng.choice(ENDUITS[:4]))
    deux_pans(g,1.6,1.4,.8,.3,tuile,ton)
    g.block(-.1,-.71,.25,.5,.03,.55,'Porte')
    g = Repere(q,-1.95,.2)
    g.block(0.,0.,0.,1.05,1.2,1.,ton)
    deux_pans(g,1.05,1.2,.5,.2,tuile,ton)
    c, s_ = cos(tour)*e, sin(tour)*e
    for u,v,h in ((-2.9,-.5,3.),(-2.5,-.75,2.4),(3.4,-.3,2.8)):
        CYPRES.append((x+c*u-s_*v,d+s_*u+c*v,h*e))
    PLACES.append((x,d,3.6*e))
    if d < 34.:
        lamp('Mas • lanterne',xyz(*q.point(0.,-1.5,1.)),12.*e,.2,'ffc27c')
    for u,v in ((-1.3,-2.1),(1.8,-2.3),(3.3,1.2),(-3.4,1.2)):
        PINS.append((x+c*u-s_*v,d+s_*u+c*v,1.9*e*rng.uniform(.8,1.15)))


PLACES = [(-7.8,42.,4.6), (9.,41.,2.9)]                    # no trees here: the village, the quarry


def fermes():
    rng = Random(1839)
    for i,(x,d,t,k) in enumerate(MAS):
        p = city_parts()
        mas(p,x,d,t,k,rng)
        a = max(0.,.26*((d-14.)/78.)**.75) if d > 14. else 0.
        ob = bd.veil(p,a,0.,.05).draw(('Valley • ' if d > PEINT else '')+'Mas %d'%i,0,0,0)
        if d > PEINT:
            ob.visible_shadow = False


def balles():
    """Round bales on the stubble."""
    p, rng = city_parts(), Random(1876)
    for x,d,e in BALLES:
        if ROUTE.loin(x,d) > 1.3*e and not any(hypot(x-u,d-v) < w for u,v,w in PLACES):
            a, k, z = rng.uniform(-.5,.5), .27*e, z_en(x,d)+.3*e
            p.tube((x-k*cos(a),d-k*sin(a),z),(x+k*cos(a),d+k*sin(a),z),.33*e,'Paille',n=11)
    bd.veil(p,.07,0.,.05).draw('Balles de paille',0,0,0)


def clocher(p, x, d, z, e, tour=.15):
    """The village tower: a square shaft of stone, a cornice and the open iron cage with its bell."""
    q = Repere(p,x,d,z,tour,e)
    q.block(0.,0.,2.1,1.5,1.5,6.2,'Calcaire')
    for h,w in ((2.7,1.62),(4.25,1.62),(5.2,1.86)):
        q.block(0.,0.,h,w,w,.13,'Pierre moulurée')
    for r in range(4):
        f = Repere(q,0.,0.,0.,r*pi/2)
        f.block(0.,-.755,3.6,.5,.02,.95,'Creux')
        f.block(0.,-.76,3.6,.7,.02,.07,'Pierre moulurée')
    q.block(0.,0.,2.15,.62,1.56,.62,'Blanc')
    w = .56
    for a in range(8):
        u, v = w*cos(pi*a/4+pi/8), w*sin(pi*a/4+pi/8)
        q.tube((u,v,5.25),(u,v,6.35),.045,'Vieux fer',n=4)
        q.tube((u,v,6.35),(.55*u,.55*v,6.95),.04,'Vieux fer',n=4)
        q.tube((.55*u,.55*v,6.95),(0.,0.,7.3),.035,'Vieux fer',n=4)
        b = pi*(a+1)/4+pi/8
        for h in (5.75,6.35):
            q.tube((u,v,h),(w*cos(b),w*sin(b),h),.035,'Vieux fer',n=4)
    lathe(q,0.,0.,[(5.6,.3),(5.72,.27),(6.05,.17),(6.2,.05)],'Bronze',8)
    q.tube((0.,0.,7.2),(0.,0.,8.),.03,'Vieux fer',n=4)
    q.block(.16,0.,7.78,.34,.02,.12,'Vieux fer')


def village():
    """Houses packed round the church on their own knoll."""
    rng, p = Random(1702), city_parts()
    x0, d0 = -7.8,41.6
    e = taille(d0)*1.12
    z = z_en(x0+.4,d0+.3)
    clocher(p,x0+.9,d0+.4,z-.15,e*.62)
    q = Repere(p,x0-.35,d0+.75,z-.2,.15,e)
    q.block(0.,0.,1.1,3.1,1.7,3.2,'Calcaire')
    deux_pans(q,3.1,1.7,2.7,.5,TUILES[0],'Calcaire')
    for u in (-1.,0.,1.):
        q.block(u,-.86,1.8,.3,.03,.8,'Creux')
    poses = [(x0+.9,d0+.4,.75),(x0-.35,d0+.75,1.25)]
    for _ in range(900):
        a, r = rng.uniform(0.,tau), 3.5*sqrt(rng.random())
        x, d = x0+1.25*r*cos(a), d0+.82*r*sin(a)
        if any(hypot(x-u,1.25*(d-v)) < w+.42 for u,v,w in poses) or ROUTE.loin(x,d) < .7:
            continue
        poses.append((x,d,.36))
        maison(p,x,d,rng.uniform(-.35,.35)+(pi/2 if rng.random() < .3 else 0.),rng.uniform(1.6,2.5),rng.uniform(1.5,1.9),rng.choice((2,2,3)),rng.choice(ENDUITS),rng.choice(TUILES),rng.choice(VOLETS),rng.choice((2,3)),e*.62,.72,rng.choice(('long','long','pignon')),rng,False)
        if len(poses) > 40:
            break
    bd.veil(p,.11,.22,.05).draw('Village',0,0,0)
    for u,v in ((-2.4,-2.7),(.2,-3.1),(2.5,-2.4)):
        lamp('Village • lanterne',xyz(x0+u,d0+v,z_en(x0+u,d0+v)+.7),15.,.3,'ffbd76')
    for x,d,h in ((x0-3.9,d0-1.,1.2),(x0-4.5,d0-.4,1.),(x0+3.7,d0-1.4,1.15),(x0+4.3,d0-.7,.95),(x0+2.4,d0-2.6,.9)):
        CYPRES.append((x,d,h))


def bibemus():
    """The old quarry on its wooded plateau: sawn faces and steps of ochre sandstone between the pines."""
    rng, p = Random(1895), city_parts()
    x0, d0 = 9., 40.6
    for i in range(30):
        u, v = rng.uniform(-1.9,2.1), rng.random()
        x, d = x0+u, d0-1.3+2.6*v+.16*u*u
        z = z_en(x,d)
        w, l = rng.uniform(.6,1.35), rng.uniform(.6,1.1)
        h = (.22+1.08*v**1.2)*(1-.16*abs(u))*rng.uniform(.8,1.15)
        q = Repere(p,x,d,z,rng.uniform(-.22,.22))
        m = rng.choice(('Grès ocre','Grès orange','Grès jaune','Grès jaune','Grès ocre'))
        a, b = w/2, l/2
        r = lambda k,t: [(-a*k,-b*k,t),(a*k,-b*k,t),(a*k,b,t),(-a*k,b,t)]
        rings(q,[r(1.12,-.4),r(1.03,.55*h),r(.97,h-.05),r(.86,h)],m)
        if rng.random() < .4:
            q.block(rng.uniform(-.15,.15)*w,.05*l,h+.05,.5*w,.5*l,.2,rng.choice(('Grès ocre','Grès jaune')))
    bd.veil(p,.12,0.,.05).draw('Carrières de Bibémus',0,0,0)
    for _ in range(34):
        x, d = x0+rng.uniform(-3.6,4.2),d0+rng.uniform(1.,4.)
        PINS.append((x,d,rng.uniform(1.25,1.8)))
    for u,v in ((-2.5,-1.5),(-3.1,-.4),(2.6,-1.6),(3.2,-.5),(-1.1,-2.),(.9,-2.1),(-.3,.3),(1.2,.6),(-1.4,.5)):
        PINS.append((x0+u,d0+v,rng.uniform(.95,1.4)))


group('12  •  Villages et mas')
_champ, PINS[:] = list(PINS), []
bibemus()
village()
fermes()
balles()
PIN_LIBRE = len(PINS)
PINS.extend(_champ)


# --- Leaves -----------------------------------------------------------------------------------------------------------

class Feuillage:
    """Leaves from a few grown crowns, set down turned and stretched. Tones run from the shaded inside to the lit top."""
    def __init__(self, tons, air=None):
        self.m = [foliage('Feuille %s %d'%(h,bool(air)),h) for h in tons]
        if air:
            for m in self.m:
                bd._fade(m,air,.05)
        self.vide()

    def vide(self):
        self.v, self.i, self.n, self.crown_faces = [], [], 0, []

    def pose(self, modele, tons, x, d, z, k=1., tour=None, haut=1., clair=0.):
        q, light = modele
        a = hasard.uniform(0.,tau) if tour is None else tour
        c, s = cos(a)*k, sin(a)*k
        self.v.append(np.stack((x+c*q[...,0]-s*q[...,1],d+s*q[...,0]+c*q[...,1],z+haut*k*q[...,2]),-1))
        t = np.clip(((light+clair)*len(tons)).astype(int),0,len(tons)-1)
        self.i.append(np.asarray(tons)[t])
        self.crown_faces.append((self.n,self.n+len(q),xyz(x,d,z)))
        self.n += len(q)

    def plante(self, nom, vent=.32):
        if self.n:
            V = np.concatenate(self.v).reshape(-1,3)
            ob = maille(nom,V,np.arange(len(V)).reshape(-1,4),self.m,np.concatenate(self.i),False)
            TreeSpan.save(ob,self.crown_faces)
            ob['breeze'] = vent
        self.vide()


def lames(rng, centres, r, n, large=.2, monte=.25, court=.5, plat=1., fines=0.):
    """Blades round the ends of branches: their corners, and how much light each one gets."""
    centres = np.asarray(centres,float)
    c = np.repeat(centres,n,0)
    r = np.repeat(np.broadcast_to(r,len(centres)),n)
    v = rng.normal(size=c.shape)
    v /= np.linalg.norm(v,axis=1)[:,None]
    v[:,2] = v[:,2]*(1-fines)+monte
    v /= np.linalg.norm(v,axis=1)[:,None]
    l = r*rng.uniform(court,1.,len(c))
    f = np.array((1.,1.,plat))
    a, b = c+v*(l*.1)[:,None]*f, c+v*l[:,None]*f
    side = np.cross(v,rng.normal(size=c.shape))
    side *= (l*large/np.maximum(1e-6,np.linalg.norm(side,axis=1)))[:,None]
    m = a+(b-a)*.52
    m[:,2] += .05*l
    z = (b[:,2]-b[:,2].min())/max(1e-6,np.ptp(b[:,2]))
    return np.stack((a,m-side,b,m+side),1), np.clip(.12+.42*z+.26*v[:,2]+rng.normal(0,.11,len(c)),0,.999)


def modeles(n, f, graine):
    return [f(np.random.default_rng(graine+k)) for k in range(n)]


def m_pin(rng, amas=9, n=9):
    """An Aleppo pine at some distance: loose, rounded clouds of needles. Height 1."""
    t = np.linspace(.3,.9,amas)
    a = 2.4*np.arange(amas)+rng.uniform(-.4,.4,amas)
    w = .23*np.sin(pi*np.clip(1.12-t*.98,0,1))**.7*rng.uniform(.6,1.2,amas)
    return lames(rng,np.stack((w*np.cos(a),w*np.sin(a),t),1),.2,n,.3,.32,.6,.8)


def m_olivier(rng, amas=9, n=6, r=.23):
    a, t = 2.4*np.arange(amas), rng.uniform(.42,.82,amas)
    w = .27*rng.uniform(.5,1.15,amas)
    return lames(rng,np.stack((w*np.cos(a),w*np.sin(a),t),1),r,n,.26,.2,.6,.9)


def m_cypres(rng, n=44, r=.075):
    """A flame of upright sprays. Height 1."""
    t = (np.arange(n)+.5)/n
    a = 2.4*np.arange(n)
    w = r*np.minimum(1.,3.6*t+.25)*(1.06-t)**.62
    base_ = np.stack((w*np.cos(a),w*np.sin(a),.03+.86*t),1)
    l = rng.uniform(.1,.16,n)*(1.2-.5*t)*(44/n)**.35
    out = np.stack((np.cos(a)*.22,np.sin(a)*.22,np.ones(n)),1)
    tip = base_+out*l[:,None]
    side = np.stack((-np.sin(a),np.cos(a),np.zeros(n)),1)*(l*.3)[:,None]
    m = base_+(tip-base_)*.45+np.stack((np.cos(a),np.sin(a),np.zeros(n)),1)*(l*.12)[:,None]
    return np.stack((base_,m-side,tip,m+side),1), np.clip(.2+.45*t+rng.normal(0,.16,n),0,.999)


def m_buisson(rng, amas=5, n=9):
    a = 2.4*np.arange(amas)
    w = .3*rng.uniform(.3,1.2,amas)
    return lames(rng,np.stack((w*np.cos(a),w*np.sin(a),rng.uniform(.3,.6,amas)),1),.42,n,.3,.3,.6,.9)


group('11  •  Arbres de la plaine')
VERTS = ('3b5a3c','4f7446','6a8d4e','88a858','a9bf6b', '6d8066','869a7b','a3b392','c0cbac', '30503a','416645','557c50', '7b8c48','9fab58','c0c068')
PIN, OLIVE, CYP, HAIE = (0,1,2,3), (5,6,7,8), (9,10,11,2), (1,2,3,12,13)
loin_ = Feuillage(VERTS,AIR)
_pins, _oliviers, _cypres, _buissons = modeles(6,lambda r: m_pin(r,9,8),11), modeles(5,m_olivier,31), modeles(4,lambda r: m_cypres(r,36),51), modeles(4,lambda r: m_buisson(r,4,6),71)
_pins_loin, _oliviers_loin, _cypres_loin = modeles(6,lambda r: m_pin(r,6,5),21), modeles(4,lambda r: m_olivier(r,5,4),41), modeles(3,lambda r: m_cypres(r,16),61)
_oliviers_devant, _pins_fond = modeles(4,lambda r: m_olivier(r,20,8,.15),33), modeles(5,lambda r: m_pin(r,3,4),24)
_pins_peints, _oliviers_peints, _cypres_peints, _buissons_peints = modeles(6,lambda r: m_pin(r,4,4),22), modeles(4,lambda r: m_olivier(r,4,4),42), modeles(3,lambda r: m_cypres(r,9),62), modeles(4,lambda r: m_buisson(r,3,4),72)


def plantations():
    """Everything that grows on the plain. Beyond PEINT it belongs to the painting."""
    troncs = city_parts()
    peint = Feuillage(VERTS,AIR)
    def libre(x, d, r):
        return ROUTE.loin(x,d) > .75*taille(d)+.3*r and not any(hypot(x-a,d-b) < w for a,b,w in PLACES)
    for i,(x,d,h) in enumerate(PINS):
        if i >= PIN_LIBRE and not libre(x,d,h) or d > 78. and hasard.random() < .35:
            continue
        z, f = z_en(x,d)-.04, peint if d > PEINT else loin_
        f.pose(hasard.choice(_pins if d < 30. else _pins_loin if d < PEINT else _pins_peints if d < 68. else _pins_fond),PIN,x,d,z,h,None,1.,hasard.uniform(-.1,.16))
        if d < 30.:
            troncs.tube((x,d,z-.05),(x,d,z+.5*h),.022*h,'Écorce de pin',.014*h,4)
    for x,d,h,genre in OLIVIERS:
        if libre(x,d,h):
            z, f = z_en(x,d)-.03, peint if d > PEINT else loin_
            f.pose(hasard.choice(_oliviers_devant if d < 22. else _oliviers if d < 32. else _oliviers_loin if d < PEINT else _oliviers_peints),OLIVE if genre == 'oliviers' else HAIE,x,d,z,h,None,1.,hasard.uniform(-.1,.1))
            if d < 28.:
                troncs.tube((x,d,z-.05),(x,d,z+.45*h),.03*h,'Écorce',.02*h,4)
    for x,d,h in CYPRES:
        if ROUTE.loin(x,d) > .7*taille(d) and (d < 78. or hasard.random() < .6):
            f = peint if d > PEINT else loin_
            f.pose(hasard.choice(_cypres if d < 30. else _cypres_loin if d < PEINT else _cypres_peints),CYP,x,d,z_en(x,d)-.03,h)
    for x,d,h in BUISSONS:
        if libre(x,d,h) and (d < 72. or hasard.random() < .5):
            f = peint if d > PEINT else loin_
            f.pose(hasard.choice(_buissons if d < PEINT else _buissons_peints),HAIE,x,d,z_en(x,d)-.05,h,None,1.,hasard.uniform(-.15,.1))
    loin_.plante('Crown clusters • campagne')
    peint.plante('Valley • pinèdes')
    troncs.draw('Bark • campagne',0,0,0)


plantations()


# --- The country house, the avenue and the square -----------------------------------------------------------------------
group('13  •  Bastide')
SOL_P = PLAINE+.04
THETA = .46                                                 # the front of the house looks to the right, towards the evening sun
_platanes, _coupole = [], None


def m_platane(rng, amas=36, n=13):
    a, t = 2.4*np.arange(amas), (np.arange(amas)+.5)/amas
    w = .29*np.sin(pi*(.2+.68*t))**.8*rng.uniform(.75,1.15,amas)
    return lames(rng,np.stack((w*np.cos(a),w*np.sin(a),.44+.46*t),1),.135,n,.33,.25,.55,.9)


def m_rond(rng, amas=14, n=9):
    """A clipped ball of box."""
    v = rng.normal(size=(amas,3))
    v /= np.linalg.norm(v,axis=1)[:,None]
    return lames(rng,v*.36+(0.,0.,.42),.24,n,.42,.2,.5,.9)


_platanes, _ronds, _cypres_fins = modeles(5,m_platane,91), modeles(3,m_rond,101), modeles(3,lambda r: m_cypres(r,190,.08),57)
PLATANE, BUIS = (1,2,3,4), (0,1,2,2)


def platane(p, x, d, h, z=None):
    z = z_en(x,d) if z is None else z
    a = hasard.uniform(0.,tau)
    p.tube((x,d,z-.05),(x+.02*h*cos(a),d+.02*h*sin(a),z+.46*h),.034*h,'Écorce de platane',.022*h,7)
    for k in range(4):
        b = a+k*tau/4
        p.tube((x+.02*h*cos(a),d+.02*h*sin(a),z+.42*h),(x+.17*h*cos(b),d+.17*h*sin(b),z+.68*h),.016*h,'Écorce de platane',.007*h,5)
    proche.pose(hasard.choice(_platanes),PLATANE,x,d,z,h,None,1.,hasard.uniform(-.08,.1))


def bastide():
    """The country house: three storeys of ochre plaster, blue-grey shutters, a hipped roof, its farm wing, the long basin and the parterre."""
    rng, p = Random(1748), city_parts()
    x, d = -6.7,9.6
    q = maison(p,x,d,THETA,5.6,3.1,3,'Enduit ocre','Tuiles roses','Volet bleu',5,1.,.8,'croupe',rng,z=PLAINE)
    for u in (-2.83,2.83):                                  # quoins
        for k in range(8):
            q.block(u*.985,-1.545,.16+.31*k,.26-.07*(k%2),.05,.2,'Pierre moulurée')
    for h in (.86,1.66):
        q.block(0.,-1.56,h,5.62,.05,.05,'Pierre moulurée')
    for k in range(3):                                      # steps and the vine over the door
        q.block(0.,-1.75-.16*(2-k),.045+.06*k-.1,1.3+.3*(2-k),.2,.2,'Pierre claire')
    for u in (-.75,.75):
        q.vertical(u,-2.25,0.,1.02,.025,'Vieux fer',n=5)
        q.tube((u,-2.25,1.),(u,-1.55,1.12),.018,'Vieux fer',n=4)
    q.tube((-.85,-2.25,1.),(.85,-2.25,1.),.02,'Vieux fer',n=4)
    g = Repere(q,-3.75,.5)                                  # the farm wing
    g.block(0.,0.,.2,2.,2.2,2.1,'Enduit crème')
    deux_pans(Repere(g,0.,0.,0.,pi/2),2.2,2.,1.25,.42,'Tuiles paille','Enduit crème')
    porte(g,-.35,.62,.8,-1.1,'Volet bleu',True)
    fenetre(g,.55,.35,.3,.4,-1.1,'Volet bleu',True)
    # The basin with its stone rim, two lions and a jet.
    b = Repere(q,1.35,-4.9)
    for u,v,w,l in ((0.,-1.12,6.,.24),(0.,1.12,6.,.24),(-2.88,0.,.24,2.),(2.88,0.,.24,2.)):
        b.block(u,v,.07,w,l,.34,'Pierre claire')
    b.face([(-2.78,-1.02,.13),(2.78,-1.02,.13),(2.78,1.02,.13),(-2.78,1.02,.13)],'Eau du bassin')
    for t in (-1,1):
        l = Repere(b,2.88*t,0.,.24,0. if t < 0 else pi,1.)
        l.block(0.,0.,.07,.5,.3,.14,'Pierre moulurée')
        l.tube((-.14,0.,.24),(.16,0.,.3),.09,'Pierre moulurée',.1,7)
        l.vertical(.2,0.,.24,.5,.1,'Pierre moulurée',.075,7)
        l.tube((.15,.05,.12),(.24,.06,.3),.035,'Pierre moulurée',n=5)
    p.draw('Bastide',0,0,0)
    # Gravel round the house, a lawn with box along the basin.
    def dedans(u, v):
        return q.point(u,v)[:2]
    cour = [dedans(*uv) for uv in ((-4.9,-7.2),(5.9,-7.2),(5.9,2.6),(-5.2,2.6))]
    maille('Gravel',[(a,b,SOL_P) for a,b in cour],[(0,1,2,3)],'Gravier',None,False)
    for u0,u1,v0,v1 in ((-4.6,-2.2,-6.9,-2.6),(4.95,5.7,-6.9,1.6)):
        maille('Field',[(*dedans(u,v),SOL_P+.03) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],[(0,1,2,3)],'Prairie',None,False)
    for u,v,h in [(-4.45+.62*k,-2.5,.42) for k in range(4)]+[(-2.05,-3.1-.72*k,.42) for k in range(6)]+[(4.8,-6.6+.8*k,.46) for k in range(9)]+[(-1.3,-1.95,.5),(1.3,-1.95,.5)]:
        a, c = dedans(u,v)
        proche.pose(rng.choice(_ronds),BUIS,a,c,SOL_P-.03,h)
    c_ = city_parts()                                       # a low wall round the court, with a gate towards the road
    b = Repere(c_,x,d,PLAINE,THETA)
    for u,v,w,l in ((-1.05,-7.2,7.7,.16),(5.3,-7.2,1.2,.16),(-4.9,-4.9,.16,4.44),(5.9,-2.8,.16,8.64)):
        b.block(u,v,.16,w,l,.5,'Calcaire')
        b.block(u,v,.435,w+.06,l+.06,.05,'Pierre claire')
    for u in (2.9,4.6):
        b.block(u,-7.2,.3,.24,.24,.78,'Pierre claire')
        b.block(u,-7.2,.71,.31,.31,.05,'Pierre moulurée')
        b.vertical(u,-7.2,.73,.92,.1,'Terre cuite',.05,8)
    for u in (-.55,.55):                                    # lanterns beside the door
        b.block(u,-1.62,.98,.09,.09,.16,'Lampe')
        b.block(u,-1.62,1.085,.13,.13,.04,'Fer')
    for u,v,w in ((0.,-2.5,11.),(3.6,-3.4,8.),(-1.6,-3.6,8.)):
        lamp('Bastide • lanterne',xyz(*b.point(u,v,.95)),w,.2,'ffc27c')
    c_.draw('Bastide • enclos',0,0,0)
    t = city_parts()
    for u,v,h in ((-4.75,-1.4,4.2),(-5.25,-.7,3.6),(3.5,-.4,4.4),(4.05,.3,3.7)):
        a, c = dedans(u,v)
        proche.pose(rng.choice(_cypres_fins),CYP,a,c,PLAINE,h)
    for u,v,h in ((-3.4,-4.6,2.7),(-3.6,-6.4,2.5),(5.3,-3.2,2.9),(5.35,-.6,2.8)):
        a, c = dedans(u,v)
        platane(t,a,c,h,PLAINE)
    t.draw('Bark • bastide',0,0,0)
    return q


def avenue():
    """Plane trees along the road that runs straight towards the mountain."""
    t, s0 = city_parts(), 10.4
    while True:
        x, d, _ = ROUTE.en(s0)
        if d > 27.:
            break
        e = taille(d)
        for o in (-1,1):
            a, b, _ = ROUTE.en(s0,o*1.32*e)
            platane(t,a,b,2.45*e*hasard.uniform(.94,1.08))
        s0 += 2.15*e
    t.draw('Bark • avenue',0,0,0)
    p, rng = city_parts(), Random(1650)
    for k,s in enumerate((11.5,15.8,20.1,24.3,28.5)):
        for o in (-1,1):
            x, d, _ = ROUTE.en(s,o*.98*taille(ROUTE.en(s)[1]))
            reverbere(p,x,d,z_en(x,d),1.1*taille(d),(7.,0.)[(k+(o > 0))%2])
    for s,o,t_ in ((12.3,-.3,0.),(12.5,.05,.1),(13.6,.4,pi),(15.,-.28,0.),(16.6,.3,pi),(16.8,.02,pi),(19.4,-.2,0.),(22.4,.2,pi)):
        x, d, _ = ROUTE.en(s,o)
        personne(p,x,d,z_en(x,d)+.03,t_+rng.uniform(-.2,.2),.5*taille(d),None,.1,rng.choice((None,'Paille')),rng.random() < .4,rng.random() < .3)
    p.draw('Avenue • passants',0,0,0)


def personne(p, x, d, z, tour, h=.5, habit=None, pas=.08, chapeau=None, jupe=False, panier=False):
    """Someone on foot who looks along +v of their own axes."""
    q, habit = Repere(p,x,d,z,tour,h), habit or hasard.choice(HABITS)
    bas = hasard.choice(('46505c','6b5b48','55636a','7a6a50','39465a'))
    if jupe:
        q.vertical(0.,0.,.1,.6,.17,habit,.09,8)
    for t in (-1,1):
        q.tube((t*.055,t*pas,.03),(t*.045,0.,.48),.042,'Peau' if jupe else bas,.055,5)
        q.tube((t*.12,0.,.79),(t*.17,-t*pas+.05,.47),.032,habit,.022,4)
    q.vertical(0.,0.,.44,.83,.1,habit,.13,8)
    q.vertical(0.,.01,.82,.98,.045,'Peau',.065,7)
    if chapeau:
        q.vertical(0.,0.,.95,.965,.15,chapeau,.145,10)
        q.vertical(0.,0.,.965,1.05,.08,chapeau,.065,8)
    else:
        q.vertical(0.,-.012,.9,1.02,.076,hasard.choice(('5a4336','3a2c26','c9a279','8d8378')),.05,7)
    if panier:
        q.block(.2,-pas+.05,.38,.14,.2,.11,'Osier')


HABITS = ('d9705a','f3ead6','5f86a8','e8b95a','6f957b','a383a6','e0a084','f2efe4','4f6c86','c8564a')


def etal(p, u, v, tour, tons, rng, w=1.35, l=.95):
    """A market stall: a striped awning on four poles, crates of fruit, vegetables and flowers."""
    q = Repere(p,u,v,0.,tour)
    for a in (-1,1):
        q.vertical(a*w*.47,-l*.46,0.,.74,.018,'Blanc',n=4)
        q.vertical(a*w*.47,l*.46,0.,.92,.018,'Blanc',n=4)
    n = 9
    for k in range(n):
        a, b = w*(k/n-.5)*1.08, w*((k+1)/n-.5)*1.08
        m = tons[k%2]
        q.face([(a,-.62*l,.7),(b,-.62*l,.7),(b,.56*l,.98),(a,.56*l,.98)],m)
        q.face([(a,-.625*l,.59+.02*(k%2)),(b,-.625*l,.59+.02*(k%2)),(b,-.625*l,.7),(a,-.625*l,.7)],m)
    q.block(0.,-.06*l,.17,w*.94,.6*l,.34,rng.choice(('Toile blanche','Toile verte','Osier')))
    for k in range(5):
        a = w*(.94*(k+.5)/5-.47)
        for b,z in ((-.24*l,.35),(.08*l,.4)):
            t = rng.choice(FRUITS)
            q.block(a,b,z,.155*w,.225*l,.07,'Osier')
            for _ in range(5):
                q.vertical(a+rng.uniform(-.05,.05)*w,b+rng.uniform(-.07,.07)*l,z+.02,z+.075,.036,t,.012,5)


FRUITS = ('d9483a','ef9a37','f2cf4e','7fae4a','b13a4d','8a62a8','e8735a','4f8d4a','f4e6d0','d86aa0')


def parasol(p, u, v, m, h=.85, r=.62):
    p.vertical(u,v,0.,h,.016,'Bois',n=5)
    for k in range(8):
        a, b = tau*k/8, tau*(k+1)/8
        p.face([(u+r*cos(a),v+r*sin(a),h-.13),(u+r*cos(b),v+r*sin(b),h-.13),(u,v,h+.08)],m if k%2 else 'Toile blanche')
    lathe(p,u,v,[(.27,.2),(.3,.2)],'Blanc',10)
    p.vertical(u,v,0.,.28,.02,'Vieux fer',n=5)
    for k in range(3):
        a = tau*k/3+.4
        p.block(u+.36*cos(a),v+.36*sin(a),.12,.15,.15,.24,'Osier')


def fontaine(p, u, v):
    """The mossy fountain: a round basin and a lump of tuff all grown over, with four spouts."""
    q = Repere(p,u,v)
    lathe(q,0.,0.,[(-.05,1.5),(.07,1.5),(.075,1.32)],'Pierre claire',28)
    lathe(q,0.,0.,[(.0,1.16),(.33,1.2),(.36,1.24),(.4,1.24),(.402,1.08),(.2,1.06)],'Pierre moulurée',28,caps=False)
    q.face([(1.07*cos(tau*k/28),1.07*sin(tau*k/28),.33) for k in range(28)],'Eau du bassin')
    rng = Random(1734)
    rangs = [(.2,.34),(.45,.42),(.66,.62),(.88,.7),(1.1,.58),(1.26,.34),(1.33,.06)]
    rings(q,[[(r*rng.uniform(.88,1.12)*cos(tau*k/14),r*rng.uniform(.88,1.12)*sin(tau*k/14),z+rng.uniform(-.03,.03)) for k in range(14)] for z,r in rangs],'Mousse')
    for k in range(4):
        a = pi/4+k*pi/2
        c, s_ = cos(a), sin(a)
        pts = [(c*(.6+.36*t),s_*(.6+.36*t),.72+.1*t-.5*t*t) for t in (0.,.33,.66,1.)]
        for f,g in zip(pts,pts[1:]):
            q.tube(f,g,.022,'Eau vive',.02,4)


def place_du_marche():
    """The square: fountain, market, café, a row of houses at the back and one on the right."""
    rng, p, t = Random(1651), city_parts(), city_parts()
    tour = .09
    q = Repere(p,6.9,4.7,SOL_P+.004,tour)
    coins = [q.point(u,v) for u,v in ((-4.2,-5.6),(5.6,-5.6),(5.6,4.6),(-4.2,4.6))]
    maille('Open forum',coins,[(0,1,2,3)],'Dalles de la place',None,False)
    fontaine(q,-2.3,-.1)
    toiles = (('Toile rouge','Toile blanche'),('Toile jaune','Toile blanche'),('Toile verte','Toile blanche'),('Toile bleue','Toile blanche'),('Toile rouge','Toile jaune'))
    k = 0
    for v,us in ((-3.3,(-2.6,-1.,.6,2.2,3.8)),(-1.05,(.3,1.9,3.5)),(1.15,(-.2,1.4,3.))):
        for u in us:
            etal(q,u+rng.uniform(-.08,.08),v+rng.uniform(-.08,.08),rng.uniform(-.07,.07),toiles[k%5],rng)
            k += 1
    for u,v,m in ((-3.2,2.7,'Toile rouge'),(-1.7,3.1,'Toile jaune'),(-.2,2.75,'Toile verte')):
        parasol(q,u,v,m)
    for _ in range(34):
        u, v = rng.uniform(-3.9,5.),rng.choice((rng.uniform(-2.55,-1.75),rng.uniform(-.4,.45),rng.uniform(1.85,2.3),rng.uniform(-4.6,-4.1)))
        if hypot(u+2.3,v+.1) < 1.6:
            continue
        personne(q,u,v,.005,rng.uniform(0.,tau),rng.uniform(.46,.54),None,.08,rng.choice((None,None,'Paille')),rng.random() < .4,rng.random() < .35)
    for k,(u,v) in enumerate(((-3.95,-5.15),(.9,-5.2),(5.25,-5.1),(-3.95,3.4),(5.2,.4))):
        reverbere(q,u,v,.005,1.35,(15.,0.,15.,15.,0.)[k])
    for (u,v),(a,b) in (((-1.9,4.5),(-.4,-2.2)),((1.3,4.5),(1.2,-2.2)),((4.4,4.5),(2.8,-2.2))):
        q.vertical(a,b,0.,1.62,.02,'Fer',.014,5)
        guirlande(q,(u,v,1.95),(a,b,1.6),.34,14)
        guirlande(q,(a,b,1.6),(a+.5*(a-1.2),-5.3,1.5),.2,7)
        lamp('Marché • guirlande',xyz(*q.point(.5*(u+a),.5*(v+b)-.8,1.3)),24.,.4,'ffc986')
    # Houses of the old hamlet.
    rang = ((-1.9,1.85,3,'Enduit rose'),(.1,2.05,3,'Enduit jaune'),(2.15,1.95,2,'Enduit pêche'),(4.2,2.05,3,'Enduit crème'),(6.2,1.9,2,'Enduit ocre'))
    for k,(u,w,n,m) in enumerate(rang):
        x, d, _ = q.point(u,5.7+.06*(k%2))
        maison(p,x,d,tour,w,1.9,n,m,TUILES[k%4],VOLETS[(k*2+1)%5],3,1.,.74+.03*(k%2),'long',rng,True,PLAINE,('Toile rouge','Toile verte',None,'Toile bleue',None)[k])
    for k,(v,w,n,m) in enumerate(((3.1,2.,3,'Enduit brique'),(1.05,1.95,2,'Enduit crème'),(-1.,2.05,3,'Enduit ocre'),(-3.1,2.,2,'Enduit rose'))):
        x, d, _ = q.point(6.75+.06*(k%2),v)
        maison(p,x,d,tour-pi/2,w,2.,n,m,TUILES[(k+2)%4],VOLETS[k],3,1.,.74+.03*(k%2),'long',rng,True,PLAINE,('Toile jaune',None,'Toile verte',None)[k])
    p.draw('Place du marché',0,0,0)
    for u,v,h in ((-3.9,-3.,3.1),(-3.9,1.4,3.),(5.2,-4.4,2.9),(1.2,3.6,2.9),(3.6,3.6,2.8),(5.,2.3,2.7)):
        x, d, _ = q.point(u,v)
        platane(t,x,d,h,PLAINE)
    t.draw('Bark • place',0,0,0)
    return q


proche = Feuillage(VERTS)
bs_ = surface('Eau du bassin','4d7f86',.06,0.,('3a6a72',(1.4,1.4,1.4),.012))
surface('Eau vive','dfeef0',.2)
bastide()
avenue()
group('14  •  Place du marché')
place_du_marche()
proche.plante('Crown clusters • bastide et place')


# --- The garden -------------------------------------------------------------------------------------------------------
group('16  •  Jardin des Peintres')
XS = np.arange(-30.,30.1,.75)


def terrasses():
    """Dry ground between the walls. Each level reaches a little under the next wall."""
    limites = [lambda x: np.full_like(x,-84.),mur(0),mur(1),mur(2),lambda x: bord(x)+.35]
    for k,(a,b) in enumerate(zip(limites,limites[1:])):
        def haut(x, d, k=k):
            m = np.zeros_like(x) if k == 0 else mur(k-1)(x)
            z = .02*(d+62.) if k == 0 else GRADINS[k-1][4]+GRADINS[k-1][5]*(d-m)
            return z+.035*bd._noise(x*.6,d*.6,5)
        dehors = (lambda f: lambda x: f(x)+.02)(a) if k else a
        dedans = (lambda f: lambda x: f(x)+.1)(b) if k < 3 else b
        nappe('Field',XS,entre(dehors,dedans,30 if k == 0 else 11),haut,'Herbe sèche')


terrasses()


def mur_sec(p, ligne, x0, x1, bas, haut, rng, rangs=6, saute=()):
    """A dry-stone wall that faces the viewer: rough courses before a dark core, flat stones on top."""
    pas = .8
    n = max(1,round((x1-x0)/pas))
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        A, B = float(ligne(a))+.1, float(ligne(b))+.1
        p.face([(a,A,float(bas(a))-.1),(b,B,float(bas(b))-.1),(b,B,haut),(a,A,haut)],'Joint')
        if not any(abs((a+b)/2-u) < w for u,w in saute):
            p.face([(a,A,haut),(b,B,haut),(b,B+.34,haut),(a,A+.34,haut)],'Joint')
    for k in range(rangs):
        x = x0-rng.uniform(0.,.3)
        while x < x1:
            l = rng.uniform(.2,.52)
            c = x+l/2
            z0 = float(bas(c))
            h = (haut-z0)/rangs
            y = float(ligne(c))+.075*k/rangs-rng.uniform(0.,.045)
            t = [(u*(l/2-.008)+rng.uniform(-.014,.014),v*(h/2-.006)+rng.uniform(-.012,.012)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            z = z0+(k+.5)*h
            g = [(c+1.02*u,y+.1,z+1.04*v) for u,v in t]
            f = [(c+.9*u,y,z+.86*v) for u,v in t]
            p.add(g+f,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rng.choice(PIERRES))
            x += l
    x = x0
    while x < x1:
        l = rng.uniform(.42,.85)
        c = x+l/2
        x += l
        if any(abs(c-a) < w for a,w in saute):
            continue
        y, a = float(ligne(c)), rng.uniform(-.03,.03)
        q = Repere(p,c,y+.17,haut+.05+rng.uniform(-.008,.012),atan2(float(ligne(c+.3))-float(ligne(c-.3)),.6)+a)
        q.block(0.,0.,0.,l-.02,.46+rng.uniform(-.03,.04),.105+rng.uniform(-.01,.02),rng.choice(PIERRES))


def murs():
    rng, p = Random(1895), city_parts()
    for k in range(3):
        bas = lambda x,k=k: float(jardin(x,float(mur(k)(x))-.02))
        mur_sec(p,mur(k),-24.5,24.5,bas,GRADINS[k][4]+.02,rng,6,[(x,1.25) for x,j in MARCHES if j == k])
    p.draw('Murets',0,0,0)
    p = city_parts()
    mur_sec(p,lambda x: float(bord(x))-.1,-11.5,11.5,lambda x: float(jardin(x,float(bord(x))-.12)),4.2,rng,3)
    p.draw('Parapet',0,0,0)


murs()


def marche(p, x, k):
    """A flight of eight steps between two cheeks, in front of a wall."""
    m = float(mur(k)(x))
    z0, z1 = float(jardin(x,m-2.3)), GRADINS[k][4]+.02
    n, l = 8, 2.15
    for i in range(n):
        d0 = m-l+l*i/n
        z = z0+(z1-z0)*(i+1)/n
        p.block(x,d0+l/n/2+.01,(z0-.3+z)/2,1.9,l/n+.02,z-z0+.3,'Pierre claire')
        if i == n-1:
            p.block(x,m+.235,z-.06,1.9,.42,.12,'Pierre claire')
        p.block(x,d0-.012,z-.03,1.9,.05,.055,'Pierre moulurée')
    for t in (-1,1):
        a, b = x+t*.96, x+t*1.28
        a, b = min(a,b), max(a,b)
        f, g = (m-l-.12,z0+.32), (m+.22,z1+.34)
        vs = [(u,v,w) for u in (a,b) for v,w in ((f[0],z0-.3),(g[0],z0-.3),(g[0],g[1]),(f[0],f[1]))]
        p.add(vs,[(0,3,2,1),(4,5,6,7),(0,4,7,3),(3,7,6,2),(1,2,6,5)],'Calcaire')
        lathe(p,x+t*1.12,m-l+.06,[(z0+.33,.1),(z0+.4,.2),(z0+.62,.27),(z0+.66,.29),(z0+.7,.25)],'Terre cuite',10)
        pres.pose(hasard.choice(_ronds),BUIS,x+t*1.12,m-l+.06,z0+.62,.62)


CHEMINS = []


def allees():
    """The gravel path that climbs through the garden, and the round place on top."""
    g = lambda x,d: jardin(x,d)+.03
    a, b, c = (float(mur(k)(x)) for x,k in MARCHES)
    for pts in ([(6.4,-84.),(5.2,-70.),(3.4,-61.),(3.1,a-2.1)],[(3.1,a+.05),(3.,a+1.6),(-.4,a+3.6),(-2.5,b-3.3),(-2.5,b-2.1)],[(-2.5,b+.05),(-2.4,b+1.4),(-.2,c-4.3),(1.3,c-3.2),(1.3,c-2.1)]):
        CHEMINS.append(Voie(pts,.35))
        ruban('Gravel',CHEMINS[-1],1.75,g,'Gravier')
    n = 44
    V = [(.4,-33.7,float(jardin(.4,-33.7))+.034)]
    for r in (.5,1.):
        for i in range(n):
            t = tau*i/n
            x, d = .4+9.2*r*cos(t), -33.75+r*2.95*sin(t)*(1. if sin(t) < 0 else .98)
            d = max(d,float(mur(2)(x))+.12)
            V.append((x,d,float(jardin(x,d))+.034))
    F = [(0,1+i,1+(i+1)%n) for i in range(n)]
    mesh('Gravel',[xyz(*v) for v in V],F+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],'Gravier')
    # Rough stones along the edges.
    rng, p = Random(1907), city_parts()
    def pierre(x, d, tour, l):
        q = Repere(p,x,d,float(jardin(x,d)),tour+rng.uniform(-.12,.12))
        a, b, h = l/2, rng.uniform(.09,.13), rng.uniform(.09,.14)
        f = lambda k,t: [(-a*k,-b*k,t),(a*k,-b*k,t),(a*k,b*k,t),(-a*k,b*k,t)]
        rings(q,[f(1.,-.08),f(.97,.6*h),f(.8,h)],rng.choice(PIERRES))
    t = 0.
    while t < tau:
        x, d = .4+9.26*cos(t), -33.75+3.*sin(t)
        l = rng.uniform(.3,.5)
        if d > float(mur(2)(x))+.55:
            pierre(x,d,atan2(3.*cos(t),-9.26*sin(t)),l)
        t += (l+.03)/hypot(9.26*sin(t),3.*cos(t))
    for via in CHEMINS:
        for o in (-1,1):
            s = .1
            while s < via.long-.1:
                l = rng.uniform(.26,.46)
                x, d, cap = via.en(s+l/2,o*.93)
                pierre(x,d,cap,l)
                s += l+rng.uniform(.02,.5)
    p.draw('Bordures',0,0,0)


def m_olivier_pres(rng, amas=104, n=18):
    """An old olive: three or four clouds of narrow silver leaves."""
    lobes = np.array(((-.22,.02,.6),(.2,-.08,.63),(.02,.17,.7),(0.,-.15,.52)))+rng.uniform(-.05,.05,(4,3))
    v = rng.normal(size=(amas,3))
    v /= np.linalg.norm(v,axis=1)[:,None]
    c = lobes[np.arange(amas)%4]+v*np.array((.22,.22,.18))*rng.uniform(.55,1.,(amas,1))
    return lames(rng,c,.09,n,.21,.12,.5,.95)


def m_cypres_pres(rng):
    q, l = m_cypres(rng,340,.085)
    return q, l


def m_parasol(rng, amas=190, n=25):
    """The flat dome of an umbrella pine over a dark core. Height 1."""
    a, r = 2.4*np.arange(amas), np.sqrt((np.arange(amas)+.5)/amas)
    c = np.stack((.44*r*np.cos(a),.44*r*np.sin(a),.9-.15*r**2+rng.uniform(-.05,.02,amas)),1)
    feuilles, clair = lames(rng,c,.068,n,.12,.35,.5,.8)
    point = lambda k,z,i: (k*cos(tau*i/12)*(1.+.12*sin(5.*i)),k*sin(tau*i/12)*(1.+.12*sin(5.*i)),z)
    coeur = [[point(*q,i) for q,i in ((p_,i),(p_,i+1),(q_,i+1),(q_,i))] for p_,q_ in (((.12,.7),(.28,.74)),((.28,.74),(.33,.78)),((.33,.78),(.2,.85)),((.2,.85),(.02,.87))) for i in range(12)]
    return np.concatenate((feuilles,np.array(coeur))), np.concatenate((clair,np.full(len(coeur),.02)))


def m_lavande(rng, n=50):
    """A clump of lavender. Radius .38, height .62."""
    a, r = rng.uniform(0,tau,n), np.sqrt(rng.random(n))
    pied = np.stack((.13*r*np.cos(a),.13*r*np.sin(a),0*a),1)
    fleur = np.arange(n) > n*.36
    h = np.where(fleur,rng.uniform(.46,.64,n),rng.uniform(.25,.4,n))
    tete = pied+np.stack((.36*r*np.cos(a),.36*r*np.sin(a),h),1)
    bas = np.where(fleur[:,None],pied+(tete-pied)*.58,pied)
    side = np.stack((-np.sin(a),np.cos(a),0*a),1)*np.where(fleur,.038,.032)[:,None]
    m = bas+(tete-bas)*.55
    return np.stack((bas,m-side,tete,m+side),1), np.where(fleur,.5+.49*rng.random(n),.4*rng.random(n))


def m_genet(rng, n=310):
    """A broom in flower: green rods, yellow at their ends. Height 1."""
    a, r = rng.uniform(0,tau,n), np.sqrt(rng.random(n))
    pied = np.stack((.1*r*np.cos(a),.1*r*np.sin(a),0*a),1)
    tete = pied+np.stack((.46*r*np.cos(a),.46*r*np.sin(a),(1.-.42*r**2)*rng.uniform(.75,1.,n)),1)
    fleur = np.arange(n) > n*.42
    bas = np.where(fleur[:,None],pied+(tete-pied)*rng.uniform(.62,.9,n)[:,None],pied)
    tete = np.where(fleur[:,None],bas+(tete-pied)*.13+rng.normal(0,.02,(n,3)),tete)
    side = np.stack((-np.sin(a),np.cos(a),rng.uniform(-.5,.5,n)),1)*np.where(fleur,.042,.014)[:,None]
    m = bas+(tete-bas)*.5
    return np.stack((bas,m-side,tete,m+side),1), np.where(fleur,.5+.49*rng.random(n),.49*rng.random(n))


def m_touffe(rng, n=16):
    """A tuft of dry grass. Height 1."""
    a, r = rng.uniform(0,tau,n), rng.random(n)
    pied = np.stack((.12*r*np.cos(a),.12*r*np.sin(a),0*a),1)
    tete = pied+np.stack((.4*r*np.cos(a)+.1,.4*r*np.sin(a),rng.uniform(.6,1.,n)),1)
    side = np.stack((-np.sin(a),np.cos(a),0*a),1)*.03
    m = pied+(tete-pied)*.4
    return np.stack((pied,m-side,tete,m+side),1), rng.random(n)


JARDIN = ('46603f','5d7a4b','7c9a5a','9db468', '66785f','80937a','9dae96','bccab0','d6dfc8', '2f4a38','406349','547a50','6c9159', '72855a','8ea06a','9a80b4','b59ccb','cdb7dc', '55753f','7b9a4b','f0c22e','f8d956','fbe88c', 'b9a764','d9c585','a7a864', 'd23a26','e8553a','b92a22', '5a3c22')
OLIVE_P, CYP_P, PIN_P, LAVANDE, GENET, SECHE = (4,5,6,7,8), (9,10,11,12), (0,1,2,2,3), (13,14,15,16,17), (18,19,20,21,22), (23,24,25)
pres = Feuillage(JARDIN)
_op, _cp, _pp = modeles(4,m_olivier_pres,201), modeles(3,m_cypres_pres,211), modeles(2,m_parasol,221)
_la, _ge, _to = modeles(5,m_lavande,231), modeles(4,m_genet,241), modeles(5,m_touffe,251)


def branche(p, pts, r, s_, m, n=7):
    """A limb through points that thins from r to s_."""
    k = len(pts)-1
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        p.tube(a,b,r+(s_-r)*i/k,m,r+(s_-r)*(i+1)/k,n)


def olivier(p, x, d, h):
    """An olive with a split, leaning trunk."""
    z, a = z_en(x,d), hasard.uniform(0.,tau)
    for k in range(3):
        b = a+k*tau/3+hasard.uniform(-.3,.3)
        c, s_ = cos(b), sin(b)
        branche(p,[(x+.05*h*c,d+.05*h*s_,z-.06),(x+.035*h*c,d+.035*h*s_,z+.14*h),(x+.07*h*c,d+.07*h*s_,z+.3*h),(x+.2*h*c,d+.2*h*s_,z+.55*h)],.05*h,.012*h,'Écorce')
    pres.pose(hasard.choice(_op),OLIVE_P,x,d,z,h,a,1.,hasard.uniform(-.06,.08))


def cypres(p, x, d, h):
    z = z_en(x,d)
    p.vertical(x,d,z-.05,z+.12*h,.018*h,'Écorce',n=6)
    pres.pose(hasard.choice(_cp),CYP_P,x,d,z,h,None,1.,hasard.uniform(-.05,.06))


def pin_parasol(p, x, d, h, penche=.0):
    z = z_en(x,d)
    t = (x+penche*h,d)
    branche(p,[(x,d,z-.08),(x+.35*penche*h,d,z+.3*h),(t[0],t[1],z+.62*h)],.034*h,.024*h,'Écorce de pin',8)
    for k in range(7):
        a = k*tau/7+.3
        branche(p,[(t[0],t[1],z+.58*h),(t[0]+.16*h*cos(a),d+.16*h*sin(a),z+.74*h),(t[0]+.31*h*cos(a),d+.31*h*sin(a),z+.83*h)],.016*h,.005*h,'Écorce de pin',5)
    pres.pose(hasard.choice(_pp),PIN_P,t[0],t[1],z,h,None,1.,hasard.uniform(-.05,.05))


def lavandes(x0, d0, x1, d1, pas=.5):
    n = max(1,round(hypot(x1-x0,d1-d0)/pas))
    for i in range(n+1):
        x, d = x0+(x1-x0)*i/n+hasard.uniform(-.05,.05), d0+(d1-d0)*i/n+hasard.uniform(-.05,.05)
        bouquets.pose(hasard.choice(_la),LAVANDE,x,d,z_en(x,d)-.03,hasard.uniform(.92,1.18))


def genet(x, d, h):
    bouquets.pose(hasard.choice(_ge),GENET,x,d,z_en(x,d)-.05,h)


bouquets = Feuillage(JARDIN)
p = city_parts()
for x,k in MARCHES:
    marche(p,x,k)
p.draw('Escaliers',0,0,0)
allees()


def m_coquelicot(rng, n=7):
    """A few poppies. Height .55."""
    a, r = rng.uniform(0,tau,n), .32*np.sqrt(rng.random(n))
    pied = np.stack((r*np.cos(a),r*np.sin(a),0*a),1)
    tete = pied+np.stack((rng.normal(0,.05,n),rng.normal(0,.05,n),rng.uniform(.34,.55,n)),1)
    e = np.array(((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)))
    tiges = np.stack((pied,pied+(tete-pied)*.5-.012*e[0],tete,pied+(tete-pied)*.5+.012*e[0]),1)
    k = rng.uniform(.055,.085,n)[:,None]
    fleurs = [np.stack((tete-.9*k*u-.2*k*v,tete+.55*k*v-.3*k*u,tete+.9*k*u+.35*k*v,tete-.45*k*v+.2*k*u),1) for u,v in ((e[0],e[2]),(e[1]*.8+e[0]*.5,e[2]),(e[0],e[1]*.8+e[2]*.5))]
    return np.concatenate((tiges,*fleurs)), np.concatenate((np.full(n,.05),*[.36+.6*rng.random(n) for _ in fleurs]))


def m_tournesol(rng):
    """A sunflower that looks at the evening sun. Height 1."""
    t = rng.uniform(-.2,1.)
    n = np.array((sin(t),-cos(t),rng.uniform(.2,.5)))
    n /= np.linalg.norm(n)
    e = np.cross((0.,0.,1.),n)
    e /= np.linalg.norm(e)
    f, c = np.cross(n,e), np.array((0.,0.,.92))+.03*n
    carre = lambda k,a,o: [c+o*n+k*(e*cos(a+i*pi/2)+f*sin(a+i*pi/2)) for i in range(4)]
    feuille = lambda s,h: [(0.,0.,h),(s*.13,-.07,h+.1),(s*.32,-.09,h+.02),(s*.14,.04,h-.03)]
    q = [[(-.014,0.,0.),(.014,0.,0.),(.014,0.,.92),(-.014,0.,.92)],feuille(1,.34),feuille(-1,.5),feuille(1,.66),carre(.27,0.,0.),carre(.27,pi/4,.012),carre(.12,.4,.03)]
    return np.array(q,float), np.array((.05,.25,.3,.35,.5,.7,.95))


def m_coussin(rng):
    """A low cushion of thyme or santolina."""
    return m_buisson(rng,6,10)


def libre_jardin(x, d, r=1.25):
    """Room for something that grows: clear of the paths, the steps, the walls and the lavender."""
    if min(float(v.loin(x,d)) for v in CHEMINS) < r or ((x-.4)/9.9)**2+((d+33.75)/3.5)**2 < 1.:
        return False
    if any(-.75 < d-float(mur(k)(x)) < .62 for k in range(3)) or d > float(bord(x))-.35:
        return False
    if any(abs(x-u) < 1.75 and -3. < d-float(mur(k)(u)) < 1. for u,k in MARCHES):
        return False
    return not (-52.4 < d < -46.6 and (3.4 < x < 11.4 or -10.6 < x < -4.) or d < -56.) and not (14.4 < x < 18.2 and -43. < d < -39.)


def cabanon(x=16.3, d=-41.1):
    """A stone hut under a roof of old tiles, with a vine beside its door."""
    rng, p = Random(1861), city_parts()
    q = Repere(p,x,d,z_en(x,d)-.05,.16)
    q.block(0.,0.,.95,2.9,2.3,2.2,'Moellon doré')
    for _ in range(46):                                     # stones that stand out of the wall
        u, z = rng.uniform(-1.3,1.3), rng.uniform(.1,1.9)
        if abs(u-.35) > .62 or z > 1.8:
            q.block(u,-1.15,z,rng.uniform(.22,.44),.07+rng.uniform(0.,.03),rng.uniform(.12,.2),rng.choice(PIERRES))
    for t in (-1,1):
        for k in range(7):
            q.block(t*1.33,-1.14,.16+.29*k,.34-.12*(k%2),.12,.25,'Moellon pâle')
    deux_pans(q,2.9,2.3,2.05,.5,'Tuiles vieilles','Moellon doré',.2)
    q.block(.35,-1.17,.8,.86,.06,1.66,'Volet bleu')
    for k in range(4):
        q.block(.35-.3+.2*k,-1.205,.8,.02,.02,1.6,'Porte')
    q.block(.35,-1.19,1.72,1.2,.16,.18,'Moellon pâle')
    q.block(-.75,-1.17,1.2,.44,.05,.5,'Pierre moulurée')
    vitre(q,-.92,-.58,1.02,1.4,-1.2,'Fenêtre')
    for a,b in (((1.02,-1.24,0.),(1.08,-1.24,1.2)),((1.08,-1.24,1.2),(.7,-1.26,1.9)),((.7,-1.26,1.9),(-.7,-1.26,1.86))):
        q.tube(a,b,.035,'Écorce',.025,5)
    for u,z,h in ((1.05,1.1,.7),(.75,1.55,.8),(.2,1.62,.75),(-.35,1.6,.8),(-.85,1.5,.7)):
        a, c, e = q.point(u,-1.34,z-.1)
        pres.pose(hasard.choice(_co),(1,2,3,3),a,c,e,h)
    q.block(-.9,-1.55,.22,1.1,.36,.08,'Bois')               # bench, watering can, crates
    for t in (-1,1):
        q.block(-.9+.42*t,-1.55,.1,.09,.3,.2,'Bois')
    q.vertical(1.5,-1.5,0.,.32,.15,'Volet vert',.14,9)
    q.tube((1.62,-1.5,.12),(1.9,-1.52,.36),.03,'Volet vert',.022,5)
    lamp('Cabanon • lampe',xyz(*q.point(-.1,-1.7,1.75)),32.,.15,'ffc27c')
    q.block(.0,-1.24,1.9,.12,.12,.18,'Lampe')
    p.draw('Cabanon',0,0,0)


def ruches():
    """Painted beehives against the wall."""
    p = city_parts()
    for x,m in ((-6.5,'Toile jaune'),(-5.6,'Volet bleu'),(-4.7,'Toile blanche')):
        d = float(mur(1)(x))-1.05
        q = Repere(p,x,d,z_en(x,d),hasard.uniform(-.12,.12))
        for u in (-.2,.2):
            q.block(u,0.,.08,.07,.5,.2,'Bois')
        q.block(0.,0.,.36,.56,.54,.36,m)
        q.block(0.,0.,.68,.56,.54,.24,'Blanc' if m != 'Toile blanche' else 'Toile verte')
        q.block(0.,-.02,.83,.66,.64,.07,'Volet gris')
        q.block(0.,-.29,.22,.34,.05,.045,'Creux')
        q.vertical(.12,0.,.86,.98,.1,'Calcaire',.07,6)
    p.draw('Ruches',0,0,0)


def herbes():
    """Tufts of dry grass, poppies, thyme and loose stones on the terraces, sunflowers in the field below."""
    rng, p = Random(1877), city_parts()
    for x,d,h in SOLEILS:
        bouquets.pose(rng.choice(_ts),TOURNESOL,x,d,z_en(x,d)-.02,h,rng.uniform(-.25,.25))
    for _ in range(380):
        x, d = rng.uniform(-21.,21.), rng.uniform(-60.,-30.5)
        if libre_jardin(x,d,1.05):
            bouquets.pose(rng.choice(_to),SECHE,x,d,z_en(x,d)-.02,rng.uniform(.3,.62))
    for x0,d0,n,e in ((-4.4,-42.3,15,1.5),(5.6,-43.4,16,1.7),(-9.6,-44.,9,1.3),(9.6,-38.9,9,1.3),(-12.6,-39.4,10,1.4),(1.4,-49.3,9,1.),(13.2,-43.2,10,1.4),(-13.,-52.6,12,1.6),(13.6,-52.4,12,1.6),(-1.6,-55.3,8,.9)):
        for _ in range(n):
            x, d = rng.gauss(x0,e), rng.gauss(d0,.55*e)
            if libre_jardin(x,d,1.02):
                bouquets.pose(rng.choice(_cq),COQUELICOT,x,d,z_en(x,d)-.02,rng.uniform(.95,1.45))
    for _ in range(60):
        x, k = rng.uniform(-19.,19.), rng.randrange(3)
        d = float(mur(k)(x))-rng.uniform(.8,1.5)
        if libre_jardin(x,d,1.35):
            bouquets.pose(rng.choice(_co),THYM if rng.random() < .6 else (18,18,19,19,1),x,d,z_en(x,d)-.05,rng.uniform(.4,.8))
    for _ in range(26):
        x, d = rng.uniform(-19.,19.), rng.uniform(-57.,-32.)
        if libre_jardin(x,d,1.5):
            a, t = rng.uniform(.14,.36), rng.uniform(0.,tau)
            q = Repere(p,x,d,z_en(x,d),t)
            f = lambda k,z: [(a*k*rng.uniform(.8,1.1)*cos(tau*i/7),.75*a*k*rng.uniform(.8,1.1)*sin(tau*i/7),z) for i in range(7)]
            rings(q,[f(.95,-.08),f(1.,.3*a),f(.75,.75*a),f(.3,.95*a)],rng.choice(('Calcaire','Moellon gris','Moellon clair')))
    p.draw('Pierres • jardin',0,0,0)


def lisiere():
    """Shrubs and pines on the slope between the garden and the plain."""
    p, rng = city_parts(), Random(1886)
    for _ in range(64):
        x = rng.choice((-1,1))*rng.uniform(11.5,29.)
        d = rng.uniform(float(bord(x))+1.6,-9.)
        k = 1.-.55*lisse((d+30.)/20.)                       # smaller towards the plain
        h = rng.uniform(2.4,3.8)*k
        z = z_en(x,d)
        if abs(abs(x)-15.5) < 2.6 and d < -24.:
            continue
        if rng.random() < .42:
            pres.pose(rng.choice(_pins),(0,1,2,3),x,d,z-.05,h,None,1.,rng.uniform(-.1,.1))
            p.tube((x,d,z-.1),(x,d,z+.5*h),.024*h,'Écorce de pin',.014*h,5)
        elif rng.random() < .3:
            pres.pose(rng.choice(_cypres),CYP_P,x,d,z-.05,1.25*h)
        else:
            pres.pose(rng.choice(_co),(1,2,3,20) if rng.random() < .35 else (0,1,2,3),x,d,z-.05,.5*h)
    p.draw('Bark • lisière',0,0,0)


def plantes():
    p = city_parts()
    for x,d,h in ((-7.4,-40.9,3.3),(6.6,-41.3,3.2),(-12.2,-42.,3.5),(11.4,-41.,3.4),(-17.5,-41.3,3.2),(21.2,-42.8,3.3),(-6.9,-50.,3.3),(9.4,-49.4,3.4),(-14.4,-49.4,3.5),(15.4,-49.6,3.3),(-10.4,-58.6,3.5),(11.,-59.4,3.4),(-17.,-60.,3.4)):
        olivier(p,x,d,h)
    for x,d,h in ((-9.,-35.6,5.4),(-9.9,-34.9,4.6),(9.9,-35.2,5.2),(10.8,-34.7,4.3),(-21.5,-36.,5.8),(-20.4,-36.4,4.9),(21.6,-37.2,5.6),(-22.4,-47.8,5.),(23.,-49.,5.2)):
        cypres(p,x,d,h)
    pin_parasol(p,-15.4,-36.,6.6,.05)
    pin_parasol(p,15.6,-36.4,6.9,-.06)
    # A ladder in one of the olives.
    q = Repere(p,7.4,-42.4,z_en(7.4,-42.4),.35)
    for t in (-.2,.2):
        q.tube((t*1.25,0.,0.),(t*.8,.62,2.1),.03,'Bois',.024,5)
    for k in range(7):
        q.tube((-.24+.012*k,.09*k+.03,.12+.29*k),(.24-.012*k,.09*k+.03,.12+.29*k),.018,'Bois',n=4)
    q.block(-.75,.1,.13,.5,.36,.24,'Osier')
    # Lavender in rows on the lower levels.
    for i in range(6):
        lavandes(5.2+1.05*i,-51.6+.12*i,4.05+1.05*i,-46.9)
    for i in range(5):
        lavandes(-5.6-1.05*i,-51.9,-4.45-1.05*i,-47.)
    for i in range(7):
        lavandes(5.4+1.1*i,-62.4,4.9+1.1*i,-56.4)
        lavandes(.7-1.1*i,-62.4,.9-1.1*i,-56.4)
    for x,d,h in ((-5.1,-38.6,1.35),(4.3,-38.8,1.3),(8.8,-38.7,1.5),(-10.4,-38.5,1.45),(12.9,-38.7,1.4),(-14.6,-38.6,1.3),(.7,-46.4,1.3),(2.2,-46.9,1.15),(-8.8,-46.2,1.45),(-11.4,-46.6,1.3),(12.8,-46.9,1.5),(-3.2,-54.8,1.3),(7.8,-54.8,1.4),(-7.6,-55.,1.45),
                  (10.4,-54.6,1.3),(-18.6,-46.3,1.4),(18.4,-46.9,1.3),(-12.4,-32.6,1.3),(12.8,-32.7,1.35),(-17.8,-34.8,1.2),(18.8,-35.4,1.3)):
        genet(x,d,h)
    p.draw('Bark • jardin',0,0,0)


THYM, COQUELICOT, TOURNESOL = (13,14,15,8,16), (18,26,27,26,28), (18,19,20,21,29)
_co, _cq, _ts = modeles(4,m_coussin,261), modeles(5,m_coquelicot,271), modeles(9,m_tournesol,281)
plantes()
lisiere()
cabanon()
ruches()
herbes()
pres.plante('Crown clusters • jardin')
bouquets.plante('Terrace flowers • jardin',.2)


# --- The painters -----------------------------------------------------------------------------------------------------
group('17  •  Peintres')
_px, _ph = [a for a,_ in CRETE], [b for _,b in CRETE]


CIEL = ('f0e2c8','e6e2d8','c9dbe8','a5c8e8','83b1e0')
CHAMP = ('dda758','7f9c55','c06e45','e6cd8e','5d8154','cfbb6e','a98bb0','e19a55')


def tableau(q, w, h, z, v, penche, rng):
    """A picture of the mountain in broad strokes, on an upright that leans back by penche."""
    at = lambda a,b,e=0.: ((a-.5)*w,v+penche*b-e,z+b*h)
    q.add([at(a,b,e) for e in (.004,-.03) for a,b in ((-.03,-.04),(1.03,-.04),(1.03,1.04),(-.03,1.04))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Blanc')
    trait = lambda pts, m, e=.01: q.face([at(a,b,e) for a,b in pts],m)
    bas = .4
    for j in range(4):                                      # the sky
        b0, b1 = bas+(1-bas)*j/4, bas+(1-bas)*(j+1)/4
        coupes = [0.]+[(k+rng.uniform(-.3,.3))/4 for k in (1,2,3)]+[1.]
        for a0,a1 in zip(coupes,coupes[1:]):
            trait(((a0,b0),(a1,b0),(a1,b1),(a0,b1)),CIEL[min(4,j+rng.choice((0,0,1)))])
    n = 9                                                   # the mountain: strips that spread from the summit, warm and cool by turns
    haut = [bas+.5*float(np.interp(-10.5+20.*i/n,_px,_ph))/8.9 for i in range(n+1)]
    pied = [min(1.,max(0.,i/n+.12*(i/n-.6)*(0 < i < n))) for i in range(n+1)]
    mi = [((i/n+pied[i])/2,bas+(haut[i]-bas)*rng.uniform(.4,.6)) for i in range(n+1)]
    for i in range(n):
        for k,f in enumerate((((pied[i],bas),(pied[i+1],bas),mi[i+1],mi[i]),(mi[i],mi[i+1],((i+1)/n,haut[i+1]),(i/n,haut[i])))):
            trait(f,rng.choice(('f0dcc6','e6c9b4','ead5cb','c9c0d2') if rng.random() < (.3,.35,.25,.45,.3,.2,.75,.9,.8)[i] else ('a3abcb','b6b8d2','c5c3d6','959fc3')),.014)
    for j,(b0,b1,m) in enumerate(((.27,.4,5),(.13,.27,4),(0.,.13,3))):      # the fields
        x0 = [0.]+[(k+rng.uniform(-.25,.25))/m for k in range(1,m)]+[1.]
        x1 = [0.]+[x+rng.uniform(-.05,.05) for x in x0[1:-1]]+[1.]
        k0 = rng.randrange(8)
        for k in range(m):
            trait(((x0[k],b0),(x0[k+1],b0),(x1[k+1],b1),(x1[k],b1)),CHAMP[(k0+3*k+j)%8])
    for a,b,t,m in ((.1,.17,.27,'2f5040'),(.18,.2,.2,'3f6248'),(.86,.12,.31,'2f5040'),(.94,.17,.22,'3f6248')):
        trait(((a-.015,b),(a+.015,b),(a+.032,b+.45*t),(a,b+t),(a-.032,b+.45*t)),m,.016)
    a, b = rng.uniform(.38,.55), rng.uniform(.17,.24)
    trait(((a,b),(a+.12,b),(a+.12,b+.08),(a,b+.08)),'f1dcae',.016)
    trait(((a-.01,b+.08),(a+.13,b+.08),(a+.1,b+.13),(a+.02,b+.13)),'c8663f',.016)


def chevalet(q, u, v, tour, rng, k=1.):
    """A field easel with a canvas that is nearly done."""
    e = Repere(q,u,v,0.,tour,k)
    e.tube((-.42,-.08,0.),(-.05,.14,1.95),.024,'Bois',.018,5)
    e.tube((.42,-.08,0.),(.05,.14,1.95),.024,'Bois',.018,5)
    e.tube((0.,.75,0.),(0.,.16,1.8),.024,'Bois',.018,5)
    e.block(0.,-.02,.86,1.,.09,.04,'Bois')
    tableau(e,1.08,.76,.9,.0,.1,rng)
    e.block(0.,.1,1.7,.12,.06,.06,'Bois')
    return e


def anneaux(q, rangs, m, n=14):
    """Rounded pieces of a figure: rows of (height, half width, half depth, shift in depth)."""
    rings(q,[[(a*cos(tau*i/n),c+b*sin(tau*i/n),z) for i in range(n)] for z,a,b,c in rangs],m)


def figure(p, x, d, z, tour, habit, bas, assis=False, robe=False, chapeau='Paille', ruban_='Ruban', bras=None, cheveux='Cheveux', k=1.):
    """A grown figure, 1.75 m tall, that looks along +v. bras gives elbow, wrist and hand of the left and right arm."""
    q = Repere(p,x,d,z,tour,k)
    b = -.42 if assis else 0.
    if robe:
        if assis:
            anneaux(q,((.02,.3,.3,.3),(.3,.29,.3,.26),(.5,.25,.3,.16),(.6,.2,.18,.02)),bas)
        else:
            anneaux(q,((.03,.31,.29,0.),(.4,.25,.22,0.),(.86,.17,.13,0.),(1.02,.155,.12,0.)),bas)
    else:
        for t in (-1,1):
            if assis:
                q.tube((t*.1,0.,.5),(t*.15,.42,.52),.095,bas,.078,8)
                q.tube((t*.15,.42,.52),(t*.16,.4,.1),.075,bas,.058,8)
                q.tube((t*.16,.34,.05),(t*.17,.6,.045),.055,'Velours',.042,6)
            else:
                q.tube((t*.09,0.,.88),(t*.13,t*.07-.02,.1),.095,bas,.065,8)
                q.tube((t*.13,t*.07-.1,.05),(t*.15,t*.07+.17,.045),.055,'Velours',.042,6)
    if robe:
        anneaux(q,((.98+b,.158,.122,0.),(1.25+b,.19,.13,0.),(1.39+b,.18,.115,0.),(1.46+b,.08,.07,0.)),habit)
    else:
        anneaux(q,((.7+b*.62,.225,.17,.02 if assis else 0.),(.92+b,.2,.15,0.),(1.08+b,.19,.14,0.),(1.28+b,.21,.142,0.),(1.4+b,.19,.12,0.),(1.47+b,.09,.08,0.)),habit)
    q.vertical(0.,0.,1.44+b,1.56+b,.055,'Peau',n=8)
    anneaux(q,((1.53+b,.05,.055,.015),(1.57+b,.082,.09,.015),(1.65+b,.094,.108,.01),(1.73+b,.085,.095,0.),(1.78+b,.045,.05,0.)),'Peau',10)
    anneaux(q,((1.55+b,.06,.05,-.05),(1.6+b,.1,.075,-.045),(1.72+b,.103,.1,-.02),(1.79+b,.06,.06,-.01)),cheveux,10)
    if chapeau:
        anneaux(q,((1.7+b,.29,.31,0.),(1.712+b,.295,.315,0.),(1.735+b,.14,.155,0.),(1.84+b,.122,.137,0.),(1.87+b,.075,.09,0.)),chapeau,18)
        anneaux(q,((1.732+b,.146,.161,0.),(1.775+b,.139,.154,0.)),ruban_,18)
    for t,(coude,poignet,main) in zip((-1,1),bras or (((-.31,.06,1.13),(-.2,.3,1.1),(-.17,.38,1.1)),((.34,.12,1.16),(.3,.42,1.27),(.28,.5,1.3)))):
        e = (t*.185,0.,1.38+b)
        coude, poignet, main = ((u,v,w+b) for u,v,w in (coude,poignet,main))
        q.tube(e,coude,.062,habit,.052,7)
        q.tube(coude,poignet,.052,habit,.042,7)
        q.tube(poignet,main,.034,'Peau',.03,6)
    return q


def palette(q, u, v, z, rng):
    n = 12
    c = [(u+.21*cos(tau*i/n),v+.15*sin(tau*i/n)) for i in range(n)]
    q.add([(a,b,z) for a,b in c]+[(a,b,z+.014) for a,b in c],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Bois')
    for i,m in enumerate(('fbf5e6','f0c23c','d98a3e','b8452f','5a9a5a','3f6fa8','7a5a96')):
        a = .5+i*.75
        q.vertical(u+.15*cos(a),v+.1*sin(a),z+.012,z+.03,.026,m,.012,6)


def ombrelle(p, x, d, z, h=2.75, r=1.32, penche=(.16,-.05)):
    """The painter's white parasol, stuck in the ground."""
    q = Repere(p,x,d,z)
    haut = (penche[0]*h,penche[1]*h,h)
    q.tube((0.,0.,-.05),haut,.022,'Bois',n=6)
    n, a = 10, np.array(haut)
    axe = a/np.linalg.norm(a)
    e1 = np.cross(axe,(0.,1.,0.))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axe,e1)
    cercle = lambda k,rr,c: tuple(a+axe*c+rr*(e1*cos(tau*k/n)+e2*sin(tau*k/n)))
    for k in range(n):
        for (r0,c0),(r1,c1) in (((0.,.06),(.55*r,-.07)),((.55*r,-.07),(r,-.34)),((r,-.34),(r*1.0,-.45))):
            f = [cercle(k,r0,c0),cercle(k+1,r0,c0),cercle(k+1,r1,c1),cercle(k,r1,c1)]
            f = f[1:] if r0 == 0. else f
            q.face(f,'Toile écrue')
        q.tube(cercle(k,.02,.03),cercle(k,r,-.35),.007,'Bois',n=3)
    q.tube(haut,tuple(a+axe*.17),.016,'Bois',n=5)


def banc(p, x, d, z, tour, large=1.9):
    """A stone bench without a back."""
    q = Repere(p,x,d,z,tour)
    q.block(0.,0.,.43,large,.46,.1,'Pierre claire')
    for t in (-1,1):
        q.block(t*.36*large,0.,.18,.2,.38,.42,'Calcaire')
    return q


def chien(q, u, v, tour, ton='c9a06a'):
    """A dog asleep on the warm gravel."""
    c = Repere(q,u,v,0.,tour)
    c.tube((-.3,0.,.12),(.18,.02,.13),.12,ton,.11,8)
    c.tube((.18,.02,.13),(.36,.05,.12),.09,ton,.075,7)
    c.tube((.36,.05,.12),(.5,.07,.08),.055,ton,.035,6)
    c.tube((-.3,0.,.1),(-.52,.12,.04),.03,ton,.015,5)
    for a,b in ((.12,-.12),(-.26,-.12)):
        c.tube((a,b*.6,.08),(a+.2,b*1.6,.04),.035,ton,.028,5)
    c.block(.33,.12,.16,.07,.04,.1,'8a6844')


def peintres():
    rng, p = Random(1904), city_parts()
    z = lambda x,d: float(jardin(x,d))+.034
    # Standing, in a blue smock.
    x, d, k = 3.2,-33.5, 1.27
    q = figure(p,x,d,z(x,d),-.16,'Blouse bleue','Velours',bras=(((-.33,.08,1.14),(-.2,.33,1.12),(-.17,.4,1.12)),((.36,.16,1.2),(.42,.46,1.33),(.43,.55,1.36))),k=k)
    palette(q,-.15,.5,1.11,rng)
    q.tube((.43,.53,1.33),(.48,.84,1.42),.009,'Bois',.006,4)
    chevalet(q,.62,.95,-.1,rng)
    q.block(-.75,.45,.13,.5,.34,.24,'Bois')                 # his box of colours
    q.block(-.75,.45,.27,.5,.34,.03,'Pierre moulurée')
    for i in range(6):
        q.tube((-.93+.07*i,.32,.3),(-.92+.07*i,.56,.31),.014,rng.choice(('b8452f','3f6fa8','f0c23c','5a9a5a','fbf5e6')),n=5)
    # Seated under a white parasol.
    x, d = -4.5,-33.6
    q = figure(p,x,d,z(x,d),.14,'Volet bleu','Volet lavande',True,True,'Paille','Toile rouge',(((-.31,.1,1.13),(-.17,.36,1.1),(-.13,.43,1.1)),((.33,.18,1.17),(.33,.5,1.3),(.33,.6,1.34))),'c08a52',k)
    palette(q,-.1,.52,.68,rng)
    q.tube((.33,.58,.9),(.36,.92,.98),.009,'Bois',.006,4)
    chevalet(q,.5,1.02,-.06,rng,.84)
    for a,b in ((-.17,-.15),(.17,-.15),(-.17,.17),(.17,.17)):
        q.tube((a,b,0.),(-a,b*.9,.46),.016,'Bois',n=4)
    q.block(0.,0.,.475,.4,.36,.03,'Toile verte')
    q.block(.8,-.1,.14,.42,.3,.26,'Osier')
    ombrelle(p,x-1.25,d+.1,z(x-1.25,d+.1),3.05,1.42)
    # A bench, a reader and a dog.
    x, d = 6.3,-34.3
    b = banc(p,x,d,z(x,d),-.24)
    g = figure(b,-.35,.02,.0,0.,'Toile verte','Marine',True,False,'Paille','Ruban',(((-.28,.13,1.1),(-.12,.33,1.12),(-.08,.38,1.13)),((.28,.13,1.1),(.12,.33,1.12),(.08,.38,1.13))),k=1.12)
    g.add([(-.2,.4,.7),(0.,.36,.66),(.2,.4,.7),(.2,.56,.86),(0.,.52,.82),(-.2,.56,.86)],[(0,1,4,5),(1,2,3,4)],'Blanc')
    b.block(.55,.0,.6,.42,.3,.22,'Osier')
    chien(b,.15,-.8,.3)
    # A table that names the summits.
    x, d = .35,-31.7
    lathe(p,x,d,[(z(x,d)-.05,.34),(z(x,d)+.1,.34),(z(x,d)+.12,.25),(z(x,d)+.86,.21),(z(x,d)+.9,.4)],'Pierre claire',14)
    c = [(x+.62*cos(tau*i/20),d+.62*sin(tau*i/20),z(x,d)+.98+.1*sin(tau*i/20)) for i in range(20)]
    p.add([(a,b,h-.09) for a,b,h in c]+c,[tuple(range(20))[::-1],tuple(range(20,40))]+[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)],'Pierre moulurée')
    p.add([(x+.84*(a-x),d+.84*(b-d),z(x,d)+.98+.084*sin(tau*i/20)+.012) for i,(a,b,_) in enumerate(c)],[tuple(range(20))],'Émail')
    for i in range(1,6):
        a = radians(20.+28.*i)
        p.add([(x+k*cos(a)+o*sin(a),d+k*sin(a)-o*cos(a),z(x,d)+.98+.16*k*sin(a)+.018) for k,o in ((.05,-.012),(.46,-.012),(.46,.012),(.05,.012))],[(3,2,1,0)],'Volet brun')
    # Two walkers on the way up.
    x, d = -.75,-42.35
    q = figure(p,x,d,z(x,d),-.62,'Toile rouge','Toile rouge',False,True,'Paille','Blanc',(((-.27,.02,1.13),(-.24,.1,.9),(-.24,.13,.83)),((.27,.05,1.13),(.24,.26,1.),(.2,.32,.97))),'6a4a36',1.12)
    q.block(-.27,.12,.6,.34,.22,.2,'Osier')
    x, d = -.05,-42.95
    figure(p,x,d,z(x,d),-.62,'Blouse écrue','Marine',False,False,'Paille','Ruban',(((-.28,.02,1.13),(-.27,.12,.9),(-.27,.15,.83)),((.28,.02,1.13),(.27,-.08,.9),(.27,-.1,.83))),k=1.16)
    # Someone cuts lavender beside the path.
    x, d = 3.35,-48.9
    q = figure(p,x,d,z(x,d),-1.1,'Blouse écrue','Volet vert',False,True,'Paille','Toile bleue',(((-.29,.12,1.12),(-.14,.36,1.),(-.08,.42,.98)),((.29,.12,1.12),(.16,.36,1.02),(.08,.42,1.))),'8a5a3a',1.14)
    c = q.point(0.,.44,.93)
    bouquets.pose(_la[0],LAVANDE,*c,.72)
    q.block(-.1,.95,.13,.52,.38,.24,'Osier')
    for u in (-.2,.0):
        bouquets.pose(_la[1],LAVANDE,*q.point(u,.95,.16),.62)
    # A ginger cat on the wall.
    x = 4.7
    c = Repere(p,x,float(mur(1)(x))+.12,GRADINS[1][4]+.12,.35,1.5)
    anneaux(c,((0.,.1,.13,.03),(.08,.115,.13,.03),(.2,.085,.09,.0),(.28,.06,.06,-.02)),'Pelage',9)
    anneaux(c,((.26,.045,.045,-.03),(.31,.08,.07,-.045),(.37,.078,.068,-.045),(.42,.045,.045,-.035)),'Pelage',9)
    for t in (-1,1):
        c.vertical(t*.047,-.04,.385,.47,.032,'Pelage',.004,4)
        c.tube((t*.045,-.085,0.),(t*.04,-.05,.2),.026,'Pelage',n=5)
        c.block(t*.03,-.112,.345,.016,.012,.02,'Cheveux')
    c.block(0.,-.115,.315,.03,.02,.02,'Blanc')
    c.block(0.,-.085,.17,.07,.03,.13,'Blanc')
    for f,g in (((.08,.08,.03),(.2,.02,.02)),((.2,.02,.02),(.24,-.16,-.06)),((.24,-.16,-.06),(.22,-.18,-.24))):
        c.tube(f,g,.024,'Pelage',.02,5)
    p.draw('Peintres',0,0,0)
    bouquets.plante('Terrace flowers • cueillette',.2)
    # Copies of famous views on low stands along the parapet.
    p = city_parts()
    for x in (-7.5,6.5,8.4):
        d = float(bord(x))-.72
        q = Repere(p,x,d,z(x,d),.0,1.2)
        for t in (-1,1):
            q.block(t*.36,.1,.42,.05,.05,.9,'Vieux fer')
        tableau(q,.98,.6,.62,.0,.34,rng)
    p.draw('Lutrins',0,0,0)
    # Lanterns on the walls beside the steps and along the parapet.
    p = city_parts()
    for x,k in MARCHES:
        for t in (-1,1):
            u = x+t*1.62
            lanterne(p,u,float(mur(k)(u))+.17,GRADINS[k][4]+.12,46.)
    for x,w in ((-9.6,40.),(-2.3,44.),(1.6,0.),(5.2,44.),(9.6,40.)):
        lanterne(p,x,float(bord(x))+.07,4.35,w)
    p.draw('Lanternes',0,0,0)


surface('Toile écrue','f4e9d2',.8)
surface('Émail','dfe7ea',.35)
surface('Pelage','d08a48',.85,texture=('a8652e',(9.,9.,9.),.01))
peintres()
