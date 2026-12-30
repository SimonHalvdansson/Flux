"""Kristiansand. Kilden and Kunstsilo below the wooded hill of Odderøya, from above the fish quay, looking south-south-east (bearing 150 degrees).

East-north-east lies to the left. Bearings from the viewpoint: Grønningen light 141 degrees, Kilden 150, Kunstsilo 153, Oksøy light 156, Odderøya light 157.
The picture spreads these sixteen degrees over its width and keeps their order.
Moved: Kilden is turned some thirty degrees towards the viewer so that the oak wall shows its waves. The fish quay with its canal and footbridge
really lies further to the left (about 105 degrees) and has come into the foreground. Heights are drawn larger than widths, and the hill is lower than it is.
Not checked: the number and shape of the waves and the run of the boards, the volumes on the roof, the height, the number and the order of the silos,
the houses, walls and trees on Odderøya, the looks of the three lights, the colours and the number of the boathouses, the skerries, how much open sea shows, the ferry and all boats.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

import bmesh
import numpy as np
from mathutils import Vector

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 16., 2.8
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sjø, himmelrand, ytterst = -.75, .402, 118.     # the quays are at zero. The open sea ends in a crisp line this far down the frame
hav = lens.recede(9.,sjø,ytterst,himmelrand)

# --- Materials -------------------------------------------------------------------------------


def flate(name, lys, mørk, ru=.75, skala=(2.4,2.6,2.9), relieff=.011, metall=0.):
    return surface(name,lys,ru,metall,(mørk,skala,relieff))


def lys_etter_klokka(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


def kledd(name, lys, mørk, bord=.12, skygge='8b8580', styrke=.62, liggende=False):
    """Painted boards, upright or lapped. The joints turn with the wall and every board has a tone of its own."""
    g = bd._Graph(surface(name,lys,.62,texture=(mørk,(2.4,2.4,.8),.003)))
    place = g.node('NewGeometry')
    if liggende:
        t = g.node('SeparateXYZ',place.outputs['Position']).outputs[2]
    else:
        n = g.node('SeparateXYZ',place.outputs['True Normal'])
        way = g.node('VectorMath',g.node('CombineXYZ',g.math('MULTIPLY',n.outputs[1],-1.),n.outputs[0],0.).outputs[0],operation='NORMALIZE').outputs[0]
        t = g.node('VectorMath',place.outputs['Position'],way,operation='DOT_PRODUCT').outputs['Value']
    t = g.math('ADD',g.math('DIVIDE',t,bord),600.)
    own = g.node('TexWhiteNoise',g.node('CombineXYZ',g.math('FLOOR',t),.5,.5).outputs[0]).outputs[0]
    clear = g.node('MapRange',g.math('FRACT',t),.05,.24,0.,1.).outputs[0]
    base = g.bs.inputs['Base Color'].links[0].from_socket
    k = g.math('ADD',.93,g.math('MULTIPLY',own,.1))
    out = g.blend(1.,base,g.node('CombineXYZ',k,k,k).outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(styrke,out,g.blend(clear,color(skygge),(1.,1.,1.,1.)),'MULTIPLY'))


for name,lys,mørk in (('Panel rød','b8432f','96321f'),('Panel mørkerød','9c3428','7a261d'),('Panel oker','dfa343','c08530'),('Panel gul','ecc566','d3a848'),
                      ('Panel hvit','f8f5ee','e8e4da'),('Panel grå','b9bab4','9a9b94'),('Panel blå','7f9fb5','62849c')):
    kledd(name,lys,mørk)
for name,lys,mørk in (('Hvit 0','f8f5ee','ebe7de'),('Hvit 1','f4efe2','e4decd'),('Hvit 2','eeefec','dcdedb')):
    kledd(name,lys,mørk,.095,'a8a49f',.6,True)
kledd('Bord grå','ada396','8b8175',.1,'6f6a64',.75)
kledd('Bord grønn','3f7a60','2c5a46',.1,'5f6a64',.75)
hvite = ['Hvit 0','Hvit 1','Hvit 2']
tegl = ['Tegl 0','Tegl 1','Tegl 2','Tegl 3']
for name,lys,mørk in (('Tegl 0','c05a42','96402d'),('Tegl 1','a94c38','7f3627'),('Tegl 2','cd7a5a','a7583e'),('Tegl 3','90473a','6b3229')):
    city_pantiles(name,lys,mørk,rib=.13,course=.12)
city_pantiles('Tegl svart','66635f','494643',rib=.13,course=.12)
eik = ['Eik 0','Eik 1','Eik 2','Eik 3','Eik 4']
for name,lys,mørk in (('Eik 0','e0b57c','c4935a'),('Eik 1','d4a468','b58248'),('Eik 2','e8c391','cda168'),('Eik 3','c8955a','a8763f'),('Eik 4','dbae74','bd8c52')):
    flate(name,lys,mørk,.52,(9.,9.,1.1),.004)
for name,lys,mørk in (
        ('Karm','fbf9f3','ebe7dd'), ('Grunnmur','a8a099','857d76'), ('Granitt','bdb6ae','98918a'), ('Kaistein','a99f94','786f66'), ('Murpipe','ece6da','cfc7b8'),
        ('Silo hvit','efebe2','dad5c9'), ('Silo grå','c3beb3','a5a096'), ('Puss hvit','f1ede2','d9d2c3'), ('Puss krem','e9d8b7','cdb990'), ('Puss terra','cf9674','b0785a'), ('Betong','c6c2bb','a09b94'),
        ('Takpapp','50545b','3c4046'), ('Takgrus','8e8f90','727375'), ('Kobber','7d9d90','5d7e72'), ('Sink','929aa0','70787f'),
        ('Gress','86a751','62823a'), ('Gress mørk','6d8d45','4e6b32'), ('Jord','7c614a','5b4636'), ('Fjell lys','c9b9ab','9d8c80'), ('Fjell','b4a497','887a70'),
        ('Treverk','a97f59','7d5a3d'), ('Grått tre','a99f92','7f766b'), ('Tjære','43342d','2b211d'), ('Dekk','cba87b','a28158'), ('Pæl','6c5645','49382c'), ('Eikegulv','d3a871','b78a52'),
        ('Furustamme','a9694a','7d4a34'), ('Bjørkestamme','e9e3d7','b5ada1'), ('Stamme','6e5542','4d3a2d'), ('Jern','2f343a','1f2328'), ('Festningsmur','a79c90','7d736a')):
    flate(name,lys,mørk)
flate('Mørkt metall','4a525b','363d45',.42,(5.,5.,.6),.002,.5)
flate('Mørkt metall 2','3f464e','2f353c',.45,(5.,5.,.6),.002,.5)
for name,tone in (
        ('Hvit lakk','fbf8f1'), ('Rød lakk','c0392e'), ('Mørkerød lakk','8c2c28'), ('Blå lakk','2c517c'), ('Lyseblå lakk','7eb1cc'), ('Grønn lakk','2f6a51'), ('Svart lakk','292b31'), ('Gul lakk','e9b440'),
        ('Oransje lakk','e36b2c'), ('Ferniss','ad6c3b'), ('Turkis lakk','3f9a96'), ('Rosa lakk','dd7f95'), ('Lilla','8b6fae'), ('Marine','233650'),
        ('Hud','dda481'), ('Mørk hud','9b6b4a'), ('Hår','43322a'), ('Lyst hår','c9a669'), ('Dongeri','435a80'), ('Grå ull','85868c'), ('Lin','e4d8c1'), ('Gummi','2b2c31'),
        ('Rose rød','cf2f45'), ('Rose rosa','ee8fa8'), ('Rose hvit','fdf4ee'), ('Rose gul','f6cf6c'), ('Lavendel','8d7cc0'), ('Tau','5c5148'), ('Nylongarn','2f8f8a'), ('Is','e6f1f5'), ('Reke','ef9a7c')):
    surface(name,tone,.52)
surface('Rustfritt','c3cad0',.28,.7)
surface('Messing','d9a94a',.32,.65)
surface('Cockpitglass','31434f',.14,.3)
surface('Lyktelys','ffdca2',.3,glow=7.)
surface('Varm list','ffc27a',.3,glow=4.5)
surface('Rødt lys','ff4433',.32,glow=6.)
surface('Grønt lys','43f08a',.32,glow=5.)
surface('Fyrlys','fff0c8',.3,glow=13.)
surface('Kroneglass','a9c6d2',.1,.35,('6f93a3',(1.4,1.4,1.1),.001))
lys_etter_klokka('Kroneglass','ffd79a',2.3,(.34,.02,.2,.9,1.))
surface('Silovindu','4d6573',.16,.25,('33454f',(4.,4.,2.),.001))
lys_etter_klokka('Silovindu','ffc987',1.5,(.35,.02,.2,.9,1.))
glass = bd._Graph(material('Low iron glass'))      # clear panes with a cool, faint mirror of the sky
glass.bs.inputs['Base Color'].default_value = color('8fc0cf')
glass.nt.nodes['Mix Shader'].inputs[0].default_value = .1
for name,lys,mørk,b,l,grad in (('Brostein','cfc2b1','8a7c6d',.26,.18,20.),('Kaidekke','cfc6b9','a59c90',.86,.43,32.),('Kaibord','b89a78','86694c',2.2,.155,127.5),('Gangvei','c9bba6','a1937f',.5,.5,5.)):
    way = xyz(cos(radians(grad)),sin(radians(grad)),0.)
    city_paving(flate(name,lys,mørk,.74),b,l,atan2(way.y,way.x))
city_bond(flate('Murstein','a4604b','7f4434',.86))

ruter = []
for i,(base,shade,tint,gain) in enumerate((
        ('46606f','2b3f4c','8c6446',.02), ('566a77','323f4a','c78747',.05), ('3e5663','27353f','ffc065',.6),
        ('4a4e57','25272d','ffbe73',1.5), ('57504f','2c2a2f','f3a052',1.2), ('62605f','2f2f35','ffd292',1.9))):
    ruter.append('Rute %d'%i)
    surface(ruter[-1],base,.2,.18,(shade,(5.,5.,2.),.001))
    lys_etter_klokka(ruter[-1],tint,gain,(.4,.02,.22,.95,1.05))

flate('Seil','fffaf0','f3eadb',.6,(1.5,1.5,1.5),.004)
for familie,toner in (
        ('Lauv',('2f4a26','45652f','5d803b','78994a','93b15c','aec673','c7d88f')),
        ('Bjørk',('46632f','5f803c','7b9c4a','97b45c','b1c971','c9da8d','dde8a9')),
        ('Rogn',('34502b','4a6a34','648441','81a152','9dba66','b5cd80','cddc9c')),
        ('Furu',('1f3726','2b4a30','3b5f38','4f7743','678d50','83a463','a0b97b'))):
    for i,tone in enumerate(toner):
        foliage('%s %d'%(familie,i),tone,(toner[max(0,i-1)],(9.,9.,9.),.02))


def rute(rng, varm=False):
    return ruter[rng.choice((0,1,2,3,3,4,5) if varm else (0,0,0,1,1,2,2,3,4,5))]


def grunnfjell(name, stein, sprekk, gress, lyng):
    """Bare gneiss with cracks and turf in its hollows. The mesh says where it is green (Grønt) and where the sea keeps it wet (Vått)."""
    g = bd._Graph(surface(name,stein,.86))
    def felt(label):
        return g.node('Attribute',attribute_name=label).outputs['Fac']
    def band(v, a, b):
        return g.node('MapRange',v,a,b,0.,1.).outputs[0]
    rock_ = g.blend(band(g.noise(1.1,5.,(1.,1.,2.4)),.36,.64),color(sprekk),color(stein))
    rock_ = g.blend(band(g.noise(3.4,3.),.56,.7),rock_,color('d8cdbd'))
    rock_ = g.blend(g.math('MULTIPLY',band(g.noise(.8,5.,(1.,1.,.4)),.6,.72),.5),rock_,color('8f9470'))
    turf_ = g.blend(band(g.noise(.7,4.),.38,.62),color(lyng),color(gress))
    turf_ = g.blend(g.math('MULTIPLY',band(g.noise(4.2,3.),.42,.66),.5),turf_,color('a7ba62'))
    share = band(g.math('ADD',felt('Grønt'),g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.3,4.),.5),.9)),.42,.58)
    out = g.blend(share,rock_,turf_)
    out = g.blend(g.math('MULTIPLY',felt('Vått'),.82),out,color('4a4340'))
    g.set(g.bs.inputs['Base Color'],out)
    bump = g.node('Bump',.42,.05)
    g.set(bump.inputs['Height'],g.noise(2.1,6.,(1.,1.,2.)))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


grunnfjell('Odderøya','bfaea1','82746a','7f9f4c','6d7d3f')
grunnfjell('Skjærgård','c9b7a8','8d7d73','86a351','747f45')

# --- Plan ------------------------------------------------------------------------------------

kilden_sted = -.75, -4.1, 32.                # the middle of its front and how far it is turned
KL, KH, KW = 11.6, 4.35, 5.8                 # front, roof edge and depth
silo_sted = 4.8, 9.1, 32.
# Quays with the water on their right-hand side.
kilden_kai = [(-31.,-6.2),(-14.5,-9.6),(-8.6,-12.9),(-4.,-12.2),(-3.3,-9.8),(7.,-3.4),(7.9,3.),(7.5,9.4)]
brygge_kai = [(-3.2,-68.),(-3.,-47.),(-2.6,-40.5),(-2.48,-36.1),(3.86,-31.23),(-1.19,-24.65),(-7.14,-29.2),(-7.6,-24.5),(-7.2,-19.4),(-9.8,-16.4),(-14.,-14.4),(-31.,-12.)]


def kurve(points, n=8, lukket=False):
    """A smooth line through (x, d) points."""
    p, out = list(points), []
    m = len(p)
    for i in range(m if lukket else m-1):
        a, b, c, e = (p[(i+k)%m] if lukket else p[min(m-1,max(0,i+k))] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out if lukket else out+[tuple(p[-1])]


naturstrand = kurve([(7.5,9.4),(7.55,12.5),(7.2,17.),(7.5,23.),(8.2,30.),(9.,37.),(10.1,43.5),(10.1,47.4),(8.4,49.),(5.6,46.6),(2.,44.),(-3.,43.),(-8.,44.),(-13.,42.4),(-18.,39.),(-23.,35.),(-27.,30.),(-31.,28.)],6)
odderøya = kilden_kai+naturstrand[1:]
brygga = brygge_kai+[(-31.,-68.)]


def myk(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def avstand(line, X, D, lukket=True):
    """Signed distance of points from an outline, positive inside. Works on arrays."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    best, inside = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(line,line[1:]+(line[:1] if lukket else [])):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/max(1e-9,u*u+v*v),0.,1.)
        np.minimum(best,np.hypot(X-a-t*u,D-b-t*v),out=best)
        if lukket and b != q:
            inside ^= ((b > D) != (q > D)) & (X < a+(D-b)*u/v)
    return np.where(inside,best,-best) if lukket else best


def på_sjøen(u, top):
    """The point on the water that the picture shows at u and top."""
    a, b = -60., ytterst
    for _ in range(40):
        m = .5*(a+b)
        if lens.see(0.,m,hav(m))[1] > top:
            a = m
        else:
            b = m
    return u/lens.scale(a,hav(a)), a


kam_u = (-27.,-22.,-18.,-14.,-10.5,-8.2,-6.6,-4.8,-3.,-1.,1.,3.,5.,6.4,7.6)
kam_top = (.43,.425,.4225,.4255,.4255,.431,.4315,.4235,.4265,.433,.4365,.441,.4505,.461,.475)
kam_d = 26.


def knauser(x, d):
    """Where bare rock breaks through the wood, from nought to one."""
    return myk((bd._fractal(.27*np.asarray(x,float)+11.,.34*np.asarray(d,float)+2.,91,3)-.1)/.22)


