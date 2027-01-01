"""Ostrava. The blast furnaces of Dolní Vítkovice and the Bolt Tower, below the Beskydy.

The view looks south-south-east along Místecká. The furnaces stand in one row, the Hlubina
mine in front of it and the Gong behind. The Ostravice comes down between Lysá hora and Smrk.
Buildings are drawn from their size in metres at 1:6.9, the distances between them are shorter.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 15.5, 222., 4.7
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import lathe, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, color, foliage, key, lighting, moments

plots = Plots()
M = 1/6.9                      # one real metre
OSA = .2                       # the bearing of the row of furnaces

for name,tone,shade,rough,metal in (
        ('Rez','a05f41','6b3a2a',.72,.15), ('Rez tmavá','7f5040','523128',.72,.2), ('Rez světlá','c4703f','8f4a2b',.74,.1),
        ('Konstrukce','5f4a45','3d2f2d',.62,.3), ('Plech','8a5b49','5f3c30',.7,.15), ('Plech modrý','6f97b8','4c6c88',.6,.15),
        ('Plech zelený','5f9188','416a63',.6,.15), ('Věž Hlubina','dcddd6','b3b5af',.6,.15), ('Zvon','efe7d6','d5cab4',.6,.1),
        ('Beton','bfb19c','988b77',.8,0.), ('Šedý plech','a9adaf','84898d',.55,.3), ('Membrána','fbf8f0','e8e2d6',.5,0.)):
    surface(name,tone,rough,metal,(shade,(1.9,2.1,.8),.01))
for name,tone,shade in (('Cihla','b05c43','843d2c'), ('Cihla tmavá','905042','673429'), ('Cihla světlá','c67a55','9c5235'),
                        ('Cihla žlutá','e0bd85','c19762'), ('Omítka','f1e8d6','dccfb8')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.6,1.8,2.2),.012)),course=.06)
for name,tone,shade in (('Taška','bb6042','87402e'), ('Taška tmavá','965040','6a372c'), ('Břidlice','6a707a','4a505a')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.1)
for name,tone,shade,scale in (('Tráva','8d9f52','5f7c3b',(.5,.6,1.3)), ('Asfalt','7b797e','625f66',(1.4,1.5,1.7)),
                              ('Štěrk','b39777','86694f',(2.2,2.4,2.6)),
                              ('Dvůr','c4b39b','a08e78',(.8,.9,1.3)), ('Dlažba','cbbfaf','a99c8c',(2.4,2.6,2.8))):
    surface(name,tone,.86,texture=(shade,scale,.012))
surface('Zábradlí','eec13a',.5)
surface('Kolej','75665f',.4,.6)
surface('Čára','f1ecdf',.6)
surface('Tyrkys','1f9dc0',.35)
surface('Tyrkys světlý','8ad4e4',.35)


def sklo(name, tone, light, power, rough=.14, metal=.3, vecer=.3):
    """Glass that mirrors the sky by day and lights up after dark. vecer is the share of the light at sunset."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*(vecer if m == 'evening' else 1.),frame)


sklo('Sklo věže','72acc5','ffcf86',1.2,vecer=.16)
sklo('Sklo věže tmavé','416779','ffb35c',.62,vecer=.09)
sklo('Modré sklo','436885','8be5fa',.4,vecer=.17)
sklo('Ruské kolo • tyrkys','39b2c3','2ad8fc',4.6,vecer=.31)
sklo('Ruské kolo • jantar','ffcc67','ff9e32',5.,vecer=.39)
sklo('Zrcadlo','8fb6c4','cfe6ff',.55)
sklo('Zrcadlo tmavé','5d8394','ffd8a0',.35)
sklo('Okna tramvaje','2b3a44','ffe2ae',1.1,vecer=.6)
sklo('Světlo rampy','7a6258','ffc45c',5.,.5,0.,.25)
sklo('Maják','d8452f','ff4a2c',7.,.5,0.,1.)


class Stavba(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. k is the size of one unit."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Cesta:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points):
        for _ in range(3):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = heading(i)+(heading(i+1)-heading(i))*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, (x-a)*q-(d-b)*p, self.s[i]+t
        return (best[0] if best[1] > 0 else -best[0]), best[2]

    def station(self, d):
        """The station at depth d. The way must run away from the viewer."""
        i = min(max(bisect([p[1] for p in self.p],d)-1,0),len(self.p)-2)
        return self.s[i]+(self.s[i+1]-self.s[i])*(d-self.p[i][1])/(self.p[i+1][1]-self.p[i][1])


def kroky(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def pas(b, cesta, stations, section, mat):
    """Sweep a cross-section of (offset, height) along a way, from left to right."""
    rows = [[(*cesta.at(s,u)[:2],z) for u,z in section] for s in stations]
    for p,q in zip(rows,rows[1:]):
        for k in range(len(section)-1):
            b.face([p[k],p[k+1],q[k+1],q[k]],mat)


def zavod(u, v=0.):
    """A point of the works in real metres, u along the row and v behind it."""
    return M*(u*cos(OSA)-v*sin(OSA)), M*(u*sin(OSA)+v*cos(OSA))


# --- Pipes, girders and stairs, in the units of the batch ---------------------------------

def potrubi(b, points, r, m, n=8, ohyb=2.2, spoje=0.):
    """A pipe through the points with rounded elbows. Flanges sit every `spoje` along it."""
    points = [Vector(p) for p in points]
    way = [points[0]]
    for a,p,c in zip(points,points[1:],points[2:]):
        e, f = a-p, c-p
        t = min(ohyb*r,.45*e.length,.45*f.length)
        e, f = p+e.normalized()*t, p+f.normalized()*t
        way += [e,e.lerp(p,.6).lerp(f.lerp(p,.6),.25),f.lerp(p,.6).lerp(e.lerp(p,.6),.25),f]
    way.append(points[-1])
    side, vs, fs = None, [], []
    for i,p in enumerate(way):
        a = (way[min(i+1,len(way)-1)]-way[max(i-1,0)]).normalized()
        side = a.orthogonal() if side is None else side-a*side.dot(a)
        side.normalize()
        other = a.cross(side)
        vs += [p+(side*cos(tau*k/n)+other*sin(tau*k/n))*r for k in range(n)]
        if i:
            o = n*(i-1)
            fs += [(o+k,o+(k+1)%n,o+n+(k+1)%n,o+n+k) for k in range(n)]
    b.add(vs,fs+[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))],m)
    if spoje:
        for a,c in zip(points,points[1:]):
            g = (c-a).normalized()*.16*r
            for s in kroky(0.,1.,spoje/(c-a).length)[1:-1]:
                b.tube(a.lerp(c,s)-g,a.lerp(c,s)+g,1.16*r,m,n=n)


def nosnik(b, a, c, w, m='Konstrukce', n=4):
    b.tube(a,c,.7*w,m,n=n)


def mrizovina(b, a, c, w, h, m='Konstrukce', panel=None, t=.35, deck=None):
    """A lattice girder from a to c. w wide, h high, standing on its lower chords."""
    a, c = Vector(a), Vector(c)
    L = (c-a).length
    e = (c-a)/L
    g = Vector((-e.y,e.x,0.)).normalized()*w/2 if hypot(e.x,e.y) > .02 else Vector((0,1,0))*w/2
    k = g.cross(e).normalized()*h
    if k.z < 0:
        k = -k
    n = max(2,round(L/(panel or 1.2*h)))
    for s in (-1,1):
        for q in (Vector(),k):
            nosnik(b,a+g*s+q,c+g*s+q,t,m)
        for i in range(n):
            p, q = a+e*L*i/n+g*s, a+e*L*(i+1)/n+g*s
            if i%2:
                p, q = q, p
            nosnik(b,p,q+k,.62*t,m,3)
    for i in range(n+1):
        p = a+e*L*i/n
        nosnik(b,p-g+k,p+g+k,.55*t,m,3)
    if deck:
        o = k.normalized()*.3*t
        b.face([a-g+o,c-g+o,c+g+o,a+g+o],deck)
        b.face([a-g-o,a+g-o,c+g-o,c-g-o],deck)


def zabradli(b, points, h=1.3, m='Zábradlí', step=3.4, t=.13, closed=False):
    """A handrail. It is a little thicker than life so that it shows on the phone."""
    points = [Vector(p) for p in points]
    for a,c in zip(points,points[1:]+points[:1] if closed else points[1:]):
        for q in (h,.5*h):
            b.tube(a+Vector((0,0,q)),c+Vector((0,0,q)),t,m,n=3)
        n = max(1,round((c-a).length/step))
        for i in range(n):
            p = a.lerp(c,i/n)
            b.tube(p,p+Vector((0,0,h)),t,m,n=3)


def kruh(r, n, w, u=0., v=0., turn=0.):
    return [(u+r*cos(turn+tau*i/n),v+r*sin(turn+tau*i/n),w) for i in range(n)]


def plosina(b, u, v, w, a, l, m='Konstrukce', rail='Zábradlí', t=.7):
    """A platform a x l at height w with a handrail round it."""
    b.block(u,v,w-t/2,a,l,t,m)
    if rail:
        zabradli(b,[(u+i*a/2,v+j*l/2,w) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],m=rail,closed=True)


def ochoz(b, u, v, w, r, n=14, m='Konstrukce', rail='Zábradlí', t=.5):
    """A round platform."""
    lathe(b,u,v,[(w-t,r),(w,r)],m,n)
    if rail:
        zabradli(b,kruh(r,n,w,u,v),m=rail,step=99.,closed=True)


def ram(b, u, v, a, l, levels, m='Konstrukce', t=1., kriz=.55, vynech=()):
    """A braced steel tower on four legs. vynech lists (storey, side) without a cross."""
    rohy = [(u-a/2,v-l/2),(u+a/2,v-l/2),(u+a/2,v+l/2),(u-a/2,v+l/2)]
    for x,y in rohy:
        b.block(x,y,(levels[0]+levels[-1])/2,t,t,levels[-1]-levels[0],m)
    for i,(z0,z1) in enumerate(zip(levels,levels[1:])):
        for k,((x,y),(e,f)) in enumerate(zip(rohy,rohy[1:]+rohy[:1])):
            nosnik(b,(x,y,z1),(e,f,z1),.8*t,m)
            if (i,k) not in vynech:
                nosnik(b,(x,y,z0),(e,f,z1),kriz,m,3)
                nosnik(b,(e,f,z0),(x,y,z1),kriz,m,3)


def schody(b, a, c, w, m='Konstrukce', rail='Zábradlí'):
    """A straight flight between two points, w wide."""
    a, c = Vector(a), Vector(c)
    g = Vector((a.y-c.y,c.x-a.x,0.)).normalized()*w/2
    o = Vector((0,0,.45))
    b.face([a-g,c-g,c+g,a+g],m)
    b.face([a+g,c+g,c-g,a-g],m)
    for s in (-1,1):
        b.face([a+g*s-o,c+g*s-o,c+g*s+o*.4,a+g*s+o*.4],m)
        b.tube(a+g*s+o*2.8,c+g*s+o*2.8,.13,rail,n=3)


def tabule(b, a, c, s, w, z0, z1, m, out=.05, oblouk=0.):
    """A pane on the wall from corner a to corner c, s along it. Walk the plan anticlockwise."""
    L = hypot(c[0]-a[0],c[1]-a[1])
    e, f = (c[0]-a[0])/L, (c[1]-a[1])/L
    at = lambda q,z: (a[0]+e*q+f*out,a[1]+f*q-e*out,z)
    rim = [at(s-w/2,z0),at(s+w/2,z0)]
    if oblouk:
        rim += [at(s+w/2*cos(pi*i/6),z1-oblouk+oblouk*sin(pi*i/6)) for i in range(7)]
    else:
        rim += [at(s+w/2,z1),at(s-w/2,z1)]
    b.face(rim,m)


def pudorys(w, l):
    return [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]


def strany(rohy):
    return list(zip(rohy,rohy[1:]+rohy[:1]))


def sedlo(b, w, l, h, hreben, m, presah=.1, tl=.05, stit=None):
    """A gabled roof on a plan w x l with its ridge along u, and the gables below it."""
    W, E = w/2+presah, l/2+presah
    k = hreben-h
    dole = h-k*presah/(l/2)
    for s in (-1,1):
        b.face([(-W,s*E,dole+tl),(W,s*E,dole+tl),(W,0,hreben+tl),(-W,0,hreben+tl)][::-s],m)
        b.face([(-W,s*E,dole),(W,s*E,dole),(W,0,hreben),(-W,0,hreben)][::s],m)
        b.face([(-W,s*E,dole),(W,s*E,dole),(W,s*E,dole+tl),(-W,s*E,dole+tl)][::-s],m)
        for u in (-1,1):
            b.face([(u*W,s*E,dole),(u*W,s*E,dole+tl),(u*W,0,hreben+tl),(u*W,0,hreben)][::u*s],m)
        if stit:
            b.face([(s*w/2,-l/2,h),(s*w/2,l/2,h),(s*w/2,0,hreben)][::s],stit)


nahoda = Random(11)


def svetlo(share=.4):
    """A pane, lit or dark."""
    return nahoda.choice(('honey','honey','amber')) if nahoda.random() < share else nahoda.choice(('smoke','cool'))


