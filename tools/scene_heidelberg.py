"""Heidelberg. The castle ruin above the Old Bridge, seen from the garden slope on the right bank of the Neckar.

The camera looks along a bearing of 135 degrees, south-east: x points to 225, d to 135. From left to right as on the map stand the
Königstuhl (133 degrees), the castle (135), the middle of the Old Bridge (136), the town hall (144) and the Church of the Holy Spirit (152).
The evening sun belongs in the west, on the right.

Drawn from research notes and from memory, without photographs or a map. The notes give the bearings, the red sandstone of castle and bridge,
the ruin on the wooded slope, the restored range with its rich front and gabled roof, the great terrace on this side, the nine arches with
round openings and the height of the Königstuhl. The north front of the castle, which faces almost half left of us, is turned towards the
viewer, and its split tower, really the far corner, is moved out to the left so that both can be seen. Unchecked are the number of windows and
arches, the statues, the gate of the bridge, the shape of the church and the town hall, the Jesuit church, the Karlstor, the weir, the
Marstall, the masts and the line of the funicular, all roof colours and the outline of the farther hills. The vineyard with its wine house,
the rose garden, the villa, the greenhouse and the landing stage on this bank are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 10., 1.
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset
from hillside import TreeSpan, color, foliage, key, moments

wurf, linse = Random(135), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for name,ton,tief in (
        ('Putz creme','f4e7ca','dccaa3'), ('Putz ocker','e8c78c','cba163'), ('Putz weiß','f8f3e8','dfd7c7'), ('Putz rosé','eec8b4','d6a28d'), ('Putz gelb','f1d994','d5b865'), ('Putz sand','e3d2b4','c6b18e'),
        ('Putz grau','dcd7cd','bfb8ac'), ('Putz grün','cdd8bd','adbb98'), ('Putz lachs','e2ab8d','c48a6b'), ('Putz blau','cbd8dc','a9babf'), ('Werkstein','dba993','bd8570'), ('Gewände','dba993','bd8570'), ('Bildstein','ecd9c4','cdb49c'),
        ('Innenwand','a86e5c','854f40'), ('Holz','8b664a','634730'), ('Kies','dfc9a2','c2a87c'), ('Asphalt','8f8c89','777470'), ('Erde','6b5440','4e3c2d'), ('Rebenerde','a58a66','826947'), ('Schornstein','b9836b','8f5d49'),
        ('Verputz','f7f1e4','ddd3c0'), ('Uferstein','b3a08c','8d7b69')):
    surface(name,ton,.86,texture=(tief,(1.9,2.1,2.6),.01))
for name,ton,tief in (('Rasen','8aa651','647f3a'), ('Wiese','9aab58','72883f'), ('Waldboden','5d6f3b','41512a')):
    surface(name,ton,.94,texture=(tief,(1.5,1.5,1.5),.05))
city_paving(surface('Pflaster','b8aa97',.84,texture=('968a79',(1.8,1.8,2.2),.01)),.5,.32,-.4)
city_paving(surface('Platten','d9c7ae',.84,texture=('bda98f',(2.2,2.4,2.8),.01)),.62,.44,.1)
for name,ton,tief in (('Biber rot','a85f47','7f412f'), ('Biber braun','8f5643','683b2d'), ('Biber dunkel','7a5145','573730'), ('Biber alt','9c6b53','74493a'), ('Schlossdach','776a64','544944')):
    city_pantiles(name,ton,tief,rib=.13 if name[0] == 'B' else .09,course=.08)
for name,ton,rauh,metall in (
        ('Schiefer','68676d',.6,.08), ('Eisen','2f3538',.45,.35), ('Stahl','a5afb3',.4,.35), ('Gold','f1bf58',.3,.7), ('Dunkel','2b2a2d',.9,0.),
        ('Schatten','3b2a27',.95,0.), ('Lack weiß','fbfaf5',.32,.03), ('Lack rot','c5362a',.38,.05), ('Lack blau','2e5c92',.38,.05), ('Lack grün','2f6b52',.4,.05), ('Lack holz','a8683a',.35,.03), ('Tuch weiß','fbf6ea',.7,0.),
        ('Tuch rot','cc4a3c',.7,0.), ('Tuch gelb','efc452',.7,0.), ('Tuch grün','5d9471',.7,0.), ('Tuch blau','4d7fa8',.7,0.), ('Haut','d9a27c',.7,0.), ('Gummi','26282b',.8,0.), ('Schwan','fdfcf8',.6,0.)):
    surface(name,ton,rauh,metall)


def mauerwerk(name, ton, tief, hell, dunkel, b=.25, h=.1, fuge='dcae9a', anteil=.5, weiß=.16):
    """Ashlar in many shades of one stone, with paler joints."""
    g = bd._Graph(surface(name,ton,.88,texture=(tief,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ort = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    ort = g.node('VectorMath',ort,g.node('VectorMath',g.node('TexNoise',ort,None,2.6,2.).outputs[1],(.05,.035,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    stein = g.node('TexBrick',ort,color(hell),color(dunkel),color('fff4ea'),1.,.009,.5,-.05,b,h,squash=.7,squash_frequency=3)
    mix = g.blend(anteil,g.bs.inputs['Base Color'].links[0].from_socket,stein.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',stein.outputs[1],weiß),mix,color(fuge)))
    beule = g.node('Bump')
    beule.invert = True
    beule.inputs['Distance'].default_value, beule.inputs['Strength'].default_value = .015,.35
    g.nt.links.new(stein.outputs[1],beule.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,beule.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


mauerwerk('Buntsandstein','c28572','a0604b','fff2ea','c9a294')
mauerwerk('Brückenstein','c79079','a56a53','fff3ea','c9a392',.36,.14,'e0b9a4')
mauerwerk('Gartenmauer','c4a189','9d7762','fff2e2','bd9f8b',.3,.12,'dcc0a8',.6,.3)


def anstrahlen(name, unten, oben, kraft):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    ton = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    flach = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,unten,oben,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flach,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color('ffdcb8'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.015,dusk=.2*kraft,night=.27*kraft,dawn=.03))))


for name,unten,oben,kraft in (('Buntsandstein',2.,6.8,1.25), ('Innenwand',2.,6.8,1.05), ('Gewände',2.,6.8,1.1), ('Brückenstein',-1.,1.8,.85), ('Verputz',.4,4.4,.8)):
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
leuchten('Glashaus','ffdca4','8db3a8',day=0.,evening=.06,dusk=.18,night=.22,dawn=.05)
leuchten('Laternenglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
leuchten('Decklicht','ffdb88','fff1cf',day=.08,evening=1.4,dusk=3.4,night=5.2,dawn=.8)
leuchten('Backbord','ff4d41','d33130',day=.1,evening=.9,dusk=2.4,night=3.7,dawn=.7)
leuchten('Steuerbord','44ffe1','1f957e',day=.1,evening=.9,dusk=2.4,night=3.7,dawn=.7)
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


class Form(city_parts):
    """Bends or tilts whatever is added to it. lage moves a point (u, v, w)."""
    def __init__(self, i, lage):
        super().__init__()
        self.i, self.lage = i, lage

    def add(self, vs, fs, m):
        self.i.add([self.lage(*v) for v in vs],fs,m)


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


def fenster(f, u, y, z, w, h, rahmen='Putz weiß', fein=1, glas=None):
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


def laterne(p, x, d, z, h=1.1, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Eisen',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.042),(z+h+.15,.075)],'Laternenglas',6,pi/6)
    lathe(p,x,d,[(z+h+.15,.095),(z+h+.23,.012)],'Eisen',6,pi/6)
    if watt:
        lampen.append(((x,d,z+h-.08),watt))


def wand(u0, u1, fuß, krone, löcher, ort, m, innen='Innenwand', p=None, rahmen=None, kreuz=True, takt=.24):
    """A free standing wall with real openings. ort(u, t, w) is a point of it, t = 0 on its face and 1 on its back.

    krone is its height or a function of u, löcher are (middle, foot, width, height)."""
    hoch = krone if callable(krone) else lambda u: krone
    us = {u0,u1}
    for u,w,b,h in löcher:
        us |= {u-b/2,u+b/2}
    if callable(krone):
        us |= {u for u in np.linspace(u0,u1,max(2,round(abs(u1-u0)/takt)+1))}
    us, vorher = [], sorted(us)
    for u in vorher:
        if not us or u-us[-1] > 1e-4:
            us.append(float(u))
    for a,b in zip(us,us[1:]):
        c, unten, stücke = (a+b)/2, fuß, []
        oben = float(hoch(a)), float(hoch(b))
        for u,w,br,h in sorted((l for l in löcher if abs(c-l[0]) < l[2]/2),key=lambda l: l[1]):
            if w >= min(oben):
                break
            stücke.append((unten,w,w))
            unten = w+h
            if unten >= min(oben)-.02:
                unten = None
                break
        if unten is not None:
            stücke.append((unten,*oben))
        for z,za,zb in stücke:
            p.face([ort(a,0,z),ort(b,0,z),ort(b,0,zb),ort(a,0,za)],m)
            p.face([ort(b,1,z),ort(a,1,z),ort(a,1,za),ort(b,1,zb)],innen)
            p.face([ort(a,0,za),ort(b,0,zb),ort(b,1,zb),ort(a,1,za)],m)
            if z > fuß:
                p.face([ort(a,1,z),ort(b,1,z),ort(b,0,z),ort(a,0,z)],innen)
    for u,w,b,h in löcher:
        l, r = u-b/2, u+b/2
        zl, zr = (min(w+h,float(hoch(e))) for e in (l,r))
        if min(zl,zr) <= w+.03:
            continue
        p.face([ort(l,0,w),ort(l,1,w),ort(l,1,zl),ort(l,0,zl)],innen)
        p.face([ort(r,1,w),ort(r,0,w),ort(r,0,zr),ort(r,1,zr)],innen)
        if rahmen:
            e, y = .16*b, -.09
            ganz = min(zl,zr) > w+h-.01
            for g in ([(l-e,w-e),(l,w-e),(l,zl),(l-e,zl)],[(r,w-e),(r+e,w-e),(r+e,zr),(r,zr)],[(l,w-e),(r,w-e),(r,w),(l,w)],*([[(l-e,w+h),(r+e,w+h),(r+e,w+h+e),(l-e,w+h+e)]] if ganz else [])):
                p.face([ort(q,y,z) for q,z in g],rahmen)
            if kreuz and ganz:
                s = .075*b
                p.face([ort(q,.3,z) for q,z in ((u-s,w),(u+s,w),(u+s,w+h),(u-s,w+h))],rahmen)
                p.face([ort(q,.28,z) for q,z in ((l,w+.58*h-s),(r,w+.58*h-s),(r,w+.58*h+s),(l,w+.58*h+s))],rahmen)
    for u,k in ((u0,1),(u1,-1)):
        z = float(hoch(u))
        p.face([ort(u,1,fuß),ort(u,0,fuß),ort(u,0,z),ort(u,1,z)][::k],m)


def gerade(q, v, dicke):
    """The axes of a straight wall for wand()."""
    return lambda u,t,w: q.ort(u,v+dicke*t,w)


def rund(q, u, v, r, dicke):
    """The axes of a round wall for wand(): its u is the angle from the front, to the right."""
    return lambda a,t,w: q.ort(u+(r-dicke*t)*sin(a),v-(r-dicke*t)*cos(a),w)


def zinne(seed, punkte, rau=.08, takt=.21):
    """The crest of a ruin: straight between points (u, height), broken in small steps."""
    us, zs = zip(*punkte)
    z = Random(seed)
    werte = {}
    def hoch(u):
        k = round(u/takt)
        if k not in werte:
            werte[k] = z.uniform(-rau,rau*.4)
        return float(np.interp(u,us,zs))+werte[k]
    return hoch


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Neckar')
PEGEL, HORIZONT = -1., .445
# The shores, both from the lower right of the picture up the river to the left. Water lies left of the far one and right of the near one.
FERN = Linie([(27.,-46.),(20.5,-32.),(14.,-22.6),(9.,-17.2),(4.4,-13.7),(0.,-11.1),(-5.,-8.7),(-10.,-6.2),(-13.4,-2.6),(-15.,4.),(-15.6,13.),(-16.2,24.),(-18.4,35.),(-24.,45.),(-34.,53.),(-50.,60.)])
NAH = Linie([(24.5,-104.),(23.,-88.),(19.4,-72.),(16.,-61.),(11.8,-51.4),(6.2,-42.6),(0.,-35.4),(-4.6,-30.4),(-9.7,-24.7),(-14.6,-20.2),(-18.6,-14.6),(-20.8,-6.),(-21.2,4.),(-21.2,14.),(-22.2,25.),(-25.4,35.),(-32.,43.),(-44.,50.),(-60.,54.)])
FUSS = Linie([(-52.,72.),(-36.,64.),(-24.,56.),(-16.4,44.),(-13.6,28.),(-12.6,12.),(-12.2,1.),(-10.,-2.6),(-6.,-3.9),(0.,-4.4),(3.6,-3.6),(6.6,-.6),(9.6,3.),(12.4,8.),(14.6,16.),(16.,28.),(17.,46.)])       # the foot of the Königstuhl, which rises on its left
senke = linse.recede(2.,0.,100.,HORIZONT)
_d = np.linspace(-110.,130.,600)
_r, _g = np.array([linse.reach(float(d)) for d in _d]), np.array([senke(float(d)) for d in _d])
tal = lambda d: np.interp(d,_d,_g)                  # the valley floor sinks away towards the horizon
sicht = lambda x, d, mehr=3.: np.abs(x) < np.interp(d,_d,_r)+mehr
BURG, HOF = (-.05,-.5,-.1), 3.5                     # the place and the turn of the castle, and the level of its courts


def burg(x, d):
    """A place in the axes of the castle: u along its front, v towards the hill."""
    a, b, c, s = np.asarray(x)-BURG[0], np.asarray(d)-BURG[1], cos(BURG[2]), sin(BURG[2])
    return c*a+s*b, c*b-s*a


def boden(x, d):
    """Street level: flat along the quay, rising gently to the foot of the hill."""
    return .35*weich((-FERN.nah(x,d)[0]-2.)/6.)+tal(d)


def berg(x, d, rau=1.):
    """The wooded slope, levelled out where the castle stands."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = FUSS.nah(x,d)[0]
    voll = 3.3-1.6*weich((x-3.5)/9.)-1.5*weich((d-8.)/14.)-.4*weich((-x-9.)/6.)     # lower towards the plain and up the valley
    z = np.where(s > 0,voll*(1-np.exp(-np.maximum(s,0.)/(4.1+1.6*weich((x-3.5)/7.)))),.5*s)
    z = z+rau*weich(s/2.)*(.3*bd._fractal(x*.42,d*.42,5)+.1*bd._fractal(x*1.3,d*1.3,8,2))
    u, v = burg(x,d)
    eben = weich((u+7.4)/.7)*weich((8.6-u)/.8)*weich((v+.1)/.3)*weich((8.4-v)/1.6)
    z = z+(HOF-.1-z)*eben+.34+tal(d)
    return float(z) if np.ndim(z) == 0 else z


def links(x, d):
    """The right bank up the river, at the left edge of the picture."""
    s = NAH.nah(x,d)[0]
    z = .02+3.1*(1-np.exp(-np.maximum(s-4.2,0.)/6.))*weich((np.asarray(d)+27.)/7.)+tal(d)
    return z+weich((s-4.2)/2.)*.22*bd._fractal(np.asarray(x)*.5,np.asarray(d)*.5,3)


WEIN = -15.6,-42.4                                  # the middle of the vineyard spur
STUFEN = (14.,11.9,9.9,8.,6.2)                      # the walls of its terraces, by their distance from there
HOCH = .52                                          # the height of a wall
TERRASSE, BRÜSTUNG = .95,-60.6                      # the rose garden: its level and the line of its parapet
wein = lambda x, d: np.hypot(np.asarray(x)-WEIN[0],np.asarray(d)-WEIN[1])


def ufer(x, d):
    """The meadow on this bank."""
    return .02+.3*weich((NAH.nah(x,d)[0]-3.)/9.)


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


KAI = FERN.quer(-12.2)                              # the walled quay ends at the edge of the old town
matte('Bank',NAH,0.,NAH.lang-1.,[(-2.4,-2.,0),(-.5,-1.4,0),(0.,-1.04,0),(.3,-.8,0),(.55,-.5,1),(.95,-.14,1),(1.3,.01,1),(1.75,.02,1),(2.05,.02,1)],['Uferstein','Rasen'],.5,.07)
matte('Bank',FERN,KAI-.3,FERN.lang-1.,[(2.4,-2.,0),(.5,-1.4,0),(0.,-1.04,0),(-.3,-.8,0),(-.55,-.45,1),(-.95,-.08,1),(-1.3,.02,1),(-1.7,.03,1),(-2.1,.03,1)][::-1],['Uferstein','Rasen'],.5,.06)
XS, DS = np.arange(-46.,46.1,.8), np.arange(-104.,76.,.8)
tiefer = lambda s, a, b: -.12*(1-weich((s-a)/(b-a)))     # the ground dips under the grass of the bank, which overlaps it
gelände('Road bed',XS,DS,boden,lambda x,d: (FERN.nah(x,d)[0] < .36)&(FERN.nah(x,d)[1] < KAI+1.)&(d < 5.)&(FUSS.nah(x,d)[0] < 1.2)&sicht(x,d,5.),'Pflaster',saum=[(FERN,-.2,-1)])
for schritt,d0,d1 in ((.5,-7.,22.),(1.,22.,76.)):
    gelände('Castle hill',np.arange(-48.,20.1,schritt),np.arange(d0,d1+.1,schritt),lambda x,d: np.where(FUSS.nah(x,d)[0] > .0,berg(x,d),boden(x,d)-.3),lambda x,d: (FUSS.nah(x,d)[0] > -.35)&((x < 4.)|(d < 58.))&sicht(x,d,4.),'Waldboden')
gelände('Castle slopes and paving',XS,DS,lambda x,d: boden(x,d)-.02+tiefer(-FERN.nah(x,d)[0],1.7,2.1),lambda x,d: (x < 0.)&(FERN.nah(x,d)[1] > KAI+.3)&(FERN.nah(x,d)[0] < -1.04)&(FUSS.nah(x,d)[0] < .4)&sicht(x,d,5.),'Rasen',saum=[(FERN,-1.6,-1)])
gelände('Sunlit hillside',np.arange(-52.,-8.,.6),np.arange(-34.,60.,.6),lambda x,d: links(x,d)+tiefer(NAH.nah(x,d)[0],1.65,2.05),lambda x,d: (NAH.nah(x,d)[0] > 1.18)&(wein(x,d) > 12.6)&(d > -34.)&sicht(x,d,5.),'Wiese',saum=[(NAH,1.6,1)])
gelände('Field',np.arange(-46.,40.,.5),np.arange(-61.2,-24.,.5),lambda x,d: ufer(x,d)+tiefer(NAH.nah(x,d)[0],1.65,2.05),lambda x,d: (NAH.nah(x,d)[0] > 1.25)&(wein(x,d) > 13.2)&((d <= -34.)|(x > -8.))&sicht(x,d,5.),'Wiese',saum=[(NAH,1.6,1)])
gelände('Contour field',np.arange(-46.,40.,1.),np.append(np.arange(-104.,-61.5,1.),BRÜSTUNG),lambda x,d: 0.*x+TERRASSE,lambda x,d: (NAH.nah(x,d)[0] > .8)&~((x > -9.)&(x < 7.)&(d > -88.))&sicht(x,d,6.),'Rasen',saum=[(NAH,1.5,1)])

p = city_parts()                                    # the quay: a wall of red stone with a coping, a footway and the road behind it
kai = FERN.weg(0.,KAI,.6)
for (x,d,a),(X,D,A) in zip(kai,kai[1:]):
    U, V = [[(q-sin(b)*o,e+cos(b)*o,z) for o,z in ((.16,-1.7),(0.,-.06),(.07,-.06),(.07,.05),(-.26,.05),(-.26,-.2))] for q,e,b in ((x,d,a),(X,D,A))]
    for j in range(5):
        p.face([V[j],U[j],U[j+1],V[j+1]],'Gartenmauer' if j == 0 else 'Werkstein')
p.draw('Neckarstaden',0,0,0)
p = city_parts()
streifen(p,FERN.weg(0.,KAI-1.,.6),-2.,-1.05,'Asphalt',lambda x,d: float(boden(x,d))+.028,.05)
p.draw('Road bed',0,0,0)


# --- The castle -------------------------------------------------------------------------------------------------------
group('10  •  Schloss')


def bogenwand(p, ort, u0, u1, unten, oben, bögen, m, innen, rück=None, n=10, ring=None):
    """A wall with round-headed openings (middle, half width, foot, springing). oben is its height or a function of u."""
    hoch = oben if callable(oben) else lambda u: oben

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
        kurve = [(c-r*cos(pi*i/n),kämpfer+r*sin(pi*i/n)) for i in range(n+1)]
        for (a,z),(b,y) in zip(kurve,kurve[1:]):
            feld(a,b,z,y,hoch(a),hoch(b))
            p.face([ort(a,1,z),ort(b,1,y),ort(b,0,y),ort(a,0,z)],innen)
        p.face([ort(l,0,fuß),ort(l,1,fuß),ort(l,1,kämpfer),ort(l,0,kämpfer)],innen)
        p.face([ort(e,1,fuß),ort(e,0,fuß),ort(e,0,kämpfer),ort(e,1,kämpfer)],innen)
        if ring:                                    # voussoirs round the opening
            b, y, ton = ring
            aus = [(c-(r+b)*cos(pi*i/n),kämpfer+(r+b)*sin(pi*i/n)) for i in range(n+1)]
            for i in range(n):
                p.face([ort(*(k[0],y,k[1])) for k in (kurve[i],kurve[i+1],aus[i+1],aus[i])],ton)
        kante = e


