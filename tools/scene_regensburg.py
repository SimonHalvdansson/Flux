"""Regensburg. The Stone Bridge over the two arms of the Danube, seen from above the roofs of Stadtamhof.

The camera looks along a bearing of 170 degrees, a little east of south: x points to 260, d to 170. From left to right as on the map
stand the cathedral (170 degrees), the salt store (172), the bridge tower (175), the old town hall (188) and St. Emmeram (192).
The tower stands in the middle, so the axis of the picture points nearer to 174. The Danube runs from right to left. The evening sun belongs
in the west, on the right.

Drawn from research notes and from memory, without photographs or a map. The notes give the bearings, the fifteen round arches of green and
calcareous sandstone, one of them half hidden, the length over both arms and the islands, the single gate tower at the town end, the salt
store beside it and the spires of 105 m. Three things are arranged for the picture: distances in depth are shortened, the cathedral is turned by
about 35 degrees, so that its two spires stand apart, and the town hall and St. Emmeram are moved closer to the tower. Unchecked are the
roof shapes and colours, the clock and the figures, the form of the cathedral below the spires, the hexagonal hospital church, the family
towers, the other churches, the iron bridges, the outline of the hills and the light at night. Invented are the house fronts, the beer garden,
the little square with its fountain and stalls, the kitchen gardens, the villas on the island and the steps for bathers on both banks.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 12.,2.4
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset
from hillside import Batch, TreeSpan, color, foliage, key, moments

wurf, linse = Random(170), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for name,ton,tief in (
        ('Putz creme','f3e5c6','d9c69f'), ('Putz ocker','e9c37c','cc9d58'), ('Putz weiß','f8f3e8','dfd7c7'), ('Putz rosa','edbfac','d19884'), ('Putz gelb','f2d98f','d7b765'), ('Putz sand','e4d3b3','c7b18c'),
        ('Putz grau','dbd6cb','bdb6a9'), ('Putz grün','c6d8b4','a3b990'), ('Putz lachs','e3a688','c58467'), ('Putz blau','c6d7de','a3b8c0'), ('Werkstein','cdc2a8','aa9d82'), ('Turmputz','f5e8cc','dccba6'), ('Stadelputz','f3ead8','dacbaf'),
        ('Weißer Stuck','fbf7ee','e4dccd'), ('Domhelm','efe7d5','d0c5af'), ('Innenwand','8f8268','6f6450'), ('Holz','8b664a','634730'), ('Kies','dfcba6','c4ab80'), ('Asphalt','8f8c89','777470'), ('Erde','6b5440','4e3c2d'),
        ('Schornstein','b9836b','8f5d49'), ('Uferstein','b3a78e','8e8068'), ('Treppenstein','d6cbb3','b5a78c')):
    surface(name,ton,.86,texture=(tief,(1.9,2.1,2.6),.01))
for name,ton,tief in (('Rasen','8aa651','647f3a'), ('Wiese','96aa57','6d863d')):
    surface(name,ton,.94,texture=(tief,(1.5,1.5,1.5),.05))
city_paving(surface('Pflaster','b9ab97',.84,texture=('978a78',(1.8,1.8,2.2),.01)),.5,.32,-.2)
city_paving(surface('Brückenpflaster','cfc3a8',.84,texture=('ad9f84',(2.2,2.4,2.8),.01)),.42,.26,1.23)
for name,ton,tief in (('Biber rot','ad5f45','81402d'), ('Biber braun','8f5643','683b2d'), ('Biber dunkel','7a5145','573730'), ('Biber alt','a06c52','764b39'), ('Biber hell','bb7355','8e4f38'), ('Stadeldach','a1573f','72382a')):
    city_pantiles(name,ton,tief,rib=.11 if name == 'Stadeldach' else .13,course=.065 if name == 'Stadeldach' else .08)
for name,ton,rauh,metall in (
        ('Domdach','77726b',.6,.08), ('Eisen','2f3538',.45,.35), ('Stahl','a5afb3',.4,.35), ('Brückenstahl','6f8f86',.5,.2), ('Gold','f1bf58',.3,.7), ('Kupfer','6fa28f',.6,.2), ('Dunkel','2b2a2d',.9,0.),
        ('Schatten','4a4038',.95,0.), ('Lack weiß','fbfaf5',.32,.03), ('Lack rot','c5362a',.38,.05), ('Lack blau','2e5c92',.38,.05), ('Lack grün','2f6b52',.4,.05), ('Lack holz','a8683a',.35,.03), ('Tuch weiß','fbf6ea',.7,0.),
        ('Tuch rot','cc4a3c',.7,0.), ('Tuch gelb','efc452',.7,0.), ('Tuch grün','5d9471',.7,0.), ('Tuch blau','4d7fa8',.7,0.), ('Haut','d9a27c',.7,0.), ('Gummi','26282b',.8,0.), ('Schwan','fdfcf8',.6,0.)):
    surface(name,ton,rauh,metall)


def mauerwerk(name, ton, tief, hell, dunkel, b=.25, h=.1, fuge='e4dcc4', anteil=.5, weiß=.16):
    """Ashlar in many shades of one stone, with paler joints."""
    g = bd._Graph(surface(name,ton,.88,texture=(tief,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ort = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    ort = g.node('VectorMath',ort,g.node('VectorMath',g.node('TexNoise',ort,None,2.6,2.).outputs[1],(.05,.035,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    stein = g.node('TexBrick',ort,color(hell),color(dunkel),color('fffaee'),1.,.009,.5,-.05,b,h,squash=.7,squash_frequency=3)
    mix = g.blend(anteil,g.bs.inputs['Base Color'].links[0].from_socket,stein.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',stein.outputs[1],weiß),mix,color(fuge)))
    beule = g.node('Bump')
    beule.invert = True
    beule.inputs['Distance'].default_value, beule.inputs['Strength'].default_value = .015,.35
    g.nt.links.new(stein.outputs[1],beule.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,beule.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


mauerwerk('Brückenstein','c0b792','94906f','fff6df','9fb08f',.36,.15,'ddd5b6',.75,.18)
mauerwerk('Eisbrecher','b4ab8b','87826a','fff2da','a6b096',.42,.17,'d2caad',.6,.2)
mauerwerk('Domstein','e8e0cd','c9bea6','fffaf0','cfcab6',.2,.085,'f4eee0',.55,.12)
mauerwerk('Turmstein','cfc0a0','a5957a','fff4e0','bdb095',.24,.1,'e2d8bf',.5,.14)
mauerwerk('Gartenmauer','c9b797','a08e70','fff4e0','bcae92',.3,.12,'ddd0b4',.6,.3)


def anstrahlen(name, unten, oben, kraft):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    ton = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    flach = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,unten,oben,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flach,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color('ffdcb0'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.015,dusk=.2*kraft,night=.27*kraft,dawn=.03))))


for name,unten,oben,kraft in (('Domstein',.5,8.,1.15), ('Domhelm',1.,10.,1.3), ('Brückenstein',-1.,1.2,.8), ('Turmputz',.2,4.6,.95), ('Turmstein',.2,4.6,.6)):
    anstrahlen(name,unten,oben,kraft)


def leuchten(name, ton, glas=None, **kraft):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,ton,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kraft[m],f)


leuchten('Fensterlicht','ffb765','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
leuchten('Schaufenster','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
leuchten('Laternenglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
leuchten('Zifferblatt','ffe9bf','faf5e6',day=0.,evening=.06,dusk=.5,night=.75,dawn=.05)
SCHEIBEN = ('cool','smoke','Fensterlicht','cool','smoke','Fensterlicht','smoke','cool','smoke','Fensterlicht')
KLEIDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HAAR = ('49342a','322a23','c9a279','dcc08a')
lampen, leute = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Teil(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., dreh=0., k=1., hoch=None):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), hoch or k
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


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linie:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, punkte, schritt=.4):
        weg = np.array(bd._walk(punkte,schritt))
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

    def quer(self, x):
        """How far along the line it crosses x."""
        return float(self.s[np.abs(self.p[:,0]-x).argmin()])

    def weg(self, s0=0., s1=None, schritt=.6):
        s1 = self.lang if s1 is None else s1
        return [self.bei(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/schritt)))]


def streifen(p, weg, o0, o1, m, z, kante=0.):
    """A strip between two offsets to the left of a way, at height z or z(x, d). kante is the depth of its edges."""
    hoch = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,Y,A) in zip(weg,weg[1:]):
        inn, aus = ([(q,r,float(hoch(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,Y+cos(A)*o))] for o in (o0,o1))
        p.face([inn[0],inn[1],aus[1],aus[0]],m)
        for (e,f),k in (((inn[0],inn[1]),1),((aus[0],aus[1]),-1)) if kante else ():
            p.face([(*e[:2],e[2]-kante),(*f[:2],f[2]-kante),f,e][::k],m)


def gelände(name, xs, ds, höhe, gilt, m, glatt=True, saum=()):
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
    return mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,glatt)


def matte(name, linie, s0, s1, profil, m, schritt=.5, welle=0.):
    """A smooth sheet with a cross-section of (offset, height, material index) swept along a line. It follows the valley floor."""
    n, ss = len(profil), np.linspace(s0,s1,round((s1-s0)/schritt))
    vs = []
    for s in ss:
        for j,(o,z,_) in enumerate(profil):
            x, d, _ = linie.bei(float(s),o+(welle*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z+float(tal(d))))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(name,vs,fs,m,True,[profil[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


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


def tafel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def seiten(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Teil(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def walm(q, w, l, h, hoch, dach, über=.08, u=0., v=0., steil=1.):
    """A hipped roof over a body of w x l. steil below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-steil*b),.03) if w > l else (.03,max(.03,b-steil*a))
    rings(q,[rekt(a+über,b+über,h-.05,u,v),rekt(a+über,b+über,h,u,v),rekt(e,f,h+hoch,u,v)],dach)


def sattel(q, w, l, h, hoch, dach, giebel=None, über=.07, dreh=0., u=0., v=0., ort='Holz'):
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


def fenster(f, u, y, z, w, h, rahmen='Weißer Stuck', fein=1, glas=None):
    """A window in the wall v = y. fein = 2 adds a sill and sash bars."""
    tafel(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.028,y-.012,rahmen)
    tafel(f,u-w/2,u+w/2,z,z+h,y-.021,glas or wurf.choice(SCHEIBEN))
    if fein > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,rahmen)
        tafel(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.029,rahmen)
        tafel(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.028,rahmen)


def zug(q, punkte, r, m, n=6):
    for a,b in zip(punkte,punkte[1:]):
        q.tube(a,b,r,m,n=n)


def spitz(f, u, y, z, w, h, m, n=4):
    """A pane with a pointed arch in the wall v = y."""
    r, k = w, z+h-.866*w
    rechts = [(u-w/2+r*cos(radians(60*i/n)),k+r*sin(radians(60*i/n))) for i in range(n+1)]
    links = [(2*u-a,b) for a,b in reversed(rechts[:-1])]
    f.face([(a,y,b) for a,b in [(u-w/2,z),(u+w/2,z)]+rechts+links],m)


