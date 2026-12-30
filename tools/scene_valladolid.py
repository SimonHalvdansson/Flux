"""Valladolid. The red Plaza Mayor and its town hall over Calle Santiago, below the Torozos tablelands."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 20., 234., 6.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, foliage

plots = Plots()
paint = Random(1595)

for name,tone,shade in (
        ('Almagre','8f2f2c','6d2120'), ('Almagre claro','9f3b34','7b2a27'), ('Almagre oscuro','7d282a','5e1c1f'),
        ('Ocre','e8bd78','c8944f'), ('Crema','f1e0be','d4bb90'), ('Salmón','e3ab8a','c58667'), ('Arena','dcc8a5','bba37c'),
        ('Blanco roto','f4ebdb','d8cab2'), ('Gris perla','d6cdc0','b1a698'), ('Teja rosa','d99a80','b8765e'),
        ('Recercado','f3e9d8','d9cbb3'), ('Granito','c6beb4','9f968b'), ('Granito rosa','bba497','a08a7e'),
        ('Losa','b09c90','988478'), ('Losa clara','d6c8ba','bbad9e'), ('Losa roja','a37b6d','886254'),
        ('Zaguán','cbb79b','a5907a'), ('Plomo','8b8d8f','6c6e72'), ('Adoquín','988c82','7a6f67'), ('Césped','8a9a52','637339'), ('Albero','dcc096','bd9d70')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Piedra','ebdec4','cbb892'), ('Piedra clara','f8eed9','ddceb0'), ('Caliza','e2d1ae','bfa87f'),
                        ('Piedra dorada','dfba82','b98f57'), ('Sillería','d2c3a8','a99878')):
    surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.015))
for name,tone,shade in (('Ladrillo','b8694c','8f4a35'), ('Ladrillo prensado','d09a78','b07a58')):
    city_bond(surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013)))
for name,tone,shade in (('Teja','ad6a43','7f4a32'), ('Teja vieja','946648','694835'), ('Teja clara','bd8356','936140'),
                        ('Teja parda','7f5a44','5a4032'), ('Pizarra','5d6066','404349')):
    # The courses are spaced by height, and the tiled roofs here are nearly flat.
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115 if name == 'Pizarra' else .046)
surface('Bronce','5b5f4c',.42,.5,('33362b',(3.,3.,2.),.012))
surface('Dorado','edbd5a',.3,.65)
surface('Hierro','2c2f33',.45,.35)
surface('Madera','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Lona','fbf1dc',.7)
surface('Lona roja','ae3a30',.7)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Esfera','fff6e2',.35,glow=1.2)
tejas = ('Teja','Teja vieja','Teja clara','Teja parda','Teja')
revocos = ('Crema','Ocre','Salmón','Blanco roto','Arena','Gris perla','Crema','Teja rosa','Ladrillo')
rojos = ('Almagre','Almagre claro','Almagre oscuro','Almagre')
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


# The square looks a little to the left. Its local origin is the foot of the town hall's front.
axis = -.17
square = Plot(None,-.8,4.,0.,axis)
west, east, south = -9.6, 14.2, -25.5


def at(u, v):
    return square.point(u,v)[:2]


def lane(d):
    """Middle of Calle Santiago, which points at the clock tower."""
    return -.6+.102*(d-5.)


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def vano(f, u, y, z, w, h, trim='Recercado', detail=1, glass=None):
    """A window in the wall v = y."""
    quad(f,u,y-.012,z-.035,w+.08,h+.075,trim)
    quad(f,u,y-.022,z,w,h,glass or paint.choice(panes))
    if detail > 1:
        f.block(u,y-.04,z-.05,w+.15,.08,.04,trim)
        f.block(u,y-.04,z+h+.06,w+.13,.08,.05,trim)
        f.block(u,y-.028,z+h/2,.024,.014,h,trim)
        f.block(u,y-.028,z+.66*h,w,.014,.024,trim)


def balcon(f, u, y, z, w, h=.3, out=.17):
    """A slab with an iron railing."""
    f.block(u,y-out/2,z-.02,w,out,.04,'Recercado')
    f.block(u,y-out+.012,z+h,w,.022,.022,'Hierro')
    n = max(4,round(w/.085))
    for i in range(n+1):
        quad(f,u+w*(i/n-.5),y-out+.012,z,.014,h,'Hierro')
    for s in (-1,1):
        f.block(u+s*w/2,y-out/2,z+h,.02,out,.022,'Hierro')
        for t in (.3,.7):
            f.block(u+s*w/2,y-t*out,z+h/2,.012,.012,h,'Hierro')


def mirador(f, u, y, z, w, h, n=3, out=.26):
    """A white glazed bay in front of the wall v = y."""
    f.block(u,y-out/2,z+h/2,w,out,h,'Blanco roto')
    for i in range(n):
        quad(f,u+((i+.5)/n-.5)*.94*w,y-out-.012,z+.3*h,.76*w/n,.6*h,paint.choice(('cool','smoke','curtain','honey')))
    for s in (-1,1):
        x = u+s*(w/2+.012)
        f.face([(x,y-out/2-s*.32*out,z+.3*h),(x,y-out/2+s*.32*out,z+.3*h),(x,y-out/2+s*.32*out,z+.9*h),(x,y-out/2-s*.32*out,z+.9*h)],'smoke')
    f.block(u,y-out/2-.02,z+h+.02,w+.08,out+.08,.05,'Recercado')
    f.block(u,y-out/2-.01,z-.02,w+.05,out+.04,.05,'Recercado')


def cubierta(q, w, l, h, rise, m, wall, over=.13, verge=.04, trim='Recercado', v0=0.):
    """A low gabled roof with its ridge along u. h is the wall plate, v0 the middle of the house."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,v0-s*B,e),(s*A,v0-s*B,e),(s*A,v0,top),(-s*A,v0,top)],m)
        q.face([(-s*A,v0-s*B,e-.06),(s*A,v0-s*B,e-.06),(s*A,v0-s*B,e),(-s*A,v0-s*B,e)],trim)
        q.face([(s*a,v0-s*b,h),(s*a,v0+s*b,h),(s*a,v0,top)],wall)
        for t in (-1,1):
            v = [(s*A,v0-t*s*B,e-.06),(s*A,v0,top-.06),(s*A,v0,top),(s*A,v0-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def chimenea(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('Blanco roto','Ladrillo','Crema','Ladrillo')))
    q.block(u,v,z1,w*1.3,w*1.6,.05,'Granito')
    for s in (-1,1):
        q.block(u,v+s*.06,z1+.07,.07,.07,.1,'Teja')


def sombrilla(p, x, d, z=.02, m='Lona', k=.56):
    p.vertical(x,d,z,z+.92,.018,'Hierro',n=4)
    lathe(p,x,d,[(z+.72,k),(z+.77,k),(z+.96,.03)],m,8,pi/8,caps=False)


def mesa(p, x, d, a, z=.02):
    q = Plot(p,x,d,z,a)
    q.vertical(0,0,0,.17,.02,'Hierro',n=4)
    q.vertical(0,0,.16,.18,.13,'Recercado',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Madera')
        q.block(s*.29,0,.17,.02,.12,.14,'Madera')


def soportal(p, x, d, turn, w, r):
    """A red house of the square on granite pillars, with a plastered back. The front runs along v = 0."""
    q, l, z1, h = Plot(p,x,d,0.,turn), 3.2, 1.42, 4.3+r.choice((-.1,0.,0.,.1))
    tone, back, cut, w = r.choice(rojos), r.choice(('Crema','Ocre','Salmón','Arena','Crema')), 2.1, w-.02
    q.block(0,cut/2,(z1+h)/2,w,cut,h-z1,tone)
    q.block(0,(cut+.95)/2,z1/2,w,cut-.95,z1,'Zaguán')
    q.block(0,(cut+l)/2,h/2,w,l-cut,h,back)
    n = max(2,round(w/.9))
    t, s = w/n, (h-z1)/3
    q.block(0,.13,z1-.03,w,.32,.2,'Granito')
    for i in range(n+1):
        u = min(w/2-.13,max(.13-w/2,(i-n/2)*t))
        q.block(u,.13,z1/2-.06,.22,.22,z1-.12,'Granito')
        q.block(u,.13,z1-.18,.32,.32,.1,'Granito')
    bay = r.choice((None,None,(n-1)/2 if n%2 else 0,n-1))
    for i in range(n):
        u = (i-(n-1)/2)*t
        quad(q,u,.93,.04,.8*t,1.14,'Hierro')
        glass = r.choice(('cool','smoke','cool','honey'))
        for k in (-1,0,1):
            quad(q,u+.24*t*k,.92,.08,.21*t,.74,glass if k else r.choice(('cool','honey')))
        quad(q,u,.92,.87,.7*t,.22,r.choice(('amber','honey','Recercado')))
        if i == bay:
            mirador(q,u,0.,z1+.1+s,.66*t,1.86*s,3)
        for j in range(3):
            if i != bay or j == 0:
                vano(q,u,0.,z1+.13+j*s,.4*t,.66*s,detail=2)
                balcon(q,u,0.,z1+.12+j*s,.72*t,.24,.16 if j else .2)
    rear = Plot(q,0,l,0,pi)
    if -cos(turn) > .06:
        for j in range(4):
            glazed = r.random() < .4
            for i in range(n):
                u, z = (i-(n-1)/2)*t, .16+j*h/4
                if glazed and j:
                    mirador(rear,u,0.,z-.06,.89*t,.78*h/4,2,.2)
                else:
                    vano(rear,u,0.,z,.38*t,.56*h/4,detail=2)
                    if j and r.random() < .5:
                        balcon(rear,u,0.,z-.01,.66*t,.22,.14)
    elif abs(sin(turn)) > .5 and sin(turn) < 0:
        for j in range(4):
            for i in range(n):
                vano(rear,(i-(n-1)/2)*t,0.,.16+j*h/4,.38*t,.56*h/4)
    q.block(0,l/2-.03,h-.04,w+.02,l+.16,.1,'Recercado')
    cubierta(q,w,l,h,r.uniform(.56,.66),r.choice(tejas),tone,v0=l/2)
    for u in r.sample((-.32,.05,.34),r.choice((1,2))):
        chimenea(q,u*w,l*r.uniform(.55,.72),h+.2,h+r.uniform(.85,1.05))


def casa(p, x, d, w, l, h, floors, wall, roof, turn=0., *, bays=None, shop=False, stacks=1, detail=1, style='gable', rise=None,
         glazed=0.):
    """A plastered house, w x l around (x, d) and h to the eaves. The front looks towards -v."""
    q = Plot(p,x,d,0.,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.95*s)))
    q.block(0,0,h/2,w,l,h,wall)
    trim = 'Recercado' if wall != 'Blanco roto' else 'Arena'
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .06:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w)) if side%2 else bays
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        fine = detail if side%2 == 0 else 1
        bay = paint.randrange(n) if fine > 1 and paint.random() < glazed else None
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    quad(f,u,-out-.012,.03,.8*t,.8*s,'Hierro')
                    quad(f,u,-out-.022,.07*s,.7*t,.68*s,paint.choice(('honey','cool','smoke','cool')))
                    if (i+floors)%2:
                        f.face([(u-.4*t,-out-.01,.98*s),(u-.4*t,-out-.34,.78*s),(u+.4*t,-out-.34,.78*s),(u+.4*t,-out-.01,.98*s)],
                               paint.choice(('Lona','Lona roja','Lona','Césped')))
                elif i == bay and j:
                    if j == 1:
                        mirador(f,u,-out,1.1*s,min(.8*t,.9),(floors-1.22)*s)
                else:
                    vano(f,u,-out,(j+.2)*s,min(.42*t,.38*s),.58*s,trim,fine)
                    if j and fine > 1 and (i+j)%2:
                        balcon(f,u,-out,(j+.18)*s,.7*t,.24*s,.14)
    q.block(0,0,h-.04,w+.06,l+.1,.09,trim)
    rise = rise or .19*l
    if style == 'hip':
        e = max(.02,a-.9*b)
        base = [(-a-.1,-b-.12),(a+.1,-b-.12),(a+.1,b+.12),(-a-.1,b+.12)]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,h+rise),(e,-.01,h+rise),(e,.01,h+rise),(-e,.01,h+rise)]],roof)
    elif style == 'flat':
        q.block(0,0,h+.1,w,l,.2,wall)
        q.block(0,0,h+.21,w-.2,l-.2,.02,'Losa roja')
        q.block(-.2*w,.15*l,h+.5,.4*w,.4*l,.6,wall)
        q.block(-.2*w,.15*l,h+.82,.4*w+.1,.4*l+.1,.05,trim)
        for i in range(3):
            q.block((.1+.16*i)*w,-.36*l,h+.31,.13*w,.16,.18,'Teja')
            lathe(q,(.1+.16*i)*w,-.36*l,[(h+.38,.05),(h+.5,.12),(h+.62,.03)],'Césped',5)
        kind = paint.randrange(3)
        if kind == 0:
            for u,v in ((.12,-.12),(.42,-.12),(.12,.36),(.42,.36)):
                q.block(u*w,v*l,h+.62,.04,.04,.8,'Madera')
            q.block(.27*w,.12*l,h+1.03,.36*w,.54*l,.03,'Lona')
        elif kind == 1:
            sombrilla(q,.24*w,.06*l,h+.2,'Lona roja')
            mesa(q,.24*w,.02*l,.4,h+.2)
        else:
            for i in range(5):
                q.face([((.08+.08*i)*w,.1*l,h+.5),((.14+.08*i)*w,.1*l,h+.5),((.14+.08*i)*w,.1*l,h+.8),((.08+.08*i)*w,.1*l,h+.8)],
                       paint.choice(('Lona','Recercado','Césped','Lona roja')))
            q.block(.27*w,.1*l,h+.81,.44*w,.015,.015,'Hierro')
    else:
        cubierta(q,w,l,h,rise,roof,wall)
        if paint.random() < .4:
            k, u, v = 2*rise/l, paint.uniform(-.3,.3)*w, -b*paint.uniform(.4,.6)
            for o,m,j in ((.02,'Hierro',.17),(.032,paint.choice(('cool','honey')),.135)):
                q.face([(u+g*j,v+t*1.3*j,h+k*(v+t*1.3*j+b)+o) for g,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    for i in range(stacks if style != 'flat' else 0):
        chimenea(q,(.3 if i else -.32)*w*paint.uniform(.7,1.1),paint.uniform(.1,.24)*l,h+.1,h+rise+paint.uniform(.25,.45))


def hilera(p, seed, a, b, build, widths, *, gaps=0.):
    """Side by side from a to b, fronts to the right of the way. build gets (parts, x, d, turn, width, random)."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    cuts = [0.]
    while cuts[-1] < L-1.4*widths[0]:
        cuts.append(cuts[-1]+r.uniform(*widths))
    cuts = [c*L/cuts[-1] for c in cuts] if len(cuts) > 1 else [0.,L]
    for lo,hi in zip(cuts,cuts[1:]):
        m = (lo+hi)/2
        if r.random() >= gaps:
            build(p,a[0]+m*cos(t),a[1]+m*sin(t),t,hi-lo,r)


def vecina(low, high, detail=1, shop=False, glazed=.3, deep=(3.2,3.9)):
    """A builder for hilera with plastered houses between two eaves heights."""
    last = [None,None]
    def build(p, x, d, turn, w, r):
        h, l = r.uniform(low,high), r.uniform(*deep)
        o = r.uniform(0.,.3)
        x, d = x-sin(turn)*(l/2+o), d+cos(turn)*(l/2+o)
        if not plots.fits(x,d,.85*w,.85*l,turn):
            return
        plots.reserve(x,d,w,l,turn,fixed=True)
        last[:] = r.choice([m for m in revocos if m != last[0]]), r.choice([m for m in tejas if m != last[1]])
        casa(p,x,d,w-.02,l,h,max(2,round(h/.95)),*last,turn,shop=shop,detail=detail,glazed=glazed,
             stacks=r.choice((1,1,2)),style=r.choice(('gable','gable','gable','hip','flat')))
    return build


def manzana(name, seed, corners, build, widths=(2.4,3.5), *, sides=(0,1,2,3), gaps=.04):
    """Houses round a courtyard. The corners run anticlockwise from the near left, fronts look out."""
    p = city_parts()
    for i in sides:
        a, b = corners[i], corners[(i+1)%4]
        L = hypot(b[0]-a[0],b[1]-a[1])
        k = 3.7/L
        hilera(p,seed+i,(a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1])),b,build,widths,gaps=gaps)
    p.draw(name,0,0,0)


group('10  •  Suelo')
p = city_parts()
for i in range(12):
    for j in range(9):
        x, d = -54.+9*i, -74.+9.8*j
        p.face([(x,d,-.02),(x+9,d,-.02),(x+9,d+9.8,-.02),(x,d+9.8,-.02)],'Adoquín')
p.draw('Road bed',0,0,0)
p = city_parts()
q = Plot(p,*square.at[:3],axis)
cols = [west+i*(east-west)/6 for i in range(7)]
lines = [-.5+j*(south+.5)/7 for j in range(8)]
for a,b in zip(cols,cols[1:]):
    for c,e in zip(lines,lines[1:]):
        q.face([(a+.13,e+.13,.02),(b-.13,e+.13,.02),(b-.13,c-.13,.02),(a+.13,c-.13,.02)],'Losa')
        q.face([(a+.13,c-.13,.02),(b-.13,c-.13,.02),(b-.13,c+.13,.02),(a+.13,c+.13,.02)],'Losa clara')
for a in cols:
    q.face([(a-.13,south,.02),(a+.13,south,.02),(a+.13,-.37,.02),(a-.13,-.37,.02)],'Losa clara')
count = Plot(q,0.,-8.6)
for k,(r,R,m) in enumerate(((0.,1.9,'Granito rosa'),(1.9,2.1,'Losa clara'),(2.1,2.9,'Losa roja'),(2.9,3.1,'Losa clara'))):
    for i in range(32):
        a, b = 2*pi*i/32, 2*pi*(i+1)/32
        pts = [(s*cos(t),s*sin(t),.028) for s,t in ((r,a),(R,a),(R,b),(r,b))]
        count.face(pts if r else pts[1:]+[(0,0,.028)],m)
p.draw('Plain',0,0,0)
p = city_parts()
steps = [-20.8-1.1*i for i in range(42)]
for d,e in zip(steps,steps[1:]):
    a, b = lane(d), lane(e)
    for u,v,m in ((-1.75,-1.5,'Losa clara'),(-1.5,-.12,'Granito rosa'),(-.12,.12,'Losa clara'),(.12,1.5,'Granito rosa'),(1.5,1.75,'Losa clara')):
        p.face([(b+u,e,.036),(b+v,e,.036),(a+v,d,.036),(a+u,d,.036)],m)
p.draw('Towpath',0,0,0)


group('11  •  Casas de la Plaza Mayor')
mouth = (lane(-21.5)-at(0,south)[0])/square.c
for name,seed,a,b,widths in (
        ('Portales del norte, poniente',3,(west-3.2,0.),(-6.6,0.),(2.7,3.2)), ('Portales del norte, levante',4,(6.6,0.),(east+3.2,0.),(2.5,2.9)),
        ('Portales de poniente',5,(west,south-.4),(west,-1.2),(2.5,2.9)), ('Portales de levante',6,(east,-1.2),(east,south-.4),(2.5,2.9)),
        ('Acera de San Francisco, levante',8,(east+3.2,south),(mouth+1.9,south),(2.5,2.9)),
        ('Acera de San Francisco, poniente',7,(mouth-1.9,south),(west-3.2,south),(2.5,2.9))):
    p = city_parts()
    hilera(p,seed,at(*a),at(*b),soportal,widths)
    p.draw(name,0,0,0)


group('12  •  Casa Consistorial')
W, L = 10.8, 8.6


def arcada(q, us, y, t, z0, z1, r, spring, m, *, half=None, steps=8, pointed=False):
    """A wall from z0 to z1 with openings of radius r at us. y is its front and t its thickness."""
    half = half or (us[1]-us[0])/2
    for c in us:
        for s in (-1,1):
            q.block(c+s*(r+half)/2,y+t/2,(z0+z1)/2,half-r,t,z1-z0,m)
        way = []
        for i in range(steps+1):
            a = -cos(pi*i/steps)
            way.append((c+r*a,spring+r*(sqrt(max(0.,4-(abs(a)+1)**2)) if pointed else sqrt(max(0.,1-a*a)))))
        for (a,e),(b,g) in zip(way,way[1:]):
            q.face([(a,y,e),(b,y,g),(b,y,z1),(a,y,z1)],m)
            q.face([(a,y+t,e),(b,y+t,g),(b,y,g),(a,y,e)],m)
        q.face([(c-r,y,z1),(c+r,y,z1),(c+r,y+t,z1),(c-r,y+t,z1)],m)


def pinaculo(q, u, v, z, h, r=.075, m='Piedra clara'):
    q.block(u,v,z+.14*h,1.7*r,1.7*r,.28*h,m)
    lathe(q,u,v,[(z+.28*h,1.3*r),(z+.34*h,1.3*r),(z+.4*h,.7*r),(z+.86*h,.16*r),(z+.9*h,.4*r),(z+h,.05*r)],m,6)


def cresteria(q, a, b, v, z, h=.36, step=.2):
    """Openwork parapet between two points on the line v."""
    n = max(1,round(abs(b-a)/step))
    q.block((a+b)/2,v,z+.03,abs(b-a),.1,.06,'Piedra clara')
    q.block((a+b)/2,v,z+.56*h,abs(b-a),.07,.05,'Piedra clara')
    for i in range(n):
        u = a+(b-a)*(i+.5)/n
        q.block(u,v,z+.3*h,.05,.06,.5*h,'Piedra clara')
        polygon(q,[(u-.075,z+.6*h),(u+.075,z+.6*h),(u,z+h)],v-.03,.06,'Piedra clara')


def ventanal(f, u, y, z, w, h, kind='recta', balcony=False):
    """The stone windows of the town hall."""
    glass = paint.choice(('cool','curtain','cool','honey','smoke','cool','smoke'))
    if kind == 'arco':
        archivolt(f,u,y-.07,z+h-w/2,w/2,w/2,.06,.07,'Piedra clara',8)
        for s in (-1,1):
            f.block(u+s*(w/2+.03),y-.035,z+(h-w/2)/2,.06,.07,h-w/2,'Piedra clara')
        arch(f,u,y-.012,z,w,h,w/2,glass,8)
        f.block(u,y-.02,z+h/2-.05,.024,.016,h-.1,'Recercado')
    else:
        quad(f,u,y-.012,z,w,h,glass)
        for s in (-1,1):
            f.block(u+s*(w/2+.035),y-.03,z+h/2,.07,.06,h,'Piedra clara')
        f.block(u,y-.045,z+h+.04,w+.2,.09,.08,'Piedra clara')
        f.block(u,y-.02,z+h/2,.024,.016,h,'Recercado')
        f.block(u,y-.02,z+.68*h,w,.016,.024,'Recercado')
        if kind == 'frontón':
            polygon(f,[(u-w/2-.12,z+h+.08),(u+w/2+.12,z+h+.08),(u,z+h+.28)],y-.08,.08,'Piedra clara')
    f.block(u,y-.05,z-.04,w+(.11 if kind == 'arco' else .2),.1,.08,'Piedra clara')
    if balcony:
        balcon(f,u,y,z-.02,w+.23,.3,.22)


def fachada(f, us, y, pair=.17):
    """Four rows of openings on the wall v = y, from the grilles up to the gallery."""
    for u in us:
        quad(f,u,y-.012,.62,.34,.86,'cool')
        for k in (-1,0,1):
            f.block(u+.1*k,y-.03,1.05,.016,.016,.86,'Hierro')
        f.block(u,y-.03,1.53,.5,.06,.08,'Piedra clara')
        ventanal(f,u,y,2.06,.36,.98,'frontón',True)
        ventanal(f,u,y,3.56,.34,.62)
        for k in (-1,1):
            ventanal(f,u+pair*k,y,4.6,.18,.48,'arco')


p = city_parts()
hall = Plot(p,*square.at[:3],axis)
half = W/2-.35
hall.block(0,L/2,.24,W-.6,L-.6,.48,'Granito')
hall.block(0,L/2,2.65,2*half,L-.7,5.3,'Piedra')
for z,t,o in ((1.76,.12,.06),(3.3,.1,.05),(4.42,.09,.05),(5.24,.16,.12)):
    hall.block(0,L/2,z,2*half+2*o,L-.7+2*o,t,'Piedra clara')
flank = Plot(hall,0,0,0,pi/2)
for s in (-1,1):
    fachada(hall,(s*2.25,s*2.92),.35)
    for z,h in ((1.9,1.32),(3.42,.92)):
        quad(hall,s*2.585,.35-.006,z,1.3,h,'Ladrillo prensado')
fachada(flank,[2.44+.62*i for i in range(7)],-half,.155)
for z,h in ((1.9,1.32),(3.42,.92)):
    quad(flank,L/2,-half-.006,z,4.2,h,'Ladrillo prensado')
frieze(hall,0,L/2,[(5.32,2*half-.5,L-1.2),(6.05,2*half-2.6,L-3.3)],'Pizarra')
hall.block(0,L/2,6.08,2*half-2.5,L-3.2,.08,'Plomo')
frieze(hall,0,L/2+.3,[(6.12,3.4,2.),(6.3,3.4,2.),(6.62,3.2,.1)],'smoke')
for i in range(9):
    hall.block((i-4)*.41,L/2+.3,6.62,.05,.12,.05,'Plomo')
for s in (-1,1):
    cresteria(hall,s*1.95,s*3.3,.4,5.32)
cresteria(flank,2.2,L-2.2,-half+.05,5.32)

# Corner towers with slate caps.
side = 2.15
for u in (-1,1):
    for v in (side/2,L-side/2):
        t = Plot(hall,u*(W/2-side/2),v)
        t.block(0,0,.25,side+.08,side+.08,.5,'Granito')
        t.block(0,0,3.5,side,side,7.,'Piedra')
        for i in (-1,1):
            for j in (-1,1):
                t.block(i*(side/2-.1),j*(side/2-.1),3.75,.26,.26,6.5,'Piedra clara')
        for z,k,o in ((1.76,.13,.1),(3.3,.11,.08),(4.42,.1,.07),(5.4,.2,.16),(6.86,.2,.18)):
            t.block(0,0,z,side+2*o,side+2*o,k,'Piedra clara')
        for a in range(4):
            f = Plot(t,0,0,0,a*pi/2)
            if (a == 0 and v < L/2) or (a == 1 and u > 0):
                fachada(f,(-.44,.44),-side/2)
                for z,h in ((1.9,1.32),(3.42,.92)):
                    quad(f,0.,-side/2-.006,z,side-.44,h,'Ladrillo prensado')
            for k in (-1,0,1):
                ventanal(f,k*.5,-side/2,5.72,.3,.84,'arco')
            cresteria(f,-side/2+.1,side/2-.1,-side/2-.02,6.96,.3,.22)
            pinaculo(f,-side/2,-side/2,6.96,.62)
        frieze(t,0,0,[(6.96,side-.1,side-.1),(7.2,side-.45,side-.45),(8.5,.16,.16)],'Pizarra')
        lathe(t,0,0,[(8.45,.12),(8.56,.12),(8.66,.05),(8.72,.09),(8.8,.09),(8.86,.03),(9.15,.008)],'Dorado',6)

# The middle: portico, tribune and clock tower.
hall.block(0,.8,2.75,3.9,1.4,5.5,'Piedra')
for z,t,o in ((3.3,.1,.05),(4.42,.09,.05),(5.42,.18,.13)):
    hall.block(0,.8,z,3.9+2*o,1.4+2*o,t,'Piedra clara')
arcada(hall,(-1.16,0.,1.16),-.85,.24,0.,1.72,.4,1.14,'Piedra clara',half=.58,steps=10)
for s in (-1,1):
    arcada(Plot(hall,s*1.74,-.375,0.,s*pi/2),(0.,),0.,.2,0.,1.72,.3,1.14,'Piedra clara',half=.475)
    for u in (.58,1.72):
        hall.block(s*u,-.88,.9,.2,.2,1.8,'Piedra')
hall.block(0,-.4,1.8,3.86,1.12,.16,'Piedra clara')
for u in (-1.16,0.,1.16):
    arch(hall,u,.088,.05,.78,1.5,.39,'amber',10)
    quad(hall,u,.076,.05,.78,1.02,'Madera')
    for k in (-1,1):
        for z in (.12,.62):
            quad(hall,u+.18*k,.066,z,.26,.38,'Zaguán' if z > .5 else 'Hierro')
    hall.block(u,.07,1.09,.8,.05,.06,'Piedra clara')
    ventanal(hall,u,.1,2.02,.56,1.16,'arco')
    ventanal(hall,u,.1,3.56,.4,.66,'frontón')
    for k in (-1,0,1):
        ventanal(hall,u+.31*k,.1,4.6,.18,.56,'arco')
for i in range(17):
    lathe(hall,(i-8)*.215,-.86,[(1.9,.045),(1.98,.03),(2.05,.055),(2.14,.025),(2.24,.045)],'Piedra clara',5,caps=False)
hall.block(0,-.86,2.27,3.8,.13,.07,'Piedra clara')
for s in (-1,1):
    hall.block(s*1.86,-.4,2.1,.14,1.,.4,'Piedra clara')
    cresteria(hall,s*1.05,s*1.95,.12,5.5)
    pinaculo(hall,s*1.95,.12,5.5,.7)
tower = Plot(hall,0.,1.1)
tower.block(0,0,7.1,2.,2.,3.7,'Piedra')
for i in (-1,1):
    for j in (-1,1):
        tower.block(i*.93,j*.93,7.1,.26,.26,3.66,'Piedra clara')
for z,k,o in ((7.12,.12,.12),(8.86,.1,.12),(8.98,.14,.2)):
    tower.block(0,0,z,2+2*o,2+2*o,k,'Piedra clara')


def esfera(f, y, z, r):
    """A clock face at twenty past eight."""
    ring = [(cos(2*pi*i/24),sin(2*pi*i/24)) for i in range(24)]
    f.face([(1.16*r*a,y-.03,z+1.16*r*b) for a,b in ring],'Piedra clara')
    f.face([(1.02*r*a,y-.042,z+1.02*r*b) for a,b in ring],'Hierro')
    f.face([(.96*r*a,y-.05,z+.96*r*b) for a,b in ring],'Esfera')
    def hand(a, lo, hi, t, y):
        f.face([(r*(l*cos(a)-s*t*sin(a)),y,z+r*(l*sin(a)+s*t*cos(a))) for l,s in ((lo,-1),(hi,-1),(hi,1),(lo,1))],'Hierro')
    for i in range(12):
        hand(pi*i/6,.74,.88,.03,y-.056)
    hand(pi/2-2*pi*(8+1/3)/12,-.12,.52,.055,y-.062)
    hand(pi/2-2*pi/3,-.12,.78,.04,y-.066)


for a in range(4):
    f = Plot(tower,0,0,0,a*pi/2)
    esfera(f,-1.,8.02,.58)
    polygon(f,[(-.4,6.8),(-.4,6.2),(-.22,5.96),(0,5.84),(.22,5.96),(.4,6.2),(.4,6.8)],-1.08,.08,'Piedra clara')
    polygon(f,[(-.31,6.72),(-.31,6.22),(-.16,6.02),(0,5.93),(.16,6.02),(.31,6.22),(.31,6.72)],-1.1,.03,'Almagre')
    pinaculo(f,-1.05,-1.05,9.05,.85,.09)
    cresteria(f,-.9,.9,-1.02,9.05,.32)
    arcada(f,(-.34,.34),-.74,.16,9.05,10.32,.22,9.82,'Piedra',half=.34)
tower.block(0,0,9.5,.5,.5,.9,'reveal')
lathe(tower,0,0,[(9.5,.27),(9.6,.25),(9.86,.17),(9.98,.05)],'Bronce',10)
frieze(tower,0,0,[(10.3,1.54,1.54),(10.38,1.76,1.76),(10.46,1.76,1.76),(10.48,1.6,1.6)],'Piedra clara')
frieze(tower,0,0,[(10.48,1.54,1.54),(10.66,1.18,1.18),(11.12,.82,.82),(11.66,.46,.46),(11.72,.54,.54),(11.76,.4,.4)],'Pizarra')
lathe(tower,0,0,[(11.76,.17),(12.02,.17),(12.06,.23),(12.18,.12),(12.28,.04)],'Pizarra',8)
lathe(tower,0,0,[(12.26,.04),(12.32,.08),(12.4,.08),(12.46,.02),(12.85,.008)],'Dorado',6)
p.draw('Casa Consistorial',0,0,0)
plots.reserve(*at(0,L/2),W,L,axis,fixed=True)

for u,colours in ((-.9,('31519e',)),(0.,('b3202c','edb92e','edb92e','b3202c')),(.9,('7d2436',))):
    x, d = at(u,-.9)
    rod(xyz(x,d,2.25),xyz(x+.04,d-.5,3.6),.018,'Hierro')
    tricolour('Bandera',x+.05,d-.46,3.46,.6,colours,axis-.5)


group('13  •  El conde Ansúrez')
p = city_parts()
q = Plot(p,*at(0.,-8.6),0.,axis,1.12)
for z,w in ((.07,2.),(.17,1.6),(.27,1.24)):
    q.block(0,0,z,w,w,.1,'Granito')
q.block(0,0,.78,.72,.72,.96,'Caliza')
q.block(0,0,.38,.9,.9,.14,'Caliza')
q.block(0,0,1.29,.88,.88,.1,'Caliza')
for a in range(4):
    Plot(q,0,0,0,a*pi/2).block(0,-.37,.8,.42,.03,.5,'Bronce')
for u,v in ((-.09,-.09),(.09,.03)):
    q.tube((u,v,1.34),(.8*u,0.,1.86),.06,'Bronce',.075,n=6)
lathe(q,0,0,[(1.66,.2),(1.86,.17),(2.,.135),(2.24,.18),(2.34,.13),(2.38,.06)],'Bronce',9)
lathe(q,0,-.01,[(2.36,.05),(2.42,.09),(2.53,.09),(2.6,.03)],'Bronce',7)
cape = [[(r*cos(a),.03+r*sin(a),z) for a in (-.25,.4,1.1,pi/2,2.04,2.74,3.39)] for z,r in ((1.38,.27),(1.9,.23),(2.3,.17))]
for low,high in zip(cape,cape[1:]):
    for i in range(6):
        q.face([low[i],low[i+1],high[i+1],high[i]],'Bronce')
q.tube((-.15,-.02,2.24),(-.33,-.15,2.06),.05,'Bronce',.04,n=5)
q.tube((.15,-.02,2.24),(.25,-.18,2.),.05,'Bronce',.04,n=5)
q.block(.26,-.2,2.03,.08,.05,.2,'Bronce')
q.tube((-.35,-.17,1.34),(-.37,-.18,3.12),.017,'Bronce',n=5)
for (u,z),(k,t) in (((-.36,3.02),(-.17,2.94)),((-.17,2.94),(.02,2.98))):
    q.face([(u,-.17,z-.56),(k,-.13,t-.6),(k,-.13,t),(u,-.17,z)],'Bronce')
p.draw('Conde Ansúrez',0,0,0)


group('14  •  Barrio de la Plaza')
for u,v,w,l in ((west-1.6,south/2,3.2,-south),(east+1.6,south/2,3.2,-south),(2.3,1.6,30.,3.2),(2.3,south-1.6,30.,3.2)):
    plots.reserve(*at(u,v),w,l,axis,fixed=True)
yards = []
for name,seed,(u0,v0,u1,v1),low,high,trees in (
        ('Manzana de la Cebadería',10,(-32.,-13.2,-15.2,-3.4),2.4,3.3,((-26.,-8.4),(-20.5,-8.2))),
        ('Manzana de la Lonja',20,(-32.,-27.4,-15.2,-15.8),3.,4.3,((-27.6,-21.6),(-20.6,-21.4))),
        ('Manzana de la Costanilla',30,(19.1,-1.4,34.,9.),2.7,3.9,((26.4,3.8),)),
        ('Manzana de Ferrari',40,(19.1,-13.6,34.5,-3.9),2.8,4.2,((24.6,-8.8),(30.,-8.8))),
        ('Manzana de Teresa Gil',50,(19.,-27.6,34.,-16.2),3.,4.4,((24.4,-22.),(29.6,-21.8)))):
    r = Random(seed)
    corner = [at(u+r.uniform(-.5,.5),v+r.uniform(-.5,.5)) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    manzana(name,seed,corner,vecina(low,high,2))
    yards += [(*at(u,v),r.uniform(3.4,4.4)) for u,v in trees]
for name,seed,corner,low,high,trees in (
        ('Manzana del Duque de la Victoria',60,((19.6,-46.2),(33.,-48.6),(34.,-33.),(18.6,-30.6)),2.8,4.2,((24.4,-39.6),(29.4,-40.4))),
        ('Manzana de Alegría',70,((19.8,-62.),(33.,-64.),(33.,-51.6),(19.6,-49.2)),2.8,3.8,((26.,-56.4),)),
        ('Manzana de Zúñiga',80,((-33.,-41.),(-23.6,-42.4),(-22.4,-25.6),(-33.,-24.4)),2.8,4.1,((-28.,-33.4),))):
    manzana(name,seed,corner,vecina(low,high,2))
    yards += [(x,d,4.) for x,d in trees]
p = city_parts()
street = vecina(3.,4.2,2,True,.6,(3.2,3.5))
hilera(p,301,(lane(-57.)-1.8,-57.),(lane(-25.6)-1.8,-25.6),street,(2.5,3.4))
hilera(p,302,(lane(-26.4)+1.8,-26.4),(lane(-57.)+1.8,-57.),street,(2.5,3.4))
hilera(p,303,(.9,-50.4),(15.6,-52.2),vecina(2.5,3.1,2,deep=(3.,3.3)),(2.5,3.5))
hilera(p,304,(15.8,-47.6),(14.8,-30.6),vecina(2.7,3.7),(2.5,3.4))
hilera(p,305,(-33.,-53.6),(-11.4,-55.2),vecina(2.4,3.2,2),(2.5,3.6))
p.draw('Calle Santiago • casas',0,0,0)


def santiago(p):
    """The church the street is named after. Its tower stands at the western end."""
    q = Plot(p,-14.8,-33.4,0.,-.1)
    q.block(0,0,1.75,8.2,4.2,3.5,'Sillería')
    q.block(.5,-2.7,1.05,6.4,1.4,2.1,'Sillería')
    q.face([(-2.8,-3.52,2.1),(3.8,-3.52,2.1),(3.8,-2.08,2.72),(-2.8,-2.08,2.72)],'Teja vieja')
    q.block(.5,-3.42,2.04,6.6,.2,.1,'Caliza')
    for i in range(6):
        u = -3.95+1.58*i
        q.block(u,-2.2,1.7,.3,.5,3.4,'Caliza')
        if i < 5:
            arch(q,u+.79,-2.115,2.6,.42,.72,.21,'curtain',8)
            archivolt(q,u+.79,-2.16,3.11,.21,.21,.06,.05,'Caliza',8)
    for i in range(4):
        q.block(-2.5+2.*i,-3.5,1.,.24,.24,2.,'Caliza')
        if i < 3:
            arch(q,-1.5+2.*i,-3.415,.7,.5,.8,.25,'smoke',8)
    q.block(0,0,3.46,8.4,4.4,.12,'Caliza')
    cubierta(q,8.2,4.2,3.5,.95,'Teja','Sillería')
    t = Plot(q,-5.2,-.4)
    t.block(0,0,2.75,2.3,2.3,5.5,'Sillería')
    for z in (1.9,3.8,5.5):
        t.block(0,0,z,2.46,2.46,.12,'Caliza')
    t.block(0,0,6.1,1.5,1.5,1.2,'reveal')
    for a in range(4):
        f = Plot(t,0,0,0,a*pi/2)
        arcada(f,(-.52,.52),-1.1,.3,5.5,6.9,.3,6.3,'Sillería',half=.52)
        pinaculo(f,-1.05,-1.05,7.04,.6,.09,'Caliza')
        arch(f,0,-1.162,4.1,.5,1.,.25,'reveal',8)
    t.block(0,0,6.97,2.44,2.44,.14,'Caliza')
    frieze(t,0,0,[(7.04,2.1,2.1),(7.8,.1,.1)],'Teja vieja')
    lathe(t,0,0,[(7.76,.03),(7.86,.07),(7.94,.07),(8.,.015),(8.5,.012)],'Hierro',5)
    t.block(0,0,8.3,.26,.03,.03,'Hierro')
    for u,v,w,l in ((0,0,8.2,4.2),(-5.2,-.4,2.6,2.6),(.5,-2.7,6.4,1.6)):
        plots.reserve(*q.point(u,v)[:2],w,l,-.1,fixed=True)


p = city_parts()
santiago(p)
p.draw('Iglesia de Santiago',0,0,0)


group('15  •  Jardín y plazuela')
p = city_parts()
garden = [(lane(-29.6)+5.6,-29.6),(11.2,-30.9),(11.8,-48.6),(lane(-48.)+5.6,-47.)]
def bed(s, t):
    (a,b),(c,e),(g,h),(i,j) = garden
    return ((a*(1-s)+c*s)*(1-t)+(i*(1-s)+g*s)*t,(b*(1-s)+e*s)*(1-t)+(j*(1-s)+h*s)*t)
def patch(p, s0, s1, t0, t1, z, m):
    p.face([(*bed(s,t),z) for s,t in ((s0,t1),(s1,t1),(s1,t0),(s0,t0))],m)
patch(p,0,1,0,1,.012,'Albero')
for s0,s1 in ((.05,.42),(.58,.95)):
    for t0,t1 in ((.05,.4),(.6,.95)):
        patch(p,s0,s1,t0,t1,.05,'Césped')
        for a,b,c,e in ((s0,s1,t0,t0+.012),(s0,s1,t1-.012,t1),(s0,s0+.018,t0+.012,t1-.012),(s1-.018,s1,t0+.012,t1-.012)):
            patch(p,a,b,c,e,.085,'Granito')
p.face([(-22.2,-46.8,.012),(-10.8,-48.4,.012),(-10.2,-38.2,.012),(-21.6,-37.2,.012)],'Granito rosa')
p.draw('Field',0,0,0)


def fuente(p, x, d, k=1.):
    """A round granite basin with two bowls."""
    q = Plot(p,x,d,0.,0.,k)
    lathe(q,0,0,[(0,1.02),(.24,1.06),(.3,1.06),(.3,.92),(.2,.9)],'Granito',20,caps=False)
    q.face([(.91*cos(pi*i/10),.91*sin(pi*i/10),.22) for i in range(20)],'Fjord')
    lathe(q,0,0,[(.1,.2),(.3,.12),(.62,.1),(.7,.16),(.78,.5),(.82,.5),(.8,.42),(.76,.1)],'Granito',14)
    lathe(q,0,0,[(.78,.08),(1.1,.06),(1.16,.12),(1.2,.27),(1.23,.27),(1.24,.05),(1.4,.03)],'Granito',12)


p = city_parts()
fuente(p,*bed(.5,.5),1.1)
fuente(p,-15.2,-42.8,.9)
p.draw('Fuentes',0,0,0)


p = city_parts()
for a,b,w in (((16.3,-60.),(16.1,-30.4),.55),((18.9,-60.),(18.3,-30.4),.55),((16.2,-29.6),(35.,-32.4),.55),((13.2,-20.),(17.,2.),.4)):
    t = atan2(b[1]-a[1],b[0]-a[0])
    q, L = Plot(p,*a,0.,t), hypot(b[0]-a[0],b[1]-a[1])
    q.block(L/2,0,.02,L,w,.06,'Losa')
    q.block(L/2,-w/2-.03,.02,L,.06,.08,'Granito')
    q.block(L/2,w/2+.03,.02,L,.06,.08,'Granito')
p.draw('Aceras',0,0,0)
for i,(x,d,t) in enumerate(((17.1,-54.6,pi/2),(17.,-51.4,pi/2),(17.05,-45.,pi/2),(17.,-42.6,pi/2),(17.75,-39.2,-pi/2),(16.95,-34.2,pi/2),
                            (22.4,-31.4,-.14),(25.6,-31.8,-.14),(17.6,-48.4,-pi/2),(-22.3,-27.2,1.46),(-22.6,-34.6,1.46))):
    saloon('Coche',x,d,-.02,1.22,t,('ece6da','8f2f2c','39506a','b9bcbd','2f3437','c9a24e')[i%6],taxi=i == 3)


group('16  •  Terrazas y farolas')
r, glows = Random(1908), []


def farola(p, x, d, z=.02, h=1.3, heads=1, power=1.):
    """An iron lamp post with one or more lanterns."""
    lathe(p,x,d,[(z,.09),(z+.1,.08),(z+.16,.04),(z+h-.1,.022)],'Hierro',6)
    for k in range(heads):
        a, o = 2*pi*k/heads+.4, .22 if heads > 1 else 0.
        u, v = x+o*cos(a), d+o*sin(a)
        if heads > 1:
            p.tube((x,d,z+h-.2),(u,v,z+h-.03),.014,'Hierro',n=4)
        lathe(p,u,v,[(z+h-.04,.03),(z+h,.055),(z+h+.13,.085),(z+h+.15,.02)],'Globo',6)
        lathe(p,u,v,[(z+h+.14,.105),(z+h+.22,.04),(z+h+.28,.01)],'Hierro',6)
    glows.append(((x,d,z+h+.05),power*(1+.25*(heads-1))))


def banco(p, x, d, a, z=.02):
    q = Plot(p,x,d,z,a)
    q.block(0,0,.13,.62,.18,.03,'Madera')
    q.block(0,.1,.24,.62,.02,.12,'Madera')
    for s in (-1,1):
        q.block(s*.24,0,.06,.03,.16,.12,'Hierro')


calle = [(15.9+.03*(d+48.),d) for d in (-53.,-47.4,-41.8,-36.2)]
p = city_parts()
tables = [(west+o,-3.4-1.35*i) for i in range(12) for o in (1.1,2.3)]
tables += [(7.4+1.3*i,-1.5-o) for i in range(5) for o in (0.,1.2)]
tables += [(-8.6+1.2*i,-1.5) for i in range(2)]
for u,v in tables:
    x, d = at(u+r.uniform(-.08,.08),v+r.uniform(-.08,.08))
    if r.random() < .8:
        sombrilla(p,x,d,m='Lona roja' if u > 0 else r.choice(('Lona','Lona','Lona','Lona roja')))
    mesa(p,x,d-.05,r.uniform(0,3))
    mesa(p,x+r.choice((-.5,.5)),d+r.uniform(-.2,.2),r.uniform(0,3))
for i in range(5):
    q = Plot(p,*at(east-2.2,-6.2-2.6*i),.02,axis-pi/2)
    q.block(0,.2,.5,1.7,.7,1.,'Blanco roto')
    q.block(0,-.2,.2,1.7,.24,.4,'Blanco roto')
    for j in range(9):
        q.block(-.72+.18*j,-.2,.44,.13,.18,.08,r.choice(('c9503f','3f6a8f','e2ad55','5e7f63','f1e6d2','8d5f86')))
    frieze(q,0,.05,[(1.,1.86,1.2),(1.05,1.86,1.2),(1.4,1.7,.05)],'Lona roja' if i%2 else 'Lona')
for i in range(8):
    a = pi/8+i*pi/4
    x, d = at(3.5*cos(a),-8.6+3.5*sin(a))
    banco(p,x,d,axis+a+pi/2)
for u,v in ((-6.6,-4.6),(6.6,-4.6),(-6.6,-13.),(6.6,-13.),(0.,-17.4),(11.6,-8.8),(-4.6,-21.4),(7.6,-20.6)):
    farola(p,*at(u,v),h=1.9,heads=4,power=1.2)
for i in range(9):
    d = -25.4-3.5*i
    s = 1 if i%2 else -1
    farola(p,lane(d)+s*1.38,d,.04,1.35,1,1. if i < 7 else 0.)
for i in range(8):
    d = -27.2-3.5*i
    banco(p,lane(d)-(1 if i%2 else -1)*1.25,d,pi/2,.04)
for s,t in ((.12,.46),(.88,.46),(.44,.1),(.56,.3),(.44,.72),(.56,.93)):
    farola(p,*bed(s,t),h=1.25,power=1.7)
for s,t,a in ((.3,.44,0),(.7,.44,0),(.3,.56,pi),(.7,.56,pi),(.44,.24,pi/2),(.56,.24,-pi/2),(.44,.78,pi/2),(.56,.78,-pi/2)):
    banco(p,*bed(s,t),a)
for x,d in ((-19.6,-39.4),(-12.,-40.2),(-19.8,-46.),(-11.8,-47.2)):
    farola(p,x,d,power=1.7)
for x,d in calle:
    farola(p,x+1.4,d+1.2,h=1.5,power=1.2)
for u,v in ((-17.4,1.4),(-21.6,3.4),(-25.6,1.2),(18.2,-3.),(18.,-14.8),(18.4,1.),(-14.,-2.6),(-14.,-14.4)):
    farola(p,*at(u,v),h=1.5,power=1.3)
for x,d in ((19.8,-29.9),(24.6,-30.7),(-22.6,-30.6),(-10.4,-49.4),(-20.6,-50.6),(4.,-54.2),(11.,-55.)):
    farola(p,x,d,h=1.4,power=1.3)
p.draw('Terrazas y farolas',0,0,0)


group('17  •  Ciudad')
town = bd.City('Valladolid',1561,near=14.,far=104.,top=.453,level=0.,turn=.24,shrink=.4,cell=(10.6,8.8),
               storey=.7,pitch=.5,haze=(.03,.33),paint=60.)


def san_benito():
    """The porch tower on two octagonal pillars, with the three-nave church behind it."""
    b = city_parts()
    for s in (-1,1):
        lathe(b,s*1.3,0,[(0,.74),(.3,.74),(.36,.66),(5.1,.64),(5.16,.72),(5.3,.72),(5.32,.6),(5.8,.04)],'Caliza',8,pi/8)
    b.block(0,1.7,2.5,3.1,1.9,5.,'Caliza')
    arcada(b,(0.,),-.25,1.,0.,3.3,.78,1.7,'Caliza',half=.95,steps=10,pointed=True)
    arcada(b,(-.42,.42),-.25,1.,3.3,5.,.29,4.2,'Caliza',half=.42)
    b.face([(-.9,.72,0),(.9,.72,0),(.9,.72,3.2),(-.9,.72,3.2)],'reveal')
    b.face([(-.85,.72,3.3),(.85,.72,3.3),(.85,.72,4.8),(-.85,.72,4.8)],'reveal')
    b.block(0,-.28,3.34,1.9,.14,.12,'Piedra clara')
    b.block(0,1.2,5.04,3.2,3.,.12,'Piedra clara')
    frieze(b,0,1.25,[(5.1,3.,2.7),(5.6,.4,.3)],'Teja')
    b.block(0,4.6,1.75,4.4,4.2,3.5,'Caliza')
    frieze(b,0,4.6,[(3.5,4.6,4.4),(4.15,2.,2.4)],'Teja')
    for s in (-1,1):
        for i in range(3):
            b.block(s*2.3,2.9+1.6*i,1.6,.34,.36,3.2,'Caliza')
            if i < 2:
                Plot(b,s*2.21,3.7+1.6*i,0.,s*pi/2).face([(-.16,0,1.4),(.16,0,1.4),(.16,0,2.7),(-.16,0,2.7)],'smoke')
    return b


def san_pablo():
    """The carved front of San Pablo between its two plain towers."""
    b = city_parts()
    for s in (-1,1):
        b.block(s*1.5,.6,2.15,1.,1.1,4.3,'Caliza')
        for z in (1.5,2.9,4.3):
            b.block(s*1.5,.6,z,1.1,1.2,.09,'Piedra clara')
        b.face([(s*1.5+k*.16,.04,z) for k,z in ((-1,3.2),(1,3.2),(1,4.),(-1,4.))],'reveal')
        frieze(b,s*1.5,.6,[(4.34,1.,1.1),(4.8,.04,.04)],'Teja')
    b.block(0,.6,2.,2.02,.9,4.,'Piedra dorada')
    polygon(b,[(-1.1,4.),(1.1,4.),(0,4.95)],.12,.8,'Piedra dorada')
    arch(b,0,.14,.05,.8,1.5,.4,'reveal',10)
    for k in (.4,.54,.68):
        archivolt(b,0,.02+.03*k,1.15,k,k,.08,.1,'Piedra clara',10)
    for z in (1.98,3.,3.94):
        b.block(0,.12,z,2.06,.1,.08,'Piedra clara')
    lathe_ring = [(.36*cos(pi*i/8),.13,2.48+.36*sin(pi*i/8)) for i in range(16)]
    b.face(lathe_ring,'smoke')
    archivolt(b,0,.06,2.48,.36,.36,.08,.08,'Piedra clara',16,0,2*pi)
    for u in (-.92,-.6,.6,.92):
        for z in (.6,1.5,2.4,3.3):
            b.block(u,.1,z,.14,.1,.5,'Piedra clara' if u%.5 else 'Caliza')
    b.block(0,2.8,1.5,2.7,3.6,3.,'Caliza')
    frieze(b,0,2.8,[(3.,2.9,3.8),(3.7,.1,3.)],'Teja')
    b.block(0,4.2,1.45,4.4,1.5,2.9,'Caliza')
    frieze(b,0,4.2,[(2.9,4.6,1.7),(3.4,3.4,.1)],'Teja')
    return b


def antigua():
    """The Romanesque tower of La Antigua under its tiled pyramid."""
    b = city_parts()
    b.block(0,0,1.25,1.3,1.3,2.5,'Caliza')
    b.block(0,0,3.9,.86,.86,2.8,'reveal')
    for z,us,r in ((2.5,(0.,),.27),(3.42,(-.32,.32),.2),(4.34,(-.32,.32),.2)):
        b.block(0,0,z,1.42,1.42,.09,'Piedra clara')
        for a in range(4):
            arcada(Plot(b,0,0,0,a*pi/2),us,-.65,.24,z,z+.92,r,z+.52,'Caliza',half=.64/len(us))
    b.block(0,0,5.28,1.44,1.44,.12,'Piedra clara')
    frieze(b,0,0,[(5.34,1.4,1.4),(7.5,.05,.05)],'Teja vieja')
    b.block(0,0,7.7,.03,.03,.5,'Hierro')
    b.block(.2,2.6,1.1,1.9,4.2,2.2,'Caliza')
    frieze(b,.2,2.6,[(2.2,2.1,4.4),(2.75,.1,3.6)],'Teja')
    b.block(-1.35,2.4,.6,1.2,3.6,1.2,'Caliza')
    frieze(b,-1.35,2.4,[(1.2,1.4,3.8),(1.5,.6,3.)],'Teja')
    return b


def catedral():
    """Herrera's unfinished cathedral. Only the right-hand tower was built, with the Sacred Heart on its dome."""
    b = city_parts()
    b.block(-.2,.5,1.3,3.9,1.,2.6,'Sillería')
    b.block(-.2,.5,3.35,2.5,.8,1.5,'Sillería')
    polygon(b,[(-1.6,4.1),(1.2,4.1),(-.2,4.75)],.06,.86,'Sillería')
    for z,w,l in ((2.62,4.1,1.16),(4.08,2.7,.96)):
        b.block(-.2,.5,z,w,l,.12,'Piedra clara')
    for u in (-1.9,-1.1,.7,1.5):
        b.tube((u,-.02,.1),(u,-.02,2.5),.13,'Piedra clara',n=8)
    for u in (-1.25,.85):
        b.block(u,.06,3.35,.16,.12,1.4,'Piedra clara')
    arch(b,-.2,-.012,.05,1.,2.,.5,'reveal',10)
    archivolt(b,-.2,-.06,1.55,.5,.5,.12,.08,'Piedra clara',10)
    b.face([(-.5,.088,2.9),(.1,.088,2.9),(.1,.088,3.7),(-.5,.088,3.7)],'smoke')
    b.block(-3.,.7,1.1,1.6,1.6,2.2,'Sillería')
    b.block(-3.,.7,2.24,1.7,1.7,.1,'Teja')
    t = Plot(b,2.7,.7)
    t.block(0,0,2.3,1.6,1.6,4.6,'Sillería')
    for z in (1.4,2.62,4.6):
        t.block(0,0,z,1.76,1.76,.13,'Piedra clara')
    for a in range(4):
        f = Plot(t,0,0,0,a*pi/2)
        arch(f,0,-.812,3.2,.52,1.1,.26,'reveal',8)
        pinaculo(f,-.72,-.72,4.66,.5,.08)
    lathe(t,0,0,[(4.6,.74),(5.9,.7),(5.94,.82),(6.06,.82),(6.08,.7),(6.35,.64),(6.62,.46),(6.78,.24)],'Sillería',8,pi/8)
    for a in range(8):
        arch(Plot(t,0,0,0,a*pi/4),0,-.69,4.9,.28,.8,.14,'reveal',6)
    lathe(t,0,0,[(6.76,.24),(7.05,.22),(7.08,.28),(7.16,.12)],'Piedra clara',8)
    lathe(t,0,0,[(7.14,.13),(7.5,.1),(7.72,.13),(7.86,.05)],'Piedra clara',8)
    lathe(t,0,0,[(7.84,.05),(7.9,.08),(7.99,.08),(8.05,.02)],'Piedra clara',7)
    t.block(0,-.02,7.72,.62,.08,.08,'Piedra clara')
    b.block(-.2,2.9,1.45,3.,3.8,2.9,'Sillería')
    frieze(b,-.2,2.9,[(2.9,3.2,4.),(3.5,.1,3.)],'Teja')
    b.block(-.2,2.9,.9,5.2,3.6,1.8,'Sillería')
    b.block(-.2,2.9,1.84,5.4,3.8,.08,'Teja vieja')
    return b


def mercado():
    """The iron market hall of 1882, long and narrow."""
    b = city_parts()
    b.block(0,0,.3,11.,2.,.6,'Ladrillo prensado')
    b.block(0,0,.95,10.8,1.8,.7,'cool')
    for i in range(23):
        for s in (-1,1):
            b.block(-5.4+.49*i,s*.93,.95,.09,.1,.74,'Blanco roto')
    frieze(b,0,0,[(1.3,11.3,2.3),(1.36,11.3,2.3),(1.72,11.,.9)],'Plomo')
    b.block(0,0,1.86,10.8,.84,.3,'cool')
    for i in range(23):
        b.block(-5.39+.49*i,0,1.86,.06,.9,.3,'Blanco roto')
    frieze(b,0,0,[(2.,11.1,1.1),(2.04,11.1,1.1),(2.3,10.9,.05)],'Plomo')
    return b


def hito(parts, name, u, top, turn, k, plot, haze, flood=0.):
    """A monument whose front stands on the ground at (u, top). The town falls away under its back, out of sight."""
    x, d = town.spot(u,top)
    w, l, o = (k*q for q in plot)
    town.reserve(x-sin(turn)*o,d+cos(turn)*o,w,l,turn)
    bd.put(parts,name,x,d,town.ground(x,d)-.05,turn,haze=haze,flood=flood,sky=.1,scale=k)


hito(san_benito(),'San Benito',-6.,.482,-.12,1.08,(5.4,7.4,2.8),.04,.4)
hito(san_pablo(),'San Pablo',1.75,.456,-.3,1.05,(5.,6.,2.),.12,.35)
hito(antigua(),'La Antigua',5.45,.474,-.1,.96,(4.,6.,1.6),.06,.35)
hito(catedral(),'Catedral',6.45,.484,-.12,.98,(8.6,6.4,1.8),.03,.4)
town.put(mercado(),10.,18.8,-.3,name='Mercado del Val',haze=.02,scale=.9)
town.reserve(9.2,15.9,12.,3.4,-.3)  # its long roof shows over the red houses
town.put(bd.skyscraper(7.6,1.35,1.1,style='ribbon',crown='flat',tone='e3dccf',pitch=.34,storey=.33),
         *town.spot(-8.5,.4545),.4,name='Torre Duque de Lerma',haze=.14)
rio = [(-48.,20.),(-33.,30.),(-23.,41.),(-15.5,56.),(-9.,76.),(-4.,104.)]
town.river(rio,8.5,trees=False)


def orilla(d, o):
    """The point beside the Pisuerga at depth d, o metres left of midstream, and the heading there."""
    for (a,b),(c,e) in zip(rio,rio[1:]):
        if b <= d <= e:
            t, w = (d-b)/(e-b), hypot(c-a,e-b)
            return a+t*(c-a)-o*(e-b)/w, d+o*(c-a)/w, atan2(e-b,c-a)


def chopera(rows):
    """Lombardy poplars along the water."""
    r, b = Random(46), city_parts()
    for o,d0,d1,step in rows:
        d = d0
        while d < d1:
            x, y, _ = orilla(d,o+r.uniform(-.25,.25))
            z, h = town.ground(x,y), r.uniform(2.,2.9)*town.size(y)
            b.vertical(x,y,z-.1,z+.2*h,.03*h,'Bark',n=4)
            lathe(b,x,y,[(z+.1*h,.05*h),(z+.28*h,.13*h),(z+.55*h,.115*h),(z+.82*h,.07*h),(z+h,.01*h)],r.choice(('5c7a3a','6f8d42','4c6a36','809a4c')),7,r.random())
            d += step*r.uniform(.8,1.3)
    return b


bd.put(chopera(((5.4,24.,88.,1.15),(6.8,26.,84.,1.9),(-5.,31.,44.,2.4),(-5.2,62.,86.,2.4))),'Chopos del Pisuerga',0,0,0,haze=.12)
x, d, way = orilla(52.,0.)
bd.put(bd.bridge(10.4,1.15,kind='stone',stone='d2bf9a',spans=7),'Puente Mayor',x,d,town.ground(x,d)-.35,way-pi/2,haze=.1)


def vega(x, d):
    """The gardens between the old town and the near bank."""
    edge = orilla(max(20.,d),0.)[0] if d < 104. else 0.
    return d < 58. and edge < x < -14.4+.13*(d-14.)


def barrio(x, d):
    """Old town first, then blocks. The near bank of the Pisuerga stays open."""
    if vega(x,d):
        return 'field'
    r = town.rng.random()
    if d < 40:
        return 'quarter' if r < .6 else 'old' if r < .92 else 'park'
    if d < 72:
        return 'quarter' if r < .62 else 'estate' if r < .7 else 'park' if r < .86 else 'villas'
    return 'villas' if r < .5 else 'quarter' if r < .7 else 'industry' if r < .78 else 'park' if r < .9 else 'field'


town.fill(barrio,walls=('efdcb8','e6c390','d99f7f','d8ccb8','c98468','f0e6d6'),roofs=('a86a42','8e5f41','b27d50','7b5642'),
          rise=.25,roof=('gable','hip','hip','flat'),slabs=(4,5,6),crops=('86994f','94a65c','7b9049','a0ab66'),lamps=5,glow=1.4,lit=.33,cypress=.08,pines=.16,leafy=1.3,apron=.5)


group('18  •  Campos y páramos de Torozos')
bd.air(day='9db4d0',evening='a593bd')
bd.plain('Tierra de Campos',44,near=104.,far=150.,level=town.base(104.),top=.4235,haze=(.1,.26),paint=90.,woods=.16,villages=.05,
         crops=('d8b65e','c9a24e','e0c67c','b98f4a','a9a558','d2ae62'))
clay, scrub = ('d2b081','94704c'), ('7f7d43','5d6a3f')
for name,d,foot,haze,seed,profile in (
        ('Páramos del Cerrato',208.,.4215,.44,2,[(-40,1.3),(-4,1.24),(6.,1.),(9.,.92),(14.,1.12),(22,1.2),(40,1.1)]),
        ('Páramo de Torozos',190.,.422,.3,3,[(-40,1.72),(-20,1.66),(-8,1.7),(2.6,1.66),(4.4,1.5),(5.8,.5),(7.6,.16),(12.2,.12),(13.8,.5),(15.2,1.3),(26,1.36),(40,1.3)]),
        ('Cuesta de Fuensaldaña',170.,.4226,.17,5,[(-40,1.46),(-22,1.42),(-15.8,1.46),(-14.2,1.2),(-12.8,.32),(-10.4,.08),(-6,.0),(18.4,.0),(20.2,.3),(21.6,1.02),(40,1.06)]),
        ('Cerros testigo',154.,.4232,.07,7,[(-40,.7),(-27,.72),(-25.4,.1),(-7.6,.0),(-6.4,.24),(-5.4,.82),(-3.2,.84),(-2.2,.26),(-1.,.0),(8.6,.0),(9.8,.2),(10.8,.7),(12.6,.72),(13.7,.2),(15,.0),(40,.0)])):
    bd.mountains(name,profile,d=d,foot=foot,haze=haze,sky=.06,rugged=.4,rock=clay,cover=scrub,treeline=.7,canopy=.05,seed=seed,detail=1.1,mist=.05)


group('19  •  Arbolado')
crowns = Batch([foliage('Hoja '+h,h) for h in
                ('2f4a2c','42622f','5b7f38','7b9c44','9db252','4b6b41','86a35a','2b4230','3d5a3c','54744a','b3b85e')])
twigs, wood = city_parts(), Random(1550)
platano, chopo, pino, olmo = (0,1,2,3), (1,6,3,4), (7,8,9,8), (5,1,2,6)


def ramillete(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def arbol(x, d, h, spread=1., shade=platano, sprigs=18, n=9, leaf=1., z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        ramillete(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def arboleda():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x,d,h in yards:
    arbol(x,d,h,1.05,wood.choice((platano,olmo)),24,12,.8)
arboleda()
for u,v in ((-17.2,3.4),(-19.6,1.2),(-22.4,4.4),(-24.4,1.4),(-27.,4.2),(-19.8,5.6),(-24.6,6.)):
    arbol(*at(u,v),wood.uniform(2.6,3.2),1.1)
arboleda()
for s,t,h in ((.2,.2,4.),(.34,.14,3.6),(.74,.22,4.2),(.9,.12,3.8),(.16,.36,3.6),(.84,.36,3.8)):
    arbol(*bed(s,t),h,1.05,platano,26,14,.76)
arboleda()
for s,t,h in ((.22,.7,3.8),(.38,.86,3.6),(.66,.72,3.8),(.86,.68,4.2),(.8,.9,3.8),(.14,.9,3.4)):
    arbol(*bed(s,t),h,1.05,wood.choice((platano,olmo)),26,14,.76)
arboleda()
for x,d in ((-20.6,-38.8),(-17.4,-39.8),(-12.4,-41.8),(-19.4,-44.2),(-16.4,-46.4),(-12.2,-45.6)):
    arbol(x,d,wood.uniform(3.,3.6),1.1,platano,22,11,.84)
arboleda()
for i in range(9):
    d = -27.2-3.5*i
    arbol(lane(d)-(1 if i%2 else -1)*1.32,d-.8,wood.uniform(1.5,1.8),.95,olmo,12)
arboleda()
for x,d in calle:
    arbol(x+.35,d-1.4,wood.uniform(2.3,2.7),1.,olmo,18,10)
for x in (20.8,24.2,27.6):
    arbol(x,-30.1-.14*(x-18.),wood.uniform(2.2,2.6),1.,olmo,18,10)
arboleda()
for i in range(15):
    x = -25.6+3.7*i+wood.uniform(-.6,.6)
    if abs(x-lane(-58.)) > 2.6:
        arbol(x,-59.6-1.6*(i%2)+wood.uniform(-.4,.4),wood.uniform(5.,6.),1.14,wood.choice((platano,olmo)),44,20,.62)
arboleda()


group('20  •  Gente y luces')
walks = [(*at(r.uniform(west+3.4,east-1.2),r.uniform(south+4.,-1.8)),.02,r.choice((1,2,2,3))) for _ in range(80)]
walks += [(*at(r.uniform(-6.,6.),r.uniform(-4.,-1.4)),.02,r.choice((2,2,3))) for _ in range(12)]
walks += [(lane(d)+r.uniform(-1.1,1.1),d,.04,r.choice((1,2,2,3))) for d in (r.uniform(-56.,-22.) for _ in range(44))]
walks += [(*bed(r.choice((.5,r.uniform(.04,.96))),r.choice((.5,r.uniform(.04,.96)))),.02,r.choice((1,2,2))) for _ in range(16)]
walks += [(r.uniform(-21.,-11.6),r.uniform(-46.,-39.),.02,r.choice((1,2,2,3))) for _ in range(14)]
walks += [(r.choice((16.2,18.6)),r.uniform(-56.,-31.),.05,r.choice((1,2,2))) for _ in range(12)]
strollers('Paseantes',9,walks,['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a'],.38)
for (x,d,z),power in glows:
    if power:
        lamp('Farola • luz',xyz(x,d,z),36.*power,.1,'ffc47c')
for u,v in ((-9.9,-3.),(-9.9,-7.4),(-9.9,-11.8),(-9.9,-16.2),(7.6,.5),(10.4,.5),(13.2,.5),(-8.2,.5)):
    lamp('Soportales • luz',xyz(*at(u,v),1.1),24.,.3,'ffbd72')
lamp('Portico • luz',xyz(*at(0.,-.36),1.3),26.,.3,'ffc47c')
for u in (-4.4,0.,4.4):
    lamp('Ayuntamiento • reflector',xyz(*at(u,-3.4),.4),95.,.5,'ffdcae',xyz(*at(u*.9,.4),4.6))
for u,v,z,watts in ((-21.4,-38.6,5.4,60.),(-14.6,-39.6,2.6,46.)):
    lamp('Santiago • reflector',xyz(u+.4,v,1.5),.8*watts,.6,'ffd9a8',xyz(u,-34.4,z))
lamp('Torre • reflector',xyz(*at(0.,-.9),6.),60.,.4,'ffdcae',xyz(*at(0.,.4),9.))
