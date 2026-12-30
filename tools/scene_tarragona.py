"""Tarragona. The Roman amphitheatre above the Platja del Miracle, the old town on its hill behind it, seen from over the sea.

The camera hangs over the Mediterranean and looks north-west along a bearing of 322 degrees: x points to 52 degrees, d to 322. The coast runs
square across the picture. True order from left to right: the harbour (250 degrees, moved in to the left edge), the Balcó del Mediterrani at the
end of the Rambla Nova, the tower of the Pretori (309), the amphitheatre (312), the cathedral (330) and the aqueduct of Les Ferreres (336).
The apse of the cathedral points to the north-east, so we see its long south-east side with the transept, the front with the great rose at the
left end at a slant and the choir at the right. It is turned 27 degrees towards us, by estimate some 8 to 10 more than in reality, so that the rose
shows. The evening sun stands on the left.

Drawn from memory, without photographs, a map or research notes. Everything counts as unchecked, above all: the turn of the oval and how much of its
seats still stands, the storeys of the Pretori, the place of the bell tower beside the transept, the outline of the mountains, the lighthouse on the
mole, the crescent of the hotel above the gardens and the little fort on the point. The church in the arena, the castellers and the people are drawn
larger than the oval. The ground between the landmarks is pressed together.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

inclina, mira = 12.6, 2.1
aim_camera(xyz(0.,-focus*cos(radians(inclina)),mira+focus*sin(radians(inclina))),inclina,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera

lens = bd.Lens()
MAR = -2.3                              # the sea
SORRA = -1.78                           # the back of the beach and the promenade on it
VIA = -1.26                             # the bed of the railway
HORITZO = .388                          # where the plain ends in the frame


# --- Materials ---------------------------------------------------------------------------------

for name,tone,shade,scale,bump in (
        ('Grada','ecd8ae','d0b482',(2.6,2.8,3.),.014), ('Grada clara','efdcb6','d2b986',(2.6,2.8,3.),.014), ('Grada gastada','d9bd8c','b3935f',(3.2,3.2,3.2),.02), ('Davant','b68f5b','90703f',(3.,3.,4.),.016),
        ('Opus','c9a571','96744a',(4.6,4.6,5.2),.045), ('Roca','d2a86d','9b7346',(2.1,2.1,3.4),.05), ("Sorra de l'arena",'ecd8b0','d5ba88',(1.6,1.6,1.6),.01), ('Pedra tosca','d7b783','ae8a57',(3.,3.,3.4),.03),
        ('Paviment','dccdb0','c0ad8b',(2.,2.,2.),.008), ('Llosa rosada','d2ab8b','b58d6e',(2.,2.,2.),.008), ('Balast','a59887','7d705f',(7.,7.,7.),.03), ('Asfalt','85817e','6b6765',(2.,2.,2.),.008), ('Terra','bd9362','956f45',(2.6,2.6,2.6),.02),
        ('Arrebossat crema','f5e6c6','dcc79f',(1.9,2.1,2.6),.01), ('Arrebossat ocre','ebbf76','cc9553',(1.9,2.1,2.6),.01), ('Arrebossat rosa','ecb99d','cd8f70',(1.9,2.1,2.6),.01), ('Arrebossat groc','f2d791','d6b56a',(1.9,2.1,2.6),.01),
        ('Arrebossat blanc','faf4e7','e2d8c6',(1.9,2.1,2.6),.01), ('Arrebossat terra','d9946b','b76d4b',(1.9,2.1,2.6),.01), ('Arrebossat gris','dfd8ca','bfb6a5',(1.9,2.1,2.6),.01), ('Arrebossat sorra','e6d0a6','c8ab7c',(1.9,2.1,2.6),.01),
        ('Formigó blanc','f3efe5','d8d1c3',(1.8,1.8,2.2),.006), ('Formigó','cfc6b7','aba18f',(2.,2.,2.4),.01), ('Rajola','c98a64','a4694a',(2.4,2.4,2.4),.01), ('Terrat','d3a585','b58264',(2.4,2.4,2.4),.01),
        ('Escorça','866c54','584330',(4.,4.,6.),.03), ('Estípit','a38766','735c44',(4.,4.,9.),.03), ('Fusta','a9764c','7a5034',(3.,3.,5.),.01), ('Teca','c39662','976f43',(3.,3.,5.),.008), ('Palla','cda96a','98763f',(6.,6.,6.),.03)):
    surface(name,tone,.86,texture=(shade,scale,bump))
for name,tone,shade,course in (
        ('Carreu','dcb679','b98f57',.115), ('Carreu clar','e8cc97','caa76f',.115), ('Carreu fosc','c69e66','9d7746',.12), ('Muralla','d0ac75','a58052',.13), ('Megàlit','b99663','8c6b42',.27), ('Mur baix','cdb68f','a48c66',.12)):
    city_bond(surface(name,tone,.86,texture=(shade,(2.4,2.6,3.),.02)),course=course)
city_paving(material('Paviment'),.42,.3,.06)
teules = [city_pantiles('Teula '+name,tone,shade,rib=.115,course=.075) for name,tone,shade in
          (('roja','c87850','8e4c33'), ('vella','b87856','80503a'), ('clara','d79a6e','a66b47'), ('torrada','a9684a','744333'))]
city_pantiles('Teula de la catedral','c08d62','875f40',rib=.115,course=.075)
for name,tone in (
        ('Blanc','fdfaf2'), ('Vermell','d3392f'), ('Vermell fosc','a5342c'), ('Blau','2f6fb5'), ('Blau marí','20365e'), ('Cel','79b9dc'), ('Verd','2f9460'), ('Verd fosc','2c5b48'), ('Groc','f6c83e'), ('Taronja','ec7d38'), ('Turquesa','38b3ae'),
        ('Rosa','e58aa0'), ('Lila','8a4fa6'), ('Lila clar','b496cf'), ('Granat','8a2436'), ('Negre','26272c'), ('Pell','dfa27a'), ('Pell bruna','a46d4a'), ('Pell clara','eebc98'), ('Cabell','392a22'), ('Cabell clar','a9814f'),
        ('Lona','f7f0e0'), ('Lona crua','ead9b6'), ('Costura','cbb894'), ('Porta','70462f'), ('Porta verda','42624f'), ('Persiana verda','55785f'), ('Persiana bruna','8b5e40'), ('Persiana gris','b9b7a8'), ('Marc','f3ead8'), ('Marc de pedra','dcc194'),
        ('Ombra','4a3a2c'), ('Goma','2b2b30'), ('Casc blau','2a5f94'), ('Gris clar','c9cdce'), ('Gris','8d9296'), ('Vermell de tren','cf2f2a'), ('Blau de grua','3a78a8'), ('Suro','d9a24e'), ('Xarxa','3f7f86')):
    surface(name,tone,.55)
surface('Ferro','2c3034',.45,.4)
surface('Zenc','a9a9a5',.55,.2)
surface('Inox','cfd4d6',.25,.7)
surface('Bronze','6f6a4c',.5,.4,('4b5744',(5.,5.,3.),.006))
surface('Vidre fosc','26404f',.16,.35)
surface('Bombeta','ffe7b2',.32,glow=7.)
surface('Llum del tren','ffe9bd',.32,glow=3.2)


def lluminos(name, tone, rough, metal, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


lluminos('Rosassa','5d6f92',.22,.15,'ffb765',dict(dawn=.3,day=.03,evening=.22,dusk=.8,night=1.05))
lluminos('Llum de barca','fff0c8',.25,0.,'ffe09a',dict(dawn=1.6,day=.06,evening=1.3,dusk=6.,night=10.))
lluminos('Balisa vermella','d8322b',.35,0.,'ff2a1c',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
lluminos('Balisa verda','1f9a5c',.35,0.,'22ff86',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))

vidres = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6a82','2a3d52','986549',.02), ('55656f','2e3440','c78747',.05), ('41576a','252c3c','ffc065',.6),
        ('45464c','202128','ffbe73',1.6), ('52463f','292227','ef8b35',1.2), ('57534f','2a2830','ffd291',2.1))):
    vidres.append('Vidre %d'%i)
    bs = surface(vidres[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palma',('2f4d2c','3f6233','4f7539','648a42','7d9e4b','97b25a','b3c470')),
        ('Pi',('20402a','2c5131','3b6638','4e7a3e','668e48','82a355','a3b767')),
        ('Xiprer',('1f3828','28472f','345838','456b41','5b7f4b','759356','92a866')),
        ('Olivera',('4a5a40','5a6d4b','6d8058','829468','98a87a','aebb8e','c3cca3')),
        ('Plàtan',('2f4a26','3d5f2e','4f7637','658c43','7fa251','9bb763','b8cb7c')),
        ('Arbust',('2c4627','3a5a2f','4c7038','618643','7b9b50','97b163','b3c57b')),
        ('Baladre',('b03a62','c84f78','dc6d92','ea8fac','f3b3c6','f8d3dc','fcebee')),
        ('Buguenvíl·lia',('7d1f52','9c2963','b93774','cf4d88','dd6b9c','e98fb2','f2b2c8'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3322f','e85f7d','f0b040','f6f1e6')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidre(rng, calid=False):
    return vidres[rng.choice((2,3,3,4,4,5) if calid else (0,0,1,1,2,2,3,3,4,5))]


def suau(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def suaus(T):
    T = np.clip(T,0.,1.)
    return T*T*(3.-2.*T)


# --- Pieces -------------------------------------------------------------------------------------

def mon(p):
    """Camera-local metres of a world point."""
    return p.x*C-p.y*S, p.x*S+p.y*C, p.z


def panell(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def llosa(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, tapa=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    if tapa != 'oberta':
        f.face([(*p,z1) for p in loop],tapa or mat)


def rect(w, l, x=0., d=0.):
    """An outline of width w. Its front stands at depth d and it is l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def torn(f, levels, mat, n=8, fase=None, tapa=True, x=0., d=0., ample=1.):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),ample*sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if tapa else []),mat)


def dues_aigues(f, w, l, z, pendent, mat, mur, vol=.06, x=0., d=0., vora='Rajola'):
    """A tiled roof with its ridge along x over a house whose front stands at depth d."""
    h = pendent*l*.5
    low, a, b = z-pendent*vol, x-w*.5-.03, x+w*.5+.03
    f.face([(a,d-vol,low),(b,d-vol,low),(b,d+l*.5,z+h),(a,d+l*.5,z+h)],mat)
    f.face([(b,d+l+vol,low),(a,d+l+vol,low),(a,d+l*.5,z+h),(b,d+l*.5,z+h)],mat)
    f.face([(x+w*.5,d,z),(x+w*.5,d+l,z),(x+w*.5,d+l*.5,z+h)],mur)
    f.face([(x-w*.5,d+l,z),(x-w*.5,d,z),(x-w*.5,d+l*.5,z+h)],mur)
    f.face([(a,d-vol,low-.035),(b,d-vol,low-.035),(b,d-vol,low),(a,d-vol,low)],vora)
    f.tube((a,d+l*.5,z+h+.006),(b,d+l*.5,z+h+.006),.024,mat,n=5)
    return z+h


def quatre_aigues(f, w, l, z, pendent, mat, vol=.07, x=0., d=0., vora='Rajola'):
    """A hipped roof over a rectangle whose front stands at depth d."""
    a, b = w*.5+vol, l*.5+vol
    m = .8*min(a,b)
    p, q, low = max(.03,a-m), max(.03,b-m), z-pendent*vol
    h, c = pendent*min(a,b), d+l*.5
    ring = [(x-a,c-b,low),(x+a,c-b,low),(x+a,c+b,low),(x-a,c+b,low)]
    if a > b:
        r, s = (x-p,c,low+h), (x+p,c,low+h)
        sides = ([ring[0],ring[1],s,r],[ring[1],ring[2],s],[ring[2],ring[3],r,s],[ring[3],ring[0],r])
        hips = ((0,r),(1,s),(2,s),(3,r))
    else:
        r, s = (x,c-q,low+h), (x,c+q,low+h)
        sides = ([ring[0],ring[1],r],[ring[1],ring[2],s,r],[ring[2],ring[3],s],[ring[3],ring[0],r,s])
        hips = ((0,r),(1,r),(2,s),(3,s))
    for side in sides:
        f.face(side,mat)
    for i in range(4):
        a_, b_ = ring[i], ring[(i+1)%4]
        f.face([(*a_[:2],low-.035),(*b_[:2],low-.035),b_,a_],vora)
    f.tube(r,s,.022,mat,n=5)
    for i,e in hips:
        f.tube(ring[i],e,.018,mat,n=4)
    return low+h


def arc(f, x, z, w, h, mat, d=0., n=8, marc=None, vora=.05, agut=False):
    """A pane with a round or a pointed head. h is the height of the springing above the sill z."""
    def line(e):
        r = w*.5+e
        if agut:
            half = [(x-r+2*r*(1-cos(radians(60*i/n))),z+h+2*r*sin(radians(60*i/n))) for i in range(n+1)]
            top = half+[(2*x-u,v) for u,v in reversed(half[:-1])]
        else:
            top = [(x-r*cos(pi*i/n),z+h+r*sin(pi*i/n)) for i in range(n+1)]
        return [(x-r,z-(e > 0.)*.02)]+top+[(x+r,z-(e > 0.)*.02)]
    if marc:
        f.face([(u,d-.008,v) for u,v in reversed(line(vora))],marc)
    f.face([(u,d-.015,v) for u,v in reversed(line(0.))],mat)


def badia(f, w, z0, z1, r, peu, salt, gruix, mat, dins, n=8, z2=None, fons=None, dovella=None, dors=False):
    """One bay of an arcade: a wall w wide in the plane d = 0 with a round opening of radius r. It is z1 high at the left end and z2 at the right."""
    z2 = z1 if z2 is None else z2
    top = lambda u: z1+(z2-z1)*(u/w+.5)
    line = [(-r*cos(pi*i/n),salt+r*sin(pi*i/n)) for i in range(n+1)]
    def camp(a, b, za, zb, ya, yb, d=0., s=1):
        f.face([(a,d,za),(b,d,zb),(b,d,yb),(a,d,ya)][::s],mat)
    for d,s in ((0.,1),(gruix,-1)) if dors else ((0.,1),):
        camp(-w*.5,-r,z0,z0,top(-w*.5),top(-r),d,s)
        camp(r,w*.5,z0,z0,top(r),top(w*.5),d,s)
        if peu > z0+1e-6:
            camp(-r,r,z0,z0,peu,peu,d,s)
        for (a,z),(b,y) in zip(line,line[1:]):
            camp(a,b,z,y,top(a),top(b),d,s)
    for (a,z),(b,y) in zip(line,line[1:]):
        f.face([(a,gruix,z),(b,gruix,y),(b,0.,y),(a,0.,z)],dins)
    f.face([(-r,0.,peu),(-r,gruix,peu),(-r,gruix,salt),(-r,0.,salt)],dins)
    f.face([(r,gruix,peu),(r,0.,peu),(r,0.,salt),(r,gruix,salt)],dins)
    f.face([(-r,0.,peu),(r,0.,peu),(r,gruix,peu),(-r,gruix,peu)],dins)
    if fons:
        f.face([(-r,gruix-.004,peu),(r,gruix-.004,peu)]+[(a,gruix-.004,z) for a,z in reversed(line)],fons)
    if dovella:
        out = [(a*(1+.075/r),salt+(z-salt)*(1+.075/r)) for a,z in line]
        for i in range(n):
            f.face([(line[i][0],-.006,line[i][1]),(line[i+1][0],-.006,line[i+1][1]),(out[i+1][0],-.006,out[i+1][1]),(out[i][0],-.006,out[i][1])],dovella)


def mur_trencat(f, a, b, alt, rng, mat, gruix=.14, pas=.22, peu=-.12, cap=None, minim=.4):
    """What is left of a wall between two points: one solid with an uneven top."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n, t, alts, h = max(2,round(l/pas)), gruix*.5, [], alt*rng.uniform(.8,1.1)
    for _ in range(n):
        h = min(1.15*alt,max(minim*alt,h+alt*rng.choice((0.,0.,-.18,.16,-.3,.24))))
        alts.append(h+rng.uniform(-.004,.004))
    xs = [l*(i/n-.5) for i in range(n+1)]
    for i,h in enumerate(alts):
        p, q = xs[i], xs[i+1]
        g.face([(p,-t,peu),(q,-t,peu),(q,-t,h),(p,-t,h)],mat)
        g.face([(q,t,peu),(p,t,peu),(p,t,h),(q,t,h)],mat)
        g.face([(p,-t,h),(q,-t,h),(q,t,h),(p,t,h)],cap or mat)
        abans = alts[i-1] if i else peu
        low, high, e = min(abans,h), max(abans,h), 1. if h > abans else -1.
        g.face([(p,e*t,low),(p,-e*t,low),(p,-e*t,high),(p,e*t,high)],mat)
    g.face([(xs[-1],-t,peu),(xs[-1],t,peu),(xs[-1],t,alts[-1]),(xs[-1],-t,alts[-1])],mat)


def merlets(f, a, b, z, mat, h=.13, pas=.24, gruix=.12):
    """Battlements between two points."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = max(2,round(l/pas))
    for i in range(n):
        g.box(l*((i+.5)/n-.5),0.,h*.5-.02,.56*l/n,gruix,h+.04,mat)


def corona(f, x0, x1, d0, d1, z, mat, h=.15, pas=.26, gruix=.1):
    """Battlements round a flat roof, without two stones on the same corner."""
    t = gruix*.5+.005
    for d in (d0+t,d1-t):
        merlets(f,(x0+.005,d),(x1-.005,d),z,mat,h,pas,gruix)
    for x in (x0+t+.004,x1-t-.004):
        merlets(f,(x,d0+gruix+.05),(x,d1-gruix-.05),z,mat,h-.004,pas,gruix)


def barana(f, line, h=.24, pas=.11, mat='Ferro', r=.009, passama=.013):
    """An iron railing along (x, d, z) points."""
    for a,b in zip(line,line[1:]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        if l < .02:
            continue
        n = max(1,round(l/pas))
        up_ = lambda p,k: (p[0],p[1],p[2]+k)
        f.tube(up_(a,h),up_(b,h),passama,mat,n=4)
        f.tube(up_(a,.045),up_(b,.045),r,mat,n=3)
        for i in range(n):
            t = (i+.5)/n
            p = tuple(u+(v-u)*t for u,v in zip(a,b))
            f.tube(up_(p,.0),up_(p,h),r*(1.7 if i%6 == 0 else .8),mat,n=3)


# --- The oval -------------------------------------------------------------------------------------

CX, CD, GIR = -.7, -.35, radians(-7.)               # middle and turn of the amphitheatre
A0, B0, ANELL = 3.95, 2.5, 3.05                      # half axes of the arena and the width of the ring of seats
INCLI = .072                                         # the whole bowl leans a little towards the sea
A1, B1 = A0+ANELL, B0+ANELL


def oval(t, o=0.):
    """A point o metres outside the edge of the arena. A quarter turn is the middle of the hill side, three quarters the sea side."""
    u, v = (A0+o)*cos(t), (B0+o)*sin(t)
    return CX+u*cos(GIR)-v*sin(GIR), CD+u*sin(GIR)+v*cos(GIR)


def pla(x, d):
    """Height of the leaning floor."""
    return INCLI*(d-CD-B0)


def en_oval(X, D):
    """How far points lie outside the outer edge (negative inside), and their angle."""
    x, d = np.asarray(X,float)-CX, np.asarray(D,float)-CD
    u, v = (x*cos(GIR)+d*sin(GIR))/A1, (d*cos(GIR)-x*sin(GIR))/B1
    r = np.hypot(u,v)
    return (r-1.)*np.hypot(A1*u,B1*v)/np.maximum(r,1e-6), np.arctan2(v,u)


def vora(t):
    """The ground outside the ring."""
    return np.interp(np.sin(t),(-1.,-.62,-.3,-.02,.28,.5,1.),(-1.12,-1.08,-.62,.42,1.72,2.28,2.46))


def cim(t):
    """The top of the ruined outer wall on the sea side."""
    return np.interp(np.sin(t),(-1.,-.66,-.4,-.12,.12),(-.12,.02,.3,.78,1.2))


def files_dretes(t):
    """How many rows of seats still stand at an angle."""
    s, a = sin(t), degrees(t)%360.
    n = float(np.interp(s,(-1.,-.62,-.34,-.08,.16,.38,1.),(0.,.6,3.4,8.5,15.,20.,20.)))
    n += (.9*sin(5.*t+1.)+.35*sin(13.*t))*(s < .9)
    n -= 6.5*exp(-((a-58.)/8.)**2)+4.*exp(-((a-126.)/6.)**2)+2.5*exp(-((a-97.)/4.)**2)
    return max(0.,min(20.,n))


# --- The lie of the land -------------------------------------------------------------------------

def serp(X):
    """The edge of the cliff on the left is not straight."""
    return .45*np.sin(.62*X+.6)+.22*np.sin(1.43*X+2.)


def terrenys(X, D):
    X, D = np.asarray(X,float), np.asarray(D,float)
    parc = np.interp(D,(-7.2,-6.2,-3.6,-1.,2.,4.4,5.7,7.2,9.,13.,17.,21.,26.),(VIA,-1.12,-.5,.3,1.35,2.1,2.42,2.44,2.62,3.05,3.05,2.1,1.35))
    e = D-serp(X)
    penya = np.interp(e,(-7.2,-2.2,-1.35,-.75,-.4,.05,6.,16.,26.),(VIA,-1.1,-.85,.35,.9,2.22,2.24,1.62,1.4))
    dreta = np.interp(D,(-7.2,-4.6,0.,5.,9.,16.,26.),(VIA,-.95,.1,1.12,1.5,1.5,1.35))
    l, r = suaus((-8.1-X)/2.3), suaus((X-8.6)/5.)
    z = parc*(1.-l)*(1.-r)+penya*l+dreta*r
    out, t = en_oval(X,D)
    w = 1.-suaus(out/1.25)
    return z+(vora(t)-z)*w


def terreny(x, d):
    return float(terrenys(x,d))


def riba(x):
    """Depth of the waterline along the beach, a shallow bay."""
    return -14.7-.017*(x+1.5)**2+.32*np.sin(.33*x+.8)+.13*np.sin(.9*x+2.)


def sorra(off):
    """Height of the sand so many metres ashore of the waterline."""
    return MAR+np.where(off > 0.,.5*(1.-np.exp(-np.maximum(off,0.)/2.6)),.13*off)


def en_sorra(x, d):
    return float(sorra(d-float(riba(x))))


def mescla(tree, out, label, scale, low, high, span=(.34,.66), detail=3.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def material_de_terra(name, base, shade, looks):
    tree = surface(name,base,.92,texture=(shade,(1.7,1.7,1.7),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in looks:
        out = mescla(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])


def camps(ob, fields, used=None):
    for label,values in fields.items():
        v = np.clip(np.asarray(values,float).ravel(),0.,1.)
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',(v if used is None else v[used]).astype(np.float32))


def malla(name, X, D, Z, use, mat, fields=(), soft=.0):
    """A height field with only the cells of `use`. Faces steeper than soft keep their edges."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),mat,True)
    if soft:
        normal = np.empty(3*len(faces),np.float32)
        ob.data.polygons.foreach_get('normal',normal)
        ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > soft).tolist())
    camps(ob,dict(fields),used)
    return ob


# Paths through the gardens beside the amphitheatre, as (points, half width).
camins = [([(-8.6,-6.4),(-9.2,-4.6),(-8.3,-2.9),(-8.5,-.6),(-8.1,1.6),(-6.9,4.),(-5.4,5.9)],.27), ([(7.2,-6.5),(7.9,-4.4),(7.,-2.2),(7.7,.2),(7.1,2.6),(6.,4.4),(5.4,5.9)],.27), ([(7.7,.2),(9.6,1.4),(12.,2.2),(16.,2.6),(27.,3.)],.24),
          ([(-8.6,-6.4),(-6.2,-6.35),(-2.,-6.5),(3.,-6.5),(7.2,-6.5)],.2), ([(7.2,-6.5),(10.5,-5.6),(14.,-4.6),(19.,-4.2),(27.,-3.6)],.22)]


def prop(X, D, line):
    """Distance of points from a polyline."""
    best = np.full(np.shape(X),1e9)
    for (a,b),(c,e) in zip(line,line[1:]):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
    return best


PASSEIG = 5.75,7.15                                  # the Passeig de les Palmeres above the seats
FONS = 22.4                                          # where the kit takes over behind the hill


def terra():
    """The slope with the gardens, the cliff on the left and the hill of the old town. Grass, paths and rock are painted on it."""
    material_de_terra('Terreny','a9ab62','7f8a47',(('Matolls',(2.6,2.6,2.6),'5f7436','94a052'), ('Roca viva',(1.6,1.6,2.6),'a47a49','e0bd85',(.3,.66),5.), ('Esquerda',(.8,.8,8.),'d8b27c','8c653c',(.44,.66),3.),
                                                       ('Camí',(2.4,2.4,2.4),'cdb285','e7d3a8'), ('Empedrat',(2.2,2.2,2.2),'b9a685','d8c8a8')))
    xs = np.arange(-27.5,27.6,.25)
    ds = np.array([-7.2,-7.0]+list(np.arange(-6.75,5.7,.24))+[5.75,6.2,6.7,7.15]+list(np.arange(7.5,FONS,.5))+[FONS])
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z = terrenys(X,D)
    out, t = en_oval(X,D)
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    dur = suaus((rise-.95)/.5)*(X < -7.6)
    a, b, c = [bd._fractal(1.15*X+7.*k,1.15*D,20+k,3) for k in range(3)]
    U, V, W = X+.2*dur*a, D+.34*dur*b, Z+.12*dur*c
    keep = np.ones((len(xs)-1,len(ds)-1),bool)
    inside = out < -.14
    keep &= ~(inside[1:,1:]&inside[:-1,1:]&inside[1:,:-1]&inside[:-1,:-1])
    cami = np.max([1.-suaus((prop(X,D,line)-w)/.12) for line,w in camins],axis=0)*(out > .05)
    ciutat = suaus((D-7.3)/.3)*suaus((11.5-X)/.6)
    wild = bd._fractal(.8*X,.8*D,33,4)
    malla('Castle hill',U,V,W,keep,'Terreny',dict(Matolls=suaus((wild+.12)/.3)*.8,**{'Roca viva':np.maximum(dur,.75*suaus((bd._fractal(.6*X+3.,.6*D,41,3)-.24)/.16)*(D < 5.)),'Esquerda':dur*.78,
          'Camí':cami,'Empedrat':np.maximum(ciutat,suaus((X+8.2)*-1./.5)*suaus((D-serp(X)-.2)/.2))}),.8)


def arena_de_platja():
    """Fine golden sand, dark and shining where the last wave has just left it."""
    tree = surface('Sorra','f0d7a6',.9,texture=('dcbd88',(.9,.9,.9),.012)).node_tree
    g = bd._Graph(material('Sorra'))
    ripple = g.node('MapRange',g.noise(5.5,3.),.3,.7,.86,1.05).outputs[0]
    base = g.node('VectorMath',g.bs.inputs['Base Color'].links[0].from_socket,operation='SCALE')
    g.set(base.inputs['Scale'],ripple)
    wet = g.node('Attribute',attribute_name='Molla').outputs['Fac']
    g.set(g.bs.inputs['Base Color'],g.blend(wet,base.outputs[0],color('a98a60')))
    g.set(g.bs.inputs['Roughness'],g.node('MapRange',wet,0.,1.,.92,.15).outputs[0])
    xs = np.arange(-12.2,15.7,.2)
    X = np.repeat(xs[:,None],37,1)
    a, b = riba(xs)-1.5, np.full(len(xs),-8.42)
    D = a[:,None]+(b-a)[:,None]*(np.linspace(0.,1.,37)**1.1)[None,:]
    off = D-riba(X)
    Z = sorra(off)+.012*np.sin(1.3*X+.4*D)*np.cos(.9*D-.3*X)*np.clip(off,0.,1.)
    malla('Shore',X,D,Z,np.ones((X.shape[0]-1,36),bool),'Sorra',dict(Molla=(1.05+.3*np.sin(.7*X)+.18*np.sin(1.9*X+1.)-off)/.42))


# --- The Mediterranean ----------------------------------------------------------------------------

# What is under way, as (x, d, heading, length, half beam as a share of it, strength of the wake).
solcs = []
moll = [(-11.6,-9.6),(-11.9,-12.6),(-12.9,-16.6),(-14.6,-20.2),(-17.6,-23.6),(-22.,-26.2),(-30.,-29.)]            # the mole between the beach and the harbour


def material_del_mar():
    """Clear turquoise over the sand, blue farther out, with silky lanes, foam and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.2),('Specular IOR Level',.36)):
        g.bs.inputs[slot].default_value = value
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('0c7a99'), color('33b3c1')
    mark = lambda label: g.node('Attribute',attribute_name=label).outputs['Fac']
    out = g.bs.inputs['Base Color'].links[0].from_socket
    for label,tone in (('Posidònia','0f5270'),('Baix','78e2cf'),('Brisa','86cbdd')):
        out = g.blend(mark(label),out,color(tone))
    g.set(g.bs.inputs['Base Color'],out)
    band = lambda scale,low,high: g.node('MapRange',g.noise(1.,2.6,scale),low,high,0.,1.).outputs[0]
    sol = g.math('ADD',g.math('MULTIPLY',mark('Ponent'),g.daily(dict(night=0.,dawn=0.,day=0.,evening=1.2,dusk=.16))),
                       g.math('MULTIPLY',mark('Llevant'),g.daily(dict(night=0.,dawn=.8,day=0.,evening=0.,dusk=0.))))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',sol,band((1.5,4.6,1.),.52,.68)))
    g.bs.inputs['Emission Color'].default_value = color('ffc98a')
    foam = mark('Escuma')
    lace = g.math('SMOOTH_MIN',g.math('MULTIPLY',foam,band((3.4,3.4,1.),.2,.5)),g.math('MULTIPLY',foam,band((10.,10.,1.),.26,.46)),.1)
    white = g.node('BsdfDiffuse',color('f5fbfa'))
    g.nt.links.new(g.node('MixShader',lace,g.bs.outputs[0],white.outputs[0]).outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])


