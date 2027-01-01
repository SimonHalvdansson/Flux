"""Norrköping • up the Motala ström past Strykjärnet, the Flatiron of 1917, on a long summer evening.

The view looks west (262 degrees), upstream through the old textile quarter. The river comes down in steps
and parts around Laxholmen, where the seven-sided cotton mill, today the Museum of Work, stands in the white
water like the bow of a ship. The evening sun is on the right. Drawn from memory: town hall, churches, gate
tower and crane really stand farther east and are moved into the picture.
"""
from bisect import bisect
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from hillside import aim_camera

pitch, distance, target = 13., 200., 2.5
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import archivolt, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage

NEAR = 23.
ÖVRE, MELLAN, NEDRE = -.35, -2.05, -3.4      # the three levels of the river
lens = bd.Lens()


def mjuk(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def mix(a, b, t):
    return a+(b-a)*t


def steg(a, b, s):
    n = max(1,round(abs(b-a)/s))
    return [a+(b-a)*i/n for i in range(n+1)]


def kurva(rows):
    """A smooth function through (d, value) points that never overshoots."""
    xs, ys = zip(*rows)
    k = [(q-p)/(b-a) for a,b,p,q in zip(xs,xs[1:],ys,ys[1:])]
    m = [k[0]]+[0. if a*b <= 0 else 2*a*b/(a+b) for a,b in zip(k,k[1:])]+[k[-1]]

    def f(d):
        i = min(max(bisect(xs,d)-1,0),len(k)-1)
        h = xs[i+1]-xs[i]
        t = min(1.,max(0.,(d-xs[i])/h))
        return ((1+2*t)*(1-t)**2*ys[i]+t*(1-t)**2*h*m[i]+t*t*(3-2*t)*ys[i+1]+t*t*(t-1)*h*m[i+1])
    return f


# --- The map ------------------------------------------------------------------------------------

vstrand = kurva([(-90,-3.9),(-60,-4.1),(-46,-4.4),(-38,-4.7),(-32.5,-5.2),(-26.5,-6.8),(-21.5,-8.8),(-17,-9.7),(-12.7,-10.),
                 (-4.4,-7.5),(-2,-7.4),(6.5,-6.7),(13,-6.5),(19,-6.8),(24,-7.8),(30,-10.4),(38,-13.),(46,-17.),(54,-23.5),(64,-34.),(80,-52.),(100,-75.)])
hstrand = kurva([(-90,3.2),(-60,3.7),(-46,4.1),(-38,4.5),(-31.5,5.1),(-26.5,6.1),(-21.5,7.2),(-17,7.7),(-8,7.4),(-2,7.9),
                 (5,9.2),(11,9.6),(17,9.3),(23,8.4),(26.5,3.),(31,-3.4),(37,-6.),(43,-8.4),(50,-13.4),(58,-21.),(68,-32.),(84,-50.),(100,-68.)])

town = bd.City('Norrköping',1384,near=NEAR,far=120.,top=.396,level=.1,turn=.24,shrink=.24,cell=(9.4,8.),storey=.54,
               pitch=.4,haze=(.03,.5))


def mark(x, d):
    """Street level. The town steps down beside the falls, and the ground runs out under the blocks of the kit."""
    return mix(.1,-1.35,mjuk((-4-d)/18)) if d < NEAR else town.ground(x,d)-.04*(d-NEAR)


BOG, KURS = (-1.9,-7.), -.16        # the bow of the Flatiron and the turn of its axis
JÄRN = [(-1.,0.),(1.,0.),(3.95,6.6),(4.5,14.2),(-2.3,14.8),(-3.5,12.2),(-3.1,6.)]


def järn(u, v):
    return BOG[0]+u*cos(KURS)-v*sin(KURS), BOG[1]+u*sin(KURS)+v*cos(KURS)


HOLME = [järn(*p) for p in JÄRN[:4]]+[(6.3,8.8),(6.5,13.6),(4.6,16.),(1.4,16.9),(-1.4,15.8),(-2.9,12.4),(-3.5,8.4)]+[järn(*p) for p in JÄRN[5:]]


def holme(d):
    """The left and right shore of the island at a depth."""
    d = min(16.7,max(-7.05,d))
    xs = [a+(u-a)*(d-b)/(v-b) for (a,b),(u,v) in zip(HOLME,HOLME[1:]+HOLME[:1]) if (b-d)*(v-d) <= 0 and b != v]
    return min(xs), max(xs)


# --- Materials ----------------------------------------------------------------------------------

for name,tone,shade in (
        ('Puts ljus','ecdcae','d8c18a'), ('Puts gul','e8c06a','cf9f49'), ('Puts grädde','efddb6','d6bd8c'), ('Puts vit','f4eee0','dbd2c1'),
        ('Puts grå','cdc9c0','aca79d'), ('Puts rosa','dfab90','c08a70'), ('Puts grön','c3cdb0','9fab8b'), ('List','f7f1e2','ded4c0')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Tegel rött','a95540','7e3d30'), ('Tegel mörkt','8c4738','66332a'), ('Tegel gult','dcb674','bb8f50'), ('Tegel ljust','c98563','a4654a')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.3),.012)))
for name,tone,shade in (('Granit','a59e97','78726d'), ('Granit ljus','c8c1b6','9f978c'), ('Granit mörk','858079','5d5955')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,2.9),.02)),True)
for name,tone,shade in (('Plåt svart','44474d','2e3036'), ('Plåt röd','a4483a','7c322a'), ('Plåt grå','8b9198','666c74'), ('Koppar','74ad9a','4f8573')):
    surface(name,tone,.46,.25,(shade,(1.1,1.1,1.6),.006))
city_pantiles('Taktegel','c8633f','91402b')
surface('Häll','a39a90',.86,texture=('6b645e',(2.1,2.3,2.9),.05))
surface('Asfalt','6d6b6d',.9,texture=('5a585c',(2.2,2.2,2.2),.006))
city_paving(surface('Gatsten','c1b4a3',.86,texture=('a29583',(2.4,2.4,2.4),.008)),.46,.32,.24)
surface('Smide','3d4a48',.42,.5)
surface('Trädäck','b08a62',.72,texture=('805d3f',(.7,3.2,2.),.01))


