"""Ingolstadt. The Kreuztor of 1385 and the great minster behind it, seen across a beer garden in the green belt west of the old town.

The camera looks along a bearing of 68 degrees, east-north-east: x points to 158, d to 68. From left to right stand the car
factory (3 degrees), the Kreuztor (54), the minster with its west front (69), the Pfeifturm with St. Moritz (80), the New Castle
(86) and the Danube with its bridges (95 to 110).

There are no research notes for this town, so everything comes from memory. What had to move: the factory lies far outside this
view and stands on a gentle rise at the left edge, refinery and hop gardens are drawn nearer, the river runs closer to the wall.
Invented: the garden with its inn, stage, dance floor and carts, the footbridge, the friars' church, the house fronts, the
towers of the wall beyond their half-round shape. Not checked: how the six turrets of the gate are arranged and its ornament, the
heights and caps of the minster's towers, the details of Pfeifturm, St. Moritz, castle and fortress tower, the colour of the wall,
whether the moat still holds water beside the gate, the outline of the hills.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 13.,3.2
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

wurf, linse = Random(1385), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for name,ton,tief in (
        ('Putz creme','f4e6c6','dac8a0'), ('Putz ocker','ecc37a','cd9d58'), ('Putz weiß','f8f3e8','dfd7c7'), ('Putz rosa','eebcab','d29782'), ('Putz gelb','f3da90','d8b867'), ('Putz grün','c3d8ae','9fba8a'),
        ('Putz sand','e6d5b5','c9b48e'), ('Putz lachs','e5a98a','c78669'), ('Putz blau','c8d8dd','a5bac1'), ('Schlossputz','f2e8d2','d8caac'), ('Kalkstein','f3ead6','d8cbb0'), ('Turmputz','faf5ea','e2dac9'), ('Weißer Stuck','fbf7ee','e4dccd'),
        ('Torgang','8d5a45','6d4333'), ('Holz','8b664a','634730'), ('Holz hell','c79a68','a0764a'), ('Uferstein','a89a7d','7f745c'), ('Schornstein','b9836b','8f5d49'), ('Leder','7a5233','5d3d26'),
        ('Dielen','b88a5b','92683f'), ('Kulisse','f1dfba','d8bf90'), ('Schindel','8d7d6a','6c5e4e')):
    surface(name,ton,.86,texture=(tief,(1.9,2.1,2.6),.01))
city_paving(surface('Pflaster','bcad97',.84,texture=('998b77',(1.8,1.8,2.2),.01)),.4,.26,-.2)
for name,ton,tief in (('Torbiber','c24a2f','933221'), ('Biber rot','c4694b','96492f'), ('Biber braun','ad6b50','824a35'), ('Biber dunkel','98644f','704434'), ('Biber alt','bd8464','905b41'), ('Münsterdach','b2604a','874232')):
    city_pantiles(name,ton,tief,rib=.13 if name == 'Torbiber' else .12,course=.09 if name == 'Torbiber' else .075)
for name,ton,rauh,metall in (
        ('Eisen','2f3538',.45,.35), ('Gold','f1bf58',.3,.7), ('Kupfer','6fa28f',.6,.2), ('Haube','77807a',.55,.2), ('Dunkel','2b2a2d',.9,0.), ('Schatten','4a3a34',.95,0.),
        ('Lack weiß','fbfaf5',.32,.03), ('Lack rot','c5322a',.3,.08), ('Lack silber','c9ced2',.26,.5), ('Lack blau','2f6fb0',.38,.05), ('Lack grün','2f6b52',.4,.05), ('Lack holz','b9793f',.35,.03),
        ('Tuch weiß','fbf6ea',.7,0.), ('Tuch blau','3f86c6',.7,0.), ('Tuch rot','cc4a3c',.7,0.), ('Tuch gelb','efc452',.7,0.), ('Bier','eeb03c',.3,0.), ('Haut','dba47f',.7,0.),
        ('Gummi','26282b',.8,0.), ('Schwan','fdfcf8',.6,0.), ('Chrom','d3d9dd',.22,.7), ('Weste','a8372f',.7,0.)):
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


def anstrahlen(name, unten, oben, kraft):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    ton = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    flach = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,unten,oben,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flach,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color('ffdcb0'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.015,dusk=.2*kraft,night=.27*kraft,dawn=.03))))


def leuchten(name, ton, glas=None, **kraft):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,ton,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kraft[m],f)


mauerwerk('Torziegel','b64c33','8f3722','fff0e6','cf9a84',.2,.072,'e0bda2',.65,.34)
mauerwerk('Mauerziegel','cfa286','ab7d62','fff4ea','cfab96',.24,.085,'eadcc6',.6,.34)
mauerwerk('Münsterziegel','b2654c','8c4a36','fff0e6','cfa08c',.14,.05,'d9b9a0',.55,.25)
for name,unten,oben,kraft in (('Torziegel',.2,9.,1.05), ('Kalkstein',.2,9.,.95), ('Münsterziegel',.5,7.,1.1), ('Schlossputz',.3,5.,.8), ('Mauerziegel',.1,3.2,.55), ('Turmputz',.5,6.5,.75)):
    anstrahlen(name,unten,oben,kraft)
leuchten('Fensterlicht','ffb765','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
leuchten('Laternenglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
for name,ton in (('Lampion rot','e0523c'), ('Lampion gelb','f6c445'), ('Lampion blau','4f93d8'), ('Lampion grün','6fb457'), ('Lampion weiß','fff0cf')):
    leuchten(name,ton,ton,day=0.,evening=.35,dusk=1.5,night=1.9,dawn=.3)
SCHEIBEN = ('cool','smoke','Fensterlicht','cool','smoke','Fensterlicht','smoke','cool','smoke','Fensterlicht')
HAAR = ('49342a','322a23','c9a279','dcc08a','8d5a38')
lampen = []


def stufe(g, wert, unten, oben, voll=1.):
    """A ramp from 0 to voll between two values."""
    return g.node('MapRange',wert,unten,oben,0.,voll).outputs[0]


def glacis(name):
    """The lawns of the green belt. The mesh gives the distance to the edge of the gravel (Weg) and where blossom has fallen (Blüten)."""
    g = bd._Graph(surface(name,'8db152',.94))
    feld = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    fein, mittel, weit = g.noise(6.,4.), g.noise(1.2,3.), g.noise(.2,2.)
    gras = g.blend(stufe(g,g.math('MULTIPLY_ADD',fein,.55,g.math('MULTIPLY',mittel,.45)),.38,.62),color('5c8736'),color('8fb352'))
    gras = g.blend(stufe(g,weit,.42,.66,.6),gras,color('a8bd5e'))
    at = g.node('NewGeometry').outputs['Position']
    punkt = g.node('TexVoronoi',at,None,5.6)
    art = g.node('SeparateColor',punkt.outputs['Color'])
    blume = g.math('MULTIPLY',g.math('LESS_THAN',punkt.outputs['Distance'],.3),g.math('LESS_THAN',art.outputs[0],stufe(g,mittel,.46,.62,.5)))
    gras = g.blend(blume,gras,g.blend(g.math('GREATER_THAN',art.outputs[1],.62),color('fdfaf0'),color('f3cf45')))       # daisies and dandelions
    kies = g.blend(stufe(g,g.noise(9.,3.),.35,.65),color('c3ab80'),color('e2cfa8'))
    kies = g.blend(stufe(g,mittel,.45,.72,.35),kies,color('b59b72'))
    kante = g.math('MULTIPLY_ADD',g.math('SUBTRACT',fein,.5),.22,feld('Weg'))
    ton = g.blend(stufe(g,kante,-.03,.05),gras,kies)
    ton = g.blend(g.math('MULTIPLY',stufe(g,g.math('ABSOLUTE',kante),.11,.05,.45),stufe(g,feld('Weg'),-1.,-.5)),ton,color('7d6a4c'))      # the edge lies in shade
    laub_ = g.math('LESS_THAN',art.outputs[2],feld('Blüten'))
    ton = g.blend(g.math('MULTIPLY',g.math('LESS_THAN',punkt.outputs['Distance'],.36),laub_),ton,color('fdf1ee'))
    g.set(g.bs.inputs['Base Color'],ton)
    beule = g.node('Bump')
    beule.inputs['Strength'].default_value, beule.inputs['Distance'].default_value = .5,.03
    g.set(beule.inputs['Height'],fein)
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


glacis('Glacis')
stilles = material('Fjord').copy()                  # the canal and the river lie still, with a material of their own
stilles.name = 'Stilles Wasser'
nt = stilles.node_tree
nt.nodes['Bump'].inputs['Distance'].default_value, nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .006,.07
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2c4a35'),color('6d9068')
donauwasser = material('Fjord').copy()
donauwasser.name = 'Donau in der Ferne'
nt = donauwasser.node_tree
nt.nodes['Bump'].inputs['Distance'].default_value, nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .012,.14
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('3a6f74'),color('86aea4')
bd._fade(donauwasser,(14.,0.,66.,.3),.2)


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


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def eck(n, r, z, u=0., v=0.):
    """A regular polygon with a flat side towards the front. r is the distance to its sides."""
    k = r/cos(pi/n)
    return [(u+k*sin(tau*(i-.5)/n),v-k*cos(tau*(i-.5)/n),z) for i in range(n)]


def profilzug(p, weg, profil, stoff):
    """A cross-section of (offset to the left, height) swept along a way. stoff names the material of each of its sides."""
    for (x,d,a),(X,Y,A) in zip(weg,weg[1:]):
        U, V = ([(q-sin(b)*o,e+cos(b)*o,z+float(tal(e))) for o,z in profil] for q,e,b in ((x,d,a),(X,Y,A)))
        for j,m in enumerate(stoff):
            p.face([U[j],V[j],V[j+1],U[j+1]],m)


def laterne(p, x, d, z, h=1.5, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.18,.055,'Eisen',.034,n=6)
    p.vertical(x,d,z+.18,z+h,.024,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.05),(z+h+.19,.095)],'Laternenglas',6,pi/6)
    lathe(p,x,d,[(z+h+.19,.12),(z+h+.29,.014)],'Eisen',6,pi/6)
    if watt:
        lampen.append(((x,d,z+h-.1),watt))


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Glacis')
HORIZONT, PEGEL, GRENZE = .418, -.42, 17.6          # GRENZE: the kit's city begins here
stadt = bd.City('Ingolstadt',1472,near=6.,start=GRENZE,far=66.,top=.447,level=0.,turn=.22,shrink=.42,cell=(8.8,7.4),storey=.42,pitch=.33,street=.42,haze=(.04,.32),paint=58.)
ebene = bd.plain('Donauebene',88,near=66.,far=150.,level=float(stadt.base(66.)),top=HORIZONT,haze=(.3,.5),fill=False)
_d = np.linspace(-110.,150.,900)
_r, _g = np.array([linse.reach(float(d)) for d in _d]), np.array([stadt.base(float(d)) if d < 66. else ebene.base(float(d)) for d in _d])
tal = lambda d: np.interp(d,_d,_g)                  # the plain sinks away towards the horizon
sicht = lambda x, d, mehr=3.: np.abs(x) < np.interp(d,_d,_r)+mehr
TOR, TORDREH = (-3.7,-4.6), -.22
MAUER = Linie([(-42,12.4),(-32,7.6),(-23.5,3.2),(-16,-.7),(-10,-3.),(-5.65,-4.16),(-1.75,-5.04),(3.,-5.9),(7.,-6.1),(10.4,-5.2),(12.9,-2.9),(14.,.6),(14.,5.),(13.7,9.5)])      # the town lies on its left
NORDUFER = Linie([(-44,-6.2),(-32,-8.6),(-22,-10.4),(-14,-11.7),(-8,-12.5),(-3,-13.2),(2,-13.9),(6,-14.),(10,-13.4),(15,-11.8),(22,-9.),(38,-3.6)])
SUEDUFER = Linie([(-44,-10.6),(-32,-13.2),(-22,-15.4),(-14,-17.),(-8,-18.),(-3,-18.7),(2,-19.7),(6,-20.3),(10,-20.2),(15,-18.6),(22,-15.2),(38,-9.2)])
DONAU_N = Linie([(46,-6.),(33,-5.2),(24.8,-3.2),(20.2,.6),(17.4,5.4),(15.9,11.),(15.4,19.),(16.3,34.),(18.9,56.),(20.8,68.)])       # the river flows away from us, the town on its left
DONAU_S = Linie([(50,-1.),(38,0.),(30.,2.2),(24.6,6.2),(21.3,12.),(20.,20.),(20.6,34.),(23.,56.),(24.9,68.)])
TORWEG = Linie([(-3.3,-2.6),(-4.1,-6.7),(-4.3,-8.6),(-4.05,-10.6),(-3.3,-12.6),(-1.1,-19.8),(-.5,-22.),(.2,-25.5),(.4,-30.),(.2,-36.),(-.2,-42.),(-.2,-48.),(.5,-55.),(2.6,-64.),(6.,-74.),(10.5,-88.)])
RINGWEG = Linie([(-44,-2.2),(-32,-5.2),(-22,-7.4),(-12,-9.1),(-4.2,-9.9),(4,-11.),(9,-10.8),(14,-9.),(22,-5.8),(38,-1.6)])
UFERWEG = Linie([(-44,-15.2),(-32,-17.7),(-22,-19.9),(-12,-21.6),(-5,-22.6),(-.4,-22.9)])
WEGE = (TORWEG,.95), (RINGWEG,.42), (UFERWEG,.42)
GARTEN = Linie([(0.,-52.6),(5.4,-52.2),(9.4,-50.),(12.2,-45.4),(12.,-39.6),(12.4,-34.),(11.9,-28.4),(8.6,-25.2),(3.6,-24.8),(-1.6,-24.2),(-6.,-23.4),(-9.8,-24.4),(-11.4,-28.6),(-10.6,-34.),(-11.3,-40.),(-10.6,-46.6),(-6.6,-51.2),(0.,-52.6)],.5)      # the edge of the gravel, which lies on its left
INSELN = (-9.3,-42.2,1.3), (9.9,-43.8,1.3), (10.2,-32.8,1.05), (-9.6,-30.2,1.05)       # round beds in it: middle and radius


def kies(x, d):
    """The distance to the edge of the gravel, positive on it."""
    w = np.full(np.shape(x),-9.)
    for linie,b in WEGE:
        w = np.maximum(w,b-np.abs(linie.nah(x,d)[0]))
    w = np.maximum(w,GARTEN.nah(x,d)[0])
    for a,b,r in INSELN:
        w = np.minimum(w,np.hypot(x-a,d-b)-r)
    return w


def merkmale(ob, weg=None):
    """Store the distance to the gravel and the fallen blossom on a piece of ground. weg replaces the distance with one number."""
    n = len(ob.data.vertices)
    co = np.empty(3*n,np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)
    x, d = (co[:,0]*v.x+co[:,1]*v.y for v in (xyz(1.,0.,0.),xyz(0.,1.,0.)))
    for name,w in (('Weg',kies(x,d) if weg is None else np.full(n,weg)),('Blüten',blütenfall(x,d))):
        ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


KASTANIEN = []                                      # (x, d, height, spread): the crowns under which blossom lies


def blütenfall(x, d):
    f = np.zeros(np.shape(x))
    for a,b,h,w in KASTANIEN:
        f = np.maximum(f,.75*np.clip(1.25-np.hypot(x-a,d-b)/(.42*h*w),0.,1.))
    return f


XS, DS = np.arange(-41.8,41.9,.55), np.arange(-84.,19.,.55)
UFER = [(-1.1,-1.3,0),(-.35,-.8,0),(0.,-.46,0),(.25,-.26,1),(.65,-.075,1),(1.05,-.014,1),(1.75,-.03,1)]
höhe0 = lambda x,d: tal(d)
KASTANIEN += [(-9.3,-42.2,3.5,1.12), (-9.8,-30.1,3.2,1.05), (-13.2,-35.6,3.6,1.12), (-13.6,-26.6,3.4,1.1), (-14.2,-44.6,3.8,1.12), (-17.6,-31.,3.6,1.1), (-18.2,-39.6,3.7,1.15), (-13.,-52.6,3.7,1.12), (-18.,-49.6,3.8,1.1),
              (9.9,-43.8,3.3,1.1), (13.6,-47.6,3.6,1.12), (17.8,-43.4,3.7,1.1), (16.6,-53.4,3.8,1.12), (18.6,-35.6,3.5,1.1), (11.6,-57.4,3.6,1.1), (-8.6,-59.4,3.7,1.1)]
teile = [gelände('Contour field',XS,DS,höhe0,lambda x,d: (SUEDUFER.nah(x,d)[0] < -.8)&sicht(x,d,5.),'Glacis',saum=[(SUEDUFER,-1.1,-1)]),
         gelände('Contour field',XS,DS,höhe0,lambda x,d: (NORDUFER.nah(x,d)[0] > .8)&(MAUER.nah(x,d)[0] < .14)&(DONAU_N.nah(x,d)[0] > .8)&(d < GRENZE+1.)&sicht(x,d,5.),'Glacis',saum=[(NORDUFER,1.1,1),(DONAU_N,1.1,1)]),
         gelände('Contour field',XS,DS,höhe0,lambda x,d: (DONAU_S.nah(x,d)[0] < -.8)&(d < GRENZE+1.)&(d > -5.)&(x > 14.)&sicht(x,d,5.),'Glacis',saum=[(DONAU_S,-1.1,-1)])]
for ob in teile:
    merkmale(ob)
gelände('Road bed',XS,DS,lambda x,d: tal(d)-.012-.05*weich((d-GRENZE+.4)/.6),lambda x,d: (MAUER.nah(x,d)[0] > -.12)&(d < GRENZE+1.2)&sicht(x,d,5.),'Pflaster')
for linie,k,ende in ((SUEDUFER,-1,None),(NORDUFER,1,None),(DONAU_N,1,(15.4,18.6)),(DONAU_S,-1,(20.1,18.6))):
    profil = [(o,z,m) for o,z,m in UFER] if k > 0 else [(-o,z,m) for o,z,m in reversed(UFER)]
    if k < 0:                                       # the material belongs to the strip that follows a point
        profil = [(o,z,profil[min(j+1,len(profil)-1)][2]) for j,(o,z,m) in enumerate(profil)]
    merkmale(matte('Bank',linie,0.,linie.nah(*ende)[1] if ende else linie.lang,profil,['Uferstein','Glacis'],.5,.07),-9.)
gelände('Stadtgraben',np.arange(-41.8,41.9,.6),np.arange(-24.,0.,.6),lambda x,d: PEGEL+0*x,lambda x,d: (NORDUFER.nah(x,d)[0] < .7)&(SUEDUFER.nah(x,d)[0] > -.7)&sicht(x,d,5.),stilles)
gelände('Donau',np.arange(10.,46.,.8),np.arange(-6.,18.9,.8),lambda x,d: tal(d)+PEGEL-.1,lambda x,d: (DONAU_N.nah(x,d)[0] < .9)&(DONAU_S.nah(x,d)[0] > -.9)&sicht(x,d,5.),donauwasser)
vs = []                                             # further on it is a ribbon that rises to the level of the plain
for d in (18.8,*np.linspace(20.,67.2,37)):
    k = float(weich((d-44.)/22.))
    vs += [xyz(float(np.interp(d,linie.p[:,1],linie.p[:,0]))+s*(.9-1.1*k),float(d),float(tal(d))+(PEGEL-.1)*(1-1.15*k)) for linie,s in ((DONAU_N,-1),(DONAU_S,1))]
n = 2*30                                            # the last of it belongs to the painted distance
for name,teil in (('Donau',vs[:n]),('Valley • Donau am Stadtrand',vs[n-2:])):
    mesh(name,teil,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(teil)//2-1)],donauwasser,True)

# --- The Kreuztor -----------------------------------------------------------------------------------------------------
group('10  •  Kreuztor')


def quader(q, a, b, z0, z1, m='Kalkstein', h=.2, lang=.42, kurz=.24, vor=.018):
    """Long and short stones by turns on the corners of a body of 2a x 2b."""
    n = round((z1-z0)/h)
    t = (z1-z0)/n
    for i in range(n):
        l, k = (lang,kurz) if i%2 else (kurz,lang)
        for s in (-1,1):
            for e in (-1,1):
                q.block(s*(a+vor-l/2),e*(b+vor-k/2),z0+(i+.5)*t,l,k,t-.016,m)


def spitzbogen(u, z, w, h, n=4):
    """The outline of a pointed arch of width w and height h, from its right foot over the top to the left one."""
    k = z+h-.866*w
    rechts = [(u-w/2+w*cos(radians(60*i/n)),k+w*sin(radians(60*i/n))) for i in range(n+1)]
    return [(u+w/2,z)]+rechts+[(2*u-a,b) for a,b in reversed(rechts[:-1])]+[(u-w/2,z)]


def rahmen(f, u, y, z, w, h, b, t, m='Kalkstein', n=4, feld=None):
    """A pointed frame of width b that stands t proud of the wall v = y, and what fills it."""
    innen, außen = spitzbogen(u,z,w,h,n), spitzbogen(u,z,w+2*b,h+1.5*b,n)
    for (i,o),(j,p) in zip(zip(innen,außen),zip(innen[1:],außen[1:])):
        f.face([(q[0],y-t,q[1]) for q in (i,o,p,j)],m)
        f.face([(o[0],y-t,o[1]),(o[0],y,o[1]),(p[0],y,p[1]),(p[0],y-t,p[1])],m)
        f.face([(i[0],y,i[1]),(i[0],y-t,i[1]),(j[0],y-t,j[1]),(j[0],y,j[1])],m)
    if feld:
        f.face([(a,y-.008,c) for a,c in innen],feld)


def fries(f, u0, u1, y, z, h, n, m='Kalkstein', t=.06):
    """A row of little pointed arches under a cornice."""
    b = (u1-u0)/n
    for i in range(n):
        c = u0+(i+.5)*b
        k = .5*b
        oben = spitzbogen(c,z,.62*b,.72*h,3)
        rand_ = [(c+k,z),(c+k,z+h),(c-k,z+h),(c-k,z)]
        f.face([(c+.31*b,y-t,z),(c+k,y-t,z),(c+k,y-t,z+h),(c,y-t,z+h)]+[(a,y-t,e) for a,e in reversed(oben[1:len(oben)//2+1])],m)
        f.face([(c-k,y-t,z),(c-.31*b,y-t,z)]+[(a,y-t,e) for a,e in reversed(oben[len(oben)//2:-1])]+[(c,y-t,z+h),(c-k,y-t,z+h)],m)


def türmchen(q, u, v, r, z0, z1, z2, dreh=0.):
    """A little eight-sided turret on a corbel: white blind arches between rings, a pointed cap of red tiles."""
    t = Teil(q,u,v,0.,dreh)
    rings(t,[eck(8,.05,z0-.62),eck(8,.45*r,z0-.36),eck(8,.8*r,z0-.14),eck(8,1.08*r,z0-.02),eck(8,1.08*r,z0+.07),eck(8,r,z0+.09)],'Kalkstein')
    rings(t,[eck(8,r,z0),eck(8,r,z1)],'Torziegel',caps=False)
    h = z1-z0
    for k in range(8):
        f = Teil(t,0.,0.,0.,k*pi/4)
        w = .46*r
        rahmen(f,0.,-r,z0+.2,w,.44*h,.05,.03,'Kalkstein',3)
        rahmen(f,0.,-r,z0+.2+.52*h,w,.34*h,.05,.03,'Kalkstein',3,'Schatten' if k%2 == 0 else 'Fensterlicht')
    rings(t,[eck(8,r+.005,z1-.12),eck(8,1.16*r,z1-.02),eck(8,1.16*r,z1+.05)],'Kalkstein')
    rings(t,[eck(8,1.28*r,z1+.03),eck(8,1.28*r,z1+.07),eck(8,.86*r,z1+.3),eck(8,.02,z2)],'Torbiber')
    t.vertical(0,0,z2-.06,z2+.26,.018,'Gold',.01,n=5)
    lathe(t,0,0,[(z2+.02,.02),(z2+.07,.055),(z2+.12,.02)],'Gold',7)


def kreuztor():
    """Square below with a low archway, eight-sided above under a steep roof, six little turrets round it."""
    p = city_parts()
    q = Teil(p,*TOR,0.,TORDREH)
    a, b, H = 1.95,1.82,4.75
    BOGEN, KÄMPFER = .74,1.02
    bogenwand(q,lambda u,t,z: (u,-b+2*b*t,z),-a,a,-.3,H,[(0.,BOGEN,-.3,KÄMPFER)],'Torziegel','Torgang','Torziegel',10,None,True)
    for s in (-1,1):
        e = [(s*a,-b,-.3),(s*a,b,-.3),(s*a,b,H),(s*a,-b,H)]
        q.face(e if s > 0 else e[::-1],'Torziegel')
    rings(q,[rekt(a+.02,b+.02,H-.01),rekt(1.42,1.42,H+.42)],'Torbiber')
    quader(q,a,b,.5,H-.62,h=.215)
    for f,l,aus,k in seiten(q,2*a,2*b):
        vorn = k in (0,2)
        for u0,u1 in (((-l/2-.07,-1.02),(1.02,l/2+.07)) if vorn else ((-l/2-.07,l/2+.07),)):      # plinth and string courses
            f.block((u0+u1)/2,-aus-.035,.1,u1-u0,.09,.8,'Kalkstein')
        f.block(0.,-aus-.03,2.92,l+.12,.08,.11,'Kalkstein')
        if vorn:                                    # the archway: two orders of pale stone
            for w,y,m in ((1.98,.05,'Kalkstein'),(1.72,.09,'Kalkstein')):
                rahmen(f,0.,-aus,-.3,w-.24,KÄMPFER+.3+.866*(w-.24),.12,y,m,8)
            rahmen(f,0.,-aus,3.05,.56,.92,.07,.05,'Kalkstein',5,'Putz weiß')
            polygon(f,[(-.15,3.62),(-.15,3.36),(0.,3.18),(.15,3.36),(.15,3.62)],-aus-.05,.05,'Kalkstein')       # a plain stone shield
        us = (-1.42,-.86,.86,1.42) if vorn else (-1.2,-.6,.6,1.2)
        for u in us:                                # blind arches of pale stone on the brick
            rahmen(f,u,-aus,3.05,.34,.98,.06,.045,'Kalkstein',4)
        if not vorn:
            rahmen(f,0.,-aus,1.5,.3,.86,.06,.045,'Kalkstein',4,'Fensterlicht')
        else:
            for u in (-1.36,1.36):
                rahmen(f,u,-aus,1.72,.24,.72,.055,.045,'Kalkstein',4,'Schatten')
        fries(f,-l/2,l/2,-aus,H-.5,.26,13 if vorn else 12)
        f.block(0.,-aus-.05,H-.19,l+.16,.14,.12,'Kalkstein')
        f.block(0.,-aus-.075,H-.075,l+.24,.19,.1,'Kalkstein')
    A, Z = 1.4,7.05                                 # the octagon
    rings(q,[eck(8,A,H-.2),eck(8,A,Z)],'Torziegel',caps=False)
    for k in range(8):
        f, g = Teil(q,0.,0.,0.,k*pi/4), Teil(q,0.,0.,0.,k*pi/4+pi/8)
        g.block(0.,-A/cos(pi/8)+.015,(H+Z)/2,.15,.11,Z-H+.1,'Kalkstein')
        rahmen(f,0.,-A,H+.62,.4,1.18,.075,.05,'Kalkstein',5,'Fensterlicht' if k in (0,3,6) else 'smoke')
        f.block(.012,-A-.018,H+1.1,.03,.03,.96,'Kalkstein')
        for u in (-.4,.4):
            rahmen(f,u,-A,H+.68,.13,.98,.035,.03,'Kalkstein',3)
        fries(f,-.55,.55,-A,Z-.42,.2,5,t=.045)
    rings(q,[eck(8,A+.01,Z-.22),eck(8,A+.12,Z-.12),eck(8,A+.12,Z-.03),eck(8,A+.2,Z+.01),eck(8,A+.2,Z+.05)],'Kalkstein')
    R = [(1.72,Z+.03),(1.72,Z+.08),(1.36,Z+.5),(.03,11.35)]
    rings(q,[eck(8,r,z) for r,z in R],'Torbiber')
    for k in range(8):                              # hips, and dormers on every other face
        g = Teil(q,0.,0.,0.,k*pi/4+pi/8)
        for (r,z),(s,w) in zip(R[1:],R[2:]):
            g.tube((0.,-r/cos(pi/8),z),(0.,-s/cos(pi/8),w),.035,'Biber alt',n=4)
        if k%2 == 0:
            f = Teil(q,0.,0.,0.,k*pi/4)
            z = 8.35
            y = -(1.36-(1.36-.03)*(z-Z-.5)/(11.35-Z-.5))
            f.block(0.,y+.06,z+.16,.3,.26,.36,'Kalkstein')
            tafel(f,-.09,.09,z+.04,z+.28,y-.078,'Schatten')
            rings(f,[rekt(.2,.19,z+.33,0.,y+.08),rekt(.2,.19,z+.36,0.,y+.08),rekt(.008,.008,z+.82,0.,y+.1)],'Torbiber')
    lathe(q,0,0,[(11.18,.09),(11.34,.1),(11.4,.05),(11.5,.04),(11.56,.12),(11.64,.12),(11.7,.03),(12.05,.012)],'Gold',9)
    for s,e in ((-1,-1),(1,-1),(1,1),(-1,1)):
        türmchen(q,s*(a-.1),e*(b-.1),.43,4.12,6.35,8.35,0.)
    for s in (-1,1):
        türmchen(q,s*(a+.02),0.,.4,4.45,6.8,8.95,0.)
    p.draw('Kreuztor',0,0,0)


kreuztor()

# --- The town wall ----------------------------------------------------------------------------------------------------
group('11  •  Stadtmauer')
plan = Plots()
plan.reserve(*TOR,4.7,4.4,TORDREH,fixed=True)
TORLAUF = MAUER.nah(*TOR)[1]                        # where the gate stands along the wall


def halbturm(p, x, d, a, r, h, hoch, m='Mauerziegel', dach='Biber braun', fenster_=0):
    """A half-round tower of the wall. fenster_ is the number of rows of windows in those that people live in."""
    z = float(tal(d))
    f = Teil(p,x,d,z,a)
    lathe(f,0,0,[(-.4,r*1.05),(.22,r*1.05),(.26,r)],'Uferstein',18,caps=False)
    lathe(f,0,0,[(.2,r),(h-.24,r)],m,18,caps=False)
    lathe(f,0,0,[(h-.26,r+.01),(h-.16,r+.07),(h-.03,r+.07),(h,r+.12)],'Kalkstein',18)
    lathe(f,0,0,[(h-.02,r+.2),(h+.03,r+.2),(h+.35*hoch,.68*r),(h+hoch,.02)],dach,18)
    f.vertical(0,0,h+hoch-.06,h+hoch+.2,.016,'Gold',.01,n=5)
    k = cos(pi/18)
    for i in range(max(1,fenster_)):
        for w in (-.72,0.,.72):
            g = Teil(f,0,0,0.,w)
            zu = h-.95-.85*i if fenster_ else .5*h
            if fenster_:
                fenster(g,0.,-r*k-.006,zu,.22,.34,'Weißer Stuck',2)
                for s in (-1,1):
                    tafel(g,s*.18-.05,s*.18+.05,zu-.01,zu+.35,-r*k-.02,'Lack grün')
                g.block(0.,-r*k-.08,zu-.09,.3,.12,.09,'Holz')
            else:
                tafel(g,-.035,.035,zu,zu+.5,-r*k-.012,'Schatten')
                tafel(g,-.075,.075,zu-.05,zu+.55,-r*k-.006,'Kalkstein')


def stadtmauer():
    p = city_parts()
    H = 1.32
    for s0,s1 in ((0.,TORLAUF-1.9),(TORLAUF+1.9,MAUER.lang)):
        weg = MAUER.weg(s0,s1,1.1)
        profilzug(p,weg,[(-.27,-.4),(-.27,H),(-.34,H+.04),(-.34,H+.12),(0.,H+.42),(.34,H+.12),(.34,H+.04),(.27,H),(.27,-.4)],['Mauerziegel','Kalkstein','Kalkstein','Biber alt','Biber alt','Kalkstein','Kalkstein','Mauerziegel'])
        profilzug(p,weg,[(-.33,-.4),(-.33,.24),(-.26,.28)],['Uferstein','Uferstein'])
        for i,(x,d,a) in enumerate(weg[1:-1]):
            f = Teil(p,x,d,float(tal(d)),a)
            tafel(f,-.04,.04,.62,1.,-.284,'Schatten')
            tafel(f,-.085,.085,.57,1.05,-.278,'Kalkstein')
    for i,(o,r,h,hoch,m,dach,n) in enumerate(((-5.2,.98,2.3,1.4,'Mauerziegel','Biber braun',0),(-10.6,1.08,2.65,1.3,'Putz creme','Biber rot',2),(-15.8,.98,2.25,1.4,'Mauerziegel','Biber alt',0),(-21.4,1.02,2.6,1.35,'Putz weiß','Biber braun',2),(-27.2,.98,2.25,1.4,'Mauerziegel','Biber rot',0),
                                                (5.2,1.03,2.6,1.35,'Putz weiß','Biber rot',2),(12.3,.98,2.3,1.4,'Mauerziegel','Biber braun',0),(17.6,1.06,2.7,1.4,'Putz gelb','Biber alt',2),(22.6,.98,2.35,1.4,'Mauerziegel','Biber rot',0))):
        if 0. < TORLAUF+o < MAUER.lang:
            x, d, a = MAUER.bei(TORLAUF+o,-.12)
            halbturm(p,x,d,a,r,h,hoch,m,dach,n)
            plan.reserve(x,d,2.2*r,2.2*r,a,fixed=True)
    p.draw('Stadtmauer',0,0,0)


stadtmauer()

# --- The minster ------------------------------------------------------------------------------------------------------
group('12  •  Liebfrauenmünster')
MÜNSTER = 1.5,12.4,-.41                             # the middle of its west front and its turn


def westturm(q, u, v, a, h, reihen):
    """One of the two towers, set diagonally: tall blind arches between white bands and corner stones, a flat cap."""
    t = Teil(q,u,v,0.,pi/4)
    rings(t,[rekt(a+.05,a+.05,-1.),rekt(a+.05,a+.05,.32),rekt(a,a,.4)],'Kalkstein',caps=False)
    rings(t,[rekt(a,a,.3),rekt(a,a,h)],'Münsterziegel',caps=False)
    quader(t,a,a,.4,h-.3,h=.15,lang=.2,kurz=.12,vor=.014)
    g = (h-.75)/reihen
    for f,l,aus,k in seiten(t,2*a,2*a):
        for i in range(reihen):
            z = .5+i*g
            f.block(0.,-aus-.02,z+g-.02,l+.08,.07,.06,'Kalkstein')
            oben = i == reihen-1
            for s in (-.24,.24) if oben else (-.3,0.,.3):
                rahmen(f,s*2*a,-aus,z+.12,(.3 if oben else .19)*a*2-.05,g-.34,.028,.025,'Kalkstein',3,'Schatten' if oben else 'smoke' if i == reihen-2 and s == 0. else None)
        fries(f,-l/2,l/2,-aus,h-.2,.14,9,t=.03)
    rings(t,[rekt(a+.01,a+.01,h-.08),rekt(a+.07,a+.07,h-.02),rekt(a+.07,a+.07,h+.1)],'Kalkstein')
    rings(t,[rekt(a+.02,a+.02,h+.1),rekt(a+.02,a+.02,h+.16),rekt(.62*a,.62*a,h+.36),rekt(.05,.05,h+.44)],'Haube')
    t.vertical(0,0,h+.4,h+.78,.018,'Gold',.01,n=5)


def münster():
    """A huge brick hall under one steep roof, with two unequal towers at its west front."""
    p = city_parts()
    x, d, a = MÜNSTER
    q = Teil(p,x,d,float(tal(d))-.05,a)
    w, L, E, F = 3.9,9.4,2.75,5.05                  # width, length, eaves and ridge
    q.block(0.,.2+L/2,(E-1.)/2,w,L,E+1.,'Münsterziegel')
    k, o = (F-E)/(w/2), .1
    ende = .2+L-1.5
    for s in (-1,1):                                # the roof, hipped above the choir
        r = [(s*(w/2+o),.1,E-k*o),(s*(w/2+o),ende,E-k*o),(0.,ende,F),(0.,.1,F)]
        q.face(r if s > 0 else r[::-1],'Münsterdach')
        r = [(s*(w/2+o),ende,E-k*o),(s*.95,.2+L+.15,E-k*o),(0.,ende,F)]
        q.face(r if s > 0 else r[::-1],'Münsterdach')
    q.face([(.95,.2+L+.15,E-k*o),(-.95,.2+L+.15,E-k*o),(0.,ende,F)],'Münsterdach')
    q.face([(-w/2,.18,E),(w/2,.18,E),(0.,.18,F-.04)],'Münsterziegel')
    for s in (-1,1):
        q.tube((s*(w/2+.02),.14,E+.02),(0.,.14,F+.02),.05,'Kalkstein',n=4)
        f = Teil(q,0.,0.,0.,s*pi/2)
        n = 9
        for i in range(n):                          # bays: a tall window between buttresses
            v = s*(1.35+(L-1.9)*(i+.5)/n)
            rahmen(f,v,-w/2,.55,.34,1.85,.05,.03,'Kalkstein',4,'Fensterlicht' if i%3 == 1 else 'smoke')
            f.block(v+.02,-w/2-.02,1.3,.03,.03,1.4,'Kalkstein')
            for b in (v-(L-1.9)/n/2,) if i else ():
                f.block(b,-w/2-.12,.6,.15,.3,3.,'Münsterziegel')
                f.block(b,-w/2-.12,1.45,.18,.34,.05,'Kalkstein')
                f.face([(b-.085,-w/2-.28,2.1),(b+.085,-w/2-.28,2.1),(b+.085,-w/2,2.42),(b-.085,-w/2,2.42)],'Münsterdach')
        f.block(s*(.2+L/2),-w/2-.04,E-.1,L,.1,.1,'Kalkstein')
        for reihe,(t,zahl) in enumerate(((.16,9),(.42,8),(.66,6))):         # rows of small dormers
            for i in range(zahl):
                v = .7+(ende-.9)*(i+.5+.25*(reihe%2))/(zahl+.25)
                aus = (1-t)*(w/2+o)
                gaube(f,s*v,-aus-.02,E-k*o+t*(F-E+k*o)+.02,'Weißer Stuck','Münsterdach',0.,.16)
    # The west front between the towers: a porch, the great window and a stepped gable field.
    f = Teil(q,0.,.18)
    rahmen(f,0.,0.,-.3,.5,1.3,.12,.09,'Kalkstein',5,'Schatten')
    rahmen(f,0.,0.,1.35,.62,1.5,.08,.05,'Kalkstein',6,'Fensterlicht')
    for u in (-.13,.12):
        f.block(u,-.02,1.95,.03,.03,1.15,'Kalkstein')
    f.block(0.,-.03,2.98,1.6,.07,.07,'Kalkstein')
    for u,h in ((-.6,.62),(-.3,.95),(0.,1.25),(.3,.95),(.6,.62)):
        rahmen(f,u,0.,3.1,.15,h,.03,.03,'Kalkstein',3,'Putz weiß')
    westturm(q,-1.62,-.22,.6,6.15,5)                # the north tower is the lower one
    westturm(q,1.62,-.22,.6,6.8,5)
    p.draw('Liebfrauenmünster',0,0,0)
    plan.reserve(*q.ort(0.,4.6)[:2],w+1.1,L+2.2,a,fixed=True)


münster()

# --- St. Moritz and the whistler's tower ------------------------------------------------------------------------------
group('13  •  Altstadt')


def pfeifturm(x, d, a):
    """The slim white tower of the town's whistlers beside the parish church of St. Moritz."""
    p = city_parts()
    q = Teil(p,x,d,float(tal(d))-.05,a)
    b = .37
    rings(q,[rekt(b+.03,b+.03,-1.),rekt(b,b,.4),rekt(b,b,3.75)],'Turmputz',caps=False)
    for z in (1.5,2.7,3.68):
        rings(q,[rekt(b+.005,b+.005,z),rekt(b+.05,b+.05,z+.04),rekt(b+.05,b+.05,z+.08),rekt(b+.005,b+.005,z+.1)],'Kalkstein')
    for f,l,aus,k in seiten(q,2*b,2*b):
        for z in (.9,1.95,3.05):
            fenster(f,0.,-aus,z,.13,.3,'Kalkstein')
    rings(q,[eck(8,.31,3.75),eck(8,.3,4.95)],'Turmputz',caps=False)
    for i in range(8):
        f = Teil(q,0.,0.,0.,i*pi/4)
        arch(f,0.,-.318,4.05,.13,.55,.065,'Schatten' if i%2 else 'smoke',6)
    rings(q,[eck(8,.31,4.88),eck(8,.42,4.96),eck(8,.42,5.02)],'Kalkstein')
    for i in range(16):                             # the gallery of the watchman
        g = Teil(q,0.,0.,0.,i*pi/8)
        g.vertical(0.,-.41,5.,5.2,.012,'Eisen',n=3)
    lathe(q,0,0,[(5.19,.43),(5.22,.43)],'Eisen',16,caps=False)
    lathe(q,0,0,[(5.,.24),(5.32,.23)],'Turmputz',8,pi/8)
    lathe(q,0,0,[(5.3,.33),(5.36,.34),(5.5,.27),(5.66,.13),(5.7,.12)],'Kupfer',10)
    lathe(q,0,0,[(5.7,.1),(5.86,.1)],'Fensterlicht',8)
    lathe(q,0,0,[(5.85,.15),(5.92,.13),(6.02,.05),(6.3,.01)],'Kupfer',8)
    lathe(q,0,0,[(6.24,.01),(6.29,.04),(6.34,.01)],'Gold',6)
    k = Teil(q,-1.75,1.5)                           # the church: a steep roof over pale walls, its older tower at the choir
    k.block(0.,1.2,.55,1.7,3.6,2.4,'Putz creme')
    sattel(k,1.7,3.6,1.72,1.6,'Biber rot','Putz creme',.06,v=1.2)
    for s in (-1,1):
        f = Teil(k,0.,0.,0.,s*pi/2)
        for i in range(5):
            spitz(f,s*(-.2+.66*i),-.862,.4,.24,1.05,'Fensterlicht' if i%2 else 'smoke',4)
    spitz(k,0.,-.612,.7,.36,1.1,'smoke',4)
    t = Teil(k,1.15,2.3)
    rings(t,[rekt(.34,.34,-1.),rekt(.34,.34,2.9)],'Putz sand',caps=False)
    for f,l,aus,i in seiten(t,.68,.68):
        arch(f,0.,-aus-.012,2.15,.2,.5,.1,'Schatten',6)
    walm(t,.68,.68,2.9,1.05,'Biber alt',.06)
    p.draw('Pfeifturm und St. Moritz',0,0,0)
    plan.reserve(x,d,.9,.9,a,fixed=True)
    plan.reserve(*k.ort(.15,1.2)[:2],2.4,4.,a,fixed=True)