ones = ((.5,.035,1.,.4),(1.35,.06,.95,2.1),(2.7,.06,.55,4.4))          # distance from the waterline, height, share of foam and phase


def moll_dins(x):
    """How far the water reaches inland: under the sand of the beach, up to the quay of the harbour, under the rocks of the point."""
    return float(np.interp(x,(-11.9,-11.5,7.5,8.6),(-7.44,float(riba(-11.5))+1.,float(riba(7.5))+1.,-12.)))


def mediterrani():
    """The sheet of water, its rows parallel to the beach."""
    material_del_mar()
    near = [-.8+.1*i for i in range(46)]
    step = .125
    while near[-1] < 66.:
        near.append(near[-1]+step)
        step = min(.66,step*1.036)
    off = np.array(near)
    u = np.linspace(-1.,1.,231)[:,None]
    wide = np.array([lens.reach(-14.7-o)+4.5 for o in off])
    X = u*wide
    OFF = np.broadcast_to(off,X.shape)
    D = riba(X)-OFF
    platja = np.clip((X+11.2)/.6,0.,1.)*np.clip((8.6-X)/1.,0.,1.)
    port = suaus((-X-11.8-.35*np.maximum(0.,-15.-D))/1.5)*(D > -27.)                   # still water behind the mole
    Z = (1.-.8*port)*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = np.zeros(X.shape)
    for reach,h,share,phase in ones:
        bend = reach*(1.+.16*np.sin(.41*X+phase)+.1*np.sin(.93*X+2.3*phase)+.05*np.sin(2.3*X))
        q = OFF-bend
        roto = np.clip(.5+.8*np.sin(.36*X+1.7*phase)+.4*np.sin(.83*X+phase),0.,1.)*platja
        crest = np.where(q < 0.,np.exp(-(q/.13)**2),np.exp(-(q/.4)**2))
        Z = Z+h*crest*(.5+.5*roto)*(OFF > 0.)*platja
        foam = np.maximum(foam,share*roto*np.maximum(np.exp(-((q+.07)/.12)**2),.6*np.exp(-np.maximum(0.,q)/.45)*(q > -.07)))
    llepa = OFF+.12+.13*np.sin(1.1*X)+.08*np.sin(2.7*X+.6)
    foam = np.maximum(foam,np.exp(-(llepa/.13)**2)*platja)
    q = prop(X,D,moll)
    foam = np.maximum(foam,.8*np.exp(-((q-1.25-.1*np.sin(3.*X+2.*D))/.16)**2)*(D < -11.))
    roca = punta_fora(X,D)
    foam = np.maximum(foam,.95*np.exp(-((roca-.05-.09*np.sin(2.6*X+1.7*D))/.17)**2))
    foam = np.maximum(foam,.45*np.exp(-((roca-.6-.2*np.sin(1.3*X+.8*D))/.12)**2)*np.clip(.4+np.sin(.9*X-1.1*D),0.,1.))
    for x,d,rumb,l,w,forca in solcs:
        t = radians(rumb)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        back, q = np.maximum(0.,-s-.3*l), .47*l-s
        arms = np.exp(-((v-.03*l-.3*q)/(.07+.045*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.1*l))*(q > 0.)*(v > w*l)
        flank = w*l*(1.-np.clip((s/l-.1)/.42,0.,1.)**1.6)
        edge = np.exp(-(np.maximum(0.,v-flank)/.1)**2)*np.clip(q/.1,0.,1.)*(s > -.52*l)
        trail = np.exp(-(v/(.05+.75*w*l+.06*back))**2)*np.exp(-back/(1.9*l+1.))*(s < -.38*l)
        foam = np.maximum(foam,forca*np.maximum(np.maximum(.8*arms,.62*edge),trail))
        Z = Z+.03*forca*arms
    taca = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
    barra = np.exp(-((OFF-5.2-1.2*np.sin(.17*X)-.6*np.sin(.41*X+1.))/1.7)**2)*taca
    barra = np.maximum(barra,.8*np.exp(-((OFF-13.-2.*np.sin(.13*X+1.)-1.1*np.sin(.31*X))/2.6)**2)*(1.-taca))
    prat = np.clip(2.1*bd._fractal(.12*X+3.,.2*D+1.,47,4)+.02,0.,1.)*np.clip((OFF-4.)/4.,0.,1.)
    seda = np.clip(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X),0.,1.)*np.clip(.5+.5*np.cos(.31*D-.23*X+.8),0.,1.)
    baix = np.maximum(.92*np.exp(-np.maximum(0.,OFF)/(5.4+3.6*taca)),.66*barra)
    baix = np.maximum(baix,.6*np.exp(-np.maximum(0.,roca)/1.6))*(1.-.6*port)
    k = np.array([lens.scale(d,MAR) for d in (-14.7-off)])
    v = X*k
    fields = dict(Escuma=foam,Baix=baix,Brisa=np.clip(.36*seda**1.5,0.,.45),**{'Posidònia':.6*prat*(1.-.8*port)},
                  **{label: np.exp(-((v-at)/(.65+.05*np.maximum(0.,OFF-6.)))**2)*np.clip((OFF-1.)/6.,0.,1.) for label,at in (('Ponent',sunset),('Llevant',sunrise))})
    # From the first row on to the quay, the sand or the rocks.
    n, m = X.shape[1], 14
    dins = np.array([moll_dins(x) for x in X[:,0]])
    T = np.linspace(1.,0.,m,endpoint=False)[None,:]
    Xi = np.repeat(X[:,:1],m,1)
    Di = D[:,:1]+(dins[:,None]-D[:,:1])*T
    Zi = Z[:,:1]*(1.-T)
    X, D, Z = np.concatenate((Xi,X),1), np.concatenate((Di,D),1), np.concatenate((Zi,Z),1)
    fields = {key_: np.concatenate((np.repeat(np.asarray(f)[:,:1],m,1)*(0. if key_ in ('Escuma','Ponent','Llevant') else 1.),f),1) for key_,f in fields.items()}
    # Rows run towards the viewer here, so the cells are wound the other way round.
    X, D, Z, fields = X[::-1], D[::-1], Z[::-1], {a: f[::-1] for a,f in fields.items()}
    malla('Mediterrani',X,D,MAR+Z,np.ones((X.shape[0]-1,X.shape[1]-1),bool),'Fjord',fields)


# --- L'amfiteatre --------------------------------------------------------------------------------

PODI = .38
FOSSA = -1.13                                        # the floor of the vaults, level with the garden outside
zones = ((7,.125,.08,.2,.17),(7,.125,.08,.2,.17),(6,.125,.082,.15,0.))         # rows, depth and height of a row, walk behind it, wall behind the walk


def graderia():
    """The rings of the seats: (inner offset, outer offset, height of the step, height of the tread, what it is)."""
    out, o, h = [], 0., PODI
    for files,fons,alt,pas,salt in zones:
        for _ in range(files):
            h += alt
            out.append((o,o+fons,alt,h,'grada'))
            o += fons
        out.append((o,o+pas,0.,h,'pas'))
        o += pas
        if salt:
            h += salt
            out.append((o,o,salt,h,'mur'))
    return out


anells = graderia()
N = 132                                              # pieces round the oval


def podi_alt(t):
    """The wall round the arena has crumbled on the sea side."""
    return float(np.interp(sin(t),(-1.,-.5,-.1),(.13,.24,PODI)))


def graderies(rng):
    """Rows of pale stone on the hill side, cut by stairs. Towards the sea they fall to rubble and to the walls of the vaults below."""
    g, w = Frame('Amfiteatre • grades'), Frame('Amfiteatre • runa')
    herba = Frame('Terrace flowers • ruïna')
    ts = [tau*j/N for j in range(N+1)]
    compta = [0 if k == 'grada' else None for *_,k in anells]
    n = 0
    for i,(*_,k) in enumerate(anells):
        compta[i] = min(n,19)                        # a walk stands only with the row behind it
        n += k == 'grada'
    dretes = [int(ceil(files_dretes((a+b)*.5)-1e-6)) for a,b in zip(ts,ts[1:])]
    edges = [0.]+[b for a,b,*_ in anells if b > a]
    top = {}                                         # height of the last standing tread at each piece
    def runa(j, o):
        """Height of the rubble at corner j, offset o. It starts at the lower of the two pieces that meet there."""
        t = ts[j%N]
        x, d = oval(t,o)
        q = min(1.,max(0.,(o-top[j%N][0])/max(.05,ANELL-top[j%N][0])))
        end = max(float(vora(t))-.02,float(cim(t))-.12) if sin(t) > -.3 else FOSSA
        rough = .09*sin(5.1*o+9.*t)*sin(7.*t+2.3*o)+.045*sin(17.*t+7.*o)
        z = top[j%N][1]+(end-top[j%N][1])*q**.8+rough*sin(pi*q)
        return z if sin(t) > -.3 else end+.05*rough
    for j in range(N):
        k = min(dretes[j],dretes[j-1])
        o, h = 0., podi_alt(ts[j])
        for (a,b,alt,z,kind),c in zip(anells,compta):
            if c < k:
                o, h = b, z-(PODI-podi_alt(ts[j]))
        x, d = oval(ts[j],o)
        top[j] = o, pla(x,d)+h
    escales = 14
    for j in range(N):
        a, b = ts[j], ts[j+1]
        m = (a+b)*.5
        pw = podi_alt(m)
        cai = PODI-pw
        punts = lambda o,h: [(*p,pla(*p)+h) for p in (oval(a,o),oval(b,o))]
        # The podium.
        (u,v), (p,q) = punts(0.,-.03), punts(0.,pw)
        g.face([v,u,p,q],'Carreu clar' if j%3 else 'Carreu')
        r, s = punts(.05,pw)
        g.face([p,r,s,q],'Grada clara')
        escala = abs(((m/tau*escales+.5)%1.)-.5) < .5*escales/N*1.05
        darrer = .05
        for (o0,o1,alt,h,kind),c in zip(anells,compta):
            if c >= dretes[j]:
                break
            h0, h1 = h-alt-cai, h-cai
            o0 = max(o0,.05)
            gastada = rng.random() < (.12 if c < 14 else .3)
            mat = 'Grada gastada' if gastada else rng.choice(('Grada','Grada','Grada clara'))
            if kind == 'mur':
                # The wall behind a walk, with the dark mouths of the passages.
                boca = j%11 == 5 and sin(m) > .1
                (u,v), (p,q) = punts(o0+.005,h0-.01), punts(o0+.005,h1)
                g.face([v,u,p,q],'Ombra' if boca else 'Carreu clar')
                continue
            drop = rng.uniform(0.,.007)
            if alt:
                if escala and kind == 'grada':
                    (u,v), (p,q) = punts(o0,h0-.02), punts(o0,h0+.5*alt)
                    g.face([v,u,p,q],'Grada clara')
                    mig = (o0+o1)*.5
                    (u,v), (r,s) = punts(o0,h0+.5*alt), punts(mig,h0+.5*alt)
                    g.face([u,r,s,v],'Grada clara')
                    (u,v), (p,q) = punts(mig,h0+.5*alt), punts(mig,h1)
                    g.face([v,u,p,q],'Grada clara')
                    (u,v), (r,s) = punts(mig,h1), punts(o1+.004,h1)
                    g.face([u,r,s,v],'Grada clara')
                    for t,k in ((a,1),(b,-1)):                                 # the ends of the seats beside the stairs
                        p, q = oval(t,o0), oval(t,mig)
                        g.face([(*p,pla(*p)+h0+.4*alt),(*q,pla(*q)+h0+.4*alt),(*q,pla(*q)+h1),(*p,pla(*p)+h1)][::k],'Davant')
                    darrer = o1
                    continue
                (u,v), (p,q) = punts(o0,h0-.02), punts(o0,h1-drop)
                g.face([v,u,p,q],'Davant')
            (u,v), (r,s) = punts(o0,h1-drop), punts(o1+.004,h1-drop)
            g.face([u,r,s,v],'Paviment' if kind == 'pas' else mat)
            darrer = o1
        # What has fallen.
        mar_ = sin(m) < -.3
        passos = [o for o in edges if o > darrer+1e-6]
        if passos:
            z0 = [pla(*oval(t,darrer))+max(0.,h_) for t,h_ in ((a,0.),(b,0.))]
            base = [runa(j,darrer),runa((j+1)%N,darrer)]
            alt_ = podi_alt(m) if darrer <= .051 else next(h-cai for (_,o1,_,h,_) in anells if abs(o1-darrer) < 1e-6)
            u, v = [(*oval(t,darrer),pla(*oval(t,darrer))+alt_) for t in (a,b)]
            p, q = [(*oval(t,darrer),z) for t,z in zip((a,b),base)]
            if mar_:
                g.face([p,q,v,u],'Opus')                                   # the inner wall of the vaults, seen from the sea
            else:
                w.face([p,q,v,u] if p[2] < u[2] else [q,p,u,v],'Roca')
            prev = darrer
            for o in passos:
                quad = [(*oval(a,prev),runa(j,prev)),(*oval(a,o),runa(j,o)),(*oval(b,o),runa((j+1)%N,o)),(*oval(b,prev),runa((j+1)%N,prev))]
                w.face(quad,'Terra' if mar_ else rng.choice(('Roca','Roca','Pedra tosca','Opus','Terra')))
                if not mar_ and rng.random() < .1:
                    x, d, z = quad[0]
                    herba.lump(x,d,z+.03,.11,.11,.07,'Arbust %d'%rng.randint(1,4),rng,n=6,bands=3)
                prev = o
        # The ends of the rows where a neighbour has fallen further.
        for s_,other in ((0,dretes[j-1]),(1,dretes[(j+1)%N])):
            if other < dretes[j]:
                t = (a,b)[s_]
                for (o0,o1,alt,h,kind),c in zip(anells,compta):
                    if o1 > o0 and other <= c < dretes[j]:
                        p, q = oval(t,max(.0,o0)), oval(t,o1)
                        z = pla(*p)+h-cai
                        low = min(z-.55,FOSSA if sin(t) < -.2 else z-.55)
                        side = [(*p,low),(*q,low),(*q,z),(*p,z)]
                        g.face(side if s_ else side[::-1],'Pedra tosca')
    # Blocks that have come down.
    b_ = Frame('Amfiteatre • carreus')
    k = 0
    while k < 120:
        t, o = rng.uniform(0.,tau), rng.uniform(.3,ANELL+.5)
        j = int(t/tau*N)
        if o < top[j][0]+.12:
            continue
        x, d = oval(t,o)
        z = runa(j,min(o,ANELL-.02)) if o < ANELL else terreny(x,d)
        w = rng.uniform(.13,.27)
        b_.child(x,d,z+.25*w,rng.uniform(0.,90.)).box(0.,0.,0.,w*rng.uniform(1.,1.6),w,.8*w,rng.choice(('Carreu','Carreu clar','Pedra tosca','Opus')))
        k += 1


def arcades(rng):
    """The outer wall on the sea side: round arches between piers, the radial walls of the vaults behind them, a few bays in ruins."""
    f = Frame('Amfiteatre • arcades')
    bays = 19
    a0, a1 = radians(188.), radians(352.)
    ts = [a0+(a1-a0)*i/bays for i in range(bays+1)]
    trencat = {4: .35, 9: .62, 10: .3, 15: .5}
    for i,(a,b) in enumerate(zip(ts,ts[1:])):
        p, q = oval(a,ANELL), oval(b,ANELL)
        l = hypot(q[0]-p[0],q[1]-p[1])
        g = f.child((p[0]+q[0])*.5,(p[1]+q[1])*.5,0.,degrees(atan2(q[1]-p[1],q[0]-p[0])))
        z0 = min(float(vora(a)),float(vora(b)))-.18
        h0, h1 = [float(cim(t))+.1*sin(9.*t)+.05*sin(21.*t) for t in (a,b)]
        alt = (h0+h1)*.5-z0
        mat = rng.choice(('Carreu','Carreu','Carreu fosc','Opus'))
        r = min(.31,.5*l-.12)
        if i in trencat:
            # Only the piers are left, with the spring of the vault.
            for s in (-1,1):
                h = z0+alt*trencat[i]*(1.15 if s < 0 else .85)
                g.box(s*(l*.5-.1),.2,(z0+h)*.5,.2,.4,h-z0,mat)
                g.box(s*(l*.5-.17),.2,h+.03,.3,.36,.09,'Opus')
        elif alt > .78:
            sal = z0+alt-.2-r
            badia(g,l+.006,z0,h0,r,z0+.1,sal,.42,mat,'Opus',10,h1,None,'Carreu clar',True)
            g.face([(-l*.5,0.,h0),(l*.5,0.,h1),(l*.5,.42,h1),(-l*.5,.42,h0)],'Pedra tosca')
        else:
            prisma(g,rect(l+.006,.42),z0,(h0+h1)*.5,mat,'Pedra tosca')
    for i in (0,2,3,6,7,8,11,12,14,16,18):
        x, d = oval(a0+(a1-a0)*(i+.5)/bays,ANELL-.95)
        f.light('Voltes',(x,d,FOSSA+.5),8.,.12,'ffb066')
    # Radial walls between the outer and the inner ring.
    for t in ts[1:-1]:
        if sin(t) > -.3:
            continue
        p, q = oval(t,ANELL-.3), oval(t,.35)
        z0, z1 = float(cim(t))-.06, pla(*q)+podi_alt(t)-.04
        n = degrees(atan2(q[1]-p[1],q[0]-p[0]))
        l = hypot(q[0]-p[0],q[1]-p[1])
        g = f.child(p[0],p[1],0.,n)
        k = rng.uniform(.35,.75)
        prof = [(0.,FOSSA-.12),(l,FOSSA-.12),(l,z1),(k*l,(z0+z1)*.5-rng.uniform(.04,.3)),(.18*l,z0-rng.uniform(.0,.2)),(0.,z0)]
        for s in (-1,1):
            line = prof if s < 0 else prof[::-1]
            g.face([(u,s*.08,z) for u,z in line],'Opus')
        for (u,z),(v,y) in zip(prof[2:],prof[3:]):
            g.face([(v,-.08,y),(u,-.08,z),(u,.08,z),(v,.08,y)],'Pedra tosca')


ESGLESIA = 1.55,-.05                                 # middle of the ruined church in the arena, in metres from the middle of the oval
COLLA = -2.1,-.05                                     # the human tower


def en_arena(u, v):
    """A point of the arena in the axes of the oval."""
    x, d = CX+u*cos(GIR)-v*sin(GIR), CD+u*sin(GIR)+v*cos(GIR)
    return x, d, pla(x,d)


def arena(rng):
    """The sandy floor and on it the low walls of Santa Maria del Miracle, a church in the shape of a cross."""
    f = Frame('Open forum')
    K, M = 7, 66
    for k in range(K):
        for j in range(M):
            a, b = tau*j/M, tau*(j+1)/M
            pts = []
            for t,r in ((a,k/K),(a,(k+1)/K),(b,(k+1)/K),(b,k/K)):
                x, d = CX+(A0*cos(t)*cos(GIR)-B0*sin(t)*sin(GIR))*r, CD+(A0*cos(t)*sin(GIR)+B0*sin(t)*cos(GIR))*r
                pts.append((x,d,pla(x,d)))
            f.face(pts[1:] if k == 0 else pts,"Sorra de l'arena")
    x, d, z = en_arena(*ESGLESIA)
    g = Frame('Amfiteatre • Santa Maria del Miracle',x,d,z,degrees(GIR))
    m = 'Carreu clar'
    creu = [(-1.75,-.5),(.35,-.5),(.35,-1.12),(1.12,-1.12),(1.12,-.42),(1.72,-.42),(1.72,.42),(1.12,.42),(1.12,1.12),(.35,1.12),(.35,.5),(-1.75,.5)]
    llosa(g,-.35,0.,.02,2.7,.9,'Paviment')
    llosa(g,.735,0.,.021,.68,2.1,'Paviment')
    for (a,b),(c,e) in zip(creu,creu[1:]+creu[:1]):
        h = .52 if a > .3 else .4
        if (a,c) == (-1.75,-1.75):
            for s in (-1,1):                                            # the west door stands open
                mur_trencat(g,(a,s*.5),(a,s*.17),.48,rng,m)
            continue
        mur_trencat(g,(a,b),(c,e),h,rng,m)
    for s in (-1,1):                                                     # footings of the older basilica round it
        mur_trencat(g,(-1.55,s*.86),(.2,s*.86),.12,rng,'Pedra tosca',.1)
    for u in (-1.2,-.6,0.):
        for s in (-1,1):
            torn(g,[(-.05,.06),(.13+.08*rng.random(),.05)],'Grada clara',8,x=u,d=s*.26)
    g.box(.72,.0,.12,.34,.18,.2,'Grada clara')


# --- People ----------------------------------------------------------------------------------------

