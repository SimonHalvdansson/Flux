"""Linz. The glass hull of the Ars Electronica Center in Urfahr, before the Danube, the old town and the Alps.

The camera stands above Urfahr and looks along bearing 166 degrees, a little east of due south. The Nibelungen Bridge and
the Hauptplatz share one axis (149 degrees), so both run away to the left. The evening sun stands on the right, in the west.
Lentos, Brucknerhaus, castle and steelworks keep their order from left to right but stand closer together than in the city,
and the Alps are moved a little to the left: in reality all of their high summits lie west of south.
"""
from colorsys import hsv_to_rgb
from math import atan2, cos, exp, hypot, log, pi, radians, sin, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 16.5, 220., 4.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles
from city_plots import Plots
from civic import arch, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

plots, lens = Plots(), bd.Lens()

for name,tone,shade in (
        ('Putz gelb','edcb84','d0a65b'), ('Putz creme','f3e5c8','d8c39c'), ('Putz weiß','f5f0e4','dcd3c2'), ('Putz rosa','e2b6a2','c4917c'),
        ('Putz grün','c8d3b2','a3b18b'), ('Putz grau','d4cfc5','b3aca0'), ('Putz blau','bfcdd3','98aab3'), ('Putz ocker','dfae6c','be8a4b'),
        ('Putz lachs','ebbb9a','cf9670'), ('Putz rot','c0705a','a05645'), ('Stuck','faf4e7','e3d8c4'), ('Beton','c9c4b9','a8a297'),
        ('Pflaster','a99f94','8a8178'), ('Platten','c6bcae','aba091'), ('Platten hell','dcd4c6','c3b9a8'), ('Asphalt','75737a','5e5c63'),
        ('Gleisbett','8d8781','74706c'), ('Kies','cdb993','b09a74'), ('Rasen','7e9a54','5b763d'), ('Holzdeck','b08a63','8c6844')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Granit','b9b2a7','958d82'), ('Granit hell','d9d3c7','bcb4a6'), ('Marmor','f3eee4','d9d0c1'), ('Sandstein','d8c6a2','b8a27c')):
    surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.015))
for name in ('Granit','Sandstein'):
    city_bond(material(name),True)
ziegel = [city_pantiles(*row,rib=.13) for row in (('Ziegel rot','bd5f41','843a28'), ('Ziegel braun','985441','6a3628'),
                                                  ('Ziegel hell','cb7650','984c32'), ('Ziegel alt','a56450','74402f'))]
dach = [city_pantiles(*row,rib=.075,course=.05) for row in (('Dach rot','b75c3f','80372a'), ('Dach braun','8c4c3b','623529'), ('Dach hell','c07050','914a33'),
    ('Dach alt','9a5a48','6c3d2f'))]
city_bond(surface('Eternit','6f7276',.7,texture=('55585d',(1.2,1.4,2.1),.014)),course=.13)
surface('Kupfer','86b09c',.5,.2,('55806e',(3.1,3.3,1.4),.012))
surface('Gold','edbd5a',.3,.65)
surface('Eisen','2f3439',.45,.35)
surface('Stahl','aeb9b8',.42,.3,('929e9e',(2.2,2.4,.9),.008))
surface('Alu','c3cbce',.34,.5)
surface('Holz','8a5b3a',.6,texture=('5c3a24',(4.,4.,.6),.012))
surface('Tuch','fbf3e0',.7)
surface('Leuchte','ffe6b0',.3,glow=5.4)
surface('Lichtband','bfe4ff',.3,glow=2.1)
for name,tone,shade,warm,strong in (('Glas warm','6c8088','44575f','ffa047',1.15), ('Glas hell','82959a','56686f','ffbb68',1.8), ('Glas matt','5d6f78','3a4b54','ff9440',.55)):
    # Cool by day, with the light of the rooms after dark
    glas = surface(name,tone,.16,.3,(shade,(4.8,4.8,1.2),.001)).node_tree.nodes['Principled BSDF']
    glas.inputs['Emission Color'].default_value = color(warm)
    for frame,phase in moments:
        key(glas.inputs['Emission Strength'],'default_value',strong*dict(night=1.15,dusk=1.1,evening=.85,dawn=.8,day=.03)[phase],frame)


