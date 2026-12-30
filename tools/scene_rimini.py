"""Rimini. The Bridge of Tiberius over the still basin, looking south-west (214 degrees).

Borgo San Giuliano lies on the right, on the northern side of the old channel. The old town with its castle is on the left."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, mira = 10.7, 1.8
slope = radians(pitch)
aim_camera(xyz(0.,-focus*cos(slope),mira+focus*sin(slope)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour

caso, acqua = Random(21), -1.15
lente = bd.Lens()

group('08  •  Materiali')
for name,tone,shade in (
        ('Intonaco rosa','eb9f98','cd7c79'), ('Intonaco giallo','f6cb5e','dba23c'), ('Intonaco celeste','8fc4e2','669fc4'),
        ('Intonaco cotto','da7a4e','b95a37'), ('Intonaco panna','f7ead0','decba8'), ('Intonaco salvia','a8c7a0','84a67f'),
        ('Intonaco arancio','f0a662','d18347'), ('Intonaco rosso','c0523f','9b3d2f'), ('Intonaco lilla','cba9c8','aa87aa'),
        ('Intonaco bianco','faf5e9','e0d7c5'), ('Intonaco ocra','e3b266','c18f45'),
        ('Intonaco crema','f1ddb0','d8bb80'), ('Intonaco tortora','dcc5a4','bfa47e'),
        ('Zoccolo','a89c8c','877b6c'), ('Selciato','b3a18d','8d7c6a'), ('Prato','83a04e','5e7f3b'), ('Ghiaia','d6c4a0','b39e78'),
        ('Terra','8f7455','6b553e')):
    surface(name,tone,.8,texture=(shade,(2.3,2.5,1.6),.012))
surface('Legno','8c5d3b',.62,texture=('5f3e27',(4.,4.,.7),.01))
surface('Legno chiaro','bd8f5f',.62,texture=('946a41',(4.,4.,.7),.01))
surface('Ferro','30332f',.45,.45)
surface('Corda','d8c7a0',.8)
surface('Globo','ffe2ad',.3,glow=5.2)
for name,tone in (('Tela bianca','f6ecd9'),('Tela rossa','c8453a'),('Tela gialla','efc55a'),('Tela blu','4d7fae'),('Tela verde','5f9a72'),('Rete','8d5f42'),
                  ('Vetro','4f8a6a')):
    surface(name,tone,.8)
for name,tone in (('Persiane verdi','3f7a5b'),('Persiane brune','7a4a31'),('Persiane blu','3f6d94'),('Persiane bianche','f1ece0')):
    surface(name,tone,.62)


def muratura(name, tone, shade, w, h, rough=.78):
    """Cut stone or brick with courses of the given size."""
    m = city_bond(surface(name,tone,rough,texture=(shade,(2.4,2.6,2.9),.012)),True)
    brick = next(n for n in m.node_tree.nodes if n.type == 'TEX_BRICK')
    brick.inputs['Brick Width'].default_value, brick.inputs['Row Height'].default_value = w, h
    return m


muratura('Pietra d’Istria','fffaf0','e7e0d2',.5,.2,.7)
muratura('Banchina','cfc3ae','a99b85',.6,.24)
muratura('Mattone','cfa988','ab8062',.24,.1)
muratura('Basolato','c9beac','a69a88',.44,.3)
surface('Istria chiara','fdf9ef',.7,texture=('e4dccb',(2.6,2.8,3.),.008))
surface('Nicchia','b5a78f',.85,texture=('95876f',(2.6,2.8,3.),.008))
for name,tone,shade in (('Coppo','c9824f','955938'), ('Coppo chiaro','d9a26c','aa7547'), ('Coppo rosa','cf8a63','a0603f'), ('Coppo bruno','a86b48','754730')):
    city_pantiles(name,tone,shade)
tegole = ('Coppo','Coppo chiaro','Coppo rosa','Coppo','Coppo bruno')
panes = ('cool','honey','smoke','cool','curtain','smoke','cool','honey','cool','amber','cool','amber','smoke')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def morbido(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def linea(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def curva(points, n=6):
    """A smooth line through the points."""
    q, out = [points[0],*points,points[-1]], []
    for i in range(len(points)-1):
        for k in range(n):
            t = k/n
            a, b, c, e = q[i:i+4]
            out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-e[j])*t*t+(3*b[j]-a[j]-3*c[j]+e[j])*t**3) for j in (0,1)))
    return out+[points[-1]]


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def slab(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],
          ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


# The banks, from beyond the bridge to below the picture: the park with its broad steps on the left, the quay of San Giuliano on the right.
sinistra = curva([(-15.,19.),(-13.6,12.5),(-10.8,5.),(-9.4,.5),(-9.2,-4.),(-8.9,-9.),(-8.1,-14.),(-6.7,-18.5),(-5.7,-23.),(-6.,-27.5),(-7.7,-31.),(-10.6,-33.4),(-14.8,-35.2),
                  (-21.,-36.7),(-32.,-38.6),(-50.,-41.)])
destra = curva([(14.,19.),(12.4,12.5),(10.6,5.),(9.4,.5),(8.9,-3.),(7.7,-9.),(6.2,-16.),(4.8,-23.),(3.2,-30.),(1.3,-36.5),(-.1,-42.),(-.7,-47.),
                (-.9,-53.),(-1.2,-60.),(-1.9,-72.),(-2.7,-87.)])
monte = 12.5     # far quay of the basin above the bridge


def riva(line, d):
    """x of a bank at depth d."""
    if d >= line[0][1]:
        return line[0][0]
    for (a,b),(c,e) in zip(line,line[1:]):
        if d >= e:
            return a+(c-a)*(b-d)/(b-e) if b-e > 1e-6 else c
    return line[-1][0]


group('09  •  Acqua')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .009
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .07
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2a5f3b'), color('7fae72')
file = [monte+.3-.42*j for j in range(238)]


def specchio(i, j, n=60):
    d = file[j]
    a, b = max(riva(sinistra,d)-.7,-lente.reach(d)-2.), riva(destra,d)+.7
    x = a+(b-a)*i/n
    return xyz(x,d,acqua+.006*sin(.9*d+.5*sin(.6*x))+.003*sin(2.3*d+.8*x)+.002*sin(1.7*x-3.1*d))


grid_mesh('Bacino',60,237,lambda i,j: specchio(i,237-j),'Fjord')

group('10  •  Rive')
scala = [i for i,(x,d) in enumerate(sinistra) if -34.4 < d < -19.4]
passo = .36


def normale(line, i, s):
    """Unit vector from the water to the land. s=1 for the right bank."""
    (a,b), (c,e) = line[max(0,i-1)], line[min(len(line)-1,i+1)]
    k = hypot(c-a,e-b)
    return -s*(e-b)/k, s*(c-a)/k


def terra(name, edge, far, m, z=0.):
    p = city_parts()
    for (a,b),(c,e) in zip(edge,edge[1:]):
        for t in range(6):
            r, s = (t/6)**1.5, ((t+1)/6)**1.5
            f = [(c+(far-c)*r,e,z),(c+(far-c)*s,e,z),(a+(far-a)*s,b,z),(a+(far-a)*r,b,z)]
            p.face(f if far > 0 else f[::-1],m)
    p.draw(name,0,0,0)


terra('Road bed',destra,50.,'Selciato')
bordo = []
for i,(x,d) in enumerate(sinistra):
    u, v = normale(sinistra,i,-1)
    k = 5*passo+.1 if i in scala else 0.
    bordo.append((x+k*u,d+k*v))
taglio = next(i for i,q in enumerate(sinistra) if q[1] <= -5.)-1
terra('Road bed',sinistra[:taglio+1],-50.,'Selciato')
terra('Field',bordo[taglio:],-50.,'Prato')
# The lawn beyond the far quay runs a little under the paving of both banks.
terra('Field',[(riva(sinistra,19.),19.),(riva(sinistra,monte),monte)],riva(destra,19.),'Prato',-.01)


def muro(p, line, s, m='Banchina', cap='Istria chiara'):
    """The embankment and its coping. s=1 for the right bank."""
    secs = []
    for i,(x,d) in enumerate(line):
        u, v = normale(line,i,s)
        secs.append([(x+u*e,d+v*e,z) for e,z in ((0.,-2.6),(0.,-.02),(-.07,-.02),(-.07,.09),(.34,.09),(.34,-.06))])
    for a,b in zip(secs,secs[1:]):
        for i in range(5):
            f = [a[i],b[i],b[i+1],a[i+1]]
            p.face(f if s > 0 else f[::-1],cap if i else m)


p = city_parts()
muro(p,[q for q in destra if q[1] < .6],1)
muro(p,sinistra[next(i for i,q in enumerate(sinistra) if q[1] < .6):scala[0]+1],-1)
muro(p,sinistra[scala[-1]:],-1)
muro(p,[(riva(sinistra,monte)-.4,monte),(riva(destra,monte)+.4,monte)],1)
# Broad steps go down into the water round the head of the park.
gradini = [[(sinistra[i][0]+k*passo*normale(sinistra,i,-1)[0],sinistra[i][1]+k*passo*normale(sinistra,i,-1)[1]) for k in range(7)] for i in scala]
alzata = (.1-acqua-.16)/5
for a,b in zip(gradini,gradini[1:]):
    p.face([(*b[0],-2.6),(*a[0],-2.6),(*a[0],acqua+.16),(*b[0],acqua+.16)],'Banchina')
    for k in range(6):
        z = acqua+.16+k*alzata
        p.face([(*b[k],z),(*a[k],z),(*a[k+1],z),(*b[k+1],z)],'Istria chiara')
        if k < 5:
            p.face([(*b[k+1],z),(*a[k+1],z),(*a[k+1],z+alzata),(*b[k+1],z+alzata)],'Banchina')
for i in (scala[0],scala[-1]):
    (x,d), (u,v) = sinistra[i], normale(sinistra,i,-1)
    Plot(p,x+.95*u,d+.95*v,0.,atan2(v,u)).block(0,0,-1.17,2.3,.34,2.8,'Banchina')
p.draw('Banchine',0,0,0)


group('11  •  Ponte di Tiberio')
luci, pila, imposta, half = (2.32,2.48,2.92,2.48,2.32), 1.08, acqua+.56, 1.22
archi, at = [], -(sum(luci)+4*pila)/2
for w in luci:
    archi.append((at,at+w))
    at += w+pila
piloni = [(b+c)/2 for (_,b),(c,_) in zip(archi,archi[1:])]
ponte = (0.,1.6,0.,.045)


def strada(u):
    """The roadway lies level over the three middle arches and falls to both banks."""
    return linea(((0.,1.32),(4.4,1.32),(7.3,1.1),(8.6,.9),(14.4,.02)),abs(u))


def volta(u):
    """Height of the vault at u, or None inside a pier."""
    for a,b in archi:
        if a < u < b:
            return imposta+sqrt(max(0.,((b-a)/2)**2-(u-(a+b)/2)**2))


def edicola(f, u, z, w=.66):
    """A blind niche between small columns under a gable."""
    y, m = -half, 'Istria chiara'
    f.block(u,y-.05,z+.03,w,.14,.06,m)
    quad(f,u,y-.012,z+.06,w-.24,.5,'Nicchia')
    for s in (-1,1):
        v = u+s*(w/2-.09)
        f.vertical(v,y-.055,z+.06,z+.58,.048,m,.042,8)
        for h in (.085,.555):
            f.block(v,y-.055,z+h,.125,.125,.05,m)
    f.block(u,y-.06,z+.625,w+.04,.16,.09,m)
    polygon(f,[(u-w/2-.06,z+.67),(u+w/2+.06,z+.67),(u,z+.89)],y-.15,.16,m)
    polygon(f,[(u-w/2+.1,z+.7),(u+w/2-.1,z+.7),(u,z+.82)],y-.156,.005,'Nicchia')


def ponte_di_tiberio(p):
    q, m, chiara, end = Plot(p,*ponte), 'Pietra d’Istria', 'Istria chiara', 14.4
    cuts = sorted({round(u,4) for u in [-end+2*end*i/64 for i in range(65)]+[s*v for v in (4.4,7.3,8.6) for s in (-1,1)]
                   +[(a+b)/2-(b-a)/2*cos(pi*k/20) for a,b in archi for k in range(21)]})
    cuts = [u for u,v in zip(cuts,[-99.]+cuts) if u-v > .004]
    for s,t in zip(cuts,cuts[1:]):
        inside = volta((s+t)/2) is not None
        lo = [volta(u) or imposta for u in (s,t)] if inside else [-2.6,-2.6]
        q.face([(s,-half,lo[0]),(t,-half,lo[1]),(t,-half,strada(t)),(s,-half,strada(s))],m)
        q.face([(t,half,lo[1]),(s,half,lo[0]),(s,half,strada(s)),(t,half,strada(t))],m)
        if inside:
            q.face([(s,half,lo[0]),(t,half,lo[1]),(t,-half,lo[1]),(s,-half,lo[0])],m)
        q.face([(s,-half,strada(s)),(t,-half,strada(t)),(t,half,strada(t)),(s,half,strada(s))],'Basolato')
        # A heavy cornice runs along at the height of the road.
        for v in (-1,1):
            prof = ((0.,-.13),(.09,-.1),(.15,-.03),(.15,.03),(-.02,.03))
            for (a,b),(c,e) in zip(prof,prof[1:]):
                f = [(s,v*(half+a),strada(s)+b),(t,v*(half+a),strada(t)+b),(t,v*(half+c),strada(t)+e),(s,v*(half+c),strada(s)+e)]
                q.face(f if v < 0 else f[::-1],chiara)
    for a,b in archi:
        for u,s in ((a,1),(b,-1)):
            f = [(u,-half,-2.6),(u,half,-2.6),(u,half,imposta),(u,-half,imposta)]
            q.face(f if s > 0 else f[::-1],m)
        # Wedge stones round the arch, the keystone stands out.
        c, r = (a+b)/2, (b-a)/2
        n = 2*round(pi*r/.5)+1
        for k in range(n):
            g, h = pi*(k+.03)/n, pi*(k+.97)/n
            key = k == n//2
            out, deep = (.3,.1) if key else (.25,.05)
            pts = [(c+(r+e)*cos(w),imposta+(r+e)*sin(w)) for e,w in ((0.,g),(out,g),(out,h),(0.,h))]
            polygon(q,pts,-half-deep,deep+.02,chiara)
        archivolt(q,c,-half-.075,imposta,r+.25,r+.25,.05,.09,chiara,20)
    # Slabs of the solid parapet, rounded on top.
    n = 34
    for v in (-1,1):
        for i in range(n):
            s, t = -end+2*end*(i+.006)/n, -end+2*end*(i+.994)/n
            c = v*(half-.1)
            prof = ((-.085,-.02),(.085,-.02),(.085,.3),(.05,.36),(-.05,.36),(-.085,.3))
            rows = [[(u,c+y,strada(u)+z) for y,z in prof] for u in (s,t)]
            rings(q,rows,m)
    for k in range(round(2*(end-.6)/.19)):
        u = -end+.6+.19*k
        q.block(u,-half-.05,strada(u)-.16,.075,.1,.07,chiara)
    for u in piloni:
        w = pila/2
        q.block(u,-half-.02,imposta-.03,pila+.07,.12,.07,chiara)
        for v,reach in ((-1,.5),(1,.4)):
            plan = [(u-w+.06,v*half),(u,v*(half+reach)),(u+w-.06,v*half)][::-v]
            rings(q,[[(a,b,z) for a,b in plan] for z in (-2.6,imposta-.16)],m)
            top = [(a,b,imposta-.16) for a,b in plan]+[(u,v*half,imposta+.12)]
            q.face([top[0],top[1],top[3]],m)
            q.face([top[1],top[2],top[3]],m)
        edicola(q,u,imposta+.5+(0. if abs(u) < 4. else -.06))
    return q


p = city_parts()
via = ponte_di_tiberio(p)
p.draw('Ponte di Tiberio',0,0,0)


group('12  •  Borgo San Giuliano')
plots, fioriere, vasi, rampicanti, stesi = Plots(), [], [], [], Random(6)
pareti = ('Intonaco rosa','Intonaco giallo','Intonaco celeste','Intonaco cotto','Intonaco panna','Intonaco salvia','Intonaco arancio',
          'Intonaco celeste','Intonaco rosso','Intonaco giallo','Intonaco rosa','Intonaco lilla','Intonaco ocra')
imposte = ('Persiane verdi','Persiane verdi','Persiane brune','Persiane blu','Persiane bianche')


class Dipinto:
    """A mural on the wall v = y: flat shapes in a field of 10 x 10, every level a hair in front of the one below."""
    def __init__(self, f, u, y, z, w, h):
        self.f, self.u, self.y, self.z, self.a, self.b = f, u-w/2, y-.012, z, w/10, h/10

    def forma(self, level, pts, m):
        area = sum(a*e-c*b for (a,b),(c,e) in zip(pts,pts[1:]+pts[:1]))
        self.f.face([(self.u+self.a*a,self.y-.007*level,self.z+self.b*b) for a,b in (pts if area > 0 else pts[::-1])],m)

    def campo(self, level, a, b, c, e, m):
        self.forma(level,[(a,b),(c,b),(c,e),(a,e)],m)

    def disco(self, level, a, b, r, m, k=1., n=18, start=0., stop=2*pi):
        full = stop-start > 6.2
        self.forma(level,[(a+r*cos(start+(stop-start)*i/n),b+k*r*sin(start+(stop-start)*i/n)) for i in range(n if full else n+1)],m)

    def tratto(self, level, pts, w, m):
        """A brush stroke of width w through the points."""
        left, right = [], []
        for i,(a,b) in enumerate(pts):
            (c,e), (g,h) = pts[max(0,i-1)], pts[min(len(pts)-1,i+1)]
            k = hypot(g-c,h-e)
            left.append((a-w/2*(h-e)/k,b+w/2*(g-c)/k))
            right.append((a+w/2*(h-e)/k,b-w/2*(g-c)/k))
        for i in range(len(pts)-1):
            self.forma(level,[right[i],right[i+1],left[i+1],left[i]],m)


def fisarmonicista(m):
    """An old man plays the accordion on a chair in front of the sun."""
    m.campo(0,0,0,10,10,'bfdcd6')
    m.disco(1,5,6.3,4.1,'f3b94c',.9,28)
    m.campo(1,0,0,10,1.,'9c7a58')
    for a in (2.7,6.9):
        m.campo(2,a,0,a+.45,3.6,'6b412b')
    m.forma(3,[(3.2,3.9),(4.95,3.9),(4.7,.5),(3.4,.5)],'35527a')
    m.forma(3,[(5.05,3.9),(6.8,3.9),(6.6,.5),(5.3,.5)],'35527a')
    m.forma(4,[(2.9,.1),(4.75,.1),(4.7,.75),(3.4,.75)],'33241d')
    m.forma(4,[(5.25,.1),(7.1,.1),(6.6,.75),(5.3,.75)],'33241d')
    m.forma(4,[(3.3,3.7),(6.7,3.7),(7.1,6.9),(5.9,7.3),(4.1,7.3),(2.9,6.9)],'f5efe0')
    m.tratto(3.4,[(3.1,6.5),(1.8,5.7),(1.2,4.6)],1.1,'f5efe0')
    m.tratto(3.4,[(6.9,6.5),(8.2,5.7),(8.8,4.6)],1.1,'f5efe0')
    for i in range(8):
        a, b, c, e = 5+(i-4)*.66, 5+(i-3)*.66, 5+(i-4)*.76, 5+(i-3)*.76
        m.forma(5,[(a,3.5),(b,3.5),(e,6.2),(c,6.2)],'d8402f' if i%2 else 'a32a22')
    m.forma(5,[(1.4,3.6),(2.3,3.5),(1.9,6.2),(.95,6.)],'2f2a2b')
    m.forma(5,[(7.7,3.5),(8.6,3.6),(9.05,6.),(8.1,6.2)],'f7f2e6')
    for i in range(5):
        m.campo(6,8.15+.05*i,3.8+.46*i,8.65+.07*i,4.02+.46*i,'2f2a2b')
        m.disco(6,1.75-.06*i,3.95+.46*i,.11,'f7f2e6',n=6)
    for a in (1.15,8.95):
        m.disco(7,a,4.6,.48,'d99a70',n=10)
    m.campo(5,4.5,6.9,5.5,7.5,'cf8f66')
    m.disco(6,5,8.05,1.12,'d99a70',1.05)
    m.forma(7,[(5,7.72),(5.95,7.5),(5.7,7.25),(5,7.42)],'f2ece0')
    m.forma(7,[(5,7.72),(5,7.42),(4.3,7.25),(4.05,7.5)],'f2ece0')
    for a in (4.6,5.4):
        m.disco(7,a,8.2,.12,'33241d',n=6)
    m.forma(8,[(3.75,8.55),(6.25,8.55),(6.1,9.35),(5.2,9.7),(4.2,9.5)],'3f6a52')
    m.campo(9,3.35,8.42,6.1,8.66,'2f5140')
    for a,b in ((1.3,8.2),(8.3,8.7),(2.1,9.2)):
        m.disco(2,a,b,.3,'33241d',.8,8)
        m.tratto(3,[(a+.24,b),(a+.24,b+1.)],.1,'33241d')


def marinaio(m):
    """A fisherman in a striped jersey with the catch of the night."""
    m.campo(0,0,0,10,10,'a9d3e3')
    m.disco(1,7.9,8.2,1.15,'f7d667')
    m.campo(1,0,0,10,3.1,'3d7fa3')
    for j in range(3):
        for i in range(6):
            m.disco(2,.85+1.66*i+(.8 if j%2 else 0.),.55+.95*j,.62,'d9ecec',.42,7,0.,pi)
    m.forma(3,[(3.1,0),(6.9,0),(7.1,5.8),(6.1,6.4),(3.9,6.4),(2.9,5.8)],'f7f2e6')
    for j in range(5):
        b = .5+1.12*j
        k = .035*b
        m.forma(4,[(3.12-k,b),(6.88+k,b),(6.9+k,b+.5),(3.1-k,b+.5)],'2c4f82')
    m.tratto(5,[(3.1,5.6),(1.7,4.6),(1.9,3.2)],1.15,'f7f2e6')
    m.tratto(5,[(6.9,5.6),(8.3,4.6),(8.1,3.2)],1.15,'f7f2e6')
    m.disco(6,4.7,2.7,3.5,'8fb2c4',.3,20)
    m.disco(7,4.6,2.45,3.,'e6eef0',.16,16)
    m.forma(6,[(8.1,2.7),(9.6,3.9),(9.2,2.7)],'8fb2c4')
    m.forma(6,[(8.1,2.7),(9.2,2.7),(9.6,1.5)],'8fb2c4')
    m.disco(7,2.1,3.,.22,'22303a',n=8)
    m.tratto(8,[(2.9,3.5),(3.1,2.7),(2.9,1.9)],.16,'5d8297')
    for a in (3.6,6.6):
        m.disco(8,a,3.5,.5,'d99a70',n=10)
    m.campo(4,4.4,6.1,5.6,6.9,'cf8f66')
    m.disco(5,5,7.55,1.25,'d99a70',1.05)
    m.forma(6,[(3.8,7.7),(4.3,7.2),(5.7,7.2),(6.2,7.7),(6.05,6.5),(5.,5.8),(3.95,6.5)],'f3efe6')
    for a in (4.55,5.45):
        m.disco(6,a,7.95,.13,'22303a',n=6)
    m.forma(7,[(3.7,8.3),(6.3,8.3),(6.5,8.95),(5.,9.6),(3.5,8.95)],'26436f')
    m.campo(8,3.5,8.2,6.5,8.46,'1b2f52')
    m.forma(7,[(4.,6.35),(6.,6.35),(5.35,5.75),(4.65,5.75)],'d8402f')


def circo(m):
    """A travelling circus under the stars, an acrobat balances on a ball."""
    m.campo(0,0,0,10,10,'2f4a86')
    m.campo(1,0,0,10,.8,'5d8a4d')
    for a,b,r in ((1.1,8.6,.3),(2.5,9.3,.22),(3.1,7.7,.2),(7.3,9.2,.28),(8.9,8.8,.22),(9.3,6.9,.25),(.8,6.4,.22),(7.6,7.3,.18)):
        m.forma(1,[(a+r*(1. if k%2 == 0 else .4)*cos(k*pi/4),b+r*(1. if k%2 == 0 else .4)*sin(k*pi/4)) for k in range(8)],'f7d667')
    def tenda(a, half, b, top, n):
        for i in range(n):
            u, v = a-half+2*half*i/n, a-half+2*half*(i+1)/n
            m.campo(2,u,.6,v,b,'e2482f' if i%2 else 'f8f0dd')
            u, v = a-1.12*half+2.24*half*i/n, a-1.12*half+2.24*half*(i+1)/n
            m.forma(3,[(u,b),(v,b),(a,top)],'f8f0dd' if i%2 else 'e2482f')
            m.disco(4,(u+v)/2,b,(v-u)/2,'f3b94c',.8,6,pi,2*pi)
    tenda(3.9,3.3,3.6,7.6,8)
    m.forma(4,[(3.1,.6),(4.7,.6),(3.9,2.9)],'22305a')
    m.tratto(4,[(3.9,7.4),(3.9,9.)],.13,'f8f0dd')
    m.forma(5,[(3.95,8.2),(5.5,8.6),(3.95,9.)],'f3b94c')
    m.disco(4,8.4,1.75,1.15,'f3b94c')
    m.disco(5,8.4,1.75,.62,'2f8f8a')
    for a,b in ((8.1,8.),(8.7,8.8)):
        m.tratto(5,[(a,2.8),((a+8.4)/2+.12*(a-8.4),3.6),(8.4,4.4)],.36,'f0c9a4')
    m.forma(6,[(8.05,4.2),(8.75,4.2),(8.9,5.6),(7.9,5.6)],'d8402f')
    m.tratto(6,[(8.1,5.4),(7.1,6.4)],.3,'f0c9a4')
    m.tratto(6,[(8.7,5.4),(9.7,6.4)],.3,'f0c9a4')
    m.disco(6,8.4,6.2,.55,'f0c9a4',1.05,12)
    m.disco(7,8.4,6.5,.5,'6b412b',.6,8,0.,pi)


def sardine(m):
    """Four fat sardines, blue and silver."""
    m.campo(0,0,0,10,10,'f5d999')
    m.campo(1,0,0,10,.7,'e2894a')
    m.campo(1,0,9.3,10,10,'e2894a')
    for j,(b,s) in enumerate(((2.,1),(4.1,-1),(6.2,1),(8.2,-1))):
        def x(a):
            return 5+s*a
        m.disco(2,x(.5),b,3.7,'3f7fa8',.24,20)
        m.disco(3,x(.6),b-.28,3.1,'e4edf0',.15,16)
        m.forma(2.6,[(x(-2.9),b),(x(-4.5),b+.95),(x(-4.05),b)],'3f7fa8')
        m.forma(2.6,[(x(-2.9),b),(x(-4.05),b),(x(-4.5),b-.95)],'3f7fa8')
        m.forma(3,[(x(-.4),b+.75),(x(1.),b+.7),(x(.1),b+1.25)],'2c5f86')
        m.disco(4,x(3.2),b+.14,.24,'f8f0dd',n=8)
        m.disco(5,x(3.2),b+.14,.12,'22303a',n=6)
        m.tratto(4,[(x(2.5),b+.62),(x(2.2),b),(x(2.5),b-.62)],.14,'2c5f86')
        for i in range(4):
            m.disco(4,x(1.4-.9*i),b+.34,.16,'2c5f86',n=6)


def veliero(m):
    """A lugger with an orange sail before the evening sun."""
    m.campo(0,0,0,10,10,'f8dc9c')
    m.disco(1,3.,4.4,2.5,'ee7d4d')
    m.campo(2,0,0,10,3.3,'35799a')
    for j in range(3):
        m.tratto(3,[(.6+.5*j,.6+.9*j),(2.6+.5*j,.75+.9*j),(4.6+.5*j,.6+.9*j)],.16,'cfe6e6')
    m.forma(4,[(3.6,2.),(8.4,2.),(9.4,3.7),(2.9,3.5)],'8c3b2a')
    m.forma(5,[(2.95,3.35),(9.3,3.5),(9.4,3.85),(2.85,3.65)],'f8f0dd')
    m.tratto(4,[(6.1,3.6),(6.1,9.6)],.2,'5a3626')
    m.forma(5,[(3.5,4.2),(8.6,4.4),(7.9,8.),(4.2,9.3)],'f0a02f')
    m.forma(6,[(3.5,4.2),(8.6,4.4),(8.4,5.5),(3.65,5.3)],'b8442c')
    m.disco(6,5.9,7.1,.95,'b8442c')
    for a,b in ((1.5,8.4),(2.7,9.1),(9.,8.9)):
        m.tratto(2,[(a-.6,b+.3),(a,b),(a+.6,b+.3)],.16,'f8f0dd')


def gatto_dipinto(m):
    """A big black cat looks out of a painted window."""
    m.campo(0,0,0,10,10,'f0b0a0')
    m.campo(1,1.2,1.2,8.8,9.4,'f8f0dd')
    m.campo(2,1.9,1.9,8.1,8.7,'8fc3dc')
    m.campo(3,.8,.9,9.2,1.7,'c96b45')
    m.disco(4,5,3.6,1.9,'2b2a30',1.05,18)
    m.disco(5,5,6.2,1.45,'2b2a30',.9,18)
    for s in (-1,1):
        m.forma(5,[(5+s*1.35,6.6),(5+s*1.25,8.4),(5+s*.35,7.4)],'2b2a30')
        m.disco(6,5+s*.6,6.4,.33,'f3cf4a',n=10)
        m.disco(7,5+s*.6,6.4,.13,'2b2a30',1.8,6)
        for k in (-.12,.12):
            m.tratto(6,[(5+s*.5,5.75),(5+s*2.2,5.75+k*3)],.06,'f8f0dd')
    m.tratto(5,[(6.4,2.2),(7.6,2.6),(7.7,4.2),(7.1,4.9)],.5,'2b2a30')
    m.disco(6,5,5.85,.16,'e79a94',n=6)


def girasoli(m):
    """Three sunflowers taller than the door."""
    m.campo(0,0,0,10,10,'b7d9e4')
    m.campo(1,0,0,10,1.1,'8a6a45')
    for a,b,r in ((2.4,6.2,1.7),(7.5,5.6,1.55),(5.,8.,1.6)):
        m.tratto(2,[(a+.2,.9),(a-.1,b/2),(a,b)],.32,'4f7d3a')
        for s,t in ((1,.35),(-1,.5)):
            m.forma(3,[(a,b*t),(a+s*.9,b*t+.65),(a+s*1.7,b*t+.4),(a+s*.9,b*t-.05)],'6a9a46')
        for k in range(14):
            t = k*2*pi/14
            m.forma(4,[(a+.5*r*cos(t-.2),b+.5*r*sin(t-.2)),(a+r*cos(t),b+r*sin(t)),(a+.5*r*cos(t+.2),b+.5*r*sin(t+.2))],'f5b81f')
        m.disco(5,a,b,.56*r,'7a4a26',n=14)
        m.disco(6,a,b,.3*r,'54321c',n=10)


def tetto(q, w, l, z, rise, m, style='capanna', o=.14, wall=None, colmo='Coppo chiaro'):
    """A low roof of curved tiles over a plan of w x l that is centred on q."""
    a, b = w/2+o, l/2+o
    if style in ('capanna','fronte'):
        f = q if style == 'capanna' else Plot(q,0,0,0,pi/2)
        if style == 'fronte':
            a, b, w, l = b, a, l, w
        drop = rise*o/(l/2)
        for near,far in (((-b,z-drop),(0.,z+rise)),((0.,z+rise),(b,z-drop))):
            slab(f,[(u,v,h) for v,h in (near,far) for u in (-a,a)],m,.06)
        for s in (-1,1):
            tri = [(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,0.,z+rise-.02)]
            f.face(tri if s > 0 else tri[::-1],wall)
        f.tube((-a-.015,0,z+rise+.06),(a+.015,0,z+rise+.06),.05,colmo,n=6)
        return
    e, g = (max(.03,a-.94*b),.012) if w >= l else (.012,max(.03,b-.94*a))
    base, top = [(-a,-b),(a,-b),(a,b),(-a,b)], [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.04,colmo,n=5)
    q.tube((-e,-g,z+rise),(e,g,z+rise),.05,colmo,n=6)


def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a surround, a sill and open shutters in the wall v = y."""
    glass = glass or caso.choice(panes)
    quad(f,u,y-.012,z-.04,w+.1,h+.08,trim)
    quad(f,u,y-.022,z,w,h,glass)
    if detail > 1:
        f.block(u,y-.035,z-.05,w+.16,.07,.035,trim)
        quad(f,u,y-.03,z,.022,h,'joinery')
        quad(f,u,y-.03,z+.62*h,w,.018,'joinery')
    if shutter:
        for s in (-1,1):
            if detail > 1:
                f.block(u+s*(.77*w+.03),y-.03,z+h/2,.52*w,.03,h+.03,shutter)
            else:
                quad(f,u+s*(.77*w+.03),y-.018,z-.01,.52*w,h+.02,shutter)