robes = ('Blanc','Blanc','Blau','Vermell','Groc','Cel','Verd','Rosa','Lila clar','Blau marí','Taronja','Turquesa','Lona')
banys = ('Vermell','Blau','Groc','Turquesa','Taronja','Rosa','Verd','Blau marí','Negre','Blanc','Lila')
pells = ('Pell','Pell','Pell clara','Pell bruna')
cabells = ('Cabell','Cabell','Cabell clar','Negre')


def cap(f, rng, x, d, z, h, pell, barret=.2):
    f.lump(x,d,z,.065*h,.07*h,.085*h,pell,n=6,bands=2)
    if rng.random() < barret:
        torn(f,[(z+.05*h,.15*h),(z+.065*h,.15*h),(z+.07*h,.075*h),(z+.13*h,.06*h)],'Palla',7,x=x,d=d)
    else:
        f.tube((x,d+.012*h,z+.02*h),(x,d+.012*h,z+.1*h),.077*h,rng.choice(cabells),.045*h,n=6)


def persona(f, rng, h=.33):
    """Someone on a stroll, in trousers, shorts or a summer dress."""
    h *= rng.uniform(.88,1.08)
    pell, roba = rng.choice(pells), rng.choice(robes)
    pas, vestit, curt = rng.uniform(.03,.11)*h, rng.random() < .3, rng.random() < .5
    baix = pell if vestit or curt else rng.choice(('Blau marí','Lona crua','Gris clar','Blanc'))
    for s in (-1,1):
        f.tube((s*.05*h,s*pas,0.),(s*.045*h,0.,.46*h),.036*h,baix,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*pas,.46*h),.028*h,pell,n=3)
    if vestit:
        f.tube((0.,0.,.27*h),(0.,0.,.56*h),.15*h,roba,.085*h,n=6)
    elif curt:
        f.tube((0.,0.,.32*h),(0.,0.,.52*h),.115*h,rng.choice(banys),.1*h,n=6)
    f.tube((0.,0.,.5*h),(0.,0.,.8*h),.09*h,roba,.118*h,n=6)
    cap(f,rng,0.,0.,.9*h,h,pell)


def assegut(f, rng, h=.34, z=.1, roba=None, bracos=0., barret=.2):
    """Someone on a seat whose top is at z, looking towards negative depth. bracos stretches the arms forward."""
    pell, roba = rng.choice(pells), roba or rng.choice(robes)
    f.tube((0.,.02*h,z),(0.,.04*h,z+.36*h),.1*h,roba,.118*h,n=6)
    for s in (-1,1):
        f.tube((s*.055*h,.0,z+.05*h),(s*.07*h,-.24*h,z+.05*h),.055*h,rng.choice((pell,'Blau marí','Lona crua')),.045*h,n=4)
        f.tube((s*.07*h,-.24*h,z+.05*h),(s*.07*h,-.24*h,max(.0,z-.2*h)),.042*h,pell,n=3)
        f.tube((s*.115*h,.03*h,z+.32*h),(s*.1*h,(-.12-bracos)*h,z+.16*h+.1*bracos*h),.028*h,pell,n=3)
    cap(f,rng,0.,.03*h,z+.46*h,h,pell,barret)


def casteller(f, rng, z, h, camisa, amunt=False, gir=0., faixa=True):
    """One of the colla: white trousers, dark sash, a shirt in the colour of the club. amunt lifts the arms."""
    g = f.child(0.,0.,z,gir)
    pell = rng.choice(pells)
    for s in (-1,1):
        g.tube((s*.07*h,0.,0.),(s*.05*h,0.,.46*h),.042*h,'Blanc',.06*h,n=4)
    g.tube((0.,0.,.44*h),(0.,0.,.56*h),.1*h,'Negre',.098*h,n=6)
    g.tube((0.,0.,.55*h),(0.,0.,.81*h),.092*h,camisa,.12*h,n=6)
    for s in (-1,1):
        a = (s*.115*h,0.,.78*h)
        b = (s*.16*h,-.1*h,1.04*h) if amunt else (s*.17*h,-.24*h,.8*h)
        g.tube(a,b,.036*h,camisa,.028*h,n=4)
    cap(g,rng,0.,0.,.9*h,h,pell,0.)


def castell(rng):
    """A tower of three by eight: the pinya at the foot in the shirts of three clubs, five storeys of three, the dosos, the acotxador and the child on top."""
    x, d, z = en_arena(*COLLA)
    f = Frame('Castell',x,d,z,18.)
    h, colles = .43, ('Lila','Vermell','Verd')
    for r,n in ((.24,5),(.4,10),(.55,15),(.7,19),(.85,23),(1.,27),(1.15,30)):
        for i in range(n):
            a = tau*(i+.5*(r*10%2))/n+rng.uniform(-.06,.06)
            q = r+rng.uniform(-.025,.025)
            g = f.child(q*cos(a),q*sin(a),0.,degrees(a)-90.)                # they look and lean inwards
            u = (a/tau*3.+.35*sin(5.*q+a))%3.
            camisa = colles[int(u)]
            k = h*rng.uniform(.93,1.04)
            pell = rng.choice(pells)
            if r > .95:
                for s in (-1,1):
                    g.tube((s*.06*k,.06*k,0.),(s*.05*k,.03*k,.46*k),.042*k,'Blanc',.06*k,n=4)
            g.tube((0.,.03*k,.44*k),(0.,-.02*k,.55*k),.1*k,'Negre',.1*k,n=5)
            g.tube((0.,-.02*k,.54*k),(0.,-.08*k,.8*k),.095*k,camisa,.12*k,n=6)
            for s in (-1,1):
                g.tube((s*.11*k,-.09*k,.77*k),(s*.07*k,-.38*k,.94*k),.036*k,camisa,.03*k,n=3)
            cap(g,rng,0.,-.1*k,.89*k,k,pell,0.)
    alt = .8*h
    for pis in range(5):
        e = .117-.006*pis
        espatlles = []
        for i in range(3):
            a = tau*i/3+.12*pis
            g = f.child(e*cos(a),e*sin(a),0.,degrees(a)-90.)
            casteller(g,rng,.02+alt*pis,h,'Lila')
            espatlles.append((1.35*e*cos(a),1.35*e*sin(a),.02+alt*pis+.79*h))
        for a,b in zip(espatlles,espatlles[1:]+espatlles[:1]):
            f.tube(a,b,.017,'Lila',n=4)
    top = .02+alt*5
    for s in (-1,1):
        casteller(f.child(s*.074,0.,0.,-90.*s),rng,top,.38,'Lila')
    casteller(f,rng,top+.3,.24,'Lila',False,20.)                           # the acotxador crouches
    g = f.child(0.,0.,top+.45,0.)
    for s in (-1,1):
        g.tube((s*.048,0.,0.),(s*.024,0.,.13),.015,'Blanc',.02,n=4)
    g.tube((0.,0.,.12),(0.,0.,.23),.032,'Lila',.04,n=6)
    g.lump(0.,0.,.27,.026,.026,.033,'Pell',n=6,bands=2)
    g.lump(0.,.004,.29,.03,.03,.024,'Vermell',n=6,bands=2)                 # the helmet
    g.tube((.036,0.,.22),(.066,0.,.39),.012,'Lila',.01,n=4)               # the raised hand
    g.tube((-.036,0.,.22),(-.066,0.,.13),.012,'Lila',.01,n=4)
    # Shawm players and drummers beside the tower.
    m = f.child(name='Castell • grallers')
    for i,(u,v,a) in enumerate(((1.62,-.72,-60.),(1.8,-.38,-70.),(1.84,.02,-80.),(1.52,-1.05,-50.),(1.74,.42,-95.))):
        g = m.child(u,v,0.,a)
        persona_ = Random(40+i)
        casteller(g,persona_,0.,.39,colles[i%3],False,180.)
        if i < 3:
            g.tube((0.,.05,.3),(0.,.2,.2),.012,'Fusta',.02,n=5)
        else:
            torn(g,[(.1,.075),(.2,.075)],'Vermell' if i == 3 else 'Blau',9,x=0.,d=.13)
            torn(g,[(.2,.07),(.206,.07)],'Lona',9,x=0.,d=.13)


def public(rng):
    """People on the seats, in the arena and on the walk above."""
    f = Frame('Amfiteatre • públic')
    grades = [(a,b,h) for a,b,_,h,k in anells if k == 'grada']
    n = 0
    while n < 230:
        t = rng.gauss(radians(100.),radians(48.))
        i = min(19,int(abs(rng.gauss(0.,9.))))
        if i+1.2 > files_dretes(t) or i+1.2 > files_dretes(t+.03) or i+1.2 > files_dretes(t-.03):
            continue
        a, b, h = grades[i]
        x, d = oval(t,(a+b)*.5)
        for k in range(rng.choice((1,2,2,3))):
            u = t+.17*k/(A0+a)
            x, d = oval(u,(a+b)*.5+.01)
            X, D = oval(u,(a+b)*.5-.2)
            g = f.child(x,d,pla(x,d)+h-(PODI-podi_alt(u)),degrees(atan2(D-d,X-x))+90.)
            assegut(g,rng,.27,.0)
            n += 1
    for u,v,w,to_ in ((-2.7,-.9,26.,(-5.,1.3)),(-1.2,.75,34.,(-2.7,4.6)),(.4,.8,36.,(.4,5.)),(1.7,.75,34.,(3.2,4.4)),(2.9,-.7,26.,(5.3,1.3))):
        x, d, z = en_arena(u,v)
        X, D, Z = en_arena(*to_)
        f.light('Grades',(x,d,z+.9),w,.35,'ffc98a',(X,D,Z+1.7))
    x, d, z = en_arena(COLLA[0]+.25,COLLA[1]-1.75)
    f.light('Castell',(x,d,z+1.),34.,.25,'ffe6c0',(x-.25,d+1.75,z+1.2))
    x, d, z = en_arena(1.5,-1.75)
    f.light('Grades',(x,d,z+.55),13.,.25,'ffd09a',(x,d+1.7,z+.1))
    g = Frame('Amfiteatre • visitants')
    for _ in range(46):
        a, r = rng.uniform(0.,tau), sqrt(rng.uniform(.05,.86))
        x, d, z = en_arena(A0*r*cos(a),B0*r*sin(a))
        u, v = A0*r*cos(a), B0*r*sin(a)
        if hypot(u-COLLA[0],v-COLLA[1]) < 1.45 or (abs(v-ESGLESIA[1]) < .6 and u > -.3 and rng.random() < .7):
            continue
        persona(g.child(x,d,z,degrees(atan2(COLLA[1]-v,COLLA[0]-u))+90.+degrees(GIR) if u < 1. else rng.uniform(0.,360.)),rng,.31)


# --- Plants ---------------------------------------------------------------------------------------

def palmera(f, h, rng, aprop=True, datil=True):
    """A stout date palm or a slim fan palm. Feathered fronds, the lowest ones hang."""
    lean, r = rng.uniform(-.05,.05)*h, (.046 if datil else .03)*h**.7
    f.tube((0.,0.,-.08),(lean*.4,0.,h*.5),r*1.2,'Estípit',r*.86,n=7 if aprop else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.86,'Estípit',r*(1.2 if datil else .95),n=7 if aprop else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeres')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,r*1.8,r*1.8,r*2.,'Palma 1',rng,n=6)
    count, steps = (21,6) if aprop else (15,4)
    for i in range(count):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(count-1.)
        length = (.62 if datil else .46)*h**.5*rng.uniform(.86,1.12)*(1.-.2*y)
        mat = 'Palma %d'%min(6,int(.9+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.44+.8*y)*t-(1.14-.55*y)*t*t)
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if aprop else .13)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if aprop and j:
                    leaf(crown,p,length*(.3-.023*j),length*.048,a+s*(1.15-.075*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbre(f, name, family, h, r, rng, count=7, flat=.65, tronc=True, tons=(2,4)):
    """A crown made of sprays around a short trunk."""
    if tronc:
        f.tube((0.,0.,-.1),(.03*h,0.,h*.62),.05*h**.7,'Escorça',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.05),'%s %d'%(family,rng.randint(*tons)),rng,n=6)
    crown.finish_crown(first)


def pi_(f, h, rng, count=6):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Escorça',.012*h**.7,n=4)
    arbre(f,'Pinus pinea','Pi',h,.47*h,rng,count,.36)


def xiprer(f, h, rng):
    f.tube((0.,0.,-.1),(0.,0.,.2*h),.03*h**.7,'Escorça',n=5)
    crown = f.child(name='Crown clusters • xiprers')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .105*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Xiprer %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first)


def mata(f, x, d, z, r, rng, family='Baladre', tons=(1,4)):
    """A round bush: green below, the flowers of the oleander on top."""
    g = f.child(name='Bougainvillea • baladres' if family == 'Baladre' else 'Clipped hedges')
    if family == 'Baladre':
        g.spray(x,d,z+.42*r,r,r,.62*r,'Arbust %d'%rng.randint(1,3),rng,n=6)
        for i in range(4):
            a = 2.39996*i+rng.random()
            g.spray(x+.5*r*cos(a),d+.5*r*sin(a),z+rng.uniform(.72,.98)*r,.42*r,.42*r,.3*r,'%s %d'%(family,rng.randint(*tons)),rng,n=5)
    else:
        g.spray(x,d,z+.5*r,r,r,.75*r,'%s %d'%(family,rng.randint(*tons)),rng,n=6)


def fanal(f, h=.95, watt=3.4, llum=True, bracos=2):
    """A lamp post with lanterns on curved arms."""
    torn(f,[(-.05,.06*h),(.05*h,.06*h),(.08*h,.034*h),(.22*h,.02*h),(.86*h,.014*h)],'Ferro',6)
    for s in ((-1,1) if bracos == 2 else (1,)):
        q = s*.16*h
        f.line([(0.,0.,.8*h),(.5*q,0.,.93*h),(q,0.,.95*h)],.011*h,'Ferro',n=4)
        f.lump(q,0.,.87*h,.05*h,.05*h,.055*h,'Bombeta',n=6)
        torn(f,[(.91*h,.065*h),(.94*h,.045*h),(.96*h,.01*h)],'Ferro',6,x=q)
    if llum:
        f.light('Fanal',(0.,-.03,.78*h),watt*h*h,.1*h,'ffc27c')


def banc(f, w=.5):
    f.box(0.,0.,.09,w,.15,.035,'Fusta')
    f.box(0.,.08,.18,w,.02,.09,'Fusta')
    for s in (-1,1):
        f.box(s*.4*w,.0,.035,.03,.13,.09,'Ferro')


def gent(f, grups, rng, h=.33):
    """Couples and small groups around (x, d, z, how many) of a frame."""
    for x,d,z,n in grups:
        a = rng.uniform(0.,tau)
        for k in range(n):
            r = (k-(n-1)*.5)*.18
            persona(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


# --- The beach ------------------------------------------------------------------------------------

DIC = -8.42                                          # the wall below the railway
PLATJA = -9.55, -1.68                                # the front edge and the height of the promenade behind the sand
lliure = []                                          # what stands on the sand: (x, d, radius)


def cap_lloc(x, d, r):
    return all(hypot(x-a,d-b) > r+s for a,b,s in lliure)


def para_sol(f, r, tela, altra='Blanc', h=.6, costats=8):
    """A sunshade in two colours on a white pole."""
    f.tube((0.,0.,-.05),(0.,0.,h+.1),.013,'Blanc',n=4)
    ring = [(r*cos(tau*i/costats),r*sin(tau*i/costats),h) for i in range(costats)]
    for i in range(costats):
        m = tela if i%2 else altra
        f.face([ring[i],ring[(i+1)%costats],(0.,0.,h+.36*r)],m)
        f.face([(*ring[i][:2],h-.05),(*ring[(i+1)%costats][:2],h-.05),ring[(i+1)%costats],ring[i]],m)


def banyista(f, rng, pose, h=.4, tovallola=True):
    """Someone in a swimsuit: lying or sitting on a towel, standing, or up to the waist in the sea."""
    if pose != 'ajagut':
        h *= rng.choice((.66,.92,1.,1.,1.06))
    pell, vestit, ella = rng.choice(pells), rng.choice(banys), rng.random() < .5
    if pose in ('ajagut','assegut') and tovallola:
        f.box(0.,0.,.012,.26,.58,.024,rng.choice(banys))
        for d in (-.19,.19):
            f.box(0.,d,.016,.272,.05,.024,rng.choice(('Blanc','Lona crua','Groc')))
    if pose == 'ajagut':
        f.lump(0.,.06,.05,.07,.12,.04,vestit if ella else pell,n=6)
        f.lump(0.,-.06,.045,.065,.06,.036,vestit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.033,-.08,.04),(s*.045,-.25,.031),.024,pell,.017,n=4)
            f.tube((s*.065,.14,.043),(s*.1,.0,.029),.014,pell,n=3)
        f.lump(0.,.215,.053,.037,.042,.04,rng.choice(cabells),n=6,bands=2)
        return
    if pose == 'assegut':
        f.tube((0.,.12*h,.05*h),(0.,.22*h,.46*h),.115*h,vestit if ella else pell,.135*h,n=6)
        f.lump(0.,.1*h,.1*h,.155*h,.15*h,.095*h,vestit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.075*h,.06*h,.1*h),(s*.095*h,-.21*h,.25*h),.062*h,pell,.052*h,n=4)
            f.tube((s*.095*h,-.21*h,.25*h),(s*.095*h,-.43*h,.05*h),.05*h,pell,.036*h,n=4)
            f.tube((s*.14*h,.2*h,.4*h),(s*.125*h,-.1*h,.25*h),.034*h,pell,n=3)
        cap(f,rng,0.,.22*h,.56*h,h,pell)
        return
    pas = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'aigua' else 0.)
    for s in (-1,1):
        if pose != 'aigua':
            f.tube((s*.05*h,s*pas,0.),(s*.045*h,0.,.46*h),.036*h,pell,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*pas,.46*h) if pose != 'aigua' else (s*.3*h,-.08*h,.62*h),.03*h,pell,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.56*h),.095*h,vestit,.09*h,n=6)
    f.tube((0.,0.,.56*h),(0.,0.,.8*h),.085*h,vestit if ella and rng.random() < .5 else pell,.115*h,n=6)
    if ella:
        f.tube((0.,0.,.68*h),(0.,0.,.75*h),.108*h,vestit,.118*h,n=6)
    cap(f,rng,0.,0.,.9*h,h,pell)


def passeig_de_mar(rng):
    """The paved walk behind the sand with its low step, lamps, palms and benches, and the wall of the railway above it."""
    d0, z = PLATJA
    f = Frame('Paviment • passeig de mar')
    x0, x1 = -12.4, 14.4
    n = 26
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        f.face([(a,d0,z),(b,d0,z),(b,DIC,z),(a,DIC,z)],'Paviment')
        f.face([(a,d0,-2.15),(b,d0,-2.15),(b,d0,z),(a,d0,z)],'Mur baix')
    f.box((x0+x1)*.5,d0+.04,z+.02,x1-x0,.13,.05,'Pedra tosca')
    f.face([(x0,DIC,z-.6),(x0,d0,z-.6),(x0,d0,z),(x0,DIC,z)],'Mur baix')
    # The wall under the line, with the passage to the gardens.
    m = Frame('Mur de la via')
    gorra = -7.55
    trams = [-27.6]+[-26.+2.*i for i in range(9)]+[gorra-.36,gorra+.36]+[-5.9+2.*i for i in range(17)]+[27.6]
    for a,b in zip(trams,trams[1:]):
        if a == gorra-.36:
            badia(m.child(gorra,DIC,0.),.72,z-.5,VIA+.14,.25,z,z+.2,.5,'Mur baix','Ombra',8,None,'Ombra','Pedra tosca')
        else:
            m.face([(a,DIC,-2.9 if b < x0+.5 or a > x1+.4 else z-.3),(b,DIC,-2.9 if b < x0+.5 or a > x1+.4 else z-.3),(b,DIC,VIA+.14),(a,DIC,VIA+.14)],'Mur baix')
        m.face([(b,DIC+.13,VIA-.1),(a,DIC+.13,VIA-.1),(a,DIC+.13,VIA+.14),(b,DIC+.13,VIA+.14)],'Mur baix')
    m.box(0.,DIC+.065,VIA+.155,55.2,.19,.035,'Pedra tosca')
    h = Frame('Bougainvillea • mur de la via')                              # it hangs over the wall here and there
    for x in (-9.9,-8.35,-5.5,-3.15,-1.1,2.05,4.75,7.05,9.75,12.1,-15.4,-18.7,-22.3,17.6,21.4):
        for i in range(rng.choice((3,4,5))):
            r = rng.uniform(.11,.18)
            h.spray(x+.19*i+rng.uniform(-.05,.05),DIC-.02,VIA+.12-.1*(i%2)-rng.uniform(0.,.1),r,.6*r,.9*r,'Buguenvíl·lia %d'%rng.randint(1,4),rng,n=5)
    g = Frame('Fanals de mar')
    for x in (-10.4,-6.2,-2.6,1.3,5.2,9.1,12.6):
        fanal(g.child(x,DIC-.18,z),.92,3.2)
    t = Frame('Passeig • troncs')
    for x,h in ((-11.4,1.75),(-9.3,1.5),(-5.05,1.65),(-3.7,1.4),(.35,1.55),(2.5,1.7),(4.2,1.4),(6.5,1.75),(7.7,1.5),(10.3,1.7),(11.6,1.45)):
        palmera(t.child(x,DIC-.42,z,rng.uniform(0.,360.)),h,rng,True,h > 1.5)
    b = Frame('Passeig • bancs')
    for x in (-10.,-8.7,-4.4,-1.6,1.9,3.4,5.8,8.4,11.):
        banc(b.child(x,DIC-.17,z))
        if rng.random() < .7:
            assegut(b.child(x+rng.uniform(-.12,.12),DIC-.19,z,name='Passeig • gent'),rng,.34,.1)
    gent(Frame('Passeig • gent'),[(x,rng.uniform(d0+.25,DIC-.45),z,rng.choice((1,2,2,3))) for x in (-11.,-9.7,-8.,-6.8,-5.6,-3.1,-2.1,-.9,.9,2.9,4.7,6.9,8.1,9.7,12.2)],rng,.35)
    c = Frame('Passeig • ciclistes')
    for x,a in ((-7.2,0.),(3.8,180.),(10.8,0.)):
        bicicleta(c.child(x,d0+.32,z,a),rng)


def bicicleta(f, rng, k=.36):
    """A cyclist seen from the side, riding towards +x."""
    for u in (-.15,.17):
        ring = [(u+.1*cos(tau*i/10),0.,.105+.1*sin(tau*i/10)) for i in range(11)]
        f.line(ring,.009,'Goma',n=3)
    tone = rng.choice(('Vermell','Blau','Verd','Groc'))
    f.line([(-.15,0.,.105),(-.02,0.,.11),(.13,0.,.26),(-.05,0.,.25),(-.15,0.,.105)],.011,tone,n=4)
    f.line([(-.02,0.,.11),(-.06,0.,.29)],.01,tone,n=4)
    f.line([(.17,0.,.105),(.13,0.,.31),(.1,0.,.33)],.01,tone,n=4)
    pell, roba = rng.choice(pells), rng.choice(robes)
    for s in (-1,1):
        f.tube((-.05,s*.02,.31),(.05,s*.03,.21),.024,'Blau marí',n=4)
        f.tube((.05,s*.03,.21),(-.01+.03*s,s*.03,.07+.03*s),.018,pell,n=4)
        f.tube((.045,s*.045,.45),(.11,s*.05,.335),.012,pell,n=3)
    f.tube((-.055,0.,.31),(.045,0.,.47),.036,roba,.044,n=6)
    cap(f,rng,.07,0.,.53,k,pell,.0)


def guingueta(f, rng, tela):
    """A beach bar: a white hut under a thatched roof with a counter, stools and tables on a deck."""
    f.box(0.,-.35,.0,2.7,1.9,.12,'Teca')
    prisma(f,rect(1.7,.62,0.,-.05),.04,.74,'Arrebossat blanc')
    panell(f,0.,-.062,.5,1.42,.28,'Vidre 5')
    f.box(0.,-.15,.35,1.5,.18,.04,'Fusta')
    for i in range(6):
        f.lump(-.6+.24*i,-.15,.42,.028,.028,.06,('Verd','Taronja','Vermell','Verd fosc','Groc')[i%5],n=5,bands=2)
    quatre_aigues(f,2.,.98,.76,.62,'Palla',.1,0.,-.24,'Palla')
    quatre_aigues(f,1.5,.6,.905,.68,'Palla',.1,0.,-.05,'Palla')
    for i in range(15):                                                  # the ragged edge of the reed
        f.box(-1.02+.146*i,-.345,.695-.012*(i%3),.13,.04,.075,'Palla')
    for u in (-1.24,0.,1.24):
        for v in (-1.2,-.5):
            f.box(u,v,.36,.04,.04,.62,'Fusta')
    f.box(0.,-.85,.68,2.66,.84,.03,'Palla')
    f.box(0.,-1.28,.67,2.7,.03,.07,tela)
    for i in range(4):
        g = f.child(-.6+.4*i,-.33,.065)
        g.box(0.,0.,.1,.03,.03,.2,'Ferro')
        torn(g,[(.19,.055),(.21,.055)],tela,7)
        if i != 2:
            assegut(g.child(0.,0.,0.,180.),rng,.34,.21)
    for u,v in ((-.85,-.95),(0.,-1.),(.85,-.95)):
        taula(f.child(u,v,.065),rng,3,tela)
    for i in range(9):
        q = i/8.
        f.lump(-1.24+2.48*q,-1.3,.64-.1*sin(pi*q),.02,.02,.025,'Bombeta',n=5,bands=2)
    f.light('Guingueta',(-.6,-.7,.56),5.,.12,'ffc27a')
    f.light('Guingueta',(.65,-.7,.56),5.,.12,'ffc27a')