class Ort(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Ort) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def weich(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


def stufe(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- The Danube ---------------------------------------------------------------------------
# It comes in on the right (west), bends at the bridge and swings towards the viewer on the left.
WASSER, KAI = -1.25, -.62


def nah(x):
    """The left bank at Urfahr, a depth over x."""
    return .2-.86*weich(-x-9.4,1.6)-.24*weich(x-9.,2.5)


def fern(x):
    """The right bank below the old town."""
    return 17.6-.4*weich(-x-6.,2.)-.07*weich(x-7.,2.5)


class Weg:
    """A polyline by arc length with rounded corners. Offsets u are metres to its right."""
    def __init__(self, points, rund=3):
        for _ in range(rund):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]])
        self.p, self.s = [points[0]], [0.]
        for q in points[1:]:
            n = hypot(q[0]-self.p[-1][0],q[1]-self.p[-1][1])
            if n > 1e-4:
                self.p.append(q)
                self.s.append(self.s[-1]+n)
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(sum(t <= s for t in self.s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = heading(i)+(heading(i+1)-heading(i))*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    def station(self, d):
        """Arc length where the line first reaches a depth."""
        return next(s for (_,b),s in zip(self.p,self.s) if b >= d)


NORD, SUED = (9.7,nah(9.7)), (3.9,fern(3.9))
ACHSE = atan2(SUED[1]-NORD[1],SUED[0]-NORD[0])
ax, ay = cos(ACHSE), sin(ACHSE)


def achse(s, q=0.):
    """The place s metres beyond the southern bridgehead and q metres to the right (west) of the axis."""
    return SUED[0]+ax*s+ay*q, SUED[1]+ay*s-ax*q


town = bd.City('Linz',911,near=19.,far=98.,top=.4135,level=0.,turn=.3,shrink=.42,cell=(8.2,6.8),storey=.56,pitch=.38,haze=(.03,.42),paint=62.,start=5.)


def netz(name, xs, near, far, hoehe, m, steps):
    """A floor between two lines, each a depth over x."""
    n = len(xs)
    vs = [(x,near(x)+(far(x)-near(x))*t/steps) for t in range(steps+1) for x in xs]
    mesh(name,[xyz(x,d,hoehe(x,d)) for x,d in vs],[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(steps) for i in range(n-1)],m,True)


def wand(p, xs, edge, z0, z1, m, back=False):
    """A wall that follows an edge. It looks towards the viewer unless back is set."""
    for a,b in zip(xs,xs[1:]):
        v = [(a,edge(a),z0),(b,edge(b),z0),(b,edge(b),z1),(a,edge(a),z1)]
        p.face(v[::-1] if back else v,m)


group('10  •  Donau und Ufer')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .03
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f4a56'), color('4f8790')


def welle(x, d):
    t = sin(.7*x+.5*d)+.5*sin(.3*x-1.1*d)
    return WASSER+.016*cos(1.5*x-.7*d+t)+.008*sin(3.7*x+1.3*d+.6*t)+.005*sin(2.3*x-6.2*d)


netz('Donau',[-62.+.34*i for i in range(366)],lambda x: nah(x)-.5,lambda x: fern(x)+.3,welle,'Fjord',44)
grob = [-62.+1.*i for i in range(125)]
netz('Road bed',grob,lambda x: -92.,nah,lambda x,d: 0.,'Pflaster',22)
p = city_parts()
wand(p,grob,nah,WASSER-.4,0.,'Granit',True)
wand(p,grob,fern,WASSER-.3,KAI,'Granit')
wand(p,grob,lambda x: fern(x)+1.3,KAI-.1,0.,'Granit')
for a,b in zip(grob,grob[1:]):
    # Coping stones on both walls
    for off,z in ((-.05,KAI+.06),(1.25,.07)):
        (e,f), (g,h) = (fern(a)+off,fern(b)+off), (fern(a)+off+.32,fern(b)+off+.32)
        for v in ([(a,e,z),(b,f,z),(b,h,z),(a,g,z)],[(a,e,z-.13),(b,f,z-.13),(b,f,z),(a,e,z)],[(b,h,z-.13),(a,g,z-.13),(a,g,z),(b,h,z)]):
            p.face(v,'Granit hell')
p.draw('Ufermauern',0,0,0)
netz('Bank',grob,lambda x: fern(x)-.02,lambda x: fern(x)+1.5,lambda x,d: KAI,'Platten',2)
netz('Bank',grob,lambda x: fern(x)+1.28,lambda x: fern(x)+6.4,lambda x,d: -.03,'Platten',6)


group('11  •  Ars Electronica Center')


def huellenglas():
    """The outer glass skin: frosted and clear panes with a strip of LEDs down one edge of each."""
    mat = surface('Glashülle','d4e2de',.3)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    bs = nodes['Principled BSDF']
    klar, licht, ton, rau = (nodes.new('ShaderNode'+k) for k in ('Attribute','Attribute','MixRGB','MapRange'))
    klar.attribute_name, licht.attribute_name = 'Klar', 'Licht'
    link(klar.outputs['Fac'],ton.inputs[0])
    ton.inputs[1].default_value, ton.inputs[2].default_value = color('b6cac9'), color('46646f')
    link(ton.outputs[0],bs.inputs['Base Color'])
    link(klar.outputs['Fac'],rau.inputs[0])
    rau.inputs['To Min'].default_value, rau.inputs['To Max'].default_value = .34, .07
    link(rau.outputs[0],bs.inputs['Roughness'])
    link(licht.outputs['Color'],bs.inputs['Emission Color'])
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(night=1.5,dusk=1.7,evening=2.1,dawn=1.15,day=.14)[phase],frame)
    return mat


class Huelle:
    """A crystal of glass panes: a plan of corners that lean outwards, cut off by a sloping plane."""
    def __init__(self, x, d, turn):
        self.o = Ort(city_parts(),x,d,0.,turn)
        self.vs, self.fs, self.klar, self.licht = [], [], [], []
        self.r = Random(2009)

    def scheibe(self, ecken, klar, ton, power):
        """One pane. The LED strip runs up its left edge, the light fades across the glass."""
        (a,b,c,d) = ecken
        def quer(t):
            return tuple(p+(q-p)*t for p,q in zip(a,b)), tuple(p+(q-p)*t for p,q in zip(d,c))
        for (t0,k0),(t1,k1) in (((0.,2.4),(.13,1.5)),((.13,.8),(1.,.26))):
            (p,q),(u,v) = quer(t0), quer(t1)
            n = len(self.vs)
            self.vs.extend(xyz(*self.o.point(*w)) for w in (p,u,v,q))
            self.fs.append((n,n+1,n+2,n+3))
            self.klar.extend([klar]*4)
            self.licht.extend(tuple(power*k*i for i in ton)+(1.,) for k in (k0,k1,k1,k0))

    def mantel(self, unten, oben, z0, dach, farbe, breite=.31, zeile=.62, kern='253640'):
        """The panes around the plan. unten and oben are the corners at z=0 and z=6, dach(u, v) is the top."""
        def ort(i, t, z):
            j, k = (i+1)%len(unten), z/6.
            a = [unten[i][m]+(oben[i][m]-unten[i][m])*k for m in (0,1)]
            b = [unten[j][m]+(oben[j][m]-unten[j][m])*k for m in (0,1)]
            return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
        def krone(i, t):
            z = 4.
            for _ in range(5):
                z = dach(*ort(i,t,z))
            return z
        n = len(unten)
        mitte = [sum(p[m] for p in unten)/n for m in (0,1)]
        ringe = []
        for z in (z0,None):
            ring = []
            for i in range(n):
                h = krone(i,0.) if z is None else z
                u, v = ort(i,0.,h)
                L = hypot(u-mitte[0],v-mitte[1])
                ring.append((u-(u-mitte[0])*.05/L,v-(v-mitte[1])*.05/L,h-(.02 if z is None else 0.)))
            ringe.append(ring)
        rings(self.o,ringe,kern,False)
        self.o.face(ringe[0][::-1],'Alu')
        lauf = 0.
        for i in range(n):
            j = (i+1)%n
            L = hypot(unten[j][0]-unten[i][0],unten[j][1]-unten[i][1])
            m = max(1,round(L/breite))
            for k in range(m):
                t0, t1 = (k+.045)/m, (k+.955)/m
                h0, h1 = krone(i,t0), krone(i,t1)
                r = 0
                while (a := z0+r*zeile+.022) < max(h0,h1)-.1:
                    b = z0+(r+1)*zeile-.022
                    e = [(*ort(i,t0,a),a),(*ort(i,t1,a),a),(*ort(i,t1,min(b,h1)),max(a+.01,min(b,h1))),(*ort(i,t0,min(b,h0)),max(a+.01,min(b,h0)))]
                    klar = self.r.random()
                    klar = self.r.uniform(.75,1.) if klar < .3 else self.r.uniform(0.,.22)
                    ton, power = farbe(lauf+L*(k+.5)/m,a,self.r)
                    self.scheibe(e,klar,ton,power)
                    r += 1
            # Slim posts of aluminium at the corners and a rail along the cut edge
            a, b = krone(i,0.), krone(j,0.)
            self.o.tube((*ort(i,0.,z0),z0),(*ort(i,0.,a),a),.035,'Alu',n=6)
            self.o.tube((*ort(i,0.,a),a),(*ort(j,0.,b),b),.035,'Alu',n=6)
            lauf += L
        return ringe[1]

    def fertig(self, name):
        ob = mesh(name+' • Scheiben',self.vs,self.fs,self.glas)
        ob.data.attributes.new('Klar','FLOAT','POINT').data.foreach_set('value',self.klar)
        ob.data.attributes.new('Licht','FLOAT_COLOR','POINT').data.foreach_set('color',[c for v in self.licht for c in v])
        self.o.into.draw(name,0,0,0)


Huelle.glas = huellenglas()


def farbton(h, s=.86, v=1.):
    return tuple(c**2.2 for c in hsv_to_rgb(h%1.,s,v))


def lichtspiel(start, spanne, laenge):
    """A slow sweep of colour around the building, with single panes that flare up."""
    def farbe(s, z, r):
        h = start+spanne*s/laenge+.035*sin(1.15*z+.9*s)+r.uniform(-.012,.012)
        power = .62+.38*sin(.8*s-1.3*z)**2
        if r.random() < .07:
            return farbton(h,.45), 1.5*power
        return farbton(h), power*r.uniform(.72,1.1)
    return farbe


AEC = -.15, -4.3, .03
h = Huelle(*AEC)
o = h.o


def dach_haupt(u, v):
    return 5.05+.17*u+.06*v


def dach_labor(u, v):
    return 2.95-.46*(u+6.4)+.04*v


unten = [(-3.9,-3.1),(2.2,-3.5),(3.4,-2.4),(4.2,1.9),(3.2,3.1),(-3.7,2.8)]
oben = [(-3.95,-3.2),(2.3,-3.75),(3.85,-2.55),(4.75,2.),(3.3,3.2),(-3.7,2.9)]
krone = h.mantel(unten,oben,.74,dach_haupt,lichtspiel(.47,.44,8.2))
unten2 = [(-8.7,-2.5),(-6.7,-2.95),(-6.1,1.6),(-8.4,2.1)]
oben2 = [(-9.35,-2.6),(-6.7,-3.05),(-6.05,1.65),(-9.,2.2)]
krone2 = h.mantel(unten2,oben2,.5,dach_labor,lichtspiel(.86,.3,6.))
h.fertig('Ars Electronica Center')


leben = Random(1979)


def enger(ecken, k):
    """A plan drawn in towards its middle."""
    a, b = (sum(p[m] for p in ecken)/len(ecken) for m in (0,1))
    return [(a+(p[0]-a)*k,b+(p[1]-b)*k) for p in ecken]


def glasring(q, ecken, z0, z1, breite, glas, pfosten='Alu', kern='39434a'):
    """Glazing around a plan: panes between slim posts."""
    rings(q,[[(u,v,z) for u,v in enger(ecken,.985)] for z in (z0,z1)],kern,False)
    for (a,b),(c,d) in zip(ecken,ecken[1:]+ecken[:1]):
        n = max(1,round(hypot(c-a,d-b)/breite))
        for i in range(n):
            (e,f),(g,h) = ((a+(c-a)*(i+t)/n,b+(d-b)*(i+t)/n) for t in (.06,.94))
            q.face([(e,f,z0+.03),(g,h,z0+.03),(g,h,z1-.03),(e,f,z1-.03)],leben.choice(glas))
            q.tube((a+(c-a)*i/n,b+(d-b)*i/n,z0),(a+(c-a)*i/n,b+(d-b)*i/n,z1),.016,pfosten,n=4)


p = city_parts()
q = Ort(p,*AEC)
glasring(q,enger(unten,.84),0.,.76,.36,('Glas warm','Glas hell','Glas warm','Glas matt','Glas hell','cool'))
glasring(q,enger(unten2,.8),0.,.52,.36,('Glas warm','cool','Glas matt','Glas hell'))
q.face([(u,v,z-.2) for u,v,z in krone],'Kies')
q.face([(u,v,z-.16) for u,v,z in krone2],'Kies')


def auf(u, v, dach=dach_haupt, tief=.2):
    return dach(u,v)-tief


def dachstueck(u, v, w, l, h, m, dach=dach_haupt, tief=.2):
    """A slab that lies on the sloping roof."""
    e = [(u+a*w/2,v+b*l/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    rings(q,[[(a,b,auf(a,b,dach,tief)-.02) for a,b in e],[(a,b,auf(a,b,dach,tief)+h) for a,b in e]],m)


# On the roof: the Skyloft with its terrace, rows of solar panels, vents and rooflights
dachstueck(1.75,.55,3.4,3.7,.05,'Holzdeck')
loft = [(.75,.2),(2.75,.05),(2.95,1.75),(.75,1.95)]
glasring(q,loft,auf(.7,1.)-.05,6.05,.27,('Glas warm','Glas hell','Glas warm','Glas hell'))
rings(q,[[(u,v,6.05) for u,v in enger(loft,1.12)],[(u,v,6.13) for u,v in enger(loft,1.14)]],'Alu')
for i in range(4):
    for j in range(5):
        u, v = -3.1+.62*i, -2.2+.86*j
        e = [(u+a*.26,v+b*.3) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        rings(q,[[(a,b,auf(a,b)+.04) for a,b in e],[(a,b,auf(a,b)+.1+.12*(b > v)) for a,b in e]],'24395a')
for u,v,w,l,h,m in ((-.35,-2.1,.7,.5,.34,'zinc'),(-.35,1.9,.6,.8,.42,'Beton'),(-.4,-.6,.34,.34,.16,'opal'),(-.4,.3,.34,.34,.16,'opal'),(3.1,-1.9,.5,.5,.3,'zinc')):
    dachstueck(u,v,w,l,h,m)
for u,v,w,l,h,m in ((-8.,.9,.6,.5,.3,'zinc'),(-7.2,-.2,.4,.4,.14,'opal'),(-7.2,-1.2,.4,.4,.14,'opal'),(-8.1,-1.3,.7,.7,.1,'24395a'),(-8.1,-.4,.7,.7,.1,'24395a')):
    dachstueck(u,v,w,l,h,m,dach_labor,.16)
# The Maindeck between the two crystals, with steps down to the forecourt
q.block(-5.1,-.1,.22,2.5,5.4,.44,'Platten hell')
for i in range(5):
    q.block(-5.,-2.91-.22*i,.18-.036*i,2.9,.22,.36-.072*i,'Granit hell')
    q.block(-5.,-3.026-.22*i,.324-.072*i,2.8,.012,.024,'Lichtband')
for u in (-5.9,-4.3):
    q.block(u,.6,.56,.5,1.7,.16,'Holzdeck')
# Lines of light in the forecourt and round planters
for i in range(9):
    u = -9.2+2.05*i
    q.block(u,-4.95,-.012,.05,2.1,.03,'Lichtband')
for u,v in ((-10.4,-1.4),(5.9,-3.4),(6.4,-.4),(-7.6,-4.4),(2.9,-4.7)):
    lathe(q,u,v,[(-.02,.42),(.2,.42),(.2,.36),(.16,.36)],'Granit hell',14)
p.draw('Ars Electronica Center • Ausbau',0,0,0)


group('12  •  Nibelungenbrücke und Hauptstraße')
nx, nd = NORD
STRASSE = Weg([(24.4,-92.),(20.8,-66.),(17.7,-44.),(15.1,-27.),(12.95,-14.),(11.35,-6.),(nx-1.2*ax,nd-1.2*ay),NORD]+[achse(t) for t in (-16.,-8.,-2.,2.,8.,16.,25.)])
SN, SS = STRASSE.station(nd), STRASSE.station(SUED[1])
DECK, PFEILER = .46, (.29,.71)


def boden(x, d):
    """The ground on either side of the river."""
    return town.ground(x,d) if d > 10. else 0.


def fahrbahn(s, u=0.):
    """The level of the street: up a ramp, over the bridge and down to the Hauptplatz."""
    if s < SN:
        return DECK*stufe((s-SN+7.5)/7.5)
    if s < SS:
        return DECK+.42*sin(pi*(s-SN)/(SS-SN))
    return boden(*STRASSE.at(s)[:2])+DECK*(1-stufe((s-SS)/5.2))


def band(p, weg, s0, s1, quer, m, hoch=fahrbahn, schritt=.7):
    """A strip along a line. quer lists (offset, height) from left to right."""
    n = max(1,round((s1-s0)/schritt))
    rows = [[(*weg.at(s,u)[:2],hoch(s,u)+z) for u,z in quer] for s in (s0+(s1-s0)*i/n for i in range(n+1))]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(quer)-1):
            p.face([a[k],a[k+1],b[k+1],b[k]],m)


p = city_parts()
for s0,s1,rand in ((0.,SN-7.5,2.5),(SN-7.5,SN,2.3),(SN,SS,1.86),(SS,SS+5.2,2.2)):
    for u0,u1,m in ((-1.34,-.7,'Asphalt'),(-.7,.7,'Gleisbett'),(.7,1.34,'Asphalt')):
        band(p,STRASSE,s0,s1,[(u0,.03),(u1,.03)],m)
    for e in (-1,1):
        for quer,m in (([(1.34,.03),(1.34,.08)],'Granit hell'),([(1.34,.08),(rand,.08)],'Platten'),([(rand,.08),(rand,-.5)],'Granit'))[:2 if s0 == SN else 3]:
            band(p,STRASSE,s0,s1,quer if e > 0 else [(-u,z) for u,z in quer[::-1]],m)
for u in (-.47,-.23,.23,.47):
    band(p,STRASSE,0.,STRASSE.length,[(u-.02,.038),(u+.02,.038)],'4b4646')
for u in (-1.02,1.02):
    # Lane markings
    for i in range(int((SS-2)/1.6)):
        band(p,STRASSE,.4+1.6*i,1.1+1.6*i,[(u-.014,.037),(u+.014,.037)],'e9e4d8')
for s in (SN-9.6,SN-31.,SN-52.):
    for i in range(9):
        u = -1.24+i*2.48/8
        band(p,STRASSE,s,s+.8,[(u-.08,.041),(u+.08,.041)],'e9e4d8')
p.draw('Hauptstraße',0,0,0)


def traeger(t):
    """Depth of the steel girder: haunched over the piers."""
    return .3+.34*max(exp(-((t-a)/.085)**2) for a in PFEILER)


p = city_parts()
halt = [i/40 for i in range(41)]
for e in (-1,1):
    for t0,t1 in zip(halt,halt[1:]):
        s0, s1 = (SN+(SS-SN)*t for t in (t0,t1))
        def ecke(s, t, u, z):
            return (*STRASSE.at(s,u*e)[:2],fahrbahn(s)+z)
        a0, a1 = traeger(t0), traeger(t1)
        for f,m in (([(s0,t0,1.86,.08),(s1,t1,1.86,.08),(s1,t1,1.86,-.06),(s0,t0,1.86,-.06)],'Granit hell'),
                    ([(s0,t0,1.86,-.06),(s1,t1,1.86,-.06),(s1,t1,1.62,-.06),(s0,t0,1.62,-.06)],'Stahl'),
                    ([(s0,t0,1.62,-.06),(s1,t1,1.62,-.06),(s1,t1,1.62,-a1),(s0,t0,1.62,-a0)],'Stahl'),
                    ([(s0,t0,1.68,-a0),(s1,t1,1.68,-a1),(s1,t1,1.68,-a1-.045),(s0,t0,1.68,-a0-.045)],'Alu'),
                    ([(s0,t0,1.62,-a0),(s1,t1,1.62,-a1),(s1,t1,0.,-a1),(s0,t0,0.,-a0)],'Stahl')):
            v = [ecke(*k) for k in f]
            p.face(v[::-1] if e > 0 else v,m)
        x, d, h = STRASSE.at(s0,1.66*e)
        p.block(x,d,fahrbahn(s0)-.06-(a0-.06)/2,.05,.05,a0-.06,'Alu')
    for i in range(53):
        s = SN-.6+(SS-SN+1.2)*i/52
        x, d, _ = STRASSE.at(s,1.8*e)
        p.vertical(x,d,fahrbahn(s)+.08,fahrbahn(s)+.38,.012,'Eisen',n=4)
    for z,r in ((.38,.02),(.24,.009),(.15,.009)):
        for i in range(26):
            s, q = (SN-.6+(SS-SN+1.2)*k/26 for k in (i,i+1))
            p.tube((*STRASSE.at(s,1.8*e)[:2],fahrbahn(s)+z),(*STRASSE.at(q,1.8*e)[:2],fahrbahn(q)+z),r,'Eisen',n=4)
for t in PFEILER:
    # Piers of granite with rounded cutwaters
    s = SN+(SS-SN)*t
    x, d, h = STRASSE.at(s)
    q = Ort(p,x,d,0.,h)
    top = fahrbahn(s)-traeger(t)-.04
    umriss = [(a*.38,b*1.7) for a,b in ((-1,-1),(-.72,-1.16),(0,-1.24),(.72,-1.16),(1,-1),(1,1),(.72,1.16),(0,1.24),(-.72,1.16),(-1,1))]
    rings(q,[[(u*k,v*(.97+.03*k),z) for u,v in umriss] for z,k in ((WASSER-.5,1.18),(WASSER+.24,1.12),(WASSER+.3,1.),(top-.12,.92),(top-.12,1.1),(top,1.1))],'Granit')
for s,k in ((SN,-1),(SS,1)):
    # Abutments with a lodge of granite on either side
    x, d, h = STRASSE.at(s+.7*k)
    q = Ort(p,x,d,0.,h)
    q.block(0,0,(WASSER-.5+fahrbahn(s)-.1)/2,1.5,3.5,fahrbahn(s)-.1-WASSER+.5,'Granit')
    for e in (-1,1):
        q.block(0,2.14*e,(DECK-1.6)/2+.3,1.5,.62,DECK+1.6+.55,'Granit')
        q.block(0,2.14*e,DECK+.64,1.62,.74,.09,'Granit hell')
p.draw('Nibelungenbrücke',0,0,0)


def bim(name, s, u, streifen='c8322c', module=(1.12,.84,1.3,.84,1.12)):
    """A low-floor tram, bent along the rails."""
    b = city_parts()
    def schnitt(s, w, low, high):
        z = fahrbahn(s)+.045
        (a,c,_),(e,f,_) = STRASSE.at(s,u-w),STRASSE.at(s,u+w)
        return (a,c,z+low),(e,f,z+low),(e,f,z+high),(a,c,z+high)
    for i,length in enumerate(module):
        bug, heck = i == 0, i == len(module)-1
        halt = [(s,.15 if bug else .225,.13 if bug else 0.),(s+.09,.205 if bug else .225,.05 if bug else 0.),(s+.22,.225,0.)]
        halt += [(s+length-.22,.225,0.),(s+length-.09,.205 if heck else .225,.05 if heck else 0.),(s+length,.15 if heck else .225,.13 if heck else 0.)]
        for low,high,finish,wide in ((.05,.13,'4a5258',-.012),(.13,.27,'eef0ee',0.),(.27,.31,streifen,.002),(.31,.52,'Glas hell',-.006),(.52,.61,'eef0ee',0.),(.61,.67,'b9c0c2',-.04)):
            rows = [schnitt(q,w+wide,low if low < .5 else low-drop*.4,high if high < .5 else high-drop*.6) for q,w,drop in halt]
            for r,q in zip(rows,rows[1:]):
                for k in range(4):
                    b.face([r[k],r[(k+1)%4],q[(k+1)%4],q[k]][::-1],finish)
            b.face(rows[0],finish)
            b.face(rows[-1][::-1],finish)
        n = round((length-.3)/.26)
        for j in range(n+1):
            for w in (-.222,.222):
                q = s+.15+(length-.3)*j/n
                x, d, h = STRASSE.at(q,u+w)
                b.vertical(x,d,fahrbahn(q)+.35,fahrbahn(q)+.575,.016,'eef0ee',n=4)
        if i%2 == 0:
            x, d, h = STRASSE.at(s+length/2,u)
            Ort(b,x,d,fahrbahn(s)+.76,h).block(0,0,0,.6,.22,.07,'929a9d')
        s += length+.035
    b.draw(name,0,0,0)


bim('Straßenbahn 1',SN+4.2,-.35)
bim('Straßenbahn 3',SN-34.,.35)


group('13  •  Hauptplatz und Brückenkopf')
glaeser = ('cool','cool','smoke','cool','Glas matt','smoke','cool','Glas warm','cool','Glas hell','cool')
putze = ('Putz gelb','Putz creme','Putz weiß','Putz rosa','Putz grün','Putz creme','Putz grau','Putz blau','Putz ocker','Putz lachs','Putz weiß','Putz gelb')


def tafel(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def fenster(f, u, y, z, w, h, trim, detail=1):
    """A window in the wall v = y, in a frame of stucco."""
    k = .16*w
    tafel(f,u,y-.012,z-k,w+2*k,h+2*k,trim)
    tafel(f,u,y-.022,z,w,h,leben.choice(glaeser))
    if detail > 1:
        f.block(u,y-.035,z-k,w+3.4*k,.07,.7*k,trim)
        f.block(u,y-.035,z+h+k,w+3*k,.07,.6*k,trim)
        f.block(u,y-.026,z+h/2,.022,.012,h,'Stuck')
        f.block(u,y-.026,z+.66*h,w,.006,.022,'Stuck')


def gaube(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.42*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    tafel(q,u,v-.012,z+.14*f,.62*w,.78*f,leben.choice(glaeser))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.05,z+crest+.02)],roof)
    q.face([(u,v-.05,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],roof)


def schlot(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.4,z1-z0,leben.choice(('Putz grau','Putz creme','Ziegel alt','Putz weiß')))
    q.block(u,v,z1,w*1.35,w*1.7,.05,'Beton')


def satteldach(q, w, l, h, rise, m, wall, trim, over=.1, verge=.05):
    """A gabled roof, ridge along u, over a body w x l with its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def walmdach(q, w, l, h, rise, m, over=.09):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, g = (max(.03,a-.8*b),.01) if a >= b else (.01,max(.03,b-.8*a))
    base = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],[(u*e,v*g,h+rise) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],m)


def haus(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='sattel', rise=None, *, bays=None, shop=False, dormers=0,
         stacks=1, detail=1, trim='Stuck', bogen=False):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v.

    style blende hides the roof behind a moulded parapet, as on the old squares of Upper Austria.
    """
    q = Ort(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.74*s)))
    sicht = cos(turn), -sin(turn), -cos(turn), sin(turn)
    q.block(0,0,h/2-.2,w,l,h+.4,wall)
    for side,facing in enumerate(sicht):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w*.75)) if side%2 else bays
        f, t = Ort(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.06*s,span-.012,.05,.2*s,'Granit')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and side == 0 and bogen:
                    arch(f,u,-out-.012,.02,.74*t,.84*s,.36*t,trim,8)
                    arch(f,u,-out-.022,.02,.6*t,.77*s,.3*t,leben.choice(('Glas warm','Glas hell','smoke','cool')),8)
                elif j == 0 and side == 0 and shop:
                    tafel(f,u,-out-.012,.02,.84*t,.8*s,trim)
                    tafel(f,u,-out-.022,.06*s,.74*t,.66*s,leben.choice(('Glas warm','Glas hell','cool','Glas warm','smoke')))
                elif j == 0 and side == 0 and i == bays//2:
                    arch(f,u,-out-.012,0.,min(.62*t,.5*s),.84*s,.24*s,trim,6)
                    arch(f,u,-out-.022,0.,min(.46*t,.38*s),.76*s,.18*s,'Holz',6)
                else:
                    fenster(f,u,-out,(j+.27)*s,min(.42*t,.36*s),(.5 if j < floors-1 or floors < 3 else .4)*s,trim,detail if side == 0 else 1)
        if shop and side == 0 and not bogen and leben.random() < .55:
            c, e, y = span*.46, .3, .88*s
            m = leben.choice(('Tuch','Tuch','a8443a','3f6b52','c9a45c'))
            f.add([(-c,-out-.01,y),(c,-out-.01,y),(c,-out-e,y-.13),(-c,-out-e,y-.13),(c,-out-e,y-.19),(-c,-out-e,y-.19)],[(3,2,1,0),(5,4,2,3),(0,1,4,5)],m)
        if floors > 1:
            f.block(0,-out,s*.98,span-.012,.09,.05,trim)
    q.block(0,0,h-.041,w+.014,l+.1,.09,trim)      # ends just above the wall, never level with it
    rise = rise or .34*l
    if style == 'blende':
        g = h+.42*s
        q.block(0,-b+.06,(h+g)/2,w-.01,.12,g-h,wall)
        q.block(0,-b+.05,g,w+.012,.2,.06,trim)
        if leben.random() < .55:
            # A curved gable crowns the parapet
            r = .3*w
            polygon(q,[(-r,g),(r,g),(.72*r,g+.24*s),(.36*r,g+.46*s),(0,g+.54*s),(-.36*r,g+.46*s),(-.72*r,g+.24*s)],-b+.02,.1,wall)
            fenster(q,0,-b+.02,g+.06*s,.2*s,.24*s,trim)
        satteldach(q,w-.1,l-.24,h,.6*rise,roof,wall,trim,0.,.03)
        stacks = max(1,stacks)
    elif style == 'giebel':
        g = Ort(q,0,0,0,pi/2)
        satteldach(g,l,w,h,rise,roof,wall,trim)
        f = Ort(q,0,0,0,0. if cos(turn) > 0 else pi)
        for u in ((-.17*w,.17*w) if w > 1.7 else (0,)):
            fenster(f,u,-b,h+.12*rise,.24*s,.38*s,trim,detail)
    elif style == 'mansard':
        knee, inset = h+.6*rise, .2*b
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.04,.1),(h+.02,.09),(knee,-inset))]
                +[[(u*max(.03,a-.8*b),v*.01,h+rise) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
        for side,facing in enumerate(sicht):
            if facing < .2:
                continue
            f, (span,out) = Ort(q,0,0,0,side*pi/2), (l,a) if side%2 else (w,b)
            m = max(1,round(.7*(span*bays/w)))
            for i in range(m):
                u, g = ((i+.5)/m-.5)*(span-.2), min(.34,.5*span/m)
                f.block(u,-out+.5*inset,h+.31*rise,g,1.3*inset,.42*rise,trim)
                f.block(u,-out+.5*inset,h+.54*rise,g+.08,1.5*inset,.05,roof)
                tafel(f,u,-out-.16*inset,h+.15*rise,.62*g,.33*rise,leben.choice(glaeser))
    elif style == 'walm':
        walmdach(q,w,l,h,rise,roof)
    else:
        satteldach(q,w,l,h,rise,roof,wall,trim)
        for side in (1,3):
            if sicht[side] > .08 and rise > .7:
                fenster(Ort(q,0,0,0,side*pi/2),0,-a,h+.18*rise,.24*s,.38*s,trim,1)
    if style in ('sattel','walm') and dormers:
        room = w*.86 if style == 'sattel' else max(.6*s,w-1.5*b)
        dormers = max(1,min(dormers,int(room/(.62*s))))
        for i in range(dormers):
            for g,facing in ((q,sicht[0]),(Ort(q,0,0,0,pi),sicht[2])):
                if facing > .2:
                    gaube(g,((i+.5)/dormers-.5)*room,b,h,2*rise/l,.22,.44*s,.4*s,trim if roof == 'Eternit' else wall,roof)
    for i in range(stacks):
        u = (.24 if (i+floors)%2 else -.24)*w if style == 'giebel' else (.3 if i else -.32)*w*leben.uniform(.75,1.1)
        v = leben.uniform(.06,.24)*l
        schlot(q,u,v,h,h+rise*(.72 if style == 'blende' else 1.)+leben.uniform(.02,.2)*s,.15)


def reihe(name, seed, line, t0=0., t1=99., *, w=(1.5,2.3), l=(2.,2.5), floors=(3,4), storey=.52, detail=1, shop=0., bogen=0., gaps=0.,
          styles=('sattel','blende','blende','walm','giebel'), roofs=ziegel, back=0., breite=30., steil=.34):
    """Terraced houses along a polyline. The fronts look to the right of the walking direction."""
    r, p = Random(seed), city_parts()
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(line,line[1:])]
    def point(t):
        for i,(a,b,L) in enumerate(legs):
            if t <= L or i == len(legs)-1:
                return a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L, atan2(b[1]-a[1],b[0]-a[0])
            t -= L
    t, last, t1 = t0, (None,None), min(t1,sum(L for *_,L in legs))
    while t < t1-.6*w[0]:
        k, m, n = r.uniform(*w), r.uniform(*l), r.choice(floors)
        if t+k > t1-.7*w[0]:
            k = t1-t
        x, d, a = point(t+k/2)
        t += k+(r.uniform(.8,1.5) if r.random() < gaps else 0.)
        o = m/2+back+r.uniform(0.,.06)
        x, d = x-o*sin(a), d+o*cos(a)
        if abs(x) > breite or not plots.fits(x,d,.84*k,.84*m,a):
            continue
        plots.reserve(x,d,k,m,a,fixed=True)
        if d > 10.:
            town.reserve(x,d,k+.1,m+.1,a)
        last = r.choice([q for q in putze if q != last[0]]), r.choice([q for q in roofs if q != last[1]] or roofs)
        c, s = cos(a), sin(a)
        z = min(boden(x+c*u*k/2-s*v*m/2,d+s*u*k/2+c*v*m/2) for u in (-1,1) for v in (-1,1))
        style = r.choice(styles)
        haus(p,x,d,z,k,m,n*storey*r.uniform(.95,1.08),n,*last,a,style,(k*.52 if style == 'giebel' else m*steil)*r.uniform(.92,1.1),
             shop=r.random() < shop,bogen=r.random() < bogen,detail=detail,dormers=r.choice((0,0,1,2,3)),stacks=r.choice((1,1,2)))
    if p.vs:
        p.draw(name,0,0,0)


town.hill(12.9,27.4,5.7,2.3,4.6)
QUER = ACHSE-pi/2                        # turn of everything that looks down the square to the river
ENDE = 21.4
# The two bridgehead houses with their arcades
p = city_parts()
for e in (-1,1):
    x, d = achse(5.2,4.65*e)
    haus(p,x,d,0.,4.6,2.9,1.82,4,'Putz creme','Dach rot',QUER,'walm',.86,bays=10,bogen=True,dormers=4,stacks=2,trim='Granit hell')
    plots.reserve(x,d,4.6,2.9,QUER,fixed=True)
    town.reserve(x,d,5.,3.4,QUER)
p.draw('Brückenkopfgebäude',0,0,0)
town.reserve(*achse(12.4,0.),6.7,17.6,QUER)
town.reserve(*achse(1.,0.),4.2,5.,QUER)
rand = 3.3
reihe('Hauptplatz West',4,[achse(ENDE,rand),achse(6.7,rand)],w=(1.5,2.2),l=(2.2,2.6),floors=(4,4,3,4),storey=.5,shop=.5,bogen=.5,
    styles=('blende','blende','blende','walm','sattel'),roofs=dach)
reihe('Hauptplatz Ost',9,[achse(6.7,-rand),achse(ENDE-1.4,-rand)],w=(1.5,2.2),l=(2.2,2.6),floors=(3,),storey=.5,styles=('sattel','walm','sattel','sattel'),roofs=dach)
reihe('Hauptplatz Süd',5,[achse(ENDE,.95),achse(ENDE,3.4)],w=(1.2,1.25),l=(2.,2.3),floors=(4,),storey=.5,shop=1.,styles=('blende',),roofs=dach)
reihe('Hauptplatz Süd links',11,[achse(ENDE,-3.4),achse(ENDE,-.95)],w=(1.2,1.25),l=(2.,2.3),floors=(3,4),storey=.5,shop=1.,styles=('blende','giebel'),roofs=dach)


def platz(name, s0, s1, q0, q1, m, lift):
    """A field of paving on the axis, laid over the falling ground."""
    n = max(1,round((s1-s0)/1.2))
    vs = [achse(s0+(s1-s0)*i/n,q) for i in range(n+1) for q in (q0,q1)]
    mesh(name,[xyz(x,d,boden(x,d)+lift) for x,d in vs],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m,True)


platz('Road bed',5.,ENDE,-rand-.1,-1.38,'Platten hell',.05)
platz('Road bed',5.,ENDE,1.38,rand+.1,'Platten hell',.05)
platz('Road bed',5.,ENDE,-1.4,1.4,'Pflaster',.02)


def saeule(p, x, d):
    """The Trinity Column: a pillar of clouds in white marble below a gilded sunburst."""
    q = Ort(p,x,d,boden(x,d)+.04,QUER)
    for i in range(3):
        lathe(q,0,0,[(.07*i,.98-.14*i),(.07*i+.07,.98-.14*i)],'Granit hell',8,pi/8)
    for i in range(16):
        a = tau*(i+.5)/16
        q.vertical(.62*cos(a),.62*sin(a),.21,.38,.035,'Marmor',n=5)
    lathe(q,0,0,[(.38,.67),(.42,.67)],'Marmor',16)
    lathe(q,0,0,[(.21,.4),(.34,.36),(.62,.33),(.68,.4),(.76,.4),(.8,.28)],'Marmor',6)
    for i in range(3):
        a = tau*i/3-pi/2
        q.vertical(.42*cos(a),.42*sin(a),.68,1.06,.09,'Marmor',.05,n=6)
        q.vertical(.42*cos(a),.42*sin(a),1.04,1.15,.05,'Marmor',n=6)
    schaft = [(.8,.2)]
    for i in range(9):
        z, r = .86+.21*i, .17-.007*i
        schaft += [(z,r*.8),(z+.07,r*1.22),(z+.14,r*1.1)]
    lathe(q,0,0,schaft+[(2.78,.09)],'Marmor',10)
    for i in range(14):
        a, z = 2.4*i, .98+.13*i
        q.vertical(.16*cos(a),.16*sin(a),z-.05,z+.07,.055,'Marmor',.02,n=5)
    lathe(q,0,0,[(2.76,.12),(2.84,.17),(2.92,.12)],'Gold',10)
    for i in range(16):
        a, r = tau*i/16, .42 if i%2 else .3
        q.add([(.09*cos(a+.2),-.02,3.1+.09*sin(a+.2)),(r*cos(a),-.02,3.1+r*sin(a)),(.09*cos(a-.2),-.02,3.1+.09*sin(a-.2)),
               (.09*cos(a+.2),.02,3.1+.09*sin(a+.2)),(r*cos(a),.02,3.1+r*sin(a)),(.09*cos(a-.2),.02,3.1+.09*sin(a-.2))],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4)],'Gold')
    lathe(q,0,0,[(2.96,.03),(3.02,.12),(3.1,.15),(3.18,.12),(3.24,.03)],'Gold',10)


