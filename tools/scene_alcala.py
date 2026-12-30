"""Alcalá de Henares. The golden front of Cisneros's university beside Plaza de Cervantes, below the red Cerros.

The view looks south, bearing 177 degrees, from above the roofs north of the square. The camera's x and d of a place are
-.999 E - .052 N and .052 E - .999 N, in metres from the middle of the square. The square itself runs away to the left, at
bearing 160, towards the tower of Santa María.

The college belongs further to the left. It stands next to the square here, and its first court lies beside the golden
front instead of behind it, where nobody would see it. Calle Mayor, the Magistral, the archbishop's palace and the
city wall lie to the west, outside the frame, and are moved in on the right. The horizon takes in the whole arc from
Ecce Homo (89 degrees) on the left to El Viso (229 degrees) on the right.
The bandstand, roofs, colours and the upper parts of the towers are drawn from memory, and the tower of Santa María is a
little short so that it stays below the date. The two convents and the yards in the foreground, the smaller churches,
the lawns by the wall and the nests on most towers are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 18., focus, 5.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import numpy as np

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots = Plots()
azar = Random(1547)

for name,tone,shade in (
        ('Revoco crema','f3e3c2','d8c194'), ('Revoco ocre','e8bb76','c8924c'), ('Revoco blanco','f7f0e2','dccfb8'),
        ('Revoco arena','e2cca4','c0a578'), ('Revoco salmón','e6ae8c','c68766'), ('Revoco teja','cf8c68','ab6b4b'),
        ('Revoco gris','dad1c3','b7ab9a'), ('Revoco amarillo','f0d08c','d1a65f'), ('Zaguán','8f7760','6d5946'),
        ('Losa','c3b49f','a79680'), ('Losa clara','d8cbb5','bfb097'), ('Adoquín','a3968a','86796c'), ('Albero','e2c697','c49f6b'),
        ('Césped','8aa44d','5f803a'), ('Huerta','7f9150','5a6c3b'), ('Asfalto','86817b','6b6661')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Caliza dorada','e8b768','bd843e'), ('Caliza dorada clara','f6d596','d4a45c'), ('Caliza dorada honda','bd8442','8e5a2c'),
                        ('Caliza','ead9b6','c9b088'), ('Caliza clara','f6ecd8','d8cab0'), ('Granito','bbb3a8','938a7f'),
                        ('Granito claro','d6cec1','b0a698')):
    surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.015))
for name,tone,shade in (('Ladrillo','b96f4c','8e4f36'), ('Ladrillo viejo','a56248','7b4533'), ('Ladrillo claro','cd946f','a8704f')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.4,1.5,2.),.018)),course=.075)
city_bond(surface('Mampostería','dcc49a',.84,texture=('b0946a',(3.4,3.6,4.2),.03)),course=.11)
for name,tone,shade in (('Teja','bf8558','8f5d3d'), ('Teja nueva','cf9563','a56e45'), ('Teja vieja','a87a5b','775139'),
                        ('Teja clara','d2ab7d','a67f58'), ('Teja parda','936d53','684a37')):
    city_pantiles(name,tone,shade)
city_bond(surface('Pizarra','636a75',.5,texture=('484e58',(1.2,1.4,2.1),.012)),course=.1)
surface('Zinc','a9b4b8',.44,.3,('808b90',(3.1,3.3,1.2),.01))
surface('Hierro','33383b',.45,.35)
surface('Hierro verde','4d6a5c',.5,.2)
surface('Bronce','5b5f4c',.42,.5,('33362b',(3.,3.,2.),.012))
surface('Madera','7b5438',.6,texture=('523624',(4.,4.,.6),.012))
surface('Ramas','6b5540',.9,texture=('45362a',(6.,6.,6.),.03))
surface('Plumas blancas','fbf8f1',.7)
surface('Plumas negras','26262a',.6)
surface('Lona','fbf4e2',.7)
surface('Lona verde','5d8a62',.7)
surface('Lona roja','b9483a',.7)
surface('Lona ocre','e9b75a',.7)
surface('Globo','ffe6b0',.3,glow=5.4)
surface('Esfera','fff6e2',.35,glow=1.2)
surface('Dorado','edbd5a',.3,.65)
revocos = ('Revoco crema','Revoco ocre','Revoco blanco','Revoco arena','Revoco salmón','Revoco gris','Revoco amarillo',
           'Ladrillo claro','Revoco crema','Revoco teja','Ladrillo')
tejas = ('Teja','Teja nueva','Teja vieja','Teja','Teja clara','Teja parda')
panes = ('cool','smoke','cool','smoke','curtain','amber','honey')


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


def lados(q, w, l, all=False):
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


giro, centro = .3, (6.6,0.)     # the grid of the square, and its middle


def lugar(u, v):
    """Camera coordinates in the grid of the square: u to its right, v along it and away."""
    return centro[0]+u*cos(giro)-v*sin(giro), centro[1]+u*sin(giro)+v*cos(giro)


def marco(p, u, v, turn=0., k=1., z=0.):
    return Plot(p,*lugar(u,v),z,giro+turn,k)


def suelo(p, u0, u1, v0, v1, z, m, n=1):
    """Level paving in the grid of the square."""
    for i in range(n):
        a, b = v0+(v1-v0)*i/n, v0+(v1-v0)*(i+1)/n
        p.face([(*lugar(u,v),z) for u,v in ((u0,a),(u1,a),(u1,b),(u0,b))],m)


# ---------------------------------------------------------------------------------------------------------------------
# Parts that several buildings share.

def arcada(q, us, y, t, z0, z1, r, spring, m, *, half=None, steps=8, pointed=False, cut=0.):
    """A wall from z0 to z1 with real openings of radius r at us. y is its front and t its thickness. cut shortens both ends."""
    half = half or (us[1]-us[0])/2
    for c in us:
        for s in (-1,1):
            h = half-(cut if c == (us[-1] if s > 0 else us[0]) else 0.)
            q.block(c+s*(r+h)/2,y+t/2,(z0+z1)/2,h-r,t,z1-z0,m)
        way = []
        for i in range(steps+1):
            a = -cos(pi*i/steps)
            way.append((c+r*a,spring+r*(sqrt(max(0.,4-(abs(a)+1)**2)) if pointed else sqrt(max(0.,1-a*a)))))
        for (a,e),(b,g) in zip(way,way[1:]):
            q.face([(a,y,e),(b,y,g),(b,y,z1),(a,y,z1)],m)
            q.face([(a,y+t,e),(b,y+t,g),(b,y,g),(a,y,e)],m)
        q.face([(c-r,y,z1),(c+r,y,z1),(c+r,y+t,z1),(c-r,y+t,z1)],m)


def campanas(q, w, z0, z1, m, n=2, r=None, all=False):
    """An open belfry: four pierced walls round a dark core, with a bell in every arch."""
    half = .5*w/n
    r = r or .56*half
    us = [(i-(n-1)/2)*2*half for i in range(n)]
    spring = z1-.16*(z1-z0)-r
    q.block(0,0,(z0+z1)/2,.5*w,.5*w,z1-z0,'reveal')
    for k,f,span,y in lados(q,w,w,True):
        arcada(f,us,y,.13*w,z0,z1,r,spring,m,half=half,steps=7,cut=.13*w if k%2 else 0.)
        for u in us:
            lathe(f,u,y+.1*w,[(spring-.62*r,.62*r),(spring-.4*r,.5*r),(spring+.1*r,.34*r),(spring+.3*r,.1*r)],'Bronce',7)
            f.block(u,y+.06*w,z0+.1*(z1-z0),2*r,.03,.03,'Hierro')


def cornisa(q, w, l, z, h, out, m, v=0.):
    """A stepped moulding round a block."""
    for i,(o,t) in enumerate(((.45,.4),(.75,.3),(1.,.3))):
        q.block(0,v,z+h*(.2 if i == 0 else .55 if i == 1 else .85),w+2*out*o,l+2*out*o,h*t,m)


def aparejo(f, span, y, z0, z1, m='Ladrillo', piers=2, step=.34):
    """Courses and piers of brick that frame panels of rubble, the masonry of old Alcalá."""
    n = max(1,round((z1-z0)/step))
    for i in range(1,n+1):
        quad(f,0.,y-.008,z0+(z1-z0)*i/n-.05,span,.05,m)
    for i in range(piers+1):
        w = .16 if i in (0,piers) else .1
        u = (i/piers-.5)*(span-.16)
        quad(f,u,y-.011,z0,w,z1-z0,m)


def hastial(q, w, l, z, rise, m, wall, over=.1, colmo='Teja clara'):
    """A gable roof over a plan of w x l centred on q. The ridge runs along v."""
    a, b = w/2+over, l/2+over
    drop = rise*over/(w/2)
    for s in (-1,1):
        pts = [(s*a,-b,z-drop),(s*a,b,z-drop),(0.,b,z+rise),(0.,-b,z+rise)]
        q.face(pts if s > 0 else pts[::-1],m)
        low = [(x,y,h-.05) for x,y,h in pts]
        q.face(low[::-1] if s > 0 else low,m)
        q.face([low[0],low[1],pts[1],pts[0]] if s > 0 else [low[1],low[0],pts[0],pts[1]],m)
        for v in (-b,b):
            f = [(s*a,v,z-drop-.05),(s*a,v,z-drop),(0.,v,z+rise),(0.,v,z+rise-.05)]
            q.face(f if s*v > 0 else f[::-1],m)
        tri = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0.,s*l/2,z+rise)]
        q.face(tri if s < 0 else tri[::-1],wall)
    q.tube((0,-b,z+rise+.01),(0,b,z+rise+.01),.045,colmo,n=6)


def tejado(q, w, l, z, rise, m, style='cuatro', o=.12, wall=None, colmo='Teja clara'):
    """A low roof of curved tiles over a plan of w x l centred on q: hipped, or two slopes along or across the front."""
    if style != 'cuatro':
        f = q if style == 'hastial' else Plot(q,0,0,0,pi/2)
        hastial(f,*((w,l) if style == 'hastial' else (l,w)),z,rise,m,wall,o,colmo)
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


def vano(f, u, y, z, w, h, trim, fino=2, glass=None):
    """A window with a flat surround in the wall v = y."""
    quad(f,u,y-.012,z-.03,w+.07,h+.06,trim)
    quad(f,u,y-.022,z,w,h,glass or azar.choice(panes))
    if fino > 1:
        f.block(u,y-.03,z-.04,w+.12,.06,.03,trim)
        quad(f,u,y-.03,z,.018,h,'joinery')


def reja(f, u, y, z, w, h):
    """A wrought-iron grille that stands out from the wall."""
    n = max(2,round(w/.075))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*w,y-.07,z,.011,h,'Hierro')
    for t in (.03,.36,.68,.97):
        quad(f,u,y-.072,z+t*h,w,.013,'Hierro')


macetas = []


def balcon(f, u, y, z, w, reach=.16, h=.23, plants=.5):
    """A slab with an iron railing, half of them with geraniums."""
    f.block(u,y-reach/2,z-.02,w,reach,.04,'Granito claro')
    f.block(u,y-reach+.012,z+h,w,.018,.018,'Hierro')
    n = max(4,round(w/.075))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.012,h,'Hierro')
    if azar.random() < plants:
        macetas.append((f,u,y-reach-.02,z+h-.03,w*.8))


def toldo(f, u, y, z, w, m, reach=.17):
    """An awning that is let down over a window."""
    f.face([(u-w/2,y-reach,z-.17),(u+w/2,y-reach,z-.17),(u+w/2,y-.015,z),(u-w/2,y-.015,z)],m)
    f.face([(u-w/2,y-reach,z-.23),(u+w/2,y-reach,z-.23),(u+w/2,y-reach,z-.17),(u-w/2,y-reach,z-.17)],m)


def mirador(f, u, y, z, w, h, reach=.22):
    """A white glazed bay."""
    f.block(u,y-reach/2,z+h/2,w,reach,h,'Caliza clara')
    n = max(2,round(w/.17))
    for i in range(n):
        quad(f,u+((i+.5)/n-.5)*.94*w,y-reach-.012,z+.3*h,.78*w/n,.6*h,azar.choice(('cool','smoke','curtain','honey')))
    for s in (-1,1):
        x = u+s*(w/2+.012)
        f.face([(x,y-reach/2-s*.32*reach,z+.3*h),(x,y-reach/2+s*.32*reach,z+.3*h),(x,y-reach/2+s*.32*reach,z+.9*h),(x,y-reach/2-s*.32*reach,z+.9*h)],'smoke')
    f.block(u,y-reach/2-.02,z+h+.02,w+.07,reach+.07,.045,'Caliza')


def chimenea(q, u, v, z0, z1, w=.13):
    q.block(u,v,(z0+z1)/2,w,1.3*w,z1-z0,azar.choice(('Revoco blanco','Ladrillo','Revoco crema','Ladrillo viejo')))
    q.block(u,v,z1+.015,1.35*w,1.65*w,.03,'Granito')
    for s in (-1,1):
        q.block(u,v+s*.32*w,z1+.065,.42*w,.42*w,.08,'Teja vieja')


def buhardilla(q, u, y, z, wall, roof, w=.34):
    """A small dormer that lights the loft. y is the plane of its window."""
    q.block(u,y+.3,z+.02,w,.6,.4,wall)
    quad(q,u,y-.012,z-.02,.62*w,.2,'smoke')
    f = Plot(q,u,y+.26,0.)
    for s in (-1,1):
        pts = [(s*(w/2+.05),-.34,z+.18),(s*(w/2+.05),.4,z+.18),(0,.4,z+.32),(0,-.34,z+.32)]
        f.face(pts if s > 0 else pts[::-1],roof)
    f.face([(-w/2,-.262,z+.2),(w/2,-.262,z+.2),(0,-.262,z+.31)],wall)


def soportal(f, span, y, h, n, deep):
    """Stone posts with timber brackets under a beam, and shops in the shade behind them."""
    bay = span/n
    for i in range(n+1):
        u = min(span/2-.06,max(.06-span/2,(i-n/2)*bay))
        f.block(u,y+.06,(h-.2)/2,.1,.1,h-.2,'Granito claro')
        f.block(u,y+.06,.045,.15,.15,.09,'Granito')
        f.block(u,y+.06,h-.17,.3,.1,.06,'Madera')
    f.block(0,y+.06,h-.075,span,.14,.13,'Madera')
    f.block(0,y+.2,.02,span,.62,.05,'Losa clara')
    for i in range(n):
        u = (i-(n-1)/2)*bay
        quad(f,u,y+deep-.012,0.,.84*bay,.84*h,azar.choice(('Madera','Caliza','Hierro verde','Madera')))
        quad(f,u,y+deep-.022,.05,.7*bay,.62*h,azar.choice(('amber','honey','honey','smoke','amber')))


def cigueña(q, u, v, w, a, k=1., wings=0.):
    """A white stork, standing or, with wings, gliding."""
    f = Plot(q,u,v,w,a,k)
    z = 0. if wings else .2
    f.tube((-.13,0,z+.06),(.1,0,z+.12),.055,'Plumas blancas',.045,6)
    f.tube((-.22,0,z+.045),(-.08,0,z+.075),.03,'Plumas negras',.05,5)
    f.tube((.1,0,z+.12),(.17,0,z+(.13 if wings else .3)),.028,'Plumas blancas',.022,5)
    f.tube((.17,0,z+(.13 if wings else .3)),(.33,0,z+(.12 if wings else .25)),.014,'d8502f',.003,4)
    if wings:
        for s in (-1,1):
            for pts,m in (([(-.07,s*.04,z+.12),(.08,s*.04,z+.12),(.08,s*.36,z+.12+wings),(-.06,s*.36,z+.12+wings)],'Plumas blancas'),
                          ([(-.06,s*.36,z+.12+wings),(.08,s*.36,z+.12+wings),(-.02,s*.66,z+.12+1.3*wings),(-.15,s*.56,z+.12+1.2*wings)],'Plumas negras')):
                f.add(pts,[(0,1,2,3),(3,2,1,0)],m)
    else:
        for y in (-.022,.022):
            f.tube((-.01,y,0),(0,y,z+.07),.009,'d8502f',n=3)


def nido(q, u, v, w, k=1., birds=1):
    """A storks' nest: a tray of branches that grows every spring, and the birds at home."""
    lathe(q,u,v,[(w-.04*k,.1*k),(w+.06*k,.21*k),(w+.17*k,.25*k),(w+.15*k,.13*k)],'Ramas',9,azar.random())
    for i in range(8):
        a = 2.4*i+azar.random()
        q.tube((u+.13*k*cos(a),v+.13*k*sin(a),w+.11*k),(u+.33*k*cos(a+.6),v+.33*k*sin(a+.6),w+(.06+.05*(i%3))*k),.013*k,'Ramas',n=3)
    for i in range(birds):
        cigueña(q,u+(i-.5*(birds-1))*.2*k,v+.03*i,w+.14*k,azar.choice((.3,2.7,3.4,5.9))+azar.uniform(-.3,.3),1.15*k)


