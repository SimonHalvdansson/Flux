"""Salamanca. From above the town hall across the Plaza Mayor to the new cathedral, the Clerecía and the snow of the Sierra de Béjar.

The camera looks south, 200 degrees, so the evening sun stands on the right. True order from left to right: San Esteban (168), new
cathedral (197), Roman bridge (204), Clerecía (216). Drawn from memory without pictures. The town hall closes the near side and is
seen from behind. The square widens towards the viewer, as it does for someone on that roof: its sides and the horizon share one
vanishing point. The Clerecía stands parallel to the view, so that both towers clear its dome, and the bridge turns its arches to it.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 23.5, 170., 8.9
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, saloon, tricolour
from hillside import TreeSpan, foliage

azar = Random(1218)
solares = Plots()
lente = bd.Lens()

# --- Stone, tile, cloth ----------------------------------------------------------------------------------------------
for name,tone,shade,course in (                     # sandstone from Villamayor, which turns golden in the air
        ('Villamayor','e3b777','c08c4b',.13), ('Villamayor clara','efcf97','d0a866',.13), ('Villamayor dorada','d6a25c','ac7737',.13),
        ('Villamayor rosada','dba878','b57b4d',.13), ('Villamayor vieja','c89d66','976c3d',.12), ('Granito','b8b0a3','8c8478',.13)):
    city_bond(surface(name,tone,.78,texture=(shade,(1.7,1.9,2.3),.014)),course=course)
for name,tone,shade in (
        ('Moldura','f3d7a3','d5ae6e'), ('Talla','ebc588','c1914f'), ('Umbral','8a6538','5f4526'),
        ('Revoco crema','f0ddb6','d3b985'), ('Revoco ocre','e5b96f','c39049'), ('Revoco siena','d79a68','b67747'), ('Revoco hueso','f2e7d1','d5c4a4'),
        ('Revoco rosa','dfb096','bd866a'), ('Ladrillo claro','c98662','a26144'),
        ('Losa','bca88c','a89375'), ('Losa tostada','c8b18e','b29a77'), ('Losa gris','b0a08a','9b8b74'), ('Losa clara','dfcfb0','c7b592'),
        ('Adoquín','9c9083','857a6e'), ('Mármol','eae4d8','cfc6b5'), ('Tierra','c8ad83','ab8f66'), ('Césped','87994f','627537')):
    surface(name,tone,.78,texture=(shade,(2.3,2.5,2.8),.012))
for name,tone,shade in (('Teja','bf6f49','8d4a30'), ('Teja vieja','a9684a','7b4632'), ('Teja clara','cb865c','9d5b3b'), ('Teja parda','93604a','6b4334')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
surface('Persiana','2f6a4b',.6,texture=('1f4b35',(1.,1.,9.),.006))
surface('Persiana parda','7a5434',.6,texture=('573a23',(1.,1.,9.),.006))
surface('Carpintería','efe5cf',.6)
surface('Madera','85593a',.6,texture=('5b3a24',(5.,5.,.7),.01))
surface('Hierro','2a2c2f',.45,.35)
surface('Bronce','7b6a3e',.36,.6,('4c4024',(3.,3.,2.),.01))
surface('Plomo','8e9193',.5,.35,('6d7072',(2.,2.,3.),.008))
surface('Zinc','b9ab93',.7,.05,('94866f',(1.,1.,3.),.01))
surface('Lona','f6d9a6',.8)
surface('Lona cruda','e6c088',.8)
surface('Lona verde','3f7a5c',.8)
surface('Globo','ffe2a8',.3,glow=5.2)
surface('Capa','1c1b21',.85)
surface('Camisa','f7f3ea',.8)
surface('Laúd','c5823d',.35)
surface('Plumas','f8f5ee',.7)
surface('Ramas','8d7452',.9,texture=('5a4630',(9.,9.,9.),.02))
SILLARES = ('Villamayor','Villamayor clara','Villamayor dorada','Villamayor rosada','Villamayor')
REVOCOS = (*SILLARES,'Revoco crema','Revoco ocre','Revoco hueso','Revoco siena','Villamayor vieja','Revoco crema','Revoco rosa','Ladrillo claro')
TEJAS = ('Teja','Teja vieja','Teja clara','Teja parda','Teja','Teja clara')
VIDRIOS = ('cool','cool','smoke','cool','curtain','smoke','honey','cool','cool','amber')
ROPA = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b8433b','f5efe2','7fa3b8','d9b36c')
OSCURO = ('293445','443b3a','4a595f','594236','2c2f38','7a6a55')
PIEL, PELO = ('c1845a','ebad87','dca079','a36643','ebb892'), ('49342a','322a23','6d4a30','2a2320','b98a55','8d8a86')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale
        self.giro = turn+(into.giro if isinstance(into,Plot) else 0.)

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def caras(q, u, v, n, a0=0., lim=-.1):
    """The sides of a regular tower that the viewer can see. The local wall looks towards -v."""
    for k in range(n):
        f = Plot(q,u,v,0.,a0+2*pi*k/n)
        if cos(f.giro) > lim:
            yield f


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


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
            q.face([(b,y+t,g),(a,y+t,e),(a,y+t,z1),(b,y+t,z1)],m)
        q.face([(c-r,y,z1),(c+r,y,z1),(c+r,y+t,z1),(c-r,y+t,z1)],m)


def disco(q, u, y, z, r, t, m, n=10):
    polygon(q,[(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)],y,t,m)


def pinaculo(q, u, v, z, h, r=.07, m='Moldura', n=4):
    """A square shaft, a collar and a spire with its finial."""
    q.block(u,v,z+.2*h,1.5*r,1.5*r,.4*h,m)
    lathe(q,u,v,[(z+.4*h,1.6*r),(z+.46*h,1.6*r),(z+.5*h,.95*r),(z+.88*h,.2*r),(z+.91*h,.5*r),(z+h,.05*r)],m,n,pi/4,caps=False)


def cresteria(q, a, b, v, z, h=.24, step=.17, m='Moldura'):
    """Openwork parapet from a to b on the line v."""
    n = max(1,round(abs(b-a)/step))
    q.block((a+b)/2,v,z+.02,abs(b-a),.08,.05,m)
    q.block((a+b)/2,v,z+.62*h,abs(b-a),.05,.035,m)
    for i in range(n):
        u, k = a+(b-a)*(i+.5)/n, .3*step
        q.block(u,v,z+.32*h,.035,.04,.55*h,m)
        polygon(q,[(u-k,z+.67*h),(u+k,z+.67*h),(u,z+h)],v-.02,.04,m)


def tejado(q, u0, u1, v0, v1, h, rise, m, wall=None, over=.1, verge=.05):
    """Two slopes of tiles with the ridge along u, over the walls v0 and v1 that end at h."""
    c, b = (v0+v1)/2, (v1-v0)/2
    k = rise/b
    A, B, e, top = u0-verge, u1+verge, h-k*over, h+rise
    for s in (-1,1):
        a, z = (A,B) if s < 0 else (B,A), .05
        q.face([(a[0],c+s*(b+over),e),(a[1],c+s*(b+over),e),(a[1],c,top),(a[0],c,top)],m)
        q.face([(a[0],c+s*(b+over),e-z),(a[1],c+s*(b+over),e-z),(a[1],c+s*(b+over),e),(a[0],c+s*(b+over),e)],'Moldura')
    for u,s in ((u0,-1),(u1,1)):
        if wall:
            q.face([(u,v0,h),(u,v1,h),(u,c,top)][::s],wall)
        for t in (-1,1):
            x = u+s*verge
            w = [(x,c+t*(b+over),e-.05),(x,c,top-.05),(x,c,top),(x,c+t*(b+over),e)]
            q.face(w if s*t < 0 else w[::-1],'Moldura')


def faldones(q, u, v, w, l, h, rise, m, over=.1, k=.9):
    """A hipped roof, its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-k*b), max(.03,b-k*a)
    e, f = (e,.03) if a >= b else (.03,f)
    base = [(u-a,v-b),(u+a,v-b),(u+a,v+b),(u-a,v+b)]
    rings(q,[[(*p,h-.05) for p in base],[(*p,h) for p in base],[(u-e,v-f,h+rise),(u+e,v-f,h+rise),(u+e,v+f,h+rise),(u-e,v+f,h+rise)]],m)


def chimenea(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,azar.choice(('Revoco hueso','Ladrillo claro','Revoco crema')))
    q.block(u,v,z1,w*1.3,w*1.7,.045,'Granito')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.06,.06,.06,.09,'Teja')


# --- The lie of the land -----------------------------------------------------------------------------------------------
# Level under the square and as far as the cathedral. Beyond it the ground runs along the line of sight, as heights in the frame.
_d = np.array([13.,20.,27.,33.,45.,56.,70.,100.,150.])
_v = np.array([lente.see(0.,13.,.1)[1],.5215,.503,.49,.4655,.453,.442,.4295,.4195])


def _suave(x):
    """Monotone cubic through the knots above."""
    h = np.diff(_d); m = np.diff(_v)/h
    k = np.array([m[0]]+[3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/m[i-1]+(h[i]+2*h[i-1])/m[i]) for i in range(1,len(h))]+[m[-1]])
    i = min(len(h)-1,max(0,int(np.searchsorted(_d,x))-1)); t = (x-_d[i])/h[i]
    return (1+2*t)*(1-t)**2*_v[i]+t*(1-t)**2*h[i]*k[i]+t*t*(3-2*t)*_v[i+1]+t*t*(t-1)*h[i]*k[i+1]


_xs = np.arange(-60.,170.,.25)
_zs = np.array([0. if x <= 4. else .1*(x-4.)/9. if x <= 13. else lente.at(0.,_suave(min(x,150.)),x)[1] for x in _xs])


def suelo(d):
    return float(np.interp(d,_xs,_zs))


# --- Plaza Mayor -------------------------------------------------------------------------------------------------------
SE, SW, NW, NE = (-7.4,.1), (7.4,.5), (15.2,-30.8), (-15.,-31.4)     # the inner corners, by compass
BAJO, PISO, CORNISA = 1.5, 1.01, 4.64                                # arcade, one storey, cornice


def entre(s, t):
    """A point of the square. s runs from the east to the west side, t from the south side towards the viewer."""
    a = [SE[k]+(SW[k]-SE[k])*s for k in (0,1)]
    b = [NE[k]+(NW[k]-NE[k])*s for k in (0,1)]
    return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t


def este(d):
    return SE[0]+(NE[0]-SE[0])*(d-SE[1])/(NE[1]-SE[1])


def oeste(d):
    return SW[0]+(NW[0]-SW[0])*(d-SW[1])/(NW[1]-SW[1])


group('10  •  Suelo')
p = city_parts()
filas = [-60.,-40.,-20.,0.,4.,8.5,13.,14.5,16.]
for a,b in zip(filas,filas[1:]):
    for i in range(12):
        x = -60.+10.*i
        p.face([(x,a,suelo(a)-.02),(x+10.,a,suelo(a)-.02),(x+10.,b,suelo(b)-.02),(x,b,suelo(b)-.02)],'Adoquín')
p.draw('Road bed',0,0,0)


def cortes(n, cinta, losas):
    """Strips of pale granite and the slabs between them, as (start, stop, strip)."""
    out = []
    for i in range(n+1):
        a, b = max(0.,i/n-cinta), min(1.,i/n+cinta)
        out.append((a,b,True))
        if i < n:
            c = (i+1)/n-cinta
            out += [(b+(c-b)*k/losas,b+(c-b)*(k+1)/losas,False) for k in range(losas)]
    return out


p = city_parts()
for a,b,x in cortes(6,.0055,3):
    for c,e,y in cortes(10,.0036,3):
        m = 'Losa clara' if x or y else azar.choice(('Losa','Losa tostada','Losa','Losa gris'))
        p.face([(*entre(s,t),.02) for s,t in ((a,e),(b,e),(b,c),(a,c))],m)


def lado(a, b):
    """The frame of one side of the square, seen from inside with u to the right."""
    return hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])


for a,b in ((SE,SW),(NE,SE),(SW,NW)):
    L, t = lado(a,b)
    Plot(p,*a,.02,t).face([(0,0,0),(L,0,0),(L,1.4,0),(0,1.4,0)],'Losa gris')
p.draw('Plain',0,0,0)


def balcon(f, u, z, w, h=.25, out=.2, n=8):
    """A stone slab with an iron railing on the wall v = 0."""
    f.block(u,-out/2,z-.02,w,out,.04,'Moldura')
    f.block(u,-out+.012,z+h,w,.024,.026,'Hierro')
    for i in range(n+1):
        quad(f,u+.97*w*(i/n-.5),-out+.012,z,.015,h,'Hierro')
    for s in (-1,1):
        f.block(u+s*(w/2-.011),-out/2,z+h,.02,out-.03,.022,'Hierro')
        for t in (.3,.62):
            f.block(u+s*(w/2-.011),-t*out,z+h/2,.013,.013,h,'Hierro')


def hueco(f, u, z, w=.4, h=.72, fino=2):
    """A french window with its stone surround and green shutters."""
    k = azar.random()
    quad(f,u,-.012,z,w,h,azar.choice(VIDRIOS))
    quad(f,u,-.02,z,.026,h,'Carpintería')
    quad(f,u,-.02,z+.7*h,w,.026,'Carpintería')
    for s in (-1,1):
        f.block(u+s*(w/2+.033),-.02,z+h/2,.066,.08,h+.02,'Moldura')
    f.block(u,-.035,z+h+.035,w+.2,.11,.07,'Moldura')
    if fino > 1:
        polygon(f,[(u-.2,z+h+.07),(u+.2,z+h+.07),(u+.12,z+h+.13),(u,z+h+.18),(u-.12,z+h+.13)],-.045,.05,'Moldura')
    if k < .56:
        for s in (-1,1):
            f.block(u+s*(w/2+.14),-.03,z+h/2,.135,.035,h,'Persiana')
    elif k < .8:
        f.block(u,-.035,z+h/2,w,.03,h,'Persiana')
        quad(f,u,-.053,z,.02,h,'Hierro')
    else:
        c = azar.uniform(.3,.6)*h
        f.block(u,-.035,z+h-c/2,w,.03,c,'Persiana')


