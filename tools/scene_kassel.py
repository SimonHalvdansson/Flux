"""Kassel from the air behind the Hercules, down the axis of the Bergpark to the city.

The camera looks to 85 degrees from above the woods on the Karlsberg, south-west of the monument. The axis
(95 degrees in life) starts under the pyramid and leaves to the upper right in one dead straight line: cascades,
Neptune's basin, the Great Fountain, the palace, Wilhelmshoeher Allee and the city centre. A view exactly down the
axis would hide all of it behind the Oktogon. So the statue shows its back and the Oktogon its west side, with the
north-west and south-west sides to the left and right of it.

Left of the axis stands the aqueduct, right of it the Teufelsbruecke and the Loewenburg, as on the map. The
castle, the station, the churches and the Hoher Meissner (12 degrees right of the axis) are pulled in to the picture.
The Karlsaue with the documenta hall, the Orangery and the Fulda lies much closer than in life, or houses hide it.
One metre here is about 6.5 m at the monument and grows to some 30 m at the palace.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_material
from civic import lathe, saloon, strollers, tricolour
from country_homes import Frame, finish
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline, aim = 15.5, 5.
slope = radians(incline)
aim_camera(xyz(0,-focus*cos(slope),aim+focus*sin(slope)),incline,480)
import backdrop as bd

lens = bd.Lens()
tau = radians(10.8)
hx, hd = -4.6, .8
schraeg = -degrees(tau)


def achse(r, t=0.):
    """r metres down the axis from the middle of the Oktogon and t metres to its right."""
    return hx+r*sin(tau)+t*cos(tau), hd+r*cos(tau)-t*sin(tau)


def lage(x, d):
    u, v = x-hx, d-hd
    return u*sin(tau)+v*cos(tau), u*cos(tau)-v*sin(tau)


def glatt(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- Ground: the plateau, the steep edge below the monument, the park and the plain ----------------
TAL = -12.05
gang = ((-120,1.8),(-60,1.1),(-40,.55),(-20,0.),(4.,0.),(8.,-3.2),(12,-4.21),(20,-5.43),(30,-6.85),(40,-8.32),
        (45,-9.14),(53.5,-10.67),(60.,-11.85),(62.,TAL),(200,TAL))
_fein = np.arange(-120.,120.,.1)
_kern = np.exp(-np.linspace(-2.2,2.2,45)**2)
_lauf = np.convolve(np.pad(np.interp(_fein,*zip(*gang)),22,mode='edge'),_kern/_kern.sum(),'valid')


def lauf(r):
    return float(np.interp(r,_fein,_lauf))


def frei(r, t):
    """1 on the built axis, 0 in the woods beside it."""
    if r < 0:
        return 1-glatt((hypot(r,t)-6.)/5)
    return max(1-glatt((abs(t)-4.2)/4.),1-glatt((hypot(r,t)-6.)/5),(1-glatt((abs(t)-6.5)/4))*glatt((r-47)/5))


WEIHER = -15.4,-15.6,3.1,2.2


def boden(x, d):
    r, t = lage(x,d)
    wild = 1-frei(r,t)
    z = lauf(r)
    z += wild*(.42*sin(.31*x+.2*d)*sin(.23*d-.17*x+1.)+.16*sin(.7*x-.4*d)*sin(.5*d+.3*x))
    # A wooded shoulder behind the monument on the left, a hollow on the right.
    z += 1.7*glatt((-x-10.)/9)*exp(-((d-16)/17)**2)
    z -= 1.1*glatt((x-4.)/10)*glatt((d+20)/22)
    w = glatt((d-51.)/10.5)
    return z*(1-w)+TAL*w-.4*glatt((d-62.35)/1.1)


SPIEGEL = min(boden(WEIHER[0]+u*WEIHER[2],WEIHER[1]+v*WEIHER[3]) for u,v in ((1,0),(-1,0),(0,1),(0,-1)))-.02


# Level plots: visitor centre, restaurant.
EBENEN = [(5.4,-24.4,4.4,2.6,boden(5.4,-24.4)),(-14.6,3.8,3.2,2.6,boden(-14.6,3.2)+.05),
          # The slope is cut back round the two basins on the axis.
          (*achse(44.6),2.9,2.,lauf(44.6)-.04),(*achse(54.2),2.8,2.3,boden(*achse(54.2))-.02)]


def hoehe(x, d):
    """The hillside with the hollow of the pond in the woods."""
    z = boden(x,d)
    for a,b,w,l,level in EBENEN:
        q = hypot((x-a)/w,(d-b)/l)
        if q < 1.6:
            z += (level-z)*(1-glatt((q-1.)/.6))
    r, t = lage(x,d)
    if 7.6 < r < 43.4 and abs(t) < 2.5:
        # The bed of the cascade lies below its steps.
        z -= .42*(1-glatt((abs(t)-2.1)/.3))*glatt((r-7.6)/.7)*(1-glatt((r-42.6)/.8))
    q = hypot((x-WEIHER[0])/WEIHER[2],(d-WEIHER[1])/WEIHER[3])
    if q > 1.75:
        return z
    rand = 1-glatt((q-1.06)/.66)
    return z*(1-rand)+(SPIEGEL+.1)*rand-.42*(1-glatt((q-.72)/.3))


# --- Materials -----------------------------------------------------------------------------------
group('09  •  Tuff, Kupfer und Schlossputz')


def mauerwerk(name, tone, shade, joint, grid, *, seam=.075, bump=.05, contrast=.42, grain=(1.3,1.3,1.7)):
    """Rough blocks of tuff of uneven size, laid roughly in courses."""
    mat = surface(name,tone,.93,texture=(shade,grain,.03))
    g = bd._Graph(mat)
    base = g.bs.inputs['Base Color'].links[0].from_socket
    rough = g.bs.inputs['Normal'].links[0].from_socket
    at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],grid,operation='MULTIPLY').outputs[0]
    blocks, seams = g.node('TexVoronoi',at), g.node('TexVoronoi',at,feature='DISTANCE_TO_EDGE')
    for n in (blocks,seams):
        n.inputs['Scale'].default_value = 1.
        n.inputs['Randomness'].default_value = .82
    each = g.node('SeparateColor',blocks.outputs['Color']).outputs[0]
    line = g.node('MapRange',seams.outputs['Distance'],.012,seam,0.,1.).outputs[0]
    tint = g.blend(each,(1-contrast,)*3+(1.,),(1.12,1.09,1.04,1.))
    stone = g.blend(1.,base,tint,'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(line,color(joint),stone))
    relief = g.node('Bump')
    relief.inputs['Strength'].default_value, relief.inputs['Distance'].default_value = .75, bump
    g.set(relief.inputs['Height'],g.math('ADD',line,g.math('MULTIPLY',each,.6)))
    g.set(relief.inputs['Normal'],rough)
    g.set(g.bs.inputs['Normal'],relief.outputs[0])
    return mat


city_bond(surface('Tuff','ac9a80',.92,texture=('7b6a57',(1.9,1.9,2.4),.025)),course=.135)
mauerwerk('Grottenwerk','9d8b75','65574a','4a4037',(2.7,2.7,3.8),seam=.07,bump=.07,contrast=.42)
city_bond(surface('Tuffquader','b3a086',.9,texture=('85735e',(1.5,1.5,1.9),.025)),course=.17)
surface('Tuff hell','c2b092',.88,texture=('978571',(3.,3.,3.6),.02))
surface('Tuffbrocken','a08d76',.95,texture=('5f5143',(2.6,2.6,3.),.08))
surface('Fels','9a8d7c',.95,texture=('5c5147',(2.2,2.2,2.6),.08))
surface('Plattform','bfac8f',.9,texture=('99876f',(2.2,2.2,2.2),.01))
surface('Grotte','2b231e',.95)
surface('Arkade','3f2c20',.9,texture=('2c1f18',(1.4,1.4,.9),.01),glow=4.)
surface('Kupfergrün','83b49d',.46,.35,('437663',(4.2,4.2,3.),.012))
surface('Kies','dcc69e',.94,texture=('c0a87e',(4.,4.,4.),.006))
surface('Waldweg','cdb48c',.95,texture=('aa9168',(2.4,2.4,2.4),.01))
surface('Asphalt','a39a90',.88,texture=('8a8178',(3.,3.,3.),.004))
surface('Rasen','8fae52',.95,texture=('6f9140',(2.,2.,2.),.02))
surface('Heu','d9bb68',.95,texture=('a98840',(6.,6.,6.),.03))
surface('Strich','efe9da',.8)
surface('Schlossputz','efd9ae',.74,texture=('d9bd8a',(4.,4.,5.),.004))
surface('Fensterglas','5d6f7b',.2,.35,('43535f',(3.,3.,3.),.001))
# Lit rooms: plain glass by day, warm from dusk to dawn.
KALT, WARM = city_material('cool'), surface('Fensterlicht','6a7a84',.2,.35,('4d5d69',(3.,3.,3.),.001),1.)
_licht = WARM.node_tree.nodes['Principled BSDF']
_licht.inputs['Emission Color'].default_value = color('ffb55c')
for _frame,_phase in moments:
    key(_licht.inputs['Emission Strength'],'default_value',dict(night=1.5,dusk=1.15,evening=.62,dawn=.75,day=0.)[_phase],_frame)
surface('Schloss hell','fbeed2',.7,texture=('e4d1ac',(5.,5.,6.),.003))
surface('Schlossdach','8b929c',.5,.25,('6d747f',(3.,3.,3.),.004))
surface('Sichtbeton','cfcac0',.82,texture=('b2ada4',(1.8,1.8,2.6),.008))
surface('Lärche','b98a5c',.8,texture=('8f6540',(9.,9.,1.6),.01))
surface('Gastputz','f3e6cd',.8,texture=('dfcba8',(3.,3.,3.),.004))
surface('Mastgrau','70787c',.5,.5)
surface('ICE weiß','f6f5f1',.32,.1)
surface('ICE rot','d3232c',.4)
surface('ICE Glas','27323a',.16,.4)
surface('Schotter','9a8d82',.95,texture=('7d7168',(5.,5.,5.),.01))
surface('Bus blau','2e6fb0',.35,.1)
city_pantiles('Ziegelrot','c2583a','94402b',rib=.16,course=.12)
city_bond(surface('Burgschiefer','6b7484',.55,.12,('4c5463',(5.,5.,9.),.006)),course=.09)
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .016
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .09
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b6073'),color('5fa0ab')


def gischtwasser():
    """Water of the cascades. It breaks into foam where the mesh says so, in streaks along its way."""
    mat = surface('Whitewater','2f6476',.1)
    g = bd._Graph(mat)
    way = g.node('Attribute',attribute_name='Lauf').outputs['Vector']
    share = g.node('Attribute',attribute_name='Gischt').outputs['Fac']

    def noise(scale, detail):
        at = g.node('VectorMath',way,scale,operation='MULTIPLY').outputs[0]
        n = g.node('TexNoise',at)
        for k,v in (('Scale',1.),('Detail',detail),('Roughness',.62)):
            n.inputs[k].default_value = v
        return n.outputs[0]
    field = g.math('ADD',g.math('MULTIPLY',noise((3.1,1.1,1.),4.),.6),g.math('MULTIPLY',noise((9.,3.2,1.),5.),.4))
    foam = g.node('MapRange',field,g.math('SUBTRACT',.74,g.math('MULTIPLY',share,.52)),
                  g.math('SUBTRACT',.84,g.math('MULTIPLY',share,.44)),interpolation_type='SMOOTHSTEP').outputs[0]
    fleck = g.node('MapRange',noise((8.,1.7,1.),4.),.36,.62).outputs[0]
    deep = g.blend(noise((1.3,.8,1.),2.),color('2a6072'),color('5b9fae'))
    g.set(g.bs.inputs['Base Color'],g.blend(foam,deep,g.blend(fleck,color('d3e6ea'),color('ffffff'))))
    g.set(g.bs.inputs['Roughness'],g.math('ADD',.09,g.math('MULTIPLY',foam,.5)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6, .04
    g.set(bump.inputs['Height'],field)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


gischtwasser()


def strom(name, rows, foam):
    """Broken water through rows of points, each row from left to right. foam is the share of white per row."""
    points, way, share, along = [], [], [], 0.
    n = len(rows[0])
    for j,row in enumerate(rows):
        if j:
            along += sqrt(sum((a-b)**2 for a,b in zip(row[n//2],rows[j-1][n//2])))
        wide = sqrt(sum((a-b)**2 for a,b in zip(row[0],row[-1])))
        for i,p in enumerate(row):
            points.append(tuple(xyz(*p)))
            way.append((wide*(i/(n-1)-.5),along,0.))
            share.append(foam[j])
    faces = [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(rows)-1) for i in range(n-1)]
    ob = mesh(name,points,faces,['Whitewater'],True)
    ob.data.attributes.new('Lauf','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in way for v in p])
    ob.data.attributes.new('Gischt','FLOAT','POINT').data.foreach_set('value',share)
    return ob


def kurve(points, step=.5):
    """A smooth way through (x, d) points."""
    p = [points[0],*points,points[-1]]
    out = []
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        n = max(2,int(hypot(c[0]-b[0],c[1]-b[1])/step))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3)
                             for k in (0,1)))
    return out+[points[-1]]


wege = []


def weg(name, points, width, mat='Waldweg', lift=.05, *, grund=hoehe):
    """A path that follows the ground. The woods keep clear of it."""
    line = kurve(points)
    vs, n = [], 4
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        long = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        p, q = (b[1]-a[1])/long, -(b[0]-a[0])/long
        for j in range(n+1):
            s = (j/n-.5)*width
            u, v = x+p*s, d+q*s
            vs.append(xyz(u,v,grund(u,v)+lift*(1. if 0<j<n else -.6)))
    fs = [(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(line)-1) for j in range(n)]
    wege.append((line,width/2))
    return mesh(name,vs,fs,mat,True)


def neben_weg(x, d):
    """Distance to the edge of the nearest path."""
    return min((min(hypot(x-a,d-b) for a,b in line)-half for line,half in wege),default=99.)


# --- The ground of the park ------------------------------------------------------------------------
group('10  •  Karlsberg')
# Clearings (x, d, half width, half depth): meadows, visitor centre, car park, restaurant.
lichtungen = [(13.4,-11.2,6.2,4.3),(-15.4,-15.6,4.5,3.5),(5.2,-24.6,5.6,3.3),(-14.6,3.4,3.7,2.7),(.4,-37.,8.6,2.6)]
PARKPLATZ = -.6,-43.1,7.4,2.9


def offen(x, d):
    """1 in the open, 0 under trees."""
    r, t = lage(x,d)
    best = max(1-glatt((hypot((x-a)/w,(d-b)/l)-.82)/.3) for a,b,w,l in lichtungen)
    best = max(best,1-glatt((hypot(r,t)-6.2)/1.6))
    if r > 0:
        lane = 1-glatt((t-3.6)/1.6) if t > 0 else 1-glatt((-t-2.9)/.9)
        best = max(best,lane)
    if r > 46:
        best = max(best,(1-glatt((abs(t)-4.6)/1.6))*glatt((r-46)/3))
    a, b, w, l = PARKPLATZ
    return max(best,1-glatt((max(abs(x-a)/w,abs(d-b)/l)-1.02)/.12))


surface('Waldboden','4b5a30',.95,texture=('35431f',(1.3,1.3,1.3),.03))
g = bd._Graph(material('Waldboden'))
_boden = g.bs.inputs['Base Color'].links[0].from_socket
_gras = g.blend(g.noise(1.1,4.),color('6f9140'),color('a3bb5c'))
_gras = g.blend(g.node('MapRange',g.noise(.33,2.),.45,.62,0.,.55).outputs[0],_gras,color('c2bf6c'))
g.set(g.bs.inputs['Base Color'],g.blend(g.node('Attribute',attribute_name='Wiese').outputs['Fac'],_boden,_gras))
NX, ND = 190, 186
vs, wiese = [], []
for i in range(NX+1):
    for j in range(ND+1):
        d = -72.+135.7*j/ND
        x = (2*i/NX-1)*(lens.reach(d)+3)
        vs.append(xyz(x,d,hoehe(x,d)))
        wiese.append(offen(x,d))
s = ND+1
ob = mesh('Castle hill',vs,[(i*s+j,i*s+j+s,i*s+j+s+1,i*s+j+1) for i in range(NX) for j in range(ND)],'Waldboden',True)
ob.data.attributes.new('Wiese','FLOAT','POINT').data.foreach_set('value',wiese)

# --- The Oktogon ---------------------------------------------------------------------------------------
group('20  •  Herkules')
R, HOF, DECK = 3.6, 1.52, 3.62
SEITE = 2*R*sin(pi/8)/cos(pi/8)
okt = Frame('Oktogon',hx,hd,0.,schraeg)
rng = Random(1717)


def seite(f, r, k, z=0., innen=False):
    """The frame of a wall. k counts the sides round from the west, k = .5 is a corner."""
    a = k*pi/4
    return f.child(r*sin(a),-r*cos(a),z,turn=degrees(a)+(180 if innen else 0))


def ring8(f, rows, mat, deckel=False):
    q = 1/cos(pi/8)
    vs = [(r*q*sin(a),-r*q*cos(a),z) for z,r in rows for a in [(j+.5)*pi/4 for j in range(8)]]
    fs = [(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j) for i in range(len(rows)-1) for j in range(8)]
    f.shape(vs,fs+([tuple(range(len(vs)-8,len(vs)))] if deckel else []),mat)


def bogenwand(f, w, z0, z1, bogen, mat, back, *, tief=.5, n=10, laibung=None):
    """A wall with round openings (x, foot, width, crown), each a deep reveal before its back."""
    x = -w/2
    for a,fuss,b,krone in sorted(bogen)+[(w/2,z0,0.,z1)]:
        l, r = a-b/2, a+b/2
        if l-x > .001:
            f.face([(x,0,z0),(l,0,z0),(l,0,z1),(x,0,z1)],mat)
        x = r
        if not b:
            break
        if fuss-z0 > .001:
            f.face([(l,0,z0),(r,0,z0),(r,0,fuss),(l,0,fuss)],mat)
        kampf = krone-b/2
        curve = [(a-b/2*cos(pi*i/n),kampf+b/2*sin(pi*i/n)) for i in range(n+1)]
        inner = laibung or mat
        for (p,h),(q,k) in zip(curve,curve[1:]):
            f.face([(p,0,h),(q,0,k),(q,0,z1),(p,0,z1)],mat)
            f.face([(p,0,h),(p,tief,h),(q,tief,k),(q,0,k)],inner)
        f.face([(l,0,fuss),(l,tief,fuss),(l,tief,kampf),(l,0,kampf)],inner)
        f.face([(r,0,fuss),(r,0,kampf),(r,tief,kampf),(r,tief,fuss)],inner)
        f.face([(l,0,fuss),(r,0,fuss),(r,tief,fuss),(l,tief,fuss)],inner)
        if back:
            f.face([(l,tief,fuss),(r,tief,fuss)]+[(p,tief,h) for p,h in curve[::-1]],back)


def keilsteine(f, a, b, krone, band, n, mat, *, wild=.0, out=.05):
    """Wedges round an arch, rough where wild says so."""
    kampf = krone-b/2
    for i in range(n):
        lo, hi = pi*(i+.05)/n, pi*(i+.95)/n
        s, y = band*(1+wild*rng.uniform(-.3,.5)), out*(1+wild*rng.uniform(-.6,1.4))
        pts = [(a-(b/2+q)*cos(t),kampf+(b/2+q)*sin(t)) for t,q in ((lo,-.02),(hi,-.02),(hi,s),(lo,s))]
        f.shape([(p,-y,h) for p,h in pts]+[(p,.03,h) for p,h in pts],
                [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)


def brocken(f, x, d, z, w, l, h, mat='Tuffbrocken', look=rng):
    """One rough block, no edge quite straight."""
    vs = [(x+i*w/2*look.uniform(.72,1.12),d+j*l/2*look.uniform(.72,1.12),z+(h if k else 0)*look.uniform(.82,1.1))
          for k in (0,1) for j in (-1,1) for i in (-1,1)]
    f.shape(vs,[(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)


def fels(f, x, d, z, r, h, mat='Fels', look=rng):
    """A boulder, rounded by the water."""
    f.lump(x,d,z+h*.35,r*look.uniform(.85,1.15),r*look.uniform(.75,1.05),h*.7,mat,look,n=6)


# The rocky foot, the grotto storey with its rough arches and the open gallery above it.
ring8(okt,[(-5.,R+.55),(-1.6,R+.34),(0.,R+.2),(.22,R+.12),(.22,R-.02)],'Grottenwerk')
for k in range(8):
    f = seite(okt,R,k)
    vorn = k in (0,1,2,6,7)
    bogenwand(f,SEITE,0.,1.78,[(-.94,.12,.6,1.24),(0.,.0,.78,1.5),(.94,.12,.6,1.24)],'Grottenwerk','Grotte',tief=.42)
    bogenwand(f.child(z=1.9),SEITE,0.,1.44,[(x,.02,.66,1.24) for x in (-.93,0.,.93)],'Tuff','Arkade',tief=.85,laibung='Tuff hell')
    if vorn:
        for x,b,top,n in ((-.94,.6,1.24,8),(0.,.78,1.5,10),(.94,.6,1.24,8)):
            keilsteine(f,x,b,top,.17,n,'Tuffbrocken',wild=1.,out=.09)
        # Piles of rock between the grottoes.
        for x in (-1.36,-.47,.47,1.36):
            z = 0.
            while z < 1.25:
                h = rng.uniform(.2,.34)
                brocken(f,x+rng.uniform(-.03,.03),-.03,z,rng.uniform(.17,.27),rng.uniform(.2,.34),h)
                z += h*.93
        for j in range(5):
            brocken(f,rng.uniform(-1.4,1.4),-.02,1.52,rng.uniform(.2,.36),.22,rng.uniform(.14,.22))
        p = f.child(z=1.9)
        for x in (-.93,0.,.93):
            keilsteine(p,x,.66,1.24,.1,9,'Tuff hell',out=.035)
            p.box(x,-.03,1.27,.12,.12,.2,'Tuff hell')
            # The parapet of the gallery.
            p.box(x,.06,.27,.66,.07,.05,'Tuff hell')
            for j in range(5):
                p.box(x+(j-2)*.13,.06,.13,.045,.05,.25,'Tuff hell')
        for x in (-1.4,-.465,.465,1.4):
            p.box(x,-.03,.66,.15,.1,1.3,'Tuff')
            p.box(x,-.04,.93,.2,.14,.06,'Tuff hell')
    e = seite(okt,R/cos(pi/8),k+.5)
    if k in (0,1,2,5,6,7):
        z = -.4
        while z < 1.7:
            h = rng.uniform(.24,.4)
            brocken(e,rng.uniform(-.05,.05),.02,z,rng.uniform(.4,.62),rng.uniform(.4,.56),h)
            z += h*.94
        e.box(0,.05,2.62,.36,.34,1.44,'Tuff')
        for j in range(5):
            e.box(0,.04,2.02+j*.29,.41,.36,.15,'Tuff hell')
ring8(okt,[(1.74,R-.02),(1.76,R+.1),(1.84,R+.14),(1.9,R+.1),(1.92,R-.05)],'Tuff hell')
ring8(okt,[(3.32,R-.02),(3.38,R+.09),(3.46,R+.12),(3.52,R+.2),(3.6,R+.2),(3.62,R+.08)],'Tuff hell')
# The terrace: parapet, coping and floor, open in the middle above the court.
ring8(okt,[(3.6,R+.08),(3.9,R+.08)],'Tuff')
ring8(okt,[(3.9,R+.08),(3.9,R+.12),(3.97,R+.12),(3.97,R-.12),(3.9,R-.12),(3.9,R-.09),(DECK,R-.09)],'Tuff hell')
ring8(okt,[(DECK,R-.09),(DECK,HOF+.1)],'Plattform')
ring8(okt,[(DECK,HOF+.1),(3.88,HOF+.1),(3.94,HOF+.13),(3.94,HOF-.04),(3.88,HOF-.02),(3.6,HOF)],'Tuff hell')
for k in range(8):
    f = seite(okt,HOF,k,1.2,innen=True)
    w = 2*HOF*sin(pi/8)/cos(pi/8)
    bogenwand(f,w,0.,2.42,[(0.,.9,.7,2.14)],'Tuff','Arkade',tief=.4)
    keilsteine(f,0.,.7,2.14,.09,9,'Tuff hell',out=.03)
    seite(okt,R/cos(pi/8)-.02,k+.5).box(0,0,3.85,.3,.3,.42,'Tuff hell')
    seite(okt,R/cos(pi/8)-.02,k+.5).box(0,0,4.08,.36,.36,.06,'Tuff')
    seite(okt,R,k).box(0,0,3.81,.17,.29,.36,'Tuff hell')
ring8(okt,[(1.2,HOF),(1.18,.05)],'Grotte')
# The west portal: steps, two lanterns.
f = seite(okt,R,0)
for j in range(4):
    f.box(0,-.46+.09*j,.03+.045*j,1.5-.12*j,.5-.05*j,.05,'Tuff hell')

# --- Pyramid and statue ----------------------------------------------------------------------------------
pyr = okt.child(0,2.5,DECK)
pyr.box(0,0,.1,2.16,2.16,.2,'Tuff hell')
pyr.box(0,0,.33,1.98,1.98,.3,'Tuffquader')
pyr.box(0,0,.5,2.08,2.08,.06,'Tuff hell')
A, B, FUSS, HOCH = .9, .235, .53, 4.35


def halb(z):
    return A+(B-A)*(z-FUSS)/HOCH


schichten = [FUSS+HOCH*i/12 for i in range(13)]
ecken = (-1,-1),(1,-1),(1,1),(-1,1)
pyr.shape([(s*halb(z),t*halb(z),z) for z in schichten for s,t in ecken],
          [(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(12) for j in range(4)],'Tuffquader')
for i in range(26):
    # Corner stones and four little windows, one above the other.
    z, h = FUSS+HOCH*i/26, HOCH/26
    for s,t in ecken:
        if i%2 == 0:
            q = halb(z+h/2)
            pyr.box(s*(q-.07),t*(q-.07),z+h/2,.17,.17,h*.92,'Tuff hell')
for z in (1.05,2.,2.95,3.8):
    for turn in (0,90,180,270):
        q = pyr.child(turn=turn)
        w = .15 if z < 3.5 else .1
        y = -halb(z)-.012
        q.face([(-w/2,y,z),(w/2,y,z),(w/2,y+.3*w*(A-B)/HOCH,z+1.5*w),(0,y+.3*w,z+2.1*w),(-w/2,y+.3*w*(A-B)/HOCH,z+1.5*w)],'Grotte')
KOPF = FUSS+HOCH
pyr.box(0,0,KOPF+.02,.58,.58,.08,'Tuff hell')
pyr.box(0,0,KOPF+.17,.44,.44,.24,'Tuffquader')
pyr.box(0,0,KOPF+.31,.56,.56,.07,'Tuff hell')


def guss(name, teile, x, d, z, h, turn, mat, *, voxel=.0105, keep=.24):
    """Cast limbs (p, q, radius at p, radius at q) and lumps (p, None, radii) of height 1 into one figure."""
    import bpy
    vs, fs = [], []

    def add(rows):
        k, n = len(vs), len(rows[0])
        vs.extend(v for row in rows for v in row)
        m = len(rows)
        fs.extend((k+i*n+j,k+i*n+(j+1)%n,k+i*n+n+(j+1)%n,k+i*n+n+j) for i in range(m-1) for j in range(n))
        fs.append(tuple(k+j for j in reversed(range(n))))
        fs.append(tuple(k+(m-1)*n+j for j in range(n)))
    n = 14
    for p,q,a,b in teile:
        p = Vector(p)
        if q is None:
            add([[(p.x+a[0]*cos(e)*cos(2*pi*j/n),p.y+a[1]*cos(e)*sin(2*pi*j/n),p.z+a[2]*sin(e)) for j in range(n)]
                 for e in [pi*(i/9-.5)*.98 for i in range(10)]])
            continue
        q = Vector(q)
        axis = (q-p).normalized()
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        rows = [(p-axis*a*cos(e),a*sin(e)) for e in (.08,.5,1.,pi/2)]+[(q+axis*b*cos(e),b*sin(e)) for e in (pi/2,1.,.5,.08)]
        add([[c+(side*cos(2*pi*j/n)+other*sin(2*pi*j/n))*r for j in range(n)] for c,r in rows])
    ob = mesh(name,[tuple(v) for v in vs],fs,mat,True)
    mod = ob.modifiers.new('Guss','REMESH')
    mod.mode, mod.voxel_size, mod.use_smooth_shade = 'VOXEL', voxel, True
    mod = ob.modifiers.new('Glatt','SMOOTH')
    mod.factor, mod.iterations = .5, 2
    mod = ob.modifiers.new('Netz','DECIMATE')
    mod.ratio = keep
    dg = bpy.context.evaluated_depsgraph_get()
    cast = bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg)
    c, s = cos(turn), sin(turn)
    points = [tuple(xyz(x+h*(c*v.co.x-s*v.co.y),d+h*(s*v.co.x+c*v.co.y),z+h*v.co.z)) for v in cast.vertices]
    faces = [tuple(p.vertices) for p in cast.polygons]
    bpy.data.objects.remove(ob)
    return mesh(name,points,faces,mat,True)


# Seen from behind: weight on the right leg, the left arm over the club with the lion skin, the right hand with
# the apples on the back, the head bowed to the left.
herkules = [((.07,.0,.5),(.081,.02,.275),.087,.06),((.081,.012,.27),(.085,-.016,.2),.056,.056),((.085,-.014,.2),(.081,.0,.05),.053,.03),
            ((.081,-.012,.024),(.1,.105,.015),.034,.024),
            ((-.064,.01,.49),(-.102,.1,.275),.084,.058),((-.102,.092,.27),(-.11,.068,.2),.054,.053),((-.11,.068,.2),(-.115,.086,.05),.05,.03),
            ((-.115,.078,.024),(-.142,.19,.013),.034,.024),
            ((.058,-.04,.507),None,(.078,.066,.07),0),((-.054,-.03,.499),None,(.075,.064,.068),0),
            ((0.,.002,.545),None,(.116,.08,.075),0),((.006,.004,.62),None,(.104,.074,.09),0),
            ((.0,.002,.715),None,(.142,.09,.108),0),((.088,-.036,.72),None,(.062,.05,.094),0),((-.091,-.032,.727),None,(.062,.05,.094),0),
            ((0.,-.02,.8),None,(.105,.056,.056),0),((.163,-.006,.785),None,(.064,.06,.064),0),((-.153,.004,.79),None,(.06,.057,.06),0),
            ((0.,-.004,.842),(-.14,.002,.806),.05,.053),((0.,-.004,.842),(.145,-.004,.794),.05,.053),
            ((0.,.006,.825),(-.012,.03,.888),.056,.05),((-.02,.044,.935),None,(.056,.064,.068),0),((-.033,.092,.895),None,(.04,.034,.042),0),
            ((-.01,.016,.955),None,(.055,.051,.046),0),
            *[((-.018+.05*cos(e)*q,.036+.054*sin(e)*q,.936+.056*w),None,(.021,.021,.021),0) for w,q,n_ in ((.95,.35,3),(.55,.86,7),(.0,1.05,8),(-.5,.9,7)) for e in [2*pi*(k_+w)/n_ for k_ in range(n_)]],
            ((.17,-.01,.78),(.228,-.068,.645),.053,.043),((.228,-.068,.645),(.098,-.112,.56),.043,.029),((.066,-.118,.556),None,(.04,.032,.036),0),
            ((.03,-.12,.566),None,(.022,.022,.022),0),((.047,-.132,.543),None,(.02,.02,.02),0),
            ((-.158,.004,.782),(-.236,.035,.655),.054,.045),((-.236,.035,.655),(-.232,.135,.53),.043,.029),((-.232,.142,.508),None,(.032,.032,.04),0),
            ((-.262,.045,.0),(-.234,.042,.34),.033,.05),((-.234,.042,.34),(-.206,.036,.64),.05,.066),
            ((-.218,.03,.61),None,(.088,.08,.05),0),((-.272,.012,.61),(-.322,-.004,.43),.045,.042),((-.322,-.004,.43),(-.344,.0,.26),.04,.012),
            ((-.205,-.03,.6),(-.19,-.046,.43),.036,.016),
            ((-.26,.045,-.02),None,(.1,.1,.05),0),((.0,.045,-.035),None,(.21,.19,.048),0)]
_x, _d = achse(2.5)
STATUE = 1.46
guss('Herkules',herkules,_x,_d,DECK+KOPF+.345+.05*STATUE,STATUE,-tau,'Kupfergrün')

# --- Cascades -------------------------------------------------------------------------------------------
group('30  •  Kaskaden')
ANFANG, STUFE, STUFEN, NEPTUN = 8.3, 2.3, 15, 44.6
kas = Frame('Kaskaden')


def stufe(i):
    """Level of the water on step i."""
    return lauf(ANFANG+(i+.62)*STUFE)+.16


def quer(r, t, z=0.):
    """A frame on the slope with its depth axis down the cascade."""
    x, d = achse(r,t)
    return kas.child(x,d,z,schraeg)


rows, foam, links, rechts = [], [], [], []
for i in range(STUFEN):
    r0, r1, z = ANFANG+i*STUFE, ANFANG+(i+1)*STUFE, stufe(i)
    tief = stufe(i+1) if i < STUFEN-1 else lauf(NEPTUN)+.12
    for q,w in ((.03,1.),(.12,.95),(.26,.55),(.42,.2),(.62,.12),(.8,.32),(.9,.8),(.985,1.)):
        rows.append([(*achse(r0+q*STUFE,t),z+(.03 if q < .1 else 0.)) for t in (-1.,-.66,-.33,0.,.33,.66,1.)])
        foam.append(w)
    rows.append([(*achse(r1+.02,t),tief+.05) for t in (-1.,-.66,-.33,0.,.33,.66,1.)])
    foam.append(1.)
    # The water stairs on both sides run in shorter steps.
    for s,side in ((-1,links),(1,rechts)):
        for j in range(3):
            a, b = r0+j*STUFE/3, r0+(j+1)*STUFE/3
            h = z+(tief-z)*(j-.3)/3+.05
            for q,w in ((.04,1.),(.35,.35),(.7,.4),(.97,1.)):
                side.append(([(*achse(a+q*(b-a),s*t),h) for t in ((1.14,1.34,1.54) if s > 0 else (1.54,1.34,1.14))],w))
        f = quer((r0+r1)/2,0.)
        for t,w,h in ((1.07,.12,.08),(1.62,.12,.09),(2.36,.13,.14)):
            f.box(s*t,0,z-.45,w,STUFE,.9+2*h,'Tuff hell')
        # Flights of stairs beside the water.
        for j in range(5):
            f.box(s*1.99,(j-2)*STUFE/5,z+(tief-z)*(j-1.2)/5-.4,.62,STUFE/5,.88,'Kies')
        if i%3 == 1:
            f.box(s*2.36,STUFE/2-.1,z-.2,.21,.21,.98,'Tuff')
    f = quer(r1-.02,0.)
    f.box(0,.03,z-.42,2.05,.09,.84,'Tuff hell')
strom('Kaskade',rows,foam)
strom('Wassertreppe links',[p for p,_ in links],[w for _,w in links])
strom('Wassertreppe rechts',[p for p,_ in rechts],[w for _,w in rechts])


def becken(name, r, t, a, b, z, rim, *, mat='Fjord', n=40, stein='Tuff hell', hoch=.16):
    """An oval basin, a across and b along the axis, with a stone rim."""
    x, d = achse(r,t)
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]

    def at(k, u, v, h):
        return xyz(*achse(r+v*(b+k),t+u*(a+k)),h)
    vs = [xyz(x,d,z)]+[at(-.55*min(a,b),u,v,z) for u,v in ring]+[at(0.,u,v,z) for u,v in ring]
    fs = [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]
    mesh(name,vs,fs,mat,True)
    f = Frame('Beckenränder')
    rows = (-.03,z-.1),(-.03,z+hoch),(rim,z+hoch),(rim+.05,z-.7)
    f.shape([(*achse(r+v*(b+k),t+u*(a+k)),h) for k,h in rows for u,v in ring],
            [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i)[::-1] for j in range(len(rows)-1) for i in range(n)],stein)


zn = lauf(NEPTUN)+.1
becken('Neptunbassin',NEPTUN,0.,2.3,1.6,zn,.18,hoch=.1)
strom('Neptunbassin • Einlauf',[[(*achse(NEPTUN-1.52+v,t*(1.+.35*v)),zn+.025) for t in (-1.,-.5,0.,.5,1.)] for v in (0.,.2,.45,.8,1.2)],
      [1.,.95,.6,.3,.04])
# Neptune in his grotto at the head of the basin, two vases beside the stairs.
f = quer(NEPTUN-1.62,0.,zn)
for s in (-1,1):
    f.box(s*1.25,0,.2,.42,.5,.62,'Tuff')
    f.tube((s*1.25,0,.5),(s*1.25,0,.86),.1,'Tuff hell',.17,n=8)
for a in range(28):
    e = 2*pi*a/28
    x, d = achse(NEPTUN+2.05*sin(e),2.75*cos(e))
    if sin(e) > -.55:
        fels(kas,x,d,hoehe(x,d)-.05,.2,.24)

# --- Aqueduct, devil's bridge, castle, fountain, palace ---------------------------------------------
group('40  •  Bergpark')
aq = Frame('Aquädukt')
AR, AT, FELD, BOGEN = 49.6, -6.6, .55, 8
x, d = achse(AR,AT)
AZ = hoehe(*achse(AR,-3.5))-.1
aq = aq.child(x,d,AZ,schraeg)
hoch = 1.92
wand = aq.child(FELD*BOGEN/2,-.17,0)
bogenwand(wand,FELD*BOGEN,-.5,hoch,[((i+.5-BOGEN/2)*FELD,-.4,FELD-.16,hoch-.2) for i in range(BOGEN)],'Tuff',None,tief=.34)
# The top of the wall carries the channel. The south end is broken, there the water leaps into the rocks.
aq.box(FELD*BOGEN/2,0,hoch+.03,FELD*BOGEN+.06,.42,.06,'Tuff hell')
for s in (-1,1):
    aq.box(FELD*BOGEN/2,s*.17,hoch+.1,FELD*BOGEN,.07,.12,'Tuff')
bogenwand(aq.child(FELD*BOGEN/2,.17,0,180),FELD*BOGEN,-.5,hoch,[((i+.5-BOGEN/2)*FELD,-.4,FELD-.16,hoch-.2) for i in range(BOGEN)],'Tuff',None,tief=.01)
for j in range(7):
    brocken(aq,FELD*BOGEN+.05*j,.0,-.5,.34,.4,.5+1.3*(1-j/7)*rng.uniform(.7,1.1),'Tuff')
for j in range(16):
    fels(aq,FELD*BOGEN+rng.uniform(.0,1.4),rng.uniform(-.8,.9),-.4,rng.uniform(.2,.36),rng.uniform(.4,.8))
for j in range(13):
    # Crumbling parapet, more of it missing towards the broken end.
    u = rng.uniform(0,1)**.6*FELD*BOGEN
    brocken(aq,u,rng.choice((-.17,.17)),hoch+.12,rng.uniform(.16,.34),.1,rng.uniform(.06,.2),'Tuff')
for j in range(9):
    fels(aq,rng.uniform(-.3,FELD*BOGEN),rng.uniform(-.65,-.35),-.35,rng.uniform(.12,.24),rng.uniform(.2,.4))
def am_aq(u, v, h):
    x, d = achse(AR+v,AT+u)
    return x, d, AZ+h
rest = FELD*BOGEN
strom('Aquädukt • Wassersturz',[[am_aq(rest+q,v,h) for v in (-.2,-.07,.07,.2)][::-1] for q,h in
      ((-.3,hoch+.12),(.02,hoch+.13),(.2,hoch+.06),(.33,hoch-.25),(.42,hoch*.62),(.5,hoch*.3),(.56,.12))],[.4,.7,.95,1.,1.,1.,1.])
strom('Aquädukt • Sturz von vorn',[[am_aq(rest+.36+q,-.2-.03*k,h) for q in (-.16-.03*k,0.,.16+.03*k)][::-1] for k,h in
      enumerate((hoch+.02,hoch*.8,hoch*.55,hoch*.3,.1))][::-1],[1.,1.,1.,1.,.9][::-1])

# Teufelsbrücke: one high arch over the gorge, the white stream runs towards it from the woods above.
TX, TD = 6.9, 38.4
TZ = hoehe(TX,TD)
tb = Frame('Teufelsbrücke',TX,TD,TZ,-16.)
SPANN = 1.
bogenwand(tb,2.6,-.6,.92,[(0.,-.55,SPANN,.74)],'Tuffbrocken',None,tief=.5)
keilsteine(tb,0.,SPANN,.74,.13,11,'Tuff hell',out=.04)
tb.shape([(-1.3,0,.92),(1.3,0,.92),(1.3,.5,.92),(-1.3,.5,.92)],[(0,1,2,3)],'Kies')
for y in (.02,.48):
    for j in range(14):
        tb.box(-1.24+j*.19,y,1.05,.03,.03,.27,'Mastgrau')
    tb.box(0,y,1.19,2.55,.035,.035,'Mastgrau')
for s in (-1,1):
    for j in range(7):
        fels(tb,s*rng.uniform(.68,1.7),rng.uniform(-.7,.25),-.4,rng.uniform(.2,.34),rng.uniform(.4,.9))
bach = kurve([(5.7,30.6),(6.3,32.3),(5.9,34.),(6.6,35.7),(6.75,37.2),(6.95,38.7),(7.35,40.2)],.32)


def bachlauf(name, line, breit, foam, lift=.07):
    rows = []
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        long = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        p, q = (b[1]-a[1])/long, -(b[0]-a[0])/long
        w = breit(i/(len(line)-1))
        z = hoehe(x,d)+lift
        rows.append([(x+p*s*w,d+q*s*w,z-.02*abs(s)) for s in (-1.,-.4,.4,1.)])
    strom(name,rows,[foam(i/(len(line)-1)) for i in range(len(line))])
    for x,d in line[::2]:
        for s in (-1,1):
            e, w = rng.uniform(-.1,.1), breit(.5)+rng.uniform(.08,.2)
            fels(steine,x+s*w,d+e,hoehe(x,d)-.08,rng.uniform(.1,.19),rng.uniform(.16,.3))


steine = Frame('Felsen am Bach')
bachlauf('Bach am Hang',bach,lambda t: .24+.12*t,lambda t: .75+.25*sin(9*t))
wege.append((bach,.7))

# The castle folly on its knoll among the trees.
LX, LD = 9.35, 43.
LZ = hoehe(LX,LD)+.25
lb = Frame('Löwenburg',LX,LD,LZ,-14.)


def rundturm(f, x, d, r, h, *, spitz=0., zinnen=True, n=12, wand='Tuffquader', dach='Burgschiefer'):
    f.tube((x,d,-.9),(x,d,h),r*1.04,wand,r,n)
    if spitz:
        f.tube((x,d,h),(x,d,h+.05),r*1.2,'Tuff hell',n=n)
        f.tube((x,d,h+.05),(x,d,h+.05+spitz),r*1.16,dach,.012,n)
        f.tube((x,d,h+spitz),(x,d,h+spitz+.16),.012,'Mastgrau',n=4)
    elif zinnen:
        f.tube((x,d,h-.02),(x,d,h+.09),r*1.18,'Tuff hell',n=n)
        for j in range(n//2+1):
            a = 2*pi*j/(n//2+1)
            f.child(x+r*1.06*cos(a),d+r*1.06*sin(a),h+.14,turn=degrees(a)).box(0,0,0,.05,.1,.12,'Tuff hell')
    for j,z in enumerate((.35,.62,.8)):
        a = -1.9+.5*j
        f.child(x+r*1.03*cos(a),d+r*1.03*sin(a),h*z,turn=degrees(a)+90).box(0,0,0,.055,.02,.11,WARM if j == 1 else 'Grotte')


def haus(f, x, d, w, l, h, first, wand, dach, turn=0., *, n=3, stock=2, licht=.4, giebel=False):
    """A small gabled house. The ridge runs along x, or along the depth with giebel."""
    p = f.child(x,d,0,turn)
    p.box(0,0,h/2-.3,w,l,h+.6,wand)
    a, b = w/2+.04, l/2+.05
    if giebel:
        p.shape([(-w/2,-l/2,h),(w/2,-l/2,h),(0,-l/2,h+first),(-w/2,l/2,h),(w/2,l/2,h),(0,l/2,h+first)],[(0,1,2),(4,3,5)],wand)
        p.shape([(-a,-b,h-.03),(0,-b,h+first),(0,b,h+first),(-a,b,h-.03),(a,-b,h-.03),(a,b,h-.03)],[(0,1,2,3)[::-1],(4,5,2,1)],dach)
    else:
        p.shape([(-w/2,-l/2,h),(-w/2,l/2,h),(-w/2,0,h+first),(w/2,-l/2,h),(w/2,l/2,h),(w/2,0,h+first)],[(1,0,2),(3,4,5)],wand)
        p.shape([(-a,-b,h-.03),(a,-b,h-.03),(a,0,h+first),(-a,0,h+first),(-a,b,h-.03),(a,b,h-.03)],[(0,1,2,3),(3,2,5,4)],dach)
    for k in range(stock):
        z = h*(k+.52)/stock
        q = min(.2,.55*h/stock)
        for i in range(n):
            glas = WARM if rng.random() < licht else 'Fensterglas'
            u = (i+.5-n/2)*w/n
            y = -l/2-.008
            p.face([(u-.3*q,y,z-q/2),(u+.3*q,y,z-q/2),(u+.3*q,y,z+q/2),(u-.3*q,y,z+q/2)],glas)
            for s in (-1,1):
                if i < max(1,round(n*l/w)):
                    v, e = (i+.5-max(1,round(n*l/w))/2)*l/max(1,round(n*l/w)), s*(w/2+.008)
                    pts = [(e,v-.3*q,z-q/2),(e,v+.3*q,z-q/2),(e,v+.3*q,z+q/2),(e,v-.3*q,z+q/2)]
                    p.face(pts if s > 0 else pts[::-1],glas)
    return p


rundturm(lb,.1,.25,.36,2.05,n=16)
rundturm(lb,.1,.25,.17,2.4,zinnen=True,n=10)
for x,d,r,h,q in ((-1.15,-.55,.21,.95,.62),(-.45,-.72,.17,1.08,.56),(.6,-.72,.17,1.08,.56),(1.2,-.35,.22,.9,.6),(1.25,.65,.19,1.15,.66),(-1.2,.6,.19,1.05,.58)):
    rundturm(lb,x,d,r,h,spitz=q)
lb.box(.08,-.72,.15,.9,.22,1.5,'Tuffquader')
lb.face([(-.08,-.84,.0),(.24,-.84,.0),(.24,-.84,.42),(.08,-.84,.56),(-.08,-.84,.42)],'Grotte')
haus(lb,-.72,.1,.55,1.3,.8,.46,'Tuffquader','Burgschiefer',giebel=True,n=2)
haus(lb,.92,.15,.5,.95,.85,.42,'Tuffquader','Ziegelrot',giebel=True,n=2)
haus(lb,.05,.82,1.7,.42,.92,.36,'Tuffquader','Burgschiefer',n=5)
for a,b in (((-1.15,-.55),(-.45,-.72)),((.6,-.72),(1.2,-.35)),((1.2,-.35),(1.25,.65)),((-1.2,.6),(-1.15,-.55))):
    q = lb.child((a[0]+b[0])/2,(a[1]+b[1])/2,0,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    long = hypot(b[0]-a[0],b[1]-a[1])
    q.box(0,0,-.1,long,.12,1.3,'Tuffquader')
    for j in range(int(long/.16)):
        if j%2 == 0:
            q.box(-long/2+.08+j*.16,0,.6,.09,.13,.12,'Tuff hell')
rg = Random(90)
for j in range(34):
    a = 2*pi*j/34
    fels(lb,1.7*cos(a),1.3*sin(a)-.05,-.6,.36,rg.uniform(.45,.85),look=rg)

# The Great Fountain in its pond.
TEICH = 54.2
zt = hoehe(*achse(TEICH))+.07
becken('Fontänenteich',TEICH,0.,2.35,1.8,zt,.1,hoch=.035)
bd.plume('Große Fontäne',*achse(TEICH),zt,3.1,mouth=.075,lean=.05,wide=.085,haze=.03,paint=False)
strom('Fontänenteich • Gischt',[[(*achse(TEICH+q*cos(2*pi*j/14),q*sin(2*pi*j/14)),zt+.02) for j in range(15)] for q in (.62,.4,.2,.03)],
      [.15,.6,1.,1.])

# Wilhelmshöhe palace: the block in the middle with its portico, two low links, two wings turned towards the hill.
SCHLOSS = 61.
schloss = Frame('Schloss Wilhelmshöhe',*achse(SCHLOSS),hoehe(*achse(SCHLOSS))-.02,schraeg)


def bau(f, w, l, h, achsen, stock=3, *, tiefe=3, attika=.1, dach=True, wand='Schlossputz', glas=.26, look=Random(4)):
    """A block of the palace with its front towards the park."""
    f.box(0,0,h/2-.2,w,l,h+.4,wand)
    f.box(0,0,.06,w+.05,l+.05,.12,'Schloss hell')
    f.box(0,0,h*.36,w+.03,l+.03,.03,'Schloss hell')
    f.box(0,0,h-.02,w+.09,l+.09,.055,'Schloss hell')
    f.box(0,0,h+attika/2,w+.02,l+.02,attika,'Schloss hell')
    if dach:
        f.shape([(i*(w/2-.03),j*(l/2-.03),h+attika) for i,j in ecken]+[(i*max(.03,w/2-.75*l/2),j*.03,h+attika+.13) for i,j in ecken],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Schlossdach')
    hoehen = [(.2,.3),(.53,.27),(.82,.17)][:stock] if stock > 2 else [(.27,.34),(.72,.3)]
    for m,b in hoehen:
        for i in range(achsen):
            x, q = (i+.5-achsen/2)*w/achsen, .3*w/achsen
            y, z0, z1 = -l/2-.01, (m-b/2)*h, (m+b/2)*h
            f.face([(x-q,y,z0),(x+q,y,z0),(x+q,y,z1),(x-q,y,z1)],WARM if look.random() < glas else 'Fensterglas')
        for i in range(tiefe):
            y, q = (i+.5-tiefe/2)*l/tiefe, .26*l/tiefe
            z0, z1 = (m-b/2)*h, (m+b/2)*h
            for e in (-1,1):
                x = e*(w/2+.01)
                pts = [(x,y-q,z0),(x,y+q,z0),(x,y+q,z1),(x,y-q,z1)]
                f.face(pts if e > 0 else pts[::-1],WARM if look.random() < glas else 'Fensterglas')


bau(schloss,2.05,1.05,1.32,9)
p = schloss.child(0,-.72)
p.box(0,.05,.05,1.42,.5,.1,'Schloss hell')
for i in range(6):
    p.tube((-.6+.24*i,-.1,.1),(-.6+.24*i,-.1,1.02),.05,'Schloss hell',.042,n=8)
    p.box(-.6+.24*i,-.1,1.04,.12,.12,.05,'Schloss hell')
p.box(0,.06,1.12,1.42,.46,.13,'Schloss hell')
p.shape([(-.75,-.2,1.19),(.75,-.2,1.19),(0,-.2,1.52),(-.75,.6,1.19),(.75,.6,1.19),(0,.6,1.52)],[(0,1,2),(1,4,5,2),(0,2,5,3)],'Schloss hell')
p.shape([(-.52,-.215,1.23),(.52,-.215,1.23),(0,-.215,1.46)],[(0,1,2)],'Schlossputz')
for i in range(3):
    p.box(0,-.3-.07*i,.07-.03*i,1.3,.09,.05,'Schloss hell')
for e in (-1,1):
    bau(schloss.child(e*1.33,.12),.68,.6,.72,4,2,tiefe=2,dach=False)
    w = schloss.child(e*2.42,-.33,0,e*26.)
    bau(w,1.75,.82,1.14,7)
    for u in (-1,1):
        w.tube((u*.86,0,-.3),(u*.86,0,1.14),.36,'Schlossputz',n=14)
        w.tube((u*.86,0,1.1),(u*.86,0,1.22),.4,'Schloss hell',n=14)
        w.tube((u*.86,0,1.22),(u*.86,0,1.36),.36,'Schlossdach',.05,n=14)
        for a in range(5):
            b = -pi/2+(a-2)*.55+u*.25
            w.tube((u*.86+.4*cos(b),.4*sin(b),.36),(u*.86+.4*cos(b),.4*sin(b),1.08),.028,'Schloss hell',n=5)
rg = Random(8)
for e in (-1,1):
    for i in range(5):
        schloss.box(e*(.25+.19*i),-.53,1.46,.05,.05,.1,'Schloss hell')

# --- Ways, visitor centre, car park, restaurant ------------------------------------------------------
group('50  •  Am Herkules')


def scheibe(name, mat, spur, lift, *, step=.55):
    """Gravel that follows the ground. spur gives the inner and outer edge (x, d) along the way, i from 0 to 1."""
    n, m = 64, 6
    vs = []
    for i in range(n+1):
        (a,b), (e,f) = spur(i/n)
        for j in range(m+1):
            x, d = a+(e-a)*j/m, b+(f-b)*j/m
            vs.append(xyz(x,d,hoehe(x,d)+lift*(1 if 0 < j < m else -.5)))
    fs = [(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
    return mesh(name,vs,fs,mat,True)


def vorplatz(t):
    a = radians(-118+236*t)
    wide = 5.55+.35*cos(2*a)
    return [achse(-q*cos(a),q*sin(a)) for q in (wide,R+.1)]


scheibe('Gravel','Kies',vorplatz,.05)
weg('Towpath',[achse(-5.7,.4),(-4.6,-8.6),(-2.2,-13.2),(1.6,-17.2),(3.2,-21.4)],1.25,lift=.035)
weg('Wheel path',[achse(-1.1,4.6),achse(-.4,5.9),(1.75,2.2),(1.5,4.8),achse(8.4,3.)],.8,lift=.03)
weg('Bank',[(1.2,-16.8),(6.4,-14.6),(11.4,-12.4),(17.2,-10.8),(27.,-10.)],.85)
weg('Shore',[achse(-5.,-2.4),(-10.6,-5.4),(-14.6,-3.),(-14.4,.4)],.85)
weg('Channel',[(-2.6,-12.8),(-7.4,-14.4),(-10.6,-18.2),(-15.6,-19.4),(-21.4,-17.6),(-30.,-17.6)],.8)
weg('Service lane',[(4.2,-27.4),(3.2,-31.),(1.4,-34.4),(-.4,-37.6),(-.6,-40.6)],1.1)


def schild(f, x, d, z, w, h, mat):
    f.box(x,d,z/2,.05,.05,z,'Mastgrau')
    f.box(x,d,z+h/2,w,.04,h,mat)


def schirm(f, x, d, r, mat):
    f.tube((x,d,0),(x,d,.42),.012,'Mastgrau',n=4)
    f.tube((x,d,.36),(x,d,.47),r,mat,.02,n=8)
    f.tube((x,d,0),(x,d,.13),.1,'Lärche',n=8)
    for a in range(4):
        f.box(x+.17*cos(a*pi/2+.5),d+.17*sin(a*pi/2+.5),.05,.07,.07,.1,'Lärche')


VX, VD, VT = 5.4, -24.4, -14.
VZ = hoehe(VX,VD)+.05
vz = Frame('Besucherzentrum',VX,VD,VZ,VT)
vz.box(.2,-.4,-.35,7.4,4.2,.8,'Kies')


def wo_(f, u, v):
    """Camera-local x and d of a point of a frame."""
    p = f.p(u,v,0.)
    e = xyz(0,0,0)
    a, b = xyz(1,0,0)-e, xyz(0,1,0)-e
    return float((p-e).dot(a)), float((p-e).dot(b))


def keil(f, x0, x1, l, h0, h1, wand, dach):
    """A block whose roof climbs from h0 on its left to h1 on its right."""
    vs = [(x,y,z) for z in (0,1) for y in (-l/2,l/2) for x in (x0,x1)]
    vs = [(x,y,0. if z == 0 else (h0 if x == x0 else h1)) for x,y,z in vs]
    f.shape(vs,[(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],wand)
    o = .07
    f.shape([(x0-o,-l/2-o,h0),(x1+o,-l/2-o,h1),(x1+o,l/2+o,h1),(x0-o,l/2+o,h0)]+[(x0-o,-l/2-o,h0+.09),(x1+o,-l/2-o,h1+.09),(x1+o,l/2+o,h1+.09),(x0-o,l/2+o,h0+.09)],
            [(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],dach)


def scheiben(f, x, z, w, h, y, n, *, seite=0, glas=None):
    """A strip of glass with posts, on the front or on the ends."""
    q = f if not seite else f.child(turn=90*seite)
    q.box(x,y-.012,z+h/2,w+.1,.03,h+.1,'Mastgrau')
    for i in range(n):
        q.box(x+(i+.5-n/2)*w/n,y-.034,z+h/2,w/n-.045,.02,h,glas or (WARM if (3*i+n)%4 else KALT))


bau_vz = vz.child(0,.5)
keil(bau_vz,-2.7,.7,1.9,1.62,.98,'Sichtbeton','Sichtbeton')
keil(bau_vz.child(0,.12),.7,3.,1.5,.98,1.24,'Lärche','Sichtbeton')
scheiben(bau_vz,-1.72,.16,1.5,1.02,-.95,4)
scheiben(bau_vz,-.1,.16,1.1,.62,-.95,3)
scheiben(bau_vz,1.85,.16,1.7,.64,-.63,5)
scheiben(bau_vz,0.,.2,1.4,1.1,-2.7,3,seite=-1)
for i in range(7):
    bau_vz.box(.82+i*.33,-.71,.45,.03,.05,.9,'Lärche')
for x,d,m in ((-2.6,-1.25,'Schloss hell'),(-1.7,-1.6,'ICE rot'),(-.7,-1.2,'Schloss hell'),(.3,-1.65,'ICE rot')):
    schirm(vz,x,d,.36,m)
for i in range(6):
    vz.box(1.9+.17*i,-1.55,.09,.02,.3,.18,'Mastgrau')
schild(vz,3.3,-1.1,.5,.5,.32,'ICE rot')
wege.append(([(VX+i*.5-2.6,VD-.3) for i in range(12)],2.1))

# The flags of Hesse and of the city in front of the visitor centre.
for u,farben in ((2.55,('d8232a','f6f3ea')),(3.05,('2f5fa8','f6f3ea'))):
    vz.tube((u,-1.95,0.),(u,-1.95,1.95),.02,'Mastgrau',.014,n=6)
    tricolour('Fahne '+farben[0],*wo_(vz,u,-1.95),VZ+1.9,.62,farben,-.25)

# Car park and bus stop at the edge of the woods.
px, pd, pw, pl = PARKPLATZ
nx, nd = 40, 20
vs = [xyz(x,d,hoehe(x,d)+.045) for i in range(nx+1) for j in range(nd+1) for x,d in ((px+(2*i/nx-1)*pw,pd+(2*j/nd-1)*pl),)]
mesh('Road bed',vs,[(i*(nd+1)+j,(i+1)*(nd+1)+j,(i+1)*(nd+1)+j+1,i*(nd+1)+j+1) for i in range(nx) for j in range(nd)],'Asphalt',True)
weg('Access track edge',[(-34.,-39.),(-22.,-42.4),(-12.,-46.),(0.,-49.2),(12.,-48.4),(22.,-44.4),(34.,-40.)],3.,'Asphalt',.05)
park = Frame('Parkplatz')
rg = Random(41)
lacke = ('c8372d','2f6fa8','f2efe6','3a4046','8f9aa0','e0a52c','4c7f5a','f2efe6','b9c4c8','27506e')
autos = 0
REIHEN = (pd+2.05,-pi/2),(pd-1.75,pi/2)
for reihe,(d0,blick) in enumerate(REIHEN):
    for i in range(16):
        x = px-pw+.75+i*.86
        if reihe == 0 and abs(x+.6) < 1.0:
            continue
        z = hoehe(x+.43,d0)+.05
        park.box(x-.43,d0,z+.004,.035,1.25,.006,'Strich')
        if rg.random() < .74:
            saloon(f'Auto {autos}',x,d0+rg.uniform(-.05,.05),z,.84,blick+rg.uniform(-.04,.04)+(pi if rg.random() < .3 else 0.),rg.choice(lacke))
            autos += 1
# A green strip with young trees between the rows, a hedge towards the road.
inseln = [(px-pw+1.4+i*2.9,pd+.15) for i in range(5)]
for x,d in inseln:
    n = 12
    z = hoehe(x,d)+.05
    park.shape([(x+(.95 if cos(e) > 0 else -.95)+.3*cos(e),d+.3*sin(e),z+.05) for e in [2*pi*(j+.5)/n for j in range(n)]],[tuple(range(n))],'Rasen')


def bus(name, x, d, turn, *, lang=2.5):
    f = Frame(name,x,d,hoehe(x,d)+.06,turn)
    f.box(0,0,.36,lang,.54,.5,'ICE weiß')
    f.box(0,0,.17,lang+.01,.55,.14,'Bus blau')
    f.box(0,0,.64,lang-.06,.5,.08,'ICE weiß')
    for s in (-1,1):
        f.box(0,s*.273,.45,lang-.14,.01,.2,KALT)
        for u in (-.33,.3):
            f.child(u*lang,s*.24,.1).tube((0,-.04*s,0),(0,.05*s,0),.1,'Grotte',n=10)
        for i in range(4):
            f.box((i-1.5)*lang/4.1,s*.28,.45,.03,.01,.2,'ICE weiß')
        f.box(.36*lang,s*.283,.34,.26,.016,.42,KALT)
    f.box(lang/2+.004,0,.44,.012,.48,.24,KALT)
    f.box(lang/2+.008,0,.61,.012,.34,.06,WARM)


bus('Bus am Herkules',6.4,-48.,6.)
hs = Frame('Haltestelle',3.6,-46.7,hoehe(3.6,-46.7)+.05,5.)
for u in (-.6,.6):
    hs.box(u,.12,.3,.04,.04,.6,'Mastgrau')
hs.box(0,0,.62,1.5,.5,.05,'Mastgrau')
hs.box(0,.16,.32,1.2,.02,.46,KALT)
hs.box(0,.02,.14,.9,.14,.04,'Lärche')
schild(hs,1.05,-.05,.62,.2,.2,'ICE rot')

# The restaurant on the shoulder beside the monument, with its terrace.
RX, RD = -14.6, 4.2
RZ = hoehe(RX,RD-1.)+.02
re = Frame('Herkules-Terrassen',RX,RD,RZ,10.)
haus(re,-.5,.5,2.7,1.35,1.12,.72,'Gastputz','Ziegelrot',n=7,licht=.55)
haus(re,1.35,.3,1.3,1.7,.95,.66,'Gastputz','Ziegelrot',giebel=True,n=3,licht=.6)
re.box(-.2,-1.35,-.35,5.2,1.8,.76,'Tuff hell')
for j in range(24):
    re.box(-2.75+j*.225,-2.2,.13,.03,.03,.24,'Mastgrau')
re.box(-.2,-2.2,.26,5.2,.04,.03,'Mastgrau')
for j in range(6):
    schirm(re.child(z=.03),-2.3+j*.85,-1.35-.35*(j%2),.33,'Schloss hell' if j%2 else 'ICE rot')
wege.append(([(RX-2.4+i*.5,RD-.9) for i in range(11)],2.3))

# The reservoir in the woods, and a mountain meadow with hay bales on the other side.
wx, wd, wa, wb = WEIHER
q = [(wx+wa*1.02*cos(2*pi*i/36)*(1+.05*sin(6*pi*i/36+1)),wd+wb*1.02*sin(2*pi*i/36)*(1+.07*sin(4*pi*i/36))) for i in range(36)]
mesh('Sichelbachbecken',[xyz(wx,wd,SPIEGEL)]+[xyz(x,d,SPIEGEL) for x,d in q],[(0,1+i,1+(i+1)%36) for i in range(36)],'Fjord',True)
ufer = Frame('Ufer am Weiher')
rg = Random(23)
for i in range(46):
    e = rg.uniform(0,2*pi)
    k = rg.uniform(1.04,1.16)
    x, d = wx+wa*k*cos(e), wd+wb*k*sin(e)
    fels(ufer,x,d,hoehe(x,d)-.06,rg.uniform(.08,.2),rg.uniform(.1,.24),look=rg)
ufer.box(wx+1.3,wd-2.35,SPIEGEL+.12,.5,1.3,.05,'Lärche')
for s in (-1,1):
    for j in (-.55,.0,.55):
        ufer.box(wx+1.3+s*.22,wd-2.35+j,SPIEGEL-.05,.05,.05,.5,'Lärche')
heu = Frame('Heuballen')
for x,d,a in ((10.4,-9.4,20.),(12.9,-8.3,-15.),(15.4,-9.2,40.),(16.6,-12.4,5.),(10.,-13.6,-30.),(18.,-9.6,15.)):
    p = heu.child(x,d,hoehe(x,d)+.24,a)
    p.tube((-.26,0,0),(.26,0,0),.27,'Heu',n=12)
for x,d,a in ((8.6,-13.2,10.),(-13.,-18.6,-12.),(-17.4,-18.9,8.)):
    p = heu.child(x,d,hoehe(x,d)+.03,a)
    p.box(0,0,.14,.62,.2,.04,'Lärche')
    p.box(0,.1,.28,.62,.03,.14,'Lärche')
    for s in (-1,1):
        p.box(s*.25,0,.07,.04,.18,.14,'Mastgrau')

# --- Visitors ---------------------------------------------------------------------------------------------
tuch = ['c8433a','2f6f9c','e2b43c','f0ece0','3e8a78','d97a3e','6c5a8c','43627a','b8567a']
oben = [(*achse(r,t),DECK+.01,n) for r,t,n in ((-2.9,-.6,2),(-3.1,.9,3),(-1.9,-2.3,2),(-2.2,2.2,2),(-.3,-2.9,3),(.4,2.9,2),(-2.4,-.1,1),(1.6,-2.6,2))]
strollers('Besucher • Plattform',5,oben,tuch,.29)
wo = [achse(-r*cos(a),r*sin(a)) for r,a in ((4.7,-.9),(4.6,-.35),(5.,.05),(4.5,.4),(4.9,.85),(4.6,1.35),(4.8,1.75),(5.2,-.6),(4.4,-1.4))]
strollers('Besucher • Vorplatz',9,[(x,d,hoehe(x,d)+.05,1+i%3) for i,(x,d) in enumerate(wo)],tuch,.29,ground=lambda x,d,z: hoehe(x,d)+.05)
gang_ = [q for line,_ in wege[1:7] for q in line[4::9] if q[0]**2 < 420 and -47 < q[1] < 8]
strollers('Besucher • Wege',12,[(x,d,0.,1+(3*i)%4) for i,(x,d) in enumerate(gang_)],tuch,.3,ground=lambda x,d,z: hoehe(x,d)+.05)
strollers('Besucher • Wiese',13,[(x,d,hoehe(x,d)+.02,n) for x,d,n in ((11.6,-11.,3),(14.2,-10.6,2),(13.3,-13.9,4),(8.2,-12.8,2),(-12.6,-18.,2),(-17.8,-18.4,3),(-14.1,-18.,2))],tuch,.3)
strollers('Besucher • Zentrum',14,[(*[VX+u,VD+v],VZ+.05,n) for u,v,n in ((-2.2,-1.5,3),(-.6,-1.9,2),(1.2,-1.7,2),(2.6,-1.4,3),(-.2,-1.2,2))],tuch,.3)
strollers('Besucher • Parkplatz',15,[(x,d,hoehe(x,d)+.05,n) for x,d,n in ((-.5,-39.6,3),(3.1,-47.,3),(4.4,-47.1,2),(-4.9,-42.3,2),(2.4,-43.6,1),(.2,-36.4,2),(1.9,-33.6,3))],tuch,.3)
treppe = []
for i in range(2,STUFEN):
    for s in (-1,1):
        if rg.random() < .62:
            treppe.append((*achse(ANFANG+(i+.4)*STUFE,s*1.99),stufe(i)+.02,rg.choice((1,2,2,3))))
strollers('Besucher • Kaskaden',16,treppe,tuch,.25)
strollers('Besucher • Neptun',17,[(*achse(NEPTUN+a,b),hoehe(*achse(NEPTUN+a,b))+.02,n) for a,b,n in ((.3,3.2,3),(1.2,2.9,2),(2.2,1.,3),(2.4,-.6,2),(1.6,-2.4,2),(4.6,2.6,2),(5.4,-1.8,2),(12.3,.8,3),(12.6,-1.6,2))],tuch,.22)

# --- Woods ----------------------------------------------------------------------------------------------------
group('60  •  Habichtswald')
laub = [foliage('Laub '+h,h) for h in ('2f4a27','476a30','5d833a','779d44','93b351','b4c45e','26452f','365c3d','4e7651','5e3833','7a463b','c8ae4c')]
# The lobes inside a crown: mottled, so that they read as leaves in shade.
laub += [foliage('Laubkern '+h,h,(dark,(7.,7.,7.),.09)) for h,dark in (('48692f','213619'),('5c8439','2b4620'),('759b46','3b5a2a'),('6d4038','3e2422'))]
stamm = city_parts()
blatt = Batch(laub)


def knolle(x, d, z, r, h, tone, look, n=6):
    """One dark lobe inside a crown."""
    rows = []
    for q,w in ((-.5,.8),(.42,.84)):
        turn = look.uniform(0,1.)
        rows.append([xyz(x+r*w*u*cos(turn+2*pi*j/n),d+r*w*u*sin(turn+2*pi*j/n),z+h*q) for j in range(n) for u in (look.uniform(.84,1.16),)])
    foot, top = xyz(x,d,z-h*.95), xyz(x+.1*r*look.uniform(-1,1),d,z+h)
    for j in range(n):
        k = (j+1)%n
        for face,step in (([foot,rows[0][k],rows[0][j]],0),([rows[0][j],rows[0][k],rows[1][k],rows[1][j]],1),([rows[1][j],rows[1][k],top],2)):
            blatt.face(face,15 if tone > 8 else 12+min(2,step+(tone if step else 0)))


def laubbaum(x, d, z, h, r, n, tones, *, core=1, trunk=.26, look=None, lobes=7):
    """A broadleaf tree: dark lobes, each closed in by small leaves that grow paler towards the top."""
    look = look or Random(round(x*971)+round(d*389))
    span = TreeSpan(x,d,z,blatt)
    if h > 1.1:
        stamm.vertical(x,d,z-.2,z+.5*h,.026*h+.008,'Bark',.016*h,5)
    middle, tall = h*(1+trunk)/2, h*(1-trunk)/2
    first, around = look.uniform(0,2*pi), max(2,lobes-2)
    form = [(look.uniform(-.1,.1),look.uniform(-.1,.1),.36,.62)]
    if lobes > 5:
        form.append((look.uniform(-.2,.2),look.uniform(-.2,.2),-.2,.66))
    form += [(.5*cos(first+j*2*pi/around),.5*sin(first+j*2*pi/around),look.uniform(-.4,.14),look.uniform(.48,.63)) for j in range(around)]
    total = sum(q*q for *_,q in form)
    size = min(.21,2.3/sqrt(n))
    m0, m1 = min(tones), max(tones)
    for a,b,c,q in form:
        cx, cd, cz = x+a*r, d+b*r, z+middle+c*tall
        knolle(cx,cd,cz,q*r*.9,q*tall*.92,core,look,6 if lobes > 5 else 5)
        m, turn = max(4,round(n*q*q/total)), look.uniform(0,2*pi)
        for j in range(m):
            s = 1-1.5*(j+.5)/m
            e, t = sqrt(1-s*s), turn+2.39996*j
            o = Vector((e*cos(t),e*sin(t),s))
            f = q*look.uniform(.86,1.06)
            p = Vector((cx+o.x*f*r,cd+o.y*f*r,cz+o.z*f*tall))
            along = Vector((-sin(t),cos(t),0))
            along = along.lerp(o.cross(along),look.random())
            along = (along+o*look.uniform(-.4,.4)).normalized()
            wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
            l = r*size*look.uniform(.7,1.1)
            i = look.choice(tones)
            if s < .0 and look.random() < .55:
                i = m0
            elif s > .6 and c > -.1 and look.random() < .4:
                i = m1
            blatt.face([xyz(*w) for w in (p-along*l,p+wide*l*.6,p+along*l,p-wide*l*.6)],i)
    span.finish()


def fichte(x, d, z, h, r, n, *, look=None):
    """A spruce: whorls of drooping boughs round a dark cone."""
    look = look or Random(round(x*773)+round(d*521))
    span = TreeSpan(x,d,z,blatt)
    stamm.vertical(x,d,z-.2,z+.3*h,.022*h,'Bark',.018*h,5)
    m = max(6,round(sqrt(n*1.15)))
    k = max(5,round(n/m))
    for i in range(m):
        q = (i+.4)/m
        at, reach = h*(.13+.86*q), r*(1-q)**.86+.02*h
        turn = look.uniform(0,2*pi)
        for j in range(k if q < .72 else max(4,k-2)):
            a = turn+2*pi*j/k
            l, w = reach*look.uniform(.82,1.14), reach*look.uniform(.32,.46)+.012*h
            drop = h*(.075+.05*(1-q))*look.uniform(.7,1.2)
            c, s = cos(a), sin(a)
            blatt.face([xyz(x+.12*l*c,d+.12*l*s,z+at+.05*h),xyz(x+.62*l*c+w*s,d+.62*l*s-w*c,z+at-.42*drop),
                        xyz(x+l*c,d+l*s,z+at-drop),xyz(x+.62*l*c-w*s,d+.62*l*s+w*c,z+at-.42*drop)],look.choice((6,7,7,8) if q < .7 else (7,8,8)))
    ring = [(cos(j*pi/3),sin(j*pi/3)) for j in range(6)]
    for j in range(6):
        (a,b), (c,e) = ring[j], ring[(j+1)%6]
        blatt.face([xyz(x+.66*r*a,d+.66*r*b,z+.1*h),xyz(x+.66*r*c,d+.66*r*e,z+.1*h),xyz(x,d,z+.97*h)],6)
    span.finish()


# What the woods must not cover: outlines in the frame, each with its depth.
def blick(*points):
    return [lens.see(x,d,z) for x,d,z in points]


sicht = [(42.,blick(*[(*achse(r,2.55),lauf(r)-.05) for r in range(9,44)])),
         (43.,blick(*[(*achse(NEPTUN-1.9,t),zn-.1) for t in (-2.6,2.7)])),
         (AR,blick(*[(*achse(AR,t),AZ-.15) for t in (AT,-1.)])),
         (52.,blick(*[(*achse(TEICH-1.9,t),zt-.1) for t in (-2.4,2.5)])),
         (36.,blick((TX-1.3,TD-.7,TZ),(TX+1.3,TD-.7,TZ))),
         (30.,blick(*[(x-.2,d,hoehe(x,d)) for x,d in bach[:12:3]],(6.9,34.,hoehe(6.9,34.)))),
         (LD-1.,blick((LX-1.4,LD-1.,LZ-.1),(LX+1.4,LD-1.,LZ-.1))),
         (58.,blick(*[(*achse(SCHLOSS-1.4,t),TAL+.1) for t in (-3.6,3.6)])),
         (VD-1.6,blick((VX-3.2,VD-2.4,VZ+.1),(VX+3.4,VD-2.6,VZ+.1))),
         (RD-2.4,blick((RX-3.,RD-2.4,RZ),(RX+2.8,RD-2.4,RZ))),
         (-4.6,blick((-9.4,-4.4,.0),(-.4,-4.6,.0))),
         (-14.6,blick((8.6,-14.6,hoehe(8.6,-14.6)),(18.4,-14.2,hoehe(18.4,-14.2)))),
         (-17.6,blick((-19.,-18.,hoehe(-19.,-18.)),(-11.8,-18.,hoehe(-11.8,-18.)))),
         (-47.4,blick((-30.,-41.6,hoehe(-30.,-41.6)),(-12.,-48.2,hoehe(-12.,-48.2)),(0.,-51.2,hoehe(0.,-51.2)),(12.,-50.4,hoehe(12.,-50.4)),(30.,-43.4,hoehe(30.,-43.4)))),
         (pd-pl,blick((px-pw,pd-pl,hoehe(px,pd-pl)),(px+pw,pd-pl,hoehe(px,pd-pl))))]


def kuppe(x, d, r):
    """The greatest height above sea level for a crown at this place."""
    best = 99.
    k = lens.scale(d,hoehe(x,d))
    u0, u1 = (x-r)*k, (x+r)*k
    for tiefe,line in sicht:
        if d > tiefe-.2 or u1 < line[0][0] or u0 > line[-1][0]:
            continue
        us, tops = [p[0] for p in line], [p[1] for p in line]
        low = max([float(np.interp(u,us,tops)) for u in (max(u0,us[0]),min(u1,us[-1]))])
        best = min(best,lens.at((u0+u1)/2,low,d)[1])
    return best


rng = Random(2026)
baeume, zahl = 0, [0]*4
d = -66.
while d < 63.5:
    klein = 1.05-.0104*max(0.,d)+.003*max(0.,-d-20)
    schritt = 2.35*klein
    half = lens.reach(d)+1.
    x = -half+rng.uniform(0,schritt)
    while x < half:
        a, b = x+rng.uniform(-.36,.36)*schritt, d+rng.uniform(-.36,.36)*schritt
        x += schritt
        offenheit = offen(a,b)
        weit = neben_weg(a,b)
        r, t = lage(a,b)
        if offenheit > .45 or weit < .5*klein or (r > 57.5 and abs(t) < 4.4):
            continue
        if hypot(a-TX,b-TD) < 1.7 or hypot((a-LX)/1.9,(b-LD)/1.5) < 1. or (r < 44 and 0 < r and -2.9 < t < 2.9):
            continue
        z = hoehe(a,b)
        nadel = rng.random() < (.62 if sin(.21*a+1.3)*sin(.19*b+.4) > .45 else .1)
        h = 2.75*klein*rng.uniform(.8,1.2)*(1.16 if nadel else 1.)
        if weit < 1.5*klein or offenheit > .1:
            h *= .78
        breit = (.25 if nadel else .47)*h*rng.uniform(.9,1.12)
        h = min(h,kuppe(a,b,breit)-z)
        if h < .5*klein:
            continue
        breit = min(breit,.56*h)
        # Fewer leaves with distance: a leaf keeps about its size in the picture.
        voll = min(1.,h/(2.2*klein))
        n, lappen = (250,7) if b < -4 else (150,6) if b < 14 else (70,5) if b < 32 else (46,5) if abs(a)*lens.scale(b,z) < 10.5 else (24,4)
        if abs(a)*lens.scale(b,z) > 24.:
            n, lappen = n//2, max(4,lappen-2)
        if nadel:
            fichte(a,b,z-.05,h,breit,max(26,round((130 if b < -4 else 95 if b < 12 else 64 if b < 32 else 44)*voll)))
        else:
            q = rng.random()
            tones, core = (((9,9,10,10),9) if q < .025 else ((1,2,2,3,3,4),1) if q < .4 else ((1,1,2,2,3),0) if q < .78 else ((2,3,3,4,5),1))
            laubbaum(a,b,z-.05,h,breit,max(18,round(n*voll)),tones,core=core,lobes=lappen)
        zahl[min(3,int((b+66)/33))] += 1
        baeume += 1
    d += schritt*.88
for x,d in inseln:
    laubbaum(x,d,hoehe(x,d)+.05,1.25,.56,120,(2,3,3,4),core=1,trunk=.3)
for i in range(30):
    x = px-pw+.3+i*.5
    if x < 2.4 or x > 5.4:
        laubbaum(x,pd-pl-.35,hoehe(x,pd-pl-.35),.42,.3,20,(1,2,3),core=1,trunk=0.,lobes=4)
# Ivy and young birches on the ruin of the aqueduct.
for u,v,h,g_ in ((.35,-.2,hoch-.1,.34),(1.1,.1,hoch+.08,.4),(2.6,-.2,hoch-.28,.3),(3.6,.05,hoch+.08,.46),(4.2,-.24,.5,.42),(.1,-.26,.2,.5)):
    x, d, z = am_aq(u,v,h)
    laubbaum(x,d,z,g_,.62*g_,22,(2,3,4),core=1,trunk=0.,lobes=4)
# Bushes along the edges of the clearings.
rg = Random(77)
for i in range(1500):
    d = rg.uniform(-47.,44.)
    a, b = rg.uniform(-1,1)*lens.reach(d), d
    o = offen(a,b)
    r, t = lage(a,b)
    klein = 1.05-.0104*max(0.,b)
    if not .18 < o < .62 or neben_weg(a,b) < .25 or hypot(r,t) < 5.4 or (r > 0 and abs(t) < 2.9):
        continue
    if hypot(a-TX,b-TD) < 1.6 or hypot((a-LX)/1.8,(b-LD)/1.4) < 1.:
        continue
    z = hoehe(a,b)
    h = min(rg.uniform(.4,.85)*klein,kuppe(a,b,.4)-z)
    if h > .2:
        laubbaum(a,b,z-.04,h,.62*h,26,((2,3,3,4),(1,2,3),(3,4,5))[i%3],core=1,trunk=0.,look=rg,lobes=4)
        baeume += 1
print('Trees',baeume,zahl,'leaves',len(blatt.fs))
stamm.draw('Stämme',0,0,0)
ob = blatt.flush('Crown clusters • Habichtswald')
ob['breeze'] = .36

# --- The city along Wilhelmshöher Allee ---------------------------------------------------------------
group('70  •  Stadt')
NAH, FERN, KANTE = 62.5, 107., .4378
stadt = bd.City('Kassel',913,near=NAH,far=FERN,top=KANTE,level=TAL-.05,turn=-tau,shrink=.45,cell=(6.2,5.2),
                storey=.25,pitch=.21,street=.42,haze=(.05,.42),start=61.6)
ALLEE = 65.8
stadt.avenue([achse(r) for r in (ALLEE,80.,95.5)],2.1,trees=False)
stadt.reserve(*achse(62.4),9.6,6.6,-tau)
for i in range(16):
    # Gardens and a strip of lawn keep the view of the avenue open on its near side.
    r = ALLEE+.6+i*1.95
    q = stadt.size(achse(r)[1])
    stadt.reserve(*achse(r,2.1*q),1.9*q,2.2,-tau)


def allee():
    """Trees in front of the houses, tram tracks in the middle."""
    look = Random(3)
    r = ALLEE+.5
    while r < 95.:
        q = stadt.size(achse(r)[1])
        stadt.tree(*achse(r,-1.32*q),.3*q*look.uniform(.85,1.1))
        stadt.tree(*achse(r+.3,1.4*q),.2*q*look.uniform(.85,1.1))
        if look.random() < .55:
            stadt.tree(*achse(r+.1,2.3*q),.22*q*look.uniform(.7,1.1))
        r += .78*q


allee()

# The railway on its embankment, an ICE arriving at Kassel-Wilhelmshöhe.
BAHN = 71.6


def gleis(t):
    r = BAHN+.006*t*t*(1 if t < 0 else .4)
    x, d = achse(r,t)
    return x, d, stadt.ground(x,d)


for t in range(-26,20,2):
    x, d, z = gleis(t+1.)
    stadt.reserve(x,d,2.1,1.5,-tau)
    if t < -3:
        # Allotments and a sports field in front of the line keep it in sight.
        stadt.reserve(*achse(BAHN-2.6,t+1.),2.1,3.8,-tau)
damm = city_parts()
haze = stadt.air(BAHN)
punkte = [gleis(t*.8) for t in range(-34,27)]
profil = (-.75,0.),(-.42,.34),(.42,.34),(.75,0.)
schnitt = []
for i,(x,d,z) in enumerate(punkte):
    (a,b,_), (p,q,_) = punkte[max(0,i-1)], punkte[min(len(punkte)-1,i+1)]
    long = hypot(p-a,q-b)
    schnitt.append([(x-(q-b)/long*o,d+(p-a)/long*o,z+h) for o,h in profil])
for one,two in zip(schnitt,schnitt[1:]):
    for k,m in enumerate(('8a9a5a','Schotter','8a9a5a')):
        damm.face([one[k],two[k],two[k+1],one[k+1]],m)
for t in range(-13,10):
    x, d, z = gleis(t*2.)
    damm.block(x,d-.38,z+.72,.03,.03,.8,'Mastgrau')
    damm.block(x,d-.16,z+1.08,.02,.5,.02,'Mastgrau')
bd.veil(damm,haze)
damm.draw('Bahndamm',0,0,0)
zug = city_parts()


def wagen(t0, t1, kopf=0):
    """One car between two points of the track. The heads taper to a low nose."""
    (a,b,z), (p,q,h) = gleis(t0), gleis(t1)
    long = hypot(p-a,q-b)
    u, v = (p-a)/long, (q-b)/long
    rows = [(0.,1.,1.),(1.,1.,1.)] if not kopf else [(0.,1.,1.),(.55,1.,1.),(.84,.86,.72),(1.,.55,.3)]
    if kopf < 0:
        rows = [(1-s,w,k) for s,w,k in rows][::-1]
    for lo,hi,m in ((.4,.55,'ICE weiß'),(.55,.61,'ICE rot'),(.61,.66,'ICE weiß'),(.66,.78,'ICE Glas'),(.78,.88,'ICE weiß')):
        vs = []
        for s,w,k in rows:
            x, d, g = a+u*long*s, b+v*long*s, z+(h-z)*s
            for e,f in ((-1,lo),(1,lo),(1,hi),(-1,hi)):
                y = .17*w*(1. if f < .8 else .8)
                vs.append((x-v*e*y,d+u*e*y,g+.4+(f-.4)*k))
        n = len(rows)
        zug.add(vs,[(4*i+j,4*i+4+j,4*i+4+(j+1)%4,4*i+(j+1)%4) for i in range(n-1) for j in range(4)]
                +[(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)],m)


for i in range(8):
    wagen(-13.4+i*1.36,-13.4+i*1.36+1.31,-1 if i == 0 else 1 if i == 7 else 0)
bd.veil(zug,.6*haze)
zug.draw('ICE',0,0,0)

# Orchards and avenues of the park edge between the palace, the aqueduct and the line. They stay low.
look = Random(31)
for i in range(420):
    r, t = look.uniform(63.4,BAHN-1.1), look.uniform(-30.,17.)
    if (abs(t) < 5. and r < 66.4) or -1.9 < t < 3.4 or (r > 66.5 and 3. < t < 7.) or look.random() > (.95 if r < 66 else .5):
        continue
    x, d = achse(r,t)
    if d > 62.6 and abs(x) < lens.reach(d):
        stadt.tree(x,d,look.uniform(.17,.32))

# The station with the great canopy over its forecourt, on the right of the avenue.
bf = city_parts()
bf.block(0,0,1.02,4.4,2.6,.12,'e9e6de')
bf.block(0,0,1.11,4.2,2.4,.05,'c9c7c0')
for i in range(6):
    for j in range(3):
        bf.vertical(-1.9+i*.76,-1.05+j*1.05,0,.98,.05,'e4e0d6',n=6)
bf.block(.4,1.9,.45,4.6,1.3,.9,'d8d2c6')
for i in range(12):
    bf.block(-1.6+i*.36,1.24,.5,.26,.03,.5,'Fensterlicht' if i%3 else 'cool')
x, d = achse(BAHN-2.1,3.7)
stadt.put(bf,x,d,-tau,name='Bahnhof Wilhelmshöhe',scale=.62,flood=.25)
for k in (1.4,3.2,5.):
    b = city_parts()
    b.block(0,0,.72,1.7,.5,.06,'cfd2d2')
    for i in (-.6,0.,.6):
        b.block(i,0,.36,.05,.05,.7,'Mastgrau')
    x, d, z = gleis(k)
    bd.put(b,f'Bahnsteig {k}',x,d+.5,z+.2,-tau,haze=haze)

# Churches and squares.
stadt.put(bd.church(3.4,2,wall='stone',trim='sandstone',head='needle',cap='stone',roof='redtile',slim=1.15,nave=.8),*achse(90.4,-4.3),.35,name='St. Martin',flood=.7)
stadt.put(bd.church(3.1,1,wall='sandstone',head='spire',cap='slate',nave=.28,slim=.95),*achse(88.2,-7.4),-.25,name='Lutherkirche',flood=.4)
stadt.put(bd.church(2.3,1,wall='cream',head='pyramid',cap='redtile',nave=.9),*achse(80.6,-8.4),.5,name='Kirche im Vorderen Westen',flood=.4)
stadt.put(bd.church(2.2,2,wall='sandstone',head='spire',cap='copper',nave=.8),*achse(83.5,-13.6),.6,name='Friedenskirche',flood=.3)
stadt.put(bd.church(2.3,1,wall='white',head='helm',cap='slate',nave=.8,storeys=2),*achse(73.4,-18.6),.4,name='Kirche Kirchditmold',flood=.5)
stadt.put(bd.church(2.1,1,wall='white',head='needle',cap='slate',nave=.8),*achse(77.4,19.6),-.5,name='Kirche in Wehlheiden',flood=.3)
stadt.put(bd.domed(1.5,1.8,wall='sandstone',cap='copper',turrets=2),*achse(91.6,-1.9),-.1,name='Rathaus',flood=.5)

# Friedrichsplatz: an open lawn with the Fridericianum at its side.
fp = achse(97.2,-.2)
stadt.reserve(*fp,3.4,2.8,-tau)
g = stadt.ground(*fp)
b = city_parts()
b.face([(-1.5,-1.2,.05),(1.5,-1.2,.05),(1.5,1.2,.05),(-1.5,1.2,.05)],'8fae55')
b.block(-.4,1.9,.42,2.9,.6,.84,'f1dfb8')
b.block(-.4,1.9,.88,3.,.7,.08,'fbf0d6')
for i in range(6):
    b.vertical(-.95+i*.22,1.5,.05,.72,.05,'fbf0d6',n=6)
b.add([(-1.1,1.4,.78),(.3,1.4,.78),(-.4,1.4,1.12),(-1.1,1.9,.78),(.3,1.9,.78),(-.4,1.9,1.12)],[(0,1,2),(1,4,5,2),(0,2,5,3)],'fbf0d6')
for i in range(9):
    b.block(-1.7+i*.33,1.59,.45,.14,.02,.34,'Fensterlicht' if i%2 else 'cool')
bd.put(b,'Friedrichsplatz und Fridericianum',*fp,g,-tau,haze=stadt.air(fp[1]),flood=.5,scale=.8)

# The Karlsaue lies closer than in life, a green wedge that opens towards the viewer: the lake with the swan island,
# the yellow Orangery behind it, the documenta hall at the edge of the slope on the left, the Fulda on the right.
stadt.reserve(*achse(86.,8.95),12.4,25.,-.084)
stadt.reserve(*achse(101.5,8.),14.,5.6,-tau)


def fulda(r):
    """The middle of the river beside the meadow, in metres right of the axis."""
    return 15.1-.155*(r-80.)


def aue(r):
    """Left and right border of the meadow."""
    bank = 16.2 if r < 77.6 else fulda(r)-1.65
    if 77.6 <= r < 79.6:
        bank = 16.2+(fulda(79.6)-1.65-16.2)*(r-77.6)/2
    return 4.4-.135*(r-74.), bank


def oval(r, t, a, b, m, hoch, n=14):
    """An oval lying on the slope, cut into strips across the view."""
    x, d = achse(r,t)
    kante = [(a*sin(pi*i/n),d-b*cos(pi*i/n)) for i in range(n+1)]
    for (u,p),(v,q) in zip(kante,kante[1:]):
        e, f = stadt.ground(x,p)+hoch, stadt.ground(x,q)+hoch
        unten = [(x-u,p,e),(x+u,p,e)] if u > .01 else [(x,p,e)]
        oben = [(x+v,q,f),(x-v,q,f)] if v > .01 else [(x,q,f)]
        stadt.batch(p,'quays').face(unten+oben,m)


fluss = [achse(r,t) for r,t in ((79.6,38.),(79.6,28.),(79.7,20.),(81.2,15.9),(84.,fulda(84.)),(90.,fulda(90.)),(96.,fulda(96.)),
                               (99.6,10.4),(102.,4.),(103.2,-5.),(103.2,-16.),(103.,-32.))]
stadt.river(fluss,1.5,drop=.12,trees=False)
gruen, kies = (bd._matter(m,stadt.haze,stadt.sky) for m in ('8fae55','dcc69e'))
nass = bd._wet(stadt.haze,stadt.sky,'3a6880')
for i in range(24):
    r0, r1 = 73.3+24.9*i/24, 73.3+24.9*(i+1)/24
    (a,b), (p,q) = aue(r0), aue(r1)
    for j in range(8):
        ecken = [achse(r0,a+(b-a)*j/8),achse(r0,a+(b-a)*(j+1)/8),achse(r1,p+(q-p)*(j+1)/8),achse(r1,p+(q-p)*j/8)]
        stadt.batch(ecken[0][1],'quays').face([(x,d,stadt.ground(x,d)+.03) for x,d in ecken],gruen)
fluss = bd._walk(fluss,1.)
for p,q in zip(fluss,fluss[1:]):
    # Grass instead of paving on the bank towards the meadow.
    r, t = lage(*p[:2])
    if r < 97. and t < 18.5:
        w = 2.6 if t < 15.2 else 1.65
        ecken = [(o[0]-s*o[3],o[1]+s*o[2],h) for o,s,h in ((p,w,-.03),(p,1.,.07),(q,1.,.07),(q,w,-.03))]
        stadt.batch(p[1],'quays').face([(x,d,stadt.ground(x,d)+h) for x,d,h in ecken],gruen)
for t in (4.9,8.3,11.6):
    # The three avenues that meet in front of the Orangery.
    for i in range(8):
        ecken = [achse(r,8.2+(t-8.2)*(95.4-r)/7.6+s*.17) for r,s in ((87.8+.95*i,-1),(87.8+.95*i,1),(88.75+.95*i,1),(88.75+.95*i,-1))]
        stadt.batch(ecken[0][1],'quays').face([(x,d,stadt.ground(x,d)+.055) for x,d in ecken],kies)
AUETEICH = 83.,8.5,2.9,3.2
oval(*AUETEICH[:2],3.2,3.7,kies,.055)
oval(*AUETEICH,nass,.08)
oval(76.9,12.7,1.5,.8,nass,.055,n=8)
insel = city_parts()
lathe(insel,0,0,[(-.25,.95),(.2,.9),(.28,.6),(.3,0.)],'7f9f4a',16)
insel.vs = [(u,.55*v,z) for u,v,z in insel.vs]
x, d = achse(83.4,7.5)
bd.put(insel,'Schwaneninsel',x,d,stadt.ground(x,d)+.02,0.,haze=stadt.air(d))
insel = city_parts()
lathe(insel,.32,-.02,[(.24,.3),(.35,.3),(.35,0.)],'fbf6ea',10)
for i in range(6):
    insel.vertical(.32+.22*cos(pi*i/3+.5),-.02+.22*sin(pi*i/3+.5),.35,.7,.028,'fbf6ea',n=5)
lathe(insel,.32,-.02,[(.7,.29),(.77,.29),(.77,.25),(.9,.17),(.97,.0)],'fbf6ea',10)
bd.put(insel,'Tempel auf der Schwaneninsel',x,d,stadt.ground(x,d)+.02,0.,haze=stadt.air(d),flood=.4)
for u,v,h in ((-.5,.1,.24),(-.2,.2,.2),(-.3,-.2,.12)):
    stadt.tree(x+u,d+v,h,stadt.ground(x,d)+.26)

# The documenta hall: a long curved wall of glass, white cabinets on its roof and the great hall at the end.
b = city_parts()


def bogen(u):
    return -.36-.2*(1-((u+.45)/1.25)**2)


b.block(0,.05,.04,3.7,1.5,.08,'d8d2c6')
us = [-1.7+2.5*i/12 for i in range(13)]
for i,(u,v) in enumerate(zip(us,us[1:])):
    b.face([(u,bogen(u),.08),(v,bogen(v),.08),(v,bogen(v),.58),(u,bogen(u),.58)],'Fensterlicht' if i%3 else 'cool')
    b.block(u,bogen(u)-.01,.33,.03,.03,.49,'f6f3ec')
rand = [(u,bogen(u)-.08) for u in us]+[(.8,.5),(-1.7,.5)]
n = len(rand)
b.add([(u,v,z) for z in (.58,.64) for u,v in rand],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'f6f3ec')
b.block(-.45,.1,.325,2.46,.76,.48,'e9e6de')
for i in range(4):
    h = .12+.05*i
    b.block(-1.35+.56*i,.16,.63+h/2,.42,.5,h,'f6f3ec')
b.block(1.26,0.,.5,.9,1.,.84,'e4e6e6')
for i in range(3):
    for j in range(2):
        b.block(.97+.29*i,-.505,.32+.36*j,.24,.02,.3,'Fensterlicht' if i+j != 2 else 'cool')
b.add([(u,v,z) for z in (.91,1.) for u,v in ((.76,-.58),(1.76,-.58),(1.76,.56),(.76,.56))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'b9c0c4')
stadt.put(b,*achse(91.3,3.6),-tau,name='documenta-Halle',flood=.4,scale=.8)
b = city_parts()
b.block(0,0,.42,5.4,.55,.84,'f3c65c')
b.block(0,0,.88,5.5,.66,.08,'fbf0d6')
b.block(0,0,1.,5.3,.46,.16,'8b929c')
for x,w,h in ((0.,1.15,1.35),(-2.7,.85,1.2),(2.7,.85,1.2)):
    b.block(x,-.05,h/2,w,.9,h,'f7d06a')
    b.block(x,-.05,h+.03,w+.1,1.,.07,'fbf0d6')
    lathe(b,x,-.05,[(h+.06,.36*w),(h+.22,.4*w),(h+.42,.3*w),(h+.52,.1*w),(h+.72,.06*w),(h+.74,.0)],'copper',10)
for i in range(24):
    x = -2.55+i*.222
    b.block(x,-.29 if abs(x) > .6 else -.52,.45,.12,.02,.5,'Fensterlicht' if i%4 else 'cool')
bd.put(b,'Orangerie',*achse(96.4,8.2),stadt.ground(*achse(96.4,8.2)),-tau,haze=stadt.air(95.),flood=.7,scale=.78)
look = Random(12)
# Trees frame the wedge and stay low in front of the lake, the hall and the Orangery.
for i in range(15):
    r = 74.+.85*i
    stadt.tree(*achse(r,aue(r)[0]+look.uniform(.1,.5)),look.uniform(.16,.23))
for i in range(13):
    r = 81.6+1.1*i
    stadt.tree(*achse(r,aue(r)[1]-look.uniform(.2,.5)),look.uniform(.15,.22))
for i in range(26):
    t = 4.8+.44*i
    if not 11.3 < t < 14.1:
        stadt.tree(*achse(look.uniform(73.7,75.6),t),look.uniform(.14,.25))
for r,t,h in ((92.4,5.5,.22),(93.6,5.2,.27),(94.8,5.4,.25),(95.8,5.,.28),(94.6,11.,.2),(95.9,11.2,.25),(97.,11.1,.27),(80.2,5.1,.2),(81.9,4.8,.23),(84.6,4.6,.2),
              (86.8,5.,.17),(80.4,11.9,.19),(83.2,12.,.17),(86.2,11.7,.16),(87.3,6.4,.13),(87.4,10.2,.13)):
    stadt.tree(*achse(r,t),h)
for t in (4.9,11.6):
    for i in range(6):
        for s in (-1,1):
            r = 88.4+1.05*i
            stadt.tree(*achse(r,8.2+(t-8.2)*(95.4-r)/7.6+s*.42),.105)
for i in range(40):
    stadt.tree(*achse(look.uniform(98.4,100.4),look.uniform(2.6,9.)),look.uniform(.18,.3))
# Two white boats of the Fulda line.
for r in (84.2,90.4):
    boot = city_parts()
    boot.block(0,0,.07,.3,1.2,.14,'f6f3ec')
    boot.block(0,0,.085,.31,1.21,.03,'c8443a')
    boot.block(0,.05,.2,.24,.8,.13,'cool')
    boot.block(0,.05,.28,.28,.9,.03,'fbf6ea')
    x, d = achse(r,fulda(r))
    bd.put(boot,f'Boot {r:.0f}',x,d,stadt.ground(x,d)-.1*stadt.size(d),-.035,haze=stadt.air(d),scale=.9)
stadt.put(bd.chimney(3.,steam=2.),*achse(98.,17.5),0.,name='Kraftwerk')


def viertel(x, d):
    r, t = lage(x,d)
    if r < 71:
        return 'villas'
    if t < -24 and r > 84:
        return 'industry'
    if t > 17 and r > 78:
        return 'estate' if stadt.rng.random() < .4 else 'villas'
    if r > 87 and abs(t) < 9:
        return 'old' if stadt.rng.random() < .35 else 'quarter'
    q = stadt.rng.random()
    return 'park' if q < .07 else 'villas' if q < (.45 if r < 78 else .16) else 'quarter'


stadt.fill(kinds=viertel,walls=('f1e2c4','e9cfa4','e2b98f','f3ece0','d9a98a','d8cdb8','cfd6d2'),
           roofs=('b8553c','a54a35','c2674a','93493a','b8553c','6c6f7a'),roof=('gable','hip','gable'),rise=.42,floors=(3,4,4,5),
           slabs=(4,5,6,7),leafy=1.15,lit=.34,lamps=6,lawn='7f9a52')
stadt.stats()

# --- Horizon ----------------------------------------------------------------------------------------------
group('80  •  Horizont')
FUSS_H = .4386
meissner = bd.mountains('Hoher Meißner',[(2.2,.03),(3.8,.2),(4.8,.72),(5.5,1.3),(6.,1.45),(7.4,1.49),(9.4,1.52),(11.8,1.5),(12.5,1.36),(13.3,.9),(14.4,.45),(16.,.2),(19,.1)],
                        d=192,foot=FUSS_H,haze=.52,rugged=.25,soft=True,seed=4,treeline=.9,canopy=.03,detail=.7)
kaufungen = bd.hills('Kaufunger Wald',[(-31,.35),(-24,.5),(-17,.72),(-11,.95),(-6,.9),(-2,.72),(2,.62),(5,.5),(9,.45),(12,.55),(14.6,.9),(16.,1.02),(17.6,.8),(21,.6),(31,.5)],
                     d=168,foot=FUSS_H,haze=.38,seed=6,detail=.65)
soehre = bd.hills('Söhre',[(9,.02),(12.5,.22),(16,.5),(20,.95),(24,1.25),(31,1.4)],d=148,foot=FUSS_H,haze=.27,seed=9,detail=.65)
rein = bd.hills('Reinhardswald',[(-31,1.1),(-26,.92),(-21,.6),(-17,.3),(-13,.02)],d=150,foot=FUSS_H,haze=.3,seed=13,detail=.65)
for i,(ridge,u) in enumerate(((kaufungen,-12.4),(kaufungen,-10.7),(kaufungen,-9.2),(soehre,20.4),(soehre,22.1),(soehre,23.9))):
    x, d, z = ridge.crest(u)
    bd.put(bd.turbine(1.5,angle=.3+.7*i),f'Valley • Windrad {i}',x,d,z-.06,0.,haze=.34,paint=True)
for u,h in ((8.3,.55),(9.4,.42)):
    x, d, z = meissner.crest(u)
    b = city_parts()
    b.vertical(0,0,-.1,h,.03,'d8d2cc',.012,n=5)
    bd.put(b,f'Valley • Sender Meißner {h}',x,d,z,0.,haze=.45,paint=True)

# --- Lamps --------------------------------------------------------------------------------------------------
group('90  •  Licht')
surface('Laternenglas','ffd08a',.4,glow=9.)
pfosten = Frame('Laternen')


def laterne(x, d, z, h=.78, power=9., *, licht=True, tone='ffbd74', r=.05):
    pfosten.tube((x,d,z-.1),(x,d,z+h),.017,'Mastgrau',.012,n=5)
    pfosten.lump(x,d,z+h+r*.7,r,r,r*1.15,'Laternenglas',n=6)
    if licht:
        lamp('Laterne',xyz(x,d,z+h+.12),power,.09,tone)


# The monument in floodlight: the west side from the forecourt, the pyramid from the terrace, the statue from below.
for a,w in ((-.95,60.),(-.35,75.),(.35,75.),(.95,60.)):
    okt.light('Oktogon • Strahler',(8.*sin(a),-8.*cos(a),.3),w,.7,'ffb765',(2.*sin(a),-2.*cos(a),2.1))
for u,v,w in ((-1.5,-.2,26.),(1.5,-.2,26.),(2.4,2.,18.),(-2.4,2.,18.)):
    okt.light('Pyramide • Strahler',(u,v,DECK+.15),w,.22,'ffc27a',(0.,2.5,DECK+3.1))
for u,w in ((-1.,13.),(.9,10.)):
    okt.light('Herkules • Strahler',(u,1.2,DECK+KOPF-.2),w,.14,'ffe9c6',(0.,2.5,DECK+KOPF+1.1))
okt.light('Hof',(0.,0.,2.6),14.,.3,'ffae5a')
for a in (-1.7,-1.1,-.55,.55,1.1,1.65):
    x, d = achse(-5.75*cos(a),5.75*sin(a))
    laterne(x,d,hoehe(x,d))
for i in range(1,STUFEN,2):
    for s in (-1,1):
        x, d = achse(ANFANG+(i+.5)*STUFE,s*2.36)
        laterne(x,d,stufe(i)+.1,.42,5.5,r=.04,licht=(i//2+(s > 0))%2 == 0)
for i in (2,6,10,13):
    x, d = achse(ANFANG+(i+.4)*STUFE,0.)
    lamp('Kaskade',xyz(x,d,stufe(i)+.55),7.,.3,'cfe6ff')
x, d = achse(NEPTUN+.3)
lamp('Neptunbassin',xyz(x,d,zn+.6),9.,.4,'cfe6ff')
x, d = achse(TEICH-1.2)
lamp('Große Fontäne',xyz(x,d,zt+.3),26.,.2,'e8f2ff',xyz(*achse(TEICH),zt+1.7))
lamp('Aquädukt',xyz(*achse(AR-1.8,-4.6),AZ+.3),22.,.4,'ffc27a',xyz(*achse(AR,-4.4),AZ+1.3))
lamp('Aquädukt',xyz(*achse(AR-1.5,-1.9),AZ+.3),12.,.3,'dcebff',xyz(*achse(AR,-1.9),AZ+1.1))
tb.light('Teufelsbrücke',(-.2,-1.3,.2),9.,.25,'ffbd74',(0.,.2,.6))
lb.light('Löwenburg',(-1.3,-1.8,.1),17.,.3,'ffb765',(-.4,-.4,1.))
lb.light('Löwenburg',(1.2,-1.8,.1),17.,.3,'ffb765',(.5,-.2,1.1))
for u,w in ((-2.5,15.),(-.7,15.),(.7,15.),(2.5,15.)):
    schloss.light('Schloss',(u,-1.75 if abs(u) < 1 else -1.95,.12),w,.3,'ffc988',(u*.96,-.3,.8))
for i,(line,half) in enumerate(wege[1:7]):
    run, last = 0., line[0]
    for x,d in line:
        run += hypot(x-last[0],d-last[1])
        last = x,d
        if run > 3.6 and abs(x)*lens.scale(d) < 22 and -48 < d < 9 and hypot(x-hx,d-hd) > 6.4:
            run = 0.
            laterne(x+half+.12,d+.1,hoehe(x+half+.12,d+.1),power=8.)
for u in (-2.3,-.4,1.8):
    vz.light('Besucherzentrum',(u,-1.35,1.),9.,.35,'ffc27a')
for u in (-1.5,1.2):
    re.light('Terrasse',(u,-1.5,1.2),9.,.35,'ffb765')
for x,d in inseln[::2]:
    laterne(x+1.15,d,hoehe(x,d)+.05,1.35,16.)
laterne(5.2,-46.7,hoehe(5.2,-46.7),1.2,12.)
r = ALLEE+1.5
while r < 95:
    q = stadt.size(achse(r)[1])
    x, d = achse(r,0.)
    lamp('Wilhelmshöher Allee',xyz(x,d,stadt.ground(x,d)+.75*q),9.*q*q,.25,'ffbd74')
    r += 3.6
x, d = achse(BAHN-3.2,3.6)
lamp('Bahnhof',xyz(x,d,stadt.ground(x,d)+.5),6.,.3,'ffe0b0')
finish()
