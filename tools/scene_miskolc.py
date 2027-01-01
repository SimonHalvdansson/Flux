"""Miskolc on a golden October afternoon, seen from the Bükk mountains. The camera looks east (bearing 95 degrees) over the lake Hámori and down the valley of the Szinva.

True order from left to right: the forest railway on the north shore (in front), the cone of the Tokaj hill (88 degrees, 56 km off), the Avas hill with its lookout tower
(92 degrees), the Palace Hotel of Lillafüred at the end of the lake, and the castle of Diósgyőr (97 degrees). The castle is drawn nearer and larger, the Tokaj hill stands a little
farther left than in life so that the hotel does not hide it, and the waterfall of the Szinva and the limestone cliffs have moved to this side of the hill.
Drawn from memory: the fronts of the hotel, the course of the railway and its viaduct, the cliffs with the cave, the castle and everything in the valley behind it.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from city_kit import city_bond, city_pantiles, city_parts
from country_homes import Frame, finish
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 13., 3.9
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
bd.air(evening='b3a3bd',day='a9c5e4',dawn='bda9c4')
VÖLGY, VÉGE, TETŐ = 8., 84., .409            # the floor of the valley recedes from here to there, where it meets this row of the frame
SÍK = 1.95                                   # its level behind the hotel. The lake lies at nought
völgytalp = lens.recede(VÖLGY,SÍK,VÉGE,TETŐ)
KERT = 0., 4.9                               # the middle of the round garden terraces
R0, R1, R2 = 6.9, 8.55, 10.3                 # the forecourt of the hotel, the hanging garden, the walk on the dam
Z0, Z1, Z2 = 2.45, 1.5, .5                   # and their levels
PARTFOK = -31., 30.                          # from where to where they reach, in degrees
FESTETT = 44.                                # everything beyond is painted on the sky

# --- Materials -------------------------------------------------------------------------------


def szín(név, világos, sötét, érdes=.78, méret=(2.4,2.6,2.9), domb=.011, fém=0.):
    return surface(név,világos,érdes,fém,(sötét,méret,domb))


def napszak(név, tónus, erő, értékek):
    """Let a surface glow by the hour. értékek holds the strength from dawn to night."""
    bs = material(név).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tónus)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',erő*értékek[('dawn','day','evening','dusk','night').index(phase)],frame)


for név,világos,sötét in (
        ('Vakolat','f6e6c6','dfc9a0'), ('Vakolat árnyék','e6cfa4','c9ae80'), ('Homokkő','d9c8a8','b9a583'), ('Járda','cfc2ac','ada08b'), ('Murva','d3bd99','b09a77'),
        ('Fa világos','b98a5a','8d6239'), ('Fa barna','7d4f31','55331f'), ('Fa sötét','4f3424','342117'), ('Deszka','a98a66','7f6448'), ('Cölöp','5d4a3b','40322a'), ('Zsindely','6f4a38','4c3127'),
        ('Bükktörzs','a9a093','7b7268'), ('Fenyőtörzs','6e4a37','4a3127'), ('Vas','34363b','222428'), ('Sövény','42613a','2c4529'),
        ('Sín','8b8580','6b6662'), ('Zúzott kő','a39a8e','7d756b')):
    szín(név,világos,sötét)
for név,tónus in (
        ('Fehér','fbf8f1'), ('Piros','c8321f'), ('Bordó','8a2a26'), ('Kék','2c5f9e'), ('Sötétkék','26395c'), ('Világoskék','83b4d0'), ('Zöld','2f7050'), ('Sötétzöld','23483a'), ('Fekete','292a2f'), ('Sárga','f0bd3a'),
        ('Narancs','e8742c'), ('Türkiz','419c98'), ('Rózsaszín','df8098'), ('Lila','8b6fae'), ('Bőr','dfa584'), ('Barna bőr','9b6b4a'), ('Barna haj','46342b'), ('Szőke haj','cfae70'), ('Farmer','435a80'), ('Szürke gyapjú','85868c'),
        ('Lenvászon','e4d8c1'), ('Kötél','c9b48c'), ('Olajzöld','6c7243'), ('Rozsda','a8512c')):
    surface(név,tónus,.52)
surface('Acél','c3cad0',.28,.7)
surface('Arany','e0ab46',.3,.65)
surface('Lámpafény','ffdca2',.3,glow=6.5)
surface('Meleg fény','ffc27a',.3,glow=3.6)
city_bond(szín('Szürke kő','b9b2a6','8f877b',.84),True,course=.13)
city_bond(szín('Terméskő','c0b6a5','938976',.86),True,course=.17)
city_bond(szín('Viaduktkő','cfc1a9','a39480',.86),True,course=.19)
city_pantiles('Cserép','bf4a2e','86301f',rib=.105,course=.075)
city_pantiles('Cserép régi','a8452f','74301f',rib=.12,course=.08)

ablakok = []
for i,(alap,árnyék,tónus,erő) in enumerate((
        ('44606e','2a3f4b','8c6446',.02), ('55707c','31444f','c78747',.05), ('3e5663','27353f','ffc065',.6),
        ('4a4e57','25272d','ffbe73',1.5), ('57504f','2c2a2f','f3a052',1.2), ('62605f','2f2f35','ffd292',1.9))):
    ablakok.append('Ablak %d'%i)
    surface(ablakok[-1],alap,.2,.18,(árnyék,(5.,5.,2.),.001))
    napszak(ablakok[-1],tónus,erő,(.4,.02,.24,.95,1.05))
surface('Mélység','2b2521',.9)
surface('Árkád fény','6b5238',.8,texture=('4c3826',(3.,3.,3.),.004))
napszak('Árkád fény','ffb563',1.1,(.4,.0,.2,.95,1.05))

lombok = {
    'Réz': ('54230f','7a3414','a34c1b','c16627','d87f38','e79c54','f1ba7a'),
    'Narancs': ('6f3210','9a4a13','c4661b','dd8127','ec9e3e','f4b963','f9d391'),
    'Arany': ('6d5215','98741d','c39728','deb337','efcb54','f7de80','fcebad'),
    'Bor': ('46131a','681b22','8e2828','ac3a2d','c55539','d77851','e79f7a'),
    'Zöld': ('2c3f20','41592a','5a7332','758c40','93a653','aebc6d','c9d18f'),
    'Fenyő': ('10241c','173024','203f2e','2d5239','3f6748','58805c','759a74'),
    'Bokor': ('3c3f1d','59572a','7d6f33','a5853a','c29d49','d6b86c','e8d497'),
    'Nád': ('6e6032','8d7a3e','ab9449','c4ac5a','d8c378','e6d698','f0e4ba')}
for faj,tónusok in lombok.items():
    for i,tónus in enumerate(tónusok):
        foliage('%s %d'%(faj,i),tónus,(tónusok[max(0,i-1)],(9.,9.,9.),.02))
for i,tónus in enumerate(('8d5fb0','b98ad0','e7a3bd','f2d1d8','f0c63f','e8823a','f6efe2')):
    surface('Virág %d'%i,tónus,.6)


def üveg(rng, meleg=False):
    return ablakok[rng.choice((0,1,2,3,3,4,5,5) if meleg else (0,0,1,1,2,2,3,3,4,5))]


def mező(g, név):
    return g.node('Attribute',attribute_name=név).outputs['Fac']


def sáv(g, v, a, b):
    return g.node('MapRange',v,a,b,0.,1.).outputs[0]


def talajszín():
    """Leaf litter, grass, gravel and scree in one material. The mesh says what lies where."""
    g = bd._Graph(surface('Talaj','8d6a3c',.9))
    avar = g.blend(sáv(g,g.noise(1.1,4.),.34,.66),color('5c3a1f'),color('8f5b29'))
    avar = g.blend(g.math('MULTIPLY',sáv(g,g.noise(7.,3.),.5,.64),.85),avar,color('bd8436'))
    avar = g.blend(g.math('MULTIPLY',sáv(g,g.noise(5.,3.,(1.,1.3,1.)),.56,.7),.6),avar,color('4d4a24'))
    fű = g.blend(sáv(g,g.noise(.9,4.),.36,.64),color('5f7433'),color('8c9a48'))
    fű = g.blend(g.math('MULTIPLY',sáv(g,g.noise(8.,2.),.57,.67),.75),fű,color('dba33c'))
    ki = g.blend(mező(g,'Fű'),avar,fű)
    kő = g.blend(sáv(g,g.noise(2.2,4.),.38,.62),color('8f877c'),color('c5baa9'))
    ki = g.blend(mező(g,'Kő'),ki,kő)
    ki = g.blend(mező(g,'Út'),ki,g.blend(sáv(g,g.noise(3.,3.),.3,.7),color('bba380'),color('d9c5a2')))
    g.set(g.bs.inputs['Base Color'],ki)


def szikla(név, kő, árnyék, okker, moha):
    """Pale limestone in beds, with rusty stains, cracks and moss. The mesh says where it is green (Moha), wet (Vizes) and hollow (Üreg)."""
    g = bd._Graph(surface(név,kő,.88))
    k = g.blend(sáv(g,g.noise(1.3,5.,(1.,1.,2.6)),.36,.64),color(árnyék),color(kő))
    k = g.blend(g.math('MULTIPLY',sáv(g,g.noise(.55,4.,(1.,1.,.45)),.5,.68),.7),k,color(okker))
    k = g.blend(g.math('MULTIPLY',sáv(g,g.noise(2.6,4.,(1.4,1.4,.16)),.56,.7),.55),k,color('6f675d'))
    k = g.blend(g.math('MULTIPLY',sáv(g,g.noise(4.4,3.),.58,.68),.6),k,color('f0e7d6'))
    m = g.blend(sáv(g,g.noise(2.4,4.),.36,.62),color(moha),color('757c36'))
    m = g.blend(g.math('MULTIPLY',sáv(g,g.noise(7.,2.),.58,.68),.7),m,color('cf8f39'))
    rész = sáv(g,g.math('ADD',mező(g,'Moha'),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(3.4,6.),.5),1.5)),.44,.62)
    ki = g.blend(rész,k,m)
    ki = g.blend(g.math('MULTIPLY',mező(g,'Vizes'),.75),ki,color('3a3a33'))
    ki = g.blend(mező(g,'Üreg'),ki,color('241d19'))
    g.set(g.bs.inputs['Base Color'],ki)
    b = g.node('Bump',.5,.06)
    g.set(b.inputs['Height'],g.noise(2.3,6.,(1.,1.,2.4)))
    g.set(g.bs.inputs['Normal'],b.outputs[0])


talajszín()
szikla('Mészkő','e2d8c4','a2968a','cda470','40562a')

# --- Plan ------------------------------------------------------------------------------------


def görbe(pontok, n=8, zárt=False):
    """A smooth line through points on the plan."""
    p, ki = list(pontok), []
    m = len(p)
    for i in range(m if zárt else m-1):
        a, b, c, e = (p[(i+k)%m] if zárt else p[min(m-1,max(0,i+k))] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            ki.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return ki if zárt else ki+[tuple(p[-1])]


class Vonal:
    """A way on the plan, measured in metres."""
    def __init__(self, pontok, n=14):
        self.p = np.array(görbe(pontok,n))
        self.s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))))
        self.hossz = float(self.s[-1])

    def hol(self, s):
        """Position and direction after s metres."""
        a, b, m = (np.array([np.interp(s+o,self.s,self.p[:,i]) for i in (0,1)]) for o in (-.08,.08,0.))
        t = (b-a)/max(1e-9,np.hypot(*(b-a)))
        return float(m[0]), float(m[1]), float(t[0]), float(t[1])

    def mellett(self, s, o):
        """A point o metres to the right of the way."""
        x, d, a, b = self.hol(s)
        return x+o*b, d-o*a


def lágy(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def szakasztáv(p, x, d):
    """For one tree or building, project onto all the segments at once."""
    a, b = p[:-1].T
    u, v = (p[1:] - p[:-1]).T
    t = ((x-a)*u+(d-b)*v)/np.maximum(1e-9,u*u+v*v)
    k = np.clip(t,0.,1.)
    return np.hypot(x-a-k*u,d-b-k*v), t


def távol(vonal, X, D, zárt=True):
    """Distance of points from a line, positive inside a closed one. Works on arrays."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    if X.ndim == D.ndim == 0:
        p = np.asarray(vonal+vonal[:1] if zárt else vonal,float)
        best = szakasztáv(p,X,D)[0].min()
        if not zárt:
            return best
        a, b = p[:-1].T
        x, d = p[1:].T
        cross = (b > D) != (d > D)
        # Only edges that straddle the ray enter the parity test. They
        # cannot be horizontal, even at a repeated vertex.
        hit = a[cross]+(D-b[cross])*(x-a)[cross]/(d-b)[cross]
        return best if np.count_nonzero(X < hit)%2 else -best
    best, benne = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(vonal,vonal[1:]+(vonal[:1] if zárt else [])):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/max(1e-9,u*u+v*v),0.,1.)
        np.minimum(best,np.hypot(X-a-t*u,D-b-t*v),out=best)
        if zárt and b != q:
            benne ^= ((b > D) != (q > D)) & (X < a+(D-b)*u/v)
    return np.where(benne,best,-best) if zárt else best


def köríven(r, fok):
    """A point of the round gardens: r metres from their middle, fok degrees to the right of the axis."""
    a = radians(fok)
    return KERT[0]+r*sin(a), KERT[1]-r*cos(a)


bal_part = görbe([(-6.,-76.),(-6.1,-67.),(-6.4,-60.5),(-7.4,-55.),(-9.,-49.5),(-10.2,-43.5),(-10.4,-37.5),(-11.4,-33.),(-14.4,-30.),(-18.4,-27.4),(-21.6,-23.),(-21.4,-17.6),(-18.4,-12.6),(-14.6,-9.4),(-10.9,-8.),(-8.3,-7.),(-6.7,-5.6)],6)
gát_part = [köríven(R2,v) for v in np.linspace(*PARTFOK,24).tolist()]
jobb_part = görbe([(5.9,-3.5),(6.7,-2.95),(7.7,-3.1),(8.8,-4.2),(9.9,-6.6),(12.2,-9.2),(15.2,-10.9),(18.4,-12.3),(21.6,-14.6),(23.6,-18.4),(22.6,-23.),(18.6,-27.),(14.2,-31.),(11.,-36.6),(8.9,-42.6),(7.,-48.4),(6.1,-54.),(6.2,-60.),(6.5,-67.),(6.6,-76.)],6)
tópart = bal_part+gát_part+jobb_part
SZIKLAFAL = Vonal([(4.7,-3.2),(5.3,-3.05),(6.1,-2.3),(7.3,-1.95),(8.7,-2.5),(9.8,-4.1),(11.2,-6.2),(13.6,-7.9),(16.6,-9.1),(20.,-10.2),(23.6,-12.4),(28.,-15.4)])
ALAGÚTFAL = Vonal([(-13.4,-6.6),(-11.,-6.3),(-9.,-5.85),(-7.7,-5.2),(-6.7,-4.9),(-5.5,-4.75),(-4.75,-4.),(-4.25,-2.5),(-3.7,-1.2)])
VÁGÁNY = Vonal([(-5.3,.6),(-5.45,-2.2),(-5.98,-4.9),(-7.2,-7.8),(-9.1,-10.6),(-11.6,-13.3),(-14.8,-15.3),(-18.6,-16.6),(-23.,-17.4),(-30.,-17.8)])
KAPU = 5.6                                  # metres along the track to the mouth of the tunnel
PÁLYA = 3.2                                  # level of the rails
BEVÁGÁS = [VÁGÁNY.hol(KAPU+.5+.8*i)[:2] for i in range(33)]
SÉTA = Vonal([(9.5,-7.6),(11.9,-10.3),(15.,-12.1),(18.2,-13.5),(21.4,-15.8),(24.6,-19.6)])      # not a road: the edge of the walk below the cliffs

halmok = [(-34.,-22.,14.,24.,11.),(-23.5,.5,9.5,11.,7.9),(-14.4,6.5,6.6,7.,3.2),(-9.4,-.2,2.6,3.2,2.2),(-28.,27.,13.,9.,6.),(8.8,.2,3.1,2.6,2.3),(16.6,-3.6,5.,4.6,3.4),(22.,-7.,5.,5.,4.),(27.,9.,10.,9.,6.),(29.,29.,12.5,9.,5.),(33.,-36.,13.,18.,6.)]
VÁR = 7.75, 24.                               # the castle of Diósgyőr
_mély = np.linspace(-95.,VÉGE,2400)
_talp = np.array([np.interp(d,(-40.,-22.,-12.,-5.,VÖLGY),(.6,.8,1.4,SÍK,SÍK)) if d < VÖLGY else völgytalp(float(d)) for d in _mély])


def táj(x, d):
    """The hills and the floor of the valley as they would be without the lake. Works on arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    h = np.interp(d,_mély,_talp)
    for a,b,p,q,k in halmok:
        h = h+k*np.exp(-((x-a)/p)**2-((d-b)/q)**2)
    k = np.exp(-(((x+6.6)/2.5)**2+((d+2.5)/2.8)**2)**2)                              # the knoll with the tunnel
    h = h+np.maximum(0.,1.9+4.*k-h)*lágy(k/.1)
    return h+1.15*np.exp(-(((x-VÁR[0])/3.7)**2+((d-VÁR[1])/3.2)**2)**2)


def talaj(x, d):
    """The ground: banks that fall to the lake, a level walk below the cliffs, the hill of the hotel."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    rög = .1*bd._fractal(.5*x,.5*d,5,3)*(1.-lágy((d-7.)/3.))-.07*lágy((d-8.)/2.)       # the town lays its own floor
    h = t = táj(x,d)+rög
    r, fok = np.hypot(x-KERT[0],d-KERT[1]), np.degrees(np.arctan2(x-KERT[0],KERT[1]-d))
    h = h+(Z0-.03-h)*(1.-lágy((r-5.6)/2.4))*np.where(d < 6.,1.,1.-lágy((d-6.)/2.6))
    q = -távol(tópart,x,d)
    meredek = np.interp(d,(-46.,-26.),(.34,1.25))
    part = .22+meredek*np.maximum(0.,q)
    h = np.where(q > 0.,-np.log(np.exp(-2.6*h)+np.exp(-2.6*part))/2.6,np.maximum(-1.1,.22+1.6*q))
    for fal,z in ((SZIKLAFAL,.42),(ALAGÚTFAL,-.6)):
        c = fal_mögött(fal,x,d)
        közel = (np.abs(c) < 9.)
        h = np.where(közel & (c > -.2),z+(t-z)*lágy((c-1.5)/.35),h)
        if z > 0.:
            h = np.where((c <= -.2) & (c > -2.6) & (q > 0.),np.minimum(h,np.minimum(z,.22+1.2*np.maximum(0.,q))),h)
    pálya = távol(BEVÁGÁS,x,d,False)          # the line has a cutting of its own on the far bank
    h = np.where((x < -7.) & (q > 0.),np.minimum(h,2.94+1.5*np.maximum(0.,pálya-1.05)),h)
    kert = (fok > PARTFOK[0]) & (fok < PARTFOK[1]) & (r > R0-.5) & (r < R2)
    return np.where(kert,-.9,h)


