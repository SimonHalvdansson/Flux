"""Uppsala • the cathedral above the Fyris and the weir at the old mill, the pink castle on the ridge behind.

The view looks south-west (220 degrees) across the river from the roofs of the east bank. The choir of the
cathedral faces the viewer, and its north flank runs away to the right towards the two spires. Left of it stand
Trefaldighet, Carolina Rediviva and the castle, right of it Gustavianum and the university. Beyond the town lies
the plain, with the bay of Ekoln in the south.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 15.5, 200., 5.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage

GATA = -radians(13.4)            # the street grid, whose lanes lean right on their way up from the river
AXEL = -radians(38.)             # the cathedral, choir towards the viewer
OVAN, NEDAN = -.4, -.92          # the river above and below the weir
KULLE, NEAR = 1.1, 13.           # height of the cathedral hill, and where the far town begins
lens, plots = bd.Lens(), Plots()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def lerp(a, b, t):
    return a+(b-a)*t


def steps(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


# --- Lines on the map --------------------------------------------------------------------

class Lopp:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, rundning=3):
        for _ in range(rundning):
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


# The Fyris comes in at the lower right and leaves on the left. Right of the stream is the cathedral side.
FYRIS = Lopp([(56.,-68.),(34.,-45.),(24.,-34.),(16.5,-26.8),(9.,-21.6),(1.,-17.4),(-7.,-14.8),(-15.,-13.),(-26.,-10.8),(-44.,-7.5),(-62.,-4.5)])
BREDD = 3.7
VAST, OST = 1, -1


def strand(side, o=0., step=.8):
    """The edge of a quay as (x, d) points, o metres out from the water."""
    return [FYRIS.at(s,side*(BREDD+o))[:2] for s in steps(0.,FYRIS.length,step)]


banks = {s: strand(s)[::-1] for s in (OST,VAST)}


def kaj(side, x):
    """Depth of a bank at x."""
    line = banks[side]
    for (a,b),(u,v) in zip(line,line[1:]):
        if u >= x:
            return b+(v-b)*(x-a)/(u-a)
    return line[-1][1]


def vid(side, x):
    """Station of the point where a bank passes x."""
    return FYRIS.near(x,kaj(side,x))[1]


def ut(side, x, o):
    """A point o metres in from the quay at x, and the turn of a house there that looks at the water."""
    a, d, h = FYRIS.at(vid(side,x),side*(BREDD+o))
    return a, d, h-pi if side == VAST else h


def rutnat(e, n):
    """Street grid to camera metres."""
    return e*cos(GATA)-n*sin(GATA), e*sin(GATA)+n*cos(GATA)


town = bd.City('Fjärdingen',1435,near=NEAR,far=98.,top=.446,level=KULLE,turn=GATA,shrink=.4,cell=(9.2,7.6),
               storey=.46,pitch=.36,haze=(.03,.46))


def maa(x, d):
    """Street level. The west bank climbs towards the cathedral."""
    if d >= NEAR:
        return town.ground(x,d)
    o = FYRIS.near(x,d)[0]-BREDD
    return KULLE*smooth((o-2.4)/8.)


# --- Materials ---------------------------------------------------------------------------

for name,tone,shade in (
        ('Puts kräm','f2e3c4','d6c199'), ('Puts gul','ebcd8a','ccaa60'), ('Puts ockra','dcb06a','b7894a'), ('Puts rosa','e0b5a1','bf8f7b'),
        ('Puts grå','d0ccc2','aca89d'), ('Puts vit','f3eee2','d7cfbf'), ('Puts grön','c2ceae','9dac87'), ('Puts rost','ab6b4f','83503b'),
        ('Kvarnputs','efcb95','cfa26c'), ('Slottsputs','eaa894','c57f6c'), ('Biblioteksputs','f3e4b8','d3be8a'), ('Museiputs','eee0c2','cdb98f'),
        ('Lista','f6eedd','dccfb6'), ('Snickeri','8f9f8d','6d7c6c'), ('Panel röd','8c4032','672d23'), ('Panel gul','e2be78','bd9654')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Domtegel','a55d49','78402f'), ('Domtegel ljus','bb7c62','93594a'), ('Tegel','9f5d49','75402f'), ('Tegel gult','cfa56c','a67f4c')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.7,1.9,2.3),.012)))
for name,tone,shade in (('Kalksten','dfd3bc','b9ac91'), ('Granit','a39d95','78726c'), ('Granit ljus','c6beb1','9d958a'), ('Granit mörk','85807b','5f5b58'),
                        ('Fältsten','aea295','81776c')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.02)),True)
for name,tone,shade in (('Plåt svart','4a4c52','32343a'), ('Plåt röd','874638','60322a'), ('Plåt grå','888e95','646a72'), ('Plåt grön','76998a','546f63'),
                        ('Domkoppar','55736a','394f49'), ('Koppartak','5f7068','424f4a')):
    surface(name,tone,.48,.2,(shade,(1.1,1.1,1.6),.006))
city_bond(surface('Tegeltak','a3614a',.74,texture=('7a4433',(1.2,1.4,2.1),.02)),course=.115)
surface('Asfalt','6d6b6d',.9,texture=('5a585c',(2.2,2.2,2.2),.006))
surface('Gräs','86a352',.92,texture=('5e7d3a',(1.6,1.6,1.6),.02))
surface('Grus','cdb894',.92,texture=('ab9670',(2.6,2.6,2.6),.012))
city_paving(surface('Gatsten','b7ab9c',.86,texture=('978b7d',(2.4,2.4,2.4),.008)),.46,.32,GATA)
surface('Järn','3c4347',.42,.5)
surface('Guld','edb850',.3,.7)
surface('Trä','8a6446',.7,texture=('63452f',(3.,3.,8.),.01))
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .09
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('20403f'),color('557f7c')


def strom():
    """River water that breaks into foam where the mesh says so. Streaks follow the stream."""
    mat = surface('Whitewater','274248',.1)
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']

    def node(kind, *values, out=0, **options):
        n = new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for i,v in enumerate(values):
            if v is not None:
                link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[out]
    way = node('Attribute',attribute_name='Ström',out='Vector')
    share = node('Attribute',attribute_name='Skum',out='Fac')

    def noise(scale, detail):
        n = new('ShaderNodeTexNoise')
        link(node('VectorMath',way,scale,operation='MULTIPLY'),n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 1., detail, .62
        return n.outputs[0]
    def math(op, a, b):
        return node('Math',a,b,operation=op)
    field = math('ADD',math('MULTIPLY',noise((1.9,.5,1.),4.),.6),math('MULTIPLY',noise((7.,3.2,1.),5.),.4))
    foam = node('MapRange',field,math('SUBTRACT',.74,math('MULTIPLY',share,.5)),
                math('SUBTRACT',.84,math('MULTIPLY',share,.42)),interpolation_type='SMOOTHSTEP')
    fleck = math('ADD',math('MULTIPLY',node('MapRange',noise((4.3,1.5,1.),4.),.38,.62),.55),
                 math('MULTIPLY',node('MapRange',noise((9.,.8,1.),3.),.36,.62),.45))

    def blend(t, a, b):
        n = new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for i,v in ((0,t),(6,a),(7,b)):
            link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[2]
    link(blend(foam,color('2b4a48'),blend(fleck,color('8fb0b4'),color('eaf0ee'))),bs.inputs['Base Color'])
    link(math('ADD',.09,math('MULTIPLY',foam,.5)),bs.inputs['Roughness'])
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .7,.07
    link(field,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])


strom()


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


# --- The river -----------------------------------------------------------------------------

group('09  •  Fyrisån')
DAMM = vid(OST,7.6), vid(VAST,1.9)             # stations of the two ends of the weir


def damm(u):
    return lerp(*DAMM,(u/BREDD+1)/2)


def spegel(i, j):
    """The pond above the weir."""
    u = (j/14-.5)*2*(BREDD+.3)
    s = lerp(2.,damm(u)+.1,i/200)
    x, d, _ = FYRIS.at(s,u)
    return xyz(x,d,OVAN+.007*sin(1.9*x-2.7*d+sin(.9*x))+.004*sin(4.1*x+3.3*d))


grid_mesh('Kvarndammen',200,14,spegel,'Fjord')


def kuohu(ob, way, share):
    ob.data.attributes.new('Ström','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in way for v in p])
    ob.data.attributes.new('Skum','FLOAT','POINT').data.foreach_set('value',share)


def skum(r):
    """Share of foam r metres below the weir."""
    f = lerp(1.,.72,smooth((r-1.2)/1.6)) if r < 2.8 else lerp(.74,.3,smooth((r-2.8)/4.5))
    return lerp(lerp(f,.12,smooth((r-7.)/7.)),.03,smooth((r-14.)/12.))


def vag(x, d):
    a = sin(2.3*x+1.1*sin(1.7*d+.6*x))*sin(2.9*d+1.3*sin(1.1*x))
    b = sin(5.7*x-2.1*d+1.7*sin(2.2*d))*sin(6.1*d+1.9*sin(3.1*x))
    return .62*a+.38*b


vs, way, share, nu = [], [], [], 44
rader = steps(.55,10.,.16)+steps(10.4,52.,.42)
for r in rader:
    for j in range(nu+1):
        u = (2*j/nu-1)*(BREDD+.2)
        x, d, _ = FYRIS.at(damm(u)+r,u)
        h = .075 if r < 2.6 else lerp(.07,.007,smooth((r-2.6)/11.))
        vs.append(xyz(x,d,NEDAN+h*vag(1.6*x,1.3*d)))
        way.append((u,r,0.))
        share.append(skum(r))
m = nu+1
fs = [(i*m+j+1,i*m+j,(i+1)*m+j,(i+1)*m+j+1) for i in range(len(rader)-1) for j in range(nu)]
kuohu(mesh('Kvarnfallet • ån nedanför',vs,fs,'Whitewater',True),way,share)

# The weir: a granite sill from the east quay to the corner of the mill, and the sheet of water over it.
(ax,ad,_), (bx,bd_,_) = FYRIS.at(DAMM[0],-BREDD), FYRIS.at(DAMM[1],BREDD)
b = city_parts()
L = hypot(ax-bx,ad-bd_)
fall = Plot(b,(ax+bx)/2,(ad+bd_)/2,0.,atan2(ad-bd_,ax-bx))
polygon(Plot(fall,0.,0.,0.,pi/2),[(-.75,-1.7),(.5,-1.7),(.5,-.62),(.1,-.47),(-.12,-.47),(-.5,-.85),(-.75,-1.)],-L/2-.2,L+.4,'Granit mörk')
b.draw('Kvarndammens tröskel',0,0,0)
vs, fs, way, share, n, m = [], [], [], [], 72, 16
for i in range(m+1):
    t = i/m
    s = min(1.,max(0.,(t-.2)/.72))
    for j in range(n+1):
        a = 2*j/n-1
        u = a*(L/2+.05)
        swell = (.04*sin(9.*a+4.*t)*sin(9.*t+3.*a)+.025*sin(31.*a+3.))*s
        x, d, _ = fall.point(u,.35-1.15*t-swell)
        vs.append(xyz(x,d,lerp(OVAN+.02,NEDAN+.03,s**1.6)+.4*swell))
        way.append((u*1.3,1.5*t,0.))
        share.append(lerp(.05,1.,smooth((t-.22)/.3)))
fs = [(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j)[::-1] for i in range(m) for j in range(n)]
kuohu(mesh('Kvarnfallet',vs,fs,'Whitewater',True),way,share)

# --- Banks, streets and lawns ------------------------------------------------------------------

b = city_parts()
for side in (OST,VAST):
    line, out = strand(side), strand(side,.36)
    for ((x,d),(u,v)),((X,D),(U,V)) in zip(zip(line,out),zip(line[1:],out[1:])):
        for m,q in (('Granit',[(x,d,-1.9),(X,D,-1.9),(X,D,.07),(x,d,.07)]),('Granit ljus',[(x,d,.07),(X,D,.07),(U,V,.07),(u,v,.07)]),
                    ('Granit ljus',[(u,v,.07),(U,V,.07),(U,V,-.2),(u,v,-.2)])):
            b.face(q if side == VAST else q[::-1],m)
b.draw('Kajmurar',0,0,0)
xs, n = steps(-52.,54.,.9), 26
for side,bort in ((VAST,NEAR+1.6),(OST,-100.)):
    rows = []
    for x in xs:
        a = kaj(side,x)+side*.4
        rows.append([(x,lerp(a,bort,(j/n)**1.35)) for j in range(n+1)])
    vs = [xyz(x,d,maa(x,min(d,NEAR-1e-6))) for row in rows for x,d in row]
    fs = [(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1)[::side] for i in range(len(rows)-1) for j in range(n)]
    mesh('Road bed',vs,fs,'Gatsten',True)


def matta(corners, m='Gräs', z=.035, name='Continuous park'):
    """A lawn with rounded corners, draped on the ground. Give a convex outline, counterclockwise."""
    kant = list(corners)
    for t in (.1,.25):
        kant = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kant,kant[1:]+kant[:1]) for k in (t,1-t)]
    kant = [(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(kant,kant[1:]+kant[:1])
            for k in steps(0.,1.,.6/max(.1,hypot(b[0]-a[0],b[1]-a[1])))[:-1]]
    n, mitt = len(kant), [sum(q[i] for q in kant)/len(kant) for i in (0,1)]
    vs = [xyz(x,d,maa(x,d)-.1) for x,d in kant]
    for t in (1.,.8,.6,.4,.2):
        vs += [xyz(x,d,maa(x,d)+z) for x,d in ((lerp(mitt[0],x,t),lerp(mitt[1],d,t)) for x,d in kant)]
    vs.append(xyz(*mitt,maa(*mitt)+z))
    fs = [(r*n+k,r*n+(k+1)%n,(r+1)*n+(k+1)%n,(r+1)*n+k) for r in range(5) for k in range(n)]
    mesh(name,vs,fs+[(5*n+k,5*n+(k+1)%n,6*n) for k in range(n)],m,True)


def vagbana(points, half, m='Asfalt', z=.03, name='Road bed'):
    """A street or a strip of grass along a line, half its width to either side, with its kerbs."""
    way = Lopp(points)
    vs = [xyz(x,d,maa(x,d)+h) for s in steps(0.,way.length,.7) for o,h in ((half,-.1),(half,z),(0.,z),(-half,z),(-half,-.1))
          for x,d in (way.at(s,o)[:2],)]
    mesh(name,vs,[(5*i+j,5*i+5+j,5*i+6+j,5*i+1+j) for i in range(len(vs)//5-1) for j in range(4)],m,True)


def grand(e, d):
    """The point at depth d on the lane e of the street grid."""
    return rutnat(e,(d-e*sin(GATA))/cos(GATA))


# Drottninggatan, S:t Olofsgatan and the streets along the river.
NYBRON, OLOFSBRON, DOMBRON = -14.6, 14.6, -6.2       # x where the bridges reach the west bank
for x,e in ((NYBRON,-11.2),(OLOFSBRON,20.2)):
    q = vid(VAST,x)
    a, c = (FYRIS.at(q,BREDD+o)[:2] for o in (.95,3.))
    vagbana([a,c,grand(e,c[1]+4.),grand(e,NEAR+1.)],.62)
    a, c = (FYRIS.at(q,-BREDD-o)[:2] for o in (.95,3.))
    vagbana([a,c,grand(e-1.6,c[1]-4.5),grand(e-1.6,-54.)],.62)
vagbana([FYRIS.at(q,-BREDD-4.3)[:2] for q in steps(2.,FYRIS.length-2.,6.)],.55,z=.045)
for a,c in ((vid(VAST,-17.5),FYRIS.length-2.),(2.,vid(VAST,17.6))):
    vagbana([FYRIS.at(q,BREDD+1.75)[:2] for q in steps(a,c,6.)],.45,z=.045)
for x0,x1 in ((-46.,-17.6),(17.4,42.)):               # grass under the trees of the east bank
    vagbana([ut(OST,x,2.15)[:2] for x in steps(x0,x1,4.)],.95,'Gräs',.03,'Continuous park')
# Lawns and paths: the park at Trefaldighet, both sides of the north transept, and before the university.
for e0,e1,n0,n1 in ((-10.1,-7.5,-2.6,6.6),(-6.7,-4.4,-3.,8.6),(-3.6,-1.6,5.6,12.4),(6.6,13.2,9.6,15.4),(6.4,8.6,.6,7.6)):
    matta([rutnat(e,n) for e,n in ((e0,n0),(e1,n0),(e1,n1),(e0,n1))])
vagbana([rutnat(-7.1,-4.),rutnat(-7.1,2.),rutnat(-7.1,9.4)],.3,'Grus',.05)


# --- Parts of the houses ---------------------------------------------------------------------

lott = Random(1477)
rutor = ('cool','smoke','cool','curtain','cool','honey','curtain','cool','amber')
glows = []                       # ((x, d, z), watts, radius) of the lamps that light the ground


def sadeltak(q, w, l, h, rise, m, gavel, over=.1, verge=.08, falsar=0.):
    """A gabled roof whose ridge runs along u, with the standing seams of a tin roof."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.07),(s*A,s*-B,e-.07),(s*A,s*-B,e),(-s*A,s*-B,e)],m)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],gavel)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.07),(s*A,0,top-.07),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)
        if falsar:
            for i in range(1,round(2*A/falsar)):
                u, o = -A+i*falsar, .022
                for c in (-.012,.012):
                    v = [(u+c,s*-B,e),(u+c,s*-B,e+o),(u,0,top+o),(u,0,top)]
                    q.face(v if c*s < 0 else v[::-1],m)