def åsen(x, d):
    """Height of the ground on Odderøya over the sea."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    inn = avstand(odderøya,x,d)
    k = lens.scale(kam_d,1.)
    grid = np.linspace(-27.,7.6,90)
    kam = np.interp(grid,kam_u,kam_top)
    høyde = np.array([lens.at(u,t,kam_d)[1]-hav(kam_d) for u,t in zip(grid,kam)])
    crest = np.interp((x-lens.x)*k,grid,høyde)
    front, bak = myk((d-9.4)/(kam_d-9.4-.8*np.sin(.5*x))), 1.-.86*myk((d-kam_d-1.)/15.)
    knaus = .34*bd._fractal(.3*x+3.,.34*d,21,4)+.2*np.maximum(0.,bd._fractal(.55*x,.7*d+5.,33,3))
    h = .75+(np.maximum(crest,.9)-.75)*np.where(d < kam_d,front,bak)+(knaus+.42*knauser(x,d))*myk((d-9.6)/4.)
    kant = myk((inn+.25)/np.where(d < 11.,.5,2.1))
    return -.5+(h+.5)*kant


def hav_(d):
    return np.interp(d,_dyp,_nivå)


_dyp = np.linspace(-70.,ytterst+6.,900)
_nivå = np.array([hav(float(d)) for d in _dyp])


def jord(x, d):
    """Where one stands: the quays at nought, the hill behind them."""
    if d <= 9.4:
        return 0.
    return float(hav_(d)+åsen(x,d))


def på_land(x, d, r=.45):
    """The same place, or the nearest one that lies r metres in from the edge of Odderøya."""
    for _ in range(20):
        m = float(avstand(odderøya,x,d))
        if m >= r:
            break
        a, b = (float(avstand(odderøya,x+u,d+v))-m for u,v in ((.01,0.),(0.,.01)))
        q = (r-m+.005)/max(1e-6,hypot(a,b))
        x, d = x+q*a, d+q*b
    return x, d


opptatt = []                                 # footprints: x, d and a radius


def ta(x, d, r):
    opptatt.append((x,d,r))


def ledig(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in opptatt)


# --- Building blocks -------------------------------------------------------------------------

def lokalt(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def vendt(f, n=(0.,-1.,0.), at=(0.,0.,0.), slakk=9.):
    """Whether a surface with this local normal can face the camera on one of the tabs."""
    x, d, z = lokalt(f.p(*at))
    a, b, c = lokalt(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > -slakk


def skaler(f, k):
    """Draw everything in this frame k times as large."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def tavle(f, x, d, z, w, h, mat):
    """An upright panel that faces -d, centred at z."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def golv(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def kloss(f, loop, z0, z1, mat, topp=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],topp or mat)


def drei(f, levels, mat, n=8, x=0., d=0., fase=None, lokk=True):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lokk else []),mat)


def plate(f, points, tykk, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in points]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*tykk
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def saltak(f, b, e, r, d0, d1, mat, ut=.08, tykk=.05):
    """Gable roof over a house of width b, its ridge running inland from d0 to d1."""
    k = 1.+2*ut/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0.,d1,e+r),(0.,d0,e+r)]
        plate(f,p if s > 0 else p[::-1],tykk,mat)


def sider(f, b, l):
    """The four fronts of a b by l house as (frame, length, seen). Each faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,b),(90.,b*.5,0.,l),(180.,0.,l*.5,b),(-90.,-b*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, vendt(g)


def vindu(f, x, z, w, h, rng, ramme='Karm', fin=2, glass=None, varm=False, d=0., rader=3):
    """Two casements in a raised frame, centred at z. No bar stands at a quarter, a half or three quarters of a pane."""
    y = d-.034
    if fin:
        f.box(x,d-.015,z,w+.08,.03,h+.08,ramme)
    else:
        y = d-.024
        tavle(f,x,d-.012,z,w+.08,h+.08,ramme)
    glass = glass or rute(rng,varm)
    for s in (-1,1):
        tavle(f,x+s*(w*.25+.007),y,z,w*.5-.014,h,glass)
    if fin > 1:
        for k in ((-.155,.165) if rader == 3 else (.07,)):
            tavle(f,x,y-.008,z+k*h,w,.017,ramme)
        f.box(x,d-.032,z+.5*h+.056,w+.14,.075,.032,ramme)
        f.box(x,d-.03,z-.5*h-.052,w+.12,.07,.024,ramme)


def pipe(f, x, d, z, h, mat='Murpipe', k=1.):
    f.box(x,d,z+h*.5,.21*k,.21*k,h,mat)
    f.box(x,d,z+h+.02,.27*k,.27*k,.045,mat)
    f.box(x,d,z+h+.07,.1*k,.1*k,.07,'Tjære')


def taktekke(f, b, l, e, r, tak, gavl, fin=2, ut=.09, vindski='Karm'):
    """Tiled gable roof on a house centred on the frame. The ridge runs along x, or towards the viewer with gavl."""
    g = f if gavl else f.child(0.,0.,0.,90.)
    w, n = (b,l) if gavl else (l,b)
    ende = .12 if fin else .05
    saltak(g,w,e,r,-n*.5-ende,n*.5+ende,tak,ut)
    if fin:
        k = 1.+2*ut/w
        for y in (-1,1):                    # barge boards
            if not vendt(g if y < 0 else g.child(0.,0.,0.,180.),slakk=4.):
                continue
            for s in (-1,1):
                o = y*(n*.5+ende+.012+.0025*(s > 0))
                g.beam((s*w*.5*k,o,e+r-r*k-.012),(0.,o,e+r+.012),.1,.028,vindski)
        g.tube((0.,-n*.5-ende,e+r+.055),(0.,n*.5+ende,e+r+.055),.045,tak,n=6)
        for s in (-1,1):                    # gutters
            q = g.child(s*w*.5*k,0.,0.,90.*s)
            if vendt(q,slakk=2.):
                q.box(0.,-.02,e+r-r*k+.012,n+2*ende,.05,.05,vindski)


def småhus(f, b, l, e, r, vegg, tak, rng, gavl=False, etg=1, ramme='Karm', piper=1, fin=0):
    """A plain wooden house seen from afar, centred on the frame."""
    f.box(0.,0.,-.22,b+.03,l+.03,.5,'Grunnmur')
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        spiss = (i%2 == 0) == gavl
        g.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        m, h = max(2,round(n/.42)), e/etg
        for j in range(etg):
            for k in range(m):
                vindu(g,(k-(m-1)*.5)*(n-.1)/m,(j+.54)*h,min(.17,.5*n/m),min(.27,.5*h),rng,ramme,fin)
        if spiss:
            vindu(g,0.,e+.3*r,.15,.3*r,rng,ramme,0)
    taktekke(f,b,l,e,r,tak,gavl,fin,.05)
    for k in range(piper):
        pipe(f,*((.0,(k-.5*(piper-1))*.5*l) if gavl else ((k-.5*(piper-1))*.5*b+.12*b,.0)),e+.72*r,.28*r+.16,'Murpipe',.7)


# --- People, lamps and small things --------------------------------------------------------------

def lykt(x, d, h=1.25, watt=0., z=None, navn='Lykter'):
    """A cast-iron lamp post with a six-sided lantern."""
    z = jord(x,d) if z is None else z
    f = Frame(navn,x,d,z,0.)
    drei(f,[(-.05,.055*h),(.05*h,.055*h),(.08*h,.034*h),(.2*h,.024*h),(.22*h,.03*h),(.24*h,.017*h),(.8*h,.012*h)],'Jern',8)
    f.tube((-.075*h,0.,.74*h),(.075*h,0.,.74*h),.007*h,'Jern',n=4)
    drei(f,[(.8*h,.032*h),(.93*h,.056*h)],'Lyktelys',6)
    drei(f,[(.93*h,.07*h),(.955*h,.062*h),(1.*h,.018*h),(1.05*h,.008*h)],'Jern',6)
    if watt:
        f.light('Gatelykt',(0.,-.1*h,.87*h),watt,.1,'ffc27c')


def mast(f, x, d, h, watt=0.):
    """A slim modern lamp with a flat head."""
    g = f.child(x,d,0.,name='Lysmaster')
    g.tube((0.,0.,-.03),(0.,0.,h),.026,'Jern',.018,6)
    drei(g,[(h-.015,.1),(h+.02,.11),(h+.035,.03)],'Jern',10)
    drei(g,[(h-.03,.085),(h-.016,.085)],'Lyktelys',10)
    g.face([(.085*cos(-2*pi*i/10),.085*sin(-2*pi*i/10),h-.031) for i in range(10)],'Lyktelys')
    if watt:
        g.light('Kailys',(0.,0.,h-.12),watt,.1,'ffcf94')


klær = ('Hvit lakk','Blå lakk','Rød lakk','Gul lakk','Lyseblå lakk','Grønn lakk','Rosa lakk','Dongeri','Oransje lakk','Turkis lakk','Grå ull','Hvit lakk','Lin','Marine')


def menneske(f, rng, h=.46):
    """A walker for the middle distance."""
    h *= rng.uniform(.86,1.06)
    drakt = rng.choice(klær)
    ben, hud = rng.choice(('Dongeri','Dongeri','Svart lakk','Grå ull','Lin')), rng.choice(('Hud','Hud','Hud','Mørk hud'))
    steg = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*steg,0.),(s*.045*h,0.,.47*h),.045*h,ben,.056*h,n=4)
        f.tube((s*.11*h,0.,.77*h),(s*.15*h,-s*steg,.45*h),.03*h,drakt if rng.random() < .7 else hud,n=4)
    f.tube((0.,0.,.43*h),(0.,0.,.81*h),.1*h,drakt,.12*h,n=6)
    f.lump(0.,0.,.905*h,.066*h,.07*h,.085*h,hud,n=6)
    f.tube((0.,.012*h,.925*h),(0.,.012*h,1.*h),.076*h,rng.choice(('Hår','Hår','Lyst hår','Lyst hår','Rød lakk','Hvit lakk')),.045*h,n=6)


def person(f, rng, h=.8, gå=True, drakt=None, sitter=None):
    """Someone in the foreground, walking, standing or on a seat of the given height."""
    h *= rng.uniform(.93,1.07)
    kvinne = rng.random() < .5
    drakt = drakt or rng.choice(klær)
    ben, hud = rng.choice(('Dongeri','Dongeri','Marine','Lin','Svart lakk')), rng.choice(('Hud','Hud','Hud','Mørk hud'))
    skjørt = kvinne and sitter is None and rng.random() < .45
    løft = 0. if sitter is None else sitter-.47*h
    steg = (rng.uniform(.06,.12) if gå else .015)*h
    for s in (-1,1):
        if sitter is None:
            f.tube((s*.05*h,s*steg,.03*h),(s*.043*h,0.,.47*h),.032*h,hud if skjørt else ben,.05*h,n=6)
            f.box(s*.05*h,s*steg-.025*h,.016*h,.05*h,.1*h,.032*h,rng.choice(('Svart lakk','Hvit lakk','Ferniss')))
        else:
            f.tube((s*.05*h,.02*h,sitter+.05*h),(s*.06*h,-.22*h,sitter+.05*h),.045*h,ben,n=6)
            f.tube((s*.06*h,-.22*h,sitter+.05*h),(s*.06*h,-.22*h,max(.02*h,sitter-.3*h)),.036*h,ben,n=6)
        f.tube((s*.115*h,0.,.77*h+løft),(s*.14*h,-s*.6*steg-(0. if sitter is None else .09*h),.6*h+løft),.03*h,drakt,n=5)
        f.tube((s*.14*h,-s*.6*steg-(0. if sitter is None else .09*h),.6*h+løft),(s*.12*h,-s*1.2*steg-(.03 if sitter is None else .2)*h,(.44 if sitter is None else .56)*h+løft),.024*h,hud,.02*h,n=5)
    if skjørt:
        f.tube((0.,0.,.27*h),(0.,0.,.52*h),.13*h,drakt,.075*h,n=8)
    f.tube((0.,0.,.46*h+løft),(0.,0.,.58*h+løft),.088*h,drakt if kvinne else ben,.08*h,n=8)
    f.tube((0.,0.,.57*h+løft),(0.,0.,.79*h+løft),.08*h,drakt,.115*h,n=8)
    f.tube((0.,0.,.79*h+løft),(0.,0.,.82*h+løft),.115*h,drakt,.05*h,n=8)
    f.lump(0.,-.004*h,.9*h+løft,.058*h,.064*h,.078*h,hud,n=8,bands=4)
    hår = rng.choice(('Hår','Hår','Lyst hår','Lyst hår','Grå ull'))
    if rng.random() < .16:
        f.tube((0.,0.,.945*h+løft),(0.,0.,.955*h+løft),.12*h,'Lin',n=10)
        f.tube((0.,0.,.95*h+løft),(0.,0.,1.*h+løft),.068*h,'Lin',.055*h,n=8)
    else:
        f.lump(0.,.016*h,.925*h+løft,.064*h,.066*h,.072*h,hår,n=8,bands=4)
        if kvinne:
            f.lump(0.,.045*h,.86*h+løft,.052*h,.036*h,.08*h,hår,n=7,bands=3)


def folk(navn, steder, rng, h=.4):
    """Couples and small groups around (x, d, z or None, how many)."""
    f = Frame(navn)
    for x,d,z,n in steder:
        way = rng.uniform(0.,360.)
        for i in range(n):
            a, q = 6.283*i/n+rng.uniform(-.4,.4), 0. if n == 1 else (.33+.06*n)*h
            p, o = x+q*cos(a), d+q*sin(a)
            menneske(f.child(p,o,jord(p,o) if z is None else z,way+rng.uniform(-40.,40.)),rng,h)


def benk(f, w=.8):
    f.box(0.,0.,.2,w,.22,.035,'Treverk')
    f.box(0.,.12,.34,w,.03,.15,'Treverk')
    for s in (-1,1):
        f.box(s*w*.38,.01,.1,.04,.2,.2,'Jern')


def måke(f, l, flyr=True, bank=0.):
    """A gull, gliding or at rest."""
    f.lump(0.,0.,0.,.2*l,.075*l,.068*l,'Hvit lakk',n=7,bands=4)
    f.lump(.19*l,0.,.045*l,.06*l,.05*l,.05*l,'Hvit lakk',n=6,bands=3)
    f.tube((.235*l,0.,.045*l),(.3*l,0.,.03*l),.016*l,'Gul lakk',.004*l,n=4)
    f.shape([(-.15*l,.03*l,.01*l),(-.15*l,-.03*l,.01*l),(-.29*l,.045*l,.012*l),(-.29*l,-.045*l,.012*l)],[(0,2,3,1)],'Hvit lakk')
    if flyr:
        for s in (-1,1):
            f.shape([(.07*l,0.,.03*l),(-.09*l,0.,.03*l),(.09*l,s*.3*l,(.13+bank*s)*l),(-.05*l,s*.3*l,(.13+bank*s)*l),(-.07*l,s*.64*l,(.05+2.*bank*s)*l)],[(0,1,3,2)[::s],(2,3,4)[::s]],'Sink')
    else:
        f.lump(-.05*l,0.,.026*l,.17*l,.07*l,.055*l,'Sink',n=7,bands=4)
        f.shape([(-.17*l,.025*l,.03*l),(-.17*l,-.025*l,.03*l),(-.33*l,0.,.03*l)],[(0,2,1)],'Svart lakk')
        for s in (-1,1):
            f.tube((.01*l,s*.03*l,-.05*l),(.01*l,s*.03*l,-.15*l),.008*l,'Gul lakk',n=3)


def flagg(f, l, navn, vind=8.):
    """The Norwegian flag, flying to the right. The first column of points hangs on the pole. The cloth moves in the app."""
    us, vs = [v/22. for v in (0.,3.,6.,7.,9.,10.,13.,16.,19.,22.)], [v/16. for v in (0.,3.,6.,7.,9.,10.,13.,16.)]
    n = len(vs)
    høy = l*16/22
    points = [(l*u,.09*l*u*sin(6.2*u+.5*v),høy*(1.-v)-.09*l*u*u) for u in us for v in vs]
    b = city_parts()
    for tone in ('ba2f35','f4f1ea','24386a'):
        faces = []
        for i in range(len(us)-1):
            for j in range(n-1):
                blå, hvit = i == 3 or j == 3, i in (2,4) or j in (2,4)
                if tone == ('24386a' if blå else 'f4f1ea' if hvit else 'ba2f35'):
                    faces.append((i*n+j,i*n+j+1,i*n+j+n+1,i*n+j+n))
        used = sorted({k for q in faces for k in q})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in q) for q in faces],tone)
    b.draw(navn,*lokalt(f.p(0.,0.,0.)),radians(vind))['breeze'] = 1.


# --- Trees ---------------------------------------------------------------------------------------

def lauvtre(x, d, h, r, rng, familie='Lauv', antall=9, navn='Crown clusters • byen', z=None, tett=False, fot=.3):
    """A town tree: a short trunk, a few limbs and a rounded crown, paler towards the top."""
    z = jord(x,d) if z is None else z
    f = Frame('Stammer',x,d,z,0.)
    bark = 'Bjørkestamme' if familie == 'Bjørk' else 'Stamme'
    f.tube((0.,0.,-.06),(0.,0.,(fot+.2)*h),.028*h**.8,bark,.018*h**.8,n=6)
    for a in (.4,2.5,4.6):
        f.tube((0.,0.,(fot+.05)*h),(.42*r*cos(a),.42*r*sin(a),(fot+.36)*h),.014*h**.8,bark,.006,n=4)
    krone = f.child(name=navn)
    start = len(krone.parts.faces)
    for i in range(antall):
        c = 1.-2.*(i+.5)/antall
        a, q = 2.39996*i+rng.uniform(-.3,.3), .62*r*sqrt(max(0.,1.-.8*c*c))*rng.uniform(.85,1.12)
        k = r*rng.uniform(.42,.54)
        krone.spray(q*cos(a),q*sin(a),h*(fot+.36+.27*c+rng.uniform(-.02,.02)),k,k,.17*h*rng.uniform(.9,1.1),
                    '%s %d'%(familie,max(1,min(5,round(3.+1.3*c+rng.uniform(-.6,.6))))),rng,n=6,close=tett)
    krone.finish_crown(start)


def furu(stammer, kroner, x, d, z, h, tone, rng, skyer=7, kvister=5):
    """A coastal pine: a bare reddish trunk and a few flat clouds of needles, bent by the wind."""
    lean = rng.uniform(-.02,.13)*h
    stammer.tube((x,d,z-.06),(x+.6*lean,d,z+.55*h),.03*h,'Furustamme',.022*h,n=5)
    stammer.tube((x+.6*lean,d,z+.55*h),(x+lean,d,z+.9*h),.022*h,'Furustamme',.008*h,n=4)
    first, a0 = len(kroner.parts.faces), rng.uniform(0.,6.)
    for i in range(skyer):
        q = i/(skyer-1.)
        a, ut = a0+2.4*i, .25*h*(1.-.85*q)*rng.uniform(.8,1.2)
        cx, cd, cz = x+lean*(.6+.4*q)+ut*cos(a), d+ut*sin(a), z+h*(.52+.44*q)
        s = h*(.185-.06*q)*rng.uniform(.88,1.15)*(1.+.045*(7-skyer))
        t = max(0,min(5,tone+round(1.6*q-.9+rng.uniform(-.4,.4))))
        kroner.lump(cx,cd,cz,s,s,.62*s,'Furu %d'%t,rng,6,3)
        for j in range(kvister):
            b = a+2*pi/kvister*j+rng.uniform(-.3,.3)
            e = s*rng.uniform(.34,.5)
            p = (cx+.92*s*cos(b),cd+.92*s*sin(b),cz+rng.uniform(-.15,.4)*s)
            kroner.face([(p[0]-e*sin(b),p[1]+e*cos(b),p[2]-.1*e),(p[0]+e*sin(b),p[1]-e*cos(b),p[2]-.1*e),(p[0]+.9*e*cos(b),p[1]+.9*e*sin(b),p[2]+.5*e)],'Furu %d'%min(6,t+1))
    kroner.finish_crown(first)
    kroner.parts.crown_faces[-1] = (first,len(kroner.parts.faces),xyz(x,d,z))


def bjørk(stammer, kroner, x, d, z, h, tone, rng, familie='Bjørk', kvister=24):
    """A light, open crown: two shaded cores under loose sprays of leaves."""
    first = len(kroner.parts.faces)
    stammer.tube((x,d,z-.05),(x+.03*h,d,z+.6*h),.028*h,'Bjørkestamme' if familie == 'Bjørk' else 'Stamme',.012*h,4)
    for a,c,q in ((0.,.52,.27),(.05,.76,.19)):
        kroner.lump(x+a*h,d,z+c*h,q*h,q*h,.24*h,'%s %d'%(familie,max(0,tone-1)),rng,6,3)
    for i in range(kvister):
        a, v = i*2.4+rng.random(), rng.uniform(-.9,1.)
        q = .3*h*(1-v*v)**.5*rng.uniform(.75,1.1)
        p = (x+q*cos(a),d+q*sin(a),z+h*(.62+.36*v))
        e = rng.uniform(.07,.13)*h
        t = '%s %d'%(familie,max(0,min(6,tone+round(1.2*v+rng.uniform(-.6,.6)))))
        kroner.face([(p[0]-e,p[1],p[2]-.5*e),(p[0]+.3*e,p[1]-e,p[2]-.2*e),(p[0]+e,p[1],p[2]+.5*e),(p[0]-.2*e,p[1]+.6*e,p[2]+e)],t)
    kroner.parts.crown_faces.append((first,len(kroner.parts.faces),xyz(x,d,z)))


# --- Ground and quays --------------------------------------------------------------------------

