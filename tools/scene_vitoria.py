"""Vitoria-Gasteiz. The sloping Plaza de la Virgen Blanca below San Miguel, and the old town on its hill.

The camera looks north and eight degrees to the east, from above Calle Dato, the walk from the station. The square
is a triangle that narrows uphill between white glazed balconies. San Pedro stands on the left, Santa María behind
and San Vicente on the right, drawn closer together than they are. Survey positions are in metres from the
monument, east and north.
"""
from math import atan2, cos, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 14.4, 196., 4.75
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, foliage

plots, azar, glows = Plots(), Random(1181), []

for name,tone,shade in (
        ('Revoco crema','f0ddb6','d3b98c'), ('Revoco blanco','f4eddf','d9cebb'), ('Revoco amarillo','ecc983','cc9f58'),
        ('Revoco rosa','e0ae95','c0866c'), ('Revoco gris','d2ccc1','ada596'), ('Revoco siena','d49a70','b17450'),
        ('Revoco verde','c6cdb2','a0a98a'), ('Revoco piedra','ddd0b8','b9a88a'), ('Medianera','d9c8ab','b5a184'),
        ('Recercado','f1e9d9','d6cab5'), ('Granito gris','aaa39a','847d75'), ('Bordillo','c9c0b2','a39a8c'),
        ('Adoquín','8d857d','6e6761'),
        ('Plomo','8b9298','6c7379'), ('Césped','7f9650','5a7339'), ('Albero','d8c199','b99c70'), ('Mármol','f7f3ea','ddd5c8')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Sillería','dcc79d','b0956a'), ('Sillería clara','eddfc0','cdb78f'), ('Sillería gris','c0b8a8','958c7d'),
                        ('Mampostería','cbb68e','a08a63'), ('Fontecha','e9e0cc','c6baa1')):
    city_bond(surface(name,tone,.72,texture=(shade,(2.6,2.8,3.1),.015)),True)
for name,tone,shade in (('Teja','b2613f','7f4029'), ('Teja vieja','97563c','6b3a28'), ('Teja clara','c47a52','985538'),
                        ('Teja parda','7e4c39','5a3528'), ('Pizarra','56616e','3c4550')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115 if name == 'Pizarra' else .05)
city_paving(surface('Granito rubio','dcc7a3',.7,texture=('c0a67e',(1.2,1.4,1.9),.012)),.92,.46,.14)
city_paving(surface('Granito tostado','c5a983',.7,texture=('a58a66',(1.2,1.4,1.9),.012)),.6,.3,.14)
city_paving(surface('Losa','bbb0a0',.74,texture=('988d80',(1.3,1.5,2.),.012)),.62,.31,.14)
surface('Madera blanca','fbf8f1',.5,texture=('e6e0d4',(3.,3.,3.),.006))
surface('Bronce','55695a',.42,.5,('35473b',(3.,3.,2.),.012))
surface('Dorado','edbd5a',.3,.65)
surface('Hierro','2c2f33',.45,.35)
surface('Corten','8a4a2f',.7,texture=('6a3522',(3.,3.,3.),.01))
surface('Madera','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Boj','56763b',.9,texture=('36532a',(7.,7.,7.),.03))
surface('Lona','fbf3e2',.7)
surface('Lona roja','a8433a',.7)
surface('Chorro','eaf5fb',.2,glow=.3)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Esfera','fff6e2',.35,glow=1.3)
tejas = ('Teja','Teja vieja','Teja clara','Teja parda','Teja')
revocos = ('Revoco crema','Revoco blanco','Revoco amarillo','Revoco rosa','Revoco gris','Revoco crema','Revoco siena','Revoco piedra','Revoco verde')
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


class Calle:
    """A street: a smooth line through (x, d) points, measured along its length."""
    def __init__(self, points, n=10):
        ends = [points[0]]+points+[points[-1]]
        self.path = [tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e))
                     for a,b,c,e in zip(ends,ends[1:],ends[2:],ends[3:]) for t in (i/n for i in range(n))]+[points[-1]]
        self.run = [0.]
        for (a,b),(c,e) in zip(self.path,self.path[1:]):
            self.run.append(self.run[-1]+hypot(c-a,e-b))
        self.length = self.run[-1]

    def at(self, s, out=0.):
        """Point and heading at s, `out` metres to the right of it."""
        s = min(self.length-1e-6,max(0.,s))
        i = sum(v <= s for v in self.run)-1
        (x,d), (u,v) = self.path[i], self.path[i+1]
        t, h = (s-self.run[i])/(self.run[i+1]-self.run[i]), atan2(v-d,u-x)
        return x+(u-x)*t+out*sin(h), d+(v-d)*t-out*cos(h), h


norte, K = .14, 1/6.2


def at(e, n):
    """Survey metres to camera-local metres."""
    return -1.2+K*(e*cos(norte)-n*sin(norte)), -3.6+K*(e*sin(norte)+n*cos(norte))


town = bd.City('Gasteiz',1181,near=12.,far=77.,top=.466,level=0.,turn=.3,shrink=.42,cell=(9.4,8.),
               storey=.56,pitch=.42,haze=(.04,.44),paint=60.)
town.hill(3.,31.,15.,3.3,26.)  # the almond-shaped hill of the old town


def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def suelo(x, d):
    """The square climbs with the hill. East of it the Plaza Nueva was levelled."""
    return town.ground(x,d)*(1-suave((x-4.4)/1.4)*(1-suave((d-4.)/3.6)))


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def vano(f, u, y, z, w, h, trim='Recercado', fine=1, glass=None):
    """A window in the wall v = y."""
    quad(f,u,y-.012,z-.03,w+.08,h+.07,trim)
    quad(f,u,y-.022,z,w,h,glass or azar.choice(panes))
    if fine > 1:
        f.block(u,y-.04,z+h+.055,w+.13,.08,.045,trim)
        f.block(u,y-.028,z+h/2,.022,.014,h,'Madera blanca')
        f.block(u,y-.028,z+.68*h,w,.014,.022,'Madera blanca')


def balcon(f, u, y, z, w, h=.24, out=.15):
    """A slab with an iron railing."""
    f.block(u,y-out/2,z-.02,w,out,.04,'Recercado')
    f.block(u,y-out+.01,z+h,w,.02,.02,'Hierro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        quad(f,u+w*(i/n-.5),y-out+.01,z,.012,h,'Hierro')
    for s in (-1,1):
        f.block(u+s*w/2,y-out/2,z+h,.018,out,.02,'Hierro')


def mirador(f, u, y, z, w, s, levels, out=.19):
    """A stack of white glazed balconies in front of the wall v = y, one per floor of height s."""
    n = max(2,round(w/.165))
    f.block(u,y-out/2,z+levels*s/2,w,out,levels*s,'Madera blanca')
    for j in range(levels):
        low, glass = z+j*s, azar.choice(('cool','cool','smoke','cool','curtain','honey','cool'))
        for i in range(n):
            a = u+((i+.5)/n-.5)*(w-.03)
            quad(f,a,y-out-.008,low+.27*s,(w-.03)/n-.03,.45*s,glass)
            quad(f,a,y-out-.008,low+.76*s,(w-.03)/n-.03,.13*s,glass)
        for k in (-1,1):
            a = u+k*(w/2+.008)
            f.face([(a,y-out/2-k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.27*s),(a,y-out/2+k*.33*out,low+.89*s),(a,y-out/2-k*.33*out,low+.89*s)],glass)
        f.block(u,y-out/2-.01,low,w+.05,out+.03,.035,'Recercado')
    f.block(u,y-out/2-.02,z+levels*s+.015,w+.09,out+.07,.05,'Recercado')


def tejado(q, w, l, h, rise, m, wall, over=.11, verge=.03, trim='Recercado'):
    """A gabled roof around the middle of the house, with its ridge along u."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-.05),(s*A,-s*B,e-.05),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.05),(s*A,0,top-.05),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)


def copete(q, w, l, h, rise, m, over=.11, u=0., v=0.):
    """A hipped roof."""
    W, L, e = w+2*over, l+2*over, max(.03,(max(w,l)-min(w,l)))
    top = (e,.03) if w > l else (.03,e)
    frieze(q,u,v,[(h-.05,W,L),(h,W,L),(h+rise,*top)],m)


def chimenea(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,azar.choice(('Revoco blanco','Ladrillo rojo','Revoco crema')))
    q.block(u,v,z1,w*1.3,w*1.55,.045,'Granito gris')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'Teja')


city_bond(surface('Ladrillo rojo','b1624a',.76,texture=('8a4534',(2.4,2.6,2.9),.013)))
planes = {2:('mb','bm','gg','bb','mm'), 3:('bmb','mbm','ggg','bgb','bmb'), 4:('mbbm','bmmb','gbbg','bggb'),
          5:('mbbbm','bmbmb','gbbbg','bbgbb'), 6:('mbbbbm','bmbbmb','gbbbbg')}


def fachada(f, w, y, floors, s, plan, r, trim='Recercado', fine=2, shop=True):
    """One letter per bay: g gallery, m glazed stack, b balcony, v window. Shops below."""
    n = len(plan)
    t = w/n
    tono = r.choice(('Lona','Lona roja','Boj','Lona'))
    for i in range(n):
        u = (i+.5)*t-w/2
        if shop:
            quad(f,u,y-.012,.03,.8*t,.8*s,r.choice(('Hierro','Madera','Hierro')))
            quad(f,u,y-.022,.07*s,.7*t,.66*s,r.choice(('honey','cool','smoke','cool','amber')))
            if r.random() < .4:
                f.face([(u-.4*t,y-.01,.95*s),(u-.4*t,y-.3,.76*s),(u+.4*t,y-.3,.76*s),(u+.4*t,y-.01,.95*s)],tono)
        else:
            vano(f,u,y,.2*s,.34*t,.56*s,trim)
    f.block(0,y-.02,s,w,.05,.05,trim)
    i = 0
    while i < n:
        k = i+1
        while plan[i] == 'g' and k < n and plan[k] == 'g':
            k += 1
        u, wide = ((i+k)/2*t-w/2), (k-i)*t
        if plan[i] in 'gm':
            mirador(f,u,y,1.08*s,wide-.1 if plan[i] == 'g' else min(.78*t,.62),s*(floors-1.14)/(floors-1),floors-1)
        else:
            for j in range(1,floors):
                vano(f,u,y,(j+.16)*s,min(.42*t,.27),.62*s,trim,fine)
                if plan[i] == 'b' and fine > 1:
                    balcon(f,u,y,(j+.14)*s,.68*t,.24,.15 if j < floors-1 else .11)
        i = k


def casa(p, x, d, z, w, l, turn, floors, wall, roof, plan, r, *, s=.56, rear=None, flank=(), hip=False, stacks=1, fine=2, shop=True, rise=None):
    """A house, w x l around (x, d), whose front looks towards -v. flank lists side walls on a street, -1 left and 1 right."""
    q, h = Plot(p,x,d,z,turn), floors*s
    trim = 'Recercado' if wall != 'Revoco blanco' else 'Revoco piedra'
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    c, e = cos(turn), sin(turn)
    if c > .04:
        fachada(q,w,-l/2,floors,s,plan,r,trim,fine,shop)
    if -c > .04:
        f = Plot(q,0,0,0,pi)
        fachada(f,w,-l/2,floors,s,rear or r.choice(('vgv','gvg','vvv','vgv')),r,trim,1,False)
    for side,facing in ((1,-e),(-1,e)):
        if side in flank and facing > .04:
            f = Plot(q,0,0,0,side*pi/2)
            fachada(f,l,-w/2,floors,s,r.choice(('bmb','gvg','bgb') if l > 1.7 else ('mb','gg')),r,trim,fine,shop)
        elif facing > .04 and fine:
            f = Plot(q,0,0,0,side*pi/2)
            quad(f,0,-w/2-.006,0,l,h,'Medianera')
            if fine < 2 and facing > .6:
                for j in range(1,floors):
                    if r.random() < .6:
                        vano(f,r.choice((-.27,.27))*l,-w/2-.004,(j+.25)*s,.17,.27)
    q.block(0,0,h-.035,w+.05,l+.12,.07,trim)
    rise = rise or .2*l
    if hip:
        copete(q,w,l,h,rise,roof)
    else:
        tejado(q,w,l,h,rise,roof,wall)
        if fine > 1 and r.random() < .5:
            k = 2*rise/l
            for u in ((-.25*w,.25*w) if w > 1.9 and r.random() < .6 else (0.,)):
                v = -.3*l
                b = h+k*(v+l/2)
                q.block(u,v+.14,b+.13,.34,.34,.34,'Madera blanca')
                quad(q,u,v-.035,b+.03,.24,.2,r.choice(('cool','smoke','honey')))
                q.face([(u-.21,v-.06,b+.3),(u+.21,v-.06,b+.3),(u+.21,v+.5,b+.42),(u-.21,v+.5,b+.42)],roof)
    for i in range(stacks):
        chimenea(q,(.3 if i else -.33)*w*r.uniform(.75,1.05),r.uniform(.1,.24)*l,h+.1,h+rise+r.uniform(.2,.4))


def hilera(p, seed, a, b, widths, *, l=2.4, floors=(4,5,5), s=.56, flank=(0,0), tones=revocos, plans=None, fine=2, hips=.1, gap=0., ground=suelo):
    """Terraced houses from a to b with their fronts to the right of the way."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    cuts = [0.]
    while cuts[-1] < L-.75*widths[1]:
        cuts.append(cuts[-1]+r.uniform(*widths))
    cuts = [c*L/cuts[-1] for c in cuts]
    tone, roof = None, None
    for i,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        m, w = (lo+hi)/2, hi-lo
        tone, roof = r.choice([v for v in tones if v != tone]), r.choice([v for v in tejas if v != roof])
        deep, o = l*r.uniform(.93,1.06), r.uniform(0.,.08)
        x, d = a[0]+m*cos(t)-(deep/2+o)*sin(t), a[1]+m*sin(t)+(deep/2+o)*cos(t)
        if r.random() < gap or not plots.fits(x,d,.86*w,.86*deep,t):
            continue
        plots.reserve(x,d,w,deep,t,fixed=True)
        ends = tuple(k for k,on in ((-1,flank[0] and i == 0),(1,flank[1] and i == len(cuts)-2)) if on)
        n = max(2,min(6,round(w/.62)))
        casa(p,x,d,ground(x+deep/2*sin(t),d-deep/2*cos(t)),w-.02,deep,t,r.choice(floors),tone,roof,r.choice((plans or planes)[n]),r,s=s,flank=ends,
             fine=fine,hip=bool(ends) or r.random() < hips,stacks=r.choice((1,1,2)))


def manzana(name, seed, corners, widths=(1.7,2.5), *, l=2.5, sides=(0,1,2,3), **look):
    """A block of houses round a courtyard. The corners run anticlockwise from the near left."""
    p = city_parts()
    for i in sides:
        a, b = corners[i], corners[(i+1)%4]
        k = l/hypot(b[0]-a[0],b[1]-a[1])
        hilera(p,seed+i,(a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1])) if i%2 else a,
               (b[0]-k*(b[0]-a[0]),b[1]-k*(b[1]-a[1])) if i%2 else b,widths,l=l,flank=(1,1) if i%2 == 0 else (0,0),**look)
    p.draw(name,0,0,0)