def cruz(q, u, v, z, h, m='Hierro'):
    lathe(q,u,v,[(z-.02,.02),(z+.04,.05),(z+.1,.05),(z+.14,.015)],'Dorado' if m == 'Dorado' else m,6)
    q.vertical(u,v,z+.1,z+h,.012,m,n=4)
    q.block(u,v,z+.72*h,.3*h,.02,.02,m)


def convento(q, h, w=1.7, l=3.6, wall='Ladrillo', cap='Teja', tower=True, nests=1, all=False):
    """A brick church of the friars: a nave, a square lantern over the crossing and a bell gable. The front is at v = 0."""
    e = .42*h
    q.block(0,l/2+.08,e/2-.505,w,l-.16,e+.99,wall)
    hastial(Plot(q,0,l/2+.08),w,l-.16,e,.24*w,'Teja vieja',wall,.08)
    q.block(0,.68*l,e/2-.505,1.7*w,.34*l,e+.99,wall)
    hastial(Plot(q,0,.68*l,0,pi/2),.34*l,1.7*w,e,.08*l,'Teja vieja',wall,.08)
    for a,b,c in ((w,l,l/2),(1.7*w,.34*l,.68*l)):
        for k,f,span,y in lados(Plot(q,0,c),a,b,all):
            n = max(1,round(span/(.62*w)))
            for i in range(n):
                vano(f,((i+.5)/n-.5)*span*.9,y,.55*e,.1*w,.28*e,'Caliza',1,'smoke')
                f.block((i/n-.5)*span,y-.02,.46*e-.2,.09*w,.08,.92*e+.4,'Ladrillo claro')
            f.block(0,y-.02,e-.03,span+.06,.08,.06,'Caliza')
    c = Plot(q,0,.68*l)
    c.block(0,0,e+.16*h,.98*w,.98*w,.42*h,wall)
    for k,f,span,y in lados(c,.98*w,.98*w,all):
        for u in (-.22*w,.22*w):
            vano(f,u,y,e+.2*h,.15*w,.11*h,'Caliza',1,'smoke')
        for u in (-.46*w,0.,.46*w):
            f.block(u,y-.015,e+.19*h,.07*w,.05,.34*h,'Ladrillo claro')
        f.block(0,y-.02,e+.36*h,span+.1,.1,.06,'Caliza')
    tejado(c,.98*w,.98*w,e+.38*h,.15*h,cap,'cuatro',.08)
    lathe(c,0,0,[(e+.5*h,.12*w),(e+.6*h,.12*w),(e+.6*h,.15*w),(e+.7*h,.01)],'Pizarra',8)
    f = Plot(q)
    top = 1.12*e+.1*h if tower else 1.06*e
    f.block(0,.08,(top-1.)/2,w,.16,top+1.,wall)
    arch(f,0.,-.014,0.,.36*w,.52*e,.18*w,'Caliza clara',9)
    arch(f,0.,-.026,0.,.26*w,.44*e,.13*w,'Madera',9)
    arch(f,0.,-.014,.66*e,.2*w,.3*e,.1*w,'Caliza clara',8)
    arch(f,0.,-.026,.68*e,.13*w,.25*e,.065*w,'smoke',8)
    if tower:
        f.block(0,.1,1.16*e,.8*w,.18,.3*e,wall)
        arcada(f,(-.18*w,.18*w),0.,.18,1.3*e,1.78*e,.1*w,1.56*e,'Ladrillo claro',half=.18*w,steps=6)
        polygon(f,[(-.44*w,1.78*e),(.44*w,1.78*e),(0.,2.02*e)],-.01,.2,'Caliza')
        for u in (-.18*w,.18*w):
            lathe(f,u,.09,[(1.42*e,.075*w),(1.47*e,.06*w),(1.6*e,.04*w),(1.65*e,.012*w)],'Bronce',7)
        for i in range(nests):
            nido(f,(i-.5*(nests-1))*.5*w,.08,(2. if nests == 1 else 1.86)*e,1.05,1+i%2)
    else:
        polygon(f,[(-.52*w,top),(.52*w,top),(0.,top+.33*w)],0.,.18,wall)
        for s in (-1,1):
            f.tube((s*.55*w,.08,top-.01),(0.,.08,top+.35*w),.024*w,'Caliza',n=5)
        arch(f,0.,-.014,top+.05*w,.13*w,.13*w,.065*w,'smoke',8)
        cruz(f,0.,.08,top+.35*w,.3*w)
        nido(c,.36*w,.36*w,e+.42*h,1.05,2)


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Plaza de Cervantes')
p = city_parts()
for i in range(12):
    for j in range(10):
        x, d = -54.+9*i, -76.+9.12*j
        p.face([(x,d,-.03),(x+9,d,-.03),(x+9,d+9.12,-.03),(x,d+9.12,-.03)],'Adoquín')
p.draw('Road bed',0,0,0)
ancho, largo = 3.5, (-16.6,16.8)   # half the width of the square, and both its ends
estatua, quiosco = 1.6, 9.7  # places on its axis
p = city_parts()
suelo(p,-ancho,ancho,largo[0]-.4,largo[1]+.4,.0,'Losa',8)
for s in (-1,1):
    a, b = sorted((s*2.8,s*2.28))
    suelo(p,a,b,largo[0]-.2,largo[1],.012,'Adoquín',6)
    for c in (2.28,2.8):
        suelo(p,s*c-.03,s*c+.03,largo[0]-.2,largo[1],.02,'Caliza clara',6)
p.draw('Open forum',0,0,0)
p = city_parts()
suelo(p,-2.08,2.08,-15.,14.6,.03,'Albero',12)
p.draw('Gravel • paseo',0,0,0)

arriates = [(v0,v1,s) for v0,v1 in ((-14.4,-10.9),(-10.1,-6.),(-5.2,-1.),(4.2,7.),(12.4,14.2)) for s in (-1,1)]
p = city_parts()
for v0,v1,s in arriates:
    a, b = sorted((s*.58,s*1.86))
    q = marco(p,(a+b)/2,(v0+v1)/2)
    q.block(0,0,.04,b-a+.1,v1-v0+.1,.06,'Granito claro')
    q.block(0,0,.055,b-a,v1-v0,.06,'Césped')
p.draw('Field • arriates',0,0,0)


def cervantes(p):
    """The bronze of 1879 on its pedestal."""
    q = marco(p,0.,estatua,0.,1.2)
    for i in range(3):
        q.block(0,0,.07+.08*i,1.6-.28*i,1.6-.28*i,.08,'Granito claro')
    q.block(0,0,.4,.76,.76,.22,'Granito')
    q.block(0,0,.55,.64,.64,.08,'Caliza')
    q.block(0,0,.95,.5,.5,.76,'Caliza clara')
    q.block(0,0,1.35,.66,.66,.06,'Caliza')
    q.block(0,0,1.42,.46,.46,.08,'Caliza clara')
    for k,f,span,y in lados(q,.5,.5):
        quad(f,0.,y-.012,.68,.34,.5,'Bronce')
        f.block(0,y-.02,1.22,.3,.03,.05,'Caliza dorada')
    g = Plot(q,0,0,1.46,-.15)
    for s in (-1,1):
        g.tube((s*.075,-.02*s,0.),(s*.055,0,.38),.045,'Bronce',.062,6)
        g.block(s*.075,-.05,.025,.075,.16,.05,'Bronce')
    g.vertical(0,0,.34,.5,.125,'Bronce',.11,n=8)
    g.vertical(0,0,.48,.76,.09,'Bronce',.13,n=8)
    lathe(g,0,0,[(.75,.06),(.78,.115),(.805,.115),(.82,.05)],'Bronce',9)
    lathe(g,0,-.012,[(.81,.036),(.85,.062),(.93,.062),(.985,.02)],'Bronce',7)
    # The cape hangs from both shoulders. He holds the quill in his right hand and papers in his left.
    for a,b in ((-.17,-.06),(-.06,.06),(.06,.17)):
        g.face([(b,.11,.12),(a,.11,.12),(.8*a,.085,.77),(.8*b,.085,.77)],'Bronce')
        g.face([(a,.1,.12),(b,.1,.12),(.8*b,.075,.77),(.8*a,.075,.77)],'Bronce')
    g.tube((-.13,0,.72),(-.21,-.07,.56),.038,'Bronce',.03,5)
    g.tube((-.21,-.07,.56),(-.1,-.19,.64),.03,'Bronce',.024,5)
    g.tube((-.1,-.19,.62),(-.06,-.24,.82),.01,'Bronce',.004,3)
    g.tube((.13,0,.72),(.22,-.04,.55),.038,'Bronce',.03,5)
    g.block(.19,-.12,.53,.12,.02,.16,'Bronce')
    for i in range(16):
        a = 2*pi*i/16
        q.vertical(1.06*cos(a),1.06*sin(a),.02,.3,.02,'Hierro',n=4)
        b = 2*pi*(i+1)/16
        for z in (.13,.27):
            q.tube((1.06*cos(a),1.06*sin(a),z),(1.06*cos(b),1.06*sin(b),z),.01,'Hierro',n=3)


def templete(p):
    """The bandstand: eight iron columns on a stone drum below a roof like a crown."""
    q = marco(p,0.,quiosco,pi/8,1.12)
    for i in range(3):
        lathe(q,0,0,[(.02+.08*i,1.52-.15*i),(.1+.08*i,1.52-.15*i)],'Granito claro',8,pi/8)
    lathe(q,0,0,[(.26,1.03),(.56,1.03),(.56,1.1),(.62,1.1)],'Caliza',8,pi/8)
    pts = [(cos(i*pi/4+pi/8),sin(i*pi/4+pi/8)) for i in range(8)]
    for i,(a,b) in enumerate(pts):
        c, e = pts[(i+1)%8]
        q.vertical(a,b,.62,1.72,.035,'Hierro verde',.028,n=6)
        q.vertical(a,b,.62,.74,.055,'Hierro verde',.04,n=6)
        q.vertical(a,b,1.62,1.72,.035,'Hierro verde',.07,n=6)
        for z in (.68,.95):
            q.tube((a,b,z),(c,e,z),.013,'Hierro verde',n=4)
        for j in range(1,8):
            t = j/8
            q.vertical(a+(c-a)*t,b+(e-b)*t,.68,.95,.008,'Hierro verde',n=3)
        # A lace of arches below the eaves.
        for j in range(8):
            t, s = j/8, (j+1)/8
            f = lambda k: 1.72-.24*(2*k-1)**4
            pa, pb = (a+(c-a)*t,b+(e-b)*t), (a+(c-a)*s,b+(e-b)*s)
            v = [(*pa,f(t)-.03),(*pb,f(s)-.03),(*pb,1.74),(*pa,1.74)]
            q.face(v,'Hierro verde')
            q.face(v[::-1],'Hierro verde')
    lathe(q,0,0,[(1.72,1.06),(1.74,1.22),(1.79,1.24),(1.83,1.2),(1.98,.82),(2.1,.52),(2.2,.42),(2.32,.42),(2.42,.46),(2.56,.34),(2.68,.14),(2.76,.05)],'Zinc',16,pi/16)
    for i in range(8):
        a = i*pi/4+pi/8
        q.tube((1.2*cos(a),1.2*sin(a),1.84),(.44*cos(a),.44*sin(a),2.21),.022,'Hierro verde',n=4)
        lathe(q,1.24*cos(a),1.24*sin(a),[(1.8,.02),(1.86,.045),(1.92,.02),(1.98,.005)],'Hierro verde',5)
    lathe(q,0,0,[(2.74,.05),(2.8,.08),(2.88,.08),(2.94,.02),(3.2,.006)],'Hierro verde',6)
    lathe(q,0,0,[(1.45,.02),(1.5,.09),(1.6,.09),(1.65,.02)],'Globo',8)


p = city_parts()
cervantes(p)
p.draw('Cervantes',0,0,0)
p = city_parts()
templete(p)
p.draw('Quiosco de la música',0,0,0)
p = city_parts()
for v,r in ((estatua,1.75),(quiosco,2.1)):
    lathe(marco(p,0.,v),0,0,[(.02,r),(.045,r)],'Losa clara',32)