def plan(name, loop, mat, z=0.):
    """One piece of level ground inside an outline."""
    if sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1])) < 0.:
        loop = loop[::-1]
    return mesh(name,[xyz(x,d,z) for x,d in loop],[tuple(range(len(loop)))],mat)


def teppe(name, X, D, Z, mat, behold=None, **felter):
    """A sheet over a grid of points. behold says which points matter, felter are values for the shader."""
    n, m = X.shape
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    quads = np.stack((a,a+m,a+m+1,a+1),1)
    if behold is not None:
        quads = quads[behold.ravel()[quads].any(1)]
    used, back = np.unique(quads,return_inverse=True)
    points = np.stack((X.ravel(),D.ravel(),Z.ravel()),1)[used]
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(quads.shape).tolist(),mat,True)
    for label,values in felter.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used].astype(np.float32))
    return ob, used


def kaimur(points, navn='Kaimur', topp=0., bunn=-1.2, lapp='Granitt'):
    """A quay wall of dressed stone with its coping, along points that have the water on their right."""
    f = Frame(navn)
    for nr,((a,b),(p,q)) in enumerate(zip(points,points[1:])):
        m = hypot(p-a,q-b)
        g = f.child(a,b,0.,degrees(atan2(q-b,p-a)))
        g.face([(0.,0.,bunn),(m,0.,bunn),(m,0.,topp-.1),(0.,0.,topp-.1)],'Kaistein')
        n = max(1,round(m/.8))
        for i in range(n):
            g.box(m*(i+.5)/n,.1,topp-.03+.005*(nr%2),m/n-.015,.34,.15,lapp)
        for i in range(max(1,round(m/1.9))):          # fenders
            g.box(m*(i+.5)/max(1,round(m/1.9)),-.045,topp-.36,.09,.09,.62,'Tjære')


def pælekai(points, navn='Pælekai'):
    """The edge of a boardwalk on piles, with the shade below it."""
    f = Frame(navn)
    for (a,b),(p,q) in zip(points,points[1:]):
        m = hypot(p-a,q-b)
        g = f.child(a,b,0.,degrees(atan2(q-b,p-a)))
        g.face([(0.,.55,-1.2),(m,.55,-1.2),(m,.55,-.06),(0.,.55,-.06)],'Tjære')
        g.box(.5*m,.03,-.11,m+.02,.14,.2,'Pæl')
        g.box(.5*m,.02,.055,m,.12,.09,'Grått tre')
        n = max(1,round(m/.86))
        for i in range(n+1):
            x = min(m-.08,max(.08,m*i/n))
            g.tube((x,-.03,-1.25),(x,-.03,.03 if i%3 else .3),.085,'Pæl',.08,n=8)


def sti(points, w, mat='Gangvei', løft=.014, steg=.6, n=4):
    """A path on the ground whose edges dip into it, so that no slit opens below them."""
    fine = []
    line = kurve(points,8)
    for (a,b),(p,q) in zip(line,line[1:]):
        m = max(1,round(hypot(p-a,q-b)/steg))
        fine += [(a+(p-a)*k/m,b+(q-b)*k/m) for k in range(m)]
    fine.append(line[-1])
    rader = []
    for i,(x,d) in enumerate(fine):
        a, b = fine[max(0,i-1)], fine[min(len(fine)-1,i+1)]
        q = hypot(b[0]-a[0],b[1]-a[1])
        rader.append((x,d,-(b[1]-a[1])/q,(b[0]-a[0])/q))

    def punkt(i, j):
        x, d, u, v = rader[i]
        kant = j in (0,n+2)
        o = w*(j/(n+2)-.5) if kant else (w-.08)*((j-1)/n-.5)
        return xyz(x+o*u,d+o*v,jord(x+o*u,d+o*v)+(-.04 if kant else løft))
    grid_mesh('Gravel',len(rader)-1,n+2,punkt,mat)


def bakken():
    """The paved quays, the lawn on the left and the hill, side by side without overlap."""
    plan('Open forum',kilden_kai+[(-10.6,9.4),(-11.6,-4.4),(-31.,-.8)],'Kaidekke')
    plan('Field',[(-31.,-.8),(-11.6,-4.4),(-10.6,9.4),(-31.,9.4)],'Gress')
    pir = brygge_kai[3:7]
    plan('Quay coping',pir,'Kaibord')
    plan('Open forum',brygge_kai[:4]+brygge_kai[6:]+[(-31.,-68.)],'Brostein')
    kaimur(kilden_kai)
    kaimur(brygge_kai[:4])
    kaimur(brygge_kai[6:])
    pælekai(pir)
    xs, ds = np.linspace(-31.,10.6,250), np.concatenate((np.linspace(8.9,30.,96),np.linspace(30.4,51.,44)))
    X, D = np.meshgrid(xs,ds,indexing='ij')
    H = åsen(X,D)
    inn = avstand(odderøya,X,D)
    H[:,0] = np.where(inn[:,0] > .1,.7,-.5)
    gx, gd = np.gradient(H,xs,ds)
    bratt = np.hypot(gx,gd)
    grønt = np.clip(.66+.62*bd._fractal(.42*X,.5*D,57,4)-1.25*np.clip(bratt-.2,0.,1.)-.2*myk((D-19.)/6.)-.95*knauser(X,D)-.9*np.exp(-np.maximum(0.,inn)/1.),0.,1.)
    teppe('Castle hill',X,D,hav_(D)+H,'Odderøya',inn > -1.1,Grønt=grønt,Vått=np.exp(-(np.maximum(0.,H-.02)/.12)**2))


# --- Kilden ----------------------------------------------------------------------------------

def bølge(t):
    """How far behind the roof edge the oak wall meets the floor, t from 0 to 1 along the front."""
    return 1.6+2.2*exp(-((t-.235)/.092)**2)+.7*exp(-((t-.4)/.07)**2)+2.35*exp(-((t-.765)/.105)**2)+.22*t


def foldet(g, b, z0, z1, mat, dyp=.055, delt=.13):
    """Upright pleats of dark metal on a wall of width b that faces -d. z0 may follow the place along the wall."""
    n = max(2,round(b/delt))
    lav = z0 if callable(z0) else lambda x: z0
    for i in range(n):
        a, c = b*(i/n-.5), b*((i+1)/n-.5)
        g.face([(a,-dyp*(i%2),lav(a)),(c,-dyp*((i+1)%2),lav(c)),(c,-dyp*((i+1)%2),z1),(a,-dyp*(i%2),z1)],mat[i%2] if isinstance(mat,tuple) else mat)


glass_inn = 1.2                              # the glass stands this far behind the roof edge


def kilden(rng):
    """The theatre: a wall of oak boards that leans out over the quay in waves, a glass foyer below it and dark pleated metal round the rest."""
    x, d, turn = kilden_sted
    f = Frame('Kilden',x,d,0.,turn)
    L, H, W = KL, KH, KW
    metall = 'Mørkt metall','Mørkt metall 2'
    g = f.child(name='Kilden • eikevegg')
    n, m = 104, 10
    for i in range(n):
        t0, t1 = i/n, (i+1)/n
        u0, u1, d0, d1 = L*(t0-.5), L*(t1-.5), bølge(t0), bølge(t1)
        skjøt = sorted(rng.uniform(.08,.95) for _ in range(2))
        toner = [rng.choice(eik) for _ in range(3)]
        o = .011*(i%2)                       # every other board stands a little proud
        for j in range(m):
            a, b = j/m, (j+1)/m
            tone = toner[sum(q < .5*(a+b) for q in skjøt)]
            low, high = [(u0,d0*b-o,H*(1.-b)),(u1,d1*b-o,H*(1.-b))], [(u1,d1*a-o,H*(1.-a)),(u0,d0*a-o,H*(1.-a))]
            g.face([low[0],low[1],high[0]],tone)
            g.face([low[0],high[0],high[1]],tone)
    # Foyer: floor, glass and bars.
    k = 26
    for i in range(k):
        t0, t1 = i/k, (i+1)/k
        u0, u1, d0, d1 = L*(t0-.5), L*(t1-.5), bølge(t0), bølge(t1)
        f.face([(u0,glass_inn-.04,.022),(u1,glass_inn-.04,.022),(u1,d1,.022),(u0,d0,.022)],'Eikegulv')
        z0, z1 = H*(1.-glass_inn/d0), H*(1.-glass_inn/d1)
        q = f.child(name='Kilden • glass')
        q.face([(u0+.012,glass_inn,.03),(u1-.012,glass_inn,.03),(u1-.012,glass_inn,z1-.015),(u0+.012,glass_inn,z0-.015)],'Low iron glass')
        f.box(u0+.0001,glass_inn,.5*z0,.03,.075,z0,'Jern')
        f.beam((u0,glass_inn-.012,z0+.012),(u1,glass_inn-.012,z1+.012),.05,.09,'Jern')
        for z in (.96,1.9):
            if min(z0,z1) > z+.24:
                f.box(.5*(u0+u1),glass_inn-.006,z,L/k-.03,.05,.022,'Jern')
    f.box(.5*L-.016,glass_inn,.5*H*(1.-glass_inn/bølge(1.)),.03,.075,H*(1.-glass_inn/bølge(1.)),'Jern')
    f.box(0.,glass_inn-.02,.02,L-.02,.12,.05,'Jern')
    for t in (.222,.752):                    # doors
        u = L*(t-.5)
        for s in (-1,0,1):
            f.box(u+s*.32,glass_inn-.05,.41,.29,.03,.78,'Messing' if s else 'Jern')
            tavle(f,u+s*.32,glass_inn-.068,.41,.22,.68,'Rute 5')
        f.box(u,glass_inn-.12,.84,1.12,.3,.045,'Messing')
    r = f.child(name='Kilden • foajé')
    for t,b in ((.3,1.3),(.7,1.5)):          # bars
        u = L*(t-.5)
        r.box(u,1.95,.2,b,.22,.4,'Eik 3')
        r.box(u,1.95,.41,b+.08,.3,.03,'Messing')
        r.box(u,1.83,.06,b-.04,.02,.05,'Varm list')
    for i in range(34):                      # globes on long wires
        t = rng.uniform(.13,.36) if i%2 else rng.uniform(.62,.93)
        u, v = L*(t-.5), rng.uniform(1.4,1.35+.45*(bølge(t)-1.2))
        tak = H*(1.-v/bølge(t))
        z = tak-rng.uniform(.25,.75)
        if z > .75:
            r.tube((u,v,z),(u,v,tak),.004,'Jern',n=3)
            r.lump(u,v,z,.045,.045,.045,'Lyktelys',n=7,bands=4)
    for i in range(22):
        t = rng.uniform(.15,.36) if i%2 else rng.uniform(.63,.92)
        u, v = L*(t-.5), rng.uniform(1.36,1.3+.62*(bølge(t)-1.2))
        menneske(r.child(u,v,.03,rng.uniform(0.,360.)),rng,.42)
    for t,watt in ((.17,18.),(.24,34.),(.31,24.),(.41,12.),(.67,22.),(.745,36.),(.82,34.),(.89,16.)):
        z = .46*H*(1.-glass_inn/bølge(t))
        r.light('Kilden • foajé',(L*(t-.5),.5*(glass_inn+bølge(t)*(1.-z/H)),z),watt,.3,'ffbd74')
    for t in (.08,.28,.5,.72,.93):           # light along the quay that grazes the oak
        r.light('Kilden • eik',(L*(t-.5),-1.5,.12),46.,.3,'ffc98a',(L*(t-.5),.9,2.7))
        f.box(L*(t-.5),-1.5,.03,.16,.1,.06,'Jern')
        golv(f,L*(t-.5),-1.5,.064,.12,.06,'Lyktelys')
    # The deep roof edge and the dark halls behind it.
    f.box(0.,.03,H+.1,L+.14,.2,.2,'Mørkt metall 2')
    f.box(0.,-.0745,H+.1,L+.1,.009,.03,'Messing')
    d0, d1 = bølge(0.), bølge(1.)
    q = f.child(-.5*L,.5*W,0.,-90.)
    foldet(q,W,lambda s: max(-.05,H*(1.-(.5*W-s)/d0)),H+.2,metall)
    for s,z,h in ((-1.9,2.5,1.7),(-1.62,1.9,1.1),(-.85,2.9,1.),(-.2,1.5,1.5),(.35,2.7,1.2)):
        q.box(s,-.05,z,.15,.09,h+.05,'Jern')
        tavle(q,s,-.098,z,.1,h,ruter[(3,5,4)[int(s*7)%3]])
    q.box(-1.55,-.05,.5,1.15,.1,1.,'Jern')   # the scene dock
    tavle(q,-1.55,-.104,.48,1.05,.92,'Mørkt metall')
    for z in (.2,.42,.64):
        tavle(q,-1.55,-.112,z,1.05,.016,'Jern')
    q.box(-.2,-.05,.36,.42,.1,.76,'Jern')
    tavle(q,-.2,-.104,.34,.32,.66,'Rute 5')
    q.box(-.2,-.2,.79,.6,.4,.04,'Jern')
    f.face([(.5*L,d1,-.05),(.5*L,W,-.05),(.5*L,W,H+.2),(.5*L,0.,H+.2)],metall[0])
    f.face([(.5*L,W,-.05),(-.5*L,W,-.05),(-.5*L,W,H+.2),(.5*L,W,H+.2)],metall[0])
    f.face([(-.5*L,.13,H+.1),(.5*L,.13,H+.1),(.5*L,W,H+.1),(-.5*L,W,H+.1)],'Takpapp')
    for a in range(1,20):                    # standing seams
        f.box(L*(a/20-.5),.5*W+.06,H+.107,.022,W-.2,.02,'Mørkt metall')
    for s in (-1,1):
        f.box(s*(.5*L-.03),.5*W+.06,H+.17,.1,W-.1,.16,'Mørkt metall 2')
    f.box(0.,W-.04,H+.17,L,.1,.16,'Mørkt metall 2')
    for u,v,w,l,h in ((-2.35,3.75,3.4,2.5,1.2),(2.9,3.8,3.7,2.9,.62),(.45,4.1,1.1,1.9,.36)):       # fly tower, concert hall and plant
        t = f.child(u,v,H+.1)
        for i,(e,q_,sett) in enumerate(sider(t,w,l)):
            if sett:
                foldet(e,q_,0.,h,metall,.04,.13)
            else:
                e.face([(-.5*q_,0.,0.),(.5*q_,0.,0.),(.5*q_,0.,h),(-.5*q_,0.,h)],metall[0])
        golv(t,0.,0.,h-.03,w,l,'Takgrus')
        for s in (-1,1):
            t.box(s*(.5*w-.02),0.,h-.01,.07,l+.06,.07,'Mørkt metall 2')
            t.box(0.,s*(.5*l-.02),h-.008,w+.06,.07,.07,'Mørkt metall 2')
        for a in range(3 if w > 2. else 1):
            t.box((a-.9)*.3*w,.1*l*(-1)**a,h+.07,.3,.42,.2,'Sink')
            t.box((a-.9)*.3*w,.1*l*(-1)**a,h+.175,.24,.36,.02,'Jern')
    for u in (-4.7,-4.1,.1,.9,5.1):           # skylights along the front
        f.box(u,1.15,H+.17,.44,.9,.15,'Sink')
        golv(f,u,1.15,H+.25,.36,.82,'Silovindu')
    for u,v in ((-4.8,3.1),(-4.8,4.3),(5.15,3.),(5.15,4.4),(-.45,1.2),(1.9,1.1)):
        f.tube((u,v,H+.1),(u,v,H+.42),.07,'Sink',n=8)
        drei(f,[(H+.42,.11),(H+.46,.11),(H+.5,.03)],'Sink',8,u,v)
    f.box(-2.35,2.47,H+.95,.5,.03,.06,'Varm list')


