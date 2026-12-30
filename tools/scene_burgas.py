"""Burgas. The salt pans of Lake Atanasovsko from above their northern dykes, looking south over the town to the bay (bearing 178 degrees).

West is on the right, with the evening sun. From left to right by compass: Sozopol on its cape (121 degrees), the island of St Anastasia (131), the
Bakarlaka (141), the pier (166), the cathedral (188), the station (189), Meden Rudnik (215) and Lake Burgas (254). The frame holds some sixty degrees.
Liberties: the capes and the island are pulled in from the left and the lake from the right, all in their true order, the port between the pier and the
cathedral. The cathedral stands closer than it does, with the station beside it instead of behind. It is turned some forty degrees, so that its west
front with the two towers looks at the viewer from the right, where it belongs. The big heaps of salt, the shed, the belt and the visitors' hut stand
together where one can see them. From memory, because no source was found: size, number and colours of the basins, the little train, the plan and the
colours of the cathedral and the station, the heights of the blocks and the outline of the hills.
"""
from math import atan, atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh
import numpy as np

from city_kit import city_bond, city_pantiles, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 15., 4.4
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
horizont, kraj, ravno = .398, 100., 18.       # where the bay ends in the frame, how far it is modelled, and how far the pans lie level


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Пръст','b99b76','93754f'), ('Пръст солена','e0d0ba','bfa88b'), ('Насип','a99880','857258'), ('Дъска','ac8c68','7f6446'), ('Дъска стара','8d7a68','65564b'), ('Дъска светла','c9a97f','a08059'),
        ('Дъска солена','d3c5b2','a8957e'), ('Кол','6d5745','493a30'), ('Кал','4c4644','353133'), ('Чакъл','c5b8a2','a09078'), ('Асфалт','7d7b78','626160'), ('Плочи','d2c6b1','aea18b'),
        ('Бетон','cbc6bb','9f998f'), ('Камък','ead8b4','cdb286'), ('Камък светъл','f4ecda','d8c9ab'), ('Цокъл','b3a68f','8d7f69'), ('Мазилка жълта','f1d28f','d3ab62'), ('Мазилка бяла','f6f1e6','dad1c1'),
        ('Мазилка крем','efdfc0','cfb98f'), ('Мазилка праскова','ebbf98','c99970'), ('Мазилка зелена','cfd8bd','a8b494'), ('Мазилка синя','c3d5dd','9ab0bc'), ('Мазилка тухлена','cf8a68','a9674a'), ('Панел','d8d3c8','aca79c'),
        ('Тухла','b86c4e','8a4931'), ('Кора на дърво','75604c','4d3e30'), ('Слама','d2b47c','a5864f'), ('Скала','a99c8b','776b5e'), ('Мушама','8e9299','6c7077')):
    surface(name,tone,.82,texture=(shade,(2.5,2.8,3.1),.011))
for name,tone,shade in (('Керемиди','c4633f','8f4330'), ('Керемиди стари','a9583e','7b3b2c'), ('Керемиди светли','d58258','aa5938')):
    city_pantiles(name,tone,shade,rib=.12,course=.09)
city_paving(material('Плочи'),.5,.5,radians(12.))
city_bond(material('Камък'),True,course=.13)
surface('Сол розова','f6e2df',.6,texture=('dfb9bb',(3.,3.,3.),.03))
for name,tone in (
        ('Бяло','fbf8f0'), ('Червено','c93a2e'), ('Синьо','2e6ca8'), ('Светлосиньо','7bb4d4'), ('Тъмносиньо','23395c'), ('Зелено','3c7d58'), ('Тъмнозелено','2c5040'), ('Жълто','efbd42'), ('Оранжево','e57a34'),
        ('Черно','27272b'), ('Сиво','9a9b9c'), ('Тъмносиво','55585e'), ('Кожа','dca27a'), ('Кожа тъмна','a87250'), ('Коса','392a22'), ('Коса светла','a58153'), ('Сламена шапка','e8cf95'), ('Гума','2a2a2e'),
        ('Врата','6b4632'), ('Сянка','3c342f'), ('Въже','cdb78e'), ('Перо бяло','fbfaf6'), ('Перо сиво','aab1b8'), ('Перо черно','2c2a2e'), ('Човка','e79a45'), ('Розово','dd7f98'), ('Лила','9b8cc0'), ('Тюркоаз','46aeb0'),
        ('Ръжда','9c5638'), ('Кран','d9852f'), ('Кран син','3f6f98')):
    surface(name,tone,.55)
surface('Кал лъскава','575050',.3,texture=('3d3839',(2.,2.,2.),.006))
surface('Тръстиков покрив','a98a5c',.95,texture=('6f5838',(9.,9.,2.2),.03))
surface('Желязо','2f3437',.42,.4)
surface('Релса','8b8178',.36,.6,('6b5648',(3.,3.,3.),.002))
surface('Стомана','aab2b5',.36,.5)
surface('Ламарина','c1c7c8',.42,.35,('959da0',(2.,2.,2.),.004))
surface('Купол','8fa39a',.42,.35,('677c75',(2.4,2.4,1.2),.004))
surface('Злато','d9a63f',.3,.7)
surface('Лампа','ffd490',.32,glow=6.)
surface('Бяла светлина','fff0cf',.3,glow=8.)
surface('Червена светлина','ff3b2c',.32,glow=6.)
surface('Зелена светлина','38e59b',.32,glow=6.)
surface('Циферблат','fff6e2',.4,glow=1.6)

stykla = []
for i,(base,shade,tint,gain) in enumerate((
        ('5a768c','34475b','986549',.02), ('66747f','363e4b','c78747',.05), ('4c6277','2d3444','ffc065',.6),
        ('4b4b4f','242329','ffbe73',1.6), ('594c44','2c2328','ef9340',1.2), ('666060','2e2b34','ffd291',2.))):
    stykla.append('Прозорец %d'%i)
    bs = surface(stykla[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.5,day=.02,evening=.5,dusk=.95,night=1.05)[phase]*gain,frame)

