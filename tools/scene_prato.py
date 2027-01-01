"""Prato. The Emperor's Castle and Santa Maria delle Carceri, between Monteferrato and the Calvana.

The view looks due north (bearing 0): x runs east and d north, from a point just south of the castle. Frederick II's castle
turns its southern corner to the viewer. The south-western side catches the evening sun, viale Piave starts below the
south-eastern side. Santa Maria delle Carceri stands behind it at 345 degrees and the cathedral at 348, as on the map.

What lies further away is drawn closer together. The Palazzo Pretorio (317 degrees) and San Francesco are moved in from the
left, the Bisenzio with the Mercatale bridge (53 degrees, 400 m) and piazza San Marco with Henry Moore's marble from the right.
The Campolmi mill, today the textile museum, stands inside the southern wall as it does, a little nearer to the castle.
Monteferrato (330 degrees) and the Calvana (39 degrees) frame the valley of the Bisenzio.

From memory: how far the castle is turned, its gate and which two towers are the older ones without battlements, the sides of
the cathedral that face the camera, the plan of the streets and the bastion. Invented: the mills in the distance, the weir, the
wall along the river, the blocks of flats and the villa at the foot of the Calvana, which stands for the country houses there.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 18., focus, 5.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise

plots = Plots()
caso = Random(622)

for name,tone,shade in (
        ('Intonaco crema','f4e6ca','dac6a2'), ('Intonaco ocra','e9c68a','caa062'), ('Intonaco giallo','f2dca6','d5b378'),
        ('Intonaco avorio','f7f1e4','dfd3bf'), ('Intonaco rosa','e9c9b1','caa58c'), ('Intonaco grigio','dfd9cd','bcb3a4'),
        ('Intonaco salvia','d8dabf','b1b596'), ('Intonaco terra','d8ab86','b28563'),
        ('Selciato','b9ae9f','94897b'), ('Lastrico','cbc0af','a59a89'), ('Asfalto','87827e','6c6864'), ('Ghiaia','dccfb5','bbad90'),
        ('Prato inglese','88a656','5f8040'), ('Erba alta','7f9b50','587539'), ('Orto','7d9452','586f3b'), ('Argine','8a9f5a','627b41')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Marmo','f7f3ea','ddd6c8'), ('Pietra serena','a9a79f','84827b'), ('Pietra chiara','ece4d4','cbbfa9')):
    surface(name,tone,.66,texture=(shade,(2.6,2.8,3.1),.012))
for name,tone,shade,course in (('Alberese','fbf8f0','e2d9c7',.115), ('Alberese antico','e7dcc7','c1b192',.1), ('Alberese mura','dccfb7','a99a7e',.12)):
    city_bond(surface(name,tone,.72,texture=(shade,(1.3,1.5,2.1),.016)),course=course)
for name,tone,shade in (('Cotto','b8775a','8b523c'), ('Cotto chiaro','c99a7b','a2735a'), ('Mattone','a47c69','86604f')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
for name,tone,shade in (('Coppo','c39570','976b4b'), ('Coppo nuovo','cf9d74','a67350'), ('Coppo antico','a98062','7c5a44'),
                        ('Coppo chiaro','cfae8a','a7845f'), ('Coppo bruno','9c755b','725240')):
    city_pantiles(name,tone,shade)
surface('Serpentino','3f6350',.5,texture=('2f4a3c',(3.2,3.4,3.1),.008))
surface('Vetrata','a6bcc4',.2,.2,('8ba3ad',(1.2,1.2,1.2),.004))
surface('Lamiera','b9c0c0',.42,.35,('979f9f',(3.1,3.3,1.2),.008))
surface('Ferro','353a3c',.45,.35)
surface('Legno','7b5a3c',.6,texture=('523824',(4.,4.,.6),.012))
surface('Portico buio','54453a',.8)
surface('Travertino','e9ddc8',.6,texture=('cdbd9f',(1.4,2.2,2.6),.006))
surface('Persiane verdi','4f6f55',.62)
surface('Persiane chiare','6f8b74',.62)
surface('Persiane brune','7a5743',.62)
surface('Persiane grigie','8f9a94',.62)
surface('Tela','fbf6ea',.7)
surface('Tela verde','6f9a78',.7)
surface('Tela rossa','c4553f',.7)
surface('Tela ocra','e9b65f',.7)
surface('Tela celeste','7fb0c4',.7)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Oro','edbd5a',.3,.65)
intonaci = ('Intonaco crema','Intonaco ocra','Intonaco giallo','Intonaco avorio','Intonaco rosa','Intonaco grigio',
            'Intonaco salvia','Intonaco crema','Intonaco giallo','Intonaco avorio','Intonaco terra')
tegole = ('Coppo','Coppo nuovo','Coppo antico','Coppo','Coppo chiaro','Coppo bruno')
imposte = ('Persiane verdi','Persiane verdi','Persiane chiare','Persiane brune','Persiane grigie')
panes = ('cool','smoke','cool','smoke','curtain','honey','curtain')


def righe(name, light, dark, step, share=.5, shade=.88):
    """Level courses of two stones, drawn by the shader."""
    g = bd._Graph(surface(name,light,.68))
    at = g.node('NewGeometry').outputs['Position']
    z = g.math('FRACT',g.math('DIVIDE',g.node('SeparateXYZ',at).outputs[2],step))
    grain = g.node('MapRange',g.noise(1.,3.,(2.6,2.6,3.)),.3,.7,shade,1.).outputs[0]
    tone = g.blend(g.math('LESS_THAN',z,share),color(light),color(dark))
    g.set(g.bs.inputs['Base Color'],g.blend(1.,tone,g.node('CombineXYZ',grain,grain,grain).outputs[0],'MULTIPLY'))
    return name


righe('Righe del Duomo','f6f1e6','7d9a86',.24)
righe('Righe del campanile','f6f1e6','7a9783',.26)
righe('Righe di San Francesco','f5efe2','7c9884',.27)
righe('Righe del portale','f7f3ea','4f6b57',.17)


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


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def lati(q, w, l, all=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if all or b[1]-a[1] > .06*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def linea(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def curva(points):
    """A smooth function through (t, value) points."""
    slope = [(q-p)/(b-a) for (a,p),(b,q) in zip(points,points[1:])]
    ends = [slope[0]]+[(a+b)/2 for a,b in zip(slope,slope[1:])]+[slope[-1]]

    def at(t):
        if t <= points[0][0]:
            return points[0][1]+ends[0]*(t-points[0][0])
        for i,((a,p),(b,q)) in enumerate(zip(points,points[1:])):
            if t <= b:
                h = b-a
                s = (t-a)/h
                return (1+2*s)*(1-s)**2*p+s*(1-s)**2*h*ends[i]+s*s*(3-2*s)*q+s*s*(s-1)*h*ends[i+1]
        return points[-1][1]+ends[-1]*(t-points[-1][0])
    return at


def fascia(p, points, lo, hi, z, m, closed=False):
    """A level band along a line, between two offsets to its right, with mitred corners."""
    n = len(points)

    def at(i, o):
        ways = []
        for j in (i-1,i):
            if closed or 0 <= j < n-1:
                (a,b), (c,e) = points[j%n], points[(j+1)%n]
                l = hypot(c-a,e-b)
                ways.append(((e-b)/l,(a-c)/l))
        u, v = (sum(w[k] for w in ways)/len(ways) for k in (0,1))
        k = o/max(.3,u*u+v*v)
        return points[i%n][0]+k*u, points[i%n][1]+k*v, z
    for i in range(n if closed else n-1):
        p.face([at(i,hi),at(i+1,hi),at(i+1,lo),at(i,lo)],m)


def disco(p, x, d, r, z, m, n=28, inner=0.):
    """A round bed, or a ring."""
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    if not inner:
        p.face([(x+r*c,d+r*s,z) for c,s in ring],m)
        return
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        p.face([(x+inner*a,d+inner*b,z),(x+r*a,d+r*b,z),(x+r*c,d+r*e,z),(x+inner*c,d+inner*e,z)],m)


def finestrone(f, u, y, z, w, h, ring='Marmo', glass='smoke', b=.045, n=8):
    """A round-headed window in a stone ring."""
    arch(f,u,y-.012,z-.03,w+2*b,h+b+.03,w/2+b,ring,n)
    arch(f,u,y-.022,z,w,h,w/2,glass,n)


def falde(q, w, l, z, rise, m, wall, over=.13, colmo='Coppo chiaro'):
    """A gable roof over a plan of w x l centred on q. The ridge runs along v."""
    a, b = w/2+over, l/2+over
    drop = rise*over/(w/2)
    for s in (-1,1):
        pts = [(s*a,-b,z-drop),(s*a,b,z-drop),(0.,b,z+rise),(0.,-b,z+rise)]
        q.face(pts if s > 0 else pts[::-1],m)
        low = [(x,y,h-.05) for x,y,h in pts]
        q.face(low[::-1] if s > 0 else low,'Legno')
        q.face([low[0],low[1],pts[1],pts[0]] if s > 0 else [low[1],low[0],pts[0],pts[1]],m)
        for v in (-b,b):
            f = [(s*a,v,z-drop-.05),(s*a,v,z-drop),(0.,v,z+rise),(0.,v,z+rise-.05)]
            q.face(f if s*v > 0 else f[::-1],m)
        if wall:
            tri = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0.,s*l/2,z+rise)]
            q.face(tri if s < 0 else tri[::-1],wall)
    q.tube((0,-b,z+rise+.01),(0,b,z+rise+.01),.045,colmo,n=6)


def tetto(q, w, l, z, rise, m, style='padiglione', o=.15, wall=None, colmo='Coppo chiaro'):
    """A low roof of curved tiles, or a terrace, over a plan of w x l that is centred on q."""
    if style == 'terrazza':
        q.block(0,0,z+.01,w-.03,l-.03,.03,'Cotto chiaro')
        for u,v,a,b in ((0,-l/2+.05,w,.1),(0,l/2-.05,w,.1),(-w/2+.05,0,.1,l-.2),(w/2-.05,0,.1,l-.2)):
            q.block(u,v,z+.12,a,b,.24,wall)
        return
    if style in ('capanna','fronte'):
        f = q if style == 'fronte' else Plot(q,0,0,0,pi/2)
        falde(f,*((w,l) if style == 'fronte' else (l,w)),z,rise,m,wall,o,colmo)
        return
    a, b = w/2+o, l/2+o
    e, g = (max(.03,a-.94*b),.01) if w >= l else (.01,max(.03,b-.94*a))
    base = [(-a,-b),(a,-b),(a,b),(-a,b)]
    top = [(-e,-g),(e,-g),(e,g),(-e,g)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],[(u,v,z+rise) for u,v in top]],m)
    for (u,v),(s,t) in zip(base,top):
        q.tube((u,v,z+.01),(s,t,z+rise),.034,colmo,n=5)
    if max(e,g) > .05:
        q.tube((-e,-g,z+rise),(e,g,z+rise),.042,colmo,n=6)


def finestra(f, u, y, z, w, h, trim, shutter, detail=2, glass=None):
    """A casement with a stone surround and open shutters in the wall v = y."""
    glass = glass or caso.choice(panes)
    quad(f,u,y-.012,z-.035,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass)
    if detail < 2:
        if shutter:
            for s in (-1,1):
                quad(f,u+s*(.75*w+.045),y-.018,z-.01,.5*w,h+.02,shutter)
        return
    f.block(u,y-.03,z-.045,w+.13,.06,.03,trim)
    quad(f,u,y-.03,z,.02,h,'joinery')
    if shutter:
        for s in (-1,1):
            f.block(u+s*(.77*w+.03),y-.026,z+h/2,.5*w,.026,h+.02,shutter)


fioriere = []


def balcone(f, u, y, z, w, reach=.18, h=.24):
    f.block(u,y-reach/2,z-.02,w,reach,.045,'Pietra chiara')
    f.block(u,y-reach+.012,z+h,w,.018,.018,'Ferro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.012,h,'Ferro')
    if caso.random() < .6:
        fioriere.append((f,u,y-reach-.02,z+h-.03,w*.8))


def camino(q, u, v, z0, z1, w=.13):
    """A chimney stack under a little roof of two tiles."""
    q.block(u,v,(z0+z1)/2,w*1.3,w,z1-z0,caso.choice(('Intonaco avorio','Cotto chiaro','Intonaco crema','Cotto')))
    q.block(u,v,z1+.02,w*1.6,w*1.3,.04,'Pietra serena')
    for s in (-1,1):
        q.face([(u+s*.85*w,v-.6*w,z1+.05),(u+s*.85*w,v+.6*w,z1+.05),(u,v+.6*w,z1+.16),(u,v-.6*w,z1+.16)][::s],'Coppo')


def abbaino(q, u, y, z, wall, roof, w=.34):
    """A small dormer that lights the loft. y is the plane of its window."""
    q.block(u,y+.3,z+.02,w,.6,.4,wall)
    quad(q,u,y-.012,z-.02,.62*w,.2,'smoke')
    f = Plot(q,u,y+.26,0.)
    for s in (-1,1):
        pts = [(s*(w/2+.05),-.34,z+.18),(s*(w/2+.05),.4,z+.18),(0,.4,z+.32),(0,-.34,z+.32)]
        f.face(pts if s > 0 else pts[::-1],roof)
    f.face([(-w/2,-.262,z+.2),(w/2,-.262,z+.2),(0,-.262,z+.31)],wall)


def portico(f, span, y, h, n, wall, trim, deep=.4, t=.13, lights=True):
    """An arcade with real depth. The body of the house has to start deep behind the plane y."""
    bay = span/n
    r = .36*bay
    zs = h-r-.1
    for i in range(n+1):
        u = -span/2+i*bay
        a, b = max(-span/2,u-bay/2+r), min(span/2,u+bay/2-r)
        f.block((a+b)/2,y+t/2,zs/2,b-a,t,zs,wall)
        f.block((a+b)/2,y+t/2,zs+.01,b-a+.05,t+.05,.05,trim)
    m = 6
    for i in range(n):
        u = -span/2+(i+.5)*bay
        for k in range(m):
            p, q = [(u-r*cos(pi*j/m),zs+r*sin(pi*j/m)) for j in (k,k+1)]
            f.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y,h),(p[0],y,h)],wall)
            f.face([(p[0],y,p[1]),(p[0],y+t,p[1]),(q[0],y+t,q[1]),(q[0],y,q[1])],trim)
        for s in (-1,1):
            a, b = sorted((u+s*r,u+s*bay/2))
            f.face([(a,y,zs),(b,y,zs),(b,y,h),(a,y,h)],wall)
        quad(f,u,y+deep-.012,0.,1.5*r,.72*h,trim)
        quad(f,u,y+deep-.022,.05,1.26*r,.58*h,caso.choice(('amber','honey','honey','smoke','bottle')) if lights else 'smoke')


def casa(p, x, d, z, w, l, floors, turn=0., k=1., *, s=.5, wall='Intonaco ocra', roof='Coppo', trim='Pietra chiara', style='padiglione',
         shutter='Persiane verdi', arcade=0, detail=2, balcony=0, stacks=1, bays=None, blind=(), pitch=.2, extra=None):
    """A town house of w x l centred on (x, d), drawn k times as large. Its front looks towards -v.

    blind lists the party walls: 1 right, 3 left. extra adds a dormer or an awning over the terrace.
    """
    q = Plot(p,x,d,z,turn,k)
    h = floors*s+.12
    deep = .4 if arcade else 0.
    low = 1.08*s if arcade else 0.
    if arcade:
        q.block(0,deep/2,low/2-.3,w,l-deep,low+.6,wall)
        q.block(0,0,(h+low)/2,w,l,h-low,wall)
        portico(Plot(q,0,0,0),w,-l/2,low,arcade,wall,trim,deep)
    else:
        q.block(0,0,(h-.8)/2,w,l,h+.8,wall)
    for side,f,span,y in lati(q,w,l):
        if side in blind:
            continue
        n = bays if bays and side%2 == 0 else max(1,round(span/.62))
        t = span/n
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    if arcade and side == 0:
                        continue
                    if (i*7+floors+round(9*w))%3:
                        finestra(f,u,y,.32*s,.19,.42*s,trim,None,min(detail,1))
                    else:
                        quad(f,u,y-.012,0.,.32,.84*s,trim)
                        quad(f,u,y-.022,0.,.24,.77*s,caso.choice(('Legno','Persiane verdi','Persiane brune')))
                else:
                    small = j == floors-1 and floors > 2
                    tall = balcony == j and side%2 == 0
                    finestra(f,u,y,(j+(.04 if tall else .32 if small else .22))*s+.06,min(.22,.36*t),
                             (.74 if tall else .4 if small else .58)*s,trim,shutter,detail)
                    if tall and detail > 1 and i%2 == 0:
                        balcone(f,u,y,j*s+.08,.48)
        if detail > 1 and not (arcade and side):
            f.block(0,y,low+.02 if arcade else s+.03,span+.03,.05,.04,trim)
        f.block(0,y-.02,h-.035,span+.07,.1,.06,trim)
    a, b = (l,w) if style == 'fronte' else (w,l)
    rise = 0. if style == 'terrazza' else pitch*min(w,l)+.06 if style == 'padiglione' else pitch*b+.04
    tetto(q,w,l,h,rise,roof,style,.15,wall,'Coppo chiaro' if roof != 'Coppo chiaro' else 'Coppo')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.32)*w*caso.uniform(.8,1.1), (.14 if i < 2 else -.2)*l*caso.uniform(.4,1.3)
        camino(q,u,v,h,h+rise*.8+caso.uniform(.14,.3))
    if style == 'terrazza':
        # A penthouse for the stairs, pots and an awning.
        q.block(.24*w,.2*l,h+.24,.42*w,.42*l,.46,wall)
        q.block(.24*w,.2*l,h+.49,.42*w+.1,.42*l+.1,.05,roof)
        quad(q,.2*w,.2*l-.21*l-.012,h+.04,.2,.36,'Persiane verdi')
        for i in range(4):
            u, v = (i/3-.5)*.8*w, -l/2+.2
            q.vertical(u,v,h+.02,h+.14,.05,'Cotto',.065,n=7)
            q.vertical(u,v,h+.14,h+.3,.085,'Orto',.03,n=6)
        q.face([(-.42*w,-.3*l,h+.42),(-.02*w,-.3*l,h+.42),(-.02*w,.1*l,h+.52),(-.42*w,.1*l,h+.52)],caso.choice(('Tela','Tela ocra','Tela verde')))
        for u in (-.42*w,-.02*w):
            q.vertical(u,-.3*l,h,h+.42,.012,'Ferro',n=4)
            q.vertical(u,.1*l,h,h+.52,.012,'Ferro',n=4)
    elif extra == 'abbaino' and style != 'fronte':
        # On the slope that faces the camera.
        for side,f,span,y in lati(q,w,l):
            if side%2 == 0:
                e = .5*(l/2+.13)
                abbaino(f,.08*span,y+e*.62,h+rise*.5,wall,roof)
    return q


def grande(d):
    """Houses, trees and people grow towards the viewer. The castle and everything behind it keeps its size."""
    return 1.+.018*max(0.,-d-11.)


def schiera(name, seed, points, *, w=(1.6,2.5), l=(1.9,2.4), floors=(2,3,3,4), detail=2, s=(.44,.51), arcades=0., gaps=0.,
            sway=.03, step=.06, where=None, styles=('capanna','capanna','padiglione','capanna','fronte','terrazza'), extras=.12, size=grande,
            level=lambda x,d: 0., walls=None, p=None):
    """Houses side by side. Their fronts follow the points, and they stand on the left-hand side of that line."""
    r, own = Random(seed), p is None
    p = city_parts() if own else p
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last, row = 0., (None,None), []
    w1, l1 = r.uniform(*w), r.uniform(*l)
    while at < run[-1]:
        k = size(linea(ds,at))
        a, b, c, e = linea(xs,at), linea(ds,at), linea(xs,at+k*w1), linea(ds,at+k*w1)
        if at+k*w1 > run[-1]+.3:
            break
        t = atan2(e-b,c-a)
        o = k*l1/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+1.5 or d < -52. or not plots.fits(x,d,.92*k*w1,.88*k*l1,t) or (where and not where(x,d)):
            at += .2
            continue
        plots.reserve(x,d,k*w1,k*l1,t,fixed=True)
        row.append((at,at+k*w1,x,d,k,w1,l1,t+r.uniform(-sway,sway)))
        at += k*w1+(r.uniform(.4,1.) if r.random() < gaps else 0.)
        w1, l1 = r.uniform(*w), r.uniform(*l)
    for i,(start,stop,x,d,k,w1,l1,t) in enumerate(row):
        last = r.choice([q for q in walls or intonaci if q != last[0]]), r.choice([q for q in tegole if q != last[1]])
        blind = [side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near]
        casa(p,x,d,level(x,d),w1+.01,l1,r.choice(floors),t,k,s=r.uniform(*s),wall=last[0],roof=last[1],
             trim=r.choice(('Pietra chiara','Pietra chiara','Pietra serena')),style=r.choice(styles),shutter=r.choice(imposte),
             arcade=max(2,round(w1/.62)) if r.random() < arcades else 0,detail=detail,balcony=r.choice((0,0,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra='abbaino' if r.random() < extras else None)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,level(x,d),t,k)
        # A joint between neighbouring slabs keeps their tilted ends apart.
        q.block(0,-l1/2-.17,.015,w1-.035,.34,.05,'Lastrico')
        q.block(0,-l1/2-.355,.015,w1-.035,.03,.056,'Pietra chiara')
    if own:
        p.draw(name,0,0,0)
    return row


# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Terreno e Bisenzio')
CASTELLO = .15, 5.6, -radians(36.)                                  # the middle of the castle and its turn
CARCERI = -3.5, 21.                                                 # Santa Maria delle Carceri
MERCATALE = 3.9, 24.6
SAN_MARCO = 13., -11.6                                              # the square with Moore's marble
MURA = [(-38.,-13.5),(-17.5,-24.),(-4.,-30.),(8.,-26.5),(15.4,-17.)]  # the southern wall, from the left
lens = bd.Lens()
town = bd.City('Centro',1237,near=15.2,far=104.,top=.43,level=0.,turn=-.6,shrink=.42,cell=(7.2,6.),
               storey=.42,pitch=.32,street=.5,warp=.2,haze=(.03,.42),paint=60.,start=14.2)
suolo = town.base
fiume = curva([(-62.,49.),(-40.,36.5),(-24.,27.2),(-11.,19.7),(0.,15.),(10.,11.2),(20.,8.6),(30.,7.6),(40.,7.5),(50.,7.7),(60.,7.6),
               (75.,6.9),(92.,5.8),(106.,5.)])
PESCAIA = 17.5                                                      # the weir


def mezzo(d):
    """Half the width of the river."""
    return linea([(-20.,1.75),(10.,1.7),(20.,1.65),(60.,1.35)],d)


def acqua(d):
    """The level of the water. It drops at the weir."""
    return suolo(d)-(.5 if d < PESCAIA else .36)*town.size(d)


def riva(d, side, o=0.):
    """The edge of the river, o metres on land."""
    return fiume(d)+side*(mezzo(d)+o)


def pianta(s, t):
    """The plan of the old town, in line with the castle: s metres to the right and nearer, t metres to the right and away."""
    x, d, a = CASTELLO
    return x+cos(a)*s-sin(a)*t, d+sin(a)*s+cos(a)*t


def posto(x, d):
    """The place on that plan of a point on the ground."""
    a = CASTELLO[2]
    u, v = x-CASTELLO[0], d-CASTELLO[1]
    return cos(a)*u+sin(a)*v, cos(a)*v-sin(a)*u


def nastro(p, side, ds, rows, m):
    """The bank of the river. rows are (metres on land, height above the ground), from the water outwards."""
    for a,b in zip(ds,ds[1:]):
        for (o,z),(e,w) in zip(rows,rows[1:]):
            f = [(riva(a,side,o),a,suolo(a)+z),(riva(a,side,e),a,suolo(a)+w),(riva(b,side,e),b,suolo(b)+w),(riva(b,side,o),b,suolo(b)+z)]
            p.face(f if side > 0 else f[::-1],m)


passi = [-62.+1.25*i for i in range(65)]+[19.2+1.2*i for i in range(35)]
passi = sorted(set([q for q in passi if q < 18.7]+[19.2+1.2*i for i in range(35)]))
velo = bd._matter('b3a899',town.haze,town.sky,shade=.82,grain=.8,pools=1.1)      # the paving of the far streets
for name,rows,m,low in (('Road bed',[q for q in passi if q < 19.3],'Selciato',lambda d: -.06 if d > 12. else 0.),
                        ('Road bed • nord',[q for q in passi if q > 19.1],velo,lambda d: -.06)):
    p = city_parts()
    for a,b in zip(rows,rows[1:]):
        y, z = suolo(a)+low(a), suolo(b)+low(b)
        # Run beneath both shoulders so neither bank can open onto the sky.
        p.face([(-60.,a,y),(riva(a,-1,.64),a,y),(riva(b,-1,.64),b,z),(-60.,b,z)],m)
        p.face([(riva(a,1,.64),a,y),(66.,a,y),(66.,b,z),(riva(b,1,.64),b,z)],m)
    p.draw(name,0,0,0)

argine = bd._matter('869c5b',town.haze,town.sky,shade=.72,grain=1.2)
muraglia = bd._matter('d6c9b0',town.haze,town.sky,shade=.74,grain=1.6)
p = city_parts()
for side in (-1,1):
    nastro(p,side,[q for q in passi if q < 19.3],[(-.25,-.75),(.8,.0)],'Argine')
    nastro(p,side,[q for q in passi if q > 19.1],[(-.25,-.72),(.8,-.05)],argine)
p.draw('Argini del Bisenzio',0,0,0)


def corrente():
    """The river: slow and green, broken by the weir. At dawn the sun lays a path on it."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .12
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('2f5f55'), color('6f9c8d')
    light = g.node('Attribute')
    light.attribute_name = 'Luce'
    g.bs.inputs['Emission Color'].default_value = color('ffcf9a')
    day = g.daily(dict(night=0.,dawn=.8,day=0.,evening=0.,dusk=0.))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',g.math('MULTIPLY',light.outputs['Fac'],day),
                                                  g.node('MapRange',g.noise(1.,2.6,(2.6,2.6,1.)),.44,.62,0.,1.).outputs[0]))
    n, vs, fs, glow = 14, [], [], []
    ds = [-62.+.42*i for i in range(290)]
    # Carry the current beneath the far river where the two banks change mesh.
    ds = [q for q in ds if q < 60.]+[60.,60.5,61.,61.5,62.]
    for d in ds:
        for j in range(n+1):
            extra = .32*max(0.,min(1.,(d-52.)/4.))
            x = fiume(d)+(2*j/n-1)*(mezzo(d)+.12+extra)
            wave = .008*cos(2.9*x-1.7*d+sin(.9*x+.5*d))+.005*sin(5.1*x+3.3*d)
            vs.append(xyz(x,d,acqua(d)+wave))
            glow.append(exp(-((lens.see(x,d,acqua(d))[0]-sunrise)/1.5)**2))
    for i in range(len(ds)-1):
        for j in range(n):
            k = i*(n+1)+j
            fs.append((k,k+1,k+n+2,k+n+1))
    ob = mesh('Bisenzio',vs,fs,'Fjord',True)
    ob.data.attributes.new(name='Luce',type='FLOAT',domain='POINT').data.foreach_set('value',glow)


