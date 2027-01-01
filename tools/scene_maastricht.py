"""Maastricht. The Saint Servatius Bridge over the Meuse and the basilica of Our Lady behind it, seen from above the quay of Wyck.

The camera looks along a bearing of 215 degrees, south-west: x points to 305, d to 215. From left to right stand the art museum (177
degrees), the High Bridge (191), the fort on the Sint-Pietersberg (201), the old bridge (213), Our Lady (214), Saint John (233), Saint
Servatius (237) and the town hall (243). The river runs from left to right, towards the north. The evening sun belongs in the west, on
the right.

The layout is drawn from memory, without a map. The bearings may be ten degrees off. The order is the true one, but the
picture is arranged: whatever stands at its sides is drawn closer to the middle, the banks bend as in a panorama, and the old bridge is
turned to about 30 degrees from the picture plane, so that its arches show. The road bridge that should stand in front, just downstream, is
left out. The churches keep their real sides: the choirs look east, towards the river.

Unchecked are the number and width of the arches and the form of the steel span, the shape of the High Bridge, the storeys, windows and roofs
of the churches, the museum, the old gate, the Augustinian and the Dominican church and the town hall, the fort, the quarry and the outline
of the hills. The fort may lie farther right in reality, behind the old bridge, and the hills in the south-west belong to the plateau of
Haspengouw rather than to South Limburg. Invented are all house fronts, the blocks of flats beside the museum, the churches of the far town,
the place of the small castle and its vines, the quay in front with its terraces, the landing stage and all boats.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target, opzij = 12.,2.4,1.5              # opzij: the camera stands a little to the right of the origin
lean = radians(pitch)
aim_camera(xyz(opzij,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(opzij,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, tricolour, tyre_offset
from hillside import Batch, TreeSpan, color, foliage, key, moments, sunrise, sunset

worp, lens = Random(1298), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for naam,toon,diep in (
        ('Mergel','ead8ac','cdb684'), ('Mergel licht','f4e8c8','dccba2'), ('Mergel oud','d9c598','b59f72'), ('Pleister wit','f7f2e6','ddd5c4'), ('Pleister crème','f1e2be','d6c194'), ('Pleister oker','e6bd77','c79752'),
        ('Pleister roze','e6b5a2','c98f7b'), ('Pleister grijs','d4d3cb','b3b3ac'), ('Pleister groen','c3cfb6','a0b092'), ('Pleister blauw','bccdd6','97adb9'), ('Hardsteen','aeb6ba','8b959b'), ('Hardsteen licht','c9cecd','a7afb0'),
        ('Kozijn','f7f3e8','ddd6c6'), ('Hout','8b664a','634730'), ('Hout licht','bd8d5a','94683c'), ('Hout grijs','9c9284','777065'), ('Grind','d9c8a6','bca680'), ('Beton','cfcbc2','aeaaa1'), ('Schoorsteen','a9705a','824f3e'),
        ('Zand','e8c07c','c4955a'), ('Zand donker','d2a464','aa8048'), ('Oeversteen','a9a496','827d70'), ('Schors','8d7f6b','5e5346')):
    surface(naam,toon,.86,texture=(diep,(1.9,2.1,2.6),.01))
for naam,toon,diep in (('Gras','86a550','5f7d38'), ('Weide','96ab5a','6f8a40')):
    surface(naam,toon,.94,texture=(diep,(1.5,1.5,1.5),.05))
city_paving(surface('Straatsteen','b3aaa0',.84,texture=('918a82',(1.8,1.8,2.2),.01)),.5,.3,-.3)
city_paving(surface('Kadesteen','c3b9ab',.84,texture=('a0978b',(1.5,1.6,2.2),.01)),.62,.36,.5)
city_paving(surface('Brugdek','c4beb4',.84,texture=('a19b92',(2.2,2.4,2.8),.01)),.42,.26,.52)
for naam,toon,diep in (('Leien 0','66717d','49535f'), ('Leien 1','737c86','545d68'), ('Leien 2','5a6573','404a57'), ('Leien 3','7d8186','5c6066'), ('Leien 4','6a6f7b','4b505c')):
    city_bond(surface(naam,toon,.6,.06,(diep,(2.6,2.6,2.6),.012)),course=.07)
city_bond(surface('Kerkleien','66707c',.58,.08,('4a535f',(1.6,1.6,1.6),.02)),course=.09)
for naam,toon,diep in (('Pannen rood','b05c43','82402d'), ('Pannen bruin','8d5747','66392d'), ('Pannen oud','9d6853','74473a')):
    city_pantiles(naam,toon,diep,rib=.13,course=.08)
for naam,toon,ruw,metaal in (
        ('Lood','8b939a',.5,.3), ('Zink licht','ccd5d8',.4,.4), ('IJzer','2f3538',.45,.35), ('Staal','a9b3b7',.4,.35), ('Brugstaal','8fa0a6',.45,.25), ('Goud','f1bf58',.3,.7),
        ('Koper','6fa28f',.6,.2), ('Messing','f0bd4e',.24,.8), ('Donker','2b2a2d',.9,0.), ('Schaduw','453d39',.95,0.), ('Lak wit','fbfaf5',.32,.03), ('Lak rood','b8322a',.38,.05), ('Lak blauw','28507f',.38,.05), ('Lak groen','27533f',.4,.05),
        ('Lak zwart','22252a',.36,.08), ('Lak crème','f3e7c9',.4,.03), ('Mahonie','83401f',.2,.05), ('Mahonie donker','5e2a16',.24,.05), ('Teak','c78f55',.5,0.), ('Doek crème','f8edd2',.7,0.), ('Doek wijnrood','8e2338',.7,0.), ('Doek wit','fdf9ef',.7,0.),
        ('Doek geel','efc452',.7,0.), ('Doek blauw','4d7fa8',.7,0.), ('Doek groen','5d9471',.7,0.), ('Doek rood','cc4a3c',.7,0.), ('Huid','dca37c',.7,0.), ('Huid donker','a5714c',.7,0.), ('Rubber','26282b',.8,0.), ('Zwaan','fdfcf8',.6,0.), ('Snavel','e98a2e',.6,0.), ('Stro','e4c67c',.8,0.),
        ('Terracotta','c0704a',.8,0.), ('Aarde','5b4636',.95,0.)):
    surface(naam,toon,ruw,metaal)


def metselwerk(naam, toon, diep, licht, donker, b=.25, h=.1, voeg='e4dcc4', deel=.5, wit=.16):
    """Stones in many shades of one tone, with paler joints."""
    g = bd._Graph(surface(naam,toon,.88,texture=(diep,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    plek = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    plek = g.node('VectorMath',plek,g.node('VectorMath',g.node('TexNoise',plek,None,2.6,2.).outputs[1],(.05,.035,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    steen = g.node('TexBrick',plek,color(licht),color(donker),color('fffaee'),1.,.009,.5,-.05,b,h,squash=.7,squash_frequency=3)
    mix = g.blend(deel,g.bs.inputs['Base Color'].links[0].from_socket,steen.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',steen.outputs[1],wit),mix,color(voeg)))
    deuk = g.node('Bump')
    deuk.invert = True
    deuk.inputs['Distance'].default_value, deuk.inputs['Strength'].default_value = .015,.35
    g.nt.links.new(steen.outputs[1],deuk.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,deuk.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],deuk.outputs[0])


surface('Zinkplaat','b9c5cb',.36,.5,('a4b2b9',(2.,2.,1.2),.006))
surface('Boogwit','f2f3f0',.42,.05,('e2e4e1',(1.6,1.6,1.6),.004))
surface('Plataanschors','b3a78c',.86,0,('7d745e',(2.2,2.2,1.6),.02))
metselwerk('Brugsteen','b4b1a8','85847f','fffdf6','b3b7b8',.38,.15,'d8d5ca',.7,.18)
metselwerk('Kademuur','a39f95','76736b','fff8ea','b0ada6',.46,.18,'c8c3b6',.7,.2)
metselwerk('Kolenzandsteen','8b7f72','5d534a','fff0dc','a19a92',.24,.09,'c5b8a4',.7,.22)
metselwerk('Kerkmergel','e6d3a6','c2a877','fff8e6','d9cba6',.22,.09,'f6ecd0',.5,.14)
metselwerk('Servaassteen','d6bf8f','ab9264','fff6de','c9b88f',.24,.095,'eee0be',.55,.14)
metselwerk('Janmergel','efe3c4','cfbd94','fffaf0','ddd0ac',.22,.09,'faf3e0',.45,.12)
metselwerk('Ossenbloed','98302a','6e1f1d','ffe9e0','c9a49c',.22,.09,'b8564c',.45,.16)
metselwerk('Baksteen rood','ad5a43','81402e','fff0e6','c9a79c',.16,.055,'d9bfa8',.5,.3)
metselwerk('Baksteen bruin','96604a','6d4232','fff0e6','bfa79c',.16,.055,'cfb9a4',.5,.3)
metselwerk('Baksteen licht','c48365','9c6048','fff4ea','d2b3a6',.16,.055,'e2cdb8',.5,.3)
metselwerk('Wallsteen','9c9384','6d665b','fff4e2','aaa49a',.28,.12,'c4bba8',.7,.24)


def aanlichten(naam, onder, boven, kracht):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(naam))
    toon = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    plat = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,onder,boven,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',plat,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,toon,color('ffdcb0'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.015,dusk=.2*kracht,night=.27*kracht,dawn=.03))))


for naam,onder,boven,kracht in (('Kerkmergel',.3,5.6,1.15), ('Kolenzandsteen',.3,6.2,1.25), ('Servaassteen',.3,5.6,1.), ('Ossenbloed',.6,7.,1.9), ('Janmergel',.3,6.,.8), ('Brugsteen',-1.,1.2,.95), ('Wallsteen',.1,2.4,.8),
                               ('Boogwit',0.,3.6,1.1), ('Zinkplaat',1.4,4.4,1.)):
    aanlichten(naam,onder,boven,kracht)


def gloeien(naam, toon, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(naam,toon,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloeien('Raamlicht','ffb765','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
gloeien('Etalage','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
gloeien('Lantaarnglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
gloeien('Wijzerplaat','ffe9bf','faf5e6',day=0.,evening=.06,dusk=.5,night=.75,dawn=.05)
gloeien('Kerkglas','ffb468','4a4f5c',day=.01,evening=.1,dusk=.4,night=.55,dawn=.1)
gloeien('Lampje','ffd08a','fbeccb',day=.02,evening=.9,dusk=3.,night=3.8,dawn=.7)
gloeien('Saloon','ffca86','7f9096',day=.03,evening=.3,dusk=.8,night=.95,dawn=.22)
RUITEN = ('cool','smoke','Raamlicht','cool','smoke','Raamlicht','smoke','cool','smoke','Raamlicht')
KLEREN = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0','a83a4c','5a9aa8')
BROEK = ('293445','443b3a','4a595f','8a7a62','594236')
HAAR = ('49342a','322a23','c9a279','dcc08a','8a5a38')
lampen = []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Deel(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., draai=0., k=1., hoog=None):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), hoog or k
        self.draai = draai+(i.draai if isinstance(i,Deel) else 0.)
        self.c, self.s = cos(draai)*k, sin(draai)*k

    def plek(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.plek(*p) if isinstance(self.i,Deel) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.i.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def zacht(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Lijn:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, punten, stap=.4):
        weg = np.array(bd._walk(punten,stap))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lang = float(self.s[-1])

    def bij(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def nabij(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, ver, loop = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            weg = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = weg.argmin(1), np.arange(len(r))
            ver.append(weg[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            loop.append(self.s[k]+t[i,k]*l[k])
        ver, loop = np.concatenate(ver), np.concatenate(loop)
        return (float(ver[0]),float(loop[0])) if np.ndim(x) == 0 else (ver.reshape(np.shape(x)),loop.reshape(np.shape(x)))

    def dwars(self, x):
        """How far along the line it crosses x."""
        return float(self.s[np.abs(self.p[:,0]-x).argmin()])

    def weg(self, s0=0., s1=None, stap=.6):
        s1 = self.lang if s1 is None else s1
        return [self.bij(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/stap)))]


def terrein(naam, xs, ds, hoogte, geldt, m, glad=True, zoom=()):
    """A height field over a grid, only the cells that geldt allows. Corners beyond a line of zoom, (line, offset, side), move onto it."""
    X, Y = np.meshgrid(xs,ds,indexing='ij')
    midden = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(geldt(midden(X),midden(Y)))
    n = X.shape[1]
    cellen = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    X, Y = X.ravel().copy(), Y.ravel().copy()
    for lijn,o,k in zoom:
        nr = np.unique(cellen)
        s, loop = lijn.nabij(X[nr],Y[nr])
        buiten = k*(s-o) < 1e-6
        for e,l in zip(nr[buiten],loop[buiten]):
            X[e], Y[e], _ = lijn.bij(float(l),o)
        weg = np.zeros(len(X),bool)
        weg[nr[buiten]] = True
        cellen = cellen[~weg[cellen].all(1)]
    gebruikt, terug = np.unique(cellen,return_inverse=True)
    x, d = X[gebruikt], Y[gebruikt]
    z = np.broadcast_to(hoogte(x,d),x.shape)
    return mesh(naam,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],terug.reshape(-1,4).tolist(),m,glad)


def balk(p, punten, b, h, m, einden=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, rij = len(punten), []
    for i,(x,d,z) in enumerate(punten):
        (a,c,_), (e,f,_) = punten[max(0,i-1)], punten[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        rij.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(rij,rij[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if einden:
        p.face([rij[0][j] for j in (0,3,2,1)],m)
        p.face(rij[-1],m)


def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def zijden(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Deel(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def schilddak(q, w, l, h, hoog, dak, over=.08, u=0., v=0., steil=1.):
    """A hipped roof over a body of w x l. steil below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-steil*b),.03) if w > l else (.03,max(.03,b-steil*a))
    rings(q,[rekt(a+over,b+over,h-.05,u,v),rekt(a+over,b+over,h,u,v),rekt(e,f,h+hoog,u,v)],dak)


def zadeldak(q, w, l, h, hoog, dak, gevel=None, over=.07, draai=0., u=0., v=0., rand='Kozijn'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Deel(q,u,v,h,draai)
    a, b, k = w/2, l/2, 2*hoog/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*(b+over),-k*over),(t*(a+over),t*(b+over),-k*over),(0,t*(b+over),hoog),(0,-t*(b+over),hoog)],dak)
        r.face([(t*(a+over),-t*(b+over),-k*over-.05),(0,-t*(b+over),hoog-.05),(0,t*(b+over),hoog-.05),(t*(a+over),t*(b+over),-k*over-.05)],rand)
        if gevel:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,hoog)],gevel)
        for e in (-1,1):
            y = e*(b+over)
            f = [(t*(a+over),y,-k*over-.07),(0,y,hoog-.07),(0,y,hoog+.012),(t*(a+over),y,-k*over+.012)]
            r.face(f[::-1] if t*e < 0 else f,rand)


def buis(q, punten, r, m, n=6):
    for a,b in zip(punten,punten[1:]):
        q.tube(a,b,r,m,n=n)


def spitsboog(f, u, y, z, w, h, m, n=4):
    """A pane with a pointed arch in the wall v = y."""
    k = z+h-.866*w
    rechts = [(u-w/2+w*cos(radians(60*i/n)),k+w*sin(radians(60*i/n))) for i in range(n+1)]
    links = [(2*u-a,b) for a,b in reversed(rechts[:-1])]
    f.face([(a,y,b) for a,b in [(u-w/2,z),(u+w/2,z)]+rechts+links],m)


def lantaarn(p, x, d, z, h=1.1, watt=0., m='IJzer'):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.13*h,.041*h,m,.025*h,n=6)
    p.vertical(x,d,z+.13*h,z+h,.018*h,m,n=5)
    lathe(p,x,d,[(z+h,.038*h),(z+1.14*h,.068*h)],'Lantaarnglas',6,pi/6)
    lathe(p,x,d,[(z+1.14*h,.086*h),(z+1.21*h,.011*h)],m,6,pi/6)
    if watt:
        lampen.append(((x,d,z+.93*h),watt))


def bogenmuur(p, plek, u0, u1, onder, boven, bogen, m, binnen, rug=None, n=10, ring=None):
    """A wall with round openings (middle, half width, foot, springing). boven is its height or a function of u."""
    hoog = boven if callable(boven) else lambda u: boven

    def veld(a, b, za, zb, ya, yb):
        p.face([plek(a,0,za),plek(b,0,zb),plek(b,0,yb),plek(a,0,ya)],m)
        if rug:
            p.face([plek(b,1,zb),plek(a,1,za),plek(a,1,ya),plek(b,1,yb)],rug)
    kant = u0
    for c,r,voet,kruin in [*bogen,(u1,0.,0.,0.)]:
        veld(kant,c-r,onder,onder,hoog(kant),hoog(c-r))
        if not r:
            break
        l, e = c-r, c+r
        if voet > onder:
            veld(l,e,onder,onder,voet,voet)
            p.face([plek(l,0,voet),plek(e,0,voet),plek(e,1,voet),plek(l,1,voet)],binnen)
        kromme = [(c-r*cos(pi*i/n),kruin+r*sin(pi*i/n)) for i in range(n+1)]
        for (a,z),(b,y) in zip(kromme,kromme[1:]):
            veld(a,b,z,y,hoog(a),hoog(b))
            p.face([plek(a,1,z),plek(b,1,y),plek(b,0,y),plek(a,0,z)],binnen)
        p.face([plek(l,0,voet),plek(l,1,voet),plek(l,1,kruin),plek(l,0,kruin)],binnen)
        p.face([plek(e,1,voet),plek(e,0,voet),plek(e,0,kruin),plek(e,1,kruin)],binnen)
        if ring:                                    # voussoirs round the opening
            b, y, toon = ring
            uit = [(c+(a-c)*(1+b/r),kruin+(z-kruin)*(1+b/r)) for a,z in kromme]
            for i in range(len(kromme)-1):
                p.face([plek(*(k[0],y,k[1])) for k in (kromme[i],kromme[i+1],uit[i+1],uit[i])],toon)
        kant = e


# --- Lie of the land --------------------------------------------------------------------------------------------------
PEIL, HORIZON, GRENS = -1.,.428,25.                 # the level of the river, the foot of the hills in the frame, the first row of the kit's city
# Both banks run from right to left, against the current. A straight river bends like this in a wide view.
STAD = Lijn([(48,-1.),(38,-.7),(30,-.1),(23,.6),(17,1.6),(12.4,3.),(8.4,5.),(4.6,7.1),(0,9.2),(-4.6,11.6),(-8.2,14.6),(-11.4,19.2),(-15,25.),(-20,31.5),(-27,38.5),(-36,46),(-48,55)])
WYCK = Lijn([(50,-62.),(37,-60.6),(27.5,-58.6),(19.8,-56.),(12.8,-52.8),(6.4,-49.2),(1,-45.2),(-3.7,-40.4),(-7.5,-34.4),(-9.9,-27.4),(-11.3,-20),(-12,-13),(-12.6,-6.4),(-13.8,-1.),(-14.9,4.4),(-16.8,10),(-19.8,15.8),(-24.4,21.8),(-31,28.4),(-40,36),(-52,45)])
zink = lens.recede(12.,0.,96.,HORIZON)
DIEP = np.linspace(-120.,130.,640)
WIJD, LAAG = np.array([lens.reach(float(d)) for d in DIEP]), np.array([zink(float(d)) for d in DIEP])
dal = lambda d: np.interp(d,DIEP,LAAG)                  # the plain sinks away towards the horizon
zicht = lambda x, d, meer=3.: np.abs(x-opzij) < np.interp(d,DIEP,WIJD)+meer


def grond(x, d):
    """Street level in the old town, rising a little from the quay."""
    return .1+.3*zacht((-STAD.nabij(x,d)[0]-2.4)/6.)+dal(d)


def wyck(x, d):
    """The east bank. The quay in front lies lower than the street at the bridge."""
    return dal(d)-.5*zacht((-np.asarray(d)-13.)/12.)


group('09  •  Maas')
XS, DS = np.arange(-56.,56.1,.8), np.arange(-74.,62.,.8)
terrein('Road bed',XS,DS,lambda x,d: grond(x,d)-.05*zacht((d-GRENS+.4)/.6),lambda x,d: (STAD.nabij(x,d)[0] < .36)&((d < GRENS+3.)|(STAD.nabij(x,d)[0] > -5.))&zicht(x,d,5.),'Straatsteen',zoom=[(STAD,-.2,-1)])
terrein('Gravel',XS,DS,lambda x,d: wyck(x,d),lambda x,d: (WYCK.nabij(x,d)[0] > -.36)&zicht(x,d,7.),'Kadesteen',zoom=[(WYCK,.2,1)])


def kademuur(naam, lijn, kant, hoogte, m='Kademuur', deksel='Hardsteen licht', diep=-2.1, breed=.42, stap=.6):
    """A quay wall with a coping. kant is the side of the line on which the water lies."""
    p, weg = city_parts(), lijn.weg(0.,None,stap)
    profiel = [(.16,diep),(0.,-.1),(.07,-.1),(.07,.04),(-breed,.04),(-breed,-.2)]
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        U, V = [[(q-sin(b)*kant*o,e+cos(b)*kant*o,z+(float(hoogte(q,e)) if j else min(0.,float(dal(e))))) for j,(o,z) in enumerate(profiel)] for q,e,b in ((x,d,a),(X,D,A))]
        for j in range(5):
            f = [V[j],U[j],U[j+1],V[j+1]]
            p.face(f if kant > 0 else f[::-1],m if j == 0 else deksel)
    p.draw(naam,0,0,0)


kademuur('Maasboulevard',STAD,1,grond)
kademuur('Wycker kade',WYCK,-1,wyck)

# --- The Saint Servatius Bridge ---------------------------------------------------------------------------------------
group('10  •  Sint Servaasbrug')
OOST, WEST = (-12.3,-6.9), (8.6,5.05)               # its ends on the quay of Wyck and in the old town
LANG, KOERS = hypot(WEST[0]-OOST[0],WEST[1]-OOST[1]), atan2(WEST[1]-OOST[1],WEST[0]-OOST[0])
BREED, VAL, STEEN, STEEK = .74, 1.1, 5.9, 2.42      # half its width, where the steel span and the stone begin, the pitch of the arches
PIJLERS = [STEEN+.34+STEEK*i for i in range(8)]
baan = lambda u: .3+.72*float(zacht((u+2.4)/5.))-.36*float(zacht((u-12.)/14.))