def schloss(x, d, a):
    """The New Castle: a pale Gothic palace with a high gable, two square towers and one with many sides."""
    p = city_parts()
    q = Teil(p,x,d,float(tal(d))-.05,a)
    w, L, E, F = 2.5,4.4,2.5,5.1
    q.block(0.,L/2,(E-1.)/2,w,L,E+1.,'Schlossputz')
    sattel(q,w,L,E,F-E,'Biber braun','Schlossputz',.08,v=L/2)
    for i,(z,h,us) in enumerate(((2.62,.62,(-.75,-.45,-.15,.15,.45,.75)),(3.4,.58,(-.45,-.15,.15,.45)),(4.12,.5,(-.15,.15)))):      # blind niches climb the gable
        for u in us:
            rahmen(q,u,-.005,z,.15,h,.02,.02,'Kalkstein',3,'Putz sand')
        q.block(0.,-.02,z-.06,(2.45,1.7,.98)[i],.05,.045,'Kalkstein')
    for z,us in ((.35,(-.8,-.27,.27,.8)),(1.1,(-.8,-.27,.27,.8)),(1.8,(-.8,-.27,.27,.8))):
        for u in us:
            fenster(q,u,0.,z,.2,.42,'Kalkstein',2)
    for s in (-1,1):
        f = Teil(q,0.,0.,0.,s*pi/2)
        for i in range(6):
            for z in (.35,1.1,1.8):
                fenster(f,s*(.7+.62*i),-w/2,z,.2,.4,'Kalkstein')
    for u,v,b,h,hoch in ((1.55,.35,.52,3.3,1.25),(1.6,4.,.52,3.1,1.2)):
        t = Teil(q,u,v)
        rings(t,[rekt(b,b,-1.),rekt(b,b,h)],'Schlossputz',caps=False)
        for z in (1.15,2.25,h-.06):
            rings(t,[rekt(b+.005,b+.005,z),rekt(b+.05,b+.05,z+.03),rekt(b+.05,b+.05,z+.07),rekt(b+.005,b+.005,z+.09)],'Kalkstein')
        for f,l,aus,k in seiten(t,2*b,2*b):
            for z in (.5,1.5,2.55):
                fenster(f,0.,-aus,z,.18,.38,'Kalkstein',2)
        walm(t,2*b,2*b,h,hoch,'Biber braun',.1)
        t.vertical(0,0,h+hoch-.05,h+hoch+.22,.016,'Gold',.01,n=5)
    t = Teil(q,-1.5,.2)
    rings(t,[eck(8,.5,-1.),eck(8,.5,3.05)],'Schlossputz',caps=False)
    rings(t,[eck(8,.505,2.95),eck(8,.57,3.),eck(8,.57,3.06)],'Kalkstein')
    for i in range(8):
        f = Teil(t,0.,0.,0.,i*pi/4)
        for z in (.6,1.5,2.4):
            fenster(f,0.,-.5,z,.15,.34,'Kalkstein')
    rings(t,[eck(8,.62,3.04),eck(8,.62,3.08),eck(8,.02,4.75)],'Biber braun')
    t.vertical(0,0,4.7,4.98,.016,'Gold',.01,n=5)
    p.draw('Neues Schloss',0,0,0)
    plan.reserve(*q.ort(0.,2.2)[:2],4.4,5.4,a,fixed=True)


