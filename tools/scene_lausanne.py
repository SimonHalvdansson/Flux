"""Lausanne. The cathedral above Lake Geneva and the Alps of Savoy, seen from the high park north of the old town.

The camera looks south, bearing 187 degrees: x points west, d south. The evening sun stands on the right. True order from left to right:
the vineyards of Lavaux (120 degrees, moved in to the left edge), Pont Bessières (184), the cathedral (187), the castle Saint-Maire in front
of it (189), Saint-François (195), the harbour of Ouchy (197), Palais de Rumine (201), the tower of Bel-Air (206). The choir points east, so we
see the north side of the cathedral with the choir on the left and the bell tower at the right end. The rose window is on the far side.

Drawn from memory, without photographs, a map or research notes. Everything counts as unchecked. One unit is about 7 m on the
cathedral and 4 m in the park. The ground between the landmarks is pressed together.
Moved in: Lavaux and the high peaks from the left, the lookout tower of Sauvabelin, which stands behind the viewer, and the garden side of
the country house, which looks away from us. Invented: the farm, the viewpoint, the market stalls and the row of trees by the bell tower.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_parts
from civic import archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, aim_camera, color, focus, foliage, key, moments

vue, mire = radians(14.), 4.3
aim_camera(xyz(0.,-focus*cos(vue),mire+focus*sin(vue)),14.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mire-.6))

import backdrop as bd  # reads the camera above
from city_plots import Plots

lens, plots, sort = bd.Lens(), Plots(), Random(1275)      # the year in which the cathedral was consecrated
RIVE, LARGE = .469, .405                                   # near and far shore of the lake, from the top of the frame


# --- Materials ---------------------------------------------------------------------------
for name,tone,shade,course in (
        ('Molasse','d0bd92','a48f66',.15), ('Molasse claire','e2d1a8','bfa97c',.15), ('Molasse sombre','aa986f','7c6c4c',.15), ('Molasse verte','b9b793','8d8c6c',.15),
        ('Mur de terrasse','b3a585','85795f',.2), ('Brique du château','b4694a','824633',.075)):
    city_bond(surface(name,tone,.86,texture=(shade,(1.6,1.8,2.2),.014)),True,course=course)
for name,tone,shade in (
        ('Crépi crème','f1dfb8','d6bb8a'), ('Crépi ivoire','f5eedc','d9ccb0'), ('Crépi sable','e5c898','c09c66'), ('Crépi jaune','efcf8c','cba661'),
        ('Crépi vert','cdd0b8','a5a98e'), ('Crépi rose','e4b79b','c08f74'), ('Crépi gris','d2cbbd','aaa294'), ('Crépi blanc','fbf6ea','e2dac8'),
        ('Pavés','a89d8c','837868'), ('Dalles','cabda5','a59880'), ('Enrobé','6f6d70','575558'), ('Gravier','dccba6','bda77c'),
        ('Pelouse','8aa552','64823b'), ('Pré','8fae52','66893a'), ('Terre','8f7150','6a5037'), ('Buis','4c7239','34532c'), ('Cour','aba184','857c62')):
    surface(name,tone,.82,texture=(shade,(2.1,2.3,2.7),.012))
for i,(tone,shade) in enumerate((('946049','60402f'), ('7f5443','513529'), ('a06d53','6d4836'), ('70503f','473229'), ('a97e64','765544'), ('8a6650','5b4335'))):
    city_bond(surface(f'Tuile {i}',tone,.84,texture=(shade,(1.5,1.7,2.6),.016)),course=.095)
city_bond(surface('Tuile brune','7d553f',.84,texture=('4f3526',(1.7,1.9,2.8),.016)),course=.095)
for name,tone,rough,metal in (('Fer','2c2f35',.45,.4), ('Fonte','3a4247',.45,.3), ('Cuivre','6f9c8b',.5,.3), ('Or','e6b553',.3,.65), ('Toile','f7eeda',.75,0.),
                              ('Bois','8a6040',.7,0.), ('Bois sombre','5b3f2e',.7,0.), ('Bois clair','c39a68',.7,0.), ('Boiserie','eee6d6',.7,0.), ('Ombre','29262a',.9,0.)):
    surface(name,tone,rough,metal)
shader = surface('Vitrail','3f4d66',.6,.0,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb25e')
for frame,phase in moments:                               # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=.95,dusk=.55,evening=.03,dawn=.05).get(phase,0.),frame)
tuiles = tuple(f'Tuile {i}' for i in range(6))


# --- Geometry ----------------------------------------------------------------------------
class Repere(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. k is the scale."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def plat(f, u, y, z, w, h, m):
    """A flat upright panel from the height z, on the plane y of a wall that looks to -v."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r = min(.95*w,.5*h)
    k = (r*r+w*w/4)/w
    t = atan2(r,k-w/2)
    side = [(u+w/2-k+k*cos(t*i/n),z+h-r+k*sin(t*i/n)) for i in range(n+1)]
    f.face([(a,y,b) for a,b in [(u-w/2,z),(u+w/2,z)]+side+[(2*u-a,b) for a,b in side[-2::-1]]],m)


def cintre(f, u, y, z, w, h, m, n=7):
    """A pane under a round arch, h to its crown."""
    f.face([(u-w/2,y,z),(u+w/2,y,z)]+[(u+w/2*cos(pi*i/n),y,z+h-w/2+w/2*sin(pi*i/n)) for i in range(n+1)],m)


# --- The lie of the land -----------------------------------------------------------------
ville = bd.City('Lausanne',1536,near=14.,far=80.,top=RIVE,level=-4.6,turn=.33,shrink=.45,cell=(8.6,7.4),storey=.52,pitch=.4,haze=(.03,.28),paint=56.,start=12.)
XS, DS, PAS = np.arange(-36.,36.01,.25), np.arange(-82.,20.01,.25), .25
_ds = np.arange(-90.,110.,.5)                              # the town drops behind the Cité and runs out in a plain by the lake
_zs = np.convolve(np.pad(np.interp(_ds,(14.,20.,26.,32.,40.,48.,56.,64.,72.,80.,95.),(-4.6,-5.3,-6.5,-7.8,-9.5,-10.9,-12.,-12.75,-13.2,-13.42,-13.5)),6,mode='edge'),np.ones(13)/13,'valid')
ville.base = lambda d: float(np.interp(d,_ds,_zs))


def lisse(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def courbe(points, n=8):
    """A smooth curve through points of any dimension."""
    q, out = [points[0],*points,points[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(len(b))))
    return out+[points[-1]]


def ecart(points, x, d):
    """Distance from a line, and the height of the line there if its points have one."""
    best, haut = np.full(np.shape(x),1e9), np.zeros(np.shape(x))
    for p,q in zip(points,points[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/(u*u+v*v+1e-9),0.,1.)
        e = np.hypot(x-p[0]-t*u,d-p[1]-t*v)
        if len(p) > 2:
            haut = np.where(e < best,p[2]+(q[2]-p[2])*t,haut)
        best = np.minimum(best,e)
    return best, haut


RAVIN = courbe([(-17.5,-28.),(-14.6,-9.),(-13.6,6.),(-9.5,17.),(0.,25.),(9.,28.),(18.,29.5),(36.,33.)],4)      # the buried Flon runs round the hill of the Cité
MONTEE = courbe([(34.,-18.,-4.5),(24.,-16.8,-4.4),(15.,-16.2,-4.15),(8.6,-15.3,-3.75),(3.,-14.7,-3.3),(-2.,-14.4,-2.95),(-6.2,-13.1,-2.6),(-8.9,-10.5,-2.2),(-9.9,-7.,-1.7),(-9.7,-3.4,-1.15),
                 (-8.9,-.4,-.6),(-7.5,2.6,-.1),(-6.6,5.6,0.)])
RUELLE = courbe([(-1.1,-14.,-3.),(-1.05,-11.,-2.3),(-.95,-7.6,-1.4),(-.4,-4.8,-.35),(-.2,-3.2,-.03)])
LARGEUR = {id(MONTEE):1.9, id(RUELLE):1.25}


def bord(x):
    """Where the park breaks off towards the town."""
    return -30.+.9*np.cos(.34*x+.6)-.0035*(x-2.)**2


def nature(x, d):
    """The ground before anybody levelled it: the valley, the spur of the Cité that climbs evenly from the north, and the park."""
    base = np.interp(d,_ds,_zs)
    t = np.clip((d+15.)/12.,0,1)
    z = base-2.5*np.exp(-(ecart(RAVIN,x,d)[0]/3.3)**2)+4.6*(.5*t+.5*lisse(t))*lisse((17.5-d)/7.5)*lisse((x+13.)/5.4)*lisse((14.6-x)/4.8)
    z = z+3.7*np.exp(-((x+25.)/6.5)**2-((d-14.)/9.)**2)                       # the quarter of Caroline, level with the bridge
    z = z+4.6*np.exp(-((x-10.)/5.2)**2-((d-38.5)/4.6)**2)+1.2*np.exp(-((x-27.)/5.)**2-((d-23.)/5.)**2)      # Saint-François and Bel-Air at the ends of the Grand-Pont
    parc = .75+.045*(-30.-d)+.16*np.sin(.31*x+.17*d)+.1*np.sin(.23*d-.4*x)-.75*np.exp(-((x-5.6)/4.2)**2-((d+30.)/7.)**2)
    return z+lisse((bord(x)+6.5-d)/6.5)*(parc-z)


PLACES = [(2.85,-10.3,3.15,2.8,-2.05),(-.7,-45.,5.6,4.6,1.42),(-5.8,-38.2,1.5,1.5,1.1),(15.6,-40.6,3.3,2.6,1.05)]       # x, d, half width, half depth and height of levelled ground: castle, country house, tower
relief = nature(*np.meshgrid(XS,DS,indexing='ij'))
_x, _d = np.meshgrid(XS,DS,indexing='ij')
for x,d,w,l,h in PLACES:
    relief += lisse(1-np.maximum(np.maximum(abs(_x-x)-w,abs(_d-d)-l),0.)/.9)*(h-relief)
for voie in (MONTEE,RUELLE):
    e, h = ecart(voie,_x,_d)
    relief += lisse(1-(e-LARGEUR[id(voie)]/2-(.62 if voie is MONTEE else .15))/1.1)*(h-relief)


def sol(x, d):
    if d >= 19.9 or abs(x) >= 35.9:
        return float(nature(np.float64(x),np.float64(d)))
    i, j = (x+36.)/PAS, max(0.,(d+82.)/PAS)
    a, b = int(i), int(j)
    i, j = i-a, j-b
    r = relief
    return float((r[a,b]*(1-i)+r[a+1,b]*i)*(1-j)+(r[a,b+1]*(1-i)+r[a+1,b+1]*i)*j)


ville.ground = lambda x,d: sol(x,d)-.04


# --- Lake and mountains ------------------------------------------------------------------
group('08  •  Alpes de Savoie')
bd.air(day='aecbe6',evening='aba5c6')
LOIN = [(-31,3.3),(-26,3.9),(-22,3.),(-18.5,3.6),(-14.5,2.8),(-11.5,2.15),(-7.6,2.45),(-4.6,1.5),(-1.8,1.7),(1.5,1.05),(4.6,1.25),(8,.8),(11.5,.95),(15,.55),(19,.7),(24,.4),(31,.45)]
OCHE = [(-31,2.7),(-27,3.3),(-24.4,2.2),(-21.2,3.6),(-18.6,2.2),(-16.4,3.75),(-15.4,3.5),(-14.6,4.05),(-12.4,2.),(-10.6,1.75),(-9.3,2.6),(-8.6,3.3),(-8.15,2.55),(-6.9,1.55),(-5.,1.35),(-3.3,.85),
        (-1.5,1.15),(.7,.65),(3.,.85),(6.,.45),(9.4,.6),(13,.3),(17,.36),(22,.18),(31,.2)]
FEET = [(-31,1.7),(-25,1.45),(-20,1.2),(-16,1.45),(-12.4,1.),(-9,.92),(-5.5,.74),(-2,.5),(2,.58),(6,.42),(10,.34),(15,.24),(20,.17),(31,.12)]
bd.mountains('Alpes lointaines',LOIN,d=216.,foot=LARGE-.002,haze=.47,sky=.12,snow=1.35,seed=4,rugged=.9,cover=('6f7f86','7f8a90'))
bd.mountains('Dent d’Oche',OCHE,d=186.,foot=LARGE-.001,haze=.26,sky=.07,snow=1.95,seed=9,rugged=.95,rock=('8f8f9b','62657a'),cover=('3f5a49','5b7350'),treeline=.4,mist=.12)
bd.hills('Rive de Savoie',FEET,d=140.,foot=LARGE+.0005,haze=.15,seed=5,woods=('263f31','3f5a3e'),skirt=0,lights=(84,-24.,14.))


def lac():
    """The lake: silver blue with streaks of wind, the mirrored mountains below the far shore and a path of light under the sun."""
    near, far, level = 70.,103.,-13.75
    eau = bd.Site('Léman',1,near,far,level,LARGE,haze=(.0,.1),sky=.3,paint=near)
    g = bd._Graph(surface('Distance • Léman','2c6b90',.3))
    P = g.node('NewGeometry').outputs['Position']
    d = g.node('VectorMath',P,(S,C,0.),operation='DOT_PRODUCT').outputs['Value']
    x = g.node('VectorMath',P,(C,-S,0.),operation='DOT_PRODUCT').outputs['Value']
    vent = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',x,.11),g.math('MULTIPLY',d,.9)).outputs[0],None,1.,5.,.6).outputs[0]
    rides = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',x,.8),g.math('MULTIPLY',d,5.5)).outputs[0],None,1.,3.,.55).outputs[0]
    clair = g.math('ADD',g.node('MapRange',vent,.35,.68,.04,.42).outputs[0],g.node('MapRange',rides,.35,.7,-.05,.1).outputs[0])
    fonds, ciels = [], g.node('RGB')
    for tone in ('2a6c95','36525f'):                       # open water, and the dark wooded slopes in it
        n = g.node('RGB')
        for frame,phase in moments:
            jour = dict(night=(.05,.075,.15),dusk=(.36,.38,.5),dawn=(.78,.72,.78),day=(1.12,1.16,1.12),evening=(1.02,.92,.98))[phase]
            key(n.outputs[0],'default_value',(*(v*w for v,w in zip(color(tone),jour)),1.),frame)
        fonds.append(n.outputs[0])
    for frame,phase in moments:
        key(ciels.outputs[0],'default_value',tuple(bd.mix(bd._low_sky(phase),color('9fc3dd'),.35 if phase != 'night' else 0.))[:3]+(1.,),frame)
    a = g.node('Attribute')
    a.attribute_name = 'Reflet'
    miroir = g.math('MULTIPLY',a.outputs['Fac'],g.node('MapRange',rides,.3,.62,.35,1.).outputs[0])
    tone = g.blend(clair,g.blend(miroir,fonds[0],fonds[1]),ciels.outputs[0])
    ray = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),focus/lens.c),g.math('SUBTRACT',d,lens.d))
    ecart_ = g.math('DIVIDE',g.math('SUBTRACT',ray,g.daily({p: bd.sunrise if p == 'dawn' else bd.sunset for p in bd.lighting})),1.9)
    bande = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',ecart_,ecart_),-1.))
    eclat = g.node('MapRange',g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',x,1.5),g.math('MULTIPLY',d,4.6)).outputs[0],None,1.,2.,.5).outputs[0],.5,.64,0.,1.).outputs[0]
    or_ = g.node('Emission',color('ffcf96'))
    g.set(or_.inputs[1],g.math('MULTIPLY',g.math('MULTIPLY',bande,eclat),g.daily(dict(evening=3.1,dusk=.3,dawn=1.9,day=.2,night=.06))))
    out = g.node('AddShader',g.node('Emission',tone,1.).outputs[0],or_.outputs[0]).outputs[0]
    mat = next(m for m in bpy.data.materials if m.name == 'Distance • Léman')
    g.nt.links.new(out,g.nt.nodes['Material Output'].inputs['Surface'])
    bd._fade(mat,(near,.0,far,.1),.3)
    us, rows = np.linspace(-30.,30.,161), [near+(far-near)*(j/46)**1.1 for j in range(47)]
    cime = np.maximum(np.maximum(np.interp(us,*zip(*OCHE)),.8*np.interp(us,*zip(*LOIN))),np.interp(us,*zip(*FEET)))
    vs, reflet = [], []
    for v in rows:
        z = eau.base(v)
        for u,h in zip(us,cime):
            x_ = lens.x+u/lens.scale(v,z)
            vs.append(xyz(x_,v,z))
            bas = (lens.see(x_,v,z)[1]-LARGE)*lens.rise
            reflet.append(.85*float(lisse((.6*h+.25-bas)/(.35*h+.3))))
    n = len(us)
    ob = mesh('Valley • Léman',vs,[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(rows)-1) for i in range(n-1)],mat,True)
    ob.data.attributes.new('Reflet','FLOAT','POINT').data.foreach_set('value',reflet)
    ob.visible_shadow = False
    return eau


