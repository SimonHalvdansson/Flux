"""Göttingen. The goose girl under her wrought-iron canopy in front of the old town hall, on a June day when doctorates are celebrated.

The camera looks along a bearing of 275 degrees, west: x points north, d west. In their true order from left to right stand the Hoher Hagen with its tower
(242 degrees), Saint John's (268), the old town hall (270), Saint James's (318) and the castle ruin of Plesse (5). The town hall shows its east front.
Both churches have their choir in the east, so their towers rise at the far end, behind the roof of the nave.

Moved to fit the frame: the directions are squeezed to about a third, Saint James's, the clinic and the Plesse come in from the right, the portico of the
university hall and the dome of the old observatory from behind the viewer. The fountain is drawn about twice as large as its neighbours.
Everything on the square follows one natural perspective: maß(d) is the length of a real metre at the depth d.
All shapes, proportions and colours come from memory.
"""
from math import atan2, ceil, cos, exp, hypot, log, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

ZIEL, NEIGUNG = 4.27, radians(14.5)
aim_camera(xyz(0.,-focus*cos(NEIGUNG),ZIEL+focus*sin(NEIGUNG)),14.5,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ZIEL))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import lathe, rings

los, frei, linse = Random(1737), Plots(), bd.Lens()             # the university opened in 1737
KANTE = .4265                                                   # the last roofs of the town, from the top of the frame
BRUNNEN = (0.,-2.5)


def maß(d):
    """Metres of the scene for one real metre at depth d."""
    return .5-.0104*(d+2.5) if d < -2.5 else max(.24,.5-.022*(d+2.5))


# --- Materials -------------------------------------------------------------------------------------------------------


def band(g, wert, unten, oben, viel=1.):
    return g.node('MapRange',wert,unten,oben,0.,viel).outputs[0]


def verlauf(g, t, *stufen):
    """A run of colours, given as (place, tone)."""
    n = g.node('ValToRGB',t)
    e = n.color_ramp.elements
    e[0].position, e[1].position = stufen[0][0], stufen[-1][0]
    e[0].color, e[1].color = color(stufen[0][1]), color(stufen[-1][1])
    for ort,ton in stufen[1:-1]:
        e.new(ort).color = color(ton)
    return n.outputs[0]


def grund(g, bild):
    """Lay a colour over what the surface has already. bild makes the new colour from the old one."""
    s = g.bs.inputs['Base Color']
    g.set(s,bild(s.links[0].from_socket if s.is_linked else tuple(s.default_value)))


def putz(name, ton, schatten, flecken=.3):
    """Plaster with faint clouds and streaks of rain."""
    g = bd._Graph(surface(name,ton,.88,texture=(schatten,(1.9,1.9,2.4),.006)))
    grund(g,lambda c: g.blend(band(g,g.noise(1.2,4.,(3.4,3.4,.5)),.56,.8,flecken),c,color('9a8672')))


def leuchtend(name, ton, kalt=None, **stark):
    """A surface that shines by itself, with a strength for each time of day. kalt is its colour without the light."""
    mat = surface(name,ton,.6 if kalt is None else .28,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if kalt:
        bs.inputs['Base Color'].default_value = color(kalt)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',stark[m],f)


def tuch(name, hell, dunkel, licht=0.):
    """Cloth. After dark the parasols let the lamplight below them through."""
    g = bd._Graph(surface(name,hell,.9,texture=(dunkel,(1.7,1.7,.8),.008)))
    if licht:
        g.set(g.bs.inputs['Emission Color'],g.blend(.6,g.bs.inputs['Base Color'].links[0].from_socket,color('ff9f4c'),'MULTIPLY'))
        g.set(g.bs.inputs['Emission Strength'],g.daily({m: licht*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.1,.28,.8,1.))}))


for n,a,b in (('weiß','f3ecdd','d6cbb6'), ('creme','f0e0bd','d0ba90'), ('ocker','e2b46c','bd8d4a'), ('gelb','efcf85','cfa858'), ('rosé','e7bba6','c79480'), ('grün','c6d0ae','9fab86'),
              ('blau','bccbd0','93a6ae'), ('grau','d5cec1','aea594'), ('ziegel','bb7259','8f4f3d')):
    putz('Gefach '+n,a,b)
for n,a,b in (('Pfanne','bd5539','87372a'), ('Pfanne alt','9d4c39','6c3227'), ('Pfanne hell','cb6a49','97452f'), ('Pfanne braun','8a5342','5b3930')):
    city_pantiles(n,a,b,rib=.13,course=.06)
for n,a,b in (('Balken','4a3428','2f2019'), ('Balken braun','6a4833','46301f'), ('Balken rot','7f342a','56211c'), ('Balken grau','5f5a52','413d37'),
              ('Holz','96683f','664428'), ('Holz hell','c69e66','98704a'), ('Holz dunkel','6a4a33','47301f'), ('Weide','c39c5e','8d6b3a')):
    surface(n,a,.8,texture=(b,(5.,5.,1.2),.01))
for n,a,b in (('Stein','bdae95','90826c'), ('Stein hell','ddd2bd','b8ac95'), ('Sockel','a2917d','776a5b'), ('Ziegelstein','a95c45','7a3e30')):
    surface(n,a,.86,texture=(b,(2.2,2.4,2.8),.012))
city_bond(surface('Kalkstein','e9ddc6',.88,texture=('c4b697',(1.6,1.6,2.2),.014)),True,course=.17)
city_bond(surface('Kalkstein glatt','f0e6d2',.86,texture=('d2c5a9',(1.8,1.8,2.2),.01)),True,course=.3)
surface('Ruinenstein','cdbfa6',.9,texture=('a5957b',(2.2,2.2,2.6),.02))
city_bond(surface('Johannisstein','81776b',.92,texture=('564e46',(1.5,1.5,1.9),.03)),True,course=.2)
surface('Johannis Kante','a3988a',.9,texture=('756b60',(2.,2.,2.),.016))
city_bond(surface('Jakobistein','a98a74',.92,texture=('77604f',(1.6,1.6,2.),.025)),True,course=.13)
surface('Brunnenstein','c9a386',.82,texture=('9d775d',(2.4,2.4,2.8),.014))
surface('Brunnenstein hell','dcbfa4',.8,texture=('b4937a',(2.4,2.4,2.8),.012))
for n,a in (('Hecke','4f7a3a'), ('Hecke hell','7a9f50')):
    surface(n,a,.9)
surface('Schiefer','4c5058',.62,texture=('33363d',(2.,2.,5.),.012))
surface('Kupfer','6fae98',.5,.3,('46806f',(2.,2.,.8),.008))
surface('Eisen','2c2f33',.45,.4)
surface('Laubeisen','2f4a3c',.42,.45,('1d3129',(5.,5.,5.),.01))
surface('Bronze','6f7a5c',.4,.55,('3f4a3a',(3.5,3.5,2.6),.01))
surface('Bronze hell','9aa37c',.36,.5,('6b7558',(4.,4.,3.),.008))
surface('Gold','ecb845',.28,.72)
surface('Dunkel','2b2725',.9)
surface('Rahmen','f6f1e6',.5)
surface('Haut','dda581',.6)
surface('Haut braun','a8714e',.6)
for n,a,b in (('rot','c8382f','9c2822'), ('weinrot','8c2f3c','6b222d'), ('gelb','efb83c','cc902a'), ('grün','4f8a4a','3a6a37'), ('weiß','faf5e8','e4d9c2'), ('blau','35578f','263f69'), ('hellblau','7fb0cf','5d8fb0'),
              ('rosa','df8f98','bd6a74'), ('lila','77508c','583a69'), ('braun','7d5638','5c3e28'), ('schwarz','29262b','1b191d'), ('grau','8f8d8a','6e6c69'), ('türkis','3f9c97','2c7571'), ('orange','e8803a','c0602a')):
    tuch('Stoff '+n,a,b)
    if n in ('rot','gelb','grün','weiß','blau','orange','weinrot'):
        tuch('Schirm '+n,a,b,.3)
for n,a in (('rot','b43a2c'), ('blau','2f5a96'), ('gold','e3ab3e'), ('grün','3f7a4c'), ('weiß','f2e8d2')):
    surface('Farbe '+n,a,.7,texture=(bd._shade(a,.78),(4.,4.,4.),.004))
leuchtend('Fenster warm','ffbd6c','4d5a66',day=0.,evening=.1,dusk=1.,night=1.4,dawn=.28)
leuchtend('Fenster','ffc680','5d6d78',day=0.,evening=.03,dusk=.28,night=.36,dawn=.08)
leuchtend('Birne','ffce7a','ffe7b8',day=.35,evening=1.5,dusk=6.5,night=8.,dawn=2.)
lampen = []                                                     # (name, place, power, radius, colour, target) of the lamps


# --- Geometry --------------------------------------------------------------------------------------------------------


class Rahmen(city_parts):
    """Local axes inside another mesh: u to the right, v away, w up. k is its scale."""
    def __init__(self, b, x=0., d=0., z=0., dreh=0., k=1.):
        super().__init__()
        self.b, self.at, self.k = b, (x,d,z), k
        self.c, self.s = cos(dreh)*k, sin(dreh)*k

    def ort(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.b.ort(*p) if isinstance(self.b,Rahmen) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.b.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def wurzel(q):
    while isinstance(q,Rahmen):
        q = q.b
    return q


def rund(q, von, viele):
    """Note that these faces of a batch belong to a round form."""
    wurzel(q).__dict__.setdefault('runde',[]).append((von,von+viele))


def fertig(q, name, x=0., d=0., z=0., dreh=0.):
    """Hand a finished batch to Blender. Only the forms that were noted as round get round shading."""
    ob = q.draw(name,x,d,z,dreh)
    if ob and getattr(q,'runde',None):
        zeichen = np.zeros(len(ob.data.polygons),bool)
        for a,e in q.runde:
            zeichen[a:e] = True
        ob.data.polygons.foreach_set('use_smooth',zeichen.tolist())
    return ob


def einheit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def glied(q, weg, radien, m, n=6, enden=True):
    """A limb or a body round a path. radien holds the half width across it and its half height."""
    P = np.array(weg,float)
    R = np.array([(r,r) if np.isscalar(r) else r for r in radien],float)
    T = einheit(np.gradient(P,axis=0))
    seite = np.array((0.,1.,0.)) if abs(einheit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = einheit(seite-(T@seite)[:,None]*T)
    B, a, k = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if enden:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    von = len(wurzel(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    rund(q,von,(k-1)*n)


def gedreht(q, u, v, profil, m, n=8, rot=0., **mehr):
    """A turned form with round shading."""
    von = len(wurzel(q).fs)
    lathe(q,u,v,profil,m,n,rot,**mehr)
    rund(q,von,(len(profil)-1)*n)


def kugel(q, c, r, m, n=8, h=None):
    """A ball round c, or an egg h high."""
    h = h or r
    gedreht(q,c[0],c[1],[(c[2]-h,.12*r),(c[2]-.72*h,.7*r),(c[2]-.1*h,r),(c[2]+.5*h,.84*r),(c[2]+.86*h,.5*r),(c[2]+h,.1*r)],m,n)


def balken(q, a, b, l, h, m):
    """A straight beam from a to b, l wide and h high."""
    a, b = np.array(a,float), np.array(b,float)
    t = einheit(b-a)
    seite = np.array((0.,1.,0.)) if abs(t[1]) < .8 else np.array((1.,0.,0.))
    A = einheit(seite-(t@seite)*t)
    B = np.cross(t,A)
    q.add([tuple((p+A*i*l/2+B*j*h/2).tolist()) for p in (a,b) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))],
          [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def tafel(f, u0, u1, z0, z1, y, m):
    """An upright pane in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def seiten(q, w, l):
    """The four sides of a house w wide and l deep, each with its own axes: front, right, back and left."""
    return [(Rahmen(q,*p,0.,a),b) for p,a,b in (((0.,0.),0.,w), ((w/2,l/2),pi/2,l), ((0.,l),pi,w), ((-w/2,l/2),-pi/2,l))]


def bogen(u, z, w, h, n=6, spitz=True):
    """Outline of an opening, counterclockwise from its lower left, with a pointed or a round head."""
    r = w/2
    if spitz:
        oben = [((w*cos((1-abs(t))*pi/3)-r)*(-1 if t > 0 else 1),w*sin((1-abs(t))*pi/3)) for t in [i/n*2-1 for i in range(n+1)]]
        kopf = w*sin(pi/3)
    else:
        oben, kopf = [(r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)], r
    return [(u-r,z),(u+r,z)]+[(u+a,z+h-kopf+b) for a,b in oben]


def blatt(f, punkte, y, m):
    """A flat shape in the plane v = y."""
    f.face([(a,y,b) for a,b in punkte],m)


def satteldach(q, w, l, z, h, m, traufe=.1, dick=.05, giebel=None, ort=None):
    """A gabled roof with its ridge along u, on a house w wide and l deep. giebel is the wall of the two gables, ort how far the roof goes past them."""
    s, e, c = h/(l/2), traufe if ort is None else ort, l/2
    for b in (-1,1):
        f = [(-w/2-e,c+b*(l/2+traufe),z-traufe*s),(w/2+e,c+b*(l/2+traufe),z-traufe*s),(w/2+e,c,z+h),(-w/2-e,c,z+h)]
        g = [(a,y,t+dick) for a,y,t in f]
        q.add(f+g,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)] if b < 0 else [(7,6,5,4),(4,5,1,0),(5,6,2,1),(7,4,0,3)],m)
    if giebel:
        for a in (-1,1):
            f = [(a*w/2,0.,z),(a*w/2,l,z),(a*w/2,c,z+h)]
            q.face(f if a > 0 else f[::-1],giebel)


def walmdach(q, w, l, z, h, m, traufe=.1, u=0., v=0.):
    """A hipped roof with its ridge along the longer side. (u, v) is the middle of the house."""
    a, b = w/2+traufe, l/2+traufe
    r, s = (max(.03,a-.8*b),0.) if w >= l else (0.,max(.03,b-.8*a))
    d = [(-a,-b),(a,-b),(a,b),(-a,b)]
    g = [(-r,-s),(r,-s),(r,s),(-r,s)]
    q.add([(u+x,v+y,z) for x,y in d]+[(u+x,v+y,z+h) for x,y in g],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)


# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Marktplatz')


def plan(x, d):
    """The place of a point on the real plan of the square: metres to the right of the fountain, metres behind it."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    e = np.minimum(d+2.5,.26/.022)
    m = np.where(d < -2.5,.5-.0104*(d+2.5),.5-.022*e)
    y = np.where(d < -2.5,-np.log(np.maximum(m,.05)/.5)/.0104,-np.log(m/.5)/.022+(d+2.5-e)/.24)
    return x/m,y


def grenze(x):
    """The town of the kit begins behind this line."""
    return float(np.interp(x,(-40.,-24.,-14.,-9.,-4.4,-3.9,3.,3.4,9.,14.,24.,40.),(3.,4.,10.,12.4,13.,21.6,21.6,13.,12.6,10.6,4.,3.)))


def pflaster():
    """Grey setts laid in small arcs, with rings and spokes of reddish stone round the fountain. The shader works on the real plan, so the stones shrink with distance."""
    g = bd._Graph(surface('Marktpflaster','b3aaa0',.86,texture=('8f867e',(1.1,1.1,1.1),.006)))
    X, Y = (g.node('Attribute',attribute_name=n).outputs['Fac'] for n in ('Plan X','Plan Y'))
    fächer = g.math('ABSOLUTE',g.math('SINE',g.math('DIVIDE',X,1.7/pi)))
    q = g.math('DIVIDE',g.math('MULTIPLY_ADD',fächer,.5,Y),.27)
    reihe = g.math('FLOOR',q)
    p = g.math('ADD',g.math('DIVIDE',X,.31),g.node('TexWhiteNoise',reihe,noise_dimensions='1D').outputs['Value'])
    ton = g.node('TexWhiteNoise',g.node('CombineXYZ',g.math('FLOOR',p),reihe,0.).outputs[0],noise_dimensions='2D').outputs['Value']
    am_rand = lambda t,w: g.math('GREATER_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',t),.5)),.5-w)
    fuge = g.math('MAXIMUM',am_rand(p,.06),am_rand(q,.07))
    grau = verlauf(g,ton,(.0,'857d77'),(.35,'a39b93'),(.7,'b9b0a5'),(1.,'9c8f86'))
    rot = verlauf(g,ton,(.0,'8d5a4a'),(.4,'a8725f'),(.75,'b98a76'),(1.,'9a6353'))
    r, winkel = g.math('SQRT',g.math('ADD',g.math('MULTIPLY',X,X),g.math('MULTIPLY',Y,Y))), g.math('ARCTAN2',Y,X)
    ring = lambda c,w: g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',r,c)),w)

    def speiche(n, ab, w=.3):
        return g.math('MULTIPLY',g.math('GREATER_THAN',r,ab),g.math('LESS_THAN',g.math('MULTIPLY',r,g.math('ABSOLUTE',g.math('SINE',g.math('MULTIPLY_ADD',winkel,n/2.,pi/2 if n == 16 else 0.)))),w*n/2.))
    weitere = g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.math('SUBTRACT',r,15.1),7.8)),.5)),.36/7.8)
    ringe = g.math('MULTIPLY',g.math('GREATER_THAN',r,12.),weitere)
    kranz = g.math('MULTIPLY',g.math('MULTIPLY',g.math('LESS_THAN',r,11.),g.math('GREATER_THAN',r,8.)),g.math('LESS_THAN',g.math('FRACT',g.math('MULTIPLY',winkel,20./tau)),.5))
    bunt = 0.
    for teil in (ringe,kranz,speiche(16,11.2),speiche(32,34.6),ring(11.2,.35),ring(7.7,.35)):
        bunt = g.math('MAXIMUM',bunt,teil)
    c = g.blend(g.math('MULTIPLY',fuge,.55),g.blend(g.math('MULTIPLY',bunt,.75),grau,rot),color('5f5750'))
    weit = band(g,g.noise(.32,4.),.36,.68,.34)
    g.set(g.bs.inputs['Base Color'],g.blend(weit,c,g.blend(1.,c,color('dccfbd'),'MULTIPLY')))


pflaster()


def markt():
    """The square and the streets round it, up to the first houses of the town."""
    xs = np.arange(-38.,38.1,.8)
    ds = np.concatenate([np.arange(-68.,-46.,1.),np.arange(-46.,-3.,.72),np.linspace(-3.,27.,40)])
    X, D = np.meshgrid(xs,ds,indexing='ij')
    G = np.vectorize(grenze)(X)
    gut = (np.abs(X) < np.vectorize(linse.reach)(D)+3.5)&(D < G+5.)
    gut = gut[1:,1:]|gut[:-1,1:]|gut[1:,:-1]|gut[:-1,:-1]
    n = X.shape[1]
    i, j = np.nonzero(gut)
    wer, zurück = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    t = np.clip((D-G-.1)/.8,0.,1.)
    Z = -.13*t*t*(3.-2.*t)                                      # it slips under the streets of the town
    ob = mesh('Open forum',[xyz(*p) for p in np.stack((X.ravel()[wer],D.ravel()[wer],Z.ravel()[wer]),1).tolist()],zurück.reshape(-1,4).tolist(),'Marktpflaster',True)
    for name,v in zip(('Plan X','Plan Y'),plan(X,D)):
        ob.data.attributes.new(name=name,type='FLOAT',domain='POINT').data.foreach_set('value',v.astype(np.float32).ravel()[wer])