def hala(b, w, l, h, hreben, zed='Cihla', strecha='Plech', pole=5.5, okno=2.6, svetlik=.28, share=.45, lem=None, pilir=None):
    """A workshop hall in metres round its middle, with piers, arched windows and a ridge along u."""
    rohy = pudorys(w,l)
    for a,c in strany(rohy):
        b.face([(*a,-.6),(*c,-.6),(*c,h),(*a,h)],zed)
        L = hypot(c[0]-a[0],c[1]-a[1])
        n = max(1,round(L/pole))
        e, f = (c[0]-a[0])/L,(c[1]-a[1])/L
        for i in range(n+1):
            q = min(max(L*i/n,.35),L-.35)
            b.block(a[0]+e*q+f*.18,a[1]+f*q-e*.18,h/2-.3,.8*abs(e)+.7*abs(f),.8*abs(f)+.7*abs(e),h+.6,pilir or zed)
        for i in range(n):
            s = L*(i+.5)/n
            tabule(b,a,c,s,okno+.7,.18*h,.86*h,lem or 'Cihla žlutá',.06,.5*okno)
            tabule(b,a,c,s,okno,.21*h,.83*h,svetlo(share),.12,.45*okno)
    sedlo(b,w,l,h,hreben,strecha,.7,.35,zed)
    for s in (-1,1):
        a, c = ((w/2,-l/2),(w/2,l/2)) if s > 0 else ((-w/2,l/2),(-w/2,-l/2))
        tabule(b,a,c,l/2,.22*l,h+.1*(hreben-h),h+.55*(hreben-h),svetlo(share),.1,.09*l)
    if svetlik:
        g, k = svetlik*l/2, (hreben-h)*svetlik
        z = hreben-k
        for s in (-1,1):
            b.face([(-.42*w,s*g,z),(.42*w,s*g,z),(.42*w,s*g,z+k+1.3),(-.42*w,s*g,z+k+1.3)][::-s],'smoke' if s < 0 else 'cool')
            b.face([(-.44*w,s*(g+.5),z+k+1.2),(.44*w,s*(g+.5),z+k+1.2),(.44*w,0,z+k+2.8),(-.44*w,0,z+k+2.8)][::-s],strecha)
            b.face([(s*.42*w,-g,z),(s*.42*w,g,z),(s*.42*w,g,z+k+1.3),(s*.42*w,0,z+k+2.6),(s*.42*w,-g,z+k+1.3)][::s],strecha)


group('09  •  Terén a Místecká')
MISTECKA = Cesta([(-31.,-80.),(-20.5,-62.),(-11.6,-49.),(-3.8,-38.),(2.3,-27.5),(6.3,-17.),(8.3,-7.),(9.,3.),(9.3,18.),
                  (9.8,38.),(10.3,62.),(9.4,92.),(7.,112.)])
KRAJ = MISTECKA.station(17.)          # from here on the street belongs to the town
VLEVO, VPRAVO = -2.3, 3.7             # the edges of the street
sirka = lambda d: 21.12*(distance+d)/distance


def teren(x, d):
    return .05*sin(.31*x+.17*d)+.04*sin(.13*x-.37*d)-.06


grid_mesh('Field',112,102,lambda i,j: xyz(-56.+i,-84.+j,teren(-56.+i,-84.+j)),'Tráva')
halt = kroky(0.,KRAJ+1.5,1.)      # a little over the seam with the town
b = city_parts()
for u0,u1 in ((-1.55,-.2),(.2,1.55)):
    pas(b,MISTECKA,halt,[(u0,.08),(u1,.08)],'Asfalt')
b.draw('Road bed',0,0,0)
b = city_parts()
pas(b,MISTECKA,halt,[(1.75,.03),(1.8,.1),(3.2,.1),(3.25,.03)],'Štěrk')
b.draw('Gravel',0,0,0)
b = city_parts()
pas(b,MISTECKA,halt,[(VLEVO,.0),(VLEVO,.13),(-1.55,.13),(-1.55,.08)],'Dlažba')
pas(b,MISTECKA,halt,[(-.2,.08),(-.2,.14),(.2,.14),(.2,.08)],'Dlažba')
pas(b,MISTECKA,halt,[(1.55,.08),(1.55,.13),(1.75,.13),(1.75,.0)],'Dlažba')
pas(b,MISTECKA,halt,[(3.25,.0),(3.25,.13),(VPRAVO,.13),(VPRAVO,.0)],'Dlažba')
for u in (2.02,2.24,2.76,2.98):
    pas(b,MISTECKA,halt,[(u-.022,.13),(u+.022,.13)],'Kolej')
for u in (-1.48,1.48,-.27,.27):
    pas(b,MISTECKA,halt,[(u-.016,.092),(u+.016,.092)],'Čára')
for s in kroky(.4,KRAJ-1.,1.3):
    for u in (-.875,.875):
        pas(b,MISTECKA,[s,s+.55],[(u-.02,.092),(u+.02,.092)],'Čára')
PRECHOD = MISTECKA.station(-19.)
for i in range(9):
    for u in (-1.42,.33):
        pas(b,MISTECKA,[PRECHOD,PRECHOD+.62],[(u+.135*i,.1),(u+.135*i+.075,.1)],'Čára')
b.draw('Místecká',0,0,0)


def plocha(b, rohy, z, m, n=6):
    """Paving in the outline of a quadrilateral, laid on the ground in cells."""
    (a,b_),(c,d),(e,f),(g,h) = rohy
    at = lambda s,t: ((a*(1-s)+c*s)*(1-t)+(g*(1-s)+e*s)*t,(b_*(1-s)+d*s)*(1-t)+(h*(1-s)+f*s)*t)
    for i in range(n):
        for j in range(n):
            q = at(i/n,j/n),at((i+1)/n,j/n),at((i+1)/n,(j+1)/n),at(i/n,(j+1)/n)
            b.face([(x,y,teren(x,y)+z) for x,y in q],m)


def cestou(b, body, w, z, m, step=.7):
    """A path through points, w wide, on the ground."""
    c = Cesta(body)
    for s,t in zip(kroky(0.,c.length,step),kroky(0.,c.length,step)[1:]):
        q = c.at(s,-w/2),c.at(s,w/2),c.at(t,w/2),c.at(t,-w/2)
        b.face([(x,y,teren(x,y)+z) for x,y,_ in q],m)
    return c


b = city_parts()
plocha(b,[zavod(-190.,-26.),zavod(46.,-26.),zavod(46.,46.),zavod(-190.,46.)],.05,'Dvůr',26)
plocha(b,[(-14.2,-23.4),(-2.6,-19.6),(-3.4,-8.4),(-14.2,-10.2)],.045,'Dvůr',10)
b.draw('Compacted gravel',0,0,0)
b = city_parts()
ALEJ = cestou(b,[MISTECKA.at(PRECHOD+.3,VLEVO+.02)[:2],(2.2,-14.8),(.2,-9.4),(-.4,-3.6)],1.1,.075,'Dlažba')
DVUR = cestou(b,[(.9,-12.2),(-2.6,-13.6),(-5.6,-17.2),(-9.6,-20.6),(-14.,-23.6)],.9,.07,'Dlažba')
b.draw('Service lane',0,0,0)


group('10  •  Vysoké pece')
S, T, K = 'Rez světlá','Rez tmavá','Konstrukce'
TELO = [(8.8,6.4),(13.,6.4),(13.,5.6),(16.,5.3),(19.,6.8),(21.5,6.8),(40.,4.4),(43.5,4.4),(46.,2.8),(49.6,2.6)]


def telo(w):
    """The radius of the furnace at height w."""
    for (a,r),(c,q) in zip(TELO,TELO[1:]):
        if a <= w <= c and c > a:
            return r+(q-r)*(w-a)/(c-a)


def ohrivac(q, u, v, s, h=31., r=4.):
    """A hot-blast stove with its dome, gallery and valves."""
    lathe(q,u,v,[(0.,r+.4),(2.,r+.4),(2.,r),(h-5.5,r),(h-3.2,.91*r),(h-1.4,.68*r),(h-.2,.33*r),(h+.2,.12*r)],T,22)
    for w in (6.,11.,16.,21.):
        lathe(q,u,v,[(w,r+.22),(w+.55,r+.22)],K,22,caps=False)
    ochoz(q,u,v,h-6.,r+1.5,12)
    q.vertical(u,v,h,h+2.6,.55,K,.4,n=6)
    potrubi(q,[(u,v-r+.4,14.),(u,v-r-3.,14.)],1.,S,8)
    q.vertical(u,v-r-1.4,12.4,16.6,.8,'Plech modrý',.8,n=8)
    potrubi(q,[(u+s*2.2,v-r+1.,4.),(u+s*2.2,v-r-2.6,4.),(u+s*2.2,v-r-2.6,0.)],.8,'Rez',6)
    q.tube((u-s*2.7,v-r+.6,0.),(u-s*2.7,v-r+.6,h-5.),.22,'Zábradlí',n=3)


def komin(q, u, v, h, r):
    """A brick chimney with steel hoops and a gallery."""
    k = lambda w: r*(1-.36*w/h)
    lathe(q,u,v,[(0.,1.5*r),(4.,1.5*r),(4.6,1.1*r),(5.,k(5.)),(h-3.,k(h-3)),(h-2.4,1.18*k(h)),(h,1.18*k(h)),(h,.8*k(h)),(h-2.,.8*k(h))],'Cihla tmavá',16)
    for w in kroky(9.,h-9.,9.5):
        lathe(q,u,v,[(w,k(w)+.14),(w+.5,k(w)+.13)],K,16,caps=False)
    ochoz(q,u,v,.86*h,k(.86*h)+1.3,12)
    q.tube((u-.8*r,v-.8*r,5.),(u-.62*k(h),v-.72*k(h),h-3.),.18,K,n=3)


def nastavba(q):
    """The Bolt Tower, a glass drum on top of the furnace with a ramp wound round it."""
    n, r = 24, 5.9
    patra = (50.8,55.2,58.7,62.3,66.8,71.2)
    lathe(q,0,0,[(49.6,6.8),(50.8,6.8)],K,n)
    for j,(w0,w1) in enumerate(zip(patra,patra[1:])):
        for i in range(n):
            (a,c),(e,f) = ((r*cos(t),r*sin(t)) for t in (tau*i/n,tau*(i+1)/n))
            m = 'Modré sklo' if (i+j)%7==0 else 'Sklo věže' if (7*i+3*j)%4 else 'Sklo věže tmavé'
            q.face([(a,c,w0),(e,f,w0),(e,f,w1),(a,c,w1)],m)
            q.tube((a,c,w1-1.35),(e,f,w1-1.35),.072,K,n=3)
        lathe(q,0,0,[(w1-.4,r+.28),(w1+.2,r+.28)],K,n,caps=False)
    for i in range(n):
        a, c = (r+.05)*cos(tau*i/n),(r+.05)*sin(tau*i/n)
        q.tube((a,c,50.8),(a,c,71.2),.13,K,n=3)
    # The ramp climbs to the terrace in two and three quarter turns.
    otacky, m, r0, r1 = 2.75, 88, 6.6, 9.7
    def bod(t, r, w=0.):
        a = 1.2+tau*otacky*t
        return r*cos(a), r*sin(a), 50.6+20.6*t+w
    for i in range(m):
        t, s = i/m,(i+1)/m
        q.face([bod(t,r0),bod(t,r1),bod(s,r1),bod(s,r0)],'Šedý plech')
        q.face([bod(s,r0,-.45),bod(s,r1,-.45),bod(t,r1,-.45),bod(t,r0,-.45)],K)
        q.face([bod(t,r1,-.45),bod(s,r1,-.45),bod(s,r1,.12),bod(t,r1,.12)],'Světlo rampy')
        q.face([bod(s,r0,-.45),bod(t,r0,-.45),bod(t,r0,.12),bod(s,r0,.12)],K)
        for w in (.7,1.35):
            q.tube(bod(t,r1,w),bod(s,r1,w),.13,K,n=3)
        if i%2 == 0:
            q.tube(bod(t,r1),bod(t,r1,1.35),.12,K,n=3)
        if i%4 == 0:
            q.tube(bod(t,r,-.3),bod(t,r1-.1,-.4),.24,K,n=3)
        if i in (2,11,16,17,22,41,46,63,76,79):
            u,v,w = bod(t,8.61,.016)
            q.vertical(u,v,w,w+.91,.203,'213347',.181,5)
            q.vertical(u,v,w+.79,w+1.47,.266,('f39d37','9a4c41','426e8a','e3ddc9')[i%4],.211,5)
            q.vertical(u,v,w+1.47,w+1.81,.141,'dc9f74',.137,5)
    lathe(q,0,0,[(71.2,9.9),(71.9,10.2)],K,24)
    zabradli(q,kruh(10.,18,71.9),step=99.,closed=True)
    lathe(q,0,0,[(71.9,3.4),(74.6,3.4)],'Sklo věže',12)
    lathe(q,0,0,[(74.6,4.4),(75.1,4.4),(75.9,1.2),(76.1,.3)],K,12)
    q.tube((0,0,76.),(0,0,79.4),.16,K,n=4)
    q.vertical(0,0,79.3,80.,.34,'Maják',.34,n=6)