group('09  •  La cuesta')
p = city_parts()
xs = [-34.,-28.,-24.,-20.]+[-17.+1.5*i for i in range(26)]+[24.,28.,34.]
ds = [-68.+5.*i for i in range(9)]+[-25.8,-22.8]+[-20.+1.5*i for i in range(22)]+[15.+3.*i for i in range(16)]
for a,b in zip(xs,xs[1:]):
    for c,e in zip(ds,ds[1:]):
        p.face([(x,d,suelo(x,d)-.03) for x,d in ((a,c),(b,c),(b,e),(a,e))],'Losa' if -14. <= a < 20.5 and -25.9 < c < -12. else 'Adoquín')
p.draw('Road bed',0,0,0)
# The square itself: granite between the steps of the cafés on the west and the Plaza Nueva on the east.
oeste = [(-52.,-62.),(-46.,-8.),(3.,52.),(12.,56.)]
def borde(n):
    """The foot of the western houses at northing n."""
    for (a,b),(c,e) in zip(oeste,oeste[1:]):
        if n <= e:
            return a+(c-a)*(n-b)/(e-b)
    return oeste[-1][0]
p = city_parts()
filas = sorted({-60.+11.6*i+k for i in range(11) for k in (0.,.9)} | {-60.+11.6*i+6.2 for i in range(10)})
cortes = sorted({i/8+k for i in range(1,8) for k in (-.006,.006)} | {i/8+.0625 for i in range(8)} | {0.,1.})
for n0,n1 in zip(filas,filas[1:]):
    for t0,t1 in zip(cortes,cortes[1:]):
        quadro = [(borde(n)*(1-t)+37.*t,n) for n,t in ((n0,t0),(n0,t1),(n1,t1),(n1,t0))]
        p.face([(x,d,suelo(x,d)) for x,d in (at(*q) for q in quadro)],'Granito tostado' if n1-n0 < 1. or t1-t0 < .02 else 'Granito rubio')
p.draw('Plain',0,0,0)


group('10  •  San Miguel')


def ojiva(q, us, y, t, z0, z1, r, spring, m, *, half=None, steps=8, punta=0.):
    """A wall from z0 to z1 with openings of radius r at us. punta moves the centres of the arcs apart for a pointed arch."""
    half = half or (us[1]-us[0])/2
    for c in us:
        for s in (-1,1):
            q.block(c+s*(r+half)/2,y+t/2,(z0+z1)/2,half-r,t,z1-z0,m)
        way = []
        for i in range(steps+1):
            a = -cos(pi*i/steps)
            way.append((c+r*a,spring+r*sqrt(max(0.,(1+punta)**2-(abs(a)+punta)**2))))
        for (a,e),(b,g) in zip(way,way[1:]):
            q.face([(a,y,e),(b,y,g),(b,y,z1),(a,y,z1)],m)
            q.face([(a,y+t,e),(b,y+t,g),(b,y,g),(a,y,e)],m)
        q.face([(c-r,y,z1),(c+r,y,z1),(c+r,y+t,z1),(c-r,y+t,z1)],m)


def lanceta(f, u, y, z, w, h, m='smoke', trim='Sillería clara'):
    """A pointed window in the wall v = y."""
    def shape(k, o):
        half, spring = w/2+k, z+.62*h
        side = [(half*(1-t*t),spring+(.38*h+k)*sin(pi/2*t)) for t in (0.,.35,.7)]
        f.face([(u+a,y-o,b) for a,b in [(-half,z-k),(half,z-k)]+side+[(0,z+h+k)]+[(-a,b) for a,b in side[::-1]]],m if not k else trim)
    shape(.045,.012)
    shape(0.,.022)
    f.block(u,y-.026,z+.45*h,.02,.012,.9*h,trim)


def bola(q, u, v, z, r=.07, m='Sillería clara'):
    q.block(u,v,z+.7*r,1.7*r,1.7*r,1.4*r,m)
    lathe(q,u,v,[(z+1.3*r,.4*r),(z+1.8*r,.95*r),(z+2.5*r,r),(z+3.2*r,.6*r),(z+3.5*r,.1*r)],m,7)


def esfera(f, y, z, r):
    """A clock face at twenty past eight."""
    ring = [(cos(2*pi*i/20),sin(2*pi*i/20)) for i in range(20)]
    f.face([(1.2*r*a,y-.02,z+1.2*r*b) for a,b in ring],'Sillería clara')
    f.face([(1.03*r*a,y-.03,z+1.03*r*b) for a,b in ring],'Hierro')
    f.face([(.96*r*a,y-.038,z+.96*r*b) for a,b in ring],'Esfera')
    def hand(a, lo, hi, t):
        f.face([(r*(l*cos(a)-s*t*sin(a)),y-.046,z+r*(l*sin(a)+s*t*cos(a))) for l,s in ((lo,-1),(hi,-1),(hi,1),(lo,1))],'Hierro')
    for i in range(12):
        hand(pi*i/6,.74,.9,.04)
    hand(pi/2-2*pi*(8+1/3)/12,-.12,.54,.07)
    hand(pi/2-2*pi/3,-.12,.8,.05)