def schirm(p, x, y, z, r=.36, h=.66, m='Tuch'):
    p.vertical(x,y,z,z+h,.016,'Eisen',n=4)
    lathe(p,x,y,[(z+h-.17,r),(z+h-.13,r),(z+h,.03)],m,8,pi/8,caps=False)


SAEULE = achse(10.6,2.02)
p = city_parts()
for i in range(11):
    # The guest gardens along the arcades
    for q,m in ((2.76,'Tuch'),(1.96,'Tuch'),(-2.5,'c8322c')):
        if leben.random() < .6:
            x, d = achse(7.8+1.2*i+leben.uniform(-.1,.1),q)
            if hypot(x-SAEULE[0],d-SAEULE[1]) > 1.35:
                schirm(p,x,d,boden(x,d)+.05,m=m)
p.draw('Gastgärten',0,0,0)
p = city_parts()
saeule(p,*SAEULE)
p.draw('Dreifaltigkeitssäule',0,0,0)
# The octagonal tower of the old town hall
x, d = achse(10.4,-3.9)
town.put(bd.tower(4.3,.86,wall='white',trim='stone',head='helm',cap='copper',sides=8,share=.66),x,d,QUER,name='Altes Rathaus',haze=.03,flood=.3)


group('14  •  Donaulände, Lentos und Brucknerhaus')
netz('Continuous park • Donaulände',[-60.+1.*i for i in range(58)],lambda x: fern(x)+2.5,lambda x: fern(x)+9.,lambda x,d: .02,'Rasen',4)
netz('Road bed',grob,lambda x: fern(x)+1.75,lambda x: fern(x)+2.5,lambda x,d: .012,'Asphalt',1)