def laterne(p, x, d, z, h=1.1, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Eisen',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.042),(z+h+.15,.075)],'Laternenglas',6,pi/6)
    lathe(p,x,d,[(z+h+.15,.095),(z+h+.23,.012)],'Eisen',6,pi/6)
    if watt:
        lampen.append(((x,d,z+h-.08),watt))


def bogenwand(p, ort, u0, u1, unten, oben, bögen, m, innen, rück=None, n=10, ring=None, spitzig=False):
    """A wall with arched openings (middle, half width, foot, springing). oben is its height or a function of u."""
    hoch = oben if callable(oben) else lambda u: oben

    def bogen(c, r, k):
        if spitzig:
            halb = [(c+r-2*r*cos(radians(120*i/n)),k+2*r*sin(radians(120*i/n))) for i in range(n//2+1)]
            return halb+[(2*c-a,b) for a,b in reversed(halb[:-1])]
        return [(c-r*cos(pi*i/n),k+r*sin(pi*i/n)) for i in range(n+1)]

    def feld(a, b, za, zb, ya, yb):
        p.face([ort(a,0,za),ort(b,0,zb),ort(b,0,yb),ort(a,0,ya)],m)
        if rück:
            p.face([ort(b,1,zb),ort(a,1,za),ort(a,1,ya),ort(b,1,yb)],rück)
    kante = u0
    for c,r,fuß,kämpfer in [*bögen,(u1,0.,0.,0.)]:
        feld(kante,c-r,unten,unten,hoch(kante),hoch(c-r))
        if not r:
            break
        l, e = c-r, c+r
        if fuß > unten:
            feld(l,e,unten,unten,fuß,fuß)
            p.face([ort(l,0,fuß),ort(e,0,fuß),ort(e,1,fuß),ort(l,1,fuß)],innen)
        kurve = bogen(c,r,kämpfer)
        for (a,z),(b,y) in zip(kurve,kurve[1:]):
            feld(a,b,z,y,hoch(a),hoch(b))
            p.face([ort(a,1,z),ort(b,1,y),ort(b,0,y),ort(a,0,z)],innen)
        p.face([ort(l,0,fuß),ort(l,1,fuß),ort(l,1,kämpfer),ort(l,0,kämpfer)],innen)
        p.face([ort(e,1,fuß),ort(e,0,fuß),ort(e,0,kämpfer),ort(e,1,kämpfer)],innen)
        if ring:                                    # voussoirs round the opening
            b, y, ton = ring
            aus = [(c+(a-c)*(1+b/r),kämpfer+(z-kämpfer)*(1+b/r)) for a,z in kurve]
            for i in range(len(kurve)-1):
                p.face([ort(*(k[0],y,k[1])) for k in (kurve[i],kurve[i+1],aus[i+1],aus[i])],ton)
        kante = e


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Donau')
PEGEL, HORIZONT = -.95, .43
# Four shores, all with the current from right to left. Away from us lies the town, then the main arm, the island, the north arm and this bank.
STADT = Linie([(46,-17.2),(34,-12.8),(26,-10.1),(19,-7.7),(12.5,-5.5),(7,-3.9),(3,-2.9),(0,-2.2),(-4,-1.4),(-8,-.1),(-12,1.9),(-16,4.9),(-20,9.),(-25,15.4),(-30,23.),(-37,35.)])
INSEL_S = Linie([(46,-34.2),(34,-29.4),(26,-26.4),(19,-23.8),(12.5,-21.6),(7,-20.2),(2,-19.3),(-3,-18.6),(-7,-17.6),(-11,-15.6),(-15,-12.4),(-19,-8.),(-24,-1.4),(-29,6.),(-36,18.)])
INSEL_N = Linie([(46,-42.),(34,-37.2),(26,-34.),(19,-31.2),(12.5,-28.8),(7,-27.2),(2,-26.4),(-3,-25.8),(-7,-25.),(-11,-23.3),(-15,-20.4),(-19,-16.2),(-24,-9.8),(-29,-2.4),(-36,9.)])
UFER = Linie([(46,-49.6),(34,-44.6),(26,-41.2),(19,-38.2),(12.5,-35.8),(7,-34.2),(2,-33.4),(-3,-32.9),(-7,-32.4),(-11,-31.2),(-15,-28.6),(-19,-24.6),(-24,-18.2),(-29,-10.8),(-36,1.)])
senke = linse.recede(4.,0.,100.,HORIZONT)
_d = np.linspace(-110.,130.,600)
_r, _g = np.array([linse.reach(float(d)) for d in _d]), np.array([senke(float(d)) for d in _d])
tal = lambda d: np.interp(d,_d,_g)                  # the plain sinks away towards the horizon
sicht = lambda x, d, mehr=3.: np.abs(x) < np.interp(d,_d,_r)+mehr
GRENZE = 15.                                        # the kit's city begins here
NORD, SÜD = (-10.2,-32.6), (1.5,-1.3)               # the ends of the bridge
LANG, KURS = hypot(SÜD[0]-NORD[0],SÜD[1]-NORD[1]), atan2(SÜD[1]-NORD[1],SÜD[0]-NORD[0])
BREIT, BÖGEN = .6, 15
bahn = lambda u: .1+.14*u/LANG+1.24*(u/LANG)*(1-u/LANG)      # the camber of its roadway


def boden(x, d):
    """Street level in the old town, rising a little from the quay."""
    return .3*weich((-STADT.nah(x,d)[0]-2.)/7.)+tal(d)


def insel(x, d):
    """The meadow between the two arms."""
    innen = np.minimum(INSEL_S.nah(x,d)[0],-INSEL_N.nah(x,d)[0])
    return -.412+weich((innen-1.7)/1.4)*(.03+.05*np.sin(.5*np.asarray(x)+.3*np.asarray(d)))+tal(d)


def ufer(x, d):
    """This bank."""
    return .012*np.sin(.7*np.asarray(x))+tal(d)


BÖSCHUNG = [(-1.2,-1.9,0),(-.4,-1.35,0),(0.,-1.02,0),(.35,-.86,0),(.7,-.68,1),(1.2,-.5,1),(1.7,-.42,1),(2.1,-.41,1)]
matte('Bank',INSEL_S,0.,INSEL_S.lang,BÖSCHUNG,['Uferstein','Rasen'],.5,.1)
STUFEN_I = INSEL_N.quer(6.3), INSEL_N.quer(1.3)     # the steps for bathers interrupt both banks of the north arm
for s0,s1 in ((0.,STUFEN_I[0]),(STUFEN_I[1],INSEL_N.lang)):
    matte('Bank',INSEL_N,s0,s1,[(-o,z,m) for o,z,m in reversed(BÖSCHUNG)],['Uferstein','Rasen'],.5,.1)
STUFEN = UFER.quer(4.9), UFER.quer(-.3)
for s0,s1 in ((0.,STUFEN[0]),(STUFEN[1],UFER.lang)):
    matte('Bank',UFER,s0,s1,[(-1.2,-1.9,0),(-.4,-1.35,0),(0.,-1.02,0),(.35,-.84,0),(.8,-.54,1),(1.4,-.24,1),(2.,-.05,1),(2.5,-.02,1)],['Uferstein','Rasen'],.5,.07)
XS, DS = np.arange(-48.,48.1,.8), np.arange(-104.,44.,.8)
gelände('Road bed',XS,DS,lambda x,d: boden(x,d)-.04*weich((d-GRENZE+.3)/.5),lambda x,d: (STADT.nah(x,d)[0] < .36)&((d < GRENZE+3.)|(STADT.nah(x,d)[0] > -4.5))&sicht(x,d,5.),'Pflaster',saum=[(STADT,-.2,-1)])
gelände('Field',XS,DS,insel,lambda x,d: (INSEL_S.nah(x,d)[0] > 1.)&(INSEL_N.nah(x,d)[0] < -1.)&sicht(x,d,5.),'Wiese',saum=[(INSEL_S,1.75,1),(INSEL_N,-1.75,-1)])
gelände('Contour field',XS,DS,lambda x,d: ufer(x,d)-.02,lambda x,d: (UFER.nah(x,d)[0] > 1.2)&sicht(x,d,6.),'Rasen',saum=[(UFER,2.2,1)])

p = city_parts()                                    # the quay of the old town: a wall with a coping
kai = STADT.weg(0.,None,.6)
for (x,d,a),(X,D,A) in zip(kai,kai[1:]):
    U, V = [[(q-sin(b)*o,e+cos(b)*o,z+float(tal(e))) for o,z in ((.14,-1.7),(0.,-.06),(.07,-.06),(.07,.05),(-.26,.05),(-.26,-.2))] for q,e,b in ((x,d,a),(X,D,A))]
    for j in range(5):
        p.face([V[j],U[j],U[j+1],V[j+1]],'Eisbrecher' if j == 0 else 'Werkstein')
p.draw('Donaulände',0,0,0)

# --- The Stone Bridge -------------------------------------------------------------------------------------------------
group('10  •  Steinerne Brücke')
FELD = LANG/BÖGEN
PFEILER = [i*FELD for i in range(1,BÖGEN)]


def bruckmandl(q, u, v, w):
    """The little man on the crest of the parapet, sitting on the gable of his house and shading his eyes."""
    s = Teil(q,u,v,w,pi/2)
    s.block(0,0,.09,.24,.24,.18,'Werkstein')
    s.block(0,0,.3,.17,.17,.26,'Werkstein')
    sattel(s,.2,.2,.42,.1,'Werkstein','Werkstein',.02,pi/2,ort='Werkstein')
    s.vertical(0,.0,.5,.66,.04,'Bildstein',.05,n=6)
    s.vertical(0,.0,.66,.76,.032,'Bildstein',.034,n=6)
    for t in (-1,1):
        s.tube((t*.03,-.01,.52),(t*.06,-.1,.42),.024,'Bildstein',.018,5)
    s.tube((.05,0,.64),(.06,-.07,.73),.018,'Bildstein',n=4)
    s.tube((-.05,0,.64),(-.09,-.02,.54),.018,'Bildstein',n=4)


def brücke(p):
    """Fifteen arches on thick piers, each pier on a boat-shaped footing that splits the current."""
    q, bögen = Teil(p,*NORD,0.,KURS), []
    for i in range(BÖGEN):
        r = .72+.05*sin(pi*(i+.5)/BÖGEN)
        bögen.append(((i+.5)*FELD,r,-1.5,PEGEL+.14))
    ort = lambda u,t,w: (u,-BREIT+2*BREIT*t,w)
    bogenwand(q,ort,-1.4,LANG+.1,-1.5,lambda u: bahn(u)-.05,bögen,'Brückenstein','Eisbrecher',rück='Brückenstein',ring=(.13,-.014,'Werkstein'),n=12)
    us = np.linspace(-1.4,LANG+.1,44)
    for a,b in zip(us,us[1:]):
        q.face([(a,-BREIT,bahn(a)),(b,-BREIT,bahn(b)),(b,BREIT,bahn(b)),(a,BREIT,bahn(a))],'Brückenpflaster')
    for s in (-1,1):                                # cornice, parapet and coping; a gap on the near side for the ramp
        for l,r in (((-1.3,RAMPE-.42),(RAMPE+.42,LANG+.02)) if s < 0 else ((-1.3,LANG+.02),)):
            t = np.linspace(l,r,max(2,round((r-l)/1.4)))
            balken(q,[(float(u),s*(BREIT-.03),bahn(u)-.012) for u in t],.1,.23,'Brückenstein')
            balken(q,[(float(u),s*(BREIT-.03),bahn(u)+.215) for u in t],.15,.05,'Werkstein')
        balken(q,[(float(u),s*(BREIT+.01),bahn(u)-.1) for u in np.linspace(-1.35,LANG+.05,24)],.12,.07,'Werkstein')
    for i,u in enumerate(PFEILER):
        b, oben = FELD/2-.74, PEGEL+.92
        for s in (-1,1):                            # cutwaters with pointed caps
            spitze = [(u-b,s*BREIT),(u+b,s*BREIT),(u,s*(BREIT+.42))][::1 if s > 0 else -1]
            rings(q,[[(x,y,z) for x,y in spitze] for z in (-1.5,oben)],'Brückenstein',caps=False)
            for j in range(3):
                a, c = spitze[j], spitze[(j+1)%3]
                q.face([(*a,oben),(*c,oben),(u,s*BREIT,oben+.34)],'Werkstein')
        if not 4 <= i <= 5:                         # the footings, not on the island
            c, e = .56, BREIT+.16
            form = lambda k, z: [(u-c*k,-e,z),(u-.3*c*k,-e-.62*k,z),(u,-e-.95*k,z),(u+.3*c*k,-e-.62*k,z),(u+c*k,-e,z),(u+c*k,e,z),(u+.3*c*k,e+.7*k,z),(u,e+1.1*k,z),(u-.3*c*k,e+.7*k,z),(u-c*k,e,z)]
            rings(q,[form(1.04,-1.7),form(1.,PEGEL+.13),form(.9,PEGEL+.17),form(.62,PEGEL+.3)],'Eisbrecher')
    bruckmandl(q,LANG*.52,-BREIT+.02,bahn(LANG*.52)+.2)
    for i in range(1,BÖGEN,2):                      # lanterns on the parapet above the piers
        for s in ((-1,1) if i%4 == 1 else (-1,)):
            u = i*FELD
            if abs(u-RAMPE) > .7:
                x, d, z = q.ort(u,s*(BREIT-.03),bahn(u)+.26)
                laterne(p,x,d,z,.6,26. if s < 0 else 0.)
    return q


def rampe(p):
    """The stone ramp from the middle of the bridge down to the meadow of the island."""
    x, d, _ = Teil(p,*NORD,0.,KURS).ort(RAMPE,-BREIT)
    q = Teil(p,x,d,0.,KURS-pi/2)                    # u leads away from the bridge
    b, l = .4, 3.9
    hoch = lambda u: bahn(RAMPE)-.01-(bahn(RAMPE)+.38)*max(0.,(u-.25)/(l-.25))
    us = np.linspace(-.05,l,10)
    bogenwand(q,lambda u,t,w: (u,-b+2*b*t,w),0.,l,-.9,lambda u: hoch(u)-.02,[(.95,.42,-.88,-.33)],'Brückenstein','Eisbrecher',rück='Brückenstein',ring=(.09,-.012,'Werkstein'),n=8)
    for u,w in zip(us,us[1:]):
        q.face([(u,-b,hoch(u)),(w,-b,hoch(w)),(w,b,hoch(w)),(u,b,hoch(u))],'Brückenpflaster')
    for s in (-1,1):
        t = np.linspace(.12,l-.1,8)
        balken(q,[(float(u),s*(b-.02),hoch(u)-.012) for u in t],.09,.2,'Brückenstein')
        balken(q,[(float(u),s*(b-.02),hoch(u)+.185) for u in t],.13,.045,'Werkstein')
    return q


surface('Bildstein','ecdfc6',.8)
RAMPE = 5.5*FELD
p = city_parts()
steg = brücke(p)
rampe(p)
p.draw('Steinerne Brücke',0,0,0)

# --- Salt store, bridge tower and the sausage kitchen -----------------------------------------------------------------
group('11  •  Brückturm und Salzstadel')
plan = Plots()
ZIEGEL = 'Biber rot','Biber braun','Biber dunkel','Biber alt','Biber braun','Biber hell'


def eckquader(q, a, b, z0, z1, m='Werkstein', h=.13):
    """Alternating long and short stones on the corners of a body of 2a x 2b."""
    n = int((z1-z0)/h)
    for i in range(n):
        k, l = (.17,.1) if i%2 else (.1,.17)
        for s in (-1,1):
            for t in (-1,1):
                q.block(s*(a-k/2+.012),t*(b-l/2+.012),z0+(i+.5)*h,k,l,h-.02,m)


def brückturm(p, x, d, dreh):
    """The gate tower at the town end of the bridge: passage, saints, clock and a steep roof with a bell turret."""
    q, a, h = Teil(p,x,d,0.,dreh), .74, 3.45
    fuß = bahn(LANG)
    for t in (1,-1):                                # both fronts are pierced by the passage
        f = Teil(q,0.,0.,0.,0. if t > 0 else pi)
        bogenwand(f,lambda u,v,w: (u,-a+.42*v,w),-a,a,-1.,h,[(0.,.37,fuß-.02,fuß+.62)],'Turmputz','Innenwand',ring=(.1,-.02,'Werkstein'),n=10,spitzig=True)
    for t in (1,-1):
        Teil(q,0.,0.,0.,t*pi/2).face([(-a,-a,-1.),(a,-a,-1.),(a,-a,h),(-a,-a,h)],'Turmputz')
        q.face([(t*.37,-a+.42,fuß-.1),(t*.37,a-.42,fuß-.1),(t*.37,a-.42,fuß+1.3),(t*.37,-a+.42,fuß+1.3)][::1 if t < 0 else -1],'Innenwand')
    q.block(0.,0.,fuß-.06,.74,2*a+.1,.1,'Brückenpflaster')
    q.block(0.,0.,fuß+1.32,.8,1.2,.08,'Innenwand')
    eckquader(q,a,a,-.1,h-.1)
    rings(q,[rekt(a+.01,a+.01,1.72),rekt(a+.06,a+.06,1.76),rekt(a+.06,a+.06,1.81),rekt(a+.01,a+.01,1.84)],'Werkstein')
    rings(q,[rekt(a+.01,a+.01,h-.12),rekt(a+.11,a+.11,h-.02),rekt(a+.11,a+.11,h+.02)],'Werkstein')
    for f,b,aus,k in seiten(q,2*a,2*a):
        for z,us in ((1.98,(-.36,0.,.36)),(3.05,(-.42,0.,.42))) if k else ((1.98,(-.46,.46)),):
            for u in us:
                fenster(f,u,-aus,z,.15,.24,'Werkstein',2)
        if k == 0:                                  # towards the bridge: three figures under canopies and the clock
            for u,z in ((0.,1.95),(-.52,1.15),(.52,1.15)):
                f.block(u,-aus-.05,z-.03,.17,.12,.05,'Werkstein')
                lathe(f,u,-aus-.06,[(z,.055),(z+.12,.06),(z+.24,.045),(z+.3,.055),(z+.35,.03)],'Bildstein',7)
                f.vertical(u,-aus-.06,z+.34,z+.42,.03,'Bildstein',.03,n=6)
                rings(f,[rekt(.1,.05,z+.47,u,-aus-.05),rekt(.1,.05,z+.5,u,-aus-.05),rekt(.012,.012,z+.62,u,-aus-.05)],'Werkstein')
        if k in (0,1,3):
            r = .33 if k == 0 else .26
            zu = 2.88 if k == 0 else 2.55
            f.tube((0.,-aus+.01,zu),(0.,-aus-.03,zu),r+.05,'Gold',n=24)
            f.tube((0.,-aus,zu),(0.,-aus-.036,zu),r,'Zifferblatt',n=24)
            for i in range(12):
                c, s = cos(i*pi/6), sin(i*pi/6)
                f.block(.84*r*c,-aus-.041,zu+.84*r*s,.045,.008,.045,'Dunkel')
            f.tube((0.,-aus-.045,zu),(.2*r,-aus-.045,zu+.5*r),.016,'Dunkel',n=4)
            f.tube((0.,-aus-.045,zu),(-.62*r,-aus-.045,zu+.42*r),.012,'Dunkel',n=4)
    rings(q,[rekt(a+.14,a+.14,h-.0),rekt(a+.14,a+.14,h+.03),rekt(.46,.46,h+.72),rekt(.2,.04,h+1.42)],'Biber rot')
    for f,b,aus,k in seiten(q,2*a,2*a):
        gaube(f,0.,-aus-.02,h+.2,'Turmputz','Biber rot',0.,.3)
    lathe(q,0,0,[(h+1.34,.13),(h+1.6,.12)],'Weißer Stuck',8)
    for k in range(8):
        tafel(Teil(q,0,0,0.,k*pi/4),-.028,.028,h+1.44,h+1.57,-.128,'Schatten')
    lathe(q,0,0,[(h+1.6,.17),(h+1.68,.13),(h+1.76,.14),(h+1.84,.07),(h+2.02,.012)],'Kupfer',8)
    q.vertical(0,0,h+2.,h+2.1,.03,'Gold',n=7)
    return q


def gaube(q, u, v, z, m, dach, dreh=0., b=.24):
    """A dormer whose front stands at v and looks towards -v of its own axes."""
    f = Teil(q,u,v,z,dreh)
    f.face([(-b/2,0,0),(b/2,0,0),(b/2,0,.24),(0,0,.36),(-b/2,0,.24)],m)
    tafel(f,-b/2+.05,b/2-.05,.05,.22,-.012,'Fensterlicht' if wurf.random() < .3 else 'smoke')
    for s in (-1,1):
        e = [(s*b/2,0,0.),(s*b/2,.34,.3),(s*b/2,0,.24)]
        f.face(e if s > 0 else e[::-1],m)
        e = [(s*(b/2+.035),-.04,.215),(0,-.04,.385),(0,.42,.385),(s*(b/2+.035),.36,.215)]
        f.face(e[::-1] if s > 0 else e,dach)


def salzstadel(p, x, d, dreh, w=3.7, l=2.3, h=1.42, hoch=2.42):
    """The salt store: low white walls under a mountain of a roof with rows of tiny dormers."""
    q, a, b = Teil(p,x,d,0.,dreh), w/2, l/2
    rings(q,[rekt(a,b,-1.),rekt(a,b,h)],'Stadelputz',caps=False)
    rings(q,[rekt(a+.015,b+.015,-1.),rekt(a+.015,b+.015,.16)],'Werkstein',caps=False)
    rings(q,[rekt(a+.01,b+.01,h-.1),rekt(a+.07,b+.07,h-.01)],'Werkstein',caps=False)
    eckquader(q,a,b,.1,h-.12)
    for i in range(4):                              # gates for the carts, small windows between and above
        u = (i-1.5)*.92
        arch(q,u,-b-.012,0.,.5,.72,.25,'Werkstein',8)
        arch(q,u,-b-.02,0.,.4,.66,.2,'Holz',8)
        tafel(q,u-.012,u+.012,0.,.62,-b-.026,'Dunkel')
    for i in range(9):
        fenster(q,(i-4)*.4,-b,.98,.12,.17,'Werkstein',1)
    r = Teil(q,0.,0.,h)
    k = hoch/(b+.02)
    sattel(q,l,w,h,hoch,'Stadeldach','Stadelputz',.06,pi/2)
    for reihe,n in enumerate((9,9,8,8)):            # four rows of dormers on both slopes
        z = .22+.5*reihe
        for t in (0.,pi):
            f = Teil(r,0.,0.,0.,t)
            for i in range(n):
                u, v = (i-(n-1)/2)*(w-.35)/n, -(b-z/k)
                f.face([(u-.085,v-.02,z),(u+.085,v-.02,z),(u+.085,v-.02,z+.16),(u-.085,v-.02,z+.16)],'Holz')
                tafel(f,u-.055,u+.055,z+.03,z+.13,v-.03,'Fensterlicht' if (i*5+reihe*3)%11 == 0 else 'Dunkel')
                for s in (-1,1):
                    e = [(u+s*.085,v-.02,z),(u+s*.085,v+.16/k,z+.16),(u+s*.085,v-.02,z+.16)]
                    f.face(e if s > 0 else e[::-1],'Holz')
                f.face([(u-.12,v-.07,z+.145),(u+.12,v-.07,z+.145),(u+.12,v+.175,z+.362),(u-.12,v+.175,z+.362)],'Stadeldach')
    for t in (pi/2,-pi/2):                          # windows in the gables
        f = Teil(q,0.,0.,0.,t)
        for z,us in ((.98,(-.7,-.25,.25,.7)),(1.62,(-.6,-.2,.2,.6)),(2.12,(-.4,0.,.4)),(2.62,(-.2,.2)),(3.12,(0.,))):
            for u in us:
                fenster(f,u,-a,z,.13,.2,'Werkstein',1)
    for u in (-1.1,.75):
        q.block(u,.22,h+hoch-.05,.2,.16,.42,'Schornstein')
        q.block(u,.22,h+hoch+.17,.25,.21,.04,'Werkstein')
    plan.reserve(x,d,w+.1,l+.1,dreh,fixed=True)
    return q


def wurstkuchl(p, x, d, dreh):
    """The tiny sausage kitchen on the quay, with its smoking chimney."""
    q = Teil(p,x,d,0.,dreh,1.18)
    rings(q,[rekt(.62,.36,-.4),rekt(.62,.36,.56)],'Putz creme',caps=False)
    sattel(q,.72,1.24,.56,.42,'Biber alt','Putz creme',.09,pi/2)
    for i,u in enumerate((-.42,-.08,.3)):
        fenster(q,u,-.36,.2,.15,.2,'Lack grün',2,'Schaufenster')
        for s in (-1,1):
            tafel(q,u+s*.125-.03,u+s*.125+.03,.18,.42,-.378,'Lack grün')
    tafel(q,.44,.57,0.,.42,-.372,'Lack grün')
    q.block(.18,.1,1.,.24,.22,.72,'Schornstein')
    q.block(.18,.1,1.37,.3,.28,.05,'Werkstein')
    rings(q,[rekt(.3,.22,-.4,.96,.12),rekt(.3,.22,.46,.96,.12)],'Putz weiß',caps=False)
    q.face([(.62,-.18,.44),(1.32,-.18,.44),(1.32,.36,.66),(.62,.36,.66)],'Biber alt')
    plan.reserve(x+.2,d,2.4,1.2,dreh,fixed=True)
    return q.ort(.18,.1,1.4)


TURM, STADEL = (1.72,-.62,-.2), (-1.42,-.42,-.2)
p = city_parts()
brückturm(p,*TURM)
q = Teil(p,*TURM[:2],0.,TURM[2])                    # the wide arch beside the tower, cut later for the traffic
bogenwand(q,lambda u,t,w: (u,-.3+.5*t,w),.7,2.1,-.8,1.42,[(1.36,.46,-.04,.5)],'Turmputz','Innenwand',rück='Turmputz',ring=(.08,-.02,'Werkstein'),n=10)
q.block(1.4,-.05,1.44,1.42,.62,.06,'Werkstein')
q.face([(.7,-.4,1.47),(2.1,-.4,1.47),(2.1,-.05,1.68),(.7,-.05,1.68)],'Biber rot')
q.face([(2.1,.3,1.47),(.7,.3,1.47),(.7,-.05,1.68),(2.1,-.05,1.68)],'Biber rot')
p.draw('Brückturm',0,0,0)
plan.reserve(TURM[0]+.5,TURM[1],3.2,1.7,TURM[2],fixed=True)
p = city_parts()
salzstadel(p,*STADEL)
p.draw('Salzstadel',0,0,0)
p = city_parts()
rauch = wurstkuchl(p,-4.75,-.62,-.24)
p.draw('Wurstkuchl',0,0,0)
bd.plume('Wurstkuchl',*rauch,1.5,mouth=.08,lean=-.35,wide=.15,haze=.1,seed=3,paint=False)

# --- The cathedral ----------------------------------------------------------------------------------------------------
group('12  •  Dom')
DOM, DOMHÖHE = (-4.95,8.3,.82), .42                 # the middle of its west front, its turn and the level of its floor
C8, T8 = cos(pi/8), sin(pi/8)/cos(pi/8)


def fiale(q, u, v, z, b, h, m='Domstein'):
    """A pinnacle: shaft, four little gables and a crocketed spire."""
    q.block(u,v,z+.2*h,b,b,.4*h,m)
    rings(q,[rekt(.72*b,.72*b,z+.4*h,u,v),rekt(.72*b,.72*b,z+.44*h,u,v),rekt(.42*b,.42*b,z+.5*h,u,v),rekt(.05*b,.05*b,z+h,u,v)],'Domhelm')


def maßwerk(f, u, y, z, w, h, licht='smoke', tief='Schatten'):
    """A tall pointed window with a moulded surround, two lights and a circle."""
    spitz(f,u,y-.01,z-.04,w+.12,h+.12,'Domhelm')
    spitz(f,u,y-.02,z,w,h,licht)
    f.block(u+.04*w,y-.026,z+.36*h,.035,.02,.72*h,'Domhelm')     # a little off the middle, or the baker drops the glass
    r = .2*w
    for i in range(8):
        a, b = tau*i/8, tau*(i+1)/8
        f.tube((u+r*cos(a),y-.03,z+.8*h+r*sin(a)),(u+r*cos(b),y-.03,z+.8*h+r*sin(b)),.016,'Domhelm',n=3)


def turmhelm(t, z0, z1, R):
    """An openwork spire: eight ribs with crockets, rings and tracery. The sky shows through."""
    lado = lambda z: .035+(R-.035)*(z1-z)/(z1-z0)   # its distance from the axis to a flat side
    punkt = lambda u,z: (u,-lado(z),z)
    zs = [z0+(z1-z0)*k for k in (0.,.17,.33,.475,.605,.72,.82,.905)]
    for k in range(8):
        f, g = Teil(t,0,0,0.,k*pi/4), Teil(t,0,0,0.,k*pi/4+pi/8)
        for a,c in ((0.,.35),(.35,.7),(.7,1.)):     # a rib
            a, c = z0+(z1-z0)*a, z0+(z1-z0)*c
            g.tube((0,-lado(a)/C8,a),(0,-lado(c)/C8,c),.052-.034*(a-z0)/(z1-z0),'Domhelm',.052-.034*(c-z0)/(z1-z0),n=5)
        for i in range(12):                         # and its crockets
            z = z0+(z1-z0)*(.04+.9*i/12)
            e = .062-.0032*i
            g.block(0,-lado(z)/C8-.035,z,.6*e,e,.9*e,'Domhelm')
        for i,(a,c) in enumerate(zip(zs,zs[1:])):
            r, s = lado(a), lado(c)
            f.tube((-r*T8,-r,a),(r*T8,-r,a),.026-.0016*i,'Domhelm',n=4)
            if i < 5:
                for e in (-1,1):                    # crossed bars, a star in every field
                    f.tube(punkt(e*.92*r*T8,a),punkt(-e*.92*s*T8,c),.018-.0014*i,'Domhelm',n=3)
    lathe(t,0,0,[(z1-.12,.03),(z1-.02,.028),(z1+.03,.085),(z1+.08,.085),(z1+.11,.03),(z1+.16,.06),(z1+.2,.045),(z1+.3,.008)],'Domhelm',8)


def domturm(q, u, v, a=.5):
    """One of the two west towers: three square storeys, an open octagon and the spire."""
    t, stufen = Teil(q,u,v), (1.3,2.5,3.72)
    t.block(0,0,1.36,2*a,2*a,4.72,'Domstein')
    for z in stufen:
        rings(t,[rekt(a+.01,a+.01,z-.07),rekt(a+.07,a+.07,z-.02),rekt(a+.07,a+.07,z+.02),rekt(a+.01,a+.01,z+.05)],'Domhelm')
    for s in (-1,1):                                # stepped buttresses on the corners
        for e in (-1,1):
            for z0,z1,b,o in ((-1.,1.3,.3,.1),(1.3,2.5,.25,.07),(2.5,3.72,.2,.05)):
                t.block(s*(a-.06+o/2),e*(a-.06+o/2),(z0+z1)/2,b,b,z1-z0-.004,'Domstein')
            fiale(t,s*(a-.04),e*(a-.04),3.72,.17,1.06)
    for f,b,aus,k in seiten(t,2*a,2*a):
        if k in (1,2):                              # these two sides look away from the viewer
            continue
        maßwerk(f,0.,-aus,1.52,.36,.82)
        for e in (-.15,.15):
            maßwerk(f,e,-aus,2.7,.2,.86,'Schatten')
        for i in range(5):                          # a pierced gallery
            f.block((i-2)*.19,-aus-.045,3.85,.035,.04,.2,'Domhelm')
        f.block(0.,-aus-.045,3.96,2*a+.12,.055,.04,'Domhelm')
    lathe(t,0,0,[(3.7,.43/C8),(4.94,.41/C8)],'Domstein',8,pi/8)
    for k in range(8):
        f = Teil(t,0,0,0.,k*pi/4)
        spitz(f,0.,-.428,3.95,.21,.9,'Domhelm')
        spitz(f,0.,-.436,3.98,.15,.82,'Schatten')
        f.face([(-.17,-.45,4.72),(.17,-.45,4.72),(0.,-.45,5.12)],'Domhelm')      # gables round the foot of the spire
        f.face([(.17,-.445,4.72),(-.17,-.445,4.72),(0.,-.445,5.12)],'Domhelm')
        fiale(Teil(t,0,0,0.,k*pi/4+pi/8),0.,-.46,4.62,.075,.62,'Domhelm')
    lathe(t,0,0,[(4.88,.41/C8),(4.93,.46/C8),(4.98,.46/C8),(5.,.4/C8)],'Domhelm',8,pi/8)
    turmhelm(t,4.98,7.62,.36)


def dom():
    p = city_parts()
    q = Teil(p,*DOM[:2],float(tal(DOM[1]))+DOMHÖHE,DOM[2])
    s = 'Domstein'
    for u in (-.97,.97):
        domturm(q,u,.52)
    # The middle of the west front: portal, great window, gable and the turret with the acorn.
    q.block(0.,.42,.9,1.,.7,3.8,s)
    f = Teil(q,0.,.07)
    spitz(f,0.,-.012,-.2,.62,1.24,'Domhelm')
    spitz(f,0.,-.02,-.2,.46,1.08,'Schatten')
    maßwerk(f,0.,0.,1.5,.6,1.16,'Fensterlicht')
    polygon(f,[(-.5,2.78),(.5,2.78),(.13,3.8),(-.13,3.8)],-.03,.2,s)
    maßwerk(f,0.,-.03,2.9,.24,.5,'Schatten')
    for t in (-1,1):
        zug(f,[(t*.52,-.04,2.78),(t*.14,-.04,3.82)],.035,'Domhelm',4)
        fiale(f,t*.46,.02,2.72,.13,.8)
    lathe(f,0.,.06,[(3.78,.13),(4.14,.12),(4.16,.16),(4.26,.13),(4.62,.012)],'Domhelm',8)
    # Nave and choir under one steep roof, aisles, transept.
    q.block(0.,3.5,.76,1.12,5.4,3.52,s)
    lathe(q,0.,6.2,[(-1.,.56/C8),(2.52,.56/C8)],s,8,pi/8,caps=False)
    k = 1.02/.56
    for t in (-1,1):                                # its ridge ends above the choir, where the roof is hipped
        r = [(t*.64,.8,2.52-.08*k),(t*.64,6.2,2.52-.08*k),(0.,6.2,3.54),(0.,.8,3.54)]
        q.face(r if t > 0 else r[::-1],'Domdach')
    rand_ = [(.64*cos(a),6.2+.64*sin(a)) for a in (0.,pi/4,pi/2,3*pi/4,pi)]
    for (a,b),(c,e) in zip(rand_,rand_[1:]):
        q.face([(a,b,2.52-.08*k),(c,e,2.52-.08*k),(0.,6.2,3.54)],'Domdach')
    for t in (-1,1):
        q.block(t*.94,2.9,.14,.66,4.2,2.28,s)      # the aisles
        q.face([(t*1.32,.8,1.25),(t*1.32,5.05,1.25),(t*.55,5.05,1.62),(t*.55,.8,1.62)][::t],'Domdach')
        f = Teil(q,0.,0.,0.,t*pi/2)
        for i in range(9):                          # bays: window below, window above, buttress and flying arch
            v = 1.08+.53*i
            y = t*v
            if i < 8 and i not in (5,):
                maßwerk(f,y+t*.26,-1.27,.25,.26,.78,'smoke' if i%2 else 'Fensterlicht')
                maßwerk(f,y+t*.26,-.56,1.72,.26,.68,'smoke' if i%3 else 'Fensterlicht')
            if i < 8:
                f.block(y,-1.36,.28,.12,.24,2.56,s)
                fiale(f,y,-1.4,1.5,.12,.72)
                f.face([(y-.03,-1.36,1.62),(y+.03,-1.36,1.62),(y+.03,-.56,2.22),(y-.03,-.56,2.22)],'Domhelm')
                for g in (-1,1):
                    e = [(y+g*.03,-1.36,1.5),(y+g*.03,-.56,1.98),(y+g*.03,-.56,2.22),(y+g*.03,-1.36,1.62)]
                    f.face(e if g > 0 else e[::-1],s)
        f.block(t*3.5,-.56,2.56,5.4,.07,.05,'Domhelm')
        f.block(t*3.4,-.68,.76,.92,1.36,3.52,s)     # the transept and its gable
        for g in (-1,1):
            r = [(t*3.4+g*.53,-1.42,2.46),(t*3.4+g*.53,0.,2.46),(t*3.4,0.,3.46),(t*3.4,-1.42,3.46)]
            f.face(r if g > 0 else r[::-1],'Domdach')
        f.face([(t*3.4-.46,-1.36,2.52),(t*3.4+.46,-1.36,2.52),(t*3.4,-1.36,3.4)],s)
        maßwerk(f,t*3.4,-1.36,.7,.46,1.5,'Fensterlicht')
        for g in (-.44,.44):
            fiale(f,t*3.4+g,-1.38,2.4,.15,.86)
    for k in range(1,6):                            # the choir: tall windows between buttresses
        f = Teil(q,0.,6.2,0.,k*pi/4+pi/4)
        maßwerk(f,0.,-.56,.6,.24,1.7,'Fensterlicht' if k%2 else 'smoke')
        g = Teil(q,0.,6.2,0.,k*pi/4+pi/8)
        g.block(0.,-.68,.7,.11,.2,3.4,s)
        fiale(g,0.,-.7,2.38,.12,.62)
    lathe(q,0.,3.4,[(3.4,.09),(3.72,.08),(3.75,.12),(4.45,.01)],'Kupfer',8)
    t = Teil(q,-1.62,4.35)                          # an older square tower on the north side
    t.block(0,0,.95,.56,.56,3.9,'Turmstein')
    walm(t,.56,.56,2.9,.42,'Biber braun',.05)
    for f,b,aus,k in seiten(t,.56,.56):
        for z in (1.5,2.3):
            for u in (-.09,.09):
                arch(f,u,-aus-.012,z,.12,.3,.06,'Schatten',5)
    p.draw('Dom St. Peter',0,0,0)
    x, d, _ = Teil(None,*DOM[:2],0.,DOM[2]).ort(0.,3.3)
    plan.reserve(x,d,3.5,7.6,DOM[2],fixed=True)
    return q


dom()

# --- The old town -----------------------------------------------------------------------------------------------------
group('13  •  Altstadt')
STOCK = .44                                         # the height of a storey
FARBEN = ('Putz creme','Putz ocker','Putz rosa','Putz grün','Putz sand','Putz weiß','Putz gelb','Putz ocker','Putz lachs','Putz creme','Putz grün','Putz rosa','Putz grau','Putz blau','Putz sand')
LÄDEN = ('4f6b58','7b8f86','8a4f3f','5f6f7c','a08a6c')
bauten, häuser = [], Random(1146)


def fassade(f, w, y, n, g, ab, laden, läden, achse, fein):
    """Windows in rows, some with shutters, over a ground floor with shops. ab is the first storey that can be seen."""
    m = max(2,round((w-.12)/achse))
    t = (w-.14)/m
    b, hoch = min(.17,.42*t), g*.56
    for k in range(max(1,ab),n):
        for i in range(m):
            u, z = (i-(m-1)/2)*t, k*g+.1+.16*g
            fenster(f,u,y,z,b,hoch if k < n-1 or n < 4 else .78*hoch,'Weißer Stuck',fein)
            if läden:
                for s in (-1,1):
                    tafel(f,u+s*(b/2+.055)-.034,u+s*(b/2+.055)+.034,z-.01,z+(hoch if k < n-1 or n < 4 else .78*hoch)+.01,y-.018,läden)
    if ab > 0:
        return
    tür = häuser.randrange(m)
    for i in range(m):
        u = (i-(m-1)/2)*t
        if laden:
            arch(f,u,y-.012,0.,.64*t,.8*g,min(.3*t,.3*g),'Dunkel' if i == tür else 'Schaufenster',6)
        elif i != tür:
            fenster(f,u,y,.26*g,b,hoch,'Weißer Stuck',fein)
        if i == tür:
            arch(f,u,y-.02,0.,.42*t,.7*g,.2*t,'Holz',6)
    if laden and häuser.random() < .5:              # an awning
        u0, u1, m_ = -w/2+.12, w/2-.12, häuser.choice(('Tuch rot','Tuch gelb','Tuch grün','Tuch weiß'))
        f.face([(u0,y-.26,.8*g),(u1,y-.26,.8*g),(u1,y-.02,.98*g),(u0,y-.02,.98*g)],m_)
        f.face([(u0,y-.02,.96*g),(u1,y-.02,.96*g),(u1,y-.26,.78*g),(u0,y-.26,.78*g)],m_)


def haus(p, x, d, z, dreh, w, l, n, putz, form='traufe', ab=0, seite=True, laden=True, fein=1, g=STOCK, dach=None, steil=1., rück=False):
    """A town house under a steep tiled roof. rück adds windows at the back."""
    q = Teil(p,x,d,z,dreh)
    a, b, h = w/2, l/2, n*g+.1
    dach, läden = dach or häuser.choice(ZIEGEL), häuser.choice(LÄDEN) if häuser.random() < .4 and fein else None
    rings(q,[rekt(a,b,-.6),rekt(a,b,h)],putz,caps=False)
    rings(q,[rekt(a+.008,b+.008,-.6),rekt(a+.008,b+.008,.13)],'Werkstein',caps=False)
    rings(q,[rekt(a+.008,b+.008,h-.07),rekt(a+.045,b+.045,h-.01)],'Weißer Stuck',caps=False)
    fassade(q,w,-b,n,g,ab,laden,läden,.42,fein)
    if seite:                                       # the side towards the setting sun
        fassade(Teil(q,0.,0.,0.,pi/2),l,-a,n,g,max(1,ab),False,None,.52,fein)
    if rück:
        fassade(Teil(q,0.,0.,0.,pi),w,-b,n,g,ab,False,läden,.5,fein)
    if form in ('giebel','stufen'):                 # a gable to the street, plain or stepped
        k = .82*w*steil
        sattel(q,w,l,h,k,dach,putz,.0 if form == 'stufen' else .07)
        if form == 'stufen':
            for y in (-b,b):
                stufe = max(4,round(w/.3))
                for i in range(stufe):
                    e = a*(1-i/stufe)+.02
                    q.block(0,y+(.03 if y < 0 else -.03),h+k*(i+.5)/stufe+.02,2*e,.09,k/stufe-.004,putz)
                    q.block(0,y+(.03 if y < 0 else -.03),h+k*(i+1)/stufe+.031,2*e+.03,.12,.024,'Werkstein')
        y = -b-.02 if form == 'stufen' else -b
        for i in range(2 if w > 1.5 else 1):
            fenster(q,(i-.5)*.44 if w > 1.5 else 0.,y,h+.14,.15,.22,'Weißer Stuck',fein)
        fenster(q,0.,y,h+.48*k,.12,.17,'Weißer Stuck',fein)
        if häuser.random() < .7:
            gaube(q,a*.66,-.1*l,h+.3*k,putz,dach,pi/2)
    elif form == 'walm':
        walm(q,w,l,h-.01,.7*l*steil,dach,.09,steil=.7)
        for i in range(2 if w > 1.8 else 1):
            gaube(q,(i-.5)*.7 if w > 1.8 else 0.,-b+.1,h+.12,putz,dach)
    else:                                           # the ridge runs along the street, dormers in one row or two
        k = .74*l*steil
        sattel(q,l,w,h,k,dach,putz,.07,pi/2)
        m = häuser.choice((1,2,2,3,3)) if w > 1.5 else häuser.choice((1,1,2))
        for i in range(m):
            gaube(q,((i+.5)/m-.5)*(w-.2),-b*.72,h+.29*k,putz,dach)
        if w > 1.5 and häuser.random() < .5:
            for i in range(m-1 or 1):
                gaube(q,((i+1)/m-.5)*(w-.2) if m > 1 else 0.,-b*.4,h+.61*k,putz,dach,0.,.18)
        if seite:
            f = Teil(q,0.,0.,0.,pi/2)
            for u in (-.24,.24):
                fenster(f,u,-a,h+.14,.13,.22,'Weißer Stuck',fein)
            fenster(f,0.,-a,h+.55*k,.12,.18,'Weißer Stuck',fein)
    for i in range(1+(w > 1.9)):
        u, v = (häuser.uniform(-.62,.62) if w <= 1.9 else (-1)**i*häuser.uniform(.3,.62))*a, häuser.uniform(.05,.4)*b
        hoch = {'giebel':.82*w,'stufen':.82*w}.get(form,.74*l)*steil
        q.block(u,v,h+.8*hoch,.2,.16,.62,'Schornstein')
        q.block(u,v,h+.8*hoch+.32,.25,.21,.04,'Werkstein')
    return q


def geschlechterturm(p, x, d, z, dreh, w, h, putz, kopf='zinnen', reihen=5):
    """A medieval family tower: bare walls below, twin round windows above, battlements or a low tiled cap."""
    q, a = Teil(p,x,d,z,dreh), w/2
    rings(q,[rekt(a,a,-.6),rekt(a,a,h)],putz,caps=False)
    eckquader(q,a,a,.1,h-.05,h=.16)
    g = (h-.3)/reihen
    for f,b,aus,k in seiten(q,w,w):
        if k not in (0,1):
            continue
        for i in range(1,reihen):
            z0, paar = .1+i*g+.12*g, i >= reihen-2
            for u in (-.13*w,.13*w) if paar else (0.,):
                arch(f,u,-aus-.012,z0,.2*w+.05,.62*g+.05,.1*w,'Werkstein',6)
                arch(f,u,-aus-.02,z0+.02,.2*w-.01,.62*g,.09*w,wurf.choice(('Schatten','smoke','Fensterlicht')),6)
    if kopf == 'zinnen':
        rings(q,[rekt(a+.01,a+.01,h-.08),rekt(a+.06,a+.06,h),rekt(a+.06,a+.06,h+.1),rekt(a-.02,a-.02,h+.1)],putz)
        for f,b,aus,k in seiten(q,w,w):
            m = max(3,round(w/.3))
            for i in range(m):
                f.block((i-(m-1)/2)*(w+.02)/(m-.3),-aus-.01,h+.2,.13,.1,.2,putz)
        walm(q,w-.24,w-.24,h+.1,.32*w,'Biber alt',.02)
    else:
        rings(q,[rekt(a+.01,a+.01,h-.08),rekt(a+.07,a+.07,h-.01)],'Werkstein',caps=False)
        walm(q,w,w,h,(.75 if kopf == 'zelt' else .4)*w,'Biber braun',.1)
        q.vertical(0,0,h+.4*w,h+(.75 if kopf == 'zelt' else .4)*w+.16,.02,'Gold',.012,n=5)
    plan.reserve(x,d,w+.1,w+.1,dreh,fixed=True)
    return q


def rathaus(x, d, dreh):
    """The old town hall: its tall square tower, the hall of the Diet with an oriel, a stepped gable."""
    p, z = city_parts(), float(boden(x,d))
    q = Teil(p,x,d,z,dreh)
    a, h = .56, 3.75
    rings(q,[rekt(a,a,-.6),rekt(a,a,h)],'Putz ocker',caps=False)
    eckquader(q,a,a,.1,h-.1)
    for w in (1.1,2.05,2.95):
        rings(q,[rekt(a+.01,a+.01,w),rekt(a+.05,a+.05,w+.04),rekt(a+.01,a+.01,w+.09)],'Werkstein',caps=False)
    for f,b,aus,k in seiten(q,2*a,2*a):
        for w in (1.4,2.3):
            fenster(f,0.,-aus,w,.2,.32,'Werkstein',2)
        for u in (-.17,.17):
            arch(f,u,-aus-.012,3.12,.26,.5,.13,'Werkstein',7)
            arch(f,u,-aus-.02,3.15,.18,.43,.09,'Schatten',7)
        if k in (0,1):
            f.tube((0.,-aus+.01,2.72),(0.,-aus-.03,2.72),.19,'Gold',n=18)
            f.tube((0.,-aus,2.72),(0.,-aus-.036,2.72),.16,'Zifferblatt',n=18)
            f.block(.0,-aus-.041,2.77,.018,.008,.1,'Dunkel')
            f.block(.04,-aus-.041,2.72,.08,.008,.018,'Dunkel')
    rings(q,[rekt(a+.01,a+.01,h-.1),rekt(a+.1,a+.1,h-.02),rekt(a+.1,a+.1,h+.02)],'Werkstein')
    rings(q,[rekt(a+.13,a+.13,h),rekt(a+.13,a+.13,h+.03),rekt(.3,.3,h+.5),rekt(.03,.03,h+1.02)],'Biber rot')
    q.vertical(0,0,h+.95,h+1.3,.02,'Gold',.01,n=5)
    q.block(.0,0,h+1.22,.16,.012,.09,'Gold')
    haus(p,*q.ort(1.55,.25)[:2],z,dreh,1.9,1.6,2,'Putz ocker','stufen',0,True,False,1,g=.62,dach='Biber braun')
    haus(p,*q.ort(-1.35,.35)[:2],z,dreh,1.5,1.5,3,'Putz creme','traufe',0,True,True,1,dach='Biber alt')
    p.draw('Altes Rathaus',0,0,0)
    for u,w,l in ((0.,1.2,1.2),(1.55,2.,1.8),(-1.35,1.6,1.7)):
        plan.reserve(*q.ort(u,.25 if u else 0.)[:2],w,l,dreh,fixed=True)


def pfarrkirche(name, x, d, dreh, k=1., putz='Putz weiß', dach='Biber braun', türme=2, kopf='haube'):
    """A town church with one tower or two at its front."""
    p = city_parts()
    q = Teil(p,x,d,float(boden(x,d)),dreh,k)
    q.block(0.,1.6,.55,1.3,2.6,2.3,putz)
    sattel(q,1.3,2.6,1.7,1.05,dach,putz,.05,v=1.6)
    for t in (-1,1):
        f = Teil(q,0.,0.,0.,t*pi/2)
        for i in range(4):
            arch(f,t*(.75+.55*i),-.662,.45,.24,.95,.12,'Fensterlicht' if i%2 else 'smoke',6)
    for u in ((-.62,.62) if türme == 2 else (0.,)):
        t = Teil(q,u,.25)
        rings(t,[rekt(.34,.34,-.6),rekt(.33,.33,2.9)],putz,caps=False)
        for z in (1.1,2.05,2.84):
            rings(t,[rekt(.34,.34,z),rekt(.39,.39,z+.04),rekt(.34,.34,z+.09)],'Werkstein',caps=False)
        for f,b,aus,j in seiten(t,.67,.67):
            arch(f,0.,-aus-.014,2.24,.22,.48,.11,'Schatten',6)
            arch(f,0.,-aus-.014,1.35,.13,.36,.06,'smoke',6)
        if kopf == 'haube':
            lathe(t,0,0,[(2.9,.42),(2.98,.42),(3.1,.33),(3.24,.17),(3.3,.15),(3.5,.14),(3.52,.2),(3.62,.15),(3.74,.05),(4.05,.008)],'Kupfer',8,pi/8)
        else:
            rings(t,[rekt(.42,.42,2.88),rekt(.42,.42,2.92),rekt(.02,.02,2.92+(1.25 if kopf == 'nadel' else .6))],dach)
    p.draw(name,0,0,0)
    c = q.ort(0.,1.3)
    plan.reserve(c[0],c[1],2.*k,3.6*k,dreh,fixed=True)


def glockenturm(x, d, dreh):
    """The free-standing bell tower of St. Emmeram: pale storeys with niches and a low cap."""
    p, z = city_parts(), float(boden(x,d))
    q = Teil(p,x,d,z,dreh)
    for i in range(5):
        a, u, o = .56-.02*i, .9*i-.3*(i == 0), .9*(i+1)
        rings(q,[rekt(a,a,u),rekt(a,a,o)],'Turmstein',caps=False)
        rings(q,[rekt(a+.01,a+.01,o-.07),rekt(a+.07,a+.07,o-.01),rekt(a+.07,a+.07,o+.02),rekt(a,a,o+.03)],'Werkstein')
        for f,b,aus,k in seiten(q,2*a,2*a):
            if k in (0,1,3) and i:
                for s in (-.2,.2):
                    arch(f,s,-aus-.012,.9*i+.2,.23,.52,.115,'Werkstein',6)
                    arch(f,s,-aus-.02,.9*i+.22,.17,.46,.085,'Schatten' if i > 2 else 'Innenwand',6)
                    if i < 3:
                        lathe(f,s,-aus-.03,[(.9*i+.24,.04),(.9*i+.42,.045),(.9*i+.54,.03),(.9*i+.6,.02)],'Bildstein',6)
    rings(q,[rekt(.62,.62,4.52),rekt(.62,.62,4.55),rekt(.3,.3,4.86),rekt(.03,.03,5.35)],'Domdach')
    q.vertical(0,0,5.3,5.6,.02,'Gold',.01,n=5)
    haus(p,*q.ort(-1.9,.6)[:2],z,dreh+.05,2.6,1.7,3,'Putz creme','walm',1,True,False,1,g=.5,dach='Biber rot')
    p.draw('St. Emmeram',0,0,0)
    plan.reserve(x,d,1.4,1.4,dreh,fixed=True)
    plan.reserve(*q.ort(-1.9,.6)[:2],2.8,1.9,dreh,fixed=True)


rathaus(5.75,7.4,-.3)
pfarrkirche('Neupfarrkirche',2.95,13.2,.35,.9)
pfarrkirche('Niedermünster',-10.6,8.4,-.5,.86,'Turmstein','Biber braun',2,'zelt')
pfarrkirche('Dreieinigkeitskirche',11.8,11.6,-.4,.95,'Putz gelb','Biber rot',1,'zelt')
pfarrkirche('Karmelitenkirche',-14.2,12.4,.5,.9,'Putz rosa','Biber alt',2,'haube')
pfarrkirche('Schottenkirche',17.6,6.6,-.6,.9,'Turmstein','Biber braun',2,'zelt')
glockenturm(8.75,14.2,-.28)
p = city_parts()
for x,d,w,h,m,kopf,n in ((3.95,8.9,.86,4.55,'Putz sand','flach',8),(-.55,4.7,.82,3.35,'Turmstein','zinnen',5),(3.35,2.95,.78,3.25,'Putz ocker','zelt',5),(1.05,9.8,.84,3.8,'Putz rosa','zinnen',6),(8.45,5.1,.8,3.3,'Turmstein','zelt',5),
        (7.7,10.6,.8,3.7,'Putz creme','zinnen',6),(12.6,4.1,.84,3.5,'Putz lachs','zinnen',5),(-2.6,12.4,.8,3.7,'Putz ocker','zelt',6),(-12.1,5.9,.8,3.2,'Putz ocker','zinnen',5),(15.6,10.,.86,3.8,'Turmstein','flach',6),(-17.4,10.6,.8,3.2,'Putz creme','zelt',5)):
    geschlechterturm(p,x,d,float(boden(x,d)),-.2+wurf.uniform(-.06,.06),w,h,m,kopf,n)
p.draw('Geschlechtertürme',0,0,0)

plan.reserve(-2.55,6.9,2.2,2.3,.5,fixed=True)       # the square before the cathedral
plan.reserve(7.6,7.7,1.5,2.2,-.3,fixed=True)        # the market beside the town hall
plan.reserve(.35,1.9,.75,3.6,-.2,fixed=True)        # the lane that goes on behind the gate


def setzen(x, d, a, w, l, reihe, eng):
    """Remember a house where the ground is free."""
    if d > GRENZE-.8 or STADT.nah(x,d)[0] > -1.9 or not sicht(x,d,1.8) or not plan.fits(x,d,w-.02+eng,l+.06+eng,a):
        return False
    plan.reserve(x,d,w-.02,l+.06,a,fixed=True)
    n = häuser.choice((3,4,4,3)) if reihe == 0 else häuser.choice((3,3,2,4))
    if -11. < x < -2.8 and d < 8.5:                 # low roofs before the cathedral
        n = 2
    bauten.append((reihe,x,d,a,w,l,n))
    return True


for reihe in range(9):
    s, zahl, o = 0., 0, 1.62+1.+2.5*reihe
    while s < STADT.lang-.4:
        w = häuser.choice((1.3,1.5,1.7,1.9,2.2))
        x, d, a = STADT.bei(s+w/2,-o)
        l = häuser.uniform(1.8,2.05)
        if not setzen(x,d,a+pi+häuser.uniform(-.03,.03),w,l,reihe,0.):
            s += .3
            continue
        zahl += 1
        s += w+(.5 if zahl%4 == 0 else .02)
for o in np.arange(3.,18.,.5):                      # smaller houses in what is left over
    for s in np.arange(.5,STADT.lang-.4,.5):
        x, d, a = STADT.bei(float(s),-float(o))
        for w,l in ((1.8,1.6),(1.3,1.45)):
            if setzen(x,d,a+pi,w,l,3,.22):
                break
for reihe in range(9):
    p = city_parts()
    for r,x,d,a,w,l,n in bauten:
        if r == reihe:
            form = häuser.choice(('traufe','traufe','traufe','giebel','giebel','stufen','walm') if w < 2. else ('traufe','traufe','traufe','walm','stufen'))
            haus(p,x,d,float(boden(x,d)),a,w,l,n,häuser.choice(FARBEN),form,0 if r == 0 else max(1,n-2),True,r == 0 and häuser.random() < .6,1,steil=häuser.uniform(.9,1.08))
    if p.vs:
        p.draw(f'Altstadt • Zeile {reihe+1}',0,0,0)

# --- The town beyond, the plain and the hills -------------------------------------------------------------------------
group('30  •  Regensburg Süd und Tertiärhügelland')
stadt = bd.City('Altstadt Süd und Kumpfmühl',912,near=17.,start=15.6,far=100.,top=HORIZONT,level=float(boden(0.,16.)),turn=.24,shrink=.4,cell=(8.6,7.),storey=.44,pitch=.34,street=.4,haze=(.05,.48),paint=62.)
stadt.put(bd.church(3.9,1,wall='cream',cap='copper',head='onion'),*stadt.spot(-7.6,.468),.7,name='Alte Kapelle',flood=.25)
stadt.put(bd.church(3.3,2,wall='stone',cap='slate',head='needle'),*stadt.spot(13.6,.462),-.5,name='St. Wolfgang',flood=.2)
stadt.put(bd.church(3.,1,wall='cream',cap='copper',head='helm'),*stadt.spot(-16.5,.462),.5,name='St. Anton',flood=.2)
stadt.fill(kinds=lambda x,d: häuser.choice(('old',)*9+('park',)) if d < 36. else häuser.choice(('quarter','quarter','quarter','park')) if d < 50. else häuser.choice(('quarter','villas','villas','park','copse')) if d < 74. else häuser.choice(('villas','field','copse','copse','village','field','park')),
           where=lambda x,d: STADT.nah(x,d)[0] < -2.6 and d > GRENZE+.3,roofs=('a35c46','8a5645','a8664e','7a4b40','6f6560'),old=('gable','gabled','gabled'),leafy=1.5,lamps=5,lit=.3,fit=True)
bd.hills('Hallertau',[(-40,1.1),(-30,1.4),(-22,1.25),(-15,1.55),(-8,1.75),(-2,1.6),(4,1.95),(10,2.2),(16,2.05),(22,2.5),(30,2.2),(40,1.9)],d=214.,foot=HORIZONT-.002,haze=.62,sky=.28,seed=4,detail=.6)
bd.hills('Tertiärhügelland',[(-40,.2),(-26,.4),(-18,.8),(-11,.5),(-5,.85),(1,.62),(7,1.05),(12,1.35),(17,1.),(22,1.5),(30,1.45),(40,1.)],d=184.,foot=HORIZONT-.001,haze=.4,sky=.14,seed=5,detail=.6,canopy=.1)
bd.hills('Ziegetsberg',[(-40,-.2),(-26,-.1),(-14,.05),(-6,.1),(0,.3),(6,.55),(11,.3),(15,.6),(20,.95),(26,1.),(40,.8)],d=150.,foot=HORIZONT,haze=.2,sky=.06,seed=6,detail=.65,canopy=.12)

# --- Plants -----------------------------------------------------------------------------------------------------------
grün, auf = Random(1809), xyz(0,0,1)-xyz(0,0,0)
laub = Batch([foliage('Laub '+h,h) for h in ('2f4e2a','487234','668a3c','89ae4b','a8c55b','35522c','4e7436','6b9742','f4ecdf','46602f','688641','88a353','a9bd66','81a35c','8e9f45','b9b457')])
blüte = Batch([foliage('Blüte '+h,h) for h in ('47743c','cf3034','f3b8c4','fcf4e8','e8728f','f6c55a','f08a5c','8e2036','7d56a4')])
holz = city_parts()
LINDE, KASTANIE, WEIDE, ESCHE, AHORN = (1,2,3,4), (5,6,7,3), (9,10,11,12), (1,2,3,13), (1,2,14,15)
ROT, ROSÉ, WEISS, ROSA, GELB, LACHS, DUNKELROT, LILA = range(1,9)


def büschel(p, r, h, ton, n, blatt=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+grün.uniform(-.4,.4), grün.uniform(-.85,1.)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+aus*r*sqrt(1-.8*u*u)+auf*h*u
        b = p.lerp(e,1.08-blatt)
        m, t = b.lerp(e,.52)+auf*.1*h*blatt, quer*r*blatt*grün.uniform(.2,.33)
        laub.face([b,m-t,e,m+t],grün.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(e,grün.uniform(.35,1.05))
            s = q+(aus*.3+quer*grün.choice((-.42,.42))+auf*grün.uniform(-.3,.24))*r*blatt
            w = (s-q).cross(auf).normalized()*r*blatt*grün.uniform(.1,.17)
            m = q.lerp(s,.6)+auf*.05*r*blatt
            laub.face([q,m-w,s,m+w],grün.choice(ton[1:] if u > -.1 else ton[:2]))


def kern(x, d, z, r, h, ton):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    ringe = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (grün.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(ringe,ringe[1:]):
        for i in range(9):
            laub.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],ton)
    laub.face(ringe[-1],ton)
    laub.face(ringe[0][::-1],ton)


def baum(x, d, z, h, ton=LINDE, weit=1., äste=30, n=9, blatt=.76, stamm=.3, kerzen=0):
    """A broadleaf tree near the viewer. kerzen adds the white candles of a flowering chestnut."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.12),(x,d,z+.44*h),.03*h,'Bark',.018*h,7)
    kern(x,d,z+h*(stamm+.95)/2,.19*h*weit,.225*h*(1.2-stamm)/.86,ton[0])
    for j in range(äste):
        t, a = (j+.5)/äste, 2.4*j+grün.uniform(-.2,.2)
        w = weit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stamm+(.86-stamm)*t)
        if j%3 == 0:
            holz.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*grün.uniform(.16,.2)*(18/äste)**.36
        büschel(xyz(*c),k*weit,k,ton,n,blatt)
        if j < kerzen:
            p, q = xyz(*c)+xyz(.7*k*cos(a),.7*k*sin(a),.75*k), xyz(-sin(a),cos(a),0)*.03
            laub.face([p-q,p+q,p+q*.2+auf*.13,p-q*.2+auf*.13],8)
    span.finish()


def parkbaum(x, d, z, h, ton=LINDE, weit=1.):
    """A tree in the middle distance."""
    baum(x,d,z,h,ton,weit,22,7,.9)


def weide(x, d, z, h, weit=1., n=52):
    """A willow at the water: several round heads from which thin twigs hang almost to the ground."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.12),(x+.02*h,d,z+.36*h),.045*h,'Bark',.034*h,6)
    dreh = grün.uniform(0.,tau)
    köpfe = [(0.,0.,1.)]+[(dreh+tau*i/5+grün.uniform(-.25,.25),grün.uniform(.2,.27),grün.uniform(.74,.92)) for i in range(5)]
    for w,o,k in köpfe:
        cx, cd, R = x+o*h*weit*cos(w), d+o*h*weit*sin(w), h*grün.uniform(.17,.21)*weit
        holz.tube((x+.02*h,d,z+.34*h),(cx,cd,z+(k-.16)*h),.026*h,'Bark',.01*h,5)
        kern(cx,cd,z+(k-.24)*h,.86*R,.22*h,WEIDE[0])
        for j in range(n):
            a, t = 2.4*j+grün.uniform(-.2,.2), (j+.5)/n
            r = R*sqrt(t)*grün.uniform(.9,1.12)
            aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            oben = z+h*(k-.13*t*t)*grün.uniform(.96,1.02)
            außen = not o or cos(a-w) > -.2
            lang = max(.1*h,(oben-z-h*grün.uniform(.1,.36)) if t > .5 and außen and o else h*grün.uniform(.16,.34))
            p, b, reihe = xyz(cx,cd,oben)+aus*r, h*grün.uniform(.016,.03), []
            for e,s,m in ((0.,-.05,.5),(.25,.02,1.),(.65,.045,.8),(1.,.04,.12)):
                reihe.append((p+aus*s*h-auf*e*lang,m*b))
            hell = grün.random()
            for i,((q,m),(s,l)) in enumerate(zip(reihe,reihe[1:])):
                laub.face([q-quer*m,q+quer*m,s+quer*l,s-quer*l],WEIDE[max(0,min(3,(3,2,1)[i]-(hell < .35)+(hell > .86)))])
    span.finish()


def blume(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = grün.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(blüte.fs)//2%7))
    blüte.face([q-s*1.1-auf*.014,q-t*.8,q+s*1.1+auf*.014,q+t*.8],0)      # tilted, so that neighbours never share a plane
    q = q+auf*grün.uniform(.03,.06)
    blüte.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+auf*.02,q-s*.5+t*.62+auf*.02],m)


def strauch(x, d, z, r, ton=None, n=6, blüten=None):
    ton = ton or grün.choice((LINDE,KASTANIE,ESCHE))
    span = TreeSpan(x,d,z,laub,holz)
    kern(x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(9):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/9)
        büschel(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grün.uniform(.7,1.)),.44*r,.38*r,ton,n,.86)
        if blüten and j%2 == 0:
            blume(x+1.15*w*cos(a),d+1.15*w*sin(a),z+r*(1.32-.9*(w/r)**2),grün.choice(blüten),.12)
    span.finish()


def schilf(x, d, z, n=9):
    """Reeds and tall grass at the water's edge."""
    for _ in range(n):
        a, h = grün.uniform(0.,tau), grün.uniform(.22,.42)
        q = xyz(x+grün.uniform(-.2,.2),d+grün.uniform(-.14,.14),z)
        s, t = xyz(cos(a),sin(a),0)*.024, xyz(-sin(a),cos(a),0)*grün.uniform(-.1,.1)
        laub.face([q-s,q+s,q+t+auf*h],grün.choice((2,3,11,14)))


def wiesenblumen(gilt, höhe, x0, x1, d0, d1, zahl, töne, k=.06):
    """Flowers in loose drifts where gilt allows."""
    for _ in range(zahl):
        x, d, m = grün.uniform(x0,x1), grün.uniform(d0,d1), grün.choice(töne)
        for _ in range(9):
            a, b = x+grün.gauss(0.,.32), d+grün.gauss(0.,.2)
            if gilt(a,b):
                blume(a,b,float(höhe(a,b)),m,k*grün.uniform(.8,1.2))


def stein(p, x, d, z, r):
    """A boulder at the water's edge."""
    a = grün.uniform(0.,tau)
    ring = lambda k, w: [(x+r*k*grün.uniform(.8,1.15)*cos(a+tau*i/6),d+.8*r*k*grün.uniform(.8,1.15)*sin(a+tau*i/6),z+w*r) for i in range(6)]
    rings(p,[ring(1.,-.6),ring(.95,.2),ring(.5,.62)],'Uferstein')


def hecke(punkte, h=.3, b=.2, ton=LINDE, z=None):
    """A clipped hedge along points (x, d)."""
    for (x,d),(X,D) in zip(punkte,punkte[1:]):
        l = hypot(X-x,D-d)
        c, s = (X-x)/l, (D-d)/l
        e = lambda u,v,w: xyz(x+c*u-s*v,d+s*u+c*v,float(z(x+c*u,d+s*u)) if z else 0.)+auf*w
        n = max(1,round(l/.24))
        for i in range(n):
            a, o = l*i/n, l*(i+1)/n
            t, k = grün.choice(ton[1:3]), h*grün.uniform(.95,1.05)
            laub.face([e(a,-b/2,-.03),e(o,-b/2,-.03),e(o,-b/2,k),e(a,-b/2,k)],ton[1])
            for _ in range(7):                      # sprays on the side towards the viewer
                q, r, m = e(grün.uniform(a,o),-b/2-.006,grün.uniform(.04,.9)*k), grün.uniform(-.8,.8), grün.uniform(.03,.05)
                f, g_ = (e(1,0,0)-e(0,0,0))*m, auf*m
                laub.face([q-f*cos(r)-g_*sin(r),q-(e(0,1,0)-e(0,0,0))*.03+g_*cos(r)-f*sin(r),q+f*cos(r)+g_*sin(r)],grün.choice(ton[:3]))
            laub.face([e(o,b/2,-.03),e(a,b/2,-.03),e(a,b/2,k),e(o,b/2,k)],ton[0])
            laub.face([e(a,-b/2,k),e(o,-b/2,k),e(o,b/2,k),e(a,b/2,k)],t)
            for _ in range(5):
                q, r = e(grün.uniform(a,o),grün.uniform(-b/2,b/2),k-.02), grün.uniform(0.,tau)
                f = xyz(cos(r),sin(r),0)*.055
                laub.face([q-f,q+f,q+auf*.07],grün.choice(ton[1:]))
        laub.face([e(0,b/2,-.03),e(0,-b/2,-.03),e(0,-b/2,h),e(0,b/2,h)],ton[0])
        laub.face([e(l,-b/2,-.03),e(l,b/2,-.03),e(l,b/2,h),e(l,-b/2,h)],ton[1])


def gepflanzt(was):
    """Hand over what has been planted so far."""
    if laub.fs:
        laub.flush('Crown clusters • '+was)['breeze'] = .32
    if blüte.fs:
        blüte.flush('Terrace flowers • '+was)['breeze'] = .2
    if holz.vs:
        holz.draw('Bark • '+was,0,0,0)
        holz.__init__()


# --- Small things -----------------------------------------------------------------------------------------------------
leben, FAHRT = Random(1135), []                     # everyday life, and the boats under way with their wakes


def sitzt(q, u, v, z, m, h=.38):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Haut',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,wurf.choice(HAAR),.06*h,n=6)


def steht(q, u, v, z, m, h=.38, schritt=.045):
    for s in (-1,1):
        q.tube((u+s*schritt*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,wurf.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Haut',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,wurf.choice(HAAR),.06*h,n=6)


def badegast(q, u, v, z, wie, h=.38):
    """A bather: 'steht', 'sitzt', 'liegt' on a towel or 'schwimmt', with only the shoulders above the water."""
    hose = wurf.choice(('Tuch rot','Tuch blau','Tuch gelb','Tuch grün'))
    haar = wurf.choice(HAAR)
    if wie == 'schwimmt':
        q.vertical(u,v,z-.05,z+.03,.05,'Haut',.034,n=6)
        q.vertical(u,v,z+.03,z+.11,.03,'Haut',.036,n=6)
        q.vertical(u,v,z+.085,z+.13,.042,haar,.024,n=6)
        return
    if wie == 'liegt':
        q.block(u,v,z+.011,.62,.3,.022,hose)
        q.tube((u-.24,v,z+.05),(u+.02,v,z+.05),.026,'Haut',.034,5)
        q.tube((u+.02,v,z+.055),(u+.16,v,z+.06),.042,'Haut',.046,6)
        q.tube((u+.18,v,z+.065),(u+.27,v,z+.065),.036,haar,.028,6)
        return
    if wie == 'sitzt':
        q.tube((u,v,z+.02),(u,v-.15,z+.09),.03,'Haut',n=5)
        q.tube((u,v-.15,z+.09),(u,v-.24,z-.02),.022,'Haut',n=5)
        q.vertical(u,v,z,z+.06,.055,hose,.05,n=6)
        q.vertical(u,v,z+.06,z+.17,.045,'Haut',.052,n=6)
        z -= .13*h/.38
    else:
        for s in (-1,1):
            q.tube((u+s*.03,v,z),(u+s*.022,v,z+.17),.02,'Haut',n=4)
        q.vertical(u,v,z+.15,z+.21,.046,hose,.044,n=6)
        q.vertical(u,v,z+.21,z+.31,.042,'Haut',.052,n=6)
    q.vertical(u,v,z+.31,z+.37,.026,'Haut',.034,n=6)
    q.vertical(u,v,z+.355,z+.395,.038,haar,.022,n=6)


def schirm(p, x, d, z, m, r=.5, h=.8, n=8, zweite='Tuch weiß'):
    """A parasol with panels in two colours."""
    p.tube((x,d,z),(x,d,z+h),.015,'Holz',n=4)
    kante = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.13) for i in range(n)]
    for i in range(n):
        t = m if i%2 else zweite
        p.face([kante[i],kante[(i+1)%n],(x,d,z+h+.05)],t)
        p.face([kante[(i+1)%n],kante[i],(x,d,z+h+.035)],t)


def tisch(p, x, d, z, dreh, gäste=2, h=.38):
    q = Teil(p,x,d,z,dreh)
    q.vertical(0,0,0.,.2,.016,'Eisen',n=5)
    q.vertical(0,0,.2,.22,.17,'Lack weiß',n=9)
    n = 4 if gäste > 2 else 2
    for i in range(n):
        a = tau*i/n
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Holz')
        if i < gäste:
            sitzt(q,.27*cos(a),.27*sin(a),.16,wurf.choice(KLEIDER),h)


def biertisch(p, x, d, z, dreh, gäste=4, h=.38):
    """A long table between two benches, with mugs."""
    q = Teil(p,x,d,z,dreh)
    q.block(0,0,.235,1.1,.25,.025,'Lack holz')
    for v in (-.25,.25):
        q.block(0,v,.135,1.1,.12,.025,'Lack holz')
        for u in (-.42,.42):
            q.block(u,v,.06,.04,.1,.125,'Lack grün')
    for u in (-.42,.42):
        q.block(u,0,.11,.04,.18,.225,'Lack grün')
    for i in range(gäste):
        sitzt(q,(i//2-.8+.55*(i%2))*.36,(-.25,.25)[i%2],.148,wurf.choice(KLEIDER),h)
    for i in range(4):
        u, v = -.4+.27*i, wurf.uniform(-.07,.07)
        q.vertical(u,v,.247,.3,.022,'Tuch gelb',n=6)
        q.vertical(u,v,.3,.318,.024,'Tuch weiß',n=6)


def bank(p, x, d, z, dreh, gäste=0, h=.4, m='Lack holz'):
    """A park bench that looks along +v of its own axes."""
    q = Teil(p,x,d,z,dreh)
    for u in (-.3,.3):
        q.block(u,0,.08,.045,.2,.17,'Eisen')
        q.block(u,-.12,.24,.04,.035,.3,'Eisen')
    for i in range(3):
        q.block(0,-.07+.075*i,.18,.8,.058,.025,m)
    for i in range(2):
        q.block(0,-.13,.27+.08*i,.8,.025,.058,m)
    for i in range(gäste):
        sitzt(q,(i-(gäste-1)/2)*.3,.01,.19,wurf.choice(KLEIDER),h)


def rad(p, x, d, z, a, m, fahrer=None, k=.85):
    """A bicycle, with someone on it or on its stand."""
    q = Teil(p,x,d,z,a,k)
    for u in (-.17,.17):
        zug(q,[(u+.115*cos(tau*i/9),0,.125+.115*sin(tau*i/9)) for i in range(10)],.012,'Gummi',3)
    for f,t in (((-.17,.125),(-.05,.27)),((-.05,.12),(-.05,.3)),((-.05,.12),(.12,.29)),((.17,.125),(.11,.33)),((-.05,.27),(.12,.29)),((-.17,.125),(-.05,.12))):
        q.tube((f[0],0,f[1]),(t[0],0,t[1]),.011,m,n=4)
    q.tube((.1,-.075,.34),(.1,.075,.34),.011,'Eisen',n=4)
    q.block(-.06,0,.31,.1,.05,.025,'Dunkel')
    if fahrer:
        q.tube((-.06,0,.32),(.0,0,.5),.052,fahrer,.06,6)
        q.vertical(.02,0,.5,.6,.032,'Haut',.036,n=6)
        q.vertical(.018,0,.575,.625,.042,wurf.choice(HAAR),.026,n=6)
        for s in (-1,1):
            q.tube((-.05,s*.03,.32),(.03,s*.035,.22),.026,'39506a',n=4)
            q.tube((.03,s*.035,.22),(-.04+s*.03,s*.035,.09),.02,'39506a',n=4)
            q.tube((.0,s*.05,.48),(.1,s*.065,.35),.016,fahrer,n=4)

# --- The island between the two arms ----------------------------------------------------------------------------------
group('14  •  Jahninsel und Wöhrd')
fuß = lambda x, d: float(insel(x,d))
p = city_parts()                                    # a gravel path from the foot of the ramp along the meadow
x0, d0, _ = Teil(None,*Teil(None,*NORD,0.,KURS).ort(RAMPE,-BREIT)[:2],0.,KURS-pi/2).ort(4.,0.)
PFAD = Linie([(x0-.3,d0+.1),(x0+1.4,d0-.5),(4.,-23.3),(9.,-25.1),(14.,-26.7),(21.,-29.),(30.,-32.4),(42.,-36.6)])
streifen(p,PFAD.weg(),-.3,.3,'Kies',lambda x,d: fuß(x,d)+.05,.12)
p.draw('Gravel',0,0,0)


def frei(x, d, abstand):
    """Clear of the bridge, of its ramp and of the path."""
    u, v = x-NORD[0], d-NORD[1]
    t = u*cos(KURS)+v*sin(KURS)
    quer = -u*sin(KURS)+v*cos(KURS)
    return (abs(quer) > BREIT+abstand or not -1. < t < LANG) and abs(PFAD.nah(x,d)[0]) > .35+.6*abstand


def ufernah(linie, x, o):
    a, b, c = linie.bei(linie.quer(x),o)
    return a, b


p = city_parts()
for x,d,a,w,l,n,m,form in ((12.4,-24.6,-.2,2.1,1.7,2,'Putz creme','walm'),(15.4,-26.4,.1,1.9,1.7,2,'Putz rosa','giebel'),(20.4,-27.2,-.3,2.3,1.8,2,'Putz gelb','walm'),(24.6,-30.2,-.1,2.2,1.8,3,'Putz sand','walm'),
        (-15.6,-15.8,.6,2.1,1.8,3,'Putz gelb','walm'),(-18.,-11.6,.7,2.,1.7,3,'Putz creme','giebel'),(-20.8,-8.4,.8,2.2,1.8,3,'Putz weiß','walm'),(-23.6,-7.4,.8,2.,1.8,2,'Putz ocker','giebel'),(-23.8,-3.6,.9,2.1,1.7,3,'Putz grün','walm')):
    haus(p,x,d,fuß(x,d),a,w,l,n,m,form,0,True,False,1,g=.46,dach=häuser.choice(ZIEGEL))
p.draw('Häuser am Wöhrd',0,0,0)
for x,o,h,t in ((3.9,2.1,1.4,ESCHE),(6.9,1.9,1.6,LINDE),(8.4,2.6,1.45,AHORN),(11.,1.8,1.7,LINDE),(14.4,2.,1.8,ESCHE),(17.6,1.8,1.7,KASTANIE),(22.,2.,1.8,LINDE),(27.,2.2,1.7,ESCHE),(31.,2.,1.7,LINDE),
        (-9.6,2.2,1.5,LINDE),(-11.9,1.8,1.7,ESCHE),(-13.8,2.4,1.6,AHORN),(-17.4,1.9,1.6,LINDE),(-21.6,2.1,1.7,ESCHE),(-26.,2.,1.8,LINDE)):
    x, d = ufernah(INSEL_S,x,o)
    if frei(x,d,.5):
        baum(x,d,fuß(x,d),h,t,1.15,30,8,.8)
for x,o,h,k in ((-1.4,-2.,1.75,'w'),(.4,-3.2,1.6,'b'),(6.9,-2.2,1.9,'w'),(8.,-2.,1.9,'b'),(10.4,-1.8,2.,'w'),(12.2,-2.3,1.8,'b'),(15.,-2.1,1.9,'b'),(17.4,-2.,1.9,'w'),(20.4,-2.2,1.8,'b'),(23.4,-2.,1.8,'w'),(28.,-2.2,1.8,'b'),
        (-10.8,-2.,1.8,'w'),(-13.2,-2.4,1.7,'b'),(-16.6,-2.,1.8,'w'),(-21.4,-2.3,1.8,'b'),(-26.4,-2.1,1.8,'b')):
    x, d = ufernah(INSEL_N,x,o)
    if frei(x,d,.5):
        weide(x,d,fuß(x,d),h) if k == 'w' else baum(x,d,fuß(x,d),h,grün.choice((LINDE,ESCHE,KASTANIE,AHORN)),1.15,30,8,.8)
for x,d,h,t in ((9.8,-23.,1.6,LINDE),(14.,-23.9,1.5,ESCHE),(17.8,-28.4,1.7,KASTANIE),(22.2,-29.,1.6,LINDE)):
    baum(x,d,fuß(x,d),h,t,1.15,30,8,.8)
for x,d,h in ((26.6,-28.6,1.6),(28.4,-31.6,1.6),(32.,-31.6,1.6),(-16.6,-18.2,1.5),(-17.6,-14.2,1.4),(-20.8,-11.4,1.5),(-22.4,-10.4,1.5),(-25.6,-5.,1.6),(-26.4,-1.2,1.5),(-27.8,2.4,1.6),(-31.,6.8,1.7),(-32.6,11.6,1.6)):
    parkbaum(x,d,fuß(x,d),h,grün.choice((LINDE,ESCHE,KASTANIE,AHORN)),1.15)
p = city_parts()
for linie,k in ((INSEL_S,1),(INSEL_N,-1)):          # willow scrub, reeds and boulders along the shores
    for s in np.arange(1.,linie.lang-1.,.46):
        if k < 0 and STUFEN_I[0]-.5 < s < STUFEN_I[1]+.5:
            continue
        x, d, _ = linie.bei(float(s)+grün.uniform(-.2,.2),k*grün.uniform(.5,1.1))
        if sicht(x,d,1.) and frei(x,d,.2):
            wahl = grün.random()
            if wahl < .2:
                strauch(x,d,fuß(x,d)-.2,grün.uniform(.2,.36),grün.choice((WEIDE,LINDE,ESCHE)),5)
            elif wahl < .62:
                schilf(x,d,fuß(x,d)-.36,7)
        for _ in range(2):
            x, d, _ = linie.bei(float(s)+grün.uniform(-.3,.3),k*grün.uniform(.05,.5))
            if sicht(x,d,1.) and frei(x,d,.1):
                stein(p,x,d,fuß(x,d)-.5,grün.uniform(.05,.13))
p.draw('Ufersteine',0,0,0)
wiese = lambda x, d: INSEL_S.nah(x,d)[0] > 1.4 and INSEL_N.nah(x,d)[0] < -1.4 and frei(x,d,.12) and abs(PFAD.nah(x,d)[0]) > .4
wiesenblumen(wiese,insel,-7.,16.,-28.,-18.,70,(WEISS,WEISS,GELB,ROSÉ,LILA))
wiesenblumen(wiese,insel,-20.,-8.,-24.,-8.,24,(WEISS,GELB,LILA))
for _ in range(170):                                # tufts of long grass
    x, d = grün.uniform(-9.,20.), grün.uniform(-30.,-18.)
    if wiese(x,d):
        schilf(x,d,fuß(x,d)-.12,5)
def stufen(p, linie, s, k, n, o, z, h, t):
    """n steps down into the river, h high and t deep, wide enough to sit on. k is the side of the line on which the land lies."""
    m = np.linspace(*s,14)
    for i in range(n):
        o0, o1, w = o+t*i, o+t*(i+1), z+h*i
        for a,b in zip(m,m[1:]):
            (x,d,_), (X,D,_), (q,e,_), (Q,E,_) = (linie.bei(float(c),k*r) for c,r in ((a,o0),(b,o0),(a,o1),(b,o1)))
            f, g = [(x,d,w),(q,e,w),(Q,E,w),(X,D,w)], [(x,d,w),(X,D,w),(X,D,w-.6),(x,d,w-.6)]
            p.face(f[::k],'Treppenstein')
            p.face(g[::k],'Uferstein')
    oben = z+h*(n-1)
    for c in s:                                     # low walls on both sides
        (x,d,_), (X,D,_) = linie.bei(c,k*(o-.05)), linie.bei(c,k*(o+n*t+.05))
        balken(p,[(x,d,-1.9),(X,D,-1.9)],.26,.95,'Gartenmauer')
        balken(p,[(x,d,-1.4),((x+X)/2,(d+D)/2,(oben-1.7)/2),(X,D,oben-.4)],.24,.48,'Gartenmauer')
        balken(p,[(x,d,-.92),((x+X)/2,(d+D)/2,(oben-1.7)/2+.48),(X,D,oben+.08)],.3,.08,'Treppenstein')


p = city_parts()
stufen(p,INSEL_N,STUFEN_I,-1,5,-.55,-1.04,.158,.5)
p.draw('Inseltreppe',0,0,0)
p = city_parts()                                    # bathers on the meadow and on the steps
for s,i,wie in ((.5,2,'sitzt'),(1.,3,'sitzt'),(1.5,1,'steht'),(2.1,2,'sitzt'),(2.4,2,'sitzt'),(3.,3,'liegt'),(3.7,1,'sitzt'),(4.2,2,'steht'),(4.6,3,'sitzt'),(.8,0,'steht'),(3.3,0,'steht'),(1.8,4,'liegt'),(4.1,4,'steht')):
    x, d, a = INSEL_N.bei(STUFEN_I[0]+s,-(-.55+.5*i+.3))
    badegast(Teil(p,x,d,-1.04+.158*i,a+pi),0.,0.,0.,wie,.4)
for x,d in ((2.4,-27.6),(4.1,-28.1),(5.2,-27.9),(1.2,-28.2),(-1.4,-27.9)):
    badegast(Teil(p,x,d,PEGEL,.4*x),0.,0.,0.,'schwimmt')
for x,d,a,wie in ((.6,-21.3,.4,'liegt'),(1.5,-21.8,-.3,'liegt'),(2.2,-20.9,.2,'sitzt'),(2.6,-22.1,1.2,'liegt'),(4.8,-21.9,.1,'liegt'),(5.5,-21.5,.7,'sitzt'),(.1,-24.6,.3,'liegt'),(3.4,-25.,-.2,'liegt'),(4.2,-24.6,.5,'steht'),(-3.6,-24.2,.2,'liegt'),(-2.9,-24.7,.1,'sitzt')):
    badegast(Teil(p,x,d,fuß(x,d)+.01,a),0.,0.,0.,wie)
for x,d,m in ((1.1,-22.5,'Tuch rot'),(3.4,-21.5,'Tuch gelb'),(-3.2,-25.2,'Tuch blau')):
    schirm(p,x,d,fuß(x,d),m,.42,.62)
for s,o,w in ((2.6,.5,20.),(6.6,-.5,20.),(10.6,.5,20.),(15.,-.5,18.)):
    x, d, _ = PFAD.bei(s,o)
    laterne(p,x,d,fuß(x,d),1.05,w)
for s,a,m,f in ((2.1,1,'Lack rot','3f6a8f'),(5.6,-1,'Lack blau','c9503f'),(12.,1,'Lack grün','e2ad55')):
    x, d, k = PFAD.bei(s,.1*a)
    rad(p,x,d,fuß(x,d)+.05,k if a > 0 else k+pi,m,f)
for s,o in ((3.6,-.5),(8.4,.5)):
    x, d, k = PFAD.bei(s,o)
    bank(p,x,d,fuß(x,d),k+(0. if o < 0 else pi)+pi,2)
p.draw('Auf der Insel',0,0,0)
for s,g in ((1.,2),(3.3,1),(4.4,2),(7.2,3),(10.,2),(15.,2),(19.,1)):
    x, d, _ = PFAD.bei(s,grün.uniform(-.12,.12))
    leute.append((x,d,fuß(x,d)+.05,g))
gepflanzt('Insel')


# --- The other bridges -------------------------------------------------------------------------------------------------
def balkenbrücke(p, a, b, za, zb, w, pfeiler, m='Brückenstahl', bogen=.12, tief=.16):
    """A beam bridge between two points, slightly cambered, on slim piers."""
    l, r = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    q = Teil(p,*a,0.,r)
    hoch = lambda u: za+(zb-za)*u/l+4*bogen*(u/l)*(1-u/l)
    us = np.linspace(0.,l,16)
    for u,v in zip(us,us[1:]):
        q.face([(u,-w,hoch(u)),(v,-w,hoch(v)),(v,w,hoch(v)),(u,w,hoch(u))],'Asphalt')
        q.face([(v,-w,hoch(v)-tief),(u,-w,hoch(u)-tief),(u,w,hoch(u)-tief),(v,w,hoch(v)-tief)],m)
    for s in (-1,1):
        balken(q,[(float(u),s*w,hoch(u)-tief) for u in us],.05,tief+.05,m)
        balken(q,[(float(u),s*w,hoch(u)+.27) for u in us],.03,.025,m)
        for u in np.arange(.15,l,.3):
            q.vertical(float(u),s*w,hoch(u)+.04,hoch(u)+.275,.01,m,n=4)
    for i in range(pfeiler):
        u = l*(i+1)/(pfeiler+1)
        rings(q,[[(u-.16,-w*.8,z),(u,-w*.8-.22,z),(u+.16,-w*.8,z),(u+.16,w*.8,z),(u,w*.8+.22,z),(u-.16,w*.8,z)] for z in (-1.7,hoch(u)-tief)],'Uferstein')
    return q


p = city_parts()
balkenbrücke(p,(-15.,4.9),(-21.6,-5.4),float(boden(-15.,4.9))+.06,fuß(-21.6,-5.4)+.35,.62,2,'Uferstein',.3,.24)
p.draw('Eiserne Brücke',0,0,0)
p = city_parts()
balkenbrücke(p,(17.2,-6.4),(18.4,-24.4),float(boden(17.2,-6.4))+.06,fuß(18.4,-24.4)+.2,.3,3,'Brückenstahl',.62,.1)
p.draw('Eiserner Steg',0,0,0)

# --- Stadtamhof: this bank --------------------------------------------------------------------------------------------
group('20  •  Stadtamhof')
BELAG = .045                                        # all paving on this bank lies at one height
gasse = Teil(None,*NORD,0.,KURS)                    # u towards the town, v to the left of the street
p = city_parts()
g = Teil(p,*NORD,0.,KURS)
for u in np.arange(-1.3,-39.,-1.9):                 # the main street that leads to the bridge
    u, e = float(u), max(float(u)-1.9,-39.)
    g.face([(e,-1.32,BELAG),(u,-1.32,BELAG),(u,1.32,BELAG),(e,1.32,BELAG)],'Pflaster')
    for s in (-1,1):
        g.face([(e,s*1.32,BELAG-.12),(u,s*1.32,BELAG-.12),(u,s*1.32,BELAG),(e,s*1.32,BELAG)][::1 if s < 0 else -1],'Pflaster')
PLATZ = Linie([(-13.2,-57.8),(-8.,-54.4),(-3.,-53.1),(3.,-52.9),(9.,-53.2),(16.,-53.6),(26.,-54.)])
OBEN = (-15.6,-12.6,-8.15,.62,.9,1.25,1.4,9.9,10.2,17.,26.), (-55.6,-54.2,-51.55,-46.75,-46.6,-46.6,-48.37,-47.83,-50.9,-51.4,-51.8)
UNTEN = (-15.6,-12.,-8.,-3.,3.,9.,16.,26.), (-59.2,-57.2,-55.4,-54.5,-54.4,-54.6,-55.,-55.4)
xs_ = sorted({*np.arange(-15.6,26.,1.3).tolist(),*OBEN[0],*UNTEN[0]})
for a,b in zip(xs_,xs_[1:]):                        # the little square and its lane
    (o0,o1), (u0,u1) = np.interp((a,b),*OBEN), np.interp((a,b),*UNTEN)
    for i in range(3):
        l, r = i/3, (i+1)/3
        p.face([(a,u0+(o0-u0)*l,BELAG),(b,u1+(o1-u1)*l,BELAG),(b,u1+(o1-u1)*r,BELAG),(a,u0+(o0-u0)*r,BELAG)],'Pflaster')
    p.face([(a,u0,BELAG-.12),(b,u1,BELAG-.12),(b,u1,BELAG),(a,u0,BELAG)],'Werkstein')
p.draw('Road bed',0,0,0)
p = city_parts()
WEG = Linie([(26.,-46.2),(19.,-42.9),(12.6,-40.2),(7.,-38.5),(2.,-37.7),(-3.,-37.2),(-6.2,-35.6),(-9.4,-35.)])
streifen(p,WEG.weg(0.,None,.5),-.42,.42,'Kies',BELAG,.12)
p.draw('Gravel',0,0,0)


p = city_parts()
stufen(p,UFER,STUFEN,1,8,-.95,-1.08,.157,.4)
for s in np.arange(.6,UFER.lang-.6,.4):              # boulders along the water
    if not STUFEN[0]-.5 < s < STUFEN[1]+.5:
        x, d, _ = UFER.bei(float(s)+grün.uniform(-.2,.2),grün.uniform(.0,.5))
        if sicht(x,d,1.):
            stein(p,x,d,-.86,grün.uniform(.06,.14))
p.draw('Badetreppe',0,0,0)
p = city_parts()
for s,o,wie in ((.6,1.1,'sitzt'),(1.1,1.5,'sitzt'),(1.9,.7,'sitzt'),(2.4,1.1,'steht'),(3.1,1.5,'sitzt'),(3.5,1.5,'sitzt'),(4.1,.3,'steht'),(4.6,1.9,'sitzt'),(2.8,-.5,'steht'),(.9,-.1,'steht')):
    x, d, a = UFER.bei(STUFEN[0]+s,o-.12)
    i = int((o+.95)/.4)
    badegast(Teil(p,x,d,-1.08+.157*i,a+pi),0.,0.,0.,wie,.38)
for s,o in ((1.6,-1.7),(3.3,-2.3),(2.3,-3.1),(5.6,-1.9)):
    x, d, a = UFER.bei(STUFEN[0]+s,o)
    badegast(Teil(p,x,d,PEGEL,a),0.,0.,0.,'schwimmt')
for x,o,a,wie in ((5.8,3.1,.4,'liegt'),(6.8,3.4,-.2,'liegt'),(7.5,2.9,.9,'sitzt'),(8.6,3.3,.1,'liegt'),(9.5,3.1,.5,'liegt'),(-1.4,3.1,.3,'liegt'),(-2.3,3.4,-.4,'liegt'),(-3.2,3.,.2,'sitzt')):
    x, d, _ = UFER.bei(UFER.quer(x),o)
    badegast(Teil(p,x,d,0.,a),0.,0.,0.,wie)
for x,o,m in ((6.3,3.9,'Tuch rot'),(9.1,2.7,'Tuch gelb'),(-1.9,2.7,'Tuch blau')):
    x, d, _ = UFER.bei(UFER.quer(x),o)
    schirm(p,x,d,0.,m,.46,.66)
p.draw('Badegäste',0,0,0)


# --- House fronts ------------------------------------------------------------------------------------------------------
def kasten(q, u, y, z, b=.3):
    """A window box full of geraniums."""
    q.block(u,y-.07,z-.045,b,.09,.07,'Holz')
    for j in range(6):
        a, d, c = q.ort(u-b/2+.03+(b-.06)*j/5,y-.075,z+.005)
        blume(a,d,c,(ROT,ROT,ROSA,WEISS)[(j+int(9*u))%4],.05)


GIEBEL = ((1.,0.),(1.,.09),(.9,.12),(.8,.2),(.735,.33),(.71,.47),(.6,.5),(.5,.56),(.43,.68),(.4,.8),(.3,.83),(.2,.93),(.08,.985))


def barockhaus(p, x, d, dreh, w, l, n, putz, form='schweif', tor=None, laden='Lack grün', g=.52, zier='Weißer Stuck', dach=None, links=False):
    """A baroque front: arches for the shops, tall windows with stucco heads, a curved gable or a broad roof with dormers."""
    q, a, b, h = Teil(p,x,d,0.,dreh), w/2, l/2, n*g+.14
    dach = dach or häuser.choice(ZIEGEL)
    rings(q,[rekt(a,b,-.4),rekt(a,b,h)],putz,caps=False)
    rings(q,[rekt(a+.012,b+.012,-.4),rekt(a+.012,b+.012,.15)],'Werkstein',caps=False)
    rings(q,[rekt(a+.01,b+.01,g+.02),rekt(a+.04,b+.04,g+.05),rekt(a+.01,b+.01,g+.09)],zier,caps=False)
    rings(q,[rekt(a+.01,b+.01,h-.11),rekt(a+.08,b+.08,h-.03),rekt(a+.08,b+.08,h)],zier,caps=False)
    m = max(2,round((w-.2)/.46))
    t = (w-.26)/m
    for s in (-1,1):                                # pilasters on the corners
        q.block(s*(a-.045),-b-.018,(h+g)/2,.09,.036,h-g-.2,zier)
    tür = m//2 if tor is None else tor
    for i in range(m):
        u = (i-(m-1)/2)*t
        arch(q,u,-b-.014,0.,.74*t,.44,min(.34*t,.16),zier,8)
        arch(q,u,-b-.024,0.,.6*t,.4,min(.28*t,.14),'Holz' if i == tür else 'Schaufenster',8)
        for k in range(1,n):
            z, hoch = k*g+.13, .3 if k == 1 else .25
            fenster(q,u,-b,z,.18,hoch,zier,2)
            if k == 1:                              # little pediments, round and pointed in turn
                q.face([(u-.13,-b-.03,z+hoch+.05),(u+.13,-b-.03,z+hoch+.05),*(((u+.07,-b-.03,z+hoch+.1),(u-.07,-b-.03,z+hoch+.1)) if i%2 else ((u,-b-.03,z+hoch+.115),))],zier)
                q.block(u,-b-.03,z+hoch+.04,.28,.05,.025,zier)
            elif laden:
                for s in (-1,1):
                    q.block(u+s*.15,-b-.016,z+.5*hoch,.085,.022,hoch,laden)
            if k < 3 and (i+k)%2 == 0:
                kasten(q,u,-b,z)
    for f in [Teil(q,0.,0.,0.,s*pi/2) for s in ((1,-1) if links else (1,))]:      # the gable walls that show
        for k in range(1,n+(form == 'traufe')):
            m_ = round(l/.6)-(k == n)
            for i in range(m_):
                fenster(f,(i-(m_-1)/2)*.58,-a,k*g+.13+.06*(k == n),.16,.26,zier,1+(k < n))
    if form == 'schweif':
        H = .56*w+.2
        kontur = [(s*a*e,h+H*z) for s,reihe in ((1,GIEBEL),(-1,GIEBEL[::-1])) for e,z in reihe]
        q.face([(u,-b-.012,z) for u,z in kontur],putz)
        q.face([(u,-b+.09,z) for u,z in reversed(kontur)],putz)
        for (u,z),(v,y) in zip(kontur,kontur[1:]):
            q.face([(u,-b-.012,z),(u,-b+.09,z),(v,-b+.09,y),(v,-b-.012,y)],zier)
        zug(q,[(u,-b-.02,z) for u,z in kontur],.026,zier,5)
        for s in (-1,1):                            # volutes
            q.tube((s*.83*a,-b-.045,h+.16*H),(s*.83*a,-b+.05,h+.16*H),.075,zier,n=10)
            q.tube((s*.53*a,-b-.045,h+.58*H),(s*.53*a,-b+.05,h+.58*H),.055,zier,n=10)
        lathe(q,0.,-b+.03,[(h+.98*H,.05),(h+H+.04,.055),(h+H+.12,.03),(h+H+.15,.05),(h+H+.2,.012)],zier,7)
        for u in (-.2,.2) if w > 1.6 else (0.,):
            fenster(q,u,-b-.012,h+.16*H,.16,.24,zier,2)
        q.tube((0.,-b-.02,h+.68*H),(0.,-b-.03,h+.68*H),.1,zier,n=14)
        q.tube((0.,-b-.02,h+.68*H),(0.,-b-.036,h+.68*H),.07,'smoke',n=14)
        sattel(q,w,l-.12,h,.84*H,dach,putz,.03,v=.07)
        for s in (-1,1):
            for v in (-.2,.35):
                gaube(q,s*.62*a,v*l,h+.3*H,putz,dach,s*pi/2)
        oben = h+.84*H
    else:
        k = .7*l
        if form == 'walm':
            walm(q,w,l,h,k,dach,.1,steil=.7)
        else:
            sattel(q,l,w,h,k,dach,putz,.08,pi/2)
        for i in range(m-1 if form != 'walm' else max(1,m-2)):
            gaube(q,(i-((m-1 if form != 'walm' else max(1,m-2))-1)/2)*t*1.02,-b*.78,h+.2*k,putz,dach)
        for i in range(max(1,m-2)):
            gaube(q,(i-(max(1,m-2)-1)/2)*t*1.02,-b*.42,h+.58*k,putz,dach,0.,.18)
        oben = h+k
    for s in (-.55,.5):
        q.block(s*a,.24*l,oben-.16,.2,.17,.66,'Schornstein')
        q.block(s*a,.24*l,oben+.19,.26,.23,.045,'Werkstein')
    return q


def schild(q, u, y, z, m='Gold'):
    """A wrought sign on its bracket."""
    q.tube((u,y,z),(u,y-.3,z+.02),.011,'Eisen',n=4)
    zug(q,[(u,y,z-.12),(u,y-.1,z-.02),(u,y-.2,z+.02)],.008,'Eisen',4)
    q.tube((u-.008,y-.22,z-.09),(u+.008,y-.22,z-.09),.07,m,n=10)


p = city_parts()
RICHT = .5                                          # the row at the little square looks to the lower right
x, d = -8.6,-50.6
for i,(w,n,putz,form,laden) in enumerate(((1.9,3,'Putz ocker','traufe','Lack grün'),(1.75,4,'Putz creme','schweif',None),(2.2,3,'Putz rosa','traufe','Lack grün'),(1.8,3,'Putz gelb','schweif','Lack weiß'),(2.3,3,'Putz grün','walm',None))):
    x, d = x+w/2*cos(RICHT), d+w/2*sin(RICHT)
    q = barockhaus(p,x,d,RICHT,w-.03,2.1,n,putz,form,None,laden,.5,dach=('Biber rot','Biber braun','Biber alt','Biber rot','Biber braun')[i],links=not i)
    if i in (1,3):
        schild(q,.42*w,-1.05,.72)
    x, d = x+w/2*cos(RICHT), d+w/2*sin(RICHT)
p.draw('Häuser am Platz',0,0,0)
REIHEN = []
for v,u0,u1 in ((-2.42,-4.8,-19.4),(2.42,-1.6,-34.)):               # both sides of the main street; the fronts look at each other
    u, i = u0, 0
    while u > u1:
        w = häuser.choice((1.6,1.8,2.,2.2))
        REIHEN.append((u-w/2,v,KURS+(pi if v < 0 else 0.),w-.03,2.1,häuser.choice((3,3,4,3)),FARBEN[(3*i+(v > 0))%len(FARBEN)],häuser.choice(('giebel','traufe','traufe','stufen','walm')),ZIEGEL[(i*5+(v > 0))%6]))
        u -= w
        i += 1
p = city_parts()
for u,v,a,w,l,n,putz,form,dach in REIHEN:
    x, d, _ = gasse.ort(u,v)
    if sicht(x,d,2.):
        haus(p,x,d,0.,a,w,l,n,putz,form,0,True,True,1,g=.48,dach=dach,steil=häuser.uniform(.9,1.1),rück=v < 0)
        if v < 0:                                   # their gable walls show as well
            fassade(Teil(p,x,d,0.,a-pi/2),l,-w/2,n,.48,1,False,None,.52,1)
for u,v,w,l,m in ((-7.2,-4.2,1.2,.9,'Putz ocker'),(-11.4,-4.3,1.4,.9,'Putz creme'),(-16.2,-4.2,1.2,.9,'Putz rosa')):   # sheds in the yards
    x, d, _ = gasse.ort(u,v)
    q = Teil(p,x,d,0.,KURS)
    q.block(0,0,.3,w,l,.76,m)
    sattel(q,l,w,.68,.34,'Biber alt',m,.06,pi/2)
    tafel(Teil(q,0.,0.,0.,0.),-.16,.16,.02,.5,-l/2-.012,'Holz')
p.draw('Häuser an der Hauptstraße',0,0,0)


def spitalkirche(p, x, d, dreh):
    """The small hexagonal church of the hospital beside the head of the bridge."""
    q, R, h = Teil(p,x,d,0.,dreh), 1.06, 1.9
    sechs = lambda r, z: [(r*cos(tau*i/6+pi/6),r*sin(tau*i/6+pi/6),z) for i in range(6)]
    rings(q,[sechs(R,-.4),sechs(R,h)],'Turmstein',caps=False)
    rings(q,[sechs(R+.03,-.4),sechs(R+.03,.16),sechs(R,.2)],'Werkstein',caps=False)
    rings(q,[sechs(R+.01,h-.1),sechs(R+.1,h-.02),sechs(R+.1,h+.02)],'Werkstein')
    for i in range(6):
        f = Teil(q,0.,0.,0.,tau*i/6)
        aus = R*cos(pi/6)
        spitz(f,0.,-aus-.012,.5,.44,1.12,'Werkstein',5)
        spitz(f,0.,-aus-.024,.54,.34,1.02,'Fensterlicht' if i in (0,1) else 'smoke',5)
        f.block(.016,-aus-.03,.9,.03,.02,.72,'Werkstein')
        e = Teil(q,0.,0.,0.,tau*i/6+pi/6)           # buttresses
        e.block(0.,-R-.05,.55,.17,.3,1.5,'Turmstein')
        e.face([(-.085,-R-.2,1.3),(.085,-R-.2,1.3),(.085,-R+.1,1.6),(-.085,-R+.1,1.6)],'Werkstein')
    rings(q,[sechs(R+.14,h),sechs(R+.14,h+.03),sechs(.16,h+1.42)],'Biber braun')
    lathe(q,0.,0.,[(h+1.34,.15),(h+1.72,.14),(h+1.74,.21),(h+1.84,.15),(h+1.98,.13),(h+2.4,.012)],'Kupfer',6,pi/6)
    for k in range(6):
        tafel(Teil(q,0,0,0.,k*tau/6),-.035,.035,h+1.48,h+1.66,-.128,'Schatten')
    q.vertical(0,0,h+2.35,h+2.6,.014,'Gold',.01,n=5)


p = city_parts()
spitalkirche(p,-5.7,-39.6,.12)
haus(p,-7.7,-41.9,0.,.12,2.3,1.6,2,'Putz creme','walm',0,True,False,2,g=.5,dach='Biber rot')
p.draw('Katharinenspital',0,0,0)


# --- The beer garden ---------------------------------------------------------------------------------------------------
group('22  •  Biergarten')
def mauerzug(p, punkte, h=.34, tor=()):
    """A garden wall with a coping of tiles."""
    for i,((x,d),(X,D)) in enumerate(zip(punkte,punkte[1:])):
        if i in tor:
            continue
        balken(p,[(x,d,-.1),(X,D,-.1)],.13,h+.1,'Gartenmauer')
        balken(p,[(x,d,h),(X,D,h)],.2,.05,'Biber alt')


GARTEN = Teil(None,5.2,-44.4,0.,.06)                # u to the right, v away from the viewer
G = lambda u, v: GARTEN.ort(u,v)[:2]
p = city_parts()
f = Teil(p,*GARTEN.at,GARTEN.dreh)
f.face([(-3.7,-3.7,BELAG),(4.5,-3.7,BELAG),(4.5,3.5,BELAG),(-3.7,3.5,BELAG)],'Kies')
for a,b in (((-3.7,-3.7),(4.5,-3.7)),((4.5,-3.7),(4.5,3.5)),((4.5,3.5),(-3.7,3.5)),((-3.7,3.5),(-3.7,-3.7))):
    f.face([(*a,BELAG-.1),(*b,BELAG-.1),(*b,BELAG),(*a,BELAG)],'Kies')
p.draw('Gravel',0,0,0)
for u,v,h in ((1.7,2.9,2.35),(3.7,3.,2.4),(4.2,.8,2.25),(-3.3,-1.1,2.15),(-.7,.2,2.2),(1.9,.7,2.3),(4.2,-2.2,2.05),(.1,3.,1.75)):      # low where the view goes to the steps
    baum(*G(u,v),BELAG,h,KASTANIE,1.3,38,10,.84,.36,10)
p = city_parts()
for i,(u,v) in enumerate(((-2.5,-2.7),(-.95,-2.75),(.65,-2.6),(2.3,-2.8),(-1.8,-1.55),(-.1,-1.5),(1.55,-1.45),(3.1,-1.3),(-1.9,-.3),(-.2,-.2),(-1.5,.95),(.3,1.1),(2.9,1.6))):
    x, d = G(u,v)
    biertisch(p,x,d,BELAG,(.1,.0,-.06)[i%3],(6,5,4,6,3)[i%5])
for u,v,m in ((-2.5,-2.7,'Tuch blau'),(2.3,-2.8,'Tuch blau'),(-.1,-1.5,'Tuch blau'),(-1.9,-.3,'Tuch blau')):
    schirm(p,*G(u,v+.02),BELAG,m,.66,.98)
q = Teil(p,*G(3.4,-.3),BELAG,.2)                    # the bar
rings(q,[rekt(.62,.4,-.1),rekt(.62,.4,.74)],'Holz',caps=False)
tafel(q,-.5,.5,.32,.64,-.412,'Schaufenster')
q.block(0,-.48,.31,1.14,.18,.04,'Lack holz')
sattel(q,.8,1.24,.74,.38,'Biber alt','Holz',.1,pi/2)
for i in range(8):
    a, b, m = -.62+1.24*i/8, -.62+1.24*(i+1)/8, ('Tuch blau','Tuch weiß')[i%2]
    q.face([(a,-.76,.58),(b,-.76,.58),(b,-.42,.72),(a,-.42,.72)],m)
steht(q,-.2,-.68,0.,'f1e6d2')
steht(q,.25,-.74,0.,'3f6a8f')
MASTEN = [(-3.6,-3.55),(-.4,-3.6),(2.6,-3.6),(4.4,-3.5),(-3.55,-.9),(4.45,-.9),(-.7,.3),(2.4,-.8)]
for u,v in MASTEN:
    p.vertical(*G(u,v),-.05,1.24,.022,'Holz',n=5)
for i,j in ((0,1),(1,2),(2,3),(0,4),(3,5),(1,6),(4,6),(2,7),(6,7),(7,5)):       # strings of bulbs
    (a,b), (c,e) = G(*MASTEN[i]), G(*MASTEN[j])
    n = max(8,round(hypot(c-a,e-b)/.24))
    seil = [(a+(c-a)*k/n,b+(e-b)*k/n,1.22-.24*sin(pi*k/n)) for k in range(n+1)]
    zug(p,seil,.005,'Dunkel',3)
    for x,d,z in seil[1:-1]:
        lathe(p,x,d,[(z-.07,.012),(z-.045,.032),(z-.01,.012)],'Laternenglas',5)
for u,v,w in ((-1.8,-2.1,24.),(1.4,-2.1,24.),(-.6,-.4,20.),(3.2,-1.,18.)):
    lampen.append(((*G(u,v),1.1),w))
x, d = G(.22,-3.62)                                 # a mast with the white and blue flag
p.vertical(x,d,-.05,2.5,.022,'Lack weiß',.014,n=6)
p.vertical(x,d,2.5,2.56,.035,'Gold',.02,n=7)
tricolour('Fahne am Biergarten',x,d,2.46,.62,('f4f1e8','4d8fc4','f4f1e8'),pi*.96)
mauerzug(p,[G(-3.8,-3.85),G(-1.2,-3.85)],.3)
mauerzug(p,[G(.1,-3.85),G(4.65,-3.85),G(4.65,3.6)],.3)
p.draw('Biergarten',0,0,0)
for u,v,r in ((-3.5,-3.45,.24),(-2.7,-3.5,.22),(1.2,-3.5,.24),(3.8,-3.45,.26)):
    strauch(*G(u,v),BELAG,r,LINDE,5,(ROT,WEISS))

# --- Kitchen gardens and the monastery --------------------------------------------------------------------------------
group('23  •  Gärten')
p = city_parts()
def beet(p, x, d, a, w, l, art):
    """A bed with rows of vegetables or flowers."""
    q = Teil(p,x,d,0.,a)
    q.block(0,0,.0,w,l,.1,'Erde')
    for i in range(max(2,round(w/.17))):
        for j in range(max(2,round(l/.17))):
            u, v = -w/2+.1+(w-.2)*i/max(1,round(w/.17)-1), -l/2+.1+(l-.2)*j/max(1,round(l/.17)-1)
            x_, d_, _ = q.ort(u,v)
            if art == 'salat':
                for k in range(3):
                    r = 2.1*k+i
                    e = xyz(cos(r),sin(r),0)*.07
                    c = xyz(x_,d_,.05)
                    laub.face([c-e*.3,c+xyz(-sin(r),cos(r),0)*.05+auf*.05,c+e+auf*.06,c-xyz(-sin(r),cos(r),0)*.05+auf*.05],(4,3,12)[(i+k)%3])
            elif art == 'bohnen':
                if j%2 == 0:
                    q.tube((u,v,.04),(u+.01,v,.42),.008,'Holz',n=3)
                    for k in range(5):
                        r, z = 2.3*k+j, .1+.07*k
                        e = xyz(cos(r),sin(r),0)*.08
                        c = xyz(x_,d_,z)
                        laub.face([c-auf*.05,c+e*.6-xyz(-sin(r),cos(r),0)*.04,c+e+auf*.05,c+e*.6+xyz(-sin(r),cos(r),0)*.04],(2,3,14)[k%3])
            else:
                blume(x_,d_,.05+.05*((i+j)%2),grün.choice(((ROT,GELB),(ROSA,WEISS),(LILA,WEISS))[art%3 if isinstance(art,int) else 0]),.08)


NUTZ = Teil(None,13.2,-43.6,0.,.24)
N = lambda u, v: NUTZ.ort(u,v)[:2]
for i in range(4):
    for j in range(3):
        x, d = N(-1.8+1.2*i,-1.6+1.6*j)
        beet(p,x,d,NUTZ.dreh,.92,1.3,('salat','bohnen',i+j,'salat',i)[(i+2*j)%5])
mauerzug(p,[N(-2.6,-2.7),N(2.9,-2.7),N(2.9,3.),N(-2.6,3.)],.32)
q = Teil(p,*N(2.2,2.3),0.,.24)                      # a glasshouse
rings(q,[rekt(.6,.36,0.),rekt(.6,.36,.36)],'Lack weiß',caps=False)
for i in range(5):
    tafel(q,-.55+.225*i,-.37+.225*i,.05,.34,-.372,'cool')
sattel(q,.72,1.2,.36,.26,'cool','cool',.02,pi/2,ort='Lack weiß')
steht(Teil(p,*N(-1.2,-.8),.0,.4),0.,0.,0.,'8d5f86')
steht(Teil(p,*N(1.2,.9),.0,2.4),0.,0.,0.,'e2ad55')
p.draw('Gärten',0,0,0)
p = city_parts()
q = Teil(p,15.,-50.2,0.,-.34)                      # the former monastery: a church with one tower and a long wing
q.block(0.,1.6,.8,1.5,3.2,2.5,'Putz weiß')
sattel(q,1.5,3.2,2.05,1.15,'Biber braun','Putz weiß',.06,v=1.6)
for t in (-1,1):
    f = Teil(q,0.,0.,0.,t*pi/2)
    for i in range(4):
        arch(f,t*(.6+.72*i),-.762,.5,.3,1.2,.15,'Weißer Stuck',7)
        arch(f,t*(.6+.72*i),-.774,.54,.22,1.1,.11,'Fensterlicht' if i%2 else 'smoke',7)
for u in (-.7,-.28,.28,.7):                         # its west front: pilasters, a portal, windows and a niche
    q.block(u,-.03,1.02,.09,.06,2.02,'Weißer Stuck')
q.block(0.,-.05,2.06,1.62,.12,.09,'Weißer Stuck')
arch(q,0.,-.016,0.,.44,.72,.22,'Weißer Stuck',8)
arch(q,0.,-.028,0.,.32,.62,.16,'Holz',8)
arch(q,0.,-.016,1.02,.4,.78,.2,'Weißer Stuck',8)
arch(q,0.,-.028,1.06,.3,.7,.15,'Fensterlicht',8)
for u in (-.49,.49):
    fenster(q,u,0.,.95,.15,.5,'Weißer Stuck',2)
q.tube((0.,-.01,2.52),(0.,-.03,2.52),.2,'Weißer Stuck',n=16)
q.tube((0.,-.02,2.52),(0.,-.038,2.52),.14,'smoke',n=16)
q.vertical(0.,.02,3.2,3.62,.02,'Gold',.012,n=5)
q.block(0.,.02,3.5,.16,.02,.022,'Gold')
t = Teil(q,-.95,.2)
rings(t,[rekt(.4,.4,-.4),rekt(.38,.38,3.3)],'Putz ocker',caps=False)
for z in (1.2,2.3,3.22):
    rings(t,[rekt(.4,.4,z),rekt(.45,.45,z+.04),rekt(.4,.4,z+.1)],'Weißer Stuck',caps=False)
for f,b,aus,k in seiten(t,.77,.77):
    arch(f,0.,-aus-.014,2.5,.26,.56,.13,'Schatten',7)
    fenster(f,0.,-aus-.01,1.55,.15,.3,'Weißer Stuck')
lathe(t,0,0,[(3.3,.5),(3.38,.5),(3.52,.42),(3.7,.22),(3.76,.2),(4.,.19),(4.02,.27),(4.16,.2),(4.3,.07),(4.7,.01)],'Kupfer',8,pi/8)
haus(p,*q.ort(2.4,1.9)[:2],0.,-.42,3.2,1.8,3,'Putz ocker','walm',0,True,False,2,g=.52,dach='Biber rot')
p.draw('St. Mang',0,0,0)

# --- The little square, and the roofs and gardens along the lower edge ------------------------------------------------
group('24  •  Kleiner Platz')


def marktstand(p, x, d, a, tuch, waren):
    """A stall with crates under a striped awning."""
    q = Teil(p,x,d,BELAG,a)
    for u in (-.5,.5):
        for v in (-.3,.3):
            q.tube((u,v,0),(u,v,.72+.1*(v > 0)),.016,'Holz',n=4)
    q.block(0,0,.14,1.,.5,.28,'Holz')
    for i in range(8):
        u, u1, m = -.62+.155*i, -.62+.155*(i+1), tuch if i%2 else 'Tuch weiß'
        q.face([(u,-.5,.62),(u1,-.5,.62),(u1,.42,.86),(u,.42,.86)],m)
        q.face([(u,.42,.85),(u1,.42,.85),(u1,-.5,.61),(u,-.5,.61)],m)
        tafel(q,u,u1,.53,.62,-.502,m)
    for i in range(4):
        for v in (-.13,.12):
            u = -.375+.25*i
            q.block(u,v,.31,.22,.22,.07,'Holz')
            if waren == 'blumen':
                for k in range(6):
                    e, f, g = q.ort(u+.07*cos(1.05*k),v+.07*sin(1.05*k),.35)
                    blume(e,f,g,grün.choice((ROT,GELB,WEISS,ROSA,LILA)),.06)
            else:
                m = wurf.choice(('c5362a','f2a63c','7fa544','efc452','8e4a51','5d9471'))
                for j in range(5):
                    q.vertical(u+.06*cos(1.3*j),v+.06*sin(1.3*j),.34,.4,.045,m,.025,n=5)
    steht(q,.1,.42,0.,wurf.choice(KLEIDER))


p = city_parts()
q = Teil(p,1.5,-50.3,BELAG)                         # a fountain with a column
lathe(q,0,0,[(0.,.8),(.08,.8),(.08,.66),(.3,.66),(.34,.72),(.34,.6),(.2,.58)],'Treppenstein',12)
lathe(q,0,0,[(.2,.58),(.21,0.)],'cool',12)
lathe(q,0,0,[(.18,.12),(.5,.1),(.54,.17),(.62,.17),(.9,.09),(1.2,.07),(1.24,.12),(1.3,.12)],'Treppenstein',10)
lathe(q,0,0,[(1.3,.07),(1.44,.08),(1.6,.055),(1.68,.05),(1.7,.045),(1.78,.055),(1.84,.02)],'Bildstein',8)
FRONT = Teil(None,-8.12,-51.52,0.,RICHT)            # along the house fronts, v away from the viewer
for u,v,m,g in ((2.6,-.75,'Tuch rot',3),(3.5,-.95,'Tuch rot',2),(4.4,-.75,'Tuch rot',4),(7.2,-.8,'Tuch gelb',2),(8.1,-.95,'Tuch gelb',3)):
    x, d, _ = FRONT.ort(u,v)
    tisch(p,x,d,BELAG,wurf.uniform(0.,1.),g)
    schirm(p,x,d,BELAG+.2,m,.44,.56)
for u,v,h in ((.5,-1.35,1.25),(5.9,-1.55,1.3)):
    x, d, _ = FRONT.ort(u,v)
    baum(x,d,BELAG,h,LINDE,1.1,20,7,.95,.4)
for x,d,h in ((3.4,-49.6,1.45),(9.4,-49.8,1.5),(.75,-47.6,1.5)):
    baum(x,d,BELAG,h,LINDE,1.15,24,8,.9,.38)
for x,d,a,m,w in ((4.4,-50.7,.05,'Tuch rot','obst'),(6.,-50.75,.02,'Tuch grün','blumen'),(7.6,-50.8,-.03,'Tuch gelb','obst')):
    marktstand(p,x,d,a,m,w)
for x,d,a in ((-1.6,-50.4,.5),(12.6,-52.,0.)):
    bank(p,x,d,BELAG,a+pi,2)
p.draw('Kleiner Platz',0,0,0)

# --- Roofs and gardens along the lower edge ---------------------------------------------------------------------------
group('25  •  Am unteren Rand')
p = city_parts()
for x,d,a,w,l,n,putz,form,dach in ((-17.8,-61.2,-.3,2.4,2.1,2,'Putz gelb','traufe','Biber braun'),(-14.6,-62.9,-.2,2.1,2.3,2,'Putz creme','giebel','Biber rot'),(-11.9,-63.6,-.06,2.7,2.1,2,'Putz lachs','traufe','Biber alt'),(-9.1,-64.,.05,2.2,2.2,2,'Putz weiß','giebel','Biber braun'),(-6.4,-64.2,-.02,2.6,2.1,2,'Putz ocker','walm','Biber rot'),(-3.7,-64.4,.0,2.1,2.3,2,'Putz grün','stufen','Biber dunkel'),
        (.6,-64.6,.04,2.6,2.1,2,'Putz creme','traufe','Biber rot'),(3.3,-64.4,.02,2.,2.3,2,'Putz rosa','giebel','Biber alt'),(5.9,-64.2,.02,2.6,2.1,2,'Putz sand','traufe','Biber braun'),(8.7,-63.9,-.06,2.2,2.2,2,'Putz weiß','walm','Biber rot'),(11.4,-63.4,.1,2.4,2.1,2,'Putz gelb','giebel','Biber dunkel'),(14.2,-62.6,.16,2.5,2.1,2,'Putz creme','traufe','Biber rot'),(17.2,-61.6,.24,2.4,2.1,2,'Putz lachs','giebel','Biber braun')):
    haus(p,x,d,-.3,a,w,l,n,putz,form,0,True,False,1,g=.46,steil=.85,dach=dach)
for x,d,a,m in ((-13.2,-60.4,.1,'Holz'),(-5.1,-61.4,-.2,'Putz creme'),(7.3,-61.3,.1,'Holz'),(12.9,-60.4,.3,'Putz ocker')):          # sheds
    q = Teil(p,x,d,0.,a)
    q.block(0,0,.26,.9,.7,.66,m)
    sattel(q,.7,.9,.58,.3,'Biber alt',m,.06,pi/2)
for x,d,a,w,l,art in ((-10.6,-59.6,.1,1.4,.9,'salat'),(-8.9,-59.7,.1,1.3,.9,0),(-10.4,-60.9,.1,1.4,.8,'bohnen'),(-3.,-60.6,0.,1.5,.9,1),(-1.2,-60.7,0.,1.3,.9,'salat'),
        (-1.4,-61.9,0.,1.4,.8,'bohnen'),(2.9,-60.7,.05,1.4,.9,'salat'),(4.6,-60.6,.05,1.3,.9,2),(9.4,-60.3,-.05,1.4,.9,'bohnen'),(11.,-60.2,-.05,1.3,.9,'salat'),(15.2,-59.4,.2,1.5,1.,1)):
    beet(p,x,d,a,w,l,art)
RAND = lambda x, o: float(np.interp(x,*UNTEN))-o
zaun = [(float(x),RAND(x,.16)) for x in np.arange(-14.8,24.,1.1)]
for (x,d),(X,D) in zip(zaun,zaun[1:]):              # a paling fence towards the lane, with gates
    if int(x*7)%5 == 0:
        continue
    balken(p,[(x,d,.1),(X,D,.1)],.03,.035,'Lack weiß')
    balken(p,[(x,d,.27),(X,D,.27)],.03,.035,'Lack weiß')
    for i in range(9):
        p.block(x+(X-x)*i/9,d+(D-d)*i/9-.02,.2,.055,.02,.38,'Lack weiß')
for x,o,g in ((-6.6,3.8,2),(1.4,4.2,3)):
    tisch(p,x,RAND(x,o),0.,.4,g)
    schirm(p,x,RAND(x,o),.2,'Tuch grün' if x < 0 else 'Tuch gelb',.48,.62)
p.draw('Dächer am Rand',0,0,0)
for (x0,x1,o) in ((-14.4,-7.4,1.6),(-4.4,.4,1.5),(5.6,13.6,1.5),(15.4,22.,1.4)):          # hedges, bushes in flower
    hecke([(float(x),RAND(x,o)) for x in np.arange(x0,x1,1.2)],.32,.26,grün.choice((LINDE,KASTANIE)))
for x0,o in ((-12.6,-59.),(-7.6,-59.),(-.3,-58.6),(6.4,-58.6),(13.,-58.6)):
    hecke([(x0,o+2.),(x0+.1,o),(x0+.1,o-2.4)],.3,.22,LINDE)
for x,o,h,t in ((-14.,2.9,1.8,LINDE),(-9.2,2.5,1.5,AHORN),(-7.3,3.4,1.7,KASTANIE),(-4.6,2.4,1.6,ESCHE),(-.6,3.2,1.8,LINDE),(1.9,2.4,1.5,AHORN),(5.2,3.,1.7,LINDE),(8.2,2.6,1.6,ESCHE),(10.6,3.6,1.7,KASTANIE),(12.2,2.4,1.5,LINDE),(16.,2.8,1.8,ESCHE),(19.4,2.4,1.9,LINDE),(-18.4,-3.,1.9,ESCHE)):
    x_, d_ = x, RAND(max(x,-15.6),o)
    if sicht(x_,d_,1.4):
        baum(x_,d_,0.,h,t,1.15,28,9)
for x,o,r in ((-11.6,.7,.34),(-8.4,.75,.36),(-5.6,.8,.34),(-3.2,.7,.38),(-1.8,.8,.34),(.9,.7,.36),(3.1,.8,.38),(4.4,.7,.34),(7.2,.75,.36),(9.6,.8,.34),(11.6,.7,.36),(14.4,.75,.36),(17.4,.7,.38)):
    strauch(x,RAND(x,o),0.,r,None,6,grün.choice(((ROT,ROSÉ),(ROSA,WEISS),(GELB,WEISS),(LILA,WEISS))))
wiesenblumen(lambda x,d: d < RAND(x,.5),lambda x,d: 0.,-14.,20.,-62.,-55.,46,(WEISS,GELB,ROSA,ROT,LILA))
p = city_parts()
for x,o,w in ((-10.6,1.5,30.),(-5.6,-1.,32.),(-.2,-1.,32.),(5.8,-1.,32.),(11.2,1.4,30.),(16.4,-1.,24.),(-2.6,2.6,26.),(3.,2.6,24.),(-14.,-1.,24.)):
    a, b, _ = PLATZ.bei(PLATZ.quer(x),o)
    laterne(p,a,b,BELAG,1.2,w)
for u,v,w in ((-6.,1.15,22.),(-10.4,-1.15,22.),(-15.,1.15,22.),(-20.,-1.15,20.),(-25.,1.15,20.)):
    laterne(p,*gasse.ort(u,v)[:2],BELAG,1.2,w)
for x,o,w in ((10.6,-.55,20.),(5.4,-.55,22.),(-.8,-.55,22.),(-6.6,-.5,20.)):
    a, b, _ = WEG.bei(WEG.quer(x),o)
    laterne(p,a,b,BELAG,1.05,w)
for x,o,k,m,wer in ((8.4,.12,0,'Lack rot','3f6a8f'),(3.2,-.14,1,'Lack blau','e2ad55'),(1.9,-.1,1,'Lack grün','c9503f'),(-3.8,.1,0,'Lack weiß','8d5f86')):
    a, b, c = WEG.bei(WEG.quer(x),o)
    rad(p,a,b,BELAG,c+(pi if k else 0.),m,wer)
for x,o,k,m,wer in ((-3.4,.3,0,'Lack rot','5e7f63'),(9.6,-.4,1,'Lack blau','f1e6d2'),(-8.6,.2,1,'Lack grün','d98a70'),(3.6,-.6,0,'Lack weiß','3f6a8f')):
    a, b, c = PLATZ.bei(PLATZ.quer(x),o)
    rad(p,a,b,BELAG,c+(pi if k else 0.),m,wer)
for i in range(9):                                  # bicycles in a row at the garden wall
    a, b = G(-3.3+.3*i,-4.15) if i < 7 else G(1.2+.32*(i-7),-4.15)
    rad(p,a,b,BELAG,GARTEN.dreh+1.35,('Lack rot','Lack blau','Lack weiß','Lack grün')[i%4])
for x,o,g in ((9.4,-.62,2),(4.4,-.62,2),(-2.4,-.62,1)):
    a, b, c = WEG.bei(WEG.quer(x),o*1.1)
    bank(p,a,b,BELAG,c+pi,g)
p.draw('Platz und Uferweg',0,0,0)
for x,o,g in ((6.4,.1,2),(4.,.2,3),(.4,.12,2),(-1.8,-.1,2),(-5.,.1,3),(11.4,0.,2),(14.6,.1,2)):
    a, b, _ = WEG.bei(WEG.quer(x),o)
    leute.append((a,b,BELAG,g))
for x,o,g in ((-11.4,.4,2),(-9.8,.6,3),(-6.6,-.4,2),(-5.2,.9,3),(-3.4,1.6,2),(-2.2,.2,3),(-1.2,-.7,2),(-.3,2.1,2),(.6,1.2,3),(2.6,.9,2),(3.8,-.4,3),(4.9,1.3,2),(5.6,.7,3),(6.8,1.2,2),(8.8,.4,2),(10.6,-.6,3),(13.6,.2,2),(16.,.6,2)):
    a, b, _ = PLATZ.bei(PLATZ.quer(x),o)
    leute.append((a,b,BELAG,g))
for u in np.arange(-2.6,-34.,-1.5):
    a, b, _ = gasse.ort(float(u)+leben.uniform(-.5,.5),leben.uniform(-.8,.8))
    leute.append((a,b,BELAG,leben.choice((1,2,2,3))))
for x,o in ((7.4,1.6),(10.8,1.7),(13.8,1.6),(-4.4,1.7),(17.,1.7),(22.,1.7)):       # trees along the bank
    a, b, _ = UFER.bei(UFER.quer(x),o+1.)
    weide(a,b,0.,1.9,1.1) if x in (10.8,17.) else baum(a,b,0.,1.7,grün.choice((ESCHE,LINDE)),1.15,28,9)
for s in np.arange(1.,UFER.lang-1.,.6):             # and reeds at the water
    if not STUFEN[0]-.8 < s < STUFEN[1]+.8:
        x, d, _ = UFER.bei(float(s)+grün.uniform(-.2,.2),grün.uniform(.4,.9))
        u, v, _ = Teil(None,0.,0.,0.,-KURS).ort(x-NORD[0],d-NORD[1])
        if sicht(x,d,1.) and abs(v) > 1.4:
            schilf(x,d,-.62,7)
for x,d,h in ((-17.4,-22.6,1.7),(-19.6,-20.8,1.6),(-21.4,-17.8,1.7),(-23.4,-19.2,1.8),(-20.8,-24.,1.7),(-24.4,-14.8,1.6),(-26.4,-12.2,1.7),(-22.8,-22.4,1.8),(-25.8,-17.,1.8),(-28.6,-9.4,1.7),(-29.6,-12.8,1.7),(-18.6,-26.8,1.8),(-31.4,-5.4,1.7),(-16.4,-26.2,1.6),
        (20.2,-41.6,1.9),(22.6,-43.,1.9),(24.6,-41.8,1.8),(20.8,-45.4,1.9),(9.6,-41.9,1.6)):
    if sicht(x,d,1.4):
        parkbaum(x,d,0.,h,grün.choice((LINDE,ESCHE,KASTANIE,AHORN)),1.15)
for x,d,h,t in ((-7.9,-44.6,1.6,KASTANIE),(-9.2,-46.9,1.5,LINDE),(-5.4,-42.9,1.5,AHORN),(-3.2,-42.6,1.6,LINDE),(-1.,-41.2,1.5,ESCHE),(-10.8,-49.6,1.6,LINDE),(-12.4,-52.6,1.6,ESCHE),
        (-3.4,-40.2,1.3,LINDE),(.4,-43.6,1.5,KASTANIE),(-18.8,-53.4,1.9,LINDE),(17.8,-44.4,1.8,LINDE),(20.2,-47.,1.8,KASTANIE),(18.6,-48.9,1.7,LINDE),(11.6,-48.4,1.6,KASTANIE),
        (-15.,-52.9,1.8,KASTANIE),(-17.2,-55.2,1.8,ESCHE),(-20.4,-56.6,1.9,LINDE),(-13.2,-50.8,1.5,AHORN),(9.9,-44.2,1.5,AHORN)):
    if sicht(x,d,1.4):
        baum(x,d,0.,h,t,1.15,28,9)
hecke([(-9.4,-45.6),(-7.4,-44.2),(-5.2,-42.2),(-3.2,-40.9),(-.6,-39.9)],.3,.24,LINDE)
hecke([(-2.,-44.6),(-.4,-42.4),(.2,-40.2)],.3,.24,KASTANIE)
hecke([(-14.6,-53.7),(-12.,-52.6),(-9.4,-51.2)],.3,.24,LINDE)
hecke([(-19.6,-54.8),(-16.4,-55.2)],.3,.24,LINDE)
for x,d,r in ((-6.9,-43.6,.34),(-4.4,-42.6,.36),(-2.5,-42.,.34),(-1.4,-43.9,.36),(-8.6,-46.,.34),(-10.,-47.8,.36),(-3.9,-39.9,.3),(-7.4,-38.6,.32),(-4.1,-38.9,.3),(9.6,-46.8,.34),(9.8,-45.4,.3)):
    strauch(x,d,0.,r,None,6,grün.choice(((ROT,ROSÉ),(ROSA,WEISS),(GELB,WEISS),(LILA,WEISS))))
ufer_ = lambda x, d: UFER.nah(x,d)[0] > 2.2 and abs(WEG.nah(x,d)[0]) > .5 and d > float(np.interp(x,*OBEN))+.3 and not (1.2 < x < 10. and d < -40.4) and not (9.9 < x < 16.6 and d < -40.)
wiesenblumen(ufer_,lambda x,d: -.02,-8.,20.,-48.,-35.,80,(WEISS,WEISS,GELB,ROSÉ,LILA))
gepflanzt('Stadtamhof')

# --- Boats and swans ---------------------------------------------------------------------------------------------------
group('08  •  Schiffe')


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


def ausflugsschiff(p, x, d, a, L=4.4, W=1.15):
    """The excursion boat: a flat white hull, a long glass saloon and people on the open deck."""
    fahrt(x,d,a,L,W,.75)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.34,.3,.46),'Lack weiß','Lack blau',heck=.86)
    form = lambda k, z: [(u*L,k*v*W,z) for u,v in ((-.3,-.41),(.2,-.41),(.31,-.28),(.355,0.),(.31,.28),(.2,.41),(-.3,.41))]
    rings(q,[form(1.,.22),form(1.,.35)],'Lack weiß',caps=False)
    rings(q,[form(.99,.35),form(.94,.63)],'Schaufenster')
    rings(q,[form(1.,.63),form(1.02,.66),form(1.,.7)],'Lack weiß')
    for i in range(12):                             # posts between the panes
        u = (-.29+.0465*i)*L
        for s in (-1,1):
            q.tube((u,s*.413*W,.35),(u,s*.392*W,.64),.012,'Lack weiß',n=4)
    for s in (-1,1):                                # the open upper deck
        zug(q,[(-.3*L,s*.38*W,.93),(.17*L,s*.38*W,.93)],.011,'Stahl',4)
        for i in range(9):
            q.vertical((-.3+.0588*i)*L,s*.38*W,.68,.93,.009,'Stahl',n=4)
    for i in range(6):
        u = (-.26+.062*i)*L
        for s in (-1,1):
            q.block(u,s*.19*W,.78,.07,.28*W,.03,'Lack holz')
            if (i*3+s)%4:
                sitzt(q,u,s*(.12+.11*(i%2))*W,.79,wurf.choice(KLEIDER),.37)
    q.block(.235*L,0,.81,.36,.4,.22,'Lack weiß')
    q.block(.235*L+.02,0,.855,.36,.42,.1,'smoke')
    for i in range(3):
        sitzt(q,(-.44+.035*i)*L,(-.2+.2*i)*W,.28,wurf.choice(KLEIDER),.38)
    q.vertical(-.495*L,0,.28,.82,.012,'Lack weiß',n=4)
    x, d, z = q.ort(-.495*L,0.,.83)
    tricolour('Fahne am Heck',x,d,z,.36,('f4f1e8','4d8fc4','f4f1e8'),a+pi*.92)


def flussschiff(p, x, d, a, L=6.6, W=1.2, streif='Lack blau', decks=2):
    """A moored river cruiser: a long white hull with rows of cabin windows and a sun deck."""
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.42,.4,.52),'Lack weiß',streif,heck=.92,tief=.02)
    for i in range(int(L/.3)-4):                    # cabin windows along the hull
        for s in (-1,1):
            u = -.42*L+.3*(i+.5)
            f = [(u-.1,s*(W/2+.02),.13),(u+.1,s*(W/2+.02),.13),(u+.1,s*(W/2+.02),.23),(u-.1,s*(W/2+.02),.23)]
            q.face(f if s < 0 else f[::-1],SCHEIBEN[i%10])
    for k in range(decks):
        z = .4+.36*k
        form = lambda f, z: [(u*L,f*v*W,z) for u,v in ((-.44,-.43),(.3-.05*k,-.43),(.37-.05*k,-.26),(.39-.05*k,0.),(.37-.05*k,.26),(.3-.05*k,.43),(-.44,.43))]
        rings(q,[form(1.,z),form(1.,z+.08)],'Lack weiß',caps=False)
        rings(q,[form(.985,z+.08),form(.975,z+.3)],'Schaufenster',caps=False)
        rings(q,[form(1.03,z+.3),form(1.03,z+.36)],'Lack weiß')
        for i in range(int(.74*L/.34)):
            for s in (-1,1):
                q.block((-.43*L)+.34*i+.05,s*.428*W,z+.19,.05,.02,.23,'Lack weiß')
    z = .4+.36*decks
    for s in (-1,1):
        zug(q,[(-.42*L,s*.4*W,z+.2),(.2*L,s*.4*W,z+.2)],.01,'Stahl',4)
        for i in range(12):
            q.vertical((-.42+.0563*i)*L,s*.4*W,z,z+.2,.008,'Stahl',n=3)
    q.block(.12*L,0,z+.12,.5,.6,.24,'Lack weiß')
    q.block(.12*L+.02,0,z+.15,.5,.62,.11,'smoke')
    for i in range(4):
        schirm(q,(-.36+.1*i)*L,.0,z,'Tuch blau',.28,.36,6)
    x, d, z = q.ort(-.49*L,0.,1.12)
    q.vertical(-.49*L,0,.4,1.12,.012,'Lack weiß',n=4)
    tricolour('Fahne am Heck',x,d,z,.36,('f4f1e8','4d8fc4','f4f1e8'),a+pi*.92)