def remate(t, z, k, stone='Sillería gris', cap='Plomo'):
    """The baroque crown that San Miguel and San Pedro share: a drum, a dome and a six-sided lantern."""
    lathe(t,0,0,[(z,.62*k),(z+.52*k,.62*k),(z+.55*k,.7*k),(z+.64*k,.7*k)],stone,8,pi/8)
    for i in range(8):
        f = Plot(t,0,0,0,i*pi/4)
        arch(f,0,-.58*k,z+.1*k,.2*k,.34*k,.1*k,'reveal' if i%2 else 'smoke',6)
    dome = [(.64,.64),(.74,.64),(.92,.58),(1.08,.47),(1.2,.33),(1.28,.22)]
    lathe(t,0,0,[(z+a*k,b*k) for a,b in dome],cap,8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        for (e,b),(g,c) in zip(dome,dome[1:]):
            t.tube((b*k*cos(a),b*k*sin(a),z+e*k),(c*k*cos(a),c*k*sin(a),z+g*k),.028*k,stone,n=4)
    lathe(t,0,0,[(z+1.27*k,.23*k),(z+1.33*k,.23*k),(z+1.34*k,.16*k),(z+1.72*k,.16*k),(z+1.74*k,.23*k),(z+1.8*k,.23*k)],stone,6)
    for i in range(6):
        Plot(t,0,0,0,i*pi/3+pi/6).face([(-.045*k,-.142*k,z+1.4*k),(.045*k,-.142*k,z+1.4*k),(.045*k,-.142*k,z+1.68*k),(-.045*k,-.142*k,z+1.68*k)],'reveal')
    lathe(t,0,0,[(z+1.8*k,.2*k),(z+1.92*k,.13*k),(z+2.04*k,.04*k)],cap,6)
    lathe(t,0,0,[(z+2.02*k,.03*k),(z+2.07*k,.07*k),(z+2.13*k,.07*k),(z+2.18*k,.02*k)],'Dorado',6)
    t.block(0,0,z+2.36*k,.022*k,.022*k,.4*k,'Hierro')
    t.block(0,0,z+2.42*k,.18*k,.022*k,.022*k,'Hierro')


def torre(t, side, z1, z2, k, stone='Sillería', clock=True):
    """A square church tower: plain shaft to z1, belfry to z2, balustrade and crown."""
    a, w = side/2, .15*side
    t.block(0,0,z1/2,side,side,z1,stone)
    t.block(0,0,.12,side+.1,side+.1,.24,'Sillería clara')
    for z in (.36*z1,.7*z1,z1):
        t.block(0,0,z,side+.09,side+.09,.07,'Sillería clara')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        for s in (-1,1):
            f.block(s*(a-w/2),-a-.012,z1/2,w,.03,z1,'Sillería clara')
        quad(f,0,-a-.008,.48*z1,.12*side,.13*z1,'reveal')
        if clock:
            esfera(f,-a,.855*z1,.2*side)
        ojiva(f,(-.235*side,.235*side),-a+.02,.16*side,z1,z2,.13*side,z1+.55*(z2-z1),stone,half=.235*side)
        f.block(0,-a-.01,z1+.55*(z2-z1),side+.05,.05,.05,'Sillería clara')
        for u in (-.235*side,.235*side):
            lathe(f,u,-a+.1*side,[(z1+.3*(z2-z1),.085*side),(z1+.36*(z2-z1),.075*side),(z1+.56*(z2-z1),.05*side),(z1+.62*(z2-z1),.015*side)],'Bronce',8)
        n = 9
        f.block(0,-a-.03,z2+.36,side+.1,.06,.045,'Sillería clara')
        for j in range(n):
            f.vertical(((j+.5)/n-.5)*side,-a-.03,z2+.14,z2+.35,.026,'Sillería clara',n=5)
        bola(f,-a-.03,-a-.03,z2+.14,.075)
    t.block(0,0,(z1+z2)/2,.55*side,.55*side,z2-z1,'reveal')
    frieze(t,0,0,[(z2-.02,side+.02,side+.02),(z2+.04,side+.08,side+.08),(z2+.08,side+.26,side+.26),(z2+.15,side+.26,side+.26)],'Sillería clara')
    remate(t,z2+.14,k,)


atrio = 2.3
iglesia = Plot(None,*at(38.,66.),atrio,norte)


def san_miguel(q):
    S, C = 'Sillería', 'Sillería clara'
    q.block(.1,3.1,1.35,8.2,4.2,3.3,S)
    q.block(.1,3.1,-1.1,8.26,4.26,1.8,'Mampostería')
    q.block(2.6,.42,-1.1,2.16,1.22,1.8,'Mampostería')
    copete(q,8.2,4.2,3.02,.98,'Teja vieja',.14,.1,3.1)
    q.block(.1,3.1,2.96,8.34,4.34,.1,C)
    for u in (-2.35,-1.5,1.5,2.35,3.2,4.1):
        q.block(u,.93,1.3,.2,.3,2.6,C)
        frieze(q,u,.93,[(2.6,.2,.3),(2.78,.2,.02)],S)
    for u in (-1.92,1.92,2.78,3.66):
        lanceta(q,u,1.,1.75,.34,.92,'curtain')
    # The apse towards the Plaza del Machete.
    foot = [(4.2,1.5),(5.15,2.),(5.6,3.1),(5.15,4.2),(4.2,4.7)]
    rings(q,[[(u,v,z) for u,v in foot] for z in (-.2,2.7)],S)
    rings(q,[[(4.15,1.44,z),(5.2,1.95,z),(5.67,3.1,z),(5.2,4.25,z),(4.15,4.76,z)] for z in (-2.,-.2)],'Mampostería')
    rings(q,[[(4.15,1.35,z),(5.27,1.9,z),(5.77,3.1,z),(5.27,4.3,z),(4.15,4.85,z)] for z in (2.7,2.78)],C)
    for (a,b),(c,e) in zip(foot,foot[1:]):
        q.face([(a+.1*(a-4.),b,2.78),(c+.1*(c-4.),e,2.78),(3.,3.1,3.8)],'Teja vieja')
    f = Plot(q,4.675,1.75,0.,atan2(.5,.95))
    lanceta(f,0,0,1.,.26,1.2,'curtain')
    # West front on Calle Correría.
    f = Plot(q,-4.,3.6,0.,-pi/2)
    lanceta(f,-.2,0,1.5,.5,1.1,'curtain')
    # The porch with its twin arches. The Virgen Blanca stands in a jasper niche on the pier between them.
    q.face([(-1.4,.98,-.02),(1.4,.98,-.02),(1.4,.98,2.1),(-1.4,.98,2.1)],'Sillería gris')
    ojiva(q,(-.67,.67),-.12,.3,0.,2.08,.5,1.02,S,half=.67,steps=12,punta=.3)
    for s in (-1,1):
        q.block(s*1.38,.44,1.04,.14,1.12,2.08,S)
        q.block(s*1.36,-.16,1.04,.2,.16,2.08,C)
        for k in (.5,.58,.66):
            for i in range(12):
                a, b = (-cos(pi*j/12) for j in (i,i+1))
                y, z = -.13-.02*(k-.5)/.08, [1.02+k*sqrt(max(0.,1.69-(abs(t)+.3)**2)) for t in (a,b)]
                if k == .5:
                    q.tube((s*.67+k*a,-.14,z[0]),(s*.67+k*b,-.14,z[1]),.03,C,n=4)
        # Carved door behind the arch, with candles at night.
        if s < 0:
            arch(q,.0,.97,.0,.95,1.5,.45,'Sillería clara',10)
            arch(q,.0,.96,.0,.66,1.2,.33,'Madera',10)
            arch(q,.0,.955,.78,.6,.4,.3,'honey',10)
    q.block(0,.44,2.12,2.9,1.24,.1,C)
    q.face([(-1.45,-.2,2.17),(1.45,-.2,2.17),(1.45,.98,2.5),(-1.45,.98,2.5)],'Teja')
    q.block(0,-.2,2.2,2.96,.1,.12,C)
    for u in (-1.42,0.,1.42):
        bola(q,u,-.2,2.24,.06)
    q.block(0,-.2,1.12,.36,.16,1.02,'Jaspe')
    q.block(0,-.29,.62,.46,.1,.07,C)
    q.block(0,-.29,1.62,.46,.1,.06,C)
    polygon(q,[(-.24,1.65),(.24,1.65),(0,1.84)],-.33,.1,C)
    arch(q,0,-.285,.68,.25,.86,.125,'Nicho',8)
    lathe(q,0,-.32,[(.7,.075),(.86,.07),(1.06,.05),(1.18,.065),(1.26,.03)],'Mármol',8)
    lathe(q,0,-.32,[(1.25,.03),(1.29,.04),(1.35,.04),(1.38,.03)],'Mármol',7)
    lathe(q,0,-.32,[(1.37,.045),(1.42,.055),(1.43,.02)],'Dorado',7)
    # Sacristy on the right, chapel between the porch and the tower.
    q.block(2.6,.42,.8,2.1,1.16,2.2,S)
    q.block(2.6,.42,1.9,2.2,1.26,.07,C)
    q.face([(1.5,-.24,1.93),(3.72,-.24,1.93),(3.72,1.,2.36),(1.5,1.,2.36)],'Teja')
    for u in (1.95,2.6,3.25):
        for z,h in ((.35,.34),(1.12,.46)):
            vano(q,u,-.16,z,.22,h,C,2,'cool')
    q.block(-2.,.6,.7,1.2,.84,2.,S)
    q.face([(-2.62,.14,1.7),(-1.38,.14,1.7),(-1.38,1.,2.1),(-2.62,1.,2.1)],'Teja')
    lanceta(q,-2.,.18,.55,.26,.8,'smoke')
    torre(Plot(q,-3.32,1.2),1.62,4.05,5.2,1.)


surface('Jaspe','7b4a3b',.35,texture=('54302a',(5.,5.,7.),.004))
surface('Nicho','31598f',.4,glow=.25)
p = city_parts()
san_miguel(Plot(p,*iglesia.at,norte))
p.draw('San Miguel',0,0,0)
plots.reserve(*iglesia.point(.6,2.5)[:2],10.4,5.8,norte,fixed=True)

p = city_parts()
q = Plot(p,*iglesia.at,norte)
# The terrace in front of the porch, with its stairs down to the square.
def losa(u0, u1, v0, v1, z, m):
    q.face([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],m)
def antepecho(a, b, z=0., h=.3):
    """A balustrade between two points (u, v) of the plan."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    f = Plot(q,*a,z,atan2(b[1]-a[1],b[0]-a[0]))
    f.block(L/2,0,.03,L,.12,.06,'Sillería clara')
    f.block(L/2,0,h,L,.12,.05,'Sillería clara')
    for i in range(max(1,round(L/.1))):
        f.vertical((i+.5)*L/max(1,round(L/.1)),0,.05,h-.02,.028,'Sillería clara',n=5)
    f.block(L,0,.18,.15,.15,.42,'Sillería clara')
q.block(-.8,-.5,-.62,7.4,2.6,1.24,'Mampostería')
losa(-4.5,2.9,-1.8,.8,.004,'Granito tostado')
for i in range(10):
    q.block(0,-1.8-.13*(i+.5),-.5-.075*i,2.7,.13,1.,'Fontecha')
for s in (-1,1):
    q.block(s*1.43,-2.4,-.55,.16,1.3,.8,'Sillería')
antepecho((-4.45,.3),(-4.45,-1.74))
antepecho((-4.45,-1.74),(-1.45,-1.74))
antepecho((2.85,-1.74),(1.45,-1.74))
antepecho((2.85,-.3),(2.85,-1.74))
p.draw('Balconada',0,0,0)


group('11  •  Monumento a la Batalla')


def figura(q, u, v, w, h, m='Bronce', arm=0., lean=0.):
    """A standing figure, h high, that may raise an arm to one side."""
    lathe(q,u,v,[(w,.14*h),(w+.14*h,.12*h),(w+.46*h,.095*h),(w+.6*h,.13*h),(w+.77*h,.125*h),(w+.83*h,.05*h)],m,6)
    lathe(q,u+.04*h*lean,v,[(w+.81*h,.04*h),(w+.87*h,.075*h),(w+.94*h,.075*h),(w+h,.02*h)],m,6)
    if arm:
        q.tube((u,v,w+.74*h),(u+.27*h*arm,v-.1*h,w+1.02*h),.04*h,m,.025*h,n=4)


def jinete(q, w, k, m, paso=1.):
    """A rider coming towards the viewer, the horse one unit long."""
    def tubo(a, b, r, e):
        q.tube([k*c+o for c,o in zip(a,(0,0,w))],[k*c+o for c,o in zip(b,(0,0,w))],k*r,m,k*e,n=6)
    tubo((0,-.26,.62),(0,.28,.6),.15,.16)
    tubo((0,-.3,.66),(0,-.5,.98),.12,.075)
    tubo((0,-.5,1.),(0,-.7,.84),.075,.045)
    tubo((0,.36,.66),(0,.52,.3),.05,.025)
    for s in (-1,1):
        lift = .22 if s == paso else 0.
        tubo((s*.09,-.28,.55),(s*.1,-.34-lift,.3+.5*lift),.055,.035)
        tubo((s*.1,-.34-lift,.3+.5*lift),(s*.1,-.28-.4*lift,1.1*lift),.035,.03)
        tubo((s*.1,.3,.55),(s*.11,.38,.28),.07,.035)
        tubo((s*.11,.38,.28),(s*.11,.3,0.),.035,.03)
        tubo((s*.05,.02,.86),(s*.19,-.1,.5),.06,.04)
    lathe(q,0,.02*k,[(w+.72*k,.11*k),(w+.9*k,.1*k),(w+1.1*k,.14*k),(w+1.17*k,.05*k),(w+1.2*k,.075*k),(w+1.3*k,.07*k),(w+1.34*k,.15*k),(w+1.38*k,.05*k)],m,7)
    tubo((.1,0,1.08),(.3,-.2,1.32),.045,.03)


def monumento(q):
    F, B = 'Fontecha', 'Bronce'
    for i,w in enumerate((2.5,2.16,1.84)):
        frieze(q,0,0,[(-.4+.4*(i > 0)+.085*i,w,w),(.05+.085*i,w,w),(.085+.085*i,w-.07,w-.07)],F)
    frieze(q,0,0,[(.25,1.34,1.34),(.36,1.34,1.34),(.42,1.18,1.18),(1.18,1.,1.),(1.24,1.16,1.16),(1.34,1.16,1.16)],F)
    r = Random(1813)
    # Stone below: the townspeople around General Álava, the convoy on the flanks.
    for a in range(4):
        f = Plot(q,0,0,0,a*pi/2)
        for i in range(6):
            u = (i-2.5)*.21
            if a or abs(u) > .3:
                figura(f,u,-.66-.1*(i%2),.26,r.uniform(.42,.5),F,r.choice((0,0,1,-1)),r.uniform(-1,1))
        f.block(0,-.55,.62,.42,.1,.4,F)
    jinete(Plot(q,0,-.72),.26,.52,F)
    # Bronze above: Wellington and the allied troops.
    frieze(q,0,0,[(1.34,.8,.8),(1.9,.56,.56),(1.98,.68,.68),(2.04,.68,.68)],F)
    for a in range(4):
        f = Plot(q,0,0,0,a*pi/2)
        for i in range(5):
            u = (i-2)*.21
            if a or abs(u) > .3:
                figura(f,u,-.44-.08*(i%2),1.34,r.uniform(.4,.48),B,r.choice((0,1,-1)),r.uniform(-1,1))
        for u in (-.34,.3):
            f.tube((u,-.46,1.6),(u+.1,-.52,2.02),.012,B,n=4)
    jinete(Plot(q,0,-.46),1.34,.5,B,-1.)
    # Victory with the flag, the lion at her feet.
    lathe(q,0,0,[(2.04,.34),(2.2,.27),(2.32,.16)],B,8)
    figura(q,-.24,-.12,2.06,.4,B,0)
    figura(q,.23,-.14,2.1,.4,B,1)
    q.tube((-.05,-.32,2.13),(.24,-.29,2.15),.075,B,.06,n=6)
    q.tube((-.08,-.34,2.17),(-.15,-.4,2.22),.075,B,.045,n=6)
    lathe(q,0,0,[(2.3,.15),(2.42,.12),(2.72,.075),(2.8,.115),(2.94,.12),(3.,.045)],B,8)
    lathe(q,.01,-.01,[(2.98,.04),(3.03,.07),(3.1,.07),(3.15,.02)],B,7)
    for s in (-1,1):
        q.tube((s*.05,.03,2.88),(s*.34,.1,3.2),.034,B,.016,n=5)
        for j,(a,l) in enumerate(((1.08,.5),(.92,.52),(.74,.5),(.54,.45),(.32,.38),(.08,.3))):
            u, z = .05+.05*(5-j), 2.86+.055*(5-j)
            e = (u+l*cos(a),z+l*sin(a))
            n = (-.054*sin(a),.054*cos(a))
            blade = [(s*(u-n[0]),z-n[1]),(s*(e[0]-.4*n[0]),e[1]-.4*n[1]),(s*(e[0]+.4*n[0]),e[1]+.4*n[1]),(s*(u+n[0]),z+n[1])]
            y = .08+.012*j
            q.face([(x,y,w) for x,w in blade[::s]],B)
            q.face([(x,y+.008,w) for x,w in blade[::-s]],B)
    q.tube((.08,0,2.9),(.3,-.16,3.06),.03,B,.02,n=4)
    q.tube((-.08,0,2.9),(-.24,-.16,2.84),.03,B,.02,n=4)
    q.tube((-.24,-.16,2.4),(-.24,-.16,3.56),.014,B,n=5)
    for y,o in ((-.17,1),(-.155,-1)):
        q.face([(-.24,y,3.52),(-.24,y,3.26),(-.4,y+.03,3.2),(-.56,y-.02,3.22),(-.56,y-.02,3.46),(-.4,y+.03,3.46)][::o],B)


p = city_parts()
x, d = at(0,0)
monumento(Plot(p,x,d,suelo(x,d)+.06,norte))
p.draw('Monumento a la Batalla de Vitoria',0,0,0)
plots.reserve(x,d,2.9,2.9,norte,fixed=True)


group('12  •  Casas de la plaza')
# White glass on the western side, broken by the mouths of the three medieval streets.
galerias = {2:('gg','mm','gg'), 3:('ggg','gbg','mbm','bgg'), 4:('gggg','gbbg','mggm'), 5:('ggbgg','gbbbg'), 6:('ggbbgg','gbbbbg')}
claros = ('Revoco blanco','Revoco crema','Revoco piedra','Revoco blanco','Revoco amarillo')
(x0,d0), (x1,d1) = lado = at(-44.,-8.), at(3.,52.)
tramo, rumbo_w = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
def frente(s, o=0.):
    """Point s along the western building line, o metres out on the square."""
    return lado[0][0]+s*cos(rumbo_w)+o*sin(rumbo_w), lado[0][1]+s*sin(rumbo_w)-o*cos(rumbo_w)
p = city_parts()
hilera(p,21,frente(.6),frente(.47*tramo-.1),(1.6,2.),l=2.3,floors=(5,5,6),flank=(1,1),tones=claros,plans=galerias,hips=0.)
hilera(p,28,frente(.47*tramo+.85),frente(tramo-.7),(1.6,2.),l=2.3,floors=(5,5,5),flank=(1,1),tones=claros,plans=galerias,hips=0.)
p.draw('Casas de la Correría y la Zapatería',0,0,0)
p = city_parts()
c, e = at(-50.,-50.), at(-46.,-14.)
hilera(p,33,(c[0]-7.4,c[1]-1.05),c,(1.7,2.2),l=2.5,floors=(4,5),flank=(1,1),tones=claros,plans=galerias,hips=0.)
hilera(p,37,(c[0]+.35,c[1]+2.6),(e[0]+.1,e[1]),(1.7,2.),l=2.4,floors=(5,),flank=(0,1),tones=claros,plans=galerias,hips=0.)
p.draw('Casas del Prado',0,0,0)


group('13  •  Plaza Nueva')
H, h, alto = 45.*K, 30.5*K, 2.02
nueva = Plot(None,*at(82.,-11.),.06,norte)


def lienzo(f, a, b, y, *, porticos, glazed=0., fine=2, r=azar):
    """One long front of Olaguíbel's square: an arcade or shops, then two storeys between pilasters."""
    n = round((b-a)/.62)
    t = (b-a)/n
    for i in range(n):
        u = a+(i+.5)*t
        if porticos:
            arch(f,u,y-.012,.02,.66*t,.72,.33*t,'reveal' if i%3 else 'honey',8)
            archivolt(f,u,y-.03,.74-.33*t,.33*t,.33*t,.05,.03,'Sillería clara',8)
        else:
            quad(f,u,y-.012,.04,.62*t,.6,r.choice(('honey','smoke','cool','Hierro')))
        if glazed and r.random() < glazed:
            mirador(f,u,y,.86,.8*t,.52,2)
        else:
            vano(f,u,y,.98,.36*t,.42,'Sillería clara',fine)
            vano(f,u,y,1.52,.34*t,.28,'Sillería clara',1)
            if fine > 1:
                balcon(f,u,y,.95,.66*t,.2,.12)
        f.block(a+i*t,y-.02,1.38,.07,.05,1.12,'Sillería clara')
    for z,k in ((.82,.06),(1.44,.035),(alto-.05,.1)):
        f.block((a+b)/2,y-.025,z,b-a+.05,.06+k*.3,k,'Sillería clara')


def plaza_nueva(q):
    m, deep = (H+h)/2, H-h
    for a in range(4):
        f = Plot(q,0,0,0,a*pi/2)
        f.block(0,-m,alto/2-.2,2*H,deep,alto+.4,'Revoco amarillo' if a%2 else 'Revoco crema')
        lienzo(f,-H,H,-H,porticos=False,glazed={0:.4,3:.75}.get(a,0.),fine=2 if a in (0,3) else 1)
        g = Plot(q,0,0,0,a*pi/2+pi)
        lienzo(g,-h,h,h,porticos=True,fine=2 if a in (2,1) else 1)
        o = .14
        f.face([(-H-o,-H-o,alto),(H+o,-H-o,alto),(m,-m,alto+.52),(-m,-m,alto+.52)],'Teja')
        f.face([(h-o,-h+o,alto),(-h+o,-h+o,alto),(-m,-m,alto+.52),(m,-m,alto+.52)],'Teja vieja')
        for i in range(5):
            chimenea(f,(i-2)*2.5+azar.uniform(-.5,.5),-m+azar.choice((-.4,.4)),alto+.15,alto+.8)
    q.face([(-h,-h,.012),(h,-h,.012),(h,h,.012),(-h,h,.012)],'Granito tostado')
    # The town hall in the middle of the north side.
    f = Plot(q,0,h)
    f.block(0,.02,alto/2+.05,3.1,.2,alto+.1,'Sillería')
    lienzo(f,-1.55,1.55,-.08,porticos=True)
    polygon(f,[(-1.7,alto+.08),(1.7,alto+.08),(0,alto+.62)],-.14,.3,'Sillería clara')
    f.face([(.17*cos(pi*i/8),-.15,alto+.29+.17*sin(pi*i/8)) for i in range(16)],'Dorado')


p = city_parts()
q = Plot(p,*nueva.at,norte)
plaza_nueva(q)
for i,(u,colours) in enumerate(((-.5,('c8102e','ffffff','c8102e')),(0.,('aa151b','f1bf00','f1bf00','aa151b')),(.5,('21468b','21468b')))):
    x, d, z = q.point(u,h-.2,alto+.1)
    p.vertical(x,d,z,z+1.15,.014,'Hierro',n=5)
    tricolour('Bandera',x+.01,d,z+1.12,.46,colours,-.5+.06*i)
p.draw('Plaza Nueva',0,0,0)
plots.reserve(*nueva.at[:2],2*H+.4,2*H+.4,norte,fixed=True)


group('14  •  Los Arquillos')
p = city_parts()
q = Plot(p,*iglesia.point(6.2,-.2)[:2],0.,norte)
for i in range(4):
    u0, z = 4.1*i, 2.25-.34*i
    q.block(u0+2.05,1.4,z-1.1,4.1,2.6,2.2,'Mampostería')
    for j in range(5):
        arch(q,u0+.45+.8*j,.088,z-1.,.44,.72,.22,'reveal' if j%2 else 'smoke',8)
    ojiva(q,[u0+.41+.82*j for j in range(5)],.1,.2,z,z+.86,.29,z+.46,'Sillería clara',half=.41)
    q.face([(u0,.75,z),(u0+4.1,.75,z),(u0+4.1,.75,z+.86),(u0,.75,z+.86)],'Revoco crema')
    for j in range(5):
        arch(q,u0+.41+.82*j,.74,z,.4,.62,.2,azar.choice(('Madera','honey','smoke')),8)
    tone = ('Revoco crema','Revoco blanco','Revoco amarillo','Revoco rosa')[i]
    q.block(u0+2.05,1.4,z+1.42,4.08,2.6,1.14,tone)
    q.block(u0+2.05,1.4,z+.88,4.1,2.66,.07,'Recercado')
    for j in range(5):
        u = u0+.41+.82*j
        for k in (0,1):
            if j in (1,3) and i%2 == 0:
                continue
            vano(q,u,.1,z+1.02+.54*k,.26,.38,fine=2)
            balcon(q,u,.1,z+1.+.54*k,.5,.2,.12)
        if j in (1,3) and i%2 == 0:
            mirador(q,u,.1,z+.95,.56,.52,2)
    f = Plot(q,u0+2.05,1.4)
    tejado(f,4.08,2.6,z+1.99,.5,('Teja','Teja clara','Teja vieja','Teja')[i],tone)
    for k in (-1.2,.9):
        chimenea(f,k,.4,z+2.1,z+2.8)
p.draw('Los Arquillos',0,0,0)
plots.reserve(*q.point(8.2,1.4)[:2],16.6,3.,norte,fixed=True)


group('15  •  Ensanche')
def dato(d):
    """Middle of Calle Dato, the walk from the station to the square."""
    return .2-.135*(d+24.)
def cruce(d, x):
    return d+norte*x
manzanas = []
for name,seed,x0,x1,d0,d1,low in (
        ('Manzana de San Prudencio, poniente',100,-12.6,-1.5,-37.2,-26.2,(4,4,5)),
        ('Manzana de San Prudencio, levante',110,1.5,11.4,-36.8,-25.4,(4,4,5)),
        ('Manzana de Postas',120,14.,25.,-36.,-25.,(4,5,5)),
        ('Manzana de la Florida',190,-25.6,-15.2,-53.,-41.4,(4,4,5)),
        ('Manzana de General Álava, poniente',130,-12.4,-1.5,-52.8,-40.8,(4,5,5)),
        ('Manzana de General Álava, levante',140,1.5,12.,-52.4,-40.4,(5,5,5)),
        ('Manzana del Banco',150,14.6,25.6,-51.,-39.6,(4,5,5)),
        ('Manzana de San Antonio',200,-25.,-15.,-67.,-56.4,(4,5)),
        ('Manzana de Manuel Iradier, poniente',160,-12.4,-1.5,-68.,-56.2,(4,5,5)),
        ('Manzana de Manuel Iradier, levante',170,1.5,12.,-67.,-55.8,(4,5)),
        ('Manzana de la Independencia',180,14.6,24.,-66.,-54.6,(4,5))):
    esquinas = []
    for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1)):
        y = cruce(d,x)
        esquinas.append((x+dato(y),y))
    manzanas.append(esquinas)
    manzana(name,seed,esquinas,floors=low,s=.58)