def lichtblau(s, z, r):
    """The lettering glass of the Lentos, lit in one calm blue."""
    h = .59+.035*sin(.33*s+.5)+r.uniform(-.006,.006)
    return farbton(h,.84), .8+.2*sin(.6*s+z)


LENTOS = -10.6, fern(-10.6)+4.3
x, d = LENTOS
drehung = atan2(fern(x+3)-fern(x-3),6.)
h = Huelle(x,d,drehung)
kasten = [(-4.7,-1.),(4.7,-1.),(4.7,1.),(-4.7,1.)]
h.mantel(kasten,kasten,.78,lambda u,v: 2.05,lichtblau,.32,.42)
h.fertig('Lentos')
p = city_parts()
q = Ort(p,x,d,0.,drehung)
for u0,u1 in ((-4.6,-1.6),(1.7,4.6)):
    glasring(q,[(u0,-.9),(u1,-.9),(u1,.9),(u0,.9)],0.,.8,.24,('smoke','cool','Glas matt','Glas warm','smoke'),'Stahl')
q.block(0,0,1.99,9.2,1.86,.04,'Kies')
for u,w in ((-3.2,1.1),(-.6,1.7),(2.4,1.3)):
    q.block(u,.2,2.1,w,.8,.2,'zinc')
q.block(.05,-.4,.02,3.4,2.6,.05,'Platten hell')
p.draw('Lentos • Ausbau',0,0,0)
town.reserve(x,d,10.2,3.2,drehung)
plots.reserve(x,d,9.8,2.6,drehung,fixed=True)

BRUCKNER = -25.2, fern(-25.2)+5.6
x, d = BRUCKNER
drehung = atan2(fern(x+3)-fern(x-3),6.)
p = city_parts()
q = Ort(p,x,d,0.,drehung)
rund = [(3.7*cos(a),2.9*sin(a)) for a in (tau*i/36 for i in range(36))]
glasring(q,rund,.1,1.36,.29,('Glas matt','Glas warm','cool','Glas warm','Glas hell','Glas matt'),'iron')
for z0,z1,k,m in ((0.,.12,1.12,'Granit hell'),(1.34,1.56,1.06,'Alu'),(1.55,1.6,.98,'Kies')):
    rings(q,[[(u,v,z0) for u,v in enger(rund,k)],[(u,v,z1) for u,v in enger(rund,k)]],m)
