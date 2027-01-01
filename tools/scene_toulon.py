"""Toulon. The old harbour below the limestone wall of Mont Faron.

The camera hangs over the Petite Rade in front of the harbour mouth and looks north by east, bearing 10 degrees. The quay runs along 96, so its right end
lies a little farther away. The full frame stands for about 75 degrees of the horizon and the plan is squeezed to match.
From the left: the naval base with its carrier, frigates and the arsenal gate, the mole with the red light, the Quai Cronstadt with the pale blocks of
1954, the town hall with Puget's Atlantes and in front of it the Genius of Navigation, who turns his back on it and points out to sea, then the quays of
the east side with the ferry and the Mayol stadium. Behind the blocks the tower of the town hall, the opera with its entrance to the south and the
cathedral, about 25 degrees east of the statue. Its front looks west and is turned 32 degrees towards the viewer here, or it would hardly show.
Mont Faron fills 341 to 48 degrees in reality, Mont Caume stands at 342 and Mont Coudon at 52. Here both have moved to the ends of the wall, where the
sun sets and rises in the gaps. Heights are about 1:9 for houses, the statue is drawn twice as large. The foreground jetty and its green light and the
numbers of the frigates are invented. The outlines of the mountains, the places of the tower, the stadium and the piers, and the colours are from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pente, cible = 12.5, 4.6
aim_camera(xyz(0.,-focus*cos(radians(pente)),cible+focus*sin(radians(pente))),pente,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mer = -.5                               # the water
quai = 0., 0., 4.                       # the edge of the Quai Cronstadt in front of the origin, and its turn
lisiere = .472                          # where the town ends in the frame, at the foot of the pines


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Béton clair','eee2cc','d2c3a8'), ('Béton rosé','e8d2ba','cbb096'), ('Béton gris','cfc8bb','aca496'), ('Loggia','c9b193','a58d72'), ('Dalles','d8c4a5','b8a182'), ('Dalles claires','eadfc9','cdbfa5'),
        ('Pierre du quai','e4d9c3','bfb096'), ('Calcaire','ded0b4','b9a888'), ('Marbre','f4eee2','d8cfc0'), ('Pierre grise','b9b1a3','948b7d'), ('Pavés','b1a596','8c8172'),
        ('Bitume','73747b','5a5b63'), ('Gravier','d5c4a4','b3a17f'), ('Pelouse','87a154','627f3e'), ('Terre','a98a66','83684b'), ('Toit-terrasse','cfc0a8','ab9c85'),
        ('Écorce','7b6552','53422f'), ('Stipe','96795a','6a523b'), ('Bois','98694a','6a4731'), ('Teck','bf9464','94703f'), ('Ponton','b3a084','8d7b62'), ('Chaux','f6f0e3','ddd3c0'), ('Terre cuite','c0765a','96543c')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Mur du quai','c9bca4','9d907a',.2), ('Mur mouillé','6f6a58','4d4a3d',.2), ('Pierre de taille','d9c7a4','b39f7c',.17), ('Moellons','c6ad86','9b8260',.12), ('Enrochement','bdb09a','90836e',.3)):
    city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.014)),course=course)
for name,tone in (
        ('Blanc','fcf9f1'), ('Rouge','cb3a30'), ('Bleu','2b64a6'), ('Bleu nuit','22365c'), ('Azur','6fb0d4'), ('Vert','2f8a62'), ('Vert sombre','2f5a49'), ('Jaune','f4c23a'), ('Orange','e97a36'), ('Rayure','f0e4cc'),
        ('Noir','27282d'), ('Peau','d99c72'), ('Peau brune','a06a48'), ('Cheveux','382921'), ('Pneu','2b2b30'), ('Rose','de8196'), ('Lavande','a193c4'), ('Turquoise','45b1ad'), ('Porte','6c4732'), ('Châssis','f4eee2'),
        ('Volet vert','5d8069'), ('Volet bleu','6f93a6'), ('Volet gris','a3a89f'), ('Volet brun','8a6448'), ('Volet lin','d8cbb0'), ('Ombre','43392f'), ('Carène','8d3b30'), ('Toile','f5eee0'), ('Toile ocre','d9983f'), ('Couture','cfc5b4'),
        ('Gris marine','a3acb0'), ('Gris pont','6b7479'), ('Gris clair','c3c9cb'), ('Jaune ferry','f7ca20'), ('Bleu ferry','214f9c'), ('Bâche','3b5f86'), ('Garance','b13a35')):
    surface(name,tone,.55)
surface('Sol de la ville','b9ab96',.86,texture=('9c8e7b',(1.4,1.4,1.4),.01))
surface('Zinc','a8a7a2',.6,0.,('7f7e7a',(2.4,2.4,1.2),.006))
surface('Plomb','8d8e92',.62,0.,('6a6b70',(2.4,2.4,1.2),.008))
surface('Fonte','2d3134',.42,.4)
surface('Inox','c9cfd1',.25,.7)
surface('Bronze','87775a',.46,.3,('5e5a44',(5.,5.,3.),.006))
surface('Verre','304654',.2,.3)
surface('Lanterne','ffd693',.32,glow=6.)
surface('Ampoule','ffe7b2',.32,glow=7.)
surface('Feu arrière','ff3a2c',.32,glow=6.)
city_bond(surface('Ardoise','6d6f76',.7,texture=('4d5058',(1.2,1.4,2.1),.018)),course=.115)
city_paving(material('Dalles'),.46,.3,radians(quai[2]))
city_paving(material('Pavés'),.3,.2,radians(quai[2]))
city_paving(material('Dalles claires'),.6,.4,radians(quai[2]))
tuiles = [city_pantiles('Tuiles '+name,tone,shade) for name,tone,shade in
          (('rouges','c67d58','8f5439'), ('vieilles','b5785b','7f503c'), ('claires','d39a74','a06c4c'), ('brunes','a8725b','784d3b'))]


def lumineux(name, tone, rough, metal, glow, share, shade=None):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal,shade and (shade,(7.,7.,7.),.01)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


feu = dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.5)
lumineux('Feu rouge','d8322b',.35,0.,'ff2a1c',feu)
lumineux('Feu vert','1f9a5c',.35,0.,'22ff86',feu)
lumineux('Hublots','ffe0a6',.3,0.,'ffc778',dict(dawn=.5,day=.05,evening=.5,dusk=1.5,night=2.))
lumineux('Pelouse du stade','6f9c48',.8,0.,'9fd070',dict(dusk=.12,night=.22),'5a853a')
lumineux('Cadran','fbf6ea',.4,0.,'fff0cf',dict(dawn=.3,day=.02,evening=.2,dusk=1.1,night=1.5))

enduits = []
for name,tone,shade in (
        ('crème','ecdcbb','cdb68b'), ('paille','e7cd92','c1a263'), ('ocre','dcad60','ae7f40'), ('abricot','e5b78a','bb8a5b'), ('rose','dfae99','b5836f'), ('saumon','d69674','a86d50'),
        ('perle','d3cdbd','a9a291'), ('ivoire','e8dcc0','c6b694'), ('miel','d6a263','a87842'), ('grège','cbb798','a39071')):
    enduits.append('Enduit '+name)
    surface(enduits[-1],tone,.84,texture=(shade,(1.6,1.8,2.9),.01))

vitres = []
for i,(base,shade,tint,gain) in enumerate((
        ('4b6980','2b3d50','986549',.02), ('56666f','2f3440','c78747',.05), ('425767','262c3b','ffc065',.6),
        ('45464a','212127','ffbe73',1.7), ('51453e','292226','ef8b35',1.3), ('56524f','2a2830','ffd291',2.2))):
    vitres.append('Vitre %d'%i)
    bs = surface(vitres[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palme',('2f4d2c','3f6233','4f7539','648a42','7d9e4b','97b25a','b3c470')),
        ('Pin',('203b28','2b4d2f','3a6035','4c733c','638746','7d9b52','9db063')),
        ('Platane',('3a5a30','4b6e37','5f843f','769a49','90ae56','abc067','c4d17a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','e0584f','f0b040','f1efe4')):
    foliage('Fleur %d'%i,tone,(tone,(9.,9.,9.),.02))


def vitre(rng, chaud=False):
    return vitres[rng.choice((2,3,3,4,4,5) if chaud else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def poste(base, u, v):
    """Camera-local position of a point u to the right and v inland of a base (x, d, turn)."""
    c, s = cos(radians(base[2])), sin(radians(base[2]))
    return base[0]+c*u-s*v, base[1]+s*u+c*v


def repere(base, name, u=0., v=0., z=0., turn=0.):
    return Frame(name,*poste(base,u,v),z,base[2]+turn)


def monde(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def reduit(f, k):
    """The same frame with shorter axes, for a model that has to be smaller."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def lisse(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def ecart(p, a, b):
    """Distance of a point from a stretch between two others, and how far along it lies."""
    u, v = b[0]-a[0], b[1]-a[1]
    t = min(1.,max(0.,((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v)))
    return hypot(p[0]-a[0]-t*u,p[1]-a[1]-t*v), t


# --- Masonry ---------------------------------------------------------------------------------

def panneau(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisme(f, loop, z0, z1, mat, dessus=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],dessus or mat)


def bloc(f, x0, x1, b0, b1, z0, z1, mat, recul=0., dessus=None, d=0.):
    """A block along x whose half width shrinks from b0 to b1. recul draws both ends in at the top."""
    low = [(x0,d-b0),(x1,d-b0),(x1,d+b0),(x0,d+b0)]
    top = [(x0+recul,d-b1),(x1-recul,d-b1),(x1-recul,d+b1),(x0+recul,d+b1)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],z0),(*low[j],z0),(*top[j],z1),(*top[i],z1)],mat)
    f.face([(*p,z1) for p in top],dessus or mat)


