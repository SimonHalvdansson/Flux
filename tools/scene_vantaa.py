"""Vantaa • the old church village above the Keravanjoki, with the airport and the towers of Tikkurila behind it.

The view looks north-north-east (30 degrees) from the south bank. St Lawrence lies east to west, so its south side and
the west gable face the viewer, and the belfry stands beside the west end. What lies behind is folded in to fit: Jumbo
(307 degrees from the church) and the airport (342) by some 60 and 45 degrees, Tikkurila (70) and Heureka (81) by 30 and
40, which puts Heureka left of most of Tikkurila. The 1.5 to 4 kilometres to them are squeezed. The chapel, 140 metres
straight behind the church, has moved out to its right. Early spring: birches in their first leaves, the last ice along
the banks and old snow in the hollows.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 14.5, 196., 4.4
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage

ITA = radians(30.)               # east on the map, as an angle from the x axis
M, KM = .32, .326                # one real metre in the village, and at the church
POHJA, PIHA, NEAR = -1.4, -.1, 12.                   # the valley floor, the churchyard, and where the land beyond begins
lens, plots = bd.Lens(), Plots()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


def steps(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def kartta(e, n, o=(1.2,-1.1)):
    """Metres east and north of the middle of the church as (x, d)."""
    return o[0]+KM*(e*cos(ITA)-n*sin(ITA)), o[1]+KM*(e*sin(ITA)+n*cos(ITA))


KIRKKO, TAPULI = kartta(0.,0.), kartta(-22.,8.)
MUURI = [kartta(*p) for p in ((-33.,-14.),(17.,-15.5),(19.5,15.),(-30.,21.))]         # corners of the churchyard, from the south-west


# --- Lines on the map --------------------------------------------------------------------

class Vayla:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, kierros=2):
        for _ in range(kierros):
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
        t, h, k = (s-self.s[i])/(self.s[i+1]-self.s[i]), heading(i), heading(i+1)
        h += t*((k-h+pi)%(2*pi)-pi)
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, copysign(r,(x-a)*q-(d-b)*p), self.s[i]+t
        return best[1:]

    def beside(self, s, u):
        """A plot u metres to the side, and the turn of a house there that looks at the road."""
        x, d, h = self.at(s,u)
        return x, d, h+pi if u > 0 else h


# The river comes down from Heureka on the right, winds round the village and turns back before it leaves at the lower
# left. The village is on its right bank, so offsets on that side are positive.
JOKI = Vayla([(66.,90.),(48.,73.),(31.,59.),(19.5,49.),(13.6,41.),(13.2,32.),(10.4,24.),(9.4,16.),(10.4,8.),(11.6,1.),(11.2,-6.5),(7.6,-13.),
              (1.,-18.),(-6.,-20.8),(-12.,-25.),(-14.5,-31.),(-11.,-37.5),(-4.5,-42.),(-.5,-48.),(-2.,-56.),(-9.,-66.),(-18.,-82.)])


class Seutu(bd.City):
    """The kit's town with Finnish woods: many of its trees are spruces."""
    def kuuset(self, x, d):
        return .62

    def _crowns(self, mats):
        lott, kuuset, muut = Random(41), [], []
        for t in self.trees:
            x, d = t[:2]
            if abs(JOKI.near(x,d)[0]) < puoli(d)+.5*t[3] or 7.2 < x < 13. and 32. < d < 40.:       # in the river, or before Heureka
                continue
            (kuuset if lott.random() < self.kuuset(t[0],t[1]) else muut).append(t)
        havu = [bd._matter(t,self.haze,self.sky,shade=.6,grain=4.,bump=.08,rough=.95) for t in ('35553f','40624a','2e4b3b','4d6f4b')]
        for painted in (False,True):
            b = city_parts()
            for x,d,z,r in self._visible(kuuset):
                if (d > self.paint) != painted:
                    continue
                seen = r*lens.scale(d)
                h, w, n, m = r*lott.uniform(2.5,3.9), r*lott.uniform(.6,.84), 6 if seen > .3 else 5, lott.choice(havu)
                for a,c,k in ((.04,.56,1.),(.3,.8,.76),(.56,1.,.5)) if seen > .3 else ((.04,.7,1.),(.38,1.,.66)) if seen > .1 else ((.03,1.,.9),):
                    o = lott.uniform(0.,1.)
                    ring = [(x+k*w*p*cos(o+2*pi*i/n),d+k*w*p*sin(o+2*pi*i/n),z+a*h) for i in range(n) for p in (lott.uniform(.84,1.16),)]
                    b.add([*ring,(x,d,z+c*h)],[(i,(i+1)%n,n) for i in range(n)],m)
            b.draw(('Valley • ' if painted else '')+self.name+' • kuusikko',0,0,0)
            self.leaves += len(b.fs)
        self.trees = muut
        super()._crowns(mats)


seutu = Seutu('Vantaa',1351,near=NEAR,far=104.,top=.4445,level=POHJA,turn=.36,shrink=.36,cell=(9.4,7.4),
              storey=.5,pitch=.38,haze=(.03,.44),start=19.)


def puoli(d):
    """Half the width of the river, which shrinks upstream like everything else."""
    return 2.*(1. if d < NEAR else .3+.7*seutu.size(d))


def vesi(d):
    """Level of the water."""
    return seutu.base(d)-.36*seutu.size(d)


def ulkona(x, d):
    """Distance from the churchyard, 0 inside its wall."""
    r, inside = 1e9, True
    for (a,b),(u,v) in zip(MUURI,MUURI[1:]+MUURI[:1]):
        n = hypot(u-a,v-b)
        p, q = (u-a)/n, (v-b)/n
        t = min(n,max(0.,(x-a)*p+(d-b)*q))
        r = min(r,hypot(x-a-t*p,d-b-t*q))
        inside &= p*(d-b)-q*(x-a) > 0
    return 0. if inside else r


@lru_cache(None)
def maa(x, d):
    """Height of the ground: a terrace round the church that falls away to the river, and low banks opposite."""
    o = JOKI.near(x,d)[0]
    r, k, z = abs(o)-puoli(d), seutu.size(d), seutu.base(d)
    if r < 0:
        return vesi(d)-.02+max(-.5,1.1*r)*k
    if o > 0:
        z += .8*smooth((r-1.2)/7.)*(1-smooth((d-10.)/24.))
    else:
        z += .42*smooth((r-1.8)/9.)*(1-smooth((d-6.)/20.))
    z = min(z,vesi(d)+.02+.22*r)
    if o > 0 and d < 14.:
        z = min(lerp(z,PIHA,1-smooth((ulkona(x,d)-.3)/2.6)),vesi(d)+.02+1.3*r)
    return z


seutu.ground = maa


# --- Materials ---------------------------------------------------------------------------

class Verkko:
    """Terse wiring for shader nodes. Sockets link, anything else becomes a default."""
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.bs = self.nt.nodes['Principled BSDF']

    def set(self, socket, v):
        if hasattr(v,'node'):
            self.nt.links.new(v,socket)
        elif v is not None:
            socket.default_value = v

    def node(self, kind, *values, out=0, **options):
        n = self.nt.nodes.new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for i,v in enumerate(values):
            self.set(n.inputs[i],v)
        return n.outputs[out]

    def math(self, op, *values):
        return self.node('Math',*values,operation=op)

    def ease(self, v, a, b):
        return self.node('MapRange',v,a,b,0.,1.,interpolation_type='SMOOTHSTEP')

    def noise(self, at, scale, detail=4.):
        return self.node('TexNoise',at,None,scale,detail,.6)

    def blend(self, t, a, b, kind='MIX'):
        return self.node('MixRGB',t,a,b,blend_type=kind)

    def base(self):
        return self.bs.inputs['Base Color'].links[0].from_socket

    def paint(self, tone):
        self.set(self.bs.inputs['Base Color'],tone)

    def bump(self, height, distance, strength=.5):
        n = self.nt.nodes.new('ShaderNodeBump')
        n.inputs['Distance'].default_value, n.inputs['Strength'].default_value = distance,strength
        self.nt.links.new(height,n.inputs['Height'])
        old = self.bs.inputs['Normal']
        if old.is_linked:
            self.nt.links.new(old.links[0].from_socket,n.inputs['Normal'])
        self.nt.links.new(n.outputs[0],old)


def kivet(name, tones, sauma, koko, litteys=1.35):
    """Masonry of split boulders in pale mortar. The pattern is spatial, so it turns corners."""
    g = Verkko(surface(name,tones[0],.86))
    at = g.node('NewGeometry')
    at = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,3.1,2.,.5,out=1),(.12*koko,)*3,operation='MULTIPLY'),operation='ADD')
    at = g.node('VectorMath',at,(1/koko,1/koko,litteys/koko),operation='MULTIPLY')
    solu = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.,out=1))
    reuna = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE')
    ramp = g.nt.nodes.new('ShaderNodeValToRGB')
    for i,t in enumerate(tones):
        e = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(i/(len(tones)-1))
        e.position, e.color = i/(len(tones)-1), color(t)
    g.nt.links.new(solu,ramp.inputs[0])
    rae = g.node('MapRange',g.noise(at,2.6,5.),.3,.7,.86,1.1)
    kivi = g.node('VectorMath',ramp.outputs[0],None,operation='SCALE')
    g.set(kivi.node.inputs['Scale'],rae)
    g.paint(g.blend(g.ease(reuna,.02,.09),color(sauma),kivi))
    g.bump(g.ease(reuna,.02,.22),.1*koko,.6)


def limitys(name, tone, shade, leveys, rivi, sauma, vahva=.6):
    """Boards or fine brickwork: a bond with courses of our own size."""
    m = city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.4),.01)))
    n = next(n for n in m.node_tree.nodes if n.type == 'TEX_BRICK')
    for k,v in (('Brick Width',leveys),('Row Height',rivi),('Mortar Size',.07*rivi),('Mortar',color(sauma))):
        n.inputs[k].default_value = v
    next(q for q in m.node_tree.nodes if q.type == 'MIX_RGB').inputs[0].default_value = vahva


kivet('Harmaakivi',('8b8682','a59d96','979089','b9b0a6','ad9d93','8f8a88','bfb6ab'),'c6bdb0',.21)
kivet('Muurikivi',('7f7a76','a39b92','908984','b4aba0','a3968c'),'6a645e',.24,1.5)
limitys('Tiili','aa6c56','874d3b',.11,.042,'dcc6b5')
for name,tone,shade in (('Punamulta','9c3626','7c291c'), ('Punamulta vaalea','ac4d36','8b3a27'), ('Okra','dfae5c','bd8a40'), ('Okra vaalea','ecca86','cda55f'),
                        ('Lauta valkoinen','efe9dc','d3cabb'), ('Lauta harmaa','b4b0a6','908c82'), ('Lauta vihreä','a3b093','818f73'), ('Lauta sininen','94a8b2','72868f'),
                        ('Harmaa hirsi','958b7f','70675d')):
    limitys(name,tone,shade,1.9,.064,shade,.7)
for name,tone,shade in (('Kalkki','f2ece0','d9cfbf'), ('Valkoinen','f5f0e5','dcd4c5'), ('Graniitti','aca49b','857e77'), ('Graniitti ruskea','a68d80','806a5e'),
                        ('Musta graniitti','55534f','3b393a'), ('Sokkeli','99918b','757069'), ('Puu','b08860','85623e'), ('Tervapuu','5f4636','42312a'), ('Betoni','cfcac1','aea89e'),
                        ('Ruskea ovi','7a4a30','573220'), ('Vihreä ovi','4d6b55','37503e'), ('Kappeli','f6f3ec','e2dcd2')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Pelti musta','55575d','3d3f45'), ('Pelti punainen','94483a','6f3329'), ('Pelti harmaa','9a9fa4','767c83'), ('Pelti ruskea','735647','533d31'),
                        ('Kupari','96ac93','74897a'), ('Kupari tumma','849d86','637b69'), ('Kappelin kupari','8aa694','688271')):
    surface(name,tone,.5,.15,(shade,(1.2,1.2,1.8),.006))
city_pantiles('Savitiili','b3634a','86452f',rib=.08,course=.09)
surface('Rauta','383d41',.45,.5)
surface('Kulta','ecbb50',.3,.7)
surface('Asfaltti','857f7c',.9,texture=('6e6966',(2.2,2.2,2.2),.006))
surface('Sora','cdb795',.92,texture=('ac9673',(2.8,2.8,2.8),.012))
surface('Kynnös','8a6c53',.95,texture=('5f4836',(1.2,3.4,1.2),.03))
surface('Sänki','cdb57d',.92,texture=('ab925c',(1.4,3.8,1.4),.02))
surface('Oras','93b255',.92,texture=('6f913f',(1.4,3.8,1.4),.02))
surface('Jää','edf4f7',.3,0,('c9dde6',(1.7,1.7,1.7),.008))
surface('Jään reuna','a5c8d3',.35)
for name,tone,shade,valo,teho in (('Kirkkolasi','6d7f84','3e4c52','ffb35a',1.9), ('Ruutu valo','6f7a7c','465055','ffbb68',2.1), ('Ruutu lamppu','857d70','5a5049','ff9f45',1.7),
                                  ('Ruutu verho','a39a90','6f6862','ffc890',.5)):
    surface(name,tone,.24,.1,(shade,(4.,4.,2.),.001),teho).node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(valo)
RUUDUT = ('Ruutu valo','Ruutu lamppu','cool','Ruutu valo','Ruutu verho','Ruutu lamppu','cool')


def maapera():
    """Turf in April: green coming through last year's straw, mud along the water, old snow where the mesh says so."""
    mat = surface('Nurmi','8fa84f',.93,texture=('688438',(1.7,1.7,1.7),.02))
    g = Verkko(mat)
    at = g.node('NewGeometry')
    laji = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Laji',out=1)).node
    laikku, hieno = g.noise(at,.42,5.), g.noise(at,3.4,4.)
    kuiva = g.ease(g.math('ADD',g.math('ADD',g.math('MULTIPLY',laikku,.75),g.math('MULTIPLY',hieno,.25)),laji.outputs[0]),.5,.74)
    tone = g.blend(g.math('MULTIPLY',kuiva,.8),g.base(),g.blend(hieno,color('a08b50'),color('c8b275')))
    tone = g.blend(g.ease(g.math('ADD',laji.outputs[1],g.math('MULTIPLY',hieno,.5)),.75,1.15),tone,g.blend(hieno,color('75604a'),color('ad9670')))
    lumi = g.ease(g.math('ADD',laji.outputs[2],g.math('ADD',g.math('MULTIPLY',g.noise(at,1.1,5.),.8),g.math('MULTIPLY',hieno,.2))),.96,1.02)
    g.paint(g.blend(lumi,tone,color('eff3f8')))
    bd._fade(mat,seutu.haze,seutu.sky)


maapera()
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .016
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .08
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2a4342'),color('648481')