def valmtak(q, w, l, h, rise, m, over=.12, nock=None):
    """A hipped roof with its eaves."""
    a, b = w/2+over, l/2+over
    r = (max(.02,(w-l)/2) if nock is None else nock) if w >= l else .02
    t = .02 if w >= l else (l-w)/2
    q.block(0,0,h-.04,2*a,2*b,.08,'Lista')
    rings(q,[[(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)] for u,v,z in ((a,b,h),(a,b,h+.025),(r,t,h+rise))],m)


def fonster(f, u, y, z, w, h, glas, karm='Lista', detalj=2):
    """A window with its frame, bars and sill."""
    if detalj > 1:
        f.block(u,y-.03,z-.025,w+.08,.07,.045,karm)
    f.face([(u-w/2,y-.016,z),(u+w/2,y-.016,z),(u+w/2,y-.016,z+h),(u-w/2,y-.016,z+h)],karm)
    e, g = .022, .008
    f.face([(u-w/2+e,y-.024,z+e),(u+w/2-e,y-.024,z+e),(u+w/2-e,y-.024,z+h-e),(u-w/2+e,y-.024,z+h-e)],glas)
    if detalj:
        f.face([(u-g,y-.03,z+e),(u+g,y-.03,z+e),(u+g,y-.03,z+h-e),(u-g,y-.03,z+h-e)],karm)
        t = z+.62*h
        f.face([(u-w/2+e,y-.032,t-g),(u+w/2-e,y-.032,t-g),(u+w/2-e,y-.032,t+g),(u-w/2+e,y-.032,t+g)],karm)


def hus(p, x, d, z, turn, w, l, n, *, vagg='Puts kräm', tak='sadel', plat='Plåt svart', hojd=.5, fack=.58, resning=.7,
        butik=False, detalj=2, glas=rutor, skorstenar=2, sockel=.2, list_='Lista', markis=None):
    """A town house of n floors. Returns its plot and the height of the eaves."""
    q = Plot(p,x,d,z,turn)
    g = .68 if butik else sockel
    h = g+n*hojd+.1
    q.block(0,0,h/2-.3,w,l,h+.6,vagg)
    q.block(0,0,sockel/2-.3,w+.05,l+.05,sockel+.6,'Granit')
    if vagg.startswith('Panel'):
        for a in (-1,1):
            for c in (-1,1):
                q.block(a*w/2,c*l/2,h/2,.07,.07,h,'Lista')
    for side in range(4):
        a = side*pi/2
        if not q.faces(a):
            continue
        span, djup = (l,w/2) if side%2 else (w,l/2)
        f = Plot(q,0,0,0,a)
        k = max(2,round(span/fack))
        t = span/k
        for i in range(k):
            u = (i+.5)*t-span/2
            if butik:
                f.face([(u+c,-djup-.02,e) for c,e in ((-.36*t,.08),(.36*t,.08),(.36*t,.56),(-.36*t,.56))],'Järn')
                f.face([(u+c,-djup-.032,e) for c,e in ((-.32*t,.12),(.32*t,.12),(.32*t,.52),(-.32*t,.52))],
                       lott.choice(('honey','smoke','amber','cool','smoke')))
                if markis and lott.random() < .45:
                    m = lott.choice(markis)
                    f.face([(u-.38*t,-djup-.03,.62),(u-.38*t,-djup-.26,.47),(u+.38*t,-djup-.26,.47),(u+.38*t,-djup-.03,.62)],m)
            for j in range(n):
                fonster(f,u,-djup,g+(j+.2)*hojd,.44*t,.6*hojd,lott.choice(glas),list_,detalj)
        if butik:
            f.block(0,-djup-.03,g-.02,span+.06,.07,.05,list_)
        f.block(0,-djup-.035,h-.03,span+.1,.1,.08,list_)
    falsar = .3 if detalj > 1 and plat.startswith('Plåt') else 0.
    if tak == 'sadel':
        sadeltak(q,w,l,h,resning,plat,vagg,falsar=falsar)
        top = h+.72*resning
    elif tak == 'gavel':                       # the gable towards the street
        sadeltak(Plot(q,0,0,0,pi/2),l,w,h,resning,plat,vagg,falsar=falsar)
        top = h+.72*resning
    elif tak == 'mansard':
        rings(q,[[(-u,-v,c),(u,-v,c),(u,v,c),(-u,v,c)] for u,v,c in
                 ((w/2+.1,l/2+.1,h),(w/2+.1,l/2+.1,h+.03),(w/2-.1,l/2-.1,h+.48),(w/2-.7,max(.05,l/2-.75),h+resning+.1))],plat)
        for side in range(4):
            if q.faces(side*pi/2):
                span, djup = (l,w/2) if side%2 else (w,l/2)
                f, k = Plot(q,0,0,0,side*pi/2), max(1,round(span/1.1))
                for i in range(k):
                    u = (i+.5)*span/k-span/2
                    f.block(u,-djup+.14,h+.24,.3,.4,.34,list_)
                    f.face([(u+c,-djup-.066,h+e) for c,e in ((-.1,.12),(.1,.12),(.1,.36),(-.1,.36))],lott.choice(glas))
                    f.block(u,-djup+.13,h+.43,.36,.46,.05,plat)
        top = h+.5
    else:
        valmtak(q,w,l,h,resning,plat)
        top = h+.55*resning
    for i in range(skorstenar):
        u, v = ((i+.5)/skorstenar-.5)*.7*w, (.1,-.08,.05)[i%3]*l
        q.block(u,v,top+.17,.2,.28,.44,'Tegel')
        q.block(u,v,top+.4,.24,.32,.045,'Granit ljus')
    return q, h