markt()

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Altstadt, Wall und Leinetal')
stadt = bd.City('Altstadt',953,near=14.,far=86.,top=KANTE,level=-.03,turn=.26,shrink=.42,cell=(9.2,7.6),storey=.56,pitch=.4,haze=(.03,.34),start=1.,paint=62.)
WALL = [(-62.,24.),(-38.,37.),(-14.,45.5),(6.,47.),(28.,42.),(62.,22.)]     # the old rampart


def viertel(x, d):
    r, innen = stadt.rng.random(), d < float(np.interp(x,*zip(*WALL)))
    if innen:
        return 'old' if r < .9 else 'park'
    return ('villas' if r < .4 else 'quarter' if r < .72 else 'park' if r < .86 else 'copse') if d < 70. else ('villas' if r < .4 else 'copse' if r < .66 else 'field')


stadt.avenue(WALL,2.4,trees=False)
for x,d,u,v in bd._walk(WALL,1.3):                              # its double row of limes
    for s in (-1.7,-.8,.8,1.7):
        k = stadt.size(d)
        stadt.tree(x-v*s*k,d+u*s*k,.95*k*los.uniform(.82,1.14))


def fassade(f, n, b, z0, z1, w, h, m='Stein hell'):
    """A row of n plain windows with frames across the wall v = 0."""
    for i in range(n):
        u = -b/2+(i+.5)*b/n
        tafel(f,u-w/2-.03,u+w/2+.03,z0-.03,z0+h+.03,-.012,m)
        tafel(f,u-w/2,u+w/2,z0,z0+h,-.02,'Fenster')


def aula():
    """The hall of the university: a white portico with six columns and a pediment before a calm classical house."""
    q = city_parts()
    B, L, H = 4.1, 2.2, 1.62
    q.block(0,L/2,H/2,B,L,H,'Gefach creme')
    q.block(0,L/2-.25,-.25,B+.7,L+1.3,.5,'Stein')               # a low terrace
    q.block(0,L/2,H,B+.12,L+.12,.1,'Stein hell')
    walmdach(q,B,L,H+.04,.62,'Schiefer',.08,0.,L/2)
    for f,b in seiten(q,B,L)[:2]:
        fassade(f,7 if b > 3. else 4,b,.24,0.,.2,.4)
        fassade(f,7 if b > 3. else 4,b,.9,0.,.2,.48)
    q.block(0,-.3,.07,2.5,.75,.14,'Stein hell')
    for i in range(6):
        u = (i-2.5)*.42
        lathe(q,u,-.5,[(.14,.1),(.2,.085),(1.28,.07),(1.34,.1),(1.4,.1)],'Farbe weiß',9)
    q.block(0,-.26,1.49,2.44,.66,.2,'Farbe weiß')
    vs = [(-1.3,-.64,1.59),(1.3,-.64,1.59),(0.,-.64,2.14),(-1.3,.4,1.59),(1.3,.4,1.59),(0.,.4,2.14)]
    q.add(vs,[(0,1,2)],'Farbe weiß')
    q.add(vs,[(1,4,5,2),(3,0,2,5)],'Schiefer')
    for u,h in ((-.7,.12),(-.42,.2),(-.16,.3),(.12,.32),(.4,.21),(.68,.12)):       # carved figures in the pediment
        q.block(u,-.65,1.62+h/2,.1,.04,h,'Stein')
    return q


def bahnhof():
    """The station: a long pale building, two platform roofs and a white train on the line along the Leine."""
    q = city_parts()
    q.block(0,1.1,.36,3.3,.6,.72,'Gefach gelb')
    q.block(0,1.1,.46,1.1,.72,.92,'Gefach gelb')
    walmdach(q,3.3,.6,.72,.24,'Pfanne braun',.05,0.,1.1)
    walmdach(q,1.1,.72,.92,.26,'Pfanne braun',.05,0.,1.1)
    fassade(Rahmen(q,0,.74),5,1.1,.16,0.,.09,.24)
    fassade(Rahmen(q,-1.1,.8),5,1.1,.14,0.,.09,.2)
    fassade(Rahmen(q,1.1,.8),5,1.1,.14,0.,.09,.2)
    for v in (.36,-.5):
        q.block(0,v,.42,3.9,.26,.035,'Stein hell')
        for i in range(8):
            q.block(-1.8+.514*i,v,.21,.03,.03,.42,'Stein')
    for i in range(7):
        u = -2.3+.76*i
        q.block(u,-.08,.16,.73,.17,.24,'Farbe weiß')
        tafel(q,u-.34,u+.34,.18,.25,-.17,'Fenster')
        tafel(q,u-.36,u+.36,.07,.11,-.17,'Farbe rot')
    return q


def turmspitze(h, w, m='Schiefer', wand='Kalkstein'):
    """A small church with a square tower and a pointed steeple."""
    q = city_parts()
    q.block(0,0,.27*h,w,w,.54*h,wand)
    for a in range(4):
        f = Rahmen(q,.5*w*sin(a*pi/2),-.5*w*cos(a*pi/2),0.,a*pi/2)
        blatt(f,bogen(0.,.38*h,.4*w,.11*h,4),-.012,'Dunkel')
    q.block(0,0,.545*h,1.12*w,1.12*w,.02*h,'Stein hell')
    lathe(q,0,0,[(.55*h,.74*w),(.62*h,.44*w),(h,.01)],m,8,pi/8)
    r = Rahmen(q,.36*w,.9*w+.45*h,0.,pi/2)
    q.block(0,.45*h+.4*w,.12*h,1.5*w,.8*h,.24*h,wand)
    satteldach(Rahmen(q,.75*w,.45*h+.4*w,0.,pi/2),.8*h,1.5*w,.235*h,.22*h,'Pfanne alt',.04,.03,wand,.03)
    return q


def vorplatz(u, top, turn, w, l):
    """The place of a monument with an open square of w x l metres in front of it, so that no roof hides it."""
    x, d = stadt.spot(u,top)
    stadt.reserve(x+sin(turn)*l/2*1.02,d-cos(turn)*l/2*1.02-.2,w,l,turn)
    return x,d


stadt.put(aula(),*vorplatz(9.1,.4515,-.12,6.4,9.5),-.12,name='Aula der Universität',haze=.07,flood=.45,scale=1.3,sink=-.45)
stadt.put(bd.domed(2.1,2.2,wall='cream',cap='slate',wings=1.6),*vorplatz(-9.1,.4525,.16,4.6,5.4),.16,name='Alte Sternwarte',haze=.07,flood=.3)
stadt.put(turmspitze(3.1,.62),*stadt.spot(-6.3,.4425),.5,name='Marienkirche',haze=.12,flood=.3)
stadt.put(turmspitze(2.9,.66,'Kupfer','Gefach creme'),*stadt.spot(-12.6,.4475),.7,name='Kirche am Groner Tor',haze=.1,flood=.3)
stadt.put(turmspitze(3.2,.62),*stadt.spot(-17.3,.4505),.4,name='Kirche im Süden',haze=.1,flood=.3)
stadt.put(bahnhof(),*vorplatz(3.4,.4285,-.06,5.6,6.4),-.06,name='Bahnhof',haze=.2,flood=.2,scale=1.12)
for i,(u,v,h,w,l) in enumerate(((10.9,.4315,2.5,3.1,.8),(13.4,.4295,2.9,3.1,.8),(12.2,.4345,1.1,4.6,1.2))):
    stadt.put(bd.skyscraper(h,w,l,style='slab' if i < 2 else 'ribbon',tone='cfc6b8',podium=False),*stadt.spot(u,v),-.2,name=f'Klinikum {i+1}',haze=.24)
stadt.reserve(7.,21.4,2.6,6.6,.06)
stadt.fill(viertel,walls=('f0dcb8','e8c890','efe6d6','d9a986','f3ecdd','cdbb9c','dcd3c2'),roofs=('b4503a','a24630','c0604a','7c4538','a85a42','6c4f45','c67a5a','8d4a3a','5f5b5e'),old=('gable','gabled','gable'),roof=('gable','hip'),
           rise=.44,where=lambda x,d: d > grenze(x),fit=True,apron=.4,lamps=4,lit=.32,glow=.6,leafy=1.,paving='a89c8f',lawn='7f9c50',crops=('8fae58','d8bf6e','a5bb62','c9b35c'))
stadt.stats()
land = bd.plain('Leinetal',1210,near=86.,far=150.,level=float(stadt.base(86.))-.05,top=.4065,turn=.2,shrink=.4,cell=(11.,5.6),haze=(.26,.42),paint=60.,fill=False)
land.river([(-70.,108.),(-30.,112.),(-4.,104.),(16.,109.),(40.,100.),(70.,104.)],2.6)
land.fill(kinds=land.farmland,paving='93905a',lamps=0,glow=.12,roofs=('a65a41','8c4c3a'),walls=('efe6d6','e6d3b0'),crops=('8fae58','dcc26c','a8c063','e3cc7c','7fa04c','c9b45e'),trees=('4d6e3a','6b8b45','3f6236'))

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Buchenwälder')
HÜGEL = {}
HÜGEL['Fern'] = bd.hills('Weserbergland',[(-34,1.1),(-26,1.35),(-19,1.2),(-13,1.32),(-6,1.12),(0,1.25),(5,1.42),(10,1.2),(16,1.38),(22,1.24),(28,1.4),(34,1.2)],d=214.,foot=.4065,haze=.62,seed=5,sky=.2,detail=.5,canopy=0.)
HÜGEL['Solling'] = bd.hills('Solling',[(-34,.7),(-24,.9),(-15,.75),(-8,.8),(-3,.92),(1,1.08),(4.6,1.),(8,.82),(12,1.02),(17,1.16),(23,.98),(34,1.1)],d=194.,foot=.4075,haze=.47,seed=9,sky=.15,detail=.55,canopy=.02)
HÜGEL['Hoher Hagen'] = bd.hills('Hoher Hagen',[(-34,.7),(-26,.86),(-21,.94),(-16,1.02),(-12.6,1.22),(-10.6,1.5),(-9.3,1.78),(-8.4,1.92),(-7.4,1.84),(-6.4,1.46),(-5.2,1.02),(-3,.7),(1,.5),(7,.35),(34,.3)],
                                d=172.,foot=.4085,haze=.33,seed=17,sky=.11,detail=.6,canopy=.05)
HÜGEL['Leinehang'] = bd.hills('Leinehang',[(-34,.9),(-26,1.),(-20,.82),(-15,.7),(-11,.46),(-7,.3),(-2,.34),(2,.5),(5.4,.62),(9,.5),(13,.7),(18,.92),(24,.8),(34,.9)],d=154.,foot=.4095,haze=.22,seed=23,sky=.08,detail=.65,canopy=.09)
HÜGEL['Plesse'] = bd.hills('Plesseburg',[(4.1,-.3),(5.5,.2),(6.5,.95),(7.3,1.42),(8.3,1.5),(9.6,1.34),(12.,1.5),(15.,1.72),(19.,1.6),(24.,1.78),(34,1.7)],d=138.,foot=.4125,haze=.15,seed=31,sky=.06,detail=.7,canopy=.12)



def dorf(h=1.9):
    """A village: a church with a pointed steeple between farmhouses and orchards."""
    q, w = turmspitze(h,.3*h**.5), Random(5)
    for i in range(17):
        u, v = w.uniform(-3.6,3.6), w.uniform(-1.6,1.4)
        if abs(u) < .55:
            continue
        b, l, z = w.uniform(.5,.75), w.uniform(.36,.5), w.uniform(.24,.32)
        r = Rahmen(q,u,v,0.,w.uniform(-.5,.5))
        r.block(0,l/2,z/2,b,l,z,w.choice(('Gefach weiß','Gefach creme','Gefach ziegel')))
        satteldach(r,b,l,z,.24,w.choice(('Pfanne','Pfanne alt','Pfanne braun')),.03,.02,'Gefach creme',.02)
        fassade(r,3,b,.08,0.,.07,.1)
    for i in range(22):
        u, v, r = w.uniform(-4.2,4.2), w.uniform(-1.9,.9), w.uniform(.16,.3)
        if abs(u) > .4 or v > .3:
            lathe(q,u,v,[(-.05,.5*r),(.5*r,r),(1.3*r,.82*r),(1.8*r,.3*r)],w.choice(('Hecke','Hecke hell')),7,i)
    return q


def aussichtsturm(h=2.1):
    """The look-out tower on the Hoher Hagen: a slim concrete shaft with a wide round head."""
    q = city_parts()
    lathe(q,0,0,[(-.2,.1),(.6*h,.07),(.62*h,.2),(.64*h,.24),(.75*h,.24),(.76*h,.17),(.8*h,.16),(.81*h,.03),(h,.008)],'Stein hell',10)
    lathe(q,0,0,[(.665*h,.243),(.72*h,.243)],'Fenster',10,caps=False)
    return q


def burgruine():
    """The ruin of the Plesse: two round towers, a broken curtain wall with a gate and the gable of the great hall."""
    q = city_parts()
    lathe(q,-.95,0,[(-.6,.42),(1.9,.38),(1.93,.44),(2.06,.44),(2.06,.3)],'Ruinenstein',14)
    for i in range(9):
        a = tau*i/9
        q.block(-.95+.39*cos(a),.39*sin(a),2.16,.13,.13,.2,'Ruinenstein')
    lathe(q,1.25,.1,[(-.6,.34),(1.2,.3),(1.22,.37),(1.3,.37),(1.82,.02)],'Ruinenstein',12)
    lathe(q,1.25,.1,[(1.29,.37),(1.84,.01)],'Pfanne alt',12)
    for u,z in ((-.95,.9),(-.95,1.5),(1.25,.8)):
        f = Rahmen(q,u,-.4 if u < 0 else -.23)
        blatt(f,bogen(0.,z,.12,.24,4,False),-.03,'Dunkel')
    x = [(-.62,.95),(-.3,.88),(-.22,.62),(.05,.58),(.12,.8),(.4,.84),(.46,.5),(.72,.46),(.95,.72)]
    for (a,i),(b,j) in zip(x,x[1:]):                            # the ragged wall
        q.add([(a,-.12,-.6),(b,-.12,-.6),(b,-.12,j),(a,-.12,i),(a,.12,-.6),(b,.12,-.6),(b,.12,j),(a,.12,i)],[(0,1,2,3),(3,2,6,7),(5,4,7,6)],'Ruinenstein')
    blatt(q_ := Rahmen(q,.26,-.12),bogen(0.,-.1,.2,.42,6),-.02,'Dunkel')
    for a,b,z in ((-2.4,-2.1,.1),(-2.1,-1.8,.32),(-1.8,-1.55,.26),(-1.55,-1.3,.6),(1.5,1.75,.6),(1.75,2.05,.34)):
        q.block((a+b)/2,0.,z/2-.3,b-a+.01,.2,z+.6,'Ruinenstein')
    f = Rahmen(q,2.35,.05)
    f.face([(-.34,-.1,-.4),(.34,-.1,-.4),(.34,-.1,.7),(0.,-.1,1.15),(-.34,-.1,.7)],'Ruinenstein')
    f.face([(.34,.1,-.4),(-.34,.1,-.4),(-.34,.1,.7),(0.,.1,1.15),(.34,.1,.7)],'Ruinenstein')
    for c in (-1,1):
        f.face([(c*.34,-c*.1,-.4),(c*.34,c*.1,-.4),(c*.34,c*.1,.7),(c*.34,-c*.1,.7)],'Ruinenstein')
        g = [(c*.34,-.1,.7),(c*.34,.1,.7),(0.,.1,1.15),(0.,-.1,1.15)]
        f.face(g if c > 0 else g[::-1],'Ruinenstein')
        blatt(f,bogen(.15*c,.16,.13,.36,5),-.12,'Dunkel')
    return q


def oben(range_, u, teile, name, dreh=0., sink=.12, haze=.3, flood=0., scale=1.):
    """Stand something on the crest of a painted range."""
    x, d, z = range_.crest(u)
    bd.put(teile,name,x,d,z-sink,dreh,haze=haze,flood=flood,paint=True,sky=.1,scale=scale)
    print('OBEN',name,[round(t,3) for t in linse.see(x,d,z)],flush=True)


oben(HÜGEL['Hoher Hagen'],-8.45,aussichtsturm(),'Aussichtsturm auf dem Hohen Hagen',haze=.3)
oben(HÜGEL['Leinehang'],-7.1,dorf(),'Dorf unter dem Hohen Hagen',.1,.1,.24,.2)
oben(HÜGEL['Plesse'],8.1,burgruine(),'Burgruine Plesse',-.12,.2,.2,.5,.92)


