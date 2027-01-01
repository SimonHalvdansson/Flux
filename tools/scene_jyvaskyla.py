"""Jyväskylä on a clear October day, looking north-west (bearing 318 degrees) from the Kuokkala shore over the lake Jyväsjärvi.

From left to right: the bridge to Kuokkala (280 degrees), the university (288), the hill Laajavuori with its ski jump far behind (312), the water tower on the
wooded ridge Harju above the granite stair Neron portaat (317), the town church (319) and the harbour (333). Some 60 degrees of horizon are squeezed into the frame.
The bridge is turned to cross the picture, the shore road and the railway are left out and the park of the church runs down to the lake. The ridge is lower than it is.
The islet with the sauna, the steamer, the rally show and the wooden storehouses are invented. Drawn from memory: the end of the church that carries the tower, the look of
the water tower, the town hall, the dance hall and the university, and the lakes behind the ridge.
"""
from math import acos, atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from city_kit import city_bond, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 13., 3.9
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
JÄRVI = -.7                                   # the water. Quays and streets by the shore lie at nought
katu_ = lens.recede(5.,0.,60.,.452)           # the ground of the town falls away behind the shore
RUUTU = -7.                                   # how far the streets of the town are turned
ALKU = -5.2, 3.2                              # where the street to the stair meets the shore

# --- Materials -------------------------------------------------------------------------------


def pinta(nimi, vaalea, tumma, karheus=.75, mitta=(2.4,2.6,2.9), kohou=.011, metalli=0.):
    return surface(nimi,vaalea,karheus,metalli,(tumma,mitta,kohou))


def kellon_mukaan(nimi, sävy, teho, arvot):
    """Let a surface glow by the hour. arvot holds the strength from dawn to night."""
    bs = material(nimi).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(sävy)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',teho*arvot[('dawn','day','evening','dusk','night').index(phase)],frame)


for nimi,vaalea,tumma in (
        ('Rappaus valkoinen','f4f0e6','ddd6c8'), ('Rappaus kerma','f0e1c1','d8c5a0'), ('Rappaus okra','e3b768','c69a4d'), ('Rappaus keltainen','efd08c','d5b36c'), ('Rappaus harmaa','d3cec4','b8b2a7'),
        ('Rappaus persikka','e4b793','c99a76'), ('Torni','f3eee2','ddd5c5'), ('Kivi vaalea','ddd3c2','bfb4a2'), ('Graniitti','b9b2aa','938c85'), ('Graniitti punertava','c2a79a','9c8276'), ('Laiturikivi','a99f94','786f66'),
        ('Betoni','cbc6bd','a5a097'), ('Asfaltti','8b8782','74706c'), ('Kiveys','cdc1b0','aba08f'), ('Hiekkatie','d3bf9e','b49f7e'), ('Nurmi','8a9a48','6b7a38'),
        ('Huopa','5d6067','484b52'), ('Pelti harmaa','8f979c','747c82'), ('Pelti ruskea','7a4f42','5f3b31'), ('Pelti musta','4b4f56','383c42'), ('Pelti vihreä','6f9384','567868'), ('Pelti punainen','a2463a','81342b'),
        ('Kirkon katto','69766f','525e58'), ('Kupari','83a393','638374'),
        ('Punamulta','a83c2e','85291f'), ('Valkoinen lauta','f6f2e9','ddd7ca'), ('Harmaa puu','a69c8f','7d7469'), ('Laituripuu','b8956f','8f6f4f'), ('Puu','a87c58','7d583c'), ('Paalu','6a5344','483629'), ('Tervapuu','43342d','2b211d'),
        ('Mahonki','9b5a38','74402a'), ('Kansi','cba87b','a28158'), ('Tuohi','ece6da','b7aea0'), ('Männynrunko','ad6b49','7f4c34'), ('Runko','6e5542','4d3a2d'), ('Rauta','32373d','22262b'), ('Multa','6b5040','4d382c'), ('Olki','d4b268','ad8c46')):
    pinta(nimi,vaalea,tumma)
for nimi,sävy in (
        ('Valkoinen','fbf8f1'), ('Punainen','c5352b'), ('Tummanpunainen','8c2c28'), ('Sininen','2a5c9c'), ('Tummansininen','25385a'), ('Vaaleansininen','7fb3d2'), ('Vihreä','2f7353'), ('Musta','2a2c32'), ('Keltainen','f0be3c'),
        ('Oranssi','e8722c'), ('Turkoosi','3f9f9b'), ('Roosa','df7f96'), ('Lila','8b6fae'), ('Lakka','b0703d'), ('Hopea','cfd3d6'),
        ('Iho','dfa584'), ('Tumma iho','9b6b4a'), ('Hiukset','46342b'), ('Vaaleat hiukset','cfae70'), ('Farkku','435a80'), ('Harmaa villa','85868c'), ('Pellava','e4d8c1'), ('Kumi','2b2c31'), ('Köysi','8f7d63'), ('Marja','d5321f')):
    surface(nimi,sävy,.52)
surface('Teräs','c3cad0',.28,.7)
surface('Messinki','d9a94a',.32,.65)
surface('Ohjaamolasi','31434f',.14,.3)
surface('Lampun valo','ffdca2',.3,glow=7.)
surface('Valonauha','ffc27a',.3,glow=4.5)
surface('Valkoinen valo','fff0cf',.3,glow=6.)
surface('Punainen valo','ff4433',.32,glow=6.)
surface('Vihreä valo','43f08a',.32,glow=5.)
surface('Valopallo','fff9e3',.35)
kellon_mukaan('Valopallo','fff2cf',3.8,(.26,.015,.23,.74,1.))
surface('Sillan reuna','d9dcde',.43)
kellon_mukaan('Sillan reuna','7ce0ff',1.15,(.14,0.,.11,.68,1.))
city_bond(pinta('Kirkkotiili','ab503c','82392d',.86))
city_bond(pinta('Tiili puna','b45a43','8c4030',.86))
city_bond(pinta('Tiili tumma','98503f','733a2e',.86))
city_bond(pinta('Tiili kelta','d6b27c','b69058',.86))

ruudut = []
for i,(pohja,varjo,sävy,teho) in enumerate((
        ('46606f','2b3f4c','8c6446',.02), ('566a77','323f4a','c78747',.05), ('3e5663','27353f','ffc065',.6),
        ('4a4e57','25272d','ffbe73',1.5), ('57504f','2c2a2f','f3a052',1.2), ('62605f','2f2f35','ffd292',1.9))):
    ruudut.append('Ikkuna %d'%i)
    surface(ruudut[-1],pohja,.2,.18,(varjo,(5.,5.,2.),.001))
    kellon_mukaan(ruudut[-1],sävy,teho,(.4,.02,.22,.95,1.05))
surface('Kirkkolasi','5a5560',.2,.2,('35333d',(6.,6.,3.),.001))
kellon_mukaan('Kirkkolasi','ffb45e',1.7,(.4,.02,.25,.95,1.))
surface('Näkötasanne','55717f',.14,.3,('38505c',(5.,5.,2.),.001))
kellon_mukaan('Näkötasanne','ffd08a',2.4,(.4,.02,.25,.95,1.))

for suku,sävyt in (
        ('Koivu',('8a701f','b9932a','ddb32c','f2ca39','f9da55','fce67f','fff2ae')),
        ('Vaahtera',('7d3716','a94f1a','cb6c22','e0892e','eda445','f3bd63','f8d58d')),
        ('Pihlaja',('6a1d18','8f2821','b03826','c94c2e','da693b','e68d53','f0b077')),
        ('Lehmus',('4c5426','6c7230','8f8d3a','aea243','c9b653','dcc972','ecdc99')),
        ('Mänty',('1c3324','284634','385b39','4b7142','638a50','80a163','9db87c')),
        ('Kuusi',('142a1f','1c3829','28492f','355c3a','476f46','5c8557','769b6b')),
        ('Kaisla',('6e6a34','8d8440','aa9a4a','c4ae5a','d8c376','e6d596','f0e4b6'))):
    for i,sävy in enumerate(sävyt):
        foliage('%s %d'%(suku,i),sävy,(sävyt[max(0,i-1)],(9.,9.,9.),.02))


def ruutu(rng, lämmin=False):
    return ruudut[rng.choice((0,1,2,3,3,4,5) if lämmin else (0,0,0,1,1,2,2,3,4,5))]


def attribuutti(g, nimi):
    return g.node('Attribute',attribute_name=nimi).outputs['Fac']


def väli(g, v, a, b):
    return g.node('MapRange',v,a,b,0.,1.).outputs[0]


def maanpinta():
    """Streets with pavements, paths, lawns, yards and the forest floor in one material. The mesh says what lies where."""
    g = bd._Graph(surface('Maa','bfb19d',.86))
    piha = g.blend(väli(g,g.noise(1.3,4.),.35,.65),color('b3a692'),color('cbbea9'))
    nurmi = g.blend(väli(g,g.noise(.9,4.),.36,.64),color('6d7c36'),color('91a04a'))
    nurmi = g.blend(g.math('MULTIPLY',väli(g,g.noise(9.,2.),.56,.66),.8),nurmi,color('dcae3c'))
    metsä = g.blend(väli(g,g.noise(.8,4.),.36,.64),color('6b6a34'),color('a98138'))
    metsä = g.blend(g.math('MULTIPLY',väli(g,g.noise(6.,3.),.5,.66),.8),metsä,color('d2a13c'))
    ulos = g.blend(attribuutti(g,'Nurmi'),piha,nurmi)
    ulos = g.blend(attribuutti(g,'Metsä'),ulos,metsä)
    ulos = g.blend(väli(g,attribuutti(g,'Polku'),-.02,.02),ulos,g.blend(väli(g,g.noise(3.,3.),.3,.7),color('c4ae8b'),color('dbc9a8')))
    tie = attribuutti(g,'Tie')
    ulos = g.blend(väli(g,tie,-.31,-.29),ulos,g.blend(väli(g,g.noise(4.,3.),.3,.7),color('bfb3a2'),color('d3c8b7')))
    ulos = g.blend(väli(g,tie,-.012,.012),ulos,g.blend(väli(g,g.noise(1.4,4.),.3,.7),color('7f7b77'),color('918d88')))
    ulos = g.blend(attribuutti(g,'Ranta'),ulos,g.blend(väli(g,g.noise(3.2,4.),.4,.6),color('6f665e'),color('a3978a')))
    g.set(g.bs.inputs['Base Color'],ulos)


def kallio(nimi, kivi, halkeama, sammal, lehdet):
    """Granite with cracks, moss and fallen leaves. The mesh says where it is green (Vihreä) and where the lake keeps it wet (Märkä)."""
    g = bd._Graph(surface(nimi,kivi,.86))
    k = g.blend(väli(g,g.noise(1.1,5.,(1.,1.,2.4)),.36,.64),color(halkeama),color(kivi))
    k = g.blend(väli(g,g.noise(3.4,3.),.56,.7),k,color('d5c9bb'))
    k = g.blend(g.math('MULTIPLY',väli(g,g.noise(.8,5.,(1.,1.,.4)),.6,.72),.5),k,color('8f9470'))
    m = g.blend(väli(g,g.noise(.9,4.),.4,.6),color(sammal),color('8a8a44'))
    m = g.blend(väli(g,g.noise(4.6,3.),.44,.6),m,color(lehdet))
    osuus = väli(g,g.math('ADD',attribuutti(g,'Vihreä'),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.3,4.),.5),.9)),.42,.58)
    ulos = g.blend(osuus,k,m)
    ulos = g.blend(g.math('MULTIPLY',attribuutti(g,'Märkä'),.82),ulos,color('463f3b'))
    g.set(g.bs.inputs['Base Color'],ulos)
    kohou = g.node('Bump',.42,.05)
    g.set(kohou.inputs['Height'],g.noise(2.1,6.,(1.,1.,2.)))
    g.set(g.bs.inputs['Normal'],kohou.outputs[0])


maanpinta()
kallio('Luoto','bcaea4','83766e','6d7a38','d3a23a')
kallio('Lähiranta','b9aba0','82756c','71803a','d8a63a')

# --- Plan ------------------------------------------------------------------------------------


def kaava(e, s):
    """A point of the town plan: e metres along the shore streets, s metres away from the lake."""
    a = radians(RUUTU)
    return ALKU[0]+e*cos(a)-s*sin(a), ALKU[1]+e*sin(a)+s*cos(a)


def kaavaan(x, d):
    a = radians(RUUTU)
    x, d = x-ALKU[0], d-ALKU[1]
    return x*cos(a)+d*sin(a), d*cos(a)-x*sin(a)


def käyrä(points, n=8, suljettu=False):
    """A smooth line through (x, d) points."""
    p, out = list(points), []
    m = len(p)
    for i in range(m if suljettu else m-1):
        a, b, c, e = (p[(i+k)%m] if suljettu else p[min(m-1,max(0,i+k))] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out if suljettu else out+[tuple(p[-1])]


def pehmeä(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def etäisyys(line, X, D, suljettu=True):
    """Signed distance of points from an outline, positive inside. Works on arrays."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    best, inside = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(line,line[1:]+(line[:1] if suljettu else [])):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/max(1e-9,u*u+v*v),0.,1.)
        np.minimum(best,np.hypot(X-a-t*u,D-b-t*v),out=best)
        if suljettu and b != q:
            inside ^= ((b > D) != (q > D)) & (X < a+(D-b)*u/v)
    return np.where(inside,best,-best) if suljettu else best


luonnonranta = käyrä([(-37.,3.),(-31.,5.2),(-25.,6.9),(-20.,7.5),(-15.6,7.),(-12.4,7.5),(-9.4,6.6),(-7.4,4.4),(-5.6,2.7),(-3.6,2.3),(-1.4,1.9),(.2,1.6)],8)
laituri = [(.2,1.6),(1.5,-1.9),(2.9,-4.9),(14.6,-6.9),(16.4,-10.2),(36.,-14.6)]       # the quays, water on their right-hand side
maaraja = luonnonranta+laituri[1:]+[(36.,48.),(-37.,48.)]
satama = laituri+[(36.,-1.4),(.2,3.)]                                                  # the paved harbour
SILTA = (-5.3,3.7), (-.6,-1.2)                                                         # the bridge head and the way it leaves the shore


harja_e = (-17.,-13.,-10.,-7.5,-5.,-2.6,-.5,2.,5.,8.,11.,15.,20.,26.,34.)
harja_t = (.482,.479,.474,.465,.4485,.4375,.4355,.437,.4415,.4475,.454,.4595,.463,.466,.468)
HARJA_S = 27.
PORRAS = -4.26, 21.9, 29.8                    # the granite stair: x, and d at its foot and at its top


def harju(x, d):
    """Height of the ridge over the falling ground of the town."""
    e, s = kaavaan(np.asarray(x,float),np.asarray(d,float))
    a = radians(RUUTU)
    xs, ds = ALKU[0]+e*cos(a)-HARJA_S*sin(a), ALKU[1]+e*sin(a)+HARJA_S*cos(a)
    maa_ = np.interp(ds,_syv,_maa)
    k = (ds-lens.d)*lens.c-(maa_-lens.z)*lens.s
    top = .5-((ds-lens.d)*lens.s+(maa_-lens.z)*lens.c)*focus/k/lens.rise
    korkeus = np.maximum(0.,(top-np.interp(e,harja_e,harja_t))*lens.rise*k/focus/lens.c)
    t = np.clip((s-18.4)/(HARJA_S-.6-18.4),0.,1.)
    suora = np.exp(-((np.asarray(x,float)-PORRAS[0])/1.7)**4)                # an even slope below the stair
    profiili = np.where(s < HARJA_S,suora*t+(1.-suora)*pehmeä(t),1.-pehmeä((s-HARJA_S-1.6)/7.5))
    return korkeus*profiili*(1.+.05*bd._fractal(.3*np.asarray(x,float)+3.,.3*np.asarray(d,float),21,3))


_syv = np.linspace(-80.,80.,1601)
_maa = np.array([katu_(float(d)) for d in _syv])
mäet = [(-13.6,17.,6.2,5.,.95),(17.4,25.,5.6,4.6,.9),(-26.,20.,8.,7.,1.)]                # the university hill, the hill of Taulumäki and a wood in the west


def maa(x, d, porras=True):
    """Height of the ground. Works on arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    h = np.interp(d,_syv,_maa)+harju(x,d)
    for a,b,r,q,k in mäet:
        h = h+k*np.exp(-((x-a)/r)**2-((d-b)/q)**2)
    if porras:                                # the ground makes room for the stair
        x0, d0, d1 = PORRAS
        z0, z1 = (float(maa(x0,q,False)) for q in (d0,d1))
        h = np.where((np.abs(x-x0) < 1.02) & (d > d0+.2) & (d < d1+1.),np.minimum(h,z0+(z1-z0)*np.clip((d-d0)/(d1-d0),0.,1.)-.24),h)
    return h


def ranta(x, d):
    """The ground, falling to the bed of the lake along the natural shore."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    inn = etäisyys(maaraja,x,d)
    h = maa(x,d)
    return np.where(x < 1.,-1.05+(h+1.05)*pehmeä((inn+.35)/1.25),h)


def kohta(x, d):
    return float(ranta(x,d))


varattu = []                                 # footprints: x, d and a radius


def varaa(x, d, r):
    varattu.append((x,d,r))


def vapaa(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in varattu)


# --- Building blocks -------------------------------------------------------------------------

def paikallinen(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def näkyy(f, n=(0.,-1.,0.), at=(0.,0.,0.), vara=9.):
    """Whether a surface with this local normal can face the camera on one of the tabs."""
    x, d, z = paikallinen(f.p(*at))
    a, b, c = paikallinen(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > -vara


def suurenna(f, k):
    """Draw everything in this frame k times as large."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def taulu(f, x, d, z, w, h, mat):
    """An upright panel that faces -d, centred at z."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def taso(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def sorvi(f, levels, mat, n=8, x=0., d=0., vaihe=None, kansi=True):
    """Stack regular polygons given as (height, radius)."""
    vaihe = pi/n if vaihe is None else vaihe
    ring = [(cos(vaihe+2*pi*i/n),sin(vaihe+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if kansi else []),mat)


def levy(f, points, paksu, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in points]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*paksu
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def harjakatto(f, b, e, r, d0, d1, mat, ulos=.08, paksu=.05):
    """Gable roof over a house of width b, its ridge running inland from d0 to d1."""
    k = 1.+2*ulos/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0.,d1,e+r),(0.,d0,e+r)]
        levy(f,p if s > 0 else p[::-1],paksu,mat)


def aumakatto(f, b, l, e, r, mat, ulos=.1):
    """A hipped roof on a house b wide and l deep."""
    b, l = b+2*ulos, l+2*ulos
    h = max(.03,.5*b-.9*.5*l) if b > l else .03
    v = max(.03,.5*l-.9*.5*b) if l >= b else .03
    a = [(-.5*b,-.5*l,e),(.5*b,-.5*l,e),(.5*b,.5*l,e),(-.5*b,.5*l,e)]
    q = [(-h,-v,e+r),(h,-v,e+r),(h,v,e+r),(-h,v,e+r)]
    f.shape(a+q,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)


def sivut(f, b, l):
    """The four fronts of a b by l house as (frame, length, seen). Each faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,b),(90.,b*.5,0.,l),(180.,0.,l*.5,b),(-90.,-b*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, näkyy(g)


def ikkuna(f, x, z, w, h, rng, karmi='Valkoinen', fin=2, lasi=None, lämmin=False, d=0., rivit=3):
    """Two casements in a raised frame, centred at z. No bar stands at a quarter, a half or three quarters of a pane."""
    y = d-.034
    if fin:
        f.box(x,d-.015,z,w+.08,.03,h+.08,karmi)
    else:
        y = d-.024
        taulu(f,x,d-.012,z,w+.08,h+.08,karmi)
    lasi = lasi or ruutu(rng,lämmin)
    for s in (-1,1):
        taulu(f,x+s*(w*.25+.007),y,z,w*.5-.014,h,lasi)
    if fin > 1:
        for k in ((-.155,.165) if rivit == 3 else (.07,)):
            taulu(f,x,y-.008,z+k*h,w,.017,karmi)
        f.box(x,d-.032,z+.5*h+.056,w+.14,.075,.032,karmi)
        f.box(x,d-.03,z-.5*h-.052,w+.12,.07,.024,karmi)


def piippu(f, x, d, z, h, mat='Tiili tumma', k=1.):
    f.box(x,d,z+h*.5,.21*k,.21*k,h,mat)
    f.box(x,d,z+h+.02,.27*k,.27*k,.045,mat)
    f.box(x,d,z+h+.07,.1*k,.1*k,.07,'Tervapuu')


# --- Ground --------------------------------------------------------------------------------------

def matto(name, X, D, Z, mat, pidä=None, **kentät):
    """A sheet over a grid of points. pidä says which points matter, kentät are values for the shader."""
    n, m = X.shape
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    quads = np.stack((a,a+m,a+m+1,a+1),1)
    if pidä is not None:
        quads = quads[pidä.ravel()[quads].any(1)]
    used, back = np.unique(quads,return_inverse=True)
    points = np.stack((X.ravel(),D.ravel(),Z.ravel()),1)[used]
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(quads.shape).tolist(),mat,True)
    for label,values in kentät.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.broadcast_to(values,X.shape).ravel()[used].astype(np.float32))
    return ob, used