for family,tones in (
        ('Липа',('2f4e2d','406235','54783d','6c9046','86a653','a2bb62','bfce7a')),
        ('Бор',('24412d','325436','42693c','567c43','6d914c','87a659','a3b86b')),
        ('Тръстика',('5f6d3a','76823f','8f964c','a9a659','c0b26a','d2c283','e3d6a2')),
        ('Плюмаж',('8d7358','a58a69','bca27d','cfb893','dfccab','eadcc1','f3ead6')),
        ('Солянка',('7e3f3c','9c4e44','b5604d','c67a58','a9834e','8f8f50','b3a663'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def styklo(rng, warm=False):
    return stykla[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Scale, levels and lines -----------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


_ds = np.arange(-90.,130.,.25)
_pada = lens.recede(10.,-.5,kraj,horizont)
_more = np.array([_pada(float(d)) for d in _ds])


def more(d):
    """Level of the bay at a depth. It falls away towards the horizon."""
    return np.interp(d,_ds,_more) if np.ndim(d) else float(np.interp(d,_ds,_more))


def susha(d):
    """Level of the land. The pans lie flat, the town falls away with the bay and stands a little above it."""
    over = np.interp(d,(ravno,24.,30.,38.,48.,62.,kraj),(-more(ravno),.86,.66,.46,.34,.25,.12))
    z = np.where(np.asarray(d) <= ravno,0.,more(d)+over)
    return z if np.ndim(d) else float(z)


def mqrka(d):
    """Metres of the model for a real metre at a depth. Things shrink faster than the lens would have them."""
    return float(np.interp(d,(-60.,-20.,0.,10.,19.,23.,27.,34.,45.,60.,80.,100.),(.5,.42,.36,.325,.27,.18,.14,.12,.1,.085,.07,.06)))


class Metri(Frame):
    """A frame laid out in real metres, each k metres of the model."""
    def __init__(self, name, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__(name,x,d,z,turn)
        self.k = k
        self.x, self.d, self.z = self.x*k, self.d*k, self.z*k

    def p(self, x, d, z):
        return super().p(float(x),float(d),float(z))

    def child(self, x=0., d=0., z=0., turn=0., name=None, k=1.):
        other = super().child(x,d,z,turn,name)
        other.__class__ = Metri
        other.x, other.d, other.z, other.k = other.x*k, other.d*k, other.z*k, self.k*k
        return other

    def tube(self, a, b, radius, mat, end=None, n=7):
        p, q = self.p(*a), self.p(*b)
        along = (q-p).normalized()
        side = along.cross(self.d if abs(along.dot(self.z)) > .72*self.k else self.z).normalized()
        other = along.cross(side)
        v = [base+(cos(2*pi*i/n)*side+sin(2*pi*i/n)*other)*w*self.k for base,w in ((p,radius),(q,radius if end is None else end)) for i in range(n)]
        self.parts.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)

    def beam(self, a, b, width, depth, mat):
        super().beam(a,b,width*self.k,depth,mat)


def na(name, x, d, turn=0., lift=0., k=None, ground=None):
    """A frame in real metres on the ground at a depth."""
    return Metri(name,x,d,(susha if ground is None else ground)(d)+lift,turn,mqrka(d) if k is None else k)


def kym(f, points):
    """The points of a face, turned so that it looks at the camera."""
    a, b, c = (f.p(*p) for p in points[:3])
    return points if (b-a).cross(c-a).dot(xyz(0.,-1.,.27)) > 0. else points[::-1]


def vidim(f):
    """True if the front of a frame can be seen from the camera."""
    return -f.d.normalized().dot(xyz(0.,1.,0.)) < .06


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def loft(f, rings, mat, lid=True):
    """Join rings of points, given from the bottom up and counterclockwise."""
    n = len(rings[0])
    f.shape([p for r in rings for p in r],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]
            +([tuple(range(n*len(rings)-n,n*len(rings)))] if lid else []),mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    loft(f,[[(x+r*cos(phase+2*pi*i/n),d+r*sin(phase+2*pi*i/n),z) for i in range(n)] for z,r in levels],mat,lid)


def pokriv(f, w, l, eave, rise, mat, wall, over=.12):
    """A gabled roof over a house w wide along the ridge and l deep from d=0, with its gable walls."""
    a, o = .5*l+over, over*rise/(.5*l)
    for s in (-1,1):
        quad = [(-.5*w-over,.5*l+s*a,eave-o),(.5*w+over,.5*l+s*a,eave-o),(.5*w+over,.5*l,eave+rise),(-.5*w-over,.5*l,eave+rise)]
        f.shape([(x,d,z+t) for t in (0.,.07) for x,d,z in (quad if s < 0 else quad[::-1])],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    for s in (-1,1):
        tri = [(s*.5*w,0.,eave-.01),(s*.5*w,l,eave-.01),(s*.5*w,.5*l,eave+rise-.02)]
        f.face(tri if s > 0 else tri[::-1],wall)


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def liniq(*points):
    """x of a smooth line as a function of the depth."""
    c = np.array([p[:2] for p in curve(points,.2)])
    return lambda d: np.interp(d,c[:,1],c[:,0]) if np.ndim(d) else float(np.interp(d,c[:,1],c[:,0]))


bqlo = liniq((-26.4,-72.),(-23.2,-45.),(-20.8,-25.),(-18.5,-10.),(-16.4,0.),(-14.2,8.),(-12.,15.),(-9.9,21.),(-7.9,26.5),(-6.,31.),(-4.6,35.),(-3.3,39.),(-2.2,43.),(-1.2,47.))      # the waterline
pyt = liniq((-18.8,-72.),(-15.9,-45.),(-13.6,-25.),(-11.7,-10.),(-10.3,0.),(-9.1,8.),(-7.9,14.),(-6.4,19.),(-4.2,24.),(-1.8,30.),(.8,37.))                                             # the coastal road
sreda = liniq((-3.4,-72.),(-1.2,-50.),(.9,-35.),(2.5,-20.),(2.9,-10.),(2.5,-2.),(1.2,4.),(-.4,8.6),(-1.3,11.6),(-1.4,14.5),(-1.1,20.))                                             # the dyke that carries the narrow-gauge line
blato = liniq((15.2,-72.),(13.6,-50.),(12.6,-25.),(11.7,-10.),(10.7,0.),(9.6,8.),(8.8,14.),(8.3,20.))                                                                              # where the pans end in the marsh


def _merki(d):
    return np.interp(d,(-60.,-20.,0.,10.,19.,23.,27.),(.5,.42,.36,.325,.27,.18,.14))


def lqv(d):
    """The inner bank of the canal, beside the road."""
    return pyt(d)+8.6*_merki(d)


# --- The pans --------------------------------------------------------------------------------

dqlove = (0.,.34,.68,1.), (0.,.3,.62,1.)
shirini = 1.5, 1.2, 1.1, 2.9, 1.2, 1.1, 1.7                            # of the long dykes, in real metres
klin, voda = .2, -.11                                                   # slant of the cross dykes, level of the brine

# Depths of the cross dykes from the viewer to the town, and what lies between them:
# r pink, R pale pink, m raspberry, v violet, V dark violet, o rust, O orange, t turquoise, T pale turquoise, z greenish, k crust of salt, h harvest, b mud.
ivici = (((-70.,-57.,-43.,-36.5,-24.5,-17.5,-12.8,-3.6,.6,7.4,11.2),'tOzoTtrTtR'),
         ((-70.,-61.,-47.5,-34.,-29.,-19.5,-13.6,-9.4,-1.2,3.2,8.4,11.2),'orTvmOrtvTr'),
         ((-70.,-55.,-46.5,-33.,-25.5,-16.8,-12.,-4.4,.6,4.8,8.6,11.2),'rVRmokrhkRk'),
         ((-70.,-59.,-44.5,-38.,-27.5,-21.5,-13.4,-5.6,-.4,5.8,9.6,14.2),'mrvRkrmhrvR'),
         ((-70.,-58.,-51.5,-38.,-31.,-22.,-17.4,-8.4,-3.,3.,9.6,13.,18.2),'vortRvrobmvt'),
         ((-70.,-57.,-48.,-35.,-29.5,-18.6,-13.8,-4.4,1.,7.6,11.2,18.2),'Tozvrtotrtz'))
cvetove = dict(r='cd6f7a', R='e09f98', m='ae4463', v='9574a6', V='72578a', o='b25636', O='cc8452', t='82bfb1', T='aed2c3', z='8fa77b')
sysedi = dict(r='Rmo', R='rTO', m='roV', v='Vrt', V='vm', o='Omr', O='oRz', t='Tzv', T='tRz', z='tOT')      # what a basin shades into


def granica(i, d):
    """x of long dyke i at a depth."""
    if i <= 3:
        a = lqv(d)
        return a+(sreda(d)-a)*dqlove[0][i]
    a = sreda(d)
    return a+(blato(d)-a)*dqlove[1][i-3]


def mqsto(i, q, line):
    """The point a share q of the way across strip i on a cross line."""
    d = np.asarray(line,float)+0.*np.asarray(q,float)
    for _ in range(9):
        a, b = granica(i,d), granica(i+1,d)
        x = a+(b-a)*q
        d = line-klin*(x-1.)
    return x, d


def luga():
    """Brine at rest: every basin has a tone of its own, clouded by what lives in it, with a crust of salt along the rim."""
    g = bd._Graph(surface('Seine','d98c9a',.1))
    bs = g.bs
    tone, rim = (g.node('Attribute',attribute_name=label).outputs[out] for label,out in (('Тон','Color'),('Ръб','Fac')))
    place = g.node('NewGeometry').outputs['Position']
    x, d = (g.node('VectorMath',place,tuple(xyz(*axis)),operation='DOT_PRODUCT').outputs['Value'] for axis in ((1.,0.,0.),(0.,1.,0.)))
    def grain(a, b, detail=3., seed=0.):
        at = g.node('CombineXYZ',g.math('MULTIPLY',x,a),g.math('MULTIPLY',d,b),seed).outputs[0]
        return g.node('TexNoise',at,None,1.,detail,.55).outputs[0]
    cloud = g.node('MapRange',grain(.34,.3,3.4),.3,.7).outputs[0]
    lane = g.node('MapRange',grain(.3,1.7,2.6,4.),.52,.74).outputs[0]
    deep = g.blend(.85,tone,color('c9705f'),'MULTIPLY')
    out = g.blend(g.math('MULTIPLY',cloud,.42),tone,deep)
    out = g.blend(g.math('MULTIPLY',lane,.24),out,color('f3d2cd'))
    # The crust: a white rim that breaks up into plates, and a broader blush of shallow brine inside it.
    ragged = g.math('ADD',rim,g.math('MULTIPLY',g.math('SUBTRACT',grain(1.7,1.7,4.,9.),.5),2.4))
    ragged = g.math('ADD',ragged,g.math('MULTIPLY',g.math('SUBTRACT',grain(.42,.42,2.,13.),.5),4.4))
    shallow = g.node('MapRange',ragged,2.6,.3).outputs[0]
    crust = g.node('MapRange',ragged,.5,.12).outputs[0]
    flecks = g.node('MapRange',grain(4.,4.,3.,21.),.4,.62).outputs[0]
    out = g.blend(g.math('MULTIPLY',shallow,.34),out,color('e9c1b3'))
    out = g.blend(g.math('MULTIPLY',crust,.86),out,g.blend(flecks,color('e3cfc2'),color('fbf3ec')))
    g.set(bs.inputs['Base Color'],out)
    g.set(bs.inputs['Roughness'],g.math('MULTIPLY_ADD',crust,.6,.08))
    bs.inputs['Specular IOR Level'].default_value = .42
    ripple = g.node('Bump')
    for socket in ripple.inputs:
        if socket.name in ('Height','Distance','Strength'):
            g.set(socket,dict(Height=grain(2.2,7.,2.,2.),Distance=.012,Strength=.22)[socket.name])
    g.set(bs.inputs['Normal'],ripple.outputs[0])
    # What the brine mirrors of the low sky, more of it under the sun. At night a little of its own colour stays.
    path = g.node('MixRGB',None,g.node('Attribute',attribute_name='Залез').outputs['Fac'],g.node('Attribute',attribute_name='Изгрев').outputs['Fac'])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
    glow = g.node('MixRGB',None,out,color('ffc48c'))
    own = g.daily(dict(night=.05,dawn=.05,day=0.,evening=.03,dusk=.09))
    sun = g.math('MULTIPLY',path.outputs[0],g.daily(dict(night=0.,dawn=.35,day=0.,evening=.6,dusk=.08)))
    sun = g.math('MULTIPLY',sun,g.node('MapRange',grain(.9,3.4,2.,6.),.34,.62).outputs[0])
    total = g.math('ADD',own,sun)
    g.set(glow.inputs[0],g.math('DIVIDE',sun,g.math('MAXIMUM',total,.0001)))
    g.set(bs.inputs['Emission Color'],glow.outputs[0])
    g.set(bs.inputs['Emission Strength'],total)


def pytqka(X, D, z=0.):
    """Shares of the light below the setting and the rising sun."""
    scale = focus/((D-lens.d)*lens.c-(z-lens.z)*lens.s)
    return {label:np.exp(-((X*scale-at)/(1.+.02*np.maximum(0.,-D)))**2)*np.interp(D,(-70.,-26.,-8.,30.),(.25,.8,1.,1.)) for label,at in (('Залез',sunset),('Изгрев',sunrise))}


def baseini():
    """Water in the basins, the crust in those that are being harvested, and the dark mud beside the bathers' hut."""
    luga()
    kora()
    solna()
    wet = dict(points=[],faces=[],tone=[],rim=[],xs=[],ds=[])
    dry = dict(points=[],faces=[],rim=[],wet=[])
    rng, n = Random(11), 10
    t = np.linspace(0.,1.,n+1)
    for i,(cuts,codes) in enumerate(ivici):
        for j,code in enumerate(codes):
            lines = cuts[j]+(cuts[j+1]-cuts[j])*t
            Q, L = np.meshgrid(t,lines,indexing='ij')
            X, D = mqsto(i,Q,L)
            k = float(_merki(np.mean(D)))
            long, wide = float(np.hypot(X[5,-1]-X[5,0],D[5,-1]-D[5,0])), float(np.hypot(X[-1,5]-X[0,5],D[-1,5]-D[0,5]))
            rim = np.minimum(np.minimum(Q*wide/k-.5*shirini[i],(1.-Q)*wide/k-.5*shirini[i+1]),np.minimum(t,1.-t)[None,:]*long/k-.46)
            level = voda+rng.uniform(-.02,.02)
            # The wind carries the brine to the south and west, where the crust grows broadest.
            rim = rim+rng.uniform(-.25,.55)-rng.uniform(.0,1.5)*ease((Q-.55)/.45)-rng.uniform(0.,1.3)*ease((t[None,:]-.6)/.4)
            points = [xyz(*p) for p in np.stack((X,D,np.full(X.shape,level if code not in 'khb' else -.055)),-1).reshape(-1,3).tolist()]
            pile = wet if code not in 'khb' else dry
            first = len(pile['points'])
            pile['points'] += points
            pile['faces'] += [(first+a*(n+1)+b,first+(a+1)*(n+1)+b,first+(a+1)*(n+1)+b+1,first+a*(n+1)+b+1) for a in range(n) for b in range(n)]
            pile['rim'].append(rim.ravel())
            if pile is wet:
                tone, other = (np.array(color(cvetove[c])) for c in (code,rng.choice(sysedi[code])))
                tone[:3] *= rng.uniform(.9,1.08)
                drift = np.clip(.42+1.3*bd._fractal(.17*X+3.*i,.12*D+5.*j,41,3)+rng.uniform(-.35,.35)*(2.*L-lines[0]-lines[-1])/(lines[-1]-lines[0]),0.,.85)
                wet['tone'].append((tone*(1.-drift[...,None])+other*drift[...,None]).reshape(-1,4))
                wet['xs'].append(X.ravel()); wet['ds'].append(D.ravel())
            else:
                dry['wet'].append(np.full(rim.size,dict(k=.55,h=.25,b=1.)[code]*(1. if code != 'b' else 2.)))
    ob = mesh('Солници • луга',wet['points'],wet['faces'],'Seine')
    ob.data.attributes.new('Тон','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate(wet['tone']).astype(np.float32).ravel())
    fields = dict(Ръб=np.concatenate(wet['rim']),**pytqka(np.concatenate(wet['xs']),np.concatenate(wet['ds']),voda))
    for label,values in fields.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',values.astype(np.float32))
    ob = mesh('Plain',dry['points'],dry['faces'],'Кора')
    for label,values in (('Ръб',np.concatenate(dry['rim'])),('Мокро',np.concatenate(dry['wet']))):
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',values.astype(np.float32))


def kora():
    """A basin that is nearly dry: rosy plates of salt with puddles of brine between them. Mud where the mesh says so."""
    g = bd._Graph(surface('Кора','f3dcd6',.7))
    rim, wet = (g.node('Attribute',attribute_name=label).outputs['Fac'] for label in ('Ръб','Мокро'))
    flecks = g.node('MapRange',g.noise(1.,4.,(1.6,1.6,1.6)),.34,.66).outputs[0]
    out = g.blend(flecks,color('e9bdbb'),color('fbf1ec'))
    pool = g.math('ADD',g.noise(1.,3.2,(.55,.55,.55)),g.math('MULTIPLY_ADD',wet,.22,-.72))
    pool = g.math('MULTIPLY',g.node('MapRange',pool,-.03,.03).outputs[0],g.node('MapRange',rim,.4,1.4).outputs[0])
    out = g.blend(pool,out,color('d37f90'))
    mud = g.math('GREATER_THAN',wet,1.5)
    dark = g.blend(flecks,color('5a5150'),color('786c67'))
    dark = g.blend(g.math('MULTIPLY',g.node('MapRange',rim,1.2,.1).outputs[0],.5),dark,color('b29d8e'))
    out = g.blend(mud,out,dark)
    g.set(g.bs.inputs['Base Color'],out)
    g.set(g.bs.inputs['Roughness'],g.math('MAXIMUM',.1,g.math('SUBTRACT',g.math('MULTIPLY_ADD',pool,-.6,.72),g.math('MULTIPLY',mud,.3))))
    ridge = g.node('TexVoronoi',g.node('NewGeometry').outputs['Position'],None,3.4,feature='DISTANCE_TO_EDGE').outputs['Distance']
    bump = g.node('Bump')
    for socket in bump.inputs:
        if socket.name in ('Height','Distance','Strength'):
            g.set(socket,dict(Height=g.math('MAXIMUM',g.node('MapRange',ridge,0.,.1).outputs[0],mud),Distance=.02,Strength=.35)[socket.name])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def zemq():
    """Earth of the dykes: a trodden path in the middle, bleached by salt towards the brine, with grass in patches."""
    g = bd._Graph(surface('Дига','b99b76',.92))
    flecks = g.node('MapRange',g.noise(1.,4.5,(2.1,2.1,2.1)),.34,.66).outputs[0]
    out = g.blend(flecks,color('8c6b4a'),color('bd9b70'))
    green = g.node('MapRange',g.noise(1.,4.,(.62,.62,.62)),.54,.64).outputs[0]
    turf = g.blend(flecks,color('7d8a4c'),color('a5a861'))
    out = g.blend(g.math('MULTIPLY',green,g.node('Attribute',attribute_name='Трева').outputs['Fac']),out,turf)
    out = g.blend(g.node('Attribute',attribute_name='Сол').outputs['Fac'],out,color('f1e6d8'))
    g.set(g.bs.inputs['Base Color'],out)


def dyski(f, a, b, rng, low=-.32, high=.035, side=1., posts=True, step=.8, mats=('Дъска','Дъска стара','Дъска солена','Дъска светла')):
    """A wall of boards from a to b, plank by plank, held by stakes."""
    long = hypot(b[0]-a[0],b[1]-a[1])
    k = float(_merki(.5*(a[1]+b[1])))/.36
    n = max(1,round(long/(step*k)))
    turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    g = f.child(a[0],a[1],0.,turn)
    for i in range(n):
        x0, x1, top = long*i/n, long*(i+1)/n, high*k+rng.uniform(-.012,.014)
        g.box(.5*(x0+x1),0.,.5*(low+top),x1-x0-.012,.035*k,top-low,rng.choice(mats))
        if posts:
            g.box(x0+.02,-side*.03*k,.5*(low+top+.06*k),.05*k,.05*k,top+.06*k-low,'Кол')


def digi():
    """The long dykes that run towards the town and the cross dykes between them, some of earth, some only a wall of boards."""
    zemq()
    rng, boards = Random(5), Frame('Canal bank')
    points, faces, grass, salt = [], [], [], []
    def strip(left, right, z, green, crown=.0):
        """A band of earth over two rows of points, with sides that fall into the water."""
        first, m = len(points), len(left)
        for (x0,d0),(x1,d1) in zip(left,right):
            u, v = x1-x0, d1-d0
            for s,h,s_,g_ in ((-.12,-.3,.9,0.),(0.,0.,.4,.5),(.24,crown,.0,1.),(.76,crown,.0,1.),(1.,0.,.4,.5),(1.12,-.3,.9,0.)):
                w = hypot(u,v)
                over = (.1/w if s > 1. else -.1/w) if s in (-.12,1.12) else 0.
                base = 1. if s > 1. else 0. if s < 0. else s
                points.append(xyz(x0+u*(base+over),d0+v*(base+over),z+h))
                salt.append(s_); grass.append(g_*green)
        for j in range(m-1):
            for i in range(5):
                q = first+6*j+i
                faces.append((q,q+1,q+7,q+6))
    for i,wide in enumerate(shirini):
        top = 11.4 if i < 3 else 14.3 if i == 3 else 18.8
        ds = np.arange(-70.,top+.3,.45)
        k = _merki(ds)
        x, half = granica(i,ds), .5*wide*k
        wild = .05*bd._fractal(.8*ds,0.*ds+3.7*i,21,3), .05*bd._fractal(.8*ds,0.*ds+3.7*i+9.,23,3)
        strip(list(zip(x-half+wild[0],ds)),list(zip(x+half+wild[1],ds)),.05 if i == 3 else 0.,(.7,1.,.8,.35,.8,1.,1.)[i],.03)
        if i in (1,2,4,5):                                              # boards along the side that is worn by the wind
            line = [(float(a+h),float(d)) for a,h,d in zip(x+wild[1],half,ds)][::8]
            for a,b in zip(line,line[1:]):
                dyski(boards,(a[0]+.004,a[1]),(b[0]+.004,b[1]),rng,side=-1.,posts=False,step=1.15,high=.05)
    for i,(cuts,codes) in enumerate(ivici):
        for j,cut in enumerate(cuts[1:],1):
            d0 = float(mqsto(i,np.array([.5]),cut)[1][0])
            k = float(_merki(d0))
            q = np.linspace(0.,1.,7)
            x, d = mqsto(i,q,cut)
            if (i+j)%3 == 0:                                                 # only a wall of boards
                dyski(boards,(float(x[0]),float(d[0])),(float(x[-1]),float(d[-1])),rng,high=.07)
                continue
            half = .46*k
            strip(list(zip(x,d+half)),list(zip(x,d-half)),-.012,.8,.02)
            for s in (-1,1):
                dyski(boards,(float(x[0]),float(d[0])+s*(half+.004)),(float(x[-1]),float(d[-1])+s*(half+.004)),rng,side=-s,high=.04)
    ob = mesh('Worked earth',points,faces,'Дига',True)
    for label,values in (('Трева',grass),('Сол',salt)):
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.array(values,np.float32))


# --- People and birds ------------------------------------------------------------------------

drehi = 'Бяло','Бяло','Червено','Синьо','Светлосиньо','Жълто','Оранжево','Розово','Тюркоаз','Лила','Зелено'


def chovek(f, rng, h=1.72, cloth=None, legs=None, hat=None, sit=False, skin=None, reach=None, swim=None):
    """Somebody in real metres, looking towards -d. reach is a point that both hands hold."""
    h *= rng.uniform(.93,1.06)
    skin = skin or rng.choice(('Кожа','Кожа','Кожа тъмна'))
    cloth, legs = cloth or rng.choice(drehi), legs or rng.choice(('Тъмносиньо','Тъмносиньо','Врата','Синьо','Тъмносиво'))
    if sit:
        f = f.child(0.,0.,-.24*h)
    for s in (-1,1):
        if sit:
            f.line([(s*.06*h,0.,.5*h),(s*.07*h,-.24*h,.48*h),(s*.07*h,-.25*h,.24*h)],.05*h,legs,n=4)
        else:
            f.tube((s*.06*h,s*rng.uniform(.02,.1)*h,0.),(s*.045*h,0.,.48*h),.045*h,legs,.056*h,n=4)
        hand = (s*.15*h,-.06*h,.5*h) if reach is None else (reach[0]+s*.05*h,reach[1],reach[2])
        f.tube((s*.11*h,0.,.79*h),hand,.033*h,cloth if cloth != skin else skin,.027*h,n=4)
    f.tube((0.,0.,.44*h),(0.,0.,.81*h),.1*h,cloth,.125*h,n=6)
    if swim:
        f.tube((0.,0.,.4*h),(0.,0.,.54*h),.118*h,swim,.116*h,n=6)
        if rng.random() < .5:
            f.tube((0.,0.,.68*h),(0.,0.,.76*h),.125*h,swim,.129*h,n=6)
    f.lump(0.,0.,.905*h,.062*h,.068*h,.085*h,skin,n=6,bands=3)
    if hat:
        f.tube((0.,0.,.94*h),(0.,0.,.956*h),.14*h,hat,n=8)
        f.tube((0.,0.,.95*h),(0.,0.,1.03*h),.075*h,hat,.055*h,n=7)
    else:
        f.lump(0.,.03*h,.935*h,.066*h,.058*h,.07*h,rng.choice(('Коса','Коса','Коса светла')),n=6,bands=3)


def solar(f, rng, tool='rake'):
    """A salt worker in rubber boots and a straw hat, with a wooden rake, a shovel or a barrow."""
    x = rng.choice((-1.,1.))
    chovek(f,rng,cloth=rng.choice(('Бяло','Светлосиньо','Бяло','Оранжево')),legs=rng.choice(('Тъмнозелено','Тъмносиньо')),hat='Сламена шапка',reach=(x*.1,-.42,.98) if tool != 'barrow' else (0.,-.4,.75))
    if tool == 'rake':
        f.tube((x*-.15,.1,1.5),(x*.55,-2.,.06),.03,'Дъска светла',n=4)
        f.beam((x*.55-.55,-2.,.09),(x*.55+.55,-2.,.09),.2,.05,'Дъска светла')
    elif tool == 'shovel':
        f.tube((x*-.1,-.1,1.35),(x*.3,-1.,.25),.03,'Дъска светла',n=4)
        f.box(x*.36,-1.1,.18,.32,.34,.05,'Стомана')
    else:
        f.shape([(-.32,-.75,.42),(.32,-.75,.42),(.46,-.6,.86),(-.46,-.6,.86),(-.32,-1.6,.42),(.32,-1.6,.42),(.46,-1.95,.86),(-.46,-1.95,.86)],
                [(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7)],'Дъска')
        f.lump(0.,-1.25,.86,.42,.6,.28,'Сол',n=8,bands=4)
        f.tube((-.06,-2.05,.24),(.06,-2.05,.24),.24,'Гума',n=9)
        for s in (-1,1):
            f.tube((s*.22,-.3,.78),(s*.2,-2.,.3),.03,'Дъска светла',n=4)


def chapla(f, h=.95, bend=0., grey=False):
    """An egret, or a grey heron, on thin legs. bend lowers the head towards the water."""
    tone = 'Перо сиво' if grey else 'Перо бяло'
    f.lump(0.,0.,.56*h,.26*h,.1*h,.12*h,tone,n=7,bands=4)
    for s in (-1,1):
        f.tube((0.,s*.03*h,.48*h),(.03*h,s*.045*h,-.05*h),.016*h,'Перо черно',n=3)
    a, b, c = (.2*h,0.,.6*h), (.31*h,0.,(.8-.3*bend)*h), (.3*h+.12*bend*h,0.,(.96-.62*bend)*h)
    f.line([a,b,c],.04*h,tone,n=4)
    f.lump(c[0]+.03*h,0.,c[2]+.01*h,.055*h,.035*h,.035*h,tone,n=5,bands=2)
    f.tube((c[0]+.06*h,0.,c[2]+.01*h),(c[0]+.24*h,0.,c[2]-(.04+.12*bend)*h),.022*h,'Човка' if not grey else 'Перо черно',.006*h,n=3)


def sabljarka(f, h=.62):
    """An avocet, white with black bars on the wing and a bill that curves up."""
    f.lump(0.,0.,.6*h,.24*h,.1*h,.12*h,'Перо бяло',n=6,bands=4)
    for s in (-1,1):
        f.lump(-.05*h,s*.075*h,.63*h,.19*h,.035*h,.045*h,'Перо черно',n=5,bands=2)
        f.tube((0.,s*.03*h,.5*h),(.03*h,s*.04*h,-.06*h),.018*h,'Перо сиво',n=3)
    f.line([(.18*h,0.,.64*h),(.27*h,0.,.82*h),(.33*h,0.,.94*h)],.045*h,'Перо бяло',n=4)
    f.lump(.34*h,0.,.96*h,.06*h,.045*h,.045*h,'Перо черно',n=5,bands=2)
    f.line([(.38*h,0.,.95*h),(.52*h,0.,.88*h),(.64*h,0.,.92*h)],.014*h,'Перо черно',n=3)


def pelikan(f, h=1.25, turn=0.):
    """A white pelican at rest, its bill on its breast."""
    f.lump(0.,0.,.42*h,.42*h,.2*h,.23*h,'Перо бяло',n=9,bands=5)
    f.lump(-.33*h,0.,.4*h,.2*h,.12*h,.08*h,'Перо черно',n=6,bands=3)
    for s in (-1,1):
        f.tube((.02*h,s*.08*h,.24*h),(.05*h,s*.09*h,0.),.028*h,'Човка',n=4)
    f.line([(.3*h,0.,.5*h),(.44*h,0.,.68*h),(.36*h,0.,.84*h),(.42*h,0.,.96*h)],.055*h,'Перо бяло',n=5)
    f.lump(.45*h,0.,.98*h,.085*h,.06*h,.06*h,'Перо бяло',n=6,bands=3)
    f.tube((.5*h,0.,.98*h),(.74*h,0.,.7*h),.04*h,'Човка',.012*h,n=4)
    f.tube((.52*h,0.,.92*h),(.7*h,0.,.7*h),.05*h,'Жълто',.012*h,n=4)


def glarus(f, l, bank):
    """A gull gliding with bent wings, l metres from tip to tail."""
    f.lump(0.,0.,0.,.22*l,.075*l,.065*l,'Перо бяло',n=6,bands=3)
    for s in (-1,1):
        a, b, c, e, g = (.09*l,0.,.02*l), (-.09*l,0.,.02*l), (.1*l,s*.34*l,(.13+bank*s)*l), (-.05*l,s*.34*l,(.13+bank*s)*l), (-.08*l,s*.72*l,(.05+2.*bank*s)*l)
        f.face(kym(f,[a,b,e,c]),'Перо сиво')
        f.face(kym(f,[c,e,g]),'Перо сиво')
    f.lump(.22*l,0.,.03*l,.06*l,.05*l,.05*l,'Перо бяло',n=5,bands=2)


# --- Reeds, bushes and trees -----------------------------------------------------------------

def trystika(f, x, d, h, r, rng, n=13, plumes=3, kind='Тръстика'):
    """A stand of reeds in metres of the model, with a few brown plumes."""
    for _ in range(n):
        a, q = rng.uniform(0.,2*pi), r*sqrt(rng.random())
        u, v = x+q*cos(a), d+q*sin(a)
        t, b = rng.uniform(-.5,.5), h*rng.uniform(.6,1.)
        lean, w = (.16*b*cos(a)+.08*b,.1*b*sin(a)), .035*h*rng.uniform(.7,1.2)
        c, s = cos(t)*w*.5, sin(t)*w*.5
        mid = u+.35*lean[0],v+.35*lean[1],.62*b
        f.shape([(u-.6*c,v-.6*s,0.),(u+.6*c,v+.6*s,0.),(mid[0]+c,mid[1]+s,mid[2]),(u+lean[0],v+lean[1],b),(mid[0]-c,mid[1]-s,mid[2])],[(0,1,2,4),(4,2,3)],'%s %d'%(kind,rng.choice((1,2,2,3,3,4,5))))
    for _ in range(plumes):
        a, q = rng.uniform(0.,2*pi), r*sqrt(rng.random())
        u, v, b = x+q*cos(a), d+q*sin(a), h*rng.uniform(.95,1.18)
        e = u+.12*b,v
        f.shape([(u-.006,v,.2*b),(u+.006,v,.2*b),(e[0]+.006,e[1],.8*b),(e[0]-.006,e[1],.8*b)],[(0,1,2,3)],'Тръстика 2')
        f.shape([(e[0],e[1]-.004,.76*b),(e[0]+.05*h,e[1]-.004,.88*b),(e[0]+.05*b,e[1]-.004,b),(e[0]-.02*h,e[1]-.004,.87*b)],[(0,1,2,3)],'Плюмаж %d'%rng.choice((2,3,4,5)))


def hrast(name, x, d, z, r, family, rng, tones=(1,2,2,3,4), low=.62):
    """A cushion of plants."""
    f = Frame(name,x,d,z-.12*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.4*r,r,r*rng.uniform(.7,1.),low*r,'%s %d'%(family,rng.choice(tones)),rng,n=5)
    f.finish_crown(first)


def dyrvo(x, d, z, h, rng, family='Липа', name='Crown clusters • Бургас', count=6, slim=1.):
    """A round, open crown on a short trunk."""
    f = Frame('Стволове',x,d,z-.04,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.03*h,0.,.55*h),.034*h,'Кора на дърво',.022*h,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), .27*slim*h*sqrt((i+.2)/count)
        s = h*rng.uniform(.2,.27)*(6./count)**.3
        crown.spray(q*cos(a),q*sin(a),h*(.46+.38*(i+.5)/count),s*slim,s*slim,.85*s,'%s %d'%(family,rng.choice((1,2,3,4))),rng,n=6)
    crown.finish_crown(first)


def bor(x, d, z, h, rng, name='Pinus pinea • Морска градина', count=6):
    """A pine of the Sea Garden, its flat layers held up by a leaning trunk."""
    f = Frame('Стволове',x,d,z-.04,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.34,.44), rng.uniform(.02,.12)*h
    f.tube((0.,0.,0.),(lean,0.,.72*h),.034*h,'Кора на дърво',.018*h,n=5)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.7*sqrt((i+.2)/count)
        s = r*rng.uniform(.42,.54)
        crown.spray(q*cos(a),q*sin(a),h*(.58+.34*(i+.5)/count),s,s,s*.46,'Бор %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


# --- The salt works --------------------------------------------------------------------------

linija = curve([(-3.4,-72.),(-1.2,-50.),(.9,-35.),(2.5,-20.),(2.9,-10.),(2.5,-2.),(1.2,4.),(-.4,8.6),(-1.9,11.6),(-3.3,13.1),(-5.2,14.)],.1)
# Heaps in the yard, each a few cones that have run together: x, d, height, and how far the foot reaches.
kupove = [[(-4.1,15.5,2.4,1.95),(-4.7,16.3,1.9,1.5),(-3.3,16.1,1.75,1.5)], [(-1.35,16.3,1.62,1.45),(-.7,16.8,1.25,1.15),(-2.,17.,1.15,1.1)], [(.55,15.6,.6,.6)]]


def solna():
    """Raw salt: white where it is fresh, grey and rosy in streaks where rain has washed the old crust."""
    g = bd._Graph(surface('Сол','fbf7f3',.62))
    streaks = g.node('MapRange',g.noise(1.,4.,(3.2,3.2,.7)),.42,.72).outputs[0]
    old = g.node('MapRange',g.noise(1.,3.,(.8,.8,.8)),.46,.62).outputs[0]
    out = g.blend(g.math('MULTIPLY',streaks,.62),color('fcf8f4'),color('d2c8c8'))
    out = g.blend(g.math('MULTIPLY',old,.4),out,color('e3c9c4'))
    g.set(g.bs.inputs['Base Color'],out)
    bump = g.node('Bump')
    for socket in bump.inputs:
        if socket.name in ('Height','Distance','Strength'):
            g.set(socket,dict(Height=g.noise(1.,4.,(7.,7.,7.)),Distance=.035,Strength=.5)[socket.name])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def sol(name, cones, seed, step=.075):
    """A heap of salt at its angle of rest, with a blunt crest, runnels and slides."""
    x0, x1 = min(x-1.15*r for x,_,_,r in cones), max(x+1.15*r for x,_,_,r in cones)
    d0, d1 = min(d-1.15*r for _,d,_,r in cones), max(d+1.15*r for _,d,_,r in cones)
    X, D = np.meshgrid(np.arange(x0,x1,step),np.arange(d0,d1,step),indexing='ij')
    Z = np.zeros(X.shape)-9.
    for i,(x,d,h,r) in enumerate(cones):
        a = np.arctan2(D-d,X-x)
        q = np.hypot(X-x,D-d)/(r*(1.+.05*np.sin(3.*a+seed+i)+.035*np.sin(7.*a+2.*seed)+.022*np.sin(15.*a+i)))
        cone = h*(1.04-np.sqrt(q*q+.012))+.05*h*np.maximum(0.,q-.55)                       # blunt above, a little flatter at the foot
        k = .06
        Z = np.where(np.abs(Z-cone) < k,np.maximum(Z,cone)+(k-np.abs(Z-cone))**2/(4.*k),np.maximum(Z,cone))
    slope = np.clip(Z/.5,0.,1.)
    Z += slope*(.085*bd._fractal(1.5*X,1.5*D,seed,4)+.03*bd._fractal(5.*X,5.*D,seed+3,3))
    keep = Z > -.03
    use = keep[:-1,:-1] | keep[1:,:-1] | keep[1:,1:] | keep[:-1,1:]
    mreja(name,X,D,np.maximum(Z,-.06),'Сол',use)


def relsov_pyt():
    """Two light rails on wooden sleepers along the main dyke and into the yard."""
    f = Frame('Солници • релси')
    way = linija[20:]
    for x,d,a in way[::3]:
        k = float(_merki(d))
        f.child(x,d,.03+.02,degrees(a)).box(0.,0.,.015,.2*k,1.25*k,.05,'Кол')
    for s in (-1,1):
        line = [(x-s*.31*float(_merki(d))*sin(a),d+s*.31*float(_merki(d))*cos(a)) for x,d,a in way[::4]]
        for a,b in zip(line,line[1:]):
            f.beam((*a,.115),(*b,.115),.026,.04,'Релса')


def po_linija(s):
    """The point of the line s metres before its end, and its heading in degrees."""
    x, d, a = linija[max(0,len(linija)-1-round(s/.1))]
    return x, d, degrees(a)


def vagonetka(f, rng, full=True):
    """A tipping wagon: a V-shaped tub on a short frame."""
    paint = rng.choice(('Ръжда','Кран син','Ръжда','Тъмнозелено'))
    f.box(0.,0.,.42,1.9,.6,.14,'Тъмносиво')
    for u in (-.5,.5):
        for s in (-1,1):
            f.tube((u,s*.26,.2),(u,s*.36,.2),.2,'Желязо',n=8)
    for u in (-.82,.82):
        f.beam((u,-.3,.5),(u,0.,1.),.08,.08,'Тъмносиво')
        f.beam((u,.3,.5),(u,0.,1.),.08,.08,'Тъмносиво')
    loft(f,[[(x*l,s*w,z) for x,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,l,w in ((.55,.68,.16),(.95,.74,.5),(1.3,.78,.66))],paint)
    if full:
        f.lump(0.,0.,1.27,.74,.6,rng.uniform(.3,.42),'Сол',rng,n=9,bands=5)


def lokomotiv(f):
    """A little diesel with an open cab, its nose towards +x."""
    f.box(0.,0.,.5,3.1,1.1,.24,'Тъмносиво')
    for u in (-.85,.85):
        for s in (-1,1):
            f.tube((u,s*.3,.27),(u,s*.42,.27),.27,'Желязо',n=9)
    f.box(.62,0.,.98,1.7,.92,.74,'Оранжево')
    f.box(.62,0.,1.38,1.6,.8,.08,'Оранжево')
    f.box(1.49,0.,.95,.05,.66,.5,'Тъмносиво')
    f.tube((.9,.2,1.38),(.9,.2,1.86),.06,'Желязо',n=6)
    f.lump(1.52,0.,1.3,.06,.12,.12,'Бяла светлина',n=7)
    f.box(-.85,0.,.98,1.2,1.1,.74,'Оранжево')
    for u in (-1.4,-.3):
        for s in (-1,1):
            f.box(u,s*.5,1.75,.09,.09,.82,'Оранжево')
    f.box(-.85,0.,2.2,1.5,1.36,.1,'Тъмносиньо')
    for s in (-1,1):
        f.box(.62,s*.47,.98,1.5,.02,.1,'Бяло')


def vlakche(rng):
    """The salt train, coming in from the pans with nine full wagons."""
    s = 4.6
    x, d, a = po_linija(s)
    k = 1.12*float(_merki(d))
    f = Metri('Солници • влакче',x,d,.14,a,k)
    lokomotiv(f)
    chovek(f.child(-.85,0.,.62,-90.),rng,cloth='Синьо',sit=True)
    s += 2.75*k
    for i in range(9):
        x, d, a = po_linija(s)
        vagonetka(Metri('Солници • влакче',x,d,.14,a,k),rng,True)
        s += 2.15*k
    for s,full in ((44.,False),(45.,False),(46.,True)):                 # left behind on the way, waiting for their load
        x, d, a = po_linija(s)
        vagonetka(Metri('Солници • влакче',x,d,.14,a,1.1*float(_merki(d))),rng,full)


def kamion(f, rng):
    """A lorry in real metres with a load of salt, its bonnet towards +x."""
    f.box(0.,0.,.72,6.6,1.1,.24,'Тъмносиво')
    for u in (2.35,-1.5,-2.6):
        for s in (-1,1):
            f.tube((u,s*.78,.5),(u,s*1.12,.5),.5,'Гума',n=11)
            f.tube((u,s*1.12,.5),(u,s*1.15,.5),.22,'Бяло',n=8)
    loft(f,[[(2.45+x*l,s*w,z) for x,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,l,w in ((.7,.95,1.12),(1.7,.95,1.14),(2.6,.72,1.04))],'Кран син')
    for s in (-1,1):
        f.shape([(1.9,s*1.13,1.78),(3.1,s*1.13,1.78),(3.02,s*1.075,2.42),(1.96,s*1.075,2.42)],[(0,1,2,3),(3,2,1,0)],'Прозорец 1')
    f.shape([(3.4,-.95,1.78),(3.4,.95,1.78),(3.21,.9,2.45),(3.21,-.9,2.45)],[(0,1,2,3),(3,2,1,0)],'Прозорец 1')
    f.box(-1.15,0.,.95,4.7,2.3,.14,'Дъска')
    for s in (-1,1):
        f.box(-1.15,s*1.15,1.4,4.7,.08,.8,'Кран')
        f.box(-1.15+s*2.33,0.,1.4,.08,2.3,.8,'Кран')
    for u,h in ((-2.4,.75),(-1.1,.95),(.2,.7)):
        f.lump(u,0.,1.5,1.05,1.02,h,'Сол',rng,n=10,bands=5)


def dvor(rng):
    """The yard where the salt is heaped up, with its belt, its shed and its people."""
    ds = np.concatenate((np.arange(11.4,14.2,.4),[14.29,14.31],np.arange(14.6,19.01,.4)))
    points, fields = [], dict(Трева=[],Сол=[])
    for d in ds:
        k = float(_merki(d))
        a, b = float(pyt(d))+3.55*k, float(sreda(d))+.25 if d < 14.3 else float(granica(4,d))-.4*k
        for i in range(17):
            x = a+(b-a)*i/16
            points.append(xyz(x,float(d),.012))
            near = max(exp(-(max(0.,hypot(x-p,d-q)-r)/.55)**2) for heap in kupove for p,q,_,r in heap)
            fields['Сол'].append(min(1.,.22+.75*near))
            fields['Трева'].append(.8*float(ease((d-17.2)/1.2)))
    ob = mesh('Compacted gravel',points,[(j*17+i,j*17+i+1,j*17+i+18,j*17+i+17) for j in range(len(ds)-1) for i in range(16)],'Дига',True)
    for label,values in fields.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.array(values,np.float32))
    for i,heap in enumerate(kupove):
        sol('Солници • купове',heap,7+3*i)
    # The belt climbs from the track to the crest of the great heap on two trestles.
    f = Frame('Солници • лента',-2.75,13.2,0.,degrees(atan2(2.35,-1.15)))
    long, high = 2.62, 2.5
    at = lambda t, y=0., up=0.: (long*t,y,.35+(high-.35)*t+up)
    for s in (-1,1):
        f.beam(at(0.,s*.13),at(1.04,s*.13),.05,.04,'Кран')
        f.beam(at(.02,s*.13,.17),at(1.02,s*.13,.17),.03,.03,'Кран')
        for i in range(9):
            f.beam(at(i/8,s*.13),at(min(1.,(i+.5)/8),s*.13,.17),.02,.02,'Кран')
    f.shape([at(0.,-.1,.05),at(1.02,-.1,.05),at(1.02,.1,.05),at(0.,.1,.05)],[(3,2,1,0),(0,1,2,3)],'Гума')
    for i in range(9):
        f.lump(*at(.06+.11*i,0.,.08),.13,.08,.06,'Сол',n=6,bands=3)
    for t in (.3,.66):
        x, _, z = at(t)
        for s in (-1,1):
            f.beam((x-.1,s*.3,0.),(x,s*.12,z),.035,.035,'Кран')
        f.beam((x-.06,-.2,.45*z),(x-.06,.2,.45*z),.03,.03,'Кран')
    f.box(-.05,0.,.3,.5,.46,.3,'Кран син')
    f.box(1.07*long,0.,high+.12,.22,.36,.22,'Кран')
    # A long shed of brick and boards behind the heaps.
    g = Frame('Солници • склад',-3.6,19.1,susha(19.1)-.03,2.)
    g.box(0.,.7,.36,4.6,1.4,.78,'Тухла')
    pokriv(g,4.6,1.4,.75,.52,'Керемиди','Тухла',.1)
    for i in range(7):
        x = (i-3)*.64
        if i in (1,4):
            g.box(x,-.02,.3,.42,.05,.58,'Врата' if i == 1 else 'Дъска')
            g.box(x,-.05,.62,.5,.1,.04,'Дъска светла')
        else:
            g.box(x,-.01,.46,.26,.04,.24,'Бяло')
            panel(g,x,-.035,.46,.2,.18,styklo(rng,True))
    g.box(1.5,.35,1.18,.2,.2,.3,'Тухла')
    # The fence along the road, open where the lorries drive in.
    fence = [(float(pyt(d))+4.*float(_merki(d)),float(d)) for d in np.arange(11.6,18.8,.3)]
    e = Frame('Солници • ограда')
    for (a,b),(p,q) in zip(fence,fence[1:]):
        if 12.7 < b < 14.4:
            continue
        for z in (.1,.22,.34):
            e.beam((a,b,z),(p,q,z),.028,.02,'Дъска солена')
        e.box(a,b,.2,.045,.045,.44,'Кол')
    kamion(Metri('Солници • камион',-5.75,12.55,.02,58.,.29),rng)
    k = .3
    for x,d,turn,tool in ((-2.5,14.7,150.,'shovel'),(-3.05,12.35,20.,'shovel'),(-1.2,13.6,-120.,'barrow'),(-5.45,13.1,60.,'shovel')):
        solar(Metri('Солници • работници',x,d,.02,turn,k),rng,tool)
    chovek(Metri('Солници • работници',-3.75,15.2,2.28,40.,k),rng,cloth='Оранжево',hat='Сламена шапка')


def zhytva(rng):
    """The harvest: little cones of salt in rows, and the workers with their rakes and barrows."""
    f = Frame('Солници • малки купчини')
    for i,(cuts,codes) in enumerate(ivici):
        for j,code in enumerate(codes):
            if code not in 'kh':
                continue
            rows, line = (3,4) if code == 'h' else (2,3)
            for a in range(line):
                for b in range(rows):
                    if rng.random() < (.12 if code == 'h' else .5):
                        continue
                    q, t = .2+.6*b/max(1,rows-1)+rng.uniform(-.04,.04), .16+.68*a/(line-1)+rng.uniform(-.03,.03)
                    x, d = (float(v) for v in mqsto(i,np.array(q),cuts[j]+(cuts[j+1]-cuts[j])*t))
                    k = float(_merki(d))
                    r = rng.uniform(.8,1.15)*k
                    g = f.child(x,d,-.06,rng.uniform(0.,360.))
                    lathe(g,[(0.,r),(.32*r,.72*r),(.62*r,.36*r),(.76*r,.1*r)],'Сол' if rng.random() < .8 else 'Сол розова',9)
            for a in range(4 if code == 'h' else 2):
                q, t = rng.uniform(.16,.84), .12+.76*(a+.5)/4+rng.uniform(-.06,.06)
                x, d = (float(v) for v in mqsto(i,np.array(q),cuts[j]+(cuts[j+1]-cuts[j])*t))
                solar(Metri('Солници • работници',x,d,-.06,rng.uniform(-70.,70.),float(_merki(d))),rng,rng.choice(('rake','rake','shovel','barrow')))


def shljuz(f, wide=1.6, open_=.35):
    """A wooden sluice in real metres across a dyke or a canal: two posts, a lintel, a board and its handle."""
    for s in (-1,1):
        f.box(s*.5*wide,0.,.35,.2,.24,2.5,'Кол')
        f.box(s*(.5*wide+.5),0.,.0,.9,.12,1.1,'Дъска стара')
    f.box(0.,0.,1.55,wide+.6,.26,.2,'Дъска')
    f.box(0.,0.,-.25+open_,wide-.2,.2,1.3,'Дъска светла')
    f.box(0.,-.02,1.35,.12,.13,1.5,'Дъска')
    f.box(0.,-.02,2.12,.7,.12,.12,'Дъска')


def pompa(name, x, d, turn, rng, k=None, wheel=True):
    """A pump house of tarred boards on stilts, with the scoop wheel that lifts the brine from one level to the next."""
    f = Metri(name,x,d,0.,turn,k or float(_merki(d)))
    for u in (-1.6,1.6):
        for v in (.2,2.9):
            f.box(u,v,-.2,.2,.2,1.6,'Кол')
    f.box(0.,1.55,.55,4.,3.5,.16,'Дъска стара')
    f.box(0.,1.55,1.75,3.4,2.9,2.3,'Дъска')
    for i in range(12):                                                   # battens over the joints
        f.box(-1.6+3.2*i/11,.08,1.75,.07,.05,2.3,'Дъска стара')
    for s in (-1,1):
        for i in range(9):
            f.box(s*1.72,.25+2.6*i/8,1.75,.05,.07,2.3,'Дъска стара')
    g = f.child(0.,.1,0.)
    pokriv(g,3.4,2.9,2.88,1.25,'Керемиди стари','Дъска',.34)
    f.box(-.55,.03,1.5,.95,.08,1.75,'Врата')
    f.box(.85,.03,1.95,.8,.08,.7,'Бяло')
    panel(f,.85,-.02,1.95,.62,.52,styklo(rng,True))
    if wheel:
        w = f.child(2.35,1.5,.65)
        n = 10
        for i in range(n):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            for y in (-.3,.3):
                w.beam((y,1.45*cos(a),1.45*sin(a)),(y,1.45*cos(b),1.45*sin(b)),.12,.06,'Дъска')
                w.tube((y,0.,0.),(y,1.45*cos(a),1.45*sin(a)),.045,'Дъска светла',n=4)
            w.shape([(-.36,1.05*cos(a),1.05*sin(a)),(.36,1.05*cos(a),1.05*sin(a)),(.36,1.6*cos(a+.12),1.6*sin(a+.12)),(-.36,1.6*cos(a+.12),1.6*sin(a+.12))],[(0,1,2,3),(3,2,1,0)],'Дъска стара')
        w.tube((-.8,0.,0.),(.55,0.,0.),.1,'Кол',n=6)
        f.box(3.02,1.5,.35,.16,.3,1.6,'Кол')


def sgradi_v_luzite(rng):
    """Sluices in the dykes, pump houses along the canal and a scoop wheel in the middle of the pans."""
    for i,j,q in ((1,3,.5),(2,2,.3),(4,3,.62),(3,3,.2),(1,5,.4),(4,5,.4),(2,5,.7),(5,4,.3),(3,6,.75),(1,7,.55),(4,7,.3),(0,6,.6),(5,6,.55),(3,9,.5),(4,10,.5),(1,9,.5)):
        x, d = (float(v) for v in mqsto(i,np.array(q),ivici[i][0][j]))
        shljuz(Metri('Солници • шлюзове',x,d,0.,-degrees(atan(klin)),float(_merki(d))),rng.choice((1.4,1.8)),rng.choice((.1,.35,.6)))
    for d in (-38.,-15.5,3.4):
        shljuz(Metri('Солници • шлюзове',float(granica(0,d)),d,0.,78.,float(_merki(d))),2.,.4)
    pompa('Солници • помпа',float(lqv(-8.6))+.1,-8.6,-14.,rng)
    pompa('Солници • помпа',float(granica(5,-23.))+.25,-23.6,12.,rng)
    pompa('Солници • помпа',float(granica(2,-41.))-.2,-41.4,8.,rng)


# --- Canal, road, beach and marsh ------------------------------------------------------------

def _kato(v, d):
    return v if np.ndim(d) else float(v)


def teras(d):
    """x of the upper edge of the beach: beside the coast road, and further on at the foot of the Sea Garden."""
    garden, open_ = bqlo(d)+np.interp(d,(13.,24.,34.,43.),(1.7,1.35,1.,.6)), pyt(d)-8.4*_merki(d)
    return _kato(open_+(garden-open_)*ease((np.asarray(d,float)-12.5)/5.),d)


def plazh_gore(d):
    """Level of the upper edge of the beach."""
    return _kato(susha(d)-.03+(more(d)+.24-susha(d)+.03)*ease((np.asarray(d,float)-13.5)/5.),d)


def pochva(name, low, high, looks=(), wet=None, grain=(1.7,1.7,1.7)):
    """Ground of two tones mottled into each other. Others grow over it where a number of the mesh says so."""
    g = bd._Graph(surface(name,low,.92))
    def tones(a, b, scale):
        return g.blend(g.node('MapRange',g.noise(1.,5.,scale),.36,.64).outputs[0],color(a),color(b))
    def cover(label, scale, soft=.13, wild=.9):
        share = g.math('MULTIPLY_ADD',g.noise(1.,4.,scale),wild,g.node('Attribute',attribute_name=label).outputs['Fac'])
        return g.node('MapRange',share,.5*wild+.5-soft,.5*wild+.5+soft).outputs[0]
    out = tones(low,high,grain)
    for label,a,b,scale in looks:
        out = g.blend(cover(label,scale),out,tones(a,b,tuple(2.3*s for s in scale)))
    if wet:
        share = cover('Мокро',(1.6,1.6,1.6))
        out = g.blend(share,out,color(wet))
        g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',share,-.62,.9))
    g.set(g.bs.inputs['Base Color'],out)


def mreja(name, X, D, Z, mat, use=None, **fields):
    """A sheet over arrays of points, first index to the right and second away. use leaves out cells."""
    n = X.shape[1]
    i, j = np.nonzero(np.ones((X.shape[0]-1,n-1),bool) if use is None else use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        if np.ndim(values) == 3:
            ob.data.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set('vector',values.reshape(-1,3)[used].astype(np.float32).ravel())
        else:
            ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.broadcast_to(values,X.shape).ravel()[used].astype(np.float32))
    return ob


def ivica(name, left, right, ds, mat, z, n=1, **fields):
    """A band of ground that follows the coast between two lines, given as functions of the depth."""
    t = np.linspace(0.,1.,n+1)[:,None]
    X = left(ds)+(right(ds)-left(ds))*t
    D = np.broadcast_to(ds,X.shape)
    return mreja(name,X,D,np.broadcast_to(z(ds) if callable(z) else z,X.shape)+0.*X,mat,**{k:v(X,D) for k,v in fields.items()})


def petna(X, D, seed, scale):
    return np.clip(.5+1.2*bd._fractal(scale*X,scale*D,seed,4),0.,1.)


def krajbrezhie():
    """The coast road between the canal of the salt works and the beach."""
    pochva('Пясък','f0dcae','dfc491',(('Трева','9da065','c0b67a',(1.3,1.3,1.3)),),'a98d62')
    pochva('Крайпътие','c4ad84','a88f68',(('Трева','7f9150','a4aa62',(.8,.8,.8)),))
    ds = np.concatenate((np.arange(-72.,-32.,1.6),np.arange(-32.,44.4,.4)))
    t = np.linspace(-.42,1.02,25)[:,None]
    a, b = bqlo(ds), teras(ds)
    X = a+(b-a)*t+.12*bd._fractal(.5*ds,0.*ds,61,3)*np.exp(-(t/.3)**2)
    D = np.broadcast_to(ds,X.shape)
    rise = plazh_gore(ds)-more(ds)
    Z = more(ds)+np.where(t < 0.,1.1*t*np.minimum(1.,b-a)*.5,rise*np.clip(t,0.,1.)**.8)+.02*bd._fractal(1.3*X,1.3*D,63,3)*np.clip(6.*t,0.,1.)
    off = (X-a)
    mreja('Shore',X,D,Z,'Пясък',Мокро=np.clip((.42-off)/.3+.3*bd._fractal(.8*D,0.*D,65,3),0.,1.),Трева=.75*ease((t-.84)/.16)*petna(X,D,67,.5))
    ds = np.concatenate((np.arange(-72.,-30.,2.),np.arange(-30.,19.,.6)))
    k = _merki
    ivica('Gravel',teras,lambda d: pyt(d)+4.6*k(d),ds,'Крайпътие',lambda d: susha(d)-.012,10,Трева=lambda X,D: .85*petna(X,D,69,.35))
    ivica('Gravel',lambda d: pyt(d)+4.6*k(d),lambda d: pyt(d)+5.3*k(d),ds,'Крайпътие',lambda d: susha(d)-.012,1,Трева=lambda X,D: .9)
    ds = np.concatenate((np.arange(-72.,-30.,2.),np.arange(-30.,25.7,.6)))
    ivica('Road bed',lambda d: pyt(d)-3.5*k(d),lambda d: pyt(d)+3.5*k(d),ds,'Асфалт',lambda d: susha(d)+.012,2)
    ds = np.concatenate((np.arange(-72.,-30.,2.),np.arange(-30.,14.6,.6)))
    ivica('Towpath',lambda d: pyt(d)-7.9*k(d),lambda d: pyt(d)-5.3*k(d),ds,'Плочи',lambda d: susha(d)+.014,2)
    f = Frame('Път • маркировка')
    d = -70.
    while d < 24.8:
        s = float(k(d))
        for q in (-3.2,3.2):
            quad = [(float(pyt(e))+(q+w)*float(k(e)),e,susha(e)+.03) for e,w in ((d,-.09),(d,.09),(d+3.*s,.09),(d+3.*s,-.09))]
            f.face(quad,'Бяло')
        f.face([(float(pyt(e))+w*float(k(e)),e,susha(e)+.03) for e,w in ((d,-.08),(d,.08),(d+1.6*s,.08),(d+1.6*s,-.08))],'Бяло')
        d += 3.*s
    # The canal that feeds the pans, dark and still, between a bank of earth and one of boards.
    g = bd._Graph(surface('Tagus','5a8784',.09))
    drift = g.node('MapRange',g.noise(1.,3.,(.5,.5,.5)),.32,.68).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(drift,color('4d7f80'),color('88aa9a')))
    ripple = g.node('Bump')
    for socket in ripple.inputs:
        if socket.name in ('Height','Distance','Strength'):
            g.set(socket,dict(Height=g.noise(1.,2.,(4.,4.,4.)),Distance=.012,Strength=.25)[socket.name])
    g.set(g.bs.inputs['Normal'],ripple.outputs[0])
    ds = np.concatenate((np.arange(-72.,-30.,2.),np.arange(-30.,11.6,.6)))
    ivica('Солници • канал',lambda d: pyt(d)+4.9*k(d),lambda d: lqv(d)-.3*k(d),ds,'Tagus',lambda d: 0.*d-.16,4)
    ds = np.concatenate((np.arange(-72.,-30.,2.),np.arange(-30.,11.6,.6)))
    X = np.stack((pyt(ds)+5.3*k(ds),pyt(ds)+6.*k(ds)))
    mreja('Gravel',X,np.broadcast_to(ds,X.shape),np.stack((susha(ds)-.012,0.*ds-.4)),'Крайпътие',Трева=np.full(X.shape,.8))
    X = pyt(11.2)+np.linspace(4.9,8.7,9)[:,None]*k(11.2)+np.zeros((1,3))      # the end of the canal, below the yard
    D = np.broadcast_to(np.array([10.95,11.42,11.5]),X.shape)
    mreja('Gravel',X,D,np.broadcast_to(np.array([-.42,.0,.014]),X.shape),'Крайпътие',Трева=np.full(X.shape,.7))


def blatna(X, D):
    """Height of the marsh: meadows a hand above the brine, with winding channels and pools."""
    w = X-blato(D)
    line = np.abs(bd._fractal(.16*X+.4*bd._fractal(.5*X,.5*D,72,3),.13*D,71,2))
    z = .07*ease(w/.7)+.06*bd._fractal(.7*X,.7*D,73,4)*ease(w/.7)-.02
    z -= .34*ease(1.-line/.075)*ease((w-.5)/1.2)
    z -= .3*ease((bd._fractal(.11*X,.09*D,75,3)-.16)/.12)*ease((w-.8)/1.5)                 # pools
    return z-.1*ease((D-17.4)/1.4)


def blata(rng):
    """Marsh meadows at the edge of the pans, with channels, red glasswort and reeds."""
    pochva('Блато','8d8f50','b0a25e',(('Трева','6f7f41','93a058',(.7,.7,.7)),('Солянка','a34f42','c4805a',(1.2,1.2,1.2))),'6a5f4b',(2.4,2.4,2.4))
    ds = np.arange(-72.,19.8,.4)
    t = np.linspace(0.,1.,61)[:,None]
    a = blato(ds)+.85*_merki(ds)-.03
    b = np.maximum(a+2.,np.array([lens.reach(d)+3. for d in ds]))
    X = a+(b-a)*t
    D = np.broadcast_to(ds,X.shape)
    Z = blatna(X,D)
    mreja('Sedge meadow',X,D,Z,'Блато',Трева=.8*petna(X,D,77,.3),Солянка=.95*ease((.075-Z)/.09)*petna(X,D,79,.5)+.55*ease((1.6-X+a)/1.4),Мокро=ease((-.02-Z)/.05))
    X, D = X[::4,::3], D[::4,::3]
    mreja('Блато • вода',X-.3,D,0.*X-.09,'Tagus')
    for _ in range(640):
        d = rng.uniform(-60.,19.)
        x = float(blato(d))+rng.uniform(.5,1.)*rng.random()**.6*(lens.reach(d)+1.-float(blato(d)))
        z = float(blatna(np.array([x]),np.array([d]))[0])
        if not -.17 < z < .06 or abs(x-13.) < 1.6 and abs(d-4.5) < 1.8:
            continue
        k = float(_merki(d))
        stoj(x,d,max(-.1,z)-.02,rng.uniform(2.,3.1)*k,rng.uniform(.5,1.3)*k*1.6,rng)
    for _ in range(80):
        d = rng.uniform(-50.,19.)
        x = float(blato(d))+rng.uniform(.4,1.)*rng.random()*(lens.reach(d)-float(blato(d)))
        z = float(blatna(np.array([x]),np.array([d]))[0])
        if z > 0.:
            hrast('Macchia canopy • солянка',x,d,z,rng.uniform(.18,.36),rng.choice(('Солянка','Солянка','Тръстика')),rng,low=.45)


def stoj(x, d, z, h, r, rng, n=13, plumes=3):
    """A stand of reeds that grows out of the ground at a point."""
    f = Frame('Bank scrub • тръстика',x,d,z)
    first = len(f.parts.faces)
    trystika(f,0.,0.,h,r,rng,n,plumes)
    f.finish_crown(first)


def rastitelnost(rng):
    """Reeds along the canal and in corners of the pans, tufts on the dykes."""
    d = -60.
    while d < 10.9:
        k = float(_merki(d))
        if rng.random() < .8:
            stoj(float(pyt(d))+rng.uniform(5.1,5.7)*k,d,-.16,rng.uniform(1.6,2.6)*k,rng.uniform(.5,.9)*k,rng,10,3)
        if rng.random() < .3 and d < 10.8:
            stoj(float(lqv(d))-rng.uniform(.9,1.2)*k,d,-.16,rng.uniform(1.2,2.)*k,rng.uniform(.4,.7)*k,rng,8,2)
        d += rng.uniform(1.,2.4)*k
    for _ in range(170):
        i = rng.choice((0,1,2,4,5,6,6))
        d = rng.uniform(-52.,17.)
        if i < 3 and d > 10.6:
            continue
        k = float(_merki(d))
        x = float(granica(i,d))+rng.choice((-1,1))*(.5*shirini[i]-.18)*k
        if rng.random() < .55:
            hrast('Macchia canopy • дига',x,d,0.,rng.uniform(.28,.6)*k,rng.choice(('Солянка','Тръстика','Липа')),rng,low=.6)
        else:
            stoj(x,d,-.06,rng.uniform(.9,1.6)*k,rng.uniform(.25,.5)*k,rng,8,2)


# --- The bay ---------------------------------------------------------------------------------

def dqsno(d):
    """x of the edge of the land against the bay, also around the port."""
    return _kato(np.where(np.asarray(d,float) < 43.,bqlo(np.minimum(d,43.)),
                          np.interp(d,(43.,44.4,46.2,49.8,50.1,54.,60.,68.,78.,88.,101.),(-2.2,-2.2,-6.,-6.2,-1.2,-.4,1.5,2.6,3.,3.4,3.6))),d)


# What is under way, as (x, d, heading, length, strength of the wake).
pytuvat = [(-13.4,24.2,196.,1.1,.7), (-17.4,38.,160.,1.5,.6), (-10.6,40.4,20.,1.3,.6), (-21.,57.,185.,1.6,.4)]


def more_material():
    """The Black Sea: green over the sand, blue further out, with the wind on it and the path of the low sun."""
    tree = material('Fjord').node_tree
    g = bd._Graph(material('Fjord'))
    bs, bump = g.bs, tree.nodes['Bump']
    bump.inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('125477')
    ramp.color_ramp.elements[1].color = color('2b83a4')
    out = ramp.outputs[0]
    field = lambda label, socket='Fac': g.node('Attribute',attribute_name=label).outputs[socket]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    back = g.node('VectorMath',field('Наклон','Vector'),tuple(xyz(0.,1.,0.)),g.node('NewGeometry').outputs['Normal'],operation='MULTIPLY_ADD').outputs[0]
    g.set(bump.inputs['Normal'],g.node('VectorMath',back,operation='NORMALIZE').outputs[0])
    for label,tone in (('Плитко','6fbfae'),('Вятър','74abc4')):
        out = g.blend(field(label),out,color(tone))
    g.set(bs.inputs['Base Color'],out)
    def grain(scale, low, high):
        at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],scale,operation='MULTIPLY').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,1.,2.8).outputs['Fac'],low,high).outputs[0]
    path = g.node('MixRGB',None,field('Залез'),field('Изгрев'))
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.55,'evening':1.2,'dusk':.16}.get(phase,0.)),frame)
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',path.outputs[0],grain((2.6,2.6,1.),.5,.66)))
    foam = field('Пяна')
    lace = g.math('SMOOTH_MIN',g.math('MULTIPLY',foam,grain((3.2,3.2,1.),.2,.5)),g.math('MULTIPLY',foam,grain((10.,10.,1.),.26,.46)),.1)
    surf = g.node('MixShader',lace,bs.outputs[0],g.node('BsdfDiffuse',color('f4fbfa')).outputs[0])
    tree.links.new(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def dira(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in pytuvat:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(.12+.03*back))**2)*np.exp(-back/(1.3*l))*(s < .42*l)
        trail = np.exp(-(v/(.12+.1*l+.08*back))**2)*np.exp(-back/(2.2*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def zaliv():
    """The Bay of Burgas from the beach to the horizon."""
    more_material()
    ds = np.concatenate((np.arange(-36.,-8.,.8),np.arange(-8.,43.,.36),np.arange(43.,54.,.7),np.arange(54.,100.1,1.7),[kraj]))
    ds = np.unique(np.round(ds,4))
    a = np.array([-lens.reach(d)-3. for d in ds])
    b = np.maximum(a+2.,dqsno(ds)+np.interp(ds,(40.,46.,60.,100.),(1.,1.8,2.2,2.4)))
    t = np.linspace(0.,1.,171)[:,None]
    X = a+(b-a)*t
    D = np.broadcast_to(ds,X.shape)
    off = dqsno(ds)-X+0.*D
    beach = (ds < 43.)*1.
    Z = .012*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
    Z = Z*np.interp(D,(-30.,20.,40.,70.),(1.,.8,.4,.1))
    foam = np.zeros(X.shape)
    for reach,h,share,phase in ((.5,.03,.8,.4),(1.35,.04,.75,2.1),(2.6,.045,.5,4.4)):
        q = (off-reach*(1.+.16*np.sin(.5*D+phase)+.1*np.sin(1.1*D+2.3*phase)))/.7
        whole = np.clip(.5+.8*np.sin(.41*D+1.7*phase)+.4*np.sin(.97*D+phase),0.,1.)*beach
        crest = np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.5)**2))
        Z = Z+h*crest*(.4+.6*whole)*(off > 0.)*beach
        foam = np.maximum(foam,share*whole*np.exp(-((q+.06)/.17)**2))
    foam = np.maximum(foam,np.exp(-((off+.05+.08*np.sin(1.7*D)+.05*np.sin(3.9*D))/.15)**2)*beach)
    foam = np.maximum(foam,dira(X,D))
    u = X*np.array([lens.scale(d,more(d)) for d in ds])
    away = np.clip((D-20.)/60.,0.,1.)
    spots = petna(X,D,81,.17)
    slope = np.array([(more(d+.2)-more(d-.2))/.4 for d in ds])
    mreja('Бургаски залив',X,D,more(ds)+Z,'Fjord',
          Пяна=np.clip(foam,0.,1.),
          Плитко=np.clip(.86*np.exp(-np.maximum(0.,off)/(2.2+2.4*spots))*np.interp(D,(38.,46.),(1.,.35)),0.,1.),
          Вятър=np.clip((.1+.3*away)*(.5+.5*np.sin(.5*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.27*D-.05*X+1.))+.18*away,0.,.55),
          Наклон=np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)),
          **{label:np.exp(-((u-at)/.95)**2)*np.interp(D,(-20.,20.,60.,100.),(.5,.8,1.,.9)) for label,at in (('Залез',sunset),('Изгрев',sunrise))})