def kildenplassen(rng):
    """Life on the quay before the theatre: broad oak steps to the water, lamps, benches, pennants and people."""
    x, d, turn = kilden_sted
    f = Frame('Kildenplassen',x,d,0.,turn)
    for k,z in enumerate((-.12,-.3,-.48,-.66)):          # the steps
        f.box(.7,-3.86-.3*k,z,5.4,.32,.17,'Eik 0' if k%2 else 'Eik 4')
    f.box(.7,-4.52,-.84,5.36,1.4,.3,'Tjære')
    for i in range(9):
        k = rng.randrange(3)
        person(f.child(-1.7+.62*i+rng.uniform(-.1,.1),-3.8-.3*k,(-.035,-.215,-.395)[k],rng.uniform(-25.,25.)),rng,.43,sitter=.02)
    for i in range(7):
        mast(f,-5.6+1.95*i,-2.95,1.55,20. if i%2 == 0 else 0.)
    for u,v,w in ((-4.7,-2.1,1.3),(-1.9,-2.2,1.3),(3.9,-2.2,1.3),(6.2,-2.,1.1)):      # seats of oak on concrete
        f.box(u,v,.07,w,.3,.14,'Betong')
        f.box(u,v,.165,w+.06,.34,.05,'Eik 1')
        for s in (-1,1):
            if rng.random() < .8:
                person(f.child(u+s*.3*w,v,0.,rng.uniform(-30.,30.)),rng,.42,sitter=.2)
    for i,tone in enumerate(('Oransje lakk','Gul lakk','Turkis lakk','Hvit lakk')):              # plain pennants
        u, v = -5.2+.43*i, -2.72
        f.tube((u,v,0.),(u,v,2.35),.02,'Rustfritt',.012,6)
        for s in (1,-1):
            f.face([(u+.02,v+.004*s,2.28),(u+.02,v+.004*s,.95),(u+.34,v+.03+.004*s,1.02),(u+.36,v+.03+.004*s,2.24)][::s],tone)
    for v,u in ((-1.05,8.8),(-2.55,7.5)):    # bands of pale granite in the paving
        f.box(.5*(u-6.8),v,-.02,u+6.8,.09,.05,'Granitt')
    for i in range(11):
        f.box(-6.6+1.4*i,-1.8,-.02,.07,1.41,.05,'Granitt')
    for i in range(8):                       # bicycles by the scene dock
        g = f.child(-7.1-.04*(i%2),-1.2+.26*i,0.,4.)
        for u in (-.17,.17):
            g.line([(u+.12*cos(2*pi*k/12),0.,.125+.12*sin(2*pi*k/12)) for k in range(13)],.009,'Gummi',n=4)
        tone = rng.choice(('Rød lakk','Turkis lakk','Marine','Gul lakk','Hvit lakk'))
        g.line([(-.17,0.,.125),(-.03,0.,.13),(.12,0.,.3),(-.07,0.,.3),(-.03,0.,.13)],.011,tone,n=4)
        g.line([(-.17,0.,.125),(-.07,0.,.3),(-.08,0.,.36)],.01,tone,n=4)
        g.line([(.17,0.,.125),(.12,0.,.3),(.1,0.,.38)],.01,tone,n=4)
        g.box(-.085,0.,.37,.1,.05,.025,'Svart lakk')
        g.box(.1,0.,.385,.03,.2,.018,'Svart lakk')
    folk('Folk på Odderøya',[(*på_land(*lokalt(f.p(rng.uniform(-6.4,8.4),rng.uniform(-3.2,.6),0.))[:2]),0.,rng.choice((1,2,2,3))) for _ in range(34)],rng,.41)
    for i,(a,b) in enumerate(((-4.75,-11.3),(-7.5,-11.75),(-9.1,-11.8),(-10.75,-10.9))):          # birches in low oak tubs on the bastion
        t = Frame('Kildenplassen',a,b,0.)
        drei(t,[(0.,.42),(.26,.46)],'Eik 3',10)
        drei(t,[(.26,.42),(.268,.42)],'Jord',10)
        lauvtre(a,b,1.8+.22*(i%2),.6,rng,'Bjørk',13,z=.2,fot=.3,tett=True)
        ta(a,b,.6)
    for a,b,h in ((6.45,-1.1,1.5),(6.95,2.1,1.7),(6.75,5.3,1.5)):          # and three on the quay by the silo
        t = Frame('Kildenplassen',a,b,0.)
        drei(t,[(0.,.36),(.22,.4)],'Eik 3',10)
        drei(t,[(.22,.36),(.228,.36)],'Jord',10)
        lauvtre(a,b,h,.5,rng,'Rogn',12,z=.17,fot=.3,tett=True)
    for a,b,v in ((5.3,.1,30.),(5.75,3.7,96.)):
        g = Frame('Kildenplassen',a,b,0.,v)
        g.box(0.,0.,.07,1.2,.3,.14,'Betong')
        g.box(0.,0.,.165,1.26,.34,.05,'Eik 1')
    t = Frame('Kildenplassen',-8.7,-9.2,0.,14.)          # a kiosk with a few tables
    t.box(0.,0.,.36,1.3,.8,.72,'Eik 4')
    t.box(0.,-.02,.76,1.56,1.1,.07,'Mørkt metall')
    t.box(0.,-.405,.45,1.06,.03,.36,'Karm')
    tavle(t,0.,-.424,.45,.98,.3,'Rute 5')
    markise_(t,1.3,.58,.7,.76,'Turkis lakk')
    t.light('Kiosk',(0.,-.7,.5),6.,.12,'ffcb8e')
    for i,(a,b,tone) in enumerate(((-9.9,-10.2,'Hvit lakk'),(-8.5,-10.5,'Turkis lakk'),(-7.4,-9.9,'Hvit lakk'),(-10.9,-9.6,'Turkis lakk'))):
        kafé(Frame('Kildenplassen',a,b,0.,40.*i),rng,tone,.52)
    k = Frame('Svaberg',-10.2,-6.6,0.)       # a hump of bedrock left standing, with two pines
    for a,b,r,h in ((0.,0.,1.15,.42),(.9,.5,.8,.3),(-.8,.45,.7,.24)):
        k.lump(a,b,-.1,r,.72*r,h+.1,'Fjell lys',rng,n=13,bands=7)
    for a,b,h in ((-10.4,-6.4,1.7),(-9.4,-6.,1.35),(-10.9,-6.1,1.2)):
        furu(Frame('Stammer'),Frame('Pine foliage • Odderøya'),a,b,.2,h,2,rng)
    ta(-10.2,-6.4,1.3)
    for i in range(8):                       # bollards along the quay
        t = f.child(-5.6+1.62*i,-3.45,.04)
        if not -2.1 < -5.6+1.62*i < 3.5:
            drei(t,[(0.,.075),(.13,.055),(.15,.09),(.2,.09)],'Jern',8)


# --- Kunstsilo -------------------------------------------------------------------------------

def rundt(name, pieces, mat):
    """Smooth round shafts in one mesh: (frame, x, d, radius, z0, z1, first and last angle)."""
    vs, fs = [], []
    for f,x,d,r,z0,z1,a0,a1 in pieces:
        n, k = max(8,round(36*(a1-a0)/(2*pi))), len(vs)
        for i in range(n+1):
            a = a0+(a1-a0)*i/n
            vs += [f.p(x+r*cos(a),d+r*sin(a),z) for z in (z0,z1)]
        fs += [(k+2*i,k+2*i+2,k+2*i+3,k+2*i+1) for i in range(n)]
    return mesh(name,vs,fs,mat,True)


def kunstsilo(rng):
    """The old grain silo: three rows of five white cylinders under a crown of glass, a square stair tower and the lower storehouse."""
    x, d, turn = silo_sted
    f = Frame('Kunstsilo',x,d,0.,turn)
    r, p, nx, ny, H = .332,.67,5,3,5.95
    b, l = nx*p, ny*p
    deler = []
    for i in range(nx):
        for j in range(ny):
            if j == 0 or i in (0,nx-1):
                deler.append((f,(i-.5*(nx-1))*p,(j-.5*(ny-1))*p,r,-.1,H,0.,2*pi))
    rundt('Kunstsilo • siloer',deler,'Silo hvit')
    kloss(f,[(-.5*b+.3,-.5*l+.26),(.5*b-.3,-.5*l+.26),(.5*b-.3,.5*l-.26),(-.5*b+.3,.5*l-.26)],-.1,H-.02,'Silo grå')
    f.box(0.,0.,H+.05,b+.1,l+.1,.13,'Silo hvit')
    # The crown.
    z0, z1 = H+.115, H+.86
    for i,(g,n,sett) in enumerate(sider(f,b-.14,l-.14)):
        k = round(n/.24)
        g.face([(-.5*n,0.,z0),(.5*n,0.,z0),(.5*n,0.,z1),(-.5*n,0.,z1)],'Kroneglass')
        for a in range(k+1):
            g.box(n*(a/k-.5),-.02,.5*(z0+z1),.026,.04,z1-z0,'Karm')
        g.box(0.,-.016,z0+.3,n,.03,.02,'Karm')
    f.box(0.,0.,z1+.03,b+.02,l+.02,.07,'Silo hvit')
    golv(f,0.,0.,z1+.071,b-.12,l-.12,'Takgrus')
    f.box(.3,.1,z1+.13,.7,.6,.14,'Sink')
    # A tall glazed slit and the entrance.
    f.box(.0,-.5*l-.02,.52,1.5,.34,1.04,'Karm')
    tavle(f,0.,-.5*l-.196,.5,1.36,.92,'Silovindu')
    for u in (-.42,-.14,.16,.44):
        tavle(f,u,-.5*l-.204,.5,.022,.92,'Karm')
    f.box(0.,-.5*l-.42,1.07,1.7,.8,.06,'Karm')
    # Stair tower and storehouse to the left.
    t = f.child(-.5*b-.4,-.12)
    w, h = .84, H+1.02
    t.box(0.,0.,.5*h-.05,w,w,h+.1,'Silo hvit')
    t.box(0.,0.,h+.03,w+.06,w+.06,.06,'Silo grå')
    for i,(g,n,sett) in enumerate(sider(t,w,w)):
        if sett and i != 2:
            for k in range(8):
                g.box(-.14 if i == 0 else .1,-.006,.75+.78*k,.17,.03,.4,'Silo grå')
                tavle(g,-.14 if i == 0 else .1,-.024,.75+.78*k,.13,.35,'Silovindu')
    s = f.child(-.5*b-2.35,.12)
    w, l2, h = 3.02, 2.1, 4.85
    s.box(0.,0.,.5*h-.05,w,l2,h+.1,'Silo hvit')
    for i,(g,n,sett) in enumerate(sider(s,w,l2)):
        if not sett or i == 2:
            continue
        k = round(n/.36)
        for a in range(k+1):
            g.box((n-.1)*(a/k-.5),-.03,.5*h,.09,.06,h-.02,'Silo hvit')
        for a in range(k):
            for z in range(5):
                tavle(g,(n-.1)*((a+.5)/k-.5),-.008,.6+.92*z,.17,.42,'Silovindu' if (a*3+z)%4 else 'Rute 1')
    s.box(0.,0.,h+.06,w+.16,l2+.16,.12,'Silo hvit')
    golv(s,0.,0.,h+.125,w-.02,l2-.02,'Takgrus')
    for u in (-.9,.1,.9):
        s.box(u,.2,h+.2,.4,.6,.15,'Sink')
    for a in range(5):                       # floodlight up the cylinders
        u = (a-2)*p
        f.light('Kunstsilo',(u+.12,-.5*l-1.3,.2),46.,.25,'fff0d8',(u,-.5*l,3.9))
    f.light('Kunstsilo',(-.5*b-.4,-1.75,.2),44.,.25,'fff0d8',(-.5*b-.4,-.5,4.4))
    f.light('Kunstsilo • krone',(0.,-.5*l-.5,H+.5),16.,.4,'ffd79a')
    folk('Folk på Odderøya',[(*på_land(*lokalt(f.p(rng.uniform(-1.6,3.4),rng.uniform(-3.4,-1.5),0.))[:2]),0.,rng.choice((1,2,2,3))) for _ in range(8)],rng,.38)
    for u,v in ((-1.8,-2.7),(.9,-2.7),(-.5,-5.7)):
        mast(f,u,v,1.4,14. if v > -3. else 0.)
    ta(x,d,3.)
    ta(*lokalt(s.p(0.,0.,0.))[:2],2.4)


# --- Odderøya --------------------------------------------------------------------------------

def bilde(x, d, z):
    return lens.see(x,d,z)


def på_bildet(u, top, d0=9.6, d1=44.):
    """The place on the hill that the picture shows at u and top."""
    best = None
    for d in np.linspace(d0,d1,150).tolist():
        x = u/lens.scale(d,0.)
        z = jord(x,d)
        v = bilde(x,d,z)[1]
        if best is None or v < best[0]:
            best = (v,x,d,z)
        if v <= top:
            return x, d, z
    return best[1:]


def fyrlykt(f, k, watt=0.):
    """A lantern with its gallery, k metres wide."""
    drei(f,[(0.,.62*k),(.08*k,.62*k)],'Svart lakk',12)
    for i in range(10):
        a = 2*pi*i/10
        f.tube((.58*k*cos(a),.58*k*sin(a),.08*k),(.58*k*cos(a),.58*k*sin(a),.42*k),.012*k,'Svart lakk',n=3)
    f.line([(.58*k*cos(2*pi*i/12),.58*k*sin(2*pi*i/12),.42*k) for i in range(13)],.013*k,'Svart lakk',n=3)
    drei(f,[(.08*k,.34*k),(.7*k,.34*k)],'Fyrlys',10)
    for i in range(10):
        a = 2*pi*(i+.5)/10
        f.tube((.345*k*cos(a),.345*k*sin(a),.08*k),(.345*k*cos(a),.345*k*sin(a),.7*k),.02*k,'Karm',n=3)
    drei(f,[(.7*k,.44*k),(.78*k,.42*k),(1.04*k,.12*k),(1.16*k,.1*k),(1.2*k,.02*k)],'Rød lakk',12)
    if watt:
        f.light('Fyr',(0.,-.7*k,.45*k),watt,.2*k,'ffe9b8')


def odderøya_fyr(rng):
    """The small white light on the southern point, a wooden house with a lantern on its gable."""
    x, d = 7.62/lens.scale(45.5,hav(45.5)), 45.5
    z = jord(x,d)
    f = skaler(Frame('Odderøya fyr',x,d,z,-24.),1.35)
    f.box(0.,0.,.02,1.02,.86,.34,'Granitt')
    småhus(f.child(0.,0.,.18),.95,.8,.62,.42,'Hvit 0','Tegl 1',rng,True,fin=0,piper=0)
    t = f.child(.0,-.42,.18)
    drei(t,[(-.1,.26),(1.05,.21)],'Hvit lakk',8)
    fyrlykt(t.child(0.,0.,1.05),.42,24.)
    g = f.child(-1.35,.35,.02,14.)
    småhus(g,.7,.6,.42,.32,'Panel rød','Tegl svart',rng,fin=0)
    ta(x,d,2.)


def festning(rng):
    """Old walls and gun places along the crest, and a flagpole."""
    f = Frame('Festningsverk')
    for (u0,t0),(u1,t1) in (((-8.6,.4335),(-6.9,.4285)),((-6.9,.4285),(-5.2,.4265)),((-13.6,.4275),(-11.3,.4295)),((-2.3,.4315),(-.6,.4335)),((1.2,.4385),(2.9,.4445))):
        (a,b,_), (p,q,_) = på_bildet(u0,t0), på_bildet(u1,t1)
        m = hypot(p-a,q-b)
        n = max(3,round(m/.34))
        for i in range(n):
            (x0,d0), (x1,d1) = ((a+(p-a)*(i+j)/n,b+(q-b)*(i+j)/n) for j in (0,1))
            z0, z1 = jord(x0,d0), jord(x1,d1)
            h = .34 if i%4 == 2 else .46
            g = f.child(x0,d0,0.,degrees(atan2(d1-d0,x1-x0)))
            w = hypot(x1-x0,d1-d0)
            z = min(z0,z1)
            g.box(.5*w,0.,z+.5*h-.12,w+.004*(i%2),.34+.006*(i%2),h+.24,'Festningsmur')
            g.box(.5*w,0.,z+h+.02+.002*(i%2),w+.01,.4,.04,'Gress mørk')
        ta(.5*(a+p),.5*(b+q),.5*m)
    x, d, z = på_bildet(-4.6,.4235)
    g = Frame('Festningsverk',x,d,z)
    g.tube((0.,0.,-.1),(0.,0.,2.),.028,'Karm',.014,6)
    g.lump(0.,0.,2.02,.035,.035,.035,'Messing',n=6)
    flagg(g.child(.014,0.,1.46),.74,'Flagg • Odderøya',10.)
    ta(x,d,.5)


def husene(rng):
    """Wooden houses of the old garrison on the slope, white, ochre and red."""
    for u,top,b,l,e,r,vegg,tak,turn,gavl,etg in (
            (-9.4,.4605,1.7,1.05,.95,.5,'Hvit 0','Tegl 1',10.,False,2),(-7.6,.4525,1.35,.95,.62,.46,'Panel oker','Tegl 0',-8.,False,1),
            (-6.35,.447,1.05,1.2,.66,.5,'Hvit 1','Tegl svart',24.,True,1),(-5.2,.4425,1.5,.95,.64,.46,'Panel rød','Tegl 3',6.,False,1),
            (-3.6,.4405,1.25,.95,.62,.45,'Hvit 0','Tegl 2',18.,False,1),(-2.2,.4425,.95,1.1,.62,.48,'Panel gul','Tegl 1',30.,True,1),
            (-.7,.4435,1.35,.9,.62,.44,'Hvit 2','Tegl 0',14.,False,1),(1.05,.4495,1.05,.85,.58,.42,'Panel rød','Tegl svart',20.,False,1),
            (-11.2,.4545,1.5,1.,.66,.48,'Hvit 0','Tegl 0',-4.,False,1),(-12.9,.463,1.9,1.1,1.,.52,'Hvit 1','Tegl svart',6.,False,2),(-14.6,.452,1.3,1.,.66,.48,'Panel oker','Tegl 2',20.,True,1),
            (-16.6,.4585,1.7,1.1,.98,.5,'Hvit 0','Tegl 1',-6.,False,2),(-18.6,.449,1.3,.95,.62,.46,'Panel rød','Tegl svart',12.,False,1),(-20.6,.457,1.6,1.05,.66,.48,'Hvit 2','Tegl 0',4.,False,1)):
        x, d, z = på_bildet(u,top)
        k = .92
        f = skaler(Frame('Husene på Odderøya',x,d,z-.02,turn),k)
        småhus(f,b,l,e,r,vegg,tak,rng,gavl,etg)
        ta(x,d,.62*max(b,l))
    for u,top in ((-8.5,.4635),(-4.4,.4445),(-1.4,.447),(-12.,.468),(-17.6,.4635)):
        x, d, z = på_bildet(u,top)
        lykt(x,d,.95,7.,z)


stier = kurve([(-9.6,9.),(-9.9,11.6),(-7.6,13.6),(-4.2,14.4),(-1.2,14.2),(1.4,13.2),(2.6,15.6),(1.,18.6),(-2.2,20.4),(-5.4,22.4),(-7.4,25.)],8)


def stiene():
    """Gravel paths from the quay past the houses to the old fort."""
    sti([(-9.6,9.),(-9.9,11.6),(-7.6,13.6),(-4.2,14.4),(-1.2,14.2),(1.4,13.2),(2.6,15.6),(1.,18.6),(-2.2,20.4),(-5.4,22.4),(-7.4,25.)],.42,løft=.03,steg=.35)
    sti([(-9.9,11.6),(-13.,12.6),(-16.6,12.8),(-20.4,13.6),(-24.,14.)],.4,løft=.03,steg=.35)


def skogen(rng):
    """Pines on the knolls, birches and rowans in the hollows."""
    stammer, kroner, løv = Frame('Stammer på åsen'), Frame('Pine foliage • Odderøya'), Frame('Crown clusters • Odderøya')
    antall = [0,0]
    for i in range(9000):
        x, d = rng.uniform(-27.5,8.6), rng.uniform(9.9,41.)
        if avstand(odderøya,x,d) < .8 or not ledig(x,d,.34):
            continue
        z = jord(x,d)
        u, top = bilde(x,d,z)
        if abs(u) > 24.5:
            continue
        bak = d > kam_d+1.5
        skog = .5+.62*float(bd._fractal(.21*x+2.,.24*d,71,3))
        høy = rng.uniform(.62,1.02)
        if -7.8 < u < -5.6 and top-.02*høy < .4195 or -2.3 < u < 2.2 and top-.02*høy < .4205 or u > 6.3:       # keep the lights and the ferry in view
            høy *= .42
            if rng.random() < .6:
                continue
        berg = float(knauser(x,d))
        if rng.random() > skog*(1.25 if u < 5.5 else .7) or bak and rng.random() < .4 or rng.random() < 1.1*berg or avstand(stier,x,d,False) < .34:
            continue
        lys = float(åsen(x-.4,d)-åsen(x+.4,d))*-.8
        tone = 2.4+lys+rng.uniform(-.8,.8)
        if bd._noise(np.float64(.3*x+8.),np.float64(.36*d+2.),5) > .08 and d < 27.:
            bjørk(stammer,løv,x,d,z-.02,.86*høy,max(1,min(4,round(tone+.4))),rng,'Bjørk' if rng.random() < .6 else 'Rogn')
            antall[1] += 1
        else:
            furu(stammer,kroner,x,d,z-.02,høy,max(0,min(4,round(tone-.3))),rng)
            antall[0] += 1
        ta(x,d,.17*høy+.03)
    print('Furuer og lauvtrær',antall)