def tour(f, levels, mat, n=8, phase=None, lid=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def rect(w, l, x=0., d=0.):
    """An outline of width w. Its front stands at depth d and it is l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def elargi(loop, t):
    """A rectangle with every side moved out by t metres."""
    x, d = sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)
    return [(p+(t if p > x else -t),q+(t if q > d else -t)) for p,q in loop]


def corniche(f, loop, z, mat, h=.12, out=.09):
    """A moulded cornice round a rectangle. Its top is at z."""
    rows = [[(*p,v) for p in elargi(loop,o)] for o,v in ((0.,z-h),(.35*out,z-.6*h),(.8*out,z-.45*h),(out,z-.1*h),(out,z),(-.06,z+.012))]
    f.shape([p for row in rows for p in row],[(4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i) for j in range(5) for i in range(4)],mat)


def baie(f, x, z, w, h, frame, mat, glass=None, n=8, d=0., cintre=1.):
    """An arched opening with a moulded frame. z is the sill, h the height of the springing."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+cintre*w*.5*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        f.face([(x+u,d-.011,z+v) for u,v in reversed(line)],glass)
    if frame:
        points, faces = [], []
        for i,(u,v) in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            p, q = b[0]-a[0], b[1]-a[1]
            s = frame/max(1e-5,hypot(p,q))
            points += [(x+u-q*s*e,d-.004-frame*k,z+v+p*s*e) for e,k in ((0.,0.),(0.,.9),(1.,.6),(1.,0.))]
            if i:
                k = 4*(i-1)
                faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
        f.shape(points,faces,mat)


def croisee(f, x, z, w, h, rng, *, cadre='Chaux', volet=None, chaud=False, d=0., fine=True):
    """A window with its frame, and shutters folded back against the wall."""
    panneau(f,x,d-.008,z+h*.5,w*1.22,h*1.12,cadre)
    if fine:
        for s in (-1,1):
            panneau(f,x+s*w*.24,d-.013,z+h*.5,w*.42,h*.92,vitre(rng,chaud))
    else:
        panneau(f,x,d-.013,z+h*.5,w*.9,h*.92,vitre(rng,chaud))
    if volet:
        for s in (-1,1):
            f.box(x+s*w*.87,d-.014,z+h*.5,w*.46,.02,h*1.04,volet)


def balustrade(f, a, b, z, h=.14, mat='Pierre du quai', pas=.09):
    """A stone balustrade between two points of a frame, with a pier at each end."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.box(0.,0.,.012,n,.05,.024,mat)
    g.box(0.,0.,h-.012,n-.002,.056,.024,mat)
    for i in range(1,round(n/pas)):
        panneau(g,n*(i/round(n/pas)-.5),-.01,h*.5,.45*pas,h-.04,mat)
    for s in (-1,1):
        m = .07+.006*(s > 0)                                     # two meet in a corner
        g.box(s*n*.5,0.,h*.54,m,m,1.12*h+.006*(s > 0),mat)


def garde_corps(f, a, b, z, h=.1, mat='Blanc', pas=.16, r=.006):
    """A light railing: two rails on thin posts."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/pas))
    for v in (h,.55*h):
        f.tube((*a,z+v),(*b,z+v),r,mat,n=3)
    for i in range(n+1):
        t = i/n
        x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        f.tube((x,d,z),(x,d,z+h),r,mat,n=3)


def colonne(f, x, d, z, h, r, mat='Marbre', n=10):
    """A column with base and capital."""
    tour(f,[(z,1.4*r),(z+.4*r,1.4*r),(z+.7*r,1.12*r),(z+r,r)],mat,n,lid=False,x=x,d=d)
    tour(f,[(z+r,r),(z+h-1.4*r,.85*r),(z+h-.6*r,1.25*r)],mat,n,lid=False,x=x,d=d)
    f.box(x,d,z+h-.3*r,2.7*r,2.7*r,.6*r,mat)


def statue(f, h, mat='Marbre', geste=0):
    """A draped standing figure. geste raises one arm."""
    tour(f,[(0.,.17*h),(.3*h,.12*h),(.5*h,.13*h),(.62*h,.085*h),(.78*h,.125*h),(.84*h,.045*h)],mat,6)
    f.lump(0.,0.,.92*h,.06*h,.065*h,.085*h,mat,n=6)
    f.tube((-.11*h,0.,.77*h),(-.2*h,-.04*h,.5*h),.035*h,mat,n=4)
    f.tube((.11*h,0.,.77*h),(.24*h,-.06*h,(1.02 if geste else .52)*h),.035*h,mat,n=4)


def deux_pentes(f, w, l, z, raide, mat, pignon, debord=.05, x=0., d=0.):
    """A tiled roof with its ridge along x, over a front that stands at depth d."""
    h = raide*l*.5
    low = z-raide*debord
    a, b = x-w*.5-.02, x+w*.5+.02
    f.face([(a,d-debord,low),(b,d-debord,low),(b,d+l*.5,z+h),(a,d+l*.5,z+h)],mat)
    f.face([(b,d+l+debord,low),(a,d+l+debord,low),(a,d+l*.5,z+h),(b,d+l*.5,z+h)],mat)
    f.face([(x+w*.5,d,z),(x+w*.5,d+l,z),(x+w*.5,d+l*.5,z+h)],pignon)
    f.face([(x-w*.5,d+l,z),(x-w*.5,d,z),(x-w*.5,d+l*.5,z+h)],pignon)
    f.face([(a,d-debord,low-.03),(b,d-debord,low-.03),(b,d-debord,low),(a,d-debord,low)],'Terre cuite')
    f.tube((a,d+l*.5,z+h+.006),(b,d+l*.5,z+h+.006),.022,mat,n=5)
    return z+h


def croupes(f, w, l, z, raide, mat, debord=.06, x=0., d=0.):
    """A hipped roof over a rectangle that is wider than deep, or deeper than wide."""
    a, b = w*.5+debord, l*.5+debord
    m = min(a,b)
    h, low = raide*m, z-raide*debord
    p, q = max(.03,a-m), max(.03,b-m)
    ring = [(x-a,d+l*.5-b,low),(x+a,d+l*.5-b,low),(x+a,d+l*.5+b,low),(x-a,d+l*.5+b,low)]
    if a > b:
        r, s = (x-p,d+l*.5,low+h), (x+p,d+l*.5,low+h)
        f.face([ring[0],ring[1],s,r],mat)
        f.face([ring[1],ring[2],s],mat)
        f.face([ring[2],ring[3],r,s],mat)
        f.face([ring[3],ring[0],r],mat)
    else:
        r, s = (x,d+l*.5-q,low+h), (x,d+l*.5+q,low+h)
        f.face([ring[0],ring[1],r],mat)
        f.face([ring[1],ring[2],s,r],mat)
        f.face([ring[2],ring[3],s],mat)
        f.face([ring[3],ring[0],r,s],mat)
    f.tube(r,s,.022,mat,n=5)
    for i,e in ((0,r),(1,r if a <= b else s),(2,s),(3,s if a <= b else r)):
        f.tube(ring[i],e,.018,mat,n=4)
    return low+h


def cheminee(f, x, d, z, h, rng, k=1.):
    f.box(x,d,z+h*.5,.13*k,.1*k,h,rng.choice(('Chaux','Enduit ocre','Enduit crème')))
    f.box(x,d,z+h+.012*k,.17*k,.14*k,.03*k,'Terre cuite')
    f.box(x,d,z+h+.05*k,.09*k,.07*k,.045*k,'Terre cuite')


# --- The blocks along the quay -----------------------------------------------------------------

def banne(f, x, z, w, teinte, avance=.6, raye=False):
    """A shop awning, plain or striped, with its valance."""
    n = max(2,2*round(w/.24)+1) if raye else 1
    for i in range(n):
        a, b = x+w*(i/n-.5), x+w*((i+1)/n-.5)
        m = 'Rayure' if i%2 else teinte
        f.face([(a,-avance,z-.12),(b,-avance,z-.12),(b,-.01,z),(a,-.01,z)],m)
        f.face([(a,-avance,z-.165),(b,-avance,z-.165),(b,-avance,z-.12),(a,-avance,z-.12)],m)
    for s in (-1,1):
        f.face([(x+s*w*.5,-.01,z),(x+s*w*.5,-avance,z-.12),(x+s*w*.5,-.01,z-.12)][::s],teinte)


def barre(f, l, rng, *, etages=5, prof=2.1, loggia='Loggia', bas=('Volet lin','Azur','Volet lin','Enduit abricot')):
    """One of the four blocks of 1954: shops and a mezzanine behind slim columns, five floors of loggias, an attic behind a roof terrace."""
    n = 2*round(l/.86)
    pas, e, w = l/n, .29, l*.5
    z1, z2 = .7, .7+etages*e
    clair = 'Béton clair'
    f.box(0.,(.17+prof)*.5,(z1+z2)*.5,l-.1,prof-.17,z2-z1,loggia)
    f.box(0.,(.34+prof)*.5,z1*.5-.1,l-.1,prof-.34,z1+.2,'Béton gris')
    for s in (-1,1):
        f.box(s*(w-.04),prof*.5,(z2+.06)*.5-.05,.08,prof,z2+.16,clair)
        # The narrow ends have a column of windows of their own.
        g = f.child(s*w,prof*.5,0.,90.*s)
        for i in range(etages):
            for u in (-.45,.3):
                croisee(g,u,z1+e*i+.07,.13,.15,rng,cadre='Châssis')
    for i in range(etages+1):
        f.box(0.,.075,z1+e*i,l-.16,.21,.034,clair)
    for j in range(1,n//2):
        f.box(2*j*pas-w,.085,(z1+z2)*.5,.03,.17,z2-z1-.034,clair)
    for i in range(etages):
        z = z1+e*i+.017
        for j in range(n):
            x = (j+.5)*pas-w
            if j%4 == 3:
                f.box(x,.075,z+.128,pas-.03,.11,e-.036,'Enduit ivoire')
                g = f.child(x,.02)
                croisee(g,0.,z+.06,.13,.15,rng,cadre='Châssis',volet=('Volet bleu','Volet gris','Volet lin')[(i+j//4)%3])
                continue
            panneau(f,x,.164,z+.115,pas*.84,.215,vitre(rng))
            panneau(f,x,.16,z+.115,.016,.215,'Châssis')
            panneau(f,x,.158,z+.2,pas*.84,.012,'Châssis')
            f.box(x,.0,z+.045,pas*.94,.014,.09,bas[(j+i*2)%len(bas)] if j%4 != 1 else 'Blanc')
            f.box(x,-.002,z+.1,pas*.96,.022,.014,'Châssis')
            if rng.random() < .36:
                # A blind let down to a different height on every balcony.
                k = rng.uniform(.35,.95)
                t = ('Orange','Jaune','Toile','Toile','Azur','Garance')[rng.randrange(6)]
                f.face([(x-pas*.44,.1-.1*k,z+.25-.15*k),(x+pas*.44,.1-.1*k,z+.25-.15*k),(x+pas*.44,.1,z+.25),(x-pas*.44,.1,z+.25)],t)
    # Shops, their signs and the mezzanine windows between the columns.
    for j in range(n//2):
        x, q = (2*j+1)*pas-w, 2*pas-.05
        panneau(f,x,.336,.18,q,.36,vitres[rng.choice((3,4,5,5))])
        for s in (-1,0,1):
            panneau(f,x+s*q*.27,.331,.18,.014,.36,'Châssis')
        panneau(f,x,.33,.395,q,.06,('Bleu nuit','Garance','Vert sombre','Blanc','Porte','Bleu')[rng.randrange(6)])
        panneau(f,x,.336,.56,q,.18,vitre(rng,True))
        for s in (-1,1):
            panneau(f,x+s*q*.16,.331,.56,.012,.18,'Châssis')
    f.box(0.,.15,.445,l-.17,.36,.03,clair)
    for j in range(n//2+1):
        tour(f,[(-.05,.026),(z1-.02,.026)],clair,6,lid=False,x=min(w-.1,max(.1-w,2*j*pas-w)),d=.03)
    # The attic with its terrace, and what stands on the roof.
    top = z2+.29
    f.box(0.,(.52+prof-.08)*.5,(z2+top)*.5,l-.5,prof-.6,top-z2,'Enduit ivoire')
    f.box(0.,(.4+prof)*.5,top+.012,l-.3,prof-.38,.034,clair)
    f.box(0.,(.42+prof)*.5,top+.032,l-.36,prof-.48,.012,'Toit-terrasse')
    f.box(0.,.03,z2+.05,l-.16,.034,.1,clair)
    m = max(2,round(l/.62))
    for j in range(m):
        x = (l-.7)*((j+.5)/m-.5)
        panneau(f,x,.512,z2+.125,.36,.19,vitre(rng))
        panneau(f,x,.508,z2+.125,.014,.19,'Châssis')
        if rng.random() < .3:
            f.face([(x-.2,.24,z2+.17),(x+.2,.24,z2+.17),(x+.2,.51,z2+.23),(x-.2,.51,z2+.23)],rng.choice(('Toile','Orange','Jaune')))
        elif rng.random() < .4:
            f.child(name='Terrace flowers • toits').spray(x,.14,z2+.1,.09,.07,.08,'Platane %d'%rng.randint(1,3),rng,n=5)
    m = max(1,round(l/3.2))
    for j in range(m):
        x = l*((j+.5)/m-.5)+rng.uniform(-.3,.3)
        f.box(x,1.35,top+.13,.62,.55,.22,'Béton gris')
        panneau(f,x+.1,1.07,top+.12,.12,.17,'Porte')
        f.tube((x-.2,1.4,top+.24),(x-.2,1.4,top+.62),.008,'Zinc',n=3)
        for v in (.44,.52,.58):
            f.box(x-.2,1.4,top+v,.2-.1*(v-.44)/.14,.008,.006,'Zinc')
        for u in (.7,1.):
            f.box(x+u,1.2,top+.07,.2,.2,.1,'Zinc')


# --- The town hall and the Genius ----------------------------------------------------------------

def atlante(f, h, cote):
    """A bearded giant down to his hips, who carries the balcony on his neck and one bent arm. cote mirrors him."""
    m = 'Pierre de taille'
    f.shape([(x*h,d*h,z*h) for z,a,b in ((0.,.11,.1),(.14,.16,.12),(.3,.13,.11)) for x,d in ((-a,-b),(a,-b),(a,b),(-a,b))],
            [(4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i) for j in range(2) for i in range(4)],'Calcaire')
    f.tube((0.,-.02*h,.28*h),(.02*cote*h,-.06*h,.52*h),.115*h,m,.12*h,n=8)
    f.tube((.02*cote*h,-.06*h,.5*h),(.03*cote*h,-.09*h,.72*h),.125*h,m,.165*h,n=8)
    f.lump(-.05*cote*h,-.17*h,.83*h,.075*h,.085*h,.095*h,m,n=7)
    f.lump(-.06*cote*h,-.22*h,.77*h,.05*h,.045*h,.06*h,m,n=6)
    for s,elbow,hand in ((cote,(.33,-.12,.9),(.16,.0,1.02)),(-cote,(.31,-.14,.66),(.12,-.17,.5))):
        a, b = (s*.15*h,-.08*h,.72*h), (s*elbow[0]*h,elbow[1]*h,elbow[2]*h)
        f.tube(a,b,.06*h,m,.05*h,n=6)
        f.tube(b,(s*hand[0]*h,hand[1]*h,hand[2]*h),.05*h,m,.036*h,n=6)
        f.lump(*b,.05*h,.05*h,.05*h,m,n=5,bands=2)


def mairie(rng):
    """The small block of the row: a plain pale front, and in its middle the doorway with Puget's two Atlantes of 1657."""
    f = repere(quai,'Mairie d honneur',-1.55,4.5)
    w, l, m = 3.1, 1.9, 'Calcaire'
    z1, z2, z3 = .52, .98, 1.3
    loop = rect(w,l)
    prisme(f,loop,-.1,z3,'Pierre de taille')
    f.box(0.,-.012,.03,w+.03,.05,.14,m)
    for z in (z1,z2):
        f.box(0.,-.012,z,w+.03,.05,.035,m)
    corniche(f,loop,z3+.02,m,.09,.07)
    n = 7
    for i in range(n):
        x = (w-.24)*((i+.5)/n-.5)
        if i != n//2:
            baie(f,x,.0,.24,.27,.022,m,vitres[rng.choice((3,4,5))])
            panneau(f,x,-.02,.2,.012,.38,'Châssis')
            f.box(x,-.02,z1+.31,.24,.03,.02,m)
        croisee(f,x,z1+.08,.17,.28,rng,cadre=m,chaud=True)
        croisee(f,x,z2+.08,.15,.15,rng,cadre=m,chaud=True)
    for x in np.linspace(-w*.5+.06,w*.5-.06,n+1).tolist():
        f.box(x,-.014,(z1+z3)*.5,.05,.03,z3-z1-.06,m)
    balustrade(f,(-w*.5+.03,.03),(-.42,.03),z3+.02,.13,m)
    balustrade(f,(.42,.03),(w*.5-.03,.03),z3+.02,.13,m)
    f.face([(*p,z3+.03) for p in elargi(loop,-.05)],'Toit-terrasse')
    # The clock in a low gable, and three flagstaffs.
    f.box(0.,.1,z3+.18,.62,.16,.34,m)
    f.prism([(-.36,z3+.35),(.36,z3+.35),(0.,z3+.5)],.0,.2,m)
    f.tube((0.,.03,z3+.19),(0.,-.004,z3+.19),.115,'Bronze',n=16)
    f.tube((0.,.0,z3+.19),(0.,-.012,z3+.19),.098,'Cadran',n=16)
    for a,r in ((.5,.05),(-1.1,.078)):
        f.beam((0.,-.016,z3+.19),(r*sin(a),-.016,z3+.19+r*cos(a)),.011,.005,'Noir')
    # The doorway of the old town hall. The balcony rests on the two Atlantes.
    g = f.child(0.,-.02)
    g.box(0.,.0,.27,1.06,.06,.56,m)
    g.box(0.,-.012,.23,.44,.06,.48,'Calcaire')
    panneau(g,0.,-.046,.2,.34,.4,'Porte')
    panneau(g,0.,-.05,.2,.014,.4,'Noir')
    baie(g,0.,.34,.34,.06,.03,'Marbre',vitres[4],d=-.042)
    for s in (-1,1):
        g.box(s*.36,-.12,.055,.2,.2,.15,m)
        atlante(reduit(g.child(s*.36,-.12,.13),1.),.42,s)
    g.box(0.,-.14,.585,1.12,.34,.05,'Marbre')
    g.box(0.,-.14,.55,1.02,.27,.03,m)
    balustrade(g,(-.52,-.28),(.52,-.28),.61,.15,'Marbre',.08)
    for s in (-1,1):
        g.box(s*.54,-.13,.685,.035,.28,.15,'Marbre')
    for x,campo in ((-.36,('2a4a9a','f8f6f0','cf2b36')),(0.,('2a4a9a',)),(.36,('f2c637','2a4a9a'))):
        g.tube((x,-.26,.7),(x,-.62,1.06),.009,'Blanc',n=4)
        tricolour('Mairie • drapeaux',*monde(g,x,-.6),1.04,.3,campo,radians(quai[2]-28.),vertical=True)


def genie(rng):
    """The Genius of Navigation of 1847. A bronze nude on a white marble base, his left hand raised towards the open sea."""
    f = repere(quai,'Génie de la Navigation',-.3,.95,.02)
    m, b = 'Marbre', 'Bronze'
    for r,z in ((.46,.05),(.38,.1)):
        f.box(0.,0.,z-.025,2*r,2*r,.05,'Pierre du quai')
    f.box(0.,0.,.15,.56,.56,.1,m)
    f.box(0.,0.,.42,.44,.44,.46,m)
    for s in (0.,90.,180.,270.):
        g = f.child(0.,0.,0.,s)
        panneau(g,0.,-.224,.42,.34,.34,'Chaux')
        for x,z,w,h in ((-.08,.4,.08,.2),(.03,.44,.07,.24),(.1,.36,.06,.14),(-.01,.31,.24,.03)):
            g.box(x,-.226,z,w,.014,h,m)
    f.box(0.,0.,.67,.54,.54,.05,m)
    f.box(0.,0.,.71,.46,.46,.04,m)
    f.box(0.,0.,.75,.34,.34,.05,b)
    # He looks out to sea, a little to the right, so that the arm stands clear of the body.
    k, h = f.child(0.,0.,.77,14.), 1.12
    def limb(points, mat=b, n=8):
        for (p,r),(q,s) in zip(points,points[1:]):
            k.tube(tuple(v*h for v in p),tuple(v*h for v in q),r*h,mat,s*h,n=n)
            k.lump(*(v*h for v in q),s*h*1.01,s*h*1.01,s*h*1.01,mat,n=n,bands=3)
    # Weight on his right leg, the left one a step ahead.
    limb((((-.06,.02,.02),.032),((-.068,.018,.27),.047),((-.05,.0,.5),.074)))
    limb((((.085,-.1,.02),.03),((.082,-.07,.26),.046),((.05,-.01,.5),.072)))
    for x,d in ((-.062,-.03),(.09,-.15)):
        k.box(x*h,d*h,.013*h,.052*h,.13*h,.03*h,b)
    limb((((0.,.0,.48),.1),((.0,-.006,.6),.083),((.002,-.018,.76),.122),((.0,-.01,.82),.075)),n=10)
    for s in (-1,1):
        k.lump(s*.055*h,-.085*h,.755*h,.055*h,.045*h,.042*h,b,n=7)
    limb((((0.,-.01,.82),.042),((.005,-.02,.885),.038)))
    k.lump(.012*h,-.028*h,.94*h,.05*h,.06*h,.068*h,b,n=9,bands=5)
    k.lump(.01*h,-.008*h,.965*h,.058*h,.062*h,.052*h,b,Random(3),n=9,bands=4)
    # The left arm points over the harbour, the right one rests on the tiller behind him.
    limb((((.12,-.01,.79),.043),((.255,-.13,.845),.033),((.36,-.28,.915),.022)))
    k.tube((.36*h,-.28*h,.915*h),(.41*h,-.36*h,.94*h),.016*h,b,.006*h,n=5)
    limb((((-.12,.0,.79),.043),((-.215,.05,.63),.034),((-.2,.0,.48),.024)))
    k.beam((-.2*h,.02*h,.0),(-.2*h,.0,.56*h),.04*h,.03*h,b)
    # A cloak falls from his shoulder down to the plinth.
    points = [((-.1+.24*u)*h,(.085+.02*sin(9.*u+3.*t)+.03*t)*h,(.8-.78*t)*h) for t in (0.,.33,.66,1.) for u in (0.,.25,.5,.75,1.)]
    k.shape(points,[(5*j+i,5*j+5+i,5*j+6+i,5*j+1+i) for j in range(3) for i in range(4)],b)
    k.shape([(x,d+.012*h,z) for x,d,z in points],[(5*j+i,5*j+1+i,5*j+6+i,5*j+5+i) for j in range(3) for i in range(4)],b)


# --- Quays, moles and the jetty ----------------------------------------------------------------

coin = 9.4, -9.2                        # the front corner of the east quay
racine, pointe, flanc = (-10.4,-.6), (-3.9,-13.4), .72          # the mole between the naval basin and the old harbour
tete, amorce, large = (1.9,-45.6), (27.,-24.), 1.25             # the jetty near the viewer, from its light to the right edge
rive = [poste(quai,-50.,0.), poste(quai,8.9,0.), coin, (52.,-9.2+42.6*sin(radians(quai[2])))]


def mur_de_quai(f, a, b, z=0.):
    """The wall below a quay's edge, wet at its foot, and the coping stones on top. The water lies on the right of a-b."""
    f.face([(*a,mer-.9),(*b,mer-.9),(*b,mer+.12),(*a,mer+.12)],'Mur mouillé')
    f.face([(*a,mer+.12),(*b,mer+.12),(*b,z),(*a,z)],'Mur du quai')


def bordure(name, a, b, z=.02, large_=.26):
    """Coping stones along the edge a-b, on its land side."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    u, v = -(b[1]-a[1])/n*large_, (b[0]-a[0])/n*large_
    Frame(name).face([(*a,z),(*b,z),(b[0]+u,b[1]+v,z),(a[0]+u,a[1]+v,z)],'Pierre du quai')


def sols():
    """The land on this side of the old town: the promenade, the roadway behind it and the quays of the east side."""
    f, w = Frame('Road bed'), Frame('Quais • murs')
    a, b, c, e = rive
    for p,q in zip(rive,rive[1:]):
        mur_de_quai(w,p,q,.02)
        bordure('Quay coping',p,q)
    s, r = sin(radians(quai[2])), cos(radians(quai[2]))
    far = 8.2
    f.face([(*poste(quai,-50.,.02),-.09),(*poste(quai,8.9,.02),-.09),(*poste(quai,8.9,far),-.09),(*poste(quai,-50.,far),-.09)],'Bitume')
    f.face([(c[0]+.02,c[1]+.02,-.09),(e[0],e[1]+.02,-.09),(*poste(quai,52.,.02),-.09),(*poste(quai,8.9,.02),-.09)],'Bitume')
    f.face([(*poste(quai,8.9,.02),-.09),(*poste(quai,52.,.02),-.09),(*poste(quai,52.,far),-.09),(*poste(quai,8.9,far),-.09)],'Bitume')
    g = repere(quai,'Quay • paving • quai Cronstadt')
    g.face([(-13.6,.26,.006),(8.98,.26,.006),(8.98,4.9,.006),(-13.6,4.9,.006)],'Dalles')
    for u in np.arange(-13.2,8.5,1.72).tolist():
        g.face([(u-.045,.27,.011),(u+.045,.27,.011),(u+.045,3.5,.011),(u-.045,3.5,.011)],'Dalles claires')
    for v in (.62,2.05,3.42):
        g.face([(-13.5,v,.014),(8.6,v,.014),(8.6,v+.07,.014),(-13.5,v+.07,.014)],'Dalles claires')
    # The promenade goes on in front of the third block. Squares by the stadium and by the gate of the arsenal.
    k = repere(quai,'Quay • paving • est')
    k.face([(8.98,.02,.006),(16.1,.02,.006),(16.1,4.9,.006),(8.98,4.9,.006)],'Dalles')
    for u in np.arange(9.7,16.,1.72).tolist():
        k.face([(u-.045,.03,.011),(u+.045,.03,.011),(u+.045,3.5,.011),(u-.045,3.5,.011)],'Dalles claires')
    k.face([(16.9,-1.5,.002),(31.,-1.5,.002),(31.,1.62,.002),(16.9,1.62,.002)],'Pierre grise')
    k.face([(15.2,5.6,-.02),(16.55,5.6,-.02),(16.55,8.1,-.02),(15.2,8.1,-.02)],'Pierre grise')
    m = repere(quai,'Quay • paving • arsenal')
    m.face([(-18.6,2.5,-.03),(-13.7,2.5,-.03),(-13.7,6.,-.03),(-18.6,6.,-.03)],'Pierre grise')
    m.face([(-15.3,2.52,-.024),(-14.3,2.52,-.024),(-14.3,5.98,-.024),(-15.3,5.98,-.024)],'Dalles claires')
    # Kerbs below the edges of the paving that look towards the viewer.
    t = repere(quai,'Quais • murs')
    for u0,u1,v,z in ((8.98,16.1,.02,.006),(16.9,31.,-1.5,.002),(-18.6,-13.7,2.5,-.03),(15.2,16.55,5.6,-.02)):
        t.face([(u0,v,-.1),(u1,v,-.1),(u1,v,z),(u0,v,z)],'Pierre du quai')
    for u,v0,v1,z in ((16.1,.02,4.9,.006),(8.98,-.01,.26,.006)):
        t.face([(u,v0,-.1),(u,v1,-.1),(u,v1,z),(u,v0,z)],'Pierre du quai')
    # The east quay with its walk, and the wide apron of the ferries.
    h = Frame('Quay • paving • quai est')
    h.face([(c[0]+.3,c[1]+.3,.004),(c[0]+2.1,c[1]+.42,.004),(b[0]+2.1,b[1]+.15,.004),(b[0]+.26,b[1]+.02,.004)],'Dalles')
    h.face([(c[0]+2.1,c[1]+.42,.002),(e[0],e[1]+.3,.002),(e[0],e[1]+2.6,.002),(c[0]+2.1,c[1]+2.7,.002)],'Pierre grise')


def mole(rng):
    """The old mole between the naval basin and the harbour of the yachts, with the red light at its end."""
    (x0,d0), (x1,d1) = racine, pointe
    l = hypot(x1-x0,d1-d0)
    f = Frame('Quay • paving • môle',x0,d0,0.,degrees(atan2(x1-x0,d0-d1)))
    e = flanc
    f.face([(-e+.16,-l+.16,.012),(e-.16,-l+.16,.012),(e-.16,1.4,.012),(-e+.16,1.4,.012)],'Pavés')
    f.child(name='Road bed').face([(-e+.03,-l+.03,-.06),(e-.03,-l+.03,-.06),(e-.03,1.4,-.06),(-e+.03,1.4,-.06)],'Bitume')
    c, w = f.child(name='Quay coping'), f.child(name='Quais • murs')
    for s in (-1,1):
        c.box(s*(e-.09),-l*.5,.0,.18,l,.05,'Pierre du quai')
    c.box(0.,-l+.09,.0,2*e-.36,.18,.05,'Pierre du quai')
    for a,b in (((-e,1.),(-e,-l)),((-e,-l),(e,-l)),((e,-l),(e,1.))):
        mur_de_quai(w,a,b,-.026)
    g = f.child(name='Môle • mobilier')
    feu_de_port(g.child(0.,-l+.6,.02),1.15,'Feu rouge','ff3a28')
    for i in range(9):
        for s in (-1,1):
            bitte(g,s*(e-.24),-1.6-1.4*i)
    for i in range(3):
        lampadaire(g.child(-.38,-2.6-3.9*i,.02,90.),1.15,1,True,4.)
    for i in range(2):
        banc(g.child(.25,-4.4-4.2*i,.02,90.))
    passants(f.child(name='Passants'),[(rng.uniform(-.34,.4),-rng.uniform(.8,l-1.1),.02,rng.choice((1,2,2,3))) for _ in range(12)],rng)


def feu_de_port(f, h, mat, teinte):
    """A harbour light: a white tower on an octagonal base, its head and gallery in the colour of the light."""
    tour(f,[(0.,.25*h),(.1*h,.24*h),(.12*h,.19*h),(.16*h,.13*h)],'Pierre du quai',8)
    tour(f,[(.14*h,.115*h),(.62*h,.078*h)],'Blanc',12,lid=False)
    tour(f,[(.62*h,.08*h),(.66*h,.14*h),(.685*h,.14*h)],mat,12)
    garde = [(.13*h*cos(2*pi*i/8),.13*h*sin(2*pi*i/8)) for i in range(8)]
    for a,b in zip(garde,garde[1:]+garde[:1]):
        f.tube((*a,.685*h),(*a,.77*h),.006*h,'Blanc',n=3)
        f.tube((*a,.77*h),(*b,.77*h),.006*h,'Blanc',n=3)
    tour(f,[(.685*h,.06*h),(.75*h,.06*h),(.76*h,.075*h),(.88*h,.075*h),(.9*h,.09*h),(.98*h,.02*h),(1.02*h,.006*h)],mat,12)
    panneau(f,0.,-.118*h,.27*h,.075*h,.17*h,'Porte')
    f.light('Feu de port',(0.,-.24*h,.86*h),1.1*h*h,.07*h,teinte)


def bitte(f, x, d, z=.02, k=1.):
    tour(f,[(z,.055*k),(z+.08*k,.04*k),(z+.11*k,.07*k),(z+.14*k,.055*k)],'Fonte',7,x=x,d=d)


def lampadaire(f, h=1., globes=2, allume=True, watt=4.):
    """A lamp post with one or two lanterns on curved arms."""
    tour(f,[(0.,.07*h),(.05*h,.07*h),(.08*h,.04*h),(.22*h,.02*h),(.84*h,.014*h)],'Fonte',6)
    for s in ((-1,1) if globes == 2 else (1,)):
        q = s*.17*h
        f.line([(0.,0.,.8*h),(.5*q,0.,.93*h),(q,0.,.94*h)],.011*h,'Fonte',n=4)
        tour(f,[(.875*h,.035*h),(.92*h,.06*h),(.95*h,.025*h)],'Fonte',7,lid=False,x=q)
        f.lump(q,0.,.87*h,.04*h,.04*h,.03*h,'Lanterne',n=7,bands=2)
    if allume:
        f.light('Lampadaire',(0.,-.02,.8*h),watt*h*h,.12*h,'ffc27c')


def banc(f, w=.42):
    f.box(0.,0.,.085,w,.12,.02,'Teck')
    f.box(0.,.06,.15,w,.015,.08,'Teck')
    for s in (-1,1):
        f.box(s*w*.4,.01,.04,.025,.11,.08,'Fonte')


def parasol(f, r, toile, h=.44):
    """A café table with chairs under a sunshade."""
    f.tube((0.,0.,0.),(0.,0.,h+.09),.009,'Bois',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.1)],toile)
    tablee(f)


def tablee(f, tour_=0.):
    f.tube((0.,0.,.12),(0.,0.,.135),.075,'Blanc',n=8)
    f.tube((0.,0.,0.),(0.,0.,.12),.01,'Fonte',n=3)
    for i in range(3):
        a = 2.1*i+tour_
        x, d = .15*cos(a), .15*sin(a)
        f.box(x,d,.07,.065,.065,.015,'Teck')
        f.box(x*1.25,d*1.25,.12,.05+.02*abs(sin(a)),.05+.02*abs(cos(a)),.1,'Teck')


def passant(f, rng, h=.3):
    """Someone on a stroll."""
    h *= rng.uniform(.88,1.1)
    haut = rng.choice(('Blanc','Blanc','Bleu','Rouge','Jaune','Azur','Vert','Rose','Lavande','Bleu nuit','Orange','Turquoise'))
    bas, peau = rng.choice(('Bleu nuit','Bleu nuit','Chaux','Porte','Zinc')), rng.choice(('Peau','Peau','Peau','Peau brune'))
    pas = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*pas,0.),(s*.045*h,0.,.46*h),.045*h,bas,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*pas,.44*h),.03*h,peau,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,haut,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,peau,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cheveux','Cheveux','Bois','Gravier','Blanc')),.045*h,n=6)


def passants(f, spots, rng, h=.3):
    """Couples and small groups around (x, d, z, how many) of a frame."""
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.17
            passant(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def pecheur(f, rng, h=.3, loin=1.1):
    """An angler at the edge, his rod over the water in front of him."""
    passant(f,rng,h)
    f.tube((.1*h,-.1*h,.55*h),(.14*h,-loin*.7,1.9*h),.006,'Noir',.003,n=3)
    f.tube((.14*h,-loin*.7,1.9*h),(.15*h,-loin,-.4),.002,'Châssis',n=3)


def jetee(rng):
    """The jetty near the viewer: a paved walk behind a low parapet, boulders on the side of the open sea and the green light at its head."""
    (x0,d0), (x1,d1), e = tete, amorce, large
    l = hypot(x1-x0,d1-d0)
    base = x0, d0, degrees(atan2(d1-d0,x1-x0))
    f = repere(base,'Quay • paving • jetée')
    f.face([(.1,-e+.3,.012),(l,-e+.3,.012),(l,e-.16,.012),(.1,e-.16,.012)],'Dalles claires')
    f.child(name='Road bed').face([(-.6,-e+.05,-.05),(l,-e+.05,-.05),(l,e-.03,-.05),(-.6,e-.03,-.05)],'Pierre grise')
    c, w = f.child(name='Quay coping'), f.child(name='Quais • murs')
    c.box(l*.5,e-.09,.0,l,.18,.05,'Pierre du quai')
    for a,b in (((l,e),(0.,e)),((0.,-e),(l,-e))):
        mur_de_quai(w,a,b,-.026)
    # The round head carries the light.
    n = 14
    ring = [(-e*sin(pi*i/n),e*cos(pi*i/n)) for i in range(n+1)]
    for a,b in zip(ring,ring[1:]):
        mur_de_quai(w,a,b,.025)
        k = 1.-.18/e
        c.face([(*b,.025),(k*b[0],k*b[1],.025),(k*a[0],k*a[1],.025),(*a,.025)],'Pierre du quai')
    f.face([(.1,(1.-.18/e)*e,.012)]+[((1.-.18/e)*x,(1.-.18/e)*d,.012) for x,d in ring]+[(.1,-(1.-.18/e)*e,.012)],'Dalles claires')
    g = f.child(name='Jetée • mobilier')
    # A low parapet on the side of the open sea.
    g.box(l*.5+1.,-e+.16,.1,l-2.,.16,.24,'Mur du quai')
    g.box(l*.5+1.,-e+.16,.235,l-1.96,.22,.05,'Pierre du quai')
    feu_de_port(g.child(.1,.1,.02,-base[2]),1.6,'Feu vert','35ff94')
    for i in range(10):
        bitte(g,1.4+1.7*i,e-.27,.02,1.25)
    for i in range(6):
        lampadaire(g.child(2.6+3.4*i,-e+.42,.02,90.),1.35,1,i < 5,4.5)
    for i in range(5):
        banc(g.child(4.4+3.4*i,e-.62,.02,0.),.5)
    # Boulders, larger near the water.
    r = f.child(name='Jetée • enrochement')
    for i in range(330):
        s = l*rng.random()*.97+.3 if i > 44 else -rng.random()*1.2
        q = rng.random()**1.25
        size = rng.uniform(.18,.33)
        if s > 0.:
            x, d = s, -e-.06-1.15*q
        else:
            a = pi*(.62+.4*rng.random())
            x, d = (e+.05+.8*q)*-sin(a), (e+.05+.8*q)*cos(a)
        r.lump(x,d,mer+.42*(1.-q)-.08,size,size*rng.uniform(.7,1.),size*rng.uniform(.6,.9),('Enrochement','Calcaire','Pierre grise','Enrochement')[i%4],rng,n=7,bands=4)
    vie_de_la_jetee(f,l,e,rng)


def vie_de_la_jetee(f, l, e, rng):
    """Anglers, walkers, a cyclist and the gear of the fishermen on the jetty."""
    g = f.child(name='Passants • jetée')
    for s,turn in ((.9,176.),(3.3,184.),(7.6,172.)):
        pecheur(g.child(s,e-.16,.02,turn),rng,.33,1.2)
    pecheur(g.child(-.72,.55,.02,250.),rng,.33,1.1)
    passants(g,[(1.7,-.35,.02,2),(2.5,.3,.02,1),(5.1,.1,.02,3),(6.6,-.3,.02,2),(8.9,.35,.02,2),(10.6,-.2,.02,2),(12.4,.2,.02,3),(14.6,-.1,.02,2),(16.8,.3,.02,2),(19.,0.,.02,3),(21.5,.2,.02,2)],rng,.33)
    h = f.child(name='Jetée • mobilier')
    # Lobster pots, crates, a heap of net and a bicycle.
    for x,d in ((3.9,.72),(4.15,.66),(4.02,.7)):
        h.tube((x,d,.09),(x+.17,d+.05,.09),.075,'Vert sombre',n=8)
    for i,(x,d,z) in enumerate(((4.7,.74,.06),(4.98,.72,.06),(4.84,.73,.16))):
        h.box(x,d,z,.24,.17,.09,('Azur','Orange','Blanc')[i])
    h.lump(5.5,.68,.05,.26,.17,.09,'Turquoise',rng,n=9,bands=3)
    h.lump(5.62,.7,.1,.13,.1,.07,'Orange',rng,n=8,bands=3)
    velo(h.child(9.7,-.1,.02,172.),rng)


def velo(f, rng, cycliste=True):
    for s in (-.13,.13):
        f.tube((s,-.006,.075),(s,.006,.075),.075,'Pneu',n=12)
        f.tube((s,-.008,.075),(s,.008,.075),.062,'Pierre du quai',n=12)
    for a,b in (((-.13,.075),(-.03,.17)),((-.03,.17),(.09,.18)),((.09,.18),(.13,.075)),((-.03,.17),(0.,.07)),((0.,.07),(.09,.18)),((-.13,.075),(0.,.07))):
        f.tube((a[0],0.,a[1]),(b[0],0.,b[1]),.007,'Rouge',n=4)
    f.box(-.04,0.,.2,.06,.03,.012,'Noir')
    f.tube((.09,-.04,.215),(.09,.04,.215),.006,'Noir',n=4)
    if cycliste:
        f.tube((-.04,0.,.2),(.02,0.,.34),.036,'Jaune',.042,n=6)
        f.lump(.035,0.,.4,.026,.024,.032,'Peau',n=6)
        f.lump(.03,0.,.42,.032,.03,.022,'Rouge',n=6)
        for s in (-1,1):
            f.tube((.015,s*.035,.32),(.09,s*.035,.22),.011,'Peau',n=3)
            f.tube((-.03,s*.02,.21),(.03,s*.02,.13+.03*s),.018,'Bleu nuit',n=4)
            f.tube((.03,s*.02,.13+.03*s),(0.,s*.02,.05+.03*s),.014,'Peau',n=3)


# --- Planting ----------------------------------------------------------------------------------

def palmier(f, h, rng):
    """A date palm of the quay: a slim trunk, arching fronds and a skirt of old ones."""
    lean, r = rng.uniform(-.05,.05)*h, .034*h**.7
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.2,'Stipe',r*.86,n=6)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.86,'Stipe',r*.95,n=6)
    crown = f.child(lean,0.,h,name='Crown clusters • palmiers')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,r*1.7,r*1.7,r*1.9,'Palme 1',rng,n=6)
    count = 19
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .47*h**.45*rng.uniform(.86,1.12)*(1.-.2*y)
        mat = 'Palme %d'%min(6,int(.8+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.42+.8*y)*t-(1.12-.55*y)*t*t)
        spine = [at(j/5) for j in range(6)]
        for j in range(5):
            p, q = spine[j], spine[j+1]
            u, v = [.075*length*sin(pi*(.08+.9*k/5)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if j:
                    leaf(crown,p,length*(.3-.024*j),length*.05,a+s*(1.15-.08*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbre(f, name, family, h, r, rng, count=6, flat=.7, trunk=True):
    """A broadleaf or pine crown of leafy sprays on a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Écorce',.03*h**.7,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.5,.68)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.08),'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def pin(f, h, rng, count=6):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Écorce',.012*h**.7,n=4)
    arbre(f,'Pinus pinea','Pin',h,.45*h,rng,count,.34)


def jardiniere(f, w, rng, fleur=0, h=.16):
    """A long planter with a low hedge and flowers."""
    f.box(0.,0.,h*.5,w,.2,h,'Béton clair')
    f.box(0.,0.,h+.004,w-.04,.16,.012,'Terre')
    g = f.child(name='Terrace flowers • quai')
    n = max(2,round(w/.17))
    for i in range(n):
        x = w*((i+.5)/n-.5)
        g.spray(x,rng.uniform(-.02,.02),h+.07,.1,.09,.09,'Platane %d'%rng.randint(1,3),rng,n=5)
        g.lump(x+rng.uniform(-.05,.05),-.05,h+.13,.045,.045,.04,'Fleur %d'%(fleur if i%3 else (fleur+2)%4),rng,n=5,bands=2)


# --- Boats ---------------------------------------------------------------------------------------

def coque(f, l, b, ton, liston, *, creux=.143, pointue=False, pont='Teck', fond='Carène'):
    """A hull along x with her bow towards +x: antifouling, topsides, a coloured sheer strake and the deck."""
    if pointue:
        lignes = ((-.5,.03,1.3),(-.43,.42,1.1),(-.3,.78,.95),(-.1,.98,.85),(.1,1.,.85),(.28,.8,.97),(.41,.45,1.14),(.5,.03,1.4))
    else:
        lignes = ((-.5,.8,.92),(-.36,.94,.86),(-.16,1.,.82),(.06,.98,.84),(.25,.78,.92),(.4,.43,1.05),(.51,.015,1.24))
    avant = None
    for u,k,h in lignes:
        r, top = b*.5*k, creux*l*h
        cotes = [[(u*(.95 if j == 0 else .98 if j == 1 else 1.)*l,s*r*w,z) for j,(w,z) in enumerate(((.3,-.1*l),(.9,.018*l),(1.,.7*top),(1.03,top)))] for s in (-1,1)]
        if avant:
            for m,c in enumerate(cotes):
                for j,tone in enumerate((fond,ton,liston)):
                    q = [avant[m][j],c[j],c[j+1],avant[m][j+1]]
                    f.face(q[::-1] if m else q,tone)
            f.face([avant[0][-1],cotes[0][-1],cotes[1][-1],avant[1][-1]],pont)
        else:
            f.face(cotes[0]+cotes[1][::-1],ton)
        avant = cotes


def hublots(f, l, w, x, z, n, h, choix=(3,4,5,2), part=.66):
    """Rows of windows on both sides of a deckhouse of length l and width w, centred on x."""
    for s in (-1,1):
        g = f.child(x,s*w*.5,0.,90.+90.*s)
        for i in range(n):
            panneau(g,((i+.5)/n-.5)*l,-.005,z,l/n*part,h,vitres[choix[(i*3+int(z*50))%len(choix)]])


def toile(f, at, m, k, teinte):
    """A sail given by at(u, t), u from the luff to the leech and t from the foot to the head."""
    grid = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],teinte(j,m) if callable(teinte) else teinte)
    return grid


def voilier(f, l, liston, rng, *, vent=0., robe='Blanc', bande='tiers', pres=False):
    """A cruising yacht. Under sail vent is the side her sails fill to, at her berth she lies under a boom cover."""
    coque(f,l,.29*l,robe,liston)
    low, up = [(-.14*l,-.08*l),(.2*l,-.062*l),(.29*l,-.026*l),(.29*l,.026*l),(.2*l,.062*l),(-.14*l,.08*l)], [(-.135*l,-.066*l),(.14*l,-.05*l),(.2*l,-.02*l),(.2*l,.02*l),(.14*l,.05*l),(-.135*l,.066*l)]
    z0, z1 = .11*l, .172*l
    for i in range(6):
        j = (i+1)%6
        f.face([(*low[i],z0),(*low[j],z0),(*up[j],z1),(*up[i],z1)],'Verre' if i in (0,4) and pres else 'Blanc')
    f.face([(*p,z1) for p in up],'Blanc')
    if not pres:
        for s in (-1,1):
            panneau(f.child(.01*l,s*.078*l,0.,90.+90.*s),0.,.0,.146*l,.22*l,.02*l,'Verre')
    f.box(-.29*l,0.,.124*l,.25*l,.14*l,.02*l,'Teck')
    for s in (-1,1):
        f.box(-.28*l,s*.088*l,.137*l,.27*l,.025*l,.04*l,'Blanc')
    mx, haut = .09*l, 1.3*l
    f.tube((mx,0.,.1*l),(mx,0.,haut),.0125*l,'Toile' if l < 2. else 'Inox',.009*l,n=5)
    for h,w in ((.56,.09),(.92,.065)):
        f.tube((mx,-w*l,h*l),(mx,w*l,h*l),.0045*l,'Inox',n=3)
    f.tube((-.36*l,0.,.15*l),(-.39*l,0.,.24*l),.012*l,'Inox',n=4)
    if pres:
        for s in (-1,1):
            f.line([(mx,s*.135*l,.13*l),(mx,s*.09*l,.56*l),(mx,s*.065*l,.92*l),(mx,0.,1.24*l)],.0022*l,'Zinc',n=3)
            f.line([(-.46*l,s*.115*l,.19*l),(-.1*l,s*.14*l,.18*l),(.25*l,s*.105*l,.19*l),(.46*l,s*.02*l,.23*l)],.0028*l,'Inox',n=3)
            for x,y in ((-.46,.115),(-.28,.13),(-.1,.14),(.08,.135),(.25,.105),(.4,.055)):
                f.tube((x*l,s*y*l,.11*l),(x*l,s*y*l,.19*l),.003*l,'Inox',n=3)
        f.tube((-.49*l,0.,.13*l),(mx,0.,haut),.0022*l,'Zinc',n=3)
    if not vent:
        # Boom cover, rolled headsail and sometimes a spray hood.
        f.tube((mx-.01*l,0.,.27*l),(-.35*l,0.,.285*l),.026*l,liston if liston != 'Blanc' else 'Bâche',.02*l,n=6)
        f.tube((.49*l,0.,.19*l),(mx+.01*l,0.,1.2*l),.013*l,rng.choice(('Toile','Toile',liston)),.006*l,n=4)
        f.box(-.14*l,0.,.2*l,.1*l,.15*l,.06*l,rng.choice(('Bâche',liston,'Toile')))
        return
    # A white masthead lamp and two coloured running lights. On the longer
    # boats the mainsail catches a little light from the cockpit too.
    f.lump(mx,0.,haut+.012*l,.014*l,.014*l,.018*l,'Ampoule',n=6,bands=2)
    for sign,feu_ in ((-1,'Feu rouge'),(1,'Feu vert')):
        f.box(.4*l,sign*.058*l,.19*l,.03*l,.018*l,.02*l,feu_)
    if pres:
        f.light('Voilier • cockpit',(-.23*l,-vent*.14*l,.22*l),.13*l*l,.055*l,'ffdc9b',(-.14*l,.02*l,.46*l))
        for i in range(4):
            f.box((.12-.067*i)*l,-vent*.076*l,.149*l,.039*l,.008*l,.017*l,'Hublots')
    v = vent
    f.tube((mx,0.,.24*l),(-.38*l,.11*v*l,.25*l),.01*l,'Inox',n=5)
    m, k = (12,7) if pres else (7,4)
    def teinte(j, n):
        t = (j+.5)/n
        return liston if (bande == 'tiers' and .18 < t < .36) or (bande == 'tête' and t > .7) or (bande == 'raies' and j%3 == 1) else 'Toile'
    def grand(u, t):
        fin = (-.37+.42*t)*l-.05*l*sin(pi*t)
        x = mx-.012*l+(fin-mx+.012*l)*u
        return x, v*l*((.11*(1.-t)+.004)*u+.075*sin(pi*u**.8)*(1.-t)**.55*(.35+.65*min(1.,3.*t+.3))), (.27+1.*t-.012*u*(1.-t))*l
    def foc(u, t):
        a = (.48+(mx/l+.04-.48)*t)*l
        b = (-.05+(mx/l+.025+.05)*t)*l
        return a+(b-a)*u, v*l*(.12*(1.-t)*u+.08*sin(pi*u**.8)*(1.-t)**.55*(.35+.65*min(1.,3.*t+.3))), (.17+1.*t+.02*u*(1.-t))*l
    toile(f,grand,m,k,teinte)
    toile(f,foc,m,k,'Toile')
    if pres:
        for j in (2,4,6,8,10):
            for at in (grand,foc):
                f.line([at(i/6,j/m) for i in range(7)],.0022*l,'Couture',n=3)
    f.line([(-.3*l,.09*v*l,.245*l),(-.27*l,0.,.14*l)],.003*l,'Toile',n=3)


def pointu(f, l, ton, liston, rng, *, voile=None, taud=None):
    """A pointu, the double-ended wooden boat of these harbours, with her tall stem post and a lateen yard."""
    coque(f,l,.36*l,ton,liston,creux=.155,pointue=True)
    f.box(-.03*l,0.,.134*l,.52*l,.2*l,.012*l,'Bois')
    for u in (-.24,.0,.2):
        f.box(u*l,0.,.148*l,.05*l,.27*l,.02*l,liston)
    f.tube((.485*l,0.,.18*l),(.51*l,0.,.33*l),.02*l,liston,.015*l,n=5)
    f.lump(.512*l,0.,.34*l,.024*l,.024*l,.024*l,'Blanc',n=6)
    f.tube((-.485*l,0.,.18*l),(-.5*l,0.,.27*l),.017*l,liston,n=5)
    for s in (-1,1):
        f.line([(-.38*l,s*.105*l,.182*l),(-.1*l,s*.183*l,.155*l),(.12*l,s*.186*l,.156*l),(.36*l,s*.11*l,.192*l)],.01*l,'Blanc',n=4)
    f.box(-.12*l,0.,.19*l,.14*l,.13*l,.08*l,'Blanc')
    mx, haut = .1*l, .74*l
    f.tube((mx,0.,.13*l),(mx+.015*l,0.,haut),.017*l,'Bois',.012*l,n=5)
    if voile:
        # The yard crosses the mast at a slant and the sail hangs from it.
        a, b, c = (.5*l,-.02*l,.3*l), (-.42*l,.06*l,1.22*l), (-.4*l,.2*l,.3*l)
        def at(u, t):
            p = [a[i]+(b[i]-a[i])*u for i in range(3)]
            q = [a[i]+(c[i]-a[i])*u for i in range(3)]
            return tuple(q[i]+(p[i]-q[i])*t+(.13*l*sin(pi*t)*sin(pi*u*.85) if i == 1 else 0.) for i in range(3))
        toile(f,at,6,8,voile)
        f.tube((.55*l,-.03*l,.25*l),(-.45*l,.062*l,1.25*l),.013*l,'Bois',.008*l,n=5)
        f.lump(-.45*l,.062*l,1.255*l,.017*l,.017*l,.022*l,'Ampoule',n=6,bands=2)
        f.lump(-.24*l,-.115*l,.19*l,.023*l,.023*l,.035*l,'Lanterne',n=6,bands=2)
        f.light('Pointu • fanal',(-.21*l,-.16*l,.23*l),.26*l*l,.051*l,'ffbb56',(-.12*l,.04*l,.46*l))
    else:
        f.tube((.42*l,.01*l,.42*l),(-.44*l,.01*l,.66*l),.026*l,rng.choice(('Toile ocre','Toile','Garance')),.013*l,n=5)
    if taud:
        for s in (-1,1):
            f.face([(-.42*l,0.,.42*l),(-.08*l,0.,.42*l),(-.08*l,s*.16*l,.3*l),(-.42*l,s*.14*l,.3*l)][::-s],taud)
            for x in (-.41,-.09):
                f.tube((x*l,s*.13*l,.15*l),(x*l,s*.14*l,.31*l),.007*l,'Bois',n=3)


def vedette(f, l, liston, rng, *, robe='Blanc'):
    """A motor cruiser with a raked windscreen and a sun deck."""
    coque(f,l,.33*l,robe,liston,creux=.165,pont='Blanc')
    f.box(-.33*l,0.,.16*l,.26*l,.24*l,.02*l,'Teck')
    low, up = [(-.2*l,-.11*l),(.2*l,-.085*l),(.2*l,.085*l),(-.2*l,.11*l)], [(-.17*l,-.09*l),(.06*l,-.075*l),(.06*l,.075*l),(-.17*l,.09*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.15*l),(*low[j],.15*l),(*up[j],.27*l),(*up[i],.27*l)],'Verre')
    f.box(-.06*l,0.,.278*l,.27*l,.2*l,.018*l,'Blanc')
    f.tube((-.15*l,0.,.28*l),(-.18*l,0.,.4*l),.009*l,'Blanc',n=4)
    f.box(-.17*l,0.,.37*l,.03*l,.15*l,.012*l,'Blanc')
    f.box(-.36*l,0.,.185*l,.09*l,.2*l,.05*l,rng.choice(('Bâche','Garance','Toile','Turquoise')))
    if l > 1.8:
        for s in (-1,1):
            f.line([(-.02*l,s*.155*l,.215*l),(.25*l,s*.12*l,.225*l),(.47*l,s*.02*l,.26*l)],.0035*l,'Inox',n=3)


def navette(f, l, rng, ton='Rouge', monde_=True):
    """A ferry of the roadstead: a saloon with big windows, benches in the sun on top and the wheelhouse forward."""
    coque(f,l,.27*l,'Blanc',ton,creux=.1,pont='Blanc')
    f.box(-.06*l,0.,.125*l,.7*l,.215*l,.07*l,ton)
    f.box(-.06*l,0.,.185*l,.695*l,.21*l,.06*l,'Blanc')
    hublots(f,.66*l,.21*l,-.06*l,.182*l,11,.042*l,(3,2,5,4))
    f.box(-.07*l,0.,.221*l,.76*l,.245*l,.014*l,'Blanc')
    f.box(.19*l,0.,.262*l,.12*l,.15*l,.075*l,'Blanc')
    hublots(f,.1*l,.15*l,.19*l,.272*l,2,.034*l,(1,2))
    k = f.child(.25*l,0.,0.,90.)
    for i in (-1,0,1):
        panneau(k,i*.046*l,-.005,.272*l,.038*l,.036*l,'Verre')
    f.box(.19*l,0.,.304*l,.15*l,.18*l,.012*l,ton)
    f.tube((.17*l,0.,.31*l),(.16*l,0.,.43*l),.006*l,'Blanc',n=4)
    f.box(.165*l,0.,.385*l,.012*l,.09*l,.008*l,'Blanc')
    for i in range(6):
        for s in (-1,1):
            f.box((-.39+.085*i)*l,s*.055*l,.243*l,.045*l,.08*l,.03*l,(ton,'Blanc')[i%2])
    for s in (-1,1):
        f.line([(-.44*l,s*.118*l,.285*l),(.11*l,s*.118*l,.285*l)],.003*l,'Blanc',n=3)
        for i in range(9):
            f.tube(((-.44+.069*i)*l,s*.118*l,.226*l),((-.44+.069*i)*l,s*.118*l,.285*l),.0028*l,'Blanc',n=3)
        for i in (0,1):
            f.lump((-.3+.34*i)*l,s*.111*l,.145*l,.018*l,.006*l,.018*l,'Orange',n=8)
    if monde_:
        for i in range(11):
            passant(f.child((-.4+.046*i)*l,(-.075,.02,.08)[i%3]*l,.229*l,rng.uniform(0.,360.)),rng,.066*l)
        passant(f.child(.37*l,0.,.095*l,90.),rng,.066*l)
    f.light('Navette',(0.,0.,.4*l),2.4,.14,'ffc88a')


def pilotine(f, l):
    """The grey pilot launch of the naval port, with her orange rubbing strake and tall wheelhouse."""
    coque(f,l,.33*l,'Gris marine','Gris pont',creux=.17,pont='Gris pont')
    for s in (-1,1):
        f.line([(-.49*l,s*.137*l,.145*l),(-.1*l,s*.17*l,.13*l),(.2*l,s*.14*l,.14*l),(.4*l,s*.074*l,.17*l),(.505*l,s*.004*l,.2*l)],.014*l,'Orange',n=4)
    bloc(f,-.18*l,.2*l,.115*l,.105*l,.14*l,.25*l,'Gris marine',.01*l)
    bloc(f,-.12*l,.17*l,.1*l,.085*l,.25*l,.37*l,'Blanc',.03*l)
    hublots(f,.2*l,.187*l,.03*l,.31*l,3,.06*l,(1,2,0))
    k = f.child(.157*l,0.,0.,90.)
    for i in (-1,0,1):
        panneau(k,i*.052*l,-.004,.31*l,.043*l,.06*l,'Verre')
    f.box(.02*l,0.,.378*l,.3*l,.2*l,.016*l,'Orange')
    f.tube((-.04*l,0.,.38*l),(-.05*l,0.,.6*l),.01*l,'Blanc',n=4)
    f.box(-.045*l,0.,.52*l,.02*l,.16*l,.014*l,'Blanc')
    f.lump(-.05*l,0.,.61*l,.016*l,.016*l,.016*l,'Ampoule',n=5,bands=2)
    for s in (-1,1):
        f.line([(-.45*l,s*.12*l,.25*l),(-.2*l,s*.13*l,.25*l)],.005*l,'Blanc',n=3)
        for x in (-.45,-.33,-.21):
            f.tube((x*l,s*.123*l,.14*l),(x*l,s*.123*l,.25*l),.005*l,'Blanc',n=3)


def mouette(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.09*w,.24*w,.075*w,'Blanc',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.32*w,-.005*w),.035*w,'Jaune',.01*w,n=4)
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Blanc')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.52*w,.02*w,.08*w),(s*.3*w,.03*w,.12*w)][::s],'Gris marine')


# --- Ships -------------------------------------------------------------------------------------

def carene(f, l, b, lignes, tons, pont, *, etrave=.06, creux=.35):
    """The hull of a ship from sections (position, half beam, height of the deck). tons are the colours from the keel to the deck."""
    n, avant = len(tons), None
    for u,k,h in lignes:
        pied = .84 if u < .25 else .62
        rails = [(.5*k,-creux*b*.5)]+[(k*(pied+(1.-pied)*(j/(n-1.))**.8),h*(j/(n-1.))) for j in range(n)]
        cotes = [[((u-etrave*max(0.,(u-.26)/.25)*(1.-max(0.,z)/h))*l,s*b*.5*w,z) for w,z in rails] for s in (-1,1)]
        if avant:
            for m,c in enumerate(cotes):
                for j,tone in enumerate(tons):
                    q = [avant[m][j],c[j],c[j+1],avant[m][j+1]]
                    f.face(q[::-1] if m else q,tone)
            f.face([avant[0][-1],cotes[0][-1],cotes[1][-1],avant[1][-1]],pont)
        else:
            f.face(cotes[0]+cotes[1][::-1],tons[-1])
        avant = cotes


chiffres = {'0':'012456','1':'25','2':'02346','3':'02356','4':'1235','5':'01356','6':'013456','7':'025','8':'0123456','9':'012356'}


def nombre(f, x, d, z, h, text, mat):
    """A number in plain strokes on a wall that looks towards negative depth."""
    w, t = .52*h, .13*h
    barres = dict(zip('0123456',((0.,.5,1),(-.5,.25,0),(.5,.25,0),(0.,0.,1),(-.5,-.25,0),(.5,-.25,0),(0.,-.5,1))))
    for i,c in enumerate(text):
        for e in chiffres[c]:
            u, v, plat = barres[e]
            panneau(f,x+(i-(len(text)-1)*.5)*.86*h+u*w,d-(.004 if plat else .002),z+v*(h-t),w+t if plat else t,t if plat else .5*h,mat)


def fregate(f, l, rng, numero='718', vie=True):
    """A grey frigate with the smooth, sloping sides of her kind: gun, bridge, two closed masts, hangar and flight deck."""
    b, h, g, p = .128*l, .055*l, 'Gris marine', 'Gris pont'
    carene(f,l,b,((-.5,.84,h*.94),(-.3,.97,h*.94),(-.05,1.,h*.96),(.14,.94,h),(.27,.72,h*1.07),(.38,.42,h*1.16),(.46,.17,h*1.25),(.52,.008,h*1.32)),('Noir',g,g),p)
    bloc(f,-.29*l,.2*l,b*.49,b*.42,h*.93,h+.038*l,g,.012*l,p)
    bloc(f,-.28*l,-.1*l,b*.42,b*.37,h+.038*l,h+.056*l,g,.008*l,p)
    bloc(f,.02*l,.185*l,b*.42,b*.33,h+.038*l,h+.075*l,g,.014*l,p)
    # The bridge has a band of windows all round.
    k = f.child(.181*l,0.,0.,90.)
    for i in range(6):
        panneau(k,(i-2.5)*.0135*l,-.0015*l-.004,h+.058*l,.011*l,.011*l,vitres[(4,3,5,1)[i%4]])
    hublots(f,.11*l,b*.79,.12*l,h+.058*l,7,.0105*l,(4,3,1,5))
    # Masts: a pyramid with a dome, and a slimmer one above the closed funnel.
    bloc(f,.075*l,.135*l,b*.24,b*.1,h+.075*l,h+.16*l,g,.018*l,p)
    f.lump(.105*l,0.,h+.178*l,.021*l,.021*l,.022*l,'Gris clair',n=12,bands=6)
    f.tube((.105*l,0.,h+.195*l),(.105*l,0.,h+.245*l),.003*l,g,n=4)
    f.lump(.105*l,0.,h+.248*l,.005*l,.005*l,.006*l,'Feu rouge',n=5,bands=2)
    for z,w in ((.115,.07),(.14,.05)):
        f.box(.105*l,0.,h+z*l,.007*l,w*l,.005*l,g)
    bloc(f,-.085*l,-.02*l,b*.27,b*.15,h+.038*l,h+.098*l,g,.014*l,'Noir')
    bloc(f,-.066*l,-.04*l,b*.1,b*.05,h+.098*l,h+.15*l,g,.008*l,p)
    f.tube((-.053*l,0.,h+.15*l),(-.053*l,0.,h+.2*l),.0028*l,g,n=4)
    f.box(-.053*l,0.,h+.165*l,.006*l,.055*l,.004*l,g)
    # The gun, the missile deck and boats behind their shutters.
    tour(f,[(h*1.03,.021*l),(h*1.03+.02*l,.017*l),(h*1.03+.027*l,.008*l)],g,8,x=.3*l)
    f.tube((.312*l,0.,h*1.03+.015*l),(.375*l,0.,h*1.03+.026*l),.0034*l,p,n=5)
    f.box(.235*l,0.,h+.006*l,.045*l,.05*l,.012*l,p)
    for s in (-1,1):
        q = f.child(0.,s*b*.483,0.,90.+90.*s)
        panneau(q,s*.03*l,-.004,h+.016*l,.055*l,.02*l,p)
        coque(f.child(-.03*l,s*b*.455,h+.004*l),.045*l,.016*l,'Orange','Noir')
        # Rail posts, and the number on the bow.
        for i in range(15):
            u = -.49+.065*i
            if -.29 > u or u > .2:
                w = 1. if u < .16 else .97-2.5*(u-.16)
                f.tube((u*l,s*b*.49*w,h*(.95 if u < 0. else 1.05)),(u*l,s*b*.49*w,h*(.95 if u < 0. else 1.05)+.014*l),.0012*l,g,n=3)
    panneau(f.child(-.29*l,0.,0.,-90.),0.,-.004,h+.018*l,b*.55,.034*l,p)
    q = f.child(.355*l,-b*.247,0.,17.5)
    nombre(q,0.,-.016*l,h*.64,.03*l,numero,'Blanc')
    ring = [(-.4*l+.034*l*cos(2*pi*i/18),.034*l*sin(2*pi*i/18)) for i in range(18)]
    for (a,c),(p_,q_) in zip(ring,ring[1:]+ring[:1]):
        f.beam((a,c,h*.94+.004),(p_,q_,h*.94+.004),.0036*l,.004,'Blanc')
    f.box(-.4*l,0.,h*.94+.004,.03*l,.003*l,.004,'Blanc')
    f.tube((-.497*l,0.,h*.94),(-.505*l,0.,h+.05*l),.0024*l,'Blanc',n=4)
    if vie:
        for x,d in ((.24,-.02),(.42,.0),(.4,.012),(-.35,-.035),(-.44,.02),(-.46,-.01)):
            passant(f.child(x*l,d*l,h*(1.18 if x > .35 else 1.02 if x > 0. else .945),rng.uniform(0.,360.)),rng,.024*l)


def avion(f, l):
    """A delta-winged jet on the flight deck, wings folded flat to a few faces."""
    m = 'Gris pont'
    f.lump(0.,0.,.09*l,.5*l,.055*l,.05*l,m,n=6)
    f.face([(.12*l,0.,.09*l),(-.4*l,.34*l,.09*l),(-.42*l,-.0*l,.09*l),(-.4*l,-.34*l,.09*l)][::-1],'Zinc')
    f.face([(-.18*l,0.,.12*l),(-.46*l,0.,.12*l),(-.46*l,0.,.3*l),(-.38*l,0.,.3*l)],m)
    f.face([(-.18*l,.004,.12*l),(-.38*l,.004,.3*l),(-.46*l,.004,.3*l),(-.46*l,.004,.12*l)],m)
    f.lump(.2*l,0.,.13*l,.1*l,.03*l,.03*l,'Verre',n=5,bands=2)
    f.box(-.1*l,0.,.03*l,.3*l,.1*l,.06*l,'Noir')


def porte_avions(f, l):
    """The carrier at her berth: a wide flight deck over a flared hull, the island on her starboard side."""
    b, h, g, p = .13*l, .066*l, 'Gris marine', 'Gris pont'
    carene(f,l,b,((-.5,.84,h*.8),(-.3,.98,h*.8),(.1,1.,h*.8),(.28,.8,h*.82),(.4,.45,h*.86),(.47,.17,h*.9),(.51,.01,h*.93)),('Noir',g,g),p)
    deck = [(-.5,-.09),(-.4,-.118),(.16,-.126),(.3,-.106),(.505,-.05),(.505,.045),(.34,.075),(.13,.125),(-.16,.152),(-.4,.118),(-.5,.085)]
    under = [(-.49,-.055),(-.4,-.062),(.16,-.063),(.28,-.052),(.47,-.012),(.47,.012),(.3,.05),(.13,.063),(-.16,.063),(-.4,.062),(-.49,.053)]
    for i in range(len(deck)):
        j = (i+1)%len(deck)
        f.face([(under[i][0]*l,under[i][1]*l,h*.55),(under[j][0]*l,under[j][1]*l,h*.55),(deck[j][0]*l,deck[j][1]*l,h*.95),(deck[i][0]*l,deck[i][1]*l,h*.95)],g)
    prisme(f,[(x*l,d*l) for x,d in deck],h*.95,h*1.05,g,p)
    z = h*1.05+.003
    for a,c,w in (((-.49,-.03),(.42,.1),.0035),((-.49,.052),(.2,.122),.0035),((-.49,.012),(.3,.108),.0025),((.02,-.03),(.5,-.012),.0025)):
        f.beam((a[0]*l,a[1]*l,z),(c[0]*l,c[1]*l,z),w*l,.003,'Blanc')
    # Side openings, boats and platforms below the edge.
    q = f.child(0.,-.126*l,0.)
    for i,x in enumerate((-.3,-.13,.02,.2)):
        panneau(f.child(0.,-.0905*l,0.),x*l,-.004,h*.72,.075*l,h*.2,'Noir')
        coque(f.child((x+.075)*l,-.108*l,h*.56),.04*l,.014*l,'Orange','Blanc')
    # The island with its bridge windows, funnel and the great radar.
    i0, i1, d0 = .05, .22, -.095
    k = f.child(0.,d0*l,0.)
    bloc(k,i0*l,i1*l,.02*l,.018*l,h*1.05,h+.052*l,g,.003*l,p)
    bloc(k,(i0+.02)*l,(i1-.012)*l,.021*l,.019*l,h+.052*l,h+.08*l,g,.004*l,p)
    for i in range(11):
        panneau(k,(i0+.035+.0115*i)*l,-.0212*l,h+.067*l,.0088*l,.009*l,vitres[(4,3,5,1)[i%4]])
    for i in range(9):
        panneau(k,(i0+.018+.0165*i)*l,-.0202*l,h+.034*l,.006*l,.008*l,vitres[(3,1,4,2)[i%4]])
    bloc(k,(i0+.055)*l,(i0+.105)*l,.014*l,.007*l,h+.08*l,h+.135*l,g,.012*l,p)
    k.lump((i0+.08)*l,0.,h+.15*l,.02*l,.02*l,.021*l,'Gris clair',n=12,bands=6)
    k.tube(((i0+.08)*l,0.,h+.165*l),((i0+.08)*l,0.,h+.215*l),.0025*l,g,n=4)
    k.lump((i0+.08)*l,0.,h+.217*l,.004*l,.004*l,.005*l,'Feu rouge',n=5,bands=2)
    tour(k,[(h+.052*l,.012*l),(h+.1*l,.01*l)],g,8,x=(i0+.02)*l)
    k.box((i0+.02)*l,0.,h+.1*l,.022*l,.012*l,.008*l,'Noir')
    for x,d,turn in ((-.4,-.06,28.),(-.34,-.07,28.),(-.28,-.078,26.),(-.22,-.083,26.),(-.02,-.09,25.),(.3,-.06,160.),(.36,-.045,160.),(.42,-.02,176.),(-.12,.1,-12.),(-.2,.11,-12.)):
        avion(f.child(x*l,d*l,h*1.05,turn),.056*l)
    f.box(-.3*l,-.045*l,h*1.05+.006*l,.03*l,.012*l,.012*l,'Jaune')
    f.box(.0*l,-.06*l,h*1.05+.006*l,.02*l,.012*l,.012*l,'Jaune')


def pont_arrondi(x0, x1, b, nez):
    """The outline of a deck with a rounded front."""
    n = 6
    return [(x0,-b)]+[(x1-nez+nez*sin(.5*pi*i/n),-b*(cos(.5*pi*i/n)*.72+.28)) for i in range(n+1)]+[(x1-nez+nez*sin(.5*pi*i/n),b*(cos(.5*pi*i/n)*.72+.28)) for i in range(n,-1,-1)]+[(x0,b)]


def ferry(f, l, rng):
    """The big yellow and white ferry to the islands, without a name. The viewer sees her port side."""
    b, h, j = .148*l, .088*l, 'Jaune ferry'
    carene(f,l,b,((-.5,.94,h*.97),(-.44,1.,h*.97),(.2,1.,h*.98),(.32,.82,h*1.04),(.42,.48,h*1.13),(.48,.18,h*1.2),(.515,.01,h*1.25)),('Bleu ferry',j,j,j),'Blanc',etrave=.075)
    f.line([(-.5*l,b*.466,h*.5),(-.44*l,b*.485,h*.5),(.2*l,b*.485,h*.5)],.0035*l,'Blanc',n=4)
    # Portholes of the lower decks, the shell doors and the anchor.
    q = f.child(0.,b*.492,0.,180.)
    for i in range(30):
        x = (-.41+.0205*i)*l
        panneau(q,-x,-.006,h*.8,.0055*l,.0065*l,vitres[(3,1,4,2,0,5)[(i*5)%6]])
    for x in (-.32,.02):
        panneau(q,-x*l,.006,h*.32,.05*l,h*.3,'Jaune')
    # White decks, each a little shorter than the one below, with a gallery and rows of cabin windows.
    z = h*.98
    e = .0245*l
    for n,(x0,x1,w,nez) in enumerate(((-.485,.35,.985,.06),(-.475,.325,.95,.055),(-.45,.3,.95,.05),(-.4,.27,.9,.045))):
        z0 = z+n*e
        prisme(f,[(x*l,d) for x,d in pont_arrondi(x0,x1,b*.5*w,nez)],z0,z0+e-.0035*l,'Blanc')
        prisme(f,[(x*l,d) for x,d in pont_arrondi(x0-.004,x1+.004,b*.5*(w+.02),nez)],z0+e-.0035*l,z0+e,'Blanc')
        q = f.child(0.,b*.5*w,0.,180.)
        count = round((x1-nez-x0-.02)/(.0165 if n != 1 else .024))
        for i in range(count):
            x = x0+.012+(x1-nez-x0-.02)*(i+.5)/count
            if n == 2 and -.3 < x < .16:
                continue
            panneau(q,-x*l,-.004,z0+.0105*l,(.0095 if n != 1 else .02)*l,.0095*l,vitres[rng.choice((0,1,2,3,3,4,5))])
    f.box(-.065*l,b*.4715,z+1.32*e,.77*l,.004,.0045*l,'Bleu ferry')
    # Boats in their davits along the third deck.
    for i in range(6):
        x = -.27+.083*i
        k = f.child(x*l,b*.52,z+2.36*e)
        coque(k,.056*l,.019*l,'Orange','Blanc',creux=.2,pointue=True)
        k.box(0.,0.,.0145*l,.036*l,.013*l,.007*l,'Orange')
        for s in (-1,1):
            f.tube(((x+.022*s)*l,b*.475,z+2.05*e),((x+.022*s)*l,b*.545,z+3.0*e),.0022*l,'Blanc',n=4)
    # The bridge across the front, with wings.
    top = z+4*e
    prisme(f,[(x*l,d) for x,d in pont_arrondi(.13,.255,b*.45,.035)],top,top+.024*l,'Blanc')
    f.box(.225*l,0.,top+.012*l,.03*l,b*1.08,.018*l,'Blanc')
    prisme(f,[(x*l,d) for x,d in pont_arrondi(.135,.259,b*.455,.035)],top+.0095*l,top+.0175*l,'Verre')
    f.box(.225*l,0.,top+.0145*l,.0312*l,b*1.083,.007*l,'Verre')
    f.box(.2*l,0.,top+.026*l,.13*l,b*.94,.004*l,j)
    # The great funnel with its blue band, a lattice mast, the pool and the people on the sun deck.
    for d in (-.0,):
        bloc(f,-.33*l,-.215*l,b*.2,b*.13,top,top+.07*l,j,.012*l,'Noir')
        bloc(f,-.322*l,-.223*l,b*.186,b*.166,top+.032*l,top+.047*l,'Bleu ferry',.0025*l)
        for x in (-.3,-.27,-.245):
            f.tube((x*l,0.,top+.068*l),(x*l-.004*l,0.,top+.084*l),.006*l,'Noir',n=6)
    f.box(-.2*l,0.,top+.012*l,.07*l,b*.6,.024*l,'Blanc')
    f.tube((.17*l,0.,top+.026*l),(.165*l,0.,top+.085*l),.004*l,'Blanc',.0022*l,n=5)
    for v,w in ((.05,.045),(.066,.032)):
        f.box(.168*l,0.,top+v*l,.004*l,w*l,.004*l,'Blanc')
    f.box(-.04*l,0.,top+.003*l,.075*l,b*.32,.006*l,'Azur')
    for i in range(16):
        x, d = -.13+.016*i, (.36,.28,.4)[i%3]
        if i%4 == 1:
            parasol(f.child(x*l,d*b,top,0.),.2,('Jaune','Blanc','Bleu')[i%3],.24)
        else:
            passant(f.child(x*l,d*b,top,rng.uniform(0.,360.)),rng,.21)
    for s in (1,):
        garde_corps(f,(-.44*l,s*b*.44),(.12*l,s*b*.44),top,.022*l,'Blanc',.25,.0008*l)
        garde_corps(f,(.33*l,s*b*.38),(.45*l,s*b*.14),h*1.08,.022*l,'Blanc',.25,.0008*l)
    f.tube((.5*l,0.,h*1.2),(.505*l,0.,h*1.5),.0025*l,'Blanc',n=4)
    for x in (-.3,-.05,.2):
        f.light('Ferry',(x*l,b*.75,z+3.*e),7.,.35,'ffd59a',(x*l,b*.4,z))
    f.light('Ferry • cheminée',(-.27*l,b*.55,top+.03*l),3.,.2,'ffd59a',(-.27*l,0.,top+.05*l))


# --- Everything afloat ---------------------------------------------------------------------------

# kind, x, d, heading, length, strength of the wake, colour, pattern of the sails
flotte = (
    ('frégate',-8.3,-20.6,-15.,9.2,.6,'718',''), ('navette',-2.7,-31.5,24.,4.3,1.25,'Rouge',''), ('pilotine',4.6,-19.6,203.,1.9,.75,'',''),
    ('voilier',3.7,-26.,158.,2.5,.35,'Bleu','tiers'), ('voilier',10.6,-27.4,166.,2.9,.35,'Rouge','tête'), ('voilier',-13.6,-41.5,22.,3.7,.45,'Garance','raies'),
    ('voilier',-16.8,-30.5,14.,2.7,.35,'Turquoise','tiers'), ('voilier',17.8,-19.6,172.,2.2,.3,'Bleu nuit','tête'),
    ('pointu',-5.2,-45.8,16.,2.2,.35,'Bleu','Toile ocre'), ('pointu',-10.4,-54.,164.,2.1,.3,'Vert','Garance'), ('pointu',1.2,-37.3,192.,1.45,.3,'Jaune',''),
    ('vedette',-8.4,-37.6,205.,1.6,.8,'Bleu',''), ('vedette',13.2,-22.6,12.,1.5,.7,'Blanc',''), ('pointu',-19.6,-46.,30.,1.9,.3,'Rouge',''))


def bateaux(rng):
    for i,(kind,x,d,cap,l,_,ton,motif) in enumerate(flotte):
        f = Frame('Barques • rade' if kind != 'frégate' else 'Frégate',x,d,mer+.02,cap)
        v = 1. if cos(radians(cap)) > 0. else -1.
        if kind == 'frégate':
            fregate(f,l,rng,ton)
            tricolour('Frégate • pavillon',*monde(f,-.505*l,0.),mer+.02+.1*l,.42,('2a4a9a','f8f6f0','cf2b36'),radians(cap+165.),vertical=True)
        elif kind == 'navette':
            navette(f,l,rng,ton)
        elif kind == 'pilotine':
            pilotine(f,l)
            passant(f.child(-.32*l,0.,.145*l,40.),rng,.27)
        elif kind == 'voilier':
            voilier(f,l,ton,rng,vent=v,bande=motif,pres=l > 2.4)
            for u,s,turn in ((-.4,.3,90.),(-.26,-.5,-60.),(-.2,.5,30.)):
                passant(f.child(u*l,s*.13*l,.125*l,turn),rng,.105*l)
        elif kind == 'pointu':
            pointu(f,l,ton,('Blanc','Jaune','Rouge')[i%3],rng,voile=motif or None)
            for u,turn in ((-.34,90.),(.2,-50.))[:2 if l > 1.6 else 1]:
                passant(f.child(u*l,.02*l,.13*l,turn),rng,.3)
        else:
            vedette(f,l,ton,rng)
            passant(f.child(-.27*l,.04*l,.17*l,90.),rng,.27)


pontons = ((-4.75,5.9),(2.35,8.6),(6.45,8.2))           # their places along the quay, and how far they reach


def port_de_plaisance(rng):
    """The old harbour: floating pontoons with yachts on both sides, and pointus moored stern-to along the quay."""
    f, b = repere(quai,'Pontons'), 'Barques • port'
    k = 0
    for s,long in pontons:
        r0 = -1.25
        f.box(s,r0-long*.5,mer+.13,.36,long,.12,'Ponton')
        f.beam((s,-.02,.03),(s,r0-.3,mer+.215),.28,.04,'Ponton')
        for j in range(5):
            r = r0-.35-(long-.6)*j/4.
            f.tube((s-.2,r,mer-.3),(s-.2,r,mer+.62),.03,'Zinc',n=6)
            f.tube((s-.2,r,mer+.62),(s-.2,r,mer+.66),.034,'Blanc',n=6)
            f.box(s+.12,r-.2,mer+.27,.05,.05,.16,'Blanc')
        f.light('Ponton',(s,r0-long*.5,mer+.6),2.2,.1,'ffd9a0')
        n = round((long-.5)/.7)
        for j in range(n):
            r = r0-.45-(long-.7)*j/(n-1.)
            for c in (-1,1):
                k += 1
                if rng.random() < .07:
                    continue
                l = rng.uniform(1.36,1.72)*(1. if s < 6. or c < 0 else .92)
                g = repere(quai,b,s+c*(.24+l*.5),r,mer+.02,(180. if c > 0 else 0.)+rng.uniform(-2.5,2.5))
                haut = r > -2.9 or rng.random() < .2               # low boats below the quay, so that the promenade stays in view
                if haut:
                    vedette(g,l*.94,('Bleu','Blanc','Garance','Bleu nuit','Turquoise')[k%5],rng,robe=('Blanc','Blanc','Bleu nuit','Blanc','Toile')[(k*3)%5])
                else:
                    voilier(g,l,('Bleu','Bleu nuit','Garance','Vert sombre','Bleu','Turquoise','Blanc')[k%7],rng,robe=('Blanc','Blanc','Blanc','Bleu nuit','Toile')[(k*2)%5])
        for j in range(2):
            passants(f,[(s+rng.uniform(-.06,.06),r0-long*(.25+.45*j),mer+.19,rng.choice((1,2)))],rng,.28)
    # Pointus and tour boats with their sterns to the quay.
    tons = (('Bleu','Blanc'),('Blanc','Bleu'),('Vert','Jaune'),('Rouge','Blanc'),('Jaune','Bleu'),('Turquoise','Blanc'),('Blanc','Rouge'),('Azur','Jaune'))
    for i,s in enumerate((-2.55,-2.0,-1.45,.45,.98,3.55,4.1,4.65,5.2,7.75,8.3)):
        ton, liston = tons[(i*3)%8]
        l = rng.uniform(1.02,1.2)
        pointu(repere(quai,b,s,-.2-l*.5,mer+.02,-90.+rng.uniform(-3.,3.)),l,ton,liston,rng,taud=(None,'Toile','Bâche',None,'Garance')[i%5])
    for s,r,ton in ((-7.4,-.95,'Bleu'),(-8.6,-3.1,'Rouge')):
        navette(repere(quai,b,s,r,mer+.02,180. if ton == 'Bleu' else 128.),3. if ton == 'Bleu' else 2.7,rng,ton,ton == 'Bleu')
    # On the naval side of the mole, and small craft on the inner side of the jetty.
    for x,d,cap,l,ton in ((-12.4,-4.2,118.,1.7,'Bleu nuit'),(-11.3,-6.3,118.,1.6,'Garance'),(-10.2,-8.4,118.,1.7,'Blanc')):
        voilier(Frame(b,x,d,mer+.02,cap+rng.uniform(-3.,3.)),l,ton,rng)
    a = degrees(atan2(amorce[1]-tete[1],amorce[0]-tete[0]))
    for i,(s,l) in enumerate(((3.2,1.3),(5.4,1.5),(9.6,1.6),(11.7,1.35),(15.4,1.7))):
        ton, liston = tons[(i*5+1)%8]
        g = repere((*tete,a),b,s,large+.42,mer+.02,rng.uniform(-3.,3.)+(180. if i%2 else 0.))
        pointu(g,l,ton,liston,rng,taud=(None,'Toile ocre',None,'Bâche',None)[i])
    for x,d,cap,ton in ((-1.6,-49.4,35.,'Orange'),(-2.5,-50.3,28.,'Jaune')):
        kayak(Frame(b,x,d,mer+.02,cap),1.15,ton,rng)


def au_large(rng):
    """Gulls over the harbour, a channel buoy and a rowing boat with two anglers outside the jetty."""
    f = Frame('Mouettes')
    for x,d,z,cap,w in ((-1.1,-43.5,1.5,30.,.6),(-.2,-44.8,2.,48.,.58),(.9,-42.6,1.7,18.,.56),(9.4,-41.,2.9,-36.,.6),(10.8,-42.4,3.3,-20.,.6),(-12.6,-33.,3.2,12.,.58),(4.6,-15.6,1.9,60.,.5)):
        mouette(f.child(x,d,z,cap),w)
    for i,(x,d) in enumerate(((-3.3,-49.6),(7.1,-37.2),(3.6,-41.3))):
        mouette(f.child(x,d,mer+.06 if i == 0 else .19,40.*i),.34)
    b = Frame('Barques • port',12.4,-52.5,mer+.02,152.)
    pointu(b,1.9,'Azur','Blanc',rng,taud='Toile')
    for u,turn in ((-.3,110.),(.24,-70.)):
        pecheur(b.child(u*1.9,.0,.27,turn),rng,.31,1.15)
    b = Frame('Barques • port',17.2,-43.6,mer,0.)
    tour(b,[(-.1,.34),(.14,.34),(.2,.26)],'Vert',10)
    for i in range(4):
        a = .5*pi*(i+.5)
        b.tube((.2*cos(a),.2*sin(a),.2),(.06*cos(a),.06*sin(a),.86),.018,'Vert',n=4)
    tour(b,[(.82,.1),(.98,.004)],'Vert',10)
    b.lump(0.,0.,.8,.05,.05,.05,'Feu vert',n=6)


def kayak(f, l, ton, rng):
    coque(f,l,.17*l,ton,ton,creux=.075,pointue=True,pont=ton,fond=ton)
    f.lump(0.,0.,.075*l,.1*l,.055*l,.015*l,'Noir',n=8)
    f.tube((0.,0.,.06*l),(.02*l,0.,.22*l),.045*l,rng.choice(('Rouge','Bleu','Turquoise')),.055*l,n=6)
    f.lump(.025*l,0.,.27*l,.03*l,.03*l,.035*l,'Peau',n=6)
    f.lump(.02*l,0.,.285*l,.033*l,.033*l,.028*l,'Cheveux',n=6)
    f.tube((.09*l,-.3*l,.05*l),(.11*l,.3*l,.27*l),.007*l,'Noir',n=4)
    for s in (-1,1):
        f.lump(.1*l+.01*s*l,s*.31*l,(.16+.12*s)*l,.012*l,.06*l,.03*l,'Jaune',n=5,bands=2)
        f.tube((.02*l,s*.05*l,.2*l),(.1*l,s*.12*l,(.16+.05*s)*l),.014*l,'Peau',n=3)


def eau():
    """The roadstead: a deep blue with paler water near the walls, silky lanes, wakes, foam and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.15),('Metallic',.24),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f4673')
    ramp.color_ramp.elements[1].color = color('2478a8')
    out = ramp.outputs[0]
    def champ(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def calcul(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    for label,tone in (('Rive','37a3ac'),('Soie','86bcd8')):
        mix = add('ShaderNodeMixRGB')
        link(champ(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun goes down on the left and rises on the right. Each has a path of its own.
    parts = []
    for label,share in (('Couchant',dict(evening=1.2,dusk=.15)),('Levant',dict(dawn=.8))):
        node = calcul('MULTIPLY',champ(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = calcul('ADD',*parts).outputs[0]
    link(calcul('MULTIPLY',sun,grain((1.5,4.6,1.),.52,.68)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(calcul('MULTIPLY',champ('Écume'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    champs = {k:[] for k in ('Écume','Rive','Soie','Couchant','Levant')}
    n, m, near = 216, 156, -76.
    ecran = [(rive[0],rive[1]),(rive[1],rive[2]),(rive[2],rive[3])]
    def mur(x, d):
        """Distance to the nearest wall or jetty."""
        w = min(ecart((x,d),a,b)[0] for a,b in ecran)
        w = min(w,abs(ecart((x,d),racine,pointe)[0]-flanc))
        return min(w,abs(ecart((x,d),tete,amorce)[0]-large))
    def onde(i, j):
        t = j/m
        bord = .45
        u = -1.+2.*i/n
        d = near+(bord-near)*(1.-(1.-t)**1.22)
        x = u*(37.+.15*d)
        d += t_quai*x*t                                              # the far edge follows the turn of the quay
        ecume = 0.
        for kind,a,b,cap,l,force,*_ in flotte:
            c, s = cos(radians(cap)), sin(radians(cap))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if force and back > -.7*l and side < 2.*l:
                k, w = max(0.,back), .065 if kind == 'frégate' else .13
                rim = exp(-((side-w*l-.19*k)/(.07+.03*k))**2)*(back > 0. or side > .05*l)
                ecume = max(ecume,force*(rim+.9*exp(-(side/(.75*w*l+.04*k))**2)*(back > .25*l))*exp(-k/(1.7*l+1.)))
        w = mur(x,d)
        ecume = max(ecume,.5*exp(-((w-.1-.05*sin(2.3*x+1.7*d))/.09)**2))
        fil = (.5+.5*sin(.62*d+.19*x+1.6*sin(.11*x)))*(.5+.5*cos(.31*d-.23*x+.8))
        champs['Écume'].append(min(1.,ecume))
        champs['Rive'].append(.5*exp(-w/1.5))
        champs['Soie'].append(max(0.,min(.5,.42*fil**1.5)))
        v = x*lens.scale(d)
        for label,place in (('Couchant',sunset),('Levant',sunrise)):
            champs[label].append(exp(-((v-place)/(.6+.05*max(0.,-14.-d)))**2)*min(1.,max(0.,(-3.-d)/6.)))
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        z = .013*sin(.8*x+3.3*d+roll)+.009*cos(.947*x-5.2*d+.67*roll)+.02*champs['Écume'][-1]
        return xyz(x,d,mer+z)
    ob = grid_mesh('Petite Rade',n,m,onde,'Fjord')
    for label,values in champs.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


# --- Life on the quay ------------------------------------------------------------------------------

toiles = ('Rouge','Toile','Bleu','Jaune','Toile','Vert sombre','Orange','Azur','Garance')
blocs = ((-8.4,9.8,5,('Volet lin','Azur','Volet lin','Enduit abricot')), (5.1,6.6,5,('Volet lin','Volet bleu','Enduit saumon','Volet lin')), (12.6,5.,5,('Azur','Volet lin','Volet gris','Enduit paille')))


def cronstadt(rng):
    """The quay: pale blocks with awnings, café terraces, two rows of palms, lamps, kiosks for the harbour trips and a good many people."""
    for i,(s,l,etages,bas) in enumerate(blocs):
        f = repere(quai,'Barre %d'%(i+1),s,4.4)
        barre(f,l,rng,etages=etages,bas=bas)
        n = round(l/1.12)
        for j in range(n):
            x, t = l*((j+.5)/n-.5), toiles[(j*4+i*3)%9]
            banne(f,x,.43,l/n-.1,t,rng.uniform(.62,.86),(j+i)%3 == 0)
            if i < 2 and j%3 == 1:
                f.light('Terrasse',(x,-.4,.3),2.6,.14,'ffbe78')
    f = repere(quai,'Quai • terrasses')
    for s0,s1 in ((-13.1,-3.6),(2.0,8.3),(10.3,15.1)):
        s = s0+.3
        while s < s1:
            ton = toiles[int((s-s0)/1.5)%9]
            for r in (2.98,3.46):
                if rng.random() < .78:
                    parasol(f.child(s+rng.uniform(-.05,.05),r+rng.uniform(-.04,.04),.012,rng.uniform(0.,90.)),.25,ton,.4)
                else:
                    tablee(f.child(s,r,.012),rng.random()*6.)
            s += .56
        for s in np.arange(s0+.8,s1,2.9).tolist():
            jardiniere(f.child(s,2.66,.012),.8,rng,int(s*7)%4)
    g = repere(quai,'Quai • mobilier')
    p = repere(quai,'Palmiers • tronc')
    libre = lambda s: -2.7 < s < 1.55 or 8.4 < s < 10.1
    for k,s in enumerate(np.arange(-13.2,15.6,1.5).tolist()):
        for r,dx in ((1.35,0.),(2.32,.75)):
            if not libre(s+dx) and not (r > 2. and k%4 == 3):
                h = rng.uniform(1.28,1.62)
                q = p.child(s+dx,r+rng.uniform(-.05,.05),.0,rng.uniform(0.,360.))
                palmier(q,h,rng)
                g.box(s+dx,r,.03,.36,.36,.05,'Béton clair')
                g.box(s+dx,r,.058,.28,.28,.012,'Terre')
    for s in (-12.,-9.,-6.,-3.1,2.1,5.1,8.1,11.,14.2):
        lampadaire(g.child(s,.66,.012),1.34,2,True,4.2)
    for s in (-12.8,-11.2,-8.2,-5.2,3.,4.4,6.,7.4):
        banc(g.child(s,.82,.012,180.))
    for s in np.arange(-13.2,8.7,.96).tolist():
        bitte(g,s,.17,.03)
    # Kiosks where the harbour trips are sold, with striped awnings and boards.
    for s,ton in ((-10.4,'Bleu'),(-6.9,'Rouge'),(3.75,'Blanc'),(6.75,'Azur')):
        q = g.child(s,1.98,.012)
        q.box(0.,0.,.2,.5,.34,.4,ton if ton != 'Blanc' else 'Vert sombre')
        q.box(0.,0.,.42,.58,.42,.04,'Blanc')
        panneau(q,0.,-.174,.26,.38,.16,vitres[4])
        banne(q.child(0.,-.17),0.,.4,.56,ton if ton != 'Blanc' else 'Vert sombre',.26,True)
        q.box(.36,-.22,.12,.18,.02,.24,'Blanc')
        panneau(q,.36,-.234,.13,.14,.17,'Azur')
    # The statue has a ring of flowers, and a light at its feet.
    h = repere(quai,'Terrace flowers • quai',-.3,.95,.02)
    for i in range(16):
        a = 2*pi*i/16
        if abs(cos(a)) > .35 or sin(a) > 0.:
            h.lump(.66*cos(a),.6*sin(a)+.02,.04,.09,.08,.07,'Fleur %d'%(i%3),rng,n=6)
            h.spray(.74*cos(a),.68*sin(a)+.02,.03,.08,.08,.05,'Platane 2',rng,n=5)
    b = repere(quai,'Génie de la Navigation',-.3,.95,.02)
    b.light('Génie',(-.62,-.72,.1),11.,.12,'ffe0b0',(0.,0.,1.35))
    b.light('Mairie',(-1.2,2.6,.2),5.,.2,'ffd9a4',(-1.2,3.6,.8))
    # Strollers. More of them near the statue, the cafés and the kiosks.
    spots = [(rng.uniform(-13.,8.4),rng.choice((.5,.7,1.7,1.85,2.0)),.012,rng.choice((1,2,2,3))) for _ in range(26)]
    spots += [(rng.uniform(9.4,15.8),rng.choice((.8,1.8,2.1)),.012,rng.choice((1,2,3))) for _ in range(7)]
    spots += [(-1.9,.62,.012,3),(-1.3,1.9,.012,2),(.5,.6,.012,2),(1.0,1.5,.012,4),(-.4,2.5,.012,2),(-2.3,2.7,.012,3),(.6,3.1,.012,2),(-1.6,3.7,.012,2),(.9,3.9,.012,1),(-.7,3.4,.012,3)]
    passants(repere(quai,'Passants'),[p_ for p_ in spots if hypot(p_[0]+.3,p_[1]-.95) > .7],rng,.29)
    velo(g.child(-4.4,1.86,.012,4.),rng)
    velo(g.child(2.9,1.8,.012,176.),rng)
    tricolour('Quai • drapeaux',*poste(quai,1.42,.98),1.86,.52,('2a4a9a','f8f6f0','cf2b36'),radians(quai[2]-8.),vertical=True)
    g.tube((1.42,.98,.0),(1.42,.98,1.9),.016,'Blanc',.01,n=6)


def rue_d_alger(rng):
    """The lane from the quay into the old town, between the town hall and the long block."""
    g = repere(quai,'Quay • paving • rue')
    g.face([(.06,4.88,.004),(1.78,4.88,.004),(1.78,8.2,.004),(.06,8.2,.004)],'Pierre grise')
    f = repere(quai,'Quai • terrasses')
    for s,r,ton in ((.42,5.3,'Jaune'),(1.35,5.9,'Rouge'),(.5,6.8,'Toile')):
        parasol(f.child(s,r,.012),.24,ton,.4)
    passants(repere(quai,'Passants'),[(.9,4.9,.012,2),(.8,6.2,.012,3),(1.1,7.4,.012,2)],rng,.29)
    f.light('Rue',(.9,6.4,.7),4.,.16,'ffc27c')


# --- The east side: ferries, stadium, Le Mourillon --------------------------------------------------

def voiture(f, l, ton, fourgon=False):
    """A small car or van, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,ton)
    top = .42*k if fourgon else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if fourgon else (-.4,.26,-.28,.1))
    low, up = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)], [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],ton if fourgon and i != 1 else 'Verre')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,ton)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Pneu',n=6)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Ampoule')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Feu arrière')