def klosterkirche(x, d, a):
    """A friars' church in the north of the old town: long and plain, with a turret on the ridge instead of a tower."""
    p = city_parts()
    q = Teil(p,x,d,float(tal(d))-.05,a)
    w, L, E, F = 2.1,6.4,2.,4.2
    q.block(0.,L/2,(E-1.)/2,w,L,E+1.,'Putz sand')
    sattel(q,w,L,E,F-E,'Biber alt','Putz sand',.08,v=L/2)
    rahmen(q,0.,0.,.9,.5,1.7,.06,.04,'Kalkstein',5,'Fensterlicht')
    for u,h in ((-.42,.42),(-.14,.95),(.14,.95),(.42,.42)):
        rahmen(q,u,0.,2.75,.14,h,.03,.03,'Kalkstein',3,'Putz weiß')
    for s in (-1,1):
        f = Teil(q,0.,0.,0.,s*pi/2)
        for i in range(7):
            v = s*(.7+.82*i)
            rahmen(f,v,-w/2,.6,.28,1.15,.04,.03,'Kalkstein',4,'Fensterlicht' if i%3 == 0 else 'smoke')
            if i:
                f.block(v-s*.41,-w/2-.1,.5,.14,.22,2.2,'Kalkstein')
        gaube(f,s*1.6,-w/2+.25,E+.62,'Putz weiß','Biber alt')
        gaube(f,s*3.9,-w/2+.25,E+.62,'Putz weiß','Biber alt')
    lathe(q,0,2.3,[(F-.4,.24),(F+.75,.22)],'Schindel',6)
    lathe(q,0,2.3,[(F+.72,.33),(F+.78,.33),(F+1.9,.01)],'Haube',6)
    q.vertical(0,2.3,F+1.85,F+2.15,.015,'Gold',.01,n=5)
    p.draw('Klosterkirche',0,0,0)
    plan.reserve(*q.ort(0.,L/2)[:2],w+.6,L+1.,a,fixed=True)


pfeifturm(8.05,12.6,-.3)
schloss(11.15,13.9,-.34)
klosterkirche(-12.6,8.4,-.38)
# --- Houses of the old town -------------------------------------------------------------------------------------------
häuser = Random(1489)
FARBEN = ('Putz creme','Putz ocker','Putz rosa','Putz grün','Putz weiß','Putz gelb','Putz creme','Putz lachs','Putz grün','Putz sand','Putz ocker','Putz rosa','Putz blau')
ZIEGEL = 'Biber rot','Biber braun','Biber alt','Biber braun','Biber dunkel','Biber alt'
VORN = 'Putz gelb','Putz rosa','Putz grün','Putz ocker','Putz creme','Putz lachs','Putz blau'
LÄDEN = ('4f6b58','7b8f86','8a4f3f','5f6f7c','6b7f5a')


def fassade(f, w, y, n, ab, läden, achse=.44, fein=1, g=.44):
    """Windows in rows, some with shutters. ab is the first storey that can be seen."""
    m = max(2,round((w-.12)/achse))
    t = (w-.14)/m
    b, h = min(.18,.42*t), g*.56
    for i in range(ab,n):
        for j in range(m):
            u, z = (j-(m-1)/2)*t, i*g+.1+.16*g
            fenster(f,u,y,z,b,h,'Weißer Stuck',fein)
            if läden:
                for s in (-1,1):
                    tafel(f,u+s*(b/2+.058)-.036,u+s*(b/2+.058)+.036,z-.01,z+h+.01,y-.018,läden)


def schweifgiebel(q, a, y, h, k, m, stufen=False):
    """The outline of a baroque or a stepped gable that stands a little higher than the roof behind it."""
    if stufen:
        n = max(4,round(2*a/.36))
        for i in range(n):
            e = a*(1-i/n)+.03
            q.block(0,y,h+k*(i+.5)/n+.03,2*e,.1,k/n-.004,m)
            q.block(0,y,h+k*(i+1)/n+.04,2*e+.05,.13,.026,'Kalkstein')
        return
    rechts = [(1.,0.),(1.,.12),(.86,.2),(.74,.34),(.72,.44),(.58,.5),(.48,.62),(.46,.74),(.34,.8),(.3,.9),(.2,1.),(0.,1.07)]
    r = [(a*u,h+k*z) for u,z in rechts]
    polygon(q,r+[(-u,z) for u,z in reversed(r[:-1])],y-.05,.1,m)
    außen = r+[(-u,z) for u,z in reversed(r[:-1])]
    for (u,z),(v,w) in zip(außen,außen[1:]):
        q.tube((u,y,z+.01),(v,y,w+.01),.035,'Weißer Stuck',n=4)


def haus(p, x, d, a, w, l, n, k, putz, form='giebel', dach='Biber braun', läden=None, ab=0, seite=0, fein=1, rück=False):
    """A town house of n storeys, drawn at .44 m each and scaled by k. The gable or the eaves look to the front."""
    q = Teil(p,x,d,float(tal(d)),a,k)
    b, t, h = w/2, l/2, n*.44+.1
    rings(q,[rekt(b,t,-.6),rekt(b,t,h)],putz,caps=False)
    rings(q,[rekt(b+.008,t+.008,h-.08),rekt(b+.045,t+.045,h-.01)],'Weißer Stuck',caps=False)
    fassade(q,w,-t,n,ab,läden,.44,fein)
    for s in (1,-1) if seite == 2 else (seite,) if seite else ():
        fassade(Teil(q,0.,0.,0.,s*pi/2),l,-b,n,max(1,ab),None,.56,fein)
    if form == 'traufe':                            # the ridge runs along the street
        hoch = .66*l
        sattel(q,l,w,h,hoch,dach,putz,.07,pi/2)
        m = 1 if w < 1.5 else häuser.choice((2,2,3))
        for i in range(m):
            gaube(q,((i+.5)/m-.5)*(w-.25),-t*.72,h+.29*hoch,putz,dach)
        for s in (1,-1) if seite == 2 else (seite,) if seite else ():
            f = Teil(q,0.,0.,0.,s*pi/2)
            for u in (-.26,.26):
                fenster(f,u,-b,h+.16,.14,.23,'Weißer Stuck',fein)
            fenster(f,0.,-b,h+.52*hoch,.13,.2,'Weißer Stuck',fein)
    elif form == 'walm':
        hoch = .62*l
        walm(q,w,l,h-.01,hoch,dach,.09,steil=.7)
        for i in range(2 if w > 1.8 else 1):
            gaube(q,(i-.5)*.8 if w > 1.8 else 0.,-t+.1,h+.12,putz,dach)
    else:                                           # a steep gable to the street: plain, stepped or curved
        hoch = .9*w
        glatt = form == 'giebel'
        sattel(q,w,l,h,hoch,dach,putz,.07 if glatt else 0.)
        y = -t
        if not glatt:
            schweifgiebel(q,b,-t-.0,h,hoch,putz,form == 'stufen')
            y = -t-.05
        for z,us in ((.13,(-.24*w,0.,.24*w) if w > 1.5 else (-.19*w,.19*w)),(.47,(-.13*w,.13*w) if w > 1.5 else (0.,))):
            for u in us:
                fenster(q,u,y,h+z*hoch+.04,.15,.24,'Weißer Stuck',fein)
        if w > 1.5:
            fenster(q,0.,y,h+.72*hoch,.11,.16,'Weißer Stuck',fein)
        for s in (-1,1):
            if häuser.random() < .55:
                gaube(q,s*b*.66,-.1*l+häuser.uniform(-.2,.2),h+.3*hoch,putz,dach,s*pi/2)
    for i in range(1+(w > 1.9)):
        u, v = (häuser.uniform(.25,.6)*häuser.choice((-1,1)) if i == 0 else 0.)*b, häuser.uniform(.0,.5)*t
        q.block(u,v,h+.72*hoch,.2,.17,.8,'Schornstein')
        q.block(u,v,h+.72*hoch+.41,.25,.22,.045,'Kalkstein')
    return q


def größe(d):
    """The scale of a house. The first rows stand closer to the viewer and are drawn larger."""
    return .84+.4*max(0.,(GRENZE-d)/22.)**1.4


for x,d in ((-3.2,-.8),(-2.4,1.6),(-1.6,4.),(-.8,6.4),(.0,8.6),(.7,10.6)):        # the street from the gate to the minster stays open
    plan.reserve(x,d,1.5,2.5,-.3,fixed=True)
bauten = []
for o in (2.1,5.1,7.8,10.2,12.4,14.5,16.5,18.4,20.2,22.):
    s = .6
    while s < MAUER.lang-.6:
        x, d, a = MAUER.bei(s,o)
        k = größe(d)
        w, l = häuser.choice((1.35,1.5,1.7,1.9,2.2)), häuser.uniform(1.9,2.2)
        x, d, a = MAUER.bei(s+.5*w*k,o)
        if d < GRENZE-1. and x < 14. and sicht(x,d,2.) and plan.fits(x,d,w*k-.02,l*k+.3*k,a) and DONAU_N.nah(x,d)[0] > 1.6 and MAUER.nah(x,d)[0] > .8+l*k/2:
            plan.reserve(x,d,w*k-.02,l*k,a,fixed=True)
            bauten.append((o,x,d,a+häuser.uniform(-.04,.04),w,l,k))
            s += w*k+(.35 if häuser.random() < .25 else .03)
        else:
            s += .4
for reihe in sorted({b[0] for b in bauten}):
    p = city_parts()
    letzte = None
    for o,x,d,a,w,l,k in bauten:
        if o == reihe:
            n = häuser.choice((3,4,3,4) if d < 5. else (3,3,2,3))
            vorn = o < 6.
            form = häuser.choice(('giebel','giebel','schweif','giebel','stufen') if vorn else ('giebel','giebel','giebel','stufen','schweif','schweif','traufe') if w < 1.8 else ('giebel','giebel','schweif','stufen','traufe','walm'))
            putz = häuser.choice([f for f in (VORN if vorn else FARBEN) if f != letzte])
            letzte = putz
            haus(p,x,d,a,w,l,n,k,putz,form,häuser.choice(ZIEGEL),häuser.choice(LÄDEN) if häuser.random() < .45 else None,1 if d < 0. else 2,1 if x < 0 else -1)
    p.draw(f'Altstadt • Zeile {reihe:.0f}',0,0,0)
print('Häuser',len(bauten))
for name in ('Putz creme','Putz ocker','Putz rosa','Putz grün','Putz weiß','Putz gelb','Putz lachs','Putz sand','Putz blau','Biber rot','Biber braun','Biber dunkel','Biber alt','Münsterdach','Münsterziegel','Schlossputz','Schornstein','Weißer Stuck','Kalkstein'):
    bd._fade(material(name),(1.,0.,34.,.15),.06)    # the first haze lies over the old town

# --- The new town, the river plain and the hills ----------------------------------------------------------------------
group('30  •  Ingolstadt und die Donauebene')
ferne = Random(1828)


def fabrik():
    """The car factory north of the town: long white halls, and a train of new cars on its way out."""
    platz = Teil(None,-22.6,46.5,0.,.13)
    for i,(X,Y,w,l,h) in enumerate(((-5.4,0.,9.2,3.,1.05),(4.6,.4,9.8,3.2,1.2),(-3.4,4.2,12.,3.,1.4),(7.6,4.6,7.6,3.,1.15))):
        b, x, y = city_parts(), 0., 0.
        b.block(x,y,h/2,w,l,h,'fbfbf6')
        b.block(x,y-l/2-.012,.62*h,w-.3,.02,.2*h,'cool')
        b.block(x,y-l/2-.012,.16*h,w-.2,.02,.24*h,'b9c2c8')
        n = round(w/1.1)
        for i in range(n):                          # skylights
            u = x+(i-(n-1)/2)*w/n
            b.add([(u-.36,y-.44*l,h),(u+.3,y-.44*l,h),(u-.36,y-.44*l,h+.24),(u-.36,y+.44*l,h),(u+.3,y+.44*l,h),(u-.36,y+.44*l,h+.24)],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5)],'e6ebec')
        if i in (0,2):
            b.vertical(-w/2-.4,.6,-.3,2.7,.13,'e9e6df',.1,n=8)
            b.vertical(-w/2-.4,.6,2.3,2.55,.14,'c2503a',.135,n=8)
        x, d, _ = platz.ort(X,Y)
        bd.put(b,f'Autofabrik • Halle {i+1}',x,d,float(stadt.ground(x,d-1.4))-.06,.13,haze=.13)
    for i in range(14):
        b, x = city_parts(), 0.
        if i == 13:
            b.block(x,0,.42,1.5,.46,.6,'c23a2c')
            b.block(x,0,.76,1.1,.4,.12,'e9e6df')
            b.block(x+.755,0,.55,.02,.36,.2,'cool')
        for z in (.2,.56) if i < 13 else ():
            b.block(x,0,z,1.52,.44,.05,'8d969b')
            for j in range(3):
                m = ferne.choice(('c8342c','e9ebec','3a5f92','2c2f33','c9ced2','d98a2f','c8342c','f3f3ef'))
                b.block(x-.5+.5*j,0,z+.1,.42,.34,.13,m)
                b.block(x-.52+.5*j,0,z+.2,.24,.3,.08,'cool')
        for u in (-.74,0.,.74) if i < 13 else ():
            for v in (-.21,.21):
                b.block(x+u,v,.5,.035,.035,.62,'b9c2c8')
        x, d, _ = platz.ort(-10.6+1.62*i,-4.2)
        bd.put(b,f'Zug mit neuen Autos • {i+1:02d}',x,d,float(stadt.ground(x,d))+.03,.13,haze=.1,scale=1.06)