def lienzo(f, u0, n, w, fino=2, tiendas=True):
    """n bays of the uniform front: round arches on pillars with medallions, three storeys and a balustrade with pinnacles."""
    r, L = w/2-.125, n*w
    arcada(f,[u0+w*(i+.5) for i in range(n)],0.,.3,0.,BAJO,r,.86,'Villamayor',half=w/2)
    for i in range(n):
        u = u0+w*(i+.5)
        archivolt(f,u,-.03,.86,r+.007,r+.007,.065,.05,'Moldura',8)
        if tiendas:
            quad(f,u,1.335,.02,.86*w,1.16,'Madera' if azar.random() < .6 else 'Persiana')
            for k in (-1,0,1):
                quad(f,u+k*.26*w,1.325,.06 if k == 0 else .22,.22*w,.92 if k == 0 else .74,azar.choice(('honey','amber','honey','cool','curtain')))
            f.vertical(u,.62,1.02,1.16,.05,'Globo',.035,n=6)
            f.vertical(u,.62,1.16,1.5,.008,'Hierro',n=3)
        for j in range(3):
            z = BAJO+.1+j*PISO
            hueco(f,u,z,fino=fino)
            balcon(f,u,z-.015,.74,n=9 if fino > 1 else 5)
            if fino > 1 and azar.random() < .05:
                figura(Plot(f,u+.12,-.11,z,-pi/2),.44)
    for i in range(n+1):
        u = u0+w*i
        f.block(u,.13,.06,.31,.36,.12,'Granito')
        f.block(u,.13,.86,.31,.36,.07,'Moldura')
        disco(f,u,-.035,1.2,.115,.045,'Moldura')
        disco(f,u,-.05,1.2,.075,.02,'Talla',8)
        f.block(u,-.025,3.06,.1,.07,2.96,'Moldura')
        f.block(u,-.03,4.5,.16,.1,.08,'Moldura')
        pinaculo(f,u,.07,CORNISA+.12,.84,.075,n=4)
    m = u0+L/2
    f.block(m,-.02,BAJO+.01,L,.13,.08,'Moldura')
    f.block(m,-.03,CORNISA-.04,L,.18,.1,'Moldura')
    f.block(m,-.07,CORNISA+.045,L,.3,.07,'Moldura')
    f.block(m,.07,CORNISA+.1,L,.13,.05,'Moldura')
    f.block(m,.07,CORNISA+.4,L,.1,.05,'Moldura')
    k = max(1,round(L/.2))
    for i in range(k):
        f.block(u0+L*(i+.5)/k,.07,CORNISA+.25,.06,.06,.26,'Moldura')