vernis = ('Blanc','Blanc','Blanc','Zinc','Rouge','Bleu','Bleu nuit','Pierre grise','Jaune','Azur','Noir')


def rive_est(rng):
    """The terminal of the ferries with its queue of cars, a hangar and the trees along the avenue."""
    base = (*coin,quai[2])
    f = repere(base,'Gare maritime')
    # A long glazed hall on two floors with a thin roof.
    g = f.child(9.2,3.4)
    w, l = 9.2, 2.
    prisme(g,rect(w,l),-.1,1.02,'Béton clair')
    n = 18
    for i in range(n):
        x = (w-.3)*((i+.5)/n-.5)
        for z,h in ((.26,.36),(.74,.36)):
            panneau(g,x,-.006,z,(w-.3)/n-.05,h,vitres[rng.choice((1,2,3,4,5))])
    for i in range(n+1):
        g.box((w-.3)*(i/n-.5),-.02,.5,.03,.05,1.,'Blanc')
    g.box(0.,-.1,.5,w,.24,.03,'Blanc')
    g.box(0.,l*.5-.2,1.05,w+.5,l+.7,.05,'Blanc')
    g.box(0.,l*.5-.2,1.08,w+.4,l+.6,.02,'Zinc')
    for x in (-3.2,-.4,2.6):
        g.box(x,1.1,1.18,.7,.6,.18,'Zinc')
    g.light('Gare maritime',(-2.4,-.7,.75),6.,.3,'ffd9a8',(-2.4,0.,.4))
    # Lanes painted on the apron and the cars that wait.
    q = repere(base,'Quay • marques')
    for i in range(5):
        q.face([(3.2,.95+.36*i,.012),(13.8,.95+.36*i,.012),(13.8,.985+.36*i,.012),(3.2,.985+.36*i,.012)],'Blanc')
    c = repere(base,'Voitures')
    for i in range(4):
        for j in range(15):
            if rng.random() < .72:
                voiture(c.child(3.8+.66*j+rng.uniform(-.05,.05),1.15+.36*i,.012,180.),.44,rng.choice(vernis),rng.random() < .2)
    m = repere(base,'Quai • mobilier est')
    for i in range(9):
        bitte(m,.8+1.9*i,.16,.03,1.25)
    for x in (1.2,6.,10.8,15.6):
        lampadaire(m.child(x,.62,.004),1.5,1,x < 12.,5.)
    # Palms and planters on the western walk of this quay.
    p = repere(quai,'Palmiers • tronc')
    a, b = coin, rive[1]
    t = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    w = Frame('Palmiers • tronc',*a,0.,t)
    for i in range(5):
        palmier(w.child(1.4+1.72*i,-1.15,.0,rng.uniform(0.,360.)),rng.uniform(1.25,1.55),rng)
    e = Frame('Quai • mobilier est',*a,.0,t)
    for i in range(3):
        lampadaire(e.child(2.2+2.9*i,-.62,.012,90.),1.3,1,i%2 == 0,4.)
        banc(e.child(3.4+2.6*i,-.7,.012,0.))
    passants(Frame('Passants',*a,0.,t),[(rng.uniform(.6,8.6),-rng.uniform(.45,1.8),.012,rng.choice((1,2,3))) for _ in range(9)],rng,.29)
    passants(repere(base,'Passants'),[(rng.uniform(2.6,14.),rng.uniform(2.5,3.),.012,rng.choice((1,2,3))) for _ in range(8)],rng,.28)
    # A dolphin in front of the quay takes the ferry's bow line.
    d = Frame('Quais • murs',5.9,-10.6)
    for x,y in ((-.16,-.12),(.16,-.12),(0.,.18)):
        d.tube((x,y,mer-.6),(x*.6,y*.6,.05),.06,'Zinc',n=7)
    d.tube((0.,0.,.04),(0.,0.,.14),.26,'Béton gris',n=10)
    bitte(d,0.,0.,.14)
    d.beam((.2,.1,.1),(3.6,1.35,.05),.16,.03,'Zinc')


