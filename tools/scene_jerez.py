"""Jerez de la Frontera • over the roofs of the sherry bodegas to the cathedral, the Alcázar and the white vineyards.

The camera looks east-north-east, bearing 70 degrees, from above González Byass. The cathedral keeps its place on the
left of the Alcázar. Its choir is drawn in the east, which turns the front with the steps 22 degrees towards the evening sun.
From left to right behind them: San Marcos, Santo Domingo, the bullring, San Dionisio, San Miguel. San Miguel is drawn in
from ten degrees farther right. On the horizon lie the chalk hills with their vines and the circuit, which the dome would hide in
its true place (72 degrees), then the limestone of Grazalema with El Torreón (82) as its crest.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from city_kit import city_pantiles
from city_plots import Plots
from civic import lathe, polygon, rings, saloon, strollers, tricolour, tyre_offset
from hillside import TreeSpan, aim_camera, color, focus, foliage, lamp, leaves, mesh, surface, xyz

pitch, target = 13., 3.6
aim_camera(xyz(0,-focus*cos(radians(pitch)),target+focus*sin(radians(pitch))),pitch,480.)
sc['orbit_target'] = tuple(xyz(0,0,target))
import backdrop as bd

lens = bd.Lens()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- Plan --------------------------------------------------------------------------------

def giro(x, d, a, z=0.):
    """From the axes of a building to the scene."""
    c, s = cos(a), sin(a)
    return lambda u,v,h=0.: (x+u*c-v*s,d+u*s+v*c,z+h)


def dentro(P, u, v, a=0., z=0.):
    """Axes at (u, v) within the axes P."""
    c, s = cos(a), sin(a)
    return lambda i,j,h=0.: P(u+i*c-j*s,v+i*s+j*c,z+h)


class Senda:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, rounds=3):
        for _ in range(rounds):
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

    def station(self, x):
        return next(s for (a,_),s in zip(self.p,self.s) if a >= x)

    def apart(self, x, d):
        return bd._apart(self.p,x,d)[0]


CATEDRAL, K = (-2.8,-.5,radians(-22.)), 1.08    # its size, a fifth of a metre in the model for a real one
ATRIO = 1.15                                    # the terrace of the cathedral above the street
CALLEJA = -4.7,-10.6,.152                       # the end of the lane between the bodegas, and its bearing
CONCHA = 5.8,-14.5
TORRE_O, TORRE_S, TORRE_E, TORRE_N = (7.5,-3.4),(15.8,-6.75),(25.5,1.5),(13.3,11.)      # the corners of the Alcázar
CALLE = Senda([(-46,-2.),(-30,-4.6),(-18,-7.3),(-8,-8.7),(0,-8.6),(6,-8.4),(11,-9.3),(17,-12.2),(25,-17.),(44,-29)])
CUESTA = Senda([(4.3,-7.6),(5.2,-4.6),(6.7,-.6),(8.5,3.9),(10.3,8.4),(11.6,12.),(12.,17.)])
C, B, Z = giro(*CATEDRAL), giro(*CALLEJA), giro(*TORRE_O,-.3835)


@lru_cache(None)
def suelo(x, d):
    """The old town stands on a low ridge, the bodegas at its foot."""
    pueblo = .9*smooth((d+4)/12)*(.4+.6*smooth((x+16)/9))
    alcazar = .75*smooth((x-6.2)/2.)*smooth((d+8.)/4.5)
    return max(pueblo,alcazar)


def steps(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


# --- Materials ---------------------------------------------------------------------------

CAL = [surface('Cal '+a,a,.86,texture=(b,(1.1,1.1,1.6),.006)) for a,b in
       (('fbf8f0','ebe2d4'),('f7f0e3','e4d9c5'),('f2e8d5','dccfb7'),('eeddb9','d6c092'),('e9c9a2','cda37a'))]
ALBERO, ALMAGRA, GRIS = (surface('Zócalo '+n,a,.86,texture=(b,(1.8,1.8,1.8),.008)) for n,a,b in
                         (('albero','d9a64e','bd8636'),('almagra','a9493a','87352a'),('gris','8e8a88','74706e')))
TONOS = ('parda','c0906a','94694a'),('clara','d2a97b','a97f55'),('vieja','ae8464','7d5a42'),('roja','c48a64','985f40'),('pajiza','dcb98b','b48c60')
TEJA = [city_pantiles('Teja '+n,a,b,rib=.16,course=.085) for n,a,b in TONOS]
# The slopes that fall sideways are seen along their ribs: wider ones, or they melt into one tone.
LADERA = [city_pantiles('Ladera '+n,a,b,rib=.36,course=.04) for n,a,b in TONOS]
surface('Caballete','dcc3a0',.86,texture=('b08d68',(3.,3.,3.),.012))
city_bond(surface('Arenisca','e6c591',.84,texture=('c79d66',(1.3,1.3,2.),.025)),True)
surface('Arenisca clara','f1d9ad',.84,texture=('d8b885',(1.6,1.6,2.4),.016))
city_bond(surface('Arenisca vieja','d3ac7a',.88,texture=('aa8255',(1.4,1.4,2.2),.03)),True)
surface('Cúpula','ecd6ae',.8,texture=('cfb182',(1.5,1.5,1.5),.016))
city_bond(surface('Tapial','d6a97a',.9,texture=('b08156',(.9,.9,2.1),.035)))
surface('Tapial claro','e4be92',.9,texture=('c4966a',(1.2,1.2,2.4),.03))
city_bond(surface('Ladrillo','c08059',.88,texture=('985c3e',(1.8,1.8,1.8),.02)))
city_paving(surface('Solería','cf9f7d',.9,texture=('b07d5e',(2.6,2.6,2.6),.01)),.24,.24)
surface('Albero','e3c288',.94,texture=('c9a265',(1.4,1.4,1.4),.012))
city_paving(surface('Adoquín','b0a496',.9,texture=('8b8074',(2.2,2.2,2.2),.012)),.3,.2,CALLEJA[2])
city_paving(surface('Losa','d8cab3',.86,texture=('bbab91',(2.2,2.2,2.2),.008)),.55,.4,CATEDRAL[2])
city_paving(surface('Empedrado','c2b5a0',.92,texture=('9f907b',(1.7,1.7,1.7),.012)),.42,.3,.1)
surface('Asfalto','77757a',.92,texture=('5c5a60',(2.4,2.4,2.4),.008))
surface('Pradera','86a24f',.94,texture=('5f7d3c',(1.7,1.7,1.7),.04))
surface('Boj','4f6d34',.93,texture=('314a24',(3.2,3.2,3.2),.06))
surface('Zinc claro','c3cccb',.5,.2,('97a3a4',(2.2,2.2,1.2),.006))
surface('Nervio','eceee8',.5,.1)
surface('Verde bodega','2f5a45',.5,texture=('21402f',(3,3,3),.004))
surface('Hierro verde','3f6f5c',.5,.2)
surface('Esparto','c29d62',.92,texture=('94733f',(9.,9.,2.),.01))
surface('Bota','4a352a',.7,texture=('2c1f19',(8,8,3),.006))
surface('Bota clara','96643c',.72,texture=('6b4224',(8,8,3),.006))
surface('Tapa','d0a06a',.72,texture=('a87640',(9,9,3),.004))
surface('Azulejo','2f6fae',.28,.05,('225488',(3,3,3),.003))
surface('Azulejo blanco','eef0ee',.28,.05)
surface('Agua quieta','3f7f86',.08,.3,('2a5f68',(1.2,1.2,1.2),.004))
surface('Vidrio negro','16241c',.12,.2)
surface('Rojo vivo','cf2219',.5)
GLAS = ('cool','smoke','cool','cool','curtain','smoke','amber','honey')

group('10  •  Terreno')


def malla(name, xs, ds, height, keep, mat):
    """A ground mesh on the crossings of two lists of coordinates."""
    index, vs, fs = {}, [], []
    for i,x in enumerate(xs):
        for j,d in enumerate(ds):
            if keep(x,d):
                index[i,j] = len(vs)
                vs.append(xyz(x,d,height(x,d)))
    for (i,j),k in index.items():
        q = index.get((i+1,j)),index.get((i+1,j+1)),index.get((i,j+1))
        if None not in q:
            fs.append((k,*q))
    return mesh(name,vs,fs,mat,True)


malla('Road bed',steps(-60,60,1.2),steps(-78,26,1.2),lambda x,d: suelo(x,d)-.35*smooth((d-15)/6),
      lambda x,d: abs(x) < lens.reach(d)+5,'Empedrado')


# --- Walls, roofs and openings -----------------------------------------------------------

def caja(b, P, u0, u1, v0, v1, z0, z1, mat, tapa=True):
    e = (u0,v0),(u1,v0),(u1,v1),(u0,v1)
    for p,q in zip(e,e[1:]+e[:1]):
        b.face([P(*p,z0),P(*q,z0),P(*q,z1),P(*p,z1)],mat)
    if tapa:
        b.face([P(*p,z1) for p in e],tapa if isinstance(tapa,str) else mat)


def cubierta(b, P, a, q, h, alza, mat, faldon=None, vuelo=.09, cumbre='Caballete'):
    """Tiles over a plan of 2a x 2q with the ridge along u. faldon is the run of the hips, 0 makes gables."""
    faldon = min(a,q) if faldon is None else min(a,faldon)
    y, top = h-vuelo*alza/q, h+alza
    e, ax, qx = (max(.03,a-faldon) if faldon else a+.05), a+(vuelo if faldon else .05), q+vuelo
    for s in (1,-1):
        b.face([P(-s*ax,-s*qx,y),P(s*ax,-s*qx,y),P(s*e,0,top),P(-s*e,0,top)],mat)
        if faldon:
            b.face([P(s*ax,-s*qx,y),P(s*ax,s*qx,y),P(s*e,0,top)],mat)
    if cumbre and e > .1:
        for s in (1,-1):
            b.face([P(-s*e,-s*.06,top-.03),P(s*e,-s*.06,top-.03),P(s*e,0,top+.035),P(-s*e,0,top+.035)],cumbre)


class Muro:
    """The outside of a wall: s metres along it, z up, o out. side 0 front, 1 right, -1 left, 2 back of a plan of 2a x 2q."""
    def __init__(self, P, a, q, side=0):
        self.at = {0:lambda s,z,o=0.: P(s,-q-o,z),1:lambda s,z,o=0.: P(a+o,s,z),
                   -1:lambda s,z,o=0.: P(-a-o,-s,z),2:lambda s,z,o=0.: P(-s,q+o,z)}[side]

    def bloque(self, b, s0, s1, z0, z1, o, mat):
        """A slab that stands o proud of the wall. Its back is left out."""
        A = self.at
        b.face([A(s0,z0,o),A(s1,z0,o),A(s1,z1,o),A(s0,z1,o)],mat)
        b.face([A(s0,z1,o),A(s1,z1,o),A(s1,z1),A(s0,z1)],mat)
        b.face([A(s0,z0),A(s1,z0),A(s1,z0,o),A(s0,z0,o)],mat)
        b.face([A(s0,z0),A(s0,z0,o),A(s0,z1,o),A(s0,z1)],mat)
        b.face([A(s1,z0,o),A(s1,z0),A(s1,z1),A(s1,z1,o)],mat)


def silueta(w, h, arco, n=6):
    """The outline of an opening from its lower left corner over the top to the lower right one."""
    r = w/2
    if not arco:
        return [(-r,0.),(-r,h),(r,h),(r,0.)]
    return [(-r,0.)]+[(-r*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1)]+[(r,0.)]


def vano(b, M, s, z, w, h, mat, arco=False, marco=None, g=.05, o=.05, n=6):
    """A pane, with a raised surround if marco names its material."""
    linea = silueta(w,h,arco,n)
    if mat:
        b.face([M.at(s+i,z+j,.006) for i,j in linea[::-1]],mat)
    if not marco:
        return
    fuera = [(i*(1+2*g/w),j*(1+g/h) if j else 0.) for i,j in linea]
    for (p,q),(e,f) in zip(zip(linea,linea[1:]),zip(fuera,fuera[1:])):
        A = lambda t,y: M.at(s+t[0],z+t[1],y)
        b.face([A(p,o),A(q,o),A(f,o),A(e,o)],marco)
        b.face([A(e,0),A(e,o),A(f,o),A(f,0)],marco)
        b.face([A(p,o),A(p,0),A(q,0),A(q,o)],marco)


def hueco(b, M, s0, s1, z0, z1, s, w, h, mat, hondo, fondo=None, n=10):
    """A wall from s0 to s1 with an arched opening, its reveal and what closes it at the back."""
    linea = [(s+i,z0+j) for i,j in silueta(w,h,True,n)]
    for a,c in ((s0,s-w/2),(s+w/2,s1)):
        b.face([M.at(a,z0),M.at(c,z0),M.at(c,z1),M.at(a,z1)],mat)
    for (a,p),(c,q) in zip(linea,linea[1:]):
        if c > a+1e-6:
            b.face([M.at(a,p),M.at(c,q),M.at(c,z1),M.at(a,z1)],mat)
        b.face([M.at(a,p),M.at(a,p,-hondo),M.at(c,q,-hondo),M.at(c,q)],mat)
    if fondo:
        b.face([M.at(a,p,-hondo) for a,p in linea[::-1]],fondo)


def pinaculo(b, x, y, z, h, w, mat='Arenisca clara', n=4):
    """A square foot, a waist and a small obelisk with its ball."""
    t = pi/n
    lathe(b,x,y,[(z,.7*w),(z+.24*h,.7*w),(z+.26*h,.9*w),(z+.32*h,.9*w),(z+.36*h,.46*w),(z+.88*h,.14*w)],mat,n,t)
    lathe(b,x,y,[(z+.86*h,.1*w),(z+.92*h,.26*w),(z+h,.05*w)],mat,5)


def bola(b, x, y, z, r, mat='Arenisca clara'):
    """A stone ball on its foot."""
    lathe(b,x,y,[(z,.8*r),(z+.4*r,.5*r),(z+.8*r,.95*r),(z+1.5*r,r),(z+2.2*r,.7*r),(z+2.5*r,.1*r)],mat,7)


def figura(b, x, y, z, h, mat='Arenisca clara'):
    """A robed statue."""
    lathe(b,x,y,[(z,.17*h),(z+.3*h,.13*h),(z+.7*h,.19*h),(z+.8*h,.07*h)],mat,6)
    lathe(b,x,y,[(z+.8*h,.06*h),(z+.9*h,.1*h),(z+h,.03*h)],mat,6)


def cruz(b, x, y, z, h, mat='iron'):
    b.block(x,y,z+h/2,.06*h,.06*h,h,mat)
    b.block(x,y,z+.68*h,.5*h,.05*h,.07*h,mat)


def balaustrada(b, P, p, q, z, h=.27, mat='Arenisca clara', paso=.16, bolas=2.4, desde=0):
    """A stone balustrade between two points of a plan, with balls on its posts. desde=1 leaves out the first post."""
    n = hypot(q[0]-p[0],q[1]-p[1])
    Q = dentro(P,(p[0]+q[0])/2,(p[1]+q[1])/2,atan2(q[1]-p[1],q[0]-p[0]),z)
    caja(b,Q,-n/2,n/2,-.05,.05,h-.05,h,mat)
    caja(b,Q,-n/2,n/2,-.045,.045,0,.04,mat)
    for u in steps(-n/2+paso/2,n/2-paso/2,paso):
        b.face([Q(u-.03,0,.04),Q(u+.03,0,.04),Q(u+.03,0,h-.05),Q(u-.03,0,h-.05)],mat)
    for u in steps(-n/2,n/2,bolas)[desde:] if bolas else ():
        caja(b,Q,u-.07,u+.07,-.07,.07,0,h+.03,mat)
        bola(b,*Q(u,0)[:2],Q(0,0,h+.03)[2],.07,mat)


def almena(b, x, y, z, a, mat, w=.2, t=.15, h=.17):
    """A merlon with its pointed cap."""
    c, s = cos(a), sin(a)
    q = [(x+u*c-v*s,y+u*s+v*c) for u,v in ((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2))]
    b.add([(*p,z-.02) for p in q]+[(*p,z+h) for p in q]+[(x,y,z+h+.6*w)],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],mat)


plots = Plots()
P0 = giro(0,0,0)
OCT = pi/8


def caras(x, y, r, n=8, giro_=0.):
    """The walls of a regular prism of circumradius r, the first one facing +x. Yields (bearing, wall)."""
    for i in range(n):
        a = giro_+i*tau/n
        yield a, Muro(giro(x,y,a+pi/2),0,r*cos(pi/n))


# --- The cathedral -----------------------------------------------------------------------

group('11  •  Catedral')
W, INT, NAVE, LARGO, CRUZ = 4.1, 2.75, 1.25, 11.8, 7.4
PILARES = 1.75,3.2,4.65,9.75,11.35


def obra(b, name, u=0., v=0.):
    """Draw a part of the church from metres of its own plan."""
    b.vs = [tuple(K*q for q in p) for p in b.vs]
    return b.draw(name,*C(K*u,K*v)[:2],ATRIO,CATEDRAL[2])


def arbotante(b, s, u0, z0, u1, z1, v, t=.17, mat='Arenisca clara', n=6):
    """A flying buttress on side s, rising from the pier at u0 to the wall at u1."""
    rise = z1-z0
    arco = [(u0+(u1-u0)*(1-cos(i*pi/2/n)),z0+rise*sin(i*pi/2/n)) for i in range(n+1)]
    alto = lambda u: z0+.46*rise+.12+(u-u0)/(u1-u0)*(.54*rise+.08)
    for k in (-1,1):
        for (a,c),(e,f) in zip(arco,arco[1:]):
            q = [(s*a,v+k*t/2,c),(s*e,v+k*t/2,f),(s*e,v+k*t/2,alto(e)),(s*a,v+k*t/2,alto(a))]
            b.face(q[::-1] if s*k > 0 else q,mat)
    for (a,c),(e,f) in zip(arco,arco[1:]):
        q = [(s*a,v-t/2,c),(s*a,v+t/2,c),(s*e,v+t/2,f),(s*e,v-t/2,f)]
        b.face(q if s > 0 else q[::-1],mat)
    q = [(s*u0,v-t/2-.03,alto(u0)),(s*u1,v-t/2-.03,alto(u1)),(s*u1,v+t/2+.03,alto(u1)),(s*u0,v+t/2+.03,alto(u0))]
    b.face(q if s < 0 else q[::-1],mat)


b = city_parts()
for ancho,v0,v1,z in ((W,.46,LARGO,2.2),(INT,.48,11.2,3.1)):
    caja(b,P0,-ancho,ancho,v0,v1,-.05,z,'Arenisca','Solería')
    caja(b,P0,-ancho-.07,ancho+.07,v1-.2,v1+.07,z-.14,z+.02,'Arenisca clara')
    for s in (-1,1):
        caja(b,P0,*sorted((s*(ancho-.12),s*(ancho+.07))),v0,v1,z-.14,z+.02,'Arenisca clara')
        if ancho == W:
            for p,q in ((.6,6.05),(8.75,LARGO)):
                balaustrada(b,P0,(s*ancho,p),(s*ancho,q),z+.02,.22,paso=.15,bolas=0)
caja(b,P0,-NAVE,NAVE,.5,LARGO,3.,4.15,'Arenisca',False)
P = giro(0,(LARGO+.4)/2,pi/2)
cubierta(b,P,(LARGO-.4)/2,NAVE,4.15,.42,TEJA[1],0,.1)
caja(b,P0,-W,W,CRUZ-1.3,CRUZ+1.3,1.9,4.05,'Arenisca',False)
cubierta(b,giro(0,CRUZ,0),W,1.3,4.05,.42,TEJA[1],0,.1)
for s in (-1,1):
    # The transept shows a gable with a round window over a side door.
    M = Muro(giro(0,CRUZ,0),W,0,s)
    b.face([M.at(-1.3,4.05),M.at(1.3,4.05),M.at(0,4.47)],'Arenisca')
    M.bloque(b,-1.36,1.36,3.92,4.05,.08,'Arenisca clara')
    for k in (-1,1):
        M.bloque(b,k*1.18-.16,k*1.18+.16,0,4.05,.12,'Arenisca')
        pinaculo(b,*M.at(k*1.18,0,-.05)[:2],4.05,.85,.3)
    vano(b,M,0,2.75,.62,.62,'honey',True,'Arenisca clara',.09,.06,10)
    vano(b,M,0,0,.62,1.15,'timber',True,'Arenisca clara',.1,.08)
    M.bloque(b,-.62,.62,1.38,1.5,.14,'Arenisca clara')
    vano(b,M,0,1.62,.3,.55,'reveal',True,'Arenisca clara',.06,.06)
    figura(b,*M.at(0,0,.04)[:2],1.64,.42)
    for v in PILARES:
        # Two arches, one above the other, lead from the piers to the nave.
        caja(b,P0,*sorted((s*(W-.14),s*(W+.34))),v-.19,v+.19,-.05,2.75,'Arenisca')
        caja(b,P0,*sorted((s*(W-.18),s*(W+.38))),v-.23,v+.23,2.2,2.3,'Arenisca clara')
        pinaculo(b,s*(W+.1),v,2.75,1.05,.36)
        caja(b,P0,*sorted((s*(INT-.12),s*(INT+.16))),v-.15,v+.15,2.2,3.5,'Arenisca')
        pinaculo(b,s*(INT+.02),v,3.5,.7,.27)
        arbotante(b,s,W-.1,2.3,INT+.14,3.0,v)
        arbotante(b,s,INT-.1,3.12,NAVE,3.92,v)
    M, N, O = Muro(P0,W,0,s), Muro(P0,INT,0,s), Muro(P0,NAVE,0,s)
    M.bloque(b,*sorted((s*.5,s*6.1)),0,.26,.06,'Arenisca clara')
    M.bloque(b,*sorted((s*8.7,s*LARGO)),0,.26,.06,'Arenisca clara')
    for v in (1.12,2.48,3.93,5.36,9.22,10.55):
        vano(b,M,s*v,.78,.44,1.05,('cool','honey','smoke')[int(7*v)%3],True,'Arenisca clara',.07,.05)
        vano(b,N,s*v,2.42,.26,.44,'smoke',True,'Arenisca clara',.05,.04)
        vano(b,O,s*v,3.36,.32,.56,('honey','cool')[int(5*v)%2],True,'Arenisca clara',.05,.04)
caja(b,P0,-1.56,1.56,CRUZ-1.56,CRUZ+1.56,3.6,4.7,'Arenisca',False)
caja(b,P0,-1.64,1.64,CRUZ-1.64,CRUZ+1.64,4.62,4.76,'Arenisca clara')
# A low sacristy leans against the choir.
P = giro(5.1,10.1,0)
caja(b,P,-1.,1.1,-1.35,1.6,-.05,1.55,'Arenisca vieja',False)
cubierta(b,dentro(P,.05,.12,pi/2),1.47,1.05,1.55,.42,TEJA[0])
for s in (-.7,.1,.9):
    vano(b,Muro(P,1.1,0,1),s,.55,.24,.44,'amber' if s < 0 else 'cool',False,'Arenisca clara')
obra(b,'Catedral • naves')

b = city_parts()
T = 1.64                                          # the circumradius of the drum
lathe(b,0,CRUZ,[(4.74,T),(5.78,T)],'Arenisca',8,OCT,caps=False)
lathe(b,0,CRUZ,[(5.74,T+.1),(5.83,T+.21),(5.93,T+.21)],'Arenisca clara',8,OCT)
for a,M in caras(0,CRUZ,T):
    vano(b,M,0,4.9,.4,.7,'honey' if abs(a-3*pi/2) < 1 else 'cool',True,'Arenisca clara',.08,.05,8)
    c, s = cos(a+OCT), sin(a+OCT)
    lathe(b,T*c,CRUZ+T*s,[(4.74,.14),(5.76,.14)],'Arenisca clara',6)
    caja(b,giro((T+.02)*c,CRUZ+(T+.02)*s,a+OCT),-.12,.12,-.12,.12,5.92,6.08,'Arenisca clara')
    figura(b,(T+.02)*c,CRUZ+(T+.02)*s,6.08,.54)
bulbo = [(5.92,1.56),(6.2,1.54),(6.46,1.44),(6.7,1.24),(6.9,.98),(7.04,.67),(7.12,.4)]
lathe(b,0,CRUZ,bulbo,'Cúpula',8,OCT)
for i in range(8):
    c, s = cos(OCT+i*pi/4), sin(OCT+i*pi/4)
    for (z0,r0),(z1,r1) in zip(bulbo,bulbo[1:]):
        b.tube((r0*c,CRUZ+r0*s,z0),(r1*c,CRUZ+r1*s,z1),.058,'Arenisca clara',n=5)
lathe(b,0,CRUZ,[(7.08,.46),(7.16,.46),(7.18,.35),(7.54,.35),(7.56,.46),(7.63,.46),(7.71,.32),(7.83,.17),(7.91,.04)],'Arenisca clara',8,OCT)
for a,M in caras(0,CRUZ,.35):
    vano(b,M,0,7.2,.14,.3,'honey',True)
cruz(b,0,CRUZ,7.87,.34)
obra(b,'Catedral • cimborrio')

b = city_parts()
M = Muro(P0,0,0)                                  # the front plane
hueco(b,M,-1.5,1.5,0,4.55,0,2.16,3.62,'Arenisca',.42,n=14)
vano(b,M,0,0,2.16,3.62,None,True,'Arenisca clara',.13,.09,14)
caja(b,P0,-1.5,1.5,.42,.62,-.05,4.55,'Arenisca')
for s in (-1,1):
    b.face([(s*1.5,0,0),(s*1.5,.42,0),(s*1.5,.42,4.55),(s*1.5,0,4.55)][::s],'Arenisca')
b.face([(-1.5,0,4.55),(1.5,0,4.55),(1.5,.42,4.55),(-1.5,.42,4.55)],'Arenisca')
# The portal in the great niche: two orders of columns, a relief, a round window.
F = Muro(giro(0,.42,0),0,0)
vano(b,F,0,0,.66,1.22,'timber',True,'Arenisca clara',.1,.08,8)
for z0,z1,us in ((0,1.42,(.52,.8)),(1.66,2.42,(.5,.74))):
    for s in (-1,1):
        for u in us:
            lathe(b,s*u,.34,[(z0,.075),(z0+.1,.075),(z0+.12,.052),(z1-.1,.046),(z1-.06,.075),(z1,.075)],'Arenisca clara',7)
F.bloque(b,-.96,.96,1.42,1.6,.2,'Arenisca clara')
F.bloque(b,-.88,.88,2.42,2.54,.18,'Arenisca clara')
F.bloque(b,-.36,.36,1.68,2.36,.05,'Arenisca clara')
for u,z,h in ((-.2,1.7,.44),(.2,1.7,.44),(0,1.86,.5)):
    figura(b,u,.32,z,h,'Arenisca')
vano(b,F,0,2.68,.56,.56,'honey',True,'Arenisca clara',.09,.07,12)
M.bloque(b,-1.5,1.5,3.86,4.02,.12,'Arenisca clara')
M.bloque(b,-1.5,1.5,4.45,4.57,.14,'Arenisca clara')
media = [(1.32,4.55),(1.32,4.74),(1.1,4.76),(.98,4.96),(.62,5.03),(.46,5.28),(.2,5.4)]
polygon(b,[(-1.32,4.55)]+media+[(-u,z) for u,z in media[:0:-1]],.02,.34,'Arenisca')
vano(b,Muro(giro(0,.02,0),0,0),0,4.7,.4,.4,'cool',True,'Arenisca clara',.07,.05,10)
cruz(b,0,.2,5.4,.52)
for s in (-1,1):
    x = s*1.58
    lathe(b,x,-.06,[(-.05,.36),(.3,.36),(.34,.31),(4.4,.29)],'Arenisca',8,OCT)
    for z,r in ((1.42,.36),(2.62,.36),(3.86,.37),(4.38,.38)):
        lathe(b,x,-.06,[(z,r),(z+.12,r+.02)],'Arenisca clara',8,OCT)
    pinaculo(b,x,-.06,4.5,1.25,.44)
    # The lower sides, each with its own portal.
    caja(b,P0,*sorted((s*1.5,s*W)),0.,.5,-.05,2.66,'Arenisca')
    M.bloque(b,*sorted((s*1.86,s*(W-.2))),2.42,2.56,.12,'Arenisca clara')
    M.bloque(b,*sorted((s*1.86,s*(W-.2))),0,.26,.05,'Arenisca clara')
    balaustrada(b,P0,(s*1.9,.1),(s*3.86,.1),2.66,.26,paso=.15,bolas=0)
    u = s*2.86
    vano(b,M,u,0,.52,1.,'timber',True,'Arenisca clara',.09,.08,8)
    for k in (-1,1):
        lathe(b,u+k*.45,-.08,[(0,.07),(.1,.07),(.12,.05),(1.08,.045),(1.18,.07)],'Arenisca clara',7)
        lathe(b,u+k*.45,-.08,[(1.32,.06),(1.42,.03),(1.64,.02)],'Arenisca clara',5)
    M.bloque(b,u-.56,u+.56,1.18,1.32,.16,'Arenisca clara')
    polygon(b,[(u-.36,1.32),(u+.36,1.32),(u+.36,1.6),(u+.2,1.7),(u,1.78),(u-.2,1.7),(u-.36,1.6)],-.08,.08,'Arenisca clara')
    vano(b,M,u,1.36,.26,.32,'Arenisca',True,None,o=.09)
    vano(b,M,u,1.94,.34,.34,'cool',True,'Arenisca clara',.07,.05,10)
    lathe(b,s*(W-.02),.02,[(-.05,.3),(2.7,.28),(2.72,.34),(2.84,.34)],'Arenisca',8,OCT)
    pinaculo(b,s*(W-.02),.02,2.84,1.1,.4)
    # Volutes lead from the aisles to the tall middle.
    curva = [(1.62+2.05*t,2.66+1.12*(1-t)**2.1) for t in (0,.12,.25,.4,.56,.74,.9,1.)]
    q = [(s*1.62,2.6),(s*3.67,2.6)]+[(s*u,z) for u,z in curva[::-1]]
    polygon(b,q if s > 0 else q[::-1],.26,.16,'Arenisca clara')
obra(b,'Catedral • fachada')

# The bell tower stands apart: an old plain shaft, a belfry of twin arches and a tiled cap.
TORRE = 5.95,2.2
b = city_parts()
caja(b,P0,-.92,.92,-.92,.92,-.05,3.4,'Arenisca vieja')
for z,o in ((0,.07),(1.2,.05),(2.3,.05),(3.3,.12)):
    caja(b,P0,-.92-o,.92+o,-.92-o,.92+o,z,z+(.3 if z == 0 else .11),'Arenisca clara')
caja(b,P0,-.82,.82,-.82,.82,3.4,5.1,'Arenisca')
caja(b,P0,-.95,.95,-.95,.95,5.02,5.18,'Arenisca clara')
for side in (0,1,-1,2):
    M, N = Muro(P0,.92,.92,side), Muro(P0,.82,.82,side)
    vano(b,M,0,.42 if side else 0,.34,.62 if side else .82,'reveal' if side else 'timber',True,'Arenisca clara',.07,.05)
    vano(b,M,0,1.5,.2,.5,'smoke',True,'Arenisca clara',.05,.04)
    vano(b,M,0,2.56,.34,.5,'reveal',True,'Arenisca clara',.05,.04)
    for k in (-1,1):
        vano(b,N,k*.33,3.62,.4,1.12,'reveal',True,'Arenisca clara',.06,.05,8)
        lathe(b,*N.at(k*.33,0,.02)[:2],[(3.98,.13),(4.06,.11),(4.28,.06),(4.32,.02)],'bronze',7)
        N.bloque(b,k*.75-.075,k*.75+.075,3.4,5.02,.06,'Arenisca clara')
        pinaculo(b,*N.at(k*.8,0,.02)[:2],5.18,.62,.24)
    N.bloque(b,-.05,.05,3.62,4.9,.06,'Arenisca clara')
    balaustrada(b,P0,N.at(-.66,0)[:2],N.at(.66,0)[:2],5.18,.24,paso=.14,bolas=0)
lathe(b,0,0,[(5.1,.62),(5.72,.62),(5.74,.72),(5.82,.72)],'Arenisca',8,OCT)
for a,M in caras(0,0,.62):
    vano(b,M,0,5.24,.17,.38,'honey',True,'Arenisca clara',.04,.03)
franjas = [(5.82,.66),(5.98,.52),(6.12,.42),(6.27,.33),(6.42,.24),(6.57,.16),(6.74,.06)]
for i,((z0,r0),(z1,r1)) in enumerate(zip(franjas,franjas[1:])):
    lathe(b,0,0,[(z0,r0),(z1,r1)],('Azulejo','Azulejo blanco')[i%2],8,OCT,caps=False)
lathe(b,0,0,[(6.7,.05),(6.78,.1),(6.86,.03)],'bronze',7)
cruz(b,0,0,6.84,.3)
obra(b,'Torre de la Catedral',*TORRE)

b = city_parts()
MESETA, ANCHO, GRADA = (-5.3,7.2,-1.9,12.4), 2.5, .25
caja(b,P0,*MESETA,-1.25,0.,'Arenisca vieja','Losa')
caja(b,P0,MESETA[0]-.06,MESETA[1]+.06,MESETA[2]-.06,MESETA[2]+.02,-.12,.012,'Arenisca clara')
n, y = 13, MESETA[2]-.06
for i in range(n):
    caja(b,P0,-ANCHO,ANCHO,y-GRADA*(i+1),y-GRADA*i,-1.2,-ATRIO/K*(i+1)/(n+1),'Losa')
for s in (-1,1):
    for i in range(4):
        # Piers step down beside the flight.
        v = y-GRADA*n*(i+1)/4
        caja(b,P0,*sorted((s*ANCHO,s*(ANCHO+.26))),v,v+GRADA*n/4,-1.2,-ATRIO/K*(i+.2)/4,'Arenisca clara')
        if i%3 == 0:
            bola(b,s*(ANCHO+.13),v+.16,-ATRIO/K*(i+.2)/4,.12)
    balaustrada(b,P0,(s*(ANCHO+.13),y+.06),((MESETA[1] if s > 0 else MESETA[0]),y+.06),0.)
balaustrada(b,P0,(MESETA[1],y+.06),(MESETA[1],MESETA[3]),0.,desde=1)
balaustrada(b,P0,(MESETA[0],y+.06),(MESETA[0],MESETA[3]),0.,desde=1)
obra(b,'Escalinata')
plots.reserve(*C(K*.95,K*5.25)[:2],K*12.5+3.,K*14.3+1.4,CATEDRAL[2],fixed=True)
plots.reserve(*C(0,K*-3.6)[:2],K*5.8,K*3.6,CATEDRAL[2],fixed=True)

# --- The bodegas -------------------------------------------------------------------------

azar = Random(1835)
holz = city_parts()


def bota(b, x, y, z, a, k=.42, tono='Bota'):
    """A sherry butt on its side, its heads across the bearing a."""
    c, s = cos(a), sin(a)
    def aro(t, r, n=10):
        return [(x+k*(t*c-r*cos(j*tau/n)*s),y+k*(t*s+r*cos(j*tau/n)*c),z+k*r*sin(j*tau/n)) for j in range(n)]
    rings(b,[aro(t,r) for t,r in ((-.5,.3),(-.25,.352),(0,.368),(.25,.352),(.5,.3))],tono,False)
    for t in (-.42,-.2,.2,.42):
        r = .368-.27*t*t+.012
        rings(b,[aro(t-.03,r),aro(t+.03,r)],'iron',False)
    b.face(aro(.47,.3),'Tapa')
    b.face(aro(-.47,.3)[::-1],'Tapa')


def criadera(b, P, n, filas, k=.42, hondo=1):
    """Butts stacked in rows, each row lying in the hollows of the one below. The heads face -v."""
    x0, y0, z0 = P(0,0)
    x1, y1, _ = P(0,1)
    a, paso = atan2(y1-y0,x1-x0), .75*k
    for h in range(hondo):
        for j in range(filas):
            for i in range(n-j):
                x, y, z = P((i-(n-1-j)/2)*paso,h*1.06*k,.08+.37*k+j*.64*k)
                bota(b,x,y,z,a,k,'Bota' if azar.random() < .85 else 'Bota clara')
    for v in (.12*k,.88*k):
        caja(b,P,-n*paso/2,n*paso/2,v-.04-.5*k,v+.04-.5*k,-.02,.08,'timber')


group('12  •  La Concha')
R, N = 4.1, 24
b = city_parts()
lathe(b,0,0,[(-.2,R),(1.84,R)],CAL[0],N,pi/N,caps=False)
lathe(b,0,0,[(-.2,R+1.02),(.06,R+1.),(.06,R-.1)],'Losa',N,pi/N,caps=False)
for i,(a,M) in enumerate(caras(0,0,R,N)):
    M.bloque(b,-.53,.53,0,.3,.03,ALBERO)
    M.bloque(b,-.55,.55,1.66,1.8,.07,'white')
    M.bloque(b,.44,.62,0,1.66,.09,CAL[1])
    vano(b,M,-.03,.12,.66,1.36,('honey','amber','honey','curtain')[i%4],True,'Hierro verde',.05,.04,8)
    for k in (-.11,.11):
        M.bloque(b,-.03+k-.014,-.03+k+.014,.12,1.4,.03,'Hierro verde')
    for z in (.5,.95):
        M.bloque(b,-.34,.28,z-.014,z+.014,.03,'Hierro verde')
    if sin(a) < .35 and i%6 != 4:
        for k in (-.27,.24):
            x, y, _ = M.at(k,0,.44)
            bota(b,x,y,.06+.17,a,.44)
techo = [(1.8,R+.34),(1.88,R+.38),(2.36,3.05),(2.72,2.02),(2.98,1.1)]
lathe(b,0,0,[(1.76,R-.05)]+techo,'Zinc claro',N,0,caps=False)
for i in range(N):
    c, s = cos(i*tau/N), sin(i*tau/N)
    for (z0,r0),(z1,r1) in zip(techo[1:],techo[2:]):
        b.tube((r0*c,r0*s,z0+.012),(r1*c,r1*s,z1+.012),.035,'Nervio',n=4)
lathe(b,0,0,[(2.94,1.06),(3.38,1.06)],'honey',N,0,caps=False)
for i in range(N):
    c, s = cos((i+.5)*tau/N), sin((i+.5)*tau/N)
    b.vertical(1.05*c,1.05*s,2.94,3.38,.026,'Hierro verde',n=4)
lathe(b,0,0,[(2.92,1.14),(3.0,1.16),(3.02,1.08)],'Hierro verde',N,0,caps=False)
lathe(b,0,0,[(3.34,1.08),(3.36,1.26),(3.43,1.26),(3.66,.66),(3.82,.14),(4.0,.1),(4.06,.02)],'Zinc claro',N,0,caps=False)
b.draw('La Concha',*CONCHA,0)
plots.reserve(*CONCHA,2*R+1.8,2*R+1.8,0,fixed=True)

group('13  •  Bodegas')


def tapia(b, P, p, q, h=.62, cal=0, teja=0):
    """A white garden wall under a coping of tiles, from p to q on a plan."""
    n = hypot(q[0]-p[0],q[1]-p[1])/2
    Q = dentro(P,(p[0]+q[0])/2,(p[1]+q[1])/2,atan2(q[1]-p[1],q[0]-p[0]))
    caja(b,Q,-n,n,-.06,.06,-.4,h,CAL[cal],False)
    for s in (-1,1):
        b.face([Q(-s*n,-s*.13,h-.03),Q(s*n,-s*.13,h-.03),Q(s*n,0,h+.08),Q(-s*n,0,h+.08)],TEJA[teja])


def muro_bodega(b, M, L, h, zocalo, puertas=(), paso=1.5, alto=0.):
    """A shed wall: coloured plinth, piers, doors and small high windows with esparto blinds. alto is the rise of its gable."""
    M.bloque(b,-L/2,L/2,-.05,.3,.03,zocalo)
    n = max(2,round(L/paso))
    for i in range(n+1) if not alto else (0,n):
        s = -L/2+.09+(L-.18)*i/n
        M.bloque(b,s-.09,s+.09,0,h-.1,.09,CAL[1])
    for i in range(n):
        s = -L/2+L*(i+.5)/n
        if any(abs(s-p) < .75 for p in puertas):
            continue
        vano(b,M,s,h-.72,.3,.4,azar.choice(('smoke','reveal','amber','honey')),False,CAL[2],.04,.03)
        if azar.random() < .62:
            # The blind hangs in front of the grille.
            t = azar.uniform(.16,.34)
            b.face([M.at(s-.17,h-.32-t,.1),M.at(s+.17,h-.32-t,.1),M.at(s+.17,h-.3,.05),M.at(s-.17,h-.3,.05)],'Esparto')
    for p in puertas:
        vano(b,M,p,0,.86,1.24,'Verde bodega',True,zocalo,.1,.05,8)
        M.bloque(b,p-.015,p+.015,.02,1.2,.02,'2a4a3a')
    if alto:
        vano(b,M,0,h+.24*alto,.4,.4,'honey',True,zocalo,.07,.05,10)


def nave(b, u, v, largo, ancho, h, alza, teja=0, eje='v', cal=0, zocalo=ALBERO, lados=(), puertas=(0.,), remates=(1,-1)):
    """A shed at (u, v) of the lane's own axes, its ridge along the lane or across it. lados lists the long walls in view."""
    x, d, _ = B(u,v)
    a, A, q = CALLEJA[2]+(pi/2 if eje == 'v' else 0.), largo/2, ancho/2
    P = giro(x,d,a)
    tejas = LADERA if eje == 'v' else TEJA
    caja(b,P,-A,A,-q,q,-.3,h,CAL[cal],False)
    cubierta(b,P,A,q,h,alza,tejas[teja],0,.05)
    for s in (1,-1):
        b.face([P(s*A,-s*q,h),P(s*A,s*q,h),P(s*A,0,h+alza)],CAL[cal])
        for k in (1,-1) if s in remates else ():
            # A whitewashed coping runs up the gable.
            p, t, w = (k*(q+.08),h-.06), (0.,h+alza+.02), .13
            punta = A+.07+.003*teja
            for o in (0,1):
                e = s*(punta-o*2*w)
                b.face([P(e,p[0],p[1]-.03),P(e,p[0],p[1]+.09),P(e,t[0],t[1]+.09),P(e,t[0],t[1]-.03)][::(1 if (s*k > 0) == (o == 0) else -1)],CAL[0])
            e0, e1 = sorted((s*punta,s*(punta-2*w)))
            q4 = [P(e0,p[0],p[1]+.09),P(e1,p[0],p[1]+.09),P(e1,t[0],t[1]+.09),P(e0,t[0],t[1]+.09)]
            b.face(q4 if k < 0 else q4[::-1],CAL[0])
    if eje == 'v':
        muro_bodega(b,Muro(P,A,q,-1),ancho,h,zocalo,puertas,1.3,alza)
    for lado in lados:
        muro_bodega(b,Muro(P,A,q,lado),largo,h,zocalo,puertas if eje == 'u' else ())
    # Rows bedded in mortar divide the slopes. Between them lie roof lights, vents and patches of newer tiles.
    pend = alza/q
    def tejado(i, j, k, o=0.):
        return P(i,k*j,h+alza-j*pend+o)
    def lamina(k, i0, i1, j0, j1, o, mat):
        e = [(i0,j0),(i1,j0),(i1,j1),(i0,j1)]
        b.face([tejado(*r,k,o) for r in (e if k < 0 else e[::-1])],mat)
        return e
    tramos = max(3,round(largo/2.1))
    for k in (1,-1):
        for i in range(1,tramos):
            u0 = -A+largo*i/tramos
            for w in (-.04,.04):
                e = [tejado(u0+w,.05,k),tejado(u0,.05,k,.035),tejado(u0,q+.03,k,.035),tejado(u0+w,q+.03,k)]
                b.face(e if (w > 0) == (k < 0) else e[::-1],tejas[(1,4,0,1,1)[teja]])
        celdas = [(i,j) for i in range(tramos) for j in (0,1)]
        azar.shuffle(celdas)
        for n,(i,j) in enumerate(celdas[:round(.66*tramos)]):
            u0, l = -A+largo*(i+azar.uniform(.4,.6))/tramos, azar.uniform(.2,.52)
            j0 = .16+j*.48*q
            if n%4 == 0:
                e = lamina(k,u0-.2,u0+.2,j0+.1,j0+.1+.3*q,.08,azar.choice(('cool','cool','cool','honey')))
                for r,t in zip(e,e[1:]+e[:1]):
                    b.face([tejado(*r,k),tejado(*t,k),tejado(*t,k,.08),tejado(*r,k,.08)][::1 if k < 0 else -1],'white')
            elif n%4 == 1 and j == 0:
                Q = dentro(P,u0,k*.5,0,h+alza-.5*pend)
                caja(b,Q,-.13,.13,-.13,.13,-.2,.42,CAL[0])
                cubierta(b,Q,.13,.13,.42,.12,TEJA[teja],None,.05,None)
            else:
                j1 = min(q-.04,j0+azar.uniform(.3,.8)*q)
                lamina(k,u0-l,u0+l,j0,j1,.006,tejas[(1,0,0,0,1)[teja] if azar.random() < .7 else 2])
    plots.reserve(x,d,largo,ancho,a,fixed=True)
    return P