leman = lac()


# --- The lower town ----------------------------------------------------------------------
group('09  •  Ville basse')


def rivage(x):
    """Depth of the shore."""
    return 78.4+1.2*sin(.11*x+1.)


def dehors(x, d):
    return 12.5 < d < rivage(x)-6.4


ville.reserve(-13.4,12.4,16.,3.,0.)
ville.reserve(17.9,29.3,17.,2.6,atan2(-10.2,12.6))
ville.put(bd.church(4.6,1,wall='Molasse claire',trim='Molasse',roof='Tuile 1',cap='Tuile brune',head='spire',nave=.95,clock=True),10.9,37.4,pi-.5,name='Saint-François',haze=.07,flood=.3)
ville.put(bd.skyscraper(4.4,1.7,1.5,style='stone',tone='d9cdb4',pitch=.26,storey=.32),23.6,21.6,.4,name='Tour Bel-Air',haze=.07)
ville.avenue([(13.6,42.),(15.4,56.),(17.6,71.)],1.3,lamps=False)
rive = Random(1823)                                       # the year of the first steamer on the lake
for i in range(150):                                      # the lakeside park
    x = -45.+90.*rive.random()
    libre = 13. < x < 23. or 1.6 < x < 8.4
    ville.tree(x,rivage(x)-rive.uniform(4.2 if libre else 1.7,6.2),rive.uniform(.24,.4 if libre else .52))
ville.fill(lambda x,d: ville.rng.choices(('old','quarter'),(4,1))[0] if d < 34. else ville.rng.choices(('quarter','villas','park','estate'),(5,4.4,1.8,.4))[0],
           walls=('f0dfba','e6cb9d','f5ecd8','d9b795','d2c9b6','cdbd97','e3bfa2'),roofs=('8f5f48','7c5342','9d6b52','69493d','876150','a5785f'),
           rise=.36,old=('gable','gable','hip'),roof=('hip','gable','mansard'),lit=.3,lamps=0,where=dehors,fit=True,slabs=(5,6),leafy=1.6,trees=('4c6a34','5f8240','3c5a32','7a964a'))
ville.stats()


# --- The shore ---------------------------------------------------------------------------
surface('Coque','f6f2ea',.5)
surface('Jaune vapeur','eeb52c',.5)
surface('Écume','e9f1f2',.7)
surface('Rouge suisse','cf3226',.7)


def au_loin(p, name, haze):
    """Draw into the painted distance."""
    bd.veil(p,haze)
    ob = p.draw('Valley • '+name,0,0,0)
    ob.visible_shadow = False
    return ob


def digue(p, points, w, z, h, m):
    """A stone mole or a landing stage through points, with mitred corners."""
    rive_ = []
    for i,(x,d) in enumerate(points):
        (a,b), (c,e) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        n = hypot(c-a,e-b)
        rive_.append(((x-(e-b)/n*w/2,d+(c-a)/n*w/2),(x+(e-b)/n*w/2,d-(c-a)/n*w/2)))
    for (a,b),(c,e) in zip(rive_,rive_[1:]):
        p.face([(*b,z+h),(*e,z+h),(*c,z+h),(*a,z+h)],m)
        p.face([(*b,z-.3),(*e,z-.3),(*e,z+h),(*b,z+h)],'Molasse sombre')
        p.face([(*c,z-.3),(*a,z-.3),(*a,z+h),(*c,z+h)],'Molasse sombre')
    for (a,b),t in ((rive_[0],-1),(rive_[-1],1)):
        k = [(*b,z-.3),(*a,z-.3),(*a,z+h),(*b,z+h)]
        p.face(k[::t],'Molasse sombre')


def barque(p, x, d, l, turn):
    """A yacht at her mooring, sails stowed."""
    q = Repere(p,x,d,leman.ground(x,d),turn)
    for z0,z1,k0,k1 in ((-.05,.1,.8,1.),):
        a, b = ([(u*l*k,v*l*k,z*l) for u,v in ((-.5,-.13),(.2,-.16),(.52,0.),(.2,.16),(-.5,.13))] for k,z in ((k0,z0),(k1,z1)))
        for i in range(5):
            q.face([a[i],a[(i+1)%5],b[(i+1)%5],b[i]],'Coque')
        q.face(b,'Bois clair')
    q.block(-.02*l,0,.14*l,.4*l,.17*l,.09*l,'Coque')
    q.tube((.08*l,0,.1*l),(.08*l,0,1.32*l),.024,'Coque',.017,4)
    q.tube((.08*l,0,.27*l),(-.42*l,0,.27*l),.026,rive.choice(('3f6a8f','Coque','b8433a','3f6a8f')),n=4)


p = city_parts()                                          # lawns, a gravel walk and the quay
xs_ = [-46.+i for i in range(93)]
for x,x1 in zip(xs_,xs_[1:]):
    for a,b,m in ((-7.4,-4.6,'Pelouse'),(-4.6,-1.7,'Pelouse'),(-1.7,-.75,'Gravier'),(-.75,0.,'Dalles')):
        p.face([(u,rivage(u)+t,ville.ground(u,rivage(u)+t)+.03) for u,t in ((x,a),(x1,a),(x1,b),(x,b))],m)
au_loin(p,'Quai d’Ouchy',.2)

p = city_parts()                                          # the harbour
z = leman.base(81.)
digue(p,[(13.6,78.4),(13.4,81.4),(14.9,83.6),(16.8,84.1)],.62,z,.3,'Dalles')
digue(p,[(22.4,78.2),(22.8,81.8),(21.4,83.9),(19.4,84.4)],.62,z,.3,'Dalles')
for x,d in ((16.6,84.05),(19.6,84.35)):
    lathe(p,x,d,[(z+.3,.12),(z+.9,.08),(z+.92,.14),(z+1.1,.14),(z+1.25,.02)],'Coque',7)
for x in (15.2,17.1,19.,20.9):
    digue(p,[(x,78.9),(x,82.8)],.16,z,.12,'Bois clair')
    for i in range(7):
        for s in (-1,1):
            if rive.random() < .88:
                barque(p,x+s*.52,79.4+.52*i,rive.uniform(.72,.98),pi*(s < 0))
for i in range(17):                                       # the anchorage between the towers of the cathedral
    x = 1.7+6.6*rive.random()
    barque(p,x,rivage(x)+rive.uniform(1.2,6.),rive.uniform(.7,.95),rive.uniform(2.4,3.4))
digue(p,[(5.2,78.6),(5.,82.)],.4,z,.14,'Bois clair')
au_loin(p,'Port d’Ouchy',.16)
ville.count += 1
bd.put(bd.castle(2.9,2.7,wall='Molasse claire',roof='Tuile brune',towers=4),'Château d’Ouchy',13.3,75.,ville.ground(13.3,75.)-.1,.2,haze=.17,flood=.3,paint=True)


def vapeur(q):
    """A white paddle steamer of the Belle Époque in metres, her bow towards +u."""
    last = None
    for u,b,h in ((-38.,1.1,3.4),(-35.5,2.6,3.),(-28.,3.7,2.7),(-10.,4.2,2.5),(10.,4.2,2.5),(24.,3.2,2.8),(32.,1.7,3.2),(38.,.12,3.9)):
        ring = [[(u,s*b*w,z) for w,z in ((.8,-1.6),(.96,.4),(1.,.5),(1.03,h))] for s in (-1,1)]
        if last:
            for i in (0,1):
                for j,m in enumerate(('Rouge suisse','Rouge suisse','Coque')):
                    k = [last[i][j],ring[i][j],ring[i][j+1],last[i][j+1]]
                    q.face(k[::-1] if i else k,m)
            q.face([last[0][-1],ring[0][-1],ring[1][-1],last[1][-1]],'Bois clair')
        else:
            q.face(ring[0]+ring[1][::-1],'Coque')
        last = ring
    q.block(-3.,0.,3.8,54.,8.6,2.6,'Coque')
    q.block(-3.,0.,4.1,51.,8.75,1.1,'smoke')
    q.block(-3.,0.,5.25,62.,10.4,.4,'Coque')
    q.block(-18.,0.,6.7,20.,6.4,2.5,'Bois')
    q.block(-18.,0.,7.,18.,6.55,1.1,'honey')
    q.block(-19.,0.,8.35,28.,9.8,.4,'Toile')
    q.block(17.,0.,8.2,18.,8.8,.4,'Toile')
    for u in (-32.,-26.,-11.,-6.,9.,17.,25.):
        for s in (-1,1):
            q.tube((u,s*4.5,5.3),(u,s*4.5,8.3),.22,'Coque',n=3)
    for s in (-1,1):                                       # paddle boxes with a gilt fan
        arc = [(1.+5.3*cos(pi*i/10),1.+5.3*sin(pi*i/10)) for i in range(11)]
        for (a,b),(c,e) in zip(arc,arc[1:]):
            q.face([(a,s*4.2,b),(c,s*4.2,e),(c,s*7.8,e),(a,s*7.8,b)][::s],'Coque')
        q.face([(a,s*7.8,b) for a,b in arc][::s],'Coque')
        for i in range(1,10):
            q.tube((1.+1.6*cos(pi*i/10),s*7.9,1.+1.6*sin(pi*i/10)),(1.+4.4*cos(pi*i/10),s*7.9,1.+4.4*sin(pi*i/10)),.26,'Or',n=3)
    q.block(6.,0.,6.9,3.8,6.,2.8,'Bois')
    q.block(6.,0.,8.6,5.,7.,.4,'Coque')
    q.tube((-2.,0.,5.),(-3.,0.,14.6),1.5,'Jaune vapeur',1.45,10)
    q.tube((-3.,0.,14.6),(-3.25,0.,17.),1.52,'Fer',1.52,10)
    for u in (-25.,24.):
        q.tube((u,0.,5.),(u-.8,0.,20.),.32,'Bois clair',.24,4)
    q.tube((-37.,0.,3.),(-39.5,0.,9.4),.24,'Bois clair',n=4)
    q.block(-42.6,0.,7.2,5.6,.2,4.6,'Rouge suisse')
    q.block(-42.6,0.,7.2,2.8,.3,.8,'Coque')
    q.block(-42.6,0.,7.2,.8,.3,2.8,'Coque')


p = city_parts()
x, d = leman.spot(-4.3,.4445)
CAP = .16
vapeur(Repere(p,x,d,leman.ground(x,d)+.02,CAP,.05))
q = Repere(p,x,d,0.,CAP)
for i in range(150):                                      # her wake
    t = rive.random()
    u, l = -1.6-9.*t**1.3, rive.uniform(.3,.9)*(1.-.4*t)
    v = rive.choice((-1,1))*(.3+1.15*t+rive.gauss(0.,.09)) if rive.random() < .72 else rive.gauss(0.,.2+.2*t)
    a, b, _ = q.point(u,v)
    e = rive.uniform(.03,.075)*(1.-.45*t)
    z = max(leman.ground(*q.point(u+k,v+j)[:2]) for k in (0,l) for j in (-e,e))+.02
    q.face([(u,v-e,z),(u+l,v-e*.6,z),(u+l,v+e*.6,z),(u,v+e,z)],'Écume')
au_loin(p,'Vapeur Belle Époque',.08)
for u,top,l in ((-8.9,.4285,.86),(-7.4,.4375,1.),(-6.3,.4195,.66),(-2.6,.4245,.74),(-1.75,.4365,1.),(1.75,.4265,.78),(2.6,.4395,1.05),(4.3,.4315,.9),(5.35,.4215,.68),(9.3,.4275,.8),(10.9,.4385,1.),(12.6,.4235,.7),
                (15.4,.4345,.95),(18.2,.4255,.76),(20.8,.4405,1.05),(-12.6,.4345,.95)):
    x, d = leman.spot(u,top)
    leman.put(bd.ship(l,'sail'),x,d,rive.uniform(-.5,.5)+pi*(rive.random() < .4))


# --- Lavaux ------------------------------------------------------------------------------
lavaux = bd.hills('Lavaux',[(-31,5.2),(-27,4.7),(-24,4.15),(-21.4,3.9),(-18.8,3.35),(-16.4,3.05),(-14.2,2.5),(-12.4,2.05),(-10.9,1.6),(-9.5,1.05),(-8.1,.1),(-6.2,-1.4),(31,-2.2)],
                  d=97.,foot=.456,spread=7.6,haze=.17,sky=.06,seed=9,canopy=0.,woods=('6f9242','8ba252'),mist=.04,rugged=.3,skirt=0)
vigneron = Random(1141)


def pli(r, u, t, k=0.):
    """A point on the front of a range, moved a little towards the eye. t runs from the crest to the foot."""
    i, j = (u-r.us[0])/(r.us[1]-r.us[0]), min(max(t,0.),1.)*r.rows
    i0, j0 = min(max(int(i),0),len(r.us)-2), min(int(j),r.rows-1)
    e, f = i-i0, j-j0
    q = (r.points[i0,j0]*(1-e)+r.points[i0+1,j0]*e)*(1-f)+(r.points[i0,j0+1]*(1-e)+r.points[i0+1,j0+1]*e)*f
    return tuple(float(a+(b-a)*k) for a,b in zip(q,(lens.x,lens.d,lens.z)))


def emerge(r, u, t):
    x, d, z = pli(r,u,t)
    return lens.see(x,d,z)[1] < lens.see(x,d,leman.base(d))[1]-.0015


def vigne(b, r, u0, u1, t0, t1, tone, terre, biais):
    """One terrace of vines above its dry-stone wall."""
    m = max(3,round((u1-u0)/.13))

    def at(e, f, k):
        t = t0+(t1-t0)*f
        return pli(r,u0+(u1-u0)*e+biais*(t-t0),t,k)
    b.face([at(0,1,.0012),at(1,1,.0012),at(1,0,.0012),at(0,0,.0012)],terre)
    for j in range(m):
        e0, e1 = (j+.14)/m, (j+.8)/m
        b.face([at(e0,1,.0024),at(e1,1,.0024),at(e1,0,.0024),at(e0,0,.0024)],tone)
    for j in range(3):
        x, d, z = at(j/3,1.,.003)
        x1, d1, z1 = at((j+1)/3,1.,.003)
        b.face([(x,d,z-.04),(x1,d1,z1-.04),(x1,d1,z1+.1),(x,d,z+.1)],'Mur de terrasse')


def hameau(b, r, u, t, n, large=.7):
    """A wine village, close together under brown roofs."""
    k = 1/lens.scale(r.points[0,0,1])
    for _ in range(n):
        u_, t_ = u+vigneron.gauss(0,large), min(.99,t+vigneron.gauss(0,.05))
        if not emerge(r,u_,t_):
            continue
        x, d, z = pli(r,u_,t_,.004)
        w, l, h = vigneron.uniform(.15,.26)*k, .15*k, vigneron.uniform(.11,.18)*k
        q = Repere(b,x,d,z-.05*k,vigneron.uniform(-.4,.4))
        q.block(0,0,h/2,w,l,h,vigneron.choice(('Crépi crème','Crépi blanc','Crépi sable','Crépi ivoire','Crépi rose')))
        for s_ in (-1,1):
            q.face([(-s_*w*.55,-s_*l*.58,h),(s_*w*.55,-s_*l*.58,h),(s_*w*.55,0,h+.07*k),(-s_*w*.55,0,h+.07*k)],vigneron.choice(tuiles))
        if vigneron.random() < .5:
            plat(q,0,-l/2-.02,.3*h,.3*w,.4*h,'honey')


p = city_parts()
VILLAGES = (-20.4,.72,38,.95),(-15.2,.4,30,.8),(-11.4,.62,22,.55),(-26.,.4,24,.8)
for i in range(9):
    t0 = .05+.1*i
    u = -30.4+vigneron.uniform(0.,.8)
    while u < -8.:
        w = vigneron.uniform(.8,1.9)
        if emerge(lavaux,u,t0+.09) and emerge(lavaux,u+w,t0+.09):
            vigne(p,lavaux,u,u+w,t0,t0+.085,vigneron.choice(('6f9440','7fa24a','5f8a3a','8fae55','76994a')),vigneron.choice(('c3ad80','b5a078')),vigneron.uniform(-.6,.6))
        u += w+.05
for h in VILLAGES:
    hameau(p,lavaux,*h)
au_loin(p,'Vignes de Lavaux',.12)
for (u,t,*_),h in zip(VILLAGES,(1.05,.9,.8,.9)):
    x, d, z = pli(lavaux,u,t,.006)
    k = 1/lens.scale(d)
    bd.put(bd.church(h*k,1,wall='Crépi crème',roof='Tuile 1',cap='Tuile brune',head='needle',nave=.8,clock=False,storeys=2),'Clochers de Lavaux',x,d,z-.05*k,.6,haze=.13,flood=.25,paint=True)