def holgura(quad, o):
    """The same quadrilateral with every side moved out by o."""
    way = []
    for i in range(4):
        (a,b), (x,d), (c,e) = quad[i-1], quad[i], quad[(i+1)%4]
        u, v = (x-a)/hypot(x-a,d-b), (d-b)/hypot(x-a,d-b)
        s, t = (c-x)/hypot(c-x,e-d), (e-d)/hypot(c-x,e-d)
        n, m, k = v+t, -u-s, 1+v*t+u*s
        way.append((x+o*n/k,d+o*m/k))
    return way


def placa(p, quad, z0, z1, m, side='Bordillo'):
    p.face([(x,d,z1) for x,d in quad],m)
    for (a,b),(c,e) in zip(quad,quad[1:]+quad[:1]):
        p.face([(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)],side)


def torreon(p, x, d, floors, s=.58, r=.58, cap='Pizarra'):
    """A round corner of white glass under a slate dome."""
    z, h, w = suelo(x,d)-.02, floors*s, 2*r*sin(pi/8)
    lathe(p,x,d,[(z,r),(z+h,r),(z+h+.02,r+.1),(z+h+.1,r+.1),(z+h+.12,.9*r),(z+h+.5,.9*r),(z+h+.52,r+.05),(z+h+.58,r+.05)],'Madera blanca',8,pi/8)
    for i in range(8):
        f = Plot(p,x,d,z,i*pi/4)
        for j in range(floors):
            quad(f,0,-r*cos(pi/8)-.01,(j+.2)*s,.78*w,.62*s,azar.choice(('cool','smoke','cool','curtain','honey')) if j else 'honey')
            f.block(0,-r*cos(pi/8)-.012,(j+.08)*s,w,.03,.05,'Recercado')
            f.block(0,-r*cos(pi/8)-.018,(j+.5)*s,.03,.012,.62*s,'Madera blanca')
        quad(f,0,-.9*r*cos(pi/8)-.01,h+.2,.5*w,.24,'smoke' if i%2 else 'honey')
    lathe(p,x,d,[(z+h+.58,r),(z+h+.78,.92*r),(z+h+.98,.7*r),(z+h+1.14,.4*r),(z+h+1.2,.2*r)],cap,8,pi/8)
    lathe(p,x,d,[(z+h+1.18,.14),(z+h+1.38,.13),(z+h+1.4,.17),(z+h+1.52,.02),(z+h+1.8,.008)],'Plomo',8)