VAGGAR = ('Puts kräm','Puts gul','Puts rosa','Puts vit','Puts ockra','Puts kräm','Puts grå','Puts gul','Puts grön','Tegel gult','Puts rost','Puts vit')
PLATAR = ('Plåt svart','Plåt röd','Plåt svart','Plåt svart','Tegeltak','Plåt röd','Plåt grå','Plåt svart','Plåt svart','Plåt grön')
MARKISER = ('b8483a','f1e6d2','5e7f63','d9a24f')
gardar, rader_ = [], [0]


def rad(x, d, turn, langd, vaningar, djup=2.2, *, detalj=2, butik=.4, tak=('sadel','sadel','sadel','mansard','valm'),
        bredd=(2.3,3.8), vaggar=VAGGAR, hojd=(.46,.54)):
    """A row of houses along a line that starts at (x, d). The fronts face -v."""
    u, b = 0., city_parts()
    while u < langd-.9:
        w = min(lott.uniform(*bredd),langd-u)
        if langd-u-w < 1.3:
            w = langd-u
        a, l = u+w/2, djup*lott.uniform(.94,1.06)
        X, D = x+a*cos(turn)-l/2*sin(turn), d+a*sin(turn)+l/2*cos(turn)
        if plots.fits(X,D,w-.1,l-.1,turn):
            plots.reserve(X,D,w,l,turn,fixed=True)
            c, s = .5*w*cos(turn), .5*w*sin(turn)
            vagg = lott.choice(vaggar)
            tra = vagg.startswith('Panel')
            hus(b,X,D,min(maa(X-c,D-s),maa(X+c,D+s),maa(X,D)),turn,w-.015,l,min(2,lott.choice(vaningar)) if tra else lott.choice(vaningar),
                vagg=vagg,plat='Tegeltak' if tra else lott.choice(PLATAR),tak='sadel' if tra else lott.choice(tak),
                hojd=lott.uniform(*hojd),fack=lott.uniform(.52,.64),resning=lott.uniform(.52,.76),
                butik=not tra and lott.random() < butik,detalj=detalj,markis=MARKISER)
        u += w
    rader_[0] += 1
    b.draw(f'Husrad {rader_[0]:02d}',0,0,0)


def kvarter(e, n, w, l, vaningar, djup=2.1, *, bort=None, **val):
    """Houses around a yard, w along the cross street and l deep, with its near left corner at (e, n)."""
    t = djup
    for k,(a,b,turn,langd) in enumerate(((e,n,0.,w),(e+w,n+t,pi/2,l-2*t),(e+w,n+l,pi,w),(e,n+l-t,-pi/2,l-2*t))):
        if langd > 1.:
            rad(*rutnat(a,b),GATA+turn,langd,bort if bort and k == 2 else vaningar,t,**val)
    gardar.append((e+w/2,n+l/2,w-2*t-.5,l-2*t-.5))


def kolumn(side, e0, e1, vaningar, o, djup=6.4, gata=1.35, slut=None, **val):
    """Blocks between two lanes, from o metres behind the quay and on inland."""
    n = -70. if side == VAST else 20.
    while min(side*FYRIS.near(*rutnat(e,n))[0] for e in (e0,(e0+e1)/2,e1))-BREDD < o or rutnat(e0,n)[1] > 0 > side:
        n += side*.2
    while True:
        a = n if side == VAST else n-djup
        x, d = rutnat((e0+e1)/2,a+djup)
        if (side == VAST and rutnat(e0,a+djup)[1] > (slut or NEAR+.7)) or (side == OST and rutnat(e1,n)[1] < -53.):
            break
        kvarter(e0,a,e1-e0,djup,vaningar,**val)
        n += side*(djup+gata)
        val.pop('bort',None)


# --- The cathedral -----------------------------------------------------------------------------

def spets(w, z0, z1, rise, n=5):
    """The outline of a pointed opening, from its lower left corner."""
    a = [(w/2*(1-(i/n)**1.8),z1-rise+rise*i/n) for i in range(n)]
    return [(-w/2,z0),(w/2,z0)]+a+[(0,z1)]+[(-u,h) for u,h in a[::-1]]


def spetsfonster(f, u, y, z0, z1, w, rise, glas='smoke', ram='Kalksten', b=.4, poster=1):
    """A pointed window in real metres with mullions and a ring in its head."""
    f.face([(u+a,y-.12,h) for a,h in spets(w+2*b,z0-b,z1+1.3*b,rise+b)],ram)
    f.face([(u+a,y-.24,h) for a,h in spets(w,z0,z1,rise)],glas)
    for i in range(poster):
        c, g = u-w/2+(i+1)*w/(poster+1), .13
        f.face([(c-g,y-.36,z0),(c+g,y-.36,z0),(c+g,y-.36,z1-rise),(c-g,y-.36,z1-rise)],ram)
    if poster:
        r, n = .27*w, 10
        for i in range(n):
            a, e = 2*pi*i/n, 2*pi*(i+1)/n
            f.face([(u+k*cos(t),y-.36,z1-.62*rise+k*sin(t)) for k,t in ((r-.13,a),(r+.13,a),(r+.13,e),(r-.13,e))],ram)


def strava(f, u, y, ut, h, w=1.5, steg=2):
    """A stepped buttress that stands ut metres out from a wall."""
    for i in range(steg):
        a, b = ut*(1-i/steg), h*(i+1)/steg
        f.block(u,y-a/2,b/2-.6,w-.1*i,a,b+1.2,'Domtegel')
        polygon(Plot(f,u,y,0.,pi/2),[(-a-.15,b),(0.,b),(0.,b+.75*a/steg+.7)],-w/2-.1,w+.2,'Kalksten')


group('10  •  Domkyrkan')
KS = .0845
kyrka = city_parts()
bort = -sin(AXEL), cos(AXEL)
K = Plot(kyrka,.6-59.5*KS*bort[0],.2-59.5*KS*bort[1],KULLE,AXEL,KS)       # real metres: u to the north, v from the choir
plots.reserve(.6,.2,5.2,11.4,AXEL,fixed=True)
TT, TL, KA, KT = 'Domtegel', 'Domtegel ljus', 'Kalksten', 'Koppartak'

# The ambulatory with its five chapels, then the high choir and its heavy buttresses.
lathe(K,0,23,[(-3,14.),(13.4,14.),(13.4,14.5),(14.,14.5),(19.5,7.4)],TT,20)
lathe(K,0,23,[(13.9,14.6),(14.3,14.6),(19.6,7.3)],KT,20)
for k in range(-2,3):
    a = radians(38.*k)
    r, R, h = (5.6,17.6,13.) if k == 0 else (4.3,16.4,11.6)
    c = Plot(K,R*sin(a),23.-R*cos(a),0.,a)
    lathe(c,0,0,[(-3,r),(1.,r),(1.,r-.25),(h,r-.25)],TT,8,pi/8)
    lathe(c,0,0,[(h-.5,r+.05),(h,r+.35),(h+.4,r+.35)],KA,8,pi/8)
    lathe(c,0,0,[(h+.4,r+.3),(h+6.6,.15)],KT,8,pi/8)
    lathe(c,0,0,[(h+6.4,.25),(h+8.,.05)],'Guld',6)
    for j in range(-1,2):
        f = Plot(c,0,0,0,j*pi/4)
        if f.faces():
            spetsfonster(f,0,-(r-.25)*cos(pi/8),3.2,h-1.6,1.7,1.7,'amber')
    for j in range(8):
        f = Plot(c,0,0,0,(j+.5)*pi/4)
        if f.faces():
            f.block(0,-r-.1,h/2-1.6,1.,1.1,h+1.2,TT)
K.block(0,31.5,5.4,28.,17.4,16.8,TT)
lathe(K,0,23,[(0,7.2),(28.6,7.2)],TT,10,pi/10)
lathe(K,0,23,[(28.2,7.5),(28.6,7.9),(29.2,7.9)],KA,10,pi/10)
lathe(K,0,23,[(29.2,7.9),(43.,.2)],KT,10,pi/10)
K.block(0,64.5,14.3,14.4,83.,28.6,TT)
for j in range(-2,3):
    f = Plot(K,0,23,0,j*pi/5)
    if f.faces():
        spetsfonster(f,0,-7.2*cos(pi/10),18.6,27.4,1.9,2.,'amber')
    f = Plot(K,0,23,0,(j+.5)*pi/5)
    if f.faces():
        f.block(0,-8.6,19.,1.5,3.4,12.,TT)
        polygon(Plot(f,0,-8.6,0.,pi/2),[(-1.8,25.),(1.7,25.),(1.7,28.)],-.85,1.7,KA)
for s in (-1,1):
    K.face([(s*14.4,40.,13.8),(s*14.4,22.8,13.8),(s*7.,22.8,19.6),(s*7.,40.,19.6)][::s],KT)
    K.block(s*14.1,31.5,13.6,.9,17.6,.6,KA)
    f = Plot(K,0,0,0,s*pi/2)
    if f.faces():
        for v in (25.4,31.5,37.):
            spetsfonster(f,s*v,-7.2,20.6,27.4,1.9,2.,'amber')
            spetsfonster(f,s*v,-14.,4.4,11.8,2.2,2.,'amber')
        for v in (28.4,34.4):
            strava(f,s*v,-14.,2.,13.)
            f.block(s*v,-8.6,19.,1.5,3.4,12.,TT)
            polygon(Plot(f,s*v,-8.6,0.,pi/2),[(-1.8,25.),(1.7,25.),(1.7,28.)],-.85,1.7,KA)
# The main roof, with its copper angel over the choir.
for s in (-1,1):
    K.face([(s*8.,112.,28.8),(s*8.,23.,28.8),(0,23.,43.),(0,112.,43.)][::s],KT)
    K.block(s*7.5,67.,28.5,.9,88.,.6,KA)
    for v in (30.,62.,71.,80.,89.,98.):
        f = Plot(K,s*5.2,v,33.7,s*pi/2)
        if f.faces():
            polygon(f,[(-.8,0.),(.8,0.),(0,2.4)],-1.2,2.2,'Domkoppar')
            f.face([(-.42,-1.26,.3),(.42,-1.26,.3),(0,-1.26,1.6)],'smoke')
K.block(0,67.5,43.1,.5,89.,.5,'Domkoppar')
lathe(K,0,23.2,[(42.8,.5),(44.,.3),(46.,.55),(46.8,.25),(47.3,.4),(47.8,.05)],'Guld',8)
# The transept. Its north gable has the rose window over the portal.
K.block(0,47.,14.3,45.,14.,28.6,TT)
for s in (-1,1):
    K.face([(-23.,47+s*7.8,28.6),(23.,47+s*7.8,28.6),(23.,47,42.6),(-23.,47,42.6)][::s],KT)
    K.block(0,47.+s*7.2,28.4,45.,.9,.6,KA)
    f, y = Plot(K,0,47.,0.,s*pi/2), -22.5
    f.face([(-7.4,y,28.6),(7.4,y,28.6),(0,y,44.4)],TT)
    for t in (-1,1):
        f.face([(t*7.9,y-.4,28.2),(t*7.9,y+.6,28.2),(0,y+.6,45.2),(0,y-.4,45.2)][::t],KA)
        f.face([(t*7.9,y-.4,27.4),(t*7.9,y-.4,28.4),(0,y-.4,45.2),(0,y-.4,43.6)][::t],KA)
        strava(f,t*6.7,y,2.4,25.,2.1)
        f.block(t*6.9,y+.2,29.2,2.3,2.3,4.,TT)
        f.block(t*6.9,y+.2,31.4,2.7,2.7,.5,KA)
    if f.faces():
        r, h = 4.1, 21.2
        archivolt(f,0,y-.35,h,r,r,.7,.5,KA,24,0,2*pi)
        f.face([(r*cos(2*pi*i/24),y-.12,h+r*sin(2*pi*i/24)) for i in range(24)],'amber')
        for i in range(12):
            a = pi*i/6
            f.face([(c*cos(a)-e*sin(a),y-.24,h+c*sin(a)+e*cos(a)) for c,e in ((1.,-.12),(r,-.12),(r,.12),(1.,.12))],KA)
        archivolt(f,0,y-.3,h,1.,1.,.25,.2,KA,12,0,2*pi)
        for m,w,z,k,o in ((KA,5.8,12.6,4.6,.15),(TL,4.4,11.2,3.9,.3),(KA,3.4,8.6,2.5,.38),('Trä',2.8,7.4,2.,.46)):
            f.face([(a,y-o,b) for a,b in spets(w,0.,z,k)],m)
        for u,z in ((-2.4,32.8),(0.,34.6),(2.4,32.8)):
            spetsfonster(f,u,y,z,z+4.2,1.,1.2,'smoke',poster=0)
    for v in (-1,1):
        g = Plot(K,s*18.3,47.+v*7.,0.,0. if v < 0 else pi)
        if g.faces():
            spetsfonster(g,0,0.,17.,26.,2.2,2.2,'amber')
            spetsfonster(g,0,0.,5.,12.,2.,2.,'amber')