def servaas(q):
    """A mitre, staff and two attendants on the upstream face of the first stone pier."""
    u, v = PIJLERS[0], BREED+.17
    z = baan(u)
    q.block(u,v,z-.26,.59,.47,.81,'Brugsteen')
    q.block(u,v,z+.16,.65,.52,.12,'Hardsteen licht')
    q.block(u,v,z+.29,.5,.39,.14,'Hardsteen')
    lathe(q,u,v,[(z+.36,.155),(z+.69,.105),(z+.82,.143),(z+.87,.077)],'Mergel licht',8)
    lathe(q,u,v,[(z+.84,.065),(z+.94,.09),(z+1.,.079),(z+1.05,.115),(z+1.21,.018)],'Mergel licht',6)
    for s in (-1,1):
        q.tube((u+.086*s,v,z+.77),(u+.158*s,v+.046,z+.67),.058,'Mergel licht',n=6)
        lathe(q,u+s*.192,v+.056,[(z+.36,.075),(z+.57,.056),(z+.63,.068),(z+.707,.023)],'Mergel',6)
    q.vertical(u-.167,v+.054,z+.38,z+1.07,.018,'Mergel',n=6)
    lampen.append((q.plek(u,v-.33,z+.48),6.,'ffda9a'))


def stadswapen(q, u):
    """A red festival banner hung over the rail, with the Maastricht star."""
    z, v = baan(u), -BREED-.118
    q.tube((u-.36,v,z+.16),(u+.36,v,z+.16),.025,'Messing',n=6)
    for s in (-1,1):
        q.tube((u+s*.238,v,z+.16),(u+s*.238,-BREED+.06,z+.16),.018,'IJzer',n=4)
    polygon(q,[(u-.27,z+.17),(u-.27,z-.44),(u,z-.59),(u+.27,z-.44),(u+.27,z+.17)],v,.024,'Lak rood')
    punten = [(u+r*sin(pi*j/5),v-.014,z-.134+r*cos(pi*j/5)) for j in range(10) for r in [.082 if j%2 else .22]]
    for a,b in zip(punten,punten[1:]+punten[:1]):
        q.face([(u,v-.014,z-.134),b,a],'Doek wit')


def brug(p):
    """Seven stone arches on round-nosed piers, and a flat steel span on the side of Wyck that lets tall ships pass."""
    q = Deel(p,*OOST,0.,KOERS)
    plek = lambda u,t,w: (u,-BREED+2*BREED*t,w)
    bogen = [(a+STEEK/2,.94,-2.2,PEIL+.55) for a in PIJLERS[:-1]]
    bogenmuur(q,plek,STEEN,LANG+.5,-2.2,lambda u: baan(u)-.05,bogen,'Brugsteen','Kademuur',rug='Brugsteen',ring=(.16,-.014,'Hardsteen licht'),n=14)
    bogenmuur(q,plek,-2.4,VAL,-2.2,lambda u: baan(u)-.05,[],'Brugsteen','Kademuur',rug='Brugsteen')
    for u,k in ((STEEN,-1),(VAL,1)):                # the ends of the masonry at the steel span
        f = [(u,k*BREED,-2.2),(u,-k*BREED,-2.2),(u,-k*BREED,baan(u)-.05),(u,k*BREED,baan(u)-.05)]
        q.face(f,'Brugsteen')
    for u0,u1 in ((-2.4,VAL),(STEEN,LANG+.5)):
        us = np.linspace(u0,u1,max(3,round((u1-u0)/.6)))
        for a,b in zip(us,us[1:]):
            q.face([(a,-BREED,baan(a)),(b,-BREED,baan(b)),(b,BREED,baan(b)),(a,BREED,baan(a))],'Brugdek')
        for s in (-1,1):
            t = np.linspace(u0+.04,u1-.04,max(2,round((u1-u0)/1.2)))
            balk(q,[(float(u),s*(BREED-.05),baan(u)-.012) for u in t],.12,.22,'Brugsteen')
            balk(q,[(float(u),s*(BREED-.05),baan(u)+.205) for u in t],.18,.055,'Hardsteen licht')
            balk(q,[(float(u),s*(BREED+.012),baan(u)-.11) for u in np.linspace(u0+.02,u1-.02,max(2,round((u1-u0)/1.2)))],.12,.07,'Hardsteen licht')
    for i,u in enumerate(PIJLERS[:-1]):             # cutwaters with rounded noses and conical caps
        boven = PEIL+1.12
        # A low light grazes each vault. Keep the light itself out of the river reflection.
        lampen.append((q.plek(u+STEEK/2,-.3,PEIL+.79),18.,'ffb05b'))
        if i%2:
            stadswapen(q,u)
        for s in (-1,1):
            neus = [(u+.31*cos(pi*j/8),s*(BREED-.02)+s*.42*sin(pi*j/8)) for j in range(9)][::s]
            rings(q,[[(x,y,z) for x,y in neus] for z in (-2.2,boven)],'Brugsteen',caps=False)
            rings(q,[[(u+(x-u)*1.12,y+s*.03,z) for x,y in neus] for z in (boven,boven+.06)],'Hardsteen licht')
            for a,b in zip(neus,neus[1:]):
                q.face([(a[0],a[1],boven+.06),(b[0],b[1],boven+.06),(u,s*(BREED+.004),boven+.38)],'Hardsteen licht')
    servaas(q)
    a, b = VAL-.12, STEEN+.12                       # the steel span: a flat box with a slightly arched belly and railings
    us = np.linspace(a,b,13)
    buik = lambda u: baan(u)-.2-.2*(2*(u-a)/(b-a)-1)**2
    for u,w in zip(us,us[1:]):
        z, y, e, f = baan(u)+.012, baan(w)+.012, buik(u), buik(w)
        c = BREED-.02
        q.face([(u,-c,z),(w,-c,y),(w,c,y),(u,c,z)],'Lood')
        q.face([(u,-c,e),(w,-c,f),(w,-c,y),(u,-c,z)],'Brugstaal')
        q.face([(w,c,f),(u,c,e),(u,c,z),(w,c,y)],'Brugstaal')
        q.face([(u,c,e),(w,c,f),(w,-c,f),(u,-c,e)],'Brugstaal')
    for s in (-1,1):
        c = s*(BREED-.05)
        for h in (.13,.25):
            buis(q,[(float(u),c,baan(u)+h) for u in us],.014,'Staal',4)
        for u in np.linspace(a+.05,b-.05,17):
            q.vertical(float(u),c,baan(u),baan(u)+.25,.011,'Staal',n=4)
    for i,u in enumerate([VAL-.3,*PIJLERS[:-1],LANG+.1]):   # lanterns above the piers
        for s in (-1,1):
            if s>0 and i==1:
                continue                            # the statue stands here
            x, d, _ = q.plek(u,s*(BREED-.05))
            lantaarn(p,x,d,baan(u)+.25,.62,24. if s < 0 and i%2 == 0 else 0.)
    return q


p = city_parts()
steg = brug(p)
p.draw('Sint Servaasbrug',0,0,0)

# --- The basilica of Our Lady -----------------------------------------------------------------------------------------
group('11  •  Onze-Lieve-Vrouwebasiliek')
plan = Plots()
plan.reserve(*Deel(p,*OOST,0.,KOERS).plek(LANG+1.4,0.)[:2],3.4,1.7,KOERS,fixed=True)


def rond(f, u, y, z, w, h, m, n=6):
    """A pane with a round head."""
    arch(f,u,y,z,w,h,w/2,m,n)


def kruis(q, u, v, z, h=.42, haan=False):
    """A gilded ball and cross on top of a spire."""
    lathe(q,u,v,[(z-.04,.018),(z+.03,.05),(z+.09,.018)],'Goud',7)
    q.vertical(u,v,z+.05,z+h,.013,'Goud',n=4)
    if haan:
        q.block(u,v,z+h+.03,.16,.014,.08,'Goud')
    else:
        q.block(u,v,z+.72*h,.17,.022,.024,'Goud')


def toren(q, u, v, a, h, hoog, m, rand, lagen=4, dak='Kerkleien', open_=1):
    """A square Romanesque tower of half width a: flat corner strips, string courses, twin bell openings and a pointed roof."""
    t, g = Deel(q,u,v), h/lagen
    rings(t,[rekt(a,a,-.6),rekt(a,a,h)],m,caps=False)
    for i in range(1,lagen+1):
        rings(t,[rekt(a+.02,a+.02,i*g-.07),rekt(a+.07,a+.07,i*g-.03),rekt(a+.07,a+.07,i*g),rekt(a+.02,a+.02,i*g+.03)],rand,caps=False)
    for f,b,uit,k in zijden(t,2*a,2*a):
        for s in (-1,1):
            f.block(s*(a-.075),-uit-.008,h/2-.1,.15,.034,h-.2,rand if k%2 else m)
        for i in range(1,lagen):
            if i >= lagen-open_:                    # bells behind pairs of round arches
                for e in (-1,1):
                    rond(f,e*.36*a,-uit-.012,i*g+.13,.5*a+.05,.74*g+.03,rand)
                    rond(f,e*.36*a,-uit-.02,i*g+.15,.5*a-.04,.74*g-.03,'Schaduw')
                f.vertical(0.,-uit-.03,i*g+.13,i*g+.62*g,.026,rand,n=5)
            elif i%2 or lagen > 4:
                rond(f,0.,-uit-.012,i*g+.2*g,.5*a,.56*g,rand)
                rond(f,0.,-uit-.02,i*g+.23*g,.5*a-.07,.56*g-.06,'Kerkglas' if i%2 else 'Schaduw')
            for e in np.linspace(-.62,.62,5):       # corbels below the string course
                f.block(float(e)*a,-uit-.02,(i+1)*g-.12,.055,.05,.07,rand)
    rings(t,[rekt(a+.12,a+.12,h-.01),rekt(a+.12,a+.12,h+.04),rekt(.84*a,.84*a,h+.2*hoog),rekt(.02,.02,h+hoog)],dak)
    kruis(t,0.,0.,h+hoog)
    return t


def absis(q, uc, R, h, m, rand, hoog, n=9, zones=(.36,.7,.77,.955)):
    """A half round choir that looks along +u: blind arches, windows, and a gallery of small columns under the roof."""
    hoek = lambda i: -pi/2+pi*i/n
    ring = lambda r, z: [(uc+r*cos(hoek(i)),r*sin(hoek(i)),z) for i in range(n+1)]
    def mantel(r0, z0, r1, z1, m):
        a, b = ring(r0,z0), ring(r1,z1)
        for i in range(n):
            q.face([a[i],a[i+1],b[i+1],b[i]],m)
    z1, z2, g0, g1 = (k*h for k in zones)
    mantel(R+.05,-.6,R+.05,.2,rand)
    mantel(R+.05,.2,R,.26,rand)
    mantel(R,.2,R,g0,m)
    for z,r in ((z1,.05),(z2,.05),(g0,.07)):
        mantel(R,z-.06,R+r,z-.02,rand)
        mantel(R+r,z-.02,R+r,z+.02,rand)
        mantel(R+r,z+.02,R-.02,z+.045,rand)
    plat, koorde = R*cos(pi/2/n), 2*R*sin(pi/2/n)
    for i in range(n):
        f = Deel(q,uc,0.,0.,hoek(i+.5)+pi/2)
        rond(f,0.,-plat-.01,.32,.74*koorde,z1-.46,rand)
        rond(f,0.,-plat-.018,.34,.56*koorde,z1-.52,m if i%2 else 'Kerkglas')
        rond(f,0.,-plat-.01,z1+.09,.7*koorde,z2-z1-.18,rand)
        rond(f,0.,-plat-.018,z1+.12,.48*koorde,z2-z1-.25,'Kerkglas' if i%2 == 0 else m)
    for i in range(n+1):                            # slender half columns between the bays
        a = hoek(i)
        for lo,hi in ((.26,z1-.06),(z1+.045,z2-.06)):
            q.vertical(uc+R*cos(a),R*sin(a),lo,hi,.036,rand,n=5)
    boog = lambda s, t, w: (uc+(R+.02-.2*t)*cos(-pi/2+s/R),(R+.02-.2*t)*sin(-pi/2+s/R),w)
    l = pi*R/n
    bogenmuur(q,boog,0.,pi*R,g0+.045,g1,[((i+.5)*l/2,.38*l/2+.02,g0+.045,g1-.1-.2*l) for i in range(2*n)],rand,rand,n=5)
    mantel(R-.18,g0,R-.18,g1,'Schaduw')
    mantel(R+.02,g1,R+.1,g1+.05,rand)
    mantel(R+.1,g1+.05,R+.1,h,rand)
    top, onder = (uc-.1,0.,h+hoog), ring(R+.15,h-.03)
    mantel(R+.02,g1+.02,R+.15,h-.03,rand)
    for i in range(n):
        q.face([onder[i],onder[i+1],top],'Kerkleien')


def flank(q, u0, u1, b, z, w, h, n, m, rand, glas='Kerkglas', punt=False, pilaster=0.):
    """A row of n windows in the wall that looks along +v at v = b, with flat strips between them."""
    f = Deel(q,0.,0.,0.,pi)
    for i in range(n):
        u = -(u0+(u1-u0)*(i+.5)/n)
        for k,(e,t) in enumerate(((w+.09,rand),(w,glas))):
            (spitsboog if punt else rond)(f,u,-b-.01-.009*k,z-.045*(1-k),e,h+.09*(1-k),t)
    if pilaster:
        for i in range(n+1):
            f.block(-(u0+.06+(u1-u0-.12)*i/n),-b-.012,pilaster/2,.12,.05,pilaster,rand)


def lessenaar(q, u0, u1, b0, z0, b1, z1, m):
    """A lean-to roof over an aisle on the side of +v, and the same behind."""
    for s in (1,-1):
        f = [(u1,s*(b0+.08),z0-.03),(u0,s*(b0+.08),z0-.03),(u0,s*b1,z1),(u1,s*b1,z1)]
        q.face(f[::s],m)
        f = [(u1,s*(b0+.08),z0-.1),(u0,s*(b0+.08),z0-.1),(u0,s*(b0+.08),z0-.03),(u1,s*(b0+.08),z0-.03)]
        q.face(f[::s],'Lood')


def basiliek(p, x, d, draai, k):
    """Our Lady's. +u is the choir in the east, +v the north side that faces the viewer's right."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    m, r, z = 'Kerkmergel', 'Mergel licht', 'Kolenzandsteen'
    q.block(-1.6,0.,1.35,5.4,1.9,2.9,m)             # nave
    zadeldak(q,1.9,5.5,2.8,1.05,'Kerkleien',m,.07,pi/2,-1.65,0.,'Lood')
    q.block(-1.6,0.,.72,5.4,3.5,1.64,z)             # aisles of dark stone
    lessenaar(q,-4.3,1.1,1.75,1.54,.95,2.06,'Kerkleien')
    flank(q,-4.2,1.05,1.75,.62,.24,.62,6,z,r,pilaster=1.42)
    flank(q,-4.2,1.05,.95,2.18,.2,.44,8,m,r)
    q.block(1.8,0.,1.35,1.5,4.3,2.9,m)              # transept
    zadeldak(q,1.5,4.36,2.8,.94,'Kerkleien',m,.07,0.,1.8,0.,'Lood')
    f = Deel(q,1.8,0.,0.,pi)
    for u in (-.36,.36):
        rond(f,u,-2.16,.7,.34,1.35,r)
        rond(f,u,-2.17,.74,.24,1.24,'Kerkglas')
    rond(f,0.,-2.16,2.28,.3,.62,r)
    rond(f,0.,-2.17,2.32,.2,.52,'Kerkglas')
    for u in (-.69,0.,.69):
        f.block(u,-2.17,1.3,.1,.05,2.6,r)
    q.block(3.2,0.,1.35,1.5,1.9,2.9,m)              # choir bay
    zadeldak(q,1.9,1.62,2.8,1.05,'Kerkleien',m,.07,pi/2,3.24,0.,'Lood')
    absis(q,3.95,1.1,3.05,m,r,.82)
    for s in (-1,1):
        toren(q,3.2,s*1.62,.58,4.75,1.45,m,r,5,open_=2)
    q.block(-4.95,0.,2.3,1.3,4.3,5.8,z)             # the west front, sheer as a castle wall
    rings(q,[rekt(.69,2.2,5.2,-4.95),rekt(.76,2.27,5.25,-4.95),rekt(.76,2.27,5.32,-4.95)],'Hardsteen')
    zadeldak(q,1.34,4.2,5.32,.44,'Kerkleien',z,.04,0.,-4.95,0.,'Lood')
    f = Deel(q,-4.95,0.,0.,pi/2)                    # its back, above the roof of the nave
    for i in range(7):
        rond(f,-1.5+.5*i,-.66,4.36,.3,.62,'Hardsteen licht')
        rond(f,-1.5+.5*i,-.668,4.4,.2,.52,'Schaduw' if i%3 else 'Kerkglas')
    f.block(0.,-.66,4.22,3.9,.05,.07,'Hardsteen licht')
    f = Deel(q,-4.95,0.,0.,pi)
    for i in range(3):
        rond(f,0.,-2.16,1.1+1.35*i,.13,.5,'Schaduw')
    for s in (-1,1):                                # two slim round stair turrets
        lathe(q,-4.95,s*2.3,[(-.6,.46),(.3,.46),(.34,.43),(5.7,.43)],z,14,caps=False)
        for w in (1.9,3.5,5.2):
            lathe(q,-4.95,s*2.3,[(w-.04,.43),(w,.47),(w+.05,.47),(w+.09,.43)],'Hardsteen',14,caps=False)
        lathe(q,-4.95,s*2.3,[(5.62,.44),(5.7,.52),(5.75,.52),(5.98,.36),(6.75,.015)],'Kerkleien',14)
        kruis(q,-4.95,s*2.3,6.75,.3)
        for a in (.2,1.5,2.8,4.1):
            for w in (.9,2.6,4.4):
                g = Deel(q,-4.95,s*2.3,0.,a+.4*w)
                rond(g,0.,-.436,w,.09,.34,'Schaduw',4)
        for a in np.arange(0.,tau,pi/4):
            rond(Deel(q,-4.95,s*2.3,0.,float(a)),0.,-.436,5.3,.17,.27,'Schaduw',4)
    c = Deel(q,-3.7,2.6,0.)                         # the Gothic chapel by the north-west corner
    c.block(0.,0.,.5,1.7,1.5,2.2,'Janmergel')
    schilddak(c,1.7,1.5,1.58,.8,'Kerkleien',.07)
    f = Deel(c,0.,0.,0.,pi)
    for u in (-.45,.45):
        spitsboog(f,u,-.762,.35,.46,1.05,'Mergel licht')
        spitsboog(f,u,-.77,.39,.36,.94,'Kerkglas')
    for u in (-.84,0.,.84):
        f.block(u,-.8,.62,.13,.12,1.5,'Mergel licht')
    return q


OLV, OLVD, OLVK = (.1,16.9), radians(229.), 1.08
p = city_parts()
kerk = basiliek(p,*OLV,OLVD,OLVK)
p.draw('Onze-Lieve-Vrouwebasiliek',0,0,0)
for u,v,w,l in ((-.4,0.,10.2,3.9),(1.8,0.,1.8,4.8),(3.2,0.,1.5,4.7),(-4.95,0.,1.8,5.6),(-3.7,2.6,2.,1.9)):
    plan.reserve(*kerk.plek(u,v)[:2],w*OLVK,l*OLVK,OLVD,fixed=True)

# --- Saint John's and Saint Servatius ---------------------------------------------------------------------------------
group('12  •  Sint-Jan en Sint-Servaas')


def pinakel(q, u, v, z, b, h, m='Janmergel'):
    q.block(u,v,z+.22*h,b,b,.44*h,m)
    rings(q,[rekt(.62*b,.62*b,z+.44*h,u,v),rekt(.62*b,.62*b,z+.47*h,u,v),rekt(.01,.01,z+h,u,v)],m)


def sintjan(p, x, d, draai, k):
    """A slender Gothic tower in ox-blood red with pale edges: three square stages, then an open octagon."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    a, m, r = .64, 'Ossenbloed', 'Janmergel'
    rings(q,[rekt(a+.05,a+.05,-.6),rekt(a+.05,a+.05,.3),rekt(a,a,.38),rekt(a-.04,a-.04,4.75)],m,caps=False)
    for w in (1.55,3.05,4.7):
        rings(q,[rekt(a+.01,a+.01,w-.06),rekt(a+.09,a+.09,w-.01),rekt(a+.09,a+.09,w+.04),rekt(a+.01,a+.01,w+.08)],r,caps=False)
    for f,b,uit,j in zijden(q,2*a,2*a):
        for s in (-1,1):                            # corner buttresses that step back
            for z0,z1,c in ((-.6,1.5,.1),(1.5,3.,.075),(3.,4.66,.05)):
                f.block(s*(a-.1),-uit-c/2+.02,(z0+z1)/2,.2-.02*z0,c+.04,z1-z0,m)
                f.block(s*(a-.1),-uit-c-.004,(z0+z1)/2,.075,.018,z1-z0-.06,r)
        spitsboog(f,0.,-uit-.012,.42,.56,.98,r)
        spitsboog(f,0.,-uit-.02,.46,.44,.86,'Kerkglas')
        f.block(0.,-uit-.03,.84,.035,.02,.74,r)
        for z,h in ((1.72,1.16),(3.22,1.32)):
            for u in (-.2,.2):
                spitsboog(f,u,-uit+.008,z,.31,h,r)
                spitsboog(f,u,-uit+.0,z+.04,.22,h-.12,'Schaduw')
                f.block(u,-uit-.012,z+.44*h,.026,.02,.8*h,r)
                f.block(u,-uit-.016,z+.5*h,.22,.02,.03,r)
        for i in range(7):                          # balustrade round the octagon
            f.block((i-3)*.19,-uit-.06,4.89,.05,.05,.2,r)
        f.block(0.,-uit-.06,5.,2*a+.16,.07,.05,r)
    for s in (-1,1):
        for t in (-1,1):
            pinakel(q,s*(a+.02),t*(a+.02),4.75,.15,.95)
    R = .52
    lathe(q,0.,0.,[(4.7,R+.02),(4.9,R),(4.98,R-.02)],m,8,pi/8)
    lathe(q,0.,0.,[(4.98,.3),(6.4,.3)],'Raamlicht',8,pi/8)     # the lit heart of the lantern
    for i in range(8):
        t = pi/8+pi/4*i
        c, s = cos(t), sin(t)
        q.vertical(R*c,R*s,4.96,6.46,.085,m,.075,n=6)
        q.vertical((R+.07)*c,(R+.07)*s,4.96,6.3,.03,r,.02,n=4)
        pinakel(q,(R+.03)*c,(R+.03)*s,6.42,.075,.42)
        f = Deel(q,0.,0.,0.,pi/4*i)
        y = -R*cos(pi/8)
        l = R*sin(pi/8)
        for w,h in ((5.62,.05),(6.1,.05)):
            f.block(0.,y,w,2*l-.1,.04,h,r)
        f.block(0.,y,5.5,.028,.04,1.2,r)
        vlak(f,-l,l,6.2,6.46,y-.012,m)
        spitsboog(f,0.,y-.02,6.18,.2,.18,'Schaduw')
        f.block(0.,y-.01,6.47,2*l+.03,.1,.05,r)
    lathe(q,0.,0.,[(6.44,R+.1),(6.5,R+.1),(6.62,.4),(7.35,.05),(7.4,.02)],'Kerkleien',8,pi/8)
    kruis(q,0.,0.,7.38,.36,True)
    q.block(3.05,0.,.95,4.7,1.7,2.5,r)              # the pale nave and choir
    zadeldak(q,1.7,4.7,2.2,1.05,'Kerkleien',r,.06,pi/2,3.05,0.,'Lood')
    q.block(2.7,0.,.45,3.9,3.,1.5,r)
    lessenaar(q,.75,4.65,1.5,1.2,.85,1.62,'Kerkleien')
    flank(q,.8,4.6,1.5,.3,.3,.74,5,r,'Mergel licht',punt=True,pilaster=1.12)
    flank(q,.8,4.6,.85,1.68,.22,.4,5,r,'Mergel licht',punt=True)
    lathe(q,5.4,0.,[(-.3,.85),(2.2,.85)],r,8,pi/8)
    lathe(q,5.4,0.,[(2.17,.93),(2.22,.93),(3.2,.02)],'Kerkleien',8,pi/8)
    for i in range(-2,3):
        f = Deel(q,5.4,0.,0.,pi/2+pi/4*i)
        spitsboog(f,0.,-.795,.5,.36,1.4,'Mergel licht')
        spitsboog(f,0.,-.803,.54,.27,1.28,'Kerkglas')
    lathe(q,4.2,0.,[(3.2,.1),(3.6,.1),(3.62,.15),(4.2,.01)],'Lood',6)
    return q