def taula(f, rng, cadires=3, to=None):
    """A round table. About half of the chairs are taken."""
    torn(f,[(-.01,.014),(.155,.014),(.156,.1),(.172,.1)],'Blanc',8)
    to, a = to or rng.choice(('Fusta','Blau','Blanc','Verd fosc')), rng.uniform(0.,360.)
    for i in range(cadires):
        g = f.child(0.,0.,0.,a+360.*i/cadires)
        g.box(0.,-.2,.045,.075,.075,.09,to)
        g.box(0.,-.244,.15,.085,.012,.13,to)
        if rng.random() < .5:
            assegut(g.child(0.,-.19,0.,180.),rng,.32,.09)


def buc(f, l, b, seccions, bandes, coberta='Teca', *, llanca=.05, calat=.05, regala=None):
    """A hull along x with its bow towards +x. seccions: (position, share of the half beam, height of the deck) in hull lengths,
    bandes: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    us, ks, hs = zip(*seccions)
    def pell(u, q, s, fora=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        peu = .88-.5*max(0.,(u-.1)/.42)**1.3
        w = k*(peu+(1.-peu)*max(0.,q)**.8) if q >= 0. else .55*k*peu
        return float(u-llanca*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+fora), h*l*q if q >= 0. else -calat*l
    talls = [-1.,0.]+[q for q,_ in bandes]
    tons = [bandes[0][1]]+[m for _,m in bandes]
    for u0,u1 in zip(us,us[1:]):
        for s in (-1,1):
            for q0,q1,m in zip(talls,talls[1:],tons):
                quad = [pell(u0,q0,s),pell(u1,q0,s),pell(u1,q1,s),pell(u0,q1,s)]
                f.face(quad[::-s],m)
        f.face([pell(u0,1.,-1),pell(u1,1.,-1),pell(u1,1.,1),pell(u0,1.,1)],coberta)
    f.face([pell(us[0],q,-1) for q in reversed(talls)]+[pell(us[0],q,1) for q in talls],bandes[-1][1])
    if regala:
        for s in (-1,1):
            f.line([pell(u,1.,s) for u in us],.008*l,regala,n=4)
    return pell


def barca(f, l, tons, rng):
    """A small fishing boat drawn up on the sand."""
    f = f.child(0.,0.,.06*l)
    buc(f,l,.36*l,((-.5,.62,.2),(-.36,.86,.17),(-.12,1.,.155),(.12,.96,.16),(.3,.72,.185),(.42,.4,.22),(.51,.03,.28)),((.3,tons[0]),(.85,tons[1]),(1.,tons[2])),'Fusta',calat=.06,regala=tons[2])
    for u in (-.25,.0,.22):
        f.box(u*l,0.,.175*l,.06*l,.3*l,.02*l,tons[1])
    f.lump(-.12*l,.02*l,.19*l,.1*l,.08*l,.05*l,rng.choice(('Verd fosc','Taronja','Blau')),rng,n=7,bands=3)
    f.tube((.3*l,-.07*l,.21*l),(-.42*l,-.1*l,.22*l),.012*l,'Teca',n=4)


def socorrista(x, d, z, rng):
    """The lifeguard's tower with a green flag."""
    f = Frame('Socorrista',x,d,z,-14.)
    for u in (-1,1):
        for v in (-1,1):
            f.tube((u*.3,v*.3,-.08),(u*.19,v*.19,.9),.026,'Blanc',n=5)
    for h in (.3,.6):
        for s in (-1,1):
            f.box(s*.25,0.,h,.03,.46,.03,'Blanc')
            f.box(0.,s*.25,h,.46,.03,.03,'Blanc')
    f.box(0.,0.,.92,.54,.5,.05,'Vermell')
    f.box(0.,.2,1.1,.42,.035,.34,'Vermell')
    panell(f,0.,.178,1.12,.2,.07,'Blanc')
    panell(f,0.,.176,1.12,.07,.2,'Blanc')
    assegut(f.child(0.,.04,.945),rng,.42,.06,'Vermell')
    para_sol(f.child(.0,.1,.94),.46,'Vermell','Groc',.68)
    f.tube((-.26,.24,.9),(-.26,.24,1.9),.012,'Blanc',n=4)
    x, d, z = mon(f.p(-.26,.24,1.88))
    tricolour('Socorrista • bandera',x,d,z,.34,('2f9f5c',),.22)
    g = f.child(.5,-.1,0.,70.)
    g.lump(0.,0.,.32,.5,.085,.045,'Taronja',n=8,bands=3)
    g.box(-.3,0.,.12,.03,.14,.3,'Fusta')
    g.box(.3,0.,.12,.03,.14,.3,'Fusta')


def voleibol(x, d, rng):
    """A net with two teams. The ball is still in the hands of the server."""
    z = en_sorra(x,d)
    f = Frame('Voleibol',x,d,z,8.)
    for s in (-1,1):
        f.tube((0.,s*.98,-.08),(0.,s*.98,.68),.018,'Groc',n=5)
    n, m = 14, 4
    for i in range(n+1):
        v = -.98+1.96*i/n
        f.tube((0.,v,.4),(0.,v,.64),.0045,'Gris clar',n=3)
    for j in range(m+1):
        f.tube((0.,-.98,.4+.24*j/m),(0.,.98,.4+.24*j/m),.0045 if 0 < j < m else .012,'Gris clar' if 0 < j < m else 'Blanc',n=3)
    for a,b in (((-1.9,-1.05),(1.9,-1.05)),((-1.9,1.05),(1.9,1.05)),((-1.9,-1.05),(-1.9,1.05)),((1.9,-1.05),(1.9,1.05))):
        f.tube((*a,.012),(*b,.012),.013,'Blau',n=4)
    for u,v,a,alcat in ((-.45,-.35,-90.,1.),(-1.05,.5,-80.,.3),(-1.35,-.55,-100.,.2),(.5,.3,90.,1.),(1.1,-.45,80.,.3),(1.75,.35,95.,.6)):
        g = f.child(u,v,0.,a)
        h, pell, vestit = .4, rng.choice(pells), 'Vermell' if u < 0 else 'Blau'
        for s in (-1,1):
            g.tube((s*.09*h,s*.05*h,0.),(s*.045*h,0.,.45*h),.036*h,pell,.055*h,n=4)
            g.tube((s*.11*h,0.,.76*h),(s*.14*h,(-.16-.12*(1.-alcat))*h,(.72+.46*alcat)*h),.03*h,pell,n=3)
        g.tube((0.,0.,.42*h),(0.,0.,.56*h),.095*h,vestit,.09*h,n=6)
        g.tube((0.,0.,.56*h),(0.,0.,.8*h),.085*h,pell if u*v > 0 else vestit,.115*h,n=6)
        cap(g,rng,0.,0.,.9*h,h,pell,0.)
        if u > 1.6:
            g.lump(0.,-.2*h,1.03*h,.05,.05,.05,'Blanc',n=8,bands=4)


def vida_de_platja(rng):
    """Everything on the sand and in the shallows."""
    for x,d,tela,turn in ((-9.15,-11.1,'Blau',5.),(7.35,-11.05,'Vermell',-5.)):
        z = en_sorra(x,d)
        guingueta(Frame('Guingueta %s'%tela,x,d,z+.03,turn),rng,tela)
        lliure.extend((x+u,d+v,.72) for u,v in ((-.95,-1.),(0.,-1.05),(.95,-1.),(-.8,0.),(.8,0.)))
    socorrista(3.35,-13.15,en_sorra(3.35,-13.15),rng)
    lliure.append((3.35,-13.15,.75))
    voleibol(.35,-12.2,rng)
    lliure.extend((.35+u,-12.2+.14*u,1.2) for u in (-1.4,-.5,.5,1.4))
    f = Frame('Barques')
    for x,d,turn,l,tons in ((10.3,-13.6,66.,1.4,('Vermell fosc','Blanc','Blau')),(11.35,-13.3,76.,1.25,('Blau','Cel','Blanc')),(-10.9,-13.7,112.,1.3,('Verd fosc','Blanc','Vermell')),(8.95,-13.8,60.,1.15,('Groc','Blanc','Blau'))):
        lliure.append((x,d,.66))
        barca(f.child(x,d,en_sorra(x,d),180.+turn),l,tons,rng)
    folk, shade = Frame('Banyistes'), Frame('Para-sols')
    parells = (('Vermell','Blanc'),('Blau','Blanc'),('Groc','Blanc'),('Verd','Blanc'),('Taronja','Groc'),('Turquesa','Blanc'),('Cel','Blau'),('Rosa','Blanc'),('Groc','Vermell'),('Lila','Blanc'),('Blau marí','Blanc'))
    n = m = 0
    for _ in range(3000):
        x, d = rng.uniform(-11.6,12.6), rng.uniform(-14.4,PLATJA[0]-.45)
        off = d-float(riba(x))
        if n < 52 and off > .95 and cap_lloc(x,d,.44):
            para_sol(shade.child(x,d,en_sorra(x,d),rng.uniform(0.,45.)),rng.uniform(.42,.52),*parells[n%len(parells)],h=rng.uniform(.58,.7))
            lliure.append((x,d,.44))
            a = rng.uniform(0.,tau)
            for i in range(rng.choice((1,2,2,2))):
                u, v = x+.42*cos(a+2.2*i), d+.42*sin(a+2.2*i)
                if v < PLATJA[0]-.3:
                    banyista(folk.child(u,v,en_sorra(u,v),rng.uniform(-50.,50.)),rng,rng.choice(('ajagut','assegut','assegut','dret')))
            n += 1
        elif n >= 40 and m < 26 and off > .4 and cap_lloc(x,d,.2):
            banyista(folk.child(x,d,en_sorra(x,d),rng.uniform(0.,360.)),rng,rng.choice(('dret','dret','assegut')))
            lliure.append((x,d,.2))
            m += 1
    for i in range(46):                                                  # at the water's edge and in the shallows
        x, off = rng.uniform(-10.6,9.6), rng.uniform(-2.6,.3)
        d = float(riba(x))+off
        if off > -.45:
            banyista(folk.child(x,d,max(en_sorra(x,d),MAR-.05),rng.uniform(0.,360.)),rng,'dret')
        else:
            banyista(folk.child(x,d,MAR+.02,rng.uniform(0.,360.)),rng,'aigua')
    b = Frame('Boies')                                                   # the line of buoys that keeps the boats away
    for i in range(22):
        x = -11.+1.0*i
        d = float(riba(x))-6.6
        b.lump(x,d,MAR+.05,.1,.1,.11,'Groc' if i%4 else 'Vermell',n=7,bands=4)


# --- The railway -----------------------------------------------------------------------------------

vies = -7.98,-7.46


def ferrocarril(rng):
    """Two tracks along the shore, a few masts and a white train with a red band."""
    b = Frame('Road bed')
    for i in range(28):
        a, c = -27.6+55.2*i/28, -27.6+55.2*(i+1)/28
        b.face([(a,DIC+.13,VIA),(c,DIC+.13,VIA),(c,-7.17,VIA),(a,-7.17,VIA)],'Balast')
    f = Frame('Via')
    for d in vies:
        for i in range(270):
            x = -27.4+.203*i
            if -13. < x < 14.:
                llosa(f,x,d,VIA+.012,.09,.36,'Fusta')
        for s in (-1,1):
            f.box(0.,d+s*.12,VIA+.035,55.,.024,.04,'Zenc')
    c = Frame('Catenària')
    pals = [-25.+4.6*i for i in range(12)]
    for x in pals:
        c.tube((x,-7.21,VIA),(x,-7.21,VIA+1.02),.02,'Zenc',.015,n=5)
        c.tube((x,-7.21,VIA+.93),(x,vies[0]-.08,VIA+.93),.011,'Zenc',n=4)
        c.tube((x,-7.21,VIA+1.),(x,vies[1]-.1,VIA+.94),.008,'Zenc',n=3)
    for p,q in zip(pals,pals[1:]):
        for d in vies:
            c.tube((p,d,VIA+.8),(q,d,VIA+.8),.0045,'Ferro',n=3)
            c.tube((p,d,VIA+.92),((p+q)*.5,d,VIA+.84),.0045,'Ferro',n=3)
            c.tube(((p+q)*.5,d,VIA+.84),(q,d,VIA+.92),.0045,'Ferro',n=3)
    tren(.9,vies[0],4,3.05,rng)


def tren(x0, d, cotxes, l, rng):
    f, w = Frame('Tren'), .235
    sec = ((-.92*w,.07),(-w,.13),(-w,.25),(-w,.46),(-.93*w,.54),(-.55*w,.61),(.55*w,.61),(.93*w,.54),(w,.46),(w,.13),(.92*w,.07))
    tones = ('Ferro','Vermell de tren','Blanc','Blanc','Blanc','Gris','Blanc','Blanc','Blanc','Ferro')
    for c in range(cotxes):
        a, b = x0+c*(l+.08), x0+c*(l+.08)+l
        cap_a, cap_b = c == 0, c == cotxes-1
        def costella(x, k):
            # The noses of the first and the last carriage are rounded off.
            out = []
            for v,z in sec:
                out.append((x,d+v*(1.-.22*k),VIA+.04+(z-.07)*(1.-.34*k)+.07))
            return out
        talls = [(a+.42*(1.-cos(pi*i/8)),1.-sin(pi*i/8)) for i in range(4)] if cap_a else []
        talls += [(a if not cap_a else a+.42,0.),(b if not cap_b else b-.42,0.)]
        talls += [(b-.42+.42*sin(pi*i/8),1.-cos(pi*i/8)) for i in range(1,5)] if cap_b else []
        rings = [costella(x,k) for x,k in talls]
        for r,s in zip(rings,rings[1:]):
            for i,m in enumerate(tones):
                f.face([r[i],r[i+1],s[i+1],s[i]][::-1],m)
        f.face(rings[0],'Vidre fosc' if cap_a else 'Goma')
        f.face(rings[-1][::-1],'Vidre fosc' if cap_b else 'Goma')
        y0, y1 = a+(.5 if cap_a else .1), b-(.5 if cap_b else .1)
        n = 8
        for i in range(n):
            u, v = y0+(y1-y0)*(i+.08)/n, y0+(y1-y0)*(i+.92)/n
            porta = i in (1,6)
            e = d-w-.005
            f.face([(u,e,VIA+.335),(v,e,VIA+.335),(v,e,VIA+.475),(u,e,VIA+.475)],'Vidre fosc')
            if porta:
                f.face([(u+.05,e-.004,VIA+.15),(v-.05,e-.004,VIA+.15),(v-.05,e-.004,VIA+.485),(u+.05,e-.004,VIA+.485)],'Vermell de tren')
            f.face([(u+.05,e-.007,VIA+.36),(v-.05,e-.007,VIA+.36),(v-.05,e-.007,VIA+.462),(u+.05,e-.007,VIA+.462)],'Llum del tren')
        f.box((a+b)*.5,d,VIA+.635,.5,.24,.06,'Gris')
        for x in (a+.35,b-.35):
            f.box(x,d,VIA+.06,.42,.3,.09,'Goma')
    x = x0+l+.08+.6
    f.line([(x-.02,d,VIA+.64),(x+.1,d,VIA+.71),(x-.02,d,VIA+.79)],.01,'Ferro',n=4)


# --- Houses -----------------------------------------------------------------------------------------

PIS = .37                                            # a storey in the old town
murs = ('Arrebossat crema','Arrebossat crema','Arrebossat ocre','Arrebossat ocre','Arrebossat rosa','Arrebossat groc','Arrebossat blanc','Arrebossat terra','Arrebossat sorra','Arrebossat sorra')


def finestra(f, x, z, w, h, rng, *, d=0., persiana=None, marc='Marc', calid=False):
    """A window with a frame, a sill and open shutters."""
    panell(f,x,d-.007,z+h*.5,w+.05,h+.05,marc)
    panell(f,x,d-.013,z+h*.5,w,h,vidre(rng,calid))
    panell(f,x,d-.017,z+h*.5,.014,h,marc)
    if persiana:
        for s in (-1,1):
            f.box(x+s*w*.78,d-.014,z+h*.5,w*.44,.02,h*1.05,persiana)


def balco(f, x, z, w, rng, d=0., fons=.12, flor=.5):
    """A shallow balcony with an iron rail."""
    f.box(x,d-fons*.5,z-.015,w,fons,.03,'Marc de pedra')
    f.box(x,d-fons,z+.17,w,.014,.014,'Ferro')
    n = max(4,round(w/.06))
    for i in range(n+1):
        panell(f,x+w*(i/n-.5)*.98,d-fons-.002,z+.085,.009,.17,'Ferro')
    for s in (-1,1):
        f.box(x+s*w*.5,d-fons*.5,z+.17,.012,fons,.012,'Ferro')
    if rng.random() < flor:
        g = f.child(name='Terrace flowers • balcons')
        for u in ((-.3,.3) if w < .34 else (-.36,0.,.36)):
            g.lump(x+w*u,d-fons-.01,z+.15,.05,.035,.04,rng.choice(('Flor 0','Flor 0','Flor 1','Flor 2','Flor 3')),rng,n=5,bands=2)
            g.lump(x+w*u+.015,d-fons+.005,z+.115,.055,.035,.028,'Arbust 4',rng,n=5,bands=2)


def bugada(f, a, b, rng, n=5):
    """Washing on a line between two points."""
    f.tube(a,b,.0035,'Gris clar',n=3)
    for i in range(n):
        if rng.random() < .9:
            t = (i+.5)/n
            x, d, z = [p+(q-p)*t for p,q in zip(a,b)]
            h, w = rng.uniform(.1,.19), rng.uniform(.034,.05)
            f.face([(x-w,d-.004,z),(x-w,d-.012,z-h),(x+w,d-.012,z-h),(x+w,d-.004,z)],rng.choice(('Blanc','Blanc','Cel','Vermell','Groc','Rosa','Lona')))


def terrat(f, w, l, z, mur, rng):
    """A flat roof behind a parapet, with washing or a sunshade."""
    t, h = .06, .13
    for x,d,p,q in ((0.,t*.5,w,t),(0.,l-t*.5,w,t),(-w*.5+t*.5,l*.5,t,l-2*t),(w*.5-t*.5,l*.5,t,l-2*t)):
        f.box(x,d,z+h*.5,p,q,h,mur)
    llosa(f,0.,l*.5,z+.012,w-2*t,l-2*t,'Terrat')
    s = rng.choice((-1,1))
    f.box(s*(w*.5-.24),l*.72,z+.17,.34,.36,.34,mur)
    f.box(s*(w*.5-.24),l*.72,z+.35,.4,.42,.025,'Rajola')
    if rng.random() < .6:
        x0 = -s*.1*w
        for e in (-1,1):
            f.tube((x0+e*.3,l*.4,z),(x0+e*.3,l*.4,z+.31),.009,'Ferro',n=3)
        bugada(f,(x0-.3,l*.4,z+.3),(x0+.3,l*.4,z+.3),rng,5)
    else:
        para_sol(f.child(-s*.16*w,l*.4,z,rng.uniform(0.,45.)),.27,rng.choice(('Lona','Lona crua','Cel','Taronja')),'Lona',.34)


def casa(f, w, l, pisos, rng, *, coberta='teula', ver=-9., mur=None, h0=.42, flor=.45):
    """A narrow plastered house. ver is the height from which its front shows above the roofs before it."""
    mur = mur or rng.choice(murs)
    h = h0+PIS*(pisos-1)+.08
    prisma(f,rect(w,l),-.7,h,mur,'Terrat')
    marc = rng.choice(('Marc','Marc','Marc de pedra','Arrebossat blanc'))
    n = max(1,round(w/.46))
    entra, contra = rng.randrange(n), rng.choice((None,'Persiana verda','Persiana bruna','Persiana bruna','Persiana gris','Fusta'))
    noble = rng.random() < .55
    for i in range(pisos):
        z = .02 if i == 0 else h0+PIS*(i-1)
        if z+.3 < ver:
            continue
        for j in range(n):
            x = w*((j+.5)/n-.5)
            if i == 0:
                if j == entra:
                    panell(f,x,-.007,.19,.25,.4,marc)
                    panell(f,x,-.013,.17,.18,.34,rng.choice(('Porta','Porta','Fusta','Porta verda')))
                else:
                    finestra(f,x,.13,.15,.19,rng,marc=marc,calid=True)
            elif noble and (i+j)%2 == 1:
                panell(f,x,-.007,z+.16,.2,.32,marc)
                panell(f,x,-.013,z+.155,.145,.29,vidre(rng))
                panell(f,x,-.017,z+.155,.012,.29,marc)
                balco(f,x,z+.01,min(.34,w/n*.84),rng,0.,.12,flor)
            else:
                finestra(f,x,z+.09,.125,.19,rng,marc=marc,persiana=contra)
    if coberta == 'terrat':
        terrat(f,w,l,h,mur,rng)
        return h+.13
    f.box(0.,-.02,h-.03,w,.05,.045,marc)
    p = rng.uniform(.34,.44)
    if coberta == 'quatre':
        return quatre_aigues(f,w,l,h,p,rng.choice(teules))
    top = dues_aigues(f,w,l,h,p,rng.choice(teules),mur)
    if rng.random() < .5:
        x, d = rng.uniform(-.3,.3)*w, l*rng.uniform(.36,.44)
        f.box(x,d,h+.24,.1,.1,.34,mur)
        f.box(x,d,h+.42,.14,.14,.022,'Rajola')
    elif rng.random() < .4:
        f.tube((.3*w,l*.6,h+.1),(.3*w,l*.6,h+.6),.006,'Zenc',n=3)
        for v,u in ((.57,.08),(.52,.12),(.47,.16)):
            f.box(.3*w,l*.6,h+v,u,.006,.006,'Zenc')
    return top


tapats = []                                          # what stands in front: (from x, to x, depth and height of the ridge)


def visible_des_de(x, d):
    """The lowest point of a front at depth d that shows above the roofs before it."""
    return max([-9.]+[z-(d-q)*.2235 for a,b,q,z in tapats if q < d and a < x < b])


# The rows of the old town: depth of the fronts, from x, to x, storeys to draw from, share of terraces, gaps as (from x, to x).
fileres = ((7.75,-3.0,8.6,(2,3,3),.2,((1.55,2.35),)), (9.5,-3.6,7.6,(2,2,3),.3,((.9,2.5),)), (11.2,-4.6,6.9,(2,3),.25,((.2,1.4),)), (13.,-6.4,.3,(2,3,3),.25,()), (14.9,-7.6,-.2,(2,3),.2,()), (16.9,-8.2,.4,(2,3),.2,()),
           (13.4,6.7,9.4,(1,2),.2,()), (15.6,6.4,9.,(2,2),.2,()), (18.2,-6.8,8.2,(1,2),.2,()),
           (9.8,-9.2,-6.5,(2,3),.2,()), (11.4,-8.6,-4.8,(2,3),.25,()))


def casc_antic(rng):
    """Rows of narrow houses up the hill, plastered in cream, ochre and rose."""
    f = Frame('Part Alta')
    abans = None
    for k,(d,a,b,pisos,terrats,forats) in enumerate(fileres):
        x = a+rng.uniform(0.,.3)
        while x < b-.6:
            w = rng.uniform(.78,1.35)
            if any(x < q and x+w > p for p,q in forats):
                x = max(q for p,q in forats if x < q and x+w > p)
                continue
            w = min(w,b-x)
            if w < .6:
                break
            e = d+rng.uniform(-.06,.06)
            l = 1.25 if k == 0 else 1.2
            z = min(terreny(x+u*w,e+v*l) for u in (0.,1.) for v in (0.,1.))
            mur = rng.choice([m for m in murs if m != abans])
            abans = mur
            r = rng.random()
            g = f.child(x+w*.5,e,z,rng.uniform(-1.5,1.5))
            top = casa(g,w-.004,l,rng.choice(pisos),rng,coberta='terrat' if r < terrats else 'quatre' if r > .93 and w > 1. else 'teula',ver=visible_des_de(x+w*.5,e)-z,mur=mur)
            tapats.append((x,x+w,e+l*.5,z+top))
            x += w+(0. if rng.random() < .8 else rng.uniform(.12,.26))


def carrers(rng):
    """Lamps in the lanes between the rows of houses."""
    f = Frame('Part Alta • fanals')
    for x,d in ((1.95,8.6),(-3.35,8.9),(8.75,8.2),(.55,12.6)):
        f.light('Carrer',(x,d,terreny(x,d)+.75),9.,.12,'ffb86a')


def escales(rng):
    """The broad steps from the lower lanes up to the square before the cathedral."""
    f = Frame('Escales de la Seu')
    n = 9
    for i in range(n):
        d = 8.95+.36*i
        x, w = 1.9-.12*i, 1.45-.02*i
        z = terreny(x,d+.3)+.075+.022*i
        f.box(x,d+.5,z-.2,w,1.,.4,'Paviment')
        f.box(x,d+.01,z+.004,w+.01,.05,.012,'Pedra tosca')
    g = Frame('Passeig • gent')
    for i in (0,2,3,5,7):
        d = 8.95+.36*i+.18
        for _ in range(rng.choice((1,2,2))):
            x = 1.9-.12*i+rng.uniform(-.55,.55)
            persona(g.child(x,d,terreny(x,d+.12)+.075+.022*i,rng.uniform(0.,360.)),rng,.32)