# The nave: aisles, chapels between the buttresses, and on this side flying buttresses over them.
K.block(0,80.,6.6,28.,52.,14.4,TT)
for s in (-1,1):
    K.block(s*16.3,80.,4.6,5.,51.,10.4,TT)
    K.face([(s*19.,106.,10.),(s*19.,54.,10.),(s*14.,54.,13.2),(s*14.,106.,13.2)][::s],KT)
    K.face([(s*14.4,106.,13.9),(s*14.4,54.,13.9),(s*7.,54.,19.4),(s*7.,106.,19.4)][::s],KT)
    K.block(s*18.8,80.,9.8,.7,52.,.6,KA)
    K.block(s*14.1,80.,13.7,.7,52.,.6,KA)
    f = Plot(K,0,0,0,s*pi/2)
    if f.faces():
        for i in range(7):
            v = 54.+(i+.5)*7.4
            spetsfonster(f,s*v,-18.8,2.6,8.8,3.,2.2,'amber',poster=2)
            spetsfonster(f,s*v,-7.2,20.6,27.4,2.6,2.2,'amber')
    for i in range(8):
        v = 54.+i*7.4
        K.block(s*18.6,v,7.4,3.2,1.3,16.8,TT)
        polygon(Plot(K,s*18.6,v),[(-1.8,15.8),(1.8,15.8),(0.,18.6)],-.75,1.5,KA)
        polygon(Plot(K,0,v,0.,0. if s > 0 else pi),[(7.,23.),(18.4,13.6),(18.4,15.4),(7.,25.4)],-.42,.84,TL)
K.block(0,112.,16.,13.,14.,32.,TT)             # the west front, hidden from here