def wolke(name, umriss, sohle, d, seed, dicht=.86, haze=.42, ballen=.4, fuß=.18, kimm=.386):
    """A summer cloud with a level base. umriss are (u, h) points of its outline and sohle its height above the skyline kimm, all in frame metres."""
    r = Random(seed)
    us, hs = zip(*umriss)
    links, rechts, hoch, weite = us[0]-ballen, us[-1]+ballen, max(hs)-sohle, .014+.086*ballen
    n, m = round((rechts-links)/weite), max(12,round(1.35*hoch/weite/.7))
    U, H = np.meshgrid(np.linspace(links,rechts,n+1),np.linspace(sohle-.22*hoch,sohle+1.13*hoch,m+1),indexing='ij')
    a, b = U+.2*ballen*bd._fractal(U*2.6,H*2.6,seed,4,.6), H+.2*ballen*bd._fractal(U*2.6+7.,H*2.6,seed+1,4,.6)
    höhe = lambda u: float(np.mean(np.interp([u+k*ballen for k in (-.5,-.25,0,.25,.5)],us,hs)))-sohle
    köpfe, u = [], us[0]
    while u < us[-1]:                                           # a row of heads along the outline, more of them below
        g = r.uniform(.5,1.05)
        köpfe.append((u,g,1.))
        u += 1.1*ballen*g
    fläche = sum((q-p)*(g+h-2*sohle)/2 for (p,g),(q,h) in zip(umriss,umriss[1:]))
    köpfe += [(r.uniform(us[0],us[-1]),r.uniform(.7,1.3),r.random()**.8) for _ in range(round(3.2*fläche/ballen**2))]
    voll = np.clip((np.array([höhe(u) for u in U[:,0]])[:,None]+sohle-H)/ballen-.5,0,1)
    relief = np.zeros_like(U)
    for u,g,t in köpfe:
        q = ballen*g*min(1.,.3+höhe(u)/ballen/2.,.2+.5*min(u-us[0],us[-1]-u)/ballen)
        kuppel = np.clip(1-((a-u)**2+(1.1*(b-sohle-t*max(0.,höhe(u)-.7*q)))**2)/(q*q),0,1)
        voll = np.maximum(voll,kuppel)
        relief = np.maximum(relief,np.where(kuppel > 0,q*np.sqrt(kuppel)+.5*ballen*r.random(),0))
    sanft = lambda t: np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
    relief, steig = bd._blur(relief,1), np.clip((H-sohle)/hoch,0,1)
    deckung = dicht*sanft(bd._blur(voll,1)/.5)*sanft((H-sohle)/(fuß*hoch)+.33+.33*bd._fractal(U*.6,0*U+4.,seed+5,3))
    gu, gh = np.gradient(relief,U[:,0],H[0])
    licht = [np.clip((-1.3*gu*x-1.1*gh*z+w)/np.sqrt(gu*gu+gh*gh+1),0,1)**1.4*(.5+.5*steig) for x,w,z in (bd._suns()[q] for q in ('evening','dawn','day'))]
    mat = bd._painted(name,haze,.65,(3.,.02),'f4f2f4')
    baum = mat.node_tree
    ende = baum.nodes['Material Output'].inputs['Surface']
    misch, offen, anteil = (baum.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    anteil.attribute_name = 'Cover'
    g = bd._Graph(mat)
    g.set(misch.inputs[0],g.math('MULTIPLY',anteil.outputs['Fac'],g.daily(dict(night=.45,dusk=.42,dawn=1.,day=1.,evening=1.))))
    baum.links.new(offen.outputs[0],misch.inputs[1])
    baum.links.new(ende.links[0].from_socket,misch.inputs[2])
    baum.links.new(misch.outputs[0],ende)
    x, z = linse.at(U,kimm-H/linse.rise,d)
    i, j = np.meshgrid(np.arange(n),np.arange(m),indexing='ij')
    k = (i*(m+1)+j)[np.maximum(np.maximum(deckung[1:,1:],deckung[:-1,:-1]),np.maximum(deckung[1:,:-1],deckung[:-1,1:])) > .004]
    ob = mesh('Valley • '+name,np.stack((C*x+S*d,-S*x+C*d,z),-1).reshape(-1,3).tolist(),np.stack((k,k+m+1,k+m+2,k+1),1).tolist(),mat,True)
    eins = np.ones_like(U)
    for label,art,feld,werte in (('Sunlight','FLOAT_COLOR','color',np.stack((1.5*licht[0],1.5*licht[1],2.1*licht[2],eins),-1)),
                                 ('Tint','FLOAT_COLOR','color',np.stack((.93*eins,.92*eins,.94*eins,eins),-1)),
                                 ('Openness','FLOAT','value',.6+.4*steig),('Mist','FLOAT','value',np.clip(haze+.35*(1-steig)*(1-haze),0,.95)),('Cover','FLOAT','value',deckung)):
        ob.data.attributes.new(label,art,'POINT').data.foreach_set(feld,werte.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


for i,(sohle,ballen,dunst,umriss) in enumerate((                # summer clouds over the hills, clear of the sun on both sides
        (.5,.62,.6,[(7.6,.5),(8.2,1.2),(9.6,1.6),(10.8,2.6),(12.2,3.5),(13.8,3.3),(15.,2.5),(16.4,2.2),(17.8,1.4),(19.,.5)]),
        (1.9,.34,.66,[(1.6,1.9),(2.,2.2),(2.9,2.35),(3.7,2.8),(4.5,2.7),(5.2,2.3),(5.9,1.9)]),
        (.5,.62,.6,[(-23.,.5),(-21.6,1.6),(-20.2,2.1),(-18.8,3.3),(-17.2,3.7),(-15.8,2.9),(-14.6,2.2),(-13.4,1.5),(-12.4,.5)]))):
    wolke(f'Wolkenbank {i+1}',umriss,sohle,250.-.1*i,31+i,.8,dunst,ballen,.3)

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Fachwerkhäuser am Markt')
FEST = ('rot','gold','blau')                                    # the colours of the carved friezes


def fenster(f, u, z, w, h, y=0., flügel=2, sprossen=1, rahmen='Rahmen', glas=None, bank=None):
    """A casement window in the plane v = y. (u, z) is the middle of its lower edge."""
    glas = glas or ('Fenster warm' if los.random() < .36 else 'Fenster')
    r = .13*min(w,h)
    tafel(f,u-w/2,u+w/2,z,z+h,y-.022,rahmen)
    a, b = (w-r*(flügel+1))/flügel, (h-r*(sprossen+2))/(sprossen+1)
    for i in range(flügel):
        for j in range(sprossen+1):
            p, q = u-w/2+r+i*(a+r), z+r+j*(b+r)
            tafel(f,p,p+a,q,q+b,y-.029,glas)
    if bank:
        f.block(u,y-.035,z-.02,w+.05,.07,.035,bank)


def strebe(f, a, b, w, y, m):
    """A flat brace w wide from a to b, both (u, z)."""
    (u,z), (s,t) = a, b
    L = hypot(s-u,t-z)
    i, j = -(t-z)/L*w/2, (s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def rosette(f, u, z, r, h, y, farben, n=8):
    """A carved and painted half rosette that opens like a fan above a beam."""
    P = [(u+r*cos(pi*i/n),z+h*sin(pi*i/n)) for i in range(n+1)]
    for i in range(n):
        a, b = P[i], P[i+1]
        i1, i2 = ((u+.42*(p[0]-u),z+.42*(p[1]-z)) for p in (a,b))
        blatt(f,[i1,a,b,i2],y,'Farbe '+farben[i%2])
        blatt(f,[(u,z),i1,i2],y,'Farbe '+farben[2])


def fries(f, u0, u1, z0, z1, y, art, farben):
    """The painted face of a sill beam: a rope, lozenges or small arches."""
    h, L = z1-z0, u1-u0
    n = max(2,round(L/(1.5*h)))
    t = L/n
    for i in range(n):
        u = u0+(i+.5)*t
        a, b = 'Farbe '+farben[i%2], 'Farbe '+farben[2]
        if art == 'tau':
            f.face([(u-.5*t,y,z0+.12*h),(u,y,z0+.12*h),(u+.5*t,y,z1-.12*h),(u,y,z1-.12*h)],a)
        elif art == 'raute':
            f.face([(u-.44*t,y,z0+h/2),(u,y,z0+.1*h),(u+.44*t,y,z0+h/2),(u,y,z1-.1*h)],a)
            f.face([(u-.17*t,y-.006,z0+h/2),(u,y-.006,z0+.32*h),(u+.17*t,y-.006,z0+h/2),(u,y-.006,z1-.32*h)],b)
        else:
            blatt(f,[(u-.4*t,z0+.1*h),(u+.4*t,z0+.1*h),(u+.28*t,z0+.7*h),(u,z1-.1*h),(u-.28*t,z0+.7*h)],y,a)


def geschoss(f, b, z, s, n, holz, y=0., zier=None, muster='fächer', art='tau', offen=None, vorn=True):
    """One storey of timber framing on the wall v = y, b wide and s high, in n bays: sill, posts, rail and plate, and in the parapet painted rosettes, crosses or braces.

    offen names the bays with a window, zier the three colours of the ornament.
    """
    t, p = b/n, .085*s
    zu, zf, zo = z+.14*s, z+.42*s, z+.9*s
    f.block(0.,y-.02,z+.07*s,b+.02,.06,.14*s,holz)
    f.block(0.,y-.012,z+.95*s,b+.01,.045,.1*s,holz)
    if zier and vorn:
        fries(f,-b/2+.02,b/2-.02,z+.012*s,z+.128*s,y-.056,art,zier)
    tafel(f,-b/2,b/2,zf-.032*s,zf+.032*s,y-.012,holz)
    offen = offen if offen is not None else range(n)
    for i in range(n+1):
        u = min(b/2-p/2,max(-b/2+p/2,-b/2+i*t))
        tafel(f,u-p/2,u+p/2,zu,zo,y-.0165,holz)
    for i in range(n):
        u, e = -b/2+(i+.5)*t, t/2-p/2
        if i in offen:
            fenster(f,u,zf+.05*s,min(.74*t,.62*s),.41*s,y)
        elif i%2:
            strebe(f,(u-e,zu),(u+e,zo),.75*p,y-.008,holz)
        else:
            strebe(f,(u+e,zu),(u-e,zo),.75*p,y-.008,holz)
        if i not in offen:
            continue
        if muster == 'fächer' and zier and vorn:
            rosette(f,u,zu+.004,min(e*.96,1.25*(zf-.032*s-zu)),.92*(zf-.032*s-zu),y-.01,zier,8 if t > .5 else 6)
        elif muster == 'kreuz':
            strebe(f,(u-e,zu),(u+e,zf-.03*s),.6*p,y-.006,holz)
            strebe(f,(u-e,zf-.03*s),(u+e,zu),.6*p,y-.0095,holz)
        elif muster == 'fuß':
            for c in (-1,1):
                f.face([(u+c*e,y-.008,zu),(u+c*.28*e,y-.008,zu),(u+c*e,y-.008,zf-.03*s)][::-c],holz)
        else:
            tafel(f,u-.4*p,u+.4*p,zu,zf,y-.008,holz)


def giebelfeld(f, b, z, h, holz, wand, y=0., s=.9, zier=None, über=.05, fein=True):
    """A framed gable in floors that lean out one over the other. Returns how far the last one stands proud."""
    j, w, vor = 0, 0., 0.
    while w < .84*h:
        o = min(h,w+s)
        a, c = b/2*(1-w/h), b/2*(1-o/h)
        vor = über*j
        P = [(-a,z+w),(a,z+w),(c,z+o),(-c,z+o)] if c > .04 else [(-a,z+w),(a,z+w),(0.,z+h)]
        v = y-vor
        breit = lambda t: b/2*(1-(w+t*s)/h)                     # half the width of the gable at the share t of this floor
        f.face([(u,v,q) for u,q in P],wand)
        f.block(0.,v+.01,z+w+.06*s,2*a-.12*s*b/h,.07,.12*s,holz)
        if zier:
            fries(f,.02-breit(.11),breit(.11)-.02,z+w+.012*s,z+w+.108*s,v-.03,'raute' if j%2 else 'tau',zier)
        for c_ in (-1,1):
            strebe(f,(c_*(breit(.1)-.04),z+w+.1*s),(c_*max(.0,c-.04),z+o),.08*s,v-.0205,holz)
        if c > .14:
            n = max(1,round(2*c/(.62*s)))
            t = 2*c/n
            for i in range(n+1):
                u = min(c-.05*s,max(.05*s-c,-c+i*t))
                tafel(f,u-.04*s,u+.04*s,z+w+.12*s,z+o,v-.0165,holz)
            tafel(f,.02-breit(.46),breit(.46)-.02,z+w+.4*s,z+w+.455*s,v-.012,holz)
            for i in range(n):
                if fein or i%2 == 0:
                    fenster(f,-c+(i+.5)*t,z+w+.47*s,.62*min(t,.62*s),.36*s,v)
        elif a > .16:
            fenster(f,0.,z+w+.3*s,.3*s,.3*s,v,1,1)
        w, j = o, j+1
    return vor


def gaube(q, u, zt, t, h, l, traufe, dach, holz, wand, s, b=.5):
    """A gabled dormer in the front slope. zt is the height of the eaves, t its place on the slope from the eaves (0) to the ridge (1)."""
    k = h/(l/2)
    v, z = t*l/2, zt+t*h
    a, e = b/2, .62*s*.8
    f = Rahmen(q,u,v)
    f.block(0.,.5*e/k,z+.5*e,b,e/k,e,wand)
    fenster(f,0.,z+.12*e,.7*b,.72*e)
    for c in (-1,1):
        tafel(f,c*(a-.03)-.03,c*(a-.03)+.03,z,z+e,-.0325,holz)
    g = .62*b
    f.face([(-a,0.,z+e),(a,0.,z+e),(0.,0.,z+e+g)],wand)
    tief = (e+g)/k
    for c in (-1,1):
        r = [(c*(a+.07),-.09,z+e-.07*g/a),(0.,-.09,z+e+g+.02),(0.,tief+.02,z+e+g+.02),(c*(a+.07),e/k-.02,z+e-.07*g/a)]
        f.face(r if c > 0 else r[::-1],dach)
        strebe(f,(c*(a+.05),z+e-.05),(0.,z+e+g),.05,-.096,holz)


def kamin(q, u, v, zu, zo, b=.3):
    q.block(u,v,(zu+zo)/2,b,.8*b,zo-zu,'Ziegelstein')
    q.block(u,v,zo+.02,1.25*b,1.05*b,.06,'Sockel')
    for e in (-.22,.22):
        q.vertical(u+e*b,v,zo+.04,zo+.16,.1*b+.01,'Pfanne alt',.08*b+.01,n=6)


def erdgeschoss(f, b, s, n, holz, wand, tür=0, laden=None, y=0.):
    """A ground floor of wide windows between posts on a stone plinth, with an arched door and perhaps an awning."""
    t = b/n
    f.block(0.,y-.02,.05*s,b+.04,.07,.1*s,'Sockel')
    tafel(f,-b/2,b/2,.88*s,.985*s,y-.012,holz)
    for i in range(n+1):
        u = min(b/2-.05*s,max(-b/2+.05*s,-b/2+i*t))
        tafel(f,u-.05*s,u+.05*s,.1*s,.88*s,y-.0165,holz)
    for i in range(n):
        u = -b/2+(i+.5)*t
        if i == tür:
            blatt(f,bogen(u,.1*s,min(.62*t,.5*s),.74*s,6),y-.02,'Stein hell')
            blatt(f,bogen(u,.1*s,min(.46*t,.38*s),.64*s,6),y-.027,los.choice(('Farbe rot','Farbe grün','Farbe blau','Holz dunkel')))
        else:
            fenster(f,u,.2*s,.76*t,.58*s,y,2 if t < .9 else 3,1,rahmen=los.choice(('Rahmen','Stein hell')),glas='Fenster warm' if laden or los.random() < .5 else None)
    if laden:
        for i in range(n):
            if i == tür:
                continue
            u, m = -b/2+(i+.5)*t, 6
            for k in range(m):
                a, e = u-.44*t+.88*t*k/m, u-.44*t+.88*t*(k+1)/m
                f.face([(a,y-.42*s,.66*s),(e,y-.42*s,.66*s),(e,y-.03,.86*s),(a,y-.03,.86*s)],'Schirm '+(laden if k%2 else 'weiß'))
                f.face([(a,y-.42*s,.6*s),(e,y-.42*s,.6*s),(e,y-.42*s,.66*s),(a,y-.42*s,.66*s)],'Schirm '+(laden if k%2 else 'weiß'))


def fachwerkhaus(name, x, d, dreh, w, l, stock, s, holz='Balken', wand='Gefach weiß', dach='Pfanne', *, giebel=False, zwerch=0., gauben=0, zier=FEST, muster='fächer', art='tau', laden=None,
                 first=None, kamine=1, n=None, über=.1, tür=0, offen=None, blumen=False, seite=0):
    """A timber-framed town house. Its front lies in v = 0 and faces -v, every storey leans out over the one below. (x, d) is the middle of the front.

    giebel turns the gable to the square, zwerch is the width of a gabled bay over the middle, seite the side that stands free: -1 left, 1 right.
    """
    q = city_parts()
    n = n or max(3,round(w/(.66*s)))
    e = über*s
    h = first or (.62*w if giebel else .52*l)
    top = stock*s
    vor = e*(stock-1)
    for j in range(stock):
        q.block(0.,(l-e*j)/2,(j+.5)*s,w,l+e*j,s,'Stein hell' if j == 0 and los.random() < .4 else wand)
    f = Rahmen(q)
    erdgeschoss(f,w,s,n,holz,wand,tür,laden)
    m = 2*n-1
    for j in range(1,stock):
        y = -e*j
        for i in range(m+1):                                    # the heads of the joists below the overhang
            f.block(-w/2+.05+(w-.1)*i/m,y+.05*s+.01,j*s-.045*s,.075*s,.12*s,.085*s,holz)
        geschoss(f,w,j*s,s,n,holz,y,zier,muster if j == 1 or muster != 'fächer' else ('kreuz' if j%2 == 0 and stock > 3 else 'fächer'),art if j%2 else 'raute',offen)
        if blumen:
            for i in range(n):
                if los.random() < .6:
                    KÄSTEN.append((name,-w/2+(i+.5)*w/n,y-.1,(j+.44)*s,.62*w/n))
    for c in ((-1,1) if not seite else (seite,)):               # the free side
        g = Rahmen(q,c*w/2,l/2,0.,c*pi/2)
        k = max(2,round(l/(.8*s)))
        if seite:
            g.block(0.,-.02,.05*s,l+.03,.06,.1*s,'Sockel')
            for j in range(stock):
                geschoss(g,l,j*s+(.1*s if j == 0 else 0.),s*(.9 if j == 0 else 1.),k,holz,-.0,zier if j else None,'kreuz',art,range(0,k,2) if j else range(1,k,2),vorn=j == stock-1)
    if giebel:
        r = Rahmen(q,0.,0.,0.,pi/2)
        raus = giebelfeld(f,w,top,h-.05,holz,wand,-vor,.88*s,zier)
        L = l+vor+raus
        a = Rahmen(r,l/2-(vor+raus)/2,-w/2)
        satteldach(a,L,w,top,h,dach,.09,.05,None,.1)
        q.face([(w/2,l,top),(-w/2,l,top),(0.,l,top+h)],wand)
        for c in (-1,1):                                        # barge boards
            strebe(f,(c*(w/2+.08),top-.06),(0.,top+h+.03),.09,-vor-raus-.105,holz)
        for i in range(kamine):
            kamin(q,(.24 if i%2 == 0 else -.24)*w,l*(.35+.3*i),top+.4*h,top+h+.3*s,.3*s)
    else:
        L = l+vor
        a = Rahmen(q,0.,-vor)
        satteldach(a,w,L,top,h,dach,.12,.05,wand,.05)
        for c in (-1,1):
            if seite == c or not seite:
                g = Rahmen(q,c*w/2,(l-vor)/2,0.,c*pi/2)
                if seite:
                    giebelfeld(g,L,top,h-.05,holz,wand,-.004,.86*s,None,0.,False)
                for b in (-1,1):
                    strebe(g,(b*(L/2+.1),top-.1*h/(L/2)),(0.,top+h+.03),.09,-.056,holz)
        if zwerch:
            b = zwerch*w
            g = Rahmen(a,0.,-.04)
            hoch = .86*s
            g.block(0.,.5*hoch/(h/(L/2)),top+hoch/2,b,hoch/(h/(L/2))+.02,hoch,wand)
            geschoss(g,b,top,hoch,max(2,round(b/(.6*s))),holz,-.012,zier,'kreuz',art)
            gh = .62*b
            giebelfeld(g,b,top+hoch,gh,holz,wand,-.05,.8*s,zier,.03)
            k = h/(L/2)
            for c in (-1,1):
                t = [(c*(b/2+.1),-.2,top+hoch-.1*gh/(b/2)),(0.,-.2,top+hoch+gh+.05),(0.,min(L/2,(hoch+gh)/k),top+hoch+gh+.05),(c*(b/2+.1),(hoch-.1)/k,top+hoch-.1*gh/(b/2))]
                g.face(t if c > 0 else t[::-1],dach)
                strebe(g,(c*(b/2+.08),top+hoch-.08*gh/(b/2)),(0.,top+hoch+gh+.03),.08,-.207,holz)
        plätze = [((i+.5)/gauben-.5)*(w-.3) for i in range(gauben)]
        for i,u in enumerate(plätze):
            if zwerch and abs(u) < .5*zwerch*w+.3*s:
                continue
            gaube(a,u,top,.16,h,L,.12,dach,holz,wand,s,.52*s)
        for i in range(kamine):
            kamin(a,(.36 if i%2 == 0 else -.3)*w,L*(.56+.05*i),top+.7*h,top+h+.34*s,.3*s)
    HÄUSER[name] = (x,d,dreh)
    frei.reserve(*Rahmen(None,x,d,0.,dreh).ort(0.,l/2)[:2],w+.1,l+2*vor+.1,dreh,fixed=True)
    return fertig(q,name,x,d,0.,dreh)


KÄSTEN, HÄUSER = [], {}
fachwerkhaus('Haus Johanniskirchhof',-7.2,2.7,-.2,2.8,3.4,3,.92,'Balken','Gefach creme','Pfanne',giebel=True,n=4,laden='rot',seite=1,blumen=True)
fachwerkhaus('Haus am Kornmarkt',-10.2,1.7,-.12,3.,3.5,3,.95,'Balken rot','Gefach weiß','Pfanne alt',zwerch=.42,gauben=2,n=5,muster='kreuz',art='raute',laden='grün',tür=2,blumen=True)
fachwerkhaus('Eckhaus',7.18,2.6,.3,3.3,3.5,3,1.02,'Balken','Gefach ocker','Pfanne',giebel=True,n=5,laden='weinrot',tür=0,seite=-1,blumen=True)
fachwerkhaus('Haus Barfüßerstraße',10.1,2.4,-.42,3.1,3.5,3,.95,'Balken braun','Gefach ocker','Pfanne hell',zwerch=.4,gauben=2,n=5,laden='blau',tür=3,blumen=True)
for i,(x,d,w,l,st,s,h_,wa,da,k) in enumerate((
        (-13.,-.9,3.3,3.7,3,1.,'Balken','Gefach gelb','Pfanne',dict(giebel=True,n=5,laden='gelb',tür=2)),
        (-15.6,-3.5,3.7,3.9,3,1.1,'Balken grau','Gefach weiß','Pfanne braun',dict(gauben=3,n=5,muster='fuß',art='bogen',tür=1,blumen=True)),
        (-18.4,-6.5,4.1,4.1,3,1.2,'Balken braun','Gefach rosé','Pfanne',dict(zwerch=.4,gauben=2,n=5,laden='weinrot',tür=4)),
        (-21.6,-9.8,4.5,4.3,3,1.28,'Balken','Gefach grün','Pfanne alt',dict(giebel=True,n=5,muster='kreuz',tür=0)),
        (13.1,-.9,3.3,3.7,3,1.,'Balken rot','Gefach weiß','Pfanne',dict(gauben=3,n=5,laden='rot',tür=2)),
        (15.7,-3.5,3.7,3.9,4,1.02,'Balken','Gefach creme','Pfanne alt',dict(giebel=True,n=5,tür=0,zier=('blau','gold','rot'),laden='grün',blumen=True)),
        (18.5,-6.5,4.1,4.1,3,1.2,'Balken braun','Gefach gelb','Pfanne',dict(zwerch=.42,gauben=2,n=6,muster='kreuz',art='raute',tür=3)),
        (21.7,-9.8,4.5,4.3,3,1.28,'Balken','Gefach weiß','Pfanne braun',dict(giebel=True,n=5,laden='orange',tür=2)))):
    fachwerkhaus(f'Markthaus {i+1}',x,d,.8 if x < 0. else -.8,w,l,st,s,h_,wa,da,**k)

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Altes Rathaus')
RATHAUS, RB, RL = (-.45,3.9,.05), 9., 4.7                       # the middle of its front, its width and its depth


def bogenwand(f, u0, u1, z0, z1, w, h, y0, y1, m, n=6, spitz=True):
    """A wall with an arched opening w wide and h high in its middle. y0 is its front, y1 its back."""
    c = (u0+u1)/2
    P = bogen(c,z0,w,h,n,spitz)[1:]+[(c-w/2,z0)]
    for y,s in ((y0,1),(y1,-1)):
        for a,b in ((u0,c-w/2),(c+w/2,u1)):
            f.face([(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)][::s],m)
        for (a,i),(b,j) in zip(P[1:-1],P[2:-1]):
            f.face([(b,y,j),(a,y,i),(a,y,z1),(b,y,z1)][::s],m)
    for (a,i),(b,j) in zip(P,P[1:]):
        f.face([(a,y0,i),(b,y0,j),(b,y1,j),(a,y1,i)][::-1],m)


def spitzfenster(f, u, z, w, h, y=0., stein='Kalkstein glatt', glas='Fenster warm', teile=2, n=8):
    """A pointed window with a moulded frame, mullions and a ring of tracery in its head."""
    r = .11*w+.02
    blatt(f,bogen(u,z-r,w+2*r,h+2*r,n),y-.014,stein)
    f.block(u,y-.04,z-r-.02,w+2.6*r,.09,.05,stein)
    blatt(f,bogen(u,z,w,h,n),y-.022,glas)
    zk = z+h-.866*w
    for i in range(1,teile):
        a = u-w/2+w*i/teile
        tafel(f,a-.035*w-.006,a+.035*w+.006,z,zk+.12*w,y-.03,stein)
    if teile == 2:
        for c in (-1,1):                                        # each half ends in a small arch of its own
            P = bogen(u+c*w/4,z,w/2,zk+.42*w-z,6)[2:]
            for (a,b),(e,g) in zip(P,P[1:]):
                strebe(f,(a,b),(e,g),.05*w+.008,y-.032,stein)
        c, R = zk+.56*w, .1*w
        blatt(f,[(u+R*cos(tau*i/8),c+R*sin(tau*i/8)) for i in range(8)],y-.034,stein)
    for t in (.36,.7):
        tafel(f,u-w/2,u+w/2,z+t*(zk-z),z+t*(zk-z)+.022,y-.026,'Dunkel')


def zinnen(f, b, z, h, m, y=0., dick=.16, w=.4, lücke=.24):
    """Battlements along a parapet b wide, each merlon under a small ridged cap."""
    n = max(2,round((b+lücke)/(w+lücke)))
    t = (b+lücke)/n
    for i in range(n):
        u = -b/2+(i+.5)*t-lücke/2
        e = (t-lücke)/2
        f.block(u,y+dick/2,z+h/2,2*e,dick,h,m)
        rings(f,[[(u+a*(e+.025),y+dick/2+c*(dick/2+.025),z+h+o) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for o in (0.,.03)]+
                [[(u+a*(e-.04),y+dick/2+c*.02,z+h+.1) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Kalkstein glatt')


def ecktürmchen(q, u, v, z0, z1, r, hut, m='Kalkstein'):
    """A small eight-sided turret that hangs on a corner, with battlements and a pointed cap."""
    e = pi/8
    lathe(q,u,v,[(z0-.62,.05),(z0-.5,.12),(z0-.28,.7*r),(z0-.1,.96*r),(z0,1.1*r)],'Kalkstein glatt',8,e)
    lathe(q,u,v,[(z0,r),(z1,r)],m,8,e)
    lathe(q,u,v,[(z1-.05,1.02*r),(z1,1.2*r),(z1+.1,1.2*r)],'Kalkstein glatt',8,e)
    for i in range(8):
        a = tau*i/8
        f = Rahmen(q,u+1.2*r*.924*sin(a),v-1.2*r*.924*cos(a),0.,a)
        f.block(0.,.05,z1+.18,.5*r,.09,.18,m)
        if i in (0,1,7):
            g = Rahmen(q,u+.924*r*sin(a),v-.924*r*cos(a),0.,a)
            blatt(g,bogen(0.,z0+.32*(z1-z0),.3*r,.36*(z1-z0),4),-.012,'Fenster')
    lathe(q,u,v,[(z1+.1,.98*r),(z1+.16,1.04*r),(z1+.1+.55*hut,.42*r),(z1+.1+hut,.012)],'Schiefer',8,e)
    gedreht(q,u,v,[(z1+.1+hut-.04,.02),(z1+.14+hut,.05),(z1+.2+hut,.03),(z1+.38+hut,.006)],'Gold',6)


def rathaus():
    """Pale stone in two storeys: rectangular windows below, tall pointed ones above, a corbel table, battlements, corner turrets and a steep red roof behind them."""
    q = city_parts()
    H1, H2, HZ = 1.62, 3.08, 3.36
    q.block(0.,RL/2,HZ/2-.1,RB,RL,HZ+.0-.2,'Kalkstein')
    q.block(0.,RL/2,.14,RB+.12,RL+.12,.28,'Sockel')
    q.block(0.,RL/2,H1,RB+.1,RL+.1,.09,'Kalkstein glatt')
    for f,b in seiten(q,RB,RL):
        n = round(b/.27)
        for i in range(n):                                      # little arches on corbels carry the parapet
            u = -b/2+(i+.5)*b/n
            f.block(u-.5*b/n,-.05,H2-.05,.06,.1,.2,'Kalkstein glatt')
            blatt(f,bogen(u,H2-.12,.6*b/n,.19,4),-.0165,'Sockel')
        f.block(0.,-.055,H2+.09,b+.22,.13,.1,'Kalkstein glatt')
        f.block(0.,.0,(H2+.14+HZ)/2,b+.16,.16,HZ-H2-.14,'Kalkstein')
        zinnen(f,b+.0,HZ,.3,'Kalkstein',-.08)
    f = Rahmen(q)
    for i in range(7):
        u = (i-3)*1.2
        spitzfenster(f,u,H1+.26,.56,1.04,glas='Fenster warm' if i in (1,2,4,5) else 'Fenster')
        if abs(u-TOR) > .8:
            fenster(f,u,.52,.56,.74,0.,2,2,'Kalkstein glatt',bank='Kalkstein glatt')
            f.block(u,-.03,1.33,.74,.08,.06,'Kalkstein glatt')
    for c in (-1,1):                                            # the ends, seen from the lanes
        g = Rahmen(q,c*RB/2,RL/2,0.,c*pi/2)
        for i in range(3):
            spitzfenster(g,(i-1)*1.25,H1+.26,.56,1.04)
            fenster(g,(i-1)*1.25,.52,.56,.74,0.,2,2,'Kalkstein glatt')
    walmdach(q,RB-.34,RL-.34,HZ-.12,2.05,'Pfanne',0.,0.,RL/2)
    for u in (-2.6,-.9,.9,2.6):
        gaube(Rahmen(q,0.,.17),u,HZ-.12,.24,2.05,RL-.34,0.,'Pfanne','Balken','Gefach weiß',.8,.44)
    for u,v in ((-2.2,RL*.62),(1.7,RL*.6)):
        kamin(q,u,v,HZ+1.,HZ+2.3,.3)
    for u,v in ((-RB/2,0.),(RB/2,0.),(-RB/2,RL),(RB/2,RL)):
        ecktürmchen(q,u,v,2.72,4.05,.36,1.05)
    ecktürmchen(q,TOR,-.04,3.02,4.,.27,.9)
    laube(q,TOR)
    frei.reserve(*Rahmen(None,RATHAUS[0],RATHAUS[1],0.,RATHAUS[2]).ort(0.,RL/2-.5)[:2],RB+.5,RL+1.4,RATHAUS[2],fixed=True)
    fertig(q,'Altes Rathaus',RATHAUS[0],RATHAUS[1],0.,RATHAUS[2])


def laube(q, u):
    """The porch: an open vault on pointed arches over the landing of a flight of steps."""
    b, t, zp, zd = 1.72, .95, .5, 1.86
    f = Rahmen(q,u,0.)
    f.block(0.,-t/2,zp/2,b,t,zp,'Sockel')
    f.block(0.,-t/2,zp+.02,b+.06,t+.03,.05,'Stein hell')
    for i in range(4):
        f.block(0.,-t-.13*(i+.5),(zp-.11*i-.1)/2,b*.86+.1*i,.13,zp-.11*i-.1,'Stein hell' if i%2 else 'Stein')
    for a in (-1,1):                                            # two arches in front, one on each side
        bogenwand(Rahmen(f,a*b/4,-t),-b/4,b/4,zp+.045,zd,.58,1.08,0.,.14,'Kalkstein glatt')
        bogenwand(Rahmen(f,a*b/2,-t/2+.07,0.,a*pi/2),-t/2+.07,t/2-.07,zp+.045,zd,.54,1.08,0.,.14,'Kalkstein glatt')
    f.block(0.,-t/2,zd+.05,b+.14,t+.1,.1,'Kalkstein glatt')
    zinnen(Rahmen(f,0.,-t),b+.04,zd+.1,.17,'Kalkstein glatt',-.02,.1,.24,.14)
    for a in (-1,1):
        zinnen(Rahmen(f,a*(b/2+.02),-t/2,0.,a*pi/2),t-.16,zd+.1,.17,'Kalkstein glatt',0.,.1,.24,.14)
    blatt(f,bogen(0.,zp+.045,.66,1.06,6),-.016,'Holz dunkel')
    tafel(f,-.008,.008,zp+.05,zp+.9,-.021,'Eisen')
    lampen.append(('Laube',Rahmen(None,RATHAUS[0],RATHAUS[1],0.,RATHAUS[2]).ort(u,-.5,1.45),11.,.1,'ffb765',None))


TOR = 2.95                                                      # where the porch stands
rathaus()

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Sankt Johannis und Sankt Jacobi')
JOHANNIS, JACOBI = (-.5,9.7,.05), (7.1,18.6,.06)


def schallfenster(f, z, w, h, y, licht=None):
    """A pointed belfry opening with sloping boards, or a lit window."""
    blatt(f,bogen(0.,z-.05,w+.12,h+.12,6),y-.012,'Johannis Kante')
    blatt(f,bogen(0.,z,w,h,6),y-.02,licht or 'Dunkel')
    if licht:
        tafel(f,-.014,.014,z,z+h*.7,y-.028,'Johannis Kante')
        return
    n = max(3,round(h/.13))
    for i in range(n-1):
        a = z+h*(i+.5)/n
        e = w/2 if a < z+h-.8*w else w/2*(z+h-a)/(.8*w)
        f.face([(-e,y-.05,a),(e,y-.05,a),(e,y-.022,a+.055),(-e,y-.022,a+.055)],'Schiefer')


def kirchturm(q, u, v, r, z0, zh, zs, art):
    """One of the two octagonal towers: two storeys of belfry openings between string courses, and a pointed cap of slate."""
    e, a_ = pi/8, .924
    lathe(q,u,v,[(z0,r),(zh,r)],'Johannisstein',8,e)
    hs = (zh-z0)/2
    for z in (z0+.04,z0+hs,zh-.05):
        lathe(q,u,v,[(z-.05,r),(z-.02,1.07*r),(z+.05,1.07*r),(z+.08,r)],'Johannis Kante',8,e)
    for i in range(8):                                          # corner strips
        a = e+tau*i/8
        q.vertical(u+.985*r*cos(a),v+.985*r*sin(a),z0,zh,.05,'Johannis Kante',n=5)
    for i in (0,1,2,6,7):
        a = tau*i/8
        f = Rahmen(q,u+a_*r*sin(a),v-a_*r*cos(a),0.,a)
        for j in range(2):
            oben = art == 'türmer' and j == 1
            schallfenster(f,z0+hs*j+.24,.3 if oben else .36,(.5 if oben else .66)*hs,0.,('Fenster warm' if i in (0,1) else 'Fenster') if oben else None)
    if art == 'türmer':                                         # the watchman lived below this cap
        P = [(zh,1.08*r),(zh+.08,1.14*r),(zh+.34,.8*r),(zh+.42,.8*r),(zh+.5,.86*r),(zs,.02)]
    else:
        P = [(zh,1.08*r),(zh+.07,1.12*r),(zh+.2,.94*r),(zs,.02)]
    lathe(q,u,v,P,'Schiefer',8,e)
    for i in (0,2,6) if art == 'türmer' else (1,7):             # small dormers at the foot of the cap
        a = tau*i/8
        f = Rahmen(q,u+.8*r*sin(a),v-.8*r*cos(a),0.,a)
        f.block(0.,.05,zh+.2,.2,.2,.22,'Schiefer')
        tafel(f,-.06,.06,zh+.14,zh+.28,-.06,'Dunkel')
        f.face([(-.14,-.08,zh+.3),(.14,-.08,zh+.3),(0.,.0,zh+.52)],'Schiefer')
    kugel(q,(u,v,zs+.03),.055,'Gold',6)
    q.vertical(u,v,zs,zs+.34,.014,'Gold',n=4)
    q.block(u,v,zs+.3,.16,.012,.07,'Gold')


def johanniskirche():
    """A hall church: the choir ends behind the town hall, one steep roof covers the three aisles, and the two towers stand at the far end."""
    q = city_parts()
    n = 5
    P = [(1.3*cos(pi+pi*i/n),1.3+1.3*sin(pi+pi*i/n)) for i in range(n+1)]
    vs = [(u,v,z) for z in (0.,2.5) for u,v in P]
    q.add(vs,[(i,i+1,i+n+2,i+n+1) for i in range(n)],'Johannisstein')
    s = [(1.13*u,1.3+1.13*(v-1.3),2.48) for u,v in P]
    for a,b in zip(s,s[1:]):
        q.face([a,b,(0.,1.6,4.05)],'Pfanne alt')
    for i in range(n):
        (a,b),(c,e) = P[i], P[i+1]
        f = Rahmen(q,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a))
        spitzfenster(f,0.,.8,.42,1.45,0.,'Johannis Kante','Fenster')
    q.block(0.,4.6,1.2,3.9,6.,2.4,'Johannisstein')
    r = Rahmen(q,1.95,4.6,0.,pi/2)
    satteldach(r,6.,3.9,2.35,1.85,'Pfanne alt',.12,.05,'Johannisstein',.06)
    for c in (-1,1):
        f = Rahmen(q,c*1.95,4.6,0.,c*pi/2)
        for i in range(4):
            u = -2.2+1.45*i
            spitzfenster(f,u,.7,.5,1.35,0.,'Johannis Kante','Fenster')
            f.block(u+.72,-.12,1.05,.2,.28,2.1,'Johannis Kante')
    q.block(0.,8.5,1.82,4.7,1.8,3.64,'Johannisstein')
    r = Rahmen(q,.8,8.5,0.,pi/2)
    satteldach(r,1.8,1.6,4.15,.8,'Pfanne alt',.02,.04,'Johannisstein',.02)
    q.block(0.,8.5,3.9,1.6,1.8,.52,'Johannisstein')
    q.block(0.,8.5,3.62,4.8,1.9,.08,'Johannis Kante')
    kirchturm(q,-1.52,8.5,.88,3.66,5.6,7.35,'spitz')
    kirchturm(q,1.52,8.5,.88,3.66,5.6,7.2,'türmer')
    x, d, a = JOHANNIS
    frei.reserve(*Rahmen(None,x,d,0.,a).ort(0.,4.8)[:2],5.2,10.,a,fixed=True)
    fertig(q,'Sankt Johannis',x,d,0.,a)
    for u,z in ((-1.52,7.35),(1.52,7.2)):
        o = Rahmen(None,x,d,0.,a).ort(u,8.5,z)
        print('TURM',[round(t,3) for t in linse.see(*o)],flush=True)


def jacobikirche():
    """Saint James's: one tower, square below, with an octagonal storey and a curved copper cap, behind a steep nave."""
    q = city_parts()
    q.block(0.,2.4,.95,1.9,4.2,1.9,'Jakobistein')
    satteldach(Rahmen(q,.95,2.4,0.,pi/2),4.2,1.9,1.85,1.2,'Pfanne',.08,.05,'Jakobistein',.05)
    n = 5
    P = [(.7*cos(pi+pi*i/n),.35+.7*sin(pi+pi*i/n)) for i in range(n+1)]
    q.add([(u,v,z) for z in (0.,1.75) for u,v in P],[(i,i+1,i+n+2,i+n+1) for i in range(n)],'Jakobistein')
    for (a,b),(c,e) in zip(P,P[1:]):
        q.face([(1.12*a,1.1*b-.04,1.74),(1.12*c,1.1*e-.04,1.74),(0.,.5,2.85)],'Pfanne')
        spitzfenster(Rahmen(q,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a)),0.,.5,.24,1.05,0.,'Stein hell','Fenster',teile=1)
    B, v, z1, z2 = 1.12, 5.1, 3.72, 4.42
    q.block(0.,v,z1/2,B,B,z1,'Jakobistein')
    for z in (1.6,2.65,z1-.03):
        q.block(0.,v,z,B+.1,B+.1,.07,'Stein hell')
    for f,_ in seiten(Rahmen(q,0.,v-B/2),B,B):
        for z,h in ((1.8,.6),(2.85,.68)):
            for c in (-.22,.22):
                blatt(f,bogen(c,z,.26,h,6),-.012,'Stein hell')
                blatt(f,bogen(c,z+.03,.18,h-.08,6),-.02,'Dunkel')
    lathe(q,0.,v,[(z1,.58),(z2,.58)],'Jakobistein',8,pi/8)
    lathe(q,0.,v,[(z2-.06,.58),(z2,.66),(z2+.06,.66)],'Stein hell',8,pi/8)
    for i in range(8):
        a = tau*i/8
        f = Rahmen(q,.536*sin(a),v-.536*cos(a),0.,a)
        blatt(f,bogen(0.,z1+.14,.2,.44,5,False),-.012,'Dunkel')
    gedreht(q,0.,v,[(z2+.06,.64),(z2+.16,.66),(z2+.34,.6),(z2+.5,.4),(z2+.6,.24),(z2+.68,.2)],'Kupfer',16)
    lathe(q,0.,v,[(z2+.68,.19),(z2+.98,.19)],'Kupfer',8,pi/8)
    for i in range(8):
        a = tau*i/8
        tafel(Rahmen(q,.18*sin(a),v-.18*cos(a),0.,a),-.045,.045,z2+.72,z2+.92,-.012,'Dunkel')
    gedreht(q,0.,v,[(z2+.98,.24),(z2+1.08,.26),(z2+1.2,.17),(z2+1.34,.06),(z2+1.75,.014)],'Kupfer',12)
    kugel(q,(0.,v,z2+1.8),.045,'Gold',6)
    x, d, a = JACOBI
    stadt_frei = Rahmen(None,x,d,0.,a).ort(0.,2.8)
    frei.reserve(*stadt_frei[:2],2.2,6.2,a,fixed=True)
    bd.put(q,'Sankt Jacobi',x,d,float(stadt.ground(x,d+3.))-.02,a,haze=.05,flood=.3)
    print('TURM',[round(t,3) for t in linse.see(*Rahmen(None,x,d,float(stadt.ground(x,d+3.)),a).ort(0.,v,z2+1.8))],flush=True)


johanniskirche()
jacobikirche()

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Gänseliesel')
BLÜTEN = ('e23a3c','f7f3ec','f5bd3a','ee8aa5','7d58b4','e8763a','f7dc6c','c33d78','5f8c3c','3f6d33','d94f6d','8fb4e2')
kunst, HOCH = np.random.default_rng(1901), np.array((0.,0.,1.))  # the fountain was set up in 1901
BLUMEN = Batch([foliage('Blüte '+h,h) for h in BLÜTEN])


def lege(stapel, ecken, töne):
    """Add quads given as an array (n, 4, 3) in camera-local metres."""
    von, n = len(stapel.vs), len(ecken)
    p = np.asarray(ecken,float).reshape(-1,3)
    stapel.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    stapel.fs.extend((k,k+1,k+2,k+3) for k in range(von,von+4*n,4))
    stapel.ids.extend(np.asarray(töne).tolist())


def strauß(c, r, h, farben, n=24, grün=(8,9), achse=(0.,0.,1.)):
    """A bunch of flowers that opens along achse: green leaves below and blossoms over a dome. c is the middle of its foot in camera-local metres."""
    c, w = np.asarray(c,float), einheit(np.asarray(achse,float))
    e = einheit(np.cross(w,(0.,1.,0.) if abs(w[1]) < .8 else (1.,0.,0.)))
    M = np.stack((e,np.cross(w,e),w))
    a, t = 2.39996*np.arange(n)+kunst.uniform(0,tau), (np.arange(n)+.5)/n
    raus = np.stack((np.cos(a)*np.sqrt(t),np.sin(a)*np.sqrt(t),0*a),1)
    p = raus*r+HOCH*(h*(1.-.55*t))[:,None]
    nor = einheit(raus*.9+HOCH+kunst.uniform(-.15,.15,(n,3)))
    e1 = einheit(np.cross(nor,HOCH+.01))
    e2, g = np.cross(nor,e1), (r*kunst.uniform(.24,.34,n))[:,None]
    lege(BLUMEN,c+np.stack((p-e1*g,p-e2*g,p+e1*g,p+e2*g),1)@M,np.where(kunst.random(n) < .14,kunst.choice(grün,n),kunst.choice(farben,n)))
    m = 8
    a = tau*np.arange(m)/m+.3
    raus, quer = np.stack((np.cos(a),np.sin(a),0*a),1), np.stack((-np.sin(a),np.cos(a),0*a),1)
    lege(BLUMEN,c+np.stack((raus*.2*r,raus*.8*r-quer*.3*r+HOCH*.45*h,raus*1.22*r+HOCH*.4*h,raus*.8*r+quer*.3*r+HOCH*.45*h),1)@M,kunst.choice(grün,m))


SORTEN = ((0,0,10),(1,1,6),(2,6),(3,3,1),(4,4,11),(5,2),(7,3),(11,1),(0,1,2),(10,3,1))


PAPIER = ('Stoff weiß','Stoff rosa','Stoff grün','Stoff weiß','Stoff hellblau','Stoff gelb')


def gebinde(q, c, r, achse, farben=None, papier=None):
    """A bouquet in its paper: a cone that opens along achse, with the blossoms at its wide end. c is the tip of the cone in the axes of q."""
    c, w = np.asarray(c,float), einheit(np.asarray(achse,float))
    glied(q,(c,c+w*.8*r,c+w*1.45*r),(.14*r,.42*r,.8*r),papier or PAPIER[kunst.integers(len(PAPIER))],7,False)
    o, p = np.array(wurzelort(q,c)), np.array(wurzelort(q,c+w))
    k = float(np.linalg.norm(p-o))
    strauß(o+(p-o)*1.2*r,1.12*r*k,1.05*r*k,farben or SORTEN[kunst.integers(len(SORTEN))],20,achse=(p-o)/k)


def wurzelort(q, p):
    return q.ort(*[float(t) for t in p]) if isinstance(q,Rahmen) else tuple(float(t) for t in p)


def falten(q, reihen, m, n=28, wellen=9, tief=.07):
    """A skirt in folds. reihen are (height, half width, half depth)."""
    vs = []
    for j,(z,a,b) in enumerate(reihen):
        t = tief*(1.-j/(len(reihen)-1))
        vs += [(a*(1.+t*cos(wellen*tau*i/n))*cos(tau*i/n),b*(1.+t*cos(wellen*tau*i/n))*sin(tau*i/n),z) for i in range(n)]
    von = len(wurzel(q).fs)
    q.add(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(reihen)-1) for i in range(n)],m)
    rund(q,von,(len(reihen)-1)*n)


def ganskopf(q, a, b, c, m, r=.02):
    """A goose neck from a over b to the head at c, with its beak pointing on."""
    a, b, c = (np.array(p,float) for p in (a,b,c))
    glied(q,(a,.55*a+.45*b,b,.5*b+.5*c+np.array((0,0,.012)),c),(1.5*r,1.15*r,.95*r,.95*r,1.2*r),m,7,False)
    vor = einheit(np.array((c[0]-b[0],c[1]-b[1],0.))+1e-6)
    glied(q,(c-vor*1.1*r+HOCH*.2*r,c+HOCH*.5*r,c+vor*1.3*r+HOCH*.3*r,c+vor*1.9*r),(.7*r,1.55*r,1.2*r,.6*r),m,7)
    glied(q,(c+vor*1.6*r+HOCH*.1*r,c+vor*3.6*r-HOCH*.5*r),((.62*r,.5*r),(.3*r,.16*r)),'Gold',5)
    return c+vor*3.6*r-HOCH*.5*r


def fensterkästen():
    """Geraniums before some of the windows on the square."""
    q = city_parts()
    for i,(name,u,v,z,b) in enumerate(KÄSTEN):
        x, d, dreh = HÄUSER[name]
        f = Rahmen(q,x,d,0.,dreh)
        f.block(u,v+.02,z,b,.1,.08,'Holz dunkel')
        for j in range(3):
            strauß(f.ort(u+(j-1)*b/3.2,v+.01,z+.04),.105,.12,((0,0,10),(3,1,3),(0,1,0))[i%3],9)
    fertig(q,'Fensterkästen')


def gans(q, m='Bronze hell'):
    """The body of a goose that looks along -v, about .3 long, with folded wings and a short tail."""
    glied(q,((0.,.17,.05),(0.,.11,.025),(0.,.02,.0),(0.,-.08,.012),(0.,-.13,.05)),(.012,.05,.078,.066,.034),m,9)
    for c in (-1,1):
        glied(q,((c*.045,.2,.06),(c*.066,.08,.03),(c*.06,-.05,.03)),((.008,.018),(.02,.052),(.012,.03)),'Bronze',6)


def mädchen(q):
    """The goose girl, one unit tall, looks along -v: a bodice, an apron over a wide skirt, two plaits, a goose under her right arm and a basket with two more on her left."""
    for c in (-1,1):
        glied(q,((c*.045,.0,.3),(c*.045,.0,.14),(c*.048,.004,.035)),(.036,.03,.022),'Bronze hell',7)
        glied(q,((c*.05,.022,.02),(c*.054,-.02,.026),(c*.062,-.075,.012)),((.022,.02),(.026,.02),(.022,.01)),'Bronze hell',7)
    falten(q,((.17,.185,.165),(.185,.186,.166),(.3,.152,.138),(.44,.12,.108),(.55,.092,.08),(.6,.074,.062)),'Bronze')
    von = len(wurzel(q).fs)                                     # the apron
    Z = [(.215,.176,.158),(.3,.158,.144),(.44,.127,.114),(.55,.098,.086),(.6,.08,.068)]
    P = [[(a*sin(t),-b*cos(t)-.006,z) for t in (-.75,-.4,0.,.4,.75)] for z,a,b in Z]
    q.add([p for r in P for p in r],[(5*j+i,5*j+i+1,5*j+i+6,5*j+i+5) for j in range(4) for i in range(4)],'Bronze hell')
    rund(q,von,16)
    gedreht(q,0.,0.,[(.585,.078),(.61,.077),(.66,.082),(.73,.098),(.785,.096),(.815,.06),(.828,.036)],'Bronze',14,stretch=.74,caps=False)
    for c in (-1,1):                                            # lacing and puffed sleeves
        glied(q,((c*.03,-.066,.62),(c*.045,-.078,.72),(c*.05,-.05,.79)),(.007,.007,.007),'Bronze hell',4)
        kugel(q,(c*.108,.0,.775),.046,'Bronze hell',9,.05)
    glied(q,((0.,.0,.81),(0.,-.004,.865)),(.03,.027),'Bronze hell',8)
    kugel(q,(0.,-.012,.918),.052,'Bronze hell',12,.064)
    gedreht(q,0.,.008,[(.872,.03),(.9,.052),(.94,.06),(.972,.048),(.992,.02),(.998,.004)],'Bronze',12)
    for c in (-1,1):
        glied(q,((c*.045,.0,.9),(c*.062,-.03,.84),(c*.058,-.072,.77),(c*.05,-.09,.7)),(.017,.018,.016,.01),'Bronze',7)
        kugel(q,(c*.05,-.092,.692),.013,'Gold',5)
    # Her right arm holds a goose against the hip.
    g = Rahmen(q,-.165,-.055,.585,-.5)
    gans(g)
    ganskopf(q,(-.225,-.165,.625),(-.285,-.225,.735),(-.268,-.262,.815),'Bronze hell')
    glied(q,((-.115,.0,.785),(-.205,.03,.69),(-.235,-.06,.6),(-.15,-.15,.57)),(.032,.027,.022,.016),'Bronze hell',7)
    kugel(q,(-.14,-.158,.57),.019,'Bronze hell',6)
    # On the left the basket hangs from her elbow.
    glied(q,((.115,.0,.785),(.2,.015,.68),(.205,-.09,.66),(.13,-.15,.7)),(.032,.027,.022,.016),'Bronze hell',7)
    kugel(q,(.12,-.155,.71),.019,'Bronze hell',6)
    gedreht(q,.215,-.045,[(.43,.062),(.44,.075),(.5,.095),(.545,.108),(.56,.115),(.562,.095)],'Weide',12,stretch=.8)
    glied(q,((.107,-.045,.55),(.125,-.045,.64),(.21,-.045,.69),(.3,-.045,.64),(.323,-.045,.55)),(.01,.01,.01,.01,.01),'Weide',5,False)
    kugel(q,(.2,-.06,.565),.062,'Bronze hell',8,.05)
    ganskopf(q,(.19,-.1,.57),(.2,-.165,.655),(.185,-.2,.72),'Bronze hell',.018)
    ganskopf(q,(.26,-.05,.57),(.315,-.09,.66),(.33,-.125,.73),'Bronze hell',.018)


def eisenblätter(q, weg, l, m='Laubeisen', dreh=0.):
    """Wrought leaves in pairs along a path, folded along their rib."""
    P = np.array(weg,float)
    for i,(p,t) in enumerate(zip(P[1:-1],einheit(np.gradient(P,axis=0))[1:-1])):
        A = einheit(np.cross(t,(0.,0.,1.) if abs(t[2]) < .9 else (0.,1.,0.)))
        B = np.cross(t,A)
        for s in (-1,1):
            a = dreh+1.1*i
            raus = s*(A*cos(a)+B*sin(a))
            e, quer = p+raus*l+t*.55*l, einheit(np.cross(raus+.5*t,A*-sin(a)+B*cos(a)))*.3*l
            mitte = p+(e-p)*.5
            tief = np.cross(e-p,quer)/max(1e-6,float(np.linalg.norm(np.cross(e-p,quer))))*.09*l
            q.add([tuple(v.tolist()) for v in (p,mitte-quer+tief,e,mitte+quer+tief,mitte)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m)


def ranke(a, b, c, n=8):
    """Points on a bow from a over the control point b to c."""
    a, b, c = (np.array(p,float) for p in (a,b,c))
    return [tuple(((1-t)**2*a+2*t*(1-t)*b+t*t*c).tolist()) for t in (i/n for i in range(n+1))]


def schnecke(mitte, e1, e2, r, a0, drehung, n=12):
    """A scroll of iron: a spiral in the plane of e1 and e2."""
    mitte, e1, e2 = (np.array(p,float) for p in (mitte,e1,e2))
    return [tuple((mitte+r*(1.-.78*i/n)*(cos(a0+drehung*i/n)*e1+sin(a0+drehung*i/n)*e2)).tolist()) for i in range(n+1)]


def brunnen():
    """A round sandstone basin on two steps, an eight-sided pedestal, the girl, and over her the light canopy of wrought iron, hung with bouquets."""
    x, d = BRUNNEN
    q = city_parts()
    lathe(q,0,0,[(-.05,3.42),(.1,3.42),(.115,3.38)],'Stein',48)
    lathe(q,0,0,[(.11,3.1),(.22,3.1),(.235,3.06)],'Stein hell',48)
    gedreht(q,0,0,[(.2,2.86),(.3,2.86),(.34,2.72),(.72,2.68),(.77,2.8),(.86,2.86),(.95,2.84),(.97,2.74),(.96,2.5),(.9,2.46),(.6,2.46)],'Brunnenstein',48,caps=False)
    n = 16
    for i in range(n):                                          # pilasters, and carved wreaths between them
        a = tau*i/n
        f = Rahmen(q,2.7*sin(a),-2.7*cos(a),0.,a)
        f.block(0.,-.03,.53,.17,.12,.4,'Brunnenstein hell')
        f.block(0.,-.055,.73,.23,.15,.05,'Brunnenstein hell')
        a += pi/n
        f = Rahmen(q,2.7*sin(a),-2.7*cos(a),0.,a)
        ring_ = [(.15*cos(tau*k/10),.52+.13*sin(tau*k/10)) for k in range(10)]
        for (a1,b1),(a2,b2) in zip(ring_,ring_[1:]+ring_[:1]):
            strebe(f,(a1,b1),(a2,b2),.045,-.045,'Brunnenstein hell')
        blatt(f,[(.05*cos(tau*k/8),.52+.05*sin(tau*k/8)) for k in range(8)],-.05,'Bronze')
    q.face([(2.48*cos(tau*i/48),2.48*sin(tau*i/48),.8) for i in range(48)],'Brunnenwasser')
    e = pi/8
    lathe(q,0,0,[(.5,1.42),(.92,1.42),(.98,1.34),(1.22,1.3),(1.26,1.44),(1.36,1.46),(1.38,1.4)],'Brunnenstein',8,e)
    lathe(q,0,0,[(1.38,.8),(1.46,.8),(1.52,.66),(1.86,.62),(1.92,.72),(2.,.74),(2.02,.7)],'Brunnenstein hell',8,e)
    for i in range(8):
        a = tau*i/8
        f = Rahmen(q,1.21*sin(a),-1.21*cos(a),0.,a)
        blatt(f,[(-.32,1.02),(.32,1.02),(.3,1.2),(-.3,1.2)],-.035,'Brunnenstein hell')
        if i%2 == 0:                                            # a spout and its thin jet
            f = Rahmen(q,1.3*sin(a),-1.3*cos(a),0.,a)
            glied(f,((0.,.05,1.1),(0.,-.08,1.12),(0.,-.17,1.09)),(.05,.04,.035),'Bronze',7)
            glied(f,ranke((0.,-.17,1.09),(0.,-.55,1.14),(0.,-.72,.8),7),[.016]*8,'Wasserstrahl',5,False)
    g = Rahmen(q,0.,0.,2.02,.08,GRÖSSE)
    lathe(g,0,0,[(-.005,.2),(.012,.2),(.02,.185)],'Bronze',14)
    mädchen(g)
    laubdach(q)
    fertig(q,'Gänselieselbrunnen',x,d)


GRÖSSE = 2.12                                                   # height of the girl


def laubdach(q):
    """Four posts on the pedestal, arches with scrolls between them, and eight ribs that swing up to a crown of leaves with a golden bud."""
    R, Z0, Z1, Z2 = 1.2, 1.38, 4.02, 5.42
    ecken = [(R*cos(a),R*sin(a)) for a in (tau*(i+.5)/4 for i in range(4))]
    for i,(a,b) in enumerate(ecken):
        gedreht(q,a,b,[(Z0,.13),(Z0+.08,.13),(Z0+.14,.07),(Z0+.3,.05)],'Laubeisen',8,caps=False)
        q.vertical(a,b,Z0+.2,Z1+.02,.042,'Laubeisen',.036,7)
        for z in (Z0+.9,Z0+1.8,Z1-.03):
            kugel(q,(a,b,z),.075,'Laubeisen',7,.055)
        kletter = [(a+.085*cos(t*7.2+i),b+.085*sin(t*7.2+i),Z0+.25+(Z1-Z0-.3)*t) for t in np.linspace(0.,1.,17)]
        glied(q,kletter,[.017]*17,'Laubeisen',4,False)
        eisenblätter(q,kletter[::3],.16,dreh=i)
        c, e = ecken[(i+1)%4]
        m = ((a+c)/2,(b+e)/2)
        hoch = np.array((m[0],m[1],Z1+.62))
        t = einheit(np.array((c-a,e-b,0.)))
        for p,s in (((a,b,Z1),1),((c,e,Z1),-1)):                # a pointed arch of two bows, with scrolls below it
            p = np.array(p)
            weg = ranke(p,p+(0.,0.,.52),hoch,8)
            glied(q,weg,[.032]*9,'Laubeisen',5,False)
            eisenblätter(q,weg,.15,dreh=.6)
            w = schnecke(p+t*s*.33+HOCH*.02,t*s,HOCH,.2,-2.6,4.9)
            glied(q,w,[.02]*13,'Laubeisen',4,False)
            w = schnecke(hoch-t*s*.25-HOCH*.3,-t*s,-HOCH,.15,-2.2,4.6)
            glied(q,w,[.017]*13,'Laubeisen',4,False)
        kugel(q,tuple(hoch.tolist()),.075,'Gold',7)
        for (p,z),r in ((((a,b),Z1),.036),((m,Z1+.62),.026)):   # the ribs of the little dome
            p = np.array((*p,z))
            oben = np.array((p[0]*.13,p[1]*.13,Z2))
            weg = ranke(p,(p[0]*1.08,p[1]*1.08,z+.78*(Z2-z)),oben,9)
            glied(q,weg,[r]*10,'Laubeisen',5,False)
            eisenblätter(q,weg,.19,dreh=.2)
        if i%2 == 0:
            eisenblätter(q,ranke((ecken[i][0]*.8,ecken[i][1]*.8,4.95),(0.,0.,5.3),(ecken[i-2][0]*.8,ecken[i-2][1]*.8,4.95),5),.14)
    lathe(q,0,0,[(Z2-.05,.19),(Z2+.03,.23),(Z2+.08,.17)],'Laubeisen',10)
    for i in range(8):                                          # the crown
        a = tau*i/8
        e, t = np.array((cos(a),sin(a),0.)), np.array((-sin(a),cos(a),0.))
        p = [e*.15+HOCH*(Z2+.05),e*.3-t*.07+HOCH*(Z2+.26),e*.42+HOCH*(Z2+.42),e*.3+t*.07+HOCH*(Z2+.26)]
        q.face([tuple(v.tolist()) for v in p],'Laubeisen' if i%2 else 'Gold')
        q.face([tuple((v*(.985,.985,1.)).tolist()) for v in p[::-1]],'Laubeisen')
    gedreht(q,0,0,[(Z2+.05,.09),(Z2+.3,.05),(Z2+.46,.035),(Z2+.5,.09),(Z2+.6,.13),(Z2+.74,.1),(Z2+.88,.03),(Z2+1.05,.006)],'Gold',9)


surface('Brunnenwasser','3f6f72',.07,.0,('24484c',(2.2,2.2,2.2),.02))
surface('Wasserstrahl','dfeef0',.16)
brunnen()
fensterkästen()

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Studenten')
LEUTE = [city_parts() for _ in range(3)]                        # people in front, in the middle and round the fountain
DINGE = [city_parts() for _ in range(3)]                        # and the things they use
LAUBTÖNE = ('2f5a26','447532','5f9140','7fae52','a0c768',       # 0-4 chestnuts
            '4a7a38','658f44','84ae55','a6c96c',                # 5-8 limes and garden trees
            '6fa53f','93c457','b6db76')                         # 9-11 fresh birch
LAUB, STÄMME = Batch([foliage('Laub '+h,h) for h in LAUBTÖNE]), city_parts()
surface('Rinde','6b5a4b',.88,texture=('453a30',(3.,3.,1.),.015))
surface('Birkenrinde','ece7da',.8,texture=('6a635a',(3.,3.,9.),.006))
wähle, zahl = Random(1807), [0]
HAARE = ('Holz dunkel','Balken','Dunkel','Holz hell','Stoff braun','Balken rot','Weide')
TÖNE = ('rot','weinrot','gelb','grün','weiß','blau','hellblau','rosa','lila','türkis','orange','weiß')


def boden(b, x, d, fok=0., k=1., z=0.):
    """Axes in real metres for something that stands on the square at (x, d). It faces us at fok = 0 and the right at pi/2."""
    return Rahmen(b,x,d,z,fok,k*maß(d))


def blick(x, d, x1, d1):
    """The turn with which somebody at (x, d) looks at (x1, d1)."""
    return atan2(x1-x,d-d1)


def doktorhut(q, z):
    """A home-made black hat: a square board full of keepsakes, with a golden tassel."""
    gedreht(q,0,.01,[(z-.05,.112),(z+.05,.118)],'Stoff schwarz',8)
    t = Rahmen(q,0.,.01,z,pi/4)
    t.block(0,0,.068,.46,.46,.035,'Stoff schwarz')
    for a,b,h,m in ((-.14,-.13,.12,'Stoff rot'), (.14,-.13,.17,'Gold'), (.13,.13,.1,'Stoff hellblau'), (-.13,.13,.15,'Stoff grün'), (.0,-.16,.07,'Stoff weiß')):
        t.block(a,b,.085+h/2,.075,.075,h,m)
    kugel(q,(0,.01,z+.19),.085,'Stoff türkis',7)
    glied(q,((.02,-.32,z+.09),(.05,-.35,z-.02),(.05,-.35,z-.16)),(.014,.014,.028),'Gold',4)


def mensch(q, ober, hose='Stoff blau', *, rock=None, saum=.5, weite=.27, haar='Holz dunkel', haut='Haut', hände=None, hut=None, weste=None, sitzt=False, schritt=.09, lang=False, kurz=False, zopf=False, tasche=None):
    """A person of 1.75 m who looks along -v. hände are the places of the hands on the -u and the +u side, rock is the colour of a skirt that ends saum metres above the ground."""
    j = .44 if sitzt else .9                                    # the hips
    if sitzt:
        for c in (-1,1):
            glied(q,((c*.09,.02,j+.06),(c*.115,-.42,j+.07),(c*.11,-.47,j-.36),(c*.11,-.6,j-.4)),(.1,.085,.055,.045),rock or hose,5)
    elif rock:
        gedreht(q,0,0,[(saum,weite),(saum+.18,.86*weite),(max(.74,saum+.22),.18),(j+.14,.128)],rock,9,.2,stretch=.85,caps=False)
        for c in (-1,1):
            glied(q,((c*.08,0,saum+.12),(c*.085,0,.07),(c*.09,-.13,.035)),(.055,.042,.04),haut,4)
    else:
        for c in (-1,1):
            P = ((c*.085,0,j+.03),(c*.095,c*schritt*.6-.02,.5),(c*.1,c*schritt,.08),(c*.105,c*schritt-.13,.035))
            if kurz:
                glied(q,P[:2],(.1,.088),hose,5)
                glied(q,P[1:],(.056,.045,.042),haut,5)
            else:
                glied(q,P,(.1,.078,.062,.045),hose,5)
        gedreht(q,0,0,[(j-.1,.165),(j+.02,.16),(j+.14,.13)],hose,8,.3,stretch=.72,caps=False)
    gedreht(q,0,0,[(j+.08,.136),(j+.2,.13),(j+.38,.162),(j+.49,.168),(j+.565,.11),(j+.6,.045)],weste or ober,8,.3,stretch=.66,caps=False)
    for c,m in zip((-1,1),hände or ((-.25,-.03,j-.05),(.25,-.05,j-.03))):
        s = np.array((c*.165,0.,j+.49))
        e = (s+m)/2+(c*.075,.03,-.05)
        glied(q,(s,e),(.062,.05),ober,4)
        glied(q,(e,m),(.046,.036),ober if lang else haut,4)
        q.add([(m[0]+a*.045,m[1]+b*.045,m[2]+h*.055) for a,b,h in ((1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1))],[f for i in range(4) for f in ((i,(i+1)%4,4),((i+1)%4,i,5))],haut)
    glied(q,((0,0,j+.56),(0,-.01,j+.66)),(.046,.044),haut,5,False)
    kugel(q,(0,-.02,j+.745),.084,haut,7,.108)
    if rock or zopf:
        gedreht(q,0,.032,[(j+.52,.075),(j+.64,.1),(j+.78,.102),(j+.855,.072),(j+.882,.02)],haar,6)
    else:
        gedreht(q,0,.02,[(j+.71,.07),(j+.76,.095),(j+.83,.09),(j+.875,.05),(j+.885,.01)],haar,6)
    if hut == 'doktor':
        doktorhut(q,j+.87)
    elif hut:
        gedreht(q,0,.01,[(j+.8,.2),(j+.815,.205),(j+.83,.112),(j+.93,.095),(j+.945,.02)],hut,9)
    if tasche:
        q.block(0,.15,j+.3,.26,.15,.38,tasche)


def jemand(b, x, d, fok=0., k=1.1, z=0., **mehr):
    """Somebody in summer clothes of their own."""
    w = wähle
    frau = mehr.pop('frau',w.random() < .52)
    mehr.setdefault('ober','Stoff '+w.choice(TÖNE))
    if frau and w.random() < .62:
        mehr.setdefault('rock',w.choice((mehr['ober'],'Stoff '+w.choice(TÖNE))))
        mehr.setdefault('saum',w.choice((.4,.5,.52)))
        mehr.setdefault('weite',w.uniform(.23,.31))
    mehr.setdefault('zopf',frau)
    mehr.setdefault('hose','Stoff '+w.choice(('blau','braun','grau','schwarz','hellblau','blau')))
    mehr.setdefault('kurz',w.random() < .35)
    mehr.setdefault('haar',w.choice(HAARE))
    mehr.setdefault('haut',w.choice(('Haut','Haut','Haut braun')))
    mehr.setdefault('schritt',w.uniform(.0,.1))
    if w.random() < .2 and not mehr.get('sitzt'):
        mehr.setdefault('tasche','Stoff '+w.choice(('blau','rot','grau','gelb','grün')))
    zahl[0] += 1
    q = b if isinstance(b,Rahmen) else None
    mensch(Rahmen(q,x,d,z,fok,k*w.uniform(.95,1.05)) if q else boden(b,x,d,fok,k*w.uniform(.95,1.05),z),**mehr)


def papierblumen(P, r, farben, nach=None):
    """Paper flowers with six petals at the points P (camera-local metres). nach is the point they turn away from."""
    P = np.asarray(P,float).reshape(-1,3)
    n = len(P)
    N = einheit(P-np.asarray(nach,float)+kunst.uniform(-.2,.2,(n,3))*r*4) if nach is not None else np.tile((0.,-.8,.6),(n,1))
    A = einheit(np.cross(N,HOCH+.013))
    B = np.cross(N,A)
    g = (np.broadcast_to(r,(n,))*kunst.uniform(.85,1.15,n))[:,None]
    ton = kunst.choice(farben,n)
    for i in range(6):
        a = tau*i/6
        t = A*cos(a)+B*sin(a)
        s = -A*sin(a)+B*cos(a)
        lege(BLUMEN,np.stack((P,P+(.62*t-.42*s+.22*N)*g,P+(t+.34*N)*g,P+(.62*t+.42*s+.22*N)*g),1),ton)
    lege(BLUMEN,np.stack((P-.2*A*g+.2*N*g,P-.2*B*g+.2*N*g,P+.2*A*g+.2*N*g,P+.2*B*g+.2*N*g),1),np.full(n,2))


def büschel(c, r, h, n, töne, innen=.3, tief=0., breit=1., zweit=1):
    """Tufts of pointed leaves that spread from their centres c (m, 3), each r wide and h high. tief lets them hang."""
    c, töne, m = np.asarray(c,float), np.array(töne), len(c)
    r, h = (np.broadcast_to(np.asarray(q,float),(m,))[:,None,None] for q in (r,h))
    a = kunst.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1.-2.*(np.arange(n)+.5)/n)[None,:]+kunst.uniform(-.1,.1,(m,n))
    raus, quer, U, p = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1), u[...,None], c[:,None,:]
    spitze = p+raus*r*np.sqrt(np.clip(1.-.8*U*U,0.,1.))+HOCH*h*(U-tief)
    fuß = p+(spitze-p)*innen
    mitte, t = fuß+(spitze-fuß)*.52+HOCH*.1*h*(1.-innen), quer*r*(1.-.8*innen)*kunst.uniform(.2,.33,(m,n,1))*breit
    lege(LAUB,np.stack((fuß,mitte-t,spitze,mitte+t),-2).reshape(-1,4,3),np.where(u > .12,kunst.choice(töne[1:],(m,n)),kunst.choice(töne[:2],(m,n))).ravel())
    for _ in range(zweit):
        q = p+(spitze-p)*kunst.uniform(.35,1.05,(m,n,1))
        e = q+(raus*.3+quer*kunst.choice((-.42,.42),(m,n,1))+HOCH*(kunst.uniform(-.3,.24,(m,n,1))-.7*tief))*r
        w, k = einheit(np.cross(e-q,HOCH))*r*kunst.uniform(.1,.17,(m,n,1))*breit, q+(e-q)*.6+HOCH*.05*r
        lege(LAUB,np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,kunst.choice(töne[1:],(m,n)),kunst.choice(töne[:2],(m,n))).ravel())


def birkenzweig(p, h, neig=(0.,0.)):
    """A cut birch branch: a thin white stem from p with hanging twigs of fresh leaves."""
    span = TreeSpan(*p,LAUB,STÄMME)
    n = 9
    t = np.arange(n+1)/n
    P = np.stack((p[0]+neig[0]*h*t**1.4,p[1]+neig[1]*h*t**1.4,p[2]+h*t),1)
    for a,b in zip(P[:-1:3],P[3::3]):
        STÄMME.tube(tuple(a.tolist()),tuple(b.tolist()),.014*h,'Birkenrinde',.009*h,4)
    c = np.concatenate([P[3:]+kunst.uniform(-.07,.07,(n-2,3))*h,P[3:]+np.stack((kunst.uniform(-.17,.17,n-2),kunst.uniform(-.17,.17,n-2),kunst.uniform(-.1,.02,n-2)),1)*h])
    büschel(c,.12*h,.13*h,8,(9,10,10,11),.15,.45,1.15,1)
    span.finish()


def rad(q, u, v, z, r, m='Holz', speiche='Holz hell', n=14, s=4):
    """A spoked wheel with an iron tyre in the plane u = const."""
    R = [[(u+b,v+a*cos(tau*i/n),z+a*sin(tau*i/n)) for i in range(n)] for a,b in ((r,-.035),(r,.035),(.8*r,.035),(.8*r,-.035))]
    for k,(a,b) in enumerate(zip(R,R[1:]+R[:1])):
        q.add(a+b,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Eisen' if k == 0 else m)
    for i in range(s):
        c, e = .82*r*cos(pi*i/s), .82*r*sin(pi*i/s)
        balken(q,(u,v-c,z-e),(u,v+c,z+e),.03,.035,speiche)
    q.block(u,v,z,.15,.2*r+.04,.2*r+.04,m)


def schnur(q, a, b, tief, farben, n=9, r=.075):
    """A garland of paper flowers from a to b (both in the axes of q)."""
    P = [tuple(s+(e-s)*i/n-(tief*4*(i/n)*(1-i/n) if j == 2 else 0.) for j,(s,e) in enumerate(zip(a,b))) for i in range(n+1)]
    glied(q,P,[.012]*len(P),'Stoff grün',3,False)
    W = np.array([q.ort(*p) for p in P])
    m = np.array([q.ort(0.,p[1] if abs(a[0]-b[0]) < .05 else 0.,p[2]-.12) for p in P])      # the axis of the cart
    papierblumen(W,r*q.k,farben,m)


def doktorwagen(b, x, d, fok, k=1.2, farbe='rot', blüten=(0,1,2,3), frau=False):
    """A handcart decorated with birch twigs and paper flowers. The new doctor sits on it in an armchair, two friends pull and two push."""
    q = boden(b,x,d,fok,k)
    for v in (-.58,.6):
        r = .3 if v < 0. else .36
        for c in (-1,1):
            rad(q,c*.55,v,r,r,'Stoff '+farbe,'Holz hell')
        q.block(0,v,r+.02,1.1,.07,.07,'Holz dunkel')
    q.block(0,0,.47,.94,1.86,.07,'Holz')
    for c in (-1,1):
        for z in (.63,.8):
            q.block(c*.49,0,z,.035,1.86,.1,'Holz hell')
        for v in (-.9,-.3,.3,.9):
            q.block(c*.525,v,.66,.04,.07,.42,'Holz')
        schnur(q,(c*.56,-.92,.93),(c*.56,.0,.93),.13,blüten,7,.085)
        schnur(q,(c*.56,.0,.93),(c*.56,.92,.93),.13,blüten,7,.085)
        schnur(q,(c*.56,-.92,.52),(c*.56,.92,.52),.04,(9,8,1,1),9,.06)
    for z in (.63,.8):
        q.block(0,.93,z,.94,.035,.1,'Holz hell')
    schnur(q,(-.5,-.96,.62),(.5,-.96,.62),.06,blüten,6,.085)
    q.block(0,.22,.8,.68,.62,.58,'Stoff weinrot')               # a throne draped in white
    q.block(0,.57,1.45,.74,.1,1.3,'Stoff weiß')
    for c in (-1,1):
        q.block(c*.33,.24,1.16,.11,.56,.2,'Stoff weinrot')
        kugel(q,(c*.36,.57,2.14),.075,'Gold',6)
    schnur(q,(-.36,.5,2.08),(.36,.5,2.08),-.1,blüten,6,.09)
    f = Rahmen(q,0,.22,.64,0.,1.08)
    mensch(f,'Stoff schwarz','Stoff schwarz',haar='Holz hell' if frau else 'Balken',zopf=frau,hut='doktor',sitzt=True,lang=True,hände=((-.3,-.32,.72),(.24,-.3,1.02)))
    f.face([(-.05,-.118,.62),(.05,-.118,.62),(.07,-.115,.96),(-.07,-.115,.96)],'Stoff weiß')
    gebinde(f,(.24,-.32,.98),.2,(.1,-.35,1.),(0,1,3))
    zahl[0] += 1
    balken(q,(0,-.92,.45),(0,-2.05,.84),.06,.06,'Holz')
    balken(q,(-.42,-2.08,.86),(.42,-2.08,.86),.05,.05,'Holz dunkel')
    jemand(q,-.55,-2.1,-.1,1.,frau=False,hände=((-.27,-.05,.86),(.3,.02,.86)),schritt=.15,kurz=False,ober='Stoff weiß')
    jemand(q,.55,-2.12,.08,1.,frau=True,hände=((-.3,.03,.86),(.25,-.05,.88)),ober='Stoff gelb')
    for c,o in ((-.26,'hellblau'),(.3,'orange')):
        jemand(q,c,1.5,0.,1.,hände=((-.14,-.46,.88),(.14,-.46,.88)),schritt=.15,ober='Stoff '+o,tasche=None)
    for u,v,h,a in ((-.5,.97,1.7,(-.34,.4)), (.5,.97,1.7,(.34,.4))):
        c_, s_ = cos(fok), sin(fok)
        birkenzweig(q.ort(u,v,.7),h*q.k,(a[0]*c_-a[1]*s_,a[0]*s_+a[1]*c_))
    frei.reserve(*q.ort(0,-.4)[:2],1.7*q.k,4.6*q.k,fok,fixed=True)
    return q


frei.reserve(*BRUNNEN,6.9,6.9,fixed=True)
doktorwagen(DINGE[2],-6.,-5.5,pi/2-.2,1.36)
frei.reserve(-5.7,-6.5,6.2,1.8,fixed=True)                      # nobody stands in front of the cart


def schmuck():
    """Bouquets hang on the canopy and on the girl and lie round the basin, as after every doctorate."""
    q = Rahmen(DINGE[2],BRUNNEN[0],BRUNNEN[1])
    for i in range(4):
        a = tau*(i+.5)/4
        c, e = 1.2*cos(a), 1.2*sin(a)
        for z,b,r in ((1.95,-.9,.17),(2.75,.8,.19),(3.45,-.6,.17),(4.05,.35,.2)):
            o = a+b
            gebinde(q,(c+.05*cos(o),e+.05*sin(o),z),r,(cos(o),sin(o),.42))
        a = tau*(i+1)/4                                         # the crowns of the arches, but not in front of her head
        for b,z,r in ((0.,4.64,.2),(-.36,4.36,.13),(.36,4.36,.13)) if i != 2 else ():
            gebinde(q,(.86*cos(a)-b*sin(a),.86*sin(a)+b*cos(a),z),r,(cos(a),sin(a),-.1))
    for i in range(17):                                         # on the rim they hang over the edge
        a = tau*(i+.5)/17+.05*sin(5*i)
        gebinde(q,(2.44*cos(a),2.44*sin(a),1.04),.19+.03*(i%3),(cos(a),sin(a),.02))
    for i in range(11):                                         # and they lie on the steps
        a = -2.9+2.66*i/10+.08*sin(3*i)
        gebinde(q,(2.96*cos(a),2.96*sin(a),.36),.18+.03*(i%2),(cos(a),sin(a),.05))
    for a,r in ((-2.5,.17),(-2.05,.15),(-1.1,.17),(-.6,.18),(-3.1,.17)):   # at her feet
        gebinde(q,(.46*cos(a),.46*sin(a),2.12),r,(cos(a),sin(a),.12))
    g = Rahmen(q,0.,0.,2.02,.08,GRÖSSE)
    strauß(g.ort(.235,-.04,.555),.24,.2,(0,1,3,2),18)           # flowers in her basket
    f = Rahmen(q,-.52,-.62,1.44,pi/2+.35,.66)                   # a new doctor has climbed up to thank her
    mensch(f,'Stoff schwarz','Stoff schwarz',haar='Holz hell',zopf=True,hut='doktor',lang=True,hände=((-.12,-.38,1.42),(.13,-.42,1.5)),schritt=.03)
    gebinde(f,(.02,-.44,1.5),.22,(.1,-.35,1.),(0,0,1))
    zahl[0] += 1


schmuck()
viele = 0
for _ in range(5200):                                           # the crowd round the fountain, open in front
    if viele > 108:
        break
    x, d = wähle.uniform(-8.8,8.8), wähle.uniform(-7.4,2.7)
    r = hypot(x-BRUNNEN[0],1.15*(d-BRUNNEN[1]))
    if abs(x) < 3. and d < -3.8 or wähle.random() > exp(-((r-3.6)/2.7)**2) or 1.4 < x < 3.6 and d > 1.6 or -7.4 < x < -4.9 and d < 1.4:   # the cart came through this lane
        continue
    if frei.fits(x,d,.34,.32):
        frei.reserve(x,d,.4,.34,fixed=True)
        fok = blick(x,d,*BRUNNEN)+wähle.gauss(0.,.5)
        k = {}
        t = wähle.random()
        if t < .13:
            k['hände'] = ((-.2,-.2,1.95),(.27,-.06,.88))
        elif t < .34:
            k['hände'] = ((-.2,-.3,1.22),(.16,-.3,1.2))
        jemand(LEUTE[2],x,d,fok,1.12,**k)
        q = boden(LEUTE[2],x,d,fok,1.12)
        if t < .13 or .26 < t < .34:
            gebinde(q,(-.2,-.22,1.93) if t < .13 else (-.02,-.34,1.16),.15,(0.,-.3,1.))
        viele += 1

# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Musik, Stände und Cafés')


def schirm(q, u, v, farbe, r=1.5, h=2.5, zwei='weiß', n=14):
    """A big striped parasol on a wooden pole."""
    q.vertical(u,v,0.,h+.12,.032,'Holz hell',n=5)
    P = [(u+r*cos(tau*i/n+.2),v+r*sin(tau*i/n+.2),h-.44) for i in range(n)]
    for i in range(n):
        a, c, m = P[i], P[(i+1)%n], 'Schirm '+(farbe if i%2 else zwei)
        q.face([a,c,(u,v,h)],m)
        q.face([c,a,(u,v,h-.03)],m)
        q.face([(a[0],a[1],a[2]-.17),(c[0],c[1],c[2]-.17),c,a],m)
    kugel(q,(u,v,h+.15),.05,'Gold',6)


def stuhl(q, m='Holz'):
    """A plain chair whose seat faces -v."""
    q.block(0,.02,.43,.42,.42,.045,m)
    for c in (-1,1):
        q.block(c*.18,-.16,.21,.035,.035,.42,m)
        q.block(c*.18,.21,.44,.035,.035,.88,m)
    for z in (.62,.8):
        q.block(0,.215,z,.36,.025,.09,m)


def tisch(b, x, d, fok, k, gäste, farbe=None, m='Holz', decke=None):
    """A café table with chairs and guests, some of them below a parasol."""
    q = boden(b,x,d,fok,k)
    gedreht(q,0,0,[(0.,.22),(.03,.2),(.05,.035),(.69,.035),(.7,.4),(.74,.43)],decke or 'Holz hell',10)
    if farbe:
        schirm(q,0,0,farbe,1.55,2.45)
    for i in range(4):
        a = tau*i/4+.5
        f = Rahmen(q,.82*sin(a),-.82*cos(a),0.,a+pi)
        stuhl(f,m)
        if i < gäste:
            jemand(f,0.,.02,0.,1.,sitzt=True,rock=None,hut='Weide' if wähle.random() < .16 else None,hände=((-.15,-.4,.8),(.17,-.38,.8)) if i%2 else ((-.13,-.28,1.02),(.17,-.36,.8)))
            gedreht(q,.27*sin(a+.3),-.27*cos(a+.3),[(.74,.05),(.85,.055)],wähle.choice(('Stoff weiß','Stoff gelb','Stoff orange')),6)
    strauß(q.ort(0,0,.78),.1*q.k,.14*q.k,(0,1,2),9)
    frei.reserve(x,d,2.5*q.k,2.3*q.k,fok,fixed=True)


def geige(f, k=1.):
    """A violin below the chin of a seated player."""
    glied(f,((.07,-.1,1.08),(.13,-.2,1.08),(.2,-.31,1.07)),((.1*k,.03),(.062*k,.028),(.105*k,.032)),'Holz dunkel',7)
    f.tube((.2,-.31,1.09),(.33,-.52,1.1),.017,'Dunkel',n=4)
    f.tube((-.3,-.42,1.04),(.3,-.2,1.16),.009,'Weide',n=3)


def quartett(x, d, fok, k=1.2):
    """Two violins, a viola and a cello on a carpet, with their stands."""
    q = boden(DINGE[1],x,d,fok,k)
    for a,h,m in ((1.,.02,'Stoff weinrot'),(.86,.03,'Stoff gelb'),(.8,.04,'Stoff weinrot')):
        q.block(0,0,h/2,4.7*a+.5*(a-1.),2.7*a+.4*(a-1.),h,m)
    for i,(u,v,t) in enumerate(((-1.7,-.25,.55),(-.62,.42,.2),(.62,.42,-.2),(1.65,-.25,-.55))):
        f = Rahmen(q,u,v,.03,t)
        stuhl(f,'Holz dunkel')
        cello = i == 3
        mensch(f,'Stoff weiß' if i != 1 else 'Stoff schwarz','Stoff schwarz',haar=('Holz dunkel','Holz hell','Dunkel','Balken rot')[i],zopf=i in (1,3),sitzt=True,lang=True,
               hände=((-.34,-.46,.7),(.12,-.24,1.2)) if cello else ((-.28,-.42,1.02),(.32,-.52,1.06)))
        zahl[0] += 1
        if cello:
            glied(f,((0,-.44,.14),(0,-.42,.34),(0,-.4,.54),(0,-.38,.74),(0,-.36,.88)),((.17,.07),(.23,.09),(.13,.08),(.18,.08),(.05,.04)),'Holz dunkel',9)
            f.tube((0,-.36,.86),(.08,-.2,1.42),.024,'Dunkel',n=5)
            f.tube((0,-.45,.02),(0,-.44,.16),.012,'Eisen',n=3)
            f.tube((-.42,-.5,.68),(.26,-.53,.74),.01,'Weide',n=3)
        else:
            geige(f,1.15 if i == 2 else 1.)
        g = Rahmen(f,0,-1.05)
        g.vertical(0,0,0.,.92,.016,'Eisen',n=4)
        g.face([(-.24,.12,.86),(-.24,-.06,1.18),(.24,-.06,1.18),(.24,.12,.86)],'Stoff weiß')
        g.face([(-.24,-.02,.86),(.24,-.02,.86),(.24,-.14,1.18),(-.24,-.14,1.18)],'Dunkel')
    frei.reserve(x,d,5.*q.k,3.3*q.k,fok,fixed=True)
    lampen.append(('Quartett',q.ort(0,-1.7,2.6),34.*q.k**2,.2,'ffc27c',q.ort(0,.3,.7)))


def klavier(x, d, fok, k=1.25):
    """The street piano, painted with flowers, and somebody who plays it."""
    q = boden(DINGE[1],x,d,fok,k)
    q.block(0,.34,.66,1.56,.44,1.24,'Farbe blau')
    q.block(0,.34,1.3,1.64,.5,.06,'Farbe gold')
    q.block(0,-.04,.66,1.56,.34,.14,'Farbe blau')
    q.block(0,-.06,.742,1.36,.24,.024,'Stoff weiß')
    for i in range(18):
        if i%7 not in (2,6):
            q.block(-.64+.0755*i,.0,.762,.035,.13,.02,'Dunkel')
    for c in (-1,1):
        q.block(c*.72,-.12,.3,.08,.08,.6,'Farbe gold')
    P, N = [], []
    for i in range(16):
        u, z = -.66+.088*i, .98+.14*sin(2.4*i)
        P.append(q.ort(u,.1,z))
    papierblumen(P,.075*q.k,(0,1,2,3,5),q.ort(0,1.4,1.))
    P = [q.ort(-.6+.2*i,.565,.5+.24*(i%3)) for i in range(7)]
    papierblumen(P,.1*q.k,(0,1,2,3),q.ort(0,-.4,.7))
    q.face([(-.3,.09,1.33),(.3,.09,1.33),(.28,.2,1.6),(-.28,.2,1.6)],'Stoff weiß')
    f = Rahmen(q,0,-.78,0.,pi)
    f.block(0,.02,.42,.7,.36,.08,'Holz dunkel')
    for a in (-.28,.28):
        for e in (-.1,.14):
            f.block(a,e,.2,.05,.05,.4,'Holz dunkel')
    mensch(f,'Stoff rot','Stoff schwarz',haar='Holz hell',zopf=True,sitzt=True,hände=((-.3,-.66,.84),(.24,-.66,.84)))
    zahl[0] += 1
    frei.reserve(x,d,2.*q.k,2.*q.k,fok,fixed=True)


def eimer(q, u, v, w, r=.15, h=.26, m='Stein hell'):
    gedreht(q,u,v,[(w,.74*r),(w+h,r),(w+h-.03,.88*r)],m,8,caps=False)


def blumenstand(b, x, d, fok, farbe, k=1.1, fein=True):
    """Three steps full of buckets with cut flowers below a striped parasol, the florist and customers."""
    q = boden(b,x,d,fok,k)
    schirm(q,0.,.5,farbe,1.95,2.95)
    for j in range(3):
        v, z = -.62+.46*j, .1+.27*j
        q.block(0,v,z,3.1,.45,.05,'Holz hell')
        q.block(0,v-.19,z/2-.02,3.06,.03,z-.02,'Holz')
        n = 7
        for i in range(n):
            u = (i-(n-1)/2)*.435+.05*sin(3*i+j)
            eimer(q,u,v,z+.025,.16,.27,('Stein hell','Farbe weiß','Eisen','Farbe grün')[(i+j)%4])
            f = SORTEN[(3*i+5*j+int(7*abs(x)))%len(SORTEN)]
            strauß(q.ort(u,v,z+.27),.235*q.k,(.24+.1*((i+j)%3 == 0))*q.k,f,24 if fein else 16)
    for u,m in ((-1.95,'Farbe blau'),(1.95,'Farbe rot')):       # tall sunflowers and delphiniums at both ends
        eimer(q,u,-.2,0.,.2,.42,m)
        strauß(q.ort(u,-.2,.42),.32*q.k,.75*q.k,(2,2,6) if u < 0 else (4,11,1),26)
    jemand(q,.85,1.05,-.1,1.,ober='Stoff weiß',weste='Stoff grün',hände=((-.2,-.4,1.2),(.2,-.42,1.1)))
    jemand(q,-.75,-1.55,pi+.25,1.,hände=((-.2,-.3,1.2),(.2,-.28,1.15)))
    jemand(q,1.35,-1.5,pi-.4,1.)
    frei.reserve(x,d,4.1*q.k,3.1*q.k,fok,fixed=True)
    lampen.append(('Blumenstand',q.ort(0,-.5,2.15),24.*q.k**2,.15,'ffbe74'))


OBST = (('Stoff rot',.052),('Stoff orange',.066),('Stoff weinrot',.045),('Stoff gelb',.07),('Stoff grün',.075),('Stoff rot',.07),('Stoff lila',.05),('Stoff grün',.05))


def obststand(b, x, d, fok, farbe, k=1.1, zwei='weiß'):
    """Two rows of crates with strawberries, cherries, apricots and lettuce on a sloping table, below two parasols."""
    q = boden(b,x,d,fok,k)
    for u in (-1.05,1.05):
        schirm(q,u,.62,farbe,1.35,2.7,zwei)
    B, m = 3.5, 14
    for i in range(m):                                          # a striped cloth hangs down in front
        tafel(q,-B/2+B*i/m,-B/2+B*(i+1)/m,.06,.72,-.62,'Stoff '+(farbe if i%2 else zwei))
    z = lambda v: .74+.36*(v+.6)
    q.add([(-B/2,-.62,z(-.62)),(B/2,-.62,z(-.62)),(B/2,.42,z(.42)),(-B/2,.42,z(.42))],[(0,1,2,3)],'Holz hell')
    for c in (-1,1):
        f = [(c*B/2,-.62,.06),(c*B/2,.42,.06),(c*B/2,.42,z(.42)),(c*B/2,-.62,z(-.62))]
        q.face(f if c > 0 else f[::-1],'Stoff '+farbe)
    for j in range(2):
        for i in range(7):
            u, v = (i-3)*.49, -.36+.5*j
            obst, r = OBST[(i+3*j+int(5*abs(x)))%len(OBST)]
            q.add([(u+a*.225,v+e*.22,z(v+e*.22)+h) for h in (.0,.1) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))],[(t,(t+1)%4,(t+1)%4+4,t+4) for t in range(4)]+[(4,5,6,7)],'Holz')
            nx, ny = max(2,round(.4/(2.05*r))), max(2,round(.38/(2.05*r)))
            for a in range(nx):
                for e in range(ny):
                    p, t = u-.2+.4*(a+.5)/nx+.012*sin(9*a+5*e), v-.19+.38*(e+.5)/ny
                    g = z(t)+.1+.02*((a+e)%2)
                    q.add([(p+r*cos(tau*n/5+a),t+r*sin(tau*n/5+a),g) for n in range(5)]+[(p,t,g+1.25*r)],[(n,(n+1)%5,5) for n in range(5)],obst)
    jemand(q,-.5,.95,.1,1.,ober='Stoff weiß',weste='Stoff blau',hände=((-.2,-.4,1.2),(.22,-.42,1.15)))
    jemand(q,.7,-1.15,pi-.2,1.,hände=((-.18,-.3,1.1),(.24,-.1,.8)))
    jemand(q,-1.2,-1.3,pi+.3,1.)
    q.block(.95,.28,1.16,.3,.24,.2,'Farbe weiß')                # scales
    frei.reserve(x,d,3.9*q.k,3.*q.k,fok,fixed=True)
    lampen.append(('Obststand',q.ort(0,-.35,2.15),24.*q.k**2,.15,'ffbe74'))