def alue(name, loop, mat, z=0.):
    """One piece of level ground inside an outline."""
    if sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1])) < 0.:
        loop = loop[::-1]
    return mesh(name,[xyz(x,d,z) for x,d in loop],[tuple(range(len(loop)))],mat)


# Streets as lines on the town plan with half their width.
kadut = [([(0.,-.2),(0.,8.),(-1.32,18.5)],.5),([(-14.,7.1),(4.2,7.1)],.42),([(4.4,9.6),(34.,9.6)],.42),([(-5.,11.8),(34.,11.8)],.4),([(-5.,15.7),(34.,15.7)],.4),([(4.45,8.6),(4.45,18.)],.36),([(9.6,9.6),(9.6,18.)],.36),([(14.9,.4),(14.9,18.)],.4),
         ([(20.6,.6),(20.6,18.)],.4),([(26.6,.6),(26.6,18.)],.4),([(14.9,5.1),(34.,5.1)],.36),([(-14.,1.6),(0.,1.6)],.36)]
polut = [([(-30.,5.),(-22.,5.6),(-14.,5.4),(-9.,3.4),(-5.6,.75),(0.,.5),(5.4,.2)],.17),([(4.7,.8),(9.4,4.),(14.4,7.9)],.15),([(4.7,7.8),(8.4,3.4),(14.4,.9)],.15),([(4.7,4.4),(14.4,3.9)],.15)]


def maanpinnat():
    """The sheet of ground with streets, park and forest floor, and the paved harbour beside it."""
    xs = np.linspace(-37.,36.,250)
    # The back of the paved harbour runs down to -1.4 in the east. Carry
    # the terrain under that edge, including the gap behind the storehouses.
    ds = np.concatenate((.9+np.arange(-10,0)*.27,np.arange(.9,24.,.27),np.arange(24.,46.1,.5)))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    E, T = kaavaan(X,D)
    inn, kovaa = etäisyys(maaraja,X,D), etäisyys(satama,X,D)
    H = ranta(X,D)
    H = H-.3*pehmeä(kovaa/.3)*(X > .25)
    def viivat(lines):
        best = np.full(X.shape,-9.)
        for points,w in lines:
            p = [kaava(*q) for q in points]
            best = np.maximum(best,w-etäisyys(p,X,D,False))
        return best
    puisto = pehmeä((E-4.55)/.3)*pehmeä((14.5-E)/.3)*pehmeä((8.9-T)/.3)
    nurmi = np.maximum(puisto,pehmeä((1.15-T)/.3)*(E < 4.6))
    nurmi = np.maximum(nurmi,.9*(bd._fractal(.35*X,.4*D,8,3) > .12)*(T > 2.))
    metsä = np.maximum(pehmeä((T-17.7)/.9),pehmeä((-7.6-E)/1.4)*pehmeä((T-4.4)/1.2))
    matto('Castle hill',X,D,H,'Maa',(inn > -.9) & (kovaa < .7),Tie=np.where(T > 18.6,-3.,viivat(kadut)),Polku=viivat(polut),Nurmi=np.clip(nurmi,0.,1.),Metsä=np.clip(metsä,0.,1.),
          Ranta=np.where(X < .6,1.-pehmeä((inn-.18)/.3),0.))
    alue('Open forum',satama,'Kiveys')


# --- Trees ---------------------------------------------------------------------------------------

def lehvä(g, c, r, s, suku, rng, lehdet=30, koko=(.3,.52), litteä=1.1):
    """One loose clump of leaves: darker ones close to the twig, bright ones around them."""
    for j in range(lehdet):
        sisällä = j%3 == 0
        b, v = 2.4*j+rng.uniform(-.4,.4), rng.uniform(-1.,.95)*(.6 if sisällä else 1.)
        q = r*sqrt(1.-.75*v*v)*(rng.uniform(.05,.5) if sisällä else rng.uniform(.6,1.15))
        p = c[0]+q*cos(b), c[1]+q*sin(b), c[2]+r*(litteä*v-.45*(v < 0.)*rng.random())
        e, k = r*rng.uniform(*koko)*(1.5 if sisällä else 1.), b+rng.uniform(-.9,.9)
        sävy = '%s %d'%(suku,max(0,min(6,s-(1 if sisällä else 0)+round(1.3*v+rng.uniform(-.7,.7)))))
        u, w = (cos(k)*e,sin(k)*e), (-sin(k)*.42*e,cos(k)*.42*e)
        g.face([p,(p[0]+.5*u[0]-w[0],p[1]+.5*u[1]-w[1],p[2]+.04*e),(p[0]+u[0],p[1]+u[1],p[2]-.5*e),(p[0]+.5*u[0]+w[0],p[1]+.5*u[1]+w[1],p[2]-.02*e)],sävy)


def koivu(x, d, h, rng, suku='Koivu', z=None, nimi='Crown clusters • rannan koivut', määrä=22, lehdet=26, koko=(.3,.52)):
    """A birch: a white stem that forks, thin rising limbs and loose curtains of small leaves."""
    z = kohta(x,d) if z is None else z
    f = Frame('Rungot',x,d,z)
    kuori = 'Tuohi' if suku == 'Koivu' else 'Runko'
    a0, nojaa = rng.uniform(0.,6.28), rng.uniform(.01,.045)*h
    def runko(t):
        return nojaa*sin(3.*t)*cos(a0), nojaa*sin(3.*t)*sin(a0), h*t
    for i in range(4):
        p, q = runko(.22*i), runko(.22*(i+1))
        f.tube((p[0],p[1],p[2]-(.06 if i == 0 else 0.)),q,.021*h**.9*(1.-.2*i),kuori,.021*h**.9*(.8-.2*i),6)
    g = f.child(name=nimi)
    alku = len(g.parts.faces)
    for i in range(määrä):
        t = (i+.5)/määrä
        a = a0+2.39996*i+rng.uniform(-.25,.25)
        w = h*.235*sin(pi*(.14+.8*t))**.8*(1.1-.35*t)*rng.uniform(.6,1.1)
        X, Y, _ = runko(.28+.6*t)
        c = X+w*cos(a), Y+w*sin(a), h*(.3+.64*t)
        if i%2 == 0:
            f.tube(runko(.2+.62*t),c,.0062*h,kuori,.0025*h,3)
        r = h*rng.uniform(.09,.125)
        s = max(1,min(5,round(2.7+2.2*(t-.4)+rng.uniform(-.8,.8))))
        lehvä(g,c,r,s,suku,rng,lehdet,koko)
    g.finish_crown(alku)


def lehtipuu(x, d, h, r, rng, suku='Lehmus', määrä=9, nimi='Crown clusters • kaupunki', z=None, tiheä=False, jalka=.3):
    """A town tree: a short trunk, a few limbs and a rounded crown, paler towards the top."""
    z = kohta(x,d) if z is None else z
    f = Frame('Rungot',x,d,z)
    kuori = 'Tuohi' if suku == 'Koivu' else 'Runko'
    f.tube((0.,0.,-.06),(0.,0.,(jalka+.2)*h),.028*h**.8,kuori,.018*h**.8,n=6)
    for a in (.4,2.5,4.6):
        f.tube((0.,0.,(jalka+.05)*h),(.42*r*cos(a),.42*r*sin(a),(jalka+.36)*h),.014*h**.8,kuori,.006,n=4)
    g = f.child(name=nimi)
    alku = len(g.parts.faces)
    for i in range(määrä):
        c = 1.-2.*(i+.5)/määrä
        a, q = 2.39996*i+rng.uniform(-.3,.3), .62*r*sqrt(max(0.,1.-.8*c*c))*rng.uniform(.85,1.12)
        k = r*rng.uniform(.46,.58)
        lehvä(g,(q*cos(a),q*sin(a),h*(jalka+.36+.27*c+rng.uniform(-.02,.02))),k,max(1,min(5,round(3.+1.3*c+rng.uniform(-.6,.6)))),suku,rng,64 if tiheä else 38,(.24,.42) if tiheä else (.32,.54),.17*h/k)
    g.finish_crown(alku)


def mänty(rungot, latvat, x, d, z, h, sävy, rng, pilviä=7, oksia=5, lähellä=False):
    """A pine: a bare reddish trunk and a few flat clouds of needles."""
    kallellaan = rng.uniform(-.05,.07)*h
    rungot.tube((x,d,z-.06),(x+.6*kallellaan,d,z+.55*h),.03*h,'Männynrunko',.022*h,n=5)
    rungot.tube((x+.6*kallellaan,d,z+.55*h),(x+kallellaan,d,z+.9*h),.022*h,'Männynrunko',.008*h,n=4)
    first, a0 = len(latvat.parts.faces), rng.uniform(0.,6.)
    for i in range(pilviä):
        q = i/(pilviä-1.)
        a, ulos = a0+2.4*i, .25*h*(1.-.85*q)*rng.uniform(.8,1.2)
        cx, cd, cz = x+kallellaan*(.6+.4*q)+ulos*cos(a), d+ulos*sin(a), z+h*(.52+.44*q)
        s = h*(.185-.06*q)*rng.uniform(.88,1.15)*(1.+.045*(7-pilviä))
        t = max(0,min(5,sävy+round(1.6*q-.9+rng.uniform(-.4,.4))))
        if lähellä:
            rungot.tube((x+kallellaan*(.5+.4*q),d,z+h*(.46+.42*q)),(cx,cd,cz-.2*s),.009*h,'Männynrunko',.004*h,n=4)
            latvat.spray(cx,cd,cz,1.15*s,1.15*s,.52*s,'Mänty %d'%t,rng,6,close=True)
            continue
        latvat.lump(cx,cd,cz,s,s,.62*s,'Mänty %d'%t,rng,6,3)
        for j in range(oksia):
            b = a+2*pi/oksia*j+rng.uniform(-.3,.3)
            e = s*rng.uniform(.34,.5)
            p = (cx+.92*s*cos(b),cd+.92*s*sin(b),cz+rng.uniform(-.15,.4)*s)
            latvat.face([(p[0]-e*sin(b),p[1]+e*cos(b),p[2]-.1*e),(p[0]+e*sin(b),p[1]-e*cos(b),p[2]-.1*e),(p[0]+.9*e*cos(b),p[1]+.9*e*sin(b),p[2]+.5*e)],'Mänty %d'%min(6,t+1))
    latvat.parts.crown_faces.append((first,len(latvat.parts.faces),xyz(x,d,z)))


def kuusi(rungot, latvat, x, d, z, h, sävy, rng, kerroksia=6, n=7):
    """A spruce: skirts of boughs, one over the other, darker below."""
    rungot.tube((x,d,z-.06),(x,d,z+.3*h),.022*h,'Runko',.016*h,n=4)
    first = len(latvat.parts.faces)
    for j in range(kerroksia):
        q = j/kerroksia
        z0, r = z+h*(.1+.8*q), h*.2*(1.-q)**.85*rng.uniform(.9,1.1)+.012*h
        a0 = rng.uniform(0.,6.)
        kärki = (x,d,z0+h*(.36-.1*q))
        for i in range(n):
            a, b = a0+2*pi*(i-.56)/n, a0+2*pi*(i+.56)/n
            s = '%s %d'%('Kuusi',max(0,min(6,sävy+rng.choice((-1,0,0,1))+(j > 3))))
            k = rng.uniform(.86,1.14)
            latvat.face([(x+.55*r*cos(a),d+.55*r*sin(a),z0+.1*h),(x+k*r*cos(.5*(a+b)),d+k*r*sin(.5*(a+b)),z0-.02*h),(x+.55*r*cos(b),d+.55*r*sin(b),z0+.1*h),kärki],s)
    latvat.parts.crown_faces.append((first,len(latvat.parts.faces),xyz(x,d,z)))


def pieni_lehtipuu(rungot, latvat, x, d, z, h, sävy, rng, suku='Koivu', oksia=24):
    """A light, open crown for the woods: two shaded cores under loose sprays of leaves."""
    first = len(latvat.parts.faces)
    rungot.tube((x,d,z-.05),(x+.03*h,d,z+.6*h),.028*h,'Tuohi' if suku == 'Koivu' else 'Runko',.012*h,4)
    for a,c,q in ((0.,.53,.22),(.04,.75,.15)):
        latvat.lump(x+a*h,d,z+c*h,q*h,q*h,.2*h,'%s %d'%(suku,max(0,sävy-1)),rng,6,3)
    for i in range(oksia):
        a, v = i*2.4+rng.random(), rng.uniform(-.9,1.)
        q = .3*h*(1-v*v)**.5*rng.uniform(.55,1.1)
        p = (x+q*cos(a),d+q*sin(a),z+h*(.62+.36*v))
        e = rng.uniform(.055,.105)*h
        t = '%s %d'%(suku,max(0,min(6,sävy+round(1.2*v+rng.uniform(-.6,.6)))))
        latvat.face([(p[0]-e,p[1],p[2]-.5*e),(p[0]+.3*e,p[1]-e,p[2]-.2*e),(p[0]+e,p[1],p[2]+.5*e),(p[0]-.2*e,p[1]+.6*e,p[2]+e)],t)
    latvat.parts.crown_faces.append((first,len(latvat.parts.faces),xyz(x,d,z)))


# --- Harju -----------------------------------------------------------------------------------------

TORNI = -1.55, 28.                           # the water tower on the town plan