def fal_mögött(fal, x, d):
    """Metres behind a wall of rock, negative in front of it. Points past its ends count as far away."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    if x.ndim == d.ndim == 0:
        p = fal.p
        e, t = szakasztáv(p,x,d)
        i = e.argmin()
        if (i == 0 and t[i] < -.02) or (i == len(p)-2 and t[i] > 1.02):
            return -99.
        a, b = p[i]
        u, v = p[i+1]-p[i]
        return e[i] if (d-b)*u > (x-a)*v else -e[i]
    best, side = np.full(x.shape,1e9), np.full(x.shape,-99.)
    p = fal.p
    for i in range(len(p)-1):
        (a,b),(u,v) = p[i], p[i+1]-p[i]
        m = u*u+v*v
        t = ((x-a)*u+(d-b)*v)/m
        k = np.clip(t,0.,1.)
        e = np.hypot(x-a-k*u,d-b-k*v)
        jel = (d-b)*u-(x-a)*v                 # positive to the left of the way, which is inland
        nearer = e < best
        out = ((i == 0) & (t < -.02)) | ((i == len(p)-2) & (t > 1.02))
        side = np.where(nearer,np.where(out,-99.,np.where(jel > 0.,e,-e)),side)
        best = np.where(nearer,e,best)
    return side


def hol(x, d):
    return float(talaj(x,d))

# --- Building blocks -------------------------------------------------------------------------

def helyi(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def látszik(f, n=(0.,-1.,0.), at=(0.,0.,0.), ráhagyás=9.):
    """Whether a surface with this local normal can face the camera on one of the tabs."""
    x, d, z = helyi(f.p(*at))
    a, b, c = helyi(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > -ráhagyás


def tábla(f, x, d, z, w, h, mat):
    """An upright panel that faces -d, centred at z."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def eszterga(f, szintek, mat, n=8, x=0., d=0., fázis=None, teteje=True):
    """Stack regular polygons given as (height, radius)."""
    fázis = pi/n if fázis is None else fázis
    kör = [(cos(fázis+2*pi*i/n),sin(fázis+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in szintek for u,v in kör],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(szintek)-1) for i in range(n)]
            +([tuple(range(n*len(szintek)-n,n*len(szintek)))] if teteje else []),mat)


def lemez(f, pontok, vastag, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in pontok]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*vastag
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def nyereg(f, b, e, r, d0, d1, mat, ki=.08, vastag=.05):
    """Gable roof over a house of width b, its ridge running inland from d0 to d1."""
    k = 1.+2*ki/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0.,d1,e+r),(0.,d0,e+r)]
        lemez(f,p if s > 0 else p[::-1],vastag,mat)