corrente()
bd._fade(material('Fjord'),town.haze,town.sky)


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Castello dell’Imperatore')
LATO, SPESSORE, CAMMINO = 4.75, .8, 2.1                              # half a side, the walls, the height of the wall walk


def ogiva(f, u, y, z, w, h, m, n=5):
    """A pane under a pointed arch, h metres to its tip."""
    rise = min(.8*h,.866*w)
    side = [(cos(pi/3*i/n),sin(pi/3*i/n)/.866) for i in range(n+1)]
    pts = [(u-w/2,z),(u+w/2,z)]+[(u-w/2+w*c,z+h-rise+rise*s) for c,s in side]+[(u+w/2-w*c,z+h-rise+rise*s) for c,s in side[-2::-1]]
    f.face([(a,y,b) for a,b in pts],m)


def merli(q, a, b, z, m='Alberese', low=.2, w=.25, gap=.17, h=.36, t=.13):
    """A parapet with swallow-tail battlements from a to b. It looks to the right-hand side of that line."""
    long = hypot(b[0]-a[0],b[1]-a[1])
    f = Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    f.block(-t/2,t/2,z+low/2,long-t,t,low,m)
    n = max(1,int((long+gap*.7)/(w+gap)))
    for i in range(n):
        u = ((i+.5)/n-.5)*long
        polygon(f,[(u-w/2,z+low),(u+w/2,z+low),(u+w/2,z+low+h),(u+.2*w,z+low+.72*h),(u,z+low+.5*h),(u-.2*w,z+low+.72*h),(u-w/2,z+low+h)],0.,t,m)


def torre(q, pts, h, m='Alberese', merlata=True):
    """A tower on a battered foot over a polygon that runs counterclockwise."""
    cu, cv = (sum(p[i] for p in pts)/len(pts) for i in (0,1))

    def ring(k, z):
        return [(cu+(u-cu)*k,cv+(v-cv)*k,z) for u,v in pts]
    rings(q,[ring(1.12,-.3),ring(1.12,.05),ring(1.,.66),ring(1.,h-.14),ring(1.05,h-.1),ring(1.05,h-.03),ring(1.,h-.02),ring(1.,h)],m)
    if merlata:
        for a,b in zip(pts,pts[1:]+pts[:1]):
            merli(q,a,b,h,m)
    else:
        rings(q,[ring(1.03,h),ring(1.03,h+.07),ring(.98,h+.1)],m)


def feritoia(f, u, y, z, h=.36, m='Pietra chiara'):
    quad(f,u,y-.008,z-.04,.13,h+.08,m)
    quad(f,u,y-.014,z,.05,h,'reveal')


def portale(f, u, y, k=1.):
    """The gate in white and green stone under a low gable."""
    f.block(u,y-.05*k,.62*k,1.04*k,.16*k,1.24*k,'Righe del portale')
    ogiva(f,u,y-.14*k,0.,.62*k,1.02*k,'Marmo')
    ogiva(f,u,y-.15*k,0.,.46*k,.88*k,'reveal')
    f.block(u,y-.06*k,1.27*k,1.16*k,.2*k,.06*k,'Marmo')
    polygon(f,[(u-.6*k,1.3*k),(u+.6*k,1.3*k),(u,1.62*k)],y-.16*k,.18*k,'Marmo')
    f.face([(u-.38*k,y-.168*k,1.34*k),(u+.38*k,y-.168*k,1.34*k),(u,y-.168*k,1.54*k)],'Serpentino')
    f.block(u,y-.3*k,.03,1.3*k,.5*k,.08,'Lastrico')