def raffinerie(x, d):
    """Silver columns, tanks and stacks on the plain, one of them with a small flame."""
    b = city_parts()
    for u,v,r,h in ((-1.9,.2,.17,2.7),(-1.35,-.2,.13,2.1),(-.7,.3,.2,3.3),(.35,-.1,.15,2.5),(1.75,.2,.17,2.9)):
        lathe(b,u,v,[(0.,1.25*r),(.3,r),(h-.25,.94*r),(h-.06,.55*r),(h,.06)],'dfe5e8',10)
        for i in range(3):                          # landings round the column
            z = h*(.38+.22*i)
            lathe(b,u,v,[(z,1.45*r),(z+.04,1.45*r)],'8d999f',10)
        b.tube((u+1.15*r,v-.1,.2),(u+1.15*r,v-.1,h-.2),.025,'9aa5ab',n=4)
    for u in (-1.6,-.2,1.05):                       # pipe racks between them
        b.block(u,-.55,.62,1.1,.3,.05,'9aa5ab')
        b.block(u,-.55,.42,1.1,.3,.04,'c3ccd0')
        for e in (-.45,.45):
            b.block(u+e,-.55,.31,.05,.3,.62,'8d999f')
    for u,v,r,h in ((-4.3,-.2,.62,.55),(-3.1,.4,.55,.6),(3.1,-.1,.62,.55),(4.4,.3,.62,.5),(3.7,1.4,.55,.55),(-3.7,1.5,.6,.5)):
        lathe(b,u,v,[(0.,r),(h,r),(h+.12,.06)],'eef1ef',14)
    for u in (2.35,-2.5):
        lathe(b,u,-.9,[(.1,.08),(.18,.24),(.38,.34),(.58,.24),(.68,.05)],'e4e9ea',10)
    U, V, H = -1.05,.9,3.2                          # the flare
    b.tube((U,V,0.),(U,V,H),.05,'c9d0d3',.04,6)
    ebene_ = float(stadt.ground(x,d) if d < 66. else ebene.ground(x,d))
    k = 1.3
    bd.put(b,'Raffinerie',x,d,ebene_-.03,.1,haze=.16,paint=d > 58.,scale=k)
    f = city_parts()
    lathe(f,0,0,[(0.,.035),(.12,.11),(.3,.1),(.5,.045),(.72,.004)],'Fackel',7)
    c, s = cos(.1), sin(.1)
    bd.put(f,'Fackel der Raffinerie',x+k*(U*c-V*s),d+k*(U*s+V*c),ebene_+k*(H-.03)-.03,0.,paint=d > 58.,scale=k)
    for u,v,h in ((-3.5,1.2,5.2),(-6.1,1.9,4.4)):
        bd.put(bd.chimney(h,r=.12),f'Schlot {h:.0f}',x+u*c-v*s,d+u*s+v*c,ebene_-.03,0.,haze=.2,paint=d > 58.)


def pappeln(name, linie, abstand, h, haze, wo=None):
    """A row of poplars along points (x, d)."""
    b = city_parts()
    weg = bd._walk(linie,abstand)
    for x,d,*_ in weg:
        if wo and not wo(x,d):
            continue
        k, r = h*ferne.uniform(.82,1.12), .13*h*ferne.uniform(.85,1.1)
        z = float(stadt.ground(x,d) if d < 66. else ebene.ground(x,d))
        x, d = x+ferne.uniform(-.1,.1), d+ferne.uniform(-.1,.1)
        b.vertical(x,d,z-.05,z+.16*k,.018*h,'6d5a45',n=4)
        lathe(b,x,d,[(z+.1*k,.35*r),(z+.26*k,.92*r),(z+.5*k,r),(z+.76*k,.68*r),(z+k,.05*r)],ferne.choice(('5f7d3f','6b8a45','557239')),7,ferne.uniform(0.,1.))
    fern = weg[len(weg)//2][1] > 58.
    bd.put(b,name,0.,0.,0.,haze=haze,paint=fern)


def hopfen(name, x, d, w, l, a, haze, h=1.5):
    """A hop garden in May: high poles, a net of wires, and the young vines climbing up their strings."""
    b = city_parts()
    q = Teil(b,x,d,0.,a)
    z = lambda u,v: float(ebene.ground(*q.ort(u,v)[:2]) if q.ort(u,v)[1] > 66. else stadt.ground(*q.ort(u,v)[:2]))
    nu, nv = round(w/.95), round(l/1.3)
    U, V = [-w/2+w*i/nu for i in range(nu+1)], [-l/2+l*i/nv for i in range(nv+1)]
    for u in U:
        for v in V:
            b.tube((*q.ort(u,v)[:2],z(u,v)-.05),(*q.ort(u,v)[:2],z(u,v)+h),.028,'8a7358',n=4)
        b.tube((*q.ort(u,V[0])[:2],z(u,V[0])+h-.02),(*q.ort(u,V[-1])[:2],z(u,V[-1])+h-.02),.012,'8d8878',n=3)
        for i in range(round(l/.3)):                # vines
            v = -l/2+.15+.3*i
            t = h*ferne.uniform(.45,.8)
            b.tube((*q.ort(u,v)[:2],z(u,v)-.02),(*q.ort(u+.08,v)[:2],z(u,v)+t),.05,ferne.choice(('6f9a3f','7faa48','5f8a38')),.018,3)
    for v in V:
        b.tube((*q.ort(U[0],v)[:2],z(U[0],v)+h),(*q.ort(U[-1],v)[:2],z(U[-1],v)+h),.012,'8d8878',n=3)
    bd.put(b,name,0.,0.,0.,haze=haze,paint=d > 58.)


leuchten('Fackel','ffb04a','ff9a3c',day=1.2,evening=2.2,dusk=3.,night=3.4,dawn=2.)
stadt.hill(-26.,46.,15.,1.,8.5)                    # the land rises a little under the factory
am_fluss = lambda x,d,m=.9: DONAU_N.nah(x,d)[0] > m or DONAU_S.nah(x,d)[0] < -m
fabrik()
raffinerie(-9.9,64.5)


def donau():
    """The bridges, the quay of the old town and the round tower of the fortress in the park on the far bank."""
    b = bd.bridge(8.6,.9,'beam',width=.95,tone='e4e2da',stone='d8d3c6',deck=.8,spans=3,lights=False)
    x0, d0, x1, d1 = 14.6,13.6,22.6,12.5
    bd.put(b,'Donaubrücke',(x0+x1)/2,(d0+d1)/2,float(tal(13.))+PEGEL+.02,atan2(d1-d0,x1-x0),haze=.03)
    p, a = city_parts(), atan2(d1-d0,x1-x0)
    for s,lang in ((1,3.6),(-1,1.6)):               # ramps from its ends down to the banks
        q = Teil(p,(x0+x1)/2+s*4.29*cos(a),(d0+d1)/2+s*4.29*sin(a),float(tal(13.)),a+(pi if s < 0 else 0.))
        z = PEGEL+.02+.752
        for v,m in ((-.475,'Kalkstein'),(.475,'Kalkstein')):
            e = [(0.,v,-.3),(lang,v,-.3),(lang,v,.02),(0.,v,z)]
            q.face(e if v < 0 else e[::-1],m)
        q.face([(0.,-.475,z),(lang,-.475,.02),(lang,.475,.02),(0.,.475,z)],'8b8983')
        q.face([(0.,.475,-.3),(0.,-.475,-.3),(0.,-.475,z),(0.,.475,z)][::-1],'Kalkstein')
    p.draw('Brückenrampen',0,0,0)
    b = bd.bridge(8.4,.95,'beam',width=.8,tone='d9d8d2',stone='cfcabf',deck=.8,spans=3,lights=False)
    bd.put(b,'Zweite Donaubrücke',18.6,37.,float(tal(37.))+PEGEL+.02,-.08,haze=.12)
    p = city_parts()
    q = Teil(p,22.3,17.4,float(tal(17.4))-.05,.3)       # the tower: brick over a stone foot, two rows of gun slits, a low cone
    lathe(q,0,0,[(-.6,1.72),(.4,1.66),(.46,1.56)],'Kalkstein',28,caps=False)
    lathe(q,0,0,[(.4,1.55),(2.,1.52)],'Münsterziegel',28,caps=False)
    lathe(q,0,0,[(1.14,1.545),(1.17,1.6),(1.23,1.6),(1.26,1.545)],'Kalkstein',28,caps=False)
    lathe(q,0,0,[(1.96,1.53),(2.02,1.64),(2.14,1.64),(2.16,1.58)],'Kalkstein',28)
    lathe(q,0,0,[(2.14,1.5),(2.2,1.5),(2.75,.28),(2.8,.2)],'Haube',28)
    lathe(q,0,0,[(2.76,.22),(2.98,.22),(3.14,.02)],'Haube',10)
    for i in range(14):
        f = Teil(q,0.,0.,0.,tau*i/14)
        for z in (.62,1.42):
            arch(f,0.,-1.575,z,.2,.34,.1,'Schatten',5)
            arch(f,0.,-1.568,z-.03,.3,.42,.15,'Kalkstein',5)
    p.draw('Rundturm der Festung',0,0,0)


ferner = material('Glacis').copy()                  # the banks downstream lie under the same haze as the town
ferner.name = 'Uferwiese in der Ferne'
bd._fade(ferner,(17.6,.04,58.,.32),.1)
for linie,k,ort,grenze in ((DONAU_N,1,(15.4,17.),(19.1,57.6)),(DONAU_S,-1,(20.2,17.),(23.2,57.6))):
    profil = [(-.4,-.7,0),(.15,-.42,0),(.9,-.05,0),(2.8,-.05,0),(5.4,-.05,0)]
    profil = [(k*o,z,0) for o,z,_ in profil][::k]
    a, b = linie.nah(*ort)[1], linie.nah(*grenze)[1]
    merkmale(matte('Bank',linie,a,b,profil,[ferner],1.2),-9.)
    merkmale(matte('Valley • Uferwiese',linie,b,linie.lang-.4,profil,[ferner],1.2),-9.)      # from here on the distance is painted
donau()
bd.put(bd.ship(2.7,'ferry',hull='2f6b8f',tone='fbfaf4'),'Ausflugsschiff',21.4,4.7,float(tal(4.7))+PEGEL-.1,2.25,flood=.1)
stadt.reserve(-22.4,44.,26.,13.,.13)
stadt.reserve(-9.9,64.5,12.,6.,.1)
stadt.reserve(18.6,37.,9.,1.4,-.08)
stadt.reserve(22.3,17.4,5.,5.)
stadt.reserve(26.,18.6,9.,3.4)
stadt.fill(kinds=lambda x,d: 'field' if 32. < d < 45. and x < -4. else häuser.choice(('field','park','copse','villas')) if x < -11. and d < 58. else häuser.choice(('park','park','copse')) if x > 20. and d < 36. else häuser.choice(('old',)*9+('park',)) if d < 33. else häuser.choice(('quarter','quarter','villas','park','quarter')) if d < 48. else häuser.choice(('quarter','villas','estate','park','villas','copse')),
           where=am_fluss,fit=True,walls=('f3e4c2','ecc488','e9b9a4','f5efe2','c6d6b2','e6d2ae','eef0ea'),roofs=('b0654b','9a6048','b8705a','8a5647','a86048'),old=('gable','gabled','gabled'),trees=('6f8f45','809f50','5f7f3f','8aa656'),leafy=1.4,lamps=4,lit=.3)
hopfen('Hopfengarten',17.2,75.,6.6,7.8,.2,.26)
hopfen('Hopfengarten im Norden',-20.4,74.,8.6,7.8,.2,.26)
hopfen('Hopfengarten in der Hallertau',29.,82.,7.6,9.1,.2,.3)
for x,d,w,l in ((17.2,75.,8.4,9.4),(-20.4,74.,10.4,9.4),(29.,82.,9.2,10.6)):
    ebene.reserve(x,d,w,l,.2)
for i,(x,d,h,a) in enumerate(((9.6,84.,2.3,-.7),(-25.5,88.,2.2,.8),(-13.,92.,2.4,-.6),(24.,101.,2.3,.7),(3.,104.,2.2,-.8),(-34.,112.,2.3,.6),(14.,122.,2.2,.7),(-6.,124.,2.2,-.7))):
    ebene.put(bd.church(h,1,wall='f6efe0',trim='efe4cf',roof='a65a41',cap='copper',head='onion',nave=.8),x,d,a,name=f'Dorfkirche {i+1}',haze=.2+.0025*(d-66.))
fernufer = material('Glacis').copy()                # the river goes on through the plain and bends away to the south
fernufer.name = 'Ufer in der Ebene'
bd._fade(fernufer,(66.,.32,110.,.46),.1)
FERNLAUF = Linie([(22.2,60.),(23.,67.4),(24.2,74.),(27.2,82.),(32.,90.),(39.,97.),(48.,103.)],1.2)
for name,m,b,z in (('Valley • Ufer der Donau',fernufer,3.,.05),('Valley • Donau',donauwasser,2.05,.09)):
    weg = [w for w in FERNLAUF.weg(0.,None,1.2) if w[1] > 66.4]
    vs = [xyz(x-sin(a)*o,d+cos(a)*o,float(ebene.ground(x,d))+z) for x,d,a in weg for o in (-b,b)]
    ob = mesh(name,vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(weg)-1)],m,True)
    if m is fernufer:
        merkmale(ob,-9.)
pflanzen = ebene.tree
ebene.tree = lambda x,d,r,z=None: None if abs(FERNLAUF.nah(x,d)[0]) < 2.4+r else pflanzen(x,d,r,z)      # no hedges in the water
for x,d,a in FERNLAUF.weg(6.,None,3.):
    if d > 66.:
        ebene.reserve(x,d,3.4,7.,a)
ebene.fill(kinds=lambda x,d: häuser.choice(('field',)*8+('copse','village')) if am_fluss(x,min(d,67.)) else None,paving='93905a',lamps=0,glow=.12,roofs=('b0604a','96543f'),walls=('f3eadb','ead7b6'),trees=('6f8f45','7f9c50','5f7f3f'),crops=('9fbb55','f0d23c','7fa548','c9b060','f3d848','86ad4c','b4c667'))
pappeln('Pappeln am Fluss',[(14.6,30.),(15.3,44.),(17.2,56.)],1.05,1.75,.12)
pappeln('Pappeln am anderen Ufer',[(22.4,27.),(22.6,38.),(24.4,54.)],1.1,1.7,.12)
pappeln('Pappeln in der Ebene',[(-29.,69.),(-15.,71.5),(-5.,70.)],1.15,1.6,.24)
pappeln('Pappeln hinter dem Schloss',[(8.,69.),(16.,68.5)],1.1,1.6,.24)
pappeln('Ferne Pappeln',[(-22.,97.),(-9.,101.),(4.,99.)],1.4,1.7,.34)
pappeln('Ferne Pappeln im Süden',[(18.,95.),(33.,99.)],1.4,1.7,.34)
bd.hills('Fränkische Alb',[(-40,1.3),(-30,1.75),(-22,1.9),(-15,2.05),(-9,1.75),(-3,1.4),(3,1.2),(9,1.05),(15,1.1),(22,1.),(30,1.1),(40,1.)],d=214.,foot=HORIZONT-.002,haze=.56,sky=.3,seed=4,detail=.6)
bd.hills('Köschinger Forst',[(-40,.8),(-30,1.05),(-22,1.2),(-16,.95),(-11,1.1),(-6,.8),(-1,.5),(5,.35),(11,.42),(17,.34),(24,.42),(40,.36)],d=186.,foot=HORIZONT-.001,haze=.38,sky=.16,seed=5,detail=.6,canopy=.1)
bd.hills('Auwald',[(-40,.05),(-20,.08),(-8,.12),(0,.24),(6,.34),(12,.38),(18,.34),(24,.38),(40,.32)],d=158.,foot=HORIZONT+.001,haze=.26,sky=.08,seed=6,detail=.65,canopy=.14)

# --- Plants -----------------------------------------------------------------------------------------------------------
grün, auf = Random(1809), xyz(0,0,1)-xyz(0,0,0)
laub = Batch([foliage('Laub '+h,h) for h in ('2f4e2a','487234','668a3c','89ae4b','a8c55b','35522c','4e7436','6b9742','fbf3ea','46602f','688641','88a353','a9bd66','81a35c','8e9f45','eb9fb0')])
blüte = Batch([foliage('Blüte '+h,h) for h in ('47743c','cf3034','f3b8c4','fcf4e8','e8728f','f6c55a','f08a5c','8e2036','7d56a4')])
holz = city_parts()
LINDE, KASTANIE, WEIDE, ESCHE = (1,2,3,4), (5,6,7,3), (9,10,11,12), (1,2,3,13)
ROT, ROSÉ, WEISS, ROSA, GELB, LACHS, DUNKELROT, LILA = range(1,9)


def baum(x, d, z, h, ton=LINDE, weit=1., äste=30, n=9, blatt=.76, stamm=.3, kerzen=0, rot=False):
    """A broadleaf tree. kerzen is the number of upright candles on each branch of a flowering chestnut, white or pink."""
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
        for _ in range(kerzen if j%3 or t > .7 else 0):       # candles stand among the outermost leaves
            b, u = a+grün.uniform(-1.1,1.1), grün.uniform(.25,.85)
            p = xyz(*c)+xyz(cos(b),sin(b),0)*k*weit*.86*sqrt(1-.8*u*u)+auf*k*.86*u
            hoch = auf*grün.uniform(.045,.062)*h
            for q in (xyz(-sin(b),cos(b),0),xyz(cos(b),sin(b),0)):
                q = q*.0125*h
                laub.face([p-q*.7,p+q*.7,p+q+hoch*.3,p+hoch,p-q+hoch*.3],15 if rot else 8)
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

# --- People and small things ------------------------------------------------------------------------------------------
KLEIDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
MIEDER = ('b8362f','2f6b9c','3f7a4f','7d3f6d','c9503f','2c5f86')
HEMD = ('f7f3ea','f7f3ea','c9dcec','e8b3a8','f7f3ea','d5e3c8')
WUCHS = .64                                         # how tall people are here


def kopf(q, u, v, z, h, hut=None):
    """Neck, head and hair, or a green hat with a brim."""
    q.vertical(u,v,z,z+.15*h,.06*h,'Haut',.08*h,n=6)
    if hut:
        q.vertical(u,v,z+.115*h,z+.13*h,.125*h,hut,n=8)
        q.vertical(u,v,z+.13*h,z+.21*h,.082*h,hut,.05*h,n=6)
    else:
        q.vertical(u,v,z+.1*h,z+.195*h,.092*h,wurf.choice(HAAR),.055*h,n=6)