def reifen(q, v, z, r, n=16):
    P = [[(u,v+a*cos(tau*i/n),z+a*sin(tau*i/n)) for i in range(n)] for u,a in ((-.018,.88*r),(-.018,r),(.018,r),(.018,.88*r))]
    for a,b in zip(P,P[1:]+P[:1]):
        q.add(a+b,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'Dunkel')
    for i in range(3):
        c, e = .9*r*cos(pi*i/3+.4), .9*r*sin(pi*i/3+.4)
        balken(q,(0,v-c,z-e),(0,v+c,z+e),.008,.013,'Stein hell')


def fahrrad(q, farbe, korb=False):
    """A city bicycle that points along -v."""
    B, S, H, G, R, V = (0,.08,.28), (0,.22,.76), (0,-.34,.84), (0,-.39,.62), (0,.54,.34), (0,-.54,.34)
    reifen(q,.54,.34,.34)
    reifen(q,-.54,.34,.34)
    for a,b,r in ((B,S,.02),(S,H,.022),(B,G,.022),(B,R,.015),(S,R,.013),(H,V,.018)):
        q.tube(a,b,r,'Stoff '+farbe,n=4)
    q.tube(S,(0,.26,.93),.014,'Eisen',n=3)
    glied(q,((0,.4,.95),(0,.24,.965),(0,.1,.95)),((.08,.025),(.06,.025),(.02,.015)),'Holz dunkel',5)
    q.tube(H,(0,-.32,1.02),.015,'Eisen',n=3)
    for c in (-1,1):
        q.tube((0,-.33,1.02),(c*.27,-.2,1.05),.014,'Eisen',n=3)
    q.block(0,.56,.72,.12,.4,.02,'Eisen')
    if korb:
        gedreht(q,0,-.56,[(.76,.12),(1.,.17),(.98,.15)],'Weide',7)