def tangen(rng):
    """The left of the wide picture: two low blocks by the quay and white wooden houses in gardens. Plain, since their looks could not be checked."""
    for x,d,b,l,etg,turn,vegg in ((-14.5,-1.3,4.5,2.2,3,10.,'Eik 1'),(-20.6,-.2,4.5,2.2,3,8.,'Puss hvit')):
        f = Frame('Boligene',x,d,0.,turn)
        h = .6*etg
        f.box(0.,0.,.5*h-.1,b,l,h+.2,vegg)
        f.box(0.,0.,h+.03,b+.12,l+.12,.09,'Mørkt metall')
        golv(f,0.,0.,h+.08,b-.1,l-.1,'Gress')
        f.box(.2*b,.2,h+.2,.9,.8,.28,'Karm')
        for i,(g,n,sett) in enumerate(sider(f,b,l)):
            if not sett or i == 2:
                continue
            m = round(n/.72)
            for j in range(etg):
                for k in range(m):
                    u, z = (k-.5*(m-1))*(n-.2)/m, .6*j+.33
                    if i == 0 and k%2 == 0:
                        g.box(u,-.17,z-.27,.62,.34,.04,'Karm')
                        g.box(u,-.012,z-.02,.56,.03,.5,'Karm')
                        tavle(g,u,-.032,z-.02,.5,.44,rute(rng,True))
                        g.box(u,-.334,z-.15,.62,.02,.2,'Kroneglass')
                    else:
                        vindu(g,u,z,.3,.36,rng,'Karm',1)
        ta(x,d,.55*b)
    f = Frame('Husene på Tangen')
    for x,d,b,l,e,r,turn,vegg,tak,gavl in (
            (-25.4,1.,2.4,2.,1.4,.9,6.,'Hvit 0','Tegl 0',False),(-28.6,1.8,2.2,2.,1.4,.9,12.,'Panel oker','Tegl svart',True),
            (-12.9,3.9,2.1,1.9,1.35,.85,14.,'Hvit 0','Tegl 1',False),(-16.1,4.3,2.,1.9,1.3,.85,2.,'Panel rød','Tegl svart',True),(-19.1,4.6,2.3,1.9,1.35,.85,8.,'Hvit 2','Tegl 0',False),
            (-22.4,5.,2.1,1.9,1.35,.85,-4.,'Panel gul','Tegl 2',False),(-25.8,5.4,2.2,1.9,1.35,.85,10.,'Hvit 1','Tegl 1',False),
            (-11.9,7.9,1.9,1.7,1.2,.8,-6.,'Hvit 1','Tegl 2',True),(-14.7,8.1,2.1,1.7,1.2,.8,8.,'Hvit 0','Tegl svart',False),(-17.8,8.2,2.,1.7,1.2,.8,-3.,'Panel oker','Tegl 0',False),
            (-21.,8.4,2.1,1.7,1.2,.8,6.,'Hvit 1','Tegl 1',False),(-24.3,8.5,2.,1.7,1.2,.8,4.,'Panel rød','Tegl 3',True)):
        byhus(f,x,d,b,l,e,r,turn,vegg,tak,gavl,rng)
    for line,w in (([(-11.4,-6.),(-11.2,-1.2),(-11.8,2.2),(-15.,2.4),(-20.,2.7),(-26.,3.2),(-30.,3.6)],.7),([(-11.8,2.2),(-10.9,6.),(-12.6,9.8),(-16.4,10.6)],.55)):
        sti(line,w,løft=.014+.02*(w-.55))
    for i in range(70):
        x, d = rng.uniform(-29.,-10.9), rng.uniform(-3.4,9.6)
        if d > -4.2+.18*(-11.6-x)+.8 and ledig(x,d,.5) and avstand([(-11.4,-6.),(-11.2,-1.2),(-11.8,2.2),(-15.,2.4),(-20.,2.7),(-26.,3.2),(-30.,3.6)],x,d,False) > .8:
            lauvtre(x,d,rng.uniform(1.3,1.9),rng.uniform(.5,.7),rng,rng.choice(('Bjørk','Rogn','Lauv')),8,z=0.,tett=True)
            ta(x,d,.62)
    for i in range(9):                       # a row of limes where the garden meets the quay
        x = -12.4-1.95*i
        lauvtre(x,-5.05-.18*(x+11.6),1.55,.56,rng,'Lauv',8,z=0.,tett=True)
    for x in (-27.,-22.,-17.,-12.4):
        lykt(x,-6.6 if x < -14. else -7.4,1.2,9.,0.)
    folk('Folk på Odderøya',[(*på_land(rng.uniform(-28.,-10.),rng.uniform(-8.6,-6.6)),0.,rng.choice((1,2,2,3))) for _ in range(16)],rng,.4)


def byhus(f, x, d, b, l, e, r, turn, vegg, tak, gavl, rng, z=.1):
    """A wooden town house of two floors with corner boards and a panelled door."""
    g = f.child(x,d,z,turn)
    g.box(0.,0.,-.05,b+.04,l+.04,.3,'Grunnmur')
    for i,(q,n,sett) in enumerate(sider(g,b,l)):
        spiss = (i%2 == 0) == gavl
        q.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        for k in (-1,1):
            q.box(k*(n*.5-.03),-.01,.5*e,.07,.035,e,'Karm')
        m = 4 if n > 2.4 else 3
        for j in range(2):
            for k in range(m):
                u = (k-.5*(m-1))*(n-.2)/m
                if i == 0 and j == 0 and k == 1:
                    q.box(u,-.02,.33,.4,.04,.66,'Karm')
                    tavle(q,u,-.045,.31,.3,.58,rng.choice(('Grønn lakk','Blå lakk','Mørkerød lakk')))
                else:
                    vindu(q,u,(.27+.47*j)*e,.3,.27*e,rng,'Karm',1)
        if spiss:
            vindu(q,0.,e+.36*r,.28,.34,rng,'Karm',1)
    taktekke(g,b,l,e,r,tak,gavl,1)
    pipe(g,.14*b,.05*l,e+.6*r,.4*r+.3,'Murstein')
    ta(x,d,.62*b)


# --- The fish quay -------------------------------------------------------------------------------

brygge_ramme = 1., -27.5, 37.5               # the tip of the pier. x runs back along it to the left with a minus sign, -d is the front


def på_brygga(s, ut):
    """x and d of a point s metres in from the tip and ut metres before the middle of the houses."""
    x, d, turn = brygge_ramme
    a = radians(turn)
    return x-s*cos(a)+ut*sin(a), d-s*sin(a)-ut*cos(a)


def fiskeskilt(f, k, mat):
    """A carved fish as a sign."""
    f.lump(0.,0.,0.,.2*k,.03*k,.085*k,mat,n=10,bands=5)
    f.shape([(-.17*k,0.,0.),(-.31*k,-.012*k,.1*k),(-.27*k,0.,0.),(-.31*k,-.012*k,-.1*k)],[(0,2,1),(0,3,2)],mat)
    f.lump(.12*k,-.03*k,.02*k,.013*k,.01*k,.013*k,'Svart lakk',n=6,bands=2)


def markise_(g, w, z0, z1, ut, tone, m=8):
    for k in range(m):
        u0, u1 = (k/m-.5)*w, ((k+1)/m-.5)*w
        mat = tone if k%2 == 0 else 'Hvit lakk'
        plate(g,[(u0,-ut,z0),(u1,-ut,z0),(u1,-.05,z1),(u0,-.05,z1)],.018,mat)
        g.face([(u0,-ut,z0-.09),(u1,-ut,z0-.09),(u1,-ut,z0+.012),(u0,-ut,z0+.012)],mat)


def sjøbu(s, b, l, e, r, vegg, tak, rng, slag='bu', markise=None, vindski='Karm', ut=0.):
    """A gabled boathouse on the fish quay with loading doors under a hoist and a shop, a café or a store below."""
    x, d = på_brygga(s,ut)
    f = Frame('Fiskebrygga',x,d,0.,brygge_ramme[2])
    f.box(0.,0.,-.1,b+.04,l+.04,.34,'Grunnmur')
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        spiss = i%2 == 0
        g.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        for k in (-1,1):
            g.box(k*(n*.5-.045),-.014,.5*e+.04,.11,.045,e-.08,vindski)
        g.box(0.,-.012,.1,n-.2,.04,.1,vindski)
        if i:                                # the long side
            m = max(3,round(n/1.05))
            for k in range(m):
                vindu(g,(k-.5*(m-1))*(n-.3)/m,.36*e,.42,.62,rng,vindski,2,varm=True)
                if e > 2.2:
                    vindu(g,(k-.5*(m-1))*(n-.3)/m,.8*e,.4,.46,rng,vindski,2)
            continue
        h1 = 1.42                            # the ground floor
        g.box(0.,-.03,h1+.1,n-.12,.07,.12,vindski)
        if slag == 'bu':                     # wide boarded doors, one leaf open on the light inside
            g.box(-.2,-.02,.66,1.36,.05,1.36,vindski)
            tavle(g,.1,-.05,.62,.62,1.22,'Rute 5')
            tavle(g,-.53,-.05,.62,.6,1.22,'Bord grå')
            for z in (.24,1.02):
                g.box(-.56,-.058,z,.5,.016,.045,'Jern')
            q = g.child(.42,-.05,0.,-62.)
            q.box(.32,0.,.62,.62,.05,1.22,'Bord grå')
            q.box(.32,-.03,.95,.6,.02,.08,'Treverk')
            q.box(.32,-.03,.3,.6,.02,.08,'Treverk')
            vindu(g,-.5*n+.42,.78,.36,.62,rng,vindski,2,varm=True)
            vindu(g,.5*n-.36,.78,.34,.62,rng,vindski,2,varm=True)
        else:
            for u,w in ((-.32*n,.27*n),(.32*n,.27*n)):
                g.box(u,-.02,.74,w+.1,.05,1.02,vindski)
                for k in (-1,0,1):
                    tavle(g,u+k*w/3,-.05,.74,w/3-.03,.92,ruter[rng.choice((3,4,5,5))])
                g.box(u,-.05,.19,w+.1,.06,.1,vindski)
                tavle(g,u,-.056,1.0,w,.02,vindski)
            g.box(0.,-.02,.65,.62,.05,1.34,vindski)
            tavle(g,0.,-.05,.6,.5,1.18,rng.choice(('Grønn lakk','Mørkerød lakk','Blå lakk')))
            tavle(g,0.,-.058,.8,.34,.6,'Rute 5')
            tavle(g,0.,-.05,1.25,.5,.1,'Rute 5')
        g.light('Sjøbuene',(0. if markise else .1,-1.05,.95),13.,.2,'ffc27e')
        if markise:
            markise_(g,n-.3,1.12,1.44,.78,markise)
        else:                                # a carved fish and a lamp on an iron arm
            fiskeskilt(g.child(-.2,-.1,h1+.1),1.3,'Hvit lakk' if vegg != 'Panel hvit' else 'Blå lakk')
            g.tube((.5*n-.62,-.03,1.36),(.5*n-.62,-.3,1.4),.016,'Jern',n=5)
            drei(g.child(.5*n-.62,-.3,1.22),[(0.,.09),(.1,.1),(.17,.02)],'Jern',8)
            g.lump(.5*n-.62,-.3,1.22,.055,.055,.05,'Lyktelys',n=7,bands=4)
        z = h1+.5*(e-h1)+.14                 # loading doors between two windows
        g.box(0.,-.02,z+.02,.72,.05,.92,vindski)
        for k in (-1,1):
            tavle(g,k*.155,-.05,z,.3,.82,'Bord grønn' if vegg == 'Panel hvit' else 'Bord grå')
            for q in (-.27,.27):
                g.box(k*.19,-.056,z+q,.22,.014,.035,'Jern')
            vindu(g,k*.34*n,z+.04,.44,.6,rng,vindski,2,varm=True)
        vindu(g,0.,e+.42*r,.4,.42,rng,vindski,2,varm=True)
        g.box(0.,-.34,e+.8*r,.1,.8,.12,'Treverk')
        g.tube((0.,-.62,e+.77*r),(0.,-.62,e+.36*r),.014,'Tau',n=4)
        drei(g,[(e+.33*r,.05),(e+.36*r,.05)],'Jern',8,0.,-.62)
    taktekke(f,b,l,e,r,tak,True,2,.14,vindski)
    pipe(f,.16*b,.12*l,e+.55*r,.45*r+.36,'Murstein',1.25)
    ta(x,d,.5*hypot(b,l))
    return f


def kafé(f, rng, tone, k=1., gjester=True):
    """A round table with chairs under a parasol."""
    drei(f,[(.0,.13*k),(.035*k,.13*k)],'Jern',8)
    f.tube((0.,0.,0.),(0.,0.,.4*k),.018*k,'Jern',n=5)
    drei(f,[(.39*k,.27*k),(.42*k,.27*k)],'Hvit lakk',14)
    for i in range(3):
        a = rng.uniform(0.,6.)
        f.tube((.12*k*cos(a),.12*k*sin(a),.42*k),(.12*k*cos(a),.12*k*sin(a),.49*k),.022*k,rng.choice(('Gul lakk','Hvit lakk','Is')),n=6)
    for a in (.3,2.3,4.4):
        q = f.child(.46*k*cos(a),.46*k*sin(a),0.,degrees(a)-90.)
        q.box(0.,0.,.23*k,.24*k,.24*k,.03*k,'Treverk')
        q.box(0.,.12*k,.375*k,.24*k,.025*k,.29*k,'Treverk')
        for u in (-1,1):
            for v in (-1,1):
                q.box(u*.1*k,v*.1*k,.11*k,.022*k,.022*k,.23*k,'Jern')
        if gjester and rng.random() < .72:
            person(q,rng,.76*k,sitter=.25*k)
    if tone:
        f.tube((0.,0.,.42*k),(0.,0.,1.24*k),.016*k,'Karm',n=6)
        n = 8
        for i in range(n):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            p, q = [(.82*k*cos(t),.82*k*sin(t),1.02*k) for t in (a,b)]
            f.face([p,q,(0.,0.,1.27*k)],tone)
            f.face([(p[0],p[1],p[2]-.07*k),(q[0],q[1],q[2]-.07*k),q,p],'Hvit lakk' if tone != 'Hvit lakk' else 'Lin')


def fiskebod(f, tone, rng, w=1.7, l=1.2):
    """A stall under striped canvas with fish on ice and boiled shrimps."""
    for u in (-1,1):
        for v in (-1,1):
            f.tube((u*.46*w,v*.44*l,0.),(u*.46*w,v*.44*l,1.12),.025,'Karm',n=5)
    f.box(0.,-.18*l,.22,.9*w,.42*l,.42,'Hvit lakk')
    plate(f,[(-.46*w,-.44*l,.44),(.46*w,-.44*l,.44),(.46*w,.06*l,.6),(-.46*w,.06*l,.6)],.03,'Is')
    for i in range(16):
        u, v = (i%8-3.5)*.105*w+rng.uniform(-.01,.01), (-.32 if i < 8 else -.1)*l
        z = .44+.16*(v+.44*l)/(.5*l)+.05
        g = f.child(u,v,z,rng.uniform(70.,110.))
        mat = 'Reke' if i%8 in (2,3) else 'Sink' if i%3 else 'Oransje lakk'
        g.lump(0.,0.,0.,.13,.036,.024,mat,n=7,bands=3)
        if mat != 'Reke':
            g.shape([(-.11,0.,.004),(-.17,.035,.004),(-.17,-.035,.004)],[(0,1,2)],mat)
    m = 8
    for i in range(m):
        a, b = ((i+j)/m-.5 for j in (0,1))
        for s in (-1,1):
            p = [(a*w*1.12,s*.58*l,1.06),(b*w*1.12,s*.58*l,1.06),(b*w*1.12,0.,1.46),(a*w*1.12,0.,1.46)]
            plate(f,p if s < 0 else p[::-1],.02,tone)
        q = [(a*w*1.12,-.58*l,.95),(b*w*1.12,-.58*l,.95),(b*w*1.12,-.58*l,1.07),(a*w*1.12,-.58*l,1.07)]
        f.face(q,'Hvit lakk' if tone != 'Hvit lakk' and i%2 else tone)
    person(f.child(.1*w,.3*l,0.,rng.uniform(-20.,20.)),rng,.8,False,'Hvit lakk')


def kasser(f, rng, n=5, k=1.):
    """Fish crates in short stacks."""
    for i in range(n):
        x, d = rng.uniform(-.5,.5)*.8*k, rng.uniform(-.3,.3)*k
        x = (i-.5*(n-1))*.42*k
        g = f.child(x,d*.3,0.,rng.uniform(-8.,8.))
        for j in range(rng.randint(1,4)):
            tone = rng.choice(('Blå lakk','Hvit lakk','Grå ull','Rød lakk','Gul lakk','Hvit lakk'))
            g.box(0.,0.,(.085+.165*j)*k,.36*k,.26*k,.155*k,tone)
            golv(g,0.,0.,(.166+.165*j)*k,.3*k,.2*k,'Is' if rng.random() < .5 else 'Svart lakk')


def garnhjell(f, w, h, rng):
    """Nets hung up to dry between posts."""
    for s in (-1,0,1):
        f.tube((s*.5*w,0.,0.),(s*.5*w,0.,h),.03,'Grått tre',.024,6)
    f.tube((-.52*w,0.,h-.03),(.52*w,0.,h-.03),.02,'Grått tre',n=5)
    n, m = 14, 5
    def p(i, j):
        t = i/n
        return (w*(t-.5),-.03-.03*sin(9.*t+j),h-.05-(h-.32)*(j/m)*(1.-.16*abs(sin(6.*t))))
    for i in range(n+1):
        f.line([p(i,j) for j in range(m+1)],.0095,'Nylongarn',n=3)
    for j in range(m+1):
        f.line([p(i,j) for i in range(0,n+1,2)],.0095,'Nylongarn',n=3)
    for i in range(1,n,2):
        f.lump(*p(i,0),.035,.03,.028,'Oransje lakk',n=6,bands=3)


def teine(f, k):
    """A lobster pot: three hoops, laths and a net."""
    hoops = [[(x*k,.3*k*cos(pi*i/6),.34*k*sin(pi*i/6)+.02) for i in range(7)] for x in (-.45,0.,.45)]
    for h in hoops:
        f.line(h,.014*k,'Treverk',n=4)
    for i in range(7):
        f.tube(hoops[0][i],hoops[2][i],.012*k,'Treverk',n=4)
    f.box(0.,0.,.02,.92*k,.6*k,.02,'Grått tre')
    for a in range(1,6):
        x = (-.45+.15*a)*k
        f.line([(x,.29*k*cos(pi*i/4),.33*k*sin(pi*i/4)+.02) for i in range(5)],.005*k,'Nylongarn',n=3)


