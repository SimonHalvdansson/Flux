"""Potsdam. Sanssouci from the south, over the Great Fountain and the vineyard, looking due north (0 to 5 degrees).

The axis of the garden leans six degrees to the right of the view, so that the jet stands beside the stairs and not in front
of them. The palace turns its garden front to the viewer: three windows in the oval bow, six on either side, 36 herms in
pairs between them. In front of it six concave terraces with 28 glazed niches each, the stairs, the parterre with the
French Rondel, the main avenue across it and the ditch of the park with its bridge.

As on the map the historic windmill and the New Chambers stand to the left of the palace, the Picture Gallery to the right,
the Ruinenberg behind it on the line of the court of honour. The Orangery and the church of Bornstedt lie to the north-west,
the Belvedere on the Pfingstberg to the north-east, beyond the gallery. All of them are pulled in to the picture, as are the Chinese House
(south-west of the palace) and the Church of Peace with its pond (south-east) in the lower corners.

One metre here is about 5.9 m at the palace, somewhat more along the axis: the terraces and the parterre are shortened.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_material
from civic import lathe, strollers
from country_homes import Frame, finish
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline, aim = 12.2, -.2
slope = radians(incline)
aim_camera(xyz(0,-focus*cos(slope),aim+focus*sin(slope)),incline,480)
import backdrop as bd

lens = bd.Lens()
NEIGUNG = 6.
tau = radians(NEIGUNG)


def park(t, r):
    """A point t metres east and r metres north of the middle of the garden front."""
    return t*cos(tau)+r*sin(tau), r*cos(tau)-t*sin(tau)


def lage(x, d):
    return x*cos(tau)-d*sin(tau), x*sin(tau)+d*cos(tau)


def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- Terraces: six walls H high, P apart, bent back in the middle --------------------------------------------------
H, P, OBEN, BUCHT, BREIT, TREPPE = .52, 1.56, -3.1, 2.8, 10.7, 1.16
TIEF = -6*H                       # the parterre
BRUNNEN, BECKEN, RONDELL = -19.7, 3.05, 5.5
GRABEN = 1.05                     # half the width of the ditch


def kante(k, t):
    """Where wall k stands. Wall 0 carries the palace terrace."""
    return OBEN-P*k-BUCHT*(t/BREIT)**2


def graben(t):
    return -33.9+.55*sin(.21*t+.6)+.25*sin(.47*t)


# Level plots beside the axis: (t, r, half width, half depth, level).
GALERIE, HOF, GARTEN = 16.9, -1.35, -2.25
TEEHAUS, FRIEDEN, TEICH = (-13.8,-41.4), (13.2,-41.6), (9.7,-48.4,4.9,2.7)
MUEHLE = -8.7,11.
EBEN = ((*TEEHAUS,3.,2.7),(*FRIEDEN,6.,2.8))


def boden(t, r):
    """The natural slope, in the axes of the garden."""
    if r > 1.:
        return 0.
    s = abs(t)
    if s < BREIT+.12:
        # Below the terraces the ground runs just under their treads.
        if r < kante(5,s):
            return TIEF
        return max(TIEF-.02,min(0.,-H*(1+(OBEN-BUCHT*(s/BREIT)**2-r)/P)-.16))
    hang = TIEF*glatt((-1.-r)/13.2)
    # The two galleries stand half way down, with a garden below each of them.
    stufe = HOF*glatt((.9-r)/1.6)+(GARTEN-HOF)*glatt((-5.1-r)/.5)+(TIEF-GARTEN)*glatt((-9.4-r)/3.4)
    return hang+(stufe-hang)*glatt((s-12.)/.7)


def hoehe(x, d):
    t, r = lage(x,d)
    z = boden(t,r)
    if r < -35.:
        # Meadows roll a little towards the viewer.
        w = glatt((graben(t)-1.6-r)/6)
        z += w*(.16*sin(.33*t+.4)*sin(.27*r)+.12*sin(.19*t-.31*r))
    if abs(r-graben(t)) < 2.4:
        z -= .62*(1-glatt((abs(r-graben(t))-.72*GRABEN)/.75))
    for a,b,w,l in EBEN:
        z += (TIEF-z)*(1-glatt((hypot((x-a)/w,(d-b)/l)-.9)/.4))
    a, b, w, l = TEICH
    q = hypot((x-a)/w,(d-b)/l)
    if q < 1.5:
        z += (TIEF-z)*(1-glatt((q-1.1)/.4))-.5*(1-glatt((q-.86)/.3))
    q = hypot(t,r-BRUNNEN)
    if q < BECKEN+.1:
        z -= .3
    return z


# --- Materials ------------------------------------------------------------------------------------------------------
group('09  •  Putz, Sandstein, Kupfer und Glas')
surface('Schlossgelb','f5b935',.72,texture=('e09a22',(3.2,3.2,4.2),.004))
surface('Galeriegelb','efc765',.74,texture=('d9aa49',(3.,3.,4.),.004))
surface('Sandstein','e4dac6',.72,texture=('bfb092',(5.,5.,6.),.006))
surface('Figurenstein','d9ccb2',.76,texture=('a3937a',(9.,9.,9.),.008))
surface('Marmor','f6f3ec',.38,texture=('dcd8d0',(7.,7.,7.),.003))
surface('Treppenstein','ddd0b6',.8,texture=('bfae8f',(6.,6.,6.),.004))
surface('Setzstufe','bba985',.85,texture=('9f8c68',(6.,6.,6.),.004))
surface('Mauerdecke','cfbf9b',.8,texture=('ab996f',(5.,5.,6.),.006))
surface('Mauerputz','c9b27c',.86,texture=('9f8750',(3.,3.,5.),.01))
surface('Kies','dfcba2',.94,texture=('c5ae82',(5.,5.,5.),.004))
surface('Kupferdach','8fb0a0',.5,.25,('6f9484',(2.6,2.6,2.6),.004))
surface('Kuppelkupfer','74b9a0',.42,.3,('4c937c',(3.4,3.4,2.2),.008))
surface('Gold','e8b53e',.3,.75,('b9852a',(8.,8.,8.),.003))
surface('Rahmenweiß','f7f3e8',.6)
surface('Nischenweiß','e4e8dc',.62)
surface('Laubengrün','3f7a5e',.55,.1,('2a5a44',(9.,9.,9.),.004))
surface('Buchs','5d8038',.95,texture=('32501f',(10.,10.,10.),.03))
surface('Eibe','3f6334',.95,texture=('21401f',(12.,12.,12.),.03))
surface('Orangenlaub','4d7a34',.9,texture=('2c5220',(14.,14.,14.),.03))
surface('Orange','ef8a26',.6)
surface('Kübel','f3efe2',.7)
surface('Spalier','618a38',.95,texture=('355722',(11.,11.,11.),.04))
surface('Rasen','86ad4c',.95,texture=('6b9440',(1.7,1.7,1.7),.012))
surface('Wasserstein','cfc2a8',.6,texture=('a5977c',(4.,4.,4.),.004))
surface('Schiefergrau','7b838c',.6,.1,('5f6770',(4.,4.,4.),.004))
surface('Schatten','2a2420',.95)


def scheibe(name, tone, shade, glut=0., licht='ffb55c'):
    """Window glass. With glut it is plain by day and lit from dusk to dawn."""
    mat = surface(name,tone,.18,.38,(shade,(3.,3.,3.),.001),1. if glut else 0)
    if glut:
        bs = mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(licht)
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',glut*dict(night=1.,dusk=.75,evening=.13,dawn=.4,day=0.)[phase],frame)
    return mat


scheibe('Fensterglas','5b6c78','3d4c57')
scheibe('Fensterlicht','66757d','4a5861',1.15,'ffa94a')
scheibe('Nischenglas','4d6a6c','2f4a4a')
scheibe('Nischenlicht','557272','36504e',.75,'ffc46e')


def blumen(name, tones, grid=9.):
    """A bed in flower: small spots of colour among green leaves."""
    mat = surface(name,tones[0],.9)
    g = bd._Graph(mat)
    at = g.node('NewGeometry').outputs['Position']
    cells = g.node('TexVoronoi',at,None,grid)
    ramp = g.node('ValToRGB',g.node('SeparateColor',cells.outputs['Color']).outputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ramp.color_ramp.elements
    while len(stops) < len(tones):
        stops.new(.5)
    for i,(stop,tone) in enumerate(zip(stops,tones)):
        stop.position, stop.color = i/len(tones), color(tone)
    spot = g.node('MapRange',cells.outputs['Distance'],.2,.5,1.,.35).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(spot,color('4a6a30'),ramp.outputs[0]))
    return mat


blumen('Beet rot',('d9382c','f0683c','c92f4a','f5c13c','d9382c'))
blumen('Beet bunt',('f3c93e','e9569a','fbf4ea','8d5fc0','ef7a34','fbf4ea'))
blumen('Beet blau',('6a62c8','fbf4ea','8f86dd','f1d058','5a55b4'))

# The ground: forest floor and meadow by the shader, gravel where the mesh says so.
surface('Parkboden','7f9f49',.95,texture=('5f8138',(1.4,1.4,1.4),.02))
_g = bd._Graph(material('Parkboden'))
_gras = _g.bs.inputs['Base Color'].links[0].from_socket
_gras = _g.blend(_g.node('MapRange',_g.noise(.3,2.),.45,.64,0.,.5).outputs[0],_gras,color('b3b864'))
_wald = _g.blend(_g.noise(1.2,4.),color('3f5428'),color('63803a'))
_grund = _g.blend(_g.node('Attribute',attribute_name='Wald').outputs['Fac'],_gras,_wald)
_kies = _g.blend(_g.noise(4.,3.),color('d6c096'),color('eedfbd'))
_g.set(_g.bs.inputs['Base Color'],_g.blend(_g.node('Attribute',attribute_name='Kies').outputs['Fac'],_grund,_kies))
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .012
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .08
_ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
_ramp.elements[0].color, _ramp.elements[1].color = color('2f6470'),color('63a0a4')


# --- Shapes -----------------------------------------------------------------------------------------------------------
garten = Frame('Garten',0,0,0,-NEIGUNG)


def zug(f, line, profil, mat, *, ring=False, kappen=True):
    """Sweep a profile of (outwards, up) points along a line of (x, d) or (x, d, z). Seen from outside the line runs from
    left to right, a ring counterclockwise from above. The profile starts at the outer foot."""
    n, m, vs = len(line), len(profil), []
    for i,p in enumerate(line):
        out = []
        for a,b in ((line[i-1],p),(p,line[(i+1)%n])):
            long = hypot(b[0]-a[0],b[1]-a[1])
            if (ring or 0 < i or a is p) and (ring or i < n-1 or b is p) and long > 1e-6:
                out.append(((b[1]-a[1])/long,(a[0]-b[0])/long))
        (a,b), (c,e) = out[0], out[-1]
        k = 1/max(.35,1+a*c+b*e)
        z = p[2] if len(p) > 2 else 0.
        vs += [(p[0]+(a+c)*k*o,p[1]+(b+e)*k*o,z+h) for o,h in profil]
    fs = [(i*m+j,(i+1)%n*m+j,(i+1)%n*m+j+1,i*m+j+1) for i in range(n if ring else n-1) for j in range(m-1)]
    if kappen and not ring and m > 2:
        fs += [tuple(range(m)),tuple(range(n*m-1,n*m-m-1,-1))]
    f.shape(vs,fs,mat)


def flaeche(f, outline, z, mat, rand=.05):
    """A level plot with a low edge. The outline runs counterclockwise from above."""
    f.shape([(x,d,z) for x,d in outline],[tuple(range(len(outline)))],mat)
    if rand:
        zug(f,outline,[(0,z-rand),(0,z)],mat,ring=True)


def hecke(f, line, w, h, mat='Buchs', *, z=0., ring=False):
    """A clipped hedge with slightly battered sides."""
    zug(f,line,[(w/2,z-.04),(w/2-.012,z+h),(-w/2+.012,z+h),(-w/2,z-.04)],mat,ring=ring)


def dreh(f, x, d, rows, mat, n=8, stretch=1.):
    """A turned shape through (height, radius) rows."""
    ring = [(cos(2*pi*(j+.5)/n),stretch*sin(2*pi*(j+.5)/n)) for j in range(n)]
    f.shape([(x+u*r,d+v*r,z) for z,r in rows for u,v in ring],
            [(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(rows)-1) for j in range(n)]
            +[tuple(range((len(rows)-1)*n,len(rows)*n))],mat)


def rahmen(f, p, q, z=0.):
    """The frame of a wall from p to q, seen from outside from left to right, and its length."""
    return f.child((p[0]+q[0])/2,(p[1]+q[1])/2,z,degrees(atan2(q[1]-p[1],q[0]-p[0]))), hypot(q[0]-p[0],q[1]-p[1])


def bogenlinie(x, d, r, a0, a1, n):
    """Points on a circle, angles in degrees counterclockwise from the east."""
    return [(x+r*cos(radians(a0+(a1-a0)*i/n)),d+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def vase(f, x, d, z, h, mat='Sandstein', n=7):
    f.box(x,d,z+.07*h,.34*h,.34*h,.14*h,mat)
    dreh(f,x,d,[(z+.14*h,.1*h),(z+.24*h,.07*h),(z+.36*h,.2*h),(z+.62*h,.27*h),(z+.72*h,.17*h),(z+.8*h,.24*h)],mat,n)


def figur(f, x, d, z, h, mat, look, *, n=6, arme=2):
    """A draped figure on its own feet, weight on one leg."""
    lean, turn = look.uniform(-.05,.05)*h, look.uniform(0,2*pi)
    c, s = cos(turn), sin(turn)
    rows = ((0.,.13,0.),(.18,.12,.2),(.42,.12,.6),(.5,.135,.9),(.58,.105,1.),(.74,.135,.8),(.81,.09,.6),(.845,.045,.5))
    vs = [(x+lean*q+w*h*cos(2*pi*j/n),d+.72*w*h*sin(2*pi*j/n),z+v*h) for v,w,q in rows for j in range(n)]
    f.shape(vs,[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(len(rows)-1) for j in range(n)]+[tuple(range((len(rows)-1)*n,len(rows)*n))],mat)
    f.lump(x+.5*lean,d,z+.915*h,.058*h,.062*h,.078*h,mat,n=6)
    for q in (-1,1)[:arme]:
        hoch = look.random()
        a = (x+.7*lean+q*.12*h,d,z+.775*h)
        b = (a[0]+q*.09*h,d-.03*h*s,z+(.62+.24*hoch)*h)
        f.tube(a,b,.036*h,mat,.03*h,n=5)
        f.tube(b,(b[0]-q*(.1-.16*hoch)*h,d-.13*h*abs(c),z+(.54+.5*hoch)*h),.03*h,mat,.02*h,n=5)


def baumchen(f, x, d, z, h, look, *, kuebel=True):
    """A small orange tree, in its white tub for the summer."""
    if kuebel:
        f.box(x,d,z+.13*h,.3*h,.3*h,.26*h,'Kübel')
        f.box(x,d,z+.265*h,.25*h,.25*h,.01*h,'Schatten')
    f.tube((x,d,z+.2*h),(x,d,z+.6*h),.022*h,'Rinde',.018*h,n=4)
    f.lump(x,d,z+.77*h,.215*h,.215*h,.23*h,'Orangenlaub',look,n=6)
    for i in range(4):
        a, e = look.uniform(pi,2*pi), look.uniform(-.5,.8)
        f.lump(x+.21*h*cos(a)*cos(e),d+.21*h*sin(a)*cos(e),z+(.77+.21*sin(e))*h,.034*h,.034*h,.034*h,'Orange',n=4,bands=2)


surface('Rinde','7a5f45',.9,texture=('4e3a29',(8.,8.,3.),.01))

# --- Ground -------------------------------------------------------------------------------------------------------------
group('10  •  Park Sanssouci')
NORD = 13.                        # from here on the ground belongs to the districts in the north
wege = []


def kurve(points, step=.5):
    """A smooth way through (x, d) points."""
    p = [points[0],*points,points[-1]]
    out = []
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        n = max(2,int(hypot(c[0]-b[0],c[1]-b[1])/step))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3)
                             for k in (0,1)))
    return out+[points[-1]]


def weg(name, points, width, lift=.05, mat='Kies'):
    """A path over the ground through points in the axes of the garden. The woods keep clear of it."""
    line = kurve([park(*p) for p in points])
    vs, n = [], 4
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        long = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        p, q = (b[1]-a[1])/long, -(b[0]-a[0])/long
        for j in range(n+1):
            s = (j/n-.5)*width
            u, v = x+p*s, d+q*s
            vs.append(xyz(u,v,hoehe(u,v)+lift*(1. if 0 < j < n else -.6)))
    wege.append((line,width/2))
    return mesh(name,vs,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(line)-1) for j in range(n)],mat,True)


def neben_weg(x, d):
    """Distance to the edge of the nearest path."""
    return min((min(hypot(x-a,d-b) for a,b in line)-half for line,half in wege),default=99.)


# Clearings (t, r, half width, half depth): oval meadows in the front, plots of the pavilion, church and mill.
lichtungen = [(4.2,-41.5,5.4,3.6),(-4.6,-45.,3.6,4.6),(6.,-50.,4.6,3.2)]


def offen(t, r):
    """1 in the open, 0 under trees."""
    s = abs(t)
    if (s < 8.7 and -33. < r < -11.) or (s < 12.4 and -15.2 < r <= -11.) or (s < 12.6 and -11. < r < 4.6):
        return 1.
    if s < 21.9 and -11.2 < r < 1.4:
        return 1.
    if s < 23.8 and BRUNNEN-2.6 < r < BRUNNEN+2.3:
        return 1.
    best = 0.
    if r > 3.:
        # The court of honour and the view from there to the Ruinenberg.
        best = max(best,1-glatt((s-(4.6 if r < 8 else 1.5+.012*r))/.6))
    x, d = park(t,r)
    for a,b,w,l in lichtungen:
        best = max(best,1-glatt((hypot((t-a)/w,(r-b)/l)-.82)/.3))
    for (a,b),w,l in ((TEEHAUS,3.3,2.9),((FRIEDEN[0]+.9,FRIEDEN[1]),5.4,2.9)):
        best = max(best,1-glatt((hypot((x-a)/w,(d-b)/l)-.9)/.25))
    best = max(best,1-glatt((hypot((x-TEICH[0])/(TEICH[2]+.9),(d-TEICH[1])/(TEICH[3]+.8))-.96)/.12))
    best = max(best,1-glatt((hypot(t-MUEHLE[0],r-MUEHLE[1])-1.9)/.6))
    return max(best,1-glatt((abs(r-graben(t))-1.5)/.4))


NX, ND = 210, 226
vs, kies, wald = [], [], []
for i in range(NX+1):
    for j in range(ND+1):
        d = -72.+(NORD+72.)*j/ND
        x = (2*i/NX-1)*(lens.reach(d)+3)
        t, r = lage(x,d)
        vs.append(xyz(x,d,hoehe(x,d)))
        s = abs(t)
        formal = (s < 8.2 and -28.7 < r < -10.) or (s < 11.9 and -14.6 < r < 2.9) or (12.8 < s < 21. and -5. < r < -1.)
        kies.append(1. if formal else 0.)
        wald.append(1-offen(t,r))
s = ND+1
ob = mesh('Castle hill',vs,[(i*s+j,i*s+j+s,i*s+j+s+1,i*s+j+1) for i in range(NX) for j in range(ND)],'Parkboden',True)
for name,data in (('Kies',kies),('Wald',wald)):
    ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',data)

# --- The vineyard ----------------------------------------------------------------------------------------------------------
group('20  •  Weinberg')
rng = Random(1744)
NISCHEN = 14
wein = Frame('Weinberg',0,0,0,-NEIGUNG)
beete = Frame('Weinberg • Rasen und Reben',0,0,0,-NEIGUNG)
kegel = Frame('Weinberg • Eiben und Orangen',0,0,0,-NEIGUNG)
PFEILER = TREPPE+.2


def niveau(k):
    return -H*k


def bogen(k, a, b, n, vor=0.):
    """The line of wall k from a to b, moved `vor` metres down the slope."""
    return [(a+(b-a)*i/n,kante(k,a+(b-a)*i/n)-vor) for i in range(n+1)]


for k in range(6):
    zo, zu = niveau(k), niveau(k+1)
    for s in (-1,1):
        rand = sorted((s*PFEILER,s*BREIT))
        for i in range(NISCHEN):
            a, b = (rand[0]+(rand[1]-rand[0])*q/NISCHEN for q in (i,i+1))
            f, w = rahmen(wein,(a,kante(k,a)),(b,kante(k,b)),zu)
            f.face([(-w/2,0,-.1),(w/2,0,-.1),(w/2,0,H),(-w/2,0,H)],'Mauerputz')
            # A glazed niche: stone sill, white frame, six panes.
            n, u, o = .225, .05, .448
            f.face([(-n,-.014,u),(n,-.014,u),(n,-.014,o),(-n,-.014,o)],'Nischenlicht' if (i*7+k*5+s) % 4 == 0 else 'Nischenglas')
            for x0,x1,z0,z1 in ((-n-.014,-n+.012,u-.02,o+.018),(n-.012,n+.014,u-.02,o+.018),(-n+.012,n-.012,o-.008,o+.018),(-n+.012,n-.012,u-.02,u+.008)):
                f.shape([(x,y,z) for y in (-.05,0.) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))],
                        [(0,1,2,3),(3,2,6,7),(4,0,3,7),(1,5,6,2)],'Nischenweiß')
            for x in (-n/3,n/3):
                f.face([(x-.0065,-.03,u),(x+.0065,-.03,u),(x+.0065,-.03,o),(x-.0065,-.03,o)],'Nischenweiß')
            f.face([(-n,-.032,u+.255),(n,-.032,u+.255),(n,-.032,u+.268),(-n,-.032,u+.268)],'Nischenweiß')
            # Vines and figs on the wall between the niches.
            if i < NISCHEN-1:
                m = 9
                rebe = [(w/2+(.112+rng.uniform(-.02,.02))*cos(2*pi*j/m),-.036,.27+(.25+rng.uniform(-.05,.04))*sin(2*pi*j/m)) for j in range(m)]
                f.face(rebe,'Spalier')
        n = 14
        zug(wein,bogen(k,*rand,n),[(.05,zo-.05),(.05,zo+.03),(-.11,zo+.03),(-.11,zo-.02)],'Mauerdecke')
        # The lawn on the edge of the terrace, with yews and orange trees by turns.
        line = bogen(k,rand[0],rand[1]-.02*s,n)
        beete.shape([(t,r+q,zo+h) for t,r in line for q,h in ((.13,.004),(.13,.035),(.62,.035),(.62,.004))],
                    [(i*4+j,i*4+4+j,i*4+5+j,i*4+1+j) for i in range(n) for j in range(3)]+[(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)],'Rasen')
        for i in range(15):
            t = s*(PFEILER+.3+i*(BREIT-PFEILER-.6)/14)
            r = kante(k,t)+.37
            if i%2 == 0:
                dreh(kegel,t,r,[(zo+.02,.13),(zo+.07,.15),(zo+.3,.075),(zo+.5,.012)],'Eibe',7)
            else:
                baumchen(kegel,t,r,zo+.03,.5,rng)
        # Treads, a hand's breadth above the natural slope.
        if k < 5:
            hinten, vorn = bogen(k,*rand,n), bogen(k+1,*rand,n)
            wein.shape([(t,r,zu) for t,r in vorn]+[(t,r,zu) for t,r in hinten],
                       [(i,i+1,n+2+i,n+1+i) for i in range(n)],'Kies')
    if not k:
        n = 28
        vorn = bogen(0,-BREIT,BREIT,n)
        wein.shape([(t,r,.012) for t,r in vorn]+[(t,-1.,.012) for t,r in vorn],[(i,i+1,n+2+i,n+1+i) for i in range(n)],'Kies')
    # The end walls towards the ramps, stepped like the terraces.
    for s in (-1,1):
        t = s*(BREIT+.09)
        a, b = kante(k,BREIT)-.05, (kante(k-1,BREIT)-.05 if k else -1.4)
        wein.box(t,(a+b)/2,(zo-.9+zo+.1)/2,.18,b-a,1.,'Mauerputz')
        wein.box(t,(a+b)/2,zo+.12,.24,b-a+.02,.05,'Sandstein')

# The stairs: six flights of eleven treads between sloping cheeks, landings of stone between them.
LAUF, STUFEN = .98, 12
treppe = Frame('Weinberg • Treppe',0,0,0,-NEIGUNG)
for k in range(6):
    zo, zu = niveau(k), niveau(k+1)
    oben, tritt, hoch = kante(k,0.), LAUF/(STUFEN-1), H/STUFEN
    weit = [(oben-j*tritt,zo-(j+q)*hoch) for j in range(STUFEN) for q in (0,1)]
    vs = [(t,r,z) for r,z in weit for t in (-TREPPE,TREPPE)]
    for q,mat in enumerate(('Setzstufe','Treppenstein')):
        treppe.shape(vs,[(i*2+2,i*2+3,i*2+1,i*2) for i in range(q,len(weit)-1,2)],mat)
    for s in (-1,1):
        a, b = sorted((s*TREPPE,s*PFEILER))
        aussen = [(oben+.1,zu-.1),(oben-LAUF-.12,zu-.1),(oben-LAUF-.12,zu+.13),(oben-LAUF,zu+.13),(oben+.02,zo+.09),(oben+.1,zo+.09)]
        m = len(aussen)
        treppe.shape([(t,r,z) for t in (a,b) for r,z in aussen],
                     [tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(m+i,m+(i+1)%m,(i+1)%m,i) for i in range(m)],'Sandstein')
        treppe.box((a+b)/2,oben-LAUF-.22,zu+.1,.24,.24,.36,'Sandstein')
        treppe.box((a+b)/2,oben-LAUF-.22,zu+.3,.28,.28,.05,'Sandstein')
        vase(treppe,(a+b)/2,oben-LAUF-.22,zu+.325,.3)
    if k < 5:
        treppe.shape([(t,r,zu+.004) for t,r in ((-PFEILER,kante(k+1,0.)),(PFEILER,kante(k+1,0.)),(PFEILER,oben-.02),(-PFEILER,oben-.02))],[(0,1,2,3)],'Treppenstein')


# --- The palace ------------------------------------------------------------------------------------------------------------
group('30  •  Schloss Sanssouci')
schloss = Frame('Schloss Sanssouci',0,0,0,-NEIGUNG)
zier = Frame('Schloss Sanssouci • Bauschmuck',0,0,0,-NEIGUNG)
LANG, HAUS = 8.2, 2.7
MITTE, OVAL_A, OVAL_B = .36, 1.72, 1.46          # the oval hall
WAND, GESIMS, BRUST = 1.44, 1.68, 1.98


def oval(phi, vor=0.):
    """A point of the bow, phi in degrees from its middle."""
    return (OVAL_A+vor)*sin(radians(phi)), MITTE-(OVAL_B+vor)*cos(radians(phi))


RUND = degrees(np.arccos(MITTE/OVAL_B))            # here the bow leaves the straight front


def wand(f, w, z0, z1, mat, tueren=(), *, tief=.12, glas='Fensterlicht', n=8, laibung='Sandstein', sprossen='Rahmenweiß'):
    """A wall with arched French windows (x, foot, width, crown). Bars stand at a third of the pane, never in its middle."""
    x = -w/2
    for a,fuss,b,krone in [*tueren,(w/2,z0,0.,z1)]:
        l, r = a-b/2, a+b/2
        if l-x > .001:
            f.face([(x,0,z0),(l,0,z0),(l,0,z1),(x,0,z1)],mat)
        x = r
        if not b:
            break
        if fuss-z0 > .001:
            f.face([(l,0,z0),(r,0,z0),(r,0,fuss),(l,0,fuss)],mat)
        kampf = krone-b/2
        rund = [(a-b/2*cos(pi*i/n),kampf+b/2*sin(pi*i/n)) for i in range(n+1)]
        innen = [(a-(b/2-.035)*cos(pi*i/n),kampf+(b/2-.035)*sin(pi*i/n)) for i in range(n+1)]
        for (p,h),(q,k),(u,g),(v,e) in zip(rund,rund[1:],innen,innen[1:]):
            f.face([(p,0,h),(q,0,k),(q,0,z1),(p,0,z1)],mat)
            f.face([(p,0,h),(p,tief,h),(q,tief,k),(q,0,k)],laibung)
            f.face([(u,tief-.03,g),(v,tief-.03,e),(q,tief-.03,k),(p,tief-.03,h)],sprossen)
        f.face([(l,0,fuss),(l,tief,fuss),(l,tief,kampf),(l,0,kampf)],laibung)
        f.face([(r,0,fuss),(r,0,kampf),(r,tief,kampf),(r,tief,fuss)],laibung)
        f.face([(l,0,fuss),(r,0,fuss),(r,tief,fuss),(l,tief,fuss)],laibung)
        f.face([(l,tief,fuss),(r,tief,fuss)]+[(p,tief,h) for p,h in rund[::-1]],glas)
        y = tief-.03
        for p,q in ((l,l+.035),(r-.035,r),(a-b/6-.011,a-b/6+.011),(a+b/6-.011,a+b/6+.011)):
            f.face([(p,y,fuss),(q,y,fuss),(q,y,kampf),(p,y,kampf)],sprossen)
        for q in (.0,.31,.64,.985):
            h = fuss+(kampf-fuss)*q
            f.face([(l+.035,y-.004,h),(r-.035,y-.004,h),(r-.035,y-.004,h+.024),(l+.035,y-.004,h+.024)],sprossen)


def herme(f, x, y, z, h, look):
    """A bacchant grown out of a pillar, both arms under the cornice."""
    vs, fs = [], []
    for v,w,t in ((0.,.13,.1),(.05,.13,.1),(.055,.085,.075),(.46,.12,.1),(.5,.15,.12),(.6,.12,.1),(.72,.17,.12),(.79,.12,.09),(.82,.05,.05)):
        vs += [(x+a*w*h/2,y+b*t*h/2,z+v*h) for a,b in ((-1,-.6),(-.5,-1),(.5,-1),(1,-.6),(1,1),(-1,1))]
    fs = [(i*6+j,i*6+(j+1)%6,i*6+6+(j+1)%6,i*6+6+j) for i in range(8) for j in range(6)]
    f.shape(vs,fs,'Figurenstein')
    f.lump(x+look.uniform(-.01,.01),y-.01*h,z+.885*h,.047*h,.05*h,.066*h,'Figurenstein',n=6)
    for s in (-1,1):
        w = look.uniform(.08,.13)*h
        f.tube((x+s*.075*h,y-.01*h,z+.77*h),(x+s*w,y-.03*h,z+.87*h),.026*h,'Figurenstein',.022*h,n=4)
        f.tube((x+s*w,y-.03*h,z+.87*h),(x+s*look.uniform(.03,.09)*h,y-.02*h,z+1.*h),.022*h,'Figurenstein',.02*h,n=4)


rng = Random(1747)
SEITE0 = oval(RUND)[0]
ACHSE = (LANG-SEITE0)/6
herme_z, herme_h = .1, WAND-.1
# The two wings of the garden front with six windows each.
for s in (-1,1):
    f = schloss.child(s*(SEITE0+LANG)/2,0,0)
    fenster = [((i-2.5)*ACHSE,.1,.54,1.3) for i in range(6)]
    wand(f,LANG-SEITE0,0.,WAND,'Schlossgelb',fenster)
    g = zier.child(s*(SEITE0+LANG)/2,0,0)
    for i in range(7):
        x = (i-3)*ACHSE+(.0 if 0 < i < 6 else (.1 if i == 0 else -.1))
        g.box(x,-.02,.05,.42,.13,.1,'Sandstein')
        for q in (-1,1):
            herme(g,x+q*.105,-.055,herme_z,herme_h,rng)
    for x,*_ in fenster:
        # A shell with leaves over the arch.
        g.lump(x,-.02,1.345,.11,.035,.05,'Sandstein',rng,n=6)
# The bow: three windows and four piers on the curve.
for a,b,offen_ in ((-RUND,-57.,0),(-57.,-31.,1),(-31.,-22.,0),(-22.,-13.,0),(-13.,13.,1),(13.,22.,0),(22.,31.,0),(31.,57.,1),(57.,RUND,0)):
    f, w = rahmen(schloss,oval(a),oval(b))
    wand(f,w,0.,WAND,'Schlossgelb',[(0.,.1,.54,1.3)] if offen_ else ())
    if offen_:
        f, w = rahmen(zier,oval(a),oval(b))
        f.lump(0,-.02,1.345,.12,.035,.055,'Sandstein',rng,n=6)
for phi in (-65.5,-22.,22.,65.5):
    f, _ = rahmen(zier,oval(phi-6),oval(phi+6))
    f.box(0,-.02,.05,.44,.13,.1,'Sandstein')
    for q in (-1,1):
        herme(f,q*.11,-.055,herme_z,herme_h,rng)
# Plinth line, entablature and balustrade follow the whole front in one piece.
bug = [oval(-RUND+2*RUND*i/18) for i in range(19)]
front = [(-LANG,HAUS),(-LANG,0.),*bug,(LANG,0.),(LANG,HAUS)]
zug(schloss,front,[(.03,WAND-.02),(.05,WAND+.03),(.05,WAND+.07),(.02,WAND+.075),(.02,WAND+.17),(.12,WAND+.2),(.14,GESIMS),(-.2,GESIMS+.01)],'Sandstein')
zug(schloss,front,[(.06,GESIMS+.004),(.06,GESIMS+.05),(-.04,GESIMS+.05),(-.04,GESIMS+.004)],'Sandstein')
zug(schloss,front,[(.07,BRUST-.045),(.07,BRUST),(-.05,BRUST),(-.05,BRUST-.045)],'Sandstein')
pfeiler = [s*(SEITE0+i*ACHSE+(.1 if i == 0 else -.1 if i == 6 else 0)) for s in (-1,1) for i in range(7)]
for x in pfeiler:
    zier.box(x,.0,(GESIMS+BRUST)/2+.02,.2,.17,BRUST-GESIMS+.0,'Sandstein')
    vase(zier,x,.0,BRUST+.02,.34)
for s in (-1,1):
    zier.box(s*LANG,HAUS-.1,(GESIMS+BRUST)/2+.02,.17,.2,BRUST-GESIMS,'Sandstein')
    vase(zier,s*LANG,HAUS-.1,BRUST+.02,.34)
    for j in range(11):
        zier.box(s*LANG,.3+.21*j,(GESIMS+BRUST)/2,.05,.045,BRUST-GESIMS-.08,'Sandstein')
for phi in (-65.5,-22.,22.,65.5):
    x, y = oval(phi)
    f = zier.child(x,y,0,phi*.8)
    f.box(0,0,(GESIMS+BRUST)/2+.02,.2,.17,BRUST-GESIMS,'Sandstein')
    # Children with garlands stand above the piers of the bow.
    for q in (-1,1):
        figur(f,q*.07,0,BRUST+.02,.3,'Sandstein',rng,n=5)
for s in (-1,1):
    n = 8
    for i in range(6):
        for j in range(n):
            x = s*(SEITE0+(i+(j+.9)/(n+.8))*ACHSE)
            if min(abs(x-p) for p in pfeiler) > .12:
                zier.box(x,.0,(GESIMS+BRUST)/2,.045,.05,BRUST-GESIMS-.08,'Sandstein')
for i in range(41):
    phi = -RUND+4+(2*RUND-8)*i/40
    if min(abs(phi-q) for q in (-65.5,-22.,22.,65.5)) > 4.6:
        x, y = oval(phi)
        zier.box(x,y,(GESIMS+BRUST)/2,.045,.045,BRUST-GESIMS-.08,'Sandstein')
# End walls, back wall and the flat copper roof with its chimneys.
for s in (-1,1):
    f = schloss.child(s*LANG,HAUS/2,0,s*90)
    wand(f,HAUS,0.,WAND,'Schlossgelb',[(-.62,.1,.5,1.28),(.62,.1,.5,1.28)])
schloss.face([(LANG,HAUS,0.),(-LANG,HAUS,0.),(-LANG,HAUS,GESIMS),(LANG,HAUS,GESIMS)],'Schlossgelb')
vs = [(x,y,z) for x,y,z in ((-LANG+.12,.14,1.74),(LANG-.12,.14,1.74),(LANG-.12,HAUS,1.74),(-LANG+.12,HAUS,1.74),(-LANG+1.3,1.5,2.12),(LANG-1.3,1.5,2.12))]
schloss.shape(vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Kupferdach')
for x in (-6.4,-4.1,-2.5,2.5,4.1,6.4):
    schloss.box(x,1.62,2.2,.3,.16,.36,'Schlossgelb')
    schloss.box(x,1.62,2.39,.35,.21,.045,'Sandstein')
    for q in (-.07,.07):
        dreh(schloss,x+q,1.62,[(2.41,.035),(2.5,.03)],'Rinde',5)


def kuppel(name, x, y, a, b, rows, mat, n=40):
    """An oval copper dome with ribs, smooth across its courses."""
    vs, fs = [], []
    for z,q in rows:
        for j in range(n):
            w = 2*pi*j/n
            rippe = 1.018 if j%4 == 0 else 1.
            p = schloss.p(x+a*q*rippe*cos(w),y+b*q*rippe*sin(w),z)
            vs.append(tuple(p))
    for i in range(len(rows)-1):
        fs += [(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for j in range(n)]
    return mesh(name,vs,fs,mat,True)


DACH = ((1.7,1.),(1.98,1.),(2.02,.965),(2.3,.955),(2.6,.9),(2.86,.8),(3.05,.66),(3.17,.5),(3.23,.36))
kuppel('Schloss Sanssouci • Kuppel',0.,MITTE,OVAL_A-.17,OVAL_B-.17,DACH,'Kuppelkupfer')
dreh(schloss,0,MITTE,[(3.2,.6),(3.24,.62),(3.3,.62),(3.32,.56)],'Sandstein',20,.85)
dreh(schloss,0,MITTE,[(3.31,.42),(3.42,.36),(3.5,.2),(3.53,.02)],'Kuppelkupfer',16,.85)
dreh(zier,0,MITTE,[(3.5,.05),(3.56,.07),(3.62,.05),(3.68,.012),(3.86,.004)],'Gold',7)
# Oval windows in stone frames on the lower part of the dome.
for phi in (-104.,-52.,0.,52.,104.):
    x, y = (OVAL_A-.2)*sin(radians(phi)), MITTE-(OVAL_B-.2)*cos(radians(phi))
    f = zier.child(x,y,2.36,phi*.93)
    n = 12
    ring = [(cos(2*pi*j/n),sin(2*pi*j/n)) for j in range(n)]
    vs = [(u*a,y_,v*b) for a,b,y_ in ((.165,.215,-.1),(.235,.29,-.1),(.255,.31,.16)) for u,v in ring]
    f.shape(vs,[(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)]+[(n+j,2*n+j,2*n+(j+1)%n,n+(j+1)%n) for j in range(n)],'Sandstein')
    f.shape([(u*.17,-.07,v*.22) for u,v in ring],[tuple(range(n))],'Fensterlicht')
    for x_ in (-.055,.055):
        f.face([(x_-.011,-.085,-.2),(x_+.011,-.085,-.2),(x_+.011,-.085,.2),(x_-.011,-.085,.2)],'Rahmenweiß')
    f.lump(0,-.08,.31,.1,.05,.055,'Gold',rng,n=6)


# The king's motto on the bow, in gilded letters.
STRICHE = dict(S=((1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)),A=((0,0,.5,1),(.5,1,1,0),(.22,.38,.78,.38)),
               N=((0,0,0,1),(0,1,1,0),(1,0,1,1)),O=((0,0,0,1),(0,1,1,1),(1,1,1,0),(1,0,0,0)),
               U=((0,1,0,0),(0,0,1,0),(1,0,1,1)),C=((1,1,0,1),(0,1,0,0),(0,0,1,0)),I=((.5,0,.5,1),))
for k,letter in enumerate('SANS SOUCI'):
    if letter == ' ':
        continue
    phi = (k-4.5)*4.3
    f = zier.child(*oval(phi,.028),WAND+.09,phi*.93)
    for a,b,c,e in STRICHE[letter]:
        f.beam(((a-.5)*.062,0,b*.07),((c-.5)*.062,0,e*.07),.013,.012,'Gold')


# --- Wings, arbours and the terrace of the palace ---------------------------------------------------------------------------
def walmdach(f, x, y, w, l, z, h, mat, first=None):
    """A hipped roof over w x l metres with its ridge along the longer side."""
    r = max(.03,w/2-(.8*l/2 if first is None else first))
    vs = [(x+a*w/2,y+b*l/2,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(x-r,y,z+h),(x+r,y,z+h)]
    f.shape(vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)


for s in (-1,1):
    # The low wings of 1842 for the ladies and the kitchen, set back behind trees.
    f = schloss.child(s*10.9,2.6,0)
    w, h = 4.6, 1.2
    wand(f,w,-.1,h,'Schlossgelb',[((i-2.5)*.74,.12,.34,.95) for i in range(6)],n=5,tief=.08)
    f.child(-w/2,.9,0,-90).face([(-.9,0,-.1),(.9,0,-.1),(.9,0,h),(-.9,0,h)],'Schlossgelb')
    f.child(w/2,.9,0,90).face([(-.9,0,-.1),(.9,0,-.1),(.9,0,h),(-.9,0,h)],'Schlossgelb')
    zug(f,[(-w/2,1.8),(-w/2,0),(w/2,0),(w/2,1.8)],[(.02,h-.03),(.1,h+.03),(.1,h+.08),(-.1,h+.09)],'Sandstein')
    walmdach(f,0,.9,w+.1,1.9,h+.08,.46,'Kupferdach')

lauben = Frame('Gitterlauben',0,0,0,-NEIGUNG)
for s in (-1,1):
    # Trellis arbours with a gilded sun in front, at both ends of the palace.
    f = lauben.child(s*9.55,-1.15,0,s*-14)
    n, r, h = 8, .66, 1.3
    ecke = [(r*cos(2*pi*(j+.5)/n),r*sin(2*pi*(j+.5)/n)) for j in range(n)]
    dreh(f,0,0,[(0.,.8),(.07,.8),(.075,.74)],'Sandstein',n)
    for j in range(n):
        (a,b), (c,e) = ecke[j], ecke[(j+1)%n]
        f.box(a,b,h/2+.07,.055,.055,h,'Laubengrün')
        if j != 5:
            for q in (.25,.5,.75):
                f.tube((a+(c-a)*q,b+(e-b)*q,.1),(a+(c-a)*q,b+(e-b)*q,h),.012,'Laubengrün',n=4)
        for z in (.14,.5,.9,1.2):
            if j != 5 or z > 1.:
                f.tube((a,b,z),(c,e,z),.013 if z < 1.2 else .03,'Laubengrün' if z < 1.2 else 'Gold',n=4)
        p = [(a*q,b*q,z) for q,z in ((1.,h+.05),(.93,h+.3),(.7,h+.5),(.34,h+.62),(.12,h+.65))]
        f.line(p,.02,'Laubengrün',n=4)
        for q,z in ((.93,h+.3),(.7,h+.5),(.34,h+.62)):
            f.tube((a*q,b*q,z),(c*q,e*q,z),.012,'Laubengrün',n=4)
        f.lump(a,b,h+.1,.05,.05,.05,'Gold',n=5)
    dreh(f,0,0,[(h+.64,.13),(h+.72,.16),(h+.8,.06),(h+.9,.02)],'Gold',8)
    # The sun over the entrance.
    g = f.child(0,-r-.02,h+.12)
    m = 14
    g.shape([(0,-.03,0)]+[((.17 if j%2 else .1)*cos(pi*j/m),0,(.17 if j%2 else .1)*sin(pi*j/m)) for j in range(2*m)],
            [(0,1+j,1+(j+1)%(2*m)) for j in range(2*m)],'Gold')
    g.lump(0,-.03,0,.065,.03,.065,'Gold',n=7)
    figur(f,0,0,.09,.7,'Marmor',rng)

oben = Frame('Schlossterrasse',0,0,0,-NEIGUNG)
for s in (-1,1):
    # Lawns with a flower border in front of the wings, white vases and orange trees.
    a, b = sorted((s*2.35,s*7.95))
    bogenrand = [(a+(b-a)*i/10,kante(0,a+(b-a)*i/10)+1.02) for i in range(11)]
    rand = [*bogenrand,(b,-.95),(a,-.95)]
    flaeche(oben,rand,.05,'Rasen',.08)
    zug(oben,rand,[(-.09,.045),(-.09,.085),(-.24,.085),(-.24,.045)],'Beet rot' if s < 0 else 'Beet rot',ring=True)
    for i in range(3):
        t = s*(3.3+1.85*i)
        dreh(oben,t,-1.62,[(.05,.24),(.12,.25),(.16,.18)],'Beet bunt',9)
        oben.box(t,-1.62,.24,.16,.16,.2,'Marmor')
        figur(oben,t,-1.62,.33,.5,'Marmor',rng)
    for i in range(5):
        baumchen(oben,s*(2.35+1.4*i),-.62,0.,.62,rng)
    # Low box hedge along the edge of the vineyard.
    hecke(oben,[(t,r+.78) for t,r in bogen(0,*sorted((s*(PFEILER+.25),s*(BREIT-.1))),12)],.12,.16)

# --- Parterre, French Rondel and the Great Fountain -----------------------------------------------------------------------------
group('40  •  Parterre')
beet = Frame('Parterre',0,0,0,-NEIGUNG)
stein = Frame('Parterre • Marmor',0,0,0,-NEIGUNG)
rng = Random(1764)
Z = TIEF


def viertel(s, sued):
    """The outline of a lawn beside the rondel, counterclockwise, with the round taken out of its inner corner."""
    y0, y1 = (BRUNNEN-1.05,-28.1) if sued else (BRUNNEN+1.05,-13.6)
    x0, x1 = 1.05, 7.75
    a0, a1 = degrees(np.arcsin(1.05/RONDELL)), degrees(np.arccos(x0/RONDELL))
    v = -1 if sued else 1
    rund = [(RONDELL*cos(radians(a0+(a1-a0)*i/14)),BRUNNEN+v*RONDELL*sin(radians(a0+(a1-a0)*i/14))) for i in range(15)]
    rand = rund+[(x0,y1),(x1,y1),(x1,y0)]
    rand = [(s*x,y) for x,y in rand]
    # The way round turns with each mirrored side.
    return rand if s*v < 0 else rand[::-1]


for s in (-1,1):
    for sued in (0,1):
        rand = viertel(s,sued)
        flaeche(beet,rand,Z+.05,'Rasen',.08)
        zug(beet,rand,[(-.05,Z+.04),(-.06,Z+.14),(-.16,Z+.14),(-.17,Z+.04)],'Buchs',ring=True)
        zug(beet,rand,[(-.2,Z+.04),(-.2,Z+.1),(-.44,Z+.1),(-.44,Z+.04)],'Beet bunt' if sued else 'Beet rot',ring=True)
        v = -1 if sued else 1
        # An inner ribbon of box and blue flowers round a vase.
        cx, cy = s*5.75, BRUNNEN+v*(4.35 if sued else 3.95)
        kreis = [(cx+.95*cos(2*pi*j/24),cy+.95*sin(2*pi*j/24)) for j in range(24)]
        zug(beet,kreis,[(.13,Z+.04),(.13,Z+.11),(-.13,Z+.11),(-.13,Z+.04)],'Beet blau',ring=True)
        hecke(beet,[(cx+.55*cos(2*pi*j/18),cy+.55*sin(2*pi*j/18)) for j in range(18)],.12,.13,z=Z+.05,ring=True)
        stein.box(cx,cy,Z+.2,.34,.34,.32,'Marmor')
        vase(stein,cx,cy,Z+.36,.62,'Marmor',9)
        if sued:
            for q in (3.1,):
                cx, cy = s*q, BRUNNEN-6.85
                kreis = [(cx+1.1*cos(2*pi*j/24),cy+.75*sin(2*pi*j/24)) for j in range(24)]
                zug(beet,kreis,[(.12,Z+.04),(.12,Z+.11),(-.12,Z+.11),(-.12,Z+.04)],'Beet rot',ring=True)
                dreh(beet,cx,cy,[(Z+.04,.42),(Z+.14,.4),(Z+.2,.2)],'Beet bunt',12)
        # Yews at the corners.
        ende = -27.65 if sued else -14.05
        for x,y in ((1.5,ende),(7.3,ende),(7.3,BRUNNEN+v*1.5)):
            dreh(beet,s*x,y,[(Z+.04,.2),(Z+.12,.23),(Z+.5,.12),(Z+.86,.015)],'Eibe',8)

# Basin, curb and the water.
def scheibe_wasser(name, f, x, y, z, a, b, n=48):
    """An oval sheet of water with a finer middle, so that its ripples have room."""
    vs, fs = [tuple(f.p(x,y,z))], []
    for i,q in enumerate((.2,.45,.7,.88,1.)):
        vs += [tuple(f.p(x+a*q*cos(2*pi*j/n),y+b*q*sin(2*pi*j/n),z)) for j in range(n)]
        for j in range(n):
            k = (j+1)%n
            fs.append((0,1+j,1+k) if not i else (1+(i-1)*n+j,1+i*n+j,1+i*n+k,1+(i-1)*n+k))
    return mesh(name,vs,fs,'Fjord',True)


SPIEGEL = Z+.1
scheibe_wasser('Große Fontäne • Becken',beet,0,BRUNNEN,SPIEGEL,BECKEN+.03,BECKEN+.03)
ring = [(BECKEN*cos(2*pi*j/56),BRUNNEN+BECKEN*sin(2*pi*j/56)) for j in range(56)]
zug(stein,ring,[(.3,Z-.05),(.3,Z+.16),(.26,Z+.2),(.03,Z+.2),(0.,Z+.16),(0.,Z-.15)],'Wasserstein',ring=True)
# The twelve marble figures of the French Rondel on their pedestals, box alcoves behind and round benches between them.
for v in range(4):
    for j in range(3):
        a = 90*v+24.+21.*j
        x, y = 4.85*cos(radians(a)), BRUNNEN+4.85*sin(radians(a))
        f = stein.child(x,y,Z,a+90)
        f.box(0,0,.05,.42,.42,.1,'Marmor')
        f.box(0,0,.24,.3,.3,.3,'Marmor')
        f.box(0,0,.41,.36,.36,.05,'Marmor')
        figur(f,0,0,.43,.78 if j != 1 else .84,'Marmor',rng,n=8)
        if j < 2:
            b = a+10.5
            zug(stein,[(5.0*cos(radians(b+q)),BRUNNEN+5.0*sin(radians(b+q))) for q in (-5.,-2.5,0.,2.5,5.)],
                [(.09,Z+.12),(.09,Z+.17),(-.09,Z+.17),(-.09,Z+.12)],'Marmor')
            for q in (-4.,4.):
                stein.box(5.0*cos(radians(b+q)),BRUNNEN+5.0*sin(radians(b+q)),Z+.06,.08,.08,.12,'Marmor')
    # A tall clipped hedge closes the round behind them.
    hecke(beet,bogenlinie(0,BRUNNEN,RONDELL-.22,90*v+15.5,90*v+74.5,16),.2,.4,z=Z)


def fontaene(name, x, d, z, h, seed=38):
    """The jet of the Great Fountain on an upright sheet: a white shaft that frays towards the top and a veil of falling drops."""
    X, U = np.meshgrid(np.linspace(-.125*h,.125*h,57),np.linspace(-.012*h,1.05*h,199),indexing='ij')
    t = U/h
    def korn(a, b, k, octaves=4):
        return bd._fractal(a,b,seed+k,octaves,.56)
    weich = lambda a: (lambda q: q*q*(3-2*q))(np.clip(a,0,1))
    mitte = h*(.004*np.sin(5*t)+.012*np.clip(t,0,2)**3)
    halb = h*(.0085+.024*np.clip(t,0,2)**1.5)
    wolken = korn(X*5.2,U*1.7,1)
    s = (X-mitte)/(halb*(1.+.6*wolken*np.clip(t*2,0,1)))
    kern = weich((1.25-np.abs(s))/.55)*weich((1.+.05*korn(X*4,U*.8,2)-t)/.07)
    # Drops leave the shaft on both sides and fall back beside it.
    q = np.abs(X-mitte)/h
    p = t+(q/.092)**(1/.62)*.8
    straehnen = np.clip(.5+1.1*korn(X*7.5,U*.85,3,5),0,1.25)
    schleier = weich((1.02-p)/.2)*weich((p-.2)/.4)*np.exp(-1.5*np.clip(p-t,0,2))*(.2+.85*straehnen)*.82
    gischt = .95*np.exp(-np.clip(t,0,None)/(.02+.014*np.clip(korn(X*2.6,U*.5,7)+.5,0,2)))*weich((.105-q)/.05)
    deckung = np.clip(1-(1-.985*kern)*(1-schleier)*(1-gischt),0,1)*weich((U+.012*h)/(.01*h))
    rund, dicht = np.clip(s,-1,1), np.clip(kern*1.2,0,1)
    seite = 1 if sky_side > 0 else -1
    hell = dict(evening=dicht*(.55+.4*seite*rund+.3*wolken)+(1-dicht)*(.62+.4*(straehnen-.5)),
                dawn=dicht*(.52-.4*seite*rund+.3*wolken)+(1-dicht)*(.46+.4*(straehnen-.5)),
                day=dicht*(.74+.18*rund+.35*wolken)+(1-dicht)*(.7+.4*(straehnen-.5)))
    mat = surface(name,'eef2f6',.9)
    mat.cycles.emission_sampling = 'NONE'
    g = bd._Graph(mat)
    def lies(label, out='Fac'):
        a = g.node('Attribute')
        a.attribute_name = label
        return a.outputs[out]
    sonne = g.node('VectorMath',lies('Glanz','Color'),(0,0,0),operation='DOT_PRODUCT')
    dunkel, licht = g.node('RGB').outputs[0], g.node('RGB').outputs[0]
    leuchte = g.node('Emission',g.blend(sonne.outputs['Value'],dunkel,licht))
    nacht = {}
    for frame,phase in moments:
        use, low, k, high, m, lamps = dict(
            evening=((1,0,0),'aeb6d8',1.,'ffe9cf',2.9,.0), day=((0,0,1),'bcd2ec',1.2,'ffffff',2.7,0.), dawn=((0,1,0),'aab0da',.76,'ffdcc8',1.6,.3),
            dusk=((1,0,0),'939ad0',.66,'f2ecff',1.35,.8), night=((1,0,0),'8fa2d4',.72,'f6f7ff',1.9,1.))[phase]
        key(sonne.inputs[1],'default_value',use,frame)
        key(dunkel,'default_value',color(low,k),frame)
        key(licht,'default_value',color(high,m),frame)
        nacht[phase] = lamps
    # The lights stand in the basin. They fade on the way up.
    strahl = g.math('MULTIPLY_ADD',g.math('SUBTRACT',lies('Schein'),1.),g.daily(nacht),1.)
    g.set(leuchte.inputs[1],strahl)
    g.set(g.nt.nodes['Material Output'].inputs['Surface'],
          g.node('MixShader',lies('Schleier'),g.node('BsdfTransparent').outputs[0],leuchte.outputs[0]).outputs[0])
    nu, nv = X.shape
    X, U = X+x, U+z
    points = np.stack((C*X+S*d,-S*X+C*d,U),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij')
    k = (i*nv+j).ravel()
    faces = np.stack((k,k+nv,k+nv+1,k+1),1)
    faces = faces[deckung.reshape(-1)[faces].max(1) > .006]
    used, faces = np.unique(faces,return_inverse=True)
    ob = mesh(name,points[used].tolist(),faces.reshape(-1,4).tolist(),mat,True)
    def merke(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    eins = np.ones(X.shape)
    merke('Glanz','FLOAT_COLOR','color',np.stack([np.clip(hell[v],0,1) for v in ('evening','dawn','day')]+[eins],-1).reshape(-1,4)[used])
    merke('Schleier','FLOAT','value',deckung.reshape(-1)[used])
    merke('Schein','FLOAT','value',np.clip(1.25*np.exp(-1.1*np.clip(t,0,1)),.35,1.25).reshape(-1)[used])
    ob.visible_shadow = False
    return ob


from hillside import sunset as sky_side
STRAHL = 6.5
fontaene('Große Fontäne • steam',*park(0,BRUNNEN),SPIEGEL,STRAHL)
surface('Gischt','eef6f6',.5,texture=('a9c9cf',(7.,7.,7.),.02))
scheiben = [((.5+.13*sin(5*a)+.09*sin(11*a+1))*cos(a),(.5+.13*sin(5*a)+.09*sin(11*a+1))*sin(a)) for a in [2*pi*j/40 for j in range(40)]]
stein.shape([(x,BRUNNEN+y,SPIEGEL+.018) for x,y in scheiben],[tuple(range(40))],'Gischt')
dreh(stein,0,BRUNNEN,[(Z,.16),(SPIEGEL+.05,.13),(SPIEGEL+.16,.05)],'Wasserstein',8)
# Hedges on both sides of the parterre, open where the avenue crosses.
for s in (-1,1):
    for a,b in ((-13.7,BRUNNEN+1.35),(BRUNNEN-1.35,-29.1)):
        hecke(beet,[(s*8.42,max(a,b)),(s*8.42,min(a,b))] if s < 0 else [(s*8.42,min(a,b)),(s*8.42,max(a,b))],.34,.8,z=Z)


# --- The ditch of the park, its bridge, paths and avenues ---------------------------------------------------------------------------
group('45  •  Alleen und Graben')


def ufer(name, points, breit, z, mat='Fjord', n=6):
    """A strip of water along a curve, a little wider than its bed."""
    vs = []
    for i,(x,d) in enumerate(points):
        a, b = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        long = hypot(b[0]-a[0],b[1]-a[1])
        p, q = (b[1]-a[1])/long, -(b[0]-a[0])/long
        vs += [xyz(x+p*(j/n-.5)*breit,d+q*(j/n-.5)*breit,z) for j in range(n+1)]
    return mesh(name,vs,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(points)-1) for j in range(n)],mat,True)


WASSER = TIEF-.24
ufer('Parkgraben',[park(t,graben(t)) for t in [-31+62*i/124 for i in range(125)]],2.9,WASSER)

for s in (-1,1):
    weg('Hauptallee',[(s*8.1,BRUNNEN),(s*14.,BRUNNEN),(s*20.,BRUNNEN),(s*28.,BRUNNEN)],1.9,.04)
    weg('Rampe',[(s*11.6,-1.1),(s*11.6,-6.),(s*11.6,-11.),(s*11.5,-15.2)],1.3,.05)
    weg('Weg am Graben',[(s*8.5,-28.7),(s*10.4,-30.),(s*17.,-30.5),(s*28.,-30.7)],1.1,.035)
weg('Querweg',[(-8.75,-28.9),(0.,-28.9),(8.75,-28.9)],1.5,.03)
weg('Südachse',[(0.,-29.4),(0.,-31.),(0.,-32.2)],1.7,.035)
weg('Südachse • jenseits',[(0.,-35.),(0.,-42.),(0.,-52.),(0.,-68.)],1.7,.045)
weg('Weg zum Teehaus',[(-.6,-36.4),(-3.2,-37.2),(-5.8,-39.2),lage(-11.9,-40.6)],.95,.04)
weg('Weg zur Friedenskirche',[(.6,-36.6),(4.8,-37.2),(9.4,-37.6),lage(8.6,-41.),lage(8.5,-44.5)],.95,.04)
weg('Uferweg',[(.6,-45.6),(4.4,-45.2),lage(5.2,-45.4),lage(8.6,-44.6),lage(12.6,-44.5),lage(17.,-45.4),lage(25.,-46.4)],.85,.045)
weg('Uferweg • Süd',[(.6,-50.8),lage(-1.,-52.8),lage(5.,-53.2),lage(11.,-53.8),lage(18.,-52.),lage(26.,-52.6)],.85,.045)

for s in (-1,1):
    zeile = [(s*12.42,r,boden(s*12.42,r)-.1) for r in np.linspace(-1.6,-15.,22).tolist()]
    hecke(beet,zeile[::-1] if s > 0 else zeile,.36,.52)
# Clipped hedges with marble figures along the main avenue.
for s in (-1,1):
    zeile = [(s*t,BRUNNEN+1.8) for t in (9.3,16.,23.)]
    hecke(beet,zeile if s > 0 else zeile[::-1],.36,.9,z=Z)
    for i in range(5):
        t = s*(10.5+2.8*i)
        stein.box(t,BRUNNEN+1.26,Z+.05,.42,.42,.1,'Marmor')
        stein.box(t,BRUNNEN+1.26,Z+.27,.3,.3,.36,'Marmor')
        if i%2:
            vase(stein,t,BRUNNEN+1.26,Z+.45,.62,'Marmor',9)
        else:
            figur(stein,t,BRUNNEN+1.26,Z+.45,.8,'Marmor',rng,n=7)

bruecke = Frame('Parkgraben • Brücke',0,0,0,-NEIGUNG)
y = graben(0.)
flach = [(-1.55+3.1*i/14,.3*sin(pi*i/14)) for i in range(15)]
for s in (-1,1):
    f = bruecke.child(s*.92,y,TIEF,90)
    f.shape([(u,0,-.45) for u,_ in flach]+[(u,0,h+.1) for u,h in flach],[(i,i+1,16+i,15+i)[::1 if s < 0 else -1] for i in range(14)],'Wasserstein')
    for (a,b),(c,e) in zip(flach,flach[1:]):
        f.beam((a,0,b+.24),(c,0,e+.24),.3,.12,'Sandstein')
deck = [(-1.95,-.12),*flach,(1.95,-.12)]
bruecke.shape([(q*.92,y+u,TIEF+h+.07) for u,h in deck for q in (-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(16)],'Treppenstein')
for s in (-1,1):
    for v in (-1,1):
        bruecke.box(s*.92,y+v*1.66,TIEF+.21,.34,.34,.62,'Sandstein')
    # Two sphinxes watch the way to the fountain.
    f = bruecke.child(s*1.4,y+2.5,TIEF)
    f.box(0,0,.16,.44,.84,.36,'Marmor')
    f.lump(0,.08,.47,.13,.3,.13,'Marmor',n=8)
    f.lump(0,-.17,.56,.1,.1,.17,'Marmor',n=8)
    f.lump(0,-.21,.77,.075,.08,.095,'Marmor',n=7)
    for q in (-1,1):
        f.tube((q*.07,-.12,.38),(q*.07,-.38,.38),.032,'Marmor',n=5)
    figur(f,0,.16,.52,.32,'Marmor',rng,n=5)

# Groups of flowering shrubs on the meadows.
stauden = Frame('Blütensträucher',0,0,0,-NEIGUNG)
blumen('Rhododendron rosa',('4f7a38','e07aa8','5d8a40','c9497f','4a7034','f0a6c4'),26.)
blumen('Rhododendron weiß',('557f3c','fbf3ee','5d8a40','f4e3ea','4a7034','e9b7d0'),26.)
blumen('Rhododendron rot',('4f7a38','d23c46','5d8a40','e2685a','4a7034','b92f4c'),26.)
for t,r,weit,arten in ((2.9,-39.6,1.,('rosa','weiß')),(7.3,-42.2,1.15,('weiß','rosa')),(-3.9,-42.3,.9,('rot','rosa')),(4.6,-30.9,.6,('rosa','rosa')),
                       (-5.6,-31.1,.6,('rot','weiß')),(-14.5,-32.2,.8,('weiß','rosa')),(19.,-33.,.8,('rot','weiß'))):
    for j in range(11):
        a, q = 2.4*j+t, weit*sqrt(j/11)
        u, v, b = t+1.35*q*cos(a), r+.8*q*sin(a), weit*rng.uniform(.26,.42)
        stauden.lump(u,v,hoehe(*park(u,v))+.4*b,b,b*.9,b*.85,'Buchs' if j%4 == 3 else 'Rhododendron '+arten[j%2],rng,n=8,bands=4)

# --- New Chambers and Picture Gallery ----------------------------------------------------------------------------------------------
group('50  •  Neue Kammern und Bildergalerie')


def galerie(name, s, putz, dach, haube):
    """A long orangery with thirteen arched windows, statues between them and a dome in the middle, above a walled garden."""
    f = Frame(name,0,0,0,-NEIGUNG).child(s*GALERIE,-1.9,HOF)
    g = Frame(name+' • Schmuck',0,0,0,-NEIGUNG).child(s*GALERIE,-1.9,HOF)
    w, l, h, vor = 8.7, 1.9, 1.42, .2
    m, teil = 2.3, (8.7-2.3)/10
    for q in (-1,1):
        wand(f.child(q*(w+m)/4),(w-m)/2,-.15,h,putz,[((i-2)*teil,.08,.36,1.12) for i in range(5)],n=6,tief=.09)
        f.child(q*m/2,-vor/2,0,q*90).face([(-vor/2,0,-.15),(vor/2,0,-.15),(vor/2,0,h),(-vor/2,0,h)],putz)
        f.child(q*w/2,l/2,0,q*90).face([(-l/2,0,-.15),(l/2,0,-.15),(l/2,0,h),(-l/2,0,h)],putz)
        for i in range(6):
            x = q*(m/2+teil*i+(.07 if not i else -.07 if i == 5 else 0))
            g.box(x,-.09,.12,.17,.17,.36,'Marmor')
            figur(g,x,-.09,.3,.52,'Marmor',rng,n=5)
    wand(f.child(0,-vor),m,-.15,h,putz,[((i-1)*.72,.08,.42,1.2) for i in range(3)],n=6,tief=.09)
    for x in (-1.06,-.36,.36,1.06):
        g.box(x,-vor-.03,h/2,.12,.07,h,'Sandstein')
    zug(f,[(-w/2,l),(-w/2,0),(-m/2,0),(-m/2,-vor),(m/2,-vor),(m/2,0),(w/2,0),(w/2,l)],
        [(.02,h-.02),(.04,h+.02),(.04,h+.09),(.12,h+.13),(.13,h+.19),(-.25,h+.2)],'Sandstein')
    f.face([(w/2,l,-.15),(-w/2,l,-.15),(-w/2,l,h),(w/2,l,h)],putz)
    walmdach(f,0,l/2,w+.1,l+.1,h+.17,.56,dach)
    # Attic, drum and dome over the middle.
    f.box(0,.02,h+.33,m-.1,.36,.3,'Sandstein')
    ym = l/2-.1
    dreh(f,0,ym,[(h+.3,.86),(h+.78,.86),(h+.82,.92),(h+.88,.92)],putz,28)
    dreh(f,0,ym,[(h+.89,.85),(h+1.02,.835),(h+1.16,.78),(h+1.3,.69),(h+1.42,.55),(h+1.52,.37),(h+1.58,.2)],haube,28)
    dreh(f,0,ym,[(h+1.56,.17),(h+1.8,.15),(h+1.86,.19),(h+1.98,.02)],'Sandstein',8)
    figur(g,0,ym,h+1.96,.34,'Gold',rng,n=5)
    for x in (-.85,.85):
        vase(g,x,.02,h+.48,.32)
    for a in (-35.,0.,35.):
        g.child(.87*sin(radians(a)),ym-.87*cos(radians(a)),h+.58,a).shape(
            [(.1*cos(2*pi*j/9),0,.12*sin(2*pi*j/9)) for j in range(9)],[tuple(range(9))],'Fensterlicht')
    # Garden terrace: a wall with niches and a balustrade, stairs in the middle, box patterns below.
    z, y = GARTEN-HOF, -3.74
    f.box(0,-1.86,-.03,w+.44,3.76,.084,'Kies')
    for i in range(7):
        oben_ = z*(i+1)/8
        f.box(0,y-.055-.13*i,(z-.1+oben_)/2,1.5,.13,oben_-z+.1,'Treppenstein')
    for q in (-1,1):
        a, b = sorted((q*.75,q*(w/2+.2)))
        f.box((a+b)/2,y+.12,(z-.1)/2-.01,b-a,.26,-z+.1,'Mauerputz')
        f.box((a+b)/2,y+.1,.07,b-a+.06,.36,.06,'Sandstein')
        f.box((a+b)/2,y+.08,.36,b-a+.04,.13,.05,'Sandstein')
        n = 26
        for i in range(n):
            f.box(a+(b-a)*(i+.5)/n,y+.08,.22,.05,.06,.24,'Sandstein')
        for i in range(5):
            x = a+(b-a)*(i+.5)/5
            f.child(x,y-.015).shape([(.17*cos(pi*j/8),0,z+.42+.2*sin(pi*j/8)) for j in range(9)]+[(-.17,0,z+.1),(.17,0,z+.1)],[tuple(range(11))],'Schatten')
            baumchen(g,x,-2.35,0.,.6,rng)
        x = q*2.45
        rand = [(x-1.55,-7.3),(x+1.55,-7.3),(x+1.55,-4.95),(x-1.55,-4.95)]
        flaeche(f,rand,z+.05,'Rasen',.1)
        zug(f,rand,[(-.05,z+.04),(-.06,z+.15),(-.16,z+.15),(-.17,z+.04)],'Buchs',ring=True)
        zug(f,rand,[(-.22,z+.04),(-.22,z+.1),(-.42,z+.1),(-.42,z+.04)],'Beet bunt',ring=True)
        zug(f,[(x+.62*cos(2*pi*j/18),-6.13+.46*sin(2*pi*j/18)) for j in range(18)],[(.1,z+.04),(.1,z+.11),(-.1,z+.11),(-.1,z+.04)],'Beet rot',ring=True)
        g.box(x,-6.13,z+.18,.24,.24,.3,'Marmor')
        figur(g,x,-6.13,z+.33,.5,'Marmor',rng)
        for u in (-1.35,1.35):
            for v in (-7.1,-5.15):
                dreh(f,x+u,v,[(z+.04,.16),(z+.1,.18),(z+.4,.09),(z+.68,.012)],'Eibe',7)
    return f


kammern = galerie('Neue Kammern',-1,'Galeriegelb','Schiefergrau','Kuppelkupfer')
bilder = galerie('Bildergalerie',1,'Galeriegelb','Kupferdach','Kuppelkupfer')

# --- The historic windmill -----------------------------------------------------------------------------------------------------------
group('52  •  Historische Mühle')
surface('Mühlenputz','e0c48c',.84,texture=('c3a468',(3.,3.,4.),.01))
surface('Mühlenholz','6d5342',.82,texture=('45342a',(9.,9.,1.6),.01))
surface('Mühlendach','4d4038',.85,texture=('342a25',(8.,8.,2.),.012))
surface('Segellatten','8d6f55',.8)


def muehle(x, d, z, h, turn, kreuz=.62):
    """A Dutch gallery windmill of eight sides: rendered base, gallery at two fifths of its height, dark smock, cap and sails."""
    f = Frame('Historische Mühle',x,d,z,turn)
    n = 8
    dreh(f,0,0,[(-.3,.262*h),(.4*h,.222*h)],'Mühlenputz',n)
    dreh(f,0,0,[(.4*h,.235*h),(.425*h,.235*h)],'Sandstein',n)
    dreh(f,0,0,[(.425*h,.2*h),(.8*h,.125*h),(.815*h,.14*h),(.835*h,.14*h)],'Mühlenholz',n)
    for k in range(n):
        a = k*pi/4
        for z0,b,hoch in ((.08*h,.05*h,.09*h),(.24*h,.05*h,.08*h)):
            if k%2 == 0 or z0 > .2*h:
                r = (.262-.04*(z0+hoch/2)/(.4*h))*h*cos(pi/n)*1.012
                g = f.child(r*sin(a),-r*cos(a),z0,degrees(a))
                g.box(0,0,hoch/2,b+.05,.02,hoch+.05,'Sandstein')
                g.box(0,-.012,hoch/2,b,.02,hoch,'Fensterlicht')
        if k%2 == 0:
            r = .178*h*cos(pi/n)
            g = f.child(r*sin(a),-r*cos(a),.54*h,degrees(a))
            g.box(0,.0,.03*h,.05*h,.03,.06*h,'Rahmenweiß')
            g.box(0,-.014,.03*h,.036*h,.03,.046*h,'Fensterlicht')
    # Gallery on brackets with a white rail.
    ecken = [(.36*h*cos(2*pi*(j+.5)/16),.36*h*sin(2*pi*(j+.5)/16)) for j in range(16)]
    f.shape([(a,b,q) for q in (.405*h,.42*h) for a,b in ecken],[tuple(range(16))[::-1],tuple(range(16,32))]+[(j,(j+1)%16,16+(j+1)%16,16+j) for j in range(16)],'Segellatten')
    for j in range(16):
        (a,b), (c,e) = ecken[j], ecken[(j+1)%16]
        f.tube((a*.97,b*.97,.41*h),(a*.97,b*.97,.5*h),.007*h,'Rahmenweiß',n=4)
        for q in (.46,.5):
            f.tube((a*.97,b*.97,q*h),(c*.97,e*.97,q*h),.005*h,'Rahmenweiß',n=4)
        if j%2 == 0:
            f.tube((a*.95,b*.95,.407*h),(a*.62,b*.62,.31*h),.008*h,'Segellatten',n=4)
    # The boat-shaped cap turns its windshaft to the viewer.
    m = 11
    quer = [(cos(pi*i/10),sin(pi*i/10)) for i in range(m)]
    rows = [(-.17,.1,.1),(-.12,.13,.14),(.0,.145,.165),(.1,.13,.14),(.17,.07,.08)]
    f.shape([(u*b*h,q*h,(.835+v*c)*h) for q,b,c in rows for u,v in quer],
            [(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(4) for j in range(m-1)]+[tuple(range(m))[::-1],tuple(range(4*m,5*m))],'Mühlendach')
    f.box(0,.0,.832*h,.27*h,.33*h,.02*h,'Mühlenholz')
    nabe, laenge = .895*h, .465*h
    f.tube((0,.0,nabe),(0,-.25*h,nabe),.022*h,'Mühlenholz',n=8)
    f.lump(0,-.25*h,nabe,.03*h,.03*h,.03*h,'Sandstein',n=8)
    for k in range(4):
        a = kreuz+k*pi/2
        c, s = cos(a), sin(a)

        def at(t, u, y=-.235*h):
            return t*c-u*s, y, nabe+t*s+u*c
        f.tube(at(0,0),at(laenge,0),.009*h,'Mühlenholz',.006*h,n=4)
        for u in (.03*h,.072*h):
            f.tube(at(.12*laenge,u),at(.985*laenge,u),.0038*h,'Segellatten',n=4)
        for j in range(13):
            t = laenge*(.13+.855*j/12)
            f.tube(at(t,-.004*h),at(t,.073*h),.0036*h,'Segellatten',n=4)
        f.face([at(.13*laenge,-.022*h),at(.98*laenge,-.022*h),at(.98*laenge,-.004*h),at(.13*laenge,-.004*h)],'Segellatten')
    # Tail pole with its stays behind the cap.
    f.tube((0,.17*h,.86*h),(0,.42*h,.44*h),.008*h,'Mühlenholz',n=4)
    for s in (-1,1):
        f.tube((s*.12*h,.08*h,.84*h),(s*.01*h,.41*h,.45*h),.005*h,'Mühlenholz',n=4)
    # The low house at its foot.
    f.box(.0,-.33*h,.06*h,.42*h,.24*h,.13*h,'Mühlenputz')
    walmdach(f,.0,-.33*h,.46*h,.28*h,.126*h,.075*h,'Mühlendach')
    return f


muehle(*park(*MUEHLE),-.02,3.55,-10.)

# --- The Chinese House --------------------------------------------------------------------------------------------------------------
group('54  •  Chinesisches Haus')
surface('Teehausgrün','a9c9a6',.6,texture=('88ab88',(5.,5.,5.),.004))
tee = Frame('Chinesisches Haus',*TEEHAUS,TIEF+.04)
glanz = Frame('Chinesisches Haus • Figuren',*TEEHAUS,TIEF+.04)
for z,r in ((.0,2.2),(.07,2.03),(.14,1.86)):
    dreh(tee,0,0,[(z-.1,r),(z+.07,r)],'Sandstein',28)
for k in range(12):
    p, q = ((1.28*sin(radians(30*k+u)),-1.28*cos(radians(30*k+u))) for u in (-15,15))
    f, w = rahmen(tee,p,q)
    wand(f,w,.2,1.44,'Teehausgrün',[(0.,.24,.4,1.24)] if k%2 == 0 else (),tief=.07,n=6,laibung='Gold',sprossen='Gold')
    # Gilded palm trees carry the roof, musicians and tea drinkers sit and stand between them.
    a = radians(30*k+15)
    x, y = 1.66*sin(a), -1.66*cos(a)
    dreh(glanz,x,y,[(.2,.1),(.26,.06),(.7,.045),(1.16,.05),(1.24,.1),(1.34,.15),(1.44,.2)],'Gold',7)
    if k%2:
        a = radians(30*k)
        figur(glanz,1.55*sin(a),-1.55*cos(a),.21,.62,'Gold',rng,n=6)
dreh(tee,0,0,[(1.4,1.98),(1.46,2.03),(1.5,2.0)],'Gold',28)
dreh(tee,0,0,[(1.495,2.0),(1.58,1.72),(1.76,1.26),(1.95,.86),(2.06,.66)],'Kuppelkupfer',28)
dreh(tee,0,0,[(2.0,.56),(2.44,.56),(2.47,.64),(2.53,.64)],'Teehausgrün',20)
for k in range(8):
    f = tee.child(.57*sin(k*pi/4),-.57*cos(k*pi/4),2.26,45*k)
    f.shape([(.12*cos(2*pi*j/10),-.02,.13*sin(2*pi*j/10)) for j in range(10)],[tuple(range(10))],'Gold')
    f.shape([(.085*cos(2*pi*j/10),-.026,.095*sin(2*pi*j/10)) for j in range(10)],[tuple(range(10))],'Fensterlicht')
dreh(tee,0,0,[(2.53,.6),(2.68,.5),(2.82,.28),(2.88,.1)],'Kuppelkupfer',20)
# The mandarin under his parasol.
dreh(glanz,0,0,[(2.86,.12),(2.92,.17),(2.98,.13)],'Gold',10)
figur(glanz,0,0,2.97,.5,'Gold',rng,n=7)
glanz.tube((.13,0,3.05),(.13,0,3.62),.014,'Gold',n=5)
dreh(glanz,.13,0,[(3.5,.27),(3.53,.27),(3.61,.15),(3.68,.02)],'Gold',12)

# --- The Church of Peace at its pond -------------------------------------------------------------------------------------------------
group('56  •  Friedenskirche')
surface('Friedensputz','e8d3a2',.8,texture=('cbb07a',(3.,3.,5.),.008))
friede = Frame('Friedenskirche',*FRIEDEN,TIEF,-9.)
L = 3.9
wand(friede.child(0,-1.2),L,-.2,.95,'Friedensputz',[((i-3)*.53,.02,.36,.76) for i in range(7)],n=6,tief=.1,glas='Fensterlicht',sprossen='Friedensputz')
wand(friede.child(0,-.62),L,1.14,1.66,'Friedensputz',[((i-3)*.53,1.27,.2,1.56) for i in range(7)],n=6,tief=.06)
friede.face([(-L/2-.05,-1.27,.94),(L/2+.05,-1.27,.94),(L/2+.05,-.62,1.2),(-L/2-.05,-.62,1.2)],'Schiefergrau')
for s in (-1,1):
    f = friede.child(s*L/2,0,0,s*90)
    f.face([(-.62,0,-.2),(.62,0,-.2),(.62,0,1.66),(0,0,2.02),(-.62,0,1.66)],'Friedensputz')
    f.face([(-s*u,0,h) for u,h in ((1.2,-.2),(.62,-.2),(.62,1.18),(1.2,.94))][::s],'Friedensputz')
    f.shape([(.17*cos(2*pi*j/12),-.012,1.5+.17*sin(2*pi*j/12)) for j in range(12)],[tuple(range(12))],'Fensterlicht')
friede.shape([(x,y_,z) for x in (-L/2-.07,L/2+.07) for y_,z in ((-.7,1.645),(0,2.05),(.7,1.645))],[(0,3,4,1),(1,4,5,2)],'Schiefergrau')
friede.box(0,-.66,1.645,L+.1,.08,.05,'Sandstein')
# The apse looks over the water.
f = friede.child(-L/2,0,0)
dreh(f,0,0,[(-.2,.52),(1.24,.52),(1.27,.57),(1.32,.57)],'Friedensputz',18)
dreh(f,0,0,[(1.32,.56),(1.6,.03)],'Schiefergrau',18)
for a in (-150.,-115.,-80.):
    f.child(.527*sin(radians(a+90)),-.527*cos(radians(a+90)),.55,a+90).shape(
        [(u,0,h) for u,h in ((-.07,0),(.07,0),(.07,.34),(.035,.4),(-.035,.4),(-.07,.34))],[tuple(range(6))],'Fensterlicht')
# Free-standing bell tower: open arches on five floors.
f = friede.child(1.05,1.05,0)
hoch, weit = 4.55, .62
dreh(f,0,0,[(-.2,weit*.7071),(hoch,weit*.7071)],'Friedensputz',4)
for k in range(1,7):
    f.box(0,0,.9+.6*k,weit+.08,weit+.08,.05,'Sandstein')
for s in (0,-1,1):
    g = f.child(s*weit/2,-weit/2 if not s else 0,0,s*90)
    for k in range(1,6):
        for u in ((-.17,0.,.17) if k > 1 else (-.1,.1)):
            z0, b = .9+.6*k+.1, .055
            g.shape([(u-b,-.008,z0),(u+b,-.008,z0),(u+b,-.008,z0+.27),(u+.6*b,-.008,z0+.32),(u-.6*b,-.008,z0+.32),(u-b,-.008,z0+.27)],[tuple(range(6))],'Schatten' if k < 5 else 'Fensterlicht')
walmdach(f,0,0,weit+.16,weit+.16,hoch,.3,'Schiefergrau',first=weit/2+.05)
f.tube((0,0,hoch+.25),(0,0,hoch+.75),.014,'Gold',n=4)
f.tube((-.11,0,hoch+.6),(.11,0,hoch+.6),.014,'Gold',n=4)
# Cloister with a tiled roof between tower and pond walk.
f = friede.child(L/2+1.15,-.9,0)
f.box(0,.28,.4,2.2,.1,1.2,'Friedensputz')
for i in range(8):
    dreh(f,-1.02+.29*i,-.3,[(-.05,.045),(.02,.045),(.03,.03),(.6,.028),(.68,.055)],'Marmor',6)
f.box(0,-.3,.73,2.2,.12,.1,'Friedensputz')
f.face([(-1.14,-.42,.77),(1.14,-.42,.77),(1.14,.36,1.05),(-1.14,.36,1.05)],'Schiefergrau')

a, b, w, l = TEICH
schilf = Frame('Friedensteich • Schilf')
scheibe_wasser('Friedensteich',schilf,a,b,TIEF-.2,1.1*w,1.1*l,64)
surface('Schilfgrün','8fa353',.95,texture=('64803a',(9.,9.,3.),.01))
for q in (12.,20.,63.,71.,120.,176.,188.,206.,231.,318.,331.,349.):
    u, v = a+1.03*w*cos(radians(q)), b+1.03*l*sin(radians(q))
    for _ in range(11):
        x, d = u+rng.uniform(-.34,.34), v+rng.uniform(-.2,.2)
        h, k = rng.uniform(.3,.62), rng.uniform(-.09,.09)
        schilf.shape([(x-.022,d,TIEF-.3),(x+.022,d,TIEF-.3),(x+k,d-.02,TIEF-.2+h)],[(0,1,2)],'Schilfgrün')

# --- Visitors and gardeners ---------------------------------------------------------------------------------------------------------
group('58  •  Besucher und Gärtner')
rng = Random(1786)


def tritt(t):
    """A place on the stairs: 0 at the palace, 6 at the parterre. Returns r and the height."""
    k = min(5,int(t))
    q = t-k
    if q < LAUF/P:
        j = min(STUFEN-2,int(q*P/LAUF*(STUFEN-1)))
        return kante(k,0.)-q*P, niveau(k)-(j+1)*H/STUFEN+.002
    return kante(k,0.)-q*P, niveau(k+1)+.006


gaeste = []
for t,q,n in ((-.55,.35,2),(.6,.75,2),(.1,1.3,1),(-.7,1.75,3),(.5,2.2,2),(-.3,2.72,2),(.75,3.05,1),(-.6,3.5,2),(.35,3.75,3),(-.15,4.3,2),(.7,4.72,2),(-.7,5.1,1),(.2,5.5,2)):
    r, z = tritt(q)
    gaeste.append((*park(t,r),z,n))
# On the palace terrace, round the fountain, on the avenues.
for t,r,n in ((-.75,-2.75,2),(-.2,-2.,3),(-2.05,-2.3,2),(-1.9,-1.4,1),(-3.1,-.3,2),(-5.9,-.32,2),(5.4,-.3,3),(7.2,-.34,1),(8.6,-.6,2),(-8.7,-.7,2),(2.,-1.35,2)):
    gaeste.append((*park(t,r),.012,n))
for a,q,n in ((8,3.95,2),(38,4.1,2),(75,3.9,3),(103,4.05,2),(150,3.95,2),(186,4.1,2),(214,3.9,3),(243,4.1,2),(262,3.85,2),(287,4.05,3),(312,3.9,2),(341,4.1,2)):
    gaeste.append((*park(q*cos(radians(a)),BRUNNEN+q*sin(radians(a))),Z+.003,n))
for t,r,n in ((-.4,-13.,2),(.6,-13.4,3),(2.6,-13.1,2),(-3.9,-13.2,2),(6.1,-13.,2),(-6.6,-13.1,1),(6.3,BRUNNEN+.3,2),(7.2,BRUNNEN-.5,2),(-6.4,BRUNNEN-.3,3),(-7.4,BRUNNEN+.4,2),
              (.4,-24.6,2),(-.5,-26.4,2),(.2,-28.4,3),(3.4,-28.7,2),(-3.7,-28.8,2),(5.4,-28.9,2)):
    gaeste.append((*park(t,r),Z+.003,n))
wege_ = [(-10.4,BRUNNEN,2),(-13.2,BRUNNEN-.4,3),(-16.6,BRUNNEN+.3,2),(-19.8,BRUNNEN,2),(10.8,BRUNNEN+.2,2),(13.9,BRUNNEN-.3,2),(17.3,BRUNNEN+.3,3),(20.6,BRUNNEN,2),
         (.1,-30.6,2),(-.3,-37.4,2),(.4,-40.6,2),(-.4,-44.2,3),(.3,-48.4,2),(-.2,-53.6,2),(.3,-57.6,2),(-3.4,-37.4,2),(4.6,-37.2,2),(8.4,-37.4,2),
         (3.4,-45.3,2),(9.6,-30.,2),(-11.,-30.2,2),(-11.6,-4.,1),(-11.5,-9.,2),(11.7,-6.,2),(11.5,-12.6,2)]
gaeste += [(*park(t,r),hoehe(*park(t,r))+.05,n) for t,r,n in wege_]
gaeste += [(x,d,hoehe(x,d)+.05,n) for x,d,n in ((-11.6,-40.6,2),(-13.,-44.3,3),(-15.4,-44.,2),(7.4,-44.8,2),(12.75,-44.6,3),(15.8,-45.,2),(4.6,-53.1,2),(9.6,-53.6,2),(14.8,-52.8,2))]
for s,x0 in ((-1,GALERIE),(1,GALERIE)):
    for t,n in ((-1.5,2),(-.1,3),(1.7,2)):
        gaeste.append((*park(s*x0+t,-4.3),HOF+.02,n))
    for t,n in ((-.3,2),(4.2,2)):
        gaeste.append((*park(s*x0+t,-7.4),GARTEN+.02,n))
KLEIDER = ['f4efe4','c8402f','3d6b9a','e8b23c','5b8c6a','d9738a','f0f0ee','7a5a8c','2f3f5a','e07f3a','9fc3d6']
strollers('Besucher',1747,gaeste,KLEIDER,.3)

leute = Frame('Gärtner',0,0,0,-NEIGUNG)
surface('Gärtnerhose','4a5a3c',.9)
surface('Strohhut','e6cd86',.85)
surface('Haut','d59d78',.7)
surface('Hemd','f2ede2',.85)
surface('Karrenholz','a9743f',.8)
surface('Eisen','3a3c40',.5,.5)


def gaertner(x, y, z, blick_, griff=None, h=.31):
    """A gardener with straw hat and green apron. The hands go where the work is."""
    f = leute.child(x,y,z,blick_)
    for s in (-1,1):
        f.tube((s*.05*h,s*.06*h,0),(s*.06*h,0,.47*h),.055*h,'Gärtnerhose',n=5)
    dreh(f,0,0,[(.44*h,.1*h),(.62*h,.12*h),(.8*h,.13*h),(.84*h,.05*h)],'Hemd',7)
    f.shape([(-.1*h,-.115*h,.4*h),(.1*h,-.115*h,.4*h),(.085*h,-.13*h,.74*h),(-.085*h,-.13*h,.74*h)],[(0,1,2,3)],'Gärtnerhose')
    f.lump(0,-.01*h,.91*h,.062*h,.066*h,.075*h,'Haut',n=6)
    dreh(f,0,0,[(.935*h,.16*h),(.95*h,.15*h),(.96*h,.08*h),(1.03*h,.06*h)],'Strohhut',8)
    for s in (-1,1):
        ziel = griff[0 if s < 0 else 1] if griff else (s*.2*h,-.08*h,.42*h)
        f.tube((s*.12*h,0,.76*h),ziel,.036*h,'Hemd',.03*h,n=5)


def karren(x, y, z, dreh_, last):
    """A two-wheeled cart that carries orange trees in their tubs."""
    f = leute.child(x,y,z,dreh_)
    f.box(0,0,.17,.86,.4,.04,'Karrenholz')
    for s in (-1,1):
        f.box(0,s*.19,.22,.86,.03,.08,'Karrenholz')
        rad = [(.13*cos(2*pi*j/12),.13*sin(2*pi*j/12)) for j in range(12)]
        for (a,b),(c,e) in zip(rad,rad[1:]+rad[:1]):
            f.tube((a,s*.235,.135+b),(c,s*.235,.135+e),.014,'Eisen',n=4)
        for j in range(3):
            f.tube((rad[2*j][0],s*.235,.135+rad[2*j][1]),(rad[2*j+6][0],s*.235,.135+rad[2*j+6][1]),.009,'Karrenholz',n=4)
        f.tube((.42,s*.12,.19),(.86,s*.1,.2),.013,'Karrenholz',n=4)
    f.tube((.86,-.12,.2),(.86,.12,.2),.013,'Karrenholz',n=4)
    for i in range(last):
        baumchen(f,-.24+.42*i,0,.19,.5,rng)


# In front of the palace and on the cross walk: a cart with orange trees, two men with a tub between them.
karren(1.72,-2.2,.012,180.,2)
gaertner(.66,-2.2,.012,90.,((-.1,-.2,.2),(.1,-.2,.2)))
for x,y,z in ((-1.35,-1.62,.012),(4.6,-28.75,Z)):
    baumchen(leute,x,y,z+.07,.56,rng)
    leute.tube((x-.36,y-.1,z+.17),(x+.36,y-.1,z+.17),.012,'Karrenholz',n=4)
    gaertner(x-.4,y,z,90.,((-.1,-.05,.17),(.1,-.05,.17)))
    gaertner(x+.4,y,z,-90.,((-.1,-.05,.17),(.1,-.05,.17)))
karren(-2.5,-28.85,Z,0.,2)
gaertner(-1.44,-28.85,Z,-90.,((-.1,-.2,.2),(.1,-.2,.2)))
gaertner(5.4,-23.4,Z+.05,20.)
gaertner(-5.2,-22.9,Z+.05,-35.)
gaertner(7.95,-16.6,Z,90.,((-.06,-.2,.24),(.06,-.2,.26)))

# Benches along the walks and under the trees at the water.
bank = Frame('Bänke',0,0,0,-NEIGUNG)
for t,r,dreh_ in ((-1.25,-39.,90),(1.25,-42.6,-90),(-1.25,-46.6,90),(1.25,-51.6,-90),(-1.25,-55.4,90),(3.1,-46.1,180),(5.6,-45.9,180),(-12.,BRUNNEN+1.2,0),(12.,BRUNNEN+1.2,0),(17.6,BRUNNEN+1.2,0),(-17.6,BRUNNEN+1.2,0)):
    f = bank.child(t,r,hoehe(*park(t,r))+.03,dreh_)
    f.box(0,0,.12,.62,.17,.03,'Rahmenweiß')
    f.box(0,.09,.24,.62,.025,.14,'Rahmenweiß')
    for s in (-1,1):
        f.box(s*.25,0,.06,.035,.15,.12,'Eisen')


# --- Woods ------------------------------------------------------------------------------------------------------------------------
group('60  •  Laub')
laub = [foliage('Laub '+h,h) for h in ('35512b','4c7230','658c3b','83a946','a0bb55','bfcd66','2a4a31','3b633f','527e54','5e3833','7a463b')]
# The lobes inside a crown: mottled, so that they read as leaves in shade.
laub += [foliage('Laubkern '+h,h,(dark,(7.,7.,7.),.09)) for h,dark in (('4b6e2f','233a19'),('618a3b','2f4a22'),('7ba049','3f5f2c'),('6d4038','3e2422'))]
KERN = 11
stamm = city_parts()
blatt = Batch(laub)


def knolle(x, d, z, r, h, tone, look, n=6):
    """One dark lobe inside a crown."""
    rows = []
    for q,w in ((-.5,.8),(.42,.84)):
        turn = look.uniform(0,1.)
        rows.append([xyz(x+r*w*u*cos(turn+2*pi*j/n),d+r*w*u*sin(turn+2*pi*j/n),z+h*q) for j in range(n) for u in (look.uniform(.84,1.16),)])
    foot, top = xyz(x,d,z-h*.95), xyz(x+.1*r*look.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        for face,step in (([foot,rows[0][k],rows[0][j]],0),([rows[0][j],rows[0][k],rows[1][k],rows[1][j]],1),([rows[1][j],rows[1][k],top],2)):
            blatt.face(face,KERN+3 if tone > 8 else KERN+min(2,step+(tone if step else 0)))


def laubbaum(x, d, z, h, r, n, tones, *, core=1, trunk=.26, look=None, lobes=7):
    """A broadleaf tree: dark lobes, each closed in by small leaves that grow paler towards the top."""
    look = look or Random(round(x*971)+round(d*389))
    span = TreeSpan(x,d,z,blatt)
    if h > .9:
        stamm.vertical(x,d,z-.2,z+.5*h,.026*h+.008,'Rinde',.016*h,5)
    middle, tall = h*(1+trunk)/2, h*(1-trunk)/2
    first, around = look.uniform(0,2*pi), max(2,lobes-2)
    form = [(look.uniform(-.1,.1),look.uniform(-.1,.1),.36,.62)]
    if lobes > 5:
        form.append((look.uniform(-.2,.2),look.uniform(-.2,.2),-.2,.66))
    form += [(.5*cos(first+j*2*pi/around),.5*sin(first+j*2*pi/around),look.uniform(-.4,.14),look.uniform(.48,.63)) for j in range(around)]
    total = sum(q*q for *_,q in form)
    size = min(.21,2.3/sqrt(n))
    m0, m1 = min(tones), max(tones)
    for a,b,c,q in form:
        cx, cd, cz = x+a*r, d+b*r, z+middle+c*tall
        knolle(cx,cd,cz,q*r*.9,q*tall*.92,core,look,6 if lobes > 5 else 5)
        m, turn = max(4,round(n*q*q/total)), look.uniform(0,2*pi)
        for j in range(m):
            s = 1-1.5*(j+.5)/m
            e, t = sqrt(1-s*s), turn+2.39996*j
            o = Vector((e*cos(t),e*sin(t),s))
            f = q*look.uniform(.86,1.06)
            p = Vector((cx+o.x*f*r,cd+o.y*f*r,cz+o.z*f*tall))
            along = Vector((-sin(t),cos(t),0))
            along = along.lerp(o.cross(along),look.random())
            along = (along+o*look.uniform(-.4,.4)).normalized()
            wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
            l = r*size*look.uniform(.7,1.1)
            i = look.choice(tones)
            if s < .0 and look.random() < .55:
                i = m0
            elif s > .6 and c > -.1 and look.random() < .4:
                i = m1
            blatt.face([xyz(*w) for w in (p-along*l,p+wide*l*.6,p+along*l,p-wide*l*.6)],i)
    span.finish()


def fichte(x, d, z, h, r, n, *, look=None):
    """A conifer: whorls of drooping boughs round a dark cone."""
    look = look or Random(round(x*773)+round(d*521))
    span = TreeSpan(x,d,z,blatt)
    stamm.vertical(x,d,z-.2,z+.3*h,.022*h,'Rinde',.018*h,5)
    m = max(6,round(sqrt(n*1.15)))
    k = max(5,round(n/m))
    for i in range(m):
        q = (i+.4)/m
        at, reach = h*(.13+.86*q), r*(1-q)**.86+.02*h
        turn = look.uniform(0,2*pi)
        for j in range(k if q < .72 else max(4,k-2)):
            a = turn+2*pi*j/k
            l, w = reach*look.uniform(.82,1.14), reach*look.uniform(.32,.46)+.012*h
            drop = h*(.075+.05*(1-q))*look.uniform(.7,1.2)
            c, s = cos(a), sin(a)
            blatt.face([xyz(x+.12*l*c,d+.12*l*s,z+at+.05*h),xyz(x+.62*l*c+w*s,d+.62*l*s-w*c,z+at-.42*drop),
                        xyz(x+l*c,d+l*s,z+at-drop),xyz(x+.62*l*c-w*s,d+.62*l*s+w*c,z+at-.42*drop)],look.choice((6,7,7,8) if q < .7 else (7,8,8)))
    ring = [(cos(j*pi/3),sin(j*pi/3)) for j in range(6)]
    for j in range(6):
        (a,b), (c,e) = ring[j], ring[(j+1)%6]
        blatt.face([xyz(x+.66*r*a,d+.66*r*b,z+.1*h),xyz(x+.66*r*c,d+.66*r*e,z+.1*h),xyz(x,d,z+.97*h)],6)
    span.finish()


def blick(*points):
    """An outline in the frame through points (t, r, z) that the woods must not cover."""
    return [lens.see(*park(t,r),z) for t,r,z in points]


sicht = [(r,blick((a,r,z),(b,r,z))) for a,b,r,z in (
    (-21.4,-12.7,-9.4,GARTEN+.1),(12.7,21.4,-9.4,GARTEN+.1),    # the gardens below the galleries
    (-12.4,-10.8,-14.4,-2.9),(10.8,12.4,-14.4,-2.9),            # the ramps
    (-10.9,10.9,-13.6,TIEF+.05),                               # the lowest wall
    (-8.6,8.6,-28.9,TIEF+.05),                                 # the parterre
    (-23.,-8.6,BRUNNEN-.9,TIEF+.05),(8.6,23.,BRUNNEN-.9,TIEF+.05),  # the main avenue
    (-6.5,12.,-34.6,TIEF-.2))]
sicht += [(lage(x,d)[1],[lens.see(x-w,d,z),lens.see(x+w,d,z)]) for x,d,w,z in (
    (TEEHAUS[0],TEEHAUS[1]-1.9,2.5,TIEF+.1),(FRIEDEN[0]+.8,FRIEDEN[1]-1.4,4.6,TIEF+.2),(TEICH[0],TEICH[1]-2.2,4.4,TIEF-.2))]


def kuppe(x, d, r):
    """The greatest height above sea level for a crown at this place."""
    best = 99.
    k = lens.scale(d,hoehe(x,d))
    u0, u1 = (x-r)*k, (x+r)*k
    nord = lage(x,d)[1]
    for tiefe,line in sicht:
        if nord > tiefe-.2 or u1 < line[0][0] or u0 > line[-1][0]:
            continue
        us, tops = [p[0] for p in line], [p[1] for p in line]
        low = max(float(np.interp(u,us,tops)) for u in (max(u0,us[0]),min(u1,us[-1])))
        best = min(best,lens.at((u0+u1)/2,low,d)[1])
    if d > 2:
        # Behind the palace the crowns stay below the hills.
        best = min(best,lens.at(x*k,.4335-.0011*min(18.,d-2)+.004*sin(1.7*x+d),d)[1])
    return best


rng = Random(1713)
baeume = 0
d = -66.
while d < NORD-.4:
    schritt = 2.15
    half = lens.reach(d)+1.
    x = -half+rng.uniform(0,schritt)
    while x < half:
        a, b = x+rng.uniform(-.34,.34)*schritt, d+rng.uniform(-.34,.34)*schritt
        x += schritt
        t, r = lage(a,b)
        frei, weit = offen(t,r), neben_weg(a,b)
        if frei > .42 or weit < .45:
            continue
        z = hoehe(a,b)
        nadel = rng.random() < (.55 if sin(.21*a+1.3)*sin(.19*b+.4) > .5 else .05)
        h = 2.75*rng.uniform(.8,1.22)*(1.12 if nadel else 1.)
        if weit < 1.3 or frei > .1:
            h *= .8
        breit = (.25 if nadel else .46)*h*rng.uniform(.9,1.12)
        h = min(h,kuppe(a,b,breit)-z)
        if h < .45:
            continue
        breit = min(breit,.56*h)
        voll = min(1.,h/2.2)
        aussen = abs(a)*lens.scale(b,z) > 23.
        n, lappen = (500,7) if b < -36 else (360,7) if b < -6 else (260,7)
        if aussen:
            n, lappen = n//2, 5
        if nadel:
            fichte(a,b,z-.05,h,breit,max(30,round((190 if b < -36 else 130 if b < -6 else 110)*voll)))
        else:
            q = rng.random()
            tones, core = (((9,9,10,10),9) if q < .03 else ((1,2,2,3,3,4),1) if q < .42 else ((1,1,2,2,3),0) if q < .74 else ((2,3,3,4,5),1))
            laubbaum(a,b,z-.05,h,breit,max(18,round(n*voll)),tones,core=core,lobes=lappen)
        baeume += 1
    d += schritt*.88
for i in range(74):
    # Bushes close the view under the crowns at the northern edge.
    a, b = -25.5+51*i/73+rng.uniform(-.25,.25), rng.uniform(11.4,12.6)
    if offen(*lage(a,b)) < .3:
        h = rng.uniform(.9,1.5)
        laubbaum(a,b,hoehe(a,b)-.15,h,.62*h,46,(0,1,1,2),core=0,trunk=0.,lobes=4)
print('Trees',baeume,'leaves',len(blatt.fs))
stamm.draw('Stämme',0,0,0)
ob = blatt.flush('Crown clusters • Sanssouci')
ob['breeze'] = .36

# --- The north: Bornstedt, the Ruinenberg, the Pfingstberg --------------------------------------------------------------------------
group('70  •  Bornstedt und Ruinenberg')
FERN, KANTE = 104., .4045
stadt = bd.City('Potsdam Nord',1853,near=11.,far=FERN,top=KANTE,level=-.12,turn=.42,shrink=.4,cell=(9.4,8.),storey=.42,pitch=.33,
                start=NORD,haze=(.04,.44))


def am(u, d):
    """The place at depth d that appears at u in the frame."""
    return u/lens.scale(d,stadt.base(d)), d


# Three low hills: the Ruinenberg on the line of the court of honour, the ridge of Bornstedt in the west, the Pfingstberg in the east.
stadt.hill(*am(4.4,49.),6.2,1.9,6.)
stadt.hill(*am(-13.2,36.),8.,1.3,5.)
stadt.hill(*am(20.4,76.),8.5,1.75,7.)
STEIN, DUNKEL = 'dcc593', 'b09868'


def saeule(b, x, y, z, h, r, ganz=True):
    """An Ionic column on its base; a broken one ends in a slanting stump."""
    b.block(x,y,z+.03*h,3.*r,3.*r,.06*h,STEIN)
    lathe(b,x,y,[(z+.06*h,1.25*r),(z+.1*h,r),(z+h,.84*r)],STEIN,10)
    if ganz:
        b.block(x,y,z+1.035*h,3.1*r,2.2*r,.07*h,STEIN)


# The artificial ruins of 1748: three tall columns with their entablature, a round temple, a pyramid, a piece of a theatre wall and
# the Norman tower of 1846 beside them.
b = city_parts()
b.block(.13,0,.03,1.3,.4,.06,DUNKEL)
for i in range(3):
    saeule(b,-.32+.3*i,0,.06,.98,.055)
saeule(b,.64,0,.06,.56,.055,False)
b.block(-.03,0,1.15,.84,.17,.09,STEIN)
b.block(-.06,0,1.225,.78,.2,.05,DUNKEL)
b.block(-.27,0,1.29,.3,.15,.07,STEIN)
stadt.put(b,*am(2.55,48.),.05,name='Ruinenberg • Säulen',haze=.09,flood=.8)
b = city_parts()
lathe(b,0,0,[(0,.44),(.05,.44),(.055,.39),(.1,.39)],DUNKEL,16)
for k in range(8):
    saeule(b,.31*cos(k*pi/4+.2),.31*sin(k*pi/4+.2),.1,.42,.034)
lathe(b,0,0,[(.55,.37),(.64,.37),(.645,.4),(.67,.4)],STEIN,16)
lathe(b,0,0,[(.67,.36),(.75,.32),(.82,.2),(.85,.06)],DUNKEL,16)
stadt.put(b,*am(3.92,48.4),0.,name='Ruinenberg • Rundtempel',haze=.09,flood=.8)
b = city_parts()
# The wall steps down where it has fallen; two rows of arches show the sky through it.
umriss = [(-.62,0.),(.62,0.),(.62,.34),(.5,.36),(.47,.52),(.3,.55),(.28,.78),(.1,.8),(.06,1.),(-.34,1.02),(-.4,.9),(-.62,.86)]
b.add([(x,y,z) for y in (-.09,.09) for x,z in umriss],[tuple(range(12)),tuple(range(23,11,-1))]+[(i,12+i,12+(i+1)%12,(i+1)%12) for i in range(12)],STEIN)
for z,n in ((.08,5),(.46,4),(.76,2)):
    for i in range(n):
        x = -.5+.25*i
        r = .075
        b.face([(x+u*r,-.094,z+v) for u,v in ((-1,0),(1,0),(1,.13),(.7,.185),(0,.21),(-.7,.185),(-1,.13))],'6a5c49')
for z,l in ((.4,1.24),(.72,.92)):
    b.block(-.62+l/2,-.1,z,l,.03,.035,DUNKEL)
stadt.put(b,*am(4.98,49.),-.06,name='Ruinenberg • Theaterwand',haze=.09,flood=.8)
b = city_parts()
_w, _h = .44, 1.42
b.block(0,0,_h/2,_w,_w,_h,'d9bf8d')
for z in (.5,.98):
    b.block(0,0,z,_w+.04,_w+.04,.03,STEIN)
b.block(0,0,_h+.02,_w+.08,_w+.08,.05,STEIN)
for x in (-.2,0.,.2):
    for y in (-.2,.2):
        b.block(x,y,_h+.1,.1,.1,.12,'d9bf8d')
for z in (.14,.62,1.06):
    for x in (-.1,.1):
        b.face([(x+u,-_w/2-.006,z+v) for u,v in ((-.045,0),(.045,0),(.045,.2),(0,.27),(-.045,.2))],'smoke')
b.vertical(-.25,-.02,0,1.66,.085,'d9bf8d',.085,8)
b.vertical(-.25,-.02,1.66,1.8,.1,DUNKEL,.01,8)
b.block(.42,.02,.27,.5,.4,.54,'d9bf8d')
b.block(.42,.02,.56,.54,.44,.05,STEIN)
for x in (.3,.52):
    b.face([(x+u,-.186,.12+v) for u,v in ((-.05,0),(.05,0),(.05,.22),(0,.3),(-.05,.22))],'smoke')
stadt.put(b,*am(6.05,49.2),-.05,name='Ruinenberg • Normannischer Turm',haze=.09,flood=.8)
b = city_parts()
b.vertical(0,0,0,.52,.36,DUNKEL,.02,4)
stadt.put(b,*am(3.2,47.),.5,name='Ruinenberg • Pyramide',haze=.09)

# The Orangery on its ridge: two belvedere towers joined by a colonnade, long wings of tall windows, a pavilion at either end.
b = city_parts()
OR = 'ecd9ae'
for s in (-1,1):
    b.block(s*3.1,0,.5,3.7,1.1,1.,OR)
    b.block(s*3.1,0,1.03,3.8,1.2,.07,'stone')
    b.face([(s*3.1-1.9,-.6,1.065),(s*3.1+1.9,-.6,1.065),(s*3.1+1.6,0,1.28),(s*3.1-1.6,0,1.28)],'8f9aa0')
    b.face([(s*3.1+1.9,.6,1.065),(s*3.1-1.9,.6,1.065),(s*3.1-1.6,0,1.28),(s*3.1+1.6,0,1.28)],'8f9aa0')
    for i in range(11):
        bd._pane(b,s*3.1,0,0,.553,(i-5)*.325,.08,.2,.78,'honey' if i%3 == 1 else 'cool')
    b.block(s*5.4,-.12,.72,1.05,1.5,1.44,OR)
    b.block(s*5.4,-.12,1.47,1.15,1.6,.07,'stone')
    lathe(b,s*5.4,-.12,[(1.5,.8),(1.74,.02)],'8f9aa0',4,pi/4)
    for u in (-.3,0.,.3):
        for z,h in ((.1,.62),(.86,.46)):
            bd._pane(b,s*5.4,-.12,0,.753,u,z,.17,h,'cool' if z < .5 else 'honey')
    # A tower with open arches on top.
    b.block(s*.86,-.05,1.05,.62,.62,2.1,OR)
    for z in (1.02,1.62,2.12):
        b.block(s*.86,-.05,z,.72,.72,.055,'stone')
    for z,h in ((1.12,.42),(1.7,.36)):
        for a in (0,pi/2,-pi/2):
            for u in (-.15,.15):
                bd._pane(b,s*.86,-.05,a,.313,u,z,.17,h,'honey' if z > 1.5 else 'cool')
    lathe(b,s*.86,-.05,[(2.14,.52),(2.36,.02)],'8f9aa0',4,pi/4)
b.block(0,.05,.62,1.2,1.,1.24,OR)
b.block(0,.02,1.27,1.2,1.1,.06,'stone')
bd._pane(b,0,.05,0,.503,0,.1,.5,1.02,'smoke')
for i in range(6):
    b.vertical(-.45+.18*i,-.3,1.3,1.78,.028,'f3efe6',.024,6)
b.block(0,-.3,1.83,1.1,.2,.1,'stone')
stadt.put(b,*am(-13.2,36.),.1,name='Orangerie',haze=.1,flood=.45)

# The church of Bornstedt with its free-standing campanile, joined by an arcade, and the lake below it.
b = city_parts()
BO = 'ecdcb6'
b.block(0,0,.4,1.7,.62,.8,BO)
b.add([(-.92,-.38,.78),(.92,-.38,.78),(.92,0,1.02),(-.92,0,1.02),(.92,.38,.78),(-.92,.38,.78)],[(0,1,2,3),(4,5,3,2)],'9a8f86')
for s in (-1,1):
    b.face([(s*.853,s*-.31,.78),(s*.853,s*.31,.78),(s*.853,0,.985)],BO)
for i in range(5):
    bd._pane(b,0,0,0,.313,(i-2)*.32,.3,.12,.36,'honey')
lathe(b,.85,0,[(0,.27),(.6,.27)],BO,10)
lathe(b,.85,0,[(.6,.3),(.78,.02)],'9a8f86',10)
b.block(-1.3,-.02,.85,.32,.32,1.7,BO)
for z in (.62,1.12,1.7):
    b.block(-1.3,-.02,z,.38,.38,.035,'stone')
for z,n in ((.72,2),(1.24,3)):
    for a in (0,pi/2,-pi/2):
        for i in range(n):
            bd._pane(b,-1.3,-.02,a,.163,(i-(n-1)/2)*.1,z,.065,.32,'smoke' if n == 2 else 'honey')
lathe(b,-1.3,-.02,[(1.71,.27),(1.84,.01)],'9a8f86',4,pi/4)
b.block(-1.,-.1,.38,.34,.1,.1,BO)
b.vertical(-1.05,-.1,0,.34,.03,'stone',.03,6)
stadt.put(b,*am(-3.3,56.5),.12,name='Bornstedt • Kirche',haze=.14,flood=.7)


def see(name, u, d, breit, tief, n=44):
    """A lake on the falling ground, its shore a little uneven. The houses keep away from it."""
    x, d = am(u,d)
    stadt.reserve(x,d,2*breit+.8,2*tief+1.)
    rand = [(1+.05*sin(3*q)+.04*sin(5*q+1.)) for q in [2*pi*j/n for j in range(n)]]
    vs = [xyz(x,d,stadt.ground(x,d)+.05)]
    for k in (.5,1.):
        for j in range(n):
            a, b = x+k*rand[j]*breit*cos(2*pi*j/n), d+k*rand[j]*tief*sin(2*pi*j/n)
            vs.append(xyz(a,b,stadt.ground(a,b)+.05))
    fs = [(0,1+j,1+(j+1)%n) for j in range(n)]+[(1+j,1+n+j,1+n+(j+1)%n,1+(j+1)%n) for j in range(n)]
    ob = mesh(name,vs,fs,bd._wet(stadt.haze,.1),True)
    for j in range(0,n,2):
        a, b = x+1.07*rand[j]*breit*cos(2*pi*j/n), d+1.12*rand[j]*tief*sin(2*pi*j/n)
        if sin(2*pi*j/n) > -.25 and ufer_.random() < .8:
            stadt.tree(a,b,ufer_.uniform(.3,.5)*stadt.size(b))
    return ob


ufer_ = Random(77)
see('Bornstedter See',-6.1,46.,4.,7.6)
# Open meadows between the park and the lake.
stadt.reserve(*am(-6.05,26.),8.,25.)
stadt.reserve(*am(-13.2,30.),12.5,6.6)

# Woods on the hills, low in front of the monuments.
for u,d,w,l,n in ((4.4,49.,7.2,5.4,190),(20.5,75.,7.,5.,120),(-13.2,37.6,8.,2.6,60)):
    x0, d0 = am(u,d)
    stadt.reserve(x0,d0,2*w,2*l)
    for _ in range(n):
        a, q = ufer_.uniform(0,2*pi), sqrt(ufer_.random())
        x, d = x0+w*q*cos(a), d0+l*q*sin(a)
        frei = [(p,e,b_,t_) for p,e,b_,t_ in (
            (*am(2.55,48.),.95,1.9),(*am(3.92,48.4),.75,1.9),(*am(4.98,49.),.9,2.2),(*am(6.05,49.2),.8,2.2),(*am(3.2,47.),.6,1.2),
            (*am(18.6,75.),1.5,3.2),(*am(-13.2,36.),6.3,2.6)) if abs(x-p) < b_ and e-t_ < d < e+1.5]
        if frei:
            continue
        stadt.tree(x,d,ufer_.uniform(.44,.68)*stadt.size(d))

# The Belvedere on the Pfingstberg: two towers, colonnades and the hall between them.
b = city_parts()
PF = 'e9d5a4'
for s in (-1,1):
    b.block(s*.72,0,.62,.42,.42,1.24,PF)
    for z in (.5,.88,1.25):
        b.block(s*.72,0,z,.5,.5,.045,'stone')
    for a in (0,pi/2,-pi/2):
        for u in (-.09,.09):
            bd._pane(b,s*.72,0,a,.213,u,.93,.1,.27,'honey')
        bd._pane(b,s*.72,0,a,.213,0,.56,.12,.26,'cool')
    lathe(b,s*.72,0,[(1.27,.36),(1.42,.01)],'a89a86',4,pi/4)
b.block(0,.1,.24,1.1,.3,.48,PF)
b.block(0,.1,.72,1.1,.24,.05,'stone')
for i in range(8):
    b.vertical(-.47+.134*i,.02,.48,.7,.018,'f3efe6',.018,5)
for i in range(4):
    bd._pane(b,0,.1,0,.153,(i-1.5)*.25,.06,.14,.32,'smoke')
stadt.put(b,*am(18.6,75.),-.08,name='Pfingstberg • Belvedere',haze=.2,flood=1.,scale=1.05)

# From the court of honour a straight avenue leads to the ruins on their hill.
stadt.avenue([park(0.,13.),park(0.,22.),park(-.4,32.),(am(2.75,42.)[0],42.)],.95,trees=True,lamps=False)


def viertel_(x, d):
    """What stands where: Bornstedt in the west, villas in the east, parks and fields between them."""
    u = x*lens.scale(d,stadt.base(d))
    q = art.random()
    if d < 39 and -9.6 < u < -2.4:
        return 'park'
    if d < 20:
        return 'villas' if u > 9.5 and q < .7 else 'park' if q < .55 else 'copse'
    if d > 84:
        return 'copse' if q < .5 else 'quarter' if u > 14 and q < .8 else 'field' if q < .8 else 'village'
    if u > 7:
        return 'villas' if q < .74 else 'park' if q < .9 else 'quarter'
    if u < -9.5:
        return 'copse' if q < .5 else 'village' if q < .74 else 'field'
    if u < 1.2:
        return 'villas' if q < .5 else 'village' if q < .74 else 'copse' if q < .9 else 'field'
    return 'copse' if q < .7 else 'field'


art = Random(1786)
stadt.fill(kinds=viertel_,walls=('f1e2c4','e9cfa4','e2b98f','f3ece0','d9a98a','d8cdb8'),
           roofs=('b8553c','a54a35','c2674a','93493a','6c6f7a'),roof=('gable','hip','gable'),rise=.45,floors=(2,3,3,4),leafy=1.3,lit=.3,lamps=0,lawn='7f9a52',paving='b9a98c')
stadt.stats()

group('80  •  Horizont')
# Two lakes of the Havel between wooded shores, the heath and a flat rise with wind turbines behind them.
lens_z = lens.at(0.,KANTE+.0012,FERN+.3)[1]
bd.water('Havelseen',near=FERN+.3,far=140.,level=lens_z,top=.3972,deep='4a7f9c',haze=(.12,.4),glitter=1.6)
bd.hills('Nedlitzer Ufer',[(-31,.36),(-21,.34),(-19.2,.2),(-17.8,-.25),(-11.4,-.25),(-9.8,.14),(-8.,.3),(-6.4,.2),(-5.3,-.25),(.2,-.25),(1.6,.18),(4.,.3),
          (6.6,.22),(8.,-.25),(16.,-.25),(17.4,.18),(19.6,.3),(31,.32)],
         d=109.,foot=KANTE+.0008,haze=.3,seed=4,detail=.7,canopy=.1)
heide = bd.hills('Döberitzer Heide',[(-31,.34),(-22,.42),(-14,.3),(-6,.36),(0,.3),(8,.34),(15,.4),(22,.46),(31,.4)],d=150,foot=.3972,haze=.4,seed=6,detail=.65)
nauen = bd.hills('Nauener Platte',[(-31,.62),(-18,.7),(-8,.6),(0,.56),(10,.62),(20,.74),(31,.7)],d=182,foot=.3972,haze=.56,seed=9,detail=.65)
for u,h,a in ((-1.95,1.15,.3),(-1.15,1.02,1.2),(-.35,1.1,.8),(9.9,1.05,.5),(10.9,1.2,1.5),(12.1,1.08,.1),(13.4,1.16,.9),(14.6,1.02,1.7),(-16.4,1.1,.6),(-15.2,1.2,1.4),(-18.,1.05,.2)):
    x, d, z = nauen.crest(u)
    bd.put(bd.turbine(h/lens.scale(d,z),angle=a),f'Windpark • {u}',x,d,z-.1,.2,haze=.34,paint=True)

# --- Lights --------------------------------------------------------------------------------------------------------------------------
group('90  •  Licht')
scheibe('Laternenglas','f4ead0','e2d2aa',9.,'ffc77c')
surface('Laternengrün','2f4a3c',.5,.4)
pfosten = Frame('Parklaternen')


def laterne(x, d, z, h=.92, power=7., *, licht=True, tone='ffbd74', r=.05):
    """A park lantern. Every other one throws light."""
    pfosten.tube((x,d,z-.1),(x,d,z+h),.018,'Laternengrün',.012,n=5)
    pfosten.lump(x,d,z+h+r*.7,r,r,r*1.15,'Laternenglas',n=6)
    if licht:
        lamp('Laterne',xyz(x,d,z+h+.14),power,.09,tone)


# The palace in warm light from the edge of its terrace, the dome from the roof.
for t,w in ((-7.95,24.),(-6.1,29.),(-4.25,29.),(4.25,29.),(6.1,29.),(7.95,24.)):
    schloss.light('Schloss',(t,-2.35,.14),w,.35,'ffc27e',(t,0.,1.))
for t in (-1.5,1.5):
    schloss.light('Mittelbau',(t,-2.9,.14),34.,.35,'ffc884',(.5*t,-.7,1.15))
for t in (-1.9,1.9):
    schloss.light('Kuppel',(t*1.25,-.1,2.16),15.,.25,'ffe2b4',(t*.3,.1,2.7))
for s in (-1,1):
    schloss.light('Seitenflügel',(s*10.9,1.1,.1),18.,.3,'ffc27e',(s*10.9,2.6,.75))
    lauben.light('Laube',(s*9.55,-1.15,1.),5.,.12,'ffc070')
# Small lights on the stairs and along the vines.
for k in range(6):
    treppe.light('Treppe',((-1)**k*(TREPPE-.12),kante(k,0.)-LAUF-.3,niveau(k+1)+.34),6.,.08,'ffbd70')
for k,ts in enumerate(((5.,),(-4.,8.6),(3.4,),(-7.6,7.2),(-3.4,))):
    for t in ts:
        wein.light('Weinberg',(t,kante(k,t)-.72,niveau(k+1)+.16),4.5,.1,'ffb765',(t,kante(k,t),niveau(k+1)+.3))
# The fountain from its basin, the marble figures from the gravel.
for s in (-1,1):
    beet.light('Fontäne',(s*.55,BRUNNEN-.35,SPIEGEL+.06),9.,.2,'e6f0ff',(0.,BRUNNEN,SPIEGEL+2.2))
for a in (45.,135.,225.,315.):
    beet.light('Rondell',(4.1*cos(radians(a)),BRUNNEN+4.1*sin(radians(a)),Z+.55),17.,.15,'ffd9a2')
for s,f in ((-1,kammern),(1,bilder)):
    for t in (-2.9,2.9):
        f.light('Galerie',(t,-2.6,.12),12.,.3,'ffc27e',(t,0.,.8))
    f.light('Galerie',(0.,-3.1,.12),11.,.3,'ffc884',(0.,0.,1.6))
x, d = park(*MUEHLE)
lamp('Mühle',xyz(x+1.9,d-2.3,.5),30.,.3,'ffc27e',xyz(x,d,1.9))
lamp('Mühle',xyz(x-1.6,d-2.6,.5),24.,.3,'ffc27e',xyz(x,d-.6,2.8))
for u,w in ((-1.9,9.),(1.9,9.)):
    tee.light('Teehaus',(u,-2.6,.15),w,.25,'ffc476',(.3*u,-1.,1.))
tee.light('Teehaus',(0.,-1.7,1.05),4.,.12,'ffb765')
friede.light('Friedenskirche',(-1.3,-3.1,.1),13.,.3,'ffc27e',(-.8,-1.,.9))
friede.light('Friedenskirche',(1.4,-3.1,.1),13.,.3,'ffc27e',(1.2,-1.,1.4))
friede.light('Glockenturm',(1.05,-.2,2.1),9.,.2,'ffcf94',(1.05,1.,3.6))
# Lanterns along the walks.
for t,r,an in ((-10.,BRUNNEN-1.2,1),(-15.5,BRUNNEN-1.2,1),(-21.,BRUNNEN-1.2,1),(10.,BRUNNEN-1.2,1),(15.5,BRUNNEN-1.2,1),(21.,BRUNNEN-1.2,1),
               (-1.2,-29.9,1),(1.2,-29.9,0),(-1.25,-37.,0),(1.25,-37.,1),(-1.25,-43.,1),(1.25,-46.8,0),(-1.25,-50.4,0),(1.25,-54.,1),
               (-4.6,-39.,1),(6.2,-36.6,1),(4.7,-45.9,0),(7.9,-27.9,1),(-7.9,-27.9,1),(7.9,-14.2,1),(-7.9,-14.2,1)):
    x, d = park(t,r)
    laterne(x,d,hoehe(x,d),licht=bool(an))
for x,d,an in ((-12.2,-43.6,1),(9.2,-44.1,1),(14.6,-44.2,1),(7.4,-54.,1),(17.6,-52.6,0)):
    laterne(x,d,hoehe(x,d),licht=bool(an))
# Far away: the ruins, the Orangery, the Belvedere and the church of Bornstedt.
for u,d,w,oben_ in ((2.55,46.2,8.,.7),(5.5,46.6,10.,.8),(-15.6,33.8,7.,.7),(-13.2,33.6,9.,1.3),(-10.8,33.8,7.,.7),(18.6,72.8,8.,.7),(-3.45,54.6,8.,.8)):
    x, d = am(u,d)
    z = stadt.ground(x,d)
    lamp('Fernlicht',xyz(x,d,z+.35),w,.3,'ffc27e',xyz(x,d+1.9,stadt.ground(x,d+1.9)+oben_))
# None of these lamps may show as a bright disc in the water or in a window.
for ob in bpy.data.objects:
    if ob.type == 'LIGHT' and ob.name.split('.')[0] in ('Schloss','Mittelbau','Kuppel','Seitenflügel','Laube','Treppe','Weinberg','Fontäne','Rondell','Galerie','Mühle',
                                                        'Teehaus','Friedenskirche','Glockenturm','Laterne','Fernlicht'):
        ob.visible_glossy = False
finish()
