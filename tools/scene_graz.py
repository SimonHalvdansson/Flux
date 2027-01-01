"""Graz • from the Lend quarter across the Mur to the Clock Tower on the Schlossberg.

The view looks north-east. A tram leaves the roofs of Lend, passes the blue skin of
the Kunsthaus and crosses the Erzherzog-Johann bridge into the old town. Beyond the
rock the city runs on through Geidorf to Mariatrost, the Schöckl and the first Alps.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, exp, hypot, log, pi, radians, sin, sqrt, tau
from random import Random

from city_districts import District
from city_plots import Plots
from civic import frieze, lathe, polygon, rings, saloon, strollers, tyre_offset
from hillside import TreeSpan, aim_camera, color, lamp, leaves, material, mesh, surface, xyz

pitch, distance, target = 11., 240., 6.75
aim_camera(xyz(0,-distance*cos(radians(pitch)),target+distance*sin(radians(pitch))),pitch,470.)
sc['orbit_target'] = tuple(xyz(0,0,target))
import backdrop as bd

lens = bd.Lens()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- Lines on the map --------------------------------------------------------------------

class Weg:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points):
        for _ in range(3):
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
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = heading(i)+(heading(i+1)-heading(i))*t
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

    def station(self, d):
        """Arc length where the line reaches a depth."""
        return next(s for (_,b),s in zip(self.p,self.s) if b >= d)


MUR = Weg([(21,-108),(19.5,-77),(18.2,-60),(16.2,-44),(13.5,-30),(10.2,-19.5),(5,-10.4),(-2,-2.9),
           (-8.2,2.8),(-11.8,9.5),(-12.6,18),(-12.7,28),(-12.6,42),(-12.3,58),(-12,76),(-12.5,112)])
GASSE = Weg([(-15,-108),(-12.6,-90),(-10.6,-77),(-7.7,-60),(-4.6,-44),(-1.2,-31.5),(2,-24.6),
             (5.7,-19.6),(9.7,-17.6),(13.6,-15.6),(17.5,-13.4),(20.5,-9.5),(22.,-4)])


def breite(d):
    """Half the width of the river."""
    return 4.1-.7*smooth((d-6)/20)


def stadt(x, d):
    """Street level. The old town lies a little higher and climbs to the cathedral."""
    q = smooth((MUR.near(x,d)[0]+2)/4)
    z = .45+.4*q
    z += (.55-z)*smooth((d-14)/14)
    return z+.7*exp(-((x-12.5)/4)**2-((d-8)/4)**2)


# Kaiser-Franz-Josef-Kai to the shoulder below the upper station.
TAL = (-7.16,9.23)
LAUF = (4.39,8.12)
STRECKE = hypot(*LAUF)
STEIGUNG = .6
GLEIS = 1.087


def bahnort(x,d):
    u,v = x-TAL[0],d-TAL[1]
    return (u*LAUF[0]+v*LAUF[1])/STRECKE,(v*LAUF[0]-u*LAUF[1])/STRECKE


@lru_cache(None)
def berg(x, d, rough=1.):
    """The Schlossberg: cliffs towards the river and the town, a long back behind."""
    found = 0.
    for cx,cd,rx,rd,top,left,right,front,back in (
            (2.7,14.4,3.1,2.5,6.6,4.8,6.6,6.4,12.),
            (-1.5,15.2,1.7,2.1,6.3,4.4,6.,6.6,9.),
            (1.,25.5,3.2,7.5,7.1,3.9,9.,8.,9.),
            (7.6,18.5,2.,3.,4.6,6.,5.5,7.,8.)):
        u, v = x-cx, d-cd
        q = hypot(u/rx,v/rd)
        if q <= 1:
            z = top
        else:
            a, b = (u/rx/q)**2, (v/rd/q)**2
            t = hypot(u,v)*(1-1/q)/(a*(left if u < 0 else right)+b*(front if v < 0 else back))
            z = top*(1-t)**1.15 if t < 1 else -2*(t-1)
        found += exp(z/.45)
    z = .45*log(found)
    # Ledges on the cliffs, gullies everywhere but on the terraces and beside the stairs.
    calm = smooth((x+5.2)/.8)*smooth((.5-x)/.7)*smooth((14.5-d)/1.5)
    steep = rough*(1-.9*calm)*min(1.,max(0.,(6.6-z)/1.2))*min(1.,max(0.,z/1.5))
    face = smooth((14-d)/3)*smooth((5-x)/4)
    z += steep*(.2*face*sin(tau*(z+.2*sin(.9*x))/1.5)+.17*sin(1.9*x+.8*d)+.12*sin(3.1*d-1.3*x)+.08*sin(5.3*x+2.*d))
    # A shallow cutting and an embankment where the line meets the slope.
    u,v = bahnort(x,d)
    if 2.6 < u < STRECKE+1.5 and abs(v)<1.6:
        f = smooth((u-2.6)/1.7)*smooth((1.6-abs(v))/.72)*smooth((STRECKE+1.5-u)/.8)
        rail = GLEIS+STEIGUNG*min(u,STRECKE)
        z += f*(max(rail-.52,min(rail-.273,z))-z)
    return z


@lru_cache(None)
def hang(x, z):
    """Depth at which the front of the rock reaches a height, without its gullies."""
    a, b = 1.,17.
    for _ in range(18):
        m = (a+b)/2
        a, b = (m,b) if berg(x,m,0.) < z else (a,m)
    return b


def boden(x, d):
    return max(stadt(x,d),berg(x,d))


def band(b, weg, stations, section, mat):
    """Sweep a cross-section of (offset, height) along a way, from left to right.

    Offsets may be functions of the station, heights functions of (x, d, station).
    """
    rows = []
    for s in stations:
        rows.append([])
        for u,z in section:
            x, d, _ = weg.at(s,u(s) if callable(u) else u)
            rows[-1].append((x,d,z(x,d,s) if callable(z) else z))
    for p,q in zip(rows,rows[1:]):
        for k in range(len(section)-1):
            b.face([p[k],p[k+1],q[k+1],q[k]],mat)


def steps(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


# --- Materials ---------------------------------------------------------------------------

def putz(tone):
    dark = ''.join('%02x'%round(int(tone[i:i+2],16)*.86) for i in (0,2,4))
    return surface('Putz '+tone,tone,.86,texture=(dark,(1.1,1.1,1.6),.006))


PUTZ = [putz(t) for t in ('ecd7a4','e6bb62','efe3ca','e0a284','d08d72','b7c4a0','f3eee4','dac4a9',
                          'a9bcc6','e9c98c','c9a58c','e8dcc4')]
ZIEGEL = [city_bond(surface(f'Ziegel {a}',a,.82,texture=(b,(1.1,1.1,1.6),.02)),course=.075)
          for a,b in (('ad5a3a','87402a'),('96492f','703323'),('b87250','93523a'),('7d4636','5c3129'),
                      ('9a6a54','75493b'))]
city_paving(surface('Pflaster','bbab96',.88,texture=('94846f',(1.7,1.7,1.7),.012)),.74,.5,.4)
city_paving(surface('Gehsteig','cbbea9',.86,texture=('a49683',(2.6,2.6,2.6),.008)),.44,.32,-.16)
city_paving(surface('Gleispflaster','a39588',.8,texture=('776b62',(3.1,3.1,3.1),.012)),.24,.15,-.16)
surface('Asphalt','6f6c6b',.9,texture=('57545a',(2.2,2.2,2.2),.008))
surface('Uferwiese','7f9448',.92,texture=('4c6631',(1.6,1.6,1.6),.07))
city_bond(surface('Bruchstein','b8a88d',.9,texture=('867762',(2.2,2.2,2.2),.03)),True)


def fels(name, light, dark, moss, turf):
    """Pale dolomite on steep faces, turf and undergrowth on every ledge."""
    mat = surface(name,light,.9,texture=(dark,(1.7,1.7,3.6),.1))
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    stone = bs.inputs['Base Color'].links[0].from_socket
    geo, axes, noise = new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeTexNoise')
    link(geo.outputs['Normal'],axes.inputs[0])
    noise.inputs['Scale'].default_value = 1.9
    noise.inputs['Detail'].default_value = 4.
    link(geo.outputs['Position'],noise.inputs['Vector'])
    field = new('ShaderNodeMath')
    field.operation = 'MULTIPLY_ADD'
    link(noise.outputs[0],field.inputs[0])
    field.inputs[1].default_value = .7
    link(axes.outputs[2],field.inputs[2])
    share = new('ShaderNodeMapRange')
    share.inputs['From Min'].default_value, share.inputs['From Max'].default_value = .93,1.12
    link(field.outputs[0],share.inputs[0])
    grass = new('ShaderNodeValToRGB')
    a, b = grass.color_ramp.elements
    a.position, b.position, a.color, b.color = .35,.65,color(moss),color(turf)
    link(noise.outputs[0],grass.inputs[0])
    blend = new('ShaderNodeMixRGB')
    for s,v in zip(blend.inputs,(share.outputs[0],stone,grass.outputs[0])):
        link(v,s)
    link(blend.outputs[0],bs.inputs['Base Color'])
    return mat


fels('Dolomit','bfb39b','867c6b','42582c','6f8740')

plots = Plots()

group('11  •  Grund und Mur')
near, far = -96., 30.
nd = round(far-near)
cells = {}
vs, fs = [], []
for j in range(nd+1):
    d = near+j
    half = int(min(66.,lens.reach(d)+5))
    for x in range(-half,half+1):
        e = abs(MUR.near(x,d)[0])-breite(d)
        cells[x,j] = len(vs)
        vs.append(xyz(x,d,-1.4 if e < .7 else stadt(x,d)))
for (x,j),k in cells.items():
    q = cells.get((x+1,j)),cells.get((x+1,j+1)),cells.get((x,j+1))
    if None not in q and max(vs[i].z for i in (k,*q)) > -1.3:
        fs.append((k,*q))
mesh('Road bed',vs,fs,'Pflaster',True)

wasser = material('Fjord')
bs = wasser.node_tree.nodes['Principled BSDF']
ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f5a50'),color('4f9a84')
bs.inputs['Roughness'].default_value = .12
quai = steps(0.,MUR.station(30.6),1.1)
seite = lambda k,o: lambda s: k*(breite(MUR.at(s)[1])+o)
auf = lambda h: lambda x,d,s: stadt(x,d)+h
b = city_parts()
band(b,MUR,quai,[(seite(-1,.95),auf(.05)),(seite(-1,.45),.22),(seite(-1,-.35),-.3)],'Uferwiese')
b.draw('Bank',0,0,0)
b = city_parts()
band(b,MUR,quai,[(seite(-1,2.2),auf(-.05)),(seite(-1,2.2),auf(.05)),(seite(-1,.95),auf(.05))],'Gehsteig')
band(b,MUR,quai,[(seite(1,0.),auf(.05)),(seite(1,2.2),auf(.05)),(seite(1,2.2),auf(-.05))],'Gehsteig')
band(b,MUR,quai,[(seite(1,0.),-.5),(seite(1,0.),auf(.22)),(seite(1,.14),auf(.22)),(seite(1,.14),auf(.0))],'Bruchstein')
band(b,MUR,quai,[(seite(1,-.62),-.5),(seite(1,-.62),.13),(seite(1,.02),.13)],'Gehsteig')
x, d, _ = MUR.at(MUR.station(30.2))
b.block(x-breite(d)-.62,d,.0,1.7,.9,1.26,'Bruchstein')
b.draw('Kai',0,0,0)

group('12  •  Schlossberg')
step = .3
xs, ds = [-9.+i*step for i in range(84)], [.6+j*step for j in range(152)]
rauh = Random(17)
index, vs, fs = {}, [], []
for i,x in enumerate(xs):
    for j,d in enumerate(ds):
        z, s = berg(x,d), stadt(x,d)
        if z > s-.5:
            lose = .09*smooth((z-s)/1.2)*(1 if z < 6.4 else .1)
            index[i,j] = len(vs)
            vs.append(xyz(x+rauh.uniform(-lose,lose),d+rauh.uniform(-lose,lose),z+rauh.uniform(-lose,lose)))
for (i,j),k in index.items():
    q = index.get((i+1,j)),index.get((i+1,j+1)),index.get((i,j+1))
    if None not in q:
        fs.append((k,*q))
mesh('Castle hill',vs,fs,'Dolomit')


def mauer(b, points, top, finish='Bruchstein', dicke=.2, tief=.35, anlauf=.07):
    """A battered wall through (x, d) points, its outer face to the right, founded in the slope."""
    def quer(i):
        (a,c),(u,v) = points[max(0,i-1)],points[min(len(points)-1,i+1)]
        n = hypot(u-a,v-c)
        return (v-c)/n,-(u-a)/n
    for i,(p,q) in enumerate(zip(points,points[1:])):
        n = max(1,round(hypot(q[0]-p[0],q[1]-p[1])/.45))
        a, c = quer(i),quer(i+1)
        run = []
        for k in range(n+1):
            t = k/n
            x, d = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
            u, v = a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t
            foot = min(boden(x,d),boden(x+.3*u,d+.3*v))-tief
            g = anlauf*(top-foot)
            run.append([(x+u*g,d+v*g,foot),(x,d,top-.07),(x+.04*u,d+.04*v,top-.07),(x+.04*u,d+.04*v,top),
                        (x-dicke*u,d-dicke*v,top),(x-dicke*u,d-dicke*v,top-.3)])
        for r,s in zip(run,run[1:]):
            for k in range(5):
                b.face([r[k],s[k],s[k+1],r[k+1]],finish if k in (0,4) else 'stone')


# The bastion under the tower and its gravel terrace.
bastei = [(-.7,14.2),(-.5,12.5),(.5,11.5),(2.9,10.8),(5.2,11.5),(6.2,13.4),(6.3,15.4)]
b = city_parts()
mauer(b,bastei,6.86)
mauer(b,[(-1.9,25.),(-1.8,22.4),(-.8,21.2),(1.6,20.8),(2.8,22.)],8.,anlauf=.05)
b.draw('Bürgerbastei und Stallbastei',0,0,0)
surface('Kies','cbbb9f',.92,texture=('ab9a80',(3.,3.,3.),.015))
b = city_parts()
b.face([(x,d,6.66) for x,d in bastei+[(4.5,16.6),(1.,16.8)]],'Kies')
b.draw('Castle slopes and paving',0,0,0)


def kriegssteig(b):
    """260 steps in zigzags, cut into the cliff from Schlossbergplatz to the terrace."""
    turns = [(-.9,.9),(-3.6,1.9),(-.9,2.85),(-3.4,3.8),(-.9,4.75),(-2.8,5.65),(-.9,6.4)]
    n = 10
    for (x0,z0),(x1,z1) in zip(turns,turns[1:]):
        run = []
        for i in range(n+1):
            x, z = x0+(x1-x0)*i/n, z0+(z1-z0)*i/n
            d = hang(x,z)
            run.append([(x,d-.52,z-.6),(x,d-.52,z-.16),(x,d-.52,z+.18),(x,d-.44,z+.18),(x,d-.44,z),(x,d+.08,z),(x,d+.2,z+.3)])
        if x1 < x0:
            run.reverse()
        for r,s in zip(run,run[1:]):
            for k,m in enumerate(('Dolomit','Stiege','Stiege','Stiege','Tritt','Dolomit')):
                b.face([r[k],s[k],s[k+1],r[k+1]],m)


surface('Stiege','ded2ba',.88,texture=('bdae94',(2.,2.,2.),.012))
surface('Tritt','a99c87',.9)
b = city_parts()
kriegssteig(b)
b.draw('Kriegssteig',0,0,0)

surface('Liftglas','a4bec6',.12,.25)
# The lift leaves the rock below the terrace and ends in a glass head.
b = city_parts()
x, d = .75, 11.
for u in (-.24,.24):
    for v in (-.24,.24):
        b.block(x+u,d+v,5.,.05,.05,5.4,'zinc')
b.block(x,d,4.9,.44,.44,5.,'Liftglas')
for z in (3.1,4.,4.9,5.8,6.7,7.5):
    b.block(x,d,z,.54,.54,.05,'zinc')
b.block(x,d,7.68,.66,.66,.07,'joinery')
b.block(x,d,7.15,.46,.46,.5,'curtain')
b.draw('Schlossberglift',0,0,0)

# Terraced gardens of Count Herberstein, on the sunny side below the tower.
b, rosen = city_parts(), city_parts()
beet = Random(8)
for k,(x0,x1,z) in enumerate(((4.2,10.4,2.2),(3.8,9.6,3.1),(3.5,8.8,4.),(3.3,7.6,4.8))):
    n = round((x1-x0)/.5)
    way = [(x0+(x1-x0)*i/n,hang(x0+(x1-x0)*i/n,z)-.3) for i in range(n+1)]
    mauer(b,way,z+.32,'Stiege',.12,.2,.03)
    for (x,d),(u,v) in zip(way,way[1:]):
        b.face([(x,d+.1,z+.2),(u,v+.1,z+.2),(u,v+.95,z+.34),(x,d+.95,z+.34)],'Uferwiese')
        for _ in range(30):
            a, e = beet.uniform(x,u), d+beet.uniform(.18,.62)+(v-d)*.5
            h, w = beet.uniform(.12,.27), beet.uniform(.06,.11)
            tone = beet.choice(('d8375a','e8587a','f4c9cf','e23c34','4f7a35','6c9445'))
            for g in (0.,1.6):
                rosen.face([(a-w*cos(g),e-w*sin(g),z+.18),(a+w*cos(g),e+w*sin(g),z+.18),
                            (a+w*cos(g),e+w*sin(g),z+.2+h),(a-w*cos(g),e-w*sin(g),z+.2+h)],tone)
b.draw('Herbersteingarten',0,0,0)
for (x,d),(u,v) in zip(bastei[1:],bastei[2:]):
    for _ in range(60):
        t = beet.random()
        a, e = x+(u-x)*t, d+(v-d)*t+beet.uniform(.33,.75)
        h, w = beet.uniform(.12,.26), beet.uniform(.06,.1)
        tone = beet.choice(('d8375a','e8587a','f6e3dc','e23c34','f0a13a','6c9445'))
        for g in (0.,1.6):
            rosen.face([(a-w*cos(g),e-w*sin(g),6.64),(a+w*cos(g),e+w*sin(g),6.64),
                        (a+w*cos(g),e+w*sin(g),6.7+h),(a-w*cos(g),e-w*sin(g),6.7+h)],tone)
rosen.draw('Terrace flowers',0,0,0)

group('13  •  Uhrturm')
surface('Kalkputz','f6efe2',.84,texture=('e0d5c5',(1.3,1.3,2.4),.008))
city_bond(surface('Schindel','8d4a35',.86,texture=('5f3228',(2.4,2.4,3.4),.03)),course=.12)
surface('Eichenholz','6e472f',.82,texture=('452b1e',(6.,6.,1.1),.015))
surface('Gold','f4b52e',.3,.7)
surface('Ziffernring','20242c',.55)
surface('Zifferblatt','efe7d6',.7,glow=.12)


def uhrturm(x, d, z, turn, k):
    b = city_parts()
    frieze(b,0,0,[(-1.3,2.3,2.3),(.1,2.14,2.14),(.26,2.02,2.02)],'Bruchstein')
    frieze(b,0,0,[(.26,1.94,1.94),(3.3,1.76,1.76)],'Kalkputz')
    wand = lambda h: .97-.09*(h-.26)/3.04
    frieze(b,0,0,[(3.26,2.36,2.36),(3.36,2.46,2.46)],'Eichenholz')
    frieze(b,0,0,[(3.36,2.36,2.36),(3.72,2.36,2.36)],'Eichenholz')
    frieze(b,0,0,[(3.71,2.46,2.46),(3.77,2.46,2.46)],'Eichenholz')
    frieze(b,0,0,[(3.77,2.,2.),(3.98,2.,2.)],'reveal')
    frieze(b,0,0,[(3.96,2.44,2.44),(4.02,2.44,2.44)],'Eichenholz')
    frieze(b,0,0,[(4.0,2.74,2.74),(4.05,2.74,2.74),(4.22,2.3,2.3),(5.32,.6,.6)],'Schindel')
    for f in range(4):
        a = f*pi/2
        c, s = cos(a), sin(a)
        def at(u, h, o=0., r=None):
            r = (wand(h) if r is None else r)+o
            return u*c+r*s, u*s-r*c, h
        def stab(u, h, r, w, t, high, finish):
            b.block(*at(u,h,0.,r),*((w,t) if f%2 == 0 else (t,w)),high,finish)
        def fenster(u, h, w, high, finish='reveal', o=.02):
            b.face([at(u-w/2,h,o),at(u+w/2,h,o),at(u+w/2,h+high,o),at(u-w/2,h+high,o)],finish)
        # The dial. Gold rim, a dark ring with gold numerals, a pale centre and the long hour hand.
        H = 2.42
        def ring(r0, r1, o, finish, n=36):
            turnus = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
            for (p,q),(u,v) in zip(turnus,turnus[1:]+turnus[:1]):
                b.face([at(r0*p,H+r0*q,o),at(r1*p,H+r1*q,o),at(r1*u,H+r1*v,o),at(r0*u,H+r0*v,o)],finish)
        ring(.655,.71,.03,'Gold')
        ring(.43,.655,.03,'Ziffernring')
        ring(.395,.43,.03,'Gold')
        ring(.0,.395,.03,'Zifferblatt')
        def zeiger(angle, length, w, o):
            e, p = (sin(angle),cos(angle)), (cos(angle),-sin(angle))
            b.face([at(u*p[0]+v*e[0],H+u*p[1]+v*e[1],o) for u,v in
                    ((-w,-.16),(w,-.16),(.6*w,.62*length),(1.7*w,.74*length),(0,length),(-1.7*w,.74*length),(-.6*w,.62*length))],'Gold')
        for i in range(12):
            e = sin(i*tau/12),cos(i*tau/12)
            w = .034 if i%3 else .05
            b.face([at(u*e[1]+v*e[0],H-u*e[0]+v*e[1],.055) for u,v in ((-w,.47),(w,.47),(w,.62),(-w,.62))],'Gold')
        zeiger(radians(305),.62,.045,.085)
        zeiger(radians(62),.42,.035,.075)
        for u,h in ((-.45,.95),(.42,1.2)):
            fenster(u,h,.2,.3,'joinery',.012)
            fenster(u,h+.03,.14,.24,'curtain')
        for u,m,n in ((-.13,'2f7a45','f2ede2'),(.13,'f2ede2','c23b30')):
            fenster(u,1.38,.19,.13,m)
            b.face([at(u-.095,1.38,.02),at(u,1.24,.02),at(u+.095,1.38,.02)],n)
        for u in (-.78,-.39,0.,.39,.78):
            b.tube(at(u,2.98 if abs(u)>.5 else 3.16,.0),at(u,3.29,.27),.036,'Eichenholz',n=4)
        for i in range(14):
            stab(-1.14+.1754*i,3.54,1.19,.04,.03,.36,'timber')
        for u in (-1.16,-.77,-.385,0.,.385,.77,1.16):
            stab(u,3.87,1.17,.08,.08,.22,'Eichenholz')
        for u in (-.58,.58):
            fenster(u,3.79,.26,.16,'amber',1.04-wand(3.8)) if f < 2 else None
        # A dormer on every slope of the roof.
        r = 1.05
        stab(0,4.5,.88,.34,.34,.32,'Eichenholz')
        b.face([at(-.1,4.42,0,r+.015),at(.1,4.42,0,r+.015),at(.1,4.62,0,r+.015),at(-.1,4.62,0,r+.015)],'reveal')
        for v in (-1,1):
            q = [at(v*.25,4.62,0,r+.06),at(0,4.9,0,r+.06),at(0,4.9,0,.42),at(v*.25,4.62,0,.62)]
            b.face(q if v < 0 else q[::-1],'Schindel')
        b.face([at(-.2,4.64,0,r+.02),at(.2,4.64,0,r+.02),at(0,4.87,0,r+.02)],'Eichenholz')
    for i in (-1,1):
        for j in (-1,1):
            u, v = 1.13*i,1.13*j
            frieze(b,u,v,[(3.12,.1,.1),(3.36,.42,.42),(4.14,.42,.42)],'Eichenholz')
            for w,t,o,p in ((.18,.02,0,.215*j),(.02,.18,.215*i,0)):
                b.block(u+o,v+p,3.86,w,t,.24,'reveal')
            frieze(b,u,v,[(4.12,.58,.58),(4.2,.44,.44),(4.92,.03,.03)],'Schindel')
            lathe(b,u,v,[(4.88,.02),(4.95,.05),(5.02,.01)],'Gold',6)
            b.block(.21*i,.21*j,5.52,.06,.06,.44,'Eichenholz')
    frieze(b,0,0,[(5.28,.7,.7),(5.36,.62,.62)],'Eichenholz')
    lathe(b,0,0,[(5.42,.15),(5.5,.12),(5.6,.08),(5.68,.03)],'bronze',10)
    frieze(b,0,0,[(5.7,.78,.78),(5.76,.68,.68),(6.16,.05,.05)],'Schindel')
    b.tube((0,0,6.1),(0,0,6.5),.016,'Gold',n=5)
    lathe(b,0,0,[(6.15,.02),(6.22,.075),(6.29,.02)],'Gold',8)
    b.vs = [(k*u,k*v,k*w) for u,v,w in b.vs]
    b.draw('Uhrturm',x,d,z,turn)


uhrturm(2.5,13.9,6.64,-.49,.9)


def glockenturm(x, d, z, k):
    b = city_parts()
    lathe(b,0,0,[(-.8,.66),(.1,.64),(.14,.57),(1.75,.53),(1.76,.62),(1.86,.62)],'Kalkputz',8,pi/8)
    lathe(b,0,0,[(1.86,.52),(2.6,.5),(2.61,.6),(2.7,.6)],'Kalkputz',8,pi/8)
    lathe(b,0,0,[(2.68,.72),(2.74,.7),(3.2,.24)],'Schindel',8,pi/8)
    lathe(b,0,0,[(3.2,.17),(3.42,.17)],'Eichenholz',8,pi/8)
    lathe(b,0,0,[(3.4,.28),(3.5,.2),(3.82,.02)],'Schindel',8,pi/8)
    for f in range(8):
        a = f*pi/4
        for h,w,high,finish in ((2.,.2,.44,'amber' if f%3 else 'reveal'),(.85,.1,.24,'reveal')):
            r = .495 if h > 1.9 else .52
            q = [(-w/2,h),(w/2,h),(w/2,h+.75*high),(.3*w,h+.93*high),(0,h+high),(-.3*w,h+.93*high),(-w/2,h+.75*high)]
            b.face([(u*cos(a)+r*sin(a),u*sin(a)-r*cos(a),v) for u,v in q],finish)
    b.vs = [(k*u,k*v,k*w) for u,v,w in b.vs]
    b.draw('Glockenturm',x,d,z,.2)


glockenturm(-.4,25.5,7.05,.78)

group('14  •  Kunsthaus')
KH = -2.7,-12.1,2.38
A, B = 5.9,3.05
SCHALE = [(.84,.60),(.86,.76),(.97,.89),(1.2,.965),(1.55,1.),(1.95,.995),(2.35,.95),(2.72,.87),(3.04,.75),
          (3.3,.6),(3.48,.42),(3.58,.22),(3.61,.02)]


def umriss(a, q=1.):
    """Plan of the skin, a blunt bean."""
    r = q*(1+.045*cos(2*a+.5)+.04*cos(3*a-.6))
    return A*r*copysign(abs(cos(a))**.86,cos(a)), B*r*copysign(abs(sin(a))**.86,sin(a))


def kuppe(u, v):
    """Height of the skin above a point of the plan."""
    q = hypot(u,v)/hypot(*umriss(atan2(v/B,u/A)))
    top = [(s,z) for z,s in SCHALE[4:]]
    for (s,z),(r,y) in zip(top,top[1:]):
        if q >= r:
            return z+(y-z)*(s-q)/(s-r)
    return SCHALE[-1][0]


def acryl():
    """Glossy panels of blue acrylic. The joints follow the skin around the long axis."""
    mat = surface('Acryl','17409a',.2)
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Coat Weight'].default_value = 1.
    bs.inputs['Coat Roughness'].default_value = .05
    def node(kind, *values, **options):
        n = nt.nodes.new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for s,v in zip(n.inputs,values):
            if hasattr(v,'links'):
                nt.links.new(v,s)
            else:
                s.default_value = v
        return n
    c, s = cos(KH[2]), sin(KH[2])
    here = node('VectorMath',node('NewGeometry').outputs['Position'],xyz(KH[0],KH[1],0),operation='SUBTRACT').outputs[0]
    u, v = (node('VectorMath',here,xyz(*e,0)/r,operation='DOT_PRODUCT').outputs['Value']
            for e,r in (((c,s),A),((-s,c),B)))
    turn = node('Math',node('Math',v,u,operation='ARCTAN2').outputs[0],4.4,operation='MULTIPLY').outputs[0]
    z = node('SeparateXYZ',here).outputs[2]
    brick = node('TexBrick',node('CombineXYZ',turn,z,0.).outputs[0],color('17409a'),color('1d4ca8'),color('0b1f55'),1.,
                 .014,.3,0.,.46,.34,offset=0.)
    nt.links.new(brick.outputs[0],bs.inputs['Base Color'])


acryl()
surface('Düse','e4ebf2',.35,glow=1.9)
surface('Foyer','e9d8b4',.3,glow=1.5)
bix = surface('Bix','1d4ca8',.3,glow=1.7)
bix.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('dce8ff')

b = city_parts()
runde = [i*tau/72 for i in range(72)]
rings(b,[[(*umriss(a,q),z) for a in runde] for z,q in SCHALE],'Acryl')


def duese(x, y, z, lean, k):
    """One of the curled skylights, a snout that bends over and looks out sideways."""
    way = [(-.03,-.5),(-.01,-.06),(0,.26),(.07,.54),(.22,.78),(.42,.96)]
    size = [.9,.66,.54,.49,.46,.44]
    u, v = cos(lean), sin(lean)
    def ring(p, t, r, n=16):
        return [(x+k*(p[0]*u+r*(-cos(a)*v-sin(a)*t[1]*u)),y+k*(p[0]*v+r*(cos(a)*u-sin(a)*t[1]*v)),
                 z+k*(p[1]+r*sin(a)*t[0])) for a in (i*tau/n for i in range(n))]
    rows = []
    for i,r in enumerate(size):
        (a,c),(e,f) = way[max(0,i-1)],way[min(5,i+1)]
        n = hypot(e-a,f-c)
        t = (e-a)/n,(f-c)/n
        rows.append(ring(way[i],t,r))
    rows += [ring(way[-1],t,.35),ring((way[-1][0]-.1*t[0],way[-1][1]-.1*t[1]),t,.33)]
    rings(b,rows,'Acryl',caps=False)
    b.face(rows[-1],'Düse')


blick = atan2(-.62,-.78)-KH[2]          # the snouts look up the river, a little towards the viewer
for i in range(5):
    for k in range(3):
        u, v = -3.75+1.72*i+.3*(k%2),(k-1)*1.32+.1
        duese(u,v,kuppe(u,v),blick+.12*sin(3*i+k),.8+.1*((i+k)%2))
duese(-4.6,-1.1,kuppe(-4.6,-1.1)-.1,atan2(.9,.42)-KH[2],.62)       # the one that looks at the Uhrturm
haut = b.draw('Kunsthaus',KH[0],KH[1],0.,KH[2])
haut.data.polygons.foreach_set('use_smooth',[True]*len(haut.data.polygons))

b = city_parts()
rows = [[(*umriss(a,.72),z) for a in runde[::2]] for z in (.4,.88)]
rings(b,rows,'Foyer',caps=False)
for a in runde[::4]:
    b.vertical(*umriss(a,.735),.4,.9,.025,'zinc',n=4)
# The pictures of the media facade, on the flank towards the bridge.
for j in range(10):
    z = 1.12+.17*j
    q = next(s+(r-s)*(z-y)/(w-y) for (y,s),(w,r) in zip(SCHALE,SCHALE[1:]) if z <= w)+.004
    for i in range(46):
        a = 1.55+i*.052
        if sin(.34*i+.9*sin(.55*j))+.5*sin(.9*j-.21*i) < .1:
            continue
        (u,v), (p,r) = umriss(a,q),umriss(a+.02,q)
        n = hypot(p-u,r-v)/.052
        b.face([(u+(p-u)/n*cos(w),v+(r-v)/n*cos(w),z+.052*sin(w)) for w in (k*tau/8 for k in range(8))],'Bix')
# The glass gallery called the Needle hangs over the river side.
b.block(-2.3,-1.75,3.3,5.8,.5,.42,'cool')
b.block(-2.3,-1.75,3.12,5.9,.6,.05,'zinc')
b.block(-2.3,-1.75,3.53,5.9,.6,.05,'zinc')
b.block(-2.3,-1.75,3.2,5.6,.52,.06,'honey')
b.draw('Kunsthaus • Foyer und Nadel',KH[0],KH[1],0.,KH[2])
plots.reserve(KH[0],KH[1],12.6,6.8,KH[2],fixed=True)

# The cast-iron house of 1847 at the corner of the square.
x, d, h = GASSE.at(GASSE.station(-20.9),-3.75)
b = city_parts()
b.block(0,0,.52,3.5,1.9,1.05,'smoke')
b.block(0,0,1.75,3.5,1.9,1.4,'dcd9c8')
b.block(0,0,2.5,3.66,2.06,.1,'joinery')
b.block(0,0,2.62,3.3,1.7,.16,'zinc')
for u in [-1.7+.34*i for i in range(11)]:
    b.vertical(u,-.98,0,1.05,.035,'joinery',n=6)
    b.vertical(u,-.98,1.12,2.44,.03,'joinery',n=6)
for j in range(2):
    for i in range(10):
        b.block(-1.53+.34*i,-.955,1.43+.62*j,.22,.02,.46,('cool','curtain','cool','honey')[(i*3+j)%4])
    for i in range(5):
        b.block(1.755,-.76+.38*i,1.43+.62*j,.02,.24,.46,('cool','smoke','amber')[(i+j)%3])
for z in (1.09,1.72):
    b.block(0,0,z,3.6,2.,.07,'joinery')
b.draw('Eisernes Haus',x,d,stadt(x,d),h)
plots.reserve(x,d,3.8,2.3,h,fixed=True)

group('15  •  Brücke, Bim und Murinsel')
surface('Bimgrün','3f9a3c',.35)
nass = [s for s in steps(0.,GASSE.length,.2) if abs(MUR.near(*GASSE.at(s)[:2])[0]) < breite(GASSE.at(s)[1])]
west, ost = nass[0]-.35,nass[-1]+.35
WEST, OST = (stadt(*GASSE.at(s)[:2]) for s in (west,ost))


def fahrbahn(s):
    """Level of the street, with the gentle camber of the bridge."""
    if west < s < ost:
        t = (s-west)/(ost-west)
        return WEST+(OST-WEST)*t+.3*4*t*(1-t)
    return stadt(*GASSE.at(s)[:2])


hoch = lambda h: lambda x,d,s: fahrbahn(s)+h
b = city_parts()
for s0,s1,rand in ((0.,west,3.),(west,ost,2.1),(ost,GASSE.length-1.,3.)):
    halt = steps(s0,s1,1.)
    for u0,u1,belag in ((-1.5,-.95,'Asphalt'),(-.95,.95,'Gleispflaster'),(.95,1.5,'Asphalt')):
        band(b,GASSE,halt,[(u0,hoch(.09)),(u1,hoch(.09))],belag)
    band(b,GASSE,halt,[(-rand,hoch(.0)),(-rand,hoch(.14)),(-1.5,hoch(.14)),(-1.5,hoch(.09))],'Gehsteig')
    band(b,GASSE,halt,[(1.5,hoch(.09)),(1.5,hoch(.14)),(rand,hoch(.14)),(rand,hoch(.0))],'Gehsteig')
    for u in (-.75,-.45,.45,.75):
        band(b,GASSE,halt,[(u-.022,hoch(.105)),(u+.022,hoch(.105))],'4b4646')
for s in (GASSE.station(-29.5),GASSE.station(-52.),ost+1.4):
    for i in range(8):
        u = -1.3+i*2.6/7
        band(b,GASSE,[s,s+.8],[(u-.1,hoch(.098)),(u+.1,hoch(.098))],'e9e4d8')
b.draw('Annenstraße',0,0,0)
b = city_parts()
for s,k in ((GASSE.station(-34.),-1),(GASSE.station(-27.),1)):
    x, d, h = GASSE.at(s,1.85*k)
    z, c, e = fahrbahn(s)+.14, cos(h), sin(h)
    at = lambda u,v,y: (x+u*c-v*k*e,d+u*e+v*k*c,z+y)
    for u in (-.8,0.,.8):
        b.tube(at(u,-.22,0),at(u,-.22,.62),.02,'zinc',n=4)
    b.face([at(-.8,-.22,.1),at(.8,-.22,.1),at(.8,-.22,.56),at(-.8,-.22,.56)],'Liftglas')
    b.face([at(-.8,-.215,.1),at(.8,-.215,.1),at(.8,-.215,.56),at(-.8,-.215,.56)][::-1],'Liftglas')
    q = [(-.9,-.3),(.9,-.3),(.9,.22),(-.9,.22)]
    b.face([at(u,v,.68) for u,v in q][::k],'f3f1ea')
    b.face([at(u,v,.62) for u,v in q][::-k],'honey')
    for (u,v),(f,g) in zip(q,q[1:]+q[:1]):
        b.face([at(u,v,.62),at(f,g,.62),at(f,g,.68),at(u,v,.68)],'Bimgrün')
    b.face([at(-.6,-.1,.2),at(.6,-.1,.2),at(.6,.06,.2),at(-.6,.06,.2)],'timber')
b.draw('Haltestelle',0,0,0)
b = city_parts()
halt = steps(west,ost,.8)
band(b,GASSE,halt,[(-1.3,hoch(-.34)),(-2.1,hoch(-.12)),(-2.16,hoch(.15))],'zinc')
band(b,GASSE,halt,[(2.16,hoch(.15)),(2.1,hoch(-.12)),(1.3,hoch(-.34)),(-1.3,hoch(-.34))],'zinc')
for s in steps(west,ost,.55):
    for u in (-2.06,2.06):
        x, d, _ = GASSE.at(s,u)
        b.vertical(x,d,fahrbahn(s)+.13,fahrbahn(s)+.47,.018,'bottle',n=4)
for u in (-2.06,2.06):
    for h in (.25,.36,.47):
        for s,q in zip(halt,halt[1:]):
            b.tube((*GASSE.at(s,u)[:2],fahrbahn(s)+h),(*GASSE.at(q,u)[:2],fahrbahn(q)+h),.02 if h > .4 else .01,'bottle',n=4)
b.draw('Erzherzog-Johann-Brücke',0,0,0)
for t in (.3,.7):
    s = west+(ost-west)*t
    x, d, h = GASSE.at(s)
    b = city_parts()
    lathe(b,0,0,[(-.9,.5),(fahrbahn(s)-.36,.42),(fahrbahn(s)-.3,.5)],'stone',12,stretch=3.4)
    b.draw('Brückenpfeiler',x,d,0,h)


# The white water below the bridge, where the kayaks play.
surface('Gischt','bcd9cd',.6)
b, schaum = city_parts(), Random(4)
for k in range(5):
    s0, laut = MUR.station(-23.)-.62*k, schaum.uniform(0,9)
    rand = []
    for i in range(85):
        u = -3.4+6.8*i/84
        stark = sin(2.3*u+laut)+.8*sin(5.1*u+2*laut)+.5*sin(11.*u+laut)-.25-.1*k
        s = s0-.07*u*u+.13*sin(1.7*u+laut)
        rand.append((s,u,.045*max(0.,stark)**.7*smooth((3.4-abs(u))/.5)))
    for (s,u,w),(q,v,y) in zip(rand,rand[1:]):
        if w+y:
            b.face([(*MUR.at(s-w,u)[:2],.03),(*MUR.at(q-y,v)[:2],.03),(*MUR.at(q+y,v)[:2],.03),(*MUR.at(s+w,u)[:2],.03)],'Gischt')
b.draw('Murwelle',0,0,0)


def bim(name, s, u, module=(1.02,.86,1.2,.86,1.02)):
    """A low-floor tram in the green and white of Graz, bent along the rails."""
    b = city_parts()
    def schnitt(s, w, low, high):
        z = fahrbahn(s)+.05
        (a,c,_),(e,f,_) = GASSE.at(s,u-w),GASSE.at(s,u+w)
        return (a,c,z+low),(e,f,z+low),(e,f,z+high),(a,c,z+high)
    for i,length in enumerate(module):
        halt = [(s,.2 if i == 0 else .245,.1 if i == 0 else 0.),(s+.12,.245,.02 if i == 0 else 0.)]
        halt += [(s+length-.12,.245,.02 if i == len(module)-1 else 0.),(s+length,.2 if i == len(module)-1 else .245,.1 if i == len(module)-1 else 0.)]
        for low,high,finish,wide in ((.1,.27,'Bimgrün',0.),(.27,.5,'cool',-.004),(.5,.6,'Bimgrün',0.),(.6,.65,'f3f1ea',-.03)):
            rows = [schnitt(q,w+wide,low,high-drop*(finish != 'Bimgrün')) for q,w,drop in halt]
            for r,q in zip(rows,rows[1:]):
                for k in range(4):
                    b.face([r[k],r[(k+1)%4],q[(k+1)%4],q[k]][::-1],finish)
            b.face(rows[0],finish)
            b.face(rows[-1][::-1],finish)
        for q in steps(s+.2,s+length-.2,.3):
            for w in (-.25,.25):
                x, d, h = GASSE.at(q,u+w)
                b.vertical(x,d,fahrbahn(q)+.31,fahrbahn(q)+.56,.018,'f3f1ea',n=4)
        if i%2 == 0:
            x, d, h = GASSE.at(s+length/2,u)
            b.vertical(x,d,fahrbahn(s)+.69,fahrbahn(s)+.77,.17,'zinc',.13,n=6)
        s += length+.05
    b.draw(name,0,0,0)


bim('Bim 1',west+1.1,-.6)
bim('Bim 6',GASSE.station(-46),.6)


def murinsel(s):
    """The steel mussel of 2003: an open bowl and a glass dome, moored by two footbridges."""
    x, d, h = MUR.at(s)
    b = city_parts()
    n = 28
    kreis = [i*tau/n for i in range(n)]
    oval = lambda q,z,a=2.9,c=1.15: [(a*q*cos(t),c*q*sin(t),z) for t in kreis]
    rings(b,[oval(.8,.02),oval(.98,.2),oval(1.,.32),oval(.94,.36)],'Inselstahl')
    # The bowl steps down to its stage, the dome curls over the other end.
    stufen = [(1.,.3),(1.,.64),(.95,.66),(.93,.58),(.79,.58),(.78,.5),(.64,.5),(.63,.42),(.49,.42),(.48,.35),(.02,.35)]
    for k,(p,q) in enumerate(zip(stufen,stufen[1:])):
        rings(b,[[(-1.35+1.35*r*cos(t),.95*r*sin(t),z) for t in kreis] for r,z in (p,q)],
              'Inselstahl' if k in (0,1) or k%2 else 'joinery',caps=False)
    def kuppel(t, f):
        return 1.3+1.4*cos(t)*cos(f),1.02*sin(t)*cos(f),.34+.98*sin(f)
    for f0,f1 in ((0,.4),(.4,.8),(.8,1.2),(1.2,1.56)):
        for t,u in zip(kreis,kreis[1:]+kreis[:1]):
            b.face([kuppel(t,f0),kuppel(u,f0),kuppel(u,f1),kuppel(t,f1)],'Inselglas')
    for t in kreis[::2]:
        for f0,f1 in ((0,.4),(.4,.8),(.8,1.2),(1.2,1.56)):
            b.tube(kuppel(t,f0),kuppel(t+.25,f1),.022,'joinery',n=4)
            b.tube(kuppel(t,f0),kuppel(t-.25,f1),.022,'joinery',n=4)
    for f in (.4,.8,1.2):
        for t,u in zip(kreis,kreis[1:]+kreis[:1]):
            b.tube(kuppel(t,f),kuppel(u,f),.016,'joinery',n=4)
    b.draw('Murinsel',x,d,0,h)
    b = city_parts()
    for side,u in ((-1,-1.9),(1,1.7)):
        a, c, _ = MUR.at(s+u,.85*side)
        e, f, _ = MUR.at(s+u*1.9,side*(breite(d)+.5))
        z0, z1 = .42,stadt(e,f)+.1
        m = ((a+e)/2,(c+f)/2,(z0+z1)/2+.16)
        way = [(a,c,z0),m,(e,f,z1)]
        for p,q in zip(way,way[1:]):
            g = hypot(q[0]-p[0],q[1]-p[1])
            u0, v0 = -(q[1]-p[1])/g*.22,(q[0]-p[0])/g*.22
            b.face([(p[0]-u0,p[1]-v0,p[2]),(q[0]-u0,q[1]-v0,q[2]),(q[0]+u0,q[1]+v0,q[2]),(p[0]+u0,p[1]+v0,p[2])],'joinery')
            b.face([(p[0]+u0,p[1]+v0,p[2]-.07),(q[0]+u0,q[1]+v0,q[2]-.07),(q[0]-u0,q[1]-v0,q[2]-.07),(p[0]-u0,p[1]-v0,p[2]-.07)],'zinc')
            for w in (-1,1):
                for h in (-.03,.24):
                    b.tube((p[0]+w*u0,p[1]+w*v0,p[2]+h),(q[0]+w*u0,q[1]+w*v0,q[2]+h),.024 if h > 0 else .05,'zinc',n=4)
    b.draw('Murinsel • Stege',0,0,0)


surface('Inselstahl','b9c4cb',.35,.5)
glas = surface('Inselglas','9fc4d4',.15,.1,glow=1.2)
glas.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('8fd0ff')
murinsel(MUR.station(4.3))
plots.reserve(-13.,-7.5,8.5,11.,0.,fixed=True)
plots.reserve(-3.6,-23.,9.,7.6,.35,fixed=True)

group('16  •  Kirchen und Rathaus')
surface('Patina','5fae9c',.5,.25,texture=('428a7c',(1.6,1.6,1.1),.006))
surface('Patina dunkel','4d7d70',.55,.25,texture=('365c55',(1.6,1.6,1.1),.006))


def oeffnung(b, x, y, a, out, u, z, w, h, finish='reveal'):
    """An arched opening on a wall that stands `out` from the axis (x, y), in direction a."""
    r = w/2
    q = [(-r,0),(r,0),(r,h-r),(.7*r,h-.3*r),(0,h),(-.7*r,h-.3*r),(-r,h-r)]
    b.face([(x+(u+p)*cos(a)+out*sin(a),y+(u+p)*sin(a)-out*cos(a),z+v) for p,v in q],finish)


def schiff(b, x, y, w, l, eave, first, wall, roof, bays=5, chor=True):
    """Nave with buttresses and tall windows, running back along +y."""
    b.block(x,y+l/2,eave/2-.3,w,l,eave+.6,wall)
    b.add([(x+s*(w/2+.08),y+v,eave) for v in (-.05,l+.05) for s in (-1,1)]+[(x,y-.05,first),(x,y+l+.05,first)],
          [(0,4,5,2),(4,1,3,5)],roof)
    b.face([(x-w/2,y,eave),(x+w/2,y,eave),(x,y,first-.03)],wall)
    b.face([(x+w/2,y+l,eave),(x-w/2,y+l,eave),(x,y+l,first-.03)],wall)
    for s,a in ((1,pi/2),(-1,-pi/2)):
        for i in range(bays):
            v = y+l*(i+.5)/bays
            oeffnung(b,x,v,a,w/2+.012,0,.28*eave,.36*l/bays,.62*eave,'smoke')
            b.block(x+s*(w/2+.06),y+l*(i+1)/bays-.04,.42*eave,.16,.12,.84*eave,wall)
    if chor:
        lathe(b,x,y+l,[(-.3,.42*w),(.9*eave,.42*w)],wall,10)
        lathe(b,x,y+l,[(.9*eave,.47*w),(.92*first,.03)],roof,10)


# The Franciscans' tower was built as part of the city wall: five square storeys, two eight-sided.
x, d, h = MUR.at(MUR.station(-7.),7.5)
b = city_parts()
frieze(b,0,0,[(-.6,1.16,1.16),(3.3,1.08,1.08)],'Kalkputz')
for z in (.68,1.34,2.,2.66,3.3):
    b.block(0,0,z,1.2,1.2,.07,'stone')
for f in range(4):
    a = f*pi/2
    for z in (.85,1.5,2.16):
        oeffnung(b,0,0,a,.565,0,z,.17,.34)
    oeffnung(b,0,0,a,.56,0,2.78,.3,.44)
    b.face([(.23*cos(i*pi/8)*cos(a)+.6*sin(a),.23*cos(i*pi/8)*sin(a)-.6*cos(a),2.36+.23*sin(i*pi/8)) for i in range(16)],'Zifferblatt')
lathe(b,0,0,[(3.3,.53),(4.42,.51),(4.44,.6),(4.52,.6)],'Kalkputz',8,pi/8)
for f in range(8):
    oeffnung(b,0,0,f*pi/4,.482,0,3.62,.17,.56)
lathe(b,0,0,[(4.5,.62),(4.6,.6),(4.72,.44),(4.86,.5),(5.06,.56),(5.26,.5),(5.42,.32),(5.54,.18),(5.7,.13),(5.74,.2),
             (5.86,.2),(5.98,.08),(6.4,.015)],'Patina dunkel',12)
lathe(b,0,0,[(6.36,.02),(6.42,.06),(6.48,.02)],'Gold',6)
schiff(b,.25,.5,2.3,5.4,1.75,3.1,'Kalkputz',ZIEGEL[1])
lathe(b,.25,4.6,[(2.9,.14),(3.55,.14)],'Kalkputz',8)
lathe(b,.25,4.6,[(3.55,.2),(3.68,.21),(3.8,.12),(3.86,.07),(4.3,.01)],'Patina dunkel',8)
b.draw('Franziskanerkirche',x,d,stadt(x,d),h-pi+.1)
plots.reserve(*MUR.at(MUR.station(-7.),10.2)[:2],3.,8.4,h-pi+.1,fixed=True)

# Cathedral and the mausoleum of Ferdinand II with its turquoise domes.
x, d = 9.7,5.4
b = city_parts()
b.block(0,1.2,.6,1.7,3.,1.9,'cream')
b.block(0,1.2,1.56,1.84,3.14,.1,'stone')
polygon(b,[(-.92,1.6),(.92,1.6),(.55,2.),(0,2.3),(-.55,2.)],-.36,.2,'cream')
for u in (-.6,-.2,.2,.6):
    b.block(u,-.36,.8,.09,.1,1.5,'stone')
oeffnung(b,0,0,0,.33,0,.0,.36,.8,'timber')
frieze(b,0,1.2,[(1.58,1.84,3.1),(1.9,.5,1.6)],'Patina')
def kuppel(x, y, z, r, stretch=1.):
    """A copper dome on its drum, with a lantern."""
    lathe(b,x,y,[(z-.4,r),(z,r),(z,1.1*r),(z+.07,1.1*r)],'cream',16,stretch=stretch)
    for f in range(8):
        oeffnung(b,x,y,f*pi/4,r*1.01*(stretch if f%4 == 0 else (1+stretch)/2 if f%2 else 1),0,z-.34,.26*r,.3)
    lathe(b,x,y,[(z+.06,1.06*r)]+[(z+.06+1.05*r*sin(a),1.04*r*cos(a)) for a in (.3,.6,.9,1.2,1.38)],'Patina',16,stretch=stretch)
    lathe(b,x,y,[(z+1.02*r,.19*r),(z+1.45*r,.19*r)],'cream',8)
    lathe(b,x,y,[(z+1.45*r,.28*r),(z+1.62*r,.2*r),(z+2.15*r,.02*r)],'Patina',8)
    lathe(b,x,y,[(z+2.1*r,.02*r),(z+2.2*r,.09*r),(z+2.3*r,.02*r)],'Gold',6)
kuppel(0,1.5,2.1,.66,1.3)
kuppel(1.15,1.9,1.95,.42)
lathe(b,-.6,2.9,[(-.5,.3),(2.5,.28),(2.52,.34),(2.6,.34)],'cream',12)
for f in range(6):
    oeffnung(b,-.6,2.9,f*pi/3,.285,0,1.95,.13,.4)
lathe(b,-.6,2.9,[(2.6,.34),(2.72,.35),(2.9,.26),(3.,.13),(3.3,.02)],'Patina',12)
b.draw('Mausoleum',x,d,stadt(x,d),-.3)
b = city_parts()
schiff(b,0,-2.6,2.5,5.2,2.1,3.7,'stone',ZIEGEL[3],6)
lathe(b,0,.9,[(3.5,.17),(4.15,.17)],'Kalkputz',8)
lathe(b,0,.9,[(4.15,.24),(4.3,.25),(4.44,.14),(4.52,.09),(5.05,.01)],'Patina',8)
b.draw('Dom',13.3,8.2,stadt(13.3,8.2),1.2)
plots.reserve(9.7,6.6,3.6,5.4,-.3,fixed=True)
plots.reserve(13.3,8.2,3.2,7.2,1.2,fixed=True)

# The town hall looks over the main square.
x, d, a = 17.6,1.,.42
b = city_parts()
b.block(0,0,1.2,5.6,2.4,3.,'e9dcc2')
for z in (.85,1.72,2.68):
    b.block(0,0,z,5.72,2.52,.08,'stone')
frieze(b,0,0,[(2.7,5.66,2.46),(3.4,4.9,1.3),(3.46,4.8,1.2)],'slate')
for u in (-2.3,0.,2.3):
    w = 1.5 if u == 0 else 1.04
    b.block(u,-1.2,1.35,w,.3,3.3,'f3ead6')
    frieze(b,u,-.75,[(3.,w+.1,1.2),(3.1,w+.1,1.2),(3.8 if u else 3.5,.4 if u else 1.2,.4 if u else 1.1)],'Patina dunkel')
for j,z in enumerate((.12,1.,1.85)):
    for i in range(15):
        u = -2.6+i*.371
        oeffnung(b,0,0,0,1.365 if min(abs(u-v)-(.75 if v == 0 else .5) for v in (-2.3,0.,2.3)) < 0 else 1.215,u,z,.2,.52,
                 ('cool','amber','cool','curtain','honey')[(i*2+j)%5])
lathe(b,0,-.6,[(3.4,.74),(3.9,.74),(3.92,.82),(4.,.82)],'f3ead6',8,pi/8)
lathe(b,0,-.6,[(4.,.8),(4.3,.77),(4.62,.6),(4.86,.34),(4.92,.2)],'Patina dunkel',16)
lathe(b,0,-.6,[(4.9,.17),(5.2,.17)],'f3ead6',8)
lathe(b,0,-.6,[(5.2,.24),(5.32,.16),(5.8,.01)],'Patina dunkel',8)
b.draw('Rathaus',x,d,stadt(x,d),a)
plots.reserve(x,d,6.4,3.4,a,fixed=True)
plots.reserve(x+1.6,d-4.,6.2,4.6,a,fixed=True)

for name,x,d,a,w,l,b in (
        ('Mariahilferkirche',-20.6,-3.4,.75,3.4,5.6,
         bd.church(5.6,2,wall='ecd49c',trim='joinery',roof=ZIEGEL[0],cap='copper',head='onion',nave=.8)),
        ('Barmherzigenkirche',-15.4,-37.5,.5,2.8,5.4,
         bd.church(6.4,1,wall='e2ad90',trim='joinery',roof=ZIEGEL[2],cap='copper',head='helm',nave=.72)),
        ('Stadtpfarrkirche',24.4,-6.,-.5,2.6,5.4,
         bd.church(7.2,1,wall='ecd9a6',trim='joinery',roof=ZIEGEL[1],cap='copper',head='helm',nave=.6)),
        ('Herz-Jesu-Kirche',28.,21.,-.4,3.,7.,
         bd.church(9.4,1,wall='brick',trim='stone',roof='slate',cap='slate',head='needle',nave=.62))):
    b.draw(name,x,d,stadt(x,d)-.1,a)
    plots.reserve(x,d,w,l,a,fixed=True)

def schlossbergbahn():
    """Glass-roofed cars pass one another above the brick viaduct."""
    angle = atan2(LAUF[1],LAUF[0])
    plots.reserve(TAL[0]+LAUF[0]*.5,TAL[1]+LAUF[1]*.5,STRECKE+1.07,1.68,angle,fixed=True)
    q = city_parts()
    red,steel = 'cc3f32','47515b'
    def grade(s):
        return GLEIS+STEIGUNG*s
    def spur(s):
        return .356*smooth((2.68-abs(s-STRECKE*.5))/1.63)
    def point(s,v,h=0.):
        return (s,v,grade(s)+h)
    for j in range(1,7):
        s = .667*j
        h = grade(s)-.2
        q.block(s,0.,h*.5,.206,.731,h,'Bruchstein')
        q.block(s,0.,h-.073,.353,.882,.149,'Stiege')
    sections = steps(0.,STRECKE,.256)
    def girder(s):
        w = spur(s)+.347
        return [point(s,v,z) for v,z in ((-w,-.251),(w,-.251),(w,-.081),(-w,-.081))]
    for a,b in zip(sections,sections[1:]):
        rings(q,[girder(a),girder(b)],'Bruchstein',False)
        for sign in (-1,1):
            def post(t,h):
                return point(t,sign*(spur(t)+.326),h)
            q.tube(post(a,.104),post(b,.104),.013,'Inselstahl',n=4)
            q.vertical(a,post(a,0.)[1],grade(a)-.107,grade(a)+.109,.011,steel,n=4)
        for k in (1,-1) if spur(a)+spur(b) else (1,):
            for side in (-.158,.158):
                q.tube(point(a,k*spur(a)+side,-.025),point(b,k*spur(b)+side,-.025),.032,'zinc',n=4)
    for i in range(3,len(sections)-3,4):
        u = sections[i]
        q.vertical(u,-spur(u)-.328,grade(u)+.08,grade(u)+.169,.029,'Foyer',n=6)
    # The glass canopy follows the incline. Its three passenger bays step
    # up the hill and the pale frames give away the slope from across the river.
    for sign in (-1,1):
        s = .5*STRECKE+.18*sign
        def car(u,v,h):
            return point(s+u,sign*.356+v,h)
        for j in range(3):
            u = (j-1)*.401
            q.block(*car(u,0.,.162),.392,.522,.284,red)
            q.block(*car(u,0.,.371),.385,.505,.233,'honey' if j==1 else 'cool')
            # Flush blue-grey roof panels between the pale cross-members.
            q.face([car(u+a,v,.57) for a,v in ((-.169,-.216),(.169,-.216),(.169,.216),(-.169,.216))],
                   'honey' if j==1 else 'cool')
        for h,w,m in ((.03,.544,steel),(.205,.55,red),(.56,.561,'Liftglas')):
            a,b = -.613,.613
            points = [car(u,v,t) for u in (a,b) for v,t in
                      ((-w/2,h-.049),(w/2,h-.049),(w/2,h),(-w/2,h))]
            rings(q,[points[:4],points[4:]],m)
        for side in (-1,1):
            q.tube(car(-.62,side*.268,.556),car(.62,side*.268,.556),.022,'joinery',n=5)
            q.tube(car(-.617,.161*side,.148),car(-.65,.161*side,.148),.041,'Foyer',n=5)
            q.block(*car(.621*side,0.,.317),.021,.456,.181,'curtain')
            q.block(*car(.637*side,0.,.317),.019,.021,.187,'joinery')
        for u in (-.603,-.202,.202,.603):
            q.tube(car(u,-.277,.556),car(u,.277,.556),.021,'joinery',n=5)
            for side in (-1,1):
                q.tube(car(u,side*.262,.161),car(u,side*.262,.543),.019,'joinery',n=4)
    for s in (0.,STRECKE):
        z = grade(s)
        q.block(s,0.,z-.329,1.041,1.22,.68,'Bruchstein')
        q.block(s,0.,z+.016,1.142,1.284,.063,'Stiege')
        q.block(s,0.,z+.371,.826,.93,.666,'curtain')
        for end in (-1,1):
            for u in (-.462,.462):
                q.block(s+u,end*.5,z+.359,.102,.118,.719,'Kalkputz')
            for u in (-.316,-.113,.113,.316):
                q.block(s+u,end*.475,z+.362,.175,.031,.417,'honey')
                q.block(s+u,end*.501,z+.293,.193,.022,.021,'joinery')
            q.block(s+end*.434,0.,z+.619,.026,.795,.083,red)
            q.block(s+end*.448,0.,z+.62,.031,.318,.039,'Foyer')
        q.block(s,0.,z+.717,1.246,1.372,.077,'joinery')
        rings(q,[[(s+u*w,v*l,z+h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for h,w,l in ((.749,.678,.721),(.988,.392,.082))],ZIEGEL[2])
        q.block(s,0.,z+.989,.862,.178,.039,red)
        lamp('Schloßbergbahn',xyz(TAL[0]+s*cos(angle)-.43,TAL[1]+s*sin(angle)-.51,z+.48),
             3.21,.127,'ffca83')
    q.draw('Schloßbergbahn',*TAL,0.,angle)


schlossbergbahn()
group('17  •  Stadt')


def mass(d):
    """Houses shrink a little with distance, which opens up the view."""
    return 1.-.2*smooth((d+20)/55)+.12*smooth((-20-d)/50)


GLAS = ('cool','smoke','cool','cool','curtain','smoke','cool','amber','honey')
LADEN = ('b8402f','2f6b4c','d9a13a','e8e0cf','35557a')


blumen = city_parts()


class Viertel:
    """A quarter of row houses, drawn as one object. It keeps clear of water, rails and rock."""
    def __init__(self, name, seed, haze=0.):
        self.name, self.rng, self.haze = name, Random(seed), haze
        self.b, self.yards = city_parts(), []

    def draw(self):
        if self.haze:
            air = District(self.name,1,self.haze)
            self.b.slots = {air.tone(m):i for m,i in self.b.slots.items()}
        self.b.draw(self.name,0,0,0)

    def frei(self, x, d, w, t, rot):
        c, s = cos(rot), sin(rot)
        for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5),(0,-.5),(0,.5),(0,0)):
            a, b = x+u*w*c-v*t*s, d+u*w*s+v*t*c
            if (abs(MUR.near(a,b)[0]) < breite(b)+2.3 or abs(GASSE.near(a,b)[0]) < 3.
                    or berg(a,b) > stadt(a,b)+.5 or not near < b < 30.5):
                return False
        return abs(x) < lens.reach(d)+2 and plots.fits(x,d,w,t,rot)

    def haus(self, x, d, w, t, turn, floors, laden=False):
        """A house with its ridge along the street. The side towards the viewer gets the windows."""
        r, b, m = self.rng, self.b, mass(d)
        rot = (turn+pi/2)%pi-pi/2
        if not self.frei(x,d,w-.05,t-.05,rot):
            return
        plots.reserve(x,d,w-.1,t-.1,rot)
        n, s = r.choice(floors), .52*m
        h, a, q, z = n*s+.1, w/2, t/2, stadt(x,d)-.02
        c, k = cos(rot), sin(rot)
        P = lambda u,v,y: (x+u*c-v*k,d+u*k+v*c,z+y)
        def kasten(u0, u1, v0, v1, y0, y1, finish):
            e = (u0,v0),(u1,v0),(u1,v1),(u0,v1)
            for (u,v),(f,g) in zip(e,e[1:]+e[:1]):
                b.face([P(u,v,y0),P(f,g,y0),P(f,g,y1),P(u,v,y1)],finish)
            b.face([P(u,v,y1) for u,v in e],finish)
        wand, dach = r.choice(PUTZ), r.choices(ZIEGEL,(5,4,3,2,2))[0]
        e = (-a,-q),(a,-q),(a,q),(-a,q)
        for (u,v),(f,g) in zip(e,e[1:]+e[:1]):
            b.face([P(u,v,-.3),P(f,g,-.3),P(f,g,h),P(u,v,h)],wand)
        kasten(-a-.04,a+.04,-q-.05,q+.05,h-.05,h+.03,'joinery')
        if n > 3 or r.random() < .4:
            kasten(-a-.02,a+.02,-q-.03,q,s-.02,s+.02,'joinery')
        # Windows on the front and, where the row turns, on the gable.
        rahmen = 'joinery' if r.random() < .8 else wand
        def fenster(seite, u, y, fw, fh, glas, rand=.035):
            for g,o,finish in ((rand,.01,rahmen),(0.,.022,glas)):
                v = [(u-fw/2-g,y-g),(u+fw/2+g,y-g),(u+fw/2+g,y+fh+g),(u-fw/2-g,y+fh+g)]
                b.face([ort(seite,i,j,o) for i,j in v],finish)
        ort = lambda seite,i,j,o: P(i,-q-o,j) if seite == 0 else P(seite*(a+o),seite*i,j)
        tafel = r.choice(('3f6b4f','6d4a35','8a9a8c')) if d < 0 and r.random() < .2 else None
        bluete = r.choice(('d8375a','e23c34','f0a13a','e8587a')) if d < -4 and r.random() < .35 else None
        for seite,span in ((0,w),(-1 if rot > 0 else 1,t if abs(k) > .13 else 0.)):
            bays = max(2,round(span/(.56*m))) if span else 0
            for i in range(bays):
                u = ((i+.5)/bays-.5)*span
                for j in range(n):
                    if j == 0 and seite == 0 and laden:
                        continue
                    y, high = (j+.3)*s, (.42 if j < n-1 or n < 4 else .34)*s
                    fenster(seite,u,y,.24*m,high,r.choice(GLAS))
                    for f in (-1,1) if tafel else ():
                        g = u+.215*f*m
                        b.face([ort(seite,i,e,.03) for i,e in ((g-.05*m,y),(g+.05*m,y),(g+.05*m,y+high),(g-.05*m,y+high))],tafel)
                    if bluete and 0 < j < n-1:
                        for f in range(3):
                            g = u+(f-1)*.09*m
                            blumen.face([ort(seite,g-.055*m,y-.05*m,.05),ort(seite,g+.055*m,y-.05*m,.05),
                                         ort(seite,g+.045*m,y+.06*m,.1),ort(seite,g-.045*m,y+.05*m,.1)],bluete if f != 1 else '4f7a35')
        if laden:
            fenster(0,-.2*w,.1,.48*w,.3*m,r.choice(('honey','amber','smoke')))
            fenster(0,.3*w,.02,.2*m,.36*m,'timber')
            if r.random() < .6:
                tuch = r.choice(LADEN)
                b.face([P(-.46*w,-q-.24,.34*m),P(.07*w,-q-.24,.34*m),P(.07*w,-q-.02,.47*m),P(-.46*w,-q-.02,.47*m)],tuch)
        # Roof planes as (v, height) from the eave to the ridge.
        o, first = .08, h+.02+min(.46*t,1.15)*r.uniform(.88,1.1)
        art = r.choices(('sattel','walm','mansarde'),(6,2,1.4 if n > 3 else .3))[0]
        if art == 'mansarde':
            dach = r.choice((dach,'slate'))
            knick = h+.62*s
            profil = [(-q-o,h),(-q+.17,knick),(0,knick+.26*t)]
        else:
            profil = [(-q-o,h-.03),(0,first)]
        first = profil[-1][1]
        ende = [a+.05]*len(profil) if art == 'sattel' else [a+o if i == 0 else a-.17 if len(profil) == 3 and i == 1
                                                           else max(.12*a,a-.8*q) for i in range(len(profil))]
        for seite in (1,-1):
            for (v,y),(g,f),e0,e1 in zip(profil,profil[1:],ende,ende[1:]):
                b.face([P(-e0*seite,v*seite,y),P(e0*seite,v*seite,y),P(e1*seite,g*seite,f),P(-e1*seite,g*seite,f)],dach)
                if art == 'sattel':
                    continue
                e2, e3 = -v, -g
                oben = [P(e1*seite,e3*seite,f),P(e1*seite,-e3*seite,f)] if e3 else [P(e1*seite,0,f)]
                b.face([P(e0*seite,-e2*seite,y),P(e0*seite,e2*seite,y)]+oben,dach)
            if art == 'sattel':
                b.face([P(a*seite,-q*seite,h),P(a*seite,q*seite,h),P(a*seite,0,first-.05)],wand)
                if seite*rot < -.13:
                    for i in ((0,) if t < 1.8*m else (-.21*m,.21*m)):
                        fenster(seite,i,h+.18*m,.17*m,.26*m,r.choice(GLAS),.025)
        kasten(-ende[-1],ende[-1],-.035,.035,first-.03,first+.025,ZIEGEL[4] if dach != 'slate' else 'zinc')
        def hoehe(v):
            for (g,y),(f,i) in zip(profil,profil[1:]):
                if v <= f:
                    return y+(i-y)*(v-g)/(f-g)
            return first
        def tiefe(y):
            for (g,i),(f,j) in zip(profil,profil[1:]):
                if y <= j:
                    return g+(f-g)*(y-i)/(j-i)
            return 0.
        # Gabled dormers in line with the windows, or a few skylights.
        breit = ende[-1]-.12*m if art != 'sattel' else a-.3*m
        gauben = max(1,round(2*breit/(.72*m))) if art == 'mansarde' or r.random() < .55 else 0
        for i in range(gauben):
            u = ((i+.5)/gauben-.5)*2*breit
            v = -q+.03 if art == 'mansarde' else -.68*q
            y0 = hoehe(v)-.03
            y1, g = y0+.34*s+.06, .13*m
            y2 = y1+.13*m
            va, vb = tiefe(y1),tiefe(min(y2,first-.03))
            b.face([P(u-g,v,y0),P(u+g,v,y0),P(u+g,v,y1),P(u,v,y2),P(u-g,v,y1)],'joinery')
            b.face([P(u-.62*g,v-.012,y0+.07),P(u+.62*g,v-.012,y0+.07),P(u+.62*g,v-.012,y1-.01),P(u-.62*g,v-.012,y1-.01)],r.choice(GLAS))
            for f in (1,-1):
                cheek = [P(u+f*g,v,y0),P(u+f*g,va,y1),P(u+f*g,v,y1)]
                flach = [P(u+f*(g+.04),v-.05,y1-.03),P(u+f*(g+.04),va,y1-.0),P(u,vb,y2),P(u,v-.05,y2)]
                b.face(cheek[::f],wand)
                b.face(flach[::f],dach)
        if not gauben and art != 'mansarde':
            previous = None
            for i in range(r.choice((0,1,2,2))):
                u, v0 = r.uniform(-.7,.7)*breit, -r.uniform(.45,.62)*q
                glass = r.choice(('cool','cool','amber'))
                if previous is not None and abs(u-previous) < .25*m:
                    u = (-.7 if previous >= 0 else .7)*breit
                    if abs(u-previous) < .25*m:
                        continue
                previous = u
                v1 = v0+.26*m
                y0, y1 = hoehe(v0)+.02,hoehe(v1)+.02
                b.face([P(u-.11*m,v0,y0),P(u+.11*m,v0,y0),P(u+.11*m,v1,y1),P(u-.11*m,v1,y1)],glass)
        for i in range(r.choice((1,1,2,2,3))):
            u = r.uniform(-.8,.8)*ende[-1]
            v = r.choice((-1,1))*r.uniform(.05,.3)*q
            y, top, g = hoehe(-abs(v))-.1, first+r.uniform(.08,.26), .085*m
            stein = r.choice(('brick',wand,'cream'))
            kasten(u-1.3*g,u+1.3*g,v-g,v+g,y,top,stein)
            kasten(u-1.6*g,u+1.6*g,v-1.3*g,v+1.3*g,top-.01,top+.035,'stone')

    def zeile(self, weg, s0, s1, u, t=2.3, floors=(3,3,4), laden=False):
        """A terrace along a way, u metres to its right."""
        s = s0
        while s < s1-1.:
            w = min(self.rng.uniform(1.6,3.2)*mass(weg.at(s)[1]),s1-s)
            if s1-s-w < 1.:
                w = s1-s
            x, d, h = weg.at(s+w/2,u)
            self.haus(x,d,w,t*self.rng.uniform(.96,1.08),h,floors,laden)
            s += w

    def block(self, weg, s0, s1, u0, u1, t=2.2, floors=(3,3,4), laden=0):
        """Four rows around a yard. laden puts shops along the left (-1) or right (1) side."""
        for u,seite in ((u0+t/2,-1),(u1-t/2,1)):
            self.zeile(weg,s0,s1,u,t,floors,laden == seite)
        for s in (s0+t/2,s1-t/2):
            u = u0+t
            while u < u1-t-1.:
                w = min(self.rng.uniform(1.6,3.)*mass(weg.at(s)[1]),u1-t-u)
                x, d, h = weg.at(s,u+w/2)
                self.haus(x,d,w,t,h+pi/2,floors)
                u += w
        self.yards.append([weg.at(s,u) for s,u in ((s0+t,u0+t),(s0+t,u1-t),(s1-t,u1-t),(s1-t,u0+t))])


plots.reserve(23.,26.6,27.,8.4,0.,fixed=True)
lend = Viertel('Lend',31)
ende = GASSE.station(-31.5)
for k in range(7):
    s = ende-10.4-12.2*k
    for u in (-3.1,-14.1,-25.1,-36.1):
        lend.block(GASSE,s,s+10.4,u-9.6,u,laden=1 if u > -4 else 0)
    for u in (3.1,14.1):
        lend.block(GASSE,s,s+10.4,u,u+9.6)
lend.draw()
lendkai = Viertel('Lendkai',32,.02)
for u in (-6.6,-16.,-25.):
    s = MUR.station(-14)
    while s < MUR.station(29):
        lendkai.block(MUR,s,s+9.,u-8.4,u)
        s += 10.6
lendkai.draw()
kai = Viertel('Sackstraße',33,.02)
kai.zeile(MUR,0.,MUR.station(12),7.6,2.3,(3,4,4))
kai.draw()
alt = Viertel('Altstadt',34,.04)
murgasse = Weg([(3.,-22.),(12.,-17.6),(60.,6.)])
for j in range(-7,8):
    for i in range(7):
        s0 = 8.+i*9.6
        alt.block(murgasse,s0,s0+8.4,-j*8.-7.,-j*8.)
alt.draw()
blumen.draw('Graz • flower boxes',0,0,0)

group('18  •  Geidorf')
fern = bd.City('Geidorf',713,near=30.,far=108.,top=.419,level=.55,turn=.32,shrink=.4,cell=(7.8,6.4),
               storey=.42,pitch=.33,street=.5,haze=(.06,.5))
fern.reserve(1.6,46.,10.4,32.)
def spiegel(x,d,s):
    return (fern.base(max(30.,d))-.55*fern.size(d))*smooth((s-quai[-1])/1.6)


fern.river([p for p in MUR.p if p[1] > 24.],2*breite(34.),drop=.55)
# The water itself is the same as in front. Keep the lamps of the streets out of it.
fern._water = lambda *_: None
lichter = fern.spark
fern.spark = lambda x,d,height=1.: abs(MUR.near(x,d)[0]) > breite(d)-.2 and lichter(x,d,height)
b = city_parts()
# Share one cross-section where the flat city water meets the falling distance.
# Two overlapping surfaces used to leave a fine line across the river on tilt.
river = quai+steps(quai[-1],MUR.station(107.5),1.6)[1:]
band(b,MUR,river,[(seite(-1,.25),spiegel),(seite(-1,-2.6),spiegel),(0.,spiegel),
                  (seite(1,-2.6),spiegel),(seite(1,.25),spiegel)],'Fjord')
b.draw('Mur',0,0,0)
fern.hill(*MUR.at(MUR.station(66.),-10.4)[:2],3.8,2.4)
fern.avenue([(-40.,36.),(-20.,39.5),(-12.6,41.),(-5.,42.5),(6.,46.)],1.5)
fern.avenue([(-46.,72.),(-20.,76.),(-12.,77.5),(-4.,79.),(8.,82.)],1.5)
fern.avenue([(8.,30.),(12.5,46.),(15.5,66.),(17.,88.),(17.5,110.)],1.25)
fern.avenue([(-20.,30.),(-21.5,52.),(-23.,80.),(-24.,110.)],1.25)
for u,top,parts,turn,flood in (
        (6.6,.462,bd.domed(2.6,2.4,wall='e6c787',cap='slate',wings=2.2),.25,.4),
        (12.6,.446,bd.church(4.4,1,wall='stone',trim='joinery',roof='redtile',cap='slate',head='spire'),-.3,.4),
        (3.9,.437,bd.domed(2.2,1.9,wall='f0e6d2',cap='copper',wings=2.4,portico=False),.1,.4)):
    fern.put(parts,*fern.spot(u,top)[:2],turn,flood=flood)
x, d, _ = MUR.at(MUR.station(66.),-10.4)
fern.put(bd.church(3.6,2,wall='cream',trim='joinery',roof='redtile',cap='copper',head='onion',nave=.7),x,d,.5,
         name='Kalvarienberg',flood=.5)
wuerfel = Random(5)


def bebauung(x, d):
    """Town blocks give way to villas in their gardens. Parks break up both."""
    q = wuerfel.random()
    if q < .1:
        return 'park'
    return 'quarter' if q < 1.15-smooth((d-34)/34) else 'villas'


fern.fill(kinds=bebauung,roofs=('ab573a','92482f','b8744f','754434','8b6a5a'),leafy=1.5,lamps=6)

group('19  •  Berge')
bd.mountains('Gleinalpe',[(-33,2.6),(-29,3.4),(-25.5,2.9),(-22,4.),(-19.4,3.3),(-17,3.9),(-14.4,3.),(-11.6,2.2),(-8,1.6),(-3,1.),(3,.9),
                          (6.,1.5),(9.4,1.5),(12.4,2.5),(15.5,2.1),(18.4,3.),(21,2.6),(24,3.3),(28,2.4),(33,2.)],
             d=178.,foot=.407,haze=.66,sky=.2,rugged=.95,treeline=.45,snow=2.2,rock=('9a96a6','77748a'),seed=4,detail=.9)
schoeckl = bd.mountains('Schöckl',[(-33,.3),(-22,.5),(-17,.9),(-13,1.7),(-9.8,2.6),(-7.4,3.1),(-4.2,3.2),(-2.2,2.75),
                                   (.4,1.6),(3.4,.8),(9,.7),(15,.6),(23,.5),(33,.4)],
                        d=150.,foot=.411,haze=.44,rugged=.45,treeline=.78,soft=True,seed=9,detail=.8)
bd.hills('Reinerkogel und Platte',[(-33,2.7),(-27,3.1),(-22,2.7),(-18,2.3),(-14.8,1.4),(-12,.6),(-7.5,.25),(-3,.6),(1,.6),
                                   (4,.7),(7,1.4),(10.5,2.2),(14,1.7),(18,2.4),(22,2.),(27,2.7),(33,2.3)],
         d=132.,foot=.417,haze=.33,seed=12,detail=.7)
vorn = bd.hills('Mariatrost und Gösting',[(-33,1.6),(-27,1.9),(-21,1.4),(-17.4,1.55),(-15.6,1.75),(-13.8,.9),(-12.2,.3),(-10,.1),(-3,.1),(3,.3),
                                          (5.,.75),(6.9,1.25),(8.8,.7),(12,1.1),(16,.7),(21,1.25),(26,.9),(33,1.3)],
                d=116.,foot=.423,haze=.19,canopy=.1,seed=21,detail=.75)
kirche = bd.church(2.7,2,wall='e9b94e',trim='joinery',roof='redtile',cap='copper',head='onion',nave=.7)
bd.put(kirche,'Basilika Mariatrost',*vorn.crest(6.9),.35,haze=.12,flood=.45,paint=True)
bd.put(bd.tv_tower(2.,lattice=True,mast='c8503c'),'Sender Schöckl',*schoeckl.crest(-5.6),haze=.4,paint=True)
# The ruin of Gösting: a broken keep, a chapel gable and what is left of the walls.
b = city_parts()
def rest(umfang, tiefe, v, mat):
    """A broken wall, given as a jagged outline of (u, height)."""
    umfang = [(umfang[0][0],-.5)]+umfang+[(umfang[-1][0],-.5)]
    b.face([(u,v,z) for u,z in umfang],mat)
    b.face([(u,v+tiefe,z) for u,z in umfang][::-1],mat)
    for (u,z),(w,y) in zip(umfang,umfang[1:]):
        b.face([(u,v,z),(u,v+tiefe,z),(w,v+tiefe,y),(w,v,y)],mat)
rest([(-1.7,.35),(-1.45,.7),(-1.2,.55),(-1.,.95),(-.72,.8),(-.4,1.05)],.14,0.,'b9a88c')
rest([(-.42,2.),(-.3,2.25),(-.18,1.95),(-.02,2.05),(.1,1.6),(.22,1.7)],.62,.1,'c6b598')
rest([(.2,.9),(.5,.75),(.62,1.),(.86,1.42),(1.1,1.),(1.2,.6),(1.55,.45),(1.8,.2)],.14,0.,'b9a88c')
rest([(.6,.7),(.8,1.1),(1.,.85),(1.3,.5)],.14,.6,'a4937a')
for u,z,w in ((-.28,1.2,.12),(.02,.75,.1),(-1.05,.4,.12),(.86,.6,.16)):
    b.face([(u-w/2,-.01 if abs(u) > .3 else .09,z),(u+w/2,-.01 if abs(u) > .3 else .09,z),
            (u+w/2,-.01 if abs(u) > .3 else .09,z+.24),(u-w/2,-.01 if abs(u) > .3 else .09,z+.24)],'reveal')
bd.put(b,'Ruine Gösting',*vorn.crest(-15.5),.2,haze=.14,flood=.35,paint=True,scale=.8)

group('20  •  Grün')
laub = Random(77)
holz = city_parts()
up = xyz(0,0,1)
TOENE = ((4,0,2),(0,2,1),(4,2,1),(0,2,3),(0,2,1),(0,2,2),(2,1,3))


def krone(c, r, h, ton, n):
    """One mass of a crown: a faceted heart in a broken fringe of leaf sprays."""
    dark, mid, light = ton
    heart = [c+xyz(.76*r*cos(a),.76*r*sin(a),h*laub.uniform(-.16,.16)) for a in (i*tau/6+laub.random() for i in range(6))]
    low, top = c-up*h*.6, c+up*h*.62
    for p,q in zip(heart,heart[1:]+heart[:1]):
        leaves.face([low,q,p],dark)
        leaves.face([p,q,top],laub.choice((dark,mid,mid,light)))
    for i in range(n):
        a = i*2.399+laub.uniform(-.2,.2)
        t = laub.uniform(-.6,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.55, c+reach*laub.uniform(.98,1.22)
        mitte = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*laub.uniform(.17,.3)*(.78 if n > 14 else 1.)
        tone = laub.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,mitte+v,tip,mitte-v],tone)
        if i%2:
            for s in (-1,1):
                stem = mitte+v*s*.4
                end = tip+s*v*laub.uniform(.6,1.1)+up*h*laub.uniform(-.11,.09)
                body = stem.lerp(end,.42)+up*h*.08
                w = v*laub.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],laub.choice((mid,tone,light)))


def baum(x, d, h, weite=1., z=None, ton=None, fein=True):
    """A broadleaf tree. Give fein=False for woods seen from afar. Near ones get more leaves."""
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    ton = ton or laub.choice(TOENE)
    holz.tube((x,d,z-.12),(x+laub.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Bark',.016*h,n=5)
    # A ring of low boughs, a heart and a smaller ring on top.
    masses = [(.2,.5,.215)]*5+[(.0,.68,.27)]+[(.12,.8,.18)]*3 if fein else [(.19,.52,.25)]*3+[(.05,.76,.25)]
    turn = laub.uniform(0,tau)
    for i,(out,hoch,r) in enumerate(masses):
        a = turn+i*tau/(5 if fein and i < 5 else 3)+laub.uniform(-.25,.25)
        out, r = out*h*weite*laub.uniform(.85,1.15), r*h*weite*laub.uniform(.88,1.14)
        krone(xyz(x+out*cos(a),d+out*sin(a),z+h*hoch*laub.uniform(.96,1.04)),r,.86*r/weite**.5,ton,
              (34 if d < -40 else 24 if d < -14 else 14) if fein else 9)
    span.finish()


def pappel(x, d, h, z=None):
    """A Lombardy poplar, a narrow flame of leaves."""
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    ton = laub.choice(((4,0,2),(0,2,1)))
    holz.tube((x,d,z-.12),(x,d,z+.6*h),.022*h,'Bark',.008*h,n=5)
    for i in range(7):
        k = (i+.5)/7
        r = h*.115*(.55+1.5*k*(1.25-k)*(1.6 if k < .8 else 1.1))
        krone(xyz(x+laub.uniform(-.02,.02)*h,d+laub.uniform(-.02,.02)*h,z+h*(.12+.84*k)),r,.115*h,ton,11)
    span.finish()


def frei(x, d, r):
    """Is there room for a crown between the houses and beside the water and the rails?"""
    return (abs(MUR.near(x,d)[0]) > breite(d)+.35 and abs(GASSE.near(x,d)[0]) > 1.5+.5*r
            and plots.fits(x,d,1.5*r,1.5*r))


def allee(weg, s0, s1, step, u, h, art=baum, weite=1.):
    """A row of trees along a way."""
    for s in steps(s0,s1,step):
        x, d, _ = weg.at(s+laub.uniform(-.2,.2),(u(s) if callable(u) else u)+laub.uniform(-.08,.08))
        k = h*laub.uniform(.85,1.15)*mass(d)
        if frei(x,d,.28*k):
            art(x,d,k) if art is pappel else art(x,d,k,weite)


# The woods of the Schlossberg leave the cliff stairs, the gardens and the tower open.
wald = []
for _ in range(5200):
    x, d = laub.uniform(-8.5,14.5),laub.uniform(3.5,39.)
    z = berg(x,d)
    if z < stadt(x,d)+.35 or not frei(x,d,.5):
        continue
    h = laub.uniform(1.25,2.1)*(1.08 if d > 17 else .9)
    if ((x-2.8)/3.9)**2+((d-13.9)/3.3)**2 < 1:
        continue
    vorn = d < hang(x,min(6.2,max(1.,z)))+1.2
    if d < 15.5 and -4.6 < x < .4 and vorn:
        continue
    if 3. < x < 10.6 and vorn and z < 5.4:
        continue
    if .2 <= x <= 3.2 and vorn:
        h = min(h,1.,max(.6,(6.4-z)*.55))
        if laub.random() < .3:
            continue
    if -2.2 < x < 5. and 16. < d < 23.5:
        h = min(h,1.2)
    if hypot(x+.4,d-25.5) < 1.1 or (d < 25.5 and abs(x+.4) < .5 and z+h > 8.3):
        continue
    if all(hypot(x-a,d-c) > .46*(h+k)/2+.18 for a,c,k in wald):
        wald.append((x,d,h))
for x,d,h in sorted(wald,key=lambda t: t[1]):
    u,v = bahnort(x,d)
    if -.8<u<STRECKE+1.3 and -1.8<v<1.19:
        continue
    baum(x,d,h,1.1,fein=d < 27)

hof = city_parts()
for viertel in (lend,lendkai,alt):
    for ecken in viertel.yards:
        x, d = (sum(q[i] for q in ecken)/4 for i in (0,1))
        if not plots.fits(x,d,1.,1.) or not all(
                abs(MUR.near(a,c)[0]) > breite(c)+2.6 and abs(GASSE.near(a,c)[0]) > 3.4
                and berg(a,c) < stadt(a,c)+.2 and near < c < 29.5 and abs(a) < lens.reach(c)+3 for a,c,_ in ecken):
            continue
        hof.face([(a,c,stadt(a,c)+.03) for a,c,_ in ecken],'Uferwiese')
        for _ in range(laub.randint(2,4)):
            u, v = laub.uniform(.15,.85),laub.uniform(.15,.85)
            a, c = (ecken[0][i]*(1-u)*(1-v)+ecken[1][i]*u*(1-v)+ecken[2][i]*u*v+ecken[3][i]*(1-u)*v for i in (0,1))
            k = laub.uniform(1.3,2.2)*mass(c)
            if frei(a,c,.3*k):
                baum(a,c,k,fein=c < -20)
allee(GASSE,3.,GASSE.station(-23.),3.1,-2.35,1.75)
allee(GASSE,4.5,west-3.,3.1,2.35,1.75)
allee(MUR,2.,MUR.station(-22.),3.,seite(-1,1.55),2.5,pappel)
allee(MUR,3.5,MUR.station(-23.),3.,seite(-1,1.9),1.5)
allee(MUR,MUR.station(0.),MUR.station(29.),2.7,seite(-1,1.5),1.35)
allee(MUR,MUR.station(-1.),MUR.station(29.),2.5,seite(1,1.75),1.5)
allee(MUR,3.,MUR.station(-19.),3.3,seite(1,1.7),1.25)


def wiese(b, x0, x1, d0, d1, ok=lambda x,d: True):
    """Lawn on the street level, in cells that follow the ground."""
    n, m = max(1,round((x1-x0)/1.2)),max(1,round((d1-d0)/1.2))
    at = lambda i,j: (x0+(x1-x0)*i/n,d0+(d1-d0)*j/m)
    for i in range(n):
        for j in range(m):
            q = at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)
            if all(ok(*p) for p in q):
                b.face([(x,d,stadt(x,d)+.04) for x,d in q],'Uferwiese')


def hain(count, x0, x1, d0, d1, h, abstand, fein=False, ok=lambda x,d: True):
    """A loose stand of trees."""
    found = []
    for _ in range(count*30):
        x, d = laub.uniform(x0,x1),laub.uniform(d0,d1)
        if len(found) < count and ok(x,d) and all(hypot(x-a,d-c) > abstand for a,c in found):
            found.append((x,d))
    for x,d in found:
        baum(x,d,h*laub.uniform(.8,1.25),fein=fein)


# The city park separates the old town from Geidorf. A lawn opens the bank to the Murinsel.
hang_frei = lambda x,d: berg(x,d) < stadt(x,d)-.1 and MUR.near(x,d)[0] > breite(d)+3.
wiese(hof,9.6,36.,22.8,30.,hang_frei)
hain(85,9.8,35.5,23.2,30.2,1.7,1.15,ok=hang_frei)
lend_frei = lambda x,d: MUR.near(x,d)[0] < -breite(d)-2.4 and hypot((x-KH[0])/7.6,(d-KH[1])/5.6) > 1.
wiese(hof,-17.2,-9.4,-12.8,-1.,lend_frei)
hain(13,-16.8,-9.6,-12.5,-1.6,1.15,1.6,ok=lend_frei)
for x,d in ((-8.6,-21.4),(-6.4,-20.),(-4.,-21.6),(-.6,-23.4),(1.6,-25.4),(-9.8,-17.4),(-2.8,-26.)):
    baum(x,d,1.45)
hof.draw('Field',0,0,0)
holz.draw('Bark',0,0,0)

group('21  •  Leben')
leute = Random(9)
KLEIDER = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')


def gruppen(name, seed, orte, z):
    """Small groups of people. orte are (x, d), z gives the ground there."""
    strollers(name,seed,[(x,d,z(x,d),leute.choice((1,2,2,3,3,4))) for x,d in orte],KLEIDER,.37,ground=lambda u,v,_: z(u,v))


boden_platz = lambda x,d: stadt(x,d)+.01
platz = [(leute.uniform(-9.,3.),leute.uniform(-28.,-18.4)) for _ in range(46)]
gruppen('Südtiroler Platz • Passanten',1,[(x,d) for x,d in platz if abs(GASSE.near(x,d)[0]) > 3.1
        and hypot((x-KH[0])/6.6,(d-KH[1])/6.2) > 1. and (-7.5 < x < 1.5 or plots.fits(x,d,.01,.01))],boden_platz)
gruppen('Annenstraße • Passanten',2,[GASSE.at(s+leute.uniform(-1,1),leute.choice((-1,1))*leute.uniform(2.55,2.85))[:2]
        for s in steps(8.,west-3.,2.6)],lambda x,d: fahrbahn(GASSE.near(x,d)[1])+.14)
gruppen('Brücke • Passanten',3,[GASSE.at(s+leute.uniform(-.4,.4),leute.choice((-1,1))*leute.uniform(1.65,1.9))[:2]
        for s in steps(west+.5,ost-.5,1.1)],lambda x,d: fahrbahn(GASSE.near(x,d)[1])+.14)
gruppen('Kai • Passanten',4,[MUR.at(s+leute.uniform(-1,1),seite(1,leute.uniform(.5,1.3))(s))[:2]
        for s in steps(MUR.station(-60.),MUR.station(26.),2.7)],lambda x,d: stadt(x,d)+.05)
gruppen('Murpromenade • Passanten',8,[MUR.at(s+leute.uniform(-1,1),seite(1,leute.uniform(-.45,-.2))(s))[:2]
        for s in steps(MUR.station(-70.),MUR.station(24.),6.)],lambda x,d: .13)
gruppen('Lendkai • Passanten',5,[MUR.at(s+leute.uniform(-1,1),seite(-1,leute.uniform(1.1,2.))(s))[:2]
        for s in steps(MUR.station(-70.),MUR.station(14.),3.1)],lambda x,d: stadt(x,d)+.05)
gruppen('Hauptplatz • Passanten',6,[(18.8+leute.uniform(-3.2,3.),-3.4+leute.uniform(-2.2,1.8)) for _ in range(16)],boden_platz)
gruppen('Uhrturm • Besucher',7,[(1.2,12.5),(3.2,11.7),(4.6,12.9),(.3,13.),(4.9,14.)],lambda x,d: 6.67)


def stand(b, x, d, a, tuch, z):
    """A market stall under a striped awning."""
    c, s = cos(a), sin(a)
    at = lambda u,v,h: (x+u*c-v*s,d+u*s+v*c,z+h)
    for u in (-.36,.36):
        for v in (-.22,.22):
            b.tube(at(u,v,0),at(u,v,.46),.013,'timber',n=4)
    b.face([at(-.36,-.2,.2),at(.36,-.2,.2),at(.36,.1,.24),at(-.36,.1,.24)],leute.choice(('d9742f','7da23c','c23c33','e8c24a')))
    b.face([at(-.36,-.2,.02),at(.36,-.2,.02),at(.36,-.2,.2),at(-.36,-.2,.2)],'timber')
    for i in range(6):
        u0, u1, m = -.45+.15*i,-.3+.15*i,tuch if i%2 else 'f3ede0'
        b.face([at(u0,-.36,.42),at(u1,-.36,.42),at(u1,0,.6),at(u0,0,.6)],m)
        b.face([at(u1,.36,.42),at(u0,.36,.42),at(u0,0,.6),at(u1,0,.6)],m)


b = city_parts()
for i in range(9):
    x, d = -8.4+(i%3)*1.5+.5*(i//3),-26.4+(i//3)*1.5+.35*(i%3)
    stand(b,x,d,.4,LADEN[i%5],stadt(x,d))
for i in range(12):
    x, d = 16.6+(i%4)*1.3-.4*(i//4),-5.2+(i//4)*1.25+.45*(i%4)
    stand(b,x,d,.42,LADEN[(2*i)%5],stadt(x,d))
b.draw('Bauernmarkt',0,0,0)

def schirm(b, x, d, z, tuch, r=.42):
    """A parasol over a round table."""
    b.tube((x,d,z),(x,d,z+.72),.016,'timber',n=4)
    b.vertical(x,d,z+.26,z+.29,.15,'joinery',n=8)
    ecke = [(x+r*cos(i*tau/8),d+r*sin(i*tau/8),z+.58) for i in range(8)]
    for i in range(8):
        b.face([ecke[i],ecke[(i+1)%8],(x,d,z+.76)],tuch if i%2 else 'f3ede0')
    for i in range(4):
        u, v = x+.27*cos(i*tau/4+.5),d+.27*sin(i*tau/4+.5)
        b.block(u,v,z+.09,.1,.1,.18,'timber')


b = city_parts()
for i in range(5):
    for j in range(2):
        x, d = -3.7+1.02*i-.3*j,-19.5+1.05*j+.12*i
        schirm(b,x,d,stadt(x,d),('c23c33','f3ede0')[(i+j)%2])
for x,d in ((5.3,12.7),(5.55,13.7),(5.5,14.7)):
    schirm(b,x,d,6.66,'c23c33',.36)
for i in range(6):
    x, d = 9.4+.98*(i%3),-1.6+1.*(i//3)+.4*(i%3)
    schirm(b,x,d,stadt(x,d),'2f6b4c')
b.draw('Schanigärten',0,0,0)

# Flags of Austria and Styria on the corners of the bastion.
b = city_parts()
for x,d,wind,bahnen in ((-.5,13.5,-1,('c8332c','f6f2ea','c8332c')),(6.05,13.9,1,('f6f2ea','3c8a4a'))):
    b.vertical(x,d,6.6,8.7,.022,'joinery',.014,n=6)
    h = .56/len(bahnen)
    for k,tuch in enumerate(bahnen):
        for i in range(6):
            (u,p),(v,q) = ((.16*g*wind,.06*sin(1.4*g)*min(1,g)) for g in (i,i+1))
            b.face([(x+u,d+p,8.64-h*(k+1)-.02*i),(x+v,d+q,8.64-h*(k+1)-.02*(i+1)),
                    (x+v,d+q,8.64-h*k-.02*(i+1)),(x+u,d+p,8.64-h*k-.02*i)][::wind],tuch)
b.draw('Fahnen',0,0,0)

LACK = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')


def autos(weg, s0, s1, schritt, u, z, chance=.7, gegen=False):
    for s in steps(s0,s1,schritt):
        if leute.random() < chance:
            x, d, h = weg.at(s+leute.uniform(-.5,.5),u(s) if callable(u) else u)
            k = .96*mass(d)
            saloon('Auto',x,d,z(x,d)-tyre_offset(k),k,h+(pi if gegen else 0),leute.choice(LACK))


strasse = lambda x,d: fahrbahn(GASSE.near(x,d)[1])+.09
autos(GASSE,8.,GASSE.station(-49.),6.4,1.05,strasse,.8)
autos(GASSE,11.,west-7.,7.2,-1.05,strasse,.75,True)
kaistrasse = lambda x,d: stadt(x,d)+.01
autos(MUR,MUR.station(-72.),MUR.station(-24.),4.6,seite(-1,2.75),kaistrasse,.75)
autos(MUR,MUR.station(-56.),MUR.station(-20.),5.4,seite(1,1.1),lambda x,d: stadt(x,d)+.05,.6)
autos(MUR,MUR.station(5.),MUR.station(26.),4.4,seite(1,1.),lambda x,d: stadt(x,d)+.05,.7,True)

b = city_parts()
for s,u,tone in ((MUR.station(-28.),1.,'e2572b'),(MUR.station(-33.),-.6,'f0c23c'),(MUR.station(-12.),1.2,'d8433a'),
                 (MUR.station(12.),-.6,'e2572b')):
    x, d, h = MUR.at(s,u)
    c, k = cos(h), sin(h)
    at = lambda f,g,z: (x+f*c-g*k,d+f*k+g*c,z)
    b.face([at(-.5,0,.06),at(-.2,-.08,.05),at(.2,-.08,.05),at(.5,0,.06),at(.2,.08,.05),at(-.2,.08,.05)],tone)
    for g in (-1,1):
        b.face([at(-.5,0,.06),at(-.2,.08*g,.05),at(-.2,.05*g,-.05),at(.2,.05*g,-.05),at(.2,.08*g,.05),at(.5,0,.06)][::-g],tone)
    b.vertical(*at(-.05,0,0)[:2],.03,.2,.05,leute.choice(KLEIDER),.04,n=6)
    b.vertical(*at(-.05,0,0)[:2],.2,.28,.035,'d9a37c',.03,n=6)
    b.tube(at(-.08,-.26,.12),at(.04,.26,.2),.01,'joinery',n=4)
b.draw('Kajaks',0,0,0)

group('22  •  Licht')
masten = city_parts()


def laterne(x, d, power=0., h=1.12, z=None):
    """A slim street light. Only some carry a real lamp, the others just a bright head."""
    z = stadt(x,d) if z is None else z
    masten.vertical(x,d,z-.05,z+h,.024,'iron',.015,n=5)
    masten.vertical(x,d,z+h-.02,z+h+.11,.045,'opal',.07,n=6)
    masten.vertical(x,d,z+h+.11,z+h+.16,.09,'iron',.02,n=6)
    if power:
        lamp('Laterne',xyz(x,d,z+h-.04),power,.12,'ffbe78')


W = 34.
for i,s in enumerate(steps(4.,west-1.5,3.1)):
    x, d, _ = GASSE.at(s,-1.72*(-1)**i)
    laterne(x,d,1.6*W if i%4 != 2 else 0.,z=fahrbahn(s)+.12)
for i,s in enumerate(steps(west+.6,ost-.6,2.4)):
    for k in (-1,1):
        x, d, _ = GASSE.at(s,1.98*k)
        laterne(x,d,.7*W if k == 1 and i%2 else 0.,1.,fahrbahn(s)+.12)
for k,s0,s1 in ((1,MUR.station(-88.),MUR.station(28.)),(-1,MUR.station(-88.),MUR.station(-19.)),(-1,MUR.station(-1.),MUR.station(28.))):
    for i,s in enumerate(steps(s0,s1,2.9)):
        x, d, _ = MUR.at(s,seite(k,.55 if k == 1 else 1.05)(s))
        laterne(x,d,W if i%3 == 1 else 0.)
for i,(x,d) in enumerate(((-7.6,-23.),(-4.6,-24.6),(-1.8,-22.4),(-9.6,-19.2),(1.2,-23.6),(16.,-3.),(20.6,-1.8),(18.4,-6.),
                          (9.2,-.4),(10.6,2.6),(12.6,3.6),(-12.,-9.),(-14.6,-5.6),(-10.6,-5.2))):
    laterne(x,d,W if i%2 == 0 else 0.)


def strahler(ort, ziel, power, size=.3, tint='ffd9a0'):
    """A floodlight at (x, d, z), aimed at another point."""
    lamp('Strahler',xyz(*ort),power,size,tint,xyz(*ziel)).data.spread = 1.7


strahler((.3,11.7,6.9),(2.4,13.6,9.6),75.)
strahler((5.2,11.8,6.9),(2.8,13.8,9.8),55.)
strahler((2.2,11.,7.),(2.5,13.9,11.6),34.)
strahler((-3.4,4.6,1.6),(-1.8,10.,4.6),80.,.5,'ffc98a')
strahler((1.8,5.6,3.4),(2.2,11.4,5.2),45.,.5,'ffc98a')
strahler((7.4,6.,3.2),(6.,12.,4.8),45.,.5,'ffc98a')
strahler((-2.2,20.6,8.2),(-.4,25.5,9.4),26.)
strahler((-4.8,-19.4,3.),(-4.,-13.4,2.3),60.,.6,'86a9ff')
strahler((-.4,-20.2,3.),(-1.4,-14.,2.4),50.,.6,'86a9ff')
x, d, _ = MUR.at(MUR.station(-7.),4.9)
strahler((x,d-.6,1.3),(7.5,-2.2,4.6),46.)
strahler((8.2,1.6,1.4),(9.7,5.6,3.2),38.)
strahler((17.8,-3.6,1.4),(17.4,.8,3.6),60.,.6)
strahler((-18.4,-8.4,1.),(-20.4,-4.,3.6),50.)
strahler((-13.4,-42.6,2.2),(-15.,-39.,4.),30.)
strahler((22.4,-11.4,3.2),(23.3,-8.1,5.2),50.)
strahler((26.4,14.6,3.6),(28.,19.,6.4),150.,.6)
x, d, _ = MUR.at(MUR.station(4.3))
lamp('Murinsel',xyz(x,d,.75),9.,.3,'8fd0ff')
# The zigzag of the stairs stays lit at night.
for x,z in ((-.9,.9),(-3.6,1.9),(-.9,2.85),(-3.4,3.8),(-.9,4.75),(-2.8,5.65)):
    laterne(x,hang(x,z)-.4,5.,.55,z)
masten.draw('Laternen',0,0,0)