def cuerpo(f, L, antes, tras, hondo=3.5, rise=.56):
    """The building behind a front of length L: the covered walk, the storeys above it and the tiled roof."""
    m, W = (L+tras-antes)/2, L+antes+tras
    f.block(m,hondo/2,(BAJO+CORNISA)/2,W,hondo,CORNISA-BAJO,'Villamayor')
    f.block(m,(1.35+hondo)/2,BAJO/2,W,hondo-1.35,BAJO,'Umbral')
    tejado(f,-antes,L+tras,.24,hondo,CORNISA+.16,rise,'Teja','Villamayor')
    r = Random(int(100*L))
    for i in range(round(W/2.6)):
        u = -antes+2.6*(i+r.uniform(.2,.8))
        v = r.choice((.35,.62,.7))*hondo
        if r.random() < .7:
            chimenea(f,u,v,CORNISA+.2,CORNISA+rise+r.uniform(.3,.5))
        else:                                              # a skylight on the slope towards the viewer
            k, y = rise/((hondo-.24)/2), r.uniform(.25,.4)*hondo
            for o,m_,j in ((.02,'Plomo',.2),(.034,r.choice(('cool','smoke','cool')),.16)):
                f.face([(u+g*j,y+t*1.2*j,CORNISA+.16+k*(y+t*1.2*j-.24)+o) for g,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m_)


def figura(f, h=.5, *, ropa=None, abajo=None, sentado=False, delantal=False, falda=False):
    """One person facing +u. Seated ones start at the height of the chair."""
    piel, pelo = azar.choice(PIEL), azar.choice(PELO)
    ropa, abajo = ropa or azar.choice(ROPA), abajo or azar.choice(OSCURO)
    z = -.2*h if sentado else 0.
    for s in (-1,1):
        if sentado:
            f.tube((0.,s*.07*h,.28*h),(.24*h,s*.07*h,.29*h),.06*h,abajo,.05*h,n=4)
            f.tube((.24*h,s*.07*h,.3*h),(.27*h,s*.07*h,.01*h),.045*h,abajo,.036*h,n=4)
        elif not falda:
            f.tube((s*.03*h,s*.05*h,0.),(0.,s*.045*h,.48*h),.045*h,abajo,.06*h,n=4)
        f.tube((0.,s*.135*h,z+.79*h),(.07*h,s*.17*h,z+.5*h),.036*h,ropa,.028*h,n=4)
    if falda and not sentado:
        lathe(f,0.,0.,[(.02*h,.12*h),(.5*h,.085*h)],abajo,7)
    f.vertical(0.,0.,z+.44*h,z+.82*h,.095*h,ropa,.13*h,n=6)
    if delantal:
        quad(Plot(f,.105*h,0.,0.,pi/2),0.,-.012*h,z+.3*h,.17*h,.32*h,'Camisa')
    f.vertical(0.,0.,z+.82*h,z+.97*h,.052*h,piel,.078*h,n=6)
    f.vertical(-.02*h,0.,z+.92*h,z+1.02*h,.09*h,pelo,.05*h,n=6)


def pabellon_real(f, u0, W):
    """The Royal Pavilion: a wide gate below, balconies of honour, a stepped gable with the king's bust."""
    q = Plot(f,u0+W/2,-.12)
    hi, za = 5.72, 2.16
    q.block(0,1.9,(za+hi)/2,W,3.8,hi-za,'Villamayor clara')
    q.block(0,2.6,za/2,W,2.4,za,'Umbral')
    arcada(q,(0.,),0.,.34,0.,za,.72,1.2,'Villamayor clara',half=1.06,steps=12)
    side = (W/2-1.06)/2
    for s in (-1,1):
        arcada(q,(s*(1.06+side),),0.,.34,0.,za,.46,1.02,'Villamayor clara',half=side,steps=8)
        archivolt(q,s*(1.06+side),-.035,1.02,.467,.467,.07,.05,'Moldura',8)
        disco(q,s*1.06,-.05,1.82,.15,.06,'Moldura',12)
        disco(q,s*1.06,-.065,1.82,.1,.03,'Talla',8)
        q.block(s*1.06,.12,.6,.42,.4,1.2,'Moldura')
        for u in (1.06,W/2-.1):
            q.tube((s*u,-.04,za+.06),(s*u,-.04,hi-.16),.085,'Moldura',n=8)
            q.block(s*u,-.04,hi-.1,.26,.24,.1,'Moldura')
            pinaculo(q,s*u,.1,hi+.12,1.05,.1)
    archivolt(q,0.,-.05,1.2,.727,.727,.11,.07,'Moldura',12)
    for j,z in enumerate((za+.12,za+1.82)):
        for u in (-1.06-side,0.,1.06+side):
            w, h = (.62,1.18) if u == 0. else (.46,1.05)
            quad(q,u,-.012,z,w,h,'curtain' if j else 'honey')
            quad(q,u,-.02,z,.03,h,'Carpintería')
            for s in (-1,1):
                q.block(u+s*(w/2+.05),-.03,z+h/2,.1,.1,h,'Moldura')
            polygon(q,[(u-w/2-.16,z+h),(u+w/2+.16,z+h),(u+w/2,z+h+.12),(u,z+h+.26),(u-w/2,z+h+.12)],-.08,.1,'Moldura')
        balcon(q,0.,z-.02,W-.2 if j == 0 else 1.3,.27,.28,18 if j == 0 else 10)
    for z,o in ((za,.1),(hi-.02,.14),(hi+.06,.22)):
        q.block(0,.1-o/2,z,W+.04,.2+o,.08,'Moldura')
    shield = [(-.26,0),(0,-.3),(.26,0),(.26,.34),(-.26,.34)]
    polygon(q,[(u,hi+.62+z) for u,z in shield],-.09,.1,'Talla')
    gable = [(-1.7,0),(1.7,0),(1.7,.34),(1.24,.46),(1.08,.92),(.72,1.02),(.6,1.42),(.3,1.5),(0,1.78),(-.3,1.5),(-.6,1.42),(-.72,1.02),(-1.08,.92),(-1.24,.46),(-1.7,.34)]
    polygon(q,[(u,hi+.1+z) for u,z in gable],0.,.3,'Villamayor clara')
    for s in (-1,1):
        pinaculo(q,s*1.5,.15,hi+.44,.72,.08)
        pinaculo(q,s*.9,.15,hi+1.1,.6,.07)
    lathe(q,0,.15,[(hi+1.84,.16),(hi+1.92,.16),(hi+1.94,.07),(hi+2.1,.12),(hi+2.24,.07),(hi+2.34,.08),(hi+2.44,.02)],'Moldura',8)
    faldones(q,0.,2.05,W,3.2,hi+.1,.72,'Teja vieja',.02)


group('11  •  Plaza Mayor')
p = city_parts()
L, t = lado(SE,SW)
sur = Plot(p,*SE,.006,t)                                    # a hair higher than its neighbours, whose cornices it meets
cuerpo(sur,L,4.4,4.4,3.1,.46)
lienzo(sur,0.,13,L/13)
p.draw('Pabellón de San Martín',0,0,0)
p = city_parts()
L, t = lado(NE,SE)
levante = Plot(p,*NE,0.,t)
w = L/27
cuerpo(levante,L,2.,1.4)
lienzo(levante,0.,11,w,1,False)
pabellon_real(levante,11*w,5*w)
lienzo(levante,16*w,11,w,1,False)
p.draw('Lienzo de levante y Pabellón Real',0,0,0)
p = city_parts()
L, t = lado(SW,NW)
poniente = Plot(p,*SW,0.,t)
cuerpo(poniente,L,1.4,2.)
lienzo(poniente,0.,27,L/27,1,False)
p.draw('Lienzo de Petrineros',0,0,0)


# --- The town hall, from behind ----------------------------------------------------------------------------------------
group('12  •  Ayuntamiento')


def cigueña(q, u, v, w, a, k=1.):
    """A white stork on its feet, its bill over the edge of the nest."""
    f = Plot(q,u,v,w,a,k)
    f.tube((-.14,0,.27),(.1,0,.34),.06,'Plumas',.05,6)
    f.tube((-.25,0,.245),(-.06,0,.3),.03,'17181b',.056,5)
    f.tube((.09,0,.34),(.16,0,.53),.032,'Plumas',.024,5)
    f.tube((.15,0,.52),(.2,0,.54),.034,'Plumas',.028,5)
    f.tube((.2,0,.54),(.4,0,.47),.015,'d2482a',.003,4)
    for y in (-.025,.025):
        f.tube((-.01,y,0),(0,y,.28),.01,'d2482a',n=3)


def nido(q, u, v, w, k=1.):
    """A nest grows by a layer of sticks every spring."""
    lathe(q,u,v,[(w-.04*k,.16*k),(w+.08*k,.3*k),(w+.2*k,.36*k),(w+.19*k,.24*k),(w+.13*k,.1*k)],'Ramas',11,.3)
    for i in range(16):
        a = 2.4*i+azar.uniform(-.3,.3)
        q.tube((u+.2*k*cos(a),v+.2*k*sin(a),w+.13*k),(u+.44*k*cos(a+.5),v+.44*k*sin(a+.5),w+(.05+.05*(i%4))*k),.013*k,'Ramas',n=3)
    cigueña(q,u-.09*k,v,w+.17*k,2.7,k)
    cigueña(q,u+.12*k,v+.04*k,w+.17*k,.35,.94*k)


def campana(q, u, v, z, r=.24):
    """A bronze bell under its wooden yoke, z is the lip."""
    lathe(q,u,v,[(z,r),(z+.03,r),(z+.12,.78*r),(z+.32,.56*r),(z+.4,.42*r),(z+.43,.12*r)],'Bronce',12)
    q.block(u,v,z+.52,.3,.14,.2,'Madera')
    q.block(u,v,z+.45,2.7*r,.05,.05,'Hierro')
    q.vertical(u,v,z-.07,z+.1,.03,'Hierro',n=5)


def estatua(q, u, v, z, h=.62, brazo=1):
    """A draped figure on its pedestal, a silhouette from behind."""
    q.block(u,v,z+.1,.24,.24,.2,'Moldura')
    lathe(q,u,v,[(z+.2,.13),(z+.2+.42*h,.085),(z+.2+.6*h,.12),(z+.2+.76*h,.1),(z+.2+.8*h,.035)],'Moldura',8)
    lathe(q,u,v,[(z+.2+.78*h,.03),(z+.2+.86*h,.065),(z+.2+.96*h,.06),(z+.2+h,.02)],'Moldura',7)
    q.tube((u+brazo*.09,v,z+.2+.72*h),(u+brazo*.22,v+.02,z+.2+(.95 if brazo > 0 else .45)*h),.032,'Moldura',.026,5)


p = city_parts()
L, t = hypot(NW[0]-NE[0],NW[1]-NE[1]), atan2(NW[1]-NE[1],NW[0]-NE[0])
norte = Plot(p,NE[0]+3.5*sin(t),NE[1]-3.5*cos(t),0.,t)           # u to the right, v from the street front to the square
norte.block(L/2,1.75,CORNISA/2-.01,L+11.4,3.5,CORNISA-.02,'Villamayor')
C0, Wa = L/2-.1, 10.6
for a,b in ((-5.6,C0-Wa/2),(C0+Wa/2,L+5.6)):
    tejado(norte,a,b,0.,3.26,CORNISA+.16,.56,'Teja','Villamayor')
    e, f = max(a,.12), min(b,L-.12)                        # the balustrade ends in the corners of the square
    for u in np.arange(e+.6,f-.4,1.16):
        pinaculo(norte,u,3.43,CORNISA+.12,.84,.075)
    norte.block((e+f)/2,3.43,CORNISA+.4,f-e,.1,.05,'Moldura')
    norte.block((e+f)/2,3.43,CORNISA+.1,f-e,.13,.05,'Moldura')
    for i in range(round((f-e)/.2)):
        norte.block(e+(i+.5)*.2,3.43,CORNISA+.25,.06,.06,.26,'Moldura')
    norte.block((a+b)/2,-.05,CORNISA+.02,b-a,.2,.1,'Moldura')
    for i in range(round((b-a)/1.3)):
        for j in range(4):
            u, z = a+(i+.5)*1.3, .5+1.04*j
            quad(norte,u,-.012,z,.36,.66,azar.choice(VIDRIOS))
            for s in (-1,1):
                norte.block(u+s*.24,-.02,z+.33,.1,.05,.68,'Persiana' if (i+j)%3 else 'Moldura')
            norte.block(u,-.03,z+.7,.62,.08,.06,'Moldura')
for i in range(5):
    chimenea(norte,(2.2,5.4,C0+Wa/2+1.6,L-5.2,L-1.6)[i],(1.1,2.2,1.2,2.3,1.)[i],CORNISA+.2,CORNISA+1.05)
casa_ = Plot(norte,C0,0.)
ZC = 5.5
casa_.block(0,1.85,ZC/2,Wa,4.1,ZC,'Villamayor clara')
casa_.block(0,1.85,ZC+.02,Wa+.2,4.3,.1,'Moldura')
casa_.block(0,1.85,ZC+.1,Wa+.36,4.46,.07,'Moldura')
faldones(casa_,0.,1.6,Wa-.5,3.3,ZC+.16,.7,'Teja vieja',.04)
for u in (-4.7,-3.55,-2.4,2.4,3.55,4.7):
    pinaculo(casa_,u,-.08,ZC+.13,.8,.08)
for a,b in ((-Wa/2+.05,-2.05),(2.05,Wa/2-.05)):
    casa_.block((a+b)/2,3.78,ZC+.16,b-a,.14,.06,'Moldura')
    casa_.block((a+b)/2,3.78,ZC+.44,b-a,.11,.05,'Moldura')
    for i in range(round((b-a)/.21)):
        casa_.block(a+(i+.5)*.21,3.78,ZC+.3,.06,.06,.26,'Moldura')
for u,s in ((-5.1,-1),(-3.3,1),(3.3,-1),(5.1,1)):
    estatua(casa_,u,3.78,ZC+.44,.74,s)
# The bell gable stands on the front of the square. The bells swing in the wind of the open arches.
g = Plot(casa_,0.,3.5)
g.block(0,.2,ZC+.42,4.,.44,.72,'Villamayor clara')
g.block(0,.2,ZC+.8,4.16,.56,.08,'Moldura')
za, zb = ZC+.84, ZC+2.3
arcada(g,(-1.16,),0.,.4,za,zb,.36,za+.78,'Villamayor clara',half=.56,steps=10)
arcada(g,(1.16,),0.,.4,za,zb,.36,za+.78,'Villamayor clara',half=.56,steps=10)
arcada(g,(0.,),0.,.4,za,zb,.42,za+.86,'Villamayor clara',half=.6,steps=10)
for u,r in ((-1.16,.36),(0.,.42),(1.16,.36)):
    archivolt(g,u,-.04,za+(.86 if u == 0. else .78),r,r,.08,.06,'Moldura',10)
    campana(g,u,.2,za+.34,.62*r)
for u in (-1.72,-.6,.6,1.72):
    g.block(u,-.03,(za+zb)/2,.15,.1,zb-za,'Moldura')
g.block(0,.2,zb+.04,3.72,.56,.1,'Moldura')
g.block(0,.2,zb+.13,3.9,.68,.08,'Moldura')
polygon(g,[(-1.3,zb+.17),(1.3,zb+.17),(1.22,zb+.42),(.78,zb+.5),(.56,zb+.86),(0.,zb+1.06),(-.56,zb+.86),(-.78,zb+.5),(-1.22,zb+.42)],.02,.36,'Villamayor clara')
disco(g,0.,-.02,zb+.6,.2,.05,'Moldura',12)
for s in (-1,1):                                       # scrolls lead down to the roof
    polygon(g,[(s*u,z) for u,z in ((1.76,za),(2.7,za),(2.62,za+.24),(2.3,za+.34),(2.08,za+.66),(1.96,za+1.06),(1.76,za+1.16))][::s],.06,.28,'Villamayor clara')
    lathe(g,s*2.55,.2,[(za+.3,.12),(za+.36,.15),(za+.5,.15),(za+.58,.05),(za+.74,.03)],'Moldura',8)
pinaculo(g,1.62,.2,zb+.17,.9,.1)
nido(g,-1.62,.2,zb+.2,1.25)
# La Mariseca, the bull and the flag that announce the September fair.
for i,u in enumerate((-9.4,-8.9,-7.2,-6.9,-4.1,3.2,6.3,6.6,8.1,9.7)):   # pigeons on the balustrades
    v, z = (3.43,CORNISA+.43) if abs(u) > 5.3 else (3.78,ZC+.47)
    k = Plot(casa_,u,v,z,2.1*i)
    k.tube((-.1,0,.05),(.05,0,.075),.037,('8d9099','6f737d','d9d6cf')[i%3],.032,5)
    k.tube((.05,0,.08),(.08,0,.13),.021,'5b5f69',n=4)
g.vertical(0.,.2,zb+1.02,zb+2.5,.022,'Hierro',n=5)
toro = [(-.34,0),(-.27,0),(-.25,.15),(.12,.13),(.15,0),(.22,0),(.24,.17),(.36,.24),(.44,.21),(.46,.27),(.4,.35),(.42,.43),(.33,.37),(.2,.4),(-.2,.36),(-.33,.33),(-.4,.12),(-.42,.12),(-.38,.36),(-.33,.3)]
polygon(g,[(.05+.9*u,zb+1.42+.9*z) for u,z in toro[:17]],.185,.03,'Hierro')
p.draw('Ayuntamiento',0,0,0)
x, d, z = g.point(.02,.2,zb+2.46)
tricolour('Bandera del Ayuntamiento',x,d,z,.95,['c4202b','f0bf2e','f0bf2e','c4202b'],-.25)


# --- Life on the square ------------------------------------------------------------------------------------------------
group('13  •  Terrazas')
luces, libre = [], Plots()


def sombrilla(p, x, d, a, k=.62, m='Lona', redonda=False):
    q = Plot(p,x,d,.02,a)
    q.block(0,0,.03,.24,.24,.06,'Granito')
    q.vertical(0,0,.06,1.3,.02,'Madera',n=5)
    if redonda:                                            # eight ribs
        lathe(q,0,0,[(.9,1.08*k),(.97,1.1*k),(1.27,.05),(1.34,.02)],m,8,pi/8)
        for i in range(8):
            b = pi/8+i*pi/4
            q.tube((1.1*k*cos(b),1.1*k*sin(b),.965),(.04*cos(b),.04*sin(b),1.275),.012,'Lona cruda' if m == 'Lona' else 'Lona',n=3)
        return
    R = 1.414*k
    lathe(q,0,0,[(.93,R),(.99,R),(1.26,.05),(1.32,.02)],m,4,pi/4)
    for i in range(4):                                     # seams of the cloth
        b = pi/4+i*pi/2
        q.tube((R*cos(b),R*sin(b),.985),(.04*cos(b),.04*sin(b),1.265),.013,'Lona cruda' if m == 'Lona' else 'Lona',n=3)


def mesa(p, x, d, a, gente=.62, sillas=4):
    """A cafe table and its chairs, some of them taken."""
    q = Plot(p,x,d,.02,a)
    q.vertical(0,0,0,.26,.018,'Hierro',n=4)
    lathe(q,0,0,[(.26,.16),(.28,.16)],'Mármol',9)
    if azar.random() < .7:
        for k in range(3):
            b = azar.uniform(0,6.3)
            q.vertical(.09*cos(b),.09*sin(b),.28,.34,.018,azar.choice(('f0b74d','d9642f','f7f1e2','7a2f2a')),n=5)
    for k in range(sillas):
        b = 2*pi*k/sillas+azar.uniform(-.2,.2)
        c = Plot(q,.31*cos(b),.31*sin(b),0.,b+pi)
        c.block(0,0,.15,.14,.14,.02,'Madera')
        c.block(-.075,0,.23,.018,.14,.15,'Madera')
        for s in (-1,1):
            c.block(-.06,s*.06,.07,.016,.016,.14,'Hierro')
            c.block(.06,s*.06,.07,.016,.016,.14,'Hierro')
        if azar.random() < gente:
            figura(Plot(c,-.01,0.,.02),azar.uniform(.48,.54),sentado=True)


def farol(p, x, d, h=2.3, brazos=4, power=1., z=.02):
    """A tall iron post, a lantern at the top and four round it."""
    lathe(p,x,d,[(z,.15),(z+.12,.15),(z+.16,.09),(z+.42,.075),(z+.48,.045),(z+.62*h,.035),(z+h,.026)],'Hierro',8)
    for k in range(brazos+1):
        a = 2*pi*k/max(1,brazos)+.5
        o, y = (.3,z+h-.12) if k < brazos else (0.,z+h+.14)
        u, v = x+o*cos(a), d+o*sin(a)
        if k < brazos:
            p.tube((x,d,z+h-.3),(u,v,y-.03),.016,'Hierro',n=4)
        lathe(p,u,v,[(y-.03,.03),(y,.055),(y+.15,.085)],'Globo',6)
        lathe(p,u,v,[(y+.15,.1),(y+.2,.05),(y+.27,.012)],'Hierro',6)
    if power:
        luces.append(((x,d,z+h+.1),power))


p = city_parts()
puestos = []
for i,d in enumerate(np.arange(-3.1,-28.6,-1.98)):         # along the east side, in the last sun
    puestos += [(este(d)+o,d,.24) for o in ((1.95,3.4,4.85,6.3) if -20. < d < -5. else (1.95,3.4,4.85))]
for d in (-2.15,-4.05):
    puestos += [(x,d,.03) for x in np.arange(-4.7,5.3,1.42) if abs(x-.2) > .6]
for d in np.arange(-4.4,-13.2,-1.98):
    puestos += [(oeste(d)-o,d,-.25) for o in (1.95,3.4,4.85)]
for x,d,a in puestos:
    if not libre.fits(x,d,1.15,1.15,a):
        continue
    k = azar.random()
    if k < .84:
        sombrilla(p,x,d,a+azar.uniform(-.06,.06),.6,'Lona' if azar.random() < .74 else 'Lona cruda',a == .03)
        mesa(p,x+.02,d-.16,azar.uniform(0,3),.68)
    else:
        mesa(p,x-.3,d+.1,azar.uniform(0,3))
        mesa(p,x+.42,d-.25,azar.uniform(0,3))
    libre.reserve(x,d,1.25,1.3,a,fixed=True)
for x,d,a in ((-6.15,-6.4,.8),(-6.3,-12.3,2.4),(2.3,-3.2,4.4),(5.1,-7.3,.3),(-8.2,-18.6,5.6)):      # waiters
    figura(Plot(p,x,d,.02,a),.56,ropa='Camisa',abajo='1f2024',delantal=True)
p.draw('Terrazas de los cafés',0,0,0)


def caseta(p, x, d, a, m):
    """A stall of the book fair: a white hut under an awning, its counter full of spines."""
    q = Plot(p,x,d,.02,a)
    w, l, h = 1.72, .8, 1.02
    q.block(0,.34,h/2-.01,w-.02,.08,h-.02,'Carpintería')
    for s in (-1,1):
        q.block(s*(w/2-.03),0,h/2,.06,l,h,'Carpintería')
    q.block(0,-.24,.2,w-.12,.36,.4,'Lona verde')
    q.block(0,.1,.62,w-.14,.4,.03,'Madera')
    for j,(y,z,t) in enumerate(((-.31,.43,.09),(-.19,.45,.12),(.16,.7,.15))):
        n = 15
        for i in range(n):
            q.block((i+.5)/n*(w-.2)-(w-.2)/2,y,z+azar.uniform(-.01,.015),.085,.09,t,azar.choice(('b13f34','2f5d86','e3b34c','4d7a58','efe6d2','7d4a78','c9713f','384a63')))
    n = 8                                                  # striped awning towards the readers
    for i in range(n):
        u, e = w*(i/n-.5), w/n
        c = m if i%2 else 'Lona'
        q.face([(u,-.72,.86),(u+e,-.72,.86),(u+e,.06,1.18),(u,.06,1.18)],c)
        q.face([(u,-.72,.78),(u+e,-.72,.78),(u+e,-.72,.86),(u,-.72,.86)],c)
    q.face([(-w/2,.06,1.18),(w/2,.06,1.18),(w/2,.44,1.04),(-w/2,.44,1.04)],'Lona')
    figura(Plot(q,azar.uniform(-.5,.5),.12,0.,-pi/2),.52)
    libre.reserve(*q.point(0,-.15)[:2],w+.1,1.5,a,fixed=True)


group('14  •  Feria del libro')
p = city_parts()
t = atan2(NW[1]-SW[1],NW[0]-SW[0])
for i,d in enumerate(np.arange(-15.6,-28.4,-2.02)):
    m = ('Lona verde','b8433b','39618a','Lona verde','d59a3c','8a4a62','Lona verde')[i%7]
    caseta(p,oeste(d)-1.9,d,t,m)                           # the counters face each other across the walk
    caseta(p,oeste(d)-5.7,d+.1,t+pi,('39618a','Lona verde','b8433b','d59a3c','Lona verde','39618a','b8433b')[i%7])
    for k in range(4):
        x, y = oeste(d)-azar.uniform(3.1,4.5), d+azar.uniform(-.9,.9)
        figura(Plot(p,x,y,.02,azar.choice((0.,pi,.3,2.9,1.5))),azar.uniform(.5,.56),falda=azar.random() < .25)
for d in (-14.2,-28.9):                                    # crates and a table of old prints at both ends
    for k in range(5):
        x = oeste(d)-2.4-.75*k
        p.block(x,d,.18,.52,.36,.32,'Madera')
        for i in range(6):
            p.block(x-.2+.08*i,d,.4,.055,.26,.13,azar.choice(('b13f34','2f5d86','e3b34c','4d7a58','efe6d2')))
p.draw('Feria del libro',0,0,0)


# --- The student minstrels ---------------------------------------------------------------------------------------------
group('15  •  La Tuna')
CINTAS = ('d9303a','f1c232','2f6fc0','3c9a57','f4f0e4','e07a2c','8a4fa0')


def tuno(f, h, cosa, bajo=False):
    """Black doublet and cape, a white collar, the red sash of the faculty and ribbons down the back and shoulder."""
    piel, pelo = azar.choice(PIEL), azar.choice(PELO[:4])
    for s in (-1,1):
        f.tube((s*.03*h,s*.055*h,0.),(0.,s*.05*h,.48*h),.05*h,'Capa',.066*h,n=6)
        f.block(.03*h+s*.03*h,s*.055*h,.02*h,.14*h,.06*h,.05*h,'101013')
    f.vertical(0.,0.,.44*h,.82*h,.1*h,'Capa',.135*h,n=8)
    capa, n = [], 11                                       # the cape hangs open in front
    for t,r in ((0.,.11),(.07,.16),(.35,.2),(.7,.235),(1.,.27)):
        capa.append([(-r*h*cos(a)*(1.+.05*sin(5*a+3*t)*t)-.015*h,r*h*sin(a)*(1.+.05*sin(5*a+3*t)*t),(.85-.75*t)*h) for a in [radians(-122.+244.*i/(n-1)) for i in range(n)]])
    for a,b in zip(capa,capa[1:]):
        for i in range(n-1):
            f.face([a[i],a[i+1],b[i+1],b[i]],'Capa')
            f.face([b[i],b[i+1],a[i+1],a[i]],'Capa')
    for s in (-1,1):                                       # sash in a V on the chest
        f.tube((.1*h,s*.1*h,.8*h),(.142*h,0.,.6*h),.022*h,'d9303a',n=4)
    f.vertical(0.,0.,.8*h,.84*h,.1*h,'Camisa',.075*h,n=8)
    f.vertical(0.,0.,.83*h,.97*h,.052*h,piel,.078*h,n=7)
    f.vertical(-.02*h,0.,.92*h,1.02*h,.09*h,pelo,.05*h,n=7)
    for i in range(6):                                     # ribbons from both shoulders
        s, k = (-1 if i%2 else 1), i//2
        y = s*(.16+.045*k)*h
        f.face([(.03*h,y-.017*h,.34*h-.05*h*(i%3)),(.05*h,y+.017*h,.34*h-.05*h*(i%3)),(.05*h,.8*y+.014*h,.8*h),(.03*h,.8*y-.014*h,.8*h)],CINTAS[(i+int(97*h))%7])
        f.face([(-.05*h,y*.7-.017*h,.8*h),(-.05*h,y*.7+.017*h,.8*h),(-.27*h,y+.017*h,.3*h),(-.27*h,y-.017*h,.3*h)],CINTAS[(i+3)%7])
    if cosa in ('laúd','guitarra','bandurria'):
        g = Plot(f,.17*h,0.,.55*h)
        k = {'laúd':1.05,'guitarra':1.25,'bandurria':.85}[cosa]
        g.tube((0.,-.06*h*k,0.),(.055*h,-.06*h*k,0.),.105*h*k,'Laúd',n=12)
        g.tube((.004*h,.05*h*k,.03*h),(.053*h,.05*h*k,.03*h),.075*h*k,'Laúd',n=10)
        g.tube((.054*h,-.04*h*k,.004*h),(.058*h,-.04*h*k,.004*h),.03*h*k,'101013',n=8)
        g.tube((.045*h,.09*h*k,.045*h),(.045*h,.37*h*k,.17*h),.017*h,'5a3a26',n=4)
        g.block(.045*h,.4*h*k,.185*h,.025*h,.075*h,.045*h,'5a3a26')
        manos = ((-1,-.05*k,.0),(1,.27*k,.12))
    elif cosa == 'pandereta':
        g = Plot(f,.2*h,.16*h,.86*h)
        g.tube((0.,0.,0.),(.045*h,0.,0.),.12*h,'d8b98a',n=12)
        manos = ((-1,.02,.12),(1,.14,.24))
    else:
        manos = ((-1,-.2,-.05),(1,.2,-.05))
    for s,b,c in manos:
        f.tube((0.,s*.13*h,.78*h),(.1*h,s*.2*h,.58*h),.038*h,'Capa',.033*h,n=5)
        f.tube((.1*h,s*.2*h,.58*h),(.22*h,b*h,(.55+c)*h),.033*h,'Capa',.025*h,n=5)
        f.block(.225*h,b*h,(.55+c)*h,.04*h,.045*h,.04*h,piel)


p = city_parts()
RONDA = (-.4,-10.6)
libre.reserve(RONDA[0],RONDA[1]-.6,6.6,5.4,fixed=True)
for k,(a,r,cosa) in enumerate(((198.,2.2,'bandurria'),(174.,2.25,'laúd'),(150.,2.2,'guitarra'),(128.,2.25,'bandurria'),(106.,2.2,'laúd'),(84.,2.25,'guitarra'),(62.,2.2,'laúd'),
                              (40.,2.25,'bandurria'),(16.,2.2,'guitarra'),(-10.,2.25,'laúd'),(92.,.7,'pandereta'))):
    x, d = RONDA[0]+1.12*r*cos(radians(a)), RONDA[1]+.72*r*sin(radians(a))
    tuno(Plot(p,x,d,.02,radians(-90.+.45*(90.-a))),.8+.03*(k%3),cosa)
p.draw('Tuna',0,0,0)
p = city_parts()
for k in range(26):                                        # their public, children in front
    a, r = radians(-168.+13.1*(k%13)+azar.uniform(-4,4)), (2.5 if k < 13 else 3.05)+azar.uniform(-.1,.2)
    x, d, chico = RONDA[0]+1.25*r*cos(a), RONDA[1]-.2+.8*r*sin(a), k < 13 and k%3 == 0
    figura(Plot(p,x,d,.02,a+pi+azar.uniform(-.3,.3)),(.38 if chico else azar.uniform(.52,.6)),falda=k%4 == 1)
gente = 0
while gente < 118:                                         # everyone else
    x, d = entre(azar.uniform(.04,.96),azar.uniform(.03,.97))
    if not libre.fits(x,d,.5,.5):
        continue
    a, n = azar.uniform(0,6.3), azar.choice((1,2,2,3,3))
    for k in range(n):
        o = .27*(k-(n-1)/2)
        chico = k == 2 and azar.random() < .6
        figura(Plot(p,x-o*sin(a),d+o*cos(a),.02,a+azar.uniform(-.2,.2)),.36 if chico else azar.uniform(.5,.58),falda=azar.random() < .28)
    libre.reserve(x,d,.7,.7,fixed=True)
    gente += n
for x0,d0 in ((-3.2,-20.4),(1.9,-17.2)):                   # children among the pigeons
    for k in range(5):
        a = 2*pi*k/5+.4
        figura(Plot(p,x0+1.05*cos(a),d0+.8*sin(a),.02,a+pi),azar.uniform(.34,.42),ropa=azar.choice(('e2ad55','c9503f','3f6a8f','5e9f6b','f1e6d2')))
    for k in range(26):
        x, d, a = x0+azar.gauss(0,1.2), d0+azar.gauss(0,.8), azar.uniform(0,6.3)
        q = Plot(p,x,d,.02,a)
        q.tube((-.09,0,.05),(.05,0,.07),.035,azar.choice(('8d9099','6f737d','d9d6cf')),.03,5)
        q.tube((.05,0,.08),(.075,0,.12),.02,'5b5f69',n=4)
p.draw('Paseantes',0,0,0)
p = city_parts()
for x,d in ((-3.6,-6.4),(3.7,-6.2),(-5.5,-14.7),(4.7,-14.5),(-6.6,-23.4),(5.1,-23.6),(0.,-26.6)):
    farol(p,x,d,2.5)
p.draw('Farolas de la plaza',0,0,0)


# --- Houses round the square -------------------------------------------------------------------------------------------
def ventana(f, u, y, z, w, h, fino=1, hoja=None):
    """A window in the wall v = y, with shutters in the colour hoja."""
    quad(f,u,y-.01,z-.03,w+.08,h+.07,'Moldura')
    quad(f,u,y-.02,z,w,h,azar.choice(VIDRIOS))
    if fino > 1:
        quad(f,u,y-.028,z,.02,h,'Carpintería')
        f.block(u,y-.035,z+h+.045,w+.13,.09,.045,'Moldura')
        f.block(u,y-.035,z-.045,w+.13,.09,.04,'Moldura')
    if hoja:
        if azar.random() < .7:
            for s in (-1,1):
                f.block(u+s*(w/2+.075),y-.03,z+h/2,.09,.03,h,hoja)
        else:
            c = azar.uniform(.4,1.)*h
            quad(f,u,y-.032,z+h-c,w,c,hoja)


def casa(p, x, d, w, l, h, n, muro, teja, giro=0., forma='alero', fino=1, tienda=False):
    """A town house of n storeys, w x l round (x, d). Its front looks towards -v."""
    q, s = Plot(p,x,d,suelo(d),giro), h/n
    q.block(0,0,h/2-.3,w,l,h+.6,muro)
    hoja = azar.choice((None,'Persiana','Persiana parda','Persiana',None))
    for k in range(4):
        f = Plot(q,0,0,0,k*pi/2)
        if cos(f.giro) < .07:
            continue
        a, b = (w,l/2) if k%2 == 0 else (l,w/2)
        m = max(1,round(a/(.98*s)))
        t = a/m
        for j in range(n):
            for i in range(m):
                u = (i+.5)*t-a/2
                if j == 0 and tienda:
                    quad(f,u,-b-.012,.03,.78*t,.8*s,azar.choice(('Madera','Hierro','Persiana')))
                    quad(f,u,-b-.022,.07*s,.66*t,.64*s,azar.choice(('honey','amber','cool','smoke')))
                    if (i+n)%2:
                        f.face([(u-.4*t,-b-.36,.7*s),(u+.4*t,-b-.36,.7*s),(u+.4*t,-b-.01,.92*s),(u-.4*t,-b-.01,.92*s)],azar.choice(('Lona','Lona verde','b8433b')))
                    continue
                ventana(f,u,-b,(j+.2)*s,min(.4*t,.36*s),.56*s,fino,hoja if t > .72*s else None)
                if j and fino > 1 and k%2 == 0 and azar.random() < .5:
                    balcon(Plot(f,0,-b),u,(j+.17)*s,min(.8*t,.66*s),.24*s,.15,6)
        if fino > 1:
            f.block(0,-b-.02,h-.05,a+.08,.1,.09,'Moldura')
    rise = .2*l if forma == 'alero' else .2*min(w,l)
    if forma == 'alero':
        tejado(q,-w/2,w/2,-l/2,l/2,h,rise,teja,muro,.13)
    elif forma == 'hastial':
        tejado(Plot(q,0,0,0,pi/2),-l/2,l/2,-w/2,w/2,h,.2*w,teja,muro,.1)
    elif forma == 'cuatro':
        faldones(q,0,0,w,l,h,rise,teja,.12)
    else:                                                  # a lived-in roof terrace
        for s_ in (-1,1):
            q.block(s_*(w/2-.05),0,h+.12,.1,l,.24,muro)
            q.block(0,s_*(l/2-.05),h+.12,w-.2,.1,.24,muro)
        q.face([(-w/2,-l/2,h+.012),(w/2,-l/2,h+.012),(w/2,l/2,h+.012),(-w/2,l/2,h+.012)],'Tierra')
        q.block(-.2*w,.18*l,h+.36,.46*w,.46*l,.72,muro)
        faldones(q,-.2*w,.18*l,.46*w,.46*l,h+.72,.14,teja,.06)
        if azar.random() < .5:
            sombrilla(q,.24*w,-.12*l,.4,.42)
        else:
            for i in range(5):
                quad(q,(.06+.085*i)*w,-.2*l,h+.5,.075*w,.3,azar.choice(('Camisa','Lona','c9503f','7fa3b8','e2ad55')))
            q.block(.24*w,-.2*l,h+.8,.46*w,.014,.014,'Hierro')
        for i in range(4):
            u, v = (.42-.12*i)*w, -.4*l
            lathe(q,u,v,[(h,.05),(h+.12,.07)],'Teja',6)
            lathe(q,u,v,[(h+.1,.05),(h+.24,.12),(h+.36,.03)],azar.choice(('Césped','5f7a3c','7d9a4c')),6)
    if forma != 'terraza':
        for i in range(azar.choice((1,1,2))):
            chimenea(q,azar.uniform(-.34,.34)*w,azar.uniform(.1,.3)*l,h,h+rise+azar.uniform(.12,.32),.15)


def planta(d):
    """Height of one storey. Streets farther away are drawn smaller."""
    return .9*np.exp(-.052*max(0.,d+2.))


ultimo = [None,None]


def vecinas(p, d, x0, x1, giro=0., pisos=(3,3,4,4), fino=2, hueco=.04, forma=('alero','alero','alero','cuatro','hastial','terraza'), l=None, tienda=False):
    """A row of neighbours from x0 to x1 at depth d, turned with the street."""
    x = x0
    while x < x1-.5:
        s = planta(d)
        w, m = min(azar.uniform(2.6,3.7)*s,x1-x), l or azar.uniform(2.9,3.4)*s
        y = d+(x+w/2)*sin(giro)+azar.uniform(-.1,.1)*s
        if w > 1.2*s and azar.random() > hueco and solares.fits(x+w/2,y,.86*w,.86*m,giro):
            solares.reserve(x+w/2,y,w,m,giro,fixed=True)
            muro, teja = azar.choice([v for v in REVOCOS if v != ultimo[0]]), azar.choice([v for v in TEJAS if v != ultimo[1]])
            ultimo[:] = muro, teja
            n = azar.choice(pisos)
            casa(p,x+w/2,y,w-.02,m,n*s*azar.uniform(.94,1.06),n,muro,teja,giro,azar.choice(forma),fino,tienda)
        x += w


for a,b in ((SE,SW),(NE,SE),(SW,NW)):                      # the wings of the square itself
    L, t = lado(a,b)
    solares.reserve(a[0]+L/2*cos(t)-1.8*sin(t),a[1]+L/2*sin(t)+1.8*cos(t),L+4.2,3.9,t,fixed=True)


# --- San Martín, the House of Shells, the Clavero tower, the market ----------------------------------------------------
group('16  •  Vecinos de la plaza')
p = city_parts()
q = Plot(p,-.6,6.5,suelo(6.5),.03)                         # San Martín, wedged between the houses behind the square
q.block(0,0,2.1,6.2,1.5,4.2,'Villamayor vieja')
tejado(q,-3.1,3.1,-.75,.75,4.2,.46,'Teja vieja','Villamayor vieja',.12)
q.block(0,-1.1,1.7,6.,.8,3.4,'Villamayor')
q.face([(-3.05,-1.6,3.38),(3.05,-1.6,3.38),(3.05,-.72,3.72),(-3.05,-.72,3.72)],'Teja')
for u in (-2.2,-1.1,0.,1.1,2.2):
    arch(q,u,-.765,3.82,.2,.32,.1,'smoke',6)
for v,r,z in ((-.95,.5,3.1),(0.,.7,3.9),(.95,.5,3.1)):     # three round apses at the east end
    lathe(q,-3.1,v,[(-.3,r),(z,r),(z+.03,r+.08),(z+.09,r+.08)],'Villamayor',14)
    lathe(q,-3.1,v,[(z+.09,r+.09),(z+.42,.03)],'Teja vieja',14)
q.block(2.75,.1,4.6,1.1,1.15,1.8,'Villamayor')             # a plain bell turret
for f in caras(q,2.75,.1,4):
    arch(f,0.,-.6,4.75,.36,.62,.18,'reveal',8)
    f.block(0.,-.57,5.5,1.2,.12,.08,'Moldura')
faldones(q,2.75,.1,1.1,1.15,5.54,.42,'Teja vieja',.1)
solares.reserve(-1.,6.3,7.8,2.8,.03,fixed=True)

q = Plot(p,4.5,8.3,suelo(8.3),-.05)                       # Casa de las Conchas
q.block(0,0,2.2,3.5,2.6,4.4,'Villamayor clara')
for j in range(7):
    for i in range(12):
        u, z = -1.62+.295*i+(.147 if j%2 else 0.), 2.32+.27*j
        if abs(u) > 1.68 or any(abs(u-a) < .34 and abs(z-b) < .42 for a,b in ((-.86,3.2),(.86,3.2))):
            continue
        shell = [(0.,-.085),(.07,-.02),(.085,.045),(.045,.09),(0.,.1),(-.045,.09),(-.085,.045),(-.07,-.02)]
        polygon(q,[(u+a,z+b) for a,b in shell],-1.345,.05,'Talla')
for u in (-.86,.86):                                       # twin lights under carved heads
    for s in (-.13,.13):
        arch(q,u+s,-1.315,2.9,.2,.52,.1,'smoke',6)
    q.block(u,-1.33,2.86,.6,.08,.06,'Moldura')
    q.block(u,-1.33,3.5,.6,.08,.05,'Moldura')
    polygon(q,[(u-.26,3.52),(u+.26,3.52),(u,3.68)],-1.36,.05,'Moldura')
cresteria(q,-1.75,1.75,-1.275,4.4,.26,.18)
faldones(q,0,.1,3.4,2.3,4.42,.42,'Teja',.02)
solares.reserve(4.5,8.3,3.6,2.7,-.05,fixed=True)

q = Plot(p,-17.6,5.2,suelo(5.),.12)                        # Torre del Clavero, eight turrets on a square foot
q.block(0,0,1.35,1.7,1.7,3.3,'Villamayor vieja')
lathe(q,0,0,[(3.,1.),(3.2,.92),(5.1,.92),(5.14,.98),(5.42,.98)],'Villamayor vieja',8,pi/8)
for k in range(8):
    a = pi/8+k*pi/4
    u, v = .92*cos(a), .92*sin(a)
    lathe(q,u,v,[(3.95,.03),(4.25,.23),(4.28,.27),(5.4,.27),(5.42,.3),(5.52,.3),(5.52,.21),(5.3,.2)],'Villamayor',10)
    disco(Plot(q,u,v,0,a+pi/2),0.,-.285,4.95,.07,.02,'reveal',8)
for f in caras(q,0,0,8):
    ventana(f,0.,-.855,3.5,.2,.36,1)
for f in caras(q,0,0,4):
    ventana(f,0.,-.85,1.5,.26,.5,1)
solares.reserve(-17.6,5.2,2.5,2.5,.12,fixed=True)

q = Plot(p,-16.2,-3.3,0.,-.236)                            # Mercado Central, brick, iron and glass of 1909
W, D = 4.6, 7.4
q.block(0,0,.55,W,D,1.1,'Ladrillo claro')
q.block(0,0,1.5,W-.3,D-.3,.8,'cool')
q.block(0,0,1.12,W+.1,D+.1,.08,'Moldura')
for f,a,b in ((Plot(q),W,D/2),(Plot(q,0,0,0,pi/2),D,W/2)):
    n = round(a/.92)
    for i in range(n+1):
        u = a*(i/n-.5)
        f.block(u*(1-.02),-b+.06,1.05,.16,.2,2.1,'Moldura')
        if i < n:
            v = u+a/n/2
            arch(f,v,-b-.012,.1,.56,.82,.28,'smoke',8)
            archivolt(f,v,-b-.03,.64,.28,.28,.06,.05,'Moldura',8)
            for k in (-1,0,1):
                f.block(v+.18*k,-b+.13,1.5,.025,.03,.8,'Hierro')
            f.block(v,-b+.13,1.66,a/n-.16,.03,.03,'Hierro')
faldones(q,0,0,W,D,1.98,.62,'Zinc',.22,.62)
for v in np.arange(-D/2+.35,D/2,.52):                     # standing seams of the sheet roof
    for s in (-1,1):
        e = max(0.,abs(v)+.22+W/2-D/2)                    # they stop at the hips
        q.tube((s*(W/2+.2),v,2.),(s*max(.95,e),v,1.985+.62*(W/2+.22-max(.95,e))/(W/2+.19)),.022,'Granito',n=3)
q.block(0,0,2.72,1.9,D-2.7,.56,'cool')
for i in range(9):
    for s in (-1,1):
        q.block(s*.96,(D-2.8)*(i/8-.5),2.72,.05,.06,.56,'Hierro')
faldones(q,0,0,1.9,D-2.7,3.,.42,'Zinc',.18)
for i in range(6):
    q.block(-1.55+.62*i,-D/2-.03,2.02,.3,.03,.16,'Hierro')
solares.reserve(-16.2,-3.3,W+.7,D+.7,-.236,fixed=True)
p.draw('San Martín, Conchas, Clavero y Mercado',0,0,0)


group('17  •  Casas')
for x,d,w,l,t in ((-3.2,14.7,10.6,5.4,.16),(6.7,12.8,4.2,6.8,.02),(12.5,12.7,7.4,6.2,.02),(-15.4,14.5,9.4,4.6,-.33),      # the great churches
                  (-4.4,10.3,8.2,2.4,.1)):                                                                       # Plaza de Anaya and its garden
    solares.reserve(x,d,w,l,t,fixed=True)
p = city_parts()
for d,x0,x1 in ((-29.2,-24.,-19.2),(-25.4,-24.,-19.),(-21.8,-24.,-18.),(-18.,-24.5,-17.2),(-14.2,-24.5,-16.2),(-10.2,-25.,-18.9)):
    vecinas(p,d,x0,x1,-.05)
for d,x0,x1 in ((1.9,-26.,-12.),(5.4,-26.,-11.3)):
    vecinas(p,d,x0,x1,.03)
p.draw('Casas de levante',0,0,0)
p = city_parts()
for d,x0,x1 in ((-28.6,19.4,25.),(-25.,18.8,25.),(-21.4,17.8,25.),(-17.6,16.9,25.),(-13.8,16.,25.),(-10.2,15.1,25.5),(-6.4,14.2,25.5),(-2.8,13.3,26.),(1.,12.4,26.)):
    vecinas(p,d,x0,x1,.05)
vecinas(p,4.9,10.8,27.,.03)
p.draw('Casas de poniente',0,0,0)
p = city_parts()
vecinas(p,5.6,-11.2,-4.9,.02,(4,4,5),2,0.)
vecinas(p,5.6,2.9,10.8,.02,(4,4,5),2,0.)
vecinas(p,8.5,-27.,-8.4,.02,(3,4,4),2)
vecinas(p,8.6,.2,3.1,.02,(3,3,4),2,0.)
vecinas(p,8.3,10.9,28.,.02,(3,4,4),2)
vecinas(p,11.1,-28.,-9.8,.03,(3,3,4),1)
vecinas(p,10.7,.6,5.4,.03,(3,3,4),1,0.)
vecinas(p,11.,17.6,29.,.03,(3,3,4),1)
p.draw('Casas de la Rúa',0,0,0)


# --- The new cathedral -------------------------------------------------------------------------------------------------
def antepecho(q, u, v, z, r, h=.24, n=8, rot=pi/8, k=4, m='Moldura', urna=True):
    """A balustrade round a regular tower, an urn on every corner."""
    P = [(u+r*cos(rot+2*pi*i/n),v+r*sin(rot+2*pi*i/n)) for i in range(n)]
    for (a,b),(c,e) in zip(P,P[1:]+P[:1]):
        q.tube((a,b,z+h),(c,e,z+h),.032,m,n=4)
        for i in range(1,k+1):
            t = i/(k+1)
            q.vertical(a+(c-a)*t,b+(e-b)*t,z,z+h,.024,m,n=4)
    for a,b in P if urna else ():
        lathe(q,a,b,[(z,.06),(z+h+.05,.06),(z+h+.07,.085),(z+h+.11,.03),(z+h+.19,.08),(z+h+.27,.05),(z+h+.38,.012)],m,6,caps=False)


def cupula(q, u, v, z, r, h, fin=.2, m='Villamayor dorada', nervio='Moldura', n=8, grueso=.045):
    """A dome in segments with a rib along every edge."""
    top = np.arccos(fin/r)
    way = [(z+h*sin(top*i/8)/sin(top),r*cos(top*i/8)) for i in range(9)]
    lathe(q,u,v,way,m,n,pi/n,caps=False)
    for i in range(n):
        a = pi/n+2*pi*i/n
        if sin(a+q.giro) > .8:
            continue
        for (e,s),(f,t) in zip(way,way[1:]):
            q.tube((u+s*cos(a),v+s*sin(a),e),(u+t*cos(a),v+t*sin(a),f),grueso,nervio,n=4)


def linterna(q, u, v, z, r, h, cruz=.5, n=8):
    """The small temple on a dome, with its ball and cross."""
    lathe(q,u,v,[(z,1.4*r),(z+.05,1.4*r),(z+.07,r),(z+.6*h,r),(z+.62*h,1.35*r),(z+.7*h,1.35*r),(z+.73*h,r),(z+.88*h,.45*r),(z+h,.12*r)],'Moldura',n,pi/n)
    for f in caras(q,u,v,n):
        arch(f,0.,-r*cos(pi/n)-.008,z+.13*h,.42*r,.4*h,.2*r,'reveal',6)
    lathe(q,u,v,[(z+h-.01,.02),(z+h+.05,.06),(z+h+.11,.02)],'Bronce',6)
    q.vertical(u,v,z+h,z+h+cruz,.017,'Hierro',n=4)
    q.block(u,v,z+h+.72*cruz,.2,.03,.03,'Hierro')


def gotica(f, u, y, z, w, h, luces_=2, marco=.07):
    """A pointed or round window of several lights in a moulded frame."""
    r = w/2
    archivolt(f,u,y-.05,z+h-r,r+marco,r+marco,.05,.06,'Moldura',10)
    archivolt(f,u,y-.03,z+h-r,r,r,marco,.04,'Talla',10)
    arch(f,u,y-.012,z,w,h,r,'smoke' if azar.random() < .75 else 'cool',10)
    for i in range(1,luces_):
        quad(f,u-r+w*i/luces_,y-.025,z,.035,h-r+.6*r,'Moldura')
    for i in range(luces_):
        c = u-r+w*(i+.5)/luces_
        archivolt(f,c,y-.022,z+h-r-.02,.5*w/luces_,.5*w/luces_,.03,.015,'Moldura',6)
    disco(f,u,y-.03,z+h-.42*r,.24*r,.015,'Moldura',8)
    f.block(u,y-.05,z-.03,w+(.12 if luces_ == 1 else .28),.1,.06,'Moldura')


def estribo(q, u, v, z0, z1, w=.24, l=.34, h=1.1, r=.075):
    """A buttress in front of the wall v, stepped once and crowned with a pinnacle."""
    q.block(u,v-l/2,(z0+z1)/2-.1,w,l,z1-z0-.2,'Villamayor clara')
    q.block(u,v-l/2-.02,z0+.45*(z1-z0),w+.05,l+.06,.06,'Moldura')
    q.block(u,v-.4*l,z1-.1,w-.03,.8*l,.2,'Moldura')
    pinaculo(q,u,v-.4*l,z1-.02,h,r)


group('18  •  Catedral Nueva')
p = city_parts()
cat = Plot(p,-7.9,11.6,suelo(11.6),.16,.84)                # u runs from the flat east end to the west front, v from north to south
LINEAS = (0.,1.3,2.6,3.9,5.7,7.,8.3,9.6,10.9,12.2)
TRAMOS = [(a,b) for a,b in zip(LINEAS,LINEAS[1:]) if b-a < 1.5]
cat.block(6.1,2.8,.95,12.2,5.6,2.1,'Villamayor')
cat.block(6.1,2.8,2.2,12.1,3.3,2.,'Villamayor')
cat.block(6.1,2.8,3.4,12.,1.5,2.3,'Villamayor clara')
for a,b in ((0.,3.9),(5.7,12.2)):
    m, L = (a+b)/2, b-a
    cat.face([(a,.1,2.03),(b,.1,2.03),(b,1.15,2.34),(a,1.15,2.34)],'Teja vieja')
    cat.face([(a,1.25,3.23),(b,1.25,3.23),(b,2.05,3.52),(a,2.05,3.52)],'Teja')
    tejado(cat,a,b,2.05,3.55,4.57,.36,'Teja vieja','Villamayor',.03)
    for v,z,h in ((-.03,2.,.3),(1.12,3.2,.3),(2.02,4.55,.32)):
        cat.block(m,v+.02,z-.05,L,.14,.09,'Moldura')
        cat.block(m,v+.03,z-.32,L,.09,.05,'Moldura')
        cresteria(cat,a+.02,b-.02,v,z,h,.165)
    cat.block(m,-.02,.12,L,.1,.24,'Granito')
for a,b in TRAMOS:
    c = (a+b)/2
    gotica(cat,c,0.,.48,.6,1.12,2)
    for u in (-.225,.225):
        gotica(cat,c+u,1.15,2.46,.27,.58,1,.035)
    gotica(cat,c,2.05,3.62,.58,.62,3,.05)
    for u,v,z in ((c,-.05,2.),(c,2.,4.55)):                # a small pinnacle between the great ones
        pinaculo(cat,u,v,z,.78,.05)
for u in LINEAS:
    if u in (3.9,5.7):
        continue
    estribo(cat,u,0.,0.,2.05,.26,.36,1.2,.08)
    estribo(cat,u,1.15,2.05,3.25,.2,.24,1.08,.068)
    estribo(cat,u,2.05,3.3,4.6,.17,.18,1.12,.066)
    way = [(1.05+.98*t,3.02+.98*t-.34*sin(pi*t)) for t in [i/6 for i in range(7)]]      # flying buttress
    for (e,f),(g,h) in zip(way,way[1:]):
        cat.tube((u,e,f),(u,g,h),.055,'Moldura',n=4)
for v in (.6,1.7,2.8,3.9,5.):                              # the flat east wall, seen edge on
    f = Plot(cat,0.,v,0.,-pi/2)
    if v < 2.:
        gotica(f,0.,0.,.7 if v < 1. else 2.3,.4,.9,1)
    pinaculo(cat,-.05,v,2.05 if v < 1.1 or v > 4.5 else 3.2,1.15,.075)

# North transept with the Puerta de Ramos: a great recessed arch over two doors, with the Entry into Jerusalem in relief.
T = 4.8
cat.block(T,2.8,2.3,1.8,5.9,4.6,'Villamayor clara')
tr = Plot(cat,T,-.15)
tejado(Plot(tr,0.,2.95,0.,pi/2),-2.9,2.9,-.9,.9,4.6,.4,'Teja vieja','Villamayor clara',.0,.0)
for z,o in ((2.32,.08),(2.46,.05),(4.2,.06),(4.58,.12)):
    tr.block(0.,-o/2+.03,z,1.8,o+.06,.07,'Moldura')
for i,(r,o,m) in enumerate(((.78,.13,'Moldura'),(.7,.1,'Talla'),(.62,.07,'Moldura'),(.54,.045,'Talla'))):
    archivolt(tr,0.,-o,1.28,r,r,.085,.05,m,12)
    for s in (-1,1):
        tr.block(s*(r+.042),-o+.025,.64,.085,.05,1.28,m)
arch(tr,0.,-.03,0.,1.08,1.82,.54,'Villamayor dorada',12)
for s in (-1,1):
    arch(tr,s*.26,-.042,.02,.4,.92,.12,'Madera',8)
    archivolt(tr,s*.26,-.055,.82,.2,.14,.035,.02,'Moldura',8)
    quad(tr,s*.26,-.05,.02,.014,.8,'Hierro')
tr.block(0.,-.06,.5,.08,.07,1.,'Moldura')
tr.block(0.,-.06,1.03,1.06,.06,.06,'Moldura')
for i in range(9):                                         # figures of the relief
    u = -.4+.1*i
    z, h = 1.08, .3+.18*sin(pi*(i+.5)/9)
    lathe(tr,u,-.05,[(z,.045),(z+.6*h,.05),(z+.7*h,.025),(z+.82*h,.035),(z+.92*h,.01)],'Talla' if i%2 else 'Moldura',6)
gotica(tr,0.,0.,2.72,.86,1.3,4,.09)
for i in range(11):
    disco(tr,-.75+.15*i,-.03,2.39,.045,.03,'Talla',6)
cresteria(tr,-.88,.88,-.035,4.6,.36,.16)
for s in (-1,1):
    lathe(tr,s*.96,-.02,[(0.,.24),(.3,.24),(.34,.2),(2.3,.2),(2.34,.24),(2.44,.24),(2.48,.18),(4.55,.18),(4.6,.23),(4.72,.23),(4.76,.15),(5.3,.15),(5.34,.2),(5.42,.2),(6.15,.02)],'Villamayor clara',8,pi/8)
    for k in range(8):
        a = pi/8+k*pi/4
        pinaculo(tr,s*.96+.19*cos(a),-.02+.19*sin(a),4.72,.5,.028)
    for z in (1.2,1.72,2.95,3.6):                          # niches with saints
        tr.block(s*.96,-.23,z,.12,.05,.05,'Moldura')
        lathe(tr,s*.96,-.235,[(z+.02,.035),(z+.2,.04),(z+.24,.018),(z+.3,.026),(z+.33,.008)],'Talla',6)
pinaculo(tr,0.,.06,4.95,1.1,.085)

# Dome over the crossing
D, V = 4.8, 2.8
cat.block(D,V,4.85,2.34,2.34,.9,'Villamayor clara')
cat.block(D,V,5.26,2.5,2.5,.1,'Moldura')
cat.block(D,V,5.34,2.38,2.38,.08,'Moldura')
for s in (-1,1):
    for t in (-1,1):
        pinaculo(cat,D+s*1.1,V+t*1.1,5.36,1.35,.1)
        pinaculo(cat,D+s*1.12,V+t*.62,5.36,.8,.06)
        pinaculo(cat,D+s*.62,V+t*1.12,5.36,.8,.06)
lathe(cat,D,V,[(5.36,1.16),(5.5,1.16),(5.54,1.06),(6.98,1.06),(7.,1.14),(7.08,1.14),(7.1,1.1),(7.2,1.1),(7.22,1.26),(7.32,1.28)],'Villamayor clara',8,pi/8)
for f in caras(cat,D,V,8):
    y = -1.06*cos(pi/8)
    archivolt(f,0.,y-.05,6.52,.21,.21,.07,.06,'Moldura',10)
    for s in (-1,1):
        f.block(s*.245,y-.02,6.08,.07,.06,.9,'Moldura')
        f.block(s*.37,y-.015,6.25,.045,.05,1.38,'Talla')
    arch(f,0.,y-.012,5.66,.42,1.07,.21,'smoke',10)
    quad(f,0.,y-.022,5.66,.025,.98,'Carpintería')
    disco(f,0.,y-.05,7.09,.09,.05,'Talla',8)
for k in range(8):
    a = pi/8+k*pi/4
    cat.vertical(D+1.09*cos(a),V+1.09*sin(a),5.5,6.98,.065,'Moldura',n=7)
antepecho(cat,D,V,7.32,1.2,.22,k=4)
cupula(cat,D,V,7.34,1.02,1.02,.27)
for f in caras(cat,D,V,8):                                 # round dormers at the foot of the dome
    disco(f,0.,-.99,7.66,.13,.12,'Moldura',10)
    disco(f,0.,-1.,7.66,.075,.1,'reveal',8)
linterna(cat,D,V,8.36,.2,.78,.56)

# The bell tower, 92 metres
U, V = 11.25, 4.65
cat.block(U,V,3.,1.75,1.75,6.2,'Villamayor')
for z,o in ((2.05,.06),(4.02,.06),(5.98,.09),(6.07,.16)):
    cat.block(U,V,z,1.78+2*o,1.78+2*o,.09,'Moldura')
for s in (-1,1):
    for t in (-1,1):
        cat.block(U+s*.78,V+t*.78,3.05,.25,.25,5.9,'Villamayor clara')
        cat.block(U+s*.77,V+t*.77,7.12,.28,.28,2.05,'Villamayor clara')
        pinaculo(cat,U+s*.86,V+t*.86,8.34,1.5,.1)
for f in caras(cat,U,V,4):
    y = -.875
    for z,h in ((2.5,.8),(4.4,.95)):
        gotica(f,0.,y,z,.36,h,1,.06)
        for s in (-1,1):
            f.block(s*.42,y-.015,z+.5*h,.05,.05,1.3*h,'Moldura')
    arcada(f,(-.3,.3),y+.03,.2,6.1,8.12,.2,7.42,'Villamayor clara',half=.3,steps=10)
    for s in (-1,1):
        archivolt(f,s*.3,y-.02,7.42,.2,.2,.06,.05,'Moldura',10)
        campana(f,s*.3,y+.32,6.66,.17)
        f.block(s*.3,y+.1,6.2,.5,.1,.2,'Moldura')
    f.block(0.,y,7.,.1,.08,1.8,'Moldura')
    disco(f,0.,y-.02,7.86,.09,.05,'Talla',8)
cat.block(U,V,8.16,1.98,1.98,.09,'Moldura')
cat.block(U,V,8.26,2.16,2.16,.11,'Moldura')
antepecho(cat,U,V,8.32,1.42,.25,4,pi/4,7,urna=False)
lathe(cat,U,V,[(8.3,.86),(8.44,.86),(8.48,.74),(9.62,.74),(9.65,.86),(9.76,.88)],'Villamayor clara',8,pi/8)
for f in caras(cat,U,V,8):
    y = -.74*cos(pi/8)
    archivolt(f,0.,y-.03,9.18,.14,.14,.05,.04,'Moldura',8)
    arch(f,0.,y-.01,8.62,.28,.7,.14,'reveal',8)
for k in range(8):
    a = pi/8+k*pi/4
    pinaculo(cat,U+.8*cos(a),V+.8*sin(a),9.74,.56,.042)
cupula(cat,U,V,9.76,.7,.68,.2,grueso=.035)
linterna(cat,U,V,10.42,.15,.5,.5)

# Torre del Gallo of the old cathedral, a stone dome in scales between four round turrets
G, V = 8.25, 7.5
cat.block(G,V,1.9,2.5,2.5,3.8,'Villamayor vieja')
lathe(cat,G,V,[(3.7,1.),(4.95,1.),(4.98,1.08),(5.06,1.08)],'Villamayor',16,pi/16)
for f in caras(cat,G,V,16):
    for z in (3.92,4.46):
        arch(f,0.,-.99,z,.15,.38,.075,'reveal',6)
        archivolt(f,0.,-1.02,z+.3,.075,.075,.03,.03,'Moldura',6)
def casco(t):
    """Radius of the stone dome at the share t of its height."""
    return 1.03*sqrt(max(0.,1-(t*.985)**1.75))


lathe(cat,G,V,[(5.06+1.2*k/8,casco(k/8)) for k in range(9)],'Villamayor vieja',16,pi/16,caps=False)
for k in range(10):                                        # scales, each row half a scale farther round
    t, s = k/10+.012, k/10+.125
    r, g = casco(t)+.05, casco(min(1.,s))+.012
    for i in range(32):
        a, e = pi/16*(i+.5*(k%2)), .088
        if sin(a+cat.giro) > .5:
            continue
        way = [(a-e,s,g),(a-e,t+.045,r-.01),(a-.5*e,t+.012,r),(a,t,r+.006),(a+.5*e,t+.012,r),(a+e,t+.045,r-.01),(a+e,s,g)]
        cat.face([(G+q*cos(b),V+q*sin(b),5.06+1.2*w) for b,w,q in way],azar.choice(('Villamayor clara','Talla','Villamayor')))
for i in range(16):
    a = pi/16+i*pi/8
    for k in range(6):
        t, s = k/6, (k+1)/6
        r, g = (1.05*sqrt(max(0.,1-(t*.985)**1.75))+.02 for t in (t,s))
        cat.tube((G+r*cos(a),V+r*sin(a),5.06+1.2*t),(G+g*cos(a),V+g*sin(a),5.06+1.2*s),.026,'Moldura',n=3)
lathe(cat,G,V,[(6.2,.14),(6.28,.16),(6.34,.06),(6.44,.12),(6.56,.02)],'Moldura',8)
cat.vertical(G,V,6.5,7.04,.014,'Hierro',n=4)
polygon(cat,[(G+a,6.9+b) for a,b in ((-.17,.02),(-.05,0.),(.05,0.),(.12,.1),(.17,.12),(.11,.17),(.04,.08),(-.06,.08),(-.12,.17),(-.19,.14))],V-.012,.024,'Bronce')
for s in (-1,1):
    for t in (-1,1):
        u, v = G+s*.92, V+t*.92
        lathe(cat,u,v,[(3.7,.3),(4.9,.3),(4.93,.35),(5.,.35),(5.03,.3),(5.72,.03)],'Villamayor clara',10)
        for k in range(5):
            lathe(cat,u,v,[(5.03+.138*k,.32-.057*k),(5.16+.138*k,.262-.057*k)],'Talla',10,caps=False)
        for f in caras(cat,u,v,5,.2):
            arch(f,0.,-.3,4.2,.1,.5,.05,'reveal',6)
tejado(cat,3.6,12.,5.75,9.2,2.35,.6,'Teja parda','Villamayor vieja',.1)
p.draw('Catedral Nueva',0,0,0)


# --- The Clerecía and its college --------------------------------------------------------------------------------------
group('19  •  Clerecía')
p = city_parts()
cle = Plot(p,6.68,9.7,suelo(9.7),.02,.94)
cle.block(0,3.3,1.62,2.3,6.6,3.36,'Villamayor clara')
cle.block(0,3.3,1.,3.9,6.6,2.12,'Villamayor')
cle.block(0,2.1,1.6,4.1,1.9,3.3,'Villamayor clara')
tejado(Plot(cle,0.,0.,0.,pi/2),3.1,5.9,-1.15,1.15,3.32,.52,'Teja','Villamayor clara',.12)
tejado(Plot(cle,0.,0.,0.,pi/2),.06,1.2,-1.15,1.15,3.32,.52,'Teja','Villamayor clara',.12,.04)
tejado(Plot(cle,0.,2.1),-2.05,2.05,-.95,.95,3.27,.4,'Teja vieja','Villamayor clara',.1)
for s in (-1,1):
    cle.face([(s*1.98,0.,2.06),(s*1.98,1.12,2.06),(s*1.15,1.12,2.42),(s*1.15,0.,2.42)][::s],'Teja')
    cle.face([(s*1.98,3.1,2.06),(s*1.98,6.,2.06),(s*1.15,6.,2.42),(s*1.15,3.1,2.42)][::s],'Teja')
    cle.block(s*1.57,-.03,2.06,.8,.14,.1,'Moldura')
    for u in (1.24,1.9):
        cle.block(s*u,-.03,1.02,.15,.08,2.04,'Moldura')
        pinaculo(cle,s*u,.02,2.1,.62,.06)
    ventana(cle,s*1.57,0.,1.1,.28,.56,2)
    ventana(cle,s*1.57,0.,.3,.24,.34,1)
for u in (-1.08,-.4,.4,1.08):                              # the straight choir wall with giant pilasters
    cle.block(u,-.03,1.64,.15,.09,3.27,'Moldura')
    cle.block(u,-.05,3.02,.21,.12,.1,'Talla')
for z,o in ((3.14,.08),(3.26,.16),(3.33,.22)):
    cle.block(0,-o/2+.02,z,2.32+o,o+.04,.08,'Moldura')
polygon(cle,[(-1.2,3.37),(1.2,3.37),(.72,3.62),(.55,3.98),(0.,4.2),(-.55,3.98),(-.72,3.62)],-.06,.16,'Villamayor clara')
disco(cle,0.,-.08,3.7,.15,.04,'Moldura',10)
for s in (-1,1):
    pinaculo(cle,s*1.1,.02,3.37,.9,.075)
    ventana(cle,s*.74,0.,1.75,.26,.8,2)
    ventana(cle,s*.74,0.,.7,.26,.5,2)
gotica(cle,0.,0.,1.5,.44,1.12,2,.07)
# Dome on its eight-sided drum
B, V = 0., 2.1
cle.block(B,V,3.62,2.16,2.16,.62,'Villamayor clara')
cle.block(B,V,3.94,2.3,2.3,.08,'Moldura')
for s in (-1,1):
    for t in (-1,1):
        pinaculo(cle,B+s*1.02,V+t*1.02,3.98,.8,.075)
lathe(cle,B,V,[(3.96,1.06),(4.06,1.06),(4.1,.98),(5.06,.98),(5.08,1.05),(5.16,1.05),(5.18,1.13),(5.27,1.15)],'Villamayor clara',8,pi/8)
for f in caras(cle,B,V,8):
    y = -.98*cos(pi/8)
    ventana(f,0.,y,4.26,.3,.58,2)
    archivolt(f,0.,y-.03,4.84,.15,.12,.045,.04,'Moldura',8)
    for s in (-1,1):
        f.block(s*.33,y-.02,4.58,.07,.05,.96,'Moldura')
cupula(cle,B,V,5.27,1.02,.98,.24,'Teja vieja')
for f in caras(cle,B,V,8):
    disco(f,0.,-.97,5.55,.1,.1,'Moldura',8)
    disco(f,0.,-.98,5.55,.055,.08,'reveal',8)
linterna(cle,B,V,6.24,.19,.72,.5)
# The two towers of the street front rise behind the dome, with the open bell gable between them.
for s in (-1,1):
    u, v = s*1.38, 6.6
    cle.block(u,v,2.2,1.1,1.1,4.5,'Villamayor clara')
    for z,o in ((3.3,.05),(4.36,.06),(4.46,.13)):
        cle.block(u,v,z,1.1+2*o,1.1+2*o,.08,'Moldura')
    for a in (-1,1):
        for b in (-1,1):
            cle.block(u+a*.48,v+b*.48,5.16,.19,.19,1.36,'Villamayor clara')
            cle.vertical(u+a*.585,v+b*.585,4.5,5.76,.045,'Moldura',n=6)
            pinaculo(cle,u+a*.55,v+b*.55,6.0,.95,.07)
    for f in caras(cle,u,v,4):
        ventana(f,0.,-.55,3.5,.24,.5,2)
        arcada(f,(0.,),-.53,.14,4.5,5.82,.22,5.3,'Villamayor clara',half=.42,steps=10)
        archivolt(f,0.,-.56,5.3,.22,.22,.06,.05,'Moldura',10)
        campana(f,0.,-.3,4.86,.16)
        f.block(0.,-.5,4.58,.5,.08,.16,'Moldura')
    cle.block(u,v,5.84,1.26,1.26,.08,'Moldura')
    cle.block(u,v,5.93,1.42,1.42,.1,'Moldura')
    antepecho(cle,u,v,5.98,.92,.18,4,pi/4,5,urna=False)
    lathe(cle,u,v,[(5.96,.52),(6.06,.52),(6.09,.44),(6.82,.44),(6.85,.54),(6.94,.55)],'Villamayor clara',8,pi/8)
    for f in caras(cle,u,v,8):
        arch(f,0.,-.44*cos(pi/8)-.01,6.2,.17,.48,.085,'reveal',8)
        archivolt(f,0.,-.44*cos(pi/8)-.025,6.595,.085,.085,.035,.03,'Moldura',8)
    cupula(cle,u,v,6.94,.45,.5,.13,grueso=.026)
    linterna(cle,u,v,7.42,.1,.4,.42)
esp = Plot(cle,0.,6.5)
esp.block(0,.15,4.15,1.66,.34,.7,'Villamayor clara')
esp.block(0,.15,4.53,1.76,.46,.08,'Moldura')
arcada(esp,(0.,),0.,.3,4.57,5.62,.27,5.14,'Villamayor clara',half=.58,steps=10)
archivolt(esp,0.,-.04,5.14,.27,.27,.07,.05,'Moldura',10)
campana(esp,0.,.15,4.8,.18)
esp.block(0,.15,5.66,1.3,.46,.09,'Moldura')
polygon(esp,[(-.6,5.7),(.6,5.7),(.46,5.96),(.2,6.06),(0.,6.32),(-.2,6.06),(-.46,5.96)],0.,.28,'Villamayor clara')
pinaculo(esp,0.,.14,6.24,.6,.06)
for s in (-1,1):
    pinaculo(esp,s*.74,.14,4.57,.7,.06)
# College: long rows of windows round a courtyard
H = 3.35
for u,v,w,l,t in ((6.1,.75,7.6,1.5,0.),(6.1,5.4,7.6,1.5,0.),(3.05,3.1,1.5,3.2,pi/2),(9.15,3.1,1.5,3.2,pi/2)):
    cle.block(u,v,H/2-.02,w,l,H,'Villamayor')
    if t:
        tejado(Plot(cle,u,v,0.,t),-l/2-.4,l/2+.4,-w/2,w/2,H,.42,'Teja clara',None,.1,.0)
    else:
        tejado(cle,u-w/2,u+w/2,v-l/2,v+l/2,H,.42,'Teja','Villamayor',.12)
    cle.block(u,v,H-.08,w+.12,l+.12,.08,'Moldura')
cle.face([(3.8,1.5,.06),(8.4,1.5,.06),(8.4,4.65,.06),(3.8,4.65,.06)],'Losa tostada')
for v,s in ((0.,1),(4.65,1)):
    for j in range(4):
        for i in range(12):
            u, z = 2.62+.632*i, (.2,.98,1.78,2.6)[j]
            ventana(cle,u,v,z,.24,(.5,.52,.5,.36)[j],2 if j in (1,2) and v == 0. else 1)
        cle.block(6.1,v-.025,(.9,1.68,2.48,3.16)[j],7.6,.07,.05,'Moldura')
    for i in range(13):
        cle.block(2.31+.632*i,v-.02,1.6,.07,.06,3.2,'Moldura')
for v in np.arange(.35,6.,.72):                            # the end towards the east, seen between church and college
    for z in (.98,1.78,2.6):
        ventana(Plot(cle,2.3,v,0.,-pi/2),0.,0.,z,.24,.4,1)
for i in range(6):
    chimenea(cle,3.2+1.15*i,1.05 if i%2 else 5.8,H+.1,H+.62,.14)
p.draw('Clerecía',0,0,0)


# --- San Esteban, the Dominican church ---------------------------------------------------------------------------------
group('20  •  San Esteban')
p = city_parts()
est = Plot(p,-15.6,14.3,suelo(14.),-.33)                    # u runs from the choir to the carved west front
N, H = 8.8, 3.6
est.block(0,0,H/2-.05,N,2.2,H+.1,'Villamayor')
est.block(0,-1.35,.95,N-1.4,.6,2.,'Villamayor clara')
est.face([(-3.7,-1.7,1.93),(3.7,-1.7,1.93),(3.7,-1.05,2.24),(-3.7,-1.05,2.24)],'Teja vieja')
tejado(est,-N/2,N/2,-1.1,1.1,H,.5,'Teja','Villamayor',.02)
est.block(0,-1.1,H-.04,N,.16,.1,'Moldura')
cresteria(est,-N/2,N/2,-1.12,H+.02,.32,.19)
for i in range(7):
    u = -4.2+1.4*i
    estribo(est,u,-1.1,0.,H+.04,.24,.34,1.15,.08)
    if i < 6:
        gotica(est,u+.7,-1.1,2.45,.42,.95,2,.06)
        ventana(est,u+.7,-1.65,.75,.22,.5,1)
X = -1.9                                                   # square lantern over the crossing
est.block(X,0,4.3,2.1,2.1,1.6,'Villamayor clara')
est.block(X,0,5.08,2.26,2.26,.1,'Moldura')
faldones(est,X,0.,2.1,2.1,5.12,.72,'Teja vieja',.12)
for f in caras(est,X,0.,4):
    for u in (-.5,.5):
        gotica(f,u,-1.05,4.2,.3,.66,1,.05)
for s in (-1,1):
    for t in (-1,1):
        pinaculo(est,X+s*1.05,t*1.05,5.1,1.,.085)
est.vertical(X,0.,5.8,6.35,.016,'Hierro',n=4)
est.block(X,0.,6.2,.2,.03,.03,'Hierro')
ff = Plot(est,N/2,0.,0.,pi/2)                              # the giant arch of the front looks right and towards the viewer
for s in (-1,1):
    ff.block(s*1.034,-.2,2.05,.348,.5,4.1,'Villamayor clara')
    pinaculo(ff,s*1.02,-.2,4.1,1.2,.11)
arcada(ff,(0.,),-.42,.42,0.,4.,.84,2.75,'Villamayor clara',half=.86,steps=12)
arch(ff,0.,-.02,0.,1.66,3.56,.83,'Talla',12)
for j,z in enumerate((.95,1.85,2.72)):
    ff.block(0,-.05,z,1.62,.07,.06,'Moldura')
    for i in range(5):
        lathe(ff,-.6+.3*i,-.07,[(z-.62,.045),(z-.32,.05),(z-.26,.02),(z-.18,.03),(z-.12,.01)],'Moldura',6)
arch(ff,0.,-.04,.02,.5,.86,.25,'Madera',8)
ff.block(0,-.2,4.04,2.26,.56,.1,'Moldura')
cresteria(ff,-.95,.95,-.4,4.08,.34,.17)
nido(ff,-1.02,-.2,4.62,.62)                                 # storks on the left pier
# Convent wing with its cloister
est.block(.6,2.6,1.,6.4,2.4,2.,'Villamayor vieja')
faldones(est,.6,2.6,6.4,2.4,2.02,.5,'Teja parda',.12)
p.draw('San Esteban',0,0,0)


# --- Down to the Tormes ------------------------------------------------------------------------------------------------
group('21  •  Ciudad')
town = bd.City('Salamanca',1218,near=13.,far=62.,top=.4475,level=.1,turn=.22,shrink=.42,cell=(7.4,6.2),
               storey=.43,pitch=.33,street=.46,haze=(.02,.27),paint=57.,start=12.2)
town.base = suelo                                          # the ground drawn above, not the kit's own curve
for x,d,w,l,t in ((-3.2,14.7,11.,6.,.16),(-1.2,19.2,6.,5.,.16),(6.7,12.8,4.8,7.4,.02),(12.5,12.7,8.,7.,.02),(-15.4,14.8,10.4,5.6,-.33),(-14.6,17.2,8.,3.6,-.33)):
    town.reserve(x,d,w,l,t)
RIO = [(-64.,46.),(-34.,44.),(-20.,42.),(-9.,43.4),(-2.5,42.),(4.4,37.),(10.5,32.3),(17.,28.6),(24.,25.),(33.,19.),(46.,10.)]
ANCHO = 9.                                                 # the Tormes comes from the left and turns towards the viewer on the right
town.river(RIO,ANCHO,trees=False)
town.avenue([(-60.,36.4),(-34.,35.),(-20.,33.4),(-9.,34.6),(-3.,33.6),(2.,29.6),(8.4,24.4),(15.,20.6),(22.,17.)],1.2)


def tierra(b, s0, d0, s1, d1):
    """Lay parts drawn along the first axis over the line between two points. The whole follows the fall of the ground."""
    L, t = hypot(s1-s0,d1-d0), atan2(d1-d0,s1-s0)
    out = []
    for u,v,w in b.vs:
        x, d = s0+u*cos(t)-v*sin(t), d0+u*sin(t)+v*cos(t)
        out.append((x,d,suelo(min(max(d,d0),d1))+w))
    b.vs = out
    town.reserve((s0+s1)/2,(d0+d1)/2,L+1.6,2.2,t)
    return b


A, B = (.4,31.8), (8.4,42.2)                                # Puente Romano, many low round arches on heavy piers
b, L, n = city_parts(), hypot(B[0]-A[0],B[1]-A[1]), 12
w = L/n
arcada(b,[w*(i+.5) for i in range(n)],-.45,.9,-.9,1.12,.4,.36,'cfa86e',half=w/2,steps=10)
for i in range(n):
    for s in (-1,1):
        archivolt(Plot(b,w*(i+.5),0.,0.,0. if s < 0 else pi),0.,-.47,.36,.4,.4,.09,.03,'e6c892',10)
for i in range(n+1):
    for s in (-1,1):                                       # cutwaters
        lathe(b,w*i,s*.47,[(-.9,.2),(.2,.2),(.46,.03)],'b8905c',6)
for s in (-1,1):
    b.block(L/2,s*.44,1.18,L+1.6,.09,.2,'e2c28c')
b.block(L/2,0,1.1,L+1.6,.82,.04,'b7a78f')
for i in range(11):                                        # people on the way to the other bank
    b.vertical(.8+1.12*i,(-.2,.18,.05)[i%3],1.12,1.46,.055,ROPA[i%len(ROPA)],.035,n=5)
bd.put(tierra(b,*A,*B),'Puente Romano',0,0,0,haze=.03,flood=.2)
A, B = (-12.2,37.4), (-9.4,49.4)                            # the iron bridge upstream
b, L, n = city_parts(), hypot(B[0]-A[0],B[1]-A[1]), 5
w = L/n
for i in range(n):
    for s in (-1,1):
        way = [(w*(i+.5)-.44*w*cos(pi*k/10),s*.36,-.62+.74*sin(pi*k/10)) for k in range(11)]
        for (e,f) in zip(way,way[1:]):
            b.tube(e,f,.05,'5f7f7c',n=4)
        for e in way[1:-1]:
            b.block(e[0],e[1],(e[2]+.24)/2,.035,.035,max(.02,.24-e[2]),'5f7f7c')
for i in range(n+1):
    b.block(w*i,0,-.45,.3,.95,1.3,'cbb087')
b.block(L/2,0,.27,L+1.,.9,.08,'9b9a94')
for s in (-1,1):
    b.block(L/2,s*.42,.47,L+1.,.025,.03,'5f7f7c')
    for i in range(30):
        b.block(L*(i+.5)/30,s*.42,.38,.02,.02,.18,'5f7f7c')
bd.put(tierra(b,*A,*B),'Puente de Enrique Estevan',0,0,0,haze=.06)


def orilla(x, o):
    """The point beside the Tormes at x, o metres beyond midstream."""
    for (a,b),(c,e) in zip(RIO,RIO[1:]):
        if a <= x <= c:
            w = hypot(c-a,e-b)
            return x-o*(e-b)/w, b+(x-a)/(c-a)*(e-b)+o*(c-a)/w


def chopos():
    """Poplars and willows along both banks."""
    r, b = Random(46), city_parts()
    for o,x0,x1,step in ((-5.7,-34.,-13.4,.62),(-5.9,-9.4,-1.6,.6),(-5.8,8.6,30.,.62),(-5.2,-30.,-13.,2.2),(-5.2,9.,26.,2.2),(5.5,-34.,-11.4,.62),(5.7,-8.8,6.6,.5),(5.6,10.,34.,.56),(6.7,-34.,34.,1.2)):
        x = x0
        while x < x1:
            p, d = orilla(x+r.uniform(-.15,.15),o+r.uniform(-.3,.3))
            h = r.uniform(1.6,2.9)*town.size(d)
            z, m = suelo(d), r.choice(('5c7a3a','6f8d42','4c6a36','809a4c','8ea552'))
            if r.random() < .74:                           # columns with a rounded, uneven outline
                b.vertical(p,d,z-.1,z+.2*h,.03*h,'Bark',n=4)
                way = []
                for t,w in ((.09,.045),(.2,.1),(.38,.128),(.56,.13),(.72,.112),(.86,.078),(.95,.044),(1.,.012)):
                    way.append([(p+w*h*r.uniform(.82,1.16)*cos(pi*i/4+3*t),d+w*h*r.uniform(.82,1.16)*sin(pi*i/4+3*t),z+t*h) for i in range(8)])
                rings(b,way,m)
            else:
                lathe(b,p,d,[(z,.06*h),(z+.1*h,.24*h),(z+.3*h,.27*h),(z+.46*h,.17*h),(z+.54*h,.03*h)],m,8,r.random())
            x += step*r.uniform(.7,1.4)
    return b


bd.put(chopos(),'Chopos del Tormes',0,0,0,haze=.08)


def orillas(x, d):
    """Signed distance across the river, negative on the side of the city."""
    for (a,b),(c,e) in zip(RIO,RIO[1:]):
        if a <= x <= c:
            return (d-b-(x-a)/(c-a)*(e-b))*(c-a)/hypot(c-a,e-b)
    return -99.


def barrio(x, d):
    """Old streets as far as the river road, open banks, then the suburb of Arrabal."""
    o, r = orillas(x,d), town.rng.random()
    if -11.5 < o < 0. or (.4 < x < 7.6 and d > 21. and o < 0.):
        return 'field' if r < .5 or -1. < x < 9. else 'park'
    if o >= 0.:
        return 'park' if o < 8. and r < .5 else 'villas' if r < .5 else 'old' if r < .86 else 'park'
    return 'old' if r < .62 else 'quarter' if r < .93 else 'park'


town.fill(barrio,walls=('e6c088','dcae70','efd9b0','d79b66','f0e4cc','c98a62'),roofs=('b06a47','96573c','bd7c55','845741'),rise=.22,
          roof=('gable','hip','hip'),old=('gable','gable','hip'),crops=('8a9c50','98a75c','a5a964','7d9148'),lamps=4,glow=1.4,lit=.32,cypress=.12,pines=.14,leafy=1.25,apron=.5,
          paving='a4937e')


group('22  •  Campo charro')
bd.air(day='a5bcd6',evening='a896bd')
land = bd.plain('Campo charro',1755,near=57.,far=150.,level=suelo(57.),top=.4195,turn=.3,shrink=.34,haze=(.05,.34),fill=False)
land.base, land.storey, land.pitch, aldeas = suelo, .21, .17, []
encina = Random(1106)
corros = [(encina.uniform(-34.,34.),encina.uniform(62.,140.),encina.uniform(2.,6.)) for _ in range(34)]
n = 0
while n < 360:                                             # holm oaks, in loose groups and alone
    if encina.random() < .72:
        x, d, r = encina.choice(corros)
        x, d = x+encina.gauss(0,1.5*r), d+encina.gauss(0,r)
    else:
        x, d = encina.uniform(-42.,42.), 60.+86.*encina.random()**1.3
    if 59. < d < 148. and abs(x) < 46.:
        land.tree(x,d,encina.uniform(.15,.25)*land.size(d)**.9)
        n += 1
b = city_parts()
for k in range(15):                                        # dry stone walls between the pastures
    x, d, a = encina.uniform(-30.,30.), 60.+50.*encina.random()**1.4, encina.uniform(-.5,.5)
    for _ in range(encina.choice((5,7,9))):
        e, f = x+2.1*cos(a), d+2.1*sin(a)
        if f > 59.5:
            h = .1*land.size(d)
            b.face([(x,d,suelo(d)),(e,f,suelo(f)),(e,f,suelo(f)+h),(x,d,suelo(d)+h)],'d6c6a4')
        x, d, a = e, f, a+encina.uniform(-.14,.14)
bd.put(b,'Cercas de piedra',0,0,0,haze=.16,paint=True)
b = city_parts()
for cx,cd,n,tonos in ((3.9,61.5,9,('1d1a1a','241d1b')),(-10.8,62.,8,('7d4a2c','8e5a36','3a2620')),(23.,60.5,9,('1d1a1a','2a2020')),(-25.,61.,8,('8e5a36','d9c7a6','6d3f28')),(-1.2,66.,7,('1d1a1a',)),(13.,64.,7,('8e5a36','6d3f28'))):
    for _ in range(n):                                     # fighting bulls and brown Morucha cattle under the oaks
        x, d, s = cx+encina.gauss(0,1.1), cd+abs(encina.gauss(0,1.4)), encina.choice((-1,1))
        z, m = suelo(d), encina.choice(tonos)
        q = Plot(b,x,d,z,encina.uniform(-.5,.5),1.15)
        q.tube((-.17,0,.19),(.15,0,.2),.075,m,.085,6)
        q.tube((s*.14,0,.22),(s*.27,0,.2),.05,m,.032,5)
        for u in (-.13,.12):
            for v in (-.035,.035):
                q.block(u,v,.07,.03,.025,.14,m)
bd.put(b,'Toros bravos',0,0,0,haze=.08,paint=True)
for u,top,k in ((-14.6,.4405,1.),(4.6,.4375,.9),(17.6,.4395,1.),(-3.1,.4345,.85)):       # villages with a plain square church tower
    x, d = land.spot(u,top)
    land.put(bd.church(1.7*k,wall='e3bd85',trim='efd5a4',roof='a9684a',cap='a9684a',head='pyramid',storeys=2),x,d,.6,haze=.16,flood=.3)
    aldeas.append((x,d))


def campo(x, d):
    """Wheat, pasture and holm oaks, houses only round the village churches."""
    if any(hypot(x-a,.6*(d-b)) < 4.2 for a,b in aldeas):
        return 'villas'
    return 'field' if encina.random() < .9 else 'copse'


land.fill(kinds=campo,paving='c9a552',lamps=0,glow=.12,roofs=('b0704c','9a5f42','bb7f58'),walls=('efe6d6','e6d3b0','d9b48e'),
          crops=('eab94b','dba53c','f0cb68','b9ab4a','d39c42','9fa34c'),trees=('3f5134','4a5c39','36482f','56683f'),leafy=.5)


group('23  •  Sierras')
bd.mountains('Sierra de Francia',[(-40,.4),(-6,.5),(3.4,.62),(7.6,.86),(9.6,1.2),(11.2,1.98),(11.75,2.2),(12.3,1.98),(13.8,1.3),(17.,.98),(21.,.86),(40,.5)],
             d=205.,foot=.42,haze=.68,sky=.1,rugged=.5,rock=('9a8f86','6f6964'),cover=('7a8563','5f6e52'),treeline=.7,canopy=.03,seed=6,detail=1.1)
bd.mountains('Sierra de Béjar',[(-40,.7),(-24.,.9),(-19.,1.2),(-15.6,1.9),(-13.6,2.25),(-12.,2.1),(-10.,2.62),(-8.7,2.5),(-7.4,2.66),(-5.8,2.05),(-3.6,1.5),(-1.4,1.02),(2.,.62),(8.,.3),(40,.16)],
             d=190.,foot=.4205,haze=.4,sky=.08,rugged=.75,snow=1.25,rock=('8d8791','615e6c'),cover=('6f7c5c','55654a'),treeline=.4,canopy=.04,seed=3,detail=1.2,mist=.08)
bd.hills('Estribaciones',[(-40,.42),(-22,.5),(-13,.34),(-6,.5),(1.,.3),(6.,.44),(14.,.62),(22,.4),(40,.5)],d=168.,foot=.4205,haze=.3,woods=('50633f','a09a5e'),canopy=.05,seed=8)


# --- Trees -------------------------------------------------------------------------------------------------------------
group('24  •  Arbolado')
crowns = Batch([foliage('Hoja '+h,h) for h in ('2f4a2c','42622f','5b7f38','7b9c44','9db252','4b6b41','86a35a','2b4230','3d5a3c','54744a','b3b85e')])
twigs, vivero = city_parts(), Random(1755)
platano, olmo, cipres = (0,1,2,3), (5,1,2,6), (7,8,9,8)


def ramillete(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+vivero.uniform(-.4,.4), vivero.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*vivero.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],vivero.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,vivero.uniform(.35,1.05))
            e = q+(out*.3+side*vivero.choice((-.42,.42))+up*vivero.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*vivero.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],vivero.choice(shade[1:] if u > -.1 else shade[:2]))