def portaat(rng):
    """Neron portaat: a broad granite stair straight up the ridge, with landings, lamps and a terrace at the top."""
    x0, d0, d1 = PORRAS
    z0, z1 = float(maa(x0,d0,False))+.03, float(maa(x0,d1,False))+.1
    f = Frame('Neron portaat',x0,d0,0.)
    m, tasot, n, b = d1-d0, 3, 33, 1.56
    askel, nousu = (m-(tasot-1)*.55)/n, (z1-z0)/n
    y, z = 0., z0
    for i in range(n):
        syvä = askel+(.55 if i and i%(n//tasot) == 0 and i < n-1 else 0.)
        z += nousu
        f.box(0.,y+.5*syvä+.02,z-.35,b,syvä+.04,.7,'Graniitti punertava' if i%2 else 'Graniitti')
        if syvä > askel:
            for s in (-1,1):                 # lamps on the landings
                valaisin(*paikallinen(f.p(s*(.5*b+.2),y+.3,0.))[:2],.95,9.,z)
        y += syvä
    for s in (-1,1):                         # the cheek walls follow the steps
        k = 11
        for i in range(k):
            t0, t1 = i/k, (i+1)/k
            u, v = z0+(z1-z0)*t0, z0+(z1-z0)*t1
            f.shape([(s*.5*b+a*.09,m*t,w+o) for t,w in ((t0,u),(t1,v)) for a in (-1,1) for o in (-.6,.2)],[(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,1,3,2),(4,6,7,5)],'Graniitti')
    f.box(0.,m+.55,z1-.3,3.4,1.1,.64,'Graniitti')      # the terrace
    for u in np.linspace(-1.65,1.65,13).tolist():
        if abs(u) > .82:
            f.tube((u,m+.06,z1),(u,m+.06,z1+.26),.025,'Kivi vaalea',n=5)
    for s in (-1,1):
        f.box(s*1.25,m+.06,z1+.28,.9,.09,.05,'Kivi vaalea')
        valaisin(*paikallinen(f.p(s*1.55,m+.3,0.))[:2],1.,10.,z1+.02)
        valaisin(*paikallinen(f.p(s*(.5*b+.3),-.35,0.))[:2],1.15,14.,z0-.02)


def vesilinna(rng):
    """The water tower: a slim pale shaft that widens into a round gallery, with the low museum at its foot."""
    x, d = kaava(*TORNI)
    z = float(maa(x,d))-.05
    f = Frame('Vesilinna',x,d,z,RUUTU)
    k = 1.
    sorvi(f,[(-.4,.5),(.2,.5),(.24,.43),(2.72,.37),(2.8,.38)],'Torni',28,kansi=False)
    sorvi(f,[(2.78,.37),(2.9,.46),(3.06,.76),(3.12,.78)],'Torni',28,kansi=False)
    sorvi(f,[(3.12,.73),(3.44,.73)],'Näkötasanne',28,kansi=False)
    for i in range(28):
        a = 2*pi*i/28
        if sin(a) < .45:
            f.tube((.738*cos(a),.738*sin(a),3.12),(.738*cos(a),.738*sin(a),3.44),.014,'Valkoinen',n=3)
    sorvi(f,[(3.44,.82),(3.52,.84),(3.56,.82)],'Torni',28)
    for i in range(20):                       # the railing of the lookout
        a, b = 2*pi*i/20, 2*pi*(i+1)/20
        f.tube((.74*cos(a),.74*sin(a),3.56),(.74*cos(a),.74*sin(a),3.73),.01,'Rauta',n=3)
        f.tube((.74*cos(a),.74*sin(a),3.73),(.74*cos(b),.74*sin(b),3.73),.013,'Rauta',n=3)
    sorvi(f,[(3.56,.32),(3.84,.32),(3.88,.36),(3.92,.34)],'Torni',18)
    f.tube((0.,0.,3.9),(0.,0.,4.3),.018,'Valkoinen',.008,5)
    for i in range(7):                        # the narrow windows of the stairwell
        taulu(f,.02,-.434+.0076*i,.6+.31*i,.1,.2,ruudut[(3,0,4,1,3,2,5)[i]])
    f.light('Vesilinna',(0.,-1.7,.5),30.,.3,'ffdcae',(0.,0.,2.6))
    f.light('Vesilinna',(-1.4,-.9,2.8),9.,.2,'ffd9a4',(0.,0.,3.2))
    m = f.child(1.15,.35,0.)                  # museum and restaurant
    m.box(0.,0.,.28,2.1,1.3,.72,'Torni')
    m.box(0.,0.,.68,2.24,1.44,.08,'Kirkon katto')
    for i in range(5):
        ikkuna(m.child(0.,-.65,0.),-.8+.4*i,.33,.2,.3,rng,'Valkoinen',0,lämmin=True)
    varaa(x,d,1.05)
    varaa(*paikallinen(m.p(0.,0.,0.))[:2],1.25)


def metsä(rng):
    """The wood on the ridge: golden birches, red rowans, dark pines and spruces."""
    rungot, havut, lehdet = Frame('Rungot harjulla'), Frame('Pine foliage • Harju'), Frame('Crown clusters • Harju')
    määrä = [0,0,0]
    for _ in range(9000):
        x, d = rng.uniform(-27.,27.), rng.uniform(17.5,37.)
        e, s = kaavaan(x,d)
        yli = bool(-17.5 < e < 27.)
        länsi = e < -7.6 and s > 5.
        if not (yli and s > 18.5 or länsi):
            continue
        if abs(x-PORRAS[0]) < (1.12 if d > PORRAS[1]-.4 else 1.5) and d < PORRAS[2]+1.4 or not vapaa(x,d,.24):
            continue
        z = kohta(x,d)
        u, top = lens.see(x,d,z)
        if abs(u) > 24.6 or s > 31. and rng.random() < .55:
            continue
        h = rng.uniform(.82,1.22)
        if s < 20. or abs(x-PORRAS[0]) < 2.2:
            h *= .74
        valo = rng.uniform(-.8,.8)+1.2*float(maa(x+.4,d)-maa(x-.4,d))
        laji = float(bd._noise(np.float64(.34*x+8.),np.float64(.4*d+2.),5))+rng.uniform(-.22,.22)
        if laji > .08:
            pieni_lehtipuu(rungot,lehdet,x,d,z-.02,.9*h,max(1,min(5,round(2.2+valo))),rng,'Koivu',32)
            määrä[0] += 1
        elif laji > -.02:
            pieni_lehtipuu(rungot,lehdet,x,d,z-.02,.74*h,max(1,min(5,round(2.3+valo))),rng,rng.choice(('Pihlaja','Vaahtera','Vaahtera')),30)
            määrä[1] += 1
        elif laji > -.2:
            mänty(rungot,havut,x,d,z-.02,1.08*h,max(0,min(4,round(2.2+valo))),rng,5,4)
            määrä[2] += 1
        else:
            kuusi(rungot,havut,x,d,z-.02,1.18*h,max(0,min(4,round(2.+valo))),rng)
            määrä[2] += 1
        varaa(x,d,.2*h+.05)
    print('Harjun puut',määrä)


# --- The church --------------------------------------------------------------------------------------

KIRKKO = 6.3, 5.3


def suippo(f, x, z, w, h, mat, d=0., n=5):
    """A pointed arch as a flat panel, w wide and h high above its sill."""
    r = 1.05*w
    loppu = acos(1.-.5*w/r)
    z0 = z+h-r*sin(loppu)
    kaari = [(.5*w-r+r*cos(loppu*i/n),z0+r*sin(loppu*i/n)) for i in range(n+1)]
    f.face([(x+.5*w,d,z)]+[(x+u,d,v) for u,v in kaari]+[(x-u,d,v) for u,v in kaari[-2::-1]]+[(x-.5*w,d,z)],mat)


def suippoikkuna(f, x, z, w, h, d=0.):
    """A tall window: pale stone round two lancets and a small round light."""
    suippo(f,x,z,w,h,'Kivi vaalea',d-.014)
    for s in (-1,1):
        suippo(f,x+s*.235*w,z+.06*h,.36*w,.68*h,'Kirkkolasi',d-.028,3)
    f.face([(x+.14*w*cos(2*pi*i/10),d-.028,z+.8*h+.14*w*sin(2*pi*i/10)) for i in range(10)],'Kirkkolasi')


def kirkko(rng):
    """The town church of 1880: red brick with pale trim, a tall grey-green spire at the south-western end and a polygonal choir."""
    x, d = kaava(*KIRKKO)
    z = float(maa(x,d))
    f = Frame('Kaupunginkirkko',x,d,z,RUUTU)
    t, kivi, katto = 'Kirkkotiili', 'Kivi vaalea', 'Kirkon katto'
    # The tower.
    w, h = 1.5, 4.5
    f.box(0.,0.,.1,w+.16,w+.16,.5,'Graniitti')
    f.box(0.,0.,.5*h+.1,w,w,h-.2,t)
    for z1 in (1.75,3.05,h-.02):
        f.box(0.,0.,z1,w+.09,w+.09,.09,kivi)
    for s in (-1,1):                          # stepped buttresses at the corners
        for q in (-1,1):
            f.box(s*(.5*w+.02),q*(.5*w+.02),1.55,.3,.3,3.1,t)
            f.box(s*(.5*w+.02),q*(.5*w+.02),3.13,.34,.34,.07,kivi)
            f.box(s*(.5*w-.04),q*(.5*w-.04),3.95,.24,.24,1.7,t)
            sorvi(f,[(h+.3,.15),(h+.36,.17),(h+1.05,.012)],katto,4,s*(.5*w-.04),q*(.5*w-.04),pi/4)
            f.lump(s*(.5*w-.04),q*(.5*w-.04),h+1.08,.03,.03,.03,'Messinki',n=6)
    for i,(g,n,sees) in enumerate(sivut(f,w,w)):
        if not sees or i == 2:
            continue
        for u in (-.26,.26):                  # the belfry
            suippo(g,u,3.2,.36,1.02,kivi,-.014)
            suippo(g,u,3.25,.26,.9,'Musta',-.03)
            for q in range(5):
                g.box(u,-.036,3.36+.14*q,.25,.02,.035,'Harmaa puu')
        suippoikkuna(g,0.,1.95,.46,.92)
        g.face([(-.62,-.02,h),(.62,-.02,h),(0.,-.02,h+1.02)],t)           # a gable with the clock
        for s in (-1,1):
            g.beam((s*.68,-.03,h-.02),(0.,-.03+.002*s,h+1.1),.08,.07,kivi)
        g.face([(.24*cos(2*pi*k/20),-.034,h+.38+.24*sin(2*pi*k/20)) for k in range(20)],'Valkoinen')
        g.face([(.2*cos(2*pi*k/20),-.04,h+.38+.2*sin(2*pi*k/20)) for k in range(20)],'Tummansininen')
        g.beam((0.,-.048,h+.38),(.075,-.048,h+.5),.022,.008,'Messinki')
        g.beam((0.,-.054,h+.38),(-.02,-.054,h+.54),.018,.008,'Messinki')
        if i == 3:                            # the main door towards the street
            suippo(g,0.,.32,.9,1.32,kivi,-.05)
            suippo(g,0.,.32,.66,1.12,'Mahonki',-.064)
            g.box(0.,-.24,.22,1.2,.5,.12,'Graniitti')
            g.box(0.,-.36,.12,1.5,.72,.14,'Graniitti')
        else:
            suippoikkuna(g,0.,.55,.5,1.)
    sorvi(f,[(h,.8),(h+.42,.7),(h+1.1,.56),(8.05,.05),(8.1,.02)],katto,8,vaihe=pi/8)      # the spire
    for k in range(8):
        a = pi/8+2*pi*k/8
        f.tube((.565*cos(a),.565*sin(a),h+1.1),(.05*cos(a),.05*sin(a),8.05),.016,'Kupari',.008,4)
    for k in range(4):                        # little gabled lights on the spire
        g = f.child(0.,0.,0.,90.*k)
        if näkyy(g):
            g.face([(-.13,-.6,h+1.16),(.13,-.6,h+1.16),(.13,-.6,h+1.42),(0.,-.6,h+1.62),(-.13,-.6,h+1.42)],kivi)
            g.face([(-.07,-.608,h+1.2),(.07,-.608,h+1.2),(.07,-.608,h+1.4),(0.,-.608,h+1.52),(-.07,-.608,h+1.4)],'Musta')
            for s in (-1,1):
                g.face([(s*.16,-.62,h+1.4),(0.,-.62,h+1.66),(0.,-.38,h+1.66),(s*.16,-.4,h+1.4)][::s],katto)
    f.lump(0.,0.,8.17,.07,.07,.07,'Messinki',n=8,bands=4)
    f.box(0.,0.,8.4,.03,.03,.4,'Messinki')
    f.box(0.,0.,8.46,.2,.03,.03,'Messinki')
    # Nave, transept and choir run away to the right.
    L, B, e, r = 4.9, 2.9, 2.25, 1.75
    n = f.child(.5*w+.5*L,0.)
    n.box(0.,0.,.06,L,B+.1,.42,'Graniitti')
    n.box(0.,0.,.5*e+.1,L,B,e-.2,t)
    q = n.child(0.,0.,0.,90.)
    harjakatto(q,B,e,r,-.5*L-.02,.5*L+.02,katto,.1,.06)
    for s in (-1,1):
        n.box(0.,s*(.5*B+.03),e-.07,L,.08,.1,kivi)
    q.tube((0.,-.5*L,e+r+.07),(0.,.5*L,e+r+.07),.04,'Kupari',n=5)
    n.face([(.5*L,-.5*B,e-.1),(.5*L,.5*B,e-.1),(.5*L,0.,e+r-.02)],t)
    for i,(g,m,sees) in enumerate(sivut(n,L,B)):
        if i in (1,3) or not sees:
            continue
        k = 6
        for j in range(k+1):
            u = (j/k-.5)*(L-.2)
            if i == 0 and 1.5 < u < 2.:
                continue
            g.box(u,-.09,.85,.16,.2,1.7,t)
            g.shape([(u-.09,-.21,1.7),(u+.09,-.21,1.7),(u+.09,0.,2.),(u-.09,0.,2.)],[(0,1,2,3)],kivi)
        for j in range(k):
            suippoikkuna(g,((j+.5)/k-.5)*(L-.2),.5,.42,1.36)
    p = f.child(.5*w+3.65,-.5*B-.3)           # the transept towards the lake
    b, l = 1.5, 1.1
    p.box(0.,0.,.06,b+.1,l+.1,.42,'Graniitti')
    p.box(0.,0.,.5*e+.06,b,l,e-.12,t)
    p.face([(-.5*b,-.5*l,e),(.5*b,-.5*l,e),(0.,-.5*l,e+1.3)],t)
    harjakatto(p,b,e,1.25,-.5*l-.03,.5*l+1.2,katto,.07,.05)
    for s in (-1,1):
        p.beam((s*(.5*b+.09),-.5*l-.04,e-.08),(0.,-.5*l-.04-.002*s,e+1.38),.1,.08,kivi)
        p.box(s*(.5*b),-.5*l,1.15,.2,.2,2.3,t)
        sorvi(p,[(2.3,.13),(2.36,.15),(2.85,.01)],katto,4,s*.5*b,-.5*l,pi/4)
    suippoikkuna(p.child(0.,-.5*l,0.),0.,.62,.8,1.75)
    p.face([(.17*cos(2*pi*k/14),-.5*l-.014,e+.66+.17*sin(2*pi*k/14)) for k in range(14)],kivi)
    p.face([(.12*cos(2*pi*k/14),-.5*l-.024,e+.66+.12*sin(2*pi*k/14)) for k in range(14)],'Kirkkolasi')
    c = f.child(.5*w+L,0.)                    # the choir
    piste = [(cos(a)*1.02,sin(a)*1.02) for a in (-pi/2,-pi/4,0.,pi/4,pi/2)]
    for (a,b_),(p_,q_) in zip(piste,piste[1:]):
        c.face([(a,b_,-.1),(p_,q_,-.1),(p_,q_,1.95),(a,b_,1.95)],t)
        c.face([(1.09*a,1.09*b_,1.93),(1.09*p_,1.09*q_,1.93),(.0,.04*(b_+q_),3.05)],katto)
        g = c.child(.5*(a+p_),.5*(b_+q_),0.,degrees(atan2(q_-b_,p_-a)))
        if näkyy(g):
            suippoikkuna(g,0.,.5,.36,1.2)
            g.box(0.,-.02,1.9,.8,.06,.09,kivi)
    for u,v in ((-.2,-1.9),(2.2,-3.4),(4.6,-3.4),(6.4,-1.6)):
        f.light('Kirkko',(u,v,.12),42.,.25,'ffcf94',(u*.9+.3,-.4,2.6))
    f.light('Kirkko',(-1.9,-.9,.12),36.,.25,'ffcf94',(-.6,0.,3.6))
    for u,v,k in ((0.,0.,1.5),(2.2,0.,1.9),(4.2,0.,1.9),(6.,0.,1.5)):
        varaa(*paikallinen(f.p(u,v,0.))[:2],k)


# --- People, lamps and small things --------------------------------------------------------------

def valaisin(x, d, h=1.25, watt=0., z=None, nimi='Lyhdyt'):
    """A slim lamp post with a round head."""
    z = kohta(x,d) if z is None else z
    f = Frame(nimi,x,d,z)
    sorvi(f,[(-.05,.045*h),(.1*h,.04*h),(.12*h,.02*h),(.86*h,.014*h)],'Rauta',7)
    sorvi(f,[(.86*h,.03*h),(.9*h,.062*h),(.95*h,.064*h)],'Lampun valo',8)
    sorvi(f,[(.95*h,.08*h),(.975*h,.07*h),(1.01*h,.015*h)],'Rauta',8)
    if watt:
        f.light('Katuvalo',(0.,-.1*h,.82*h),watt,.1,'ffc27c')


vaatteet = ('Punainen','Sininen','Keltainen','Vihreä','Oranssi','Turkoosi','Farkku','Tummansininen','Harmaa villa','Tummanpunainen','Pellava','Vaaleansininen','Roosa','Lila')


def ihminen(f, rng, h=.42, suunta=None):
    """A walker for the middle distance, dressed for October."""
    h *= rng.uniform(.86,1.06)
    takki = rng.choice(vaatteet)
    jalat, iho = rng.choice(('Farkku','Farkku','Musta','Harmaa villa','Tummansininen')), rng.choice(('Iho','Iho','Iho','Tumma iho'))
    askel = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*askel,0.),(s*.045*h,0.,.47*h),.045*h,jalat,.056*h,n=4)
        f.tube((s*.115*h,0.,.77*h),(s*.15*h,-s*askel,.45*h),.034*h,takki,n=4)
    f.tube((0.,0.,.41*h),(0.,0.,.81*h),.108*h,takki,.12*h,n=6)
    f.lump(0.,0.,.905*h,.066*h,.07*h,.085*h,iho,n=6)
    f.tube((0.,.01*h,.925*h),(0.,.01*h,1.01*h),.077*h,rng.choice(('Hiukset','Hiukset','Vaaleat hiukset','Vaaleat hiukset','Punainen','Tummansininen','Keltainen','Valkoinen')),.045*h,n=6)


def henkilö(f, rng, h=.8, takki=None, istuu=None, kädet=None, pipo=True):
    """Someone in the foreground, standing or on a seat of the given height. kädet is a point both hands reach for."""
    h *= rng.uniform(.95,1.05)
    takki = takki or rng.choice(vaatteet)
    jalat, iho = rng.choice(('Farkku','Farkku','Tummansininen','Musta')), rng.choice(('Iho','Iho','Iho','Tumma iho'))
    o = 0. if istuu is None else istuu-.47*h
    for s in (-1,1):
        if istuu is None:
            f.tube((s*.05*h,s*.03*h,.03*h),(s*.043*h,0.,.47*h),.034*h,jalat,.05*h,n=6)
            f.box(s*.05*h,s*.03*h-.025*h,.016*h,.05*h,.1*h,.032*h,'Musta')
        else:
            f.tube((s*.05*h,.02*h,istuu+.05*h),(s*.06*h,-.22*h,istuu+.05*h),.045*h,jalat,n=6)
            f.tube((s*.06*h,-.22*h,istuu+.05*h),(s*.06*h,-.24*h,istuu-.22*h),.036*h,jalat,n=6)
        käsi = kädet or (s*.14*h,-.08*h,.5*h+o)
        kyynär = (s*.15*h,-.04*h if kädet is None else .3*käsi[1],.6*h+o)
        f.tube((s*.115*h,0.,.77*h+o),kyynär,.034*h,takki,n=5)
        f.tube(kyynär,(käsi[0]+s*.02*h,käsi[1],käsi[2]),.027*h,takki,.024*h,n=5)
        f.lump(käsi[0]+s*.02*h,käsi[1],käsi[2],.024*h,.024*h,.024*h,iho,n=6)
    f.tube((0.,0.,.44*h+o),(0.,0.,.58*h+o),.095*h,takki,.09*h,n=8)
    f.tube((0.,0.,.57*h+o),(0.,0.,.79*h+o),.088*h,takki,.12*h,n=8)
    f.tube((0.,0.,.79*h+o),(0.,0.,.83*h+o),.12*h,takki,.05*h,n=8)
    f.lump(0.,-.004*h,.9*h+o,.058*h,.064*h,.078*h,iho,n=8,bands=4)
    if pipo and rng.random() < .6:            # a knitted cap
        sävy = rng.choice(('Punainen','Keltainen','Tummansininen','Vihreä','Valkoinen'))
        f.tube((0.,.008*h,.925*h+o),(0.,.008*h,.975*h+o),.07*h,sävy,.062*h,n=8)
        f.tube((0.,.008*h,.975*h+o),(0.,.008*h,1.01*h+o),.062*h,sävy,.02*h,n=8)
        f.lump(0.,.008*h,1.022*h+o,.02*h,.02*h,.02*h,'Valkoinen',n=6)
    else:
        f.lump(0.,.016*h,.925*h+o,.064*h,.066*h,.072*h,rng.choice(('Hiukset','Hiukset','Vaaleat hiukset')),n=8,bands=4)


def väki(nimi, paikat, rng, h=.4):
    """Couples and small groups around (x, d, z or None, how many)."""
    f = Frame(nimi)
    for x,d,z,n in paikat:
        way = rng.uniform(0.,360.)
        for i in range(n):
            a, q = 6.283*i/n+rng.uniform(-.4,.4), 0. if n == 1 else (.33+.06*n)*h
            p, o = x+q*cos(a), d+q*sin(a)
            ihminen(f.child(p,o,kohta(p,o) if z is None else z,way+rng.uniform(-40.,40.)),rng,h)


def penkki(f, w=.8):
    f.box(0.,0.,.2,w,.22,.035,'Puu')
    f.box(0.,.12,.34,w,.03,.15,'Puu')
    for s in (-1,1):
        f.box(s*w*.38,.01,.1,.04,.2,.2,'Rauta')


def siniristi(f, l, nimi, tuuli=8.):
    """The Finnish flag, flying to the right. The first column of points hangs on the pole. The cloth moves in the app."""
    us, vs = [v/18. for v in (0.,2.5,5.,6.5,8.,10.5,13.,15.5,18.)], [v/11. for v in (0.,2.,4.,5.5,7.,9.,11.)]
    n = len(vs)
    korkea = l*11/18
    points = [(l*u,.09*l*u*sin(6.2*u+.5*v),korkea*(1.-v)-.09*l*u*u) for u in us for v in vs]
    b = city_parts()
    for tone in ('f7f5ef','1f4f93'):
        faces = [(i*n+j,i*n+j+1,i*n+j+n+1,i*n+j+n) for i in range(len(us)-1) for j in range(n-1) if (tone == '1f4f93') == (i in (2,3) or j in (2,3))]
        used = sorted({k for q in faces for k in q})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in q) for q in faces],tone)
    b.draw(nimi,*paikallinen(f.p(0.,0.,0.)),radians(tuuli))['breeze'] = 1.


def auto(f, l, maali, rng):
    """A small car, its nose at +x."""
    w = .42*l
    f.prism([(-.5*l,.06*l),(.5*l,.06*l),(.5*l,.17*l),(.27*l,.21*l),(-.47*l,.21*l),(-.5*l,.18*l)],-.5*w,w,maali)
    f.prism([(-.44*l,.21*l),(.24*l,.21*l),(.08*l,.335*l),(-.32*l,.34*l)],-.44*w,.88*w,'Ohjaamolasi')
    f.box(-.12*l,0.,.342*l,.4*l,.8*w,.016*l,maali)
    for x in (-.31,.31):
        for s in (-1,1):
            f.tube((x*l,s*.36*w,.075*l),(x*l,s*.515*w,.075*l),.078*l,'Kumi',n=10)
    for s in (-1,1):
        f.box(.5*l,s*.34*w,.15*l,.012*l,.16*w,.03*l,'Valkoinen valo')
        f.box(-.5*l,s*.34*w,.16*l,.012*l,.14*w,.03*l,'Punainen valo')


def bussi(f, l, maali):
    w, h = .22*l, .27*l
    f.box(0.,0.,.5*h+.03*l,l,w,h,maali)
    for s in (-1,1):
        f.box(0.,s*(.5*w+.002),.66*h+.03*l,.94*l,.01,.36*h,'Ikkuna 5')
        for x in (-.3,.33):
            f.tube((x*l,s*.38*w,.045*l),(x*l,s*.52*w,.045*l),.048*l,'Kumi',n=10)
    for s in (-1,1):
        f.box(s*(.5*l+.002),0.,.62*h+.03*l,.01,.86*w,.46*h,'Ikkuna 5')
    f.box(0.,0.,h+.045*l,.5*l,.6*w,.03*l,'Valkoinen')


def pyörä(f, k, maali, ajaja=None, rng=None):
    """A bicycle along x with its rider."""
    for x in (-.17,.17):
        f.line([(k*(x+.12*cos(2*pi*i/10)),0.,k*(.125+.12*sin(2*pi*i/10))) for i in range(11)],.012*k,'Kumi',n=3)
    for a,b in (((-.17,.125),(-.03,.13)),((-.03,.13),(.12,.3)),((.12,.3),(-.07,.3)),((-.07,.3),(-.17,.125)),((-.03,.13),(-.08,.36)),((.17,.125),(.1,.38))):
        f.tube((k*a[0],0.,k*a[1]),(k*b[0],0.,k*b[1]),.012*k,maali,n=4)
    if ajaja:
        f.tube((-.08*k,0.,.4*k),(.02*k,0.,.68*k),.07*k,ajaja,.075*k,n=6)
        f.lump(.05*k,0.,.79*k,.055*k,.05*k,.062*k,'Iho',n=6)
        f.lump(.045*k,0.,.815*k,.06*k,.055*k,.05*k,rng.choice(('Punainen','Valkoinen','Keltainen','Sininen')),n=6)
        for s in (-1,1):
            f.tube((.02*k,s*.05*k,.64*k),(.11*k,s*.07*k,.4*k),.022*k,ajaja,n=4)
            f.tube((-.06*k,s*.03*k,.38*k),(.04*k+s*.03*k,s*.04*k,.26*k),.034*k,'Farkku',n=4)
            f.tube((.04*k+s*.03*k,s*.04*k,.26*k),(-.02*k,s*.05*k,.1*k),.028*k,'Farkku',n=4)


# --- The town -------------------------------------------------------------------------------------