def forsen():
    """The brown, clear water of the river. It breaks into a lace of foam where the mesh says so."""
    g = bd._Graph(surface('Whitewater','274248',.1))
    way = g.node('Attribute',attribute_name='Virta').outputs['Vector']
    share = g.node('Attribute',attribute_name='Skum').outputs['Fac']
    fall = g.node('Attribute',attribute_name='Fall').outputs['Fac']

    def at(*scale):
        return g.node('VectorMath',way,scale,operation='MULTIPLY').outputs[0]

    def noise(scale, detail):
        return g.node('TexNoise',at(*scale),None,1.,detail,.6)
    warp = g.node('VectorMath',noise((1.1,.7,1.),2.).outputs[1],(1.5,1.5,0.),operation='MULTIPLY').outputs[0]

    def lace(scale):
        """Distance to the walls between the bubbles."""
        spot = g.node('VectorMath',at(*scale),warp,operation='ADD').outputs[0]
        return g.node('TexVoronoi',spot,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    ragged = g.math('MULTIPLY',g.math('SUBTRACT',noise((.9,.42,1.),4.).outputs[0],.5),.9)
    full = g.math('ADD',share,g.math('MULTIPLY',ragged,g.math('MULTIPLY',g.math('SUBTRACT',1.,fall),1.)),clamp=True)
    width = g.math('POWER',full,1.7)
    wide = g.math('SUBTRACT',g.math('MULTIPLY',width,.62),lace((.95,.5,1.)))
    fine = g.math('SUBTRACT',g.math('MULTIPLY',width,.5),lace((2.5,1.3,1.)))
    flat = g.math('MAXIMUM',*(g.node('MapRange',v,-.05,.05,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0] for v in (wide,fine)))
    streak = g.math('ADD',g.math('MULTIPLY',noise((5.2,.34,1.),3.).outputs[0],.6),g.math('MULTIPLY',noise((15.,.8,1.),2.).outputs[0],.4))
    veil = g.node('MapRange',streak,g.math('SUBTRACT',.86,g.math('MULTIPLY',share,.62)),
                  g.math('SUBTRACT',1.,g.math('MULTIPLY',share,.6)),0.,1.,interpolation_type='SMOOTHSTEP').outputs[0]
    foam = g.math('MULTIPLY',g.blend(fall,flat,veil),g.node('MapRange',share,.02,.14,0.,1.).outputs[0],clamp=True)
    grain = g.blend(fall,noise((3.1,2.2,1.),4.).outputs[0],streak)
    white = g.blend(g.node('MapRange',grain,.34,.62,0.,1.).outputs[0],color('b3ccd1'),color('f6faf8'))
    g.set(g.bs.inputs['Base Color'],g.blend(foam,g.blend(share,color('23424a'),color('3d6a6c')),white))
    g.set(g.bs.inputs['Roughness'],g.math('ADD',.07,g.math('MULTIPLY',foam,.5)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .55,.06
    g.set(bump.inputs['Height'],g.math('ADD',g.math('MULTIPLY',foam,.7),g.math('MULTIPLY',grain,.6)))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    # Light caught in the breaking water, with the two steps changing colour
    # together across the horseshoe. Keep the brown river visible between them.
    cross = g.node('SeparateXYZ',way).outputs[0]
    ripple = g.math('SINE',g.math('MULTIPLY_ADD',cross,.876,.48))
    lit = g.blend(g.math('MULTIPLY_ADD',ripple,.5,.5),color('0ceeb7'),color('8651ff'))
    haze = g.math('MULTIPLY_ADD',fall,.94,.06)
    shimmer = g.math('MULTIPLY',grain,g.math('MULTIPLY',foam,haze))
    g.set(g.bs.inputs['Emission Color'],lit)
    g.set(g.bs.inputs['Emission Strength'],
          g.math('MULTIPLY',shimmer,g.daily(dict(day=0.,evening=.12,dusk=.9,night=1.32,dawn=.18))))


forsen()
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1d3d47'),color('4d7a82')


class Ram(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s = cos(turn), sin(turn)

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+w
        return self.into.point(*p) if isinstance(self.into,Ram) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+w) for u,v,w in vs],fs,m)

    def syns(self, a=0.):
        """Whether a wall whose outward normal is the front turned by a shows to the camera."""
        x, d, _ = self.point(0,0)
        t = self.turn+a
        return (x-lens.x)*-sin(t)+(d-lens.d)*cos(t) > .5


def svep(p, rows, m):
    """Faces between rows of points of equal length."""
    for a,b in zip(rows,rows[1:]):
        for i in range(len(a)-1):
            p.face([a[i],a[i+1],b[i+1],b[i]],m)


# --- The rapids ---------------------------------------------------------------------------------

stenar = Random(1917)
# Boulders in the stream: x, d and size.
block = [(-6.2,-21.6,.5),(-3.4,-18.6,.42),(-.4,-17.9,.36),(2.7,-18.4,.5),(5.4,-21.2,.4),(-7.6,-24.2,.55),(-5.,-23.6,.34),(4.1,-23.,.44),
         (1.1,-20.9,.3),(-1.9,-21.3,.4),(-6.3,-.4,.34),(-5.1,-2.6,.4),(-6.6,-4.6,.44),(-4.6,-6.4,.3),(5.6,-4.6,.42),(6.2,-7.2,.36),
         (4.7,3.6,.26),(6.9,4.4,.3),(4.2,.9,.3),(6.3,-.6,.34),(3.4,-3.2,.34),(-8.4,-15.4,.46),(6.4,-13.4,.42),(-7.9,-11.2,.38)]


def våg(x, d):
    """Broken standing waves, about -1 to 1."""
    a = np.sin(2.3*x+1.1*np.sin(1.7*d+.6*x))*np.sin(2.9*d+1.3*np.sin(1.1*x))
    b = np.sin(5.7*x-2.1*d+1.7*np.sin(2.2*d))*np.sin(6.1*d+1.9*np.sin(3.1*x))
    return .6*a+.4*b


def fors(name, xa, xb, ts, rows, trappor, z0, skum, lugn=.006, svall=1.):
    """A reach of the stream between two banks. rows are depths in mid-stream, from the top down.

    trappor are its falls: (depth, drop, run, shape). shape(t) bends the crest across the stream, and the rows of
    the mesh follow it. skum(x, d) adds foam of its own, svall scales what the falls leave behind.
    """
    knots = [(rows[0],None)]+[(q+e,s) for q,_,run,s in trappor for e in (.35,-run-1.4)]+[(rows[-1],None)]
    n, m, vs, way = len(rows), len(ts), [], []
    grid = np.zeros((n,m,3))
    for i,q in enumerate(rows):
        k = next((j for j in range(len(knots)-1) if knots[j+1][0] <= q),len(knots)-2)
        (a,f),(b,g) = knots[k],knots[k+1]
        w = mjuk((a-q)/max(1e-6,a-b))
        for j,t in enumerate(ts):
            d = q+mix(f(t) if f else 0.,g(t) if g else 0.,w)
            grid[i,j] = mix(xa(d),xb(d),t), d, 0.
    x, d = grid[...,0], grid[...,1]
    q = np.array(rows)[:,None]*np.ones(m)
    z, foam, fall = np.full((n,m),z0), np.zeros((n,m)), np.zeros((n,m))
    for k,(c,drop,run,_) in enumerate(trappor):
        r = c-q
        s = np.clip(r/run,0,1)
        z -= drop*s**1.6+.05*np.clip(1+r/.5,0,1)*(r < 0)
        z -= .05*np.clip(1-r/.3,0,1)*(r >= 0)
        foam = np.maximum(foam,efter(c,drop,run,x,q,k,svall))
        fall = np.maximum(fall,np.clip((r+.08)/.1,0,1)*np.clip((run+.1-r)/.12,0,1))
    foam = np.maximum(foam,skum(x,d))
    for a,b,k in block:
        t, w = b-d, 0.
        near = (t > -.8*k) & (t < 6.5*k) & (np.abs(x-a) < 3*k)
        w = .8*k+.12*np.maximum(0,t)
        foam = np.maximum(foam,near*np.exp(-((x-a)/w)**2)*(1-np.maximum(0,t)/(6.5*k))*.85)
    z += våg(1.6*x,1.4*d)*(lugn+.085*foam*(1-fall))
    grid[...,2] = z+fall*.035*np.sin(9.*x+2.*np.sin(3.3*x))
    d_shift = fall*.05*np.sin(7.3*x+1.1)*np.sin(2.9*x)
    vs = [xyz(float(a),float(b+s),float(c)) for (a,b,c),s in zip(grid.reshape(-1,3),d_shift.reshape(-1))]
    fs = [(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)]
    ob = mesh(name,vs,fs,'Whitewater',True)
    along = -d+.7*(ÖVRE-z)
    way = np.stack((x,along,np.zeros_like(x)),axis=-1)
    ob.data.attributes.new('Virta','FLOAT_VECTOR','POINT').data.foreach_set('vector',way.reshape(-1).tolist())
    ob.data.attributes.new('Skum','FLOAT','POINT').data.foreach_set('value',foam.reshape(-1).tolist())
    ob.data.attributes.new('Fall','FLOAT','POINT').data.foreach_set('value',fall.reshape(-1).tolist())
    return ob


def rader(*parts):
    """Row depths from (from, to, step) stretches, each going on where the last one ended."""
    out = []
    for a,b,s in parts:
        out += steg(a,b,s)[bool(out):]
    return out


def efter(c, drop, run, x, d, k, svall=1.):
    """Foam below the fall at depth c, the same on both sides of the seam at the bow."""
    r = c-d
    reach = svall*(1.1+1.9*drop)*(.875+.25*np.sin(3.1*x+1.7*k)*np.sin(1.3*x+.9*k))
    return np.where(r < 0,.3*np.clip(1+r/.25,0,1),np.where(r < run+.7*reach,1.,np.exp(-(r-run-.7*reach)/(1.25*reach))))


def strömmar(x, d):
    """Foam away from the falls: what the two arms bring along and where they meet below the bow."""
    mitt = BOG[0]+.3*np.sin(.8*d)
    a = np.where(x < mitt,efter(1.75,.85,.32,x,d,1),efter(-2.2,.43,.2,x,d,3))
    lugnt = np.exp(-((x-mitt)/(.25+.8*np.clip((-7.-d)/2.2,0,1)))**2)       # the slack water behind the bow
    b = .85*np.exp(-((x-mitt)/(.3+.1*np.maximum(0,-8.-d)))**2)*np.clip((-7.6-d)/1.4,0,1)*np.clip((d+15.)/6.,0,1)
    return np.maximum(np.maximum(a*(1-.75*lugnt),b),.18*np.clip((d+30.)/8.,0,1))


group('09  •  Motala ström')
SÖM = -7.3                              # here the arms end and the pool below the bow begins
rak = lambda t: 0.
# The left arm: one high fall in two steps. The right arm: a stair of four.
fors('Vänstra fallet',lambda d: vstrand(d)-.25,lambda d: holme(d)[0]+.12,steg(0,1,1/26),
     rader((8.4,3.4,.3),(3.4,1.1,.08),(1.1,-3.,.16),(-3.,SÖM,.24)),
     [(2.9,.85,.32,lambda t: 1.1*(.5-t)),(1.75,.85,.32,lambda t: 1.1*(.5-t))],ÖVRE,lambda x,d: 0*x+.16)
fors('Högra fallet',lambda d: holme(d)[1]-.12,lambda d: hstrand(d)+.25,steg(0,1,1/26),
     rader((8.4,6.,.3),(6.,-3.4,.09),(-3.4,SÖM,.2)),
     [(5.6,.42,.2,lambda t: .9*(t-.5)),(3.1,.42,.2,lambda t: .7*sin(3*t)-.4),(.5,.43,.2,lambda t: 1.*(.5-t)),(-2.2,.43,.2,lambda t: .8*(t-.5))],
     ÖVRE,lambda x,d: 0*x+.26)
v0, v1 = vstrand(SÖM)-.25, hstrand(SÖM)+.25
a, c = holme(-7.05)
kolumner = ([v0+(a+.12-v0)*i/26 for i in range(27)]+[mix(a+.12,c-.12,i/9) for i in range(1,9)]+[c-.12+(v1-c+.12)*i/26 for i in range(27)])
kolumner = [(x-v0)/(v1-v0) for x in kolumner]
hästsko = lambda t: -4.6*abs(2*t-1)**2.3
LAX = [-12.9-1.42*k for k in range(9)]  # the steps of the salmon ladder along the right bank


def ränna(d):
    """The width the salmon ladder takes from the river."""
    return 1.3*mjuk((-11.9-d)/.6)*mjuk((d+26.)/.6)


fors('Stora fallet',lambda d: vstrand(d)-.25,lambda d: hstrand(d)+.25-ränna(d),kolumner,
     rader((SÖM,-14.2,.24),(-14.2,-16.9,.085),(-16.9,-21.,.16),(-21.,-31.,.3),(-31.,-52.,.42),(-52.,-76.,1.)),
     [(-14.6,.72,.32,hästsko),(-15.9,.63,.3,hästsko)],MELLAN,strömmar)

fors('Laxtrappan',lambda d: hstrand(d)-1.06,lambda d: hstrand(d)+.1,steg(0,1,1/6),rader((-12.,-25.9,.11)),
     [(d,.15,.07,rak) for d in LAX],MELLAN,lambda x,d: 0*x+.12,.004,.2)


def sten(p, x, d, z, a, b, c, rng, m='Häll'):
    """A boulder of a x b metres that rises c above z."""
    n, turn, rows = 9, rng.uniform(0,3), []
    for h,k in ((-.9,.95),(-.1,1.08),(.45,.86),(.82,.52),(1.,.16)):
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            j = k*(1+rng.uniform(-.14,.14))
            u, v = a*j*cos(t), b*j*sin(t)
            ring.append((x+u*cos(turn)-v*sin(turn),d+u*sin(turn)+v*cos(turn),z+c*(h+rng.uniform(-.06,.06))))
        rows.append(ring)
    rings(p,rows,m)


def nivå(x, d):
    """Roughly the surface of the water."""
    if d > SÖM and d < 16.7:
        a, c = holme(d)
        if x < (a+c)/2:
            return ÖVRE if d > 2.9 else MELLAN
        return ÖVRE-sum(.425 for q in (5.6,3.1,.5,-2.2) if d < q)
    t = (x-vstrand(d))/(hstrand(d)-vstrand(d))
    return MELLAN if d > -15.2+hästsko(t) else NEDRE


b = city_parts()
for x,d,k in block:
    sten(b,x,d,nivå(x,d),k*stenar.uniform(.95,1.2),k*stenar.uniform(.75,1.),k*stenar.uniform(.5,.8),stenar)
b.draw('Forsens stenar',0,0,0)
b = city_parts()
ds = [-12.]+LAX+[-25.8]
for k,(d,e) in enumerate(zip(ds,ds[1:])):       # the outer wall of the ladder and the sills between its pools
    x, X = hstrand(d)-1.13, hstrand(e)-1.13
    top = MELLAN-.15*k+.26
    q = Ram(b,(x+X)/2,(d+e)/2,0.,atan2(e-d,X-x))
    q.block(0,0,(top-4.8)/2,hypot(X-x,e-d)+.02,.15,top+4.8,'Granit ljus')
    if k:
        for u in (-.86,-.2):
            b.block(hstrand(d)+u,d+.05,(top-.1-4.8)/2,.36,.1,top-.1+4.8,'Granit ljus')
lathe(b,hstrand(-12.)-1.13,-12.,[(-4.8,.14),(MELLAN+.4,.14),(MELLAN+.44,.1)],'Granit ljus',10)
b.draw('Laxtrappans murar',0,0,0)


def damm(i, j):
    """The still water above the falls."""
    d = 8.3+i*.36
    x = mix(vstrand(d)-.25,hstrand(d)+.25,j/30)
    return xyz(x,d,ÖVRE+(town.ground(0.,d)-.1 if d > NEAR else 0.)+.008*sin(1.9*x-2.7*d+sin(.9*x))+.005*sin(4.1*x+3.3*d))


grid_mesh('Kvarndammen',48,30,lambda i,j: damm(i,30-j),'Fjord')

# --- Banks --------------------------------------------------------------------------------------

b = city_parts()
for side,edge in ((-1,vstrand),(1,hstrand)):
    wall = []
    for d in steg(-74.,NEAR+16.,.8):
        x, z = edge(d), mark(edge(d),d)
        wall.append([(x,d,-4.8),(x,d,z+.12),(x+side*.34,d,z+.12),(x+side*.34,d,z-.2)])
    svep(b,wall if side < 0 else [r[::-1] for r in wall],'Granit')
    rows = []
    for d in steg(-74.,NEAR+6.,.9):
        a = edge(d)+side*.3
        rows.append([(mix(a,side*(lens.reach(d)+7.),(j/22)**1.6),d) for j in range(23)])
    vs = [xyz(x,d,mark(x,d)) for r in rows for x,d in r]
    fs = [(i*23+j,i*23+j+1,(i+1)*23+j+1,(i+1)*23+j)[::side] for i in range(len(rows)-1) for j in range(22)]
    mesh('Road bed',vs,fs,'Gatsten',True)
b.draw('Kajmur',0,0,0)


def yttre(poly, o):
    """The outline of a counterclockwise polygon moved outwards by o metres."""
    lines = []
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        n = hypot(c-a,d-b)
        u, v = (c-a)/n, (d-b)/n
        lines.append((a+v*o,b-u*o,u,v))
    out = []
    for (a,b,u,v),(p,q,s,t) in zip(lines[-1:]+lines[:-1],lines):
        k = ((p-a)*t-(q-b)*s)/(u*t-v*s)
        out.append((a+k*u,b+k*v))
    return out


b = city_parts()
inre = [järn(*p) for p in yttre(JÄRN,-.5)]      # under the mill it stays inside the walls
rings(b,[[(x,d,z) for x,d in inre[:4]+HOLME[4:-2]+inre[5:]] for z in (-4.8,.1)],'Granit')
b.draw('Laxholmen',0,0,0)

# --- Strykjärnet --------------------------------------------------------------------------------


paint = Random(1820)
rutor = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')
hem = ('cool','smoke','cool','curtain','cool','honey','curtain','cool','amber')


def fönsterfack(f, u0, u1, z0, z1, w, lo, hi, vägg, glas, nx=2, ny=4, djup=.085, karm='List'):
    """One bay of a wall in the plane v=0 with a real recess for its window."""
    m = (u0+u1)/2
    O = [(u0,z0),(u1,z0),(u1,z1),(u0,z1)]
    I = [(m-w/2,lo),(m+w/2,lo),(m+w/2,hi),(m-w/2,hi)]
    for k in range(4):
        (a,b),(c,d),(p,q),(s,t) = O[k],O[(k+1)%4],I[(k+1)%4],I[k]
        f.face([(a,0,b),(c,0,d),(p,0,q),(s,0,t)],vägg)
        f.face([(s,0,t),(p,0,q),(p,djup,q),(s,djup,t)],vägg)
    f.face([(u,djup,z) for u,z in I],karm)
    e, g = .022, .022
    pw, ph = (w-2*e-(nx-1)*g)/nx, (hi-lo-2*e-(ny-1)*g)/ny
    for i in range(nx):
        for j in range(ny):
            a, b = m-w/2+e+i*(pw+g), lo+e+j*(ph+g)
            f.face([(a,djup-.012,b),(a+pw,djup-.012,b),(a+pw,djup-.012,b+ph),(a,djup-.012,b+ph)],glas)


group('10  •  Strykjärnet')
# The old cotton mill wears a woven wave across its seven floors on festival
# nights. Each strand uses the actual recessed glass, leaving the bars intact.
for shade,dye in (('Lin','ffc37c'),('Varp','53dbeb'),('Inslag','b79bff')):
    light = bd._Graph(surface(shade,'516475',.235,.17))
    light.set(light.bs.inputs['Emission Color'],color(dye))
    light.set(light.bs.inputs['Emission Strength'],light.daily(dict(day=.018,evening=.322,dusk=1.84,night=2.29,dawn=.38)))
VÅN, GRUND = 1.27, -.62                 # storey, and the top of the granite foundation
b = city_parts()
hus = Ram(b,*BOG,0.,KURS)
rings(hus,[[(u,v,z) for u,v in yttre(JÄRN,o)] for z,o in ((-4.8,.3),(-2.2,.18),(GRUND-.1,.16),(GRUND-.1,.24),(GRUND,.24),(GRUND,.0))],'Granit',caps=False)
TAK = GRUND+7*VÅN+.2
for k,(p,q) in enumerate(zip(JÄRN,JÄRN[1:]+JÄRN[:1])):
    span = hypot(q[0]-p[0],q[1]-p[1])
    f = Ram(hus,p[0],p[1],0.,atan2(q[1]-p[1],q[0]-p[0]))
    if not f.syns():
        f.face([(0,0,GRUND),(span,0,GRUND),(span,0,TAK),(0,0,TAK)],'Puts ljus')
        continue
    kant = .2
    n = max(2,round((span-2*kant)/.74))
    t = (span-2*kant)/n
    for a,c in ((0,kant),(span-kant,span)):
        f.face([(a,0,GRUND),(c,0,GRUND),(c,0,TAK),(a,0,TAK)],'Puts ljus')
    for j in range(7):
        z = GRUND+j*VÅN
        for i in range(n):
            lo, hi = z+.27*VÅN, z+(.93 if j < 6 else .8)*VÅN
            y = f.point(kant+(i+.5)*t,0.)[1]
            row = round(3+2.44*sin((y+5.8)*.69))
            glass = paint.choice(rutor)
            if j==row:
                glass = 'Varp'
            elif j==6-row:
                glass = 'Inslag'
            elif (j in (0,6) and i%3) or (2*i+j*7)%13==5:
                glass = 'Lin'
            fönsterfack(f,kant+i*t,kant+(i+1)*t,z,z+VÅN if j < 6 else TAK,.6*t,lo,hi,'Puts ljus',glass)
    if k == 2:                          # the portal where the footbridge from the right bank arrives
        PORT = f.point(2.5,-.34,.1)
        f.block(2.5,-.17,.72,1.25,.34,1.5,'List')
        f.block(2.5,-.2,1.5,1.45,.42,.1,'Granit ljus')
        f.block(2.5,-.345,.62,.74,.02,1.04,'Smide')
        for o in (-.17,.17):
            f.face([(2.5+o+e,-.36,c) for e,c in ((-.13,.2),(.13,.2),(.13,1.05),(-.13,1.05))],'honey')
for z,o,h in ((GRUND+VÅN+.04,.05,.09),(GRUND+6*VÅN+.04,.05,.09)):
    rings(hus,[[(u,v,w) for u,v in yttre(JÄRN,e)] for w,e in ((z,0.),(z,o),(z+h,o),(z+h,0.))],'List',caps=False)
rings(hus,[[(u,v,w) for u,v in yttre(JÄRN,e)] for w,e in ((TAK-.14,0.),(TAK-.1,.1),(TAK-.02,.12),(TAK+.02,.3),(TAK+.1,.32))],'List',caps=False)
rings(hus,[[(u,v,w) for u,v in yttre(JÄRN,e)] for w,e in ((TAK+.1,.36),(TAK+.15,.36),(TAK+.55,-.8))],'Plåt svart')


def fals(p, a, b, m='Plåt svart', w=.03, h=.035):
    """A standing seam of a tin roof from a to b."""
    (x,d,z),(X,D,Z) = a,b
    n = hypot(X-x,D-d)
    u, v = -(D-d)/n*w/2, (X-x)/n*w/2
    p.face([(x-u,d-v,z+h),(X-u,D-v,Z+h),(X+u,D+v,Z+h),(x+u,d+v,z+h)],m)
    p.face([(x-u,d-v,z),(X-u,D-v,Z),(X-u,D-v,Z+h),(x-u,d-v,z+h)],m)
    p.face([(X+u,D+v,Z),(x+u,d+v,z),(x+u,d+v,z+h),(X+u,D+v,Z+h)],m)


DÄCK = TAK+.55
for p,q in zip(JÄRN,JÄRN[1:]+JÄRN[:1]):
    span = hypot(q[0]-p[0],q[1]-p[1])
    e = (q[0]-p[0])/span, (q[1]-p[1])/span
    for s in steg(.6,span-.6,.52) if span > 1.8 else (span/2,):
        x, y = p[0]+s*e[0], p[1]+s*e[1]
        fals(hus,(x+.36*e[1],y-.36*e[0],TAK+.15),(x-.8*e[1],y+.8*e[0],DÄCK))
däck = yttre(JÄRN,-.86)
for i in range(-5,8):                   # and along the flat top
    u = .26+.52*i
    v = sorted(b+(d-b)*(u-a)/(c-a) for (a,b),(c,d) in zip(däck,däck[1:]+däck[:1]) if (a-u)*(c-u) < 0)
    if len(v) > 1 and v[-1]-v[0] > .4:
        fals(hus,(u,v[0],DÄCK),(u,v[-1],DÄCK))
hus.block(.4,8.,DÄCK+.2,1.5,8.4,.4,'Puts vit')  # the long skylight over the stairs and the exhibition
for i in range(14):
    for x,e in ((-.355,-1),(1.155,1)):
        v = 4.1+.6*i
        hus.face([(x,v-e*.24,DÄCK+.1),(x,v+e*.24,DÄCK+.1),(x,v+e*.24,DÄCK+.34),(x,v-e*.24,DÄCK+.34)][::1],('cool','honey','cool')[i%3])
for x in (-.1,.4,.9):
    hus.face([(x-.2,3.79,DÄCK+.1),(x+.2,3.79,DÄCK+.1),(x+.2,3.79,DÄCK+.34),(x-.2,3.79,DÄCK+.34)],'honey')
for x,X in ((-.5,.4),(1.3,.4)):
    e = 1 if x < X else -1
    for a,c in ((3.68,7.9),(7.9,12.32)):
        hus.face([(x,a,DÄCK+.4),(X,a,DÄCK+.68),(X,c,DÄCK+.68),(x,c,DÄCK+.4)][::-e],'Plåt grå')
    for i in range(18):
        fals(hus,(x,3.9+.5*i,DÄCK+.4),(X,3.9+.5*i,DÄCK+.68),'Plåt grå',.024,.022)
hus.face([(-.5,3.68,DÄCK+.4),(1.3,3.68,DÄCK+.4),(.4,3.68,DÄCK+.68)],'Puts vit')
for u,v in ((-1.7,6.4),(-2.1,10.4),(2.5,7.2),(2.9,11.2),(.3,2.7)):
    lathe(hus,u,v,[(DÄCK-.05,.13),(DÄCK+.3,.13),(DÄCK+.31,.21),(DÄCK+.42,.05)],'Plåt grå',10)
for u,v in ((-1.2,12.6),(2.4,4.8)):
    hus.block(u,v,DÄCK+.3,.42,.6,.7,'Puts ljus')
    hus.block(u,v,DÄCK+.67,.5,.68,.06,'Granit ljus')
hus_topp = hus.point(-.35,13.2,DÄCK-.05)
b.draw('Strykjärnet',0,0,0,edge=.008)

# --- Parts of the houses ------------------------------------------------------------------------

glows = []                              # ((x, d, z), watts, radius) of the lamps that light the ground


def sadeltak(q, w, l, h, rise, m, vägg, over=.12, verge=.1, falsar=0.):
    """A gabled roof whose ridge runs along u."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.09),(s*A,s*-B,e-.09),(s*A,s*-B,e),(-s*A,s*-B,e)],m)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],vägg)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.09),(s*A,0,top-.09),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],m)
        for i in range(1,round(2*A/falsar) if falsar else 0):
            u, o = -A+i*falsar, .028
            q.face([(u-s*.012,s*-B,e+o),(u+s*.012,s*-B,e+o),(u+s*.012,0,top+o),(u-s*.012,0,top+o)],m)
            for t in (-1,1):
                v = [(u+t*.012,s*-B,e),(u+t*.012,s*-B,e+o),(u+t*.012,0,top+o),(u+t*.012,0,top)]
                q.face(v if t*s < 0 else v[::-1],m)


def valmtak(q, w, l, h, rise, m, over=.14, u=0., v=0.):
    """A hipped roof with its eaves, or a pyramid over a tower."""
    a, b = w/2+over, l/2+over
    r, t = max(.03,(w-l)/2), max(.03,(l-w)/2)
    q.block(u,v,h-.05,2*a,2*b,.1,'List')
    rings(q,[[(u-p,v-s,z),(u+p,v-s,z),(u+p,v+s,z),(u-p,v+s,z)] for p,s,z in ((a,b,h),(a,b,h+.03),(r,t,h+rise))],m)


def fönster(f, u, y, z, w, h, glas, karm='List', båge=0., detalj=2, kant=None, delar=(.35,.68)):
    """A window, flat or under a segmental arch, with its bars and a stone sill."""
    def outline(s, lo, hi):
        if not båge:
            return [(-s,lo),(s,lo),(s,hi),(-s,hi)]
        k = båge*h
        return [(-s,lo),(s,lo),(s,hi-k),(.55*s,hi-.26*k),(0,hi),(-.55*s,hi-.26*k),(-s,hi-k)]
    if detalj > 1:
        f.block(u,y-.035,z-.03,w+.1,.09,.06,'Granit ljus')
        if kant:
            f.face([(u+a,y-.012,b) for a,b in outline(w/2+.045,z-.02,z+h+.05)],kant)
    f.face([(u+a,y-.022,b) for a,b in outline(w/2,z,z+h)],karm)
    e, g = .024 if detalj else .02, .009
    f.face([(u+a,y-.03,b) for a,b in outline(w/2-e,z+e,z+h-e)],glas)
    if detalj:
        f.face([(u-g,y-.036,z+e),(u+g,y-.036,z+e),(u+g,y-.036,z+h-e),(u-g,y-.036,z+h-e)],karm)
        for t in delar if detalj > 1 else (.62,):
            f.face([(u-w/2+e,y-.039,z+t*h-g),(u+w/2-e,y-.039,z+t*h-g),(u+w/2-e,y-.039,z+t*h+g),(u-w/2+e,y-.039,z+t*h+g)],karm)


def sidor(q, w, l):
    """The walls of a block that show to the camera: frame, length and distance from the middle."""
    for k in range(4):
        if q.syns(k*pi/2):
            yield k, Ram(q,0,0,0,k*pi/2), *((l,w/2) if k%2 else (w,l/2))


def fabrik(p, x, d, z, turn, w, l, våningar, *, höjd=.74, vägg='Tegel rött', tak='Plåt svart', list_='Tegel ljust', fack=.62, resning=.72,
           längs=True, pilaster=2, detalj=2, andel=.54, båge=.13, sockel=.24, djup=.6, falsar=.42):
    """A mill: tall arched windows between pilasters, a toothed cornice, a tin roof. Returns its frame and eaves."""
    q = Ram(p,x,d,z,turn)
    h = sockel+våningar*höjd+.16
    q.block(0,0,h/2-.3,w,l,h+.6,vägg)
    q.block(0,0,(sockel-djup)/2,w+.1,l+.1,sockel+djup,'Granit')
    tegel = vägg.startswith('Tegel')
    for k,f,span,out in sidor(q,w,l):
        n = max(2,round(span/fack))
        t = span/n
        for j in range(våningar):
            for i in range(n):
                fönster(f,(i+.5)*t-span/2,-out,sockel+(j+.18)*höjd,andel*t,.66*höjd,paint.choice(rutor),'List',båge,detalj,list_ if tegel else None)
        for i in range(0,n+1,pilaster) if pilaster else ():
            u = min(span/2-.09,max(-span/2+.09,i*t-span/2))
            f.block(u,-out-.03,(sockel+h)/2-.03,.13,.08,h-sockel-.06,vägg)
        e = .005*(k%2)                      # so that the cornices of two sides do not share a plane at the corner
        f.block(0,-out-.035-e,h-.035+e,span+.12+2*e,.13,.1,list_)
        f.block(0,-out-.025-e,h-.2+e,span+.06+2*e,.08,.07,list_)
        m = round(span/.22) if detalj > 1 and tegel else 0
        for i in range(m):
            f.block((i+.5)*span/m-span/2,-out-.02,h-.135,.09,.08,.08,list_)
    if resning:
        r = q if längs else Ram(q,0,0,0,pi/2)
        sadeltak(r,*((w,l) if längs else (l,w)),h,resning,tak,vägg,.14,.12,falsar if detalj > 1 else 0.)
    else:
        q.block(0,0,h+.03,w+.14,l+.14,.08,list_)
        q.block(0,0,h+.09,w-.1,l-.1,.06,tak)
    return q, h


def gavel(q, y, h, m='Tegel ljust'):
    """A round window in a gable."""
    for r,mat,o in ((.25,m,.012),(.2,'List',.02),(.17,'honey',.028)):
        q.face([(r*cos(a),y-o,h+r*sin(a)) for a in (2*pi*i/16 for i in range(16))],mat)


def skorsten(p, x, d, z, h, r=.4, fot=1., m='Tegel rött'):
    """A round brick stack on an octagonal foot, with a corbelled head and iron hoops."""
    t = .62*r
    lathe(p,x,d,[(z-.3,1.5*r),(z+fot-.14,1.42*r)],m,8,pi/8)
    lathe(p,x,d,[(z+fot-.14,1.62*r),(z+fot,1.62*r),(z+fot+.1,1.1*r)],'Tegel ljust',8,pi/8)
    lathe(p,x,d,[(z+fot+(h-fot-.7)*k/6,mix(r,t,k/6)) for k in range(7)],m,22)
    a = z+h-.7
    lathe(p,x,d,[(a,t),(a+.1,1.14*t),(a+.2,1.14*t),(a+.3,1.34*t),(a+.5,1.34*t),(a+.58,1.2*t),(a+.7,1.12*t)],'Tegel mörkt',22)
    lathe(p,x,d,[(a+.701,.86*t),(a+.702,.86*t)],'reveal',14)
    n = round((h-fot)/1.1)
    for k in range(1,n):
        c, s = z+mix(fot,h-.7,k/n), mix(r,t,k/n)
        lathe(p,x,d,[(c-.022,1.03*s),(c+.022,1.03*s)],'Smide',22,caps=False)


def räcke(q, a, b, h=.34, delning=.2, m='Smide', stolpe=1.2):
    """An iron railing between two points."""
    (x,y,z),(X,Y,Z) = a,b
    n = hypot(X-x,Y-y)
    r = Ram(q,x,y,z,atan2(Y-y,X-x))
    k, lut = max(1,round(n/delning)), (Z-z)/n
    for o,t in ((h,.04),(.07,.025)):
        r.face([(0,-.02,o),(n,-.02,o+Z-z),(n,-.02,o+Z-z+t),(0,-.02,o+t)],m)
        r.face([(0,-.02,o+t),(n,-.02,o+Z-z+t),(n,.02,o+Z-z+t),(0,.02,o+t)],m)
        r.face([(n,.02,o+Z-z),(0,.02,o),(0,.02,o+t),(n,.02,o+Z-z+t)],m)
    for i in range(k+1):
        r.block(i*n/k,0,h/2+lut*i*n/k,.016,.016,h,m)
    for i in range(round(n/stolpe)+1):
        u = i*n/max(1,round(n/stolpe))
        r.block(u,0,h/2+.01+lut*u,.05,.05,h+.03,m)


def lykta(p, x, d, z, h=1.35, armar=1, m='iron', watt=0., r=.078):
    """A street lamp. watt adds a real light."""
    p.vertical(x,d,z,z+.09*h,.045,m,.03,8)
    p.vertical(x,d,z+.09*h,z+.86*h,.02,m,.014,6)
    for a in ((0.,),(-.15,.15))[armar-1]:
        if a:
            p.tube((x,d,z+.8*h),(x+a,d,z+.86*h),.011,m,n=4)
        lathe(p,x+a,d,[(z+.86*h,.35*r),(z+.89*h,.85*r),(z+.89*h+1.15*r,r),(z+.89*h+1.9*r,.75*r)],'opal',8)
        lathe(p,x+a,d,[(z+.89*h+1.9*r,1.1*r),(z+.89*h+2.5*r,.3*r)],m,8)
    if watt:
        glows.append(((x,d-.02,z+.84*h),watt,.1))


def takterrass(q, u, v, z, w, l):
    """A deck on a flat roof: a rail, planters, a parasol and chairs."""
    q.block(u,v,z+.03,w,l,.06,'Trädäck')
    c = [(u-w/2,v-l/2,z+.06),(u+w/2,v-l/2,z+.06),(u+w/2,v+l/2,z+.06),(u-w/2,v+l/2,z+.06)]
    for (a,e,g),(i,j,_) in zip(c,c[1:]+c[:1]):
        k = .06/hypot(i-a,j-e)              # the corner posts stand side by side
        räcke(q,(mix(a,i,k),mix(e,j,k),g),(mix(i,a,k),mix(j,e,k),g),.28,.18,stolpe=.9)
    q.vertical(u+.18*w,v,z+.06,z+.74,.014,'Smide',n=5)
    lathe(q,u+.18*w,v,[(z+.56,.42),(z+.585,.42),(z+.74,.03)],paint.choice(('f3ead6','e2ad55','c9503f')),8,pi/8)
    for a in (.6,2.6,4.4):
        q.block(u+.18*w+.27*cos(a),v+.27*sin(a),z+.17,.12,.12,.22,'Trädäck')
    for s in (-1,1):
        q.block(u-.36*w,v+s*.28*l,z+.15,.2,.34,.18,'Tegel ljust')
        for k in range(5):
            lathe(q,u-.36*w+.05*sin(3.*k),v+s*.28*l+.06*(k-2),[(z+.22,.03),(z+.34+.03*(k%3),.075),(z+.4+.03*(k%3),.02)],('5f8a38','7ea046','c9506a')[k%3],5)


def hus(p, x, d, z, turn, w, l, våningar, *, vägg='Puts gul', tak='valm', täck='Plåt röd', höjd=.58, fack=.62, resning=.75, butik=False, detalj=2,
        andel=.44, list_='List', balkonger=(), skorstenar=2, sockel=.26, markis=None, terrass=False):
    """A town house. Returns its frame and the height of the eaves."""
    q = Ram(p,x,d,z,turn)
    g = .8 if butik else sockel
    h = g+våningar*höjd+.14
    q.block(0,0,h/2-.3,w,l,h+.6,vägg)
    q.block(0,0,g/2-.3,w+.07,l+.07,g+.6,'Granit')
    for k,f,span,out in sidor(q,w,l):
        n = max(2,round(span/fack))
        t = span/n
        for i in range(n):
            u = (i+.5)*t-span/2
            if butik:
                f.block(u,-out-.045,.39,.76*t,.04,.58,'Smide')
                f.face([(u+c,-out-.07,e) for c,e in ((-.33*t,.13),(.33*t,.13),(.33*t,.65),(-.33*t,.65))],paint.choice(('honey','honey','amber','cool','smoke')))
                if markis and paint.random() < .5:
                    m = paint.choice(markis)
                    f.face([(u-.4*t,-out-.05,.76),(u-.4*t,-out-.32,.6),(u+.4*t,-out-.32,.6),(u+.4*t,-out-.05,.76)],m)
                    f.face([(u-.4*t,-out-.32,.54),(u+.4*t,-out-.32,.54),(u+.4*t,-out-.32,.6),(u-.4*t,-out-.32,.6)],m)
            for j in range(våningar):
                c = g+(j+.2)*höjd
                if i in balkonger and j and k == 0:
                    f.block(u,-out-.17,c-.09,.86*t,.34,.05,'Puts vit')
                    f.block(u,-out-.33,c+.07,.86*t,.02,.22,'Smide')
                    fönster(f,u,-out,c-.06,1.2*andel*t,.68*höjd,paint.choice(hem),'List',0.,min(1,detalj))
                else:
                    fönster(f,u,-out,c,andel*t,.6*höjd,paint.choice(hem),'List',0.,detalj,None,(.62,))
        e = .005*(k%2)
        f.block(0,-out-.03-e,g+.03+e,span+.08+2*e,.1,.06,list_)
        f.block(0,-out-.05-e,h-.035+e,span+.16+2*e,.14,.1,list_)
        for i in range(0,n,2) if tak == 'mansard' else ():
            u = (i+1.)*t-span/2 if i+1 < n else (i+.5)*t-span/2
            if abs(u) < span/2-.4:
                f.block(u,-out+.16,h+.28,.38,.46,.38,list_)
                f.face([(u+c,-out-.075,h+e) for c,e in ((-.13,.15),(.13,.15),(.13,.42),(-.13,.42))],paint.choice(hem))
                sadeltak(Ram(f,u,-out+.16,0.,pi/2),.46,.4,h+.47,.15,täck,list_,.04,.03)
    if tak == 'valm':
        valmtak(q,w,l,h,resning,täck)
        top = h+.5*resning
    elif tak == 'sadel':
        sadeltak(q,w,l,h+.012,resning,täck,vägg,.15,.14,0. if täck == 'Taktegel' else .45)
        top = h+.7*resning
    elif tak == 'mansard':
        q.block(0,0,h-.03,w+.26,l+.26,.06,list_)
        rings(q,[[(-u,-v,c),(u,-v,c),(u,v,c),(-u,v,c)] for u,v,c in
                 ((w/2+.13,l/2+.13,h),(w/2+.13,l/2+.13,h+.04),(w/2-.14,l/2-.14,h+.58),(w/2-.85,l/2-.85,h+.58+.22*resning))],täck)
        top = h+.58
        if terrass:
            takterrass(q,-.08*w,0.,h+.58+.22*resning,w-2.4,l-2.)
    else:
        q.block(0,0,h+.05,w+.06,l+.06,.14,list_)
        q.block(0,0,h+.1,w-.12,l-.12,.06,täck)
        q.block(-.26*w,.16*l,h+.36,.26*w,.36*l,.5,vägg)
        q.block(-.26*w,.16*l,h+.63,.26*w+.1,.36*l+.1,.05,list_)
        top = h+.1
        if terrass:
            takterrass(q,.17*w,-.05*l,h+.13,.5*w,.62*l)
        else:
            q.block(.24*w,.12*l,h+.24,.5,.6,.24,'Plåt grå')
    for i in range(skorstenar):
        u, v = ((i+.5)/skorstenar-.5)*.7*w, (.12,-.1,.06)[i%3]*l
        q.block(u,v,top+.24,.24,.34,.62,'Tegel mörkt')
        q.block(u,v,top+.56,.3,.4,.05,'Granit ljus')
    return q, h


def torn(q, u, v, w, z0, z1, vägg, täck, resning, m='List', fönsterrader=()):
    """A square stair tower with a pyramid roof."""
    q.block(u,v,(z0+z1)/2,w,w,z1-z0,vägg)
    for k in range(4):
        f = Ram(q,u,v,0.,k*pi/2)
        if f.syns():
            for z in fönsterrader:
                fönster(f,0.,-w/2,z,.3*w,.46,paint.choice(rutor),'List',.2,1)
            f.block(0,-w/2-.03,z1-.04,w+.1,.1,.09,m)
    valmtak(q,w,w,z1+.05,resning,täck,.1,u,v)


# --- The mills ----------------------------------------------------------------------------------

group('11  •  Vänstra stranden')
b = city_parts()
t = -atan2(2.5,8.3)
q, h = fabrik(b,-11.13,-7.84,-.45,t,5.2,8.7,5,längs=False,resning=.95,djup=4.3)
gavel(q,-4.35,h+.36)
for v in (-2.6,0.,2.6):                 # ventilators on the ridge
    lathe(q,0.,v,[(h+.88,.12),(h+1.22,.12),(h+1.24,.2),(h+1.38,.04)],'Plåt grå',10)
q.block(0,-4.75,h+.72,.09,.9,.09,'Smide')       # the hoist and its rope
q.tube((0,-5.1,h+.68),(0,-5.1,1.5),.012,'Smide',n=4)
q.block(0,-5.1,1.3,.34,.34,.34,'Trädäck')
q, h = fabrik(b,-10.35,2.6,.1,-.1,5.2,8.4,5,höjd=.72,vägg='Puts gul',tak='Plåt röd',list_='List',båge=0.,pilaster=0,resning=0.)
valmtak(q,5.2,8.4,h+.06,.62,'Plåt röd')
for v in (-2.4,.4,2.6):
    q.block(-.7,v,h+.62,.28,.36,.6,'Tegel mörkt')
q, h = fabrik(b,-12.7,12.6,.1,.2,8.2,4.2,5,höjd=.72,vägg='Tegel rött',resning=.8)
torn(q,2.6,-2.3,1.5,0.,h+.9,'Tegel rött','Koppar',.8,'Tegel ljust',(.6,1.5,2.4,3.3,4.1))
q, h = fabrik(b,-18.2,-6.4,-.2,t+.1,5.4,7.4,4,vägg='Puts grädde',list_='List',längs=False,resning=.9)
gavel(q,-3.7,h+.34)
fabrik(b,-19.6,4.6,.1,.16,6.,5.6,3,vägg='Tegel gult',resning=.8,tak='Plåt röd')
skorsten(b,-8.75,8.8,0.,9.2)
b.draw('Vänstra stranden',0,0,0,edge=.008)

group('12  •  Högra stranden')
b = city_parts()
q, h = fabrik(b,3.9,12.2,.1,KURS,4.7,3.7,4,vägg='Tegel mörkt',resning=.6,djup=4.6)      # on the island, behind the Flatiron
BAKRE = q
q, h = fabrik(b,13.1,11.7,.1,.14,6.4,4.8,4,höjd=.76,vägg='Tegel gult',tak='Plåt svart',list_='Tegel rött',resning=.7,djup=4.6)
GULA = q
torn(q,-1.9,-2.7,1.5,0.,h+.8,'Tegel gult','Plåt svart',.7,'Tegel rött',(.6,1.45,2.3,3.2))
q, h = fabrik(b,20.6,10.4,.1,.2,6.6,4.8,4,vägg='Tegel rött',resning=.8)
gavel(Ram(q,0,0,0,pi/2),-3.3,h+.3)
skorsten(b,10.7,17.2,0.,8.6,m='Tegel gult')
q = Ram(b,10.9,-1.5,.05,.05)            # the power station at the foot of the stair of falls
fabrik(b,10.9,-1.5,.05,.05,4.1,2.9,1,höjd=1.7,vägg='Tegel gult',tak='Plåt röd',list_='Tegel rött',fack=.8,andel=.6,båge=.22,resning=0.,djup=4.4)
valmtak(q,4.1,2.9,2.16,.6,'Plåt röd')
b.draw('Högra stranden',0,0,0,edge=.008)


def loftgång(p, a, b, z, h=.95, w=1., vägg='Tegel gult'):
    """A covered bridge high above the water, from one mill to the next."""
    (x,d),(X,D) = a,b
    n = hypot(X-x,D-d)
    q = Ram(p,(x+X)/2,(d+D)/2,z,atan2(D-d,X-x))
    q.block(0,0,h/2,n,w,h,'Puts vit')
    q.block(0,0,-.05,n,w+.14,.12,'Smide')
    m = round(n/.5)
    for i in range(m):
        fönster(q,(i+.5)*n/m-n/2,-w/2,.3,.34,.42,('honey','cool','honey','smoke')[i%4],'Smide',0.,1)
    sadeltak(q,n,w,h,.3,'Plåt röd','Puts vit',.12,.0)
    for i in range(4):                  # the trusses below the floor
        u, v = -n/2+i*n/4, -n/2+(i+1)*n/4
        for s in (-1,1):
            q.tube((u,s*w*.4,-.1 if i%2 else -.55),(v,s*w*.4,-.55 if i%2 else -.1),.028,'Smide',n=4)
    for s in (-1,1):
        q.block(0,s*w*.4,-.56,n*.52,.06,.06,'Smide')


b = city_parts()
x, d, _ = BAKRE.point(2.3,0.)
X, D, _ = GULA.point(-3.2,.2)
loftgång(b,(x,d),(X,D),2.3)
b.draw('Loftgången',0,0,0,edge=.006)

# --- The tram bridge upstream ---------------------------------------------------------------------

group('13  •  Spårvägen')
SPÅR = 19.6


def bro(p, d, xa, xb, z, w, n, vatten, nousu=.62, paksu=.26, pilar=.34, sten='Granit'):
    """A stone bridge on n flat arches that runs across the picture."""
    L = xb-xa
    q, bay = Ram(p,(xa+xb)/2,d,z), L/n
    half = (bay-pilar)/2

    def under(u):
        t = (u+L/2)%bay-bay/2
        if abs(t) >= half-1e-6 or abs(u) > L/2:
            return vatten-z-.6
        return -paksu-nousu+nousu*sqrt(1-(t/half)**2)
    us = [-L/2-1.6]
    for k in range(n):
        c = -L/2+(k+.5)*bay
        us += [c-half-1e-4]+[c+half*sin(-pi/2+pi*i/14) for i in range(15)]+[c+half+1e-4]
    us.append(L/2+1.6)
    for a,c in zip(us,us[1:]):
        lo, hi = under(a), under(c)
        q.face([(a,-w/2,lo),(c,-w/2,hi),(c,-w/2,0),(a,-w/2,0)],sten)
        q.face([(c,w/2,hi),(a,w/2,lo),(a,w/2,0),(c,w/2,0)],sten)
        q.face([(a,w/2,lo),(c,w/2,hi),(c,-w/2,hi),(a,-w/2,lo)],'Granit mörk')
    q.block(0,0,-.03,L+3.2,w,.06,'Asfalt')
    for s in (-1,1):
        q.block(0,s*(w/2+.02),.0,L+3.2,.2,.2,'Granit ljus')
        räcke(q,(-L/2-1.6,s*(w/2-.0),.1),(L/2+1.6,s*(w/2-.0),.1),.32,.24)
    for k in range(n):
        archivolt(q,-L/2+(k+.5)*bay,-w/2-.05,-paksu-nousu,half,nousu,.13,.08,'Granit ljus',14)
    return q


def spårvagn(p, s0, paikka, z, l=1.7, n=3, w=.56, färg='f0b42c'):
    """A yellow tram of n modules. paikka(s) is a point on its track."""
    for i in range(n):
        s = s0+i*l
        (x,d),(X,D) = paikka(s+.03),paikka(s+l-.03)
        q = Ram(p,(x+X)/2,(d+D)/2,z,atan2(D-d,X-x))
        a, e = l/2-.03, w/2
        ends = [(-a,-e),(a,-e),(a,e),(-a,e)]
        if i == 0:
            ends = [(-a,-.3*e),(-a+.16,-.86*e),(-a+.4,-e),(a,-e),(a,e),(-a+.4,e),(-a+.16,.86*e),(-a,.3*e)]
        if i == n-1:
            ends = [(-a,-e),(a-.4,-e),(a-.16,-.86*e),(a,-.3*e),(a,.3*e),(a-.16,.86*e),(a-.4,e),(-a,e)]

        def plan(k, c):
            return [(k*u,k*y,c) for u,y in ends]
        rings(q,[plan(.96,.07),plan(.97,.16)],'5a5c62')
        rings(q,[plan(1.,.16),plan(1.,.4)],färg)
        rings(q,[plan(.985,.4),plan(.985,.68)],'smoke')
        rings(q,[plan(1.,.68),plan(1.,.76),plan(.93,.81)],färg)
        q.block(0,0,.87,.7*l,.6*w,.11,'d8d5cf')
        for k in range(5):
            u = (k-2)*.19*l
            for t in (-1,1):
                q.block(u,t*(e+.001),.54,.24,.012,.24,'honey' if (k+i)%3 else 'amber')
        q.block(-.3*l if i else .3*l,-e-.006,.43,.3,.012,.56,'cool')
        if i < n-1:
            q.block(l/2,0,.44,.08,.86*w,.62,'iron')
    x, d = paikka(s0+.5*n*l)
    p.tube((x-.24,d,z+.93),(x,d,z+1.24),.012,'iron',n=4)
    p.tube((x+.24,d,z+.93),(x,d,z+1.24),.012,'iron',n=4)


b = city_parts()
xa, xb = vstrand(SPÅR)-.1, hstrand(SPÅR)+.1
BRO = .5
q = bro(b,SPÅR,xa,xb,BRO,2.7,4,ÖVRE)
for s in (-1,1):                        # the street climbs to the bridge on both sides
    e = xa-1.6 if s < 0 else xb+1.6
    for a,c in ((0.,3.),(3.,24.)):
        z = [mix(BRO,.12,mjuk(k/3.)) for k in (a,c)]
        v = [(e+s*a,SPÅR-1.35,z[0]),(e+s*c,SPÅR-1.35,z[1]),(e+s*c,SPÅR+1.35,z[1]),(e+s*a,SPÅR+1.35,z[0])]
        b.face(v if s > 0 else v[::-1],'Asfalt')
        u = [(e+s*a,SPÅR-1.35,-.3),(e+s*c,SPÅR-1.35,-.3),(e+s*c,SPÅR-1.35,z[1]),(e+s*a,SPÅR-1.35,z[0])]
        b.face(u if s > 0 else u[::-1],'Granit')
for o in (-.62,-.34,.34,.62):
    b.block((xa+xb)/2,SPÅR+o,BRO+.012,xb-xa+3.2,.03,.02,'Plåt grå')
b.draw('Spårvägsbron',0,0,0,edge=.006)
b = city_parts()
spårvagn(b,-8.9,lambda s: (s,SPÅR-.48),BRO+.01)
b.draw('Spårvagn',0,0,0)

# --- Bridges, square and terraces ------------------------------------------------------------------

group('14  •  Holmentorget och gångbroarna')
surface('Gräs','809b4b',.93,texture=('5f7c38',(1.5,1.5,1.5),.03))
surface('Mull','6b5140',.95,texture=('4d392d',(3.,3.,3.),.02))
blommor = Batch([foliage('Blomma '+h,h) for h in ('4f7a35','6d9440','c62f3f','e2566a','f0a3a4','f6e3cf','d9902f','8a4f9a')])
slump = Random(1384)


def snitt(poly, nivå, keep):
    """The part of a polygon on one side of a depth."""
    out = []
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if keep*(b-nivå) >= 0:
            out.append((a,b))
        if (b-nivå)*(d-nivå) < 0:
            out.append((a+(c-a)*(nivå-b)/(d-b),nivå))
    return out


def platta(p, points, m, lyft=.03, steg_=1., kant=None):
    """A convex, counterclockwise patch that follows the slope of the ground."""
    lo, hi = min(d for _,d in points), max(d for _,d in points)
    k = lo
    while k < hi-1e-6:
        slab = snitt(snitt(points,k,1),min(hi,k+steg_),-1)
        if len(slab) > 2:
            p.face([(x,d,mark(x,d)+lyft) for x,d in slab],m)
        k += steg_
    if kant:
        for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
            n = max(1,round(hypot(c-a,d-b)/steg_))
            for i in range(n):
                (x,y),(u,v) = ((mix(a,c,j/n),mix(b,d,j/n)) for j in (i,i+1))
                p.tube((x,y,mark(x,y)+lyft),(u,v,mark(u,v)+lyft),.04,kant,n=4)


def blomst(p, r, n, färger=(2,3,4,2)):
    """A cushion of leaves and geraniums around a point."""
    for j in range(n):
        a, u = 2.4*j+slump.uniform(-.4,.4), slump.uniform(-.1,1.)
        out = xyz(cos(a),sin(a),0)
        c = p+out*r*sqrt(1-.8*u*u)*slump.uniform(.5,1.)+up*r*u
        t = xyz(-sin(a),cos(a),0)*r*slump.uniform(.2,.32)
        w = (out*(.4*u)+up*(1-.4*u)).normalized()*r*slump.uniform(.22,.34)
        blommor.face([c-t,c-w,c+t,c+w],slump.choice(färger) if j%5 > 1 else slump.choice((0,1)))


def blomlåda(q, u, v, z, l, färger=(2,3,4,2), b=.17):
    """A box of geraniums, its length along u."""
    q.block(u,v,z,l,b,.13,'Trädäck')
    for i in range(round(l/.13)):
        blomst(xyz(*q.point(u-l/2+(i+.5)*l/round(l/.13),v+slump.uniform(-.04,.04),z+.07)),.12,7,färger)


def gångbro(p, a, b, bue=.3, w=1., spann=1, blom=1.5, n=20, pil=.62):
    """An iron footbridge from a to b on slender arches, geraniums along its railings. Returns point(s, v)."""
    (x,d,z),(X,D,Z) = a,b
    L = hypot(X-x,D-d)
    q = Ram(p,x,d,0.,atan2(D-d,X-x))

    def höjd(t):
        return mix(z,Z,t)+4*bue*t*(1-t)
    ts = [i/n for i in range(n+1)]
    for t,s in zip(ts,ts[1:]):
        u, v, h, k = t*L, s*L, höjd(t), höjd(s)
        q.face([(u,-w/2,h),(v,-w/2,k),(v,w/2,k),(u,w/2,h)],'Trädäck')
        q.face([(u,w/2,h-.1),(v,w/2,k-.1),(v,-w/2,k-.1),(u,-w/2,h-.1)],'Smide')
        for e in (-1,1):
            o = e*(w/2+.02)
            f = [(u,o,h-.16),(v,o,k-.16),(v,o,k+.04),(u,o,h+.04)]
            q.face(f if e < 0 else f[::-1],'Smide')
            f = [(u,o,h+.04),(v,o,k+.04),(v,o-e*.06,k+.04),(u,o-e*.06,h+.04)]
            q.face(f if e < 0 else f[::-1],'Smide')
            räcke(q,(u,e*(w/2-.03),h+.02),(v,e*(w/2-.03),k+.02),.34,.17,stolpe=9.)
    for k in range(spann):                  # the arch under every span, with its struts
        a, c = k/spann, (k+1)/spann
        m = 16 if spann == 1 else 12
        for e in (-1,1):
            båge = []
            for i in range(m+1):
                t = mix(a,c,i/m)
                båge.append((t*L,e*(w/2-.05),höjd(t)-.2-pil*(2*i/m-1)**2))
            for i,(r,t) in enumerate(zip(båge,båge[1:])):
                q.tube(r,t,.035,'Smide',n=5)
                if e<0:
                    # A second strand follows the underside of the arch.
                    x,y,h = ((u+v)*.5 for u,v in zip(r,t))
                    q.tube((x,y-.021,h),(x,y-.054,h-.088),.012,'Smide',n=4)
                    lathe(q,x,y-.054,[(h-.156,.018),(h-.111,.048),(h-.061,.027)],
                          'Lin' if i%3 else 'Varp',6)
                if 0 < i:
                    q.tube(r,(r[0],r[1],höjd(r[0]/L)-.12),.014,'Smide',n=4)
            if e<0:
                for i in (3,m//2,m-3):
                    x,y,h = båge[i]
                    glows.append((q.point(x,y-.163,h-.091),3.8,.113))
        if k:
            for e in (-1,1):
                lathe(q,a*L,e*.3,[(-4.8,.17),(höjd(a)-.86,.15),(höjd(a)-.84,.2),(höjd(a)-.72,.2)],'Granit',10)
            q.block(a*L,0,höjd(a)-.66,.3,w+.1,.14,'Granit ljus')
    if blom:
        m = round(L/blom)
        for i in range(m):
            t = (i+.5)/m
            for e in (-1,1):
                r = Ram(q,t*L,e*(w/2+.12),höjd(t)+.2,0.)
                blomlåda(r,0,0,0,.72*L/m,((2,3,2,4),(4,5,3,5))[i%2])
    return lambda s,v=0.: (*q.point(s*L,v)[:2],höjd(s)+.01)


BRON = -35.6
b = city_parts()
xa, xb = vstrand(BRON)-.2, hstrand(BRON)+.2
stora_bron = gångbro(b,(xa,BRON,mark(xa,BRON)+.06),(xb,BRON,mark(xb,BRON)+.06),.5,1.05,1,1.25,30,1.25)
x, d, z = PORT
X = hstrand(1.4)+.2
lilla_bron = gångbro(b,(x,d,z-.02),(X,1.4,mark(X,1.4)+.05),.2,.86,1,1.2,12)
b.draw('Gångbroarna',0,0,0)


def torg_torn(p, x, d, z, turn, w=1.95):
    """The gate tower of 1750 from the island: an arch, a clock and a curved copper hood with a lantern."""
    q = Ram(p,x,d,z,turn)
    e, a, fot, topp = w/2, .44, .92, 1.95
    båge = [(a*cos(t),fot+a*sin(t)) for t in (pi-pi*i/12 for i in range(13))]
    for k in range(4):
        f = Ram(q,0,0,0,k*pi/2)
        if k%2 == 0:                        # the passage runs through
            for s in (-1,1):
                v = [(s*a,-e,-.5),(s*e,-e,-.5),(s*e,-e,topp),(s*a,-e,topp)]
                f.face(v if s > 0 else v[::-1],'Puts gul')
            for (u,c),(v,h) in zip(båge,båge[1:]):
                f.face([(u,-e,c),(v,-e,h),(v,-e,topp),(u,-e,topp)],'Puts gul')
            archivolt(f,0,-e-.05,fot,a,a,.12,.1,'List',12)
            for s in (-1,1):
                f.block(s*(a+.07),-e-.03,fot/2-.2,.14,.08,fot+.4,'List')
            f.block(0,-e-.07,fot+a+.1,.16,.12,.26,'List')
        else:
            f.face([(-e,-e,-.5),(e,-e,-.5),(e,-e,topp),(-e,-e,topp)],'Puts gul')
            fönster(f,0,-e,.62,.42,.78,'cool','List',.3,2)
        for s in (-1,1):                    # rusticated corners
            for i in range(9):
                c, h = (.24,.17)[i%2], .16+.36*i
                f.block(s*(e-c/2+.02),-e-.012,h,c,.05,.3,'List')
    for s in (-1,1):
        v = [(s*a,-e,-.5),(s*a,e,-.5),(s*a,e,fot),(s*a,-e,fot)]
        q.face(v[::-1] if s > 0 else v,'Puts grå')
    for (u,c),(v,h) in zip(båge,båge[1:]):
        q.face([(u,-e,c),(u,e,c),(v,e,h),(v,-e,h)],'Puts grå')
    q.block(0,0,(topp+3.4)/2+.01,w-.004,w-.004,3.4-topp,'Puts gul')
    q.block(0,0,topp+.03,w+.16,w+.16,.1,'List')
    for k in range(4):
        f = Ram(q,0,0,0,k*pi/2)
        fönster(f,0,-e,2.14,.4,.62,'honey','List',.3,2)
        # Bring the clock out beyond the cornice and separate hands from face.
        f.block(0,-e-.074,3.13,.86,.17,.78,'List')
        f.tube((0,-e-.154,3.2),(0,-e-.18,3.2),.349,'bronze',n=24)
        f.face([(.305*cos(t),-e-.193,3.2+.305*sin(t)) for t in (2*pi*i/24 for i in range(24))],'opal')
        for i in range(12):
            t = i*pi/6
            f.tube((.243*cos(t),-e-.208,3.2+.243*sin(t)),(.279*cos(t),-e-.208,3.2+.279*sin(t)),.016,'iron',n=4)
        for t,r,h in ((2.527,.17,.023),(.5236,.229,.018)):
            u, c = r*cos(t), r*sin(t)
            f.tube((0,-e-.216,3.2),(u,-e-.216,3.2+c),h,'iron',.65*h,n=6)
        polygon(f,[(-.52,3.495),(.52,3.495),(.36,3.65),(0.,3.77),(-.36,3.65)],-e-.166,.241,'List')
    q.block(0,0,3.44,w+.22,w+.22,.09,'List')
    kvadrat = [(-1,-1),(1,-1),(1,1),(-1,1)]
    rings(q,[[(r*u,r*v,c) for u,v in kvadrat] for c,r in ((3.485,1.13),(3.53,1.13),(3.66,.98),(3.9,.86),(4.14,.78),(4.34,.64),(4.5,.52),(4.56,.52))],'Koppar')
    lathe(q,0,0,[(4.56,.5),(4.62,.5),(4.63,.4)],'List',8,pi/8)
    lathe(q,0,0,[(4.6,.33),(5.24,.33)],'honey',8,pi/8)
    for i in range(8):
        t = pi/8+pi*i/4
        q.block(.37*cos(t),.37*sin(t),4.92,.09,.09,.64,'List')
    lathe(q,0,0,[(5.22,.5),(5.28,.5),(5.42,.42),(5.6,.38),(5.78,.24),(5.9,.1),(6.06,.05),(6.5,.018)],'Koppar',8,pi/8)
    lathe(q,0,0,[(6.12,.02),(6.18,.075),(6.24,.02)],'bronze',10)
    q.face([(.02,0,6.36),(.3,0,6.33),(.24,0,6.41),(.3,0,6.49),(.02,0,6.47)],'bronze')
    return q


b = city_parts()
TORN = (-6.5,-32.3)
torg_torn(b,*TORN,mark(*TORN),.17)
b.draw('Holmentornet',0,0,0,edge=.006)

# The old quay crane on the right bank.
b = city_parts()
x, d = 8.5,-21.6
q = Ram(b,x,d,mark(x,d),2.85)
lathe(q,0,0,[(-.3,.66),(.24,.66),(.28,.6),(.42,.6)],'Granit ljus',14)
lathe(q,0,0,[(.42,.3),(.5,.3),(.56,.2),(1.5,.13),(1.56,.17),(1.66,.17)],'Smide',12)
for s in (-1,1):
    q.tube((.16,s*.16,.62),(2.3,s*.05,2.6),.05,'Smide',.036,6)
    q.tube((-.1,s*.1,1.58),(2.3,s*.05,2.6),.018,'Smide',n=4)
    q.tube((-.1,s*.1,1.58),(-.62,s*.14,.66),.026,'Smide',n=4)
    lathe(q,-.3,s*.26,[(.96,.03),(.97,.03)],'Smide',6)
for i in range(1,6):
    t = i/6
    q.tube((mix(.16,2.3,t),mix(-.16,-.05,t),mix(.62,2.6,t)),(mix(.16,2.3,t+.1),mix(.16,.05,t+.1),mix(.62,2.6,t+.1)),.016,'Smide',n=4)
q.block(-.62,0,.62,.36,.5,.34,'Plåt röd')
q.tube((-.28,-.24,.98),(-.28,.24,.98),.1,'Plåt röd',n=10)
q.tube((2.3,-.06,2.6),(2.3,.06,2.6),.11,'Smide',n=10)
q.tube((2.32,0,2.56),(2.32,0,1.5),.01,'iron',n=4)
q.tube((2.24,0,1.5),(2.4,0,1.5),.03,'iron',n=5)
b.draw('Gamla kranen',0,0,0)

# --- Quays, lawns and streets --------------------------------------------------------------------


def på_kaj(side, d, o):
    """A point o metres behind the river wall."""
    return ((-1,1)[side]*o+(vstrand,hstrand)[side](d)),d


b = city_parts()
for side,runs in ((0,((-62.,-36.3),(-34.9,-13.4),(6.8,18.))),(1,((-62.,-36.3),(-26.4,.9),(1.9,18.)))):
    for lo,hi in runs:
        ds = steg(lo,hi,1.2)
        for d,e in zip(ds,ds[1:]):
            (x,_),(X,_) = på_kaj(side,d,.17),på_kaj(side,e,.17)
            räcke(b,(x,d,mark(x,d)+.12),(X,e,mark(X,e)+.12),.32,.2)
b.draw('Kajräcken',0,0,0)

b = city_parts()
gräsmattor = ([(-15.9,-29.),(-10.3,-29.6),(-10.,-26.9),(-15.6,-26.5)], [(-16.,-20.6),(-10.6,-20.9),(-10.9,-15.6),(-16.,-15.4)],      # Holmentorget
              [(9.9,-19.),(13.9,-19.5),(14.3,-14.6),(9.7,-14.2)], [(15.1,-28.6),(20.,-29.2),(20.6,-20.6),(15.4,-20.4)],                 # the park of the concert hall
              [(10.2,-26.8),(14.1,-27.2),(14.3,-20.9),(10.4,-20.6)],
              [(-13.2,-40.4),(-7.6,-41.2),(-7.3,-38.),(-13.,-37.2)], [(8.,-41.2),(16.4,-40.2),(16.2,-37.2),(7.8,-37.6)])
for poly in gräsmattor:
    platta(b,poly,'Gräs',.05,1.,'Granit ljus')
b.draw('Gräsmattor',0,0,0)


def band(p, points, lo, hi, m, lyft=.02, steg_=1.):
    """A strip between two offsets to the right of a line on the map."""
    way = []
    for (a,b),(c,d) in zip(points,points[1:]):
        n = max(1,round(hypot(c-a,d-b)/steg_))
        way += [(mix(a,c,i/n),mix(b,d,i/n)) for i in range(n)]
    way.append(points[-1])
    rows = []
    for i,(x,d) in enumerate(way):
        (a,b),(c,e) = way[max(0,i-1)],way[min(len(way)-1,i+1)]
        l = hypot(c-a,e-b)
        nx, nd = (e-b)/l, -(c-a)/l
        rows.append([(x+o*nx,d+o*nd,mark(x+o*nx,d+o*nd)+lyft) for o in (lo,hi)])
    for (a,b),(c,d) in zip(rows,rows[1:]):
        p.face([a,b,d,c],m)


b = city_parts()
gator = ([(-14.6,-64.),(-14.4,-50.),(-14.1,-37.),(-14.6,-31.)], [(11.3,-64.),(10.9,-49.4)])
for way in gator:
    band(b,way,-.75,.75,'Asfalt',.02)
    for s in (-1,1):
        band(b,way,*sorted((s*.75,s*.84)),'Granit ljus',.045)
for way in ([(-28.,-13.6),(-10.4,-13.7)], [(-28.,-49.6),(-6.4,-49.6)], [(6.2,-49.4),(28.,-48.8)]):
    band(b,way,-.62,.62,'Asfalt',.028)
for side in (0,1):                      # a smooth walk of slabs along the river
    way = [på_kaj(side,d,.95) for d in steg(-64.,-13.,1.5)]
    band(b,way,-.3,.3,'Granit ljus',.024)
b.draw('Gator och gångar',0,0,0)

# The cactus bed.
b = city_parts()
x0, d0 = -13.1,-23.6
z0 = mark(x0,d0)
lathe(b,x0,d0,[(z0-.2,1.98),(z0+.17,1.98),(z0+.2,1.94),(z0+.2,1.8),(z0+.1,1.8)],'Granit ljus',36,caps=False)
lathe(b,x0,d0,[(z0+.12,1.81),(z0+.2,1.2),(z0+.27,.5),(z0+.29,.02)],'Mull',36,caps=False)
kaktus = [surface('Kaktus '+h,h,.8) and 'Kaktus '+h for h in ('7f9a6a','a9b98f','a4414a','d9b45c','5d7f58','c9cdb4')]
for k in range(12):
    r = .3+.125*k
    n = round(2*pi*r/.125)
    for i in range(n):
        a = 2*pi*i/n
        arm = (a*6/(2*pi)+.75*k/3)%2 < 1
        m = kaktus[(2 if k%4 < 2 else 3) if arm else (0,1,5,4)[k%4]]
        z = z0+.12+.17*(1-(r/1.81)**1.4)
        lathe(b,x0+r*cos(a),d0+r*sin(a),[(z-.01,.045),(z+.035,.062),(z+.075,.02)],m,5,a)
for u,v,h in ((0.,0.,.95),(.32,.12,.6),(-.26,.2,.72),(.06,-.34,.5),(-.3,-.22,.42),(.24,.42,.5)):
    lathe(b,x0+u,d0+v,[(z0+.2,.06),(z0+.3,.075),(z0+.2+.85*h,.075),(z0+.2+h,.02)],kaktus[4],8)
for a in (.5,3.4):
    b.tube((x0,d0,z0+.62),(x0+.22*cos(a),d0+.22*sin(a),z0+.7),.045,kaktus[4],n=7)
    b.tube((x0+.22*cos(a),d0+.22*sin(a),z0+.68),(x0+.22*cos(a),d0+.22*sin(a),z0+.98),.045,kaktus[4],.03,7)
b.draw('Kaktusplanteringen',0,0,0)

# --- The terrace café ------------------------------------------------------------------------------


def parasoll(p, x, d, z, m, r=.46, stolar=3):
    p.vertical(x,d,z,z+.78,.015,'Smide',n=5)
    lathe(p,x,d,[(z+.6,r),(z+.625,r),(z+.8,.03)],m,8,pi/8)
    lathe(p,x,d,[(z,.05),(z+.25,.04),(z+.26,.17),(z+.285,.17)],'Trädäck',8)
    for i in range(stolar):
        a = .4+2*pi*i/stolar
        q = Ram(p,x+.3*cos(a),d+.3*sin(a),z,a-pi/2)
        q.block(0,0,.13,.13,.13,.025,'Trädäck')
        q.block(0,.06,.21,.13,.02,.14,'Trädäck')
        for u in (-.05,.05):
            for v in (-.05,.05):
                q.block(u,v,.06,.014,.014,.12,'Smide')


b = city_parts()
DECK = mark(8.,-30.)+.2


def däckkant(d):
    """The edge of the terrace, over the water."""
    return mix(4.05,5.4,(d+34.1)/7.4)


kant = [(däckkant(-34.1),-34.1),(9.3,-34.1),(9.3,-26.7),(däckkant(-26.7),-26.7)]
b.face([(x,d,DECK) for x,d in kant],'Trädäck')
for (a,c),(u,v) in ((kant[0],kant[1]),(kant[3],kant[0]),(kant[1],kant[2])):
    b.face([(a,c,DECK-.24),(u,v,DECK-.24),(u,v,DECK),(a,c,DECK)],'Trädäck')
for i in range(18):                     # the joints between the planks
    d = -33.9+.41*i
    b.block((däckkant(d)+9.3)/2,d,DECK+.002,9.28-däckkant(d),.018,.006,'Smide')
for i in range(6):
    d = -33.8+1.36*i
    lathe(b,däckkant(d)+.18,d,[(-4.6,.07),(DECK-.2,.07)],'Trädäck',7)
for (a,c),(u,v) in ((kant[0],kant[3]),((kant[0][0],-34.06),(8.6,-34.06))):
    räcke(b,(a+.05,c,DECK),(u+.05,v,DECK),.3,.16,stolpe=1.)
for i in range(12):
    d = -33.1+1.62*(i//3)+.2*(i%3)
    parasoll(b,däckkant(d)+.82+1.22*(i%3),d,DECK,('f3ead6','c9503f','f3ead6','e2ad55')[(3*i+i//3)%4],.5)
for d in (-33.6,-30.4,-27.2):           # a string of lamps along the water
    b.vertical(däckkant(d)+.12,d,DECK,DECK+1.05,.018,'Smide',n=5)
for a,c in ((-33.6,-30.4),(-30.4,-27.2)):
    n = 9
    pts = [(däckkant(mix(a,c,i/n))+.12,mix(a,c,i/n),DECK+1.03-.2*(1-(2*i/n-1)**2)) for i in range(n+1)]
    for u,v in zip(pts,pts[1:]):
        b.tube(u,v,.006,'iron',n=3)
    for u in pts[1:-1]:
        lathe(b,u[0],u[1],[(u[2]-.07,.012),(u[2]-.045,.032),(u[2]-.01,.012)],'opal',6)
q, h = hus(b,11.2,-30.4,DECK-.2,.12,3.,5.6,1,vägg='Tegel gult',tak='sadel',täck='Taktegel',höjd=.86,resning=.85,skorstenar=1,andel=.5,fack=.75)
for v in (-2.05,-1.2,-.35,.5,1.35,2.2):     # its glass front towards the deck
    f = Ram(q,0,0,0,-pi/2)
    f.block(-v,-1.54,.62,.74,.05,.86,'Smide')
    f.face([(-v+u,-1.57,c) for u,c in ((-.31,.24),(.31,.24),(.31,.98),(-.31,.98))],'honey')
f.block(0,-1.74,1.16,5.5,.44,.05,'c9503f')
b.draw('Forsens café',0,0,0)
q = Ram(b,0,0,0)
for (x,d),l,t in (((5.4,-33.86),1.1,0.),((7.1,-33.86),1.1,0.),((9.1,-28.4),1.2,pi/2),((9.1,-32.4),1.2,pi/2)):
    p = city_parts()
    blomlåda(Ram(p,x,d,DECK+.1,t),0,0,0,l,(2,3,5,6),.2)
    p.draw('Kaféets lådor',0,0,0)

# --- The houses in front ------------------------------------------------------------------------------

group('15  •  Husen i förgrunden')
b = city_parts()


def gård(x, d, turn, w, l, n, **k):
    return hus(b,x,d,mark(x,d),turn,w,l,n,**k)


gård(-17.7,-17.4,.1,4.6,5.2,3,vägg='Puts gul',täck='Plåt röd',butik=True)
gård(-18.6,-24.3,.1,4.6,5.,3,vägg='Puts rosa',tak='mansard',täck='Koppar',butik=True,markis=('3f6a8f','f1e6d2'))
gård(-18.3,-32.6,.1,4.4,5.6,2,vägg='Puts grädde',tak='sadel',täck='Taktegel',resning=.95)
gård(-18.6,-42.4,.1,5.2,5.,3,vägg='Puts vit',täck='Plåt svart',butik=True)
gård(-9.7,-45.4,.1,4.4,4.4,2,vägg='Puts gul',tak='sadel',täck='Taktegel',resning=1.)
gård(-10.2,-56.6,.06,5.2,5.2,3,vägg='Puts gul',tak='sadel',täck='Taktegel',resning=1.15,skorstenar=3)
gård(-6.1,-56.1,.06,2.5,4.2,2,vägg='Puts grädde',tak='platt',täck='Plåt grå',terrass=True,skorstenar=0)
gård(-18.,-56.4,.06,5.2,5.2,3,vägg='Puts rosa',tak='mansard',täck='Koppar')
gård(7.35,-56.6,.12,5.6,5.2,3,vägg='Puts grädde',tak='mansard',täck='Koppar',terrass=True,balkonger=(2,4))
gård(14.8,-56.,.12,5.6,5.2,3,vägg='Puts gul',tak='sadel',täck='Taktegel',resning=1.15,skorstenar=3)
gård(21.4,-55.4,.12,5.2,5.2,3,vägg='Puts rosa',tak='mansard',täck='Koppar')
gård(15.2,-44.8,.2,5.2,4.4,3,vägg='Puts gul',tak='mansard',täck='Taktegel',butik=True,markis=('c9503f','f1e6d2'))
gård(20.4,-42.6,.2,4.6,4.8,3,vägg='Puts rosa',täck='Plåt svart')
gård(18.4,-34.2,.2,4.6,4.4,2,vägg='Puts gul',tak='sadel',täck='Taktegel',resning=.95)
gård(23.2,-24.6,.2,4.8,5.6,3,vägg='Puts grädde',täck='Plåt röd')
gård(21.8,-14.6,.2,4.4,5.,3,vägg='Puts gul',täck='Plåt röd')
gård(21.6,1.6,.2,4.6,3.6,3,vägg='Puts gul',tak='sadel',täck='Taktegel',resning=.9)
b.draw('Husen i förgrunden',0,0,0,edge=.008)

# --- The concert hall in the old paper mill ---------------------------------------------------------------

b = city_parts()
x, d = 15.4,-7.4
q, h = fabrik(b,x,d,mark(x,d),.12,6.6,4.8,2,vägg='Tegel rött',list_='Tegel ljust',resning=0.,fack=.7,djup=.9)
lathe(q,.5,.1,[(h,2.12),(h+.42,2.12),(h+.46,2.24),(h+.54,2.24)],'Tegel ljust',32)
for i in range(16):
    a = 2*pi*(i+.5)/16
    q.tube((.5+2.1*cos(a),.1+2.1*sin(a),h+.24),(.5+2.14*cos(a),.1+2.14*sin(a),h+.24),.1,'honey',n=10)
lathe(q,.5,.1,[(h+.54,2.2),(h+.74,2.12),(h+1.02,1.84),(h+1.26,1.38),(h+1.42,.8),(h+1.48,.42)],'Koppar',32)
for i in range(16):
    a = 2*pi*i/16
    pts = [(r*1.004,c+.02) for c,r in ((h+.54,2.2),(h+.74,2.12),(h+1.02,1.84),(h+1.26,1.38),(h+1.42,.8),(h+1.48,.42))]
    for (r,c),(R,C) in zip(pts,pts[1:]):
        q.tube((.5+r*cos(a),.1+r*sin(a),c),(.5+R*cos(a),.1+R*sin(a),C),.022,'Koppar',n=4)
lathe(q,.5,.1,[(h+1.46,.4),(h+1.7,.4)],'honey',14)
lathe(q,.5,.1,[(h+1.7,.48),(h+1.74,.48),(h+1.9,.03)],'Koppar',14)
W, D, H = 4.2, 1.5, 1.42                # the glass foyer
u0, v0 = -1.5, -2.4-D
q.block(u0,v0+D/2-.1,-.4,W+.5,D+.7,.82,'Granit ljus')
for z,k in ((H,.09),(.04,.1)):
    q.block(u0,v0+D/2,z,W+.16,D+.16,k,'List')
for i in range(9):
    u = u0-W/2+i*W/8
    q.block(u,v0,H/2,.05,.06,H,'List')
    if i < 8:
        for a,c in ((.1,.68),(.74,H-.08)):
            q.face([(u+.03,v0+.01,a),(u+W/8-.03,v0+.01,a),(u+W/8-.03,v0+.01,c),(u+.03,v0+.01,c)],('honey','amber','honey','curtain')[(i+(a > .5))%4])
q.block(u0,v0,.71,W,.05,.05,'List')
for s in (-1,1):
    for i in range(4):
        v = v0+i*D/3
        q.block(u0+s*W/2,v,H/2,.06,.05,H,'List')
        if i < 3:
            c = [(u0+s*(W/2-.01),v+.03,.1),(u0+s*(W/2-.01),v+D/3-.03,.1),(u0+s*(W/2-.01),v+D/3-.03,H-.08),(u0+s*(W/2-.01),v+.03,H-.08)]
            q.face(c if s > 0 else c[::-1],'honey')
b.draw('Konserthuset',0,0,0,edge=.008)

# --- Trees ----------------------------------------------------------------------------------------------

group('17  •  Lindar och björkar')
surface('Näver','e9e5da',.7,texture=('6f6a63',(3.,3.,9.),.01))
kronor = Batch([foliage('Löv '+h,h) for h in
                ('35542f','48702f','5f8a38','7ea046','9db758','56803a','86ab4c','b0c665','416b45','5b8a4a')])
grenar, skog = city_parts(), Random(1384)
björklöv, lindlöv, lönnlöv = (5,6,3,7), (0,1,2,3), (8,9,2,6)


def lövknippe(p, r, h, ton, n, blad=.8):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+skog.uniform(-.4,.4), skog.uniform(-.85,1.)
        ut, sida = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        topp = p+ut*r*sqrt(1-.8*u*u)+up*h*u
        bas = p.lerp(topp,1.08-blad)
        mitt, t = bas.lerp(topp,.52)+up*.1*h*blad, sida*r*blad*skog.uniform(.2,.33)
        kronor.face([bas,mitt-t,topp,mitt+t],skog.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(topp,skog.uniform(.35,1.05))
            e = q+(ut*.3+sida*skog.choice((-.42,.42))+up*skog.uniform(-.3,.24))*r*blad
            w = (e-q).cross(up).normalized()*r*blad*skog.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blad
            kronor.face([q,m-w,e,m+w],skog.choice(ton[1:] if u > -.1 else ton[:2]))


def lövträd(x, d, h, ton=lindlöv, vidd=1., kvistar=24, n=12, z=None):
    z = mark(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronor,grenar)
    grenar.tube((x,d,z-.05),(x,d,z+.42*h),.026*h,'Bark',.015*h,6)
    for j in range(kvistar):
        t, a = (j+.5)/kvistar, 2.4*j+skog.uniform(-.2,.2)
        w = vidd*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            grenar.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*skog.uniform(.16,.2)*(18/kvistar)**.36
        lövknippe(xyz(*c),k*vidd,k,ton,n)
    span.finish()


def björk(x, d, h, z=None):
    """A silver birch: a white stem and fine, hanging twigs."""
    z = mark(x,d) if z is None else z
    span = TreeSpan(x,d,z,kronor,grenar)
    a, k = skog.uniform(0,6.3), skog.uniform(.01,.04)*h

    def stam(t):
        return x+k*sin(3.*t)*cos(a), d+k*sin(3.*t)*sin(a), z+h*t
    for i in range(5):
        grenar.tube(stam(.19*i-.01),stam(.19*(i+1)),.021*h*(1-.17*i),'Näver',.021*h*(.83-.17*i),6)
    for j in range(20):
        t = (j+.5)/20
        b = 2.4*j+skog.uniform(-.2,.2)
        w = h*.2*sin(pi*(.16+.76*t))**.8*(1.12-.4*t)*skog.uniform(.8,1.1)
        X, D, _ = stam(.3+.6*t)
        c = X+w*cos(b), D+w*sin(b), z+h*(.36+.58*t)
        if j%2 == 0:
            grenar.tube(stam(.22+.62*t),c,.007*h,'Näver',.003*h,3)
        lövknippe(xyz(*c),h*.092,h*.07,björklöv,6,1.)
        for i in range(3):
            v = b+skog.uniform(-1.1,1.1)
            q = xyz(c[0]+.06*h*cos(v),c[1]+.06*h*sin(v),c[2]-.01*h)
            ut, sida = xyz(cos(v),sin(v),0), xyz(-sin(v),cos(v),0)
            for _ in range(skog.randint(3,5)):
                e = q-up*.034*h+ut*skog.uniform(-.004,.01)*h
                for s in (-1,1):
                    topp = e+sida*s*.02*h-up*.016*h+ut*skog.uniform(-.008,.012)*h
                    mitt = q.lerp(topp,.55)
                    kronor.face([q,mitt-ut*.007*h,topp,mitt+ut*.007*h],skog.choice(björklöv))
                q = e
    span.finish()


def lund(namn='Lime trees'):
    """Hand the finished trees over to Blender."""
    global grenar
    grenar.draw(namn+' • branches',0,0,0)
    grenar = city_parts()
    kronor.flush(namn)['breeze'] = .34


# Along the river in front.
for x,d,h in ((-6.5,-39.3,1.9),(-6.15,-43.4,2.),(-5.95,-48.6,1.9),(6.45,-38.6,1.9),(6.05,-43.2,2.),(5.8,-47.8,1.9)):
    lövträd(x,d,h,lindlöv,.95)
for x,d,h in ((-12.8,-38.5,2.2),(-9.6,-39.4,2.),(9.4,-39.5,2.1),(12.8,-38.8,2.3),(15.2,-38.6,2.),(-13.1,-47.6,1.9),(-15.9,-46.6,2.),
              (-14.9,-52.,2.),(11.9,-52.4,2.),(12.7,-48.2,1.9),(18.2,-49.6,2.1),(-20.6,-49.8,2.2),(-15.3,-41.8,1.9)):
    lövträd(x,d,h,skog.choice((lindlöv,lönnlöv)),1.)
lund()
# Holmentorget.
for x,d,h in ((-15.4,-27.8,2.1),(-10.7,-28.,1.9),(-11.6,-16.6,2.2),(-13.8,-16.4,2.3),(-15.5,-17.3,2.1),(-11.6,-19.6,2.),(-15.3,-20.1,2.2),(-10.2,-34.6,2.),
              (-15.6,-34.4,2.1),(-15.6,-24.3,1.9)):
    lövträd(x,d,h,lindlöv,.98)
lund()
# The park of the concert hall. Low planting by the river keeps the light of the evening on the falls.
for x,d,h in ((16.4,-27.6,2.6),(18.6,-28.2,2.4),(19.6,-25.1,2.7),(16.7,-24.3,2.4),(18.4,-22.2,2.6),(13.7,-25.9,1.7),(13.9,-22.4,1.7),(13.5,-18.7,1.7),(13.4,-15.4,1.7),
              (19.6,-17.6,2.4),(17.2,-15.6,2.),(19.8,-10.4,2.3)):
    lövträd(x,d,h,skog.choice((lindlöv,lönnlöv)),1.)
for x,d,h in ((17.6,-26.,2.8),(20.4,-23.2,2.9),(16.1,-21.6,2.5),(20.6,-6.8,2.6)):
    björk(x,d,h)
lund()
# Between the mills.
for x,d,h in ((-14.6,-2.4,2.2),(-15.1,.4,2.4),(-14.5,7.2,2.3),(-16.4,9.2,2.4),(9.7,4.6,1.7),(12.2,4.,2.),(14.6,3.2,2.2),(17.,2.6,2.3),(18.6,4.4,2.2),(18.2,-.4,2.),(20.2,-3.4,2.2),(22.4,-6.2,2.4),(14.4,-1.6,1.9),(16.6,-2.2,2.),
              (18.8,-2.8,2.1),(5.9,8.4,1.6),(-20.6,-12.6,2.2),(-14.9,-11.4,2.)):
    lövträd(x,d,h,skog.choice((lindlöv,lönnlöv)),.98)
for x,d,h in ((-7.9,11.4,2.4),(-8.4,14.4,2.6),(-1.6,11.4,2.2),(.6,15.4,2.1),(10.9,7.6,2.3),(17.4,6.2,2.5),(-13.6,4.,2.6),(8.9,14.6,2.2)):
    björk(x,d,h)
lund()
# Along the tram line and the first streets of the town.
for x,d,h in ((-10.6,17.4,2.2),(-13.2,17.4,2.3),(-15.8,17.5,2.2),(-18.4,17.4,2.3),(-21.,17.5,2.4),(-23.6,17.4,2.2),(-20.4,9.6,2.5),(-23.,11.2,2.4),(-11.6,21.8,2.1),(-15.,21.9,2.2),
              (-18.6,21.8,2.3),(-22.4,21.9,2.2),(12.4,17.4,2.2),(15.,17.3,2.3),(17.8,17.4,2.2),(20.6,17.5,2.3),(23.6,17.4,2.4)):
    lövträd(x,d,h,skog.choice((lindlöv,lönnlöv)),1.05,16,10)
lund()

# --- On the water and in the square ----------------------------------------------------------------------

group('18  •  Människor och ljus')
r = Random(1917)


def figur(p, x, d, z, h, tyg, byxor='39506a', hud='ebad87', hår='49342a', mössa=None):
    """One person. mössa is the colour of a cap."""
    for s in (-1,1):
        p.tube((x+s*.06*h,d,z),(x+s*.027*h,d,z+.45*h),.041*h,byxor,n=4)
    p.vertical(x,d,z+.388*h,z+.81*h,.108*h,tyg,.141*h,6)
    p.vertical(x,d,z+.81*h,z+.96*h,.061*h,hud,.085*h,6)
    p.vertical(x,d,z+.92*h,z+h,.095*h,hår,.067*h,6)
    if mössa:
        lathe(p,x,d,[(z+.95*h,.1*h),(z+.985*h,.1*h),(z+1.01*h,.15*h),(z+1.04*h,.13*h)],mössa,8)


def kajak(p, x, d, a, m, l=2.3):
    """A kayak with its paddler."""
    q = Ram(p,x,d,NEDRE+.03,a)
    k = l/2
    rings(q,[[(k*u*t,.23*v*t,c) for u,v in ((-1,0),(-.72,-.55),(-.3,-1),(.3,-1),(.72,-.55),(1,0),(.72,.55),(.3,1),(-.3,1),(-.72,.55))]
             for c,t in ((-.08,.86),(.05,1.),(.13,.93),(.16,.7))],m)
    lathe(q,-.05,0,[(.155,.2),(.2,.2),(.2,.15),(.14,.15)],'iron',12,caps=False)
    q.vertical(-.05,0,.14,.52,.13,'e2862f',.17,8)
    q.vertical(-.05,0,.52,.6,.06,'ebad87',.06,7)
    lathe(q,-.05,0,[(.58,.07),(.66,.095),(.74,.08),(.78,.03)],'f1efe8',8)
    for s in (-1,1):
        q.tube((-.05,s*.16,.46),(.2,s*.27,.4+.1*s),.035,'e2862f',.028,5)
    q.tube((.2,-.66,.2),(.2,.66,.62),.018,'Trädäck',n=5)
    for s in (-1,1):
        c = (.2,s*.78,.41+.24*s)
        q.face([(.13,s*.62,.41+.195*s),(.27,s*.62,.41+.195*s),(.29,s*.92,.41+.285*s),(.11,s*.92,.41+.285*s)][::s],'f1c33a')
        q.face([(.13,s*.62,.4+.195*s),(.27,s*.62,.4+.195*s),(.29,s*.92,.4+.285*s),(.11,s*.92,.4+.285*s)][::-s],'f1c33a')


def and_(p, x, d, z, a, k=1., m='a59a8a', huvud='2f5d46'):
    q = Ram(p,x,d,z,a)
    rings(q,[[(k*u*t,k*v*t,k*c) for u,v in ((-.17,0),(-.1,-.07),(.04,-.085),(.12,-.05),(.14,0),(.12,.05),(.04,.085),(-.1,.07))] for c,t in ((-.02,.8),(.04,1.),(.09,.7))],m)
    q.vertical(k*.11,0,k*.06,k*.15,k*.032,huvud,k*.04,6)
    q.vertical(k*.11,0,k*.15,k*.2,k*.045,huvud,k*.03,6)
    q.block(k*.175,0,k*.165,k*.07,k*.035,k*.018,'e2a23a')


b = city_parts()
kajak(b,-1.8,-39.6,1.15,'c9402f')
kajak(b,1.1,-43.4,1.8,'e9b52f')
for x,d,a in ((2.7,-39.2,2.6),(3.15,-38.7,2.4),(2.3,-38.6,2.9),(2.9,-39.9,2.2),(-3.,-46.6,.6),(-2.6,-47.2,.4),(-2.2,-46.4,.9),(-1.9,-32.6,3.4),(-1.4,-32.2,3.),
              (-4.4,9.8,.3),(-4.9,10.4,.6),(8.2,10.2,2.8)):
    and_(b,x,d,(NEDRE if d < 0 else ÖVRE)+.02,a,1.35,*(('a59a8a','2f5d46'),('8d7355','8d7355'))[r.random() < .4])
for x,d,k in ((-4.6,-24.9,1.),(1.9,-24.6,-1.)):      # anglers on the boulders below the great fall
    sten(b,x,d,NEDRE,.5,.42,.46,stenar)
    figur(b,x,d,NEDRE+.45,.4,('4a595f','5e7f63','8c5a3a')[int(k+x)%3],'443b3a','c1845a','6b5a3a','6b5a3a')
    b.tube((x+.05*k,d-.05,NEDRE+.76),(x+1.05*k,d-.55,NEDRE+1.35),.011,'iron',.005,4)
    b.tube((x+1.05*k,d-.55,NEDRE+1.35),(x+1.2*k,d-.75,NEDRE+.03),.003,'d8dfe0',n=3)
b.draw('Kajaker, änder och metare',0,0,0)

b = city_parts()


def cykel(p, x, d, z, a, m):
    q = Ram(p,x,d,z,a)
    for u in (-.13,.13):
        ring = [(u+.083*cos(t),0,.09+.083*sin(t)) for t in (2*pi*i/10 for i in range(11))]
        for c,e in zip(ring,ring[1:]):
            q.tube(c,e,.009,'iron',n=3)
    for c,e in (((-.13,0,.09),(-.06,0,.2)),((-.06,0,.2),(.1,0,.2)),((-.06,0,.2),(-.01,0,.08)),((-.01,0,.08),(.1,0,.2)),((-.01,0,.08),(-.13,0,.09)),((.13,0,.09),(.09,0,.25))):
        q.tube(c,e,.01,m,n=4)
    q.block(-.065,0,.235,.07,.035,.02,'iron')
    q.tube((.09,-.06,.25),(.09,.06,.25),.009,'iron',n=4)


def bänk(p, x, d, a):
    q = Ram(p,x,d,mark(x,d)+.02,a)
    q.block(0,0,.17,.7,.2,.03,'Trädäck')
    q.block(0,.11,.31,.7,.03,.15,'Trädäck')
    for u in (-.27,.27):
        q.block(u,.01,.08,.04,.2,.17,'Smide')


for x,d,a in ((-10.9,-24.6,-pi/2),(-10.9,-22.6,-pi/2),(-13.9,-26.1,pi),(-12.3,-26.1,pi),(-13.,-21.1,0.),(-7.2,-36.9,.2),(-5.75,-41.4,pi/2-.05),(-5.5,-45.8,pi/2-.05),
              (5.6,-40.8,-pi/2+.05),(5.35,-45.4,-pi/2+.05),(9.2,-16.4,-pi/2),(9.1,-18.4,-pi/2),(9.6,-24.4,-pi/2),(15.4,-19.4,.1),(12.,-13.4,.1),(14.7,-24.,pi/2),(-9.6,-19.,pi/2)):
    bänk(b,x,d,a)
for i in range(9):                      # bicycles in the rack beside the gate, and a few that lean on the railings
    cykel(b,-8.2-.24*i,-31.2+.03*i,mark(-9.,-31.),1.75,('c9402f','34506b','2d3136','e9b52f','5e7f63','f1efe8')[(5*i)%6])
for x,d,a,m in ((-5.05,-38.4,1.5,'c9402f'),(4.95,-38.2,1.6,'34506b'),(7.15,-24.4,1.4,'5e7f63'),(-4.75,-44.,1.5,'e9b52f'),(4.55,-43.,1.5,'2d3136')):
    cykel(b,x,d,mark(x,d)+.02,a,m)
for x,d in ((-6.3,-36.),(-5.9,-35.6),(-6.6,-35.5),(-5.6,-36.2),(-7.,-36.1),(5.9,-36.),(6.3,-35.6),(6.6,-36.1),(-12.2,-30.4),(-12.6,-30.8),(-11.8,-30.8)):
    z = mark(x,d)+.03                   # students of the campus in their white caps
    figur(b,x,d,z,r.uniform(.35,.4),r.choice(('f1efe8','f4d9d3','39506a','f1efe8','2d3548')),r.choice(('293445','f1efe8','39506a')),'ebad87',r.choice(('c9a279','49342a','8c5a3a')),'fbfaf6')
cykel(b,-7.5,-35.9,mark(-7.5,-36.)+.02,.4,'34506b')
cykel(b,7.1,-35.8,mark(7.,-35.8)+.02,2.9,'c9402f')
b.draw('Bänkar och cyklar',0,0,0)
bilar = Random(33)
lack = ('e9e6df','8f959b','34506b','a63a32','2d3136','c9b48a','55705c')
for x,d,a in ((-14.1,-55.,1.57),(-14.9,-47.,-1.57),(-13.75,-42.,1.55),(-14.75,-37.5,-1.57),(11.4,-57.,1.6),(10.75,-52.4,-1.6),(-18.4,-49.9,0.),(-9.4,-49.3,3.14),(9.4,-49.6,0.),
              (16.6,-48.8,3.14),(-17.4,-13.9,0.),(-12.6,-13.4,3.14)):
    saloon('Bil',x,d,mark(x,d)+.035,.95,a,bilar.choice(lack))


def flagga(x, d, z, h, w=.95):
    """The Swedish flag on a white pole."""
    p = city_parts()
    p.vertical(0,0,0,h,.022,'f3efe6',.014,6)
    lathe(p,0,0,[(h,.03),(h+.05,.03),(h+.07,.005)],'bronze',6)
    p.draw('Flaggstång',x,d,z)
    p, cols, rows, k = city_parts(), 16, 10, .625

    def at(i, j):
        u = i/cols
        return .02+w*u, .05*w*sin(7.*u+.5*j/rows)*u**.6, h-.04-k*w*j/rows-.06*w*u*u
    for i in range(cols):
        for j in range(rows):
            m = 'f6c62f' if 5 <= i < 7 or 4 <= j < 6 else '1f5fa8'
            p.face([at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)],m)
    ob = p.draw('Svenska flaggan',x,d,z)
    ob['breeze'] = 1


flagga(*hus_topp,1.3)
flagga(-15.2,-30.6,mark(-15.2,-30.6),3.4,1.15)
flagga(9.,-12.6,mark(9.,-12.6),3.,1.05)

# People.
kläder = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
folk = []
for d in steg(-61.,-13.6,1.5):
    for side in (0,1):
        if r.random() < .62 and not (side == 1 and -34.6 < d < -26.) and not (side == 0 and -34.8 < d < -30.4):
            x, _ = på_kaj(side,d,r.uniform(.6,1.3))
            folk.append((x,d,mark(x,d)+.03,r.choice((1,2,2,3))))
for _ in range(9):
    folk.append((*stora_bron(r.uniform(.06,.94),r.uniform(-.22,.22)),r.choice((1,1,2))))
folk += [(*lilla_bron(t),n) for t,n in ((.3,2),(.66,1))]
for i in range(8):
    d = r.uniform(-33.4,-27.2)
    folk.append((däckkant(d)+r.uniform(.4,3.7),d,DECK+.01,r.choice((1,2))))
for x,d,n in ((-14.4,-25.1,2),(-11.4,-25.6,3),(-15.,-22.3,2),(-11.,-21.6,2),(-10.2,-26.,1),(-8.6,-29.2,2),(-13.6,-31.6,2),(-9.6,-21.2,2),(-9.9,-17.2,2),(-12.6,-14.6,2),(-16.4,-30.6,2),
              (-9.4,-15.,3),(-16.6,-22.,1),(9.2,-13.4,2),(10.6,-12.6,3),(12.6,-12.4,2),(14.2,-12.8,2),(16.4,-12.4,1),(9.4,-9.6,2),(11.4,-8.8,2),(8.7,-6.,1),(9.2,-20.2,2),(14.8,-19.9,2),
              (14.7,-26.4,2),(13.4,-29.2,2),(14.2,-33.4,1),(16.4,-35.8,2),(12.2,-35.6,2),(9.8,-36.2,2),(9.4,2.,2),(10.6,1.6,2),(13.4,.6,2),(16.2,.2,1),(12.6,6.8,2),(16.4,5.,2),(-8.6,-1.,0),
              (-15.2,-4.8,2),(-14.2,-8.6,2),(-13.9,-12.,2),(5.4,8.4,2),(2.9,9.4,1),(-7.7,16.6,2),(-9.,16.4,2),(-15.6,-10.2,1),(-12.4,-41.6,2),(-9.2,-42.4,2),(-16.4,-38.6,1),
              (-13.2,-49.,2),(-9.,-50.4,2),(-7.2,-50.6,2),(5.9,-50.2,2),(8.9,-48.4,2),(12.9,-51.,2),(7.2,-42.,2),(8.4,-44.,2),(12.2,-41.6,2),(17.4,-39.4,2)):
    if n:
        folk.append((x,d,mark(x,d)+.03,n))
strollers('Norrköpingsbor',11,folk,kläder,.37)

# Beds of flowers.
for x,d,w,a in ((-11.1,-30.,1.4,0.),(-13.2,-14.9,1.6,0.),(10.9,-25.8,1.6,.1),(12.6,-24.,1.8,.5),(11.2,-22.,1.6,-.2),(10.8,-18.2,1.6,.1),(12.2,-16.4,1.6,.4),(10.4,-15.2,1.2,.1),(8.6,-35.4,1.2,0.),
                (15.,-31.6,1.4,.2),(-8.6,-36.9,1.2,0.),(16.6,-12.9,1.4,.1),(18.6,-13.2,1.4,.1)):
    city_planter(x,d,mark(x,d)+.03,w,.42,.2,rot=a)
blommor.flush('Gångbroarna • flower boxes')

# Lamps.
p = city_parts()
for d in (-60.5,-52.,-46.8,-40.6,-26.2,-20.4,-15.):
    x, _ = på_kaj(0,d,.5)
    lykta(p,x,d,mark(x,d),1.4,watt=42.)
for d in (-60.5,-52.,-46.4,-40.4,-23.4,-17.6,-10.8,-5.6):
    x, _ = på_kaj(1,d,.5)
    lykta(p,x,d,mark(x,d),1.4,watt=38.)
for t in (.02,.35,.65,.98):
    x, d, z = stora_bron(t,-.46)
    lykta(p,x,d,z,1.15,watt=20. if .1 < t < .9 else 0.)
for x,d,w in ((-11.1,-26.3,42.),(-15.1,-26.,42.),(-11.,-21.2,0.),(-15.2,-21.2,42.),(-16.2,-30.6,42.),(-13.2,-34.6,42.),(-9.6,-14.4,42.),(-15.,-14.3,40.),(9.5,-20.,0.),(14.6,-20.,42.),(14.8,-29.6,42.),
              (12.,-13.6,42.),(17.4,-13.8,40.),(13.4,-35.6,42.),(-13.3,-44.8,42.),(-13.4,-52.4,40.),(10.2,-47.6,42.),(10.6,-52.6,40.),(9.6,3.4,40.),(13.,1.6,42.),(17.4,.8,40.),(-14.3,-4.4,40.),(-14.6,3.2,40.),
              (5.6,8.,38.),(-7.7,13.,40.),(10.2,9.2,38.),(16.6,6.,0.)):
    lykta(p,x,d,mark(x,d),1.5,watt=w)
for x in (-5.2,-1.6,2.6,6.4):
    lykta(p,x,SPÅR-1.24,BRO+.08,1.5,watt=26. if x in (-5.2,6.4) else 0.)
for x in (-11.,-16.,-21.,13.,18.,23.):
    lykta(p,x,SPÅR-1.6,mark(x,18.),1.6,watt=40. if abs(x) < 17 else 0.)
p.draw('Lyktor',0,0,0)
for (x,d,z),watt,storlek in glows:
    lamp('Norrköping • lykta',xyz(x,d,z),watt,storlek,'ffc47c')
for x in (-6.,-2.7,.6,3.9,7.2):
    d = -16.2+hästsko((x+8.6)/17.)
    lamp('Fallen • ljus',xyz(x,d,-2.35),9.,.78,'74deff' if sin(.876*x+.48)<0 else 'bb8dff')
for x,d,z,X,D,Z,watt in ((-2.6,-8.6,-1.2,-1.9,-6.7,4.4,260.),(7.7,-3.4,.2,2.6,-2.6,4.6,760.),(8.8,3.,.4,4.2,3.6,5.6,560.),(-7.,.2,.4,-3.6,-1.4,4.2,420.),(-5.9,-35.2,-1.1,-6.4,-33.2,2.6,60.)):
    lamp('Strykjärnet • strålkastare',xyz(x,d,z),watt,.3,'ffd9a4',xyz(X,D,Z))

# --- The town behind the mills ----------------------------------------------------------------------

group('30  •  Staden och Glan')
bd.air(day='a3c4e2',evening='aa9fc0')
SJÖ = kurva([(-60,150),(-17,150),(-13,108),(-9.4,72),(-7.6,60),(-4.4,57),(1.5,57),(4.6,56),(9.2,58),(12.6,76),(16,108),(19,150),(60,150)])      # the near shore of the lake, by u
bd.water('Glan',near=52.,far=176.,level=town.base(52.)-.3,top=.3895,deep='4a7a90',haze=(.1,.3),sky=.45,glitter=3.)
bd.hills('Tylöskogen',[(-40,1.5),(-30,1.7),(-22,1.35),(-15,1.2),(-10,.95),(-6,.74),(-2,.7),(3,.86),(8,1.1),(13,1.5),(18,1.95),(24,2.2),(40,2.4)],
         d=214.,foot=.3897,haze=.5,seed=5,detail=.7,canopy=.05)
bd.hills('Vånga skogar',[(-40,1.05),(-28,1.1),(-20,.84),(-13,.62),(-8,.42),(-4,.16),(0,-.2),(4.4,-.2),(5.6,.2),(8,.5),(12,.9),(16,1.3),(21,1.6),(26,1.8),(40,1.9)],
         d=194.,foot=.3898,haze=.34,seed=9,canopy=.1,mist=.08)
bd.hills('Kolmården',[(-40,-.3),(8,-.3),(9.4,.24),(11.5,.62),(14.5,.9),(18,1.16),(23,1.35),(40,1.5)],d=178.,foot=.3905,haze=.2,seed=7,canopy=.13,mist=.06)


def uppströms(i, j):
    """The river above the mill pond bends to the left between its trees."""
    d = 25.5+1.1*i
    x = mix(vstrand(d)-.1,hstrand(d)+.1,(12-j)/12)
    return xyz(x,d,ÖVRE+town.ground(0.,d)-.1)


grid_mesh('Motala ström • mot Himmelstalund',23,12,uppströms,'Fjord')
äng = bd._matter('7f8f56',town.haze,town.sky,shade=.72,grain=1.1)
for side,edge in ((-1,vstrand),(1,hstrand)):
    vs, fs = [], []
    ds = steg(22.2,51.,1.1)
    for d in ds:
        k = town.size(d)
        for o,z in ((-.05,-.6),(.25,-.03),(1.6,-.03),(5.2,-.05)):
            x = edge(d)+side*o*k
            vs.append(xyz(x,d,town.ground(x,d)+z*k))
    fs = [(i*4+j,i*4+j+1,i*4+j+5,i*4+j+4)[::side] for i in range(len(ds)-1) for j in range(3)]
    mesh('Plain',vs,fs,äng,True)
r = Random(262)
for side,edge in ((-1,vstrand),(1,hstrand)):
    for d in steg(25.5,51.,.8):
        for _ in range(2):
            k = town.size(d)
            if r.random() < .72:
                town.tree(edge(d)+side*r.uniform(.5,2.8)*k,d+r.uniform(-.5,.5),r.uniform(.34,.6)*k)


def på_land(x, d):
    k = 3.3*town.size(d)
    u = x*lens.scale(d)
    return d > 21.8+.02*abs(x) and d < SJÖ(u)-1. and not vstrand(d)-k < x < hstrand(d)+k


# The tree-lined promenades that circle the old town.
town.avenue([(16.4,22.6),(18.6,46.),(20.5,72.),(21.,112.)],1.5)
town.avenue([(-20.6,22.6),(-22.6,46.),(-24.,72.),(-24.6,112.)],1.5)
town.avenue([(-48.,40.),(-26.,42.),(-19.,41.)],1.4)
town.avenue([(5.,41.),(18.,42.),(48.,39.)],1.4)
# Real landmarks, some of them moved into the picture: town hall, St Olai, Hedvig, Matteus and the board mill by the lake.
rådhus = bd.tower(5.6,.86,wall='9a4b38',trim='stone',head='tiers',cap='copper',storeys=5)
q = Ram(rådhus,-1.7,.35)
q.block(0,0,.55,2.56,1.4,1.1,'9a4b38')
q.block(0,0,1.1,2.68,1.52,.06,'ece4d4')
rings(q,[[(-a,-c,z),(a,-c,z),(a,c,z),(-a,c,z)] for a,c,z in ((1.36,.78,1.13),(.66,.05,1.72))],'4f6f66')
for i in range(8):
    for z in (.2,.64):
        u = -1.1+.315*i
        q.face([(u+a,-.71,z+c) for a,c in ((-.07,0),(.07,0),(.07,.28),(-.07,.28))],('honey','cool','smoke')[(3*i+round(2*z))%3])
town.put(rådhus,*town.spot(-5.3,.4285),.2,name='Rådhuset',haze=.03,flood=.4)
town.put(bd.church(5.6,1,wall='ecd9a8',trim='stone',roof='5a5c62',cap='copper',head='helm',nave=.8),*town.spot(8.05,.4315),-.5,name='Hedvigs kyrka',haze=.03,flood=.4)
town.put(bd.church(5.2,1,wall='f1e6d0',trim='stone',roof='8c4236',cap='copper',head='onion',nave=.8),*town.spot(-12.2,.4295),.6,name='S:t Olai',haze=.03,flood=.4)
town.put(bd.church(5.4,1,wall='brick',trim='stone',roof='5a5c62',cap='copper',head='spire',nave=.8),*town.spot(15.6,.4275),-.4,name='Matteus kyrka',haze=.05,flood=.4)
bruk = city_parts()
for u,w,l,h,m in ((0,5.2,2.6,1.5,'d8d5cc'),(-3.4,2.2,2.2,2.3,'b9c2c4'),(3.4,1.8,2.,1.1,'c98563')):
    bruk.block(u,0,h/2,w,l,h,m)
    bruk.block(u,0,h+.04,w+.1,l+.1,.08,'8b9198')
    for i in range(round(w/.5)):
        bruk.block(u-w/2+(i+.5)*w/round(w/.5),-l/2-.01,.6*h,.3,.03,.2,'smoke' if i%3 else 'honey')
town.put(bruk,*town.spot(12.2,.4125),.15,name='Fiskeby bruk',haze=.2,scale=.8)
x, d = town.spot(13.3,.4125)
town.put(bd.chimney(4.4,bands=None,tone='c9bdb0',lights=False,steam=2.2),x,d,0.,name='Fiskeby skorsten',haze=.2)


def kvarter(x, d):
    """Town, then newer estates. Towards the lake it opens into parks and fields."""
    u, val = x*lens.scale(d), town.rng.choice
    if -9.4 < u < 13.4 and d > 41:
        return val(('field','park','field','villas'))
    if d < 56:
        return val(('quarter','quarter','old'))
    return val(('estate','quarter','park','villas')) if d < 84 else val(('field','field','copse','village'))


town.fill(kvarter,where=på_land,fit=True,apron=.5,
          walls=('ecc06c','f0dcb0','e6b257','efe6d6','d9a07c','f3e2b8','c98a6c'),roofs=('a0503c','5a5c62','8c4236','74504a','6f9a86'),
          roof=('gable','hip','flat'),lamps=5,lit=.32,glow=.8)
town.stats()