def ruderboot(p, x, d, a, m, gäste=0, unterwegs=False):
    if unterwegs:
        fahrt(x,d,a,1.15,.4,.36)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,1.15,.42,(.17,.14,.2),m,'Lack weiß','Holz',.7,.09)
    for u in (-.3,.02,.28):
        q.block(u,0,.12,.1,.36,.025,'Lack holz')
    if gäste:
        sitzt(q,.02,0.,.12,wurf.choice(KLEIDER),.36)
        for s in (-1,1):
            q.tube((-.06,s*.12,.27),(.02,s*.66,.04),.011,'Holz',n=4)
            q.block(.03,s*.72,.03,.05,.13,.014,'Holz')
    if gäste > 1:
        sitzt(q,-.32,0.,.12,wurf.choice(KLEIDER),.36)


def zille(p, x, d, a, gäste=2, L=1.9, unterwegs=True):
    """A flat wooden punt of the Danube with raised ends and a boatman who stands."""
    if unterwegs:
        fahrt(x,d,a,L,.42,.3)
    q = Teil(p,x,d,PEGEL,a)
    spant = [(t*L,b,z) for t,b,z in ((-.5,.13,.17),(-.36,.2,.09),(-.12,.225,.07),(.12,.225,.07),(.36,.18,.1),(.5,.09,.2))]
    for (u,b,z),(v,c,y) in zip(spant,spant[1:]):
        for s in (-1,1):
            f = [(u,s*b*.8,z-.13),(v,s*c*.8,y-.13),(v,s*c,y+.07),(u,s*b,z+.07)]
            q.face(f if s < 0 else f[::-1],'Lack holz')
            q.face(f[::-1] if s < 0 else f,'Holz')
        q.face([(u,-b*.9,z-.03),(v,-c*.9,y-.03),(v,c*.9,y-.03),(u,b*.9,z-.03)],'Holz')
    for i in range(gäste):
        sitzt(q,(-.02+.24*i),(-.05 if i%2 else .05),.08,wurf.choice(KLEIDER),.36)
    if unterwegs:
        steht(q,-.36*L,0.,.08,'3f6a8f',.38)
        q.tube((-.36*L+.04,.07,.42),(-.5*L-.24,.2,-.06),.012,'Holz',n=4)