def stade(rng):
    """The Mayol stadium: four steep stands with red and black seats round the pitch, and four masts."""
    f = repere(quai,'Stade Mayol',20.3,1.7,0.)
    w, l = 8.6, 5.4
    a, b = 2.5, 1.45                                      # half length and half width of the pitch
    f.face([(-a,l*.5-b,.03),(a,l*.5-b,.03),(a,l*.5+b,.03),(-a,l*.5+b,.03)],'Pelouse du stade')
    k = f.child(0.,l*.5,.034)
    for x in (-2.2,-1.1,-.5,0.,.5,1.1,2.2):
        k.box(x,0.,0.,.022,2*b-.24,.003,'Blanc')
    for s in (-1,1):
        k.box(0.,s*(b-.12),.001,4.4,.022,.003,'Blanc')
        for d in (-.14,.14):
            k.tube((s*2.2,d,0.),(s*2.2,d,.62),.012,'Blanc',n=4)
        k.tube((s*2.2,-.14,.2),(s*2.2,.14,.2),.012,'Blanc',n=4)
    # Each stand is a wedge of steps. Its outer wall has arches of concrete.
    for turn,length,deep,haut,off,toit in ((0.,2*a+1.5,1.15,1.02,b+.12,False),(180.,2*a+1.5,1.15,1.22,b+.12,True),(90.,2*b+.1,1.05,.84,a+.12,False),(270.,2*b+.1,1.05,.84,a+.12,False)):
        g = f.child(0.,l*.5,0.,turn).child(0.,-off-deep,0.)          # the outer wall stands at depth 0, the pitch lies beyond
        rangs = 7
        for i in range(rangs):
            d0, z0 = deep*(1.-(i+1)/rangs), .12+(haut-.12)*(i/(rangs-1))
            m = max(4,round(length/.25))
            for j in range(m):
                g.box(length*((j+.5)/m-.5),d0+deep*.5/rangs,z0*.5+.05,length/m,deep/rangs,z0,'Béton gris' if j%5 == 4 else 'Noir' if i in (2,3) else 'Garance')
        prisme(g,rect(length,.1,0.,-.1),-.1,haut+.16,'Béton clair')
        m = round(length/.5)
        for j in range(m):
            baie(g,length*((j+.5)/m-.5),.06,.26,.4,.025,'Béton rosé',vitres[rng.choice((0,1,3,4))],d=-.1,n=6)
        g.box(0.,-.11,haut*.8,length+.02,.05,.08,'Garance')
        if toit:
            g.box(0.,.45,haut+.55,length+.2,1.3,.045,'Blanc')
            for j in range(9):
                g.tube((length*(j/8-.5),.0,haut+.1),(length*(j/8-.5),.0,haut+.54),.022,'Blanc',n=4)
    for sx in (-1,1):
        for sd in (-1,1):
            g = f.child(sx*(a+1.),l*.5+sd*(b+1.),0.)
            g.tube((0.,0.,-.05),(0.,0.,2.6),.05,'Zinc',.03,n=6)
            q = g.child(0.,0.,2.66,degrees(atan2(-sd*(b+1.),-sx*(a+1.)))+90.)
            q.box(0.,0.,.1,.56,.06,.32,'Zinc')
            for i in range(4):
                for j in range(2):
                    panneau(q,(i-1.5)*.13,-.034,.02+.15*j,.1,.11,'Ampoule')
    for i in range(5):
        arbre(Frame('Arbres • tronc',*monde(f,-3.1+1.75*i,-1.05),.0),'Crown clusters • platanes','Platane',1.2,.5,rng,6)
    for i in range(9):
        if rng.random() < .8:
            voiture(f.child(-3.6+.72*i,-2.1,.002,rng.choice((0.,180.)),name='Voitures'),.46,rng.choice(vernis),i%5 == 2)
    f.light('Stade',(-1.,.6,1.9),16.,.5,'f4f2e0',(-1.,2.7,0.))