def arm(q, u, v, z, r, zu, m):
    """An arm from a shoulder to the point zu."""
    q.tube((u,v,z),zu,r,m,.8*r,4)
    q.vertical(zu[0],zu[1],zu[2]-.8*r,zu[2]+1.2*r,1.05*r,'Haut',n=4)


def gast(q, u, v, z, seite, krug=False, h=WUCHS):
    """Someone on a bench. The table lies on the side of seite."""
    frau = wurf.random() < .5
    if frau:
        m = wurf.choice(MIEDER)
        q.vertical(u,v,z-.06*h,z+.12*h,.2*h,m,.13*h,n=7)
        q.vertical(u,v,z+.12*h,z+.33*h,.105*h,m,.13*h,n=6)
        q.vertical(u,v,z+.31*h,z+.41*h,.17*h,'Tuch weiß',.1*h,n=6)
        kopf(q,u,v,z+.4*h,h)
    else:
        m = wurf.choice(HEMD)
        q.vertical(u,v,z-.04*h,z+.09*h,.14*h,'Leder',.13*h,n=6)
        q.vertical(u,v,z+.08*h,z+.41*h,.125*h,m,.15*h,n=6)
        kopf(q,u,v,z+.4*h,h,wurf.choice((None,None,'3f5a3c','4a4238')))
    if krug:
        arm(q,u+.13*h,v,z+.34*h,.042*h,(u+seite*.3*h,v+.08*h,z+.24*h),'Tuch weiß' if frau else m)


def steht(q, u, v, z, wer, h=WUCHS, dreh=0., hebt=None):
    """Someone who stands and looks towards -v: 'frau' in a dirndl, 'mann' in leather breeches. hebt is the point the right hand holds."""
    f = Teil(q,u,v,z,dreh)
    if wer == 'frau':
        m, s = wurf.choice(MIEDER), wurf.choice(('Tuch weiß','Tuch weiß','e9c9c2','c9dcec'))
        for e in (-1,1):
            f.tube((e*.05*h,0,0),(e*.05*h,0,.24*h),.035*h,'Haut',n=4)
        f.vertical(0,0,.15*h,.52*h,.25*h,m,.085*h,n=9)
        f.face([(-.11*h,-.235*h,.17*h),(.11*h,-.235*h,.17*h),(.05*h,-.1*h,.51*h),(-.05*h,-.1*h,.51*h)],s)      # the apron
        f.vertical(0,0,.5*h,.73*h,.085*h,m,.12*h,n=6)
        f.vertical(0,0,.71*h,.81*h,.165*h,'Tuch weiß',.09*h,n=6)
        kopf(f,0,0,.8*h,h)
        ärmel = 'Haut'
    else:
        ärmel = wurf.choice(HEMD)
        for e in (-1,1):
            f.tube((e*.065*h,e*.03*h,0),(e*.055*h,0,.27*h),.045*h,'Tuch weiß',n=5)
            f.tube((e*.058*h,0,.25*h),(e*.045*h,0,.49*h),.068*h,'Leder',n=5)
        f.vertical(0,0,.47*h,.8*h,.115*h,ärmel,.15*h,n=6)
        for e in (-1,1):
            f.tube((e*.05*h,-.125*h,.48*h),(e*.075*h,-.135*h,.78*h),.014*h,'Leder',n=3)
        kopf(f,0,0,.8*h,h,wurf.choice(('3f5a3c','3f5a3c',None)))
    for e in (-1,1):
        hand = (e*.24*h,-.06*h,.46*h) if hebt is None or e < 0 else hebt
        f.tube((e*.14*h,0,.75*h),hand,.036*h,ärmel,.03*h,4)
    return f


def krug(p, x, d, z, r=.035):
    """A litre of beer."""
    p.vertical(x,d,z,z+.1,r,'Bier',n=6)
    p.vertical(x,d,z+.1,z+.128,1.06*r,'Tuch weiß',n=6)


def tafelrunde(p, x, d, a, plätze=9, l=3.3, voll=.86):
    """A long table between two benches with its guests, their beer and pretzels."""
    q = Teil(p,x,d,0.,a,1.09)
    q.block(0,0,.285,.34,l,.03,'Lack holz')
    for v in (-.36*l,-.02*l,.35*l):
        q.block(0,v,.14,.26,.05,.27,'Holz')
    for s in (-1,1):
        q.block(s*.36,0,.17,.15,l,.028,'Lack holz')
        for v in (-.4*l,.03*l,.41*l):
            q.block(s*.36,v,.08,.12,.05,.16,'Holz')
        for i in range(plätze):
            if wurf.random() < voll:
                gast(q,s*.36,(i-(plätze-1)/2)*l/plätze+wurf.uniform(-.02,.02),.19,-s,wurf.random() < .4)
    for i in range(plätze):
        krug(q,wurf.choice((-.09,.09)),(i-(plätze-1)/2)*l/plätze+wurf.uniform(-.07,.07),.3)
        if i%3 == 1:
            lathe(q,wurf.uniform(-.04,.04),(i-(plätze-1)/2)*l/plätze+.16,[(.3,.07),(.33,.065)],'b9702f' if i%2 else 'Tuch weiß',7)


def schirm(p, x, d, z, r=1., h=1.5, m='Tuch blau', n=10):
    """A big parasol in white and blue."""
    p.vertical(x,d,z,z+h,.025,'Holz',n=5)
    kante = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.26) for i in range(n)]
    for i in range(n):
        a, b, t = kante[i], kante[(i+1)%n], m if i%2 else 'Tuch weiß'
        p.face([a,b,(x,d,z+h+.08)],t)
        p.face([b,a,(x,d,z+h+.055)],t)
        p.face([(*a[:2],a[2]-.09),(*b[:2],b[2]-.09),b,a],'Tuch weiß' if i%2 else m)


LAMPIONS = 'Lampion rot','Lampion gelb','Lampion blau','Lampion weiß','Lampion grün'


def lichterkette(p, a, b, durchhang=.34, abstand=.42):
    """A string of paper lanterns between two points."""
    n = max(4,round(hypot(b[0]-a[0],b[1]-a[1])/abstand))
    seil = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,a[2]+(b[2]-a[2])*i/n-4*durchhang*(i/n)*(1-i/n)) for i in range(n+1)]
    zug(p,seil,.009,'Dunkel',3)
    for i,(x,d,z) in enumerate(seil[1:-1]):
        lathe(p,x,d,[(z-.2,.03),(z-.17,.07),(z-.1,.088),(z-.04,.07),(z-.012,.03)],LAMPIONS[(i+round(3*a[0]))%5],7)


def bank(p, x, d, z, dreh, gäste=0, m='Lack grün'):
    """A park bench that looks along +v of its own axes."""
    q = Teil(p,x,d,z,dreh)
    for u in (-.42,.42):
        q.block(u,0,.11,.05,.26,.22,'Eisen')
        q.block(u,-.15,.31,.045,.04,.36,'Eisen')
    for i in range(3):
        q.block(0,-.09+.095*i,.235,1.1,.075,.03,m)
    for i in range(2):
        q.block(0,-.165,.36+.1*i,1.1,.03,.075,m)
    for i in range(gäste):
        gast(q,(i-(gäste-1)/2)*.36,.0,.26,1)


def rad(p, x, d, z, a, m, fahrer=None, k=1.35):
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


def leib(q, schnitte, m, n=8):
    """A body along u, lofted through upright ellipses (u, height of the middle, half width, half height)."""
    rings(q,[[(u,w*cos(tau*(i+.5)/n),z+h*sin(tau*(i+.5)/n)) for i in range(n)] for u,z,w,h in schnitte],m)


def walze(q, u, z, v0, v1, r, m, n=12, r1=None):
    """A disc or a drum that lies across, with its axis along v."""
    rings(q,[[(u+r*sin(tau*i/n),v0,z+r*cos(tau*i/n)) for i in range(n)],[(u+(r1 or r)*sin(tau*i/n),v1,z+(r1 or r)*cos(tau*i/n)) for i in range(n)]],m)


def fass(q, u, v, z, r=.17, l=.56):
    """A barrel that lies across."""
    for (a,ra),(b,rb),m in zip(((-.5,.8),(-.34,.94),(-.28,.97),(.0,1.),(.28,.97),(.34,.94)),((-.34,.94),(-.28,.97),(0.,1.),(.28,.97),(.34,.94),(.5,.8)),('Lack holz','Eisen','Lack holz','Lack holz','Eisen','Lack holz')):
        walze(q,u,z,v+a*l,v+b*l,ra*r,m,12,rb*r)
    walze(q,u,z,v-.515*l,v-.49*l,.66*r,'Holz hell',10)


def wagenrad(q, u, v, z, r, speichen='Tuch gelb', felge='Lack rot'):
    """A spoked wheel in the plane v."""
    n = 14
    for s in (-1,1):
        for i in range(n):
            a, b = tau*i/n, tau*(i+1)/n
            e = [(u+r*k*cos(w),v+s*.025,z+r*k*sin(w)) for w,k in ((a,1.),(b,1.),(b,.84),(a,.84))]
            q.face(e if s < 0 else e[::-1],felge)
    for i in range(n):
        a, b = tau*i/n, tau*(i+1)/n
        q.face([(u+r*cos(a),v+.025,z+r*sin(a)),(u+r*cos(b),v+.025,z+r*sin(b)),(u+r*cos(b),v-.025,z+r*sin(b)),(u+r*cos(a),v-.025,z+r*sin(a))][::-1],'Eisen')
    for i in range(10):
        a = tau*(i+.5)/10
        q.tube((u,v,z),(u+.86*r*cos(a),v,z+.86*r*sin(a)),.016,speichen,n=4)
    walze(q,u,z,v-.05,v+.05,.05,'Eisen',8)


def pferd(q, u, v, fell='8a5232', mähne='ecdcb4', k=1., schritt=1):
    """A heavy horse in harness that looks along +u."""
    f = Teil(q,u,v,0.,0.,k)
    leib(f,[(-.47,.6,.05,.07),(-.41,.61,.12,.13),(-.26,.6,.15,.165),(-.04,.58,.14,.155),(.16,.6,.14,.16),(.28,.63,.12,.15),(.36,.65,.07,.1)],fell,10)
    f.tube((.24,0,.68),(.45,0,.99),.13,fell,.072,8)
    f.tube((.41,0,1.),(.6,0,.86),.075,fell,.045,7)
    f.tube((.585,0,.875),(.63,0,.83),.05,'5d3a28',.04,6)
    f.tube((.47,0,.985),(.585,0,.9),.03,mähne,.02,4)          # the blaze
    for s in (-1,1):
        f.tube((.4,s*.035,1.04),(.4,s*.045,1.13),.02,fell,.004,4)
        for a,lauf in ((.24,s*schritt),(-.32,-s*schritt)):
            knie, huf = a+.07*lauf+.02, a+.03*lauf
            f.tube((a,s*.08,.56),(knie,s*.075,.31),.062,fell,.038,6)
            f.tube((knie,s*.075,.31),(huf,s*.075,.09),.036,fell,.032,6)
            f.tube((huf,s*.075,.15),(huf+.01,s*.075,0.),.034,mähne,.06,6)
    for i in range(7):                              # mane and tail
        t = i/6
        f.tube((.2+.23*t,0,.78+.27*t),(.13+.23*t,.055*(-1)**i,.7+.26*t),.034,mähne,.012,4)
    f.tube((-.46,0,.69),(-.55,0,.52),.035,mähne,.045,5)
    f.tube((-.55,0,.53),(-.54,0,.22),.045,mähne,.015,5)
    for i in range(12):                             # the collar with its gilt tips
        w = [tau*j/12 for j in (i,i+1)]
        e = [(.3-.09*sin(t),.135*cos(t),.68+.2*sin(t)) for t in w]
        f.tube(e[0],e[1],.032,'Lack rot',n=5)
    for s in (-1,1):
        f.tube((.2,s*.05,.89),(.17,s*.09,1.02),.018,'Gold',.012,4)
        f.tube((.28,s*.14,.62),(-.62,s*.17,.52),.014,'Dunkel',n=4)
    for t in (0.,-.28):
        zug(f,[(t,-.15,.6),(t,-.1,.735),(t,.0,.765),(t,.1,.735),(t,.15,.6)],.014,'Dunkel',4)
    zug(f,[(.3,0,.92),(-.02,0,.78),(-.3,0,.8),(-.44,0,.69)],.013,'Lack rot',4)


def paar(p, x, d, a, h=.68):
    """A dancing couple, hand in hand."""
    q = Teil(p,x,d,0.,a)
    f = steht(q,0.,-.17,0.,'mann',h,pi,(.2*h,-.3*h,.72*h))
    g = steht(q,0.,.17,0.,'frau',h,0.,(.2*h,-.3*h,.72*h))
    for s in (-1,1):
        q.tube((s*.2*h,-.17+.02,.7*h),(s*.2*h,.17-.02,.7*h),.03*h,'Tuch weiß',n=4)


def brauereiwagen(p, x, d, a):
    """The brewer's cart: two rows of barrels on a painted wagon behind two heavy horses."""
    q = Teil(p,x,d,0.,a)
    q.block(0,0,.43,2.1,.72,.07,'Lack blau')
    q.block(0,-.37,.47,2.14,.03,.12,'Tuch weiß')
    q.block(0,.37,.47,2.14,.03,.12,'Tuch weiß')
    for u in (-.72,.72):
        q.block(u,0,.29,.08,.76,.09,'Holz')
        for v in (-.43,.43):
            wagenrad(q,u,v,.27,.27)
    for i in range(5):
        fass(q,-.86+.355*i,0.,.64)
    for i in range(4):
        fass(q,-.68+.355*i,0.,.94)
    for i in range(3):
        fass(q,-.5+.355*i,0.,1.24)
    for u in (-1.06,.77):                           # stakes that hold the load
        for v in (-.3,.3):
            q.block(u,v,.72,.05,.05,.56,'Holz')
    q.block(.98,0,.72,.3,.66,.05,'Holz')            # the seat
    q.block(.84,0,.88,.04,.66,.3,'Holz')
    for v in (-.17,.17):
        g = Teil(q,.98,v,.75,-pi/2)
        gast(g,0.,0.,.0,1,True)
    q.tube((1.,0,.46),(3.,0,.46),.028,'Holz',n=5)
    q.block(1.45,0.,.47,.06,1.,.05,'Holz')
    pferd(q,2.12,-.34,'94603c',k=1.2)
    pferd(q,2.3,.34,'74422a',k=1.2,schritt=-1)
    for u,v in ((2.56,-.34),(2.74,.34)):            # reins
        q.tube((1.12,.4*v,.98),(u,v,.98),.009,'Dunkel',n=3)
    return q


def schwan(p, x, d, a, k=1.3):
    q = Teil(p,x,d,PEGEL,a,k)
    for u0,u1,r0,r1,z0,z1 in ((-.15,-.07,.015,.07,.09,.06),(-.07,.05,.07,.075,.06,.055),(.05,.13,.075,.03,.055,.06)):
        q.tube((u0,0,z0),(u1,0,z1),r0,'Schwan',r1,8)
    zug(q,[(.1,0,.07),(.16,0,.13),(.14,0,.21),(.165,0,.255),(.2,0,.25)],.018,'Schwan',6)
    q.tube((.2,0,.25),(.245,0,.235),.012,'e08a3c',.004,5)


def ente(p, x, d, a, erpel=True, k=1.25):
    q = Teil(p,x,d,PEGEL,a,k)
    leib(q,[(-.1,.055,.012,.012),(-.05,.035,.04,.035),(.02,.03,.045,.035),(.07,.035,.02,.025)],'b9ab94' if erpel else '8f6f4f',6)
    q.tube((.055,0,.045),(.075,0,.085),.02,'2f6b4a' if erpel else '8f6f4f',n=5)
    q.tube((.07,0,.09),(.1,0,.085),.02,'2f6b4a' if erpel else '8f6f4f',.012,5)
    q.tube((.1,0,.083),(.125,0,.078),.01,'e8b13c',.006,4)

# --- The festival -----------------------------------------------------------------------------------------------------
group('20  •  Biergarten')
MAI = 4.6,-35.                                      # the maypole
um = lambda r, w: (MAI[0]+r*cos(radians(w)),MAI[1]+r*sin(radians(w)))     # a place in the rings around it


def rauten(p, ecke, u, v, nu, nv, hoch=.007):
    """A cloth of white and blue lozenges, spanned by u and v from one corner."""
    e, u, v = (np.array(q,float) for q in (ecke,u,v))
    n = np.cross(u,v)
    n = n/np.linalg.norm(n)*hoch
    p.face([tuple(q) for q in (e,e+u,e+u+v,e+v)],'Tuch weiß')
    for i in range(nu):
        for j in range(nv):
            m, a, b = e+n+u*(i+.5)/nu+v*(j+.5)/nv, u*.485/nu, v*.485/nv
            p.face([tuple(q) for q in (m-a,m-b,m+a,m+b)],'Tuch blau')


def kranz(p, x, d, z, R, r, blumen=0, n=20, k=6):
    """A wreath of spruce green that hangs level, with sprigs and red and white flowers."""
    kreis = [[(x+(R+r*cos(tau*j/k))*cos(tau*i/n),d+(R+r*cos(tau*j/k))*sin(tau*i/n),z+r*sin(tau*j/k)) for j in range(k)] for i in range(n)]
    for a,b in zip(kreis,kreis[1:]+kreis[:1]):
        for j in range(k):
            p.face([a[j],b[j],b[(j+1)%k],a[(j+1)%k]],'3f6b35')
    for i in range(5*n):
        w, t, l = wurf.uniform(0.,tau), wurf.uniform(-.6,pi+.4), wurf.uniform(.5,1.)*r
        c = [x+(R+r*cos(t))*cos(w),d+(R+r*cos(t))*sin(w),z+r*sin(t)]
        o = [c[0]+l*cos(t)*cos(w),c[1]+l*cos(t)*sin(w),c[2]+l*sin(t)]
        s = -sin(w)*.45*l, cos(w)*.45*l
        p.face([(c[0]-s[0],c[1]-s[1],c[2]),(c[0]+s[0],c[1]+s[1],c[2]),tuple(o)],('4d7d3c','5f9447','37602f')[i%3])
    for i in range(blumen):
        w = tau*i/blumen
        q = x+(R+.95*r)*cos(w), d+(R+.95*r)*sin(w), z+.35*r
        lathe(p,q[0],q[1],[(q[2]-.03,.02),(q[2],.055),(q[2]+.035,.02)],('Tuch rot','Tuch weiß')[i%2],5)