def kajak(p, x, d, a, m):
    fahrt(x,d,a,.95,.2,.3)
    q = Teil(p,x,d,PEGEL,a)
    for (u,b),(v,c) in zip(((-.48,.004),(-.3,.075),(0.,.1),(.3,.075),(.48,.004)),((-.3,.075),(0.,.1),(.3,.075),(.48,.004))):
        for s in (-1,1):
            f = [(u,s*b,.03),(v,s*c,.03),(v,0.,.085),(u,0.,.085)]
            q.face(f if s < 0 else f[::-1],m)
            f = [(u,s*b*.6,-.05),(v,s*c*.6,-.05),(v,s*c,.03),(u,s*b,.03)]
            q.face(f if s < 0 else f[::-1],m)
    q.vertical(-.04,0,.07,.24,.045,wurf.choice(KLEIDER),.055,n=6)
    q.vertical(-.04,0,.24,.33,.03,'Haut',.034,n=6)
    q.vertical(-.04,0,.31,.36,.042,'Tuch rot',.026,n=6)
    q.tube((.08,-.34,.12),(.08,.34,.26),.01,'Eisen',n=4)
    q.block(.08,-.37,.115,.05,.13,.02,m)
    q.block(.08,.37,.265,.05,.13,.02,m)


def schwan(p, x, d, a, k=1.):
    q = Teil(p,x,d,PEGEL,a,k)
    for u0,u1,r0,r1,z0,z1 in ((-.15,-.07,.015,.07,.09,.06),(-.07,.05,.07,.075,.06,.055),(.05,.13,.075,.03,.055,.06)):
        q.tube((u0,0,z0),(u1,0,z1),r0,'Schwan',r1,8)
    zug(q,[(.1,0,.07),(.16,0,.13),(.14,0,.21),(.165,0,.255),(.2,0,.25)],.018,'Schwan',6)
    q.tube((.2,0,.25),(.245,0,.235),.012,'Tuch gelb',.004,5)