b = city_parts()
# Two ranks of sheds side by side. One in each rank is shorter and leaves a patio between white walls.
for i,u in enumerate((-3.,-7.2,-11.4,-15.6,-19.8,-24.)):
    v, largo = (-16.9,8.6) if i == 2 else (-20.4,15.6)
    nave(b,u,v,largo,4.2,1.9,1.1,(0,1,2,4,0,3)[i],'v',0,(ALBERO,ALBERO,ALMAGRA,ALBERO,ALMAGRA,ALBERO)[i],(0,) if i in (0,3) else ())
for i,u in enumerate((-3.2,-7.8,-12.4,-17.)):
    v, largo = (-46.65,14.5) if i == 1 else (-42.4,23.)
    nave(b,u,v,largo,4.6,1.9,1.16,(4,3,1,0)[i],'v',0,(ALMAGRA,ALBERO,ALMAGRA,ALBERO)[i],(0,) if i in (0,2) else ())
for v,teja in ((-4.4,3),(-8.6,1)):
    nave(b,-6.4,v,10.8,4.2,1.8,1.05,teja,'u',0,ALBERO,(0,) if v < -8 else (),(-3.4,2.))
nave(b,-18.6,-5.2,11.,4.6,1.7,1.05,2,'u',0,ALMAGRA,(0,),(-2.6,))
nave(b,-18.6,-9.8,11.,4.6,1.7,1.05,0,'u',0,ALMAGRA,(0,),(1.4,))
nave(b,3.1,-20.4,13.6,4.4,1.8,1.1,1,'v',0,ALBERO,(2,0))
nave(b,3.2,-43.4,21.,4.6,1.9,1.15,0,'v',0,ALBERO,(2,0))
for i,u in enumerate((17.4,22.)):
    nave(b,u,-18.6,17.2,4.6,1.9,1.12,(1,2)[i],'v',0,(ALMAGRA,ALBERO)[i],(2,) if i == 0 else ())