def kerrostalo(e, s, b, l, n, seinä, katto, rng, *, kt=.5, muoto='auma', parvekkeet=(), liike=True, fin=1, takka=2, nauha=False, turn=0.):
    """A block of flats or an office on the town plan: plaster or brick, shops below, balconies one above the other."""
    x, d = kaava(e,s)
    z = min(float(maa(*kaava(e+i*.5*b,s+j*.5*l))) for i in (-1,1) for j in (-1,1))
    f = Frame('Kaupungin talot',x,d,z,RUUTU+turn)
    top = .16+n*kt
    f.box(0.,0.,-.12,b+.05,l+.05,.5,'Graniitti')
    for i,(g,m,sees) in enumerate(sivut(f,b,l)):
        g.face([(-.5*m,0.,.1),(.5*m,0.,.1),(.5*m,0.,top),(-.5*m,0.,top)],seinä)
        if not sees or i == 2:
            continue
        k = max(2,round((m-.1)/.6))
        w = (m-.14)/k
        for j in range(n):
            y = .16+(j+.54)*kt
            for a in range(k):
                u = (a-.5*(k-1))*w
                if j == 0 and liike and i in (0,3):
                    taulu(g,u,-.014,.38,w-.05,.44,'Rauta')
                    taulu(g,u,-.026,.37,w-.12,.36,ruudut[rng.choice((2,3,4,5,5))])
                elif i in parvekkeet and a%3 == 1 and j:
                    g.box(u,-.15,y-.24,w,.3,.04,'Betoni')
                    taulu(g,u,-.014,y+.01,.62*w,.38,'Valkoinen')
                    taulu(g,u,-.026,y+.01,.54*w,.33,ruutu(rng,True))
                    taulu(g,u,-.302,y-.1,w,.23,parvekkeet[i])
                    for q in (-1,1):
                        g.face([(u+q*.5*w,-.3*(q < 0),y-.215),(u+q*.5*w,-.3*(q > 0),y-.215),(u+q*.5*w,-.3*(q > 0),y+.015),(u+q*.5*w,-.3*(q < 0),y+.015)],parvekkeet[i])
                elif nauha:
                    taulu(g,u,-.014,y,w-.02,.3,'Valkoinen')
                    taulu(g,u,-.026,y,w-.07,.24,ruutu(rng,True))
                else:
                    ikkuna(g,u,y,.27,.3,rng,'Valkoinen',fin if i == 0 else min(fin,1))
        if liike and i in (0,3):
            tone = rng.choice(('Punainen','Vihreä','Tummansininen','Pellava','Oranssi'))
            a = rng.uniform(-.2,.2)*m
            g.face([(a-.22*m,-.28,.56),(a+.22*m,-.28,.56),(a+.22*m,-.02,.68),(a-.22*m,-.02,.68)],tone)
        g.box(0.,-.02,.64,m+.02,.05,.05,'Kivi vaalea')
    if muoto == 'tasa':
        f.box(0.,0.,top+.05,b+.1,l+.1,.12,'Kivi vaalea')
        taso(f,0.,0.,top+.118,b-.06,l-.06,'Huopa')
        f.box(rng.choice((-.2,.2))*b,.1*l,top+.32,.7,.6,.4,seinä)
        for a in range(3):
            f.box((a-1.)*.16*b,-.2*l,top+.2,.16,.16,.18,'Teräs')
        korkeus = .5
    else:
        korkeus = rng.uniform(.24,.32)*l
        f.box(0.,0.,top+.02,b+.14,l+.14,.06,'Kivi vaalea')
        (aumakatto(f,b,l,top+.05,korkeus,katto,.1) if muoto == 'auma' else harjakatto(f.child(0.,0.,0.,90.),l,top+.05,korkeus,-.5*b-.06,.5*b+.06,katto,.1))
        if muoto != 'auma':
            for q in (0.,180.):
                f.child(0.,0.,0.,90.+q).face([(-.5*l,-.5*b,top),(.5*l,-.5*b,top),(0.,-.5*b,top+korkeus)],seinä)
        for a in range(takka):
            piippu(f,(a-.5*(takka-1))*.42*b+.06*b,.06*l,top+.6*korkeus,.45*korkeus+.22,rng.choice(('Tiili puna','Rappaus harmaa')),1.2)
    varaa(x,d,.5*hypot(b,l)*.86)
    return f


def kaupungintalo(rng):
    """The town hall beside the church park: pale yellow plaster, a rusticated ground floor and a gabled middle."""
    e, s, b, l, kt = 2.52, 4.9, 3.1, 2.3, .66
    x, d = kaava(e,s)
    f = Frame('Kaupungintalo',x,d,float(maa(x,d)),RUUTU)
    top = .2+3*kt
    f.box(0.,0.,0.,b+.1,l+.1,.44,'Graniitti')
    f.box(0.,0.,.2+.5*kt,b+.03,l+.03,kt-.02,'Kivi vaalea')
    f.box(0.,0.,.2+2.*kt,b,l,2*kt,'Rappaus keltainen')
    f.box(0.,-.5*l-.07,.5*top,1.14,.2,top+.1,'Rappaus keltainen')
    f.face([(-.62,-.5*l-.18,top+.06),(.62,-.5*l-.18,top+.06),(0.,-.5*l-.18,top+.56)],'Rappaus kerma')
    for q in (-1,1):
        f.beam((q*.7,-.5*l-.2,top+.05),(0.,-.5*l-.2-.002*q,top+.63),.08,.09,'Kivi vaalea')
    f.box(0.,-.5*l-.2,top+.05,1.4,.12,.07,'Kivi vaalea')
    for z in (.2+kt,.2+2*kt,top):
        f.box(0.,0.,z,b+.1,l+.1,.07,'Kivi vaalea')
        f.box(0.,-.5*l-.08,z+.003,1.22,.26,.07,'Kivi vaalea')
    for i,(g,m,sees) in enumerate(sivut(f,b,l)):
        if not sees or i == 2:
            continue
        k = 7 if i == 0 else 4
        for a in range(k):
            u = (a-.5*(k-1))*(m-.24)/k
            ulos = -.172 if i == 0 and abs(u) < .5 else 0.
            for j in range(3):
                y = .2+(j+.53)*kt
                if i == 0 and j == 0 and a == 3:
                    taulu(g,u,ulos-.014,.44,.36,.6,'Mahonki')
                    continue
                ikkuna(g,u,y,.21,.38,rng,'Valkoinen',2,d=ulos,rivit=2)
                if j == 1:
                    g.box(u,ulos-.04,y+.28,.36,.08,.04,'Kivi vaalea')
    aumakatto(f,b,l,top+.03,.72,'Kirkon katto',.12)
    for q in (-1,1):
        piippu(f,q*.8,.15,top+.45,.55,'Tiili puna',1.1)
    f.tube((0.,0.,top+.7),(0.,0.,top+1.75),.02,'Valkoinen',.01,6)
    siniristi(f.child(.012,0.,top+1.3),.66,'Lippu • kaupungintalo',8.)
    f.light('Kaupungintalo',(0.,-.5*l-1.4,.2),26.,.25,'ffcf94',(0.,-.5*l,1.3))
    varaa(x,d,1.95)


def kaupunki(rng):
    """Five-storey houses in white, ochre and brick between the shore and the ridge."""
    vaaleat = ('Rappaus valkoinen','Rappaus kerma','Rappaus okra','Tiili puna','Rappaus valkoinen','Rappaus persikka','Tiili kelta','Rappaus harmaa','Rappaus okra','Rappaus valkoinen','Tiili tumma','Rappaus keltainen')
    katot = ('Pelti ruskea','Pelti musta','Pelti harmaa','Pelti punainen','Pelti musta','Pelti vihreä','Pelti ruskea')
    laidat = ('Valkoinen','Rappaus kerma','Vaaleansininen','Rappaus harmaa','Puu')
    i = 0
    def seuraava(e, s, b, l, n, **k):
        nonlocal i
        kaiteet = {0:laidat[i%5]} if i%3 != 1 else {}
        if i%4 == 0:
            kaiteet[3] = laidat[(i+2)%5]
        seinä = vaaleat[(5*i+3)%len(vaaleat)]
        muoto = ('auma','auma','tasa','harja')[(3*i+1)%4]
        kerrostalo(e,s,b,l,n,k.pop('seinä',seinä),k.pop('katto',katot[(3*i+2)%7]),rng,**{**dict(muoto=muoto,parvekkeet=kaiteet),**k})
        i += 1
    # Left of the street to the stair, and between it and the church. The higher rows are lower, the ridge looks over them.
    seuraava(-2.55,4.6,3.2,2.2,4,seinä='Rappaus valkoinen',muoto='auma',fin=2)
    seuraava(-2.8,9.4,3.1,2.1,5,kt=.46)
    seuraava(2.4,9.4,2.9,2.1,5,kt=.46,seinä='Rappaus okra')
    seuraava(-3.6,13.7,3.1,2.1,4,kt=.46)
    seuraava(1.95,13.7,2.8,2.1,4,kt=.46)
    seuraava(-4.35,17.3,2.9,1.6,3,kt=.44)
    seuraava(1.75,17.3,2.8,1.6,3,kt=.44)
    # Behind the church and to the right.
    for e0,e1 in ((5.,9.1),(10.1,14.4),(15.4,20.1),(21.1,26.1),(27.1,32.)):
        for s,l,n,kt in ((10.8,1.3,4,.5),(13.75,2.6,4,.47),(17.1,1.9,3,.45)):
            k = 1 if e1-e0 < 4.2 else 2
            v = [rng.uniform(.8,1.2) for _ in range(k)]
            a = e0
            for q in v:
                w = (e1-e0)*q/sum(v)
                seuraava(a+.5*w,s,w-.12,l,n+(s < 11. and rng.random() < .3),kt=kt)
                a += w
    for e0,e1 in ((15.4,20.1),(21.1,26.1),(27.1,32.)):
        for s,l,n in ((3.,2.2,5),(7.2,2.3,5)):
            seuraava(.5*(e0+e1),s,e1-e0-.3,l,n)


def tiilitalo(f, b, l, n, kt, rng, muuri='Tiili puna', reuna='Valkoinen'):
    """A flat-roofed volume of red brick with bands of windows in white frames."""
    top = .16+n*kt
    f.box(0.,0.,.5*top-.3,b,l,top+.6,muuri)
    f.box(0.,0.,top+.03,b+.08,l+.08,.07,reuna)
    taso(f,0.,0.,top+.07,b-.08,l-.08,'Huopa')
    for i,(g,m,sees) in enumerate(sivut(f,b,l)):
        if not sees or i == 2:
            continue
        k = max(2,round((m-.4)/.4))
        w = (m-.4)/k
        for j in range(n):
            y = .16+(j+.54)*kt
            taulu(g,0.,-.012,y,m-.36,.5*kt+.04,reuna)
            for a in range(k):
                taulu(g,(a-.5*(k-1))*w,-.024,y,w-.045,.5*kt-.03,ruutu(rng,True))
    return top


def yliopisto(rng):
    """The university on its hill in the pines: red-brick volumes with flat roofs, white bands of windows and one high hall."""
    def talo(x, d, turn, b, l, n, kt=.5, nosto=0.):
        f = Frame('Yliopisto',x,d,kohta(x,d)+nosto,turn)
        varaa(x,d,.52*hypot(b,l))
        return f, tiilitalo(f,b,l,n,kt,rng)
    talo(-10.6,12.2,4.,5.,1.5,3)
    talo(-9.4,16.2,4.,4.2,1.5,4)
    f, top = talo(-14.9,12.6,4.,2.6,2.5,2)
    f.prism([(-1.3,top),(1.3,top),(1.3,top+.55),(-1.3,top+1.35)],-1.25,2.5,'Tiili puna')      # the assembly hall with its sloping roof
    levy(f,[(-1.36,-1.31,top+1.37),(1.36,-1.31,top+.53),(1.36,1.31,top+.53),(-1.36,1.31,top+1.37)],.06,'Valkoinen')
    g = f.child(0.,-1.25,0.)
    for k in range(6):
        taulu(g,-1.+.4*k,-.016,top+.35,.26,.74-.06*k,'Valkoinen')
        taulu(g,-1.+.4*k,-.028,top+.35,.18,.66-.06*k,ruudut[3+k%3])
    talo(-17.6,15.6,-3.,3.6,1.5,3)
    talo(-14.2,18.6,-3.,3.4,1.5,3)
    rungot, latvat = Frame('Rungot kampuksella'), Frame('Pine foliage • kampus')
    for x,d,h in ((-8.1,10.7,2.3),(-7.4,13.2,2.2),(-13.9,10.4,2.5),(-12.7,14.7,2.4),(-6.9,16.,2.1),(-11.9,17.8,2.3),(-16.6,11.,2.4),(-17.1,13.6,2.5),(-19.6,14.6,2.4),(-15.8,17.,2.3)):
        if vapaa(x,d,.1):
            mänty(rungot,latvat,x,d,kohta(x,d)-.03,h,2,rng,9,lähellä=True)
            varaa(x,d,.4)
    f, _ = talo(-12.4,9.4,4.,2.2,1.4,1,.62)
    for k in range(6):                        # a covered walk on white posts
        f.tube((1.3+.46*k,-.3,0.),(1.3+.46*k,-.3,.62),.028,'Valkoinen',n=5)
    f.box(2.45,.1,.66,2.7,1.,.07,'Valkoinen')
    f.light('Yliopisto',(1.6,-1.2,.5),20.,.2,'ffd29a')


def huvilat(rng):
    """Wooden houses in yellow, red and white among the trees of the west shore."""
    for x,d,turn,b,l,e,seinä,katto in ((-16.4,8.9,12.,1.9,1.5,.95,'Rappaus keltainen','Pelti musta'),(-19.4,9.7,-8.,2.1,1.6,1.05,'Valkoinen lauta','Pelti punainen'),(-22.6,9.1,6.,1.9,1.5,.95,'Punamulta','Pelti musta'),
                                       (-25.6,8.2,14.,2.1,1.5,1.05,'Rappaus kerma','Pelti ruskea'),(-20.6,13.,4.,2.,1.5,1.,'Punamulta','Pelti harmaa'),(-24.6,13.6,-10.,2.,1.6,1.05,'Rappaus keltainen','Pelti punainen'),(-28.6,9.6,8.,2.2,1.6,1.05,'Valkoinen lauta','Pelti musta')):
        f = Frame('Rannan huvilat',x,d,kohta(x,d)-.04,turn)
        f.box(0.,0.,.02,b+.06,l+.06,.36,'Graniitti')
        for i,(g,m,sees) in enumerate(sivut(f,b,l)):
            g.face([(-.5*m,0.,.1),(.5*m,0.,.1),(.5*m,0.,e+.2),*([] if i%2 == 0 else [(0.,0.,e+.2+.62)]),(-.5*m,0.,e+.2)],seinä)
            if not sees or i == 2:
                continue
            k = 3 if i == 0 else 2
            for a in range(k):
                ikkuna(g,(a-.5*(k-1))*(m-.2)/k,.72,.26,.38,rng,'Valkoinen',1)
            if i%2:
                ikkuna(g,0.,e+.32,.2,.26,rng,'Valkoinen',1)
        harjakatto(f.child(0.,0.,0.,90.),l,e+.2,.62,-.5*b-.1,.5*b+.1,katto,.1)
        piippu(f,.3,.1,e+.62,.42)
        f.box(-.2*b,-.5*l-.32,.4,.9,.62,.06,'Laituripuu')
        varaa(x,d,1.25)


# --- The bridge ------------------------------------------------------------------------------------

def valopallot(f, s, valo):
    """Four opal globes on the bridge posts, in place of the town's single lanterns."""
    sorvi(f,[(-.05,.055),(.11,.055),(.15,.033),(1.22,.021)],'Rauta',7)
    for i in range(4):
        a = pi/4+i*pi/2
        x, d = .152*cos(a), .152*sin(a)
        h = 1.22 if i%2 else 1.375
        f.tube((0.,0.,1.07),(x,d,h-.05),.016,'Rauta',n=5)
        f.lump(x,d,h,.072,.072,.074,'Valopallo',n=7,bands=4)
    if valo:
        f.light('Katuvalo',(0.,-.1*s,1.1),8.,.19,'ffe6a8')


def silta(rng):
    """The long bridge to Kuokkala: slender piers, lamps, traffic and a path for walkers and cyclists on the viewer's side."""
    (x0,d0), (u,v) = SILTA
    f = Frame('Kuokkalan silta',x0,d0,0.,degrees(atan2(v,u)))
    n, väli_, m = 13, 3.4, 4
    def korko(t):
        return .05+1.2*float(pehmeä((t-.4)/15.))
    def palkki(t):                            # the depth of the haunched girder
        q = (t-1.2)/väli_%1.
        return .2+.14*(2.*q-1.)**4
    ts = [-.6]+[1.2+väli_*i/m for i in range(n*m+1)]
    for a,b in zip(ts,ts[1:]):
        p, q = korko(a), korko(b)
        for y0,y1,o,mat in ((-.86,.28,0.,'Asfaltti'),(.28,.9,.05,'Kiveys')):
            f.face([(a,y0,p+o),(b,y0,q+o),(b,y1,q+o),(a,y1,p+o)],mat)
        f.face([(a,.28,p),(b,.28,q),(b,.28,q+.05),(a,.28,p+.05)],'Kivi vaalea')
        for s in (-1,1):
            y, o = (.9,.05) if s > 0 else (-.86,0.)
            kylki = [(a,s*.95,p-.12),(b,s*.95,q-.12),(b,s*.95,q+.1),(a,s*.95,p+.1)]
            f.face(kylki[::-1] if s > 0 else kylki,'Valkoinen')
            if a > 4.5:
                f.face([(a,s*.958,p-.112),(b,s*.958,q-.112),(b,s*.958,q-.056),(a,s*.958,p-.056)][::-s],'Sillan reuna')
            f.face([(a,y,p+.1),(b,y,q+.1),(b,s*.95,q+.1),(a,s*.95,p+.1)][::s],'Valkoinen')
            f.face([(a,y,p+o),(b,y,q+o),(b,y,q+.1),(a,y,p+.1)][::s],'Valkoinen')
            uuma = [(a,s*.6,p-palkki(a)-.1),(b,s*.6,q-palkki(b)-.1),(b,s*.6,q-.1),(a,s*.6,p-.1)]
            f.face(uuma[::-1] if s > 0 else uuma,'Betoni')
            f.face([(a,s*.6,p-.12),(b,s*.6,q-.12),(b,s*.95,q-.12),(a,s*.95,p-.12)][::s],'Betoni')
            for o in (.24,.36):
                f.tube((a,s*.92,p+o),(b,s*.92,q+o),.013,'Valkoinen',n=3)
            f.tube((a,s*.92,p+.08),(a,s*.92,p+.37),.014,'Valkoinen',n=3)
        f.face([(a,-.6,p-palkki(a)-.1),(a,.6,p-palkki(a)-.1),(b,.6,q-palkki(b)-.1),(b,-.6,q-palkki(b)-.1)],'Betoni')
    for i in range(n+1):
        t = 1.2+väli_*i
        z = korko(t)-.5
        for y in (-.36,.36):
            f.tube((t,y,-1.3),(t,y,z+.2),.115,'Betoni',n=9)
        f.box(t,0.,z+.17,.27,1.16,.14,'Betoni')
        if i:
            f.box(t,0.,-.74,.4,1.24,.26,'Graniitti')
            if i <= 10:
                f.light('Siltavalo',(t,.78,-.44),4.8,.12,'77caff',(t,.3,z+.08))
                f.light('Siltavalo',(t+.16,-.62,-.43),2.8,.11,'6bafff',(t,-.32,z+.08))
    for i in range(12):
        t = 2.9+väli_*i
        for s in (-1,1):
            valopallot(f.child(t,s*.84,korko(t)+(.05 if s > 0 else 0.)),s,i < 9 and s == (-1)**i)
    for t,y,turn,maali in ((3.6,-.58,0.,'Punainen'),(7.3,-.02,180.,'Valkoinen'),(11.,-.58,0.,'Sininen'),(15.4,-.58,0.,'Keltainen'),(16.6,-.02,180.,'Hopea'),(24.2,-.58,0.,'Turkoosi'),(29.4,-.02,180.,'Punainen')):
        auto(f.child(t,y,korko(t)+.005,turn),.98,maali,rng)
    bussi(f.child(20.6,-.02,korko(20.6)+.005,180.),2.3,'Vihreä')
    for t,turn,takki in ((1.6,0.,'Oranssi'),(8.6,180.,'Turkoosi'),(9.7,180.,'Roosa'),(18.3,0.,'Keltainen')):
        pyörä(f.child(t,.46,korko(t)+.05,turn),.56,rng.choice(('Punainen','Sininen','Valkoinen')),takki,rng)
    for t in (4.6,4.9,6.4,11.6,12.2,12.5,15.1,17.,22.4,22.8,27.):
        ihminen(f.child(t,.7,korko(t)+.05,rng.choice((90.,-90.))),rng,.42)


# --- The harbour -----------------------------------------------------------------------------------

LAITURI = atan2(-2.,11.7)                    # the direction of the long quay


def laiturilla(u, v):
    """u metres along the long quay, v metres in from its edge."""
    return 2.9+u*cos(LAITURI)-v*sin(LAITURI), -4.9+u*sin(LAITURI)+v*cos(LAITURI)


def laiturimuuri(points):
    """The quay wall of dressed stone with its coping. The water lies on the right of the line."""
    f = Frame('Laiturimuuri')
    for i,((a,b),(p,q)) in enumerate(zip(points,points[1:])):
        m = hypot(p-a,q-b)
        g = f.child(a,b,0.,degrees(atan2(q-b,p-a)))
        g.face([(0.,0.,-1.3),(m,0.,-1.3),(m,0.,-.08),(0.,0.,-.08)],'Laiturikivi')
        n = max(1,round(m/.8))
        for k in range(n):
            g.box(m*(k+.5)/n,.12,-.025+.004*(i%2),m/n-.014,.32,.15,'Graniitti')
        for k in range(max(1,round(m/1.7))):
            g.box(m*(k+.5)/max(1,round(m/1.7)),-.05,-.36,.1,.1,.66,'Tervapuu')