rings(q,[[(u,v+.5,1.58) for u,v in enger(rund,.62)],[(u,v+.5,2.34) for u,v in enger(rund,.62)]],'Stahl')
rings(q,[[(u,v+.5,2.32) for u,v in enger(rund,.65)],[(u,v+.5,2.42) for u,v in enger(rund,.65)]],'zinc')
p.draw('Brucknerhaus',0,0,0)
town.reserve(x,d,8.6,7.2,drehung)
plots.reserve(x,d,8.2,6.6,drehung,fixed=True)


group('15  •  Schloss und Kirchen')


def schloss(p, x, d, turn):
    """The castle above the Danube: a long Renaissance block, its cross wing and the new wing of steel and glass."""
    q = Ort(p,x,d,boden(x,d),turn)
    # Bastions of quarry stone below the walls
    for u,v,w,l,z in ((-.4,-1.9,7.8,1.1,-.02),(4.3,-1.5,2.2,1.8,-.12)):
        frieze(q,u,v,[(-1.9,w+.5,l+.5),(z-.06,w,l)],'Sandstein')
        q.block(u,v,z,w+.1,l+.1,.12,'Granit hell')
    for w,l,u,v,h,rise,bays,rows in ((6.,1.7,-.5,.1,2.05,.86,14,4),(1.6,3.,-2.6,1.9,2.05,.7,4,4),(1.7,3.,1.55,1.9,2.05,.7,4,4)):
        g = Ort(q,u,v)
        g.block(0,0,h/2-.4,w,l,h+.8,'Putz creme')
        g.block(0,0,h-.03,w+.1,l+.1,.08,'Stuck')
        walmdach(g,w,l,h,rise,'Dach braun')
        for side in (0,3):
            f = Ort(g,0,0,0,side*pi/2)
            span, out = (w,l/2) if side == 0 else (l,w/2)
            n = bays if side == 0 else max(3,round(span/.42))
            for j in range(rows):
                for i in range(n):
                    fenster(f,((i+.5)/n-.5)*span,-out,.16+.48*j,.12,.23 if j < rows-1 else .15,'Stuck')
        for i in range(max(2,round(w/1.3))):
            schlot(g,((i+.5)/max(2,round(w/1.3))-.5)*w*.7,.1,h,h+rise+.12,.13)
    # Clock turret on the ridge
    q.block(-.5,.1,3.05,.42,.42,.7,'Putz weiß')
    tafel(q,-.5,-.125,3.06,.2,.2,'Stuck')
    lathe(q,-.5,.1,[(3.4,.33),(3.48,.35),(3.56,.22),(3.68,.27),(3.8,.12),(3.92,.05),(4.2,.01)],'Kupfer',8,pi/8)
    # The south wing of 2009, brought round to the right where the viewer can see it
    g = Ort(q,4.35,.3)
    glasring(g,[(-1.75,-.8),(1.75,-.8),(1.75,.8),(-1.75,.8)],.0,1.26,.29,('cool','Glas warm','cool','Glas matt','Glas hell','cool'),'Stahl')
    g.block(0,0,1.32,3.7,1.8,.12,'Stahl')
    g.block(.2,.1,1.42,2.6,1.1,.1,'zinc')
    for i in range(6):
        a, b = -1.75+3.5*i/6, -1.75+3.5*(i+1)/6
        g.tube((a,-.83,0. if i%2 else 1.26),(b,-.83,1.26 if i%2 else 0.),.024,'Stahl',n=4)


p = city_parts()
SCHLOSS = 11.8, 26.6
schloss(p,*SCHLOSS,.1)
p.draw('Linzer Schloss',0,0,0)
town.reserve(SCHLOSS[0]+1.,SCHLOSS[1],11.,6.4,.1)
plots.reserve(SCHLOSS[0]+1.,SCHLOSS[1],10.,5.,.1,fixed=True)


def spitze(x, d, top):
    """The height that brings a tip at (x, d) to a line of the frame."""
    return lens.at(0.,top,d)[1]-boden(x,d)


for name,u,t0,t1,turn,art in (
        ('Alter Dom',-5.1,.4405,.361,.36,dict(spires=2,wall='Putz gelb',trim='Stuck',head='onion',nave=.74,slim=1.15)),
        ('Stadtpfarrkirche',-8.1,.449,.356,.5,dict(spires=1,wall='Putz weiß',trim='Stuck',head='helm',roof='Dach alt',nave=.7,slim=1.1)),
        ('Mariendom',4.15,.4285,.3425,.62,dict(spires=1,wall='sandstone',head='needle',roof='slate',cap='Sandstein',nave=.95,crossing='turret',slim=1.12)),
        ('Landhaus',1.7,.436,.398,.3,None), ('Ursulinen',-2.3,.4325,.4,.3,dict(spires=2,wall='Putz creme',trim='Stuck',head='onion',nave=.7)),
        ('Karmeliten',.2,.4305,.4035,.4,dict(spires=1,wall='Putz rosa',trim='Stuck',head='onion',nave=.8)),
        ('Martinskirche',15.2,.4345,.41,.5,dict(spires=1,wall='Putz weiß',head='pyramid',nave=.8)),
        ('Herz-Jesu-Kirche',-12.3,.4275,.382,.4,dict(spires=1,wall='Putz creme',head='onion',nave=.8))):
    x, d = town.spot(u,t0)
    h = spitze(x,d,t1)
    b = bd.church(h,**art) if art else bd.tower(h,.2*h,wall='white',trim='stone',head='onion',cap='copper',sides=8,share=.6)
    town.put(b,x,d,turn,name=name,flood=.5 if name in ('Alter Dom','Mariendom','Stadtpfarrkirche') else .25)


group('16  •  Stadt, Traunebene und Alpen')
reihe('Donaulände rechts',21,[(x,fern(x)+2.7) for x in (9.6,19.,30.)],
      w=(1.5,2.3),l=(1.7,2.1),floors=(2,2,3),storey=.5,styles=('sattel','walm','sattel','giebel'),gaps=.16,roofs=dach)
reihe('Donaulände links',22,[(x,fern(x)+v) for x,v in ((-19.5,9.4),(-9.,8.2),(-4.6,7.6))],
      w=(1.6,2.4),l=(2.,2.3),floors=(3,4,3),storey=.5,styles=('sattel','walm','blende','mansard'),roofs=dach)
for u,t,h,w,style,crown in ((-.9,.4205,3.1,.95,'glass','slope'),(.75,.4195,2.7,.8,'ribbon','flat'),(-3.6,.4215,2.3,1.,'fins','flat'),
        (-15.6,.4275,2.2,.9,'slab','flat'),(-21.2,.442,2.6,.85,'ribbon','flat'),(3.2,.4205,2.1,.8,'stone','flat')):
    # Terminal Tower, Power Tower and Wissensturm by the station, the hotel beside the Brucknerhaus
    x, d = town.spot(u,t)
    town.put(bd.skyscraper(h,w,style=style,crown=crown),x,d,.35)
x, d = town.spot(17.4,.4205)
town.put(bd.stadium(4.6,3.6,.9),x,d,.2,name='Stadion auf der Gugl')
# The steelworks: furnaces, long halls and stacks with their steam
for u,t,h,dampf in ((-13.3,.4195,3.3,3.4),(-14.7,.4185,4.3,4.2),(-16.2,.4192,3.6,0.),(-17.8,.418,3.,3.2),(-19.6,.4188,3.7,3.8)):
    x, d = town.spot(u,t)
    town.put(bd.chimney(h,steam=dampf),x,d,0.)
for u,t,h in ((-15.5,.4182,2.5),(-18.6,.4184,2.7),(-12.4,.4188,2.1)):
    # Blast furnaces: a dark shaft in a frame, with its inclined hoist and hot stoves
    x, d = town.spot(u,t)
    b = city_parts()
    lathe(b,0,0,[(0,.42),(.5*h,.46),(.8*h,.24),(h,.2)],'5b4a42',10)
    for a in (-.62,.62):
        for c in (-.5,.5):
            b.tube((a,c,0),(a*.7,c*.7,.94*h),.05,'6d5a4e',n=4)
    for i in range(4):
        b.block(0,0,h*(.2+.22*i),1.3-.12*i,1.05-.1*i,.05,'7a6a5e')
    b.tube((-2.2,-.3,0),(-.1,-.3,h),.1,'6d5a4e',n=4)
    for i in range(3):
        lathe(b,.95+.46*i,.1,[(0,.18),(.62*h,.18),(.72*h,.05)],'8b8178',8)
    town.put(b,x,d,.2)
for u,t,w in ((-13.9,.4207,5.),(-17.1,.4203,6.2),(-20.6,.4212,5.6)):
    x, d = town.spot(u,t)
    town.put(bd.hall(1.7,w,.8,naves=3,wall='b7b0a6',roof='7e8a90'),x,d,1.45)


def stadt(x, d):
    """Where the kit may build: behind the quay, clear of the park and the castle's slope."""
    return d > fern(x)+(8.6 if x < -4. else 4.4 if x > 8. else 3.6)


town.fill(('old','quarter','quarter','villas'),where=stadt,fit=True,lamps=3,walls=('f0dcb8','e9cfa2','e8c4a6','f2ebdc','d9b79a','d6d0c2','cfd6cc'),
          roofs=('a65a41','8c4c3a','b36a4c','7b5346','6f6d70'),floors=(3,3,4),parks=.09,leafy=1.3,trees=('4d6638','6b8245','3c5736','7f8f4d'))
town.stats()
bd.plain('Traunebene',77,near=99.,far=150.,level=town.base(99.)-.05,top=.4045,haze=(.2,.4),shrink=.46,cell=(15.,8.5),paint=60.)
gipfel = [(-34.,.32),(-27.,.42),(-22.,.36),(-17.5,.62),(-14.,.5),(-10.6,.78),(-8.6,1.1),(-6.9,1.62),(-6.1,1.9),(-5.2,1.42),(-3.6,1.2),(-2.4,1.66),(-1.5,2.02),(-.6,1.5),
          (.2,1.72),(1.1,1.62),(1.9,1.9),(2.6,2.12),(3.5,1.72),(4.6,1.58),(5.6,1.9),(6.5,1.7),(7.,2.26),(7.35,1.94),(7.9,2.42),(8.7,2.12),(9.7,1.96),(10.8,1.5),
          (12.4,1.12),(14.2,.92),(15.5,1.42),(16.3,1.86),(17.1,1.96),(17.5,1.2),(18.2,.86),(20.4,.6),(23.,.74),(27.,.5),(34.,.4)]
bd.mountains('Alpen',gipfel,196.,.4065,haze=.29,sky=.14,rugged=.9,snow=1.4,rock=('807d8c','585a70'),treeline=.3,mist=.2,seed=12,detail=1.15)
bd.hills('Voralpen',[(-34.,.3),(-25.,.42),(-18.,.34),(-11.,.52),(-5.,.44),(1.,.62),(6.,.5),(11.,.74),(15.,.6),(20.,.9),(25.,1.15),(34.,1.1)],180.,.4075,haze=.31,seed=5,detail=.7)
bd.hills('Freinberg',[(-34.,0.),(9.,0.),(12.,.16),(15.,.6),(18.,1.02),(21.,1.5),(24.,1.8),(34.,2.2)],150.,.4115,haze=.17,seed=8,detail=.7,woods=('3b5a3c','6c8446'))


group('17  •  Schiffe')


def rumpf(q, L, b, z, m, spitz=.3):
    """A hull in two rings: the bow points along u."""
    plan = [(-.5,-.7),(-.47,-1.),(.5-spitz,-1.),(.44,-.5),(.5,0.),(.44,.5),(.5-spitz,1.),(-.47,1.),(-.5,.7)]
    rings(q,[[(u*L*g,v*b*g,h) for u,v in plan] for h,g in ((-.08,.95),(z,1.))],m)