p = city_parts()
for i,c,o,floors in ((0,2,-.35,5),(1,3,.35,5),(1,0,.4,4),(4,2,-.4,5),(5,3,.4,5),(2,3,.4,5),(6,3,.4,5)):
    x, d = manzanas[i][c]
    torreon(p,x+o,d+(.35 if c == 0 else -.35),floors)
p.draw('Chaflanes',0,0,0)
p = city_parts()
for lote in manzanas:
    placa(p,holgura(lote,.44),-.06,.045,'Losa')
# Calle Dato belongs to walkers: a pale carpet with a darker band every few steps.
for i in range(22):
    y0 = -68.5+2.*i
    for y,w,m in ((y0,1.7,'Granito rubio'),(y0+1.7,.3,'Granito tostado')):
        p.face([(x+dato(q),q,.03) for x,q in ((-.98,cruce(y,-.98)),(.98,cruce(y,.98)),(.98,cruce(y+w,.98)),(-.98,cruce(y+w,-.98)))],m)
p.draw('Aceras',0,0,0)


group('16  •  La Florida y los bordes')
kiosko, parlamento, convento = (-15.1,-25.2), (-17.2,-32.6), (-18.6,-15.6)
p = city_parts()
p.face([(x,d,.0) for x,d in ((-27.,-40.4),(-13.9,-38.6),(-14.3,-21.4),(-27.,-23.2))],'Albero')
for i in range(6):
    a = pi/6+i*pi/3
    ring = [(r*cos(a+t),r*sin(a+t)) for r,ts in ((1.75,(-.38,0.,.38)),(4.2,(.44,.22,0.,-.22,-.44))) for t in ts]
    lote = [(kiosko[0]+u*.86-.2,kiosko[1]+v*.9,.03) for u,v in ring]
    if min(x for x,_,_ in lote) > -28. and max(x for x,_,_ in lote) < -11. and i in (1,2,3,4):
        p.face(lote,'Césped')
for lote in (((-27.,-39.9),(-19.2,-38.8),(-19.4,-34.9),(-27.,-36.)),((-18.4,-38.7),(-14.3,-38.1),(-14.5,-34.5),(-18.6,-34.8)),
             ((-27.,-30.6),(-20.8,-29.9),(-21.,-24.),(-27.,-24.8))):
    p.face([(x,d,.03) for x,d in lote],'Césped')
# The upper garden, between Calle Prado and the new cathedral.
p.face([(x,d,suelo(x,d)+.0) for x,d in ((-30.,-10.6),(-13.4,-8.2),(-13.4,-1.),(-30.,-3.))],'Albero')
p.face([(x,d,suelo(x,d)+.0) for x,d in ((-30.,-3.),(-13.4,-1.),(-13.8,6.),(-30.,6.))],'Albero')
for lote in (((-30.,-9.9),(-18.,-8.2),(-18.,-3.),(-30.,-4.6)),((-17.2,-8.1),(-13.7,-7.6),(-13.7,-2.6),(-17.2,-3.)),
             ((-30.,-2.4),(-18.,-1.),(-18.,5.4),(-30.,5.4)),((-17.2,-.9),(-13.8,-.4),(-14.,5.4),(-17.2,5.4))):
    p.face([(x,d,suelo(x,d)+.04) for x,d in lote],'Césped')
p.draw('Field',0,0,0)


def palacio(q):
    """The provincial institute of 1853, now the Basque Parliament."""
    q.block(0,1.2,.95,5.6,2.4,1.9,'Revoco crema')
    q.block(0,1.1,.95,1.9,2.6,2.1,'Sillería clara')
    for z,k in ((.1,.2),(.98,.07),(1.88,.1)):
        q.block(0,1.2,z,5.7,2.52,k,'Sillería clara')
    copete(q,5.6,2.4,1.93,.5,'Teja',.1,0,1.2)
    polygon(q,[(-1.05,2.),(1.05,2.),(0,2.5)],-.26,.5,'Sillería clara')
    for u in (-.75,-.27,.27,.75):
        q.vertical(u,-.3,.2,1.9,.085,'Fontecha',.07,n=10)
    q.block(0,-.3,.12,1.9,.4,.24,'Fontecha')
    q.block(0,-.3,1.95,1.9,.34,.12,'Fontecha')
    for i in range(9):
        u = (i-4)*.6
        if abs(u) > 1.:
            vano(q,u,0,.32,.24,.48,'Sillería clara',2)
            vano(q,u,0,1.2,.24,.46,'Sillería clara',2)
        else:
            quad(q,u,-.215,.3,.26,.7,'honey')
            quad(q,u,-.215,1.2,.24,.42,'cool')


def templete(q):
    """The iron bandstand of the park."""
    lathe(q,0,0,[(0.,.98),(.3,.98),(.34,1.02),(.36,.94)],'Sillería clara',8,pi/8)
    for i in range(8):
        a, b = pi/8+i*pi/4, pi/8+(i+1)*pi/4
        q.vertical(.86*cos(a),.86*sin(a),.34,1.42,.024,'Hierro',n=5)
        q.tube((.86*cos(a),.86*sin(a),.58),(.86*cos(b),.86*sin(b),.58),.014,'Hierro',n=4)
        q.tube((.86*cos(a),.86*sin(a),1.28),(.86*cos(b),.86*sin(b),1.28),.02,'Madera blanca',n=4)
    lathe(q,0,0,[(1.4,1.1),(1.45,1.1),(1.72,.5),(1.92,.2),(2.02,.05)],'Plomo',8,pi/8)
    lathe(q,0,0,[(2.,.04),(2.06,.06),(2.2,.01)],'Dorado',6)


def clarisas(q):
    """San Antonio, a plain Herreran church with a bell gable, and its walled garden."""
    q.block(0,1.7,1.15,5.2,2.2,2.3,'Mampostería')
    tejado(Plot(q,0,1.7),5.2,2.2,2.3,.62,'Teja vieja','Mampostería')
    q.block(2.9,1.5,1.3,.8,2.6,2.6,'Sillería')
    polygon(q,[(1.75,0.),(4.05,0.),(4.05,1.75),(1.75,1.75)],.1,.3,'Sillería')
    polygon(q,[(1.65,1.75),(4.15,1.75),(2.9,2.6)],.06,.4,'Sillería clara')
    for u in (2.25,2.9,3.55):
        arch(q,u,.085,.02,.42,.92,.21,'reveal',8)
    q.block(2.9,.08,1.1,2.3,.08,.07,'Sillería clara')
    ojiva(q,(2.62,3.18),.3,.24,2.5,3.35,.16,2.98,'Sillería',half=.28)
    polygon(q,[(2.3,3.35),(3.5,3.35),(2.9,3.72)],.26,.32,'Sillería clara')
    q.block(-.4,-.7,.32,4.6,.12,.7,'Mampostería')
    q.block(-2.6,.2,.32,.12,1.9,.7,'Mampostería')
    q.block(-3.2,3.6,.8,3.6,1.6,1.6,'Revoco crema')
    copete(q,3.6,1.6,1.6,.45,'Teja',.1,-3.2,3.6)
    for u in (-2.,-.8,.4):
        lanceta(q,u,.6,1.,.24,.7,'smoke')


p = city_parts()
palacio(Plot(p,*parlamento,0.,.1))
p.draw('Parlamento Vasco',0,0,0)
p = city_parts()
templete(Plot(p,*kiosko,0.,.1))
p.draw('Kiosko de la Florida',0,0,0)
p = city_parts()
clarisas(Plot(p,*convento,0.,.1))
p.draw('Convento de San Antonio',0,0,0)
p = city_parts()
hilera(p,61,(21.8,-12.2),(33.5,-10.6),(1.8,2.3),l=2.5,floors=(4,5),flank=(1,0))
hilera(p,65,(22.6,9.4),(21.9,-9.4),(1.8,2.3),l=2.5,floors=(4,5),flank=(0,0))
p.draw('Casas de la calle Fueros',0,0,0)


group('17  •  Anillos de la almendra')
look = dict(walls=('f0dcb8','ecd6a4','dfb692','f3ecdd','d8a27c','cfc4b0','e4c98f'),roofs=('a85a3e','8f4c37','b9694a','7a4a3a','9c5a44'),
            floors=None,roof='gable',old=('gable','gable','gable'),lit=.32,pane=(.46,.62),frame='f9f5ec',rise=.24,slabs=(6,8,10,12))
rangos = [bd._Class(town,look,k) for k in range(6)]
town.stacks = [bd._matter(t,town.haze,town.sky) for t in ('b77f63','cbb9a2')]  # fill() makes its own later
anillos = {
    'Correría': [(-1.6,6.4),(-2.6,11.),(-3.9,18.),(-4.4,28.),(-3.4,40.),(-.6,52.),(2.,59.)],
    'Zapatería': [(-5.2,.8),(-6.4,8.),(-7.9,17.),(-8.6,28.),(-7.4,41.),(-3.6,54.),(-1.,59.)],
    'Herrería': [(-9.,-4.4),(-10.6,5.),(-12.1,16.),(-12.8,28.),(-11.4,42.),(-7.2,56.),(-5.6,59.)],
    'Santa María': [(7.2,17.),(5.,25.),(3.6,36.),(3.4,48.),(4.4,59.)],
    'Cuchillería': [(12.6,14.6),(12.4,24.),(11.4,36.),(9.,50.),(6.6,59.)],
    'Pintorería': [(16.8,13.6),(16.8,24.),(15.6,37.),(12.8,51.),(10.4,59.)],
    'Nueva Dentro': [(21.,13.),(21.2,25.),(19.8,38.),(16.6,52.),(14.4,59.)]}
casco = {name:Calle(points) for name,points in anillos.items()}


def almendra(x, d):
    """True inside the rings of the old town."""
    lo = -14.8+.012*(d-28.)**2*(.3 if d < 28. else 1.)
    hi = 23.6-.011*(d-24.)**2*(.2 if d < 24. else 1.)
    return lo < x < hi and d < 60.


for name,way in casco.items():
    near = 2.6 if name in ('Correría','Zapatería','Herrería') else 0.
    p, r = city_parts(), Random(name)
    s = near
    while s < way.length:
        x, d, _ = way.at(s)
        k = town.size(d)
        if d < 15.:
            for side in (-1,1):
                w, l = r.uniform(1.05,1.5), r.uniform(1.6,1.9)
                a, b, t = way.at(s+w/2,side*(.42+l/2))
                if plots.fits(a,b,.8*w,.8*l,t):
                    plots.reserve(a,b,w,l,t,fixed=True)
                    casa(p,a,b,suelo(a,b),w-.02,l,t+(pi if side > 0 else 0.),r.choice((4,4,5)),r.choice(revocos),r.choice(tejas),
                         r.choice(('bb','mb','vv')),r,s=.5,fine=1,stacks=r.choice((0,1)))
            s += 1.32
            continue
        m = rangos[min(5,round(town.rate*(d-town.near)/town.length/-log(.8)))]
        style = dict(bays=(2,3,3,4),roof='gable',rise=.24)
        step = 3.2*k
        o = .5*k
        town._row(way.at(s,-o)[:2],way.at(s+step,-o)[:2],3,(4,4,5),m,style)
        town._row(way.at(s+step,o)[:2],way.at(s,o)[:2],3,(4,4,5),m,style)
        s += step
    p.draw('Casco medieval • '+name,0,0,0)


group('18  •  Torres y catedrales')


def san_pedro():
    b = city_parts()
    torre(Plot(b,0,0),1.35,3.2,4.1,.82,clock=False)
    b.block(2.3,1.6,1.,4.4,2.8,2.,'Sillería')
    copete(b,4.4,2.8,2.,.8,'Teja vieja',.12,2.3,1.6)
    for u in (.9,1.8,2.7,3.6):
        b.block(u,.14,.85,.16,.24,1.7,'Sillería clara')
    for u in (1.35,2.25,3.15):
        lanceta(b,u,.2,.8,.24,.8)
    return b


def san_vicente():
    """The tower of 1864-72: a triple arcade below four turrets and a stone spire."""
    b = city_parts()
    t = Plot(b,0,0)
    t.block(0,0,1.55,1.3,1.3,3.1,'Sillería clara')
    for z in (1.,2.1,3.1,4.1):
        t.block(0,0,z,1.42,1.42,.08,'Sillería')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        for u in (-.24,.24):
            arch(f,u,-.662,2.3,.2,.6,.1,'reveal',6)
        ojiva(f,(-.38,0.,.38),-.64,.16,3.1,4.1,.13,3.7,'Sillería clara',half=.19)
        for s in (-1,):
            lathe(f,-.58,-.58,[(3.1,.14),(4.4,.14),(4.44,.19),(4.5,.19),(5.,.02)],'Sillería clara',8)
        polygon(f,[(-.3,4.14),(.3,4.14),(0,4.56)],-.66,.1,'Sillería clara')
    t.block(0,0,3.6,.8,.8,1.,'reveal')
    lathe(t,0,0,[(4.14,.52),(4.5,.5),(4.54,.56),(4.6,.5),(5.7,.04)],'Sillería gris',8,pi/8)
    t.block(0,0,5.82,.02,.02,.34,'Hierro')
    t.block(0,0,5.88,.14,.02,.02,'Hierro')
    b.block(2.3,1.2,1.05,3.8,2.6,2.1,'Mampostería')
    copete(b,3.8,2.6,2.1,.8,'Teja',.12,2.3,1.2)
    for u in (1.,2.,3.,4.):
        b.block(u,-.16,.9,.18,.24,1.8,'Sillería clara')
    for u in (1.5,2.5,3.5):
        lanceta(b,u,-.1,.9,.24,.8)
    return b