# --- Land behind the pans --------------------------------------------------------------------

def ezero(X, D):
    """Share of Lake Burgas at a point. It lies far to the right."""
    u = X*np.interp(D,(20.,60.,100.),(.89,.72,.6))
    edge = 14.9+.7*np.sin(.13*D+.6)+.5*np.sin(.31*D)
    return ease((u-edge)/.5)*ease((D-43.5-.6*np.sin(.5*X))/1.6)*ease((82.-D+.8*np.sin(.4*X))/1.6)


def zemq_jug():
    """Land from the southern dyke to the far shore of the town: meadow, park, paving, and further out one tone of green."""
    pochva('Бряг','8b9a58','adb06c',(('Плочки','c9bca4','b2a48d',(.5,.5,.5)),('Пясъчно','cdb68c','b59a70',(.9,.9,.9))))
    ds = np.unique(np.round(np.concatenate((np.arange(18.1,44.,.55),[43.,44.4,46.2,49.8,50.1],np.arange(52.,100.,2.),[kraj])),4))
    n = 72
    t = np.linspace(0.,1.,n)
    right = np.array([lens.reach(d)+3. for d in ds])
    left = np.where(ds < 43.,teras(ds)+.32,dqsno(ds))
    X = np.concatenate(((np.where(ds < 43.,teras(ds)-.06,dqsno(ds)-.02))[None,:],left+(right-left)*(t[:,None]**1.25)))
    D = np.broadcast_to(ds,X.shape)
    Z = susha(ds)-.05+0.*X
    Z[0] = np.where(ds < 43.,plazh_gore(ds)-.05,more(ds)-.2)
    front = ease((18.7-D)/.5)*(X > lqv(18.)-.4)
    Z = Z-.4*front-.3*ezero(X,D)
    garden = ease((pyt(D)-X)/.5)*(D < 36.)
    paved = np.clip(ease((D-21.5)/3.)*ease((X-pyt(D)-.4)/.5)*(1.-.9*ease((D-34.)/20.))+.85*np.exp(-((X-6.4)/2.4)**2-((D-23.2)/1.3)**2),0.,1.)
    ob = mreja('Bank',X,D,Z,'Бряг',Плочки=paved*(1.-garden),Пясъчно=.7*garden*petna(X,D,85,.5)+.5*ease((20.5-D)/1.5))
    # Lake Burgas, a pale sheet beyond the station.
    ds = np.arange(42.5,84.,1.)
    t = np.linspace(0.,1.,40)[:,None]
    a, b = 13.6/np.interp(ds,(20.,60.,100.),(.89,.72,.6)), np.array([lens.reach(d)+3. for d in ds])
    X = a+(b-a)*t
    D = np.broadcast_to(ds,X.shape)
    wet = ezero(X,D) > .3
    use = wet[:-1,:-1] | wet[1:,:-1] | wet[1:,1:] | wet[:-1,1:]
    mreja('Бургаско езеро',X,D,susha(ds)-.13+0.*X,'Tagus',use)