def zeichen(f, art, u, z, k=1.):
    """A carved and painted figure of a trade on an arm of the maypole."""
    g = Teil(f,u,0.,z,0.,k)
    if art == 'Tor':                                # the city gate
        g.block(0,0,.15,.34,.06,.3,'Tuch rot')
        polygon(g,[(-.07,.0),(.07,.0),(.07,.12),(0.,.2),(-.07,.12)],-.042,.02,'Dunkel')
        g.block(0,0,.36,.2,.055,.12,'Tuch weiß')
        polygon(g,[(-.13,.42),(.13,.42),(0.,.66)],-.03,.06,'Torbiber')
        for s in (-1,1):
            g.block(s*.16,0,.35,.07,.07,.14,'Tuch weiß')
            polygon(g,[(s*.16-.05,.42),(s*.16+.05,.42),(s*.16,.57)],-.035,.07,'Torbiber')
    elif art == 'Münster':                          # its two square towers
        for s,h in ((-1,.52),(1,.6)):
            g.block(s*.15,0,h/2,.13,.07,h,'Münsterziegel')
            g.block(s*.15,0,h+.02,.16,.09,.04,'Tuch weiß')
            for i in range(3):
                g.block(s*.15,-.04,.12+.15*i,.05,.01,.09,'Tuch weiß')
        polygon(g,[(-.085,0.),(.085,0.),(.085,.24),(0.,.4),(-.085,.24)],-.025,.05,'Tuch gelb')
    elif art == 'Krug':                             # the brewer
        g.vertical(0,0,.02,.36,.15,'Bier',n=12)
        lathe(g,0,0,[(.35,.155),(.4,.18),(.46,.15),(.49,.06)],'Tuch weiß',12)
        zug(g,[(.14,0,.3),(.25,0,.29),(.27,0,.18),(.23,0,.09),(.14,0,.08)],.025,'Tuch weiß',5)
    elif art == 'Breze':                            # the baker
        r = [(0.,.16),(.1,.09),(.2,.1),(.25,.22),(.2,.36),(.09,.4),(.0,.32),(-.06,.2),(-.13,.09)]
        for s in (-1,1):
            zug(g,[(s*a,s*.012,b) for a,b in r],.036,'b5692f',6)
    elif art == 'Pferd':                            # the carter
        e = [(-.2,0.),(-.15,0.),(-.12,.17),(.08,.17),(.12,0.),(.17,0.),(.17,.24),(.2,.36),(.31,.33),(.33,.4),(.2,.52),(.12,.46),(.06,.34),(-.18,.35),(-.27,.14),(-.22,.17)]
        polygon(g,e,-.03,.06,'8a5232')
        g.block(-.02,-.035,.33,.12,.02,.1,'Tuch rot')
    elif art == 'Wagen':                            # an old car
        e = [(-.3,.08),(.32,.08),(.32,.2),(.08,.24),(.02,.36),(-.02,.24),(-.22,.25),(-.3,.18)]
        polygon(g,e,-.045,.09,'Lack rot')
        for s in (-.18,.2):
            walze(g,s,.085,-.075,.075,.085,'Gummi',10)
            walze(g,s,.085,-.08,.08,.045,'Lack silber',8)
    elif art == 'Fass':                             # the cooper
        fass(g,0,0,.2,.2,.34)
    elif art == 'Rad':                              # the wheelwright
        wagenrad(g,0,0,.24,.23)
    elif art == 'Ähren':                            # the miller and the farmer
        for i in range(7):
            a = (i-3)*.17
            g.tube((.06*sin(a),(-1)**i*.012,0.),(.5*sin(a),(-1)**i*.012,.5*cos(a)-.03),.014,'Tuch gelb',.034,5)
        g.block(0,0,.13,.13,.07,.05,'Tuch rot')
    elif art == 'Fisch':                            # the fisherman
        polygon(g,[(-.3,.12),(-.2,.2),(-.02,.12),(.16,.1),(.3,.22),(.16,.33),(-.02,.32),(-.2,.24),(-.3,.33)],-.03,.06,'Tuch blau')
        g.block(.2,-.036,.25,.03,.012,.03,'Tuch weiß')


def maibaum(p, H=10.3):
    """The maypole: a white and blue spiral, arms with the signs of the trades, two wreaths and a spruce tip."""
    q = Teil(p,*MAI,0.,-.06)
    n, dreh = 12, 1.75
    r = lambda z: .15-.075*z/H
    zs = np.linspace(.1,H,46)
    for z,y in zip(zs,zs[1:]):
        for j in range(n):
            a, b, c, e = tau*j/n+dreh*z, tau*(j+1)/n+dreh*z, tau*(j+1)/n+dreh*y, tau*j/n+dreh*y
            q.face([(r(z)*cos(a),r(z)*sin(a),z),(r(z)*cos(b),r(z)*sin(b),z),(r(y)*cos(c),r(y)*sin(c),y),(r(y)*cos(e),r(y)*sin(e),y)],'Lack blau' if j//3%2 else 'Lack weiß')
    lathe(q,0,0,[(.1,.36),(.42,.36),(.5,.24)],'Lack holz',12)
    for z,w,links,rechts in ((4.2,1.72,'Tor','Münster'),(5.25,1.5,'Krug','Breze'),(6.25,1.3,'Pferd','Wagen'),(7.2,1.1,'Fass','Rad'),(8.05,.9,'Ähren','Fisch')):
        q.block(0,0,z,2*w,.08,.085,'Lack blau')
        q.block(0,0,z+.0525,2*w+.06,.11,.02,'Lack weiß')
        for s,art in ((-1,links),(1,rechts)):
            q.tube((s*.08,0,z-.42),(s*.52*w,0,z-.03),.026,'Lack weiß',n=5)
            q.tube((s*(w+.02),0,z),(s*(w+.11),0,z),.045,'Gold',.012,6)
            zeichen(q,art,s*.64*w,z+.063,1.18)
    for z,R,k in ((8.95,.74,.1),(9.65,.42,.08)):
        kranz(q,0,0,z,R,k,10)
        for i in range(8):                          # ribbons that hold it, and their ends
            a = tau*(i+.5)/8
            c, s = cos(a), sin(a)
            m = ('Tuch blau','Tuch weiß')[i%2]
            q.tube((.08*c,.08*s,z+.42),(R*c,R*s,z+.05),.012,m,n=3)
            for o in (0.,.012):                     # both sides
                e = [(R*c-s*.04+o*c,R*s+c*.04+o*s,z-k),(R*c+s*.04+o*c,R*s-c*.04+o*s,z-k),(R*c+s*.03+o*c,R*s-c*.03+o*s,z-k-.55),(R*c-s*.05+o*c,R*s+c*.05+o*s,z-k-.62)]
                q.face(e if o else e[::-1],m)
    for i in range(5):                              # the spruce tip
        z, w = H-.35+.21*i, .34-.062*i
        lathe(q,0,0,[(z,.4*w),(z-.05,w),(z+.06,.62*w),(z+.3,.03)],('3d6a36','4b7a3e')[i%2],9,.3*i)


def tanzboden(p, r=2.8, h=.2):
    """The round dance floor, boards in the light of the lanterns, and the ribbon dance on it."""
    x, d = MAI
    lathe(p,x,d,[(-.1,r-.06),(h-.05,r-.06)],'Tuch weiß',36,caps=False)
    for i in range(36):                             # a skirt of blue points
        a, b = tau*i/36, tau*(i+1)/36
        k = (r-.052)
        p.face([(x+k*cos(a),d+k*sin(a),h-.05),(x+k*cos((a+b)/2)*1.001,d+k*sin((a+b)/2)*1.001,.0),(x+k*cos(b),d+k*sin(b),h-.05)],'Tuch blau')
    lathe(p,x,d,[(h-.05,r),(h-.004,r)],'Holz',36)
    n = 32
    for i in range(n):
        a, b = tau*i/n+.004, tau*(i+1)/n-.004
        for k0,k1,o in ((.32,.62,0),(.62,1.,1)):
            p.face([(x+q*r*cos(w),d+q*r*sin(w),h) for q,w in ((k0,a),(k1,a),(k1,b),(k0,b))],('Holz hell','Dielen')[(i+o)%2])
    for i in range(12):
        w = tau*(i+.35)/12
        u, v = x+2.06*cos(w), d+2.06*sin(w)
        f = steht(p,u,v,h,('frau','mann')[i%2],.68,w+pi,(.2*.68,-.12*.68,.98*.68))
        hand = f.ort(.2*.68,-.12*.68,.98*.68)
        oben = x+.16*cos(w), d+.16*sin(w), 3.35
        s = -sin(w)*.026, cos(w)*.026
        m = ('Tuch blau','Tuch weiß')[i%2]
        e = [(hand[0]-s[0],hand[1]-s[1],hand[2]),(hand[0]+s[0],hand[1]+s[1],hand[2]),(oben[0]+s[0],oben[1]+s[1],oben[2]),(oben[0]-s[0],oben[1]-s[1],oben[2])]
        p.face(e,m)
        p.face([(a,b,c-.012) for a,b,c in reversed(e)],m)
    lathe(p,x,d,[(3.28,.17),(3.34,.2),(3.42,.17)],'Gold',12)


def pult(q, u, v, z):
    """A music stand with its sheet."""
    q.tube((u,v,z),(u,v,z+.24),.012,'Eisen',n=4)
    q.face([(u-.08,v-.03,z+.2),(u-.08,v+.03,z+.31),(u+.08,v+.03,z+.31),(u+.08,v-.03,z+.2)],'Tuch weiß')
    q.face([(u-.085,v-.04,z+.192),(u+.085,v-.04,z+.192),(u+.085,v+.02,z+.31),(u-.085,v+.02,z+.31)],'Holz')


def bläser(q, u, v, z, art, h=.64, sitzend=False):
    """A musician of the brass band with an instrument."""
    f = Teil(q,u,v,z)
    if sitzend:
        f.block(0,.04,.09,.2,.2,.18,'Holz')
        for e in (-1,1):
            f.tube((e*.06,-.02,.2),(e*.07,-.2,.2),.05,'Leder',n=5)
            f.tube((e*.07,-.2,.2),(e*.07,-.21,0.),.035,'Tuch weiß',n=5)
        f.vertical(0,.03,.18,.4,.085,'Tuch weiß',.1,n=7)
        f.vertical(0,.03,.2,.38,.094,'Weste',.107,n=7)
        kopf(f,0,.02,.4,h,'3f5a3c')
        s = .36
    else:
        steht(f,0.,0.,0.,'mann',h)
        f.vertical(0,.0,.48*h,.78*h,.125*h,'Weste',.158*h,n=7)
        s = .74*h
    if art == 'Tuba':
        f.tube((.0,-.12,s-.2),(.0,-.14,s+.12),.06,'Gold',.075,8)
        f.tube((.0,-.14,s+.1),(.1,-.12,s+.4),.05,'Gold',.17,12)
        zug(f,[(-.02,-.17,s+.1),(-.1,-.18,s-.02),(-.08,-.18,s-.18),(.05,-.17,s-.2)],.03,'Gold',6)
    elif art == 'Trommel':
        walze(f,0.,.3,-.36,-.12,.25,'Tuch rot',16)
        for y in (-.365,-.125):
            walze(f,0.,.3,y-.012,y+.012,.262,'Lack weiß',16)
        for e in (-1,1):
            f.tube((e*.2,-.02,s),(e*.24,-.4,s-.04),.02,'Holz hell',n=4)
    elif art == 'Klarinette':
        f.tube((0.,-.08,s+.13),(0.,-.24,s-.08),.016,'Dunkel',.03,6)
    elif art == 'Posaune':
        f.tube((.05,-.06,s+.14),(.06,-.48,s+.05),.016,'Gold',.016,5)
        f.tube((-.0,-.1,s+.1),(-.01,-.38,s+.2),.018,'Gold',.075,8)
    else:                                           # trumpets and horns
        f.tube((0.,-.08,s+.14),(0.,-.24,s+.12),.018,'Gold',.024,6)
        f.tube((0.,-.24,s+.12),(0.,-.38,s+.12),.024,'Gold',.085,9)
        walze(f,0.,s+.09,-.25,-.12,.05,'Gold',8)
    if art not in ('Trommel',):
        for e in (-1,1):
            f.tube((e*.1,.0,s),(e*.03,-.18,s+.03),.026,'Tuch weiß',.02,4)


def bühne(p, x, d, a):
    """The stage of the brass band under a striped roof with a skirt of white and blue lozenges."""
    q = Teil(p,x,d,0.,a)
    w, l, h, H = 4.5,2.7,.44,2.35
    q.block(0,0,h/2-.05,w,l,h+.1,'Holz')
    for i in range(18):                             # boards
        q.block((i-8.5)*w/18,0,h+.0125,w/18-.012,l+.08,.025,('Holz hell','Dielen')[i%2])
    rauten(q,(-w/2,-l/2-.03,.03),(w,0,0),(0,0,h-.05),15,1)
    rauten(q,(w/2+.03,-l/2,.03),(0,l,0),(0,0,h-.05),9,1)
    rauten(q,(-w/2-.03,l/2,.03),(0,-l,0),(0,0,h-.05),9,1)
    for i in range(3):                              # steps at the side
        q.block(w/2+.16+.2*(2-i),.45,.0625+.125*i-.06,.2,.7,.125,'Holz hell')
    for u in (-w/2+.1,w/2-.1):
        for v in (-l/2+.1,l/2-.1):
            q.block(u,v,(h+H)/2,.09,.09,H-h,'Lack weiß')
    q.block(0,l/2-.06,h+.62,w-.3,.05,1.2,'Kulisse')             # the back wall with a garland and two hearts
    q.block(0,l/2-.095,h+1.2,w-.3,.03,.06,'Holz')
    for s in (-1,1):
        herz = [(0.,-.2),(.13,-.06),(.2,.07),(.17,.17),(.09,.2),(0.,.12),(-.09,.2),(-.17,.17),(-.2,.07),(-.13,-.06)]
        polygon(q,[(s*1.45+1.25*b,h+.72+1.25*c) for b,c in herz],l/2-.13,.03,'Lack rot')
    n = 16                                          # the roof
    A, B, C, Z = w/2+.24, l/2+.24, w/2-.95, H+.85
    for i in range(n):
        u0, u1 = -A+2*A*i/n, -A+2*A*(i+1)/n
        o0, o1 = (max(-C,min(C,t)) for t in (u0,u1))
        m = ('Tuch blau','Tuch weiß')[i%2]
        f0, f1 = (1. if abs(t) <= C else (A-abs(t))/(A-C) for t in (u0,u1))
        for s in (-1,1):                            # front and back slope, cut by the hips
            e = [(u0,s*B,H),(u1,s*B,H),(u1,s*B*(1-f1),H+(Z-H)*f1),(u0,s*B*(1-f0),H+(Z-H)*f0)]
            e = [t for i_,t in enumerate(e) if t not in e[:i_]]
            q.face(e if s < 0 else e[::-1],m)
            e = [(u0,s*(B+.012),H-.2),((u0+u1)/2,s*(B+.012),H-.29),(u1,s*(B+.012),H-.2),(u1,s*(B+.012),H+.004),(u0,s*(B+.012),H+.004)]
            q.face(e if s < 0 else e[::-1],('Tuch weiß','Tuch blau')[i%2])
    for i in range(10):
        v0, v1 = -B+2*B*i/10, -B+2*B*(i+1)/10
        m = ('Tuch blau','Tuch weiß')[i%2]
        for s in (-1,1):
            k0, k1 = (abs(t)/B for t in (v0,v1))
            e = [(s*A,v0,H),(s*A,v1,H),(s*(C+(A-C)*k1),v1,H+(Z-H)*(1-k1)),(s*(C+(A-C)*k0),v0,H+(Z-H)*(1-k0))]
            q.face(e if s > 0 else e[::-1],m)
            e = [(s*(A+.012),v0,H-.2),(s*(A+.012),(v0+v1)/2,H-.29),(s*(A+.012),v1,H-.2),(s*(A+.012),v1,H+.004),(s*(A+.012),v0,H+.004)]
            q.face(e if s > 0 else e[::-1],('Tuch weiß','Tuch blau')[i%2])
    q.face([(-A+.02,-B+.02,H-.03),(-A+.02,B-.02,H-.03),(A-.02,B-.02,H-.03),(A-.02,-B+.02,H-.03)],'Tuch weiß')      # the lining
    for s in (-1,1):
        q.vertical(s*C,0,Z-.05,Z+.3,.022,'Lack weiß',.014,n=5)
        lathe(q,s*C,0,[(Z+.28,.02),(Z+.34,.055),(Z+.4,.02)],'Gold',7)
    q.tube((-C,0,Z),(C,0,Z),.035,'Lack weiß',n=5)
    for i,(u,v,art) in enumerate(((-1.62,-.62,'Klarinette'),(-.86,-.72,'Trompete'),(.1,-.76,'Trompete'),(.95,-.7,'Klarinette'),(1.68,-.58,'Horn'))):
        bläser(q,u,v,h+.025,art,.66,True)
        pult(q,u+.02,v-.42,h+.025)
    for u,v,art in ((-1.75,.5,'Posaune'),(-.98,.44,'Posaune'),(-.1,.42,'Trommel'),(.8,.44,'Tuba'),(1.62,.5,'Tuba')):
        bläser(q,u,v,h+.025,art,.7)
    return q


def rumpf(q, schnitte, m, n=14, eck=3.):
    """The body of a car along u, lofted through rounded rectangles (u, height of the middle, half width, half height)."""
    def runde(u, z, w, h):
        r = []
        for i in range(n):
            a = tau*(i+.5)/n
            k = (abs(cos(a))**eck+abs(sin(a))**eck)**(-1/eck)
            r.append((u,w*k*cos(a),z+h*k*sin(a)))
        return r
    rings(q,[runde(*s) for s in schnitte],m)


def reifen(q, u, v, z, r, b=.07, speichen=10):
    """A tyre with wire spokes and a bright hub, seen from both sides."""
    n = 14
    for s in (-1,1):
        for i in range(n):
            a, c = tau*i/n, tau*(i+1)/n
            e = [(u+r*k*cos(w),v+s*b/2*t,z+r*k*sin(w)) for w,k,t in ((a,1.,.7),(c,1.,.7),(c,.7,1.),(a,.7,1.))]
            q.face(e if s < 0 else e[::-1],'Gummi')
        for i in range(speichen):
            a = tau*(i+.5)/speichen
            q.tube((u,v+s*.3*b,z),(u+.72*r*cos(a),v+s*.3*b,z+.72*r*sin(a)),.007,'Chrom',n=3)
        walze(q,u,z,v+s*.36*b-.01,v+s*.36*b+.01,.26*r,'Chrom',8)
    for i in range(n):
        a, c = tau*i/n, tau*(i+1)/n
        q.face([(u+r*cos(a),v-.35*b,z+r*sin(a)),(u+r*cos(a),v+.35*b,z+r*sin(a)),(u+r*cos(c),v+.35*b,z+r*sin(c)),(u+r*cos(c),v-.35*b,z+r*sin(c))],'Gummi')
    walze(q,u,z,v-.2*b,v+.2*b,.7*r,'Dunkel',n)


def kotflügel(q, u, v, z, r, b, m, von=-.25, bis=pi+.35, n=8):
    """A wing that sweeps over a wheel."""
    bogen = [(u+r*cos(von+(bis-von)*i/n),z+r*sin(von+(bis-von)*i/n)) for i in range(n+1)]
    for (a,c),(e,g) in zip(bogen,bogen[1:]):
        q.face([(a,v-b/2,c),(e,v-b/2,g),(e,v+b/2,g),(a,v+b/2,c)][::-1],m)
        i = [(u+.88*(t-u),z+.88*(y-z)) for t,y in ((a,c),(e,g))]
        for s in (-1,1):
            f = [(a,v+s*b/2,c),(e,v+s*b/2,g),(i[1][0],v+s*b/2,i[1][1]),(i[0][0],v+s*b/2,i[0][1])]
            q.face(f if s < 0 else f[::-1],m)
        q.face([(i[0][0],v-b/2,i[0][1]),(i[1][0],v-b/2,i[1][1]),(i[1][0],v+b/2,i[1][1]),(i[0][0],v+b/2,i[0][1])],'Dunkel')


def oldtimer(p, x, d, a, art, m='Lack silber'):
    """An open car of the thirties without a badge: a racing car with free wheels, a two-seater or a long tourer. The nose points to +u."""
    q = Teil(p,x,d,0.,a,1.22)
    r = .17
    if art == 'renner':
        rumpf(q,[(-.86,.27,.02,.02),(-.72,.29,.09,.09),(-.45,.31,.16,.145),(-.1,.31,.19,.16),(.25,.3,.185,.155),(.55,.28,.15,.135),(.74,.26,.1,.1),(.82,.25,.05,.05)],m,16,2.4)
        rumpf(q,[(-.62,.42,.02,.02),(-.44,.46,.05,.07),(-.26,.47,.075,.085),(-.2,.46,.07,.07)],m,10,2.2)          # the fairing behind the head
        walze(q,-.06,.455,-.1,.1,.02,'Leder',6)
        q.block(-.08,0,.462,.22,.23,.02,'Leder')
        q.face([(.08,-.11,.45),(.08,.11,.45),(.02,.09,.55),(.02,-.09,.55)][::-1],'cool')
        q.face([(.075,-.11,.45),(.075,.11,.45),(.015,.09,.55),(.015,-.09,.55)],'cool')
        for i in range(5):
            q.block(.3+.06*i,0,.448-.006*i,.03,.16,.012,'Dunkel')
        rumpf(q,[(.795,.255,.055,.055),(.83,.25,.045,.045)],'Dunkel',10,2.2)
        for u,v,k in ((.5,.33,1.),(-.5,.33,1.08)):
            for s in (-1,1):
                reifen(q,u,s*v,r*k,r*k,.09)
                q.tube((u,s*.12,.24),(u,s*(v-.03),r*k),.018,'Chrom',n=5)
        for s in (-1,1):
            q.tube((.2,s*.195,.27),(-.7,s*.2,.24),.02,'Chrom',n=5)
        return q
    lang = art == 'tourer'
    e = -.74 if lang else -.66
    rumpf(q,[(e,.27,.13,.05),(e+.08,.31,.2,.11),(e+.3,.33,.235,.13),(-.1,.33,.235,.13),(.1,.34,.21,.13),(.5,.34,.155,.125),(.66,.33,.13,.12)],m,14,3.4)
    q.block(-.34 if lang else -.24,0,.452,.62 if lang else .38,.37,.03,'Leder')                                    # the cockpit and its seats
    for u in ((-.18,-.5) if lang else (-.32,)):
        rumpf(q,[(u-.05,.5,.17,.08),(u+.03,.49,.17,.07)],'Leder',10,3.)
    q.face([(.08,-.19,.46),(.08,.19,.46),(.0,.17,.62),(.0,-.17,.62)][::-1],'cool')
    q.face([(.074,-.19,.46),(.074,.19,.46),(-.006,.17,.62),(-.006,-.17,.62)],'cool')
    q.tube((.0,-.18,.62),(.0,.18,.62),.01,'Chrom',n=4)
    for i in range(7):
        w = tau*i/7
        q.tube((-.05,.1+.05*cos(w),.52+.05*sin(w)),(-.05,.1+.05*cos(w+tau/7),.52+.05*sin(w+tau/7)),.008,'Dunkel',n=3)
    q.block(.672,0,.34,.03,.24,.25,'Chrom')         # the radiator and the lamps
    q.block(.692,0,.335,.012,.18,.2,'Dunkel')
    for s in (-1,1):
        q.tube((.6,s*.2,.4),(.7,s*.2,.4),.03,'Chrom',.05,9)
        walze_ = [(.702,s*.2+.044*cos(tau*i/9),.4+.044*sin(tau*i/9)) for i in range(9)]
        q.face(walze_,'Tuch weiß')
        q.tube((.6,s*.12,.3),(.62,s*.2,.4),.012,'Chrom',n=4)
        kotflügel(q,.5,s*.3,r,.235,.13,m,-.1,pi+.1)
        kotflügel(q,-.52,s*.3,r,.235,.13,m,-.1,pi+.05)
        q.block(-.01,s*.3,.135,.58,.13,.025,'Dunkel' if m == 'Lack silber' else m)
        for u in (.5,-.52):
            reifen(q,u,s*.3,r,r,.085)
    q.tube((.73,-.27,.2),(.73,.27,.2),.018,'Chrom',n=5)
    q.tube((e-.06,-.25,.2),(e-.06,.25,.2),.018,'Chrom',n=5)
    if lang:                                        # the folded hood
        rumpf(q,[(e+.0,.5,.19,.05),(e+.1,.53,.2,.055),(e+.17,.51,.18,.04)],'Holz hell',10,3.)
    else:
        w = Teil(q,e-.03,0.,.36,pi/2)
        reifen(w,0.,0.,0.,.15,.07)                  # the spare wheel
    for u in (.15,.25,.35,.45):
        for s in (-1,1):
            q.block(u,s*(.21-.13*(u-.1)),.36,.03,.02,.1,'Dunkel')
    return q


def pfosten(p, x, d, h=1.95, watt=0.):
    """A white post with a sprig of spruce that carries the strings of lanterns."""
    p.block(x,d,h/2-.04,.075,.075,h+.08,'Lack weiß')
    lathe(p,x,d,[(.0,.12),(.12,.12),(.16,.06)],'Tuch blau',8)
    kranz(p,x,d,h-.22,.09,.055,0,9,5)
    lathe(p,x,d,[(h+.03,.02),(h+.09,.06),(h+.15,.02)],'Gold',7)
    if watt:
        lampen.append(((x,d,h-.32),watt))


def ausschank(p, x, d, a):
    """The counter where the beer is drawn: a boarded hut with an awning of white and blue lozenges."""
    q = Teil(p,x,d,0.,a)
    w, l, h = 3.3,1.7,1.8
    q.block(0,0,.03,w+.3,l+.3,.1,'Holz')
    q.block(0,l/2-.04,h/2+.03,w,.08,h-.1,'Holz hell')
    for s in (-1,1):
        q.block(s*(w/2-.04),.1,h/2+.03,.08,l-.28,h-.1,'Holz hell')
        q.block(s*(w/2-.06),-l/2+.06,h/2+.03,.12,.12,h-.1,'Lack weiß')
    q.block(0,-l/2+.2,.36,w-.26,.3,.56,'Holz')
    q.block(0,-l/2+.16,.665,w-.2,.5,.05,'Lack holz')
    rauten(q,(-w/2+.12,-l/2+.04,.1),(w-.24,0,0),(0,0,.52),11,2)
    q.block(0,l/2-.17,1.02,w-.5,.18,.04,'Holz')     # a shelf with mugs
    for i in range(12):
        krug(q,-1.25+.227*i,l/2-.17,1.04,.05)
    for u in (-1.1,-.45,1.15):
        fass(q,u,-l/2+.16,.88,.17,.42)
        q.tube((u,-l/2-.05,.82),(u,-l/2-.14,.8),.022,'Gold',n=5)
    for i in range(9):
        krug(q,.02+.09*i,-l/2+.02+.09*(i%2),.69,.036)
    for u,wer in ((-.78,'mann'),(.35,'frau'),(.95,'mann')):
        steht(q,u,.12,.08,wer,.66)
    walm(q,w,l,h-.02,.85,'Schindel',.22)
    for s in (0,1):                                 # the awning
        e = [(-w/2-.15,-l/2-1.05,h-.5),(w/2+.15,-l/2-1.05,h-.5),(w/2+.15,-l/2-.1,h-.1),(-w/2-.15,-l/2-.1,h-.1)]
        if s:
            q.face([(u,v,z-.02) for u,v,z in reversed(e)],'Tuch weiß')
        else:
            rauten(q,e[0],(w+.3,0,0),(0,.95,.4),12,3)
    for i in range(12):
        u0, u1 = -w/2-.15+(w+.3)*i/12, -w/2-.15+(w+.3)*(i+1)/12
        q.face([(u0,-l/2-1.056,h-.66),((u0+u1)/2,-l/2-1.056,h-.72),(u1,-l/2-1.056,h-.66),(u1,-l/2-1.056,h-.5),(u0,-l/2-1.056,h-.5)],('Tuch blau','Tuch weiß')[i%2])
    for s in (-1,1):
        q.tube((s*(w/2+.1),-l/2-1.02,0.),(s*(w/2+.1),-l/2-1.02,h-.52),.035,'Lack weiß',n=6)
    lampen.append((q.ort(0.,-l/2-.5,1.15),24.))
    plan.reserve(x,d,w+.6,l+2.,a,fixed=True)


def wirtshaus(p, x, d, a):
    """An inn beside the garden: ochre walls, green shutters, boxes full of geraniums and a steep tiled roof."""
    q = Teil(p,x,d,0.,a)
    w, l, h = 5.6,3.7,2.75
    q.block(0,0,h/2-.15,w,l,h+.3,'Putz ocker')
    for f,b,aus,k in seiten(q,w,l):                 # plinth, string course and cornice
        e = 1 if k%2 == 0 else 0                    # the long sides carry the corners
        f.block(0.,-aus-.03,.08-.004*e,b+.12*e-.002,.06,.42,'Uferstein')
        f.block(0.,-aus-.02,1.37-.004*e,b+.08*e-.002,.04,.07,'Weißer Stuck')
        f.block(0.,-aus-.045,h-.05-.004*e,b+.18*e-.002,.09,.09,'Weißer Stuck')
        quadern = b/2-.09
        for s in (-1,1):
            f.block(s*quadern,-aus-.012,1.35,.2,.024,2.5,'Weißer Stuck')
        us = {0:(-2.05,-1.15,1.15,2.05),2:(-1.8,0.,1.8)}.get(k,(-1.1,0.,1.1))
        for z,reihe in ((.55,us),(1.68,us+((0.,) if k == 0 else ()))):
            for u in reihe:
                fenster(f,u,-aus,z,.34,.56,'Weißer Stuck',2)
                for s in (-1,1):
                    f.block(u+s*.3,-aus-.02,z+.28,.17,.03,.6,'Lack grün')
                if k in (0,3):                      # flower boxes
                    f.block(u,-aus-.1,z-.09,.5,.15,.1,'Holz')
                    for i in range(7):
                        blume(*f.ort(u-.21+.07*i,-aus-.11+.05*(i%2),z+.0+.02*(i%3)),grün.choice((ROT,ROT,ROSA,WEISS)),.075)
        if k == 0:                                  # the door under a round arch, with two steps
            arch(f,0.,-aus-.016,.16,.72,1.1,.36,'Kalkstein',9)
            arch(f,0.,-aus-.026,.16,.54,.98,.27,'Lack grün',9)
            tafel(f,-.012,.012,.18,1.1,-aus-.034,'Dunkel')
            for i in range(2):
                f.block(0.,-aus-.42+.16*i,.0+.05*i,1.1-.12*i,.36,.1+.06*i,'Kalkstein')
            zug(f,[(.62,-aus,1.55),(.62,-aus-.42,1.55),(.62,-aus-.62,1.62)],.018,'Eisen',5)       # a gilded star on a wrought arm
            stern = [(.62+(.17 if i%2 == 0 else .07)*sin(tau*i/10),1.3+(.17 if i%2 == 0 else .07)*cos(tau*i/10)) for i in range(10)]
            g = Teil(f,.62,-aus-.46,0.,pi/2)
            polygon(g,[(u-.62,z) for u,z in reversed(stern)],-.015,.03,'Gold')
            g.tube((0.,0.,1.55),(0.,0.,1.45),.008,'Eisen',n=3)
    sattel(q,l,w,h-.01,2.25,'Biber rot','Putz ocker',.24,pi/2)
    for u in (-1.75,0.,1.75):
        gaube(Teil(q,u,-l/2+.3,h+.34,0.,1.75),0.,0.,0.,'Putz weiß','Biber rot',0.,.34)
    for s in (-1,1):
        f = Teil(q,0.,0.,0.,s*pi/2)
        for u in (-.5,.5):
            fenster(f,u,-w/2,h+.3,.28,.46,'Weißer Stuck',2)
        fenster(f,0.,-w/2,h+1.15,.22,.34,'Weißer Stuck',2)
    q.block(1.2,.5,h+1.85,.4,.32,1.3,'Schornstein')
    q.block(1.2,.5,h+2.53,.48,.4,.07,'Kalkstein')
    for s in (-1,1):
        f = q.ort(s*.72,-l/2-.12,1.2)
        lathe(p,*f[:2],[(1.12,.03),(1.18,.07),(1.34,.08),(1.38,.02)],'Laternenglas',7)
    lampen.append((q.ort(0.,-l/2-.7,1.3),26.))
    lampen.append((q.ort(-w/2-.8,-.2,1.3),18.))
    plan.reserve(x,d,w+.6,l+1.2,a,fixed=True)


def steg(p):
    """The wooden footbridge over the old moat, on the way from the gate to the garden."""
    (x0,d0), (x1,d1) = (-3.42,-12.1), (-1.02,-20.5)
    L = hypot(x1-x0,d1-d0)
    q = Teil(p,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0))
    hoch = lambda u: .05+.82*(1-(2*u/L)**2)
    b, n = 1.2,46
    for i in range(n):                              # boards
        u0, u1 = -L/2+L*i/n, -L/2+L*(i+1)/n-.008
        q.face([(u0,-b/2,hoch(u0)),(u1,-b/2,hoch(u1)),(u1,b/2,hoch(u1)),(u0,b/2,hoch(u0))],('Holz hell','Dielen','Holz hell','c69c6c')[i*7%4])
    us = np.linspace(-L/2,L/2,21)
    for s in (-1,1):
        welt = lambda v,o: [(*q.ort(float(u),v)[:2],hoch(float(u))+o) for u in us]
        balken(p,welt(s*(b/2+.03),-.2),.1,.2,'Holz')
        balken(p,welt(s*(b/2+.03),.5),.075,.055,'Lack weiß')
        balken(p,welt(s*(b/2+.03),.27),.045,.04,'Lack weiß')
        for i in range(0,21,2):
            u = float(us[i])
            q.block(u,s*(b/2+.03),hoch(u)+.25,.07,.07,.52,'Lack weiß')
        for i in range(0,20,2):
            u, v = float(us[i]), float(us[i+2])
            q.tube((u,s*(b/2+.03),hoch(u)+.04),(v,s*(b/2+.03),hoch(v)+.27),.016,'Lack weiß',n=4)
    for u in (-1.75,1.75):
        q.block(u,0.,hoch(u)-.17,.16,b+.3,.14,'Holz')
        for v in (-.5,.5):
            q.tube((u,v*1.15,PEGEL-.5),(u,v,hoch(u)-.12),.075,'Holz',n=7)
    for u,v,wer,a in ((-2.6,.22,'frau',1.5),(-2.45,-.2,'mann',1.6),(.4,-.36,'frau',2.9),(.75,-.36,'mann',3.4),(2.3,.2,'mann',-1.4)):
        steht(q,u,v,hoch(u),wer,.62,a)