def pec(q, u, smer=1, vez=False, ohrivace=3):
    """A blast furnace in its tower. smer is the side of the stoves. The dust catcher is on the other one or behind."""
    q, s, e = Stavba(q,u), smer, 1.12 if vez else 1.
    # Casting floor, hearth, bosh and shaft with the cooling hoops.
    q.block(0,0,8.1,25.,21.,1.2,T)
    zabradli(q,[(-12.5,8.,8.7),(-12.5,-10.5,8.7),(12.5,-10.5,8.7),(12.5,8.,8.7)])
    for i in range(6):
        q.block(-11.6+4.64*i,-9.6,3.6,1.1,1.1,7.8,'Beton')
    q.block(0,1.,3.6,17.,14.,7.8,'Cihla tmavá')
    for i in range(3):
        tabule(q,(-8.5,-6.),(8.5,-6.),3.6+4.9*i,2.8,.4,6.,svetlo(.8),.08,1.2)
    lathe(q,0,0,[(w,r*e) for w,r in TELO],'Rez',20)
    for w in kroky(23.5,42.,3.1):
        lathe(q,0,0,[(w,e*telo(w)+.3),(w+.7,e*telo(w+.7)+.3)],T,20,caps=False)
    venec = kruh(8.6,16,15.6)
    for a,c in strany(venec):
        q.tube(a,c,1.05,S,n=7)
    for x,y,w in kruh(8.4,12,14.8):
        q.tube((x,y,w),(.68*x,.68*y,11.6),.42,'Rez',n=5)
    # The tower: open towards the viewer at the tuyeres, platforms with yellow handrails above.
    ram(q,0,0,16.5*e,16.5,[0.,8.7,17.,25.,33.,41.,49.4],t=1.25,kriz=.6,vynech=((1,0),(2,0),(4,0)))
    for w,a,l,o in ((17.,19.5,18.5,0.),(25.,20.,17.8,s*1.5),(33.,18.5,18.,0.),(41.,21.5,17.8,-s*1.8),(49.4,20.,19.,0.)):
        plosina(q,o,0.,w,a*e,l)
        for i in (-1,-.33,.33,1):     # work lights along the front edge
            q.tube((o+i*(a*e/2-.4),-l/2+.3,w),(o+i*(a*e/2-.4),-l/2+.3,w+2.6),.1,K,n=3)
            q.block(o+i*(a*e/2-.4),-l/2+.3,w+2.7,.55,.55,.4,'opal')
    for i,w in enumerate((8.7,17.,25.,33.,41.)):
        k = -1 if i%2 else 1
        schody(q,(-s*7.8*e,-9.6-(i%2),w),(s*.6,-9.6-(i%2),w+(8.3 if i == 0 else 8.)),1.5) if k > 0 else \
            schody(q,(s*.6,-9.6-(i%2),w),(-s*7.8*e,-9.6-(i%2),w+8.),1.5)
    for x,y,w,a,l,h,m in ((s*6.4,-5.6,25.,5.,5.,4.4,'Plech modrý'),(-s*6.6,-4.6,41.,5.4,5.6,4.,'Plech'),
                          (s*7.8,3.,33.,4.,8.,4.2,'Plech zelený'),(-s*6.8,4.,17.,5.,6.,4.6,'Plech')):
        q.block(x,y,w+h/2,a,l,h,m)
        tabule(q,(x-a/2,y-l/2),(x+a/2,y-l/2),a/2,.6*a,w+.35*h,w+.75*h,svetlo(.8),.08)
    for x,y,r in ((-s*9.2,-6.6,.6),(-s*9.2,-4.6,.6),(s*9.4,-2.,.8),(-s*9.4,3.,1.1),(s*9.4,5.,1.1)):
        potrubi(q,[(x*e,y,0.),(x*e,y,43.5-r),(.45*x,.45*y,45.5)],r,'Rez',6 if r < 1 else 8,spoje=0. if r < 1 else 7.)
    # Uptakes, downcomer and dust catcher.
    lapac, zad = (-21.*s,-1.) if vez else (-9.*s,27.)
    if vez:
        potrubi(q,[(-s*2.,0,44.6),(-s*9.5,-.6,48.2),(lapac,zad,36.5),(lapac,zad,32.)],1.9,S,12,spoje=5.)
    else:
        for k in (-1,1):
            potrubi(q,[(0,k*2.4,47.),(0,k*2.4,58.),(-s*3.,k*.6,63.),(-s*6.,0.,62.)],1.35,S,8)
        potrubi(q,[(-s*3.,0,63.4),(-s*5.,6.,62.),(lapac,zad,39.),(lapac,zad,32.)],1.9,S,12,spoje=5.)
        q.vertical(0,0,49.4,55.,2.8,T,2.,n=12)
    for x,y in ((3.4,3.4),(-3.4,3.4),(-3.4,-3.4),(3.4,-3.4)):
        q.tube((lapac+x,zad+y,0.),(lapac+x,zad+y,14.),.55,K,n=4)
        q.tube((lapac+x,zad+y,0.),(lapac-y,zad+x,11.),.28,K,n=3)
    lathe(q,lapac,zad,[(5.,.9),(7.,1.2),(12.5,5.),(27.,5.),(30.6,3.4),(33.,1.9)],'Rez',18)
    for w in (13.,18.,23.):
        lathe(q,lapac,zad,[(w,5.25),(w+.6,5.25)],T,18,caps=False)
    for w in (11.6,27.4):
        ochoz(q,lapac,zad,w,6.4,14)
    # The incline of the skip hoist, now a glazed lift.
    horni, dolni = Vector((s*3.2,-9.5,47.5)),Vector((s*19.,-31.,4.))
    mrizovina(q,horni,dolni,4.6,4.,K,4.6,.75,T)
    q.block(s*3.,-8.,50.6,6.,5.,4.4,'Plech')
    kabina = horni.lerp(dolni,.46)
    q.block(kabina.x,kabina.y,kabina.z+3.4,3.8,4.6,4.4,'Sklo věže')
    q.block(kabina.x,kabina.y,kabina.z+5.9,4.2,5.,.6,'Zábradlí')
    # Stoves with the hot-blast main in front and the gas main above.
    rada = [s*(18.5+9.4*i) for i in range(ohrivace)]
    for i,x in enumerate(rada):
        ohrivac(q,x,4.,s,31.-.9*(i%2))
    potrubi(q,[(s*8.,-3.2,15.6),(s*12.5,-4.2,14.2),(rada[-1]+s*5.6,-4.2,14.2)],1.35,S,10,spoje=4.7)
    potrubi(q,[(s*10.,10.,24.),(rada[-1]+s*2.,10.,24.),(rada[-1]+s*7.,10.,17.),(rada[-1]+s*7.,10.,3.)],1.6,'Rez',10,spoje=6.)
    q.block((rada[0]+rada[-1])/2,-1.6,9.6,abs(rada[-1]-rada[0])+9.,3.,.5,K)
    zabradli(q,[(rada[0]-s*4.4,-3.1,9.9),(rada[-1]+s*4.4,-3.1,9.9)])
    komin(q,rada[-1]+s*(4.6 if vez else -4.),13.,71.,3.1)
    if vez:
        nastavba(q)
    else:
        # The deck of the assembly crane reaches out over the front.
        for x in (-8.2,8.2):
            for y in (-8.2,8.2):
                q.tube((x,y,49.4),(x,y,60.),.6,K,n=4)
            q.tube((x,-8.2,49.4),(x,8.2,60.),.3,K,n=3)
            mrizovina(q,(x,-14.5,60.),(x,10.,60.),1.6,2.6,K,3.6,.5)
        plosina(q,0.,6.,60.4,18.,9.,K)
        mrizovina(q,(-9.6,-12.,62.6),(9.6,-12.,62.6),1.6,2.2,K,3.4,.45)


def lici_hala(q, u, v, w, l, h, hreben):
    """A cast house with its gable to the viewer, brown above and glazed in teal below."""
    p = Stavba(q,u,v,0.,pi/2)
    rohy = pudorys(l,w)
    for a,c in strany(rohy):
        p.face([(*a,0.),(*c,0.),(*c,h),(*a,h)],T)
        L = hypot(c[0]-a[0],c[1]-a[1])
        n = round(L/3.4)
        for i in range(n):
            tabule(p,a,c,L*(i+.5)/n,2.6,.42*h,.84*h,('Plech zelený','Plech zelený','amber','cool')[(3*i+n)%4],.1)
    sedlo(p,l,w,h,hreben,'Plech',.8,.4,'Plech')
    p.block(0,0,hreben+.9,.7*l,.16*w,2.4,'Plech')
    for i in range(5):
        x = -l/2-.82
        k = (i-2)*w/6
        p.block(x,k,h+.5*(hreben-h)*(1-abs(k)/(w/2)),.2,.35,(hreben-h)*(1-abs(k)/(w/2)),K)


PECE = ((0.,1,True,3),(-104.,1,False,3),(-139.,-1,False,2))
b = city_parts()
Z = Stavba(b,0.,0.,0.,OSA,M)
for u,s,vez,n in PECE:
    pec(Z,u,s,vez,n)
lici_hala(Z,-3.,23.,27.,24.,9.,27.)
lici_hala(Z,-121.5,3.,15.4,24.,11.,30.)
# Ore bunkers along the front, with the conveyor on top.
for u,w in ((29.,30.),(-83.,34.)):
    q = Stavba(Z,u,-30.)
    for a,c in strany(pudorys(w,9.)):
        q.face([(*a,-.5),(*c,-.5),(*c,7.5),(*a,7.5)],'Cihla')
        L = hypot(c[0]-a[0],c[1]-a[1])
        for i in range(round(L/4.6)):
            tabule(q,a,c,L*(i+.5)/round(L/4.6),2.6,1.2,5.6,svetlo(.5),.08,1.1)
    q.block(0,0,7.9,w+1.,10.,.8,'Beton')
    sedlo(Stavba(q,0,0,8.3),w-2.,5.4,3.4,5.2,'Plech',.5,.3,'Plech')
    for x in (-1,1):
        q.face([(-w/2+1.,x*2.7,8.3),(w/2-1.,x*2.7,8.3),(w/2-1.,x*2.7,11.7),(-w/2+1.,x*2.7,11.7)][::-x],'Plech')
        q.face([(x*(w/2-1.),-2.7,8.3),(x*(w/2-1.),2.7,8.3),(x*(w/2-1.),2.7,11.7),(x*(w/2-1.),-2.7,11.7)][::x],'Plech')
b.draw('Vysoké pece',0,0,0)

# The white membrane over the entrance spreads like a pair of wings.
b = city_parts()
q = Stavba(b,*zavod(-3.,-17.),0.,OSA,M)
for s in (-1,1):
    hrana = [(s*u,-6.+.035*u*u,5.6+.5*u-.012*u*u) for u in range(0,17,2)]
    zadni = [(s*u*.8,5.+.02*u*u,6.4+.2*u) for u in range(0,17,2)]
    for (p,r),(e,f) in zip(zip(hrana,hrana[1:]),zip(zadni,zadni[1:])):
        for k in (0,1):
            z = lambda q_: (q_[0],q_[1],q_[2]-.25*k)
            q.face([z(p),z(r),z(f),z(e)][::s*(1-2*k)],'Membrána')
    for u,v,w in (hrana[3],hrana[-1],zadni[-2]):
        q.tube((u,v,0.),(u,v,w),.24,'Šedý plech',n=5)
q.block(0,1.5,2.4,12.,4.,4.8,'Sklo věže')
b.draw('Vstup',0,0,0)


# Slag ladles and a shunter on the siding in front of the pipes.
VLECKA = Cesta([zavod(-122.,-42.),zavod(-80.,-42.),zavod(-46.,-42.),zavod(-14.,-39.)])
b = city_parts()
halt = kroky(0.,VLECKA.length,.8)
pas(b,VLECKA,halt,[(-.32,.04),(-.24,.09),(.24,.09),(.32,.04)],'Štěrk')
for u in (-.12,.1):
    pas(b,VLECKA,halt,[(u-.0,.115),(u+.03,.115)],'Kolej')
for i,s in enumerate(kroky(6.6,VLECKA.length-1.1,1.62)):
    x, d, h = VLECKA.at(s)
    q = Stavba(b,x,d,.11,h,M)
    for u in (-3.2,3.2):
        q.block(u,0,.7,2.6,2.,1.1,'iron')
    if i == 5:
        q.block(0,0,1.7,9.4,2.8,1.,'iron')
        q.block(-1.8,0,3.3,5.4,2.2,2.4,'Zábradlí')
        q.block(2.5,0,3.9,2.8,2.8,3.6,'Zábradlí')
        q.block(2.5,0,4.6,2.9,2.9,1.2,'cool')
        q.block(2.5,0,5.9,3.2,3.2,.4,K)
        continue
    q.block(0,0,1.5,9.,2.4,.6,K)
    lathe(q,0,0,[(1.9,.9),(2.5,1.7),(5.2,2.3),(5.5,2.6),(5.9,2.6),(5.9,2.1),(5.,1.9)],'Rez' if i%2 else T,14)
    for y in (-2.4,2.4):
        q.block(0,y,3.6,1.6,.5,3.6,K)
b.draw('Vlečka',0,0,0)