# --- The naval base ---------------------------------------------------------------------------------

def porte_de_l_arsenal(rng):
    """The gate of 1738: a tall arch between four marble Doric columns, trophies on top, Mars and Minerva beside the coat of arms."""
    f = Frame('Porte de l Arsenal',-14.9,6.1,0.,quai[2]+4.)
    m, p = 'Marbre', 'Pierre de taille'
    f.box(0.,.34,.8,1.9,.6,1.8,p)
    baie(f,0.,.0,.56,.78,.05,m,vitres[1],d=.035)
    for s in (-1,1):
        f.box(s*.62,-.1,.12,.44,.3,.24,m)
        for u in (.48,.76):
            colonne(f,s*u,-.12,.24,.98,.06,m,10)
        f.box(s*.62,-.1,1.3,.48,.32,.16,m)
        statue(f.child(s*.62,-.08,1.46),.5,m,s > 0)
        panneau(f,s*.62,.033,.8,.12,.5,'Calcaire')
    f.box(0.,.0,1.34,.72,.16,.12,m)
    corniche(f,rect(1.92,.62,0.,.03),1.52,m,.12,.09)
    f.box(0.,.3,1.72,1.2,.42,.42,p)
    f.prism([(-.66,1.93),(.66,1.93),(0.,2.16)],.06,.44,m)
    f.lump(0.,.06,1.74,.17,.05,.19,m,n=9,bands=4)
    for s in (-1,1):
        f.lump(s*.34,.06,1.66,.13,.05,.11,m,n=7)
        f.tube((s*.3,.05,1.6),(s*.5,.05,1.92),.012,'Bronze',n=4)
        f.box(s*1.62,.3,.36,1.3,.24,.9,p)
        f.box(s*1.62,.3,.83,1.36,.32,.05,m)
    f.light('Porte',(0.,-1.1,.3),7.,.25,'ffe0b4',(0.,0.,1.1))