def balcone(f, u, y, z, w, reach=.26, h=.34):
    f.block(u,y-reach/2,z-.03,w,reach,.06,'Banchina')
    f.block(u,y-reach+.012,z+h,w,.022,.024,'Ferro')
    n = max(4,round(w/.09))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.015,h,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.01),y-reach/2,z+h,.022,reach,.022,'Ferro')


def camino(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,caso.choice(('Intonaco panna','Mattone','Intonaco bianco')))
    q.block(u,v,z1+.05,w*.7,w*1.1,.1,'reveal')
    slab(q,[(u-.75*w,v-w,z1+.1),(u,v-w,z1+.2),(u-.75*w,v+w,z1+.1),(u,v+w,z1+.2)],'Coppo',.03)
    slab(q,[(u,v-w,z1+.2),(u+.75*w,v-w,z1+.1),(u,v+w,z1+.2),(u+.75*w,v+w,z1+.1)],'Coppo',.03)


def tenda_a_righe(f, u, y, z, w, reach, tones, drop=.3):
    """A striped awning that slopes down from the wall."""
    n = max(4,round(w/.2))
    for i in range(n):
        a, b = u-w/2+w*i/n, u-w/2+w*(i+1)/n
        slab(f,[(a,y-reach,z-drop),(b,y-reach,z-drop),(a,y-.01,z),(b,y-.01,z)],tones[i%2],.02)
        f.block((a+b)/2,y-reach,z-drop-.05,b-a,.018,.12,tones[i%2])