def arbol(x, d, h, spread=1., shade=platano, sprigs=18, n=10, leaf=.9):
    z = suelo(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+vivero.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*vivero.uniform(.16,.2)*(18/sprigs)**.36
        ramillete(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def ciprés(x, d, h):
    """A slim cypress, leaves close to the trunk."""
    z = suelo(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.8*h),.02*h,'Bark',.006*h,5)
    for j in range(15):
        t = (j+.5)/15
        w = h*.085*sin(pi*(.16+.8*t))
        ramillete(xyz(x+.4*w*cos(2.4*j),d+.4*w*sin(2.4*j),z+h*(.08+.86*t)),w,.085*h,cipres,8)
    span.finish()


def arboleda():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def huecos(x0, x1, d0, d1, count, w, seed):
    """Free places between the houses."""
    r, out = Random(seed), []
    for _ in range(4000):
        x, d = r.uniform(x0,x1), r.uniform(d0,d1)
        if solares.fits(x,d,w,w):
            solares.reserve(x,d,w,w,fixed=True)
            out.append((x,d))
            if len(out) == count:
                break
    return out


for x,d,h in ((-7.7,10.3,2.1),(-6.5,9.9,1.8),(-5.7,10.9,1.9),(-2.5,10.5,1.9),(-1.4,10.1,1.7),(-.6,10.9,1.8)):     # Plaza de Anaya
    arbol(x,d,h,1.05,vivero.choice((platano,olmo)))
for x,d,h in ((-10.1,11.9,1.7),(-9.3,11.1,1.5)):
    arbol(x,d,h,1.,olmo)
for u,v,h in ((5.1,2.7,1.5),(7.1,2.6,1.6)):
    x, d, _ = cle.point(u,v)
    ciprés(x,d,h)
ciprés(-10.6,10.5,2.2)
ciprés(-10.2,10.2,1.8)
arboleda()
jardines = huecos(-24.,-13.4,-29.,3.8,15,1.15,5)
for x,d in sorted(jardines,key=lambda q: q[1]):
    arbol(x,d,2.5*planta(d)*vivero.uniform(.8,1.15),1.,vivero.choice((platano,olmo)))
arboleda()
patios = huecos(14.,24.,-28.,7.,17,1.05,8)
for x,d in sorted(patios,key=lambda q: q[1]):
    if vivero.random() < .25:
        ciprés(x,d,3.*planta(d))
    else:
        arbol(x,d,2.4*planta(d)*vivero.uniform(.8,1.15),1.,vivero.choice((platano,olmo)))
arboleda()


# --- People in the streets and the lights of the evening ----------------------------------------------------------------
group('25  •  Gente y luces')
p = city_parts()
for x,d in huecos(-23.,-13.,-28.,10.,34,.5,21)+huecos(12.,24.,-28.,9.,36,.5,22):
    k = planta(d)/.9
    for i in range(azar.choice((1,1,2))):
        figura(Plot(p,x+.26*k*i,d,suelo(d),azar.uniform(0,6.3)),.52*k,falda=azar.random() < .3)
faroles = huecos(-21.,-13.,-26.,8.,8,.6,31)+huecos(12.4,21.,-26.,8.,9,.6,32)
for x,d in faroles:
    farol(p,x,d,1.7*planta(d)/.9,0,0.,suelo(d))
p.draw('Vecinos',0,0,0)
for i,(x,d,a,c) in enumerate(((-19.7,-6.2,1.35,'b9c2c9'),(-20.,-3.6,1.35,'8f2f2b'),(-20.4,-1.1,1.4,'e9e4d8'))):
    saloon(f'Coche {i+1}',x,d,suelo(d),1.55,a,c)
for (x,d,z),w in luces:
    lamp('Farol • luz',xyz(x,d,z),62.*w,.12,'ffc070')
for x,d in faroles:
    lamp('Calle • luz',xyz(x,d,suelo(d)+1.9*planta(d)/.9),34.*(planta(d)/.9)**1.4,.1,'ffb765')
for f,us in ((sur,(1.2,4.4,7.4,10.4,13.6)),(levante,(2.5,7.5,12.,16.2,20.4,24.6,29.4)),(poniente,(2.5,7.,11.5,16.,20.5,25.,29.5))):
    for u in us:                                           # under the arcades
        x, d, _ = f.point(u,.72)
        lamp('Soportales • luz',xyz(x,d,1.05),17.,.25,'ffb25c')
for f,us,w in ((sur,(1.8,5.6,9.2,13.),46.),(levante,(3.,9.2,16.2,23.4,29.6),72.),(poniente,(3.,9.6,16.2,22.8,29.),78.)):
    for u in us:                                           # light on the fronts from above the parasols
        x, d, _ = f.point(u,-2.3)
        a, b, _ = f.point(u,0.)
        lamp('Fachada • reflector',xyz(x,d,2.),w,.5,'ffc983',xyz(a,b,3.3))
for u in (-1.6,1.6):
    x, d, _ = casa_.point(u,1.8)
    a, b, _ = casa_.point(.5*u,3.6)
    lamp('Espadaña • reflector',xyz(x,d,7.2),24.,.3,'ffcf90',xyz(a,b,7.5))


def foco(q, u, v, w, a, b, c, power, size=.5, tint='ffcb88'):
    """A floodlight at (u, v, w) of a building, aimed at (a, b, c)."""
    lamp('Monumento • reflector',xyz(*q.point(u,v,w)),power,size,tint,xyz(*q.point(a,b,c)))


for u,w in ((1.6,60.),(4.8,80.),(8.2,64.),(11.2,60.)):
    foco(cat,u,-3.2,.8,u,1.2,2.8,w)
foco(cat,2.7,.3,5.,D,2.2,7.3,58.)
foco(cat,7.1,.3,5.,D,2.2,7.3,58.)
foco(cat,9.6,.8,5.,U,3.8,8.6,64.)
foco(cat,12.9,.8,5.4,U,3.8,9.,64.)
foco(cat,7.6,4.6,5.2,8.25,6.6,5.6,16.)
foco(cle,0.,-2.2,.8,0.,.4,2.6,48.)
foco(cle,-2.2,1.6,4.,-1.38,6.,5.8,34.)
foco(cle,2.4,1.6,4.,1.38,6.,5.8,34.)
foco(cle,.9,.3,4.,0.,1.4,4.9,14.)
foco(cle,6.,-2.4,.8,6.,0.,2.2,40.)
foco(est,-1.9,-4.2,.8,-1.9,-1.,3.,95.)
foco(est,3.1,-4.,.8,3.1,-1.,2.6,66.)
foco(est,7.4,-1.6,.8,4.4,0.,2.4,40.)
lamp('Clavero • reflector',xyz(-16.6,3.2,1.),40.,.4,'ffcb88',xyz(-17.4,4.6,4.))
lamp('Conchas • reflector',xyz(4.2,5.9,2.4),34.,.4,'ffcb88',xyz(4.5,7.,3.1))
lamp('San Martín • reflector',xyz(-4.,4.4,3.1),20.,.3,'ffcb88',xyz(-3.6,5.9,3.2))
