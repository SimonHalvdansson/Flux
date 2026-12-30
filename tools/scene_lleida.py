"""Lleida. The old cathedral on its hill above the Segre, seen from the snail festival on the near bank.

The camera looks north-west along a bearing of 320 degrees from the Camps Elisis: x points to 50 degrees, d to 320. From left to right as on
the map stand the new cathedral (288 degrees), the old bridge (293), Sant Llorenç (301), the town hall (305), the Seu Vella (321) and the
King's Castle (328). The choir of the Seu Vella lies to the east-north-east, so we see its south side, with the bell tower at the left end.
The Segre runs from right to left over a weir. The evening sun belongs in the west, on the left.

Behind the hill lies the irrigated plain with its orchards, villages and a canal, then dry hills and the Serra de Guara. The Montsec stands
further north than this and has been moved in from the right, with the snow of the Pyrenees behind it.

Drawn from memory, without photographs, a map or research notes. Everything counts as unchecked, above all the storeys of the bell tower,
the outline of the ramparts, the arches of the bridge (six here), the details of the new cathedral, of Sant Llorenç and of the gate at the
bridge. As far as I remember, the front of the Paeria with the windows of three arches looks at its square and not at the river. Here it
faces the river. Invented are the fronts of the houses, the giant snail, the clubs with their colours and the peach orchards, which bloom in March
while the festival falls in May. People, tents and pans at the festival are larger than the scale of the town, or a phone would not show them.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 13.,3.5
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset
from hillside import Batch, TreeSpan, color, foliage, key, moments

dice, lens = Random(320), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,deep in (
        ('Arrebossat crema','f4e4c3','dac59c'), ('Arrebossat ocre','e8bd74','ca9553'), ('Arrebossat terracota','d98f68','b56b4a'), ('Arrebossat sorra','e7d1a8','caaf80'), ('Arrebossat rosa','eabda2','cf957a'),
        ('Arrebossat blanc','f8f1e3','ded3bf'), ('Arrebossat groc','f1d58f','d5b368'), ('Arrebossat gris','dcd6ca','bdb5a6'), ('Motllura',
                'fbf5e8','e2d8c5'), ('Formigó','d3ccbd','b3ab9b'), ('Fosca','6d5a45','54432f'),
        ('Fusta','8b6547','62442e'), ('Tauló','c99a63','a57846'), ('Sauló','e2c798','c8a873'), ('Vorera','d3c6af',
                'b5a68c'), ('Asfalt','8b8884','73706d'), ('Terra','a07a55','7f5d3f'), ('Còdols','b5aa95','8d826d'),
        ('Pedra coberta','c9ab7b','a88a5e')):
    surface(name,tone,.86,texture=(deep,(1.9,2.1,2.6),.01))
for name,tone,deep in (('Gespa','8aa850','627e39'), ('Herba seca','a8a05c','7f8143'), ('Herba alta','93a154','677c3b'), ('Prat','98a95a','6d8740')):
    surface(name,tone,.94,texture=(deep,(1.4,1.4,1.4),.05))
city_paving(surface('Llambordes','cbbb9f',.84,texture=('a8977b',(1.8,1.8,2.2),.01)),.52,.34,.1)
for name,tone,deep in (('Teula roja','bb6a4a','8a4430'), ('Teula vella','a8694c','7b4634'), ('Teula clara','cc8a63','a05f42'), ('Teula bruna','97593f','6b3b2a')):
    city_pantiles(name,tone,deep,rib=.12,course=.075)
for name,tone,rough,metal in (
        ('Ferro','2f3337',.45,.35), ('Acer','aab2b5',.4,.35), ('Llautó','f0b445',.26,.75), ('Bronze','6f7a5c',.55,.4), ('Fosc','2a282a',.9,0.), ('Ombra','4d4033',.95,0.), ('Esmalt blanc','fbfaf5',.32,.03),
        ('Esmalt vermell','c8372a',.38,.05), ('Esmalt blau','2f6296',.38,.05), ('Esmalt verd','2f6f54',.4,.05), ('Esmalt groc',
                'efb93d',.38,.05), ('Tela blanca','fdf7ea',.72,0.), ('Tela vermella','d23f33',.72,0.),
        ('Tela groga','f3c243',.72,0.), ('Tela verda','4f9a6b',.72,0.), ('Tela blava','3f7fb4',.72,0.), ('Tela taronja',
                'ec8a3c',.72,0.), ('Tela lila','9a6bb0',.72,0.), ('Pell','dba27d',.7,0.), ('Goma','26282b',.8,0.),
        ('Closca','c98d52',.6,0.), ('Cargol','7b5635',.65,0.), ('Ploma','c5ccd1',.7,0.), ('Pa','e0ad63',.8,0.)):
    surface(name,tone,rough,metal)


def ashlar(name, tone, deep, light, dark, b=.25, h=.1, joint='efe0bf', share=.5, pale=.16):
    """Cut stone in many shades, with paler joints."""
    g = bd._Graph(surface(name,tone,.88,texture=(deep,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    at = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    at = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,2.6,2.).outputs[1],(.05,.035,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    stones = g.node('TexBrick',at,color(light),color(dark),color('fffaee'),1.,.009,.5,-.05,b,h,squash=.7,squash_frequency=3)
    mix = g.blend(share,g.bs.inputs['Base Color'].links[0].from_socket,stones.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',stones.outputs[1],pale),mix,color(joint)))
    bump = g.node('Bump')
    bump.invert = True
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .015,.35
    g.nt.links.new(stones.outputs[1],bump.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


ashlar('Pedra daurada','e7bd7c','c69556','fff4dc','d9b384',.2,.085,'f6dfae',.5,.12)
ashlar('Pedra motllura','f0cf96','d2a86c','fffaf0','e6cba0',.3,.12,'fae8c2',.35,.08)
ashlar('Pedra bastió','d3b283','a98a5e','fff2d8','c2a578',.34,.13,'e8d3a8',.6,.18)
ashlar('Pedra castell','ddb683','b5895a','fff2d8','cba67a',.24,.1,'eed6aa',.55,.14)
ashlar('Pedra paeria','e8cc9c','c9a975','fff8e8','d8bf96',.22,.09,'f5e4bf',.45,.12)
ashlar('Pedra moll','c9b796','a08d6d','fff4e0','b9a888',.36,.14,'ddd0b4',.6,.2)


def floodlit(name, low, high, power):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    tone = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    flat = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    light = g.math('MULTIPLY',g.node('MapRange',z,low,high,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flat,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,tone,color('ffd9a4'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',light,g.daily(dict(day=0.,evening=.015,dusk=.2*power,night=.27*power,dawn=.03))))


def shining(name, tone, glass=None, **power):
    """A surface that shines by itself, with a strength for each time of day. glass is its colour without the light."""
    mat = surface(name,tone,.6 if glass is None else .22,0,None,1.)
    node = mat.node_tree.nodes['Principled BSDF']
    if glass:
        node.inputs['Base Color'].default_value = color(glass)
    for f,m in moments:
        key(node.inputs['Emission Strength'],'default_value',power[m],f)


shining('Llum de finestra','ffb765','5b6a70',day=.03,evening=.3,dusk=.85,night=1.05,dawn=.26)
shining('Aparador','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
shining('Fanal','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
shining('Brasa','ff7a2c','ff8a3c',day=1.6,evening=2.2,dusk=3.,night=3.4,dawn=2.2)
GLASS = ('cool','smoke','Llum de finestra','cool','smoke','Llum de finestra','smoke','cool','smoke','Llum de finestra')
SHIRTS = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HAIR = ('49342a','322a23','6b4a33','c9a279')
lights, crowd = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Part(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), k
        self.turn = turn+(i.turn if isinstance(i,Part) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def spot(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.at
        q = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.spot(*q) if isinstance(self.i,Part) else q

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.i.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Line:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, points, step=.4):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.long = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def near(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, off, run = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            far = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = far.argmin(1), np.arange(len(r))
            off.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            run.append(self.s[k]+t[i,k]*l[k])
        off, run = np.concatenate(off), np.concatenate(run)
        return (float(off[0]),float(run[0])) if np.ndim(x) == 0 else (off.reshape(np.shape(x)),run.reshape(np.shape(x)))

    def cross(self, x):
        """How far along the line it crosses x."""
        return float(self.s[np.abs(self.p[:,0]-x).argmin()])

    def way(self, s0=0., s1=None, step=.6):
        s1 = self.long if s1 is None else s1
        return [self.at(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/step)))]


def ribbon(p, way, o0, o1, m, z, edge=0.):
    """A strip between two offsets to the left of a way, at height z or z(x, d). edge is the depth of its sides."""
    high = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,D,A) in zip(way,way[1:]):
        inn, out = ([(q,r,float(high(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,D+cos(A)*o))] for o in (o0,o1))
        p.face([inn[0],inn[1],out[1],out[0]],m)
        for (e,f),k in (((inn[0],inn[1]),1),((out[0],out[1]),-1)) if edge else ():
            p.face([(*e[:2],e[2]-edge),(*f[:2],f[2]-edge),f,e][::k],m)


def terrain(name, xs, ds, height, inside, m, soft=True, snap=()):
    """A height field over a grid, only the cells that inside allows. Corners beyond a line of snap, (line, offset, side), move onto it."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    middle = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(inside(middle(X),middle(D)))
    n = X.shape[1]
    cells = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    X, D = X.ravel().copy(), D.ravel().copy()
    for line,o,k in snap:
        nr = np.unique(cells)
        s, run = line.near(X[nr],D[nr])
        out = k*(s-o) < 1e-6
        for e,l in zip(nr[out],run[out]):
            X[e], D[e], _ = line.at(float(l),o)
        gone = np.zeros(len(X),bool)
        gone[nr[out]] = True
        cells = cells[~gone[cells].all(1)]
    used, back = np.unique(cells,return_inverse=True)
    x, d = X[used], D[used]
    z = np.broadcast_to(height(x,d),x.shape)
    return mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,soft)