def base_navale(rng):
    """Quays with the carrier and a second frigate, the long rope works, the clock tower, workshops, cranes and depots."""
    porte_avions(Frame('Porte-avions',-23.2,-2.55,mer+.02,quai[2]),16.)
    f = Frame('Frégate à quai',-20.4,-7.6,mer+.02,quai[2]+2.)
    fregate(f,9.4,rng,'653')
    porte_de_l_arsenal(rng)
    # The rope works: a very long house with a hipped roof and three rows of windows.
    f = Frame('Corderie',-22.8,8.6,-.05,quai[2]+1.)
    w, l, h = 11., 1.9, 1.5
    prisme(f,rect(w,l),-.1,h,'Pierre de taille')
    corniche(f,rect(w,l),h+.02,'Calcaire',.1,.07)
    croupes(f,w,l,h+.02,.42,tuiles[1])
    for i in range(26):
        x = (w-.4)*((i+.5)/26-.5)
        for z,k in ((.22,.3),(.66,.28),(1.08,.2)):
            croisee(f,x,z,.16,k,rng,cadre='Calcaire',fine=False)
    # Its neighbour with the clock.
    g = f.child(7.1,-.3,0.)
    prisme(g,rect(1.05,1.05),-.1,2.35,'Pierre de taille')
    corniche(g,rect(1.05,1.05),2.37,'Calcaire',.12,.08)
    g.tube((0.,.02,2.02),(0.,-.02,2.02),.24,'Calcaire',n=18)
    g.tube((0.,.0,2.02),(0.,-.03,2.02),.2,'Cadran',n=18)
    for a,r in ((1.9,.1),(-.6,.16)):
        g.beam((0.,-.036,2.02),(r*sin(a),-.036,2.02+r*cos(a)),.018,.006,'Noir')
    baie(g,0.,.0,.36,.5,.04,'Calcaire',vitres[4])
    croisee(g,0.,1.1,.22,.4,rng,cadre='Calcaire',chaud=True)
    croupes(g,1.05,1.05,2.37,.6,'Ardoise',.05)
    tour(g,[(2.6,.16),(2.95,.16),(3.,.2),(3.18,.04)],'Plomb',8,d=.525)
    # Workshops with saw-tooth roofs behind the carrier.
    for x,d,w,l in ((-19.8,4.6,5.2,1.9),(-26.6,4.4,6.4,2.1)):
        q = Frame('Ateliers',x,d,0.,quai[2])
        prisme(q,rect(w,l),-.1,.95,'Béton rosé')
        n = 7
        for i in range(n):
            a, b = w*(i/n-.5), w*((i+1)/n-.5)
            q.face([(a,0.,.95),(b,0.,.95),(b,0.,.97),(a,0.,1.28)],'Béton rosé')
            q.face([(a,0.,1.28),(b,0.,.97),(b,l,.97),(a,l,1.28)],'Terre cuite')
            q.face([(a,l,.95),(a,l,1.28),(a,0.,1.28),(a,0.,.95)],vitres[2])
            panneau(q,(a+b)*.5,-.006,.42,(b-a)*.72,.62,vitres[rng.choice((1,2,3,5))])
    for x,d,h,turn in ((-17.4,1.5,3.9,.5),(-24.6,1.9,4.3,-.4)):
        bd.put(bd.crane(h,'harbour',tone='d9a13c',raised=True),'Grue %.0f'%x,x,d,0.,turn)
    q = Frame('Quai • mobilier ouest')
    for i in range(10):
        bitte(q,*poste(quai,-13.8-1.5*i,.16),.03,1.2)
    for s,on in ((-14.6,True),(-18.2,False),(-22.,True)):
        lampadaire(repere(quai,'Quai • mobilier ouest',s,.9),1.5,1,on,5.)
    c = Frame('Voitures')
    for i in range(9):
        if rng.random() < .75:
            voiture(repere(quai,'Voitures',-14.3-.95*i,2.3,-.085,rng.choice((0.,180.))),.5,rng.choice(('Gris marine','Gris marine','Blanc','Bleu nuit','Vert sombre')),i%3 == 0)
    passants(repere(quai,'Passants'),[(-14.2-1.2*i,rng.uniform(.6,1.7),-.085,rng.choice((1,2,3))) for i in range(8)],rng,.29)
    pp = repere(quai,'Palmiers • tronc')
    for s,r in ((-13.95,5.3),(-15.75,5.1),(-13.9,3.4),(-15.7,3.3),(-17.4,3.5),(-17.5,5.2)):
        palmier(pp.child(s,r,-.03,rng.uniform(0.,360.)),rng.uniform(1.35,1.65),rng)


# --- The old town ------------------------------------------------------------------------------------

ville = bd.City('Toulon',1793,near=8.,far=86.,top=lisiere,level=0.,turn=.12,shrink=.42,cell=(5.4,4.6),storey=.33,pitch=.29,street=.4,haze=(.02,.25),start=25.2,paint=60.)
cathedrale_ = 5.6, 14.9, 32.            # place and turn of the cathedral; its front looks left and a little towards the viewer
opera_ = -2.45, 28.4
beffroi = -5.85, 9.7                    # the tower of the town hall
halles = 9.25                          # the middle of the market street


def maison(f, w, l, h, rng, *, etages=2, toit='tuiles', travees=None, fini=True):
    """A narrow house of the old town. Only the upper floors, which show above the row in front, have windows."""
    mur = rng.choice(enduits)
    prisme(f,rect(w,l),-.5,h,mur,'Toit-terrasse')
    n = travees or max(1,round(w/.36))
    e = .36
    v = rng.choice(('Volet vert','Volet vert','Volet bleu','Volet gris','Volet brun','Volet lin'))
    for i in range(etages):
        z = h-.1-.27-e*i
        for j in range(n):
            croisee(f,w*((j+.5)/n-.5),z,.12,.21 if i else .19,rng,cadre='Chaux',volet=v if rng.random() < .85 else None,fine=False)
    if toit == 'tuiles':
        raide, t = rng.uniform(.34,.42), rng.choice(tuiles)
        f.box(0.,-.012,h-.03,w,.05,.05,'Chaux')
        deux_pentes(f,w,l,h,raide,t,mur,.05)
        x = rng.uniform(-.32,.32)*w
        cheminee(f,x,l*rng.uniform(.3,.42),h+.1,.3,rng)
        if rng.random() < .16:
            # A little roof terrace cut into the slope, with a parasol or washing on it.
            f.box(-x*.6,l*.26,h+.2,.42,.34,.24,mur)
            f.box(-x*.6,l*.26,h+.325,.46,.38,.02,'Terre cuite')
            f.child(-x*.6,l*.26,h+.33,name='Terrace flowers • toits').spray(0.,0.,.06,.14,.1,.09,'Platane %d'%rng.randint(1,3),rng,n=5)
    else:
        for a,b,p,q in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w*.5+.03,l*.5,.06,l-.13),(w*.5-.03,l*.5,.06,l-.13)):
            f.box(a,b,h+.0615,p,q,.119,mur)
        f.box(rng.uniform(-.2,.2)*w,l*.6,h+.14,.34,.36,.28,mur)
        f.box(rng.uniform(-.2,.2)*w,l*.28,h+.05,.16,.14,.09,'Zinc')
        if rng.random() < .6:
            y = l*.3
            for s in (-1,1):
                f.tube((s*w*.3,y,h),(s*w*.3,y,h+.27),.008,'Bois',n=3)
            f.tube((-w*.3,y,h+.26),(w*.3,y,h+.26),.004,'Blanc',n=3)
            for i in range(4):
                panneau(f,w*(.13*i-.2),y,h+.19,.08,.13,rng.choice(('Blanc','Rouge','Azur','Jaune','Rose')))


def libre_ici(x, d, w=.6):
    """Whether a house of the old town may stand here."""
    c, dd, turn = cathedrale_
    a = radians(turn)
    u, v = (x-c)*cos(a)+(d-dd)*sin(a), (d-dd)*cos(a)-(x-c)*sin(a)
    if -5.1-w*.4 < u < 4.6+w*.4 and -3.3 < v < 2.4 or 2.7-w*.4 < x < 6.3+w*.4 and 10.4 < d < 13.4:
        return False
    if abs(x-opera_[0]) < 1.45+w*.4 and opera_[1]-2.6 < d < opera_[1]+7.5:
        return False
    if abs(x-beffroi[0]) < 1.05+w*.4 and beffroi[1]-1.2 < d < beffroi[1]+1.5:
        return False
    if .1-w*.45 < x < 1.6+w*.45 and d < 13.:
        return False
    if abs(x-halles-.05*(d-8.)) < .85+w*.45 and d < 23.:
        return False
    return not (x < -16.8 and d < 11.6)


def sol_de_la_ville():
    """The ground of the old town below the lanes, as far as the first blocks of the kit city."""
    def terrain(i, j):
        x, d = -36.+72.*i/36., 8.16+18.4*j/16.
        d += t_quai*x*(1.-j/16.)
        return xyz(x,d,ville.ground(x,max(8.,d))-(.12 if j == 0 else .02))
    grid_mesh('Plain',36,16,terrain,'Sol de la ville')


def vieille_ville(rng):
    """Rows of tiled houses between the blocks of the quay and the boulevard."""
    k = 0
    for r,pas,courbe in ((8.75,2.35,.0),(11.1,2.3,.25),(13.35,2.25,-.3),(15.6,2.2,.35),(17.8,2.15,-.2),(19.95,2.15,.3),(22.1,2.1,-.25)):
        x = -27.-rng.random()
        while x < 28.:
            d = r+t_quai*x+courbe*sin(.35*x+r)+rng.uniform(-.06,.06)
            m = ville.size(d)
            w = rng.choice((.78,.92,1.06,1.2,1.42))*m
            c = x+w*.5
            if libre_ici(c,d+.8,w):
                k += 1
                l, h = 1.62*m, rng.choice((1.72,1.9,2.05,2.2,2.42))*m*(1. if r < 20. else .94)
                f = Frame('Vieille ville • %d'%(int((x+30.)/9.7)+6*int(r > 14.5)),c,d,ville.ground(c,d),quai[2]+2.4*sin(.5*x+r))
                f.x, f.d, f.z = f.x*m, f.d*m, f.z*m
                maison(f,w/m,l/m,h/m,rng,etages=5 if -.8 < c < 2.5 and r < 16. else 4 if -3.8 < c < 2.5 and r < 12. or abs(c-halles) < 1.9 else 3 if 2. < c < 8. and 12. < r < 16. else 4 if 13.2 < abs(c) < 17. and r < 12. else 1 if abs(c) > 17. else 2,toit='tuiles' if rng.random() < .8 else 'plat')
            x += w+(.02 if rng.random() < .85 else .5*m)
    # Plane trees and lamps where the houses leave room.
    for x,d,s in ((-1.3,26.6,.8),(-3.5,26.5,.8),(-.6,25.3,.7),(-4.2,25.4,.72),(3.3,12.6,.82),(4.7,12.3,.8),(5.9,12.2,.78),(2.4,17.6,.8),(1.8,16.2,.76)):
        m = ville.size(d)
        arbre(Frame('Arbres • tronc',x,d,ville.ground(x,d)),'Crown clusters • platanes','Platane',1.5*s*1.2,.58*s*1.2,rng,6)
    for x,d,s,quoi in ((-8.6,13.1,1.,'pin'),(-12.9,15.3,.9,'pin'),(1.1,18.9,1.,'platane'),(-7.4,19.8,1.05,'pin'),(-1.1,16.6,.9,'platane'),(-10.6,21.6,1.,'pin'),(7.9,20.2,1.,'pin'),(13.2,14.7,1.,'pin'),(17.6,17.6,1.05,'pin'),(11.9,22.4,1.,'platane'),
                       (-16.8,19.3,1.,'pin'),(-21.4,16.2,1.,'platane'),(22.5,15.,1.,'pin'),(3.4,22.6,1.,'pin'),(-4.9,23.6,.95,'platane')):
        k = ville.size(d)*s
        f = Frame('Arbres • tronc',x,d+.42,ville.ground(x,d),rng.uniform(0.,360.))
        if quoi == 'pin':
            pin(f,2.75*k,rng)
        else:
            arbre(f,'Crown clusters • platanes','Platane',2.5*k,.72*k,rng,6)
    for x,d in ((-2.4,26.1),(3.9,12.),(.9,9.),(.95,11.4),(-7.6,14.9),(-10.8,12.6),(6.9,13.),(-6.2,20.4),(1.2,21.),(8.7,16.8),(-12.4,18.6)):
        lamp('Vieille ville • lanterne',xyz(x,d-.4,ville.ground(x,d)+1.5),9.,.3,'ffbd76')


t_quai = sin(radians(quai[2]))/cos(radians(quai[2]))