nave(b,14.4,-31.2,16.,4.4,1.8,1.05,3,'u',0,ALBERO,(0,),(-4.,3.6))
b.draw('Bodegas',0,0,0)

# The walls towards the street, and the gate at the end of the lane.
b = city_parts()
tapia(b,B,(-29,-.35),(-1.05,-.35),.95)
tapia(b,B,(1.05,-.35),(24.,-.35),.95)
P = giro(*B(0,-.35)[:2],CALLEJA[2])
M = Muro(P,1.05,.16)
hueco(b,M,-1.05,1.05,0,1.95,0,1.22,1.55,CAL[0],.32)
hueco(b,Muro(P,1.05,.16,2),-1.05,1.05,0,1.95,0,1.22,1.55,CAL[0],0.)
vano(b,M,0,0,1.22,1.55,None,True,ALBERO,.1,.04,10)
for s in (-1,1):
    b.face([P(s*1.05,-s*.16,0),P(s*1.05,s*.16,0),P(s*1.05,s*.16,1.95),P(s*1.05,-s*.16,1.95)],CAL[0])
    caja(b,P,*sorted((s*.6,s*.64)),.16,.72,.04,1.2,'Verde bodega')
cubierta(b,P,1.05,.16,1.95,.22,TEJA[3],0,.1)
b.draw('Portada de la calleja',0,0,0)

# The lane: setts between white walls, a trellis of vines overhead with gaps of light.
b = city_parts()
caja(b,B,-.92,.92,-54.,-.2,-.2,.03,'Adoquín')
caja(b,B,-.07,.07,-54.,-.4,-.1,.036,'Losa')
for v in steps(-53,-1.6,1.3):
    b.tube(B(-.94,v,1.72),B(.94,v,1.72),.022,'timber',n=4)
for u in (-.55,0,.55):
    b.tube(B(u,-53,1.735),B(u,-1.6,1.735),.009,'iron',n=3)
b.draw('Calleja • parral',0,0,0)
leaves.palette += [foliage('Leaf '+h,h) for h in
                   ('21382b','3c5c3b','4a6a31','6f8a38','97a84e','b39a5c','9478bb','b192d2','d5bfe8','e88a2a',
                    '4f7a2a','7fa23a','b5c456','c93a86','e06aa6','27452c','3d6636','f4efe4')]
CIPRES, PALMA, JACARANDA, NARANJA, PARRA, BUGANVILLA, NARANJO = (5,6),(7,8,9,10),(11,12,13),14,(15,16,17),(18,19),(20,21,2)
verde = Random(77)


def parra(P, u0, u1, v0, v1, z, n, hueco_=.0):
    """Vine leaves lying on a trellis, with a few shoots that hang through it."""
    x, d, h = P((u0+u1)/2,(v0+v1)/2,z)
    span = TreeSpan(x,d,h,leaves)
    for _ in range(n):
        u, v = verde.uniform(u0,u1), verde.uniform(v0,v1)
        if sin(1.9*v+.7)+.5*sin(4.3*v+2*u) > 1.3-hueco_:
            continue
        t, k = verde.uniform(0,tau), verde.uniform(.09,.16)
        c, e, f = xyz(*P(u,v,z+verde.uniform(0,.13))), xyz(cos(t),sin(t),0)*k, xyz(-sin(t),cos(t),0)*k*.8
        leaves.face([c-e,c-f+up*verde.uniform(-.03,.05),c+e*1.1,c+f+up*verde.uniform(-.03,.05)],verde.choice((15,16,16,16,17,17)))
    span.finish()


for v in (-53.,-50.5,-48.,-45.5,-43.,-40.5,-38.,-35.5,-33.6,-26.6,-24.1,-21.6,-19.1,-16.6,-14.1,-10.2,-7.7,-5.2):
    parra(B,-1.02,1.02,v,v+2.5,1.76,185)
    for s in (-1,1):
        if verde.random() < .8:
            p = v+verde.uniform(.3,2.2)
            holz.tube(B(s*.84,p,-.05),B(s*.8,p+.05,1.0),.035,'Bark',.026,n=5)
            holz.tube(B(s*.8,p+.05,1.0),B(s*.5,p+.1,1.74),.026,'Bark',.016,n=5)

# Casks stand along the lane, and a few people walk in its shade.
b = city_parts()
for v,s in ((-3.2,-1),(-6.4,1),(-7.1,1),(-11.4,-1),(-14.6,1),(-29.2,-1),(-29.9,-1),(-30.6,1),(-34.5,-1),(-38.,1)):
    x, y, _ = B(s*.72,v)
    lathe(b,x,y,[(.03,.12),(.12,.145),(.24,.15),(.36,.145),(.45,.12)],'Bota',10,caps=False)
    lathe(b,x,y,[(.43,.12),(.435,.0)],'Tapa',10,caps=False)
    for z in (.1,.37):
        lathe(b,x,y,[(z,.15),(z+.03,.152)],'iron',10,caps=False)

# The yard with the stacks of the solera, the cooper's shed and a waiting visitors' train.
PATIO = 5.4,15.,-28.8,-10.9
caja(b,B,*PATIO,-.2,.02,'Albero')
caja(b,B,5.4,15.,-19.6,-18.4,-.1,.032,'Adoquín')
for u,v,n,filas,hondo in ((7.6,-12.6,10,4,2),(12.,-12.4,11,3,2),(7.4,-15.6,9,3,1),(12.6,-16.,8,4,1),(8.,-22.4,10,3,2),(8.4,-26.2,9,4,1)):
    x, y, _ = B(u,v)
    criadera(b,giro(x,y,CALLEJA[2]),n,filas,.42,hondo)
for i in range(26):
    u, v = (azar.uniform(10.9,14.6),azar.uniform(-27.,-23.6)) if i < 17 else (azar.uniform(5.8,14.),azar.uniform(-18.1,-17.))
    x, y, _ = B(u,v)
    if plots.reserve(x,y,.34,.34):
        lathe(b,x,y,[(.02,.13),(.12,.16),(.24,.166),(.36,.16),(.46,.13)],azar.choice(('Bota','Bota clara')),10,caps=False)
        lathe(b,x,y,[(.445,.13),(.45,.0)],'Tapa',10,caps=False)
        lathe(b,x,y,[(.33,.166),(.37,.165)],'iron',10,caps=False)
P = giro(*B(12.9,-21.6)[:2],CALLEJA[2])
for u in (-1.7,0,1.7):
    for v in (-.8,.8):
        caja(b,P,u-.06,u+.06,v-.06,v+.06,0,1.1,'timber')
cubierta(b,P,1.9,.95,1.1,.5,TEJA[2],0,.1)
for u in (-1.2,-.7,-.2):
    lathe(b,*P(u,.1)[:2],[(.02,.13),(.24,.166),(.46,.13)],'Bota clara',10)
lathe(b,*P(.9,0)[:2],[(.02,.16),(.16,.2),(.18,.14)],'iron',9)
lathe(b,*P(.9,0)[:2],[(.18,.13),(.3,.07),(.38,.01)],'amber',7)
for u0,u1,v0,v1 in ((-10.05,-5.55,-39.35,-28.25),(-13.45,-9.35,-30.85,-21.25)):
    caja(b,B,u0,u1,v0,v1,-.2,.02,'Albero')
for u,v in ((-7.9,-33.4),(-11.6,-25.6)):
    x, y, _ = B(u,v)
    lathe(b,x,y,[(0,.36),(.34,.34),(.36,.4),(.42,.4),(.42,.27),(.2,.26)],CAL[0],12,caps=False)
    lathe(b,x,y,[(.2,.26),(.21,.0)],'Vidrio negro',12,caps=False)
    for s in (-1,1):
        b.vertical(x+s*.33,y,.4,1.05,.018,'iron',n=5)
    b.tube((x-.33,y,1.05),(x+.33,y,1.05),.018,'iron',n=5)
    lathe(b,x,y,[(.93,.03),(.97,.06),(1.01,.06),(1.05,.03)],'iron',7)
for u,v in ((-6.0,-29.),(-6.35,-28.7),(-5.95,-29.5),(-9.7,-29.2),(-9.75,-22.),(-10.1,-21.7),(-13.1,-24.),(-13.1,-24.45)):
    x, y, _ = B(u,v)
    lathe(b,x,y,[(.02,.13),(.12,.16),(.24,.166),(.36,.16),(.46,.13)],azar.choice(('Bota','Bota clara')),10,caps=False)
    lathe(b,x,y,[(.445,.13),(.45,.0)],'Tapa',10,caps=False)
    lathe(b,x,y,[(.33,.166),(.37,.165)],'iron',10,caps=False)