class Osa(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. k is the size of a metre."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Osa) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def side(self, turn):
        """The same plot seen from another side."""
        return Osa(self,0,0,0,turn)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > 2.


# --- The river ------------------------------------------------------------------------------

group('09  •  Keravanjoki')
asemat, s = [], 0.
while s < JOKI.length:
    asemat.append(s)
    s += .3 if JOKI.at(s)[1] < 14. else .7


def vedenpinta(i, j):
    x, d, _ = JOKI.at(asemat[i],(j/12-.5)*2*(puoli(JOKI.at(asemat[i])[1])+.3))
    return xyz(x,d,vesi(d)+.006*sin(1.9*x-2.7*d+sin(.9*x))+.004*sin(4.1*x+3.3*d))


grid_mesh('Keravanjoki',len(asemat)-1,12,vedenpinta,'Fjord')
jaa = Random(77)
for side in (-1,1):                                  # the last ice along both banks
    vs, fs, ids = [], [], []
    for i,s in enumerate(steps(20.,JOKI.length,.22)):
        d = JOKI.at(s)[1]
        a = sin(.31*s+2.*side)+.7*sin(.83*s+side)+.4*sin(2.3*s)
        w = max(-.12,(.12+.27*a+jaa.uniform(-.05,.05))*puoli(d)/2.)
        for o,h in ((.12,.035),(-w,.035),(-w-.012,-.05)):
            x, e, _ = JOKI.at(s,side*(puoli(d)+o))
            vs.append(xyz(x,e,vesi(d)+h))
        if i:
            for j in (0,1):
                k = 3*i+j
                fs.append((k-3,k,k+1,k-2)[::side])
                ids.append(j)
    mesh('Rantajää',vs,fs,['Jää','Jään reuna'],True,ids)
b = city_parts()
for j in range(64):
    s, u = jaa.uniform(26.,JOKI.length-4.), jaa.uniform(-1.3,1.3)
    x, d, _ = JOKI.at(s,u)
    n, r, o = jaa.randint(5,8), jaa.uniform(.1,.34), jaa.uniform(0,6)
    rim = [(x+r*k*cos(o+2*pi*i/n)*1.3,d+r*k*sin(o+2*pi*i/n)) for i in range(n) for k in (jaa.uniform(.75,1.2),)]
    if d < 24.:
        z = vesi(d)+.034+.0018*(j%13)                 # no two at one level, some touch
        b.add([(*p,vesi(d)-.03) for p in rim]+[(*p,z) for p in rim],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'Jään reuna')
        b.face([(*p,z) for p in rim],'Jää')
b.draw('Jäälautat',0,0,0)

# --- The ground -----------------------------------------------------------------------------

group('08  •  Maa')
LUMI = [(-25.,-41.,2.6,1.),(-30.,-33.,2.4,.8),(14.6,-35.9,2.2,.6),(25.,-43.,3.,1.),(3.4,-45.6,1.2,.5),(-6.,-35.,1.2,.4),(12.9,-15.6,1.4,.4),(24.,3.,2.2,.7),
        (-19.,3.,1.8,.6),(-27.,9.,2.4,.7),(-34.,-14.,2.2,.6),(33.,-14.,2.2,.7),(-33.,-50.,3.,1.1),(22.,-56.,3.,1.),(-12.5,-54.,1.8,.7),(31.,-27.,2.2,.7)]


def laji(x, d):
    """Straw, mud and snow for the shader."""
    lumi = max(1-((x-a)/p)**2-((d-c)/q)**2 for a,c,p,q in LUMI)
    return .02+.12*(JOKI.near(x,d)[0] < 0), 1-smooth((abs(JOKI.near(x,d)[0])-puoli(d))/.9), max(-.4,.33+.26*lumi if lumi > -.6 else -.4)


def nurmi(points, wide):
    """Turf over rows of (x, d) points."""
    ob = mesh('Continuous park',[xyz(x,d,maa(x,d)) for x,d in points],[(j*wide+i,j*wide+i+1,(j+1)*wide+i+1,(j+1)*wide+i)
                                                                      for j in range(len(points)//wide-1) for i in range(wide-1)],'Nurmi',True)
    ob.data.attributes.new('Laji','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in points for v in laji(*p)])


rivit = steps(-78.,-26.,1.)[:-1]+steps(-26.,14.,.48)[:-1]+steps(14.,24.,.8)
nurmi([(x,d) for d in rivit for x in (lambda r: [r*(2*i/150-1) for i in range(151)])(lens.reach(d)+3.)],151)
ylos = [s for s in steps(0.,JOKI.length,.8) if 22.6 < JOKI.at(s)[1] < 86.][::-1]           # the banks farther up
nurmi([JOKI.at(s,o*seutu.size(JOKI.at(s)[1]))[:2] for s in ylos for o in (-10.,-6.,-4.4,-3.4,-2.8,-2.3,-1.6,0.,1.6,2.3,2.8,3.4,4.4,6.,10.)],15)


def matta(corners, m, z=.03, name='Field', kulmat=(.08,.25)):
    """A field with rounded corners, draped on the ground. Give a convex outline, counterclockwise."""
    kant = list(corners)
    for t in kulmat:
        kant = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kant,kant[1:]+kant[:1]) for k in (t,1-t)]
    kant = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kant,kant[1:]+kant[:1])
            for k in steps(0.,1.,.6/max(.1,hypot(b[0]-a[0],b[1]-a[1])))[:-1]]
    n, mitt = len(kant), [sum(q[i] for q in kant)/len(kant) for i in (0,1)]
    vs = [xyz(x,d,maa(x,d)-.1) for x,d in kant]
    for t in (1.,.85,.7,.55,.4,.2):
        vs += [xyz(x,d,maa(x,d)+z) for x,d in ((lerp(mitt[0],x,t),lerp(mitt[1],d,t)) for x,d in kant)]
    vs.append(xyz(*mitt,maa(*mitt)+z))
    fs = [(r*n+k,r*n+(k+1)%n,(r+1)*n+(k+1)%n,(r+1)*n+k) for r in range(6) for k in range(n)]
    mesh(name,vs,fs+[(6*n+k,6*n+(k+1)%n,7*n) for k in range(n)],m,True)


def tie(points, half, m='Sora', z=.035, name='Road bed'):
    """A road or a path along a line, half its width to either side, draped on the ground."""
    way = Vayla(points)
    vs = [xyz(x,d,maa(x,d)+h) for s in steps(0.,way.length,.5) for o,h in ((half,-.08),(half,z),(0.,z+.02),(-half,z),(-half,-.08))
          for x,d in (way.at(s,o)[:2],)]
    mesh(name,vs,[(5*i+j,5*i+5+j,5*i+6+j,5*i+1+j) for i in range(len(vs)//5-1) for j in range(4)],m,True)
    return way


SILTA, KANSI = JOKI.near(.6,-18.2)[1], 3.            # station of the bridge and half its length
etela, pohjoinen = (JOKI.at(SILTA,s*(KANSI-.1))[:2] for s in (-1,1))
KIRKKOTIE = tie([pohjoinen,(-1.5,-13.7),(-5.6,-12.9),(-10.5,-11.8),(-18.,-10.8),(-28.,-8.6),(-46.,-3.5)],.6,'Asfaltti')
KUJA = tie([(-10.3,-11.8),(-12.7,-6.5),(-13.8,0.),(-13.6,7.),(-11.4,14.),(-8.,21.)],.5)
ETELATIE = tie([etela,(3.6,-24.),(5.7,-30.),(7.4,-39.),(8.4,-50.),(9.4,-80.)],.6,'Asfaltti')
tie([(-1.5,-13.7),(2.4,-12.1),(6.6,-8.4),(9.1,-3.6),(8.4,2.),(6.6,7.),(7.,13.)],.24,name='Gravel')
tie([(-12.8,-8.6),(-15.4,-16.),(-17.,-24.),(-18.6,-32.),(-16.8,-41.),(-10.6,-48.6),(-8.6,-58.),(-14.,-72.)],.2,name='Gravel')          # footpath on the river bank
PIHATIE = tie([(5.7,-30.),(10.4,-29.),(15.,-30.6),(20.,-28.6),(27.,-22.),(38.,-17.)],.42)

# --- St Lawrence ----------------------------------------------------------------------------
# All measures in this part are real metres.


def suippo(w, z0, z1, rise, n=5):
    """The outline of a pointed opening, from its lower left corner."""
    a = [(w/2*(1-(i/n)**1.8),z1-rise+rise*i/n) for i in range(n)]
    return [(-w/2,z0),(w/2,z0)]+a+[(0.,z1)]+[(-u,h) for u,h in a[::-1]]


def laatta(f, u, y, outline, m):
    """A flat shape y in front of the wall."""
    f.face([(u+a,y,h) for a,h in outline],m)


def kehys(f, u, y, sisa, ulko, syvyys, m):
    """A moulding between two outlines with equally many points, from its front y back into the wall."""
    n = len(sisa)
    f.add([(u+a,e,h) for e,line in ((y,sisa),(y,ulko),(y+syvyys,ulko),(y+syvyys,sisa)) for a,h in line],
          [q for i in range(n) for j in ((i+1)%n,) for q in ((i,j,n+j,n+i)[::-1],(n+i,n+j,2*n+j,2*n+i)[::-1],(3*n+i,3*n+j,j,i)[::-1])],m)


def suippoikkuna(f, u, y, z0, z1, w, rise, glas='Kirkkolasi', ram='Tiili', b=.42, poster=1, tone='Kalkki'):
    """A pointed window: a moulded brick surround, glass, mullions and a round light on top."""
    laatta(f,u,y-.04,suippo(w,z0,z1,rise),glas)
    kehys(f,u,y-.3,suippo(w,z0,z1,rise),suippo(w+2*b,z0-.6*b,z1+1.35*b,rise+b),.4,ram)
    f.block(u,y-.22,z0-.35*b,w+2.6*b,.5,.2,'Graniitti')
    for i in range(poster):
        c, g = u-w/2+(i+1)*w/(poster+1), .09
        f.block(c,y-.1,(z0+z1-.8*rise)/2,2*g,.16,z1-.8*rise-z0,tone)
    if poster:
        r, n = .27*w, 10
        for i in range(n):
            a, e = 2*pi*i/n, 2*pi*(i+1)/n
            f.face([(u+k*cos(t),y-.17,z1-.55*rise+k*sin(t)) for k,t in ((r-.1,a),(r+.1,a),(r+.1,e),(r-.1,e))],tone)
        for z in steps(z0,z1-rise,1.2)[1:-1]:
            f.block(u,y-.08,z,w,.1,.08,'Rauta')


def kulmakivet(q, a, b, z0, z1, m='Graniitti'):
    """Dressed stones on a corner."""
    s, t = copysign(1,a), copysign(1,b)
    n = round((z1-z0)/.62)
    for i in range(n):
        w, l = ((1.15,.7),(.7,1.15))[i%2]
        q.block(a-s*(w/2-.07),b-t*(l/2-.07),z0+(i+.5)*(z1-z0)/n,w,l,(z1-z0)/n-.05,m)


def risti(f, u, y, z, h, m='Kulta', t=.13):
    f.block(u,y,z+h/2,t,t,h,m)
    f.block(u,y,z+.66*h,.62*h,t,t,m)


def huippu(q, u, v, rows, sivut, m, kierto=0., pallo=.3, tanko=2.4):
    """A copper spire with its ball. Returns the height of the tip."""
    lathe(q,u,v,rows,m,sivut,kierto)
    z = rows[-1][0]
    lathe(q,u,v,[(z-.1,.09),(z+tanko,.05)],'Rauta',5)
    lathe(q,u,v,[(z+.25,.05),(z+.25+.5*pallo,.85*pallo),(z+.25+pallo,pallo),(z+.25+1.5*pallo,.85*pallo),(z+.25+2*pallo,.05)],'Kulta',8)
    return z+tanko


group('10  •  Pyhän Laurin kirkko')
A, B, RAYSTAS, HARJA = 13.8, 8.7, 8.2, 20.6          # half the length and width, eaves and ridge
KALTE = (HARJA-RAYSTAS)/B
ETELA, LANSI, ITAAN = 0., -pi/2, pi/2                # turns of the fronts
b = city_parts()
K = Osa(b,*KIRKKO,PIHA,ITA,KM)                        # u to the east, v to the north
plots.reserve(*KIRKKO,2*A*KM+.7,2*B*KM+.7,ITA,fixed=True)
K.block(0,0,RAYSTAS/2-1.5,2*A,2*B,RAYSTAS+3.,'Harmaakivi')
rings(K,[[(s*(A+o),t*(B+o),z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,o in ((-3.,.35),(.75,.35),(1.,.02))],'Graniitti')
for s,t in ((-1,-1),(1,-1),(-1,1)):
    kulmakivet(K,s*A,t*B,1.,RAYSTAS-1.1)
f = K.side(ETELA)
for u in (-9.6,-3.2,3.2,9.6):
    suippoikkuna(f,u,-B,2.6,7.,1.9,1.9,poster=2)
for z,h,o in ((RAYSTAS-1.05,.22,.1),(RAYSTAS-.28,.5,.16)):
    f.block(0,-B-o/2,z,2*A+.1,o,h,'Tiili')
for i in range(37):
    f.block((i-18)*.74,-B-.07,RAYSTAS-.72,.34,.16,.44,'Tiili')
b.draw('Pyhän Laurin kirkko',0,0,0)

b = city_parts()                                     # copper roof with standing seams and three small lucarnes
K = Osa(b,*KIRKKO,PIHA,ITA,KM)
OVER = .55
for s in (-1,1):
    f = K.side(ETELA if s < 0 else pi)
    e, a = RAYSTAS-OVER*KALTE, A-.35
    polygon(f.side(pi/2),[(-B-OVER,e+.05),(0,HARJA+.05),(0,HARJA+.3),(-B-OVER,e+.3)],-a,2*a,'Kupari')
    f.block(0,-B-OVER-.05,e+.12,2*a,.22,.2,'Kupari tumma')
    for i in range(1,26):
        u, c, o = -a+i*2*a/26, .045, .13
        q = [(-B-OVER,e+.3),(0,HARJA+.3)]
        f.face([(u-c,q[0][0],q[0][1]),(u-c,q[0][0],q[0][1]+o),(u-c,q[1][0],q[1][1]+o),(u-c,q[1][0],q[1][1])],'Kupari tumma')
        f.face([(u-c,q[0][0],q[0][1]+o),(u+c,q[0][0],q[0][1]+o),(u+c,q[1][0],q[1][1]+o),(u-c,q[1][0],q[1][1]+o)],'Kupari')
        f.face([(u+c,q[0][0],q[0][1]),(u+c,q[1][0],q[1][1]),(u+c,q[1][0],q[1][1]+o),(u+c,q[0][0],q[0][1]+o)],'Kupari tumma')
    for u in (-8.2,-1.6,5.,9.6)[::3 if s > 0 else 1][:3]:
        z = 12.4
        v = -B+(z-RAYSTAS)/KALTE
        polygon(f,[(u-.75,z-.2),(u+.75,z-.2),(u+.75,z+.95),(u,z+2.1),(u-.75,z+.95)],v-.5,2.4,'Kupari tumma')
        laatta(f,u,v-.53,suippo(.8,z+.15,z+1.35,.5),'Rauta')
b.draw('Kirkon katto',0,0,0)

b = city_parts()                                     # the west gable: brick with rows of lime-washed blind niches
K = Osa(b,*KIRKKO,PIHA,ITA,KM)
for turn,koristeltu in ((LANSI,True),(ITAAN,False)):
    f = K.side(turn)
    y, g = -A-.12, B+.2
    polygon(f,[(-g,RAYSTAS-.7),(g,RAYSTAS-.7),(g,RAYSTAS+.35),(0,HARJA+.95),(-g,RAYSTAS+.35)],y,.95,'Tiili')
    k = (HARJA+.6-RAYSTAS)/g
    for s in (-1,1):                                 # the coping
        polygon(f,[(s*g,RAYSTAS+.3),(s*(g+.18),RAYSTAS+.45),(0,HARJA+1.35),(0,HARJA+.9)][::s],y-.12,1.2,'Kupari tumma')
        f.block(s*(g-.1),y+.45,RAYSTAS+.55,.95,1.3,.8,'Graniitti')
        lathe(f,s*(g-.1),y+.45,[(RAYSTAS+.9,.62),(RAYSTAS+2.7,.05)],'Kupari tumma',4,pi/4)
    risti(f,0,y+.4,HARJA+1.2,1.5,'Graniitti',.26)
    if not koristeltu:
        continue
    f.block(0,y-.08,RAYSTAS-.75,2*g+.1,.2,.26,'Graniitti')
    for z,c in ((RAYSTAS+.05,8.1),(RAYSTAS+4.75,4.75),(RAYSTAS+8.15,2.3)):       # bands of small triangles
        n = round(c/.52)
        for i in range(-n,n+1):
            f.face([(.52*i-.2,y-.03,z),(.52*i+.2,y-.03,z),(.52*i,y-.03,z+.42)],'Kalkki')
    for z,h,w,line in ((RAYSTAS+.95,3.3,1.12,(-6.05,-4.55,-3.02,-1.52,0.,1.52,3.02,4.55,6.05)),(RAYSTAS+5.6,2.25,.95,(-2.95,-1.48,0.,1.48,2.95))):
        for u in line:
            t = min(h,(HARJA-RAYSTAS)*(1-(abs(u)+.75)/B)-(z-RAYSTAS)+.1)
            if t > 1.:
                laatta(f,u,y-.02,suippo(w,z,z+t,.8),'Kalkki')
                kehys(f,u,y-.14,suippo(w,z,z+t,.8),suippo(w+.3,z-.12,z+t+.24,.9),.2,'Tiili')
                f.block(u,y-.05,z+.45*t,.1,.1,.75*t,'Tiili')
    n = 12                                           # a cross in a ring on top
    for r0,r1,o,m in ((0.,.72,.03,'Kalkki'),(.72,.95,.14,'Tiili')):
        for i in range(n):
            p, q = 2*pi*i/n, 2*pi*(i+1)/n
            z = RAYSTAS+9.75
            f.face([(r0*cos(p),y-o,z+r0*sin(p)),(r1*cos(p),y-o,z+r1*sin(p)),(r1*cos(q),y-o,z+r1*sin(q)),(r0*cos(q),y-o,z+r0*sin(q))],m)
    risti(f,0,y-.1,RAYSTAS+9.2,1.1,'Tiili',.2)
    # The portal, stepped in brick under a small gable of its own.
    y = -A
    polygon(f,[(-2.5,-1.),(2.5,-1.),(2.5,4.3),(0.,7.1),(-2.5,4.3)],y-.7,.9,'Tiili')
    for s in (-1,1):
        polygon(f,[(s*2.75,4.1),(s*2.85,4.45),(0.,7.65),(0.,7.05)][::s],y-.85,1.1,'Kupari tumma')
        f.block(s*2.5,y-.55,1.9,.7,.9,5.2,'Graniitti')
        lathe(f,s*2.5,y-.55,[(4.5,.5),(6.2,.05)],'Kupari tumma',4,pi/4)
    for w,h,o,m in ((3.6,5.,.76,'Kalkki'),(3.1,4.7,.82,'Tiili'),(2.6,4.4,.88,'Kalkki'),(2.2,4.1,.94,'Ruskea ovi')):
        laatta(f,0,y-o,suippo(w,.1,h,1.7),m)
    f.block(0,y-.97,1.6,.08,.05,3.,'Rauta')
    for z in (1.,2.4):
        f.block(0,y-.97,z,1.9,.05,.12,'Rauta')
    for s in (-1,1):
        suippoikkuna(f,s*5.4,y,2.6,6.4,1.5,1.5,poster=1)
b.draw('Länsipääty',0,0,0)

b = city_parts()                                     # the turret on the ridge, with its golden cock
K = Osa(b,*KIRKKO,PIHA,ITA,KM)
q = Osa(K,1.2,0,HARJA)
q.block(0,0,.2,2.7,2.7,2.4,'Kupari tumma')
lathe(q,0,0,[(1.3,2.),(1.55,2.),(2.,1.35)],'Kupari',4,pi/4)
for i in range(8):
    a = pi/8+i*pi/4
    q.vertical(1.02*cos(a),1.02*sin(a),1.9,4.,.13,'Kalkki',n=5)
lathe(q,0,0,[(1.9,.62),(4.,.62)],'Rauta',8,pi/8)
lathe(q,0,0,[(3.9,1.3),(4.15,1.42),(4.35,1.3)],'Kupari tumma',8,pi/8)
z = huippu(q,0,0,[(4.3,1.28),(5.1,.82),(8.2,.42),(11.7,.07)],8,'Kupari',pi/8,.24,2.)
polygon(q.side(-ITA+.5),[(-.72,z+.35),(-.5,z-.05),(.3,z-.12),(.62,z+.3),(.78,z+.68),(.5,z+.66),(.22,z+.3),(-.3,z+.36),(-.62,z+.86),(-.86,z+.72)],-.04,.08,'Kulta')
b.draw('Kattoratsastaja ja kukko',0,0,0)

# The belfry: granite below, a lofty copper spire between four gables above.
b = city_parts()
T = Osa(b,*TAPULI,PIHA,ITA,KM)
W, YLA = 4.25, 15.6
plots.reserve(*TAPULI,2*W*KM+.6,2*W*KM+.6,ITA,fixed=True)
T.block(0,0,YLA/2-1.5,2*W,2*W,YLA+3.,'Harmaakivi')
rings(T,[[(s*(W+o),t*(W+o),z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,o in ((-3.,.4),(.9,.4),(1.2,.02))],'Graniitti')
rings(T,[[(s*(W+o),t*(W+o),z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,o in ((8.3,.02),(8.45,.22),(8.75,.22),(9.,.02))],'Graniitti')
for s in (-1,1):
    for t in (-1,1):
        kulmakivet(T,s*W,t*W,1.2,8.3)
        kulmakivet(T,s*W,t*W,9.,YLA-.4)
for turn in (ETELA,LANSI,ITAAN,pi):
    f = T.side(turn)
    y = -W
    if turn in (ETELA,LANSI):
        for z in (3.4,6.2):
            laatta(f,0,y-.05,suippo(.62,z,z+1.3,.4),'smoke')
            kehys(f,0,y-.14,suippo(.62,z,z+1.3,.4),suippo(1.1,z-.2,z+1.65,.6),.2,'Tiili')
    if turn == LANSI:
        polygon(f,[(-1.5,-.5),(1.5,-.5),(1.5,2.2),(0,3.2),(-1.5,2.2)],y-.3,.4,'Tiili')
        laatta(f,0,y-.33,suippo(1.9,.1,2.5,.9),'Vihreä ovi')
    for u in (-1.7,1.7):                             # louvres of the bell chamber
        laatta(f,u,y-.04,suippo(1.6,10.,14.1,1.4),'Rauta')
        kehys(f,u,y-.26,suippo(1.6,10.,14.1,1.4),suippo(2.4,9.75,14.75,1.8),.36,'Tiili')
        for i in range(6):
            f.block(u,y-.1,10.35+.55*i,1.5,.16,.12,'Puu')
    f.block(0,y-.12,YLA-.25,2*W+.3,.3,.5,'Tiili')
    g, h = 2.95, 6.1                                 # one of the four gables
    polygon(f,[(-g,YLA-.1),(g,YLA-.1),(0,YLA+h)],y-.05,.7,'Tiili')
    for s in (-1,1):
        polygon(f,[(s*g,YLA-.1),(s*(g+.32),YLA),(0,YLA+h+.6),(0,YLA+h)][::s],y-.2,.95,'Kupari tumma')
    laatta(f,0,y-.08,suippo(1.25,YLA+.7,YLA+3.5,1.),'Kalkki')
    kehys(f,0,y-.2,suippo(1.25,YLA+.7,YLA+3.5,1.),suippo(1.7,YLA+.5,YLA+3.9,1.2),.25,'Tiili')
    for s in (-1,1):
        laatta(f,s*1.42,y-.08,suippo(.6,YLA+.7,YLA+2.1,.5),'Kalkki')
    for s in (-1,1):                                 # the roof behind it runs back into the spire
        f.face([(s*g,y+.1,YLA),(0,y+.1,YLA+h+.1),(0,-.7,YLA+h+.1),(s*1.4,-1.4,YLA)][::-s],'Kupari')
    lathe(T,W*cos(turn+pi/4)*1.27,W*sin(turn+pi/4)*1.27,[(YLA-.1,.95),(YLA+.5,.95),(YLA+3.,.05)],'Kupari tumma',4,turn+ITAAN/2)
rows = [(YLA,W*1.06),(YLA+3.,2.75),(YLA+7.5,1.72),(YLA+14.6,.1)]
for s in range(8):                                   # an octagonal spire over a square foot
    a, e = pi/8+s*pi/4, pi/8+(s+1)*pi/4
    for i,((z,r),(q,p)) in enumerate(zip(rows,rows[1:])):
        T.face([(r*1.06*cos(a),r*1.06*sin(a),z),(r*1.06*cos(e),r*1.06*sin(e),z),(p*1.06*cos(e),p*1.06*sin(e),q),(p*1.06*cos(a),p*1.06*sin(a),q)],
               ('Kupari','Kupari tumma')[s%2])
TORNI = huippu(T,0,0,[(YLA+14.5,.14),(YLA+14.7,.1)],6,'Kupari',0.,.34,2.3)
risti(T.side(-.2),0,0,TORNI-.2,1.2,'Kulta',.12)
b.draw('Kellotapuli',0,0,0)

# --- Churchyard and bridge -------------------------------------------------------------------

group('11  •  Kirkkomaa')
LAATIKKO = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
kivi = Random(1450)


def lohkare(b, x, d, z, w, l, h, turn, m, epa=.12):
    """An uneven block on its base."""
    q = Osa(b,x,d,z,turn)
    q.add([(i*w/2*kivi.uniform(1-epa,1+epa),j*l/2*kivi.uniform(1-epa,1+epa),k*h*kivi.uniform(1-epa,1.)) for k in (0,1) for j in (-1,1) for i in (-1,1)],LAATIKKO,m)


def kiviaita(b, p, q, h=.4, l=.3, koko=.27, rivit=3):
    """A wall of piled boulders from p to q, with gaps cut by the caller."""
    n, turn = hypot(q[0]-p[0],q[1]-p[1]), atan2(q[1]-p[1],q[0]-p[0])
    for j in range(rivit):
        s = kivi.uniform(-.1,0.)
        while s < n:
            w = koko*kivi.uniform(.7,1.6)
            t = min(1.,(s+w/2)/n)
            x, d = lerp(p[0],q[0],t), lerp(p[1],q[1],t)
            z = maa(x,d)-(.12 if j == 0 else 0.)+j*h/rivit
            lohkare(b,x,d,z,1.03*w,l*(1.1-.1*j),h/rivit+(.12 if j == 0 else 0.)+.02,turn,'Muurikivi' if kivi.random() < .8 else 'Graniitti')
            s += w


b = city_parts()
PORTTI = kartta(-19.5,-14.4)
g = atan2(PORTTI[1]-MUURI[0][1],PORTTI[0]-MUURI[0][0])
aukko = [(PORTTI[0]+s*.62*cos(g),PORTTI[1]+s*.62*sin(g)) for s in (-1,1)]
for p,q in ((MUURI[0],aukko[0]),(aukko[1],MUURI[1])):
    kiviaita(b,p,q,.46)
kiviaita(b,MUURI[3],MUURI[0],.44)
kiviaita(b,MUURI[1],MUURI[2],.4,.3,.34,2)
kiviaita(b,MUURI[2],MUURI[3],.4,.3,.34,2)
for x,d in aukko:                                    # gate posts, and the iron gate swung open
    q = Osa(b,x,d,maa(x,d)-.1,g)
    q.block(0,0,.45,.36,.36,.9,'Kalkki')
    q.block(0,0,.92,.46,.46,.07,'Graniitti')
    lathe(q,0,0,[(.95,.3),(1.2,.02)],'Kupari tumma',4,pi/4)
for s,(x,d) in zip((-1,1),aukko):
    q = Osa(b,x-s*.18*cos(g),d-s*.18*sin(g),maa(x,d)+.04,g+pi/2-s*.25)
    for z in (.08,.42):
        q.block(.24,0,z,.48,.025,.03,'Rauta')
    for i in range(6):
        q.block(.04+.085*i,0,.28+.03*sin(pi*i/5),.018,.018,.52,'Rauta')
b.draw('Kirkkomaan kiviaita',0,0,0)
for line in ([PORTTI,kartta(-19.,-8.),kartta(-17.6,0.)],[kartta(-19.,-10.),kartta(-8.,-12.),kartta(12.,-12.4)],[kartta(-17.6,0.),kartta(-19.,6.),kartta(-24.,14.),kartta(-8.,15.)]):
    tie(line,.26,z=.025,name='Gravel')


def hauta(q, laji, h, m):
    """A gravestone on its base, in real metres."""
    q.block(0,0,.05,.8,.5,.3,'Graniitti')
    if laji == 0:
        polygon(q,suippo(.62,.15,h,.35,3),-.09,.18,m)
    elif laji == 1:
        q.block(0,0,.15+h/2,.7,.2,h,m)
    elif laji == 2:
        q.block(0,0,.2+.65*h,.14,.14,1.3*h,m)
        q.block(0,0,.2+.95*h,.66,.13,.14,m)
    else:
        lathe(q,0,0,[(.15,.3),(.15+1.5*h,.2),(.15+1.75*h,.02)],m,4,pi/4)


b, kynttilat = city_parts(), []
kiviat = ('Graniitti','Musta graniitti','Graniitti ruskea','Musta graniitti','Graniitti','Kalkki')
for i,n in enumerate((-12.6,-10.4,-7.2,-4.2,-1.4,2.,14.6,17.2,12.)):
    for j in range(24):
        e = -30.6+2.12*j+kivi.uniform(-.25,.25)
        if n > 3 and e < -13 and abs(n-8) < 7 or abs(n+11.9) < 1.3 and e > -21 or abs(e+18.6) < 1.7 and n < 9 or abs(n+n*.0) < A and -A-2.4 < e < A+1.6 and abs(n) < B+1.4:
            continue
        x, d = kartta(e,n+kivi.uniform(-.2,.2))
        if ulkona(x,d) or min(hypot(x-u,d-v) for u,v in MUURI) < .9 or hypot(e+22.,n-8.) < 7.4 or kivi.random() < .14:
            continue
        hauta(Osa(b,x,d,maa(x,d),ITA+kivi.uniform(-.08,.08),M),kivi.choice((0,0,1,1,1,2,3)),kivi.uniform(.8,1.35),kivi.choice(kiviat))
        if kivi.random() < .2:
            kynttilat.append(kartta(e+.45,n-.5))
for x,d in kynttilat:                                # grave lanterns
    b.block(x,d,maa(x,d)+.06,.06,.06,.12,'honey')
b.draw('Hautakivet',0,0,0)

group('12  •  Kirkkosilta')
x, d, h = JOKI.at(SILTA)
HOLVI, PENKKA = 1.62, maa(*pohjoinen)
b = city_parts()
q = Osa(b,x,d,0.,h-pi/2)                             # u towards the church, v downstream


def kansi(u):
    return lerp(maa(*etela),PENKKA,.5+u/(2*KANSI))+.03+.46*(1-(u/KANSI)**2)


def kaari(u):
    t = 1-(u/HOLVI)**2
    return vesi(d)-.3 if t <= 0 else vesi(d)-.02+.6*sqrt(t)


us = sorted({*steps(-KANSI,KANSI,.2),*(HOLVI*cos(pi*i/16) for i in range(17))})
LEV = .74
for a,c in zip(us,us[1:]):
    for s in (-1,1):
        q.face([(a,s*LEV,kaari(a)),(c,s*LEV,kaari(c)),(c,s*LEV,kansi(c)),(a,s*LEV,kansi(a))][::-s],'Harmaakivi')
        if max(abs(a),abs(c)) <= HOLVI+.01:          # voussoirs
            q.face([(a,s*(LEV+.015),kaari(a)),(c,s*(LEV+.015),kaari(c)),(c*1.08,s*(LEV+.015),kaari(c)+.13),(a*1.08,s*(LEV+.015),kaari(a)+.13)][::-s],'Graniitti')
    q.face([(a,LEV,kaari(a)),(c,LEV,kaari(c)),(c,-LEV,kaari(c)),(a,-LEV,kaari(a))],'Graniitti ruskea')
    q.face([(a,-LEV,kansi(a)),(c,-LEV,kansi(c)),(c,LEV,kansi(c)),(a,LEV,kansi(a))],'Asfaltti')
for s in (-1,1):                                     # kerbs, white posts and rails
    for a,c in zip(us,us[1:]):
        t = [(a,kansi(a)),(c,kansi(c)),(c,kansi(c)+.1),(a,kansi(a)+.1)]
        polygon(q,t,s*(LEV-.06)-.07,.14,'Graniitti')
        for z in (.2,.36):
            polygon(q,[(a,kansi(a)+z),(c,kansi(c)+z),(c,kansi(c)+z+.04),(a,kansi(a)+z+.04)],s*(LEV-.06)-.02,.04,'Valkoinen')
    for u in steps(-KANSI,KANSI,.6):
        q.block(u,s*(LEV-.06),kansi(u)+.22,.07,.07,.4,'Valkoinen')
b.draw('Kirkkosilta',0,0,0)

# --- Wooden houses ------------------------------------------------------------------------------

lott, talot, savut = Random(1898), [], []


def ikkuna(f, u, y, z, w, h, lista='Lauta valkoinen', ruudut=3, glas=None):
    """A casement in its painted frame, in real metres."""
    f.block(u,y-.03,z+h/2,w+.34,.1,h+.3,lista)
    f.block(u,y-.07,z+h+.2,w+.5,.2,.09,lista)
    f.face([(u-w/2,y-.09,z),(u+w/2,y-.09,z),(u+w/2,y-.09,z+h),(u-w/2,y-.09,z+h)],glas or lott.choice(RUUDUT))
    g = .045
    f.face([(u-g,y-.11,z),(u+g,y-.11,z),(u+g,y-.11,z+h),(u-g,y-.11,z+h)],lista)
    for i in range(1,ruudut):
        t = z+h*i/ruudut
        f.face([(u-w/2,y-.115,t-g),(u+w/2,y-.115,t-g),(u+w/2,y-.115,t+g),(u-w/2,y-.115,t+g)],lista)


def harjakatto(q, w, l, z, rise, m, yli=.45, paaty=.4, lista='Lauta valkoinen', saumat=.75):
    """A gabled roof with its ridge along u, white eaves and barge boards, and standing seams on tin."""
    k, a = rise/(w/2), l/2+paaty
    for side in (0.,pi):
        f = q.side(side)
        e = -w/2-yli
        polygon(f.side(pi/2),[(e,z-yli*k),(0,z+rise),(0,z+rise+.16),(e,z-yli*k+.16)],-a,2*a,m)
        f.block(0,e+.03,z-yli*k-.02,2*a,.1,.2,lista)
        for s in (-1,1):
            polygon(f.side(pi/2),[(e-.02,z-yli*k-.16),(0,z+rise-.16),(0,z+rise+.21),(e-.02,z-yli*k+.21)],s*a-.05,.1,lista)
        if saumat and m.startswith(('Pelti','Kupari')):
            n = round(2*a/saumat)
            for i in range(1,n):
                u, c, o = -a+2*a*i/n, .035, .09
                f.face([(u-c,e,z-yli*k+.16),(u-c,e,z-yli*k+.16+o),(u-c,0,z+rise+.16+o),(u-c,0,z+rise+.16)],m)
                f.face([(u-c,e,z-yli*k+.16+o),(u+c,e,z-yli*k+.16+o),(u+c,0,z+rise+.16+o),(u-c,0,z+rise+.16+o)],m)
    q.block(0,0,z+rise+.2,2*a,.3,.1,m)


def piippu(q, u, v, z, h=1.5, savu=0.):
    """A brick chimney on the roof."""
    q.block(u,v,z+h/2-.3,.75,.6,h+.6,'Tiili')
    q.block(u,v,z+h-.02,.95,.8,.14,'Graniitti')
    if savu:
        savut.append((*q.point(u,v,z+h+.05),savu))


def talo(b, x, d, turn, l=10., w=6.6, h=3.2, rise=3., m='Punamulta', katto='Pelti musta', *, lista='Lauta valkoinen', kuisti=None, piiput=(.1,), ovi='Ruskea ovi',
         kerros2=False, lasikuisti=False, tikkaat=False, savu=0.):
    """A wooden house in real metres. The long front looks along turn, kuisti is where its porch stands."""
    c, s = cos(turn), sin(turn)
    k = [maa(x+M*(u*c-v*s),d+M*(u*s+v*c)) for u in (-l/2,l/2) for v in (-w/2,w/2)]
    q, z = Osa(b,x,d,min(k),turn,M), (max(k)-min(k))/M+.5
    plots.reserve(x,d,(l+1.)*M,(w+1.)*M,turn,fixed=True)
    talot.append((x,d,turn,l,w))
    q.block(0,0,z/2-.5,l-.12,w-.12,z+1.,'Sokkeli')
    polygon(q.side(pi/2),[(-w/2,z),(w/2,z),(w/2,z+h),(0,z+h+rise),(-w/2,z+h)],-l/2,l,m)
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*(l/2-.08),j*(w/2-.08),z+h/2,.3,.3,h,lista)
    harjakatto(q,w,l,z+h,rise,katto,lista=lista)
    for side in range(4):
        a = side*pi/2
        if not q.faces(a):
            continue
        f, span, y = q.side(a), (w if side%2 else l), -(l if side%2 else w)/2
        n = max(2 if side%2 else 3,round(span/2.5))
        for storey in range(2 if kerros2 else 1):
            for i in range(n):
                u = (i+.5)*span/n-span/2
                if side == 0 and storey == 0 and kuisti is not None and abs(u-kuisti) < 1.7:
                    continue
                ikkuna(f,u,y,z+.75+storey*h/2,.95,1.5 if not kerros2 else 1.25,lista)
        f.block(0,y-.02,z+.03,span,.08,.14,lista)
        if kerros2:
            f.block(0,y-.02,z+h/2+.12,span,.08,.18,lista)
        if side%2:
            ikkuna(f,0,y,z+h+.35,.85,1.15,lista,2)
            f.block(0,y-.02,z+h-.02,w,.08,.18,lista)
    if kuisti is not None and q.faces():
        f, y, p, kh = Osa(q,kuisti,0,0), -w/2, 1.9, 2.5
        if lasikuisti:                               # a glazed veranda
            f.block(0,y-p/2,z+.4,2.9,p,1.9,m)
            for t in (0.,pi/2,-pi/2):
                g = Osa(f,0,y-p/2,0,t)
                span, e = (2.9,-p/2) if t == 0 else (p,-1.45)
                n = 4 if t == 0 else 3
                g.block(0,e+.05,z+1.95,span,.1,1.2,'Ruutu valo')
                for i in range(n+1):
                    g.block((i/n-.5)*span,e,z+1.95,.1,.16,1.25,lista)
                for t2 in (1.36,1.95,2.55):
                    g.block(0,e,z+t2,span,.14,.08,lista)
        else:
            f.block(0,y-p/2,z-.12,2.5,p,.24,'Puu')
            for s in (-1,1):
                f.block(s*1.1,y-p+.12,z+kh/2,.16,.16,kh,lista)
                f.block(s*1.1,y-p/2,z+.85,.08,p,.08,lista)
            f.block(0,y-.05,z+1.05,1.3,.12,2.2,lista)
        f.block(0,y-.09 if not lasikuisti else y-p-.05,z+1.,.98,.12,2.,ovi)
        harjakatto(Osa(f,0,y-p/2+.1,0,pi/2),2.7,p+.2,z+kh,1.2,katto,.25,.18,lista,0)
        polygon(f,[(-1.3,z+kh),(1.3,z+kh),(0,z+kh+1.1)],y-p+.05,.1,m)
        for i in range(3):
            f.block(0,y-p-.2-.28*i,z-.18-.17*i,1.6,.3,.17,'Graniitti')
    for u in piiput:
        piippu(q,u*l,.25,z+h+.86*rise,1.6,savu if u == piiput[0] else 0.)
    if tikkaat:
        f, k = q.side(0.), rise/(w/2)
        u = -.22*l
        for s in (-.24,.24):
            f.face([(u+s-.04,-w/2-.3,z+h+.1),(u+s+.04,-w/2-.3,z+h+.1),(u+s+.04,-.1,z+h+rise+.3),(u+s-.04,-.1,z+h+rise+.3)],'Rauta')
        for i in range(8):
            v = -w/2-.1+i*(w/2)/8.4
            f.block(u,v,z+h+(v+w/2)*k+.33,.5,.07,.07,'Rauta')
    return q


def aitta(b, x, d, turn, l=7., w=5., h=2.6, rise=2.2, m='Harmaa hirsi', katto='Lauta harmaa', ovet=1, lista='Harmaa hirsi'):
    """A barn or storehouse without windows. Its doors are braced boards."""
    c, s = cos(turn), sin(turn)
    k = [maa(x+M*(u*c-v*s),d+M*(u*s+v*c)) for u in (-l/2,l/2) for v in (-w/2,w/2)]
    q, z = Osa(b,x,d,min(k),turn,M), (max(k)-min(k))/M+.35
    plots.reserve(x,d,(l+.6)*M,(w+.6)*M,turn,fixed=True)
    for i in (-1,0,1):
        for j in (-1,1):
            q.block(i*(l/2-.3),j*(w/2-.3),z/2-.3,.7,.7,z+.6,'Sokkeli')
    polygon(q.side(pi/2),[(-w/2,z-.05),(w/2,z-.05),(w/2,z+h),(0,z+h+rise),(-w/2,z+h)],-l/2,l,m)
    for i in (-1,1):
        for j in (-1,1):
            q.block(i*(l/2-.06),j*(w/2-.06),z+h/2,.26,.26,h,lista)
    harjakatto(q,w,l,z+h,rise,katto,.4,.35,lista,.75)
    for i in range(ovet):
        u = ((i+.5)/ovet-.5)*l*.8
        q.block(u,-w/2-.04,z+1.05,2.,.12,2.1,'Lauta valkoinen' if m.startswith('Puna') else 'Tervapuu')
        q.block(u,-w/2-.08,z+1.05,1.75,.12,1.85,m if m.startswith('Puna') else 'Puu')
        for s in (-1,1):
            v = -w/2-.17-.015*s
            q.face([(u-s*.85,v,z+.15),(u-s*.85+.18,v,z+.15),(u+s*.85,v,z+1.95),(u+s*.85-.18,v,z+1.95)],'Lauta valkoinen' if m.startswith('Puna') else 'Tervapuu')
    return q


group('13  •  Kirkonkylä')
b = city_parts()                                     # between the churchyard and the river, and on the slope below the wall
talo(b,-4.5,-15.9,.16,9.6,6.4,3.1,3.1,'Punamulta','Pelti musta',kuisti=-1.,tikkaat=True,savu=1.3)
talo(b,-8.6,-15.6,-.14,8.6,6.2,3.1,2.9,'Okra','Savitiili',kuisti=1.2,lasikuisti=True)
talo(b,-12.7,-16.9,.95,9.4,6.6,3.2,3.,'Punamulta vaalea','Pelti ruskea',kuisti=0.,ovi='Vihreä ovi')
talo(b,3.1,-10.7,.5,8.6,5.8,2.9,2.8,'Punamulta','Savitiili',kuisti=1.,ovi='Vihreä ovi')
aitta(b,6.7,-10.7,.95,5.2,4.,2.5,2.,'Punamulta','Pelti harmaa',1,'Lauta valkoinen')
b.draw('Rantakujan talot',0,0,0)
b = city_parts()                                     # along the lane north of the belfry
for s,u,l,w,h,rise,m,katto,o in ((3.6,-2.3,9.,6.2,3.1,2.9,'Okra vaalea','Pelti musta',dict(kuisti=0.,lasikuisti=True)), (7.6,2.2,8.4,6.,3.1,2.8,'Punamulta','Pelti punainen',dict(kuisti=1.)),
                                 (11.5,-2.4,11.,7.,5.8,2.8,'Okra','Pelti musta',dict(kuisti=0.,kerros2=True,piiput=(-.25,.25))), (12.3,2.1,8.,6.,3.,2.8,'Lauta valkoinen','Savitiili',dict()),
                                 (16.4,-2.2,8.4,6.,3.1,2.9,'Punamulta','Pelti ruskea',dict()), (17.4,2.2,9.,6.4,3.1,2.9,'Lauta harmaa','Pelti punainen',dict(savu=1.1)),
                                 (21.4,-2.2,8.,6.,3.,2.8,'Punamulta vaalea','Pelti musta',dict()), (23.6,2.2,9.,6.,3.,2.8,'Okra','Pelti harmaa',dict()),
                                 (27.4,-2.2,8.4,6.,3.,2.8,'Lauta valkoinen','Pelti punainen',dict())):
    x, d, t = KUJA.beside(s,u)
    talo(b,x,d,t if abs((t+pi/2)%(2*pi)-pi/2) < 2.2 else t-pi,l,w,h,rise,m,katto,**o)
b.draw('Pohjoiskujan talot',0,0,0)
b = city_parts()                                     # Kirkkotie towards the west
for s,u,l,w,h,rise,m,katto,o in ((17.2,2.5,10.,6.6,3.2,3.,'Punamulta','Pelti musta',dict(kuisti=-1.2,tikkaat=True)), (18.6,-2.5,8.6,6.2,3.1,2.9,'Okra vaalea','Savitiili',dict()),
                                 (21.6,2.5,9.,6.4,3.2,3.,'Lauta valkoinen','Pelti punainen',dict(kuisti=1.,lasikuisti=True)), (23.2,-2.6,10.,6.6,3.2,3.,'Punamulta vaalea','Pelti harmaa',dict(savu=1.2)),
                                 (26.2,2.6,12.,7.4,6.,3.2,'Okra','Pelti musta',dict(kuisti=0.,kerros2=True,piiput=(-.25,.22))), (28.2,-2.5,8.,6.,3.,2.8,'Punamulta','Savitiili',dict()),
                                 (31.,2.5,9.,6.4,3.1,2.9,'Punamulta','Pelti ruskea',dict(kuisti=0.)), (33.4,-2.6,9.,6.2,3.1,2.9,'Lauta sininen','Pelti musta',dict()),
                                 (35.4,2.6,8.6,6.2,3.1,2.9,'Okra vaalea','Pelti punainen',dict(kuisti=1.)), (39.4,2.6,10.,6.4,3.1,2.9,'Punamulta vaalea','Pelti musta',dict()),
                                 (38.6,-2.6,9.,6.4,3.1,2.9,'Okra','Savitiili',dict())):
    x, d, t = KIRKKOTIE.beside(s,u)
    talo(b,x,d,t if u > 0 else t-pi,l,w,h,rise,m,katto,**o)
b.draw('Kirkkotien talot',0,0,0)
b = city_parts()                                     # the farm in the river bend, and the houses on the south bank
talo(b,-3.6,-29.,.2,11.,6.8,3.3,3.1,'Punamulta','Pelti harmaa',kuisti=1.4,lasikuisti=True,piiput=(-.2,.24),savu=1.2,tikkaat=True)
aitta(b,1.4,-33.,1.25,7.4,5.2,2.8,2.4,'Punamulta','Pelti ruskea',1,'Lauta valkoinen')
aitta(b,-8.4,-27.6,-.35,5.,4.,2.5,2.,ovet=1)
talo(b,15.4,-26.1,-.2,13.,7.8,6.,3.2,'Okra','Pelti musta',kuisti=0.,lasikuisti=True,kerros2=True,piiput=(-.24,.24))
aitta(b,21.8,-24.6,.5,13.,7.4,3.6,3.2,'Punamulta','Pelti harmaa',2,'Lauta valkoinen')
aitta(b,10.6,-33.4,.12,6.,4.6,2.5,2.1,ovet=1)
talo(b,17.6,-5.6,.35,9.4,6.4,3.1,3.,'Punamulta','Savitiili',kuisti=-1.,savu=1.1)
talo(b,22.6,-7.6,-.3,9.,6.4,3.1,2.9,'Lauta valkoinen','Pelti punainen',kuisti=1.)
talo(b,17.2,2.6,.2,8.4,6.,3.,2.8,'Okra vaalea','Pelti musta')
aitta(b,26.6,-1.6,-.2,9.,6.,3.,2.6,'Punamulta','Pelti ruskea',1,'Lauta valkoinen')
talo(b,30.8,-9.4,.15,9.,6.4,3.1,2.9,'Punamulta vaalea','Pelti musta',kuisti=0.)
b.draw('Etelärannan talot',0,0,0)
b = city_parts()                                     # hay barns on the meadows and the sauna on its jetty
for x,d,t in ((-23.4,-29.6,.3),(-28.6,-22.4,-.2),(-21.2,-46.,.9),(-30.6,-39.,.1),(25.6,-46.,-.2),(33.,-36.,.3)):
    aitta(b,x,d,t,6.4,5.,2.5,2.1,ovet=1)
q = aitta(b,-9.8,-31.6,1.2,6.,4.2,2.4,2.,'Punamulta','Pelti musta',0,'Lauta valkoinen')
piippu(q,1.2,.3,4.2,1.5,1.9)
f = q.side(-pi/2)
ikkuna(f,.1,-3.,1.3,.8,.9,ruudut=2,glas='Ruutu lamppu')
q.block(-1.6,-2.14,1.35,.9,.12,1.9,'Lauta valkoinen')
b.draw('Ladot ja rantasauna',0,0,0)

# --- Trees, fences and fields -----------------------------------------------------------------------

group('17  •  Koivut ja kuuset')
surface('Tuohi','efebe1',.7,texture=('7d766e',(3.,3.,9.),.01))
SAVYT = ('7a9a3f','9cb84f','bccf68','d3e08c', '7c9843','9eb455','bcc96f','d6da92', '2a4334','36543e','466948','5b7d52', 'b3a05c','c8b678','dcc995', '5f7a39','86994a')
lehdet = Batch([foliage('Lehti '+h,h) for h in SAVYT])
oksat, puut = city_parts(), Random(1923)
KOIVU, VAAHTERA, KUUSI, PAJU, PENSAS = (0,1,2,3), (4,5,6,7), (8,9,10,11), (5,6,13,7), (15,16,1,5)


def tupsu(p, r, h, savy, n, lehti=.85):
    """Leaves round the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+puut.uniform(-.4,.4), puut.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-lehti)
        mid, t = base.lerp(tip,.52)+up*.1*h*lehti, side*r*lehti*puut.uniform(.18,.3)
        lehdet.face([base,mid-t,tip,mid+t],puut.choice(savy[1:] if u > .1 else savy[:2]))
        for _ in range(3):
            q = p.lerp(tip,puut.uniform(.35,1.05))
            e = q+(out*.3+side*puut.choice((-.42,.42))+up*puut.uniform(-.3,.24))*r*lehti
            w = (e-q).cross(up).normalized()*r*lehti*puut.uniform(.09,.16)
            m = q.lerp(e,.6)+up*.05*r*lehti
            lehdet.face([q,m-w,e,m+w],puut.choice(savy[1:] if u > -.1 else savy[:2]))


def koivu(x, d, h, n=18, z=None):
    """A silver birch in its first leaves: a white stem, and hanging twigs with light between them."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,lehdet,oksat)
    a, k = puut.uniform(0,6.3), puut.uniform(.01,.045)*h
    def runko(t):
        return x+k*sin(3.*t)*cos(a), d+k*sin(3.*t)*sin(a), z+h*t
    for i in range(5):
        oksat.tube(runko(.19*i-.02),runko(.19*(i+1)),.022*h*(1-.17*i),'Tuohi',.022*h*(.83-.17*i),6)
    for j in range(n):
        t, b = (j+.5)/n, 2.4*j+puut.uniform(-.2,.2)
        w = h*.19*sin(pi*(.16+.76*t))**.8*(1.14-.42*t)*puut.uniform(.8,1.12)
        c = runko(.3+.6*t)
        c = c[0]+w*cos(b), c[1]+w*sin(b), z+h*(.36+.6*t)
        if j%2 == 0:
            oksat.tube(runko(.22+.62*t),c,.007*h,'Tuohi',.003*h,3)
        tupsu(xyz(*c),h*.1,h*.075,KOIVU,5)
        for _ in range(2):
            v = b+puut.uniform(-1.1,1.1)
            q = xyz(c[0]+.06*h*cos(v),c[1]+.06*h*sin(v),c[2]-.01*h)
            out, side = xyz(cos(v),sin(v),0), xyz(-sin(v),cos(v),0)
            for _ in range(puut.randint(2,4)):
                e = q-up*.038*h+out*puut.uniform(-.004,.01)*h
                for s in (-1,1):
                    tip = e+side*s*.022*h-up*.016*h+out*puut.uniform(-.008,.012)*h
                    mid = q.lerp(tip,.55)
                    lehdet.face([q,mid-out*.008*h,tip,mid+out*.008*h],puut.choice(KOIVU))
                q = e
    span.finish()


def lehtipuu(x, d, h, savy=VAAHTERA, vidd=1., n=34, k=6):
    """An old maple or lime of the churchyard, its buds just open."""
    z = maa(x,d)
    span = TreeSpan(x,d,z,lehdet,oksat)
    oksat.tube((x,d,z-.08),(x,d,z+.42*h),.026*h,'Bark',.016*h,7)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j+puut.uniform(-.2,.2)
        w = vidd*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(.34+.58*t)
        if j%2 == 0:
            oksat.tube((x,d,z+(.3+.14*t)*h),c,.01*h,'Bark',.003*h,4)
        r = h*puut.uniform(.1,.13)*(34/n)**.4
        tupsu(xyz(*c),r*vidd,r,savy,k)
    span.finish()


def kuusi(x, d, h, z=None):
    """A spruce: whorls of drooping boughs round a straight stem."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,lehdet,oksat)
    oksat.tube((x,d,z-.08),(x,d,z+.9*h),.02*h,'Bark',.003*h,5)
    n, r0 = max(9,round(5.5+2.3*h)), h*puut.uniform(.17,.21)
    for i in range(n):
        t = i/n
        r, y, m = r0*(1-t)**.86+.012*h, z+h*(.07+.88*t), 10 if t < .4 else 8 if t < .7 else 6
        for j in range(m):
            a = 2*pi*(j+.5*(i%2))/m+puut.uniform(-.2,.2)
            out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            c, k = xyz(x,d,y+.06*h*(1-.5*t)), r*puut.uniform(.8,1.14)
            mid = c+out*.6*k-up*.34*k
            tip = c+out*k-up*puut.uniform(.5,.66)*k
            w = side*k*puut.uniform(.3,.42)
            lehdet.face([c,mid-w,tip,mid+w],puut.choice(KUUSI[1:]))
            q = mid-up*.2*k
            lehdet.face([c-up*.07*h,q-w*.8,tip-up*.16*k-out*.1*k,q+w*.8],KUUSI[0])
    top = xyz(x,d,z+h)
    for a in (0.,2.1,4.2):
        s = xyz(cos(a),sin(a),0)*.022*h
        lehdet.face([top-up*.14*h-s,top-up*.14*h+s,top],KUUSI[2])
    span.finish()


def pensas(x, d, r, savy=PENSAS, n=9):
    z = maa(x,d)
    span = TreeSpan(x,d,z,lehdet)
    tupsu(xyz(x,d,z+.42*r),r,.8*r,savy,n,1.)
    span.finish()


def paju(x, d, h):
    """A willow or alder by the water: a sheaf of stems with catkins."""
    z = maa(x,d)
    span = TreeSpan(x,d,z,lehdet,oksat)
    for i in range(6):
        a, k = i*1.05+puut.uniform(-.3,.3), puut.uniform(.16,.34)*h
        c = x+k*cos(a), d+k*sin(a), z+h*puut.uniform(.66,1.)
        m = x+.4*k*cos(a), d+.4*k*sin(a), z+.5*h
        oksat.tube((x,d,z-.05),m,.016*h,'Bark',.011*h,4)
        oksat.tube(m,c,.011*h,'Bark',.004*h,4)
        tupsu(xyz(*c),.2*h,.2*h,PAJU,4)
        tupsu(xyz(*(lerp(p,q,.55) for p,q in zip(m,c))),.16*h,.15*h,PAJU,3)
    span.finish()


def kaislat(x, d, n=16, h=.7):
    """Last year's reeds, bleached by the winter."""
    for _ in range(n):
        a, r = puut.uniform(0,6.3), .4*sqrt(puut.random())
        X, D = x+1.5*r*cos(a), d+r*sin(a)
        p, k = xyz(X,D,max(maa(X,D),vesi(D)-.05)), h*puut.uniform(.6,1.2)
        s = xyz(.018,0,0)
        tip = p+up*k+xyz(puut.uniform(-.14,.14),0,0)*k
        lehdet.face([p-s,p+s,tip+s*.5,tip-s*.5],puut.choice((13,14,14)))
        lehdet.face([tip-s*1.5-up*.14*k,tip+s*1.7-up*.12*k,tip+up*.08*k],12)


def lehto():
    """Hand the finished trees over to Blender."""
    global oksat
    oksat.draw('Crown clusters • branches',0,0,0)
    oksat = city_parts()
    lehdet.flush('Crown clusters')['breeze'] = .34


def vapaa(x, d, r=.5):
    """Whether a tree fits: dry land, no house, no road."""
    o = JOKI.near(x,d)[0]
    return abs(o) > puoli(d)+.35 and plots.fits(x,d,2*r,2*r) and all(abs(way.near(x,d)[0]) > .75+.2*r for way in (KIRKKOTIE,KUJA,ETELATIE,PIHATIE))


# The churchyard, the slope below it and the banks beside the bridge.
for e,n,h in ((-29.4,18.6,3.7),(-25.,19.,4.4),(-13.,19.,5.2),(-5.,18.4,5.4),(4.,17.6,5.2),(11.,16.4,4.8)):
    lehtipuu(*kartta(e,n),h,puut.choice((VAAHTERA,VAAHTERA,(0,5,2,6))))
for x,d,h in ((-10.9,-3.,4.4),(-9.9,-8.4,3.6),(8.8,-7.2,2.8),(.6,-12.7,2.9),(-.6,-10.9,2.6),(5.1,-12.2,3.),(-2.6,-17.2,3.2),(-6.5,-17.7,3.2),(-10.7,-15.2,3.4),
              (-6.7,-14.2,2.8),(-13.6,-19.6,3.6),(-15.4,-15.6,3.9),(-14.8,-13.6,3.6),(1.9,-22.7,3.3),(-1.9,-25.2,3.4)):
    koivu(x,d,h)
lehto()
# The birch alley on the south bank, the farm in the bend, and the fields.
for s in steps(5.6,46.,3.1):
    for u in (-1.55,1.55):
        x, d, _ = ETELATIE.at(s,u+puut.uniform(-.12,.12))
        if vapaa(x,d,.2) and (u < 0 or puut.random() < .34):
            koivu(x,d,puut.uniform(3.3,4.1),16)
for x,d,h in ((-6.9,-26.4,3.8),(-6.4,-30.6,3.6),(-.6,-28.6,3.7),(-1.2,-35.4,3.4),(-11.4,-28.9,3.3),(-5.,-34.,3.),(3.6,-28.2,3.2)):
    koivu(x,d,h)
lehto()
for s,o,h in ((56.6,-1.,1.9),(66.,1.,2.2),(70.5,1.2,2.4),(74.,-.8,1.9),(79.,1.,2.3),(84.,1.3,2.4),(87.,-.9,1.9),(92.,1.1,2.3),(97.,.9,2.),
              (103.,1.2,2.5),(108.,-1.,2.)):
    x, d, _ = JOKI.at(s,copysign(puoli(JOKI.at(s)[1])+abs(o),o))
    if d < 13. and vapaa(x,d,.3):
        paju(x,d,h)
for _ in range(130):
    s = puut.choice((63.,69.,77.,82.,90.,95.,101.,107.,112.))+puut.gauss(0,1.3)
    side = 1 if int(s*7.3)%3 else -1
    x, d, _ = JOKI.at(s,side*(puoli(JOKI.at(s)[1])+puut.uniform(-.25,.3)))
    if abs(s-SILTA) > 3.6 and d < 15.:
        kaislat(x,d)
lehto()
# Birches and spruces round the houses and along the edges of the fields.
for x0,x1,d0,d1,n,osuus,lo,hi in ((-42.,-15.4,-16.,2.,30,.3,3.2,4.6),(-40.,-15.6,2.,18.,52,.62,3.4,5.),(13.6,40.,-14.,6.,34,.3,3.2,4.6),(14.,42.,5.,18.,46,.66,3.4,5.),
                                  (-9.,4.,7.,18.,20,.35,2.2,3.),(-34.,-16.,-28.,-15.,14,.35,3.,4.2),(16.,40.,-24.,-13.,16,.35,3.2,4.4)):
    for _ in range(n):
        x, d = puut.uniform(x0,x1), puut.uniform(d0,d1)
        if vapaa(x,d,.7) and ulkona(x,d) > .6:
            peitossa = any(abs(x-a) < 2.1 and 0 < c-d < 6. for a,c,*_ in talot)            # a spruce here would hide a house
            plots.reserve(x,d,1.,1.,0.,fixed=True)
            kuusi(x,d,puut.uniform(lo,hi)*1.12) if puut.random() < osuus and not peitossa else koivu(x,d,puut.uniform(lo,hi)*(.8 if peitossa else 1.),15)
    lehto()
for x,d,h in ((-19.4,-39.,4.6),(-21.4,-41.4,5.4),(-23.6,-38.4,5.),(-25.6,-42.4,5.6),(-18.4,-50.,4.2),(-20.8,-54.,5.2),(-24.,-52.,5.6),(-27.6,-47.,5.2),(-16.6,-55.,3.6),(-22.4,-60.,5.),(-27.,-57.,5.4),
              (20.4,-51.,4.6),(23.,-48.,5.4),(24.8,-52.6,5.8),(21.6,-56.,5.),(27.6,-49.6,5.4),(18.6,-56.6,4.2),(28.,-42.,5.),(30.4,-45.,5.4)):
    kuusi(x,d,h)
for x,d,h in ((-17.,-44.,3.9),(-19.4,-47.4,4.2),(-15.6,-50.6,3.6),(-14.6,-42.6,3.4),(-8.6,-50.4,3.3),(-20.4,-34.4,4.),(-24.6,-34.,3.8),(18.4,-49.,3.8),(25.6,-39.4,4.),(12.4,-57.4,4.),(13.6,-54.4,3.6)):
    koivu(x,d,h)
lehto()
for x,d,t,l,w in talot:                              # apple trees and berry bushes in the gardens
    for _ in range(5):
        a, r = puut.uniform(0,6.3), puut.uniform(1.6,3.)
        X, D = x+r*cos(a), d+.8*r*sin(a)
        if vapaa(X,D,.25) and ulkona(X,D) > .4:
            lehtipuu(X,D,puut.uniform(1.1,1.6),(5,2,6,3),1.2,12,4) if puut.random() < .4 else pensas(X,D,puut.uniform(.26,.44),n=6)
lehto()

group('16  •  Aidat ja pellot')
matta([(10.6,-37.6),(24.6,-39.4),(25.,-35.6),(13.4,-34.4)],'Kynnös')
matta([(11.,-43.),(23.6,-46.4),(24.4,-41.),(10.8,-38.8)],'Oras')
matta([(11.4,-51.6),(17.4,-53.2),(18.8,-47.),(11.2,-44.6)],'Sänki')
matta([(-2.2,-37.8),(3.2,-39.6),(5.2,-37.4),(-.4,-35.6)],'Kynnös')
matta([(.4,-41.),(4.4,-43.2),(5.9,-40.),(3.4,-40.2)],'Oras')
matta([(-34.,-31.),(-19.2,-27.6),(-18.4,-23.6),(-34.,-24.6)],'Oras')
matta([(-36.,-40.),(-25.,-37.2),(-24.4,-33.),(-37.,-33.6)],'Sänki')
matta([(-32.,-21.),(-18.,-18.6),(-17.6,-15.4),(-33.,-13.6)],'Sänki')
matta([(20.,-19.6),(33.,-18.2),(34.,-13.4),(20.6,-13.6)],'Sänki')
matta([(20.4,-.4),(24.4,-3.4),(35.,-4.),(33.,5.),(21.,6.)],'Oras')
for x,d,w,l,t in ((-5.9,-12.1,1.3,.8,0.),(-1.2,-31.4,1.6,1.,.2),(18.6,-29.6,2.2,1.2,-.2),(20.2,-9.6,1.5,.9,-.3)):       # kitchen gardens
    c, s = cos(t), sin(t)
    matta([(x+u*w*c-v*l*s,d+u*w*s+v*l*c) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],'Kynnös',kulmat=(.08,))


def riukuaita(b, points, h=.4):
    """The Finnish pole fence: pairs of stakes with slanting rails between them."""
    way = Vayla(points,0)
    for s in steps(.1,way.length-.1,.62):
        x, d, t = way.at(s)
        z = maa(x,d)
        for v in (-.05,.05):
            X, D, _ = way.at(s,v)
            b.tube((X,D,z-.05),(X,D,z+h*puut.uniform(1.1,1.35)),.02,'Harmaa hirsi',n=4)
        for i in range(3):
            p, q = way.at(max(0.,s-.55)), way.at(min(way.length,s+.5))
            b.tube((p[0],p[1],maa(p[0],p[1])+.02+.13*i),(q[0],q[1],maa(q[0],q[1])+.17+.13*i),.014,'Harmaa hirsi',n=4)


def saleaita(b, points, m='Valkoinen', h=.3):
    """A picket fence."""
    way = Vayla(points,0)
    for s in steps(0.,way.length,.105):
        x, d, t = way.at(s)
        Osa(b,x,d,maa(x,d),t).block(0,0,h/2,.055,.02,h,m)
    for a,c in zip(steps(0.,way.length,.6),steps(0.,way.length,.6)[1:]):
        p, q = way.at(a), way.at(c)
        for e in (.09,.23):
            b.tube((p[0],p[1],maa(p[0],p[1])+e),(q[0],q[1],maa(q[0],q[1])+e),.019,m,n=4)


b = city_parts()
for points in ([(10.2,-36.6),(10.1,-44.),(10.8,-54.)],[(10.4,-34.3),(17.,-34.),(25.,-34.6)],[(13.8,1.4),(14.4,-3.2),(14.5,-6.6)],[(20.,-12.4),(27.,-12.6),(36.,-12.2)],
               [(-17.2,-22.6),(-18.,-29.),(-19.4,-33.)],[(-19.,-18.4),(-27.,-20.4),(-36.,-21.6)],[(3.4,-34.6),(5.4,-38.),(6.,-43.)],[(13.,8.),(18.,7.),(26.,8.),(36.,7.6)]):
    riukuaita(b,points)
b.draw('Riukuaidat',0,0,0)
b = city_parts()
for points in ([(-2.4,-14.4),(-2.25,-16.5)],[(-6.6,-13.9),(-6.7,-17.4)],[(-2.9,-14.2),(-6.2,-13.8)],[(-7.,-13.9),(-10.2,-13.1)],[(1.3,-11.7),(1.5,-13.2),(3.4,-12.7)],[(5.,-28.4),(1.2,-26.8),(-6.4,-26.6)],
               [(12.8,-29.4),(12.3,-24.),(18.6,-22.6)],[(14.,-29.8),(18.6,-29.2)],[(15.4,-8.),(15.4,-3.6),(19.6,-3.)]):
    saleaita(b,points)
b.draw('Pihojen säleaidat',0,0,0)

# --- The land beyond ------------------------------------------------------------------------------------

group('30  •  Lentoasema')
ILMA = dict(haze=seutu.haze,sky=seutu.sky)


def kentta(x, d):
    """The airfield."""
    u = x*lens.scale(d)
    return -17. < u < 2.6 and 48. < d < 68.


def piste(b, x, d, z, r, m):
    """A light that faces the camera."""
    b.face([(x-r,d,z-r),(x+r,d,z-r),(x+r,d,z+r),(x-r,d,z+r)],m)


def lentokone(tail='2c4f9a', valot=False, kallistus=0.):
    """An airliner of unit length on its wheels, its nose towards -v."""
    raw, b = city_parts(), city_parts()
    for a,c,r,t in ((-.5,-.46,.012,.036),(-.46,-.38,.036,.054),(-.38,.2,.054,.054),(.2,.4,.054,.034),(.4,.5,.034,.01)):
        raw.tube((0,a,.1+.04*max(0.,a-.2)),(0,c,.1+.04*max(0.,c-.2)),r,'f7f6f2',t,10)
    raw.face([(-.036,-.452,.118),(.036,-.452,.118),(.03,-.425,.142),(-.03,-.425,.142)],'smoke')
    for s in (-1,1):
        for q,m in ((((0,-.1,.085),(.5,.14,.125),(.5,.18,.125),(0,.09,.085)),'e3e5e8'),(((0,.36,.13),(.17,.45,.14),(.17,.48,.14),(0,.46,.13)),'e3e5e8')):
            q = [(s*u,v,w) for u,v,w in q]
            raw.add(q+[(u,v,w-.012) for u,v,w in q],[(0,1,2,3)[::s],(7,6,5,4)[::s],(4,5,1,0)[::s],(5,6,2,1)[::s],(6,7,3,2)[::s]],m)
        raw.tube((s*.17,-.07,.06),(s*.17,.04,.065),.027,'d3d7dc',.02,8)
        raw.tube((s*.06,.05,0.),(s*.06,.05,.07),.012,'iron',n=5)
        raw.face([(s*.0555,a,.112) for a in (-.36,.24)]+[(s*.0545,a,.124) for a in (.24,-.36)],'smoke')
    raw.tube((0,-.38,0.),(0,-.38,.07),.01,'iron',n=5)
    raw.add([(e,v,w) for e in (-.006,.006) for v,w in ((.33,.14),(.47,.14),(.52,.32),(.455,.32))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],tail)
    c, s = cos(kallistus), sin(kallistus)
    for m,k in raw.slots.items():
        b.add([(u,v*c-w*s,v*s+w*c) for u,v,w in raw.vs],[f for f,i in zip(raw.fs,raw.ids) if i == k],m)
    if valot:
        for u,v,w,r,m in ((0,-.4,.05,.026,'Laskuvalo'),(-.1,-.12,.07,.026,'Laskuvalo'),(.1,-.12,.07,.026,'Laskuvalo'),(-.5,.12,.13,.014,'e05a44'),(.5,.12,.13,.014,'63c98a')):
            ball_ = [(r*cos(a)*cos(e),r*sin(a)*cos(e),r*sin(e)) for e in (-.7,.7) for a in (0,1.26,2.51,3.77,5.03)]
            q = u, v*c-w*s-.02, v*s+w*c
            b.add([tuple(q[i]+p[i] for i in range(3)) for p in ball_],[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]+[(4,3,2,1,0),(5,6,7,8,9)],m)
    return b


surface('Laskuvalo','fffaf0',.4,glow=7.)
ruoho, betoni, asfaltti = (bd._matter(t,**ILMA,shade=.84,grain=.8,pools=p) for t,p in (('a9ad68',.1),('cfcabf',1.),('8d8b90',.25)))
b = city_parts()
ds = steps(44.,73.,1.)
for a,c in zip(ds,ds[1:]):
    for i in range(30):
        u, v = -20.2+i*.86, -20.2+(i+1)*.86
        m = betoni if 50 <= a < 59 and -6.4 < u < 2.2 else asfaltti if a in (53.,54.,60.) else ruoho
        b.face([(u/lens.scale(a),a,seutu.base(a)-.04),(v/lens.scale(a),a,seutu.base(a)-.04),(v/lens.scale(c),c,seutu.base(c)-.04),(u/lens.scale(c),c,seutu.base(c)-.04)],m)
valkea, sininen = bd._spark('fff0d4',6.,**ILMA), bd._spark('6fa2ff',6.,**ILMA)
for i in range(30):                                  # runway lights
    x = (-17.+.36*i)/lens.scale(54.)
    for d,m in ((53.,valkea),(55.,valkea),(60.5,sininen)):
        piste(b,x+(d-53.)*.1,d,seutu.base(d)+.06,.035,m)
b.draw('Kiitorata',0,0,0)
p = city_parts()                                     # the terminal: glass walls under a waving roof of spruce
P, SYVYYS = 7.6, 2.4


def aalto(u, v):
    return .92+.17*sin(1.25*u+.6)+.07*sin(2.9*u)+.2*(-v/SYVYYS)*(1.+.5*sin(1.25*u+2.1))


p.block(0,.2,.33,P-.5,SYVYYS-.9,.9,'d8d4cb')
n = 40
for i in range(n):
    a, c = (i/n-.5)*(P-.4), ((i+1)/n-.5)*(P-.4)
    y = -SYVYYS/2+.34
    p.face([(a,y,0.),(c,y,0.),(c,y,aalto(c,y)-.03),(a,y,aalto(a,y)-.03)],('Ruutu valo','honey','Ruutu valo','cool')[i*7%4])
    p.block(a,y-.03,.4,.03,.04,.84,'f2efe8')
vs = [(u,v,aalto(u,v)+h) for h in (0.,.085) for v in (-SYVYYS/2-.12,-SYVYYS/4,0.,SYVYYS/4,SYVYYS/2) for u in steps(-P/2,P/2,P/48)]
m = 49
p.add(vs,[(j*m+i,j*m+i+1,j*m+m+i+1,j*m+m+i) for j in range(5,9) for i in range(48)],'c08a52')
p.add(vs,[(i,i+1,5*m+i+1,5*m+i) for i in range(48)],'e2b780')
p.add(vs,[(j*m+k,(j+1)*m+k,(j+6)*m+k,(j+5)*m+k)[::1 if k else -1] for j in range(4) for k in (0,48)],'e2b780')
x, d = seutu.spot(-1.75,.4574)
seutu.put(p,x,d,.1,name='Lentoasema',haze=.16)
for i,(u,t) in enumerate(((-4.5,'2c4f9a'),(-3.2,'e8ebef'),(-1.9,'2c4f9a'),(-.6,'c8402f'),(.5,'2c4f9a'))):          # aircraft at the gates
    x, d = seutu.spot(u,.4632)
    bd.put(lentokone(t),f'Kone portilla {i}',x,d,seutu.ground(x,d),pi+.1+.05*(i-2),haze=.15,scale=1.85)
for i,(u,top,t,turn) in enumerate(((-9.3,.4606,'2c4f9a',-1.25),(-13.6,.462,'e2a33c',1.3))):
    x, d = seutu.spot(u,top)
    bd.put(lentokone(t),f'Kone rullaustiellä {i}',x,d,seutu.ground(x,d),turn,haze=.16,scale=2.2)
p = city_parts()                                     # the control tower
lathe(p,0,0,[(0.,.3),(.4,.19),(2.1,.15),(2.3,.33),(2.38,.35)],'f0ece3',12)
lathe(p,0,0,[(2.38,.3),(2.68,.37)],'Ruutu valo',12)
lathe(p,0,0,[(2.68,.43),(2.74,.43),(2.8,.2),(2.82,.04)],'f3f0ea',12)
p.block(.42,.25,.35,.9,.7,1.1,'d8d4cb')
p.vertical(0,0,2.8,3.4,.022,'iron',n=5)
for z in (2.9,3.4):
    p.block(0,-.03,z,.07,.07,.07,bd._spark('ff4a30',9.))
x, d = seutu.spot(-4.25,.4552)
seutu.put(p,x,d,0.,name='Lennonjohtotorni',haze=.17)
for u,top,w,l,h,tone in ((-10.8,.455,2.8,1.8,.8,'dcdad4'),(-13.2,.4556,2.4,1.6,.7,'c9ced3'),(-15.4,.456,2.2,1.6,.75,'dcdad4')):             # hangars
    x, d = seutu.spot(u,top)
    p = bd.hall(w,l,h,wall=tone,roof='8f9aa3',glass='Ruutu valo')
    seutu.put(p,x,d,.1,name='Lentokonehalli',haze=.19)
x, z = lens.at(5.6,.3735,96.)                        # on final approach from the north-east
bd.put(lentokone('2c4f9a',True,-radians(19.)),'Laskeutuva lentokone',x,96.,z,-.62,haze=.12,scale=3.3,paint=True)

group('31  •  Tikkurila ja Heureka')
RATA = Vayla([(46.,24.),(33.,33.),(24.,40.),(17.4,46.),(11.8,52.),(8.4,59.),(6.4,68.),(5.2,80.),(4.4,98.)])
nurmi([RATA.at(s,o*seutu.size(RATA.at(s)[1]))[:2] for s in steps(0.,RATA.length,1.2) for o in (8.,4.,1.6,0.,-1.6,-4.,-8.)],7)
b = city_parts()                                     # the main line on its embankment
penger, kiskot = bd._matter('a59c86',**ILMA), bd._matter('6f6a68',**ILMA)
sp = steps(0.,RATA.length,.9)
kuilu = [s for s in sp if abs(JOKI.near(*RATA.at(s)[:2])[0]) < puoli(RATA.at(s)[1])+.7]
for a,c in zip(sp,sp[1:]):
    k = [seutu.size(RATA.at(s)[1]) for s in (a,c)]
    if a in kuilu and c in kuilu:
        continue
    def reuna(s, o, h, k):
        x, d, _ = RATA.at(s,o*k)
        return x, d, seutu.base(d)+h*k
    for (o,h),(e,g) in (((1.3,-.1),(.62,.34)),((.62,.34),(-.62,.34)),((-.62,.34),(-1.3,-.1))):
        b.face([reuna(a,o,h,k[0]),reuna(c,o,h,k[1]),reuna(c,e,g,k[1]),reuna(a,e,g,k[0])],kiskot if o > 0 > e else penger)
(x,d,_), (a,c,_) = RATA.at(kuilu[0]), RATA.at(kuilu[-1])
q, L, z = Osa(b,(x+a)/2,(d+c)/2,seutu.base((d+c)/2),atan2(c-d,a-x)), hypot(a-x,c-d)+.4, .34*seutu.size((d+c)/2)
q.block(0,0,z-.1,L,1.,.2,kiskot)                     # a girder bridge over the river
for s in (-1,1):
    q.block(0,s*.5,z+.02,L,.06,.22,'8fa39b')
    q.block(s*L*.2,0,-.5,.3,.9,1.3,'c4bfb5')
b.draw('Pääradan penger ja silta',0,0,0)
p, juna = city_parts(), RATA.near(14.2,49.4)[1]       # a commuter train in white and green
for i in range(4):
    s = juna+i*2.02
    x, d, h = RATA.at(s)
    k = seutu.size(d)
    q = Osa(p,x,d,seutu.base(d)+.36*k,h,k)
    for z,l,w,m in ((.08,.12,.5,'7d8286'),(.21,.16,.56,'4f9b3f'),(.37,.18,.54,'cool'),(.5,.1,.56,'f5f4ef'),(.58,.06,.44,'a6abae')):
        q.block(0,0,z,2.72,w,l,m)
    for j in range(9):
        q.block(-1.2+.3*j,-.268,.37,.2,.02,.12,('Ruutu valo','Ruutu lamppu','Ruutu valo')[j%3])
    for j in (-1.36,-.62,.62,1.36):
        q.block(j*.98,-.272,.33,.1,.03,.38,'f5f4ef')
bd.put(p,'Lähijuna',0.,0.,0.,haze=.16)
for u,d,h,w,l,style,crown,tone in ((4.6,75.,1.35,.9,.7,'slab','flat','e9e2d2'),(5.5,69.,1.75,.8,.8,'stone','flat','c98f6e'),(6.5,72.,2.35,.85,.8,'slab','flat','efece4'),(7.5,66.,1.5,1.3,.7,'ribbon','flat','d9d6cf'),
                                   (8.4,70.,2.1,.8,.8,'stone','slope','b5694f'),(9.4,67.,2.65,.8,.8,'slab','steps','f1ede2'),(10.5,72.,1.9,.9,.8,'glass','flat','7f939f'),(11.6,66.,1.55,1.2,.7,'slab','flat','d6b48c'),
                                   (12.9,70.,2.2,.8,.8,'stone','flat','e6d9c0'),(14.3,68.,1.4,1.1,.7,'slab','flat','efece4')):
    x = u/lens.scale(d)
    seutu.put(bd.skyscraper(h,w,l,style=style,crown=crown,tone=tone,pitch=.17,storey=.17,lit=.4,podium=False),x,d,.35,name='Tikkurilan talo',clear=.12)
p = city_parts()                                     # the water tower of Hiekkaharju
lathe(p,0,0,[(0.,.2),(1.35,.16),(1.75,.62),(2.02,.66),(2.16,.4),(2.2,.05)],'ece8df',16)
seutu.put(p,*seutu.spot(3.55,.4448),name='Hiekkaharjun vesitorni')
p = city_parts()                                     # Heureka: the drum, the globe of the planetarium and a glass wall in the colours of the spectrum
lathe(p,.35,.35,[(0.,1.3),(.95,1.3),(1.,1.36),(1.08,1.36),(1.3,.7),(1.34,.05)],'d9c19a',28)
for i in range(30):
    a = 2*pi*i/30
    p.block(.35+1.33*cos(a),.35+1.33*sin(a),.5,.06,.06,.98,'b07c4c')
lathe(p,-1.15,-.5,[(0.,.74),(.34,.74),(.34,.5)],'Ruutu valo',20)
lathe(p,-1.15,-.5,[(.36+.72*(1-cos(pi*i/9)),max(.02,.72*sin(pi*i/9))) for i in range(1,10)],'f2f4f5',22)
for i,t in enumerate(('c23b33','d9682f','e6a534','d9cf4a','7fb04a','3f9a6c','3d8fb0','3f62ae','6a4a9c')):
    p.block(-.3+.24*i,-1.2-.05*i,.3,.21,.06,.6,t)
    p.block(-.3+.24*i,-1.06-.05*i,.3,.24,.22,.62,'Ruutu valo')
for i in range(5):
    p.tube((.0+.42*i,-1.25-.09*i,0.),(.3+.42*i,-1.02-.09*i,1.05),.025,'f0ede6',n=5)
HEUREKA = 9.75,39.6
seutu.put(p,*HEUREKA,.12,name='Heureka',haze=.14)
b = city_parts()                                     # white water below the science centre
for i in range(120):
    s, r = JOKI.near(12.9,36.)[1]+puut.gauss(0,1.6), puut.uniform(.05,.16)
    x, d, h = JOKI.at(s,puut.uniform(-.85,.85)*puoli(36.))
    q = Osa(b,x,d,vesi(d)+.02+.02*puut.random(),h)
    q.face([(-2.6*r,-.1*r,0),(-.6*r,-.5*r,0),(2.6*r,.1*r,0),(.4*r,.5*r,.02)],'f1f6f6')
for i in range(16):
    x, d, h = JOKI.at(JOKI.near(12.9,36.)[1]+puut.gauss(0,1.5),puut.uniform(-.9,.9)*puoli(36.))
    lohkare(b,x,d,vesi(d)-.1,puut.uniform(.2,.42),puut.uniform(.2,.36),puut.uniform(.16,.3),puut.uniform(0,3),'Graniitti',.3)
b.draw('Tikkurilankoski',0,0,0)

group('32  •  Seutu')
p = city_parts()                                     # the Jumbo shopping centre beside the ring road
for x,y,w,l,h,m in ((0,0,6.4,3.2,.95,'e8e4dc'),(-1.7,-1.8,2.6,.9,1.15,'c5452f'),(1.8,-1.75,2.2,.6,.8,'cool'),(3.9,.4,1.6,2.4,.8,'d6cdbd')):
    p.block(x,y,h/2-.2,w,l,h+.4,m)
for i in range(12):
    p.block(-2.9+.52*i,-1.66,.3,.36,.1,.42,('Ruutu valo','cool')[i%2])
x, d = seutu.spot(-15.2,.4716)
seutu.put(p,x,d,.16,name='Jumbo')
x, d = seutu.spot(-11.9,.468)
seutu.put(bd.skyscraper(2.3,2.2,.8,style='ribbon',tone='c7ccd2',pitch=.2,storey=.2,lit=.42,podium=False),x,d,.16,name='Hotelli')
for points in ([(-52.,20.),(-34.,25.),(-17.,29.),(-2.,31.),(10.6,32.4)],[(15.8,33.),(27.,34.6),(50.,40.)]):       # Kehä III, broken by the river
    seutu.avenue(points,1.9,trees=False)
b = city_parts()
q = Osa(b,13.2,32.7,seutu.base(32.7)+.05,.11)
q.block(0,0,-.06,5.8,1.8,.16,bd._matter('8b888a',**ILMA))
for s in (-1,1):
    q.block(0,s*.88,.06,5.8,.06,.13,'c9c5bc')
    q.block(s*1.1,0,-.5,.26,1.4,.8,'b9b3a9')
b.draw('Kehä III:n silta',0,0,0)
for i,(x,t,l,m) in enumerate(((-33.,1,2.4,'c5452f'),(-27.,-1,1.,'e9e6df'),(-23.,1,1.,'34506b'),(-18.6,-1,2.4,'e9e6df'),(-13.4,1,1.,'a63a32'),(-9.7,-1,2.4,'3f7a58'),(12.6,1,1.,'e9e6df'),(18.,-1,2.4,'d08b2f'),
                              (23.6,1,1.,'2d3136'),(28.,-1,1.,'c9b48a'))):
    line = Vayla([(-52.,20.),(-34.,25.),(-17.,29.),(-2.,31.),(10.6,32.4),(15.8,33.),(27.,34.6),(50.,40.)])
    X, D, h = line.at(line.near(x,30.)[1],t*.42)
    p = city_parts()
    k = seutu.size(D)
    q = Osa(p,0,0,0,0 if t > 0 else pi,k)
    q.block(-.2*l*.5,0,.38 if l > 2 else .3,l*.84,.5,.6 if l > 2 else .28,m)
    q.block(l*.42 if l > 2 else 0,0,.32 if l > 2 else .48,.36 if l > 2 else .5,.48,.46 if l > 2 else .2,'cool')
    bd.put(p,f'Liikenne {i}',X,D,(seutu.base(D)+.09),h,haze=.12)

kvar = Random(1972)


def lajit(x, d):
    """What stands where: farms close by, halls on the ring road, blocks of flats in Tikkurila, woods everywhere else."""
    u = x*lens.scale(d)
    table = dict(field=1.) if -7. < u < 3. and d > 29.5 or u > 2. and -7.5*seutu.size(d) < RATA.near(x,d)[0] < 0 and d > 41 else dict(field=.4,copse=.38,villas=.22) if d < 33 else dict(industry=.42,copse=.34,estate=.12,field=.12) if u < -8 and d < 56 else \
        dict(estate=.4,quarter=.2,copse=.3,villas=.1) if u > 3.2 and 46 < d < 88 else dict(copse=.66,villas=.2,field=.08,estate=.06)
    return kvar.choices(tuple(table),tuple(table.values()))[0]


seutu.fill(kinds=lajit,walls=('efe6d2','e2d3b4','dcd8cf','c9a98a','f2eee4','c98f6e'),roofs=('5b5d63','84493b','8a8d90','6d5548'),trees=('8fa550','a9ba60','758f49','c0c573'),lawn='8f9f58',
           crops=('8a9654','cbb27a','93ab56','a3896a','e6ebee'),paving='9c9589',slabs=(3,4,4,5,6),rise=.42,lit=.34,lamps=4,leafy=1.35,apron=0.,
           where=lambda x,d: abs(JOKI.near(x,d)[0]) > puoli(d)+2.4*seutu.size(d) and not kentta(x,d) and abs(RATA.near(x,d)[0]) > 1.6)

group('33  •  Metsät ja järvet')
metsuri = Random(12)


def metsa(name, points, d, foot, haze, n, seed, koko, lumi=0):
    """A low wave of forest: spruces along the crest and down the slope, and clearings that still hold snow."""
    harju = bd.hills(name,points,d=d,foot=foot,haze=haze,seed=seed,woods=('3c5b58','577a70'),canopy=.06,detail=.7)
    b, k = city_parts(), lens.scale(d)
    kuuset = [bd._matter(t,haze,.08,shade=.7) for t in ('38543f','4a6b56','304a3b','3f6150')]
    for t,osa in ((0.,1.),(.5,1.7)):
        for i in range(round(n*osa)):
            u = -30.8+61.6*(i+metsuri.random())/(n*osa)
            x, q, z = harju.slope(u,t*metsuri.random()) if t else harju.crest(u)
            h, w = koko*metsuri.uniform(.6,1.5)/k, koko*metsuri.uniform(.24,.38)/k
            b.face([(x-w,q-.04,z-.3*h),(x+w,q-.04,z-.3*h),(x,q-.04,z+h)],metsuri.choice(kuuset))
    valkea = bd._matter('eef3f8',.8*haze,.08)
    for i in range(lumi):
        x, q, z = harju.slope(metsuri.uniform(-29.,29.),metsuri.uniform(.12,.5))
        w, h = metsuri.uniform(.3,1.)/k, metsuri.uniform(.025,.05)/k
        b.face([(x-w,q-.1,z),(x-.2*w,q-.1,z-h),(x+w,q-.1,z-.2*h),(x+.4*w,q-.1,z+h),(x-.5*w,q-.1,z+.8*h)],valkea)
    b.draw('Valley • '+name+' • latvat',0,0,0).visible_shadow = False


metsa('Metsät I',[(-31,.4),(-24,.66),(-17,.34),(-10,.54),(-4,.36),(-.4,.62),(.8,.1),(4.6,.12),(6.4,.62),(9,.4),(11.2,.62),(12.6,.12),(17.6,.1),(19.2,.62),(24,.46),(31,.36)],114.,.445,.26,1000,3,.16,9)
for name,left,right in (('Tuusulanjärvi',-.4,6.2),('Kuusijärvi',11.4,19.)):
    bd.water(name,near=122.,far=134.,level=lens.at(0.,.441,122.)[1],top=.4326,left=left,right=right,haze=(.16,.3),glitter=0.)
metsa('Metsät II',[(-31,.4),(-25,.78),(-19,.46),(-12,.9),(-5,.5),(1,.34),(7,.7),(14,.34),(20,.72),(26,.98),(31,.6)],144.,.4364,.42,1100,5,.125,9)
metsa('Metsät III',[(-31,.96),(-23,.54),(-15,.86),(-7,1.16),(0,.66),(6,.9),(12,1.2),(19,.7),(26,1.),(31,.66)],170.,.4295,.57,1200,7,.1,8)
metsa('Metsät IV',[(-31,.76),(-22,1.16),(-13,.8),(-4,1.04),(4,1.26),(11,.86),(18,1.18),(25,.84),(31,1.1)],200.,.4225,.7,1300,9,.08,5)

# --- Life in the village ------------------------------------------------------------------------------------

group('14  •  Pyhän Laurin kappeli')
b = city_parts()                                     # the modern chapel: white walls under low copper roofs
q = Osa(b,5.75,10.6,maa(5.75,10.6)-.1,ITA-.12,M)
plots.reserve(5.75,10.6,5.,3.2,ITA-.12,fixed=True)
for u,v,w,l,h,g in ((0.,0.,11.,7.4,6.4,1.6),(-4.6,-2.6,8.,4.6,3.6,.9),(4.8,-2.4,5.4,4.4,4.4,1.1)):
    polygon(q.side(0.),[(u-w/2,-1.),(u+w/2,-1.),(u+w/2,h+g),(u-w/2,h)],v-l/2,l,'Kappeli')
    polygon(q,[(u-w/2-.2,h),(u+w/2+.2,h+g+.05),(u+w/2+.2,h+g+.35),(u-w/2-.2,h+.3)],v-l/2-.2,l+.4,'Kappelin kupari')
for u,v,n in ((-8.2,-4.95,7),(2.4,-4.63,5)):
    for i in range(n):
        q.face([(u+1.02*i,v,.4),(u+.8+1.02*i,v,.4),(u+.8+1.02*i,v,2.9),(u+1.02*i,v,2.9)],'Ruutu valo')
b.draw('Pyhän Laurin kappeli',0,0,0)

group('15  •  Veneet, eläimet ja aitat')


def vene(b, x, d, z, turn, l=1.35, m='Puu', airot=True):
    """A clinker rowing boat, its bow towards +u."""
    q = Osa(b,x,d,z,turn)
    def rivi(k, h):
        return [(l/2*a*(1-.06*(1-k)),l*.17*k*w,h+l*.05*abs(a)**3) for a,w in ((-1.,.0),(-.72,-.62),(-.2,-1.),(.35,-.86),(1.,0.),(.35,.86),(-.2,1.),(-.72,.62))]
    rings(q,[rivi(.55,-.05),rivi(.86,.06),rivi(1.,.17)],m,False)
    q.add(rivi(.95,.16)+rivi(.5,.03),[(i,(i+1)%8,(i+1)%8+8,i+8)[::-1] for i in range(8)]+[tuple(range(8,16))],'Puu')
    for u in (-.4,.05,.45):
        q.block(u*l*.6,0,.12,.1,l*.27,.025,'Lauta valkoinen')
    if airot:
        for s in (-1,1):
            q.tube((-.3*l,s*.05*l,.2),(.42*l,s*.13*l,.19),.014,'Puu',n=4)


def laituri(b, x, d, turn, l, w=.55):
    """A jetty that starts on the bank and runs along +u."""
    z = vesi(d)+.2
    q = Osa(b,x,d,z,turn)
    for i in range(round(l/.13)):
        q.block(.065+.13*i,0,0,.115,w,.035,'Harmaa hirsi')
    for u in steps(.35,l-.1,.7):
        for s in (-1,1):
            q.tube((u,s*w*.46,-.6),(u,s*w*.46,.14),.03,'Tervapuu',n=5)


def siirtolohkare(b, x, d, r):
    """A boulder the ice left behind."""
    q, n = Osa(b,x,d,maa(x,d)-.2*r,kivi.uniform(0,3)), 7
    vs = [(k*r*1.3*kivi.uniform(.82,1.15)*cos(2*pi*(i+.5*j)/n),k*r*kivi.uniform(.82,1.15)*sin(2*pi*(i+.5*j)/n),z*r) for j,(k,z) in enumerate(((.92,0.),(1.,.45),(.62,.86))) for i in range(n)]
    q.add(vs+[(0,0,r)],[t for j in range(2) for i in range(n) for k in ((i+1)%n,) for t in ((j*n+i,j*n+k,(j+1)*n+k),(j*n+i,(j+1)*n+k,(j+1)*n+i))]+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],kivi.choice(('Graniitti','Graniitti ruskea')))


def elain(b, x, d, turn, laji, m, h=1.):
    """A horse, a cow or a sheep, its head towards +u. h scales it in real metres."""
    korkeus, pituus, kaula, paa = dict(hevonen=(1.5,1.7,.85,.62),lehma=(1.35,1.75,.3,.52),lammas=(.72,1.,.16,.28))[laji]
    q = Osa(b,x,d,maa(x,d),turn,M*h)
    r = .27*korkeus if laji != 'lammas' else .32
    y = korkeus-r
    n = 8
    def rengas(u, k, dz=0.):
        return [(u,k*r*.92*cos(2*pi*i/n),y+dz+k*r*1.1*sin(2*pi*i/n)) for i in range(n)]
    rows = [rengas(-pituus/2,.62),rengas(-pituus*.36,1.02),rengas(0.,1.,-.03),rengas(pituus*.34,1.04),rengas(pituus/2,.6,.05)]
    vs = [v for row in rows for v in row]
    q.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)[::-1] for i in range(4) for j in range(n)]+[tuple(range(n)),tuple(range(4*n,5*n))[::-1]],m)
    for u in (-.38,.36):
        for s in (-1,1):
            q.tube((u*pituus,s*.55*r,y),(u*pituus+.05,s*.6*r,0.),.07*korkeus**.5,m if laji != 'lammas' else '3a3432',.04*korkeus**.5,5)
    syo = puut.random() < .55                        # grazing or looking up
    a, c = (pituus*.42,0,y+.12*korkeus), (pituus*.5+kaula*.75,0,y+(-.55 if syo else .75)*kaula-(.35*korkeus if syo else 0))
    q.tube(a,c,.19*korkeus**.5,m,.11*korkeus**.5,6)
    q.tube(c,(c[0]+paa*.8,0,c[2]-(.5 if syo else .35)*paa),.095*korkeus**.5,m if laji != 'lammas' else '3a3432',.055*korkeus**.5,6)
    if laji == 'hevonen':
        q.tube((-pituus/2,0,y+.1),(-pituus/2-.18,0,y-.75),.07,'e2c48c',.02,5)
        q.face([(a[0]-.1,-.02,a[2]+.1),(c[0]-.05,-.02,c[2]+.1),(c[0]-.1,-.02,c[2]+.3),(a[0]-.2,-.02,a[2]+.34)],'e2c48c')
    elif laji == 'lehma':
        q.face([(-.5,-r*.95,y-.1),(-.05,-r*.99,y-.14),(.05,-r*.98,y+.12),(-.4,-r*.94,y+.16)],'f4efe6')


def joutsen(b, x, d, turn, k=.32):
    """A whooper swan on the water."""
    q = Osa(b,x,d,vesi(d),turn,k)
    lathe(q,0,0,[(-.06,.3),(.12,.5),(.3,.42),(.42,.12)],'fbfaf6',9,stretch=.55)
    q.tube((-.35,0,.24),(-.78,0,.46),.16,'fbfaf6',.02,5)
    q.tube((.36,0,.2),(.56,0,.62),.09,'fbfaf6',.06,5)
    q.tube((.56,0,.6),(.54,0,1.),.06,'fbfaf6',.06,5)
    q.tube((.5,0,1.),(.74,0,.96),.08,'fbfaf6',.045,5)
    q.tube((.74,0,.96),(.9,0,.92),.04,'e8b93f',.015,4)


b = city_parts()
laituri(b,-11.6,-30.6,3.4,1.9)                       # by the sauna, on the lower bend and below the storehouse
laituri(b,-2.7,-40.9,-2.05,2.1)
laituri(b,7.7,-10.2,-.5,1.5,.45)
for x,d,t,l,m in ((-12.9,-29.8,-1.2,1.35,'Puu'),(-3.1,-42.7,-.95,1.4,'Lauta sininen'),(-4.6,-41.4,2.3,1.35,'Tervapuu'),(9.3,-10.2,-.9,1.3,'Puu'),(3.7,-16.6,.62,1.35,'Punamulta')):
    vene(b,x,d,vesi(d)+.01,t,l,m)
b.draw('Laiturit ja veneet',0,0,0)
b = city_parts()
for s,u,t in ((63.4,.5,2.4),(64.1,.1,2.6),(84.,-.5,2.9),(85.,-.1,3.3),(103.6,.4,-1.),(104.4,.7,-1.3)):
    x, d, _ = JOKI.at(s,u)
    joutsen(b,x,d,t)
b.draw('Joutsenet',0,0,0)
b = city_parts()
for x,d,t,laji_,m in ((14.6,4.2,.4,'hevonen','8a5230'),(15.9,5.4,2.7,'hevonen','a3683c'),(16.4,-.6,-.5,'hevonen','7a4528'),(15.2,-11.2,3.4,'hevonen','8a5230'),
                      (1.2,-46.2,.5,'lehma','9c5a34'),(3.1,-47.6,2.8,'lehma','a8653c'),(5.2,-45.4,-.4,'lehma','8b4e2d'),(4.4,-50.4,.9,'lehma','9c5a34'),(1.7,-52.4,2.5,'lehma','a8653c'),
                      (-20.2,-25.8,.2,'lammas','f0ebe0'),(-19.,-26.4,2.9,'lammas','f0ebe0'),(-21.4,-26.9,.8,'lammas','e6dfd2'),(-19.6,-24.6,-.4,'lammas','f0ebe0'),(-22.6,-25.4,2.2,'lammas','f0ebe0'),
                      (-16.6,-35.6,.3,'lehma','9c5a34'),(-18.6,-37.2,2.6,'lehma','a8653c'),(-15.9,-39.9,.9,'lehma','8b4e2d'),(14.2,-45.2,3.,'hevonen','8a5230')):
    elain(b,x,d,t,laji_,m)
b.draw('Hevoset, lehmät ja lampaat',0,0,0)


def heinaseivas(b, x, d, h=.85):
    """Hay on a pole."""
    z = maa(x,d)
    b.vertical(x,d,z-.05,z+1.22*h,.022,'Harmaa hirsi',n=4)
    lathe(b,x,d,[(z+.08*h,.17*h),(z+.24*h,.26*h),(z+.5*h,.27*h),(z+.8*h,.19*h),(z+1.06*h,.04*h)],'Sänki',11,.3*x)


def halkopino(b, x, d, turn, l=2.2):
    """Birch firewood under a board."""
    q = Osa(b,x,d,maa(x,d),turn)
    for j in range(4):
        for i in range(round(l/.12)):
            q.tube((.12*i+.06*(j%2),-.16,.06+.105*j),(.12*i+.06*(j%2),.16,.06+.105*j),.056,('Puu','Tuohi','d6b98c')[(i*3+j)%3],n=5)
    q.block(l/2,0,.5,l+.2,.44,.03,'Harmaa hirsi')


b = city_parts()
for x,d in ((-24.6,-26.4),(-26.2,-25.6),(-27.8,-26.8),(-23.,-24.9),(15.,-48.4),(16.4,-49.6),(13.2,-49.8),(23.4,-15.4),(25.2,-16.2),(27.,-15.2),(-26.4,-17.6),(-28.2,-18.4)):
    heinaseivas(b,x,d)
for x,d,t,l in ((-1.6,-27.4,.2,1.4),(-7.3,-31.9,1.2,1.3),(12.,-25.6,1.4,1.7),(-15.,-18.6,.95,1.4),(5.2,-9.2,.5,1.2),(20.2,-4.6,.35,1.6)):
    halkopino(b,x,d,t,l)
for x,d,r in ((6.9,-34.2,.34),(-14.4,-24.4,.3),(12.9,-13.,.42),(13.7,-12.2,.24),(-17.4,-31.8,.36),(9.9,-49.6,.3),(2.7,-55.2,.4),(6.6,-54.8,.26),(-5.8,-37.4,.22),(-17.1,-27.2,.26),(17.6,-13.4,.3)):
    siirtolohkare(b,x,d,r)
b.draw('Heinäseipäät, halkopinot ja kivet',0,0,0)


def lippu(x, d, h=2.9, w=.95):
    """The Finnish flag on a white pole."""
    z, p = maa(x,d), city_parts()
    p.vertical(0,0,-.1,h,.025,'f3efe6',.015,6)
    lathe(p,0,0,[(h,.035),(h+.06,.035),(h+.09,.005)],'Kulta',6)
    p.draw('Lipputanko',x,d,z)
    p, cols, rows = city_parts(), 18, 11
    def at(i, j):
        u = i/cols
        return .02+w*u, .05*w*sin(7.*u+.5*j/rows)*u**.6, h-.04-.611*w*j/rows-.06*w*u*u
    for i in range(cols):
        for j in range(rows):
            p.face([at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)],'2f5fa8' if 5 <= i < 8 or 4 <= j < 7 else 'f7f6f2')
    p.draw('Suomen lippu',x,d,z)['breeze'] = 1


lippu(-5.3,-30.6)
lippu(12.6,-27.6,3.3,1.05)
lippu(-18.6,-13.2,3.)

for i,(x,d,z,h) in enumerate(savut):                 # wood smoke
    bd.plume('Savupiippu' if i else 'Rantasauna',x,d,z,1.8*h,mouth=.06,lean=.55,wide=.13,haze=.14,seed=3+i,paint=False)

group('18  •  Kyläläiset')
r, folk = Random(1351), []
for way,a,c,o,p in ((KIRKKOTIE,1.,40.,.42,.5),(KUJA,.6,26.,.3,.36),(ETELATIE,.8,40.,.4,.4),(PIHATIE,1.,26.,.25,.3)):
    for s in steps(a,c,1.5):
        s += r.uniform(-.6,.6)
        if r.random() < p:
            x, d, _ = way.at(s,r.choice((-1,1))*o)
            folk.append((x,d,maa(x,d)+.05,r.choice((1,1,2,2,3))))
for e,n,k in ((-19.2,-12.2,2),(-18.6,-6.4,2),(-17.6,-1.6,4),(-18.2,2.6,3),(-16.6,-3.2,2),(-21.,-3.4,2),(-10.,-11.6,1),(-1.,-12.2,2),(7.6,-12.2,1),(-26.4,-6.4,2),(-19.8,-17.4,3),(-16.6,-18.4,2)):
    x, d = kartta(e,n)
    folk.append((x,d,maa(x,d)+.04,k))
for u in (-1.9,-.6,.5,1.7):
    x, d, _ = JOKI.at(SILTA,u)
    folk.append((x+.3,d,kansi(u)+.01,2))
for x,d,k in ((-3.6,-26.4,2),(-2.,-26.9,1),(-6.7,-29.4,1),(-10.7,-30.2,2),(2.4,-12.4,2),(4.9,-11.7,1),(-8.,-13.6,1),(-4.2,-13.4,1),(14.4,-29.,2),(16.6,-28.6,3),(19.6,-27.4,1),(17.,-7.6,2),(6.1,-6.9,2),(7.2,7.2,2),(5.4,7.6,3),
              (.2,-36.2,1),(1.6,-37.4,1),(-2.2,-40.4,2)):
    folk.append((x,d,maa(x,d)+.02,k))
strollers('Kyläläiset',11,folk,['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0'],.53)
for way,s,o,m in ((KIRKKOTIE,9.4,-.28,'e9e6df'),(KIRKKOTIE,20.4,.28,'34506b'),(KIRKKOTIE,30.4,-.28,'a63a32'),(ETELATIE,14.6,.28,'a63a32'),(ETELATIE,27.,-.28,'34506b'),(PIHATIE,8.6,.05,'c9b48a')):
    x, d, h = way.at(s,o)
    saloon('Auto',x,d,maa(x,d)+.05,1.3,h+(pi if o > 0 else 0.),m)

group('19  •  Valot')
glows = []


def lyhty(p, x, d, h=1.25, watt=30., z=None):
    """A lantern on an iron post, with a real light in it if watt says so."""
    z = maa(x,d) if z is None else z
    p.vertical(x,d,z-.05,z+h,.028,'iron',.02,6)
    lathe(p,x,d,[(z+h-.02,.04),(z+h+.03,.075),(z+h+.17,.095)],'opal',6)
    lathe(p,x,d,[(z+h+.17,.13),(z+h+.25,.03),(z+h+.31,.005)],'iron',6)
    if watt:
        glows.append((x,d,z+h+.08,watt,.12))


b = city_parts()
for way,a,c,step,o,w in ((KIRKKOTIE,1.6,42.,4.3,.85,34.),(KUJA,1.2,25.,4.2,-.75,32.),(ETELATIE,1.4,42.,5.2,-.85,34.),(PIHATIE,3.,24.,5.4,.65,30.)):
    for s in steps(a,c,step):
        x, d, _ = way.at(s,o)
        if plots.fits(x,d,.2,.2):
            lyhty(b,x,d,1.3,w)
for s in (-1,1):
    for u in (-KANSI+.1,KANSI-.1):
        x, d, h = JOKI.at(SILTA,u)
        lyhty(b,x+s*(LEV+.02)*cos(h),d+s*(LEV+.02)*sin(h),1.05,26. if s*u > 0 else 0.,kansi(u))
for e,n,w in ((-21.4,-12.,30.),(-15.6,-6.6,30.),(-4.,-13.2,26.),(9.,-13.4,26.),(-25.,3.,26.),(-15.6,3.6,26.)):
    x, d = kartta(e,n)
    lyhty(b,x,d,1.15,w)
for x,d,w in ((5.2,7.,28.),(-6.2,-28.4,26.),(-.8,-29.4,26.),(12.4,-28.,28.),(18.9,-27.6,28.),(-10.9,-29.2,20.),(15.6,-6.9,26.),(21.2,-8.8,26.),(1.2,-12.3,24.),(6.9,-9.3,22.)):
    if plots.fits(x,d,.15,.15):
        lyhty(b,x,d,1.1,w)
b.draw('Lyhdyt',0,0,0)
for x,d,z,watt,koko in glows:
    lamp('Kylän lyhty',xyz(x,d,z),watt,koko,'ffc27a')
for (e,n,w),(a,c,h),watt in (((-27.,-9.,6.),(-13.8,-1.,12.),120.),((-14.,-21.,7.),(-6.,-8.7,8.),80.),((0.,-22.,7.),(2.,-8.7,9.),85.),((13.,-21.,7.),(9.,-8.7,9.),80.),
                             ((-33.,-1.,6.),(-24.,6.,16.),110.),((-22.,-10.,6.),(-22.,4.,17.),105.),((-10.,-26.,6.),(-2.,-3.,26.),130.)):
    (x,d), (p,q) = kartta(e,n), kartta(a,c)
    lamp('Kirkon valonheitin',xyz(x,d,maa(x,d)+w*KM),watt,.3,'ffcf9a',xyz(p,q,PIHA+h*KM))