def kaari(f, x, z, w, h, mat, d=0., n=7):
    """A round-headed panel, w wide and h high above its sill."""
    f.face([(x+.5*w,d,z)]+[(x+.5*w*cos(pi*i/n),d,z+h-.5*w+.5*w*sin(pi*i/n)) for i in range(n+1)]+[(x-.5*w,d,z)],mat)


def tanssisali(rng):
    """The brick factory hall by the water that has become a dance hall: arched windows, a lantern on the roof and bulbs over the terrace."""
    u, v = 8.1, 6.9
    x, d = laiturilla(u,v)
    f = Frame('Tanssisali',x,d,0.,degrees(LAITURI))
    b, l, e, r, t = 6., 3.4, 1.95, .95, 'Tiili tumma'
    f.box(0.,0.,.02,b+.08,l+.08,.32,'Graniitti')
    f.box(0.,0.,.5*e+.1,b,l,e-.12,t)
    harjakatto(f.child(0.,0.,0.,90.),l,e,r,-.5*b+.12,.5*b-.12,'Pelti musta',.08,.05)
    for s in (-1,1):                          # stepped gables
        q = f.child(s*.5*b,0.,0.,90.*s)
        for k in range(4):
            w = l*(1.-.24*k)
            q.box(0.,.09,e+.01+.32*k,w,.24,.32,t)
            q.box(0.,.09,e+.2+.32*k,w+.06,.3,.05,'Kivi vaalea')
        if näkyy(q):
            q.face([(.34*cos(2*pi*k/16),-.045,e+.44+.34*sin(2*pi*k/16)) for k in range(16)],'Kivi vaalea')
            q.face([(.27*cos(2*pi*k/16),-.056,e+.44+.27*sin(2*pi*k/16)) for k in range(16)],'Ikkuna 5')
            for w in (-1.05,0.,1.05):
                kaari(q,w,.42,.62,1.14,'Kivi vaalea',-.014)
                kaari(q,w,.47,.5,1.02,'Ikkuna 4',-.028)
    f.box(0.,0.,e+r+.12,2.8,.72,.44,'Harmaa puu')                      # the lantern
    for k in range(7):
        taulu(f.child(0.,-.36,0.),-1.17+.39*k,-.012,e+r+.17,.3,.24,'Ikkuna 5')
    harjakatto(f.child(0.,0.,0.,90.),.72,e+r+.34,.22,-1.5,1.5,'Pelti musta',.08,.04)
    g = f.child(0.,-.5*l,0.)
    g.box(0.,-.035,e-.06,b,.09,.12,'Kivi vaalea')
    for k in range(7):
        u = -2.55+.85*k
        if k == 3:                            # wide doors, open on the light inside
            kaari(g,u,.18,.8,1.5,'Kivi vaalea',-.014)
            kaari(g,u,.18,.66,1.4,'Ikkuna 5',-.028)
            for s in (-1,1):
                q = g.child(u+s*.33,-.03,0.,s*-68. if s > 0 else -112.)
                q.box(.16,0.,.74,.32,.04,1.1,'Vihreä')
            continue
        kaari(g,u,.42,.64,1.24,'Kivi vaalea',-.014)
        kaari(g,u,.47,.52,1.12,ruudut[(3,5,4,0,5,3,4)[k]],-.028)
        for o in (-.09,.09):
            g.box(u+o,-.032,.98,.02,.012,1.0,'Rauta')
        g.box(u,-.034,1.12,.52,.014,.02,'Rauta')
    for k in range(8):
        g.box(-2.95+.843*k,-.05,.5*e+.05,.15,.11,e-.1,t)
    for s in (-1,1):                          # strings of bulbs from the hall to the lamps of the promenade
        a, c = (s*1.7,-.06,e-.1), (s*2.3,-3.1,1.42)
        p = [tuple(a[k]+(c[k]-a[k])*i/8-(.3*sin(pi*i/8) if k == 2 else 0.) for k in range(3)) for i in range(9)]
        g.line(p,.008,'Rauta',n=3)
        for q in p[1:-1]:
            g.lump(q[0],q[1],q[2]-.03,.032,.032,.036,'Valonauha',n=5,bands=3)
    g.light('Tanssisali',(0.,-1.3,1.),30.,.3,'ffbe78',(0.,0.,.9))
    g.light('Tanssisali',(-2.4,-1.4,.7),18.,.25,'ffbe78',(-2.2,0.,1.))
    varaa(x,d,2.2)
    for s in (-1.9,1.9):
        varaa(*paikallinen(f.p(s,0.,0.))[:2],1.9)


def teltta(f, b, l, h, sävy, toinen='Valkoinen'):
    """A square tent with a pointed roof of two colours."""
    for s in (-1,1):
        for q in (-1,1):
            f.tube((s*.47*b,q*.47*l,0.),(s*.47*b,q*.47*l,h),.022,'Valkoinen',n=5)
    p = [(-.5*b,-.5*l,h),(.5*b,-.5*l,h),(.5*b,.5*l,h),(-.5*b,.5*l,h)]
    for i in range(4):
        a, c = p[i], p[(i+1)%4]
        m = tuple(.5*(x+y) for x,y in zip(a,c))
        f.face([a,m,(0.,0.,h+.55)],sävy)
        f.face([m,c,(0.,0.,h+.55)],toinen)
        f.face([(*a[:2],h-.13),(*m[:2],h-.13),m,a],toinen)
        f.face([(*m[:2],h-.13),(*c[:2],h-.13),c,m],sävy)


def ralliauto(f, l, maali, raita, rng):
    """A colourful rally car, its nose at +x: wide arches, lamps on the bonnet, a scoop and a big wing."""
    w = .44*l
    f.prism([(-.49*l,.075*l),(.49*l,.075*l),(.505*l,.15*l),(.45*l,.2*l),(.2*l,.236*l),(-.46*l,.25*l),(-.5*l,.2*l)],-.5*w,w,maali)
    f.prism([(-.43*l,.246*l),(.21*l,.234*l),(.05*l,.355*l),(-.3*l,.365*l)],-.43*w,.86*w,'Ohjaamolasi')
    f.box(-.125*l,0.,.366*l,.37*l,.8*w,.02*l,raita)
    f.box(.0,0.,.386*l,.07*l,.3*w,.03*l,maali)
    for s in (-1,1):
        p = [(-.44*l,s*(.5*w+.003),.17*l),(.1*l,s*(.5*w+.003),.115*l),(.3*l,s*(.5*w+.003),.19*l),(-.1*l,s*(.5*w+.003),.225*l),(-.44*l,s*(.5*w+.003),.235*l)]
        f.face(p if s < 0 else p[::-1],raita)
        q = [((-.07+.05*cos(2*pi*k/10))*l,s*(.5*w+.008),(.168+.05*sin(2*pi*k/10))*l) for k in range(10)]
        f.face(q if s < 0 else q[::-1],'Valkoinen')
        for x in (-.31,.32):
            f.tube((x*l,s*.4*w,.082*l),(x*l,s*.545*w,.082*l),.088*l,'Kumi',n=12)
            f.tube((x*l,s*.545*w,.082*l),(x*l,s*.56*w,.082*l),.052*l,'Valkoinen' if raita != 'Valkoinen' else 'Messinki',n=8)
        f.box(-.45*l,s*.36*w,.32*l,.03*l,.02*l,.15*l,'Musta')
        f.box(.49*l,s*.37*w,.17*l,.014*l,.17*w,.035*l,'Valkoinen valo')
        f.box(-.5*l,s*.37*w,.19*l,.014*l,.15*w,.035*l,'Punainen valo')
    f.box(-.47*l,0.,.4*l,.1*l,.96*w,.018*l,raita)
    for k in range(4):
        f.lump(.455*l,(k-1.5)*.2*w,.225*l,.026*l,.036*l,.036*l,'Valkoinen valo',n=6,bands=3)