p = city_parts()
ausflugsschiff(p,5.3,-10.6,radians(168.))
for x,L,streif in ((-9.4,6.2,'Lack blau'),(-20.4,5.2,'Lack rot')):
    s = STADT.quer(x)
    a, b, c = STADT.bei(s,.95)
    if x > -12:
        flussschiff(p,a,b,c,L,1.15,streif)
    else:
        flussschiff(p,a,b,c+.05,L,1.1,streif)
zille(p,.2,-14.4,radians(205.),2)
zille(p,9.6,-16.2,radians(-18.),1)
ruderboot(p,12.2,-10.4,radians(150.),'Lack grün',2,True)
ruderboot(p,15.2,-15.2,radians(-30.),'Lack rot',2,True)
for x,d,a,m in ((3.,-29.2,174.,'Lack rot'),(4.6,-30.4,170.,'Tuch gelb'),(8.4,-30.2,165.,'Lack blau'),(-13.4,-26.6,140.,'Lack rot')):
    kajak(p,x,d,radians(a),m)
for x,o,m,dreh in ((7.4,-.55,'Lack blau',.1),(8.9,-.6,'Lack weiß',-.08),(10.3,-.55,'Lack rot',.12),(-2.6,-.7,'Lack grün',.1)):
    a, b, c = UFER.bei(UFER.quer(x),o)
    ruderboot(p,a,b,c+dreh,m)