RADFARBEN = ('rot','blau','schwarz','türkis','grün','schwarz','weiß','gelb','grau','weinrot','hellblau','orange')


def radreihe(b, x, d, fok, n, k=1.08, drehen=0.):
    """A row of parked bicycles between two steel rails."""
    q = boden(b,x,d,fok,k)
    for i in range(n):
        f = Rahmen(q,(i-(n-1)/2)*.6,.06*sin(5*i),0.,drehen+.05*sin(7*i))
        fahrrad(f,RADFARBEN[(5*i+n)%len(RADFARBEN)],i%3 == 1)
    for v in (-.66,-.42):
        q.block(0,v,.05,n*.6,.04,.05,'Stein hell')
    for i in range(0,n+1,4):
        q.block((i-n/2)*.6,-.54,.2,.04,.04,.42,'Stein hell')
        q.block((i-n/2)*.6,-.54,.4,.04,.3,.04,'Stein hell')
    frei.reserve(x,d,n*.62*q.k,2.1*q.k,fok,fixed=True)


quartett(6.3,-9.2,-.28)
klavier(4.9,-15.6,.75)
blumenstand(DINGE[1],-6.1,-15.6,.2,'rot',1.12)
blumenstand(DINGE[1],-12.3,-12.4,.42,'blau',1.08)
blumenstand(DINGE[0],-6.1,-26.8,.22,'grün',1.06)
obststand(DINGE[1],10.7,-14.6,-.42,'grün',1.08)
obststand(DINGE[1],7.3,-22.6,-.26,'orange',1.06)
obststand(DINGE[0],13.9,-23.4,-.5,'rot',1.05)
for i,(x,d,g,f) in enumerate(((-13.6,-20.2,3,'gelb'),(-10.4,-19.6,2,None),(-16.8,-18.8,3,'weinrot'),(-11.6,-23.6,3,'gelb'),(-15.2,-24.,2,None),(-18.6,-23.2,3,'gelb'),(-8.4,-22.6,2,'weinrot'),(-20.4,-19.4,2,None),
                              (12.4,-7.4,2,'weinrot'),(15.2,-8.8,3,'gelb'),(14.6,-12.2,2,None),(17.8,-11.6,3,'weinrot'),(17.4,-15.2,2,'gelb'))):
    tisch(DINGE[1 if d > -22. else 0],x,d,.3*i,1.06,g,f,'Holz' if i%2 else 'Holz dunkel','Stoff weiß' if i%3 == 0 else None)