VOLUTE = ((.5,0.),(.5,.1),(.43,.13),(.405,.3),(.33,.335),(.35,.4),(.27,.44),(.245,.62),(.17,.655),(.155,.78),(.075,.82),(.065,.92),(0.,1.))


def ziergiebel(q, u, v, z, b, h, m='Buntsandstein', dick=.12, fenster_=True):
    """A gable of the Renaissance with scrolls, cornices and small obelisks. Its front is the plane v."""
    rand_ = [(u+x*b,z+y*h) for x,y in VOLUTE]+[(u-x*b,z+y*h) for x,y in VOLUTE[-2::-1]]
    polygon(q,rand_,v,dick,m)
    for y,x in ((.0,.53),(.335,.43),(.655,.27)):
        q.block(u,v-.005,z+y*h+.012,2*x*b,.07,.035,'Gewände')
    for y,x in ((.1,.465),(.4,.31)):
        for s in (-1,1):
            q.vertical(u+s*x*b,v+.05,z+y*h,z+y*h+.2*h,.022,'Gewände',.003,n=5)
    lathe(q,u,v+.05,[(z+.98*h,.035),(z+1.05*h,.045),(z+1.12*h,.006)],'Bildstein',6)
    if fenster_:
        for x,y,w_,h_ in ((-.17,.09,.12,.2),(.17,.09,.12,.2),(0.,.42,.13,.17)):
            tafel(q,u+x*b-w_*b/2-.02,u+x*b+w_*b/2+.02,z+y*h-.02,z+(y+h_)*h+.02,v-.012,'Gewände')
            tafel(q,u+x*b-w_*b/2,u+x*b+w_*b/2,z+y*h,z+(y+h_)*h,v-.022,'smoke' if x < .1 else 'Fensterlicht')


def friedrichsbau(q):
    """The restored range: a tall chapel storey, three storeys of paired windows between ancestors in stone, two gables before a steep roof."""
    f = Teil(q,-.55,0.)
    W, T, H = 3.6, 2.15, 2.02
    rings(f,[rekt(W/2,T/2,-.6,0.,T/2),rekt(W/2,T/2,H,0.,T/2)],'Buntsandstein',caps=False)
    paare, achsen = (-1.35,-.45,.45,1.35), (-1.755,-.9,0.,.9,1.755)
    for u in paare:                                 # the chapel
        arch(f,u,-.014,.12,.36,.5,.2,'Gewände',8)
        arch(f,u,-.024,.145,.3,.45,.17,wurf.choice(('smoke','smoke','Fensterlicht')),8)
        tafel(f,u-.012,u+.012,.145,.56,-.032,'Gewände')
    for k in range(3):
        z = .72+.433*k
        for u in paare:
            for s in (-.115,.115):
                w_, h_ = .15, .27-.015*k
                tafel(f,u+s-w_/2-.022,u+s+w_/2+.022,z+.05,z+.08+h_+.022,-.014,'Gewände')
                tafel(f,u+s-w_/2,u+s+w_/2,z+.08,z+.08+h_,-.024,wurf.choice(('cool','smoke','Fensterlicht','smoke','smoke','cool')))
                tafel(f,u+s-.008,u+s+.008,z+.08,z+.08+h_,-.031,'Gewände')
            polygon(f,[(u-.21,z+.385),(u+.21,z+.385),(u,z+.435)],-.045,.045,'Gewände')
        for u in achsen:
            f.block(u,-.02,z+.2,.12,.06,.4,'Gewände')
            lathe(f,u,-.075,[(z+.04,.034),(z+.13,.04),(z+.2,.032),(z+.26,.042),(z+.285,.02),(z+.31,.026),(z+.335,.012)],'Bildstein',6)
        f.block(0.,-.02,z+.422,W+.06,.09,.035,'Gewände')
    f.block(0.,-.02,.655,W+.08,.1,.05,'Gewände')
    f.block(0.,.02,H-.012,W+.12,.2,.06,'Gewände')
    for s in (-1,1):                                # the gable walls at both ends
        g = Teil(f,s*W/2,T/2,0.,s*pi/2)
        ziergiebel(g,0.,-.0,H,T,1.3)
        for z,n in ((1.15,3),(1.58,3)):
            for i in range(n):
                u = (i-(n-1)/2)*.55
                tafel(g,u-.085,u+.085,z-.02,z+.27,-.012,'Gewände')
                tafel(g,u-.065,u+.065,z,z+.25,-.02,wurf.choice(('smoke','cool','Fensterlicht')))
    a, r = W/2-.06, H+1.2
    f.face([(-a,-.06,H),(a,-.06,H),(a,T/2,r),(-a,T/2,r)],'Schlossdach')
    f.face([(a,T+.06,H),(-a,T+.06,H),(-a,T/2,r),(a,T/2,r)],'Schlossdach')
    for u in (-.9,.9):
        ziergiebel(f,u,-.03,H,1.5,1.14)
        k = .92
        for s in (-1,1):
            e = [(u,.06,H+k),(u+s*.68,.06,H+.0),(u,(T/2+.06)*k/1.2-.06,H+k)]
            f.face(e if s < 0 else e[::-1],'Schlossdach')
    for u in (0.,-1.62,1.62):                       # dormers between the gables
        z, v = H+.34, .24
        f.block(u,v+.1,z,.2,.3,.22,'Gewände')
        tafel(f,u-.06,u+.06,z-.06,z+.08,v-.062,'Fensterlicht')
        sattel(f,.26,.34,z+.11,.16,'Schlossdach','Gewände',.03,u=u,v=v+.1)
    for u,v in ((-.42,1.3),(.5,1.25)):
        f.block(u,v,H+1.14,.2,.16,.5,'Schornstein')
        f.block(u,v,H+1.4,.25,.21,.04,'Gewände')


def altan(q):
    """The great terrace on its high arches, with a turret at either corner."""
    l, r, v, tief = -3.05, 1.95, -2.15, -2.2
    arkade = [(l+.62+i*.94,.33,-1.9,-.92) for i in range(5)]
    bogenwand(q,lambda u,t,w: (u,v+.5*t,w),l,r,tief,-.02,arkade,'Buntsandstein','Innenwand',ring=(.07,-.03,'Gewände'))
    q.face([(l,v+.5,tief),(r,v+.5,tief),(r,v+.5,-.05),(l,v+.5,-.05)],'Schatten')
    f = Teil(q,r,v/2,0.,pi/2)
    bogenwand(f,lambda u,t,w: (u,.5*t,w),v/2,-v/2+.4,tief,-.02,[(-.45,.33,-1.9,-.92),(.55,.33,-1.9,-.92)],'Buntsandstein','Innenwand',ring=(.07,-.03,'Gewände'))
    f.face([(v/2,.5,tief),(-v/2,.5,tief),(-v/2,.5,-.05),(v/2,.5,-.05)],'Schatten')
    q.face([(l,.3,tief),(l,v,tief),(l,v,-.02),(l,.3,-.02)],'Buntsandstein')
    for i in range(6):                              # buttresses between the arches
        u = l+.15+i*.94
        rings(q,[[(u-.09,v-.22,tief),(u+.09,v-.22,tief),(u+.09,v+.05,tief),(u-.09,v+.05,tief)],[(u-.09,v-.03,-.42),(u+.09,v-.03,-.42),(u+.09,v+.05,-.42),(u-.09,v+.05,-.42)]],'Buntsandstein')
    q.face([(l,v,.0),(r,v,.0),(r,.0,.0),(l,.0,.0)],'Platten')
    for a,b in (((l,.0),(l,v)),((l,v),(r,v)),((r,v),(r,.0))):
        balken(q,[(*a,-.1),(*b,-.1)],.12,.09,'Gewände')
        balken(q,[(*a,.17),(*b,.17)],.1,.045,'Gewände')
        n = round(hypot(b[0]-a[0],b[1]-a[1])/.13)
        for i in range(n):
            t = (i+.5)/n
            q.vertical(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,-.02,.18,.026,'Gewände',n=4)
    for u in (l,r):
        lathe(q,u,v,[(-1.,.02),(-.62,.2),(.5,.2),(.5,.25),(.55,.25)],'Gewände',8,pi/8)
        lathe(q,u,v,[(.55,.27),(.68,.17),(.76,.1),(1.06,.008)],'Schlossdach',8,pi/8)
        for k in range(-1,2):
            g = Teil(q,u,v,0.,k*pi/4)
            arch(g,0.,-.198,.2,.075,.2,.037,'Schatten',5)
    for u,v_,n in ((-2.3,-1.7,2),(-1.2,-1.85,3),(-.2,-1.8,2),(.9,-1.75,2),(1.3,-.9,1),(-2.4,-.7,2),(-.6,-.8,2)):
        leute.append((*q.ort(u,v_)[:2],HOF+.01,n))


def ruinen(q):
    """The roofless ranges on either side, with the hill behind their windows."""
    fen = lambda u0,u1,n,rows,b: [(u0+(u1-u0)*(i+.5)/n,z,b,h) for z,h in rows for i in range(n)]
    # The hall between the bell tower and the restored range, and the great empty front behind it.
    wand(-4.85,-2.35,-1.9,zinne(4,((-4.85,1.5),(-4.1,1.62),(-3.5,1.4),(-3.,1.75),(-2.35,2.05))),fen(-4.85,-2.4,4,((.2,.44),(.92,.4)),.24),gerade(q,.15,.16),'Buntsandstein',p=q.i,rahmen='Gewände')
    f = Teil(q,-2.62,4.75,0.,pi/2)
    wand(-1.95,1.95,-.3,zinne(8,((-1.95,2.75),(-1.2,3.),(-.6,2.7),(.5,2.75),(1.2,2.95),(1.95,2.6))),fen(-1.9,1.9,6,((.35,.45),(1.1,.42),(1.82,.38)),.26),gerade(f,0.,.16),'Buntsandstein',p=q.i,rahmen='Gewände')
    wand(-4.75,-2.59,-.3,zinne(9,((-4.75,2.35),(-4.3,2.55),(-3.9,2.95),(-3.6,3.2),(-3.3,2.9),(-2.59,2.72))),fen(-4.65,-2.7,4,((1.0,.4),(1.78,.42)),.26),gerade(q,2.76,.16),'Buntsandstein',p=q.i,rahmen='Gewände')
    # The English building: a long front of tall windows on the old rampart.
    wand(2.5,5.28,-2.1,zinne(5,((2.5,1.62),(3.1,1.72),(3.5,1.66),(4.3,1.74),(4.8,1.5),(5.28,1.28))),fen(2.56,5.2,6,((.12,.52),(.92,.5)),.25),gerade(q,-.575,.17),'Buntsandstein',p=q.i,rahmen='Gewände')
    f = Teil(q,5.25,.1,0.,pi/2)
    wand(-.65,.75,-2.1,zinne(6,((-.65,1.28),(.1,1.),(.75,1.5))),[(-.2,.12,.24,.5),(.35,.12,.24,.5)],gerade(f,0.,.17),'Buntsandstein',p=q.i,rahmen='Gewände')
    wand(2.55,5.2,-.3,zinne(7,((2.55,1.5),(3.6,.9),(4.4,1.2),(5.2,.8)),.12),fen(2.7,5.1,5,((.15,.45),),.24),gerade(q,.75,.15),'Innenwand',p=q.i)
    for u in [2.56+.44*i for i in range(7)]:
        q.block(u,-.59,.72,.05,.06,1.45,'Gewände')
    for z in (-.1,.74):
        q.block(3.87,-.59,z,2.78,.08,.05,'Gewände')


def dicker_turm(q):
    """The Thick Tower, blown open towards the town: a stump whose inner side lies open."""
    u, v, r = 6.4,-.2,1.36
    g = pi/180
    krone = zinne(11,[(a*g,h) for a,h in ((-180,1.6),(-150,1.72),(-122,1.5),(-104,.95),(-88,.35),(-66,-.35),(-40,-.8),(-12,-.72),(8,-.2),(20,.55),(33,1.3),(48,1.72),(80,1.66),(120,1.78),(150,1.62),(180,1.6))],.1,.19)
    wand(-pi,pi,-2.4,krone,[(a*g,z,.3,h) for a,z,h in ((58,.78,.55),(88,.78,.55),(118,.78,.55),(150,.78,.55),(-160,.78,.55),(-132,.78,.5),(72,-.3,.32),(112,-.3,.32),(62,-1.2,.2))],rund(q,u,v,r,.36),'Buntsandstein',p=q.i,rahmen='Gewände',kreuz=False,takt=.17)
    for z in (-.55,.55):                            # string courses on the sound side
        ring_ = [(u+(r+o)*sin(a),v-(r+o)*cos(a),h) for a in np.linspace(.72 if z > 0 else .35,pi,14) for o,h in ((.0,z),(.05,z),(.05,z+.06),(.0,z+.06))]
        for i in range(13):
            for j in range(3):
                q.face([ring_[4*i+j],ring_[4*i+4+j],ring_[4*i+5+j],ring_[4*i+1+j]],'Gewände')
    lathe(q,u,v,[(-2.4,1.02),(-.62,1.02),(-.5,.7),(-.42,.02)],'Rasen',14,caps=False)
    w = Random(12)
    for i in range(14):                             # fallen blocks before the breach
        a, o, b = w.uniform(-1.3,.0), w.uniform(r+.1,r+1.1), w.uniform(.09,.2)
        x, y = u+o*sin(a), v-o*cos(a)
        z = berg(*q.ort(x,y)[:2])-HOF
        rings(q,[[(x+b*k*cos(t+i),y+b*k*sin(t+i),h) for t in (0,pi/2,pi,3*pi/2)] for h,k in ((z-.2,1.),(z+b*.9,.85))],'Buntsandstein')


def glockenturm(q):
    """The Bell Tower at the corner: round below, eight-sided above, open to the sky."""
    u, v, a = -5.45,.45,.74
    lathe(q,u,v,[(-2.4,1.),(-.6,.88),(.36,.86),(.36,.92),(.44,.92),(.46,.82)],'Buntsandstein',20,caps=False)
    s = a*0.4142
    for k in range(8):
        f = Teil(q,u,v,0.,k*pi/4)
        wand(-s,s,.4,zinne(30+k,((-s,2.95),(s,2.95)),.07,.12),[(0.,.58,.2,.3),(0.,1.2,.2,.34),(0.,1.98,.3,.62)],gerade(f,-a,.12),'Buntsandstein',p=q.i,rahmen='Gewände',kreuz=k%2 == 0)
        for z in (1.02,1.72,2.74):
            f.block(0.,-a-.012,z,2*s+.04,.05,.055,'Gewände')
        if k%4 != 2:
            tafel(f,-.05,.05,-.5,-.2,-.905,'Schatten')
    lathe(q,u,v,[(1.68,.6),(1.72,.6)],'Innenwand',8,pi/8)


def gesprengter_turm(q):
    """The split tower: a third of its wall has slid out in one piece and leans beside the gap."""
    u, v, r = -7.75,3.3,1.12
    g = pi/180
    krone = zinne(21,[(a*g,h) for a,h in ((-180,2.35),(-120,2.5),(-70,2.4),(-48,2.3),(-34,1.8),(-24,.7),(-14,-.3),(12,-.7),(36,-.5),(50,.4),(60,1.8),(80,2.3),(180,2.35))],.09,.17)
    wand(-pi,pi,-2.2,krone,[(a*g,z,.24,h) for a,z,h in ((-82,1.35,.42),(-60,.3,.36),(84,1.35,.42),(112,1.35,.42),(150,1.35,.42),(-150,1.35,.42),(-115,1.35,.42))],rund(q,u,v,r,.34),'Buntsandstein',p=q.i,rahmen='Gewände',kreuz=False,takt=.17)
    q.vertical(u,v,-1.,1.3,.13,'Innenwand',.24,n=9)
    for z in (-.05,1.05):                           # what is left of the vaults
        b = [(u+o*sin(t),v-o*cos(t),z) for o in (.76,.3) for t in np.linspace(pi*.4,pi*1.72,12)]
        for i in range(11):
            q.face([b[i],b[i+1],b[13+i],b[12+i]],'Innenwand')
            q.face([b[12+i],b[13+i],b[i+1],b[i]],'Innenwand')
    n, w = (sin(-24*g),-cos(-24*g)), radians(21)

    def kippen(x, y, z):
        """Tilt the slab outwards about its foot and push it out of the gap."""
        o = (x-u)*n[0]+(y-v)*n[1]
        neu = r+(o-r)*cos(w)+(z+1.)*sin(w)+.3
        return x+(neu-o)*n[0]-.42, y+(neu-o)*n[1], (z+1.)*cos(w)-(o-r)*sin(w)-1.35
    ring_ = lambda a,e,h: (u+(r-.34*e)*sin(a),v-(r-.34*e)*cos(a),h)
    wand(-56*g,8*g,-1.2,zinne(23,((-56*g,1.5),(-40*g,2.),(-10*g,2.05),(8*g,1.5)),.12,.13),[(-24*g,.95,.24,.4)],ring_,'Buntsandstein',p=Form(q,kippen),rahmen='Gewände',kreuz=False,takt=.17)


def nebenbauten(q):
    """What still has a roof: the cask hall, the wing of King Ruprecht, the gate tower and the apothecaries' tower."""
    f = Teil(q,1.9,-.2)                             # the cask hall
    rings(f,[rekt(.65,1.1,-2.1,0,1.1),rekt(.65,1.1,1.2,0,1.1)],'Buntsandstein',caps=False)
    ziergiebel(f,0.,-.02,1.2,1.3,1.02)
    sattel(f,1.26,2.1,1.2,.86,'Schlossdach',None,.03,v=1.1)
    arch(f,0.,-.014,.1,.5,.84,.3,'Gewände',8)
    arch(f,0.,-.024,.14,.42,.76,.26,'Fensterlicht',8)
    for u in (-.07,.07):
        tafel(f,u-.012,u+.012,.14,.86,-.032,'Gewände')
    f = Teil(q,4.55,4.9)                            # the wing of King Ruprecht
    rings(f,[rekt(1.,1.35,-.3),rekt(1.,1.35,1.25)],'Buntsandstein',caps=False)
    for g,b,aus,k in seiten(f,2.,2.7):
        for i in range(round(b/.42)):
            for z in (.2,.75):
                u = ((i+.5)/round(b/.42)-.5)*b
                tafel(g,u-.085,u+.085,z-.02,z+.3,-aus-.012,'Gewände')
                tafel(g,u-.065,u+.065,z,z+.28,-aus-.02,wurf.choice(('smoke','cool','Fensterlicht')))
    walm(f,2.,2.7,1.25,1.05,'Schlossdach',.08)
    f = Teil(q,1.75,6.3)                            # the gate tower with its bell-shaped cap
    rings(f,[rekt(.5,.5,-.3),rekt(.5,.5,2.02)],'Buntsandstein',caps=False)
    for z in (1.2,1.98):
        rings(f,[rekt(.54,.54,z),rekt(.56,.56,z+.06)],'Gewände')
    for g,b,aus,k in seiten(f,1.,1.):
        arch(g,0.,-aus-.014,1.42,.24,.4,.12,'Schatten',6)
        tafel(g,-.06,.06,.85,1.1,-aus-.014,'Schatten')
    rings(f,[rekt(a,a,z) for a,z in ((.6,2.02),(.6,2.06),(.42,2.23),(.34,2.4),(.2,2.49))],'Schlossdach')
    rings(f,[rekt(.15,.15,2.47),rekt(.15,.15,2.64)],'Gewände')
    rings(f,[rekt(a,a,z) for a,z in ((.21,2.64),(.17,2.73),(.07,2.83),(.01,2.97))],'Schlossdach')
    f = Teil(q,-5.95,2.5)                           # the apothecaries' tower
    lathe(f,0.,0.,[(-1.6,.74),(1.5,.7)],'Buntsandstein',8,pi/8,caps=False)
    lathe(f,0.,0.,[(1.46,.76),(1.52,.76)],'Gewände',8,pi/8)
    lathe(f,0.,0.,[(1.5,.8),(2.35,.03)],'Schlossdach',8,pi/8)
    for k in range(8):
        g = Teil(f,0.,0.,0.,k*pi/4)
        for z in (.3,.95):
            tafel(g,-.075,.075,z-.02,z+.3,-.66,'Gewände')
            tafel(g,-.055,.055,z,z+.28,-.668,wurf.choice(('smoke','Fensterlicht')))