# --- The tower of the Pretori ---------------------------------------------------------------------------

PRETORI = -5.3,7.55


def pretori(rng):
    """A tall square tower of Roman ashlar, pilasters above a cornice, twin windows of the Middle Ages below the top."""
    x, d = PRETORI
    z = 2.44
    f = Frame('Pretori',x,d,z,-3.)
    w, l, h = 2.05,1.75,3.3
    prisma(f,rect(w+.08,l+.08,0.,-.04),-.6,.78,'Megàlit','Megàlit')
    prisma(f,rect(w,l),.78,h,'Carreu','Terrat')
    f.box(0.,l*.5,.81,w+.16,l+.16,.06,'Carreu clar')
    for z0,z1,n in ((.84,1.86,6),):
        for i in range(n):
            u = (w-.16)*(i/(n-1.)-.5)
            f.box(u,-.02,(z0+z1)*.5,.13,.07,z1-z0,'Carreu clar')
            f.box(u,-.025,z1-.03,.17,.09,.06,'Pedra tosca')
            f.box(u,-.025,z0+.04,.17,.09,.06,'Pedra tosca')
        for s in (-1,1):
            for i in range(4):
                f.box(s*(w*.5+.01),.14+(l-.28)*i/3,(z0+z1)*.5,.07,.13,z1-z0,'Carreu clar')
    f.box(0.,l*.5,1.9,w+.14,l+.14,.08,'Carreu clar')
    for u in (-.62,.02,.64):
        arc(f,u,1.2,.13,.2,'Ombra',0.,8,'Carreu clar',.04)
    def bessona(g, u, z):
        for s in (-1,1):
            arc(g,u+s*.085,z,.13,.26,vidre(rng,True),-.004,8,'Carreu clar',.035,True)
        g.tube((u,-.03,z),(u,-.03,z+.27),.014,'Grada clara',n=5)
    for u in (-.55,.55):
        bessona(f,u,2.25)
    arc(f,0.,.0,.34,.42,'Porta',-.044,8,'Carreu clar',.07)
    for s in (-1,1):
        arc(f,s*.62,.28,.1,.2,'Ombra',-.044,6,'Carreu clar',.03)
    g = f.child(w*.5,l*.5,0.,90.)
    for u in (-.4,.4):
        bessona(g,u,2.25)
    g = f.child(-w*.5,l*.5,0.,-90.)
    for u in (-.4,.4):
        bessona(g,u,2.25)
    f.box(0.,l*.5,2.88,w+.1,l+.1,.05,'Carreu clar')
    corona(f,-w*.5,w*.5,0.,l,h,'Carreu',.15,.27,.1)
    persona(f.child(.3,.35,h,160.,name='Pretori • gent'),rng,.33)
    persona(f.child(-.35,.4,h,200.,name='Pretori • gent'),rng,.33)
    f.tube((.0,l*.5,h),(.0,l*.5,h+.95),.016,'Blanc',.01,n=5)
    X, D, Z = mon(f.p(.0,l*.5,h+.93))
    tricolour('Pretori • senyera',X,D,Z,.52,('f3c32f','c9302c','f3c32f','c9302c','f3c32f','c9302c','f3c32f','c9302c','f3c32f'),-.25)
    f.light('Pretori',(-.9,-1.2,.25),11.,.25,'ffc27c',(-.2,0.,2.))
    f.light('Pretori',(1.,-1.1,.25),11.,.25,'ffc27c',(.3,0.,2.2))
    # Vaults of the circus that lean against the tower.
    c = Frame('Circ romà',x-w*.5-.95,d+.12,2.24,-3.)
    for i,(u,h0,h1) in enumerate(((.53,1.32,1.16),(-.3,1.16,1.2),(-1.13,1.2,.62))):
        badia(c.child(u,0.,0.),.832,-.5,h0,.29,.0,.5,.55,'Carreu fosc','Opus',8,h1,'Ombra','Carreu clar')
        c.face([(u-.416,0.,h0),(u+.416,0.,h1),(u+.416,.6,h1),(u-.416,.6,h0)],'Pedra tosca')
    prisma(c,rect(2.5,.5,-.3,.55),-.5,1.05,'Opus','Pedra tosca')
    tapats.append((x-w*.5,x+w*.5,d+l,z+h))


# --- The cathedral ---------------------------------------------------------------------------------------------

SEU = 3.3,13.55,3.05                                 # crossing of the axis and the turn


def coberta_a_dues(f, u0, u1, v0, v1, z, rise, mat, al_llarg=True, vol=.05, mur=None):
    """Two slopes over a rectangle with the ridge along x or along d, and the gables."""
    a, b, c, e = u0-vol, u1+vol, v0-vol, v1+vol
    cau = vol*rise/(.5*((v1-v0) if al_llarg else (u1-u0)))
    if al_llarg:
        m = (v0+v1)*.5
        f.face([(a,c,z-cau),(b,c,z-cau),(b,m,z+rise),(a,m,z+rise)],mat)
        f.face([(b,e,z-cau),(a,e,z-cau),(a,m,z+rise),(b,m,z+rise)],mat)
        if mur:
            f.face([(u1,v0,z),(u1,v1,z),(u1,m,z+rise)],mur)
            f.face([(u0,v1,z),(u0,v0,z),(u0,m,z+rise)],mur)
        f.tube((a,m,z+rise+.005),(b,m,z+rise+.005),.02,mat,n=5)
    else:
        m = (u0+u1)*.5
        f.face([(a,e,z-cau),(a,c,z-cau),(m,c,z+rise),(m,e,z+rise)],mat)
        f.face([(b,c,z-cau),(b,e,z-cau),(m,e,z+rise),(m,c,z+rise)],mat)
        if mur:
            f.face([(u0,v0,z),(u1,v0,z),(m,v0,z+rise)],mur)
            f.face([(u1,v1,z),(u0,v1,z),(m,v1,z+rise)],mur)
        f.tube((m,c,z+rise+.005),(m,e,z+rise+.005),.02,mat,n=5)


def rosassa(f, u, z, r, d=0., rajos=16, mat='Rosassa'):
    """A round window with tracery: a wheel of small columns with a ring of circles."""
    f.tube((u,d+.03,z),(u,d-.03,z),r+.09,'Carreu clar',n=28)
    f.tube((u,d+.02,z),(u,d-.038,z),r+.045,'Pedra tosca',n=28)
    f.tube((u,d+.01,z),(u,d-.044,z),r,mat,n=28)
    y = d-.054
    def anell(q, k, n=20):
        f.line([(u+q*cos(tau*i/n),y,z+q*sin(tau*i/n)) for i in range(n+1)],k,'Grada clara',n=3)
    anell(.24*r,.012)
    anell(.68*r,.011,24)
    for i in range(rajos):
        a = tau*i/rajos
        f.tube((u+.24*r*cos(a),y,z+.24*r*sin(a)),(u+.68*r*cos(a),y,z+.68*r*sin(a)),.009,'Grada clara',n=3)
        b = a+pi/rajos
        q = .84*r
        f.line([(u+q*cos(b)+.14*r*cos(tau*k/6),y,z+q*sin(b)+.14*r*sin(tau*k/6)) for k in range(7)],.008,'Grada clara',n=3)


def carcanyols(f, u0, u1, z, d=0., pas=.13, mat='Carreu clar'):
    """A cornice on small corbels."""
    f.box((u0+u1)*.5,d-.035,z+.025,abs(u1-u0),.1,.05,mat)
    n = max(2,int(abs(u1-u0)/pas))
    for i in range(n):
        f.box(u0+(i+.5)*(u1-u0)/n,d-.022,z-.03,.04,.05,.06,mat)


def pinacle(f, u, v, z, h, w=.1, mat='Carreu clar'):
    prisma(f,rect(w,w,u,v-w*.5),z,z+.42*h,mat)
    torn(f,[(z+.42*h,.85*w),(z+.46*h,.85*w),(z+h,.012)],mat,4,x=u,d=v)


def contrafort(f, u, w, sal, h, d=0., mat='Carreu'):
    """A buttress with a sloping head."""
    prisma(f,rect(w,sal+.02,u,d-sal),-.6,h-.6*sal,mat)
    a, b, c, e = u-w*.5, u+w*.5, d-sal, d
    k = h-.6*sal
    f.face([(a,c,k),(b,c,k),(b,e,h),(a,e,h)],'Pedra tosca')
    f.face([(b,c,k),(b,e,k),(b,e,h)],mat)
    f.face([(a,e,k),(a,c,k),(a,e,h)],mat)


def portalada(f, u, r, salt, d=0., ordres=4, pas=.05, agut=False, porta='Porta'):
    """A doorway of several orders that step back towards the door."""
    def line(k):
        if agut:
            half = [(u-k+2*k*(1-cos(radians(60*i/7))),salt+2*k*sin(radians(60*i/7))) for i in range(8)]
            return [(u-k,0.)]+half+[(2*u-a,b) for a,b in reversed(half[:-1])]+[(u+k,0.)]
        return [(u-k,0.)]+[(u-k*cos(pi*j/14),salt+k*sin(pi*j/14)) for j in range(15)]+[(u+k,0.)]
    for i in range(ordres):
        a, b = line(r+(ordres-i)*pas), line(r+(ordres-i-1)*pas)
        v, m = d-.02*(ordres-i)-.012, 'Carreu clar' if i%2 == 0 else 'Pedra tosca'
        for (c,z),(e,w),(g,x),(h,t) in zip(a,a[1:],b,b[1:]):
            f.face([(c,v,z),(g,v,x),(h,v,t),(e,v,w)],m)
            f.face([(g,v,x),(g,v+.02,x),(h,v+.02,t),(h,v,t)],m)
            if i == 0:
                f.face([(c,d,z),(c,v,z),(e,v,w),(e,d,w)],m)
    f.face([(c,d-.012,z) for c,z in reversed(line(r))],porta)
    f.tube((u,d-.02,0.),(u,d-.02,salt+.3*r),.016,'Grada clara',n=4)


def catedral(rng):
    """Santa Tecla: the front with its rose at the left end, nave, transept, lantern, the round apse and the tall tower with eight sides."""
    x, d, z = SEU
    f = Frame('Catedral',x,d,z,27.)
    p, t = 'Carreu', 'Teula de la catedral'
    def bloc(u0, u1, v0, v1, h, mat=p, z0=-.7, tapa=None):
        prisma(f,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],z0,h,mat,tapa or 'Teula de la catedral')
    # Nave, aisles and the chapels on the side of the sea.
    bloc(-4.2,2.3,-.74,.74,2.3)
    coberta_a_dues(f,-4.12,2.25,-.74,.74,2.3,.36,t,True,.05,p)
    for s in (-1,1):
        prisma(f,[(-4.15,-1.5),(0.,-1.5),(0.,-.74),(-4.15,-.74)] if s < 0 else [(-4.15,.74),(0.,.74),(0.,1.5),(-4.15,1.5)],-.7,1.52,p)
        roof = [(-4.17,s*1.56,1.5),(0.,s*1.56,1.5),(0.,s*.74,1.84),(-4.17,s*.74,1.84)]
        f.face(roof[::s*-1],t)
    g = f.child(0.,-.74,0.)
    carcanyols(g,-4.1,-.1,2.2)
    for u in (-3.55,-2.75,-1.95,-1.15,-.42):
        arc(g,u,1.9,.15,.16,vidres[2],0.,8,'Carreu clar',.045,True)
    for i,u in enumerate((-3.15,-2.35,-1.55,-.78)):
        contrafort(g,u,.12,.16,2.22)
    g = f.child(0.,-1.5,0.)
    carcanyols(g,-4.1,-.1,1.4)
    for i,(a,b,s,h) in enumerate(((-3.95,-3.,.5,1.02),(-2.95,-2.05,.62,1.12),(-2.,-1.1,.5,.98),(-1.05,-.3,.56,1.05))):
        c = f.child((a+b)*.5,-1.5-s,0.)
        prisma(c,rect(b-a,s),-.8,h,p)
        if i%2:
            quatre_aigues(c,b-a,s+.02,h,.5,t,.05)
        else:
            f.face([(a-.04,-1.5-s-.05,h-.02),(b+.04,-1.5-s-.05,h-.02),(b+.04,-1.5,h+.28),(a-.04,-1.5,h+.28)],t)
            for e,q in ((a,1),(b,-1)):
                f.face([(e,-1.5,h),(e,-1.5-s,h),(e,-1.5,h+.275)][::q],p)
        carcanyols(c,-(b-a)*.5+.03,(b-a)*.5-.03,h-.09)
        arc(c,0.,.36,.2,.3,vidres[2],0.,8,'Carreu clar',.05,True)
        for s_ in (-1,1):
            contrafort(c,s_*(b-a)*.44,.1,.1,h-.12)
    # The transept with its own rose.
    bloc(0.,1.35,-2.3,2.3,2.3)
    coberta_a_dues(f,0.,1.35,-2.3,2.3,2.3,.36,t,False,.05,p)
    g = f.child(.675,-2.3,0.)
    rosassa(g,0.,1.62,.36,0.,12)
    carcanyols(g,-.6,.6,2.21)
    carcanyols(g,-.6,.6,1.02,0.,.12)
    portalada(g,0.,.2,.4,0.,3)
    for s in (-1,1):
        contrafort(g,s*.6,.17,.2,2.2)
        pinacle(g,s*.6,-.06,2.2,.42,.11)
    g = f.child(0.,-1.9,0.,-90.)
    arc(g,0.,1.2,.17,.36,vidres[2],0.,8,'Carreu clar',.05,True)
    # The lantern over the crossing.
    c = f.child(.675,0.,0.)
    R = .74
    torn(c,[(2.,R+.05),(2.62,R+.05),(2.68,R),(3.42,R)],p,8,tapa=False)
    torn(c,[(3.32,R),(3.4,R+.08),(3.46,R+.08)],'Carreu clar',8)
    torn(c,[(3.46,R+.05),(3.86,.07)],t,8,tapa=False)
    torn(c,[(3.84,.07),(3.98,.05),(4.02,.08),(4.06,.08),(4.2,.01)],'Carreu clar',8)
    k = R*cos(pi/8)
    for i in range(8):
        q = c.child(0.,0.,0.,45.*i)
        for s in (-1,1):
            arc(q,s*.13,2.78,.13,.38,vidres[3] if i%2 else vidres[2],-k-.002,7,'Carreu clar',.04,True)
        e = c.child(0.,0.,0.,45.*i+22.5)
        e.box(0.,-R,2.98,.1,.12,.86,'Carreu clar')
    # Choir and apses.
    def absis(u, v, r, h, puja, finestres):
        n = 12
        half = lambda q,w: [(u+q*cos(b),v+q*sin(b),w) for b in (radians(-90+180*i/n) for i in range(n+1))]
        rows = (-.7,r),(h-.13,r),(h-.04,r+.06),(h,r+.06),(h+puja,.02)
        for (w0,q0),(w1,q1),m in zip(rows,rows[1:],(p,'Carreu clar','Carreu clar',t)):
            A, B = half(q0,w0), half(q1,w1)
            for i in range(n):
                f.face([A[i],A[i+1],B[i+1],B[i]],m)
        for b in finestres:
            q = f.child(u,v,0.,b+90.)
            arc(q,0.,h-.72,.13,.3,vidres[2],-r-.004,8,'Carreu clar',.05)
        for i in range(n):
            q = f.child(u,v,0.,-90+180*(i+.5)/n+90.)
            q.box(0.,-r-.02,h-.2,.05,.06,.07,'Carreu clar')
    absis(2.28,0.,.76,1.98,.36,(-60.,0.,60.))
    prisma(f,[(1.35,-1.5),(2.05,-1.5),(2.05,-.74),(1.35,-.74)],-.7,1.4,p,t)
    absis(2.05,1.12,.4,1.3,.2,(-30.,30.))
    # The bell tower: a square foot, then eight sides with two storeys of openings.
    b = f.child(2.05,-1.62,0.)
    w = 1.18
    prisma(b,rect(w,w,0.,-w*.5),-.7,1.62,p,'Carreu clar')
    carcanyols(b,-w*.5,w*.5,1.5,-w*.5)
    b.box(0.,0.,1.62,w+.12,w+.12,.06,'Carreu clar')
    for z0 in (.35,.98):
        arc(b,0.,z0,.12,.26,'Ombra',-w*.5,7,'Carreu clar',.04)
    r = .585
    torn(b,[(1.6,r+.05),(1.76,r+.05),(1.8,r),(4.18,r)],p,8,tapa=False)
    for z0 in (2.62,3.36):
        torn(b,[(z0-.02,r),(z0+.02,r+.055),(z0+.05,r+.055),(z0+.08,r)],'Carreu clar',8,tapa=False)
    torn(b,[(4.1,r),(4.18,r+.08),(4.26,r+.08)],'Carreu clar',8)
    k = r*cos(pi/8)
    for i in range(8):
        q = b.child(0.,0.,0.,45.*i)
        arc(q,0.,1.98,.12,.34,'Ombra',-k-.002,7,'Carreu clar',.035,True)
        arc(q,0.,2.78,.17,.32,'Ombra',-k-.002,8,'Carreu clar',.05,True)
        arc(q,0.,3.52,.19,.34,'Ombra',-k-.002,8,'Carreu clar',.05,True)
        q.box(0.,-k-.02,3.62,.2,.02,.02,'Carreu clar')
        e = b.child(0.,0.,0.,45.*i+22.5)
        e.box(0.,-r+.01,2.98,.085,.09,2.4,'Carreu clar')
        pinacle(e,0.,-r-.02,4.26,.34,.075)
        ww = (r+.05)*sin(pi/8)
        q.box(0.,-k-.05,4.4,2*ww,.03,.03,'Carreu clar')
        for j in range(4):
            q.box((j-1.5)*.42*ww,-k-.05,4.33,.025,.03,.12,'Carreu clar')
    torn(b,[(4.2,.25),(4.74,.25)],p,8,tapa=False)
    torn(b,[(4.72,.25),(4.76,.3),(4.8,.3),(5.02,.02)],'Carreu clar',8)
    for i in range(8):
        arc(b.child(0.,0.,0.,45.*i),0.,4.38,.09,.18,'Ombra',-.25*cos(pi/8)-.002,6,'Carreu clar',.025)
    b.tube((0.,0.,5.),(0.,0.,5.3),.008,'Ferro',n=4)
    b.tube((-.05,0.,5.2),(.05,0.,5.2),.007,'Ferro',n=3)
    # The front towards the Pla de la Seu, never finished above.
    g = f.child(-4.2,0.,0.,-90.)
    prisma(g,rect(1.72,.34,0.,-.1),-.7,2.42,'Carreu clar')
    line = [(-.86,2.42),(-.52,2.78),(-.3,2.78),(-.3,2.92),(.3,2.92),(.3,2.78),(.52,2.78),(.86,2.42)]
    g.face([(-.86,-.1,2.42),(.86,-.1,2.42)]+[(a,-.1,c) for a,c in reversed(line[1:-1])],'Carreu clar')
    g.face([(.86,.24,2.42),(-.86,.24,2.42)]+[(a,.24,c) for a,c in line[1:-1]],'Carreu clar')
    for (a,c),(e,h) in zip(line,line[1:]):
        g.face([(a,-.1,c),(e,-.1,h),(e,.24,h),(a,.24,c)],'Pedra tosca')
    rosassa(g,0.,1.86,.5,-.1,18)
    for s in (-1,1):                                                      # the great piers, statues in their lower storey
        contrafort(g,s*.86,.32,.42,2.36,-.0,'Carreu clar')
        pinacle(g,s*.86,-.2,2.12,.7,.2)
        for k_ in (-.07,.07):
            g.lump(s*.86+k_,-.45,.5,.035,.035,.14,'Grada clara',n=6,bands=3)
            g.box(s*.86+k_,-.45,.33,.08,.07,.04,'Pedra tosca')
    g.face([(-.66,-.16,.86),(.66,-.16,.86),(0.,-.16,1.4)],'Carreu')          # the gable over the door
    for s in (-1,1):
        g.tube((s*.68,-.18,.86),(0.,-.18,1.43),.026,'Grada clara',n=4)
    portalada(g,0.,.29,.46,-.12,5,.055,True)
    for s in (-1,1):                                                      # the side doors below their small windows
        q = g.child(s*1.22,.12,0.)
        prisma(q,rect(.62,.2,0.,-.1),-.7,1.56,p,'Pedra tosca')
        portalada(q,0.,.12,.3,-.1,3,.036)
        rosassa(q,0.,1.12,.13,-.1,8)
        carcanyols(q,-.3,.3,1.47,-.1)
    for at,w_,to_ in (((-3.2,-3.6,1.9),26.,(-2.4,-.8,1.7)),((-.9,-3.7,2.),24.,(-.6,-.8,2.)),((.9,-4.4,1.9),24.,(.7,-2.3,1.6)),((3.1,-4.,2.),30.,(2.05,-2.,3.2)),((.5,-3.2,2.6),26.,(2.,-1.9,3.9)),((-1.2,-2.4,2.6),20.,(.6,-.5,3.1)),((4.2,-2.4,1.2),16.,(2.7,-.4,1.3)),((-6.2,-1.,.9),26.,(-4.2,-.1,1.7))):
        f.light('Catedral',at,w_,.35,'ffc27e',to_)
    c = f.child(name='Catedral • gent')
    gent(c,[(-4.9,.5,.0,3),(-5.2,-.6,0.,2),(-5.,-1.5,0.,2)],rng,.3)
    tapats.append((x-4.6,x+3.4,d+1.,z+2.4))


def palau(rng):
    """The archbishop's tower with battlements, behind the houses to the left of the cathedral."""
    f = Frame('Palau',-2.35,15.4,3.05,8.)
    prisma(f,rect(1.15,1.05),-.6,2.62,'Muralla','Terrat')
    for u in (-.25,.25):
        arc(f,u,1.9,.13,.26,vidre(rng,True),0.,8,'Carreu clar',.04,True)
    carcanyols(f,-.56,.56,2.42,0.,.12)
    corona(f,-.575,.575,0.,1.05,2.62,'Muralla',.15,.25,.09)


def muralles(rng):
    """The Roman walls east of the old town, great unhewn blocks below and ashlar above, with square towers and a walk of cypresses."""
    f = Frame('Muralles')
    line = [(8.9,8.9),(10.6,9.6),(12.6,9.7),(14.3,10.8),(15.4,12.8)]
    for i,((a,b),(c,e)) in enumerate(zip(line,line[1:])):
        z = min(terreny(a,b),terreny(c,e))
        l = hypot(c-a,e-b)
        g = f.child((a+c)*.5,(b+e)*.5,z,degrees(atan2(e-b,c-a)))
        prisma(g,rect(l,.42,0.,-.21),-.6,.42,'Megàlit','Megàlit')
        prisma(g,rect(l,.34,0.,-.17),.42,1.3,'Muralla','Pedra tosca')
        merlets(g,(-l*.5+.1,-.12),(l*.5-.1,-.12),1.3,'Muralla',.14,.26,.09)
    for (x,d),h,s in zip((line[0],line[2],line[3]),(2.15,1.95,2.2),(1.05,.95,1.)):
        z = terreny(x,d)
        g = f.child(x,d,z,rng.uniform(4.,16.))
        prisma(g,rect(s+.1,s+.1,0.,-s*.5-.05),-.7,.55,'Megàlit','Megàlit')
        prisma(g,rect(s,s,0.,-s*.5),.55,h,'Muralla','Terrat')
        arc(g,0.,1.35,.13,.24,'Ombra',-s*.5,8,'Carreu clar',.04)
        corona(g,-.5*s,.5*s,-.5*s,.5*s,h,'Muralla',.14,.24,.09)
    f.light('Muralles',(9.9,7.7,terreny(9.9,7.7)+.2),12.,.25,'ffbf78',(9.7,9.2,2.6))
    f.light('Muralles',(12.9,8.3,terreny(12.9,8.3)+.2),12.,.25,'ffbf78',(12.6,9.6,2.4))


# --- Gardens on the slope -------------------------------------------------------------------------------