def sweep(name, line, s0, s1, profile, m, step=.5, wave=0.):
    """A smooth sheet with a cross-section of (offset, height, material index) swept along a line."""
    n, ss = len(profile), np.linspace(s0,s1,round((s1-s0)/step))
    vs = []
    for s in ss:
        for j,(o,z,_) in enumerate(profile):
            x, d, _ = line.at(float(s),o+(wave*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(name,vs,fs,m,True,[profile[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


def bar(p, points, b, h, m, ends=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, rows = len(points), []
    for i,(x,d,z) in enumerate(points):
        (a,c,_), (e,f,_) = points[max(0,i-1)], points[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        rows.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(rows,rows[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if ends:
        p.face([rows[0][j] for j in (0,3,2,1)],m)
        p.face(rows[-1],m)


def panel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def sides(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Part(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rect = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def hip(q, w, l, h, rise, tiles, over=.08, u=0., v=0., steep=1.):
    """A hipped roof over a body of w x l. steep below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-steep*b),.03) if w > l else (.03,max(.03,b-steep*a))
    rings(q,[rect(a+over,b+over,h-.05,u,v),rect(a+over,b+over,h,u,v),rect(e,f,h+rise,u,v)],tiles)


def gable(q, w, l, h, rise, tiles, ends=None, over=.07, turn=0., u=0., v=0., verge='Fusta'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Part(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*(b+over),-k*over),(t*(a+over),t*(b+over),-k*over),(0,t*(b+over),rise),(0,-t*(b+over),rise)],tiles)
        r.face([(t*(a+over),-t*(b+over),-k*over-.05),(0,-t*(b+over),rise-.05),(0,t*(b+over),rise-.05),(t*(a+over),t*(b+over),-k*over-.05)],verge)
        if ends:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,rise)],ends)
        for e in (-1,1):
            y = e*(b+over)
            f = [(t*(a+over),y,-k*over-.07),(0,y,rise-.07),(0,y,rise+.012),(t*(a+over),y,-k*over+.012)]
            r.face(f[::-1] if t*e < 0 else f,verge)


def window(f, u, y, z, w, h, frame='Motllura', fine=1, glass=None):
    """A window in the wall v = y. fine = 2 adds a sill and sash bars."""
    panel(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.028,y-.012,frame)
    panel(f,u-w/2,u+w/2,z,z+h,y-.021,glass or dice.choice(GLASS))
    if fine > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,frame)
        panel(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.029,frame)
        panel(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.028,frame)


def pipe(q, points, r, m, n=6):
    for a,b in zip(points,points[1:]):
        q.tube(a,b,r,m,n=n)


def ogive(u, z, w, h, n=5):
    """The outline of a pane with a pointed head, counterclockwise from the lower left."""
    k = z+h-.866*w
    right = [(u-w/2+w*cos(radians(60*i/n)),k+w*sin(radians(60*i/n))) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+right+[(2*u-a,b) for a,b in reversed(right[:-1])]


def lancet(f, u, y, z, w, h, m, n=5):
    """A pane with a pointed head in the wall v = y."""
    f.face([(a,y,b) for a,b in ogive(u,z,w,h,n)],m)


def lantern(p, x, d, z, h=1.1, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Ferro',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Ferro',n=5)
    lathe(p,x,d,[(z+h,.042),(z+h+.15,.075)],'Fanal',6,pi/6)
    lathe(p,x,d,[(z+h+.15,.095),(z+h+.23,.012)],'Ferro',6,pi/6)
    if watt:
        lights.append(((x,d,z+h-.08),watt))


def arcade(p, spot, u0, u1, low, high, openings, stone, inner, back=None, n=10, ring=None, pointed=False, flat=None):
    """A wall with arched openings (middle, half width, foot, springing). high is its top or a function of u. flat is the rise of a segmental arch."""
    top = high if callable(high) else lambda u: high

    def curve(c, r, k):
        if pointed:
            half = [(c+r-2*r*cos(radians(120*i/n)),k+2*r*sin(radians(120*i/n))) for i in range(n//2+1)]
            return half+[(2*c-a,b) for a,b in reversed(half[:-1])]
        return [(c-r*cos(pi*i/n),k+(flat or r)*sin(pi*i/n)) for i in range(n+1)]

    def field(a, b, za, zb, ya, yb):
        p.face([spot(a,0,za),spot(b,0,zb),spot(b,0,yb),spot(a,0,ya)],stone)
        if back:
            p.face([spot(b,1,zb),spot(a,1,za),spot(a,1,ya),spot(b,1,yb)],back)
    edge = u0
    for c,r,foot,spring in [*openings,(u1,0.,0.,0.)]:
        field(edge,c-r,low,low,top(edge),top(c-r))
        if not r:
            break
        l, e = c-r, c+r
        if foot > low:
            field(l,e,low,low,foot,foot)
            p.face([spot(l,0,foot),spot(e,0,foot),spot(e,1,foot),spot(l,1,foot)],inner)
        line = curve(c,r,spring)
        for (a,z),(b,y) in zip(line,line[1:]):
            field(a,b,z,y,top(a),top(b))
            p.face([spot(a,1,z),spot(b,1,y),spot(b,0,y),spot(a,0,z)],inner)
        p.face([spot(l,0,foot),spot(l,1,foot),spot(l,1,spring),spot(l,0,spring)],inner)
        p.face([spot(e,1,foot),spot(e,0,foot),spot(e,0,spring),spot(e,1,spring)],inner)
        if ring:                                    # voussoirs round the opening
            b, y, tone = ring
            out = [(c+(a-c)*(1+b/r),spring+(z-spring)*(1+b/(flat or r))) for a,z in line]
            for i in range(len(line)-1):
                p.face([spot(*(k[0],y,k[1])) for k in (line[i],line[i+1],out[i+1],out[i])],tone)
        edge = e


def beyond(x, d, P):
    """The distance from the closed outline P, negative inside."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    best, inn = np.full(x.shape,1e9), np.zeros(x.shape,bool)
    for (a,b),(e,f) in zip(P,[*P[1:],P[0]]):
        t = np.clip(((x-a)*(e-a)+(d-b)*(f-b))/((e-a)**2+(f-b)**2),0,1)
        best = np.minimum(best,np.hypot(x-a-t*(e-a),d-b-t*(f-b)))
        if b != f:
            inn ^= ((b > d) != (f > d))&(x < (e-a)*(d-b)/(f-b)+a)
    return np.where(inn,-best,best)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  El Segre')
UPPER, LOWER, HORIZON = -.72,-1.02,.428             # the river above and below the weir
QUAY = Line([(-40,-12.),(-30,-10.8),(-20,-9.5),(-10,-8.5),(0,-8.),(10,-7.4),(18,-6.3),(26,-4.6),(34,-2.4),(44,1.2)])
SHORE = Line([(-40,-31.),(-30,-29.6),(-20,-28.),(-12,-26.6),(-5,-24.9),(1,-23.6),(6,-23.),(12,-23.3),(18,-23.),(26,-21.),(34,-18.4),(44,-14.6)])
WEIR = Line([(-7.,-29.4),(-5.4,-25.4),(-2.2,-20.),(1.8,-15.2),(6.6,-10.8),(12.,-6.4)],.3)        # water falls to its left
sink = lens.recede(6.,0.,100.,HORIZON)
_d = np.linspace(-110.,130.,600)
_r, _g = np.array([lens.reach(float(d)) for d in _d]), np.array([sink(float(d)) for d in _d])
valley = lambda d: np.interp(d,_d,_g)               # the plain sinks away towards the horizon
seen = lambda x, d, more=3.: np.abs(x) < np.interp(d,_d,_r)+more
EDGE = 14.                                          # the kit's city begins here
TOP = 4.                                            # the plateau of the old cathedral
HILL = [(-9.4,5.2),(-8.7,1.4),(-7.4,-1.),(-4.7,-.2),(-4.2,.7),(.5,.2),(1.1,-.7),(3.6,-1.8),(5.4,-.6),(5.8,.4),(8.9,.8),(9.6,0.),(11.8,.1),(12.2,2.8),(11.2,8.6),(4.,10.6),(-5.4,10.2)]


def street(x, d):
    """Street level in the town, rising a little from the quay."""
    return .3*smooth((QUAY.near(x,d)[0]-2.)/7.)+valley(d)


def rise(out):
    """Height of the grassy slope at a distance from the foot of the ramparts."""
    return (TOP-1.45)*(1-np.clip(np.asarray(out)/5.2,0.,1.))**1.35


def slope(x, d):
    out = beyond(x,d,HILL)
    return street(x,d)+rise(np.maximum(out,0.))+.07*np.sin(1.3*np.asarray(x)+.4)*np.sin(1.1*np.asarray(d))*smooth(out/1.5)*smooth((5.4-out)/1.5)


BACK = 4.62                                         # the slope ends behind the first row of houses


def front(x, o):
    """Where the slope lies o metres in front of the ramparts at x."""
    ds = np.linspace(-9.,6.,151)
    out = beyond(np.full(151,float(x)),ds,HILL)
    i = int(np.argmax(out < o))
    return float(ds[i])


near = lambda x, d: .012*np.sin(.7*np.asarray(x))   # this bank
sweep('Bank',QUAY,0.,QUAY.long,[(.3,-.3,1),(-.15,-.4,1),(-.5,-.48,1),(-.8,-.6,1),(-1.05,-.78,0),(-1.4,-1.1,0),(-2.2,-2.,0)],['Còdols','Gespa'],.5,.08)
sweep('Bank',SHORE,0.,SHORE.long,[(1.4,-2.,0),(.5,-1.3,0),(0.,-.92,0),(-.4,-.68,0),(-.9,-.42,1),(-1.5,-.18,1),(-2.1,-.05,1),(-2.8,-.02,1)],['Còdols','Gespa'],.5,.08)
XS, DS = np.arange(-50.,50.1,.8), np.arange(-86.,44.,.8)
terrain('Road bed',XS,DS,lambda x,d: street(x,d)-.04*smooth((d-EDGE+.3)/.5),
        lambda x,d: (QUAY.near(x,d)[0] > -.4)&(d < EDGE+3.)&(beyond(x,d,HILL) > 3.6)&seen(x,d,5.),'Llambordes',snap=[(QUAY,.12,1)])
terrain('Contour field',XS,DS,lambda x,d: near(x,d)-.02,lambda x,d: (SHORE.near(x,d)[0] < -1.6)&seen(x,d,6.),'Prat',snap=[(SHORE,-2.5,-1)])
terrain('Castle hill',np.arange(-15.6,19.,.4),np.arange(-6.8,17.,.4),slope,lambda x,d: (beyond(x,d,HILL) > -.7)&(beyond(x,d,HILL) < 5.3)&(QUAY.near(x,d)[0] > BACK-.2),'Herba seca',snap=[(QUAY,BACK,1)])
terrain('Castle hill',np.arange(-10.,13.6,.4),np.arange(-2.4,14.4,.4),lambda x,d: TOP+0*x,lambda x,d: beyond(x,d,HILL) < .1,'Herba seca')

p = city_parts()                                    # the quay: a wall with a coping
way = QUAY.way(0.,None,.6)
for (x,d,a),(X,D,A) in zip(way,way[1:]):
    U, V = [[(q-sin(b)*o,e+cos(b)*o,z) for o,z in ((-.08,-.7),(0.,-.06),(-.07,-.06),(-.07,.05),(.26,.05),(.26,-.2))] for q,e,b in ((x,d,a),(X,D,A))]
    for j in range(5):
        p.face([U[j],V[j],V[j+1],U[j+1]],'Pedra moll' if j == 0 else 'Vorera')
p.draw('Moll',0,0,0)


def weir(p):
    """The sill across the river: stones along the crest, and white water on the apron below."""
    for s in np.arange(.2,WEIR.long,.62):
        if dice.random() < .62:
            x, d, a = WEIR.at(float(s),-.08)
            Part(p,x,d,UPPER,a).block(0,0,-.1,dice.uniform(.42,.58),.3,.32,'Pedra moll')
    rows = ((-.3,UPPER-.02),(.02,UPPER+.035),(.2,UPPER+.02),(.5,UPPER-.1),(.95,LOWER+.09),(1.35,LOWER+.03),(1.6,LOWER-.05))
    way = WEIR.way(0.,None,.4)
    for (o,z),(r,y) in zip(rows,rows[1:]):
        for (x,d,a),(X,D,A) in zip(way,way[1:]):
            q = [(x-sin(a)*o,d+cos(a)*o,z),(X-sin(A)*o,D+cos(A)*o,z),(X-sin(A)*r,D+cos(A)*r,y),(x-sin(a)*r,d+cos(a)*r,y)]
            p.face(q,'Aigua blanca')


g = bd._Graph(surface('Aigua blanca','f2f7f4',.5))   # streaks run down the apron
at = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
along, down = (xyz(cos(t),sin(t),0.)-xyz(0.,0.,0.) for t in (radians(52.),radians(142.)))
along, down = (g.math('ADD',g.math('MULTIPLY',at[0],v.x),g.math('MULTIPLY',at[1],v.y)) for v in (along,down))
grain = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',along,7.),g.math('MULTIPLY',down,1.1)).outputs[0],None,1.,3.,.6).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',grain,.36,.6,0.,1.).outputs[0],color('8fb3a6'),color('f8fbf8')))
p = city_parts()
weir(p)
p.draw('Assut',0,0,0)

# --- The old cathedral ------------------------------------------------------------------------------------------------
group('10  •  La Seu Vella')
STONE, TRIM, ROOF = 'Pedra daurada','Pedra motllura','Pedra coberta'
eight = lambda r, z, u=0., v=0.: [(u+r*cos(tau*i/8+pi/8),v+r*sin(tau*i/8+pi/8),z) for i in range(8)]


def pinnacle(q, u, v, z, h, r=.05):
    """A square shaft with a pointed cap."""
    rings(q,[rect(r,r,z,u,v),rect(r,r,z+.45*h,u,v)],TRIM,caps=False)
    rings(q,[rect(1.35*r,1.35*r,z+.45*h,u,v),rect(1.35*r,1.35*r,z+.5*h,u,v),rect(.12*r,.12*r,z+h,u,v)],TRIM)


def tracery(f, u, y, z, w, h, r=.014, m=TRIM, lights_=3):
    """Mullions, small arches and a rose in the head of a pointed window."""
    k = z+h-.866*w
    for i in range(1,lights_):
        f.tube((u-w/2+w*i/lights_,y,z),(u-w/2+w*i/lights_,y,k+.1*w),r,m,n=4)
    for i in range(lights_):
        c, e = u-w/2+w*(i+.5)/lights_, w/lights_/2
        pipe(f,[(c-e,y,k+.08*w),(c-.6*e,y,k+.08*w+.9*e),(c,y,k+.08*w+1.5*e),(c+.6*e,y,k+.08*w+.9*e),(c+e,y,k+.08*w)],.8*r,m,4)
    ring = [(u+.24*w*cos(tau*i/8),y,k+.46*w+.24*w*sin(tau*i/8)) for i in range(9)]
    pipe(f,ring,.9*r,m,4)
    for i in range(4):
        f.tube(ring[2*i],(u,y,k+.46*w),.7*r,m,n=3)


def bell_tower(p, u, v):
    """The eight-sided tower at the corner of the cloister: five storeys, a parapet with pinnacles and a slimmer crown."""
    q, R, a = Part(p,u,v,0.,0.,1.05), .74, .74*cos(pi/8)
    rings(q,[eight(.87,-.7),eight(.87,.16),eight(.81,.24),eight(R,.27),eight(R,4.3)],STONE,caps=False)
    for z in (1.42,2.42,3.16):                      # string courses
        rings(q,[eight(R,z-.03),eight(R+.05,z),eight(R+.05,z+.035),eight(R,z+.07)],TRIM,caps=False)
    rings(q,[eight(R,4.14),eight(R+.1,4.24),eight(R+.12,4.3),eight(R+.12,4.34)],TRIM)
    for i in range(8):
        e = Part(q,0.,0.,0.,tau*i/8+pi/8)           # slender buttresses on the corners
        e.block(0.,-R-.005,2.24,.1,.1,4.,STONE)
        e.block(0.,-R-.05,.2,.16,.14,.9,STONE)
        pinnacle(e,0.,-R-.05,4.34,.52,.05)
        f = Part(q,0.,0.,0.,tau*i/8)
        for z,w,h in ((.62,.1,.4),(1.66,.15,.5),(2.62,.15,.4)):
            lancet(f,0.,-a-.006,z-.03,w+.07,h+.075,TRIM)
            lancet(f,0.,-a-.014,z,w,h,'Ombra')
        lancet(f,0.,-a-.006,3.3,.36,.86,TRIM)       # the bells
        lancet(f,0.,-a-.014,3.33,.27,.75,'Ombra')
        tracery(f,0.,-a-.02,3.33,.27,.75,.012,TRIM,2)
        f.block(0.,-a-.03,3.5,.27,.03,.03,TRIM)
        f.face([(-.2,-a-.02,3.98),(.2,-a-.02,3.98),(0.,-a-.02,4.2)],TRIM)
        w = R*sin(pi/8)                             # the pierced parapet
        f.block(0.,-a-.075,4.52,2*w,.035,.03,TRIM)
        for k in range(5):
            f.block((k-2)*.36*w,-a-.075,4.42,.03,.03,.18,TRIM)
    r, b = .43, .43*cos(pi/8)
    rings(q,[eight(r+.05,4.3),eight(r+.05,4.42),eight(r,4.46),eight(r,5.5)],STONE,caps=False)
    rings(q,[eight(r,5.42),eight(r+.08,5.5),eight(r+.08,5.56),eight(r-.04,5.57),eight(.05,5.68)],TRIM)
    for i in range(8):
        e = Part(q,0.,0.,0.,tau*i/8+pi/8)
        e.block(0.,-r-.03,4.86,.07,.1,.86,STONE)
        pinnacle(e,0.,-r-.02,5.5,.56 if i%2 else .46,.036)
        f = Part(q,0.,0.,0.,tau*i/8)
        lancet(f,0.,-b-.006,4.58,.21,.78,TRIM)
        lancet(f,0.,-b-.014,4.6,.15,.7,'Ombra')
        f.tube((0.,-b-.018,4.6),(0.,-b-.018,5.12),.01,TRIM,n=4)
    q.vertical(0.,0.,5.62,6.16,.012,'Ferro',.006,n=5)
    return q


def corbels(f, u0, u1, y, z, step=.13):
    """A cornice on small corbels."""
    f.block((u0+u1)/2,y-.04,z+.03,u1-u0,.1,.05,TRIM)
    for i in range(max(2,int((u1-u0)/step))):
        f.block(u0+(i+.5)*(u1-u0)/max(2,int((u1-u0)/step)),y-.025,z-.03,.045,.05,.07,TRIM)


def portal(f, u, y, r, spring, orders=4, step=.055):
    """A round arch of several orders that step back towards the door."""
    line = lambda k: [(u-k,0.)]+[(u-k*cos(pi*j/14),spring+k*sin(pi*j/14)) for j in range(15)]+[(u+k,0.)]
    for i in range(orders):
        a, b, v, m = line(r+(orders-i)*step), line(r+(orders-i-1)*step), y-.016*(orders-i)-.01, TRIM if i%2 == 0 else STONE
        for (c,z),(e,w),(g,x),(h,t) in zip(a,a[1:],b,b[1:]):
            f.face([(c,v,z),(g,v,x),(h,v,t),(e,v,w)],m)
            f.face([(g,v,x),(g,v+.016,x),(h,v+.016,t),(h,v,t)],m)
            if i == 0:
                f.face([(c,y,z),(c,v,z),(e,v,w),(e,y,w)],m)
        for s in (-1,1):                            # shafts beside the door
            f.vertical(u+s*(r+(orders-i-.5)*step),v-.004,0.,spring,.015,TRIM,n=5)
    f.face([(c,y-.01,z) for c,z in reversed(line(r))],'Fosca')


def rose(f, u, y, z, r, spokes=12):
    """A round window with stone spokes."""
    f.tube((u,y+.02,z),(u,y-.03,z),r+.07,TRIM,n=24)
    f.tube((u,y+.01,z),(u,y-.036,z),r+.02,STONE,n=24)
    f.tube((u,y,z),(u,y-.042,z),r,'Llum de finestra',n=24)
    for i in range(spokes):
        a = tau*i/spokes
        f.tube((u,y-.05,z),(u+.96*r*cos(a),y-.05,z+.96*r*sin(a)),.009,TRIM,n=3)
    pipe(f,[(u+.5*r*cos(tau*i/12),y-.052,z+.5*r*sin(tau*i/12)) for i in range(13)],.01,TRIM,4)


def cloister(p):
    """The cloister in front of the church. Its south gallery looks over the town through five great windows."""
    W, E, S, N, H = -4.95, -.56, -2.2, 2.05, 1.78
    w, e, s, n = -3.8, -1.68, -1.14, 1.
    bays = [-4.38+.8*i for i in range(5)]
    south = lambda u,t,z: (u,S+.24*t,z)
    arcade(p,south,W,E,-.7,H,[(u,.27,.36,.92) for u in bays],STONE,STONE,back='Ombra',n=8,ring=(.06,-.01,TRIM),pointed=True)
    f = Part(p,0.,S)
    for u in bays:
        tracery(f,u,.1,.36,.54,1.02,.017)
    for u in [W+.62]+[b+.4 for b in bays]:          # buttresses
        f.block(u,-.09,.32,.15,.22,2.05,STONE)
        f.face([(u-.075,-.2,1.345),(u+.075,-.2,1.345),(u+.075,0.,1.62),(u-.075,0.,1.62)],TRIM)
        for t in (-1,1):
            f.face([(u+t*.075,-.2,1.345),(u+t*.075,0.,1.62),(u+t*.075,0.,1.345)][::-t],STONE)
    for a,b,k in ((N-S,W,-pi/2),(E-W,N,pi)):        # the west and the north wall
        q = Part(p,W if k < 0 else E,N if k < 0 else N,0.,k)
        q.face([(0.,0.,-.7),(a,0.,-.7),(a,0.,H),(0.,0.,H)],STONE)
        for i in range(5):
            u = a*(i+.5)/5
            lancet(q,u,-.012,.36,.5,1.,TRIM)
            lancet(q,u,-.022,.4,.42,.9,'Ombra')
            q.block(a*i/5+.06,-.08,.5,.14,.2,2.2,STONE)
    for a,b,c,g in ((W,S,E,s),(W,n,E,N),(W,s,w,n),(e,s,E,n)):          # the terraces above the galleries
        p.face([(a,b,H),(c,b,H),(c,g,H),(a,g,H)],ROOF)
    bar(p,[(W,S+.05,H),(E,S+.05,H)],.14,.09,TRIM)
    bar(p,[(W+.05,S+.13,H),(W+.05,N,H)],.14,.09,TRIM)
    for (a,b),(c,g) in (((w,n),(e,n)),((e,n),(e,s)),((e,s),(w,s)),((w,s),(w,n))):      # the garden court
        l, k = hypot(c-a,g-b), atan2(g-b,c-a)
        q = Part(p,a,b,0.,k)
        q.face([(0.,0.,0.),(l,0.,0.),(l,0.,H),(0.,0.,H)],STONE)
        for i in range(4):
            lancet(q,l*(i+.5)/4,-.01,.3,.42,1.14,TRIM)
            lancet(q,l*(i+.5)/4,-.02,.34,.35,1.05,'Ombra')
            tracery(q,l*(i+.5)/4,-.03,.34,.35,1.05,.013)
    p.face([(w,s,.03),(e,s,.03),(e,n,.03),(w,n,.03)],'Gespa')


def church(p):
    """Three naves, a long transept with the lantern over the crossing, and the apses in the east."""
    X0, X1, X2 = -.56, 2.3, 3.86
    hall = lambda a,b,c,d_,z0,z1: rings(p,[[(a,b,z),(c,b,z),(c,d_,z),(a,d_,z)] for z in (z0,z1)],STONE,caps=False)
    hall(X0,-1.62,X1,1.62,-.7,1.5)
    hall(X0,-.64,X1,.64,1.5,2.24)
    hall(X1,-2.35,X2,2.35,-.7,2.32)
    for s in (-1,1):                                # low roofs of stone slabs
        f = [(X0-.03,s*1.7,1.5),(X1,s*1.7,1.5),(X1,s*.64,1.82),(X0-.03,s*.64,1.82)]
        p.face(f if s < 0 else f[::-1],ROOF)
        f = [(X0-.05,s*.72,2.24),(X1,s*.72,2.24),(X1,0.,2.5),(X0-.05,0.,2.5)]
        p.face(f if s < 0 else f[::-1],ROOF)
        f = [((X1+X2)/2+s*.86,-2.42,2.31),((X1+X2)/2+s*.86,2.42,2.31),((X1+X2)/2,2.42,2.66),((X1+X2)/2,-2.42,2.66)]
        p.face(f if s > 0 else f[::-1],ROOF)
    p.face([(X0-.012,.64,2.24),(X0-.012,-.64,2.24),(X0-.012,0.,2.48)],STONE)
    q = Part(p,X0,0.,0.,-pi/2)                      # the west gable above the cloister
    q.tube((0.,.02,2.06),(0.,-.02,2.06),.17,TRIM,n=16)
    q.tube((0.,.02,2.06),(0.,-.028,2.06),.12,'Ombra',n=16)
    f = Part(p,0.,-1.62)                            # the south aisle
    corbels(f,X0+.02,X1-.02,0.,1.38)
    for u in (-.12,1.98):
        f.block(u,-.07,.4,.2,.2,2.1,STONE)
        f.face([(u-.1,-.17,1.45),(u+.1,-.17,1.45),(u+.1,.05,1.52),(u-.1,.05,1.52)],TRIM)
    q = Part(f,.93,-.36)                            # Porta dels Fillols in its porch
    rings(q,[rect(.66,.36,-.7,0.,.36),rect(.66,.36,1.2,0.,.36)],STONE)
    corbels(q,-.68,.68,0.,1.14,.12)
    portal(q,0.,0.,.25,.5,5)
    q = Part(p,0.,-.64)
    for u in (.2,.95,1.7):                          # windows of the nave
        arch(q,u,-.008,1.92,.2,.27,.1,TRIM,8)
        arch(q,u,-.016,1.94,.12,.21,.06,'Ombra',8)
    f = Part(p,(X1+X2)/2,-2.35)                     # the south transept
    f.face([(-.78,0.,2.32),(.78,0.,2.32),(0.,0.,2.63)],STONE)
    portal(f,0.,0.,.23,.46,4)
    corbels(f,-.52,.52,-.004,1.04,.12)
    rose(f,0.,0.,1.62,.3)
    for s in (-1,1):
        f.block(s*.68,-.07,.82,.22,.2,3.04,STONE)
        rings(f,[rect(.13,.13,2.32,s*.68,-.05),rect(.13,.13,2.62,s*.68,-.05),rect(.17,.17,2.62,s*.68,-.05),rect(.17,.17,2.68,s*.68,-.05),rect(.012,.012,3.02,s*.68,-.05)],TRIM)
    c = (X1+X2)/2                                   # the lantern
    q = Part(p,c,0.)
    R, a = .98, .98*cos(pi/8)
    rings(q,[eight(R+.05,2.2),eight(R+.05,2.62),eight(R,2.68),eight(R,3.66)],STONE,caps=False)
    rings(q,[eight(R,3.52),eight(R+.1,3.62),eight(R+.12,3.68),eight(R+.12,3.73),eight(R-.02,3.74),eight(.08,4.18)],TRIM)
    for i in range(8):
        e = Part(q,0.,0.,0.,tau*i/8+pi/8)
        e.block(0.,-R,3.1,.13,.13,.92,STONE)
        f = Part(q,0.,0.,0.,tau*i/8)
        lancet(f,0.,-a-.008,2.74,.44,.8,TRIM)
        lancet(f,0.,-a-.018,2.78,.35,.71,'Llum de finestra' if i%2 else 'smoke')
        tracery(f,0.,-a-.026,2.78,.35,.71,.014)
    lathe(q,0.,0.,[(4.14,.07),(4.3,.05),(4.34,.09),(4.4,.09),(4.56,.01)],TRIM,8)
    t = Part(q,-.86,-.62)                           # its stair turret
    rings(t,[eight(.2,2.2),eight(.2,4.)],STONE,caps=False)
    rings(t,[eight(.2,3.92),eight(.25,3.98),eight(.25,4.03),eight(.02,4.42)],TRIM)
    for v,r,h,z in ((0.,.7,1.72,.4),(-1.22,.46,1.36,.26),(1.22,.46,1.36,.26)):         # three round apses
        half = lambda k, w: [(X2+.3+k*cos(b),v+k*sin(b),w) for b in (radians(-90+18*i) for i in range(11))]
        rows = (-.7,r),(h-.1,r),(h,r+.07),(h+.05,r+.07),(h+z,.03)
        for (w0,k0),(w1,k1),m in zip(rows,rows[1:],(STONE,TRIM,TRIM,ROOF)):
            A, B = half(k0,w0), half(k1,w1)
            for i in range(10):
                p.face([A[i],A[i+1],B[i+1],B[i]],m)
        for s in (-1,1):
            f = [(X2-.02,v+s*r,-.7),(X2+.3,v+s*r,-.7),(X2+.3,v+s*r,h),(X2-.02,v+s*r,h)]
            p.face(f if s < 0 else f[::-1],STONE)
        f = [(X2-.02,v-r-.07,h+.05),(X2+.3,v-r-.07,h+.05),(X2+.3,v,h+z),(X2-.02,v,h+z)]
        p.face(f,ROOF)
        f = [(X2-.02,v+r+.07,h+.05),(X2+.3,v+r+.07,h+.05),(X2+.3,v,h+z),(X2-.02,v,h+z)]
        p.face(f[::-1],ROOF)
        for b in (-.9,0.,.9):
            f = Part(p,X2+.3,v,0.,b+pi/2)
            arch(f,0.,-r-.012,.6,.2,.56,.1,TRIM,8)
            arch(f,0.,-r-.022,.64,.12,.48,.06,'Ombra',8)
    q = Part(p,X2+.42,-2.06)                        # a Gothic chapel in the corner
    rings(q,[rect(.42,.34,-.7),rect(.42,.34,1.2)],STONE,caps=False)
    rings(q,[rect(.47,.39,1.2),rect(.47,.39,1.26),rect(.05,.05,1.44)],ROOF)
    lancet(q,0.,-.352,.36,.3,.68,TRIM)
    lancet(q,0.,-.362,.4,.22,.58,'Llum de finestra')
    tracery(q,0.,-.37,.4,.22,.58,.01,TRIM,2)
    for s in (-1,1):
        q.block(s*.42,-.37,.2,.13,.13,1.8,STONE)
        pinnacle(q,s*.42,-.37,1.1,.36,.045)


SEU = -.5,4.4,-.2                                   # x, d and turn. The church points to the east-north-east
p = city_parts()
q = Part(p,SEU[0],SEU[1],TOP,SEU[2])
bell_tower(q,-4.98,-2.02)
cloister(q)
church(q)
p.draw('Seu Vella',0,0,0)

# --- The King's Castle ------------------------------------------------------------------------------------------------
CASTLE = 6.85,7.6,-.1


def suda(p):
    """What is left of the royal castle: one long wall with blind arches, a broken upper edge and a square tower."""
    a, m = 1.65, 'Pedra castell'
    edge = [(-1.65,1.1),(-1.4,1.1),(-1.38,1.3),(-.95,1.3),(-.92,1.18),(-.6,1.2),(-.55,1.42),(.1,1.42),(.12,1.36),(.5,1.36),(.52,1.5),(1.1,1.5),(1.12,1.3),(1.65,1.3)]
    top = lambda u: float(np.interp(u,*zip(*edge)))
    bays = [-1.3+.62*i for i in range(5)]
    arcade(p,lambda u,t,z: (u,-.6+.1*t,z),-a,a,-.6,top,[(u,.21,.16,.66) for u in bays],m,m,n=8,ring=(.05,-.012,'Pedra motllura'),pointed=True)
    p.face([(-a,-.5,-.6),(a,-.5,-.6),(a,-.5,1.1),(-a,-.5,1.1)],'Pedra coberta')
    us = [u for u,_ in edge]
    for u,v in zip(us,us[1:]):                      # the crest of the wall and its back
        p.face([(u,-.6,top(u)),(v,-.6,top(v)),(v,-.34,top(v)),(u,-.34,top(u))],'Pedra coberta')
        p.face([(v,-.34,-.6),(u,-.34,-.6),(u,-.34,top(u)),(v,-.34,top(v))],m)
    for u in [b+.31 for b in bays[:-1]]+[-1.6]:
        p.block(u,-.64,.4,.12,.1,1.9,m)
    for u,z in ((-1.1,.98),(-.05,1.06),(.86,1.1)):
        panel(p,u-.05,u+.05,z,z+.17,-.612,'Ombra')
    back = [(-a,.75,.8),(-.4,.75,1.05),(.3,.75,.9),(a,.75,1.2)]     # the far wall of the hall, seen over the first
    for (u,v,z),(x,y,w) in zip(back,back[1:]):
        p.face([(u,v,-.4),(x,y,-.4),(x,y,w),(u,v,z)],m)
        p.face([(u,v,z),(x,y,w),(x,y+.2,w),(u,v+.2,z)],'Pedra coberta')
    q = Part(p,1.95,-.16)
    rings(q,[rect(.5,.5,-.6),rect(.47,.47,2.05)],m,caps=False)
    rings(q,[rect(.48,.48,1.98),rect(.54,.54,2.04),rect(.54,.54,2.1),rect(.42,.42,2.1),rect(.42,.42,2.)],'Pedra motllura')
    for f,w,out,k in sides(q,1.,1.):
        for i in range(4):
            f.block(-.42+.28*i,-out-.0,2.18,.14,.1,.16,m)
        if k in (0,3):
            lancet(f,0.,-out+.012,.9,.2,.46,'Pedra motllura')
            lancet(f,0.,-out+.002,.93,.13,.38,'Ombra')
            panel(f,-.04,.04,1.55,1.76,-out+.012,'Ombra')
    return q


p = city_parts()
keep = suda(Part(p,CASTLE[0],CASTLE[1],TOP,CASTLE[2]))
x, d, z = keep.spot(0.,.1,2.)
p.vertical(x,d,z,z+1.5,.02,'Esmalt blanc',.012,n=6)
p.vertical(x,d,z+1.5,z+1.56,.032,'Llautó',.02,n=7)
p.draw('Castell del Rei',0,0,0)
SENYERA = 'f6c62f','c8202b','f6c62f','c8202b','f6c62f','c8202b','f6c62f','c8202b','f6c62f'
tricolour('Senyera al castell',x,d,z+1.46,.95,SENYERA,-.12)

# --- Ramparts and slopes ----------------------------------------------------------------------------------------------
group('11  •  El Turó')


def rampart(p, points, z0, z1, batter=.34, thick=.2):
    """A sloping wall with a rounded string course and a parapet. The outside lies to the right of the way."""
    n, rows = len(points), []
    for i,(x,d) in enumerate(points):
        a, b = points[max(0,i-1)], points[min(n-1,i+1)]
        n0, n1 = (np.array([v[1]-u[1],-(v[0]-u[0])]) for u,v in ((a,(x,d)) if i else ((x,d),b),((x,d),b) if i < n-1 else (a,(x,d))))
        n0, n1 = n0/np.hypot(*n0), n1/np.hypot(*n1)
        m = (n0+n1)/max(.35,1+float(n0@n1))
        rows.append([(x+m[0]*o,d+m[1]*o,z) for o,z in ((batter+.24,z0-.9),(batter,z0),(.05,z1-.33),(.11,z1-.31),(.11,z1-.25),(.04,z1-.23),(.02,z1),(-thick,z1),(-thick,z1-.6))])
    for r,s in zip(rows,rows[1:]):
        for j in range(8):
            p.face([r[j],s[j],s[j+1],r[j+1]],'Pedra motllura' if 2 <= j <= 4 or j == 6 else 'Pedra bastió')


def sentry(p, x, d, z):
    """A round sentry box on the tip of a bastion."""
    lathe(p,x,d,[(z-.62,.03),(z-.34,.19),(z-.3,.22),(z-.24,.22),(z-.24,.18),(z+.3,.18)],'Pedra bastió',10)
    lathe(p,x,d,[(z+.3,.23),(z+.35,.23),(z+.46,.17),(z+.56,.05),(z+.68,.012)],'Pedra motllura',10)
    for a in (-pi/2,-pi/2-1.1,-pi/2+1.1):
        q = Part(p,x,d,z,a+pi/2)
        panel(q,-.025,.025,-.06,.16,-.186,'Ombra')


p = city_parts()
rampart(p,HILL[:15],TOP-1.45,TOP+.14,.4)
for i in (2,7,12):                                  # the tips of the three bastions
    x, d = HILL[i]
    sentry(p,x,d+.02,TOP+.18)
for o,x0,x1,h in ((2.,-6.8,1.6,.3),(3.3,-9.2,-.4,.3),(2.2,6.2,11.4,.3)):              # low walls hold the terraces on the slope
    way = [(float(x),front(x,o),float(slope(x,front(x,o)))-.12) for x in np.arange(x0,x1,.7)]
    way = [w for w in way if QUAY.near(*w[:2])[0] > BACK+.35]
    bar(p,way,.13,h,'Pedra bastió')
    bar(p,[(x,d,z+h) for x,d,z in way],.18,.04,'Pedra motllura')
way = [(x,d,float(slope(x,d)),float(street(x,d))) for x,d,_ in QUAY.way(QUAY.cross(-11.5),QUAY.cross(15.5),.5) for x,d in [QUAY.at(QUAY.near(x,d)[1],BACK-.03)[:2]]]
way = [w for w in way if w[2]-w[3] > .06]           # and a wall holds the foot of the hill behind the houses
for (x,d,z,g),(X,D,Z,G) in zip(way,way[1:]):
    if hypot(X-x,D-d) < .8:
        p.face([(x,d,g-.4),(X,D,G-.4),(X,D,Z+.1),(x,d,z+.1)],'Pedra bastió')
        p.face([(x,d,z+.1),(X,D,Z+.1),(X,D+.16,Z+.1),(x,d+.16,z+.1)],'Pedra motllura')
p.draw('Baluards',0,0,0)

# --- The old bridge ---------------------------------------------------------------------------------------------------
group('12  •  Pont Vell')
NEAR, FAR = (-23.4,-30.4), (-13.2,-8.1)              # its ends on this bank and in the town
LONG, COURSE = hypot(FAR[0]-NEAR[0],FAR[1]-NEAR[1]), atan2(FAR[1]-NEAR[1],FAR[0]-NEAR[0])
WIDE, SPANS = .95, 6
deck = lambda u: .1+.36*(1-(2*u/LONG-1)**2)


def old_bridge(p):
    """Flat arches of pale concrete with stone piers, a pavement on both sides and lamps on the parapet."""
    q, span = Part(p,*NEAR,0.,COURSE), LONG/SPANS
    bays = [((i+.5)*span,span/2-.22,-1.6,-.62) for i in range(SPANS)]
    for s in (0,1):                                 # both faces, each seen from its own side
        f = Part(q,LONG*s,0.,0.,pi*s)
        arcade(f,lambda u,t,z: (u,-WIDE+.12*t,z),-.8,LONG+.8,-1.6,lambda u: deck(u)-.02,bays,'Formigó','Formigó',n=12,ring=(.09,-.1,'Motllura'),flat=.52)
    for (c,r,_,k) in bays:                          # the vault between both faces
        line = [(c-r*cos(pi*i/12),k+.52*sin(pi*i/12)) for i in range(13)]
        for (a,z),(b,y) in zip(line,line[1:]):
            q.face([(a,WIDE-.12,z),(b,WIDE-.12,y),(b,.12-WIDE,y),(a,.12-WIDE,z)],'Formigó')
    us = np.linspace(-.8,LONG+.8,40)
    for a,b in zip(us,us[1:]):
        for v0,v1,h,m in ((-.62,.62,0.,'Asfalt'),(-WIDE-.06,-.62,.05,'Vorera'),(.62,WIDE+.06,.05,'Vorera')):
            q.face([(a,v0,deck(a)+h),(b,v0,deck(b)+h),(b,v1,deck(b)+h),(a,v1,deck(a)+h)],m)
        for v in (-.62,.62):
            f = [(a,v,deck(a)),(b,v,deck(b)),(b,v,deck(b)+.05),(a,v,deck(a)+.05)]
            q.face(f[::-1] if v < 0 else f,'Vorera')
        if int(a*2)%2:
            q.face([(a,-.02,deck(a)+.006),(a+.5*(b-a),-.02,deck(a)+.006),(a+.5*(b-a),.02,deck(a)+.006),(a,.02,deck(a)+.006)],'Esmalt blanc')
    for s in (-1,1):
        line = [(float(u),s*(WIDE+.02),deck(u)) for u in us]
        bar(q,[(u,v,z-.1) for u,v,z in line],.14,.2,'Motllura')
        bar(q,[(u,v,z+.34) for u,v,z in line],.05,.035,'Ferro')
        for u in np.arange(-.7,LONG+.7,.42):
            q.vertical(float(u),s*(WIDE+.02),deck(u)+.09,deck(u)+.35,.013,'Ferro',n=4)
    for i in range(1,SPANS):                        # piers with cutwaters
        u = i*span
        rings(q,[[(u-.24,-WIDE-.02,z),(u,-WIDE-.42,z),(u+.24,-WIDE-.02,z),(u+.24,WIDE+.02,z),(u,WIDE+.42,z),(u-.24,WIDE+.02,z)] for z in (-1.7,-.5)],'Pedra moll')
        rings(q,[[(u-.28*k,-WIDE-.04,z),(u,-WIDE-.42*k-.05,z),(u+.28*k,-WIDE-.04,z),(u+.28*k,WIDE+.04,z),(u,WIDE+.42*k+.05,z),(u-.28*k,WIDE+.04,z)] for z,k in ((-.5,1.),(-.42,1.),(-.36,.8))],'Motllura')
        if i%2:
            for s in (-1,1):
                x, d, z = q.spot(u,s*(WIDE+.02),deck(u)+.05)
                lantern(p,x,d,z,1.05,22. if s < 0 and i > 1 else 0.)
    return q


p = city_parts()
bridge = old_bridge(p)
p.draw('Pont Vell',0,0,0)

# --- The town along the quay ------------------------------------------------------------------------------------------
group('13  •  Avinguda de Blondel')
plan, built = Plots(), Random(1268)
TILES = 'Teula roja','Teula vella','Teula clara','Teula bruna','Teula vella','Teula roja'
WALLS = ('Arrebossat crema','Arrebossat ocre','Arrebossat terracota','Arrebossat sorra','Arrebossat blanc','Arrebossat groc','Arrebossat rosa','Arrebossat sorra','Arrebossat crema','Arrebossat ocre')
BLINDS = 'Tela verda','Tela taronja','Tela blanca','Tela verda','Tela groga','Tela vermella'


def awning(f, u, y, z, w, m, out=.2, drop=.12, stripes=0):
    """A blind over a window or a shop."""
    n = max(1,stripes)
    for i in range(n):
        a, b = u-w/2+w*i/n, u-w/2+w*(i+1)/n
        t = m if i%2 == 0 else 'Tela blanca'
        f.face([(a,y-out,z-drop),(b,y-out,z-drop),(b,y,z),(a,y,z)],t)
        f.face([(a,y,z-.01),(b,y,z-.01),(b,y-out,z-drop-.01),(a,y-out,z-drop-.01)],t)
        panel(f,a,b,z-drop-.045,z-drop,y-out-.002,t)


def railing(f, u, y, z, w, out=.15, h=.13):
    """An iron balcony in front of the wall v = y."""
    f.block(u,y-out/2,z-.015,w,out,.03,'Motllura')
    f.block(u,y-out+.01,z+h,w,.014,.014,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.007),y-out/2,z+h,.014,out,.014,'Ferro')
    for i in range(max(3,round(w/.07))+1):
        f.block(u-w/2+.007+(w-.014)*i/max(3,round(w/.07)),y-out+.01,z+h/2,.009,.009,h,'Ferro')


def fine_front(f, w, y, n, g, wall, shops=True, iron=True, blinds=.3, fine=2, frame='Motllura'):
    """Shops below, tall windows with balconies above."""
    m = max(2,round((w-.14)/.42))
    t = (w-.16)/m
    for i in range(m):
        u = (i-(m-1)/2)*t
        if shops:
            panel(f,u-.38*t,u+.38*t,.02,.31,y-.012,'Motllura')
            panel(f,u-.33*t,u+.33*t,.03,.28,y-.022,'Aparador' if (i+n)%4 else 'Fusta')
        else:
            window(f,u,y,.1,.18,.2,frame,1)
        for k in range(1,n):
            z = k*g+.07
            tall = iron and (k+i)%5 != 4
            window(f,u,y,z if tall else z+.07,.17,.27 if tall else .19,frame,1 if tall else fine)
            if tall:
                railing(f,u,y,z-.005,min(.36,.88*t))
            if built.random() < blinds:
                awning(f,u,y-.03,z+.31,min(.3,.8*t),built.choice(BLINDS),.17,.11)
    if shops:
        for i in range(max(1,m//2)):
            if built.random() < .75:
                awning(f,(i-(max(1,m//2)-1)/2)*2*t,y-.03,.38,1.7*t,built.choice(('Tela vermella','Tela verda','Tela blava','Tela groga','Tela taronja')),.3,.1,7)


def terrace_roof(q, a, b, h, wall):
    """A flat roof to live on: parapet, stair house, washing and pots."""
    rings(q,[rect(a,b,h),rect(a,b,h+.16),rect(a-.06,b-.06,h+.16),rect(a-.06,b-.06,h+.03)],wall,caps=False)
    rings(q,[rect(a+.025,b+.025,h+.14),rect(a+.025,b+.025,h+.18),rect(a-.075,b-.075,h+.18)],'Motllura',caps=False)
    q.face(rect(a-.05,b-.05,h+.03),'Rajola')
    u, v = built.uniform(-.4,.4)*a, .3*b
    q.block(u,v,h+.2,.5,.5,.38,wall)
    q.block(u,v,h+.405,.58,.58,.035,'Teula vella')
    panel(q,u-.08,u+.08,h+.04,h+.28,v-.262,'Fusta')
    if built.random() < .6:                         # washing on a line
        s = -1 if u > 0 else 1
        c = [(s*.25*a,-.45*b),(s*.85*a,-.35*b)]
        for x,y in c:
            q.vertical(x,y,h+.03,h+.36,.01,'Ferro',n=4)
        q.tube((*c[0],h+.34),(*c[1],h+.34),.004,'Ferro',n=3)
        for i in range(4):
            x, y = (c[0][j]+(c[1][j]-c[0][j])*(i+.5)/4 for j in (0,1))
            panel(q,x-.05,x+.05,h+.16,h+.335,y,built.choice(('Tela blanca','Tela blava','Tela groga','Tela vermella')))


def house(p, x, d, z, turn, w, l, n, wall, form='teula', shops=True, g=.43, iron=True, blinds=.25, fine=2, tiles=None, flanks=True, back=False):
    """A town house of the 19th or 20th century. Its front looks towards -v."""
    q, a, b, h = Part(p,x,d,z,turn), w/2, l/2, n*g+.1
    tiles = tiles or built.choice(TILES)
    rings(q,[rect(a,b,-.7),rect(a,b,h)],wall,caps=False)
    rings(q,[rect(a+.012,b+.012,-.7),rect(a+.012,b+.012,.07)],'Pedra moll',caps=False)
    if n > 2:
        rings(q,[rect(a+.01,b+.01,g-.02),rect(a+.035,b+.035,g+.01),rect(a+.01,b+.01,g+.05)],'Motllura',caps=False)
    fine_front(q,w,-b,n,g,wall,shops,iron,blinds,fine)
    for s in ((-1,1) if flanks else ()):
        f = Part(q,0.,0.,0.,s*pi/2)
        m = max(1,round(l/.62))
        for k in range(1,n):
            for i in range(m):
                if built.random() < .8:
                    window(f,(i-(m-1)/2)*l/m,-a,k*g+.13,.15,.2,'Motllura',1)
    if form == 'terrat':
        rings(q,[rect(a+.01,b+.01,h-.08),rect(a+.06,b+.06,h-.03),rect(a+.06,b+.06,h),rect(a+.002,b+.002,h+.004)],'Motllura',caps=False)
        terrace_roof(q,a,b,h,wall)
    else:
        rings(q,[rect(a+.01,b+.01,h-.08),rect(a+.07,b+.07,h-.02),rect(a+.07,b+.07,h)],'Motllura',caps=False)
        k = .3*min(w,l)
        if form == 'teula':
            hip(q,w,l,h,k,tiles,.1,steep=1.)
        else:
            gable(q,l,w,h,.32*l,tiles,wall,.08,pi/2)
        q.block(built.uniform(-.6,.6)*a,.4*b,h+.6*k,.16,.14,.5,'Xemeneia')
    return q


def block(p, x, d, z, turn, w, l, n, wall, blind, g=.42):
    """An apartment building of the sixties: long balconies with coloured blinds and a flat roof."""
    q, a, b, h = Part(p,x,d,z,turn), w/2, l/2, n*g+.08
    rings(q,[rect(a,b,-.7),rect(a,b,h)],wall,caps=False)
    m = max(2,round(w/.62))
    t = (w-.2)/m
    for i in range(m):
        u = (i-(m-1)/2)*t
        panel(q,u-.42*t,u+.42*t,.03,.32,-b-.012,'Aparador')
        for k in range(1,n):
            panel(q,u-.36*t,u+.36*t,k*g+.04,k*g+.33,-b-.014,'Motllura')
            for s in (-1,1):
                panel(q,u+s*.17*t-.14*t,u+s*.17*t+.14*t,k*g+.055,k*g+.31,-b-.024,built.choice(GLASS))
            if built.random() < .5:
                awning(q,u,-b-.05,k*g+.36,.82*t,blind,.27,.15)
    for k in range(1,n):
        q.block(0,-b-.15,k*g-.005,w-.06,.3,.05,'Motllura')
        q.block(0,-b-.295,k*g+.085,w-.05,.02,.14,built.choice(('Motllura','smoke')) if k%2 else 'Motllura')
    for s in (-1,1):
        f = Part(q,0.,0.,0.,s*pi/2)
        for k in range(1,n):
            for i in range(max(1,round(l/.7))):
                window(f,(i-(max(1,round(l/.7))-1)/2)*.66,-a,k*g+.12,.2,.19,'Motllura',1)
    terrace_roof(q,a,b,h,wall)
    return q


surface('Escorça clara','b9ad93',.9,texture=('8d8467',(3.,3.,3.),.03))
surface('Esmalt taronja','ee7d2c',.38,.05)
surface('Rajola','c98a66',.86,texture=('a86c4c',(2.4,2.4,2.4),.01))
surface('Xemeneia','cfae8e',.86,texture=('a98a6c',(2.4,2.4,2.4),.01))


def town_hall(p, x, d, turn):
    """La Paeria: a long front of cut stone with a row of windows under three small arches each."""
    q, w, l, h = Part(p,x,d,float(street(x,d)),turn), 4.1, 1.9, 1.95
    a, b, m = w/2, l/2, 'Pedra paeria'
    rings(q,[rect(a,b,-.7),rect(a,b,h)],m,caps=False)
    rings(q,[rect(a+.02,b+.02,-.7),rect(a+.02,b+.02,.1)],'Pedra moll',caps=False)
    for z in (.72,1.58):
        rings(q,[rect(a+.005,b+.005,z-.03),rect(a+.045,b+.045,z),rect(a+.045,b+.045,z+.03),rect(a+.005,b+.005,z+.05)],'Pedra motllura',caps=False)
    for i in range(5):
        u = (i-2)*.8
        r = .2 if i == 2 else .13                   # doors below
        points = lambda k, y: [(u-k,y,0.),(u+k,y,0.),(u+k,y,.34)]+[(u+k*cos(pi*j/12),y,.34+k*sin(pi*j/12)) for j in range(1,12)]+[(u-k,y,.34)]
        q.face(points(r+.07,-b-.03),'Pedra motllura')
        q.face(points(r,-b-.042),'Fusta' if i in (1,2,3) else 'Aparador')
        for j in range(3):                          # the windows of three arches on thin columns
            c = u+(j-1)*.15
            q.face([(c-.075,-b-.012,.86),(c+.075,-b-.012,.86),(c+.075,-b-.012,1.26)]+[(c+.075*cos(pi*e/8),-b-.012,1.26+.075*sin(pi*e/8)) for e in range(1,8)]+[(c-.075,-b-.012,1.26)],'Pedra motllura')
            q.face([(c-.056,-b-.022,.88),(c+.056,-b-.022,.88),(c+.056,-b-.022,1.26)]+[(c+.056*cos(pi*e/8),-b-.022,1.26+.056*sin(pi*e/8)) for e in range(1,
                    8)]+[(c-.056,-b-.022,1.26)],'Llum de finestra' if i%2 else 'smoke')
        for j in (-.5,.5):
            q.vertical(u+j*.15,-b-.034,.88,1.24,.013,'Pedra motllura',n=6)
            q.block(u+j*.15,-b-.034,1.25,.05,.04,.03,'Pedra motllura')
        q.block(u,-b-.03,.845,.52,.07,.03,'Pedra motllura')
        for j in (-1,1):                            # the gallery under the eaves
            panel(q,u+j*.2-.07,u+j*.2+.07,1.68,1.86,-b-.012,'Pedra motllura')
            panel(q,u+j*.2-.05,u+j*.2+.05,1.7,1.84,-b-.022,'Ombra')
    for i in range(27):
        q.block((i-13)*.152,-b-.04,h-.06,.05,.1,.06,'Pedra motllura')
    hip(q,w,l,h,.5,'Teula vella',.12)
    for f,ww,out,k in sides(q,w,l):
        if k in (1,3):
            for i in range(2):
                window(f,(i-.5)*.8,-out,.88,.2,.36,'Pedra motllura',2)
    for i,u in enumerate((-.42,0.,.42)):            # flags over the door
        q.tube((u,-b-.02,.98),(u,-b-.42,1.22),.01,'Esmalt blanc',n=5)
    plan.reserve(x,d,w+.1,l+.1,turn,fixed=True)
    return q


s = QUAY.cross(-7.9)
x, d, a = QUAY.at(s,2.75+.95)
p = city_parts()
hall = town_hall(p,x,d,a)
p.draw('La Paeria',0,0,0)
for i,(u,tones) in enumerate(((-.42,('c8202b','f6c62f','f6c62f','c8202b')),(0.,SENYERA),(.42,('f4f1e8','4d8a5a')))):
    x, d, z = hall.spot(u,-1.35,1.21)
    tricolour('Bandera de la Paeria',x,d,z,.34,tones,pi*(1.5+.06*(i-1)))


def bridge_gate(p, x, d, turn):
    """The arch at the head of the bridge, with two bronze warriors before it."""
    q, m = Part(p,x,d,float(street(x,d)),turn), 'Pedra paeria'
    arcade(q,lambda u,t,z: (u,-.24+.48*t,z),-.86,.86,-.4,1.36,[(0.,.44,0.,.55)],m,m,back=m,ring=(.09,-.03,'Pedra motllura'))
    for s in (-1,1):
        q.face([(s*.86,-.24,-.4),(s*.86,.24,-.4),(s*.86,.24,1.36),(s*.86,-.24,1.36)][::s],m)
        q.block(s*.7,-.27,.62,.16,.08,1.5,'Pedra motllura')
    rings(q,[rect(.86,.24,1.32),rect(.97,.35,1.4),rect(.97,.35,1.46),rect(.8,.18,1.46),rect(.8,.18,1.62),rect(.84,.22,1.62),rect(.84,.22,1.67)],'Pedra motllura')
    q.block(0.,-.55,.1,.46,.3,.3,'Pedra motllura')
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*.09+t*.03,-.55,.25),(s*.08,-.55,.42),.02,'Bronze',n=5)
        q.vertical(s*.08,-.55,.4,.58,.035,'Bronze',.045,n=6)
        q.vertical(s*.08,-.55,.58,.66,.024,'Bronze',.026,n=6)
        q.tube((s*.1,-.56,.55),(s*.2,-.66,.68),.013,'Bronze',n=4)
    plan.reserve(x,d,2.1,1.1,turn,fixed=True)


p = city_parts()
u = bridge.spot(LONG+3.1,0.)
bridge_gate(p,u[0],u[1],COURSE-pi/2)
p.draw('Arc del Pont',0,0,0)
plan.reserve(*bridge.spot(LONG+1.2,0.)[:2],2.4,3.4,COURSE-pi/2,fixed=True)

def frontage(p, x0, x1, row):
    """Houses side by side along the quay between two places."""
    s, end, i = QUAY.cross(x0), QUAY.cross(x1), 0
    while s < end-1.:
        w, n, kind, wall, blind = row[i%len(row)]
        w = min(w,end-s)
        l = 1.9 if kind != 'b' else 2.1
        x, d, a = QUAY.at(s+w/2,2.6+l/2)
        s, i = s+w, i+1
        if kind == '-' or not seen(x,d,2.):
            continue
        plan.reserve(x,d,w,l+.1,a,fixed=True)
        z = float(street(x,d))
        if kind == 'b':
            block(p,x,d,z,a,w-.04,l,n,'Arrebossat '+wall,'Tela '+blind)
        else:
            house(p,x,d,z,a,w-.02,l,n,'Arrebossat '+wall,'terrat' if kind == 't' else 'teula',tiles=TILES[i%6],g=.42+.02*(i%3),blinds=.3)


p = city_parts()
frontage(p,-33.,-20.4,((2.5,7,'b','blanc','verda'),(2.2,6,'t','ocre','verda'),(.7,0,'-','',''),(2.4,8,'b','crema','taronja'),(1.9,5,'h','terracota',''),(1.8,5,'t','crema',''),(1.7,4,'h','ocre','')))
frontage(p,-20.3,-14.9,((1.7,3,'h','sorra',''),(1.8,3,'t','rosa',''),(1.9,3,'h','crema','')))
frontage(p,-5.75,11.6,((1.7,4,'h','ocre',''),(1.5,4,'t','crema',''),(1.8,4,'h','terracota',''),(.6,0,'-','',''),(1.6,4,'t','sorra',''),(1.7,4,'h','blanc',''),(1.5,4,'h','groc',''),
        (1.8,5,'t','rosa',''),(1.6,4,'h','ocre',''),(.6,0,'-','',''),(1.8,4,'t','crema',''),(1.7,5,'h','terracota',''),(1.6,4,'t','groc','')))
frontage(p,11.7,37.,((2.2,6,'b','blanc','verda'),(1.9,5,'t','ocre',''),(2.4,7,'b','crema','taronja'),(2.1,6,'t','sorra',''),(.7,0,'-','',''),(2.5,8,'b','gris','verda'),(2.2,7,'b','blanc','blanca'),
        (2.,6,'t','terracota',''),(2.4,8,'b','sorra','taronja'),(2.3,7,'b','crema','verda')))
p.draw('Cases del passeig',0,0,0)

# --- Streets behind the front -----------------------------------------------------------------------------------------
group('14  •  El nucli antic')
plan.reserve(-16.9,-.2,4.2,4.,.1,fixed=True)       # the new cathedral and its square
plan.reserve(-12.2,2.2,2.6,2.8,.1,fixed=True)       # Sant Llorenç
homes = []


def place(x, d, a, w, l, row, gap):
    """Remember a house where the ground is free."""
    out = float(beyond(x,d,HILL))
    if d > EDGE-.8 or QUAY.near(x,d)[0] < 3.4 or out < 3.7 or not seen(x,d,1.8) or not plan.fits(x,d,w-.02+gap,l+.06+gap,a):
        return False
    plan.reserve(x,d,w-.02,l+.06,a,fixed=True)
    tall = (4,5,5,6) if x > 14. else (3,4,4,3)
    homes.append((row,x,d,a,w,l,2 if out < 5. else built.choice(tall)))
    return True


for row in range(9):
    s, o = 0., 2.75+1.8+1.75+2.55*row
    while s < QUAY.long-.4:
        w = built.choice((1.4,1.6,1.8,2.,2.3))
        x, d, a = QUAY.at(s+w/2,o)
        if not place(x,d,a+built.uniform(-.04,.04),w,built.uniform(1.7,2.),row,0.):
            s += .3
            continue
        s += w+(.45 if built.random() < .22 else .02)
for o in np.arange(5.,22.,.5):                      # smaller houses in what is left over
    for s in np.arange(.5,QUAY.long-.4,.5):
        x, d, a = QUAY.at(float(s),float(o))
        for w,l in ((1.8,1.6),(1.3,1.45)):
            if place(x,d,a,w,l,3,.2):
                break
for row in range(9):
    p = city_parts()
    for r,x,d,a,w,l,n in homes:
        if r == row:
            ground = float(slope(x,d)) if beyond(x,d,HILL) < 5.3 else float(street(x,d))
            house(p,x,d,ground-.05,a,w,l,n,built.choice(WALLS),built.choice(('teula','teula','teulada','terrat')),False,.42,False,.0,1)
    if p.vs:
        p.draw(f'Nucli antic • filera {row+1}',0,0,0)


def new_cathedral(p, x, d, turn):
    """The baroque cathedral: three tall gates between pilasters and two towers of unequal height."""
    q, m = Part(p,x,d,float(street(x,d)),turn,1.16), 'Pedra paeria'
    rings(q,[rect(1.3,1.5,-.7,0.,1.3),rect(1.3,1.5,2.1,0.,1.3)],m,caps=False)
    gable(q,2.6,3.,2.1,.55,'Teula vella',m,.05,0.,0.,1.3)
    q.block(0.,-.3,1.,1.96,.34,3.4,m)               # the gate front
    for u in (-.92,-.32,.32,.92):
        q.block(u,-.5,1.1,.14,.09,2.2,'Pedra motllura')
    for u in (-.62,0.,.62):
        r = .2 if u else .23
        for k,y,t in ((r+.05,-.485,'Pedra motllura'),(r,-.5,'Ombra')):
            q.face([(u-k,y,0.),(u+k,y,0.),(u+k,y,1.18)]+[(u+k*cos(pi*j/12),y,1.18+k*sin(pi*j/12)) for j in range(1,12)]+[(u-k,y,1.18)],t)
        for j in range(5):
            q.block(u+(j-2)*.075,-.515,.6,.012,.012,1.2,'Ferro')
    rings(q,[rect(1.,.2,2.2,0.,-.4),rect(1.08,.28,2.28,0.,-.4),rect(1.08,.28,2.36,0.,-.4),rect(1.,.2,2.36,0.,-.4),rect(1.,.2,2.52,0.,-.4)],'Pedra motllura')
    q.face([(-.42,-.62,2.52),(.42,-.62,2.52),(.3,-.62,2.78),(0.,-.62,2.96),(-.3,-.62,2.78)],'Pedra motllura')
    q.tube((0.,-.6,2.72),(0.,-.65,2.72),.12,m,n=12)
    for u,h in ((-1.28,3.35),(1.28,2.75)):
        t = Part(q,u,-.2)
        rings(t,[rect(.42,.42,-.7),rect(.42,.42,h)],m,caps=False)
        for z in (1.3,2.2,h-.08):
            rings(t,[rect(.425,.425,z-.03),rect(.48,.48,z),rect(.48,.48,z+.04),rect(.425,.425,z+.07)],'Pedra motllura',caps=False)
        for f,w,out,k in sides(t,.84,.84):
            arch(f,0.,-out-.01,h-.78,.34,.62,.17,'Pedra motllura',8)
            arch(f,0.,-out-.02,h-.75,.25,.54,.125,'Ombra',8)
            window(f,0.,-out,1.55,.15,.26,'Pedra motllura',1)
        rings(t,[rect(.44,.44,h),rect(.44,.44,h+.08),rect(.3,.3,h+.1),rect(.3,.3,h+.24),rect(.03,.03,h+.5)],'Pedra coberta')
        for s in (-1,1):
            for v in (-1,1):
                pinnacle(t,s*.38,v*.38,h+.08,.26,.04)


p = city_parts()
new_cathedral(p,-16.9,-.7,.1)
p.draw('Catedral Nova',0,0,0)
p = city_parts()                                    # Sant Llorenç with its eight-sided tower
q = Part(p,-12.2,2.4,float(street(-12.2,2.4)),.15)
rings(q,[rect(1.,.7,-.7),rect(1.,.7,1.5)],'Pedra daurada',caps=False)
gable(q,1.4,2.,1.5,.4,'Pedra coberta','Pedra daurada',.05,pi/2)
for i in range(3):
    lancet(q,(i-1)*.6,-.712,.5,.22,.7,'Pedra motllura')
    lancet(q,(i-1)*.6,-.722,.53,.14,.6,'Ombra')
    q.block((i-1)*.6+.3,-.76,.5,.1,.14,1.4,'Pedra daurada')
rings(q,[eight(.36,-.7,-1.05,-.5),eight(.36,3.1,-1.05,-.5)],'Pedra daurada',caps=False)
for z in (1.5,2.2,3.08):
    rings(q,[eight(.36,z-.03,-1.05,-.5),eight(.41,z,-1.05,-.5),eight(.41,z+.04,-1.05,-.5),eight(.36,z+.07,-1.05,-.5)],'Pedra motllura',caps=False)
rings(q,[eight(.4,3.12,-1.05,-.5),eight(.03,3.62,-1.05,-.5)],'Pedra coberta')
for i in range(8):
    f = Part(q,-1.05,-.5,0.,tau*i/8)
    lancet(f,0.,-.36*cos(pi/8)-.008,2.4,.16,.52,'Pedra motllura')
    lancet(f,0.,-.36*cos(pi/8)-.016,2.42,.11,.45,'Ombra')
p.draw('Sant Llorenç',0,0,0)

# --- The town beyond, the plain and the mountains ---------------------------------------------------------------------
group('30  •  La plana i el Pirineu')
far = bd.City('Balàfia i la plana',917,near=16.,start=14.6,far=100.,top=HORIZON,level=float(street(0.,15.)),turn=.27,shrink=.38,cell=(8.4,6.6),storey=.4,pitch=.34,street=.42,haze=(.04,.38),paint=60.)

for u,top,h,turn,head in ((-17.6,.4555,1.9,.5,'pyramid'),(-9.8,.4475,1.7,-.6,'pyramid'),(6.1,.4475,1.6,.6,'spire'),(13.4,.4525,1.9,-.5,'pyramid'),
        (20.4,.4465,1.7,.6,'pyramid')):       # villages with bell towers
    far.put(bd.church(h,1,wall='stone',cap='redtile',head=head,clock=False),*far.spot(u,top),turn,name='Campanar',flood=.2)
far.river([(-52.,33.5),(-24.,31.5),(-6.,33.),(12.,36.5),(30.,38.),(54.,43.)],.7,drop=.12,trees=False)          # a canal between the fields


def kinds(x, d):
    r = built.random()
    if d < 21.:
        return 'quarter' if r < .7 else 'old' if r < .92 else 'park'
    if d < 27.:
        return 'old' if r < .3 else 'villas' if r < .7 else 'field'
    return 'field' if r < .86 else 'copse' if r < .91 else 'villas'


far.fill(kinds=kinds,where=lambda x,d: d > EDGE+.3,roofs=('b0694a','a05b42','bd7d57','8f523b'),walls=('f0e2c8','e6cda0','dfae88','f4ecdf','d9b98c'),roof=('hip','flat','flat'),rise=.17,cypress=.1,pines=.12,
         floors=(2,3,3),leafy=1.1,lamps=5,lit=.3,crops=('86a04a','a9b858','f4b3a6','74944a','dcc684','f7c6b4','8fa852','eda596'),paving='b8a88c')
bd.mountains('Pirineus',[(-40,.4),(-24,.5),(-12,.6),(-4,.7),(1,1.),(4,1.6),(6.2,2.1),(7.6,1.8),(9.2,2.5),(10.6,2.),(12.4,2.8),(14.2,2.3),(16.4,3.),(18.4,2.4),(20.6,2.8),(23,2.2),(27,2.6),
        (40,1.6)],d=226.,foot=HORIZON-.002,haze=.42,sky=.2,snow=1.05,rugged=1.,seed=31)
bd.mountains('Serra de Guara',[(-40,.5),(-26,.7),(-18,1.),(-12,1.25),(-8,1.45),(-5,1.2),(-1,.9),(4,.6),(12,.5),(40,.4)],d=212.,foot=HORIZON-.0015,haze=.55,sky=.22,rugged=.6,seed=32,detail=.7)
bd.mountains('Montsec',[(-40,-.3),(-2,-.2),(3.4,.3),(4.6,1.),(6.,1.2),(8.6,1.24),(10.8,1.3),(11.7,1.2),(12.1,.5),(12.6,1.25),(15.2,1.4),(18.2,1.36),(19.1,1.2),(19.5,.5),(20.,1.2),(23.,1.3),(28.,1.1),
        (40,.8)],d=196.,foot=HORIZON-.001,haze=.2,sky=.1,rugged=.75,rock=('d6c3a6','a08970'),cover=('74805a','9a976c'),treeline=.55,seed=33)
bd.hills('Secans',[(-40,.5),(-28,.65),(-20,.5),(-14,.62),(-9,.42),(-4,.5),(1,.3),(6,.42),(12,.3),(18,.5),(24,.42),
        (40,.6)],d=160.,foot=HORIZON,haze=.22,sky=.08,woods=('8d8759','b8a673'),rugged=.35,seed=34,detail=.7,canopy=.03)

# --- Plants -----------------------------------------------------------------------------------------------------------
group('20  •  Arbres i flors')
grow, up = Random(1149), xyz(0,0,1)-xyz(0,0,0)
leaves = Batch([foliage('Fulla '+h,h) for h in ('3a5a2e','55813a','7ba447','a5c463', '4a6f3c','6b9449','93b45a','bdd176', '1f382a','2b4b33','3c6340','507b4b', '34502f','48693a','62853f','809d50',
                                                '6a8a45','93a852','bdb76c','d3c684', 'c4708a','ee9db1','f8c0cb','fde2e6')])
petals = Batch([foliage('Flor '+h,h) for h in ('4f7a3e','d8392f','fbf4e6','f4c445','8f63b0','f08a52','f3b2bf')])
wood = city_parts()
PLATAN, XOP, XIPRER, PI, CANYA, PRESSEC = (0,1,2,3), (4,5,6,7), (8,9,10,11), (12,13,14,15), (16,17,18,19), (20,21,22,23)
ROSELLA, MARGARIDA, GINESTA, LILA, TARONJA, ROSA = range(1,7)


def tuft(p, r, h, tones, n, leaf=1.):
    """Leaves round the end of a twig, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+grow.uniform(-.4,.4), grow.uniform(-.8,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+out*r*sqrt(1-.8*u*u)+up*h*u
        b = p.lerp(e,1.08-leaf)
        m, t = b.lerp(e,.52)+up*.1*h*leaf, side*r*leaf*grow.uniform(.21,.34)
        leaves.face([b,m-t,e,m+t],grow.choice(tones[1:] if u > .15 else tones[:2]))
        for _ in range(3):
            q = p.lerp(e,grow.uniform(.35,1.05))
            s = q+(out*.3+side*grow.choice((-.42,.42))+up*grow.uniform(-.3,.24))*r*leaf
            w = (s-q).cross(up).normalized()*r*leaf*grow.uniform(.1,.17)
            m = q.lerp(s,.6)+up*.05*r*leaf
            leaves.face([q,m-w,s,m+w],grow.choice(tones[1:] if u > -.1 else tones[:2]))


def heart(x, d, z, r, h, tone):
    """The shaded inside of a crown, a dented ball under the leaves."""
    rows = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (grow.uniform(.84,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(rows,rows[1:]):
        for i in range(9):
            leaves.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],tone)
    leaves.face(rows[-1],tone)
    leaves.face(rows[0][::-1],tone)


def tree(x, d, z, h, tones=PLATAN, wide=1., twigs=22, n=7, leaf=.9, trunk=.3, bark='Bark'):
    """A broadleaf tree. The plane trees by the viewer get more twigs."""
    span = TreeSpan(x,d,z,leaves,wood)
    wood.tube((x,d,z-.12),(x,d,z+.44*h),.032*h,bark,.018*h,7)
    heart(x,d,z+h*(trunk+.95)/2,.19*h*wide,.225*h*(1.2-trunk)/.86,tones[0])
    for j in range(twigs):
        t, a = (j+.5)/twigs, 2.4*j+grow.uniform(-.2,.2)
        w = wide*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(trunk+(.86-trunk)*t)
        if j%3 == 0:
            wood.tube((x,d,z+.36*h),c,.011*h,bark,.004*h,4)
        k = h*grow.uniform(.16,.2)*(18/twigs)**.36
        tuft(xyz(*c),k*wide,k,tones,n,leaf)
    span.finish()


def spire(x, d, z, h, tones=XIPRER, wide=.13, twigs=13, n=5):
    """A narrow tree: a cypress, or a poplar when it is a little wider."""
    span = TreeSpan(x,d,z,leaves,wood)
    wood.tube((x,d,z-.1),(x,d,z+.2*h),.022*h,'Bark',.016*h,5)
    heart(x,d,z+.52*h,(.72 if tones is XIPRER else .55)*wide*h,.44*h,tones[0 if tones is XIPRER else 1])
    for j in range(twigs):
        t, a = (j+.5)/twigs, 2.4*j
        w = wide*h*.8*sin(pi*(.12+.84*t))**.8
        tuft(xyz(x+.7*w*cos(a),d+.7*w*sin(a),z+h*(.1+.86*t)),.62*w+.025*h,.11*h,tones,n,1.)
    span.finish()


def pine(x, d, z, h, wide=1.):
    """A stone pine with a flat crown on a bare trunk."""
    span = TreeSpan(x,d,z,leaves,wood)
    wood.tube((x,d,z-.1),(x+.04*h,d,z+.72*h),.03*h,'Bark',.018*h,6)
    R = .34*h*wide
    heart(x+.04*h,d,z+.8*h,.78*R,.12*h,PI[0])
    for j in range(17):
        a, r = 2.4*j, R*sqrt((j+.5)/17)
        c = x+.04*h+r*cos(a), d+r*sin(a), z+h*(.9-.13*(r/R)**2)
        if j%3 == 2:
            wood.tube((x+.03*h,d,z+.56*h),(c[0],c[1],c[2]-.04*h),.012*h,'Bark',.005*h,4)
        tuft(xyz(*c),.36*R,.085*h,PI,6,.95)
    span.finish()


def peach(x, d, z, h, twigs=13, n=6):
    """A peach tree in bloom: short trunk, spreading branches and hardly a leaf."""
    span = TreeSpan(x,d,z,leaves,wood)
    wood.tube((x,d,z-.08),(x,d,z+.26*h),.045*h,'Bark',.036*h,6)
    for i in range(5):
        a = tau*i/5+grow.uniform(-.3,.3)
        wood.tube((x,d,z+.24*h),(x+.3*h*cos(a),d+.3*h*sin(a),z+.66*h),.024*h,'Bark',.008*h,4)
    heart(x,d,z+.6*h,.24*h,.15*h,PRESSEC[1])
    for j in range(twigs):
        t, a = (j+.5)/twigs, 2.4*j+grow.uniform(-.2,.2)
        r = .4*h*sqrt(t)
        tuft(xyz(x+r*cos(a),d+r*sin(a),z+h*(.86-.36*t*t)*grow.uniform(.93,1.05)),.2*h,.18*h,PRESSEC,n,.95)
    span.finish()


def bush(x, d, z, r, tones=PLATAN, n=6, flowers=None):
    span = TreeSpan(x,d,z,leaves,wood)
    heart(x,d,z+.4*r,.72*r,.5*r,tones[0])
    for j in range(8):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/8)
        tuft(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grow.uniform(.7,1.)),.44*r,.38*r,tones,n,.86)
        if flowers and j%2 == 0:
            flower(x+1.15*w*cos(a),d+1.15*w*sin(a),z+r*(1.32-.9*(w/r)**2),grow.choice(flowers),.1)
    span.finish()


def flower(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = grow.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(petals.fs)//2%7))
    petals.face([q-s*1.1-up*.014,q-t*.8,q+s*1.1+up*.014,q+t*.8],0)          # tilted, so that neighbours never share a plane
    q = q+up*grow.uniform(.03,.06)
    petals.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+up*.02,q-s*.5+t*.62+up*.02],m)


def drift(x, d, high, count, m, k=.06, wide=(.5,.28), free=None):
    """Meadow flowers in a loose drift."""
    for _ in range(count):
        a, b = x+grow.gauss(0.,wide[0]), d+grow.gauss(0.,wide[1])
        if free is None or free(a,b):
            flower(a,b,float(high(a,b)),m if isinstance(m,int) else grow.choice(m),k*grow.uniform(.8,1.2))


def reeds(x, d, z, n=12, h=.55, wide=(.24,.14)):
    """Reeds and cane at the water's edge, some with a pale plume."""
    for i in range(n):
        a, l = grow.uniform(0.,tau), h*grow.uniform(.55,1.15)
        q = xyz(x+grow.uniform(-1.,1.)*wide[0],d+grow.uniform(-1.,1.)*wide[1],z)
        s, t = xyz(cos(a),sin(a),0)*.026, xyz(-sin(a),cos(a),0)*grow.uniform(-.12,.12)
        leaves.face([q-s,q+s,q+t+up*l],grow.choice(CANYA[:3]))
        if i%4 == 0:
            e = q+t+up*l
            leaves.face([e-up*.12-s*.9,e-up*.03+s*.9,e+up*.1],CANYA[3])


# --- Trees on the hill and along the quay -----------------------------------------------------------------------------
hill = lambda x, d: TOP if beyond(x,d,HILL) < .1 else float(slope(x,d))
for x,o,h in ((-8.6,1.,1.25),(-8.1,1.5,1.05),(-6.2,1.05,1.35),(-5.8,.8,1.6),(-5.35,1.2,1.2),(-3.1,.8,1.3),(-2.75,1.1,1.05),(.2,.85,1.45),(.55,1.2,1.15),(5.9,.8,1.35),(6.3,.75,1.6),(6.75,1.05,1.2),
        (9.9,.8,1.45),(10.35,1.,1.2),(12.4,1.,1.2)):
    d = front(x,o) if x < 12. else 1.6              # cypresses along the foot of the ramparts
    spire(x,d,hill(x,d)-.03,h)
for x,o,h in ((-7.3,1.9,1.),(-4.3,2.3,1.1),(-1.4,1.9,1.15),(2.2,1.5,.95),(7.9,1.6,1.1),(11.4,1.7,1.05)):
    d = front(x,o)
    pine(x,d,hill(x,d)-.03,h,1.15)
for i in range(26):                                 # rosemary and broom on the slope
    x, o = grow.uniform(-9.,12.), grow.uniform(1.,3.)
    d = front(x,o)
    if QUAY.near(x,d)[0] > BACK+.25:
        bush(x,d,hill(x,d)-.03,grow.uniform(.16,.3),grow.choice((XIPRER,PI,XOP)),5,grow.choice((None,(GINESTA,),None)))
for x,d,h in ((-8.5,4.1,1.75),(-8.1,4.9,1.5),(-7.9,3.2,1.35),(4.5,1.15,1.25),(4.95,1.6,1.5),(10.3,2.7,1.5),(10.7,3.4,1.8),(11.1,4.3,1.45)):
    spire(x,d,TOP-.02,h)
for x,d,h in ((-7.4,7.6,1.7),(-6.2,8.8,1.6),(5.2,9.7,1.75),(6.2,9.9,1.5),(10.8,7.6,1.9),(11.1,6.2,1.6),(5.9,4.3,1.3),(8.6,4.4,1.25)):
    pine(x,d,TOP-.02,h,1.1)
WALK = Line([(-7.9,3.5),(-6.9,1.6),(-4.2,2.),(.3,1.55),(3.,.15),(4.6,.35),(6.4,2.2),(9.4,2.6),(9.9,5.4),(9.6,6.3)])
p = city_parts()                                    # a sandy walk between the church and the wall
ribbon(p,WALK.way(0.,None,.4),-.32,.32,'Sauló',TOP+.045,.1)
p.draw('Gravel',0,0,0)
for x,h in ((-31.,1.5),(-27.8,1.4),(-24.6,1.5),(-21.6,1.4),(-18.9,1.25),(-10.6,1.25),(-3.6,1.15),(-1.2,1.2),(1.4,1.15),(3.8,1.25),(6.3,1.2),(8.7,1.2),(11.4,1.35),(14.,1.45),(16.6,1.4),(19.2,1.5),
        (22.,1.45),(25.,1.5),(28.,1.5)):
    x, d, _ = QUAY.at(QUAY.cross(x),.95)            # plane trees on the quay
    tree(x,d,.03,h,PLATAN,1.05,14,6,1.)
for x,o,h,t in ((-29.,-.85,1.7,XOP),(-26.4,-1.,1.9,XOP),(-20.4,-.9,1.5,XOP),(-9.4,-.95,1.15,XOP),(-8.6,-.8,1.4,XOP),(10.2,-.9,1.5,XOP),(10.9,-.8,1.8,XOP),(11.7,-.95,1.55,XOP),(15.4,-.9,1.7,XOP),
        (16.1,-.8,2.,XOP),
        (16.9,-.95,1.7,XOP),(17.8,-.85,1.9,XOP),(23.4,-.9,1.8,XOP),(24.3,-.8,2.1,XOP)):
    s = QUAY.cross(x)                               # poplars on the lower bank
    x, d, _ = QUAY.at(s,o)
    spire(x,d,-.6,1.2*h,t,.2,16,7)
for i in range(64):                                 # reeds and bushes along the far waterline
    s = grow.uniform(.5,QUAY.long-.5)
    x, d, _ = QUAY.at(s,grow.uniform(-1.32,-.98))
    if seen(x,d,1.5) and not -15.5 < x < -11.6:
        reeds(x,d,-.86,grow.choice((9,12,15)),grow.uniform(.3,.5),(.34,.1))
        if i%4 == 0:
            x, d, _ = QUAY.at(s+.7,-.62)
            bush(x,d,-.55,grow.uniform(.18,.32),grow.choice((XOP,PLATAN)),5)

# --- People and things ------------------------------------------------------------------------------------------------
group('21  •  Aplec del Caragol')
folk, BIG = Random(527), 1.26                     # the festival is drawn larger than the town, or a phone would not show it
TROUSERS, SKIN = ('2f3b52','4a4440','566068','7a6a55','36404a','8a5a44'), ('e2ad88','cf9870','b27a55','efc3a0')
PENYES = (('d8382c','Tela vermella'),('f2b632','Tela groga'),('2f8f5b','Tela verda'),('2f72b8','Tela blava'),('ee7d2c','Tela taronja'),('8a58a8','Tela lila'))
surface('Vi','7d1f33',.25)
surface('Flama','ffb03a',.6,0,None,2.4)


def person(q, u, v, z, shirt, pose='stands', a=None, h=.62, hat=None, trousers=None):
    """Someone who looks towards -v after a turn by a. Seated people have z at the seat."""
    f = Part(q,u,v,z,folk.uniform(0.,tau) if a is None else a,h/.5)
    cloth, skin, low = trousers or folk.choice(TROUSERS), folk.choice(SKIN), .22
    seated = pose in ('sits','toasts')
    if seated:
        low = .015
        for s in (-1,1):
            f.tube((s*.036,.01,.035),(s*.046,-.14,.045),.028,cloth,.024,4)
            f.tube((s*.046,-.14,.045),(s*.046,-.15,-.13),.021,cloth,n=4)
    else:
        k = folk.uniform(.02,.045)
        for s in (-1,1):
            f.tube((s*.036,s*k,0.),(s*.026,0.,.25),.02,cloth,.029,4)
    f.vertical(0.,0.,low,low+.17,.047,shirt,.062,n=6)
    f.vertical(0.,0.,low+.17,low+.2,.062,shirt,.024,n=6)
    f.vertical(0.,-.004,low+.195,low+.29,.031,skin,.039,n=6)
    f.vertical(0.,.007,low+.25,low+.302,.044,hat or folk.choice(HAIR),.03,n=6)
    for s in (-1,1):
        if pose == 'cheers' or pose in ('drinks','toasts') and s > 0:
            hand = (s*.085,-.05,low+.34)
        elif pose == 'works':
            hand = (s*.035,-.16,low+.1)
        elif pose == 'plays':
            hand = (s*.03,-.13,low+.2)
        else:
            hand = (s*.05,-.14,low+.1) if seated else (s*.088,-.02,low+.01)
        f.tube((s*.06,0.,low+.17),hand,.019,skin if pose == 'cheers' else shirt,.012,3)
    if pose in ('drinks','toasts'):
        f.vertical(.085,-.05,low+.34,low+.4,.014,'Vi',.024,n=5)
    return f


def long_table(p, x, d, z, a, n, shirts, rows=(1,-1), k=BIG):
    """A long table between two benches, with pans of snails, bread and wine."""
    q, L = Part(p,x,d,z,a,k), .4*n+.16
    q.block(0.,0.,.287,L,.4,.022,'Tauló')
    q.block(0.,0.,.302,L-.06,.33,.008,'Tela blanca')
    ends = np.linspace(-L/2+.16,L/2-.16,max(2,round(L/.9)))
    for u in ends:
        q.block(float(u),0.,.14,.035,.3,.27,'Fusta')
    for s in rows:
        q.block(0.,s*.38,.168,L,.14,.022,'Tauló')
        for u in ends:
            q.block(float(u),s*.38,.08,.035,.11,.155,'Fusta')
        for i in range(n):
            if folk.random() < .92:
                person(q,(i-(n-1)/2)*.4+folk.uniform(-.03,.03),s*.39,.18,folk.choice(shirts),'toasts' if folk.random() < .22 else 'sits',(0. if s > 0 else pi)+folk.uniform(-.2,.2),folk.uniform(.46,.54))
    for i in range(n):
        u = (i-(n-1)/2)*.4+.05
        if i%3 == 1:
            lathe(q,u,0.,[(.307,.09),(.33,.13),(.33,.115),(.322,.11)],'Ferro',10)
            q.vertical(u,0.,.318,.336,.11,'Cargol',.07,n=9)
        else:
            q.block(u,.04,.324,.13,.055,.036,'Pa')
        q.vertical(u+.17,-.06,.306,.36,.02,'Vi',.012,n=5)
        for s in (-1,1):
            q.vertical(u-.06,s*.12,.306,.314,.045,'Esmalt blanc',.05,n=7)


def pennant(q, u, v, z, m, k=1.):
    """A small flag on a tent."""
    q.vertical(u,v,z,z+.3*k,.011,'Esmalt blanc',n=4)
    q.face([(u,v,z+.14*k),(u+.27*k,v,z+.22*k),(u,v,z+.3*k)],m)


def tent(p, x, d, z, a, w, l, m, shirts, eave=1., rise=.62, tables=2, watt=0., k=1.22):
    """A striped marquee, open towards the viewer, with its club at long tables."""
    q, b, n = Part(p,x,d,z,a,k), l/2, 2*round(w/.62)+1
    for i in range(n):
        u0, u1, t = -w/2+w*i/n, -w/2+w*(i+1)/n, m if i%2 == 0 else 'Tela blanca'
        for s in (-1,1):
            f = [(u0,s*b,eave),(u1,s*b,eave),(u1,0.,eave+rise),(u0,0.,eave+rise)]
            q.face(f if s < 0 else f[::-1],t)
            y = s*(b+.006)
            f = [(u0,y,eave-.1),((u0+u1)/2,y,eave-.18),(u1,y,eave-.1),(u1,y,eave+.004),(u0,y,eave+.004)]
            q.face(f if s < 0 else f[::-1],t)
    q.face([(-w/2,b-.03,0.),(w/2,b-.03,0.),(w/2,b-.03,eave),(-w/2,b-.03,eave)],'Tela blanca')
    q.face([(w/2,b-.018,0.),(-w/2,b-.018,0.),(-w/2,b-.018,eave),(w/2,b-.018,eave)],'Tela blanca')
    for s in (-1,1):
        for u,t,e in ((s*w/2,m,s),(s*(w/2-.014),'Tela blanca',-s)):
            f = [(u,-b,eave-.1),(u,b,eave-.1),(u,b,eave),(u,0.,eave+rise-.006),(u,-b,eave)]
            q.face(f if e > 0 else f[::-1],t)
        for v in (-b,b):
            q.vertical(s*(w/2-.02),v*.985,0.,eave,.024,'Esmalt blanc',n=5)
            q.tube((s*w/2,v,eave-.02),(s*(w/2+.3),v*1.2,0.),.007,'Fosca',n=3)
        pennant(q,s*(w/2-.04),0.,eave+rise-.02,PENYES[folk.randrange(6)][1])
    q.vertical(0.,-b*.985,0.,eave,.02,'Esmalt blanc',n=5)
    for i in range(tables):
        long_table(q,folk.uniform(-.08,.08),b-.72-.98*i,0.,0.,int((w-.5)/.4),shirts,k=1.)
    if watt:
        lights.append((q.spot(0.,-.2,eave-.12),watt,'ffc98a'))
    return q


def pavilion(p, x, d, z, r, m, eave=1., rise=.95, n=14, watt=0.):
    """A round tent with a peaked roof that sweeps up to its flag."""
    q = Part(p,x,d,z,folk.uniform(0.,.4),1.2)
    ring = lambda k, h: [(k*r*cos(tau*i/n),k*r*sin(tau*i/n),h) for i in range(n)]
    rows = ring(1.,eave), ring(.52,eave+.34*rise), ring(.2,eave+.68*rise), ring(.012,eave+rise)
    for i in range(n):
        j, t = (i+1)%n, m if i%2 else 'Tela blanca'
        for a,b in zip(rows,rows[1:]):
            q.face([a[i],a[j],b[j],b[i]],t)
        (u,v,h), (x1,y1,_) = ring(1.004,eave)[i], ring(1.004,eave)[j]
        q.face([(u,v,h-.1),((u+x1)/2,(v+y1)/2,h-.18),(x1,y1,h-.1),(x1,y1,h),(u,v,h)],t)
        if i%2:
            q.vertical(.97*r*cos(tau*i/n),.97*r*sin(tau*i/n),0.,eave,.02,'Esmalt blanc',n=5)
    pennant(q,0.,0.,eave+rise-.03,m,1.3)
    if watt:
        lights.append((q.spot(0.,0.,eave-.1),watt,'ffc98a'))
    return q


def fire(name, p, x, d, z, r=.44, cook=1., smoke=0., a=0.):
    """A large round pan of snails over an open fire, stirred by a cook with a long spoon."""
    q = Part(p,x,d,z,a,BIG)
    for i in range(9):
        t = tau*i/9
        q.vertical(.92*r*cos(t),.92*r*sin(t),-.02,folk.uniform(.05,.08),.085,'Còdols',.06,n=6)
    for t in (.3,1.4,2.5):
        q.tube((-.8*r*cos(t),-.8*r*sin(t),.05),(.8*r*cos(t),.8*r*sin(t),.075),.032,'Fusta',n=5)
    q.vertical(0.,0.,.0,.045,.7*r,'Brasa',.5*r,n=9)
    for i in range(9):
        t, k = tau*i/9+.2, .62*r+.05*(i%2)
        q.vertical(k*cos(t),k*sin(t),.03,folk.uniform(.15,.24),.05,'Flama' if i%3 else 'Brasa',.004,n=5)
    for i in range(3):
        t = tau*i/3+.5
        q.tube((1.02*r*cos(t),1.02*r*sin(t),0.),(.9*r*cos(t),.9*r*sin(t),.3),.018,'Ferro',n=4)
    lathe(q,0.,0.,[(.25,.8*r),(.27,r),(.35,1.1*r),(.35,1.05*r),(.31,1.02*r)],'Ferro',18)
    q.vertical(0.,0.,.3,.328,1.02*r,'Cargol',.98*r,n=18)
    for i in range(17):
        t, k = 2.4*i, .88*r*sqrt((i+.4)/17)
        q.vertical(k*cos(t),k*sin(t),.322,.362,.052,('Closca','Cos de cargol','Cargol','Closca')[i%4],.016,n=5)
    for s in (-1,1):
        pipe(q,[(s*1.08*r,-.09,.345),(s*1.24*r,-.06,.37),(s*1.24*r,.06,.37),(s*1.08*r,.09,.345)],.014,'Ferro',4)
    if cook:
        f = person(q,cook*(r+.2),.16,0.,'fbf7ec','works',cook*pi/2-.3*cook,.54,hat='fdfaf2')
        q.tube((cook*(r+.05),.1,.44),(cook*.1,-.08,.34),.013,'Fusta',n=4)
    if smoke:                                       # thin smoke that lets the scene behind show through
        ob = bd.plume(name+' • steam',*q.spot(0.,.05,.4),smoke,mouth=.075,lean=.42,wide=.085,haze=.05,seed=3+int(9*abs(x)),paint=False)
        cover = ob.data.attributes['Cover'].data
        w = np.empty(len(cover),np.float32)
        cover.foreach_get('value',w)
        cover.foreach_set('value',.6*w)
        tint = ob.data.attributes['Tint'].data
        tint.foreach_set('color',np.tile(np.array((.66,.63,.6,1.),np.float32),len(tint)))
    lights.append((q.spot(0.,-r-.25,.3),7.,'ff8a42'))


def musician(q, u, v, z, what, a=0., shirt='2c62a6'):
    """One of the brass band, in a blue shirt with a red sash."""
    f = person(q,u,v,z,shirt,'plays',a,.54,hat='c8372a',trousers='f1ece0')
    f.vertical(0.,0.,.215,.245,.054,'c8372a',n=6)
    m, y = 'Llautó', .452
    if what == 'trompeta':
        f.tube((0.,-.04,y),(0.,-.2,y-.004),.011,m,n=4)
        f.tube((0.,-.2,y-.004),(0.,-.26,y-.006),.011,m,.045,9)
        f.block(0.,-.13,y-.02,.016,.07,.045,m)
    elif what == 'trombó':
        f.tube((.012,-.04,y),(.03,-.36,y-.06),.009,m,n=4)
        f.tube((-.02,-.03,y+.01),(-.03,-.19,y+.004),.011,m,.016,4)
        f.tube((-.03,-.19,y+.004),(-.03,-.26,y),.016,m,.062,9)
    elif what == 'saxo':
        pipe(f,[(0.,-.05,y),(.02,-.09,y-.03),(.03,-.1,y-.17),(.035,-.15,y-.2)],.013,m,5)
        f.tube((.035,-.15,y-.2),(.04,-.19,y-.09),.02,m,.048,8)
    elif what == 'tuba':
        f.tube((.01,-.1,.24),(.01,-.1,.47),.062,m,.075,9)
        f.tube((.01,-.1,.47),(.03,-.12,.66),.05,m,.14,12)
    elif what == 'sousàfon':
        pipe(f,[(.02+.13*cos(t),.02,.4+.17*sin(t)) for t in (radians(-110+38*i) for i in range(9))],.024,m,6)
        f.tube((-.06,.03,.54),(-.03,.02,.68),.03,m,.045,7)
        f.tube((-.03,.02,.68),(-.03,-.1,.71),.05,m,.17,14)
        f.tube((-.03,-.1,.71),(-.03,-.104,.71),.12,'8a6a2c',n=12)
    elif what == 'caixa':
        f.vertical(0.,-.14,.25,.33,.075,'Esmalt blanc',n=10)
        for k in (.245,.325):
            f.vertical(0.,-.14,k,k+.02,.082,'Esmalt vermell',n=10)
    else:                                           # the big drum
        f.tube((0.,-.08,.32),(0.,-.19,.32),.155,'Esmalt vermell',n=14)
        f.tube((0.,-.19,.32),(0.,-.197,.32),.14,'Esmalt blanc',n=14)


def garland(p, a, b, sag=.3, step=.27, k=.25, bulbs=True):
    """Paper flags on a string between two points (x, d, z), with small bulbs in between."""
    a, b = sorted((a,b))
    n = max(4,round(hypot(b[0]-a[0],b[1]-a[1])/step))
    at = lambda t: tuple(a[j]+(b[j]-a[j])*t-(4*sag*t*(1-t) if j == 2 else 0.) for j in range(3))
    for i in range(0,n,2):
        p.tube(at(i/n),at(min(1.,(i+2)/n)),.006,'Fosca',n=3)
    for i in range(n):
        q, r = at((i+.1)/n), at((i+.9)/n)
        p.face([q,((q[0]+r[0])/2+.02,(q[1]+r[1])/2-.015,(q[2]+r[2])/2-k),r],FESTA[(i*5+n)%7])
        if bulbs and i%3 == 1:
            x, d, z = at(i/n)
            p.vertical(x,d-.012,z-.07,z-.005,.03,'Fanal',.016,n=5)


FESTA = 'Tela vermella','Tela groga','Tela verda','Tela blanca','Tela blava','Tela taronja','Tela lila'


def mast(p, x, d, z, h, r=.022):
    p.vertical(x,d,z-.05,z+h,r,'Esmalt blanc',.7*r,n=6)
    p.vertical(x,d,z+h,z+h+.06,.04,'Llautó',.02,n=7)


def big_snail(p, x, d, z, a, k):
    """The snail of the festival in papier mâché, on a round plinth hung with cloth. Invented."""
    q = Part(p,x,d,z,a,k)
    lathe(q,0.,0.,[(-.05,1.2),(.26,1.2),(.26,1.26),(.32,1.26),(.32,1.1)],'Vorera',26)
    for i in range(26):                             # swags in the colours of the clubs
        t0, t1 = tau*i/26, tau*(i+1)/26
        r = 1.275
        q.face([(r*cos(t0),r*sin(t0),.16),(r*cos((t0+t1)/2),r*sin((t0+t1)/2),.08),(r*cos(t1),r*sin(t1),.16),(r*cos(t1),r*sin(t1),.3),(r*cos(t0),r*sin(t0),.3)],FESTA[i%7])
    spine = [(-1.02,.33,.03,.03),(-.8,.35,.13,.05),(-.45,.37,.21,.1),(0.,.38,.24,.14),(.4,.38,.23,.15),(.66,.44,.2,.17),(.8,.62,.17,.16),(.88,.84,.155,.15),(.98,.96,.13,.13),(1.1,.95,.08,.08)]
    rows = []
    for u,w,b,h in spine:                           # foot, neck and head
        rows.append([(u-(.55 if .6 < u < .95 else .1)*h*sin(t)*(u > .5),b*cos(t),w+h*max(-.35,sin(t))) for t in (tau*i/12 for i in range(12))])
    for r,s in zip(rows,rows[1:]):
        for i in range(12):
            q.face([r[i],r[(i+1)%12],s[(i+1)%12],s[i]],'Cos de cargol')
    q.face(rows[-1],'Cos de cargol')
    for s in (-1,1):                                # horns with eyes, and a smile
        pipe(q,[(1.,s*.06,1.05),(1.06,s*.1,1.22),(1.12,s*.13,1.36)],.024,'Cos de cargol',6)
        lathe(q,1.12,s*.13,[(1.34,.02),(1.37,.055),(1.42,.06),(1.46,.03)],'Esmalt blanc',8)
        q.tube((1.14,s*.13-.04,1.405),(1.145,s*.13-.066,1.405),.026,'Fosc',n=7)
        q.tube((1.12,s*.05,.95),(1.22,s*.09,.91),.018,'Cos de cargol',.01,5)
    c, R, B = (-.12,1.02), .74, .46                 # the shell: a thick disc with a spiral band
    n, prof = 28, [(-1.,.0),(-.94,.34),(-.72,.7),(-.38,.93),(0.,1.),(.38,.93),(.72,.7),(.94,.34),(1.,.0)]
    loops = [[(c[0]+R*r*cos(tau*i/n),B*v,c[1]+R*r*sin(tau*i/n)) for i in range(n)] for v,r in prof]
    for a_,b_ in zip(loops,loops[1:]):
        for i in range(n):
            q.face([b_[i],b_[(i+1)%n],a_[(i+1)%n],a_[i]],'Closca')
    depth = lambda r: B*float(np.interp(r,[0.,.34,.7,.93,1.],[1.,.94,.72,.38,0.]))
    for s in (-1,1):
        turns, N = 2.6, 62
        band = []
        for i in range(N+1):
            t = i/N
            r, half, ang = .93*(1-t)**1.05+.03, .085*(1-t)+.018, -tau*turns*t-.5
            band.append([(c[0]+R*k*cos(ang),s*(depth(k)+.02),c[1]+R*k*sin(ang)) for k in (min(1.,r+half),max(.0,r-half))])
        for e,f in zip(band,band[1:]):
            g = [e[0],e[1],f[1],f[0]]
            q.face(g if s < 0 else g[::-1],'Cargol')
    lathe(q,.79,0.,[(.6,.24),(.69,.235)],'Tela vermella',12)                                 # a festive scarf
    q.face([(.8,-.25,.68),(1.,-.25,.5),(.74,-.26,.46)],'Tela vermella')


surface('Cos de cargol','e3bd8a',.7,texture=('c49a66',(2.4,2.4,2.4),.02))


def lantern_row(p, way, watt):
    for x,d in way:
        lantern(p,x,d,near(x,d),1.35,watt)

# --- The near bank: Camps Elisis during the snail festival ------------------------------------------------------------
edge = [SHORE.at(float(s),-4.04)[:2] for s in np.arange(SHORE.cross(-8.6),SHORE.cross(8.8),.5)]
OUT = edge+[(9.3,-32.6),(10.4,-34.6),(13.,-35.2),(26.,-34.2),(26.,-36.6),(13.,-37.8),(10.,-38.8),(9.4,-42.),(8.,-45.2),(4.8,-47.6),(2.3,-50.2),(1.6,-54.4),(1.6,-60.),(1.8,-78.),(-1.6,-78.),
        (-1.4,-60.),(-1.45,-54.4),(-2.2,-50.2),
            (-4.8,-47.9),(-8.,-45.7),(-9.4,-42.6),(-10.,-40.2),(-13.,-39.3),(-26.,-39.9),(-26.,-37.5),(-13.,-36.8),(-10.4,-35.9),(-9.1,-34.)]
GROUND = Line(OUT+OUT[:1],.4)
OUTLINE = [tuple(q) for q in GROUND.p[:-1]]
sand = lambda x, d: GROUND.near(x,d)[0]             # negative on the festival ground
FLOOR = .045
terrain('Gravel',np.arange(-27.,27.1,.45),np.arange(-79.2,-25.,.45),lambda x,d: FLOOR+0*x,lambda x,d: (beyond(x,d,OUTLINE) < .2)&seen(x,d,5.),'Sauló',snap=[(GROUND,0.,-1)])
p = city_parts()                                    # the path along the river
ribbon(p,SHORE.way(2.,SHORE.long-2.,.6),-3.96,-2.9,'Sauló',FLOOR,.12)
p.draw('Gravel',0,0,0)
p = city_parts()
bar(p,[(*SHORE.at(float(s),-4.)[:2],-.03) for s in np.arange(SHORE.cross(-8.4),SHORE.cross(8.6),.6)],.07,.11,'Vorera')
for (x,d),(X,D) in zip(GROUND.p,GROUND.p[1:]):       # the edge of the sand
    p.face([(X,D,-.1),(x,d,-.1),(x,d,FLOOR),(X,D,FLOOR)],'Vorera')
s0 = SHORE.cross(4.4)                               # a jetty for the kayaks
x, d, a = SHORE.at(s0,0.)
q = Part(p,x,d,0.,a)
for i in range(11):
    v = -2.75+.26*i
    z = FLOOR-.42*float(smooth((v+2.75)/2.4))
    q.block(0.,v,z,.8,.23,.05,'Tauló')
for i in range(9):
    q.block(0.,.12+.24*i,-.4,2.3 if i > 4 else .8,.215,.05,'Tauló')
for u,v in ((-.36,-.2),(.36,-.2),(-1.05,1.4),(1.05,1.4),(-1.05,2.),(1.05,2.),(0.,2.)):
    q.vertical(u,v,-1.6,-.1 if abs(u) > .9 else -.36,.045,'Fusta',n=7)
JETTY = x,d,a
lantern_row(p,[SHORE.at(SHORE.cross(x),-2.62)[:2] for x in (-20.2,-14.6,-9.2,-3.9,1.4,8.2,13.6,19.)],16.)
for d in (-48.6,-53.4,-58.6):                       # and along the way to the festival
    for t in (-1,1):
        x = t*float(np.interp(d,[-58.6,-53.4,-48.6],[1.95,2.05,4.6]))
        lantern(p,x,d,near(x,d),1.45,15.)
p.draw('Passeig del riu',0,0,0)

p = city_parts()
big_snail(p,.05,-34.4,FLOOR,-.16,1.36)
lights += [((-1.9,-36.6,.7),26.,'ffd9a4'),((2.1,-36.4,.7),26.,'ffd9a4'),((-1.4,-43.6,1.7),24.,'ffcf96'),((1.5,-43.4,1.7),24.,'ffcf96'),((-2.9,-39.6,1.5),13.,'ffcf96'),((3.1,-39.1,1.5),13.,'ffcf96'),
        ((-2.8,-32.4,1.5),13.,'ffcf96'),((2.9,-31.8,1.5),13.,'ffcf96')]
p.draw('Cargol gegant',0,0,0)
TENTS = ((-6.2,-33.5,.3,3.3,2.6,0,2),(-6.6,-40.3,.36,3.3,2.6,2,2),(6.4,-32.7,-.3,3.3,2.6,3,2),(6.8,-39.4,-.36,3.3,2.6,4,2),
         (-12.9,-34.9,.16,3.3,2.5,1,2),(-18.,-35.3,.1,3.1,2.5,5,2),(-13.6,-42.9,.24,3.2,2.6,3,2),(-18.8,-43.1,.16,3.1,2.6,0,2),
         (12.9,-33.,-.16,3.3,2.5,2,2),(18.,-32.3,-.1,3.1,2.5,0,2),(13.6,-41.5,-.24,3.2,2.6,1,2),(18.8,-40.6,-.16,3.1,2.6,5,2))
for i,(x,d,a,w,l,k,n) in enumerate(TENTS):
    p = city_parts()
    shirt, cloth = PENYES[k]
    tent(p,x,d,FLOOR if sand(x,d) < 0 else near(x,d),a,w,l,cloth,(shirt,shirt,shirt,'f4eee0'),tables=n,watt=15.)
    p.draw(f'Carpa {i+1}',0,0,0)
p = city_parts()
for x,d,r,k in ((-9.9,-30.6,1.05,4),(10.,-29.8,1.05,1),(-22.4,-34.8,1.1,2),(22.4,-31.4,1.1,3),(-9.9,-45.2,1.05,1),(10.1,-44.5,1.05,5)):
    pavilion(p,x,d,near(x,d),r,PENYES[k][1],watt=12.)
    for i in range(3):
        t = tau*i/3+.6
        person(p,x+.6*cos(t),d+.6*sin(t)-.1,near(x,d),PENYES[k][0],folk.choice(('stands','drinks')))
p.draw('Pavellons',0,0,0)
p = city_parts()                                    # tables under the open sky, one club at each
for x,d,a,n,k in ((-2.7,-31.1,.12,4,1),(-3.,-38.3,.14,4,5),(2.9,-30.5,-.12,4,2),(3.15,-37.8,-.14,4,1),(-9.9,-37.9,.1,4,3),(10.6,-36.5,-.08,4,4),(-15.6,-38.4,.06,4,4),(15.9,-36.3,-.06,4,3),
        (-20.8,-38.6,.02,4,2),(21.,-35.7,-.04,4,1)):
    shirt = PENYES[k][0]
    long_table(p,x,d,FLOOR,a,n,(shirt,shirt,shirt,'f4eee0'))
p.draw('Taules llargues',0,0,0)
p = city_parts()
for i,(x,d,r,c,h) in enumerate(((-4.3,-44.6,.46,-1.,2.9),(-2.3,-46.2,.42,-1.,2.5),(2.5,-46.1,.42,1.,2.5),(4.5,-44.3,.46,1.,3.),(-16.2,-43.5,.44,1.,0.),(16.2,-42.4,.44,-1.,0.),(-15.4,-31.9,.42,1.,2.2),
        (15.4,-30.6,.42,-1.,2.2))):
    fire(f'Foc {i+1}',p,x,d,FLOOR if sand(x,d) < 0 else near(x,d),r,c,h)
p.draw('Paelles al foc',0,0,0)
p = city_parts()                                    # the brass band in two bows
q = Part(p,.05,-41.6,FLOOR,0.,1.32)
for i,what in enumerate(('caixa','trompeta','saxo','trompeta','saxo','trompeta')):
    t = (i-2.5)/2.5
    musician(q,1.42*t,.4*t*t,0.,what,-.3*t)
for i,what in enumerate(('sousàfon','trombó','tuba','bombo','trombó','tuba','sousàfon')):
    t = (i-3)/3
    musician(q,1.62*t,.62+.4*t*t,0.,what,-.3*t)
p.draw('Xaranga',0,0,0)
p = city_parts()                                    # strings of paper flags from a mast behind the snail
mast(p,0.,-31.6,FLOOR,4.1,.04)
top, H = (0.,-31.6,4.05), 2.62
MASTS = ((-4.5,-29.7),(4.6,-29.),(-4.5,-36.6),(4.7,-36.),(-4.9,-43.),(5.1,-42.4),(-9.9,-35.9),(10.,-35.),(-10.9,-40.6),(11.1,-39.4),(-16.3,-40.6),(16.4,-38.9),(-15.4,-32.8),(15.4,-31.4))
for x,d in MASTS:
    mast(p,x,d,near(x,d),H+.05)
at = [(x,d,H) for x,d in MASTS]
for i,j,sag in ((4,5,.62),(2,4,.3),(3,5,.3),(0,6,.4),(1,7,.4),(6,8,.2),(7,9,.2),(8,10,.3),(9,11,.3),(6,12,.35),(7,13,.35),(4,8,.35),(5,9,.35)):
    garland(p,at[i],at[j],sag)
for j,sag in ((0,.35),(1,.35)):
    garland(p,top,at[j],sag)
p.draw('Banderoles',0,0,0)

p = city_parts()                                    # groups on their feet
def company(x, d, n, shirts, wide=.55, poses=('stands','drinks','stands','cheers'), h=(.57,.68)):
    """Friends in a loose ring who look at each other."""
    for i in range(n):
        t = tau*i/n+folk.uniform(-.3,.3)
        u, v = x+wide*cos(t)*folk.uniform(.7,1.1), d+.8*wide*sin(t)*folk.uniform(.7,1.1)
        person(p,u,v,FLOOR if sand(u,v) < 0 else near(u,v),folk.choice(shirts),folk.choice(poses),t-pi/2,folk.uniform(*h))


for x,d,n,k in ((-3.6,-42.,4,2),(3.7,-41.6,4,4),(-1.9,-29.4,3,4),(1.8,-28.8,4,0),(-5.6,-36.9,4,0),(5.8,-36.1,4,3),(-.1,-44.4,6,3),(0.,-47.9,5,1),(-6.6,-44.,4,2),(6.9,-43.3,4,1),(-11.9,-38.4,4,1),
        (12.7,-36.8,4,5),(-18.,-38.4,4,3),(18.3,-35.9,4,4),
        (-22.9,-38.7,3,0),(23.6,-35.7,3,2),(-8.,-37.8,3,5),(8.3,-37.2,3,2)):
    company(x,d,n,(PENYES[k][0],)*5+('f4eee0',),.4+.1*n)
for x,d,k in ((-.7,-50.6,0),(.4,-51.1,3),(.1,-55.,1),(-.65,-55.3,4),(.6,-59.,2),(-.4,-59.4,5)):                  # on the way there
    person(p,x,d,FLOOR,PENYES[k][0],'stands',pi+folk.uniform(-.3,.3),folk.uniform(.6,.68))
person(p,-.12,-51.4,FLOOR,'fbf4e6','stands',pi,.42)
person(p,.3,-58.6,FLOOR,'d8382c','stands',pi,.42)
for i in range(30):                                 # strollers by the river
    s = SHORE.cross(folk.uniform(-21.,22.))
    x, d, a = SHORE.at(s,-3.4+folk.uniform(-.3,.3))
    person(p,x,d,FLOOR,folk.choice(SHIRTS),'stands',a+folk.choice((pi/2,-pi/2)),folk.uniform(.55,.64))
for x in (-12.,-6.6,-1.4,10.8,16.4):                # benches that look over the water
    x, d, a = SHORE.at(SHORE.cross(x),-2.62)
    q = Part(p,x,d,near(x,d),a+pi,BIG)
    for u in (-.3,.3):
        q.block(u,0.,.09,.05,.2,.18,'Ferro')
        q.block(u,.12,.25,.04,.035,.3,'Ferro')
    for i in range(3):
        q.block(0.,-.075+.075*i,.19,.84,.058,.025,'Tauló')
    for i in range(2):
        q.block(0.,.135,.28+.085*i,.84,.025,.06,'Tauló')
    for u in (-.2,.16):
        person(q,u,.02,.2,folk.choice(SHIRTS),'sits',folk.uniform(-.2,.2),.5)
p.draw('Gent a la festa',0,0,0)

# --- The green around it: plane trees, reeds, poppies and peach orchards ----------------------------------------------
for x,d,h in ((-7.4,-30.6,4.1),(7.8,-29.6,4.1),(-12.4,-31.2,4.2),(-17.6,-32.2,4.3),(-21.8,-32.,4.2),(12.9,-29.4,4.2),(17.6,-28.8,4.3),(21.8,-27.8,4.2),(-11.3,-42.6,4.2),(11.6,-41.7,4.2),
        (-16.4,-41.2,4.3),(16.6,-40.,4.3),(-21.6,-42.2,4.2),(21.6,-39.6,4.2)):
    tree(x,d,near(x,d),h,PLATAN,1.12,34,9,.78,.36,'Escorça clara')
for i in range(150):                                # reeds on this side of the water
    s = grow.uniform(4.,SHORE.long-4.)
    x, d, _ = SHORE.at(s,grow.uniform(-.75,.12))
    if seen(x,d,1.) and abs(s-s0) > 2. and not -24.6 < x < -21.6:
        reeds(x,d,-1.,grow.choice((13,16,20)),grow.uniform(.75,1.15),(.3,.12))
for i in range(16):
    s = grow.uniform(6.,SHORE.long-6.)
    x, d, _ = SHORE.at(s,-1.5)
    if abs(s-s0) > 2.4 and seen(x,d,1.):
        bush(x,d,-.2,grow.uniform(.22,.36),grow.choice((XOP,PLATAN)),6,grow.choice((None,(MARGARIDA,),(GINESTA,))))
orchard, rows_ = lambda x, d: abs(x) > float(np.interp(d,[-70.,-60.,-54.,-50.,-47.,-46.],[2.7,2.8,3.3,4.6,7.6,10.5])) and seen(x,d,1.2) and sand(x,d) > .7, city_parts()
for side in (-1,1):                                 # rows of peach trees that lead towards the festival
    b = radians(90+side*62.)
    e, n = (cos(b),sin(b)), (-sin(b),cos(b))
    for j in range(-8,11):
        stand = []
        for i in range(-10,12):
            x, d = side*9.+1.95*i*e[0]+2.35*j*n[0]*side, -56.+1.95*i*e[1]+2.35*j*n[1]*side
            x, d = x+grow.uniform(-.12,.12), d+grow.uniform(-.12,.12)
            if -67. < d < -46.4 and x*side > 0 and orchard(x,d):
                stand.append((x,d))
        for x,d in stand:
            near_by = d > -60.
            peach(x,d,near(x,d),grow.uniform(1.45,1.8),15 if near_by else 9,6 if near_by else 5)
        if len(stand) > 1:
            (x,d), (X,D) = stand[0], stand[-1]
            way = [(x+(X-x)*t,d+(D-d)*t,atan2(D-d,X-x)) for t in np.linspace(-.04,1.04,max(2,round(hypot(X-x,D-d)/1.2)))]
            ribbon(rows_,way,-.45,.45,'Terra',FLOOR,.1)
rows_.draw('Wheel tracks',0,0,0)
lawn = lambda x, d: sand(x,d) > .15 and SHORE.near(x,d)[0] < -4.2
for i in range(70):                                 # poppies and daisies in the grass
    x, d = grow.uniform(-20.,20.), grow.uniform(-66.,-30.)
    if lawn(x,d) and seen(x,d,.5):
        drift(x,d,near,10,grow.choice((ROSELLA,ROSELLA,MARGARIDA,GINESTA)),.06,(.6,.35),lawn)
for i in range(150):
    s = grow.uniform(0.,GROUND.long)
    x, d, _ = GROUND.at(s,.14)
    if lawn(x,d) and seen(x,d,.5):
        reeds(x,d,near(x,d)-.02,5,.2,(.2,.05))

# --- Boats, birds and the weir ----------------------------------------------------------------------------------------
group('09  •  El Segre')
TRIPS = []
level = lambda x, d: UPPER if WEIR.near(x,d)[0] < .5 else LOWER


def kayak(p, x, d, a, m, crew=1, z=None, moving=True):
    """A slender boat with one or two people who paddle."""
    L = 1.15+.5*(crew-1)
    if moving:
        z = level(x,d)
        TRIPS.append((x+L/2*cos(a),d+L/2*sin(a),a,L,.12,.42))
    q = Part(p,x,d,z,a)
    ribs = [(-.5*L,.006,.1),(-.33*L,.1,.05),(0.,.135,.04),(.33*L,.1,.05),(.5*L,.006,.12)]
    for (u,b,h),(v,c,k) in zip(ribs,ribs[1:]):
        for s in (-1,1):
            f = [(u,s*b,h),(v,s*c,k),(v,0.,.11),(u,0.,.11)]
            q.face(f if s < 0 else f[::-1],m)
            f = [(u,s*b*.6,-.05),(v,s*c*.6,-.05),(v,s*c,k),(u,s*b,h)]
            q.face(f if s < 0 else f[::-1],m)
    if not moving:
        lathe(q,0.,0.,[(.1,.09),(.13,.08)],'Fosc',8)
        return
    for i in range(crew):
        u = (i-(crew-1)/2)*.55-.04
        q.vertical(u,0.,.08,.27,.055,folk.choice(('Tela vermella','Tela groga','Tela taronja')),.07,n=6)
        q.vertical(u,0.,.27,.37,.034,folk.choice(SKIN),.042,n=6)
        q.vertical(u,0.,.34,.4,.05,folk.choice(('Esmalt vermell','Esmalt blanc','Esmalt blau')),.03,n=6)
        k = -1 if i%2 else 1
        q.tube((u+.12,-.42,.2-.1*k),(u+.12,.42,.2+.1*k),.011,'Fosc',n=4)
        for s in (-1,1):
            q.block(u+.12,s*.45,.2+s*.108*k,.055,.16,.022,'Esmalt groc')
            q.tube((u,s*.06,.24),(u+.11,s*.2,.21+s*.04*k),.02,folk.choice(SKIN),n=3)


def heron(p, x, d, z, a, k=.8, tone='Ploma'):
    """A grey heron that stands and looks along +u."""
    q = Part(p,x,d,z,a,k)
    for s in (-1,1):
        q.tube((0.,s*.02,-.05),(-.01,s*.016,.22),.009,'Fosca',n=3)
    q.tube((-.2,0.,.2),(-.03,0.,.27),.012,tone,.075,7)
    q.tube((-.03,0.,.27),(.09,0.,.32),.075,tone,.03,7)
    pipe(q,[(.07,0.,.31),(.14,0.,.37),(.1,0.,.45),(.135,0.,.52)],.02,'Esmalt blanc',5)
    q.tube((.11,0.,.525),(.18,0.,.52),.027,'Esmalt blanc',.018,6)
    q.tube((.18,0.,.52),(.29,0.,.5),.012,'Esmalt groc',.002,4)
    q.tube((.15,0.,.54),(.04,0.,.555),.01,'Fosca',.002,3)


p = city_parts()
jetty = Part(p,JETTY[0],JETTY[1],0.,JETTY[2])
for x,d,a,m,crew in ((-4.7,-12.9,186.,'Esmalt vermell',1),(-7.4,-16.4,174.,'Esmalt groc',2),(3.7,-16.6,196.,'Esmalt groc',2),(6.7,-13.6,200.,'Esmalt vermell',1),(7.9,-18.6,18.,'Esmalt blau',1),
        (13.6,-17.6,196.,'Esmalt vermell',2),(-15.8,-21.6,12.,'Esmalt blau',1),(18.6,-14.2,30.,'Esmalt groc',1)):
    kayak(p,x,d,radians(a),m,crew)
for i,m in enumerate(('Esmalt vermell','Esmalt groc','Esmalt blau','Esmalt vermell','Esmalt verd')):       # at the jetty and on the grass
    x, d, _ = jetty.spot((-1.45,1.45,-.2,.35,.9)[i],(1.3,1.1,2.35,2.3,2.36)[i])
    if i < 3:
        kayak(p,x,d,jetty.turn+(pi/2 if i < 2 else 0.)+.06*(i-1),m,1,UPPER,False)
for i,m in enumerate(('Esmalt vermell','Esmalt groc','Esmalt blau','Esmalt taronja','Esmalt verd','Esmalt vermell')):
    x, d, _ = jetty.spot(1.5+.42*i,-2.2)
    kayak(p,x,d,jetty.turn+pi/2+.12,m,1,near(x,d)+.04,False)
for u,v,k in ((-.7,1.7,1),(.6,1.6,4),(.1,.6,3),(-.15,-1.6,0)):
    person(jetty,u,v,-.37 if v > -.4 else -.12,PENYES[k][0],'stands')
p.draw('Caiacs',0,0,0)
ISLE = 11.6,-14.4,2.7,.95                           # a bank of pebbles with reeds
terrain('Bank',np.arange(ISLE[0]-3.4,ISLE[0]+3.5,.3),np.arange(ISLE[1]-1.6,ISLE[1]+1.7,.25),
        lambda x,d: UPPER+.24-.5*(((x-ISLE[0])/ISLE[2])**2+((d-ISLE[1]-.12*(x-ISLE[0]))/ISLE[3])**2),
        lambda x,d: ((x-ISLE[0])/ISLE[2])**2+((d-ISLE[1]-.12*(x-ISLE[0]))/ISLE[3])**2 < 1.25,'Còdols')
for i in range(15):
    t, k = 2.4*i, sqrt((i+.5)/15)*.62
    reeds(ISLE[0]+ISLE[2]*k*cos(t),ISLE[1]+ISLE[3]*k*sin(t)+.12*ISLE[2]*k*cos(t),UPPER+.08,12,.6,(.24,.12))
bush(ISLE[0]+.7,ISLE[1]+.1,UPPER+.16,.42,XOP)
bush(ISLE[0]-.9,ISLE[1]-.1,UPPER+.14,.3,XOP)
p = city_parts()
for s,a in ((6.4,200.),(9.7,170.),(17.2,20.),(23.8,190.)):
    x, d, _ = WEIR.at(s,-.06)
    heron(p,x,d,UPPER+.07,radians(a),1.05,'Ploma' if s != 9.7 else 'Esmalt blanc')
heron(p,ISLE[0]-2.,ISLE[1]-.35,UPPER+.02,radians(200.),1.)
for x,d,a in ((-2.6,-12.4,200.),(-3.2,-12.9,195.),(-3.7,-12.3,205.),(15.4,-19.6,170.),(16.1,-19.9,175.)):       # ducks
    q = Part(p,x,d,level(x,d),radians(a),1.1)
    q.tube((-.12,0.,.06),(.03,0.,.05),.02,'Cargol',.055,6)
    q.tube((.03,0.,.05),(.1,0.,.06),.055,'Ploma',.02,6)
    q.tube((.08,0.,.06),(.1,0.,.13),.02,'Esmalt verd',.026,6)
    q.tube((.1,0.,.13),(.16,0.,.125),.02,'Esmalt groc',.006,5)
p.draw('Bernats i ànecs',0,0,0)

# --- Traffic on the bridge and life on the quay -----------------------------------------------------------------------
group('12  •  Pont Vell')


def bus(q, u, v, z, a, m, L=2.1):
    """A town bus without any lettering."""
    f = Part(q,u,v,z,a)
    body = lambda b, z: [(-L/2,-b,z),(L/2-.05,-b,z),(L/2,-b+.06,z),(L/2,b-.06,z),(L/2-.05,b,z),(-L/2,b,z)]
    rings(f,[body(.25,.09),body(.255,.32)],m)
    rings(f,[body(.247,.32),body(.243,.58)],'smoke')
    rings(f,[body(.25,.58),body(.252,.68),body(.22,.7)],'Esmalt blanc')
    for s in (-1,1):
        for i in range(8):
            f.block(-L/2+.13+.262*i*L/2.1,s*.25,.45,.035,.014,.27,m)
        for t in (-.3,.31):
            f.tube((t*L,s*.2,.1),(t*L,s*.262,.1),.1,'Goma',n=12)
            f.tube((t*L,s*.262,.1),(t*L,s*.267,.1),.05,'Acer',n=8)
        f.block(L/2+.004,s*.17,.2,.012,.07,.05,'Fanal')
        f.block(-L/2-.004,s*.18,.22,.012,.05,.07,'Esmalt vermell')
    f.block(-.1*L,0.,.74,.5*L,.3,.07,'Esmalt blanc')


p = city_parts()
road = Part(p,*NEAR,0.,COURSE)
for u,v,a,m in ((13.2,-.3,0.,'Esmalt vermell'),(18.4,.3,pi,'Esmalt groc')):
    bus(road,u,v,deck(u)+.004,a,m)
for i in range(22):
    u = folk.uniform(1.,LONG-.6)
    person(road,u,folk.choice((-.8,.8))+folk.uniform(-.06,.06),deck(u)+.05,folk.choice(SHIRTS),'stands',folk.choice((pi/2,-pi/2)),folk.uniform(.34,.4))
p.draw('Autobusos i vianants',0,0,0)
PAINTS = 'e9e5dc','b9322c','2f5f8f','d8a93c','3a3f45','8fa3ad','6f8f6a'
for i,(u,v) in enumerate(((5.2,-.3),(9.8,-.3),(16.6,-.3),(21.2,-.3),(7.2,.3),(11.6,.3),(15.2,.3),(22.6,.3))):
    x, d, z = road.spot(u,v,deck(u))
    saloon('Cotxe al pont',x,d,z-tyre_offset(.95),.95,COURSE+(pi if v > 0 else 0.),PAINTS[i%7])
group('13  •  Avinguda de Blondel')
for i in range(17):
    s = QUAY.cross(-31.+3.7*i+folk.uniform(-.6,.6))
    x, d, a = QUAY.at(s,1.72 if i%2 else 2.2)
    if seen(x,d,1.) and not -15.6 < x < -11.4:
        saloon('Cotxe al passeig',x,d,float(street(x,d))-tyre_offset(.88),.88,a+(0. if i%2 else pi),PAINTS[(3*i)%7])
p = city_parts()
for x in (-30.,-26.2,-22.6,-18.4,-9.4,-6.2,-2.4,.2,2.6,5.1,7.5,10.1,12.8,15.4,18.,20.8,24.,27.):
    x, d, _ = QUAY.at(QUAY.cross(x),.5)
    lantern(p,x,d,float(street(x,d)),.85,11. if abs(x) < 21. and x not in (-2.4,) else 0.)
for i in range(74):                                 # strollers on the promenade above the wall
    s = QUAY.cross(folk.uniform(-30.,30.))
    x, d, a = QUAY.at(s,folk.uniform(.55,1.35))
    if seen(x,d,1.):
        person(p,x,d,float(street(x,d)),folk.choice(SHIRTS),'stands',a+folk.choice((pi/2,-pi/2)),folk.uniform(.27,.32))
for i in range(12):                                 # anglers and walkers on the grass below
    s = QUAY.cross(folk.uniform(-10.,24.))
    x, d, a = QUAY.at(s,-.6)
    person(p,x,d,-.52,folk.choice(SHIRTS),'stands',a+folk.choice((0.,pi/2,-pi/2)),folk.uniform(.28,.33))
p.draw('Passejants',0,0,0)

leaves.flush('Crown clusters • Arbres')['breeze'] = .32
petals.flush('Terrace flowers • Prats')['breeze'] = .2
wood.draw('Bark • Arbres',0,0,0)

# --- Floodlight on the old stone --------------------------------------------------------------------------------------
for name,low,high,power in (('Pedra daurada',TOP-.4,TOP+11.,1.),('Pedra motllura',TOP-.4,TOP+11.,.9),('Pedra castell',TOP-.4,TOP+3.4,.85),('Pedra bastió',1.6,TOP+.2,.55),('Pedra paeria',0.,4.6,.6)):
    floodlit(name,low,high,power)

# --- The river, drawn last because the boats leave their wakes on it --------------------------------------------------
group('09  •  El Segre')


def foam(x, d):
    """Where the water is white: wakes, and the race below the weir."""
    f = np.zeros_like(x)
    for X,D,a,L,b,force in TRIPS:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        aft = np.maximum(e-L,0.)
        bow = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        stern = .9*np.exp(-(t/(.7*b+.05*aft))**2)*np.exp(-aft/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,force*np.maximum(bow,stern))
    o = WEIR.near(x,d)[0]
    return np.maximum(f,1.05*np.exp(-np.maximum(o-1.45,0.)/1.1)*(o > 1.))


def river():
    waves = lambda x,d: .006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)
    wet = lambda x,d: (QUAY.near(x,d)[0] < -.5)&(SHORE.near(x,d)[0] > -.3)&seen(x,d,4.)
    xs, ds = np.arange(-44.,48.,.42), np.arange(-40.,4.,.42)
    for level,inside,snap in ((UPPER,lambda x,d: wet(x,d)&(WEIR.near(x,d)[0] < .3),[(WEIR,-.12,-1)]),(LOWER,lambda x,d: wet(x,d)&(WEIR.near(x,d)[0] > 1.),[(WEIR,1.42,1)])):
        ob = terrain('El Segre',xs,ds,lambda x,d: level+waves(x,d),inside,'Fjord',snap=snap)
        n = len(ob.data.vertices)
        co = np.empty(3*n,np.float32)
        ob.data.vertices.foreach_get('co',co)
        co = co.reshape(-1,3)
        x, d = (co[:,0]*v.x+co[:,1]*v.y for v in (xyz(1.,0.,0.),xyz(0.,1.,0.)))
        edge = np.minimum(-QUAY.near(x,d)[0]-.9,SHORE.near(x,d)[0])
        for name,w in (('Escuma',foam(x,d) if level == LOWER else foam(x,d)*(WEIR.near(x,d)[0] < 0.)),('Baix',np.exp(-np.maximum(edge,0.)/.75))):
            ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


w = bd._Graph(material('Fjord'))
ramp = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2e6a57'),color('74a982')
w.bs.inputs['Roughness'].default_value = .1
mark = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
at = w.node('SeparateXYZ',w.node('TexCoord').outputs['Object']).outputs
along, across = (w.math('ADD',w.math('MULTIPLY',at[0],v.x),w.math('MULTIPLY',at[1],v.y)) for v in (xyz(-.99,-.1,0.)-xyz(0.,0.,0.),xyz(-.1,.99,0.)-xyz(0.,0.,0.)))
grain = w.node('TexNoise',w.node('CombineXYZ',w.math('MULTIPLY',along,.34),across).outputs[0],None,3.4,2.6,.58).outputs[0]
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',mark('Baix'),.55),w.bs.inputs['Base Color'].links[0].from_socket,color('a6aa7e')))
white = w.math('MULTIPLY_ADD',mark('Escuma'),1.35,w.math('SUBTRACT',w.node('MapRange',grain,.3,.62).outputs[0],.95))
white = w.math('MINIMUM',w.math('DIVIDE',white,.36,clamp=True),w.math('MULTIPLY',mark('Escuma'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',white,w.bs.outputs[0],w.node('BsdfDiffuse',color('eaf3ee')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
river()

for (x,d,z),watt,*tone in lights:
    lamp('Fanal',xyz(x,d,z),watt,.12,*(tone or ('ffbe78',)))