def oldalak(f, b, l):
    """The four fronts of a b by l house as (frame, length, seen). Each faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,b),(90.,b*.5,0.,l),(180.,0.,l*.5,b),(-90.,-b*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, látszik(g)


def ív(x, z, w, h, n=8):
    """The outline of a round-headed opening, w wide and h high above its sill, anticlockwise."""
    r = .5*w
    return [(x-r,z),(x+r,z)]+[(x+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def ablak(f, x, z, w, h, rng, keret='Szürke kő', meleg=False, d=0., íves=False, osztás=True, fény=None):
    """Two white casements in a frame of grey stone, centred at z. No bar stands at a quarter, a half or three quarters of a pane."""
    y = d-.036
    lámpa = fény or üveg(rng,meleg)
    if íves:
        f.prism(ív(x,z-.5*h-.05,w+.1,h+.1,7),d-.03,.03,keret)
        f.face([(u,y,v) for u,v in ív(x,z-.5*h,w,h,7)],'Fehér')
        r = .5*w-.03
        for s in (-1,1):
            kör = [(x+s*(.012+(r-.012)*sin(.5*pi*i/4)),z+.5*h-.5*w+r*cos(.5*pi*i/4)) for i in range(5)]
            p = [(x+s*.012,z-.5*h+.03)]+kör+[(x+s*r,z-.5*h+.03)]
            f.face([(u,y-.008,v) for u,v in (p if s < 0 else p[::-1])],lámpa)
    else:
        f.box(x,d-.015,z,w+.1,.03,h+.1,keret)
        for s in (-1,1):
            tábla(f,x+s*(w*.25+.006),y,z,w*.5-.018,h-.01,lámpa)
        tábla(f,x,y+.003,z,w,h,'Fehér')
    if osztás:
        tábla(f,x,y-.014,z+.17*h,w,.018,'Fehér')
    f.box(x,d-.034,z-.5*h-.06,w+.14,.075,.03,keret)


def boltsor(f, n, w, z0, z1, vastag, köz, magas, mat, fedél=None, belül='Mélység', mély=.5, osztás=8, hátul=False, talp=None):
    """An arcade of n bays of width w along x from the middle, piers köz wide, arches magas high above z0. talp carries the piers on downwards."""
    x0 = -.5*n*w
    talp = z0 if talp is None else talp
    r = .5*(w-köz)
    kör = [(r*cos(pi*i/osztás),r*sin(pi*i/osztás)) for i in range(osztás+1)]
    v = z0+magas-r
    for i in range(n):
        c = x0+(i+.5)*w
        for y,irány in ((-.5*vastag,1),)+(((.5*vastag,-1),) if hátul else ()):
            jobb = [(c+.5*w,talp),(c+.5*w,z1),(c,z1)]+[(c+p,v+q) for p,q in kör[osztás//2::-1]]+[(c+r,talp)]
            bal = [(2*c-a,b) for a,b in jobb][::-1]
            for p in (jobb,bal):
                f.face([(a,y,b) for a,b in (p if irány > 0 else p[::-1])],mat)
        for (p,q),(s,t) in zip(kör,kör[1:]):    # the soffit
            f.face([(c+p,-.5*vastag,v+q),(c+s,-.5*vastag,v+t),(c+s,.5*vastag,v+t),(c+p,.5*vastag,v+q)],mat)
        for s in (-1,1):
            f.face([(c+s*r,-.5*vastag*s,talp),(c+s*r,.5*vastag*s,talp),(c+s*r,.5*vastag*s,v),(c+s*r,-.5*vastag*s,v)],mat)
        if belül:
            tábla(f,c,.5*vastag+mély,.5*(z0+z1),w,z1-z0,belül)
        if fedél:                              # the keystones and the springers
            f.box(c,-.5*vastag-.02,v+r+.045,.09,.05,.13,fedél)
            for s in (-1,1):
                f.box(c+s*(r+.02),-.5*vastag-.012,v-.02,.07,.04,.05,fedél)


def korlát(f, pontok, h, mat='Homokkő', k=.16, r=.025):
    """A stone balustrade along (x, d, z) points."""
    for (a,b,c),(p,q,s) in zip(pontok,pontok[1:]):
        m = hypot(p-a,q-b)
        if m < .02:
            continue
        g = f.child(a,b,0.,degrees(atan2(q-b,p-a)))
        lejt = (s-c)/m
        for z,w,t in ((.035,.13,.07),(h-.03,.14,.06)):
            g.shape([(x,y,c+lejt*x+z+o) for x in (0.,m) for y in (-.5*w,.5*w) for o in (-.5*t,.5*t)],[(0,4,5,1),(3,7,6,2),(1,5,7,3),(0,2,6,4)],mat)
        n = max(1,round(m/k))
        for i in range(n):
            x = m*(i+.5)/n
            z = c+lejt*x
            g.tube((x,0.,z+.06),(x,0.,z+.45*h),r,mat,1.45*r,5)
            g.tube((x,0.,z+.45*h),(x,0.,z+h-.05),1.45*r,mat,.8*r,5)


def rács(f, pontok, h, r=.012, mat='Vas', köz=.6, sorok=(1.,.55)):
    """A light railing along points."""
    for o in sorok:
        f.line([(x,y,z+o*h) for x,y,z in pontok],r,mat,n=3)
    for (a,b,c),(p,q,s) in zip(pontok,pontok[1:]):
        n = max(1,round(hypot(p-a,q-b)/köz))
        for k in range(n):
            t = k/n
            f.tube((a+(p-a)*t,b+(q-b)*t,c+(s-c)*t),(a+(p-a)*t,b+(q-b)*t,c+(s-c)*t+h),r*1.2,mat,n=4)


def lámpa(x, d, z, h=1.2, watt=0., név='Lámpák'):
    """An old lantern on a cast-iron post."""
    f = Frame(név,x,d,z)
    eszterga(f,[(-.05,.05*h),(.1*h,.045*h),(.12*h,.024*h),(.78*h,.015*h)],'Vas',7)
    eszterga(f,[(.78*h,.03*h),(.9*h,.066*h)],'Lámpafény',6,teteje=False)
    eszterga(f,[(.9*h,.08*h),(.955*h,.05*h),(1.*h,.012*h)],'Vas',6)
    if watt:
        f.light('Lámpa',(0.,-.12*h,.84*h),watt,.1,'ffc27c')


ruhák = ('Piros','Kék','Sárga','Zöld','Narancs','Türkiz','Farmer','Sötétkék','Szürke gyapjú','Bordó','Lenvászon','Világoskék','Rózsaszín','Lila','Olajzöld','Rozsda')


def ember(f, rng, h=.4):
    """A walker for the middle distance, dressed for October."""
    h *= rng.uniform(.86,1.06)
    kabát = rng.choice(ruhák)
    láb, bőr = rng.choice(('Farmer','Farmer','Fekete','Szürke gyapjú','Sötétkék')), rng.choice(('Bőr','Bőr','Bőr','Barna bőr'))
    lép = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*lép,0.),(s*.045*h,0.,.47*h),.045*h,láb,.056*h,n=4)
        f.tube((s*.115*h,0.,.77*h),(s*.15*h,-s*lép,.45*h),.034*h,kabát,n=4)
    f.tube((0.,0.,.41*h),(0.,0.,.81*h),.108*h,kabát,.12*h,n=6)
    f.lump(0.,0.,.905*h,.066*h,.07*h,.085*h,bőr,n=6)
    f.tube((0.,.01*h,.925*h),(0.,.01*h,1.01*h),.077*h,rng.choice(('Barna haj','Barna haj','Szőke haj','Piros','Sötétkék','Sárga','Fehér')),.045*h,n=6)


def alak(f, rng, h=.8, kabát=None, ül=None, kéz=None, sapka=True, fogás=None):
    """Someone in the foreground, standing or on a seat of the given height. kéz is a point both hands reach for."""
    h *= rng.uniform(.95,1.05)
    kabát = kabát or rng.choice(ruhák)
    láb, bőr = rng.choice(('Farmer','Farmer','Sötétkék','Fekete')), rng.choice(('Bőr','Bőr','Bőr','Barna bőr'))
    o = 0. if ül is None else ül-.47*h
    for s in (-1,1):
        if ül is None:
            f.tube((s*.05*h,s*.03*h,.03*h),(s*.043*h,0.,.47*h),.034*h,láb,.05*h,n=6)
            f.box(s*.05*h,s*.03*h-.025*h,.016*h,.05*h,.1*h,.032*h,'Fekete')
        else:
            f.tube((s*.05*h,.02*h,ül+.05*h),(s*.06*h,-.22*h,ül+.05*h),.045*h,láb,n=6)
            f.tube((s*.06*h,-.22*h,ül+.05*h),(s*.06*h,-.24*h,ül-.18*h),.036*h,láb,n=6)
        m = kéz or (s*.14*h,-.08*h,.5*h+o)
        könyök = (s*.15*h,-.04*h if kéz is None else .3*m[1],.6*h+o)
        f.tube((s*.115*h,0.,.77*h+o),könyök,.034*h,kabát,n=5)
        tenyér = (m[0]+s*(.02*h if fogás is None else fogás),m[1],m[2])
        f.tube(könyök,tenyér,.027*h,kabát,.024*h,n=5)
        f.lump(*tenyér,.024*h,.024*h,.024*h,bőr,n=6)
    f.tube((0.,0.,.44*h+o),(0.,0.,.58*h+o),.095*h,kabát,.09*h,n=8)
    f.tube((0.,0.,.57*h+o),(0.,0.,.79*h+o),.088*h,kabát,.12*h,n=8)
    f.tube((0.,0.,.79*h+o),(0.,0.,.83*h+o),.12*h,kabát,.05*h,n=8)
    f.lump(0.,-.004*h,.9*h+o,.058*h,.064*h,.078*h,bőr,n=8,bands=4)
    if sapka and rng.random() < .4:
        t = rng.choice(('Piros','Sárga','Sötétkék','Zöld','Fehér'))
        f.tube((0.,.008*h,.925*h+o),(0.,.008*h,.975*h+o),.07*h,t,.062*h,n=8)
        f.tube((0.,.008*h,.975*h+o),(0.,.008*h,1.01*h+o),.062*h,t,.02*h,n=8)
    else:
        f.lump(0.,.016*h,.925*h+o,.064*h,.066*h,.072*h,rng.choice(('Barna haj','Barna haj','Szőke haj')),n=8,bands=4)


def népség(név, helyek, rng, h=.4):
    """Couples and small groups around (x, d, z or None, how many)."""
    f = Frame(név)
    for x,d,z,n in helyek:
        irány = rng.uniform(0.,360.)
        for i in range(n):
            a, q = 6.283*i/n+rng.uniform(-.4,.4), 0. if n == 1 else (.33+.06*n)*h
            p, o = x+q*cos(a), d+q*sin(a)
            ember(f.child(p,o,hol(p,o) if z is None else z,irány+rng.uniform(-40.,40.)),rng,h)


def pad(f, w=.8):
    f.box(0.,0.,.2,w,.22,.035,'Fa világos')
    f.box(0.,.12,.34,w,.03,.15,'Fa világos')
    for s in (-1,1):
        f.box(s*w*.38,.01,.1,.04,.2,.2,'Vas')


def zászló(f, l, név, szél=8., tónusok=('c43a32','f7f3ea','2f7a4f')):
    """A flag of three level stripes flying to the right. The first column of points hangs on the pole. The cloth moves in the app."""
    us, vs = [i/9. for i in range(10)], (0.,1/6,1/3,.5,2/3,5/6,1.)
    n, magas = len(vs), l*.56
    pontok = [(l*u,.09*l*u*sin(6.2*u+.5*v),magas*(1.-v)-.09*l*u*u) for u in us for v in vs]
    b = city_parts()
    for k,t in enumerate(tónusok):
        lapok = [(i*n+j,i*n+j+1,i*n+j+n+1,i*n+j+n) for i in range(len(us)-1) for j in (2*k,2*k+1)]
        van = sorted({q for p in lapok for q in p})
        b.add([pontok[q] for q in van],[tuple(van.index(q) for q in p) for p in lapok],t)
    b.draw(név,*helyi(f.p(0.,0.,0.)),radians(szél))['breeze'] = 1.


# --- Ground and rock --------------------------------------------------------------------------

def szőnyeg(név, X, D, Z, mat, tart=None, **mezők):
    """A sheet over a grid of points. tart says which points matter, mezők are values for the shader."""
    n, m = X.shape
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    négyszög = np.stack((a,a+m,a+m+1,a+1),1)
    if tart is not None:
        négyszög = négyszög[tart.ravel()[négyszög].any(1)]
    van, vissza = np.unique(négyszög,return_inverse=True)
    pontok = np.stack((X.ravel(),D.ravel(),Z.ravel()),1)[van]
    ob = mesh(név,[xyz(*p) for p in pontok.tolist()],vissza.reshape(négyszög.shape).tolist(),mat,True)
    for címke,értékek in mezők.items():
        ob.data.attributes.new(name=címke,type='FLOAT',domain='POINT').data.foreach_set('value',np.broadcast_to(értékek,X.shape).ravel()[van].astype(np.float32))
    return ob


def kép(X, D, több=2.):
    """Whether points lie within the widest view."""
    return np.abs(X-lens.x) < (24.6+.093*focus*np.maximum(0.,1.-lens.pivot*lépték(D)/focus))/lépték(D)+több


def lépték(D):
    return focus/((np.asarray(D,float)-lens.d)*lens.c+lens.z*lens.s)


def domborzat():
    """The ground in one sheet: near banks, slopes and the first spurs of the valley."""
    ds = np.concatenate((np.arange(-75.,-32.,.66),np.arange(-32.,12.,.37),np.arange(12.,FESTETT+.4,.6)))
    xs = np.linspace(-31.,31.,180)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z = talaj(X,D)
    q = -távol(tópart,X,D)
    gx, gd = np.gradient(Z,xs,ds)
    lejt = np.hypot(gx,gd)
    r = np.hypot(X-KERT[0],D-KERT[1])
    zaj = bd._fractal(.35*X,.35*D,8,4)
    fű = lágy((.42-lejt)/.25)*lágy(.55+1.6*zaj+(D > 8.)*.6)
    kő = lágy((lejt-1.05)/.5)*lágy(.5+2.*zaj)
    fal = np.maximum(fal_mögött(SZIKLAFAL,X,D),fal_mögött(ALAGÚTFAL,X,D))
    kő = np.maximum(kő,lágy((1.3-np.abs(fal-.5))/.5))
    kő = np.maximum(kő,lágy((.5-q)/.3)*.8)
    fok = np.degrees(np.arctan2(X-KERT[0],KERT[1]-D))
    járás = ((r < 6.7) & (D < 9.)) | ((fal_mögött(SZIKLAFAL,X,D) < .1) & (fal_mögött(SZIKLAFAL,X,D) > -2.6) & (q > .15) & (X > 9.))
    benn = (q > -1.3) & kép(X,D,3.) & ~((r < R2-.35) & (r > R0-.2) & (fok > PARTFOK[0]+.6) & (fok < PARTFOK[1]-.6))
    szőnyeg('Castle hill',X,D,Z,'Talaj',benn,Fű=np.clip(fű,0.,1.),Kő=np.clip(kő,0.,1.),Út=járás.astype(float))


def sziklafal(vonal, magas, s0, s1, *, dőlés=.1, hullám=.55, padok=.62, üregek=(), moha=None, ds=.115, dt=.115, talp=-.7, mag=1, perem=1.5):
    """A face of limestone to the left of a line. magas(s) is the level of its upper edge. Returns a function for points on it: metres along the foot, height."""
    n = max(2,round((s1-s0)/ds))
    ss = np.linspace(s0,s1,n+1)
    csúcs = np.array([magas(float(s)) for s in ss])
    m = max(8,round(float((csúcs-talp).max())/dt))
    k = 7                                     # rows that run back over the edge
    P = np.array([vonal.hol(float(s)) for s in ss])
    T = np.concatenate((np.linspace(0.,1.,m+1),np.ones(k)))
    H = talp+(csúcs[:,None]-talp)*T[None,:]
    SS = np.broadcast_to(ss[:,None],H.shape)
    vissza = np.concatenate((np.zeros(m+1),perem*(np.arange(1,k+1)/k)))
    # Beds of rock stand out by turns, joints cut them into blocks.
    réteg = H/padok+.55*bd._fractal(.35*SS,.25*H,mag,3)
    f = réteg-np.floor(réteg)
    pad_ = (np.clip(f/.75,0.,1.)-np.clip((f-.8)/.2,0.,1.))*.2
    def szám(k):                              # a number between nought and one for every block
        return np.modf(np.abs(np.sin(k*12.9898+mag)*43758.5453))[0]
    ágy = np.floor(réteg)
    tömb = .34*(szám(7.1*ágy+3.7*np.floor((SS+3.1*szám(ágy+7.3))/(.8+.9*szám(ágy))))-.5)
    nagy = hullám*bd._fractal(.28*SS+3.,.2*H,mag+3,3)+.5*hullám*bd._fractal(.9*SS,.45*H,mag+5,3)
    vágat = -.34*np.exp(-(bd._fractal(.75*SS+.2*H,.1*H,mag+9,2)/.05)**2)
    durva = .09*bd._fractal(2.6*SS,2.2*H,mag+7,3)
    ki = (nagy+pad_+tömb+vágat+durva)*np.clip((H-talp)/.7,.25,1.)
    üreg = np.zeros(H.shape)
    for a,z0,w,h,mély in üregek:              # the rock is smoother round them
        ki = ki*(1.-.85*lágy((1.9-np.hypot((SS-a)/(.5*w),(H-z0-.5*h)/(.62*h)))/.7))
    for a,z0,w,h,mély in üregek:              # caves and the mouth of the tunnel
        u, v = (SS-a)/(.5*w), (H-z0)/h
        alak_ = np.where(v < .55,np.abs(u),np.hypot(u,(v-.55)/.45*1.))
        benn = lágy((1.05-alak_)/.16)*(v > -.12)*(vissza[None,:] == 0.)
        ki = ki*(1.-.8*benn)-mély*benn
        üreg = np.maximum(üreg,benn)
    c = dőlés*(H-talp)+vissza[None,:]-ki*(vissza[None,:] == 0.)-(ki[:,m:m+1])*(vissza[None,:] > 0.)*np.clip(1.-vissza[None,:]/perem,0.,1.)
    H = H+np.where(vissza[None,:] > 0.,.06*bd._fractal(1.4*SS,1.4*vissza[None,:],mag+2,3)-.16*(vissza[None,:]/perem)**2,0.)
    X, D = P[:,0:1]-c*P[:,3:4], P[:,1:2]+c*P[:,2:3]
    gs, gt = np.gradient(c,axis=0)/ds, np.gradient(c,axis=1)/dt
    polc = lágy((np.where(vissza[None,:] > 0.,3.,gt)-.35)/.9)
    zöld = np.clip(.1+.75*polc+.5*bd._fractal(.6*SS,.6*H,mag+13,4)+(moha(SS,H) if moha else 0.),0.,1.)*(1.-üreg)
    nedves = np.exp(-(np.maximum(0.,H-.02)/.1)**2)
    pontok = np.stack((X,D,H),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(n),np.arange(m+k),indexing='ij')
    a = (i*(m+k+1)+j).ravel()
    ob = mesh('Gorge',[xyz(*p) for p in pontok.tolist()],np.stack((a,a+m+k+1,a+m+k+2,a+1),1).tolist(),'Mészkő',True)
    ob.data.set_sharp_from_angle(angle=radians(34.))
    for címke,értékek in (('Moha',zöld),('Vizes',nedves),('Üreg',np.clip(1.25*üreg,0.,1.))):
        ob.data.attributes.new(name=címke,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(értékek,np.float32).ravel())

    def rajta(s, z, ki_=0.):
        """The point on the face s metres along its foot at the height z, and the way out of the rock."""
        a, b = int(np.abs(ss-s).argmin()), int(np.abs(H[int(np.abs(ss-s).argmin()),:m+1]-z).argmin())
        nx, nd = float(P[a,3]), -float(P[a,2])
        return float(X[a,b])+ki_*nx, float(D[a,b])+ki_*nd, float(H[a,b]), degrees(atan2(nd,nx))+90.
    return rajta


# --- Water ------------------------------------------------------------------------------------

útban = []                                   # boats under way: x, d, heading, length and the strength of the wake


def tószín():
    """The lake: dark green like a bottle, brown over the shallows, with lanes of wind, fallen leaves and foam below the fall."""
    tree = material('Fjord').node_tree
    g = bd._Graph(material('Fjord'))
    bs = g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .009
    for slot,value in (('Roughness',.045),('Metallic',.5),('Specular IOR Level',.38)):
        bs.inputs[slot].default_value = value
    bs.inputs['Specular Tint'].default_value = color('9cc6ad')
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0c3b27')
    ramp.color_ramp.elements[1].color = color('21583d')
    ki = ramp.outputs[0]
    for címke,tónus in (('Sekély','8a7f4c'),('Szél','5b8b78')):
        ki = g.blend(mező(g,címke),ki,color(tónus))
    levél = g.math('MULTIPLY',mező(g,'Levelek'),sáv(g,g.noise(7.2,2.,(1.,1.,.2)),.655,.695))
    ki = g.blend(levél,ki,g.blend(sáv(g,g.noise(3.),.4,.6),color('d98a2b'),color('ecc04a')))
    tree.links.new(ki,bs.inputs['Base Color'])
    hab = mező(g,'Hab')
    rész = g.math('MAXIMUM',sáv(g,g.math('ADD',g.math('MULTIPLY',hab,1.45),sáv(g,g.noise(1.,2.8,(2.6,2.6,1.)),.22,.62)),1.1,1.5),
                  sáv(g,g.math('ADD',g.math('MULTIPLY',hab,1.6),sáv(g,g.noise(1.,2.8,(7.5,7.5,1.)),.25,.5)),1.35,1.75))
    fehér = g.node('BsdfDiffuse',color('edf4f1'))
    tree.links.new(g.node('MixShader',rész,bs.outputs[0],fehér.outputs[0]).outputs[0],tree.nodes['Material Output'].inputs['Surface'])


ZUHATAG = 6.95, -2.8                         # the pool of the waterfall


def tó():
    """The lake as one sheet from below the picture to the dam and into both bays."""
    tószín()
    ds = np.concatenate((np.arange(-76.,-34.,.5),np.arange(-34.,-1.,.33)))
    n = 156
    D = np.broadcast_to(ds,(n,ds.size))
    X = lens.x+np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+2.4 for d in ds])
    benn = távol(tópart,X,D)
    csend = np.interp(D,(-76.,-30.,-2.),(.8,.55,.4))
    Z = csend*(.007*np.sin(.7*X+2.9*D+.7*np.sin(.746*X+.681*D))+.005*np.cos(.847*X-4.6*D+.5*np.cos(1.413*X-.841*D)))
    hab = np.zeros(X.shape)
    for x,d,turn,l,erő in útban:
        c, s = cos(radians(turn)), sin(radians(turn))
        előre, oldalt = (X-x)*c+(D-d)*s, np.abs((D-d)*c-(X-x)*s)
        után = np.maximum(0.,-előre-.3*l)
        ág = np.exp(-((oldalt-.11*l-.22*(után+.3*l))/(.1+.03*után))**2)*np.exp(-után/(.95*l))*(előre < .42*l)
        sodor = np.exp(-(oldalt/(.05+.09*l+.1*után))**2)*np.exp(-után/(1.1*l))*(előre < -.36*l)
        hab = np.maximum(hab,erő*np.maximum(.8*ág,sodor))
    r = np.hypot(X-ZUHATAG[0],(D-ZUHATAG[1])*1.1)
    hab = np.maximum(hab,1.25*np.exp(-(r/.95)**2)+.55*np.exp(-(np.maximum(0.,r-.8)/1.25)**2))
    Z = Z+.02*hab*np.sin(5.*X+3.*D)
    sávok = bd._fractal(.09*X+.02*D,.24*D-.05*X,49,4)
    szél = np.clip(.62*lágy((sávok-.12)/.3)*np.interp(D,(-70.,-40.,-22.,-8.),(.34,.4,.3,.15)),0.,.42)
    sekély = np.clip(.75*np.exp(-np.maximum(0.,benn)/.8)*(D < -9.),0.,1.)
    levelek = np.clip(np.exp(-np.maximum(0.,benn-.05)/1.7)*(.62+1.5*bd._fractal(.5*X,.5*D,71,3))+.62*lágy((bd._fractal(.16*X+.05*D,.3*D,83,3)-.22)/.2)*(D < -20.),0.,1.)
    szőnyeg('Hámori-tó',X,D,Z,'Fjord',benn > -.9,Hab=np.clip(hab,0.,1.3),Sekély=sekély,Szél=szél,Levelek=levelek)

# --- Leaves -----------------------------------------------------------------------------------

def csomó(g, c, r, s, faj, rng, levél=24, koko=(.32,.56), lapos=.8):
    """A loose cluster of leaves, dark within and bright at the rim."""
    for j in range(levél):
        benn = j%3 == 0
        b, v = 2.39996*j+rng.uniform(-.4,.4), rng.uniform(-1.,.95)*(.55 if benn else 1.)
        q = r*sqrt(1.-.75*v*v)*(rng.uniform(.05,.5) if benn else rng.uniform(.62,1.14))
        p = c[0]+q*cos(b), c[1]+q*sin(b), c[2]+r*lapos*v
        e, k = r*rng.uniform(*koko)*(1.5 if benn else 1.), b+rng.uniform(-.9,.9)
        t = '%s %d'%(faj,max(0,min(6,s-(1 if benn else 0)+round(1.4*v+rng.uniform(-.7,.7)))))
        u, w = (cos(k)*e,sin(k)*e), (-sin(k)*.44*e,cos(k)*.44*e)
        g.face([p,(p[0]+.5*u[0]-w[0],p[1]+.5*u[1]-w[1],p[2]+.05*e),(p[0]+u[0],p[1]+u[1],p[2]-.42*e),(p[0]+.5*u[0]+w[0],p[1]+.5*u[1]+w[1],p[2]-.02*e)],t)


def bükk(x, d, h, r, rng, faj='Réz', z=None, ágak=9, csomók=9, levél=30, koko=(.32,.56), név='Crown clusters • nagy bükkök', törzs='Bükktörzs', alja=.24):
    """A large beech: a smooth grey trunk that parts into limbs, each with its own shelves of leaves."""
    z = hol(x,d) if z is None else z
    f = Frame('Fatörzsek',x,d,z)
    a0, dől = rng.uniform(0.,6.28), rng.uniform(-.03,.03)*h
    v = .036*h
    for i in range(3):                       # the roots
        a = a0+2.1*i
        f.tube((.4*v*cos(a),.4*v*sin(a),.12*h*.3),(2.3*v*cos(a),2.3*v*sin(a),-.12),.8*v,törzs,.25*v,5)
    f.tube((0.,0.,-.1),(.4*dől,0.,.3*h),1.15*v,törzs,.82*v,9)
    f.tube((.4*dől,0.,.3*h),(dől,0.,.72*h),.82*v,törzs,.3*v,7)
    g = f.child(name=név)
    alku = len(g.parts.faces)
    for i in range(ágak):
        t = (i+.5)/ágak
        a = a0+2.39996*i+rng.uniform(-.3,.3)
        ki = r*(.98-.62*t**1.6)*rng.uniform(.82,1.08)
        z0, z1 = h*(alja+.42*t), h*(alja+.14+.62*t)
        tő = (dől*(.4+.5*t),0.,z0)
        vég = (dől+.72*ki*cos(a),.72*ki*sin(a),z1)
        f.tube(tő,(.5*(tő[0]+vég[0]),.5*(tő[1]+vég[1]),.45*z0+.55*z1+.05*h),.36*v*(1.2-.6*t),törzs,.2*v,5)
        f.tube((.5*(tő[0]+vég[0]),.5*(tő[1]+vég[1]),.45*z0+.55*z1+.05*h),vég,.2*v,törzs,.06*v,4)
        for k in range(csomók):
            q = rng.uniform(.25,1.05)
            b = a+rng.uniform(-.62,.62)*(1.3-.5*q)
            c = dől*(.5+.5*t)+q*ki*cos(b), q*ki*sin(b), z1+h*(.1*(1.-q)+rng.uniform(-.045,.05))
            m = r*rng.uniform(.2,.3)
            csomó(g,c,m,max(1,min(5,round(2.+2.6*t+.8*(c[2]/h-.6)+rng.uniform(-.7,.7)))),faj,rng,levél,koko,.62)
    for k in range(csomók+4):                # the top closes the crown
        a, q = 2.39996*k, .5*r*sqrt((k+.3)/(csomók+4))
        csomó(g,(dől+q*cos(a),q*sin(a),h*(.93-.16*(q/r)**1.2+rng.uniform(-.02,.02))),r*rng.uniform(.2,.28),max(2,min(6,4+rng.choice((-1,0,0,1)))),faj,rng,levél,koko,.62)
    g.finish_crown(alku)


def fenyő(f, g, x, d, z, h, s, rng, szoknya=8, n=8):
    """A fir: skirts of boughs one over the other."""
    f.tube((x,d,z-.1),(x,d,z+.34*h),.019*h,'Fenyőtörzs',.014*h,n=5)
    első = len(g.parts.faces)
    for j in range(szoknya):
        q = j/szoknya
        z0, r = z+h*(.1+.82*q), h*(.2*(1.-q)**.85+.014)*rng.uniform(.9,1.1)
        a0, csúcs = rng.uniform(0.,6.), (x,d,z0+h*(.33-.1*q))
        for i in range(n):
            a, b = a0+2*pi*(i-.56)/n, a0+2*pi*(i+.56)/n
            k = rng.uniform(.84,1.16)
            g.face([(x+.55*r*cos(a),d+.55*r*sin(a),z0+.09*h),(x+k*r*cos(.5*(a+b)),d+k*r*sin(.5*(a+b)),z0-.025*h),(x+.55*r*cos(b),d+.55*r*sin(b),z0+.09*h),csúcs],
                   'Fenyő %d'%max(0,min(6,s+rng.choice((-1,0,0,1))+(j > .6*szoknya))))
    g.parts.crown_faces.append((első,len(g.parts.faces),xyz(x,d,z)))


def kisfa(f, g, x, d, z, h, r, s, faj, rng, levél=15, bogok=5):
    """A crown for the wooded slopes: a few clumps of uneven size on a short trunk."""
    első = len(g.parts.faces)
    f.tube((x,d,z-.12),(x,d,z+.62*h),.024*h,'Bükktörzs',.012*h,3)
    a0 = rng.uniform(0.,6.28)
    for j in range(bogok):
        a, felül = a0+6.283*j/(bogok-1), j == bogok-1
        u, v, c, m = (0.,0.,.76,.62) if felül else (.52*cos(a),.52*sin(a),.36+.2*rng.random(),rng.uniform(.52,.68))
        csomó(g,(x+u*r,d+v*r,z+c*h),m*r,max(1,min(5,s+(1 if felül else 0)+rng.choice((-1,0,0)))),faj,rng,levél,(.5,.82),.9)
    g.parts.crown_faces.append((első,len(g.parts.faces),xyz(x,d,z)))


def bozót(g, x, d, z, r, rng, faj='Bokor', s=3, levél=22):
    csomó(g,(x,d,z+.42*r),r,s,faj,rng,levél,(.4,.66),.6)


# --- The round gardens ---------------------------------------------------------------------------

LÉPCSŐ = -23.5, 19.5                         # the two flights of steps, in degrees


def gyűrű(név, r0, r1, z, mat, a=PARTFOK[0], b=PARTFOK[1], n=30):
    """Level ground between two radii of the garden."""
    vs = [xyz(*köríven(r,a+(b-a)*i/n),z) for i in range(n+1) for r in (r1,r0)]
    mesh(név,vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],mat)


def ívfal(f0, r, z0, z1, köz, rng, mat, talp, bor=0):
    """One retaining wall of the hanging gardens: an arcade in a curve, open where the steps are."""
    dv = degrees(2*atan2(.5*.78,r))
    n = round((PARTFOK[1]-PARTFOK[0])/dv)
    dv = (PARTFOK[1]-PARTFOK[0])/n
    w = 2*r*sin(radians(.5*dv))
    for i in range(n):
        v = PARTFOK[0]+(i+.5)*dv
        x, d = köríven(r-.15,v)
        g = f0.child(x,d,0.,v)
        if any(abs(v-s) < .62*dv for s in LÉPCSŐ):
            g.box(0.,0.,.5*(z0+z1)-.2,w+.02,.29,z1-z0+.4,mat)
            continue
        boltsor(g,1,w+.004,z0,z1,.3,köz,.86*(z1-z0),mat,'Szürke kő','Árkád fény',.42,8,talp=talp)
        if bor and rng.random() < .85:        # wild vine, crimson in October
            h = g.child(name='Crown clusters • vadszőlő')
            első = len(h.parts.faces)
            for _ in range(bor):
                t = rng.random()
                u = rng.choice((-1,1))*w*(.5-abs(rng.gauss(0.,.1+.12*(1.-t))))
                q, e = z1-.02-(z1-z0)*.95*(1.-t)**1.5, rng.uniform(.05,.1)
                a = rng.uniform(-.8,.8)
                h.face([(u-e*cos(a),-.17-rng.uniform(0.,.05),q-e*sin(a)),(u+.25*e,-.2-.4*e,q-.7*e),(u+e*cos(a),-.17-rng.uniform(0.,.05),q+e*sin(a)),(u-.2*e,-.19,q+.7*e)],'Bor %d'%rng.choice((1,2,2,3,3,4,5)))
            h.finish_crown(első)


def ívsor(r, z, a, b, n=0):
    n = n or max(2,round((b-a)/4.))
    return [(*köríven(r,a+(b-a)*i/n),z) for i in range(n+1)]


def szakaszok(r, w):
    """The stretches of an edge between the flights of steps."""
    k = degrees(w/r)
    szélek = [PARTFOK[0]+.6]+[v for s in LÉPCSŐ for v in (s-k,s+k)]+[PARTFOK[1]-.6]
    return list(zip(szélek[::2],szélek[1::2]))


def lépcsősor(f, r, z0, z1, fok, futás, w=.86):
    """A flight of steps that leaves a wall at radius r and runs down towards the lake."""
    x, d = köríven(r,fok)
    g = f.child(x,d,0.,fok)
    n = round((z1-z0)/.062)
    for k in range(n):
        a = futás*(n-k)/n
        g.box(0.,-.5*a+.06,z0+(z1-z0)*(k+.5)/n,w-.012*k/n,a+.12,(z1-z0)/n,'Járda')
    for s in (-1,1):
        u = s*(.5*w+.07)
        g.shape([(u+q,y,z) for q in (-.07,.07) for y,z in ((.1,z0-.1),(-futás-.12,z0-.1),(-futás-.12,z0+.2),(.1,z1+.2))],
                [(0,1,2,3)[::-1],(4,5,6,7),(1,5,6,2),(2,6,7,3),(0,4,5,1)],'Terméskő')
        g.shape([(u+q,y,z+o) for o in (.0,.05) for q in (-.1,.1) for y,z in ((-futás-.17,z0+.19),(.0,z1+.2))],
                [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4)],'Homokkő')
        g.box(u,-futás-.14,z0+.16,.2,.2,.56,'Homokkő')
        g.lump(u,-futás-.14,z0+.53,.095,.095,.095,'Homokkő',n=8,bands=5)


def váza(f, x, d, z, k, rng, faj='Virág'):
    g = f.child(x,d,z)
    eszterga(g,[(0.,.07*k),(.03*k,.07*k),(.08*k,.03*k),(.14*k,.09*k),(.24*k,.13*k),(.26*k,.15*k)],'Homokkő',8)
    h = g.child(name='Trailing flowers')
    for i in range(12):
        a, q = 2.4*i, .13*k*sqrt((i+.5)/12)
        h.lump(q*cos(a),q*sin(a),.3*k-.06*k*(q/(.13*k))**2,.05*k,.05*k,.045*k,'Virág %d'%rng.choice((0,1,2,4,5)),n=5,bands=3)


def függőkert(rng):
    """The hanging gardens: two round terraces on arcades, the walk on the dam and its quay wall."""
    f = Frame('Függőkert')
    ívfal(f,R0,Z1,Z0-.05,.24,rng,'Terméskő',Z1-.3,80)
    ívfal(f,R1,Z2,Z1-.05,.26,rng,'Terméskő',Z2-.3,96)
    n = 22                                   # the quay wall in the water
    for i in range(n):
        v = PARTFOK[0]+(i+.5)*(PARTFOK[1]-PARTFOK[0])/n
        x, d = köríven(R2-.15,v)
        g = f.child(x,d,0.,v)
        w = 2*R2*sin(radians(.5*(PARTFOK[1]-PARTFOK[0])/n))
        g.box(0.,0.,-.16,w+.012,.3,1.2,'Terméskő')
        g.box(0.,-.02,Z2+.004*(i%2),w+.02,.42+.008*(i%2),.1,'Homokkő')      # neighbours never share a plane
        if i%3 == 1:
            g.box(0.,-.17,-.14,.3,.2,1.16,'Szürke kő')
    gyűrű('Worn stone',R1-.3,R2-.18,Z2+.02,'Murva')
    gyűrű('Worn stone',R0-.3,R1-.02,Z1,'Murva')
    gyűrű('Worn stone',2.6,R0-.02,Z0,'Járda')
    for r,z in ((R0,Z0),(R1,Z1)):            # copings, balustrades and urns
        for a,b in szakaszok(r,.62):
            p = ívsor(r-.13,0.,a,b)
            for i,((x0,d0,_),(x1,d1,_)) in enumerate(zip(p,p[1:])):
                g = f.child(.5*(x0+x1),.5*(d0+d1),0.,degrees(atan2(d1-d0,x1-x0)))
                g.box(0.,0.,z+.004*(i%2),hypot(x1-x0,d1-d0)+.02,.38+.008*(i%2),.11,'Homokkő')
            korlát(f,[(x,d,z+.055) for x,d,_ in p],.3)
            for i,(x,d,_) in enumerate(p):
                f.box(x,d,z+.235,.15,.15,.38,'Homokkő')
                if i%2 == 0:
                    váza(f,x,d,z+.425,.8 if r == R1 else .7,rng)
    for fok in LÉPCSŐ:
        lépcsősor(f,R0-.05,Z1,Z0-.006,fok,.98)
        lépcsősor(f,R1-.05,Z2+.02,Z1-.006,fok,1.1)
    # Stepped walls close the gardens on both sides, towards the rock and towards the waterfall.
    for v,s in ((PARTFOK[0]-.7,-1),(PARTFOK[1]+.7,1)):
        for r0,r1,z in ((R0-1.6,R0+.02,Z0+.34),(R0+.02,R1+.02,Z1+.34),(R1+.02,R2+.02,Z2+.3)):
            x, d = köríven(.5*(r0+r1),v)
            g = f.child(x,d,0.,v)
            g.box(0.,0.,.5*(z-1.2),.34,r1-r0+.01,z+1.2,'Terméskő')
            g.box(0.,0.,z+.03,.44,r1-r0+.05,.07,'Homokkő')
    # Beds at the foot of both walls: clipped hedges, asters and roses.
    for r,z,a0,a1 in ((R0+.34,Z1,*PARTFOK),(R1+.34,Z2+.02,*PARTFOK)):
        k = Frame('Boxwood')
        t = a0+1.5
        while t < a1-1.5:
            if min(abs(t-s) for s in LÉPCSŐ) > degrees(.75/r):
                x, d = köríven(r,t)
                g = k.child(x,d,z,t)
                g.box(0.,.02,.08,.36,.24,.17,'Sövény')
                h = g.child(name='Quayside planting')
                for i in range(7):
                    e = rng.uniform(.045,.07)
                    h.lump(rng.uniform(-.17,.17),rng.uniform(-.13,.12),.18+rng.uniform(-.02,.05),e,e,.8*e,'Virág %d'%rng.choice((0,1,1,2,3,4,5,6)),n=5,bands=3)
                if round(t*10)%4 == 0:
                    g.lump(0.,0.,.3,.13,.13,.17,'Sövény',rng,n=8,bands=5)
            t += degrees(.42/r)
    # The walk on the dam: railing, lamps, benches and people.
    p = ívsor(R2-.1,Z2+.05,PARTFOK[0]+1.,PARTFOK[1]-1.,24)
    rács(Frame('Vaskorlát'),p,.32,.011,'Vas',.3)
    for v in (-28.,-17.5,-6.8,4.,14.8,26.):
        x, d = köríven(R2-.36,v)
        lámpa(x,d,Z2+.02,1.05,9.)
    for v,n in ((-12.,1),(-1.5,1),(9.5,1)):
        x, d = köríven(R2-.62,v)
        g = Frame('Padok',x,d,Z2+.02,v+180.)
        pad(g,.7)
        for u in (-.17,.15):
            alak(g.child(u,-.02,0.),rng,.42,ül=.22)
    népség('Sétálók',[(*köríven(R2-.75,v),Z2+.02,k) for v,k in ((-25.,2),(-19.5,3),(-14.6,1),(-8.6,2),(-3.9,2),(2.,4),(7.,1),(12.,2),(17.8,2),(23.,3),(28.,1))],rng,.42)
    népség('Sétálók',[(*köríven(R1-.62,v),Z1,k) for v,k in ((-27.,2),(-14.,2),(-6.,1),(3.,2),(11.,1),(25.,2))],rng,.4)


# --- The Palace Hotel ----------------------------------------------------------------------------

def falak(f, x0, x1, y0, y1, e, lábazat=.42, párkány=True, armírozás=(1,1,1,1), kő='Szürke kő', z0=-.4):
    """The four walls of a wing with a plinth of grey stone, quoins and a moulded cornice."""
    b, l = x1-x0, y1-y0
    g = f.child(.5*(x0+x1),.5*(y0+y1))
    for h,n,_ in oldalak(g,b,l):
        h.face([(-.5*n,0.,z0),(.5*n,0.,z0),(.5*n,0.,e),(-.5*n,0.,e)],'Vakolat')
    if lábazat:
        g.box(0.,0.,.5*(lábazat+z0),b+.07,l+.07,lábazat-z0,kő)
        g.box(0.,0.,lábazat+.02,b+.11,l+.11,.05,'Homokkő')
    if párkány:
        g.box(0.,0.,e-.1,b+.06,l+.06,.07,'Homokkő')
        g.box(0.,0.,e-.035,b+.14,l+.14,.07,'Homokkő')
    n = max(2,int((e-lábazat-.2)/.17))
    for q,(sx,sy) in zip(armírozás,((-1,-1),(1,-1),(1,1),(-1,1))):
        if q:
            for k in range(n):
                w = .24 if k%2 else .15
                g.box(sx*(.5*b-.5*w+.018),sy*(.5*l-.5*(.39-w)+.018),lábazat+.05+(k+.5)*(e-lábazat-.2)/n,w,.39-w,(e-lábazat-.2)/n-.018,kő)
    return g


def lépcsős_orom(f, b, e, h, rng, fok=5, csúcs=.24, vastag=.17, kő='Szürke kő'):
    """A stepped gable on the front y = 0 of a wing b wide, from the eaves e up by h."""
    w = [.5*b*(1.-(1.-csúcs)*i/(fok-1)) for i in range(fok)]
    z = [e+h*(i+1)/fok for i in range(fok)]
    jobb = [(w[0],e)]
    for i in range(fok):
        jobb += [(w[i],z[i])]+([(w[i+1],z[i])] if i < fok-1 else [])
    f.prism([(-a,q) for a,q in jobb[:1]]+jobb+[(-a,q) for a,q in jobb[:0:-1]],-.012,vastag,'Vakolat')
    for i in range(fok):                     # the copings of the steps
        a, c = (w[i+1] if i < fok-1 else 0.), w[i]
        for s in (-1,1) if i < fok-1 else (0,):
            x, m = (s*.5*(a+c),c-a) if s else (0.,2*c)
            f.box(x+s*.02,.5*vastag-.012,z[i]+.03,m+.07,vastag+.1,.06,kő)
            f.box(s*(c-.06) if s else 0.,.5*vastag-.012,z[i]+.12,.09,.11,.13,kő)
            f.lump(s*(c-.06) if s else 0.,.5*vastag-.012,z[i]+.22,.06,.06,.06,kő,n=6,bands=4)
    f.box(0.,-.03,e+.02,b+.04,.05,.05,'Homokkő')


def tetőablak(f, x, y, z, w, h, r, hossz, rng, mat='Cserép'):
    """A gabled dormer whose front stands at y."""
    g = f.child(x,y,z)
    g.box(0.,.5*hossz,.5*h,w,hossz,h,'Vakolat')
    g.prism([(-.5*w,h-.004),(.5*w,h-.004),(0.,h+r)],.0,.06,'Vakolat')
    ablak(g,0.,.5*h+.01,.58*w,.72*h,rng,'Homokkő',True)
    nyereg(g,w,h,r,-.07,hossz+.3,mat,.05,.035)


def kémény(f, x, y, z0, z1, w=.24, l=.34):
    f.box(x,y,.5*(z0+z1),w,l,z1-z0,'Vakolat árnyék')
    f.box(x,y,z1-.12,w+.07,l+.07,.05,'Szürke kő')
    f.box(x,y,z1+.02,w+.09,l+.09,.06,'Szürke kő')
    for s in (-1,1):
        f.tube((x,y+s*.08,z1+.04),(x,y+s*.08,z1+.17),.05,'Cserép régi',.042,6)


def palota(rng):
    """The Palace Hotel of Lillafüred: cream walls edged in grey stone, steep red roofs, stepped gables, a round tower and a slim square one."""
    f = Frame('Palota Szálló',.35,1.,Z0,13.)
    # The left wing with its stepped gable.
    x0, x1, y0, y1, e = -4.5, -2.35, -.35, 3., 2.95
    g = falak(f,x0,x1,y0,y1,e)
    b, l = x1-x0, y1-y0
    h = g.child(0.,-.5*l)
    lépcsős_orom(h,b,e,2.35,rng)
    nyereg(h,b,e,2.1,.1,l-.12,'Cserép')
    g.child(0.,.5*l,0.,180.).prism([(-.5*b,e),(.5*b,e),(0.,e+2.08)],.0,.14,'Vakolat')
    for z,w,m,n in ((.74,.32,.4,3),(1.34,.32,.44,3),(1.94,.32,.42,3),(2.5,.3,.34,3)):
        for i in range(n):
            if i or z > 5.:
                ablak(h,(i-1)*.62+.06,z,w,m,rng,meleg=True)
    for z,w,m,xs in ((3.36,.28,.36,(-.42,0.,.42)),(3.95,.27,.34,(-.22,.22)),(4.62,.2,.3,(0.,))):
        for x in xs:
            ablak(h,x,z,w,m,rng,meleg=True,d=-.012,íves=z > 4.5)
    k = g.child(-.5*b,0.,0.,-90.)
    for i in range(4):
        for z in (.74,1.34,1.94,2.5):
            ablak(k,(i-1.2)*.7,z,.3,.4,rng)
    for x in (-.7,.6):
        kémény(g,x,.5,e+.6,e+2.3)
    # The main wing with two rows of dormers.
    x0, x1, y0, y1, e = -2.38, 1.4, .1, 2.9, 2.85
    g = falak(f,x0,x1,y0,y1,e,armírozás=(0,0,0,0))
    b, l, r = x1-x0, y1-y0, 2.25
    h = g.child(0.,-.5*l)
    nyereg(g.child(0.,0.,0.,90.),l,e,r,-.5*b-.3,.5*b+.5,'Cserép',.1)
    for i in range(6):
        x = (i-2.5)*.6
        ablak(h,x,1.32,.32,.58,rng,meleg=True,íves=True)
        ablak(h,x,1.95,.3,.42,rng,meleg=True)
        ablak(h,x,2.48,.28,.34,rng,meleg=True)
    def lejtőn(z):                           # where the slope of the roof has the height z, seen from the front
        return (z-e)/r*.5*l
    for n,z,w,m,p in ((5,3.02,.44,.42,.3),(4,3.86,.32,.3,.22)):
        for i in range(n):
            x = (i-.5*(n-1))*(.74 if n == 5 else .78)
            tetőablak(h,x,lejtőn(z)-.02,z-.06,w,m,p,lejtőn(z+m+p)-lejtőn(z),rng)
    for x in (-1.3,.55):
        kémény(g,x,.12,e+1.6,e+r+.55)
    g.box(-.35,0.,e+r+.07,2.9,.07,.05,'Homokkő')
    # The arcade before it, with a terrace on top.
    h = f.child(-.49,-.76)
    boltsor(h,5,.74,.0,.86,.2,.19,.75,'Homokkő','Szürke kő','Árkád fény',.72,8)
    h.box(0.,.42,.9,3.78,1.06,.09,'Homokkő')
    for s in (-1,1):
        h.box(s*1.88,.42,.43,.06,.86,.86,'Homokkő')
    korlát(h,[(-1.85,-.03,.945),(1.85,-.03,.945)],.27)
    for x in (-1.85,-.62,.62,1.85):
        h.box(x,-.03,1.1,.13,.15,.36,'Homokkő')
        váza(h,x,-.03,1.28,.62,rng)
    for x in (-1.3,.1,1.25):
        asztal(h.child(x,.36,.945),rng,rng.choice(('Fehér','Fehér','Narancs')),.6)
    for s in (-1,1):
        f.light('Árkád',(-.5+s*1.1,-.35,.55),5.,.12,'ffbe74')
    # The slim square tower.
    x, y, w, m = 1.95, .25, 1.25, 5.5
    g = falak(f,x-.5*w,x+.5*w,y-.5*w,y+.5*w,m,lábazat=.9,párkány=False)
    for k,(h,n,seen) in enumerate(oldalak(g,w,w)):
        if not seen:
            continue
        for i,z in enumerate((1.45,2.12,2.8,3.48,4.16,4.8)):
            ablak(h,0. if i%2 or k else 0.,z,.26,.42 if i < 5 else .3,rng,meleg=True,íves=i == 0)
        if k == 0:
            h.box(0.,-.05,.44,.56,.1,.9,'Szürke kő')
            h.prism(ív(0.,.0,.4,.76),-.115,.02,'Fa barna')
            h.box(0.,-.26,1.92-.12,.72,.4,.05,'Homokkő')       # a small balcony
            korlát(h,[(-.33,-.1,1.83),(-.33,-.43,1.83),(.33,-.43,1.83),(.33,-.1,1.83)],.2,k=.11,r=.016)
    for z,w1,t in ((m-.02,w+.12,.08),(m+.08,w+.26,.12)):       # it widens on corbels under the open top floor
        g.box(0.,0.,z,w1,w1,t,'Szürke kő')
    for h,n,seen in oldalak(g,w,w):
        for i in range(7):
            h.box((i-3)*.19,-.07,m-.1,.075,.15,.14,'Szürke kő')
    w2, z0, z1 = w+.2, m+.14, m+.92
    for k,(h,n,seen) in enumerate(oldalak(g,w2,w2)):
        boltsor(h.child(0.,.07),3,w2/3-.02,z0,z1,.14,.15,.62,'Vakolat','Homokkő',None,osztás=6)
        for s in (-1,1):
            h.box(s*(.5*w2-.06-.005*(k%2)),.055+.004*(k%2),.5*(z0+z1),.12,.13,z1-z0,'Szürke kő')
        korlát(h,[(-.6*w2+.16,.07,z0),(.6*w2-.16,.07,z0)],.2,k=.11,r=.016)
    g.box(0.,0.,z0+.01,w2-.1,w2-.1,.06,'Járda')
    g.box(0.,0.,.5*(z0+z1),.42,.42,z1-z0,'Meleg fény')
    f.light('Torony',(x,y-.45,z0+.42),7.,.1,'ffc27c')
    g.box(0.,0.,z1+.04,w2+.14,w2+.14,.1,'Homokkő')
    g.box(0.,0.,z1+.11,w2+.24,w2+.24,.06,'Homokkő')
    h = .5*w2+.1
    g.shape([(s*h,t*h,z1+.13) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(s*.5*h,t*.5*h,z1+.72) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(0.,0.,z1+2.05)],
            [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(i+4,(i+1)%4+4,8) for i in range(4)],'Cserép')
    for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
        k = g.child(s*.5*w2,t*.5*w2)
        eszterga(k,[(z0+.24,.05),(z0+.42,.15),(z1+.2,.15),(z1+.22,.19),(z1+.27,.19)],'Vakolat',10)
        eszterga(k,[(z1+.27,.2),(z1+.72,.02)],'Cserép',10)
        k.lump(0.,0.,z1+.76,.035,.035,.05,'Arany',n=6,bands=4)
    g.tube((0.,0.,z1+1.98),(0.,0.,z1+2.5),.03,'Vas',.012,6)
    g.lump(0.,0.,z1+2.14,.075,.075,.075,'Arany',n=8,bands=5)
    g.shape([(0.,0.,z1+2.34),(.26,.02,z1+2.38),(.26,.02,z1+2.46),(0.,0.,z1+2.5)],[(0,1,2,3)],'Arany')
    # The right wing with the great hall behind three tall arches.
    x0, x1, y0, y1, e = 2.55, 4.95, -.3, 2.9, 2.65
    g = falak(f,x0,x1,y0,y1,e)
    b, l = x1-x0, y1-y0
    h = g.child(0.,-.5*l)
    lépcsős_orom(h,b,e,2.2,rng)
    nyereg(h,b,e,1.96,.1,l-.12,'Cserép')
    g.child(0.,.5*l,0.,180.).prism([(-.5*b,e),(.5*b,e),(0.,e+1.94)],.0,.14,'Vakolat')
    for i in range(3):
        ablak(h,(i-1)*.72,1.14,.46,1.2,rng,meleg=True,íves=True,fény='Ablak %d'%(5,3,5)[i])
    for i in range(4):
        ablak(h,(i-1.5)*.54,2.2,.29,.4,rng,meleg=True)
    for z,w,m,xs in ((3.06,.28,.36,(-.48,0.,.48)),(3.62,.27,.34,(-.24,.24)),(4.24,.2,.3,(0.,))):
        for x in xs:
            ablak(h,x,z,w,m,rng,meleg=True,d=-.012,íves=z > 4.1)
    k = g.child(.5*b,0.,0.,90.)
    for i in range(4):
        for z in (.8,1.4,2.05):
            ablak(k,(i-1.5)*.7,z,.31,.42,rng,meleg=True)
    for y in (-.55,.7):                      # dormers towards the waterfall
        q = g.child(.5*b,0.,0.,90.)
        tetőablak(q,y,.12,e+.14,.42,.4,.28,.9,rng)
        q = g.child(-.5*b,0.,0.,-90.)
        tetőablak(q,-y,.12,e+.14,.42,.4,.28,.9,rng)
    kémény(g,.62,.7,e+.8,e+2.35)
    # The round tower at the corner, over the rock.
    g = f.child(-4.6,-.25)
    r = .86
    eszterga(g,[(-1.9,1.12),(-.2,.97),(.42,.94)],'Szürke kő',22,teteje=False)
    eszterga(g,[(.42,.985),(.5,.985),(.5,r)],'Homokkő',22,teteje=False)
    eszterga(g,[(.45,r),(4.08,r)],'Vakolat',22,teteje=False)
    eszterga(g,[(2.52,r+.004),(2.52,r+.05),(2.6,r+.05),(2.6,r+.004)],'Homokkő',22,teteje=False)
    eszterga(g,[(3.9,r),(4.1,r+.14),(4.18,r+.14)],'Szürke kő',22,teteje=False)
    eszterga(g,[(4.16,r+.11),(4.78,r+.11)],'Vakolat',22,teteje=False)
    eszterga(g,[(4.74,r+.12),(4.8,r+.2),(4.88,r+.2)],'Homokkő',22,teteje=False)
    eszterga(g,[(4.86,r+.23),(5.3,.66),(7.35,.03)],'Cserép',22)
    for i in range(-4,5):                    # windows look out all round, those of the gallery lie close together
        a = 26.*i+(-6.)
        q = g.child((r+.11)*sin(radians(a)),-(r+.11)*cos(radians(a)),0.,a)
        ablak(q,0.,4.47,.24,.38,rng,'Homokkő',True,íves=True,osztás=False)
        q.box(0.,.02,4.02,.09,.24,.16,'Szürke kő')
    for z,m in ((.98,.44),(1.62,.42),(2.24,.38),(2.98,.42),(3.52,.34)):
        for a in (-62.,-14.,34.):
            q = g.child(r*sin(radians(a)),-r*cos(radians(a)),0.,a)
            ablak(q,0.,z,.27,m,rng,meleg=True,d=.005)
    for a in (-40.,20.,80.):                 # little dormers on the cone
        q = g.child(.74*sin(radians(a)),-.74*cos(radians(a)),0.,a)
        tetőablak(q,0.,-.04,5.1,.24,.2,.16,.4,rng)
    g.tube((0.,0.,7.28),(0.,0.,7.72),.028,'Vas',.012,6)
    g.lump(0.,0.,7.42,.07,.07,.07,'Arany',n=8,bands=5)
    # Lights at the foot of the walls. They reach up to the gables.
    for x,y,z,cél,watt in ((-3.2,-1.9,.35,(-3.4,-.3,3.),34.),(-.4,-2.2,.3,(-.5,.4,3.2),30.),(1.9,-2.,.3,(1.95,.2,5.),44.),(3.9,-1.8,.35,(3.8,-.3,2.8),34.),(-5.7,-1.7,.2,(-4.6,-.2,4.),30.)):
        f.light('Palota fény',(x,y,z),watt,.22,'ffc890',cél)


def asztal(f, rng, ernyő=None, k=1., székek=3):
    """A café table with chairs and perhaps a parasol."""
    f.tube((0.,0.,.0),(0.,0.,.2*k),.014*k,'Vas',n=5)
    eszterga(f,[(.2*k,.15*k),(.22*k,.15*k)],'Fehér',9)
    if ernyő:
        f.tube((0.,0.,.2*k),(0.,0.,.68*k),.012*k,'Fa világos',n=5)
        eszterga(f,[(.52*k,.4*k),(.54*k,.4*k),(.7*k,.02*k)],ernyő,8)
    a0 = rng.uniform(0.,6.28)
    for i in range(székek):
        a = a0+2*pi*i/székek
        g = f.child(.27*k*cos(a),.27*k*sin(a),0.,degrees(a)-90.)
        g.box(0.,0.,.1*k,.13*k,.13*k,.02*k,'Fa barna')
        g.box(0.,.065*k,.19*k,.13*k,.016*k,.13*k,'Fa barna')
        if rng.random() < .75:
            alak(g,rng,.4*max(.8,k),ül=.115*k)


def előudvar(rng):
    """The forecourt between the hotel and the balustrade: parasols, box trees and guests."""
    f = Frame('Előudvar')
    for v,r in ((-19.,6.05),(-9.5,6.1),(8.5,6.05),(27.,6.2)):
        x, d = köríven(r,v)
        asztal(f.child(x,d,Z0),rng,rng.choice(('Fehér','Lenvászon','Narancs')),.9)
    for v in (-27.5,-14.4,-4.4,3.6,13.6):
        x, d = köríven(6.35,v)
        k = Frame('Boxwood',x,d,Z0)
        k.box(0.,0.,.09,.24,.24,.18,'Homokkő')
        k.lump(0.,0.,.32,.17,.17,.19,'Sövény',rng,n=9,bands=6)
    for v in (-22.5,.4,18.):
        x, d = köríven(6.5,v)
        lámpa(x,d,Z0,.95,7.)
    népség('Sétálók',[(*köríven(r,v),Z0,k) for r,v,k in ((5.7,-14.,2),(5.75,-3.4,3),(5.5,3.,2),(5.8,13.,2),(5.9,21.5,2))],rng,.4)

# --- The forest railway ------------------------------------------------------------------------

ÍV = 2.15                                    # the pitch of the arches of the viaduct
ÍVEK = 10


def pályán(s):
    """A place on the track, looking along it towards the lake."""
    x, d, a, b = VÁGÁNY.hol(s)
    return x, d, degrees(atan2(b,a))


def viadukt(rng):
    """A viaduct of pale rubble in a curve over the bay, with the track on it."""
    f = Frame('Viadukt')
    s0 = KAPU+.2
    for i in range(ÍVEK):
        (x0,d0,*_), (x1,d1,*_) = VÁGÁNY.hol(s0+i*ÍV), VÁGÁNY.hol(s0+(i+1)*ÍV)
        m = hypot(x1-x0,d1-d0)
        g = f.child(.5*(x0+x1),.5*(d0+d1),0.,degrees(atan2(d0-d1,x0-x1)))
        boltsor(g,1,m+.05,1.,2.93,1.14,.5,1.7,'Viaduktkő','Szürke kő',None,0.,10,True,-1.)
        g.box(0.,0.,2.98,m+.09,1.36,.11,'Homokkő')
        for s in (-1,1):
            g.box(0.,s*.61,3.13,m+.07,.13,.2,'Viaduktkő')
            g.box(0.,s*.61,3.25,m+.08,.19,.05,'Homokkő')
        g.box(0.,0.,3.05,m+.08,1.08,.1,'Zúzott kő')
    for i in range(ÍVEK+1):                  # the piers stand out a little and widen in the water
        x, d, a, b = VÁGÁNY.hol(s0+i*ÍV)
        g = f.child(x,d,0.,degrees(atan2(-b,-a)))
        g.box(0.,0.,.95,.4,1.3,3.9,'Viaduktkő')
        g.box(0.,0.,-.3,.62,1.5,1.3,'Szürke kő')
        g.box(0.,0.,1.93,.52,1.4,.1,'Homokkő')
        for s in (-1,1):
            g.box(0.,s*.61,3.2,.34,.24,.36,'Viaduktkő')
            g.box(0.,s*.61,3.41,.4,.3,.06,'Homokkő')
    # Rails and sleepers, from inside the tunnel to beyond the edge of the picture.
    t = Frame('Vágány')
    s, vége = KAPU-1.6, VÁGÁNY.hossz-.4
    while s < vége:
        x, d, fok = pályán(s)
        t.child(x,d,0.,fok).box(0.,0.,3.115,.085,.58,.05,'Fa sötét')
        s += .235
    n = round((vége-KAPU+1.6)/.6)
    sor = [KAPU-1.6+(vége-KAPU+1.6)*i/n for i in range(n+1)]
    for o in (-.17,.17):
        for a,b in zip(sor,sor[1:]):
            t.beam((*VÁGÁNY.mellett(a,o),PÁLYA-.03),(*VÁGÁNY.mellett(b,o),PÁLYA-.03),.06,.034,'Sín')
    # On the far bank the line runs on through a cutting.
    s1 = s0+ÍVEK*ÍV
    p = [VÁGÁNY.mellett(s1+(VÁGÁNY.hossz-s1)*i/16,o) for i in range(17) for o in (-.95,.95)]
    mesh('Gravel',[xyz(x,d,3.07) for x,d in p],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(16)],'Zúzott kő')
    # Graze the inside of alternate arches and let the reflected light draw the curve.
    for i in range(0,ÍVEK,2):
        s = s0+(i+.5)*ÍV
        (x,d), (p,q) = VÁGÁNY.mellett(s,-1.5), VÁGÁNY.mellett(s,0.)
        f.light('Viadukt',(x,d,.33),21. if i < 6 else 15.,.32,'ffb965',(p,q,2.1))


def alagút(rng):
    """The mouth of the tunnel: a ring of dressed stone in the rock."""
    x, d, fok = pályán(KAPU)
    f = Frame('Alagút',x,d,0.,fok+90.)       # the front looks along the track
    r, v = .62, PÁLYA+.78
    n = 14
    for i in range(n):                       # voussoirs
        a, b = pi*i/n, pi*(i+1)/n
        q = 1.36 if i == 6 or i == 7 else 1.27
        f.prism([(r*cos(a),v+r*sin(a)),(q*r*cos(a)+.0,v+q*r*sin(a)),(q*r*cos(b),v+q*r*sin(b)),(r*cos(b),v+r*sin(b))],-.2,.5,'Szürke kő' if i%2 else 'Homokkő')
    for s in (-1,1):
        for k in range(5):
            w = .24 if k%2 else .17
            f.box(s*(r+.5*w),.05,2.98+.2*(k+.5),w,.5,.196,'Szürke kő' if k%2 else 'Homokkő')
    # A front of rubble round it, with a coping.
    boltsor(f,1,2.7,2.86,5.32,.36,2.7-2*r,v+r-2.86,'Viaduktkő',None,None,0.,10,False,-.7)
    f.box(0.,.0,5.36,2.86,.5,.12,'Homokkő')
    for s in (-1,1):
        f.box(s*1.35,.45,2.3,.16,1.1,6.,'Viaduktkő')
    # Dark within, so that the carriages come out of the night.
    ívek = [(r*cos(pi*i/10),v+r*sin(pi*i/10)) for i in range(11)]
    p = [(r,2.9)]+ívek+[(-r,2.9)]
    for (a,b),(c,e) in zip(p,p[1:]):
        f.face([(a,.1,b),(a,2.6,b),(c,2.6,e),(c,.1,e)],'Mélység')
    f.face([(a,2.6,b) for a,b in p],'Mélység')


def mozdony(f, rng):
    """A small tank engine of the forest railway, 1.7 m long, with the chimney at +x."""
    f.box(-.02,0.,.2,1.6,.44,.09,'Fekete')
    for s in (-1,1):
        f.box(s*.8,0.,.2,.05,.56,.11,'Piros')
        for t in (-1,1):
            f.tube((s*.82,t*.19,.2),(s*.89,t*.19,.2),.035,'Acél',.045,7)
        f.box(-.02,s*.3,.29,1.5,.08,.03,'Piros')
        for x in (-.36,0.,.36):
            f.tube((x,s*.185,.13),(x,s*.235,.13),.13,'Piros',n=14)
            f.tube((x,s*.235,.13),(x,s*.245,.13),.05,'Acél',n=8)
        f.beam((-.38,s*.262,.1),(.38,s*.262,.1),.035,.02,'Acél')
        f.box(.58,s*.25,.2,.2,.11,.12,'Fekete')
        f.beam((.0,s*.275,.11),(.58,s*.275,.2),.026,.016,'Acél')
        f.box(.17,s*.25,.44,.62,.13,.27,'Sötétzöld')       # the side tanks
        for z in (.34,.545):
            f.box(.17,s*.318,z,.56,.008,.014,'Sárga')
        f.box(.17,s*.25,.585,.64,.15,.02,'Fekete')
    f.tube((-.12,0.,.52),(.62,0.,.52),.185,'Sötétzöld',n=16)
    for x in (.1,.35,.58):
        f.tube((x,0.,.52),(x+.025,0.,.52),.192,'Arany',n=16)
    f.tube((.6,0.,.52),(.78,0.,.52),.195,'Fekete',n=16)
    f.tube((.78,0.,.52),(.8,0.,.52),.15,'Fekete',.12,14)
    f.tube((.8,0.,.52),(.815,0.,.52),.03,'Arany',n=8)
    eszterga(f,[(.68,.07),(.74,.052),(.94,.05),(.96,.085),(1.02,.085)],'Fekete',12,.66,0.)
    eszterga(f,[(.68,.1),(.78,.1),(.84,.07),(.86,.02)],'Arany',12,.34,0.)
    f.tube((.08,0.,.7),(.08,0.,.8),.03,'Arany',.02,8)
    f.box(.82,0.,.8,.09,.11,.12,'Fekete')
    f.tube((.862,0.,.8),(.885,0.,.8),.042,'Lámpafény',n=10)
    for s in (-1,1):                         # the lamps on the buffer beam
        f.tube((.8,s*.2,.32),(.85,s*.2,.32),.035,'Fehér',n=8)
    # The cab
    for s in (-1,1):
        f.box(-.44,s*.29,.45,.62,.03,.36,'Sötétzöld')
        for x in (-.73,-.15):
            f.box(x,s*.29,.78,.05,.03,.32,'Sötétzöld')
        f.box(-.44,s*.308,.46,.46,.008,.014,'Sárga')
        f.box(-.44,s*.29,.93,.62,.03,.05,'Sötétzöld')
    f.box(-.14,0.,.6,.03,.56,.66,'Sötétzöld')
    f.box(-.76,0.,.46,.03,.56,.38,'Sötétzöld')
    f.box(-.76,0.,.93,.03,.56,.05,'Sötétzöld')
    f.box(-.46,0.,.32,.6,.52,.04,'Fa barna')
    for i in range(6):                       # the arched roof
        a, b = -.36+.12*i, -.24+.12*i
        za, zb = 1.05-.6*a*a, 1.05-.6*b*b
        f.shape([(-.84,a,za),(-.04,a,za),(-.04,b,zb),(-.84,b,zb),(-.84,a,za-.03),(-.04,a,za-.03),(-.04,b,zb-.03),(-.84,b,zb-.03)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Fekete')
    f.box(-.68,0.,.52,.14,.5,.16,'Fekete')   # coal
    alak(f.child(-.4,-.16,.34,60.),rng,.46,'Sötétkék')
    f.light('Mozdony',(1.05,0.,.8),16.,.07,'ffdca0',(3.,0.,-.6))
    f.light('Mozdony fülke',(-.44,0.,.86),2.2,.06,'ffb060')


def kocsi(f, l, rng, szín_='Bordó', utasok=.8):
    """An open timber carriage with cross benches."""
    f.box(0.,0.,.23,l,.6,.07,'Fa sötét')
    for x in (-.32*l,.32*l):
        for s in (-1,1):
            for o in (-.13,.13):
                f.tube((x+o,s*.17,.1),(x+o,s*.21,.1),.1,'Fekete',n=10)
        f.box(x,0.,.13,.4,.3,.05,'Fekete')
    for s in (-1,1):
        f.tube((s*.5*l,0.,.21),(s*(.5*l+.06),0.,.21),.03,'Acél',.04,7)
        f.box(s*(.5*l-.015),0.,.44,.03,.6,.36,szín_)
    n = max(3,round(l/.31))
    for s in (-1,1):
        f.box(0.,s*.3,.41,l,.025,.3,szín_)
        f.box(0.,s*.3,.575,l,.05,.03,'Fa világos')
        f.box(0.,s*.316,.45,l-.1,.008,.02,'Sárga')
        for i in range(n+1):
            x = (i/n-.5)*(l-.06)
            f.box(x,s*.29,.78,.035,.035,.42,'Fa világos')
        f.box(0.,s*.29,.98,l,.04,.05,'Fa világos')
    for i in range(6):                       # the arched roof
        a, b = -.39+.13*i, -.26+.13*i
        za, zb = 1.1-.55*a*a, 1.1-.55*b*b
        f.shape([(-.52*l,a,za),(.52*l,a,za),(.52*l,b,zb),(-.52*l,b,zb),(-.52*l,a,za-.03),(.52*l,a,za-.03),(.52*l,b,zb-.03),(-.52*l,b,zb-.03)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Lenvászon')
    for i in range(n):                       # benches and passengers
        x = ((i+.5)/n-.5)*(l-.06)
        f.box(x,0.,.36,.1,.54,.02,'Fa világos')
        if i%2:
            f.lump(x,0.,1.0,.035,.035,.03,'Lámpafény',n=8,bands=4)
        for y in (-.17,.0,.17):
            if rng.random() < utasok:
                alak(f.child(x,y,.27,90. if i%3 else -90.),rng,.44,ül=.105)


VONAT = 3.95, 1.93, -.13, -2.15                 # metres past the tunnel mouth: engine and carriages


def vonat(rng):
    for k,s in enumerate(VONAT):
        x, d, fok = pályán(KAPU+s)
        f = Frame('Erdei vasút',x,d,PÁLYA,fok)
        if k == 0:
            mozdony(f,rng)
        else:
            kocsi(f,1.86,rng,('Bordó','Sötétzöld','Bordó')[k-1])
            if k < 3:
                f.light('Kocsi',(0.,0.,.94),5.,.1,'ffbf78')
    x, d, fok = pályán(KAPU+VONAT[0])
    c, s = cos(radians(fok)), sin(radians(fok))
    # The smoke drifts back over the train, to the right in the picture.
    bd.plume('Erdei vasút',x+.66*c,d+.66*s,PÁLYA+1.,3.3,mouth=.085,lean=.95,wide=.2,haze=.02,seed=5,paint=False)


# --- Waterfall, cliffs and the walk below them ----------------------------------------------------

def zuhanyszín():
    """Falling water in threads, and foam where it lands."""
    g = bd._Graph(surface('Whitewater','4d7a76',.5))
    g.bs.inputs['Specular IOR Level'].default_value = .25
    út = g.node('Attribute',attribute_name='Folyás').outputs['Vector']
    hab = g.node('Attribute',attribute_name='Hab').outputs['Fac']

    def zaj(nyújtás, részlet):
        return g.node('TexNoise',g.node('VectorMath',út,nyújtás,operation='MULTIPLY').outputs[0],None,1.,részlet,.6).outputs[0]
    szál = g.math('ADD',g.math('MULTIPLY',zaj((7.5,.5,1.),3.),.6),g.math('MULTIPLY',zaj((22.,1.1,1.),2.),.4))
    rész = g.node('MapRange',szál,g.math('SUBTRACT',.86,g.math('MULTIPLY',hab,.62)),g.math('SUBTRACT',1.,g.math('MULTIPLY',hab,.6)),0.,1.,interpolation_type='SMOOTHSTEP').outputs[0]
    fehér = g.blend(sáv(g,zaj((13.,.35,1.),3.),.36,.6),color('a9c4c6'),color('fdfefc'))
    g.set(g.bs.inputs['Base Color'],g.blend(rész,color('3c564c'),fehér))
    b = g.node('Bump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .5, .05
    g.set(b.inputs['Height'],szál)
    g.set(g.bs.inputs['Normal'],b.outputs[0])
    # The white threads let some light through from behind. At night the floodlight does the rest.
    for frame,phase in moments:
        key(g.bs.inputs['Emission Color'],'default_value',color({'evening':'ffe6d2','dawn':'ffe0d6'}.get(phase,'dcebf0'),{'night':.035,'dusk':.04,'dawn':.08,'evening':.1,'day':.03}[phase]),frame)
    g.set(g.bs.inputs['Emission Strength'],rész)


PEREM = 1.8, 3.2                           # the stretch of the rock over which the brook falls, metres along it


def sziklák():
    """The mossy wall of the waterfall and the pale cliffs to the right of it. Returns the points on both."""
    def magas(s):
        x, d, a, b = SZIKLAFAL.hol(s)
        q = SZIKLAFAL.mellett(s,-2.)
        return float(np.interp(x,(4.7,5.4,6.2,6.9,7.7,8.8,10.,30.),(2.5,2.75,3.45,3.6,3.72,4.1,-9.,-9.))) if x < 9.4 else float(talaj(*q))+.12+.34*max(0.,float(bd._fractal(.8*s,3.3,6,3)))+.5*float(np.interp(x,(9.4,11.,14.,19.,24.),(.4,.9,1.2,.9,.4)))
    return sziklafal(SZIKLAFAL,magas,0.,SZIKLAFAL.hossz,dőlés=.13,hullám=.5,üregek=((BARLANG,.3,1.5,1.6,1.3),),
                     moha=lambda s,h: .62*np.exp(-((s-2.5)/2.)**2)-.5*np.exp(-((s-5.8)/.8)**2)-.12*(s > 6.),mag=4)


BARLANG = 13.6                               # the cave, metres along the foot of the rock


def zuhatag(rajta):
    """The Szinva falls over the rock into its pool."""
    zuhanyszín()
    a, b = PEREM
    lip = min(rajta(a+(b-a)*(.08+.84*j/16),9.)[2] for j in range(17))-.1
    fátyol(rajta,a,b,lip,17,.75)
    for s,z in ((1.12,1.9),(1.5,2.6),(3.62,2.7),(4.05,1.5)):      # thin side falls over the moss
        fátyol(rajta,s-.13,s+.13,z,4,.35)
    # The brook above it, coming out of the wood.
    s = .5*(a+b)
    x, d, tx, td = SZIKLAFAL.hol(s)
    vs, us, hs = [], [], []
    for i in range(9):
        k = i/8
        for j in range(5):
            o = (j/4-.5)*(.96-.3*k)
            c = .25+1.15*k
            vs.append(xyz(x+o*tx-c*td+.25*k*k,d+o*td+c*tx,lip+.07+.1*k))
            us.append((s+o,9.+c,0.))
            hs.append(.95-.1*k)
    ob = mesh('Szinva',vs,[(5*i+j,5*i+j+1,5*i+j+6,5*i+j+5) for i in range(8) for j in range(4)],'Whitewater',True)
    ob.data.attributes.new('Folyás','FLOAT_VECTOR','POINT').data.foreach_set('vector',[q for v in us for q in v])
    ob.data.attributes.new('Hab','FLOAT','POINT').data.foreach_set('value',hs)
    f = Frame('Vízesés')
    cél = f.p(x+.6*td,d-.6*tx,1.9)
    lamp('Vízesés',f.p(x-.9,d-2.7,.35),30.,.2,'bfe0f2',cél)
    lamp('Vízesés',f.p(x+1.3,d-2.5,.35),22.,.2,'bfe0f2',cél)
    k = Frame('Bank scrub • sziklák')
    for u,c in ((-.72,.35),(-.68,.9),(-.55,1.5),(.7,.4),(.66,1.),(.5,1.55),(0.,1.75)):
        p, q = x+u*tx-c*td, d+u*td+c*tx
        bozót(k,p,q,max(hol(p,q),lip-.1)-.05,.3,Random(round(90*u+7*c)),('Zöld','Bokor','Narancs')[round(9*c)%3],3,16)
    kövek(Frame('Part menti kövek'),[(x+u*tx-c*td,d+u*td+c*tx,z,r) for u,c,z,r in ((-.6,.12,lip+.02,.2),(.62,.15,lip+.02,.22),(-1.1,-.75,.0,.34),(-.7,-1.25,-.05,.24),(1.15,-.7,.0,.36),(1.5,-1.1,-.05,.26),(.75,-1.35,-.06,.2),(-1.6,-.6,.02,.3))],Random(3))


def fátyol(rajta, a, b, lip, n, tágul):
    """One veil of water between a and b metres along the rock, from the lip down to the pool."""
    P, U, H, m = [], [], [], 46 if n > 9 else 26
    for j in range(n):
        t = j/(n-1)
        s = a+(b-a)*(.08+.84*t)
        x, d, _, _ = SZIKLAFAL.hol(s)
        _, _, tx, td = SZIKLAFAL.hol(.5*(a+b))
        nx, nd = td, -tx                     # out of the rock
        ki = -9.
        sor = []
        for i in range(m):
            q = i/(m-1)
            z = lip+.07-(lip+.12)*q**1.25
            rx, rd, *_ = rajta(s,z)
            ki = max(ki,(rx-x)*nx+(rd-d)*nd+.07)
            szét = (t-.5)*tágul*q                # it widens as it falls
            sor.append((x+ki*nx+szét*tx,d+ki*nd+szét*td,z))
            U.append((s+szét,z*1.,0.))
            H.append(.4+.36*sin(pi*t)**.7+.12*max(0.,1.-9.*q)+.2*q**3)
        P += [xyz(*p) for p in sor]
    ob = mesh('Szinva-vízesés',P,[(j*m+i+1,j*m+i,(j+1)*m+i,(j+1)*m+i+1)[::-1] for j in range(n-1) for i in range(m-1)],'Whitewater',True)
    ob.data.attributes.new('Folyás','FLOAT_VECTOR','POINT').data.foreach_set('vector',[q for v in U for q in v])
    ob.data.attributes.new('Hab','FLOAT','POINT').data.foreach_set('value',H)


def kövek(f, helyek, rng, mat='Mészkő', faj=None):
    """Loose blocks: (x, d, z, size)."""
    for x,d,z,r in helyek:
        n, k = 7, rng.uniform(0.,6.28)
        gy = [[(x+r*w*cos(k+2*pi*i/n)*rng.uniform(.8,1.15),d+r*w*sin(k+2*pi*i/n)*rng.uniform(.8,1.15),z+h*r*rng.uniform(.9,1.1)) for i in range(n)] for w,h in ((.95,-.4),(1.05,.15),(.72,.52))]
        f.shape(gy[0]+gy[1]+gy[2]+[(x,d,z+.6*r)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in (0,1) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],mat)


def gyaloghíd(rng):
    """The arched wooden footbridge below the fall."""
    a, b = (5.25,-4.15,Z2+.03), (9.75,-7.55,.45)
    m = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame('Fahíd',a[0],a[1],0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = 26
    def z(t):
        return a[2]+(b[2]-a[2])*t+.62*4*t*(1.-t)
    for s in (-1,1):                         # two laminated arches carry the deck
        for i in range(n):
            p, q = i/n, (i+1)/n
            f.beam((m*p,s*.27,z(p)-.12),(m*q,s*.27,z(q)-.12),.15,.08,'Fa barna')
    k = round(m/.13)
    for i in range(k):
        t = (i+.5)/k
        g = (z(t+.01)-z(t-.01))/(.02*m)
        w = m/k-.016
        f.shape([(m*t+u*.5*w,y,z(t)+u*.5*w*g+o) for o in (-.02,.02) for u in (-1,1) for y in (-.36,.36)],[(0,1,3,2)[::-1],(4,6,7,5),(0,4,5,1)[::-1],(2,3,7,6)[::-1],(0,2,6,4),(1,5,7,3)],'Deszka' if i%3 else 'Fa világos')
    p = 12
    for s in (-1,1):
        for i in range(p+1):
            t = i/p
            f.box(m*t,s*.335,z(t)+.15,.05,.05,.42,'Fa barna')
        for i in range(p):
            t, u = i/p, (i+1)/p
            f.beam((m*t,s*.335,z(t)+.36),(m*u,s*.335,z(u)+.36),.05,.075,'Fa világos')
            f.beam((m*t,s*.33,z(t)+.06),(m*u,s*.33,z(u)+.32),.022,.022,'Fa barna')
            f.beam((m*t,s*.341,z(t)+.32),(m*u,s*.341,z(u)+.06),.022,.022,'Fa barna')
        for t in (0.,1.):
            f.box(m*t,s*.42,.45,.3,.24,.7,'Terméskő')
            f.box(m*t,s*.42,.82,.36,.3,.06,'Homokkő')
    for t,k in ((.3,2),(.52,2),(.74,1)):
        for i in range(k):
            ember(f.child(m*t+.17*i,.05+.12*(-1)**i,z(t)+.02,rng.uniform(-30.,30.)+(150. if k == 2 else 90.)),rng,.42)
    for x,d in ((a[0]-.2,a[1]-.62),(b[0]+.55,b[1]-.3)):
        lámpa(x,d,max(.45,hol(x,d)),1.05,9.)


def mászók(rajta, rng):
    """Climbers on the cliff, each on a rope."""
    f = Frame('Mászók')
    for s,z,felső,ki in ((11.4,2.2,'Piros',.0),(16.4,2.7,'Sárga',.0),(17.5,1.5,'Kék',.0),(20.6,2.3,'Narancs',.0)):
        x, d, h, fok = rajta(s,z,.1)
        g = f.child(x,d,z,fok+180.)          # facing the rock
        bőr = rng.choice(('Bőr','Barna bőr'))
        láb = rng.choice(('Farmer','Szürke gyapjú','Olajzöld'))
        g.tube((0.,-.01,.0),(0.,.0,.17),.05,felső,.062,7)
        g.lump(0.,.0,.245,.036,.04,.045,bőr,n=7,bands=4)
        g.lump(0.,-.004,.262,.044,.046,.036,rng.choice(('Fehér','Narancs','Türkiz')),n=7,bands=4)
        for t,(hx,hz),(lx,lz) in ((-1,(-.13,.31),(-.12,-.17)),(1,(.09,.2),(.09,-.24))):
            g.tube((t*.055,.0,.155),(hx*.8,-.03,.5*(hz+.15)),.021,felső,n=5)
            g.tube((hx*.8,-.03,.5*(hz+.15)),(hx,.05,hz),.017,bőr,n=5)
            g.tube((t*.03,-.01,.01),(lx*1.15,-.045,.45*lz),.027,láb,n=5)
            g.tube((lx*1.15,-.045,.45*lz),(lx,.05,lz),.021,láb,n=5)
        # The rope runs up to a bolt and down to the belayer on the walk.
        tx, td, th, _ = rajta(s+.15,9.,.05)
        q = [rajta(s+.15*k/8,z+(th-z)*k/8,.075) for k in range(1,9)]
        f.line([(x,d,z+.03)]+[(a,b,c) for a,b,c,_ in q],.0075,'Kötél',3)
        lx, ld, _, _ = rajta(s-.12,.5,.6)
        f.line([(x,d,z+.02),(.5*(x+lx)+.04,.5*(d+ld)-.05,.5*z+.3),(lx,ld,.66)],.0075,'Kötél',3)
        alak(f.child(lx,ld,max(.42,hol(lx,ld)),fok+180.),rng,.42,kéz=(0.,-.1,.28))


def sétány(rajta, rng):
    """The walk below the cliffs: benches, lamps, hikers and the light in the cave."""
    for s in (1.6,5.6,9.4,13.2):
        x, d = SÉTA.mellett(s,-.8)
        lámpa(x,d,hol(x,d),1.05,8. if s < 10. else 0.)
    for s in (3.4,7.4,11.4):
        x, d, a, b = SÉTA.hol(s)
        p, q = SÉTA.mellett(s,-1.2)
        pad(Frame('Padok',p,q,hol(p,q),degrees(atan2(b,a))),.7)
    népség('Sétálók',[(*SÉTA.mellett(s,-1.25-.35*sin(9.*s)),None,k) for s,k in ((2.4,2),(4.6,3),(6.4,1),(8.4,2),(10.6,2),(12.4,3))],rng,.42)
    f = Frame('Fahíd')                       # a rustic rail along the water
    n = 15
    p = [SÉTA.mellett(.5+(SÉTA.hossz-1.)*i/n,-.42) for i in range(n+1)]
    for i,(x,d) in enumerate(p):
        z = hol(x,d)
        f.tube((x,d,z-.1),(x,d,z+.36),.034,'Fa barna',n=5)
        if i:
            a, o = p[i-1]
            for h in (.17,.31):
                f.tube((a,o,hol(a,o)+h),(x,d,z+h),.02,'Fa világos',n=4)
    b = Frame('Bank scrub • part')
    for i in range(15):
        s = .7+(SÉTA.hossz-1.2)*(i+rng.random())/15
        x, d = SÉTA.mellett(s,rng.uniform(-.1,.25))
        if i%3 == 1:
            kövek(f,[(x,d,hol(x,d),rng.uniform(.16,.3))],rng)
        else:
            bozót(b,x,d,hol(x,d)-.05,rng.uniform(.2,.34),rng,rng.choice(('Bokor','Zöld','Arany','Nád')),3,14)
    x, d, z, fok = rajta(BARLANG,.8,.5)
    f = Frame('Barlang',x,d,0.,fok)
    f.light('Barlang',(0.,.7,.9),5.,.12,'ffa850')
    for s in (-1,1):                         # a low fence before the cave
        f.line([(s*.45,-.45,.42),(s*.45,-.45,.74)],.02,'Fa barna',5)
        f.line([(s*1.15,-.3,.42),(s*1.15,-.3,.74)],.02,'Fa barna',5)
        f.line([(s*.45,-.45,.7),(s*1.15,-.3,.7)],.016,'Fa világos',5)
    népség('Sétálók',[(*f_xy(f,.1,-.5),.44,2)],rng,.42)


def f_xy(f, x, d):
    a, b, _ = helyi(f.p(x,d,0.))
    return a, b

# --- Boats and the landing stage ------------------------------------------------------------------

def félszélesség(t, b, tat=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42:
        return b/2*(tat+(1-tat)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.02,cos(((t-.42)/.58)**1.7*pi/2))


def csónak(f, l, szín_, rng, evezős=None, utasok=(), evező=True, csík='Fehér', lámpás=0.):
    """An open rowing boat afloat at z = 0 with its bow at +x."""
    b, h = .36*l, .13*l
    n, last = 12, None
    for i in range(n+1):
        t = i/n
        w = félszélesség(t,b,.72)
        top = h*(1.+.42*((t-.42)/.58)**2*(1. if t > .42 else .3))
        kül = [(0.,-.35*h),(.6*w,-.3*h),(.92*w,.1*h),(.99*w,.7*top),(1.05*w,top)]
        bel = [(.94*w,top),(.86*w,.55*top),(.6*w,.16*h),(0.,.14*h)]
        # Inset the lining at both ends so it cannot share the transom's plane.
        x = (t-.5)*l
        belső = x+(.014*l if i == 0 else -.009*l if i == n else 0.)
        sor = [[(x,s*y,z) for y,z in kül]+[(belső,s*y,z) for y,z in bel] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,sor)):
                for j,m in enumerate((szín_,szín_,szín_,csík,'Fa világos','Fa világos','Fa világos','Deszka')):
                    lap_ = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(lap_ if k == 0 else lap_[::-1],m)
        if i in (0,n):
            # Close the stern and the narrow stem in strips, including the top rail.
            a,b_ = sor if i else sor[::-1]
            for j in range(8):
                lap_ = [a[j],b_[j],b_[j+1],a[j+1]]
                if j in (0,7):
                    lap_.pop(0 if j == 0 else -1)
                f.face(lap_,szín_ if j < 3 else csík if j == 3 else 'Fa világos')
        last = sor
    for x in (-.32,-.02,.24):
        f.box(x*l,0.,.72*h,.08*l,.9*2*félszélesség(x+.5,b,.72),.016*l,'Fa világos')
    if lámpás:                               # a lantern on the bow
        f.tube((.4*l,0.,h),(.4*l,0.,h+.14*l),.006*l,'Vas',n=5)
        f.lump(.4*l,0.,h+.16*l,.02*l,.02*l,.026*l,'Lámpafény',n=8,bands=5)
        f.light('Csónaklámpa',(.345*l,0.,h+.17*l),lámpás,.09,'ffc27c')
    ül = .74*h
    if evezős:                               # the rower looks aft and holds both oars
        alak(f.child(-.02*l,0.,ül,-90.),rng,.3*l,evezős,ül=.01*l,kéz=(0.,-.09*l,.111*l),fogás=.04*l)
    for x,turn,kabát in utasok:
        alak(f.child(x*l,0.,ül,turn),rng,.29*l,kabát,ül=.01*l)
    if evező:
        for s in (-1,1):
            if not evezős:
                f.tube((-.1*l,s*.05*l,ül+.03*l),(.34*l,s*.09*l,ül+.05*l),.0085*l,'Fa világos',n=5)
                continue
            # A single straight shaft from the grip through the brass crutch to the blade.
            def rúd(y):
                return ((-.11+.31*(y-.04)/.46)*l,s*y*l,(.2072-.2192*(y-.04)/.46)*l)
            f.tube(rúd(.027),rúd(.49),.0085*l,'Fa világos',n=6)
            f.box(*rúd(.181),.027*l,.018*l,.031*l,'Arany')
            f.beam(rúd(.433),rúd(.58),.044*l,.012*l,'Fehér')
            # Broken, tapering rings left where each blade has caught the surface.
            def pont(t, w):
                return ((.17+1.38*w*cos(t))*l,s*(.49+w*sin(t))*l,.004)
            for r,szög in ((.074,.14),(.126,2.95)):
                for j in range(9):
                    a, b_ = szög+.28*j, szög+.28*(j+1)
                    ív = [pont(a,r),pont(b_,r)]
                    if j < 8:
                        ív.append(pont(b_,r+.012*sin((j+1)*pi/9)))
                    if j:
                        ív.append(pont(a,r+.012*sin(j*pi/9)))
                    f.face(ív[::s],'Lenvászon')


def vízibicikli(f, l, rng, szín_='Piros', utasok=2):
    """A pedal boat on two floats, with two seats and a small paddle box."""
    for s in (-1,1):
        n, last = 9, None
        for i in range(n+1):
            t = i/n
            w = .115*l*min(1.,1.6*sin(pi*min(1.,max(.03,t*.97+.03)))**.6)
            nyom = .05*l*max(0.,(t-.75)/.25)**2
            c = [(-w,.1*l),(-w,.03*l),(-.6*w,-.05*l),(.6*w,-.05*l),(w,.03*l),(w,.1*l)]
            sor = [((t-.5)*l,s*.27*l+y,z+nyom) for y,z in c]
            if last:
                for j in range(5):
                    f.face([last[j],last[j+1],sor[j+1],sor[j]][::-1],szín_ if j in (0,1,3,4) else 'Fehér')
                f.face([last[5],last[0],sor[0],sor[5]][::-1],'Fehér')
            else:
                f.face(sor[::-1],szín_)
            last = sor
        f.face(last,szín_)
    f.box(-.02*l,0.,.11*l,.72*l,.5*l,.03*l,'Fehér')
    f.box(-.38*l,0.,.13*l,.16*l,.24*l,.13*l,szín_)
    f.box(.26*l,0.,.16*l,.12*l,.4*l,.1*l,szín_)
    for s in (-1,1):
        f.box(-.12*l,s*.13*l,.16*l,.2*l,.2*l,.06*l,szín_)
        f.box(-.232*l,s*.13*l,.27*l,.04*l,.184*l,.22*l,szín_)
        if (s > 0 and utasok) or utasok > 1:
            alak(f.child(-.14*l,s*.13*l,.16*l,90.),rng,.37*l,ül=.03*l,kéz=(0.,-.1*l,.1*l))
    f.tube((.2*l,0.,.2*l),(.12*l,0.,.31*l),.012*l,'Acél',n=5)


def tőkés(f, k, gácsér=True):
    """A mallard at rest on the water."""
    f.lump(0.,0.,.05*k,.27*k,.12*k,.1*k,'Lenvászon' if gácsér else 'Barna haj',n=10,bands=6)
    f.lump(.17*k,0.,.07*k,.1*k,.09*k,.09*k,'Bordó' if gácsér else 'Fa barna',n=8,bands=5)
    f.tube((.2*k,0.,.08*k),(.24*k,0.,.21*k),.04*k,'Sötétzöld' if gácsér else 'Fa barna',.045*k,7)
    f.lump(.26*k,0.,.235*k,.065*k,.05*k,.05*k,'Sötétzöld' if gácsér else 'Fa barna',n=8,bands=5)
    f.box(.345*k,0.,.22*k,.075*k,.04*k,.018*k,'Sárga')
    f.shape([(-.22*k,.05*k,.08*k),(-.22*k,-.05*k,.08*k),(-.36*k,0.,.14*k)],[(0,2,1),(0,1,2)],'Fekete')


def stég(név, a, b, w, z0, rng, köz=.2):
    """A plank jetty on piles from a to b. Returns its frame and length."""
    m = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame(név,a[0],a[1],z0,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    for s in (-1,1):
        f.box(.5*m,s*.36*w,-.075,m-.06,.09,.1,'Cölöp')
    n = round(m/köz)
    for k in range(n):
        f.box(m*(k+.5)/n,rng.uniform(-.015,.015),rng.uniform(-.004,.004),m/n-.02,w,.045,'Deszka' if k%5 else 'Fa világos')
    k = max(1,round(m/1.5))
    for i in range(k+1):
        for s in (-1,1):
            u = m*i/k+(.08 if i == 0 else -.08 if i == k else 0.)
            f.tube((u,s*.53*w,-z0-.7),(u,s*.53*w,.12 if i%2 else .26),.055,'Cölöp',n=7)
    return f, m


CSÓNAKHÁZ = -6.75, -33.6, 24.                # the boathouse: x, d and its turn


def csónakház(rng):
    """The boathouse on piles, in dark timber with white trim, its landing stage and the boats for hire."""
    x, d, fok = CSÓNAKHÁZ
    z0 = .52
    f = Frame('Csónakház',x,d,z0,fok)
    b, l, e, r = 3.5, 2.7, 1.32, 1.02
    f.box(0.,0.,-.05,b+.2,l+.2,.1,'Cölöp')
    for i in range(4):
        for j in range(3):
            f.tube(((i/3-.5)*b,(j/2-.5)*l,-1.2),((i/3-.5)*b,(j/2-.5)*l,-.05),.075,'Cölöp',n=7)
    for i,(g,m,seen) in enumerate(oldalak(f,b,l)):
        g.face([(-.5*m,0.,0.),(.5*m,0.,0.),(.5*m,0.,e),*([(0.,0.,e+r*.98)] if i%2 else []),(-.5*m,0.,e)],'Fa barna')
        if not seen:
            continue
        for k in range(int(m/.17)):          # battens
            g.box(-.5*m+.1+.17*k,-.01,.5*e,.03,.02,e-.08,'Fa sötét')
        for s in (-1,1):
            g.box(s*(.5*m-.04),-.018,.5*e,.1,.05,e,'Fehér')
        if i == 0:                           # two boat doors and a window for the tickets
            for u in (-.98,.32):
                g.box(u,-.03,.5,1.04,.05,.98,'Fehér')
                tábla(g,u,-.062,.49,.92,.9,'Mélység' if u < 0. else 'Sötétzöld')
                if u > 0.:
                    for s in (-1,1):
                        g.beam((u-.42,-.07,.5-s*.38),(u+.42,-.07,.5+s*.38),.05,.012,'Fehér')
            ablak(g,1.34,.78,.42,.44,rng,'Fehér',True,fény='Ablak 5')
            csónak(g.child(-.98,.5,.12,-90.),1.5,'Világoskék',rng,evező=False)
        elif i == 1:
            ablak(g,-.5,.78,.42,.46,rng,'Fehér',True)
            ablak(g,.55,.78,.42,.46,rng,'Fehér',True)
            ablak(g,0.,e+.34,.3,.32,rng,'Fehér',True)
        elif i == 3:
            ablak(g,0.,.78,.5,.46,rng,'Fehér',True)
            ablak(g,0.,e+.34,.3,.32,rng,'Fehér')
    nyereg(f.child(0.,0.,0.,90.),l,e,r,-.5*b-.26,.5*b+.26,'Zsindely',.24,.06)
    for s in (-1,1):                         # carved barge boards
        for t in (-1,1):
            f.beam((s*(.5*b+.27),t*(.5*l+.25),e-.16),(s*(.5*b+.27),0.,e+r+.02),.08,.13,'Fehér')
        f.box(s*(.5*b+.27),0.,e+r+.12,.05,.05,.36,'Fehér')
    f.box(0.,0.,e+r+.07,b+.5,.09,.05,'Fa sötét')
    pavillon = f.child(-.4,-.1,e+r)
    pavillon.box(0.,0.,.12,.42,.42,.36,'Fehér')
    eszterga(pavillon,[(.3,.4),(.62,.03)],'Zsindely',4)
    zászló(f.child(1.5,0.,e+r+.98),.62,'Zászló',-14.)
    f.tube((1.5,0.,e+r),(1.5,0.,e+r+1.02),.016,'Fehér',.01,6)
    f.lump(1.5,0.,e+r+1.03,.03,.03,.03,'Arany',n=7,bands=4)
    # The deck around it.
    for k in range(20):
        f.box(0.,-.5*l-.12-(k+.5)*.075,rng.uniform(-.003,.003),b+1.5,.062,.05,'Deszka' if k%4 else 'Fa világos')
    for i in range(6):
        for y in (-.5*l-.2,-.5*l-1.56):
            f.tube(((i/5-.5)*(b+1.3),y,-1.2),((i/5-.5)*(b+1.3),y,-.03 if i not in (0,5) else .3),.06,'Cölöp',n=7)
    # Show timber in the deep shadow below the landing. The two
    # rubbing strakes span the piles and the braces reach the water.
    edge=-.5*l-1.56
    for h,tone in ((-.096,'Deszka'),(-.273,'Fa barna')):
        f.box(0.,edge-.073,h,b+1.432,.087,.137,tone)
    for i in range(5):
        u=(i/5-.5)*(b+1.3)
        f.beam((u,edge,-.56),(u+.96,edge,-.19),.086,.097,'Cölöp')
        for h in (-.096,-.273):
            f.tube((u,edge-.099,h),(u,edge-.129,h),.022,'Fa sötét',n=6)
    for s in (-1,1):
        f.box(s*2.464,edge+.673,-.099,.082,1.413,.138,'Deszka')
        f.light('Stég', (s*1.776,edge-.069,-.162),.57,.117,'ffd58b')
    f.light('Csónakház',(.7,-.5*l-.6,1.02),13.,.13,'ffb96c')
    for u in (-.33,1.0):
        f.lump(u,-.5*l-.1,1.12,.05,.05,.07,'Lámpafény',n=8,bands=5)
    pad(f.child(1.95,-.5*l-.42,.0),.75)
    alak(f.child(1.86,-.5*l-.42,.02),rng,.62,ül=.23)
    for u,v,t in ((-.35,-.95,30.),(.1,-1.05,-150.),(1.05,-1.2,100.)):
        alak(f.child(u,-.5*l+v,.03,t),rng,.64)
    for u in (-2.2,-1.9):                    # oars that lean on the wall
        f.tube((u,-.5*l-.28,.03),(u+.1,-.5*l-.03,1.2),.016,'Fa világos',n=5)
        f.box(u+.005,-.5*l-.27,.14,.07,.02,.24,'Fehér')
    # A jetty runs out from the deck, another one leads to the bank.
    c, s = cos(radians(fok)), sin(radians(fok))
    def ki(u, v):
        return x+u*c-v*s, d+u*s+v*c
    p, q = ki(2.3,-2.2), ki(6.1,-3.1)
    stég('Stég',p,q,.72,z0,rng)
    stég('Stég',ki(-1.9,-.9),(-11.6,-35.2),.66,z0,rng)
    lámpa(*ki(5.75,-2.75),z0,1.15,8.)
    alak(Frame('Csónakház',*ki(4.6,-2.72),z0+.02,fok+20.),rng,.64)
    alak(Frame('Csónakház',*ki(4.25,-2.62),z0+.02,fok-160.),rng,.62)
    # Boats for hire along the stage.
    g = Frame('Csónakok')
    for u,v,l_,t,k in ((2.95,-3.45,2.3,-88.,'Kék'),(3.95,-3.6,2.3,-80.,'Piros'),(4.95,-3.95,2.3,-84.,'Sárga')):
        a, o = ki(u,v)
        csónak(g.child(a,o,.02,fok+t),l_,k,rng)
    for u,v,t in ((3.3,-1.2,96.),(4.45,-1.35,88.)):
        a, o = ki(u,v)
        vízibicikli(g.child(a,o,.02,fok+t),1.75,rng,'Piros',0)


def vízen(f, x, d, turn, l, sodor=0.):
    """A place on the water for a boat of length l."""
    if sodor:
        útban.append((x,d,turn,l,sodor))
    return f.child(x,d,.015,turn)


def hajók(rng):
    """Boats out on the lake. The middle stays free for the reflection of the hotel."""
    f = Frame('Csónakok')
    csónak(vízen(f,2.4,-46.4,158.,3.3,.55),3.3,'Kék',rng,'Lenvászon',((-.33,90.,'Piros'),(.24,-90.,'Sárga')),lámpás=7.)
    csónak(vízen(f,4.6,-32.5,28.,2.7,.45),2.7,'Zöld',rng,'Narancs',((-.33,90.,'Kék'),),lámpás=5.)
    csónak(vízen(f,-1.6,-22.5,200.,2.4,.4),2.4,'Fehér',rng,'Piros',((-.33,90.,'Türkiz'),),csík='Piros',lámpás=4.)
    csónak(vízen(f,-15.8,-27.2,12.,2.5,.4),2.5,'Bordó',rng,'Fehér',((-.33,90.,'Sárga'),))
    csónak(vízen(f,17.4,-20.6,165.,2.5,.4),2.5,'Türkiz',rng,'Bordó',((-.33,90.,'Fehér'),))
    for x,d,t,l,k in ((-3.3,-43.4,28.,2.4,'Piros'),(6.3,-22.,190.,2.1,'Piros'),(12.6,-17.4,20.,2.,'Piros'),(-11.2,-20.4,170.,2.,'Piros')):
        vízibicikli(vízen(f,x,d,t,l,.5),l,rng,k)
    g = Frame('Récék')
    for x,d,t,k in ((-2.7,-57.6,20.,1.),(-3.35,-57.1,38.,0.),(-3.1,-58.3,5.,1.),(5.6,-40.2,150.,1.),(6.3,-39.7,165.,0.),(6.5,-40.8,140.,0.),(8.1,-12.4,30.,1.),(8.7,-12.1,50.,0.)):
        tőkés(vízen(g,x,d,t,.5,.25),.95 if d < -50. else 1.05,bool(k))


# --- The near banks -------------------------------------------------------------------------------

def nád(f, x, d, w, l, n, h, rng, z=0.):
    """A bed of golden reeds."""
    for _ in range(n):
        a, q = rng.uniform(0.,6.283), sqrt(rng.random())
        p, o = x+w*q*cos(a), d+l*q*sin(a)
        k, dől, irány = h*rng.uniform(.65,1.1), rng.uniform(.03,.22), rng.gauss(.4,.8)
        u, v = cos(irány), sin(irány)
        s, b = 'Nád %d'%rng.choice((1,2,3,3,4,4,5)), .02*h+.008
        z0 = max(z-.06,min(hol(p,o),.8))-.04
        f.face([(p-b*v,o+b*u,z0),(p+b*v,o-b*u,z0),(p+dől*k*u,o+dől*k*v,z0+k)],s)
        f.face([(p+b*v,o-b*u,z0),(p-b*v,o+b*u,z0),(p+dől*k*u,o+dől*k*v,z0+k)],s)
        if rng.random() < .25:
            f.lump(p+dől*k*u,o+dől*k*v,z0+k,.022*h+.008,.022*h+.008,.09*h,'Nád 0',n=5,bands=3)


def páfrány(f, x, d, z, k, rng, faj='Arany'):
    """Autumn bracken: a rosette of arching fronds."""
    for i in range(9):
        a, h, m = .7*i+rng.uniform(-.2,.2), k*rng.uniform(.5,.8), k*rng.uniform(.7,1.1)
        u, v = cos(a), sin(a)
        p = [(x+m*t*u,d+m*t*v,z+h*sin(2.2*t)) for t in (0.,.33,.66,1.)]
        for j,(q,r) in enumerate(zip(p,p[1:])):
            w0, w1 = k*(.16,.2,.13)[j], k*(.2,.13,.02)[j]
            f.face([(q[0]-w0*v,q[1]+w0*u,q[2]),(q[0]+w0*v,q[1]-w0*u,q[2]),(r[0]+w1*v,r[1]-w1*u,r[2]),(r[0]-w1*v,r[1]+w1*u,r[2])],'%s %d'%(faj,rng.choice((1,2,3,3,4))))


def közeli_part(rng):
    """The frame of the picture: a copper beech on the right, a golden one on the left, firs, bracken, reeds and boulders."""
    bükk(8.3,-49.6,7.2,3.,rng,'Réz',ágak=12,csomók=12,levél=40,koko=(.26,.46))
    bükk(-9.6,-55.4,6.6,2.7,rng,'Arany',ágak=11,csomók=11,levél=38,koko=(.26,.46))
    bükk(13.6,-55.,8.4,3.5,rng,'Narancs',ágak=11,csomók=10,levél=30)
    bükk(-14.6,-51.5,8.6,3.4,rng,'Réz',ágak=11,csomók=10,levél=30)
    bükk(-13.2,-61.,6.2,2.7,rng,'Bor',ágak=9,csomók=8,levél=26)
    bükk(15.2,-63.,6.4,2.9,rng,'Arany',ágak=9,csomók=8,levél=26)
    f, g = Frame('Fatörzsek'), Frame('Pine foliage • part')
    for x,d,h in ((11.4,-44.6,8.2),(16.8,-47.4,9.4),(-12.4,-44.4,8.4),(-18.2,-55.8,9.),(-16.6,-43.4,9.6),(18.6,-56.,9.4),(-19.6,-46.6,8.6),(20.4,-50.2,8.2)):
        fenyő(f,g,x,d,hol(x,d),h,rng.choice((2,3)),rng,15,13)
    b = Frame('Bank scrub • part')
    for x,d,k in ((7.1,-52.4,.75),(7.9,-54.4,.85),(9.8,-57.6,1.),(8.,-46.4,.7),(9.9,-42.8,.85),(11.8,-38.8,.9),(-7.4,-57.4,.75),(-8.2,-60.4,.9),(-9.4,-51.4,.75),(-10.6,-47.2,.8),(-11.4,-40.6,.85),(-12.9,-33.6,.8),(13.2,-34.2,.8),(16.6,-30.4,.8),(9.3,-62.6,.95),(-9.9,-64.4,.95),(11.8,-65.6,1.),(-12.,-67.,1.)):
        bozót(b,x,d,hol(x,d),k,rng,rng.choice(('Bokor','Narancs','Bor','Arany')),3,30)
    p = Frame('Bank scrub • páfrány')
    for x,d,k in ((6.75,-56.,.62),(7.2,-58.4,.7),(7.4,-61.,.7),(8.6,-59.6,.75),(-7.1,-62.4,.7),(-7.7,-65.,.75),(-8.9,-58.2,.7),(-6.9,-59.6,.55),(9.,-50.8,.5),(9.7,-52.6,.6),(-10.8,-57.4,.65),(10.6,-61.2,.7),(-11.2,-63.6,.75),(8.3,-65.,.75)):
        páfrány(p,x,d,hol(x,d),k,rng,rng.choice(('Arany','Narancs','Bokor')))
    r = Frame('Bank scrub • nád')
    for x,d,w,l,n,h in ((5.9,-58.6,.42,1.6,90,1.),(6.1,-46.9,.5,1.1,70,.85),(-6.1,-64.6,.45,1.8,90,1.05),(-8.5,-49.2,.5,1.4,90,.95),(9.,-40.2,.5,1.,70,.85),(-10.1,-40.6,.4,1.2,70,.85),(12.8,-31.6,.9,.8,80,.8),(-13.4,-30.2,.9,.7,80,.8),(19.6,-25.8,1.,.8,70,.75),(-19.6,-26.4,1.,.7,70,.75)):
        nád(r,x,d,w,l,n,h,rng)
    kövek(Frame('Part menti kövek'),[(6.35,-55.6,.0,.42),(6.75,-54.7,.05,.3),(6.9,-49.9,.0,.36),(-6.75,-58.,.0,.42),(-7.3,-56.7,.05,.3),(-8.9,-50.7,.02,.34),(8.2,-44.9,.0,.36),(-10.35,-45.,.0,.38),(10.6,-38.,.0,.36),(-10.9,-36.2,.0,.3),(7.2,-61.8,.1,.4),(-6.8,-66.8,.1,.42)],rng)


# --- Woods on the slopes --------------------------------------------------------------------------

def erdők(rng):
    """Beeches in copper and gold with dark firs between them, on both sides of the lake and round the hotel."""
    f, g, k = Frame('Fatörzsek • lejtő'), Frame('Crown clusters • lejtő'), Frame('Pine foliage • lejtő')
    álló = []
    def szabad(x, d, r):
        if any((x-a)**2+(d-b)**2 < (.6*(r+c))**2 for a,b,c in álló):
            return False
        álló.append((x,d,r))
        return True
    for a,b,r in ((.6,2.6,4.),(-3.2,2.4,3.),(3.6,2.6,3.2),(-4.2,.4,1.6),(6.75,-1.6,1.),(7.2,.2,.7)):
        álló.append((a,b,r/.6))
    színek = ('Réz','Réz','Narancs','Narancs','Arany','Arany','Bor','Zöld')
    def erdő(darab, x0, x1, d0, d1, magas, feltétel, fenyves=.3):
        kész = próba = 0
        while kész < darab and próba < 40*darab:
            próba += 1
            x, d = rng.uniform(x0,x1), rng.uniform(d0,d1)
            if not feltétel(x,d) or not kép(x,d,1.):
                continue
            h = magas(x,d)*rng.uniform(.78,1.2)
            tű = rng.random() < fenyves+.3*(bd._fractal(.13*x,.13*d,21,2) > .16)
            r = h*(.2 if tű else rng.uniform(.37,.47))
            if -float(távol(tópart,x,d)) < .35*r+.1 or not szabad(x,d,r):
                continue
            z = hol(x,d)
            kész += 1
            if tű:
                fenyő(f,k,x,d,z,1.22*h,rng.choice((1,2,2,3)),rng,8,7)
            else:
                faj = színek[int(min(.999,max(0.,.5+.9*float(bd._fractal(.19*x,.19*d,33,2))+rng.uniform(-.36,.36)))*8)]
                kisfa(f,g,x,d,z,h,r,rng.choice((2,3,3,4)),faj,rng)
    def vágányon(x, d, r=1.25):
        return float(távol(vágánypont,x,d,False)) < r
    vágánypont = [VÁGÁNY.hol(KAPU+.4+i*.8)[:2] for i in range(40)]
    bal = lambda x,d: x < -5.2 and not vágányon(x,d) and not -1.6 < float(fal_mögött(ALAGÚTFAL,x,d)) < .75 and ((x+6.95)/2.7)**2+((d+2.3)/3.)**2 > 1.
    erdő(520,-30.,-5.4,-29.,13.,lambda x,d: 2.15+.02*max(0.,-d),bal,fenyves=.12)
    def jobb(x, d):
        c = float(fal_mögött(SZIKLAFAL,x,d))
        return x > 5.6 and (c > 1.5 or (x > 21.5 and d < -16. and c < -98.)) and not (x < 9. and d < 1.4) and not (x < 11.5 and d > 6.)
    erdő(330,5.6,31.,-22.,13.,lambda x,d: .95 if x < 10.5 and d > -1. else 1.4 if x < 19. else 1.9,jobb,fenyves=.2)
    erdő(70,12.,31.,-46.,-24.,lambda x,d: 3.1,lambda x,d: x > 13.)
    erdő(70,-31.,-11.,-44.,-28.,lambda x,d: 3.2,lambda x,d: True)
    # Behind the hotel the wood closes in, low enough to keep the castle in view.
    erdő(46,-10.,4.6,5.6,12.5,lambda x,d: 1.3,lambda x,d: True,fenyves=.4)
    # Low growth only on the knoll over the tunnel, so that the valley stays in view.
    b = Frame('Bank scrub • sziklák')
    for i in range(60):
        a, q = 2.39996*i, 2.5*sqrt((i+.5)/60)
        x, d = -6.6+q*cos(a)+rng.uniform(-.1,.1), -2.1+1.05*q*sin(a)+rng.uniform(-.1,.1)
        if float(fal_mögött(ALAGÚTFAL,x,d)) < 1.1 or hypot(x-KERT[0],d-KERT[1]) < 6.4 or (x+4.07)**2+(d+.28)**2 < 1.7:
            continue
        if i%5 == 2:
            h = rng.uniform(.75,1.)
            (kisfa(f,g,x,d,hol(x,d),h,.42*h,3,rng.choice(('Narancs','Arany','Bor')),rng,12,4) if i%2 else fenyő(f,k,x,d,hol(x,d),1.3*h,2,rng,6,6))
        else:
            bozót(b,x,d,hol(x,d)-.06,rng.uniform(.26,.44),rng,rng.choice(('Bokor','Narancs','Arany','Zöld','Bor')),3,16)
    for i in range(95):                      # and round the head of the waterfall
        x, d = rng.uniform(5.3,10.2), rng.uniform(-.9,4.2)
        if float(fal_mögött(SZIKLAFAL,x,d)) > 1.6 and hypot(x-KERT[0],d-KERT[1]) > 6.2:
            bozót(b,x,d,hol(x,d)-.06,rng.uniform(.24,.42),rng,rng.choice(('Bokor','Narancs','Arany','Zöld','Bor')),3,16)
    for i in range(26):                      # the bare step behind the edge of the rock
        x, d = SZIKLAFAL.mellett(3.+.13*i,-rng.uniform(1.4,2.1))
        bozót(b,x,d,hol(x,d)-.08,rng.uniform(.24,.38),rng,rng.choice(('Bokor','Narancs','Arany','Zöld','Bor')),3,16)


def sziklafák(rajta, rng):
    """Small crooked trees and tufts on the ledges of the cliffs."""
    f, g = Frame('Fatörzsek • lejtő'), Frame('Crown clusters • sziklák')
    b = Frame('Bank scrub • sziklák')
    for i in range(46):
        s = 4.9+(SZIKLAFAL.hossz-5.4)*(i+rng.random())/46
        x, d, z, fok = rajta(s,rng.uniform(.9,4.6),.02)
        if abs(s-BARLANG) < 1.1 and z < 2.2 or min(abs(s-q) for q in (11.4,16.4,17.5,20.6)) < .5:
            continue
        if rng.random() < .3:
            h = rng.uniform(.55,.95)
            kisfa(f,g,x,d,z-.05,h,.42*h,3,rng.choice(('Arany','Narancs','Réz','Bor')),rng,10,4)
        else:
            bozót(b,x,d,z-.1,rng.uniform(.14,.28),rng,rng.choice(('Zöld','Bokor','Arany','Zöld')),3,12)
    for i in range(26):                      # ferns and moss beside the fall
        s = rng.choice((rng.uniform(.4,PEREM[0]-.1),rng.uniform(PEREM[1]+.1,6.3)))
        x, d, z, fok = rajta(s,rng.uniform(.3,3.4),.02)
        bozót(b,x,d,z-.08,rng.uniform(.12,.22),rng,rng.choice(('Zöld','Zöld','Bokor')),4,12)

# --- The valley of the Szinva ----------------------------------------------------------------------

def vár(rng):
    """The Gothic castle of Diósgyőr: four square towers with battlements round a court, on a low rock in a meadow."""
    fal = city_bond(szín('Várfal','eadcc0','c4b392',.86),True,course=.12)
    x, d = VÁR
    z = hol(x,d)-.06
    f = Frame('Diósgyőri vár',x,d,z,-16.)
    w, l, t, m, h = 3.95, 3.45, 1.02, 1.5, 2.85
    def fogak(g, b, z0, k, vastag=.13):      # battlements along a front b wide
        n = max(2,round(b/k))
        for i in range(n):
            g.box((i+.5-.5*n)*b/n,.5*vastag,z0+.1,.56*b/n,vastag,.2,'Várfal')
    def ablakok_(g, z0, sorok, köz, n):
        for j in range(sorok):
            for i in range(n):
                u = (i-.5*(n-1))*köz
                g.prism(ív(u,z0+.62*j,.17,.32,5),-.02,.02,'Homokkő')
                g.face([(a,-.024,b) for a,b in ív(u,z0+.62*j+.03,.11,.25,5)],üveg(rng,True))
    # A foot of rock and rubble.
    for q,(b,e,u,v) in enumerate(((w+1.2,l+1.2,-.7,.0),(w+.5,l+.5,-.05,.34))):
        f.shape([(s*.5*b,r*.5*e,u) for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(s*.5*(b-.5),r*.5*(e-.5),v) for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)],'Várfal')
    for k,(g,n,seen) in enumerate(oldalak(f,w-.3,l-.3)):   # the curtain walls
        b = n-t
        g.face([(-.5*b,0.,.2),(.5*b,0.,.2),(.5*b,0.,m),(-.5*b,0.,m)],'Várfal')
        g.box(0.,.12,m+.04,b,.3,.08,'Homokkő')
        fogak(g,b,m+.08,.3)
        g.child(0.,.24,0.,180.).face([(-.5*b,0.,.2),(.5*b,0.,.2),(.5*b,0.,m),(-.5*b,0.,m)],'Várfal')
        if seen:
            ablakok_(g,.82,1,.46,4 if k%2 == 0 else 3)
            if k == 0:                       # the gate
                g.prism(ív(0.,.2,.62,.78),-.06,.06,'Homokkő')
                g.face([(a,-.064,c) for a,c in ív(0.,.2,.44,.66)],'Fa sötét')
    for sx in (-1,1):
        for sy in (-1,1):
            g = f.child(sx*.5*(w-t),sy*.5*(l-t))
            for k,(q,n,seen) in enumerate(oldalak(g,t,t)):
                q.face([(-.5*t,0.,.1),(.5*t,0.,.1),(.5*t,0.,h),(-.5*t,0.,h)],'Várfal')
                if seen:
                    ablakok_(q,.62,3,.4,2 if k%2 == 0 else 1)
            for zz in (1.1,2.06):
                g.box(0.,0.,zz,t+.05,t+.05,.05,'Homokkő')
            g.box(0.,0.,h+.03,t+.16,t+.16,.12,'Homokkő')
            for q,n,_ in oldalak(g,t+.12,t+.12):
                fogak(q,t+.12,h+.09,.31,.14)
            if sx > 0 and sy > 0:
                g.tube((0.,0.,h+.05),(0.,0.,h+1.25),.03,'Fehér',.018,6)
                zászló(g.child(0.,0.,h+1.2),.66,'Zászló • vár',0.)
    # The hall between the back towers keeps a low roof of its own.
    q = f.child(0.,.5*l-.62)
    q.box(0.,0.,1.,w-2*t+.1,.62,1.7,'Várfal')
    nyereg(q.child(0.,0.,0.,90.),.62,1.85,.36,-.5*(w-2*t+.1),.5*(w-2*t+.1),'Cserép régi',.06,.04)
    for a,b,k in ((-2.9,-3.4,(-1.2,-1.4,2.2)),(2.9,-3.4,(1.2,-1.4,2.2)),(.2,-3.6,(.0,-1.8,1.3)),(4.1,.2,(2.1,.4,2.))):
        f.light('Vár fény',(.88*a,.88*b,.5),20.,.25,'ffc285',tuple(.86*q for q in k))
    for name in ('Várfal',):
        bd._fade(material(name),.07,.05)


def völgyváros(rng):
    """Diósgyőr with its red roofs, the old steelworks, the housing estates and Miskolc behind them."""
    def völgyben(x, d):
        if ((x-VÁR[0])/3.4)**2+((d-VÁR[1])/3.)**2 < 1.:
            return False
        if d > 41.:
            return -13. < x*lépték(d) < 14.5
        return float(táj(x,d)) < float(völgytalp(d))+1.15
    város = bd.City('Diósgyőr',31,near=VÖLGY,far=VÉGE,top=TETŐ,level=SÍK,turn=.32,shrink=.5,cell=(4.6,3.7),storey=.36,pitch=.25,street=.26,warp=.2,haze=(.04,.5),sky=.08,paint=FESTETT,start=9.5)
    for a,b,p,q,k in halmok:                 # it climbs a little way up the slopes
        város.hill(a,b,p,k,q)
    város.reserve(VÁR[0],VÁR[1],5.8,5.2,radians(-16.))
    # The steelworks: long halls, one behind the other, and tall brick chimneys.
    for u,row,k,fok in ((-6.5,.4335,.85,.25),(-7.6,.4285,.85,.25),(-8.7,.4275,.8,.25)):
        x, d = város.spot(u,row)
        város.put(bd.hall(3.4*k,1.7*k,1.05*k,naves=3,wall='brick'),x,d,fok,name='Vasgyár %.1f'%u)
    for u,row,h in ((-7.15,.4305,2.5),(-6.7,.4275,2.8),(-8.15,.4265,2.5),(-8.6,.4255,2.8)):
        x, d = város.spot(u,row)
        város.put(bd.chimney(h,r=.1,tone='a9583c',bands=None),x,d,0.,name='Kémény %.1f'%u,haze=.14)
    # Churches of the town, small and pale.
    for u,row,h,kw in ((4.35,.4215,1.9,dict(spires=1,wall='cream',head='onion')),(10.4,.4365,2.2,dict(spires=1,wall='cream',head='onion')),(9.35,.4125,2.3,dict(spires=2,wall='cream',head='onion')),(-3.,.4085,2.6,dict(spires=1,wall='cream',head='spire')),(.2,.4095,2.4,dict(spires=2,wall='cream',head='onion'))):
        x, d = város.spot(u,row)
        város.put(bd.church(h,**kw),x,d,-.35,name='Templom %.1f'%u,flood=.4)
    def fajta(x, d):
        u = x*lépték(d)
        if abs(u) < 3.2 and d < 30.:          # the hotel hides this part
            return None
        if d > 50. and (2.6 < u < 5.2 or -10. < u < -6.4 or 9.2 < u < 13.) and bd._fractal(.09*x,.13*d,61,2) > -.18:
            return 'estate'
        if 33. < d < 50. and -10. < u < -5.4:
            return 'industry'
        q = város.rng.random()
        return 'park' if q < .08 else 'old' if q < .36 else 'village' if q < .4 else 'villas'
    város.fill(kinds=fajta,walls=('f3e4c6','e9cda0','f0ead9','dfb98e','cfd6cc','e6c9b4'),roofs=('b4523a','9c4431','a95f45','87402f','8f5a47'),trees=('a4602a','c98a35','6d7a3c','8b4a2a','d6a847'),
               roof='gable',parks=0.,squares=0.,leafy=.6,lit=.34,lamps=5,where=völgyben,rise=.36,slabs=(4,5,5,7),apron=.35,paving='a2968a',lawn='8d8f4b',glow=.45)
    return város


def távoli_erdők(rng):
    """The wooded spurs on both sides of the valley, as far as the painting begins."""
    f, g, k = Frame('Fatörzsek • völgy'), Frame('Crown clusters • völgy'), Frame('Pine foliage • völgy')
    kész = 0
    álló = []
    for _ in range(9000):
        d = 12.5+(FESTETT-13.)*rng.random()
        x = rng.uniform(-1.,1.)*(float(lens.reach(d))+1.)
        z = float(talaj(x,d))
        if z < float(völgytalp(d))+1.1 or ((x-VÁR[0])/3.7)**2+((d-VÁR[1])/3.2)**2 < 1.:
            continue
        h = 1.5*rng.uniform(.75,1.25)
        r = .38*h
        if any((x-a)**2+(d-b)**2 < (.6*(r+c))**2 for a,b,c in álló):
            continue
        álló.append((x,d,r))
        kész += 1
        if rng.random() < .26:
            fenyő(f,k,x,d,z,1.25*h,rng.choice((1,2,3)),rng,5,7)
        else:
            kisfa(f,g,x,d,z,h,r,rng.choice((2,3,3,4)),rng.choice(('Réz','Réz','Narancs','Narancs','Arany','Zöld','Bor')),rng,10,4)
        if kész >= 640:
            break


def kilátó():
    """The lookout tower on the Avas hill: a slender pale shaft with two decks and a mast."""
    b = city_parts()
    kő, üv = bd._pale('cdc3b4'), bd._lantern()
    b.vertical(0.,0.,-.3,3.2,.13,kő,.1,10)
    for z0,z1,r in ((1.9,2.02,.36),(2.5,2.62,.5)):
        b.vertical(0.,0.,z0-.16,z0,.14,kő,r,12)
        b.vertical(0.,0.,z0,z1,r,kő,r,12)
        b.vertical(0.,0.,z1,z1+.16,.8*r,üv,.8*r,12)
        b.vertical(0.,0.,z1+.16,z1+.22,.95*r,kő,.9*r,12)
    b.vertical(0.,0.,3.1,4.4,.04,bd._pale('c9583f'),.02,6)
    return b


def távolság(rng):
    """Spurs of the Bükk on both sides, each paler than the one before, the Avas hill with its tower, the plain with its rivers and the cone of Tokaj."""
    # The spurs that run down to the town. The first ones carry on the modelled slopes.
    bd.hills('Bükk 1',[(-31,5.6),(-26,5.2),(-21,4.5),(-17,3.5),(-14.,2.5),(-11.8,1.5),(-10.4,.7),(-9.2,.2),(-8.4,.0)],50.,.4215,haze=.2,woods=('6a3f22','c07a2f'),canopy=.2,seed=3,detail=.4,skirt=2.4)
    bd.hills('Bükk 2',[(9.2,.0),(10.2,.4),(12.,1.2),(14.4,2.2),(17.6,3.1),(22.,3.8),(31.,4.6)],53.,.4205,haze=.22,woods=('5c3a20','bb6a2c'),canopy=.24,seed=5,detail=.72,skirt=2.4)
    bd.hills('Bükk 3',[(-31,5.),(-24,4.6),(-19,3.8),(-15,2.7),(-12.,1.7),(-10.,.95),(-8.6,.35),(-7.6,.0)],68.,.4135,haze=.34,woods=('6b4a35','a9713a'),canopy=.15,seed=7,detail=.45,lights=20,skirt=2.)
    bd.hills('Bükk 4',[(7.4,.0),(8.6,.3),(10.4,.85),(13.,1.7),(17.,2.6),(22.,3.2),(31.,3.6)],72.,.4125,haze=.36,woods=('6b4c38','a5703c'),canopy=.15,seed=9,detail=.6,lights=20,skirt=2.)
    avas = bd.hills('Avas',[(-6.4,.0),(-5.2,.16),(-4.1,.58),(-3.,1.25),(-2.,1.62),(-1.,1.56),(.2,1.08),(1.6,.48),(3.,.12),(4.2,.0)],87.,.4065,haze=.38,woods=('6d5236','a97c3f'),canopy=.05,seed=13,lights=34,detail=.6,skirt=1.2)
    x, d, z = avas.crest(-1.6)
    k = 1./lens.scale(d,z)
    bd.put(kilátó(),'Avasi kilátó',x,d-.3,z-.05*k,0.,haze=.08,flood=.5,paint=True,scale=.31*k)
    # The endless plain, with the Sajó and the Tisza as golden ribbons.
    z0 = lens.at(0.,TETŐ,VÉGE)[1]
    sík = bd.plain('Alföld',17,near=VÉGE,far=165.,level=z0,top=.382,turn=.5,shrink=.3,cell=(11.,7.5),haze=(.24,.55),sky=.12,fill=False,paint=66.,woods=.05,villages=.07)
    for pontok,w in (([(-34.,.398),(-14.,.4),(-9.,.3962),(-5.2,.3985),(-1.,.3955),(3.4,.3985),(5.2,.3952),(9.6,.398),(14.,.3955),(34.,.397)],11.),([(-34.,.3872),(-10.,.3868),(-5.,.3885),(-1.,.3868),(4.,.3888),(9.4,.3866),(14.,.388),(34.,.387)],13.)):
        sík.river([sík.spot(u,t) for u,t in görbe(pontok,6)],w,drop=.05,trees=False)
    sík.fill(kinds=sík.farmland,paving='b49a4c',lawn='b7a24c',lamps=0,glow=.15,leafy=.25,roofs=('a65a41','8c4c3a'),walls=('efe6d6','e6d3b0'),crops=('e3b03c','cf973a','ecc85e','b9a046','c48a3c','e0bb52'))
    bd.hills('Zemplén',[(-31,1.05),(-27,.85),(-23.5,1.05),(-20,.7),(-17,.8),(-14.4,.42),(-12.,.24),(-10.2,.1),(-9.4,.0)],187.,.3822,haze=.62,woods=('6f6a78','8c7f80'),canopy=.012,seed=23,detail=.35,skirt=.6)
    bd.hills('Tokaji hegy',[(-9.9,.0),(-9.,.1),(-8.3,.34),(-7.6,.8),(-7.1,1.04),(-6.7,1.05),(-6.2,.8),(-5.6,.36),(-4.9,.1),(-4.1,.0)],177.,.3824,haze=.68,woods=('5f5a68','8a7a72'),canopy=.012,seed=29,detail=.45,skirt=.5,soft=False)
    bd.hills('Cserehát',[(11.,.0),(14.,.12),(18.,.24),(23.,.2),(31.,.34)],191.,.3822,haze=.66,woods=('7a7686','8f868c'),canopy=.01,seed=31,detail=.3,skirt=.5)


# --- Everything in its place -------------------------------------------------------------------------

group('10  •  Bükk')
domborzat()
rajta_a = sziklafal(ALAGÚTFAL,lambda s: float(talaj(*ALAGÚTFAL.mellett(s,-2.)))+.1,0.,ALAGÚTFAL.hossz,dőlés=.1,hullám=.34,üregek=((7.68,2.85,1.75,2.,1.35),),talp=-1.1,mag=12)
rajta = sziklák()
finish()
group('11  •  Függőkert')
függőkert(Random(11))
finish()
group('12  •  Palotaszálló')
palota(Random(12))
előudvar(Random(13))
finish()
group('13  •  Erdei vasút')
viadukt(Random(14))
alagút(Random(15))
vonat(Random(16))
finish()
group('14  •  Szinva-vízesés')
zuhatag(rajta)
gyaloghíd(Random(17))
sétány(rajta,Random(18))
mászók(rajta,Random(19))
finish()
group('15  •  Hámori-tó')
csónakház(Random(20))
hajók(Random(21))
finish()
tó()
finish()
group('16  •  Ősz')
közeli_part(Random(22))
erdők(Random(23))
sziklafák(rajta,Random(24))
távoli_erdők(Random(25))
finish()
group('17  •  Diósgyőr')
vár(Random(26))
finish()
völgyváros(Random(27))
finish()
group('18  •  Alföld')
távolság(Random(28))
finish()
for név in ('Talaj','Bükktörzs','Fenyőtörzs',*('%s %d'%(faj,i) for faj in ('Réz','Narancs','Arany','Bor','Zöld','Fenyő') for i in range(7))):
    bd._fade(material(név),(13.,0.,FESTETT,.2),.05)
for ob in sc.objects:                         # the lanterns mirror in the lake by their glowing glass, not by the lights inside
    if ob.type == 'LIGHT' and ob.name.split('.')[0] in ('Lámpa','Csónakház','Árkád','Kocsi','Mozdony','Mozdony fülke','Torony','Csónaklámpa'):
        ob.visible_glossy = False