b.draw('Patio de las criaderas',0,0,0)
b = city_parts()
P = giro(*B(9.9,-19.)[:2],CALLEJA[2]+pi)
for i in range(4):
    Q = dentro(P,-1.02*i,0)
    if i == 0:
        caja(b,Q,-.32,.4,-.2,.2,.1,.36,'Rojo vivo')
        caja(b,Q,-.32,.02,-.18,.18,.36,.62,'cool')
        caja(b,Q,-.36,.06,-.22,.22,.62,.68,'white')
        lathe(b,*Q(.28,0)[:2],[(.36,.04),(.5,.05),(.52,.03)],'iron',8)
    else:
        caja(b,Q,-.42,.42,-.2,.2,.1,.27,'Rojo vivo')
        caja(b,Q,-.46,.46,-.24,.24,.64,.7,'white')
        for u in (-.4,0,.4):
            for v in (-.18,.18):
                caja(b,Q,u-.015,u+.015,v-.015,v+.015,.27,.64,'white',False)
        for u in (-.2,.2):
            caja(b,Q,u-.03,u+.03,-.17,.17,.27,.44,'timber')
    for u in (-.25,.25):
        b.tube(Q(u,-.215,.1),Q(u,.215,.1),.09,'iron',n=9)
b.draw('Trenecito',0,0,0)

# The weathervane: a bottle in a red jacket and a Cordobés hat, with a guitar. It carries no lettering.
VELETA = B(-3.2,-4.4)[:2]
b = city_parts()
E = 1.36
b.vertical(0,0,-1.3,.2,.055,'iron',.045,n=8)
lathe(b,0,0,[(-1.24,.2),(-1.1,.1),(-1.0,.07)],'iron',8)
b.tube((-1.05,0,-.12),(.95,0,-.12),.032,'bronze',n=6)
polygon(b,[(.86,-.3),(1.24,-.12),(.86,.06)],-.02,.04,'bronze')
for cola in ((-1.3,-.34),(-.86,-.12),(-1.14,-.12)),((-.86,-.12),(-1.3,.1),(-1.14,-.12)):
    polygon(b,cola,-.02,.04,'bronze')
lathe(b,0,0,[(.1,.31),(.16,.35),(1.12,.35),(1.34,.29),(1.5,.16),(1.56,.125),(1.96,.115)],'Vidrio negro',16)
def chaqueta(perfil, a0, a1, mat, n=14):
    """Cloth round the bottle, open between the two bearings."""
    for (z0,r0),(z1,r1) in zip(perfil,perfil[1:]):
        for i in range(n):
            p, q = (a0+(a1-a0)*k/n for k in (i,i+1))
            b.face([(r0*cos(p),r0*sin(p),z0),(r0*cos(q),r0*sin(q),z0),(r1*cos(q),r1*sin(q),z1),(r1*cos(p),r1*sin(p),z1)],mat)
chaqueta([(.62,.39),(.66,.405),(1.12,.405),(1.34,.345),(1.45,.24)],-pi/2+.42,3*pi/2-.42,'Rojo vivo')
chaqueta([(.6,.4),(.68,.415)],-pi/2+.42,3*pi/2-.42,'honey')
chaqueta([(.36,.362),(.56,.366)],0,tau,'Rojo vivo',16)
chaqueta([(.84,.36),(1.0,.36)],-pi/2-.4,-pi/2+.4,'white',6)
for s,puntos in ((-1,((-.33,0,1.27),(-.66,-.02,.98),(-.4,-.3,.7))),(1,((.33,0,1.27),(.68,-.08,1.02),(.4,-.42,.92)))):
    for p,q in zip(puntos,puntos[1:]):
        b.tube(p,q,.1,'Rojo vivo',.085,n=7)
    b.tube(puntos[-1],tuple(q+.07*(k == 0)*-s for k,q in enumerate(puntos[-1])),.075,'ebad87',.05,n=6)
lathe(b,0,0,[(1.93,.56),(1.97,.6),(2.03,.61),(2.04,.3)],'Rojo vivo',22)
lathe(b,0,0,[(2.0,.3),(2.1,.3)],'iron',18)
lathe(b,0,0,[(2.1,.295),(2.34,.27),(2.36,.24)],'Rojo vivo',18)
c, s = cos(.62), sin(.62)
guitarra = [(.2*sin(t)*(1+.26*cos(2*t)-.1*cos(t)),.36*cos(t)) for t in (i*tau/20 for i in range(20))]
def girada(q): return [(.5+u*c-v*s,.62+u*s+v*c) for u,v in q]
polygon(b,girada(guitarra[::-1]),-.56,.1,'Tapa')
polygon(b,girada([(.07*cos(i*tau/10),.06+.07*sin(i*tau/10)) for i in range(10)]),-.572,.02,'iron')
polygon(b,girada([(-.03,.3),(.03,.3),(.03,.86),(-.03,.86)]),-.55,.06,'timber')
b.vs = [tuple(E*q for q in p) for p in b.vs]
b.draw('Veleta',*VELETA,2.85+1.24*E,.14)

# --- The Alcázar -------------------------------------------------------------------------

group('14  •  Alcázar')
ADARVE = 2.72                                    # the level of the wall walk


def lienzo(b, p, q, z=ADARVE, fuera=-1):
    """A rammed-earth wall between two corners, merlons on its outer edge."""
    n = hypot(q[0]-p[0],q[1]-p[1])
    a = atan2(q[1]-p[1],q[0]-p[0])
    P = giro((p[0]+q[0])/2,(p[1]+q[1])/2,a)
    caja(b,P,-n/2,n/2,-.2,.2,-.3,z,'Tapial','Solería')
    caja(b,P,-n/2,n/2,*sorted((fuera*.2,fuera*.26)),z-.12,z-.04,'Tapial claro')
    caja(b,P,-n/2,n/2,*sorted((fuera*.2,fuera*.1)),z,z+.14,'Tapial')
    for u in steps(-n/2+.2,n/2-.2,.38):
        almena(b,*P(u,fuera*.15)[:2],z+.14,a,'Tapial',.19,.094,.13)
    return P, n


def torreon(b, P, a, q, z0, z1, mat='Tapial', huecos=()):
    """A square tower with a string course and merlons all round."""
    caja(b,P,-a,a,-q,q,z0,z1,mat,'Solería')
    caja(b,P,-a-.05,a+.05,-q-.05,q+.05,z1-.22,z1-.12,'Tapial claro')
    x0, y0, _ = P(0,0)
    x1, y1, _ = P(1,0)
    t = atan2(y1-y0,x1-x0)
    for u0,v0,u1,v1,r in ((-a,-q,a,-q,0),(a,-q,a,q,pi/2),(a,q,-a,q,0),(-a,q,-a,-q,pi/2)):
        n = max(2,round(hypot(u1-u0,v1-v0)/.36))
        for i in range(n):
            k = (i+.5)/n
            u, v = u0+(u1-u0)*k, v0+(v1-v0)*k
            almena(b,*P(u*(1-.06/a) if r else u,v*(1-.06/q) if not r else v)[:2],z1,t+r,mat,.18,.1,.16)
    for lado,s,z,w,h in huecos:
        vano(b,Muro(P,a,q,lado),s,z,w,h,'reveal',True,'Ladrillo',.05,.03)


b = city_parts()
SO, L1 = lienzo(b,TORRE_O,TORRE_S)
SE, L2 = lienzo(b,TORRE_S,TORRE_E)
lienzo(b,TORRE_E,TORRE_N)
lienzo(b,TORRE_N,TORRE_O)
torreon(b,giro(*TORRE_O,-.3835),.82,.82,-.3,3.75,'Tapial',((0,0,2.3,.26,.5),(1,0,2.3,.26,.5)))
torreon(b,giro(*TORRE_N,-.3835),.8,.8,0,3.7)
torreon(b,giro(*TORRE_E,.71),.85,.85,0,3.8,'Tapial',((0,0,2.4,.26,.5),(-1,0,2.4,.26,.5)))
for P,u,z in ((SO,-.35,3.2),(SO,2.35,3.35),(SE,-1.9,3.3),(SE,2.3,3.45)):
    torreon(b,dentro(P,u,-.3),.62,.52,-.3,z,'Tapial',((0,0,1.9,.2,.42),))
# The gate: a pointed horseshoe arch in a brick frame.
M = Muro(SO,L1/2,.2)
g = -2.35
M.bloque(b,g-.62,g+.62,0,2.35,.14,'Ladrillo')
G = Muro(dentro(SO,0,-.14),L1/2,.2)
vano(b,G,g,.35,.74,1.36,'reveal',True,'Tapial claro',.12,.05,10)
G.bloque(b,g-.6,g+.6,1.98,2.06,.05,'Tapial claro')
# The octagonal tower.
lathe(b,*TORRE_S,[(-.3,1.36),(.5,1.27),(3.7,1.2)],'Tapial',8,OCT-.38)
lathe(b,*TORRE_S,[(3.55,1.26),(3.7,1.3)],'Ladrillo',8,OCT-.38)
lathe(b,*TORRE_S,[(3.7,1.2),(4.5,1.2)],'Tapial',8,OCT-.38)
lathe(b,*TORRE_S,[(4.34,1.26),(4.44,1.27)],'Tapial claro',8,OCT-.38)
for a,M in caras(*TORRE_S,1.2,8,-.38):
    vano(b,M,0,3.82,.2,.42,'reveal',True,'Ladrillo',.05,.03)
    for s in (-.25,.12):
        almena(b,*M.at(s,0,-.07)[:2],4.5,a+pi/2,'Tapial',.19,.1,.17)
b.vertical(*TORRE_S,4.5,6.35,.022,'joinery',.014,n=5)
b.draw('Alcázar • murallas',0,0,0)

b = city_parts()
# The palace of the Villavicencio with its tower, where the camera obscura is.
P = Z(4.1,8.4)[:2]
P = giro(*P,-.3835,.7)
caja(b,P,-2.7,2.7,-1.5,1.5,-.2,3.35,CAL[3],False)
cubierta(b,P,2.7,1.5,3.35,.68,TEJA[0])
caja(b,P,-2.78,2.78,-1.58,1.58,3.2,3.32,'Arenisca clara')
for lado,L in ((0,5.4),(-1,3.),(1,3.)):
    M = Muro(P,2.7,1.5,lado)
    M.bloque(b,-L/2,L/2,1.55,1.63,.05,'Arenisca clara')
    for i in range(round(L/.75)):
        s = ((i+.5)/round(L/.75)-.5)*L
        for z,h in ((.7,.5),(1.8,.62),(2.66,.36)):
            vano(b,M,s,z,.28,h,azar.choice(GLAS),z > 2.6,'Arenisca clara',.06,.04)
Q = dentro(P,1.75,.35)
caja(b,Q,-.72,.72,-.72,.72,3.,4.95,CAL[3],False)
caja(b,Q,-.8,.8,-.8,.8,4.84,4.95,'Arenisca clara')
cubierta(b,Q,.72,.72,4.95,.46,TEJA[1],None,.12,None)
lathe(b,*Q(0,0)[:2],[(5.98,.2),(6.28,.2),(6.34,.24),(6.5,.03)],'white',8)
for lado in (0,1,-1):
    M = Muro(Q,.72,.72,lado)
    for s in (-.34,0,.34):
        vano(b,M,s,4.2,.2,.46,'honey',True,'Arenisca clara',.04,.04)
# The mosque: brick, an octagon under a dome, a short minaret.
P = giro(*Z(2.5,3.3)[:2],-.3835,.7)
caja(b,P,-1.25,1.25,-1.25,1.25,-.2,1.75,'Ladrillo','Solería')
caja(b,P,-1.32,1.32,-1.32,1.32,1.66,1.78,'Tapial claro')
x, y, _ = P(0,0)
lathe(b,x,y,[(2.45,1.12),(3.05,1.12)],'Ladrillo',8,OCT-.38)
lathe(b,x,y,[(3.02,1.2),(3.1,1.22),(3.42,1.02),(3.72,.68),(3.92,.32),(4.,.06)],TEJA[1],8,OCT-.38)
lathe(b,x,y,[(3.98,.07),(4.1,.1),(4.2,.02)],'bronze',7)
for _,M in caras(x,y,1.12,8,-.38):
    vano(b,M,0,2.58,.24,.36,'honey',True,'Tapial claro',.05,.03)
Q = dentro(P,-1.5,1.4)
caja(b,Q,-.42,.42,-.42,.42,-.2,3.3,'Ladrillo')
caja(b,Q,-.47,.47,-.47,.47,3.2,3.32,'Tapial claro')
caja(b,Q,-.27,.27,-.27,.27,3.3,3.75,'Ladrillo',False)
cubierta(b,Q,.27,.27,3.75,.3,TEJA[1],None,.07,None)
for lado in (0,1,-1):
    vano(b,Muro(Q,.42,.42,lado),0,2.4,.26,.5,'reveal',True,'Tapial claro',.05,.03)
# The mill, the baths and the pavilion in the garden.
for u,v,w,l,h,t in ((6.6,12.2,2.6,1.7,1.7,2),(10.6,9.6,1.7,1.7,1.6,1),(8.2,3.4,1.6,1.3,1.5,0)):
    P = giro(*Z(u,v)[:2],-.3835,.7)
    caja(b,P,-w/2,w/2,-l/2,l/2,-.2,h,CAL[1],False)
    cubierta(b,P,w/2,l/2,h,.42,TEJA[t])
    for s in (-.3,.3):
        vano(b,Muro(P,w/2,l/2),s*w,.5,.2,.4,'amber',True,'Ladrillo')