def kveil(f, r):
    """A coil of rope on the quay."""
    for j,q in enumerate((1.,.82,.92)):
        f.line([(q*r*cos(2*pi*i/14),q*r*sin(2*pi*i/14),.02+.032*j) for i in range(15)],.019,'Lin',n=5)


def pullert(x, d, k=1.):
    drei(Frame('Pullerter',x,d,.02),[(0.,.1*k),(.17*k,.07*k),(.2*k,.12*k),(.27*k,.12*k),(.28*k,.05*k)],'Jern',10)


def bånd(points, n=6):
    return kurve(points,n)


def fiskebrygga(rng):
    """The boathouses on the pier, the market before them and the houses of the town side."""
    sjøbu(2.35,3.,4.1,2.55,1.5,'Panel rød','Tegl svart',rng,'butikk','Blå lakk')
    sjøbu(5.62,3.1,4.3,2.85,1.62,'Panel oker','Tegl 0',rng,'bu',None)
    sjøbu(8.95,3.1,4.2,2.5,1.5,'Panel hvit','Tegl svart',rng,'butikk','Rød lakk')
    sjøbu(12.3,3.2,4.3,2.8,1.6,'Panel mørkerød','Tegl 1',rng,'bu',None)
    sjøbu(15.7,3.1,4.2,2.6,1.5,'Panel gul','Tegl svart',rng,'butikk','Grønn lakk')
    sjøbu(19.1,3.2,4.3,2.75,1.6,'Panel rød','Tegl 0',rng,'bu',None)
    sjøbu(22.5,3.1,4.2,2.55,1.5,'Panel hvit','Tegl 2',rng,'butikk','Blå lakk')
    f = Frame('Fiskebrygga • liv')
    turn = brygge_ramme[2]
    def her(s, ut, v=0.):
        x, d = på_brygga(s,ut)
        return f.child(x,d,0.,turn+v)
    # On the boardwalk before the houses.
    kafé(her(1.05,3.35),rng,'Marine')
    kafé(her(3.35,3.55,30.),rng,'Hvit lakk')
    garnhjell(her(.4,-1.2,90.),2.3,1.15,rng)
    kasser(her(6.55,2.62),rng,4)
    kasser(her(.32,1.4,80.),rng,3)
    for s in (.4,2.6,4.8,7.):
        pullert(*på_brygga(s,4.42))
    for s in (4.25,7.4):
        lykt(*på_brygga(s,4.1),1.75,34.,0.)
    for s,ut,h in ((5.3,3.1,.8),(5.7,3.3,.78),(2.2,2.75,.8),(6.9,3.6,.8),(4.6,2.9,.8)):
        person(her(s,ut,rng.uniform(0.,360.)),rng,h,s > 5.)
    # The market square on the left, down to the lower edge of the picture.
    kafé(f.child(-4.1,-38.9),rng,'Turkis lakk')
    kafé(f.child(-4.,-41.2,0.,40.),rng,'Hvit lakk')
    kafé(f.child(-6.2,-40.2,0.,75.),rng,'Marine')
    kafé(f.child(-6.3,-43.,0.,120.),rng,'Gul lakk')
    garnhjell(f.child(-4.35,-44.8,0.,19.),2.,1.15,rng)
    for i,(x,d,z) in enumerate(((-3.55,-43.75,0.),(-3.95,-43.55,0.),(-3.75,-43.65,.155),(-5.75,-45.4,0.))):
        teine(f.child(x,d,z,20.+14.*i),.46)
    kveil(f.child(-3.5,-46.6),.2)
    kveil(her(5.1,4.2),.18)
    for x,d in ((-4.9,-47.9),(-5.,-50.2)):
        benk(f.child(x,d,0.,78.),1.1)
    for x,d,tone in ((-5.6,-38.1,'Rose rød'),(-7.9,-41.,'Rose hvit'),(-8.1,-43.6,'Rose rød'),(-5.4,-46.5,'Rose rosa')):       # tubs of geraniums
        g = f.child(x,d)
        drei(g,[(0.,.2),(.3,.27)],'Eik 3',10)
        h = g.child(name='Quayside planting')
        h.lump(0.,0.,.36,.27,.27,.17,'Lauv 3',rng,n=9,bands=5)
        for i in range(16):
            a, v = 2.39996*i+rng.random(), rng.uniform(.1,1.4)
            h.lump(.27*cos(v)*cos(a),.27*cos(v)*sin(a),.38+.17*sin(v),.05,.05,.045,tone,n=6,bands=3)
    for x,d,tone,v in ((-8.9,-39.6,'Marine',20.),(-11.6,-41.4,'Lin',16.),(-14.3,-43.2,'Turkis lakk',18.),(-9.6,-45.6,'Lin',-8.),(-13.2,-48.,'Marine',4.),(-6.9,-46.6,'Turkis lakk',12.),(-17.4,-45.4,'Hvit lakk',14.),(-17.6,-50.6,'Gul lakk',6.)):
        fiskebod(f.child(x,d,0.,v),tone,rng)
        ta(x,d,1.2)
    for x,d in ((-3.4,-37.),(-3.35,-40.),(-3.45,-42.6),(-3.6,-45.4),(-3.7,-49.)):
        pullert(x,d)
    for x,d,w in ((-3.75,-42.4,34.),(-7.6,-41.9,36.),(-4.1,-47.6,30.),(-12.4,-45.2,36.),(-16.,-41.,30.),(-20.4,-47.4,30.),(-8.8,-51.,26.)):
        lykt(x,d,1.8,w,0.)
    kasser(f.child(-7.7,-44.7,0.,24.),rng,3)
    kasser(f.child(-3.6,-45.9,0.,86.),rng,3)
    for _ in range(46):
        x, d = rng.uniform(-22.,-5.), rng.uniform(-56.,-38.)
        if ledig(x,d,.3) and not any(hypot(x-a,d-b) < 1.05 for a,b in ((-4.1,-38.9),(-4.,-41.2),(-6.2,-40.2),(-4.35,-44.8),(-6.3,-43.))):
            person(f.child(x,d,0.,rng.uniform(0.,360.)),rng,.8)
            if rng.random() < .45:
                person(f.child(x+.36,d+.1,0.,rng.uniform(0.,360.)),rng,rng.choice((.8,.8,.52)))
            ta(x,d,.4)


def byens_side(rng):
    """White wooden houses and gardens behind the pier, on the town side of the canal. Only the wide picture shows them all."""
    f = Frame('Kanalgata')
    for x,d,b,l,e,r,turn,vegg,tak,gavl in (
            (-10.4,-21.4,2.5,2.2,1.5,.95,6.,'Hvit 0','Tegl 0',False),(-13.6,-19.6,2.4,2.2,1.55,.95,-4.,'Panel oker','Tegl svart',True),(-16.9,-18.6,2.7,2.2,1.5,1.,4.,'Hvit 1','Tegl 1',False),
            (-20.4,-17.8,2.5,2.2,1.6,1.,8.,'Hvit 2','Tegl 2',False),(-23.8,-17.,2.6,2.2,1.5,1.,6.,'Panel rød','Tegl svart',True),
            (-12.6,-25.4,2.6,2.3,1.6,1.,12.,'Hvit 1','Tegl 2',False),(-16.2,-24.2,2.4,2.2,1.6,1.,8.,'Panel gul','Tegl 0',True),(-19.6,-23.2,2.7,2.2,1.6,1.,10.,'Hvit 0','Tegl 1',False),(-23.4,-22.2,2.6,2.2,1.6,1.,8.,'Hvit 1','Tegl svart',False),
            (-16.4,-29.6,2.6,2.3,1.7,1.,16.,'Hvit 0','Tegl 1',False),(-20.2,-28.6,2.6,2.3,1.7,1.,12.,'Panel mørkerød','Tegl 0',True),(-24.,-27.6,2.7,2.3,1.7,1.,14.,'Hvit 2','Tegl 0',False)):
        byhus(f,x,d,b,l,e,r,turn,vegg,tak,gavl,rng)
    n = 0
    for _ in range(700):
        x, d = rng.uniform(-26.,-8.6), rng.uniform(-62.,-15.6)
        if ledig(x,d,.62) and (d > -33. or rng.random() < .1 and x < -14.) and avstand(brygga,x,d) > .7:
            lauvtre(x,d,rng.uniform(1.6,2.3),rng.uniform(.62,.82),rng,rng.choice(('Bjørk','Lauv','Lauv','Rogn')),8,z=0.)
            ta(x,d,.62)
            n += 1
            if n > 24:
                break
    for x,d in ((-9.3,-19.3),(-14.9,-22.),(-21.8,-20.2),(-18.,-26.6),(-10.6,-28.2)):
        lykt(x,d,1.3,20.,0.)


def gangbrua(rng):
    """The white footbridge over the mouth of the canal."""
    (a,b), (p,q) = (-7.3,-19.9), (-6.1,-12.3)
    m = hypot(p-a,q-b)
    f = Frame('Gangbrua',a,b,0.,degrees(atan2(q-b,p-a)))
    n, w, høy = 22, .92, .62
    def z(t):
        return .03+høy*4*t*(1.-t)
    for i in range(n):
        t0, t1 = i/n, (i+1)/n
        f.box((t0+.5/n)*m,0.,.5*(z(t0)+z(t1))-.02,m/n+.012,w,.07,'Dekk' if i%2 else 'Treverk')
        for s in (-1,1):
            f.tube((t0*m,s*.5*w,z(t0)-.09),(t1*m,s*.5*w,z(t1)-.09),.07,'Hvit lakk',n=6)
            f.tube((t0*m,s*.5*w,z(t0)+.42),(t1*m,s*.5*w,z(t1)+.42),.024,'Hvit lakk',n=5)
            f.tube((t0*m,s*.5*w,z(t0)+.21),(t1*m,s*.5*w,z(t1)+.21),.012,'Hvit lakk',n=4)
            f.box(t0*m+.01,s*.5*w,z(t0)+.18,.035,.03,.5,'Hvit lakk')
    for t in (.3,.7):
        for s in (-1,1):
            f.tube((t*m,s*.32*w,-1.2),(t*m,s*.32*w,z(t)-.1),.06,'Hvit lakk',n=7)
        f.box(t*m,0.,z(t)-.14,.12,.8*w,.1,'Hvit lakk')
    for t in (.24,.42,.5,.71,.88):
        menneske(f.child(t*m,rng.uniform(-.25,.25),z(t)+.02,rng.choice((90.,-90.))+rng.uniform(-20.,20.)),rng,.55)
    for t in (.1,.9):
        f.light('Gangbrua',(t*m,-.7,.55),9.,.12,'ffcb8e')
        f.lump(t*m,-.46,.62,.05,.05,.05,'Lyktelys',n=7,bands=4)


# --- Boats ---------------------------------------------------------------------------------------

def halvbredde(t, b, hekk=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42:
        return b/2*(hekk+(1-hekk)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.015,cos(((t-.42)/.58)**1.7*pi/2))


def skrog(f, l, b, h, under, side, stripe, rekke, *, hekk=.7, spring=.3, baug=.06, n=11, smal=False, dekk='Dekk'):
    """Lofted hull afloat at z = 0 with the bow at +x. The deck lies at .8 h."""
    høyder = ((.94,.09),(1.,.5),(1.02,.8)) if not smal else ((.945,.09),(1.01,.74),(1.02,.8))
    last = None
    for i in range(n+1):
        t = i/n
        w = halvbredde(t,b,hekk)
        top = h*(1+spring*((t-.42)/.58)**2*(1. if t > .42 else .45))
        spiss = baug*l*max(0.,(t-.7)/.3)**2
        half = [(0.,-.38*h),(.62*w,-.3*h),(.92*w,-.02*h),*((k*w,z*top) for k,z in høyder),(1.02*w,top),(.93*w,top),(.92*w,.8*top)]
        row = [[((t-.5)*l+spiss*max(0.,z/top),s*y,z) for y,z in half] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,row)):
                for j,m in enumerate((under,under,under,side,stripe,side,rekke,rekke)):
                    face = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(face if k == 0 else face[::-1],m)
            f.face([last[0][8],row[0][8],row[1][8],last[1][8]],dekk)
        else:
            f.face([*row[0][:7],*row[1][:7][::-1]],side)
        last = row


def ruterad(f, x0, x1, n, b, z, w, h, lys):
    """The same row of panes along both sides of a cabin of width b."""
    for s in (1,-1):
        a = f.child(turn=0. if s > 0 else 180.)
        for k in range(n):
            tavle(a,s*(x0+(x1-x0)*k/max(1,n-1)),-b/2-.006,z,w,h,lys if isinstance(lys,str) else lys[k%len(lys)])


def fender(f, x, y, z, k):
    f.lump(x,y,z,.028*k,.028*k,.055*k,'Hvit lakk',n=7,bands=4)


def snekke(f, l, side, rng, kalesje=None):
    """A Sørland double-ender: clinker-built, a small house aft of the mast and a varnished rail."""
    b, h = .33*l, .15*l
    skrog(f,l,b,h,'Rød lakk',side,'Ferniss' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.12,spring=.55,baug=.05,n=13)
    d = .8*h
    f.box(.02*l,0.,d+.05*l,.25*l,.5*b,.1*l,'Ferniss' if side != 'Ferniss' else 'Hvit lakk')
    f.box(.02*l,0.,d+.108*l,.29*l,.58*b,.016*l,'Hvit lakk')
    ruterad(f,-.05*l,.09*l,3,.5*b,d+.062*l,.05*l,.044*l,('Rute 5','Cockpitglass'))
    for u in (-.13,.13):
        tavle(f.child(-.105*l,0.,0.,-90.),u*b,-.004,d+.062*l,.2*b,.044*l,'Cockpitglass')
    f.box(-.24*l,0.,d+.02*l,.16*l,.6*b,.035*l,'Treverk')
    if kalesje:
        f.prism([(-.33*l,d),(-.1*l,d),(-.1*l,d+.15*l),(-.3*l,d+.13*l)],-.29*b,.58*b,kalesje)
    f.tube((-.436*l,0.,.8*h),(-.48*l,0.,h+.2*l),.006*l,'Hvit lakk',n=4)
    f.tube((.2*l,0.,d),(.19*l,0.,d+.42*l),.012*l,'Ferniss',.007*l,n=6)
    for s in (-1,1):
        for x in (-.18,.12):
            fender(f,x*l,s*.55*b,.55*h,l)


def motorbåt(f, l, rng, stripe='Marine'):
    """A white cabin cruiser."""
    b, h = .33*l, .17*l
    skrog(f,l,b,h,'Marine','Hvit lakk',stripe,'Hvit lakk',hekk=.88,spring=.34,baug=.09,n=12)
    d = .8*h
    f.prism([(-.12*l,d),(.3*l,d),(.17*l,d+.13*l),(-.12*l,d+.14*l)],-.33*b,.66*b,'Hvit lakk')
    f.prism([(-.1*l,d+.055*l),(.252*l,d+.055*l),(.187*l,d+.115*l),(-.1*l,d+.12*l)],-.336*b,.672*b,'Cockpitglass')
    f.box(-.02*l,0.,d+.15*l,.34*l,.7*b,.018*l,'Hvit lakk')
    f.box(-.28*l,0.,d+.03*l,.24*l,.66*b,.05*l,'Dekk')
    f.box(-.38*l,0.,d+.06*l,.06*l,.62*b,.09*l,rng.choice(('Blå lakk','Lin','Rød lakk')))
    f.tube((-.06*l,0.,d+.16*l),(-.1*l,0.,d+.33*l),.007*l,'Hvit lakk',n=5)
    rail = [((.1+.09*i)*l,-.42*b*cos(((.1+.09*i)/.58)**2*1.5),h*(1.02+.1*i)+.05*l) for i in range(5)]
    for s in (-1,1):
        f.line([(x,-s*y,z) for x,y,z in rail],.005*l,'Rustfritt',n=4)
        for x,y,z in rail[::2]:
            f.tube((x,-s*y,z-.06*l),(x,-s*y,z),.004*l,'Rustfritt',n=3)
        for x in (-.3,.0):
            fender(f,x*l,s*.53*b,.55*h,l)


def seilbåt(f, l, side, rng, trekk=None):
    """A yacht at her moorings, sail furled under a cover."""
    b, h = .27*l, .13*l
    skrog(f,l,b,h,'Rød lakk',side,'Ferniss' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.55,spring=.32,baug=.1,n=13)
    d = .8*h
    f.box(.04*l,0.,d+.035*l,.34*l,.52*b,.07*l,'Hvit lakk')
    ruterad(f,-.07*l,.15*l,4,.52*b,d+.032*l,.045*l,.026*l,'Rute 5')
    f.box(-.27*l,0.,d+.015*l,.24*l,.5*b,.03*l,'Treverk')
    f.tube((-.3*l,0.,d+.03*l),(-.3*l,0.,d+.11*l),.004*l,'Rustfritt',n=4)
    f.line([(-.3*l,.055*l*cos(2*pi*i/10),d+.11*l+.055*l*sin(2*pi*i/10)) for i in range(11)],.004*l,'Rustfritt',n=3)
    m, z = 1.24*l, d+.19*l
    f.tube((.1*l,0.,d),(.09*l,0.,m),.012*l,'Hvit lakk',.007*l,7)
    f.tube((.09*l,0.,z),(-.36*l,0.,z+.02*l),.011*l,'Hvit lakk',.008*l,6)
    f.tube((.06*l,0.,z+.026*l),(-.33*l,0.,z+.04*l),.026*l,trekk or rng.choice(('Lin','Blå lakk','Rød lakk','Turkis lakk')),.014*l,7)
    for a in ((.52*l,0.,1.32*h),(-.49*l,0.,1.05*h),(.07*l,-.5*b,h),(.07*l,.5*b,h)):
        f.tube((.09*l,0.,.98*m),a,.0032*l,'Tau',n=3)
    f.box(.09*l,0.,.66*m,.012*l,.3*l,.008*l,'Hvit lakk')
    for s in (-1,1):
        fender(f,-.12*l,s*.53*b,.55*h,l)