radreihe(DINGE[0],7.8,-31.4,-.2,11)
radreihe(DINGE[0],15.6,-33.6,-.42,9)
radreihe(DINGE[1],-10.6,-7.2,.5,8)
radreihe(DINGE[1],10.,-3.2,-.3,7)
doktorwagen(DINGE[0],5.2,-45.6,-pi/2+.16,1.12,'blau',(2,1,3,11),True)

# ---------------------------------------------------------------------------------------------------------------------
group('30  •  Kastanien und Linden')


def kern(x, d, z, r, h, ton, n=7):
    """The dark heart of a crown, so that the light does not shine straight through."""
    w = [[xyz(x+r*q*cos(j*tau/n),d+r*q*sin(j*tau/n),z+h*c) for j in range(n)] for c,q in ((-.92,.35),(-.45,.86),(.3,.92),(.86,.42))]
    LAUB.face(w[0][::-1],ton)
    for a,b in zip(w,w[1:]):
        for j in range(n):
            LAUB.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],ton)
    LAUB.face(w[-1],ton)


def fingerblätter(P, N, r, töne, hell):
    """Leaves of five fingers, as chestnuts have them. P are their centres, N points out of the crown, hell (0 to 1) picks the tone."""
    n = len(P)
    A = einheit(N*(1.,1.,.0)+kunst.uniform(-.35,.35,(n,3))+1e-6)
    M = einheit(N*.55+HOCH*.85+kunst.uniform(-.25,.25,(n,3)))   # the upper side
    A = einheit(A-M*np.sum(A*M,1,keepdims=True))
    B = np.cross(M,A)
    r = (r*kunst.uniform(.8,1.2,n))[:,None]
    ton = np.array(töne)[np.clip((hell*len(töne)+kunst.uniform(-.8,.8,n)).astype(int),0,len(töne)-1)]
    for a,l in ((-1.9,.62),(-.92,.88),(0.,1.),(.92,.88),(1.9,.62)):
        t = A*cos(a)+B*sin(a)
        s = -A*sin(a)+B*cos(a)
        m = P+t*r*l*.62+M*r*.06
        lege(LAUB,np.stack((P,m-s*r*.2,P+t*r*l-HOCH*r*l*.26,m+s*r*.2),1),ton)