b.draw('Alcázar • palacio y mezquita',0,0,0)
jardin = city_parts()
for u0,u1,v0,v1 in ((.6,8.4,.6,1.9),(4.6,8.4,1.9,6.4),(7.2,13.,6.6,10.4)):
    jardin.face([(*Z(u,v)[:2],.79) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'Pradera')
for p,q in ((Z(4.4,4.6),(17.6,17.6)),((20.4,1.6),(8.6,8.6))):
    plots.reserve(p[0],p[1],q[0]*.6,q[1]*.86,-.3835,fixed=True)

# --- Streets and squares -----------------------------------------------------------------

group('15  •  Calles')


def banda(b, senda, estaciones, seccion, mat, z=0.):
    """A ribbon along a path: seccion lists (offset, height), from the left bank to the right one."""
    filas = [[(*senda.at(s,u)[:2],) for u,_ in seccion] for s in estaciones]
    filas = [[(x,d,suelo(x,d)+z+h) for (x,d),(_,h) in zip(f,seccion)] for f in filas]
    for f,g in zip(filas,filas[1:]):
        for p,q,r,t in zip(f,f[1:],g[1:],g):
            b.face([p,q,r,t],mat)


b = city_parts()
tramo = steps(CALLE.station(-31),CALLE.station(27),.9)
banda(b,CALLE,tramo,[(-.98,.03),(.98,.03)],'Asfalto')
for s in (-1,1):
    e = [(s*.98,.03),(s*.98,.1),(s*1.55,.1),(s*1.55,-.05)]
    banda(b,CALLE,tramo,e if s > 0 else e[::-1],'Losa')
sube = steps(0,CUESTA.length,.8)
banda(b,CUESTA,sube,[(-.8,.035),(.8,.035)],'Adoquín')
for s in (-1,1):
    e = [(s*.8,.035),(s*.8,.09),(s*1.15,.09),(s*1.15,-.05)]
    banda(b,CUESTA,sube,e if s > 0 else e[::-1],'Losa')
for s in steps(CALLE.station(-30),CALLE.station(26),1.1):
    x, d, h = CALLE.at(s)
    P = giro(x,d,h,.036)
    b.face([P(-.22,-.016),P(.22,-.016),P(.22,.016),P(-.22,.016)],'white')
for x0 in (-6.4,3.1):
    s = CALLE.station(x0)
    for i in range(7):
        x, d, h = CALLE.at(s,-.8+i*.267)
        P = giro(x,d,h,.038)
        b.face([P(-.34,-.07),P(.34,-.07),P(.34,.07),P(-.34,.07)],'white')
b.draw('Calzada',0,0,0)

# The Alameda Vieja below the walls: ochre earth, palms, a bandstand.
muro_sur = lambda x: TORRE_O[1]-(x-TORRE_O[0])*.4036 if x < TORRE_S[0] else TORRE_S[1]+(x-TORRE_S[0])*.8505
acera = lambda x: CALLE.at(CALLE.station(x),-1.55)[1]
b = city_parts()
xs = steps(7.9,24.4,.75)
for x0,x1 in zip(xs,xs[1:]):
    for i in range(4):
        q = []
        for x,t in ((x0,i/4),(x1,i/4),(x1,(i+1)/4),(x0,(i+1)/4)):
            d = acera(x)+(min(muro_sur(x)-.1,-4.4)-acera(x))*t
            q.append((x,d,suelo(x,d)+.03))
        b.face(q,'Albero')
QUIOSCO = 19.4,-8.6
x, d = QUIOSCO
z = suelo(x,d)
lathe(b,x,d,[(z-.1,1.12),(z+.34,1.08),(z+.36,1.14),(z+.42,1.14)],'Arenisca clara',8,OCT)
for i in range(8):
    c, s = cos(OCT+i*pi/4), sin(OCT+i*pi/4)
    b.vertical(x+.98*c,d+.98*s,z+.42,z+1.5,.035,'Hierro verde',n=6)
    p, q = ((x+.98*cos(OCT+j*pi/4),d+.98*sin(OCT+j*pi/4)) for j in (i,i+1))
    for h in (.5,.72):
        b.tube((*p,z+h),(*q,z+h),.014,'Hierro verde',n=4)
lathe(b,x,d,[(z+1.48,1.1),(z+1.54,1.24),(z+1.6,1.22),(z+1.92,.62),(z+2.06,.24),(z+2.2,.2),(z+2.26,.24),(z+2.42,.02)],'Verde bodega',8,OCT)
plots.reserve(x,d,2.6,2.6,0,fixed=True)


def banco(b, x, d, a, z=None):
    P = giro(x,d,a,suelo(x,d)+.03 if z is None else z)
    caja(b,P,-.3,.3,-.09,.09,.14,.18,'timber')
    b.face([P(-.3,.09,.2),P(.3,.09,.2),P(.3,.13,.4),P(-.3,.13,.4)],'timber')
    for u in (-.24,.24):
        caja(b,P,u-.02,u+.02,-.08,.08,0,.14,'iron')


for x in steps(9.,17.6,1.7):
    d = (acera(x)+muro_sur(x))/2+.1
    banco(b,x,d-.55,-.35)
for x,d,a in ((17.7,-7.6,1.2),(21.4,-9.2,-1.1),(18.6,-10.3,-.2),(20.6,-6.6,2.9)):
    banco(b,x,d,a)
b.draw('Alameda Vieja',0,0,0)

# The founder of the bodega stands with a cask at the foot of the terrace.
b = city_parts()
P = giro(*C(5.2,-3.9)[:2],-.3)
for a,z0,z1 in ((.62,0,.1),(.5,.1,.2),(.32,.2,1.),(.38,.96,1.06)):
    caja(b,P,-a,a,-a,a,z0,z1,'Arenisca clara')
x, y, _ = P(-.06,0)
lathe(b,x,y,[(1.06,.13),(1.3,.1),(1.52,.14),(1.6,.05)],'bronze',8)
lathe(b,x,y,[(1.59,.05),(1.68,.07),(1.76,.03)],'bronze',7)
x, y, _ = P(.2,.02)
lathe(b,x,y,[(1.06,.09),(1.16,.11),(1.26,.09)],'bronze',9)
b.draw('Monumento al bodeguero',0,0,0)


# --- The houses of the old town ----------------------------------------------------------

group('16  •  Barrio de San Juan')
ROPA = ('f4efe6','e9e2d4','8fb3cf','d8575a','f0c45a','a9c6a0')
FLORES = ('d8375a','e23c34','e8587a','f0a13a','c93a86')


class Barrio:
    """The houses of a quarter in one object: whitewash above a coloured plinth, under tiles or a terrace."""
    def __init__(self, name, seed):
        self.name, self.r, self.b = name, Random(seed), city_parts()

    def casa(self, x, d, w, t, rot, n, *, libre=False, plana=None, cal=None):
        r, b = self.r, self.b
        rot = (rot+pi/2)%pi-pi/2
        if not libre and (abs(x) > lens.reach(d)+2.2 or not plots.fits(x,d,w-.2,t-.2,rot)):
            return False
        plots.reserve(x,d,w-.1,t-.1,rot,fixed=True)
        a, q, s = w/2, t/2, .56*r.uniform(.94,1.08)
        P = giro(x,d,rot)
        P = giro(x,d,rot,min(suelo(*P(u,v)[:2]) for u in (-a,a) for v in (-q,q)))
        h = n*s+.12
        cal = cal or r.choices(CAL,(9,6,3,1.3,.6))[0]
        zocalo = r.choice((ALBERO,ALBERO,ALMAGRA,GRIS))
        cerco = r.choice((ALBERO,'white','white','Arenisca clara',CAL[1]))
        madera = r.choice(('timber','Verde bodega','6d4a35','timber','joinery'))
        caja(b,P,-a,a,-q,q,-.6,h,cal,False)
        lado = 1 if x/195*cos(rot)+sin(rot) < 0 else -1
        for k,span in ((0,w),(lado,t)):
            if k and abs(x/195*cos(rot)+sin(rot)) < .05:
                continue
            M = Muro(P,a,q,k)
            M.bloque(b,-span/2,span/2,-.3,.2,.016,zocalo)
            bays = max(1 if k else 2,round(span/.74))
            puerta = r.randrange(bays) if not k else -1
            for i in range(bays):
                u = ((i+.5)/bays-.5)*span
                if i == puerta:
                    vano(b,M,u,0,.3,.5,madera,r.random() < .35,cerco if cerco != 'white' else 'Arenisca clara',.06,.03)
                for j in range(n):
                    if (j == 0 and i == puerta) or r.random() < .08:
                        continue
                    y, alto = j*s+(.18 if j == 0 else .08), .3 if j == 0 else .37
                    vano(b,M,u,y,.2,alto,r.choice(GLAS),False,cerco,.035,.016)
                    if j == 0 or r.random() < .3:
                        # A forged grille under its little hood.
                        M.bloque(b,u-.15,u+.15,y+alto+.02,y+alto+.05,.08,cal)
                        for e in (-.07,0,.07):
                            b.face([M.at(u+e-.006,y,.05),M.at(u+e+.006,y,.05),M.at(u+e+.006,y+alto,.05),M.at(u+e-.006,y+alto,.05)],'iron')
                    elif r.random() < .62:
                        M.bloque(b,u-.21,u+.21,y-.035,y,.17,'Arenisca clara')
                        b.face([M.at(u-.21,y+.16,.17),M.at(u+.21,y+.16,.17),M.at(u+.21,y+.18,.17),M.at(u-.21,y+.18,.17)],'iron')
                        for e in range(6):
                            c = u-.2+.08*e
                            b.face([M.at(c-.006,y,.165),M.at(c+.006,y,.165),M.at(c+.006,y+.17,.165),M.at(c-.006,y+.17,.165)],'iron')
                        if r.random() < .4:
                            for e in (-.12,-.02,.09):
                                b.face([M.at(u+e-.05,y+.03,.2),M.at(u+e+.05,y+.02,.2),M.at(u+e+.05,y+.15,.17),M.at(u+e-.05,y+.16,.17)],r.choice(FLORES+('4f7a35',)))
        plana = r.random() < .52 if plana is None else plana
        if plana:
            p, g = .19, .07
            caja(b,P,-a,a,-q,q,h,h+p,cal,False)
            Muro(P,a,q).bloque(b,-a,a,h-.05,h+.01,.04,cal)
            for u0,u1,v0,v1 in ((-a,a,-q,-q+g),(-a,a,q-g,q),(-a,-a+g,-q+g,q-g),(a-g,a,-q+g,q-g)):
                b.face([P(u0,v0,h+p),P(u1,v0,h+p),P(u1,v1,h+p),P(u0,v1,h+p)],CAL[0])
            e = (-a+g,-q+g),(a-g,-q+g),(a-g,q-g),(-a+g,q-g)
            for i,j in zip(e,e[1:]+e[:1]):
                b.face([P(*j,h),P(*i,h),P(*i,h+p),P(*j,h+p)],cal)
            b.face([P(*i,h+.004) for i in e],r.choice(('Solería','Solería','Solería',CAL[1])))
            self.azotea(P,a-g,q-g,h,cal)
        else:
            alza, faldon = min(.25*t,.62)*r.uniform(.92,1.12), r.choice((0,0,None))
            teja = r.choices(TEJA,(5,4,3,2,3))[0]
            cubierta(b,P,a,q,h,alza,teja,faldon,.08)
            if faldon == 0:
                for k in (1,-1):
                    b.face([P(k*a,-k*q,h),P(k*a,k*q,h),P(k*a,0,h+alza-.02)],cal)
            e = max(.2,a-(q if faldon is None else .3))
            for _ in range(r.choice((0,1,1,2))):
                u, v = r.uniform(-.8,.8)*e, r.choice((-1,1))*r.uniform(.12,.4)*q
                z = h+alza+r.uniform(.04,.16)
                caja(b,P,u-.1,u+.1,v-.09,v+.09,h,z,CAL[0])
                caja(b,P,u-.13,u+.13,v-.12,v+.12,z,z+.04,'Solería')
        return True

    def azotea(self, P, a, q, z, cal):
        """What stands on a roof terrace: the stair hut, washing, a glazed patio, pots, tanks."""
        r, b = self.r, self.b
        libres = [(i*a/2,j*q/2) for i in (-1,1) for j in (-1,1)]
        r.shuffle(libres)
        if a > .7:
            u, v = libres.pop()
            m, l, k = min(.42,a/2-.02), min(.36,q/2-.02), .52
            Q = dentro(P,u,v,0,z)
            caja(b,Q,-m,m,-l,l,0,k,cal,False)
            b.face([Q(-m-.05,-l-.06,k-.04),Q(m+.05,-l-.06,k-.04),Q(m+.05,l+.03,k+.18),Q(-m-.05,l+.03,k+.18)],r.choice(TEJA))
            for s in (-1,1):
                b.face([Q(s*m,-l,k),Q(s*m,l,k),Q(s*m,l,k+.17)][::s],cal)
            b.face([Q(m,l,k),Q(-m,l,k),Q(-m,l,k+.17),Q(m,l,k+.17)],cal)
            vano(b,Muro(Q,m,l),r.uniform(-.12,.12),0,.17,.36,r.choice(('timber','Verde bodega','amber')))
        if r.random() < .5:
            u, v = libres.pop()
            m = min(.44,a/2)
            Q = dentro(P,u,v,r.choice((0,.3,-.2)),z)
            for s in (-m,m):
                b.tube(Q(s,0,0),Q(s,0,.42),.012,'iron',n=3)
            b.face([Q(-m,0,.405),Q(m,0,.405),Q(m,0,.415),Q(-m,0,.415)],'iron')
            c = -m+.04
            while c < m-.12:
                l = r.uniform(.1,.2)
                b.face([Q(c,.01,.41-r.uniform(.15,.27)),Q(c+l,.03,.41-r.uniform(.15,.27)),Q(c+l,0,.41),Q(c,0,.41)],r.choice(ROPA))
                c += l+.03
        if r.random() < .4 and libres:
            # A glass roof lights the patio below.
            u, v = libres.pop()
            m = min(.34,a/2-.04,q/2-.04)
            Q = dentro(P,u,v,0,z)
            caja(b,Q,-m,m,-m,m,0,.1,'white')
            for s in range(4):
                t = dentro(Q,0,0,s*pi/2)
                b.face([t(-m,-m,.1),t(m,-m,.1),t(0,0,.1+.7*m)],r.choice(('honey','cool','cool')))
        for u,v in libres:
            t = r.random()
            x, y, z0 = P(u+r.uniform(-.1,.1),v+r.uniform(-.1,.1),z)
            if t < .3:
                lathe(b,x,y,[(z0,.07),(z0+.09,.09)],'terracotta',7)
                lathe(b,x,y,[(z0+.08,.06),(z0+.2,.13),(z0+.3,.03)],r.choice(('4f7a35','6b8f3e','c93a86')),6)
            elif t < .5:
                caja(b,giro(x,y,.2,z0),-.11,.11,-.07,.07,.02,.2,'white')
            elif t < .68:
                lathe(b,x,y,[(z0+.04,.1),(z0+.26,.1),(z0+.3,.03)],'white',8)
            elif t < .85:
                b.vertical(x,y,z0,z0+.6,.009,'iron',n=3)
                for k in (.44,.51,.58):
                    b.block(x,y,z0+k,.2-.2*(k-.44),.008,.008,'iron')

    def draw(self):
        self.b.draw(self.name,0,0,0)


# The palace of Bertemati stands at the Plaza del Arroyo.
PLAZA = -14.8,-1.2
PALACIO = -14.,4.1,-.14
plots.reserve(*PLAZA,8.6,4.8,-.14,fixed=True)
b = city_parts()
z = .5*(suelo(-16.5,2.2)+suelo(-11.5,2.2))-.06
P = giro(*PALACIO,z)
A, q, h = 3.3,2.2,2.55
caja(b,P,-A,A,-q,q,-.6,h,CAL[1],False)
cubierta(b,P,A,q,h,.72,TEJA[1])
caja(b,P,-A-.09,A+.09,-q-.09,q+.09,h-.14,h-.02,'Arenisca clara')
for lado,L in ((0,2*A),(1,2*q)):
    M = Muro(P,A,q,lado)
    M.bloque(b,-L/2,L/2,-.4,.24,.03,'Arenisca vieja')
    M.bloque(b,-L/2,L/2,1.2,1.3,.066,'Arenisca clara')
    for s in (-L/2+.1,L/2-.1):
        M.bloque(b,s-.1,s+.1,.2,h-.14,.06,'Arenisca clara')
    n = round(L/.95)
    for i in range(n):
        s = ((i+.5)/n-.5)*L
        if lado == 0 and abs(s+.95) < .7:
            continue
        vano(b,M,s,.36,.34,.62,azar.choice(('smoke','amber','cool')),False,'Arenisca clara',.07,.05)
        vano(b,M,s,1.42,.36,.76,azar.choice(('honey','cool','amber')),False,'Arenisca clara',.07,.06)
        M.bloque(b,s-.3,s+.3,1.34,1.38,.2,'Arenisca clara')
        for z0 in (1.58,):
            b.face([M.at(s-.3,z0,.2),M.at(s+.3,z0,.2),M.at(s+.3,z0+.02,.2),M.at(s-.3,z0+.02,.2)],'iron')
        for e in range(8):
            c = s-.29+.083*e
            b.face([M.at(c-.007,1.38,.195),M.at(c+.007,1.38,.195),M.at(c+.007,1.59,.195),M.at(c-.007,1.59,.195)],'iron')
M = Muro(P,A,q)
M.bloque(b,-1.62,-.28,-.3,h+.05,.1,'Arenisca')
N = Muro(dentro(P,0,-.1),A,q)
vano(b,N,-.95,0,.6,1.02,'timber',True,'Arenisca clara',.09,.06,8)
vano(b,N,-.95,1.46,.44,.84,'honey',True,'Arenisca clara',.08,.06,8)
for s in (-1.48,-.42):
    x, y, _ = N.at(s,0,.06)
    for z0,z1 in ((0,1.2),(1.36,2.4)):
        lathe(b,x,y,[(z+z0,.08),(z+z0+.12,.08),(z+z0+.14,.055),(z+z1-.1,.05),(z+z1,.085)],'Arenisca clara',7)
N.bloque(b,-1.62,-.28,1.2,1.36,.22,'Arenisca clara')
N.bloque(b,-1.62,-.28,2.4,2.54,.18,'Arenisca clara')
polygon_ = [(-1.5,h+.05),(-.4,h+.05),(-.45,h+.3),(-.7,h+.42),(-.95,h+.66),(-1.2,h+.42),(-1.45,h+.3)]
b.face([N.at(s,k,.05) for s,k in polygon_],'Arenisca')
b.face([N.at(s,k,-.12) for s,k in polygon_[::-1]],'Arenisca')
Q = dentro(P,2.35,.9)
caja(b,Q,-.62,.62,-.62,.62,2.4,3.95,CAL[1],False)
cubierta(b,Q,.62,.62,3.95,.4,TEJA[0],None,.1,None)
for lado in (0,1):
    for s in (-.28,.28):
        vano(b,Muro(Q,.62,.62,lado),s,3.2,.26,.52,'honey',True,'Arenisca clara',.05,.04)
b.draw('Palacio de Bertemati',0,0,0)
plots.reserve(*PALACIO[:2],2*A+.6,2*q+.6,PALACIO[2],fixed=True)

ASUNCION = 7.7,14.2
plots.reserve(*ASUNCION,3.8,3.4,-.3,fixed=True)
suerte = Random(410)
casas = Barrio('Barrio de San Juan',1264)
for x0,d0,x1,d1 in ((-24.2,-4.,-22.4,16.),(-9.7,-6.5,-9.4,-1.)):
    plots.reserve((x0+x1)/2,(d0+d1)/2,1.25,hypot(x1-x0,d1-d0),atan2(d1-d0,x1-x0)-pi/2,fixed=True)
for k,(w0,t) in enumerate(((1.75,2.5),(5.0,2.4),(9.,2.5),(12.4,2.4),(16.2,2.5),(19.7,2.4),(23.4,2.4))):
    s, fin = CALLE.station(-34),CALLE.station(6)
    while s < fin:
        w = suerte.uniform(1.8,3.3)
        x, d, h = CALLE.at(s+w/2,-(w0+t/2))
        if d > 16.2 or not casas.casa(x,d,w,t*suerte.uniform(.94,1.08),h+suerte.uniform(-.03,.03),suerte.choice((2,2,2,3)) if k else suerte.choice((2,3,3))):
            s += .4
            continue
        s += w+suerte.choice((0,0,0,.02,.5))
casas.draw()
casas = Barrio('Barrio de San Dionisio',1430)
for v in (15.3,18.4,21.8):
    u = -14.
    while u < 17:
        w = suerte.uniform(1.8,3.2)
        x, d, _ = C(u+w/2,v+1.2)
        if CUESTA.apart(x,d) < 2.3 or not 9.5 < d < 16.4 or not casas.casa(x,d,w,2.4*suerte.uniform(.94,1.08),CATEDRAL[2]+suerte.uniform(-.03,.03),suerte.choice((2,2,3))):
            u += .4
            continue
        u += w
for x,d,w,rot,n in ((13.8,15.8,2.5,1.1,2),(15.2,13.4,2.6,-.2,3),(17.8,12.6,2.4,-.25,2),(20.1,11.6,2.5,-.3,3),(22.5,10.6,2.6,-.3,2),(25.,9.4,2.6,-.32,3),(27.2,8.2,2.4,-.35,2),
                    (16.6,16.,2.6,-.2,2),(19.2,15.4,2.5,-.2,3),(21.8,14.6,2.6,-.25,2),(24.4,13.6,2.6,-.3,3),(27.,12.4,2.5,-.3,2)):
    casas.casa(x,d,w,2.4,rot,n)
# Houses close the Alameda on the right, others line the street beside the bodegas.
for s in range(4):
    casas.casa(23.4+.5*s,-10.2+2.5*s,2.5,2.4,-1.18+pi/2-.4,2+s%2)
s = CALLE.station(13.4)
while s < CALLE.station(27):
    w = suerte.uniform(1.9,2.9)
    x, d, h = CALLE.at(s+w/2,2.9)
    if casas.casa(x,d,w,2.3,h,suerte.choice((2,2,3))):
        s += w
    else:
        s += .5
casas.draw()

# --- The city beyond ---------------------------------------------------------------------

group('17  •  Ciudad')
town = bd.City('Jerez',1264,near=17.,far=96.,top=.447,level=.87,start=15.6,turn=.36,shrink=.42,cell=(8.2,6.6),
               storey=.5,pitch=.36,street=.46,haze=(.03,.4))
town.plots.plots.extend(plots.plots)


def iglesia(b, w, l, h, teja=0, muro=0, z=0., y=0.):
    """A nave with aisles behind the front at y."""
    P = giro(0,y+l/2,0,z)
    caja(b,P,-w,w,-l/2,l/2,-.3,.62*h,CAL[muro],False)
    for s in (-1,1):
        q = [P(s*w*1.05,-l/2-.05,.6*h),P(s*w*1.05,l/2+.05,.6*h),P(s*.55*w,l/2+.05,.8*h),P(s*.55*w,-l/2-.05,.8*h)]
        b.face(q if s > 0 else q[::-1],TEJA[teja])
        M = Muro(P,w,l/2,s)
        for i in range(4):
            vano(b,M,((i+.5)/4-.5)*l,.22*h,.2,.24*h,'honey',True,'Arenisca clara',.04,.03)
    caja(b,P,-.55*w,.55*w,-l/2,l/2,.62*h,.86*h,CAL[muro],False)
    cubierta(b,dentro(P,0,0,pi/2),l/2,.55*w,.86*h,.2*h,TEJA[teja],0,.06)
    b.face([P(-.55*w,-l/2,.86*h),P(.55*w,-l/2,.86*h),P(0,-l/2,1.05*h)],CAL[muro])
    b.face([P(-w,-l/2,.62*h),P(-.55*w,-l/2,.62*h),P(-.55*w,-l/2,.8*h)],CAL[muro])
    b.face([P(.55*w,-l/2,.62*h),P(w,-l/2,.62*h),P(.55*w,-l/2,.8*h)],CAL[muro])
    M = Muro(P,w,l/2)
    vano(b,M,0,0,.36,.3*h,'timber',True,'Arenisca clara',.08,.05)
    vano(b,M,0,.6*h,.34,.34,'honey',True,'Arenisca clara',.06,.04,10)
    return P


def san_miguel():
    """Three stages of pale stone, each narrower, under a steep cap of blue and white tiles. The church lies behind it."""
    b = city_parts()
    for z0,z1,a in ((0,1.75,.64),(1.75,2.85,.55),(2.85,3.6,.44)):
        caja(b,P0,-a,a,-a,a,z0-.3*(z0 == 0),z1,'Arenisca')
        caja(b,P0,-a-.09,a+.09,-a-.09,a+.09,z1-.1,z1+.01,'Arenisca clara')
        for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
            pinaculo(b,u*(a-.02),v*(a-.02),z1,.42,.17)
        for lado in (0,1,-1):
            M = Muro(P0,a,a,lado)
            vano(b,M,0,z0+.28*(z1-z0),.62*a,.56*(z1-z0),'reveal' if z0 else 'timber',True,'Arenisca clara',.06,.05,8)
            for s in (-1,1):
                for k in (.62,.9):
                    lathe(b,*M.at(s*k*a,0,.03)[:2],[(z0,.07),(z0+.1,.045),(z1-.14,.045),(z1-.1,.07)],'Arenisca clara',6)
    franjas = [(3.6,.46),(3.82,.4),(4.0,.33),(4.18,.26),(4.36,.19),(4.54,.12),(4.76,.03)]
    for i,((z0,r0),(z1,r1)) in enumerate(zip(franjas,franjas[1:])):
        lathe(b,0,0,[(z0,r0),(z1,r1)],('Azulejo','Azulejo blanco')[i%2],8,OCT,caps=False)
    cruz(b,0,0,4.7,.3)
    P = iglesia(b,1.5,4.6,2.5,0,1,0.,.7)
    for s in (-1,1):
        for v in (-1.6,-.4,.8,2.):
            caja(b,P,*sorted((s*1.45,s*1.75)),v-.12,v+.12,-.3,1.7,'Arenisca')
            pinaculo(b,*P(s*1.62,v)[:2],1.7,.55,.2)
    x, y, _ = P(0,.9)
    lathe(b,x,y,[(2.2,.62),(3.0,.62),(3.02,.7),(3.1,.7)],'Arenisca',8,OCT)
    lathe(b,x,y,[(3.08,.72),(3.42,.4),(3.6,.05)],TEJA[1],8,OCT)
    for _,M in caras(x,y,.62):
        vano(b,M,0,2.5,.2,.4,'honey',True,'Arenisca clara',.05,.03)
    return b


def san_dionisio():
    """Three gables under tiles beside the Atalaya, the square Mudéjar watch tower."""
    b = city_parts()
    iglesia(b,1.35,3.6,2.,2,3,0.,0.)
    P = giro(1.75,.5,0)
    caja(b,P,-.5,.5,-.5,.5,-.3,3.1,'Ladrillo')
    for z in (1.5,2.3,3.02):
        caja(b,P,-.56,.56,-.56,.56,z,z+.09,'Arenisca clara')
    for lado in (0,1,-1):
        M = Muro(P,.5,.5,lado)
        for s in (-.2,.2):
            vano(b,M,s,2.44,.22,.46,'reveal',True,'Arenisca clara',.05,.04)
        vano(b,M,0,1.66,.22,.42,'reveal',True,'Arenisca clara',.05,.04)
        for i in range(4):
            almena(b,*M.at(-.39+.26*i,0,-.05)[:2],3.11,0 if lado == 0 else pi/2,'Ladrillo',.15,.09,.14)
    return b


def san_marcos():
    """Buttresses and battlements on a Gothic church, a slim belfry with a tiled cap."""
    b = city_parts()
    P = iglesia(b,1.3,4.4,2.6,1,2)
    for s in (-1,1):
        for v in (-1.9,-.6,.7,2.):
            caja(b,P,*sorted((s*1.25,s*1.5)),v-.12,v+.12,-.3,1.9,'Arenisca vieja')
        for i in range(12):
            almena(b,*P(s*1.3,-2.05+.37*i)[:2],1.6,pi/2,'Arenisca vieja',.2,.12,.16)
    P = giro(-1.5,.385,0)
    caja(b,P,-.4,.4,-.4,.4,-.3,3.4,'Arenisca vieja')
    caja(b,P,-.46,.46,-.46,.46,2.5,2.6,'Arenisca clara')
    for lado in (0,1,-1):
        vano(b,Muro(P,.4,.4,lado),0,2.68,.3,.56,'reveal',True,'Arenisca clara',.05,.04)
    lathe(b,*P(0,0)[:2],[(3.4,.52),(3.46,.5),(4.1,.03)],'Azulejo',4,pi/4)
    return b


def santo_domingo():
    """The friary by the Alameda Cristina: a long nave, a cloister, a tiled dome."""
    b = city_parts()
    P = iglesia(b,1.5,5.6,2.6,1,0)
    lathe(b,*P(0,1.4)[:2],[(2.2,.95),(3.,.95),(3.05,1.05)],CAL[1],8,OCT)
    lathe(b,*P(0,1.4)[:2],[(3.05,.98),(3.4,.86),(3.7,.55),(3.86,.18),(4.1,.12),(4.2,.02)],'Azulejo',8,OCT)
    P = giro(3.3,2.6,0)
    caja(b,P,-1.6,1.6,-1.9,1.9,-.3,1.3,CAL[0],False)
    cubierta(b,P,1.6,1.9*.99,1.3,.4,TEJA[0],1.6)
    return b


def plaza_de_toros():
    """The bullring: arcades of whitewash and ochre under a ring of tiles."""
    b = city_parts()
    n = 32
    lathe(b,0,0,[(-.3,3.),(1.35,3.)],CAL[0],n,0,caps=False)
    for _,M in caras(0,0,3.,n,pi/n):
        vano(b,M,0,0,.26,.42,'reveal',True,ALBERO,.04,.03)
        vano(b,M,0,.72,.26,.42,'amber',True,ALBERO,.04,.03)
    lathe(b,0,0,[(1.3,3.1),(1.7,2.45)],TEJA[1],n,0,caps=False)
    lathe(b,0,0,[(1.7,2.45),(1.0,2.4),(.1,1.55)],CAL[1],n,0,caps=False)
    lathe(b,0,0,[(.1,1.6),(.11,0.)],'Albero',n,0,caps=False)
    return b


town.put(san_miguel(),8.9,24.5,-.3,name='San Miguel',haze=.05,flood=.4,scale=1.3)
town.put(san_dionisio(),4.7,17.4,-.35,name='San Dionisio',haze=.03,flood=.32,scale=1.25)
town.put(san_marcos(),*town.spot(-14.6,.4915),.5,name='San Marcos',flood=.32,scale=1.1)
town.put(santo_domingo(),*town.spot(-10.6,.478),.55,name='Santo Domingo',flood=.3,scale=1.05)
town.put(plaza_de_toros(),*town.spot(-8.5,.4555),.2,name='Plaza de toros',flood=.3)
town.avenue([(-34.,22.),(-25.,33.),(-18.,50.),(-14.,70.)],1.5)
town.avenue([(15.6,19.),(16.6,34.),(16.4,52.),(15.,72.)],1.4)
grande = Random(5)


def distrito(x, d):
    if d < 40:
        return 'old'
    if d < 62:
        return grande.choice(('old','quarter','quarter','quarter','park'))
    return grande.choice(('quarter','estate','quarter','villas','estate','field' if d > 84 else 'quarter'))


rng = town.rng
hojas = [bd._matter(t,town.haze,town.sky,shade=.7) for t in ('7a6047','4d6b37','7c9447')]


def palmera_lejana(x, d, h):
    """A slim trunk under two ragged stars of fronds, for the squares of the far quarters."""
    b, z, r = town.batch(d,'palmeras'), town.ground(x,d), town.rng
    b.vertical(x,d,z-.1,z+h,.03*h,hojas[0],.02*h,n=5)
    a, n = r.uniform(0,1), 8
    for largo,punta,cae,mat in ((.36,.8,.98,hojas[1]),(.27,1.13,1.01,hojas[2])):
        estrella = [(x,d,z+1.05*h)]
        for i in range(2*n):
            e, t = largo*h*(1. if i%2 == 0 else .37)*r.uniform(.87,1.13), a+i*pi/n
            estrella.append((x+e*cos(t),d+e*sin(t),z+h*(punta if i%2 == 0 else cae)))
        b.add(estrella,[(0,1+i,1+(i+1)%(2*n)) for i in range(2*n)],mat)
        a += .5*pi/n


for _ in range(900):
    x, d = grande.uniform(-30,30), 17.+75.*grande.random()**1.3
    if abs(x) < lens.reach(d) and town.plots.fits(x,d,.5,.5) and grande.random() < .13:
        palmera_lejana(x,d,town.size(d)*grande.uniform(2.,3.))
        town.plots.reserve(x,d,.5*town.size(d),.5*town.size(d),0,fixed=True)
town.fill(kinds=distrito,walls=('fbf7ee','f7f0e2','fbf8f1','f3e7d0','efdcb6','f1ece2'),roofs=('c08d66','b07c57','cda27a','a2745a'),
          rise=.2,roof=('flat','hip','flat','gable'),old=('flat','gable','flat','hip'),frame='f0dcae',cypress=.1,pines=.12,lamps=5,
          floors=(2,3,3,4),slabs=(5,6,7,9),leafy=.9,crops=('c9b46a','e6d9bb','8a9a54'))
town.stats()

# --- The chalk hills and the mountains ---------------------------------------------------

group('18  •  Horizonte')


def azar_en(i, j, seed):
    """A number between 0 and 1 for each cell of a lattice."""
    v = np.sin(i*127.1+j*311.7+seed*74.7)*43758.5453
    return v-np.floor(v)


def pagos(nombre, sierra, d, seed, paso=.3, lado=(2.1,1.0)):
    """Vineyards on the hills of the kit: green rows on white albariza, fallow chalk and stubble, with tracks between them."""
    p = sierra.points
    u = np.repeat(sierra.us[:,None],p.shape[1],1)
    w = (d-p[...,1])*lens.scale(d)/.9
    i, j = np.floor(u/lado[0]), np.floor(w/lado[1])
    cerca, luego = np.full(u.shape,9.), np.full(u.shape,9.)
    clase, giro_ = np.zeros(u.shape), np.zeros(u.shape)
    for a in (-1,0,1):
        for c in (-1,0,1):
            m, n = i+a, j+c
            r = np.hypot(u/lado[0]-(m+.15+.7*azar_en(m,n,seed)),w/lado[1]-(n+.15+.7*azar_en(m,n,seed+5)))
            gana = r < cerca
            luego = np.where(gana,cerca,np.minimum(luego,r))
            cerca = np.where(gana,r,cerca)
            clase, giro_ = np.where(gana,azar_en(m,n,seed+11),clase), np.where(gana,azar_en(m,n,seed+17),giro_)
    giro_ = (giro_-.5)*1.9
    filas = .5+.5*np.sin(tau*(u*np.cos(giro_)+1.3*w*np.sin(giro_))/paso)
    filas = np.clip((filas-.3)*3.,0,1)[...,None]
    tono = lambda t: np.array(color(t)[:3])
    tiza, vid = tono('f1e4ca'), tono('6f9238')
    viejo, rastrojo, verde_ = tono('587a3a'), tono('d8b665'), tono('8ea553')
    clase = clase[...,None]
    tinte = np.where(clase < .68,tiza*(1-filas)+(vid if seed%2 else viejo)*filas,
                     np.where(clase < .79,tiza,np.where(clase < .88,rastrojo,verde_)))
    camino = np.clip((.09-(luego-cerca))/.05,0,1)[...,None]
    tinte = tinte*(1-camino)+tiza*camino
    rgba = np.ones((*u.shape,4),np.float32)
    rgba[...,:3] = tinte
    sc.objects['Valley • '+nombre].data.attributes['Tint'].data.foreach_set('color',rgba.ravel())


VINAS = bd.hills('Viñas de Macharnudo',[(-31,1.7),(-25,2.2),(-20,1.6),(-14.5,2.1),(-9,1.75),(-4.4,2.1),(0,1.5),(4,1.35),(8,1.7),(12.5,2.05),(17,1.5),(21.5,2.),(26,1.5),(31,1.9)],
                 d=122.,foot=.4535,haze=.07,canopy=0.,seed=4,detail=1.35,mist=.07)
pagos('Viñas de Macharnudo',VINAS,122.,3)
CARRASCAL = bd.hills('Viñas de Carrascal',[(-31,2.4),(-26,1.9),(-20,2.5),(-13.5,2.2),(-8,2.45),(-4,1.95),(1,1.6),(6,1.65),(10.4,1.95),(15,1.6),(19.6,2.15),(25,1.7),(31,2.2)],
                     d=146.,foot=.438,haze=.19,canopy=0.,seed=8,detail=1.2,mist=.1)
pagos('Viñas de Carrascal',CARRASCAL,146.,6,.27,(1.8,.9))
bd.hills('Campiña',[(-31,1.6),(-24,2.1),(-19.6,2.9),(-16,2.1),(-11,1.75),(-6,1.7),(-1,1.2),(5,1.1),(9,1.),(14,1.2),(19,1.1),(24,1.5),(31,1.3)],
         d=170.,foot=.424,haze=.34,woods=('748a58','c4b27c'),canopy=.03,seed=9,detail=.9,rugged=.4,mist=.08)
bd.mountains('Grazalema',[(-31,.3),(-20,.4),(-11,.75),(-7,1.),(-3.4,1.45),(-1,1.3),(1.4,1.6),(3.4,1.4),(5.4,1.8),(7.5,2.35),(9.4,3.),(10.5,2.5),(11.6,2.75),(13,2.1),(14.4,2.45),(16.6,1.95),(19.2,1.6),(24,1.),(31,.6)],
             d=205.,foot=.417,haze=.38,sky=.12,rugged=.9,treeline=.32,rock=('b3adab','85808a'),cover=('76816e','939176'),seed=12)


def cortijo(b, w=1.):
    """A white farm round a yard, with a tower and a few trees."""
    for x,y,a,q,h in ((0,0,.62*w,.2,.32),(-.5*w,.42,.16,.34,.28),(.5*w,.42,.16,.34,.28)):
        P = giro(x,y,0)
        caja(b,P,-a,a,-q,q,-.2,h,CAL[0],False)
        P = dentro(P,0,0,0 if a > q else pi/2)
        cubierta(b,P,max(a,q),min(a,q),h,.14,TEJA[1],None,.04,None)
    caja(b,giro(.2*w,.05,0),-.11,.11,-.11,.11,0,.62,CAL[0])
    lathe(b,.2*w,.05,[(.62,.17),(.8,.02)],TEJA[1],4,pi/4)
    for x,y,r in ((-.95*w,.1,.17),(.98*w,.2,.2),(.78*w,-.25,.14),(-.62*w,-.3,.13)):
        lathe(b,x,y,[(0,.3*r),(.6*r,r),(1.5*r,.8*r),(2.1*r,.12*r)],'5d7a3c',6)
    return b


for i,(sierra,u,t,w,a) in enumerate(((VINAS,-8.6,.1,1.,.2),(VINAS,12.7,.06,1.25,-.2),(VINAS,-18.6,.2,1.2,.3),(CARRASCAL,-16.8,.03,1.,.1),(CARRASCAL,5.4,.05,1.,-.1),
                                     (VINAS,21.2,.05,1.1,-.3),(CARRASCAL,18.8,.04,1.,0.),(VINAS,-25.4,.06,1.2,.2))):
    x, d, z = sierra.slope(u,t)
    bd.put(cortijo(city_parts(),w),f'Cortijo {i+1}',x,d-.3,z-.05,a,haze=.12 if sierra is VINAS else .24,paint=True,flood=.25,scale=1.25)

# The circuit loops over the slope left of the dome, with its stand and the white saucer above it.
b = city_parts()
pista = [(-6.5,.25),(-5.9,.13),(-5.,.15),(-4.4,.07),(-3.,.08),(-2.2,.19),(-2.7,.33),(-3.8,.28),(-4.5,.37),(-5.5,.38),(-6.3,.36)]
for _ in range(2):
    pista = [(p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1])) for p,q in zip(pista,pista[1:]+pista[:1]) for k in (.25,.75)]