def santa_maria():
    """The old cathedral on top of the hill, with the slate spire above its porch."""
    b = city_parts()
    b.block(2.2,2.,1.,5.4,2.2,2.,'Sillería')
    copete(b,5.4,2.2,2.,.7,'Teja',.12,2.2,2.)
    b.block(2.6,2.,.95,1.6,4.6,1.9,'Sillería')
    f = Plot(b,2.6,2.)
    copete(f,1.6,4.6,1.9,.7,'Teja',.12)
    t = Plot(b,-1.,1.2)
    t.block(0,0,1.6,1.5,1.5,3.2,'Sillería')
    for z in (1.4,2.4,3.2):
        t.block(0,0,z,1.62,1.62,.08,'Sillería clara')
    for i in range(4):
        f = Plot(t,0,0,0,i*pi/2)
        for u in (-.32,.32):
            arch(f,u,-.762,2.55,.26,.5,.13,'reveal',6)
        bola(f,-.72,-.72,3.24,.08)
    lathe(t,0,0,[(3.2,.62),(3.95,.6),(4.,.7),(4.08,.7)],'Sillería clara',8,pi/8)
    for i in range(8):
        arch(Plot(t,0,0,0,i*pi/4),0,-.58,3.35,.22,.5,.11,'reveal',6)
    lathe(t,0,0,[(4.08,.68),(4.4,.44),(6.2,.03)],'Pizarra',8,pi/8)
    t.block(0,0,6.36,.02,.02,.4,'Hierro')
    return b


def catedral_nueva():
    """The neo-Gothic cathedral of 1907-69, which never got its towers."""
    b = city_parts()
    G, C = 'Sillería gris', 'Sillería clara'
    b.block(0,1.6,1.5,8.4,1.9,3.,G)
    tejado(Plot(b,0,1.6),8.4,1.9,3.,1.05,'Pizarra',G)
    b.block(0,1.6,.8,8.4,4.2,1.6,G)
    for s in (-1,1):
        b.face([(-s*4.2,1.6-s*2.15,1.6),(s*4.2,1.6-s*2.15,1.6),(s*4.2,1.6-s*.95,2.1),(-s*4.2,1.6-s*.95,2.1)],'Pizarra')
    t = Plot(b,1.6,1.6,0.,pi/2)
    t.block(0,0,1.5,6.,1.9,3.,G)
    tejado(t,6.,1.9,3.,1.05,'Pizarra',G)
    for i in range(9):
        u = -4.2+i*1.05
        if abs(u-1.6) < 1.:
            continue
        b.block(u,-.55,1.1,.16,.34,2.2,C)
        lathe(b,u,-.6,[(2.2,.09),(2.3,.07),(2.8,.01)],C,4,pi/4)
        b.tube((u,-.5,1.9),(u,.66,2.7),.05,C,n=4)
        lathe(b,u,.62,[(3.,.08),(3.1,.06),(3.6,.01)],C,4,pi/4)
        if i < 8 and abs(u+.52-1.6) > 1.1:
            lanceta(b,u+.52,-.5,.5,.34,.8,'smoke')
            lanceta(b,u+.52,.65,2.1,.3,.76,'curtain')
    # South arm of the transept with its rose.
    f = Plot(b,1.6,-1.4)
    for s in (-1,1):
        lathe(f,s*.95,0,[(0.,.2),(3.6,.18),(3.66,.24),(3.74,.24),(4.7,.02)],C,8)
    f.face([(.62*cos(pi*i/10),-.03,2.1+.62*sin(pi*i/10)) for i in range(20)],C)
    f.face([(.52*cos(pi*i/10),-.045,2.1+.52*sin(pi*i/10)) for i in range(20)],'curtain')
    for i in range(6):
        a = pi*i/6
        f.block(0,-.05,2.1,.03,.01,.03,C)
        f.tube((-.5*cos(a),-.055,2.1-.5*sin(a)),(.5*cos(a),-.055,2.1+.5*sin(a)),.016,C,n=4)
    for u in (-.5,0.,.5):
        lanceta(f,u,0,.1,.36 if u else .46,1.1 if u else 1.3,'reveal')
    lathe(b,-4.2,1.6,[(0,.95),(2.9,.95),(2.95,1.02),(3.,1.02),(4.,.03)],G,10)
    return b


def hito(parts, name, u, top, turn, k, plot, haze, flood=0.):
    """A monument whose front stands on the ground at (u, top)."""
    x, d = town.spot(u,top)
    w, l, a, o = (k*q for q in plot)
    town.reserve(x+cos(turn)*a-sin(turn)*o,d+sin(turn)*a+cos(turn)*o,w,l,turn)
    bd.put(parts,name,x,d,town.ground(x,d)-.05,turn,haze=haze,sky=.1,flood=flood,scale=k)


hito(san_pedro(),'San Pedro',-6.3,.467,.1,.92,(6.4,4.6,2.,1.4),.04,.35)
hito(santa_maria(),'Santa María',4.7,.446,.14,.8,(8.,6.,1.6,1.8),.15,.4)
hito(san_vicente(),'San Vicente',8.62,.468,.12,.97,(6.6,4.4,1.8,1.),.05,.35)
hito(catedral_nueva(),'Catedral de María Inmaculada',-15.6,.496,.16,.94,(9.6,8.,0.,1.),.04,.3)


group('19  •  Ciudad')


def barrio(x, d):
    r = town.rng.random()
    if d < 34.:
        return 'quarter' if r < .72 else 'park' if r < .86 else 'villas'
    if d < 54.:
        return 'estate' if r < .4 else 'quarter' if r < .62 else 'park' if r < .84 else 'villas'
    if d < 66.:
        return 'estate' if r < .4 else 'park' if r < .66 else 'industry' if r < .8 else 'villas'
    return 'field' if r < .62 else 'park' if r < .76 else 'villas' if r < .9 else 'industry'


town.fill(barrio,walls=look['walls'],roofs=look['roofs'],rise=.24,roof=('gable','hip','hip','flat'),slabs=(6,7,8,10),
          crops=('d8b65e','c9a24e','e0c67c','86994f'),lamps=5,glow=1.3,lit=.33,leafy=1.5,apron=.5,frame='f9f5ec',
          where=lambda x,d: d > 12. and not almendra(x,d))


group('20  •  Llanada y montes')
bd.air(day='9db4d0',evening='a593bd')
llanada = bd.plain('Llanada Alavesa',44,near=77.,far=150.,level=town.base(77.),top=.411,haze=(.06,.24),paint=70.,fill=False)


def aldea(quad, m, look):
    """A village of the plain: a stone church with a tiled tower among its farms."""
    x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
    k = m.storey/.6
    if llanada.free(x,d,2*k,3*k):
        llanada.put(bd.church(5.*k,wall='sandstone',head='pyramid',cap='redtile',storeys=2),x,d,azar.uniform(.5,1.1),flood=.2)
    llanada._villas(quad,m,look)


llanada._village = aldea
# A hundred degrees of horizon share the width of the frame, .44 m to the degree on either side of N 8° E.
# Gorbea stands a little closer in, so that the phone keeps its cross.
embalses = (('Embalse de Ullíbarri-Gamboa',112.,134.,10.4,19.8), ('Embalse de Urrunaga',116.,135.,-15.4,-9.6))
for name,near,far,u0,u1 in embalses:
    k = bd.Lens().scale((near+far)/2)
    llanada.reserve((u0+u1)/2/k,(near+far)/2,(u1-u0)/k,far-near)
llanada.fill(llanada.farmland,paving='93905a',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),
             crops=('dcb04c','cfa040','e2c268','dcb04c','7d9748','d3a848'))
for name,near,far,u0,u1 in embalses:
    bd.water(name,near=near,far=far,level=llanada.base(near)+.12,top=bd.Lens().see(0.,far,llanada.base(far)+.12)[1],deep='4b7f9a',haze=(.08,.16),
             left=u0,right=u1,glitter=.9)
bd.hills('Albertia y Arrato',[(-40,1.5),(-24,1.7),(-19,1.4),(-14,.75),(-9,.4),(-5,.3),(-1,.5),(2.,.8),(4.4,.6),(7.5,.4),(12,.5),(18,.6),(40,.9)],
         d=158.,foot=.4107,haze=.16,woods=('45604a','75864f'))
gorbea = bd.mountains('Gorbea',[(-40,1.2),(-24,1.6),(-19,2.),(-15,2.3),(-11.2,2.75),(-9.,3.25),(-7.6,3.45),(-6.3,3.2),(-4.8,2.5),(-3.2,1.6),(-1.4,.8),(.6,.5),(3,.4),(40,.2)],
                       d=182.,foot=.4103,haze=.36,rugged=.5,rock=('8d8391','6d6a7a'),cover=('5f7a5a','7f8c60'),treeline=.6,seed=4)
bd.mountains('Anboto',[(-40,.2),(-1.,.3),(1.2,.8),(3.,1.7),(4.4,2.2),(5.4,2.7),(6.1,3.3),(6.6,2.7),(7.2,3.05),(7.8,2.3),(8.7,1.7),(10.,1.1),(11.2,1.9),(12.2,2.15),(13.2,1.2),(15,.7),(40,.6)],
             d=196.,foot=.4097,haze=.42,rugged=1.,rock=('cdc6c2','8f8c92'),cover=('66806a','7d8a62'),treeline=.4,seed=9)
elgea = bd.mountains('Elgea',[(-40,.1),(7.,.2),(9.,.9),(10.6,1.45),(13.4,1.8),(16,2.),(19,2.1),(22,2.3),(26,2.5),(40,2.6)],
                     d=172.,foot=.4105,haze=.34,rugged=.35,cover=('6d8858','94a062'),treeline=.9,canopy=.03,seed=6)
cruz = city_parts()
cruz.block(0,0,.4,.07,.07,.8,'Hierro')
cruz.block(0,0,.6,.4,.07,.07,'Hierro')
for s in (-1,1):
    cruz.tube((s*.2,0,0),(0,0,.42),.03,'Hierro',n=4)
bd.put(cruz,'Cruz del Gorbea',*gorbea.crest(-7.6),haze=.2,paint=True)


def aerogenerador(h, a):
    """Sturdier than the real thing, or the ridge loses them."""
    b = city_parts()
    b.vertical(0,0,0,.64*h,.026*h,'8f98a6',.018*h,n=6)
    b.block(0,0,.65*h,.05*h,.09*h,.05*h,'8f98a6')
    for k in range(3):
        c, s = cos(a+k*2*pi/3), sin(a+k*2*pi/3)
        b.face([(h*(r*c-w*s),-.05*h,h*(.65+r*s+w*c)) for r,w in ((.0,-.018),(.1,-.034),(.35,-.007),(.35,.007),(.1,.018),(.0,.018))],'9aa3b0')
    return b


for i in range(11):
    bd.put(aerogenerador(2.3,.5*i),f'Parque eólico de Elgea {i}',*elgea.crest(10.3+1.18*i),haze=.04,paint=True)


group('21  •  Arbolado')
crowns = Batch([foliage('Hoja '+h,h) for h in
                ('2f4a2c','42622f','5b7f38','7b9c44','9db252','4b6b41','86a35a','2b4230','3d5a3c','54744a','b3b85e')])
twigs, wood = city_parts(), Random(1181)
platano, tilo, encina, olmo = (0,1,2,3), (1,2,3,4), (7,0,8,5), (5,1,2,6)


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


def arbol(x, d, h, spread=1., shade=platano, sprigs=18, n=9, leaf=1., z=None):
    z = suelo(x,d) if z is None else z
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
    """Close one depth row, so that the phone can sort it."""
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


# Courtyards of the Ensanche, three rows of blocks.
for row in ((8,9,10),(4,5,6),(0,1,2)):
    for i in row:
        (a,b),_,(c,e),_ = manzanas[i]
        for k in (.38,.62):
            arbol(a+(c-a)*k+wood.uniform(-.5,.5),b+(e-b)*.5+wood.uniform(-.7,.7),wood.uniform(1.9,2.6),1.1,wood.choice((platano,tilo,olmo)),13,8)
    arboleda()