def bucato(p, a, b, seed, k=1.):
    """Washing on a line between two points."""
    r, (x,d,z), (u,v,w) = Random(seed), a, b
    L, sag = hypot(u-x,v-d), .05*hypot(u-x,v-d)
    def at(t):
        return x+(u-x)*t, d+(v-d)*t, z+(w-z)*t-4*sag*t*(1-t)
    for i in range(6):
        p.tube(at(i/6),at((i+1)/6),.008,'Corda',n=3)
    turn, t = atan2(v-d,u-x), .06
    while t < .92:
        w_, h = r.uniform(.16,.32)*k, r.uniform(.2,.38)*k
        tone = r.choice(('Tela bianca','Tela bianca','Tela rossa','Tela blu','Tela gialla','f2efe8','7fb0cf','d98aa0'))
        q = Plot(p,*at(t+w_/2/L),turn)
        if r.random() < .4:
            pts = [(-.5,-1.),(.5,-1.),(.5,-.42),(.78,-.5),(.88,-.2),(.4,0.),(-.4,0.),(-.88,-.2),(-.78,-.5),(-.5,-.42)]
            polygon(q,[(a_*w_*.8,b_*h) for a_,b_ in pts],-.006,.012,tone)
        else:
            q.block(0,0,-h/2,w_,.012,h,tone)
        t += (w_+r.uniform(.05,.12)*k)/L


def casa(p, x, d, w, l, turn=0., *, s=1.1, floors=2, wall='Intonaco rosa', roof='Coppo', trim='Intonaco bianco', style='capanna',
         shutter='Persiane verdi', bays=None, door=None, blind=(), detail=2, stacks=1, z=0., murale=None, balcony=False, trattoria=None):
    """A low house of the quarter, w x l round (x, d). Its front looks towards -v. blind lists the party walls: 1 right, 3 left."""
    q = Plot(p,x,d,z,turn)
    h = floors*s+.12*s
    flat = style == 'terrazza'
    q.block(0,0,(h-.4)/2,w,l,h+.4,wall)
    n = bays or max(1,round(w/(1.02*s)))
    door = (n-1 if caso.random() < .5 else 0) if door is None else door
    for side,face in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if face < .05 or side in blind:
            continue
        span, out = (l,w/2) if side%2 else (w,l/2)
        f = Plot(q,0,0,0,side*pi/2)
        m = n if side == 0 else max(1,round(span/(1.5*s)))
        f.block(0,-out,.1*s,span+.03,.05,.2*s,'Zoccolo')
        f.block(0,-out-.02,h-.05,span+.08,.12,.08,trim)
        if side == 0 and murale:
            k = min(w-.24*s,h-.4*s)
            murale(Dipinto(f,0,-out,.26*s,k*1.02,k))
            continue
        for j in range(floors):
            for i in range(m):
                u = ((i+.5)/m-.5)*span*.96
                if side == 0 and j == 0 and trattoria:
                    arch(f,u,-out-.012,0.,.72*s,.86*s,.3*s,trim,8)
                    arch(f,u,-out-.024,0.,.6*s,.8*s,.26*s,'honey',8)
                    quad(f,u,-out-.034,0.,.03,.76*s,'Persiane verdi')
                    f.block(u,-out-.035,.5*s,.6*s,.03,.03,'Persiane verdi')
                elif j == 0 and side == 0 and i == door:
                    quad(f,u,-out-.034,0.,.5*s,.84*s,trim)
                    quad(f,u,-out-.044,0.,.38*s,.77*s,caso.choice(('Legno','Persiane verdi','Persiane blu','Persiane brune')))
                    f.block(u,-out-.09,.03,.6*s,.14,.06,'Banchina')
                    for t in (-1,1):
                        if caso.random() < .7:
                            vasi.append((*f.point(u+.42*s*t,-out-.16,0.)[:2],0.,.1*s))
                elif side == 0 and balcony and j == floors-1 and i == n//2:
                    quad(f,u,-out-.012,j*s+.06,.44*s,.78*s,trim)
                    quad(f,u,-out-.022,j*s+.08,.34*s,.7*s,caso.choice(panes))
                    for t in (-1,1):
                        f.block(u+.27*s*t,-out-.03,(j+.42)*s,.17*s,.03,.72*s,shutter)
                    balcone(f,u,-out,j*s+.06,.95*s)
                    fioriere.append((f.point(u,-out-.27,j*s+.42),f,.85*s))
                else:
                    finestra(f,u,-out,(j+.33)*s,.29*s,.46*s,trim,shutter if side == 0 else None,detail)
                    if side == 0 and detail > 1 and caso.random() < .6:
                        fioriere.append((f.point(u,-out-.08,(j+.33)*s+.02),f,.36*s))
        if side == 0 and detail > 1 and floors > 1 and not trattoria and not balcony and stesi.random() < .42:
            bucato(p,f.point(-.4*span,-out-.17,1.24*s),f.point(.4*span,-out-.17,1.24*s),stesi.randrange(999),.92*s)
        if side == 0 and trattoria:
            tenda_a_righe(f,0,-out,1.02*s,.94*w,.62*s,trattoria,.24*s)
    if flat:
        for v,k,o in ((0.,l,w/2-.05),(1.,w,l/2-.05)):
            for t in (-1,1):
                if v:
                    q.block(0,t*o,h+.165,w,.1,.33,wall)
                    q.block(0,t*o,h+.35,w+.05,.15,.05,trim)
                else:
                    q.block(t*o,0,h+.165,.1,l-.2,.33,wall)
                    q.block(t*o,0,h+.35,.15,l-.25,.05,trim)
        q.block(0,0,h+.02,w-.2,l-.2,.04,'Mattone')
        for t in (-1,1):
            q.vertical(t*(w/2-.3),.1*l,h+.04,h+1.,.025,'Ferro',n=5)
        bucato(p,q.point(-w/2+.3,.1*l,h+.98),q.point(w/2-.3,.1*l,h+.98),round(97*x+d))
        for t in (-.3,.05,.34):
            vasi.append((*q.point(t*w,-l/2+.24,0.)[:2],z+h+.04,.1*s))
        return q
    b = w if style == 'fronte' else l
    rise = .175*b+.05 if style != 'padiglione' else .19*min(w,l)+.06
    tetto(q,w,l,h,rise,roof,style,.12*s,wall,'Coppo chiaro' if roof != 'Coppo chiaro' else 'Coppo')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.3)*w*caso.uniform(.7,1.1), (.16 if i < 2 else -.2)*l*caso.uniform(.4,1.2)
        camino(q,u,v,h,h+rise*.8+caso.uniform(.2,.4)*s,.17*s)
    return q