def wälle(q):
    """The ramparts under the ruins, and the terrace gardens to the right and the left."""
    def zug_(punkte, krone, fuß=-2.3, schießscharten=0.):
        for (a,b),(c,e) in zip(punkte,punkte[1:]):
            l = hypot(c-a,e-b)
            f = Teil(q,a,b,0.,atan2(e-b,c-a))
            f.face([(0,-.12,fuß),(l,-.12,fuß),(l,0,krone),(0,0,krone)],'Buntsandstein')
            f.face([(0,0,krone),(l,0,krone),(l,.24,krone),(0,.24,krone)],'Gewände')
            f.face([(l,.24,krone),(0,.24,krone),(0,.24,krone-.5),(l,.24,krone-.5)][::-1],'Buntsandstein')
            f.block(l/2,-.0,krone-.14,l,.07,.05,'Gewände')
            for i in range(int(l/.62)):             # a row of small loops
                tafel(f,(i+.5)*.62-.03,(i+.5)*.62+.03,krone-.55,krone-.3,-.075,'Schatten')
        for a,b in punkte[1:-1]:                    # a pilaster closes the corner
            q.block(a,b-.05,(fuß+krone)/2+.05,.2,.2,krone-fuß+.1,'Buntsandstein')
    zug_([(-6.3,.6),(-5.1,-.62),(-3.05,-.72)],-.12)
    zug_([(1.95,-1.15),(3.6,-1.3),(5.35,-1.05)],-.25)
    zug_([(7.6,.35),(8.55,2.2),(8.75,8.2)],.14)
    f = Teil(q,-10.9,1.7,-.35,.12)                  # the garden terrace on the left, on arches of its own
    bogenwand(f,lambda u,t,w: (u,.45*t,w),-1.9,2.1,-1.9,.0,[(-1.35+.78*i,.27,-1.7,-.72) for i in range(5)],'Buntsandstein','Innenwand',ring=(.06,-.03,'Gewände'))
    f.face([(-1.9,.45,-1.9),(2.1,.45,-1.9),(2.1,.45,0.),(-1.9,.45,0.)],'Schatten')
    f.face([(-1.9,.0,0.),(2.1,.0,0.),(2.1,1.6,0.),(-1.9,1.6,0.)],'Kies')
    f.face([(2.1,0.,-1.9),(2.1,1.6,-1.9),(2.1,1.6,0.),(2.1,0.,0.)],'Buntsandstein')
    balken(f,[(-1.9,.05,.02),(2.1,.05,.02)],.12,.16,'Gewände')


p = city_parts()
q = Teil(p,*BURG[:2],HOF,BURG[2])
friedrichsbau(q)
altan(q)
p.draw('Friedrichsbau',0,0,0)
p = city_parts()
q = Teil(p,*BURG[:2],HOF,BURG[2])
ruinen(q)
dicker_turm(q)
glockenturm(q)
gesprengter_turm(q)
nebenbauten(q)
wälle(q)
p.draw('Schlossruine',0,0,0)
tricolour('Fahne auf dem Torturm',*q.ort(1.75,6.3,3.32),.5,('2b2a2d','efc452'),-.1)
p = city_parts()
Teil(p,*q.ort(1.75,6.3,2.9)).vertical(0,0,0.,.44,.011,'Eisen',n=5)
p.draw('Fahnenmast',0,0,0)
FLUT = 'ffd3a2'                                     # the floodlights are whiter than the lanterns
for u,v,w_,watt in ((-1.75,-1.45,.22,26.),(.65,-1.45,.22,26.),(-2.3,-3.9,-1.7,40.),(-.5,-4.1,-1.7,40.),(1.35,-3.9,-1.7,40.),(-6.1,-1.6,-1.1,44.),(-4.1,-1.7,-.5,34.),(-8.9,.7,-1.,44.),(-7.75,2.6,-.3,12.),(-10.9,.3,-1.6,24.),
                    (3.,-2.7,-1.3,38.),(4.9,-2.6,-1.3,38.),(3.9,.2,.2,9.),(6.2,-2.9,-1.6,42.),(8.5,-1.5,-1.4,34.),(6.4,-.1,-.2,10.),(-.4,4.4,.4,26.),(-3.6,1.9,.2,14.),(1.75,5.4,.9,14.),(4.6,3.2,.6,14.)):
    # The first moment of the Schlossbeleuchtung, before the fireworks.
    # The keep glows red but the windows still pick out the gables in gold.
    licht = lamp('Schlossbeleuchtung',xyz(*q.ort(u,v,w_)),watt,.16,FLUT)
    licht.visible_glossy = False
    for f,m in moments:
        red = 'ff6246' if u < -3. or u > 2. or w_ < 0 else 'ff9270'
        key(licht.data,'color',color(dict(night=red,dusk='ff905e').get(m,FLUT))[:3],f)
        key(licht.data,'energy',watt*dict(dawn=.68,day=.145,evening=.74,dusk=1.23,night=2.34)[m],f)


# --- The Old Bridge and its gate --------------------------------------------------------------------------------------
group('11  •  Alte Brücke')
NORD, SÜD = (-9.7,-23.9), (4.9,-12.8)               # its two ends
LANG, KURS = hypot(SÜD[0]-NORD[0],SÜD[1]-NORD[1]), atan2(SÜD[1]-NORD[1],SÜD[0]-NORD[0])
BREIT, BÖGEN = .54, 9
bahn = lambda u: 2.14+.36*max(0.,1-(2*u/LANG)**2)   # the camber of the roadway above the water


def standbild(q, u, v, w, k=1., gott=True):
    """An elector or a goddess on a tall pedestal, river gods at the foot."""
    s = Teil(q,u,v,w,0.,k)
    rings(s,[rekt(a,a,z) for a,z in ((.25,0.),(.25,.1),(.2,.13),(.2,.2),(.15,.24),(.13,.72),(.18,.75),(.18,.8))],'Bildstein')
    lathe(s,0,0,[(.8,.1),(.92,.12),(1.05,.085),(1.18,.115),(1.26,.05)],'Bildstein',8)
    s.vertical(0,0,1.25,1.38,.052,'Bildstein',.055,n=8)
    zug(s,[(.09,0,1.2),(.2,-.03,1.12),(.24,-.05,1.24)],.03,'Bildstein',5)
    zug(s,[(-.09,0,1.2),(-.17,-.04,1.06),(-.08,-.1,1.)],.03,'Bildstein',5)
    if gott:                                        # her spear
        s.tube((.245,-.05,.8),(.245,-.05,1.56),.01,'Bildstein',.003,4)
    for a in (.7,2.4,3.9,5.5):
        x, y = .25*cos(a), .25*sin(a)
        s.tube((x*.75,y*.75,.2),(x*1.12,y*1.12,.36),.07,'Bildstein',.05,6)
        s.vertical(x*1.16,y*1.16,.35,.44,.036,'Bildstein',.034,n=6)


def brücke(p):
    q = Teil(p,(NORD[0]+SÜD[0])/2,(NORD[1]+SÜD[1])/2,PEGEL,KURS)
    feld_, bögen = LANG/BÖGEN, []
    for i in range(BÖGEN):
        u = (i+.5-BÖGEN/2)*feld_
        r = .72+.09*(1-(2*u/LANG)**2)
        bögen.append((u,r,-1.1,bahn(u)-.27-r))
    ort = lambda u,t,w: (u,-BREIT+2*BREIT*t,w)
    bogenwand(q,ort,-LANG/2-1.6,LANG/2+.5,-1.1,lambda u: bahn(u)-.06,bögen,'Brückenstein','Brückenstein',rück='Brückenstein',ring=(.13,-.012,'Gewände'),n=12)
    us = np.linspace(-LANG/2-1.6,LANG/2+.5,40)
    for a,b in zip(us,us[1:]):
        q.face([(a,-BREIT,bahn(a)),(b,-BREIT,bahn(b)),(b,BREIT,bahn(b)),(a,BREIT,bahn(a))],'Pflaster')
    for s in (-1,1):                                # cornice, parapet and coping on both sides
        for o,z,b,h,m in ((BREIT+.01,-.09,.12,.08,'Gewände'),(BREIT-.03,-.012,.09,.27,'Brückenstein'),(BREIT-.03,.256,.13,.05,'Gewände')):
            balken(q,[(float(u),s*o,bahn(u)+z) for u in np.linspace(-LANG/2-1.5,LANG/2+.42,24)],b,h,m)
    for i in range(1,BÖGEN):                        # piers with their cutwaters
        u, b = (i-BÖGEN/2)*feld_, .26
        oben = bögen[i][3]-.12
        for s in (-1,1):
            spitze = [(u-b,s*BREIT,-1.1),(u+b,s*BREIT,-1.1),(u,s*(BREIT+.46),-1.1)][::1 if s > 0 else -1]
            rings(q,[[(x,y,z) for x,y,_ in spitze] for z in (-1.1,oben)],'Brückenstein',caps=False)
            rings(q,[[(u+(x-u)*1.1,s*BREIT+(y-s*BREIT)*1.06,z) for x,y,_ in spitze] for z in (oben,oben+.06)],'Gewände')
            for j in range(3):
                a, c = spitze[j], spitze[(j+1)%3]
                q.face([(a[0],a[1],oben+.05),(c[0],c[1],oben+.05),(u,s*(BREIT+.0),oben+.4)],'Brückenstein')
    for i,s,g in ((7,-1,False),(4,1,True)):         # the elector near the gate, the goddess in the middle
        u = (i-BÖGEN/2)*feld_
        rings(q,[[(u-a,s*(BREIT-.1),z),(u+a,s*(BREIT-.1),z),(u+a,s*(BREIT+c),z),(u-a,s*(BREIT+c),z)][::-s] for a,c,z in ((.12,.02,bahn(u)-.62),(.3,.34,bahn(u)-.12),(.3,.34,bahn(u)+.3))],'Gewände')
        standbild(q,u,s*(BREIT+.05),bahn(u)+.28,1.05,g)
    for i,s in ((1,-1),(2,1),(3,-1),(5,-1),(6,1),(8,1)):
        u = (i-BÖGEN/2)*feld_
        x, d, z = q.ort(u,s*(BREIT-.03),bahn(u)+.28)
        laterne(p,x,d,z,.72,30. if i%2 else 0.)
    for u,v,n in ((-7.6,-.1,2),(-6.1,.2,1),(-4.7,-.2,3),(-3.3,.15,2),(-1.9,-.22,2),(-.5,.1,1),(1.,-.15,2),(2.2,.2,3),(3.7,-.2,2),(5.,.1,2),(6.3,-.18,3),(7.4,.18,2),(8.4,-.05,2)):
        x, d, z = q.ort(u,v,bahn(u))
        leute.append((x,d,z,n))
    return q


def brückentor(p):
    """Two white round towers with curved caps, and the little house of the guard over the passage."""
    q = Teil(p,SÜD[0]+.95*cos(KURS),SÜD[1]+.95*sin(KURS),0.,KURS+pi/2)       # its front looks back over the bridge
    boden_, h = bahn(LANG/2)+PEGEL, 3.35
    for s in (-1,1):
        u = s*.82
        lathe(q,u,0.,[(-.4,.5),(.35,.46),(.42,.43),(h,.41)],'Verputz',20,caps=False)
        lathe(q,u,0.,[(-.4,.51),(.3,.475),(.36,.475)],'Werkstein',20)
        for z in (boden_+.95,2.62,h-.06):
            lathe(q,u,0.,[(z,.42),(z,.455),(z+.06,.455),(z+.06,.42)],'Werkstein',20,caps=False)
        lathe(q,u,0.,[(h,.5),(h+.05,.51),(h+.18,.49),(h+.36,.38),(h+.5,.22),(h+.58,.14),(h+.7,.15),(h+.76,.17),(h+.84,.12),(h+1.02,.03),(h+1.22,.008)],'Schiefer',20)
        q.vertical(u,0.,h+1.16,h+1.26,.028,'Gold',n=7)
        for a in (-.7,0.,.7):
            f = Teil(q,u,0.,0.,a)
            for z,b in ((boden_+.45,.05),(2.3,.055),(2.95,.07)):
                tafel(f,-b-.02,b+.02,z-.02,z+.27,-.437,'Werkstein')
                tafel(f,-b,b,z,z+.25,-.446,'Fensterlicht' if z > 2.9 and a == 0. else 'Schatten')
    rings(q,[rekt(.46,.32,-.4),rekt(.46,.32,2.45)],'Verputz',caps=False)
    for y,k in ((-.32,1),(.32,-1)):
        f = Teil(q,0.,0.,0.,0. if k > 0 else pi)
        arch(f,0.,-.334,boden_,.66,1.02,.33,'Werkstein',10)
        arch(f,0.,-.344,boden_,.52,.93,.26,'Dunkel',10)
        for i in range(5):
            u = -.2+.1*i
            tafel(f,u-.008,u+.008,boden_+.55,boden_+.8,-.352,'Eisen')
        for u in (-.26,0.,.26):
            fenster(f,u,-.32,boden_+1.12,.12,.17,'Werkstein',1,'Fensterlicht' if u == 0. else 'smoke')
        rings(f,[rekt(.47,.03,2.38,0.,-.33),rekt(.47,.05,2.44,0.,-.33)],'Werkstein')
    walm(q,.92,.64,2.45,.42,'Biber dunkel',.07)
    return q


p = city_parts()
steg = brücke(p)
p.draw('Alte Brücke',0,0,0)
p = city_parts()
brückentor(p)
p.draw('Brückentor',0,0,0)
for u,v,w_,watt in ((-.35,0.,1.9,0.),(-1.8,-.2,1.6,26.),(1.8,-.4,1.6,26.)):
    if watt:
        lampen.append(((SÜD[0]+.95*cos(KURS)+u*cos(KURS+pi/2)-v*sin(KURS+pi/2)-.9*cos(KURS),SÜD[1]+.95*sin(KURS)+u*sin(KURS+pi/2)+v*cos(KURS+pi/2)-.9*sin(KURS),w_),watt))
for i in range(5):                                  # floodlights at the piers
    lampen.append((steg.ort(-7.1+3.55*i,-2.3,.4),30.,FLUT))
for i in range(BÖGEN):
    u = (i+.5-BÖGEN/2)*LANG/BÖGEN
    # Aim the uplights just inside the arch to reveal its curved soffit.
    ob = lamp('Bogen',xyz(*steg.ort(u,-.16,.96)),5.,.26,'ffbf76',xyz(*steg.ort(u+.22,-.03,bahn(u)-.38)))
    ob.visible_glossy = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,dawn=2.8,evening=1.,dusk=12.,night=18.)[m],f)


# --- Plants -----------------------------------------------------------------------------------------------------------
grün, auf = Random(1386), xyz(0,0,1)-xyz(0,0,0)
laub = Batch([foliage('Laub '+h,h) for h in ('2f4e2a','487234','668a3c','89ae4b','a8c55b','37572b','507a36','6d9942','f4ecdf','29462a','3b6133','567f42','2f5230','45703a','608b40','7ea24a','f2c3cc','e59fb1','7a9a3c','9dbb4c','5f7d31','c4cf6a','2c4a35','3e6444','567d52')])
blüte = Batch([foliage('Blüte '+h,h) for h in ('47743c','c92f35','f3b8c4','fcf4e8','e8728f','f6c55a','f08a5c','8e2036','7d56a4')])
holz = city_parts()
LINDE, KASTANIE, WALD, BUCHE, KIRSCHE, REBE, ZYPRESSE = (1,2,3,4), (5,6,7,2), (12,13,14,15), (10,13,2,3), (16,17,16,8), (20,18,19,21), (22,23,24,23)
ROT, ROSÉ, WEISS, ROSA, GELB, LACHS, DUNKELROT, LILA = range(1,9)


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


def waldbaum(x, d, z, h, ton=WALD, weit=1., n=7, massen=3):
    """A tree of the woods, seen from afar."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.15),(x,d,z+.4*h),.034*h,'Bark',.02*h,n=4)
    dreh = grün.uniform(0,tau)
    for i,(aus,hoch,r) in enumerate([(.17,.46,.23)]*massen+[(.03,.72,.23)]):
        a = dreh+i*tau/massen+grün.uniform(-.25,.25)
        aus, r = aus*h*weit*grün.uniform(.85,1.15), r*h*weit*grün.uniform(.88,1.14)
        knolle(xyz(x+aus*cos(a),d+aus*sin(a),z+h*hoch*grün.uniform(.96,1.04)),r,1.08*r/weit,ton,n)
    span.finish()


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


def baum(x, d, z, h, ton=LINDE, weit=1., äste=34, n=10, blatt=.72, stamm=.3):
    """A broadleaf tree near the viewer."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.12),(x,d,z+.44*h),.028*h,'Bark',.016*h,6)
    kern(x,d,z+h*(stamm+.95)/2,.18*h*weit,.225*h*(1.2-stamm)/.86,ton[0])
    for j in range(äste):
        t, a = (j+.5)/äste, 2.4*j+grün.uniform(-.2,.2)
        w = weit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stamm+(.86-stamm)*t)
        if j%3 == 0:
            holz.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*grün.uniform(.16,.2)*(18/äste)**.36
        büschel(xyz(*c),k*weit,k,ton,n,blatt)
    span.finish()


def strauch(x, d, z, r, ton=None, n=7, blüten=None):
    ton = ton or grün.choice((LINDE,KASTANIE,LINDE))
    span = TreeSpan(x,d,z,laub,holz)
    kern(x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(10):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/10)
        q = xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grün.uniform(.7,1.))
        büschel(q,.44*r,.38*r,ton,n,.86)
        if blüten and j%2 == 0:
            blume(x+1.15*w*cos(a),d+1.15*w*sin(a),z+r*(1.32-.9*(w/r)**2),grün.choice(blüten),.12)
    span.finish()


def zypresse(x, d, z, h, r=None, ton=ZYPRESSE, n=90):
    """A slender cypress: upright sprays round a dark spindle."""
    r = r or .13*h
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.1),(x,d,z+.2*h),.03*h,'Bark',n=5)
    ringe = [[xyz(x+r*w*cos(tau*i/8),d+r*w*sin(tau*i/8),z+h*t) for i in range(8)] for t,w in ((.06,.5),(.2,.86),(.45,.9),(.72,.6),(.97,.03))]
    for a,b in zip(ringe,ringe[1:]):
        for i in range(8):
            laub.face([a[i],a[(i+1)%8],b[(i+1)%8],b[i]],ton[0])
    for j in range(n):
        t, a = .06+.84*(j+.5)/n, 2.4*j
        w = float(np.interp(t,(0.,.2,.45,.72,1.),(.6,.92,.95,.64,.08)))*r
        q = xyz(x+w*cos(a),d+w*sin(a),z+h*t)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        k = .1*h*grün.uniform(.8,1.2)
        laub.face([q-quer*.34*k,q+aus*.22*k-auf*.2*k,q+quer*.34*k,q+aus*.1*k+auf*k],grün.choice(ton[1:]))
    span.finish()


def blume(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = grün.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(blüte.fs)//2%7))
    blüte.face([q-s*1.1-auf*.014,q-t*.8,q+s*1.1+auf*.014,q+t*.8],0)      # tilted, so that neighbours never share a plane
    q = q+auf*grün.uniform(.03,.06)
    blüte.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+auf*.02,q-s*.5+t*.62+auf*.02],m)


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
FAHRT = []                                          # boats under way, for their wakes


def sitzt(q, u, v, z, m, h=.4):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Haut',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,wurf.choice(HAAR),.06*h,n=6)


def steht(q, u, v, z, m, h=.4, schritt=.045):
    for s in (-1,1):
        q.tube((u+s*schritt*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,wurf.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Haut',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,wurf.choice(HAAR),.06*h,n=6)


def schirm(p, x, d, z, m, r=.5, h=.8, n=8, zweite='Tuch weiß'):
    """A parasol with panels in two colours."""
    p.tube((x,d,z),(x,d,z+h),.015,'Holz',n=4)
    kante = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.13) for i in range(n)]
    for i in range(n):
        t = m if i%2 else zweite
        p.face([kante[i],kante[(i+1)%n],(x,d,z+h+.05)],t)
        p.face([kante[(i+1)%n],kante[i],(x,d,z+h+.035)],t)


def tisch(p, x, d, z, dreh, gäste=2, h=.4):
    q = Teil(p,x,d,z,dreh)
    q.vertical(0,0,0.,.2,.016,'Eisen',n=5)
    q.vertical(0,0,.2,.22,.17,'Lack weiß',n=9)
    n = 4 if gäste > 2 else 2
    for i in range(n):
        a = tau*i/n
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Holz')
        if i < gäste:
            sitzt(q,.27*cos(a),.27*sin(a),.16,wurf.choice(KLEIDER),h)


def bank(p, x, d, z, dreh, gäste=0, h=.42, m='Lack holz'):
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


def picknick(p, x, d, z, dreh, gäste, m):
    """A blanket with a basket, a bottle and friends."""
    q = Teil(p,x,d,z,dreh)
    q.block(0,0,.012,1.,.78,.024,m)
    for u in (-.25,.25):
        tafel(Form(q,lambda a,b,c: (a,c,.0265)),u-.03,u+.03,-.39,.39,0.,'Tuch weiß')
    q.block(.08,.02,.08,.18,.13,.11,'Holz')
    q.vertical(-.14,.08,.02,.13,.02,'Lack grün',.012,n=6)
    for i in range(gäste):
        a = tau*i/gäste+.5
        sitzt(q,.36*cos(a),.26*sin(a),.02,wurf.choice(KLEIDER),.47)


def rad(p, x, d, z, a, m, fahrer=None, k=1.2):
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


# --- The vineyard on its spur -----------------------------------------------------------------------------------------
group('15  •  Weinberg')
WINZER, TREPPE = Random(77), radians(-35.)
rebe = lambda r, a, z: (WEIN[0]+r*cos(a),WEIN[1]+r*sin(a),z)
stufe = lambda r: .3+HOCH*sum(r < s for s in STUFEN)
WEITE = lambda r: .5/r                              # half the angle that the stair takes away