def jardins(rng):
    """Palms, pines, cypresses, hedges and oleander on both sides of the oval, the walk with its railing above the seats."""
    t = Frame('Jardins • troncs')
    dalt = PASSEIG[0]
    z = lambda x,d: terreny(x,d)
    for x,d,h in ((-9.55,-5.3,2.05),(-10.9,-3.7,1.85),(-12.5,-5.4,2.1),(-14.6,-3.6,1.9),(-17.1,-5.,2.),(-19.8,-3.7,1.8),(-23.,-4.7,2.),(8.05,-3.3,1.7),(9.5,-1.6,1.95),(11.4,-3.6,2.05),(10.6,1.,1.8),(13.4,-1.,2.),(12.6,3.6,1.9),(15.6,1.6,2.1),(18.4,-1.4,1.9),(17.6,4.6,2.),(21.4,1.8,2.1),(24.5,-1.,1.9),(23.6,5.,2.),
                  (12.6,-4.4,1.8),(16.7,-3.3,2.),(20.6,-1.6,1.9),(26.4,-2.,2.),(24.9,-5.3,1.8),(19.9,-5.,1.9),(14.1,2.5,1.9),(17.3,2.7,2.),(26.3,3.9,2.),(-25.6,-3.9,1.9),(-18.4,-5.8,1.8),(-20.9,-5.9,1.9),(-16.2,-6.1,1.7),(-26.2,-5.8,1.9)):
        pi_(t.child(x,d,z(x,d),rng.uniform(0.,360.)),h*rng.uniform(.92,1.06),rng)
    for x,d,h in ((-8.75,-3.9,1.75),(-11.7,-2.7,2.),(-13.6,-4.7,1.8),(-15.9,-2.9,2.),(-21.4,-3.2,1.9),(7.35,-.6,1.75),(7.85,.6,1.9),(8.2,1.9,2.),(8.75,3.2,1.85),(7.3,3.5,1.7),(9.6,4.6,2.),(12.,-.9,2.),(14.8,4.4,2.1),(19.8,3.2,2.),(6.75,4.75,1.5)):
        xiprer(t.child(x,d,z(x,d)),h*rng.uniform(.92,1.08),rng)
    for x,d,h in ((-8.35,-5.9,1.5),(-10.4,-6.2,1.75),(-11.9,-6.4,1.45),(7.7,-5.6,1.55),(9.,-5.2,1.8),(10.4,-6.1,1.5),(13.2,-5.9,1.7),(6.95,-4.7,1.25),(-14.9,-6.2,1.6),(17.2,-6.,1.6),(22.,-5.6,1.7)):
        palmera(t.child(x,d,z(x,d),rng.uniform(0.,360.)),h,rng)
    b = Frame('Jardins • arbustos')
    n = 0
    while n < 215:                                                     # oleander along the paths and at the foot of the ring
        x, d = rng.uniform(-13.,14.) if n < 140 else rng.choice((-1.,1.))*rng.uniform(13.,27.), rng.uniform(-6.6,5.2)
        out, a = [float(v) for v in en_oval(x,d)]
        if out < .3 or (out < 1.4 and sin(a) < -.25 and rng.random() < .85) or any(float(prop(np.array(x),np.array(d),line)) < w+.22 for line,w in camins):
            continue
        if x < -8. and d > float(serp(x))-2.:
            continue
        r = rng.uniform(.16,.3)
        mata(b,x,d,z(x,d)-.02,r,rng,*(('Baladre',(1,4)) if rng.random() < .55 else ('Arbust',(2,4))))
        n += 1
    g = Frame('Jardins • arbustos')                                      # a loose hedge between the line and the ruins
    for i in range(52):
        x = -7.9+.3*i+rng.uniform(-.05,.05)
        if abs(x+7.55) > .45 and rng.random() < .93:
            mata(g,x,-6.84+rng.uniform(-.03,.05),z(x,-6.84)-.03,rng.uniform(.15,.21),rng,*(('Baladre',(1,4)) if i%7 in (2,3) else ('Arbust',(1,3))))
    p = Frame('Passeig de les Palmeres • troncs')
    for x,h in ((-6.2,1.55),(-4.5,1.7),(-2.7,1.6),(-.9,1.75),(1.,1.6),(2.9,1.75),(4.7,1.55),(6.4,1.7),(8.1,1.6),(9.9,1.75),(11.7,1.6),(-10.1,1.8),(-12.,1.65)):
        palmera(p.child(x,dalt+.42,z(x,dalt+.42),rng.uniform(0.,360.)),h,rng,True,True)
    f = Frame('Passeig de les Palmeres')
    xs = [-7.7+.95*i for i in range(21)]
    barana(f,[(x,dalt+.03,z(x,dalt+.03)) for x in xs],.25,.1)
    for x in (-5.4,-1.8,2.,5.5,9.):
        fanal(f.child(x,dalt+.62,z(x,dalt+.62)),.92,3.2)
    for x in (-3.5,.1,3.8,7.2):
        banc(f.child(x,dalt+.3,z(x,dalt+.3)))
    h = Frame('Passeig de les Palmeres • gent')
    gent(h,[(x,dalt+rng.uniform(.18,1.1),z(x,dalt+.5),rng.choice((1,2,2,3))) for x in (-6.9,-5.9,-5.1,-3.9,-3.1,-2.2,-1.3,-.3,.6,1.5,2.4,3.3,4.2,5.1,5.9,6.9,7.7,8.6,9.4,10.8)],rng,.34)
    f = Frame('Jardins • fanals')
    for x,d in ((7.25,-1.95),(8.2,.55),(10.6,1.95),(13.9,2.7),(18.2,3.),(9.2,-5.65),(15.6,-4.2),(22.4,-3.6),(-8.15,-3.1),(-8.75,-.5),(-4.4,-6.2),(2.2,-6.2)):
        fanal(f.child(x,d,z(x,d)),.9,3.4,True,1)
    h = Frame('Jardins • gent')
    for line,_ in camins:
        for (a,b_),(c,e) in zip(line,line[1:]):
            if rng.random() < .75:
                k = rng.random()
                x, d = a+(c-a)*k, b_+(e-b_)*k
                gent(h,[(x,d,z(x,d),rng.choice((1,2)))],rng,.33)


# --- The cliff on the left, the balcony and the new town ------------------------------------------------------

def balcada(rng):
    """The long iron railing on the edge of the cliff, strollers, the admiral on his column and the first palms of the Rambla."""
    f = Frame('Balcó del Mediterrani')
    line = []
    x = -27.3
    while x < -8.05:
        d = float(serp(x))+.16
        line.append((x,d,terreny(x,d)-.01))
        x += .62
    barana(f,line,.27,.1)
    for x in (-26.,-22.6,-19.2,-15.8,-12.4,-9.3):
        d = float(serp(x))+.75
        fanal(f.child(x,d,terreny(x,d)),1.,3.)
    h = Frame('Balcó • gent')
    for x in np.arange(-26.6,-8.6,.72).tolist():
        d = float(serp(x))+rng.uniform(.28,1.5)
        if rng.random() < .8:
            gent(h,[(x,d,terreny(x,d),rng.choice((1,1,2,3)))],rng,.34)
    for x in (-24.,-17.4,-11.):                                              # floods that graze the rock
        d = float(serp(x))-2.6
        h.light('Penya',(x,d,terreny(x,d)+.35),13.,.3,'ffbf7e',(x+.6,d+2.,1.2))
    # Roger de Llúria on his pedestal, seen from the sea.
    x, d = -13.4,2.6
    m = Frame('Roger de Llúria',x,d,terreny(x,d))
    torn(m,[(-.1,.62),(.08,.62),(.08,.5),(.18,.5)],'Pedra tosca',8)
    torn(m,[(.18,.3),(.26,.26),(.95,.21),(1.,.29),(1.06,.29)],'Carreu clar',8)
    for s in (-1,1):
        m.tube((s*.05,0.,1.06),(s*.04,0.,1.3),.035,'Bronze',.045,n=5)
    m.tube((0.,0.,1.28),(0.,0.,1.5),.07,'Bronze',.09,n=7)
    m.lump(0.,0.,1.585,.045,.045,.055,'Bronze',n=7)
    m.tube((.09,0.,1.46),(.2,-.1,1.28),.026,'Bronze',n=5)
    m.tube((-.09,0.,1.46),(-.26,-.12,1.5),.026,'Bronze',n=5)
    m.tube((.12,-.06,1.02),(.19,-.11,1.36),.012,'Bronze',n=4)
    m.light('Llúria',(-.5,-.9,.2),6.,.15,'ffcf96',(0.,0.,1.2))
    # Round flower beds, benches towards the sea and a café below the hotel.
    p = Frame('Terrace flowers • places')
    k = Frame('Balcó • mobiliari')
    for x,d,r in ((-10.6,1.9,.5),(-16.6,1.7,.52),(-18.6,1.5,.42),(-20.9,1.8,.52),(-24.,1.6,.48),(-20.2,3.7,.7),(-24.9,3.6,.7)):
        z = terreny(x,d)
        torn(k,[(z-.1,r+.06),(z+.07,r+.06),(z+.07,r-.02)],'Pedra tosca',12,tapa=False,x=x,d=d)
        torn(k,[(z+.0,r),(z+.05,r)],'Terra',12,x=x,d=d)
        for i in range(int(46*r)):
            a, q = 2.39996*i, r*sqrt((i+.5)/int(46*r))*.92
            p.lump(x+q*cos(a),d+q*sin(a),z+.09,.075,.075,.06,'Flor %d'%((i%3) if q > .6*r else 3) if i%3 else 'Arbust %d'%rng.randint(2,4),rng,n=5,bands=2)
    for x in (-25.2,-22.1,-19.7,-17.9,-14.6,-11.4,-10.):
        d = float(serp(x))+.62
        banc(k.child(x,d,terreny(x,d),180.))
        if rng.random() < .8:
            assegut(h.child(x+rng.uniform(-.12,.12),d-.02,terreny(x,d)),rng,.34,.1)
    for i,(x,d) in enumerate(((-12.6,4.35),(-11.55,4.6),(-10.5,4.65),(-9.45,4.4),(-12.1,3.75),(-11.,3.95),(-9.9,3.85))):
        g = k.child(x,d,terreny(x,d))
        para_sol(g,.4,('Vermell','Lona')[i%2],'Lona',.62)
        taula(g,rng,4,'Blau')
    gent(h,[(x,d,terreny(x,d),rng.choice((1,2,2,3))) for x,d in ((-14.6,4.9),(-15.2,6.6),(-15.8,8.4),(-15.1,3.3),(-17.6,3.9),(-19.,3.2),(-21.6,3.9),(-23.,3.1),(-26.,3.4),(-9.,2.9),(-16.2,10.2),(-12.3,2.9))],rng,.34)
    t = Frame('Rambla Nova • troncs')
    for i in range(7):                                                     # two rows of planes up the avenue
        for s in (-1,1):
            a, b = -14.9-.31*1.35*i+s*.62, 3.6+1.35*i
            arbre(t.child(a,b,terreny(a,b)),'Summer leaves • plàtans','Plàtan',1.05,.46,rng,5)
    for x,d,alt in ((-10.6,1.9,1.7),(-11.9,1.6,1.55),(-16.6,1.7,1.7),(-18.6,1.5,1.5),(-20.9,1.8,1.7),(-24.,1.6,1.6)):
        palmera(t.child(x,d,terreny(x,d),rng.uniform(0.,360.)),alt,rng)


def bloc_de_pisos(f, w, l, plantes, rng, mur, *, alt=.36, tendal=None, tipus=0):
    """A block of flats with balconies on the side of the sea."""
    h = .5+alt*plantes
    prisma(f,rect(w,l),-.7,h,mur,'Terrat')
    n = max(2,round(w/.52))
    b = w/n
    for j in range(n):
        x = w*((j+.5)/n-.5)
        panell(f,x,-.008,.2,.8*b,.34,'Vidre %d'%rng.choice((3,5,5)))
        if tendal and rng.random() < .8:
            f.face([(x-.42*b,-.2,.34),(x+.42*b,-.2,.34),(x+.42*b,0.,.45),(x-.42*b,0.,.45)],tendal)
    for i in range(plantes):
        z = .5+alt*i
        if tipus == 0:                                                      # terraces right across
            f.box(0.,-.11,z,w+.02,.24,.03,'Formigó blanc')
            f.box(0.,-.225,z+.085,w+.02,.014,.13,'Formigó blanc' if rng.random() < .15 else 'Gris clar')
            for j in range(n):
                x = w*((j+.5)/n-.5)
                panell(f,x,-.008,z+.17,.76*b,.27,vidre(rng))
                if rng.random() < .3:
                    f.face([(x-.42*b,-.23,z+.22),(x+.42*b,-.23,z+.22),(x+.42*b,-.01,z+.33),(x-.42*b,-.01,z+.33)],rng.choice(('Lona','Lona crua','Verd fosc','Taronja','Blau')))
            for j in range(n+1):
                f.box(w*(j/n-.5)*.995,-.1,z+.17,.03,.2,alt,mur)
        else:                                                               # windows and small balconies of 1900
            for j in range(n):
                x = w*((j+.5)/n-.5)
                panell(f,x,-.007,z+.17,.21,.31,'Marc')
                panell(f,x,-.013,z+.165,.155,.28,vidre(rng))
                if (i+j)%2 or tipus == 2:
                    balco(f,x,z+.0,min(.36,.8*b),rng,0.,.11,.3)
            f.box(0.,-.015,z-.024,w,.04,.034,'Marc de pedra')
    f.box(0.,l*.5,h+.05,w+.08,l+.08,.06,'Formigó blanc' if tipus == 0 else 'Marc de pedra')
    if rng.random() < .6:
        f.box(rng.uniform(-.2,.2)*w,l*.55,h+.24,.5,.5,.34,mur)
    for _ in range(2):
        f.box(rng.uniform(-.4,.4)*w,l*rng.uniform(.3,.8),h+.15,.16,.13,.14,'Gris clar')
    return h


def ciutat_nova(rng):
    """The white crescent of the hotel above the gardens, blocks on both sides of the Rambla."""
    f = Frame('Hotel')
    x, d = -10.9,6.
    z = terreny(x,d-.4)
    n, R = 11, 5.2                                                          # the crescent opens towards the sea
    pt = lambda i,r=0.: (x+(R+r)*sin(radians(-25.+50.*i/n)),d-R+(R+r)*cos(radians(-25.+50.*i/n)))
    alt = .37
    for i in range(n):
        p, q = pt(i), pt(i+1)
        l = hypot(q[0]-p[0],q[1]-p[1])
        g = f.child((p[0]+q[0])*.5,(p[1]+q[1])*.5,z,degrees(atan2(q[1]-p[1],q[0]-p[0])))
        prisma(g,[(-l*.5,0.),(l*.5,0.),(l*.6,1.05),(-l*.6,1.05)],-.8,.44+alt*5,'Formigó blanc','Terrat')
        panell(g,0.,-.008,.2,.86*l,.32,'Vidre 5')
        for k in range(5):
            y = .44+alt*k+.003*(i%2)
            g.box(0.,-.12,y,l+.03,.27,.03,'Formigó blanc')
            g.box(0.,-.25,y+.085,l+.03,.014,.13,'Gris clar')
            panell(g,0.,-.008,y+.17,.8*l,.27,vidre(rng))
            g.box(-l*.5,-.12,y+.18,.03,.24,alt,'Formigó blanc')
        a, b, c, e = pt(i,-.3), pt(i+1,-.3), pt(i+1,1.1), pt(i,1.1)
        top = z+.44+alt*5
        f.p(0.,0.,0.)
        h = Frame('Hotel')
        h.face([(*a,top+.06),(*b,top+.06),(*c,top+.06),(*e,top+.06)],'Formigó blanc')
        h.face([(*a,top-.0),(*b,top-.0),(*b,top+.06),(*a,top+.06)],'Formigó blanc')
        h.face([(*b,top-.0),(*a,top-.0),(*pt(i,0.),top-.0),(*pt(i+1,0.),top-.0)],'Formigó blanc')
    b = Frame('Rambla Nova')
    for x,d,w,l,p,mur,tipus,turn in ((-13.15,7.3,1.9,1.6,5,'Arrebossat crema',1,0.),(-12.9,9.6,1.7,1.5,5,'Arrebossat rosa',2,0.),(-10.7,9.5,2.1,1.5,5,'Arrebossat blanc',0,3.),(-13.6,12.2,2.2,1.5,4,'Arrebossat sorra',0,0.),(-11.,12.3,2.2,1.5,3,'Arrebossat ocre',1,2.),
            (-18.3,5.6,2.3,1.7,5,'Arrebossat blanc',0,-3.),(-18.9,8.2,2.,1.6,6,'Arrebossat rosa',1,0.),(-19.4,11.,2.2,1.6,5,'Arrebossat crema',0,0.),(-21.1,5.4,2.1,1.7,6,'Arrebossat sorra',2,-4.),(-23.6,5.6,2.3,1.7,5,'Arrebossat blanc',0,-3.),(-21.9,8.6,2.4,1.6,5,'Arrebossat ocre',0,0.),
            (-25.,9.,2.4,1.6,6,'Arrebossat blanc',0,0.),(-22.4,12.,2.4,1.6,4,'Arrebossat gris',0,0.),(-26.2,5.8,2.2,1.7,6,'Arrebossat crema',1,-3.),(-15.9,14.6,2.3,1.5,3,'Arrebossat crema',0,0.),(-13.4,15.4,2.2,1.5,3,'Arrebossat blanc',0,0.),(-10.6,15.2,2.1,1.5,2,'Arrebossat rosa',1,0.),
            (-18.9,14.4,2.2,1.5,4,'Arrebossat sorra',0,0.),(-25.4,12.9,2.4,1.6,5,'Arrebossat rosa',0,0.),(-22.,15.6,2.4,1.6,4,'Arrebossat blanc',0,0.),(-26.,16.6,2.3,1.6,4,'Arrebossat crema',0,0.),(-16.4,18.,2.3,1.5,3,'Arrebossat blanc',0,0.),(-12.9,18.4,2.2,1.5,2,'Arrebossat ocre',0,0.),(-19.6,18.4,2.2,1.5,3,'Arrebossat crema',0,0.),(-23.4,19.2,2.2,1.5,3,'Arrebossat blanc',0,0.)):
        z = min(terreny(x+u*w*.5,d+v*l) for u in (-1,1) for v in (0,1))
        bloc_de_pisos(b.child(x,d,z,turn),w,l,p,rng,mur,tendal=rng.choice(('Vermell','Verd fosc','Lona','Blau')),tipus=tipus)


# --- The harbour, moved in ------------------------------------------------------------------------------------------

MOLL = -10.4,-1.68                                   # the front edge and the height of the quay


def al_costat(line):
    """Unit vectors to the left of a polyline at each of its points, lengthened at the bends."""
    s = [(-(q[1]-p[1])/hypot(q[0]-p[0],q[1]-p[1]),(q[0]-p[0])/hypot(q[0]-p[0],q[1]-p[1])) for p,q in zip(line,line[1:])]
    out = []
    for i in range(len(line)):
        a, b = s[max(0,i-1)], s[min(len(s)-1,i)]
        k = 2./((a[0]+b[0])**2+(a[1]+b[1])**2)
        out.append(((a[0]+b[0])*k,(a[1]+b[1])*k))
    return out


def dic(f, line, w, z0, z1, mat, fora=0., tapa=None):
    """A wall of constant width along a polyline without gaps at the bends. fora shifts it to the left."""
    n = al_costat(line)
    left, right = [[(x+u*(fora+s*w*.5),d+v*(fora+s*w*.5)) for (x,d),(u,v) in zip(line,n)] for s in (1,-1)]
    for i in range(len(line)-1):
        a, b, c, e = right[i], right[i+1], left[i+1], left[i]
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
        f.face([(*c,z0),(*e,z0),(*e,z1),(*c,z1)],mat)
        f.face([(*a,z1),(*b,z1),(*c,z1),(*e,z1)],tapa or mat)
    f.face([(*left[0],z0),(*right[0],z0),(*right[0],z1),(*left[0],z1)],mat)
    f.face([(*right[-1],z0),(*left[-1],z0),(*left[-1],z1),(*right[-1],z1)],mat)


def escullera(f, line, rng, files, pas=.4):
    """Boulders along a mole in courses given as (offset to the left, height of their middle, size)."""
    n = al_costat(line)
    for i in range(len(line)-1):
        (x0,d0), (x1,d1), (a0,b0), (a1,b1) = line[i], line[i+1], n[i], n[i+1]
        for o,z,mida in files:
            k = max(1,round(hypot(x1-x0,d1-d0)/(pas*mida/.27)))
            for j in range(k):
                t, w = (j+rng.uniform(.2,.8))/k, o+rng.uniform(-.09,.09)
                s = mida*rng.uniform(.78,1.2)
                f.lump(x0+(x1-x0)*t+w*(a0+(a1-a0)*t),d0+(d1-d0)*t+w*(b0+(b1-b0)*t),MAR+z+rng.uniform(-.05,.05),s*1.12,s,s*.82,rng.choice(('Pedra tosca','Roca','Formigó')),rng,n=6)


def grua(f, h, gir, mat='Blau de grua'):
    """A harbour crane on a portal with a raised jib."""
    for u in (-.34,.34):
        for v in (-.3,.3):
            f.tube((u,v,0.),(u*.72,v*.72,.42*h),.035,mat,n=5)
    f.box(0.,0.,.42*h,.66,.6,.05,mat)
    for u in (-.33,.33):
        f.box(u,0.,.14*h,.03,.6,.035,mat)
    g = f.child(0.,0.,.44*h,gir)
    torn(g,[(0.,.2),(.08,.2)],'Gris',9)
    g.box(-.06,0.,.23,.52,.36,.3,mat)
    panell(g.child(.2,0.,0.,90.),0.,-.004,.26,.24,.13,'Vidre 3')
    g.box(-.36,0.,.2,.18,.38,.2,'Gris')
    top = (.95*h*.62,0.,.5*h)
    for s in (-1,1):
        g.tube((.12,s*.13,.32),(top[0],s*.03,top[2]),.018,mat,n=4)
        g.tube((-.1,s*.12,.36),(.02,s*.03,.4*h),.016,mat,n=4)
    m = 7
    for i in range(m):
        a, b = i/m, (i+1)/m
        P = lambda t,s: (.12+(top[0]-.12)*t,s*(.13-.1*t),.32+(top[2]-.32)*t)
        g.tube(P(a,-1 if i%2 else 1),P(b,1 if i%2 else -1),.01,mat,n=3)
    g.tube((.02,0.,.4*h),(top[0]*.72,0.,.32+(top[2]-.32)*.72),.008,'Ferro',n=3)
    g.tube((top[0],0.,top[2]),(top[0],0.,-.2*h),.007,'Ferro',n=3)
    g.box(top[0],0.,-.22*h,.06,.06,.08,'Negre')
    g.lump(top[0],0.,top[2]+.04,.028,.028,.03,'Balisa vermella',n=5,bands=2)


def ferri(x, d, rumb, l, rng):
    """A white ferry with a blue line, moored at the quay."""
    f = Frame('Ferri',x,d,MAR,rumb)
    b = .175*l
    pell = buc(f,l,b,((-.5,.9,.1),(-.35,1.,.1),(0.,1.,.1),(.2,.96,.105),(.34,.72,.114),(.43,.4,.124),(.49,.1,.134),(.512,.02,.137)),((.16,'Blau marí'),(.5,'Blanc'),(.62,'Blau'),(1.,'Blanc')),'Gris clar',calat=.03)
    for i in range(17):
        for s in (-1,1):
            u = -.42+.043*i
            f.face([pell(a,q,s,.01) for a,q in ((u,.74),(u+.02,.74),(u+.02,.88),(u,.88))][::-s],'Vidre %d'%rng.choice((2,3,5)))
    for k,(u0,u1,w,z0,z1) in enumerate(((-.44,.3,.076,.1,.132),(-.4,.27,.07,.132,.162),(-.33,.24,.062,.162,.19))):
        f.box((u0+u1)*.5*l,0.,(z0+z1)*.5*l,(u1-u0)*l,2*w*l,(z1-z0)*l,'Blanc')
        f.box((u0+u1)*.5*l,0.,z1*l,(u1-u0+.02)*l,2*(w+.006)*l,.006*l,'Blanc')
        n = 26-3*k
        for i in range(n):
            u = u0+(u1-u0)*(i+.5)/n
            for s in (-1,1):
                g = f.child(u*l,s*w*l,0.,90.+90.*s)
                panell(g,0.,-.006,(z0+.018)*l,.62*(u1-u0)*l/n,.013*l,'Vidre %d'%rng.choice((2,3,3,5)))
    f.box(.2*l,0.,.206*l,.09*l,.12*l,.03*l,'Blanc')
    panell(f.child(.246*l,0.,0.,90.),0.,-.006,.209*l,.11*l,.012*l,'Vidre fosc')
    for s in (-1,1):
        panell(f.child(.2*l,s*.06*l,0.,90.+90.*s),0.,-.006,.209*l,.08*l,.012*l,'Vidre fosc')
        for i in range(4):
            f.lump((-.2+.08*i)*l,s*.069*l,.176*l,.026*l,.01*l,.011*l,'Taronja',n=6)
    for s in (-1,1):
        prisma(f,[(-.27*l,s*.03*l-.012*l),(-.2*l,s*.03*l-.012*l),(-.2*l,s*.03*l+.012*l),(-.27*l,s*.03*l+.012*l)],.19*l,.25*l,'Blau','Negre')
    f.tube((.15*l,0.,.22*l),(.14*l,0.,.3*l),.004*l,'Blanc',n=4)
    f.tube((.44*l,0.,.125*l),(.44*l,0.,.17*l),.003*l,'Blanc',n=4)
    f.light('Ferri',(-.45*l,-.16*l,.2*l),15.,.3,'ffdca8',(-.2*l,-.05*l,.1*l))
    f.light('Ferri',(.3*l,-.2*l,.2*l),15.,.3,'ffdca8',(.1*l,-.05*l,.1*l))