def en_monte(u, t, o=.0):
    x, d, z = VINAS.slope(u,min(1.,t))
    return x, d-.12, z+.05+o
lomo = [en_monte(*p) for p in pista]
for i,(x,d,z) in enumerate(lomo):
    (a,_,c), (e,_,f) = lomo[i-1], lomo[(i+1)%len(lomo)]
    n = hypot(e-a,f-c)
    pista[i] = (f-c)/n, (a-e)/n                    # across the track, in the picture plane
for (p,m),(q,n) in zip(zip(lomo,pista),zip(lomo[1:]+lomo[:1],pista[1:]+pista[:1])):
    for r,mat,o in ((.14,'f1ece2',0.),(.09,'6e6c70',.02)):
        b.face([(x+s*r*u,d-o,z+s*r*w) for (x,d,z),(u,w),s in ((p,m,1),(q,n,1),(q,n,-1),(p,m,-1))],mat)
bd.put(b,'Circuito • pista',0,0,0,haze=.12,paint=True)
b = city_parts()
caja(b,P0,-1.5,1.5,-.3,.3,-.2,.42,'e9e4da')
b.face([(-1.5,-.42,.1),(1.5,-.42,.1),(1.5,.1,.52),(-1.5,.1,.52)],'8f9aa6')
caja(b,P0,-1.6,1.6,-.4,.4,.74,.8,'f7f4ee')
for u in steps(-1.4,1.4,.7):
    caja(b,P0,u-.03,u+.03,.2,.26,.4,.74,'white')
lathe(b,2.3,.1,[(0,.07),(.62,.07)],'white',7)
lathe(b,2.3,.1,[(.6,.16),(.7,.62),(.78,.66),(.9,.2),(.96,.05)],'white',16)
x, d, z = en_monte(-4.2,.2)
bd.put(b,'Circuito • tribuna',x,d-.2,z,.06,haze=.1,paint=True,flood=.4,scale=1.05)

# --- Garden of the bodega ----------------------------------------------------------------