def ralli(rng):
    """The rally show on the quay street: a start ramp, colourful cars, tents, pennants and a crowd."""
    f = Frame('Ralli',2.9,-4.9,0.,degrees(LAITURI))
    # The start ramp with its arch.
    g = f.child(.75,3.1,0.,-52.)
    g.shape([(-1.5,-.55,0.),(1.5,-.55,0.),(1.5,.55,0.),(-1.5,.55,0.),(-.75,-.55,.26),(.75,-.55,.26),(.75,.55,.26),(-.75,.55,.26)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Sininen')
    ralliauto(g.child(.05,0.,.27),1.4,'Punainen','Valkoinen',rng)
    for s in (-1,1):
        g.box(0.,s*.82,.78,.16,.16,1.56,'Valkoinen')
    g.box(0.,0.,1.64,.24,1.9,.3,'Sininen')
    for a in range(12):                       # a plain chequered band
        for c in range(2):
            if (a+c)%2:
                for s in (-1,1):
                    y0, z0 = -.93+.155*a, 1.51+.13*c
                    q = [(s*.124,y0,z0),(s*.124,y0+.155,z0),(s*.124,y0+.155,z0+.13),(s*.124,y0,z0+.13)]
                    g.face(q if s > 0 else q[::-1],'Valkoinen')
    # The field.
    for k,(maali,raita) in enumerate((('Sininen','Keltainen'),('Valkoinen','Punainen'),('Keltainen','Musta'),('Turkoosi','Valkoinen'),('Oranssi','Tummansininen'),('Vihreä','Valkoinen'),('Tummanpunainen','Pellava'),('Lila','Keltainen'))):
        u = 3.1+1.36*k
        ralliauto(f.child(u,2.75+.12*(k%2),0.,-128.+rng.uniform(-5.,5.)),1.38,maali,raita,rng)
        varaa(*laiturilla(u,2.8),.62)
    varaa(*laiturilla(.75,3.1),1.35)
    for u,v,b,sävy,turn in ((-1.5,5.4,1.5,'Punainen',10.),(.6,6.,1.5,'Keltainen',-4.),(2.8,5.7,1.5,'Sininen',6.),(13.,5.6,1.5,'Turkoosi',4.),(15.1,5.4,1.5,'Punainen',-6.)):
        g = f.child(u,v,0.,turn)
        teltta(g,b,1.4,1.,sävy)
        g.box(0.,-.3,.2,.8*b,.3,.4,'Valkoinen')
        for k in range(4):
            g.box((-.27+.18*k)*b,-.3,.45,.13,.14,.1,rng.choice(('Punainen','Keltainen','Vihreä','Sininen','Oranssi')))
        ihminen(g.child(.2,.2,0.,0.),rng,.44)
        varaa(*laiturilla(u,v),.95)
    # Pennants between the masts.
    for u0,u1 in ((2.4,7.),(7.,11.6),(11.6,16.)):
        p = [(u0+(u1-u0)*i/14,1.62,1.62-.24*sin(pi*i/14)) for i in range(15)]
        f.line(p,.007,'Köysi',n=3)
        for i,(a,c) in enumerate(zip(p,p[1:])):
            q = [a,c,(.5*(a[0]+c[0]),1.62,.5*(a[2]+c[2])-.17)]
            f.face([q[0],q[2],q[1]],('Punainen','Keltainen','Sininen','Valkoinen')[i%4])
    # The crowd.
    joukko = []
    for _ in range(420):
        u, v = rng.uniform(-2.,14.5), rng.choice((rng.uniform(.4,1.5),rng.uniform(3.7,4.9)))
        x, d = laiturilla(u,v)
        if vapaa(x,d,.12) and all(hypot(x-a,d-b) > .3 for a,b,*_ in joukko):
            joukko.append((x,d,.03 if v < 1.5 else 0.,1))
        if len(joukko) > 74:
            break
    väki('Yleisö',joukko,rng,.44)


def pollari(x, d, k=1., z=0.):
    sorvi(Frame('Pollarit',x,d,z+.03),[(0.,.1*k),(.17*k,.07*k),(.2*k,.12*k),(.27*k,.12*k),(.28*k,.05*k)],'Rauta',10)


def pöytä(f, rng, sävy, k=1., vieraat=True):
    """A round café table with chairs under a parasol."""
    f.tube((0.,0.,0.),(0.,0.,.4*k),.018*k,'Rauta',n=5)
    sorvi(f,[(.39*k,.26*k),(.42*k,.26*k)],'Valkoinen',12)
    for a in (.3,2.3,4.4):
        q = f.child(.46*k*cos(a),.46*k*sin(a),0.,degrees(a)-90.)
        q.box(0.,0.,.23*k,.24*k,.24*k,.03*k,'Puu')
        q.box(0.,.12*k,.375*k,.24*k,.025*k,.29*k,'Puu')
        if vieraat and rng.random() < .75:
            henkilö(q,rng,.72*k,istuu=.25*k)
    if sävy:
        f.tube((0.,0.,.42*k),(0.,0.,1.24*k),.016*k,'Valkoinen',n=6)
        for i in range(8):
            p, q = [(.8*k*cos(t),.8*k*sin(t),1.02*k) for t in (2*pi*i/8,2*pi*(i+1)/8)]
            f.face([p,q,(0.,0.,1.27*k)],sävy if i%2 else 'Valkoinen')


def rantakatu(rng):
    """The harbour: walls, the timber promenade, lamps, storehouses and boats laid up for the winter."""
    laiturimuuri(laituri)
    f = Frame('Rantapromenadi',2.9,-4.9,0.,degrees(LAITURI))
    n, m = 40, hypot(11.7,2.)
    for k in range(n):
        f.box(m*(k+.5)/n,.86,.026,m/n-.022,1.1,.05,'Laituripuu')
    for u in (1.4,4.6,7.7,10.8):
        valaisin(*laiturilla(u,1.62),1.62,34.,0.,'Rannan lyhdyt')
    for u in (.9,3.1,6.2,9.2,11.4):
        pollari(*laiturilla(u,.16),1.,.02)
    for u in (3.,6.1,9.3):
        penkki(f.child(u,1.18,.05,180.),.9)
    for x,d in ((.95,.6),(1.75,-1.9)):
        valaisin(x+.35,d,1.5,24.,0.,'Rannan lyhdyt')
        pollari(x+.02,d-.4)
    f = Frame('Rannan aitat')                 # wooden storehouses on the eastern quay
    for x,d,b,l,e,r,seinä,katto in ((18.9,-6.3,3.,2.6,1.7,1.1,'Punamulta','Pelti musta'),(22.6,-7.2,3.,2.6,1.9,1.1,'Rappaus keltainen','Pelti ruskea'),(26.3,-8.,3.,2.6,1.7,1.1,'Punamulta','Pelti musta'),(30.,-8.8,3.,2.6,1.9,1.1,'Valkoinen lauta','Pelti punainen')):
        g = f.child(x,d,0.,-12.6)
        g.box(0.,0.,.02,b+.06,l+.06,.3,'Graniitti')
        for i,(h,w,sees) in enumerate(sivut(g,b,l)):
            h.face([(-.5*w,0.,.1),(.5*w,0.,.1),(.5*w,0.,e),*([(0.,0.,e+r)] if i%2 == 0 else []),(-.5*w,0.,e)],seinä)
            if not sees or i == 2:
                continue
            for s in (-1,1):
                h.box(s*(.5*w-.05),-.012,.5*e+.05,.11,.045,e-.1,'Valkoinen lauta')
            if i == 0:
                h.box(0.,-.02,.62,.98,.05,1.06,'Valkoinen lauta')
                taulu(h,0.,-.05,.6,.84,.96,rng.choice(('Ikkuna 5','Vihreä','Ikkuna 4')))
                for s in (-1,1):
                    ikkuna(h,s*1.02,.74,.34,.52,rng,'Valkoinen lauta',2,lämmin=True)
                ikkuna(h,0.,e+.3,.4,.46,rng,'Valkoinen lauta',2,lämmin=True)
            else:
                for a in (-1,0,1):
                    ikkuna(h,a*.76,.82,.34,.5,rng,'Valkoinen lauta',2,lämmin=True)
        harjakatto(g,b,e,r,-.5*l-.12,.5*l+.12,katto,.12,.05)
        piippu(g,.4,.5,e+.5*r,.8,'Tiili puna',1.1)
        varaa(x,d,1.95)
    for x,d,w in ((16.7,-9.,26.),(20.7,-10.5,26.),(24.5,-11.4,0.),(17.6,-1.6,0.)):
        valaisin(x,d,1.62,w,0.,'Rannan lyhdyt')
    for x,d in ((17.6,-10.1),(19.5,-10.6),(21.4,-11.),(23.3,-11.4),(25.2,-11.9)):
        pollari(x,d)
    for x,d,sävy in ((16.2,-7.6,'Punainen'),(17.4,-8.3,'Keltainen'),(21.,-9.4,'Sininen')):
        pöytä(Frame('Rannan pöydät',x,d,0.,rng.uniform(0.,120.)),rng,sävy)
        varaa(x,d,.9)
    for x,d,turn,maali in ((16.4,-3.6,64.,'Valkoinen'),(17.2,-2.6,64.,'Punainen'),(20.4,-3.5,70.,'Sininen'),(21.4,-3.9,70.,'Hopea'),(24.2,-4.4,70.,'Keltainen'),(27.8,-5.2,70.,'Vihreä')):
        auto(Frame('Autot rannassa',x,d,0.,turn),1.04,maali,rng)
        varaa(x,d,.6)
    väki('Väki rannassa',[(x,d,None,n) for x,d,n in ((1.7,.4,2),(2.6,-2.3,3),(1.9,-.8,1),(15.6,-8.6,2),(18.6,-9.6,2),(20.,-9.8,1),(22.6,-10.4,3),(24.4,-10.6,1),(16.2,-5.4,2),(27.,-11.6,2),(19.,-3.2,1))],rng,.44)


def puisto(rng):
    """The church park and the green shore: golden birches, maples, rowans, limes, benches and walkers."""
    for x,d,h,r,suku in ((*kaava(5.2,1.2),1.9,.7,'Vaahtera'),(*kaava(8.7,1.1),1.7,.66,'Lehmus'),(*kaava(13.4,1.4),1.9,.7,'Vaahtera'),(*kaava(5.,8.2),2.1,.8,'Lehmus'),(*kaava(8.2,8.3),2.2,.8,'Vaahtera'),(*kaava(11.4,8.2),2.2,.85,'Lehmus'),(*kaava(14.,7.),2.1,.8,'Vaahtera'),
                         (*kaava(14.2,4.6),1.9,.72,'Lehmus'),(*kaava(4.9,3.),1.6,.56,'Pihlaja')):
        if vapaa(x,d,.35):
            lehtipuu(x,d,h,r,rng,suku,9)
            varaa(x,d,.55)
    for e,s,h in ((7.6,1.2,2.5),(11.2,.9,2.6),(12.4,2.,2.4)):
        x, d = kaava(e,s)
        if vapaa(x,d,.3):
            koivu(x,d,h,rng,määrä=20,lehdet=30)
            varaa(x,d,.6)
    # The shore between the bridge and the harbour, and west of the bridge.
    for x,d,h,suku in ((-3.9,3.5,2.5,'Koivu'),(-2.5,2.9,2.2,'Koivu'),(-1.1,3.2,2.6,'Koivu'),(-7.4,6.2,2.7,'Koivu'),(-9.2,7.6,2.8,'Koivu'),(-10.9,8.4,2.5,'Koivu'),(-13.6,8.2,2.8,'Koivu'),(-15.,7.8,2.5,'Koivu'),(-18.1,8.2,2.8,'Koivu'),(-21.1,8.1,2.6,'Koivu'),(-24.,7.6,2.8,'Koivu')):
        koivu(x,d,h,rng,suku,määrä=20,lehdet=30)
        varaa(x,d,.6)
    for x,d,h,r,suku in ((-8.3,6.6,1.5,.55,'Pihlaja'),(-12.2,8.3,1.5,.55,'Pihlaja'),(-16.9,7.7,1.4,.5,'Pihlaja'),(-.2,2.7,1.3,.46,'Pihlaja'),(-22.4,7.4,1.5,.5,'Pihlaja')):
        lehtipuu(x,d,h,r,rng,suku,8)
        varaa(x,d,.5)
    for x,d,h,r,suku in ((16.3,-1.1,1.9,.7,'Lehmus'),(19.4,-1.9,2.,.72,'Vaahtera'),(22.6,-2.4,1.9,.7,'Lehmus'),(25.8,-3.1,2.,.72,'Vaahtera'),(29.,-3.7,1.9,.7,'Lehmus')):
        lehtipuu(x,d,h,r,rng,suku,9)
        varaa(x,d,.5)
    # Street trees.
    for e,s in ((.95,1.8),(.95,3.),(-.95,2.),(-.95,7.6),(.95,7.8),(-.95,12.),(.95,12.),(-.95,16.),(.95,16.)):
        x, d = kaava(e,s)
        if vapaa(x,d,.05):
            lehtipuu(x,d,1.3,.42,rng,'Lehmus' if s < 10. else 'Koivu',7)
    for e,s in ((.75,.9),(-.75,5.2),(.75,9.7),(-.75,13.9),(5.6,3.7),(10.2,2.7),(12.9,1.6)):
        valaisin(*kaava(e,s),1.2,13.)
    for e,s,v in ((6.6,2.3,20.),(9.,2.5,-20.),(12.9,4.9,80.)):
        x, d = kaava(e,s)
        penkki(Frame('Puiston penkit',x,d,kohta(x,d),RUUTU+v))
    paikat = [(-4.4,3.1,None,2),(-3.1,2.7,None,1),(-1.8,2.6,None,2),(-6.9,5.2,None,2),(-9.9,6.9,None,1)]
    for e,s,n in ((6.2,2.6,2),(7.6,3.2,2),(9.6,1.9,3),(10.6,3.1,1),(5.2,4.6,1),(5.1,6.2,2),(.2,6.7,2),(-.3,8.2,1),(.3,10.6,2),(-.2,12.6,3),(.2,14.6,1),(-.3,16.8,2),(1.6,2.8,3),(2.7,3.1,2),(13.6,2.6,2)):
        paikat.append((*kaava(e,s),None,n))
    väki('Väki puistossa',paikat,rng,.4)
    for e,s,turn,maali in ((-.24,3.1,90.,'Sininen'),(.24,6.2,-90.,'Valkoinen'),(-.24,10.4,90.,'Punainen'),(.24,13.2,-90.,'Hopea'),(-3.6,7.3,0.,'Keltainen'),(-6.,6.9,180.,'Punainen'),(7.2,9.8,0.,'Valkoinen'),(11.6,9.4,180.,'Vihreä')):
        x, d = kaava(e,s)
        auto(Frame('Autot kadulla',x,d,kohta(x,d)+.01,RUUTU+turn),.98,maali,rng)


# --- Boats -----------------------------------------------------------------------------------------

def puolileveys(t, b, perä=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42:
        return b/2*(perä+(1-perä)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.015,cos(((t-.42)/.58)**1.7*pi/2))


def laivanrunko(f, l, b, h, pohja, kylki, raita, laita, *, perä=.7, nousu=.3, keula=.06, n=11, ohut=False, kansi='Kansi'):
    """Lofted hull afloat at z = 0 with the bow at +x. The deck lies at .8 h."""
    tasot = ((.945,.09),(1.01,.74),(1.02,.8)) if ohut else ((.94,.09),(1.,.5),(1.02,.8))
    last = None
    for i in range(n+1):
        t = i/n
        w = puolileveys(t,b,perä)
        top = h*(1+nousu*((t-.42)/.58)**2*(1. if t > .42 else .45))
        kärki = keula*l*max(0.,(t-.7)/.3)**2
        half = [(0.,-.38*h),(.62*w,-.3*h),(.92*w,-.02*h),*((k*w,z*top) for k,z in tasot),(1.02*w,top),(.93*w,top),(.92*w,.8*top)]
        row = [[((t-.5)*l+kärki*max(0.,z/top),s*y,z) for y,z in half] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,row)):
                for j,m in enumerate((pohja,pohja,pohja,kylki,raita,kylki,laita,laita)):
                    face = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(face if k == 0 else face[::-1],m)
            f.face([last[0][8],row[0][8],row[1][8],last[1][8]],kansi)
        else:
            f.face([*row[0][:7],*row[1][:7][::-1]],kylki)
        last = row


def ruuturivi(f, x0, x1, n, b, z, w, h, lasi, karmi=None):
    """The same row of panes along both sides of a cabin of width b."""
    for s in (1,-1):
        a = f.child(turn=0. if s > 0 else 180.)
        for k in range(n):
            u = s*(x0+(x1-x0)*k/max(1,n-1))
            if karmi:
                taulu(a,u,-b/2-.005,z,w+.036,h+.036,karmi)
            taulu(a,u,-b/2-(.013 if karmi else .006),z,w,h,lasi if isinstance(lasi,str) else lasi[k%len(lasi)])


def kaide(f, points, h, r, mat='Valkoinen', väli_=.34):
    """A railing along points on a deck."""
    for o in (h,.55*h):
        f.line([(x,y,z+o) for x,y,z in points],r,mat,n=3)
    for (a,b,c),(p,q,s) in zip(points,points[1:]):
        n = max(1,round(hypot(p-a,q-b)/väli_))
        for k in range(n):
            t = k/n
            f.tube((a+(p-a)*t,b+(q-b)*t,c+(s-c)*t),(a+(p-a)*t,b+(q-b)*t,c+(s-c)*t+h),r,mat,n=3)


def höyrylaiva(f, l, rng):
    """The white passenger steamer: a wooden saloon with brass-framed windows, an awning over the after deck, a dark funnel and the flag at her stern."""
    b, h = .215*l, .105*l
    laivanrunko(f,l,b,h,'Tummanpunainen','Valkoinen','Lakka','Mahonki',perä=.55,nousu=.42,keula=.045,n=20,ohut=True,kansi='Kansi')
    for x in np.linspace(-.36*l,.3*l,11).tolist():                    # portholes
        for s in (-1,1):
            y = 1.012*puolileveys(x/l+.5,b,.55)+.004
            q = [(x+.011*l*cos(2*pi*k/9),s*y,.045*l+.011*l*sin(2*pi*k/9)) for k in range(9)]
            f.face(q if s < 0 else q[::-1],'Ikkuna 4')
    d = .8*h
    f.box(-.05*l,0.,d+.037*l,.6*l,.74*b,.074*l,'Mahonki')               # the saloon on the main deck
    ruuturivi(f,-.315*l,.215*l,12,.74*b,d+.043*l,.032*l,.036*l,('Ikkuna 5','Ikkuna 3','Ikkuna 5','Ikkuna 4'),'Valkoinen')
    g = f.child(.25*l,0.,0.,90.)
    for x in (-.2,.2):
        taulu(g,x*b,-.006,d+.043*l,.24*b,.036*l,'Ikkuna 5')
    f.box(-.055*l,0.,d+.081*l,.7*l,.98*b,.014*l,'Valkoinen')             # the boat deck
    taso(f,-.055*l,0.,d+.0885*l,.68*l,.92*b,'Kansi')
    z = d+.0885*l
    f.box(.165*l,0.,z+.034*l,.115*l,.5*b,.068*l,'Mahonki')               # wheelhouse
    ruuturivi(f,.125*l,.205*l,3,.5*b,z+.044*l,.026*l,.03*l,'Ikkuna 5','Lakka')
    g = f.child(.2225*l,0.,0.,90.)
    for x in (-.155,0.,.155):
        taulu(g,x*b,-.005,z+.044*l,.13*b,.03*l,'Ikkuna 5')
    f.box(.165*l,0.,z+.073*l,.14*l,.6*b,.01*l,'Valkoinen')
    f.box(-.02*l,0.,z+.022*l,.12*l,.42*b,.044*l,'Valkoinen')             # engine casing and funnel
    for s in (-1,1):
        f.lump(-.02*l+s*.035*l,-.24*b,z+.03*l,.012*l,.003*l,.012*l,'Messinki',n=8,bands=3)
    sorvi(f,[(z+.04*l,.031*l),(z+.055*l,.028*l),(z+.12*l,.0265*l)],'Musta',14,-.01*l)
    sorvi(f,[(z+.12*l,.0275*l),(z+.143*l,.0272*l)],'Punainen',14,-.01*l)
    sorvi(f,[(z+.143*l,.0265*l),(z+.176*l,.0258*l),(z+.18*l,.029*l),(z+.186*l,.029*l)],'Musta',14,-.01*l)
    f.tube((.022*l,0.,z+.04*l),(.022*l,0.,z+.15*l),.005*l,'Messinki',n=6)
    for x in (-.36,-.27,-.18,-.1):                                         # the awning over the after deck
        for s in (-1,1):
            f.tube((x*l,s*.44*b,z),(x*l,s*.44*b,z+.085*l),.0035*l,'Valkoinen',n=4)
    for k in range(9):
        x0, x1 = (-.385+.034*k)*l, (-.351+.034*k)*l
        for s in (-1,1):
            q = [(x0,0.,z+.1*l),(x1,0.,z+.1*l),(x1,s*.49*b,z+.084*l),(x0,s*.49*b,z+.084*l)]
            f.face(q if s < 0 else q[::-1],'Pellava' if k%2 else 'Valkoinen')
            q = [(x0,s*.49*b,z+.084*l),(x1,s*.49*b,z+.084*l),(x1,s*.49*b,z+.07*l),(x0,s*.49*b,z+.07*l)]
            f.face(q if s < 0 else q[::-1],'Valkoinen' if k%2 else 'Pellava')
    for s in (-1,1):
        kaide(f,[(-.4*l,s*.455*b,z),(.285*l,s*.455*b,z)],.034*l,.0022*l)
    kaide(f,[(-.4*l,-.455*b,z),(-.4*l,.455*b,z)],.034*l,.0022*l)
    kaide(f,[(.285*l,-.455*b,z),(.285*l,.455*b,z)],.034*l,.0022*l)
    for x,y in ((.09,-.3),(.09,.3)):                                       # lifebuoys and a boat on its chocks
        g = f.child(x*l,y*b,z+.03*l)
        g.line([(.016*l*cos(2*pi*k/10),0.,.016*l*sin(2*pi*k/10)) for k in range(11)],.005*l,'Punainen',n=5)
    laivanrunko(f.child(-.085*l,.3*b,z+.02*l),.13*l,.05*l,.026*l,'Valkoinen','Valkoinen','Lakka','Lakka',n=8)
    f.tube((.3*l,0.,d),(.29*l,0.,.42*l),.007*l,'Lakka',.004*l,7)          # the mast
    f.tube((.291*l,0.,.41*l),(.49*l,0.,1.4*h),.0018*l,'Köysi',n=3)
    f.tube((.291*l,0.,.41*l),(.0*l,0.,z+.17*l),.0018*l,'Köysi',n=3)
    f.lump(.29*l,0.,.424*l,.007*l,.007*l,.008*l,'Lampun valo',n=6,bands=3)
    f.lump(.2*l,-.32*b,z+.086*l,.006*l,.006*l,.007*l,'Vihreä valo',n=6,bands=3)
    f.tube((.44*l,-.12*b,1.27*h),(.415*l,-.36*b,1.*h),.006*l,'Rauta',n=5)
    f.tube((-.485*l,0.,.95*h),(-.52*l,0.,.27*l),.004*l,'Valkoinen',n=5)     # the flag at the stern
    p = f.p(-.52*l,0.,.27*l)
    siniristi(Frame('Höyrylaivan lippu',*paikallinen(p)),.105*l,'Lippu • höyrylaiva',14.)
    for k in range(17):                                                    # passengers
        x, y = rng.uniform(-.36,-.07) if k < 9 else rng.uniform(.06,.27) if k < 13 else rng.uniform(.3,.4), rng.choice((-.34,-.18,.1,.3))
        if .1 < x < .235 and abs(y) < .3:
            y = -.36
        henkilö(f.child(x*l,(y if x < .3 else .5*y)*b,z if x < .29 else 1.0*h*.86,rng.uniform(-50.,50.)),rng,.056*l)
    f.light('Höyrylaiva',(-.2*l,-.05*b,z+.07*l),12.,.15,'ffc884')
    f.light('Höyrylaiva',(.1*l,-1.1*b,.12*l),16.,.2,'ffc884',(0.,0.,.1*l))
    return f.p(-.01*l,0.,z+.186*l)


def soutuvene(f, l, rng, istujat=(), kylki='Tervapuu', airot=True):
    """A Finnish rowing boat: long, light and pointed at both ends."""
    b, h = .29*l, .115*l
    laivanrunko(f,l,b,h,'Tervapuu',kylki,'Lakka','Lakka',perä=.1,nousu=.62,keula=.055,n=13,kansi='Puu')
    for x in (-.3,-.05,.2):
        f.box(x*l,0.,.9*h,.055*l,.82*2*puolileveys(x+.5,b,.1),.014*l,'Laituripuu')
    for x,turn,takki,kädet,k in istujat:
        henkilö(f.child(x*l,0.,.42*h,turn),rng,k*l,takki,istuu=.1*l,kädet=kädet)
    if airot:
        for s in (-1,1):
            f.tube((-.05*l,s*.12*b,h+.075*l),(.02*l,s*1.55*b,.02*l),.0075*l,'Laituripuu',n=5)
            f.beam((.012*l,s*1.4*b,.04*l),(.03*l,s*1.82*b,-.02*l),.03*l,.008*l,'Valkoinen')


def kanootti(f, l, sävy, rng):
    """An open canoe with two paddlers."""
    b, h = .2*l, .085*l
    laivanrunko(f,l,b,h,sävy,sävy,'Lakka','Lakka',perä=.12,nousu=.8,keula=.03,n=13,kansi='Kansi')
    for x,s in ((-.26,1),(.18,-1)):
        q = f.child(x*l,0.,.35*h,90.)
        takki = rng.choice(('Oranssi','Keltainen','Punainen','Turkoosi'))
        henkilö(q,rng,.25*l,takki,istuu=.07*l,kädet=(s*.05*l,-.075*l,.145*l))
        f.tube((x*l+.07*l,-s*.02*l,.225*l),(x*l+.12*l,s*.135*l,.01*l),.0055*l,'Laituripuu',n=5)
        f.beam((x*l+.117*l,s*.125*l,.024*l),(x*l+.136*l,s*.175*l,-.045*l),.032*l,.006*l,'Laituripuu')


def moottorivene(f, l, rng, raita='Tummansininen'):
    """A small cabin cruiser."""
    b, h = .33*l, .16*l
    laivanrunko(f,l,b,h,'Tummansininen','Valkoinen',raita,'Valkoinen',perä=.88,nousu=.34,keula=.09,n=12)
    d = .8*h
    f.prism([(-.12*l,d),(.3*l,d),(.17*l,d+.13*l),(-.12*l,d+.14*l)],-.33*b,.66*b,'Valkoinen')
    f.prism([(-.1*l,d+.055*l),(.252*l,d+.055*l),(.187*l,d+.115*l),(-.1*l,d+.12*l)],-.336*b,.672*b,'Ohjaamolasi')
    f.box(-.02*l,0.,d+.15*l,.34*l,.7*b,.018*l,'Valkoinen')
    f.box(-.28*l,0.,d+.03*l,.24*l,.66*b,.05*l,'Kansi')
    f.box(-.38*l,0.,d+.06*l,.06*l,.62*b,.09*l,rng.choice(('Sininen','Pellava','Punainen')))
    f.tube((-.06*l,0.,d+.16*l),(-.1*l,0.,d+.33*l),.007*l,'Valkoinen',n=5)
    for s in (-1,1):
        f.line([((.1+.09*i)*l,-s*.42*b*cos(((.1+.09*i)/.58)**2*1.5),h*(1.02+.1*i)+.05*l) for i in range(5)],.005*l,'Teräs',n=4)
        for x in (-.3,0.):
            f.lump(x*l,s*.53*b,.55*h,.028*l,.028*l,.055*l,'Valkoinen',n=7,bands=4)


def purjevene(f, l, kylki, rng, pressu=None):
    """A yacht at her moorings, sail furled under a cover."""
    b, h = .27*l, .13*l
    laivanrunko(f,l,b,h,'Tummanpunainen',kylki,'Lakka' if kylki != 'Lakka' else 'Valkoinen','Lakka',perä=.55,nousu=.32,keula=.1,n=13)
    d = .8*h
    f.box(.04*l,0.,d+.035*l,.34*l,.52*b,.07*l,'Valkoinen')
    ruuturivi(f,-.07*l,.15*l,4,.52*b,d+.032*l,.045*l,.026*l,'Ikkuna 5')
    f.box(-.27*l,0.,d+.015*l,.24*l,.5*b,.03*l,'Puu')
    m, z = 1.24*l, d+.19*l
    f.tube((.1*l,0.,d),(.09*l,0.,m),.012*l,'Valkoinen',.007*l,7)
    f.tube((.09*l,0.,z),(-.36*l,0.,z+.02*l),.011*l,'Valkoinen',.008*l,6)
    f.tube((.06*l,0.,z+.026*l),(-.33*l,0.,z+.04*l),.026*l,pressu or rng.choice(('Pellava','Sininen','Punainen','Turkoosi')),.014*l,7)
    for a in ((.52*l,0.,1.32*h),(-.49*l,0.,1.05*h),(.07*l,-.5*b,h),(.07*l,.5*b,h)):
        f.tube((.09*l,0.,.98*m),a,.0032*l,'Köysi',n=3)
    f.box(.09*l,0.,.66*m,.012*l,.3*l,.008*l,'Valkoinen')


def kahvilavene(f, l, kylki, sävy, rng):
    """An old lake boat that serves coffee at the quay: a wooden wheelhouse forward and tables under an awning."""
    b, h = .27*l, .13*l
    laivanrunko(f,l,b,h,'Tervapuu',kylki,'Valkoinen' if kylki != 'Valkoinen' else 'Vihreä','Lakka',perä=.72,nousu=.4,keula=.05,n=15)
    d = .8*h
    f.box(.21*l,0.,d+.055*l,.17*l,.58*b,.11*l,'Mahonki')
    ruuturivi(f,.155*l,.265*l,3,.58*b,d+.068*l,.036*l,.045*l,'Ikkuna 5','Valkoinen')
    g = f.child(.295*l,0.,0.,90.)
    for x in (-.17,0.,.17):
        taulu(g,x*b,-.005,d+.068*l,.14*b,.045*l,'Ikkuna 5')
    f.box(.21*l,0.,d+.118*l,.21*l,.7*b,.014*l,'Valkoinen')
    f.tube((.17*l,0.,d+.12*l),(.165*l,0.,d+.22*l),.02*l,'Musta',n=8)
    n = 10
    for k in range(n):                                                     # the striped awning
        x0, x1 = (-.42+.052*k)*l, (-.42+.052*(k+1))*l
        mat = sävy if k%2 else 'Valkoinen'
        for s in (-1,1):
            q = [(x0,0.,d+.168*l),(x1,0.,d+.168*l),(x1,s*.52*b,d+.138*l),(x0,s*.52*b,d+.138*l)]
            f.face(q if s < 0 else q[::-1],mat)
            q = [(x0,s*.52*b,d+.138*l),(x1,s*.52*b,d+.138*l),(x1,s*.52*b,d+.118*l),(x0,s*.52*b,d+.118*l)]
            f.face(q if s < 0 else q[::-1],mat)
    for x in (-.4,-.23,-.06,.09):
        for s in (-1,1):
            f.tube((x*l,s*.46*b,d),(x*l,s*.46*b,d+.142*l),.005*l,'Valkoinen',n=4)
            f.lump(x*l+.04*l,s*.5*b,d+.112*l,.009*l,.009*l,.01*l,'Valonauha',n=5,bands=3)
    for x in (-.33,-.17,-.02):
        g = f.child(x*l,0.,d)
        g.box(0.,0.,.05*l,.06*l,.3*b,.008*l,'Puu')
        for s in (-1,1):
            g.box(0.,s*.3*b,.03*l,.08*l,.08*b,.05*l,'Puu')
            if rng.random() < .8:
                henkilö(g.child(rng.uniform(-.02,.02)*l,s*.3*b,0.,0. if s > 0 else 180.),rng,.17*l,istuu=.055*l)
    f.light('Kahvilavene',(-.15*l,0.,d+.11*l),9.,.12,'ffc27c')


def joutsen(f, k, nuori=False):
    """A whooper swan at rest on the water."""
    mat = 'Harmaa villa' if nuori else 'Valkoinen'
    f.lump(0.,0.,.07*k,.33*k,.15*k,.13*k,mat,n=16,bands=8)
    f.lump(-.1*k,0.,.15*k,.22*k,.13*k,.09*k,mat,n=14,bands=7)
    f.shape([(-.24*k,.07*k,.13*k),(-.24*k,-.07*k,.13*k),(-.45*k,0.,.19*k)],[(0,2,1)],mat)
    p = [(.24*k,0.,.1*k),(.31*k,0.,.24*k),(.28*k,0.,.4*k),(.3*k,0.,.53*k),(.36*k,0.,.58*k)]
    for i,(a,b) in enumerate(zip(p,p[1:])):
        f.tube(a,b,(.066-.009*i)*k,mat,(.057-.009*i)*k,n=7)
    f.lump(.37*k,0.,.585*k,.062*k,.042*k,.045*k,mat,n=8,bands=4)
    f.tube((.4*k,0.,.58*k),(.46*k,0.,.563*k),.026*k,'Keltainen',.017*k,n=6)
    f.tube((.455*k,0.,.565*k),(.5*k,0.,.555*k),.018*k,'Musta',.009*k,n=6)


def lokki(f, l, lentää=True, kallistus=0.):
    """A gull, gliding or at rest."""
    f.lump(0.,0.,0.,.2*l,.075*l,.068*l,'Valkoinen',n=7,bands=4)
    f.lump(.19*l,0.,.045*l,.06*l,.05*l,.05*l,'Valkoinen',n=6,bands=3)
    f.tube((.235*l,0.,.045*l),(.3*l,0.,.03*l),.016*l,'Keltainen',.004*l,n=4)
    f.shape([(-.15*l,.03*l,.01*l),(-.15*l,-.03*l,.01*l),(-.29*l,.045*l,.012*l),(-.29*l,-.045*l,.012*l)],[(0,2,3,1)],'Valkoinen')
    if lentää:
        for s in (-1,1):
            f.shape([(.07*l,0.,.03*l),(-.09*l,0.,.03*l),(.09*l,s*.3*l,(.13+kallistus*s)*l),(-.05*l,s*.3*l,(.13+kallistus*s)*l),(-.07*l,s*.64*l,(.05+2.*kallistus*s)*l)],[(0,1,3,2)[::s],(2,3,4)[::s]],'Hopea')
    else:
        f.lump(-.05*l,0.,.026*l,.17*l,.07*l,.055*l,'Hopea',n=7,bands=4)
        for s in (-1,1):
            f.tube((.01*l,s*.03*l,-.05*l),(.01*l,s*.03*l,-.15*l),.008*l,'Keltainen',n=3)


kulku = []                                   # boats under way: x, d, heading, length and the strength of the wake


def vesillä(f, x, d, turn, l, kuohu=0., syvä=0.):
    """A place on the water for a boat of length l."""
    if kuohu:
        kulku.append((x,d,turn,l,kuohu))
    return f.child(x,d,JÄRVI+.01-syvä,turn)


def veneet(rng):
    """Everything afloat, from the canoes in the foreground to the café boats at the quay."""
    f = Frame('Veneet')
    x, d, l = 5.1, -21.6, 8.
    piippu_ = höyrylaiva(vesillä(f,x,d,196.,l,.62,.012*l),l,rng)
    a, b, z = paikallinen(piippu_)
    bd.plume('Höyrylaiva',a,b,z-.02,2.9,mouth=.11,lean=.62,wide=.15,haze=.12,seed=4,paint=False)
    # Anglers in a rowing boat and paddlers.
    l = 3.1
    g = vesillä(f,5.2,-34.2,168.,l,.06)
    soutuvene(g,l,rng,((-.27,0.,'Vihreä',(.16,-.16,.5),.27),(.21,180.,'Oranssi',(-.12,-.2,.52),.27)),'Tervapuu',False)
    for x,s in ((-.27,-1),(.21,1)):
        g.line([(x*l,s*.2,.5),(x*l+.1,s*.95,.93),(x*l+.12,s*1.5,1.02)],.011,'Laituripuu',n=4)
        g.line([(x*l+.12,s*1.5,1.02),(x*l+.14,s*1.75,.5),(x*l+.15,s*1.86,.0)],.0045,'Valkoinen',n=3)
        g.lump(x*l+.15,s*1.86,.01,.035,.035,.045,'Punainen',n=6,bands=3)
    kanootti(vesillä(f,-1.7,-39.6,28.,3.2,.16),3.2,'Punainen',rng)
    kanootti(vesillä(f,1.8,-42.6,24.,3.2,.16),3.2,'Vihreä',rng)
    l = 2.9
    soutuvene(vesillä(f,8.6,-27.8,200.,l,.12),l,rng,((-.02,90.,'Punainen',(.0,-.26,.42),.27),(-.31,-90.,'Keltainen',None,.25)),'Valkoinen')
    # At the quay.
    def rannassa(u, v, turn=0.):
        return (*laiturilla(u,v),degrees(LAITURI)+turn)
    kahvilavene(vesillä(f,*rannassa(2.5,-.78),4.3),4.3,'Tervapuu','Punainen',rng)
    kahvilavene(vesillä(f,*rannassa(8.7,-.8,180.),4.5),4.5,'Valkoinen','Sininen',rng)
    moottorivene(vesillä(f,*rannassa(5.6,-1.1,-84.),2.),2.,rng,'Turkoosi')
    soutuvene(vesillä(f,*rannassa(-.4,-.52),2.),2.,rng,kylki='Punainen',airot=False)
    soutuvene(vesillä(f,.35,-1.7,-62.,2.),2.,rng,kylki='Valkoinen',airot=False)
    # On the right of the wide picture.
    a = degrees(atan2(-4.4,19.6))
    for i in range(7):
        t = 17.2+2.25*i
        x, d = t, -10.2-(t-16.4)*4.4/19.6
        l = rng.uniform(2.7,3.3)
        g = vesillä(f,x-.23*.5*l,d-.5*l-.2,a-90.,l)
        (purjevene(g,l,rng.choice(('Valkoinen','Tummansininen','Lakka')),rng) if i%3 != 1 else moottorivene(g,l,rng,rng.choice(('Punainen','Turkoosi'))))
    moottorivene(vesillä(f,16.8,-22.4,164.,2.7,.8),2.7,rng,'Punainen')
    l = 2.8
    soutuvene(vesillä(f,14.4,-31.6,20.,l,.12),l,rng,((-.02,90.,'Sininen',(.0,-.26,.42),.27),),'Lakka')
    # On the left of the wide picture.
    kanootti(vesillä(f,-13.6,-22.8,12.,2.9,.16),2.9,'Keltainen',rng)
    l = 2.7
    soutuvene(vesillä(f,-17.6,-29.,-160.,l,.12),l,rng,((-.02,90.,'Turkoosi',(.0,-.26,.42),.27),),'Punainen')
    moottorivene(vesillä(f,-11.4,-8.6,-150.,2.1,.7),2.1,rng,'Sininen')
    g = Frame('Joutsenet')
    for x,d,turn,k,nuori in ((3.9,-46.6,160.,1.25,False),(5.1,-47.5,170.,1.2,False),(5.7,-46.2,150.,.95,True),(6.4,-47.3,175.,.95,True),(-11.9,-33.8,20.,1.15,False),(-13.1,-34.6,8.,1.15,False)):
        joutsen(g.child(x,d,JÄRVI,turn),k,nuori)
    g = Frame('Lokit')
    for x,d,z,s in ((-2.4,-24.,4.6,1.),(-5.4,-19.,3.4,.95),(2.2,-29.,3.1,1.),(7.6,-15.,2.9,.9),(.4,-12.,2.2,.85),(9.4,-24.,4.4,1.),(-9.4,-16.,2.6,.9),(-15.,-20.,3.,1.),(15.6,-17.,3.2,1.),(19.4,-22.,4.,1.)):
        lokki(g.child(x,d,JÄRVI+z,rng.uniform(0.,360.)),.82*s,True,rng.uniform(-.14,.14))
    for u,v in ((.9,.16),(9.2,.16)):
        lokki(g.child(*laiturilla(u,v),.44,rng.uniform(0.,360.)),.6,False)


# --- The islet and the near shore --------------------------------------------------------------------

saaret = []                                  # x, d, half width, half depth
luoto_ = []                                  # the ground of the islet, for the things on it


def luoto(x0, d0, a, b, h, siemen, kummut=(), vihreä=.4, ruudukko=(96,56)):
    """A low rounded island of granite. Returns a function that gives a point on its ground."""
    n, m = ruudukko
    s, t = np.meshgrid(np.linspace(-1.4,1.4,n+1),np.linspace(-1.4,1.4,m+1),indexing='ij')
    v = np.arctan2(t,s)
    reuna = 1.+.1*np.sin(2*v+siemen)+.08*np.sin(3*v-1.7*siemen)+.06*np.sin(5*v+2.3*siemen)+.045*np.sin(8*v-siemen)+.035*np.sin(13*v+3*siemen)
    keho = 1.-(s*s+t*t)/reuna**2
    X, D = x0+a*s, d0+b*t
    k = max(.25,h)
    Z = h*np.maximum(keho,0.)**.5*(1.+.5*bd._fractal(X*.42/k+siemen,D*.5/k,3,4))
    for p,q,r,o in kummut:
        Z = Z+o*np.exp(-((s-p)**2+(t-q)**2)/(r*r))*np.clip(3.*keho,0.,1.)
    lohkeama = .07*np.sin(9.*Z/k+2.*bd._fractal(.5*X,.5*D,6,3))       # ledges in the granite
    Z = np.where(keho > 0.,Z+lohkeama*np.clip(4.*keho,0.,1.)*k,5.*h*keho)-.03
    grön = np.clip(vihreä+.6*bd._fractal(X*.5+siemen,D*.6,9,3)+.9*np.clip(keho-.3,0.,.6)-.9*np.exp(-np.maximum(0.,Z)/(.2*h+.03)),0.,1.)
    matto('Outer skerry',X,D,JÄRVI+Z,'Luoto',keho > -.5,Vihreä=grön,Märkä=np.exp(-(np.maximum(0.,Z)/(.05+.05*h))**2))
    saaret.append((x0,d0,a,b))

    def päällä(x, d):
        i, j = np.abs(X[:,0]-x).argmin(), np.abs(D[0]-d).argmin()
        return float(JÄRVI+Z[i,j]), float(keho[i,j])
    return päällä


def kivi_(f, x, d, z, r, rng, mat='Luoto'):
    """A boulder, flat on its underside."""
    f.lump(x,d,z+.22*r,r*rng.uniform(.8,1.2),r*rng.uniform(.7,1.),r*rng.uniform(.55,.8),mat,rng,n=9,bands=5)


def kaislat(f, x, d, w, l, n, h, rng, z=JÄRVI):
    """A bed of golden reeds: blades and dark heads."""
    for _ in range(n):
        a, q = rng.uniform(0.,6.283), sqrt(rng.random())
        p, o = x+w*q*cos(a), d+l*q*sin(a)
        k, kallistus, suunta = h*rng.uniform(.65,1.1), rng.uniform(.03,.22), rng.gauss(.4,.8)
        u, v = cos(suunta), sin(suunta)
        s = 'Kaisla %d'%rng.choice((1,2,3,3,4,4,5))
        b = .02*h+.008
        f.face([(p-b*v,o+b*u,z-.05),(p+b*v,o-b*u,z-.05),(p+kallistus*k*u,o+kallistus*k*v,z+k)],s)
        f.face([(p+b*v,o-b*u,z-.05),(p-b*v,o+b*u,z-.05),(p+kallistus*k*u,o+kallistus*k*v,z+k)],s)
        if rng.random() < .28:
            e = p+kallistus*k*u, o+kallistus*k*v
            f.lump(e[0],e[1],z+k,.022*h+.008,.022*h+.008,.09*h,'Kaisla 0',n=5,bands=3)


def sauna(f, rng):
    """The red sauna hut with white corners, a porch and a stone chimney."""
    b, l, e, r = 2.5, 1.9, 1.12, .82
    f.box(0.,0.,-.08,b+.1,l+.1,.44,'Laiturikivi')
    for i,(g,m,sees) in enumerate(sivut(f,b,l)):
        g.face([(-.5*m,0.,.1),(.5*m,0.,.1),(.5*m,0.,e),*([(0.,0.,e+r)] if i%2 else []),(-.5*m,0.,e)],'Punamulta')
        if not sees or i == 2:
            continue
        for k in range(int(m/.16)):          # battens
            u = -.5*m+.12+.16*k
            if abs(u) < .5*m-.1:
                g.box(u,-.008,.5*e+.06,.03,.02,e-.12,'Punamulta')
        for s in (-1,1):
            g.box(s*(.5*m-.045),-.016,.5*e+.05,.12,.05,e-.1,'Valkoinen lauta')
        if i == 0:
            g.box(-.5,-.03,.62,.62,.06,1.04,'Valkoinen lauta')
            taulu(g,-.5,-.064,.6,.5,.94,'Vihreä')
            taulu(g,-.5,-.072,.82,.3,.34,'Ikkuna 5')
            ikkuna(g,.42,.72,.5,.46,rng,'Valkoinen lauta',2,lasi='Ikkuna 5')
        else:
            ikkuna(g,0.,.74,.42,.44,rng,'Valkoinen lauta',2,lasi='Ikkuna 4')
            ikkuna(g,0.,e+.26,.24,.24,rng,'Valkoinen lauta',1,lasi='Ikkuna 1')
    harjakatto(f.child(0.,0.,0.,90.),l,e,r,-.5*b-.18,.5*b+.18,'Pelti musta',.2,.06)
    for s in (-1,1):
        for q in (-1,1):
            f.beam((s*(.5*b+.19),q*(.5*l+.2),e-.13),(s*(.5*b+.19),0.,e+r+.0),.07,.12,'Valkoinen lauta')
    f.box(.55,.22,e+r+.02,.34,.34,.86,'Laiturikivi')
    f.box(.55,.22,e+r+.46,.42,.42,.08,'Laiturikivi')
    g = f.child(-.3,-.5*l-.5,0.)             # the porch
    g.box(0.,0.,.106,2.2,1.,.08,'Laituripuu')
    g.box(0.,-.62,-.014,1.1,.3,.08,'Laituripuu')
    for s in (-1,1):
        g.tube((s*1.02,-.42,.1),(s*1.02,-.42,1.06),.035,'Valkoinen lauta',n=6)
    levy(g,[(-1.16,-.62,1.02),(1.16,-.62,1.02),(1.16,.5,1.24),(-1.16,.5,1.24)],.05,'Pelti musta')
    penkki(g.child(.62,.24,.14),.7)
    g.lump(-.96,-.5,.92,.05,.05,.07,'Valonauha',n=7,bands=4)
    f.light('Sauna',(-.4,-1.35,.8),24.,.18,'ffb868')
    return f.p(.55,.22,e+r+.5)


def laituri_(nimi, a, b, w, z0, rng, askel=.24):
    """A plank jetty on piles from a to b."""
    m = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame(nimi,a[0],a[1],z0,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    for s in (-1,1):
        f.box(.5*m,s*.36*w,-.07,m,.08,.1,'Paalu')
    n = round(m/askel)
    for k in range(n):
        f.box(m*(k+.5)/n,rng.uniform(-.015,.015),rng.uniform(-.004,.004),m/n-.022,w,.045,'Harmaa puu' if k%4 == 1 else 'Laituripuu')
    k = max(1,round(m/1.6))
    for i in range(k+1):
        for s in (-1,1):
            f.tube((m*i/k+(.08 if i == 0 else -.08 if i == k else 0.),s*.52*w,JÄRVI-z0-.5),(m*i/k+(.08 if i == 0 else -.08 if i == k else 0.),s*.52*w,.16 if i%2 else .3),.055,'Paalu',n=7)
    return f, m


def saunasaari(rng):
    """The rocky islet with birches, a rowan, pines and the sauna."""
    x0, d0, a, b = -3.7,-29.2,5.2,3.1
    maa_ = luoto(x0,d0,a,b,.74,2.3,((-.25,.15,.5,.34),(.45,.2,.4,.2)),.42,(130,80))
    luoto_.append(maa_)
    f = Frame('Saaren kivet')
    for x,d,r in ((-8.2,-30.6,.42),(-7.6,-31.4,.3),(-6.2,-32.1,.36),(-.2,-31.6,.44),(.8,-30.6,.34),(1.4,-29.2,.4),(-4.6,-32.5,.28),(-1.6,-32.4,.3),(-8.7,-28.6,.34),(.4,-27.4,.36),(-5.6,-31.,.3)):
        kivi_(f,x,d,JÄRVI-.06,r,rng)
    x, d = -2.5,-28.9
    z = max(maa_(x+i*1.,d+j*.8)[0] for i in (-1,0,1) for j in (-1,0,1))-.1
    g = Frame('Sauna',x,d,z,-8.)
    p = paikallinen(sauna(g,rng))
    bd.plume('Sauna',p[0],p[1],p[2]-.02,4.4,mouth=.12,lean=.5,wide=.14,haze=.1,seed=7,paint=False)
    # The jetty with a rowing boat, a ladder and a bather.
    a_, b_ = (-1.6,-30.6), (1.9,-33.6)
    f, m = laituri_('Saaren laituri',a_,b_,.86,JÄRVI+.36,rng)
    # Hooded copper lamps on the timber piles framing the way back from the lake.
    for u,v,h in ((.08,.447,.3),(m/3,-.447,.16),(2*m/3,.447,.3),(m-.08,-.447,.16)):
        lyhty = f.child(u,v,h)
        sorvi(lyhty,[(-.03,.066),(.035,.07),(.055,.05)],'Messinki',8)
        sorvi(lyhty,[(.05,.049),(.181,.059)],'Lampun valo',8)
        sorvi(lyhty,[(.177,.086),(.204,.088),(.26,.032)],'Messinki',8)
        lyhty.light('Sauna',(0.,-.12 if v > 0 else .12,.09),1.36,.072,'ffac54')
    for u,v in ((-6.9,-29.),(-5.6,-28.),(.5,-28.3)):
        f_ = Frame('Koivujen valot',u,v,maa_(u,v)[0])
        f_.light('Sauna',(.12,-.46,.16),8.5,.25,'ffba5b',(0.,.08,2.4))
    for s in (-1,1):
        f.tube((m-.3,.36+s*.09-.02,.42),(m-.3,.36+s*.09-.02,-.6),.018,'Valkoinen',n=5)
    henkilö(f.child(m-.75,-.1,.03,140.),rng,.82,'Pellava')
    henkilö(f.child(m-1.7,.12,.03,-20.),rng,.8,'Punainen',istuu=.02)
    f.box(m-2.4,-.24,.14,.18,.18,.22,'Lakka')
    q = Frame('Uimari',3.1,-32.7,JÄRVI)
    q.lump(0.,0.,.1,.075,.08,.095,'Iho',n=8,bands=4)
    q.lump(0.,.015,.135,.08,.08,.075,'Punainen',n=8,bands=4)
    q.lump(.0,.08,-.02,.17,.1,.07,'Iho',n=8,bands=4)
    kulku.append((3.1,-32.7,20.,.7,.35))
    l = 2.5
    v = Frame('Saaren vene')
    soutuvene(vesillä(v,-2.35,-33.1,-40.,l),l,rng,kylki='Sininen',airot=False)
    # Trees and bushes.
    for x,d,h,suku in ((-6.9,-29.,4.3,'Koivu'),(-5.6,-28.,4.7,'Koivu'),(-7.6,-27.9,3.6,'Koivu'),(-4.6,-27.1,4.2,'Koivu'),(.5,-28.3,3.9,'Koivu'),(-.5,-27.2,4.4,'Koivu')):
        koivu(x,d,h,rng,suku,maa_(x,d)[0],'Crown clusters • saaren koivut',32,54,(.24,.4))
    rungot, latvat = Frame('Rungot saarella'), Frame('Pine foliage • saari')
    for x,d,h in ((-6.2,-26.9,3.9),(-3.3,-26.8,3.4)):
        mänty(rungot,latvat,x,d,maa_(x,d)[0]-.03,h,2,rng,11,lähellä=True)
    for x,d,h,r,suku in ((-4.75,-30.4,1.7,.62,'Pihlaja'),(.95,-29.5,1.2,.5,'Pihlaja')):
        lehtipuu(x,d,h,r,rng,suku,11,'Crown clusters • saaren pihlajat',maa_(x,d)[0],True)
    f = Frame('Bank scrub • saaren varvut')
    for _ in range(90):
        x, d = x0+a*rng.uniform(-.85,.85), d0+b*rng.uniform(-.8,.7)
        z, k = maa_(x,d)
        if k > .22 and not (-4.3 < x < -.6 and d < -27.6):
            r = rng.uniform(.1,.24)
            f.spray(x,d,z+.05,r,r,.7*r,rng.choice(('Pihlaja 2','Vaahtera 2','Koivu 3','Mänty 3','Lehmus 2','Kuusi 3')),rng,5)
    f = Frame('Bank scrub • saaren kaislat')
    for x,d,w,l,n,h in ((-8.7,-30.2,.5,.5,46,.8),(-7.2,-32.3,.7,.35,58,.8),(1.8,-28.,.45,.5,42,.75),(-3.7,-33.,.6,.25,40,.65)):
        kaislat(f,x,d,w,l,n,h,rng)


def rantaviiva(x):
    """The line of the near shore: d of the water's edge at x."""
    x = np.asarray(x,float)
    return -67.5+18.6*pehmeä((-x-4.6)/5.)+19.*pehmeä((x-6.)/7.)+.5*np.sin(1.1*x)+.3*np.sin(2.7*x+1.)


lähiviiva = [(x,float(rantaviiva(x))) for x in np.linspace(-34.,34.,137).tolist()]+[(34.,-95.),(-34.,-95.)]


def lähiranta(rng):
    """The Kuokkala shore in the lower corners: granite, moss, reeds, birches, a rowan and a jetty with two anglers."""
    xs, ds = np.linspace(-25.,25.,190), np.linspace(-74.,-44.,96)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    inn = etäisyys(lähiviiva,X,D)
    ru = bd._fractal(.5*X,.5*D,12,4)
    Z = np.where(inn > 0.,.95*(1.-np.exp(-np.maximum(0.,inn)/3.2))*(1.+.5*ru)+.12*np.minimum(1.,np.maximum(0.,inn)/.5),.45*inn)-.02
    grön = np.clip(.5+.7*bd._fractal(.45*X+3.,.5*D,17,3)-1.1*np.exp(-np.maximum(0.,inn)/.8),0.,1.)
    matto('Outer skerry',X,D,JÄRVI+Z,'Lähiranta',inn > -1.4,Vihreä=grön,Märkä=np.exp(-(np.maximum(0.,Z)/.1)**2))
    def maa_(x, d):
        i, j = np.abs(xs-x).argmin(), np.abs(ds-d).argmin()
        return float(JÄRVI+Z[i,j])
    f = Frame('Rannan kivet')
    for x,o,r in ((-9.6,.2,.5),(-10.9,-.3,.38),(-12.6,.3,.62),(-15.,-.2,.5),(-17.4,.2,.7),(-20.,0.,.55),(8.9,.1,.55),(9.9,-.5,.36),(11.2,.2,.7),(12.9,-.3,.5),(15.,.2,.66),(18.2,.1,.6),(21.,-.2,.7),(-8.4,-.4,.34)):
        d = float(rantaviiva(x))-o
        kivi_(f,x,d,maa_(x,d)-.12*r,r,rng,'Lähiranta')
    f, m = laituri_('Kalastajan laituri',(-9.,-51.4),(-4.7,-46.2),.98,JÄRVI+.42,rng)
    for t,s,takki,k,v in ((m-.4,.2,'Sininen',.92,0.),(m-1.5,-.3,'Keltainen',.88,-60.)):
        g = f.child(t,s,.03,90.+v)
        henkilö(g,rng,k,takki,kädet=(.02,-.24*k,.56*k),pipo=True)
        g.line([(.02,-.2*k,.53*k),(.05,-.95,1.05),(.08,-1.75,1.34)],.013,'Laituripuu',n=4)
        g.line([(.08,-1.75,1.34),(.1,-2.1,.5),(.11,-2.25,JÄRVI*0.-.4)],.005,'Valkoinen',n=3)
        g.lump(.11,-2.25,-.41,.04,.04,.05,'Punainen',n=6,bands=3)
    f.box(m-2.3,.16,.14,.24,.2,.24,'Sininen')
    sorvi(f,[(.02,.1),(.24,.13)],'Vihreä',9,m-2.7,-.2)
    # Birches at both edges, a rowan with its berries and small spruces.
    for x,d,h in ((-14.2,-54.4,6.6),(-16.4,-56.2,7.2),(-19.2,-54.6,6.4),(-12.2,-57.6,5.6),(12.8,-55.6,6.2),(15.4,-54.2,6.9),(18.2,-55.4,6.5),(21.,-54.6,6.8)):
        koivu(x,d,h,rng,'Koivu',maa_(x,d),'Crown clusters • lähirannan koivut',36,64,(.2,.35))
    for x,d,h,r in ((9.7,-55.8,2.6,.95),(-10.9,-56.2,2.2,.8)):
        lehtipuu(x,d,h,r,rng,'Pihlaja',15,'Crown clusters • lähirannan pihlajat',maa_(x,d),True,.26)
        g = Frame('Crown clusters • marjat',x,d,maa_(x,d))
        for _ in range(26):
            a, v = rng.uniform(0.,6.28), rng.uniform(-.5,.9)
            q = r*sqrt(1.-v*v)
            for j in range(4):
                g.lump(.9*q*cos(a)+rng.uniform(-.06,.06),.9*q*sin(a)+rng.uniform(-.06,.06),h*(.62+.24*v)+rng.uniform(-.05,.05),.036,.036,.036,'Marja',n=5,bands=3)
    f = Frame('Bank scrub • lähiranta')
    for _ in range(170):
        x = rng.choice((-1,1))*rng.uniform(9.,22.)
        d = float(rantaviiva(x))-rng.uniform(.6,6.5)
        r = rng.uniform(.14,.34)
        f.spray(x,d,maa_(x,d)+.06,r,r,.75*r,rng.choice(('Pihlaja 2','Vaahtera 2','Koivu 3','Mänty 3','Lehmus 2','Kuusi 3','Koivu 2')),rng,6)
    f = Frame('Bank scrub • kaislat')
    for x,o,w,l,n,h in ((-10.9,-.9,1.1,.5,130,1.3),(-13.4,-.8,1.3,.55,130,1.35),(-16.6,-.8,1.4,.5,110,1.3),(-20.,-.8,1.5,.5,110,1.3),(9.4,-.9,1.,.5,130,1.25),(12.2,-.8,1.3,.5,140,1.35),(15.8,-.8,1.4,.5,110,1.3),(19.6,-.8,1.5,.5,110,1.3),(-8.4,-.7,.6,.4,60,1.05)):
        d = float(rantaviiva(x))-o
        kaislat(f,x,d,w,l,n,h,rng)


def länsiranta(rng):
    """Stones, reeds, small jetties and a boathouse along the natural shore of the town."""
    f, g = Frame('Rannan kivet'), Frame('Bank scrub • kaislat')
    viiva = [q for q in luonnonranta if -30. < q[0] < -6.4]
    for (a,b),(p,q) in zip(viiva,viiva[1:]):
        m = hypot(p-a,q-b)
        nx, nd = (q-b)/m, -(p-a)/m             # out over the water
        for _ in range(max(1,round(1.6*m))):
            t, o = rng.random(), rng.uniform(-.35,.4)
            r = rng.uniform(.09,.26)
            kivi_(f,a+(p-a)*t+o*nx,b+(q-b)*t+o*nd,JÄRVI-.05 if o > 0. else float(ranta(a+(p-a)*t+o*nx,b+(q-b)*t+o*nd))-.04,r,rng,'Lähiranta')
    for x,d,w,n in ((-8.6,5.3,.7,46),(-10.9,6.6,.9,60),(-13.6,6.7,1.1,70),(-17.6,6.6,1.2,70),(-19.6,6.9,.9,50),(-23.4,6.5,1.2,70),(-27.4,5.7,1.2,60)):
        kaislat(g,x,d,w,.32,n,.62,rng)
    for x,d,l in ((-15.6,7.2,2.6),(-21.6,7.4,2.8)):
        laituri_('Länsirannan laiturit',(x,d),(x+.25,d-l),.5,JÄRVI+.3,rng)
        v = Frame('Länsirannan veneet')
        soutuvene(vesillä(v,x+.85,d-1.5,84.,1.9),1.9,rng,kylki='Punainen',airot=False)
        soutuvene(vesillä(v,x-.45,d-1.7,96.,1.9),1.9,rng,kylki='Valkoinen',airot=False)
    x, d = -18.7, 7.3
    f = Frame('Venevaja',x,d,JÄRVI+.05,4.)
    b, l, e, r = 1.5, 1.9, .95, .6
    f.box(0.,0.,.2,b+.07,l+.07,.4,'Laiturikivi')
    for i,(g,m,sees) in enumerate(sivut(f,b,l)):
        g.face([(-.5*m,0.,.3),(.5*m,0.,.3),(.5*m,0.,e+.3),*([(0.,0.,e+.3+r)] if i%2 == 0 else []),(-.5*m,0.,e+.3)],'Punamulta')
        if sees and i == 0:
            g.box(0.,-.02,.72,.96,.05,.86,'Valkoinen lauta')
            for s in (-1,1):
                taulu(g,s*.22,-.05,.72,.4,.78,'Harmaa puu')
        for s in (-1,1):
            g.box(s*(.5*m-.04),-.012,.5*e+.3,.09,.04,e,'Valkoinen lauta')
    harjakatto(f,b,e+.3,r,-.5*l-.1,.5*l+.1,'Pelti musta',.1)


# --- Water -----------------------------------------------------------------------------------------

def vedenpinta():
    """The colour of the lake: deep blue, brown over the shallows, with lanes of wind, fallen leaves, wakes and the path of the low sun."""
    tree = material('Fjord').node_tree
    g = bd._Graph(material('Fjord'))
    link = tree.links.new
    bs = g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .017
    for slot,value in (('Roughness',.1),('Metallic',.3),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('12436f')
    ramp.color_ramp.elements[1].color = color('24719f')
    out = ramp.outputs[0]
    for label,tone in (('Matala','7c8a5e'),('Tuuli','8fbdd6')):
        out = g.blend(attribuutti(g,label),out,color(tone))
    lehti = g.math('MULTIPLY',attribuutti(g,'Lehdet'),väli(g,g.noise(7.5,2.,(1.,1.,.2)),.66,.7))
    out = g.blend(lehti,out,color('e5b23c'))
    link(out,bs.inputs['Base Color'])
    path = g.node('MixRGB',0.,attribuutti(g,'Ilta'),attribuutti(g,'Aamu'))
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.45,'evening':1.2,'dusk':.14}.get(phase,0.)),frame)
    link(g.math('MULTIPLY',path.outputs[0],väli(g,g.noise(1.,2.8,(3.9,3.9,1.)),.5,.68)),bs.inputs['Emission Strength'])
    vaahto = attribuutti(g,'Vaahto')
    share = g.math('MAXIMUM',väli(g,g.math('ADD',g.math('MULTIPLY',vaahto,1.45),väli(g,g.noise(1.,2.8,(2.6,2.6,1.)),.22,.62)),1.1,1.5),
                   väli(g,g.math('ADD',g.math('MULTIPLY',vaahto,1.6),väli(g,g.noise(1.,2.8,(7.5,7.5,1.)),.25,.5)),1.35,1.75))
    white = g.node('BsdfDiffuse',color('eef5f5'))
    link(g.node('MixShader',share,bs.outputs[0],white.outputs[0]).outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def vesi():
    """The lake as one sheet from below the picture to the shore of the town."""
    vedenpinta()
    ds = np.concatenate((np.arange(-73.,-20.,.42),np.arange(-20.,9.4,.34)))
    n = 176
    D = np.broadcast_to(ds,(n,ds.size))
    X = lens.x+np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+2.4 for d in ds])
    maalla = etäisyys(maaraja,X,D)
    luonto = np.where(X < .6,-maalla,9.)
    for x,d,a,b in saaret:
        r = np.hypot((X-x)/a,(D-d)/b)
        np.minimum(luonto,(r-1.)*.5*(min(a,3.*b)+b),out=luonto)
    np.minimum(luonto,-etäisyys(lähiviiva,X,D),out=luonto)
    tyyni = np.interp(D,(-73.,-30.,9.),(1.,.8,.5))
    Z = tyyni*(.009*np.sin(.7*X+2.9*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.847*X-4.6*D+.5*np.cos(1.413*X-.841*D)))
    vaahto = np.zeros(X.shape)
    for x,d,turn,l,kuohu in kulku:
        c, s = cos(radians(turn)), sin(radians(turn))
        eteen, sivu = (X-x)*c+(D-d)*s, np.abs((D-d)*c-(X-x)*s)
        taa = np.maximum(0.,-eteen-.3*l)
        haara = np.exp(-((sivu-.11*l-.22*(taa+.3*l))/(.1+.03*taa))**2)*np.exp(-taa/(.95*l))*(eteen < .42*l)
        vana = np.exp(-(sivu/(.05+.09*l+.1*taa))**2)*np.exp(-taa/(1.1*l))*(eteen < -.36*l)
        vaahto = np.maximum(vaahto,kuohu*np.maximum(.8*haara,vana))
    vaahto = np.maximum(vaahto,.42*np.exp(-((np.abs(luonto-.04)+.14*bd._fractal(1.1*X,1.1*D,44,4))/.13)**2))
    Z = Z+.02*vaahto
    kaistat = bd._fractal(.09*X+.02*D,.27*D-.09*X,49,4)
    tuuli = np.clip(.02+.62*pehmeä(.42+2.5*kaistat)*np.interp(D,(-60.,-30.,8.),(.35,.7,1.)),0.,.72)
    näkyvä = X*np.array([lens.scale(d,JÄRVI) for d in ds])
    valotie = {label: np.exp(-((näkyvä-at)/(.7+.02*np.maximum(0.,8.-D)))**2)*np.interp(D,(-60.,-30.,-10.,6.),(0.,.12,.4,.8)) for label,at in (('Ilta',sunset),('Aamu',sunrise))}
    lehdet = np.clip(np.exp(-np.maximum(0.,luonto-.1)/1.6)*(.55+1.6*bd._fractal(.5*X,.5*D,71,3)),0.,1.)
    matto('Jyväsjärvi',X,D,JÄRVI+Z,'Fjord',maalla < .8,Vaahto=np.clip(vaahto,0.,1.3),Matala=np.clip(.8*np.exp(-np.maximum(0.,luonto)/1.5),0.,1.),Tuuli=tuuli,Lehdet=lehdet,**valotie)