def kreuzfahrer(q, L, decks=3, streifen='2c4f7c'):
    """A river cruise ship: long and low, with a ribbon of windows per deck and a sun deck on top."""
    b = .052*L
    rumpf(q,L,b,.13,streifen,.12)
    rumpf(Ort(q,0,0,.0),L*1.004,b*1.01,.26,'f4f1e8',.12)
    z = .26
    for j in range(decks-1):
        l, u = L*(.86-.05*j), -L*.03
        q.block(u,0,z+.14,l,1.86*b,.28,'f7f4ec')
        for s in (-1,1):
            f = Ort(q,u,0,0,0. if s < 0 else pi)
            n = round(l/.21)
            for i in range(n):
                tafel(f,((i+.5)/n-.5)*l*.98,-.93*b-.012,z+.05,.165,.17,leben.choice(('Glas warm','cool','Glas hell','smoke','Glas warm','Glas matt')))
        z += .28
        q.block(u,0,z,l+.06,1.96*b,.03,'fbf9f2')
    q.block(.36*L,0,z+.13,.055*L,1.1*b,.24,'f4f1e8')
    q.block(.363*L,0,z+.17,.056*L,1.12*b,.1,'cool')
    q.block(-.12*L,0,z+.2,.3*L,1.5*b,.025,'f0d9a6')
    for i in range(6):
        for s in (-1,1):
            q.vertical(-.26*L+.056*L*i,s*.7*b,z,z+.2,.012,'Alu',n=4)
    for i in range(9):
        q.block(L*(.06+.028*i),(-1)**i*.45*b,z+.05,.17,.07,.05,('4f7fa8','f2efe6')[i%2])
    q.vertical(-.44*L,0,z-.05,z+.36,.01,'Eisen',n=4)
    q.block(-.455*L,0,z+.3,.2,.01,.12,'c8322c')


def ausflug(q, L):
    """A white excursion boat with an open upper deck."""
    b = .085*L
    rumpf(q,L,b,.05*L,'f4f1e8',.34)
    rumpf(Ort(q,0,0,-.01),L*1.006,b*1.012,.022*L,'b5332c',.34)
    q.block(-.09*L,0,.08*L,.62*L,1.7*b,.06*L,'f8f5ee')
    for s in (-1,1):
        f = Ort(q,-.09*L,0,0,0. if s < 0 else pi)
        for i in range(11):
            tafel(f,((i+.5)/11-.5)*.6*L,-.85*b-.01,.066*L,.044*L,.032*L,('Glas warm','cool','Glas hell','Glas warm')[i%4])
    q.block(-.09*L,0,.112*L,.66*L,1.86*b,.006*L,'fbf9f2')
    q.block(.13*L,0,.135*L,.1*L,1.1*b,.04*L,'f4f1e8')
    q.block(.132*L,0,.138*L,.102*L,1.12*b,.018*L,'cool')
    q.block(-.16*L,0,.165*L,.34*L,1.5*b,.005*L,'Tuch')
    for i in range(4):
        for s in (-1,1):
            q.vertical(L*(-.31+.1*i),s*.68*b,.115*L,.163*L,.004*L,'Alu',n=4)


def schlepp(q, L, bunt, schuett):
    """A motor barge, deep in the water, with the wheelhouse aft."""
    b = .058*L
    rumpf(q,L,b,.16,bunt,.16)
    q.block(-.01*L,0,.18,.7*L,1.6*b,.07,'3b4148')
    for i in range(7):
        lathe(q,L*(-.3+.1*i),0,[(.2,.05*L),(.2+.026*L,.008)],schuett,8)
    q.block(-.43*L,0,.27,.08*L,1.5*b,.24,'eeeae0')
    q.block(-.42*L,0,.46,.045*L,1.1*b,.17,'eeeae0')
    q.block(-.42*L,0,.48,.047*L,1.12*b,.07,'cool')


surface('Gischt','b4cdd4',.5)


def kielwasser(q, L, b=.08):
    """Two flat bow waves and a line of foam astern."""
    for s in (-1,1):
        for e,z in (([(.5,.1),(.46,.6),(-.35,2.6),(-.36,2.4)],.026),([(-.5,.35),(-.52,.62),(-1.15,1.05),(-1.12,.84)],.024)):
            v = [(u*L,s*w*b*L,z) for u,w in e]
            q.face(v if s > 0 else v[::-1],'Gischt')
    q.face([(-.98*L,-.12*b*L,.022),(-.5*L,-.25*b*L,.022),(-.5*L,.25*b*L,.022),(-.86*L,.14*b*L,.022)],'Gischt')


p = city_parts()
for x,L in ((-8.2,8.6),(-19.6,8.2)):
    d = fern(x)-.95
    kreuzfahrer(Ort(p,x,d,WASSER,atan2(fern(x+2)-fern(x-2),4.)+pi*(x < -12)),L,3)
for art,x,d,L,kurs in ((ausflug,11.4,9.6,4.4,-.1),(schlepp,21.4,5.6,8.4,pi-.06),(ausflug,-14.6,2.6,4.6,.62)):
    q = Ort(p,x,d,WASSER,kurs)
    art(q,L,'3c4a57','b59a68') if art is schlepp else art(q,L)
    kielwasser(q,L)
p.draw('Donauschiffe',0,0,0)


group('18  •  Urfahr')
UFERSTRASSE = Weg([(STRASSE.at(SN-8.4)[0],STRASSE.at(SN-8.4)[1]),(6.,-11.7),(-1.,-11.9),(-7.,-13.2),(-13.,-17.8),(-19.,-24.6),(-26.,-33.4),(-33.,-43.)])
WESTSTRASSE = Weg([(STRASSE.at(SN-8.4)[0],STRASSE.at(SN-8.4)[1]),(19.,-9.2),(25.,-10.4),(33.,-12.4)])
flach = lambda s,u=0.: 0.


def strasse(p, weg, s0, s1, halb, gehweg, linie=True):
    """A side street with kerbs and pavements on level ground."""
    band(p,weg,s0,s1,[(-halb,.026),(halb,.026)],'Asphalt',flach)
    for quer,m in (([(halb,.02),(halb,.075)],'Granit hell'),([(halb,.075),(halb+gehweg,.075)],'Platten'),([(halb+gehweg,.075),(halb+gehweg,-.02)],'Granit hell')):
        band(p,weg,s0,s1,quer,m,flach)
        band(p,weg,s0,s1,[(-u,z) for u,z in quer[::-1]],m,flach)
    if linie:
        for i in range(int((s1-s0)/1.5)):
            band(p,weg,s0+1.5*i+.2,s0+1.5*i+.9,[(-.014,.033),(.014,.033)],'e9e4d8',flach)


def entlang(weg, s0, s1, u, n=10):
    """Points beside a street, for a row of houses. With s1 < s0 the row looks the other way."""
    return [weg.at(s0+(s1-s0)*i/n,u)[:2] for i in range(n+1)]


FIEDLER = Weg([(-9.9,-74.),(-9.7,-48.),(-9.5,-32.),(-9.05,-21.),(-8.95,-17.)])
RUDOLF = Weg([(16.4,-46.7),(3.,-48.7),(-8.4,-50.4)])
RUDOLF_WEST = Weg([(-11.1,-50.8),(-22.,-52.4),(-36.,-54.5)])
KIRCHENGASSE = Weg([(13.4,-27.6),(3.,-29.1),(-8.1,-30.8)])


def freihalten(weg, w, s0=0., s1=None):
    """Keep a street clear of houses and trees."""
    s1 = s1 or weg.length
    n = max(1,round((s1-s0)/2.))
    for i in range(n):
        x, d, h = weg.at(s0+(s1-s0)*(i+.5)/n)
        plots.reserve(x,d,(s1-s0)/n+.2,w,h,fixed=True)


p = city_parts()
for weg,s0,s1,halb,geh in ((UFERSTRASSE,2.5,UFERSTRASSE.length,.72,.55),(WESTSTRASSE,2.5,WESTSTRASSE.length,.62,.45),(FIEDLER,0.,FIEDLER.length,.56,.4),
                           (RUDOLF,0.,RUDOLF.length,.6,.45),(RUDOLF_WEST,0.,RUDOLF_WEST.length,.6,.45),(KIRCHENGASSE,0.,KIRCHENGASSE.length,.5,.35)):
    strasse(p,weg,s0,s1,halb,geh)
    freihalten(weg,2*(halb+geh)-.1,s0)
p.draw('Straßen in Urfahr',0,0,0)
freihalten(STRASSE,4.9,0.,SN)
plots.reserve(AEC[0]-2.2,AEC[1]-.6,15.,9.4,0.,fixed=True)


def block(name, seed, ecken, tief=2.9, **look):
    """Houses around a yard. Corners run anticlockwise, the fronts look outwards."""
    for i in range(len(ecken)):
        a, b = ecken[i], ecken[(i+1)%len(ecken)]
        reihe(f'{name} {i+1}',seed+i,[a,b],tief+.1,hypot(b[0]-a[0],b[1]-a[1]),**dict(dict(w=(2.3,3.3),l=(2.5,tief),floors=(3,3,2,4),storey=.72,detail=2,shop=.45,
            roofs=ziegel+['Eternit'],
              styles=('sattel','sattel','walm','blende','giebel','mansard'),breite=33.),**look))


def hof(ecken, k=.62, m='Rasen'):
    mesh('Field • Hof',[xyz(x,d,.016) for x,d in enger(ecken,k)],[tuple(range(len(ecken)))],m)


BLOCK = dict(A=[(-8.1,-46.5),(14.7,-43.2),(12.7,-29.9),(-8.,-33.)],
             B=[(-8.2,-66.6),(18.4,-62.8),(16.3,-49.4),(-8.3,-53.)],
             C=[(-31.,-51.9),(-11.3,-49.),(-10.9,-21.2),(-31.,-44.2)],
             D=[(-30.,-70.),(-11.5,-67.2),(-11.4,-53.6),(-30.,-56.4)])
for k,e in BLOCK.items():
    hof(e,.64 if k != 'C' else .56)
block('Block A',31,BLOCK['A'])
block('Block B',41,BLOCK['B'])
block('Block C',51,BLOCK['C'],floors=(2,3,3))
block('Block D',61,BLOCK['D'])
# The west side of the Hauptstraße
reihe('Hauptstraße West',71,entlang(STRASSE,STRASSE.station(-15.6),STRASSE.station(-68.),2.62,24),w=(2.3,3.2),l=(2.6,3.1),floors=(3,2,3,4),storey=.72,detail=2,shop=.7,
      styles=('sattel','blende','walm','giebel','mansard'),breite=33.)
# Alt-Urfahr: low old houses behind the river path
reihe('Alt-Urfahr',81,[(14.4,nah(14.4)-1.9),(22.,nah(22.)-1.9),
    (31.,nah(31.)-1.9)][::-1],w=(1.7,2.4),l=(1.7,2.),floors=(2,),storey=.55,detail=2,styles=('sattel','walm','sattel'),gaps=.3,breite=33.,steil=.38)
reihe('Alt-Urfahr Süd',86,[(16.2,-12.2),(24.,-13.3),(32.,-15.4)][::-1],w=(1.9,2.7),l=(2.,2.4),floors=(2,3,2),storey=.66,detail=2,
    styles=('sattel','walm','giebel','blende'),gaps=.25,breite=33.,steil=.4)


def rathaus(p, x, d, turn):
    """The New Town Hall of 1985: terraces of concrete that step down to the Danube, hung with plants."""
    q, kante = Ort(p,x,d,0.,turn), []
    for u,v,w,l,z0,z1 in ((0,0,12.6,8.8,0.,.92),(-.3,-.35,10.2,7.,.92,1.74),(-.2,-.75,7.8,5.,1.74,2.54),(.6,-1.2,4.4,3.,2.54,3.24)):
        q.block(u,v,(z0+z1)/2,w-.5,l-.5,z1-z0,'39434a')
        for side in range(4):
            f, (span,out) = Ort(q,u,v,0,side*pi/2), (l,w/2) if side%2 else (w,l/2)
            n = round(span/.42)
            for i in range(n):
                tafel(f,((i+.5)/n-.5)*(span-.5),-out+.24,z0+.12,.36,z1-z0-.36,leben.choice(('cool','smoke','Glas warm','cool','Glas matt','Glas hell','cool')))
            f.block(0,-out+.09,z1-.02,span-.37*(side%2),.18,.36,'Beton')
            for i in range(round(span/1.5)+1):
                f.block((i/round(span/1.5)-.5)*(span-.2),-out+.14,(z0+z1)/2-.1,.14,.2,z1-z0-.1,'Beton')
            kante += [(f.point(((i+.5)/round(span/.34)-.5)*(span-.2),-out+.1,z1+.2),side) for i in range(round(span/.34))]
        q.block(u,v,z1-.03,w-.3,l-.3,.12,'Platten')
    for u,v,w,l,h,m in ((.2,-1.4,1.5,1.,.5,'Beton'),(1.9,-.9,.7,.7,.3,'zinc'),(-.9,-.6,.6,.8,.24,'Alu')):
        q.block(u,v,3.24+h/2,w,l,h,m)
    for u,v,z in ((-4.2,.9,1.78),(4.,2.3,.96),(-5.4,-2.8,.96),(3.,.8,1.78)):
        q.block(u,v,z+.12,.9,.5,.2,'24395a')
    return kante