p = city_parts()
bühne(p,-6.15,-26.4,.3)
lampen += [((*um_,1.7),w) for um_,w in (((-7.4,-27.),22.),((-5.1,-26.6),22.))]
plan.reserve(-6.15,-26.4,5.2,3.4,.3,fixed=True)
p.draw('Musikbühne',0,0,0)
p = city_parts()
tanzboden(p)
maibaum(p)
p.draw('Maibaum',0,0,0)
p = city_parts()
TISCHE = [(5.68,w,3.3) for w in (168,198,228,258,288,318,348)]+[(9.95,w,3.3) for w in (170,187,204,221,236.5,264,281)]+[(13.55,w,2.7) for w in (176,188.5,201)]
for r,w,l in TISCHE:
    tafelrunde(p,*um(r,w),radians(w-90),round(l/.37),l)
PFOSTEN = {k:um(r,w) for k,r,w in (('a',7.8,154),('b',7.8,183),('c',7.8,213),('d',7.8,241),('e',7.8,273),('f',7.8,303),('g',7.8,333),('h',12.1,178.5),('i',12.1,195.5),('j',12.1,212.5),('k',12.1,229),('l',12.1,250.5),('m',12.1,272.5),('n',12.1,290),('o',14.6,166.),('q',12.6,206.5))}
for i,(x,d) in enumerate(PFOSTEN.values()):
    pfosten(p,x,d,1.95,34.)
for a,b in ('ab','bc','cd','de','ef','fg','hi','ij','jk','lm','mn','bh','ci','cj','dk','dl','el','em','fn','ho'):
    (x,d), (u,v) = PFOSTEN[a], PFOSTEN[b]
    lichterkette(p,(x,d,1.9),(u,v,1.9))
p.draw('Biertische',0,0,0)
for w in (20.,140.,260.):                           # light for the dancers
    lampen.append(((*um(1.7,w),2.7),30.))
p = city_parts()
brauereiwagen(p,-5.,-48.5,-.16)
p.draw('Brauereiwagen',0,0,0)