# --- The distance ------------------------------------------------------------------------------------

def järvi_kaukana(nimi, d0, t0, d1, t1, vasen, oikea, usva, kimallus=1., sävy='9db6c8'):
    """A lake between two wooded shores, from row t0 at depth d0 to row t1 at depth d1."""
    bd.water(nimi,near=d0,far=d1,level=lens.at(0.,t0,d0)[1],top=t1,left=vasen,right=oikea,deep=sävy,haze=(usva,usva+.1),sky=.5,glitter=kimallus)


def kaukaisuus(rng):
    """Suburbs and woods behind the ridge, Tuomiojärvi, the hill Laajavuori with its runs and its jump, and then forest and lakes up to a flat horizon."""
    bd.air(evening='b7a7bd',day='abc6e2',dawn='bfaac2')
    r0 = bd.hills('Kortepohja',[(-31,.4),(-22,.36),(-14.8,.3),(-12.8,.25),(-10.,.2),(-6.4,.25),(-5.,.7),(-1.,.8),(3.,.72),(6.,.5),(9.,.42),(13.,.46),(18.,.6),(22.,.8),(31.,.9)],70.,.462,haze=.1,woods=('3c5030','b08a34'),canopy=.1,seed=3,lights=40,detail=.8,skirt=2.2)
    järvi_kaukana('Tuomiojärvi',74.,.4595,90.,.4305,-31.,31.,.05,4.)
    r1 = bd.hills('Laajavuori',[(-31,.7),(-25,.95),(-20,.6),(-15.5,.62),(-11.6,1.2),(-8.9,1.85),(-6.6,2.),(-4.6,1.4),(-2.4,.8),(-.4,.42),(2.2,.14),(4.,.05),(17.,.04),(19.5,.2),(23.,.5),(27.,.4),(31.,.6)],92.,.4315,haze=.15,woods=('2f4730','8f7a34'),canopy=.07,seed=11,lights=24,detail=.85)
    r2 = bd.hills('Palokka',[(-31,.6),(-24,.8),(-17,.55),(-11,.7),(-5,.6),(-.5,.62),(2.4,.7),(4.6,.34),(6.6,.1),(8.6,.14),(10.6,.42),(13.,.62),(15.4,.3),(17.4,.12),(19.6,.4),(24.,.8),(31.,.7)],112.,.431,haze=.24,woods=('2f4b3e','66703a'),canopy=.05,seed=17,detail=.65,lights=(26,3.,21.))
    järvi_kaukana('Alvajärvi',117.,.428,131.,.4145,-31.,31.,.18,2.)
    r3 = bd.hills('Kanavuori',[(-31,.35),(-23,.5),(-16,.2),(-9,.42),(-2.5,.3),(1.,.36),(4.,.1),(6.8,.3),(9.6,.42),(12.6,.12),(15.6,.12),(18.4,.42),(24.,.2),(31.,.46)],134.,.415,haze=.38,woods=('37554d','5f7250'),canopy=.03,seed=23,detail=.55)
    järvi_kaukana('Kaukainen järvi',140.,.4125,156.,.4045,-31.,31.,.3,1.5)
    bd.hills('Tikkakoski',[(-31,.24),(-22,.1),(-12,.28),(-5,.1),(1.,.24),(6.,.05),(11.,.22),(16.,.3),(20.,.06),(26.,.2),(31.,.26)],160.,.4048,haze=.52,woods=('46635f','65796a'),canopy=.02,seed=29,detail=.5)
    bd.hills('Taivaanranta',[(-31,.14),(-15,.2),(0.,.12),(8.,.2),(16.,.14),(24.,.22),(31.,.14)],190.,.4022,haze=.66,woods=('58727a','738482'),canopy=.012,seed=31,detail=.5)
    # Ski runs, pale with autumn grass, and the jump on the crest.
    b = city_parts()
    pale, varjo = bd._pale('b5a164'), bd._pale('b99f66')
    for u0,u1,w,t1 in ((-8.9,-9.8,.13,.78),(-8.1,-8.35,.18,.84),(-7.3,-6.95,.14,.8),(-5.6,-4.75,.12,.7)):
        q = []
        for i in range(11):
            t = .03+(t1-.03)*i/10
            u = u0+(u1-u0)*t+.12*sin(4.*t+u0)
            q.append([r1.slope(u+s*w*(.6+.6*t),t) for s in (-1,1)])
        for (a,c),(e,f_) in zip(q,q[1:]):
            b.add([(x,d-.35,z+.03) for x,d,z in (a,c,f_,e)],[(0,1,2,3)],pale)
    x, d, z = r1.crest(-6.7)
    k = 1./lens.scale(d,z)
    betoni, puna = bd._pale('ece6dc'), bd._pale('b4523e')
    def kohta_(u, v, o=0.):
        return x+u*k, d-.6+o*k, z-.05+v*k
    # The tower of the jump leans out over its inrun.
    def nauha(points, w, mat):
        for (u0,v0),(u1,v1) in zip(points,points[1:]):
            b.add([kohta_(u0,v0-w),kohta_(u1,v1-w),kohta_(u1,v1),kohta_(u0,v0)],[(0,1,2,3)],mat)
            b.add([kohta_(u0,v0),kohta_(u1,v1),kohta_(u1,v1,.12),kohta_(u0,v0,.12)],[(0,1,2,3)],betoni)
    nauha([(.4,.86),(.29,.7),(.1,.48),(-.12,.29),(-.34,.17),(-.52,.14)],.055,betoni)
    for u,v,w in ((.39,.84,.045),(.12,.46,.035),(-.3,.15,.03)):
        b.add([kohta_(u-w,-.12),kohta_(u+w,-.12),kohta_(u+w,v),kohta_(u-w,v)],[(0,1,2,3)],betoni)
    b.add([kohta_(.3,.83),kohta_(.5,.83),kohta_(.5,.98),kohta_(.3,.98)],[(0,1,2,3)],betoni)
    b.add([kohta_(.27,.98),kohta_(.53,.98),kohta_(.53,1.02),kohta_(.27,1.02)],[(0,1,2,3)],puna)
    b.add([kohta_(.33,.87,-.02),kohta_(.47,.87,-.02),kohta_(.47,.94,-.02),kohta_(.33,.94,-.02)],[(0,1,2,3)],bd._lantern())
    bd.veil(b,.2)
    b.draw('Valley • Laajavuoren hyppyrimäki',0,0,0).visible_shadow = False
    # Three blocks of flats on the far shore, below the hill.
    for u,h,w,tone in ((-10.9,.5,.24,'d3cbbd'),(-10.2,.5,.24,'d3cbbd'),(-9.5,.5,.24,'d3cbbd')):
        x, d, z = r1.slope(u,.9)
        k = 1./lens.scale(d,z)
        bd.put(bd.skyscraper(h*k,w*k,.2*k,style='slab',crown='flat',tone=tone,pitch=.06*k,storey=.05*k,podium=False),'Kortepohjan talo %.1f'%u,x,d-1.6,z-.02*k,rng.uniform(-.2,.2),haze=.26,paint=True)