group('11  •  Gong a potrubní mosty')
GONG, KG = (-5.7,7.3), .8*M
b = city_parts()
g = Stavba(b,*GONG,0.,OSA,KG)
lathe(g,0,0,[(-.6,32.),(12.6,32.),(12.6,30.)],T,48)
lathe(g,0,0,[(12.6,30.),(25.6,30.),(27.4,28.6),(29.4,21.),(30.8,12.),(31.2,7.4)],'Zvon',48)
for i in range(48):
    a = tau*(i+.5)/48
    g.block(32.15*cos(a),32.15*sin(a),6.,.55,.55,13.2,K)
    if i%2:
        g.block(30.1*cos(a),30.1*sin(a),19.1,.36,.36,12.8,'Šedý plech')
lathe(g,0,0,[(19.,30.25),(19.6,30.25)],'Šedý plech',48,caps=False)
lathe(g,0,0,[(31.2,7.4),(33.4,7.4)],'Sklo věže',20)
lathe(g,0,0,[(33.4,8.2),(33.9,8.2),(34.9,4.6),(35.3,.6)],'Šedý plech',20)
# The guide frame of the gasholder: columns, two rings with walkways and crosses between them.
sloupy = [(34.2*cos(tau*i/24),34.2*sin(tau*i/24)) for i in range(24)]
for i,(u,v) in enumerate(sloupy):
    g.tube((u,v,-.5),(u,v,33.),.62,K,n=4)
    g.tube((u*1.05,v*1.05,-.5),(u*1.005,v*1.005,12.),.4,K,n=3)
    e, f = sloupy[(i+1)%24]
    for w0,w1 in ((13.2,22.6),(22.6,32.)):
        g.tube((u,v,w0),(e,f,w1),.24,K,n=3)
        g.tube((e,f,w0),(u,v,w1),.24,K,n=3)
    for w in (13.2,22.6,30.6,32.6):
        g.tube((u,v,w),(e,f,w),.42,K,n=4)
for w,r in ((13.2,35.8),(32.7,35.8)):
    n = 48
    for i in range(n):
        (a,c),(e,f) = ((cos(t),sin(t)) for t in (tau*i/n,tau*(i+1)/n))
        g.face([(33.4*a,33.4*c,w),(r*a,r*c,w),(r*e,r*f,w),(33.4*e,33.4*f,w)],K)
        g.face([(33.4*e,33.4*f,w-.3),(r*e,r*f,w-.3),(r*a,r*c,w-.3),(33.4*a,33.4*c,w-.3)],K)
    zabradli(g,kruh(r,24,w),step=99.,closed=True,t=.16)
q = Stavba(g,-6.,-32.6)
q.block(0,0,2.6,17.,6.,5.6,'Sklo věže')
q.block(0,-.4,5.9,19.,8.,1.,'Šedý plech')
b.draw('Gong',0,0,0)
plots.reserve(*GONG,10.4,10.4,fixed=True)

# The brick water tower behind the Gong.
b = city_parts()
q = Stavba(b,-9.3,13.6,0.,OSA,.92*M)
lathe(q,0,0,[(0.,4.6),(4.,3.4),(27.,2.9),(30.,4.4),(33.,7.6),(34.,7.6)],'Beton',14)
lathe(q,0,0,[(34.,7.3),(43.,7.3),(43.,7.8),(44.,7.8),(46.6,3.),(47.,2.4),(49.,2.4),(50.,.4)],'Cihla',14)
for i in range(14):
    a = tau*(i+.5)/14
    q.block(7.1*cos(a),7.1*sin(a),39.4,1.,1.,3.6,'smoke')
b.draw('Vodojem',0,0,0)

b = city_parts()
Z = Stavba(b,0.,0.,0.,OSA,M)


def kozlik(q, u, v, w, a=5.):
    """A trestle under the pipes."""
    for s in (-1,1):
        q.tube((u,v+s*(.5*a+1.),0.),(u,v+s*.42*a,w),.5,K,n=4)
    q.tube((u,v-.5*a-1.,w-.3),(u,v+.5*a+1.,w-.3),.55,K,n=4)
    q.tube((u,v-.5*a-1.,.6),(u,v+.42*a,w-.6),.26,K,n=3)
    q.tube((u,v+.5*a+1.,.6),(u,v-.42*a,w-.6),.26,K,n=3)


def most(q, u0, u1, v, w):
    """Two gas mains and a walkway side by side on trestles."""
    potrubi(q,[(u0,v+1.5,w+1.7),(u1,v+1.5,w+1.7)],1.7,S,12,spoje=8.)
    potrubi(q,[(u0,v-1.9,w+1.),(u1,v-1.9,w+1.)],.95,'Rez',8,spoje=8.)
    q.block((u0+u1)/2,v-3.9,w,abs(u1-u0),1.6,.35,K)
    zabradli(q,[(u0,v-4.6,w+.1),(u1,v-4.6,w+.1)])
    for u in kroky(u0+3.,u1-3.,13.):
        kozlik(q,u,v-.6,w)


most(Z,-172.,-27.,-17.,12.5)
# Seat each bend inside a short collar. The old first metre coincided
# exactly with the last metre of the straight run on the bridge.
for v,z,r in ((-15.5,14.2,1.92),(-18.9,13.5,1.12)):
    Z.tube((-27.47,v,z),(-26.53,v,z),r,S,n=12)
potrubi(Z,[(-26.92,-15.5,14.2),(-21.,-15.5,14.2),(-21.,-6.,20.),(-21.,-3.,24.)],1.7,S,12)
potrubi(Z,[(-26.92,-18.9,13.5),(-14.5,-18.9,13.5),(-14.5,-13.,11.),(11.,-13.,11.),(15.,-9.,9.5),(42.,-9.,9.5)],.95,'Rez',8,spoje=8.)
for u in (-10.,0.,9.):
    kozlik(Z,u,-13.,10.,2.4)
for u in (20.,30.,40.):
    kozlik(Z,u,-9.,8.6,2.4)
# The covered conveyor climbs from the mine to the furnaces.
dolni, horni = Vector((-62.,-78.,14.)),Vector((-92.,-30.,30.))
mrizovina(Z,dolni,horni,4.,4.2,K,5.,.5,T)
smer = (horni-dolni).normalized()
g_ = Vector((-smer.y,smer.x,0.)).normalized()
for s in (-1,1):
    o = g_*1.6*s
    Z.face([dolni+o+up*.6,horni+o+up*.6,horni+o+up*4.,dolni+o+up*4.][::-s],'Plech')
Z.face([dolni-g_*2.+up*4.4,horni-g_*2.+up*4.4,horni+g_*2.+up*4.4,dolni+g_*2.+up*4.4],'Plech')
for t in (.3,.62,.9):
    p = dolni.lerp(horni,t)
    for s in (-1,1):
        Z.tube((p.x+3.*s,p.y+2.*s,0.),(p.x+1.4*s,p.y+s,p.z),.55,K,n=4)
Z.block(-92.,-28.,18.,9.,9.,36.,'Plech')
Z.block(-92.,-28.,36.8,10.4,10.4,1.4,K)
for i in range(4):
    tabule(Z,(-96.5,-32.5),(-87.5,-32.5),4.5,5.6,4.+8.*i,8.+8.*i,svetlo(.7),.1)
b.draw('Potrubní mosty',0,0,0)

b = city_parts()
q = Stavba(b,*zavod(-66.,64.),0.,OSA+.05,M)      # the power house of the blowers
hala(q,58.,24.,13.,21.,'Cihla','Šedý plech')
b.draw('VI. energetická ústředna',0,0,0)

# The new science centre behind the stoves, all mirrors under a folded white roof.
b = city_parts()
q = Stavba(b,4.9,15.,0.,-.1,.78)
obrys = [(-3.3,-1.7),(3.1,-2.3),(4.,1.4),(-2.5,2.4)]
vysky = (1.5,2.5,2.1,1.3)
for (a,c),(z,y) in zip(strany(obrys),strany(vysky)):
    n = 9 if abs(a[0]-c[0]) > 3 else 5
    for i in range(n):
        p, e = (tuple(a[j]+(c[j]-a[j])*t for j in (0,1)) for t in (i/n,(i+1)/n))
        z0, z1 = z+(y-z)*i/n,z+(y-z)*(i+1)/n
        for j in range(3):
            q.face([(*p,z0*j/3),(*e,z1*j/3),(*e,z1*(j+1)/3),(*p,z0*(j+1)/3)],('Zrcadlo','Zrcadlo tmavé')[(i+j+n)%2])
        q.tube((*p,0.),(*p,z0),.022,'Šedý plech',n=3)
strecha = [(1.06*u,1.08*v,z+.02) for (u,v),z in zip(obrys,vysky)]
q.face([(u,v,z+.14) for u,v,z in strecha],'Šedý plech')
q.face(strecha[::-1],'Šedý plech')
for (a,c,z),(e,f,y) in strany(strecha):
    q.face([(a,c,z),(e,f,y),(e,f,y+.14),(a,c,z+.14)],'Membrána')
oko = [(.6+1.3*cos(tau*i/18),.1+.62*sin(tau*i/18),2.34-.08*cos(tau*i/18)) for i in range(18)]
q.face(oko,'Zrcadlo')
b.draw('Velký svět techniky',0,0,0)
plots.reserve(4.9,15.,6.2,4.4,-.1,fixed=True)
for u0,u1,v0,v1 in ((-30.,48.,-36.,40.),(-152.,-62.,-36.,34.),(-175.,-28.,-24.,-12.)):
    plots.reserve(*zavod((u0+u1)/2,(v0+v1)/2),(u1-u0)*M,(v1-v0)*M,OSA,fixed=True)


group('12  •  Důl Hlubina')
JAMA, KL = (-6.7,-13.6), .18
W = 'Věž Hlubina'
b = city_parts()
q = Stavba(b,*JAMA,0.,KL,M)
# The guide tower, two raking legs towards the engine house and two decks with the winding wheels.
ram(q,0,0,8.4,8.4,[0.,12.,20.,28.,36.,44.],W,1.05,.5,((0,0),))
for y in (-5.6,5.6):
    noha, hlava = Vector((-27.,1.25*y,0.)),Vector((-3.4,.74*y,43.))
    for o in (-1.2,1.2):
        q.tube(noha+Vector((o*1.2,0,0)),hlava+Vector((o,0,0)),.62,W,n=4)
    for i in range(11):
        a, c = (noha.lerp(hlava,(i+k)/11) for k in (0,1))
        k = 1 if i%2 else -1
        q.tube(a+Vector((1.3*k,0,0)),c-Vector((1.3*k,0,0)),.3,W,n=3)
for t in (.36,.7):
    a = Vector((-27.,-7.,0.)).lerp(Vector((-3.4,-4.1,43.)),t)
    q.tube(a,(a.x,-a.y,a.z),.45,W,n=4)
for w,a in ((36.,13.),(44.,14.)):
    plosina(q,0,0,w,a,11.,W,W)
for w,x in ((38.8,-1.5),(46.8,1.5)):
    for y in (-2.2,2.2):
        for (p,r),(e,f) in strany([(2.5*cos(tau*i/14),2.5*sin(tau*i/14)) for i in range(14)]):
            q.tube((x+p,y,w+r),(x+e,y,w+f),.26,T,n=4)
        for i in range(7):
            q.tube((x,y,w),(x+2.4*cos(tau*i/7),y,w+2.4*sin(tau*i/7)),.13,T,n=3)
        q.tube((x-1.6,y,w+1.9),(-60.,y,9.),.1,K,n=3)
sedlo(Stavba(q,0,0,50.05),15.,11.,0.,2.,'Šedý plech',.5,.3,'Šedý plech')
for x,y in ((-6.6,-4.8),(6.6,-4.8),(6.6,4.8),(-6.6,4.8)):
    q.tube((x,y,44.),(x,y,50.),.4,W,n=4)
b.draw('Hlubina • těžní věž',0,0,0)

b = city_parts()
q = Stavba(b,*JAMA,0.,KL,M)
hala(Stavba(q,4.,1.),24.,20.,13.,18.,'Cihla','Plech',5.,2.8,0.)
hala(Stavba(q,-62.,0.),24.,26.,12.,19.,'Cihla tmavá','Břidlice',5.,2.8,0.,lem='Cihla')
hala(Stavba(q,-33.,18.),34.,15.,10.,15.5,'Cihla','Šedý plech')
komin(q,-46.,16.,46.,2.2)
# The old baths, white with orange trim.
k_ = Stavba(q,-20.,-34.,0.,-.06)
hala(k_,46.,15.,11.,18.,'Omítka','Taška',5.8,2.2,0.,.55,'Cihla světlá')
hala(Stavba(k_,-12.,-1.,0.,pi/2),20.,13.,12.,19.,'Omítka','Taška',5.8,2.4,0.,.55,'Cihla světlá')
hala(Stavba(q,20.,-24.),22.,14.,8.,13.,'Cihla','Taška tmavá',5.,2.8,0.)
b.draw('Hlubina • budovy',0,0,0)
for u,v,w,l in ((4.,1.,26.,24.),(-62.,0.,28.,30.),(-33.,18.,38.,18.),(-20.,-34.,50.,24.),(20.,-24.,25.,17.),(-46.,16.,8.,8.),(-20.,0.,16.,18.)):
    c, s = cos(KL)*M,sin(KL)*M
    plots.reserve(JAMA[0]+c*u-s*v,JAMA[1]+s*u+c*v,w*M,l*M,KL,fixed=True)