def torn(s):
    """One of the two west towers with its gablets and copper spire."""
    q, topp = Plot(K,s*13.,112.), 64.
    q.block(0,0,topp/2-1.,14.,14.,topp+2.,TT)
    for side in range(4):
        f = Plot(q,0,0,0,side*pi/2)
        if not f.faces():
            continue
        for t in (-1,1):
            strava(f,t*6.1,-7.,1.6,53.,2.2,3)
        for z in (15.,28.6,42.,topp-.4):
            f.block(0,-7.15,z,14.8,.7,.7,KA)
        for i in range(11):
            f.block((i-5)*1.25,-7.2,topp-1.5,.6,.5,1.1,KA)
        for t in (-1,1):
            spetsfonster(f,t*2.3,-7.,4.,13.,1.7,2.,TL,poster=0)
            spetsfonster(f,t*2.3,-7.,18.,26.6,1.6,2.,'smoke',poster=0)
            spetsfonster(f,t*2.3,-7.,31.,40.,1.7,2.1,'smoke',poster=0)
            spetsfonster(f,t*2.4,-7.,44.6,60.,2.3,3.,'smoke')
            for z in range(7):
                f.block(t*2.4,-7.3,46.+1.6*z,2.2,.3,.35,TL)
        polygon(f,[(-6.,topp),(6.,topp),(0,topp+13.4)],-7.2,1.,TT)
        for t in (-1,1):
            f.face([(t*6.5,-7.6,topp-.5),(t*6.5,-5.9,topp-.5),(0,-5.9,topp+14.4),(0,-7.6,topp+14.4)][::t],KA)
            f.face([(t*6.5,-7.6,topp-1.3),(t*6.5,-7.6,topp-.3),(0,-7.6,topp+14.5),(0,-7.6,topp+12.8)][::t],KA)
        z = topp+4.6
        if side == 0 or s > 0:                  # three dials in all
            archivolt(f,0,-7.5,z,2.1,2.1,.45,.5,'Guld',18,0,2*pi)
            f.face([(2.1*cos(pi*i/9),-7.35,z+2.1*sin(pi*i/9)) for i in range(18)],'opal')
            for a,l in ((1.9,1.6),(.5,1.1)):
                f.face([(c*cos(a)-e*sin(a),-7.45,z+c*sin(a)+e*cos(a)) for c,e in ((-.3,-.12),(l,-.1),(l,.1),(-.3,.12))],'Järn')
        else:
            spetsfonster(f,0,-7.2,z-2.4,z+3.,1.8,1.8,'smoke')
    for i in range(4):
        a = pi/4+i*pi/2
        q.block(9.2*cos(a),9.2*sin(a),topp+.9,2.,2.,2.6,TT)
        q.block(9.2*cos(a),9.2*sin(a),topp+2.4,2.5,2.5,.5,KA)
    rings(q,[[(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)] for r,z in ((7.4,topp),(7.4,topp+.5),(3.,topp+14.))],'Domkoppar')
    lathe(q,0,0,[(topp,6.7),(topp+9.,5.5),(110.,.5)],'Domkoppar',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        q.tube((6.7*cos(a),6.7*sin(a),topp),(.55*cos(a),.55*sin(a),110.),.26,KT,.12,4)
    for z in (81.,92.):
        r = 5.5*(110.-z)/(110.-topp-9.)
        for i in range(4):
            f = Plot(q,0,0,0,i*pi/2+pi/4*(z > 90))
            if f.faces():
                polygon(f,[(-.7,z),(.7,z),(.7,z+1.6),(0,z+3.4),(-.7,z+1.6)],-r-.1,1.4,KT)
    lathe(q,0,0,[(109.5,.55),(110.2,1.15),(111.1,1.45),(112.,1.15),(112.7,.5),(113.8,.4),(114.4,.85),(115.,.4),(118.7,.06)],'Guld',8)


for s in (-1,1):
    torn(s)
q = Plot(K,0,47.)                               # the turret over the crossing
lathe(q,0,0,[(40.,2.7),(49.,2.5),(49.,3.),(50.,3.)],'Domkoppar',8,pi/8)
for i in range(8):
    f = Plot(q,0,0,0,i*pi/4)
    if f.faces():
        spetsfonster(f,0,-2.32,44.,48.4,.9,.9,'smoke',KT,.2,0)
        polygon(f,[(-1.1,50.),(1.1,50.),(0,53.6)],-2.9,.5,KT)
lathe(q,0,0,[(50.,2.6),(54.5,1.8),(70.,.22)],'Domkoppar',8,pi/8)
lathe(q,0,0,[(69.6,.3),(70.4,.7),(71.2,.3),(73.4,.05)],'Guld',8)
kyrka.draw('Uppsala domkyrka',0,0,0)
PLAN = [((25.,-9.),(46.,-3.),(46.,39.),(24.5,39.)),((24.5,55.),(47.,55.),(52.,112.),(27.,112.))]
for lawn in PLAN:                                # both sides of the path to the north portal
    matta([K.point(u,v)[:2] for u,v in lawn])

# --- The mill and the west bank --------------------------------------------------------------------

group('11  •  Kvarnen och Fjärdingen')
b = city_parts()
x, d, t = ut(VAST,-.7,.45)
plots.reserve(x,d,4.2,2.4,t,fixed=True)
q, h = hus(b,x,d,.12,t,4.1,2.1,3,vagg='Kvarnputs',plat='Plåt svart',hojd=.54,fack=.6,resning=1.15,skorstenar=2)
q.block(0,0,-1.,4.2,2.2,1.84,'Granit')
for u in (-.95,.95):                           # the tail races
    q.face([(u+.42*cos(a),-1.112,-.72+.42*sin(a)) for a in [pi*i/8 for i in range(9)]]+[(u-.42,-1.112,-1.1),(u+.42,-1.112,-1.1)],'reveal')
    archivolt(q,u,-1.16,-.72,.42,.42,.12,.08,'Granit ljus',10)
for u,m in ((-1.76,'8c3a34'),(1.76,'35557a')):     # banners of the county museum
    q.block(u,-1.12,1.2,.2,.02,1.,m)
f = Plot(q,0,0,0,pi/2 if q.faces(pi/2) else -pi/2)
f.block(0,-2.2,h+.72,.1,.5,.08,'Trä')              # the hoist in the gable
fonster(f,0,-2.05,h+.14,.34,.44,'smoke')
b.draw('Akademikvarnen',0,0,0)

b = city_parts()
x, d = -5.5,-7.5
plots.reserve(x,d,3.2,2.4,GATA,fixed=True)
q, h = hus(b,x,d,maa(x,d),GATA,3.,1.9,3,vagg='Puts rost',list_='Snickeri',plat='Plåt svart',tak='valm',hojd=.46,resning=.6,skorstenar=2)
q.block(.2,-1.02,1.34,.84,.5,3.3,'Puts rost')
for z in (.5,1.1,1.7,2.3):
    fonster(q,.2,-1.27,z,.26,.32,lott.choice(rutor),'Snickeri')
q.block(.2,-1.02,2.98,.94,.6,.08,'Snickeri')
lathe(q,.2,-.96,[(3.,.56),(3.06,.58),(3.3,.5),(3.46,.32),(3.54,.15),(3.72,.12),(3.76,.17),(3.92,.02)],'Plåt grön',12)
b.draw('Domtrapphuset',0,0,0)
b = city_parts()                                 # the steps up to the cathedral, between low walls
q = Plot(b,-3.1,-10.7,0.,-.12)
n, topp = 12, maa(-2.7,-6.4)+.1
for i in range(n):
    q.block(0,i*.34,(i+1)*topp/n/2-.2,1.5,.36,(i+1)*topp/n+.4,'Granit ljus')
for s_ in (-.86,.86):
    polygon(Plot(q,s_,0.,0.,pi/2),[(-.1,-.3),(4.2,-.3),(4.2,topp+.2),(3.9,topp+.2),(.1,.24),(-.1,.24)],-.09,.18,'Granit')
    q.block(s_,-.12,.2,.28,.28,.6,'Granit ljus')
    q.block(s_,4.1,topp+.1,.28,.28,.6,'Granit ljus')
b.draw('Domtrappan',0,0,0)
plots.reserve(-3.,-8.2,1.7,4.6,-.1,fixed=True)

b = city_parts()
x, d, t = ut(VAST,6.4,3.3)
plots.reserve(x,d,4.8,2.7,t,fixed=True)
q, h = hus(b,x,d,maa(x,d),t,4.6,2.3,1,vagg='Tegel',plat='Plåt svart',hojd=.86,resning=.8,skorstenar=0,fack=.62)
q.block(0,-1.11,.72,1.3,.3,1.9,'Tegel')
sadeltak(Plot(q,0,-.56,0,pi/2),1.4,1.3,1.67,.48,'Plåt svart','Tegel')
q.face([(.36*cos(a),-1.274,.86+.36*sin(a)) for a in [pi*i/10 for i in range(11)]]+[(-.36,-1.274,.12),(.36,-1.274,.12)],'honey')
archivolt(q,0,-1.29,.86,.36,.36,.1,.05,'Kalksten',12)
q.block(0,0,h+.86,1.6,.42,.26,'smoke')
q.block(0,0,h+1.01,1.8,.62,.05,'Plåt svart')
b.draw('Saluhallen',0,0,0)

# Open ground: Odinslund, the square round the cathedral, S:t Eriks torg and the park of the university.
for x,d,w,l,t in ((-6.6,4.6,7.6,16.,GATA),(2.8,-6.6,11.,6.4,-.42),(5.4,-1.2,5.,8.,AXEL),(6.9,8.6,5.6,4.2,AXEL),(12.4,11.4,9.,9.4,GATA)):
    plots.reserve(x,d,w,l,t,fixed=True)
for x0,x1,o,n in ((-46.,-17.2,2.5,(3,3,4)),(-13.2,-8.4,4.6,(3,)),(9.6,12.6,2.6,(2,3)),(17.2,46.,2.5,(2,3,3))):
    pts = [ut(VAST,x,o) for x in steps(x0,x1,6.)]
    for (x,d,_),(u,v,_) in zip(pts,pts[1:]):
        rad(x,d,atan2(v-d,u-x),hypot(u-x,v-d),n,2.2,butik=.75)
for e0,e1 in ((-19.4,-12.6),(-28.,-20.8),(-36.6,-29.4),(-45.2,-38.),(9.8,18.4),(21.,28.6),(30.,37.6),(39.,46.6)):
    kolumn(VAST,e0,e1,(2,3,3),6.6,detalj=1)

group('12  •  Östra Ågatan')
for e0,e1 in ((-29.,-22.),(-20.6,-13.9),(-12.,-4.2),(-2.1,6.3),(7.7,16.6),(19.4,27.2),(28.6,36.4)):
    kolumn(OST,e0,e1,(2,3,3),6.6,bort=(2,),vaggar=VAGGAR+('Panel röd','Panel gul'))

# --- Bridges -----------------------------------------------------------------------------------------

group('13  •  Broar')


def bro(p, x):
    """Axes of a bridge: u across the river to the cathedral side, v downstream. The upstream face is the front."""
    a, d, h = FYRIS.at(vid(VAST,x))
    return Plot(p,a,d,0.,h-pi/2)


def lykta(p, x, d, z, h=1.25, watt=0., r=.07, m='iron'):
    """A street lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.09*h,.042,m,.028,8)
    p.vertical(x,d,z+.09*h,z+.88*h,.019,m,.013,6)
    lathe(p,x,d,[(z+.86*h,.35*r),(z+.89*h,.85*r),(z+.89*h+1.15*r,r),(z+.89*h+1.9*r,.75*r)],'opal',8)
    lathe(p,x,d,[(z+.89*h+1.9*r,1.1*r),(z+.89*h+2.5*r,.3*r)],m,8)
    if watt:
        X, D, Z = p.point(x,d-.02,z+.84*h) if isinstance(p,Plot) else (x,d-.02,z+.84*h)
        glows.append(((X,D,Z),watt,.1))


def racke(p, pts, h=.3, tat=.24, m='Järn'):
    """An iron railing through (x, d, z) points."""
    for (x,y,z),(X,Y,Z) in zip(pts,pts[1:]):
        n = hypot(X-x,Y-y)
        for k,r in ((1.,.014),(.18,.009)):
            p.tube((x,y,z+k*h),(X,Y,Z+k*h),r,m,n=4)
        for i in range(max(1,round(n/tat))):
            t = i/max(1,round(n/tat))
            p.block(lerp(x,X,t),lerp(y,Y,t),lerp(z,Z,t)+h/2,.012,.012,h,m)


b = city_parts()
dom = bro(b,DOMBRON)


def krok(u):
    return .06+.62*max(0.,1-(u/5.4)**2)


def under(u):
    return -.95+1.2*sqrt(max(0.,1-(u/2.9)**2)) if abs(u) < 2.9 else -1.6


w, us = 1.5, steps(-5.4,5.4,.3)
for a,c in zip(us,us[1:]):
    for s in (-1,1):
        for m,v in (('Granit ljus',[(a,s*w/2,under(a)),(c,s*w/2,under(c)),(c,s*w/2,krok(c)+.24),(a,s*w/2,krok(a)+.24)]),
                    ('Granit ljus',[(c,s*(w/2-.14),krok(c)),(a,s*(w/2-.14),krok(a)),(a,s*(w/2-.14),krok(a)+.24),(c,s*(w/2-.14),krok(c)+.24)]),
                    ('Kalksten',[(a,s*w/2,krok(a)+.24),(c,s*w/2,krok(c)+.24),(c,s*(w/2-.14),krok(c)+.24),(a,s*(w/2-.14),krok(a)+.24)])):
            dom.face(v if s < 0 else v[::-1],m)
    dom.face([(a,-w/2+.14,krok(a)),(c,-w/2+.14,krok(c)),(c,w/2-.14,krok(c)),(a,w/2-.14,krok(a))],'Gatsten')
    dom.face([(a,w/2,under(a)),(c,w/2,under(c)),(c,-w/2,under(c)),(a,-w/2,under(a))],'Granit mörk')
for i in range(17):                              # the voussoirs
    t = pi*(i+.5)/17
    dom.face([(k*cos(a),-w/2-.02,-.95+k/2.9*1.2*sin(a)) for k,a in
              ((2.92,t-.08),(3.35,t-.08),(3.35,t+.08),(2.92,t+.08))],'Granit')
for u in (-5.3,5.3):
    for s in (-1,1):
        dom.block(u,s*(w/2-.07),.3,.3,.26,.72,'Granit ljus')
        dom.block(u,s*(w/2-.07),.68,.36,.32,.06,'Granit')
for u in (-2.6,2.6):
    lykta(dom,u,w/2-.07,krok(u)+.24,1.05,30.)
b.draw('Dombron',0,0,0)

b = city_parts()
broar = {}
for x,w in ((NYBRON,2.7),(OLOFSBRON,2.2)):
    q = broar[x] = bro(b,x)
    l = 2*BREDD+2.4
    q.block(0,0,-.09,l,w,.3,'Granit ljus')
    q.block(0,0,.07,l,w-.8,.05,'Asfalt')
    for u in (-1.3,1.3):
        q.block(u,0,-1.,.36,w-.3,1.6,'Granit')
    for s in (-1,1):
        v = s*(w/2-.06)
        racke(q,[(-l/2,v,.06),(l/2,v,.06)],.32,.2)
        for i in range(5):
            u = (i-2)*1.7
            q.block(u,v+s*.1,.26,.8,.14,.14,'Trä')
            for k in range(7):
                q.block(u-.33+.11*k,v+s*.1+.03*(-1)**k,.37,.1,.12,.1,('d8587a','f1eadb','7f9a4d','c94f5f')[(k+i)%4])
    for u in (-3.2,3.2):
        lykta(q,u,w/2-.1,.06,1.35,34.)
        lykta(q,u,-w/2+.1,.06,1.35)
b.draw('Nybron och S:t Olofsbron',0,0,0)

# --- The town beyond --------------------------------------------------------------------------------

group('30  •  Staden bortom')
SLOTT, CAROLINA, UNIVERSITET, TREFALD = (-7.9,41.), (-3.5,30.), (11.7,20.), (-6.9,10.2)
town.hill(-8.2,44.,6.6,3.1,7.)                   # Kasåsen
town.hill(-20.,56.,11.,1.4,9.)
town.hill(-2.6,34.,4.4,.9,5.)


def slott():
    """The castle: a long pink wing between two round towers. Tenths of real metres."""
    b = city_parts()
    q = Plot(b)
    L, l, h = 8.6, 1.6, 2.4
    q.block(0,0,h/2-.6,L,l,h+1.2,'Slottsputs')
    q.block(0,-.06,-.5,L+.5,l+.4,1.1,'Fältsten')
    for j in range(3):
        for i in range(20):
            fonster(q,-L/2+.55+i*.395,-l/2,.36+j*.66,.18,.38,lott.choice(rutor),'Lista',0)
    q.block(0,-l/2-.02,h-.04,L,.12,.12,'Lista')
    rings(q,[[(-u,-v,z),(u,-v,z),(u,v,z),(-u,v,z)] for u,v,z in ((L/2,l/2+.1,h),(L/2-.2,.06,h+.95))],'Plåt svart')
    for i in range(6):
        q.block(-3.3+1.32*i,.1,h+.92,.2,.3,.5,'Slottsputs')
    for s in (-1,1):
        lathe(q,s*L/2,-.15,[(-1.2,1.16),(.3,1.1),(3.1,1.06)],'Slottsputs',20)
        lathe(q,s*L/2,-.15,[(3.04,1.12),(3.16,1.14)],'Lista',20)
        lathe(q,s*L/2,-.15,[(3.16,1.18),(3.5,1.1),(3.95,.72),(4.15,.38),(4.25,.26),(4.7,.24),(4.8,.32),(5.1,.02)],'Plåt grön',20)
        for j in range(4):
            for i in range(20):
                f = Plot(q,s*L/2,-.15,0.,i*pi/10)
                if i%2 == 0 and f.faces():
                    fonster(f,0.,-1.09,.4+j*.68,.17,.36,lott.choice(rutor),'Lista',0)
    return b


def bibliotek():
    """Carolina Rediviva: fifteen bays, a portico of four columns and a balcony on it."""
    b = city_parts()
    q = Plot(b)
    L, l, h = 6.4, 2., 2.1
    q.block(0,0,h/2-.5,L,l,h+1.,'Biblioteksputs')
    for i in range(15):
        u = (i+.5)*L/15-L/2
        for z,k in ((.16,.42),(.72,.5),(1.34,.44),(1.87,.12)):
            fonster(q,u,-l/2,z,.19,k,lott.choice(rutor),'Lista',0)
    q.block(0,-l/2-.03,h-.04,L+.1,.14,.12,'Lista')
    q.block(0,-l/2-.03,.62,L+.04,.08,.06,'Lista')
    valmtak(q,L,l,h,.5,'Plåt grå')
    q.block(0,-l/2-.3,.64,1.9,.62,.1,'Lista')
    q.block(0,-l/2-.6,.76,1.9,.03,.16,'Järn')
    for i in range(4):
        q.vertical(-.78+.52*i,-l/2-.5,-.3,.6,.065,'Lista',.055,8)
    q.block(0,-l/2-.4,-.16,2.6,1.2,.3,'Granit ljus')
    return b


def universitet():
    """The university's main building."""
    b = city_parts()
    q = Plot(b)
    L, l, h = 7.4, 2.6, 2.1
    q.block(0,0,h/2-.5,L,l,h+1.,'Puts gul')
    q.block(0,0,.0,L+.08,l+.08,.6,'Kalksten')
    q.block(0,-l/2,1.2,2.7,.7,3.2,'Puts gul')
    for i in range(17):
        u = (i+.5)*L/17-L/2
        for z,k in ((.36,.5),(1.16,.6)):
            if abs(u) > 1.4:
                fonster(q,u,-l/2,z,.21,k,lott.choice(rutor),'Lista',0)
    for s in (-1,0,1):
        for z,k,m in ((.05,.72,'honey'),(1.1,1.,'amber')):
            q.face([(s*.78+a,-l/2-.36,c) for a,c in [(-.24,z),(.24,z)]+[(.24*cos(pi*i/8),z+k-.24+.24*sin(pi*i/8)) for i in range(9)]],m)
            archivolt(q,s*.78,-l/2-.38,z+k-.24,.24,.24,.07,.05,'Lista',8)
    q.block(0,-l/2-.03,h-.04,L+.1,.14,.12,'Lista')
    valmtak(q,L,l,h,.42,'Plåt grå')
    q.block(0,-l/2,2.82,2.84,.84,.14,'Lista')
    for s in (-1.1,-.4,.4,1.1):
        q.vertical(s,-l/2-.2,2.89,3.2,.06,'Kalksten',.04,6)
    lathe(q,0,0,[(2.4,1.2),(2.86,1.2),(3.2,1.),(3.5,.52),(3.56,.2),(3.8,.18),(3.95,.02)],'Plåt grön',18)
    return b


def bondkyrka():
    """Trefaldighet: grey stone below, brick above, and a massive tower."""
    b = city_parts()
    q = Plot(b)
    for x,w,l,h in ((0.,1.7,4.,1.3),(0.,3.2,1.5,1.2)):
        q.block(x,.3,h*.3,w,l,h*.6+.4,'Fältsten')
        q.block(x,.3,h*.8,w-.02,l-.02,h*.4,'Tegel')
    sadeltak(Plot(q,0.,.3,0.,pi/2),4.,1.7,1.3,1.05,'Plåt svart','Tegel')
    sadeltak(Plot(q,0.,.3),3.2,1.5,1.2,.9,'Plåt svart','Tegel')
    q.block(0,-2.2,1.05,1.8,1.8,2.5,'Fältsten')
    q.block(0,-2.2,2.6,1.76,1.76,.9,'Tegel')
    rings(q,[[(-r,-2.2-r,z),(r,-2.2-r,z),(r,-2.2+r,z),(-r,-2.2+r,z)] for r,z in ((1.,3.),(.98,3.08),(.62,3.6),(.54,3.9),(.03,5.2))],'Plåt svart')
    for side in range(4):
        f = Plot(q,0,-2.2,0,side*pi/2)
        for u in (-.32,.32):
            f.face([(u+a,-.91,z) for a,z in spets(.24,2.3,2.86,.2)],'smoke')
    for s in (-1,1):
        f = Plot(q,0,.3,0,s*pi/2)
        for u in (-1.5,1.5):
            f.face([(u+a,-.87,z) for a,z in spets(.26,.3,1.1,.2)],'amber')
    return b


town.put(slott(),*SLOTT,-.2,flood=.22,scale=.56,haze=.13)
town.put(bibliotek(),*CAROLINA,GATA,flood=.14,scale=.62,haze=.08)
town.put(universitet(),*UNIVERSITET,GATA,flood=.12,scale=.8,haze=.05)
town.put(bondkyrka(),*TREFALD,AXEL+pi,flood=.12,scale=.7,haze=0.)
town.reserve(-3.5,21.5,5.6,14.,GATA)              # the open slope below the library
town.reserve(-8.2,37.6,6.6,4.6,-.2)                # and the one below the castle
town.reserve(11.6,15.6,5.6,6.,GATA)               # the lawn in front of the university
town.put(bd.chimney(3.4),*town.spot(12.4,.447))
for k in range(5):
    town.put(bd.skyscraper(2.4,.8,.8,style='slab'),*town.spot(14.6+.85*k,.446+.003*(k%2)),.3)
town.put(bd.skyscraper(2.2,2.6,.9,style='slab'),*town.spot(-18.6,.448),.2)
town.put(bd.skyscraper(1.7,1.8,.9,style='slab'),*town.spot(-16.2,.45),.1)
town.put(bd.chimney(3.2,steam=1.4),*town.spot(-20.2,.447))
kvar = Random(1702)
VIK = 2.3                        # the bay of Ekoln ends behind the south tower


def trakt(x, d):
    """Kinds of blocks: parks round the castle and the library, then town houses, then villas among trees."""
    if ((x+8.2)/6.6)**2+((d-40.)/9.)**2 < 1 or (-8. < x < 3.4 and d < 27.) or (d < 21 and 7.6 < x < 17.):
        return 'park'
    if d > 74 and -5. < x*lens.scale(d) < VIK:      # low gardens in front of the bay
        return 'field' if d > 86 else 'villas'
    if kvar.random() < .16:
        return 'park'
    if d < 44:
        return 'quarter'
    return kvar.choices(('quarter','villas','estate'),(.4,.5,.1) if x < 4 else (.5,.3,.2))[0]


town.fill(kinds=trakt,walls=('efe0c0','e6c98c','e0b8a4','f0ebe0','d9b06e','cfcac0','b98a68'),
          roofs=('4c4e54','8e4a3a','55585f','9a5f49','83888f','4c4e54','7d4437'),
          trees=('4f7038','64863f','7b9a4a','587c42','42613a'),
          roof=('gable','hip','gable','mansard'),rise=.34,leafy=1.7,lit=.3,lamps=4)

# Gustavianum beside the west front, with the sundial on its dome.
b = city_parts()
q, h = hus(b,6.9,8.6,KULLE,AXEL,4.4,1.7,2,vagg='Museiputs',plat='Plåt svart',tak='valm',hojd=.62,resning=.7,skorstenar=0,fack=.5)
q.block(0,0,h+.62,1.2,1.2,1.1,'Museiputs')
for side in range(4):
    f = Plot(q,0,0,0,side*pi/2)
    for u in (-.32,0.,.32):
        fonster(f,u,-.6,h+.72,.18,.34,'honey','Lista',1)
q.block(0,0,h+1.17,1.34,1.34,.08,'Lista')
lathe(q,0,0,[(h+1.2,.68),(h+1.34,.7),(h+1.6,.62),(h+1.84,.4),(h+1.94,.17),(h+2.1,.15),(h+2.14,.2),(h+2.2,.08)],'Plåt grön',16)
ball(xyz(*q.point(0,0,h+2.34)),(.15,.15,.15),'Guld')
b.draw('Gustavianum',0,0,0)

# --- Trees -----------------------------------------------------------------------------------------

group('17  •  Lindar och björkar')
surface('Näver','e9e5da',.7,texture=('6f6a63',(3.,3.,9.),.01))
kronor = Batch([foliage('Löv '+h,h) for h in
                ('365a2e','4a7630','638f3b','82a548','9cb957','5a823c','8aae4d','b0c766','4e6c33','728f42')])
kvistar, ved = city_parts(), Random(1923)
LIND, BJORK, LONN = (0,1,2,3), (5,6,3,7), (8,9,2,6)


def tofs(p, r, h, savy, n, blad=.85):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+ved.uniform(-.4,.4), ved.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-blad)
        mid, t = base.lerp(tip,.52)+up*.1*h*blad, side*r*blad*ved.uniform(.2,.33)
        kronor.face([base,mid-t,tip,mid+t],ved.choice(savy[1:] if u > .15 else savy[:2]))
        for _ in range(3):
            q = p.lerp(tip,ved.uniform(.35,1.05))
            e = q+(out*.3+side*ved.choice((-.42,.42))+up*ved.uniform(-.3,.24))*r*blad
            w = (e-q).cross(up).normalized()*r*blad*ved.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blad
            kronor.face([q,m-w,e,m+w],ved.choice(savy[1:] if u > -.1 else savy[:2]))