def castello():
    b = city_parts()
    q = Plot(b,CASTELLO[0],CASTELLO[1],0.,CASTELLO[2],.95)
    corner = 1.45                                                    # how far a corner tower reaches along the wall
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        long = 2*LATO if k%2 == 0 else 2*(LATO-SPESSORE)
        f.block(0,-LATO+SPESSORE/2,CAMMINO/2-.15,long,SPESSORE,CAMMINO+.3,'Alberese')
        f.face([(-LATO,-LATO-.13,0.),(LATO,-LATO-.13,0.),(LATO,-LATO-.002,.5),(-LATO,-LATO-.002,.5)],'Alberese')
        for u0,u1 in ((-LATO+corner,-1.),(1.,LATO-corner)):
            merli(f,(u0,-LATO),(u1,-LATO),CAMMINO)
            f.block((u0+u1)/2,-LATO,CAMMINO-.09,u1-u0,.07,.06,'Alberese')
            for t in (.28,.74):
                feritoia(f,u0+t*(u1-u0),-LATO,1.02)
        if k in (0,3):
            # The two towers of the counts' older palace. They are higher and have no battlements.
            torre(f,[(-1.1,-LATO-.5),(1.1,-LATO-.5),(1.1,-LATO+1.15),(-1.1,-LATO+1.15)],3.62,'Alberese antico',False)
            for z in (1.2,2.4):
                finestrone(f,0.,-LATO-.5,z,.2,.46,'Alberese','reveal',.05,6)
            f.block(0,-LATO-.5,2.1,2.24,.06,.06,'Alberese antico')
        else:
            torre(f,[(-.98,-LATO-.3),(0.,-LATO-1.),(.98,-LATO-.3),(.98,-LATO+.95),(-.98,-LATO+.95)],2.86)
            for s in (-1,1):
                g = Plot(f,s*.49,-LATO-.65,0.,s*atan2(.7,.98))
                feritoia(g,0.,0.,1.5)
        o, i = LATO+.62, LATO-corner
        torre(f,[(-o,-o),(-i,-o),(-i,-i),(-o,-i)],2.92)
        for side,g,span,y in lati(Plot(f,-(o+i)/2,-(o+i)/2),o-i,o-i):
            for z in (.9,1.9):
                feritoia(g,0.,y,z)
    portale(Plot(q,0,0,0,pi/2),-2.15,-LATO,1.12)

    # The court. Pointed blind arches and half columns are all that was built of the vaulted halls.
    c = LATO-SPESSORE
    q.face([(-c,-c,.04),(c,-c,.04),(c,c,.04),(-c,c,.04)],'Ghiaia')
    for u,v in ((-1,1),(1,1),(-1,-1),(1,-1)):
        q.face([(u*2.05+a,v*2.05+e,.055) for a,e in ((-1.35,-1.35),(1.35,-1.35),(1.35,1.35),(-1.35,1.35))],'Prato inglese')
    for k in (2,3):
        g = Plot(q,0,0,0,k*pi/2+pi)
        for u in (-2.1,0.,2.1):
            ogiva(g,u,c-.012,.05,1.5,1.6,'Marmo',7)
            ogiva(g,u,c-.024,.05,1.3,1.48,'Alberese antico',7)
        for u in (-1.05,1.05):
            g.vertical(u,c-.03,.0,1.5,.09,'Alberese',n=8)
            lathe(g,u,c-.03,[(1.46,.09),(1.62,.17),(1.68,.17)],'Marmo',8)
        g.block(0,c-.03,CAMMINO-.12,2*c,.06,.06,'Alberese')
        for i in range(27):
            quad(g,(i/26-.5)*2*(c-.1),c-.76,CAMMINO,.014,.22,'Ferro')
        g.block(0,c-.76,CAMMINO+.22,2*c,.02,.02,'Ferro')
    for s in (-1,1):
        # Two spiral stairs climb to the wall walk.
        lathe(q,s*3.42,3.42,[(0.,.46),(CAMMINO+.62,.46),(CAMMINO+.62,.52),(CAMMINO+.7,.52),(CAMMINO+1.,.05)],'Alberese antico',14)
        for i in range(3):
            g = Plot(q,s*3.42,3.42,0.,-.5*s+.35*i)
            feritoia(g,0.,-.455,.5+.7*i,.24)
    # The summer cinema: a screen, a low stage and rows of red chairs.
    g = Plot(q,0,0,0,2*pi)
    g.block(0.,3.35,.14,2.7,.8,.2,'Legno')
    g.block(0.,3.58,.86,2.16,.06,1.2,'Ferro')
    quad(g,0.,3.54,.3,2.06,1.1,'Schermo')
    for i in range(9):
        for s in (-1,1):
            g.block(s*.72,2.55-.36*i,.14,1.12,.13,.05,'Tela rossa')
            g.block(s*.72,2.5-.36*i,.22,1.12,.03,.14,'Tela rossa')
    b.draw('Castello',0,0,0)
    return q


surface('Schermo','dfe8f4',.5,glow=.9)

rocca = castello()
plots.reserve(CASTELLO[0],CASTELLO[1],14.6,14.6,CASTELLO[2],fixed=True)


def smusso(h, r, n=6):
    """A square of half a side h with round corners, counterclockwise."""
    return [(sx*(h-r)+r*cos(a),sy*(h-r)+r*sin(a)) for sx,sy,a0 in ((1,1,0.),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi))
            for a in [a0+pi/2*i/n for i in range(n+1)]]


p = city_parts()
q = Plot(p,CASTELLO[0],CASTELLO[1],0.,CASTELLO[2])
q.face([(u,v,.03) for u,v in smusso(7.2,2.8)],'Prato inglese')
fascia(q,smusso(7.2,2.8),0.,.14,.055,'Pietra chiara',True)
fascia(q,smusso(6.25,2.1),-.16,.22,.045,'Ghiaia',True)
q.face([(5.3,-2.65,.05),(7.4,-2.9,.05),(7.4,-1.6,.05),(5.3,-1.75,.05)],'Ghiaia')
p.draw('Prato del castello',0,0,0)
x, d, _ = rocca.point(0.,-LATO+.3)
rod(xyz(x,d,3.4),xyz(x,d,5.),.03,'Ferro')
tricolour('Bandiera italiana',x+.03,d,4.94,1.02,('3f8a55','f6f1e6','c5402f'),.12,vertical=True)
x, d, _ = rocca.point(-LATO+.3,0.)
rod(xyz(x,d,3.4),xyz(x,d,4.76),.028,'Ferro')
tricolour('Bandiera europea',x+.03,d,4.7,.86,('2f4f9e',),.12)


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Santa Maria delle Carceri')


def riquadro(f, u, y, z, w, h, t=.06, m='Marmo'):
    """A white panel in a frame of green serpentine."""
    quad(f,u,y-.008,z,w,h,'Serpentino')
    quad(f,u,y-.015,z+t,w-2*t,h-2*t,m)


def verso_noi(f):
    a, b = f.point(0,0), f.point(0,1)
    return b[1]-a[1] > .06*hypot(b[0]-a[0],b[1]-a[1])


def carceri():
    """A Greek cross of 1495: white panels framed in green in two orders, a tiled cone over a drum with twelve round windows."""
    b = city_parts()
    q = Plot(b)
    w, r = 2.5, 2.62                                                 # the width of an arm and its reach
    h1, h2 = 1.62, 2.98                                              # the top of either order
    q.block(0,0,h2/2-.25,w,2*r,h2+.5,'Marmo')
    q.block(0,0,h2/2-.25,2*r,w,h2+.49,'Marmo')
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        for s in (-1,1):
            # Two slopes of tiles from the pediment back to the drum.
            pts = [(s*(w/2+.1),-r-.1,h2+.08),(s*(w/2+.1),-w/2+.1,h2+.08),(0.,-w/2+.1,h2+.56),(0.,-r-.1,h2+.56)]
            f.face(pts if s > 0 else pts[::-1],'Coppo')
        if not verso_noi(f):
            continue
        for y,u,long,front in ((-r,0.,w,True),(-w/2,-(r+w/2)/2,r-w/2,False),(-w/2,(r+w/2)/2,r-w/2,False)):
            f.block(u,y-.03,.09,long+.08,.1,.3,'Marmo')
            f.block(u,y-.03,h1+.03,long+.1,.1,.06,'Marmo')
            quad(f,u,y-.012,h1+.06,long,.09,'Serpentino')
            f.block(u,y-.045,h1+.17,long+.14,.13,.05,'Marmo')
            quad(f,u,y-.012,h2-.12,long,.08,'Serpentino')
            f.block(u,y-.05,h2+.0,long+.16,.16,.07,'Marmo')
            for o in ((.11,.37) if front else (.1,)):
                for s in (-1,1):
                    for z0,z1 in ((.24,h1),(h1+.2,h2-.12)):
                        f.block(u+s*(long/2-o),y-.02,(z0+z1)/2,.15,.05,z1-z0,'Marmo')
                        quad(f,u+s*(long/2-o),y-.053,z0+.09,.05,z1-z0-.18,'Serpentino')
            if front:
                f.block(0,y-.03,.6,.6,.08,.96,'Marmo')
                quad(f,0.,y-.078,.14,.36,.76,'Legno')
                polygon(f,[(-.37,1.1),(.37,1.1),(0.,1.32)],y-.1,.12,'Marmo')
                f.face([(-.2,y-.105,1.13),(.2,y-.105,1.13),(0.,y-.105,1.25)],'Serpentino')
                f.block(0,y-.24,.03,1.5,.5,.1,'Pietra chiara')
                finestrone(f,0.,y,h1+.36,.24,.52,'Marmo','cool',.07,6)
                for s in (-1,1):
                    riquadro(f,s*.53,y,.3,.3,1.2)
                    riquadro(f,s*.47,y,h1+.28,.36,.8)
                z = h2+.05
                polygon(f,[(-w/2-.12,z),(w/2+.12,z),(0.,z+.56)],y-.1,.3,'Marmo')
                f.face([(-w/2+.14,y-.108,z+.05),(w/2-.14,y-.108,z+.05),(0.,y-.108,z+.46)],'Serpentino')
                f.face([(-w/2+.34,y-.115,z+.085),(w/2-.34,y-.115,z+.085),(0.,y-.115,z+.39)],'Marmo')
                g = Plot(f,0.,y-.12,z+.19)
                for e,m in ((.09,'Serpentino'),(.055,'smoke')):
                    g.face([(e*cos(2*pi*i/10),-.005*(m == 'smoke'),e*sin(2*pi*i/10)) for i in range(10)],m)
            else:
                riquadro(f,u,y,.3,long-.44,1.2)
                riquadro(f,u,y,h1+.28,long-.44,.8)
    q.block(0,0,h2+.3,w-.1,w-.1,.7,'Marmo')
    z = h2+.62
    lathe(q,0,0,[(z,1.24),(z+.1,1.24),(z+.1,1.16),(z+.86,1.16),(z+.86,1.24),(z+.93,1.32),(z+.98,1.32)],'Marmo',36)
    for i in range(12):
        f = Plot(q,0,0,0,2*pi*(i+.5)/12)
        if verso_noi(f):
            g = Plot(f,0.,-1.165,z+.48)
            for e,y,m in ((.17,-.004,'Serpentino'),(.135,-.012,'Marmo'),(.095,-.02,'smoke')):
                g.face([(e*cos(2*pi*j/12),y,e*sin(2*pi*j/12)) for j in range(12)],m)
    lathe(q,0,0,[(z+.98,1.37),(z+1.03,1.37),(z+1.93,.27)],'Coppo',36)
    t = z+1.88
    lathe(q,0,0,[(t,.3),(t+.07,.3),(t+.07,.2),(t+.55,.2),(t+.55,.28),(t+.62,.28)],'Marmo',12)
    for i in range(8):
        quad(Plot(q,0,0,0,2*pi*i/8),0.,-.197,t+.13,.075,.36,'smoke')
    lathe(q,0,0,[(t+.62,.26),(t+.74,.2),(t+.86,.07),(t+.92,.02)],'Piombo',12)
    lathe(q,0,0,[(t+.9,.02),(t+.95,.06),(t+1.01,.06),(t+1.05,.02)],'Oro',8)
    q.block(0,0,t+1.17,.022,.022,.26,'Oro')
    q.block(0,0,t+1.2,.14,.022,.022,'Oro')
    return b