# The concrete coal tower of the coking plant stands between mine and furnaces.
b = city_parts()
q = Stavba(b,-16.6,-10.6,0.,OSA,M)
for x in (-6.,0.,6.):
    for y in (-5.4,5.4):
        q.block(x,y,5.,1.6,1.6,10.6,'Beton')
q.block(0,0,22.,15.,13.,24.,'Beton')
q.block(0,0,34.6,16.,14.,1.4,'Beton')
q.block(-2.,0,38.,9.,9.,6.,'Beton')
for a,c in strany(pudorys(15.,13.)):
    L = hypot(c[0]-a[0],c[1]-a[1])
    for i in range(3):
        for j in range(3):
            tabule(q,a,c,L*(i+.5)/3,2.,14.+6.6*j,17.+6.6*j,svetlo(.3),.1)
        q.block(*((a[k]+(c[k]-a[k])*(i+1)/4)*1.01 for k in (0,1)),22.,.7,.7,24.,'Beton')
b.draw('Uhelná věž',0,0,0)
plots.reserve(-16.6,-10.6,2.6,2.4,OSA,fixed=True)

# Trojhalí, two old halls of the Karolina side by side, with glazed gables.
b = city_parts()
q = Stavba(b,-17.,-28.4,0.,pi/2-.22,M)
for y,l in ((-13.,24.),(12.,24.)):
    hala(Stavba(q,0,y),52.,l,13.,21.,'Cihla','Šedý plech',6.5,3.6,.34,.6)
    p = Stavba(q,0,y)                 # one tall window fills the gable
    tabule(p,(-26.,l/2),(-26.,-l/2),l/2,18.,.6,17.4,'Cihla světlá',.8,8.)
    tabule(p,(-26.,l/2),(-26.,-l/2),l/2,16.6,.9,16.7,'honey',.9,7.4)
    for i in range(1,8):
        v = 8.3-2.075*i
        p.block(-27.,v,.5*(9.3+7.4*sqrt(1-(v/8.3)**2)),.3,.34,9.3+7.4*sqrt(1-(v/8.3)**2),K)
    for w in (4.,9.3):
        p.block(-26.95,0.,w,.26,16.4,.4,K)
b.draw('Trojhalí',0,0,0)
plots.reserve(-17.,-28.4,8.4,8.6,-.22,fixed=True)


group('13  •  Kolonie a Vítkovice')


def stitek(q, u, v, z, k, bok, sklon, zed, strecha, okno, w):
    """A small gable that grows out of a roof: k is half its width, bok the height of its cheeks."""
    vrch, zpet = bok+1.05*k, (bok+1.05*k)/sklon
    q.face([(u-k,v,z-.1),(u+k,v,z-.1),(u+k,v,z+bok),(u,v,z+vrch),(u-k,v,z+bok)],zed)
    tabule(q,(u-k,v),(u+k,v),k,w,okno,okno+1.5*w,svetlo(),.012,.4*w)
    for s in (-1,1):
        q.face([(u+s*k,v,z-.1),(u+s*k,v+bok/sklon,z+bok),(u+s*k,v,z+bok)][::s],zed)
        q.face([(u+s*(k+.05),v-.05,z+bok-.03),(u+s*(k+.05),v+zpet*.55,z+bok-.03),(u,v+zpet,z+vrch+.03),(u,v-.05,z+vrch+.03)][::s],strecha)


def dum(b, x, d, turn, w, l, patra, zed, strecha, sklon=.85, z=None, lem='Cihla žlutá', podlazi=.42, share=.4, stity=False):
    """A brick house with its ridge along the front. With stity there is a gable over each of its two doors."""
    q = Stavba(b,x,d,teren(x,d) if z is None else z,turn)
    h, rohy = podlazi*patra+.08, pudorys(w,l)
    hreben = h+sklon*l/2
    for a,c in strany(rohy):
        q.face([(*a,-.15),(*c,-.15),(*c,h),(*a,h)],zed)
        L, celo = hypot(c[0]-a[0],c[1]-a[1]), a[1] == c[1] == -l/2
        n = max(1,round(L/.42))
        for j in range(patra):
            for i in range(n):
                s, z0 = L*(i+.5)/n, .13+podlazi*j
                if j == 0 and celo and (min(abs(s-(.5+k)*w) for k in (-.27,.27)) < .21 if stity else i in (0,n-1)):
                    continue
                tabule(q,a,c,s,.2,z0-.02,z0+.24,lem,.008)
                tabule(q,a,c,s,.145,z0,z0+.215,svetlo(share),.014)
        if celo:
            for k in (-.27,.27) if stity else (-.5+.5/n,.5-.5/n):
                tabule(q,a,c,(.5+k)*w,.2,-.04,.31,lem,.009,.08)
                tabule(q,a,c,(.5+k)*w,.14,-.04,.27,'timber',.016,.06)
    sedlo(q,w,l,h,hreben,strecha,.09,.045,zed)
    for s in (-1,1):
        a, c = ((w/2,-l/2),(w/2,l/2)) if s > 0 else ((-w/2,l/2),(-w/2,-l/2))
        tabule(q,a,c,l/2,.18,h+.05,h+.27,svetlo(share),.012)
    for s in (-.3,.3):
        q.block(s*w,.0,hreben+.08,.15,.15,.36,'Cihla světlá')
        q.block(s*w,.0,hreben+.27,.18,.18,.04,'Beton')
    if stity:
        for u in (-.27*w,.27*w):
            stitek(q,u,-l/2-.02,h,.31,.12,sklon,zed,strecha,h-.02,.15)
    else:
        for u in (-.3*w,0.,.3*w):
            stitek(q,u,-.36*l,h+sklon*.14*l,.14,.18,sklon,zed,strecha,h+sklon*.14*l,.13)


# The gabled colony of the ironworks: brick houses for two families, each with a garden.
DOMKY = []                            # x, d, bearing, width
ULICE = (8.1,16.6,25.1)               # its streets, as offsets from Místecká
b, r = city_parts(), Random(5)
JIH = MISTECKA.station(-5.)
for ulice in ULICE:
    for strana in (-1,1):             # both rows turn their fronts to the street
        s = 4.+r.uniform(0,1.5)
        while s < JIH:
            w, l = r.choice((2.5,2.7,2.7,3.6)),r.uniform(1.36,1.5)
            x, d, h = MISTECKA.at(s+w/2,ulice+2.35*strana)
            s += w+r.uniform(.8,1.15)
            if abs(x) > sirka(d)+5. or not -53. < d < -5.5:
                continue
            smer = h+(pi if strana > 0 else 0.)
            dum(b,x,d,smer,w,l,2,r.choice(('Cihla','Cihla','Cihla světlá','Cihla tmavá','Omítka')),
                r.choice(('Taška','Taška','Taška tmavá','Břidlice')),r.uniform(.8,.95),podlazi=.45,stity=True)
            plots.reserve(x,d,w+.25,l+.25,h,fixed=True)
            DOMKY.append((x,d,smer,w))
b.draw('Štítová kolonie',0,0,0)
b = city_parts()
for u in ULICE:
    halt = [s for s in kroky(2.,JIH+3.,.8) if abs(MISTECKA.at(s,u)[0]) < sirka(MISTECKA.at(s,u)[1])+6.5]
    pas(b,MISTECKA,halt,[(u-.85,.0),(u-.85,.09),(u-.55,.09),(u-.55,.05)],'Dlažba')
    pas(b,MISTECKA,halt,[(u-.55,.05),(u+.55,.05)],'Asfalt')
    pas(b,MISTECKA,halt,[(u+.55,.05),(u+.55,.09),(u+.85,.09),(u+.85,.0)],'Dlažba')
b.draw('Kolonie • ulice',0,0,0)
# Sheds, beds and garden fences behind the houses.
b = city_parts()
for x,d,h,w in DOMKY:
    q = Stavba(b,x,d,teren(x,d),h)
    for u in (-.27*w,.27*w):
        if r.random() < .55:
            q.block(u,1.66,.15,.5,.36,.36,'timber')
            sedlo(Stavba(q,u,1.66),.5,.36,.33,.47,'Taška tmavá',.04,.02,'timber')
        else:
            q.block(u,1.5,.03,.7,.5,.1,'earth')
            for i in range(3):
                q.block(u,1.36+.14*i,.09,.62,.06,.07,r.choice(('5f8a3c','87a548','d8a13f')))
    for a,c in (((-w/2-.35,.7),(-w/2-.35,1.95)),((0.,.75),(0.,1.95)),((-w/2-.35,-1.36),(w/2+.35,-1.36))):
        L = hypot(c[0]-a[0],c[1]-a[1])
        q.tube((*a,.17),(*c,.17),.014,'joinery',n=3)
        for i in range(round(L/.2)):
            t = i*.2/L
            q.block(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t,.1,.05,.05,.24,'joinery')
b.draw('Kolonie • zahrady',0,0,0)

# Mírové náměstí: tenements, the town hall and the basilica of Saint Paul with its separate bell tower.
b = city_parts()
for x,d,turn,w,l,n,zed in ((15.2,-2.4,.06,3.4,1.9,3,'Cihla'),(19.4,-2.,.06,3.8,1.9,3,'Cihla světlá'),(23.8,-1.6,.06,3.6,1.9,3,'Cihla tmavá'),
                           (25.4,4.2,.1,3.4,1.9,3,'Cihla'),(24.6,10.2,.08,3.4,2.,3,'Cihla světlá'),(14.6,15.4,.05,2.8,1.9,3,'Cihla tmavá')):
    dum(b,x,d,turn,w,l,n,zed,'Taška tmavá',.8,podlazi=.44)
    plots.reserve(x,d,w+.4,l+.4,turn,fixed=True)
b.draw('Vítkovice • domy',0,0,0)
b = city_parts()
RADNICE = (20.7,8.6)
dum(b,*RADNICE,.1,3.9,2.,3,'Cihla','Břidlice',.95,podlazi=.5)
q = Stavba(b,*RADNICE,0.,.1)
q.block(0.,-1.08,.95,1.2,.3,2.1,'Cihla')
for i in range(4):                    # the stepped gable
    q.block(0.,-1.08,2.1+.22*i,1.2-.28*i,.24,.24,'Cihla')
    q.block(0.,-1.08,2.235+.22*i,1.26-.28*i,.3,.035,'Cihla žlutá')
for i in range(2):
    for j in range(3):
        tabule(q,(-.6,-1.23),(.6,-1.23),.34+.52*i,.26,.5+.5*j-.4*(j == 0),.84+.5*j,svetlo(.7),.012,.1)
lathe(q,0.,0.,[(1.9,.3),(3.1,.3),(3.1,.36),(3.2,.36),(3.9,.05),(4.3,.02)],'copper',8)
b.draw('Vítkovická radnice',0,0,0)
plots.reserve(*RADNICE,4.3,2.8,.1,fixed=True)
b = city_parts()
KOSTEL = (16.6,10.9)
q = Stavba(b,*KOSTEL,0.,.34,M)
lod = Stavba(q,0,0,0.,pi/2)
hala(lod,38.,11.,17.,25.,'Cihla','Břidlice',6.4,1.8,0.,.7)
for s in (-1,1):                      # aisles with lean-to roofs
    v0, v1 = 5.6*s,11.4*s
    for u in (-1,1):
        lod.face([(17.*u,v0,0.),(17.*u,v1,0.),(17.*u,v1,7.6),(17.*u,v0,11.4)][::u*s],'Cihla')
    lod.face([(-17.,v1,0.),(17.,v1,0.),(17.,v1,7.6),(-17.,v1,7.6)][::-s],'Cihla')
    lod.face([(-17.6,v1+.5*s,7.4),(17.6,v1+.5*s,7.4),(17.6,v0,11.6),(-17.6,v0,11.6)][::-s],'Břidlice')
    a, c = ((-17.,v1),(17.,v1))[::-s]
    for i in range(6):
        tabule(lod,a,c,34.*(i+.5)/6,1.9,1.8,6.2,svetlo(.7),.1,.9)
rose = [(1.9*cos(tau*i/16),1.9*sin(tau*i/16)) for i in range(16)]
q.face([(1.25*u,-19.9,17.6+1.25*w) for u,w in rose],'Cihla žlutá')
q.face([(u,-20.,17.6+w) for u,w in rose],'honey')
tabule(q,(-5.5,-19.7),(5.5,-19.7),5.5,4.4,0.,8.4,'Cihla žlutá',.2,2.2)
tabule(q,(-5.5,-19.7),(5.5,-19.7),5.5,3.2,0.,7.4,'timber',.3,1.6)
vez = Stavba(q,-14.6,-14.)
vez.block(0,0,19.,6.6,6.6,38.4,'Cihla')
for x in (-3.,3.):
    for y in (-3.,3.):
        vez.block(x,y,19.,1.1,1.1,38.4,'Cihla světlá')
for w,k in ((8.5,7.3),(18.,7.3),(27.4,7.5),(38.6,8.3)):
    vez.block(0,0,w,k,k,.8,'Cihla žlutá')
for a,c in strany(pudorys(6.6,6.6)):
    for i in (-1,0,1):
        tabule(vez,a,c,3.3+1.6*i,1.25,29.4,36.4,'reveal',.14,.6)
    tabule(vez,a,c,3.3,1.,11.,15.,'cool',.14,.5)
    f, g = (c[0]-a[0])/6.6,(c[1]-a[1])/6.6
    vez.face([(3.5*g+1.7*cos(t)*f,-3.5*f+1.7*cos(t)*g,22.8+1.7*sin(t)) for t in (tau*i/14 for i in range(14))],'opal')