for x,o,k in ((5.7,-1.5,1.),(6.3,-1.9,1.),(5.2,-2.1,.95),(-3.9,-1.3,.95),(-4.5,-1.7,.9),(2.2,-31.4+33.4,1.)):
    a, b, c = UFER.bei(UFER.quer(x),-abs(o))
    schwan(p,a,b,c+leben.uniform(-.7,.7),k)
for x,o in ((3.4,-.7),(4.1,-1.1)):
    a, b, c = INSEL_S.bei(INSEL_S.quer(x),o)
    schwan(p,a,b,c+leben.uniform(-.7,.7),.95)
p.draw('Boote',0,0,0)

# --- Along the quay of the old town -----------------------------------------------------------------------------------
group('21  •  Donaulände')
LACKE = ('b23a33','ece9e2','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')
kopf = STADT.nah(TURM[0],TURM[1])[1]                # where the bridge meets the quay
p = city_parts()
for i,s in enumerate(np.arange(.8,STADT.lang-.6,2.3)):              # lamps at the edge of the quay
    s = float(s)
    x, d, a = STADT.bei(s,-.42)
    if abs(s-kopf-.4) > 1.3 and sicht(x,d,.5):
        laterne(p,x,d,float(boden(x,d)),1.,22. if i%2 and abs(x) < 22. else 0.)
        if i%3 == 0:
            x, d, a = STADT.bei(s+1.1,-.5)
            bank(p,x,d,float(boden(x,d)),a,(0,2,1)[i%3])