# --- The hill of the Cité ----------------------------------------------------------------
group('10  •  Colline de la Cité')


def nappe(name, xs, ds, m, z=sol):
    """A smooth mesh of the land. m(x, d) names the material of a cell."""
    n, noms, fs, ids = len(ds), [], [], []
    for i in range(len(xs)-1):
        for j in range(n-1):
            k = m((xs[i]+xs[i+1])/2,(ds[j]+ds[j+1])/2)
            if k not in noms:
                noms.append(k)
            fs.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
            ids.append(noms.index(k))
    return mesh(name,[xyz(x,d,z(x,d)) for x in xs for d in ds],fs,[material(k) for k in noms],True,ids)


def grille(a, b, pas):
    n = max(1,round((b-a)/pas))
    return [a+(b-a)*i/n for i in range(n+1)]


def terrain(x, d):
    if d > -4.6 and -8.6 < x < 10.6:
        return 'Pavés'
    if x > 14.5 and -6. < d < 9.:
        return 'Dalles'
    return 'Pelouse' if -14.5 < x < 14.5 else 'Cour'


def ruban(p, points, large, m, dz=.03, cote=0., bords=None):
    """A road along a line, cote metres to its left. bords adds kerbs of that material."""
    rive = []
    for i,(x,d,*_) in enumerate(points):
        (a,b,*_), (c,e,*_) = points[max(0,i-1)], points[min(len(points)-1,i+1)]
        n = hypot(c-a,e-b) or 1.
        u, v = -(e-b)/n, (c-a)/n
        rive.append([(x+u*(cote+t*large/2),d+v*(cote+t*large/2)) for t in (1,-1)])
    for (a,b),(c,e) in zip(rive,rive[1:]):
        p.face([(*a,sol(*a)+dz),(*b,sol(*b)+dz),(*e,sol(*e)+dz),(*c,sol(*c)+dz)],m)
        for (u,v),t in ((((b,e),1),((a,c),-1)) if bords else ()):
            w = .05*t
            n = hypot(v[0]-u[0],v[1]-u[1]) or 1.
            o, q = (v[1]-u[1])/n*w, -(v[0]-u[0])/n*w
            k = [(u[0],u[1],sol(*u)+dz-.05),(v[0],v[1],sol(*v)+dz-.05),(v[0],v[1],sol(*v)+dz+.05),(u[0],u[1],sol(*u)+dz+.05)]
            p.face(k[::-t],bords)
            k = [(u[0],u[1],sol(*u)+dz+.05),(v[0],v[1],sol(*v)+dz+.05),(v[0]+o,v[1]+q,sol(*v)+dz+.05),(u[0]+o,u[1]+q,sol(*u)+dz+.05)]
            p.face(k[::-t],bords)


nappe('Road bed',grille(-32.,32.,.6),grille(-25.,14.,.55),terrain)
p = city_parts()
ruban(p,MONTEE,1.9,'Enrobé',bords='Molasse claire')
ruban(p,MONTEE,.5,'Dalles',.07,1.25)
ruban(p,RUELLE,1.2,'Pavés',.035)
p.draw('Rues de la Cité',0,0,0)


# --- The cathedral -----------------------------------------------------------------------
group('11  •  Cathédrale Notre-Dame')


def baie(f, u, y, z, w, h, n=1):
    """A pointed window with its surround, n lancets wide."""
    ogive(f,u,y-.06,z-.35,w+.75,h+.8,'Molasse claire')
    ogive(f,u,y-.12,z,w,h,'Vitrail')
    for i in range(1,n):
        plat(f,u+(i/n-.5)*w,y-.18,z,.2,.74*h,'Molasse')
    if n > 1:
        plat(f,u,y-.19,z+.7*h,w,.22,'Molasse')


def pinacle(q, u, v, z, w, h, m='Molasse', cap='Molasse claire', turn=pi/4, n=4):
    lathe(q,u,v,[(z,.7*w),(z+.42*h,.7*w)],m,n,turn)
    lathe(q,u,v,[(z+.42*h,.92*w),(z+.46*h,.92*w),(z+h,.03*w)],cap,n,turn)


def voile(f, haut, bas, e, m):
    """A thin upright slab in the plane u = 0 between two lines of (v, z), each running away from us."""
    for (a,b),(c,d_) in zip(zip(haut,bas),zip(haut[1:],bas[1:])):
        f.face([(-e/2,*a),(-e/2,*b),(-e/2,*d_),(-e/2,*c)],m)
        f.face([(e/2,*b),(e/2,*a),(e/2,*c),(e/2,*d_)],m)
        f.face([(-e/2,*a),(-e/2,*c),(e/2,*c),(e/2,*a)],m)
        f.face([(-e/2,*b),(e/2,*b),(e/2,*d_),(-e/2,*d_)],m)


def arc_boutant(f, y0, y1, z0, z1, e=.9, n=5):
    """A flying buttress from the pier at y0 up to the wall at y1."""
    ts = [i/n for i in range(n+1)]
    voile(f,[(y0+(y1-y0)*t,z0+(z1-z0)*t) for t in ts],
          [(y0+(y1-y0)*t,z0-4.+(z1-1.4-z0+4.)*sqrt(max(0.,1-(1-t)**2))) for t in ts],e,'Molasse')


def tourelle(q, u, v, r, z0, z1, pointe, toit='Molasse claire', n=8):
    """An eight-sided stair turret with a pointed cap."""
    lathe(q,u,v,[(z0,r),(z1,r)],'Molasse',n,pi/8)
    lathe(q,u,v,[(z1-.1,r+.35),(z1+.5,r+.35)],'Molasse claire',n,pi/8)
    lathe(q,u,v,[(z1+.5,r+.3),(pointe,.06)],toit,n,pi/8)


def toit_deux(q, u0, u1, b, z0, z1, m='Tuile brune'):
    """Two slopes with the ridge along u."""
    for s in (-1,1):
        q.face([(u0,-b,z0),(u1,-b,z0),(u1,0,z1),(u0,0,z1)] if s < 0 else [(u1,b,z0),(u0,b,z0),(u0,0,z1),(u1,0,z1)],m)
    q.tube((u0,0,z1),(u1,0,z1),.3,m,n=5)


def appentis(q, u0, u1, v0, v1, z0, z1, m='Tuile brune'):
    """A lean-to roof over an aisle, low at v0 and high at v1."""
    k = [(u0,v0,z0),(u1,v0,z0),(u1,v1,z1),(u0,v1,z1)]
    q.face(k if v0 < v1 else [(u1,v0,z0),(u0,v0,z0),(u0,v1,z1),(u1,v1,z1)],m)