p, erde, kies = city_parts(), city_parts(), city_parts()
for i,R in enumerate(STUFEN):
    unten, oben = stufe(R+.1), stufe(R-.1)
    for a0,a1 in ((TREPPE+WEITE(R),radians(250.)),(radians(-110.),TREPPE-WEITE(R))):
        n = max(2,round((a1-a0)*R/.8))
        w = [a0+(a1-a0)*k/n for k in range(n+1)]
        for a,b in zip(w,w[1:]):
            p.face([rebe(R+.07,a,unten-.45),rebe(R+.07,b,unten-.45),rebe(R,b,oben+.05),rebe(R,a,oben+.05)],'Gartenmauer')
            for r0,z0,r1,z1 in ((R+.05,oben+.05,R+.05,oben+.1),(R+.05,oben+.1,R-.17,oben+.1),(R-.17,oben+.1,R-.17,oben-.03)):
                p.face([rebe(r0,a,z0),rebe(r0,b,z0),rebe(r1,b,z1),rebe(r1,a,z1)],'Werkstein')
    innen = STUFEN[i+1]+.05 if i < 4 else 4.5
    n = round(tau*R/1.1)
    for k in range(n):
        a, b = tau*k/n, tau*(k+1)/n
        erde.face([rebe(R-.12,a,oben),rebe(R-.12,b,oben),rebe(innen,b,oben),rebe(innen,a,oben)],'Rebenerde')
hof = lambda a: -1.9 < (a+pi)%tau-pi < 1.1           # the court of the wine house, and a lawn behind it
for k in range(30):
    a, b = tau*k/30, tau*(k+1)/30
    kies.face([rebe(0.,0.,stufe(1.)),rebe(4.5,a,stufe(1.)),rebe(4.5,b,stufe(1.))],'Kies' if hof((a+b)/2) else 'Rasen')
q = Teil(p,*WEIN,0.,TREPPE)                         # the stair, one flight for every wall
for R in STUFEN:
    unten = stufe(R+.1)
    for k in range(6):
        q.block(R+.76-.16*k,0.,unten+(HOCH*(k+1)/6-.12)/2,.16,.74,HOCH*(k+1)/6+.12,'Werkstein')
    for s in (-1,1):
        u0, u1, v0, v1 = R-.19, R+.96, s*.37, s*.51
        o0, o1 = unten+HOCH+.14, unten+.12
        for v,k in ((v0,-s),(v1,s)):
            f = [(u0,v,unten-.12),(u1,v,unten-.12),(u1,v,o1),(u0,v,o0)]
            q.face(f if k < 0 else f[::-1],'Gartenmauer')
        f = [(u0,v0,o0),(u1,v0,o1),(u1,v1,o1),(u0,v1,o0)]
        q.face(f if s > 0 else f[::-1],'Werkstein')
        q.face([(u1,min(v0,v1),unten-.12),(u1,max(v0,v1),unten-.12),(u1,max(v0,v1),o1),(u1,min(v0,v1),o1)],'Gartenmauer')
p.draw('Weinbergsmauern',0,0,0)
erde.draw('Worked earth',0,0,0)
kies.draw('Gravel',0,0,0)


def rebzeile(p, r, a0, a1, z):
    """A row of vines on its wires: a dark hedge under many leaves, with posts."""
    l = (a1-a0)*r
    if l < .5:
        return
    n, kante = max(2,round(l/.4)), []
    for i in range(n+1):
        a, t = a0+(a1-a0)*i/n, 1.9*i+7.*r
        b, h = (.06+.02*sin(1.7*t))*(.5 if i in (0,n) else 1.), (.35+.04*sin(1.1*t))*(.8 if i in (0,n) else 1.)
        kante.append([xyz(*rebe(r+o*b*k,a,z+q*h)) for o,k,q in ((1.,.7,.2),(1.,1.2,.62),(0.,0.,1.),(-1.,1.2,.62),(-1.,.7,.2))])
    for A,B in zip(kante,kante[1:]):
        for j in range(4):
            laub.face([A[j],B[j],B[j+1],A[j+1]],REBE[0])
    for i in range(round(l*30)):
        a, s, t = WINZER.uniform(a0,a1), WINZER.choice((1,1,1,-1)), WINZER.random()
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        q = xyz(*rebe(r+s*(.1-.07*t),a,z+.09+.36*t))
        k, e = WINZER.uniform(.05,.085), WINZER.uniform(-.7,.7)
        hoch = (auf*(1.-.6*t)+aus*s*(.35+.8*t)).normalized()
        e, f = (quer*cos(e)+hoch*sin(e))*k, (hoch*cos(e)-quer*sin(e))*k
        laub.face([q-e*.9-f*.3,q-f*.8,q+e*.9-f*.25,q+f],REBE[1 if t < .3 else WINZER.choice((1,2,2,3)) if t < .75 else WINZER.choice((2,3,3))])
    for i in range(round(l/1.3)+1):
        a = a0+(a1-a0)*i/round(l/1.3) if l > .7 else a0
        x, d, _ = rebe(r,a,0.)
        p.vertical(x,d,z-.05,z+.47,.014,'Holz',n=4)


pfähle = city_parts()
HÜTTE = 10.75, radians(-14.)
for i,R in enumerate(STUFEN):
    innen = STUFEN[i+1] if i < 4 else 4.7
    r = R-.42
    while r > innen+.36:
        teile = [(radians(-101.),TREPPE-.62/r),(TREPPE+.62/r,radians(38.))]
        if i == 1:
            teile = [teile[0],(teile[1][0],HÜTTE[1]-.75/r),(HÜTTE[1]+.75/r,teile[1][1])]
        for a0,a1 in teile:
            m = max(1,round((a1-a0)*r/5.2))
            for j in range(m):
                rebzeile(pfähle,r,a0+(a1-a0)*(j+.02)/m,a0+(a1-a0)*(j+.97)/m,stufe(r))
        r -= .56
pfähle.draw('Rebpfähle',0,0,0)
gepflanzt('Weinberg')


def rebhaus(p, x, d, z, dreh, b=.95, l=.85, h=.72):
    """The little house of a winegrower under its tent roof."""
    q = Teil(p,x,d,z,dreh)
    rings(q,[rekt(b/2,l/2,-.1),rekt(b/2,l/2,h)],'Verputz',caps=False)
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*b/2,t*l/2,h/2-.05,.12,.12,h+.1,'Werkstein')
    rings(q,[rekt(b/2+.14,l/2+.14,h-.03),rekt(b/2+.14,l/2+.14,h+.01),rekt(b/2-.12,l/2-.12,h+.36),rekt(.03,.03,h+.86)],'Biber rot')
    q.vertical(0,0,h+.82,h+.98,.03,'Gold',.004,n=6)
    arch(q,0.,-l/2-.014,0.,.32,.56,.16,'Werkstein',8)
    arch(q,0.,-l/2-.024,0.,.25,.51,.125,'Lack grün',8)
    for k in (1,3):
        f = Teil(q,0.,0.,0.,k*pi/2)
        fenster(f,0.,-b/2,.3,.2,.24,'Werkstein',2,'Fensterlicht')


p = city_parts()
x, d, z = rebe(*HÜTTE,stufe(10.7))
rebhaus(p,x,d,z,HÜTTE[1]+pi/2)
x, d, z = rebe(3.1,radians(-8.),stufe(1.))
q = haus_oben = Teil(p,x,d,z,-.25)                  # the wine house on the top
rings(q,[rekt(1.05,.72,-.1),rekt(1.05,.72,.62)],'Gartenmauer',caps=False)
rings(q,[rekt(1.1,.77,.6),rekt(1.1,.77,.66)],'Holz')
rings(q,[rekt(1.04,.71,.66),rekt(1.04,.71,1.18)],'Verputz',caps=False)
walm(q,2.08,1.42,1.16,.86,'Biber braun',.16,steil=.7)
q.block(.3,.1,1.8,.2,.18,.5,'Schornstein')
for f,b,aus,k in seiten(q,2.08,1.42):
    for i in range(round(b/.26)+1):                 # half-timbering on the upper floor
        f.block(-b/2+b*i/round(b/.26),-aus-.005,.92,.045,.03,.5,'Holz')
    f.block(0.,-aus-.005,.79,b,.03,.04,'Holz')
    for u in ((-.52,0.,.52) if b > 1.8 else (-.3,.3)):
        tafel(f,u-.09,u+.09,.84,1.1,-aus-.028,'Fensterlicht')
        tafel(f,u-.012,u+.012,.84,1.1,-aus-.036,'Holz')
    for u in ((-.6,.6) if b > 1.8 else (0.,)):
        fenster(f,u,-aus-.01,.2,.2,.28,'Werkstein',2)
arch(q,0.,-.745,0.,.3,.5,.15,'Holz',8)
for x,d,m,g in ((-10.6,-45.6,'Tuch rot',3),(-12.,-46.1,'Tuch gelb',2),(-13.6,-46.,'Tuch rot',4)):
    tisch(p,x,d,stufe(1.),.4,g)
    schirm(p,x,d,stufe(1.)+.2,m,.5,.62)
steht(p,*rebe(12.3,radians(-52.),stufe(12.3)),'5e7f63',.42)                        # two at work among the vines
steht(p,*rebe(8.4,radians(-58.),stufe(8.4)),'3f6a8f',.42)
for r,a,w in ((13.1,TREPPE+.085,16.),(8.95,TREPPE-.13,16.),(5.4,TREPPE+.2,14.),(2.2,-1.75,14.)):       # lanterns on the stair and in the court
    x, d, z = rebe(r,a,stufe(r))
    laterne(p,x,d,z,1.,w)
ecken = [(-13.9,-44.6),(-12.2,-46.6),(-10.2,-45.9),(-9.9,-44.)]      # coloured bulbs over the tables
for x,d in ecken:
    p.vertical(x,d,stufe(1.)-.05,stufe(1.)+1.25,.02,'Holz',n=5)
for (x,d),(X,D) in zip(ecken,ecken[1:]):
    n = 11
    for i in range(n+1):
        t = i/n
        a, b, c = x+(X-x)*t, d+(D-d)*t, stufe(1.)+1.22-.9*t*(1-t)
        if i:
            p.tube(vor,(a,b,c),.006,'Dunkel',n=3)
        vor = (a,b,c)
        if 0 < i < n:
            p.vertical(a,b,c-.075,c-.01,.018,'Laternenglas',.012,n=5)
p.draw('Weingut',0,0,0)
lampen += [((-11.4,-45.2,stufe(1.)+1.),16.),((*rebe(9.95,HÜTTE[1]-.1,stufe(10.7)+.8),),12.)]
for x,d,h,t in ((-15.7,-41.2,3.,LINDE),(-18.6,-42.6,2.7,KASTANIE),(-14.1,-39.4,2.4,LINDE),(-17.7,-45.4,2.3,BUCHE)):
    baum(x,d,stufe(1.),h,t,1.15,56,11)
zypresse(-10.2,-41.4,stufe(1.),1.9)
zypresse(-9.6,-42.2,stufe(1.),1.5)

# --- The rose garden on its terrace -----------------------------------------------------------------------------------
group('16  •  Rosengarten')
ROSEN = Random(1693)
RUND, SORTEN = (0.,-71.5), (ROT,ROSA,LACHS,WEISS,GELB,DUNKELROT)       # the middle of the round bed
BEETE = [(s*3.35 if s > 0 else -5.95,s*5.95 if s > 0 else -3.35,-68.05-3.75*i-2.95,-68.05-3.75*i) for i in range(5) for s in (1,-1)]
BEETE += [(.75 if s > 0 else -2.65,2.65 if s > 0 else -.75,-75.55-2.75*i-2.1,-75.55-2.75*i) for i in range(4) for s in (1,-1)]
BEETE = [b for b in BEETE if b[2] > -87.]
RASEN = [(.75,6.4,-65.3,-62.5),(-8.8,-.75,-65.3,-62.5),(-8.8,-6.75,-88.,-67.6)]
QUADRAT = -2.95,2.95,-74.45,-68.55                  # it is laid in rings instead of squares

liegt = lambda x, d, r: r[0] < x < r[1] and r[2] < d < r[3]
xs = sorted({-9.,7.,*(e for r in (*BEETE,*RASEN,QUADRAT) for e in r[:2])})
ds = sorted({-88.,BRÜSTUNG,*(e for r in (*BEETE,*RASEN,QUADRAT) for e in r[2:])})
grund = {m:city_parts() for m in ('Erde','Rasen','Kies')}
for a,b in zip(xs,xs[1:]):
    for c,e in zip(ds,ds[1:]):
        x, d = (a+b)/2, (c+e)/2
        if not liegt(x,d,QUADRAT):
            m = 'Erde' if any(liegt(x,d,r) for r in BEETE) else 'Rasen' if any(liegt(x,d,r) for r in RASEN) else 'Kies'
            grund[m].face([(q,r,TERRASSE) for q,r in ((a,c),(b,c),(b,e),(a,e))],m)
WINKEL = [k*pi/24 for k in range(48)]
beet_ = lambda a: min(a%(pi/2),pi/2-a%(pi/2)) > pi/24*1.9          # the four beds of the ring lie between the paths
for i,a in enumerate(WINKEL):
    b = WINKEL[(i+1)%48] or tau
    k = [(QUADRAT[1]-QUADRAT[0])/2/max(abs(cos(w)),abs(sin(w))) for w in (a,b)]
    P = lambda r,w: (RUND[0]+r*cos(w),RUND[1]+r*sin(w),TERRASSE)
    grund['Erde'].face([(*RUND,TERRASSE),P(1.12,a),P(1.12,b)],'Erde')
    grund['Kies'].face([P(1.12,a),P(1.5,a),P(1.5,b),P(1.12,b)],'Kies')
    m = 'Erde' if beet_((a+b)/2) else 'Kies'
    grund[m].face([P(1.5,a),P(2.35,a),P(2.35,b),P(1.5,b)],m)
    grund['Kies'].face([P(2.35,a),P(k[0],a),P(k[1],b),P(2.35,b)],'Kies')
for m,name in (('Erde','Worked earth'),('Rasen','Contour field'),('Kies','Gravel')):
    grund[m].draw(name,0,0,0)


def hecke(punkte, z, b=.17, h=.2, ton=KASTANIE, zu=False, dicht=34):
    """A clipped hedge of box along a line, or round a bed."""
    P = [xyz(x,d,z) for x,d in punkte]
    n, reihe = len(P), []
    for i,q in enumerate(P):
        v, w = (P[(i-1)%n] if zu or i else None), (P[(i+1)%n] if zu or i < n-1 else None)
        e = [(k-l).normalized() for k,l in ((q,v),(w,q)) if k is not None and l is not None]
        lang = (e[0]+e[-1]).normalized()
        quer = auf.cross(lang)*(b/2/max(.4,lang.dot(e[0])))
        if not zu and i in (0,n-1):
            q = q+lang*(b/2*(1 if i else -1))
        reihe.append([q+quer*u+auf*w_*h for u,w_ in ((-1.,0.),(-1.,.82),(-.72,1.),(.72,1.),(1.,.82),(1.,0.))])
    for A,B in zip(reihe,reihe[1:]+reihe[:1] if zu else reihe[1:]):
        for j in range(5):
            laub.face([A[j],B[j],B[j+1],A[j+1]][::-1],ton[1])
        lang = (B[2]+B[3]-A[2]-A[3])*.5
        l = lang.length
        lang, quer = lang/l, auf.cross(lang/l)
        o = (A[0]+A[5])*.5
        for i in range(round(l*dicht)):
            u = ROSEN.uniform(-1.9,1.9)
            top = abs(u) < 1.
            q = o+lang*ROSEN.uniform(0.,l)+(quer*u*b/2+auf*h*1.02 if top else quer*(1.06 if u > 0 else -1.06)*b/2+auf*h*(1.95-abs(u))*1.05)
            k, e, hoch = ROSEN.uniform(.022,.042), ROSEN.uniform(0.,pi), quer if top else auf
            g, f = lang*cos(e)*k+hoch*sin(e)*k, hoch*cos(e)*k-lang*sin(e)*k
            q = q+auf*ROSEN.uniform(0.,.016)
            laub.face([q-g,q-f,q+g+auf*.012,q+f],ROSEN.choice(ton[1:3]))
    if not zu:
        laub.face(reihe[0],ton[1])
        laub.face(reihe[-1][::-1],ton[1])


def rose(x, d, z, r, m, blüten=12, blätter=34):
    """A rose bush: a dark core, leaves and many flowers on top."""
    span = TreeSpan(x,d,z,laub)
    kern(x,d,z+.42*r,.7*r,.52*r,LINDE[0])
    for i in range(blätter):
        a, t = 2.399*i, (i+.5)/blätter
        w, h = .92*r*sqrt(1-.72*t*t), z+r*(.12+.98*t)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        q, k, e = xyz(x+w*cos(a),d+w*sin(a),h), r*ROSEN.uniform(.2,.34), ROSEN.uniform(-.8,.8)
        hoch = (auf*(1.1-t)+aus*(.2+.9*t)).normalized()
        g, f = (quer*cos(e)+hoch*sin(e))*k, (hoch*cos(e)-quer*sin(e))*k
        laub.face([q-g*.8-f*.4,q-f*.75,q+g*.8-f*.3,q+f],ROSEN.choice(LINDE[1:]))
    for i in range(blüten):
        a, t = 2.399*i+.7, (i+.5)/blüten
        w = r*.86*sqrt(t)
        blume(x+w*cos(a),d+w*sin(a),z+r*(1.2-.62*t),m,.08+.03*ROSEN.random())
    span.finish()


def hochstamm(x, d, z, h, r, m):
    """A standard rose: a ball of flowers on a stem."""
    holz.vertical(x,d,z-.05,z+h,.022,'Bark',n=5)
    span = TreeSpan(x,d,z,laub)
    kern(x,d,z+h+.5*r,.72*r,.62*r,LINDE[0])
    for i in range(38):
        t = 1-2*(i+.5)/38
        a, w = 2.399*i, sqrt(1-t*t)
        aus, quer = xyz(cos(a)*w,sin(a)*w,0)+auf*t, xyz(-sin(a),cos(a),0)
        q, k = xyz(x,d,z+h+.5*r)+aus*r*.88, r*ROSEN.uniform(.24,.36)
        hoch = aus.cross(quer).normalized()*-1.
        laub.face([q-quer*k,q-hoch*k,q+quer*k,q+hoch*k+aus*.3*k],ROSEN.choice(LINDE[1:] if t > -.2 else LINDE[:2]))
        if i < 24 and i%2 == 0:
            blume(x+r*1.02*w*cos(a),d+r*1.02*w*sin(a),z+h+.5*r+r*t*1.02,m,.085)
    span.finish()