def fila(p, x, d, turn, s, special=(), *, seed=1, side=1, end=None, walls=pareti, detail=2, floors=(2,2,2,2,3), w=(1.95,2.65), l=(2.3,2.8), gaps=.22,
         styles=('capanna','fronte','capanna','fronte','padiglione','terrazza')):
    """Houses side by side along a lane, from the water (x, d) inland: to the right with side=1. special holds the choices for the first ones."""
    r, at, i, last, out, accosto = Random(seed), 0., 0, None, [], ()
    while True:
        own = dict(special[i]) if i < len(special) else {}
        k, m = own.pop('w',r.uniform(*w))*s, own.pop('l',r.uniform(*l))*s
        gap = own.pop('gap',r.uniform(.6,1.)*s if r.random() < gaps else 0.)
        a, b = x+side*(at+k/2)*cos(turn), d+side*(at+k/2)*sin(turn)
        # The last tab looks further round the right-hand edge.
        if abs(a)-k/2 > lente.reach(b)+.6+(.066*max(0.,-b) if side > 0 else 0.) or (end is not None and at+k > end):
            return out
        o = m/2+r.uniform(-.05,.09)
        a, b = a-o*sin(turn), b+o*cos(turn)
        wall = r.choice([c for c in walls if c != last])
        look = dict(s=s*r.uniform(.95,1.05),floors=r.choice(floors),wall=wall,roof=r.choice(tegole),style=r.choice(styles),shutter=r.choice(imposte),
                    stacks=r.choice((1,1,2)),blind=accosto+(() if gap else (2-side,)),balcony=r.random() < .3,detail=detail)
        look.update(own)
        last = look['wall']
        out.append((casa(p,a,b,k+.01,m,turn,**look),k,m,look['s']))
        plots.reserve(a,b,k,m,turn,fixed=True)
        at += k+gap
        accosto = () if gap else (2+side,)
        i += 1


# Every lane runs down to the water. The first houses of each row are chosen, the murals show motifs of our own.
borgo = city_parts()
righe = [
    fila(borgo,.75,-61.,.1,1.32,(dict(w=2.1,l=2.5,style='fronte',floors=2,wall='Intonaco panna',murale=fisarmonicista,gap=1.05,stacks=1,roof='Coppo'),
                                 dict(w=2.3,l=2.4,style='capanna',floors=2,wall='Intonaco celeste',shutter='Persiane bianche',balcony=True,gap=0.,roof='Coppo rosa'),
                                 dict(w=2.,style='fronte',floors=2,wall='Intonaco cotto',shutter='Persiane verdi')),seed=3),
    fila(borgo,8.3,-50.,.1,1.24,(dict(w=2.2,style='fronte',floors=2,wall='Intonaco rosa',murale=gatto_dipinto,gap=0.),),seed=5),
    fila(borgo,2.3,-38.8,.07,1.16,(dict(w=2.1,l=2.4,style='fronte',floors=2,wall='Intonaco celeste',murale=marinaio,gap=0.),
                                   dict(w=2.6,l=2.4,style='capanna',floors=2,bays=3,wall='Intonaco giallo',shutter='Persiane blu',trattoria=('Tela rossa','Tela bianca'),gap=.7,stacks=2),
                                   dict(w=2.2,style='capanna',wall='Intonaco rosa')),seed=8),
    fila(borgo,4.85,-29.4,.08,1.08,(dict(w=2.2,l=2.3,style='fronte',floors=2,wall='Intonaco cotto',murale=sardine,gap=0.),
                                    dict(w=2.3,style='terrazza',floors=2,wall='Intonaco salvia',shutter='Persiane brune',gap=.7)),seed=12),
    fila(borgo,6.8,-20.6,.07,1.,(dict(w=2.2,l=2.2,style='fronte',floors=2,wall='Intonaco celeste',murale=circo,gap=0.),
                                  dict(w=2.2,style='fronte',floors=2,wall='Intonaco rosa',murale=girasoli,gap=0.)),seed=15),
    fila(borgo,8.65,-12.6,.08,.94,(dict(w=2.1,l=2.2,style='capanna',floors=2,wall='Intonaco giallo',shutter='Persiane verdi',gap=0.),
                                  dict(w=2.,style='fronte',floors=2,wall='Intonaco rosso',murale=veliero)),seed=18),
    fila(borgo,10.1,-5.2,.07,.88,(dict(w=2.1,l=2.1,style='fronte',floors=2,wall='Intonaco rosa',shutter='Persiane bianche'),),seed=22)]
borgo.draw('Borgo San Giuliano',0,0,0)
# Climbers at the corners of a few fronts: row, house, side of the corner, height and spread over the wall.
for i,j,t,h,w in ((0,1,1,1.9,1.),(0,2,-1,1.2,.5),(2,1,1,1.7,.9),(2,2,1,1.9,.8),(3,1,-1,1.6,.8),(1,2,1,1.8,.9),(5,0,-1,1.8,.7)):
    q, k, m, e = righe[i][j]
    rampicanti.append((q,t*(k/2-.1),-m/2-.05,h*e,w*e,-t))
group('13  •  Citta vecchia')
antiche = ('Intonaco ocra','Intonaco panna','Intonaco crema','Intonaco tortora','Intonaco bianco','Intonaco crema','Mattone')
vecchia = city_parts()
for x,d,t,s,seed in ((-12.6,5.4,.07,.86,31),(-14.4,11.6,.1,.82,32),(-15.8,17.6,.12,.78,33)):
    fila(vecchia,x,d,t,s,seed=seed,side=-1,walls=antiche,detail=1,floors=(2,3,3),w=(2.1,3.1),l=(2.5,3.),styles=('capanna','capanna','padiglione','fronte'))
vecchia.draw('Corso di Augusto',0,0,0)
# San Giuliano goes on beyond the right-hand end of the bridge.
oltre = city_parts()
for x,d,t,s,seed in ((12.6,5.4,.06,.9,41),(14.4,11.6,.09,.86,42)):
    fila(oltre,x,d,t,s,seed=seed,detail=1)
oltre.draw('Via Marecchia',0,0,0)