def under_seil(f, l, side, stripe, vind=1., n=6):
    """A yacht with full main and jib, heeled a little by the breeze."""
    skrog(f,l,.27*l,.125*l,'Rød lakk',side,stripe,'Ferniss',hekk=.6,spring=.3,baug=.1,n=13)
    f.box(.0,0.,.135*l,.36*l,.15*l,.06*l,'Hvit lakk')
    ruterad(f,-.1*l,.1*l,4,.15*l,.137*l,.04*l,.022*l,'Rute 5')
    f.box(-.3*l,0.,.112*l,.2*l,.13*l,.02*l,'Treverk')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.34*l),.011*l,'Hvit lakk',.007*l,n=6)
    f.tube((.06*l,0.,.24*l),(-.42*l,.06*l*vind,.26*l),.01*l,'Ferniss',n=6)
    for start,end,foot,head,bue_ in ((.05,-.41,.27,1.3,.11),(.49,.0,.17,1.16,.13)):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.058*l*t,vind*l*(bue_*sin(pi*u)*(1.-.5*t)*(.4+1.2*t*(1.-t)*2)+.06*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in [i/n for i in range(n+1)]] for t in (0.,.1,.24,.4,.56,.72,.88,1.)]
        for low,up in zip(rows,rows[1:]):
            for i in range(n):
                for tri in ((low[i],low[i+1],up[i+1]),(low[i],up[i+1],up[i])):
                    f.face(tri,'Seil')
                    f.face([(x,y+.004*l*vind,z) for x,y,z in reversed(tri)],'Seil')
    for a in ((.52*l,0.,.16*l),(-.49*l,0.,.13*l)):
        f.tube((.06*l,0.,1.33*l),a,.003*l,'Tau',n=3)
    for x,y in ((-.3,.03),(-.36,-.04)):
        g = f.child(x*l,y*l,.12*l)
        g.tube((0.,0.,0.),(0.,0.,.085*l),.024*l,'Rød lakk' if y > 0 else 'Marine',.03*l,n=7)
        g.lump(0.,0.,.115*l,.017*l,.017*l,.021*l,'Hud',n=7,bands=4)


def skøyte(f, l, side, rng):
    """The red fishing cutter: wheelhouse aft, derricks, nets on a drum and floats along the rail."""
    b, h = .34*l, .19*l
    skrog(f,l,b,h,'Svart lakk',side,'Hvit lakk','Hvit lakk',hekk=.62,spring=.62,baug=.07,n=18,smal=True)
    d = .8*h
    f.box(-.22*l,0.,d+.1*l,.27*l,.56*b,.2*l,'Hvit lakk')
    f.box(-.22*l,0.,d+.03*l,.275*l,.565*b,.03*l,side)
    f.box(-.22*l,0.,d+.207*l,.32*l,.68*b,.018*l,side)
    ruterad(f,-.31*l,-.13*l,4,.56*b,d+.135*l,.045*l,.06*l,('Rute 5','Rute 4'))
    g = f.child(-.085*l,0.,0.,90.)
    for x in (-.19,0.,.19):
        tavle(g,x*b,-.004,d+.135*l,.16*b,.06*l,'Rute 5')
    f.box(-.25*l,0.,d+.245*l,.13*l,.38*b,.06*l,'Hvit lakk')
    f.tube((-.33*l,0.,d+.2*l),(-.335*l,0.,d+.36*l),.024*l,'Svart lakk',n=9)
    f.box(.03*l,0.,d+.03*l,.17*l,.44*b,.06*l,'Treverk')
    for s in (-1,1):                        # the net drum
        f.child(-.385*l,s*.16*b,d+.07*l).lump(0.,0.,0.,.05*l,.008*l,.05*l,'Gul lakk',n=12)
    f.tube((-.385*l,-.15*b,d+.07*l),(-.385*l,.15*b,d+.07*l),.036*l,'Nylongarn',n=10)
    f.tube((.2*l,0.,d),(.18*l,0.,.8*l),.017*l,'Ferniss',.009*l,8)
    f.tube((.2*l,0.,d+.08*l),(-.03*l,0.,.5*l),.012*l,'Ferniss',.008*l,6)
    f.tube((-.25*l,0.,d+.27*l),(-.26*l,0.,.75*l),.012*l,'Hvit lakk',.006*l,6)
    f.box(-.26*l,0.,.62*l,.05*l,.12*l,.012*l,'Hvit lakk')
    for a in (((.18*l,0.,.79*l),(.5*l,0.,1.55*h)),((.18*l,0.,.79*l),(-.26*l,0.,.74*l)),((-.26*l,0.,.74*l),(-.49*l,0.,1.2*h)),((.185*l,0.,.7*l),(-.03*l,0.,.5*l)),
              ((.18*l,0.,.76*l),(.12*l,.47*b,h)),((.18*l,0.,.76*l),(.12*l,-.47*b,h))):
        f.tube(*a,.0035*l,'Tau',n=3)
    for k in range(9):
        f.lump(rng.uniform(.25,.37)*l,rng.uniform(-.2,.2)*b,d+.035*l,.032*l,.032*l,.032*l,('Oransje lakk','Gul lakk','Hvit lakk')[k%3],n=8,bands=4)
    for k in range(3):
        f.box((-.0+.075*k)*l,(-.2+.4*(k%2))*b,d+.075*l,.06*l,.12*b,.04*l,('Blå lakk','Hvit lakk','Grå ull')[k])
    for k in range(5):                      # posts on the rail
        t = .08+.2*k
        x, y, z = (t-.5)*l+.07*l*max(0.,(t-.7)/.3)**2, .975*halvbredde(t,b,.62), h*(1.+.62*((t-.42)/.58)**2*(1. if t > .42 else .45))
        for s in (-1,1):
            f.tube((x,s*y,z-.02),(x,s*y,z+.05*l),.005*l,'Hvit lakk',n=4)
    for s in (-1,1):
        for x in (-.28,0.,.2):
            f.lump(x*l,s*.53*b,.5*h,.03*l,.03*l,.045*l,'Oransje lakk',n=8,bands=4)
    person(f.child(.1*l,-.22*b,d,30.),rng,.74,False,'Gul lakk')
    person(f.child(-.06*l,.26*b,d,200.),rng,.74,False,'Oransje lakk')
    f.light('Skøyta',(.05*l,-.1*l,.42*l),14.,.12,'ffd09a')
    f.lump(-.26*l,0.,.765*l,.012*l,.012*l,.014*l,'Lyktelys',n=6,bands=3)


def kajakk(f, l, tone, rng):
    last = None
    for i in range(11):
        t = i/10
        w = .062*l*sin(pi*min(1.,max(.0,t)))**.7+.002*l
        z = .055*l+.045*l*(2*t-1)**4
        row = [((t-.5)*l,-w,.02*l),((t-.5)*l,-.7*w,z),((t-.5)*l,.7*w,z),((t-.5)*l,w,.02*l)]
        if last:
            for j in range(3):
                f.face([last[j],row[j],row[j+1],last[j+1]],tone)
            f.face([(last[0][0],last[0][1]*.5,-.03*l),(row[0][0],row[0][1]*.5,-.03*l),row[0],last[0]],tone)
            f.face([last[3],row[3],(row[3][0],row[3][1]*.5,-.03*l),(last[3][0],last[3][1]*.5,-.03*l)],tone)
        last = row
    f.tube((-.03*l,0.,.05*l),(-.03*l,0.,.21*l),.036*l,rng.choice(('Oransje lakk','Gul lakk','Rød lakk')),.044*l,n=8)
    f.lump(-.03*l,0.,.262*l,.03*l,.028*l,.036*l,'Hud',n=8,bands=4)
    f.lump(-.036*l,0.,.275*l,.031*l,.03*l,.032*l,rng.choice(('Hår','Lyst hår','Hvit lakk')),n=8,bands=4)
    v = rng.choice((-1,1))
    f.tube((.09*l,-.27*l,.17*l+v*.09*l),(.09*l,.27*l,.17*l-v*.09*l),.006*l,'Svart lakk',n=4)
    for s in (-1,1):
        f.lump(.09*l,s*.29*l,.17*l-s*v*.098*l,.012*l,.05*l,.022*l,'Hvit lakk',n=7,bands=3)
        f.tube((-.02*l,s*.04*l,.18*l),(.085*l,s*.1*l,.17*l-s*v*.03*l),.013*l,'Hud',n=5)


def pram(f, l, rng):
    """A tarred rowing boat with two people in it."""
    b, h = .4*l, .16*l
    skrog(f,l,b,h,'Tjære','Ferniss','Hvit lakk','Ferniss',hekk=.72,spring=.4,baug=.04,n=11,dekk='Treverk')
    for x in (-.24,.04,.27):
        f.box(x*l,0.,.86*h,.07*l,.8*b*(1. if x < .2 else .7),.02*l,'Eik 1')
    person(f.child(.03*l,0.,.5*h,90.),rng,.74,False,'Rød lakk',sitter=.2)
    person(f.child(-.25*l,0.,.5*h,-90.),rng,.7,False,'Gul lakk',sitter=.2)
    for s in (-1,1):
        f.tube((.0,s*.3*b,h+.07*l),(-.07*l,s*1.5*b,.0),.011*l,'Treverk',n=5)
        f.beam((-.06*l,s*1.34*b,.03*l),(-.085*l,s*1.72*b,-.03*l),.035*l,.012*l,'Hvit lakk')


def ærfugl(f, k, hann):
    """An eider: the drake black and white, the duck brown."""
    a, b = ('Hvit lakk','Svart lakk') if hann else ('Stamme','Stamme')
    f.lump(0.,0.,.03*k,.2*k,.1*k,.075*k,b,n=8,bands=4)
    f.lump(-.01*k,0.,.07*k,.15*k,.085*k,.055*k,a,n=8,bands=4)
    f.tube((.12*k,0.,.06*k),(.16*k,0.,.17*k),.035*k,a,n=6)
    f.lump(.18*k,0.,.19*k,.06*k,.04*k,.042*k,a,n=7,bands=4)
    f.tube((.22*k,0.,.185*k),(.29*k,0.,.165*k),.018*k,'Gul lakk' if hann else 'Grå ull',.01*k,n=5)


def rutebåt(f, l):
    """A small white passenger boat for the islands."""
    b = .24*l
    skrog(f,l,b,.12*l,'Rød lakk','Hvit lakk','Turkis lakk','Hvit lakk',hekk=.85,spring=.25,baug=.07,n=12)
    f.box(-.04*l,0.,.16*l,.62*l,.8*b,.12*l,'Hvit lakk')
    ruterad(f,-.3*l,.22*l,9,.8*b,.17*l,.04*l,.045*l,('Rute 5','Rute 3','Rute 4'))
    f.box(-.05*l,0.,.224*l,.66*l,.86*b,.012*l,'Hvit lakk')
    f.box(.1*l,0.,.265*l,.17*l,.6*b,.075*l,'Hvit lakk')
    ruterad(f,.05*l,.15*l,3,.6*b,.272*l,.045*l,.035*l,'Rute 5')
    f.box(.1*l,0.,.307*l,.21*l,.7*b,.012*l,'Turkis lakk')
    f.tube((-.16*l,0.,.22*l),(-.17*l,0.,.32*l),.03*l,'Turkis lakk',n=8)
    f.tube((.04*l,0.,.31*l),(.03*l,0.,.46*l),.006*l,'Hvit lakk',n=4)
    for i in range(7):
        x = (-.32+.045*i)*l
        for s in (-1,1):
            f.tube((x,s*.42*b,.23*l),(x,s*.42*b,.265*l),.003*l,'Hvit lakk',n=3)
    for s in (-1,1):
        f.tube((-.33*l,s*.42*b,.265*l),(0.,s*.42*b,.265*l),.0035*l,'Hvit lakk',n=3)


def danskebåten(f, l):
    """The white ferry for Denmark on her way in, without any company's marks."""
    b = .165*l
    skrog(f,l,b,.105*l,'Mørkerød lakk','Hvit lakk','Marine','Hvit lakk',hekk=.92,spring=.22,baug=.08,n=14,smal=True,dekk='Sink')
    for x,w,z,h in ((-.06,.8,.135,.06),(-.05,.74,.178,.026),(-.03,.66,.207,.026)):
        f.box(x*l,0.,z*l,w*l,.96*b,h*l,'Hvit lakk')
        ruterad(f,(x-.46*w)*l,(x+.46*w)*l,20,.96*b,z*l,.022*l,.011*l,('Rute 5','Rute 3','Rute 4','Rute 5'))
        f.box(x*l,0.,(z+.5*h+.002)*l,(w+.02)*l,1.02*b,.004*l,'Hvit lakk')
    f.box(.24*l,0.,.236*l,.1*l,1.1*b,.028*l,'Hvit lakk')
    f.box(.243*l,0.,.239*l,.102*l,1.11*b,.011*l,'Cockpitglass')
    f.prism([(-.26*l,.22*l),(-.15*l,.22*l),(-.17*l,.3*l),(-.25*l,.3*l)],-.19*b,.38*b,'Marine')
    f.tube((.2*l,0.,.25*l),(.19*l,0.,.32*l),.006*l,'Hvit lakk',.003*l,n=5)
    for x,y,z in ((.19,0.,.325),(.49,0.,.15),(-.47,0.,.12)):
        f.lump(x*l,y*b,z*l,.007*l,.007*l,.007*l,'Lyktelys',n=5,bands=2)


fart = []                                    # boats under way: x, d, heading, length and the strength of the wake


def sjøsett(f, x, d, turn, l, kraft=0., dypt=.0):
    """A place on the water for a boat of length l."""
    if kraft:
        fart.append((x,d,turn,l,kraft))
    return f.child(x,d,hav(d)+.01-dypt,turn)


def båtene(rng):
    """Everything afloat, from the guest pontoon in the foreground to the ferry off the skerries."""
    f = Frame('Båter')
    skøyte(sjøsett(f,*på_brygga(3.5,5.78),brygge_ramme[2]+180.,5.3),5.3,'Rød lakk',rng)
    snekke(sjøsett(f,-1.72,-41.6,86.,3.3),3.3,'Hvit lakk',rng,'Blå lakk')
    snekke(sjøsett(f,-1.8,-46.4,92.,3.2),3.2,'Ferniss',rng)
    snekke(sjøsett(f,-5.6,-23.3,-62.,2.7),2.7,'Blå lakk',rng)
    motorbåt(sjøsett(f,-9.9,-13.9,20.,2.6),2.6,rng)
    snekke(sjøsett(f,-13.6,-12.6,12.,2.6),2.6,'Hvit lakk',rng,'Grønn lakk')
    under_seil(sjøsett(f,3.7,-17.6,24.,3.7,.4),3.7,'Hvit lakk','Marine',1.)
    for x,d,turn,tone in ((-.4,-19.4,196.,'Rød lakk'),(1.3,-21.4,188.,'Gul lakk'),(3.4,-23.6,192.,'Turkis lakk')):
        kajakk(sjøsett(f,x,d,turn,1.75,.12),1.75,tone,rng)
    motorbåt(sjøsett(f,6.2,-11.6,154.,2.1,.9),2.1,rng,'Rød lakk')
    snekke(sjøsett(f,8.35,5.2,96.,2.3),2.3,'Ferniss',rng)
    pram(sjøsett(f,1.15,-46.3,158.,2.3,.1),2.3,rng)
    g = Frame('Ærfugl')
    for x,d,hann in ((.2,-39.3,True),(.75,-39.7,False),(-.3,-39.9,False),(5.3,-31.6,True),(5.9,-32.1,False),(9.8,-36.8,True),(10.5,-36.3,False)):
        ærfugl(g.child(x,d,sjø,rng.uniform(-40.,60.)),.95,hann)
    # The guest pontoon on the right.
    p = Frame('Gjestebrygga',3.3,-42.9,sjø,9.)
    p.box(9.,0.,.2,18.,1.,.22,'Grått tre')
    for i in range(60):
        p.box(.15+.3*i,0.,.322,.27,1.02,.03,'Treverk' if i%5 else 'Dekk')
    for i in range(7):
        for s in (-1,1):
            p.tube((.5+2.8*i,s*.56,-.4),(.5+2.8*i,s*.56,1.05),.075,'Pæl',n=8)
            p.tube((.5+2.8*i,s*.56,1.05),(.5+2.8*i,s*.56,1.16),.09,'Hvit lakk',.05,n=8)
    slag = ('seil','snekke','motor','seil','motor','snekke','seil','motor','snekke')
    for i in range(9):
        for s in (-1,1):
            k = slag[(i*2+(s > 0)*3)%9]
            l = {'seil':4.1,'snekke':3.1,'motor':3.3}[k]*rng.uniform(.93,1.05)
            a, b, _ = lokalt(p.p(1.35+1.92*i,s*(.75+.5*l),0.))
            g = sjøsett(f,a,b,9.+s*90.+rng.uniform(-3.,3.),l)
            if k == 'seil':
                seilbåt(g,l,rng.choice(('Hvit lakk','Hvit lakk','Marine','Mørkerød lakk')),rng)
            elif k == 'snekke':
                snekke(g,l,rng.choice(('Hvit lakk','Ferniss','Ferniss','Grønn lakk')),rng,rng.choice((None,'Blå lakk','Lin')))
            else:
                motorbåt(g,l,rng,rng.choice(('Marine','Rød lakk','Turkis lakk')))
    for u,v in ((.7,.1),(2.9,-.2),(4.6,.2),(8.2,0.),(12.4,.1)):
        person(p.child(u,v,.34,rng.uniform(0.,360.)),rng,.8)
    for u in (.25,5.2,10.8):
        lykt(*lokalt(p.p(u,-.4,0.))[:2],1.5,22.,sjø+.33)
    # On the right of the wide picture.
    rutebåt(sjøsett(f,13.4,-17.6,202.,5.4,.8),5.4)
    under_seil(sjøsett(f,18.4,-7.2,162.,3.1,.3),3.1,'Marine','Hvit lakk',-1.)
    under_seil(sjøsett(f,12.2,-3.,28.,2.5,.25),2.5,'Hvit lakk','Rød lakk',1.)
    motorbåt(sjøsett(f,19.6,-26.,170.,2.7,.7),2.7,rng,'Turkis lakk')
    # Down the fjord.
    for u,top,turn,l,side,stripe,v in ((8.35,.4865,28.,1.55,'Hvit lakk','Marine',1.),(7.95,.4365,160.,1.05,'Hvit lakk','Rød lakk',-1.),(10.4,.448,22.,1.2,'Hvit lakk','Turkis lakk',1.),
                                       (15.6,.4695,164.,1.6,'Hvit lakk','Marine',-1.),(-9.6,.4115,20.,.62,'Hvit lakk','Marine',1.),(-2.1,.4125,165.,.6,'Hvit lakk','Marine',-1.),(19.8,.459,24.,1.4,'Hvit lakk','Rød lakk',1.),(4.3,.4105,20.,.5,'Hvit lakk','Marine',1.)):
        x, d = på_sjøen(u,top)
        l /= lens.scale(d,hav(d))
        under_seil(sjøsett(f,x,d,turn,l,.2),l,side,stripe,v,4)
    x, d = på_sjøen(-.35,.4125)
    l = 2.55/lens.scale(d,hav(d))
    danskebåten(sjøsett(f,x,d,186.,l,.75,.004*l),l)
    g = Frame('Måker')
    for u,top,z,s in ((-5.4,.63,2.3,1.),(-3.1,.655,1.5,.9),(1.9,.7,1.9,1.),(6.6,.66,2.6,1.05),(4.9,.61,1.7,.85),(-1.,.72,3.,1.),(7.6,.55,1.7,.8),(12.4,.6,2.2,1.),(-12.5,.6,2.7,1.),(16.5,.68,2.4,1.1)):
        x, d = på_sjøen(u,top)
        måke(g.child(x,d,hav(d)+z,rng.uniform(0.,360.)),s/lens.scale(d)*.86,True,rng.uniform(-.14,.14))
    for x,d,z,v in ((*på_brygga(2.6,4.42),.44,130.),(*på_brygga(.4,4.42),.44,10.),(-3.4,-37.,.44,60.),(*på_brygga(-.35,2.3),.46,200.),(3.35,-42.4,.86,20.)):
        måke(g.child(x,d,z,v),.72,False)