def tour_de_la_mairie(rng):
    """The eleven storeys of the town hall's offices, a slab of pale concrete behind the quay."""
    x, d = beffroi
    f = Frame('Tour de la mairie',x,d,ville.ground(x,d),quai[2]+3.)
    w, l, e, n = 1.72, .95, .345, 11
    h = n*e+.12
    prisme(f,rect(w,l),-.2,h,'Béton clair','Toit-terrasse')
    g = f.child(w*.5,l*.5,0.,90.)
    k = f.child(-w*.5,l*.5,0.,-90.)
    for i in range(3,n):
        z = .12+e*i
        for j in range(6):
            u = (w-.16)*((j+.5)/6-.5)
            panneau(f,u,-.007,z+.13,.2,.2,vitre(rng))
            f.box(u,-.012,z+.015,.25,.05,.025,'Béton rosé')
        for j in range(3):
            for q in (g,k):
                panneau(q,(j-1)*.27,-.007,z+.13,.15,.2,vitre(rng))
        f.box(0.,-.012,z-.055,w,.05,.03,'Blanc')
    for j in range(7):
        f.box((w-.16)*(j/6-.5),-.03,.1+(h+2.*e)*.5,.03,.06,h-2.*e-.12,'Blanc')
    f.box(0.,l*.5,h+.03,w+.1,l+.1,.07,'Béton clair')
    f.box(.1,l*.5,h+.2,1.,.5,.28,'Béton rosé')
    f.box(.1,l*.5,h+.35,1.1,.6,.03,'Béton clair')
    f.tube((-.35,l*.5,h+.3),(-.35,l*.5,h+1.),.014,'Blanc',.006,n=5)
    f.lump(-.35,l*.5,h+1.01,.022,.022,.026,'Feu rouge',n=5,bands=2)
    tricolour('Mairie • tour',*monde(f,.62,l*.5),ville.ground(x,d)+h+.95,.42,('2a4a9a','f8f6f0','cf2b36'),radians(quai[2]),vertical=True)
    f.tube((.62,l*.5,h),(.62,l*.5,h+.98),.012,'Blanc',n=5)


def cathedrale(rng):
    """Sainte-Marie-de-la-Seds: the classical front of 1701, a plain nave with buttresses and the square tower of 1740 under its iron cage."""
    x, d, turn = cathedrale_
    m = ville.size(d)*1.3
    f = Frame('Cathédrale',x,d,ville.ground(x,d)-.05,turn)
    f.x, f.d, f.z = f.x*m, f.d*m, f.z*m
    p, c = 'Pierre de taille', 'Calcaire'
    # The nave runs along x, aisles on both sides, a polygonal apse at the far end.
    prisme(f,[(-2.4,-.62),(2.6,-.62),(2.6,.62),(-2.4,.62)],-.3,2.05,p)
    prisme(f,[(-2.4,-1.25),(2.4,-1.25),(2.4,1.25),(-2.4,1.25)],-.3,1.12,p)
    g = f.child(.1,0.,0.)
    deux_pentes(g,5.,1.24,2.05,.42,tuiles[0],p,.07,d=-.62)
    for s in (-1,1):
        a, b = (-2.42,s*1.32), (2.42,s*1.32)
        f.face([(*a,1.09),(*b,1.09),(2.42,s*.6,1.42),(-2.42,s*.6,1.42)][::-s],tuiles[1])
    n = 7
    ring = [(2.6+.62*sin(pi*i/(n-1)),-.62*cos(pi*i/(n-1))) for i in range(n)]
    for a,b in zip(ring,ring[1:]):
        f.face([(*a,-.3),(*b,-.3),(*b,1.8),(*a,1.8)],p)
        f.face([(a[0]+.05,a[1]*1.08,1.78),(b[0]+.05,b[1]*1.08,1.78),(2.6,0.,2.3)],tuiles[2])
    for i in range(5):
        u = -1.9+.98*i
        baie(f,u,1.5,.26,.26,.03,c,vitres[(2,4,3)[i%3]],d=-.62)
        baie(f,u,.34,.24,.36,.03,c,vitres[(3,2,4)[i%3]],d=-1.25)
        q = f.child(u+.49,-1.25)
        q.box(0.,-.09,.5,.14,.2,1.6,p)
        q.face([(-.08,-.2,1.3),(.08,-.2,1.3),(.08,.02,1.46),(-.08,.02,1.46)],c)
    # The front: two orders of columns, a wide lower storey with scrolls and a pediment.
    g = f.child(-2.4,0.,0.,-90.)
    prisme(g,rect(2.72,.3,0.,-.16),-.3,1.25,c)
    prisme(g,rect(1.62,.3,0.,-.16),1.25,2.3,c)
    corniche(g,rect(2.72,.3,0.,-.16),1.32,'Marbre',.12,.09)
    corniche(g,rect(1.62,.3,0.,-.16),2.38,'Marbre',.12,.09)
    g.prism([(-.86,2.4),(.86,2.4),(0.,2.78)],-.2,.3,c)
    g.prism([(-.95,2.38),(-.86,2.38),(0.,2.76),(.86,2.38),(.95,2.38),(0.,2.86)],-.26,.34,'Marbre')
    for s in (-1,1):
        for u in (.32,.52,1.05,1.24):
            colonne(g,s*u,-.24,.12,1.06,.055,'Marbre',8)
        for u in (.3,.66):
            colonne(g,s*u,-.24,1.36,.88,.048,'Marbre',8)
        for i in range(5):
            a0, a1 = .5*pi*i/5, .5*pi*(i+1)/5
            g.face([(s*(.83+.5*(1.-sin(a0))),-.13,1.32),(s*(.83+.5*(1.-sin(a1))),-.13,1.32),(s*(.83+.5*(1.-sin(a1))),-.13,1.32+.55*(1.-cos(a1))),(s*(.83+.5*(1.-sin(a0))),-.13,1.32+.55*(1.-cos(a0)))][::-s],c)
        panneau(g,s*.8,-.166,.55,.2,.5,'Marbre')
    panneau(g,0.,-.168,.4,.4,.8,'Porte')
    baie(g,0.,.0,.46,.72,.05,'Marbre',d=-.163)
    baie(g,0.,1.52,.36,.38,.04,'Marbre',vitres[4],d=-.163)
    g.box(0.,-.36,.0,2.6,.4,.16,c)
    g.light('Cathédrale',(-.2,-1.9,.5),15.,.3,'ffdca6',(0.,0.,1.2))
    # The bell tower on the near side of the front.
    t = f.child(-1.86,-1.62,0.)
    b = .5
    prisme(t,[(-b,-b),(b,-b),(b,b),(-b,b)],-.3,3.3,p,'Toit-terrasse')
    for z in (.9,1.85,2.62):
        corniche(t,rect(2*b,2*b,0.,-b),z,c,.07,.05)
    for turn_ in (0.,-90.,90.):
        q = t.child(0.,0.,0.,turn_)
        for u in (-1,1):
            q.box(u*(b-.06),-b-.012,1.5,.12,.03,3.55,c)
        baie(q,0.,2.72,.3,.28,.035,c,vitres[1],d=-b)
        baie(q,0.,2.05,.16,.24,.03,c,vitres[2],d=-b)
        for v in (2.8,2.87,2.94,3.01):
            q.box(0.,-b-.016,v,.28,.012,.018,'Porte')
    corniche(t,rect(2*b,2*b,0.,-b),3.36,c,.12,.1)
    for i in range(4):
        a, e = [((-b,-b),(b,-b)),((b,-b),(b,b)),((b,b),(-b,b)),((-b,b),(-b,-b))][i]
        garde_corps(t,a,e,3.36,.14,'Fonte',.125,.008)
    # The wrought-iron cage with the bells inside.
    ring = lambda r, z, n=8: [(r*cos(2*pi*i/n+pi/8),r*sin(2*pi*i/n+pi/8),z) for i in range(n+1)]
    niveaux = ((3.36,.36),(3.92,.34),(4.12,.3),(4.3,.2),(4.42,.09))
    for (z0,r0),(z1,r1) in zip(niveaux,niveaux[1:]):
        for a,e in zip(ring(r0,z0)[:-1],ring(r1,z1)[:-1]):
            t.tube(a,e,.017,'Fonte',n=4)
        t.line(ring(r1,z1),.014,'Fonte',n=4)
    t.line(ring(.352,3.6),.013,'Fonte',n=4)
    tour(t,[(3.62,.17),(3.7,.15),(3.84,.1),(3.88,.03)],'Bronze',10)
    tour(t,[(4.0,.09),(4.05,.08),(4.12,.05)],'Bronze',8)
    t.tube((0.,0.,4.42),(0.,0.,4.86),.014,'Fonte',.006,n=4)
    t.beam((-.09,0.,4.7),(.09,0.,4.7),.018,.012,'Fonte')
    t.light('Clocher',(.1,-1.15,2.9),9.,.2,'ffd9a0',(0.,0.,3.7))


def opera(rng):
    """The opera of 1862: the entrance towards the harbour behind three arches, a pediment, and the high roof of the stage."""
    x, d = opera_
    m = ville.size(d)*1.12
    f = Frame('Opéra',x,d,ville.ground(x,d)-.05,quai[2]-3.)
    f.x, f.d, f.z = f.x*m, f.d*m, f.z*m
    p, c, a = 'Pierre de taille', 'Calcaire', 'Marbre'
    w, l, h = 2.7, 7.4, 2.45
    prisme(f,rect(w,l),-.3,h,p)
    f.box(0.,-.02,.86,w+.04,.08,.05,c)
    corniche(f,rect(w,l),h+.02,c,.16,.12)
    balustrade(f,(-w*.5+.04,.03),(-.86,.03),h+.03,.16,c)
    balustrade(f,(.86,.03),(w*.5-.04,.03),h+.03,.16,c)
    # Three tall bays between columns in the middle, statues in niches beside them.
    f.box(0.,-.05,h*.5,1.72,.16,h,c)
    for i in (-1,0,1):
        baie(f,i*.5,.0,.3,.5,.035,a,vitres[(4,5,3)[i+1]],d=-.13)
        baie(f,i*.5,1.0,.3,.62,.035,a,vitres[(5,4,5)[i+1]],d=-.13)
        panneau(f,i*.5,-.146,1.2,.012,.5,'Porte')
    for u in (-.76,-.25,.25,.76):
        colonne(f,u,-.19,.92,1.24,.05,a,10)
        statue(f.child(u,-.17,h+.04),.4,a,u > 0)
    f.box(0.,-.17,2.24,1.78,.24,.16,a)
    f.prism([(-.95,h+.03),(.95,h+.03),(0.,h+.42)],-.12,.3,c)
    f.prism([(-1.04,h+.02),(-.95,h+.02),(0.,h+.41),(.95,h+.02),(1.04,h+.02),(0.,h+.5)],-.18,.34,a)
    for s in (-1,1):
        q = f.child(s*1.1,-.004)
        baie(q,0.,1.05,.2,.46,.03,c,'Pierre grise')
        statue(q.child(0.,-.05,1.05),.4,a)
        baie(q,0.,.1,.24,.4,.03,c,vitres[3])
        k = f.child(s*w*.5,l*.5,0.,90.*s)
        for i in range(9):
            y = l*((i+.5)/9-.5)
            baie(k,y,1.1,.28,.62,.035,c,vitres[rng.choice((2,3,4,5))],n=6)
            baie(k,y,.1,.26,.42,.03,c,vitres[rng.choice((1,3))],n=6)
            k.box(l*(i/9-.5)+.02,-.02,h*.5,.09,.06,h-.06,c)
    # The roofs: slate over the house, higher over the stage, zinc along the ridge.
    croupes(f,w-.1,3.3,h+.05,.62,'Ardoise',.02,d=.42)
    prisme(f,rect(w-.36,2.9,0.,3.9),h,h+1.05,p)
    corniche(f,rect(w-.36,2.9,0.,3.9),h+1.08,c,.1,.07)
    croupes(f,w-.36,2.9,h+1.08,.66,'Ardoise',.04,d=3.9)
    for i in range(5):
        baie(f,(i-2)*.42,h+.52,.2,.26,.025,c,vitres[(1,3,2,4,1)[i]],d=3.9,n=6)
    for s in (-1,1):
        statue(f.child(s*.8,3.95,h+1.12),.42,'Bronze',s < 0)
    f.light('Opéra',(-1.7,-2.1,.5),15.,.35,'ffdca6',(0.,0.,1.4))
    f.light('Opéra',(1.6,-2.,.5),10.,.35,'ffdca6',(0.,0.,1.4))


def marche(rng):
    """The Cours Lafayette: stalls under parasols between two rows of plane trees, and the church of Saint-François-de-Paule at its lower end."""
    f = Frame('Marché')
    for i in range(11):
        d = 5.4+1.2*i
        x, z = halles+.05*(d-8.), ville.ground(halles,d) if d > 8. else .0
        for s in (-1,1):
            parasol(f.child(x+s*.36,d+rng.uniform(-.1,.1),z),.33,toiles[(i*2+s)%9],.44)
            f.box(x+s*.36,d-.05,z+.13,.5,.24,.04,('Orange','Vert','Rouge','Jaune','Blanc','Rose')[(i*3+s)%6])
        if i%2:
            for s in (-1,1):
                arbre(Frame('Arbres • tronc',x+s*.74,d+.3,z),'Crown clusters • platanes','Platane',1.72,.62,rng,6)
        passants(Frame('Passants'),[(x+rng.uniform(-.1,.1),d+.5,z,rng.choice((1,2,3)))],rng,.27)
    g = Frame('Quay • paving • cours')
    a, b = halles-.05*2.6, halles+.05*14.
    g.face([(a-.95,8.-2.55,.004),(a+.95,8.-2.55,.004),(halles+.95,8.,.004),(halles-.95,8.,.004)],'Pierre grise')
    lamp('Marché • lanterne',xyz(halles,7.,1.3),7.,.25,'ffc27c')
    # The church: a narrow curved front in two storeys with a small bell tower.
    q = Frame('Saint-François',11.6,8.9,0.,quai[2]-6.)
    p, c = 'Enduit ivoire', 'Calcaire'
    prisme(q,rect(1.5,3.2,0.,.1),-.2,1.95,p)
    deux_pentes(q.child(0.,1.7,0.,90.),3.2,1.5,1.95,.42,tuiles[0],p,.05,d=-.75)
    bow = [(-.86,.12),(-.6,.0),(-.3,-.1),(0.,-.13),(.3,-.1),(.6,.0),(.86,.12)]
    for z0,z1,k in ((-.2,1.12,1.),(1.12,2.2,.78)):
        for a,b in zip(bow,bow[1:]):
            q.face([(a[0]*k,a[1],z0),(b[0]*k,b[1],z0),(b[0]*k,b[1],z1),(a[0]*k,a[1],z1)],p)
        for a,b in zip(bow,bow[1:]):
            q.beam((a[0]*k*1.03,a[1]-.02,z1),(b[0]*k*1.03,b[1]-.02,z1),.07,.12,c)
        for a in bow[::2]:
            q.box(a[0]*k*.985,a[1]-.015,(max(0.,z0)+z1)*.5,.08,.05,z1-max(0.,z0),c)
    q.face([(-.67,.115,2.19),(.67,.115,2.19),(.36,.115,2.5),(0.,.115,2.66),(-.36,.115,2.5)],p)
    baie(q,0.,.0,.34,.56,.04,c,'Porte',d=-.135)
    baie(q,0.,1.36,.26,.34,.03,c,vitres[4],d=-.135)
    t = q.child(-.98,.75,0.)
    prisme(t,rect(.52,.52,0.,-.26),-.2,2.9,p)
    corniche(t,rect(.52,.52,0.,-.26),2.92,c,.09,.07)
    baie(t,0.,2.35,.18,.24,.025,c,vitres[1],d=-.26)
    tour(t,[(2.92,.3),(3.1,.26),(3.3,.12),(3.36,.03)],'Ardoise',8)
    t.tube((0.,0.,3.3),(0.,0.,3.6),.01,'Fonte',n=4)


def quartiers(rng):
    """The blocks above the boulevard, villas on the slopes and pines between them, as far as the foot of the mountain."""
    ville.hill(-9.5,66.,13.,1.1,12.).hill(9.,70.,12.,1.4,11.).hill(1.5,62.,9.,.7,8.)
    x, d = opera_
    ville.reserve(x,d+3.2,3.6,10.4)
    for h,w,l,style,u,top,turn in ((3.6,1.5,1.,'slab',-6.6,.4875,.2),(3.1,1.2,1.2,'glass',4.4,.4835,-.2),(2.8,1.7,.9,'slab',10.6,.486,.15),(3.3,1.4,.9,'slab',-12.2,.4865,.1),(2.6,1.9,.8,'slab',16.6,.4845,-.1)):
        a, b = ville.spot(u,top)
        k = ville.size(b)
        ville.put(bd.skyscraper(h*k,w*k,l*k,style=style,tone='e9dfcb' if style == 'slab' else None),a,b,turn)
    a, b = ville.spot(8.2,.482)
    ville.put(bd.church(2.3*ville.size(b),1,wall='cream',roof='redtile',cap='slate'),a,b,.5,flood=.2)
    a, b = ville.spot(-10.2,.479)
    ville.put(bd.tower(2.2*ville.size(b),.5*ville.size(b),wall='cream',cap='redtile'),a,b,.2,flood=.15)
    # The boulevard with its plane trees crosses the town behind the opera's square.
    ville.avenue([(-34.,35.6),(-8.,36.8),(2.,37.4),(14.,39.),(36.,42.)],1.1)
    bruit = lambda x, d: sin(.43*x+1.3)*cos(.31*d)+.5*sin(.9*x-.5*d)
    def genre(x, d):
        n = bruit(x,d)
        if d < 33.:
            return 'old' if n > -.9 else 'square'
        if d < 47.:
            return 'park' if n < -1.05 else 'quarter'
        if d < 60.:
            return 'estate' if n > .55 else 'park' if n < -.9 else 'quarter' if n > -.1 else 'villas'
        if d < 74.:
            return 'estate' if n > 1.05 else 'copse' if n < -.6 else 'villas'
        return 'villas' if n > -.05 else 'copse'
    ville.fill(genre,walls=('f1e4ca','ecd6b0','e5c79c','e2b796','f5ecdb','dcd1c0'),roofs=('c98159','b9714f','d28f68','a9684c'),trees=('4b6b3b','39583a','5f7c45','7d9150'),
               roof=('gable','hip','flat','gable'),old=('gable','gable','gabled'),floors=(3,4,4,5),rise=.2,leafy=1.15,lit=.3,lamps=7,cypress=.14,pines=.34,paving='b3a48f',lawn='7d8f58',
               glow=.45,slabs=(5,6,7,8),crops=('6f8552','7d8f58','66804e'),drape=True)
    ville.stats()


# --- Mont Faron and its neighbours --------------------------------------------------------------------

crete = ((-17.,.12), (-14.,.24), (-12.,.42), (-10.5,.68), (-9.2,.98), (-8.2,1.34), (-7.4,1.8), (-6.8,2.3), (-6.35,2.95), (-5.95,3.62), (-5.5,3.92), (-4.7,4.06), (-4.,4.18), (-3.4,4.56), (-2.9,4.9), (-2.1,5.02),
         (-.9,4.98), (.2,5.16), (1.3,5.44), (2.2,5.52), (3.1,5.42), (4.1,5.2), (5.,4.86), (5.9,4.62), (6.8,4.6), (7.6,4.74), (8.5,5.), (9.3,5.06), (9.9,4.86), (10.4,4.3), (10.9,4.02), (11.8,3.82), (12.5,3.4),
         (13.4,2.72), (14.6,1.92), (16.,1.26), (18.,.78), (20.5,.45), (23.5,.14))
ravins = ((-3.75,.8,.5,-.2), (-.95,.9,.5,.16), (2.9,.7,.42,-.1), (5.75,1.1,.62,.12), (10.05,.8,.46,.22))


def adouci(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)