def sintservaas(p, x, d, draai, k):
    """Saint Servatius: apse between two towers in the east, a massive block with two more in the west."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    m, r = 'Servaassteen', 'Mergel licht'
    q.block(-.9,0.,1.15,5.2,1.9,2.9,m)
    zadeldak(q,1.9,5.3,2.6,1.,'Kerkleien',m,.07,pi/2,-.9,0.,'Lood')
    q.block(-.9,0.,.55,5.2,3.6,1.7,m)
    lessenaar(q,-3.5,1.7,1.8,1.4,.95,1.95,'Kerkleien')
    flank(q,-3.4,1.6,1.8,.36,.3,.72,6,m,r,punt=True,pilaster=1.32)
    flank(q,-3.4,1.6,.95,2.04,.2,.4,7,m,r)
    q.block(2.35,0.,1.15,1.3,4.,2.9,m)
    zadeldak(q,1.3,4.06,2.6,.9,'Kerkleien',m,.07,0.,2.35,0.,'Lood')
    f = Deel(q,2.35,0.,0.,pi)
    rond(f,0.,-2.01,.8,.44,1.4,r)
    rond(f,0.,-2.02,.85,.33,1.28,'Kerkglas')
    q.block(3.5,0.,1.15,1.2,1.8,2.9,m)
    zadeldak(q,1.8,1.3,2.6,1.,'Kerkleien',m,.07,pi/2,3.55,0.,'Lood')
    absis(q,4.05,1.02,2.85,m,r,.78)
    for s in (-1,1):
        toren(q,3.45,s*1.5,.54,4.3,1.6,m,r,5,open_=2)
    q.block(-4.4,0.,1.75,1.9,4.2,4.1,m)             # the western block
    rings(q,[rekt(.96,2.11,3.72,-4.4),rekt(1.03,2.18,3.78,-4.4),rekt(1.03,2.18,3.84,-4.4)],r)
    schilddak(q,1.9,4.2,3.84,.8,'Kerkleien',.05,-4.4)
    f = Deel(q,-4.4,0.,0.,pi)
    for i in range(3):
        for z,h in ((.4,1.),(1.6,.8),(2.75,.8)):
            rond(f,(i-1)*.58,-2.112,z,.4,h,r)
            rond(f,(i-1)*.58,-2.122,z+.04,.3,h-.1,'Kerkglas' if z > 1. else m)
    for s in (-1,1):
        t = toren(q,-4.4,s*1.45,.6,5.5,1.7,m,r,5,open_=1)
    return q


JAN, JAND, SERVAAS, SERD = (8.75,26.2), radians(222.), (13.35,24.5), radians(229.)
p = city_parts()
jan = sintjan(p,*JAN,JAND,1.05)
p.draw('Sint-Janskerk',0,0,0)
p = city_parts()
servaas = sintservaas(p,*SERVAAS,SERD,.98)
p.draw('Sint-Servaasbasiliek',0,0,0)
plan.reserve(*JAN,1.7,1.7,JAND,fixed=True)
plan.reserve(*jan.plek(3.4,0.)[:2],5.8,3.3,JAND,fixed=True)
for u,w,l in ((-.4,10.4,3.9),(3.3,1.6,4.6),(2.35,1.5,4.3),(-4.4,2.2,4.6)):
    plan.reserve(*servaas.plek(u,0.)[:2],w,l,SERD,fixed=True)

# --- The old town -----------------------------------------------------------------------------------------------------
group('13  •  Stokstraatkwartier')
STOK = .46                                          # the height of a storey
BAKSTEEN = ('Baksteen rood','Baksteen bruin','Baksteen licht')
PLEISTER = ('Pleister wit','Pleister crème','Pleister oker','Pleister roze','Pleister grijs','Pleister groen','Pleister blauw','Mergel','Mergel licht')
LEIEN = ('Leien 0','Leien 1','Leien 2','Leien 3','Leien 4','Leien 0','Leien 2','Pannen rood','Pannen bruin','Leien 1')
LUIK = ('4f6b58','7b2f33','5f6f7c','e9e4d6','3f5a6b')
huizen, bouw = [], Random(1284)


def dakkapel(q, u, v, z, m, dak, draai=0., b=.26, h=.27):
    """A dormer whose front stands at v and looks towards -v of its own axes."""
    f = Deel(q,u,v,z,draai)
    f.face([(-b/2,0,0),(b/2,0,0),(b/2,0,h),(0,0,h+.45*b),(-b/2,0,h)],m)
    vlak(f,-b/2+.045,b/2-.045,.045,h-.02,-.012,'Raamlicht' if worp.random() < .3 else 'smoke')
    for s in (-1,1):
        e = [(s*b/2,0,0.),(s*b/2,.36,h+.05),(s*b/2,0,h)]
        f.face(e if s > 0 else e[::-1],m)
        e = [(s*(b/2+.035),-.045,h-.03),(0,-.045,h+.45*b+.025),(0,.46,h+.45*b+.025),(s*(b/2+.035),.4,h-.03)]
        f.face(e[::-1] if s > 0 else e,dak)


def raam(f, u, y, z, w, h, lijst='Hardsteen licht', soort='schuif', fijn=1, glas=None):
    """A window in the wall v = y: a stone frame, glass, and a cross of stone or white glazing bars."""
    vlak(f,u-w/2-.032,u+w/2+.032,z-.036,z+h+.032,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or worp.choice(RUITEN))
    staaf, m = (.018,lijst) if soort == 'kruis' else (.011,'Kozijn')
    k = z+(.58 if soort == 'kruis' else .64)*h
    vlak(f,u+.02*w-staaf,u+.02*w+staaf,z,z+h,y-.03,m)
    vlak(f,u-w/2,u+w/2,k-staaf,k+staaf,y-.027,m)
    if fijn > 1:
        f.block(u,y-.035,z-.05,w+.13,.07,.035,lijst)


def gevel(f, w, y, n, g, ab, winkel, soort, luiken=None, fijn=1, lijst='Hardsteen licht'):
    """Rows of windows over a ground floor with a door or shops. ab is the first storey that can be seen."""
    m = max(2,round((w-.1)/(.5 if soort == 'kruis' else .42)))
    t = (w-.12)/m
    b, hoog = min(.27 if soort == 'kruis' else .19,.56*t), g*(.6 if soort == 'kruis' else .64)
    for k in range(max(1,ab),n):
        for i in range(m):
            u, z = (i-(m-1)/2)*t, k*g+.08+.14*g
            raam(f,u,y,z,b,hoog*(1. if k < n-1 or n < 4 else .8),lijst,soort,fijn)
            for s in (-1,1) if luiken else ():
                vlak(f,u+s*(b/2+.075)-.036,u+s*(b/2+.075)+.036,z-.01,z+hoog+.01,y-.018-.003*s,luiken)
        if soort == 'kruis':                        # bands of blue stone at sill and lintel
            for z in (k*g+.08+.14*g-.052,k*g+.08+.14*g+hoog+.045):
                vlak(f,-w/2+.01,w/2-.01,z-.012,z+.012,y-.007,lijst)
    if ab > 0:
        return
    deur = bouw.randrange(m)
    for i in range(m):
        u = (i-(m-1)/2)*t
        if i == deur:
            vlak(f,u-.31*t,u+.31*t,0.,.86*g,y-.012,lijst)
            vlak(f,u-.22*t,u+.22*t,0.,.62*g,y-.022,bouw.choice(('Lak groen','Mahonie donker','Lak blauw','Lak rood')))
            vlak(f,u-.22*t,u+.22*t,.65*g,.8*g,y-.022,'Etalage')
        elif winkel:
            vlak(f,u-.41*t,u+.41*t,.05*g,.82*g,y-.012,lijst)
            vlak(f,u-.35*t,u+.35*t,.12*g,.76*g,y-.022,'Etalage')
        else:
            raam(f,u,y,.26*g,b,.94*hoog,lijst,soort,fijn)
    if winkel and bouw.random() < .6:               # an awning
        u0, u1, doek = -w/2+.1, w/2-.1, bouw.choice(('Doek crème','Doek wijnrood','Doek crème','Doek groen'))
        f.face([(u0,y-.3,.78*g),(u1,y-.3,.78*g),(u1,y-.024,.98*g),(u0,y-.024,.98*g)],doek)
        f.face([(u0,y-.024,.96*g),(u1,y-.024,.96*g),(u1,y-.3,.76*g),(u0,y-.3,.76*g)],doek)


def huis(p, x, d, z, draai, w, l, n, muur, vorm='mansarde', soort='schuif', ab=0, winkel=False, fijn=1, g=STOK, dak=None, steil=1., zij=0, luiken=None, rug=False, lijst='Hardsteen licht'):
    """A town house. vorm: mansarde, zadel (ridge along the street), top (gable to the street) or schild. zij shows windows on that side."""
    q = Deel(p,x,d,z,draai)
    a, b, h = w/2, l/2, n*g+.08
    dak, k = dak or bouw.choice(LEIEN), g/STOK
    rings(q,[rekt(a,b,-.6),rekt(a,b,h)],muur,caps=False)
    rings(q,[rekt(a+.005,b+.005,-.6),rekt(a+.005,b+.005,.13*k)],'Hardsteen',caps=False)
    rings(q,[rekt(a+.008,b+.008,h-.08*k),rekt(a+.055*k,b+.055*k,h-.012)],lijst if soort == 'kruis' else 'Kozijn',caps=False)
    if muur in BAKSTEEN:                            # quoins of blue stone on the corners of the front
        m = int((h-.2)/(.13*k))
        for i in range(m):
            c = (.09,.055)[i%2]*k
            for s in (-1,1):
                vlak(q,*sorted((s*a,s*(a-c))),.15*k+i*.13*k,.15*k+i*.13*k+.075*k,-b-.009,lijst)
    gevel(q,w,-b,n,g,ab,winkel,soort,luiken,fijn,lijst)
    for s in (-1,1):
        if zij == s or zij == 2:
            gevel(Deel(q,0.,0.,0.,s*pi/2),l,-a,n,g,max(1,ab),False,soort,None,fijn,lijst)
    if rug:
        gevel(Deel(q,0.,0.,0.,pi),w,-b,n,g,ab,False,soort,luiken,fijn,lijst)
    m = max(1,round((w-.1)/(.62*k)))
    if vorm == 'mansarde':
        t, y = .52*steil*k, .9*steil*k
        rings(q,[rekt(a+.07*k,b+.07*k,h-.03),rekt(a+.07*k,b+.07*k,h+.015),rekt(a-.13*k,b-.2*k,h+t),rekt(max(.03,a-.13*k-.8*(b-.2*k)),.03,h+y)],dak)
        balk(q,[(-a+.13*k,-b+.2*k,h+t-.012),(a-.13*k,-b+.2*k,h+t-.012)],.05*k,.035*k,'Lood')
        for i in range(m):
            dakkapel(q,((i+.5)/m-.5)*(w-.1),-b-.01,h+.07*k,'Kozijn',dak,0.,.27*k,.3*k)
        if zij:
            for s in ((-1,1) if zij == 2 else (zij,)):
                dakkapel(q,s*(a+.01),0.,h+.07*k,'Kozijn',dak,s*pi/2,.27*k,.3*k)
        nok = y
    elif vorm == 'top':
        nok = .95*w*steil
        zadeldak(q,w,l,h,nok,dak,muur,.05*k,0.,0.,0.,'Lood')
        for i in range(2 if w > 1.4*k else 1):
            raam(q,(i-.5)*.44*k if w > 1.4*k else 0.,-b,h+.14*k,.17*k,.26*k,lijst,soort,fijn)
        raam(q,0.,-b,h+.5*nok,.13*k,.18*k,lijst,soort,fijn)
        if soort == 'kruis':                        # shoulders and a finial of blue stone
            for s in (-1,1):
                q.block(s*(a-.02),-b+.02,h+.03,.16*k,.14*k,.12*k,lijst)
            q.block(0.,-b+.02,h+nok+.02,.12*k,.12*k,.16*k,lijst)
    elif vorm == 'schild':
        nok = .72*l*steil
        schilddak(q,w,l,h-.012,nok,dak,.09*k,steil=.8)
        for i in range(max(1,m-1)):
            dakkapel(q,((i+.5)/max(1,m-1)-.5)*(w-.5*k),-b+.12*k,h+.1*k,'Kozijn',dak,0.,.25*k,.26*k)
    else:
        nok = .82*l*steil
        zadeldak(q,l,w,h,nok,dak,muur,.06*k,pi/2,0.,0.,'Lood')
        for i in range(m):
            dakkapel(q,((i+.5)/m-.5)*(w-.16),-b*.74,h+.3*nok,'Kozijn',dak,0.,.25*k,.26*k)
        if w > 1.6*k and bouw.random() < .5:
            for i in range(max(1,m-1)):
                dakkapel(q,((i+.5)/max(1,m-1)-.5)*(w-.4),-b*.4,h+.62*nok,'Kozijn',dak,0.,.2*k,.2*k)
    for i in range(1+(w > 1.7*k)):
        u, v = (bouw.uniform(-.6,.6) if w <= 1.7*k else (-1)**i*bouw.uniform(.55,.8))*a, bouw.uniform(.1,.35)*b
        q.block(u,v,h+.72*nok,.2*k,.17*k,.72*k,'Schoorsteen')
        q.block(u,v,h+.72*nok+.375*k,.25*k,.22*k,.045*k,'Hardsteen')
        for e in (-.05,.05):
            q.vertical(u+e*k,v,h+.72*nok+.39*k,h+.72*nok+.5*k,.032*k,'Terracotta',n=5)
    return q


def helpoort(p, x, d, draai, k=1.):
    """The oldest gate of the town: a pointed passage between two round turrets."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    m, r = 'Wallsteen', 'Mergel licht'
    rings(q,[rekt(.52,.5,-.6),rekt(.52,.5,2.05)],m,caps=False)
    schilddak(q,1.04,1.,2.05,.9,'Leien 2',.09)
    spitsboog(q,0.,-.512,0.,.5,.98,r)
    spitsboog(q,0.,-.522,0.,.38,.88,'Schaduw')
    for u in (-.2,.2):
        raam(q,u,-.5,1.35,.13,.26,r,'kruis')
    for s in (-1,1):
        lathe(q,s*.72,-.3,[(-.6,.41),(2.05,.38)],m,14,caps=False)
        lathe(q,s*.72,-.3,[(1.98,.4),(2.04,.46),(2.09,.46),(2.3,.33),(3.3,.015)],'Leien 0',14)
        lathe(q,s*.72,-.3,[(1.1,.4),(1.14,.43),(1.19,.43),(1.22,.39)],r,14,caps=False)
        kruis(q,s*.72,-.3,3.3,.26,s > 0)
        for a in (-.7,.1,.9):
            for w in (.5,1.42):
                rond(Deel(q,s*.72,-.3,0.,a),0.,-.402,w,.1,.3,'Schaduw',4)
    plan.reserve(x,d,2.5*k,1.8*k,draai,fixed=True)
    return q


def muur(p, s0, s1, o, h, naam='Wallsteen', torens=()):
    """A piece of the town wall that follows the quay, with battlements."""
    weg = STAD.weg(s0,s1,.42)
    balk(p,[(*STAD.bij(float(s),o)[:2],-.4) for s in np.linspace(s0,s1,12)],.34,h+.4+float(grond(*STAD.bij((s0+s1)/2,o)[:2])),naam)
    top = h+float(grond(*STAD.bij((s0+s1)/2,o)[:2]))
    for i,s in enumerate(np.arange(s0+.1,s1,.3)):
        x, d, a = STAD.bij(float(s),o+.11)
        Deel(p,x,d,top,a).block(0.,0.,.09,.17,.1,.2,naam)
    for s,r,hh in torens:
        x, d, a = STAD.bij(s,o)
        q = Deel(p,x,d,0.,a)
        lathe(q,0.,0.,[(-.4,r+.03),(hh,r)],naam,14,caps=False)
        lathe(q,0.,0.,[(hh-.04,r+.02),(hh+.02,r+.09),(hh+.07,r+.09),(hh+1.15*r+.3,.015)],'Leien 2',14)
        for a_ in np.arange(-.9,1.,.6):
            rond(Deel(q,0.,0.,0.,pi+float(a_)),0.,-r-.02,.62*hh,.1,.3,'Schaduw',4)
        plan.reserve(x,d,2*r+.2,2*r+.2,a,fixed=True)


def augustijnen(p, x, d, draai, k=1.):
    """The baroque front of the Augustinian church on the quay: two orders of pilasters, volutes and a pediment."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    m, r = 'Baksteen bruin', 'Hardsteen licht'
    q.block(0.,1.5,.7,2.,3.,2.6,m)
    zadeldak(q,2.,3.,2.,1.25,'Leien 1',m,.05,v=1.5,rand='Lood')
    rings(q,[rekt(1.06,.12,-.6),rekt(1.06,.12,2.)],r,caps=False)
    for z in (.18,1.12,2.):
        rings(q,[rekt(1.07,.13,z-.05),rekt(1.13,.19,z),rekt(1.13,.19,z+.05),rekt(1.07,.13,z+.08)],'Hardsteen')
    for z0,z1 in ((.2,1.07),(1.2,1.94)):
        for u in (-.95,-.48,.48,.95):
            q.block(u,-.14,(z0+z1)/2,.13,.05,z1-z0,'Hardsteen')
        for u in (-.72,.72):
            rond(q,u,-.13,z0+.12,.22,.6,'Hardsteen')
            rond(q,u,-.14,z0+.15,.15,.52,'Schaduw')
    rond(q,0.,-.13,.0,.5,.95,'Hardsteen')
    rond(q,0.,-.142,.0,.38,.84,'Mahonie donker')
    rond(q,0.,-.13,1.24,.5,.68,'Hardsteen')
    rond(q,0.,-.142,1.28,.38,.58,'Kerkglas')
    krul = [(-.98,2.08),(-.9,2.3),(-.68,2.42),(-.52,2.66),(-.5,2.98),(-.56,3.04),(-.3,3.18),(0.,3.24)]
    polygon(q,[(u,z) for u,z in krul]+[(-u,z) for u,z in krul[-2::-1]],-.12,.24,r)
    for u in (-.4,.4):
        q.block(u,-.14,2.52,.1,.05,.86,'Hardsteen')
    rond(q,0.,-.13,2.2,.34,.6,'Hardsteen')
    rond(q,0.,-.142,2.24,.24,.5,'Schaduw')
    kruis(q,0.,0.,3.26,.3)
    plan.reserve(*q.plek(0.,1.45)[:2],2.3*k,3.3*k,draai,fixed=True)


def dominicanen(p, x, d, draai, k=1.):
    """The long steep roof of the Dominican church, today a bookshop, with buttresses and a ridge turret."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    q.block(0.,0.,1.,5.2,1.7,2.4,'Janmergel')
    zadeldak(q,1.7,5.2,2.2,1.5,'Kerkleien','Janmergel',.06,pi/2,rand='Lood')
    q.block(0.,0.,.4,5.2,2.9,1.4,'Janmergel')
    lessenaar(q,-2.6,2.6,1.45,1.1,.85,1.5,'Kerkleien')
    for t in (0.,pi):
        f = Deel(q,0.,0.,0.,t)
        for i in range(6):
            u = -2.16+.866*i
            spitsboog(f,u,-.86,1.56,.26,.56,'Mergel licht')
            spitsboog(f,u,-.87,1.6,.18,.46,'Kerkglas')
            spitsboog(f,u,-1.462,.25,.3,.72,'Mergel licht')
            spitsboog(f,u,-1.472,.29,.21,.6,'Kerkglas')
            f.block(u+.433,-1.5,.55,.12,.16,1.5,'Mergel licht')
    lathe(q,-1.4,0.,[(3.5,.13),(4.,.13),(4.02,.2),(4.7,.01)],'Lood',6)
    kruis(q,-1.4,0.,4.68,.24)
    plan.reserve(x,d,5.6*k,3.2*k,draai,fixed=True)