def port(rng):
    """The quay below the cliff with cranes and sheds, the ferry, fishing boats, and the long mole with its lighthouse."""
    d0, z = MOLL
    f = Frame('Moll')
    x0, x1 = -29.,-12.4
    f.face([(x0,d0,-2.9),(x1,d0,-2.9),(x1,d0,z),(x0,d0,z)],'Formigó')
    f.face([(x1,d0,-2.9),(x1,DIC,-2.9),(x1,DIC,z),(x1,d0,z)],'Formigó')
    n = 16
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        f.face([(a,d0,z),(b,d0,z),(b,DIC,z),(a,DIC,z)],'Paviment')
    f.box((x0+x1)*.5,d0+.05,z+.02,x1-x0,.12,.06,'Pedra tosca')
    for i in range(15):
        x = x0+1.+1.1*i
        torn(f,[(z-.02,.05),(z+.08,.04),(z+.09,.06),(z+.12,.06)],'Ferro',6,x=x,d=d0+.13)
    g = Frame('Grues')
    for x,h,a in ((-15.2,3.1,150.),(-18.6,3.5,28.),(-22.6,3.2,160.),(-25.6,3.4,20.)):
        grua(g.child(x,d0+.75,z),h,a)
    for x in (-15.4,-20.4,-25.):
        f.light('Moll',(x,d0+.5,z+2.1),13.,.3,'ffdca8',(x+.3,d0+1.,z))
    t = Frame('Tinglados')
    for x,w in ((-13.9,1.7),(-16.9,2.2),(-20.6,2.4),(-24.1,2.3)):
        c = t.child(x,DIC-.72,z)
        prisma(c,rect(w,.62),-.1,.42,'Arrebossat crema')
        dues_aigues(c,w,.62,.42,.5,'Teula vella','Arrebossat crema',.05)
        for i in range(4):
            arc(c,w*((i+.5)/4-.5),.0,.24,.18,('Porta verda','Vidre 5')[i%2],0.,6,'Marc de pedra',.03)
    c = Frame('Contenidors')
    for i in range(16):
        x = -26.6+.0*i+.42*(i%8)*2.
        c.box(x,d0+.42+.0*(i//8),z+.11+.2*(i//8),.72,.24,.195,rng.choice(('Blau','Vermell fosc','Taronja','Verd fosc','Gris clar')))
    ferri(-17.9,d0-1.1,3.,7.9,rng)
    # The mole: a walk with a parapet towards the open sea, concrete blocks and rocks outside.
    m = Frame('Dic de Llevant')
    dic(m,moll,1.2,MAR-.5,MAR+.62,'Formigó')
    dic(m,moll,.18,MAR+.5,MAR+1.02,'Formigó blanc',.5)
    r = Frame('Escullera')
    escullera(r,moll,rng,((.78,.4,.26),(1.06,.2,.29),(1.36,-.02,.28)))
    for i in range(1,len(moll)-1):
        fanal(m.child(moll[i][0],moll[i][1],MAR+.62),.95,3.,i < 4,1)
    p = Frame('Dic • gent')
    for (a,b),(c_,e) in zip(moll[:5],moll[1:]):
        for _ in range(3):
            t_ = rng.random()
            persona(p.child(a+(c_-a)*t_-.15,b+(e-b)*t_,MAR+.62,rng.uniform(0.,360.)),rng,.35)
    # The old iron lighthouse on piles, a white house on stilts with a lantern.
    x, d = moll[3][0]-.35,moll[3][1]+.1
    f = Frame('Far',x,d,MAR+.62,-20.)
    torn(f,[(-.4,1.),(.1,.98)],'Formigó',10)
    for i in range(8):
        a = tau*(i+.5)/8
        f.tube((.82*cos(a),.82*sin(a),.08),(.56*cos(a),.56*sin(a),.98),.032,'Ferro',n=5)
        b = tau*(i+1.5)/8
        f.tube((.82*cos(a),.82*sin(a),.1),(.56*cos(b),.56*sin(b),.96),.012,'Ferro',n=3)
        f.tube((.69*cos(a),.69*sin(a),.53),(.69*cos(b),.69*sin(b),.53),.016,'Ferro',n=4)
    torn(f,[(.96,.78),(1.02,.78)],'Fusta',12)
    torn(f,[(1.02,.55),(1.62,.52)],'Blanc',8)
    torn(f,[(1.6,.62),(1.66,.62),(1.86,.24)],'Zenc',8)
    ring = [(.76*cos(tau*i/12),.76*sin(tau*i/12)) for i in range(13)]
    f.line([(a,b,1.22) for a,b in ring],.012,'Ferro',n=3)
    for a,b in ring[:-1]:
        f.tube((a,b,1.),(a,b,1.22),.01,'Ferro',n=3)
    for i in range(8):
        panell(f.child(0.,0.,0.,45.*i),0.,-.52,1.3,.15,.28,'Vidre 5' if i%2 else 'Porta verda')
    torn(f,[(1.84,.2),(2.26,.18)],'Blanc',8)
    torn(f,[(2.26,.3),(2.3,.3)],'Zenc',10)
    torn(f,[(2.3,.15),(2.56,.15)],'Llum de barca',8)
    for i in range(8):
        a = tau*i/8
        f.tube((.165*cos(a),.165*sin(a),2.3),(.165*cos(a),.165*sin(a),2.57),.008,'Ferro',n=3)
    torn(f,[(2.56,.2),(2.6,.19),(2.74,.04),(2.86,.01)],'Zenc',10)
    f.light('Far',(-.2,-.75,2.45),11.,.15,'ffe0a0',(0.,0.,1.2))
    g = Frame('Port • barques')
    for x,d,a,l,tone in ((-13.05,-11.6,96.,1.7,'Blau'),(-14.7,-14.1,16.,2.2,'Verd fosc'),(-17.6,-15.6,200.,2.4,'Vermell fosc'),(-21.6,-16.4,15.,2.4,'Blau'),(-25.4,-14.2,190.,2.8,'Blau marí'),(-24.4,-19.2,170.,2.2,'Blanc')):
        arrossegador(g.child(x,d,MAR,a),l,tone,rng)


# --- The rocky point on the right ------------------------------------------------------------------------

ROQUISSAR = [(4.7,-21.1),(6.3,-22.),(9.1,-21.2),(12.6,-19.7),(16.6,-18.6),(21.,-18.4),(26.,-17.4),(34.,-16.6),(34.,-8.3),(13.3,-8.3),(13.5,-11.2),(14.,-13.4),(12.3,-15.6),(9.3,-17.6),(6.7,-19.3),(5.,-20.2)]


def fora_de(X, D, line):
    """Signed distance of points from a closed outline, negative inside."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    best, dins = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(c,e) in zip(line,line[1:]+line[:1]):
        u, v = c-a, e-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
        if e != b:
            dins ^= ((b > D) != (e > D)) & (X < (c-a)*(D-b)/(e-b)+a)
    return np.where(dins,-best,best)


def punta_fora(X, D):
    """How far points lie outside the waterline of the point."""
    return fora_de(X,D,ROQUISSAR)+.34*bd._fractal(.55*np.asarray(X,float),.55*np.asarray(D,float),61,4)


FORTI = 16.4,-12.6                                   # the little fort on the point


def roca_alta(X, D):
    """Height of the point: ledges near the water, a rounded top on the right."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    dins = -punta_fora(X,D)
    h = .5*(1.-np.exp(-np.maximum(dins,0.)/.7))+1.25*suaus((X-11.5)/4.5)*suaus((dins-.7)/2.2)
    pas = .42
    k = h/pas+.8*bd._fractal(.5*X+.3*D,.9*D-.35*X,73,3)                        # tilted beds that break off in steps
    esglao = (np.floor(k)+suaus((k-np.floor(k)-.55)/.45))*pas
    z = MAR+np.where(dins > 0.,.45*h+.55*np.maximum(esglao,.02),.7*dins)
    z = z+.1*bd._fractal(1.3*X,1.3*D,71,3)*np.clip(dins/.3,0.,1.)
    esquerda = np.abs(bd._fractal(.9*X-.5*D,.45*D+.3*X,77,3))                   # clefts
    z = z-.16*(1.-suaus(esquerda/.05))*np.clip(dins/.5,0.,1.)
    pla_ = suaus((2.1-np.hypot(X-FORTI[0],D-FORTI[1]))/.7)
    z = z+(MAR+1.72-z)*pla_
    via = suaus((D+9.7)/1.3)                                                # level ground beside the railway
    return z+(np.maximum(z,VIA-.35)-z)*via


def punta(rng):
    """Sandstone in ledges, pools, a few bushes, anglers at the tip."""
    material_de_terra('Pedra de la punta','d9b27a','a37c4c',(('Molla',(3.,3.,3.),'5d4b36','7d6749'), ('Verdet',(2.6,2.6,2.6),'6c7a3c','94a052'), ('Esquerda',(1.1,1.1,9.),'8e6b42','c69a62',(.42,.6),4.), ('Clivella',(.8,.8,15.),'6f4e2e','d3a96f',(.34,.47),5.)))
    xs, ds = np.arange(4.,27.8,.17), np.arange(-22.8,-8.25,.17)
    ds = np.append(ds,-8.3)
    ds.sort()
    X, D = np.meshgrid(xs,ds,indexing='ij')
    fora = punta_fora(X,D)
    Z = roca_alta(X,D)
    use = fora < .42
    keep = use[1:,1:]&use[:-1,1:]&use[1:,:-1]&use[:-1,:-1]
    alt, dins_ = Z-MAR, -fora
    a, b = [bd._fractal(1.2*X+5.*k,1.2*D,140+k,3) for k in range(2)]
    dur = np.clip(-fora/.5,0.,1.)*np.clip((-9.4-D)/.8,0.,1.)
    malla('Outer skerry',X+.34*dur*a,D+.34*dur*b,Z,keep,'Pedra de la punta',dict(Molla=1.-suaus((alt-.05)/.2),Verdet=suaus((alt-.85)/.5)*suaus((bd._fractal(.9*X,.9*D,83,4)+.1)/.25),Esquerda=.75*suaus((bd._fractal(.7*X,.7*D,91,3)+.25)/.3),Clivella=.7*suaus((dins_-.15)/.3)),.93)
    g = Frame('Punta • blocs')
    n = 0
    while n < 70:
        x, d = rng.uniform(4.3,26.), rng.uniform(-22.6,-11.)
        f = float(punta_fora(x,d))
        if -.35 < f < .5:
            s = rng.uniform(.1,.27)
            g.lump(x,d,max(MAR-.03,float(roca_alta(x,d)))+.1*s,1.2*s,s,.72*s,rng.choice(('Pedra tosca','Roca','Opus')),rng,n=7,bands=3)
            n += 1
    c = Frame('Punta • pescadors')
    for x,d,a in ((5.35,-20.9,-62.),(6.15,-21.25,-20.),(7.5,-21.05,6.),(8.9,-20.4,14.)):
        z = float(roca_alta(x,d))
        q = c.child(x,d,z,a)
        h, pell, roba = .5, rng.choice(pells), rng.choice(('Vermell','Blau','Groc','Verd'))
        for s in (-1,1):
            q.tube((s*.07*h,.02*h,0.),(s*.045*h,0.,.46*h),.04*h,'Blau marí',.058*h,n=5)
            q.tube((s*.11*h,0.,.77*h),(s*.05*h,-.24*h,.6*h),.03*h,roba,n=4)
        q.tube((0.,0.,.44*h),(0.,0.,.81*h),.092*h,roba,.12*h,n=7)
        cap(q,rng,0.,0.,.9*h,h,pell,.6)
        q.tube((0.,-.2*h,.55*h),(0.,-1.55,.98),.0085,'Negre',.004,n=4)
        q.tube((0.,-1.55,.98),(0.,-1.95,-.35),.0022,'Lona',n=3)
        q.box(.22,.05,.07,.13,.1,.14,rng.choice(('Blau','Blanc','Vermell')))
    v = Frame('Jardins • arbustos')
    n = 0
    while n < 34:
        x, d = rng.uniform(13.4,26.5), rng.uniform(-16.4,-8.9)
        if float(punta_fora(x,d)) < -1.2 and hypot(x-FORTI[0],d-FORTI[1]) > 2.:
            mata(v,x,d,float(roca_alta(x,d))-.02,rng.uniform(.16,.28),rng,'Arbust',(1,4))
            n += 1
    t = Frame('Jardins • troncs')
    for x,d,h in ((19.6,-12.2,1.7),(21.1,-13.6,1.9),(22.4,-11.6,1.8),(24.,-13.4,2.),(14.4,-10.2,1.5),(25.3,-11.2,1.7)):
        pi_(t.child(x,d,float(roca_alta(x,d)),rng.uniform(0.,360.)),h,rng)


def forti(rng):
    """A small star of golden stone on the point, with a slim tower in the middle."""
    x, d = FORTI
    f = Frame('Fortí de la Reina',x,d,MAR+1.7,11.)
    a = 1.25
    loop = [(-a,-a),(a,-a),(a,a),(-a,a)]
    prisma(f,loop,-.8,.62,'Muralla','Paviment')
    for (u,v) in loop:                                                      # bastions on the corners
        su, sv = (1 if u > 0 else -1), (1 if v > 0 else -1)
        torn(f,[(-.8,.5),(.6,.42)],'Muralla',8,x=u,d=v)
        torn(f,[(.6,.46),(.68,.46)],'Carreu clar',8,x=u,d=v)
        torn(f,[(.68,.42),(.8,.42)],'Muralla',8,x=u,d=v)
    f.box(0.,-a-.01,.64,2*a,.14,.06,'Carreu clar')
    for p,q in zip(loop,loop[1:]+loop[:1]):
        k = .3/hypot(q[0]-p[0],q[1]-p[1])
        merlets(f,(p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k),(q[0]-(q[0]-p[0])*k,q[1]-(q[1]-p[1])*k),.62,'Muralla',.15,.3,.12)
    arc(f,0.,.02,.3,.26,'Porta',-a,8,'Carreu clar',.07)
    for u in (-.7,.7):
        panell(f,u,-a-.006,.32,.07,.16,'Ombra')
    prisma(f,rect(.9,.8,.1,-.3),.6,1.28,'Arrebossat crema')
    dues_aigues(f,.9,.8,1.28,.45,'Teula vella','Arrebossat crema',.05,.1,-.3)
    finestra(f,-.1,.86,.13,.18,rng,d=-.3)
    finestra(f,.3,.86,.13,.18,rng,d=-.3)
    f.tube((-.6,.4,.6),(-.6,.4,1.95),.014,'Blanc',n=4)
    X, D, Z = mon(f.p(-.6,.4,1.93))
    tricolour('Fortí • bandera',X,D,Z,.4,('f3c32f','c9302c','f3c32f','c9302c','f3c32f','c9302c','f3c32f','c9302c','f3c32f'),-.2)
    f.light('Fortí',(-1.1,-2.4,.1),9.,.2,'ffbf78',(-.2,-1.2,.5))


def llevant(rng):
    """Villas and white blocks among pines behind the point."""
    f = Frame('Llevant')
    for x,d,w,l,p,mur,tipus,turn in ((12.4,6.7,1.9,1.5,2,'Arrebossat blanc',0,3.),(15.2,7.6,2.1,1.5,3,'Arrebossat crema',0,5.),(18.4,7.2,2.2,1.6,4,'Arrebossat blanc',0,4.),(21.6,7.9,2.2,1.6,4,'Arrebossat rosa',0,6.),(24.9,7.4,2.2,1.6,5,'Arrebossat blanc',0,4.),
            (17.2,11.4,2.2,1.6,3,'Arrebossat sorra',0,5.),(20.4,12.2,2.2,1.6,4,'Arrebossat blanc',0,4.),(23.8,11.8,2.2,1.6,4,'Arrebossat crema',0,6.),(18.2,15.8,2.2,1.6,2,'Arrebossat blanc',0,5.),(22.,16.4,2.2,1.6,3,'Arrebossat ocre',0,4.),(25.6,16.,2.2,1.6,3,'Arrebossat blanc',0,4.),(20.,20.,2.2,1.6,2,'Arrebossat crema',0,4.),(24.4,20.2,2.2,1.6,2,'Arrebossat blanc',0,4.)):
        z = min(terreny(x+u*w*.5,d+v*l) for u in (-1,1) for v in (0,1))
        bloc_de_pisos(f.child(x,d,z,turn),w,l,p,rng,mur,tendal=rng.choice(('Lona','Verd fosc','Blau')),tipus=tipus)
    v = Frame('Viles')
    for x,d,w,turn in ((14.3,.2,1.5,8.),(18.8,1.2,1.7,4.),(22.6,-1.6,1.6,10.),(16.2,4.6,1.5,-4.),(20.3,4.4,1.6,5.),(25.4,2.6,1.7,6.),(26.,-3.2,1.5,4.),(19.6,-2.6,1.4,-6.)):
        z = min(terreny(x+u*w*.5,d+t*1.3) for u in (-1,1) for t in (0,1))
        g = v.child(x,d,z,turn)
        casa(g,w,1.25,2,rng,coberta=rng.choice(('quatre','quatre','teula')),mur=rng.choice(('Arrebossat blanc','Arrebossat crema','Arrebossat rosa','Arrebossat blanc')),h0=.46)
        for u in (-.5,.5):
            mata(v,x+u*w,d-.35,terreny(x+u*w,d-.35),.2,rng,'Baladre',(1,4))
    t = Frame('Jardins • troncs')
    for x,d,h in ((11.6,8.3,1.9),(13.9,8.8,2.1),(16.6,9.6,2.),(19.4,9.5,2.1),(22.8,9.9,2.),(15.3,12.2,2.1),(13.2,12.6,2.2),(11.2,11.4,2.),(16.6,14.4,2.),(20.3,14.6,2.1),(24.,14.2,2.),(14.6,16.4,2.1),(12.2,15.2,2.),(16.,18.6,2.),(18.,19.4,2.),(22.4,18.9,2.),(13.4,19.4,2.1),(26.4,18.6,2.)):
        pi_(t.child(x,d,terreny(x,d),rng.uniform(0.,360.)),h,rng)
    for x,d,h in ((9.7,10.9,1.9),(10.4,11.8,2.),(12.1,10.7,1.8),(13.6,12.,2.),(9.4,7.6,1.6),(10.9,8.,1.7)):
        xiprer(t.child(x,d,terreny(x,d)),h,rng)


# --- Behind the town --------------------------------------------------------------------------------------------

camp = bd.City('El Camp de Tarragona',218,near=24.,start=22.8,far=112.,top=HORITZO,level=1.38,turn=.31,shrink=.36,cell=(8.4,6.8),storey=.42,pitch=.34,street=.42,haze=(.04,.34),paint=62.)


def aqueducte(length, baix, dalt, h, *, stone='d8ae72', shade='8a6238'):
    """Two rows of round arches on slender piers. The upper row is longer, the lower fills the bottom of the valley."""
    b = city_parts()
    w = .055*length
    def fila(n, z0, z1, k, g, salt):
        """n bays between z0 and z1 with an opening of k of the bay."""
        l = length*n/dalt
        for i in range(n):
            c = -l/2+l*(i+.5)/n
            r = .5*k*l/n
            line = [(c-r*cos(pi*j/8),salt+r*sin(pi*j/8)) for j in range(9)]
            for y,s in ((-g/2,1),(g/2,-1)):
                def tros(*p):
                    b.face([(a,y,z) for a,z in p][::s],stone)
                tros((c-l/n/2,z0),(c-r,z0),(c-r,z1),(c-l/n/2,z1))
                tros((c+r,z0),(c+l/n/2,z0),(c+l/n/2,z1),(c+r,z1))
                for (p,q),(e,t) in zip(line,line[1:]):
                    tros((p,q),(e,t),(e,z1),(p,z1))
            for (p,q),(e,t) in zip(line,line[1:]):
                b.face([(p,g/2,q),(e,g/2,t),(e,-g/2,t),(p,-g/2,q)],shade)
            b.face([(c-r,-g/2,z0),(c-r,g/2,z0),(c-r,g/2,salt),(c-r,-g/2,salt)],shade)
            b.face([(c+r,g/2,z0),(c+r,-g/2,z0),(c+r,-g/2,salt),(c+r,g/2,salt)],shade)
        for s in (-1,1):
            b.face([(s*l/2,-g/2*s,z0),(s*l/2,g/2*s,z0),(s*l/2,g/2*s,z1),(s*l/2,-g/2*s,z1)],stone)
        b.block(0,0,z1+.012*h,l+.02*length,g*1.25,.03*h,stone)
        return l
    m = .5*h
    pas = length/dalt
    fila(baix,0.,m,.72,w,m-.36*pas-.05*h)
    fila(dalt,m+.03*h,.93*h,.72,.8*w,.93*h-.36*pas-.05*h)
    b.block(0,0,.965*h,length,.86*w,.05*h,stone)
    return b


def horitzo(rng):
    """The mountains of Prades in three layers, white villages, vineyards and hazel groves on the plain, the aqueduct in its pine valley."""
    rock = ('b9ab9c','8d8488')
    bd.mountains('Montsant',[(-31.,1.7),(-26.,2.1),(-21.5,2.44),(-18.5,2.56),(-15.6,2.5),(-13.,2.16),(-10.8,1.7),(-9.,1.36),(-7.4,1.24),(-6.,1.42),(-4.4,1.9),(-2.4,2.36),(-.6,2.52),(1.2,2.4),(3.2,2.02),(5.2,1.6),(7.4,1.34),(9.6,1.44),(12.,1.72),(15.,1.94),(18.,1.8),(21.,1.5),(25.,1.3),(31.,1.1)],226.,HORITZO-.001,haze=.74,sky=.34,rugged=.5,treeline=.5,rock=('aab3c6','8f9ab4'),cover=('7488a0','8c9bab'),seed=21,detail=.5)
    bd.mountains('La Mussara',[(-31.,1.2),(-25.,1.36),(-20.,1.6),(-16.,1.74),(-13.,1.72),(-12.2,1.62),(-10.4,1.12),(-8.4,.94),(-6.4,.98),(-4.8,1.3),(-3.9,1.62),(-1.4,1.7),(1.6,1.68),(2.8,1.6),(3.8,1.24),(5.8,1.04),(8.,1.),(10.4,1.18),(13.,1.34),(16.4,1.2),(21.,1.24),(26.,1.),(31.,.85)],192.,HORITZO-.0005,haze=.4,sky=.13,rugged=.7,treeline=.86,rock=('c4b7ad','838ba0'),cover=('4c6a6e','6f8274'),seed=34,detail=.7)
    bd.hills('Serra de Prades',[(-31.,.72),(-26.,.9),(-21.,.76),(-17.,.98),(-13.4,.88),(-10.,.8),(-7.6,.62),(-5.,.74),(-2.4,.92),(.2,.84),(3.4,.7),(6.4,.62),(8.4,.56),(10.6,.74),(13.4,.66),(17.,.92),(21.,.74),(26.,.86),(31.,.7)],152.,HORITZO,haze=.16,woods=('355841','75875a'),canopy=.12,seed=19,detail=.7,lights=(80,-21.,21.))
    # The aqueduct, moved in from the north.
    x, d = camp.spot(9.7,.4125)
    camp.put(aqueducte(9.6,11,25,2.5),x,d,-.13,name='Aqüeducte de les Ferreres',flood=.55,haze=.1,sink=.12,clear=.9)
    camp.reserve(x-.4,d-3.2,12.,4.6)
    for _ in range(90):
        u, v = rng.uniform(-6.4,6.2), rng.uniform(-6.,2.6)
        if abs(v) > .55:
            camp.tree(x+u,d+v,rng.uniform(.3,.52))
    for u,top,h,turn,cap_ in ((-14.6,.4025,2.2,.3,'b9694a'),(-7.9,.3985,1.8,-.3,'b9694a'),(-4.6,.4,1.7,.4,'b9694a'),(16.4,.4025,2.1,-.4,'b9694a'),(-20.4,.3985,1.8,.5,'b9694a'),(20.8,.398,1.7,.2,'b9694a'),(-11.2,.3955,1.5,.1,'b9694a'),(7.6,.3955,1.5,-.2,'b9694a'),(12.9,.396,1.6,.3,'b9694a'),(-1.4,.396,1.5,.3,'b9694a')):
        camp.put(bd.church(h,1,wall='e8c98e',trim='d9b77c',roof=cap_,cap=cap_,head='pyramid',clock=False),*camp.spot(u,top),turn,name='Campanar',flood=.25)


def classes(x, d):
    r = tria.random()
    if d < 30.:
        return 'quarter' if r < .6 else 'villas'
    if d < 38.:
        return 'villas' if r < .4 else 'copse' if r < .56 else 'field'
    return 'field' if r < .8 else 'copse' if r < .91 else 'villas'


tria = Random(12)


def omple_el_camp():
    camp.fill(kinds=classes,walls=('f7f0e2','f1e3c6','f5dcc0','ebcfa6','f4efe6'),roofs=('c57c55','b86f4c','d08e69','cbb79c'),trees=('3f6138','2f5236','5f7c45','7d9150'),roof=('hip','flat','gable','flat'),floors=(2,2,3),rise=.2,lit=.3,lamps=4,
              cypress=.12,pines=.42,paving='cbb791',lawn='8b9a56',crops=('8fa64a','6d8f45','a9b858','b98f5c','7f9a4c','c9a468','93a857'),slabs=(4,5,6),drape=True)
    camp.stats()


# --- Boats ---------------------------------------------------------------------------------------------

def caseta(f, baix, z0, dalt, z1, mat, tapa=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def loop(line):
        return [(x,-w) for x,w in line]+[(x,w) for x,w in reversed(line)]
    a, b = loop(baix), loop(dalt)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat)
    f.face([(*p,z1) for p in b],tapa or mat)


def vela(f, cantons, bossa, mat, m=9, k=6, costura=None):
    """A bellied sail over four corners (tack, clew, peak, throat). bossa is the draught along each axis."""
    a, b, c, d = [np.array(p,float) for p in cantons]
    v = np.array(bossa,float)
    def at(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    grid = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],mat[(j//2)%2] if isinstance(mat,tuple) else mat)
    if costura:
        for j in range(1,m):
            for i in range(k):
                f.tube(grid[j][i],grid[j][i+1],.006,costura,n=3)
    return at


def deixant(x, d, rumb, l, w, forca):
    solcs.append((x,d,rumb,l,w,forca))


def arrossegador(f, l, to, rng):
    """An inshore fishing boat with its wheelhouse forward, a mast and nets astern."""
    buc(f,l,.35*l,((-.5,.75,.15),(-.38,.92,.14),(-.12,1.,.138),(.12,.95,.15),(.3,.72,.175),(.42,.4,.21),(.52,.03,.25)),((.25,'Vermell fosc'),(.72,to),(.86,'Blanc'),(1.,to)),'Teca',regala='Blanc')
    f.box(.08*l,0.,.24*l,.22*l,.2*l,.22*l,'Blanc')
    f.box(.09*l,0.,.3*l,.212*l,.208*l,.06*l,'Vidre fosc')
    f.box(.08*l,0.,.362*l,.27*l,.24*l,.018*l,to)
    f.tube((-.05*l,0.,.13*l),(-.05*l,0.,.76*l),.012*l,'Blanc',n=4)
    f.tube((-.05*l,0.,.5*l),(-.42*l,0.,.6*l),.009*l,'Blanc',n=4)
    f.lump(-.34*l,0.,.18*l,.09*l,.1*l,.06*l,rng.choice(('Verd fosc','Taronja','Turquesa')),rng,n=7,bands=3)
    f.lump(-.05*l,0.,.78*l,.02*l,.02*l,.02*l,'Llum de barca',n=5,bands=2)


def pati(x, d, rumb, l, rng):
    """A catamaran of the Catalan beaches, without a rudder, under a great white sail with a red band. A child of the sea sits out."""
    f = Frame('Catamarà',x,d,MAR,rumb)
    for s in (-1,1):
        buc(f.child(0.,s*.17*l),l,.1*l,((-.5,.35,.095),(-.38,.8,.088),(-.15,1.,.085),(.15,.95,.088),(.36,.6,.1),(.5,.05,.125)),((.3,'Blanc'),(.62,'Vermell'),(1.,'Blanc')),'Teca',calat=.03,regala='Teca')
    for u in (-.3,-.12,.06,.24):
        f.box(u*l,0.,.1*l,.045*l,.42*l,.014*l,'Teca')
    mx = .1*l
    top = (mx-.05*l,0.,1.24*l)
    f.tube((mx,0.,.1*l),top,.012*l,'Inox',.007*l,n=6)
    v = 1.                                                                # the sail fills to the far side, the crew sits out towards the viewer
    f.tube((mx-.01*l,0.,.21*l),(-.46*l,v*.13*l,.22*l),.009*l,'Inox',n=5)
    # The sail is cut into three cloths so that the band stands out.
    tack, clew, peak, throat = (mx-.014*l,0.,.235*l), (-.45*l,v*.13*l,.24*l), (top[0]-.06*l,v*.012*l,1.21*l), (top[0]-.008*l,0.,1.21*l)
    a, b, c, e = [np.array(p,float) for p in (tack,clew,peak,throat)]
    bossa = np.array((0.,v*.085*l,0.))
    def at(u, t):
        esquena = .07*l*sin(pi*t)*u                                        # the rounded leech
        return tuple(((a*(1-u)+b*u)*(1-t)+(e*(1-u)+c*u)*t+bossa*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)+np.array((-esquena,0.,0.))).tolist())
    m, k = 16, 8
    grid = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        mat = 'Vermell' if j in (4,5) else 'Groc' if j == 6 else 'Lona'
        for i in range(k):
            f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],mat)
    for j in range(1,m,2):
        for i in range(k):
            f.tube(grid[j][i],grid[j][i+1],.005,'Costura',n=3)
    for s in (-1,1):
        f.tube((mx-.03*l,s*.17*l,.1*l),(mx-.03*l,0.,.94*l),.0025*l,'Zenc',n=3)
    f.tube((.46*l,0.,.12*l),(mx-.035*l,0.,.96*l),.0025*l,'Zenc',n=3)
    f.tube((.46*l,-.17*l,.115*l),(.46*l,.17*l,.115*l),.007*l,'Inox',n=4)
    g = f.child(name='Catamarà • gent')
    for u,s,a_,roba in ((-.2,-.17,172.,'Taronja'),(-.05,-.17,186.,'Turquesa')):
        q = g.child(u*l,s*l,.1*l,a_)
        assegut(q,rng,.56,.02,roba,.5,0.)
    f.tube((-.09*l,-.13*l,.17*l),(-.4*l,v*.12*l,.235*l),.004*l,'Vermell',n=3)
    deixant(x,d,rumb,l,.2,.75)


def llum(x, d, rumb, l, rng):
    """A fishing boat of wood with big lamps on her rail, the kind that fishes sardines at night, towing her small lamp boat."""
    f = Frame('Barca de llum',x,d,MAR,rumb)
    pell = buc(f,l,.35*l,((-.5,.6,.18),(-.42,.8,.165),(-.25,.97,.15),(-.02,1.,.15),(.2,.88,.168),(.35,.6,.2),(.45,.28,.236),(.52,.03,.268)),((.1,'Vermell fosc'),(.22,'Blanc'),(.66,'Casc blau'),(.78,'Blanc'),(.9,'Casc blau'),(1.,'Blanc')),'Teca',regala='Blanc')
    caseta(f,[(-.12*l,.09*l),(.12*l,.09*l),(.16*l,.06*l)],.15*l,[(-.11*l,.085*l),(.11*l,.085*l),(.145*l,.055*l)],.35*l,'Blanc')
    f.box(.01*l,0.,.36*l,.33*l,.22*l,.02*l,'Casc blau')
    f.box(.02*l,0.,.376*l,.27*l,.17*l,.014*l,'Blanc')
    for s in (-1,1):
        for u in (-.07,.0,.07):
            panell(f.child(u*l,s*.0882*l,0.,90.+90.*s),0.,-.006,.285*l,.05*l,.065*l,'Vidre 5' if u else 'Vidre 3')
    k = f.child(.155*l,0.,0.,90.)
    for i in (-1,1):
        panell(k,i*.027*l,-.008,.29*l,.045*l,.065*l,'Vidre 5')
    # Mast, boom and the row of lamps on both rails.
    f.tube((-.02*l,0.,.37*l),(-.03*l,0.,.86*l),.014*l,'Fusta',.009*l,n=6)
    f.tube((-.02*l,0.,.44*l),(-.42*l,0.,.7*l),.009*l,'Fusta',n=5)
    for u,z in ((.51,.27),(-.48,.24)):
        f.tube((-.03*l,0.,.84*l),(u*l,0.,z*l),.0028*l,'Zenc',n=3)
    for s in (-1,1):
        line = [(u*l,s*w*l,.42*l) for u,w in ((-.44,.12),(-.25,.165),(-.02,.17),(.2,.15),(.34,.1))]
        f.line(line,.0065*l,'Inox',n=4)
        for (u,w,_),u0 in zip(line,(-.44,-.25,-.02,.2,.34)):
            f.tube(pell(u0,1.,s),(u,w,.42*l),.006*l,'Inox',n=4)
        for i in range(6):
            u = -.4+.135*i
            w = float(np.interp(u,(-.44,-.25,-.02,.2,.34),(.12,.165,.17,.15,.1)))
            f.lump(u*l,s*w*l,.392*l,.026*l,.026*l,.032*l,'Llum de barca',n=8,bands=4)
            torn(f,[(.414*l,.03*l),(.422*l,.034*l),(.437*l,.012*l)],'Zenc',8,x=u*l,d=s*w*l)
    f.lump(-.34*l,.02*l,.215*l,.1*l,.11*l,.06*l,'Granat',rng,n=9,bands=4)
    for i in range(7):
        a = i*.9
        f.lump(-.34*l+.09*l*cos(a),.02*l+.09*l*sin(a),.25*l,.016*l,.016*l,.016*l,'Suro',n=6,bands=2)
    for i in range(5):
        f.box((.23+.035*(i%3))*l,(-.05+.085*(i//3))*l,.2*l+.012*l*(i%2),.033*l,.06*l,.035*l,('Blau','Taronja','Blanc')[i%3])
    for i in range(5):
        for s in (-1,1):
            f.lump(*pell(-.34+.15*i,.66,s,.02),.021*l,.013*l,.021*l,'Goma',n=7)
    g = f.child(name='Barca de llum • gent')
    persona(g.child(-.18*l,-.08*l,.155*l,20.),rng,.44)
    persona(g.child(.28*l,.03*l,.175*l,70.),rng,.44)
    persona(g.child(-.26*l,.09*l,.155*l,-130.),rng,.44)
    for u,s in ((-.25,-1.),(.1,-1.)):
        f.light('Barca de llum',(u*l,s*.34*l,.34*l),7.,.14,'ffe0a4',(u*l,0.,.12*l))
    deixant(x,d,rumb,l,.17,.95)
    # The lamp boat on her line.
    t = radians(rumb)
    q = 1.28*l
    x1, d1 = x-q*cos(t)+.25*sin(t), d-q*sin(t)-.25*cos(t)
    b, m = Frame('Barca de llum • bot',x1,d1,MAR,rumb+3.), .5*l
    buc(b,m,.4*m,((-.5,.7,.2),(-.3,.95,.18),(0.,1.,.18),(.25,.8,.2),(.4,.45,.24),(.51,.04,.29)),((.4,'Casc blau'),(1.,'Blanc')),'Teca',regala='Casc blau')
    b.tube((-.05*m,0.,.1*m),(-.05*m,0.,.62*m),.02*m,'Inox',n=5)
    for s in (-1,1):
        b.tube((-.05*m,0.,.6*m),(-.05*m,s*.17*m,.6*m),.015*m,'Inox',n=4)
        b.lump(-.05*m,s*.17*m,.52*m,.07*m,.07*m,.085*m,'Llum de barca',n=9,bands=5)
        torn(b,[(.58*m,.08*m),(.6*m,.09*m),(.64*m,.03*m)],'Zenc',8,x=-.05*m,d=s*.17*m)
    b.light('Barca de llum',(-.05*m,-.42*m,.5*m),6.,.14,'ffe0a4',(0.,0.,.1*m))
    p, e = f.p(-.5*l,0.,.2*l), b.p(.48*m,0.,.26*m)
    Frame('Barca de llum').tube(mon(p),mon(e),.008,'Lona',n=3)
    deixant(x1,d1,rumb,m,.2,.55)


def llatina(x, d, rumb, l, rng):
    """A boat of the old sort under one lateen sail."""
    f = Frame('Vela llatina',x,d,MAR,rumb)
    buc(f,l,.33*l,((-.5,.4,.18),(-.4,.7,.15),(-.2,.95,.13),(0.,1.,.128),(.2,.88,.14),(.36,.56,.17),(.46,.24,.2),(.52,.03,.235)),((.2,'Vermell fosc'),(.62,'Blanc'),(.8,'Verd'),(1.,'Blanc')),'Fusta',regala='Fusta')
    f.tube((.5*l,0.,.21*l),(.53*l,0.,.33*l),.022*l,'Verd',.012*l,n=6)
    mx = .1*l
    f.tube((mx,0.,.08*l),(mx+.03*l,0.,.86*l),.017*l,'Fusta',.012*l,n=6)
    v = -1.
    baix, dalt = (.5*l,v*.05*l,.24*l), (-.34*l,v*.03*l,1.3*l)
    f.tube(baix,dalt,.011*l,'Fusta',.007*l,n=5)
    # A triangle that hangs from its long yard.
    clew = (-.46*l,v*.17*l,.25*l)
    a, b, c = [np.array(p,float) for p in (baix,dalt,clew)]
    m = 10
    P = lambda i,j: (a+(b-a)*(i/m)+(c-a-(b-a)*(i/m))*(j/m)*1.)+np.array((0.,v*.11*l,0.))*sin(pi*i/m)*sin(pi*min(1.,j/m)*.92)*.95
    for i in range(m):
        for j in range(m):
            quad = [P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]
            f.face([tuple(q.tolist()) for q in (quad if j < m-1 else quad[:3])],'Lona crua')
    for j in (3,6):
        for i in range(m):
            f.tube(tuple(P(i,j).tolist()),tuple(P(i+1,j).tolist()),.005,'Costura',n=3)
    f.tube(clew,(-.42*l,0.,.17*l),.004*l,'Lona',n=3)
    for u in (-.28,-.02,.24):
        f.box(u*l,0.,.115*l,.05*l,.29*l,.018*l,'Teca')
    g = f.child(name='Vela llatina • gent')
    assegut(g.child(-.33*l,.05*l,.1*l,90.),rng,.46,.06,'Vermell',.3,1.)
    assegut(g.child(-.05*l,.06*l,.1*l,200.),rng,.46,.06,'Blau',0.,.0)
    deixant(x,d,rumb,l,.16,.6)


def bot(x, d, rumb, l, rng):
    """A rowing boat, green and white, two people at ease and one at the oars."""
    f = Frame('Bot de rems',x,d,MAR,rumb)
    buc(f,l,.4*l,((-.5,.62,.19),(-.36,.88,.165),(-.12,1.,.15),(.12,.95,.155),(.3,.7,.18),(.42,.38,.215),(.51,.03,.265)),((.34,'Verd'),(.86,'Blanc'),(1.,'Verd')),'Fusta',calat=.05,regala='Teca')
    for u in (-.3,.0,.26):
        f.box(u*l,0.,.13*l,.08*l,.33*l,.02*l,'Teca')
    g = f.child(name='Bot de rems • gent')
    assegut(g.child(.0,0.,.1*l,90.),rng,.6,.07,'Blanc',.6,1.)
    assegut(g.child(-.32*l,0.,.1*l,-90.),rng,.56,.07,'Vermell',0.,0.)
    for s in (-1,1):
        lock = (.06*l,s*.2*l,.19*l)
        ma, fora_ = (-.12*l,s*.05*l,.22*l), (.24*l,s*.62*l,-.015*l)
        f.tube(ma,lock,.0075*l,'Teca',n=5)
        f.tube(lock,fora_,.0075*l,'Teca',n=5)
        u, v, z = fora_
        f.face([(u-.035*l,v-s*.09*l,z+.03*l),(u+.02*l,v-s*.09*l,z+.03*l),(u+.055*l,v+s*.05*l,z-.012*l),(u-.0*l,v+s*.05*l,z-.012*l)][::s],'Vermell')
    deixant(x,d,rumb,l,.2,.5)


def tabla(f, rng, k=.46):
    """Someone standing on a paddle board."""
    to, l = rng.choice(('Turquesa','Taronja','Groc','Blanc','Rosa')), 1.3
    line = [(.5*l*cos(pi*i/7),.085*l*sin(pi*i/7)**.7) for i in range(8)]
    loop = [(x,-w) for x,w in reversed(line)]+[(x,w) for x,w in line[1:-1]]
    f.face([(*p,.055) for p in loop],to)
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,-.01),(*b,-.01),(*b,.055),(*a,.055)],'Lona')
    f.box(.05*l,0.,.058,.3*l,.1*l,.006,'Gris clar')
    g = f.child(name='Taules • gent')
    pell, vestit, ella = rng.choice(pells), rng.choice(banys), rng.random() < .5
    for s in (-1,1):
        g.tube((s*.07,0.,.06),(s*.03*k,.0,.5*k+.04),.038*k,pell,.058*k,n=4)
    g.tube((0.,0.,.42*k+.05),(0.,0.,.57*k+.05),.098*k,vestit,.09*k,n=6)
    g.tube((0.,0.,.57*k+.05),(.03*k,0.,.82*k+.04),.086*k,vestit if ella else pell,.115*k,n=6)
    cap(g,rng,.04*k,0.,.92*k+.04,k,pell)
    a, b = (.16*k,-.1*k,1.02*k), (.34*k,-.52*k,-.02)
    f.tube(a,b,.0085,'Negre',n=4)
    f.face([(b[0]-.025,b[1]-.012,b[2]+.13),(b[0]+.035,b[1]-.0,b[2]+.13),(b[0]+.05,b[1]-.05,b[2]-.05),(b[0]-.02,b[1]-.06,b[2]-.05)],to)
    for s,q in ((-1,.96),(1,.55)):
        p = tuple(u+(v-u)*(1.-q) for u,v in zip(a,b))
        g.tube((.03*k,s*.11*k,.78*k+.04),p,.03*k,pell,n=3)


def caiac(f, l, to, rng, k=.5):
    """A sea kayak for two, both with their paddles on the same side."""
    buc(f,l,.17*l,((-.5,.03,.1),(-.4,.42,.082),(-.2,.92,.072),(.0,1.,.07),(.2,.9,.074),(.38,.46,.086),(.51,.02,.108)),((.45,to),(1.,'Blanc')),to,calat=.02)
    g = f.child(name='Caiacs • gent')
    for u in (-.17,.13):
        torn(f,[(.071*l,.062*l),(.08*l,.066*l),(.082*l,.05*l)],'Negre',9,x=u*l)
        q = g.child(u*l,0.,.05*l,90.)
        roba, pell = rng.choice(('Vermell','Groc','Turquesa')), rng.choice(pells)
        q.tube((0.,.03*k,0.),(0.,.05*k,.36*k),.1*k,roba,.12*k,n=6)
        cap(q,rng,0.,.04*k,.46*k,k,pell)
        a, b = (-.46*k,-.2*k,.02*k), (.5*k,-.3*k,.52*k)
        f_ = f.child(u*l,0.,.05*l,90.)
        f_.tube(a,b,.0085,'Lona',n=4)
        for s,t in ((-1,.33),(1,.64)):
            q.tube((s*.115*k,.04*k,.32*k),tuple(p+(r-p)*t for p,r in zip(a,b)),.028*k,pell,n=3)
        for (x,d,z),s in ((a,-1),(b,1)):
            f_.face([(x,d-.035,z-.035),(x+s*.19,d-.035,z+s*.06),(x+s*.19,d+.035,z+.04+s*.065),(x,d+.035,z+.035)],'Lona')


def iot(f, l, rng, to='Blanc', llista='Blau marí', veles=1., globus=None):
    """A cruising yacht under white canvas, or before the wind with a great coloured sail at her bow."""
    buc(f,l,.29*l,((-.5,.78,.13),(-.36,.93,.122),(-.16,1.,.117),(.06,.98,.12),(.25,.78,.132),(.4,.43,.148),(.51,.02,.168)),((.1,'Vermell fosc'),(.2,llista),(.86,to),(1.,llista)),'Teca')
    caseta(f,[(-.14*l,.08*l),(.2*l,.062*l),(.29*l,.024*l)],.118*l,[(-.135*l,.066*l),(.14*l,.05*l),(.2*l,.02*l)],.17*l,'Blanc')
    for s in (-1,1):
        panell(f.child(.02*l,s*.0755*l,0.,90.+90.*s-4.*s),0.,.0,.147*l,.22*l,.02*l,'Vidre 3')
    f.box(-.29*l,0.,.128*l,.25*l,.14*l,.02*l,'Teca')
    mx, alt = .09*l, 1.3*l
    f.tube((mx,0.,.1*l),(mx,0.,alt),.013*l,'Inox',.009*l,n=5)
    for h,w in ((.56,.09),(.92,.065)):
        f.tube((mx,-w*l,h*l),(mx,w*l,h*l),.0045*l,'Inox',n=3)
    v = veles
    f.tube((mx,0.,.24*l),(-.38*l,.11*v*l,.25*l),.01*l,'Inox',n=5)
    vela(f,((mx-.015*l,0.,.27*l),(-.37*l,.11*v*l,.27*l),(mx-.05*l,.004*l,1.27*l),(mx-.012*l,0.,1.27*l)),(-.01*l,v*.075*l,0.),'Lona',11,7,'Costura')
    if globus:
        a, b, c = [np.array(p,float) for p in ((.66*l,v*.02*l,.24*l),(.08*l,v*.3*l,.3*l),(mx+.03*l,v*.02*l,1.24*l))]
        m, k = 14, 8
        def at(i, j):
            t, u = j/m, i/k
            p = (a*(1-u)+b*u)*(1-t)+c*t
            q = sin(pi*min(1.,.1+.92*t))**.8
            return tuple((p+np.array((.24*l*q*sin(pi*(.15+.7*(1-u))),v*.2*l*q*sin(pi*(.1+.8*u)),0.))).tolist())
        for j in range(m):
            for i in range(k):
                quad = [at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
                f.face(quad if j < m-1 else quad[:3],globus[0] if j < 5 else globus[1] if j < 9 else globus[2])
        f.tube((.5*l,0.,.17*l),(.66*l,v*.02*l,.24*l),.007*l,'Inox',n=4)
    else:
        vela(f,((.47*l,0.,.18*l),(-.04*l,.13*v*l,.2*l),(mx+.02*l,0.,1.15*l),(mx+.025*l,0.,1.14*l)),(0.,v*.075*l,0.),'Lona',10,6)
    g = f.child(name='Iots • gent')
    for u,s,a_ in ((-.36,-.07,20.),(-.24,.07,170.),(-.16,-.08,0.)):
        assegut(g.child(u*l,s*l,.135*l,a_),rng,.44,.05)


def gavina(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.085*w,.23*w,.07*w,'Blanc',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.31*w,-.005*w),.032*w,'Groc',.01*w,n=4)
    f.face([(-.05*w,.18*w,.0),(.05*w,.18*w,.0),(.075*w,.32*w,.0),(-.075*w,.32*w,.0)],'Blanc')
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Gris clar')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.44*w,-.05*w,.1*w),(s*.42*w,.045*w,.1*w),(s*.3*w,.03*w,.12*w)][::s],'Gris clar')
        f.face([(s*.44*w,-.05*w,.1*w),(s*.55*w,.04*w,.07*w),(s*.42*w,.045*w,.1*w)][::s],'Negre')


def a_la_mar(rng):
    """Everything under way in front of the beach. Runs before the water so that the wakes lie in it."""
    pati(-4.9,-32.5,8.,5.,rng)
    llum(4.5,-37.5,200.,4.2,rng)
    llatina(6.5,-27.4,172.,3.3,rng)
    bot(-1.6,-47.5,168.,2.7,rng)
    f = Frame('Caiacs')
    for x,d,a,to in ((1.1,-25.6,12.,'Taronja'),(-8.2,-41.8,-14.,'Groc'),(9.4,-45.2,24.,'Turquesa')):
        caiac(f.child(x,d,MAR,a),2.,to,rng)
        deixant(x,d,a,2.,.08,.4)
    f = Frame('Taules')
    for x,d,a in ((-1.4,-23.7,20.),(3.2,-23.4,160.),(-7.6,-25.,30.),(-6.4,-53.,150.),(5.6,-52.4,24.)):
        tabla(f.child(x,d,MAR,a),rng)
    f = Frame('Nedadors')
    for i in range(16):
        x, off = rng.uniform(-9.,8.6), rng.uniform(2.8,6.2) if i < 11 else rng.uniform(8.5,12.)
        g = f.child(x,float(riba(x))-off,MAR,rng.uniform(0.,360.))
        pell = rng.choice(pells)
        g.lump(0.,0.,.05,.05,.05,.065,rng.choice(('Cabell','Cabell','Cabell clar','Groc','Vermell')),n=6)
        g.lump(-.1,0.,.01,.11,.065,.033,pell,n=6,bands=2)
        g.line([(-.02,.06,.02),(.09,.1,.09),(.19,.07,.0)],.019,pell,n=4)
    f = Frame('Iots')
    for x,d,a,l,v,to,llista,globus in ((-15.8,-34.,12.,4.2,-1.,'Blanc','Blau marí',None),(14.,-34.5,170.,4.2,1.,'Casc blau','Blanc',None),(13.4,-54.5,172.,4.3,1.,'Blanc','Vermell',('Blau','Blanc','Taronja')),(-20.4,-44.,20.,3.8,-1.,'Blanc','Blau',None)):
        iot(f.child(x,d,MAR,a),l,rng,to,llista,v,globus)
        deixant(x,d,a,l,.15,.6)
    arrossegador(Frame('Barca de ròssec',-13.6,-50.,MAR,14.),4.3,'Verd fosc',rng)
    deixant(-13.6,-50.,14.,4.3,.17,.9)
    f = Frame('Gavines')
    for x,d,z,w,a in ((2.3,-41.5,.6,.9,-60.),(6.7,-41.2,1.4,.8,-40.),(7.7,-39.4,.3,.76,-70.),(-7.9,-37.5,.4,.78,120.),(1.4,-33.,.2,.8,60.),(-2.8,-26.2,.9,.74,-110.),(11.6,-26.,1.9,.8,20.),(-16.2,-51.4,.5,.9,-30.),(-16.9,-50.2,1.2,.82,-50.),(-15.4,-52.6,.1,.8,-10.),(8.4,-22.6,.6,.8,70.),(.6,-56.,-.6,.95,35.)):
        gavina(f.child(x,d,z,a),w)


group('01  •  Muntanyes de Prades')
horitzo(Random(1215))
omple_el_camp()
group('02  •  Tarragona')
terra()
casc_antic(Random(1118))
escales(Random(4))
carrers(Random(3))
pretori(Random(1360))
catedral(Random(1331))
palau(Random(5))
muralles(Random(218))
ciutat_nova(Random(1854))
balcada(Random(30))
llevant(Random(44))
jardins(Random(15))
group('03  •  Amfiteatre')
graderies(Random(2))
arcades(Random(221))
arena(Random(259))
castell(Random(10))
public(Random(7))
group('04  •  Mar Mediterrània')
a_la_mar(Random(12))
mediterrani()
arena_de_platja()
passeig_de_mar(Random(6))
ferrocarril(Random(1865))
vida_de_platja(Random(9))
port(Random(8))
punta(Random(61))
forti(Random(17))
finish()