def faron(d=178., foot=lisiere, haze=.12):
    """Mont Faron, 584 m: a wall of pale limestone in dipping beds. Two broken lines of cliffs, ravines between buttresses, scree below them, scrub on the
    ledges and pines at the foot. The heights are drawn from memory on the outline above, light and shade follow the relief."""
    left, right, spread = -17., 23.5, 6.8
    nu, nf, nw = round((right-left)/.084), 340, 112
    us, ws = np.linspace(left,right,nu+1), np.linspace(0.,spread,nf+1)
    px, ph = np.array([p[0] for p in crete]), np.array([p[1] for p in crete])
    grand = float(ph.max())
    line = sum(np.interp(us+o,px,ph) for o in (-.2,-.1,0.,.1,.2))/5.
    line = line+.08*bd._fractal(us*.8,us*0+2.7,5,3)+.05*bd._fractal(us*2.9,us*0+7.1,9,4,.6)
    U, W = np.meshgrid(us,ws,indexing='ij')
    F = W/spread
    drift = .75*bd._noise(U*.24,W*.3+2.,21)*np.minimum(1.,2.5*F)
    base = np.interp(U+drift,us,line)
    plein = np.minimum(1.,base/4.)
    # Two lines of cliffs that wander along the wall, change their height and break off.
    b1, b2 = .045+.055*bd._fractal(U*.42,U*0+1.5,31,3), .29+.09*bd._fractal(U*.37,U*0+8.5,33,3)
    c1 = .19*np.clip(.72+1.*bd._fractal(U*.55,U*0+4.4,35,3),.12,1)
    c2 = .15*np.clip(.6+1.3*bd._fractal(U*.5,U*0+6.6,37,3),0,1)
    forme = 1.-c1*adouci((F-b1)/.05)-c2*adouci((F-b2)/.055)-(1.-c1-c2)*(1.-(1.-F)**1.55)
    haut = base*forme
    # Ravines from the edge of the plateau down to cones of scree.
    fuseau = adouci((F-.015)/.09)*(1.-adouci((F-.5)/.28))
    eboulis, creux_ = np.zeros_like(haut), np.zeros_like(haut)
    for u0,force,large_,pente_ in ravins:
        axe = u0+pente_*W+.22*bd._noise(W*.9,W*0+u0,29)
        g = np.exp(-((U-axe)/(large_*(.42+1.15*F)))**2)
        haut = haut-.6*force*g*fuseau*plein
        creux_ = np.maximum(creux_,g*force)
        cone = np.clip(1.-np.abs(U-axe)/(.1+1.9*np.clip(F-.4,0,1)),0,1)*adouci((F-.4)/.07)*(1.-adouci((F-.72)/.14))
        eboulis = np.maximum(eboulis,cone*force)
        haut = haut+.12*cone*force
    # Slanting buttresses of uneven width, then finer runnels.
    # Broken spurs, broad and rounded at the west end, narrow towards the fort.
    pan = bd._fractal(U*.21,W*.23,38,3)
    phase = U*.35+.008*U**2+1.35*pan+.4*bd._noise(U*.29,W*.26,39)+.15*W
    cote_ = 1.-np.abs(2.*(phase-np.floor(phase))-1.)
    rampe = np.clip(.26+.58*bd._noise(U*.41,W*.2,43),.04,.46)
    haut = haut+rampe*(cote_**.85-.5)*np.sin(pi*np.minimum(1.,.06+1.15*F))**.8*plein*(1.-.7*eboulis)
    haut = haut+.31*bd._fractal(U*.9,W*.7,45,4)*np.sin(pi*np.minimum(1.,F*1.1))**.7*plein
    gu, gw = np.gradient(haut,us,ws)
    creuse, cu, cw, prof = np.zeros_like(haut), np.zeros_like(haut), np.zeros_like(haut), .13
    for k,tile in enumerate((.95,2.,4.1)):
        h, a, b = bd._gullies(U*tile+3.7*k,W*tile*.8,-1.35*gu-cu,-1.35*gw-cw,41+17*k)
        creuse = creuse+prof*(h-.55)/tile*.62
        cu, cw = cu+a*prof*1.2, cw+b*prof*1.2
        prof *= .8
    calme = np.clip(F*8,.08,1)*np.clip((1-F)*2.6,0,1)*plein*(1.-.75*eboulis)
    haut = haut+creuse*calme
    # The beds. They dip gently to the right and break off where the noise says so.
    couche, plonge = .4, .055
    cote = haut+plonge*U+.26*bd._fractal(U*.27,W*.3,51,3)
    q = cote/couche+.3*bd._noise(U*.5,cote*1.3,53)
    n, r = np.floor(q), q-np.floor(q)
    longueur = np.clip(.68+1.2*bd._fractal(U*.33+3.1*n,n*1.7,57,3),0,1)
    force = .8*longueur*adouci((haut-.8)/.9)*(1.-.9*np.clip(eboulis*1.6,0,1))*adouci(F/.04)
    haut = haut+couche*(n+adouci((r-.55)/.3)-q)*force
    falaise = np.exp(-((r-.7)/.15)**2)*force
    corniche_ = (1.-adouci((r-.1)/.42))*force
    gu, gw = np.gradient(haut,us,ws)
    raide = np.sqrt(gu*gu+gw*gw)
    roc = np.clip(np.maximum(.95*falaise,(raide-1.25)/1.1),0,1)
    # Scrub on ledges and gentle ground, pines below, in the ravines and on the plateau.
    tache, fin = bd._fractal(U*1.15,W*1.5,61,4), bd._fractal(U*5.3,W*6.1,63,3,.6)
    garrigue = np.clip(.77+1.4*tache+.9*fin-1.1*roc+.5*corniche_-.55*eboulis+.3*creux_+.5*np.clip(F-.2,0,.6),0,1)
    # Pines climb up the shaded gullies. Leave pale scars where the scree
    # reaches the foot. Separate tree crowns from the beds on the rock face.
    bois = F-.21+.38*tache+.18*fin+.46*pan-.36*eboulis+.42*creux_*(1.-eboulis)
    plateau = adouci((.05-F+.05*tache)/.04)*np.clip(.48+1.9*bd._fractal(U*.9,U*0+3.,67,3),0,1)
    pins = np.maximum(plateau,np.maximum(adouci(bois/.11),adouci((1.78-haut+.6*tache)/.45)))*(1.-.31*roc*(F < .5))
    haut = haut+.085*pins*(.5+.75*bd._noise(U*6.3,W*7.3,71)+.45*bd._noise(U*12.9,W*14.7,73))+.03*garrigue*fin
    gu, gw = np.gradient(haut,us,ws)
    norm = np.sqrt(gu*gu+gw*gw+1)
    soleil, suns = [], bd._suns()
    for phase_ in ('evening','dawn','day'):
        x, w, z = suns[phase_]
        soleil.append(np.clip((-gu*x-gw*w+z)/norm,0,1)*bd._shadow(haut,us[1]-us[0],ws[1],suns[phase_]))
    soleil[2] = .6*soleil[2]
    creux = bd._blur(haut,5)-haut
    ouvert = np.clip(1.-creux/.2*.5,.4,1.35)*(.66+.3/norm)
    def ton(h):
        return np.array(color(h)[:3])
    a = np.clip(.5+.9*bd._fractal(U*1.7,cote*2.6,81,4),0,1)[...,None]
    pierre = ton('ddceb6')*a+ton('ab9c88')*(1-a)
    b = np.clip(1.6*bd._fractal(U*3.6+.4*cote,cote*.6,83,3)-.05,0,1)[...,None]*roc[...,None]
    pierre = pierre*(1-.6*b)+ton('c48c5c')*.6*b                       # ochre stains run down the cliffs
    joint = np.exp(-((r-.46)/.1)**2)*np.clip(longueur*1.5,0,1)*np.clip(roc+.35,0,1)
    pierre = pierre*(1-.28*joint[...,None])                             # shadow lines between the beds
    m = np.clip(.5+1.2*bd._noise(U*2.3,W*2.9,85),0,1)[...,None]
    cailloux = ton('d6c7ae')*m+ton('b8ab94')*(1-m)
    pierre = pierre*(1-.7*eboulis[...,None])+cailloux*.7*eboulis[...,None]
    m = np.clip(.5+1.2*bd._noise(U*.8,W*1.3,87),0,1)[...,None]
    vert = ton('42603c')*m+ton('8a8d54')*(1-m)
    m = np.clip(.5+1.3*bd._noise(U*2.9,W*3.3,89),0,1)[...,None]
    foret = ton('193e35')*m+ton('5f7c40')*(1-m)
    g, t = (.92*garrigue)[...,None], pins[...,None]
    teinte = (pierre*(1-g)+vert*g)*(1-t)+foret*t
    # Rows of the mesh stand closer together on the cliffs.
    pas = np.sqrt(np.diff(ws)**2+np.mean(np.abs(np.diff(haut[(us > -5.) & (us < 10.)],axis=1)),0)**2)
    arc = np.concatenate(((0.,),np.cumsum(pas)))
    rang = np.interp(np.linspace(0.,arc[-1],nw+1),arc,np.arange(nf+1.))
    lo = np.minimum(nf-1,rang.astype(int))
    part = rang-lo
    def pris(v):
        t = part[None,:,None] if v.ndim == 3 else part[None]
        return v[:,lo]*(1-t)+v[:,lo+1]*t
    haut, teinte, ouvert, pins, *soleil = (pris(v) for v in (haut,teinte,ouvert,pins,*soleil))
    ws = np.interp(rang,np.arange(nf+1.),ws)
    points = np.empty((nu+1,nw+1,3))
    base_v, monte = (.5-foot)*lens.rise, .3
    for j in range(nw+1):
        depth_j = d-ws[j]/lens.scale(d)*.9
        v = base_v+monte*(1-ws[j]/spread)+haut[:,j]*(1-monte/grand)-1.2*max(0.,ws[j]/spread-.92)/.08
        a_ = depth_j-lens.d
        b_ = a_*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
        points[:,j,0] = lens.x+us*(a_*lens.c-b_*lens.s)/focus
        points[:,j,1] = depth_j
        points[:,j,2] = lens.z+b_
    brume = np.clip(haze+.24*(1-np.clip(haut/2.8,0,1))**1.4*(1-haze),0,.97)
    # The foot goes on below the pines, for the last tab.
    pied = points[:,-1:].copy()
    pied[:,0,2] -= bd.SKIRT/lens.scale(d)
    points = np.concatenate((points,pied),1)
    teinte, ouvert, brume = (np.concatenate((v,v[:,-1:]),1) for v in (teinte,ouvert,brume))
    soleil = [np.concatenate((v,v[:,-1:]),1) for v in soleil]
    world = np.stack((C*points[...,0]+S*points[...,1],-S*points[...,0]+C*points[...,1],points[...,2]),-1)
    n = nw+2
    i, j = np.meshgrid(np.arange(nu),np.arange(nw+1),indexing='ij')
    k = (i*n+j).ravel()
    tone = '%02x%02x%02x'%tuple(round(255*float(v)**(1/2.2)) for v in teinte.reshape(-1,3).mean(0))
    ob = mesh('Valley • Mont Faron',world.reshape(-1,3).tolist(),np.stack((k,k+1,k+n+1,k+n),1).tolist(),bd._painted('Mont Faron',haze,.05,(11.,.1),tone),True)
    def attribut(label, kind, slot, data):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    rgba = np.ones((nu+1,n,4))
    rgba[...,:3] = np.stack(soleil,-1)
    attribut('Sunlight','FLOAT_COLOR','color',rgba)
    rgba = rgba.copy()
    rgba[...,:3] = teinte
    attribut('Tint','FLOAT_COLOR','color',rgba)
    attribut('Openness','FLOAT','value',ouvert)
    attribut('Mist','FLOAT','value',brume)
    ob.visible_shadow = ob.visible_diffuse = False
    # The rock is deliberately smooth. Break its edges with little clumps
    # of umbrella-shaped crowns on ledges, mostly following the colour map.
    pins_du_faron(points, pins, us)
    return bd.Range(lens,us,line,nw,points)


def pins_du_faron(points, pins, us):
    r = Random(1797)
    p = city_parts()
    verdure = [bd._matter(t,.105,.07) for t in ('254839','365739','486238','708544','839149')]
    faces = [(6,(i+1)%6,i) for i in range(6)]+[(i,(i+1)%6,7) for i in range(6)]
    for _ in range(8200):
        i, j = r.randrange(len(us)), r.randrange(84)
        u = us[i]
        if r.random() > pins[i,j]**2 or not -10. < u < 18.:
            continue
        x,d,z = points[i,j]
        k = 1./lens.scale(d,z)
        w = k*r.uniform(.052,.129)
        if j < 3 and any(abs(u-a) < .7 for a in (-5.,-1.9,1.95,2.75,9.)):
            continue
        tone = r.choice((0,0,1,1,1,2,2,3))
        for dx in (0.,-1.,1.1):
            w1 = w if not dx else w*r.uniform(.44,.95)
            a, b, h = x+w*dx, d-r.uniform(.12,.78)*w1, z+w1*r.uniform(.35,.88)
            angle = r.uniform(0,pi/3)
            ring = [(a+w1*cos(t),b+.86*w1*sin(t),h+w1*r.uniform(-.3,.1)) for t in (n*pi/3+angle for n in range(6))]
            p.add(ring+[(a,b,z-.45*w1),(a-.22*w1,b,h+.52*w1)],faces,verdure[tone+(dx>0)])
    ob = p.draw('Valley • Pins du Faron',0,0,0)
    ob.visible_shadow = ob.visible_diffuse = False


def sur_la_pente(mont, u, t):
    """A point on the front of a mountain between its grid lines."""
    i = min(len(mont.us)-2,max(0.,(u-mont.us[0])/(mont.us[1]-mont.us[0])))
    j = min(mont.rows-1.,max(0.,t*mont.rows))
    a, b = int(i), int(j)
    p, q = i-a, j-b
    g = mont.points
    return (g[a,b]*(1-p)*(1-q)+g[a+1,b]*p*(1-q)+g[a+1,b+1]*p*q+g[a,b+1]*(1-p)*q)


def sur_le_faron(mont, rng):
    """The road, the forts on the crest, the memorial and the red cable car with its two stations."""
    e = 1./lens.scale(176.)                                # a frame metre at the depth of the mountain
    h = .15
    route, mur_, pierre, sombre, rouge, blanc = (bd._matter(t,h,.05) for t in ('e2d5bd','7d7462','bfae92','3f454b','d8281f','efe8da'))
    lumiere = bd._spark('ffc27a',5.,h)
    p = city_parts()
    def chaussee(points, w):
        """A road that climbs evenly in the picture. Every point lies on the slope behind (u, height in the frame)."""
        g, last = mont.points[:,:-1], None
        haut = (.5-np.array([[lens.see(*g[i,j])[1] for j in range(g.shape[1])] for i in range(g.shape[0])]))*lens.rise
        fin = []
        for a,b in zip(points,points[1:]):
            k = max(1,round(abs(b[0]-a[0])/.085))
            fin += [(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*(i/k)+.03*sin(5.*(a[0]+(b[0]-a[0])*i/k))) for i in range(k)]
        for u,v in fin+[points[-1]]:
            i = int(np.argmin(np.abs(mont.us-u)))
            j = int(np.argmax(haut[i,::-1] >= v))
            j = g.shape[1]-1-j
            q = np.array(g[i,j])+np.array((0.,-.15,0.))
            q[0], q[2] = lens.at(u,.5-v/lens.rise,q[1])
            if last is not None and abs(q[1]-last[1]) < 1.6*e:
                dz = np.array((0.,0.,w*e))
                p.add([tuple(last-dz*.5),tuple(q-dz*.5),tuple(q+dz*.5),tuple(last+dz*.5)],[(0,1,2,3)],route)
                p.add([tuple(last-dz*1.1),tuple(q-dz*1.1),tuple(q-dz*.5),tuple(last-dz*.5)],[(0,1,2,3)],mur_)
            last = q
    chaussee(((-6.3,2.5),(-4.6,3.1),(-2.5,3.75),(-.9,4.2)),.032)
    chaussee(((-.9,4.25),(-2.6,4.75),(-4.3,5.2),(-4.95,5.4)),.03)
    chaussee(((13.2,3.),(11.6,3.7),(10.6,4.2),(9.6,4.75),(8.3,5.3)),.03)
    def fort(u, w, t, tone=pierre, tours=0, talus=.05):
        """A low fort on the edge of the plateau: a sloping wall with embrasures, barracks behind it."""
        x, d, z = mont.crest(u)
        d -= .3
        p.block(x,d,z+(t*.5-.06)*e,w*e,.5*e,(t+.12)*e,tone)
        p.block(x,d-.27*e,z+(t*.32-.06)*e,(w+talus)*e,.08*e,(t*.64+.12)*e,tone)
        n = max(2,round(w/.17))
        for i in range(n):
            a = x+w*e*((i+.5)/n-.5)
            p.block(a,d-.26*e,z+t*.76*e,.035*e,.02*e,.05*e,sombre)
        for s in range(tours):
            a = x+w*e*(.42-.84*s)
            p.block(a,d-.1*e,z+(t*.5+.04)*e,.16*e,.3*e,(t+.14)*e,tone)
        p.block(x+.12*w*e,d+.1*e,z+(t+.03)*e,.4*w*e,.24*e,.06*e,tone)
        return x, d, z
    fort(9.,1.15,.13,tours=2)
    fort(-5.,.6,.11)
    fort(-1.9,.75,.1,tours=1)
    # The tower of 1845 with the memorial of the landings, and its flag.
    x, d, z = mont.crest(2.75)
    p.block(x,d-.3,z+.1*e,.34*e,.3*e,.32*e,pierre)
    p.block(x,d-.3,z+.27*e,.38*e,.34*e,.035*e,blanc)
    p.block(x,d-.3,z+.42*e,.012*e,.012*e,.3*e,sombre)
    for i,t in enumerate(('2a4a9a','f8f6f0','cf2b36')):
        p.block(x+(.03+.045*i)*e,d-.3,z+.52*e,.045*e,.004,.09*e,bd._matter(t,h,.05))
    # The cable car. Its two cabins pass each other half way, both drawn larger than they are.
    bas, haut_ = np.array(sur_la_pente(mont,4.35,.8)), np.array(mont.crest(1.95))
    haut_ += np.array((0.,-.4,.1*e))
    bas += np.array((0.,-.6,.16*e))
    p.block(haut_[0],haut_[1],haut_[2]-.05*e,.42*e,.3*e,.22*e,blanc)
    p.block(haut_[0],haut_[1],haut_[2]+.075*e,.48*e,.34*e,.035*e,rouge)
    p.block(bas[0],bas[1],bas[2]-.06*e,.46*e,.34*e,.26*e,blanc)
    p.block(bas[0],bas[1],bas[2]+.09*e,.52*e,.38*e,.035*e,rouge)
    def cable(t, s):
        q = bas+(haut_-bas)*t
        return q+np.array((s*.105*e,-.35*e-1.1*e*sin(pi*t),(-.16*sin(pi*t)+.05)*e))
    for s in (-1,1):
        for i in range(12):
            a, b = cable(i/12.,s), cable((i+1)/12.,s)
            t = np.array((.015*e,0.,.009*e))
            p.add([tuple(a-t),tuple(b-t),tuple(b+t),tuple(a+t)],[(0,1,2,3)],sombre)
    for t in (.24,.66):
        g = cable(t,0.)
        sol = sur_la_pente(mont,4.35+(1.95-4.35)*t,.8-.76*t)
        p.block(g[0],g[1]+.1*e,(g[2]+sol[2])*.5-.05*e,.03*e,.03*e,max(.16*e,abs(g[2]-sol[2])+.1*e),sombre)
        p.block(g[0],g[1]+.02*e,g[2]+.0*e,.26*e,.03*e,.026*e,sombre)
    cabine = bd._matter('e82116',.048,.05)
    vitre = bd._matter('163942',.045,.05)
    for t,s in ((.34,-1),(.66,1)):
        g = cable(t,s)
        def piece(x,d,z,w,b,a,ton):
            p.block(g[0]+x*e,g[1]+d*e,g[2]+z*e,w*e,b*e,a*e,ton)
        piece(0,-.02,-.07,.024,.012,.14,sombre)
        piece(0,-.02,-.28,.43,.21,.30,cabine)
        piece(0,-.02,-.12,.45,.23,.025,blanc)
        piece(0,-.132,-.30,.428,.013,.018,blanc)
        for i in (-1,0,1):
            piece(i*.131,-.132,-.215,.112,.013,.119,vitre)
        piece(.166,-.132,-.37,.035,.012,.032,lumiere)
    for q in (haut_,bas):
        for i in range(3):
            p.block(q[0]+(i-1)*.12*e,q[1]-.18*e,q[2]-.03*e,.05*e,.012*e,.05*e,lumiere)
    ob = p.draw('Valley • Mont Faron • ouvrages',0,0,0)
    ob.visible_shadow = False


def horizon(rng):
    """The pines and villas at the foot of the mountain, then the wall itself, Mont Caume on the left, Coudon on the right and the last ranges."""
    foot = lisiere
    bd.mountains('Sainte-Baume',[(-31.,1.75),(-26.,2.1),(-21.,2.35),(-16.,2.5),(-11.,2.3),(-7.5,2.05),(-3.,1.7),(12.,1.4),(16.,1.75),(22.,1.6),(27.,1.85),(31.,1.6)],
                 242.,foot,haze=.6,sky=.2,rugged=.4,treeline=.6,rock=('b9aea6','938d92'),cover=('66786f','86937a'),seed=33,detail=.42,mist=.2)
    bd.mountains('Croupatier',[(-31.,2.2),(-28.,2.45),(-25.6,2.3),(-23.,1.75),(-20.4,1.5),(-18.,1.25),(-15.,1.),(-12.,.7),(-9.,.35),(-6.,.1),(31.,.1)],
                 206.,foot,haze=.34,sky=.09,rugged=.55,treeline=.75,rock=('d8cbb6','a69c92'),cover=('5d7657','84915e'),seed=12,detail=.5,mist=.2)
    bd.mountains('Mont Caume',[(-31.,.4),(-22.,.8),(-18.5,1.35),(-16.,1.95),(-14.2,2.35),(-12.8,2.75),(-11.6,3.02),(-10.5,3.12),(-9.7,2.98),(-8.9,2.62),(-8.,2.2),(-7.,1.75),(-5.6,1.2),(-3.,.6),(2.,.2),(31.,.1)],
                 216.,foot,haze=.4,sky=.12,rugged=.75,treeline=.62,rock=('dccfbc','a89e98'),cover=('617a5e','859368'),seed=27,detail=.72,mist=.22)
    bd.mountains('Coudon',[(-31.,.1),(6.,.1),(11.,.5),(13.4,.95),(15.,1.4),(16.4,1.95),(17.5,2.42),(18.2,2.66),(18.8,2.7),(19.15,2.56),(19.4,1.95),(19.8,1.5),(20.8,1.12),(22.6,.8),(25.,.55),(31.,.3)],
                 204.,foot,haze=.27,sky=.07,rugged=.9,treeline=.5,rock=('e6d9c4','b0a598'),cover=('587152','838f5e'),seed=44,detail=.78,mist=.2)
    mont = faron()
    sur_le_faron(mont,rng)
    bd.hills('Super-Toulon',[(-31.,.7),(-25.,.95),(-20.,.75),(-15.,1.05),(-11.,.82),(-8.4,.8),(-6.4,1.22),(-4.4,1.5),(-2.2,1.18),(-.2,1.06),(1.6,1.34),(3.6,1.62),(5.4,1.28),(7.4,1.1),(9.4,1.42),(11.6,1.62),(14.,1.2),(17.,.86),(20.,.74),(24.,.92),(31.,.6)],
             132.,foot,haze=.13,woods=('2f4a35','587044'),canopy=.17,detail=.85,seed=19,lights=(120,-21.,20.),mist=.1,rock=('8d8a68','6f7a55'),treeline=1.2)


# -------------------------------------------------------------------------------------------------------

haze(['Sol de la ville','Calcaire','Pierre de taille','Marbre','Toit-terrasse','Chaux','Ardoise','Terre cuite','Porte','Zinc',*enduits,*tuiles,*vitres],15.,112.,.42)
group('09  •  Mont Faron')
horizon(Random(1977))
quartiers(Random(1862))
group('10  •  Vieille ville')
sol_de_la_ville()
vieille_ville(Random(1604))
tour_de_la_mairie(Random(1971))
cathedrale(Random(1701))
opera(Random(1862))
marche(Random(1740))
group('11  •  Quai Cronstadt')
sols()
cronstadt(Random(1954))
rue_d_alger(Random(1848))
mairie(Random(1657))
genie(Random(1847))
group('12  •  Rade')
eau()
mole(Random(1610))
jetee(Random(1930))
bateaux(Random(1787))
port_de_plaisance(Random(1905))
au_large(Random(1911))
group('13  •  Port marchand')
rive_est(Random(1920))
ferry(Frame('Ferry',12.4,-12.05,mer+.02,quai[2]+181.5),15.5,Random(1968))
stade(Random(1920))
group('14  •  Base navale')
base_navale(Random(1738))
finish()