def brezenwagen(p, x, d, a):
    """A barrow with pretzels and gingerbread hearts under a parasol of white and blue."""
    q = Teil(p,x,d,0.,a)
    q.block(0,0,.52,1.5,.72,.34,'Lack rot')
    q.block(0,0,.705,1.6,.82,.03,'Lack weiß')
    rauten(q,(-.75,-.366,.37),(1.5,0,0),(0,0,.3),7,1)
    for s in (-1,1):
        wagenrad(q,.36,s*.41,.24,.24)
        q.tube((-.75,s*.25,.5),(-1.25,s*.25,.62),.025,'Holz',n=5)
        q.block(-.62,s*.28,.17,.06,.06,.36,'Holz')
    for i,u in enumerate((-.5,0.,.5)):              # baskets on the barrow
        lathe(q,u,.06,[(.72,.17),(.84,.21)],'Holz hell',10)
        for j in range(6):
            w = tau*j/6+i
            lathe(q,u+.1*cos(w),.06+.1*sin(w),[(.84,.055),(.88,.07),(.91,.03)],'b5692f',6)
    q.tube((-.72,-.3,.72),(-.72,-.3,1.42),.02,'Holz',n=5)      # a rail with hearts and pretzels
    q.tube((.72,-.3,.72),(.72,-.3,1.42),.02,'Holz',n=5)
    q.tube((-.75,-.3,1.4),(.75,-.3,1.4),.018,'Holz',n=5)
    herz = [(0.,-.12),(.08,-.04),(.12,.04),(.1,.1),(.05,.12),(0.,.07),(-.05,.12),(-.1,.1),(-.12,.04),(-.08,-.04)]
    for i in range(6):
        u = -.6+.24*i
        if i%2:
            polygon(q,[(u+b,1.22+c) for b,c in herz],-.33,.04,'8a4a2b')
            polygon(q,[(u+.7*b,1.222+.7*c) for b,c in herz],-.345,.012,('Tuch rot','Tuch weiß','Tuch rot')[i//2])
        else:
            zeichen(q,'Breze',u,1.1,.55)
    schirm(q,0.,.12,.72,1.05,1.25,'Tuch blau')
    steht(q,-.35,.72,0.,'frau',.68,-.1)


p = city_parts()
brezenwagen(p,5.6,-49.1,-.22)
p.draw('Brezenwagen',0,0,0)
p = city_parts()
for x,d,a,art,m in ((1.98,-22.7,.5,'roadster','Lack rot'),(4.,-23.1,.52,'renner','Lack silber'),(6.25,-23.3,.5,'tourer','Lack silber'),(8.4,-23.35,.54,'roadster','Lack rot')):
    oldtimer(p,x,d,a,art,m)
for x,d,wer,a in ((3.,-23.9,'mann',2.4),(3.35,-24.,'frau',2.7),(5.3,-24.2,'mann',2.9),(7.3,-24.2,'frau',2.6),(7.65,-24.4,'mann',3.3),(5.35,-22.,'mann',.3),(1.1,-23.9,'mann',2.)):
    steht(p,x,d,0.,wer,.62,a)
p.draw('Oldtimer',0,0,0)
p = city_parts()
ausschank(p,11.3,-27.4,-.4)
wirtshaus(p,15.7,-31.4,-.5)
p.draw('Wirtshaus',0,0,0)
for x,d,z,w in ((-3.55,-4.9,1.3,12.),(-3.,-1.4,1.25,16.),(-2.2,1.9,1.25,16.),(-1.2,5.2,1.25,16.),(-.1,8.4,1.25,18.),(1.3,10.6,1.3,20.),(5.4,8.6,1.6,14.),(9.6,10.6,1.6,16.),(-8.4,3.6,1.7,14.),(-13.6,6.4,1.7,14.),(-19.,9.6,1.7,14.),(3.2,-2.2,1.7,14.),(8.6,-1.8,1.7,14.),(16.4,9.4,1.2,14.),(16.9,2.2,1.2,12.),(-2.2,-16.2,1.5,12.)):
    lampen.append(((x,d,z+float(tal(d))),w))        # the streets of the old town, the quay and the footbridge
p = city_parts()
steg(p)
p.draw('Holzsteg',0,0,0)

# People on their feet: waitresses with mugs, dancers, children and a dachshund.
p = city_parts()


def kellnerin(p, x, d, a, z=0.):
    f = steht(p,x,d,z,'frau',.7,a,(.12,-.2,.53))
    for i in range(6):
        krug(f,-.14+.056*i,-.2-.065*(i%2),.46,.04)


def dackel(p, x, d, a, k=1.35):
    q = Teil(p,x,d,0.,a,k)
    leib(q,[(-.17,.13,.02,.02),(-.13,.13,.045,.045),(.0,.125,.045,.045),(.12,.135,.05,.05),(.17,.15,.03,.035)],'7a4526',8)
    q.tube((.15,0,.16),(.21,0,.23),.032,'7a4526',.03,6)
    q.tube((.2,0,.235),(.3,0,.205),.034,'7a4526',.013,6)
    q.tube((-.17,0,.14),(-.26,0,.2),.012,'7a4526',.004,4)
    for s in (-1,1):
        q.tube((.21,s*.03,.25),(.2,s*.045,.17),.02,'4f2c1a',.014,5)
        for u in (-.12,.12):
            q.tube((u,s*.03,.1),(u+.01,s*.032,0.),.018,'7a4526',.016,5)


for x,d,a in ((1.55,-48.2,.25),(-1.3,-32.6,2.1),(-3.6,-29.8,-.5),(8.3,-47.4,-.9)):
    kellnerin(p,x,d,a)
for x,d,wer,a in ((2.95,-49.3,'frau',.9),(3.3,-49.1,'mann',.5),(-7.6,-49.6,'mann',1.2),(-7.95,-48.9,'frau',1.5),(4.8,-50.4,'frau',2.7),(6.2,-50.2,'mann',3.3),
                  (1.3,-26.5,'mann',2.9),(1.65,-26.6,'frau',3.2),(4.6,-27.2,'mann',2.6),(4.95,-27.3,'frau',2.4),(7.7,-27.4,'frau',2.2),(8.9,-28.9,'mann',.6),(9.3,-29.,'frau',.2),(10.2,-29.8,'mann',-.6),
                  (-.6,-52.,'frau',2.9),(-.2,-51.9,'mann',3.2),(1.1,-56.6,'mann',3.),(1.45,-56.7,'frau',2.8),(2.7,-61.2,'frau',2.8),(3.1,-61.3,'mann',3.1),(.4,-46.6,'mann',.2),(.75,-46.5,'frau',-.2)):
    steht(p,x,d,0.,wer,.68,a)
for x,d,wer,a in ((3.7,-49.55,'mann',.2),(5.15,-50.45,'frau',2.9),(5.3,-27.1,'frau',2.8),(1.95,-26.4,'mann',.2),(.55,-52.1,'mann',2.9),(9.7,-29.4,'frau',.2),(-7.2,-49.9,'frau',1.3)):      # children
    steht(p,x,d,0.,wer,.44,a)
for x,d,a in ((-3.3,-29.,.4),(-1.9,-30.1,1.5),(-.7,-28.4,2.4),(.75,-30.2,.9),(2.,-28.6,1.9),(-.2,-26.8,.2),(3.3,-29.6,2.8),(6.6,-28.7,1.2),(-7.,-29.4,2.1)):
    paar(p,x,d,a)
dackel(p,1.8,-50.1,.5)
dackel(p,-8.3,-30.8,2.6)
p.draw('Gäste',0,0,0)

# --- The moat and the lawns -------------------------------------------------------------------------------------------
group('09  •  Glacis')
p = city_parts()
for x,d,a in ((2.6,-17.,.2),(3.5,-16.5,.5),(9.4,-17.4,3.),(-12.4,-14.,.1)):
    schwan(p,x,d,a)
for x,d,a in ((1.75,-17.3,.3),(1.4,-16.95,.1),(1.05,-17.25,.2)):                # cygnets
    schwan(p,x,d,a,.6)
for i,(x,d,a) in enumerate(((6.2,-18.,2.8),(6.7,-17.6,2.9),(7.1,-18.1,2.7),(-6.6,-15.2,.3),(-7.2,-15.6,.2),(-7.,-14.8,.4),(12.6,-15.6,2.9),(13.2,-15.9,3.),(-16.4,-12.6,.2),(-17.,-13.1,.1))):
    ente(p,x,d,a,i%3 != 1)


def kahn(p, x, d, a):
    """A flat wooden punt, tied up at the bank."""
    q = Teil(p,x,d,PEGEL,a)
    aus, inn = ([(u,s*w,z) for u,w,z in r] for s,r in ((1,()),(1,())))
    r = [(-.95,.16,.2),(-.7,.3,.15),(0.,.36,.13),(.7,.3,.16),(1.05,.1,.26)]
    for (u,w,z),(v,b,y) in zip(r,r[1:]):
        for s in (-1,1):
            e = [(u,s*w*.8,-.04),(v,s*b*.8,-.04),(v,s*b,y),(u,s*w,z)]
            q.face(e if s < 0 else e[::-1],'Lack grün')
            e = [(u,s*w*.9,z-.01),(v,s*b*.9,y-.01),(v,s*b*.7,.03),(u,s*w*.7,.03)]
            q.face(e[::-1] if s < 0 else e,'Holz hell')
            q.tube((u,s*w*.95,z),(v,s*b*.95,y),.022,'Lack weiß',n=5)
        q.face([(u,-w*.7,.03),(v,-b*.7,.03),(v,b*.7,.03),(u,w*.7,.03)],'Dielen')
    q.face([(-.95,-.16,.2),(-.95,.16,.2),(-.95,.128,-.04),(-.95,-.128,-.04)],'Lack grün')
    for u in (-.4,.3):
        q.block(u,0,.13,.16,.62,.03,'Lack holz')
    q.tube((-.5,-.2,.17),(.75,.12,.2),.014,'Holz hell',n=4)


kahn(p,-8.8,-13.9,.17)
kahn(p,7.6,-15.3,-.03)
for i in range(46):                                 # water lilies along the banks
    linie, k = ((NORDUFER,-1),(SUEDUFER,1))[i%2]
    s = linie.quer(wurf.choice((-19.,-14.,-10.5,5.,10.5,14.,18.))+wurf.gauss(0.,.7))
    x, d, _ = linie.bei(s,k*wurf.uniform(.75,1.5))
    r, a = wurf.uniform(.09,.16), wurf.uniform(0.,tau)
    p.face([(x+r*cos(a+5.6*j/9),d+r*sin(a+5.6*j/9),PEGEL+.012+.002*(i%5)) for j in range(10)]+[(x,d,PEGEL+.012+.002*(i%5))],('5c8f45','6fa352','4f8040')[i%3])
    if i%4 == 0:
        lathe(p,x,d,[(PEGEL+.02,.02),(PEGEL+.05,.06),(PEGEL+.1,.05)],('Tuch weiß','f0b3c6')[i%8 == 0],7)
for x,d,a,g in ((-9.6,-10.6,pi+.18,2),(-16.8,-9.2,pi+.24,1),(1.7,-12.1,pi+.1,2),(8.7,-12.2,pi-.1,2),(14.6,-10.3,pi-.4,0),(-14.8,-19.7,.2,2),(-20.4,-18.9,.2,1),(-17.,-23.4,.25,0)):
    bank(p,x,d,0.,a,g)
for x,d,a,m,f in ((-6.8,-9.9,3.0,'Lack rot','3f6a8f'),(12.2,-9.6,-.45,'Lack blau','c9503f'),(17.6,-7.4,.4,'Lack grün','e2ad55'),(-19.,-8.1,3.3,'Lack silber','f1e6d2'),(-9.4,-21.9,.15,'Lack blau','c9503f')):
    rad(p,x,d,0.,a,m,f)
for i in range(9):                                  # bicycles in a rack at the entrance
    rad(p,3.6+.52*i,-55.4+.16*i,0.,1.35+.05*(i%3),('Lack rot','Lack blau','Lack silber','Lack grün')[i*3%4])
for i in range(2):
    p.tube((3.2,-55.62+.75*i,.2),(8.2,-54.06+.75*i,.2),.02,'Eisen',n=5)


def picknick(p, x, d, a, m):
    """A family on a chequered blanket."""
    q = Teil(p,x,d,0.,a)
    n = 6
    for i in range(n):
        for j in range(n):
            u, v = -.7+1.4*i/n, -.6+1.2*j/n
            q.face([(u,v,.03),(u+1.4/n,v,.03),(u+1.4/n,v+1.2/n,.03),(u,v+1.2/n,.03)],m if (i+j)%2 else 'Tuch weiß')
    for u,v,s in ((-.42,.2,1),(.4,.3,-1),(.3,-.34,-1)):
        gast(q,u,v,.09,s,v > .25,.6 if v > 0. else .46)
    q.block(-.1,-.1,.11,.26,.18,.14,'Holz hell')
    krug(q,.08,.05,.034)


for x,d,a,m in ((-11.2,-17.6,.3,'Tuch rot'),(-19.4,-22.6,-.2,'Tuch blau'),(11.6,-19.6+.6,.1,'Tuch gelb'),(19.6,-24.4,.4,'Tuch rot'),(-15.8,-57.4,.5,'Tuch blau')):
    if SUEDUFER.nah(x,d)[0] < -1.5 or NORDUFER.nah(x,d)[0] > 1.5:
        picknick(p,x,d,a,m)
for x,d,a in ((-14.6,-31.4,.3),(-15.4,-36.,.15),(-16.2,-47.,.25),(15.6,-39.6,-.3),(15.,-43.8,-.2)):      # tables under the chestnuts
    tafelrunde(p,x,d,a,7,2.7,.72)
for x,d,m in ((13.4,-35.8,'Tuch blau'),(17.6,-37.2,'Tuch rot')):
    lathe(p,x,d,[(.34,.42),(.39,.42)],'Lack holz',14)
    p.vertical(x,d,0.,.35,.05,'Eisen',n=6)
    schirm(p,x,d,0.,1.05,1.75,m)
    for i in range(4):
        a = tau*i/4+.4
        f = Teil(p,x+.68*cos(a),d+.68*sin(a),0.,a)
        f.block(0.,0.,.1,.26,.26,.2,'Holz')
        gast(f,0.,0.,.2,-1,i%2 == 0)
p.draw('Am Stadtgraben',0,0,0)
for x,d,h,w in ((-10.2,-11.4,1.5,0.),(-1.2,-22.6,1.5,24.),(-5.6,-9.,1.5,24.),(-2.2,-8.6,1.5,24.),(7.5,-12.5,1.5,22.),(12.8,-11.2,1.5,22.),(-13.8,-10.2,1.5,22.),(-14.6,-22.2,1.5,22.),(-21.,-20.9,1.5,0.),(3.5,-60.2,1.6,28.),(-1.4,-55.6,1.6,28.)):
    p = city_parts()
    laterne(p,x,d,0.,h,w)
    p.draw('Laterne',0,0,0)
strollers('Spaziergänger',12,[(-8.2,-9.6,0.,2),(-13.2,-8.9,0.,3),(3.1,-10.9,0.,2),(6.3,-11.1,0.,3),(10.6,-10.3,0.,2),(-4.3,-7.4,0.,2),(-4.,-9.6,0.,3),(16.2,-8.,0.,2),(-17.4,-20.6,0.,2),(-11.4,-21.4,0.,3),(-3.2,-3.6,0.,2),(-1.,-23.2,0.,3),(.6,-24.4,0.,2),(18.,-26.4,0.,2),(-22.4,-7.2,0.,2),(4.4,-66.,0.,2)],KLEIDER,.62)
for name,x,d,h in (('Fahne an der Bühne',-9.4,-25.4,4.),('Fahne am Wirtshaus',11.9,-34.8,3.9),('Fahne am Eingang',-11.6,-48.4,3.6)):
    p = city_parts()
    p.vertical(x,d,-.05,h,.035,'Lack weiß',.022,n=7)
    lathe(p,x,d,[(h-.02,.02),(h+.05,.06),(h+.12,.02)],'Gold',7)
    p.draw('Fahnenmast',0,0,0)
    tricolour(name,x+.03,d,h-.08,.95,('f7f4ea','3f86c6'),-.15)

# --- Plants -----------------------------------------------------------------------------------------------------------
for i,(x,d,h,w) in enumerate(KASTANIEN):
    baum(x,d,0.,h,KASTANIE,w,38,10,.84,.34,3,i%5 == 3)
gepflanzt('Kastanien')
for x,d,h,w,ton in ((-9.,-7.7,2.2,1.05,LINDE),(-15.2,-5.6,2.5,1.05,ESCHE),(-20.6,-4.,2.6,1.1,LINDE),(3.4,-8.6,2.,1.,LINDE),(10.8,-7.9,2.1,1.05,ESCHE),(15.4,-4.4,2.5,1.05,LINDE),(18.6,-1.2,2.6,1.05,ESCHE),(17.2,-20.8,3.1,1.1,LINDE),(21.6,-17.6,3.2,1.1,ESCHE),(-23.,-22.8,3.3,1.1,LINDE),(-21.6,-27.4,3.4,1.1,ESCHE),(20.8,-29.4,3.4,1.1,LINDE)):
    baum(x,d,0.,h,ton,w,32,9,.84,.34)
gärten = 0
for _ in range(900):                                # trees in the courtyards of the old town
    x, d = grün.uniform(-24.,13.), grün.uniform(-1.,16.)
    if gärten < 16 and MAUER.nah(x,d)[0] > 1.6 and sicht(x,d,0.) and plan.fits(x,d,.75,.75):
        plan.reserve(x,d,2.6,2.6,fixed=True)
        baum(x,d,float(tal(d)),grün.uniform(2.1,2.9),grün.choice((LINDE,ESCHE,KASTANIE)),.95,22,8,.84,.4)
        gärten += 1
print('Bäume in den Höfen',gärten)
for x,d,h in ((23.9,13.6,2.3),(21.9,21.2,2.5),(24.6,16.6,2.6)):
    baum(x,d,float(tal(d)),h,LINDE,1.05,26,8,.84,.34)
for x,d,h in ((-20.4,-11.8,3.),(18.4,-11.6,2.8),(-24.4,-14.8,3.1)):
    weide(x,d,0.,h,1.)
gepflanzt('Glacis')
for i in range(70):                                 # shrubs at the foot of the wall, many of them lilac in bloom
    s = MAUER.lang*(i+.5)/70+grün.uniform(-.2,.2)
    x, d, a = MAUER.bei(s,-grün.uniform(.75,1.3))
    if abs(s-TORLAUF) > 3.1 and grün.random() < .62 and sicht(x,d,2.):
        strauch(x,d,0.,grün.uniform(.3,.5),None,6,grün.choice(((LILA,),(LILA,ROSÉ),(WEISS,),None,(ROSA,ROSÉ))))
for x,d,r,m in ((-9.5,-52.6,.62,(LILA,)),(-11.2,-49.9,.6,(WEISS,)),(11.6,-51.9,.6,(LILA,)),(12.9,-31.,.5,(ROSA,)),(13.8,-29.9,.42,None),(-9.2,-27.7,.42,None),(-14.9,-54.6,.7,(LILA,)),(-15.6,-61.6,.85,(WEISS,)),(-12.4,-62.6,.6,(ROSÉ,)),(15.2,-58.6,.8,(LILA,)),(15.7,-62.4,.8,(ROSÉ,)),(-6.7,-52.75,.36,None),(6.3,-53.55,.36,None),(-2.3,-54.05,.4,(ROT,)),(2.3,-54.05,.4,(ROT,)),(-10.2,-50.15,.36,None),(10.65,-50.95,.36,None),(-3.7,-24.1,.36,(ROSA,)),(13.9,-26.4,.5,(LILA,))):
    strauch(x,d,0.,r,None,7,m)
for x0,x1,linie,k,n in ((-23.,-11.6,NORDUFER,1,26),(-6.6,-4.4,NORDUFER,1,5),(3.,20.,NORDUFER,1,30),(-23.,-3.4,SUEDUFER,-1,34),(1.2,20.,SUEDUFER,-1,30)):
    for _ in range(n):                              # reeds along the banks
        x, d, _a = linie.bei(linie.quer(grün.uniform(x0,x1)),k*grün.uniform(-.1,.32))
        schilf(x,d,-.36,8)
hecke([(-10.2,-50.2),(-6.7,-52.7),(-2.4,-54.)],.4,.34)
hecke([(2.4,-54.),(6.3,-53.5),(10.6,-51.)],.4,.34)


def beet(x, d, rx, rd, töne, k=.1):
    """A round bed with rings of tulips."""
    m = len(töne)
    for i in range(3*m):
        t = (i+.6)/(3*m)
        n = round(tau*t*(rx+rd)/2/(1.35*k))
        for j in range(n):
            a = tau*(j+.5*(i%2))/n+grün.uniform(-.03,.03)
            blume(x+rx*t*cos(a),d+rd*t*sin(a),.02,töne[i//3],k*grün.uniform(.9,1.15))


beet(-4.9,-58.4,2.,1.5,(ROT,GELB,WEISS,ROSA))
beet(6.6,-59.2,2.,1.5,(GELB,ROT,WEISS,LILA))
beet(-6.6,-7.6,1.1,.7,(GELB,ROT,WEISS))
beet(-.6,-7.9,1.1,.7,(ROT,GELB,WEISS))
for x,d,r in INSELN:                                # the round beds in the garden
    beet(x,d,.9*r,.9*r,(ROSA,WEISS,ROT),.09)
gepflanzt('Büsche und Beete')
frei = lambda x,d: float(kies(x,d)) < -.25 and (NORDUFER.nah(x,d)[0] > 1.2 or SUEDUFER.nah(x,d)[0] < -1.2) and MAUER.nah(x,d)[0] < -.6 and sicht(x,d,2.) and plan.fits(x,d,.1,.1)
wiesenblumen(frei,lambda x,d: .0,-22.,22.,-68.,-48.,120,(GELB,WEISS,ROSÉ,WEISS,GELB,LILA),.085)
wiesenblumen(frei,lambda x,d: .0,-22.,-9.,-48.,-19.,60,(GELB,WEISS,WEISS),.075)
wiesenblumen(frei,lambda x,d: .0,9.,22.,-48.,-19.,50,(GELB,WEISS,WEISS),.075)
wiesenblumen(frei,lambda x,d: .0,-24.,20.,-13.,0.,70,(GELB,WEISS,ROSÉ),.065)
gepflanzt('Wiese')
for (x,d,z),watt,*ton in lampen:
    lamp('Laterne',xyz(x,d,z),watt,.12,*(ton or ('ffbe78',)))
print('Lampen',len(lampen))