rings(vez,[[(x*k,y*k,w) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for k,w in ((4.4,38.9),(4.4,39.4),(.15,46.))],'Taška')
vez.tube((0,0,45.6),(0,0,49.),.16,'bronze',n=4)
vez.tube((-.9,0,47.8),(.9,0,47.8),.14,'bronze',n=4)
b.draw('Svatý Pavel',0,0,0)
plots.reserve(16.4,10.7,4.8,6.4,.34,fixed=True)
b = city_parts()
NAMESTI = cestou(b,[(12.5,.55),(17.,.8),(28.,1.2)],1.4,.07,'Dlažba')
plocha(b,[(14.7,1.5),(23.2,1.9),(23.,6.6),(14.7,6.2)],.06,'Dlažba',9)
b.draw('Paving',0,0,0)


group('14  •  Tramvaje')


def skorepina(b, s, u, delka, vrstvy, zuzeni):
    """Loft the layers (low, high, half width, finish) of a car along the rails. zuzeni narrows both ends."""
    halt = [(0.,zuzeni[0]),(.13,.5*zuzeni[0]),(.4,0.),(delka/2,0.),(delka-.4,0.),(delka-.13,.5*zuzeni[1]),(delka,zuzeni[1])]
    for low,high,w,m in vrstvy:
        rows = []
        for t,uzsi in halt:
            k = w*(1-.42*uzsi)
            k_ = high-(.3*uzsi*(high-.1) if high > .3 else 0.)
            (a,c,_),(e,f,_) = MISTECKA.at(s+t,u-k),MISTECKA.at(s+t,u+k)
            rows.append([(a,c,.13+low),(e,f,.13+low),(e,f,.13+k_),(a,c,.13+k_)])
        for p,q in zip(rows,rows[1:]):
            for k in range(4):
                b.face([p[k],p[(k+1)%4],q[(k+1)%4],q[k]][::-1],m)
        b.face(rows[0],m)
        b.face(rows[-1][::-1],m)


def tramvaj(s, u):
    """A two-part tram in the light blue and turquoise of Ostrava."""
    b = city_parts()
    for k in (0,1):
        t = s+1.92*k
        skorepina(b,t,u,1.86,((.03,.1,.15,'iron'),(.08,.235,.2,'Tyrkys'),(.235,.262,.203,'Šedý plech'),
                              (.262,.43,.196,'Okna tramvaje'),(.43,.5,.2,'Tyrkys světlý')),(1.,0.) if k == 0 else (0.,1.))
        for e in (.62,1.24):
            x, d, h = MISTECKA.at(t+e,u)
            b.block(x,d,.66,.3,.3,.07,'Šedý plech')
    skorepina(b,s+1.84,u,.1,((.08,.47,.16,'iron'),),(0.,0.))
    b.draw('Tramvaj',0,0,0)


for d,u in ((-36.,2.13),(-21.6,2.87),(-3.5,2.13)):
    tramvaj(MISTECKA.station(d),u)
b = city_parts()
for i,s in enumerate(kroky(2.,KRAJ,4.4)):       # masts of the overhead wires, between the tracks
    x, d, h = MISTECKA.at(s,2.5)
    b.vertical(x,d,.0,1.25,.028,'Konstrukce',.02,n=5)
    (a,c,_),(e,f,_) = MISTECKA.at(s,1.95),MISTECKA.at(s,3.05)
    b.tube((a,c,1.12),(e,f,1.12),.016,'Konstrukce',n=3)
for s,u in ((MISTECKA.station(-24.6),3.5),(MISTECKA.station(-17.),1.65)):
    x, d, h = MISTECKA.at(s,u)
    q = Stavba(b,x,d,.13,h+(pi if u > 3 else 0.))
    for x_ in (-.75,0.,.75):
        q.tube((x_,-.1,0.),(x_,-.1,.6),.02,'Šedý plech',n=4)
    q.face([(-.75,-.09,.08),(.75,-.09,.08),(.75,-.09,.55),(-.75,-.09,.55)],'cool')
    q.face([(.75,-.085,.08),(-.75,-.085,.08),(-.75,-.085,.55),(.75,-.085,.55)],'cool')
    q.block(0,.05,.63,1.8,.5,.05,'Tyrkys')
    q.block(0,.05,.59,1.7,.4,.03,'honey')
    q.block(0,.02,.17,1.2,.14,.03,'timber')
b.draw('Zastávka Dolní Vítkovice',0,0,0)

# The yellow lattice bridge carries pipes over the street.
b = city_parts()
s = MISTECKA.station(-30.5)
rohy = [MISTECKA.at(s,u)[:2] for u in (VLEVO-.5,VPRAVO+.25)]
for x,d in rohy:
    ram(Stavba(b,x,d,0.,MISTECKA.at(s)[2]),0,0,.34,.34,[-.1,.45,.95,1.42],'Zábradlí',.05,.03)
mrizovina(b,(*rohy[0],1.42),(*rohy[1],1.42),.34,.36,'Zábradlí',.42,.05)
potrubi(b,[(*rohy[0],-.1),(*rohy[0],1.6),(*rohy[1],1.6),(*rohy[1],-.1)],.09,S,8,2.)
b.draw('Potrubní lávka',0,0,0)


group('15  •  Město, Ostravice a Kunčice')
OSTRAVICE = Cesta([(-64.,22.),(-34.,21.),(-20.,22.),(-10.4,27.),(-5.9,36.),(-5.3,46.),(-6.9,58.),(-6.3,70.),(-3.9,81.),(-3.2,94.),(-4.4,112.)])
town = bd.City('Ostrava-Jih',412,near=17.,far=106.,top=.42,level=-.03,turn=.24,shrink=.42,cell=(9.6,8.),
               storey=.46,pitch=.34,haze=(.05,.5),start=-8.,paint=70.)
SIRE = 4.6                            # the river between its meadows, wider than life so that it shows
town.river(OSTRAVICE.p,SIRE,drop=.1,trees=False)
town._water = lambda *_: None         # the water is the scene's own, see below
b = city_parts()
halt = [s for s in kroky(0.,OSTRAVICE.length,1.5) if 17. < OSTRAVICE.at(s)[1] < 106.]
for s,t in zip(halt,halt[1:]):
    (a,c,_),(e,f,_),(g,h,_),(i,j,_) = (OSTRAVICE.at(q,k*(SIRE/2+.2)) for q,k in ((s,-1),(s,1),(t,1),(t,-1)))
    b.face([(x,d,town.base(max(17.,d))-.1*town.size(d)) for x,d in ((a,c),(e,f),(g,h),(i,j))],'Fjord')
b.draw('Ostravice',0,0,0)
# Keep the near meadow at the depth of the bend where the last blocks of
# the town flatten into the painted valley. Its edge stays under the quay.
b = city_parts()
louka = bd._matter('7b8c55',town.haze,town.sky,shade=.7,grain=.9)
for s,t in zip(halt,halt[1:]):
    if OSTRAVICE.at(t)[1] < 40.:
        continue
    # The opposite bank turns back into view at the last two bends.
    banks = [(2.28,3.2),(3.2,5.4),(5.4,8.4)]
    if OSTRAVICE.at(t)[1] > 75.:
        banks.extend(((-5.4,-3.8),(-3.8,-2.26)))
    for a,c in banks:
        body = [OSTRAVICE.at(station,offset) for station,offset in ((s,a),(s,c),(t,c),(t,a))]
        b.face([(x,d,town.base(d)-.07*town.size(d)) for x,d,_ in body],louka)
b.draw('Ostravice • niva',0,0,0)
for s in kroky(OSTRAVICE.station(30.),OSTRAVICE.station(100.),1.7):
    x, d, _ = OSTRAVICE.at(s,-SIRE/2*town.size(OSTRAVICE.at(s)[1])-1.2)
    town.tree(x,d,.5*town.size(d))    # willows on the far bank only, the near one stays open
# The outer blocks of the town end in a ragged edge. A meadow under them closes the gaps.
grid_mesh('Plain',20,15,lambda i,j: xyz(2.+2.*i,16.+2.*j,town.base(max(17.,16.+2.*j))-.2),'Tráva')
# Místecká grows narrower in three steps, each hidden by its trees. The tram leaves it on the way.
stozar, bila, kamen = (bd._matter(t,town.haze,town.sky) for t in ('5f5652','f2ecdf','b9aea0'))
for a,c,w in ((16.,36.,5.2),(35.,52.,4.),(51.,111.,3.1)):
    body, k = [MISTECKA.at(s)[:2] for s in kroky(MISTECKA.station(a),MISTECKA.station(c),4.)], w/5.2
    town.avenue(body,w,trees=c > 36.,lamps=c > 52.)
    osa = bd._walk(body,1.2)
    town._strip(osa,-.2*k,.2*k,.115,kamen)
    for u in (-1.48,-.27,.27,1.48) if c < 53. else ():
        town._strip(osa,(u-.018)*k,(u+.018)*k,.1,bila)
    for x,d,u,v in osa:                   # the carriageway stays clear of the town's own lamps
        town.reserve(x,d,1.3,.72*w*town.size(d),atan2(v,u))
    for s in kroky(MISTECKA.station(max(a,17.6)),MISTECKA.station(c)-.6,1.3) if c < 53. else ():
        carka = [(x,d,cos(h),sin(h)) for x,d,h in (MISTECKA.at(s),MISTECKA.at(s+.55))]
        for u in (-.875,.875):
            town._strip(carka,(u-.02)*k,(u+.02)*k,.1,bila)
koleje = [MISTECKA.at(s,2.5*town.size(max(17.,MISTECKA.at(s)[1])))[:2] for s in kroky(KRAJ-1.,MISTECKA.station(31.),4.)]
koleje += [(14.6,35.4),(18.6,37.4),(25.,38.4)]
town.avenue(koleje,2.,trees=False,lamps=False)
osa = bd._walk(koleje,1.2)
town._strip(osa,-.75,.75,.1,bd._matter('a58462',town.haze,town.sky))
for u in (-.48,-.26,.26,.48):
    town._strip(osa,u-.022,u+.022,.12,stozar)
for x,d,u,v in osa:
    town.reserve(x,d,1.3,1.5*town.size(max(17.,d)),atan2(v,u))
b = city_parts()
for s in kroky(KRAJ+2.,MISTECKA.station(51.),3.1):         # lamps down the middle as on the near part
    x, d, h = MISTECKA.at(s)
    k, z = town.size(d), town.base(d)
    b.vertical(x,d,z,z+1.45*k,.026*k,stozar,.016*k,n=4)
    for t in (-.34*k,.34*k):
        u, v = x+t*sin(h),d-t*cos(h)
        b.tube((x,d,z+1.44*k),(u,v,z+1.5*k),.014*k,stozar,n=3)
        b.block(u,v,z+1.49*k,.14*k,.14*k,.05*k,'opal')
        b.block(u,v,z+1.525*k,.18*k,.18*k,.025*k,stozar)
for s in kroky(KRAJ+3.4,MISTECKA.station(30.),4.4):        # and masts between the tracks
    d = MISTECKA.at(s)[1]
    k, z = town.size(d), town.base(d)
    (x,d,_),(a,c,_),(e,f,_) = (MISTECKA.at(s,u*k) for u in (2.5,1.95,3.05))
    b.vertical(x,d,z,z+1.2*k,.026*k,stozar,.018*k,n=4)
    b.tube((a,c,z+1.08*k),(e,f,z+1.08*k),.016*k,stozar,n=3)
b.draw('Místecká • sloupy',0,0,0)
for s in kroky(KRAJ+1.,MISTECKA.station(35.),1.7):
    for u in (-2.5,4.):
        x, d, _ = MISTECKA.at(s,u*town.size(MISTECKA.at(s)[1]))
        town.tree(x,d,.42*town.size(d))
for u,top,h,steam in ((-17.2,.436,4.4,0.),(-15.6,.434,5.,4.6),(-13.8,.436,4.,0.),(-12.2,.433,5.2,5.),(-10.4,.435,4.2,0.),(-8.3,.433,4.8,4.4),(-6.9,.435,3.8,0.)):
    town.put(bd.chimney(h,tone='c9b3a4',steam=steam),*town.spot(u,top),name='Kunčice • komín')
town.put(bd.gasometer(2.4),*town.spot(-11.3,.439),name='Kunčice • plynojem')
for u,top,w,l,h in ((-15.,.442,7.,3.,1.5),(-9.3,.441,6.,2.6,1.3)):
    town.put(bd.hall(w,l,h,naves=3,wall='a5786a',roof='8d9296'),*town.spot(u,top),.15,name='Kunčice • válcovna')
town.put(bd.church(3.2,1,wall='cream',roof='redtile',cap='copper',head='onion'),*town.spot(-1.9,.446),.4,name='Hrabová',flood=.4)
town.put(bd.church(4.2,1,wall='brick',roof='slate',head='spire',cap='copper'),*town.spot(5.,.462),.5,name='Kostel • Hrabůvka',flood=.35)
# The slab blocks of Hrabůvka and Dubina stand in rows on their lawns.
for i in range(18):
    k, j = divmod(i,6)
    u, top = (2.1,4.3,6.5,12.2,14.6,17.)[j]+.35*k, (.4465,.44,.4345)[k]
    x, d = town.spot(u,top)
    m = town.size(d)
    if town.free(x,d,3.*m,.9*m,.24):
        town.put(bd.skyscraper(2.5*m,3.*m,.85*m,style='slab',tone=('ece0ca','dde1dd','e8cfa9','d3dcd9','e6c3a8')[i%5],lit=.3),x,d,.24,name='Sídliště')


def okres(x, d):
    """Works and woods beside the river, rows of slab blocks along the avenue, villas and copses beyond."""
    r, u = town.rng.random(), x*distance/(distance+d)
    a = OSTRAVICE.near(x,d)[0]
    if -5. < a < 9. and d > 26:
        return 'field' if r < .8 else 'park'
    if a < 0:
        if d > 58 and u < -5:
            return 'industry' if r < .6 else 'copse'
        return ('copse','copse','field','villas','village')[int(5*r)]
    if d < 31 and x < 7.5:
        return 'industry' if r < .4 else 'copse' if r < .85 else 'quarter'
    if abs(x-10.) < 5.5 and d < 58:
        return 'quarter' if r < .7 else 'park'
    if d < 34:
        return 'quarter' if r < .7 else 'villas'
    if d < 70 and u > 1.4:
        return 'estate' if r < .62 else 'park' if r < .75 else 'villas'
    return ('copse','villas','copse','village','estate','field')[int(6*r)]


town.fill(okres,walls=('e8dcc6','d9d6cc','dfc29a','ecd9b8','cdd3d1','c98a70'),roofs=('9a5341','b06a4b','7b7680','86564a'),
          roof=('gable','hip','flat'),lamps=0,glow=1.4,lit=.32,slabs=(4,4,5,6),where=lambda x,d: d > 17 or x > 25 or x < -24)
town.stats()


group('16  •  Beskydy')
beskydy = bd.mountains('Beskydy',[(-40,.6),(-33,.95),(-27,1.25),(-23.4,1.8),(-21,2.05),(-18.6,1.65),(-16.6,2.05),(-14.6,1.7),(-12.6,2.05),(-10.9,2.4),
                        (-9.4,2.),(-8.,2.1),(-6.6,2.7),(-5.3,3.25),(-4.5,3.36),(-3.5,3.),(-2.3,2.25),(-1.1,1.45),(.2,.9),(1.4,1.15),(2.6,1.85),
                        (3.9,2.55),(5.2,2.92),(6.3,2.86),(7.6,2.3),(9.,1.85),(10.3,2.4),(11.5,2.34),(12.8,2.44),(14.2,1.75),(15.8,1.55),(17.6,2.15),
                        (19.6,2.2),(21.4,1.85),(23.6,1.3),(27,.95),(33,.7),(40,.5)],
             d=182.,foot=.4185,haze=.4,rugged=.4,soft=True,snow=2.45,treeline=.8,rock=('c4c0be','9b9797'),cover=('4c6560','688070'),seed=5)
bd.hills('Podhůří',[(-40,.7),(-30,.95),(-24,1.1),(-19,.8),(-14.5,1.1),(-11,.85),(-7.5,1.05),(-4.6,.85),(-2.,.45),(.4,.25),(2.6,.5),(5.,.9),
                    (8.,1.3),(10.4,1.75),(12.6,1.65),(15.,1.1),(18.,.85),(22.,1.),(26,.8),(33,.7),(40,.5)],
         d=154.,foot=.4185,haze=.27,seed=8)
bd.hills('Hájky',[(-40,.5),(-26,.35),(-18,.5),(-12,.3),(-6,.42),(-1.6,.2),(2.5,.26),(7,.4),(12,.35),(17,.5),(24,.4),(40,.5)],
         d=134.,foot=.4192,haze=.17,seed=15,lights=60)
bd.put(bd.tv_tower(1.3,tone='f4efe6',pod=.42,wide=1.3),'Lysá hora • vysílač',*beskydy.crest(-4.55),haze=.3,paint=True)


group('17  •  Stromy')
laub = Random(77)
kmeny = city_parts()
surface('Bříza','f4efe2',.8,texture=('b9b2a4',(5.,5.,16.),.01))
surface('Kůra','6d5847',.9,texture=('453529',(5.,5.,3.),.02))
leaves.palette = [foliage('Listí '+t,t) for t in ('2f4a26','4d6d2e','72923a','98ae48','bfc85c','d9b13f','6f7f2c')]
TONY = ((0,1,2),(0,1,2),(1,2,3),(0,1,3),(1,2,2))
BRIZY = ((1,2,3),(1,3,4),(2,3,4),(6,5,4),(1,2,4),(6,3,5))


def koruna(c, r, h, ton, n, svis=0.):
    """One mass of a crown: a faceted heart in a broken fringe of sprays. svis lets their tips hang."""
    dark, mid, light = ton
    heart = [c+xyz(.76*r*cos(a),.76*r*sin(a),h*laub.uniform(-.16,.16)) for a in (i*tau/6+laub.random() for i in range(6))]
    low, top = c-up*h*.6, c+up*h*.62
    for p,q in strany(heart):
        leaves.face([low,q,p],dark)
        leaves.face([p,q,top],laub.choice((dark,mid,mid,light)))
    for i in range(n):
        a = i*2.399+laub.uniform(-.2,.2)
        t = laub.uniform(-.6,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.55, c+reach*laub.uniform(.98,1.22)-up*svis*h*laub.uniform(.5,1.2)
        stred = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*laub.uniform(.17,.3)
        tone = laub.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,stred+v,tip,stred-v],tone)
        if i%2:
            for s in (-1,1):
                stem = stred+v*s*.4
                end = tip+s*v*laub.uniform(.6,1.1)+up*h*laub.uniform(-.11,.09)
                body = stem.lerp(end,.42)+up*h*.08
                w = v*laub.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],laub.choice((mid,tone,light)))