p.draw('Open forum • rotondas',0,0,0)
plots.reserve(*lugar(0.,.2),2*ancho,34.4,giro,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Colegio de San Ildefonso')
ORO, LUZ, HONDO = 'Caliza dorada', 'Caliza dorada clara', 'Caliza dorada honda'
colegio = -10.35, 6.8        # middle of the front in the grid of the square


def columna(f, u, y, z0, z1, r, m=LUZ):
    """An engaged column with base and capital."""
    f.block(u,y,z0+.05,2.7*r,2.7*r,.1,m)
    f.vertical(u,y,z0+.1,z1-.08,r,m,.86*r,n=8)
    f.block(u,y,z1-.045,2.9*r,2.9*r,.07,m)


def flamero(q, u, v, z, k=1., m=LUZ):
    """A stone torch on the parapet."""
    lathe(q,u,v,[(z,.06*k),(z+.08*k,.06*k),(z+.12*k,.03*k),(z+.2*k,.08*k),(z+.28*k,.075*k),(z+.34*k,.035*k),(z+.4*k,.055*k),(z+.56*k,.005)],m,7)


def disco(f, u, y, z, r, m, n=14):
    polygon(f,[(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)],y,.03,m)


def ventana_rica(f, u, y, z, w, h, curved):
    """A window of the main floors between small columns, under a pediment."""
    f.block(u,y-.02,z+h/2,w+.26,.05,h+.08,LUZ)
    quad(f,u,y-.052,z,w,h,'smoke')
    for s in (-1,1):
        f.vertical(u+s*(w/2+.085),y-.075,z-.04,z+h,.028,LUZ,.024,n=6)
        f.block(u+s*(w/2+.085),y-.07,z-.1,.09,.1,.12,HONDO)
    f.block(u,y-.06,z+h+.045,w+.34,.12,.07,LUZ)
    f.block(u,y-.05,z-.055,w+.3,.1,.05,LUZ)
    if curved:
        polygon(f,[(u+(w/2+.13)*cos(pi*i/8),z+h+.08+.15*sin(pi*i/8)) for i in range(9)],y-.09,.09,LUZ)
        disco(f,u,y-.1,z+h+.13,.045,HONDO,8)
    else:
        polygon(f,[(u-w/2-.17,z+h+.08),(u+w/2+.17,z+h+.08),(u,z+h+.27)],y-.09,.09,LUZ)
        polygon(f,[(u-w/2-.05,z+h+.105),(u+w/2+.05,z+h+.105),(u,z+h+.21)],y-.1,.02,HONDO)


def fachada(p):
    """The front of the university, 1553: five bays, an open gallery, the arms of Charles V and God the Father on top."""
    q = marco(p,*colegio,0.,1.1)
    W, L = 6., 1.6
    q.block(0,L/2,1.7,W,L,4.2,ORO)
    q.block(0,L/2-.03,.14,W+.12,L+.06,.3,'Granito')
    for z,h,out in ((1.5,.15,.11),(2.8,.15,.11),(3.68,.2,.17)):
        cornisa(q,W,L,z,h,out,LUZ,L/2)
    q.block(0,L/2,2.94,W+.05,L+.05,.05,HONDO)
    q.block(0,L/2,1.68,W+.05,L+.05,.04,HONDO)
    bays, edges = (-2.32,-1.2,1.2,2.32), (-2.88,-1.76,1.76,2.88)
    for z0,z1,r in ((.3,1.5,.06),(1.66,2.8,.052),(2.97,3.68,.042)):
        for u in edges:
            columna(q,u,-.05,z0,z1,r)
        for u in (.5,.7):
            for s in (-1,1):
                columna(q,s*u,-.07,z0,z1,r)
    for i,u in enumerate(bays):
        ventana_rica(q,u,0.,.74,.34,.46,False)
        reja(q,u,0.,.74,.36,.46)
        ventana_rica(q,u,0.,1.98,.3,.52,i in (1,2))
        disco(q,u,-.02,1.79,.07,HONDO,10)
        for j in (-1,0,1):
            c = u+.3*j
            arch(q,c,-.012,3.05,.25,.5,.125,LUZ,8)
            arch(q,c,-.024,3.07,.17,.44,.085,'reveal',8)
            q.vertical(c+.15,-.03,3.04,3.4,.018,LUZ,n=5)
        q.block(u,-.03,3.03,1.02,.07,.05,LUZ)
    # The door, the window of the library with its balcony, and the imperial arms.
    arch(q,0.,-.015,.0,.78,1.16,.39,LUZ,14)
    arch(q,0.,-.03,.0,.6,1.04,.3,HONDO,14)
    arch(q,0.,-.042,.0,.5,.98,.25,'Madera',14)
    for s in (-1,1):
        disco(q,s*.3,-.03,1.3,.075,LUZ,10)
        disco(q,s*.3,-.03,2.62,.075,LUZ,10)
    q.block(0,-.1,.05,1.5,.5,.1,'Granito claro')
    q.block(0,-.05,.13,1.2,.3,.1,'Granito claro')
    arch(q,0.,-.015,1.7,.68,.92,.34,LUZ,12)
    arch(q,0.,-.03,1.74,.5,.8,.25,'amber',12)
    quad(q,0.,-.04,1.74,.02,.78,'joinery')
    balcon(q,0.,-.02,1.72,.9,.16,.2,0.)
    q.block(0,-.035,3.32,.98,.05,.72,HONDO)
    polygon(q,[(-.3,3.6),(-.3,3.28),(-.2,3.08),(0.,2.98),(.2,3.08),(.3,3.28),(.3,3.6)],-.1,.05,LUZ)
    polygon(q,[(-.045,3.1),(.045,3.1),(.07,3.22),(.25,3.16),(.2,3.32),(.27,3.5),(.12,3.44),(.1,3.56),(.04,3.5),(-.04,3.5),(-.1,3.56),(-.12,3.44),
               (-.27,3.5),(-.2,3.32),(-.25,3.16),(-.07,3.22)],-.118,.02,HONDO)
    q.block(0,-.09,3.64,.3,.06,.07,LUZ)
    for s in (-1,1):
        q.vertical(s*.4,-.075,3.,3.62,.028,LUZ,n=6)
    # The parapet with its torches, and the gable in the middle.
    for s in (-1,1):
        a, b = .86, 3.1
        q.block(s*(a+b)/2,-.06,3.8,b-a,.1,.05,LUZ)
        q.block(s*(a+b)/2,-.06,4.04,b-a,.1,.05,LUZ)
        for i in range(20):
            q.vertical(s*(a+(b-a)*(i+.5)/20),-.06,3.82,4.02,.024,LUZ,n=4)
        for u in (1.76,3.04):
            q.block(s*u,-.06,3.93,.14,.14,.3,LUZ)
            flamero(q,s*u,-.06,4.07,1.1)
        for v in (.75,1.5):
            q.block(s*3.05,v,3.92,.1,.12,.28,LUZ)
        q.block(s*3.05,.8,4.04,.09,1.6,.05,LUZ)
    q.block(0,.12,4.05,1.6,.44,.6,ORO)
    disco(q,0.,-.125,4.06,.2,HONDO,14)
    lathe(q,0.,-.13,[(3.92,.1),(4.06,.09),(4.1,.04),(4.12,.06),(4.2,.06),(4.24,.02)],LUZ,7)
    for s in (-1,1):
        columna(q,s*.68,-.14,3.78,4.34,.05)
        polygon(q,[(s*.42-.1,3.84),(s*.42+.1,3.84),(s*.42+.05,4.18),(s*.42-.05,4.18)],-.12,.03,LUZ)
        flamero(q,s*.84,0.,4.44,.9)
    q.block(0,.1,4.38,1.86,.56,.09,LUZ)
    polygon(q,[(-.93,4.42),(.93,4.42),(0.,4.84)],-.16,.5,LUZ)
    polygon(q,[(-.66,4.47),(.66,4.47),(0.,4.76)],-.175,.02,HONDO)
    flamero(q,0.,.05,4.8,1.15)
    # The tiles behind the parapet.
    f = Plot(q,0,L/2+.12)
    tejado(f,W-.1,L-.3,3.84,.36,'Teja','cuatro',.02)


def capilla(p):
    """The chapel of Saint Ildefonsus, of brick and rubble, with the bell gable and its storks."""
    q = marco(p,-6.1,colegio[1]+.06)
    w, l, h = 1.8, 6.6, 2.35
    q.block(0,l/2,h/2-.2,w,l,h+.4,'Mampostería')
    for k,f,span,y in lados(Plot(q,0,l/2),w,l):
        aparejo(f,span,y,.25,h,piers=2 if k%2 == 0 else 7)
        quad(f,0.,y-.014,0.,span,.26,'Granito')
        if k%2:
            for i in range(3):
                vano(f,(i-1)*1.9,y,1.4,.22,.5,'Caliza',1,'smoke')
        else:
            arch(f,0.,y-.02,0.,.52,.86,.26,'Caliza clara',10)
            arch(f,0.,y-.032,0.,.38,.76,.19,'Madera',10)
            disco(f,0.,y-.03,1.62,.2,'Caliza clara',14)
            disco(f,0.,y-.045,1.62,.13,'smoke',14)
        f.block(0,y-.03,h-.05,span+.1,.12,.1,'Ladrillo claro')
    hastial(Plot(q,0,l/2+.2),w,l-.4,h,.42,'Teja vieja','Ladrillo',.1)
    f = Plot(q,0,.03)
    f.block(0,.12,h+.22,1.5,.24,.5,'Ladrillo')
    arcada(f,(-.33,.33),0.,.24,h+.45,h+1.28,.19,h+.92,'Ladrillo claro',half=.34)
    f.block(0,.12,h+1.31,1.52,.32,.07,'Caliza')
    arcada(f,(0.,),0.03,.18,h+1.34,h+1.78,.13,h+1.55,'Ladrillo claro',half=.28)
    polygon(f,[(-.36,h+1.78),(.36,h+1.78),(0.,h+2.02)],0.,.24,'Caliza')
    for u,z in ((-.33,h+.9),(.33,h+.9),(0.,h+1.53)):
        lathe(f,u,.12,[(z-.16,.12),(z-.1,.1),(z+.04,.06),(z+.08,.02)],'Bronce',8)
        f.block(u,.12,z+.09,.36 if u else .24,.03,.03,'Madera')
    nido(f,-.5,.12,h+1.36,.95,1)
    nido(f,.52,.12,h+1.36,.85,1)
    nido(f,0.,.12,h+2.02,1.05,2)


def claustro(p, u, v, w, l, *, k=1., wing=1.2, h=1.95, floors=3, wall='Revoco crema', piedra='Granito claro', roof='Teja', bay=.44, pozo=True):
    """Four wings round a paved court. The arcades of the far wings are turned to the camera."""
    q = marco(p,u,v,0.,k)
    s, rise = h/floors, .2*wing+.1
    o, top = .1, h+rise
    a, b = w/2, l/2
    ways = ((-1,-1),(1,-1),(1,1),(-1,1))
    out = [(i*(a+o),j*(b+o)) for i,j in ways]
    ridge = [(i*(a-wing/2),j*(b-wing/2)) for i,j in ways]
    hole = [(i*(a-wing-.08),j*(b-wing-.08)) for i,j in ways]
    for c in range(4):
        e = (c+1)%4
        q.face([(*out[c],h),(*out[e],h),(*ridge[e],top),(*ridge[c],top)],roof)
        q.face([(*ridge[c],top),(*ridge[e],top),(*hole[e],h),(*hole[c],h)],roof)
        q.face([(*out[c],h-.05),(*out[e],h-.05),(*out[e],h),(*out[c],h)],roof)
        q.face([(*hole[e],h-.05),(*hole[c],h-.05),(*hole[c],h),(*hole[e],h)],roof)
        q.tube((*ridge[c],top),(*ridge[e],top),.04,'Teja clara',n=5)
        q.tube((*out[c],h),(*ridge[c],top),.034,'Teja clara',n=5)
    for side,f,span,y in lados(q,w,l,True):
        f.face([(-span/2,y,-.3),(span/2,y,-.3),(span/2,y,h),(-span/2,y,h)],wall)
        if f.point(0,1)[1] > f.point(0,0)[1]:
            n = round(span/.74)
            for j in range(floors if floors < 3 else 2):
                t = h/(floors if floors < 3 else 2)
                for i in range(n):
                    c = ((i+.5)/n-.5)*span*.97
                    vano(f,c,y,(j+.3)*t,.22,.44*t,'Caliza',2)
                    if j == 0:
                        reja(f,c,y,.3*t,.22,.44*t)
            quad(f,0.,y-.014,0.,span,.2,'Granito')
            f.block(0,y-.02,h-.03,span+.08,.08,.07,'Caliza')
        else:
            i = Plot(q,0,0,0,(side+2)*pi/2)
            e, plane = span-2*wing+.2, (b if side%2 == 0 else a)-wing
            i.face([(-e/2,plane,0.),(e/2,plane,0.),(e/2,plane,h),(-e/2,plane,h)],piedra)
            n = max(3,round(e/bay))
            for j in range(floors):
                for c in range(n):
                    x = ((c+.5)/n-.5)*e
                    arch(i,x,plane-.014,j*s+.05,.72*e/n,.8*s,.36*e/n,'Zaguán',8)
                    if j:
                        quad(i,x,plane-.02,j*s+.05,.72*e/n,.17*s,piedra)
                for c in range(n+1):
                    i.vertical((c/n-.5)*e,plane-.03,j*s+.05,(j+.62)*s,.032,'Caliza clara',n=5)
                i.block(0,plane-.03,(j+1)*s-.045,e,.07,.05,'Caliza clara')
    q.block(0,0,.02,w-2*wing,l-2*wing,.07,'Losa clara')
    if pozo:
        lathe(q,0,0,[(.0,.34),(.08,.34),(.08,.21),(.3,.19),(.34,.24),(.38,.24)],'Caliza clara',10)
        for i in (-1,1):
            q.tube((i*.19,0,.36),(i*.15,0,.72),.014,'Hierro',n=4)
        q.tube((-.17,0,.72),(.17,0,.72),.016,'Hierro',n=4)
    plots.reserve(*lugar(u,v),k*w,k*l,giro,fixed=True)


p = city_parts()
fachada(p)
p.draw('Colegio de San Ildefonso',0,0,0)
p = city_parts()
capilla(p)
p.draw('Capilla de San Ildefonso',0,0,0)
p = city_parts()
claustro(p,-17.2,11.3,7.1,8.8,h=2.05)
claustro(p,-10.35,12.5,6.4,7.6,h=1.7,floors=2,wall='Revoco arena',roof='Teja nueva')
claustro(p,-8.9,19.3,5.6,5.6,h=1.1,floors=1,wing=1.05,wall='Revoco crema',piedra='Revoco amarillo',roof='Teja vieja',bay=.5)
p.draw('Patios de la Universidad',0,0,0)
plots.reserve(*lugar(-9.4,10.),8.6,6.6,giro,fixed=True)
p = city_parts()
q = marco(p,-13.9,19.)
q.block(0,0,.7,2.4,5.2,1.8,'Ladrillo claro')
for k,f,span,y in lados(q,2.4,5.2):
    for i in range(2 if k%2 == 0 else 4):
        vano(f,((i+.5)/(2 if k%2 == 0 else 4)-.5)*span*.94,y,.7,.26,.5,'Caliza',1)
    f.block(0,y-.02,1.56,span+.08,.08,.08,'Caliza')
tejado(q,2.4,5.2,1.6,.46,'Teja','cuatro')
p.draw('Paraninfo',0,0,0)
plots.reserve(*lugar(-13.9,19.),2.6,5.4,giro,fixed=True)

# Plaza de San Diego in front of the college, with Cardinal Cisneros among the hedges.
p = city_parts()
suelo(p,-22.,-5.15,-4.5,7.,.0,'Losa clara',4)
p.draw('Open forum • San Diego',0,0,0)
jardines = [(-13.,-10.7,-.4,3.8),(-10.,-7.7,-.4,3.8),(-20.9,-14.8,-1.8,4.6)]
p = city_parts()
for u0,u1,v0,v1 in jardines:
    q = marco(p,(u0+u1)/2,(v0+v1)/2)
    q.block(0,0,.02,u1-u0+.1,v1-v0+.1,.08,'Granito claro')
    q.block(0,0,.035,u1-u0,v1-v0,.08,'Césped')
p.draw('Field • San Diego',0,0,0)
paseos = -17.85, 1.4      # where the paths of the third lawn cross
p = city_parts()
q = marco(p,*paseos)
q.block(0,0,.04,5.9,.46,.082,'Losa clara')
q.block(0,0,.04,.46,6.4,.084,'Losa clara')
lathe(q,0,0,[(.06,1.12),(.084,1.12),(.084,.62)],'Losa clara',24)
lathe(q,0,0,[(.08,.66),(.14,.66),(.14,.6)],'Granito claro',24)
lathe(q,0,0,[(.11,.61),(.115,0.)],'Césped',24)
p.draw('Paseos de San Diego',0,0,0)
p = city_parts()
q = marco(p,-10.35,1.6,.1,.85)
q.block(0,0,.1,.7,.7,.2,'Granito')
q.block(0,0,.55,.42,.42,.8,'Granito claro')
lathe(q,0,0,[(.95,.2),(1.,.21),(1.4,.15),(1.68,.17),(1.76,.06),(1.82,.085),(1.92,.08),(1.98,.03)],'Bronce',9)
q.vertical(.24,-.06,.95,2.12,.013,'Bronce',n=4)
q.block(.24,-.06,2.,.14,.02,.02,'Bronce')
p.draw('Cisneros',0,0,0)
plots.reserve(*lugar(-13.6,1.2),16.8,11.4,giro,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Santa María la Mayor')
torre = .5, 19.6


def santa_maria(p):
    """What the war left of the parish where Cervantes was baptised: the tower, a chapel and the stumps of the nave."""
    q = marco(p,*torre)
    w, e = 1.6, 4.7
    q.block(0,0,e/2-.25,w,w,e+.5,'Mampostería')
    for k,f,span,y in lados(q,w,w):
        aparejo(f,span,y,.4,e,'Ladrillo claro',2,.47)
        quad(f,0.,y-.016,-.3,span,.7,'Granito claro')
        for z in (1.4,2.65,3.8):
            quad(f,0.,y-.02,z-.03,.2,.44,'Caliza clara')
            quad(f,0.,y-.028,z,.12,.38,'reveal')
    cornisa(q,w,w,e,.2,.14,'Caliza clara')
    campanas(q,1.5,e+.2,e+1.52,'Caliza')
    for k,f,span,y in lados(q,1.5,1.5):
        for u in (-.7,0.,.7):
            f.block(u,y-.02,e+.82,.1,.08,1.2,'Caliza clara')
    cornisa(q,1.5,1.5,e+1.5,.2,.17,'Caliza clara')
    tejado(q,1.5,1.5,e+1.74,.46,'Teja','cuatro',.12)
    cruz(q,0.,0.,e+2.2,.62)
    for u,v,b,k in ((-.74,-.74,1,1.05),(.74,-.74,2,1.),(.72,.74,1,.95)):
        q.block(u,v,e+1.82,.2,.2,.22,'Caliza clara')
        nido(q,u,v,e+1.94,k,b)
    # The chapel of the Oidor, where the font stands.
    c = marco(p,2.95,19.7)
    w, l, h = 3.2, 2.5, 1.62
    c.block(0,0,h/2-.2,w,l,h+.4,'Mampostería')
    for k,f,span,y in lados(c,w,l):
        aparejo(f,span,y,.24,h,'Ladrillo',3 if k%2 == 0 else 2)
        quad(f,0.,y-.014,-.2,span,.44,'Granito claro')
        if k%2 == 0:
            arch(f,-.1,y-.02,0.,.74,1.12,.37,'Caliza clara',12)
            arch(f,-.1,y-.032,0.,.54,.98,.27,'Madera',12)
            for u in (-1.15,1.05):
                vano(f,u,y,.72,.26,.5,'Caliza clara',2)
                reja(f,u,y,.72,.26,.5)
        f.block(0,y-.03,h-.04,span+.1,.1,.09,'Ladrillo claro')
    tejado(c,w,l,h,.56,'Teja nueva','cuatro')
    # One bay of the choir still stands, between the stumps of the pillars.
    r = marco(p,-1.75,20.6)
    arcada(r,(-.75,.75),0.,.3,0.,1.75,.52,.75,'Caliza',half=.75,pointed=True)
    for u,h in ((-1.5,2.2),(0.,2.5),(1.5,1.2)):
        r.block(u,.15,h/2,.3,.44,h,'Mampostería')
    for i in range(4):
        for s,h in ((-1,(.3,.7,.36,.9)[i]),(1,(.55,.3,.8,.4)[i])):
            t = marco(p,-3.9+1.05*i,18.9+.55*s)
            lathe(t,0,0,[(-.05,.2),(.12,.2),(.12,.14),(h,.14),(h+.03,.09)],'Caliza clara',8,pi/8)


p = city_parts()
santa_maria(p)
p.draw('Santa María la Mayor',0,0,0)
p = city_parts()
suelo(p,-4.6,5.2,17.2,21.8,.0,'Losa',2)
p.draw('Open forum • Santa María',0,0,0)
p = city_parts()
q = marco(p,-2.4,19.1)
q.block(0,0,.02,4.2,2.6,.08,'Césped')
p.draw('Field • Santa María',0,0,0)
plots.reserve(*lugar(.3,19.5),10.2,4.4,giro,fixed=True)


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Casas')


def casa(p, x, d, w, l, floors, turn=0., k=1., *, s=.52, wall='Revoco ocre', roof='Teja', trim='Caliza', style='dos', arcade=0,
         fino=2, balcony=1, stacks=1, blind=(), rise=.21, extra=None):
    """A town house of w x l centred on (x, d), drawn k times as large. Its front looks towards -v.

    arcade is the number of bays behind posts on the ground floor. blind lists the party walls: 1 right, 3 left.
    """
    q = Plot(p,x,d,0.,turn,k)
    h = floors*s+.12
    deep, low = (.55,1.12*s) if arcade else (0.,0.)
    if arcade:
        q.block(0,deep/2,low/2-.2,w,l-deep,low+.4,wall)
        q.block(0,0,(h+low)/2,w,l,h-low,wall)
        q.block(0,-l/2+.3,low+.01,w-.02,.6,.02,'Madera')
        soportal(Plot(q),w,-l/2,low,arcade,deep)
    else:
        q.block(0,0,(h-.5)/2,w,l,h+.5,wall)
    awning = azar.choice(('Lona verde','Lona','Lona verde','Lona ocre')) if azar.random() < .3 else None
    bay = azar.random() < .16 and floors > 2
    for side,f,span,y in lados(q,w,l):
        if side in blind:
            continue
        n = max(1,round(span/.66))
        t = span/n
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.97
                if j == 0:
                    if arcade and side == 0:
                        continue
                    if side%2 == 0 and (i*7+floors+round(9*w))%3 == 0:
                        quad(f,u,y-.012,0.,.34,.86*s,trim)
                        quad(f,u,y-.022,0.,.25,.78*s,azar.choice(('Madera','Hierro verde','Madera')))
                    else:
                        vano(f,u,y,.34*s,.2,.42*s,trim,min(fino,1))
                        if fino > 1:
                            reja(f,u,y,.34*s,.2,.42*s)
                elif bay and side%2 == 0 and i == n//2 and j == 1:
                    mirador(f,u,y,1.08*s,.62*t,(floors-1.24)*s)
                elif bay and side%2 == 0 and i == n//2:
                    continue
                else:
                    small = j == floors-1 and floors > 2
                    tall = balcony >= j and side%2 == 0
                    vano(f,u,y,(j+(.06 if tall else .34 if small else .24))*s+.06,min(.23,.36*t),(.74 if tall else .4 if small else .56)*s,trim,fino)
                    if tall and fino > 1:
                        balcon(f,u,y,j*s+.09,min(.5,.8*t))
                        if awning:
                            toldo(f,u,y,(j+.9)*s+.06,min(.36,.6*t),awning)
        if fino > 1:
            if not (arcade and side == 0):
                quad(f,0.,y-.01,0.,span,.13,'Granito')
            f.block(0,y,low+.02 if arcade and side == 0 else s+.03,span+.02,.05,.035,trim)
        f.block(0,y-.02,h-.035,span+.06,.1,.06,trim)
    rise = rise*(l if style == 'dos' else min(w,l) if style == 'cuatro' else w)+.05
    tejado(q,w,l,h,rise,roof,style,.13,wall,'Teja clara' if roof != 'Teja clara' else 'Teja')
    for i in range(stacks):
        u, v = (.3 if i%2 else -.32)*w*azar.uniform(.8,1.1), (.14 if i < 2 else -.2)*l*azar.uniform(.4,1.3)
        chimenea(q,u,v,h,h+rise*.8+azar.uniform(.1,.24))
    if extra == 'buhardilla' and style != 'hastial':
        for side,f,span,y in lados(q,w,l):
            if side%2 == 0:
                buhardilla(f,.08*span,y+(l/2+.13)*.31,h+rise*.5,wall,roof)
    return q


def grande(d):
    """Houses, trees and people grow towards the viewer. The square and everything behind it keeps its size."""
    return 1.+.021*max(0.,-d-14.)


lens = bd.Lens()


def hilera(name, seed, points, *, w=(1.6,2.5), l=(1.9,2.4), floors=(2,2,3,3), fino=2, s=(.5,.57), arcades=0., gaps=0., sway=.02, step=.05,
           styles=('dos','dos','cuatro','dos','hastial'), extras=.2, size=grande, grid=True, blank=.3):
    """Houses side by side. Their fronts follow the points, and they stand on the left-hand side of that line."""
    r, p = Random(seed), city_parts()
    if grid:
        points = [lugar(*q) for q in points]
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, row = 0., []
    w1, l1 = r.uniform(*w), r.uniform(*l)
    while at < run[-1]:
        k = size(linea(ds,at))
        a, b, c, e = linea(xs,at), linea(ds,at), linea(xs,at+k*w1), linea(ds,at+k*w1)
        if at+k*w1 > run[-1]+blank:
            break
        t = atan2(e-b,c-a)
        o = k*l1/2+r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        if abs(x) > lens.reach(d)+1.5 or d < -53.5 or not plots.fits(x,d,.92*k*w1,.88*k*l1,t):
            at += .2
            continue
        plots.reserve(x,d,k*w1,k*l1,t,fixed=True)
        row.append((at,at+k*w1,x,d,k,w1,l1,t+r.uniform(-sway,sway)))
        at += k*w1+(r.uniform(.4,1.) if r.random() < gaps else 0.)
        w1, l1 = r.uniform(*w), r.uniform(*l)
    last = None, None
    for i,(start,stop,x,d,k,w1,l1,t) in enumerate(row):
        last = r.choice([q for q in revocos if q != last[0]]), r.choice([q for q in tejas if q != last[1]])
        blind = [side for side,near in ((3,i > 0 and start-row[i-1][1] < .1),(1,i < len(row)-1 and row[i+1][0]-stop < .1)) if near]
        casa(p,x,d,w1+.01,l1,r.choice(floors),t,k,s=r.uniform(*s),wall=last[0],roof=last[1],
             trim=r.choice(('Caliza','Caliza clara','Granito claro')),style=r.choice(styles),
             arcade=max(2,round(w1/.62)) if r.random() < arcades else 0,fino=fino,balcony=r.choice((0,1,1,2)),
             stacks=r.choice((1,1,2,2)),blind=blind,extra='buhardilla' if r.random() < extras else None)
    for start,stop,x,d,k,w1,l1,t in row:
        q = Plot(p,x,d,0.,t,k)
        q.block(0,-l1/2-.16,.012,w1+.02,.32,.05,'Losa clara')
        q.block(0,-l1/2-.335,.012,w1+.02,.03,.056,'Granito')
    if row:
        p.draw(name,0,0,0)
    return row


def calle(points, half, grid=True):
    """Keep a street free of houses."""
    if grid:
        points = [lugar(*q) for q in points]
    for (x,d),(u,v) in zip(points,points[1:]):
        n = round(hypot(u-x,v-d)/1.6)+1
        for i in range(n):
            t = (i+.5)/n
            e = d+(v-d)*t
            plots.reserve(x+(u-x)*t,e,2*half*grande(e),hypot(u-x,v-d)/n+.2,atan2(x-u,v-d),fixed=True)


def ayuntamiento(p):
    """The town hall in the row of the square, with the clock on its roof."""
    q = marco(p,ancho+1.35,11.4,-pi/2)
    w, l, h = 4.4, 2.7, 1.92
    q.block(0,0,h/2-.2,w,l,h+.4,'Revoco amarillo')
    for k,f,span,y in lados(q,w,l):
        n = 7 if k%2 == 0 else 3
        quad(f,0.,y-.01,0.,span,.62,'Caliza')
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.96
            arch(f,u,y-.018,0.,.4,.54,.2,'Caliza clara',9)
            arch(f,u,y-.03,0.,.29,.46,.145,azar.choice(('honey','amber','Madera')),9)
            vano(f,u,y,.76,.24,.42,'Caliza clara',2)
            f.block(u,y-.05,1.23,.36,.09,.04,'Caliza clara')
            vano(f,u,y,1.38,.22,.32,'Caliza clara',2)
        f.block(0,y-.02,.64,span+.06,.08,.06,'Caliza clara')
        balcon(f,0.,y,.7,.62*span,.18,.2,0.)
        f.block(0,y-.03,h-.05,span+.12,.13,.1,'Caliza clara')
    tejado(q,w,l,h,.5,'Teja','cuatro')
    t = Plot(q,0,-l/2+.62)
    t.block(0,0,h+.5,1.02,1.02,1.1,'Revoco amarillo')
    cornisa(t,1.02,1.02,h+1.02,.12,.08,'Caliza clara')
    for k,f,span,y in lados(t,1.02,1.02):
        disco(f,0.,y-.02,h+.62,.33,'Caliza clara',20)
        disco(f,0.,y-.035,h+.62,.28,'Hierro',20)
        disco(f,0.,y-.045,h+.62,.26,'Esfera',20)
        f.tube((0,y-.06,h+.62),(.1,y-.06,h+.7),.012,'Hierro',n=4)
        f.tube((0,y-.06,h+.62),(-.04,y-.06,h+.83),.01,'Hierro',n=4)
        for u in (-.46,.46):
            quad(f,u,y-.012,h,.1,1.02,'Caliza clara')
    lathe(t,0,0,[(h+1.14,.5),(h+1.2,.46),(h+1.36,.28),(h+1.42,.24)],'Pizarra',4,pi/4)
    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
        t.vertical(.15*a,.15*b,h+1.42,h+1.84,.018,'Hierro',n=4)
    lathe(t,0,0,[(h+1.52,.1),(h+1.58,.085),(h+1.7,.05),(h+1.74,.01)],'Bronce',8)
    lathe(t,0,0,[(h+1.84,.26),(h+1.88,.25),(h+1.98,.14),(h+2.12,.03),(h+2.4,.008)],'Pizarra',8)


p = city_parts()
ayuntamiento(p)
p.draw('Ayuntamiento',0,0,0)
plots.reserve(*lugar(ancho+1.35,11.4),2.7,4.4,giro,fixed=True)
for w,palette in ((-.8,('31519e',)),(0.,('b3202c','edb92e','edb92e','b3202c')),(.8,('c02a35',))):
    rod(xyz(*lugar(ancho-.16,11.4-w),.86),xyz(*lugar(ancho-.52,11.4-w),1.42),.013,'Hierro')
    tricolour('Bandera',*lugar(ancho-.5,11.4-w),1.4,.42,palette,-.5)

# Calle Mayor leaves the square on the right, turns and points at the tower of the Magistral.
mayor = [(11.6,3.9),(12.6,8.),(13.8,14.),(15.,20.6)]
calle([(3.4,2.),(5.9,2.1)],.72)
calle(mayor,.78,False)
hilera('Plaza • poniente',11,[(ancho,16.9),(ancho,-16.8)],floors=(2,3,3),arcades=1.,l=(2.,2.2),styles=('dos',),sway=.0,step=.02,extras=.34)
hilera('Plaza • levante',12,[(-ancho,-16.8),(-ancho,16.)],floors=(2,3,2),l=(1.5,1.7),arcades=.4,styles=('dos','dos','cuatro'),sway=.0,step=.02)
hilera('Calle Mayor • norte',13,[(11.,5.4),(11.8,8.2),(13.,14.2),(14.1,19.4)],floors=(2,3,3),arcades=1.,l=(1.6,1.9),grid=False)
hilera('Calle Mayor • sur',14,[(15.8,20.),(14.6,14.),(13.4,8.),(12.4,4.)],floors=(2,2,3),arcades=1.,l=(1.4,1.6),grid=False)


def manzana(name, seed, u0, u1, v0, v1, trees=6, sides='sone', **options):
    """Houses round a planted yard. The fronts look out on the streets: s towards the viewer, then right, far and left."""
    ways = dict(s=((u0,v0),(u1,v0)),o=((u1,v0),(u1,v1)),n=((u1,v1),(u0,v1)),e=((u0,v1),(u0,v0)))
    for i,side in enumerate(sides):
        hilera(f'{name} • {side}',seed+i,ways[side],**options)
    k = 2.7*grande(lugar((u0+u1)/2,v0)[1])
    if trees:
        huertos.append((u0+(k if 'e' in sides else .3),u1-(k if 'o' in sides else .3),v0+(k if 's' in sides else .3),v1-(k if 'n' in sides else .3),trees))


p = city_parts()
for (x,d),(u,v) in zip(mayor,mayor[1:]):
    p.face([(x-.62,d,.012),(x+.62,d,.012),(u+.62,v,.012),(u-.62,v,.012)],'Losa clara')
p.face([(*lugar(u,v),.012) for u,v in ((ancho,1.4),(6.,1.5),(6.,2.7),(ancho,2.6))],'Losa clara')
p.draw('Open forum • Calle Mayor',0,0,0)
p = city_parts()
for ring in (((16.4,-2.4),(25.,.2),(25.,.9),(17.6,4.),(15.9,3.)), ((17.6,5.8),(24.6,2.6),(24.6,8.8),(17.5,9.4))):
    p.face([(x,d,.03) for x,d in ring],'Césped')
p.draw('Field • ronda',0,0,0)

# The streets north of the square: Libreros runs across, a lane leads up to the college.
huertos = []         # yards: u0, u1, v0, v1 and the number of trees
calle([(-46.,-17.8),(24.,-17.8)],.72)
calle([(-15.2,-56.),(-15.2,-4.6)],.5)
calle([(-46.,-33.6),(22.,-33.6)],.52)
calle([(.6,-56.),(.6,-18.4)],.5)
calle([(6.4,-17.),(6.4,1.4)],.5)
calle([(-22.4,-5.),(-22.4,17.)],.45)
calle([(-46.,16.6),(-12.6,16.6)],.45)
p = city_parts()
q = marco(p,-18.6,-16.7,0.,1.08)
convento(q,3.5,2.,6.4,'Ladrillo viejo',nests=2)
plots.reserve(*lugar(-18.6,-13.2),3.9,7.2,giro,fixed=True)
claustro(p,-24.6,-12.6,7.4,7.6,h=1.7,floors=2,wall='Ladrillo claro',piedra='Caliza',roof='Teja vieja')
p.draw('Colegio de Caracciolos',0,0,0)
p = city_parts()
q = marco(p,-11.4,-28.4,0.,1.22)
convento(q,3.2,1.8,5.6,'Mampostería',cap='Teja nueva',tower=False)
plots.reserve(*lugar(-11.4,-25.),4.,7.2,giro,fixed=True)
claustro(p,-4.9,-24.4,6.4,6.,k=1.2,h=1.55,floors=2,wall='Revoco blanco',piedra='Ladrillo claro',roof='Teja')
p.draw('Convento de la Imagen',0,0,0)
for name,seed,*block in (
        ('San Diego',21,-14.7,-5.5,-17.,-5.,6), ('Caracciolos',26,-29.4,-15.7,-17.,-5.,3), ('Libreros',31,-14.7,.1,-33.,-18.6,5),
        ('Trinidad',36,-31.,-15.7,-33.,-18.6,9), ('Santiago',41,1.1,17.,-33.,-18.6,9), ('Azucena',46,-14.1,-.5,-50.,-34.4,6),
        ('Tinte',51,-30.,-16.3,-50.,-34.4,6), ('Victoria',56,1.7,15.,-50.,-34.4,5), ('Cerrajeros',61,6.9,17.,-17.,-6.4,6),
        ('San Bernardo',66,-31.6,-22.9,-4.4,16.1,9), ('Colegios',71,-31.6,-12.4,17.1,23.6,0), ('Puerta del Vado',76,-46.,-32.4,-4.4,16.1,8), ('Vado alto',91,-46.,-29.8,-17.,-5.4,5),
        ('Vado',81,-46.,-31.8,-33.,-18.6,6), ('Vado bajo',86,-44.,-31.,-50.,-34.4,5)):
    manzana(name,seed,*block)


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Magistral, palacio y muralla')
town = bd.City('Alcalá',1547,near=18.,far=82.,top=.4225,level=0.,turn=.3,shrink=.42,cell=(7.4,6.2),
               storey=.44,pitch=.33,street=.5,warp=.2,haze=(.03,.32),paint=60.,start=17.)
for x,d,w,l,c,s in plots.plots:
    # The kit keeps clear of everything that stands beyond its first street.
    if d+hypot(w,l) > 15.:
        town.reserve(x,d,2*w+.1,2*l+.1,atan2(s,c))
p = city_parts()
steps = [(15.2,0.),(16.8,.02)]+[(d,town.base(d)+(.03 if d < 19.6 else -.06)) for d in (18.,18.6,19.4,19.8,20.8,22.,23.4,25.,27.,29.)]
for (a,z),(b,w) in zip(steps,steps[1:]):
    p.face([(-40.,a,z-.02),(40.,a,z-.02),(40.,b,w-.02),(-40.,b,w-.02)],'Losa')
p.draw('Road bed • sur',0,0,0)


def en_llano(parts, x, d, turn, scale=1., **options):
    """Stand a building level with the middle of its front. The ground of the kit falls away behind it."""
    a, b, p, q = (f(v[i] for v in parts.vs)*scale for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c, s = cos(turn), sin(turn)
    low = min(town.ground(x+u*c-v*s,d+u*s+v*c) for u in (a,p) for v in (b,q))
    town.put(parts,x,d,turn,scale=scale,sink=low-town.ground(x,d),**options)


def chapitel(q, w, z, h):
    """A spire of slate from the time of the Habsburgs, with a ball and a cross."""
    rings(q,[[(i*r,j*r,z+t) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,r in ((0.,.56*w),(.06*h,.56*w),(.2*h,.36*w),(.3*h,.27*w))],'Pizarra')
    lathe(q,0,0,[(z+.28*h,.27*w),(z+.36*h,.25*w),(z+.4*h,.28*w),(z+.46*h,.2*w),(z+.92*h,.02)],'Pizarra',8,pi/8)
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        f.block(0,-.43*w,z+.13*h,.2*w,.12*w,.13*h,'Pizarra')
        quad(f,0.,-.495*w,z+.08*h,.12*w,.09*h,'reveal')
    lathe(q,0,0,[(z+.9*h,.02),(z+.92*h,.06*w),(z+.96*h,.06*w),(z+.98*h,.015)],'Dorado',6)
    q.vertical(0,0,z+.97*h,z+1.16*h,.014,'Hierro',n=4)
    q.block(0,0,z+1.09*h,.07*h,.02,.02,'Hierro')


def magistral():
    """The church of Justus and Pastor: a late Gothic nave seen from the north, and the tall tower at its western end."""
    b = city_parts()
    q = Plot(b)
    q.block(0,1.9,.9,7.2,3.8,3.4,'Caliza')
    hastial(Plot(q,0,1.9,0,pi/2),1.9,6.9,3.1,.46,'Teja','Caliza',.08)
    q.block(0,1.9,2.7,7.,1.9,.9,'Caliza')
    for s in (-1,1):
        pts = [(-3.62,1.9+s*1.95,2.55),(3.62,1.9+s*1.95,2.55),(3.62,1.9+s*.94,2.86),(-3.62,1.9+s*.94,2.86)]
        q.face(pts if s < 0 else pts[::-1],'Teja vieja')
    for i in range(7):
        u = -3.3+1.1*i
        q.block(u,-.12,1.2,.26,.34,2.5,'Caliza clara')
        lathe(q,u,-.12,[(2.42,.1),(2.52,.12),(2.86,.01)],'Caliza clara',5)
        q.block(u,.9,3.,.16,.2,.6,'Caliza clara')
        if i < 6:
            arch(q,u+.55,-.015,.9,.42,1.2,.24,'Caliza clara',8)
            arch(q,u+.55,-.03,.94,.3,1.1,.18,'smoke',8)
            arch(q,u+.55,.94,2.5,.24,.46,.12,'smoke',7)
    for i in range(6):
        # The choir at the eastern end.
        a = pi/2+pi*(i+.5)/6
        q.block(-3.6+1.5*cos(a),1.9+1.6*sin(a),1.1,.9,.8,2.6,'Caliza')
    lathe(q,-3.5,1.9,[(-.5,1.75),(2.4,1.75),(2.46,1.86),(2.95,.2)],'Caliza',14)
    t = Plot(q,3.05,-.35)
    w = 1.9
    t.block(0,0,2.2,w,w,5.6,'Caliza')
    for z in (1.6,3.3,5.):
        cornisa(t,w,w,z,.14,.1,'Caliza clara')
    for k,f,span,y in lados(t,w,w,True):
        for u in (-.84,.84):
            quad(f,u,y-.012,-.5,.2,5.5,'Caliza clara')
        for z in (.6,2.1,3.9):
            quad(f,0.,y-.02,z,.2,.42,'reveal')
    campanas(t,1.8,5.15,6.5,'Caliza clara')
    cornisa(t,1.8,1.8,6.5,.2,.14,'Caliza clara')
    for a in (-1,1):
        for c in (-1,1):
            lathe(t,a*.88,c*.88,[(6.7,.1),(6.82,.1),(6.86,.05),(6.94,.09),(7.04,.09),(7.1,.02)],'Caliza clara',6)
    chapitel(t,1.7,6.7,2.6)
    nido(t,-.86,-.86,7.06,1.2,2)
    nido(t,.86,-.86,7.06,1.1,1)
    nido(q,-1.1,-.12,2.78,1.1,1)
    nido(q,1.1,-.12,2.78,1.1,1)
    return b


def bernardas():
    """The oval church of the Bernardine nuns, of brick, under the widest dome of its kind."""
    b = city_parts()
    q = Plot(b)
    q.block(0,1.9,.7,4.4,3.8,2.4,'Ladrillo')
    for k,f,span,y in lados(Plot(q,0,1.9),4.4,3.8,True):
        for u in (-1.6,-.6,.6,1.6):
            quad(f,u,y-.012,-.4,.16,2.3,'Caliza')
        for u in (-1.1,0.,1.1):
            vano(f,u,y,1.,.26,.44,'Caliza',1)
        f.block(0,y-.03,1.86,span+.1,.12,.1,'Caliza')
    tejado(Plot(q,0,1.9),4.4,3.8,1.9,.4,'Teja')
    lathe(q,0,1.9,[(1.8,1.35),(2.75,1.35),(2.75,1.44),(2.84,1.44)],'Ladrillo claro',20,stretch=.8)
    lathe(q,0,1.9,[(2.84,1.42),(3.1,1.36),(3.45,1.1),(3.72,.72),(3.84,.34)],'Pizarra',20,stretch=.8)
    lathe(q,0,1.9,[(3.8,.3),(4.2,.3),(4.2,.36),(4.26,.36),(4.5,.1),(4.62,.02)],'Pizarra',8)
    cruz(q,0.,1.9,4.6,.5)
    for i in range(10):
        a = 2*pi*i/10
        quad(Plot(q,1.36*cos(a),1.9+1.09*sin(a),0.,a+pi/2),0.,-.02,2.1,.2,.42,'smoke')
    nido(q,2.,.1,1.95,1.1,1)
    return b


def malaga():
    """The college of Málaga with its two towers of slate."""
    b = city_parts()
    q = Plot(b)
    q.block(0,1.7,.55,4.8,3.4,2.1,'Ladrillo')
    for k,f,span,y in lados(Plot(q,0,1.7),4.8,3.4,True):
        n = 6 if k%2 == 0 else 4
        for i in range(n):
            for z,h in ((.3,.4),(.98,.36)):
                vano(f,((i+.5)/n-.5)*span*.92,y,z,.2,h,'Caliza',1)
        f.block(0,y-.03,1.56,span+.1,.1,.1,'Caliza')
    tejado(Plot(q,0,1.7),4.8,3.4,1.6,.5,'Teja vieja')
    for s in (-1,1):
        t = Plot(q,s*1.95,.45)
        t.block(0,0,1.,.95,.95,3.2,'Ladrillo claro')
        for z in (1.62,2.55):
            cornisa(t,.95,.95,z,.09,.06,'Caliza')
        for k,f,span,y in lados(t,.95,.95,True):
            for u in (-.2,.2):
                vano(f,u,y,1.84,.16,.4,'Caliza',1,'smoke')
        chapitel(t,.92,2.64,1.5)
    nido(q,.3,1.7,2.08,1.1,2)
    return b


def palacio():
    """The archbishop's palace: a long front with paired windows, and the tower of Tenorio at its corner."""
    b = city_parts()
    q = Plot(b)
    w, l = 6.6, 2.2
    q.block(0,l/2,.75,w,l,2.5,'Caliza')
    for k,f,span,y in lados(Plot(q,0,l/2),w,l,True):
        n = 8 if k%2 == 0 else 3
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.95
            vano(f,u,y,.2,.24,.44,'Caliza clara',1)
            f.block(u,y-.015,1.24,.42,.04,.66,'Caliza clara')
            for s in (-1,1):
                arch(f,u+s*.085,y-.045,1.,.14,.42,.07,'smoke',6)
            polygon(f,[(u-.22,1.57),(u+.22,1.57),(u,1.72)],y-.04,.04,'Caliza clara')
        f.block(0,y-.02,.82,span+.06,.08,.07,'Caliza clara')
        f.block(0,y-.03,1.96,span+.12,.12,.1,'Caliza clara')
    tejado(Plot(q,0,l/2),w,l,2.02,.42,'Teja')
    for s,d in ((-1,3.6),(1,3.6)):
        q.block(s*2.7,d,.6,1.3,3.,2.2,'Ladrillo claro')
        tejado(Plot(q,s*2.7,d),1.3,3.,1.7,.28,'Teja vieja')
    t = Plot(q,-3.75,.75)
    t.block(0,0,1.55,1.7,1.7,4.1,'Mampostería')
    for k,f,span,y in lados(t,1.7,1.7,True):
        aparejo(f,span,y,-.4,3.5,'Ladrillo',2,.42)
        for u in (-.32,.32):
            arch(f,u,y-.016,2.5,.34,.66,.17,'Ladrillo claro',8)
            arch(f,u,y-.03,2.54,.22,.56,.11,'reveal',8)
        for i in range(1,4) if k%2 else range(5):
            f.block((i-2)*.37,y+.08,3.76,.22,.16,.26,'Ladrillo')
        f.block(0,y,3.58,span+.1,.12,.1,'Caliza')
    tejado(t,1.36,1.36,3.6,.5,'Teja','cuatro',.02)
    nido(t,-.7,-.7,3.9,1.15,2)
    nido(q,3.1,.3,2.12,1.1,1)
    return b


def muralla(p, points, h=1.25, t=.42, tower=1.9, every=3.4):
    """The city wall: rubble between courses of brick, with square towers."""
    for i,((x,d),(u,v)) in enumerate(zip(points,points[1:])):
        L, a = hypot(u-x,v-d), atan2(v-d,u-x)
        q = Plot(p,(x+u)/2,(d+v)/2,0.,a)
        q.block(0,0,h/2-.3,L,t,h+.6,'Mampostería')
        for k,f,span,y in lados(q,L,t):
            aparejo(f,span,y,-.1,h,'Ladrillo',max(2,round(span/1.3)),.36)
        n = round(L/.36)
        for j in range(n):
            q.block(((j+.5)/n-.5)*L,-.12,h+.11,.2,.18,.22,'Mampostería')
            q.block(((j+.5)/n-.5)*L,-.12,h+.24,.22,.2,.05,'Ladrillo claro')
        m = max(1,round(L/every))
        for j in range(m+(1 if i == len(points)-2 else 0)):
            g = Plot(q,(j/m-.5)*L,-.16)
            g.block(0,0,tower/2-.3,1.,.95,tower+.6,'Mampostería')
            for k,f,span,y in lados(g,1.,.95):
                aparejo(f,span,y,-.1,tower,'Ladrillo',2,.36)
                quad(f,0.,y-.016,.58*tower,.09,.3,'reveal')
                for c in (0,) if k%2 else (-1,0,1):
                    f.block(c*.36,y+.08,tower+.12,.2,.16,.24,'Mampostería')
                    f.block(c*.36,y+.08,tower+.26,.22,.18,.05,'Ladrillo claro')


def sitio(u, top):
    return town.spot(u,top)


def iglesia(h, **options):
    b = city_parts()
    convento(Plot(b),h,all=True,**options)
    return b


recinto = [(17.1,4.9),(20.6,3.2),(25.4,1.2)], [(16.7,8.6),(17.1,4.9)]
p = city_parts()
for points in recinto:
    muralla(p,points)
    for (x,d),(u,v) in zip(points,points[1:]):
        plots.reserve((x+u)/2,(d+v)/2,hypot(u-x,v-d),1.2,atan2(v-d,u-x),fixed=True)
p.draw('Muralla',0,0,0)
bd.put(palacio(),'Palacio Arzobispal',20.9,11.6,0.,-.08,haze=.02,flood=.4,scale=.88)
plots.reserve(20.8,13.,7.4,6.,-.08,fixed=True)
town.reserve(20.8,13.6,7.6,6.4,-.08)
for x,d in mayor+[(16.,25.),(16.8,30.)]:
    town.reserve(x,d,1.9,6.,-.2)
en_llano(magistral(),*sitio(14.4,.4555),.12,.98,name='Magistral',haze=.05,flood=.5)
en_llano(bernardas(),*sitio(19.8,.471),.1,.9,name='Bernardas',haze=.04,flood=.35)
en_llano(malaga(),*sitio(-3.6,.463),.26,.86,name='Colegio de Málaga',haze=.07,flood=.4)
for name,u,top,turn,k,options in (
        ('Santa Úrsula',-9.6,.4555,.34,.95,dict(h=3.1,nests=2)), ('Carmelitas',-16.4,.4665,.5,1.,dict(h=2.8,wall='Mampostería',tower=False)),
        ('Trinitarios',7.4,.4555,-.12,.92,dict(h=3.4,wall='Ladrillo claro',cap='Teja nueva')), ('Agustinas',-13.2,.4445,-.3,.9,dict(h=3.,wall='Revoco ocre',w=1.5)),
        ('Dominicos',11.2,.4425,.2,.86,dict(h=2.9,wall='Ladrillo viejo',tower=False,cap='Pizarra')),
        ('Colegio del Rey',1.,.4445,-.3,.86,dict(h=2.7,wall='Mampostería',l=4.4)), ('San Basilio',-20.2,.451,.2,.9,dict(h=3.2,wall='Ladrillo claro',tower=False)),
        ('Santa Clara',-6.4,.4365,.4,.8,dict(h=3.,wall='Revoco blanco',cap='Teja vieja'))):
    x, d = sitio(u,top)
    en_llano(iglesia(**options),x,d,turn,k,name=name,haze=town.air(d)*.85,flood=.25)

group('14  •  Ciudad')
town.avenue([(-30.,48.),(-12.,53.),(4.,50.),(18.,54.),(34.,50.)],1.3,lamps=False)
town.avenue([(3.,24.),(1.,50.),(-3.,80.)],1.1,lamps=False)


def barrio(x, d):
    """The old town, then the brick blocks of Nueva Alcalá, and low houses where the meadows begin."""
    r = town.rng.random()
    if d < 42:
        return 'old' if r < .5 else 'quarter' if r < .92 else 'park'
    if d < 62:
        return 'quarter' if r < .46 else 'estate' if r < .74 else 'park' if r < .86 else 'villas'
    return 'villas' if r < .66 else 'park' if r < .76 else 'field'


town.fill(barrio,walls=('f0dcb6','e4c18c','d8a07e','dccbb0','c4815c','f0e6d4','bd7554','cc9068'),
          roofs=('b46f48','9c6245','c08558','845540'),roof=('hip','gable','hip','flat'),old=('gable','hip','gabled'),rise=.19,
          crops=('8f9d55','a7a860','7f9450','b9ab66'),lamps=0,glow=1.2,lit=.34,cypress=.12,pines=.2,slabs=(4,5,6,7),apron=.5)


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Henares y Cerros')
bd.air(day='a3b6cf',evening='b592ae')
vega = bd.plain('Vega del Henares',44,near=82.,far=124.,level=town.base(82.),top=.4058,haze=(.12,.24),paint=60.,fill=False)
rio = [(-60.,95.),(-38.,100.),(-27.,95.5),(-15.,100.5),(-4.,95.5),(7.,100.5),(18.,95.5),(31.,101.),(60.,96.)]
vega.river(rio,10.,trees=False)
vega.fill(kinds=lambda x,d: 'copse' if d > 108. and vega.rng.random() < .5 else 'field',paving='9a9660',lamps=0,leafy=.6,
          crops=('c9b46a','a9a85a','8a9a54','d8c07a','8f9d55','a7a860'))


def chopera(groups):
    """Poplars in loose groups along the Henares. Few stand on the near bank, so that the water shows."""
    r, b = Random(46), city_parts()
    for n,o,count in groups:
        for i in range(n):
            u, high = -42.+84.*(i+r.uniform(.1,.9))/n, r.uniform(.8,1.5)
            for _ in range(r.randint(*count)):
                x = u+r.gauss(0,1.)
                d = linea(rio,x)+o+abs(r.gauss(0,1.6))*(1 if o > 0 else -1)
                z, h, w = vega.ground(x,d), high*r.uniform(.6,1.25), r.uniform(.07,.13)
                b.vertical(x,d,z-.1,z+.2*h,.03*h,'Bark',n=4)
                lathe(b,x,d,[(z+.08*h,.4*w*h),(z+.26*h,w*h),(z+.5*h,.95*w*h),(z+.78*h,.6*w*h),(z+h,.1*w*h)],
                      r.choice(('5f7340','778846','546838','8d9450','a39a52','4d6339')),6,r.random())
    return b


bd.put(chopera(((22,5.6,(3,9)),(14,8.5,(4,8)),(7,-5.4,(1,4)))),'Chopos del Henares',0,0,0,haze=.24,paint=True)


# Beds of clay, sand and gypsum, from the river up. They run through all the hills at one height.
capas = ((0.,'a08254'),(.1,'ae744c'),(.2,'a25f42'),(.27,'a55f42'),(.3,'c99a74'),(.33,'ab6446'),(.45,'b8714c'),(.52,'ac6646'),(.56,'d3b08a'),
         (.59,'bb7a52'),(.7,'c4875a'),(.77,'b27050'),(.82,'d8bb93'),(.86,'c4925f'),(.94,'bb9560'),(1.,'a99a68'))


def cerros(name, d, foot, perfil, *, haze, seed, spread, tall, pinos=.3, sky=.06):
    """Badlands: a level plateau whose rim is cut into spurs and gullies, with pines at the foot. perfil and tall are in frame metres."""
    nu, nw, tone = 860, 50, lambda h: np.array(color(h)[:3])
    us, ws = np.linspace(-31.,31.,nu+1), spread*np.linspace(0,1,nw+1)
    U, W = np.meshgrid(us,ws,indexing='ij')
    fall = W/spread
    drift = .5*bd._fractal(U*.45,W*.7,seed,3)
    spur = lambda f, s: np.clip(1-1.9*np.abs(bd._noise((U+drift)*f,W*.16*f+s,seed+s)),0,1)
    big, small, rill = spur(.8,1), spur(2.3,2), spur(6.1,3)
    top = np.interp(us,*np.array(perfil).T)
    top = top+.035*tall*bd._fractal(us*1.3,us*0,seed+9,3)
    reach = .34+.5*big+.16*small
    t = np.clip((fall-.05*big*small)/reach,0,1)
    relief = top[:,None]*(1-t)**(1.25+.5*small)
    relief = relief-.16*tall*(1-rill)*np.sin(pi*t)*(1-.5*t)+.05*tall*bd._fractal(U*2.1,W*2.1,seed+13,3)*np.minimum(1,4*t)
    relief = np.maximum(relief,.1*tall*(1-fall)*(1+.6*bd._fractal(U*.9,W*.9,seed+15,3)))
    wood = bd._fractal(U*1.2,W*1.8,seed+23,4)
    share = np.clip((pinos*tall-relief)/(.1*tall)+1.5*wood-.2*small,0,1)
    relief = relief+.055*share*(.5+.8*bd._noise(U*7.3,W*8.1,seed+31)+.6*bd._noise(U*15.1,W*17.,seed+33))
    step_u, step_w = us[1]-us[0], spread/nw
    gu, gw = np.gradient(relief,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    sun = []
    for phase in ('evening','dawn','day'):
        x, w, z = s = bd._suns()[phase]
        sun.append(np.clip((-gu*x-gw*w+z)/norm,0,1)*bd._shadow(relief,step_u,step_w,s))
    hollow = bd._blur(relief,4)-relief
    openness = np.clip(1-hollow/(.05*tall+.05)*.6,.4,1.35)*(.72+.28/norm)
    level = np.clip(relief/tall+.03*bd._fractal(U*.5,W*.5,seed+41,3),0,1)
    beds = np.stack([np.interp(level,[a for a,_ in capas],[tone(b)[c] for _,b in capas]) for c in range(3)],-1)
    beds = beds*(1+.22*bd._fractal(U*3.1,level*26.,seed+43,3))[...,None]
    pine = np.where((bd._noise(U*2.,W*3.,seed+45) > 0)[...,None],tone('4d5f3a'),tone('6f7544'))
    tint = beds*(1-share[...,None])+pine*share[...,None]
    points = np.empty((nu+1,nw+2,3))
    lens = bd.Lens()
    for j in range(nw+1):
        dj = d-ws[j]/lens.scale(d)*.9
        v = (.5-foot)*lens.rise+relief[:,j]-(.3+.2*tall)*max(0.,ws[j]/spread-.93)/.07
        a = dj-lens.d
        b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j] = np.stack((lens.x+us*(a*lens.c-b*lens.s)/focus,us*0+dj,lens.z+b),-1)
    points[:,-1] = points[:,-2]-np.array((0.,0.,bd.SKIRT/lens.scale(d)))
    pad = lambda q: np.concatenate((q,q[:,-1:]),1)
    n = nw+2
    i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    world = np.stack((bd.C*points[...,0]+bd.S*points[...,1],-bd.S*points[...,0]+bd.C*points[...,1],points[...,2]),-1)
    ob = mesh('Valley • '+name,world.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),bd._painted(name,haze,sky,(9.,.17),'b97a55'),True)
    for label,kind,slot,data in (('Sunlight','FLOAT_COLOR','color',np.concatenate((pad(np.stack(sun,-1)),np.ones((nu+1,n,1))),-1)),
                                 ('Tint','FLOAT_COLOR','color',np.concatenate((pad(tint),np.ones((nu+1,n,1))),-1)),
                                 ('Openness','FLOAT','value',pad(openness)),
                                 ('Mist','FLOAT','value',pad(np.clip(haze+.09*(1-np.clip(relief/(.5*tall),0,1)),0,.97)))):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = False


bd.mountains('Alcarria',[(-40,2.5),(-20,2.56),(-9,2.42),(-2,2.5),(7,2.34),(12,2.46),(24,2.54),(40,2.5)],d=208.,foot=.4056,haze=.5,sky=.1,rugged=.34,
             rock=('c9a184','a57f69'),cover=('6d6f50','7d7a55'),treeline=.4,canopy=.03,seed=2,detail=.62)
cerros('Ecce Homo',184.,.4061,[(-40,2.2),(-21.6,2.25),(-20.6,2.4),(-19.9,3.1),(-16.2,3.16),(-15.4,2.65),(-14.7,2.6),(-14.,2.86),(-12.4,2.84),(-11.6,2.),(-9.2,1.9),(-8.2,1.5),(-6.6,1.45),
       (-5.8,1.86),(-2.9,1.9),(-2.,1.4),(-.2,1.3),(.8,1.8),(4.2,1.84),(5.,1.4),(7.,1.3),(7.9,1.95),(11.8,2.),(12.8,1.5),(14.4,1.45),(15.6,2.2),(22.,2.25),(23.,2.),(40.,2.1)],
       haze=.25,seed=3,spread=4.4,tall=3.1)
cerros('Cerros de la Veracruz',160.,.4066,[(-40,1.5),(-22.4,1.45),(-21.4,.7),(-17.4,.5),(-16.2,1.15),(-12.9,1.2),(-12.,.6),(-9.4,.45),(-8.4,1.),(-6.2,1.02),(-5.4,.5),(-1.8,.36),(-.9,.86),(.9,.88),
       (1.8,.36),(5.6,.34),(6.6,1.02),(9.2,1.06),(10.1,.5),(13.6,.4),(14.6,.9),(16.4,.86),(17.4,.5),(19.,.6),(20.2,1.4),(40.,1.4)],
       haze=.13,seed=5,spread=3.1,tall=2.1,pinos=.3)


# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Árboles y setos')
crowns = Batch([foliage('Hoja '+h,h) for h in
                ('2f4a2c','42622f','5b7f38','7b9c44','9db252','24382b','33502f','436238','4b6b41','86a35a','2b4230','3d5a3c','54744a','6f8a50')])
twigs, bosque = city_parts(), Random(45)
platano, oscuro, olmo, pinocha = (0,1,2,3,4), (5,6,7,6), (0,8,2,9), (10,11,12,13)


def ramillete(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosque.uniform(-.4,.4), bosque.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosque.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosque.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bosque.uniform(.35,1.05))
            e = q+(out*.3+side*bosque.choice((-.42,.42))+up*bosque.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosque.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosque.choice(shade[1:] if u > -.1 else shade[:2]))


def arbol(x, d, h, spread=1., shade=platano, sprigs=20, n=10, leaf=.8, z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosque.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*bosque.uniform(.16,.2)*(18/sprigs)**.36
        ramillete(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def pino(x, d, h, z=0.):
    """An umbrella pine: a bare stem below a flat crown."""
    span = TreeSpan(x,d,z,crowns,twigs)
    top = x+.05*h*bosque.uniform(-1,1), d, z+.62*h
    twigs.tube((x,d,z-.1),top,.026*h,'Bark',.018*h,5)
    for j in range(18):
        a, w = 2.4*j, .33*h*sqrt((j+.5)/18)
        c = top[0]+w*cos(a), top[1]+w*sin(a), z+h*(.86-.5*(w/h)**1.4)
        if j%2 == 0:
            twigs.tube(top,c,.01*h,'Bark',.004*h,3)
        ramillete(xyz(*c),.15*h,.1*h,pinocha,11,.8)
    span.finish()


def cipres(x, d, h, z=0., n=24):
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
        ramillete(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.88*t)),h*.05*(1.2-.7*t),h*.1,oscuro,7)
    span.finish()


def raccolta():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush('Crown clusters')
    if leaves:
        leaves['breeze'] = .3


r = Random(1615)
verdes = []       # x, d, height, kind
for s in (-1,1):
    for v in (-13.6,-11.4,-9.3,-7.1,-4.6,-2.2,4.7,6.6,12.9):
        if s < 0 or not 4. < v < 7.:       # nothing dark behind Cervantes
            verdes.append((*lugar(s*1.5,v),r.uniform(1.45,1.8),'plátano'))
for u,v,h,kind in ((-20.,3.5,1.9,'plátano'),(-19.7,-.7,2.,'plátano'),(-16.,3.5,1.8,'plátano'),(-15.9,-.5,1.9,'plátano'),
                   (-12.8,3.4,1.5,'ciprés'),(-7.9,3.4,1.5,'ciprés'),(-12.4,.4,.9,'olmo'),(-8.3,.4,.9,'olmo'),
                   (-4.1,20.8,2.1,'ciprés'),(-3.5,21.2,2.3,'ciprés'),(-.8,18.3,1.7,'ciprés'),(-4.2,18.1,1.5,'olmo'),
                   (5.,18.2,1.6,'plátano'),(5.6,16.,1.5,'olmo')):
    verdes.append((*lugar(u,v),h,kind))
for x,d,h,kind in ((15.35,30.2,1.3,'plátano'),(16.1,32.4,1.25,'olmo'),(17.3,32.2,1.3,'plátano'),(17.2,29.9,1.2,'olmo')):     # before the Magistral
    verdes.append((x,d,h,kind))
for x,d,h,kind in ((18.7,5.9,1.8,'plátano'),(20.6,5.2,2.,'pino'),(17.9,8.,1.7,'ciprés'),(19.6,7.8,1.8,'plátano'),(22.2,6.6,2.1,'pino'),(21.4,8.6,1.6,'olmo'),
                   (19.4,1.3,1.6,'plátano'),(21.4,.3,1.7,'plátano'),(16.7,2.5,1.4,'olmo'),(16.75,.7,1.5,'olmo'),(16.9,-1.2,1.4,'olmo'),(18.2,2.9,1.5,'plátano'),(23.2,-.9,1.8,'plátano'),(18.6,-.6,1.7,'pino'),
                   (10.6,8.4,1.5,'plátano'),(10.9,11.4,1.6,'olmo'),(10.4,13.6,1.7,'plátano'),(11.6,14.4,1.5,'ciprés')):
    if plots.reserve(x,d,.7,.7):
        verdes.append((x,d,h,kind))


def tendedero(p, a, b, z, k):
    """Washing on a line."""
    p.tube((*a,z),(*b,z),.006*k,'Hierro',n=3)
    for q in (a,b):
        p.vertical(*q,0.,z+.03,.014*k,'Madera',n=4)
    for i in range(7):
        if r.random() < .84:
            u, v = ((a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s) for s in ((i+.16)/7,(i+.86)/7))
            h, m = r.uniform(.15,.27)*k, r.choice(('Lona','Lona','a9c4d6','e8c9c0','Lona roja','c9d6c4'))
            for pts in ([(*u,z-h),(*v,z-h),(*v,z),(*u,z)],[(*v,z-h),(*u,z-h),(*u,z),(*v,z)]):
                p.face(pts,m)


bancales = []       # rows of vegetables


def huerto(u0, u1, v0, v1, n, h=(1.4,2.)):
    """A yard inside a block: trees, beds of vegetables, a well, washing and garden walls."""
    p = city_parts()
    suelo(p,u0,u1,v0,v1,.02,'Huerta',3)
    p.draw('Field • patios',0,0,0)
    p = city_parts()
    k = grande(lugar((u0+u1)/2,(v0+v1)/2)[1])
    for c in range(2,int((u1-u0)/3.4)+1):
        u = u0+(c-1)*(u1-u0)/int((u1-u0)/3.4)
        if plots.reserve(*lugar(u,(v0+v1)/2),.2*k,v1-v0-.4,giro):
            q = marco(p,u,(v0+v1)/2,pi/2)
            q.block(0,0,.18*k,v1-v0,.1*k,.36*k,'Mampostería')
            q.block(0,0,.38*k,v1-v0+.04,.16*k,.05*k,'Teja vieja')
    for i in range(max(2,n//2)):
        for _ in range(10):
            u, v = r.uniform(u0+.8,u1-.8), r.uniform(v0+.5,v1-.5)
            x, d = lugar(u,v)
            if abs(x) < lens.reach(d) and d > -50. and plots.reserve(x,d,1.6*k,1.*k,giro):
                q = marco(p,u,v,0.,k,.02)
                if i%4 == 1:
                    tendedero(p,q.point(-.7,0)[:2],q.point(.7,0)[:2],.62*k,k)
                elif i%4 == 3:
                    lathe(q,0,0,[(0.,.24),(.3,.24),(.3,.28),(.35,.28)],'Caliza',10)
                    for s in (-1,1):
                        q.vertical(s*.22,0,.3,.72,.016,'Hierro',n=4)
                    q.tube((-.22,0,.72),(.22,0,.72),.016,'Hierro',n=4)
                else:
                    q.block(0,0,.01,1.5,.84,.05,'timber')
                    bancales.extend((q,(j-1.5)*.2,(i+j)%3) for j in range(4))
                break
    p.draw('Tapias y tendederos',0,0,0)
    for i in range(n):
        for _ in range(14):
            x, d = lugar(r.uniform(u0,u1),r.uniform(v0,v1))
            if abs(x) < lens.reach(d)+1. and d > -51. and plots.reserve(x,d,.9*k,.9*k):
                verdes.append((x,d,k*r.uniform(*h),r.choice(('plátano','olmo','plátano','ciprés','plátano','pino','olmo'))))
                break


for block in huertos:
    huerto(*block)
# Trees along the streets in front of the square.
for i in range(17):
    for v,s in ((-18.24,.5),(-33.95,.4)):
        x, d = lugar(-31.+3.3*i,v)
        if abs(x) < lens.reach(d) and d > -46. and abs(-31.+3.3*i+15.2) > 1.2 and abs(-31.+3.3*i-.6) > 1.2:
            verdes.append((x,d,1.25*grande(d),'olmo'))
verdes.sort(key=lambda q: q[1])
for i,(x,d,h,kind) in enumerate(verdes):
    z = town.base(d) if d > 18. else 0.
    if kind == 'ciprés':
        cipres(x,d,h*1.2,z)
    elif kind == 'pino':
        pino(x,d,h*1.15,z)
    else:
        arbol(x,d,h,r.uniform(.94,1.12),platano if kind == 'plátano' else olmo,*((24,12,.74) if d < -14. else (20,10,.8)),z)
    if i%24 == 23:
        raccolta()
raccolta()

p = city_parts()
for x,d,z,a in ((-5.2,11.,8.2,.5),(-2.6,14.,9.4,.8),(5.6,13.,9.2,2.6),(8.4,9.,7.9,2.2),(-11.6,8.,8.8,.2)):
    cigueña(p,x,d,z,a,1.45,.09)
p.draw('Cigüeñas en vuelo',0,0,0)

# Box hedges round the beds, and roses inside them.
setos = Batch([foliage('Boj '+h,h) for h in ('35562b','4b7034','62883e')])
flores = Batch([foliage('Rosal '+h,h) for h in ('3f6a35','5a8544','c8402f','e0604a','f0d9cf','e7a33c')])


def seto(a, b, h=.16, w=.09):
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.085))
    for i in range(n):
        t = (i+.5)/n
        c = xyz(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,.08)
        for j in range(5):
            q = 2.4*(j+5*i)
            o, s = xyz(cos(q),sin(q),0)*w, xyz(-sin(q),cos(q),0)*.055
            e = c+up*h*(.25+.17*j)
            setos.face([e-s+o*.3,e+o*1.1-up*.02,e+s+o*.3,e+up*.05],j%3)


def rosal(u0, u1, v0, v1, count):
    for i in range(count):
        c = xyz(*lugar(r.uniform(u0,u1),r.uniform(v0,v1)),.09)
        for j in range(5):
            q = 2.4*j+i
            o, s = xyz(cos(q),sin(q),0)*.06, xyz(-sin(q),cos(q),0)*.03
            flores.face([c,c+o-s+up*.05,c+o*1.4+up*.04,c+o+s+up*.05],j%2)
        t = c+up*.09
        s, o = xyz(.035,0,0), xyz(0,.035,0)
        flores.face([t-s,t-o,t+s,t+o],2+(i//9)%4)


for v0,v1,s in arriates:
    a, b = sorted((s*.64,s*1.8))
    ring = [lugar(a,v0+.06),lugar(b,v0+.06),lugar(b,v1-.06),lugar(a,v1-.06)]
    for e,f in zip(ring,ring[1:]+ring[:1]):
        seto(e,f)
    rosal(min(s*.76,s*1.1),max(s*.76,s*1.1),v0+.25,v1-.25,round(16*(v1-v0)))
for u0,u1,v0,v1 in jardines[:2]:
    ring = [lugar(u0,v0),lugar(u1,v0),lugar(u1,v1),lugar(u0,v1)]
    for e,f in zip(ring,ring[1:]+ring[:1]):
        seto(e,f)
    m = (u0+u1)/2, (v0+v1)/2
    for i in range(16):
        a, b = 2*pi*i/16, 2*pi*(i+1)/16
        seto(lugar(m[0]+.7*cos(a),m[1]+.9*sin(a)),lugar(m[0]+.7*cos(b),m[1]+.9*sin(b)),.12)
    rosal(m[0]-.45,m[0]+.45,m[1]-.6,m[1]+.6,46)
for i in range(24):
    a, b = 2*pi*i/24, 2*pi*(i+1)/24
    seto(lugar(paseos[0]+.52*cos(a),paseos[1]+.52*sin(a)),lugar(paseos[0]+.52*cos(b),paseos[1]+.52*sin(b)),.1,.07)
rosal(paseos[0]-.3,paseos[0]+.3,paseos[1]-.3,paseos[1]+.3,26)
for q,v,kind in bancales:
    for i in range(12):
        c = xyz(*q.point(-.66+1.32*(i+.5)/12,v,.03))
        for j in range(5):
            t = 2.4*j+i
            o, e = xyz(cos(t),sin(t),0)*.075*q.k, xyz(-sin(t),cos(t),0)*.034*q.k
            setos.face([c,c+o*.6-e+up*.06*q.k,c+o*1.2+up*.08*q.k,c+o*.6+e+up*.06*q.k],(kind+j)%3)
setos.flush('Clipped hedges')
for f,u,y,z,w in macetas:
    a, b = xyz(*f.point(u-w/2,y,z)), xyz(*f.point(u+w/2,y,z))
    for j in range(14):
        c = a.lerp(b,(j+.5)/14)+up*.03*bosque.uniform(-1.,1.4)
        q = 2.4*j
        o, e = xyz(cos(q),sin(q),0)*.045, up*.05
        s = xyz(-sin(q),cos(q),0)*.02
        flores.face([c,c+o-s+e*.4,c+o*1.5+e*.2,c+o+s+e*.4],j%2)
        if j%2:
            c = c+up*.045+o*.5
            flores.face([c-s,c-o*.4+e*.5,c+s,c+o*.4+e*.3],2+(j//2)%2)
flores.flush('Terrace flowers')


# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Gente y luces')


def sombrilla(p, x, d, r, tela, h=.5, turn=0.):
    """A square parasol with a valance."""
    q = Plot(p,x,d,0.,turn)
    q.vertical(0,0,0.,h+.2,.014,'Madera',n=5)
    ring = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        q.face([(a,b,h),(c,e,h),(0.,0.,h+.2)],tela)
        q.face([(a,b,h-.05),(c,e,h-.05),(c,e,h),(a,b,h)],tela)
        q.face([(c,e,h),(a,b,h),(0.,0.,h+.18)],'Lona')


def mesa(p, x, d, k, turn, tela):
    """A cafe table with two chairs under a parasol."""
    sombrilla(p,x,d,.34*k,tela,.46*k,turn)
    q = Plot(p,x,d,0.,turn,k)
    lathe(q,0,0,[(.17,.12),(.185,.12)],'Granito claro',8)
    for s in (-1,1):
        q.block(s*.2,0,.09,.09,.09,.018,'Madera')
        q.block(s*.24,0,.15,.016,.09,.12,'Madera')


def via(p, a, b, lo, hi, z, m, n=16, dash=False):
    """A strip along a street from a to b in the grid of the square. lo and hi lie across it and grow with the houses."""
    t = atan2(b[1]-a[1],b[0]-a[0])
    def at(s, w):
        u, v = a[0]+(b[0]-a[0])*s, a[1]+(b[1]-a[1])*s
        w *= grande(lugar(u,v)[1])
        return *lugar(u-w*sin(t),v+w*cos(t)), z
    for i in range(0,n,2 if dash else 1):
        p.face([at(i/n,lo),at((i+1)/n,lo),at((i+1)/n,hi),at(i/n,hi)],m)


def coche(p, x, d, turn, k, tone):
    """A small car, nose along u."""
    q = Plot(p,x,d,.02,turn,k)
    for sections,m in ((((0,.235,.09,.05),(0,.25,.098,.1),(-.01,.235,.096,.145)),tone),(((-.02,.17,.09,.143),(-.035,.11,.076,.215)),'cool'),
                       (((-.035,.112,.078,.212),(-.036,.1,.07,.226)),tone)):
        rings(q,[[(c+a*w,b*e,z) for a,b in ((-1,-.75),(-.93,-1),(.93,-1),(1,-.75),(1,.75),(.93,1),(-.93,1),(-1,.75))] for c,w,e,z in sections],m)
    for s in (-1,1):
        for v in (-1,1):
            q.tube((s*.15,v*.075,.04),(s*.15,v*.102,.04),.04,'iron',n=7)


libreros, imagen = ((-44.,-17.8),(22.,-17.8)), ((-40.,-33.6),(20.,-33.6))
callejon, santiago = ((-15.2,-54.),(-15.2,-4.8)), ((.6,-54.),(.6,-18.4))
p = city_parts()
for a,b in (libreros,imagen):
    via(p,a,b,-.4,.4,.0,'Asfalto',30)
for a,b in (callejon,santiago):
    via(p,a,b,-.42,.42,-.004,'Losa',24)
p.draw('Service lane',0,0,0)
p = city_parts()
for a,b in (libreros,imagen):
    via(p,a,b,-.02,.02,.008,'Caliza clara',90,True)
    for s in (-1,1):
        lo, hi = sorted((s*.4,s*.46))
        via(p,a,b,lo,hi,.03,'Granito claro',30)
        lo, hi = sorted((s*.46,s*.66))
        via(p,a,b,lo,hi,.03,'Losa clara',30)
p.draw('Bordillos',0,0,0)
lumi = []


def farola(p, x, d, k=1., watts=0., heads=1, turn=0., z=0.):
    """A cast-iron post with one or two lanterns."""
    q = Plot(p,x,d,z,turn,k)
    q.vertical(0,0,0.,.1,.045,'Hierro',.03,n=7)
    q.vertical(0,0,.1,.86,.018,'Hierro',.013,n=6)
    for s in ((0,) if heads == 1 else (-1,1)):
        if s:
            q.tube((0,0,.78),(s*.17,0,.86),.012,'Hierro',n=4)
        lathe(q,s*.17,0,[(.86,.02),(.89,.05),(.94,.062),(.99,.05),(1.02,.02)],'Globo',8)
    if watts:
        # The light must be larger than the globe around it, or none gets out.
        lumi.append(((x,d,z+.94*k),watts*k*k,.1*k))


gente = Random(1605)
pintura = ('b8473d','e9dcc4','35506e','d9d9d6','6f8f8a','f2efe8','4a4f57','8b9590','f2efe8')
p = city_parts()
for i in range(26):
    a, b = (libreros,imagen)[i%2]
    u, s = gente.uniform(-30.,17.), gente.choice((-1,1))
    x, d = lugar(u,a[1])
    k = grande(d)
    if abs(x) < lens.reach(d) and d > -48. and abs(u+15.2) > 1.6 and abs(u-.6) > 1.6 and plots.reserve(x,d-s*.2*k,.1,.1) is False:
        x, d = lugar(u,a[1]+s*.2*k)
        coche(p,x,d,giro+(pi if s > 0 else 0.),1.1*k,gente.choice(pintura))
for x,d,a,tone in ((15.55,2.3,1.68,'d9d9d6'),(15.7,1.1,1.68,'35506e'),(15.85,-.1,1.68,'b8473d'),(15.3,6.4,1.42,'f2efe8'),(15.5,7.6,1.42,'6f8f8a')):
    coche(p,x,d,a,1.,tone)
p.draw('Coches',0,0,0)
p = city_parts()
telas = ('Lona','Lona','Lona ocre','Lona','Lona verde')
terraza = []
for i,v in enumerate((-15.4,-14.4,-13.4,-10.2,-9.2,-8.2,-5.,-4.,-3.,-.4,.5,5.4,6.4,7.4,14.8,15.8)):
    mesa(p,*lugar(3.12,v),.95,giro,telas[i%5])
    terraza.append((*lugar(2.86,v+.3),0.,2))
for s in (-1,1):
    for v in (-12.4,-8.,-3.2,5.6,13.3):
        q = marco(p,s*.5,v,s*pi/2)
        q.block(0,0,.14,.56,.15,.025,'Madera')
        q.block(0,.08,.23,.56,.025,.12,'Madera')
        for e in (-1,1):
            q.block(e*.22,.02,.07,.03,.14,.14,'Hierro')
p.draw('Terrazas y bancos',0,0,0)

ropa = ('b8473d','e9dcc4','35506e','d9a441','6f8f6a','f2efe8','8d5a78','4a4f57','c77f5b','7fb0c4')
paseo = list(terraza)
for _ in range(74):
    v = gente.uniform(*largo)
    u = gente.choice((gente.uniform(-.35,.35),gente.uniform(-3.4,-2.9),gente.uniform(2.85,3.2),gente.uniform(-2.2,-1.95),gente.uniform(1.95,2.2)))
    if hypot(u,v-estatua) > 1.5 and hypot(u,v-quiosco) > 1.75:
        paseo.append((*lugar(u,v),.03,gente.choice((1,2,2,3))))
for _ in range(20):
    paseo.append((*lugar(gente.uniform(-20.,-6.2),gente.uniform(4.7,6.2)),.0,gente.choice((1,2,2,3))))
for _ in range(12):
    paseo.append((*lugar(gente.uniform(-4.,5.),gente.uniform(17.3,18.)),.0,gente.choice((1,2,2))))
strollers('Gente • plaza',61,paseo,ropa,.27)
folk = []
for _ in range(40):
    d = 4.+16.*gente.random()
    x = linea([(a[1],a[0]) for a in mayor],d)
    folk.append((x+gente.uniform(-.55,.55),d,.0,gente.choice((1,2,2,3))))
for _ in range(54):
    u, v = gente.choice(((gente.uniform(-24.,16.),-17.8+gente.choice((-.62,.62))),(-15.2+gente.choice((-.3,.3)),gente.uniform(-46.,-5.)),
                         (.6+gente.choice((-.3,.3)),gente.uniform(-46.,-19.)),(gente.uniform(-22.,16.),-33.6+gente.choice((-.5,.5)))))
    x, d = lugar(u,v)
    if abs(x) < lens.reach(d) and d > -50.:
        folk.append((x,d,.03,gente.choice((1,2,2))))
for _ in range(14):
    d = gente.uniform(-2.,8.)
    folk.append((linea([(-2.,14.9),(2.,14.5),(8.,14.9)],d)+gente.uniform(-.2,.35),d,.0,gente.choice((1,2,2))))
for _ in range(16):
    d = gente.uniform(23.,31.)
    folk.append((15.7+.14*(d-23.)+gente.uniform(-.5,.5),d,town.base(d)-.03,gente.choice((1,2,2,3))))
strollers('Gente • calles',62,folk,ropa,.31)

p = city_parts()
for s in (-1,1):
    for i,v in enumerate((-14.8,-10.5,-5.6,-.6,3.8,7.8,11.8,15.)):
        farola(p,*lugar(s*2.08,v),1.1,42. if (i+(s > 0))%2 == 0 else 0.,2,giro)
for u,v,w in ((-6.2,4.8,0.),(-14.2,4.8,38.),(-7.2,-1.2,38.),(-14.2,-1.6,38.),(-21.6,4.8,38.),(-1.,17.8,34.),(4.6,17.7,34.)):
    farola(p,*lugar(u,v),1.05,w)
for i,d in enumerate((4.6,7.6,10.8,14.,17.4)):
    farola(p,linea([(a[1],a[0]) for a in mayor],d)+(.55 if i%2 else -.55),d,1.,44.)
for i in range(11):
    u = -26.+4.2*i
    k = grande(lugar(u,-18.)[1])
    farola(p,*lugar(u,-17.8+(.54 if i%2 else -.54)*k),1.15*k,64. if i%2 else 0.)
for u,v0 in ((-15.2,-20.),(.6,-21.)):
    for i in range(6):
        x, d = lugar(u+(.44 if i%2 else -.44)*grande(-20.-5*i),v0-5.2*i)
        farola(p,x,d,1.15*grande(d),70. if i%2 == 0 else 0.)
for i in range(6):
    x, d = lugar(-24.+7.4*i,-33.6)
    farola(p,x,d+.5,1.2*grande(d),70. if i%2 == 0 else 0.)
for x,d,w in ((14.45,.6,40.),(16.05,4.4,40.),(15.2,8.6,34.)):
    farola(p,x,d,1.05,w)
p.draw('Farolas',0,0,0)
for at,watts,size in lumi:
    lamp('Alcalá • farola',xyz(*at),watts,size,'ffc47c')


def ilumina(name, q, spots, tint='ffcf98', size=.4):
    """Floodlights in the frame of a building: from (u, v, w) to (u, v, w) with their power."""
    for a,b,power in spots:
        lamp(name+' • foco',xyz(*q.point(*a)),power,size,tint,xyz(*q.point(*b)))


vacio = city_parts()
ilumina('San Ildefonso',marco(vacio,*colegio),[((-2.,-2.6,.3),(-1.4,0.,2.4),52.),((2.,-2.6,.3),(1.4,0.,2.4),52.),((0.,-2.2,.3),(0.,0.,3.6),44.)])
ilumina('Santa María',marco(vacio,*torre),[((-1.3,-2.,.3),(-.2,-.8,2.4),70.),((-2.6,-1.6,.3),(-.8,0.,3.8),90.),((1.,-2.8,.3),(.1,-.8,4.5),140.),
                                          ((-1.,-2.6,2.),(-.1,-.8,5.8),80.)])
ilumina('Campanario',marco(vacio,*torre),[((0.,0.,5.),(0.,0.,6.2),26.)],'ffbe78',.6)
ilumina('Cervantes',marco(vacio,0.,estatua),[((-.9,-1.6,.2),(0.,0.,1.8),14.),((1.,-1.4,.2),(0.,0.,2.4),14.)],size=.15)
lamp('Quiosco • farol',xyz(*marco(vacio,0.,quiosco,pi/8,1.12).point(0.,0.,1.5)),46.,.14,'ffc885')
for name,u,v,k,w in (('San Ildefonso',-17.2,11.3,1.,110.),('Filósofos',-10.35,12.5,1.,60.),('Caracciolos',-24.6,-12.6,1.,110.),('Imagen',-4.9,-24.4,1.2,110.)):
    lamp('Patio • '+name,xyz(*marco(vacio,u,v,0.,k).point(0.,.4,1.15)),w,.3,'ffc27a')
ilumina('Caracciolos',marco(vacio,-18.6,-16.7,0.,1.08),[((-1.1,-1.2,.2),(-.3,0.,2.),46.),((1.1,-1.2,.2),(.3,0.,2.6),46.)])
ilumina('Imagen',marco(vacio,-11.4,-28.4,0.,1.22),[((-1.1,-1.2,.2),(-.3,0.,1.8),46.),((1.1,-1.2,.2),(.3,0.,2.4),46.)])
for x,d,a,b in ((18.6,2.7,18.9,4.),(21.6,1.4,21.8,2.7)):
    lamp('Muralla • foco',xyz(x,d,.25),30.,.3,'ffcf98',xyz(a,b,.9))