for d,h in ((-47.6,1.9),(-44.6,2.1),(-36.6,1.9),(-33.4,2.),(-30.2,1.8)):
    arbol(-12.35+dato(d),cruce(d,-12.35)-.0,h,.9,tilo,13,8,z=.0)
arboleda()
# La Florida.
for x,d,h in ((-19.6,-37.4,2.5),(-17.,-36.9,2.1),(-14.9,-36.4,2.6),(-21.8,-35.6,2.7)):
    arbol(x,d,h,1.1,wood.choice((platano,olmo,tilo)),14,8)
arboleda()
for x,d,h in ((-21.4,-29.2,2.9),(-20.4,-26.6,2.5),(-18.6,-28.,2.6),(-17.7,-23.6,2.8),(-19.7,-24.4,3.),(-13.2,-28.4,2.2),(-15.9,-21.9,2.5),(-21.8,-23.6,2.7)):
    arbol(x,d,h,1.1,wood.choice((platano,olmo,tilo,olmo)),15,8)
arboleda()
for x,d,h in ((-20.6,-8.6,2.6),(-18.9,-6.4,2.9),(-16.5,-7.,2.4),(-14.6,-5.4,2.7),(-21.8,-4.8,2.9),(-16.,-3.4,2.8),(-19.6,-2.6,2.7)):
    arbol(x,d,h,1.15,wood.choice((platano,olmo,tilo,platano)),15,8)
arboleda()
for x,d,h in ((-22.6,.6,2.7),(-20.4,1.8,2.5),(-18.,.4,2.9),(-15.6,1.2,2.6),(-14.6,3.8,2.4),(-17.2,4.2,2.7),(-19.4,4.8,2.5),(-22.,4.6,2.8)):
    arbol(x,d,h,1.15,wood.choice((platano,olmo,tilo,platano)),14,8)
arboleda()
for i in range(8):
    arbol(-28.4+2.05*i,8.9+.12*i+wood.uniform(-.3,.3),wood.uniform(1.7,2.2),1.15,wood.choice((platano,tilo,olmo)),13,8)
arboleda()
# Plaza del General Loma and Calle Postas.
for x in (-12.4,-10.6,-8.9,-6.9,-5.1,3.9,5.7,8.4,10.2,12.,15.3,17.6,19.8,23.2):
    arbol(x,cruce(-19.4,x)+wood.uniform(-.3,.3),wood.uniform(1.7,2.3),1.05,wood.choice((tilo,platano,olmo)),14,8)
arboleda()
# Calle Fueros, and the Plaza del Machete behind the apse.
for x,d,h in ((20.7,-3.6,1.8),(20.4,-1.1,2.),(20.1,1.4,1.9),(19.9,3.9,2.1),(19.5,6.,1.8)):
    arbol(x,d,h,1.05,wood.choice((platano,tilo)),13,8)
for u,v in ((6.6,2.7),(6.9,4.6)):
    arbol(*iglesia.point(u,v)[:2],1.7,.9,olmo,12,8)
arboleda()
# The seven holm oaks along the south side of the square.
encinas = [at(-41.+12.4*i,-52.) for i in range(7)]
for x,d in encinas:
    arbol(x,d,1.5,1.2,encina,14,8)
arboleda()


group('22  •  La plaza')
for name,tone in (('Césped vivo','74ac42'),('Tranvía','e9ece8'),('Verde tranvía','7fb23c')):
    surface(name,tone,.6)


def farola(p, x, d, z=None, h=1.05, power=1., heads=1):
    """An iron lamp post with one or more lanterns."""
    z = suelo(x,d) if z is None else z
    lathe(p,x,d,[(z,.075),(z+.09,.065),(z+.14,.03),(z+h-.08,.018)],'Hierro',6)
    for k in range(heads):
        a, o = 2*pi*k/heads+.4, .19 if heads > 1 else 0.
        u, v = x+o*cos(a), d+o*sin(a)
        if heads > 1:
            p.tube((x,d,z+h-.17),(u,v,z+h-.03),.012,'Hierro',n=4)
        lathe(p,u,v,[(z+h-.04,.026),(z+h,.048),(z+h+.11,.07),(z+h+.13,.018)],'Globo',6)
        lathe(p,u,v,[(z+h+.12,.088),(z+h+.19,.034),(z+h+.24,.008)],'Hierro',6)
    glows.append(((x,d,z+h+.05),power*(1+.25*(heads-1))))


def mastil(p, x, d, h=1.9, power=1.3):
    """The branching light masts among the oaks."""
    z = suelo(x,d)
    lathe(p,x,d,[(z,.07),(z+.12,.05),(z+h,.026)],'Hierro',6)
    for k in range(5):
        a, w = 2*pi*k/5+x, z+h*(.72+.07*k)
        e = x+.34*cos(a), d+.34*sin(a), w+.26
        p.tube((x,d,w-.1),e,.016,'Hierro',.011,4)
        lathe(p,*e[:2],[(e[2]-.05,.02),(e[2],.045),(e[2]+.05,.02)],'Globo',6)
    glows.append(((x,d,z+h),power))


def sombrilla(p, x, d, z, m='Lona', k=.44):
    p.vertical(x,d,z,z+.74,.014,'Hierro',n=4)
    lathe(p,x,d,[(z+.57,k),(z+.61,k),(z+.76,.03)],m,8,pi/8,caps=False)


def mesa(p, x, d, a, z):
    q = Plot(p,x,d,z,a)
    q.vertical(0,0,0,.14,.016,'Hierro',n=4)
    q.vertical(0,0,.13,.15,.105,'Recercado',n=8)
    for s in (-1,1):
        q.block(s*.2,0,.08,.1,.1,.02,'Madera')
        q.block(s*.245,0,.14,.018,.1,.12,'Madera')


def banco(p, x, d, a, l=.62, z=None):
    """A double bench: two seats that share one back."""
    q = Plot(p,x,d,suelo(x,d) if z is None else z,a)
    for s in (-1,1):
        q.block(0,s*.085,.1,l,.13,.028,'Madera')
        q.block(s*.4*l,0,.05,.05,.26,.1,'Granito gris')
    q.block(0,0,.19,l,.022,.12,'Madera')


def seto(p, x, d, a, l, w=.18, h=.13, z=None):
    """A long box with clipped box in it."""
    q = Plot(p,x,d,suelo(x,d) if z is None else z,a)
    q.block(0,0,h/2-.03,l,w,h+.06,'Granito gris')
    q.block(0,0,h+.055,l-.05,w-.04,.13,'Boj')


r = Random(1917)
p, mesas = city_parts(), city_parts()
# Café terraces on stepped platforms along the galleries, then boxes of clipped box beside the lane.
toldos = ('Lona','Lona','Lona roja','Boj','Lona')
for i in range(5):
    s0, s1 = 1.+2.15*i, 2.85+2.15*i
    corners = [frente(s,o) for s,o in ((s0,1.75),(s1,1.75),(s1,.5),(s0,.5))]
    z = max(suelo(*c) for c in corners)+.02
    placa(p,corners[::-1] if (corners[1][0]-corners[0][0])*(corners[2][1]-corners[1][1])-(corners[1][1]-corners[0][1])*(corners[2][0]-corners[1][0]) < 0 else corners,z-.4,z,'Granito tostado','Fontecha')
    for k in range(2):
        for o in (.82,1.42):
            x, d = frente(s0+.46+.93*k,o)
            if r.random() < .92:
                sombrilla(mesas,x,d,z,toldos[i])
                mesa(mesas,x+r.uniform(-.06,.06),d+r.uniform(-.06,.06),r.uniform(0,3),z)
    seto(p,*frente((s0+s1)/2,2.05),rumbo_w,1.6)
# Seats around the monument and the double benches under the oaks.
cx, cd = at(0,0)
for i in range(16):
    a = 2*pi*(i+.5)/16
    if i%4 != 3:
        q = Plot(p,cx+2.15*cos(a),cd+2.15*sin(a),suelo(cx+2.15*cos(a),cd+2.15*sin(a)),a+pi/2)
        q.block(0,0,.11,.76,.22,.04,'Madera')
        q.block(0,0,.045,.6,.14,.09,'Granito gris')
for (x,d),(u,v) in zip(encinas,encinas[1:]):
    banco(p,(x+u)/2,(d+v)/2,atan2(v-d,u-x),.8)
for x,d in encinas:
    lathe(p,x,d,[(suelo(x,d),.3),(suelo(x,d)+.02,.3)],'Corten',10)
for e,n in ((-44.,-30.),(30.,-38.),(31.,-4.),(26.,30.),(-20.,12.),(14.,45.)):
    mastil(p,*at(e,n))
# Small jets that rise from iron plates.
for e,n in ((31.,-46.),(31.,-30.),(31.,-14.),(30.,6.),(27.,20.),(24.,38.)):
    x, d = at(e,n)
    q = Plot(p,x,d,suelo(x,d),norte)
    q.block(0,0,.0,.62,.42,.03,'Corten')
    for u in (-.18,0.,.18):
        lathe(q,u,0,[(.01,.018),(.2,.014),(.27,.03),(.31,.008)],'Chorro',5)
for i in range(5):
    x, d = frente(1.8+2.1*i,2.6)
    q = Plot(p,x,d,suelo(x,d),rumbo_w)
    q.block(0,0,.0,.62,.42,.03,'Corten')
    for u in (-.18,0.,.18):
        lathe(q,u,0,[(.01,.018),(.2,.014),(.27,.03),(.31,.008)],'Chorro',5)
p.draw('Mobiliario de la plaza',0,0,0)
mesas.draw('Terrazas de la plaza',0,0,0)

# The living letters at the southern edge, planted when the city was Green Capital.
trazos = dict(V=((0,1,.5,0),(.5,0,1,1)), I=((.5,0,.5,1),), T=((0,1,1,1),(.5,0,.5,1)), O=((.0,.2,.0,.8),(1,.2,1,.8),(.0,.2,.3,.0),(.0,.8,.3,1),(1,.2,.7,.0),(1,.8,.7,1),(.3,0,.7,0),(.3,1,.7,1)),
              R=((0,0,0,1),(0,1,.75,1),(.75,1,.95,.76),(.95,.76,.75,.5),(.75,.5,0,.5),(.45,.5,1,0)), A=((0,0,.5,1),(.5,1,1,0),(.22,.36,.78,.36)),
              G=((1,.82,.7,1),(.7,1,.3,1),(.3,1,.0,.75),(0,.75,0,.25),(0,.25,.3,0),(.3,0,.75,0),(.75,0,1,.2),(1,.2,1,.46),(1,.46,.6,.46)),
              S=((.95,.84,.7,1),(.7,1,.25,1),(.25,1,.02,.78),(.02,.78,.2,.56),(.2,.56,.8,.44),(.8,.44,.98,.22),(.98,.22,.75,0),(.75,0,.25,0),(.25,0,.03,.16)),
              E=((0,0,0,1),(0,1,.9,1),(0,.5,.75,.5),(0,0,.9,0)), Z=((0,1,1,1),(1,1,0,0),(0,0,1,0)))
trazos['-'] = ((.1,.45,.9,.45),)