def lind(x, d, h, savy=LIND, vidd=1., kvist=20, n=10, z=None):
    """A lime or maple: a short stem and a full, domed crown."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronor,kvistar)
    kvistar.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(kvist):
        t, a = (j+.5)/kvist, 2.4*j+ved.uniform(-.2,.2)
        w = vidd*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            kvistar.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*ved.uniform(.17,.21)*(18/kvist)**.36
        tofs(xyz(*c),k*vidd,k,savy,n)
    span.finish()


def bjork(x, d, h, z=None):
    """A silver birch: a white stem and a slender crown with hanging twigs."""
    z = maa(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronor,kvistar)
    a, k = ved.uniform(0,6.3), ved.uniform(.01,.04)*h
    def stam(t):
        return x+k*sin(3.*t)*cos(a), d+k*sin(3.*t)*sin(a), z+h*t
    for i in range(5):
        kvistar.tube(stam(.19*i-.01),stam(.19*(i+1)),.021*h*(1-.17*i),'Näver',.021*h*(.83-.17*i),6)
    for j in range(20):
        t, b = (j+.5)/20, 2.4*j+ved.uniform(-.2,.2)
        w = h*.2*sin(pi*(.16+.76*t))**.8*(1.12-.4*t)*ved.uniform(.8,1.1)
        X, D, _ = stam(.3+.6*t)
        c = X+w*cos(b), D+w*sin(b), z+h*(.36+.58*t)
        if j%2 == 0:
            kvistar.tube(stam(.22+.62*t),c,.007*h,'Näver',.003*h,3)
        tofs(xyz(*c),h*.1,h*.075,BJORK,6)
        for i in range(2):
            v = b+ved.uniform(-1.1,1.1)
            q = xyz(c[0]+.06*h*cos(v),c[1]+.06*h*sin(v),c[2]-.01*h)
            out, side = xyz(cos(v),sin(v),0), xyz(-sin(v),cos(v),0)
            for _ in range(ved.randint(3,5)):
                e = q-up*.036*h+out*ved.uniform(-.004,.01)*h
                for s in (-1,1):
                    tip = e+side*s*.022*h-up*.016*h+out*ved.uniform(-.008,.012)*h
                    mid = q.lerp(tip,.55)
                    kronor.face([q,mid-out*.008*h,tip,mid+out*.008*h],ved.choice(BJORK))
                q = e
    span.finish()


def lund():
    """Hand the finished trees over to Blender."""
    global kvistar
    kvistar.draw('Crown clusters • branches',0,0,0)
    kvistar = city_parts()
    kronor.flush('Crown clusters')['breeze'] = .34


def alle(side, xs, o, h, savy=LIND):
    """Trees along a quay, o metres in from the edge."""
    for x in xs:
        a, d, _ = ut(side,x,o)
        lind(a,d,h*ved.uniform(.9,1.1),savy,.95,16,10)


# The park between Trefaldighet and the choir, and behind the cathedral.
for x,d,h in ((-10.2,-.6,2.),(-9.9,2.2,2.2),(-8.,.6,2.3),(-9.,4.6,2.2),(-6.2,-.2,2.2),(-4.9,2.2,2.5),(-3.9,4.6,2.4),(-2.6,6.4,2.5),(-.9,8.,2.4),
              (-3.1,9.4,2.5),(.6,9.8,2.4),(-1.2,11.6,2.3),(2.9,8.8,2.3),(-4.6,.1,2.1)):
    lind(x,d,h,ved.choice((LIND,LIND,LONN)),1.08)
for x,d,h in ((-5.6,5.9,2.5),(-1.6,4.4,2.3),(2.4,11.,2.5)):
    bjork(x,d,h)
lund()
# S:t Eriks torg and the slope below the cathedral.
for x,d,h in ((.9,-8.7,1.7),(2.3,-9.2,1.7),(3.7,-9.8,1.7),(8.3,-8.1,1.8),(9.3,-6.4,1.9),(8.2,-4.5,1.9),(9.2,-2.6,2.),(-1.5,-7.7,1.6)):
    lind(x,d,h,LIND,.98,18,10)
for u,v in ((50.,62.),(52.,76.),(54.,90.),(55.5,104.),(49.,22.),(49.,8.)):
    X, D, _ = K.point(u,v)
    lind(X,D,1.35,LIND,.95,14,9)
alle(VAST,(-13.2,-11.6,-10.,-8.6),1.1,1.6)
alle(VAST,(9.6,11.2,12.7),.95,1.6)
lund()
alle(VAST,steps(-46.,-17.,2.4),.8,1.75)
alle(VAST,steps(17.2,40.,2.4),.8,1.75)
lund()
# Gustavianum, the park of the university and the streets to either side.
for x,d,h in ((4.6,11.9,2.3),(9.9,9.4,2.2),(9.4,6.4,2.1),(10.6,7.6,2.3),(11.2,5.6,2.1),(15.4,5.6,2.2),(16.2,7.4,2.4),(16.9,9.8,2.3),(10.1,12.2,2.3),(17.2,12.,2.3)):
    lind(x,d,h,ved.choice((LIND,LONN)),1.05,18,10)
for x,d,h in ((14.,5.4,2.4),(9.2,3.9,2.3),(7.9,4.6,2.2)):
    bjork(x,d,h)
for x in steps(-36.,-13.,2.9):
    if plots.fits(x,10.8,.7,.7):
        lind(x,10.8+ved.uniform(-.5,.8),ved.uniform(1.9,2.3),ved.choice((LIND,LONN)),1.05,16,10)
for x,d in ((18.4,-20.6),(20.,-22.6),(21.8,-24.),(19.6,-18.8),(23.4,-26.),(22.2,-21.4),(24.6,-23.6),(26.4,-27.4)):
    if plots.fits(x,d,.7,.7):
        lind(x,d,ved.uniform(1.8,2.2),LIND,1.,16,10)
lund()
# The yards, then the promenade of the east bank.
for e,n,w,l in gardar:
    for _ in range(2 if w*l > 5 else 1):
        x, d = rutnat(e+ved.uniform(-.4,.4)*w,n+ved.uniform(-.36,.36)*l)
        if -52 < d < NEAR and abs(x) < lens.reach(d) and plots.fits(x,d,.5,.5):
            (bjork if ved.random() < .25 else lind)(x,d,ved.uniform(1.5,2.1))
lund()
alle(OST,steps(-42.,-16.6,2.5),1.35,1.8)
alle(OST,(-12.4,-10.9,-9.1),1.35,1.7)
alle(OST,(9.4,10.8),1.35,1.7)
alle(OST,steps(17.,34.,2.4),1.35,1.8)
lund()

# --- On the water and on the quays ------------------------------------------------------------------

group('18  •  Båtar, torg och folk')
liv = Random(1829)


def eka(p, x, d, z, turn, m, l=1.25, roddare=False):
    """An open rowing boat, moored or with someone at the oars."""
    q = Plot(p,x,d,z,turn)
    def ring(k, b, h):
        return [(k*l/2*cos(2*pi*i/12),b*.21*l*copysign(abs(sin(2*pi*i/12))**1.3,sin(2*pi*i/12)),h+.05*abs(cos(2*pi*i/12))**4) for i in range(12)]
    rings(q,[ring(.78,.6,-.07),ring(.94,.92,.05),ring(1.,1.,.14),ring(.93,.86,.14),ring(.8,.62,-.01)],m)
    for u in (-.24,.08,.32):
        q.block(u*l,0,.09,.09,.3*l,.02,'Trä')
    if roddare:
        for s in (-1,1):
            q.tube((.02*l,s*.17*l,.15),(-.16*l,s*.62*l,.0),.011,'Trä',n=4)
        q.vertical(-.02*l,0,.08,.3,.055,liv.choice(('c9503f','f1e6d2','3f6a8f')),.07,6)
        q.vertical(-.02*l,0,.3,.4,.03,'ebad87',.04,6)
        q.vertical(-.02*l,0,.38,.43,.045,'49342a',.03,6)


def bank(p, x, d, z, turn):
    q = Plot(p,x,d,z,turn)
    q.block(0,0,.11,.42,.13,.025,'Trä')
    q.block(0,.07,.2,.42,.02,.1,'Trä')
    for u in (-.15,.15):
        q.block(u,0,.05,.03,.13,.1,'Järn')


def runsten(p, x, d, z, turn, h=.5):
    """A rune stone with its red serpent."""
    q = Plot(p,x,d,z,turn)
    polygon(q,[(-.3*h,-.1),(.3*h,-.1),(.36*h,.5*h),(.24*h,.9*h),(-.02*h,h),(-.25*h,.86*h),(-.35*h,.45*h)],-.05,.1,'Granit')
    ring = [(.25*h*cos(a)*(1.08 if sin(a) < 0 else .9),.5*h+.36*h*sin(a)) for a in [pi*i/9 for i in range(19)]]
    for (a,b_),(c,e) in zip(ring,ring[1:]):
        k = .84
        q.face([(a,-.056,b_),(c,-.056,e),(c*k,-.056,.5*h+(e-.5*h)*k),(a*k,-.056,.5*h+(b_-.5*h)*k)][::-1],'a8402f')


def student(p, x, d, z, h=.36):
    """Someone in a white cap."""
    for s in (-1,1):
        p.block(x+s*.028,d,z+.22*h,.035,.045,.44*h,'293445')
    p.vertical(x,d,z+.4*h,z+.8*h,.1*h,liv.choice(('2d3548','f1ece0','b9474a','2d3548','e6c98c')),.13*h,6)
    p.vertical(x,d,z+.8*h,z+.94*h,.06*h,'ebad87',.08*h,6)
    p.vertical(x,d,z+.93*h,z+1.02*h,.09*h,'fbfaf5',.12*h,8)


def flotte(p, x, d, z, turn, k):
    """A home-made raft from the races on the last of April."""
    q = Plot(p,x,d,z,turn)
    for v in (-.26,0.,.26):
        q.tube((-.62,v,.0),(.62,v,.0),.1,'d8dfe2',n=8)
    for i in range(9):
        q.block(-.56+.14*i,0,.11,.12,.78,.03,'Trä')
    if k:                                       # a long ship
        for s in (-1,1):
            q.block(s*.68,0,.24,.1,.06,.34,'b8483a')
            q.block(s*.74,0,.44,.2,.07,.1,'edb850')
        q.vertical(0,0,.12,1.,.02,'Trä',n=6)
        for i in range(5):
            q.block(0,-.32+.16*i,.72,.02,.16,.44,('f4eee0','b8483a')[i%2])
        for u in (-.42,-.2,.24,.46):
            student(q,u,.2*(-1)**round(u*10),.12)
    else:                                       # a small red cottage
        q.block(-.2,0,.3,.44,.42,.36,'Panel röd')
        sadeltak(Plot(q,-.2,0,0),.44,.42,.48,.16,'Plåt svart','Panel röd',.04,.04)
        fonster(q,-.2,-.21,.24,.12,.14,'honey','Lista',1)
        for u,v in ((.2,-.2),(.42,.12),(.24,.22)):
            student(q,u,v,.12)


b = city_parts()
for side,x,o,m,r in ((VAST,4.2,.34,'f1ece0',0),(VAST,5.7,.36,'7d3b2c',0),(VAST,7.2,.34,'34506b',0),(VAST,8.8,.36,'f1ece0',0),(OST,10.,.36,'8a5a3a',0),
                     (OST,8.9,2.3,'f1ece0',1),(VAST,18.6,.36,'2f5a48',0),(VAST,20.2,.36,'f1ece0',0),(OST,17.4,.36,'7d3b2c',0),(OST,19.4,3.,'34506b',1),
                     (OST,-9.6,.36,'2f5a48',0),(OST,-17.2,.36,'f1ece0',0),(OST,-18.8,.36,'7d3b2c',0),(VAST,-19.4,.36,'8a5a3a',0),(OST,-22.4,2.6,'f1ece0',1),
                     (VAST,-26.,.36,'34506b',0),(OST,-28.4,.36,'f1ece0',0)):
    X, D, h = FYRIS.at(vid(side,x),side*(BREDD-o))
    eka(b,X,D,OVAN if x > 4 else NEDAN,h+liv.uniform(-.06,.06)+(pi if r else 0),m,roddare=r)
for x,o,turn,k,z in ((4.9,-.4,.15,1,OVAN),(-1.7,.7,-.2,0,NEDAN+.03)):
    X, D, h = FYRIS.at(vid(OST,x),o)
    flotte(b,X,D,z,h+turn,k)
b.draw('Roddbåtar och flottar',0,0,0)


def parasoll(p, x, d, z, m, h=.62):
    p.vertical(x,d,z,z+h,.014,'Lista',n=5)
    lathe(p,x,d,[(z+.8*h,.4),(z+.83*h,.4),(z+h,.03)],m,8)
    p.vertical(x+.02,d,z,z+.2,.02,'Järn',n=5)
    lathe(p,x+.02,d,[(z+.2,.13),(z+.22,.13)],'Lista',8)
    for k in range(4):
        a = k*pi/2+.5
        p.block(x+.24*cos(a),d+.24*sin(a),z+.07,.09,.09,.14,'Trä')


def stand(p, x, d, z, turn, m):
    """A market stall under a striped awning."""
    q = Plot(p,x,d,z,turn)
    for a in (-.36,.36):
        for c in (-.22,.22):
            q.block(a,c,.27,.025,.025,.54,'Lista')
    q.block(0,-.06,.2,.74,.34,.05,'Trä')
    for i in range(5):
        q.block(-.28+.14*i,-.08,.25,.12,.26,.07,liv.choice(('c9503f','e2ad55','7f9a4d','d8587a','8a5a86')))
        u = -.4+.16*i
        for s,e in ((-1,.46),(1,.46)):
            v = [(u,s*.32,e),(u+.16,s*.32,e),(u+.16,0,.68),(u,0,.68)]
            q.face(v if s < 0 else v[::-1],(m,'f4eee0')[i%2])


def cykel(p, x, d, z, turn, m):
    q = Plot(p,x,d,z,turn)
    for u in (-.13,.13):
        q.tube((u,-.006,.075),(u,.006,.075),.075,'Järn',n=8)
    for a,c in (((-.13,0,.075),(-.02,0,.19)),((-.02,0,.19),(.1,0,.18)),((-.01,0,.07),(.1,0,.18)),((.1,0,.18),(.13,0,.075))):
        q.tube(a,c,.009,m,n=4)
    q.block(-.03,0,.205,.07,.035,.02,'Järn')
    q.block(.1,0,.22,.02,.12,.014,'Järn')


b = city_parts()
for i,(x,o) in enumerate(((.6,1.5),(1.7,1.7),(2.8,1.5),(3.9,1.8),(1.1,2.7),(2.3,2.9),(3.5,2.9),(-4.6,1.6),(-3.4,1.7),(-4.1,2.8))):
    X, D, _ = ut(OST,x,o)
    parasoll(b,X,D,.02,('f4eee0','b8483a','f4eee0','5e7f63')[i%4])
for i,(x,o) in enumerate(((-12.4,2.4),(-11.2,2.2),(-9.9,2.5),(-8.7,2.3),(-11.8,3.4),(-10.4,3.5))):
    X, D, _ = ut(VAST,x,o)
    parasoll(b,X,D,maa(X,D)+.02,('f4eee0','d9a24f','f4eee0')[i%3])
for i,(x,d) in enumerate(((1.6,-10.6),(2.7,-11.),(3.6,-11.5),(4.,-8.6),(1.2,-7.2),(2.4,-7.5),(5.1,-8.9))):
    stand(b,x,d,maa(x,d)+.02,-.42,('b8483a','35557a','5e7f63')[i%3])
for side,x0,n in ((OST,6.1,9),(OST,-2.6,8),(VAST,3.,7),(OST,-15.6,7),(OST,13.,6),(VAST,-7.4,5)):
    for k in range(n):
        X, D, t = ut(side,x0+.2*k,.62)
        cykel(b,X,D,maa(X,D)+.02,t+pi/2+liv.uniform(-.15,.15),liv.choice(('b8483a','35557a','2d3136','e9e6df','5e7f63')))
b.draw('Uteserveringar och cyklar',0,0,0)

b = city_parts()                                 # a round bed on the square, benches and rune stones
X, D = 6.2,-3.1
Z = maa(X,D)
lathe(b,X,D,[(Z-.2,1.),(Z+.12,1.),(Z+.12,.9),(Z+.1,.9)],'Granit ljus',20)
for i in range(70):
    a, k = 2.4*i, .84*sqrt((i+.5)/70)
    b.block(X+k*cos(a),D+k*sin(a),Z+.15,.13,.13,.12,('d8587a','f1eadb','7f9a4d','e2ad55','6f8f45')[(int(k*5)+i%2)%5])
runsten(b,X,D,Z+.1,-.2,.72)
for i in range(6):
    a = i*pi/3+.3
    bank(b,X+1.5*cos(a),D+1.5*sin(a),maa(X+1.5*cos(a),D+1.5*sin(a))+.02,a+pi/2)
for u,v,t in ((33.,60.,-.5),(35.,104.,-.2),(36.,6.,-.4)):
    X, D, _ = K.point(u,v)
    runsten(b,X,D,maa(X,D)+.03,t,.5)
for x,d,t in ((-6.75,.4,pi/2-.23),(-6.6,4.6,pi/2-.23),(-7.5,2.6,-pi/2-.23),(-7.3,6.4,-pi/2-.23),(11.2,10.,.2),(13.6,10.6,-.2)):
    bank(b,x,d,maa(x,d)+.04,t)
b.draw('Torgets rabatt och runstenar',0,0,0)

b = city_parts()                                 # railings, with gaps at the bridges
for side,spans in ((OST,((-46.,-17.4),(-13.,-8.6),(-6.6,7.),(9.,11.4),(15.6,44.))),(VAST,((-46.,-16.6),(-12.9,-7.4),(2.6,13.),(16.6,46.)))):
    for x0,x1 in spans:
        racke(b,[(*ut(side,x,.12)[:2],.07) for x in steps(x0,x1,1.6)],.28,.32 if -14 < x0 < 12 else .55)
b.draw('Kajräcken',0,0,0)


def buss(p, x, d, z, turn, l=2.5, w=.5, m='4c8a4f'):
    """A green town bus."""
    q = Plot(p,x,d,z,turn)
    a, e = l/2, w/2
    def niva(k, c):
        return [(k*u,k*y,c) for u,y in ((-a,-.9*e),(-a+.06,-e),(a-.12,-e),(a,-.8*e),(a,.8*e),(a-.12,e),(-a+.06,e),(-a,.9*e))]
    rings(q,[niva(.98,.09),niva(1.,.14),niva(1.,.3)],m)
    rings(q,[niva(.985,.3),niva(.98,.54)],'smoke')
    rings(q,[niva(1.,.54),niva(.99,.62),niva(.94,.66)],m)
    for s in (-1,1):
        for k in range(8):
            q.block(-a+.24+.28*k,s*(e-.003),.42,.22,.012,.19,'honey' if k%3 else 'amber')
        for u in (-.6*a,.62*a):
            q.tube((u,s*(e-.04),.1),(u,s*(e+.012),.1),.1,'iron',n=10)


b = city_parts()
for x,u,v in ((NYBRON,-1.2,.42),(OLOFSBRON,1.4,-.36)):
    q = broar[x]
    X, D, _ = q.point(u,v)
    buss(b,X,D,.1,q.turn+(0. if v < 0 else pi))
b.draw('Stadsbussar',0,0,0)
for x,u,v,m in ((NYBRON,1.6,-.42,'a63a32'),(NYBRON,2.9,.42,'e9e6df'),(OLOFSBRON,-1.6,.36,'34506b')):
    q = broar[x]
    X, D, _ = q.point(u,v)
    saloon('Bil',X,D,.1,.92,q.turn+(0. if v < 0 else pi),m)
for x,o,m in ((-20.,3.9,'e9e6df'),(-24.6,4.6,'34506b'),(-8.4,4.,'8f959b'),(5.4,4.6,'a63a32'),(17.6,4.,'2d3136'),(22.6,4.6,'c9b48a')):
    X, D, t = ut(OST,x,o)
    saloon('Bil',X,D,.05,.92,t+(0. if o < 4.3 else pi),m)


def fana(x, d, z, h, w=.8):
    """The Swedish flag on a white pole."""
    p = city_parts()
    p.vertical(0,0,0,h,.02,'f3efe6',.013,6)
    lathe(p,0,0,[(h,.03),(h+.05,.03),(h+.07,.005)],'Guld',6)
    p.draw('Flaggstång',x,d,z)
    p, cols, rows, k = city_parts(), 16, 10, .625
    def at(i, j):
        u = i/cols
        return .02+w*u, .05*w*sin(7.*u+.5*j/rows)*u**.6, h-.04-k*w*j/rows-.06*w*u*u
    for i in range(cols):
        for j in range(rows):
            p.face([at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)],'f0c02e' if 5 <= i < 7 or 4 <= j < 6 else '2a62a4')
    p.draw('Svenska flaggan',x,d,z)['breeze'] = 1


fana(-2.6,-10.9,.02,2.3)
fana(4.4,-7.,maa(4.4,-7.),2.2)

r = Random(1477)
klader = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
folk = []
for side,x0,x1,lo,hi,p_ in ((OST,-40.,40.,.7,3.4,.8),(VAST,-40.,-17.5,.6,1.,.6),(VAST,-13.,-7.6,.8,3.8,1.),(VAST,2.6,13.,.8,2.6,.9),(VAST,17.,40.,.6,1.,.6)):
    for x in steps(x0,x1,1.05):
        if r.random() < p_ and not (side == OST and (abs(x+15.6) < 1.2 or abs(x-13.) < 1.2)):
            X, D, _ = ut(side,x+r.uniform(-.4,.4),r.uniform(lo,hi))
            folk.append((X,D,maa(X,D)+.02,r.choice((1,1,2,2,3))))
for u in steps(-4.8,4.8,.8):
    if r.random() < .8:
        folk.append((*dom.point(u,r.uniform(-.4,.4))[:2],krok(u)+.01,r.choice((1,2))))
for x in broar:
    for u in steps(-4.,4.,.9):
        for s in (-1,1):
            if r.random() < .5:
                folk.append((*broar[x].point(u,s*(.78 if x == NYBRON else .72)+s*.2)[:2],.08,r.choice((1,2))))
for _ in range(46):                              # the square below the cathedral and the paths round it
    x, d = r.uniform(-1.6,8.6), r.uniform(-11.,-5.6)
    if plots.fits(x,d,.3,.3) or (0. < x < 5.4 and -11. < d < -6.4):
        folk.append((x,d,maa(x,d)+.02,r.choice((1,2,2,3))))
for v in steps(4.,104.,7.):
    if r.random() < .8:
        x, d, _ = K.point(22.5+r.uniform(-1.,1.),v)
        folk.append((x,d,maa(x,d)+.03,r.choice((1,2,2))))
for x,d,n in ((-6.8,1.2,2),(-7.2,3.6,3),(-6.1,3.9,2),(-7.7,6.,1),(-3.9,-2.6,2),(-4.6,-3.6,2),(-2.9,-5.,2),(6.4,6.2,2),(7.8,6.9,2),(8.4,3.,1),(12.4,8.4,2),
              (13.2,10.2,3),(11.9,11.4,2),(-7.,7.6,2),(-2.95,-7.4,2),(-2.95,-8.8,1)):
    folk.append((x,d,maa(x,d)+.05,n))
strollers('Uppsalabor',11,folk,klader,.36)
b = city_parts()
for x,n in ((-1.4,4),(-.4,3),(4.9,5),(6.4,4),(7.4,3)):       # students watch the race at the weir
    for k in range(n):
        X, D, _ = ut(OST,x+.13*k,.5+.12*(k%2))
        student(b,X,D,.08)
b.draw('Studenter',0,0,0)

# --- Lamps --------------------------------------------------------------------------------------------

b = city_parts()
for side,xs,o,w in ((OST,(-33.,-28.6,-24.2,-19.8,-11.6,-5.2,-1.4,2.2,5.6,9.9,18.4,22.4,26.6),.7,34.),
                    (VAST,(-38.,-33.,-28.,-23.,-18.6,-12.2,-9.2,3.2,7.6,11.9,18.6,23.4,28.4,33.4),.6,24.)):
    for x in xs:
        X, D, _ = ut(side,x,o)
        lykta(b,X,D,maa(X,D)+.02,1.3,w)
for x,d,w in ((-7.6,-1.2,36.),(-7.2,3.,36.),(-5.6,8.,36.),(-3.7,-4.6,34.),(-2.1,-8.6,34.),(3.4,-7.7,40.),(6.8,-6.6,36.),(8.6,.2,36.),(8.,5.8,36.),(5.2,10.6,34.),
              (12.3,7.,38.),(12.9,11.2,38.),(1.2,10.8,34.),(-11.9,-4.2,34.),(-10.5,3.4,34.),(-9.6,8.4,34.),(18.2,-9.,36.),(20.,-1.6,36.),(21.6,5.,36.),
              (9.6,-31.4,36.),(16.,-38.,34.)):
    lykta(b,x,d,maa(x,d)+.02,1.4,w)
for e,d in ((-2.75,-28.),(-2.75,-35.5),(-2.75,-43.5),(7.25,-29.6),(6.7,-36.),(7.,-43.9),(17.15,-38.)):       # in the lanes of the east bank
    x, d = grand(e,d)
    lykta(b,x,d,maa(x,d)+.02,1.4,30.)
b.draw('Lyktor',0,0,0)
for p,watt,storlek in glows:
    lamp('Fyris • lykta',xyz(*p),watt,storlek,'ffc47c')
for u,v,w,(a,c,h),watt in ((30.,-6.,.6,(4.,24.,24.),120.),(44.,34.,.6,(16.,47.,24.),130.),(42.,84.,.6,(8.,84.,16.),120.),(38.,128.,.6,(16.,112.,60.),250.),
                           (8.,96.,46.,(-12.,110.,70.),130.)):
    p, q = K.point(u,v,w), K.point(a,c,h)
    lamp('Domkyrkan • strålkastare',xyz(p[0],p[1],max(p[2],maa(p[0],p[1])+.4)),watt,.3,'ffcf9a',xyz(*q))

group('31  •  Slätten och Ekoln')
slatt = bd.plain('Uppsalaslätten',3,near=94.,far=168.,level=town.base(94.)-.05,top=.4205,haze=(.2,.46),paint=60.,fill=False)
slatt.fill(kinds=lambda x,d: 'field' if x*lens.scale(d) < VIK+.3 else slatt.farmland(x,d),paving='93905a',lamps=0,glow=.12,
           roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),where=lambda x,d: d < 122. or x*lens.scale(d) > VIK+.3)
bd.water('Ekoln',near=122.,far=172.,level=lens.at(0.,.4275,122.)[1],top=.4148,right=VIK,haze=(.08,.26),glitter=3.)
bd.hills('Skogsranden',[(-31,.22),(-24,.2),(-16,.18),(-9,.2),(-2,.3),(6,.36),(14,.3),(22,.4),(31,.34)],d=182.,foot=.421,haze=.36,seed=4)
bd.hills('Skogarna bortom',[(-31,.5),(-22,.42),(-12,.36),(-4,.5),(5,.62),(13,.5),(21,.66),(31,.6)],d=204.,foot=.421,haze=.55,seed=9)