def castel_sismondo(q):
    """The brick castle of the Malatesta: a compact block between square towers on battered feet."""
    m = 'Mattone'
    def torre(u, v, w, h, scarp=.34):
        rings(q,[[(u+i*(w/2+e),v+j*(w/2+e),z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,e in ((-.6,scarp*1.2),(.42*h,0.),(h,0.))],m)
        q.block(u,v,.42*h,w+.08,w+.08,.07,'Banchina')
        for k in range(4):
            f = Plot(q,u,v,0.,k*pi/2)
            for i in range(5):
                f.block((i-2)*.22*w,-w/2-.05,h-.06,.09,.12,.16,'Banchina')
            for i in (-1,0,1):
                f.block(i*.37*w,-w/2-.02,h+.3,.2*w,.12,.22,m)
            for z in (.55,.76):
                quad(f,0,-w/2-.012,z*h,.13,.26,'reveal')
        q.block(u,v,h+.1,w+.2,w+.2,.2,m)
    q.block(0,0,.75,5.8,3.6,2.7,m)
    q.block(0,-1.8,2.16,5.8,.24,.12,'Banchina')
    for i in range(13):
        q.block(-2.76+.46*i,-1.84,2.31,.25,.18,.2,m)
    tetto(q,4.4,2.5,2.1,.55,'Coppo rosa','padiglione')
    for u,v,w,h in ((-3.1,-1.4,1.75,2.7),(3.1,-1.4,1.6,2.45),(-.6,-1.7,1.5,3.),(-2.4,1.7,1.7,3.35),(2.9,1.6,1.6,2.9)):
        torre(u,v,w,h)
    quad(q,1.35,-1.812,0.,1.,1.5,'Banchina')
    arch(q,1.35,-1.822,0.,.7,1.2,.35,'reveal',8)
    # The chequered band of the family above the gate.
    for i in range(6):
        for j in range(2):
            quad(q,1.35+(i-2.5)*.14,-1.824,1.62+.12*j,.14,.12,'Vernice blu' if (i+j)%2 else 'Istria chiara')
    for u in (-2.,.5,2.1):
        for z in (.95,1.55):
            quad(q,u,-1.812,z,.22,.32,'smoke')


for name,tone in (('Vernice blu','2f5f8f'),('Vernice rossa','b93a2c'),('Vernice verde','3f7d5c'),('Vernice bianca','f4efe2'),('Vernice nera','2f2c2b'),('Vernice gialla','eabf43'),
                  ('Vernice celeste','7fb6d3')):
    surface(name,tone,.42)
town = bd.City('Rimini',214,near=19.,far=104.,top=.424,level=-.03,turn=.36,shrink=.42,cell=(8.2,6.4),storey=.47,pitch=.34,street=.5,haze=(.05,.42),
               paint=70.,start=16.)
p = city_parts()
castel_sismondo(Plot(p))
castello = (-9.9,25.4,-.05,.2)
town.put(p,castello[0],castello[1],castello[3],name='Castel Sismondo',haze=.09,flood=.35,clear=.8,scale=.98)
asta = Plot(city_parts(),*castello,.98).point(-.6,-1.7,0.)
mastio = city_parts()
mastio.vertical(*asta[:2],2.1,3.55,.022,'Ferro',n=6)
mastio.draw('Asta',0,0,0)
tricolour('Bandiera',*asta[:2],3.51,.62,('3f8f5f','f4efe2','c4412f'),.15,vertical=True)
town.reserve(-9.3,20.2,8.,4.6,.2)
town.put(bd.tower(7.,1.05,wall='d3a98a',head='pyramid',cap='c98d66',clock=False,storeys=5),*town.spot(-15.6,.449),.25,name='Campanile di Sant’Agostino',flood=.35)
town.put(bd.tower(4.7,.8,wall='d6ae8e',head='pyramid',cap='c98d66',clock=False,storeys=4),*town.spot(-4.75,.447),.4,flood=.3)
town.put(bd.church(5.4,wall='cream',head='dome',cap='copper'),*town.spot(3.7,.452),.7,flood=.25)
town.put(bd.church(5.4,wall='d6ae8e',roof='Coppo rosa',head='pyramid',cap='c98d66',pointed=True),17.2,19.,-.5,name='San Giuliano Martire',haze=.05,flood=.3)
for u,top,h,w,t,wall in ((-11.6,.441,3.7,.62,.3,'e8cfae'),(-7.7,.4375,3.,.52,.6,'d9b190'),(6.6,.438,3.3,.55,.2,'ecd9ba'),(11.2,.441,3.5,.6,.5,'d9b190'),(13.8,.4345,2.9,.5,.1,'e8cfae'),
                      (19.4,.442,3.7,.62,.4,'e3c39d'),(-19.8,.439,3.4,.58,.2,'d9b190')):
    town.put(bd.tower(h,w,wall=wall,head='pyramid',cap='c4875f',clock=False,storeys=3),*town.spot(u,top),t,name='Campanile',flood=.22)
parco = [(3.,10.),(5.,24.),(9.,44.),(13.,70.),(15.,100.)]


def quartieri(x, d):
    e = bd._apart(parco,x,d)[0]
    if e < 7.6-.05*d:
        return 'park' if d < 42. or (x*3+d)%5 < 3 else 'field'
    if x < 1. and d < 54.:
        return 'old'
    if d > 76.:
        return ('field','copse','villas','field','villas')[int(x*2.7+d*1.9)%5]
    return 'quarter' if (x*5+d)%7 > 3. and d > 34. else 'villas'


town.fill(quartieri,walls=('f6e4c4','efcf98','e6ac86','e3c9a2','f3dfc0','cd8a68','e9c39a'),roofs=('c07c4e','b06c46','cd925f','a0603f'),old=('gable','gable','hip'),
          roof=('hip','gable','hip'),floors=(2,3,3),rise=.17,lamps=0,cypress=.16,pines=.26,lit=.32,apron=.5,
          where=lambda x,d: d > 19. or (abs(x) > 12. and d > 21.))

group('14  •  Orizzonte')
bd.mountains('Alpe della Luna',[(-24,1.6),(-17,2.1),(-11,1.7),(-6,2.),(-2,1.8),(2.6,2.1),(5.6,1.5),(9.5,1.3),(14,2.),(19,1.6),(24,1.9)],d=214.,foot=.421,haze=.58,rugged=.45,seed=5)
bd.mountains('Montefeltro',[(-24,1.),(-19,1.4),(-14,1.1),(-9,1.5),(-4,1.1),(1.8,1.2),(3.4,1.5),(5.6,1.),(8.4,.8),(10.4,1.5),(12.2,1.2),(15,1.7),(19,1.),(24,1.4)],d=200.,
             foot=.422,haze=.45,rugged=.6,seed=8)
titano = bd.mountains('Monte Titano',[(-8.6,.1),(-7.,.85),(-5.6,1.3),(-4.4,1.62),(-3.5,2.),(-3.1,2.3),(-2.7,2.42),(-2.2,2.25),(-1.5,2.78),(-.95,2.92),(-.4,2.66),(.3,2.68),(.75,2.76),(1.15,2.6),
                                      (1.6,1.75),(2.5,1.45),(3.9,1.1),(5.4,.75),(7.2,.1)],d=184.,foot=.4225,haze=.31,rugged=.95,seed=12,rock=('c3b7a4','857b70'),cover=('5f7259','7c8a62'),
                      treeline=.62,extent=10.,detail=1.25)
colline = bd.hills('Colline',[(-24,1.6),(-18,2.1),(-12.5,2.3),(-8,1.7),(-4.6,1.05),(-1.2,.72),(2.4,.95),(5.4,.78),(8.4,1.05),(11.2,1.7),(13,1.85),(16.4,1.2),(20,1.),(24,1.4)],
                   d=128.,foot=.4245,haze=.2,seed=9,lights=50)
vicino, lontano = 1/lente.scale(128.), 1/lente.scale(184.)


def sul(u, t, lift=.06):
    x, d, z = colline.slope(u,t)
    return x, d-2*lift, z+lift


def campo(b, u, t, w, h, tone, viti=0):
    """A field on the slope, w wide in the frame, with rows of vines."""
    def at(i, j, lift=.06):
        return sul(u+w*(i-.5)+.3*w*(j-.5),t+h*j,lift)
    for i in range(6):
        for j in range(3):
            b.face([at(i/6,(j+1)/3),at((i+1)/6,(j+1)/3),at((i+1)/6,j/3),at(i/6,j/3)],tone)
    for k in range(viti):
        a, c = (k+.25)/viti, (k+.75)/viti
        for j in range(3):
            b.face([at(a,(j+1)/3,.12),at(c,(j+1)/3,.12),at(c,j/3,.12),at(a,j/3,.12)],'4f6f38')


def podere(b, u, t, seed):
    """A farmhouse on the hill with its cypresses."""
    r, k = Random(seed), vicino
    x, d, z = sul(u,t)
    w, h = r.uniform(.42,.62)*k, r.uniform(.2,.28)*k
    b.block(x,d,z+h/2-.2*k,w,.6*w,h+.4*k,r.choice(('f3dfb9','e8b98d','f6ead2')))
    rings(b,[[(x+i*w*.56,d+j*w*.36,z+h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(x+i*w*.28,d,z+h+.12*k) for i in (-1,1,1,-1)]],'b8704a')
    if r.random() < .5:
        b.block(x-.4*w,d,z+.6*h,.24*w,.24*w,1.9*h,'e8b98d')
    for i in (-1,0,1):
        b.block(x+i*.3*w,d-.305*w,z+.55*h,.1*w,.02,.4*h,'ffd9a0' if i == 0 else '4c4a50')
    for i in range(r.randrange(3,7)):
        e, c = sul(u+r.choice((-1,1))*r.uniform(.4,.95),t+r.uniform(-.05,.07)), r.uniform(.3,.46)*k
        lathe(b,e[0],e[1],[(e[2]-.1*k,.05*c),(e[2]+.25*c,.14*c),(e[2]+.6*c,.12*c),(e[2]+c,.005)],'2f4a33',6)


b, r = city_parts(), Random(77)
for u,t,w,h,tone,n in ((-7.4,.32,1.5,.24,'9bab58',9),(-5.4,.5,1.2,.24,'c9b46a',0),(-2.9,.42,1.4,.26,'8fa552',8),(.3,.4,1.3,.28,'b9b468',0),(2.4,.3,1.5,.3,'93a855',10),
                       (4.6,.42,1.3,.26,'c4ae62',0),(7.,.3,1.5,.3,'97a957',9),(9.3,.42,1.4,.26,'a9b05c',0),(11.6,.34,1.6,.26,'8ea351',10),(14.4,.36,1.7,.24,'c9b46a',0),
                       (17.,.4,1.7,.26,'94a656',9),(20.6,.38,1.6,.26,'b4b162',0),(-10.6,.3,1.6,.22,'8fa552',10),(-13.6,.4,1.7,.24,'bfb064',0),(-16.8,.34,1.7,.22,'97a957',9),
                       (-20.4,.4,1.7,.24,'c4ae62',0)):
    campo(b,u,t,w,h,tone,n)
for i,(u,t) in enumerate(((-8.3,.16),(-6.3,.3),(-4.1,.22),(-1.7,.24),(1.3,.2),(3.6,.16),(5.7,.26),(8.2,.12),(10.3,.2),(12.7,.08),(15.6,.2),(18.6,.22),(22.,.16),(-11.8,.1),(-15.,.2),
                          (-18.6,.14),(-22.,.2))):
    podere(b,u,t,50+i)
bd.put(b,'Poderi',0,0,0,haze=.2,paint=True)


def rocca(w, h, wall, turret=0.):
    """One of the three towers on the crest of the mountain, in frame metres."""
    b, m = city_parts(), 'b19c82'
    b.block(0,0,h/2-.3,w,w,h+.6,m)
    b.block(0,0,h+.03,1.3*w,1.3*w,.07,m)
    for i in (-1,0,1):
        for j in (-1,1):
            b.block(i*.5*w,j*.52*w,h+.11,.24*w,.24*w,.1,m)
    if wall:
        b.block(.1*wall,-.6*w,-.05,wall,.08,.5,m)
        for i in range(round(wall/.13)):
            b.block(.1*wall-wall/2+.065+.13*i,-.6*w,.23,.07,.08,.07,m)
    if turret:
        b.block(turret,-.3*w,.12,.16,.16,.7,m)
        lathe(b,turret,-.3*w,[(.47,.13),(.62,.005)],'9a5f48',4,pi/4)
    return b


for name,u,h,w,wall,turret in (('Montale',-2.7,.46,.15,0.,0.),('Cesta',-.95,.52,.19,.62,0.),('Guaita',.5,.42,.24,.78,-.3)):
    x, d, z = titano.crest(u)
    bd.put(rocca(w,h,wall,turret),name,x,d,z,0.,haze=.2,paint=True,scale=lontano)
# The rock of Verucchio with the first castle of the Malatesta.
x, d, z = colline.crest(12.6)
b = bd.castle(1.05,1.5,wall='c9a987',roof='b0714e',style='fort')
bd.put(b,'Verucchio',x,d,z-.15,.2,haze=.2,paint=True,scale=vicino*.8)
town.stats()


group('15  •  Barche')
for name,tone,shade in (('Vela ocra','eba63c','cd8526'),('Vela ruggine','b9482b','95351e'),('Vela gialla','f6d153','deb036'),('Vela bruna','8e4a30','6d3622'),
                        ('Vela bianca','f6ecd6','dccfb4'),('Vela arancio','e97b34','c75f21'),('Vela blu','35608f','264a72')):
    surface(name,tone,.85,texture=(shade,(1.6,1.6,.8),.004))


def scafo(q, L, B, H, tones):
    """A round-bowed wooden hull. The bow points along +u, w = 0 is the waterline."""
    n, prof, secs, deck = 14, ((1.,1.),(.98,.66),(.88,.3),(.5,-.2),(-.5,-.2),(-.88,.3),(-.98,.66),(-1.,1.)), [], []
    for i in range(n+1):
        t = 2*i/n-1
        beam = max(.02,B/2*max(0.,1-abs(t)**(2.4 if t > 0 else 3.6))**.6)
        sheer = H*(1+.55*max(0.,t)**2.2+.2*max(0.,-t)**2)
        secs.append([(t*L/2*(1+.05*max(0.,z)*t),v*beam,z*sheer if z > 0 else z*H) for v,z in prof])
        deck.append((t*L/2*(.97+.05*t),.86*beam,sheer))
    for a,b in zip(secs,secs[1:]):
        for j in range(7):
            q.face([a[j],b[j],b[j+1],a[j+1]],tones[(0,1,2,2,2,1,0)[j]])
    for s,end in ((1,secs[n]),(-1,secs[0])):
        for j in range(3):
            r = [end[j],end[j+1],end[6-j],end[7-j]]
            q.face(r if s < 0 else r[::-1],tones[j])
    for i,((a,b,c),(e,f,g)) in enumerate(zip(deck,deck[1:])):
        q.face([(a,-b,.62*c),(e,-f,.62*g),(e,f,.62*g),(a,b,.62*c)],'Legno chiaro')
        for s,j in ((-1,7),(1,0)):
            r = [(a,s*b,.62*c),(e,s*f,.62*g),(e,s*f,g),(a,s*b,c)]
            q.face(r if s > 0 else r[::-1],'Legno')
            r = [(a,s*b,c),(e,s*f,g),secs[i+1][j],secs[i][j]]
            q.face(r if s > 0 else r[::-1],'Legno chiaro')


def persona(q, u, v, w, h, clothes, turn=0., seduta=False):
    f, r = Plot(q,u,v,w,turn), round(97*u+31*v+h*7)
    skin, legs = ('c1845a','d99a70','a36643')[r%3], ('293445','4a595f','594236')[r//3%3]
    if seduta:
        for s in (-1,1):
            f.tube((s*.05*h,0,.05*h),(s*.05*h,-.24*h,.07*h),.045*h,legs,n=4)
            f.tube((s*.05*h,-.24*h,.07*h),(s*.05*h,-.27*h,-.14*h),.04*h,legs,n=4)
        b = 0.
    else:
        for s in (-1,1):
            f.tube((s*.05*h,0,0),(s*.03*h,0,.45*h),.042*h,legs,n=4)
        b = .39*h
    f.vertical(0,0,b,b+.42*h,.108*h,clothes,.135*h,6)
    f.vertical(0,0,b+.42*h,b+.58*h,.06*h,skin,.082*h,6)
    f.vertical(0,0,b+.53*h,b+.62*h,.095*h,('49342a','322a23','c9a279')[r%3],.06*h,6)


def vela(q, corners, tone, belly=.12, n=8):
    """A lug sail on its yard: tack, clew, peak and throat in the plane of the boat, coloured by tone(s, t)."""
    (a,b), (c,e), (g,h), (k,m) = corners
    def at(s, t, side=0.):
        u = (a+(c-a)*s)*(1-t)+(k+(g-k)*s)*t
        w = (b+(e-b)*s)*(1-t)+(m+(h-m)*s)*t
        return u, -belly*max(0.,sin(pi*s))**.8*sin(pi*(.15+.75*t))+side, w
    for i in range(n):
        for j in range(n):
            f = [((i+x)/n,(j+y)/n) for x,y in ((0,0),(1,0),(1,1),(0,1))]
            for side in (-.008,.008):
                r = [at(*v,side) for v in f]
                q.face(r if (c > a) == (side < 0) else r[::-1],tone((i+.5)/n,(j+.5)/n))
    q.tube(at(0,0),at(1,0),.022,'Legno',n=5)
    q.tube(at(-.06,1),at(1.08,1),.026,'Legno',n=5)
    return at


# Signs for the sails: lists of (level, points, colour) in the unit square of the cloth.
def cerchio(level, a, b, r, m, n=18):
    return level, [(a+r*cos(k*2*pi/n),b+r*sin(k*2*pi/n)) for k in range(n)], m


def sole(m, a=.5, b=.52, r=.13):
    return [cerchio(0,a,b,r,m)]+[(0,[(a+1.25*r*cos(t-.13),b+1.25*r*sin(t-.13)),(a+1.25*r*cos(t+.13),b+1.25*r*sin(t+.13)),(a+2.1*r*cos(t),b+2.1*r*sin(t))],m)
                                 for t in (k*pi/6 for k in range(12))]


def stella(m, a=.5, b=.5, r=.25):
    pts = [(a+r*(1. if k%2 == 0 else .4)*cos(pi/2+k*pi/5),b+r*(1. if k%2 == 0 else .4)*sin(pi/2+k*pi/5)) for k in range(10)]
    return [(0,[pts[k-1],pts[k],pts[(k+1)%10]],m) for k in range(0,10,2)]+[(0,pts[1::2],m)]


def pesce(m, eye, a=.5, b=.5, r=.27):
    return [(0,[(a+r*cos(k*pi/9),b+.42*r*sin(k*pi/9)) for k in range(18)],m),(1,[(a-.8*r,b),(a-1.45*r,b+.5*r),(a-1.3*r,b),(a-1.45*r,b-.5*r)],m),
            cerchio(1,a+.6*r,b+.08*r,.09*r,eye,8)]


def luna(m, a=.5, b=.5, r=.22):
    outer = [(a+r*cos(t),b+r*sin(t)) for t in (pi*(.35+1.3*k/12) for k in range(13))]
    inner = [(a+.42*r+.8*r*cos(t),b+.8*r*sin(t)) for t in (pi*(.42+1.16*k/12) for k in range(13))]
    return [(0,[outer[k],outer[k+1],inner[k+1],inner[k]],m) for k in range(12)]


def losanga(m, n, a=.5, b=.5, r=.3):
    return [(0,[(a-r,b),(a,b-r),(a+r,b),(a,b+r)],m),(1,[(a-.5*r,b),(a,b-.5*r),(a+.5*r,b),(a,b+.5*r)],n)]


def croce(m, a=.5, b=.55, r=.26, w=.09):
    return [(0,[(a-r,b-w),(a+r,b-w),(a+r,b+w),(a-r,b+w)],m),(1,[(a-w,b-1.2*r),(a+w,b-1.2*r),(a+w,b+r),(a-w,b+r)],m)]




def fanale(q, u, v, z, h):
    """A small lantern on a pole."""
    q.vertical(u,v,z-.1,z+h,.016,'Ferro',n=5)
    lathe(q,u,v,[(z+h,.03),(z+h+.03,.065),(z+h+.14,.075),(z+h+.17,.03)],'Globo',7)
    lathe(q,u,v,[(z+h+.165,.09),(z+h+.24,.012)],'Ferro',7)


def barca(p, x, d, turn, L, tones, sail, sign=(), H=3.4, crew=1, two=None):
    """A fishing boat of the coast with its painted lug sail, two for a second mast."""
    q = Plot(p,x,d,acqua,turn)
    scafo(q,L,.31*L,.1*L+.08,tones)
    h = .1*L+.08
    # Painted eyes on the bow, a rudder and a hatch.
    s = 1 if cos(turn) > 0 else -1
    f = q if s > 0 else Plot(q,0,0,0,pi)
    for r,m,o in ((.024*L,'Vernice bianca',0.),(.011*L,'Vernice nera',.008)):
        polygon(f,[(s*.395*L+r*cos(k*pi/5),.98*h+r*sin(k*pi/5)) for k in range(10)],-.1*L-o-.01,.02,m)
    q.block(-.53*L,0,.3*h,.03*L,.03,1.9*h,'Legno')
    q.tube((-.53*L,0,1.25*h),(-.4*L,0,1.35*h),.018,'Legno',n=4)
    q.block(-.05*L,0,.72*h,.2*L,.16*L,.16*h,'Legno chiaro')
    masts = [(.1*L,H,((.36*L,.62),(-.38*L,.7),(-.3*L,H),(.3*L,.66*H)),sail,sign)] if two is None else [
        (.26*L,.94*H,((.42*L,.62),(.03*L,.66),(.07*L,.94*H),(.38*L,.66*H)),sail,sign),(-.2*L,H,((-.02*L,.66),(-.5*L,.72),(-.42*L,H),(-.05*L,.68*H)),two,())]
    for u,top,corners,tone,marks in masts:
        q.vertical(u,.03,.1,top*.98,.042,'Legno',.026,7)
        at = vela(q,corners,tone,.12 if cos(turn) > 0 else -.12)
        for level,pts,m in marks:
            side = -.03-.008*level if cos(turn) > 0 else .03+.008*level
            f = [at(1-s if cos(turn) > 0 else s,t,side) for s,t in pts]
            area = sum(a[0]*c[2]-c[0]*a[2] for a,c in zip(f,f[1:]+f[:1]))
            q.face(f if (area > 0) == (side < 0) else f[::-1],m)
        for s in (-1,1):
            q.tube((u,.03,top*.94),(u-.2*L,s*.13*L,h),.007,'Corda',n=3)
    q.tube((.1*L if two is None else .26*L,.03,H*.9),(.52*L,0,1.45*h),.007,'Corda',n=3)
    fanale(q,-.46*L,0.,h,1.05)
    for k in range(crew):
        persona(q,-.3*L+.22*L*k,.03*L*(-1)**k,.62*h,.62,('Vela blu','Tela bianca','Vernice rossa')[(k+round(L*10))%3],turn=.6*k)
    return q


def battello(p, x, d, turn, tone, L=2.1, crew=0, oars=True):
    """A rowing boat with thwarts and shipped oars."""
    q = Plot(p,x,d,acqua,turn)
    scafo(q,L,.36*L,.28,(tone,'Vernice bianca','Vernice nera'))
    for u in (-.25,.05,.3):
        q.block(u*L,0,.23,.12,.3*L*(1-.5*abs(u)),.03,'Legno')
    if oars:
        for s in (-1,1):
            q.tube((-.3*L,s*.1*L,.27),(.38*L,s*.08*L,.3),.014,'Legno chiaro',n=4)
    if crew:
        persona(q,.05*L,0,.25,.56,'Tela rossa' if crew == 1 else 'Tela blu',-pi/2,True)
        for s in (-1,1):
            q.tube((.0,s*.1*L,.4),(-.05*L,s*.42*L,.02),.014,'Legno chiaro',n=4)
        if crew > 1:
            persona(q,-.27*L,0,.25,.54,'Vela gialla',pi/2,True)


p = city_parts()
bruno, blu = ('Vernice bianca','Vernice rossa','Vernice nera'), ('Vernice blu','Vernice bianca','Vernice nera')
verde, giallo = ('Vernice verde','Vernice gialla','Vernice nera'), ('Vernice gialla','Vernice blu','Vernice nera')
barca(p,-5.,-58.6,pi+.1,4.7,blu,lambda s,t: 'Vela ruggine' if t < .26 else 'Vela ocra',sole('Vela ruggine',.5,.62),3.95,2)
barca(p,-4.,-48.6,pi+.17,4.4,bruno,lambda s,t: 'Vela arancio' if t < .3 or t > .8 else 'Vela gialla',stella('Vela ruggine',.5,.54,.22),3.65)
barca(p,-2.5,-39.,pi+.08,4.1,verde,lambda s,t: 'Vela ruggine',pesce('Vela gialla','Vernice nera',.52,.52),3.3)
barca(p,.4,-30.2,pi+.12,3.7,giallo,lambda s,t: 'Vela gialla' if t > .24 else 'Vela blu',luna('Vela blu',.46,.58,.17),2.6)
barca(p,-8.6,-50.6,.22,4.4,verde,lambda s,t: 'Vela bianca' if s < .5 else 'Vela ruggine',(),3.6)
barca(p,-12.4,-57.6,pi+.16,4.6,bruno,lambda s,t: 'Vela ocra',losanga('Vela ruggine','Vela gialla'),3.7)
barca(p,-13.4,-44.6,.12,4.2,blu,lambda s,t: 'Vela arancio' if t > .5 else 'Vela gialla',croce('Vela bianca',.5,.6,.2,.06),3.3)
barca(p,-7.4,-67.4,pi+.08,6.2,blu,lambda s,t: 'Vela gialla' if t < .72 else 'Vela ruggine',sole('Vela arancio',.5,.4,.12),4.1,2,lambda s,t: 'Vela ruggine' if t < .72 else 'Vela gialla')
for x,d,t,tone,crew in ((-2.3,-24.4,.5,'Vernice celeste',2),(3.4,-20.6,1.2,'Vernice rossa',0),(2.9,-23.2,1.25,'Vernice gialla',0),(-4.4,-33.4,-.25,'Vernice bianca',1),
                        (-8.8,-38.6,.3,'Vernice verde',0),(.4,-13.4,.12,'Vernice rossa',2),(-10.4,-37.2,.35,'Vernice celeste',0),(-3.6,-17.6,2.7,'Vernice blu',0)):
    battello(p,x,d,pi-t,tone,crew=crew)
# A landing stage for the rowing boats in the wide view.
for i in range(18):
    q = Plot(p,-20.6+.62*i,-47.4-.05*i,0.,-.08)
    q.block(0,0,-.55,.56,1.1,.07,'Legno chiaro')
    if i%3 == 0:
        for s in (-1,1):
            q.vertical(0,s*.6,-2.4,-.12,.07,'Legno',n=7)
        fanale(q,0.,.6,-.2,.95)
for i,(x,d,t,tone) in enumerate(((-11.4,-49.6,1.5,'Vernice rossa'),(-12.8,-49.8,1.65,'Vernice bianca'),(-14.4,-49.5,1.55,'Vernice blu'),(-16.,-49.7,1.6,'Vernice gialla'),(-17.8,-49.6,1.5,'Vernice celeste'))):
    battello(p,x,d,pi-t,tone)
p.draw('Barche',0,0,0)


group('16  •  Banchina e piazzetta')


def lungo(line, off, start, stop, step):
    """Points along a bank at even steps of depth, off metres inland, with the bearing of the bank."""
    out, d, s = [], start, 1 if line is destra else -1
    while d > stop:
        x, slope_ = riva(line,d), (riva(line,d+.6)-riva(line,d-.6))/1.2
        k = hypot(1.,slope_)
        out.append((x+s*off/k,d-s*off*slope_/k,atan2(-1.,-slope_)))
        d -= step
    return out


def ombrellone(p, x, d, z, tone, k=1., seats=4):
    """A round table with chairs under an umbrella."""
    q = Plot(p,x,d,z,.4*x+d,k)
    q.vertical(0,0,0,1.02,.018,'Legno',n=5)
    lathe(q,0,0,[(.8,.66),(.83,.65),(1.06,.03)],tone,8,pi/8)
    lathe(q,0,0,[(.36,.24),(.385,.24)],'Tela rossa' if tone == 'Tela bianca' else 'Tela bianca',10)
    for i in range(seats):
        f = Plot(q,0,0,0,i*2*pi/seats)
        f.block(0,-.4,.2,.17,.17,.03,'Legno chiaro')
        f.block(0,-.49,.33,.17,.025,.24,'Legno chiaro')
        for s in (-1,1):
            f.block(s*.07,-.4,.1,.025,.15,.2,'Legno')


def gatto(p, x, d, z, turn, tone, k=1.):
    q = Plot(p,x,d,z,turn,k)
    lathe(q,0,0,[(0,.05),(.05,.075),(.14,.05),(.17,.03)],tone,7)
    lathe(q,0,-.03,[(.16,.03),(.19,.05),(.235,.045),(.255,.015)],tone,7)
    for s in (-1,1):
        q.face([(s*.045,-.03,.235),(s*.012,-.03,.245),(s*.034,-.03,.285)][::-s],tone)
    q.tube((0,.06,.02),(.12,.1,.02),.014,tone,n=4)


def bicicletta(p, x, d, z, turn, tone, k=1.):
    q = Plot(p,x,d,z,turn,k)
    for u in (-.27,.27):
        archivolt(q,u,-.008,.17,.15,.15,.018,.016,'Ferro',12,0.,2*pi)
    for a,b in (((-.27,0,.17),(-.08,0,.4)),((-.08,0,.4),(.2,0,.4)),((.2,0,.4),(-.03,0,.17)),((-.03,0,.17),(-.27,0,.17)),((.27,0,.17),(.19,0,.47))):
        q.tube(a,b,.012,tone,n=4)
    q.block(-.1,0,.44,.13,.07,.03,'Ferro')
    q.tube((.19,-.11,.49),(.19,.11,.49),.01,'Ferro',n=4)


def panchina(p, x, d, z, turn, k=1.):
    q = Plot(p,x,d,z,turn,k)
    for v in (-.09,.0,.09):
        q.block(0,v,.23,.86,.07,.025,'Legno')
    for h in (.33,.42):
        q.block(0,.15,h,.86,.025,.065,'Legno')
    for s in (-1,1):
        q.block(s*.36,0,.11,.04,.28,.22,'Ferro')
        q.block(s*.36,.16,.34,.04,.03,.26,'Ferro')


def rete(p, x, d, z, turn, k=1.):
    """A net hung up to dry on a rack, with a row of cork floats along its foot."""
    q = Plot(p,x,d,z,turn,k)
    for s in (-1,1):
        q.vertical(s*.8,0,0,.95,.03,'Legno',n=5)
    q.tube((-.9,0,.93),(.9,0,.93),.025,'Legno',n=5)
    def at(u, t):
        return u, -.04-.17*t**1.5+.025*sin(6.*u), .92-t*(.66+.1*sin(5.*u))
    for s in (-1,1):
        for i in range(-6,14):
            for j in range(5):
                u, v = s*(-.78+.118*i+.13*j), s*(-.78+.118*i+.13*(j+1))
                if abs(u) < .79 and abs(v) < .79:
                    (a,b,c), (e,f,g) = at(u,j/5), at(v,(j+1)/5)
                    q.face([(e-.011,f,g),(e+.011,f,g),(a+.011,b,c),(a-.011,b,c)],'Rete')
    for i in range(10):
        a, b, c = at(-.76+.169*i,1.)
        lathe(q,a,b,[(c-.03,.02),(c-.01,.036),(c+.02,.036),(c+.04,.02)],'Vela arancio' if i%3 else 'Vernice bianca',6)
    q.tube(at(-.78,1.),at(0.,1.),.01,'Corda',n=3)
    q.tube(at(0.,1.),at(.78,1.),.01,'Corda',n=3)


def lista(p, line, s, a, b, start, stop, z, m):
    """A strip of paving that follows a bank from a to b metres inland."""
    secs = []
    for i,(x,d) in enumerate(line):
        if stop <= d <= start:
            u, v = normale(line,i,s)
            secs.append(((x+a*u,d+a*v,z),(x+b*u,d+b*v,z)))
    for (a,b),(c,e) in zip(secs,secs[1:]):
        f = [a,c,e,b]
        p.face(f if s > 0 else f[::-1],m)


p = city_parts()
# The little square of the trattoria: a well, tables under umbrellas, strings of bulbs.
pozzo = Plot(p,5.2,-45.4,0.,-.2)
lathe(pozzo,0,0,[(0,.6),(.07,.6),(.07,.42),(.5,.42),(.5,.48),(.58,.48),(.58,.32),(.4,.32)],'Istria chiara',12)
lathe(pozzo,0,0,[(.39,.32),(.4,.32)],'reveal',12)
for s in (-1,1):
    pozzo.vertical(s*.4,0,.55,1.25,.028,'Ferro',n=5)
archivolt(pozzo,0,-.02,1.25,.4,.3,.04,.04,'Ferro',10)
lathe(pozzo,0,0,[(1.2,.05),(1.34,.05)],'Legno',6)
for i,(x,d,tone) in enumerate(((2.7,-41.5,'Tela bianca'),(3.9,-42.2,'Tela gialla'),(5.2,-41.4,'Tela bianca'),(2.3,-43.4,'Tela gialla'),(6.4,-42.6,'Tela bianca'))):
    ombrellone(p,x,d,0.,tone,1.)
pali = ((1.35,-45.6),(7.1,-46.3))
filo = [((1.35,-45.6,1.84),(7.1,-46.3,1.84)),((2.35,-39.1,2.05),(7.1,-46.3,1.84)),((7.5,-38.75,2.05),(1.35,-45.6,1.84))]
for a,b in filo:
    for i in range(19):
        t = i/18
        q = [u+(v-u)*t for u,v in zip(a,b)]
        lathe(p,q[0],q[1],[(q[2]-1.3*t*(1-t)-.045,.012),(q[2]-1.3*t*(1-t),.04),(q[2]-1.3*t*(1-t)+.045,.012)],'Globo',5)
    for i in range(8):
        e = [[*(u+(v-u)*t for u,v in zip(a[:2],b[:2])),a[2]+(b[2]-a[2])*t-1.3*t*(1-t)+.05] for t in (i/8,(i+1)/8)]
        p.tube(e[0],e[1],.008,'Ferro',n=3)
for x,d in pali:
    p.vertical(x,d,0,1.9,.03,'Ferro',n=5)
panchina(p,6.7,-44.4,0.,-pi/2-.2)
panchina(p,3.6,-47.4,0.,-.2)
# The working quay: bollards, nets, fish boxes, bicycles, a boat full of flowers.
for x,d,t in lungo(destra,.17,-4.,-80.,3.1):
    p.vertical(x,d,.09,.27,.07,'Ferro',.055,8)
    p.vertical(x,d,.27,.31,.1,'Ferro',.07,8)
for x,d,t in ((.5,-56.,.3),(.75,-51.6,.25),(2.95,-34.2,.35),(5.3,-25.2,.35),(.2,-68.6,.3)):
    rete(p,x,d,0.,t,1.1 if d < -50. else .95)
for x,d,n in ((-.35,-58.8,3),(.1,-54.6,2),(1.75,-36.6,3),(4.2,-27.8,2),(.5,-65.4,4),(-.9,-66.6,2)):
    for i in range(n):
        q = Plot(p,x+.05*sin(5.*i),d+.36*i,.0,.3*i)
        q.block(0,0,.09,.42,.28,.17,('Vernice celeste','Legno chiaro','Vernice rossa')[i%3])
        if i%2 == 0:
            q.block(.02,.02,.27,.42,.28,.17,'Vernice bianca')
for x,d,t,tone in ((.45,-60.2,1.62,'Vernice rossa'),(1.35,-49.,.4,'Vernice celeste'),(2.,-38.,1.62,'Vernice verde'),(4.6,-28.6,1.62,'Vernice gialla')):
    bicicletta(p,x,d,0.,t,tone,1.)
for x,d,t,tone in ((.05,-57.4,-.4,'Vernice nera'),(2.9,-44.2,.5,'c98a4b'),(-.45,-47.8,-.7,'d8d2c6'),(.2,-63.2,.2,'c98a4b'),(3.,-32.6,-.9,'Vernice nera')):
    gatto(p,x,d,.09 if x < 0. else 0.,t,tone,1.25)
# Light stone bands in the paving.
riga = 'e3d8c5'
lista(p,destra,1,1.18,1.3,-2.,-88.,.012,riga)
for x,d,t in lungo(destra,.36,-3.,-86.,2.3):
    f = Plot(p,x,d,0.,t)
    f.face([(-.06,0.,.02),(.06,0.,.02),(.06,.8,.02),(-.06,.8,.02)],riga)
for (x0,x1),(d0,d1),n,m in (((1.9,7.4),(-49.4,-40.6),6,4),((1.,19.),(-88.,-62.6),12,9)):
    for i in range(n+1):
        d = d0+(d1-d0)*i/n
        slab(p,[(x0,d-.055,.006),(x1,d-.055,.006),(x0,d+.055,.006),(x1,d+.055,.006)],riga,.05)
    for i in range(m+1):
        x = x0+(x1-x0)*i/m
        slab(p,[(x-.055,d0,.012),(x+.055,d0,.012),(x-.055,d1,.012),(x+.055,d1,.012)],riga,.05)
fiorita = Plot(p,3.4,-65.6,.24,-.35)
scafo(fiorita,2.5,.9,.34,('Vernice celeste','Vernice bianca','Vernice rossa'))
for s in (-1,1):
    fiorita.block(s*.7,0,-.16,.1,.7,.2,'Legno')
for i in range(7):
    vasi.append((*fiorita.point(-.9+.3*i,.08*(-1)**i,0.)[:2],.46,.12))
p.draw('Piazzetta e banchina',0,0,0)


group('17  •  Parco')


def nastro(p, line, w, z, m, off=None, s=1):
    """A path of width w along a line, or beside it at the offsets off(i): to its left with s=-1, seen from the water."""
    secs = []
    for i,(x,d) in enumerate(line):
        u, v = normale(line,i,s)
        a = off(i) if off else -w/2
        secs.append(((x+a*u,d+a*v,z),(x+(a+w)*u,d+(a+w)*v,z)))
    for (a,b),(c,e) in zip(secs,secs[1:]):
        for f in ([a,c,e,b],[b,e,(*e[:2],-.05),(*b[:2],-.05)],[c,a,(*a[:2],-.05),(*c[:2],-.05)]):
            p.face(f if s > 0 else f[::-1],m)


p = city_parts()
prime = [i for i,q in enumerate(sinistra) if -5. > q[1] > -39.5]
largo = lambda i: .34+1.9*min(morbido((i+prime[0]-scala[0]+4)/4.),morbido((scala[-1]+4-i-prime[0])/4.))
nastro(p,[sinistra[i] for i in prime],1.7,.045,'Ghiaia',largo,-1)
sentieri = [curva(q) for q in (((-13.6,-4.8),(-12.4,-9.),(-11.2,-14.),(-10.4,-19.),(-9.9,-23.6)),((-11.2,-14.6),(-14.,-19.4),(-18.6,-21.6),(-25.,-22.)),
                               ((-15.4,-20.),(-15.6,-26.),(-14.,-31.6)),((-12.2,-9.8),(-17.,-9.4),(-25.,-10.4)))]
for i,line in enumerate(sentieri):
    nastro(p,line,1.05,.03+.006*i,'Ghiaia')
# The piadina stand in its bathing-hut stripes.
chiosco = Plot(p,-8.55,-20.4,0.,.12)
for i in range(9):
    chiosco.block((i-4)*.19,0,.62,.19,1.25,1.24,'Tela bianca' if i%2 else 'Tela verde')
chiosco.block(0,-.64,.78,1.2,.03,.46,'honey')
chiosco.block(0,-.72,.5,1.36,.2,.05,'Legno chiaro')
tenda_a_righe(chiosco,0,-.62,1.2,1.71,.6,('Tela verde','Tela bianca'),.16)
tetto(chiosco,1.71,1.25,1.24,.34,'Tela verde','padiglione',.12,colmo='Tela bianca')
lathe(chiosco,0,-.1,[(1.5,.04),(1.72,.04)],'Tela bianca',6)
polygon(chiosco,[(.27*cos(k*pi/8),1.93+.27*sin(k*pi/8)) for k in range(16)],-.14,.06,'e9cf9f')
polygon(chiosco,[(.27*cos(-pi/2+k*pi/8),1.93+.27*sin(-pi/2+k*pi/8)) for k in range(9)],-.15,.009,'cf9f5f')
for x,d,tone in ((-7.7,-22.,'Tela bianca'),(-8.9,-22.9,'Tela verde'),(-10.2,-21.6,'Tela bianca'),(-9.8,-25.6,'Tela verde'),(-11.2,-27.2,'Tela bianca')):
    ombrellone(p,x,d,.04,tone,.95)
# Bowls on the long gravel lane.
corsia = Plot(p,-17.2,-15.2,0.,-.06)
corsia.block(0,0,.02,7.4,1.5,.05,'Ghiaia')
for s in (-1,1):
    corsia.block(0,s*.8,.08,7.6,.08,.2,'Legno')
    corsia.block(s*3.76,0,.08,.08,1.52,.2,'Legno')
for u,v,m in ((2.1,.2,'Vernice bianca'),(2.35,-.1,'Vernice rossa'),(1.8,.35,'Vernice blu'),(2.6,.3,'Vernice rossa'),(1.5,-.3,'Vernice blu')):
    r = .035 if m == 'Vernice bianca' else .075
    lathe(corsia,u,v,[(.045,.02),(.045+r*.6,r*.9),(.045+r,r),(.045+r*1.6,r*.7),(.045+r*2,.01)],m,8)
for x,d,t in ((-10.4,-9.,1.2),(-13.9,-12.4,.1),(-16.4,-12.6,.1),(-19.4,-12.8,.05),(-12.6,-17.2,-.8),(-13.6,-24.,1.9),(-16.8,-23.4,.1),(-17.4,-29.4,.2),(-12.6,-29.6,.4)):
    panchina(p,x,d,0.,-t,.95)


def banco(p, x, d, turn, tones, frutta):
    """A market stall with boxes under a striped awning."""
    q = Plot(p,x,d,0.,turn,.95)
    for s in (-1,1):
        q.vertical(s*.84,-.5,0,1.42,.022,'Legno',n=5)
        q.vertical(s*.84,.42,0,1.74,.022,'Legno',n=5)
    q.block(0,-.1,.28,1.56,.8,.56,'Tela bianca')
    for i in range(4):
        for j in range(2):
            q.block(-.57+.38*i,-.32+.36*j,.62+.1*j,.34,.3,.12,'Legno chiaro')
            for t in range(4):
                lathe(q,-.65+.38*i+.16*(t%2),-.4+.36*j+.15*(t//2),[(.66+.1*j,.05),(.71+.1*j,.075),(.76+.1*j,.03)],frutta[(i+2*j)%len(frutta)],6)
    tenda_a_righe(q,0,.46,1.76,1.94,1.12,tones,.34)


for x,d,t,tones,frutta in ((-13.3,-.5,-.02,('Tela rossa','Tela bianca'),('d8412f','e8a02e','6fa045')),(-15.8,-.2,-.05,('Tela gialla','Tela bianca'),('8a3f6a','e9c64a','d8412f')),
                           (-18.3,.1,-.05,('Tela blu','Tela bianca'),('e8a02e','6fa045','f0e2b8')),(-20.8,.5,-.08,('Tela verde','Tela bianca'),('d8412f','6fa045','8a3f6a'))):
    banco(p,x,d,-t,tones,frutta)
# Round beds in the lawn.
aiuole = ((-13.,-22.2,.9),(-18.2,-26.6,1.),(-14.6,-7.,.8),(-19.6,-7.4,.8))
for x,d,r in aiuole:
    lathe(p,x,d,[(0,r+.08),(.12,r+.08),(.12,r-.02),(.07,r-.02)],'Istria chiara',20)
    lathe(p,x,d,[(.06,r-.02),(.075,r-.02)],'Terra',20)
p.draw('Parco • arredi',0,0,0)


group('18  •  Alberi')
crowns = Batch([foliage('Foglia '+h,h) for h in
                ('2f4a2b','42642f','587d38','77963f','97aa4d','24382b','33502f','3d5a3a','8f9c77','6f8260','566a4c','b2bb95')])
twigs, bosco = city_parts(), Random(45)
tiglio, cipresso, pino, ulivo, salice = (0,1,2,3,4), (5,6,7,6), (6,1,2), (10,9,8,11), (2,3,4,4)


def ciuffo(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosco.uniform(-.4,.4), bosco.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosco.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosco.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bosco.uniform(.35,1.05))
            e = q+(out*.3+side*bosco.choice((-.42,.42))+up*bosco.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosco.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosco.choice(shade[1:] if u > -.1 else shade[:2]))


def albero(x, d, z, h, spread=1., shade=tiglio, sprigs=20, n=10):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,.86)
    span.finish()


def cespuglio(x, d, z, r, shade=tiglio):
    """A bush down to the ground."""
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(7):
        a, w = 2.4*j, r*sqrt(j/7)*.8
        ciuffo(xyz(x+w*cos(a),d+.7*w*sin(a),z+r*(.62-.3*(w/r)**2)),.55*r,.5*r,shade,9,.8)
    twigs.tube((x,d,z-.05),(x,d,z+.4*r),.05*r,'Bark',n=4)
    span.finish()


def pino_domestico(x, d, z, h):
    """An umbrella pine with a bare trunk under a flat crown."""
    span = TreeSpan(x,d,z,crowns,twigs)
    top = z+.72*h
    twigs.tube((x,d,z-.1),(x+.04*h,d,top),.026*h,'Bark',.016*h,6)
    for j in range(15):
        a, w = 2.4*j, .42*h*sqrt((j+.5)/15)
        c = x+.04*h+w*cos(a), d+w*sin(a), z+h*(.92-.12*(w/(.4*h))**2)
        twigs.tube((x+.04*h,d,top-.06*h),c,.011*h,'Bark',.004*h,4)
        ciuffo(xyz(*c),.17*h,.08*h,pino,9)
    span.finish()


def colonna(x, d, z, h, shade=cipresso, fat=1., n=26):
    """A dense spindle of upright sprays round a dark core: cypress, or poplar if it is fatter."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*fat*r*h*cos(k*pi/3),d+.95*fat*r*h*sin(k*pi/3),z+t*h) for k in range(6)] for t,r in ((.08,.03),(.2,.062),(.45,.068),(.75,.044),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],shade[k%2])
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = fat*h*.066*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.08+.85*t)),fat*h*.05*(1.2-.7*t),h*.1,shade,7)
    span.finish()


def piangente(x, d, z, h):
    """A weeping willow whose strands hang to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.6*h),.04*h,'Bark',.02*h,6)
    for j in range(34):
        a, r = 2.4*j, h*(.16+.3*((j*7)%10)/10)
        top, low = z+h*(1.-.55*(r/h)**1.4), z+h*bosco.uniform(.06,.3)
        c = [(x+r*k*cos(a),d+r*k*sin(a),v) for k,v in ((.55,top-.02*h),(1.,top-.1*h),(1.1,(top+low)/2),(1.12,low))]
        if j%4 == 0:
            twigs.tube((x,d,z+.55*h),c[1],.012*h,'Bark',.004*h,3)
        for k in range(9):
            t = k/8*3
            i = min(2,int(t))
            q = xyz(*(u+(v-u)*(t-i) for u,v in zip(c[i],c[i+1])))
            for s in (-1,1):
                b = 2.4*k+s*1.3
                e = q+xyz(cos(b),sin(b),0)*.075*h-up*.1*h
                w = xyz(-sin(b),cos(b),0)*.018*h
                m = q.lerp(e,.5)
                crowns.face([q,m-w,e,m+w],bosco.choice(salice))
    span.finish()


def raccogli(name='Crown clusters'):
    global twigs
    twigs.draw(name+' • rami',0,0,0)
    twigs = city_parts()
    ob = crowns.flush(name)
    if ob:
        ob['breeze'] = .3


# The park in the old river bed, seen over the parapet: groups of trees with openings between them.
r = Random(9)
radure = ((-2.2,1.3),(4.6,1.1),(9.4,.8))
for j,(d0,n,h0) in enumerate(((13.8,15,1.8),(15.4,13,2.2),(17.6,12,2.5),(20.,11,2.7),(22.6,9,2.9))):
    for i in range(n):
        x, d = -9.6+(i+.5*(j%2))*24./n+r.uniform(-.7,.7), d0+r.uniform(-.6,.6)
        if not plots.fits(x,d,1.4,1.4) or (x < -6.6 and d > 15.) or any(abs(x-a) < w for a,w in radure if j < 3):
            continue
        kind, h = (3*i+5*j)%9, h0*r.uniform(.82,1.22)
        h = min(h,2.45-.03*(d-14.)) if abs(x+1.) < 4.6 else h
        if x > 12.4 or x < -4.4 and h > 1.9:
            continue
        if kind == 2 and j:
            pino_domestico(x,d,0.,1.12*h)
        elif kind == 6 and j > 1:
            colonna(x,d,0.,1.32*h,(1,2,3,3),1.5,30)
        elif kind == 4:
            piangente(x,d,0.,.95*h)
        else:
            albero(x,d,0.,h,1.25,(tiglio,(1,2,3,4,3),(6,1,2,3,2),(2,3,4,4,3))[(i+j)%4],19)
raccogli()
for i in range(34):
    x, d = -9.4+.72*i+r.uniform(-.2,.2), 13.1+r.uniform(-.15,.5)
    if x < 12.2 and plots.fits(x,d,.6,.6) and not any(abs(x-a) < .7*w for a,w in radure):
        cespuglio(x,d,0.,r.uniform(.34,.62),(tiglio,(1,2,3,4,3),(6,1,2,3,2))[i%3])
raccogli()
for x,d,h in ((-13.2,21.6,2.8),(-12.,20.,3.2),(-5.4,20.6,3.),(-4.9,23.,3.4),(-14.6,23.4,3.)):
    colonna(x,d,0.,h)
raccogli()
# In the park on the left bank.
for x,d,h in ((-9.9,-11.4,2.5),(-10.9,-6.4,2.3)):
    piangente(x,d,0.,h)
for x,d,h in ((-12.9,-26.4,2.6),(-16.,-32.6,2.9),(-19.6,-33.6,2.7),(-21.4,-27.6,3.),(-21.8,-16.4,3.),(-14.6,-9.4,2.6)):
    pino_domestico(x,d,0.,h)
for x,d,h in ((-12.6,-12.4,1.9),(-16.8,-7.,2.1),(-20.6,-9.2,2.2),(-18.4,-18.8,2.),(-22.8,-20.,2.2),(-16.6,-17.6,1.9),(-20.4,-23.4,2.1),(-14.8,-16.8,1.8),(-17.4,-5.6,1.9),(-13.,-6.8,1.8),
              (-22.6,-12.4,2.3),(-18.8,-30.6,1.9),(-11.,-29.8,1.6),(-15.2,-28.8,1.8),(-22.6,-31.,2.),(-12.2,-20.2,1.7)):
    albero(x,d,0.,h,1.12)
raccogli()
# In the lanes and yards of the quarter.
for x,d,h in ((6.7,-47.6,1.9),(7.6,-46.2,1.7),(9.4,-43.6,2.1),(12.6,-44.6,2.2),(9.8,-33.8,1.9),(13.4,-34.4,2.1),(11.,-24.6,1.9),(15.,-25.8,2.),(13.6,-16.4,1.8),(17.,-17.,2.),
              (12.6,-55.6,2.),(9.6,-56.2,1.8),(6.4,-56.4,1.7),(15.6,-55.,2.),(14.8,-8.6,1.8),(19.,-9.6,2.),(17.4,-36.,2.)):
    if plots.fits(x,d,1.1,1.1):
        (pino_domestico if round(7*x+d)%4 == 0 else albero)(x,d,0.,h*(1.25 if round(7*x+d)%4 == 0 else 1.))
for x,d,h in ((10.8,-45.4,2.6),(7.9,-35.4,2.3),(12.6,-26.,2.4),(16.2,-15.4,2.3),(8.6,-24.8,2.1)):
    if plots.fits(x,d,.7,.7):
        colonna(x,d,0.,h)
raccogli()
piazza = ((7.6,-66.6,2.),(10.4,-67.4,2.2),(13.2,-65.8,2.),(16.2,-66.8,2.1),(5.2,-69.6,1.9),(1.6,-70.4,1.7),(8.8,-72.4,2.2),(12.,-73.,2.2),(15.4,-72.,2.2),(-1.,-74.6,1.7),(3.4,-74.8,2.),(6.6,-77.6,2.2))
for x,d,h in piazza:
    albero(x,d,0.,h,1.16)
raccogli()
p = city_parts()
for x,d in [q[:2] for q in piazza]+[(6.7,-47.6),(7.6,-46.2)]:
    lathe(p,x,d,[(0,.42),(.11,.42),(.11,.32),(.05,.32)],'Istria chiara',14)
    lathe(p,x,d,[(.05,.33),(.075,.32)],'Terra',14)
p.draw('Aiuole degli alberi',0,0,0)
for x,d,h in ((-12.1,2.7,1.9),(-14.6,2.9,2.),(-17.1,3.,1.9),(-19.6,3.2,2.),(-22.,3.4,2.1)):
    albero(x,d,0.,h,1.1)
raccogli()


group('19  •  Fiori')
fiori = Batch([foliage('Geranio '+h,h) for h in ('4a6b35','6b8a45','d2382f','e35d6a','f2ece0','c9268c','f0a02f')])


def mazzo(x, d, z, r, n, tones, leaf=.42):
    for i in range(n):
        a, k = 2.4*i, bosco.uniform(.2,1.)
        c = xyz(x+.6*r*k*cos(a),d+.6*r*k*sin(a),z+r*bosco.uniform(.1,.9))
        e = c+xyz(cos(a),sin(a),bosco.uniform(-.2,.7))*leaf*r
        side = (e-c).cross(up).normalized()*.4*leaf*r
        fiori.face([c,c.lerp(e,.5)-side,e,c.lerp(e,.5)+side],bosco.choice(tones) if i%5 > 1 else i%2)


for (x,d,z),q,w in fioriere:
    (a,b,_), (c,e,_) = q.point(0,0), q.point(1,0)
    tone, turn = bosco.choice((2,2,3,3,4,5)), atan2(e-b,c-a)
    for i in range(round(26*w)+5):
        a = (bosco.random()-.5)*w
        c = xyz(x+a*cos(turn)+bosco.uniform(-.03,.03),d+a*sin(turn)+bosco.uniform(-.03,.02),z+bosco.uniform(-.06,.06))
        e = c+xyz(bosco.uniform(-.06,.06),bosco.uniform(-.06,.01),bosco.uniform(-.08,.07))
        side = (e-c).cross(up).normalized()*.026
        fiori.face([c,c.lerp(e,.5)-side,e,c.lerp(e,.5)+side],tone if i%5 > 1 else i%2)
tinozze = ((3.75,-61.3),(1.,-62.5),(5.,-62.2),(9.2,-61.7),(7.1,-61.9),(-.35,-61.6),(12.6,-61.3),(4.75,-39.5),(7.8,-39.2))
p = city_parts()
for x,d,z,r in vasi:
    lathe(p,x,d,[(z,.7*r),(z+1.3*r,r),(z+1.3*r,.8*r)],'Mattone',8)
    mazzo(x,d,z+1.2*r,1.9*r,16,bosco.choice(((2,),(3,),(5,),(4,3),(6,))))
for x,d in tinozze:
    lathe(p,x,d,[(0,.17),(.36,.25),(.4,.27),(.4,.2)],'Vernice celeste' if round(d*3)%2 else 'Mattone',12)
p.draw('Vasi',0,0,0)
for x,d,r in aiuole:
    for k in range(60):
        a, t = 2.4*k, r*.92*sqrt((k+.5)/60)
        mazzo(x+t*cos(a),d+t*sin(a),.07,.3,8,((2,3),(4,),(6,),(5,3))[int(3.99*t/r)])
for x,d in tinozze:
    mazzo(x,d,.4,.52,150,(3,4,5) if round(d*3)%2 else (3,3,4),.21)
fiori.flush('Balconi • geraniums')
for q,u,v,h,w,t in rampicanti:
    for k in range(round(26*h*w)):
        # Clumps along a stem that climbs the corner and spreads under the eaves.
        b = (k+.5)/round(26*h*w)
        a, y = (.05+.12*b, 1.45*b*h) if b < .62 else (.1+(b-.62)*2.2*w, (.9+.08*sin(9.*b))*h)
        a, y = a+bosco.uniform(-.07,.09), y+bosco.uniform(-.09,.07)
        rosa = bosco.random() < .25+.75*b
        for i in range(15):
            c = xyz(*q.point(u+t*(a+bosco.gauss(0,.075)-.06),v-bosco.uniform(.01,.11),y+bosco.gauss(0,.075)))
            e = c+xyz(bosco.uniform(-1,1),bosco.uniform(-.8,0),bosco.uniform(-.8,.8))*.085
            side = (e-c).cross(up).normalized()*.032
            fiori.face([c,c.lerp(e,.5)-side,e,c.lerp(e,.5)+side],5 if rosa and i%4 else i%2)
fiori.flush('Bougainvillea')


group('20  •  Gente')
panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b')
gente = Random(59)
strollers('Gente • ponte',61,[(*via.point(u,gente.uniform(-.7,.55))[:2],strada(u),n) for u,n in
                              ((-10.6,2),(-8.7,3),(-7.4,1),(-6.2,2),(-4.9,3),(-3.6,2),(-2.3,1),(-1.1,3),(.2,2),(1.5,2),(2.7,3),(4.1,1),(5.2,2),(6.6,3),(8.1,2),(9.8,2),(11.6,3))]+[(x,d,0.,n) for x,d,n in ((-1.9,14.2,2),(-2.4,16.8,3),(4.9,14.4,3),(4.4,17.,2),(9.7,13.9,2),(-6.8,13.6,2))],panni,.52)
strollers('Gente • piazzetta',62,[(x,d,0.,n) for x,d,n in ((1.6,-44.8,2),(4.2,-43.6,2),(6.,-43.8,1),(2.4,-46.4,3),(4.6,-47.8,2),(.4,-50.6,2),(-.1,-59.6,2),(.1,-62.2,3),(3.9,-61.4,1),
                                                          (1.8,-63.4,2),(6.1,-62.,2),(-.2,-56.8,1),(-.3,-64.6,1),(8.2,-62.6,2),(11.,-62.2,3),(13.8,-61.8,2),(16.6,-62.4,2))],panni,.72)
strollers('Gente • banchina',63,[(x,d,0.,n) for x,d,n in ((1.3,-40.4,1),(1.55,-37.2,2),(2.9,-32.8,2),(4.1,-29.9,2),(5.,-26.4,1),(5.7,-22.8,3),(6.9,-17.2,2),(7.6,-12.8,2),(8.9,-7.8,2),
                                                         (9.6,-2.6,3),(11.8,-1.2,2),(14.,-.1,2),(16.4,2.2,3),(19.,3.2,2),(21.8,3.4,2))],panni,.6)
strollers('Gente • parco',64,[(x,d,.04,n) for x,d,n in ((-8.1,-21.6,2),(-7.3,-24.6,2),(-9.6,-24.4,3),(-10.6,-18.,2),(-11.5,-12.6,3),(-12.7,-7.6,2),(-9.9,-8.4,1),(-8.9,-16.4,2),(-8.4,-29.4,3),(-11.6,-31.6,2),
                                                       (-15.,-33.4,3),(-18.4,-34.6,2),(-14.8,-21.4,2),(-18.,-21.2,3),(-21.4,-22.,2),(-15.6,-25.4,1),(-16.8,-9.6,2),(-20.2,-9.9,2),(-13.9,-15.4,2),(-15.2,-14.8,1),
                                                       (-20.6,-14.6,2),(-17.4,-14.2,2),(-12.6,-3.6,2),(-14.7,-1.9,3),(-17.2,-1.7,2),(-19.6,-1.4,3),(-22.2,-1.6,2))],panni,.58)
p = city_parts()
for k,(i,off) in enumerate(((2,1.2),(4,.8),(7,1.55),(8,1.55),(11,.85),(13,1.2),(16,1.55),(17,1.2),(20,.5),(22,1.55))):
    i = scala[min(i,len(scala)-1)]
    (x,d), (u,v) = sinistra[i], normale(sinistra,i,-1)
    persona(p,x+u*off,d+v*off,acqua+.16+int(off/passo)*alzata,.56,panni[k%9],atan2(v,u)-pi/2,True)
p.draw('Gente • gradini',0,0,0)


group('21  •  Luci')
for i,(x,d,t) in enumerate(lungo(destra,.75,-2.5,-78.,6.6)):
    k = .98+.0058*max(0.,-d)
    city_lamp(x,d,0.,1.62*k,'classic',power=(20.+.42*max(0.,-d)) if d > -72. else 0.)
city_lamp(3.7,-45.4,0.,2.3,'double',power=52.,rot=-.2)
for x,d,h,w in ((8.9,-46.8,2.1,44.),(10.,-36.6,1.9,34.),(10.4,-27.4,1.8,30.),(13.,-18.4,1.7,26.),(14.8,-57.4,2.2,46.),(7.4,-57.2,2.2,40.),(4.1,-64.6,2.1,46.),(9.8,-65.4,2.2,46.),
                (13.6,-47.4,2.1,40.),(15.6,-28.4,1.8,30.),(14.6,-1.6,1.6,20.),(18.,1.4,1.6,20.),(21.6,3.,1.6,18.),(10.6,-52.4,2.2,40.),(13.4,-41.9,2.,34.),(7.4,-32.4,1.9,30.),
                (13.2,-32.,1.9,30.),(9.8,-22.6,1.8,26.),(14.6,-23.,1.8,26.),(17.8,-19.6,1.7,24.),(12.4,-14.4,1.7,22.),(16.6,-9.6,1.7,22.),(19.4,-5.2,1.6,20.),(13.4,-65.6,2.2,44.)):
    if plots.fits(x,d,.2,.2):
        city_lamp(x,d,0.,h,'classic',power=w)
for i,(x,d,t) in enumerate(lungo(sinistra,2.6,-6.,-20.,5.)):
    city_lamp(x,d,0.,1.6,'classic',power=11.)
for x,d,w in ((-8.,-24.4,14.),(-8.8,-30.2,14.),(-13.2,-32.6,14.),(-18.4,-33.4,14.),(-14.6,-22.6,12.),(-19.4,-20.6,12.),(-12.6,-15.6,11.),(-17.2,-10.4,11.),(-22.,-10.8,0.),(-15.2,-29.,0.),(-17.,-2.8,12.),
              (-21.6,-2.9,12.)):
    city_lamp(x,d,0.,1.65,'double' if w > 13. else 'classic',power=w)
for s,v in ((1,-1),(1,1),(-1,-1)):
    x, d, _ = via.point(s*12.2,v*(half+.35))
    city_lamp(x,d,0.,1.9,'classic',power=11. if v < 0 else 0.)
for x,d in ((-2.6,15.),(4.3,15.2),(9.2,14.6)):
    city_lamp(x,d,0.,1.6,'classic',power=20.)


def illumina(name, q, spots, size=.3, tint='ffcf90'):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Ponte',via,[((u,-3.4,acqua+.12),(u,-half,.35),58.) for u in piloni]+[((s*7.9,-3.6,acqua+.12),(s*8.6,-half,.2),50.) for s in (-1,1)])
illumina('Arcate',via,[((a+.2,.2,acqua+.1),((a+b)/2+.2,.3,imposta+(b-a)/2),16.) for a,b in archi])
p = city_parts()
for (r,i),power in (((0,0),34.),((1,0),30.),((2,0),26.),((3,0),20.),((4,0),16.)):
    # A lamp on the pavement in front of each painted wall.
    q, k, m, e = righe[r][i]
    lamp('Murale • proiettore',xyz(*q.point(.1*k,-m/2-1.5*e,.25)),power,.3,'ffd9a4',xyz(*q.point(0,-m/2,1.25*e)))
lamp('Trattoria',xyz(5.6,-41.,1.),40.,.3,'ffb86a')
lamp('Chiosco',xyz(-8.4,-21.5,.9),24.,.2,'ffc57f')
for x,d in ((-14.5,-1.),(-19.5,-.6)):
    lamp('Mercato',xyz(x,d,1.25),18.,.3,'ffc98a')