surface('Piombo','a9b6bd',.44,.32,('7f8c94',(3.1,3.3,1.2),.01))
b = carceri()
chiesa = Plot(b,CARCERI[0],CARCERI[1],suolo(CARCERI[1]-2.4)+.03,-.42)
b.draw('Santa Maria delle Carceri',chiesa.at[0],chiesa.at[1],chiesa.at[2],chiesa.turn)
town.reserve(CARCERI[0],CARCERI[1],6.4,6.4,-.42)
plots.reserve(CARCERI[0],CARCERI[1],6.,6.,-.42,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Duomo, Palazzo Pretorio e San Francesco')


def campanile(q, u, v, w, h, low, striped, levels=(1,1,2,3), tip='Coppo'):
    """A square bell tower: plain stone, then striped storeys whose windows gain a light on every floor."""
    f = Plot(q,u,v)
    f.block(0,0,low*h/2-.2,w,w,low*h+.4,'Alberese antico')
    top = .93*h
    f.block(0,0,(low*h+top)/2,.98*w,.98*w,top-low*h,striped)
    n = len(levels)
    for j,lights in enumerate(levels):
        z0, z1 = low*h+(top-low*h)*j/n, low*h+(top-low*h)*(j+1)/n
        f.block(0,0,z0,1.1*w,1.1*w,.07,'Marmo')
        for k,g,span,y in lati(f,.98*w,.98*w):
            for i in range(lights):
                t = .22*w
                finestrone(g,(i-(lights-1)/2)*1.25*t,y,z0+.26*(z1-z0),t,.52*(z1-z0),'Marmo','reveal',.025,6)
    f.block(0,0,top+.03,1.2*w,1.2*w,.09,'Marmo')
    for k,g,span,y in lati(f,1.12*w,1.12*w,True):
        g.block(0,y+.03,top+.17,span-.06*(k%2),.06,.2,'Marmo')
    lathe(f,0,0,[(top+.1,.7*w),(h+.1,.03)],tip,4,pi/4)


def duomo():
    """Santo Stefano: a striped front with a clock, Donatello's pulpit on its corner, striped arcades, a tall transept."""
    b = city_parts()
    q = Plot(b)
    half, n, l, aisle, nave = 1.75, .95, 6.3, 1.6, 2.95                # half the width, half the nave, length, heights
    q.block(0,l/2,aisle/2-.4,2*half,l,aisle+.8,'Righe del Duomo')
    q.block(0,l/2,(aisle+nave)/2,2*n,l,nave-aisle+.1,'Alberese')
    for s in (-1,1):
        pts = [(s*(half+.12),0.,aisle-.02),(s*(half+.12),l,aisle-.02),(s*n,l,aisle+.5),(s*n,0.,aisle+.5)]
        q.face(pts if s > 0 else pts[::-1],'Coppo')
    falde(Plot(q,0,l/2),2*n,l,nave,.44,'Coppo antico',None,.1)
    f = Plot(q,0,0,0,pi/2)
    for i in range(8):
        u = .5+i*.76
        finestrone(f,u,-half,.18,.5,1.06,'Marmo','Alberese',.05,8)
        quad(f,u,-half-.03,.62,.1,.42,'reveal')
        f.block(u+.38,-half-.02,.68,.07,.06,1.3,'Marmo')
        if i%2:
            finestrone(f,u,-n,aisle+.66,.13,.46,'Marmo','reveal',.03,6)
    f.block(l/2,-half-.03,aisle-.07,l,.08,.07,'Marmo')
    # The front rises above the roofs behind it.
    line = [(-half-.06,-.3),(half+.06,-.3),(half+.06,2.05),(1.36,2.3),(1.12,2.75),(1.,3.3),(.6,3.62),(0.,3.98),(-.6,3.62),(-1.,3.3),(-1.12,2.75),(-1.36,2.3),(-half-.06,2.05)]
    polygon(q,line,-.16,.3,'Righe del Duomo')
    for (u,z),(v,w) in zip(line[2:],line[3:]):
        q.tube((u,-.05,z+.02),(v,-.05,w+.02),.055,'Marmo',n=5)
    for u in (-half,-.98,.98,half):
        q.block(u,-.17,1.,.1,.08,2.2,'Marmo')
    q.block(0,-.18,2.12,2*half+.2,.1,.08,'Marmo')
    finestrone(q,0.,-.19,0.,.62,1.3,'Marmo','Legno',.1,8)
    arch(q,0.,-.225,.84,.62,.46,.31,'7fb0c4',8)                      # the glazed relief by Della Robbia
    lathe(Plot(q,0,0),0,0,[(3.96,.03),(4.12,.05),(4.2,.02)],'Marmo',6)
    g = Plot(q,0.,-.17,2.86)
    for r,y,m in ((.36,-.01,'Serpentino'),(.31,-.02,'Marmo'),(.05,-.03,'Ferro')):
        g.face([(r*cos(2*pi*i/16),y,r*sin(2*pi*i/16)) for i in range(16)],m)
    g.face([(-.015,-.028,0.),(.015,-.028,0.),(.01,-.028,.25),(-.01,-.028,.25)],'Ferro')
    g.face([(0.,-.028,-.015),(.17,-.028,.08),(.165,-.028,.1),(0.,-.028,.015)],'Ferro')
    # The pulpit of the Holy Belt under its umbrella roof.
    u, v = half+.12, -.12
    lathe(q,u,v,[(.86,.05),(1.04,.24),(1.2,.44),(1.27,.47)],'Marmo',18)
    lathe(q,u,v,[(1.27,.42),(1.62,.42)],'e3c58a',18)
    for i in range(14):
        a = 2*pi*i/14
        q.block(u+.43*cos(a),v+.43*sin(a),1.44,.045,.045,.34,'Marmo')
    lathe(q,u,v,[(1.62,.48),(1.69,.48)],'Marmo',18)
    q.vertical(u,v,1.6,2.36,.05,'Marmo',n=6)
    lathe(q,u,v,[(2.24,.7),(2.32,.72),(2.62,.06)],'Coppo',18)
    # Giovanni Pisano's transept is higher and wider than the old church.
    f = Plot(q,.35,l+.95,0,0.)
    f.block(0,0,1.45,5.1,1.9,3.7,'Alberese')
    falde(Plot(f,0,0,0,pi/2),1.9,5.1,3.3,.56,'Coppo','Alberese',.1)
    for k,g,span,y in lati(f,5.1,1.9):
        for i in range(1 if k%2 else 5):
            ogiva(g,((i+.5)/(1 if k%2 else 5)-.5)*span,y-.012,.9,.3,1.75,'Marmo')
            ogiva(g,((i+.5)/(1 if k%2 else 5)-.5)*span,y-.022,.96,.18,1.6,'smoke')
        g.block(0,y-.03,.72,span+.06,.08,.06,'Marmo')
    campanile(q,half+.6,l-1.05,.94,6.,.5,'Righe del campanile')
    return b


def dadi(q, a, b, z, m, w=.2, gap=.17, h=.26, t=.13):
    """Square battlements from a to b."""
    long = hypot(b[0]-a[0],b[1]-a[1])
    f = Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    f.block(-t/2,t/2,z+.08,long-t,t,.16,m)
    n = max(1,int((long+gap)/(w+gap)))
    for i in range(n):
        f.block(((i+.5)/n-.5)*(long-w*.2),t/2,z+.16+h/2,w,t,h,m)


def pretorio():
    """The medieval town hall: a tall block, one part of brick, with battlements, a bell gable and an outside stair."""
    b = city_parts()
    q = Plot(b)
    w, l, h = 2.7, 2.3, 3.7
    q.block(-.45,0,h/2-.3,w-.9,l,h+.6,'Alberese antico')
    q.block(.9,0,h/2-.3,.9,l-.02,h+.6,'Cotto')
    edge = [(-w/2-.1,-l/2-.1),(w/2+.1,-l/2-.1),(w/2+.1,l/2+.1),(-w/2-.1,l/2+.1)]
    q.block(0,0,h+.03,w+.2,l+.2,.1,'Pietra chiara')
    for a,c in zip(edge,edge[1:]+edge[:1]):
        dadi(q,a,c,h+.08,'Alberese antico')
    for k,f,span,y in lati(q,w,l):
        n = 4 if k%2 == 0 else 3
        for j,z in enumerate((1.5,2.55)):
            f.block(0,y-.02,z-.12,span+.04,.06,.05,'Pietra chiara')
            for i in range(n):
                u = ((i+.5)/n-.5)*span
                for s in (-1,1):
                    finestrone(f,u+s*.09,y,z,.13,.5,'Pietra chiara',caso.choice(('smoke','honey','cool')),.03,6)
        for i in range(n-1):
            finestrone(f,((i+.9)/n-.5)*span,y,0.,.3,.72,'Pietra chiara','Legno',.05,6)
    # The stair to the main floor and the bell gable with the clock.
    for i in range(10):
        q.block(-1.2+.17*i,-l/2-.24,.065*(i+1),.17,.44,.13*(i+1),'Pietra chiara')
    q.block(.72,-l/2-.24,.65,.5,.44,1.3,'Pietra chiara')
    q.block(-.1,-l/2+.01,h+.62,.8,.24,.9,'Alberese')
    arch(q,-.1,-l/2-.12,h+.74,.34,.32,.17,'reveal',6)
    q.vertical(-.1,-l/2-.13,h+.8,h+.96,.09,'Oro',.04,n=8)
    polygon(q,[(-.56,h+1.07),(.36,h+1.07),(-.1,h+1.34)],-l/2-.12,.28,'Alberese')
    g = Plot(q,-.1,-l/2-.11,h+.44)
    for r,y,m in ((.19,-.01,'Pietra serena'),(.155,-.02,'opal')):
        g.face([(r*cos(2*pi*i/14),y,r*sin(2*pi*i/14)) for i in range(14)],m)
    return b


def chiostro(q, u, v, w, l, wing=1.15, h=1.02, wall='Intonaco crema', roof='Coppo', n=(6,6)):
    """Four low wings round a garden. Their arcades look inwards."""
    for k in range(4):
        long, reach = (w-.02,l/2) if k%2 == 0 else (l,w/2)
        f = Plot(q,u,v,.01*(k%2),k*pi/2)
        f.block(0,-reach+.35*wing,h/2-.1,long,.7*wing,h+.2,wall)
        f.block(0,-reach+wing/2,h+.02,long,wing,.05,wall)
        falde(Plot(f,0,-reach+wing/2,0,pi/2),wing,long,h+.04,.26,roof,wall,.1)
        g = Plot(f,0,0,0,pi)
        if verso_noi(g):
            portico(g,long-2*wing,reach-wing,h,n[k%2],wall,'Pietra serena',.3,.1,False)
        if verso_noi(f):
            for i in range(round(long/.7)):
                quad(f,((i+.5)/round(long/.7)-.5)*long,-reach-.012,.5*h,.16,.26*h,'smoke')
    q.face([(u-w/2+wing,v-l/2+wing,.03),(u+w/2-wing,v-l/2+wing,.03),(u+w/2-wing,v+l/2-wing,.03),(u-w/2+wing,v+l/2-wing,.03)],'Prato inglese')
    for a,b in ((w-2*wing,.24),(.24,l-2*wing)):
        q.face([(u+s*a/2,v+t*b/2,.045 if a > b else .05) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],'Ghiaia')
    lathe(q,u,v,[(.05,.26),(.12,.26),(.12,.17),(.36,.17),(.4,.22),(.44,.22)],'Pietra serena',10)


def san_francesco():
    """The friars' church beside the castle: a front of white and green bands, a plain brick nave and a cloister."""
    b = city_parts()
    q = Plot(b)
    w, l, h = 2.7, 7.4, 2.5
    q.block(0,l/2,h/2-.3,w,l,h+.6,'Cotto rosato')
    falde(Plot(q,0,l/2),w,l,h,.7,'Coppo','Cotto rosato',.12)
    polygon(q,[(-w/2-.08,-.3),(w/2+.08,-.3),(w/2+.08,h+.02),(0.,h+.86),(-w/2-.08,h+.02)],-.14,.24,'Righe di San Francesco')
    polygon(q,[(-w/2-.14,h+.02),(w/2+.14,h+.02),(w/2+.14,h+.1),(0.,h+.96),(-w/2-.14,h+.1)],-.18,.12,'Marmo')
    q.face([(-w/2+.3,-.19,h+.13),(w/2-.3,-.19,h+.13),(0.,-.19,h+.74)],'Cotto chiaro')
    finestrone(q,0.,-.15,0.,.56,1.22,'Marmo','Legno',.09,8)
    g = Plot(q,0.,-.15,1.86)
    for r,y,m in ((.3,-.01,'Marmo'),(.22,-.02,'smoke')):
        g.face([(r*cos(2*pi*i/14),y,r*sin(2*pi*i/14)) for i in range(14)],m)
    f = Plot(q,0,0,0,pi/2)
    for i in range(6):
        ogiva(f,1.+1.08*i,-w/2-.012,1.12,.3,1.,'Pietra chiara')
        ogiva(f,1.+1.08*i,-w/2-.022,1.17,.18,.88,'smoke')
        f.block(.46+1.08*i,-w/2-.04,1.1,.16,.12,2.2,'Cotto rosato')
    f = Plot(q,-w/2-.42,l-1.2)
    f.block(0,0,2.1,.9,.9,4.8,'Cotto rosato')
    for z in (2.6,3.4,4.46):
        f.block(0,0,z,1.,1.,.06,'Pietra chiara')
    for k,g,span,y in lati(f,.9,.9):
        for s in (-1,1):
            finestrone(g,s*.19,y,3.56,.2,.62,'Pietra chiara','reveal',.03,6)
    lathe(f,0,0,[(4.49,.74),(5.2,.03)],'Coppo',4,pi/4)
    chiostro(q,w/2+2.35,3.7,4.6,5.2)
    return b


city_bond(surface('Cotto rosato','c79c80',.78,texture=('9d6f58',(1.4,1.5,2.),.018)),course=.075)


def luogo(u, top):
    return town.spot(u,top)


def in_piano(parts, x, d, turn, scale=1., **options):
    """Stand a building level with the middle of its front. The ground of the kit falls away behind it."""
    a, b, p, q = (f(v[i] for v in parts.vs)*scale for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c, s = cos(turn), sin(turn)
    low = min(town.ground(x+u*c-v*s,d+u*s+v*c) for u in (a,p) for v in (b,q))
    town.put(parts,x,d,turn,scale=scale,sink=low-town.ground(x,d),**options)
    return Plot(city_parts(),x,d,town.ground(x,d),turn,scale)


cattedrale = in_piano(duomo(),*luogo(-7.9,.4655),-.5,.84,name='Duomo di Santo Stefano',haze=.06,flood=.22)
in_piano(pretorio(),*luogo(-12.2,.4805),-.3,.98,name='Palazzo Pretorio',haze=.05,flood=.2)
b = san_francesco()
FRATI = -17.4, 8.2, -1.02
b.draw('San Francesco',FRATI[0],FRATI[1],0.,FRATI[2])
frati = Plot(city_parts(),*FRATI[:2],0.,FRATI[2])
for u,v,w,l in ((-.3,3.9,3.9,8.4),(3.7,3.7,4.8,5.6)):
    x, d, _ = frati.point(u,v)
    plots.reserve(x,d,w,l,FRATI[2],fixed=True)
    town.reserve(x,d,w,l,FRATI[2])


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Opifici')


def capannoni(q, u, v, w, l, h, n, wall='Intonaco crema', roof='Coppo', rise=.46, windows=True):
    """Weaving sheds: n saw teeth across w, with glass on their steep sides."""
    t = w/n
    q.block(u,v,h/2-.3,w,l,h+.6,wall)
    for i in range(n):
        a, b = u-w/2+i*t, u-w/2+(i+1)*t
        q.face([(a,v-l/2-.05,h+.03),(b,v-l/2-.05,h+rise),(b,v+l/2+.05,h+rise),(a,v+l/2+.05,h+.03)],roof)
        q.face([(a,v-l/2-.05,h-.02),(b,v-l/2-.05,h+rise-.05),(b,v-l/2-.05,h+rise),(a,v-l/2-.05,h+.03)],'Pietra chiara')
        q.face([(a,v-l/2,h),(b,v-l/2,h),(b,v-l/2,h+rise-.03)],wall)
        q.face([(b,v+l/2,h),(a,v+l/2,h),(b,v+l/2,h+rise-.03)],wall)
        q.face([(b,v-l/2,h),(b,v+l/2,h),(b,v+l/2,h+rise-.02),(b,v-l/2,h+rise-.02)],'joinery')
        m = max(3,round(l/.44))
        for j in range(m):
            e, f = v-l/2+l*(j+.08)/m, v-l/2+l*(j+.92)/m
            q.face([(b+.012,e,h+.07),(b+.012,f,h+.07),(b+.012,f,h+rise-.06),(b+.012,e,h+rise-.06)],
                   caso.choice(('Vetrata','Vetrata','Vetrata','Vetrata','honey')))
        if windows:
            for s in (-.24,.24):
                arch(q,u-w/2+(i+.5+s)*t,v-l/2-.012,.24,.34*t,.66*h,.1*t,'Pietra chiara',6)
                arch(q,u-w/2+(i+.5+s)*t,v-l/2-.022,.29,.25*t,.55*h,.07*t,caso.choice(('cool','smoke','honey','smoke')),6)
    if windows:
        m = max(2,round(l/.8))
        f = Plot(q,u,v,0,-pi/2)
        for j in range(m if verso_noi(f) else 0):
            arch(f,((j+.5)/m-.5)*l,-w/2-.012,.28,.42,.62*h,.12,'Pietra chiara',6)
            arch(f,((j+.5)/m-.5)*l,-w/2-.022,.33,.32,.52*h,.09,caso.choice(('cool','smoke','honey')),6)


def ciminiera(q, u, v, h, r=.32, m='Mattone'):
    """A round brick stack on a square foot, with iron hoops and a moulded crown."""
    q.block(u,v,.05*h-.1,2.9*r,2.9*r,.1*h+.2,m)
    q.block(u,v,.105*h,3.2*r,3.2*r,.05,'Pietra chiara')
    lathe(q,u,v,[(.1*h,1.18*r),(.88*h,.72*r),(.885*h,.82*r),(.91*h,.92*r),(.935*h,.92*r),(.94*h,.76*r),(h,.72*r)],m,16)
    for i in range(1,6):
        t = .1+.13*i
        k = r*(1.18-.46*(t-.1)/.78)
        lathe(q,u,v,[(t*h,k+.012),(t*h+.03,k+.012)],'Ferro',16)
    q.vertical(u,v,h,h+.3,.01,'Ferro',n=4)


OPIFICIO = -13.7, -15.6, -.47
p = city_parts()
q = Plot(p,*OPIFICIO[:2],0.,OPIFICIO[2])
q.face([(-7.4,-5.2,.02),(7.6,-5.2,.02),(7.6,5.4,.02),(-7.4,5.4,.02)],'Lastrico')
capannoni(q,-2.2,-2.6,9.6,4.4,1.45,7,rise=.5)
capannoni(q,-5.2,2.4,3.6,4.8,1.3,3,'Intonaco avorio')
for u,v,w,l,floors,turn,wall,style in ((.9,4.3,8.4,1.9,3,0.,'Intonaco crema','capanna'),(4.6,1.4,2.1,3.8,2,0.,'Intonaco giallo','fronte'),
                                       (6.3,-2.9,2.3,3.4,2,0.,'Intonaco avorio','fronte')):
    casa(q,u,v,0.,w,l,floors,turn,1.,s=.54,wall=wall,roof='Coppo',style=style,shutter=None,stacks=0,pitch=.22)
q.face([(-2.9,.3,.035),(3.2,.3,.035),(3.2,3.,.035),(-2.9,3.,.035)],'Prato inglese')
q.block(.2,1.6,.09,3.1,1.1,.14,'Pietra serena')                      # the basin of the mill stream
q.face([(-1.22,1.14,.165),(1.62,1.14,.165),(1.62,2.06,.165),(-1.22,2.06,.165)],'cool')
ciminiera(q,6.7,1.4,8.9,.35)
q.block(6.6,3.4,.6,2.,2.1,1.4,'Mattone')                             # the boiler house
falde(Plot(q,6.6,3.4),2.,2.1,1.3,.36,'Coppo','Mattone')
for i,m in enumerate(('c4553f','e9b65f','3f7f8f','7a4f86','5f9a68','d98a4a')):
    # Lengths of cloth on the front of the museum.
    f = Plot(q,0,0,0,0.)
    quad(f,-6.4+1.2*i+.6,-4.835,.34,.2,1.02,m)


def drappi(q):
    """An installation for the museum. Bolts of wool fan out from the iron hoop."""
    palette = ('982b43','d44b34','f2a438','f3dfba','219998','20557e','423765')
    z = 8.9*.75+.014
    for i,m in enumerate(palette):
        u = -.48+1.14*i
        h = 2.16+.23*cos(.74*i)
        v = -5.08
        q.vertical(u,v,.02,h+.11,.023,'Ferro',n=6)
        q.vertical(u,v,.02,.16,.093,'Pietra serena',n=6)
        q.vertical(u,v,h+.04,h+.125,.042,'Globo',n=6)

        def textile(t,j):
            # t along the warp, j from one selvedge to the other.
            a = -2.61+.27*(i+.39*j)
            x, d = 6.7+.315*cos(a),1.4+.315*sin(a)
            swell = sin(pi*t)
            x += (u+.46*j-x)*t+.142*swell*sin(7*t+.33*i)
            d += (v-d)*t+.022*swell*j
            height = z+(h-z)*t-(.84+.08*sin(i))*swell
            fold = .09*sin(4.5*j+8*t+.52*i)+.02*sin(10*j-5*t)
            return x,d,height+fold*swell-.095*t*t*(1-j*j)

        q.tube((u-.49,v,h),(u+.49,v,h),.016,'Ferro',n=5)
        ts = [k/12 for k in range(11)]+[.874,.891,.95,1.]
        for k,(t,b) in enumerate(zip(ts,ts[1:])):
            for j in (-1.,-.5,0.,.5):
                q.face([textile(t,j),textile(b,j),textile(b,j+.5),textile(t,j+.5)],
                       ('Marmo' if i!=3 else '9d2637') if k==11 else m)
        for j in (-1.,1.):
            x,d,r = textile(0,j)
            q.tube((6.7,1.4,z),(x,d,r),.009,'Ferro',n=4)
    lamp('Campolmi • tessuti',xyz(*q.point(3.8,-6.3,5.1)),61.,1.8,'ffdbb3',xyz(*q.point(4.,-3.2,2.6)))
    lamp('Campolmi • torre',xyz(*q.point(8.1,-.18,1.6)),42.,.58,'ffb870',xyz(*q.point(6.7,1.4,5.6)))
    lamp('Campolmi • cortile',xyz(*q.point(3.84,-3.9,1.32)),14.,.42,'ffc16d')


drappi(q)
strollers('Campolmi • visitatori',87,[(*q.point(u,v,.025),n) for u,v,n in
          ((3.,-3.79,2),(4.48,-4.68,3),(4.37,-2.29,1),(3.32,-1.16,2),(3.31,-4.91,2))],
          ('e9dec6','317f8f','36363e','e8af6b','8f2846'),.34)
p.draw('Cimatoria Campolmi',0,0,0)
plots.reserve(*OPIFICIO[:2],15.4,11.,OPIFICIO[2],fixed=True)


def opificio(w, l, n, stack, wall, roof):
    """A mill in the distance: sheds, an office wing and a stack."""
    b = city_parts()
    q = Plot(b)
    capannoni(q,0,0,w,l,.9,n,wall,roof,.4,False)
    for k,f,span,y in lati(q,w,l):
        for i in range(round(span/.5)):
            quad(f,((i+.5)/round(span/.5)-.5)*span,y-.02,.26,.26,.42,caso.choice(('smoke','cool','honey')))
    q.block(-w/2-.6,.1*l,.8,1.1,.72*l,2.2,wall)
    falde(Plot(q,-w/2-.6,.1*l),1.1,.72*l,1.9,.24,'Coppo',wall,.08)
    for k,f,span,y in lati(Plot(q,-w/2-.6,.1*l),1.1,.72*l):
        for i in range(round(span/.42)):
            for z in (.4,1.1):
                quad(f,((i+.5)/round(span/.42)-.5)*span,y-.02,z,.16,.34,caso.choice(('smoke','cool','honey')))
    if stack:
        ciminiera(q,w/2+.5,.12*l,stack,.2)
    return b


for name,u,top,w,l,n,stack,turn,wall,roof,haze in (
        ('Il Fabbricone',2.5,.4625,6.2,4.8,6,4.9,-.55,'Cotto chiaro','Coppo antico',.1),
        ('Lanificio al Bisenzio',8.5,.4495,5.2,4.2,6,4.4,-.5,'e8dcc4','Coppo antico',.17),
        ('Tintoria di Santa Lucia',.2,.4425,5.,4.,5,4.2,-.5,'d9b79a','Coppo antico',.27),
        ('Lanificio di via Bologna',12.2,.4575,5.6,4.6,6,4.8,-.6,'efe4cf','Coppo',.12),
        ('Filatura',15.8,.4485,5.,4.2,5,4.6,-.5,'d9b79a','Lamiera',.2),
        ('Carbonizzo',-13.8,.448,5.2,4.2,6,4.6,-.45,'efe4cf','Coppo antico',.2),
        ('Rifinizione',-4.2,.4405,4.8,3.8,5,4.4,-.5,'e2c6a4','Lamiera',.3)):
    x, d = luogo(u,top)
    town.put(opificio(w,l,n,stack,wall,roof),x,d,turn,scale=town.size(d)*1.06,name=name,haze=haze)


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Ponti')


def ponte(p, a, b, z, w, arches, deep=.52, m='Pietra chiara', road='Asfalto', k=1.):
    """A stone bridge from a to b: flat arches between cutwaters, a parapet on either side. z is the roadway."""
    long = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,(a[0]+b[0])/2,(a[1]+b[1])/2,z,atan2(b[1]-a[1],b[0]-a[0]))
    t, pier, n = long/arches, .32*k, 8
    r = (t-pier)/2
    curve = [(-r*cos(pi*i/n),-deep+(deep-.1*k)*sin(pi*i/n)) for i in range(n+1)]
    for i in range(arches):
        u = (i+.5)*t-long/2
        for (e,g),(f,h) in zip(curve,curve[1:]):
            q.face([(u+e,-w/2,g),(u+f,-w/2,h),(u+f,-w/2,.02),(u+e,-w/2,.02)],m)
            q.face([(u+f,w/2,h),(u+e,w/2,g),(u+e,w/2,.02),(u+f,w/2,.02)],m)
            q.face([(u+e,-w/2,g),(u+e,w/2,g),(u+f,w/2,h),(u+f,-w/2,h)],'Pietra serena')
        for (e,g),(f,h) in zip(curve,curve[1:]):
            q.face([(u+e,-w/2-.02,g),(u+f,-w/2-.02,h),(u+f*1.06,-w/2-.02,h+.07*k),(u+e*1.06,-w/2-.02,g+.07*k)],'Marmo')
    for i in range(arches+1):
        u = i*t-long/2
        q.block(u,0,-deep/2-.14,pier,w,deep+.32,m)
        if 0 < i < arches:
            for s in (-1,1):
                f = Plot(q,u,s*w/2,0.,0 if s < 0 else pi)
                rings(f,[[(-pier/2,0.,c),(0.,-.3*k,c),(pier/2,0.,c)] for c in (-deep-.3,-.42*deep)],m)
                f.face([(-pier/2,0.,-.42*deep),(0.,-.3*k,-.42*deep),(0.,0.,-.2*deep)],m)
                f.face([(0.,-.3*k,-.42*deep),(pier/2,0.,-.42*deep),(0.,0.,-.2*deep)],m)
    q.block(0,0,.03,long+.9*k,w+.08,.06,m)
    q.face([(-long/2-.7*k,-.34*w,.066),(long/2+.7*k,-.34*w,.066),(long/2+.7*k,.34*w,.066),(-long/2-.7*k,.34*w,.066)],road)
    for s in (-1,1):
        q.block(0,s*(w/2-.01),.17*k+.05,long+.9*k,.09*k,.25*k,m)
        q.block(0,s*(w/2-.01),.32*k+.05,long+.96*k,.13*k,.05*k,'Marmo')
    return q


def traversa(d, tilt=0., o=1.15):
    """Both ends of a bridge that crosses the river at d."""
    return (riva(d-tilt,-1,o),d-tilt), (riva(d+tilt,1,o),d+tilt)


p = city_parts()
mercatale = ponte(p,*traversa(23.6,.45),suolo(23.6)+.17,1.7,3,.6)
p.draw('Ponte al Mercatale',0,0,0)
p = city_parts()
vittoria = ponte(p,*traversa(-11.9,-.5),.12,2.3,3,.6)
p.draw('Ponte alla Vittoria',0,0,0)
p = city_parts()
ponte(p,*traversa(43.,.2,.8),suolo(43.)+.1,1.,3,.42,k=.55)
bd.veil(p,town.air(43.),0.,town.sky).draw('Ponte Datini',0,0,0)

# The weir: two steps across the river with white water on them.
p = city_parts()
n = 16
for j,(y,drop,m) in enumerate(((0.,.16,'Foam'),(-.42,.07,'Foam'))):
    for i in range(n):
        e = [(2*(i+s)/n-1) for s in (0,1)]
        pts = [(fiume(PESCAIA)+c*(mezzo(PESCAIA)+.1),PESCAIA+y+.7*c) for c in e]
        z = acqua(PESCAIA+.01)+.02-.12*j
        p.face([(*pts[0],z-drop),(*pts[1],z-drop),(pts[1][0],pts[1][1]+.18,z),(pts[0][0],pts[0][1]+.18,z)],m)
        p.face([(pts[0][0],pts[0][1]-.34,z-drop+.012),(pts[1][0],pts[1][1]-.34,z-drop+.012),(*pts[1],z-drop+.012),(*pts[0],z-drop+.012)],m)
bd.veil(p,town.air(PESCAIA),0.,town.sky).draw('Pescaia',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Mura e viali')


def parallela(points, o, closed=False):
    """The line o metres to the right of a line, with mitred corners."""
    n, out = len(points), []
    for i in range(n):
        ways = []
        for j in (i-1,i):
            if closed or 0 <= j < n-1:
                (a,b), (c,e) = points[j%n], points[(j+1)%n]
                l = hypot(c-a,e-b)
                ways.append(((e-b)/l,(a-c)/l))
        u, v = (sum(w[k] for w in ways)/len(ways) for k in (0,1))
        k = o/max(.3,u*u+v*v)
        out.append((points[i][0]+k*u,points[i][1]+k*v))
    return out


def cinta(p, points, h, t, m='Alberese mura'):
    """A stretch of the city wall with a battered face on its right-hand side and a level coping."""
    out, mid, back = (parallela(points,o) for o in (t/2+.2,t/2,-t/2))
    for i in range(len(points)-1):
        k, l = h*grande(points[i][1]), h*grande(points[i+1][1])
        for lo,hi,z0,z1 in ((out,mid,(-.3,-.3),(.5*k,.5*l)),(mid,mid,(.5*k,.5*l),(k,l))):
            p.face([(*lo[i],z0[0]),(*lo[i+1],z0[1]),(*hi[i+1],z1[1]),(*hi[i],z1[0])],m)
        p.face([(*back[i+1],-.3),(*back[i],-.3),(*back[i],k),(*back[i+1],l)],m)
        p.face([(*mid[i],k),(*mid[i+1],l),(*back[i+1],l),(*back[i],k)],'Pietra chiara')


CINTA = MURA[:-1]+[(11.2,-22.6)]                                    # the wall ends in a tower beside the ring road
p = city_parts()
cinta(p,CINTA,1.3,.5)
# The bastion on the southern corner is a garden today.
x, d = MURA[2]
bastione = [(x-3.7,d+1.2),(x-4.2,d-1.5),(x+.2,d-3.6),(x+4.4,d-1.1),(x+3.8,d+1.5)]
cx, cd = x, d-.6
rings(p,[[(cx+(a-cx)*k,cd+(b-cd)*k,z) for a,b in bastione] for k,z in ((1.07,-.3),(1.07,0.),(1.,1.1),(1.,1.95))],'Alberese mura')
p.face([(cx+(a-cx)*.93,cd+(b-cd)*.93,1.965) for a,b in bastione],'Prato inglese')
fuori, dentro = parallela(bastione,.02), parallela(bastione,-.24)     # its parapet, in one piece round the corners
for i in range(4):
    p.face([(*fuori[i],1.9),(*fuori[i+1],1.9),(*fuori[i+1],2.2),(*fuori[i],2.2)],'Alberese mura')
    p.face([(*dentro[i+1],1.9),(*dentro[i],1.9),(*dentro[i],2.2),(*dentro[i+1],2.2)],'Alberese mura')
    p.face([(*fuori[i],2.2),(*fuori[i+1],2.2),(*dentro[i+1],2.2),(*dentro[i],2.2)],'Pietra chiara')
for a,b in ((dentro[0],fuori[0]),(fuori[4],dentro[4])):
    p.face([(*a,1.9),(*b,1.9),(*b,2.2),(*a,2.2)],'Alberese mura')
lungo_fiume = [(riva(d,-1,1.15),d) for d in (-7.4,-4.,0.,4.,8.,12.,16.,20.6)]
for (a,b),(c,e) in zip(lungo_fiume,lungo_fiume[1:]):
    # The wall goes on along the river as far as the Mercatale gate.
    f = Plot(p,(a+c)/2,(b+e)/2,suolo((b+e)/2),atan2(e-b,c-a))
    f.block(0,0,.3,hypot(c-a,e-b)+.02,.3,1.2,'Alberese mura')
    dadi(f,(-hypot(c-a,e-b)/2,-.15),(hypot(c-a,e-b)/2,-.15),.9,'Alberese mura')
for x,d,turn in ((-27.6,-18.9,-.47),(11.45,-22.25,.91)):
    # Square towers of the fourteenth century, open towards the town.
    f = Plot(p,x,d,0.,turn,.8*grande(d))
    f.block(0,0,1.05,2.1,1.9,2.5,'Alberese mura')
    for k,g,span,y in lati(f,2.1,1.9,True):
        dadi(g,(-span/2,y),(span/2,y),2.3,'Alberese mura')
        feritoia(g,0.,y,1.1,.4)
p.draw('Mura di Prato',0,0,0)

p = city_parts()
fascia(p,MURA,.45,5.9,.02,'Prato inglese')
fascia(p,MURA,4.5,5.05,.035,'Ghiaia')
fascia(p,MURA,5.9,6.7,.045,'Lastrico')
fascia(p,MURA,9.7,10.4,.045,'Lastrico')
fascia(p,MURA,10.4,30.,.02,'Orto')
p.draw('Prati delle mura',0,0,0)
p = city_parts()
RACCORDO = [(18.6,-25.8),(20.,-21.6),(18.6,-17.2),(16.,-14.4)]
PIAVE = [(6.7,.7),(11.2,-8.1)]
EST = [(23.4,-12.6),(29.,-13.6),(40.,-15.)]
fascia(p,MURA,6.7,9.7,.03,'Asfalto')
fascia(p,RACCORDO,-1.4,1.4,.032,'Asfalto')
fascia(p,PIAVE,-1.3,1.3,.034,'Asfalto')
fascia(p,[(16.2,-11.9),(17.9,-11.6)],-1.,1.,.036,'Asfalto')
fascia(p,EST,-1.1,1.1,.03,'Asfalto')
LUNGARNO = [(riva(d,1,3.1),d) for d in (-14.,-10.,-6.,-2.,2.,6.,10.,14.4)]    # the road on the right bank
fascia(p,LUNGARNO,-.85,.85,.028,'Asfalto')
disco(p,*SAN_MARCO,4.1,.028,'Asfalto',40,2.5)
p.draw('Service lane',0,0,0)
p = city_parts()
for line,a,b in ((PIAVE,1.3,1.95),(PIAVE,-1.95,-1.3),(RACCORDO,1.4,1.9),(RACCORDO,-1.9,-1.4),(LUNGARNO,.85,1.75),(LUNGARNO,-1.5,-.85)):
    fascia(p,line,a,b,.05,'Lastrico')
for line in (parallela(MURA,8.2),PIAVE,RACCORDO,LUNGARNO):
    # Broken centre lines.
    for a,b in zip(line,line[1:]):
        n = int(hypot(b[0]-a[0],b[1]-a[1])/1.1)
        for i in range(n):
            s, e = ((i+t)/n for t in (.1,.55))
            fascia(p,[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (s,e)],-.03,.03,.048,'Tela')
p.draw('Viali • marciapiedi',0,0,0)


def forma(p, x, d, z, r, turn, n=40):
    """Henry Moore's Square Form with Cut: a heavy ring of white marble, softly squared, with a slanting slit."""
    q = Plot(p,x,d,z,turn)
    row = []
    for i in range(n+1):
        a = 1.92+(2*pi-.16)*i/n
        c, s = cos(a), sin(a)
        k = (abs(c)**3.6+abs(s)**3.6)**(-1/3.6)
        h = .34*(1+.22*cos(2*a+.6))                                  # the block is thicker at the shoulders
        lo, hi = .43*r*(1+.1*cos(a-.7)), r*k*(1.02 if s < 0 else .97)
        row.append([(lo*c,-h*r*.82,lo*s),(hi*.9*c,-h*r,hi*.9*s),(hi*c,-h*r*.55,hi*s),(hi*c,h*r*.55,hi*s),(hi*.9*c,h*r,hi*.9*s),(lo*c,h*r*.82,lo*s)])
    vs = [(u,v,w+r*1.0) for ring in row for u,v,w in ring]
    m = len(row[0])
    fs = [(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
    q.add(vs,[f[::-1] for f in fs]+[tuple(range(m)),tuple(range(n*m,n*m+m))[::-1]],'Marmo Moore')


surface('Marmo Moore','fbf8f1',.42,texture=('e3ded3',(1.7,1.9,1.5),.01))
p = city_parts()
disco(p,*SAN_MARCO,2.5,.06,'Pietra chiara',40)
disco(p,*SAN_MARCO,2.36,.075,'Prato inglese',40)
disco(p,*SAN_MARCO,1.15,.09,'Lastrico',28)
forma(p,*SAN_MARCO,.12,.92,.35)
p.draw('Piazza San Marco',0,0,0)
plots.reserve(*SAN_MARCO,8.6,8.6,fixed=True)


def strada(points, half):
    """Keep a street free of houses."""
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            plots.reserve(x+(u-x)*t,d+(v-d)*t,2*half,hypot(u-x,v-d)/n+.2,atan2(x-u,v-d),fixed=True)


strada(PIAVE,2.)
strada(RACCORDO,2.)
strada(EST,1.5)
strada(MURA,1.1)
strada(parallela(MURA,8.2),2.4)
strada([(17.,-11.9),(23.4,-12.6)],1.5)
plots.reserve(cx,cd,9.4,6.,fixed=True)
for i in range(74):
    d = -46.+.9*i
    plots.reserve(fiume(d),d,2*mezzo(d)+2.4,1.1,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Case')
corti = []                                                          # yards: four corners and the size of things in them


def isolato(name, seed, s0, s1, t0, t1, *, deep=2.5, **kw):
    """A block of houses round a yard, given on the plan of the old town."""
    c = [pianta(s0,t0),pianta(s1,t0),pianta(s1,t1),pianta(s0,t1)]
    p = city_parts()
    for i,(a,b) in enumerate(zip(c,c[1:]+c[:1])):
        schiera('',seed+7*i,[a,b],p=p,**kw)
    p.draw(name,0,0,0)
    if min(s1-s0,t1-t0) > 2*deep:
        corti.append([pianta(s,t) for s,t in ((s0+deep,t0+deep),(s1-deep,t0+deep),(s1-deep,t1-deep),(s0+deep,t1-deep))])


for name,seed,s0,s1,t0,t1,kw in (
        ('Via Cairoli',11,-15.6,-5.,-14.9,-9.9,dict(floors=(3,3,4))),
        ('Via Ricasoli',21,-3.4,7.4,-14.4,-9.1,dict(floors=(2,3,3),arcades=.15)),
        ('Via Santa Chiara',31,8.8,17.,-14.8,-9.8,dict(floors=(2,3,3))),
        ('Via dei Bizzochi',41,-9.,5.6,-20.6,-16.4,{}),
        ('Via Puccetti',51,7.2,17.2,-21.4,-16.2,dict(floors=(2,2,3))),
        ('Via delle Mura',61,10.6,19.4,-26.4,-22.9,dict(floors=(2,2,3))),
        ('Via Cavour',71,18.6,24.2,-20.6,-14.8,dict(floors=(2,3))),
        ('Via Verdi',81,-26.,-17.2,-15.2,-10.2,dict(floors=(3,3,4))),
        ('Via Bovio',91,-23.,-10.6,-22.,-16.8,dict(floors=(2,3,3)))):
    isolato(name,seed,s0,s1,t0,t1,**kw)
schiera('Viale Piave • levante',101,[(8.7,1.2),(12.6,-6.5)],floors=(3,3,4),styles=('capanna','padiglione'),w=(1.9,2.6))
schiera('Viale Piave • ponente',103,[(9.,-8.8),(5.2,-1.4)],floors=(3,3,4),styles=('capanna','padiglione'),w=(1.9,2.6))
for name,seed,points,kw in (
        ('Riva destra',121,[(riva(d,1,5.),d) for d in (14.,10.,6.,2.,-2.,-6.,-10.4)],dict(floors=(3,4,4),styles=('padiglione','terrazza','capanna'))),
        ('Via Bologna',131,[(riva(d,1,10.6),d) for d in (14.,8.,2.,-4.,-10.4)],dict(floors=(2,3,4))),
        ('Borgo San Paolo',141,[(-20.8,13.),(-23.4,6.8)],dict(floors=(3,3)))):
    schiera(name,seed,points,**kw)


def palazzina(p, x, d, w, l, floors, turn, k, wall, tenda):
    """A block of flats of the sixties: shops and doors below, balconies with awnings between shuttered windows."""
    q = Plot(p,x,d,0.,turn,k)
    s, base = .5, .52
    h = base+floors*s+.06
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    q.block(0,0,base/2-.3,w+.05,l+.05,base+.6,'Travertino')
    tetto(q,w,l,h,.2*l,'Coppo','padiglione',.22)
    for i in (-1,0,1):
        camino(q,.3*i*w,.12*l,h,h+.62,.17)
    for i in range(3):
        # Solar collectors on the slope towards the street.
        q.face([(-.2*w+.55*i,-.34*l,h+.2*l*.36+.03),(-.2*w+.55*i+.46,-.34*l,h+.2*l*.36+.03),(-.2*w+.55*i+.46,-.14*l,h+.2*l*.7+.06),(-.2*w+.55*i,-.14*l,h+.2*l*.7+.06)],'smoke')
    for side,f,span,y in lati(q,w,l):
        n = max(3,round(span/.58))
        step = span*.95/n
        for i in range(n):
            u = (i+.5-n/2)*step
            door = side%2 == 0 and i%5 == 2
            quad(f,u,y-.035,.02,.7*step,.42,'Pietra serena')
            quad(f,u,y-.045,.02 if door else .1,.58*step,.37 if door else .27,'Legno' if door else caso.choice(panes))
            if door:
                f.block(u,y-.2,.47,.9*step,.36,.04,'Pietra chiara')
        for j in range(floors):
            z = base+j*s
            f.block(0,y-.012,z,span+.03,.03,.035,'Travertino')
            for i in range(n):
                u = (i+.5-n/2)*step
                if side%2 or i%5 in (0,2,4):
                    finestra(f,u,y,z+.14,.19,.26,'Travertino','Persiane grigie' if side%2 else 'Persiane verdi',1)
                    continue
                quad(f,u,y-.012,z+.04,.3,.38,'Travertino')
                quad(f,u,y-.02,z+.04,.24,.35,caso.choice(panes))
                f.block(u,y-.15,z+.0,.92*step,.32,.045,'Travertino')
                f.block(u,y-.3,z+.11,.92*step,.022,.17,'Vetrata' if (i+j)%3 else wall)
                for e in (-1,1):
                    f.block(u+e*.46*step,y-.16,z+.11,.022,.28,.17,'Vetrata' if (i+j)%3 else wall)
                if (3*i+5*j)%4 == 0:
                    f.face([(u-.24,y-.3,z+.29),(u+.24,y-.3,z+.29),(u+.24,y-.02,z+.45),(u-.24,y-.02,z+.45)],tenda)
    return q


p = city_parts()
for x,d,w,l,floors,turn,wall,tenda in ((-19.6,-36.8,5.4,2.4,3,-.47,'Intonaco avorio','Tela verde'), (-12.4,-41.,4.8,2.3,3,-.42,'Intonaco giallo','Tela ocra'),
                                       (8.8,-39.4,4.8,2.3,3,.32,'Intonaco avorio','Tela rossa'), (15.2,-35.,4.8,2.3,3,.7,'Intonaco rosa','Tela verde'),
                                       (-26.8,-31.8,5.,2.4,3,-.47,'Intonaco crema','Tela rossa')):
    k = grande(d)
    palazzina(p,x,d,w,l,floors,turn,k,wall,tenda)
    plots.reserve(x,d,k*w+.6,k*l+.8,turn,fixed=True)
    # A path to every door and a gravel walk along the front gardens.
    q = Plot(p,x,d,0.,turn,k)
    n = max(3,round(w/.58))
    for i in range(2,n,5):
        u = (i+.5-n/2)*w*.95/n
        q.face([(u-.14,-l/2-1.2,.03),(u+.14,-l/2-1.2,.03),(u+.14,-l/2,.03),(u-.14,-l/2,.03)],'Ghiaia')
    q.face([(-w/2-1.6,-l/2-1.55,.032),(w/2+1.6,-l/2-1.55,.032),(w/2+1.6,-l/2-1.2,.032),(-w/2-1.6,-l/2-1.2,.032)],'Ghiaia')
p.draw('Palazzine fuori le mura',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Città')
town.hill(26.,66.,13.,3.2)
town.hill(17.6,92.,8.,3.)
town.hill(10.4,96.2,3.4,1.25)
# Farther up the valley the river turns out of sight behind the houses.
town.river([(fiume(60.1),60.1),(7.3,67.),(6.7,74.),(5.6,81.),(3.4,86.6),(-.4,89.8),(-6.,91.2),(-16.,91.6),(-42.,91.6)],2*mezzo(60.),drop=.5)
for name,parts,u,top,turn,haze,flood in (
        ('San Domenico',bd.church(4.6,1,wall='Cotto rosato',trim='Pietra chiara',roof='Coppo',cap='Coppo',head='pyramid',clock=False,nave=1.05),-16.8,.481,.9,.06,.2),
        ('Sant’Agostino',bd.church(4.,1,wall='Intonaco crema',trim='Pietra chiara',roof='Coppo',cap='Coppo',head='pyramid',clock=False,nave=.9),-1.1,.4555,.8,.14,.2),
        ('San Bartolomeo',bd.church(3.9,1,wall='Cotto rosato',trim='Pietra chiara',roof='Coppo',cap='Coppo',head='pyramid',clock=False,nave=.8),3.1,.4845,-.7,.06,.2),
        ('Santa Maria del Soccorso',bd.church(3.6,1,wall='Intonaco giallo',trim='Pietra chiara',roof='Coppo',cap='Coppo',head='helm',nave=.8),14.2,.4675,.8,.12,.15),
        ('Chiesa Nuova',bd.church(3.2,1,wall='Intonaco crema',trim='Pietra chiara',roof='Coppo',cap='Coppo',head='pyramid',clock=False,nave=.8),-19.2,.451,.7,.22,.1)):
    x, d = luogo(u,top)
    town.put(parts,x,d,turn,scale=town.size(d),name=name,haze=haze,flood=flood)


def villa(x, d, turn, scala):
    """A country house on the slope: a square belvedere over a wide roof, a loggia, a terrace and an avenue of cypresses."""
    b = city_parts()
    q = Plot(b)
    w, l, h = 5.4, 2.7, 2.1
    c, s = scala*cos(turn), scala*sin(turn)

    def terra(u, v):
        return (town.ground(x+c*u-s*v,d+s*u+c*v)-town.ground(x,d))/scala-.05
    q.block(0,0,h/2-.6,w,l,h+1.2,'Intonaco avorio')
    tetto(q,w,l,h,.62,'Coppo','padiglione',.24)
    q.block(0,0,h+.62,1.7,1.4,1.3,'Intonaco avorio')
    tetto(q,1.7,1.4,h+1.27,.4,'Coppo','padiglione',.18)
    for k,f,span,y in lati(q,w,l):
        n = round(span/.62)
        for z,e in ((.5,.4),(1.42,.44)):
            for i in range(n):
                u = ((i+.5)/n-.5)*span
                if k or z > 1. or abs(u) > .9:
                    quad(f,u,y-.012,z-.04,.3,e+.08,'Pietra serena')
                    quad(f,u,y-.022,z,.22,e,caso.choice(('smoke','cool','honey')))
        f.block(0,y-.02,1.16,span+.04,.06,.05,'Pietra serena')
    for u in (-.6,0.,.6):
        arch(q,u,-l/2-.02,.16,.48,.62,.24,'smoke',6)
    for k,f,span,y in lati(q,1.7,1.4):
        for u in (-.42,0.,.42):
            quad(f,u,y-.012,h+.78,.24,.34,'smoke')
    q.block(0,-l/2-1.1,-.42,w+2.4,2.2,1.,'Alberese mura')            # the terrace
    q.block(0,-l/2-.5,.0,w+2.2,.9,.24,'Prato inglese')
    for i in range(8):
        for e in (-.75,.75):
            v = -l/2-2.7-.86*i
            spiga(q,e,v,terra(e,v),2.-.05*i)
    for u,v,o in ((-3.5,-.6,2.5),(-3.7,.5,2.2),(3.5,-.7,2.6),(3.8,.4,2.3),(-3.1,1.9,2.4),(3.2,1.9,2.2),(-4.3,1.3,2.),(4.5,1.4,2.1)):
        spiga(q,u,v,terra(u,v),o+.4)
    return b


def spiga(q, u, v, z, h):
    """A cypress in the distance."""
    lathe(q,u,v,[(z,.05*h),(z+.12*h,.1*h),(z+.42*h,.115*h),(z+.78*h,.06*h),(z+h,.006)],caso.choice(('3c5534','46613a')),6)


VILLA = 10.4, 95.5, .3, .86*town.size(95.5)
in_piano(villa(*VILLA),*VILLA,name='Villa al piede della Calvana',haze=.27,flood=.3)
for u,top,h in ((-20.8,.4395,2.4),(17.6,.4405,2.8),(19.2,.44,2.4)):
    town.put(bd.skyscraper(h,1.9,.9,style='slab',pitch=.24,storey=.26,podium=False),*luogo(u,top),.4)
town.avenue([(11.7,24.8),(15.8,34.),(20.,50.),(23.,80.)],1.1)
town.avenue([(-24.,18.),(-15.6,33.),(-12.4,52.),(-9.6,86.)],1.1)


def asciutto(x, d):
    """True where the town may stand: off the river, round Santa Maria delle Carceri and the Mercatale."""
    if d < 61. and abs(x-fiume(d)) < mezzo(d)+1.15*town.size(d)+.25:
        return False
    return hypot((x-CARCERI[0]+.6)/6.4,(d-CARCERI[1]+1.6)/6.) > 1. and hypot((x-MERCATALE[0])/2.15,(d-MERCATALE[1])/4.) > 1.


def quartiere(x, d):
    r = town.rng.random()
    if d < 40 and x < fiume(d):
        return 'old' if r < .56 else 'quarter' if r < .95 else 'park'
    if x > fiume(d) and d > 52 and x > 17:
        return 'villas' if r < .5 else 'copse' if r < .8 else 'park'
    if d < 66:
        return 'quarter' if r < .4 else 'old' if r < .55 else 'industry' if r < .78 else 'park' if r < .88 else 'villas'
    return 'industry' if r < .34 else 'villas' if r < .62 else 'estate' if r < .74 else 'park' if r < .9 else 'copse'


town.fill(quartiere,walls=('f4e4c6','edcf98','f3e0b2','ecd0ba','f4ecdc','e2d8c8','d9dcc4'),
          roofs=('c0946f','ab8063','cda37c','9c7458'),roof=('gable','hip','gable','flat'),old=('gable','gable','gabled'),rise=.18,
          lamps=0,glow=1.1,lit=.32,cypress=.14,pines=.1,slabs=(4,5,6),where=asciutto,fit=True,
          trees=('4f6d3a','66843f','3f5b35','7b9448'),lawn='86a058',paving='b3a899')
town.stats()


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Monteferrato, Calvana e Appennino')
bd.air(day='a3c0de',evening='b4a5c4')
bd.mountains('Appennino',[(-34,1.5),(-24,1.75),(-15,1.5),(-8,1.2),(-3,1.25),(0,1.5),(2.2,1.75),(4.4,1.5),(7,1.7),(12,1.5),(34,1.2)],
             214.,.4165,haze=.6,sky=.16,rugged=.45,treeline=.7,seed=8,detail=.6)
bd.hills('Monte Javello',[(-34,2.1),(-29,2.6),(-25,2.2),(-21.4,2.75),(-18.4,2.35),(-15.6,2.5),(-12.4,1.9),(-9.,1.55),(-6.6,1.5),(-4.6,1.2),(-2.,.95),(.4,.5),(3.,.15),(5.,-.4),(34,-1.)],
         176.,.4185,haze=.46,seed=5,rugged=.36,detail=.6,lights=24)
bd.mountains('Calvana',[(-34,-1.4),(-1.5,-1.),(1.,-.2),(3.2,.45),(5.4,.95),(7.6,1.4),(9.6,1.95),(12.,2.6),(14.6,3.1),(17.,3.05),(19.6,3.35),(22.4,3.7),(26,3.6),(34,3.2)],
             150.,.4205,haze=.23,sky=.1,rugged=.42,treeline=.6,rock=('b3ae84','98a06a'),cover=('4a6044','6b7b4c'),seed=11,detail=.75,lights=(40,4.,30.))
bd.mountains('Monteferrato',[(-34,.1),(-19.,.2),(-16.2,.7),(-14.6,1.7),(-13.4,2.05),(-12.3,1.75),(-11.5,1.3),(-10.5,2.),(-9.5,2.3),(-8.5,1.9),(-7.7,1.1),(-6.9,1.2),(-6.2,1.05),(-5.3,.5),(-4.,.1),(34,-.4)],
             122.,.4235,haze=.1,rugged=.3,treeline=.5,rock=('857564','5d6249'),cover=('3c4c34','57633f'),seed=3,detail=.75)


# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Alberi e giardini')
r = Random(1545)
prati = city_parts()                                                # lawns in yards
verdi = []                                                          # x, d, height, kind and the ground below


def pianta_albero(x, d, h, kind, z=0., room=.8):
    k = grande(d)
    if abs(x) < lens.reach(d)+1. and d > -45.5 and plots.fits(x,d,room*k,room*k):
        plots.reserve(x,d,room*k*.9,room*k*.9)
        verdi.append((x,d,k*h,kind,z))
        return True


p = city_parts()
for i,c in enumerate(corti):
    mx, md = (sum(q[k] for q in c)/4 for k in (0,1))
    prati.face([(x,d,.03) for x,d in c],'Orto' if i%3 else 'Prato inglese')
    for _ in range(16):
        s, t = r.random(), r.random()
        x, d = ((1-t)*((1-s)*c[0][j]+s*c[1][j])+t*((1-s)*c[3][j]+s*c[2][j]) for j in (0,1))
        pianta_albero(x,d,r.uniform(1.2,1.75),r.choice(('albero','albero','magnolia','cipresso','pino')),room=1.)
# Viale Piave and the castle's lawn.
for s in (-1,1):
    line = parallela(PIAVE,s*1.62)
    for i in range(7):
        t = (i+.4)/7
        x, d = (line[0][j]+(line[1][j]-line[0][j])*t for j in (0,1))
        verdi.append((x,d,1.5*r.uniform(.94,1.08),'tiglio',.05))
for s,t,h,kind in ((-6.7,-6.42,1.38,'pino'),(-6.3,-2.2,1.2,'albero'),(-6.7,1.4,1.7,'pino'),(-6.4,4.6,1.4,'albero'),(-5.2,-6.5,1.15,'albero'),
                   (5.9,-6.6,1.2,'albero'),(6.6,3.8,1.5,'pino'),(6.5,6.2,1.3,'albero'),(3.6,6.8,1.5,'cipresso'),(6.8,1.4,1.2,'albero'),
                   (-2.6,-6.7,.8,'albero'),(2.4,-6.8,.8,'albero')):
    x, d = pianta(s,t)
    verdi.append((x,d,h,kind,.03))
# Lawns and limes along the walls, the garden on the bastion.
for o,step,h,kinds in ((1.7,2.5,1.75,('tiglio','tiglio','albero','pino')),(3.5,3.1,1.8,('pino','albero','tiglio')),(6.3,2.1,1.7,('tiglio',)),(10.05,2.2,1.7,('tiglio',)),
                       (12.4,2.6,1.7,('albero','cipresso','pino')),(-1.5,2.7,1.3,('albero','cipresso'))):
    line = parallela(MURA,o)
    for a,b in zip(line,line[1:]):
        n = max(1,int(hypot(b[0]-a[0],b[1]-a[1])/step))
        for i in range(n):
            t = (i+.5)/n
            x, d = a[0]+(b[0]-a[0])*t+r.uniform(-.2,.2), a[1]+(b[1]-a[1])*t+r.uniform(-.2,.2)
            k = grande(d)
            if abs(x) > lens.reach(d)+1. or d < -49.:
                continue
            if o in (6.3,10.05) or plots.fits(x,d,.7*k,.7*k):
                verdi.append((x,d,k*h*r.uniform(.9,1.08),r.choice(kinds),.03))
for u,v,h,kind in ((-2.4,.2,1.2,'pino'),(-.9,-1.3,1.1,'albero'),(1.6,-1.2,1.2,'albero'),(2.8,.3,1.3,'pino'),(.3,.4,1.1,'cipresso'),(.8,.4,1.2,'cipresso')):
    verdi.append((cx+u,cd+v,h*grande(cd),kind,1.95))
# The river banks, the Mercatale, the square of the Carceri and San Francesco.
for i in range(26):
    d = -26.+1.75*i
    for side,o in ((-1,1.75),(1,1.7)):
        x = riva(d,side,o)
        if abs(x) < lens.reach(d) and not (-13.6 < d < -10.) and not 21.8 < d < 25.4 and (side > 0 or d < 0. or i%2):
            verdi.append((x+r.uniform(-.1,.1),d,r.uniform(1.05,1.45)*grande(d),r.choice(('pioppo','albero','tiglio')) if side > 0 else 'albero',suolo(d)))
for i in range(13):
    a = 2*pi*i/13
    x, d = MERCATALE[0]+1.15*cos(a), MERCATALE[1]+2.7*sin(a)
    verdi.append((x,d,1.02,'tiglio',suolo(d)))
for x,d,h,kind in ((-9.3,17.6,1.2,'albero'),(-9.6,20.6,1.2,'pino'),(-8.7,23.4,1.2,'albero'),(-7.6,15.2,1.1,'albero'),(1.3,17.4,1.,'albero'),(1.9,20.2,1.,'albero'),
                   (-20.6,4.2,1.3,'albero'),(-18.9,4.6,1.3,'cipresso'),(-9.5,11.4,1.3,'pino'),(-7.13,9.58,1.14,'albero')):
    verdi.append((x,d,h,kind,suolo(d)))
for x,d,h,kind in ((-17.6,-42.6,1.7,'albero'),(-14.9,-43.9,1.5,'pino'),(-9.,-44.2,1.7,'albero'),(-6.4,-42.4,1.8,'pino'),(-4.2,-44.3,1.6,'albero'),(-1.6,-43.,1.6,'magnolia'),
                   (.9,-44.6,1.7,'albero'),(3.6,-42.8,1.8,'pino'),(5.6,-44.,1.6,'albero'),(8.3,-43.4,1.5,'magnolia'),(11.4,-42.9,1.7,'albero'),(13.4,-41.,1.6,'pino'),
                   (16.6,-39.8,1.6,'albero'),(19.,-38.6,1.7,'cipresso'),(20.4,-36.6,1.7,'albero'),(-20.6,-41.,1.6,'cipresso'),(-22.4,-38.8,1.7,'albero')):
    pianta_albero(x,d,h,kind,.02,1.2)
for i in range(120):
    x, d = r.uniform(-26.,26.), r.uniform(-48.,14.)
    if x > fiume(d)+3.5 or x < -20. or d < -36.:
        pianta_albero(x,d,r.uniform(1.3,1.8),r.choice(('albero','albero','pino','cipresso','tiglio')),room=1.3)
for i in range(70):
    x, d = r.uniform(-20.,13.), r.uniform(-28.,3.)
    pianta_albero(x,d,r.uniform(1.,1.4),r.choice(('albero','albero','cipresso','magnolia')),room=1.15)


crowns = Batch([foliage('Foglia '+h,h) for h in
                ('2f4d2d','426634','5a823d','789a43','99ae4e','26392d','35522f','466a38','25472f','315c3b','4c7c4b','6d9556')])
twigs, bosco = city_parts(), Random(45)
tiglio, scuro, magnolia, pioppo, pinastro = (0,1,2,3,4), (5,6,7,6), (8,9,1,9), (1,2,3,11,4), (6,7,2,7,3)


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


def albero(x, d, z, h, spread=1., shade=tiglio, sprigs=20, n=10, leaf=.8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def cipresso(x, d, z, h, n=24):
    """A dense spindle of upright sprays round a dark core."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.2*h),.022*h,'Bark',n=4)
    rows = [[xyz(x+.95*r*h*cos(k*pi/3),d+.95*r*h*sin(k*pi/3),z+t*h) for k in range(6)] for t,r in ((.05,.03),(.18,.062),(.45,.068),(.75,.044),(.97,.004))]
    for a,b in zip(rows,rows[1:]):
        for k in range(6):
            crowns.face([a[k],a[(k+1)%6],b[(k+1)%6],b[k]],5+k%2)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*.066*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.88*t)),h*.05*(1.2-.7*t),h*.1,scuro,7)
    span.finish()


def pino(x, d, z, h, sprigs=17):
    """An umbrella pine: a bare, slightly leaning trunk under a flat crown."""
    span = TreeSpan(x,d,z,crowns,twigs)
    lean = bosco.uniform(-.06,.06)*h
    fork = x+lean, d, z+.6*h
    twigs.tube((x,d,z-.1),fork,.026*h,'Bark',.018*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = .34*h*sqrt(t)
        c = fork[0]+w*cos(a), d+w*sin(a), z+h*(.9-.13*t)
        if j%2:
            twigs.tube(fork,(c[0],c[1],c[2]-.05*h),.012*h,'Bark',.005*h,3)
        ciuffo(xyz(*c),.155*h,.085*h,pinastro,10,.8)
    span.finish()


def raccogli():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


verdi.sort(key=lambda q: q[1])
for i,(x,d,h,kind,z) in enumerate(verdi):
    close = (24,12,.74) if d < -16. else (19,10,.8) if d < 15. else (13,9,.9)
    if kind == 'cipresso':
        cipresso(x,d,z,h*1.25,24 if d < 15. else 15)
    elif kind == 'pino':
        pino(x,d,z,h*1.15,18 if d < 15. else 12)
    elif kind == 'pioppo':
        albero(x,d,z,h*1.35,.62,pioppo,*close)
    elif kind == 'magnolia':
        albero(x,d,z,h*.9,.8,magnolia,*close)
    else:
        albero(x,d,z,h,1. if kind == 'tiglio' else r.uniform(.94,1.12),tiglio,*close)
    if i%24 == 23:
        raccogli()
raccogli()
print('TREES',len(verdi),flush=True)

# Ivy on the city wall, geraniums on the balconies.
siepi = Batch([foliage('Edera '+h,h) for h in ('33542d','4d7536','6c913f','3d6231')])
for i in range(46):
    t = r.random()
    line = parallela(MURA,.27)
    j = r.choice((0,0,1,1,1,2,2,3))
    a, b = line[j], line[j+1]
    x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
    if abs(x) > lens.reach(d) or hypot(x-cx,d-cd) < 4.6 or x > 11.8:
        continue
    k, l = grande(d), hypot(b[0]-a[0],b[1]-a[1])
    along = (b[0]-a[0])/l, (b[1]-a[1])/l
    wide = r.uniform(.5,1.3)*k
    for _ in range(70):
        s, w = r.gauss(0.,.45)*wide, 1.3*k*(1-r.random()**1.6*.95)
        c = xyz(x+along[0]*s+.03*along[1],d+along[1]*s-.03*along[0],w)
        e, o = xyz(along[0],along[1],0)*.08*k, xyz(along[1],-along[0],0)*.05*k
        siepi.face([c-e,c-up*.09*k+o,c+e,c+up*.06*k+o*.6],r.randrange(4))
for x,d,w,l,turn in ((-19.6,-36.8,5.4,2.4,-.47),(-12.4,-41.,4.8,2.3,-.42),(8.8,-39.4,4.8,2.3,.32),(15.2,-35.,4.8,2.3,.7),(-26.8,-31.8,5.,2.4,-.47)):
    # Hedged front gardens before the flats, with a gap at the doors.
    q = Plot(None,x,d,0.,turn,grande(d))
    m = max(3,round(w/.58))
    doors = [(i+.5-m/2)*w*.95/m for i in range(2,m,5)]
    ends = [-w/2-.2]+[u+o for u in doors for o in (-.26,.26)]+[w/2+.2]
    y = -l/2-1.02
    for a,b in [((ends[i],y),(ends[i+1],y)) for i in range(0,len(ends),2)]+[((s*(w/2+.27),y),(s*(w/2+.27),-l/2-.1)) for s in (-1,1)]:
        # A dark core first, so that no lawn shows through.
        long, along = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
        g = Plot(q,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,along)
        for o,h in ((-.07,.26),(.07,.26)):
            siepi.face([xyz(*g.point(e,o,z)) for e,z in ((-long/2,.0),(long/2,.0),(long/2,h),(-long/2,h))],0)
        siepi.face([xyz(*g.point(e,o,.26)) for e,o in ((-long/2,-.07),(long/2,-.07),(long/2,.07),(-long/2,.07))],3)
        n = round(long*120)
        for i in range(n):
            t, side = r.random(), r.choice((-1,1))
            u, v = a[0]+(b[0]-a[0])*t+r.uniform(-.07,.07), a[1]+(b[1]-a[1])*t+r.uniform(-.07,.07)
            c = xyz(*q.point(u,v,r.uniform(.03,.3)))
            e = xyz(cos(6.3*t*n),sin(6.3*t*n),0)*.075
            siepi.face([c-e,c-up*.05+e.cross(up)*.5,c+e,c+up*.07],r.randrange(4))
siepi.flush('Clipped hedges')
fiori = Batch([foliage('Geranio '+h,h) for h in ('3f6a35','5a8544','c8402f','e0604a','d9477a')])
for f,u,y,z,w in fioriere:
    a, b = xyz(*f.point(u-w/2,y,z)), xyz(*f.point(u+w/2,y,z))
    for j in range(14):
        c = a.lerp(b,(j+.5)/14)+up*.03*bosco.uniform(-1.,1.4)
        q = 2.4*j
        o, e = xyz(cos(q),sin(q),0)*.045, up*.05
        s = xyz(-sin(q),cos(q),0)*.02
        fiori.face([c,c+o-s+e*.4,c+o*1.5+e*.2,c+o+s+e*.4],j%2)
        if j%2:
            c = c+up*.045+o*.5
            fiori.face([c-s,c-o*.4+e*.5,c+s,c+o*.4+e*.3],2+(j//2)%2 if j%5 else 4)
fiori.flush('Terrace flowers')
prati.draw('Field • giardini',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Traffico e passanti')


def ombrellone(p, x, d, r, tela, h=.52, turn=0., z=0.):
    """A square parasol with a valance."""
    q = Plot(p,x,d,z,turn)
    q.vertical(0,0,0.,h+.2,.014,'Legno',n=5)
    ring = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        q.face([(a,b,h),(c,e,h),(0.,0.,h+.24)],tela)
        q.face([(a,b,h-.06),(c,e,h-.06),(c,e,h),(a,b,h)],tela)
        q.face([(c,e,h),(a,b,h),(0.,0.,h+.22)],'Tela')


def auto(p, x, d, turn, k, tone, z=.035):
    """A small car, nose along u."""
    q = Plot(p,x,d,z,turn,k)
    for sections,m in ((((0,.235,.09,.05),(0,.25,.098,.1),(-.01,.235,.096,.145)),tone),(((-.02,.17,.09,.143),(-.035,.11,.076,.215)),'cool'),
                       (((-.035,.112,.078,.212),(-.036,.1,.07,.226)),tone)):
        rings(q,[[(c+a*w,b*e,z) for a,b in ((-1,-.75),(-.93,-1),(.93,-1),(1,-.75),(1,.75),(.93,1),(-.93,1),(-1,.75))] for c,w,e,z in sections],m)
    for s in (-1,1):
        for v in (-1,1):
            q.tube((s*.15,v*.075,.04),(s*.15,v*.102,.04),.04,'iron',n=7)


def autobus(p, x, d, turn, k):
    """A town bus in the blue and white of the region."""
    q = Plot(p,x,d,.035,turn,k)
    q.block(0,0,.2,1.3,.3,.26,'Tela')
    q.block(0,0,.1,1.31,.305,.09,'2f6fa8')
    q.block(0,0,.235,1.31,.306,.11,'cool')
    q.block(0,0,.345,1.1,.24,.03,'Pietra chiara')
    for s in (-.42,.4):
        for v in (-.14,.14):
            q.tube((s,v,.05),(s,v*1.1,.05),.05,'iron',n=8)


def lungo(line, t, o):
    """A point t of the way along a line of two points, o metres to its right, and the bearing there."""
    (a,b), (c,e) = line
    l = hypot(c-a,e-b)
    return a+(c-a)*t+o*(e-b)/l, b+(e-b)*t-o*(c-a)/l, atan2(e-b,c-a)


paint = ('b8473d','e9dcc4','35506e','d9d9d6','6f8f8a','f2efe8','4a4f57','8b9590','c9a24f')
p = city_parts()
outer = parallela(MURA,8.2)
for j in range(4):
    line = outer[j],outer[j+1]
    n = max(1,int(hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])/3.4))
    for i in range(n):
        for o in (.72,-.72):
            if r.random() < .55:
                x, d, a = lungo(line,(i+r.random())/n,o)
                if abs(x) < lens.reach(d) and d > -48.:
                    auto(p,x,d,a if o > 0 else a+pi,1.1*grande(d),r.choice(paint))
for t,o in ((.2,.5),(.5,.5),(.78,.5),(.34,-.5),(.66,-.5)):
    x, d, a = lungo(PIAVE,t,o)
    auto(p,x,d,a if o > 0 else a+pi,1.05,r.choice(paint))
for i in range(9):
    for o in (1.14,-1.14):
        if r.random() < .6:
            x, d, a = lungo(PIAVE,(i+.7)/10,o)
            auto(p,x,d,a,1.,r.choice(paint))
for j in range(len(LUNGARNO)-1):
    for t,o in ((.3,.42),(.75,-.42)):
        if r.random() < .6:
            x, d, a = lungo((LUNGARNO[j],LUNGARNO[j+1]),t,o)
            auto(p,x,d,a if o > 0 else a+pi,1.05,r.choice(paint))
for a in (.5,1.7,3.,4.2,5.5):
    auto(p,SAN_MARCO[0]+3.3*cos(a),SAN_MARCO[1]+3.3*sin(a),a+pi/2,1.05,r.choice(paint))
for u in (-1.6,.2,1.7):
    x, d, _ = vittoria.point(u,-.42 if u < 1 else .42)
    auto(p,x,d,vittoria.turn,1.05,r.choice(paint),.19)
for u in (-1.2,.9):
    x, d, _ = mercatale.point(u,.24 if u > 0 else -.24)
    auto(p,x,d,mercatale.turn,.9,r.choice(paint),suolo(23.6)+.24)
x, d, a = lungo((outer[2],outer[3]),.36,.72)
autobus(p,x,d,a,1.2*grande(d))
x, d, a = lungo((outer[1],outer[2]),.3,-.72)
autobus(p,x,d,a+pi,1.2*grande(d))
p.draw('Automobili',0,0,0)

panni = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
gente = Random(59)
folk = []
for _ in range(16):                                                  # on the wall walk and in the court
    k, u = gente.randrange(4), gente.uniform(-3.,3.)
    folk.append((*Plot(rocca,0,0,0,k*pi/2).point(u,-LATO+.45)[:2],CAMMINO,gente.choice((1,1,2))))
for _ in range(14):
    folk.append((*rocca.point(gente.uniform(-3.2,2.4),gente.uniform(.2,3.2))[:2],.05,gente.choice((1,2,2,3))))
for _ in range(26):
    a = gente.uniform(0,2*pi)
    folk.append((*rocca.point(6.3*cos(a)*1.12,6.3*sin(a)*1.12)[:2],.05,gente.choice((1,2,2,3))))
strollers('Gente • castello',61,folk,panni,.27)
folk = []
for _ in range(34):
    a, k = gente.uniform(0,2*pi), gente.uniform(.62,.98)
    x, d = CARCERI[0]-.6+6.*k*cos(a), CARCERI[1]-1.6+5.6*k*sin(a)
    folk.append((x,d,suolo(d)+(.02 if d < 19 else -.05),gente.choice((1,2,2,3))))
strollers('Gente • piazza delle Carceri',62,folk,panni,.26)
for j,(a,b) in enumerate(((-16.,2.),(-30.,-16.),(-44.,-30.))):
    folk = []
    for _ in range(500):
        x, d = gente.uniform(-22.,17.), gente.uniform(a,b)
        if len(folk) < 36 and abs(x) < lens.reach(d) and plots.fits(x,d,.5,.5) and x < fiume(d)-3.:
            folk.append((x,d,.0,gente.choice((1,2,2,3))))
    for _ in range(12):
        x, d, _ = lungo(PIAVE,gente.random(),gente.choice((-1.75,1.75)))
        if a < d < b:
            folk.append((x,d,.05,gente.choice((1,2))))
    strollers(f'Gente • strade {j}',70+j,folk,panni,.28*grande((a+b)/2))
p = city_parts()
for x,d in ((-8.9,14.6),(-8.,16.4),(-9.7,16.2),(-7.,13.4),(-8.6,12.8),(-9.8,18.6)):
    ombrellone(p,x,d,.42,r.choice(('Tela','Tela ocra','Tela')),turn=r.uniform(0,1),z=suolo(d))
for i in range(7):
    s, t = -3.4+1.3*i, -8.35
    x, d = pianta(s,t)
    ombrellone(p,x,d,.36,('Tela','Tela ocra','Tela verde')[i%3],turn=CASTELLO[2])
p.draw('Ombrelloni',0,0,0)


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Luci')
lumi = []


def lampione(p, x, d, k=1., watts=0., heads=1, turn=0., z=0.):
    """A cast-iron post with one or two globes."""
    q = Plot(p,x,d,z,turn,k)
    q.vertical(0,0,0.,.1,.045,'Ferro',.03,n=7)
    q.vertical(0,0,.1,.86,.018,'Ferro',.013,n=6)
    for s in ((0,) if heads == 1 else (-1,1)):
        if s:
            q.tube((0,0,.78),(s*.17,0,.86),.012,'Ferro',n=4)
        lathe(q,s*.17,0,[(.86,.02),(.89,.05),(.94,.062),(.99,.05),(1.02,.02)],'Globo',8)
    if watts:
        # The light must be larger than the globe around it, or none gets out.
        lumi.append(((x,d,z+.94*k),watts*k*k,.1*k))


p = city_parts()
for i in range(8):
    for o in (1.42,-1.42):
        x, d, a = lungo(PIAVE,(i+.1)/8,o)
        lampione(p,x,d,1.05,30. if (i+(o > 0))%2 else 0.,2,a+pi/2,.05)
for i in range(10):
    a = 2*pi*i/10
    lampione(p,SAN_MARCO[0]+4.4*cos(a),SAN_MARCO[1]+4.4*sin(a),1.05,30. if i%3 == 0 else 0.,2,a)
for i in range(16):
    u, v = smusso(7.45,2.9,3)[i]
    x, d, _ = rocca.point(u,v)
    lampione(p,x,d,.95,24. if i%3 == 0 else 0.)
for i in range(9):
    a = 2*pi*i/9
    x, d = CARCERI[0]-.6+5.8*cos(a), CARCERI[1]-1.6+5.4*sin(a)
    lampione(p,x,d,.9,20. if i in (4,5,6,7,8) else 0.,z=suolo(d))
line = parallela(MURA,5.75)
for j in range(4):
    n = max(1,int(hypot(line[j+1][0]-line[j][0],line[j+1][1]-line[j][1])/3.6))
    for i in range(n):
        x, d, a = lungo((line[j],line[j+1]),(i+.5)/n,0.)
        if abs(x) < lens.reach(d) and d > -46.:
            lampione(p,x,d,1.15*grande(d),34. if i%2 else 0.,2,a+pi/2)
for s in range(-22,20,3):
    for t in (-8.4,-15.6,-22.2):
        x, d = pianta(s,t)
        if abs(x) < lens.reach(d) and plots.fits(x,d,.3,.3):
            lampione(p,x,d,1.05*grande(d),42.)
for d in (-6.,-1.,4.,9.):
    lampione(p,riva(d,1,1.9),d,1.05,26.)
for q,l,z in ((mercatale,1.7,suolo(23.6)+.2),(vittoria,2.3,.15)):
    for u in (-1.4,1.4):
        for v in (-l/2+.12,l/2-.12):
            x, d, _ = q.point(u,v)
            lampione(p,x,d,.95,16. if u*v > 0 else 0.,z=z)
p.draw('Lampioni',0,0,0)
for at,watts,size in lumi:
    lamp('Prato • lampione',xyz(*at),watts,size,'ffc47c')


def illumina(name, q, spots, tint='ffd9a8', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • proiettore',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


illumina('Castello',rocca,[((-3.,-8.2,.2),(-2.4,-4.7,1.7),70.),((2.4,-8.2,.2),(2.6,-4.7,1.7),70.),((8.2,-2.6,.2),(4.7,-2.4,1.7),60.),
                           ((8.2,2.6,.2),(4.7,2.4,1.7),60.),((0.,.2,.3),(0.,4.2,1.6),40.),((-.2,0.,.3),(-4.2,0.,1.6),40.)])
illumina('Santa Maria delle Carceri',chiesa,[((-1.4,-5.4,.2),(0.,-2.5,1.8),44.),((5.4,-.8,.2),(2.5,0.,1.8),40.),((-2.,-1.9,3.4),(-.6,-.6,4.4),16.),((2.,-1.9,3.4),(.7,-.6,4.4),16.)])
lamp('Forma squadrata • proiettore',xyz(SAN_MARCO[0]-1.5,SAN_MARCO[1]-2.1,.25),36.,.3,'ffe2bd',xyz(*SAN_MARCO,1.1))
print('LUMI',len(lumi),flush=True)