p = city_parts()
RATHAUS = 2.3, -21.4, .13
gruen = rathaus(p,*RATHAUS)
p.draw('Neues Rathaus',0,0,0)
plots.reserve(*RATHAUS[:2],13.,9.2,RATHAUS[2],fixed=True)
# St Joseph's, the parish church of Urfahr
p = bd.church(6.4,1,wall='Putz gelb',trim='Stuck',roof='Ziegel rot',cap='Kupfer',head='onion',nave=.86,slim=1.05)
p.draw('Stadtpfarrkirche Urfahr',23.4,-22.6,0.,.42)
plots.reserve(23.4,-22.6,3.4,8.6,.42,fixed=True)


# Gardens between the backs of the Hauptstraße and the next row
hof([(20.,-17.8),(21.9,-30.),(24.3,-46.),(27.1,-66.),(36.,-66.),(36.,-20.6)][::-1],1.)
reihe('Urfahr • Gartenzeile',95,[(27.4,-26.),(30.2,-44.),(33.4,-66.)],w=(2.2,3.),l=(2.4,2.8),floors=(2,3),storey=.7,detail=1,styles=('sattel','walm','giebel'),gaps=.3,breite=36.)


group('19  •  Urfahraner Markt')
p = bd.ferris_wheel(6.4,tone='f4f1ea',cabins='c8322c',spokes=18)
WHEEL = -18.4, -18.2
p.draw('Riesenrad',*WHEEL,0.,.24)
plots.reserve(*WHEEL,6.2,1.6,.24,fixed=True)
markt = Random(1817)
p = city_parts()


def zelt(p, x, d, w, l, h, turn, a, b):
    """A marquee with striped canvas."""
    q = Ort(p,x,d,0.,turn)
    n = round(l/.4)
    q.block(0,0,h*.29,w-.06,l-.06,h*.58,'Tuch')
    for i in range(n):
        v0, v1, m = (i/n-.5)*l, ((i+1)/n-.5)*l, a if i%2 else b
        q.add([(-w/2,v0,h*.58),(0,v0,h),(0,v1,h),(-w/2,v1,h*.58)],[(3,2,1,0)],m)
        q.add([(w/2,v0,h*.58),(0,v0,h),(0,v1,h),(w/2,v1,h*.58)],[(0,1,2,3)],m)
    for s in (-1,1):
        v = [(-w/2,s*l/2,h*.58),(w/2,s*l/2,h*.58),(0,s*l/2,h)]
        q.face(v if s < 0 else v[::-1],'Tuch')
    for i in range(max(2,round(w/.6))):
        tafel(q,((i+.5)/max(2,round(w/.6))-.5)*w*.94,-l/2-.012,.03,.44,h*.44,markt.choice(('honey','amber','honey')))
    plots.reserve(x,d,w,l,turn,fixed=True)


def bude(p, x, d, turn, m):
    """A stall with an awning and a lit counter."""
    if not plots.fits(x,d,.9,.7,turn):
        return
    plots.reserve(x,d,.9,.7,turn,fixed=True)
    q = Ort(p,x,d,.02,turn)
    q.block(0,.1,.26,.84,.5,.52,'Holz')
    tafel(q,0,-.162,.2,.7,.26,'honey')
    frieze(q,0,0,[(.54,1.,.84),(.6,1.,.84),(.8,.7,.1)],m)


def karussell(p, x, d, r):
    q = Ort(p,x,d,.02)
    lathe(q,0,0,[(0,r),(.12,r)],'Holzdeck',16)
    lathe(q,0,0,[(.12,.3*r),(.9,.3*r)],'honey',10)
    for i in range(16):
        a, b = tau*i/16, tau*(i+1)/16
        m = 'c8322c' if i%2 else 'Tuch'
        q.face([(1.08*r*cos(a),1.08*r*sin(a),.9),(1.08*r*cos(b),1.08*r*sin(b),.9),(0,0,1.5)],m)
        q.face([(1.08*r*cos(b),1.08*r*sin(b),.9),(1.08*r*cos(a),1.08*r*sin(a),.9),(1.08*r*cos(a),1.08*r*sin(a),.8),(1.08*r*cos(b),1.08*r*sin(b),.8)],'Gold')
        q.vertical(.8*r*cos(a),.8*r*sin(a),.12,.86,.014,'Gold',n=4)
        if i%2:
            q.block(.8*r*cos(a),.8*r*sin(a),.36,.13,.13,.17,markt.choice(('f1e6d2','8d3b34','3f6a8f','e2ad55')))
    lathe(q,0,0,[(1.46,.05),(1.6,.08),(1.72,.01)],'Gold',8)
    plots.reserve(x,d,2.2*r,2.2*r,0.,fixed=True)


zelt(p,-24.2,-23.6,3.4,7.,1.9,.62,'c8322c','Tuch')
zelt(p,-14.4,-12.4,2.6,4.6,1.5,.55,'3f6a8f','Tuch')
karussell(p,-14.6,-17.2,1.15)
karussell(p,-22.4,-15.8,1.)
for i in range(9):
    for j in range(2):
        x, d = -13.2-1.35*i, -9.2-1.05*i-1.5*j
        bude(p,x,d,.66,markt.choice(('c8322c','Tuch','3f6b52','e0a83c','3f6a8f')))
for i in range(7):
    bude(p,-15.6-1.3*i,-21.3-1.32*i,.72+pi,markt.choice(('c8322c','Tuch','3f6b52','e0a83c')))
for i in range(5):
    bude(p,-19.6-1.25*i,-21.8-.5*i,.3,markt.choice(('Tuch','c8322c','e0a83c')))
p.draw('Urfahraner Markt',0,0,0)


group('20  •  Verkehr und Haltestelle')


def wagen(p, x, y, a, tone, z=.03):
    """A car with its nose along u."""
    q = Ort(p,x,y,z,a)
    q.block(0,0,.13,.6,.25,.13,tone)
    rings(q,[[(u*s+.02,v*t,w) for u,v in ((-.2,-.115),(.17,-.115),(.17,.115),(-.2,.115))] for w,s,t in ((.195,1.05,1.),(.29,.76,.86))],'smoke')
    q.block(0,0,.293,.27,.19,.012,tone)
    for u in (-.19,.19):
        for s in (-1,1):
            q.tube((u,s*.09,.06),(u,s*.132,.06),.062,'Eisen',n=8)
    for s in (-1,1):
        q.block(.302,s*.085,.14,.012,.05,.03,'opal')
        q.block(-.302,s*.09,.15,.012,.045,.03,'b43020')


def bus(p, x, y, a, z=.03):
    """An articulated trolleybus."""
    q = Ort(p,x,y,z,a)
    for u,l in ((-.72,1.2),(.66,1.36)):
        q.block(u,0,.24,l,.36,.32,'eef0ee')
        q.block(u,0,.33,l+.008,.368,.13,'smoke')
        q.block(u,0,.13,l+.006,.366,.07,'c8322c')
        q.block(u,0,.41,l-.1,.3,.05,'c9cfd0')
    q.block(-.07,0,.24,.14,.32,.28,'3b4148')
    for u in (-1.05,-.35,1.05,.3):
        for s in (-1,1):
            q.tube((u,s*.13,.07),(u,s*.19,.07),.07,'Eisen',n=8)
    for s in (-1,1):
        q.tube((-.6,s*.05,.44),(-1.5,s*.09,.78),.01,'Eisen',n=4)


lack = ('d6d9da','2c333b','8d3b34','5f7384','c7c2b6','3e4a44','d6d9da','55585c','b9862f')
p = city_parts()
s = 1.5
while s < SS+1.:
    for u,k in ((1.02,1),(-1.02,-1)):
        if leben.random() < .5:
            q = s+leben.uniform(0.,.7)
            x, d, h = STRASSE.at(q,u)
            wagen(p,x,d,h+(0. if k > 0 else pi),leben.choice(lack),fahrbahn(q)+.03)
    s += 2.
for weg,u,step,share in ((UFERSTRASSE,.36,2.6,.5),(WESTSTRASSE,.3,2.8,.4)):
    s = 4.
    while s < weg.length-1:
        for k in (-1,1):
            if leben.random() < share:
                x, d, h = weg.at(s+k*.6,u*k)
                wagen(p,x,d,h+(0. if k > 0 else pi),leben.choice(lack))
        s += step
for weg,u in ((FIEDLER,.42),(RUDOLF,.46),(RUDOLF_WEST,.46),(KIRCHENGASSE,.36)):
    s = 1.
    while s < weg.length-.6:
        for k in (-1,1):
            if leben.random() < .4:
                x, d, h = weg.at(s,u*k)
                wagen(p,x,d,h+(0. if k > 0 else pi),leben.choice(lack))
        s += .86
x, d, h = UFERSTRASSE.at(9.3,-.36)
bus(p,x,d,h+pi)
for s,k in ((SN-20.5,1),(SN-20.5,-1)):
    # The stop at the town hall: shelters of glass on both pavements
    x, d, h = STRASSE.at(s,2.06*k)
    q = Ort(p,x,d,fahrbahn(s)+.08,h+(pi if k < 0 else 0.))
    for u in (-1.3,0.,1.3):
        q.vertical(u,-.3,0.,.66,.02,'Stahl',n=4)
    q.block(0,-.12,.68,3.,.56,.04,'eef0ee')
    q.block(0,-.12,.655,2.8,.4,.012,'honey')
    for u in (-.65,.65):
        q.block(u,-.31,.34,1.2,.012,.44,'cool')
        q.block(u,-.16,.17,.9,.14,.03,'Holz')
p.draw('Verkehr',0,0,0)


group('21  •  Bäume und Grün')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2f4b2d','3f6336','567f3c','739a43','95ae4e','4d7147','7ea158','a6b968','c5cb7c','375e3e','5a8241','526b45','6d8650','8b9c5c','a9b974')])
twigs, wood = city_parts(), Random(1455)
linde, platane, kastanie, weide = (0,1,2,3), (1,10,3,4), (0,9,1,10), (11,12,13,14)


def zweig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*(1-.8*u*u)**.5+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, h, spread=1., shade=linde, sprigs=17, n=8, leaf=.92, z=None):
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def pflanzung():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def pflanze(x, d, h, frei=.7, **look):
    """A tree where nothing else stands."""
    if plots.fits(x,d,frei,frei):
        plots.reserve(x,d,frei,frei)
        baum(x,d,h,**look)


# Yards, back to front
for k,e in BLOCK.items():
    innen = enger(e,.6)
    for _ in range(dict(A=20,B=18,C=46,D=14)[k]):
        a, b, c = wood.random(), wood.random(), wood.random()
        u = [innen[0][m]*(1-a)*(1-b)+innen[1][m]*a*(1-b)+innen[2][m]*a*b+innen[3][m]*(1-a)*b for m in (0,1)]
        pflanze(*u,wood.uniform(1.9,2.9),1.5,shade=wood.choice((linde,kastanie,platane)),spread=wood.uniform(.85,1.1),sprigs=20,n=9)