def stadhuis(p, x, d, draai, k=1.):
    """The town hall on the market: a grey stone cube with a hipped roof and a white bell lantern."""
    q = Deel(p,x,d,float(grond(x,d)),draai,k)
    m, r = 'Pleister grijs', 'Hardsteen licht'
    rings(q,[rekt(1.5,1.4,-.6),rekt(1.5,1.4,2.3)],m,caps=False)
    for z in (.62,1.5,2.24):
        rings(q,[rekt(1.51,1.41,z-.05),rekt(1.57,1.47,z),rekt(1.57,1.47,z+.05),rekt(1.51,1.41,z+.07)],r)
    for f,b,uit,j in zijden(q,3.,2.8):
        n = 7
        for i in range(n):
            u = (i-(n-1)/2)*b/(n+.2)
            raam(f,u,-uit,.12,.18,.36,r)
            raam(f,u,-uit,.8,.2,.54,r)
            raam(f,u,-uit,1.68,.19,.42,r)
        if j == 0:
            polygon(f,[(-.62,2.3),(.62,2.3),(0.,2.62)],-uit-.09,.16,r)
    rings(q,[rekt(1.62,1.52,2.28),rekt(1.62,1.52,2.33),rekt(.62,.55,3.2),rekt(.56,.5,3.24)],'Leien 2')
    w = 'Lak wit'
    rings(q,[rekt(.48,.48,3.2),rekt(.48,.48,3.5),rekt(.54,.54,3.54),rekt(.54,.54,3.6)],w)
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*.37,t*.37,3.95,.12,.12,.72,w)
    q.block(0.,0.,3.95,.44,.44,.7,'Schaduw')
    for f,b,uit,j in zijden(q,.86,.86):
        rond(f,0.,-uit+.13,3.62,.36,.62,'Raamlicht')
    rings(q,[rekt(.48,.48,4.3),rekt(.54,.54,4.34),rekt(.54,.54,4.4),rekt(.4,.4,4.44)],w)
    lathe(q,0.,0.,[(4.44,.38),(4.56,.4),(4.72,.34),(4.84,.18),(4.88,.14)],'Lood',8,pi/8)
    lathe(q,0.,0.,[(4.88,.13),(5.14,.13)],w,8,pi/8)
    lathe(q,0.,0.,[(5.14,.19),(5.2,.17),(5.34,.06),(5.62,.012)],'Lood',8,pi/8)
    kruis(q,0.,0.,5.62,.24)
    plan.reserve(x,d,3.4*k,3.2*k,draai,fixed=True)


p = city_parts()
_s = STAD.dwars(-6.1)
_x, _d, _a = STAD.bij(_s,-1.75)
helpoort(p,_x,_d,_a+pi,.98)
muur(p,STAD.dwars(-2.5),_s-1.1,-1.55,1.05)
muur(p,_s+1.1,STAD.dwars(-10.3),-1.55,1.05,torens=((STAD.dwars(-10.3),.5,1.9),))
_x, _d, _a = STAD.bij(STAD.dwars(14.6),-1.75)
augustijnen(p,_x,_d,_a+pi,1.05)
dominicanen(p,17.2,13.6,radians(28.),1.)
stadhuis(p,21.6,17.8,.06,1.)
p.draw('Helpoort en stadsmuur',0,0,0)
plan.reserve(*STAD.bij(STAD.dwars(-2.),-3.4)[:2],3.2,3.4,STAD.bij(STAD.dwars(-2.),0.)[2],fixed=True)     # open ground before the choir


def zetten(x, d, a, w, l, rij, ruim):
    """Remember a house where the ground is free."""
    o = STAD.nabij(x,d)[0]
    if d > GRENS-.8 or o > -1.9 or not zicht(x,d,1.8) or not plan.fits(x,d,w-.02+ruim,l+.06+ruim,a):
        return False
    if x < -7. or (x < 1.6 and rij < 1 and d < 14.):    # the park beyond the town wall, and the ground before the choir
        return False
    plan.reserve(x,d,w-.02,l+.06,a,fixed=True)
    n = bouw.choice((3,3,4)) if rij == 0 else bouw.choice((3,3,2,4))
    if -4. < x < 6.6 and rij < 2:                       # low roofs before the basilica
        n = 2
    huizen.append((rij,x,d,a,w,l,n))
    return True


for rij in range(9):
    s, aantal, o = 0., 0, 2.72+2.5*rij
    while s < STAD.lang-.4:
        w = bouw.choice((1.3,1.5,1.7,1.9,2.2))
        x, d, a = STAD.bij(s+w/2,-o)
        l = bouw.uniform(1.75,2.)
        if not zetten(x,d,a+pi+bouw.uniform(-.03,.03),w,l,rij,0.):
            s += .3
            continue
        aantal += 1
        s += w+(.5 if aantal%5 == 0 else .02)
for o in np.arange(3.,20.,.5):                      # smaller houses in what is left over
    for s in np.arange(.5,STAD.lang-.4,.5):
        x, d, a = STAD.bij(float(s),-float(o))
        for w,l in ((1.8,1.6),(1.3,1.45)):
            if zetten(x,d,a+pi,w,l,3,.22):
                break
for rij in range(9):
    p = city_parts()
    for r,x,d,a,w,l,n in huizen:
        if r == rij:
            soort = bouw.choice(('kruis','schuif','schuif'))
            steen = bouw.choice(BAKSTEEN+('Mergel',)) if soort == 'kruis' else bouw.choice(PLEISTER+BAKSTEEN)
            vorm = bouw.choice(('zadel','top','zadel','schild')) if soort == 'kruis' else bouw.choice(('mansarde','mansarde','mansarde','zadel','schild'))
            huis(p,x,d,float(grond(x,d)),a,w,l,n,steen,vorm,soort,0 if r == 0 else max(1,n-2),r == 0 and bouw.random() < .7,1,steil=bouw.uniform(.92,1.1),zij=1 if x < 9. else -1,
                 luiken=bouw.choice(LUIK) if soort == 'schuif' and bouw.random() < .3 else None)
    if p.vs:
        p.draw(f'Stokstraatkwartier • rij {rij+1}',0,0,0)

# --- Plants -----------------------------------------------------------------------------------------------------------
groei, op = Random(1632), xyz(0,0,1)-xyz(0,0,0)
blad = Batch([foliage('Blad '+h,h) for h in ('33522b','4c7636','6d9240','90b252','b0c65f','45672f','6b9345','92b155','bfca69','4f6d3c','74955a','9bb272','bbca8a','8f9d3e','b3b04c','5a7d3a')])
bloei = Batch([foliage('Bloem '+h,h) for h in ('47743c','d23b36','f0a3b6','fcf4e8','c9457f','f4c24f','ee8a45','8e2036','7d56a4')])
hout = city_parts()
LINDE, PLATAAN, KASTANJE, POPULIER, WILG, MARETAK = (1,2,3,4), (5,6,7,8), (0,1,2,3), (9,10,11,12), (10,11,12,4), (15,13,14,14)
ROOD, ROZE, WIT, PAARS, GEEL, ORANJE, WIJN, LILA = range(1,9)


def tros(p, r, h, toon, n, groot=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+groei.uniform(-.4,.4), groei.uniform(-.85,1.)
        uit, dwars = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+uit*r*sqrt(1-.8*u*u)+op*h*u
        b = p.lerp(e,1.08-groot)
        m, t = b.lerp(e,.52)+op*.1*h*groot, dwars*r*groot*groei.uniform(.2,.33)
        blad.face([b,m-t,e,m+t],groei.choice(toon[1:] if u > .15 else toon[:2]))
        for _ in range(3):
            q = p.lerp(e,groei.uniform(.35,1.05))
            s = q+(uit*.3+dwars*groei.choice((-.42,.42))+op*groei.uniform(-.3,.24))*r*groot
            w = (s-q).cross(op).normalized()*r*groot*groei.uniform(.1,.17)
            m = q.lerp(s,.6)+op*.05*r*groot
            blad.face([q,m-w,s,m+w],groei.choice(toon[1:] if u > -.1 else toon[:2]))


def hart(x, d, z, r, h, toon):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    ringen = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (groei.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(ringen,ringen[1:]):
        for i in range(9):
            blad.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],toon)
    blad.face(ringen[-1],toon)
    blad.face(ringen[0][::-1],toon)


def boom(x, d, z, h, toon=LINDE, breed=1., takken=22, n=7, groot=.9, stam=.3, schors='Schors'):
    """A broadleaf tree. stam is the share of its height without leaves."""
    span = TreeSpan(x,d,z,blad,hout)
    hout.tube((x,d,z-.12),(x,d,z+.44*h),.03*h,schors,.018*h,7)
    hart(x,d,z+h*(stam+.95)/2,.19*h*breed,.225*h*(1.2-stam)/.86,toon[0])
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+groei.uniform(-.2,.2)
        w = breed*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stam+(.86-stam)*t)
        if j%3 == 0:
            hout.tube((x,d,z+.36*h),c,.011*h,schors,.004*h,4)
        k = h*groei.uniform(.16,.2)*(18/takken)**.36
        tros(xyz(*c),k*breed,k,toon,n,groot)
    span.finish()


def plataan(x, d, z, h, breed=1., kruin=.4, bossen=24, dicht=9):
    """A large plane tree near the viewer: a mottled trunk, open limbs, and a broad crown of many overlapping heads."""
    span = TreeSpan(x,d,z,blad,hout)
    vork, a0 = (x+.02*h,d,z+.9*kruin*h), groei.uniform(0.,tau)
    hout.tube((x,d,z-.1),(x+.012*h,d,z+.45*kruin*h),.034*h,'Plataanschors',.026*h,9)
    hout.tube((x+.012*h,d,z+.45*kruin*h),vork,.026*h,'Plataanschors',.022*h,9)
    for j in range(bossen):
        t, a = (j+.5)/bossen, a0+2.4*j+groei.uniform(-.2,.2)
        w = breed*h*.34*sqrt(max(0.,1-(1.5*t-.45)**2))*(groei.uniform(.84,1.08) if j%4 else .36)
        c = x+w*cos(a), d+w*sin(a), z+h*(kruin+.06+(.84-kruin)*t+groei.uniform(-.02,.02))
        if j%3 == 0:
            m = tuple((u+v)/2+(.05*h if i == 2 else 0.) for i,(u,v) in enumerate(zip(vork,c)))
            hout.tube(vork,m,.013*h,'Plataanschors',.009*h,5)
            hout.tube(m,c,.009*h,'Plataanschors',.003*h,5)
        r = h*groei.uniform(.115,.145)*breed
        if j%4 == 0:                                # shade near the trunk
            hart(*c,.8*r,.6*r,PLATAAN[0])
        for i in range(dicht):                      # twigs with light leaves all round, most of them outside and on top
            b, k = a+pi*(i/dicht-.5)*(1.9 if i%3 else .9)*(-1)**i, groei.uniform(.55,.95)
            o = r*sqrt(max(0.,1-(k*.8)**2)) if i%3 == 0 else r*.86
            e = r*k*(1. if i%3 == 0 else groei.uniform(-.5,.55))
            tros(xyz(c[0]+o*cos(b),c[1]+o*sin(b),c[2]+e),.58*r,.48*r,PLATAAN,6,.84)
    span.finish()


def populier(x, d, z, h, maretak=0, breed=1.):
    """A tall open poplar. maretak hangs balls of mistletoe in it."""
    span = TreeSpan(x,d,z,blad,hout)
    hout.tube((x,d,z-.1),(x,d,z+.86*h),.02*h,'Schors',.005*h,6)
    for j in range(20):
        t, a = (j+.5)/20, 2.4*j+groei.uniform(-.2,.2)
        w = breed*h*.13*sin(pi*(.16+.76*t))*(1. if j%3 else .3)
        c = x+w*cos(a), d+w*sin(a), z+h*(.2+.76*t)
        if j%2 == 0:
            hout.tube((x,d,c[2]-.14*h),c,.006*h,'Schors',.002*h,3)
        k = h*groei.uniform(.075,.1)*(1.1-.35*t)
        tros(xyz(*c),k*1.1*breed,k*1.35,POPULIER,9,.92)
        if j%3 == 0:
            hart(x+.5*w*cos(a),d+.5*w*sin(a),c[2],.6*k,.9*k,POPULIER[0])
    for i in range(maretak):
        a, t = groei.uniform(0.,tau), groei.uniform(.4,.86)
        w = h*.13*groei.uniform(.7,1.)
        hart(x+w*cos(a),d+w*sin(a),z+t*h,.034*h,.034*h,MARETAK[0])
        tros(xyz(x+w*cos(a),d+w*sin(a),z+t*h),.044*h,.044*h,MARETAK,6,.8)
    span.finish()


def treurwilg(x, d, z, h, breed=1., n=52):
    """A willow at the water: several round heads from which thin twigs hang almost to the ground."""
    span = TreeSpan(x,d,z,blad,hout)
    hout.tube((x,d,z-.12),(x+.02*h,d,z+.36*h),.045*h,'Schors',.034*h,6)
    draai = groei.uniform(0.,tau)
    koppen = [(0.,0.,1.)]+[(draai+tau*i/5+groei.uniform(-.25,.25),groei.uniform(.2,.27),groei.uniform(.74,.92)) for i in range(5)]
    for w,o,k in koppen:
        cx, cd, R = x+o*h*breed*cos(w), d+o*h*breed*sin(w), h*groei.uniform(.17,.21)*breed
        hout.tube((x+.02*h,d,z+.34*h),(cx,cd,z+(k-.16)*h),.026*h,'Schors',.01*h,5)
        hart(cx,cd,z+(k-.24)*h,.86*R,.22*h,WILG[0])
        for j in range(n):
            a, t = 2.4*j+groei.uniform(-.2,.2), (j+.5)/n
            r = R*sqrt(t)*groei.uniform(.9,1.12)
            uit, dwars = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            boven = z+h*(k-.13*t*t)*groei.uniform(.96,1.02)
            lang = max(.1*h,(boven-z-h*groei.uniform(.1,.36)) if t > .5 and (not o or cos(a-w) > -.2) and o else h*groei.uniform(.16,.34))
            p, b = xyz(cx,cd,boven)+uit*r, h*groei.uniform(.016,.03)
            rij = [(p+uit*s*h-op*e*lang,m*b) for e,s,m in ((0.,-.05,.5),(.25,.02,1.),(.65,.045,.8),(1.,.04,.12))]
            licht = groei.random()
            for i,((q,m),(s,l)) in enumerate(zip(rij,rij[1:])):
                blad.face([q-dwars*m,q+dwars*m,s+dwars*l,s-dwars*l],WILG[max(0,min(3,(3,2,1)[i]-(licht < .35)+(licht > .86)))])
    span.finish()


def bloem(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = groei.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(bloei.fs)//2%7))
    bloei.face([q-s*1.1-op*.014,q-t*.8,q+s*1.1+op*.014,q+t*.8],0)      # tilted, so that neighbours never share a plane
    q = q+op*groei.uniform(.03,.06)
    bloei.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+op*.02,q-s*.5+t*.62+op*.02],m)


def struik(x, d, z, r, toon=None, n=6, bloemen=None):
    toon = toon or groei.choice((LINDE,KASTANJE,PLATAAN))
    span = TreeSpan(x,d,z,blad,hout)
    hart(x,d,z+.4*r,.72*r,.5*r,toon[0])
    for j in range(9):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/9)
        tros(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*groei.uniform(.7,1.)),.44*r,.38*r,toon,n,.86)
        if bloemen and j%2 == 0:
            bloem(x+1.15*w*cos(a),d+1.15*w*sin(a),z+r*(1.32-.9*(w/r)**2),groei.choice(bloemen),.12)
    span.finish()


def haag(punten, h=.3, b=.2, toon=LINDE, z=None):
    """A clipped hedge along points (x, d)."""
    for (x,d),(X,D) in zip(punten,punten[1:]):
        l = hypot(X-x,D-d)
        c, s = (X-x)/l, (D-d)/l
        e = lambda u,v,w: xyz(x+c*u-s*v,d+s*u+c*v,float(z(x+c*u,d+s*u)) if z else 0.)+op*w
        n = max(1,round(l/.24))
        for i in range(n):
            a, o = l*i/n, l*(i+1)/n
            t, k = groei.choice(toon[1:3]), h*groei.uniform(.95,1.05)
            blad.face([e(a,-b/2,-.03),e(o,-b/2,-.03),e(o,-b/2,k),e(a,-b/2,k)],toon[1])
            blad.face([e(o,b/2,-.03),e(a,b/2,-.03),e(a,b/2,k),e(o,b/2,k)],toon[0])
            blad.face([e(a,-b/2,k),e(o,-b/2,k),e(o,b/2,k),e(a,b/2,k)],t)
            for _ in range(6):
                q, r = e(groei.uniform(a,o),groei.uniform(-b/2,b/2),k-.02), groei.uniform(0.,tau)
                f = xyz(cos(r),sin(r),0)*.055
                blad.face([q-f,q+f,q+op*.07],groei.choice(toon[1:]))
        blad.face([e(0,b/2,-.03),e(0,-b/2,-.03),e(0,-b/2,h),e(0,b/2,h)],toon[0])
        blad.face([e(l,-b/2,-.03),e(l,b/2,-.03),e(l,b/2,h),e(l,-b/2,h)],toon[1])


def geplant(wat):
    """Hand over what has been planted so far."""
    if blad.fs:
        blad.flush('Crown clusters • '+wat)['breeze'] = .32
    if bloei.fs:
        bloei.flush('Terrace flowers • '+wat)['breeze'] = .2
    if hout.vs:
        hout.draw('Bark • '+wat,0,0,0)
        hout.__init__()


# --- Upstream: the High Bridge, the park and the new quarter with the museum -------------------------------------------
group('14  •  Hoge Brug en Céramique')
STADIN = lambda x, o: STAD.bij(STAD.dwars(x),-o)    # a place in the town, o metres behind the quay
WYCKIN = lambda x, o: WYCK.bij(WYCK.dwars(x),o)     # and one on the east bank


def hogebrug(p):
    """The High Bridge for walkers and bicycles: a thin deck that hangs from one flat white arch, with stairs at both ends."""
    a, b = WYCKIN(-15.4,.9)[:2], STADIN(-7.5,.95)[:2]
    L, koers = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    q = Deel(p,*a,0.,koers)
    vloer = lambda u: 1.02+.36*(1-(2*u/L-1)**2)
    us, c, m = np.linspace(0.,L,25), .33, 'Boogwit'
    for u,w in zip(us,us[1:]):
        z, y = vloer(u), vloer(w)
        q.face([(u,-c,z),(w,-c,y),(w,c,y),(u,c,z)],'Lood')
        q.face([(u,-c-.04,z-.09),(w,-c-.04,y-.09),(w,-c,y+.02),(u,-c,z+.02)],m)
        q.face([(w,c+.04,y-.09),(u,c+.04,z-.09),(u,c,z+.02),(w,c,y+.02)],m)
        q.face([(u,c+.04,z-.09),(w,c+.04,y-.09),(w,-c-.04,y-.09),(u,-c-.04,z-.09)],m)
    for s in (-1,1):
        buis(q,[(float(u),s*(c-.01),vloer(u)+.24) for u in us],.013,'Staal',4)
        for u in np.linspace(.1,L-.1,34):
            q.vertical(float(u),s*(c-.01),vloer(u),vloer(u)+.24,.008,'Staal',n=3)
    e, f = .75, L-.75
    boog = lambda t: (e+(f-e)*t,0.,vloer(e+(f-e)*t)-.06+1.62*(1-(2*t-1)**2))
    ts = np.linspace(0.,1.,25)
    for t,r in zip(ts,ts[1:]):
        q.tube(boog(t),boog(r),.085-.03*abs(2*t-1),m,.085-.03*abs(2*r-1),8)
    for t in np.linspace(.1,.9,15):
        u, _, z = boog(float(t))
        for s in (-1,1):
            q.tube((u,0.,z),(u,s*(c-.02),vloer(u)),.0085,m,n=3)
    for u,k in ((0.,-1),(L,1)):                     # the ends: slanting legs, a lift and a flight of stairs along the quay
        x, d, _ = q.plek(u,0.)
        grd = float(grond(x,d)) if k > 0 else 0.
        for s in (-1,1):
            q.tube((u-k*.75,s*.1,vloer(u-k*.75)-.06),(u-k*.1,s*.26,grd-.06),.05,m,.035,6)
        q.block(u+k*.26,0.,(vloer(u)-.03+grd)/2,.42,.62,vloer(u)-.03-grd,'Beton')
        for i in range(9):
            q.block(u-k*.02,k*(.42+.17*i),(vloer(u)-.02-.105*i+grd)/2,.42,.172,max(.02,vloer(u)-.02-.105*i-grd),'Kademuur')
    return q