for x,d,m,g in ((-6.3,-.72,'Tuch rot',3),(-7.1,-.62,'Tuch gelb',2),(-6.75,.1,'Tuch rot',2),(-7.8,-.3,'Tuch gelb',3)):
    tisch(p,x,d,float(boden(x,d)),wurf.uniform(0.,1.),g)
    schirm(p,x,d,float(boden(x,d))+.2,m,.4,.5)
for x,d,a in ((-4.1,-1.42,-.2),(-5.3,-1.18,-.2)):  # long tables at the sausage kitchen
    biertisch(p,x,d,float(boden(x,d)),a,5,.36)
for x,d,w in ((-3.,-1.75,20.),(.45,-2.1,24.),(2.95,-2.2,22.)):
    laterne(p,x,d,float(boden(x,d)),1.,w)
for x,d,w in ((-2.9,6.,26.),(-1.9,7.9,22.),(7.2,8.3,26.),(8.2,7.2,20.),(.4,2.4,18.),(.3,4.3,18.),(-9.,5.6,20.),(-3.6,3.9,16.),(3.4,5.4,16.),(10.6,2.2,16.),(-12.6,8.4,18.),(14.4,1.4,16.),(6.4,10.6,18.),(2.6,10.9,18.)):      # squares and lanes
    laterne(p,x,d,float(boden(x,d)),1.05,w)