pflanzung()
# Streets and squares of Urfahr
for i in range(16):
    s = 2.5+3.7*i
    for u in (-1.35,1.35):
        if s < FIEDLER.length-1.5:
            x, d, _ = FIEDLER.at(s,u)
            if wood.random() < .6:
                baum(x,d,wood.uniform(1.5,1.9),.8,linde,14,8)
for i in range(16):
    x, d, _ = UFERSTRASSE.at(3.4+3.1*i,1.62)
    if not (AEC[0]-4. < x < AEC[0]+4.5):
        pflanze(x,d,wood.uniform(1.7,2.2),.5,shade=wood.choice((linde,platane)))
for x,d in ((9.7,-16.6),(10.3,-19.2),(10.8,-22.),(11.3,-24.8),(9.6,-24.2),(-5.9,-16.2),(-7.1,-18.4),(-5.4,-19.4),(-7.2,-21.4),(-5.6,-23.),(-7.3,-24.6),(-5.7,-26.4),
        (-7.2,-27.6),(4.4,-14.9),(1.2,-14.8),(-2.2,-15.1),(7.6,-14.9)):
    pflanze(x,d,wood.uniform(1.5,2.1),.6,shade=wood.choice((linde,kastanie)),spread=1.1)
pflanzung()
for x in (-27.4,-25.4,-23.2,-21.2,-19.,-17.,-15.,-13.,-11.2):
    pflanze(x,nah(x)-1.5,wood.uniform(1.9,2.6),.6,shade=weide,spread=1.1)
for x in (12.9,14.8,16.9,19.,21.1,23.3,25.6,28.):
    pflanze(x,nah(x)-.75,wood.uniform(1.4,1.9),.5,shade=wood.choice((weide,linde)),spread=1.05)
for x,d,h in ((7.6,-9.3,1.5),(8.9,-6.6,1.35),(6.8,-6.9,1.4),(8.1,-4.2,1.3),(6.6,-1.7,1.35),(-10.9,-9.6,1.7),(-11.4,-6.8,1.6),(-12.,-11.8,1.8)):
    baum(x,d,h,1.05,wood.choice((linde,platane)))
for u,v in ((-10.4,-1.4),(5.9,-3.4),(6.4,-.4),(-7.6,-4.4),(2.9,-4.7)):
    # Shrubs in the planters of the forecourt
    for k in range(5):
        a = tau*k/5
        zweig(xyz(AEC[0]+u+.17*cos(a),AEC[1]+v+.17*sin(a),.36),.2,.2,wood.choice((linde,weide)),9,.85)
for x,d in ((15.7,-47.6),(14.9,-50.4),(15.9,-44.9),(16.6,-53.4),(17.3,-57.6),(12.6,-28.9),(13.3,-31.6),(18.9,-15.4),(17.5,-9.6),(20.4,-11.),(27.,-11.6),(29.4,-20.),
        (26.,-28.),(23.4,-38.)):
    pflanze(x,d,wood.uniform(1.5,2.),.45,shade=wood.choice((linde,platane)))
for i in range(130):
    # Gardens around St Joseph's and behind the old houses
    x, d = (wood.uniform(17.,31.),wood.uniform(-18.,-3.6)) if i%3 == 0 else (wood.uniform(19.8,30.),wood.uniform(-58.,-17.))
    pflanze(x,d,wood.uniform(1.6,2.7),.95,shade=wood.choice((linde,kastanie,platane)),sprigs=18,n=8)
pflanzung()
# Hanging plants on the terraces of the town hall
for (x,d,z),side in gruen:
    if side != 2 and wood.random() < .9:
        zweig(xyz(x,d,z-.02),wood.uniform(.2,.3),wood.uniform(.14,.24),wood.choice(((0,9,1,2),(1,10,3,4),(11,12,13,14))),8,.8)
pflanzung()
# The far bank: park, quay and castle hill
for x,v,h in ((-6.8,4.4,1.5),(-6.4,6.4,1.7),(-9.2,6.5,1.6),(-11.4,6.9,1.7),(-12.8,6.6,1.6),(-15.8,3.2,1.5),(-16.9,5.4,1.8),(-15.6,7.,1.8),(-18.4,3.4,1.5),
        (-19.6,6.2,1.9),(-18.2,7.6,1.8),(-21.4,8.6,1.8),
              (-23.6,9.4,1.7),(-26.4,9.6,1.8),(-29.8,8.6,1.9),(-30.6,5.2,1.7),(-32.6,7.,1.9),(-20.4,3.6,1.3)):
    baum(x,fern(x)+v,h,1.05,wood.choice((linde,platane,kastanie)),17,8)
for i in range(9):
    x = 10.4+2.3*i
    baum(x,fern(x)+1.62,wood.uniform(.95,1.2),.9,linde,12,7,1.)
for x,d,h in ((8.2,22.8,1.2),(9.2,23.4,1.4),(10.6,23.,1.2),(12.2,23.1,1.3),(13.6,22.9,1.25),(15.2,23.2,1.4),(17.2,23.8,1.4),(18.6,24.8,1.5),(19.4,26.6,1.6),
        (20.6,24.2,1.4),(22.,25.8,1.6),(8.,25.4,1.3),(23.6,23.8,1.5),(17.9,22.9,1.2)):
    baum(x,d,h,1.05,wood.choice((linde,kastanie)),14,8)
pflanzung()


group('22  •  Menschen und Licht')
r = Random(1503)
sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


def gehsteig(weg, s0, s1, u, count, hoch):
    out = []
    for _ in range(count):
        s = r.uniform(s0,s1)
        x, d, _ = weg.at(s,r.choice((-1,1))*(u+r.uniform(-.1,.1)))
        out.append((x,d,hoch(s),r.choice((1,1,2,2,3))))
    return out


walks = gehsteig(STRASSE,1.,SN-7.,1.95,46,lambda s: .09)
walks += gehsteig(UFERSTRASSE,3.,UFERSTRASSE.length,.98,24,lambda s: .09)+gehsteig(FIEDLER,1.,FIEDLER.length,.76,14,lambda s: .09)
walks += gehsteig(RUDOLF,1.,RUDOLF.length,.8,8,lambda s: .09)+gehsteig(KIRCHENGASSE,1.,KIRCHENGASSE.length,.66,8,lambda s: .09)
walks += [(r.uniform(-9.,7.),r.uniform(-10.4,-8.5),.02,r.choice((1,2,2,3))) for _ in range(20)]
walks += [(r.uniform(-7.6,-4.6),r.uniform(-28.,-15.),.02,r.choice((1,2,2,3))) for _ in range(10)]
walks += [(x,nah(x)-r.uniform(.4,1.1),.02,r.choice((1,2,2,3))) for x in [r.uniform(-26.,8.) for _ in range(22)]+[r.uniform(12.,28.) for _ in range(10)]]
for _ in range(58):
    # A crowd around the big wheel
    a, t = r.uniform(2.,7.5), r.uniform(0.,tau)
    x, d = WHEEL[0]+1.2*a*cos(t), WHEEL[1]+.8+a*sin(t)
    if d < nah(x)-.4 and plots.fits(x,d,.3,.3):
        walks.append((x,d,.02,r.choice((1,2,2,3,4))))
walks += [(AEC[0]+u,AEC[1]+v,AEC[2]+.45,n) for u,v,n in ((-5.,-1.6,2),(-4.6,-.4,1),(-5.5,-2.1,2),(-5.2,1.7,3))]
walks += [(AEC[0]+u,AEC[1]+v,AEC[2]+auf(u,v)+.05,n) for u,v,n in ((1.1,-.8,2),(2.4,-.7,1),(.5,-.3,1),(3.2,.4,2))]
strollers('Urfahraner',7,walks,sommer,.36)
walks = gehsteig(STRASSE,SN,SS,1.6,18,lambda s: fahrbahn(s)+.09)
for _ in range(44):
    x, d = achse(r.uniform(7.2,ENDE-.4),r.choice((-1,1))*r.uniform(1.5,3.))
    if hypot(x-SAEULE[0],d-SAEULE[1]) > 1.1:
        walks.append((x,d,boden(x,d)+.06,r.choice((1,2,2,3))))
walks += [(x,fern(x)+r.uniform(.4,1.),KAI+.01,r.choice((1,2,2,3))) for x in [r.uniform(-28.,28.) for _ in range(26)]]
walks += [(x,fern(x)+r.uniform(1.5,1.7),-.02,r.choice((1,2,2))) for x in [r.uniform(-28.,28.) for _ in range(18)]]
walks += [(x,fern(x)+r.uniform(2.8,3.6),.03,r.choice((1,2,3))) for x in (-7.,-9.8,-11.,-12.4,-17.,-18.6,-20.4)]
strollers('Linzer',8,walks,sommer,.3)
glows, p = [], city_parts()


def leuchte(x, d, z=0., h=1.15, k=0.):
    """A street lamp. k gives it a real light."""
    p.vertical(x,d,z,z+h-.1,.02,'Eisen',.013,n=5)
    p.vertical(x,d,z,z+.12,.04,'Eisen',n=5)
    p.vertical(x,d,z+h-.12,z+h-.02,.045,'Leuchte',.065,n=6)
    p.vertical(x,d,z+h-.02,z+h+.03,.08,'Eisen',.02,n=6)
    if k:
        glows.append((x,d,z+h-.1,k))


for i in range(6):
    s = SN+.6+(SS-SN-1.2)*i/5
    for e in (-1,1):
        x, d, _ = STRASSE.at(s,1.72*e)
        leuchte(x,d,fahrbahn(s)+.08,1.05,1. if (i+(e > 0))%2 else 0.)
for i in range(15):
    s = SN-3.5-4.2*i
    for e in (-1,1):
        x, d, _ = STRASSE.at(s,2.12*e)
        leuchte(x,d,fahrbahn(s)+.08 if s > SN-7.5 else .08,1.3,1.5 if (i+(e > 0))%2 and i < 11 else 0.)
for i in range(5):
    for e in (-1,1):
        x, d = achse(7.4+3.3*i,2.96*e)
        leuchte(x,d,boden(x,d)+.05,.8,.8 if (i+(e > 0))%2 else 0.)
for weg,step,u,k in ((UFERSTRASSE,5.2,1.2,1.4),(FIEDLER,7.4,.9,1.3),(RUDOLF,7.,.98,1.2),(KIRCHENGASSE,7.,.8,1.),(WESTSTRASSE,6.,1.,1.2)):
    s, e = step*.6, 1
    while s < weg.length:
        x, d, _ = weg.at(s,u*e)
        leuchte(x,d,.07,1.2,k if abs(x) < 23 and d > -52 else 0.)
        s, e = s+step, -e
for x in (-26.,-21.,-16.,-11.,-3.,3.,14.,20.,26.):
    leuchte(x,nah(x)-.35,0.,1.1,1. if x in (-21.,-11.,3.,14.) else 0.)
for i in range(18):
    x = -30.+3.4*i
    leuchte(x,fern(x)+1.5,-.03,.85,.8 if i in (4,6,8,13,15) else 0.)
p.draw('Laternen',0,0,0)
for x,d,z,k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),38.*k,.1,'ffc47c')
for x,d,z,k in ((-18.4,-20.6,2.6,1.7),(-14.6,-14.4,2.,1.2),(-22.4,-18.6,2.,1.2)):
    lamp('Urfahraner Markt • Licht',xyz(x,d,z),70.*k,.4,'ffb469')
# Floodlights
lamp('Dreifaltigkeitssäule • Strahler',xyz(SAEULE[0]-.5,SAEULE[1]-1.9,boden(*SAEULE)+.3),34.,.3,'ffe6c0',xyz(*SAEULE,boden(*SAEULE)+2.))
for u in (-2.4,.9):
    x, d = SCHLOSS[0]+u, SCHLOSS[1]-3.
    lamp('Schloss • Strahler',xyz(x,d,boden(*SCHLOSS)+.5),70.,.4,'ffcf98',xyz(x,SCHLOSS[1]-.8,boden(*SCHLOSS)+1.2))
for e in (-1,1):
    x, d = achse(1.6,4.65*e)
    a, b = achse(3.8,4.65*e)
    lamp('Brückenkopf • Strahler',xyz(x,d,.3),44.,.5,'ffd3a0',xyz(a,b,1.1))