group('19  •  Jardín de la bodega')
JU0, JU1, JV0, JV1 = 5.75,23.,-55.,-33.7
b = city_parts()
b.face([(*B(u,v)[:2],.026) for u,v in ((JU0,JV0),(JU1,JV0),(JU1,JV1),(JU0,JV1))],'Pradera')
for u0,u1,v0,v1 in ((JU0,JU1,-40.6,-39.7),(9.7,10.6,-39.7,JV1),(9.7,10.6,JV0,-40.6),(16.8,17.6,JV0,-40.6)):
    b.face([(*B(u,v)[:2],.036) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'Albero')
tapia(b,B,(5.7,JV1+.1),(9.4,JV1+.1),.7)
P = giro(*B(13.7,-36.4)[:2],CALLEJA[2])
A, q, h = 2.5,1.5,1.35
caja(b,P,-A,A,-q,q,-.2,h,CAL[0],False)
cubierta(b,P,A,q,h,.6,TEJA[4])
Q = dentro(P,-1.5,.2)
caja(b,Q,-.62,.62,-.62,.62,1.2,2.4,CAL[0],False)
cubierta(b,Q,.62,.62,2.4,.38,TEJA[1],None,.1,None)
for s in (-.26,.26):
    vano(b,Muro(Q,.62,.62),s,1.72,.26,.46,'honey',True,ALBERO,.05,.04)
# An arcade in front of the villa.
for i in range(6):
    u = -2.4+.96*i
    lathe(b,*P(u,-2.1)[:2],[(0,.075),(.08,.05),(.72,.045),(.8,.08)],'Arenisca clara',7)
    if i < 5:
        M = Muro(P,A,2.05)
        linea = [(u+.48-.42*cos(pi*k/8),.8+.4*sin(pi*k/8)) for k in range(9)]
        for (a,z0),(c,z1) in zip(linea,linea[1:]):
            b.face([M.at(a,z0),M.at(c,z1),M.at(c,1.28),M.at(a,1.28)],CAL[0])
b.face([P(-A-.1,-2.2,1.27),P(A+.1,-2.2,1.27),P(A+.1,-1.42,1.52),P(-A-.1,-1.42,1.52)],TEJA[4])
M = Muro(P,A,q)
for i in range(5):
    vano(b,M,-1.92+.96*i,0 if i%2 == 0 else .3,.34,.8 if i%2 == 0 else .46,('amber','honey','timber')[i%3],i%2 == 0,ALBERO,.05,.03)
P = giro(*B(13.5,-43.3)[:2],CALLEJA[2])
caja(b,P,-1.9,1.9,-.8,.8,-.1,.12,'Arenisca clara')
b.face([P(-1.72,-.62,.126),P(1.72,-.62,.126),P(1.72,.62,.126),P(-1.72,.62,.126)],'Agua quieta')
lathe(b,*P(0,0)[:2],[(.1,.2),(.3,.08),(.34,.24),(.4,.26),(.42,.06),(.6,.05)],'Arenisca clara',9)
b.draw('Jardín de la bodega',0,0,0)
plots.reserve(*B(13.7,-36.7)[:2],5.6,4.2,CALLEJA[2],fixed=True)
plots.reserve(*B(13.5,-43.3)[:2],4.2,2.,CALLEJA[2],fixed=True)

# --- Planting ----------------------------------------------------------------------------

group('20  •  Arboledas')


def copa(c, r, h, ton, n, nucleo=1.):
    """One mass of a crown: a rounded heart in a broken fringe of leaf sprays. A small nucleo makes it airy."""
    dark, mid, light = ton
    turn = verde.random()
    aros = [[c+xyz(k*r*cos(a),k*r*sin(a),h*(t+verde.uniform(-.12,.12))) for a in ((i+o)*tau/6+turn for i in range(6))]
            for k,t,o in ((.7*nucleo,-.34*nucleo,0.),(.76*nucleo,.26*nucleo,.5))]
    low, top = c-up*h*.66*nucleo, c+up*h*.72*nucleo
    for i in range(6):
        j = (i+1)%6
        leaves.face([low,aros[0][j],aros[0][i]],dark)
        leaves.face([aros[0][i],aros[0][j],aros[1][i]],dark if i%2 else mid)
        leaves.face([aros[0][j],aros[1][j],aros[1][i]],mid)
        leaves.face([aros[1][i],aros[1][j],top],verde.choice((mid,mid,light)))
    for i in range(n):
        a = i*2.399+verde.uniform(-.2,.2)
        t = verde.uniform(-.55,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*verde.uniform(.5,.7)*(.4+.6*nucleo), c+reach*verde.uniform(.94 if nucleo < 1 else 1.,1.24)
        medio = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*verde.uniform(.15,.26)
        tone = verde.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,medio+v,tip,medio-v],tone)
        if i%2:
            for k in (-1,1):
                stem = medio+v*k*.4
                end = tip+k*v*verde.uniform(.6,1.1)+up*h*verde.uniform(-.11,.09)
                body = stem.lerp(end,.42)+up*h*.08
                w = v*verde.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],verde.choice((mid,tone,light)))


VERDES = ((4,0,2),(0,2,1),(4,2,1),(0,2,2),(0,2,3))


def arbol(x, d, h, ancho=1., z=None, ton=None, n=16, fruta=0, tronco=.42, nucleo=1.):
    """A broadleaf tree with a ring of boughs, fruit if wanted."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    ton = ton or verde.choice(VERDES)
    holz.tube((x,d,z-.1),(x+verde.uniform(-.03,.03)*h,d,z+(tronco+.1)*h),.034*h,'Bark',.018*h,n=6)
    turn = verde.uniform(0,tau)
    masas = [(.24,tronco+.12,.21)]*5+[(.0,tronco+.3,.25)]+[(.13,tronco+.4,.17)]*3
    for i,(out,alto,r) in enumerate(masas):
        a = turn+i*tau/(5 if i < 5 else 2.3)+verde.uniform(-.25,.25)
        out, r = out*h*ancho*verde.uniform(.85,1.15), r*h*ancho*verde.uniform(.88,1.14)
        c = xyz(x+out*cos(a),d+out*sin(a),z+h*alto*verde.uniform(.96,1.04))
        copa(c,r,.84*r/ancho**.5,ton,n,nucleo)
        for _ in range(fruta):
            # Oranges sit on the outside of the crown.
            t, e = verde.uniform(0,tau), verde.uniform(-.6,.7)
            p = c+(xyz(cos(t),sin(t),0)*sqrt(1-e*e)*1.06+up*e*.84)*r
            k = .035
            leaves.face([p-up*k,p+xyz(-sin(t),cos(t),0)*k,p+up*k,p-xyz(-sin(t),cos(t),0)*k],NARANJA)
    span.finish()


naranjo = lambda x,d,h=1.2,z=None: arbol(x,d,h,1.02,z,NARANJO,14,3,.46,.86)
jacaranda = lambda x,d,h=2.2,z=None: arbol(x,d,h,1.22,z,JACARANDA,34,0,.44,.6)


def cipres(x, d, h, z=None, n=34):
    """A slender Italian cypress: a dark spindle with sprays that point upwards."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    holz.tube((x,d,z-.12),(x,d,z+.12*h),.02*h,'Bark',.018*h,n=5)
    r, turn, m = .08*h*verde.uniform(.88,1.16), verde.uniform(0,tau), 7
    perfil = ((.05,.42),(.18,.84),(.38,1.),(.6,.86),(.8,.55),(1.,.02))
    grueso = lambda t: next(a+(b-a)*(t-p)/(q-p) for (p,a),(q,b) in zip(perfil,perfil[1:]) if t <= q)
    aros = [[xyz(x+r*k*cos(a)*w,d+r*k*sin(a)*w,z+h*t) for a,w in
             ((turn+(i+.5*(j%2))*tau/m,verde.uniform(.88,1.1)) for i in range(m))] for j,(t,k) in enumerate(perfil)]
    for p,q in zip(aros,aros[1:]):
        for i in range(m):
            leaves.face([p[i],p[(i+1)%m],q[(i+1)%m],q[i]],verde.choice((5,5,4,6)))
    for i in range(n):
        a, t = i*2.399+turn, verde.uniform(.06,.93)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        c = xyz(x,d,z+h*t)+out*r*grueso(t)*.86
        tip = c+out*r*verde.uniform(.22,.4)+up*h*verde.uniform(.07,.12)
        w = side*r*verde.uniform(.22,.36)
        leaves.face([c,c.lerp(tip,.45)+w,tip,c.lerp(tip,.45)-w],verde.choice((5,6,6,20)))
    span.finish()