def cathedrale(q):
    """In metres: u west from the crossing, v south from the axis. The choir on the left, the bell tower at the right end."""
    HAUT, FAITE, BAS, B, A = 20.5,30.5,9.6,6.,11.6          # eaves, ridge, aisles, half widths of the vessel and with aisles
    E, W0, W1 = -31.,45.,57.                               # centre of the apse, west block

    def chevet(r, u1, z0, z1, m, n=8, cu=E):
        pts = [(cu+r*cos(pi/2+pi*i/n),r*sin(pi/2+pi*i/n)) for i in range(n+1)]+[(u1,-r),(u1,r)]
        rings(q,[[(u,v,z) for u,v in pts] for z in (z0,z1)],m)
    # Ambulatory and choir.
    chevet(A+.5,-6.,-3.,1.2,'Molasse claire')
    chevet(A,-6.,1.2,BAS,'Molasse')
    chevet(A+.4,-6.,BAS-.1,BAS+.5,'Molasse claire')
    chevet(B,-6.,BAS,HAUT,'Molasse')
    chevet(B+.45,-6.,HAUT-.1,HAUT+.55,'Molasse claire')
    n = 8
    for i in range(n):
        a, b = pi/2+pi*i/n, pi/2+pi*(i+1)/n
        q.face([(E+(A+.6)*cos(a),(A+.6)*sin(a),BAS+.4),(E+(A+.6)*cos(b),(A+.6)*sin(b),BAS+.4),(E+B*cos(b),B*sin(b),BAS+4.6),(E+B*cos(a),B*sin(a),BAS+4.6)],'Tuile brune')
        q.face([(E+(B+.7)*cos(a),(B+.7)*sin(a),HAUT+.5),(E+(B+.7)*cos(b),(B+.7)*sin(b),HAUT+.5),(E,0,FAITE)],'Tuile brune')
        f = Repere(q,E,0,0,(a+b)/2+pi/2)
        baie(f,0,-A*cos(pi/n/2),2.6,1.9,5.4,2)
        baie(f,0,-B*cos(pi/n/2),BAS+5.2,1.5,5.2,1)
    for i in range(n+1):                                   # piers and flying buttresses of the apse
        f = Repere(q,E,0,0,pi/2+pi*i/n+pi/2)
        f.block(0,-A-.7,5.6,1.3,2.6,17.,'Molasse')
        frieze(f,0,-A-.7,[(14.,1.6,2.9),(14.4,1.6,2.9),(16.4,.1,2.6)],'Molasse claire')
        arc_boutant(f,-A+.4,-B+.1,13.4,17.6)
    chevet(3.4,-41.,-3.,7.4,'Molasse',6,-42.6)              # the small chapel at the east end
    chevet(3.75,-41.,7.3,7.8,'Molasse claire',6,-42.6)
    for i in range(6):
        a, b = pi/2+pi*i/6, pi/2+pi*(i+1)/6
        q.face([(-42.6+3.9*cos(a),3.9*sin(a),7.7),(-42.6+3.9*cos(b),3.9*sin(b),7.7),(-41.8,0,11.4)],'Tuile brune')
    toit_deux(q,E,W0+.5,B+.7,HAUT+.5,FAITE)
    # Nave and aisles.
    q.block((W0+6)/2,0,3.3,W0-6,2*A,12.6,'Molasse')
    q.block((W0+6)/2,0,BAS+.2,W0-6+.1,2*A+.8,.6,'Molasse claire')
    q.block((W0+6)/2,0,13.,W0-6,2*B,HAUT*2-26.,'Molasse')
    q.block((W0+6)/2,0,HAUT+.2,W0-6,2*B+.9,.6,'Molasse claire')
    for s in (-1,1):
        appentis(q,E,-6.,s*(A+.6),s*B,BAS+.45,BAS+4.6)
        appentis(q,6.,W0,s*(A+.6),s*B,BAS+.45,BAS+4.6)
        f = Repere(q,0,0,0,0. if s < 0 else pi)
        for i in range(6):
            u = -s*(9.9+6.35*i) if s > 0 else 9.9+6.35*i
            baie(f,u,-A,2.6,2.2,5.6,2)
            baie(f,u,-B,BAS+5.2,2.3,5.2,2)
        for i in range(7):
            u = 6.75+6.35*i
            g = Repere(f,u if s < 0 else -u,0,0)
            g.block(0,-A-.8,5.3,1.4,2.4,16.4,'Molasse')
            frieze(g,0,-A-.8,[(13.5,1.7,2.7),(13.9,1.7,2.7),(16.2,.1,2.4)],'Molasse claire')
            arc_boutant(g,-A+.4,-B+.1,13.2,17.8)
        for i in range(3):                                 # straight bays of the choir
            u = -28.2+5.1*i
            baie(f,u if s < 0 else -u,-A,2.6,2.,5.4,2)
            baie(f,u if s < 0 else -u,-B,BAS+5.2,1.8,5.2,2)
        # Square towers beside the choir that were never finished.
        u, v, L = -12.6,s*14.4,8.6
        q.block(u,v,11.,L,L,28.,'Molasse')
        for z in (12.6,24.6):
            q.block(u,v,z,L+.8,L+.8,.7,'Molasse claire')
        for k in range(4):
            g = Repere(q,u,v,0,k*pi/2)
            for t in (-1.9,1.9):
                baie(g,t,-L/2,15.2,1.5,7.4)
                baie(g,t,-L/2,4.2,1.5,6.2)
            q.block(u+(1 if k in (1,2) else -1)*L/2,v+(1 if k > 1 else -1)*L/2,11.6,1.7,1.7,29.2,'Molasse')
        lathe(q,u,v,[(25.,.76*L),(33.5,.04)],'Tuile brune',4,pi/4)
        # Transept.
        q.block(0,s*13.2,9.,13.,15.6,24.,'Molasse')
        g = Repere(q,0,0,0,0. if s < 0 else pi)
        polygon(g,[(-6.5,HAUT),(6.5,HAUT),(0,FAITE+.9)],-21.1,.8,'Molasse')
        for t in (-1,1):                                   # coping of the gable
            k = [(t*6.9,HAUT-.2),(t*6.9,HAUT+.7),(0,FAITE+1.9),(0,FAITE+.9)]
            polygon(g,k[::t],-21.4,1.4,'Molasse claire')
        for t,h in ((-3.3,8.8),(0.,10.6),(3.3,8.8)):
            baie(g,t,-21.,5.6,2.2,h,2)
        for t in (-3.6,-1.2,1.2,3.6):
            baie(g,t,-21.,17.6,1.1,2.9)
        ogive(g,0,-21.16,22.4,2.9,5.2,'Molasse claire')
        ogive(g,0,-21.22,22.8,2.,4.2,'Vitrail')
        ogive(g,0,-21.06,-.2,3.6,4.9,'Molasse claire')
        ogive(g,0,-21.12,-.2,2.5,4.1,'Bois sombre')
        for t in (-1,1):
            tourelle(g,t*6.9,-20.6,1.5,-3.,24.6,30.4)
        k = Repere(q,0,0,0,pi/2 if s < 0 else -pi/2)
        toit_deux(k,6.,20.9,7.1,HAUT+.2,FAITE)
    # The lantern over the crossing, two storeys of arches and the slender spire.
    L = 13.6
    q.block(0,0,34.,L,L,30.,'Molasse')
    for z,o in ((31.2,.9),(39.4,.9),(49.,1.6)):
        q.block(0,0,z,L+o,L+o,.8,'Molasse claire')
    for k in range(4):
        g = Repere(q,0,0,0,k*pi/2)
        for i in range(5):
            ogive(g,(i-2)*2.2,-L/2-.06,32.4,1.75,5.9,'Molasse claire')
            ogive(g,(i-2)*2.2,-L/2-.12,32.8,1.2,5.,'Ombre' if i%2 else 'Vitrail')
        for i in range(3):
            ogive(g,(i-1)*3.7,-L/2-.06,40.2,3.1,8.2,'Molasse claire')
            ogive(g,(i-1)*3.7,-L/2-.12,40.6,2.2,7.2,'Ombre')
            plat(g,(i-1)*3.7,-L/2-.18,40.6,.3,5.4,'Molasse claire')
        polygon(g,[(-4.4,49.3),(4.4,49.3),(0,57.6)],-L/2-.5,1.6,'Molasse')
        for t in (-1,1):
            polygon(g,[(t*4.9,49.2),(t*4.9,50.),(0,58.9),(0,57.6)][::t],-L/2-.75,2.1,'Molasse claire')
        ogive(g,0,-L/2-.58,50.2,2.,4.4,'Ombre')
        a, b = (1 if k in (1,2) else -1)*(L/2+.1), (1 if k > 1 else -1)*(L/2+.1)
        lathe(q,a,b,[(28.,1.75),(51.4,1.75)],'Molasse',8,pi/8)
        for z in (39.4,49.):
            lathe(q,a,b,[(z-.4,2.05),(z+.4,2.05)],'Molasse claire',8,pi/8)
        for i in range(8):
            g = Repere(q,a,b,0,i*pi/4)
            ogive(g,0,-1.66,41.4,.6,6.4,'Ombre',3)
        lathe(q,a,b,[(51.2,2.15),(51.9,2.15),(61.,.05)],'Molasse claire',8,pi/8)
    lathe(q,0,0,[(49.4,6.9),(52.,6.3),(79.,.16)],'Tuile brune',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        q.tube((6.35*cos(a),6.35*sin(a),52.),(.2*cos(a),.2*sin(a),79.),.2,'Molasse sombre',.1,4)
    lathe(q,0,0,[(78.2,.5),(79.2,.7),(80.,.2)],'Cuivre',8)
    q.tube((0,0,79.),(0,0,83.4),.16,'Or',.1,5)
    q.block(0,0,81.6,1.5,.2,.22,'Or')
    # The west block: the northern tower stayed a stump, the southern one carries the bells.
    q.block((W0+W1)/2,0,11.,W1-W0,9.,28.,'Molasse')
    toit_deux(q,W0,W1,5.,25.,31.)
    u, v, L = 51.,-10.6,12.2
    q.block(u,v,11.,L,L,28.,'Molasse')
    for z in (12.4,25.):
        q.block(u,v,z,L+.9,L+.9,.8,'Molasse claire')
    for k in range(4):
        g = Repere(q,u,v,0,k*pi/2)
        for t in (-2.6,2.6):
            baie(g,t,-L/2,14.6,2.,7.8,2)
        baie(g,0,-L/2,3.4,2.6,6.4,2)
        q.block(u+(1 if k in (1,2) else -1)*L/2,v+(1 if k > 1 else -1)*L/2,11.8,2.4,2.4,30.,'Molasse')
        pinacle(q,u+(1 if k in (1,2) else -1)*L/2,v+(1 if k > 1 else -1)*L/2,26.6,1.7,4.6)
    lathe(q,u,v,[(25.4,.74*L),(33.6,.1)],'Tuile brune',4,pi/4)
    u, v, L = 51.,10.4,12.6
    q.block(u,v,16.9,L,L,39.8,'Molasse')
    for z in (25.,36.6,51.4):
        q.block(u,v,z,L+1.,L+1.,.8,'Molasse claire')
    lathe(q,u,v,[(36.,4.9),(51.,4.9)],'Ombre',4,pi/4)
    for k in range(4):
        g = Repere(q,u,v,0,k*pi/2)
        for t in (-2.7,2.7):
            baie(g,t,-L/2,27.2,2.1,8.,2)
        for t in (-5.4,0.,5.4):                            # piers of the open storey
            g.block(t,-L/2+.8,43.8,1.5,1.5,14.2,'Molasse')
        for t in (-2.7,2.7):
            archivolt(g,t,-L/2+.2,46.6,1.65,2.8,.75,1.2,'Molasse claire',8)
        g.block(0,-L/2+.86,50.4,L-3.2,1.5,1.6,'Molasse')
        a, b = (1 if k in (1,2) else -1)*L/2, (1 if k > 1 else -1)*L/2
        lathe(q,u+a,v+b,[(-3.,2.1),(26.,2.),(53.,1.75)],'Molasse',8,pi/8)
        for z in (25.,36.6,51.4):
            lathe(q,u+a,v+b,[(z-.4,2.35),(z+.4,2.35)],'Molasse claire',8,pi/8)
        lathe(q,u+a,v+b,[(52.8,2.2),(53.5,2.2),(61.4,.05)],'Molasse claire',8,pi/8)
        for i in range(5):                                 # balustrade
            g.block((i-2)*1.9,-L/2-.1,52.4,.35,.35,1.5,'Molasse claire')
        g.block(0,-L/2-.1,53.2,L-3.,.5,.4,'Molasse claire')
    lathe(q,u,v,[(51.8,.68*L),(68.,.1)],'Tuile brune',4,pi/4)
    q.tube((u,v,67.6),(u,v,71.),.16,'Or',.1,5)


p = city_parts()
CATHEDRALE = Repere(p,0.,1.7,0.,0.,.138)
cathedrale(CATHEDRALE)
p.draw('Cathédrale',0,0,0)


# --- The castle --------------------------------------------------------------------------
group('12  •  Château Saint-Maire')


def chateau(q):
    """A cube of sandstone, the crown of brick on corbels, four turrets and a steep roof. In metres."""
    L, B = 25.,23.
    q.block(0,0,6.6,L,B,21.2,'Molasse')
    q.block(0,0,.2,L+.8,B+.8,2.4,'Molasse sombre')
    q.block(0,0,20.8,L+1.8,B+1.8,6.4,'Brique du château')
    q.block(0,0,24.1,L+2.5,B+2.5,.5,'Molasse claire')
    for k in range(4):
        w, l = (B,L) if k%2 else (L,B)
        f = Repere(q,0,0,0,k*pi/2)
        n = 17
        for i in range(n):                                 # corbels under the crown
            f.block((i/(n-1)-.5)*(w-1.),-l/2-.45,16.6,.62,.9,1.9,'Molasse claire')
        for i in range(8):
            u = ((i+.5)/8-.5)*(w-3.)
            plat(f,u,-l/2-.96,19.6,1.15,1.7,'Molasse claire')
            plat(f,u,-l/2-1.02,19.8,.75,1.3,'Ombre')
        for j,(z,h,m) in enumerate(((4.,2.6,4),(9.6,2.9,4))):
            for i in range(m):
                u = ((i+.5)/m-.5)*(w-2.)+(.8 if (i+j)%2 else -.6)
                plat(f,u,-l/2-.06,z-.35,2.5,h+.7,'Molasse claire')
                plat(f,u,-l/2-.12,z,1.8,h,sort.choice(('cool','honey','cool','amber','smoke')))
                plat(f,u,-l/2-.18,z,.2,h,'Molasse claire')
                plat(f,u,-l/2-.19,z+.6*h,1.8,.2,'Molasse claire')
    a, b, e, top = L/2+2.1,B/2+2.1,24.2,37.5
    r = max(.03,a-.86*b)
    for s in (-1,1):
        q.face([(-s*a,-s*b,e),(s*a,-s*b,e),(s*r,0,top),(-s*r,0,top)],'Tuile 1')
        q.face([(s*a,-s*b,e),(s*a,s*b,e),(s*r,0,top)],'Tuile 1')
    q.tube((-r,0,top),(r,0,top),.3,'Tuile 1',n=5)
    for s in (-1,1):
        for t in (-1,1):
            u, v = s*(L/2+.7),t*(B/2+.7)
            lathe(q,u,v,[(13.6,.3),(17.2,2.7),(27.4,2.7)],'Brique du château',8,pi/8)
            lathe(q,u,v,[(16.9,2.95),(17.6,2.95)],'Molasse claire',8,pi/8)
            lathe(q,u,v,[(27.2,3.05),(27.8,3.05)],'Molasse claire',8,pi/8)
            lathe(q,u,v,[(27.8,3.35),(36.4,.06)],'Tuile 3',8,pi/8)
            q.tube((u,v,36.2),(u,v,38.4),.13,'Or',.05,4)
            for i in range(8):
                f = Repere(q,u,v,0,i*pi/4)
                plat(f,0,-2.7*cos(pi/8)-.06,21.6,.9,1.9,'Molasse claire')
                plat(f,0,-2.7*cos(pi/8)-.12,21.9,.5,1.4,'Ombre')
    for u,v in ((-5.,-3.),(6.,2.6),(1.,5.)):
        q.block(u,v,34.6,1.5,2.4,9.4,'Brique du château')
        q.block(u,v,39.4,2.,2.9,.5,'Molasse claire')


p = city_parts()
chateau(Repere(p,2.75,-10.2,-2.05,.1,.165))
p.draw('Château Saint-Maire',0,0,0)


# --- Houses ------------------------------------------------------------------------------
group('13  •  Maisons')
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
CREPIS = 'Crépi crème','Crépi ivoire','Crépi sable','Crépi jaune','Crépi vert','Crépi rose','Crépi gris','Molasse claire','Crépi blanc'
VOLETS = '5f7a62','7d8f86','8a5a3c','4f6b5c','93a08e','6c4a3a','a8a18c','3f6256'
STORES = 'a83a2c','d9a441','3f6b57','e8dcc0','5f7fa0'


def fenetre(f, u, y, z, w, h, cadre, volet=None, soin=1):
    """A casement in its stone surround."""
    plat(f,u,y-.011,z-.045,w+.1,h+.1,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    plat(f,u+.006,y-.024,z,.022,h,'Boiserie')
    if soin:
        plat(f,u,y-.03,z+.63*h,w,.02,'Boiserie')
    if volet:
        for s in (-1,1):
            plat(f,u+s*(.75*w+.025),y-.022,z-.01,.44*w,h+.02,volet)


def toiture(q, w, l, h, rise, m, mur, forme='long', demi=.36, o=.2):
    """A steep tiled roof over a body w x l: long (ridge along the street), pignon (gable to the street), croupe (hipped). demi clips the gables."""
    if forme == 'pignon':
        q, w, l = Repere(q,0,0,0,pi/2), l, w
    a, b, e, top = w/2+(o if forme == 'croupe' else .12), l/2+o, h-.03, h+rise
    if forme == 'croupe':
        r = max(.03,a-.8*b)
        for s in (-1,1):
            q.face([(-s*a,-s*b,e),(s*a,-s*b,e),(s*r,0,top),(-s*r,0,top)],m)
            q.face([(s*a,-s*b,e),(s*a,s*b,e),(s*r,0,top)],m)
            q.face([(-s*a,-s*b,e-.06),(s*a,-s*b,e-.06),(s*a,-s*b,e),(-s*a,-s*b,e)],'Bois sombre')
            q.face([(s*a,-s*b,e-.06),(s*a,s*b,e-.06),(s*a,s*b,e),(s*a,-s*b,e)],'Bois sombre')
        q.tube((-r,0,top),(r,0,top),.04,m,n=5)
        return
    zc, bc, i = e+(1-demi)*(top-e), demi*b, min(.8*demi*b,.7*a)
    for s in (-1,1):
        q.face([(-s*a,-s*b,e),(s*a,-s*b,e),(s*a,-s*bc,zc),(s*(a-i),0,top),(-s*(a-i),0,top),(-s*a,-s*bc,zc)],m)
        q.face([(-s*a,-s*b,e-.06),(s*a,-s*b,e-.06),(s*a,-s*b,e),(-s*a,-s*b,e)],'Bois sombre')
        if demi > 0:
            q.face([(s*a,-s*bc,zc),(s*a,s*bc,zc),(s*(a-i),0,top)],m)
            q.face([(s*a,-s*bc,zc-.06),(s*a,s*bc,zc-.06),(s*a,s*bc,zc),(s*a,-s*bc,zc)],'Bois sombre')
        lc = max(.02,bc-.05)
        q.face([(s*w/2,-s*l/2,h),(s*w/2,s*l/2,h),(s*w/2,s*lc,zc-.05),(s*w/2,-s*lc,zc-.05)],mur)
        for t in (-1,1):                                   # barge boards
            k = [(s*a,-t*s*b,e-.06),(s*a,-t*s*bc,zc-.06),(s*a,-t*s*bc,zc),(s*a,-t*s*b,e)]
            q.face(k if t > 0 else k[::-1],'Bois sombre')
    q.tube((-a+i,0,top),(a-i,0,top),.04,m,n=5)


def lucarne(q, u, l, h, rise, m, mur, t=.2, w=.34, haut=.3, o=.2):
    """A gabled dormer on the slope towards the street, t up from the eaves."""
    b = l/2+o
    k = (rise+.03)/b
    vf = -b*(1-t)
    zf = h-.03+(vf+b)*k
    zt, zr = zf+haut, zf+haut+.5*w
    q.face([(u-w/2,vf,zf),(u+w/2,vf,zf),(u+w/2,vf,zt),(u,vf,zr-.02),(u-w/2,vf,zt)],mur)
    for s in (-1,1):
        c = [(u+s*w/2,vf,zf),(u+s*w/2,vf+haut/k,zt),(u+s*w/2,vf,zt)]
        q.face(c if s > 0 else c[::-1],mur)
        c = [(u+s*(w/2+.06),vf-.07,zt-.05),(u+s*(w/2+.06),vf+(haut-.05)/k,zt-.05),(u,vf+(haut+.5*w)/k,zr),(u,vf-.07,zr)]
        q.face(c if s > 0 else c[::-1],m)
    plat(q,u,vf-.008,zf+.05,.62*w,haut-.06,'Boiserie')
    plat(q,u,vf-.016,zf+.075,.46*w,haut-.11,sort.choice(vitres))


def souche(q, u, v, z0, z1, l=.34):
    q.block(u,v,(z0+z1)/2,.2,l,z1-z0,sort.choice(('Crépi gris','brick','Molasse','Crépi crème')))
    q.block(u,v,z1,.27,l+.07,.045,'Molasse claire')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.1,.04,'a9634a',.03,5)


def boutique(f, u, y, w, h, ton, store=True):
    """A shop front with its awning."""
    plat(f,u,y-.016,0.,w+.1,h+.06,'Molasse claire')
    plat(f,u,y-.023,0.,w,h,ton)
    plat(f,u,y-.03,.14,.84*w,.7*h,sort.choice(('honey','amber','honey','cool')))
    plat(f,u+.02,y-.036,.14,.028,.7*h,ton)
    if store:
        f.face([(u-.52*w,y-.4,.72*h),(u+.52*w,y-.4,.72*h),(u+.52*w,y-.035,.98*h),(u-.52*w,y-.035,.98*h)],ton)
        f.face([(u-.52*w,y-.4,.63*h),(u+.52*w,y-.4,.63*h),(u+.52*w,y-.4,.72*h),(u-.52*w,y-.4,.72*h)],'Toile')


def maison(p, x, d, z, turn, w, l, n, *, mur='Crépi crème', toit='Tuile 0', cadre='Molasse claire', s=.56, volet=None, forme='long', pente=.5, demi=.36,
           lucarnes=0, rdc=None, soin=1, souches=1, cave=1.6):
    """A town house with n storeys of s. z is the street before its front, which looks to -v."""
    q = Repere(p,x,d,z,turn)
    h = n*s
    q.block(0,0,(h-cave)/2,w,l,h+cave,mur)
    q.block(0,0,.02,w+.06,l+.06,.26,'Molasse')
    for k in range(4):
        if cos(turn+k*pi/2) < .12:
            continue
        f = Repere(q,0,0,0,k*pi/2)
        large, y = (l,-w/2) if k%2 else (w,-l/2)
        m = max(1 if k%2 else 2,round(large/(.86 if k%2 else .62)))
        pas = large/m
        if soin:
            for t in (-1,1):                               # corner stones
                for j in range(int(h/.2)):
                    c = .15 if j%2 else .09
                    plat(f,t*(large/2-c/2),y-.005,.2*j,c,.19,cadre)
        for j in range(n):
            for i in range(m):
                u = (i+.5)*pas-large/2
                if k == 0 and j == 0:
                    if rdc:
                        boutique(f,u,y,min(.8*pas,.62),.8*s,rdc,sort.random() < .7)
                    elif i == m//2:
                        plat(f,u,y-.011,0.,.33,.74*s,cadre)
                        plat(f,u,y-.018,0.,.24,.66*s,sort.choice(VOLETS))
                    else:
                        fenetre(f,u,y,.3*s,.24,.38*s,cadre,None,soin)
                    continue
                if k%2 and sort.random() < .25:
                    continue
                fenetre(f,u,y,(j+.2)*s,min(.4*pas,.24),.58*s,cadre,volet if k == 0 or soin else None,soin)
    rise = pente*(w if forme == 'pignon' else l)
    toiture(q,w,l,h,rise,toit,mur,forme,demi)
    if forme == 'pignon':
        fenetre(q,0,-l/2,h+.12,.2,.28,cadre,None,soin)
    else:
        for i in range(lucarnes):
            lucarne(q,((i+.5)/lucarnes-.5)*w*(.7 if forme == 'croupe' else .92),l,h,rise,toit,mur)
    for i in range(souches):
        t = (-1,1)[i%2]
        if forme == 'pignon':
            souche(q,t*.22*w,sort.uniform(-.1,.3)*l,h+.35*rise,h+rise+sort.uniform(.0,.15))
        else:
            souche(q,t*w*(.2 if forme == 'croupe' else .34),sort.uniform(.0,.2)*l,h+.4*rise,h+rise+sort.uniform(.08,.24))
    return q


def rangee(p, a, b, seed, *, etages=(2,3,3), large=(1.5,2.2), fond=(1.9,2.3), jeu=0., garde=True, saut=0., **look):
    """Houses side by side from a to b, their fronts to the right of that direction."""
    r = Random(seed)
    long_, turn = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    c, s_ = cos(turn), sin(turn)
    t, avant, dessus = 0., None, None
    while t < long_-.6*large[0]:
        w, l = min(r.uniform(*large),long_-t), r.uniform(*fond)
        m, t = t+w/2, t+w+jeu*r.random()
        if w < .9 or r.random() < saut:
            continue
        x, d = a[0]+c*m-s_*l/2, a[1]+s_*m+c*l/2
        if garde and not plots.fits(x,d,.84*w,.84*l,turn):
            continue
        plots.reserve(x,d,w,l,turn,fixed=True)
        avant = r.choice([k for k in CREPIS if k != avant])
        dessus = r.choice([k for k in tuiles if k != dessus])
        style = dict(volet=r.choice(VOLETS) if r.random() < .75 else None,forme=r.choice(('long','long','long','croupe','pignon')),pente=r.uniform(.44,.56),s=r.uniform(.52,.59),
                     demi=r.choice((0.,.3,.4)),lucarnes=r.choice((0,1,2,2)),souches=r.choice((1,1,2)),rdc=r.choice(STORES) if r.random() < .2 else None,cadre=r.choice(('Molasse claire','Molasse','Molasse verte')))
        style.update(look)
        z = min(sol(x+c*u+s_*(l/2+.1),d+s_*u-c*(l/2+.1)) for u in (-w/2,0,w/2))
        maison(p,x,d,z+.02,turn,w-.03,l,r.choice(etages),mur=avant,toit=dessus,cave=2.2,**style)


plots.reserve(1.,1.7,14.4,6.4,0.,fixed=True)               # cathedral, castle, roads and the palace keep their ground
plots.reserve(2.7,-10.3,6.6,5.8,.1,fixed=True)
for voie in (MONTEE,RUELLE):
    for (x,d,_),(x1,d1,_) in zip(voie,voie[1:]):
        plots.reserve((x+x1)/2,(d+d1)/2,hypot(x1-x,d1-d)+.1,LARGEUR[id(voie)]+.35,atan2(d1-d,x1-x),fixed=True)
ESCALIER = (10.1,-13.9),(7.7,-4.7)                         # foot and head of the covered stairs
RUMINE = 16.2,2.2,.8                                       # x, d and turn of the Palais de Rumine
plots.reserve(8.9,-9.2,1.3,9.6,atan2(9.,-2.4)-pi/2,fixed=True)
plots.reserve(RUMINE[0],RUMINE[1],7.4,6.2,RUMINE[2],fixed=True)
plots.reserve(19.6,-3.4,6.,8.5,0.,fixed=True)              # Place de la Riponne
for name,rows in (
        ('Cité-Derrière',(((-7.4,-10.9),(-1.9,-12.),11,{}),((-8.2,-6.4),(-1.6,-6.7),12,{}))),
        ('Cité-Devant',(((.6,-5.7),(6.9,-5.2),21,dict(etages=(2,2,3))),((6.2,-11.9),(8.8,-11.6),22,dict(etages=(2,3))),((10.9,-11.6),(13.4,-11.),23,{}),((9.6,-7.),(12.6,-6.2),24,{}))),
        ('Vallon',(((-27.,-20.6),(-7.4,-20.8),31,dict(etages=(3,3,4))),((-27.,-14.8),(-12.4,-15.6),32,dict(etages=(3,3,4))),((-27.,-9.),(-13.4,-9.4),33,{}),((-28.,-2.8),(-13.,-3.2),34,{}),((-28.,3.),(-13.4,2.6),35,{}),((-28.,8.4),(-14.4,8.),36,{}))),
        ('Riponne',(((11.4,-21.6),(27.,-20.6),41,dict(etages=(3,3,4))),((15.6,-14.2),(28.,-13.4),42,dict(etages=(3,3,4))),((22.6,-7.4),(29.,-7.),43,{}),((23.4,-1.4),(29.,-1.2),44,{}),((23.,4.4),(29.,4.2),45,{}),((22.,9.8),(29.,9.4),46,{})))):
    p = city_parts()
    for a,b,seed,look in rows:
        rangee(p,a,b,seed,**look)
    p.draw(name,0,0,0)


# --- Walls, stairs and squares -----------------------------------------------------------
group('14  •  Murs et escaliers')


def mur(p, points, haut, e=.3, m='Mur de terrasse', parapet=.26, piliers=0.):
    """A retaining wall along a line, its face to the right of the direction. haut is the ground behind it, a number or a function."""
    for i,((x,d),(x1,d1)) in enumerate(zip(points,points[1:])):
        l = hypot(x1-x,d1-d)
        q = Repere(p,x,d,0.,atan2(d1-d,x1-x))
        n = max(1,round(l/1.2))
        for k in range(n):
            u0, u1 = l*k/n, l*(k+1)/n
            (a,b), (c,e_) = q.point(u0,-.12)[:2], q.point(u1,-.12)[:2]
            z0, z1 = sol(a,b)-.35, sol(c,e_)-.35
            h0, h1 = (haut if not callable(haut) else haut(u) for u in (a,c))
            h0, h1 = h0+parapet+.006*i, h1+parapet+.006*i
            q.face([(u0,0,z0),(u1,0,z1),(u1,0,h1),(u0,0,h0)],m)
            q.face([(u1,e,h1-parapet-.2),(u0,e,h0-parapet-.2),(u0,e,h0),(u1,e,h1)],m)
            for (y,z),(y1,z_) in (((-.05,-.02),(-.05,.07)),((-.05,.07),(e+.05,.07)),((e+.05,.07),(e+.05,-.02))):
                q.face([(u0,y,h0+z),(u1,y,h1+z),(u1,y1,h1+z_),(u0,y1,h0+z_)],'Molasse claire')
        for u,ouvert in ((0.,i == 0),(l,i == len(points)-2)):    # closed ends
            if ouvert:
                a, b = q.point(u,e/2)[:2]
                h = (haut(a) if callable(haut) else haut)+parapet
                c = [(u,e+.05,min(sol(a,b),h)-.4),(u,-.05,min(sol(a,b),h)-.4),(u,-.05,h+.07),(u,e+.05,h+.07)]
                q.face(c if u == 0. else c[::-1],m)
        if piliers:
            for k in range(round(l/piliers)+1):
                u = min(l-.14,max(.14,k*l/max(1,round(l/piliers))))
                x_, d_, _ = q.point(u,-.1)
                h = haut if not callable(haut) else haut(x_)
                g = sol(x_,d_)-.3
                q.block(u,-.07,(g+h)/2,.36,.2,h-g,'Molasse sombre')


p = city_parts()
mur(p,[(-.28,-8.6),(-.28,-13.3),(6.1,-13.3),(6.1,-8.4)],-2.05,piliers=1.6)
mur(p,[(-7.8,-4.2),(-7.9,-1.4),(-7.2,.9)],.0,piliers=1.5)
mur(p,[(9.9,-5.2),(9.9,8.)],.0,piliers=1.8)
p.draw('Murs de la Cité',0,0,0)


def escaliers(p, a, b, large=1.04, n=26):
    """The covered wooden stairs up to the cathedral, roofed section by section."""
    long_ = hypot(b[0]-a[0],b[1]-a[1])
    z0, z1 = sol(*a), sol(*b)
    q = Repere(p,*a,z0,atan2(-(b[0]-a[0]),b[1]-a[1]))
    h = lambda v: (z1-z0)*min(1.,max(0.,v/long_))
    for i in range(n):
        v = long_*(i+.5)/n
        q.block(0,v,h(v)-.27,large,long_/n+.02,.62,'Dalles')
    for s in (-1,1):                                       # the side walls carry the posts
        for i in range(n//2):
            v = long_*(i+.5)/(n//2)
            q.block(s*(large/2+.05),v,h(v)-.1,.1,2*long_/n,.72,'Molasse sombre')
    m = 7
    for i in range(m):
        v0, v1 = long_*i/m, long_*(i+1)/m
        c = h((v0+v1)/2)+.96
        o = (z1-z0)/m*.32                                  # every section slopes a little and stands a step higher than the last
        for s in (-1,1):
            u = s*(large/2+.05)
            for v in (v0+.08,v1-.08):
                q.tube((u,v,h(v)),(u,v,c),.045,'Bois sombre',n=4)
            q.tube((u,v0,c),(u,v1,c),.045,'Bois sombre',n=4)
            q.tube((u,v0+.1,h(v0)+.52),(u,v1-.1,h(v1)+.52),.028,'Bois',n=4)
            k = [(s*(large/2+.32),v0-.1,c-.05-o),(s*(large/2+.32),v1+.06,c-.05+o),(0,v1+.06,c+.52+o),(0,v0-.1,c+.52-o)]
            q.face(k if s > 0 else k[::-1],'Tuile 4' if i%2 else 'Tuile 2')
            q.face([(s*(large/2+.32),v0-.1,c-.11-o),(s*(large/2+.32),v1+.06,c-.11+o),(s*(large/2+.32),v1+.06,c-.05+o),(s*(large/2+.32),v0-.1,c-.05-o)][::s],'Bois sombre')
        q.face([(-large/2-.24,v0-.02,c-.02-o),(large/2+.24,v0-.02,c-.02-o),(0,v0-.02,c+.47-o)],'Bois')
        q.tube((0,v0-.1,c+.53-o),(0,v1+.06,c+.53+o),.035,'Tuile 2',n=5)


p = city_parts()
escaliers(p,*ESCALIER)
p.draw('Escaliers du Marché',0,0,0)


def rumine(q):
    """Palais de Rumine: a Florentine palace with two square towers, its steps towards the square."""
    W, B, H = 6.6,4.4,2.55
    q.block(0,0,H/2-.8,W,B,H+1.6,'Molasse claire')
    q.block(0,0,.1,W+.14,B+.14,.5,'Molasse')
    for z,o in ((1.12,.1),(H-.04,.24)):
        q.block(0,0,z,W+o,B+o,.09,'Molasse')
    toiture(q,W,B,H,.95,'Tuile 0','Molasse claire','croupe',o=.18)
    for k in range(4):
        w, l = (B,W) if k%2 else (W,B)
        f = Repere(q,0,0,0,k*pi/2)
        n = 7 if k%2 else 11
        for i in range(n):
            u = ((i+.5)/n-.5)*(w-.3)
            cintre(f,u,-l/2-.008,.38,.36,.66,'Molasse',6)
            cintre(f,u,-l/2-.016,.42,.25,.56,'Ombre' if i%3 else 'smoke',6)
            cintre(f,u,-l/2-.008,1.26,.4,1.06,'Molasse',6)
            cintre(f,u,-l/2-.016,1.3,.28,.95,sort.choice(('cool','honey','cool','smoke','amber')),6)
            plat(f,u,-l/2-.022,1.3,.025,.78,'Boiserie')
    for s in (-1,1):
        x, y, L = s*1.75,-B/2+.2,1.02
        q.block(x,y,1.175,L,L,3.55,'Molasse claire')
        for z in (2.9,4.1):
            q.block(x,y,z,L+.16,L+.16,.09,'Molasse')
        lathe(q,x,y,[(2.95,.56),(4.08,.56)],'Ombre',4,pi/4)
        for k in range(4):
            f = Repere(q,x,y,0,k*pi/2)
            for t in (-.44,0.):
                f.block(t,-L/2+.07,3.5,.13,.13,1.15,'Molasse claire')
            f.block(0,-L/2+.075,3.98,L-.29,.13,.16,'Molasse claire')
        frieze(q,x,y,[(4.12,L+.34,L+.34),(4.62,.05,.05)],'Tuile 1')
        q.tube((x,y,4.6),(x,y,4.95),.03,'Or',.01,4)
    for i in range(7):                                     # flight of steps
        q.block(0,-B/2-.3-.17*(6-i),(.07*i-.43)/2,2.4,.2,.07*i+.57,'Dalles')
    for i in range(3):
        cintre(q,(i-1)*.62,-B/2-.03,.42,.46,.98,'Molasse',7)
        cintre(q,(i-1)*.62,-B/2-.04,.42,.34,.88,'amber',7)


p = city_parts()
rumine(Repere(p,*RUMINE[:2],sol(RUMINE[0]+1.6,RUMINE[1]-2.6),RUMINE[2]))
p.draw('Palais de Rumine',0,0,0)


# --- The two bridges ---------------------------------------------------------------------
group('15  •  Ponts')
surface('Acier','74877f',.5,.25)
surface('Métro bleu','3d8fc0',.4,.1)
surface('Métro blanc','f3f2ee',.4,.05)


def pont_bessieres(p):
    """The steel arch between the Cité and Caroline, on stone abutments with lanterns. The metro crosses below it."""
    A, B_, Z = -6.4,-20.4,-.95
    q = Repere(p,(A+B_)/2,12.4,Z,0.)
    L, w = A-B_, 1.7
    q.block(0,0,-.12,L+2.,w,.24,'Acier')
    q.block(0,0,.03,L+2.,w-.16,.06,'Enrobé')
    c, fond = 5.,-3.5
    for y in (-w/2+.12,0.,w/2-.12):
        bow = [(c*(i/14*2-1),y,fond+(-.32-fond)*(1-(i/14*2-1)**2)) for i in range(15)]
        for a,b in zip(bow,bow[1:]):
            q.tube(a,b,.115,'Acier',n=5)
        for a in bow:
            q.tube(a,(a[0],y,-.2),.04,'Acier',n=4)
    for t in range(15):
        u = c*(t/14*2-1)
        z = fond+(-.32-fond)*(1-(t/14*2-1)**2)
        q.tube((u,-w/2+.12,z),(u,w/2-.12,z),.04,'Acier',n=4)
    for s in (-1,1):
        q.block(s*(c+1.05),0,-3.1,2.1,w+.24,5.6,'Molasse')
        q.block(s*(c+1.05),0,-.28,2.3,w+.4,.16,'Molasse claire')
        archivolt(q,s*(c+1.05),-w/2-.2,-2.6,.5,.75,.16,.1,'Molasse claire',7)
        cintre(q,s*(c+1.05),-w/2-.13,-4.6,1.,2.75,'Ombre',7)
        for y in (-w/2,w/2):                               # stone posts with lanterns at both ends
            q.block(s*(c+.2),y,.5,.36,.36,1.15,'Molasse claire')
            frieze(q,s*(c+.2),y,[(1.06,.48,.48),(1.14,.48,.48),(1.5,.1,.1)],'Molasse')
            lathe(q,s*(c+.2),y,[(1.5,.07),(1.72,.12),(1.8,.03)],'opal',6)
    for y in (-w/2+.05,w/2-.05):
        for i in range(36):
            u = ((i+.5)/36-.5)*(L+1.6)
            q.block(u,y,.2,.035,.035,.32,'Fonte')
        q.block(0,y,.37,L+1.6,.05,.04,'Fonte')
    # The line of the metro, one storey down.
    q.block(0,-.2,-2.42,L,.89,.22,'Molasse claire')
    for s in (-1,0,1):
        q.block(s*3.,-.2,-4.6,.5,.8,4.2,'Molasse')
    for t in (-.36,.36):
        q.block(0,-.2+t*1.25,-2.24,L,.05,.22,'Molasse claire')
    rame(q,-1.5,-.2,-2.3,3)


def rame(q, u, v, z, n=2, k=1.):
    """A white and blue metro train."""
    l, w, h = 1.5*k,.52*k,.62*k
    for i in range(n):
        x = u+(i-(n-1)/2)*(l+.06*k)
        q.block(x,v,z+.12*k+h/2,l,w,h,'Métro blanc')
        q.block(x,v,z+.12*k+.12*h,l+.006,w+.008,.2*h,'Métro bleu')
        q.block(x,v,z+.12*k+.58*h,l-.08*k,w+.01,.34*h,'cool')
        for j in range(5):
            q.block(x+((j+.5)/5-.5)*l,v,z+.12*k+.56*h,.05*k,w+.016,.42*h,'Métro bleu' if j in (1,3) else 'Métro blanc')
        q.block(x,v,z+.12*k+h+.02*k,l-.1*k,w-.1*k,.05*k,'Crépi gris')


p = city_parts()
pont_bessieres(p)
p.draw('Pont Bessières',0,0,0)
for x,cote,sens,ton in ((-9.6,-.36,0,'c94438'),(-12.8,.36,1,'f1ead9'),(-16.4,-.36,0,'3f6f94')):
    saloon('Voiture • pont',x,12.4+cote,-.885,1.05,pi*sens,ton)


def grand_pont(p, a, b, z, n=7, w=1.35):
    """The stone viaduct over the valley of the Flon, n round arches."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Repere(p,(a[0]+b[0])/2,(a[1]+b[1])/2,z,atan2(b[1]-a[1],b[0]-a[0]))
    pas = L/n
    r, bas = .39*pas,-4.6
    for y in (-w/2,w/2):
        haut = [(-L/2,0.)]
        for i in range(n):
            c = (i+.5)*pas-L/2
            arc = [(c+r*cos(pi*t/10),-.42-r+r*sin(pi*t/10)) for t in range(10,-1,-1)]
            for (u,h),(u1,h1) in zip(arc,arc[1:]):
                k = [(u,y,h),(u1,y,h1),(u1,y,0.),(u,y,0.)]
                q.face(k if y < 0 else k[::-1],'Molasse')
            for u0,u1 in ((c-pas/2,c-r),(c+r,c+pas/2)):
                k = [(u0,y,bas),(u1,y,bas),(u1,y,0.),(u0,y,0.)]
                q.face(k if y < 0 else k[::-1],'Molasse')
            if y < 0:
                archivolt(q,c,y-.05,-.42-r,r,r,.13,.08,'Molasse claire',10)
    for i in range(n):                                     # the inside of the arches
        c = (i+.5)*pas-L/2
        arc = [(c-r,bas)]+[(c+r*cos(pi*t/10),-.42-r+r*sin(pi*t/10)) for t in range(10,-1,-1)]+[(c+r,bas)]
        for (u,h),(u1,h1) in zip(arc,arc[1:]):
            q.face([(u,w/2,h),(u1,w/2,h1),(u1,-w/2,h1),(u,-w/2,h)],'Molasse sombre')
    q.block(0,0,.08,L+.6,w+.26,.16,'Molasse claire')
    q.block(0,0,.18,L+.6,w-.1,.05,'Enrobé')
    for y in (-w/2-.06,w/2+.06):
        q.block(0,y,.3,L+.6,.09,.3,'Molasse claire')
        for i in range(n+1):
            q.tube((i*pas-L/2,y,.4),(i*pas-L/2,y,1.1),.03,'Fonte',.022,4)
            lathe(q,i*pas-L/2,y,[(1.1,.05),(1.2,.085),(1.28,.02)],'opal',6)


GRAND_PONT = (11.6,34.4),(24.2,24.2)
p = city_parts()
grand_pont(p,*GRAND_PONT,-5.1)
bd.veil(p,.05)
p.draw('Grand-Pont',0,0,0)


# --- Life on the hill --------------------------------------------------------------------
group('16  •  Sur la colline')


def echelonne(a, b, pas=.7):
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/pas))
    return [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]


p = city_parts()                                          # lanes before the rows of houses
for a,b in (((-7.6,-6.4),(-1.7,-6.7)),((.5,-5.7),(6.6,-5.25)),((-24.,-14.8),(-12.6,-15.6)),((-24.,-9.),(-13.6,-9.4)),((-24.,-2.8),(-13.4,-3.2)),((-24.,3.),(-13.8,2.6))):
    ruban(p,echelonne(a,b),.74,'Pavés',.045,-.52)
p.draw('Ruelles',0,0,0)


def trolleybus(q):
    """An articulated trolleybus in white and blue, with x towards the driver. No lettering."""
    for u,l,nez in ((.86,1.62,1),(-.82,1.56,0)):
        q.block(u,0,.4,l,.52,.56,'Métro blanc')
        q.block(u,0,.2,l+.008,.528,.13,'Métro bleu')
        q.block(u+(.02 if nez else 0),0,.5,l-(.04 if nez else .08),.53,.24,'smoke')
        for i in range(6):
            q.block(u+((i+.5)/6-.5)*l,0,.5,.028,.536,.25,'Métro blanc')
        q.block(u,0,.7,l-.14,.4,.07,'Crépi gris')
        for t in (-.5,.48):
            for s_ in (-1,1):
                q.tube((u+t,s_*.2,.11),(u+t,s_*.268,.11),.105,'iron',n=9)
    q.block(.02,0,.38,.16,.46,.5,'Fer')
    q.block(1.675,0,.49,.02,.46,.27,'cool')
    for s_ in (-1,1):
        q.block(1.68,s_*.17,.24,.02,.09,.06,'opal')
        q.tube((-.5,s_*.08,.74),(-2.1,s_*.1,1.5),.014,'Fer',n=3)


def etal(q, ton, n):
    """A market stall under a striped cloth."""
    for u in (-.55,.55):
        for v,h in ((-.36,.78),(.36,.94)):
            q.tube((u,v,0.),(u,v,h),.022,'Bois',n=4)
    for i in range(6):
        u = (i-3)*.22
        q.face([(u,-.5,.74),(u+.22,-.5,.74),(u+.22,.44,.98),(u,.44,.98)],ton if i%2 else 'Toile')
    q.face([(-.66,-.5,.65),(.66,-.5,.65),(.66,-.5,.74),(-.66,-.5,.74)],ton)
    q.block(0,-.08,.2,1.1,.5,.4,'Bois clair')
    for i in range(5):
        q.block(-.44+.22*i,-.1,.44,.19,.42,.09,('c8452f','e2a63a','6f9a43','8a3f5e','e9d9a6','d9772e')[(i+n)%6])


p = city_parts()
i = min(range(len(MONTEE)),key=lambda i: abs(MONTEE[i][0]-4.2))
(x,d,h), (x1,d1,h1) = MONTEE[i], MONTEE[i+2]
trolleybus(Repere(p,x+.05,d+.42,sol(x,d+.4)+.035,atan2(d1-d,x1-x)))
for x,d,t,ton,n in ((18.2,-5.6,.1,'b8433a',0),(20.2,-5.4,.1,'3f7f5c',1),(22.2,-5.2,.1,'d9a441',2),(18.4,-3.4,.1,'3f6a8f',3),(20.4,-3.2,.1,'b8433a',4),(18.7,-7.7,.1,'d9a441',5),(20.8,-7.4,.1,'3f7f5c',0),(20.6,-1.,.1,'e07a45',2)):
    etal(Repere(p,x,d,sol(x,d)+.02,t),ton,n)
    plots.reserve(x,d,1.4,1.1,t,fixed=True)
p.draw('Trolleybus et marché',0,0,0)
for u,v,cote,sens,ton,l in ((9.4,-15.4,.45,0,'c94438',1.12),(-.6,-14.5,-.42,1,'f1ead9',1.1),(13.4,-16.,-.42,1,'3f6f94',1.12),(17.6,-16.,.45,0,'e9e4da',1.15),(21.4,-16.6,-.42,1,'7d8b8c',1.1),(-9.8,-7.6,.42,1,'e2ad55',1.1),(-9.,-.6,-.42,0,'f1ead9',1.1)):
    i = min(range(1,len(MONTEE)-1),key=lambda i: hypot(MONTEE[i][0]-u,MONTEE[i][1]-v))
    (a,b,_), (c,e,_) = MONTEE[i-1], MONTEE[i+1]
    t = atan2(e-b,c-a)
    x, d = MONTEE[i][0]-cote*sin(t), MONTEE[i][1]+cote*cos(t)
    saloon('Voiture',x,d,sol(x,d)+.045,l,t+pi*sens,ton)


def echafaudage(q, w, l, h, pas=.46):
    """Scaffolding round a corner: tubes, planks and a ladder or two."""
    n = round(h/pas)
    for u,v in [(w*i/3,-.02) for i in range(4)]+[(w*i/3,.26) for i in range(4)]+[(w+.0,.26+(l-.26)*i/3) for i in range(1,4)]+[(w-.28,.26+(l-.26)*i/3) for i in range(1,4)]:
        q.tube((u,v,0.),(u,v,h+.24),.02,'zinc',n=4)
    for j in range(1,n+1):
        z = j*pas
        q.block(w/2,.12,z,w+.06,.3,.035,'Bois clair')
        q.block(w-.14,.27+l/2-.13,z,.3,l-.26,.035,'Bois clair')
        for k in (.1,.22):
            q.tube((0.,-.02,z+k),(w,-.02,z+k),.012,'zinc',n=3)
            q.tube((w,-.02,z+k),(w,l,z+k),.012,'zinc',n=3)
        q.tube((w*((j%2)/1.),-.03,z-pas),(w*(1-(j%2)),-.03,z),.012,'zinc',n=3)


p = city_parts()
echafaudage(Repere(p,7.1,-1.16,.02),1.12,1.2,2.95)
p.draw('Échafaudage',0,0,0)
VAUD, VILLE = ('f4f3ee','f4f3ee','2f8a4c','2f8a4c'), ('f4f3ee','cf3226','cf3226')      # canton and town


def hampe(p, x, d, z, h, l, palette, rot=0., label='Drapeau'):
    """A flagpole with a waving cloth."""
    p.tube((x,d,z),(x,d,z+h),.028,'Bois clair',.02,5)
    p.vertical(x,d,z+h,z+h+.07,.045,'Or',.01,5)
    ob = tricolour(label,x+.03,d,z+h-.04,l,palette,rot)
    ob['breeze'] = 1.


p = city_parts()
hampe(p,1.2,-13.,-1.98,2.3,.95,VAUD,-.1)
hampe(p,4.4,-13.,-1.98,2.3,.95,VILLE,-.1)
hampe(p,2.75,-10.2,sol(2.75,-12.9)+4.9,2.1,1.,VAUD,-.1)
hampe(p,RUMINE[0]-1.2,RUMINE[1]-.4,sol(17.8,-.4)+3.2,1.7,.8,VAUD,-.1)
for x,d,t in ((8.9,-4.2,-pi/2),(8.9,4.6,-pi/2),(-7.1,-3.2,1.2),(4.6,-2.9,0.),(-3.8,-3.1,0.)):      # benches on the terrace
    q = Repere(p,x,d,sol(x,d)+.02,t)
    q.block(0,0,.17,.8,.2,.04,'Bois clair')
    q.block(0,.12,.32,.8,.03,.14,'Bois clair')
    for u in (-.3,.3):
        q.block(u,.02,.08,.05,.2,.16,'Fonte')
p.draw('Bancs et hampes',0,0,0)


# --- Trees -------------------------------------------------------------------------------
group('17  •  Arbres')
feuilles = Batch([foliage('Feuille '+h,h) for h in ('2f4a28','40632f','588038','739a45','95b554','4a6f45','86a553','b4c668','fdf4f0','f7dde2','efbfcd','6b8f3c','c9d67c')])
branches, vert = city_parts(), Random(1536)
chene, tilleul, platane, fleuri, rosé, hetre = (1,2,3,4,11), (1,2,3,4,11), (5,2,6,7,4), (3,8,8,9,8), (3,10,9,9,8), (1,3,4,7,12)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+vert.uniform(-.4,.4), vert.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*vert.uniform(.22,.36)
        feuilles.face([base,mid-t,tip,mid+t],vert.choice(shade[2:] if u > .15 else shade[:3]))
        for _ in range(2):
            q = p.lerp(tip,vert.uniform(.35,1.05))
            e = q+(out*.3+side*vert.choice((-.42,.42))+up*vert.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*vert.uniform(.12,.2)
            m = q.lerp(e,.6)+up*.05*r*leaf
            feuilles.face([q,m-w,e,m+w],vert.choice(shade[2:] if u > -.1 else shade[:3]))


def arbre(x, d, h, large=1., shade=platane, sprigs=26, n=11, leaf=.9, z=None):
    z = sol(x,d) if z is None else z
    span = TreeSpan(x,d,z,feuilles,branches)
    branches.tube((x,d,z-.12),(x,d,z+.42*h),.03*h,'Bark',.017*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+vert.uniform(-.2,.2)
        w = large*h*.31*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.33+.53*t)
        if j%2 == 0:
            branches.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*vert.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*large,k,shade,n,leaf)
    span.finish()


def bosquet(nom, breeze=.34):
    global branches
    branches.draw(nom+' • branches',0,0,0)
    branches = city_parts()
    ob = feuilles.flush(nom)
    if ob:
        ob['breeze'] = breeze


for x,d,h in ((9.05,-2.7,2.),(9.05,-.6,2.1),(9.05,1.5,2.1),(9.05,3.5,2.),(9.,6.6,2.1),(-7.3,-5.,1.8),(.35,-12.5,1.7),(5.5,-12.5,1.7)):      # chestnuts on the esplanade, two limes before the castle
    arbre(x,d,h,1.,tilleul if d < -12. else platane,30,13,.68)
bosquet('Chestnut avenue')
for x0,x1,d0,d1,n,h0,h1 in ((-14.4,-10.9,-12.,9.,17,1.7,2.6),(10.6,14.4,-5.4,2.4,8,1.6,2.2),(-7.4,-1.8,-10.4,-9.,4,1.3,1.7),(6.2,9.,-10.,-6.6,4,1.3,1.8),(-27.,-14.,-21.5,8.,30,1.6,2.5),(11.5,30.,-20.,9.,20,1.6,2.5)):
    k = 0
    for _ in range(12*n):
        x, d = vert.uniform(x0,x1), vert.uniform(d0,d1)
        if k < n and plots.fits(x,d,.7,.7,0.):
            plots.reserve(x,d,1.1,1.1,0.,fixed=True)
            arbre(x,d,vert.uniform(h0,h1),.9,vert.choice((tilleul,platane,hetre)),22,12,.68)
            k += 1
bosquet('Courtyard trees')


# --- The park ----------------------------------------------------------------------------
group('18  •  Parc de l’Hermitage')
nappe('Field',grille(-34.,34.,1.),grille(-80.,-25.,.9),lambda x,d: 'Pré')
CHEMINS = (courbe([(4.6,-81.),(3.2,-70.),(1.8,-61.),(.9,-54.),(.5,-48.5)]),courbe([(2.3,-46.2),(4.2,-45.),(4.75,-42.),(3.8,-38.),(3.4,-34.6)]),courbe([(-3.,-47.6),(-5.2,-46.6),(-6.5,-43.6),(-6.1,-39.7)]))
p = city_parts()
for c,l in zip(CHEMINS,(1.15,.9,.8)):
    ruban(p,c,l,'Gravier',.05)
p.draw('Allées',0,0,0)
for c in CHEMINS:
    for (x,d),(x1,d1) in zip(c,c[1:]):
        plots.reserve((x+x1)/2,(d+d1)/2,hypot(x1-x,d1-d)+.1,1.2,atan2(d1-d,x1-x),fixed=True)
surface('Persienne','3f6b52',.6)
surface('Verre','9fc1cc',.15,.1)


def volet(f, u, y, z, w, h, ouvert=1):
    for s_ in (-1,1):
        plat(f,u+s_*(.5*w+.27*w+.03),y,z,.5*w,h,'Persienne')
        for i in range(4):
            plat(f,u+s_*(.5*w+.27*w+.03),y-.012,z+(.12+.22*i)*h,.4*w,.07*h,'Buis')


def hermitage(q):
    """The white country house: two storeys under a hipped roof with dormers, a winter garden at its end."""
    W, L, H = 5.6,4.1,3.2
    q.block(0,0,H/2-.4,W,L,H+.8,'Crépi blanc')
    q.block(0,0,.1,W+.12,L+.12,.46,'Molasse')
    q.block(0,0,1.72,W+.08,L+.08,.08,'Molasse claire')
    frieze(q,0,0,[(H-.16,W+.06,L+.06),(H-.06,W+.3,L+.3),(H+.02,W+.34,L+.34)],'Molasse claire')
    a, b, e, k = W/2+.34,L/2+.34,H+.01,H+1.62                       # the roof swings out at the eaves
    m = .5
    r = a-.86*b
    anneaux = [[(-a,-b,e),(a,-b,e),(a,b,e),(-a,b,e)],[(-a+m,-b+m,e+.3),(a-m,-b+m,e+.3),(a-m,b-m,e+.3),(-a+m,b-m,e+.3)]]
    for i in range(4):
        q.face([anneaux[0][i],anneaux[0][(i+1)%4],anneaux[1][(i+1)%4],anneaux[1][i]],'Tuile 0')
    for s_ in (-1,1):
        q.face([(-s_*(a-m),-s_*(b-m),e+.3),(s_*(a-m),-s_*(b-m),e+.3),(s_*r,0,k),(-s_*r,0,k)],'Tuile 0')
        q.face([(s_*(a-m),-s_*(b-m),e+.3),(s_*(a-m),s_*(b-m),e+.3),(s_*r,0,k)],'Tuile 0')
        for t in (-1,1):
            q.tube((s_*r,0,k),(s_*(a-m),t*(b-m),e+.3),.05,'Tuile 2',n=5)
            q.tube((s_*(a-m),t*(b-m),e+.3),(s_*a,t*b,e),.05,'Tuile 2',n=5)
    q.tube((-r,0,k),(r,0,k),.06,'Tuile 2',n=5)
    for s_ in (-1,1):
        q.tube((s_*r,0,k),(s_*r,0,k+.36),.03,'Fer',.008,4)
    for i in range(4):
        w, l = (W,L) if i%2 == 0 else (L,W)
        f = Repere(q,0,0,0,i*pi/2)
        n = 5 if i%2 == 0 else 3
        for j in range(14):                                # corner stones
            for t in (-1,1):
                c = .3 if j%2 else .2
                plat(f,t*(w/2-c/2),-l/2-.012,.34+.2*j,c,.17,'Molasse claire')
        for c in range(n):
            u = ((c+.5)/n-.5)*(w-.3)
            for z,h in ((.62,.86),(1.98,.8)):
                if i == 0 and c == 2 and z < 1.:
                    continue
                plat(f,u,-l/2-.014,z-.06,.56,h+.14,'Molasse claire')
                plat(f,u,-l/2-.026,z,.4,h,sort.choice(('cool','honey','curtain','cool','amber','smoke')))
                for x_ in (-.1,.1):
                    plat(f,u+x_-.0,-l/2-.034,z,.022,h,'Boiserie')
                for y_ in (.33,.66):
                    plat(f,u,-l/2-.036,z+y_*h,.4,.022,'Boiserie')
                f.block(u,-l/2-.05,z-.09,.62,.1,.06,'Molasse claire')
                volet(f,u,-l/2-.03,z,.42,h)
    f = q                                                  # door, steps and a balcony above
    cintre(f,0,-L/2-.02,.33,.86,1.24,'Molasse claire',9)
    cintre(f,0,-L/2-.032,.33,.62,1.1,'Persienne',9)
    cintre(f,0,-L/2-.042,.98,.44,.4,'honey',9)
    for i in range(3):
        f.block(0,-L/2-.62+.2*i,.02+.1*i,1.5-.1*i,.24,.2+.1*i,'Dalles')
    f.block(0,-L/2-.26,1.76,1.5,.56,.08,'Molasse claire')
    for t in (-.62,.62):
        f.tube((t,-L/2-.44,.24),(t,-L/2-.44,1.72),.05,'Molasse claire',n=8)
    for i in range(9):
        f.tube((-.7+.175*i,-L/2-.52,1.8),(-.7+.175*i,-L/2-.52,2.12),.014,'Fonte',n=3)
    f.block(0,-L/2-.52,2.14,1.48,.04,.03,'Fonte')
    for t in (-1.55,0.,1.55):                              # dormers
        z, v = H+.42,-L/2+.36
        q.block(t,v+.42,z+.32,.66,.84,.68,'Crépi blanc')
        plat(q,t,v-.012,z+.08,.42,.5,'Molasse claire')
        plat(q,t,v-.022,z+.12,.32,.42,sort.choice(('cool','honey','amber')))
        plat(q,t,v-.03,z+.12,.02,.42,'Boiserie')
        for s_ in (-1,1):
            c = [(t+s_*.45,v-.14,z+.6),(t+s_*.45,v+1.0,z+.6),(t,v+1.1,z+.96),(t,v-.14,z+.96)]
            q.face(c if s_ > 0 else c[::-1],'Tuile 0')
        q.face([(t-.33,v-.01,z+.66),(t+.33,v-.01,z+.66),(t,v-.01,z+.93)],'Crépi blanc')
    for u,v in ((-1.2,.5),(1.3,.5),(.1,1.)):
        q.block(u,v,H+1.45,.32,.5,1.3,'Crépi crème')
        q.block(u,v,H+2.1,.42,.6,.08,'Molasse claire')
        for t in (-.13,.13):
            q.vertical(u,v+t,H+2.12,H+2.34,.07,'a9634a',.05,6)
    # The winter garden: white iron and glass on a low wall.
    X, w, l, h = W/2+1.16,2.3,3.,1.9
    q.block(X,0,.14,w,l,.72,'Molasse claire')
    q.block(X,0,1.16,w-.06,l-.06,1.4,'Verre')
    for i in range(8):
        u = X-w/2+w*i/7
        for s_ in (-1,1):
            q.block(u,s_*l/2,1.16,.05,.05,1.4,'Métro blanc')
    for i in range(1,8):
        q.block(X+w/2,-l/2+l*i/8,1.16,.05,.05,1.4,'Métro blanc')
    for z in (.52,1.4,h):
        q.block(X,0,z,w+.07,l+.07,.055,'Métro blanc')
    for i in range(7):                                     # hipped glass roof
        u0, u1 = X-w/2+w*i/7, X-w/2+w*(i+1)/7
        for s_ in (-1,1):
            t0, t1 = (min(1.,(X+w/2-u)/1.1) for u in (u0,u1))
            c = [(u0,s_*(l/2+.04),h+.03),(u1,s_*(l/2+.04),h+.03),(u1,s_*(l/2)*(1-t1),h+.03+.62*t1),(u0,s_*(l/2)*(1-t0),h+.03+.62*t0)]
            q.face(c if s_ < 0 else c[::-1],'Verre')
            q.tube(c[0],c[3],.02,'Métro blanc',n=3)
    q.face([(X+w/2+.03,-l/2,h+.03),(X+w/2+.03,l/2,h+.03),(X+w/2-1.1,0,h+.65)],'Verre')
    q.tube((X-w/2,0,h+.66),(X+w/2-1.1,0,h+.66),.035,'Métro blanc',n=4)


p = city_parts()
MAISON = Repere(p,-1.,-44.2,1.42,.3)
hermitage(MAISON)
p.draw('Maison de l’Hermitage',0,0,0)
plots.reserve(-.2,-44.4,8.8,8.6,.3,fixed=True)


def sauvabelin(p, x, d, H=7.2):
    """The wooden lookout tower: a ring of round timbers round two winding stairs, a platform and a flat cone."""
    z0 = sol(x,d)
    R = lambda z: 1.22-.36*(z/H)**.8
    n = 20
    lathe(p,x,d,[(z0-.4,1.42),(z0+.14,1.42),(z0+.16,1.3)],'Molasse',20)
    for i in range(n):
        a = tau*i/n
        for j in range(3):
            u, v = H*j/3, H*(j+1)/3
            p.tube((x+R(u)*cos(a),d+R(u)*sin(a),z0+.1+u),(x+R(v)*cos(a),d+R(v)*sin(a),z0+.1+v),.052,'Bois clair',.046,5)
    p.vertical(x,d,z0,z0+H+1.7,.13,'Bois',.1,8)
    for k in (0.,pi):                                      # two flights, one up and one down
        m = 66
        for i in range(m):
            t = i/m
            a, z = k+3.2*tau*t, z0+.2+(H-.1)*t
            r = R(H*t)-.09
            b = a+3.2*tau/m*1.06
            q = [(x+.12*cos(a),d+.12*sin(a)),(x+r*cos(a),d+r*sin(a)),(x+r*cos(b),d+r*sin(b)),(x+.12*cos(b),d+.12*sin(b))]
            p.add([(*c,z) for c in q]+[(*c,z+.07) for c in q],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6)],'Bois' if i%2 else 'Bois clair')
            c = [(x+(r+.05)*cos(w),d+(r+.05)*sin(w),z+o+(H-.1)/m*j) for j,w in ((0,a),(1,b)) for o in (.2,.4)]
            p.tube(c[0],c[2],.022,'Bois sombre',n=3)
            p.tube(c[1],c[3],.026,'Bois sombre',n=3)
    z = z0+H+.12
    lathe(p,x,d,[(z-.26,.86),(z-.1,1.42),(z,1.44),(z+.02,1.42)],'Bois',20)
    for i in range(n):
        a = tau*i/n
        c, s_ = cos(a), sin(a)
        p.tube((x+1.36*c,d+1.36*s_,z),(x+1.36*c,d+1.36*s_,z+(1.5 if i%2 == 0 else .46)),.036 if i%2 == 0 else .022,'Bois clair',n=4)
        b = tau*(i+1)/n
        for o in (.16,.31,.47):
            p.tube((x+1.36*c,d+1.36*s_,z+o),(x+1.36*cos(b),d+1.36*sin(b),z+o),.02,'Bois clair',n=3)
    lathe(p,x,d,[(z+1.44,1.5),(z+1.5,1.66),(z+1.55,1.66),(z+2.05,.5),(z+2.22,.06)],'Bois sombre',20)
    lathe(p,x,d,[(z+2.2,.05),(z+2.5,.012)],'Or',5)
    return z


p = city_parts()
TOUR = -5.8,-38.2
terrasse = sauvabelin(p,*TOUR)
p.draw('Tour de Sauvabelin',0,0,0)
plots.reserve(*TOUR,3.2,3.2,fixed=True)


# --- Garden, orchard and sheep -----------------------------------------------------------
group('19  •  Verger et pré')
surface('Laine','f1ebdc',.95,texture=('d8cfb9',(9.,9.,9.),.02))
surface('Museau','4a3f38',.8)


def boule(q, u, v, w, a, b, c, m, n=8, rows=5):
    """An ellipsoid."""
    vs = [(u,v,w-c)]+[(u+a*sin(pi*j/rows)*cos(tau*i/n),v+b*sin(pi*j/rows)*sin(tau*i/n),w-c*cos(pi*j/rows)) for j in range(1,rows) for i in range(n)]+[(u,v,w+c)]
    fs = [(0,1+(i+1)%n,1+i) for i in range(n)]
    fs += [(1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i) for j in range(rows-2) for i in range(n)]
    fs += [(1+(rows-2)*n+i,1+(rows-2)*n+(i+1)%n,len(vs)-1) for i in range(n)]
    q.add(vs,fs,m)


def mouton(p, x, d, turn, k=1., broute=True):
    q = Repere(p,x,d,sol(x,d),turn,k)
    boule(q,0,0,.4,.42,.23,.23,'Laine',9,6)
    boule(q,-.24,0,.44,.2,.2,.19,'Laine',7,5)
    boule(q,.3,0,.5,.17,.17,.18,'Laine',7,5)
    if broute:
        q.tube((.38,0,.48),(.52,0,.2),.075,'Museau',.06,6)
        boule(q,.55,0,.14,.12,.065,.075,'Museau',6,4)
    else:
        q.tube((.36,0,.54),(.47,0,.72),.08,'Laine',.07,6)
        boule(q,.56,0,.74,.13,.07,.08,'Museau',6,4)
    for s_ in (-1,1):
        w, u = (.2,.48) if broute else (.8,.48)
        q.tube((u,s_*.05,w),(u-.02,s_*.16,w+.0),.03,'Museau',.015,4)
        for t in (-.24,.25):
            q.tube((t,s_*.12,.26),(t+.02,s_*.12,0.),.034,'Museau',n=5)


def barriere(p, points, pas=1.05, premier=True):
    """A wooden field fence with two rails."""
    c = [points[0]]
    for a,b in zip(points,points[1:]):
        c += echelonne(a,b,pas)[1:]
    for i,(x,d) in enumerate(c):
        z = sol(x,d)
        if i or premier:
            p.tube((x,d,z-.1),(x,d,z+.62),.045,'Bois',n=5)
        if i:
            for h in (.27,.5):
                p.tube((*c[i-1],sol(*c[i-1])+h),(x,d,z+h),.03,'Bois clair',n=4)


p = city_parts()
barriere(p,[(5.2,-38.4),(9.,-38.2),(12.2,-38.7),(12.4,-43.8),(18.2,-45.4),(22.,-45.2)])
barriere(p,[(5.2,-38.4),(5.8,-44.6),(4.9,-50.6),(5.2,-56.)],premier=False)
MOUTONS = ((6.7,-42.6,.3,1),(8.6,-43.2,2.8,1),(7.4,-44.9,.1,0),(6.4,-46.7,3.,1),(8.9,-46.1,.5,1),(7.7,-47.9,2.7,1),(6.2,-49.3,.2,1),(8.8,-49.8,3.3,0),(10.8,-46.9,-.4,1),(6.9,-51.6,2.9,1),(9.,-52.6,.3,1),
           (5.9,-53.8,.6,1),(12.4,-46.4,2.8,1),(7.8,-55.2,.1,0),(11.4,-53.4,3.1,1),(16.6,-51.4,.2,1))
for i,(x,d,t,b) in enumerate(MOUTONS):
    mouton(p,x,d,t,1.24 if i%5 else .86,b)
p.draw('Moutons',0,0,0)
p = city_parts()                                          # a farm beside the orchard, with its kitchen garden
maison(Repere(p,15.8,-39.9,1.05,0.,1.72),0,0,0,.22,3.3,2.5,2,mur='Crépi ivoire',toit='Tuile 0',cadre='Molasse claire',volet='3f6256',forme='long',pente=.62,demi=.42,lucarnes=2,souches=2,s=.6)
q = Repere(p,15.8,-39.9,1.05,.22,1.72)
f = Repere(q,0,0,0,1.5*pi)                                 # the gable is boarded
f.face([(-1.25,-1.664,1.22),(1.25,-1.664,1.22),(.58,-1.664,2.03),(-.58,-1.664,2.03)],'Bois')
for u in (-.3,.3):
    plat(f,u,-1.67,1.42,.3,.36,'Boiserie')
    plat(f,u,-1.677,1.45,.24,.3,'honey')
for i in range(4):
    for j in range(3):
        u, v = -1.3+.66*i, -2.05-.3*j
        q.block(u,v,.0,.56,.2,.09,'Terre')
        for k in range(5):
            boule(q,u-.22+.11*k,v,.07,.05,.05,.05,('588038','95b554','40632f','b4c668')[(i+j)%4],6,4)
q.block(1.86,-.2,.16,.36,1.3,.34,'Bois')                   # firewood under the eaves
p.draw('Ferme',0,0,0)
plots.reserve(15.8,-41.6,6.4,7.4,.22,fixed=True)
for x,d,h,ton in ((6.7,-39.9,2.2,fleuri),(9.2,-39.6,2.3,rosé),(11.8,-40.2,2.4,fleuri),(10.7,-42.9,2.4,fleuri),(10.6,-50.6,2.5,rosé),(13.4,-50.2,2.7,fleuri),(18.9,-49.4,2.6,rosé),(9.4,-58.4,2.8,fleuri),(12.9,-57.,2.8,rosé)):
    arbre(x,d,h,1.1,ton,30,11,.8)
    plots.reserve(x,d,1.6,1.6,0.,fixed=True)
bosquet('Orchard canopies',.24)
for x,d,h,l in ((-10.4,-41.2,4.6,1.12),(-13.4,-46.4,5.,1.15),(-13.,-36.4,4.2,1.1),(-16.6,-40.6,4.6,1.1),(-11.6,-52.6,5.2,1.1),(-16.4,-52.,5.2,1.1),(12.6,-34.8,3.8,1.1),(18.8,-36.4,4.4,1.1),(16.6,-54.6,5.2,1.1),(9.8,-35.6,3.4,1.1),(21.6,-45.,4.6,1.1),(24.4,-39.6,4.6,1.1),(22.6,-54.4,5.,1.1),(-20.4,-46.4,4.8,1.1),(-23.,-39.,4.6,1.1)):
    arbre(x,d,h,l,chene if h > 3.6 else hetre,64,12,.72)
    plots.reserve(x,d,1.8,1.8,0.,fixed=True)
bosquet('Summer leaves',.26)


# --- Court, viewpoint and picnics --------------------------------------------------------
def haie(p, points, w, h, m='Buis'):
    """A clipped hedge along a line of the levelled court."""
    for i,((u,v),(u1,v1)) in enumerate(zip(points,points[1:])):
        q = Repere(p,(u+u1)/2,(v+v1)/2,0.,atan2(v1-v,u1-u))
        q.block(0,0,h/2,hypot(u1-u,v1-v)+w-.02*i,w-.012*i,h+.012*i,m)


def parasol(q, u, v, ton, r=.82, h=1.5):
    lathe(q,u,v,[(0.,.15),(.05,.15),(.06,.026),(h,.026)],'Bois',6)
    for i in range(8):
        a, b = i*pi/4, (i+1)*pi/4
        q.face([(u+r*cos(a),v+r*sin(a),h-.22),(u+r*cos(b),v+r*sin(b),h-.22),(u,v,h+.1)],ton if i%2 else 'Toile')
        q.face([(u+r*cos(b),v+r*sin(b),h-.23),(u+r*cos(a),v+r*sin(a),h-.23),(u,v,h+.085)],ton)


def table(q, u, v, n=4):
    q.vertical(u,v,.0,.42,.03,'Fer',n=5)
    q.vertical(u,v,.42,.46,.27,'Boiserie',n=10)
    for i in range(n):
        a = i*tau/n+.5
        x, y = u+.46*cos(a), v+.46*sin(a)
        q.block(x,y,.13,.17,.17,.26,'Bois clair')
        r = Repere(q,x+.09*cos(a),y+.09*sin(a),0.,a)
        r.block(0,0,.4,.03,.18,.3,'Bois clair')


def assis(q, u, v, ton, peau, face_, k=1.):
    """Somebody sitting on the ground, the legs towards face_."""
    r = Repere(q,u,v,0.,face_,k)
    for t in (-.07,.07):
        r.tube((.02,t,.07),(.42,t*1.4,.05),.05,'293445' if ton != '2f62a8' else 'a08c6a',.035,5)
    lathe(r,0,0,[(0.,.13),(.12,.14),(.36,.115),(.42,.05)],ton,8)
    for t in (-1,1):
        r.tube((0,t*.12,.36),(.2,t*.13,.18),.032,ton,.026,4)
    lathe(r,.01,0,[(.42,.04),(.47,.075),(.55,.07),(.6,.02)],peau,8)
    lathe(r,-.01,0,[(.51,.082),(.58,.075),(.63,.02)],('5a3b28','2f2622','c79a5e','8a5a3a')[int(100*k*(u+9))%4],8)


def pique_nique(p, x, d, turn, tons, n):
    """A checked cloth with a basket and people round it."""
    q = Repere(p,x,d,sol(x,d)+.01,turn)
    for i in range(8):
        for j in range(6):
            q.block((i-3.5)*.21,(j-2.5)*.21,.012,.21,.21,.024,tons[(i+j)%2])
    q.block(.3,.14,.13,.36,.24,.2,'Bois clair')
    q.tube((.14,.14,.23),(.3,.14,.4),.018,'Bois',n=4)
    q.tube((.3,.14,.4),(.46,.14,.23),.018,'Bois',n=4)
    lathe(q,-.24,.1,[(.024,.04),(.2,.04),(.26,.016),(.32,.016)],'2c6140',7)
    lathe(q,-.05,-.22,[(.024,.13),(.04,.14)],'Boiserie',10)
    lathe(q,-.05,-.22,[(.04,.08),(.1,.09),(.13,.03)],'d9a441',8)
    for i in range(n):
        t = tau*(i+.25)/n
        assis(q,1.12*cos(t),.92*sin(t),HABITS[(3*i+round(x*7))%len(HABITS)],('ebad87','c1845a','ebad87','a36643')[(i+round(d))%4],t+pi+.25*sin(3*i),sort.uniform(.98,1.16))


HABITS = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
p = city_parts()
q = Repere(p,-1.,-44.2,1.455,.3)
AVANT = [(-3.5,-2.),(-3.5,-3.4),(-2.9,-4.3),(-1.5,-4.75),(1.5,-4.75),(2.9,-4.3),(3.5,-3.4),(3.5,-2.)]
q.face([(u,v,.0) for u,v in AVANT],'Gravier')
q.vertical(0,-3.6,-.02,.11,.74,'Molasse claire',n=20)
q.vertical(0,-3.6,.1,.17,.64,'Terre',n=20)
lathe(q,0,-3.6,[(.16,.12),(.42,.09),(.44,.3),(.52,.34),(.55,.1)],'Molasse claire',14)
haie(q,AVANT[1:4],.17,.3)
haie(q,AVANT[4:7],.17,.3)
for u,v in ((-.95,-2.36),(.95,-2.36),(-2.5,-2.3),(2.5,-2.3)):    # orange trees in tubs
    q.block(u,v,.17,.36,.36,.34,'Persienne')
    q.vertical(u,v,.3,.72,.03,'Bois',n=5)
for u,v,ton in ((-2.3,-3.35,'d9a441'),(2.3,-3.35,'d9a441')):
    table(q,u,v)
    parasol(q,u,v,ton)
p.draw('Cour',0,0,0)


def peintre(p, x, d, turn, k=1.):
    """A painter before the view, with a picture of it on the easel."""
    q = Repere(p,x,d,sol(x,d),turn,k)
    for s_ in (-1,1):
        q.tube((s_*.1,0,0),(s_*.07,0,.48),.06,'4a595f',.07,6)
    lathe(q,0,0,[(.42,.19),(.6,.17),(.82,.17),(.9,.08)],'3f6a8f',10)
    q.tube((-.17,.0,.84),(-.26,.22,.66),.05,'3f6a8f',.04,5)
    q.tube((.17,.0,.84),(.34,.3,.88),.05,'3f6a8f',.035,5)
    q.tube((.34,.3,.88),(.42,.44,.92),.013,'Bois',n=3)
    lathe(q,0,0,[(.88,.05),(.94,.09),(1.04,.09),(1.09,.04)],'ebad87',8)
    lathe(q,0,0,[(1.02,.2),(1.04,.21),(1.06,.11),(1.14,.095),(1.15,.02)],'d8c08a',12)
    q.vertical(-.3,.26,.62,.645,.13,'Bois clair',n=10)
    for a,b in ((-.24,.44),(.24,.44)):
        q.tube((.52+a,b,0.),(.52+a*.2,.62,1.36),.024,'Bois',n=4)
    q.tube((.52,1.0,0.),(.52,.62,1.3),.024,'Bois',n=4)
    q.block(.52,.55,.6,.66,.1,.04,'Bois')
    for z0,z1,m in ((.62,1.12,'Toile'),(.93,1.1,'9cc3df'),(.86,.93,'8a93a8'),(.77,.86,'4c86ad'),(.64,.77,'86a553')):
        plat(q,.52,.53 if m == 'Toile' else .522,z0,.62 if m == 'Toile' else .57,z1-z0,m)
    q.face([(.21,.55,.62),(.21,.55,1.12),(.83,.55,1.12),(.83,.55,.62)],'Toile')
    plat(q,.44,.514,.72,.05,.24,'b89a68')                  # the cathedral in the picture
    q.face([(.41,.513,.95),(.47,.513,.95),(.44,.513,1.04)],'7d553f')
    q.block(-.62,.1,.12,.44,.3,.22,'Bois')


def grand_banc(p, x, d, turn):
    q = Repere(p,x,d,sol(x,d)+.02,turn)
    for j in range(3):
        q.block(0,-.12+.12*j,.32,1.5,.1,.04,'Persienne')
    for j in range(2):
        q.block(0,.18+.03*j,.5+.15*j,1.5,.03,.11,'Persienne')
    for u in (-.6,.6):
        q.block(u,0,.15,.07,.34,.3,'Fonte')
        q.tube((u,.16,.3),(u,.24,.74),.03,'Fonte',n=4)


p = city_parts()
x, d = 3.4,-33.2                                          # the viewpoint
z = sol(x,d)
p.vertical(x,d,z-.5,z+.07,1.55,'Gravier',n=24)
for i in range(13):                                       # railing on the side of the town
    a = pi*i/12
    p.tube((x+1.5*cos(a),d+1.5*sin(a),z+.05),(x+1.5*cos(a),d+1.5*sin(a),z+.62),.034,'Fonte',n=4)
    if i < 12:
        b = pi*(i+1)/12
        for h in (.34,.62):
            p.tube((x+1.5*cos(a),d+1.5*sin(a),z+h),(x+1.5*cos(b),d+1.5*sin(b),z+h),.026,'Fonte',n=4)
lathe(p,x,d+.7,[(z+.06,.2),(z+.5,.14),(z+.52,.36),(z+.6,.36)],'Molasse claire',12)
grand_banc(p,.9,-34.8,.12)
grand_banc(p,-2.6,-35.4,-.1)
peintre(p,3.75,-48.3,-.14,1.16)
p.draw('Belvédère et peintre',0,0,0)
plots.reserve(3.4,-33.2,3.6,3.4,fixed=True)
plots.reserve(4.,-47.9,2.2,2.,fixed=True)
p = city_parts()
for x,d,t,tons,n in ((-4.7,-50.8,.35,('b8281f','f4f1ea'),4),(2.9,-51.7,-.2,('2f62a8','f4f1ea'),3),(-8.2,-54.6,.1,('d9a441','f4f1ea'),4),(-2.6,-58.,-.3,('2c6140','f4f1ea'),4)):
    pique_nique(p,x,d,t,tons,n)
    plots.reserve(x,d,3.4,3.2,t,fixed=True)
p.draw('Pique-niques',0,0,0)
for u,v in ((-.95,-2.36),(.95,-2.36),(-2.5,-2.3),(2.5,-2.3)):
    x, d, z = Repere(city_parts(),-1.,-44.2,1.455,.3).point(u,v,.86)
    rameau(xyz(x,d,z),.3,.27,(1,2,2,3,3),26,.55)
for k in range(5):                                         # climbing roses on the front and the garden end
    x, d, z = Repere(city_parts(),-1.,-44.2,1.42,.3).point((-2.62,-1.42,1.42,2.62,2.62)[k],-2.16,(.7,.5,.5,.7,1.7)[k])
    rameau(xyz(x,d,z),.3,.52,(1,2,3,10,9),20,.5)
for x in (-15.,-13.2,-12.4,-10.4,-9.3,-8.7,8.6,9.6,10.4,12.4,13.2,14.6,16.8,17.6,-17.4,-18.6):      # shrubs along the edge of the park
    d = float(bord(x))-vert.uniform(.6,2.2)
    for _ in range(3):
        a, b = x+vert.gauss(0,.42), d+vert.gauss(0,.35)
        rameau(xyz(a,b,sol(a,b)+.28),vert.uniform(.4,.6),vert.uniform(.36,.52),vert.choice(((0,1,2,3,3),(1,2,3,4,11),(1,2,3,8,8))),24,.6)
bosquet('Summer leaves • arbustes',.2)

# Flowers in the meadow and in the round bed.
fleurs = Batch([foliage('Fleur '+h,h) for h in ('f3c73a','fbf8ee','8f6bb8','e0556a','f2a8b8','5f8a3a')])
semis = Random(1984)


def fleur(x, d, z, r, ton, h=.16):
    a, c = semis.uniform(0.,pi), xyz(x,d,z+h)
    u, v = xyz(1.,0.,semis.uniform(-.2,.2))*r, xyz(0.,.72,.62)*r      # five petals, turned a little towards us
    fleurs.face([c+(u*cos(a+pi*i/5)+v*sin(a+pi*i/5))*(1. if i%2 else .5) for i in range(10)],ton)


ILOTS = [(semis.uniform(-19.,19.),semis.uniform(-66.,-32.5),semis.uniform(.7,1.7),semis.choice((0,0,1,1,1,2,4))) for _ in range(76)]
for x,d,r,ton in ILOTS:
    for _ in range(round(24*r)):
        a, b = x+semis.gauss(0,r), d+semis.gauss(0,.8*r)
        if plots.fits(a,b,.15,.15,0.) and b < bord(a)-.4:
            fleur(a,b,sol(a,b),semis.uniform(.06,.09),ton if semis.random() < .85 else 1)
q = Repere(city_parts(),-1.,-44.2,1.455,.3)
for i in range(150):
    a, r = semis.uniform(0,tau), .62*sqrt(semis.random())
    x, d, z = q.point(r*cos(a),-3.6+r*sin(a),.17)
    fleur(x,d,z,semis.uniform(.05,.085),semis.choice((3,3,4,1,0)) if r > .3 else 3,semis.uniform(.05,.16))
for i in range(60):
    a, r = semis.uniform(0,tau), .32*sqrt(semis.random())
    x, d, z = q.point(r*cos(a),-3.6+r*sin(a),.53)
    fleur(x,d,z,semis.uniform(.05,.08),semis.choice((3,4,1)),semis.uniform(.02,.2))
ob = fleurs.flush('Terrace flowers • pré')
ob['breeze'] = .16
herbes = Batch([foliage('Herbe '+h,h) for h in ('5d8a34','76a041','8fb350','a9c265')])
for i in range(2600):
    x, d = semis.uniform(-17.,17.), semis.uniform(-70.,-31.)
    if d > bord(x)-.4 or not plots.fits(x,d,.3,.3,0.):
        continue
    z = sol(x,d)
    for k in range(3):
        a, h = semis.uniform(0,tau), semis.uniform(.1,.24)
        c = xyz(x+.07*cos(a),d+.07*sin(a),z)
        herbes.leaf(c,xyz(x+.2*cos(a),d+.2*sin(a),z+h),.022,semis.uniform(0,pi),semis.randrange(4),.03)
herbes.flush('Ground cover • pré')


# --- People and light --------------------------------------------------------------------
group('20  •  Passants et lumières')
pas_ = Random(1803)
monde = [(x,d,sol(x,d),n) for x,d,n in ((3.,-33.9,2),(4.4,-33.4,1),(3.9,-32.4,2),(1.6,-36.,1),(4.5,-40.6,2),(2.9,-46.,1),(1.1,-49.6,2),(.7,-46.9,2),(-2.8,-46.6,1),(-5.4,-46.4,2),(-6.5,-41.4,3),(1.9,-61.4,2),(-4.3,-54.6,2),(-3.4,-36.,2),(-9.,-49.4,2),(3.4,-57.4,1))]
strollers('Promeneurs du parc',5,monde,HABITS,.92,ground=lambda x,d,z: sol(x,d)+.055)
strollers('Visiteurs de la tour',6,[(TOUR[0]+.9*cos(a),TOUR[1]+.9*sin(a),terrasse,1) for a in (-2.6,-1.9,-1.1,-.4,.9)],HABITS,.84)
monde = []
for n,x0,x1,d0,d1 in ((16,-5.6,8.4,-3.4,-2.4),(6,8.3,9.6,-4.,8.),(7,-1.5,-.7,-13.,-5.),(9,16.8,22.6,-8.4,.4),(8,-7.4,-2.,-7.3,-6.7),(5,1.,6.4,-6.4,-5.9)):
    for _ in range(n):
        x, d = pas_.uniform(x0,x1), pas_.uniform(d0,d1)
        monde.append((x,d,sol(x,d),pas_.choice((1,2,2,3))))
for i in range(2,len(MONTEE)-2,4):
    (a,b,_), (c,e,_) = MONTEE[i-1], MONTEE[i+1]
    n = hypot(c-a,e-b)
    x, d = MONTEE[i][0]-(e-b)/n*1.25, MONTEE[i][1]+(c-a)/n*1.25
    if pas_.random() < .7:
        monde.append((x,d,sol(x,d)+.05,pas_.choice((1,2))))
strollers('Lausannois',9,monde,HABITS,.4,ground=lambda x,d,z: sol(x,d)+.075)


def lanterne(p, x, d, z, h=1.25):
    """A cast-iron post with a glazed lantern."""
    lathe(p,x,d,[(z,.08),(z+.08,.075),(z+.14,.036),(z+h-.22,.026)],'Fonte',6)
    lathe(p,x,d,[(z+h-.22,.055),(z+h-.2,.06),(z+h,.1)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h,.12),(z+h+.03,.115),(z+h+.12,.03),(z+h+.18,.01)],'Fonte',6)


shader = surface('Verre de lanterne','f5e2bd',.35).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffc06a')
for frame,phase in moments:
    key(shader.inputs['Emission Strength'],'default_value',dict(night=5.,dusk=3.4,evening=1.,dawn=.8).get(phase,0.),frame)
p, feux = city_parts(), []
for i in range(3,len(MONTEE)-1,5):                         # along the road
    (a,b,_), (c,e,_) = MONTEE[i-1], MONTEE[i+1]
    n = hypot(c-a,e-b)
    x, d = MONTEE[i][0]-(e-b)/n*1.12, MONTEE[i][1]+(c-a)/n*1.12
    if abs(x) < 23.:
        feux.append((x,d,sol(x,d)+.05,1.25,42.))
for x,d in ((-1.75,-9.8),(-1.6,-5.6),(-3.6,-2.9),(5.4,-3.),(8.6,-5.),(8.6,.4),(8.6,5.),(17.2,-6.6),(17.4,-2.2),(23.2,-6.),(-14.2,-8.9),(-18.,-9.),(-15.2,-15.2),(-20.,-14.8),(-15.,-3.),(-19.6,-2.7)):
    feux.append((x,d,sol(x,d)+.03,1.25,36.))
for x,d in ((2.55,-47.6),(-4.15,-47.7),(4.95,-39.),(1.9,-53.6),(-7.3,-42.6),(3.,-61.)):
    feux.append((x,d,sol(x,d)+.03,1.75,46.))
for x,d,z,h,w in feux:
    lanterne(p,x,d,z,h)
p.draw('Lanternes',0,0,0)
for x,d,z,h,w in feux:
    lamp('Rue • lanterne',xyz(x,d-.02,z+h+.04),w,.1,'ffc47c')
for x,d,z,w,cible in ((-4.6,-3.4,.5,190.,(-3.2,1.2,3.)),(1.4,-3.6,.5,170.,(0.,-.6,4.2)),(5.2,-3.4,.5,170.,(4.2,1.,3.)),(8.1,-2.6,.4,150.,(7.,1.8,4.8)),
                      (-2.,-1.2,4.4,170.,(0.,1.7,8.6)),(2.2,-1.2,4.4,150.,(.2,1.7,8.2)),(5.4,-.6,4.4,150.,(7.,2.6,7.6))):
    lamp('Cathédrale • projecteur',xyz(x,d,z),w,.6,'ffd9a8',xyz(*cible))
for x in (1.7,4.):
    lamp('Château • projecteur',xyz(x,-13.,-1.72),46.,.6,'ffd9a8',xyz(2.8,-9.6,2.6))
lamp('Rumine • projecteur',xyz(18.2,-4.4,-3.8),130.,.5,'ffd9a8',xyz(16.8,1.,-1.6))
for u in (-1.7,1.7):
    lamp('Maison • façade',xyz(*MAISON.point(u,-4.5,.5)),64.,.4,'ffd3a0',xyz(*MAISON.point(.7*u,-2.,2.2)))
lamp('Maison • jardin d’hiver',xyz(*MAISON.point(3.95,0.,1.7)),40.,.3,'ffd09a')
lamp('Tour • projecteur',xyz(TOUR[0]+1.9,TOUR[1]-2.6,1.3),130.,.5,'ffcf96',xyz(TOUR[0],TOUR[1],5.6))
for x,d in ((-11.,12.4),(-15.8,12.4)):
    lamp('Pont Bessières • lueur',xyz(x,d-1.6,-3.4),46.,.4,'ffcf96')