for i,(a,b,c,e) in enumerate(BEETE):                # box round every bed and across it, a colour for every quarter
    A, B, C, E = a+.09, b-.09, c+.09, e-.09
    hecke([(A,C),(B,C),(B,E),(A,E)],TERRASSE,zu=True)
    x, d = (a+b)/2, (c+e)/2
    groß = b-a > 2.
    if groß:
        for s in (-1,1):
            hecke([(x-(B-A)/2*.93,d-s*(E-C)/2*.93),(x-.34*.75,d-s*.34)],TERRASSE,.13,.165)
            hecke([(x+(B-A)/2*.93,d+s*(E-C)/2*.93),(x+.34*.75,d+s*.34)],TERRASSE,.13,.165)
    hochstamm(x,d,TERRASSE,.46,.21,SORTEN[(i//2+3)%6])
    f, g = SORTEN[(i//2)%6], SORTEN[(i//2+(3 if groß else 2))%6]
    for u,v,m in ((0.,.72,f),(-.3,.8,f),(.3,.8,f),(0.,-.72,f),(-.3,-.8,f),(.3,-.8,f),(-.72,0.,g),(-.78,.34,g),(-.78,-.34,g),(.72,0.,g),(.78,.34,g),(.78,-.34,g)) if groß else ((-.55,.6,f),(.55,.6,g),(-.55,-.6,g),(.55,-.6,f),(0.,.68,g),(0.,-.68,f)):
        rose(x+u*(b-a-.36)/2,d+v*(e-c-.36)/2,TERRASSE,ROSEN.uniform(.2,.25),m,11 if e > -76. else 8,28)
for i in range(4):                                  # the ring round the vase
    w = [i*pi/2+pi/24*(2+20*k/8) for k in range(9)]
    P = lambda r,a: (RUND[0]+r*cos(a),RUND[1]+r*sin(a))
    e = .1/1.6, .1/2.27
    hecke([P(1.59,a) for a in np.linspace(w[0]+e[0],w[-1]-e[0],7)]+[P(2.26,a) for a in np.linspace(w[-1]-e[1],w[0]+e[1],9)],TERRASSE,zu=True)
    for k in range(5):
        rose(*P(1.93,w[0]+(w[-1]-w[0])*(k+.5)/5),TERRASSE,.24,(ROT,WEISS)[k%2],13,32)
for k in range(15):                                 # lavender under the vase
    x, d = RUND[0]+.88*cos(tau*k/15), RUND[1]+.88*sin(tau*k/15)
    kern(x,d,TERRASSE+.05,.13,.09,LINDE[2])
    for j in range(5):
        blume(x+.09*cos(1.3*j+k),d+.09*sin(1.3*j+k),TERRASSE+.13+.02*j,LILA,.07)
for d,h in ((-68.9,2.1),(-73.6,1.9),(-78.3,2.2),(-83.2,2.)):       # clipped trees on the lawn at the left
    baum(-7.75,d,TERRASSE,h,KASTANIE,.92,40,9,.6,.42)
gepflanzt('Rosen')

p = city_parts()                                    # the parapet, with the stair down to the meadow
MAUER_R, MAUER_L = 13.6, -20.


def brüstung(x0, x1):
    m, l = (x0+x1)/2, x1-x0
    p.block(m,BRÜSTUNG,.53,l,.2,1.5,'Gartenmauer')
    p.block(m,BRÜSTUNG,1.305,l,.27,.05,'Werkstein')


def pfosten(x, d, z0, z1, kugel=True, b=.3):
    p.block(x,d,(z0+z1)/2,b,b,z1-z0,'Werkstein')
    p.block(x,d,z1+.03,b+.1,b+.1,.06,'Werkstein')
    if kugel:
        lathe(p,x,d,[(z1+.05,.05),(z1+.1,.05),(z1+.13,.1),(z1+.2,.125),(z1+.27,.1),(z1+.31,.03)],'Werkstein',10)


def vase(p, x, d, z, k=1., farben=(ROT,ROSA)):
    """A stone vase full of flowers."""
    lathe(p,x,d,[(z,.09*k),(z+.04*k,.09*k),(z+.08*k,.04*k),(z+.14*k,.1*k),(z+.26*k,.15*k),(z+.3*k,.17*k),(z+.3*k,.13*k)],'Bildstein',12)
    for i in range(16):
        a, w = 2.4*i, .15*k*sqrt((i+.5)/16)
        q = xyz(x+w*cos(a),d+w*sin(a),z+.3*k+.12*k*(1-(w/(.16*k))**2))
        g, f = xyz(cos(a+.4),sin(a+.4),0)*.07*k, xyz(-sin(a+.4),cos(a+.4),0)*.06*k+auf*.03*k
        laub.face([q-g,q-f,q+g,q+f],LINDE[1+i%3])
        if i%4 != 3:
            blume(x+w*cos(a),d+w*sin(a),z+.32*k+.14*k*(1-(w/(.16*k))**2),farben[i%len(farben)],.08*k)


ps = [-.78,.78]
while ps[-1] < MAUER_R-1.:
    ps.append(min(MAUER_R,ps[-1]+3.05))
while ps[0] > MAUER_L+1.:
    ps.insert(0,ps[0]-3.05)
for a,b in zip(ps,ps[1:]):
    if a < -.7 < b:
        continue
    brüstung(a+.13,b-.13)
for i,x in enumerate(ps):
    pfosten(x,BRÜSTUNG,-.2,1.42,abs(x) > 1.)
    if abs(x) < 1.:
        vase(p,x,BRÜSTUNG,1.48,1.15)
fuß = float(ufer(0.,-59.))+.02
for i in range(7):                                  # the stair
    z = TERRASSE-(TERRASSE-fuß)*(i+1)/8
    p.block(0.,BRÜSTUNG+.2+.19*i,(z+fuß-.2)/2,1.26,.19,z-fuß+.2,'Werkstein')
p.block(0.,BRÜSTUNG+.052,TERRASSE/2,1.26,.1,TERRASSE,'Werkstein')
for s in (-1,1):
    x = s*.74
    f = Teil(p,x,BRÜSTUNG+.12,0.,pi/2)
    for v,k in ((-.1,1),(.1,-1)):
        w = [(0.,v,fuß-.2),(1.45,v,fuß-.2),(1.45,v,fuß+.2),(0.,v,TERRASSE+.3)]
        f.face(w[::k],'Gartenmauer')
    f.face([(0.,-.13,TERRASSE+.31),(1.5,-.13,fuß+.21),(1.5,.13,fuß+.21),(0.,.13,TERRASSE+.31)],'Werkstein')
    pfosten(x,BRÜSTUNG+1.7,fuß-.2,fuß+.36,True,.26)
r = NAH.weg(NAH.nah(MAUER_R+.6,-104.)[1],NAH.nah(MAUER_R+.6,BRÜSTUNG)[1],1.2)      # the terrace wall over the river, at the right edge
streifen(p,r,1.32,1.62,'Werkstein',1.33,.06)
for (x,d,a),(X,D,A) in zip(r,r[1:]):
    P = [(x-sin(a)*o,d+cos(a)*o,X-sin(A)*o,D+cos(A)*o) for o in (1.36,1.58)]
    p.face([(*P[0][:2],-.4),(*P[0][2:],-.4),(*P[0][2:],1.3),(*P[0][:2],1.3)][::-1],'Gartenmauer')
    p.face([(*P[1][:2],.8),(*P[1][2:],.8),(*P[1][2:],1.3),(*P[1][:2],1.3)],'Gartenmauer')
for x,g in ((-4.7,2),(-2.,1),(2.,2),(4.7,1),(-7.4,2)):
    bank(p,x,-65.75,TERRASSE,0.,g,.48)
for x,g in ((-6.4,0),(3.6,2),(-3.4,1)):
    bank(p,x,-62.1,TERRASSE,0.,g,.48)
for x,w in ((-6.05,24.),(-3.4,0.),(3.4,24.),(6.1,0.),(-8.7,0.)):
    laterne(p,x,-65.55,TERRASSE,1.2,w)
for x,d,w in ((-3.2,-75.,26.),(3.2,-75.,26.),(-3.15,-68.35,22.),(3.15,-68.35,22.),(-6.35,-79.,20.),(6.6,-79.,20.)):
    laterne(p,x,d,TERRASSE,1.2,w)
for x,w in ((-4.9,22.),(5.1,22.),(-11.,0.),(10.3,0.)):
    laterne(p,x,-61.05,TERRASSE,1.2,w)
q = Teil(p,*RUND,TERRASSE)                          # a stone vase where the paths cross
rings(q,[[(.62*k*cos(tau*i/12),.62*k*sin(tau*i/12),z) for i in range(12)] for k,z in ((1.,0.),(1.,.1),(.92,.12))],'Werkstein')
rings(q,[rekt(a,a,z) for a,z in ((.22,.12),(.22,.2),(.17,.24),(.15,.56),(.2,.6),(.2,.66))],'Bildstein')
vase(p,*RUND,TERRASSE+.66,1.55,(ROT,LACHS,WEISS))
q = Teil(p,1.7,-61.15,TERRASSE)                     # a telescope for the view
q.vertical(0,0,0.,.42,.03,'Eisen',.022,n=6)
q.tube((-.05,-.1,.47),(.08,.16,.51),.045,'Lack blau',.055,8)
steht(q,-.12,-.26,0.,'e2ad55',.5)
steht(q,.3,-.12,0.,'c9503f',.48)
steht(q,.54,-.06,0.,'f1e6d2',.36)
steht(p,-1.5,-61.05,TERRASSE,'8d5f86',.49)
steht(p,-1.84,-61.1,TERRASSE,'eff0ea',.52)
steht(p,-6.25,-70.35,TERRASSE,'5e7f63',.5)        # the gardener with his can
q = Teil(p,-6.08,-70.2,TERRASSE)
q.vertical(0,0,.12,.24,.055,'Lack grün',n=8)
q.tube((.03,0,.15),(.16,0,.25),.014,'Lack grün',n=4)
for x,d,g in ((2.6,-69.,2),(-.2,-74.7,2),(2.75,-73.7,1),(-3.05,-73.2,2),(.1,-63.9,2),(-2.75,-69.2,1)):
    for i in range(g):
        steht(p,x+.3*i,d+.05*i,TERRASSE,wurf.choice(KLEIDER),wurf.uniform(.47,.53))
p.draw('Rosengarten',0,0,0)
for x,d,h in ((-8.1,-64.2,1.9),(-5.7,-63.6,1.6),(6.,-63.9,1.8),(3.2,-63.4,1.3),(-3.2,-63.4,1.3)):
    zypresse(x,d,TERRASSE,h)
for x,d,r_ in ((-7.,-63.9,.34),(-4.4,-63.8,.3),(-1.7,-63.9,.3),(1.7,-63.9,.3),(4.6,-63.9,.34),(-2.4,-64.4,.26),(2.5,-64.4,.26),(5.3,-64.3,.26),(-6.3,-64.4,.26)):
    strauch(x,d,TERRASSE,r_,None,6,(ROSÉ,WEISS,LILA))
gepflanzt('Garten')

# --- The villa beside the rose garden ---------------------------------------------------------------------------------
group('17  •  Villa und Wiese')


def villa(p, x, d, z, dreh):
    """A villa of about 1900: a hipped roof, a gable with half-timbering, a round corner turret under a slate cap, a veranda."""
    q = Teil(p,x,d,z,dreh)
    W, L, H = 3.1, 2.5, 1.66
    rings(q,[rekt(W/2+.05,L/2+.05,-.3),rekt(W/2+.05,L/2+.05,.24)],'Gartenmauer',caps=False)
    rings(q,[rekt(W/2+.08,L/2+.08,.22),rekt(W/2+.08,L/2+.08,.28)],'Werkstein')
    rings(q,[rekt(W/2,L/2,.2),rekt(W/2,L/2,H)],'Putz creme',caps=False)
    rings(q,[rekt(W/2+.03,L/2+.03,H-.12),rekt(W/2+.12,L/2+.12,H-.02)],'Werkstein',caps=False)
    rings(q,[rekt(W/2+.03,L/2+.03,.93),rekt(W/2+.03,L/2+.03,.98)],'Werkstein')
    for s in (-1,1):                                # quoins
        for t in (-1,1):
            for k in range(9):
                b = .26 if k%2 else .18
                q.block(s*(W/2-b/2+.02),t*(L/2-(.44-b)/2+.02),.36+.15*k,b,.44-b,.13,'Werkstein')
    walm(q,W,L,H,1.45,'Biber rot',.2,steil=.82)
    for u,v in ((-.1,.5),(1.05,.35)):
        q.block(u,v,H+1.15,.22,.3,.85,'Schornstein')
        q.block(u,v,H+1.6,.28,.36,.05,'Werkstein')
    for f,b,aus,k in seiten(q,W,L):
        for z_,h in ((.42,.4),(1.1,.36)):
            for u in ((-.52,1.28) if k == 0 else (-.75,0.,.75) if k == 1 else (-1.05,-.35,.35,1.05) if k == 2 else (-.62,.1,.8)):
                fenster(f,u,-aus,z_,.24,h,'Werkstein',2)
                for s in (-1,1):
                    tafel(f,u+s*.21-.075,u+s*.21+.075,z_-.015,z_+h+.015,-aus-.03,'4f6b58')
    f = Teil(q,.48,-L/2)                            # the gable with the door
    b, t = .62, -.24
    rings(f,[[(-b,t,w),(b,t,w),(b,.1,w),(-b,.1,w)] for w in (-.3,H)],'Putz creme',caps=False)
    f.face([(-b,t,H),(b,t,H),(0.,t,H+1.02)],'Putz creme')
    for s in (-1,1):
        f.face([(s*(b+.13),t-.12,H-.2),(s*(b+.13),.75,H-.2),(0.,.75,H+1.05),(0.,t-.12,H+1.05)][::s],'Biber rot')
        f.face([(s*(b+.13),t-.12,H-.25),(0.,t-.12,H+1.),(0.,.4,H+1.),(s*(b+.13),.4,H-.25)][::s],'Holz')
        w = [(s*(b+.13),t-.12,H-.25),(s*(b+.13),t-.12,H-.19),(0.,t-.12,H+1.06),(0.,t-.12,H+.97)]
        f.face(w[::s],'Holz')
    for u,z0,z1 in ((-.5,H-.0,H+.18),(-.3,H,H+.5),(0.,H+.55,H+.92),(.3,H,H+.5),(.5,H,H+.18)):
        f.block(u,t-.008,(z0+z1)/2,.05,.03,z1-z0,'Holz')
    for z_,b_ in ((H+.0,1.24),(H+.52,.62)):
        f.block(0.,t-.008,z_,b_,.04,.055,'Holz')
    fenster(f,0.,t,H+.12,.32,.3,'Holz',2,'Fensterlicht')
    fenster(f,0.,t,1.06,.4,.4,'Werkstein',2,'Fensterlicht')
    arch(f,0.,t-.014,.26,.44,.62,.22,'Werkstein',10)
    arch(f,0.,t-.026,.26,.33,.55,.165,'Holz',10)
    tafel(f,-.08,.08,.5,.72,t-.034,'Fensterlicht')
    for k in range(4):
        f.block(0.,t-.09-.1*k,(.26-.065*k)/2-.05,.7,.1,.26-.065*k+.1,'Werkstein')
    u, v, r = -W/2+.12, -L/2+.12, .56                # the turret
    lathe(q,u,v,[(-.3,r+.05),(.24,r+.05)],'Gartenmauer',20,caps=False)
    lathe(q,u,v,[(.22,r+.08),(.28,r+.08)],'Werkstein',20)
    lathe(q,u,v,[(.24,r),(2.42,r)],'Putz creme',20,caps=False)
    for z_,o in ((.93,.03),(1.66,.03),(2.3,.05),(2.36,.1)):
        lathe(q,u,v,[(z_,r),(z_,r+o),(z_+.06,r+o),(z_+.06,r)],'Werkstein',20,caps=False)
    for a in (-1.15,-.38,.39,1.16,-1.92):
        f = Teil(q,u,v,0.,a)
        for z_,h in ((.42,.4),(1.1,.4),(1.8,.36)):
            tafel(f,-.15,.15,z_-.03,z_+h+.03,-r-.018,'Werkstein')
            tafel(f,-.115,.115,z_,z_+h,-r-.027,wurf.choice(SCHEIBEN))
            tafel(f,-.012,.012,z_,z_+h,-r-.035,'Lack weiß')
            tafel(f,-.115,.115,z_+.64*h,z_+.64*h+.02,-r-.034,'Lack weiß')
    lathe(q,u,v,[(2.42,r+.16),(2.5,r+.13),(2.72,r-.05),(3.02,r-.26),(3.3,.17),(3.5,.13),(3.62,.15),(3.7,.12),(4.15,.012)],'Schiefer',20)
    q.vertical(u,v,4.1,4.22,.035,'Gold',n=8)
    q.vertical(u,v,4.2,4.5,.008,'Eisen',n=4)
    q.block(u+.08,v,4.4,.2,.01,.07,'Gold')
    g = Teil(q,W/2,.1,0.,pi/2)                      # the veranda with a balcony on it
    rings(g,[[(-.8,-.85,w),(.8,-.85,w),(.8,.05,w),(-.8,.05,w)] for w in (-.3,.22)],'Gartenmauer')
    rings(g,[[(-.75,-.8,w),(.75,-.8,w),(.75,.05,w),(-.75,.05,w)] for w in (.22,.86)],'Fensterlicht',caps=False)
    for i in range(6):
        g.block(-.75+.3*i,-.81,.54,.05,.04,.66,'Lack weiß')
    for s in (-1,1):
        for i in range(3):
            g.block(s*.76,-.8+.4*i,.54,.04,.05,.66,'Lack weiß')
    for w in (.24,.62,.86):
        rings(g,[[(-.78,-.83,h),(.78,-.83,h),(.78,.03,h),(-.78,.03,h)] for h in (w,w+.05)],'Lack weiß')
    for s in range(12):
        g.vertical(-.74+.135*s,-.78,.9,1.12,.014,'Lack weiß',n=4)
    g.block(0.,-.78,1.14,1.56,.05,.035,'Lack weiß')
    for s in (-1,1):
        g.block(s*.76,-.38,1.14,.05,.82,.035,'Lack weiß')
        for i in range(6):
            g.vertical(s*.76,-.66+.13*i,.9,1.12,.014,'Lack weiß',n=4)
    f = Teil(q,-.55,-.42,H+.52)                     # a dormer on the left
    f.block(0.,-.05,0.,.42,.6,.44,'Putz creme')
    tafel(f,-.13,.13,-.14,.16,-.362,'Fensterlicht')
    tafel(f,-.012,.012,-.14,.16,-.37,'Holz')
    sattel(f,.42,.95,.21,.24,'Biber rot','Holz',.07,v=.1)
    return q


leben_ = Random(29)
VILLA = 10.4,-68.2,.12
p = city_parts()
haus_ = villa(p,*VILLA[:2],TERRASSE,VILLA[2])
kies = city_parts()
x, d, _ = haus_.ort(.48,-2.,0.)
streifen(kies,Linie([(7.,-73.8),(8.4,-73.6),(9.8,-73.),(11.6,-72.9),(14.6,-73.6),(18.,-74.4)]).weg(0.,None,.5),-.55,.55,'Kies',TERRASSE+.02)
kies.face([(x-.4,-72.5,TERRASSE+.026),(x+.4,-72.45,TERRASSE+.026),(x+.38,-70.05,TERRASSE+.026),(x-.42,-70.1,TERRASSE+.026)],'Kies')
kies.draw('Gravel',0,0,0)
for x,d,g,m in ((13.4,-70.9,3,'Tuch grün'),(8.4,-71.2,2,'Tuch gelb')):
    tisch(p,x,d,TERRASSE,.3,g,.46)
    schirm(p,x,d,TERRASSE+.2,m,.62,.72)
laterne(p,8.95,-72.1,TERRASSE,1.15,22.)
laterne(p,12.4,-74.4,TERRASSE,1.15,0.)
steht(p,11.4,-72.7,TERRASSE,'d98a70',.5)
steht(p,11.78,-72.6,TERRASSE,'f1e6d2',.33)
p.draw('Villa',0,0,0)
for d0,d1 in ((-61.4,-72.9),(-74.7,-88.)):
    hecke([(7.25,d0),(7.25,d1)],TERRASSE,.3,.42)
for x,d,r_,b in ((7.95,-66.,.42,(ROSÉ,LILA)),(8.05,-67.4,.36,(WEISS,ROSÉ)),(8.7,-69.9,.32,(LILA,)),(10.25,-70.3,.26,(ROT,)),(11.9,-70.,.3,(ROSA,ROT)),(12.6,-69.3,.34,(LILA,ROSÉ)),(13.2,-66.4,.44,(WEISS,)),(9.3,-64.3,.4,None),(11.2,-64.,.44,(ROSÉ,)),(12.9,-64.,.4,None),(8.2,-63.6,.36,None),
                (8.6,-75.2,.34,(ROT,WEISS)),(9.7,-75.4,.3,(GELB,WEISS)),(10.8,-75.3,.34,(ROSA,))):
    strauch(x,d,TERRASSE,r_,None,6,b)
baum(13.9,-64.6,TERRASSE,3.1,BUCHE,1.1,60,11,.68,.3)
baum(12.4,-78.6,TERRASSE,4.3,KASTANIE,1.15,110,12,.6,.3)
baum(-15.2,-63.6,TERRASSE,2.9,LINDE,1.1,56,11,.7,.3)
baum(-13.7,-79.,TERRASSE,4.3,LINDE,1.12,104,12,.6,.3)
zypresse(8.1,-62.,TERRASSE,2.1)
gepflanzt('Villengarten')
p = city_parts()                                    # an arbour with climbing roses at the left
for i in range(6):
    u = -13.9+.82*i
    for v in (-70.2,-68.9):
        p.vertical(u,v,TERRASSE-.05,TERRASSE+1.12,.045,'Werkstein',n=6)
    p.block(u,-69.55,TERRASSE+1.2,.06,1.75,.07,'Holz')
for v in (-70.2,-68.9):
    p.block(-11.85,v,TERRASSE+1.13,4.6,.07,.07,'Holz')
bank(p,-12.6,-69.1,TERRASSE,0.,2,.48)
bank(p,-11.,-69.1,TERRASSE,0.,0)
bank(p,9.5,-77.6,TERRASSE,pi,1,.48)
bank(p,-10.3,-79.4,TERRASSE,.6,0)
for x,d,k in ((9.5,-79.6,1.2),(-11.3,-77.6,1.1)):  # stone vases in the round beds
    rings(Teil(p,x,d,TERRASSE),[rekt(a,a,z) for a,z in ((.16,-.05),(.16,.08),(.12,.12),(.1,.42),(.15,.46),(.15,.5))],'Bildstein')
    vase(p,x,d,TERRASSE+.5,k,(LACHS,WEISS,ROSA))
p.draw('Laube',0,0,0)
for i in range(230):
    u, v = ROSEN.uniform(-14.2,-9.5), ROSEN.choice((-70.2,-68.9))+ROSEN.uniform(-.14,.14)
    i_ = round((u+13.9)/.82)
    oben = ROSEN.random() < .62
    x, z = (u,TERRASSE+1.16+ROSEN.uniform(0.,.16)) if oben else (-13.9+.82*min(5,max(0,i_))+ROSEN.uniform(-.1,.1),TERRASSE+ROSEN.uniform(.05,1.15))
    q = xyz(x,v,z)
    for _ in range(3):
        a, k = ROSEN.uniform(0.,tau), ROSEN.uniform(.07,.12)
        g, f = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k*.6+auf*k*.7
        q_ = q+xyz(ROSEN.uniform(-.1,.1),ROSEN.uniform(-.08,.08),0)+auf*ROSEN.uniform(-.05,.05)
        laub.face([q_-g,q_-f,q_+g,q_+f],ROSEN.choice(LINDE))
    if i%2:
        blume(x+ROSEN.uniform(-.1,.1),v-.1,z+.03,ROSEN.choice((ROSÉ,ROSA,WEISS)),.085)
p = city_parts()                                    # a small greenhouse
q = Teil(p,-11.35,-73.6,TERRASSE,.06)
rings(q,[rekt(1.25,.7,-.05),rekt(1.25,.7,.22)],'Gartenmauer')
rings(q,[rekt(1.21,.66,.22),rekt(1.21,.66,.72)],'Glashaus',caps=False)
for s in (-1,1):
    q.face([(s*1.21,-.66*s,.72),(s*1.21,.66*s,.72),(s*1.21,0.,1.12)],'Glashaus')
    q.face([(-1.26*s,s*.7,.7),(-1.26*s,0.,1.14),(1.26*s,0.,1.14),(1.26*s,s*.7,.7)][::-1],'Glashaus')
for i in range(8):
    u = -1.21+2.42*i/7
    for s in (-1,1):
        q.block(u,s*.665,.47,.035,.03,.5,'Lack weiß')
        q.tube((u,s*.71,.71),(u,0.,1.15),.018,'Lack weiß',n=4)
for z,v in ((.72,.68),(.24,.68)):
    for s in (-1,1):
        q.block(0.,s*v,z,2.5,.04,.045,'Lack weiß')
q.block(0.,0.,1.15,2.56,.05,.05,'Lack weiß')
for s in (-1,1):
    for v in (-.66,-.22,.22,.66):
        q.block(s*1.22,v,.47+.2*(1-abs(v)/.66),.03,.035,.5+.4*(1-abs(v)/.66),'Lack weiß')
p.draw('Gewächshaus',0,0,0)
for i in range(9):
    strauch(-12.45+.28*i,-74.72,TERRASSE,leben_.uniform(.13,.19),LINDE,4,((ROT,),(ROSÉ,WEISS),(GELB,))[i%3])
for x,d,r,f in ((9.5,-79.6,.66,(ROSA,WEISS)),(-11.3,-77.6,.62,(ROT,ROSA)),(-10.4,-81.8,.5,(GELB,WEISS)),(-14.6,-75.9,.42,(LILA,ROSÉ))):       # round beds in the lawn
    n = round(7*r/.5)
    for k in range(n+1):
        a, w = 2.4*k, r*sqrt(k/(n+1))
        rose(x+w*cos(a),d+w*sin(a),TERRASSE,.23,f[k%2],10,26)
baum(-10.9,-85.4,TERRASSE,2.4,KIRSCHE,1.1,44,10)
hecke([(-9.3,-64.9),(-9.3,-88.)],TERRASSE,.3,.42)
hecke([(-14.6,-66.6),(-9.7,-66.6)],TERRASSE,.26,.36)
gepflanzt('Laube')

# --- Meadow, paths and the landing stage ------------------------------------------------------------------------------
leben = Random(7)
WEGE = [(NAH.weg(NAH.quer(14.4),NAH.quer(-8.4),.6),1.45,2.05),
        (Linie([(0.,-59.05),(-.3,-57.),(-1.2,-54.2),(-2.5,-51.9),(-1.4,-48.4),(-.5,-44.4),(-.4,-40.6),(-.95,-38.2),(-1.72,-36.45)]).weg(0.,None,.5),-.3,.3),
        (Linie([(-2.4,-51.6),(-3.7,-53.4),(-6.2,-55.9),(-9.4,-57.7),(-13.6,-58.5),(-18.,-58.2)]).weg(0.,None,.5),-.3,.3),
        (Linie([(.2,-58.6),(3.,-57.9),(6.4,-55.7),(8.5,-52.9),(9.32,-51.35)]).weg(0.,None,.5),-.26,.26)]
wege = city_parts()
for (w,o0,o1),hoch in zip(WEGE,(.03,.044,.058,.058)):          # where two of them meet one lies on the other
    streifen(wege,w,o0,o1,'Kies',lambda x,d: float(ufer(x,d))+hoch,.09)
wege.draw('Gravel',0,0,0)
p = city_parts()
wiese = lambda x, d: float(ufer(x,d))
for x,d,a,n,m in ((2.3,-46.6,.3,3,'Tuch rot'),(4.7,-49.2,-.4,4,'Tuch blau'),(1.3,-52.9,.8,2,'Tuch gelb'),(6.7,-52.6,.2,3,'Tuch grün'),(4.,-55.4,-.2,4,'Tuch rot'),(9.4,-57.2,.5,2,'Tuch blau'),(1.7,-49.6,-.7,2,'Tuch grün'),(3.6,-43.9,-.6,2,'Tuch gelb'),(7.9,-50.,.9,2,'Tuch rot')):
    picknick(p,x,d,wiese(x,d),a,n,m)
for x,d,a,m in ((3.4,-46.1,.4,'Lack rot'),(5.9,-49.,2.4,'Lack blau'),(2.7,-55.2,1.,'Lack grün')):
    rad(p,x,d,wiese(x,d),a,m)
for x,o,k,m in ((4.6,1.75,0.,'Lack rot'),(-1.6,1.75,pi,'Lack blau'),(10.6,1.75,0.,'Lack grün')):
    x, d, a = NAH.bei(NAH.quer(x),o)
    rad(p,x,d,wiese(x,d)+.03,a+k,m,wurf.choice(KLEIDER))
for x,g in ((7.6,2),(1.6,1),(-4.,2),(11.8,1)):
    x, d, a = NAH.bei(NAH.quer(x),2.35)
    bank(p,x,d,wiese(x,d),a+pi,g)
for x,w in ((9.2,20.),(5.9,0.),(-.4,20.),(-5.6,0.),(12.9,0.)):
    x, d, _ = NAH.bei(NAH.quer(x),1.32)
    laterne(p,x,d,.02,1.05,w)
for x,d,w in ((-1.75,-49.2,18.),(.45,-56.,0.),(-7.,-57.2,0.),(5.2,-57.2,0.)):
    laterne(p,x,d,wiese(x,d),1.05,w)
STEG = NAH.quer(1.9)                                # the landing stage of the boat hire
x, d, a = NAH.bei(STEG,0.)
q = Teil(p,x,d,0.,a)
for i in range(18):
    q.block(0.,1.35-.2*i,-.38+.022*max(0,8-i),1.05,.17,.05,'Holz')
for s in (-.46,.46):
    for v in (.6,-.6,-1.9):
        q.vertical(s,v,-1.3,-.12,.045,'Holz',n=6)
q.block(1.9,-1.55,-.38,2.9,.62,.05,'Holz')
q.block(-1.9,-1.55,-.38,2.9,.62,.05,'Holz')
for u in (-3.2,-2.,2.,3.2):
    q.vertical(u,-1.9,-1.3,-.1,.045,'Holz',n=6)
steht(q,.1,-1.1,-.35,'39506a',.42)
steht(q,.42,-1.5,-.35,'f1e6d2',.4)
bude = Teil(p,*NAH.bei(STEG-1.7,2.95)[:2],.03,a+pi) # the cabin where the tickets are sold
rings(bude,[rekt(.55,.38,0.),rekt(.55,.38,.62)],'Lack blau',caps=False)
for i in range(6):
    tafel(bude,-.5+.18*i,-.41+.18*i,.02,.6,-.388,'Lack weiß')
tafel(bude,-.36,.12,.28,.52,-.396,'Schaufenster')
bude.block(-.12,-.45,.25,.62,.18,.03,'Holz')
sattel(bude,.9,1.24,.62,.3,'Biber rot','Lack weiß',.1,pi/2)
p.draw('Wiese',0,0,0)
for x,o,h,t in ((-2.2,2.75,1.55,LINDE),(-4.4,2.45,1.35,BUCHE),(-7.2,3.6,1.75,LINDE),(-9.,5.2,1.6,KASTANIE),(-.2,3.2,1.2,LINDE)):
    x, d, _ = NAH.bei(NAH.quer(x),o)
    baum(x,d,.02,h,t,1.05,34,9)
for x,d,h,t in ((8.6,-58.7,1.5,KIRSCHE),(10.7,-58.3,1.35,LINDE),(12.6,-58.9,1.7,KIRSCHE),(6.6,-59.,1.25,LINDE),(-3.6,-58.5,1.5,LINDE),(-6.6,-59.2,1.7,BUCHE),(-10.4,-59.6,1.6,LINDE)):
    baum(x,d,wiese(x,d),h,t,1.05,32,9)
for i in range(60):                                 # bushes along the shore and round the foot of the spur
    x, d, _ = NAH.bei(leben.uniform(NAH.quer(14.),NAH.quer(-9.)),leben.uniform(.5,1.15))
    if abs(NAH.nah(x,d)[1]-STEG) > 1.1:
        strauch(x,d,-.35,leben.uniform(.14,.3),leben.choice((LINDE,WALD,KASTANIE)),4)
for i in range(420):                                # flowers in the grass
    x, d = leben.uniform(-2.6,14.), leben.uniform(-60.,-42.)
    if NAH.nah(x,d)[0] > 2.5 and float(wein(x,d)) > 15.2:
        blume(x,d,wiese(x,d)-.01,leben.choice((WEISS,WEISS,GELB,ROSÉ,LILA)),.05)
gepflanzt('Wiese')


# --- The old town -----------------------------------------------------------------------------------------------------
group('12  •  Altstadt')
STOCK = .42                                         # the height of a storey
FARBEN = ('Putz creme','Putz ocker','Putz weiß','Putz rosé','Putz sand','Putz creme','Putz gelb','Putz grau','Putz lachs','Putz grün','Putz creme','Putz weiß','Putz blau','Putz sand')
DÄCHER = ('Biber rot','Biber braun','Biber dunkel','Biber alt','Biber braun','Biber rot')
LÄDEN = ('4f6b58','7b8f86','8a4f3f','5f6f7c','a08a6c')
plan, bauten, häuser = Plots(), [], Random(1196)
mauerwerk('Kirchenstein','c08873','9c5f4b','fff2ea','c9a294')
anstrahlen('Kirchenstein',.2,5.,.9)


def fassade(f, w, y, n, g, ab, laden, läden, achse, fein):
    """Windows in rows, some with shutters, over a ground floor with shops. ab is the first storey that can be seen."""
    m = max(2,round((w-.12)/achse))
    t = (w-.14)/m
    b, hoch = min(.17,.42*t), g*.56
    for k in range(max(1,ab),n):
        for i in range(m):
            u, z = (i-(m-1)/2)*t, k*g+.1+.16*g
            fenster(f,u,y,z,b,hoch if k < n-1 or n < 4 else .78*hoch,'Werkstein' if fein else 'Putz weiß',fein)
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
            fenster(f,u,y,.26*g,b,hoch,'Werkstein',fein)
        if i == tür:
            arch(f,u,y-.02,0.,.42*t,.7*g,.2*t,'Holz',6)
    if laden and häuser.random() < .5:              # an awning
        u0, u1, m_ = -w/2+.12, w/2-.12, häuser.choice(('Tuch rot','Tuch gelb','Tuch grün','Tuch weiß'))
        f.face([(u0,y-.26,.8*g),(u1,y-.26,.8*g),(u1,y-.02,.98*g),(u0,y-.02,.98*g)],m_)
        f.face([(u0,y-.02,.96*g),(u1,y-.02,.96*g),(u1,y-.26,.78*g),(u0,y-.26,.78*g)],m_)


def gaube(q, u, v, z, m, dach, dreh=0., b=.24):
    """A dormer whose front stands at v and looks towards -v of its own axes."""
    f = Teil(q,u,v,z,dreh)
    f.face([(-b/2,0,0),(b/2,0,0),(b/2,0,.24),(0,0,.36),(-b/2,0,.24)],m)
    tafel(f,-b/2+.05,b/2-.05,.05,.22,-.012,'Fensterlicht' if häuser.random() < .3 else 'smoke')
    for s in (-1,1):
        e = [(s*b/2,0,0.),(s*b/2,.34,.3),(s*b/2,0,.24)]
        f.face(e if s > 0 else e[::-1],m)
        e = [(s*(b/2+.035),-.04,.215),(0,-.04,.385),(0,.42,.385),(s*(b/2+.035),.36,.215)]
        f.face(e[::-1] if s > 0 else e,dach)


def haus(p, x, d, z, dreh, w, l, n, putz, form='traufe', ab=0, seite=True, laden=True, fein=1, g=STOCK, dach=None, steil=1.):
    """A town house under a steep tiled roof."""
    q = Teil(p,x,d,z,dreh)
    a, b, h = w/2, l/2, n*g+.1
    dach, läden = dach or häuser.choice(DÄCHER), häuser.choice(LÄDEN) if häuser.random() < .5 and fein else None
    rings(q,[rekt(a,b,-.6),rekt(a,b,h)],putz,caps=False)
    rings(q,[rekt(a+.008,b+.008,-.6),rekt(a+.008,b+.008,.13)],'Werkstein',caps=False)
    rings(q,[rekt(a+.008,b+.008,h-.07),rekt(a+.045,b+.045,h-.01)],'Werkstein',caps=False)
    fassade(q,w,-b,n,g,ab,laden,läden,.42,fein)
    if seite:                                       # the side towards the setting sun
        fassade(Teil(q,0.,0.,0.,pi/2),l,-a,n,g,max(1,ab),False,None,.52,fein)
    if form == 'giebel':                            # a gable to the street
        k = .66*w*steil
        sattel(q,w,l,h,k,dach,putz,.07)
        for i in range(2 if w > 1.5 else 1):
            fenster(q,(i-.5)*.42 if w > 1.5 else 0.,-b,h+.12,.15,.22,'Werkstein',fein)
        fenster(q,0.,-b,h+.52*k,.12,.17,'Werkstein',fein)
        if häuser.random() < .6:
            gaube(q,a*.62,-.1*l,h+.34*k,putz,dach,pi/2)
    elif form == 'mansard':
        k = .5*l
        rings(q,[rekt(a+.07,b+.07,h-.02),rekt(a+.07,b+.07,h),rekt(a-.2,b-.22,h+.55),rekt(max(.03,a-.75*b),.03,h+.55+.28*l)],dach)
        for i in range(max(2,round(w/.62))):
            u = ((i+.5)/max(2,round(w/.62))-.5)*(w-.3)
            q.block(u,-b+.06,h+.28,.2,.14,.32,'Werkstein')
            tafel(q,u-.062,u+.062,h+.16,h+.4,-b-.016,'Fensterlicht' if häuser.random() < .35 else 'smoke')
            q.block(u,-b+.05,h+.455,.26,.2,.035,dach)
    elif form == 'walm':
        walm(q,w,l,h-.01,.56*l*steil,dach,.09,steil=.8)
        if w > 1.8:
            gaube(q,0.,-b+.16,h+.12,putz,dach)
    else:                                           # the ridge runs along the street
        k = .62*l*steil
        sattel(q,l,w,h,k,dach,putz,.07,pi/2)
        m = häuser.choice((0,1,2,2,3)) if w > 1.5 else häuser.choice((0,1))
        for i in range(m):
            gaube(q,((i+.5)/m-.5)*(w-.3),-b*(.72 if k > .9 else .6),h+.28*k,putz,dach)
        if seite:
            f = Teil(q,0.,0.,0.,pi/2)
            fenster(f,0.,-a,h+.14,.15,.24,'Werkstein',fein)
    for i in range(1+(w > 1.9)):
        u, v = häuser.uniform(-.62,.62)*a, häuser.uniform(.05,.4)*b
        q.block(u,v,h+.5*l,.2,.16,.62,'Schornstein')
        q.block(u,v,h+.5*l+.32,.25,.21,.04,'Werkstein')
    return q


def heiliggeist(x, d, dreh):
    """The Church of the Holy Spirit: a high hall and its choir under steep roofs, a square tower with an eight-sided storey and a baroque cap."""
    p = city_parts()
    q = Teil(p,x,d,float(boden(x,d)),dreh)
    s = 'Kirchenstein'
    rings(q,[rekt(1.25,.9,-.5),rekt(1.25,.9,1.65)],s,caps=False)
    rings(q,[rekt(1.3,.95,1.57),rekt(1.35,1.,1.65),rekt(1.35,1.,1.68)],'Werkstein')
    rings(q,[rekt(1.33,.98,1.67),rekt(1.12,.62,2.5),rekt(.72,.03,3.02)],'Biber braun')
    lathe(q,-1.95,0.,[(-.5,.74),(1.5,.74)],s,8,pi/8,caps=False)
    q.block(-1.6,0.,.5,.8,1.37,2.,s)
    lathe(q,-1.95,0.,[(1.44,.79),(1.52,.82)],'Werkstein',8,pi/8)
    rings(q,[[(-1.95+.86*cos(pi/8+i*pi/4),.86*sin(pi/8+i*pi/4),1.5) for i in range(8)],[(-1.95+.62*cos(pi/8+i*pi/4),.62*sin(pi/8+i*pi/4),2.1) for i in range(8)],[(-1.95+.05*cos(pi/8+i*pi/4),.05*sin(pi/8+i*pi/4),2.72) for i in range(8)]],'Biber braun')
    sattel(q,1.34,1.3,1.52,1.18,'Biber braun',None,.05,pi/2,u=-1.5)
    for k in range(8):                              # buttresses and windows of the choir
        f = Teil(q,-1.95,0.,0.,k*pi/4-pi/2)
        if k%8 in (6,7,0,1,2,3):
            arch(f,0.,-.698,.35,.3,1.,.3,'Werkstein',8)
            arch(f,0.,-.708,.4,.22,.9,.25,'Fensterlicht' if k%2 else 'smoke',8)
        g = Teil(q,-1.95,0.,0.,k*pi/4+pi/8)
        g.block(0.,-.8,.45,.1,.16,1.8,s)
    for t in (1,-1):                                # the long sides of the hall
        f = Teil(q,0.,0.,0.,0. if t > 0 else pi)
        for i in range(4):
            u = (i-1.5)*.62
            arch(f,u,-.914,.42,.36,1.02,.34,'Werkstein',8)
            arch(f,u,-.924,.47,.27,.92,.28,('smoke','Fensterlicht')[i%2],8)
            tafel(f,u-.01,u+.01,.47,1.3,-.931,'Werkstein')
            f.block(u-.31,-.97,.45,.1,.16,1.9,s)
            for z,v,b in ((1.95,-.86,.17),(2.62,-.5,.13)):      # two rows of dormers in the great roof
                f.block(u+.05,v+.06,z,b,.2,b*1.15,'Werkstein')
                tafel(f,u+.05-.3*b,u+.05+.3*b,z-.3*b,z+.35*b,v-.045,'Schatten')
                f.block(u+.05,v+.04,z+.62*b,b*1.35,.26,.03,'Biber braun')
    t = Teil(q,1.6,0.)                              # the tower at the western end
    rings(t,[rekt(.46,.46,-.5),rekt(.43,.43,3.15)],s,caps=False)
    for z in (1.1,2.1,3.08):
        rings(t,[rekt(.46,.46,z),rekt(.5,.5,z+.05),rekt(.5,.5,z+.08)],'Werkstein')
    for f,b,aus,k in seiten(t,.88,.88):
        arch(f,0.,-aus-.012,1.3,.2,.56,.18,'Werkstein',7)
        arch(f,0.,-aus-.02,1.34,.13,.48,.13,'smoke',7)
        arch(f,0.,-aus-.012,2.34,.3,.6,.2,'Werkstein',7)
        arch(f,0.,-aus-.02,2.38,.21,.52,.15,'Schatten',7)
        for u in (-.4,.4):
            f.block(u,-aus-.02,1.2,.1,.09,3.2,s)
    lathe(t,0,0,[(3.14,.42),(3.92,.4)],s,8,pi/8)
    for z in (3.86,):
        lathe(t,0,0,[(z,.43),(z+.05,.48),(z+.09,.48)],'Werkstein',8,pi/8)
    for k in range(8):
        f = Teil(t,0,0,0.,k*pi/4)
        arch(f,0.,-.385,3.28,.18,.48,.11,'Schatten',6)
        if k%2 == 0:
            f.vertical(0.,-.392,3.5,3.505,.002,'Gold',n=6)
    for k in (0,1,2,3):                             # the four clock faces
        f = Teil(t,0,0,0.,k*pi/2)
        f.tube((0.,-.5,2.98),(0.,-.52,2.98),.13,'Putz weiß',n=14)
        f.block(0.,-.526,3.02,.014,.006,.09,'Dunkel')
        f.block(.03,-.526,2.98,.07,.006,.014,'Dunkel')
    lathe(t,0,0,[(3.95,.48),(4.05,.46),(4.2,.4),(4.34,.27),(4.42,.21),(4.5,.2)],'Schiefer',8,pi/8)
    lathe(t,0,0,[(4.5,.15),(4.84,.15)],'Werkstein',8,pi/8)
    for k in range(8):
        arch(Teil(t,0,0,0.,k*pi/4),0.,-.146,4.55,.075,.24,.037,'Schatten',4)
    lathe(t,0,0,[(4.84,.22),(4.92,.21),(5.03,.13),(5.1,.09),(5.2,.1),(5.27,.07),(5.4,.02),(5.72,.008)],'Schiefer',8,pi/8)
    t.vertical(0,0,5.66,5.75,.035,'Gold',n=7)
    p.draw('Heiliggeistkirche',0,0,0)
    plan.reserve(x-.2,d,5.2,2.7,dreh,fixed=True)


def rathaus(x, d, dreh):
    """The town hall at the market: a sandstone front of three storeys, a mansard roof and a bell turret."""
    p = city_parts()
    q = haus(p,x,d,float(boden(x,d)),dreh,2.5,1.7,3,'Putz gelb','mansard',1,True,False,g=.5,dach='Biber dunkel')
    f = Teil(q,0.,-.85)
    ziergiebel(f,0.,-.05,1.6,.9,.72,'Putz gelb')
    lathe(q,0,0,[(2.4,.2),(2.95,.19),(2.97,.25),(3.03,.24),(3.16,.15),(3.3,.05),(3.62,.01)],'Schiefer',8)
    for k in range(8):
        arch(Teil(q,0,0,0.,k*pi/4),0.,-.186,2.62,.09,.26,.045,'Fensterlicht',4)
    p.draw('Rathaus',0,0,0)
    plan.reserve(x,d,2.7,1.9,dreh,fixed=True)


def jesuitenkirche(x, d, dreh):
    """The Jesuit church: a broad baroque hall with its front to the north and a later tower."""
    p = city_parts()
    q = Teil(p,x,d,float(boden(x,d)),dreh)
    rings(q,[rekt(1.05,2.,-.5),rekt(1.05,2.,2.2)],'Putz creme',caps=False)
    rings(q,[rekt(1.1,2.05,2.1),rekt(1.16,2.11,2.2)],'Werkstein')
    rings(q,[rekt(1.14,2.09,2.2),rekt(.72,1.7,2.95),rekt(.03,1.1,3.4)],'Biber rot')
    f = Teil(q,0.,-2.)
    polygon(f,[(-1.1,0.),(1.1,0.),(1.1,2.15),(.72,2.2),(.62,2.75),(.4,2.85),(.34,3.2),(0.,3.45),(-.34,3.2),(-.4,2.85),(-.62,2.75),(-.72,2.2),(-1.1,2.15)],-.12,.12,'Kirchenstein')
    for u in (-.95,-.42,.42,.95):
        f.block(u,-.15,1.08,.14,.08,2.1,'Werkstein')
    f.block(0.,-.16,2.18,2.3,.12,.08,'Werkstein')
    arch(f,0.,-.135,0.,.5,1.05,.25,'Holz',8)
    arch(f,0.,-.135,1.35,.4,.7,.2,'Fensterlicht',8)
    for u in (-.68,.68):
        arch(f,u,-.135,1.2,.24,.6,.12,'smoke',7)
        arch(f,u,-.135,.3,.24,.5,.12,'smoke',7)
    for t in (-1,1):
        g = Teil(q,0.,0.,0.,t*pi/2)
        for i in range(5):
            arch(g,(i-2)*.76,-1.064,.7,.34,1.1,.17,('smoke','cool')[i%2],7)
    t = Teil(q,-1.35,1.5)
    rings(t,[rekt(.42,.42,-.5),rekt(.4,.4,3.7)],'Kirchenstein',caps=False)
    for z in (1.3,2.6,3.62):
        rings(t,[rekt(.43,.43,z),rekt(.47,.47,z+.05),rekt(.47,.47,z+.08)],'Werkstein')
    for g,b,aus,k in seiten(t,.82,.82):
        arch(g,0.,-aus-.015,2.8,.24,.62,.12,'Schatten',6)
    lathe(t,0,0,[(3.7,.5),(3.84,.46),(4.02,.34),(4.14,.2),(4.2,.17),(4.5,.16),(4.52,.23),(4.66,.17),(4.8,.07),(5.3,.008)],'Schiefer',8,pi/8)
    p.draw('Jesuitenkirche',0,0,0)
    plan.reserve(x,d,3.2,4.6,dreh,fixed=True)


def marstall(s, o):
    """The old arsenal on the river: a long low range between round corner towers."""
    x, d, a = FERN.bei(s,o)
    p = city_parts()
    q = Teil(p,x,d,float(boden(x,d)),a+pi)
    rings(q,[rekt(3.3,.75,-.6),rekt(3.3,.75,1.15)],'Kirchenstein',caps=False)
    sattel(q,1.5,6.6,1.15,1.05,'Biber braun','Kirchenstein',.06,pi/2)
    for i in range(12):
        u = (i-5.5)*.5
        arch(q,u,-.764,.62,.2,.36,.1,'Werkstein',5)
        arch(q,u,-.772,.64,.14,.3,.07,'Fensterlicht' if i%3 == 0 else 'smoke',5)
        tafel(q,u-.05,u+.05,.2,.32,-.765,'Schatten')
    for i in range(5):
        gaube(q,(i-2)*1.15,-.42,1.6,'Werkstein','Biber braun')
    for u in (-3.4,3.4):
        lathe(q,u,-.66,[(-.7,.66),(.1,.58),(1.62,.55)],'Kirchenstein',16,caps=False)
        lathe(q,u,-.66,[(1.54,.58),(1.62,.62)],'Werkstein',16)
        lathe(q,u,-.66,[(1.6,.66),(2.5,.02)],'Biber braun',16)
        for a_ in (-.8,0.,.8):
            tafel(Teil(q,u,-.66,0.,a_),-.05,.05,.95,1.25,-.562,'Schatten')
    p.draw('Marstall',0,0,0)
    plan.reserve(x,d,8.4,2.7,a+pi,fixed=True)


def karlstor(s, o):
    """The gate at the upstream end of the town, a triumphal arch between two round prisons."""
    x, d, a = FERN.bei(s,o)
    p = city_parts()
    q = Teil(p,x,d,float(boden(x,d)),a+pi/2+.5)
    for y,k in ((-.32,0.),(.32,pi)):
        f = Teil(q,0.,0.,0.,k)
        bogenwand(f,lambda u,t,w: (u,-.32+.32*t,w),-.62,.62,-.4,1.35,[(0.,.27,-.4,.62)],'Kirchenstein','Innenwand',ring=(.06,-.015,'Werkstein'))
        f.block(0.,-.33,1.32,1.3,.1,.07,'Werkstein')
    rings(q,[rekt(.5,.3,1.35),rekt(.5,.3,1.62)],'Kirchenstein')
    rings(q,[rekt(.56,.36,1.62),rekt(.56,.36,1.68)],'Werkstein')
    for u in (-.62,.62):
        lathe(q,u,0.,[(-.4,.3),(1.42,.28),(1.42,.33),(1.5,.33)],'Kirchenstein',14)
        lathe(q,u,0.,[(1.5,.31),(1.66,.24),(1.78,.03)],'Schiefer',14)
    p.draw('Karlstor',0,0,0)
    plan.reserve(x,d,1.8,1.6,a,fixed=True)


KIRCHE, RATHAUS = (6.3,-7.5), (2.75,-6.95)
heiliggeist(*KIRCHE,-.3)
rathaus(*RATHAUS,-.12)
jesuitenkirche(14.6,-7.6,-.2)
marstall(FERN.quer(18.2),-3.3)
karlstor(FERN.quer(-11.2),-2.5)
plan.reserve(SÜD[0]+1.1,SÜD[1]+.9,2.9,1.9,KURS+pi/2,fixed=True)
plan.reserve(5.2,-7.9,1.3,2.4,-.2,fixed=True)       # the market between the town hall and the church
plan.reserve(-2.9,-6.6,2.3,1.9,-.3,fixed=True)      # a square under the castle
plan.reserve(10.9,-9.6,2.2,2.4,-.5,fixed=True)      # the square of the university
GRENZE = lambda x: 3.8                              # the district on the plain begins here


def setzen(x, d, a, w, l, reihe, eng):
    """Remember a house where the ground is free and the hill has not begun."""
    if FUSS.nah(x+.3,d+l/2)[0] > -.1 or d > GRENZE(x) or not sicht(x,d,1.8) or not plan.fits(x,d,w-.02+eng,l+.06+eng,a):
        return False
    plan.reserve(x,d,w-.02,l+.06,a,fixed=True)
    n = häuser.choice((3,3,4,3,2)) if reihe == 0 else häuser.choice((3,3,2,4)) if d < -6. else häuser.choice((3,4,3,4))
    bauten.append((reihe,x,d,a,w,l,n))
    return True


for reihe in range(12):
    s, zahl, o = 0., 0, 2.35+.98+2.62*reihe
    while s < KAI-.4:
        w = häuser.choice((1.35,1.6,1.8,2.1,2.5))
        x, d, a = FERN.bei(s+w/2,-o)
        a += pi
        l = häuser.uniform(1.8,2.05)
        if not setzen(x,d,a+häuser.uniform(-.03,.03),w,l,reihe,0.):
            s += .3
            continue
        zahl += 1
        s += w+(.55 if zahl%4 == 0 else .02)
for o in np.arange(3.2,32.,.5):                     # smaller houses in what is left over
    for s in np.arange(.5,KAI-.4,.5):
        x, d, a = FERN.bei(float(s),-float(o))
        for w,l in ((1.9,1.7),(1.35,1.5)):
            if setzen(x,d,a+pi,w,l,3,.24):
                break
for s in np.arange(FERN.quer(-3.),KAI-.7,.25):      # the narrow end of the town between the river and the castle hill
    w = häuser.choice((1.25,1.45,1.7))
    x, d, a = FERN.bei(float(s)+w/2,-3.12)
    if FUSS.nah(x,d)[0] < .3 and plan.fits(x,d,w-.02,1.42,a+pi):
        plan.reserve(x,d,w-.02,1.42,a+pi,fixed=True)
        bauten.append((0,x,d,a+pi,w,1.4,häuser.choice((2,3,3,3))))
for reihe in range(12):
    p = city_parts()
    for r,x,d,a,w,l,n in bauten:
        if r == reihe:
            fein = 1
            form = häuser.choice(('traufe','traufe','traufe','giebel','giebel','mansard','walm') if w < 2.2 else ('traufe','traufe','mansard','walm'))
            haus(p,x,d,float(boden(x,d)),a,w,l,n,häuser.choice(FARBEN),form,0 if r == 0 else max(1,n-2),True,r == 0 and häuser.random() < .6,fein,steil=häuser.uniform(.9,1.08))
    if p.vs:
        p.draw(f'Altstadt • Zeile {reihe+1}',0,0,0)
gassen = []                                         # lamps in the lanes between the houses
for _ in range(3000):
    x, d = häuser.uniform(5.,24.), häuser.uniform(-26.,3.)
    if len(gassen) < 11 and FERN.nah(x,d)[0] < -4. and FUSS.nah(x,d)[0] < -.5 and bool(sicht(x,d,0.)) and plan.fits(x,d,.34,.34) and all(hypot(x-a,d-b) > 3.6 for a,b in gassen):
        gassen.append((x,d))
        lampen.append(((x,d,float(boden(x,d))+.8),13.))
lampen += [((KIRCHE[0]+3.05,KIRCHE[1]-1.9,1.7),20.,FLUT),((KIRCHE[0]+.3,KIRCHE[1]-1.75,.9),16.,FLUT)]

# --- Neuenheim at the near end of the bridge, and the valley up the river ---------------------------------------------
group('18  •  Neuenheim')
p = city_parts()
q = Teil(p,*NORD,0.,KURS+pi)                        # the ramp from the bridge down to the bank road
R0, R1 = 1.52, 5.7
fahr = lambda u: bahn(LANG/2)+PEGEL-(bahn(LANG/2)+PEGEL-.075)*float(weich((u-R0)/(R1-R0)))
halb = lambda u: BREIT+.42*max(0.,(u-R0)/(R1-R0))**2
us = np.linspace(R0,R1,10)
for a,b in zip(us,us[1:]):
    q.face([(a,-halb(a),fahr(a)),(b,-halb(b),fahr(b)),(b,halb(b),fahr(b)),(a,halb(a),fahr(a))],'Pflaster')
    for s in (-1,1):
        for o,k in ((.02,1),(-.09,-1)):             # the side walls with their parapet
            y0, y1 = s*(halb(a)+o), s*(halb(b)+o)
            fuß_ = -.3 if k > 0 else 0.
            w = [(a,y0,fuß_ if k > 0 else fahr(a)-.03),(b,y1,fuß_ if k > 0 else fahr(b)-.03),(b,y1,fahr(b)+.24),(a,y0,fahr(a)+.24)]
            q.face(w[::-s*k],'Brückenstein')
for s in (-1,1):
    balken(q,[(float(u),s*(halb(u)-.035),fahr(u)+.235) for u in us],.15,.05,'Werkstein')
    x, d, _ = q.ort(R1,s*halb(R1))
    p.block(x,d,.2,.24,.24,.7,'Werkstein')
    p.block(x,d,.57,.3,.3,.05,'Werkstein')
STRASSE = Linie([(-14.05,-27.2),(-15.3,-26.6),(-16.3,-24.9),(-17.3,-22.),(-19.1,-18.),(-21.3,-12.),(-23.1,-5.),(-23.6,4.),(-23.6,14.),(-24.7,25.),(-27.9,35.)])
streifen(p,STRASSE.weg(0.,None,.6),-.5,.5,'Asphalt',lambda x,d: float(links(x,d))+.055,.09)
streifen(p,STRASSE.weg(.8,None,.6),-.85,-.5,'Platten',lambda x,d: float(links(x,d))+.09,.12)
p.draw('Road bed',0,0,0)
p = city_parts()
for x,d,dreh,w,l,n,m,form in ((-18.75,-25.3,.5,2.,1.6,3,'Putz creme','walm'),(-20.1,-21.4,.75,1.7,1.5,3,'Putz rosé','giebel'),(-22.6,-16.6,.85,1.9,1.5,3,'Putz gelb','walm'),(-16.3,-28.4,.2,1.5,1.25,2,'Putz weiß','giebel')):
    haus(p,x,d,float(links(x,d))+.02,dreh,w,l,n,m,form,0,True,False,2,dach='Biber rot')
p.draw('Neuenheim',0,0,0)
for x,d,h,t in ((-15.,-24.6,1.5,LINDE),(-16.3,-22.6,1.7,KASTANIE),(-17.5,-19.9,1.5,LINDE),(-18.9,-16.7,1.7,LINDE),(-20.4,-24.2,1.9,BUCHE),(-17.4,-26.9,1.4,LINDE),(-20.6,-13.2,1.6,KASTANIE),(-21.9,-8.5,1.7,LINDE),(-22.3,-3.,1.6,LINDE),(-13.2,-28.6,1.2,LINDE)):
    baum(x,d,float(links(x,d)),h,t,1.1,30,8,.85)
for x,d,g in ((-14.4,-25.9,2),(-16.9,-23.6,2),(-18.6,-19.6,1),(-13.6,-26.2,3)):
    leute.append((x,d,float(links(x,d))+.03,g))
for i in range(150):                                # the slope of the vineyards and orchards up the valley
    x, d = leben.uniform(-34.,-22.), leben.uniform(-14.,58.)
    s = NAH.nah(x,d)[0]
    if s > 3.4 and STRASSE.nah(x,d)[0] > .9 and bool(sicht(x,d,1.5)):
        waldbaum(x,d,float(links(x,d)),leben.uniform(1.1,1.7),leben.choice((WALD,LINDE,KASTANIE)),1.1,9,3)
gepflanzt('Neuenheim')

# The bank on the other side: a road at the foot of the hill, a few villas, trees.
p = city_parts()
SCHLIERBACH = [float(s) for s in np.arange(KAI+3.4,FERN.lang-6.,3.1)]
for i,s in enumerate(SCHLIERBACH):
    s += leben.uniform(-.5,.5)
    x, d, a = FERN.bei(s,-2.75)
    if FUSS.nah(x,d)[0] < .5:
        haus(p,x,d,float(boden(x,d)),a+pi,leben.choice((1.2,1.4,1.6)),1.15,leben.choice((2,2,3)),leben.choice(('Putz creme','Putz weiß','Putz ocker','Putz rosé')),leben.choice(('walm','giebel','traufe')),0,True,False,1,dach=leben.choice(('Biber rot','Biber braun')))
p.draw('Schlierbach',0,0,0)
for i,s in enumerate(np.arange(KAI+1.2,FERN.lang-5.,.95)):
    x, d, a = FERN.bei(float(s)+leben.uniform(-.2,.2),-leben.uniform(1.75,2.1))
    if min(abs(float(s)-t) for t in SCHLIERBACH) > .95 or i%5 == 0:
        waldbaum(x,d,float(boden(x,d))-.03,leben.uniform(.75,1.15),leben.choice((LINDE,WALD,KASTANIE)),1.15,9,3)
gepflanzt('Schlierbach')

# --- The weir below the Karlstor --------------------------------------------------------------------------------------
WEHR = (-21.,2.6), (-15.,3.4)
p = city_parts()
l, a = hypot(WEHR[1][0]-WEHR[0][0],WEHR[1][1]-WEHR[0][1]), atan2(WEHR[1][1]-WEHR[0][1],WEHR[1][0]-WEHR[0][0])
q = Teil(p,*WEHR[0],0.,a)
for i in range(4):                                  # piers with the houses of the winches
    u = .1+(l-.2)*i/3
    rings(q,[[(u-.24,-.5,z),(u,-.82,z),(u+.24,-.5,z),(u+.24,.6,z),(u-.24,.6,z)] for z in (-1.7,.16)],'Kirchenstein')
    rings(q,[rekt(.27,.42,.1,u,.05),rekt(.27,.42,.74,u,.05)],'Kirchenstein',caps=False)
    for k in (-1,1):
        tafel(q,u+k*.1-.05,u+k*.1+.05,.36,.6,-.378,'Fensterlicht' if i%2 else 'smoke')
    rings(q,[rekt(.33,.48,.72,u,.05),rekt(.33,.48,.76,u,.05),rekt(.03,.1,1.12,u,.05)],'Biber braun')
q.block(l/2,.3,.3,l,.2,.07,'Stahl')                # the footbridge and the gates
for k in (-1,1):
    balken(q,[(0.,.3+k*.09,.46),(l,.3+k*.09,.46)],.02,.02,'Stahl')
for i in range(3):
    u = .1+(l-.2)*(i+.5)/3
    q.block(u,-.05,-.62,(l-.2)/3-.46,.08,.75,'Lack grün')
p.draw('Wehr',0,0,0)


# --- The woods on the slopes ------------------------------------------------------------------------------------------
group('25  •  Wald')


def wald(x0, x1, d0, d1, höhe, gilt, zahl, h0, h1, abstand=.45, n=5):
    """Trees at random places that gilt allows, no two crowns inside each other. gilt also gives their share of the full height."""
    x, d = (np.array([grün.uniform(a,b) for _ in range(zahl)]) for a,b in ((x0,x1),(d0,d1)))
    gut, z = np.asarray(gilt(x,d),float), höhe(x,d)
    raster = {}
    for a,b,c,ok in zip(x,d,z,gut):
        if ok <= 0.:
            continue
        h = grün.uniform(h0,h1)*ok
        i, j = int(a//1.2), int(b//1.2)
        if any(hypot(a-e,b-f) < abstand*(h+k)/2+.12 for p_ in (-1,0,1) for q_ in (-1,0,1) for e,f,k in raster.get((i+p_,j+q_),())):
            continue
        raster.setdefault((i,j),[]).append((a,b,h))
        fern = b > 12.
        waldbaum(float(a),float(b),float(c),h,grün.choice((WALD,WALD,BUCHE,BUCHE,LINDE,KASTANIE)),1.1,10 if fern else n,2 if fern else 3)


def bewaldet(x, d):
    """Where trees stand on the castle hill, and how tall: none in the castle, low ones under its walls."""
    s = FUSS.nah(x,d)[0]
    u, v = burg(x,d)
    innen = (u > -8.5)&(u < 8.9)&(v > -.5)&(v < 8.6)
    altan = (u > -4.6)&(u < 3.6)&(v > -3.)&(v < 0.)
    davor = (u > -7.)&(u < 8.4)&(v <= -.5)
    hoch = np.where(davor,np.clip((-v-.2)/2.6,.45,.8),1.)
    dahinter = (u > -6.2)&(u < 6.6)&(v > 13.5)&(d < 24.)       # nobody sees these behind the castle
    ok = (s > .45)&~innen&~altan&~dahinter&sicht(x,d,1.6)&(d < 66.)
    return np.where(ok,hoch,0.)


wald(-16.,17.,-6.,22.,berg,bewaldet,9000,1.25,1.95,.43,20)
wald(-44.,2.,22.,66.,berg,bewaldet,4000,1.25,1.8,.56,9)
wald(5.,18.,22.,50.,berg,bewaldet,1500,1.35,1.9,.68,7)       # seen past the castle on the last tab
gepflanzt('Wald')


# --- The country behind -----------------------------------------------------------------------------------------------
group('30  •  Odenwald und Rheinebene')
bd.hills('Rheinebene',[(-40,.1),(2,.1),(7,.16),(11,.3),(15,.22),(19,.42),(24,.3),(40,.2)],d=212.,foot=HORIZONT-.002,haze=.62,sky=.2,seed=4,detail=.6)
bd.hills('Hoher Odenwald',[(-40,2.6),(-27,3.),(-22.6,3.5),(-19.6,2.95),(-16.8,3.4),(-13.8,2.9),(-10.4,3.4),(-6,3.),(0,1.8),(6,.2),(40,-.3)],d=192.,foot=HORIZONT-.001,haze=.5,sky=.17,seed=5,detail=.55)
bd.hills('Ziegelhausen',[(-40,5.4),(-27,4.9),(-24.4,4.4),(-22.4,3.6),(-20.2,2.5),(-18.2,1.7),(-16.6,1.5),(-14.6,1.9),(-12,2.6),(-8.4,3.),(-5,2.8),(0,1.8),(5,.8),(40,-.3)],d=166.,foot=HORIZONT+.02,haze=.34,sky=.13,seed=6,detail=.58)
bd.hills('Schlierbach',[(-40,.6),(-27,.7),(-23,1.),(-20.6,1.1),(-18.6,1.2),(-17.,1.75),(-15.,2.6),(-12.8,3.25),(-10.2,3.75),(-7.4,3.9),(-4,3.4),(0,2.),(6,.6),(40,-.3)],d=150.,foot=HORIZONT+.022,haze=.22,sky=.09,seed=12,canopy=.1,detail=.58)
königstuhl = bd.hills('Königstuhl',[(-40,-.4),(-15.4,.2),(-12.6,.9),(-10,1.9),(-7.4,2.75),(-4.8,3.55),(-2.6,4.02),(-1.,4.1),(1.2,3.88),(3.4,3.2),(5.4,2.45),(7.4,1.55),(9.2,.8),(11.,.25),(13,0.),(40,-.4)],d=136.,foot=HORIZONT,haze=.17,sky=.07,seed=7,canopy=.1,detail=.76)
gaisberg = bd.hills('Gaisberg',[(-40,-.5),(-14,.2),(-11,1.),(-8,1.7),(-5,2.1),(-2,2.35),(1.,2.6),(3.6,2.45),(5.8,1.75),(7.4,1.),(9.2,.35),(11.4,0.),(40,-.5)],d=116.,foot=HORIZONT+.001,haze=.09,sky=.04,seed=9,canopy=.12,detail=.6)
ebene = bd.City('Weststadt und Rohrbach',621,near=6.,start=3.6,far=104.,top=HORIZONT,level=.33,turn=.38,shrink=.4,cell=(8.4,7.),storey=.42,pitch=.33,street=.42,haze=(.05,.5),paint=60.)
ebene.put(bd.church(3.7,spires=2,wall='sandstone',roof='8a5a48',cap='slate'),*ebene.spot(15.9,.468),.4,flood=.25)
ebene.put(bd.church(3.5,wall='sandstone',roof='8a5a48',cap='slate',head='needle'),*ebene.spot(20.,.462),-.3,flood=.2)
ebene.fill(kinds=lambda x,d: 'quarter' if d < 34. else grün.choice(('quarter','villas','villas','park')) if d < 60. else grün.choice(('villas','field','field','copse','village','estate')),
           where=lambda x,d: FUSS.nah(x,d)[0] < -1.4 and FERN.nah(x,d)[0] < -3. and x > 0.,roofs=('96584a','8a5645','a0664e','7a4b40','6f6560'),leafy=1.5,lamps=5,lit=.3,apron=.5)

p = city_parts()                                    # the funicular climbs to the top through its clearing
bahn_ = [(6.1,.52),(5.,.44),(3.9,.36),(2.8,.28),(1.8,.21),(.8,.14),(-.1,.07),(-.5,.03)]
P = [königstuhl.slope(u,t) for u,t in bahn_]
for (x,d,z),(X,D,Z) in zip(P,P[1:]):
    for b,h,m in ((.2,.05,'8f9c62'),(.05,.09,'b3ab90')):
        p.face([(x,d-.35-h,z+b/2+h),(X,D-.35-h,Z+b/2+h),(X,D-.35-h,Z-b/2+h),(x,d-.35-h,z-b/2+h)],m)
bd.put(p,'Bergbahn',0.,0.,0.,haze=.15,sky=.06,paint=True)
bd.put(bd.tv_tower(1.45,pod=.55,wide=.9),'Königstuhl • Fernmeldeturm',*königstuhl.crest(-1.7),haze=.2,paint=True)
bd.put(bd.tv_tower(1.05,lattice=True),'Königstuhl • Sendemast',*königstuhl.crest(.3),.3,haze=.2,paint=True)

# --- Boats and swans --------------------------------------------------------------------------------------------------
group('08  •  Boote')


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
    return x, d, a


def ausflugsschiff(p, x, d, a, L=3.7, W=1.):
    """The excursion boat: a flat white hull, a long glass saloon and benches on the roof."""
    fahrt(x,d,a,L,W,.72)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.3,.27,.42),'Lack weiß','Lack rot',heck=.86)
    form = lambda k, z: [(u*L,k*v*W,z) for u,v in ((-.3,-.41),(.2,-.41),(.31,-.28),(.355,0.),(.31,.28),(.2,.41),(-.3,.41))]
    rings(q,[form(1.,.2),form(1.,.32)],'Lack weiß',caps=False)
    rings(q,[form(.99,.32),form(.94,.56)],'Schaufenster')
    rings(q,[form(1.,.56),form(1.02,.59),form(1.,.62)],'Lack weiß')
    rings(q,[form(1.018,.269),form(1.018,.309)],'Lack blau',caps=False)
    for i in range(10):                             # posts between the panes
        u = (-.29+.056*i)*L
        for s in (-1,1):
            q.tube((u,s*.413*W,.32),(u,s*.392*W,.57),.017,'Lack blau' if i%2 else 'Lack weiß',n=5)
    for s in (-1,1):                                # the open upper deck
        zug(q,[(-.3*L,s*.38*W,.84),(.17*L,s*.38*W,.84)],.011,'Stahl',4)
        for i in range(9):
            q.vertical((-.3+.0588*i)*L,s*.38*W,.6,.84,.009,'Stahl',n=4)
    for i in range(6):
        u = (-.26+.062*i)*L
        for s in (-1,1):
            q.block(u,s*.19*W,.7,.07,.28*W,.03,'Lack holz')
            if (i*3+s)%4:
                sitzt(q,u,s*(.12+.11*(i%2))*W,.71,wurf.choice(KLEIDER),.36)
    q.block(.235*L,0,.72,.32,.36,.2,'Lack weiß')
    q.block(.235*L+.02,0,.76,.32,.38,.09,'smoke')
    # Sunset cruise. An awning over the aft benches with the two forward
    # rows left open to the view up the river.
    for s in (-1,1):
        for a in (-.302,-.062):
            q.vertical(a*L,s*.355*W,.611,1.146,.015,'Lack weiß',n=5)
        for i in range(6):
            a,b = (-.315+.044*i)*L,(-.271+.044*i)*L
            m = 'Tuch weiß' if i%2 else 'Lack rot'
            q.face([(a,0.,1.227),(b,0.,1.227),(b,s*.411*W,1.144),(a,s*.411*W,1.144)][::s],m)
            q.face([(a,s*.411*W,1.144),(b,s*.411*W,1.144),(b,s*.411*W,1.087),((a+b)/2,s*.411*W,1.056),(a,s*.411*W,1.087)][::s],m)
            q.vertical((a+b)/2,s*.397*W,1.01,1.064,.024,'Decklicht',n=6)
        q.vertical(.224*L,s*.194,.798,.861,.032,'Backbord' if s > 0 else 'Steuerbord',n=6)
        q.tube((-.41*L,s*.415,.225),(-.388*L,s*.433,.42),.055,'Lack blau',n=7)
        q.tube((.189*L,s*.484,.18),(.175*L,s*.481,.38),.055,'Lack blau',n=7)
    lampen.append((q.ort(-.17*L,0.,1.04),.66,'ffc16d'))
    for i in range(3):
        sitzt(q,(-.44+.035*i)*L,(-.2+.2*i)*W,.24,wurf.choice(KLEIDER),.38)
    q.vertical(-.495*L,0,.25,.75,.012,'Lack weiß',n=4)
    x, d, z = q.ort(-.495*L,0.,.76)
    tricolour('Fahne am Heck',x,d,z,.34,('2b2a2d','c5362a','efc452'),a+pi*.92)


def achter(p, x, d, a, L=4.2):
    """A rowing eight in the middle of its stroke, with its cox."""
    fahrt(x,d,a,L,.24,.42)
    q = Teil(p,x,d,PEGEL,a)
    n = 14
    b = lambda t: .125*(1-abs(2*t-1)**2.6)+.004
    ps = [(-L/2+L*i/n,b(i/n)) for i in range(n+1)]
    for (u,r),(v,s) in zip(ps,ps[1:]):
        for t in (-1,1):
            w = [(u,t*r*.6,-.05),(v,t*s*.6,-.05),(v,t*s,.075),(u,t*r,.075)]
            q.face(w if t < 0 else w[::-1],'Lack holz')
        q.face([(u,-r,.075),(v,-s,.075),(v,s,.075),(u,r,.075)],'Dunkel' if .16 < (u/L+.5) < .86 else 'Lack weiß')
    for i in range(8):                              # they face the stern and lean back together
        u, t = (.3-.0775*i)*L, 1 if i%2 else -1
        q.tube((u,0,.1),(u+.075,0,.28),.045,'Lack rot',.052,6)
        q.vertical(u+.085,0,.28,.38,.03,'Haut',.036,n=6)
        q.vertical(u+.088,0,.35,.4,.04,wurf.choice(HAAR),.024,n=6)
        q.tube((u+.02,0,.12),(u-.15,0,.12),.024,'Haut',n=4)
        q.tube((u+.05,t*.03,.25),(u-.07,t*.1,.2),.014,'Haut',n=4)
        q.tube((u-.07,t*.07,.2),(u+.09,t*.98,.045),.01,'Lack weiß',n=4)
        q.block(u+.1,t*1.03,.035,.075,.17,.018,'Lack rot')
    q.tube((-.365*L,0,.09),(-.365*L,0,.25),.045,'Tuch weiß',.05,6)
    q.vertical(-.365*L,0,.25,.35,.03,'Haut',.036,n=6)
    q.vertical(-.365*L,0,.33,.38,.042,'Tuch rot',.03,n=6)


def ruderboot(p, x, d, a, m, gäste=0, unterwegs=False):
    if unterwegs:
        fahrt(x,d,a,1.15,.4,.36)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,1.15,.42,(.17,.14,.2),m,'Lack weiß','Holz',.7,.09)
    for u in (-.3,.02,.28):
        q.block(u,0,.12,.1,.36,.025,'Lack holz')
    if gäste:
        sitzt(q,.02,0.,.12,wurf.choice(KLEIDER),.38)
        for s in (-1,1):
            q.tube((-.06,s*.12,.27),(.02,s*.66,.04),.011,'Holz',n=4)
            q.block(.03,s*.72,.03,.05,.13,.014,'Holz')
    if gäste > 1:
        sitzt(q,-.32,0.,.12,wurf.choice(KLEIDER),.38)


def frachter(p, x, d, a, L=6.6, W=1.12):
    """A river barge with sand in its hold."""
    fahrt(x,d,a,L,W,.6)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.24,.17,.3),'3c4c5c','Lack weiß','Lack grün',.88,.03)
    for s in (-1,1):
        q.block(-.02*L,s*.38*W,.23,.6*L,.04,.16,'Lack grün')
    for u in (-.32,.28):
        q.block(u*L,0.,.23,.04,.8*W,.16,'Lack grün')
    for i,(u,r) in enumerate(((-.235,.4),(-.09,.42),(.05,.41),(.19,.4))):
        rings(q,[[(u*L+k*r*1.15*cos(tau*j/12),k*r*.98*sin(tau*j/12),z) for j in range(12)] for k,z in ((1.,.16),(.62,.31),(.08,.4))],'Kies')
    q.block(-.395*L,0,.34,.62,.74,.34,'Lack weiß')
    q.block(-.385*L,0,.62,.4,.56,.26,'Lack weiß')
    q.block(-.385*L,0,.65,.42,.58,.12,'smoke')
    q.block(-.385*L,0,.77,.5,.66,.03,'Lack weiß')
    for s in (-1,1):
        for i in range(3):
            q.block(-.395*L-.2+.2*i,s*.372,.36,.1,.012,.1,'Fensterlicht')
    q.vertical(-.385*L,0,.78,1.12,.012,'Stahl',n=4)
    q.vertical(.42*L,0,.2,.62,.014,'Stahl',n=4)


def schwan(p, x, d, a, k=1.):
    q = Teil(p,x,d,PEGEL,a,k)
    for u0,u1,r0,r1,z0,z1 in ((-.15,-.07,.015,.07,.09,.06),(-.07,.05,.07,.075,.06,.055),(.05,.13,.075,.03,.055,.06)):
        q.tube((u0,0,z0),(u1,0,z1),r0,'Schwan',r1,8)
    zug(q,[(.1,0,.07),(.16,0,.13),(.14,0,.21),(.165,0,.255),(.2,0,.25)],.018,'Schwan',6)
    q.tube((.2,0,.25),(.245,0,.235),.012,'Tuch gelb',.004,5)


p = city_parts()
SCHIFF = 3.75,-18.75,radians(149.)
ausflugsschiff(p,*SCHIFF)
achter(p,-1.9,-24.9,radians(141.))
frachter(p,15.3,-38.2,radians(123.))
for x,d,a,m,g in ((8.6,-33.6,-.6,'Lack grün',2),(-12.4,-15.6,2.6,'Lack blau',2)):
    ruderboot(p,x,d,a,m,g,True)
x, d, a = NAH.bei(STEG,0.)
q = Teil(p,x,d,0.,a)
for i,(u,m) in enumerate(((-2.95,'Lack rot'),(-2.35,'Lack blau'),(-1.75,'Lack weiß'),(-1.15,'Lack grün'),(1.1,'Lack rot'),(1.7,'Lack weiß'),(2.3,'Lack blau'),(2.9,'Lack rot'))):
    x, d, _ = q.ort(u,-2.5)
    ruderboot(p,x,d,a-pi/2+leben.uniform(-.09,.09),m)
for x,o,k in ((4.9,-1.5,1.),(5.3,-1.9,1.),(4.4,-2.1,.95),(6.,-1.35,.9),(-2.6,-1.4,.95),(-3.1,-1.7,.9)):
    x, d, a = NAH.bei(NAH.quer(x),o)
    schwan(p,x,d,a+leben.uniform(-.7,.7),k)
p.draw('Boote',0,0,0)

# --- Along the quay ---------------------------------------------------------------------------------------------------
group('24  •  Neckarstaden')
LACKE = ('b23a33','ece9e2','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')
brückenkopf = FERN.nah(SÜD[0]+.6,SÜD[1]+.5)[1]
frei_ = lambda s, weit: abs(s-brückenkopf) > weit
p = city_parts()
for i,s in enumerate(np.arange(.8,KAI-.6,2.35)):    # lamps at the edge of the quay
    if frei_(float(s),1.3):
        x, d, _ = FERN.bei(float(s),-.42)
        laterne(p,x,d,float(boden(x,d)),.95,24. if i%2 else 0.)
for i,s in enumerate(np.arange(2.,KAI-1.,2.35)):
    if frei_(float(s),1.5):
        x, d, a = FERN.bei(float(s),-.55)
        bank(p,x,d,float(boden(x,d)),a,(0,2,1,0,2)[i%5])
for x,d,w in ((-3.4,-6.9,24.),(-1.9,-5.9,18.),(5.,-8.3,20.),(10.4,-9.3,22.),(11.5,-10.6,18.),(3.9,-9.9,22.)):
    laterne(p,x,d,float(boden(x,d)),1.,w)
for x,d,m,g in ((-3.8,-6.1,'Tuch rot',2),(-2.9,-6.,'Tuch gelb',3),(-3.3,-5.4,'Tuch rot',2),(10.2,-10.3,'Tuch grün',2),(11.,-10.1,'Tuch gelb',3)):
    z = float(boden(x,d))
    tisch(p,x,d,z,wurf.uniform(0.,1.),g)
    schirm(p,x,d,z+.2,m,.42,.5)
p.draw('Am Kai',0,0,0)
for i,s in enumerate(np.arange(1.4,KAI-1.,3.7)):
    if frei_(float(s),1.6) and leben.random() < .8:
        k = i%2
        x, d, a = FERN.bei(float(s)+leben.uniform(-.8,.8),-1.29 if k else -1.76)
        saloon('Auto',x,d,float(boden(x,d))+.03-tyre_offset(.8),.8,a+(pi if k else 0.),leben.choice(LACKE))
for s in np.arange(.6,KAI-.5,1.45):
    s = float(s)+leben.uniform(-.5,.5)
    if frei_(s,.9):
        x, d, _ = FERN.bei(s,-leben.uniform(.62,.9))
        leute.append((x,d,float(boden(x,d)),leben.choice((1,2,2,3))))
for s in np.arange(1.,KAI-.5,2.3):
    s = float(s)+leben.uniform(-.7,.7)
    if frei_(s,1.7):
        x, d, _ = FERN.bei(s,-2.17)
        leute.append((x,d,float(boden(x,d)),leben.choice((1,2))))
for x,d,g in ((3.9,-10.9,3),(4.6,-10.3,2),(3.2,-10.4,2),(5.1,-9.,2),(-2.6,-6.7,3),(-4.3,-7.,2),(10.9,-9.,3),(10.,-9.8,2),(6.9,-12.6,2),(-7.6,-6.1,2),(-9.4,-5.,2)):
    leute.append((x,d,float(boden(x,d)),g))
for x,d,h in ((-4.4,-6.3,1.25),(-2.1,-6.6,1.1),(-7.,-5.6,1.),(-8.8,-4.7,1.2),(11.6,-9.4,1.3),(10.3,-8.7,1.2),(4.75,-7.4,1.1),(2.2,-10.4,1.)):
    baum(x,d,float(boden(x,d)),h,leben.choice((LINDE,KASTANIE)),1.1,20,7,.95)
for i,s in enumerate(np.arange(FERN.quer(-3.6),KAI-.8,1.15)):       # a short avenue below the castle
    x, d, _ = FERN.bei(float(s),-.78)
    baum(x,d,float(boden(x,d)),.86+.1*(i%2),LINDE,1.05,16,6,1.,.36)
f = Teil(p,*BURG[:2],HOF,BURG[2])                   # old trees in the garden on the right-hand rampart of the castle
for u,v,h in ((7.35,3.3,1.45),(8.1,4.7,1.3),(6.5,5.,1.5),(7.6,6.3,1.6),(6.2,7.3,1.4),(8.2,7.7,1.5)):
    x, d, z = f.ort(u,v,0.)
    baum(x,d,z,h,leben.choice((LINDE,KASTANIE,BUCHE)),1.1,26,8,.8)
gepflanzt('Kai')
strollers('Spaziergänger • Schloss',5,[q for q in leute if q[2] > 3.],KLEIDER,.25)
strollers('Spaziergänger • Brücke',6,[q for q in leute if 1. < q[2] < 3.],KLEIDER,.3)
strollers('Spaziergänger',7,[q for q in leute if q[2] <= 1.],KLEIDER,.34)

# --- The river, drawn last because the boats leave their wakes on it ---------------------------------------------------
group('09  •  Neckar')


def gischt(x, d):
    """Where the wakes foam."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kraft in FAHRT:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        nach = np.maximum(e-L,0.)
        bug = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        heck = .9*np.exp(-(t/(.7*b+.05*nach))**2)*np.exp(-nach/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bug,heck))
    (a,b), (c,e) = WEHR                             # white water below the weir
    t = np.clip((x-a)/(c-a),0.,1.)
    unter = b+(e-b)*t-d
    return np.maximum(f,.8*np.exp(-np.maximum(unter,0.)/1.1)*(unter > 0)*(x > a-.4)*(x < c+.4))


def fluss():
    ob = gelände('Neckar',np.arange(-44.,40.,.42),np.arange(-104.,61.,.42),lambda x,d: PEGEL+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)+tal(d),
                 lambda x,d: (FERN.nah(x,d)[0] > -.55)&(NAH.nah(x,d)[0] < .6)&sicht(x,d,4.),'Fjord')
    n = len(ob.data.vertices)
    co = np.empty(3*n,np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)
    c, s = xyz(1.,0.,0.), xyz(0.,1.,0.)
    x, d = (co[:,0]*v.x+co[:,1]*v.y for v in (c,s))
    rand_ = np.minimum(np.maximum(0.,FERN.nah(x,d)[0])+.9*(FERN.nah(x,d)[1] < KAI),np.maximum(0.,-NAH.nah(x,d)[0]))
    for name,w in (('Gischt',gischt(x,d)),('Seicht',np.exp(-rand_/.7))):
        ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


w = bd._Graph(material('Fjord'))
rampe = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('235a5e'),color('5b9c8f')
w.bs.inputs['Roughness'].default_value = .1
merk = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
korn = w.noise(3.2,2.6)
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',merk('Seicht'),.55),w.bs.inputs['Base Color'].links[0].from_socket,color('97a583')))
weiß = w.math('MULTIPLY_ADD',merk('Gischt'),1.35,w.math('SUBTRACT',w.node('MapRange',korn,.3,.62).outputs[0],.95))
weiß = w.math('MINIMUM',w.math('DIVIDE',weiß,.36,clamp=True),w.math('MULTIPLY',merk('Gischt'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',weiß,w.bs.outputs[0],w.node('BsdfDiffuse',color('e4efec')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
fluss()
for (x,d,z),watt,*ton in lampen:
    licht = lamp('Laterne',xyz(x,d,z),watt,.12,*(ton or ('ffbe78',)))
    licht.visible_glossy = not ton                  # the river shows the lanterns, not the floodlights