def palmera(x, d, h, z=None, n=32, abanico=False):
    """A date palm with arching feathers, or a tall slim fan palm above a skirt of dry leaves."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    a, lean = verde.uniform(0,tau), verde.uniform(0,.05)*h
    u, v = lean*cos(a), lean*sin(a)
    r = (.05 if abanico else .066)*(.7+.1*h)
    holz.tube((x,d,z-.1),(x+.3*u,d+.3*v,z+.5*h),1.3*r,'Bark',r,n=6)
    holz.tube((x+.3*u,d+.3*v,z+.5*h),(x+u,d+v,z+h),r,'Bark',.92*r,n=6)
    c, talla = xyz(x+u,d+v,z+h), (.36 if abanico else .5)+(.09 if abanico else .17)*h
    dark, mid, light, seca = PALMA
    for i in range(n):
        y = (i+.5)/n                                     # from the hanging fronds to the upright heart
        giro_ = 2.39996*i+verde.uniform(-.15,.15)
        alza, dobla = radians(-52+128*y**.8+verde.gauss(0,5)), radians((78 if abanico else 62)-16*y)
        largo = talla*(.84+.26*sin(pi*min(1.,1.1*y)))*verde.uniform(.9,1.1)
        out, lado = xyz(cos(giro_),sin(giro_),0), xyz(-sin(giro_),cos(giro_),0)
        p, tono = c.copy(), seca if y < .1 else verde.choice((dark,mid) if y < .4 else (mid,mid,light))
        m = 5
        for j in range(m):
            t = (j+.5)/m
            e = alza-dobla*t**1.3
            q = p+(out*cos(e)+up*sin(e))*largo/m
            w = largo*(.3 if abanico else .22)*sin(pi*(.14+.8*t))**.8
            for s in (-1,1):
                punta = q+lado*s*w+(out*cos(e)+up*sin(e))*w*(.4+.7*t)-up*w*(.42-.3*y)
                leaves.face([p,q,punta] if s > 0 else [q,p,punta],tono if s > 0 or tono == seca else verde.choice((tono,mid)))
            p = q
    span.finish()


libre = lambda x,d,r=.5: plots.fits(x,d,r,r) and CALLE.apart(x,d) > 1.05 and CUESTA.apart(x,d) > .85
# Orange trees along the street and before the terrace.
for x in steps(-29.,-9.6,2.05):
    for o in (1.33,-1.33):
        p = CALLE.at(CALLE.station(x)+verde.uniform(-.1,.1),o)[:2]
        naranjo(*p,verde.uniform(1.05,1.3),.1)
for x in steps(8.6,25.,2.1):
    naranjo(*CALLE.at(CALLE.station(x),1.33)[:2],verde.uniform(1.05,1.3),.1)
for u in (-6.4,-5.1,-3.9,3.5,6.6,7.9):
    x, y, _ = C(u,-3.35)
    naranjo(x,y,1.3,0)
# Palms and jacarandas in the Alameda.
for i,x in enumerate(steps(8.9,17.2,1.85)):
    palmera(x,acera(x)+.55,verde.uniform(2.9,3.6),abanico=i%3 == 2)
naranjo(8.3,-5.3,1.35)
jacaranda(12.,-7.5,1.9)
naranjo(14.2,-8.,1.35)
for x,d,h in ((18.3,-11.2,3.5),(21.6,-11.6,3.7),(17.5,-9.2,3.1),(21.9,-7.6,3.3),(20.2,-5.2,3.2),(23.4,-12.6,3.4)):
    palmera(x,d,h)
for x,d,h in ((19.9,-11.7,2.1),(17.6,-6.6,1.9),(22.6,-9.9,2.2),(21.2,-4.4,1.9)):
    jacaranda(x,d,h)
# Inside the walls: palms, cypresses, orange trees.
for u,v,h in ((1.4,1.2,3.2),(5.2,1.6,3.6),(6.6,2.6,3.1),(7.9,1.3,3.5),(5.6,4.7,3.9),(7.9,5.6,3.3),(9.6,7.6,3.6),(11.4,8.,3.1),(12.6,9.6,3.4),(1.2,11.6,3.4),(3.2,12.6,3.7),(8.8,11.4,3.4)):
    palmera(*Z(u,v)[:2],h,abanico=(u*10)%3 < 1)
for u,v,h in ((.9,5.4,2.5),(.8,6.4,2.7),(4.5,3.3,2.4),(4.6,5.6,2.6),(8.3,7.4,2.6),(8.8,8.3,2.8),(10.2,7.,2.5),(12.,10.6,2.6),(5.,13.2,2.5),(6.2,14.,2.7)):
    cipres(*Z(u,v)[:2],h)
for u,v in ((6.7,4.),(7.3,4.6),(6.1,3.6),(8.7,6.1),(10.6,8.2),(9.2,6.3)):
    naranjo(*Z(u,v)[:2],1.3)
# Plaza del Arroyo, the strip behind the bodega wall, and single trees between the houses.
for x,d,h in ((-17.6,-.8,3.1),(-12.6,-1.7,3.3),(-15.2,-2.4,2.9)):
    palmera(x,d,h)
for x,d in ((-18.4,-2.),(-16.6,.6),(-11.6,.1),(-13.6,.9)):
    naranjo(x,d,1.4)
for u,v in ((-1.6,-1.2),(-1.6,.2),(-1.5,1.4),(1.6,-1.3),(1.6,0.),(1.7,1.3)):
    naranjo(*giro(*ASUNCION,-.3)(u,v)[:2],1.35)
palmera(*ASUNCION,3.1)
jacaranda(-10.8,-2.2,2.2)
jacaranda(-19.1,.4,2.1)
for i,d in enumerate(steps(-2.6,14.8,1.75)):
    x = -23.84+.09*d+(-.42,.42)[i%2]
    if i in (2,7):
        palmera(x,d,3.3)
    elif i == 5:
        jacaranda(x,d,1.9)
    else:
        naranjo(x,d,verde.uniform(1.25,1.5))
for u in steps(-27.,-1.8,1.7):
    x, y, _ = B(u,-1.25+verde.uniform(-.2,.2))
    if hypot(x-VELETA[0],y-VELETA[1]) > 1.4:
        (naranjo if verde.random() < .7 else jacaranda)(x,y,verde.uniform(1.2,1.5),0)
for x,d,h in ((-28.,-13.,3.6),(-25.4,-13.4,3.2)):
    palmera(x,d,h,0)
for _ in range(500):
    x, d = verde.uniform(-26,15), verde.uniform(-4,16)
    if plots.fits(x,d,.9,.9) and libre(x,d) and x < 7:
        especie = verde.random()
        if especie < .3:
            cipres(x,d,verde.uniform(1.9,2.8))
        elif especie < .5:
            palmera(x,d,verde.uniform(2.5,3.4))
        else:
            naranjo(x,d,verde.uniform(1.2,1.6))
        plots.reserve(x,d,1.5,1.5,0,fixed=True)
# Between the sheds.
for u,v in ((-1.6,-29.8),(-5.1,-29.6),(-9.4,-29.9),(-13.6,-29.6),(-17.9,-29.8),(-21.6,-29.6)):
    naranjo(*B(u,v)[:2],1.35,0)
for u,v,h in ((-9.3,-35.4,4.1),(-6.3,-36.6,3.6),(-12.7,-23.6,4.),(-10.2,-27.4,3.5)):
    palmera(*B(u,v)[:2],h,0)
for u,v,h in ((-9.0,-31.4,2.8),(-10.4,-23.6,2.7)):
    jacaranda(*B(u,v)[:2],h,0)
for u,v,h in ((-9.7,-37.6,3.),(-9.75,-33.4,2.8),(-13.1,-26.2,2.9)):
    cipres(*B(u,v)[:2],h,0)
for u,v,h in ((-6.4,-31.4,1.6),(-6.3,-34.2,1.7),(-12.4,-28.,1.7),(-9.9,-25.4,1.6),(-12.4,-22.2,1.5)):
    naranjo(*B(u,v)[:2],h,0)
for u,v,h in ((5.1,-11.4,3.4),(4.9,-2.2,3.),(1.6,-7.4,2.8),(15.2,-9.8,3.4),(15.4,-28.4,3.3),(-12.8,-6.4,3.2)):
    palmera(*B(u,v)[:2],h,0)
for u,v in ((3.4,-2.6),(2.6,-5.4),(4.6,-5.),(3.9,-8.2),(2.2,-9.6),(4.6,-10.4)):
    naranjo(*B(u,v)[:2],1.4,0)
# The garden: palms, a ficus, jacarandas, cypresses along the wall, box hedges and roses.
for u,v,h in ((7.,-35.2,3.2),(8.7,-37.6,3.6),(6.9,-41.8,3.3),(8.6,-45.6,3.5),(11.6,-41.6,3.2),(16.1,-41.8,3.5),(18.6,-38.6,3.4),(19.8,-43.6,3.6),(12.2,-48.4,3.4),(15.4,-51.,3.3),(12.9,-51.6,3.1)):
    palmera(*B(u,v)[:2],h,0)
for u,v,h in ((7.4,-39.0,2.3),(18.2,-35.6,2.4),(12.1,-46.,2.3),(20.9,-40.8,2.4),(7.3,-49.,2.4),(18.6,-48.4,2.4)):
    jacaranda(*B(u,v)[:2],h,0)
arbol(*B(8.4,-52.4)[:2],2.9,1.3,0,(4,0,2),40,0,.42,.66)
arbol(*B(20.4,-46.4)[:2],2.7,1.25,0,(4,0,2),40,0,.42,.66)
for u in steps(17.2,22.,1.2):
    cipres(*B(u,-34.1)[:2],2.5,0)
for u,v in ((9.,-43.6),(9.,-47.2),(11.2,-44.6),(15.9,-45.4),(18.4,-45.4),(18.4,-41.6),(11.2,-50.4),(15.9,-48.),(15.6,-39.2),(11.4,-38.9)):
    naranjo(*B(u,v)[:2],1.35,0)
seto, flores = city_parts(), city_parts()


def macizo(P, w, l, tonos):
    """A bed of roses in a low hedge of box."""
    for u0,u1,v0,v1 in ((-w/2,w/2,-l/2,-l/2+.12),(-w/2,w/2,l/2-.12,l/2),(-w/2,-w/2+.12,-l/2+.12,l/2-.12),(w/2-.12,w/2,-l/2+.12,l/2-.12)):
        caja(seto,P,u0,u1,v0,v1,-.05,.2,'Boj')
    for _ in range(round(15*w*l)):
        u, v = verde.uniform(-.4,.4)*w, verde.uniform(-.38,.38)*l
        k, t = verde.uniform(.07,.11), verde.uniform(0,pi)
        c, q = k*cos(t), k*sin(t)
        flores.face([P(u-c,v-q,.03),P(u+c,v+q,.03),P(u+.8*c,v+.8*q,.22),P(u-.8*c,v-.8*q,.2)],'5b7f3a')
        flores.face([P(u-k,v-.6*k,.2),P(u+k,v-.6*k,.2),P(u+.7*k,v+.7*k,.26),P(u-.7*k,v+.7*k,.26)],verde.choice(tonos))


for u,v,w,l in ((8.2,-42.4,2.2,1.),(8.2,-44.6,2.2,1.),(12.6,-41.5,1.6,.7),(15.,-41.5,1.6,.7),(12.4,-45.2,1.8,.8),(14.9,-45.2,1.8,.8),(19.2,-41.9,2.,1.),(12.8,-50.,2.,1.)):
    macizo(giro(*B(u,v)[:2],CALLEJA[2]),w,l,verde.sample(('e8587a','d8375a','f3c6d0','f0a13a','f6ead0','c93a86'),3))
for u0,u1,v0,v1 in ((5.95,9.5,-39.66,-39.54),(10.76,16.6,-39.66,-39.54),(17.76,22.9,-39.66,-39.54),(5.95,9.5,-40.76,-40.64),(10.76,16.6,-40.76,-40.64),
                    (17.76,22.9,-40.76,-40.64),(9.5,9.62,-39.54,-34.2),(10.68,10.8,-39.54,-34.2),(9.5,9.62,-54.8,-40.76),(10.68,10.8,-54.8,-40.76)):
    caja(seto,B,u0,u1,v0,v1,-.05,.17,'Boj')
for u in (9.56,10.74):
    for v in (-39.6,-40.7,-45.6,-50.6):
        lathe(seto,*B(u,v)[:2],[(0,.13),(.2,.17),(.36,.19),(.5,.13),(.58,.03)],'Boj',8)
for u,v,w,l in ((12.5,-53.,2.2,1.),(12.4,-47.4,1.5,.7),(7.9,-50.9,1.7,.8)):
    macizo(giro(*B(u,v)[:2],CALLEJA[2]),w,l,verde.sample(('e8587a','d8375a','f3c6d0','f0a13a','f6ead0','c93a86'),3))
for x,d,w in ((9.8,-7.5,1.6),(12.4,-8.4,1.6),(15.,-9.6,1.6),(18.,-9.9,1.4),(20.8,-10.4,1.4)):
    macizo(giro(x,d,-.35,suelo(x,d)+.03),w,.6,('e8587a','f0a13a','f6ead0'))
seto.draw('Clipped hedges',0,0,0)
flores.draw('Terrace flowers • rosales',0,0,0)
bug = city_parts()


def buganvilla(P, u0, u1, z, alto, tonos=('c93a86','c93a86','a62a72','e06aa6','4f7a35')):
    """Bougainvillea that spills over the top of a wall."""
    for _ in range(round(46*(u1-u0))):
        u, y = verde.uniform(u0,u1), verde.uniform(-alto,.14)*verde.random()**.5
        v, k, t = -verde.uniform(.03,.16), verde.uniform(.05,.1), verde.uniform(0,pi)
        e, f = k*cos(t), k*sin(t)
        bug.face([P(u-e,v,z+y-f),P(u+f,v-.03,z+y-e),P(u+e,v,z+y+f),P(u-f,v+.02,z+y+e)],verde.choice(tonos))


muralla_calle = giro(*B(0,-.41)[:2],CALLEJA[2])
for u0,u1 in ((-4.6,-2.8),(-9.4,-7.),(-15.,-13.4),(2.2,3.6),(15.6,17.6),(20.,21.4)):
    buganvilla(muralla_calle,u0,u1,.95,.7)
buganvilla(giro(*B(-6.4,-10.72)[:2],CALLEJA[2]),1.,2.6,1.8,1.3)
buganvilla(giro(*B(-7.2,-28.32)[:2],CALLEJA[2]),-2.,-.95,1.95,1.5)
buganvilla(giro(*B(-11.4,-21.32)[:2],CALLEJA[2]),.8,2.,1.95,1.4)
buganvilla(giro(*B(-10.02,-35.)[:2],CALLEJA[2]+pi/2),-1.4,.6,1.85,1.2)
buganvilla(giro(*B(-13.42,-24.8)[:2],CALLEJA[2]+pi/2),-1.2,.6,1.85,1.2)
buganvilla(giro(*B(13.7,-38.55)[:2],CALLEJA[2]),-2.6,-1.2,1.5,.7)
buganvilla(giro(*B(7.5,-33.7)[:2],CALLEJA[2]),-1.6,.4,.7,.5)
bug.draw('Bougainvillea',0,0,0)
jardin.draw('Alcázar • jardines',0,0,0)

# --- Life --------------------------------------------------------------------------------

group('21  •  Vida')
gente = Random(9)
TRAJES = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')


def corro(name, seed, sitios, z, alto=.33):
    """Small groups of people at (x, d). z gives the ground there."""
    strollers(name,seed,[(x,d,z(x,d),gente.choice((1,2,2,3,3,4))) for x,d in sitios],TRAJES,alto,ground=lambda u,v,_: z(u,v))


llano = lambda h: lambda x,d: h
corro('Escalinata • gente',1,[C(gente.uniform(-2.3,2.3),K*(-1.96-GRADA*(i+.5)))[:2] for i in (0,2,3,5,8,11)],
      lambda x,d: ATRIO-ATRIO*min(1.,max(0.,(-1.96*K-((d-CATEDRAL[1])*cos(CATEDRAL[2])-(x-CATEDRAL[0])*sin(CATEDRAL[2])))/(GRADA*13*K))))
corro('Atrio • gente',2,[C(gente.uniform(-5.2,6.6),gente.uniform(-1.75,-.7))[:2] for _ in range(14)],llano(ATRIO))
corro('Plaza de la Encarnación • gente',3,[C(gente.uniform(-7.,8.),gente.uniform(-6.6,-4.4) if abs(u) > 3.2 else -6.4)[:2] for u in (gente.uniform(-7,8) for _ in range(20))],llano(.02))
corro('Alameda • gente',4,[(x,acera(x)+gente.uniform(.4,.9)*(muro_sur(x)-acera(x)-.6)) for x in (gente.uniform(8.6,22.5) for _ in range(26))],lambda x,d: suelo(x,d)+.03)
corro('Plaza del Arroyo • gente',5,[(PLAZA[0]+gente.uniform(-3.8,3.8),PLAZA[1]+gente.uniform(-1.9,1.9)) for _ in range(12)],lambda x,d: suelo(x,d))
corro('Plaza de la Asunción • gente',12,[(ASUNCION[0]+gente.uniform(-1.5,1.5),ASUNCION[1]+gente.uniform(-1.3,1.3)) for _ in range(9)],lambda x,d: suelo(x,d))
corro('Acera • gente',6,[CALLE.at(CALLE.station(gente.uniform(-28,25)),gente.choice((1.18,-1.18)))[:2] for _ in range(26)],llano(.1))
corro('Calleja • gente',7,[B(gente.uniform(-.45,.45),v)[:2] for v in (-2.4,-5.4,-9.2,-13.4,-19.6,-24.8,-31.6,-37.)],llano(.03))
corro('Patio • gente',8,[B(gente.uniform(6.,14.4),gente.uniform(-20.6,-16.9))[:2] for _ in range(9)]+[B(gente.uniform(5.8,10.),gente.uniform(-28.2,-27.4))[:2] for _ in range(4)],llano(.02))
corro('Jardín • gente',9,[B(gente.uniform(6.4,19.),-40.15)[:2] for _ in range(7)]+[B(10.15,gente.uniform(-50,-42))[:2] for _ in range(4)],llano(.04))
corro('Cuesta • gente',10,[CUESTA.at(gente.uniform(2,19),gente.uniform(-.5,.5))[:2] for _ in range(10)],lambda x,d: suelo(x,d)+.04)
for x,u,tono,taxi in ((-25.5,.45,'b8bfc6',False),(-20.6,-.45,'a83e35',False),(-15.8,.45,'e9e4da',False),(-11.3,-.45,'3f5f7f',False),(-4.4,.45,'white',True),
                      (1.2,-.45,'7f8f9c',False),(9.8,.45,'e9e4da',False),(12.4,-.45,'c9a13c',False),(16.2,.45,'white',True),(20.6,-.45,'44607a',False),(23.2,.45,'a83e35',False)):
    x, d, h = CALLE.at(CALLE.station(x),u)
    saloon('Coche',x,d,.035-tyre_offset(.84),.84,h+(pi if u < 0 else 0),tono,taxi=taxi)
for s,tono in ((3.6,'e9e4da'),(12.6,'5b6b7c')):
    x, d, h = CUESTA.at(s,.4)
    saloon('Coche',x,d,suelo(x,d)+.04-tyre_offset(.8),.8,h,tono)


def caballo(b, P, tono, crin='3a2a22'):
    """A horse that faces +u."""
    b.tube(P(-.16,0,.32),P(.13,0,.33),.075,tono,.07,n=7)
    b.tube(P(.12,0,.35),P(.22,0,.53),.055,tono,.036,n=6)
    b.tube(P(.2,0,.53),P(.33,0,.46),.036,tono,.024,n=6)
    b.tube(P(.09,0,.41),P(.19,0,.57),.018,crin,.012,n=4)
    b.tube(P(-.17,0,.35),P(-.24,0,.14),.024,crin,.014,n=5)
    for u in (-.13,.11):
        for v in (-.045,.045):
            b.tube(P(u,v,.29),P(u+.02,v,0),.024,tono,.016,n=4)


def coche_caballos(b, P, tono, capota='2a2422'):
    """An open carriage with yellow wheels behind one horse."""
    caballo(b,dentro(P,.62,0),tono)
    for v in (-.1,.1):
        b.tube(P(.7,v,.3),P(.02,v,.24),.01,'iron',n=3)
    caja(b,P,-.5,.02,-.15,.15,.2,.33,'iron')
    caja(b,P,-.5,-.4,-.15,.15,.33,.52,capota)
    b.face([P(-.52,-.16,.5),P(-.2,-.16,.64),P(-.2,.16,.64),P(-.52,.16,.5)],capota)
    caja(b,P,-.36,-.22,-.13,.13,.33,.38,'a83e35')
    caja(b,P,-.04,.08,-.12,.12,.33,.42,'timber')
    for u,r in ((-.38,.14),(.0,.11)):
        for v in (-.17,.17):
            b.tube(P(u,v-.008,r),P(u,v+.008,r),r,'e0a92e',n=12)
    lathe(b,*P(.02,0)[:2],[(P(0,0,.42)[2],.05),(P(0,0,.6)[2],.06),(P(0,0,.66)[2],.035),(P(0,0,.72)[2],.03)],'3a3a44',6)


b = city_parts()
for u,v,a,tono in ((3.4,-5.5,-.3,'6b4430'),(5.7,-5.35,-.3,'e6e0d6'),(-4.9,-5.7,2.9,'8a5a3a')):
    x, d, _ = C(u*K,v*K)
    coche_caballos(b,giro(x,d,a,.02),tono)
# Riders on Andalusian greys pass the Alameda.
for x,o in ((7.4,.42),(8.7,.5),(-8.6,-.42)):
    x, d, h = CALLE.at(CALLE.station(x),o)
    P = giro(x,d,h+(pi if o < 0 else 0),.035)
    caballo(b,P,'e6e0d6','b9b2a6')
    lathe(b,x,d,[(.4,.05),(.46,.06),(.68,.065),(.72,.03)],'2f3b4a',6)
    lathe(b,x,d,[(.71,.035),(.79,.035)],'c1845a',6)
    lathe(b,x,d,[(.79,.075),(.8,.075),(.81,.04),(.85,.036)],'8e8a88',9)
b.draw('Coches de caballos',0,0,0)
# Café tables beside the steps and in the squares.
b = city_parts()


def sombrilla(x, d, z, tela, r=.4):
    b.tube((x,d,z),(x,d,z+.66),.014,'timber',n=4)
    b.vertical(x,d,z+.24,z+.27,.14,'joinery',n=8)
    e = [(x+r*cos(i*tau/8),d+r*sin(i*tau/8),z+.54) for i in range(8)]
    for i in range(8):
        b.face([e[i],e[(i+1)%8],(x,d,z+.72)],tela)
    for i in range(4):
        b.block(x+.26*cos(i*tau/4+.5),d+.26*sin(i*tau/4+.5),z+.08,.09,.09,.16,'timber')


for i in range(7):
    sombrilla(*C(K*(3.6+.95*(i%4)+.2*(i//4)),K*(-2.72-.72*(i//4)))[:2],0.,('f1ece2','c5322c')[i%2])
for i in range(6):
    sombrilla(PLAZA[0]-2.6+1.*i,PLAZA[1]+1.5+.25*(i%2),suelo(PLAZA[0],PLAZA[1]+1.5),('f1ece2','3f7f6a')[i%2])
for i,(x,d) in enumerate(((8.7,-6.3),(10.7,-6.9),(13.3,-7.7),(15.3,-8.7),(16.7,-8.2))):
    sombrilla(x,d,suelo(x,d)+.03,('f1ece2','e0a92e')[i%2])
b.draw('Terrazas',0,0,0)
tricolour('Alcázar • bandera',TORRE_S[0]+.02,TORRE_S[1],6.3,.95,('1f7a4a','f6f2ea','1f7a4a'),.12)
b = city_parts()
for u in (1.7,2.5,3.3):
    b.vertical(*B(u,-1.15)[:2],0,2.7,.022,'white',.014,n=5)
b.draw('Bodega • mástiles',0,0,0)
for i,(u,p) in enumerate(((1.7,('c8332c','f0c02f','f0c02f','c8332c')),(2.5,('1f7a4a','f6f2ea','1f7a4a')),(3.3,('c5271f',)))):
    tricolour('Bodega • bandera',*B(u,-1.15)[:2],2.66,.62,p,.14+.05*i)

# --- Light -------------------------------------------------------------------------------

group('22  •  Luz')
postes = city_parts()


def farol(x, d, luz=0., h=1.05, z=None):
    """An iron lantern. Only some carry a real lamp, the others just a bright head."""
    z = suelo(x,d) if z is None else z
    lathe(postes,x,d,[(z-.05,.06),(z+.12,.05),(z+.14,.024),(z+h,.016)],'iron',6)
    postes.vertical(x,d,z+h-.02,z+h+.12,.045,'opal',.075,n=6)
    postes.vertical(x,d,z+h+.12,z+h+.2,.095,'iron',.015,n=6)
    if luz:
        lamp('Farol',xyz(x,d,z+h-.05),luz,.12,'ffbe78')


def foco(ort, ziel, power, size=.35, tint='ffcb8a'):
    """A floodlight at (x, d, z), aimed at another point."""
    lamp('Foco',xyz(*ort),power,size,tint,xyz(*ziel)).data.spread = 1.7


L = 32.
for i,x in enumerate(steps(-28.5,24.5,3.1)):
    p = CALLE.at(CALLE.station(x),1.45 if i%2 else -1.45)[:2]
    farol(*p,L if i%2 == 0 else 0.,z=.1)
for i,(u,v) in enumerate(((-4.6,-1.3),(-2.9,-1.3),(2.9,-1.3),(4.7,-1.3),(6.7,-1.3),(-5.0,3.),(7.0,3.4),(7.0,8.))):
    farol(*C(K*u,K*v)[:2],L if i in (0,2,4,6) else 0.,z=ATRIO)
for i,x in enumerate(steps(9.4,22.6,2.2)):
    d = acera(x)+.42*(muro_sur(x)-acera(x))
    farol(x,d,L if i%2 == 0 else 0.)
for i,(x,d) in enumerate(((-17.9,-1.5),(-14.6,-.3),(-11.4,-1.4))):
    farol(x,d,1.2*L if i != 1 else 0.)
for i,s in enumerate(steps(2.5,20.,2.9)):
    farol(*CUESTA.at(s,.98)[:2],L if i%2 == 0 else 0.)
for i,(u,v) in enumerate(((5.8,-18.),(14.6,-17.8),(6.,-25.),(14.4,-22.6),(9.9,-28.2),(11.,-36.),(11.,-43.),(18.,-43.),(5.1,-7.6),(4.4,-1.4),(-8.1,-30.),(-11.9,-22.7),(11.,-49.6))):
    farol(*B(u,v)[:2],1.25*L if i in (0,2,3,5,6,7,8,10,11,12) else 0.,z=0)
# Lanterns hang from the trellis of the lane.
for i,v in enumerate((-49.,-43.,-37.,-32.4,-29.9,-27.4,-21.4,-15.6,-11.8,-6.4)):
    p = B(.0,v,1.44)
    postes.vertical(p[0],p[1],p[2],p[2]+.1,.045,'opal',.055,n=6)
    postes.vertical(p[0],p[1],p[2]+.1,1.74,.008,'iron',n=3)
    if i in (1,4,6,8,9):
        lamp('Farol',xyz(p[0],p[1],p[2]-.08),20.,.1,'ffbe78')
for x,d in ((-20.8,3.9),(-26.4,6.6),(-7.2,10.6),(-12.4,11.2),(2.,13.2),(16.4,14.6),(23.2,12.),(-29.,-.6)):
    farol(x,d,1.1*L)
# Floodlights: the front, the dome, the tower, the walls, the hall, the vane.
c = lambda u,v,z: C(K*u,K*v,ATRIO+K*z)
foco(c(-3.2,-3.4,.2),c(-2.,0,2.2),60.,.5)
foco(c(3.4,-3.4,.2),c(2.,0,2.2),52.,.5)
foco(c(0,-3.,.4),c(0,0,2.6),46.,.5)
foco(c(-2.,2.5,3.3),c(-.4,7.,6.2),44.,.4)
foco(c(2.,2.5,3.3),c(.4,7.,6.2),44.,.4)
foco(c(0,4.4,4.8),c(0,7.2,6.6),26.,.3)
foco(c(7.6,-.4,.2),c(6.1,1.8,4.),52.,.4)
foco(c(4.6,-.6,.2),c(5.6,1.8,4.4),44.,.4)
foco(c(6.6,7.6,.4),c(4.2,7.4,2.6),30.,.4)
for x,z in ((9.4,.5),(12.6,.5),(15.,.4)):
    foco((x,muro_sur(x)-1.5,z),(x+.2,muro_sur(x),2.1),26.,.4)
foco((18.2,-7.1,.3),(16.2,-6.4,3.6),34.,.4)
foco((21.,-4.6,.6),(20.6,-2.7,2.),26.,.4)
foco((*Z(4.1,5.8)[:2],1.),(*Z(4.1,7.2)[:2],3.),26.,.4)
foco((*Z(2.4,1.3)[:2],1.),(*Z(2.4,2.8)[:2],3.2),18.,.3)
foco((CONCHA[0]-1.6,CONCHA[1]-6.4,.3),(CONCHA[0],CONCHA[1]-3.6,1.2),34.,.5)
foco((VELETA[0]-.6,VELETA[1]-2.1,3.1),(VELETA[0],VELETA[1],5.4),16.,.3,'ffe2b8')
foco((VELETA[0]+.9,VELETA[1]-1.9,3.1),(VELETA[0],VELETA[1],5.4),12.,.3,'ffe2b8')
foco((-13.2,-.8,.4),(-14.2,1.9,2.),30.,.4)
postes.draw('Faroles',0,0,0)
holz.draw('Bark',0,0,0)