# --- Skerries and lights ----------------------------------------------------------------------------

skjær = []                                   # x, d, half width, half depth


def holme(u, top, bred, dyp, høy, frø, kuller=(), grønt=.4, rute_=(64,20)):
    """A low rounded island at (u, top) in the frame, bred frame metres across and høy scene metres high."""
    x0, d0 = på_sjøen(u,top)
    a, b = .5*bred/lens.scale(d0,hav(d0)), .5*dyp
    nx, nd = rute_
    s, t = np.meshgrid(np.linspace(-1.4,1.4,nx+1),np.linspace(-1.4,1.4,nd+1),indexing='ij')
    v = np.arctan2(t,s)
    rand = 1.+.13*np.sin(2*v+frø)+.1*np.sin(3*v-1.7*frø)+.07*np.sin(5*v+2.3*frø)+.05*np.sin(8*v-frø)+.04*np.sin(13*v+3*frø)
    kropp = 1.-(s*s+t*t)/rand**2
    X, D = x0+a*s, d0+b*t
    ru = .6*bd._fractal(X*.42/max(.4,høy)+frø,D*.5/max(.4,høy),3,4)
    Z = høy*np.maximum(kropp,0.)**.52*(1.+ru)
    for p,q,r,h in kuller:
        Z = Z+h*np.exp(-((s-p)**2+(.7*(t-q))**2)/(r*r))*np.clip(3.*kropp,0.,1.)
    Z = np.where(kropp > 0.,Z,6.*høy*kropp)-.03
    grønn = np.clip(grønt+.55*bd._fractal(X*.5+frø,D*.6,9,3)+.5*np.clip(kropp-.25,0.,.6)-.7*np.exp(-np.maximum(0.,Z)/(.22*høy+.03)),0.,1.)
    teppe('Outer skerry',X,D,hav_(D)+Z,'Skjærgård',kropp > -.6,Grønt=grønn,Vått=np.exp(-(np.maximum(0.,Z)/(.07+.05*høy))**2))
    skjær.append((x0,d0,a,b))

    def på(p, q=0.):
        """x, d and z on the ground at p and q, both from -1 to 1."""
        i, j = np.abs(s[:,0]-p).argmin(), np.abs(t[0]-q).argmin()
        return float(X[i,j]), float(D[i,j]), float(hav_(D[i,j])+Z[i,j]), float(kropp[i,j])
    return på


def trær_på(på, antall, h0, h1, rng, tone=2, fri=None):
    """Pines and a few birches on an island, thicker in the middle."""
    stammer, kroner, løv = Frame('Stammer på holmene'), Frame('Pine foliage • holmene'), Frame('Crown clusters • holmene')
    n = 0
    for _ in range(antall*6):
        p, q = rng.uniform(-.92,.92), rng.uniform(-.8,.7)
        x, d, z, kropp = på(p,q)
        if kropp < .16+.2*rng.random() or fri and fri[0] < p < fri[1]:
            continue
        h = rng.uniform(h0,h1)
        if rng.random() < .8:
            furu(stammer,kroner,x,d,z-.03,h,tone,rng,5,3)
        else:
            bjørk(stammer,løv,x,d,z-.03,.85*h,2,rng,kvister=14)
        n += 1
        if n == antall:
            break


def merke(f, k, tone, mat):
    """A sea mark: a slim post on a stone foot with a small light."""
    drei(f,[(-.4*k,.3*k),(.16*k,.22*k)],'Granitt',10)
    drei(f,[(.16*k,.09*k),(1.*k,.07*k)],tone,10)
    drei(f,[(.42*k,.088*k),(.62*k,.083*k)],'Hvit lakk',10)
    drei(f,[(1.*k,.14*k),(1.03*k,.14*k)],'Svart lakk',10)
    drei(f,[(1.03*k,.06*k),(1.17*k,.06*k)],mat,8)
    drei(f,[(1.17*k,.09*k),(1.24*k,.02*k)],'Svart lakk',8)


def skjærgården(rng):
    """The archipelago: bare rounded rock near the open sea, pines and cabins on the larger islands, and the outer lights."""
    f = Frame('Hyttene')
    def hytte(på, p, q, k, vegg='Hvit 0', tak='Tegl 1', turn=0.):
        x, d, z, _ = på(p,q)
        småhus(skaler(f.child(x,d,z,turn),k),1.2,.85,.5,.4,vegg,tak,rng,piper=0)
    # Near the harbour on the right.
    a = holme(11.6,.4995,1.7,1.7,.34,2.1,((.2,0.,.4,.16),),.2,(48,20))
    x, d, z, _ = a(.1,.0)
    merke(Frame('Sjømerker',x,d,z),1.15,'Rød lakk','Rødt lys')
    a = holme(15.4,.4785,4.2,3.6,.62,.7,((-.3,0.,.4,.3),(.4,.1,.3,.2)),.55,(84,26))
    trær_på(a,34,.48,.78,rng,2,(-.62,-.2))
    hytte(a,-.45,-.35,.85,'Panel rød','Tegl svart',14.)
    hytte(a,.55,-.45,.8,'Hvit 0','Tegl 1',-12.)
    # The west side of the fjord, wooded and with houses among the trees.
    a = holme(20.6,.4585,10.5,7.,1.35,4.4,((-.5,.1,.4,.5),(.1,.2,.4,.9),(.6,.1,.4,.7)),.8,(110,30))
    trær_på(a,150,.46,.76,rng,2)
    for p,q,vegg,tak,turn in ((-.78,-.3,'Hvit 0','Tegl 1',10.),(-.6,-.48,'Panel oker','Tegl svart',-14.),(-.4,-.5,'Hvit 1','Tegl 0',6.),(-.16,-.55,'Hvit 0','Tegl 1',18.),(.06,-.54,'Panel rød','Tegl svart',-6.),(-.5,-.16,'Hvit 2','Tegl 2',8.),(-.2,-.2,'Hvit 0','Tegl 0',4.),(.3,-.5,'Hvit 0','Tegl 1',12.)):
        hytte(a,p,q,.86,vegg,tak,turn)
    a = holme(12.9,.4425,3.6,4.,.75,1.3,((.2,0.,.5,.35),),.6,(76,22))
    trær_på(a,42,.4,.66,rng,2)
    hytte(a,-.55,-.35,.8,'Hvit 0','Tegl 1',8.)
    a = holme(9.55,.4395,.8,1.3,.22,3.3,(),.05,(36,14))
    # Further out, paler and lower.
    a = holme(17.5,.4265,8.,6.,1.1,2.7,((-.4,0.,.4,.5),(.4,0.,.4,.7)),.75,(92,22))
    trær_på(a,105,.42,.68,rng,3)
    a = holme(10.9,.4215,2.9,4.,.6,.4,((.1,0.,.5,.3),),.45,(64,18))
    trær_på(a,20,.38,.6,rng,3)
    for u,top,bred,dyp,høy,frø,grønt,trær in ((-19.5,.4175,7.,6.,1.3,1.1,.7,46),(-14.4,.4135,4.4,5.,.95,3.6,.6,24),(-10.7,.4115,2.7,5.,.6,.9,.4,7),(-8.7,.4098,1.1,3.,.32,2.2,.1,0),(-4.6,.4105,1.5,3.6,.42,5.1,.25,3),
                                             (-2.9,.4088,.9,3.,.3,1.7,.05,0),(3.1,.4108,2.2,4.,.56,2.9,.4,6),(5.1,.4092,1.,3.,.34,4.2,.1,0),(8.7,.4104,1.,3.,.34,.2,.1,0),(14.6,.4118,4.6,5.,.9,3.1,.55,18),(20.2,.413,5.4,6.,1.2,5.6,.6,26)):
        a = holme(u,top,bred,dyp,høy,frø,((.25,0.,.4,.3*høy),(-.35,0.,.35,.2*høy)),grønt,(60,16))
        if trær:
            trær_på(a,round(1.5*trær),.46,.74,rng,3)
    # Grønningen, white on bare rock.
    a = holme(-6.65,.4082,1.75,3.4,.36,.5,((.0,0.,.4,.14),),.05,(52,16))
    x, d, z, _ = a(.02,0.)
    k = 1./lens.scale(d,z)
    g = skaler(Frame('Grønningen fyr',x,d,z,-10.),1.04*k)
    småhus(g,.62,.36,.3,.16,'Hvit 0','Tegl 1',rng,piper=1)
    t = g.child(.14,-.16,-.05)
    drei(t,[(0.,.115),(.56,.09)],'Hvit lakk',10)
    fyrlykt(t.child(0.,0.,.56),.2,0.)
    t.light('Fyr',(0.,-.4,.75),60.*k*k*.4,.08*k,'ffe9b8')
    # Oksøy, a tall red iron tower with a white belt.
    a = holme(6.92,.4078,1.7,3.4,.34,1.5,((.1,0.,.4,.12),),.12,(52,16))
    x, d, z, _ = a(.0,0.)
    k = 1./lens.scale(d,z)
    g = skaler(Frame('Oksøy fyr',x,d,z),k)
    for z0,z1,r0,r1,mat in ((-.1,.42,.15,.115,'Rød lakk'),(.42,.68,.115,.098,'Hvit lakk'),(.68,1.02,.098,.082,'Rød lakk')):
        drei(g,[(z0,r0),(z1,r1)],mat,12)
    fyrlykt(g.child(0.,0.,1.02),.2,0.)
    g.light('Fyr',(0.,-.4,1.2),34.*k*k*.4,.08*k,'ffe9b8')
    småhus(g.child(-.46,.0,-.04,6.),.42,.26,.2,.13,'Hvit 0','Tegl 1',rng,piper=0)
    småhus(g.child(.38,.05,-.05,-8.),.34,.24,.17,.12,'Hvit 1','Tegl 0',rng,piper=0)


# --- Water ---------------------------------------------------------------------------------------

def vannflate():
    """The colour of the harbour: deep blue, pale over the shallows, with lanes of wind, wakes and the path of the low sun."""
    tree = material('Fjord').node_tree
    g = bd._Graph(material('Fjord'))
    link = tree.links.new
    bs = g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f4a73')
    ramp.color_ramp.elements[1].color = color('25789f')
    out = ramp.outputs[0]
    def felt(label):
        return g.node('Attribute',attribute_name=label).outputs['Fac']
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    fall = g.node('Attribute',attribute_name='Fall').outputs['Vector']
    level = g.node('VectorMath',g.node('VectorMath',fall,tuple(xyz(0.,1.,0.)),g.node('NewGeometry').outputs['Normal'],operation='MULTIPLY_ADD').outputs[0],operation='NORMALIZE')
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Grunt','56b3ab'),('Vind','7fb6cf')):
        out = g.blend(felt(label),out,color(tone))
    link(out,bs.inputs['Base Color'])
    def korn(scale, low, high):
        return g.node('MapRange',g.noise(1.,2.8,scale),low,high,0.,1.).outputs[0]
    path = g.node('MixRGB',0.,felt('Kveld'),felt('Morgen'))
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.45,'dusk':.16}.get(phase,0.)),frame)
    link(g.math('MULTIPLY',path.outputs[0],korn((3.9,3.9,1.),.5,.68)),bs.inputs['Emission Strength'])
    skum = felt('Skum')
    share = g.math('MAXIMUM',g.node('MapRange',g.math('ADD',g.math('MULTIPLY',skum,1.45),korn((2.6,2.6,1.),.22,.62)),1.1,1.5,0.,1.).outputs[0],
                   g.node('MapRange',g.math('ADD',g.math('MULTIPLY',skum,1.6),korn((7.5,7.5,1.),.25,.5)),1.35,1.75,0.,1.).outputs[0])
    white = g.node('BsdfDiffuse',color('f2f9f9'))
    link(g.node('MixShader',share,bs.outputs[0],white.outputs[0]).outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def vann():
    """The harbour and the fjord as one sheet, open to the horizon."""
    vannflate()
    ds = np.concatenate([np.arange(a,b,step) for a,b,step in ((-67.,-20.,.4),(-20.,14.,.34),(14.,46.,.58),(46.,ytterst+3.,1.2))])
    n = 168
    D = np.broadcast_to(ds,(n,ds.size))
    X = lens.x+np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+2. for d in ds])
    land = np.maximum(avstand(odderøya,X,D),avstand(brygga,X,D))
    natur = np.where(D > 9.,-avstand(odderøya,X,D),9.)
    for x,d,a,b in skjær:
        r = np.hypot((X-x)/a,(D-d)/b)
        np.minimum(natur,(r-1.)*.5*(min(a,3.*b)+b),out=natur)
    rolig = np.interp(D,(-20.,30.,70.),(1.,.6,.2))
    Z = rolig*(.013*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    skum = np.zeros(X.shape)
    for x,d,turn,l,kraft in fart:
        c, s = cos(radians(turn)), sin(radians(turn))
        fram, side = (X-x)*c+(D-d)*s, np.abs((D-d)*c-(X-x)*s)
        bak = np.maximum(0.,-fram-.3*l)
        arm = np.exp(-((side-.13*l-.24*(bak+.3*l))/(.1+.03*bak))**2)*np.exp(-bak/(1.5*l))*(fram < .42*l)
        hale = np.exp(-(side/(.05+.1*l+.1*bak))**2)*np.exp(-bak/(2.4*l))*(fram < -.36*l)
        skum = np.maximum(skum,kraft*np.maximum(.8*arm,hale))
    lapp = bd._fractal(1.1*X,1.1*D,44,4)
    skum = np.maximum(skum,.72*np.exp(-((np.abs(natur-.05)+.14*lapp)/.17)**2))
    Z = Z+.02*skum
    baner = bd._fractal(.1*X+.02*D,.3*D-.1*X,49,4)
    ute = np.clip((D-6.)/50.,0.,1.)
    vist = X*np.array([lens.scale(d,hav(d)) for d in ds])
    vind = np.clip(.05+.66*myk(.5+2.6*baner)*(.5+.5*ute)+.1*ute+.34*np.clip((D-34.)/70.,0.,1.)**1.6,0.,.82)
    lysvei = {label: np.exp(-((vist-at)/(.62+.013*np.maximum(0.,ytterst-D)))**2)*np.interp(D,(-44.,-20.,4.,34.),(0.,.18,.6,1.)) for label,at in (('Kveld',sunset),('Morgen',sunrise))}
    nivå = hav_(D)
    ob, used = teppe('Havna',X,D,nivå+Z,'Fjord',land < .8,Skum=np.clip(skum,0.,1.3),Grunt=np.clip(.85*np.exp(-np.maximum(0.,natur)/1.7),0.,1.),Vind=vind,**lysvei)
    fall = np.array([(hav(d+.2)-hav(d-.2))/.4 for d in ds])
    fall = np.broadcast_to((fall/np.hypot(1.,fall))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Fall','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def bak_himmelranden():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 150.
    z = lens.at(0.,himmelrand+.0008,d)[1]
    g = bd._Graph(surface('Skagerrak','000000',1.))
    g.bs.inputs['Specular IOR Level'].default_value = 0.
    g.bs.inputs['Emission Strength'].default_value = 1.
    høyde = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    mix = g.node('MixRGB',g.node('MapRange',høyde,z-2.7,z,0.,1.).outputs[0])
    g.set(g.bs.inputs['Emission Color'],mix.outputs[0])
    toner = dict(dawn=('6a83a4','8b94ab'),day=('9dbdd4','b4c9d6'),evening=('86a0b8','9caec2'),dusk=('445a86','4a5c88'),night=('184678','1b4a7c'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),toner[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    f = Frame('Valley • Skagerrak')
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-40.,himmelrand+.0008),(40.,himmelrand+.0008),(40.,.62),(-40.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Skagerrak')


def kysten():
    """The wooded mainland closes the view on both sides and leaves the open Skagerrak in the middle."""
    bd.air(evening='a8a9c4',day='a9c4e0',dawn='b6adca')
    bd.hills('Randesund og Flekkerøy',[(-31.,1.15),(-27.,1.3),(-24.,1.),(-21.5,1.12),(-19.,.8),(-17.,.62),(-15.4,.36),(-14.2,.12),(-13.4,0.),(0.,0.),(12.6,0.),(13.4,.14),(15.,.42),(17.,.7),(19.,.66),(21.5,1.02),(24.,1.15),(27.,.95),(31.,1.3)],
             140.,himmelrand+.0006,haze=.42,skirt=0,seed=7)
    for ob in [o for o in sc.objects if o.name.startswith('Valley • Randesund')]:       # nothing of it runs on along the open horizon
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        def u(v):
            q = ob.matrix_basis @ v.co
            return lens.see(*lokalt(q))[0]
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if -13.7 < u(v) < 13.],context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
    bak_himmelranden()


# --- Everything in its place ---------------------------------------------------------------------

group('10  •  Kilden')
bakken()
kilden(Random(12))
kildenplassen(Random(13))
finish()
group('11  •  Kunstsilo')
kunstsilo(Random(14))
finish()
group('12  •  Fiskebrygga')
fiskebrygga(Random(15))
byens_side(Random(16))
gangbrua(Random(17))
finish()
group('13  •  Odderøya')
odderøya_fyr(Random(18))
festning(Random(19))
husene(Random(20))
tangen(Random(21))
stiene()
skogen(Random(22))
finish()
group('14  •  Skjærgården')
skjærgården(Random(23))
finish()
group('15  •  Østre havn')
båtene(Random(24))
vann()
finish()
group('16  •  Skagerrak')
kysten()
haze(['Skjærgård'],20.,112.,.5)
haze(['Fjord'],24.,ytterst,.3)
haze([name for name in ('Odderøya','Granitt','Festningsmur','Furustamme','Bjørkestamme','Stamme','Hvit lakk','Rød lakk','Marine','Mørkerød lakk','Svart lakk','Turkis lakk','Ferniss','Seil','Treverk','Tau','Karm','Grunnmur','Murpipe','Tjære','Sink','Cockpitglass',
      'Panel rød','Panel oker','Panel gul','Panel hvit',*hvite,*tegl,'Tegl svart',*ruter,*('Furu %d'%i for i in range(7)),*('Bjørk %d'%i for i in range(7)),*('Rogn %d'%i for i in range(7)))],16.,114.,.38)
finish()