def woonblok(p, x, d, draai, w, l, n, muur, g=.46, z=0., lift=True):
    """A plain block of flats of the nineties: large windows, balconies on the river and a flat roof with a terrace."""
    q, h = Deel(p,x,d,z,draai), n*g+.1
    rings(q,[rekt(w/2,l/2,-.6),rekt(w/2,l/2,h+.12),rekt(w/2-.07,l/2-.07,h+.12),rekt(w/2-.07,l/2-.07,h)],muur,caps=False)
    q.face(rekt(w/2-.07,l/2-.07,h),'Grind')
    rings(q,[rekt(w/2+.02,l/2+.02,h+.1),rekt(w/2+.02,l/2+.02,h+.14),rekt(w/2-.08,l/2-.08,h+.14)],'Zink licht',caps=False)
    for f,b,uit,k in zijden(q,w,l):
        m = max(2,round(b/.52))
        for j in range(n):
            for i in range(m):
                u, y = (i-(m-1)/2)*b/m, j*g+.1
                vlak(f,u-.19,u+.19,y+.02,y+.33,-uit-.008,'Kozijn')
                vlak(f,u-.17,u+.17,y+.04,y+.31,-uit-.016,'Etalage' if j == 0 and k%2 == 0 else worp.choice(RUITEN))
                vlak(f,u-.04,u-.022,y+.04,y+.31,-uit-.022,'Kozijn')
            if j and k in (0,3):                    # balconies
                for i in range(0,m,2):
                    u = (i-(m-1)/2)*b/m
                    f.block(u,-uit-.13,j*g+.09,.48,.26,.035,'Beton')
                    f.block(u,-uit-.25,j*g+.2,.48,.012,.17,'cool')
    if lift:
        q.block(-.2*w,.1*l,h+.22,.7,.8,.44,muur)
        q.block(-.2*w,.1*l,h+.45,.78,.88,.04,'Zink licht')


def kunstmuseum(p, x, d, draai):
    """The art museum: long wings of brick with rows of small windows, and by the river a tall dome of zinc like a thimble."""
    q, m, r = Deel(p,x,d,0.,draai), 'Baksteen licht', 'Hardsteen licht'
    lathe(q,0.,0.,[(-.6,1.34),(1.52,1.34)],m,32,caps=False)
    for z in (.1,.78,1.44):
        lathe(q,0.,0.,[(z-.05,1.342),(z-.02,1.4),(z+.04,1.4),(z+.06,1.342)],r,32,caps=False)
    lathe(q,0.,0.,[(1.5,1.36),(1.56,1.46),(1.62,1.46),(1.62,1.05)],r,32,caps=False)
    for i in range(16):
        f = Deel(q,0.,0.,0.,tau*i/16)
        for z,h in ((.24,.42),(.94,.38)):
            vlak(f,-.1,.1,z,z+h,-1.352,r)
            vlak(f,-.075,.075,z+.025,z+h-.025,-1.36,worp.choice(RUITEN))
        f.vertical(0.,-1.42,1.62,1.8,.012,'Staal',n=4)
        a, b = Deel(q,0.,0.,0.,tau*i/16), tau/16
        a.tube((0.,-1.42,1.8),(1.42*sin(b),-1.42*cos(b),1.8),.011,'Staal',n=4)
    vorm = [(1.6,1.12),(2.1,1.12),(2.62,1.07),(3.08,.97),(3.46,.82),(3.78,.62),(4.,.4),(4.12,.2),(4.16,.03)]
    lathe(q,0.,0.,vorm,'Zinkplaat',32)
    for i in range(16):                             # standing seams and a belt of windows
        a = tau*(i+.5)/16
        for (z,b),(y,c) in zip(vorm[:-2],vorm[1:-1]):
            q.tube((b*cos(a),b*sin(a),z),(c*cos(a),c*sin(a),y),.018,'Zink licht',n=3)
        f = Deel(q,0.,0.,0.,tau*i/16)
        vlak(f,-.12,.12,1.76,2.04,-1.124,'Zink licht')
        vlak(f,-.095,.095,1.785,2.015,-1.132,'Raamlicht' if i%3 == 0 else 'smoke')
    lathe(q,0.,0.,[(4.06,.26),(4.2,.26),(4.23,.33),(4.28,.33),(4.42,.03)],'Zink licht',12)
    for u,v,w,l,h in ((-5.2,1.7,8.4,2.5,1.9),(-3.2,.2,3.8,1.2,1.3)):
        b = Deel(q,u,v)
        rings(b,[rekt(w/2,l/2,-.6),rekt(w/2,l/2,h)],m,caps=False)
        for z in (.1,.7*h):
            rings(b,[rekt(w/2+.005,l/2+.005,z),rekt(w/2+.03,l/2+.03,z+.01),rekt(w/2+.03,l/2+.03,z+.06),rekt(w/2+.005,l/2+.005,z+.07)],r,caps=False)
        rings(b,[rekt(w/2+.06,l/2+.06,h-.05),rekt(w/2+.06,l/2+.06,h+.05)],'Zink licht')
        for f,c,uit,k in zijden(b,w,l):
            for i in range(int(c/.42)):
                for z in np.arange(.32,h-.4,.5):
                    e = (i-(int(c/.42)-1)/2)*.42
                    vlak(f,e-.09,e+.09,float(z),float(z)+.2,-uit-.012,r)
                    vlak(f,e-.07,e+.07,float(z)+.02,float(z)+.18,-uit-.02,worp.choice(RUITEN))
        for i in range(int(w/.9)):                  # rooflights
            e = (i-(int(w/.9)-1)/2)*.9
            b.block(e,0.,h+.14,.5,.7*l,.2,'Zink licht')
            b.block(e,0.,h+.25,.44,.66*l,.03,'cool')


p = city_parts()
hoog = hogebrug(p)
p.draw('Hoge Brug',0,0,0)
p = city_parts()
kunstmuseum(p,-18.7,13.8,.12)
p.draw('Kunstmuseum',0,0,0)
p = city_parts()
for x,d,a,w,l,n,m in ((-17.1,-3.6,.12,2.7,3.2,4,'Baksteen licht'),(-20.4,-3.9,.12,2.7,3.4,3,'Pleister wit'),(-18.,1.5,.16,2.6,3.6,5,'Pleister wit'),(-21.2,1.2,.16,2.6,3.6,4,'Baksteen bruin'),(-19.3,7.,.2,2.6,3.6,4,'Baksteen licht'),(-22.6,6.8,.2,2.6,3.4,5,'Pleister crème')):
    woonblok(p,x,d,a,w,l,n,m)
p.draw('Céramique',0,0,0)

# The town park outside the wall: lawns, limes, and tall poplars with mistletoe
parkgrond = lambda x,d: grond(x,d)+.05
terrein('Bank',np.arange(-24.,-5.5,.4),np.arange(12.,26.1,.4),parkgrond,lambda x,d: (STAD.nabij(x,d)[0] < -1.5)&(x < -7.3-.12*(d-14.))&(d < GRENS+.3),'Gras',zoom=[(STAD,-1.7,-1)])
_n, _park = 0, Plots()
for _ in range(900):
    x, d = groei.uniform(-16.,-7.8), groei.uniform(15.,25.2)
    if _n < 26 and STAD.nabij(x,d)[0] < -2.1 and x < -8.-.12*(d-14.) and plan.fits(x,d,.8,.8,0.) and _park.fits(x,d,.9,.9,0.):
        _park.reserve(x,d,.9,.9,0.,fixed=True)
        _n += 1
        z = float(parkgrond(x,d))
        if _n%5 == 0:
            populier(x,d,z,groei.uniform(2.5,3.1),4)
        else:
            boom(x,d,z,groei.uniform(1.25,1.75),groei.choice((LINDE,KASTANJE,PLATAAN,LINDE)),1.12)
for s in np.arange(STAD.dwars(-7.6),STAD.dwars(-15.),1.55):         # limes along the river
    x, d, _ = STAD.bij(float(s),-1.05)
    boom(x,d,float(grond(x,d)),1.25+groei.uniform(-.1,.15),LINDE,1.05,18,7)
for s in np.arange(WYCK.dwars(-13.),WYCK.dwars(-21.),1.7):          # and the green bank in front of the new quarter
    x, d, _ = WYCK.bij(float(s),1.5+.5*(round(s)%2))
    if abs(hypot(x+16.,d-5.)) > 1.3:
        boom(x,d,0.,groei.uniform(1.3,1.8),groei.choice((PLATAAN,LINDE)),1.1,18,7)
geplant('Stadspark')

# --- The far town and the hills ---------------------------------------------------------------------------------------
stad = bd.City('Biesland en Villapark',1206,near=26.,start=GRENS,far=96.,top=HORIZON,level=float(grond(0.,26.)),turn=.28,shrink=.42,cell=(8.6,7.),storey=.44,pitch=.34,street=.4,haze=(.05,.46),paint=62.)
for u,top,h,turn,kw in ((-16.6,.443,3.4,.7,dict(wall='stone',roof='slate',cap='slate')),(-7.2,.4385,3.6,-.5,dict(wall='brick',roof='slate',cap='slate')),(-11.9,.434,3.4,.5,dict(wall='cream',roof='slate',cap='slate',head='needle')),(19.6,.437,3.4,-.6,dict(wall='brick',roof='slate',cap='slate',spires=2)),(16.9,.432,3.4,.4,dict(wall='stone',roof='slate',cap='slate'))):
    stad.put(bd.church(h,**kw),*stad.spot(u,top),turn,sink=.04)
soort = lambda x,d: bouw.choice(('old','quarter','old')) if d < 40. else bouw.choice(('villas','quarter','villas','park')) if d < 64. else bouw.choice(('villas','field','copse','village','field'))
stad.fill(soort,where=lambda x,d: STAD.nabij(x,d)[0] < -2.4 and d > GRENS,roofs=('66717d','737c86','5a6573','8d5747','9d6853','a4604a'),walls=('efe2c6','e6d2ae','f1ebde','d7b293','c98f70','ded4c0'),trees=('4c6a3a','6b8a44','3e5c35','87a052'),
          old=('gable','gabled'),fit=True,lamps=5,leafy=1.25)
group('15  •  Heuvelland')
bd.hills('Ardennen',[(-40,1.7),(-30,2.05),(-24,1.85),(-17,2.15),(-10,1.95),(-4,2.2),(1,2.02),(6,2.12),(11,1.9),(16,2.12),(21,1.92),(27,2.1),(40,1.8)],d=214.,foot=HORIZON-.002,haze=.66,sky=.28,seed=4,detail=.6)
kempen = bd.hills('Haspengouw',[(-40,1.3),(-26,1.2),(-14,1.4),(-4,1.2),(3,1.42),(9,1.62),(15,1.55),(21,1.68),(28,1.5),(40,1.3)],d=184.,foot=HORIZON-.001,haze=.44,sky=.16,seed=5,detail=.6,woods=('56704f','8a9c5e'))
berg = bd.hills('Sint-Pietersberg',[(-40,1.5),(-30,1.8),(-25,2.1),(-21,2.3),(-17,2.45),(-13.5,2.4),(-10,2.52),(-7.4,2.5),(-5.7,2.4),(-4.5,1.95),(-3.2,1.2),(-1.2,.62),(3,.5),(6,.66),(10,.85),(15,.78),(21,.62),(30,.7),(40,.6)],d=128.,foot=HORIZON,haze=.2,sky=.06,seed=6,detail=.9,
                woods=('4c6b42','839a55'),lights=20)


def fort():
    """The brick fort on the northern end of the hill: a low five-sided work with a pale cordon, sunk into grass, and a flag."""
    b, m, r = city_parts(), 'a4604a', 'e0d2b4'
    p5 = lambda k, z, l=1.: [(k*2.2*x,k*1.35*y*l,z) for x,y in ((-1.,-.25),(-.52,-.86),(.1,-1.12),(.74,-.8),(1.06,-.1),(.5,.9),(-.55,.9))]
    rings(b,[p5(1.5,-.75),p5(1.2,-.12),p5(1.04,.03)],'7f9a50',caps=False)
    rings(b,[p5(1.,-.3),p5(.98,.5)],m,caps=False)
    rings(b,[p5(.99,.48),p5(1.025,.52),p5(1.025,.58),p5(.99,.6)],r)
    rings(b,[p5(.94,.6),p5(.8,.74)],'8aa557')
    b.block(-.25,.25,.86,1.5,.6,.36,m)
    rings(b,[rekt(.8,.35,1.03,-.25,.25),rekt(.6,.03,1.3,-.25,.25)],'6b6f78')
    for i in range(4):
        b.block(-.8+.37*i,-.06,.88,.12,.03,.17,'4d3a36')
    for i in range(6):
        b.block(-1.7+.62*i,-1.22+.34*abs(i-2.3)/2.3,.24,.13,.3,.13,'4d3a36')
    b.vertical(.95,.2,.6,1.85,.025,'f0ece2',n=4)
    for j,t in enumerate(('b23a33','f4f1e8','2f5590')):
        b.block(1.24,.2,1.78-.11*j,.54,.03,.11,t)
    return b


def groeve():
    """The pale faces of the marl quarry, in two steps, with bushes along their edges."""
    b, r = city_parts(), Random(17)
    for u0,u1,t0,t1,ver in ((-20.4,-12.7,.05,.31,1.2),(-19.2,-13.6,.35,.52,2.),(-12.5,-11.5,.18,.4,1.2)):
        n = round((u1-u0)/.17)
        rand = []
        for i in range(n+1):
            s = i/n
            u, k = u0+(u1-u0)*s, sin(pi*min(1.,max(0.,s)))**.4
            a = berg.slope(u,t0+.55*(t1-t0)*(1-k)+.012*sin(5.1*u)+.008*sin(13.*u))
            c = berg.slope(u,t1-.3*(t1-t0)*(1-k)+.01*sin(7.*u))
            rand.append([(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t-ver-.25*sin(2.6*u),a[2]+(c[2]-a[2])*t+.05*(1-t)) for t in (0.,.3,.38,.7,.78,1.)])
        for e,f in zip(rand,rand[1:]):              # strata, with thin darker bands of flint between them
            v = r.randrange(3)
            for j in range(5):
                b.face([e[j+1],f[j+1],f[j],e[j]],('b09a68','aa9462','b69f6c')[v] if j in (1,3) else ('dcc690','d2ba80','e2cd9a')[v])
        a, c = rand[0][0], rand[-1][0]
    for i in range(46):
        u, t = r.uniform(-20.8,-11.2), r.choice((.03,.34,.56))+r.uniform(-.015,.015)
        x, d, z = berg.slope(u,t)
        h = r.uniform(.14,.3)
        lathe(b,x,d-2.1,[(z-.14,.5*h),(z+.2*h,.7*h),(z+.6*h,.6*h),(z+.95*h,.2*h)],('4c6b42','5d7f48','6c8a50')[i%3],8,r.random())
    return b