def kastanie(x, d, h, r, n=4200, bank=True, seed=0):
    """A big horse chestnut: a short trunk, strong boughs and a crown of many domes with fingered leaves."""
    span, w = TreeSpan(x,d,0.,LAUB,STÄMME), np.random.default_rng(seed)
    STÄMME.tube((x,d,-.1),(x+.05,d,.3*h),.055*h,'Rinde',.042*h,9)
    k = 24
    j = np.arange(k)
    t = 1.-1.5*(j+.5)/k+w.uniform(-.06,.06,k)                   # from the top to the hanging boughs
    a, ab = 2.39996*j+x, np.sqrt(np.maximum(0.,1.-t*t))
    R = r*(.66*ab+.04)*w.uniform(.86,1.12,k)
    c = np.stack((x+R*np.cos(a),d+R*np.sin(a),h*(.59+.24*t+w.uniform(-.03,.03,k))),1)
    g = r*(.3+.07*ab)*w.uniform(.84,1.2,k)
    for i in range(k):
        o = c[i].tolist()
        m = (x+(o[0]-x)*.6,d+(o[1]-d)*.6,.27*h+(o[2]-.27*h)*.62)
        STÄMME.tube((x+.04,d,.27*h),m,.022*h,'Rinde',.013*h,5)
        STÄMME.tube(m,tuple(o),.013*h,'Rinde',.006*h,4)
        kern(*o,g[i]*.8,g[i]*.66,0,6)
    kern(x,d,.6*h,.64*r,.25*h,0)
    wer = np.repeat(j,n//k)
    i = np.tile(np.arange(n//k),k)
    u, b = 1.-1.7*(i+.5)/(n//k), 2.39996*i+wer
    N = np.stack((np.sqrt(np.maximum(0.,1.-u*u))*np.cos(b),np.sqrt(np.maximum(0.,1.-u*u))*np.sin(b),u),1)
    P = c[wer]+N*g[wer][:,None]*(1.,1.,.86)*kunst.uniform(.82,1.07,(len(wer),1))
    innen = (np.linalg.norm((P[:,None]-c[None])/(1.,1.,.86),axis=2) < .78*g[None]).any(1)      # hidden inside another dome
    P, N = P[~innen], N[~innen]
    fingerblätter(P,N,.05*h,(0,0,1,2,3,4),np.clip(.16+.4*(P[:,2]/h-.35)/.5+.34*N[:,2],0.,1.))
    print('KASTANIE',len(P),flush=True)
    span.finish()
    if bank:                                                    # a round bench and a bed of flowers at its foot
        q = Rahmen(DINGE[0],x,d,0.,0.,maß(d))
        lathe(q,0,0,[(-.02,1.75),(.05,1.75),(.06,1.7)],'Stein',20)
        gedreht(q,0,0,[(.44,.86),(.44,1.38),(.5,1.4),(.5,.86)],'Holz',18,caps=False)
        for i in range(9):
            q.block(1.12*cos(tau*i/9),1.12*sin(tau*i/9),.22,.09,.09,.44,'Eisen')
        frei.reserve(x,d,3.6*q.k,3.6*q.k,fixed=True)


def linde(x, d, h, k=24, breit=1., töne=(5,5,6,7,8), z=0.):
    """A round lime or garden tree between the houses."""
    span = TreeSpan(x,d,z,LAUB,STÄMME)
    STÄMME.tube((x,d,z-.1),(x,d,z+.42*h),.03*h,'Rinde',.02*h,6)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+kunst.uniform(0,tau)
    w = breit*h*.33*np.sin(pi*(.2+.74*t))*np.where(j%4,1.,.5)*kunst.uniform(.85,1.12,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.34+.58*t)),1)
    kern(x,d,z+.62*h,.3*h*breit,.3*h,töne[0],6)
    e = h*kunst.uniform(.11,.15,k)*(34./k)**.5
    büschel(c,e*breit*1.12,e,8,töne,.3,.05,1.1,2)
    span.finish()


kastanie(-10.7,-37.4,8.2,3.7,seed=3)
kastanie(13.6,-41.5,8.8,4.1,4400,seed=8)
for x,d,h,t in ((-5.4,9.4,4.3,0),(-5.,12.8,4.,1),(-6.9,7.8,4.4,1),(-8.8,8.4,3.6,0),(-11.6,7.6,4.7,1),(-13.6,5.9,4.9,0),(-15.4,4.7,5.,1),(-18.1,2.6,5.3,0),(-21.1,.7,5.6,1),(-10.2,10.4,3.5,1),
                (4.9,9.8,4.2,1),(4.4,13.2,3.9,0),(5.9,8.4,4.3,0),(9.,8.6,3.6,1),(11.7,7.6,4.6,0),(13.7,5.9,4.9,1),(15.6,4.7,5.,0),(18.2,2.7,5.3,1),(21.2,.8,5.6,0),(10.4,10.6,3.5,0)):
    if frei.fits(x,d,.3*h,.3*h):                                # limes round the churches and in the yards behind the houses
        frei.reserve(x,d,.36*h,.36*h,fixed=True)
        linde(x,d,h,72,1.,((5,5,6,7,8),(5,6,6,7,7))[t])
    else:
        print('KEIN PLATZ',x,d,flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('31  •  Laternen und Spaziergänger')


def laterne(x, d, kraft=1.):
    """A cast-iron post with a six-sided lantern."""
    b = DINGE[0 if d < -22. else 1 if d < -4. else 2]
    q = boden(b,x,d,.3,1.08)
    lathe(q,0,0,[(-.05,.2),(.14,.2),(.2,.13),(.62,.09),(.68,.12),(.74,.065)],'Laubeisen',8)
    q.vertical(0,0,.72,3.4,.05,'Laubeisen',.036,6)
    q.tube((-.32,0,3.06),(.32,0,3.06),.018,'Laubeisen',n=4)
    lathe(q,0,0,[(3.38,.05),(3.44,.12),(3.48,.13)],'Laubeisen',6)
    lathe(q,0,0,[(3.48,.115),(3.92,.19)],'Birne',6,caps=False)
    for i in range(6):
        a = tau*i/6
        q.tube((.12*cos(a),.12*sin(a),3.47),(.2*cos(a),.2*sin(a),3.93),.012,'Laubeisen',n=3)
    lathe(q,0,0,[(3.92,.22),(3.96,.22),(4.14,.09),(4.18,.09),(4.26,.02)],'Laubeisen',6)
    lampen.append(('Laterne',q.ort(0,0,4.6),kraft*560.*maß(d)**2,.18,'ffbb68'))
    frei.reserve(x,d,.5*q.k,.5*q.k,fixed=True)


def lichter(a, c, tief, n=13, r=.05):
    """A string of bulbs between two points."""
    b = DINGE[1]
    P = [tuple(s+(e-s)*i/n-(tief*4*(i/n)*(1-i/n) if j == 2 else 0.) for j,(s,e) in enumerate(zip(a,c))) for i in range(n+1)]
    for s,e in zip(P,P[1:]):
        b.tube(s,e,.011,'Dunkel',n=3)
    for u,v,w in P[1:-1]:
        s = [(u+r*c_,v+r*e,w-r) for c_,e in ((1,0),(0,1),(-1,0),(0,-1))]
        b.add(s+[(u,v,w),(u,v,w-2*r)],[f for i in range(4) for f in ((i,(i+1)%4,4),((i+1)%4,i,5))],'Birne')


def taube(q, m='Stoff grau', fressen=False):
    glied(q,((0,.21,.13),(0,.1,.15),(0,-.03,.19),(0,-.1,.18 if fressen else .27)),((.03,.008),(.055,.045),(.062,.068),(.03,.035)),m,6)
    kugel(q,(0,-.16,.12) if fressen else (0,-.115,.31),.036,'Stoff grün' if m == 'Stoff grau' else m,5)
    for c in (-1,1):
        q.tube((c*.03,.0,0.),(c*.03,.01,.14),.008,'Stoff rot',n=3)


for x,d,k in ((-8.9,-1.6,1.),(8.9,-1.2,1.),(-4.75,2.,.8),(4.5,1.6,.8),(-9.6,-9.9,1.),(8.9,-11.6,1.),(-3.3,-15.6,.85),(3.2,-20.8,.85),(-15.6,-12.6,1.),(-9.9,-30.4,1.),(10.6,-28.2,1.),(-3.4,-33.6,.9),(-18.6,-30.,1.),(19.4,-25.,1.),(3.4,-39.,.9),(20.6,-17.6,1.)):
    laterne(x,d,k)
mast = []
for x,d in ((-14.9,-16.6),(-9.,-17.2),(-7.6,-24.6),(-13.2,-28.2),(-20.4,-26.4),(-21.4,-16.8)):
    k = maß(d)
    DINGE[1].vertical(x,d,-.1,4.5*k,.055*k,'Holz',.04*k,6)
    kugel(DINGE[1],(x,d,4.55*k),.1*k,'Gold',6)
    mast.append((x,d,4.4*k))
for a,c in zip(mast,mast[1:]+mast[:1]):
    lichter(a,c,.5,15)


def gehen(x, d, fok, n=2, k=1.08, b=None, **mehr):
    """People who stroll side by side."""
    b = b or LEUTE[0 if d < -22. else 1]
    for i in range(n):
        o = (i-(n-1)/2)*.62
        e, g = x+o*cos(fok)*maß(d), d+o*sin(fok)*maß(d)
        if frei.fits(e,g,.4*maß(d),.4*maß(d)):
            frei.reserve(e,g,.5*maß(d),.45*maß(d),fixed=True)
            jemand(b,e,g,fok+wähle.uniform(-.15,.15),k,schritt=.17,**mehr)


def schieben(x, d, fok, farbe):
    """Somebody who pushes a bicycle with flowers in its basket."""
    q = boden(DINGE[0 if d < -22. else 1],x,d,fok,1.08)
    fahrrad(q,farbe,True)
    strauß(q.ort(0,-.56,.98),.2*q.k,.22*q.k,(0,1,2,3),16)
    jemand(q,.42,-.02,0.,1.,hände=((-.18,-.2,1.04),(.24,-.05,.86)),schritt=.16)
    frei.reserve(x,d,1.2*q.k,1.8*q.k,fok,fixed=True)


# In front on the left a group of friends toasts with a third new doctor.
G = (-4.5,-45.8)
for i,(a,art) in enumerate(((2.5,'d'),(3.5,0),(4.4,1),(.2,0),(1.2,1),(5.4,0))):
    x, d = G[0]+1.15*sin(a), G[1]-1.*cos(a)
    q = boden(LEUTE[0],x,d,blick(x,d,*G),1.1)
    hand = ((-.16,-.42,1.42),(.24,-.05,.86)) if i%2 else ((-.24,-.04,.86),(.16,-.42,1.44))
    if art == 'd':
        mensch(q,'Stoff schwarz','Stoff schwarz',haar='Balken',hut='doktor',lang=True,hände=((-.2,-.4,1.38),(.2,-.34,1.2)))
        gebinde(q,(.2,-.36,1.16),.2,(.1,-.3,1.),(0,1,2))
        zahl[0] += 1
    else:
        jemand(q,0,0,0.,1.,hände=hand,tasche=None)
    m = hand[0] if i%2 or art == 'd' else hand[1]
    gedreht(q,m[0],m[1]-.03,[(m[2]+.02,.012),(m[2]+.08,.016),(m[2]+.1,.035),(m[2]+.24,.045)],'Stoff gelb',6)
frei.reserve(*G,3.4,3.,fixed=True)
schieben(1.7,-37.6,2.75,'rot')
schieben(-6.7,-32.2,-2.5,'türkis')
schieben(-1.9,-11.6,2.9,'gelb')
for x,d,f,n in ((-.9,-28.6,3.0,2),(1.5,-24.2,.2,2),(-1.7,-20.4,3.3,3),(.7,-15.4,2.9,2),(2.2,-12.,.5,2),(-2.4,-39.9,2.8,2),(3.,-33.,-2.7,2),(-3.9,-24.2,1.3,2),(3.4,-26.4,2.1,2),(-13.2,-9.8,1.8,2),(12.4,-19.2,-1.2,2),(17.2,-20.,.6,2),
                (9.6,-37.2,1.,2),(-7.4,-41.8,-2.2,2),(-15.2,-33.4,1.9,2),(19.6,-30.2,-1.4,2),(-21.4,-31.2,.8,2),(.9,-50.4,2.9,2),(-9.8,-49.4,1.4,3),(9.6,-52.,-2.1,2),(-16.8,-45.6,2.1,2),(18.6,-48.,-1.,2),(1.6,-7.6,2.9,2),(-1.2,-8.1,3.2,1),
                (4.3,-11.8,1.9,2),(8.2,-12.,-1.6,1),(3.4,-13.4,.9,1),(3.,-16.2,1.3,2),(6.6,-17.6,-2.7,2)):
    gehen(x,d,f,n)
for _ in range(420):                                            # more visitors where there is room
    x, d = wähle.uniform(-23.,23.), wähle.uniform(-34.,-1.)
    if abs(x) > linse.reach(d) or abs(x) < 3.6 and d < -8. or d > grenze(x)-9. and abs(x) > 9. and d > -7. or wähle.random() < .55:
        continue
    if frei.fits(x,d,1.2*maß(d),1.*maß(d)):
        gehen(x,d,wähle.uniform(0,tau),wähle.choice((1,2,2)))
for i in range(34):                                             # pigeons
    x, d = wähle.choice(((-1.2,-31.4),(1.9,-43.4),(-.4,-17.8),(-6.2,-37.),(7.6,-40.4))), 0.
    x, d = x[0]+wähle.gauss(0.,1.), x[1]+wähle.gauss(0.,.9)
    if frei.fits(x,d,.3,.3):
        frei.reserve(x,d,.3,.3,fixed=True)
        taube(boden(DINGE[0],x,d,wähle.uniform(0,tau),1.35),'Stoff '+wähle.choice(('grau','grau','weiß')),i%2 == 0)
for x,d in ((-14.4,-52.6),(14.8,-54.),(-22.4,-37.),(22.8,-35.8)):     # stone tubs with summer flowers
    q = boden(DINGE[0],x,d,0.,1.25)
    gedreht(q,0,0,[(0.,.62),(.08,.66),(.5,.86),(.56,.92),(.62,.92),(.6,.8),(.5,.78)],'Stein hell',18,caps=False)
    for i in range(9):
        a = tau*i/8
        r = .52 if i < 8 else 0.
        strauß(q.ort(r*cos(a),r*sin(a),.5),.3*q.k,.42*q.k if i < 8 else .62*q.k,SORTEN[i%5],22)
    frei.reserve(x,d,2.*q.k,2.*q.k,fixed=True)

# ---------------------------------------------------------------------------------------------------------------------
group('32  •  Licht')
x, d = BRUNNEN
for u,v,z,kraft,nach in ((-2.,-2.,1.2,27.,(-.1,-.1,3.)), (2.,-2.,1.2,27.,(.1,-.1,3.)), (-.95,-1.35,1.7,15.,(0.,0.,3.4)), (.95,-1.35,1.7,15.,(0.,0.,3.4)), (0.,1.3,1.6,18.,(0.,0.,4.6)), (0.,-5.2,.35,46.,(0.,-1.,.9))):
    lampen.append(('Gänseliesel',(x+u,d+v,z),kraft,.12,'ffd49a',(x+nach[0],d+nach[1],nach[2])))
rat = Rahmen(None,RATHAUS[0],RATHAUS[1],0.,RATHAUS[2])
for u,kraft in ((-3.6,34.),(-1.2,30.),(1.2,30.),(4.1,26.)):
    lampen.append(('Altes Rathaus',rat.ort(u,-1.5,.25),kraft,.12,'ffd9a2',rat.ort(u,0.,2.3)))
for u,v,kraft in ((-2.5,3.1,15.),(2.5,3.1,15.)):
    lampen.append(('Rathausdach',rat.ort(u*1.75,v-2.4,3.9),kraft,.12,'ffcf94',rat.ort(u*.7,v,4.6)))
joh = Rahmen(None,JOHANNIS[0],JOHANNIS[1],0.,JOHANNIS[2])
for c in (-1,1):
    lampen.append(('Sankt Johannis',joh.ort(c*2.3,5.6,3.7),46.,.12,'ffd9a2',joh.ort(c*1.52,7.8,5.)))
    lampen.append(('Sankt Johannis',joh.ort(c*.5,6.5,4.6),15.,.12,'ffd9a2',joh.ort(c*1.5,7.7,5.6)))
for x,d,kraft in ((-14.4,-21.4,90.),(-18.6,-21.6,90.),(-10.2,-21.4,70.),(15.6,-10.8,70.),(5.,-44.,70.),(-4.6,-44.4,60.)):
    lampen.append(('Platz',(x,d,3.2*maß(d)),kraft,.2,'ffbe74',(x,d+.3,0.)))
# ENDE
print('LEUTE',zahl[0],flush=True)
for b,n in zip(LEUTE,('Studenten vorn','Studenten auf dem Markt','Studenten am Brunnen')):
    fertig(b,n)
for b,n in zip(DINGE,('Stände vorn','Stände hinten','Karren am Brunnen')):
    fertig(b,n)
if STÄMME.vs:
    fertig(STÄMME,'Bark • Kastanien')
LAUB.flush('Crown clusters • Kastanien und Linden')['breeze'] = .24
BLUMEN.flush('Terrace flowers • Sträuße')['breeze'] = .1
for name,ort,kraft,radius,ton,*nach in lampen:
    lamp(name,xyz(*ort),kraft,radius,ton,xyz(*nach[0]) if nach and nach[0] else None)