def letrero(q, text, h, w, gap, t=.105, deep=.17, m='Césped vivo'):
    u = -(len(text)*(w+gap)-gap)/2
    for c in text:
        k = .3*w if c == 'I' else w
        for i,(a,b,e,g) in enumerate(trazos[c]):
            p0, p1 = (u+a*k,t/2+b*(h-t)), (u+e*k,t/2+g*(h-t))
            y, t1 = deep/2+.004*i, t-.003*i  # no two strokes share a plane
            n = atan2(p1[1]-p0[1],p1[0]-p0[0])
            L, mu, mw = hypot(p1[0]-p0[0],p1[1]-p0[1])/2+t1/2, (p0[0]+p1[0])/2, (p0[1]+p1[1])/2
            ring = [(mu+i*L*cos(n)-j*t1/2*sin(n),mw+i*L*sin(n)+j*t1/2*cos(n)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            q.face([(x,-y,z) for x,z in ring],m)
            q.face([(x,y,z) for x,z in ring[::-1]],m)
            for (x,z),(e,v) in zip(ring,ring[1:]+ring[:1]):
                q.face([(x,-y,z),(x,y,z),(e,y,v),(e,-y,v)],m)
        u += k+gap


p = city_parts()
x, d = at(-9.,-58.6)
q = Plot(p,x,d,suelo(x,d),norte)
letrero(q,'VITORIA-GASTEIZ',.6,.36,.13)
q.block(0,0,.0,6.9,.34,.05,'Madera')
p.draw('Letras vegetales',0,0,0)

# Celedón leans on the balustrade with his umbrella.
p = city_parts()
q = Plot(p,*iglesia.at,norte)
figura(q,-2.7,-1.56,.02,.42,'Bronce',1.)
lathe(q,-2.58,-1.6,[(.5,.2),(.53,.2),(.62,.02)],'Bronce',8,caps=False)
p.draw('Celedón',0,0,0)


group('23  •  Calles y gente')


def tranvia(p, x, d, turn, n=5, l=1.02):
    """A five-section tram, white and green with a dark band of glass."""
    q = Plot(p,x,d,.02,turn)
    for i in range(n):
        a, b = (i-n/2)*l+.03, (i+1-n/2)*l-.03
        for side in (-1,1):
            c = b if side > 0 else a
            if (i == n-1 and side > 0) or (i == 0 and side < 0):
                nose = [(c-side*.16,.5),(c-side*.05,.3),(c,.24),(c-side*.02,.07)]
                for (u,z),(v,w) in zip(nose,nose[1:]):
                    q.face([(u,-.19,z),(v,-.19,w),(v,.19,w),(u,.19,z)][::side],'smoke' if z > .25 else 'Verde tranvía')
            for y,h,m in ((.07,.17,'Verde tranvía'),(.24,.2,'smoke' if i%2 else 'honey'),(.44,.08,'Tranvía')):
                q.face([(a+.03,side*.2,y),(b-.03,side*.2,y),(b-.03,side*.2,y+h),(a+.03,side*.2,y+h)][::-side],m)
        q.block((a+b)/2,0,.54,b-a-.06,.4,.05,'Tranvía')
        q.block((a+b)/2,0,.585,.5*(b-a),.24,.05,'Plomo')
        if i < n-1:
            q.block(b+.03,0,.28,.07,.32,.42,'Hierro')
    q.tube((-.2,0,.6),(.06,0,.78),.01,'Hierro',n=4)
    q.tube((.06,0,.78),(-.1,0,.94),.01,'Hierro',n=4)
    q.block(-.1,0,.95,.03,.32,.014,'Hierro')


p = city_parts()
# Rails and tram on Calle General Álava, where it crosses the walk.
for o in (-.5,-.24,.24,.5):
    p.face([(x,cruce(-38.75+o+t,x),.036 if abs(x-2.) < 4. else .0) for x,t in ((-26.,-.018),(26.,-.018),(26.,.018),(-26.,.018))],'Hierro')
tranvia(p,2.9,cruce(-38.38,2.9),norte)
p.draw('Tranvía',0,0,0)
p = city_parts()
# The Walker, a slender giant half-way down Calle Dato.
x, d = dato(-36.6)+.55, -36.6
lathe(p,x,d,[(0.,.2),(.1,.2),(.12,.14)],'Granito gris',8)
for s,t in ((-1,.16),(1,-.12)):
    p.tube((x+s*.045,d+t,.12),(x+s*.03,d,.66),.035,'Bronce',.045,5)
    p.tube((x+s*.1,d,1.12),(x+s*.13,d-.8*t,.72),.026,'Bronce',.02,4)
lathe(p,x,d,[(.62,.07),(.9,.075),(1.12,.11),(1.17,.04),(1.2,.05),(1.29,.055),(1.33,.02)],'Bronce',7)
# Lanterns, seats and terraces along the walk.
for i in range(9):
    y = -66.+4.9*i
    for side in (-1,1):
        if (i+side)%4 != 1 and abs(y+38.7) > 1.6:
            farola(p,dato(y)+side*1.08,cruce(y,side*1.08),.05,1.1,.9)
for i,(y,side,m) in enumerate(((-27.4,1,'Lona'),(-31.,-1,'Lona roja'),(-34.,1,'Lona'),(-42.6,-1,'Boj'),(-46.,1,'Lona'),(-51.,-1,'Lona'),(-57.4,1,'Lona roja'),(-61.8,-1,'Lona'))):
    for k in range(3):
        x, d = dato(y)+side*.68, y+.86*k
        sombrilla(p,x,d,.045,m,.38)
        mesa(p,x,d,.4*k,.045)
for y,side in ((-29.6,-1),(-36.,-1),(-44.4,1),(-54.6,1),(-59.,-1)):
    banco(p,dato(y)+side*.62,y,pi/2-.13,.7,.045)
# General Loma and Postas.
def loma(x, y):
    """A point on the pavement south of the square, y metres deep where x is zero."""
    d = cruce(y,x)
    return x, d, suelo(x,d)-.03
for x in (-11.4,-7.6,-3.6,2.4,6.8,11.,14.6,18.6,22.4):
    farola(p,*loma(x,-17.4),1.25,1.1,2)
for x,y in ((-9.6,-16.6),(-5.8,-16.4),(4.6,-16.5),(8.6,-16.6),(12.8,-16.5),(16.6,-16.6)):
    u, d, z = loma(x,y)
    banco(p,u,d,norte,.8,z)
for x in (-8.4,-4.6,3.4,7.6,9.8,13.8,17.6):
    u, d, z = loma(x,-20.6)
    seto(p,u,d,norte,1.1,.26,.16,z)
for x,y in ((-6.6,-22.),(-2.2,-19.6),(5.4,-22.2),(1.9,-15.6)):  # beds of flowers
    q = Plot(p,*loma(x,y),norte)
    lathe(q,0,0,[(0.,.62),(.09,.62),(.1,.54)],'Bordillo',14)
    for r0,m in ((.54,'Boj'),(.4,'Lona roja'),(.2,'Lona')):
        lathe(q,0,0,[(.08,r0),(.16+.1*(.54-r0),.92*r0),(.2+.1*(.54-r0),.5*r0)],m,12)
for i in range(7):  # zebra crossing at the end of San Antonio
    p.face([(-14.9+.32*i+u,cruce(-24.6+v,-14.9+.32*i),-.005) for u,v in ((0,0),(.18,0),(.18,1.),(0,1.))],'Recercado')
for x,m in ((-2.9,'Verde tranvía'),(15.8,'Lona roja')):  # newsstands
    q = Plot(p,*loma(x,-16.8),norte)
    lathe(q,0,0,[(0.,.36),(.72,.36),(.74,.46),(.8,.46),(.98,.12),(1.04,.03)],'Hierro',8,pi/8)
    for i in range(8):
        f = Plot(q,0,0,0,i*pi/4)
        quad(f,0,-.338,.26,.22,.38,'honey' if i%2 else m)


def autobus(q, l=1.95):
    """A town bus in white and green."""
    for side in (-1,1):
        for a in (-.31,.3):
            q.tube((a*l,side*.13,.075),(a*l,side*.205,.075),.075,'Hierro',n=10)
    q.block(0,0,.16,l,.4,.2,'Verde tranvía')
    q.block(0,0,.35,l-.02,.385,.2,'smoke')
    q.block(0,0,.48,l,.4,.08,'Tranvía')
    q.block(-.1*l,0,.55,.4*l,.26,.06,'Tranvía')
    for side in (-1,1):
        for i in range(6):
            q.block((i-2.5)*l/5.2,side*.197,.35,.035,.012,.2,'Tranvía')
    q.block(l/2+.004,0,.35,.012,.33,.18,'cool')


autobus(Plot(p,*loma(-10.4,-15.4),norte))
autobus(Plot(p,-13.+dato(-39.6),cruce(-39.6,-13.),.0,pi/2+.13))
p.draw('Mobiliario de las calles',0,0,0)
r = Random(511)
coches = ('ece6da','8f2f2c','39506a','b9bcbd','2f3437','c9a24e','56636b','e9e6dd')
for x,y,t in ([(-12.95+dato(d),d,pi/2+.13) for d in (-27.2,-29.,-32.6,-35.,-43.6,-45.,-49.4)]+[(-14.2+dato(d),d,-pi/2+.13) for d in (-28.6,-31.4,-42.6,-47.4)]+
              [(12.15+dato(d),d,pi/2+.13) for d in (-27.,-28.4,-31.2,-34.6,-43.,-46.4,-50.)]+[(13.55+dato(d),d,-pi/2+.13) for d in (-29.4,-33.,-44.6,-48.)]+
              [(21.35,-6.4,pi/2+.1),(21.2,-4.6,pi/2+.1),(21.,-.4,pi/2+.1),(-13.1,-18.4,norte),(-11.9,-18.25,norte),(-10.7,-18.1,norte)]):
    d = cruce(y,x) if abs(t) > 1. and x < 20. else y
    saloon('Coche',x,d,suelo(x,d)-.02,.8,t,r.choice(coches))

ropa = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a']
paseos = []
while len(paseos) < 40:
    n = r.uniform(-50.,48.)
    x, d = at(r.uniform(borde(n)+22.,33.),n)
    if hypot(x-cx,d-cd) > 2.6:
        paseos.append((x,d,0.,r.choice((1,2,2,3))))
strollers('Paseantes de la plaza',3,paseos,ropa,.33,ground=lambda x,d,z: suelo(x,d))
paseos = [(dato(y)+r.uniform(-.8,.8),y,.045,r.choice((1,2,2,3))) for y in (r.uniform(-66.,-25.) for _ in range(46))]
strollers('Paseantes de Postas',5,[(*loma(r.uniform(-9.,20.),r.uniform(-22.4,-14.4)),r.choice((1,2,2,3))) for _ in range(72)],ropa,.33,ground=lambda x,d,z: suelo(x,d)-.03)
paseos += [(*iglesia.point(u,v)[:2],atrio+.004,n) for u,v,n in ((-3.6,-.9,1),(-1.2,-1.3,2),(.9,-.9,2),(2.2,-1.2,1))]
paseos += [(*nueva.point(r.uniform(-4.4,4.4),r.uniform(-4.2,4.2))[:2],.075,r.choice((1,2,3))) for _ in range(11)]
strollers('Paseantes',4,paseos,ropa,.33)
p = city_parts()
q = Plot(p,*nueva.at,norte)
for u,v,m in ((-3.9,3.7,'Lona'),(-2.9,3.7,'Lona'),(-1.9,3.7,'Lona'),(2.,3.7,'Lona roja'),(3.,3.7,'Lona roja'),(4.,3.7,'Lona roja'),(4.2,1.,'Lona'),(4.2,0.,'Lona'),(4.2,-1.,'Lona'),(-4.2,.6,'Boj'),(-4.2,-.4,'Boj')):
    x, d, z = q.point(u,v,.02)
    sombrilla(p,x,d,z,m,.4)
    mesa(p,x,d,u,z)
for u,v in ((-2.6,1.8),(2.6,1.8),(-2.6,-2.),(2.6,-2.)):
    x, d, z = q.point(u,v,.02)
    farola(p,x,d,z,1.1,1.,2)
for u,v in ((-5.4,-1.2),(-2.6,-1.5),(.6,-1.5),(4.,-1.5),(8.,-1.5),(12.,-1.5)):
    x, d, _ = iglesia.point(6.2+u+2.,v)
    farola(p,x,d,suelo(x,d)-.03,1.1,1.)
for x,d in ((-2.2,7.6),(-2.9,12.4),(-6.6,4.6),(-9.8,-3.4),(-13.,-9.6),(21.2,-14.)):
    farola(p,x,d,suelo(x,d)-.03,1.1,.9)
for x,d in ((-15.6,-28.2),(-20.,-22.4),(-18.,-36.2),(-15.8,-9.4),(-18.,.2)):
    farola(p,x,d,suelo(x,d)+.02,1.15,.9)
p.draw('Mobiliario de los soportales',0,0,0)


group('24  •  Luces')
for i,((x,d,z),power) in enumerate(glows):
    lamp('Farola • luz',xyz(x,d,z),30.*power,.1,'ffc47c')
lamp('Pórtico • luz',xyz(*iglesia.point(.1,.36,1.5)),22.,.25,'ffbf74')
for u,v,w,a,b,c,watts in ((-5.6,-3.4,-.6,-3.4,.6,5.6,150.),(1.6,-3.6,-.4,.4,1.,2.6,90.),(6.4,-2.4,-.6,4.4,1.6,2.2,60.)):
    lamp('San Miguel • reflector',xyz(*iglesia.point(u,v,w)),watts,.5,'ffdcae',xyz(*iglesia.point(a,b,c)))
lamp('Monumento • reflector',xyz(cx-1.9,cd-2.2,suelo(cx,cd)+.3),40.,.3,'ffe2ba',xyz(cx,cd,suelo(cx,cd)+2.2))
x, d = at(-9.,-64.)
lamp('Letras • luz',xyz(x,d,.5),26.,.4,'ffe9c4')