def strom(x, d, h, sire=1., ton=None, jemne=True, z=None):
    """A broadleaf tree with a ring of low boughs and a smaller one on top."""
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,kmeny)
    ton = ton or laub.choice(TONY)
    kmeny.tube((x,d,z-.12),(x+laub.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Kůra',.016*h,n=5)
    casti = [(.2,.5,.215)]*5+[(.0,.68,.27)]+[(.12,.8,.18)]*3 if jemne else [(.19,.52,.25)]*3+[(.05,.76,.25)]
    turn = laub.uniform(0,tau)
    for i,(ven,nad,r) in enumerate(casti):
        a = turn+i*tau/(5 if jemne and i < 5 else 3)+laub.uniform(-.25,.25)
        ven, r = ven*h*sire*laub.uniform(.85,1.15), r*h*sire*laub.uniform(.88,1.14)
        koruna(xyz(x+ven*cos(a),d+ven*sin(a),z+h*nad*laub.uniform(.96,1.04)),r,.86*r/sire**.5,ton,
               (26 if d < -30 else 18 if d < -8 else 12) if jemne else 8)
    span.finish()


def briza(x, d, h, z=None, ton=None):
    """A birch: a white stem that leans a little, thin boughs and light, hanging sprays."""
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,kmeny)
    ton = ton or laub.choice(BRIZY)
    kam = laub.uniform(0,tau)
    sklon_ = laub.uniform(.02,.09)*h
    osa = lambda t: Vector((x+sklon_*t*t*cos(kam),d+sklon_*t*t*sin(kam),z+h*t))
    for t,q in ((-.03,.3),(.3,.62),(.62,.95)):
        kmeny.tube(osa(t),osa(q),.021*h*(1.05-t),'Bříza',.021*h*(1.05-q),n=5)
    n = 9 if d < -8 else 7
    for i in range(n):
        t = .3+.66*(i+.5)/n
        a = kam+2.399*i
        r = h*(.05+.105*sin(pi*min(1.,1.12*(1.06-t)))**.8)
        ven = r*laub.uniform(.75,1.1) if i < n-1 else 0.
        o = osa(t)
        konec = o+Vector((ven*cos(a),ven*sin(a),.05*h))
        kmeny.tube(o,konec,.006*h,'Bříza',.003*h,n=3)
        koruna(xyz(konec.x,konec.y,konec.z),r,1.15*r,ton,16 if d < -8 else 11,.55)
    span.finish()


def volno(x, d, r):
    """Is there room for a crown beside the street, the paths and the houses?"""
    u, s = MISTECKA.near(x,d)
    if VLEVO-.3-r*.6 < u < VPRAVO+.3+r*.6 or min(abs(ALEJ.near(x,d)[0]),abs(DVUR.near(x,d)[0])) < .5+.6*r:
        return False
    if u > 0 and d < -4. and min(abs(u-q) for q in ULICE) < .9+.3*r:
        return False
    return abs(x) < sirka(d)+5. and plots.fits(x,d,1.5*r,1.5*r)


def alej(cesta, s0, s1, krok, u, h, druh=strom, **jak):
    """A row of trees along a way."""
    for s in kroky(s0,s1,krok):
        x, d, _ = cesta.at(s+laub.uniform(-.2,.2),u+laub.uniform(-.06,.06))
        k = h*laub.uniform(.85,1.15)
        if abs(x) < sirka(d)+2. and plots.fits(x,d,.4*k,.4*k):
            druh(x,d,k,**jak)


def haj(count, x0, x1, d0, d1, h, odstup, druh=briza, ok=lambda x,d: True, **jak):
    """A loose stand of trees, tallest in its middle."""
    found = []
    for _ in range(count*40):
        x, d = laub.uniform(x0,x1),laub.uniform(d0,d1)
        if len(found) < count and ok(x,d) and volno(x,d,.2*h) and all(hypot(x-a,d-c) > odstup for a,c in found):
            found.append((x,d))
    for x,d in found:
        druh(x,d,h*laub.uniform(.72,1.2),**jak)


# Leave a small apron beside the avenue for the summer fair.
wheel_x,wheel_d = 2.86,-8.61


def mezi_stromy(x,d):
    return MISTECKA.near(x,d)[0] < -2.8 and (abs(x-wheel_x)>2.31 or abs(d-wheel_d)>2.71)


# Birches grew up between the tracks after the furnaces went out.
haj(26,-4.6,6.,-24.,-6.2,2.3,1.15,ok=mezi_stromy)
haj(9,-13.2,-3.2,-26.5,-21.6,2.1,1.2)
haj(8,-14.8,-8.6,-9.6,-6.4,1.9,1.1)
haj(7,6.3,7.2,-3.6,12.,1.7,1.5)
haj(14,-9.4,.5,-46.,-26.,2.5,1.7,ok=lambda x,d: MISTECKA.near(x,d)[0] < -2.9)
haj(18,-24.,-11.5,-44.,-34.,2.2,1.5)
haj(16,-24.,-19.4,-24.,-6.,2.1,1.4,strom)
haj(22,-24.,-7.2,10.6,17.5,1.8,1.25,strom,jemne=False)
haj(14,-1.6,9.,8.4,17.4,1.5,1.2,strom,jemne=False)
haj(16,13.4,26.,-6.,17.,1.8,1.5,strom,ok=lambda x,d: abs(NAMESTI.near(x,d)[0]) > 1.)
for x,d in ((15.2,2.5),(15.3,4.),(17.6,2.4),(20.,2.6),(22.4,2.8),(22.3,4.6)):
    strom(x,d,1.25)
alej(MISTECKA,3.,KRAJ,3.2,VLEVO-.45,1.7)
alej(MISTECKA,4.,KRAJ,3.4,4.05,1.55)
# Fruit trees in the gardens of the colony.
for x,d,h,w in DOMKY:
    c, s = cos(h),sin(h)
    for _ in range(3):
        u, v = laub.uniform(-w/2-.3,w/2+.3),laub.choice((-1.08,1.15,1.35,1.95))
        a, e = x+c*u-s*v,d+s*u+c*v
        if volno(a,e,.12) and laub.random() < .8:
            strom(a,e,laub.uniform(1.,1.6),1.1,jemne=d < -24)
# Goldenrod, yarrow and loosestrife took over the embankments.
kvety = Batch([foliage('Květ '+t,t) for t in ('e9bf35','d79c27','f4efe0','a4659a','7d9440','5f7c33')])


def trs(x, d, h, barva):
    """A tuft: narrow leaves and a plume of flowers."""
    p = xyz(x,d,teren(x,d)-.02)
    for i in range(5):
        a = laub.uniform(0,tau)
        w, t = xyz(cos(a),sin(a),0)*h*.2,xyz(laub.uniform(-.3,.3)*h,laub.uniform(-.3,.3)*h,h*laub.uniform(.6,1.))
        kvety.face([p-w,p+w,p+t],laub.choice((4,5)))
        if i < 3:
            v = xyz(-sin(a),cos(a),0)*h*.19
            kvety.face([p+t*.55-v,p+t*.8+v,p+t*1.25],barva)
            kvety.face([p+t*.6+v*.9+w*.2,p+t*1.1-v,p+t*1.3+w*.1],barva)


for _ in range(330):
    x, d = laub.uniform(-24.,8.),laub.uniform(-49.,-4.)
    if MISTECKA.near(x,d)[0] > -3. or abs(x) > sirka(d)+1. or not volno(x,d,.3):
        continue
    barva = laub.choice((0,0,0,1,2,3))
    for _ in range(9):
        a, r = laub.uniform(0,tau),.9*sqrt(laub.random())
        x_, d_ = x+1.5*r*cos(a),d+r*sin(a)
        if volno(x_,d_,.1):
            trs(x_,d_,laub.uniform(.16,.3),barva if laub.random() < .85 else 2)
kvety.flush('Trailing flowers')
kmeny.draw('Bark',0,0,0)


group('18  •  Lidé a auta')
lide = Random(9)
SATY = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')


def skupiny(name, seed, mista, z=.09):
    """Small groups of people. mista are (x, d)."""
    strollers(name,seed,[(x,d,teren(x,d)+z,lide.choice((1,2,2,3,3,4))) for x,d in mista],SATY,.31,
              ground=lambda x,d,_: teren(x,d)+z)


skupiny('Alej • návštěvníci',1,[ALEJ.at(s,lide.uniform(-.35,.35))[:2] for s in kroky(.6,ALEJ.length-.3,1.3)])
skupiny('Důl Hlubina • návštěvníci',2,[DVUR.at(s,lide.uniform(-.3,.3))[:2] for s in kroky(1.5,DVUR.length-1.,1.6)])
skupiny('Vstup • návštěvníci',3,[(lide.uniform(-3.4,2.2),lide.uniform(-4.3,-3.)) for _ in range(9)],.06)


def pout():
    """A fairground wheel on the approach to the old works, in the spirit
    of the summer festival. Each hanging cabin stays level on its axle."""
    rng = Random(1911)
    b = city_parts()
    angle = -.342
    f = Stavba(b,wheel_x,wheel_d,.061,angle)
    r,h,n = 1.661,2.21,18
    gold,blue = 'Ruské kolo • jantar','Ruské kolo • tyrkys'
    light,steel = 'eee8da','285062'
    f.block(0,0,-.121,3.417,2.19,.247,'Dlažba')
    f.block(0,-.341,.069,1.747,1.964,.136,'Šedý plech')
    for i in range(6):
        top = .121-.043*i
        f.block(0,-1.369-.085*i,top/2-.117,1.164,.086,top+.234,'Beton')
    f.tube((0,-.623,h),(0,.61,h),.12,steel,n=12)
    f.tube((0,-.665,h),(0,-.614,h),.201,gold,n=16)
    f.tube((0,-.693,h),(0,-.658,h),.109,blue,n=14)

    def point(j,v,radius=r):
        a = j*tau/n
        return radius*cos(a),v,h+radius*sin(a)

    for side in (-1,1):
        f.tube((0,side*.271,h),(0,side*.337,h),.227,light,n=12)
        for s in (-1,1):
            f.block(s*1.017,.724*side,.118,.362,.361,.221,steel)
            f.tube((s*1.017,.724*side,.2),(0,side*.511,h),.081,light,.052,7)
            for k in range(6):
                t = .06+k*.147
                f.block((1-t)*s*1.017,side*(.724-.213*t)-.063,.2+(h-.2)*t,.051,.049,.064,gold)
        v = .224*side
        for j in range(n):
            a,c = point(j,v),point(j+1,v)
            z = point(j+.5,v,r-.177)
            for p in (a,c):
                f.tube(p,z,.017,light,n=4)
            f.tube(a,c,.028,steel,n=5)
            f.tube(point(j-.5,v,r-.177),z,.019,light,n=4)
            f.tube((0,side*.288,h),a,.013,light,n=4)
            f.tube((0,side*.29,h),z,.012,steel,n=3)
            if side<0:
                f.tube(point(j,-.253),point(j+1,-.253),.018,gold if j%3==0 else blue,n=4)
                for k in range(4):
                    x,d,z = point(j+.5,-.244,.55+.237*k)
                    f.vertical(x,d,z-.024,z+.024,.025,blue if j%2==0 else gold,n=5)
    for i in range(n):
        u,_,z = point(i,0)
        m = ('dd4836','ffac39','117e8c','da4063','edc14f','2563a1')[i%6]
        cabin = Stavba(f,u,0,z)
        cabin.tube((0,-.256,0),(0,.256,0),.019,steel,n=5)
        cabin.block(0,0,-.256,.242,.339,.124,m)
        cabin.block(0,0,-.149,.225,.313,.104,'Modré sklo')
        cabin.block(0,0,-.082,.266,.356,.036,m)
        cabin.block(0,-.178,-.094,.239,.012,.016,gold)
        cabin.block(0,0,-.032,.033,.24,.061,light)
        for s in (-1,1):
            cabin.vertical(.117*s,-.164,-.216,-.082,.013,light,n=4)
    for s in (-1,1):
        hut = Stavba(f,1.201*s,-.923,.006,.096*s)
        hut.block(0,0,.218,.536,.369,.461,'1a6371')
        hut.block(0,-.191,.311,.398,.022,.157,'Sklo věže')
        hut.block(0,-.201,.221,.496,.14,.019,'Zábradlí')
        hut.block(0,0,.466,.579,.419,.037,'d24237')
        hut.block(0,-.219,.443,.552,.023,.017,gold)
    b.draw('Letní pouť • Ruské kolo',0,0,0)
    guests = []
    for i in range(18):
        u,v = rng.uniform(-1.551,1.551),rng.uniform(-2.403,-1.943)
        x,d = wheel_x+u*cos(angle)-v*sin(angle),wheel_d+u*sin(angle)+v*cos(angle)
        guests.append((x,d,teren(x,d)+.017,rng.choice((1,2,3))))
    strollers('Letní pouť • návštěvníci',62,guests,SATY,.26)
    for u,tint in ((-1.324,'49adfa'),(1.324,'ff7165')):
        lamp('Letní pouť',xyz(wheel_x+u,wheel_d-1.12,1.046),10.7,.297,tint)


pout()
strollers('Místecká • chodci',4,[(*MISTECKA.at(s,lide.uniform(-2.15,-1.7))[:2],.13,lide.choice((1,2,2,3))) for s in kroky(4.,KRAJ-2.,3.1)],SATY,.31)
strollers('Zastávka • cestující',5,[(*MISTECKA.at(MISTECKA.station(d),u)[:2],.13,3) for d,u in ((-25.2,3.5),(-24.2,3.48),(-17.4,1.65),(-16.4,1.65))],SATY,.31)
strollers('Náměstí • chodci',7,[(lide.uniform(15.6,22.),lide.uniform(2.6,5.8),.08,lide.choice((1,2,3))) for _ in range(12)],SATY,.31)
strollers('Kolonie • sousedé',6,[(*MISTECKA.at(s,u+lide.choice((-.7,.7)))[:2],.09,lide.choice((1,2,2)))
                                for u in ULICE for s in kroky(5.,JIH,3.4)],SATY,.31)
LAK = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')
for u0,krok,gegen,k in ((-1.2,4.1,True,.62),(-.55,5.6,True,.5),(.55,5.2,False,.5),(1.2,3.9,False,.66)):
    for s in kroky(3.,KRAJ,krok):
        x, d, h = MISTECKA.at(s+lide.uniform(-.8,.8),u0)
        if lide.random() < k and abs(x) < sirka(d)+1. and abs(d+18.4) > 1.2:
            saloon('Auto',x,d,.08-tyre_offset(.74),.74,h+(pi if gegen else 0.),lide.choice(LAK))
for u,s0 in ((8.45,6.),(7.75,8.),(16.95,7.),(16.25,9.)):
    for s in kroky(s0,JIH-1.,3.7):
        x, d, h = MISTECKA.at(s,u)
        if lide.random() < .5 and abs(x) < sirka(d)+1.:
            saloon('Auto',x,d,.05-tyre_offset(.7),.7,h,lide.choice(LAK))
b = city_parts()
for s in kroky(KRAJ+1.5,MISTECKA.station(58.),1.7):        # in the distance two boxes and two lights will do
    d = MISTECKA.at(s)[1]
    k, u = town.size(d)*(1. if d < 35.5 else .77 if d < 51.5 else .6), lide.choice((-1.15,-.55,.55,1.15))
    x, d, h = MISTECKA.at(s+lide.uniform(-.5,.5),u*k)
    q = Stavba(b,x,d,town.base(d)+.085*k,h,.74*k)
    q.block(0,0,.19,1.,.4,.18,lide.choice(LAK))
    q.block(.02*u,0,.33,.56,.35,.12,'cool')
    for v in (-.13,.13):
        q.block(-.505,v,.2,.03,.09,.06,'opal' if u < 0 else 'b43020')
b.draw('Místecká • auta v dálce',0,0,0)


group('19  •  Světla')
stozary = city_parts()


def lampa(x, d, power=0., h=1.2, z=0., ramena=()):
    """A street light. Only some carry a real lamp, the others just a bright head. ramena: bearings of the arms."""
    stozary.vertical(x,d,z-.05,z+h,.026,K,.016,n=5)
    for a in ramena or (None,):
        u, v = (x,d) if a is None else (x+.34*cos(a),d+.34*sin(a))
        if a is not None:
            stozary.tube((x,d,z+h-.02),(u,v,z+h+.05),.014,K,n=3)
        stozary.block(u,v,z+h+.04,.13,.13,.05,'opal')
        stozary.block(u,v,z+h+.075,.17,.17,.025,K)
    if power:
        lamp('Lampa',xyz(x,d,z+h-.08),power,.12,'ffbe78')


W = 54.
for i,s in enumerate(kroky(3.,KRAJ-1.,3.)):
    x, d, h = MISTECKA.at(s)
    if abs(x) < sirka(d)+1.:
        lampa(x,d,1.25*W if i%2 else 0.,1.45,.13,(h+pi/2,h-pi/2))
for i,s in enumerate(kroky(1.2,ALEJ.length-.6,1.9)):
    lampa(*ALEJ.at(s,.72*(-1)**i)[:2],.7*W if i%2 == 0 else 0.,1.)
for i,s in enumerate(kroky(1.,DVUR.length-1.,2.3)):
    lampa(*DVUR.at(s,.62*(-1)**i)[:2],.8*W if i%2 else 0.,1.)
for i,(u,s) in enumerate((u,s) for u in ULICE for s in kroky(4.,JIH,3.3)):
    x, d, _ = MISTECKA.at(s,u-.76)
    if abs(x) < sirka(d)+.5:
        lampa(x,d,1.2*W if i%2 else 0.,1.05,.05)
for i,(x,d) in enumerate(((-10.6,-15.2),(-4.2,-9.4),(-12.8,-19.),(-15.,-21.4),(13.6,2.),(17.2,3.8),(20.2,3.9),(19.,-4.4))):
    lampa(x,d,W,1.1,teren(x,d))
stozary.draw('Lampy',0,0,0)


def reflektor(ort, ziel, power, size=.3, tint='ffd9a0'):
    """A floodlight at (x, d, z), aimed at another point."""
    lamp('Reflektor',xyz(*ort),power,size,tint,xyz(*ziel)).data.spread = 1.7


def v_zavode(u, v, w):
    return (*zavod(u,v),w*M)


ZLUTA, MODRA = 'ffc65a','9cc0ff'
for u,s,vez,n in PECE:
    if vez:
        for a,c,p,t in (((-9.,-13.,10.),(-3.,0.,24.),170.,ZLUTA),((9.,-13.,10.),(4.,0.,28.),150.,ZLUTA),((-11.,-10.,26.),(0.,0.,44.),120.,ZLUTA),
                        ((11.,-10.,34.),(2.,0.,47.),80.,ZLUTA),((-25.,-24.,3.),(-21.,-1.,24.),110.,MODRA),((22.,-24.,9.),(22.,3.,24.),110.,MODRA),
                        ((38.,-24.,9.),(36.,3.,24.),110.,MODRA),((0.,-12.,51.),(0.,0.,62.),30.,'fff0d0'),((44.,2.,8.),(42.,13.,50.),60.,ZLUTA)):
            reflektor(v_zavode(*a),v_zavode(*c),p,.3,t)
        lamp('Vyhlídka',xyz(*v_zavode(0.,-6.,73.6)),7.,.2,'ffd9a0')
    else:
        for a,c,p in (((s*-9.,-14.,9.),(0.,0.,26.),80.),((s*24.,-25.,9.),(s*28.,3.,24.),60.),((0.,-13.,34.),(0.,0.,54.),45.)):
            reflektor(v_zavode(u+a[0],*a[1:]),v_zavode(u+c[0],*c[1:]),p,.3,ZLUTA)
lamp('Vstup',xyz(*v_zavode(-3.,-19.,4.)),26.,.2,'ffe2b0')
gx, gd = GONG
for a in (-2.2,-1.6,-1.):
    reflektor((gx+5.6*cos(a),gd+5.6*sin(a),1.),(gx+3.2*cos(a),gd+3.2*sin(a),3.),44.,.4,'ffe6c0')
lamp('Gong • lucerna',xyz(gx,gd,4.5),8.,.3,'ffe0a8')
reflektor((-9.6,-17.2,.5),(-7.4,-13.6,5.4),90.,.4,'e8f0ff')
reflektor((-6.,-22.2,.5),(-8.6,-18.8,1.6),40.,.5)
reflektor((-14.8,-14.,.6),(-16.6,-10.6,4.),50.,.4)
reflektor((-13.6,-34.,.6),(-15.6,-31.4,2.),50.,.5)
reflektor((15.2,5.2,.5),(14.9,8.2,4.),60.,.4)
reflektor((18.4,4.6,.5),(17.6,8.4,2.4),50.,.5)