p.draw('Am Kai',0,0,0)
for i,s in enumerate(np.arange(1.4,STADT.lang-1.,3.1)):
    x, d, a = STADT.bei(float(s)+leben.uniform(-.8,.8),-1.05 if i%2 else -1.45)
    if (x > 3.6 or x < -6.8) and sicht(x,d,.5) and leben.random() < .75:
        saloon('Auto',x,d,float(boden(x,d))+.03-tyre_offset(.8),.8,a+(pi if i%2 else 0.),leben.choice(LACKE))
for s in np.arange(.6,STADT.lang-.5,1.5):
    s = float(s)+leben.uniform(-.5,.5)
    x, d, _ = STADT.bei(s,-leben.uniform(.6,.85))
    if abs(s-kopf-.4) > .9 and sicht(x,d,.5):
        leute.append((x,d,float(boden(x,d)),leben.choice((1,2,2,3))))
for x,d,g in ((-2.5,-1.95,3),(-1.2,-2.1,2),(-3.2,-1.5,2),(.2,-2.,2)):
    leute.append((x,d,float(boden(x,d)),g))
for i,s in enumerate(np.arange(STADT.quer(25.),STADT.quer(4.4),1.7)):          # young trees on the quay, right of the tower
    x, d, _ = STADT.bei(float(s),-.72)
    baum(x,d,float(boden(x,d)),1.05+.12*(i%2),LINDE,1.05,16,7,1.,.38)
for i,s in enumerate(np.arange(STADT.quer(-13.6),STADT.quer(-24.),1.8)):
    x, d, _ = STADT.bei(float(s),-.72)
    baum(x,d,float(boden(x,d)),1.1+.12*(i%2),LINDE,1.05,16,7,1.,.38)
for x,d,h in ((-3.3,6.6,1.3),(-2.2,7.7,1.2),(-9.2,6.2,1.4),(7.4,8.6,1.3),(8.1,7.4,1.2),(-7.6,13.6,1.5),(5.2,11.6,1.2)):       # trees on the squares
    baum(x,d,float(boden(x,d)),h,leben.choice((LINDE,KASTANIE)),1.1,18,7,.95)
gepflanzt('Altstadt')
for u in np.arange(1.2,LANG-1.2,1.05):              # people on the bridge, more of them than carriages ever were
    u = float(u)+leben.uniform(-.35,.35)
    x, d, _ = steg.ort(u,leben.uniform(-.34,.34))
    leute.append((x,d,float(bahn(u)),leben.choice((1,2,2,3))))
p = city_parts()
for u,v,k,m,wer in ((9.4,.28,0,'Lack rot','3f6a8f'),(17.2,-.3,1,'Lack blau','e2ad55'),(24.6,.26,0,'Lack grün','c9503f')):
    x, d, _ = steg.ort(u,v)
    rad(p,x,d,float(bahn(u))+.004,KURS+(pi if k else 0.),m,wer)
p.draw('Räder auf der Brücke',0,0,0)
hoch_ = [q for q in leute if q[2] > .16 and abs(-(q[0]-NORD[0])*sin(KURS)+(q[1]-NORD[1])*cos(KURS)) < BREIT and q[1] < SÜD[1]]
strollers('Spaziergänger • Brücke',6,hoch_,KLEIDER,.36)
strollers('Spaziergänger',7,[q for q in leute if q not in hoch_ and q[1] > -5.],KLEIDER,.33)
strollers('Spaziergänger • Ufer',8,[q for q in leute if q not in hoch_ and q[1] <= -5.],KLEIDER,.4)

# --- The Danube, drawn last because the boats leave their wakes on it --------------------------------------------------
group('09  •  Donau')


def gischt(x, d):
    """Where the water foams: wakes, and the race between the footings of the bridge with its long eddies."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kraft in FAHRT:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        nach = np.maximum(e-L,0.)
        bug = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        heck = .9*np.exp(-(t/(.7*b+.05*nach))**2)*np.exp(-nach/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bug,heck))
    u, v = (x-NORD[0])*cos(KURS)+(d-NORD[1])*sin(KURS), -(x-NORD[0])*sin(KURS)+(d-NORD[1])*cos(KURS)
    for i,w in enumerate(PFEILER):                  # v counts downstream
        if 4 <= i <= 5:
            continue
        bug = np.exp(-((v+BREIT+1.02-.55*np.abs(u-w))/.13)**2)*(np.abs(u-w) < .75)
        e = np.maximum(v-BREIT-.4,0.)
        rand_ = (np.exp(-((np.abs(u-w+.06*e)-.5-.05*e)/(.1+.05*e))**2)*.9+.45*np.exp(-((u-w+.06*e)/(.4+.05*e))**2))*np.exp(-e/2.9)*(v > -BREIT-.6)
        f = np.maximum(f,np.maximum(.75*bug,.85*rand_))
    return f


def fluss():
    höhe = lambda x,d: PEGEL+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)+tal(d)
    haupt = lambda x,d: (STADT.nah(x,d)[0] > -.55)&(INSEL_S.nah(x,d)[0] < .6)
    nord = lambda x,d: (INSEL_N.nah(x,d)[0] > -.6)&(UFER.nah(x,d)[0] < .6)
    ob = gelände('Donau',np.arange(-44.,46.,.42),np.arange(-56.,40.,.42),höhe,lambda x,d: (haupt(x,d)|nord(x,d))&sicht(x,d,4.),'Fjord')
    n = len(ob.data.vertices)
    co = np.empty(3*n,np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)
    c, s = xyz(1.,0.,0.), xyz(0.,1.,0.)
    x, d = (co[:,0]*v.x+co[:,1]*v.y for v in (c,s))
    süd = INSEL_S.nah(x,d)[0] < .8
    rand_ = np.where(süd,-INSEL_S.nah(x,d)[0],np.minimum(INSEL_N.nah(x,d)[0],-UFER.nah(x,d)[0]))
    for name,w in (('Gischt',gischt(x,d)),('Seicht',np.exp(-np.maximum(rand_,0.)/.75))):
        ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


w = bd._Graph(material('Fjord'))
rampe_ = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe_.elements[0].color, rampe_.elements[1].color = color('2c6260'),color('6fa590')
w.bs.inputs['Roughness'].default_value = .1
merk = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
ort_ = w.node('SeparateXYZ',w.node('TexCoord').outputs['Object']).outputs
c_, s_ = (xyz(1.,0.,0.)-xyz(0.,0.,0.)), (xyz(0.,1.,0.)-xyz(0.,0.,0.))
längs, quer_ = (w.math('ADD',w.math('MULTIPLY',ort_[0],v.x),w.math('MULTIPLY',ort_[1],v.y)) for v in (c_*-.985+s_*.17,c_*.17+s_*.985))
korn = w.node('TexNoise',w.node('CombineXYZ',w.math('MULTIPLY',längs,.34),quer_).outputs[0],None,3.4,2.6,.58).outputs[0]
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',merk('Seicht'),.55),w.bs.inputs['Base Color'].links[0].from_socket,color('a3a883')))
weiß = w.math('MULTIPLY_ADD',merk('Gischt'),1.35,w.math('SUBTRACT',w.node('MapRange',korn,.3,.62).outputs[0],.95))
weiß = w.math('MINIMUM',w.math('DIVIDE',weiß,.36,clamp=True),w.math('MULTIPLY',merk('Gischt'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',weiß,w.bs.outputs[0],w.node('BsdfDiffuse',color('e6f0ec')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
fluss()
for (x,d,z),watt,*ton in lampen:
    licht = lamp('Laterne',xyz(x,d,z),watt,.12,*(ton or ('ffbe78',)))
    licht.visible_glossy = not ton                  # the river shows the lanterns, not the floodlights