def wijngaard():
    """Plots of vines on the slope below the fort, in rows that run downhill."""
    b = city_parts()
    for u0,u1,t0,t1,k in ((-9.8,-8.3,.52,.95,.2),(-8.1,-6.5,.44,.95,-.24),(-6.3,-5.2,.42,.9,.14)):
        n = 2*round((u1-u0)/.13)
        hoek = [berg.slope(u0,t0),berg.slope(u1,t0),berg.slope(u0+k,t1),berg.slope(u1+k,t1)]
        weg = lambda e, t: tuple((1-t)*((1-e)*a+e*b)+t*((1-e)*c+e*d) for a,b,c,d in zip(*hoek))
        for i in range(n):
            f = [weg(i/n,1.),weg((i+1)/n,1.),weg((i+1)/n,0.),weg(i/n,0.)]
            b.face([(x,d-3.,z+.04) for x,d,z in f],('6f8c45','7a964b','688442')[(i//2)%3] if i%2 else 'a3ae62')
    return b


def kasteel():
    """A small castle of marl with two corner towers and a terrace."""
    b = city_parts()
    b.block(0,0,.34,1.7,.6,.68,'f0e2c0')
    b.block(0,-.7,-.02,3.,.5,.32,'dccba2')
    rings(b,[rekt(.92,.36,.68),rekt(.6,.03,1.06)],'5f6b78')
    for s in (-1,1):
        b.block(s*.95,-.1,.45,.44,.7,.92,'f4e8cc')
        rings(b,[rekt(.27,.4,.9,s*.95,-.1),rekt(.02,.02,1.42,s*.95,-.1)],'5f6b78')
        for z in (.2,.55):
            b.block(s*.95,-.46,z,.14,.03,.2,'4a4038')
    for i in range(5):
        for z in (.16,.48):
            b.block(-.56+.28*i,-.31,z,.11,.03,.19,'4a4038' if (i+int(z*3))%3 else 'e9b36a')
    return b


bd.put(groeve(),'Groeve',0,0,0,haze=.17,paint=True)
bd.put(wijngaard(),'Wijngaard',0,0,0,haze=.17,paint=True)
x, d, z = berg.crest(-7.3)
bd.put(fort(),'Fort Sint Pieter',x,d-1.2,z+.02,-.04,haze=.14,paint=True,flood=.1)
x, d, z = berg.slope(-9.75,.34)
bd.put(kasteel(),'Kasteel',x,d-1.5,z-.04,.12,haze=.14,paint=True,flood=.12)
for i,(u,h) in enumerate(((15.7,2.5),(17.1,2.6),(18.5,2.5),(19.9,2.6))):
    x, d, z = kempen.crest(u)
    bd.put(bd.turbine(h,angle=.4+1.3*i),f'Windmolen {i+1}',x,d+.4,z-.12,haze=.4,paint=True)

# --- People and small things ------------------------------------------------------------------------------------------
leven, VAART = Random(1992), []                     # everyday life, and the boats under way with their wakes
maat = lambda d: .35+.43*float(zacht((-d-4.)/50.))  # the height of a grown-up: larger towards the viewer


def mens(q, u, v, z, h, doet='staat', draai=None, doek=None, broek=None, hoed=None, fijn=True):
    """A person h tall who looks along -v of q, or along draai. doet: staat, loopt, zit (z is the seat), speelt, zwaait or roeit."""
    f = Deel(q,u,v,z,leven.uniform(0.,tau) if draai is None else draai,h)
    doek, broek, haar = doek or leven.choice(KLEREN), broek or leven.choice(BROEK), leven.choice(HAAR)
    huid = leven.choice(('Huid','Huid','Huid','Huid donker'))
    zit, n = doet in ('zit','roeit'), 6 if fijn else 5
    o = -.42 if zit else 0.
    if zit:
        for s in (-1,1):
            f.tube((s*.055,.02,.05),(s*.075,-.25,.06),.062,broek,.05,n)
            f.tube((s*.075,-.25,.07),(s*.075,-.27,-.22),.046,broek,.036,n)
    else:
        for s in (-1,1):
            k = .1 if doet == 'loopt' else .02
            f.tube((s*.05,s*k,0.),(s*.045,0.,.47),.043,broek,.062,n)
    voor = -.1 if doet == 'roeit' else 0.
    if fijn:
        rings(f,[[(x*r,y*.68*r+voor*max(0.,(w-.44)/.4),w+o) for x,y in ((cos(tau*i/8+pi/8),sin(tau*i/8+pi/8)) for i in range(8))] for w,r in ((.42,.1),(.5,.108),(.6,.098),(.76,.132),(.82,.09))],doek)
    else:
        f.vertical(0.,voor/2,.42+o,.8+o,.1,doek,.125,n=6)
    f.vertical(0.,voor,.8+o,.88+o,.042,huid,n=5)
    lathe(f,0.,voor,[(.855+o,.045),(.89+o,.07),(.94+o,.076),(.985+o,.052)],huid,7 if fijn else 6)
    if hoed:
        lathe(f,0.,voor,[(.95+o,.15 if hoed == 'Stro' else .11),(.963+o,.15 if hoed == 'Stro' else .11),(.97+o,.078),(1.04+o,.07),(1.05+o,.03)],hoed,9)
    else:
        lathe(f,0.,voor+.012,[(.91+o,.079),(.965+o,.08),(1.+o,.05),(1.012+o,.012)],haar,7 if fijn else 6)
    if not fijn and doet in ('staat','zit'):
        return f
    for s in (-1,1):
        a, b, c = (s*.13,voor,.78+o), (s*.165,voor+.01,.62+o), (s*.13,voor-.07,.49+o)
        if doet == 'speelt':
            b, c = (s*.17,-.09,.66+o), (s*.05,-.2,.8+o)
        elif doet == 'roeit':
            b, c = (s*.12,voor-.17,.7+o), (s*.09,voor-.33,.66+o)
        elif doet == 'zwaait' and s > 0:
            b, c = (.23,-.02,.9+o), (.27,-.04,1.08+o)
        elif zit:
            b, c = (s*.16,-.05,.62+o), (s*.09,-.2,.56+o)
        f.tube(a,b,.036,doek,.03,n)
        f.tube(b,c,.028,huid,.024,n)
    return f


def stoel(q, u, v, draai, h, m='Hout licht'):
    """A cafe chair for people h tall."""
    f = Deel(q,u,v,0.,draai,h)
    f.block(0.,0.,.25,.26,.25,.03,m)
    for s in (-1,1):
        f.tube((s*.115,-.11,0.),(s*.115,-.11,.24),.012,m,n=3)
        f.tube((s*.115,.12,0.),(s*.115,.15,.5),.012,m,n=3)
    f.block(0.,.145,.43,.23,.02,.1,m)


def tafel(p, x, d, z, draai, gasten, h, kleed='Doek wit'):
    """A table with a cloth that hangs down, glasses and plates on it, and people round it."""
    q = Deel(p,x,d,z,draai)
    a = .27*h
    q.vertical(0.,0.,0.,.4*h,.03*h,'IJzer',n=5)
    rings(q,[rekt(1.12*a,1.12*a,.3*h),rekt(1.02*a,1.02*a,.415*h),rekt(a,a,.425*h)],kleed)
    n = 4 if gasten > 2 else 2
    for i in range(n):
        k = i*tau/n
        u, v = .5*h*sin(k), .5*h*cos(k)
        stoel(q,u,v,-k,h)
        if i < gasten:
            mens(q,.44*h*sin(k),.44*h*cos(k),.265*h,h,'zit',-k)
        q.vertical(.62*a*sin(k),.62*a*cos(k),.425*h,.436*h,.052*h,'Lak wit',n=8)
        q.vertical(.5*a*sin(k)+.075*h*cos(k),.5*a*cos(k)-.075*h*sin(k),.425*h,.485*h,.013*h,leven.choice(('Doek wijnrood','Doek geel','cool')),.018*h,n=5)
    q.vertical(0.,0.,.425*h,.47*h,.022*h,'Lampje',.018*h,n=6)


def parasol(p, x, d, z, m, r, h, n=8, draai=0.):
    """A restaurant parasol of one colour with a hanging edge."""
    p.tube((x,d,z),(x,d,z+1.03*h),.02*h,'Hout',n=6)
    p.vertical(x,d,z,z+.05*h,.17*h,'Beton',n=8)
    rand = lambda k,w: [(x+r*k*cos(tau*(i+.5)/n+draai),d+r*k*sin(tau*(i+.5)/n+draai),z+w) for i in range(n)]
    a, b, c = rand(1.,.78*h), rand(1.,.7*h), rand(.42,.93*h)
    top = (x,d,z+1.01*h)
    for i in range(n):
        j = (i+1)%n
        p.face([a[i],a[j],c[j],c[i]],m)
        p.face([c[i],c[j],top],m)
        p.face([b[i],b[j],a[j],a[i]],m)
        p.face([b[j],b[i],(a[i][0],a[i][1],a[i][2]-.012),(a[j][0],a[j][1],a[j][2]-.012)],m)
        p.face([(a[j][0],a[j][1],a[j][2]-.012),(a[i][0],a[i][1],a[i][2]-.012),(x,d,z+.985*h)],m)
        p.tube((x,d,z+.98*h),(a[i][0],a[i][1],a[i][2]-.02),.006*h,'Hout',n=3)
    p.vertical(x,d,z+1.*h,z+1.05*h,.018*h,'Goud',n=6)


def bank(p, x, d, z, draai, gasten=0, h=.4, m='Hout licht'):
    """A park bench that looks along -v of its own axes."""
    q = Deel(p,x,d,z,draai,h/.4)
    for u in (-.3,.3):
        q.block(u,0,.08,.045,.2,.17,'IJzer')
        q.block(u,.12,.24,.04,.035,.3,'IJzer')
    for i in range(3):
        q.block(0,.07-.075*i,.18,.8,.058,.025,m)
    for i in range(2):
        q.block(0,.13,.27+.08*i,.8,.025,.058,m)
    for i in range(gasten):
        mens(q,(i-(gasten-1)/2)*.3,-.01,.195,.4,'zit',0.)


def fiets(p, x, d, z, a, m, rijder=None, k=1., krat=False):
    """A bicycle, with someone on it or on its stand."""
    q = Deel(p,x,d,z,a,k)
    for u in (-.17,.17):
        buis(q,[(u+.115*cos(tau*i/9),0,.125+.115*sin(tau*i/9)) for i in range(10)],.012,'Rubber',3)
    for f,t in (((-.17,.125),(-.05,.27)),((-.05,.12),(-.05,.3)),((-.05,.12),(.12,.29)),((.17,.125),(.11,.33)),((-.05,.27),(.12,.29)),((-.17,.125),(-.05,.12))):
        q.tube((f[0],0,f[1]),(t[0],0,t[1]),.011,m,n=4)
    q.tube((.1,-.075,.34),(.1,.075,.34),.011,'IJzer',n=4)
    q.block(-.06,0,.31,.1,.05,.025,'Donker')
    if krat:
        q.block(.19,0,.32,.12,.14,.09,'Hout licht')
    if rijder:
        q.tube((-.06,0,.32),(.0,0,.5),.052,rijder,.06,6)
        q.vertical(.02,0,.5,.6,.032,'Huid',.036,n=6)
        q.vertical(.018,0,.575,.625,.042,leven.choice(HAAR),.026,n=6)
        for s in (-1,1):
            q.tube((-.05,s*.03,.32),(.03,s*.035,.22),.026,'39506a',n=4)
            q.tube((.03,s*.035,.22),(-.04+s*.03,s*.035,.09),.02,'39506a',n=4)
            q.tube((.0,s*.05,.48),(.1,s*.065,.35),.016,rijder,n=4)


def kuip(p, x, d, z, r, bloemen, h=1., m='Terracotta'):
    """A tub of flowers."""
    lathe(p,x,d,[(z,.68*r),(z+.85*r*h,.92*r),(z+.86*r*h,1.02*r),(z+r*h,1.02*r)],m,10)
    for i in range(4):
        a = tau*i/4+groei.random()
        tros(xyz(x+.4*r*cos(a),d+.4*r*sin(a),z+r*h),.6*r,.55*r,LINDE,5,.9)
    for i in range(15):
        a, k = 2.4*i, r*1.02*sqrt((i+.5)/15)
        bloem(x+k*cos(a),d+k*sin(a),z+r*h+.62*r*(1.1-(k/r)**2*.7),groei.choice(bloemen),.24*r)


def snoer(p, a, b, zak, n=16):
    """A string of bulbs between two points."""
    plek = lambda t: tuple(e+(f-e)*t-(zak*4*t*(1-t) if i == 2 else 0.) for i,(e,f) in enumerate(zip(a,b)))
    buis(p,[plek(i/12) for i in range(13)],.006,'IJzer',3)
    for i in range(n):
        x, d, z = plek((i+.5)/n)
        lathe(p,x,d,[(z-.075,.014),(z-.05,.03),(z-.022,.022),(z,.01)],'Lampje',6)


# --- Boats ------------------------------------------------------------------------------------------------------------
def romp(q, L, W, bord, kleur, streep, m='Teak', hek=.72, diep=.05, onder='Donker', scherp=2.3):
    """A hull with its bow towards +u and the waterline at w = 0. bord is the height of the rail aft, amidships and at the bow."""
    breed = lambda t: max(0.,1-((t+.1)/.61)**scherp)**.8 if t > -.1 else 1-(1-hek)*((-.1-t)/.4)**2
    hoogte = lambda t: bord[1]+(bord[2]-bord[1])*max(0.,t/.5)**2+(bord[0]-bord[1])*max(0.,(-.1-t)/.4)**2
    span = []
    for t in (-.5,-.47,-.4,-.3,-.2,-.1,0.,.1,.18,.26,.33,.39,.44,.48,.505):
        b, h = max(.012,breed(t))*W/2, hoogte(t)
        span.append([(t*L*g,b*k,w) for g,k,w in ((.93,.7,-.14),(.965,.9,.035),(.985,.98,.62*h),(1.,1.03,.62*h+.045),(1.,1.,h))])
    for s in (-1,1):
        for a,b in zip(span,span[1:]):
            for j,toon in enumerate((onder,kleur,streep,kleur)):
                f = [(a[j][0],s*a[j][1],a[j][2]),(b[j][0],s*b[j][1],b[j][2]),(b[j+1][0],s*b[j+1][1],b[j+1][2]),(a[j+1][0],s*a[j+1][1],a[j+1][2])]
                q.face(f if s < 0 else f[::-1],toon)
    a = span[0]
    for j,toon in enumerate((onder,kleur,streep,kleur)):
        q.face([(a[j][0],a[j][1],a[j][2]),(a[j][0],-a[j][1],a[j][2]),(a[j+1][0],-a[j+1][1],a[j+1][2]),(a[j+1][0],a[j+1][1],a[j+1][2])],toon)
    for a,b in zip(span,span[1:]):
        q.face([(a[4][0],-a[4][1]*.96,a[4][2]-diep),(b[4][0],-b[4][1]*.96,b[4][2]-diep),(b[4][0],b[4][1]*.96,b[4][2]-diep),(a[4][0],a[4][1]*.96,a[4][2]-diep)],m)
        for s in (-1,1):                            # the inside of the rail and its cap
            e, f, g, h = (a[4][0],s*a[4][1],a[4][2]), (b[4][0],s*b[4][1],b[4][2]), (b[4][0],s*b[4][1]*.96,b[4][2]-diep), (a[4][0],s*a[4][1]*.96,a[4][2]-diep)
            q.face([e,f,g,h] if s < 0 else [h,g,f,e],kleur)
    return (lambda t: breed(t)*W/2), hoogte


def vaart(x, d, a, L, W, kracht):
    """A boat under way: its wake follows the bow."""
    VAART.append((x+L/2*cos(a),d+L/2*sin(a),a,L,W/2,kracht))


def ruit(q, a, b, w0, w1, t0, t1, m, uit=.01, schuin=0.):
    """A panel on the upright wall that runs from a to b, seen from its right-hand side. schuin leans its top inwards."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n = (b[1]-a[1])/l, -(b[0]-a[0])/l
    e = lambda t,w,o: (a[0]+(b[0]-a[0])*t+n[0]*o,a[1]+(b[1]-a[1])*t+n[1]*o,w)
    q.face([e(t0,w0,uit),e(t1,w0,uit),e(t1,w1,uit-schuin),e(t0,w1,uit-schuin)],m)


def reling(q, breed, hoogte, L, t0, t1, h, n, m='Staal', beide=(-1,1)):
    """Stanchions and two rails along the edge of the deck."""
    ts = [t0+(t1-t0)*i/n for i in range(n+1)]
    for s in beide:
        for k in (.55,1.):
            buis(q,[(t*L,s*.93*breed(t),hoogte(t)+k*h) for t in ts],.009,m,4)
        for t in ts:
            q.vertical(t*L,s*.93*breed(t),hoogte(t)-.02,hoogte(t)+h,.009,m,n=4)


def vlag(q, u, v, w, breed, wat, draai=0.):
    """The Dutch flag at the stern."""
    q.vertical(u,v,w-.62*breed*2,w+.03,.014,'Lak wit',n=5)
    x, d, z = q.plek(u,v,w)
    tricolour('Vlag • '+wat,x,d,z,breed,('b8322a','f6f3ea','2b4f8c'),q.draai+draai)


def boei(q, u, v, w, draai=0., r=.13):
    """A red and white lifebuoy on a wall."""
    f = Deel(q,u,v,w,draai)
    for i in range(12):
        a, b = tau*i/12, tau*(i+1)/12
        f.tube((r*cos(a),-.02,r*sin(a)),(r*cos(b),-.02,r*sin(b)),.032,'Lak rood' if i%3 == 0 else 'Lak wit',n=5)


def salonboot(p, x, d, a, L=6.4, W=1.85):
    """The old wooden motor cruiser: mahogany hull, teak deck, a low cabin in front, a saloon with large windows and a couple on the open deck aft."""
    vaart(x,d,a,L,W,.85)
    q, h = Deel(p,x,d,PEIL,a), maat(d)+.13
    breed, hoogte = romp(q,L,W,(.72,.6,1.02),'Mahonie','Lak crème','Teak',hek=.8,diep=.07)
    for s in (-1,1):                                # the varnished rail
        buis(q,[(t*L,s*breed(t),hoogte(t)+.012) for t in np.linspace(-.5,.5,18)],.028,'Mahonie donker',5)
    # cabin
    b0, b1, u0, u1 = .37*W, .2*W, -.01*L, .3*L
    vorm = lambda k,w,o=0.: [(u0-o,-b0*k,w),(u1-.18*L,-(b0*.86)*k,w),(u1-.03*L,-b1*k,w),(u1+o,-.35*b1*k,w),(u1+o,.35*b1*k,w),(u1-.03*L,b1*k,w),(u1-.18*L,b0*.86*k,w),(u0-o,b0*k,w)]
    rings(q,[vorm(1.,.45),vorm(1.,1.04)],'Mahonie',caps=False)
    rings(q,[vorm(1.05,1.03,.02),vorm(1.05,1.08,.02),vorm(.8,1.15,-.05)],'Lak crème')
    rand = vorm(1.,0.)
    for i,j,n in ((0,1,2),(1,2,2)):                 # oblong windows with bright frames, on both sides
        for k in range(n):
            t0, t1 = (k+.16)/n, (k+.84)/n
            for A,B in ((rand[i],rand[j]),(rand[7-j],rand[7-i])):
                ruit(q,A[:2],B[:2],.74,.98,t0-.03,t1+.03,'Messing',.008)
                ruit(q,A[:2],B[:2],.76,.96,t0,t1,'Saloon',.015)
    for u in (.09*L,.2*L):
        q.block(u,0.,1.16,.42,.5,.07,'Teak')
        q.block(u,0.,1.2,.34,.4,.03,'Saloon')
    # saloon
    b2, v0, v1 = .39*W, -.27*L, .015*L
    doos = lambda k,w,o=0.: [(v0-o,-b2*k,w),(v1-.1+o,-b2*k,w),(v1+o,-.78*b2*k,w),(v1+o,.78*b2*k,w),(v1-.1+o,b2*k,w),(v0-o,b2*k,w)]
    rings(q,[doos(1.,.42),doos(1.,.93)],'Mahonie',caps=False)
    rings(q,[doos(.985,.93,-.01),doos(.95,1.38,-.04)],'Saloon',caps=False)
    rand = doos(1.,0.)
    for i,j,n in ((0,1,4),(1,2,1),(2,3,3),(3,4,1),(4,5,4),(5,0,3)):
        A, B = rand[i][:2], rand[j][:2]
        for k in range(n+1):                        # posts between the panes
            t = k/n
            e = min(.96,max(.04,t))
            ruit(q,A,B,.92,1.39,e-.05/n,e+.05/n,'Mahonie donker',.014,.032)
        ruit(q,A,B,.9,.96,0.,1.,'Mahonie donker',.02)
    rings(q,[doos(1.1,1.37,.12),doos(1.12,1.41,.14),doos(1.1,1.46,.12),doos(.7,1.53,-.2)],'Lak crème')
    buis(q,[(v0-.13,-1.115*b2,1.415),(v1-.02,-1.115*b2,1.415)],.018,'Mahonie donker',4)
    boei(q,-.1*L,-1.01*b2,.76)
    q.block(-.17*L,0.,1.56,.5,.42,.08,'Teak')       # on the roof: a rack, a horn, the mast with its lamp
    q.vertical(-.03*L,0.,1.5,2.63,.022,'Mahonie',.014,n=6)
    q.tube((-.03*L,0.,1.95),(-.03*L,0.,2.02),.035,'Lampje',n=6)
    q.tube((-.03*L,-.26,2.12),(-.03*L,.26,2.12),.01,'Mahonie',n=4)
    q.tube((-.005*L,.2,1.56),(.03*L,.2,1.56),.02,'Messing',.05,8)
    # A dressed ship. Both stays finish at the masthead, clear of the saloon.
    for u,z,n in ((-.505*L,1.6,8),(.43*L,1.22,8)):
        top = (-.03*L,0.,2.61)
        if u>0:                                     # the aft stay uses the flagstaff
            q.vertical(u,0.,hoogte(u/L)-.04,z,.016,'Messing',n=5)
        snoer(q,top,(u,0.,z),.135,n)
        for j in range(n):
            t = (j+.5)/n
            w = (u-top[0])*.32/n
            x, y = top[0]*(1-t)+u*t, top[2]*(1-t)+z*t-.54*t*(1-t)
            dy = (z-top[2]+.54*(2*t-1))*.32/n
            q.face([(x-w,0.,y-dy),(x-.09,.043,y-.25),(x+w,0.,y+dy)][::1 if u>0 else -1],
                   ('Doek rood','Doek wit','Doek blauw','Doek geel')[j%4])
    lampen.append((q.plek(.05*L,-.24,2.01),4.,'ffc67d'))
    # the open deck aft
    q.block(-.445*L,0.,.8,.34,.62*W,.18,'Mahonie')
    q.block(-.445*L,0.,.91,.32,.6*W,.05,'Doek crème')
    q.block(-.478*L,0.,1.02,.07,.6*W,.22,'Doek crème')
    q.vertical(-.36*L,.12,.6,.93,.02,'Messing',n=6)
    q.vertical(-.36*L,.12,.93,.95,.17,'Teak',n=10)
    for u,v in ((-.355,.08),(-.37,.17)):
        q.vertical(u*L,v,.95,1.03,.014,'cool',.02,n=5)
    mens(q,-.445*L,-.24*W,.93,h,'zit',pi/2,'Doek rood','f1e6d2',hoed='Stro')
    mens(q,-.34*L,-.27*W,.6,h,'zwaait',-.25,'3f6a8f','f1e6d2')
    mens(q,-.02*L,.12*W,.72,h,'staat',pi/2,'Lak wit','293445',hoed='Lak wit')
    reling(q,breed,hoogte,L,.29,.485,.27,7)
    q.block(.4*L,0.,1.0,.2,.14,.1,'IJzer')
    for t,s in ((-.32,-1),(-.12,-1),(.1,-1),(.27,-1)):          # fenders
        q.vertical(t*L,s*(breed(t)+.045),.2,.46,.05,'Lak wit',.05,n=7)
    vlag(q,-.505*L,0.,1.62,.62,'Salonboot',pi+.25)
    lampen.append((q.plek(-.14*L,0.,1.2),9.))


def rondvaartboot(p, x, d, a, L=7., W=1.75):
    """The excursion boat: a flat white hull, a long saloon under a glass roof, and people on the open deck aft."""
    vaart(x,d,a,L,W,.8)
    q, h = Deel(p,x,d,PEIL,a), maat(d)+.03
    breed, hoogte = romp(q,L,W,(.52,.46,.72),'Lak wit','Lak blauw','Teak',hek=.88,diep=.06)
    vorm = lambda k,w: [(u*L,k*v*W,w) for u,v in ((-.28,-.42),(.24,-.42),(.33,-.32),(.375,-.12),(.375,.12),(.33,.32),(.24,.42),(-.28,.42))]
    rings(q,[vorm(1.,.36),vorm(1.,.58)],'Lak wit',caps=False)
    rings(q,[vorm(.995,.58),vorm(.95,1.)],'Saloon',caps=False)
    rings(q,[vorm(.98,.99),vorm(1.,1.02),vorm(.98,1.06)],'Lak wit')
    rings(q,[vorm(.9,1.06),vorm(.82,1.17),vorm(.5,1.25)],'cool')
    rand = vorm(1.,0.)
    for i in range(18):                             # posts and glazing bars
        u = (-.275+.0297*i)*L
        for s in (-1,1):
            q.tube((u,s*.421*W,.58),(u,s*.402*W,1.),.015,'Lak wit',n=4)
            q.tube((u,s*.38*W,1.07),(u,s*.345*W,1.18),.012,'Lak wit',n=3)
            q.tube((u,s*.345*W,1.18),(u,s*.05*W,1.262),.012,'Lak wit',n=3)
    for i,j in ((2,3),(3,4),(4,5)):
        for t in (.02,.98):
            ruit(q,rand[i][:2],rand[j][:2],.58,1.,t-.03,t+.03,'Lak wit',.012,.03)
    for s in (-1,1):
        buis(q,[(-.28*L,s*.05*W,1.262),(.33*L,s*.05*W,1.262)],.014,'Lak wit',4)
        for i in range(10):                         # guests at the windows
            if leven.random() < .8:
                q.vertical((-.25+.053*i)*L,s*.3*W,.56,.76,.075,leven.choice(KLEREN),.09,n=6)
                q.vertical((-.25+.053*i)*L,s*.3*W,.78,.9,.05,'Huid',.055,n=6)
    for i in range(3):                              # benches on the deck aft
        u = (-.33-.05*i)*L
        q.block(u,0.,.58,.12,.74*W,.05,'Teak')
        for j in range(4):
            if (i+j)%3:
                mens(q,u,(j-1.5)*.18*W,.61,h,'zit',pi/2 if i else -pi/2,fijn=False)
    reling(q,breed,hoogte,L,-.49,-.3,.3,5)
    reling(q,breed,hoogte,L,.38,.49,.25,4)
    q.vertical(.3*L,0.,1.2,1.75,.016,'Lak wit',n=5)
    q.vertical(.3*L,0.,1.75,1.83,.035,'Lampje',n=6)
    boei(q,-.29*L,-.33*W,.78,-pi/2,.1)
    vlag(q,-.505*L,0.,1.25,.52,'Rondvaartboot',pi-.2)
    lampen.append((q.plek(-.1*L,0.,.85),8.))
    lampen.append((q.plek(.22*L,0.,.85),8.))


def zandschip(p, x, d, a, L=7.8, W=1.7):
    """A loaded cargo barge: low in the water, heaps of sand in the hold, the wheelhouse and a small car aft."""
    vaart(x,d,a,L,W,.7)
    q, h = Deel(p,x,d,PEIL,a), maat(d)
    breed, hoogte = romp(q,L,W,(.42,.26,.66),'Lak zwart','Lak wit','Brugstaal',hek=.9,diep=.05,scherp=4.)
    u0, u1, b = -.26*L, .36*L, .4*W
    rings(q,[rekt((u1-u0)/2,b,.16,(u0+u1)/2),rekt((u1-u0)/2,b,.44,(u0+u1)/2),rekt((u1-u0)/2-.05,b-.05,.44,(u0+u1)/2),rekt((u1-u0)/2-.05,b-.05,.3,(u0+u1)/2)],'Lak groen',caps=False)
    n, m = 40, 10                                   # the cargo is one rolling heap with three crests
    zand = lambda s,t: .33+(.46+.13*sin(9.4*s+.8)+.05*sin(23.*s))*max(0.,sin(pi*s))**.45*max(0.,1-abs(2*t-1)**1.7)
    net = [[((u0+.05)+(u1-u0-.1)*i/n,-(b-.05)+2*(b-.05)*j/m,zand(i/n,j/m)+.012*sin(5.*i+3.*j)) for j in range(m+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(m):
            q.face([net[i][j],net[i+1][j],net[i+1][j+1],net[i][j+1]],'Zand' if (i*3+j*5)%7 else 'Zand donker')
    for i in range(9):
        for s in (-1,1):
            q.block(u0+(u1-u0)*(i+.5)/9,s*(b+.03),.3,.05,.06,.26,'Lak groen')
    c = -.37*L                                      # the house aft, the wheelhouse on it
    q.block(c,0.,.55,.18*L,.66*W,.42,'Lak wit')
    q.block(c,0.,.79,.195*L,.72*W,.06,'Lak blauw')
    for s in (-1,1):
        for i in range(4):
            vlak(Deel(q,0.,0.,0.,0. if s < 0 else pi),*sorted((-s*(c-.07*L+.047*L*i-.08),-s*(c-.07*L+.047*L*i+.08))),.48,.66,-.33*W-.012,'Raamlicht' if i%2 else 'smoke')
    q.block(c+.055*L,0.,.94,.09*L,.5*W,.26,'Lak wit')
    rings(q,[rekt(.045*L,.25*W,1.07,c+.055*L),rekt(.042*L,.24*W,1.34,c+.055*L)],'Saloon',caps=False)
    for su in (-1,1):
        for sv in (-1,0,1):
            q.block(c+.055*L+su*.044*L,sv*.24*W,1.2,.04,.04,.28,'Lak wit')
    q.block(c+.055*L,0.,1.36,.11*L,.6*W,.05,'Lak wit')
    q.vertical(c+.055*L,0.,1.38,1.86,.016,'Lak wit',n=5)
    q.block(c+.055*L,0.,1.72,.03,.42,.05,'Lak wit')
    q.vertical(c+.055*L,0.,1.86,1.93,.034,'Lampje',n=6)
    q.block(.41*L,0.,.6,.18,.4,.12,'IJzer')
    q.vertical(.47*L,0.,.6,1.05,.014,'Lak wit',n=5)
    mens(q,.425*L,-.2*W,.52,h,'staat',.4,'e2ad55',fijn=False)
    mens(q,c+.055*L,0.,.86,h*.95,'staat',pi/2,'3f6a8f',fijn=False)
    reling(q,breed,hoogte,L,.38,.49,.22,4)
    vlag(q,-.505*L,0.,1.12,.5,'Zandschip',pi+.3)
    x, d, z = q.plek(-.435*L,.0,.82)
    saloon('Auto op het schip',x,d,z+.0-tyre_offset(.78),.78,a+pi/2,'c9402f')
    lampen.append((q.plek(c+.02*L,-.5*W,.9),7.))


def roeivier(p, x, d, a, L=4.5):
    """A coxed four under way."""
    vaart(x,d,a,L,.3,.34)
    q, h = Deel(p,x,d,PEIL,a), maat(d)
    span = [(-.5,.012,.1),(-.36,.085,.1),(-.15,.135,.11),(.12,.135,.11),(.36,.08,.1),(.5,.012,.1)]
    for (t,b,z),(s,c,y) in zip(span,span[1:]):
        for k in (-1,1):
            f = [(t*L,k*b*.7,-.05),(s*L,k*c*.7,-.05),(s*L,k*c,y),(t*L,k*b,z)]
            q.face(f if k < 0 else f[::-1],'Lak crème')
        q.face([(t*L,-b,z),(s*L,-c,y),(s*L,c,y),(t*L,b,z)],'Lak rood' if abs(t+s) > .5 else 'Hout')
    for i in range(4):                              # rowers look aft, their blades alternate
        u, k = (.2-.135*i)*L, (-1)**i
        mens(q,u,0.,.13,h,'roeit',-pi/2,('f4f1e8','c93a34')[0],'22252a')
        e, f = (u-.2,-.1*k,.36), (u-.05,k*.34,.24)
        q.tube(e,f,.013,'Hout licht',n=4)
        q.tube(f,(u+.28,k*1.42,.02),.013,'Hout licht',n=4)
        q.block(u+.3,k*1.53,.02,.11,.3,.014,'Lak rood')
        q.tube((u-.06,k*.1,.1),(u-.05,k*.34,.22),.009,'Staal',n=3)
    mens(q,-.375*L,0.,.12,h*.92,'zit',pi/2,'Doek geel','22252a',hoed='Lak rood')


def kano(p, x, d, a, m, gasten=2, L=1.9):
    """An open canoe."""
    vaart(x,d,a,L,.42,.3)
    q, h = Deel(p,x,d,PEIL,a), maat(d)
    span = [(-.5,.01,.3),(-.42,.09,.22),(-.22,.19,.17),(0.,.22,.16),(.22,.19,.17),(.42,.09,.22),(.5,.01,.3)]
    for (t,b,z),(s,c,y) in zip(span,span[1:]):
        for k in (-1,1):
            f = [(t*L,k*b*.6,-.07),(s*L,k*c*.6,-.07),(s*L,k*c,y),(t*L,k*b,z)]
            q.face(f if k < 0 else f[::-1],m)
            f = [(t*L,k*b*.93,z-.01),(s*L,k*c*.93,y-.01),(s*L,k*c*.5,.04),(t*L,k*b*.5,.04)]
            q.face(f if k < 0 else f[::-1],'Hout licht')
        q.face([(t*L,-b*.5,.04),(s*L,-c*.5,.04),(s*L,c*.5,.04),(t*L,b*.5,.04)],'Hout licht')
    for i in range(gasten):
        u, k = (-.26+.5*i)*L, (-1)**i
        mens(q,u,0.,.15,h,'roeit',pi/2,None,None,hoed='Stro' if i else None)
        q.tube((u+.12,-.12*k,.5),(u+.2,k*.34,-.03),.012,'Hout',n=4)
        q.block(u+.2,k*.35,-.01,.09,.03,.17,'Hout')


def sloep(p, x, d, a, m, L=2.3, gasten=0, zeil=None, varend=False):
    """An open launch with a rubbing strake of rope. zeil is the colour of its cover."""
    if varend:
        vaart(x,d,a,L,.8,.6)
    q, h = Deel(p,x,d,PEIL,a), maat(d)
    romp(q,L,.82,(.32,.27,.4),m,'Lak crème','Teak',.74,.17)
    if zeil:
        for s in (-1,1):
            q.face([(-.45*L,0.,.52),(.28*L,0.,.5),(.28*L,s*.33,.3),(-.45*L,s*.33,.34)][::-s],zeil)
        q.face([(-.45*L,-.33,.34),(-.45*L,.33,.34),(-.45*L,0.,.52)][::-1],zeil)
        q.face([(.28*L,-.33,.3),(.28*L,.33,.3),(.28*L,0.,.5)],zeil)
    else:
        for u in (-.34,-.05,.2):
            q.block(u*L,0.,.2,.17,.62,.035,'Teak')
        q.block(-.18*L,0.,.24,.22,.18,.22,'Mahonie')
        for i in range(gasten):
            mens(q,(-.34,-.05,.2,-.34)[i]*L,(-.17,.14,-.12,.17)[i],.22,h,'zit',(-pi/2,pi/2)[i%2])


def zwaan(p, x, d, a, k=1.):
    q = Deel(p,x,d,PEIL,a,k)
    for u0,u1,r0,r1,z0,z1 in ((-.17,-.08,.015,.07,.12,.07),(-.08,.05,.07,.085,.07,.06),(.05,.14,.085,.03,.06,.07)):
        q.tube((u0,0,z0),(u1,0,z1),r0,'Zwaan',r1,8)
    for s in (-1,1):                                # folded wings
        q.tube((-.17,s*.02,.14),(.02,s*.06,.1),.02,'Zwaan',.05,6)
    buis(q,[(.1,0,.07),(.165,0,.14),(.145,0,.23),(.17,0,.285),(.205,0,.28)],.019,'Zwaan',6)
    q.tube((.2,0,.28),(.255,0,.26),.014,'Snavel',.004,5)
    q.block(.205,0.,.288,.022,.04,.012,'Donker')


def eend(p, x, d, a, k=1., man=True):
    q = Deel(p,x,d,PEIL,a,k)
    q.tube((-.09,0,.05),(0.,0,.035),.012,'8d7b66',.042,6)
    q.tube((0.,0,.035),(.07,0,.04),.042,'8d7b66' if not man else 'b7b3aa',.022,6)
    q.tube((.055,0,.05),(.075,0,.1),.018,'2f6650' if man else '8d7b66',.026,6)
    q.tube((.08,0,.105),(.12,0,.095),.012,'Snavel',.008,4)


def woonboot(p, x, d, a, L=6., W=1.75):
    """The moored houseboat: an old barge with a long timber cabin, pots of flowers on its roof, a bench and washing."""
    q, h = Deel(p,x,d,PEIL,a), maat(d)
    breed, hoogte = romp(q,L,W,(.55,.48,.76),'Lak groen','Lak crème','Teak',hek=.86,diep=.06,scherp=3.4)
    u0, u1, b = -.3*L, .24*L, .37*W
    c, l = (u0+u1)/2, (u1-u0)/2
    rings(q,[rekt(l,b,.4,c),rekt(l,b,1.1,c)],'Mahonie',caps=False)
    rings(q,[rekt(l+.09,b+.09,1.07,c),rekt(l+.1,b+.1,1.12,c),rekt(l+.08,b+.08,1.17,c),rekt(l-.1,.1,1.24,c)],'Lak crème')
    for f,w,uit,k in zijden(Deel(q,c,0.),2*l,2*b):
        n = 5 if k%2 == 0 else 2
        for i in range(n):
            e = (i-(n-1)/2)*w/n
            vlak(f,e-.2,e+.2,.62,1.,-uit-.01,'Kozijn')
            vlak(f,e-.17,e+.17,.65,.97,-uit-.018,'Raamlicht')
            vlak(f,e-.012,e+.016,.65,.97,-uit-.026,'Kozijn')
            f.block(e,-uit-.06,.58,.44,.11,.08,'Terracotta')
            for j in range(5):
                x_, d_, z_ = f.plek(e-.17+.085*j,-uit-.06,.66)
                bloem(x_,d_,z_,groei.choice((ROOD,ROZE,PAARS,WIT)),.06)
    q.vertical(.12*L,-.12,1.2,1.62,.05,'IJzer',n=7)
    q.vertical(.12*L,-.12,1.62,1.68,.08,'IJzer',.02,n=7)
    for u,v,r,bl in ((-.25,.3,.13,(ROOD,ORANJE)),(-.21,-.3,.12,(ROZE,WIT)),(-.12,.34,.12,(PAARS,LILA)),(-.05,-.32,.14,(ROOD,GEEL)),(.03,.3,.12,(WIT,ROZE)),(.19,.28,.13,(GEEL,ORANJE)),(.2,-.3,.12,(ROOD,ROZE))):
        x_, d_, z_ = q.plek(u*L,v,1.17)
        kuip(p,x_,d_,z_,r,bl,1.2)
    q.block(-.4*L,-.1,.66,.34,.7,.04,'Hout licht')  # a table and two people aft
    q.vertical(-.4*L,-.1,.49,.65,.03,'IJzer',n=5)
    mens(q,-.36*L,.42,.62,h,'zit',-.3,'Doek geel')
    mens(q,-.45*L,-.5,.62,h,'zit',pi+.4,'5e7f63')
    q.vertical(.3*L,0.,.6,1.55,.02,'Hout',n=5)      # the line with washing
    q.vertical(.46*L,0.,.6,1.55,.02,'Hout',n=5)
    q.tube((.3*L,0.,1.5),(.46*L,0.,1.5),.006,'IJzer',n=3)
    for i,(m,e,h_) in enumerate((('Doek wit',.24,.36),('Doek blauw',.1,.2),('Doek wit',.13,.24),('Doek crème',.2,.3))):
        u = (.312+(0.,.047,.072,.1)[i])*L
        vlak(q,u,u+e,1.495-h_,1.495,0.,m)
        vlak(Deel(q,0.,0.,0.,pi),-(u+e),-u,1.495-h_,1.495,-.004,m)
    lampen.append((q.plek(-.05*L,-.55*W,.95),7.))
    return q

# --- Boats on the Meuse -----------------------------------------------------------------------------------------------
group('08  •  Schepen')
p = city_parts()
salonboot(p,1.5,-23.4,radians(-15.))
rondvaartboot(p,7.7,-9.4,radians(171.))
zandschip(p,-5.7,-11.5,radians(-60.))
roeivier(p,5.4,-33.6,radians(161.))
kano(p,-2.8,-32.6,radians(38.),'Lak rood')
kano(p,9.4,-23.6,radians(196.),'Doek geel',2,1.8)
kano(p,14.6,-33.,radians(150.),'Lak groen')
sloep(p,16.6,-19.8,radians(12.),'Lak blauw',2.5,3,varend=True)
sloep(p,-7.4,3.2,radians(-52.),'Lak wit',1.7,2,varend=True)
for x,o,m,k,zeil in ((-10.4,-1.7,'Lak blauw',.1,'Doek crème'),(12.3,-3.,'Lak wit',.04,'Doek blauw'),(14.9,-3.05,'Mahonie',-.04,None),(13.4,-.95,'Lak groen',.03,'Doek crème')):
    a, b, c = WYCKIN(x,o)
    sloep(p,a,b,c+k,m,2.2,0,zeil)
for x,o,m,k,zeil in ((11.2,-.6,'Lak wit',.06,'Doek blauw'),(13.4,-.6,'Mahonie',-.05,None),(17.6,-.6,'Lak blauw',.04,'Doek crème'),(19.8,-.62,'Lak wit',-.06,None),(-3.4,-.6,'Lak groen',.05,'Doek crème')):
    a, b, c = STADIN(x,o)
    sloep(p,a,b,c+k,m,1.6,0,zeil)
for x,d,a,k in ((-3.2,-36.4,.5,1.2),(-2.3,-37.4,2.6,1.25),(-1.5,-36.2,-2.9,1.15),(-4.3,-34.9,1.1,1.1),(-9.2,-14.2,.4,.95),(-8.7,-15.2,-.5,.95),(16.,-26.4,2.9,1.1)):
    zwaan(p,x,d,a,k)
for x,d,a in ((1.7,-40.6,.4),(2.3,-41.2,.9),(1.3,-41.5,.2),(2.8,-40.5,2.8),(-6.1,-28.8,2.2),(-5.6,-29.4,1.7)):
    eend(p,x,d,a,1.25,groei.random() < .5)
a, b, c = WYCKIN(6.1,-1.5)
woonboot(p,a,b,c+pi,5.8)
for x in (3.6,8.6):                                 # its lines to the bollards
    a, b, c = WYCKIN(x,.5)
    e, f, _ = WYCKIN(x+(.9 if x < 6. else -.9),-.75)
    p.tube((a,b,float(wyck(a,b))+.2),(e,f,PEIL+.62),.012,'Stro',n=4)
a, b, c = WYCKIN(13.6,-2.)                          # a floating landing stage with a gangway, right of the houseboat
q = Deel(p,a,b,PEIL,c)
q.block(0.,0.,.1,6.4,1.,.34,'Hout grijs')
for i in range(21):
    q.block(-3.05+.305*i,0.,.285,.27,1.04,.03,'Teak')
for u in (-3.,-1.,1.,3.):
    for v in (-.62,.62):
        q.vertical(u,v,-.6,.95,.06,'Hout grijs',.05,n=7)
        q.vertical(u,v,.95,1.,.07,'Lak wit',.03,n=7)
q.face([(-.42,.4,.32),(.42,.4,.32),(.42,2.1,.6),(-.42,2.1,.6)],'Teak')
q.face([(.42,.4,.28),(-.42,.4,.28),(-.42,2.1,.56),(.42,2.1,.56)],'Hout grijs')
for s in (-1,1):
    q.tube((s*.44,.4,.6),(s*.44,2.1,.9),.018,'Staal',n=4)
    for t in (0.,.5,1.):
        q.tube((s*.44,.4+1.7*t,.3+.28*t),(s*.44,.4+1.7*t,.6+.3*t),.014,'Staal',n=4)
for u,v,wat in ((-2.2,.1,'staat'),(-1.7,-.1,'staat'),(1.5,-.2,'staat'),(2.4,.2,'loopt')):
    mens(q,u,v,.3,maat(-52.),wat)
p.draw('Boten',0,0,0)
geplant('Woonboot')

# --- Life on the bridge and along the quay of the old town -------------------------------------------------------------
group('17  •  Maasboulevard')
LAK = ('b23a33','ece9e2','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')
kop = STAD.nabij(*steg.plek(LANG+.4,0.)[:2])[1]     # where the bridge meets the quay


def groep(p, x, d, z, n, h, doet='staat', ruim=.42):
    """Two or three people together."""
    a = leven.uniform(0.,tau)
    for i in range(n):
        k = (i-(n-1)/2)*ruim*h
        mens(p,x+k*cos(a),d+k*sin(a),z,h*(leven.uniform(.92,1.06) if i < 2 else leven.uniform(.62,.95)),doet if i < 2 else 'loopt',a+leven.uniform(-.5,.5)+(pi if i%2 and doet == 'staat' else 0.),fijn=False)


p = city_parts()
for i,s in enumerate(np.arange(.9,STAD.lang-.6,2.35)):              # lanterns at the edge of the quay
    x, d, a = STAD.bij(float(s),-.45)
    if abs(s-kop) > 1.2 and zicht(x,d,.5) and d < GRENS:
        lantaarn(p,x,d,float(grond(x,d)),1.,20. if i%2 and abs(x) < 21. else 0.)
        if i%3 == 0:
            x, d, a = STAD.bij(float(s)+1.1,-.55)
            bank(p,x,d,float(grond(x,d)),a+pi,(0,2,1)[i//3%3],.34)
for x,o,m,g in ((10.3,1.1,'Doek crème',3),(11.1,1.15,'Doek wijnrood',2),(12.,1.1,'Doek crème',3),(18.8,1.1,'Doek wijnrood',2),(19.7,1.1,'Doek crème',3),(4.4,1.25,'Doek crème',2),(5.3,1.2,'Doek wijnrood',3)):
    a, b, c = STADIN(x,o)
    tafel(p,a,b,float(grond(a,b)),c,g,.34)
    parasol(p,a,b,float(grond(a,b)),m,.4,.62)
for x,o,w in ((-1.9,3.2,20.),(1.9,3.6,20.),(-6.1,.95,16.),(6.6,2.2,0.)):
    a, b, _ = STADIN(x,o)
    lantaarn(p,a,b,float(grond(a,b)),1.05,w)
for x,d,w in ((9.6,20.4,18.),(12.9,18.6,18.),(5.6,13.4,16.),(18.6,11.6,16.),(20.2,14.6,20.)):          # squares and lanes
    lantaarn(p,x,d,float(grond(x,d)),1.05,w)
for s in np.arange(1.,STAD.lang-.6,1.35):
    s = float(s)+leven.uniform(-.5,.5)
    x, d, _ = STAD.bij(s,-leven.uniform(.62,1.3))
    if abs(s-kop) > .9 and zicht(x,d,.4) and d < GRENS-1.:
        groep(p,x,d,float(grond(x,d)),leven.choice((1,2,2,3)),.35)
for x,o,n in ((-2.4,2.4,3),(-1.2,3.4,2),(.2,3.,2),(-3.4,1.1,2),(6.6,2.4,2)):
    a, b, _ = STADIN(x,o)
    groep(p,a,b,float(grond(a,b)),n,.35)
for u in np.arange(-1.6,LANG+.4,.98):               # people on the bridge
    u = float(u)+leven.uniform(-.35,.35)
    v = leven.choice((-1,1))*leven.uniform(.16,.44)
    x, d, _ = steg.plek(u,v)
    groep(p,x,d,baan(u)+.004,leven.choice((1,2,2,3)),.39,'loopt' if leven.random() < .6 else 'staat')
for u,v,k,m,wie in ((3.2,.2,0,'Lak rood','3f6a8f'),(8.7,-.24,1,'Lak blauw','e2ad55'),(12.9,.22,0,'Lak groen','c9503f'),(18.4,-.2,1,'Lak zwart','f1e6d2'),(21.6,.2,0,'Lak rood','5e7f63')):
    x, d, _ = steg.plek(u,v)
    fiets(p,x,d,baan(u)+.004,KOERS+(pi if k else 0.),m,wie,.98)
for t,h in ((.2,.36),(.5,.35),(.8,.35)):            # walkers on the High Bridge
    u = t*hypot(hoog.plek(1.,0.)[0]-hoog.plek(0.,0.)[0],hoog.plek(1.,0.)[1]-hoog.plek(0.,0.)[1])*11.
    x, d, _ = hoog.plek(u,.1)
    mens(p,x,d,1.02+.36*(1-(2*u/11.4-1)**2),h,'loopt',fijn=False)
p.draw('Op de brug en de kade',0,0,0)
for i,s in enumerate(np.arange(1.4,STAD.lang-1.,3.3)):
    x, d, a = STAD.bij(float(s)+leven.uniform(-.8,.8),-1.12)
    if (x > 9.4 or x < -8.8) and not 13.2 < x < 16. and zicht(x,d,.5) and d < GRENS-2. and leven.random() < .75:
        saloon('Auto',x,d,float(grond(x,d))+.03-tyre_offset(.8),.8,a+(pi if i%2 else 0.),leven.choice(LAK))
for x in (9.6,12.6,17.2,18.3,21.,23.2,-8.9):
    a, b, _ = STADIN(x,.85)
    boom(a,b,float(grond(a,b)),1.12+groei.uniform(0.,.16),LINDE,1.05,18,7,1.,.38)
for x,o,h in ((-3.4,3.5,1.5),(-.7,4.2,1.35),(1.3,2.7,1.3),(3.3,2.5,1.2)):                      # on the ground before the choir
    a, b, _ = STADIN(x,o)
    if plan.fits(a,b,.3,.3,0.) or x < 0.:
        boom(a,b,float(grond(a,b)),h,PLATAAN,1.1,20,7,.95)
_n = 0
for _ in range(400):                                # crowns between the roofs
    x, d = groei.uniform(-3.,23.), groei.uniform(10.,24.6)
    if _n < 18 and STAD.nabij(x,d)[0] < -3. and plan.fits(x,d,.62,.62,0.):
        plan.reserve(x,d,1.,1.,0.,fixed=True)
        _n += 1
        boom(x,d,float(grond(x,d)),groei.uniform(1.6,2.1),groei.choice((LINDE,KASTANJE,PLATAAN)),1.1,18,7,.95,.4)
geplant('Binnenstad')

# --- Wyck: the houses behind the near quay ----------------------------------------------------------------------------
group('16  •  Wyck')
p = city_parts()
for rij,o in enumerate((4.9,8.7)):
    s, einde = WYCK.dwars(-7.7), WYCK.dwars(-11.95)
    while s < einde:
        w = bouw.choice((1.9,2.2,2.5))
        x, d, a = WYCK.bij(s+w/2,o)
        if abs(-(x-OOST[0])*sin(KOERS)+(d-OOST[1])*cos(KOERS)) > 2.4:
            soort = bouw.choice(('kruis','schuif','schuif'))
            huis(p,x,d,float(wyck(x,d)),a,w,2.4,3 if rij == 0 else 2,bouw.choice(BAKSTEEN+('Mergel',)) if soort == 'kruis' else bouw.choice(PLEISTER+BAKSTEEN),bouw.choice(('zadel','top')) if soort == 'kruis' else bouw.choice(('mansarde','mansarde','zadel')),soort,
                 0,rij == 0,2,.56,zij=-1,rug=True,luiken=bouw.choice(LUIK) if soort == 'schuif' and bouw.random() < .4 else None)
        s += w+.03
for x,d,a,w,n,m,v in ((-16.4,-6.5,.5,2.1,3,'Pleister crème','mansarde'),(-19.,-7.9,.5,2.2,3,'Baksteen rood','zadel')):      # the street that leads to the bridge
    huis(p,x,d,float(wyck(x,d)),a,w,1.9,n,m,v,'schuif',0,True,1,.5,zij=2)
p.draw('Huizen van Wyck',0,0,0)

# --- The quay in front: terraces under the plane trees ----------------------------------------------------------------
group('07  •  Wycker kade')
vloer = lambda x,d: float(wyck(x,d))
p = city_parts()
for x,d,g,m,a in ((-6.7,-50.4,3,'Doek crème',.4),(-4.1,-51.6,4,'Doek wijnrood',.2),(-7.3,-54.3,2,'Doek wijnrood',.9),(-4.8,-55.5,4,'Doek crème',.5),(-2.3,-56.3,3,'Doek wijnrood',.1),(-6.4,-58.7,3,'Doek crème',.7),(-4.,-59.9,4,'Doek wijnrood',.3),(-1.5,-60.9,3,'Doek crème',.2),
                  (-5.8,-63.1,4,'Doek wijnrood',.5),(-3.3,-64.4,3,'Doek crème',.1),(-.9,-65.6,4,'Doek wijnrood',.6),(5.1,-55.3,4,'Doek wijnrood',.3),(7.4,-56.6,3,'Doek crème',.8),(4.5,-59.6,3,'Doek crème',.5),(6.9,-60.9,4,'Doek wijnrood',.2),(3.4,-63.6,4,'Doek wijnrood',.9),(5.8,-64.9,3,'Doek crème',.4),(8.3,-65.4,3,'Doek wijnrood',.1),
                  (-10.2,-52.4,3,'Doek crème',.6),(-12.4,-49.2,2,'Doek wijnrood',.2),(-10.4,-56.6,3,'Doek wijnrood',.1),(-9.2,-62.2,3,'Doek crème',.5),(-12.,-61.4,2,'Doek wijnrood',.3),(11.6,-61.6,3,'Doek crème',.4),(14.2,-60.2,2,'Doek wijnrood',.7),(15.6,-63.8,3,'Doek crème',.2),(12.7,-65.4,2,'Doek wijnrood',.5),
                  (-11.7,-36.4,2,'Doek crème',.4),(-13.2,-33.,3,'Doek wijnrood',.8),(-13.9,-26.8,2,'Doek crème',.3),(-14.,-23.4,2,'Doek wijnrood',.5)):
    h = maat(d)
    tafel(p,x,d,vloer(x,d),a,g,h)
    parasol(p,x+.06,d+.05,vloer(x,d),m,1.12*h,1.8*h,8,a)
    lathe(p,x+.06,d+.05,[(vloer(x,d)+1.36*h,.05*h),(vloer(x,d)+1.42*h,.09*h),(vloer(x,d)+1.5*h,.05*h)],'Lampje',8)
    if d < -48.:                                    # a second table half under it
        tafel(p,x+1.1*cos(a+.5),d+1.1*sin(a+.5),vloer(x,d),a+.6,2,h)
        if -6. < x < 8.6 and d > -62.:
            lampen.append(((x+.06,d-.35,vloer(x,d)+1.05*h),16.,'ffb770'))


def bak(p, x, d, draai, l, bloemen):
    """A long planter with a clipped hedge and flowers, at the edge of a terrace."""
    q, z = Deel(p,x,d,vloer(x,d),draai), vloer(x,d)
    q.block(0.,0.,.17,l,.3,.3,'Lak groen')
    q.block(0.,0.,.325,l+.04,.34,.03,'Hout')
    a, b = q.plek(-l/2+.05,0.), q.plek(l/2-.05,0.)
    haag([a[:2],b[:2]],.66,.22,LINDE,lambda x,d: z)
    for i in range(round(l/.16)):
        x, d, _ = q.plek(-l/2+.1+.16*i,-.15)
        bloem(x,d,z+.38+groei.uniform(-.03,.04),groei.choice(bloemen),.075)


for x,d,a,l,b in ((-8.6,-51.9,1.2,1.8,(ROOD,WIT)),(-2.6,-53.7,-.35,1.8,(ROZE,WIT)),(-.1,-58.6,1.2,1.8,(ROOD,ORANJE)),(3.1,-57.6,1.15,1.8,(ROZE,PAARS)),(6.,-53.4,-.4,1.8,(WIT,ROOD)),(2.2,-65.2,1.2,1.6,(ROOD,ROZE)),(-8.3,-57.2,1.2,1.8,(ROZE,PAARS)),(9.4,-61.9,1.2,1.8,(WIT,ROZE))):
    bak(p,x,d,a,l,b)


def koperkwintet(p, x, d, h):
    """Five players in straw hats and red waistcoats with trumpets, horn, trombone and tuba, in a half circle."""
    z, m = vloer(x,d), 'Messing'
    for i,wat in enumerate(('trompet','hoorn','tuba','trombone','trompet')):
        t = radians(-64.+32.*i)
        u, v = x+1.25*h*sin(t)*1.25, d+1.05*h*(cos(t)-.6)
        draai = -.55*t+leven.uniform(-.1,.1)
        mens(p,u,v,z,h,'speelt',draai,'Lak wit','293445','Stro')
        f = Deel(p,u,v,z,draai,h)
        rings(f,[rekt(.128,.092,.5),rekt(.14,.1,.76)],'Doek rood',caps=False)
        if wat == 'trompet':
            f.tube((0.,-.08,.905),(.02,-.4,.9),.014,m,n=6)
            f.tube((.02,-.4,.9),(.024,-.5,.9),.016,m,.07,10)
            f.tube((.03,-.16,.86),(.034,-.34,.855),.012,m,n=5)
        elif wat == 'trombone':
            f.tube((0.,-.08,.905),(.03,-.62,.8),.011,m,n=5)
            f.tube((.06,-.62,.8),(.05,-.14,.9),.011,m,n=5)
            f.tube((.03,-.62,.8),(.06,-.62,.8),.011,m,n=5)
            f.tube((.06,-.14,.92),(-.1,-.36,.97),.014,m,n=5)
            f.tube((-.1,-.36,.97),(-.13,-.46,.985),.018,m,.075,10)
        elif wat == 'hoorn':
            buis(f,[(.1+.1*cos(tau*k/10),-.2,.66+.1*sin(tau*k/10)) for k in range(11)],.016,m,5)
            f.tube((.1,-.2,.76),(.0,-.09,.9),.01,m,n=5)
            f.tube((.18,-.2,.62),(.24,-.1,.55),.02,m,.09,10)
        else:
            f.vertical(.1,-.2,.4,.78,.075,m,.085,n=10)
            f.vertical(.1,-.2,.78,1.02,.085,m,.1,n=10)
            f.vertical(.1,-.2,1.02,1.16,.1,m,.2,n=12)
            f.tube((.08,-.2,.84),(0.,-.09,.9),.012,m,n=5)
            buis(f,[(.02+.1*cos(tau*k/10),-.27,.6+.13*sin(tau*k/10)) for k in range(11)],.016,m,5)
        if i in (1,3):                              # music stands
            f.vertical(.02,-.62,0.,.5,.012,'IJzer',n=4)
            f.block(.02,-.62,.55,.26,.03,.16,'IJzer')
    q = Deel(p,x+.1,d-1.5*h,z,.2,h)                 # an open case for coins
    q.block(0.,0.,.03,.5,.2,.06,'Mahonie donker')
    q.block(0.,0.,.064,.44,.15,.012,'Doek rood')
    q.block(0.,.13,.15,.5,.03,.2,'Mahonie donker')


koperkwintet(p,1.3,-54.3,maat(-54.3))
for x in (-10.9,-8.9,-6.6,-3.,1.9,8.4,13.6):        # lanterns, with strings of bulbs from one to the next
    a, b, _ = WYCKIN(x,1.05)
    lantaarn(p,a,b,vloer(a,b),2.1,50.)
masten = [(*WYCKIN(x,1.05)[:2],1.45) for x in (-8.9,-6.6,-3.,1.9,8.4)]
for a,b in zip(masten,masten[1:]):
    snoer(p,(a[0],a[1],vloer(a[0],a[1])+1.98),(b[0],b[1],vloer(b[0],b[1])+1.98),.42,round(2.4*hypot(b[0]-a[0],b[1]-a[1])))
for rij in (((-8.1,-49.),(-1.2,-52.),(-.4,-62.7),(-8.6,-61.),(-8.1,-49.)),((3.7,-52.4),(9.,-54.6),(9.6,-63.6),(1.9,-62.6),(3.7,-52.4))):     # poles with strings of bulbs round both terraces
    for (x,d),(X,D) in zip(rij,rij[1:]):
        p.vertical(x,d,vloer(x,d),vloer(x,d)+2.25,.035,'Hout',.028,n=6)
        l = hypot(X-x,D-d)
        snoer(p,(x,d,vloer(x,d)+2.22),(X,D,vloer(X,D)+2.22),.055*l,round(1.7*l))
        lampen.append((((x+X)/2,(d+D)/2,vloer(x,d)+1.95),70.,'ffc07a'))
for x,o,g in ((-5.2,2.1,2),(.1,2.,1),(3.4,2.,2),(-9.6,2.2,1)):       # benches that look at the river
    a, b, c = WYCKIN(x,o)
    bank(p,a,b,vloer(a,b),c,g,.94*maat(b))
for x,o,n in ((-7.,2.9,2),(-3.7,3.2,2),(-1.2,2.8,1),(2.5,2.9,2),(4.6,2.6,2),(6.7,2.7,1),(-2.,4.6,2)):                      # strollers
    a, b, _ = WYCKIN(x,o)
    groep(p,a,b,vloer(a,b),n,maat(b),'loopt',.55)
for x,o,k,m,wie in ((-4.5,4.2,0.,'Lak rood','3f6a8f'),(-5.3,4.5,0.,'Lak zwart','e2ad55'),(.9,3.6,pi,'Lak blauw','c9503f')):
    a, b, c = WYCKIN(x,o)
    fiets(p,a,b,vloer(a,b)+.004,c+k,m,wie,1.95*maat(b))
a, b, c = WYCKIN(-2.6,2.3)                          # the ice-cream cart
f = Deel(p,a,b,vloer(a,b),c,maat(b))
f.block(0.,0.,.44,1.05,.52,.52,'Lak crème')
f.block(0.,0.,.36,1.07,.54,.1,'Lak rood')
f.block(0.,0.,.72,1.13,.6,.04,'Teak')
for u in (-.3,0.,.3):
    lathe(f,u,0.,[(.74,.09),(.82,.09),(.85,.06),(.9,.02)],'Staal',9)
for s in (-1,1):
    f.tube((.28,s*.28,.2),(.28,s*.32,.2),.2,'Rubber',n=12)
parasol(p,a,b,vloer(a,b)+.1,'Doek crème',.72,1.25)
mens(p,*WYCKIN(-2.6,3.)[:2],vloer(a,b),maat(b),'staat',c,'Lak wit','8d5f86',hoed='Lak wit')
groep(p,*WYCKIN(-1.9,1.7)[:2],vloer(a,b),3,maat(b))
a, b, c = WYCKIN(5.6,2.1)                           # a painter at his easel
f = Deel(p,a,b,vloer(a,b),c+.3,maat(b))
for u,v in ((-.16,-.1),(.16,-.1),(0.,.16)):
    f.tube((u,v,0.),(0.,0.,1.),.014,'Hout',n=4)
f.block(0.,-.09,.72,.46,.025,.36,'Doek wit')
f.block(0.,.0,.52,.4,.06,.02,'Hout')
f.block(.02,-.075,.7,.38,.02,.12,'Doek blauw')
mens(p,*Deel(p,a,b,0.,c+.3,maat(b)).plek(.1,.5)[:2],vloer(a,b),maat(b),'staat',c+.3,'5a9aa8','443b3a','Stro')
for x in np.arange(-10.8,14.,1.05):                 # bollards along the edge
    s = WYCK.dwars(float(x))
    a, b, _ = WYCK.bij(s,.48)
    p.vertical(a,b,vloer(a,b)+.03,vloer(a,b)+.2,.06,'IJzer',.05,n=8)
    p.vertical(a,b,vloer(a,b)+.2,vloer(a,b)+.25,.078,'IJzer',.06,n=8)
for x,n in ((-8.4,2),(-5.4,2),(-2.2,3),(.6,2),(10.4,2)):            # people who sit on the edge with their legs over the water
    s = WYCK.dwars(x)
    for i in range(n):
        a, b, c = WYCK.bij(s+.36*i,.12)
        mens(p,a,b,vloer(a,b)+.05,maat(b),'zit',c+leven.uniform(-.2,.2))
for x,n,g in ((-1.3,7,1.15),(-7.4,5,1.3),(11.6,5,1.2)):             # bicycles in racks
    s = WYCK.dwars(x)
    for i in range(n):
        a, b, c = WYCK.bij(s+.3*i,g+1.05)
        fiets(p,a,b,vloer(a,b),c+pi/2+leven.uniform(-.08,.08),leven.choice(('Lak rood','Lak blauw','Lak zwart','Lak groen','Lak crème','Lak zwart')),None,1.75*maat(b),i%3 == 1)
for x,d,n in ((.3,-60.4,2),(2.2,-61.8,2),(-.7,-53.2,2),(3.2,-53.,2),(.8,-63.4,3),(-8.7,-49.3,2),(1.4,-51.4,1),(9.6,-58.2,2),(-9.9,-44.6,2),(-11.2,-47.2,1),(-12.7,-29.8,2),(12.4,-59.2,2),(-13.6,-57.4,2),(-6.2,-46.4,1),(10.8,-64.6,2)):
    groep(p,x,d,vloer(x,d),n,maat(d),leven.choice(('staat','loopt')),.55)
for x,d in ((-3.2,-58.),(5.8,-57.9),(-2.4,-62.7)):              # waiters with a tray
    h = maat(d)
    f = mens(p,x,d,vloer(x,d),h,'zwaait',.3,'Lak wit','22252a')
    f.vertical(.27,-.04,1.1,1.115,.11,'Zink licht',n=10)
    for a in (0.,2.1,4.2):
        f.vertical(.27+.05*cos(a),-.04+.05*sin(a),1.115,1.19,.014,'Doek geel',.022,n=5)
q = Deel(p,1.5,-62.6,vloer(1.5,-62.6),.5,maat(-62.))             # a dog
q.tube((-.16,0.,.24),(.14,0.,.25),.07,'Hout licht',.065,7)
q.tube((.13,0.,.28),(.22,0.,.4),.045,'Hout licht',.05,6)
q.tube((.2,0.,.41),(.33,0.,.38),.05,'Hout licht',.022,6)
q.tube((-.16,0.,.28),(-.27,0.,.42),.016,'Hout licht',.01,4)
for u in (-.13,.11):
    for v in (-.04,.04):
        q.vertical(u,v,0.,.22,.018,'Hout licht',.026,n=5)
p.draw('Wycker terrassen',0,0,0)
p = city_parts()
for x,d,r,b in ((-5.6,-53.,.3,(ROOD,WIT)),(-3.1,-61.7,.32,(ROZE,PAARS)),(-7.6,-60.6,.32,(ROOD,ORANJE)),(5.7,-62.6,.32,(WIT,ROZE)),(8.7,-58.6,.3,(ROOD,ROZE)),(3.6,-61.3,.3,(PAARS,LILA)),(8.4,-54.2,.28,(GEEL,ORANJE)),(-7.4,-65.,.32,(ROZE,WIT)),(-11.6,-54.4,.3,(ROOD,WIT)),(-12.9,-30.9,.24,(ROOD,ROZE)),(12.9,-62.6,.3,(ROZE,WIT))):
    kuip(p,x,d,vloer(x,d),r,b)
p.draw('Bloembakken',0,0,0)
for x,d,h,b,n,m in ((-8.7,-37.9,4.8,1.,26,10),(-9.5,-47.,4.8,1.05,26,9),(-9.4,-59.4,4.6,1.05,26,9),(10.2,-60.6,4.4,1.05,26,9),(13.4,-57.2,4.6,1.05,22,7),(-11.6,-31.4,4.2,1.,20,7),(-13.4,-25.6,3.8,1.,20,7),(-13.9,-19.6,3.5,1.,18,7),(-14.3,-14.2,3.1,1.,18,7),
                    (-13.4,-42.4,4.8,1.1,22,7),(-14.2,-52.4,4.8,1.1,22,7),(-13.4,-64.6,4.8,1.1,22,7),(18.,-60.6,4.6,1.1,22,7),(-6.9,-41.6,4.4,1.,24,9)):
    plataan(x,d,vloer(x,d),h,b,.4,n,m)
geplant('Wycker kade')

# --- The Meuse, drawn last because the boats leave their wakes on it --------------------------------------------------
group('09  •  Maas')


def schuim(x, d):
    """Where the water foams: wakes, and the race between the piers of the bridge with its eddies downstream."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        boeg = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        hek = .9*np.exp(-(t/(.7*b+.05*na))**2)*np.exp(-na/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    u, v = (x-OOST[0])*cos(KOERS)+(d-OOST[1])*sin(KOERS), (x-OOST[0])*sin(KOERS)-(d-OOST[1])*cos(KOERS)
    for w in PIJLERS[:-1]:                          # v counts downstream
        boeg = np.exp(-((v+BREED+.5-.3*np.abs(u-w))/.13)**2)*(np.abs(u-w) < .5)
        e = np.maximum(v-BREED-.2,0.)
        rand = (np.exp(-((np.abs(u-w)-.34-.05*e)/(.09+.05*e))**2)*.8+.4*np.exp(-((u-w)/(.3+.05*e))**2))*np.exp(-e/1.5)*(v > -BREED-.3)
        f = np.maximum(f,np.maximum(.55*boeg,.5*rand))
    return f


def maas():
    """Grey-green water: paler threads along the current, shallows at the quays, foam, and the glitter of a low sun."""
    golf = lambda x,d: PEIL+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)+dal(d)
    xs = np.concatenate((np.arange(-56.,-12.6,.7),np.arange(-12.6,15.,.31),np.arange(15.,56.,.7)))
    ds = np.concatenate((np.arange(-66.,-40.,.5),np.arange(-40.,2.,.31),np.arange(2.,60.,.6)))
    ob = terrein('Maaswater',xs,ds,golf,lambda x,d: (STAD.nabij(x,d)[0] > -.55)&(WYCK.nabij(x,d)[0] < .8)&zicht(x,d,4.),'Fjord')
    n = len(ob.data.vertices)
    co = np.empty(3*n,np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)
    x, d = (co[:,0]*v.x+co[:,1]*v.y for v in (xyz(1.,0.,0.),xyz(0.,1.,0.)))
    (a,s), b = STAD.nabij(x,d), -WYCK.nabij(x,d)[0]
    a, b = np.maximum(a,0.), np.maximum(b,0.)
    dwars = a/np.maximum(a+b,.01)
    glans = lambda bij: np.exp(-(((x-opzij)*np.array([lens.scale(float(e)) for e in d])-bij)/(1.5-.022*d))**2)*np.interp(d,(-46.,-26.,-4.),(.15,.6,1.))
    data = ob.data.attributes
    data.new('Stroom','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.ascontiguousarray(np.stack((.2*s,24.*dwars,0.*s),1),np.float32).ravel())
    for naam,w in (('Schuim',schuim(x,d)),('Ondiep',np.exp(-np.minimum(a,b)/.8)),('Avond',glans(sunset)),('Morgen',glans(sunrise))):
        data.new(naam,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))
    g = bd._Graph(material('Fjord'))
    getal = lambda naam: g.node('Attribute',attribute_name=naam).outputs['Fac']
    loop = g.node('Attribute',attribute_name='Stroom').outputs['Vector']

    def draad(schaal, fijn, schuif, laag, hoog):
        plek = g.node('VectorMath',loop,(schuif,schuif,schuif),operation='ADD').outputs[0]
        return g.node('MapRange',g.node('TexNoise',plek,None,schaal,fijn,.62).outputs[0],laag,hoog,0.,1.).outputs[0]
    toon = g.blend(draad(.6,4.,0.,.32,.68),color('27535f'),color('4f8089'))
    toon = g.blend(g.math('MULTIPLY',draad(2.1,4.,7.,.54,.76),.24),toon,color('a9c6c6'))
    toon = g.blend(g.math('MULTIPLY',getal('Ondiep'),.5),toon,color('a3a883'))
    g.set(g.bs.inputs['Base Color'],toon)
    g.bs.inputs['Metallic'].default_value = .12
    g.bs.inputs['Roughness'].default_value = .13
    zon = g.node('MixRGB',None,getal('Avond'),getal('Morgen'))
    for frame,fase in moments:
        key(zon.inputs[0],'default_value',float(fase == 'dawn'),frame)
        key(g.bs.inputs['Emission Color'],'default_value',color('ffcb8f',dict(dawn=.4,evening=.62,dusk=.1).get(fase,0.)),frame)
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',zon.outputs[0],draad(1.7,2.4,3.,.5,.7)))
    korrel = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',g.node('SeparateXYZ',loop).outputs[0],2.4),g.node('SeparateXYZ',loop).outputs[1]).outputs[0],None,5.4,3.4,.62).outputs[0]
    wit = g.math('MULTIPLY_ADD',getal('Schuim'),1.2,g.math('SUBTRACT',g.node('MapRange',korrel,.32,.66).outputs[0],1.))
    wit = g.math('MULTIPLY',g.math('MINIMUM',g.math('DIVIDE',wit,.5,clamp=True),g.math('MULTIPLY',getal('Schuim'),5.,clamp=True)),.72)
    g.nt.links.new(g.node('MixShader',wit,g.bs.outputs[0],g.node('BsdfDiffuse',color('e6f0ec')).outputs[0]).outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])


maas()
for (x,d,z),watt,*toon in lampen:
    licht = lamp('Lantaarn',xyz(x,d,z),watt,.12,*(toon or ('ffbe78',)))
    licht.visible_glossy = not toon                 # the river shows the lanterns, not the floodlights