# --- Everything in its place ---------------------------------------------------------------------

group('10  •  Harju')
maanpinnat()
portaat(Random(11))
vesilinna(Random(12))
finish()
group('11  •  Kaupunginkirkko')
kirkko(Random(13))
finish()
group('12  •  Kaupunki')
kaupungintalo(Random(14))
kaupunki(Random(15))
yliopisto(Random(16))
huvilat(Random(17))
finish()
group('13  •  Satama')
tanssisali(Random(18))
ralli(Random(19))
rantakatu(Random(20))
silta(Random(21))
finish()
group('14  •  Ruska')
puisto(Random(22))
metsä(Random(23))
finish()
group('15  •  Saunasaari')
saunasaari(Random(24))
lähiranta(Random(25))
länsiranta(Random(28))
finish()
group('16  •  Jyväsjärvi')
veneet(Random(26))
finish()
vesi()
finish()
group('17  •  Järvien maa')
kaukaisuus(Random(27))
haze(['Maa','Torni','Näkötasanne','Männynrunko','Tuohi','Runko',*('%s %d'%(suku,i) for suku in ('Mänty','Kuusi') for i in range(7))],20.,60.,.14)
finish()
for ob in sc.objects:                         # the glowing lanterns mirror in the lake, the lights inside them leave no spots
    if ob.type == 'LIGHT' and ob.name.split('.')[0] in ('Katuvalo','Siltavalo','Sauna','Höyrylaiva','Kahvilavene','Tanssisali'):
        ob.visible_glossy = False