# --- The cathedral, the station and the blocks -----------------------------------------------

def arka(x, z, w, h, n=7):
    """Outline of an arched opening w wide and h high with its foot at z, anticlockwise."""
    r = .5*w
    return [(x-r,z),(x+r,z)]+[(x+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def prozorec(f, x, z, w, h, pane, trim='Камък светъл', rim=.04, deep=.035, bars=1, round_=True):
    """A window with its surround, in the wall plane d=0."""
    if round_:
        f.prism(arka(x,z-.6*rim,w+2*rim,h+1.6*rim),-deep,deep+.004,trim)
        f.face([(a,-deep-.006,b) for a,b in arka(x,z,w,h)],pane)
    else:
        f.box(x,-.5*deep,z+.5*h,w+2*rim,deep,h+2*rim,trim)
        panel(f,x,-deep-.006,z+.5*h,w,h,pane)
    for i in range(bars):
        f.box(x+w*((i+1)/(bars+1)-.5),-deep-.01,z+.47*h,.014,.01,.94*h,trim)
    f.box(x,-deep-.01,z+.55*h,.96*w,.01,.014,trim)


def strana(f, s, h):
    """The frame of a side wall at x = s h. A depth d of the building is s d along it."""
    return f.child(s*h,0.,0.,90.*s)


def kryst(f, x, d, z, h, mat='Злато'):
    f.lump(x,d,z+.08*h,.1*h,.1*h,.1*h,mat,n=7)
    f.box(x,d,z+.55*h,.07*h,.07*h,.9*h,mat)
    f.box(x,d,z+.68*h,.46*h,.07*h,.07*h,mat)


def kube(f, x, d, z, r, h, mat='Купол', n=12, ribs=True):
    """A dome with a slight point and its ribs."""
    rows = [(0.,1.04),(.12,1.03),(.34,.95),(.56,.78),(.74,.56),(.88,.32),(1.,.1)]
    lathe(f,[(z+a*h,r*b) for a,b in rows],mat,n,0.,True,x,d)
    if ribs:
        for i in range(n):
            a = 2*pi*i/n
            f.line([(x+1.012*r*b*cos(a),d+1.012*r*b*sin(a),z+q*h) for q,b in rows],.016,mat,n=4)


hram = 4.75,22.3,50.,1.08                                              # the west door of the cathedral: x, d, bearing and scale


def katedrala(rng):
    """Saints Cyril and Methodius: three naves, two towers beside the west front and a dome over the crossing."""
    f = Metri('Катедрала',*hram[:2],susha(23.6)+.02,hram[2],hram[3])
    W, T, R = 'Камък', 'Камък светъл', 'Купол'
    glass = lambda: stykla[rng.choice((3,4,5,3))]
    f.box(0.,2.25,.05,3.05,4.9,.16,'Цокъл')
    f.box(0.,2.4,.8,2.6,4.2,1.4,W)                                       # aisles
    f.box(0.,2.4,1.2,1.44,4.4,2.4,W)                                      # nave
    f.box(0.,2.95,1.2,3.06,1.26,2.4,W)                                    # transept
    for z,w,l,h,o in ((1.47,2.6,4.2,.09,.07),(2.37,1.44,4.4,.1,.07)):
        f.box(0.,2.4,z,w+2*o,l+2*o,h,T)
        f.box(0.,2.4,z-.1,w+.05,l+.05,.05,T)
    f.box(0.,2.95,2.37,3.2,1.4,.1,T)
    for s in (-1,1):                                                      # lean-to roofs of the aisles
        quad = [(s*1.38,.3,1.52),(s*1.38,4.52,1.52),(s*.72,4.52,1.86),(s*.72,.3,1.86)]
        f.face(quad if s > 0 else quad[::-1],R)
        f.face([(s*1.38,4.52,1.5),(s*.72,4.52,1.86),(s*.72,4.52,1.5)] if s > 0 else [(s*1.38,4.52,1.5),(s*.72,4.52,1.5),(s*.72,4.52,1.86)],W)
    # Gabled roofs of the nave and the transept.
    for a,b,quarter in (((0.,.16),(4.5,1.56),False),((2.95,0.),(3.3,1.4),True)):
        g = f.child(0.,2.4,2.42,90.) if not quarter else f.child(0.,2.95,2.42)
        l, w = b
        for s in (-1,1):
            quad = [(-.5*l,s*.54*w,-.02),(.5*l,s*.54*w,-.02),(.5*l,0.,.5),(-.5*l,0.,.5)]
            g.face(quad if s < 0 else quad[::-1],R)
        for s in (-1,1):
            tri = [(s*.5*(l-.1),-.5*w,0.),(s*.5*(l-.1),.5*w,0.),(s*.5*(l-.1),0.,.46)]
            g.face(tri if s > 0 else tri[::-1],W)
        for i in range(int(l/.3)):                                        # standing seams
            u = (i+.5)/int(l/.3)*l-.5*l
            for s in (-1,1):
                g.beam((u,s*.54*w,-.01),(u,0.,.51),.018,.02,R)
    for s in (-1,1):
        g = strana(f,s,1.3)
        for v in (.98,1.42,1.86,4.05):
            prozorec(g,s*v,.42,.2,.78,glass())
        for v in (.76,1.2,1.64,2.08,3.82,4.3):
            g.box(s*v,-.03,.78,.07,.06,1.3,T)
        g = strana(f,s,.72)
        for v in (.9,1.3,1.7,2.1,3.9,4.2):
            prozorec(g,s*v,1.93,.13,.33,glass(),rim=.025,bars=0)
        g = strana(f,s,1.53)                                              # the ends of the transept
        u = s*2.95
        for v,h in ((-.32,1.05),(0.,1.32),(.32,1.05)):
            prozorec(g,u+v,.62,.22,h,glass())
        for v in (-.58,.58):
            g.box(u+v,-.03,1.18,.12,.07,2.3,T)
        g.prism([(u+.16*cos(2*pi*i/12),2.55+.16*sin(2*pi*i/12)) for i in range(12)],-.02,.03,T)
        g.face([(u+.11*cos(2*pi*i/12),-.026,2.55+.11*sin(2*pi*i/12)) for i in range(12)],glass())
        g.box(u,-.04,.3,.42,.08,.62,T)
        panel(g,u,-.09,.28,.26,.5,'Врата')
        kryst(f,s*1.5,2.95,2.9,.34)
    # The drum with its twelve windows and the great dome.
    c, r = (0.,2.95), .78
    f.box(*c,2.6,1.7,1.6,.36,W)
    f.box(*c,2.8,1.78,1.68,.07,T)
    lathe(f,[(2.7,r),(3.52,r)],W,12,pi/12,False,*c)
    lathe(f,[(3.5,r+.03),(3.56,r+.1),(3.64,r+.1),(3.66,r+.02)],T,12,pi/12,True,*c)
    lathe(f,[(2.83,r+.05),(2.9,r+.05),(2.92,r)],T,12,pi/12,False,*c)
    for i in range(12):
        g = f.child(*c,0.,30.*i)
        g = g.child(0.,-r*cos(pi/12),0.)
        prozorec(g,0.,2.98,.16,.43,glass(),rim=.028,bars=0)
        g.box(r*sin(pi/12),0.,3.18,.06,.09,.66,T)
    kube(f,*c,3.65,r+.05,.88)
    lathe(f,[(4.48,.17),(4.52,.17),(4.54,.115),(4.72,.115),(4.74,.15),(4.77,.15)],T,8,None,True,*c)
    kube(f,*c,4.77,.13,.16,n=8,ribs=False)
    kryst(f,*c,4.92,.34)
    # Two towers beside the front, square below and eight-sided at the top.
    for s in (-1,1):
        x, d = s*1.06, .42
        g = f.child(x,d,0.)
        g.box(0.,0.,1.62,.78,.78,3.24,W)
        for z,h,o in ((1.47,.1,.07),(2.37,.1,.07),(3.24,.12,.09)):
            g.box(0.,0.,z,.78+2*o,.78+2*o,h,T)
        for k in range(4):
            h = g.child(0.,0.,0.,90.*k).child(0.,-.39,0.)
            for q in (-.34,.34):
                h.box(q,-.02,1.6,.09,.06,3.1,T)
            prozorec(h,0.,.5,.2,.7,glass())
            prozorec(h,0.,1.68,.18,.5,glass())
            for q in (-.13,.13):                                          # belfry
                h.prism(arka(q,2.5,.24,.62),-.03,.034,T)
                h.face([(a,-.036,b) for a,b in arka(q,2.53,.17,.55)],'Сянка')
            h.box(0.,-.05,2.52,.6,.07,.05,T)
        lathe(g,[(3.3,.36),(3.62,.36)],W,8)
        for k in range(8):
            h = g.child(0.,0.,0.,45.*k).child(0.,-.36*cos(pi/8),0.)
            h.face([(a,-.006,b) for a,b in arka(0.,3.36,.13,.22)],'Сянка')
        lathe(g,[(3.6,.38),(3.64,.42),(3.7,.42),(3.71,.38)],T,8)
        kube(g,0.,0.,3.7,.38,.5,n=8)
        kryst(g,0.,0.,4.18,.36)
        g.lump(0.,0.,2.72,.12,.12,.14,'Злато',n=8)
    # The west front between them, with a deep portal, a rose window and its steps.
    f.box(0.,.12,1.2,1.36,.3,2.4,W)
    g = f.child(0.,-.03,0.)
    g.prism([(-.72,2.4),(.72,2.4),(0.,2.98)],0.,.3,W)
    for s in (-1,1):
        g.beam((s*.8,-.03,2.38),(0.,-.03,3.04),.07,.2,T)
    g.box(0.,-.02,1.47,1.36,.08,.09,T)
    g.prism([(.33*cos(2*pi*i/20),1.98+.33*sin(2*pi*i/20)) for i in range(20)],-.04,.05,T)
    g.face([(.27*cos(2*pi*i/20),-.046,1.98+.27*sin(2*pi*i/20)) for i in range(20)],stykla[5])
    for i in range(6):
        g.beam((.27*cos(pi*i/6),-.055,1.98+.27*sin(pi*i/6)),(-.27*cos(pi*i/6),-.055,1.98-.27*sin(pi*i/6)),.018,.012,T)
    for i,(w,h) in enumerate(((.9,1.2),(.74,1.08),(.58,.96))):
        g.prism(arka(0.,.16,w,h,9),-.05-.035*i,.06+.035*i,(T,W,T)[i])
    g.face([(a,-.126,b) for a,b in arka(0.,.18,.42,.82,9)],'Врата')
    g.box(0.,-.13,.54,.015,.01,.66,'Злато')
    g.box(0.,-.13,.74,.4,.012,.02,'Злато')
    for s in (-1,1):
        for q in (.3,.4):
            g.tube((s*q,-.15,.16),(s*q,-.15,.72),.028,'Камък светъл',n=7)
            g.box(s*q,-.15,.75,.08,.1,.06,T)
    kryst(f,0.,.1,3.,.36)
    for i in range(5):
        f.box(0.,-.32-.09*(4-i),.02+.035*i-.05,1.7-.06*i,.3+.18*(4-i),.1,'Плочи')
    # Three apses at the back.
    for x,r,h,up in ((0.,.64,1.85,.42),(-.98,.3,1.2,.24),(.98,.3,1.2,.24)):
        n = 10
        rim = [(x+r*cos(pi*i/n),4.5+r*sin(pi*i/n)) for i in range(n+1)]
        for p,q in zip(rim,rim[1:]):
            f.face([(*p,0.),(*q,0.),(*q,h),(*p,h)],W)
            e = lambda v,k: (x+(v[0]-x)*k,4.5+(v[1]-4.5)*k)
            f.face([(*e(p,1.1),h),(*e(q,1.1),h),(x,4.5,h+up)],R)
            f.face([(*e(p,1.1),h-.07),(*e(q,1.1),h-.07),(*e(q,1.1),h),(*e(p,1.1),h)],T)
        for i in (1,3,5,7,9) if r > .5 else (3,7):
            a = pi*i/n
            g = f.child(x+r*cos(a)*.985,4.5+r*sin(a)*.985,0.,degrees(a)+90.)
            prozorec(g,0.,.55*h-.3,.15,.4*h,glass(),rim=.025,bars=0)
    for at,to,w in (((2.6,-1.4,.35),(.6,.2,2.2),46.),((-3.,1.2,.35),(-.8,2.6,2.),44.),((-2.6,-1.6,.3),(-.6,.2,2.),30.),((-3.6,-1.8,1.9),(0.,2.9,3.9),40.)):
        f.light('Катедрала • прожектор',at,w,.35,'ffc27e',to)


def chasovnik(f, x, z, r, d=0.):
    """A clock with black hands."""
    ring = lambda k, y: [(x+k*r*cos(2*pi*i/18),y,z+k*r*sin(2*pi*i/18)) for i in range(18)]
    f.prism([(a,b) for a,_,b in ring(1.16,0.)],d-.03,.035,'Бяло')
    f.face(ring(1.,d-.036),'Циферблат')
    for a,l,w in ((60.,.56,.1),(-42.,.82,.07)):
        a = radians(a)
        f.beam((x-.12*r*cos(a),d-.045,z-.12*r*sin(a)),(x+l*r*cos(a),d-.045,z+l*r*sin(a)),w*r,.01,'Черно')


def gara(rng):
    """The railway station: two storeys in pale yellow, with a rectangular clock tower in the middle."""
    f = Metri('Гара',8.55,26.2,susha(26.4)+.02,7.,1.1)
    Y, T = 'Мазилка жълта', 'Мазилка бяла'
    pane = lambda: styklo(rng,True)
    def krilo(x, w, l, d0, h, rise, bays, big=False):
        f.box(x,d0+.5*l,.5*h,w,l,h,Y)
        f.box(x,d0+.5*l,.06,w+.06,l+.06,.12,'Цокъл')
        for z,o,t in ((.66,.035,.05),(h-.02,.08,.09)):
            f.box(x,d0+.5*l,z,w+2*o,l+2*o,t,T)
        g = f.child(x,d0,0.)
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            prozorec(g,u,.17,.17,.4,pane(),T,rim=.03,bars=1)
            prozorec(g,u,.8,.15,.3,pane(),T,rim=.026,bars=1,round_=big)
        for i in range(bays+1):
            g.box(w*(i/bays-.5)*(1.-.05/w),-.018,.62,.05,.04,1.15,T)
        for s in (-1,1):
            e = strana(f.child(x,d0,0.),s,.5*w)
            for i in range(max(1,round(l/.45))):
                u = s*l*(i+.5)/max(1,round(l/.45))
                prozorec(e,u,.17,.17,.4,pane(),T,rim=.03)
                prozorec(e,u,.8,.15,.3,pane(),T,rim=.026,round_=False)
        o = .1                                                            # hipped roof
        a, b, k = .5*w+o, .5*l+o, max(0.,.5*w-.5*l)
        c = d0+.5*l
        rim = [(x-a,c-b,h+.03),(x+a,c-b,h+.03),(x+a,c+b,h+.03),(x-a,c+b,h+.03)]
        p, q = (x-k,c,h+.03+rise), (x+k,c,h+.03+rise)
        f.shape(rim+[p,q],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Керемиди')
    krilo(-1.25,1.5,.85,.1,1.22,.32,5)
    krilo(1.25,1.5,.85,.1,1.22,.32,5)
    krilo(-2.2,.62,1.1,-.06,1.32,.3,2,True)
    krilo(2.2,.62,1.1,-.06,1.32,.3,2,True)
    # The middle: three tall arches below, the square shaft of the clock tower above.
    f.box(0.,.42,.74,1.3,1.1,1.48,Y)
    f.box(0.,.42,.06,1.36,1.16,.12,'Цокъл')
    f.box(0.,.42,1.46,1.46,1.26,.1,T)
    f.box(0.,.42,.9,1.36,1.16,.05,T)
    g = f.child(0.,-.13,0.)
    for i in (-1,0,1):
        prozorec(g,.38*i,.14,.24,.62,pane() if i else 'Врата',T,rim=.035)
        prozorec(g,.38*i,1.02,.17,.32,pane(),T,rim=.03)
    for i in range(4):
        g.box(.38*(i-1.5),-.03,.78,.07,.06,1.36,T)
    g.box(0.,-.24,.86,1.4,.42,.04,'Ламарина')
    for s in (-1,1):
        g.tube((s*.64,-.4,0.),(s*.64,-.4,.85),.02,'Желязо',n=5)
    f.box(0.,.42,2.05,.96,.76,1.2,Y)
    for z,o,h in ((1.6,.05,.06),(2.62,.09,.1)):
        f.box(0.,.42,z,.96+2*o,.76+2*o,h,T)
    t = f.child(0.,.42,0.)
    for k,(w,l) in enumerate(((.96,.76),(.76,.96),(.96,.76),(.76,.96))):
        h = t.child(0.,0.,0.,90.*k).child(0.,-.5*l,0.)
        chasovnik(h,0.,2.2,.2)
        for s in (-1,1):
            h.box(s*(.5*w-.05),-.015,2.08,.08,.04,1.02,T)
        for i in (-1,0,1):                                                # the open top storey
            h.prism(arka(.24*i*w/.76,2.7,.17,.3),-.02,.024,T)
            h.face([(a,-.026,b) for a,b in arka(.24*i*w/.76,2.72,.12,.25)],'Сянка')
    f.box(0.,.42,2.84,.84,.64,.36,Y)
    f.box(0.,.42,3.04,1.02,.82,.07,T)
    f.shape([(-.52,0.,3.07),(.52,0.,3.07),(.52,.84,3.07),(-.52,.84,3.07),(-.12,.42,3.32),(.12,.42,3.32)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Керемиди')
    f.tube((0.,.42,3.3),(0.,.42,3.72),.014,'Бяло',n=5)
    f.lump(0.,.42,3.73,.03,.03,.03,'Злато',n=6)
    for at,to,w in (((-1.4,-1.3,.25),(-.9,.1,.9),20.),((1.4,-1.3,.25),(.9,.1,.9),20.),((0.,-1.5,1.),(0.,.1,2.3),24.)):
        f.light('Гара • прожектор',at,w,.3,'ffc27e',to)


def blok(x, d, turn, w, l, floors, rng, wall='Панел', accent='Мазилка бяла', storey=.37, name='Блокове'):
    """A block of flats of concrete panels: balconies in front, joints between the panels, lift houses on the roof."""
    f = Frame(name,x,d,susha(d)-.02,turn)
    h = floors*storey
    f.box(0.,.5*l,.5*h+.1,w,l,h+.2,wall)
    f.box(0.,.5*l,.12,w+.06,l+.06,.26,'Цокъл')
    bays = max(3,round(w/.44))
    p = w/bays
    for q in range(floors):
        z = .28+storey*q
        f.box(0.,.5*l,z+storey-.03,w+.016,l+.016,.02,accent)
        for i in range(bays):
            u = p*(i+.5)-.5*w
            if i%3 == 1:
                f.box(u,-.075,z+.02,.92*p,.18,.03,accent)
                f.box(u,-.17,z+.1,.92*p,.02,.15,rng.choice((accent,accent,'Мазилка зелена','Мазилка праскова','Ламарина','Светлосиньо')))
                panel(f,u,-.012,z+.17,.74*p,.27,styklo(rng))
            else:
                f.box(u,-.004,z+.18,.6*p,.02,.23,'Бяло')
                panel(f,u,-.018,z+.18,.5*p,.19,styklo(rng))
        for s in (-1,1):
            g = strana(f,s,.5*w)
            for v in (.28,.72):
                g.box(s*v*l,-.004,z+.18,.24,.02,.22,'Бяло')
                panel(g,s*v*l,-.018,z+.18,.19,.18,styklo(rng))
    f.box(0.,.5*l,h+.23,w+.08,l+.08,.08,accent)
    for i in range(max(1,round(w/2.2))):
        u = w*((i+.5)/max(1,round(w/2.2))-.5)
        f.box(u,.55*l,h+.42,.62,.5,.36,wall)
        f.box(u,.55*l,h+.61,.7,.58,.04,accent)
        f.tube((u+.2,.5*l,h+.6),(u+.2,.5*l,h+1.05),.012,'Желязо',n=4)
    return h


# --- The Sea Garden, the pier and the beach --------------------------------------------------

def gradina(rng):
    """The Sea Garden on its terrace above the beach: pines, limes, paths, and the white Casino at its edge."""
    casino = -5.5,28.
    placed = []
    def free(x, d, r):
        if hypot((x-casino[0])/1.7,(d-casino[1]+.5)/1.5) < 1. or any(hypot(x-a,d-b) < .62*(r+s) for a,b,s in placed):
            return False
        return True
    tries = 0
    while len(placed) < 74 and tries < 4000:
        tries += 1
        d = rng.uniform(15.6,41.)
        a, b = float(teras(d))+.55, float(pyt(d))-5.2*float(_merki(d)) if d < 34. else float(pyt(d))-1.6
        if b < a+.3:
            continue
        x = rng.uniform(a,b)
        h = rng.uniform(1.,1.55)*float(np.interp(d,(15.,24.,41.),(1.1,1.,.72)))
        if not free(x,d,.42*h):
            continue
        placed.append((x,d,.42*h))
        z = susha(d)-.05
        if rng.random() < .42:
            bor(x,d,z,1.12*h,rng)
        else:
            dyrvo(x,d,z,h,rng,name='Crown clusters • Морска градина')
    for _ in range(60):
        d = rng.uniform(15.,42.)
        hrast('Macchia canopy • терасата',float(teras(d))+rng.uniform(.0,.32),d,.5*(plazh_gore(d)+susha(d)),rng.uniform(.14,.27),rng.choice(('Липа','Бор','Липа')),rng,low=.7)
    # The Casino, a white pavilion of two storeys with columns towards the sea and the pans.
    f = Frame('Казино',casino[0],casino[1],susha(27.5)-.02,-24.)
    W, T = 'Мазилка бяла', 'Бяло'
    f.box(0.,.55,.05,2.3,1.5,.12,'Цокъл')
    f.box(0.,.7,.42,1.7,.9,.7,W)
    f.box(0.,.7,.8,2.14,1.36,.07,T)
    f.box(0.,.72,1.08,1.2,.76,.5,W)
    f.box(0.,.72,1.36,1.4,.96,.08,T)
    f.box(0.,.72,1.46,.8,.56,.14,W)
    f.box(0.,.72,1.55,.92,.68,.05,T)
    for i in range(9):
        u = (i-4)*.25
        f.tube((u,.08,.1),(u,.08,.78),.032,T,n=7)
        f.box(u,.08,.9,.03,.03,.15,T)
    f.box(0.,.06,.98,2.08,.025,.025,T)
    for s in (-1,1):
        for i in range(1,5):
            f.tube((s*1.,.08+.29*i,.1),(s*1.,.08+.29*i,.78),.032,T,n=7)
        f.box(s*1.02,.66,.98,.025,1.2,.025,T)
        g = strana(f,s,.85)
        for v in (.5,.9):
            prozorec(g,s*v,.16,.2,.46,styklo(rng,True),T,rim=.02)
    g = f.child(0.,.25,0.)
    for i in range(6):
        prozorec(g,(i-2.5)*.27,.14,.17,.48,styklo(rng,True),T,rim=.022)
    g = f.child(0.,.34,0.)
    for i in range(4):
        prozorec(g,(i-1.5)*.27,.92,.15,.3,styklo(rng,True),T,rim=.022)
    f.light('Казино • лампа',(0.,-.9,.4),16.,.3,'ffc27e',(0.,.4,.7))


def most(rng):
    """The long pier below the Sea Garden, with its lamps, its strollers and the platform at its head."""
    a, b = (-5.6,31.7), (-9.8,30.7)
    long, turn = hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))
    f = Frame('Мостът',a[0],a[1],more(30.5),turn)
    z, half = .42, .16
    f.box(.5*long,0.,z,long+.1,2*half,.055,'Бетон')
    f.box(.5*long,0.,z-.06,long,.12,.08,'Бетон')
    n = 15
    for i in range(n):
        x = long*(i+.6)/n
        for s in (-1,1):
            f.tube((x,s*.11,-.3),(x,s*.11,z-.03),.022,'Бетон',n=6)
        f.box(x,0.,z-.05,.05,.3,.05,'Бетон')
    f.box(long+.35,0.,z,.95,.8,.07,'Бетон')
    f.box(long+.35,0.,z-.16,.7,.55,.1,'Бетон')
    for x in (.05,.35,.65):
        for s in (-1,1):
            f.tube((long+x,s*.3,-.3),(long+x,s*.3,z-.03),.028,'Бетон',n=6)
    for s in (-1,1):
        for q in (.05,.1):
            f.box(.5*long,s*half,z+.02+q,long,.008,.008,'Бяло')
        for i in range(30):
            f.box(long*(i+.5)/30,s*half,z+.075,.01,.01,.1,'Бяло')
        f.box(long+.35,s*.4,z+.12,.95,.01,.01,'Бяло')
    f.box(long+.82,0.,z+.12,.01,.8,.01,'Бяло')
    for i in range(9):
        x = long*(i+.5)/9
        s = 1 if i%2 else -1
        f.tube((x,s*.14,z),(x,s*.14,z+.42),.009,'Бяло',n=5)
        f.lump(x,s*.14,z+.44,.024,.024,.024,'Лампа',n=6)
        if i%3 == 1:
            f.light('Мостът • лампа',(x,s*.14,z+.6),1.6,.05)
    for i in range(17):
        x = rng.uniform(.3,long+.6)
        chovek(Metri('Мостът • хора',a[0]+x*cos(radians(turn)),a[1]+x*sin(radians(turn))+rng.uniform(-.1,.1),more(30.5)+z+.03,rng.uniform(0.,360.),.12),rng)


def kola(f, paint):
    """A parked car in real metres, its bonnet towards +x."""
    loft(f,[[(x*l,s*w,z) for x,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,l,w in ((.28,2.02,.8),(.55,2.12,.86),(.86,2.02,.84))],paint)
    loft(f,[[(-.1+x*l,s*w,z) for x,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,l,w in ((.86,1.32,.76),(1.36,.86,.64))],'Прозорец 1')
    f.box(-.1,0.,1.4,1.7,1.26,.07,paint)
    for u in (-1.28,1.3):
        for s in (-1,1):
            f.tube((u,s*.68,.32),(u,s*.88,.32),.32,'Гума',n=9)
    for s in (-1,1):
        f.box(2.08,s*.56,.62,.08,.3,.16,'Бяло')
        f.box(-2.08,s*.56,.66,.08,.3,.14,'Червено')


def chadyr(f, tone, other, h=2.2, r=1.25):
    """A beach umbrella in two colours."""
    f.tube((0.,0.,0.),(0.,0.,h),.035,'Бяло',n=4)
    n = 8
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        tri = [(r*cos(a),r*sin(a),h-.38),(r*cos(b),r*sin(b),h-.38),(0.,0.,h+.1)]
        f.face(tri,tone if i%2 else other)
        f.face(tri[::-1],tone if i%2 else other)


def plazhna(rng):
    """Umbrellas, bathers and a life guard's tower on the sand, and cars along the road."""
    for i in range(66):
        d = rng.uniform(-30.,41.)
        k = float(_merki(d)) if d < 23. else .15
        a, b = float(bqlo(d)), float(teras(d))
        t = rng.uniform(.34,.8)
        x = a+(b-a)*t
        z = more(d)+(plazh_gore(d)-more(d))*t**.8+.01
        f = Metri('Плаж',x,d,z,rng.uniform(0.,360.),k)
        tone = rng.choice((('Червено','Бяло'),('Синьо','Бяло'),('Жълто','Бяло'),('Оранжево','Жълто'),('Тюркоаз','Бяло')))
        chadyr(f,*tone)
        for s in (-1,1):
            if rng.random() < .75:
                g = f.child(s*1.1,-.3,0.,rng.uniform(-14.,14.))
                g.box(0.,0.,.2,.62,1.8,.08,rng.choice(('Бяло','Светлосиньо',tone[0])))
                if rng.random() < .55:
                    skin = rng.choice(('Кожа','Кожа тъмна'))
                    g.box(0.,.1,.32,.36,1.,.16,skin)
                    g.lump(0.,.78,.36,.12,.14,.11,rng.choice(('Коса','Коса светла')),n=6)
        if rng.random() < .5:
            chovek(f.child(rng.uniform(-3.,-2.),rng.uniform(-2.,2.),0.,rng.uniform(0.,360.)),rng,cloth='Кожа',legs='Кожа',skin='Кожа',swim=rng.choice(('Червено','Синьо','Тюркоаз','Жълто','Черно','Розово')))
    for d in (4.,20.):
        k = float(_merki(d))
        x = float(bqlo(d))+.32*(float(teras(d))-float(bqlo(d)))
        f = Metri('Плаж • спасителна кула',x,d,more(d)+.12,20.,k)
        for u in (-.8,.8):
            for v in (-.8,.8):
                f.beam((1.2*u,1.2*v,-.3),(.9*u,.9*v,2.4),.12,.12,'Бяло')
        f.box(0.,0.,2.4,2.2,2.2,.12,'Бяло')
        f.box(0.,.2,3.2,1.5,1.3,1.5,'Бяло')
        panel(f,0.,-.47,3.4,1.1,.7,'Прозорец 1')
        lathe(f,[(3.95,1.35),(4.6,.1)],'Червено',4,pi/4,True,0.,.2)
    paints = 'Бяло','Червено','Синьо','Сиво','Тъмносиво','Тюркоаз','Бяло','Черно','Жълто','Светлосиньо'
    d = -46.
    while d < 12.:                                                         # beside the road, where the beach begins
        k = float(_merki(d))
        if rng.random() < .62 and not -9.5 < d < -6.:
            a = atan2(1.,float(pyt(d+.5)-pyt(d-.5)))
            kola(Metri('Коли',float(pyt(d))-4.85*k,d,.01,degrees(a),k),rng.choice(paints))
        d += 5.6*k
    for d in (-57.,-43.,-31.,-20.5,-11.5,-3.5,3.8,10.2,15.8):
        k = float(_merki(d))
        a = degrees(atan2(1.,float(pyt(d+.5)-pyt(d-.5))))
        f = Metri('Лампи • крайбрежен път',float(pyt(d))+4.35*k,d,0.,a,k)
        f.tube((0.,0.,0.),(0.,0.,7.2),.09,'Стомана',.06,n=6)
        f.line([(0.,0.,7.15),(0.,.8,7.5),(0.,1.7,7.55)],.05,'Стомана',n=5)
        f.box(0.,2.,7.52,.3,.8,.1,'Стомана')
        f.box(0.,2.,7.45,.22,.62,.05,'Лампа')
        f.light('Път • лампа',(0.,2.,7.1),64.*k/.36,.14)
    for d in (-44.,-37.5,-33.,-26.8,-22.,-17.4,-12.2,-8.,-2.6,1.7,6.,10.4):
        k = float(_merki(d))
        a = degrees(atan2(1.,float(pyt(d+.5)-pyt(d-.5))))
        q = rng.uniform(5.7,7.4)
        g = Metri('Плаж • хора',float(pyt(d))-q*k,d,.02,a+rng.choice((-90.,90.)),k)
        if rng.random() < .4:                                              # on a bicycle, away from the viewer or towards him
            for y in (-.52,.52):
                g.lump(0.,y,.34,.03,.34,.34,'Гума',n=10,bands=6)
            g.line([(0.,.52,.34),(0.,.2,.86),(0.,-.42,.9),(0.,-.52,.34)],.025,rng.choice(('Червено','Синьо','Зелено')),n=4)
            chovek(g.child(0.,.16,.42),rng,sit=True,reach=(0.,-.52,.72))
        else:
            chovek(g,rng)
            if rng.random() < .5:
                chovek(g.child(.62,.1,0.),rng)
    for d in np.arange(-52.,13.,4.3):
        d = float(d)+rng.uniform(-.8,.8)
        k = float(_merki(d))
        dyrvo(float(pyt(d))-5.05*k-.0,d+1.2,0.,rng.uniform(1.05,1.4)*(k/.36)**.6,rng,name='Crown clusters • Бургас',count=6)


# --- The bathers' hut and the marsh ----------------------------------------------------------

def kal(f, rng, sit=False):
    """A bather coated in black mud up to the neck, or only half."""
    skin = rng.choice(('Кожа','Кожа','Кожа тъмна'))
    much = rng.random()
    chovek(f,rng,cloth='Кал лъскава' if much < .4 else skin if much < .7 else rng.choice(('Червено','Синьо','Розово','Тюркоаз')),legs='Кал лъскава' if rng.random() < .8 else skin,skin=skin,sit=sit,hat='Сламена шапка' if rng.random() < .4 else None,
           swim=rng.choice(('Червено','Синьо','Тюркоаз','Черно','Розово')) if .4 <= much < .7 else None)


def kaliste(rng):
    """The visitors' hut on stilts between two pans, with its terrace, and the boardwalk to the mud basin."""
    x0, d0 = float(granica(5,4.6))+.1, 4.6
    k = .36
    f = Metri('Калолечебница',x0,d0,0.,-6.,k)
    w, l, h = 6.4, 4., .9
    for u in (-3.6,-1.2,1.2,3.6):
        for v in (-2.6,0.,2.1,4.2):
            f.box(u,v,.0,.18,.18,2.*h-.1,'Кол')
    f.box(0.,.8,h,7.8,7.2,.14,'Дъска светла')
    for i in range(20):                                                    # the joints between the planks of the terrace
        f.box(-3.9+7.8*(i+.5)/20,-1.45,h+.075,.05,2.7,.01,'Дъска стара')
    f.box(0.,2.1,h+1.35,w,l,2.6,'Мазилка бяла')
    for i in range(17):
        f.box(-3.2+6.4*i/16,.07,h+1.35,.07,.05,2.6,'Дъска солена')
    for s in (-1,1):
        for i in range(11):
            f.box(s*3.23,.15+3.9*i/10,h+1.35,.05,.07,2.6,'Дъска солена')
    pokriv(f.child(0.,.1,0.),w,l,h+2.6,1.7,'Тръстиков покрив','Мазилка бяла',.5)
    f.box(0.,2.1,h+4.36,w+1.2,.5,.16,'Слама')
    for i in range(12):
        f.box(-3.6+7.2*(i+.5)/12,2.1,h+4.4,.1,.62,.2,'Дъска стара')
    for s in (-1,1):                                                       # the lower edge of the reeds
        for i in range(30):
            f.box(-3.7+7.4*(i+.5)/30,2.1+s*2.52,h+2.34-rng.uniform(0.,.1),.2,.12,.26,rng.choice(('Слама','Тръстиков покрив')))
    f.box(-.2,.03,h+1.1,1.,.1,2.1,'Синьо')
    for u in (-2.1,1.5,2.5):
        f.box(u,.02,h+1.55,.84,.1,1.04,'Синьо')
        panel(f,u,-.05,h+1.55,.66,.84,styklo(rng,True))
        if u < 0.:
            for s in (-1,1):
                f.box(u+s*.66,-.02,h+1.55,.4,.06,1.04,'Синьо')
    for u in (-3.8,-1.7,.4):
        f.box(u,-2.8,h+1.05,.12,.12,2.1,'Дъска')
    for i in range(16):                                                    # striped cloth, let out over the left part only
        a, b = -4.+.5*i, -3.5+.5*i
        if i < 9:
            f.shape([(a,-2.9,h+2.06),(b,-2.9,h+2.06),(b,-.3,h+2.42),(a,-.3,h+2.42),(a,-2.9,h+1.8),(b,-2.9,h+1.8)],[(0,1,2,3),(3,2,1,0),(4,5,1,0),(0,1,5,4)],'Бяло' if i%2 else 'Синьо')
    for s in (-1,1):
        f.beam((s*3.9,-2.75,h+.95),(s*3.9,.2,h+.95),.07,.07,'Дъска')
    f.beam((-3.9,-2.75,h+.95),(-.9,-2.75,h+.95),.07,.07,'Дъска')
    f.beam((.9,-2.75,h+.95),(3.9,-2.75,h+.95),.07,.07,'Дъска')
    for i in range(9):
        u = -3.9+7.8*i/8
        if abs(u) > .8:
            f.box(u,-2.75,h+.5,.08,.08,.95,'Дъска')
    for u in (-2.4,2.3):
        f.box(u,-1.5,h+.45,1.7,.4,.07,'Дъска')
        for s in (-.7,.7):
            f.box(u+s,-1.5,h+.22,.08,.34,.4,'Дъска')
    for i in range(4):                                                     # steps down to the boardwalk
        f.box(0.,-2.95-.3*i,h-.12-.22*i,1.5,.32,.08,'Дъска светла')
    f.light('Калолечебница • лампа',(1.9,-1.6,h+2.2),26.,.14)
    f.light('Калолечебница • лампа',(-1.6,-5.2,h+2.2),22.,.14)
    # The boardwalk runs along the dyke and out over the mud.
    g = Metri('Калолечебница • пътека')
    g.k = 1.
    way = [(x0+.05,3.05),(x0-.05,1.5),(x0-.0,-.2),(x0-1.05,-.45),(x0-1.95,-.6)]
    for (a,b),(p,q) in zip(way,way[1:]):
        long = hypot(p-a,q-b)
        e = Frame('Калолечебница • пътека',a,b,.08,degrees(atan2(q-b,p-a)))
        n = max(2,round(long/.085))
        for i in range(n):
            e.box(long*(i+.5)/n,0.,0.,long/n-.016,.5,.03,rng.choice(('Дъска светла','Дъска солена','Дъска')))
        for s in (-.2,.2):
            e.box(.5*long,s,-.05,long,.05,.07,'Дъска стара')
        for i in range(max(2,round(long/.6))):
            for s in (-.2,.2):
                e.box(long*(i+.5)/max(2,round(long/.6)),s,-.18,.05,.05,.3,'Кол')
    # Bathers in the mud, on the boards and drying in the sun.
    a = [float(v) for v in mqsto(4,np.array(.5),-.3)]
    for i in range(9):
        q, t = rng.uniform(.14,.86), rng.uniform(-2.6,2.2)
        x, d = (float(v) for v in mqsto(4,np.array(q),t))
        if d > -.9 and d < -.2 and x > x0-2.1:
            d -= .8
        kal(Metri('Калолечебница • хора',x,d,-.17 if i < 6 else -.13,rng.uniform(0.,360.),k),rng,i in (2,5))
    for x,d,z,turn,sit in ((x0+.05,2.1,.1,30.,False),(x0-.1,.6,.1,-70.,False),(x0-1.7,-.5,.1,60.,False),(x0-1.2,-.62,.1,-10.,True)):
        kal(Metri('Калолечебница • хора',x,d,z,turn,k),rng,sit)
    for u,v,turn,sit in ((-2.6,-1.5,0.,True),(-2.1,-1.5,10.,True),(2.4,-1.5,-6.,True),(1.2,-2.2,150.,False),(-.6,-1.,40.,False)):
        chovek(f.child(u,v,h+.08+(.0 if sit else 0.),turn),rng,cloth=rng.choice(('Бяло','Червено','Розово','Светлосиньо')),legs='Кожа',sit=sit)
    for x,d,tone in ((x0+.62,1.5,('Бяло','Червено')),(x0+.58,-1.2,('Бяло','Синьо'))):
        chadyr(Metri('Калолечебница • чадъри',x,d,.0,0.,k),*tone)


def nabljudatelnica(rng):
    """A wooden tower in the marsh for watching birds."""
    k = .37
    f = Metri('Орнитологична кула',13.3,4.7,-.05,-28.,k)
    for u in (-1,1):
        for v in (-1,1):
            f.beam((1.5*u,1.5*v,-.2),(1.1*u,1.1*v,5.2),.2,.2,'Дъска')
    for z0,z1 in ((.4,2.6),(2.7,4.8)):
        for s in (-1,1):
            f.beam((-1.4*s,-1.38,z0),(1.25*s,-1.25,z1),.1,.1,'Дъска стара')
            f.beam((s*1.38,-1.4,z0),(s*1.25,1.25,z1),.1,.1,'Дъска стара')
    f.box(0.,0.,5.1,3.3,3.3,.14,'Дъска светла')
    for s in (-1,1):
        f.box(0.,s*1.55,5.6,3.2,.08,.9,'Дъска')
        f.box(s*1.55,0.,5.6,.08,3.2,.9,'Дъска')
        for v in (-1.5,1.5):
            f.box(s*1.5,v,6.3,.12,.12,2.4,'Дъска')
    f.shape([(-2.1,-2.1,7.3),(2.1,-2.1,7.3),(2.1,2.1,7.3),(-2.1,2.1,7.3),(0.,0.,8.7)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],'Слама')
    for s in (-.4,.4):
        f.beam((s,-3.3,0.),(s,-1.6,5.1),.09,.09,'Дъска светла')
    for i in range(15):
        t = (i+.5)/15
        f.box(0.,-3.3+1.7*t,5.1*t,.8,.1,.07,'Дъска светла')
    chovek(f.child(-.5,-1.2,5.17,10.),rng,cloth='Тъмнозелено',reach=(0.,-.3,1.5))
    chovek(f.child(.7,-1.1,5.17,-20.),rng,cloth='Оранжево')
    # The footpath to it, on posts through the reeds.
    a, b = (float(blato(3.4))+.1,3.4), (12.9,3.75)
    e = Frame('Орнитологична кула • пътека',*a,.1,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    long = hypot(b[0]-a[0],b[1]-a[1])
    n = round(long/.1)
    for i in range(n):
        e.box(long*(i+.5)/n,0.,0.,long/n-.02,.42,.03,rng.choice(('Дъска светла','Дъска солена','Дъска')))
    for i in range(6):
        for s in (-.17,.17):
            e.box(long*(i+.5)/6,s,-.15,.05,.05,.32,'Кол')


def ptici(rng):
    """Egrets and avocets in the pale basins, pelicans on an islet in the marsh, gulls on posts and in the air."""
    def v_basejn(i, j, count, kind, seed):
        r = Random(seed)
        cuts = ivici[i][0]
        cx, ct = r.uniform(.3,.7), r.uniform(.35,.65)
        for _ in range(count):
            q, t = min(.88,max(.12,cx+r.gauss(0.,.14))), min(.86,max(.14,ct+r.gauss(0.,.16)))
            x, d = (float(v) for v in mqsto(i,np.array(q),cuts[j]+(cuts[j+1]-cuts[j])*t))
            f = Metri('Птици',x,d,voda-.02,r.uniform(0.,360.),1.18*float(_merki(d)))
            if kind == 'чапла':
                chapla(f,r.uniform(.9,1.05),r.choice((0.,0.,.8,1.)))
            elif kind == 'сива':
                chapla(f,1.15,0.,True)
            else:
                sabljarka(f,r.uniform(.6,.7))
    for args in ((3,10,5,'чапла',1),(4,10,4,'чапла',2),(2,8,1,'сива',3),(5,8,9,'саблярка',4),(3,6,6,'саблярка',5),(1,8,5,'саблярка',6),(0,5,4,'чапла',7),(4,4,7,'саблярка',8),(5,5,4,'чапла',9),(1,5,3,'чапла',10),(3,3,5,'чапла',11),(2,3,8,'саблярка',12)):
        v_basejn(*args)
    x, d = 15.4,9.6
    hrast('Macchia canopy • солянка',x+.7,d+.5,.02,.3,'Солянка',rng,low=.4)
    f = Frame('Птици • островче',x,d,-.12)
    f.lump(0.,0.,0.,1.15,.6,.2,'Пръст солена',Random(3),n=14,bands=5)
    for u,v,turn in ((-.55,-.1,20.),(-.15,.12,160.),(.2,-.16,35.),(.55,.1,-20.),(.02,.3,190.)):
        pelikan(Metri('Птици',x+u,d+v,.04,turn,.4),1.25)
    for i,j,q in ((1,6,.12),(2,5,.9),(3,6,.1),(3,9,.12),(4,7,.86),(5,7,.12),(4,9,.9),(1,9,.9),(0,8,.85)):
        x, d = (float(v) for v in mqsto(i,np.array(q),ivici[i][0][j]))
        k = 1.25*float(_merki(d))
        f = Metri('Птици',x,d,0.,rng.uniform(0.,360.),k)
        f.box(0.,0.,.2,.12,.12,1.1,'Кол')
        f.lump(0.,0.,.86,.24,.1,.11,'Перо бяло',n=7,bands=4)
        f.lump(-.12,0.,.89,.2,.11,.09,'Перо сиво',n=6)
        f.lump(.2,0.,1.02,.08,.07,.075,'Перо бяло',n=6)
        f.tube((.26,0.,1.01),(.38,0.,.98),.022,'Човка',.008,n=4)
    for x,d,z,turn,l,bank in ((-3.4,1.,3.,24.,.62,.03),(-1.8,3.,3.7,10.,.52,-.03),(1.6,-3.,2.4,-20.,.6,.04),(5.2,2.,4.1,170.,.5,.02),(6.4,6.,3.6,186.,.46,-.04),(-9.8,2.,3.2,-12.,.52,.03),(-12.4,6.,4.2,20.,.46,-.02),(-6.8,-6.,3.4,38.,.6,.03),
                              (-14.8,-2.,3.8,8.,.52,.02),(12.2,-4.,3.6,200.,.56,.03),(16.4,4.,4.6,165.,.48,-.03),(9.,-14.,3.1,190.,.6,.02),(-.6,10.,4.5,-8.,.42,.03),(-8.2,18.,3.6,14.,.4,-.02)):
        glarus(Frame('Чайки',x,d,z,turn),l,bank)


# --- The port and the bay --------------------------------------------------------------------

def vyzduh(d):
    """Share of air between the viewer and a thing at a depth."""
    return float(.04+.38*np.clip((d-29.)/69.,0.,1.)**.75)


def na_u(u, d, level=more):
    """x of the point that appears at u metres from the middle of the frame."""
    return u/lens.scale(d,level(d))


def pristan(rng):
    """The port beside the station: a pier with cranes and sheds, a freighter at the quay, and the breakwater."""
    f = Frame('Пристанище')
    way = [(-2.1,43.1),(-2.2,44.4),(-6.,46.2),(-6.2,49.8),(-1.2,50.1),(-.4,54.),(1.5,60.),(2.6,68.)]
    for (a,b),(p,q) in zip(way,way[1:]):
        f.face(kym(f,[(a,b,more(b)-.25),(p,q,more(q)-.25),(p,q,susha(q)-.01),(a,b,susha(b)-.01)]),'Бетон')
        long, turn = hypot(p-a,q-b), degrees(atan2(q-b,p-a))
        f.child(a,b,susha(.5*(b+q))-.02,turn).box(.5*long,-.06,0.,long,.16,.07,'Бетон')
    for x,d,turn,h,kind,tone in ((-2.9,45.5,-.45,2.9,'slewing','d98a35'),(-4.1,46.1,-2.7,3.1,'slewing','3f6f98'),(-5.3,46.7,-.45,3.,'slewing','d98a35'),(-3.4,49.1,.5,3.,'slewing','3f6f98'),(.2,52.4,2.6,2.7,'slewing','c9743a')):
        bd.put(bd.crane(h,kind,tone=tone),'Пристанище • кран',x,d,susha(d)-.02,turn,haze=.7*vyzduh(d))
    for x,d,w,l,h,tone in ((-2.5,48.1,1.9,.9,.6,'Ламарина'),(-4.9,48.5,1.6,.8,.55,'Мазилка тухлена')):
        g = Frame('Пристанище • складове',x,d,susha(d)-.03,-24.)
        g.box(0.,.5*l,.5*h,w,l,h,tone)
        pokriv(g,w,l,h,.16,'Ламарина' if tone != 'Ламарина' else 'Кран син',tone,.04)
        for i in range(5):
            panel(g,w*((i+.5)/5-.5),-.012,.22,.2,.34,'Врата')
    for i in range(26):
        x, d = rng.uniform(-5.7,-2.), rng.uniform(46.8,47.8)
        Frame('Пристанище • контейнери',x,d,susha(d)-.03,-24.).box(0.,0.,.09+.17*rng.choice((0,0,1)),.46,.17,.17,rng.choice(('Червено','Синьо','Кран','Тъмнозелено','Ръжда','Сиво')))
    bd.put(bd.ship(4.1,'cargo',hull='1f3550'),'Кораби • кей',-4.3,44.35,more(44.35),radians(155.),haze=.06)
    bd.put(bd.ship(1.3,'tug',hull='8f2f28'),'Кораби • влекач',-8.1,45.4,more(45.4),radians(200.),haze=.06)
    # The breakwater, a line of rough stone with a light at its end.
    a, b = (-3.,58.4), (-13.4,55.8)
    for i in range(46):
        t = (i+.5)/46
        x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        g = Frame('Вълнолом',x,d,more(d),rng.uniform(-30.,30.))
        g.lump(0.,rng.uniform(-.08,.08),.02,.24,.26,rng.uniform(.13,.19),'Скала',rng,n=7,bands=4)
    bd.put(bd.lighthouse(1.05,bands='3f8a5a'),'Вълнолом • фар',b[0]-.25,b[1],more(b[1])+.08,haze=.12)
    for u,d,l,kind,hull,turn in ((-11.6,63.,3.4,'cargo','7a2f2a',12.),(-4.5,72.,3.1,'container','23395c',168.),(-9.3,78.,3.4,'cargo','2c2f35',8.),(-16.5,82.,3.6,'cargo','8a3a2c',190.),(-1.9,64.,2.4,'cargo','31566b',20.),(-20.,66.,3.,'container','2c5040',172.)):
        bd.put(bd.ship(l,kind,hull=hull),'Кораби • на котва',na_u(u,d),d,more(d),radians(turn),haze=.8*vyzduh(d))
    for x,d,turn,l,_ in pytuvat[1:]:
        bd.put(bd.ship(l,'tug',hull='2e6ca8'),'Кораби • рибари',x,d,more(d),radians(turn),haze=.5*vyzduh(d))
    x, d, turn, l, _ = pytuvat[0]
    bd.put(bd.ship(l,'tug',hull='c9492f'),'Кораби • рибари',x,d,more(d),radians(turn),haze=0.)
    for x,d,turn,l in ((-15.2,30.,30.,1.2),(-19.4,33.,200.,1.3),(-12.9,45.6,15.,1.),(-24.,44.,190.,1.2),(-17.8,49.,24.,1.)):
        bd.put(bd.ship(l,'sail'),'Кораби • платна',x,d,more(d),radians(turn),haze=.5*vyzduh(d))


def anastasia(rng):
    """The island of St Anastasia: a rock with its small monastery, a few trees and the lighthouse."""
    u, d = -6.35, 86.
    x = na_u(u,d)
    f = Frame('Остров Света Анастасия',x,d,more(d)-.04)
    for a,b,rx,rd,rz,mat,seed in ((0.,0.,1.75,.8,.34,'Скала',4),(-1.25,-.1,.7,.5,.2,'Скала',5),(1.35,.05,.65,.45,.19,'Скала',6),(.05,.06,1.45,.62,.43,'Бряг',7)):
        f.lump(a,b,0.,rx,rd,rz,mat,Random(seed),n=20,bands=6)
    for a,w,h,roof,wall in ((-.5,.62,.3,'Керемиди','Мазилка бяла'),(.02,.36,.36,'Керемиди','Мазилка крем'),(-.98,.34,.2,'Керемиди светли','Камък')):
        g = f.child(a,-.12,.33,6.)
        g.box(0.,.13,.5*h,w,.26,h,wall)
        pokriv(g,w,.26,h,.13,roof,wall,.03)
        for i in range(max(2,round(w/.14))):
            panel(g,w*((i+.5)/max(2,round(w/.14))-.5),-.012,.6*h,.05,.09,'Прозорец 5')
    g = f.child(.02,.02,.33)
    g.box(-.1,.05,.36,.1,.1,.4,'Мазилка бяла')
    lathe(g,[(.56,.08),(.72,.01)],'Керемиди',6,None,True,-.1,.05)
    bd.put(bd.lighthouse(1.12,bands=None),'Остров Света Анастасия • фар',x+.78,d+.02,more(d)+.27,haze=.2)
    for a,h in ((-1.3,.3),(-.8,.36),(.34,.42),(.5,.32),(1.1,.28),(1.36,.24),(-.2,.34)):
        dyrvo(x+a,d+.12,more(d)+.2,h*1.25,rng,name='Crown clusters • Анастасия',count=4)


# --- The town --------------------------------------------------------------------------------

def grad(rng):
    """Burgas on its low cape between the bay and the lakes."""
    town = bd.City('Бургас',17,near=27.,far=98.,top=.4015,level=susha(27.),start=20.4,turn=.32,shrink=.4,cell=(5.4,4.6),storey=.36,pitch=.27,street=.42,haze=(.02,.42))
    town.ground = lambda x,d: susha(d)-.25*float(ezero(np.array([x]),np.array([d]))[0])
    x, d, turn, k = hram
    a = radians(turn)
    town.reserve(x-2.4*k*sin(a),d+2.4*k*cos(a),3.9*k,7.*k,a)
    town.reserve(7.6,22.8,6.4,3.4,radians(12.))                            # the square between its steps and the station
    town.reserve(8.55,26.9,5.8,2.6,radians(7.))
    kit, close = town.tree, []
    town.tree = lambda x,d,r,z=None: close.append((x,d,r)) if d < 31. else kit(x,d,r,z)
    for x,d,turn,w,l,floors,wall,accent in lazur:
        a = radians(turn)
        town.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+.3,l+.4,a)
    town.avenue([(9.4,20.),(9.9,24.3),(11.4,30.),(13.4,40.),(16.,60.)],1.,trees=True)
    def where(x, d):
        if d < 43.:
            if x < float(pyt(min(d,37.)))+.75*float(np.interp(d,(20.,37.),(1.3,.6))) or d < 36. and x < float(teras(d))+5.2-.12*(d-20.):
                return False
        elif x < float(dqsno(d))+.7 or 44.2 < d < 51. and x < -.6:
            return False
        return float(ezero(np.array([x]),np.array([d]))[0]) < .02
    def kinds(x, d):
        u = x*lens.scale(d,susha(d))
        if 44. < d < 74. and x < float(dqsno(d))+7. and u < 3.4:
            return 'industry'
        if 4.6 < u < 9.2:
            return 'park' if town.rng.random() < .1 else 'old' if d < 36. else 'quarter'
        if u > 14.6 and d < 84.:                                          # low houses and gardens before the lake
            return 'villas' if d < 33. else 'park' if town.rng.random() < .5 else 'villas'
        if u > 10.8 and d < 46.:
            return 'estate' if town.rng.random() < .6 else 'quarter'
        if d > 84. and u > 12.:
            return 'estate' if town.rng.random() < .5 else 'copse'
        if d > 84.:
            return 'copse' if town.rng.random() < .45 else 'industry'
        q = town.rng.random()
        return 'park' if q < .07 else 'estate' if q < (.12 if d < 40. else .34) else 'old' if d < 33. else 'quarter'
    town.fill(kinds,where=where,fit=True,walls=('f1dfbb','e8c99a','dfae86','f3ece0','d8c4a6','c9d2c4','c98d6b','d9d4c8'),roofs=('b8603f','a4533a','c4744c','8f4b38'),
              roof=('hip','gable','flat'),old=('gable','hip','gable'),rise=.3,floors=(2,3,3,4),slabs=(6,8,8,10,12),lit=.3,lamps=7,leafy=1.1,paving='b5a99a',lawn='86985a')
    town.stats()
    for x,d,r in close:
        if float(town.ground(x,d)) and not (x < 6. and d < 27.) and rng.random() < .8:
            dyrvo(x,d,town.ground(x,d)-.03,min(1.1,2.6*r),rng,count=4)


lazur = [(-2.3,28.6,14.,1.9,1.1,11,'Панел','Мазилка бяла'), (-3.6,35.4,10.,2.1,1.1,11,'Мазилка крем','Мазилка бяла'), (.2,33.4,-6.,1.9,1.1,11,'Мазилка синя','Мазилка бяла'),
         (13.6,25.2,-12.,3.6,1.15,8,'Панел','Мазилка бяла'), (12.9,31.2,-10.,2.2,1.15,12,'Панел','Мазилка праскова'), (16.4,30.6,-10.,2.2,1.15,11,'Мазилка крем','Мазилка бяла')]


def zelenina(rng):
    """Trees between the last pans and the first houses, around the cathedral and before the station."""
    taken = []
    for _ in range(1500):
        if len(taken) >= 78:
            break
        d = rng.uniform(19.4,24.6)
        x = rng.uniform(-3.6,min(27.,lens.reach(d)))
        if x < float(pyt(d))+1.5 or 1.6 < x < 7.4 and d > 21.4 or 5.4 < x < 11.4 and d > 23.2 or hypot(x+3.6,(d-19.6)) < 2.5 or any(hypot(x-a,d-b) < .9 for a,b in taken):
            continue
        if 0.4 < x < 6. and rng.random() < .55:
            continue
        taken.append((x,d))
        h = rng.uniform(.85,1.35)*(.8 if 0. < x < 7. else 1.)
        if rng.random() < .16:
            bor(x,d,susha(d)-.05,h*1.1,rng,'Pinus pinea • град')
        else:
            dyrvo(x,d,susha(d)-.05,h,rng,name='Crown clusters • Бургас')
    for _ in range(130):
        d = rng.uniform(18.7,20.8)
        x = rng.uniform(-3.8,lens.reach(d))
        if hypot(x+3.6,1.4*(d-19.6)) > 2.6:
            hrast('Macchia canopy • южен бряг',x,d,susha(d)-.05,rng.uniform(.18,.42),rng.choice(('Липа','Липа','Солянка','Тръстика')),rng,low=.65)
    for _ in range(60):
        x = rng.uniform(-3.4,24.)
        stoj(x,18.75+rng.uniform(-.2,.2),-.08,rng.uniform(.45,.8),rng.uniform(.2,.4),rng,10,3)


def nasip():
    """A low wall of stone between the green strip behind the pans and the first streets."""
    f = Frame('Южен бряг • зид')
    for i in range(30):
        a, b = -2.9+i, -1.9+i
        f.box(.5*(a+b),20.36,susha(20.4)-.03,b-a,.1,.2,'Камък')
        f.box(.5*(a+b),20.36,susha(20.4)+.085,b-a-.01,.15,.04,'Камък светъл')


def ploshtad(rng):
    """The square between the cathedral and the station."""
    for _ in range(26):
        x, d = rng.uniform(5.7,10.6), rng.uniform(21.2,24.9)
        chovek(Metri('Площад • хора',x,d,susha(d)-.03,rng.uniform(0.,360.),.15),rng)
    for x,d in ((6.9,21.6),(8.4,21.9),(9.9,22.2),(7.3,24.6),(10.4,24.2)):
        f = Metri('Площад • лампи',x,d,susha(d)-.05,0.,.17)
        f.tube((0.,0.,0.),(0.,0.,4.2),.09,'Желязо',.06,n=6)
        for s in (-1,1):
            f.line([(0.,0.,4.),(s*.5,0.,4.15)],.05,'Желязо',n=4)
            f.lump(s*.5,0.,4.4,.24,.24,.26,'Лампа',n=7)
    for x,d in ((7.6,22.6),(9.6,23.2)):
        lamp('Площад • лампа',xyz(x,d,susha(d)+.9),9.,.2,'ffbe7c')


def stylbove(rng):
    """Wooden posts with lamps along the line and over the yard."""
    spots = [(float(sreda(d))+.62*float(_merki(d)),d,1.) for d in (-52.,-40.,-29.5,-21.,-13.6,-6.8,-.4,5.6)]+[(-1.05,12.4,1.),(-6.05,13.5,1.1),(1.05,14.7,1.)]
    for x,d,power in spots:
        k = float(_merki(d))
        f = Metri('Солници • лампи',x,d,0.,rng.uniform(-6.,6.),k)
        f.tube((0.,0.,0.),(0.,0.,5.6),.09,'Кол',.07,n=6)
        f.beam((-.1,0.,5.3),(1.1,0.,5.5),.07,.07,'Кол')
        lathe(f,[(5.2,.34),(5.42,.09)],'Тъмнозелено',8,None,True,1.05,0.)
        f.lump(1.05,0.,5.16,.13,.13,.12,'Лампа',n=7)
        f.light('Солници • лампа',(1.05,-.2,4.7),80.*power*(k/.36)**1.6,.16,'ffcf9a')
    for i,d in ((0,-24.),(0,-6.),(5,-31.),(5,-12.),(6,-19.),(6,1.5),(1,-46.),(6,13.)):
        x, k = float(granica(i,d)), float(_merki(d))
        f = Metri('Солници • лампи',x,d,0.,rng.uniform(-30.,30.),k)
        f.tube((0.,0.,0.),(0.,0.,4.2),.08,'Кол',.06,n=5)
        f.lump(0.,0.,4.3,.16,.16,.15,'Лампа',n=7)
        f.light('Солници • лампа',(0.,-.3,4.2),48.*(k/.36)**1.6,.14,'ffcf9a')


# --- The far shore ---------------------------------------------------------------------------

def otrez(name, *spans):
    """Cut a painted range off where the open sea begins, so that no strip of it shows above the water from a higher camera."""
    ob = sc.objects['Valley • '+name]
    data = ob.data
    n = len(data.vertices)
    at = np.empty(3*n)
    data.vertices.foreach_get('co',at)
    at = at.reshape(-1,3)
    x, d = (at@np.array(tuple(xyz(*axis))) for axis in ((1.,0.,0.),(0.,1.,0.)))
    u = x*focus/((d-lens.d)*lens.c-(at[:,2]-lens.z)*lens.s)
    away = ~np.any([(u > a) & (u < b) for a,b in spans],0)
    bm = bmesh.new()
    bm.from_mesh(data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(away)[0]],context='VERTS')
    bm.to_mesh(data)
    bm.free()


def bryag():
    """Sozopol on its cape, the wooded capes with the Bakarlaka, and the pale Strandzha behind them."""
    foot = horizont+.0004
    crest = bd.hills('Созополски нос',[(-12.4,-.4),(-12.15,0.),(-11.7,.09),(-11.35,.06),(-11.1,-.05),(-10.9,-.3),(-10.6,-.3),(-10.35,0.),(-10.15,.1),(-9.8,.2),(-9.2,.25),(-8.6,.22),(-8.2,.13),(-7.95,.02),(-7.75,-.3)],106.,foot,haze=.3,woods=('6f7f64','a39f74'),detail=1.,seed=3,skirt=0,soft=False,canopy=.01)
    otrez('Созополски нос',(-12.2,-11.06),(-10.42,-7.86))
    rng = Random(8)
    f = Frame('Valley • Созопол')
    for i in range(46):
        u = rng.uniform(-10.05,-8.1)
        x, d, z = (float(v) for v in crest.slope(u,rng.uniform(0.,.35)))
        k = 1./lens.scale(d,z)
        w, h = rng.uniform(.09,.16)*k, rng.uniform(.06,.1)*k
        g = f.child(x,d-.3,z-.02*k,rng.uniform(-10.,10.))
        g.box(0.,0.,.5*h,w,.6*w,h,bd._matter(rng.choice(('f4ecde','ecd9bd','e8e0d2')),.3,.1))
        g.shape([(-.56*w,-.36*w,h),(.56*w,-.36*w,h),(.56*w,.36*w,h),(-.56*w,.36*w,h),(-.4*w,0.,h*1.5),(.4*w,0.,h*1.5)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],bd._matter('b9694a',.32,.1))
    capes = [(-5.5,-.5),(-5.15,-.05),(-4.95,.08),(-4.65,.3),(-4.35,.62),(-4.05,.8),(-3.75,.72),(-3.3,.5),(-2.7,.36),(-1.8,.3),(-.8,.34),(0.,.42),(.9,.36),(2.,.3),(3.2,.42),(4.6,.44),(6.,.34),(8.,.42),(11.,.62),(14.,.7),(18.,.84),(23.,.76),(31.,.8)]
    bd.hills('Бакърлъка',capes,109.,foot,haze=.42,woods=('4f6f5c','7d9068'),detail=1.,seed=5,skirt=lambda u: 0. if u < 4. else .5,canopy=.03,lights=(34,-3.6,12.))
    otrez('Бакърлъка',(-5.17,40.))
    far = [(-6.1,-.6),(-5.6,-.1),(-5.2,.05),(-4.2,.2),(-3.,.36),(-1.6,.52),(0.,.74),(1.6,.86),(3.2,.8),(5.,.66),(6.8,.6),(8.6,.74),(10.6,1.),(13.,1.24),(15.6,1.16),(18.,1.34),(20.8,1.22),(23.6,1.36),(26.6,1.16),(31.,1.)]
    bd.hills('Странджа',far,116.,foot,haze=.64,woods=('5c7a80','8597a0'),detail=.8,seed=9,skirt=lambda u: 0. if u < 4. else .5,canopy=.02)
    otrez('Странджа',(-5.62,40.))


# --- Build -----------------------------------------------------------------------------------

group('09  •  Далечен бряг')
bryag()
group('10  •  Залив')
zaliv()
krajbrezhie()
zemq_jug()
group('11  •  Солници')
baseini()
digi()
relsov_pyt()
dvor(Random(21))
vlakche(Random(22))
zhytva(Random(23))
sgradi_v_luzite(Random(24))
kaliste(Random(25))
ptici(Random(26))
stylbove(Random(27))
group('12  •  Блата')
blata(Random(31))
rastitelnost(Random(32))
nabljudatelnica(Random(33))
group('13  •  Морска градина')
gradina(Random(41))
most(Random(42))
plazhna(Random(43))
group('14  •  Бургас')
katedrala(Random(51))
gara(Random(52))
_rng = Random(53)
for x,d,turn,w,l,floors,wall,accent in lazur:
    blok(x,d,turn,w,l,floors,_rng,wall,accent)
zelenina(Random(54))
nasip()
ploshtad(Random(56))
grad(Random(55))
group('15  •  Пристанище')
pristan(Random(61))
anastasia(Random(62))
painted = {slot.material.name for ob in sc.objects if ob.name.startswith('Valley') for slot in ob.material_slots}
haze([m.name for m in list(bpy.data.materials) if m.name not in painted and any('а' <= c <= 'я' for c in m.name.lower())],24.,110.,.35)
haze(['Tagus'],24.,110.,.3)
haze(['Fjord'],40.,110.,.22)
finish()
for ob in sc.objects:
    if ob.type == 'LIGHT' and ob.name.startswith(('Солници','Път','Калолечебница','Мостът')):
        ob.visible_glossy = False
