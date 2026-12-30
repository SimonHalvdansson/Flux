"""Oberhausen. The Gasometer from the Kaisergarten, with the castle, the canal and the coiled bridge.

The camera looks east-north-east, bearing about 65 degrees. The Rhine-Herne Canal runs away from us on the left and turns
behind the drum toward the marina. The castle shows its garden front, which faces west. One unit is eleven metres at the
Gasometer and about six at the castle and the bridge, which stand nearer.
"""
from bisect import bisect
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tan, tau
from random import Random

import numpy as np
from hillside import aim_camera

pitch, distance, target = 14.5, 190., 4.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import frieze, lathe, polygon, rings, strollers
from hillside import Batch, TreeSpan, color, foliage, key, lighting, moments

lens = bd.Lens()
hand = Random(1929)

for name,tone,shade in (
        ('Rasen','86a349','5a7c36'), ('Wiese','8c9f4b','5f7836'), ('Sandweg','d8c8a6','b39f7b'), ('Kies','e6d5ae','c3ab80'), ('Pflaster','bcb3a6','90877b'), ('Asphalt','75716f','575456'),
        ('Uferstein','bdb4a6','8b8276'), ('Beton','cac3b6','9b9488'), ('Beton hell','ece4d4','cbc1ae'), ('Beton dunkel','7b7772','56534f'),
        ('Putz rosa','eba79c','d38a80'), ('Putz weiß','f7f0e2','ddd2bf'), ('Putz creme','eed9b0','cfb687'), ('Putz ocker','dfae69','b98647'),
        ('Sockel','a39b8f','7d766c'), ('Kiesdach','a8a197','827b72'), ('Blechdach','8f979c','6d757b'), ('Beet','56743a','3d5529'), ('Gartenerde','7a6246','584531'),
        ('Kohle','45423f','292828'), ('Spielsand','ead4a4','cdb27e')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.014))
for name,tone,shade in (('Klinker','a4553d','74382b'), ('Klinker dunkel','7a4033','552c25'), ('Klinker hell','bd7455','95553d')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.6,1.8,2.1),.012)),course=.05)
city_bond(surface('Schiefer','5a6571',.58,texture=('3b4650',(1.8,2.,2.7),.012)),course=.085)
for name,tone,shade in (('Pfannen','b2553b','87402e'), ('Pfannen alt','8f5141','693b30')):
    city_pantiles(name,tone,shade)
surface('Stahl','8f959b',.42,.5)
surface('Stahl dunkel','3c4147',.5,.35)
surface('Stahl weiß','ecebe6',.45,.1)
surface('Aluminium','dfe1e2',.3,.45)
surface('Schiffsweiß','f7f3ea',.4)
surface('Schiffsblau','2a5c9c',.4)
surface('Signalrot','cf3a2c',.45)
surface('Gold','e9b44b',.35,.5)
surface('Unterwasser','6e2a26',.55)
surface('Rumpf schwarz','2f3338',.42)
surface('Rost','9a5335',.7,.2,texture=('6b3826',(3.,3.,3.),.01))
surface('Holz','a4754a',.62,texture=('6f4a2c',(4.,4.,.8),.01))
surface('Holz dunkel','5d4534',.7,texture=('3a2b21',(4.,4.,.8),.01))
surface('Hecke','4c6b34',.85,texture=('304a24',(6.,6.,6.),.03))
surface('Lampenkopf','ffd9a0',.3,glow=5.2)
surface('Warnlicht','ff4a30',.4,glow=4.)
surface('Rinde','6d5a49',.9,texture=('45372b',(5.,5.,3.),.02))


def glas(name, tone, light, power, rough=.16, metal=.35, evening=.35):
    """Glass that mirrors the sky by day and shines in its own colour after dark."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*dict(evening=evening,day=.05).get(m,1.),frame)


glas('Fenster','5d6a74','ffc277',.02,.14,.5)
glas('Fenster hell','7b7a72','ffbf6e',1.8,.2,.3,.45)
glas('Vitrine','9fb4bd','ffdca0',1.1,.1,.4,.3)
glas('Glasdach','86a0ac','ffc982',.42,.1,.55,.3)
glas('Arenaglas','8fa3b6','4a90ff',2.4,.2,.3,.3)
glas('Handlauf','f3efe6','fff0d2',5.,.4,0.,.25)


def mantel(name, tone, shade, rost, r, bays=24, row=.17):
    """Sheets of steel round an upright axis: a seam at every post and every course, and rust that runs down."""
    g = bd._Graph(surface(name,tone,.5,.3,texture=(shade,(1.1,1.1,.5),.004)))
    x, y, z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    turn = g.math('MULTIPLY',g.math('ARCTAN2',y,x),bays/tau)
    plate = g.node('TexBrick',g.node('CombineXYZ',turn,z).outputs[0])
    plate.offset = 0.
    for socket,v in (('Scale',1.),('Brick Width',1.),('Row Height',row),('Mortar Size',.013),('Mortar Smooth',.5),('Bias',-.1),
                     ('Color1',color('ffffff')),('Color2',color('b9aca4'))):
        plate.inputs[socket].default_value = v
    base = g.bs.inputs['Base Color'].links[0].from_socket
    sheet = g.blend(.75,base,plate.outputs['Color'],'MULTIPLY')
    run = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',turn,2.6),g.math('MULTIPLY',z,.33)).outputs[0],None,1.,4.,.62).outputs[0]
    sheet = g.blend(g.node('MapRange',run,.5,.74,0.,.62).outputs[0],sheet,color(rost))
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',plate.outputs['Fac'],.55),sheet,color('231d1b')))


mantel('Mantel','655b56','4a413d','8a543b',3.1)
surface('Pfosten','554c48',.5,.35)
surface('Laufgang','3a3533',.55,.3)
surface('Geländer','8b817a',.5,.3)
surface('Gasdach','6c645f',.5,.35,texture=('524a46',(1.6,1.6,1.6),.004))


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Weg:
    """A smooth way through (x, d) or (x, d, z) points, measured in metres along it."""
    def __init__(self, points, n=10):
        q = [points[0],*points,points[-1]]
        self.p = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*four))
                  for four in zip(q,q[1:],q[2:],q[3:]) for t in (i/n for i in range(n))]+[tuple(points[-1])]
        self.s = [0.]
        for a,b in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(*(v-u for u,v in zip(a,b))))
        self.length = self.s[-1]

    def on(self, s):
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        t = (s-self.s[i])/(self.s[i+1]-self.s[i] or 1.)
        return tuple(a+(b-a)*t for a,b in zip(self.p[i],self.p[i+1]))

    def at(self, s, u=0.):
        """x, d and heading at s metres, u metres to the right of the way."""
        a, b, p = self.on(s-.15), self.on(s+.15), self.on(s)
        h = atan2(b[1]-a[1],b[0]-a[0])
        return p[0]+u*sin(h), p[1]-u*cos(h), h

    def near(self, x, d):
        return min(hypot(x-p[0],d-p[1]) for p in self.p)


def schritte(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Umriss:
    """A closed smooth outline. Calling it gives the distance to the line, positive inside. Takes numbers or arrays."""
    def __init__(self, points, n=8):
        m = len(points)
        self.line = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*(points[(i+k)%m] for k in (-1,0,1,2))))
                     for i in range(m) for t in (k/n for k in range(n))]
        self.p = np.array(self.line)
        self.e = np.roll(self.p,-1,0)-self.p

    def __call__(self, x, d):
        x, d = np.asarray(x,float)[...,None], np.asarray(d,float)[...,None]
        (px,py), (ex,ey) = self.p.T, self.e.T
        a, b = x-px, d-py
        t = np.clip((a*ex+b*ey)/(ex*ex+ey*ey),0.,1.)
        far, side = np.hypot(a-t*ex,b-t*ey).min(-1), ex*b-ey*a
        turns = ((py <= d) & (py+ey > d) & (side > 0)).sum(-1)-((py > d) & (py+ey <= d) & (side < 0)).sum(-1)
        return np.where(turns != 0,far,-far)

    def aussen(self, k):
        """The outline moved outwards by k metres."""
        n, out = len(self.line), []
        for i,(x,d) in enumerate(self.line):
            (e,f), (g,h) = self.line[i-1], self.line[(i+1)%n]
            l = hypot(g-e,h-f)
            out.append((x+(h-f)*k/l,d-(g-e)*k/l))
        return out


# --- The lie of the land -------------------------------------------------------------------

GX, GD, GR = 1.7, 4.2, 3.1                  # the Gasometer
NAH, FERN = 14., 47.                        # from here on the ground falls away, and here the scene's own ground ends
WASSER, TEICH = -.55, -.32

town = bd.City('Osterfeld',534,near=15.,far=104.,top=.418,level=-.03,turn=.45,shrink=.42,cell=(7.6,6.2),storey=.31,pitch=.24,haze=(.05,.5),paint=78.)
stufen = np.arange(-70.,60.,.5)
senke = [float(smooth((d-NAH)/3.))*(town.base(max(d,15.))-.06) for d in stufen]


def basis(d):
    """Level of the flat land: zero in the park, falling with the town behind it."""
    return np.interp(d,stufen,senke)


def kx(d):
    """Middle of the canal at depth d. It leaves the view axis by 12.6 degrees and bends right behind the drum."""
    return -5.85+.2235*d-.01*np.maximum(0.,-16.-d)**2+.029*np.maximum(0.,d-NAH)**2


def schraeg(d):
    """Length of the canal's middle line per metre of depth."""
    return np.hypot(1.,.2235+.02*np.maximum(0.,-16.-d)+.058*np.maximum(0.,d-NAH))


def halb(d):
    """Half its width, with the basin of the marina."""
    return 1.88-.25*smooth((d-4.)/10.)+1.2*np.exp(-((d-28.)/3.)**2)


def reihe(d, o):
    """x of a point o metres beside the water's edge on the right bank."""
    return kx(d)+(halb(d)+o)*schraeg(d)


def vom_kanal(x, d):
    """Distance to the water's edge, negative on the canal."""
    return np.abs(x-kx(d))/schraeg(d)-halb(d)


def emscher(d):
    return -17.1+.2235*d+.25*np.sin(.3*d)


see = Umriss([(-.4,-18.6),(2.,-16.2),(5.4,-15.2),(9.4,-15.6),(13.,-17.6),(15.2,-21.4),(14.2,-26.),(10.6,-29.4),(5.8,-31.2),(1.4,-31.2),(-1.4,-28.4),(-1.8,-23.2)])
insel = Umriss([(9.2,-25.6),(10.9,-24.2),(12.5,-24.9),(12.1,-26.8),(10.1,-27.2)])


def gelaende(x, d):
    """Level of the ground. Takes numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = .05*np.sin(.45*x+.31*d)*np.sin(.23*d-.4*x)*smooth((-12.-d)/6.)
    e, weich = np.abs(x-emscher(d)), 1.-smooth((d-23.)/3.)
    z = np.where(x < kx(d),weich*(.24*np.exp(-((e-1.75)/.55)**2)-.62*smooth((1.45-e)/.9)),z)
    z = np.where(d < -11.,z-1.1*smooth((np.minimum(see(x,d),-insel(x,d))+.45)/1.5),z)
    z = z+basis(d)
    return float(z) if np.ndim(z) == 0 else z


def band(b, weg, u0, u1, m, step=.5, lift=.03, s0=0., s1=None, quer=1):
    """A strip between two offsets of a way, laid on the ground."""
    reihen = [[(x,d,gelaende(x,d)+lift) for x,d,_ in (weg.at(s,u1+(u0-u1)*k/quer) for k in range(quer+1))] for s in schritte(s0,weg.length if s1 is None else s1,step)]
    for p,q in zip(reihen,reihen[1:]):
        for k in range(quer):
            b.face([p[k],q[k],q[k+1],p[k+1]],m)


def schlauch(b, punkte, r, m, n=8):
    """A smooth tube through the points, without a seam between its pieces."""
    ps, seite, reihen = [Vector(p) for p in punkte], None, []
    for i,p in enumerate(ps):
        t = (ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        seite = t.orthogonal().normalized() if seite is None else (seite-t*seite.dot(t)).normalized()
        quer = t.cross(seite)
        reihen.append([tuple(p+(seite*cos(k*tau/n)+quer*sin(k*tau/n))*r) for k in range(n)])
    rings(b,reihen,m)


def tafel(q, u, z, w, h, m, y=-.012):
    """A flat panel on the front of a wall."""
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def seiten(q, w, l):
    """The four walls of a block w across and l deep, each with its width: front, left, right and back."""
    return (Plot(q,0.,-l/2),w),(Plot(q,-w/2,0.,0.,-pi/2),l),(Plot(q,w/2,0.,0.,pi/2),l),(Plot(q,0.,l/2,0.,pi),w)


def satteldach(q, w, l, z, h, m, wand, o=.06):
    """A gabled roof with its ridge along u over a house w across and l deep."""
    a, c, t = w/2+o, l/2+o, z-2*h*o/l
    q.face([(-a,-c,t),(a,-c,t),(a,0.,z+h),(-a,0.,z+h)],m)
    q.face([(a,c,t),(-a,c,t),(-a,0.,z+h),(a,0.,z+h)],m)
    q.face([(-w/2,l/2,z),(-w/2,-l/2,z),(-w/2,0.,z+h)],wand)
    q.face([(w/2,-l/2,z),(w/2,l/2,z),(w/2,0.,z+h)],wand)


def walmdach(q, w, l, z, h, m, o=.08, rand='Putz weiß'):
    """A hipped roof over a block w across and l deep, its ridge along the longer side."""
    a, c = w/2+o, l/2+o
    r, s = max(.03,a-.8*c) if w >= l else .015, max(.03,c-.8*a) if l > w else .015
    q.block(0.,0.,z-.02,2*a,2*c,.06,rand)
    rings(q,[[(-a,-c,z+.01),(a,-c,z+.01),(a,c,z+.01),(-a,c,z+.01)],[(-r,-s,z+h),(r,-s,z+h),(r,s,z+h),(-r,s,z+h)]],m,False)


anzahl = [0]


def licht(name, x, d, z, power, size=.1, tint='ffbe78', ziel=None):
    anzahl[0] += 1
    ob = lamp(name,xyz(x,d,z),power,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False                # the water mirrors the lamp heads, not the light source
    return ob


nachts = dict(night=1.12,dusk=1.,dawn=.5,evening=.12,day=0.)


def strahler(name, ort, ziel, power, tint='ffd09a', size=.4, weite=1.8):
    """A floodlight that stays dim until dusk."""
    ob = licht(name,*ort,power,size,tint,ziel)
    ob.data.spread = weite
    for frame,m in moments:
        key(ob.data,'energy',power*nachts[m],frame)


group('09  •  Rhein-Herne-Kanal')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .016
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1c4950'), color('57958f')


def welle(x, d, level):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,level+.011*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d))


DS = [-64.+.45*j for j in range(178)]
DS += schritte(DS[-1]+.7,FERN,.7)
WS = [-62.+.35*j for j in range(217)]
WS += schritte(WS[-1]+.6,FERN,.6)
grid_mesh('Rhein-Herne-Kanal',14,len(WS)-1,lambda i,j: (lambda d: welle(kx(d)+(halb(d)+.3)*(i/7-1)*schraeg(d),d,WASSER+float(basis(d))))(WS[j]),'Fjord')
grid_mesh('Kaisergartenteich',58,58,lambda i,j: welle(-3.2+19.4*i/58,-32.8+18.8*j/58,TEICH),'Fjord')
grid_mesh('Emscher',4,166,lambda i,j: (lambda d: welle(emscher(d)+.9*(i/2-1),d,-.3+float(basis(d))))(-48.+.44*j),'Fjord')


def ufer(s, x1, nx):
    """The ground from the edge of the canal out to x1."""
    def punkt(i, j):
        d = DS[j]
        a = 2*kx(d)-reihe(d,.85) if s < 0 else reihe(d,.85)
        x = a+((min(a-8.,x1) if s < 0 else max(a+8.,x1))-a)*(i/nx)**1.12
        return xyz(x,d,gelaende(x,d))
    ob = grid_mesh('Continuous park',nx,len(DS)-1,punkt,'Rasen' if s > 0 else 'Wiese')
    if s < 0:
        ob.data.flip_normals()


ufer(1,33.,92)
ufer(-1,-39.,68)
stein = Random(5)
hang = [(-.34,-.98),(-.16,-.76),(-.02,-.6),(.1,-.5),(.2,-.42),(.29,-.35)]
HS = schritte(DS[0],18.,.225)+schritte(18.4,FERN,.5)
for s in (-1,1):
    def schuettung(i, j):
        o, z = hang[i]
        rau = .05*(0 < i < 5)
        x = reihe(HS[j],o+stein.uniform(-rau,rau))
        return xyz(2*kx(HS[j])-x if s < 0 else x,HS[j],z+float(basis(HS[j]))+stein.uniform(-rau,rau))

    def boeschung(i, j):
        t = i/4
        x = reihe(DS[j],.29+.56*t)
        x = 2*kx(DS[j])-x if s < 0 else x
        return xyz(x,DS[j],gelaende(x,DS[j])-.35*(1-t)**1.3)

    ob, gras = grid_mesh('Canal bank',5,len(HS)-1,schuettung,'Uferstein'), grid_mesh('Bank',4,len(DS)-1,boeschung,'Wiese')
    ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))
    if s < 0:
        ob.data.flip_normals()
        gras.data.flip_normals()


# --- The drum ------------------------------------------------------------------------------

group('10  •  Gasometer')
WAND, BAYS = 9.6, 24                        # top of the shell, sheets round it
ECKEN = [tau*(i+.5)/BAYS for i in range(BAYS)]


def polar(a, r, z):
    return r*cos(a), r*sin(a), z


def reling(b, z, r, h=.17, step=3, m='Geländer'):
    """A railing that follows the corners of the drum."""
    for k in (.5,1.):
        for a,c in zip(ECKEN,ECKEN[1:]+ECKEN[:1]):
            b.tube(polar(a,r,z+k*h),polar(c,r,z+k*h),.011,m,n=3)
    for a,c in zip(ECKEN,ECKEN[1:]+ECKEN[:1]):
        p, q = polar(a,r,z), polar(c,r,z)
        for i in range(step):
            x, y = (p[k]+(q[k]-p[k])*i/step for k in (0,1))
            b.vertical(x,y,z,z+h,.011,m,n=3)


b = city_parts()
lathe(b,0.,0.,[(.1,GR),(WAND,GR)],'Mantel',BAYS,pi/BAYS,caps=False)
b.draw('Gasometer • Mantel',GX,GD,0.)
b = city_parts()
lathe(b,0.,0.,[(-.12,GR+.16),(.09,GR+.16),(.13,GR+.05),(.13,GR-.1)],'Beton',BAYS,pi/BAYS)
for a in ECKEN:                             # I-sections between the sheets
    q = Plot(b,*polar(a,GR,0.),a)
    q.block(.035,0.,(WAND+.1)/2,.09,.03,WAND-.1,'Pfosten')
    q.block(.085,0.,(WAND+.1)/2,.018,.1,WAND-.1,'Pfosten')
for z in (1.62,3.2,4.78,6.36,7.94,9.24):
    lathe(b,0.,0.,[(z-.05,GR-.03),(z-.035,GR+.3),(z,GR+.3),(z+.004,GR-.03)],'Laufgang',BAYS,pi/BAYS,caps=False)
    for a in ECKEN:
        b.tube(polar(a,GR+.26,z-.04),polar(a,GR+.04,z-.27),.016,'Pfosten',n=3)
    reling(b,z,GR+.28)
for i in range(BAYS):                       # a band of windows under the eaves
    a = tau*i/BAYS
    q = Plot(b,*polar(a,GR*cos(pi/BAYS),0.),a+pi/2)
    for u in (-.2,.2):
        tafel(q,u,8.86,.29,.2,'Laufgang',-.01)
        tafel(q,u,8.88,.25,.16,'Fenster hell',-.014)
dach = [(WAND-.06,GR+.02),(WAND-.02,GR+.14),(WAND+.06,GR+.14),(WAND+.1,GR-.02),(WAND+.31,.72*GR),(WAND+.46,.42*GR),(WAND+.53,.2*GR)]
lathe(b,0.,0.,dach,'Gasdach',BAYS,pi/BAYS)
for a in ECKEN:
    for (z,r),(w,s) in zip(dach[3:],dach[4:]):
        b.tube(polar(a,r,z+.01),polar(a,s,w+.01),.016,'Pfosten',n=3)
reling(b,WAND+.06,GR+.09,.2)
TOP = WAND+.6
lathe(b,0.,0.,[(TOP-.14,1.12),(TOP-.1,1.24),(TOP-.03,1.24),(TOP-.02,.4)],'Laufgang',16)       # the platform for visitors
for k in (.11,.21):
    schlauch(b,[(1.2*cos(t),1.2*sin(t),TOP+k-.03) for t in (tau*i/24 for i in range(25))],.012,'Geländer',4)
for i in range(24):
    b.vertical(1.2*cos(tau*i/24),1.2*sin(tau*i/24),TOP-.03,TOP+.18,.011,'Geländer',n=3)
lathe(b,0.,0.,[(TOP-.05,.52),(TOP+.34,.52)],'Mantel',12,caps=False)
lathe(b,0.,0.,[(TOP+.34,.6),(TOP+.4,.6),(TOP+.52,.2),(TOP+.6,.05)],'Gasdach',12)
for i in range(12):
    a = tau*(i+.5)/12
    tafel(Plot(b,*polar(a,.52*cos(pi/12),0.),a+pi/2),0.,TOP+.1,.17,.16,'Fenster hell')
b.vertical(0.,0.,TOP+.55,TOP+1.05,.012,'Stahl weiß',.006,4)

# The stairs climb outside, in a lattice tower on the right.
q = Plot(b,*polar(-.86,GR+.56,0.),-.86+pi/2)
W, L, hoch = .3, .22, 9.7
for u in (-W,W):
    for v in (-L,L):
        q.block(u,v,hoch/2,.045,.045,hoch,'Geländer')
lagen = schritte(0.,hoch,.54)
for i,(z,w) in enumerate(zip(lagen,lagen[1:])):
    s = 1 if i%2 else -1
    for v in (-L,L):
        q.tube((-W,v,w),(W,v,w),.014,'Geländer',n=4)
        q.tube((-s*W,v,z),(s*W,v,w),.011,'Geländer',n=3)
    for u in (-W,W):
        q.tube((u,-L,w),(u,L,w),.014,'Geländer',n=4)
        q.tube((u,-L,z),(u,L,w),.01,'Geländer',n=3)
    v = -.11*s
    q.face([(-s*.2,v-.08,z+.02),(s*.2,v-.08,w+.02),(s*.2,v+.08,w+.02),(-s*.2,v+.08,z+.02)][::s],'Laufgang')
    q.block(s*.25,0.,w,.1,.4,.02,'Laufgang')
    if i%2:
        q.block(.3,-.24,w+.12,.03,.03,.03,'Lampenkopf')
for z in (1.62,3.2,4.78,6.36,7.94,9.24):
    q.block(0.,.33,z-.01,.3,.32,.025,'Laufgang')
q.block(0.,0.,hoch+.02,.68,.52,.04,'Gasdach')

# The way in: a glazed pavilion against the foot of the drum, with its terrace.
q = Plot(b,*polar(-1.42,GR+.42,0.),-1.42+pi/2)
q.block(0.,0.,.27,1.9,.62,.54,'Beton dunkel')
for s,breit in seiten(q,1.9,.62):
    n = max(2,round(breit/.24))
    for k in range(n):
        tafel(s,(k+.5-n/2)*breit/n,.05,breit/n-.03,.4,'Vitrine')
q.block(0.,-.12,.56,2.2,.98,.06,'Signalrot')
for u in (-.95,-.3,.35,.95):
    q.vertical(u,-.5,0.,.54,.016,'Stahl weiß',n=5)
for i in range(4):                          # red lights for the pilots
    b.block(*polar(-pi/2+.9*(i-1.5),GR+.1,WAND+.32),.055,.055,.07,'Warnlicht')
b.block(0.,0.,TOP+1.08,.05,.05,.06,'Warnlicht')
b.draw('Gasometer',GX,GD,0.)


# --- The bridge ----------------------------------------------------------------------------

group('11  •  Slinky Springs to Fame')
BAND = Weg([(-2.7,-20.9,.06),(-1.5,-17.8,.42),(-2.5,-14.4,.92),(-4.2,-11.5,1.36),(-3.5,-8.7,1.68),(-4.5,-6.8,1.9),(-7.2,-6.1,2.),(-10.1,-5.6,1.92),
            (-12.6,-5.7,1.66),(-14.5,-7.6,1.28),(-14.2,-10.3,.86),(-15.3,-12.9,.42),(-17.4,-14.2,.06)])
SPULE, GANG = .62, .2


def rahmen(s):
    """A point of the deck, its direction, the way to the right and the way up."""
    p, q, r = (Vector(BAND.on(t)) for t in (s,s-.12,s+.12))
    t = (r-q).normalized()
    side = t.cross(Vector((0,0,1))).normalized()
    return p, t, side, side.cross(t)


b, n = city_parts(), 18
s0, s1 = 1.5, BAND.length-1.5
punkte = []
for i in range(round((s1-s0)/GANG)*n+1):
    p, t, side, auf = rahmen(s0+GANG*i/n)
    a = tau*i/n
    punkte.append(p+auf*.4+(side*cos(a)+auf*sin(a))*SPULE)
for p,q in zip(punkte,punkte[1:]):
    b.tube(p,q,.027,'Aluminium',n=3)
b.draw('Slinky Springs • Spirale',0,0,0)
b = city_parts()
bunt = ('e4574c','f2a23c','f6d24a','7fb65a','4fa39a','5a93cf','8a6bb4','e07aa6','f3efe6','c9d85c')
felder, ton = schritte(0.,BAND.length,.4), hand.randrange(10)
for a,c in zip(felder,felder[1:]):
    (p,_,u,g), (q,_,v,h) = rahmen(a), rahmen(c)
    ecken = [[tuple(o+w*k*.31+j*z) for k,z in ((-1,-.075),(1,-.075),(1,0.),(-1,0.))] for o,w,j in ((p,u,g),(q,v,h))]
    ton = (ton+hand.choice((1,3,4,7)))%10
    for k,m in ((0,'Beton'),(1,'Beton hell'),(2,bunt[ton]),(3,'Beton hell')):
        b.face([ecken[0][k],ecken[0][(k+1)%4],ecken[1][(k+1)%4],ecken[1][k]],m)
    for s in (-1,1):
        fuss, kopf = p+u*.3*s, p+u*.3*s+g*.25
        b.tube(fuss,kopf,.011,'Stahl',n=3)
        b.tube(kopf,q+v*.3*s+h*.25,.016,'Handlauf',n=4)
        for z in (.09,.17):
            b.tube(fuss+g*z,q+v*.3*s+h*z,.006,'Stahl',n=3)
for s in schritte(2.9,BAND.length-2.9,1.55):
    p, t, side, auf = rahmen(s)
    x, d, z = p
    if abs(x-kx(d)) < halb(d)+.7 or z < .5:
        continue
    fuss = (x,d,gelaende(x,d)-.1)           # raking struts from one footing to both edges of the deck
    for k in (-1,1):
        b.tube((x,d,fuss[2]+.08),tuple(p+side*.27*k-auf*.07),.032,'Stahl weiß',.026,6)
    b.vertical(x,d,fuss[2],fuss[2]+.2,.1,'Beton',.08,8)
for seite in (-1,1):                        # the tall leaning legs beside the canal
    s = min(schritte(8.,24.,.05),key=lambda t: abs(abs(BAND.on(t)[0]-kx(BAND.on(t)[1]))-halb(0.)-.95)+9*((BAND.on(t)[0]-kx(BAND.on(t)[1]))*seite < 0))
    p, t, side, auf = rahmen(s)
    for k in (-1,1):
        x, d = p[0]+seite*.75, p[1]+k*.85
        b.tube((x,d,gelaende(x,d)-.1),tuple(p+side*.3*k*(1 if side[1] > 0 else -1)-auf*.06),.055,'Stahl weiß',.04,8)
        b.vertical(x,d,gelaende(x,d)-.1,gelaende(x,d)+.09,.13,'Beton',.11,8)
b.draw('Slinky Springs to Fame',0,0,0)


# --- The castle ----------------------------------------------------------------------------

group('12  •  Schloss Oberhausen')
SX, SD, ST = 4.7, -9.1, -.436
BREIT, TIEF, TRAUFE = 7.2, 3., 2.5


def fenster(q, u, z, w, h, bogen=False, bank=True):
    """A sash window in a white surround, with its sill."""
    y = -.012
    if bogen:
        n = 8
        for k,m,o in ((.045,'Putz weiß',y),(0.,'Fenster hell' if hand.random() < .45 else 'Fenster',y-.006)):
            r = w/2+k
            q.face([(u-r,o,z),(u+r,o,z)]+[(u+r*cos(pi*i/n),o,z+h-w/2+r*sin(pi*i/n)) for i in range(n+1)],m)
    else:
        tafel(q,u,z-.03,w+.09,h+.08,'Putz weiß',y)
        tafel(q,u,z,w,h,'Fenster hell' if hand.random() < .45 else 'Fenster',y-.006)
    tafel(q,u,z,.014,h,'Putz weiß',y-.01)
    for k in (.36,.7):
        tafel(q,u,z+k*h,w,.013,'Putz weiß',y-.01)
    if bank:
        q.block(u,-.025,z-.03,w+.13,.05,.03,'Putz weiß')


def gauben(q, us, z, tiefe, w=.3, h=.3, m='Schiefer'):
    """Dormers with a little gable, on the front slope of a roof."""
    for u in us:
        q.block(u,tiefe,z+h/2,w,.5,h,'Putz weiß')
        tafel(q,u,z+.05,w-.1,h-.09,'Fenster hell' if hand.random() < .4 else 'Fenster',tiefe-.262)
        q.face([(u-w/2-.04,tiefe-.3,z+h),(u,tiefe-.3,z+h+.15),(u,tiefe+.5,z+h+.15),(u-w/2-.04,tiefe+.5,z+h)],m)
        q.face([(u,tiefe-.3,z+h+.15),(u+w/2+.04,tiefe-.3,z+h),(u+w/2+.04,tiefe+.5,z+h),(u,tiefe+.5,z+h+.15)],m)
        q.face([(u-w/2,tiefe-.25,z+h),(u+w/2,tiefe-.25,z+h),(u,tiefe-.25,z+h+.14)],'Putz weiß')


b = city_parts()
q = Plot(b,SX,SD,0.,ST)
q.block(0.,0.,TRAUFE/2,BREIT,TIEF,TRAUFE,'Putz rosa')
q.block(0.,0.,.05,BREIT+.07,TIEF+.07,.3,'Sockel')
q.block(0.,0.,1.17,BREIT+.05,TIEF+.05,.055,'Putz weiß')
frieze(q,0.,0.,[(TRAUFE-.1,BREIT+.03,TIEF+.03),(TRAUFE-.03,BREIT+.1,TIEF+.1),(TRAUFE+.02,BREIT+.26,TIEF+.26),(TRAUFE+.06,BREIT+.28,TIEF+.28)],'Putz weiß')
a, c = BREIT/2+.1, TIEF/2+.1
rings(q,[[(-a,-c,TRAUFE+.055),(a,-c,TRAUFE+.055),(a,c,TRAUFE+.055),(-a,c,TRAUFE+.055)],
         [(-a+1.25,-.03,TRAUFE+1.02),(a-1.25,-.03,TRAUFE+1.02),(a-1.25,.03,TRAUFE+1.02),(-a+1.25,.03,TRAUFE+1.02)]],'Schiefer',False)
q.block(0.,0.,TRAUFE+1.03,2*a-2.5,.09,.04,'Blechdach')
for u in (-2.35,-1.1,1.1,2.35):
    q.block(u,.42,TRAUFE+.98,.3,.24,.62,'Klinker')
    q.block(u,.42,TRAUFE+1.31,.36,.3,.05,'Beton')
RIS = 3.1                                   # the middle of the garden front stands out under its pediment
front = Plot(q,0.,-TIEF/2)
front.block(0.,-.02,TRAUFE/2+.02,RIS,.34,TRAUFE+.04,'Putz rosa')
front.block(0.,-.03,.05,RIS+.06,.38,.3,'Sockel')
front.block(0.,-.03,1.17,RIS+.05,.37,.055,'Putz weiß')
front.block(0.,-.05,TRAUFE+.02,RIS+.16,.5,.09,'Putz weiß')
polygon(front,[(-RIS/2-.06,TRAUFE+.06),(RIS/2+.06,TRAUFE+.06),(0.,TRAUFE+.74)],-.2,.8,'Putz rosa')
for s in (-1,1):
    u = s*(RIS/2+.14)
    ring = [(u,TRAUFE+.06),(0.,TRAUFE+.81),(0.,TRAUFE+.72),(u-s*.2,TRAUFE+.06)]
    polygon(front,ring if s < 0 else ring[::-1],-.27,.12,'Putz weiß')
    front.face([(s*(RIS/2+.16),-.28,TRAUFE+.06),(0.,-.28,TRAUFE+.82),(0.,1.3,TRAUFE+.82),(s*(RIS/2+.16),1.3,TRAUFE+.06)][::-s],'Schiefer')
lathe(Plot(front,0.,-.215,TRAUFE+.33,0.),0.,0.,[(-.13,.1),(0.,.17),(.13,.1)],'Gold',10,stretch=.12)
mitte = Plot(front,0.,-.19)
for k in range(6):                          # white pilasters through both floors
    u = (k-2.5)*RIS/5.08
    mitte.block(u,-.02,.2+(TRAUFE-.36)/2,.11,.05,TRAUFE-.36,'Putz weiß')
    mitte.block(u,-.03,TRAUFE-.17,.17,.08,.07,'Putz weiß')
    mitte.block(u,-.03,.24,.16,.08,.1,'Putz weiß')
for k in range(5):
    u = (k-2)*RIS/5.08
    fenster(mitte,u,.24,.32,.78,True,False)
    fenster(mitte,u,1.32,.3,.62)
    tafel(mitte,u,2.1,.26,.2,'Fenster')
for s in (-1,1):
    for k in range(3):
        u = s*(RIS/2+.36+.6*k)
        fenster(front,u,.38,.28,.6)
        fenster(front,u,1.32,.28,.62)
        fenster(front,u,2.1,.24,.18,False,False)
    front.block(s*(BREIT/2-.07),-.015,TRAUFE/2+.05,.16,.05,TRAUFE-.2,'Putz weiß')
gauben(q,(-2.7,-1.95,1.95,2.7),TRAUFE+.2,-1.08)
for s,breit in seiten(q,BREIT,TIEF)[1:3]:
    for k in range(4):
        u = (k-1.5)*.68
        fenster(s,u,.38,.28,.6)
        fenster(s,u,1.32,.28,.62)
        fenster(s,u,2.1,.24,.18,False,False)
    for t in (-1,1):
        s.block(t*(breit/2-.07),-.015,TRAUFE/2+.05,.16,.05,TRAUFE-.2,'Putz weiß')
for s in (-1,1):                            # lower wings on both sides of the court
    w = Plot(q,s*2.86,TIEF/2+2.9)
    w.block(0.,0.,.72,1.65,5.9,1.44,'Putz rosa')
    w.block(0.,0.,.05,1.71,5.96,.28,'Sockel')
    frieze(w,0.,0.,[(1.36,1.68,5.93),(1.42,1.84,6.1),(1.47,1.86,6.12)],'Putz weiß')
    walmdach(w,1.65,5.9,1.47,.74,'Schiefer')
    aussen = seiten(w,1.65,5.9)[2 if s > 0 else 1][0]
    for k in range(8):
        fenster(aussen,(k-3.5)*.68,.36,.28,.66)
        if k%2:
            gauben(aussen,((k-3.5)*.68,),1.56,.3,.26,.24)
    ende = seiten(w,1.65,5.9)[3][0]
    for u in (-.45,0.,.45):
        fenster(ende,u,.36,.28,.66)
    w.block(0.,1.4,2.2,.24,.24,.4,'Klinker')
    w.block(0.,-1.2,2.2,.24,.24,.4,'Klinker')
q.block(0.,TIEF/2+.95,.95,2.7,1.7,1.9,'Vitrine')                       # the glass hall on the court
for u in schritte(-1.35,1.35,.45):
    q.block(u,TIEF/2+1.81,.95,.04,.04,1.92,'Stahl weiß')
q.block(0.,TIEF/2+.95,1.92,2.9,1.95,.05,'Stahl weiß')
b.draw('Schloss Oberhausen',0,0,0)


# --- Ships, roads and rails ----------------------------------------------------------------

group('13  •  Schiffe')


def rumpf(q, halt, m, unten='Unterwasser', oberseite=None):
    """A hull from (u, half width, keel, waterline, deck) sections."""
    rows = [[(u,-w,hi),(u,-w,mid),(u,-.8*w,lo),(u,.8*w,lo),(u,w,mid),(u,w,hi)] for u,w,lo,mid,hi in halt]
    for p,r in zip(rows,rows[1:]):
        for k in range(5):
            q.face([p[k],p[k+1],r[k+1],r[k]],m if k in (0,4) else unten)
        q.face([p[0],r[0],r[5],p[5]],oberseite or m)
    q.face(rows[0],m)
    q.face(rows[-1][::-1],m)


def auf_kanal(b, d, o, turn=0.):
    """Axes on the water: -u leads down the canal towards the viewer."""
    return Plot(b,float(kx(d))+o,d,WASSER+float(basis(d)),atan2(1.,.2235+.02*max(0.,-16.-d))+turn)


def frachter(b, d, o, lang, turn=0.):
    """A motor barge that carries coal. The bow points along -u, the wheelhouse stands at the stern."""
    q, h = auf_kanal(b,d,o,turn), lang/2
    rumpf(q,[(-h,.08,-.05,.12,.42),(-h+.3,.32,-.1,.08,.38),(-h+.8,.5,-.1,.05,.32),(-h+1.4,.52,-.1,.05,.29),(h-1.1,.52,-.1,.05,.29),(h-.4,.48,-.1,.05,.32),(h,.34,-.05,.08,.36)],
          'Rumpf schwarz','Unterwasser','Stahl dunkel')
    for s in (-1,1):
        q.block(-.1*h,s*.42,.36,1.5*h,.03,.16,'Signalrot')
    for u in (-.85*h,.65*h):
        q.block(u,0.,.36,.03,.86,.16,'Signalrot')
    for i in range(5):                      # heaps of coal in the hold
        lathe(q,(-.7+.3*i)*h,0.,[(.3,.52),(.42,.38),(.5+.03*(i%2),.08)],'Kohle',9,.3*i,stretch=.78)
    q.block(-.1*h,0.,.33,1.5*h,.82,.04,'Kohle')
    q.block(h-.72,0.,.42,.86,.76,.22,'Schiffsweiß')
    q.block(h-.72,0.,.54,.94,.84,.03,'Schiffsblau')
    q.block(h-.66,0.,.66,.46,.58,.22,'Schiffsweiß')
    for s,breit in seiten(Plot(q,h-.66,0.),.46,.58):
        for k in (-.5,.5):
            tafel(s,k*.48*breit,.63,.38*breit,.1,'Fenster hell',-.008)
    q.block(h-.66,0.,.785,.58,.7,.03,'Schiffsblau')
    q.vertical(h-.5,0.,.78,1.12,.01,'Stahl weiß',n=4)
    q.vertical(-h+.55,0.,.3,.85,.012,'Stahl weiß',n=4)
    q.block(-h+.55,0.,.86,.045,.045,.045,'Lampenkopf')
    q.block(h-.02,0.,.55,.02,.012,.36,'Stahl weiß')
    q.block(h+.09,0.,.66,.22,.01,.13,'Gold')


def ausflugsschiff(b, d, o, turn=0.):
    """The white excursion boat, with an awning on its upper deck."""
    q = auf_kanal(b,d,o,turn)
    rumpf(q,[(-2.5,.14,0.,.14,.44),(-2.1,.38,-.05,.1,.38),(-1.5,.5,-.05,.08,.36),(2.,.5,-.05,.08,.34),(2.4,.38,-.05,.1,.36)],'Schiffsweiß','Schiffsblau','Holz')
    q.block(.2,0.,.49,3.5,.78,.28,'Schiffsweiß')
    for s,breit in seiten(Plot(q,.2,0.),3.5,.78):
        m = max(2,round(breit/.27))
        for k in range(m):
            tafel(s,(k+.5-m/2)*breit/m,.42,.2,.15,'Fenster hell' if hand.random() < .6 else 'Fenster',-.008)
    q.block(.2,0.,.645,3.8,.9,.03,'Schiffsweiß')
    q.block(-1.05,0.,.76,.5,.5,.22,'Schiffsweiß')
    tafel(Plot(q,-1.31,0.,0.,-pi/2),0.,.72,.42,.11,'Fenster',-.008)
    q.block(.75,0.,1.02,2.1,.78,.025,'Schiffsblau')
    for u in (-.25,.75,1.75):
        for v in (-.35,.35):
            q.vertical(u,v,.65,1.01,.011,'Stahl weiß',n=4)
    for v in (-.43,.43):
        q.tube((-.8,v,.83),(2.,v,.83),.008,'Stahl weiß',n=4)
    for i in range(7):
        q.block(-.1+.3*i,.18*(-1)**i,.72,.12,.3,.1,'Holz')


def yacht(b, x, d, turn, k=1., m='Schiffsweiß', mast=True):
    q = Plot(b,x,d,WASSER+float(basis(d)),turn,k)
    rumpf(q,[(-.62,.03,0.,.08,.2),(-.3,.15,-.02,.05,.17),(.3,.18,-.02,.05,.15),(.6,.14,-.01,.06,.15)],m,'Schiffsblau','Holz')
    q.block(.08,0.,.2,.5,.2,.1,'Schiffsweiß')
    if mast:
        q.vertical(-.06,0.,.15,1.35,.011,'Stahl weiß',.007,4)
        q.tube((-.05,0.,.36),(.5,0.,.34),.026,'Schiffsblau',n=5)
        q.tube((-.6,0.,.2),(-.06,0.,1.3),.004,'Stahl',n=3)
        q.tube((.58,0.,.16),(-.06,0.,1.3),.004,'Stahl',n=3)


schaum = surface('Schaum','eef4f2',.6)
b, gischt = city_parts(), city_parts()
for d,o,lang,turn,art in ((1.6,-.42,7.2,0.,1),(-17.2,.25,5.,pi,0)):
    (frachter(b,d,o,lang,turn) if art else ausflugsschiff(b,d,o,turn))
    q = auf_kanal(gischt,d,o,turn)
    for j in range(46):                     # broken wash along the hull and astern
        u, s = hand.uniform(-.5,1.25)*lang, hand.choice((-1,1))
        v = s*(.55+max(0.,u/lang+.5)*.34)+hand.uniform(-.09,.09)
        l, w = hand.uniform(.1,.3), hand.uniform(.012,.035)
        if u < .5*lang or hand.random() < .8:
            v = v if u < .5*lang else hand.uniform(-.5,.5)
            q.face([(u-l,v,.032),(u,v-w,.032),(u+l,v+.3*w,.032),(u,v+w,.032)],schaum)
b.draw('Schiffe',0,0,0)
gischt.draw('Kielwasser',0,0,0).visible_shadow = False

b = city_parts()
for i in range(9):                          # the marina: jetties and yachts in the widened canal
    d = 24.6+.85*i
    x0 = float(kx(d)+halb(d)*schraeg(d))
    if i%3 == 0:
        q = Plot(b,x0-1.05,d,WASSER+float(basis(d))+.14,.35)
        q.block(0.,0.,0.,2.4,.16,.05,'Holz')
        for u in (-1.,0.,1.):
            q.vertical(u,.1,-.3,.22,.03,'Holz dunkel',n=5)
    yacht(b,x0-1.-.35*(i%2),d+.34,.35+hand.uniform(-.1,.1),hand.uniform(.85,1.1),hand.choice(('Schiffsweiß','Schiffsweiß','Schiffsblau','Signalrot')),i%4 != 1)
    yacht(b,2*float(kx(d))-x0+.9*schraeg(d),d,.35+pi+hand.uniform(-.1,.1),hand.uniform(.8,1.),'Schiffsweiß',i%3 != 1)
b.draw('Marina',0,0,0)

group('14  •  Straßen und Stadtbahn')
ALLEE = Weg([(33.,-17.6),(25.,-11.2),(17.6,-7.),(12.6,-4.),(9.7,-.6),(8.7,4.),(9.1,10.),(10.6,16.),(13.,19.6)])
ARENAWEG = Weg([(9.4,.4),(12.,-.6),(17.,.3),(24.,.6),(34.,-1.)])
b = city_parts()
for weg,w,s1 in ((ALLEE,.5,None),(ARENAWEG,.42,None)):
    band(b,weg,-w-.36,-w,'Pflaster',.6,.055,0.,s1)
    band(b,weg,w,w+.36,'Pflaster',.6,.055,0.,s1)
    band(b,weg,-w,w,'Asphalt',.6,.035,0.,s1,2)
b.draw('Road bed',0,0,0)
b = city_parts()
for weg in (ALLEE,ARENAWEG):
    for s in schritte(.6,weg.length-.6,.62):
        band(b,weg,-.012,.012,'Putz weiß',.2,.045,s,s+.28)
b.draw('Fahrbahnmarkierung',0,0,0)


def auto(b, x, d, z, turn, m, k=1.):
    """A small parked car."""
    q = Plot(b,x,d,z,turn,k)
    rings(q,[[(-.21,-.08,.03),(.21,-.08,.03),(.21,.08,.03),(-.21,.08,.03)],[(-.215,-.088,.075),(.215,-.088,.075),(.215,.088,.075),(-.215,.088,.075)],
             [(-.2,-.08,.105),(.2,-.08,.1),(.2,.08,.1),(-.2,.08,.105)]],m)
    rings(q,[[(-.17,-.074,.1),(.09,-.074,.1),(.09,.074,.1),(-.17,.074,.1)],[(-.12,-.06,.16),(.03,-.06,.16),(.03,.06,.16),(-.12,.06,.16)]],'Fenster')
    q.block(-.045,0.,.163,.14,.115,.008,m)
    for u in (-.13,.13):
        q.block(u,0.,.03,.075,.176,.06,'Stahl dunkel')
    for v in (-.055,.055):
        q.block(.214,v,.075,.01,.035,.022,'Lampenkopf')
        q.block(-.214,v,.078,.01,.035,.022,'Warnlicht')


lacke = ('b7bbbf','e9e8e4','2f3a48','9c2f2a','3f6d9a','5c6066','c8a24a','e9e8e4','20262c','48685a')
b, r = city_parts(), Random(46)
for weg,w,s0,s1 in ((ALLEE,.25,3.,ALLEE.length-3.),(ARENAWEG,.21,2.2,ARENAWEG.length-2.)):
    for s in (-1,1):
        e = s0+r.random()
        while e < s1:
            x, d, h = weg.at(e,s*w)
            auto(b,x,d,gelaende(x,d)+.03,h if s > 0 else h+pi,r.choice(lacke),1.05-.012*max(-10.,min(10.,d)))
            e += r.uniform(1.6,6.)
b.draw('Autos',0,0,0)

TRASSE = Weg([(33.,24.8),(26.,20.8),(18.5,17.4),(11.5,15.5),(5.,14.7),(-1.,15.),(-7.,16.7),(-13.5,19.8),(-21.,25.),(-29.,31.4)])


def fahrweg(s, u=0.):
    """A point of the elevated track, with its heading."""
    x, d, h = TRASSE.at(s,u)
    return x, d, 1.02+float(basis(d)), h


b = city_parts()
stationen = schritte(0.,TRASSE.length,.7)
for r0,r1 in zip(stationen,stationen[1:]):
    def quer(s):
        return [(x,d,z+w) for u,w in ((-.5,.1),(-.5,-.05),(-.24,-.2),(.24,-.2),(.5,-.05),(.5,.1),(.43,.1),(.43,0.),(-.43,0.),(-.43,.1)) for x,d,z,_ in (fahrweg(s,u),)]
    p, q = quer(r0), quer(r1)
    for k in range(10):
        b.face([p[k],p[(k+1)%10],q[(k+1)%10],q[k]],'Beton hell' if k != 7 else 'Asphalt')
    for u in (-.33,-.13,.13,.33):
        a, c = fahrweg(r0,u), fahrweg(r1,u)
        b.tube((a[0],a[1],a[2]+.012),(c[0],c[1],c[2]+.012),.012,'Stahl',n=3)
for s in schritte(1.2,TRASSE.length-1.2,2.3):
    x, d, z, h = fahrweg(s)
    if vom_kanal(x,d) > .5 and abs(x-emscher(d)) > 1.3 and ALLEE.near(x,d) > .8:
        q = Plot(b,x,d,0.,h)
        g = gelaende(x,d)
        q.block(0.,0.,(g-.1+z-.2)/2,.2,.42,z-.1-g,'Beton hell')
        q.block(0.,0.,z-.25,.26,.7,.12,'Beton hell')
for s in schritte(.8,TRASSE.length-.8,2.):  # masts and the contact wire
    x, d, z, h = fahrweg(s)
    q = Plot(b,x,d,z,h)
    q.vertical(0.,0.,0.,.62,.016,'Stahl dunkel',n=5)
    q.tube((0.,-.3,.56),(0.,.3,.56),.009,'Stahl dunkel',n=3)
for u in (-.23,.23):
    draht = [fahrweg(s,u) for s in schritte(.8,TRASSE.length-.8,1.)]
    for a,c in zip(draht,draht[1:]):
        b.tube((a[0],a[1],a[2]+.55),(c[0],c[1],c[2]+.55),.004,'Stahl dunkel',n=3)
HALT = 13.6                                 # the stop, under two curved roofs of glass
for s in schritte(HALT,HALT+4.2,.7):
    x, d, z, h = fahrweg(s)
    q = Plot(b,x,d,z,h)
    for k in (-1,1):
        q.vertical(0.,.6*k,-.02,.44,.022,'Stahl weiß',n=5)
        q.tube((0.,.6*k,.42),(0.,.14*k,.66),.018,'Stahl weiß',n=4)
for a,c in zip(schritte(HALT-.3,HALT+4.5,.6),schritte(HALT-.3,HALT+4.5,.6)[1:]):
    for k in (-1,1):
        bogen = [(.86,.36),(.66,.48),(.4,.6),(.12,.67)]
        for (u,w),(v,t) in zip(bogen,bogen[1:]):
            ecken = [(*fahrweg(e,k*o)[:2],fahrweg(e,k*o)[2]+y) for e,o,y in ((a,u,w),(c,u,w),(c,v,t),(a,v,t))]
            b.face(ecken[::k],'Glasdach')
        ecken = [(*fahrweg(e,k*o)[:2],fahrweg(e,k*o)[2]+.02) for e,o in ((a,.44),(a,.95),(c,.95),(c,.44))]
        b.face(ecken[::-k],'Pflaster')
        unten = [(*fahrweg(e,k*o)[:2],fahrweg(e,k*o)[2]-w) for e,o,w in ((a,.95,.12),(c,.95,.12),(c,.95,-.02),(a,.95,-.02))]
        b.face(unten[::k],'Beton hell')
b.draw('Stadtbahntrasse',0,0,0)


def bahn(b, s, u, farbe='Signalrot', teile=5):
    """An articulated tram that follows the track."""
    for i in range(teile):
        a, c = fahrweg(s+.78*i,u), fahrweg(s+.78*(i+1)-.06,u)
        h = atan2(c[1]-a[1],c[0]-a[0])
        q, l = Plot(b,(a[0]+c[0])/2,(a[1]+c[1])/2,(a[2]+c[2])/2,h), hypot(c[0]-a[0],c[1]-a[1])
        spitz = .1 if i in (0,teile-1) else 0.
        q.block(0.,0.,.1,l,.24,.12,farbe)
        q.block(0.,0.,.225,l-spitz,.236,.15,'Schiffsweiß')
        q.block(0.,0.,.315,l-spitz-.05,.2,.035,'Stahl')
        for w in (-1,1):
            p = Plot(q,0.,.118*w,0.,0. if w < 0 else pi)
            for k in range(3):
                tafel(p,(k-1)*l*.31,.165,l*.27,.11,'Fenster hell',-.006)
        if i in (0,teile-1):
            w = -1 if i == 0 else 1
            tafel(Plot(q,w*(l-spitz)/2,0.,0.,w*pi/2),0.,.165,.2,.12,'Fenster',-.006)
        if i == teile//2:
            q.tube((-.12,0.,.33),(.05,0.,.5),.008,'Stahl dunkel',n=3)
            q.tube((.05,0.,.5),(-.08,0.,.55),.008,'Stahl dunkel',n=3)


b = city_parts()
bahn(b,21.6,-.23)
bahn(b,38.6,.23,'Signalrot')
b.draw('Straßenbahn',0,0,0)


# --- Neue Mitte, the stadium and the colonies ----------------------------------------------

group('15  •  Neue Mitte')


def oval(w, l, z, k=1., n=48, e=.62):
    """A rounded rectangle, CCW from above."""
    def f(t):
        return abs(t)**e*(1 if t > 0 else -1)
    return [(.5*w*k*f(cos(tau*i/n)),.5*l*k*f(sin(tau*i/n)),z) for i in range(n)]


AX, AD, AT = 15.6, 6.6, -.12                # the arena
b = city_parts()
q = Plot(b,AX,AD,0.,AT)
w, l, h = 7.4, 5.8, 1.9
rings(q,[oval(w,l,z,k) for z,k in ((-.1,.95),(.42,.95),(.44,.97))],'Beton',False)
rings(q,[oval(w,l,z,k) for z,k in ((.44,.95),(1.36,.985))],'Arenaglas',False)
rings(q,[oval(w,l,z,k) for z,k in ((1.34,1.04),(1.4,1.06),(1.52,1.06),(1.58,1.02))],'Stahl weiß')
rings(q,[oval(w,l,z,k) for z,k in ((1.58,.99),(1.74,.86),(1.9,.6),(1.96,.3))],'Blechdach')
u0, u1 = oval(w,l,.44,.958), oval(w,l,1.36,.995)
for i in range(48):                         # fins in front of the glass
    q.tube(u0[i],u1[i],.018,'Stahl weiß',n=4)
for k in (.62,.8):
    p = oval(w,l,.44+.92*k*.5,.968+.01*k)
    for i in range(48):
        q.tube(p[i],p[(i+1)%48],.01,'Stahl weiß',n=3)
for i in range(0,48,4):                     # ribs on the roof
    d_ = [oval(w,l,z+.012,k)[i] for z,k in ((1.58,.99),(1.74,.86),(1.9,.6),(1.96,.3))]
    for a,c in zip(d_,d_[1:]):
        q.tube(a,c,.02,'Stahl',n=3)
for u,v in ((-1.2,.4),(.9,-.5),(.2,.9),(1.6,.8)):
    q.block(u,v,1.98,.5,.34,.16,'Stahl')
p = Plot(q,-1.9,-l*.475,0.,.05)             # the foyer towards the road
p.block(0.,0.,.42,2.2,.7,.84,'Vitrine')
p.block(0.,-.1,.87,2.6,1.,.06,'Stahl weiß')
for u in schritte(-1.1,1.1,.36):
    p.block(u,-.355,.42,.03,.03,.84,'Stahl weiß')
b.draw('Arena',0,0,0)
b = city_parts()
q = Plot(b,AX,AD,0.,AT)
q.face(oval(w+2.6,l+2.4,.05),'Pflaster')
b.draw('Gravel',0,0,0)

PARK = (23.2,6.,-.1)                        # parking beside the arena
b, r = city_parts(), Random(12)
q = Plot(b,*PARK[:2],0.,PARK[2])
q.block(1.6,0.,0.,7.6,8.6,.09,'Asphalt')
for v in (-3.6,-1.9,-.2,1.5,3.2):
    q.block(1.6,v+.32,.07,7.,.1,.06,'Beet')
    for i in range(17):
        u = -1.4+.38*i
        q.face([(u,v-.32,.05),(u+.015,v-.32,.05),(u+.015,v+.24,.05),(u,v+.24,.05)],'Putz weiß')
        if r.random() < .8:
            auto(q,u+.2,v-.03,.045,pi/2+pi*r.randint(0,1),r.choice(lacke),.94)
b.draw('Parkplatz',0,0,0)

CX, CD, CT = 15.6, 23.4, -.06               # the shopping centre
b, r = city_parts(), Random(96)
q = Plot(b,CX,CD,float(basis(CD))-.05,CT)
W, L, H = 12.6, 4.2, 1.3
q.block(0.,0.,H/2,W,L,H,'Putz creme')
q.block(0.,0.,H+.02,W+.1,L+.1,.07,'Putz weiß')
q.block(0.,.3,H+.05,W-.3,L-.9,.04,'Kiesdach')
for k in range(18):                         # bays of brick and glass along the promenade
    u = (k-8.5)*.7
    hoch_ = H+r.choice((0.,.12,.22,.3))
    m = r.choice(('Klinker','Klinker hell','Putz ocker','Putz creme','Putz weiß','Klinker dunkel'))
    q.block(u,-L/2-.05,hoch_/2,.66,.16,hoch_,m)
    p = Plot(q,u,-L/2-.13)
    if k%4 == 2:
        polygon(p,[(-.36,hoch_),(.36,hoch_),(0.,hoch_+.24)],0.,.1,m)
    tafel(p,0.,.04,.5,.42,'Vitrine')
    p.block(0.,-.06,.52,.6,.18,.035,r.choice(('Signalrot','Schiffsblau','Gold','Stahl weiß','Hecke')))
    for s in (-1,1):
        tafel(p,s*.15,.72,.2,.32,'Fenster hell')
for s in (-1,1):                            # the glazed mall under its gabled roof
    q.face([(-W/2+.6,s*.55,H+.06),(W/2-.6,s*.55,H+.06),(W/2-.6,0.,H+.62),(-W/2+.6,0.,H+.62)][::-s],'Glasdach')
    for u in schritte(-W/2+.6,W/2-.6,.5):
        q.tube((u,s*.55,H+.06),(u,0.,H+.63),.014,'Stahl weiß',n=3)
q.tube((-W/2+.6,0.,H+.63),(W/2-.6,0.,H+.63),.02,'Stahl weiß',n=4)
for u,rad,h in ((-5.2,1.,.95),(1.2,.86,.8)):     # its two glass domes
    p = Plot(q,u,-.35)
    lathe(p,0.,0.,[(0.,rad),(H+.3,rad)],'Klinker hell',20,caps=False)
    for i in range(20):
        a = tau*(i+.5)/20
        tafel(Plot(p,rad*cos(pi/20)*cos(a),rad*cos(pi/20)*sin(a),0.,a+pi/2),0.,.5,.28,H-.32,'Vitrine')
    kuppel = [(H+.3,rad*1.05),(H+.3+.38*h,rad*.93),(H+.3+.72*h,rad*.68),(H+.3+.94*h,rad*.32),(H+.3+h,.12)]
    lathe(p,0.,0.,kuppel,'Glasdach',20)
    for i in range(20):
        a = tau*i/20
        for (z,o),(t,e) in zip(kuppel,kuppel[1:]):
            p.tube((o*cos(a),o*sin(a),z),(e*cos(a),e*sin(a),t),.011,'Stahl weiß',n=3)
    for z,o in kuppel[:3]:
        ring = [(o*cos(tau*i/20),o*sin(tau*i/20),z) for i in range(20)]
        for i in range(20):
            p.tube(ring[i],ring[(i+1)%20],.011,'Stahl weiß',n=3)
    p.vertical(0.,0.,H+.3+h,H+.3+h+.5,.02,'Stahl weiß',.008,5)
b.draw('Centro',0,0,0)
b = city_parts()
q = Plot(b,CX-.4,CD-L/2-1.75,float(basis(CD-3.6))-.02,CT)
q.block(0.,.55,0.,12.6,2.6,.05,'Pflaster')
for k in range(13):                         # the promenade with its restaurants
    u, m = (k-6)*.92, ('Putz ocker','Putz rosa','Putz weiß','Klinker hell','Putz creme')[k%5]
    if k in (4,9):
        continue
    p = Plot(q,u,0.)
    p.block(0.,0.,.26,.8,.62,.5,m)
    if k%3:
        satteldach(p,.8,.62,.51,.26,('Pfannen','Schiefer','Pfannen alt')[k%3],m)
    else:
        p.block(0.,0.,.53,.86,.68,.05,'Putz weiß')
    f = Plot(p,0.,-.31)
    for s in (-1,1):
        tafel(f,s*.2,.05,.3,.3,'Vitrine')
    f.face([(-.38,-.01,.4),(.38,-.01,.4),(.38,-.28,.32),(-.38,-.28,.32)][::-1],('Signalrot','Schiffsblau','Gold')[k%3])
    for s in (-.24,.24):
        lathe(f,s,-.52,[(.24,.19),(.32,.02)],('Schiffsweiß','Signalrot','Gold')[(k+(s > 0))%3],7)
        f.vertical(s,-.52,0.,.3,.008,'Holz',n=4)
b.draw('Centro • Promenade',0,0,0)
b = city_parts()                            # the store of the Gutehoffnungshütte by Peter Behrens
q = Plot(b,23.6,28.6,float(basis(28.6))-.05,-.14)
for u,v,w,l,h,n in ((0.,0.,5.6,1.7,1.75,4),(-1.5,.05,1.1,1.75,2.5,5),(1.5,.05,1.1,1.75,2.5,5),(0.,.2,2.2,1.4,2.15,4),(3.6,-.1,1.8,2.1,.95,2)):
    q.block(u,v,h/2,w,l,h,'Klinker dunkel')
    q.block(u,v,h+.02,w+.14,l+.14,.05,'Beton hell')
    for p,breit in seiten(Plot(q,u,v),w,l)[:3]:
        for k in range(n):                  # ribbons of glass under white slabs
            z = .16+k*(h-.1)/n
            tafel(p,0.,z,breit-.16,.2,'Fenster hell' if (k+round(u))%2 else 'Fenster',-.01)
            for i in range(1,round(breit/.2)):
                tafel(p,-breit/2+i*breit/round(breit/.2),z,.018,.2,'Klinker dunkel',-.014)
            p.block(0.,-.03,z+.215,breit-.06,.08,.022,'Beton hell')
b.draw('Peter-Behrens-Bau',0,0,0)
b = city_parts()
q = Plot(b,26.2,22.4,float(basis(22.4))-.05,-.02)
for k in range(4):                          # the car park of the shopping centre
    q.block(0.,0.,.2+.36*k,5.,2.6,.1,'Beton hell')
    q.block(0.,0.,.35+.36*k,4.7,2.2,.2,'Stahl dunkel')
b.draw('Parkhaus',0,0,0)

group('16  •  Stadion Niederrhein')
def neben(d, o, z=0., turn=0.):
    """Axes beside the canal, o metres left of its middle. u runs along the water."""
    return float(kx(d))-o, d, z, atan2(1.,.2235)+turn


b = city_parts()
q = Plot(b,*neben(9.2,5.75))
q.block(0.,0.,0.,5.9,4.1,.08,'Pflaster')
for i in range(8):                          # the pitch, mown in stripes
    q.face([(-2.3+.575*i,-1.45,.06),(-2.3+.575*(i+1),-1.45,.06),(-2.3+.575*(i+1),1.45,.06),(-2.3+.575*i,1.45,.06)],('Rasen','Hecke')[i%2])
for u0,v0,u1,v1 in ((-2.2,-1.36,2.2,-1.36),(-2.2,1.36,2.2,1.36),(-2.2,-1.36,-2.2,1.36),(2.2,-1.36,2.2,1.36),(0.,-1.36,0.,1.36)):
    q.block((u0+u1)/2,(v0+v1)/2,.065,abs(u1-u0)+.03,abs(v1-v0)+.03,.006,'Putz weiß')
for s in (-1,1):
    for v in (-.5,.5):
        q.block(s*1.95,v,.065,.5,.02,.006,'Putz weiß')
    q.block(s*1.7,0.,.065,.02,1.,.006,'Putz weiß')
    for v in (-.17,.17):
        q.vertical(s*2.2,v,.06,.2,.01,'Putz weiß',n=4)
    q.tube((s*2.2,-.17,.2),(s*2.2,.17,.2),.01,'Putz weiß',n=4)
for i in range(24):
    a, c = tau*i/24, tau*(i+1)/24
    q.tube((.38*cos(a),.38*sin(a),.066),(.38*cos(c),.38*sin(c),.066),.009,'Putz weiß',n=3)
r = Random(1904)
for p,breit,dachhoch in ((Plot(q,0.,-1.62,0.,0.),4.7,1.),(Plot(q,0.,1.62,0.,pi),4.7,1.25),(Plot(q,-2.46,0.,0.,-pi/2),2.9,.95),(Plot(q,2.46,0.,0.,pi/2),2.9,.95)):
    p = Plot(p,0.,0.,0.,pi)                 # a stand: rows that climb away from the pitch, and a roof over them
    for k in range(6):
        p.block(0.,.09+.1*k,.05+.05*k,breit,.1,.1+.1*k,'Signalrot' if k%2 else 'Beton hell')
        for i in range(round(breit*5)):
            if r.random() < .5:
                p.block(-breit/2+.1+i*.2+r.uniform(-.03,.03),.09+.1*k,.17+.1*k,.05,.04,.09,r.choice(('c9503f','f1e6d2','c9503f','eff0ea','39506a','8a2f2a')))
    p.face([(-breit/2-.05,-.02,dachhoch+.02),(breit/2+.05,-.02,dachhoch+.02),(breit/2+.05,.82,dachhoch-.12),(-breit/2-.05,.82,dachhoch-.12)],'Stahl weiß')
    p.face([(-breit/2-.05,-.02,dachhoch),(breit/2+.05,-.02,dachhoch),(breit/2+.05,.82,dachhoch-.14),(-breit/2-.05,.82,dachhoch-.14)][::-1],'Stahl')
    p.block(0.,-.02,dachhoch+.01,breit+.1,.03,.1,'Signalrot')
    p.face([(-breit/2,.68,0.),(breit/2,.68,0.),(breit/2,.68,dachhoch-.12),(-breit/2,.68,dachhoch-.12)][::-1],'Beton hell')
    for u in schritte(-breit/2+.1,breit/2-.1,.9):
        p.vertical(u,.7,0.,dachhoch-.12,.02,'Stahl',n=4)
MASTEN = [(s*2.9,t*2.2) for s in (-1,1) for t in (-1,1)]
for u,v in MASTEN:                          # floodlight masts
    q.vertical(u,v,0.,2.5,.045,'Stahl',.025,6)
    p = Plot(q,u,v,2.5,atan2(-u,v) if v else 0.)
    p.block(0.,0.,.1,.5,.05,.34,'Stahl dunkel')
    for i in range(4):
        for k in range(3):
            for y in (-.03,.03):
                p.block((i-1.5)*.115,y,.0+.1*k,.075,.02,.065,'Lampenkopf')
b.draw('Stadion Niederrhein',0,0,0)

group('17  •  Siedlung Eisenheim')


ziegel = [bd._matter(t,town.haze,town.sky,shade=.84,grain=1.2) for t in ('a65c45','b0705a','96513e','b98a6c')]
deckung = [bd._matter(t,town.haze,town.sky) for t in ('8a4f3e','75564e','a05a44','5f6066')]


def zeilenhaus(b, x, d, turn, k, r):
    """Workers' houses for four families: brick, a gabled roof and small dormers."""
    q = Plot(b,x,d,gelaende(x,d)-.02,turn,k)
    w, l, h = 1.5, .86, r.choice((.56,.62,.62))
    wand, dach_ = r.choice(ziegel), r.choice(deckung)
    q.block(0.,0.,h/2,w,l,h,wand)
    satteldach(q,w,l,h,.44,dach_,wand)
    for p,breit in seiten(q,w,l):
        n = 6 if breit > 1. else 2
        for i in range(n):
            u = (i+.5-n/2)*breit/n*(.94 if n > 2 else .8)
            for z in (.09,.36):
                if n > 2 and z < .2 and i in (1,4):
                    tafel(p,u,.02,.11,.24,r.choice(('Hecke','Holz dunkel','Schiffsblau')),-.01)
                    continue
                tafel(p,u,z-.012,.125,.17,'Putz weiß',-.008)
                tafel(p,u,z,.095,.14,'Fenster hell' if r.random() < .5 else 'Fenster',-.012)
        if n == 2:
            tafel(p,0.,h+.06,.1,.12,'Fenster hell' if r.random() < .5 else 'Fenster',-.01)
    for s in (-1,1):
        q.block(s*.36,-.2,h+.2,.24,.36,.2,'Putz creme')
        tafel(Plot(q,s*.36,-.38),0.,h+.14,.15,.12,'Fenster hell' if r.random() < .5 else 'Fenster')
        q.block(s*.36,-.2,h+.315,.3,.42,.03,dach_)
        q.block(s*.56,.02,h+.46,.1,.1,.2,ziegel[0])
    return q


b, r = city_parts(), Random(1846)
HAUS, GASSEN = [], []
KT = .2                                     # bearing of the rows
for k in range(5):
    a0, a1 = -17.5, 5.
    d0 = 21.8+3.1*k
    strasse = Weg([(x,d0+(x+6.)*tan(KT)*.5) for x in (a0-2.,-12.,-6.,0.,a1+3.)])
    GASSEN.append(strasse)
    s = r.uniform(.5,1.2)
    while s < strasse.length-.5:
        x, d, h = strasse.at(s,-.98)
        g = town.size(d)
        if vom_kanal(x,d) > 1.5 and x < kx(d) and abs(x-emscher(d))+9.*(d > 25.) > 2.6 and TRASSE.near(x,d) > 1.5:
            zeilenhaus(b,x,d,h+r.choice((0.,0.,pi)),1.02*g,r)
            HAUS.append((x,d))
        s += r.choice((1.95,2.1,2.9))*g
b.draw('Siedlung Eisenheim',0,0,0)
b = city_parts()
for strasse in GASSEN:
    p0 = [strasse.at(s) for s in schritte(0.,strasse.length,.8)]
    ok = [(x,d,h) for x,d,h in p0 if vom_kanal(x,d) > .9 and x < kx(d)]
    for (x,d,h),(e,f,g) in zip(ok,ok[1:]):
        ecken = [(x+.27*sin(h),d-.27*cos(h)),(e+.27*sin(g),f-.27*cos(g)),(e-.27*sin(g),f+.27*cos(g)),(x-.27*sin(h),d+.27*cos(h))]
        b.face([(u,v,gelaende(u,v)+.035) for u,v in ecken],'Asphalt')
b.draw('Service lane',0,0,0)

group('18  •  Grafenbusch')


def gaube(q, u, v, z, w=.34, m='Pfannen'):
    """A dormer under a flat lid, on the front slope of a roof."""
    q.block(u,v+.2,z+.13,w,.5,.28,'Putz weiß')
    p = Plot(q,u,v-.05)
    tafel(p,0.,z+.04,w-.09,.18,'Fenster hell' if hand.random() < .5 else 'Fenster')
    tafel(p,0.,z+.04,.014,.18,'Putz weiß',-.016)
    q.face([(u-w/2-.05,v-.12,z+.27),(u+w/2+.05,v-.12,z+.27),(u+w/2+.05,v+.55,z+.36),(u-w/2-.05,v+.55,z+.36)],m)


def villa(b, x, d, turn, wand, dachton, form=0, k=1.):
    """A villa of the works' officials: hipped or gabled, with a bay, dormers and a garden stair."""
    q = Plot(b,x,d,gelaende(x,d),turn,k)
    w, l, h = 2.5, 1.9, 1.16
    q.block(0.,0.,h/2,w,l,h,wand)
    q.block(0.,0.,.04,w+.05,l+.05,.26,'Sockel')
    q.block(0.,0.,.62,w+.03,l+.03,.03,'Putz weiß')
    if form == 1:
        frieze(q,0.,0.,[(h,w+.24,l+.24),(h+.05,w+.24,l+.24)],'Putz weiß')
        satteldach(q,w,l,h+.05,1.12,dachton,wand,.14)
        for s in (-1,1):
            tafel(Plot(q,s*w/2,0.,0.,s*pi/2),0.,h+.3,.26,.3,'Fenster hell')
    else:
        walmdach(q,w,l,h+.03,.98,dachton,.14)
    for p,breit in seiten(q,w,l):
        n = 4 if breit > 2. else 3
        for i in range(n):
            u = (i+.5-n/2)*breit/n*.93
            for z in (.2,.7):
                tafel(p,u,z-.02,.3,.38,'Putz weiß',-.01)
                tafel(p,u,z,.22,.33,'Fenster hell' if hand.random() < .45 else 'Fenster',-.016)
                tafel(p,u,z,.014,.33,'Putz weiß',-.02)
                tafel(p,u,z+.2,.22,.013,'Putz weiß',-.02)
                for s in (-1,1):
                    tafel(p,u+s*.2,z-.01,.09,.35,('Hecke','Holz dunkel','Schiffsblau')[form],-.014)
    f = Plot(q,-.45,-l/2)
    lathe(f,0.,0.,[(0.,.44),(.66,.44)],wand,8,pi/8)
    lathe(f,0.,0.,[(.66,.5),(.7,.5),(.84,.1)],'Blechdach',8,pi/8)
    for i in range(3):
        a = -pi/2+(i-1)*pi/4
        tafel(Plot(f,.44*cos(pi/8)*cos(a),.44*cos(pi/8)*sin(a),0.,a+pi/2),0.,.16,.22,.38,'Fenster hell')
    f = Plot(q,.62,-l/2)
    for i in range(3):
        f.block(0.,-.09-.09*(2-i),.03+.05*i,.62,.1,.06+.02*i,'Beton hell')
    tafel(f,0.,.14,.28,.46,'Holz dunkel',-.02)
    f.block(0.,-.16,.66,.6,.34,.04,'Blechdach')
    for s in (-.26,.26):
        f.vertical(s,-.3,0.,.65,.022,'Putz weiß',n=6)
    for u in ((-.62,.62) if form == 1 else (-.32,.38)):
        gaube(q,u,-.62,h+.42,.36,dachton)
    q.block(.7,.3,h+.86,.22,.22,.5,'Klinker')
    q.block(.7,.3,h+1.12,.27,.27,.04,'Beton')
    return q


def hecke(b, punkte, h=.2, w=.14, m='Hecke'):
    """A clipped hedge along a line of points."""
    for k,((x,d),(e,f)) in enumerate(zip(punkte,punkte[1:])):
        l, a = hypot(e-x,f-d), atan2(f-d,e-x)
        n = max(1,round(l/1.2))
        for i in range(n):
            u, v = x+(e-x)*(i+.5)/n, d+(f-d)*(i+.5)/n
            Plot(b,u,v,gelaende(u,v)+.004*k,a).block(0.,0.,h/2-.05,l/n,w,h+.1,m)


VILLEN = [(14.4,-10.4,-.36,'Putz creme','Pfannen',0),(18.9,-12.9,-.42,'Putz weiß','Schiefer',2),(23.4,-16.8,-.5,'Putz ocker','Pfannen alt',1),
          (18.7,-19.4,-.24,'Klinker','Pfannen',1),(23.3,-24.2,-.3,'Putz weiß','Pfannen',0),
          (22.2,-3.6,-.28,'Putz rosa','Schiefer',0),(17.6,-2.8,-.32,'Putz creme','Pfannen alt',1),(28.4,-20.6,-.5,'Putz creme','Pfannen',2),(27.6,-6.4,-.3,'Klinker hell','Pfannen',1)]
b, zaun = city_parts(), city_parts()
for x,d,turn,wand,dachton,form in VILLEN:
    villa(b,x,d,turn,wand,dachton,form)
    q = Plot(None,x,d,0.,turn)
    hecke(zaun,[q.point(u,v)[:2] for u,v in ((-1.75,-1.9),(.25,-1.9))])
    hecke(zaun,[q.point(u,v)[:2] for u,v in ((1.,-1.9),(1.85,-1.9),(1.85,1.6),(-1.75,1.6),(-1.75,-1.9))])
b.draw('Grafenbusch',0,0,0)
zaun.draw('Clipped hedges • Grafenbusch',0,0,0)


# --- Osterfeld and the heaps on the horizon ------------------------------------------------

group('19  •  Osterfeld')


def ort(u, d):
    """The ground at depth d that appears u metres from the middle of the frame."""
    return u/town.lens.scale(d,town.base(d)), d


def bebaut(x, d):
    if vom_kanal(x,d) < 2.9:
        return False
    if x < kx(d):
        return d > 37. or (x < -21. and d > 22.) or (x < -24. and d > 17.)
    return d > 31.5 or (x > 31. and d > 20.)


town.put(bd.church(4.7,1,wall='brick',roof='slate',cap='copper'),*ort(-7.3,39.),.5,name='St. Pankratius',flood=.3)
town.put(bd.headframe(3.,tone='6f7f86'),*ort(-3.7,46.),.4,name='Förderturm Osterfeld',flood=.15)
town.put(bd.church(3.6,1,wall='cream',roof='redtile',cap='slate',head='pyramid'),*ort(8.6,56.),.35,name='Kirche',flood=.25)
town.fill(('quarter','villas','quarter','estate','villas'),walls=('b7705a','a9583f','ead9b8','d9a77c','c98a6c','e6dccb'),roofs=('a4553f','8c4c3a','7b5a52','b9694a'),
          lamps=0,apron=.3,slabs=(4,5,6),where=bebaut)
town.stats()

group('20  •  Halden')
GRUEN = ('72854a','7f9150','657a42')


def halde(w, l, h, stufen_, krone, seed):
    """A planted spoil heap: banks in steps, a gravel path on each of them and a bare or grassy crown."""
    b, r = city_parts(), Random(seed)
    phase = [r.uniform(0.,tau) for _ in range(3)]

    def ring(o, z):
        return [(.5*w*o*k*cos(a),.5*l*o*k*sin(a),z) for a in (tau*i/60 for i in range(60))
                for k in (1+.05*sin(2*a+phase[0])+.035*sin(3*a+phase[1])+.02*sin(5*a+phase[2]),)]
    gras = [bd._matter(t,shade=.74,grain=1.2) for t in GRUEN]
    busch_ = [bd._matter(t,shade=.6,grain=3.) for t in ('405c36','52703c','6a7f44')]
    pfad = bd._matter('c3b48f',shade=.88)
    o, step = 1., .6/stufen_
    rings(b,[ring(1.25,-.8*h),ring(1.,0.)],gras[1],False)
    for i in range(stufen_):
        z0, z1 = h*i/stufen_, h*(i+1)/stufen_
        rings(b,[ring(o,z0),ring(o-.4*step,(z0+z1)/2+.02*h),ring(o-.8*step,z1)],gras[i%3],False)
        for _ in range(round(70*o)):
            a, t = r.uniform(pi,tau), r.random()
            p = o-.8*step*t
            s = h*r.uniform(.035,.075)
            x, y, z = .5*w*p*cos(a), .5*l*p*sin(a), z0+(z1-z0)*t
            lathe(b,x,y,[(z-.1*s,.6*s),(z+.7*s,s),(z+1.8*s,.2*s)],r.choice(busch_),5)
        o -= .8*step
        rings(b,[ring(o,z1),ring(o-.2*step,z1+.004*h)],pfad,False)
        o -= .2*step
    rings(b,[ring(o,h),ring(.8*o,1.07*h),ring(.4*o,1.11*h),ring(.02,1.12*h)],bd._matter(krone,shade=.8,grain=1.3))
    b.o = o
    return b


def haniel(w, h):
    """Haniel with the painted sleepers of Ibarrola along its dark crown."""
    b, r = halde(w,.8*w,h,4,'6f6660',3), Random(100)
    farben = ('d8402f','f0b23a','2f6fb0','f4efe4','3f9a62','e4772f','7a4f9e','e9d24a','c23a6a','2a9a9a')
    for i in range(54):                     # two rows that climb to the top
        t = i/53
        u, v = (t-.5)*.76*b.o*w, -.16*b.o*w*(1-(2*t-1)**2)-.02*w*(i%2)
        z = h*(1.03+.07*(1-(2*t-1)**2))
        hoch_ = .15*h*r.uniform(.8,1.25)
        for k in range(3):
            b.block(u,v,z+hoch_*(k+.5)/3,.0085*w,.0085*w,hoch_/3,farben[(3*i+5*k)%10])
    return b


def tetraeder(b, h, x, y, z):
    """Bottrop's open pyramid of steel on concrete legs."""
    kante, fuss = 1.0*h, .16*h
    ecken = [(x+kante/sqrt(3.)*sin(a),y-kante/sqrt(3.)*cos(a),z+fuss) for a in (.35,.35+tau/3,.35+2*tau/3)]
    spitze = (x,y,z+fuss+.86*h)

    def zelle(p, k):
        if k:
            for q in p:
                zelle([tuple((u+v)/2 for u,v in zip(q,r)) for r in p],k-1)
            return
        for i in range(4):
            for j in range(i):
                b.tube(p[i],p[j],.0125*h,'4d5b68',n=4)
    zelle([*ecken,spitze],2)
    for i,p in enumerate(ecken):
        b.tube(p,spitze,.02*h,'53626f',n=5)
        b.tube(p,ecken[i-1],.02*h,'53626f',n=5)
        b.vertical(p[0],p[1],z-.05*h,z+fuss,.034*h,'b9b1a4',n=8)
    b.vertical(x,y,z-.05*h,z+fuss,.03*h,'b9b1a4',n=8)
    for t,s in ((.32,.2),(.5,.14),(.64,.1)):
        b.block(x,y,z+fuss+t*.86*h,s*h,s*h,.02*h,'5a666e')
    neon = [tuple((u+v)/2 for u,v in zip(p,spitze)) for p in ecken]
    for i,p in enumerate(neon):             # yellow light in the topmost cell
        b.tube(p,spitze,.025*h,bd._spark('ffa81e',7.),n=4)
        b.tube(p,neon[i-1],.015*h,bd._spark('ffa81e',7.),n=4)


def kokerei(k):
    """The Prosper coking plant: batteries of ovens, a coal tower, quenching towers and stacks."""
    b = city_parts()
    dunkel, rost, hell = bd._matter('5b4f4a',shade=.8,grain=2.), bd._matter('8a5a43',shade=.8,grain=2.), bd._matter('b8aea0',shade=.86,grain=1.4)
    b.block(0.,0.,.24*k,3.6*k,.5*k,.48*k,dunkel)
    for i in range(18):
        b.block((-1.7+.2*i)*k,-.26*k,.24*k,.05*k,.04*k,.44*k,rost)
    b.block(0.,-.02*k,.5*k,3.7*k,.6*k,.05*k,hell)
    b.block(.2*k,0.,.72*k,.5*k,.55*k,.95*k,hell)
    b.block(.2*k,0.,1.22*k,.58*k,.62*k,.07*k,rost)
    for u in (-2.3,2.25):                   # quenching towers
        rings(b,[[(u*k+x*s*k,y*s*k,z*k) for x,y in ((-.26,-.26),(.26,-.26),(.26,.26),(-.26,.26))] for z,s in ((0.,1.),(.5,.8),(1.15,.78))],hell)
    b.tube((.4*k,0.,1.*k),(1.9*k,.3*k,.3*k),.06*k,rost,n=5)
    b.tube((.1*k,0.,1.*k),(-1.4*k,.4*k,.3*k),.06*k,rost,n=5)
    lathe(b,3.1*k,.2*k,[(0.,.42*k),(.6*k,.42*k),(.78*k,.12*k)],bd._matter('9aa3a6',shade=.9),14)
    for i in range(4):
        b.tube(((-3.1+.3*i)*k,.2*k,0.),((-3.1+.3*i)*k,.2*k,(.7+.1*(i%2))*k),.045*k,rost,n=6)
    return b


bd.hills('Haard',[(-40,.7),(-26,1.),(-16,.8),(-8,.6),(0,.8),(6,.6),(13,1.),(22,.8),(40,.7)],d=170.,foot=.4165,haze=.44,seed=4,detail=.6)
bd.hills('Köllnischer Wald',[(-40,.5),(-20,.62),(-12,.5),(-4,.55),(4,.42),(12,.5),(24,.62),(40,.5)],d=138.,foot=.417,haze=.27,seed=9,detail=.8)


def auf_horizont(u, d, top=.4185):
    x, z = lens.at(u,top,d)
    return x, d, z


HH, HB = 2.55, 1.75                         # Haniel and the heap of the Tetraeder
bd.put(haniel(9.4,HH),'Halde Haniel',*auf_horizont(-9.7,128.),0.,haze=.15,paint=True,sky=.12)
b = halde(8.2,6.2,HB,3,'8e9a55',8)
tetraeder(b,2.25,.1,0.,1.1*HB)
bd.put(b,'Tetraeder',*auf_horizont(-4.3,120.),0.,haze=.08,paint=True,sky=.08)
b = halde(9.6,6.4,1.7,3,'8a8066',12)
b.tube((-3.6,-1.2,.5),(1.6,-.4,2.05),.2,'c3ccd1',n=6)        # the ski hall on the heap
bd.put(b,'Halde Prosperstraße',*auf_horizont(16.4,124.),0.,haze=.22,paint=True,sky=.12)
KU, KD = 8.2, 104.
kx_, kd_, kz_ = auf_horizont(KU,KD,.4165)
bd.put(kokerei(.95),'Kokerei Prosper',kx_,kd_,kz_,.12,haze=.2,flood=.35,paint=True,sky=.1)
for u,h in ((6.3,2.3),(7.5,2.9),(9.7,2.5),(10.6,3.1)):
    x, d, z = auf_horizont(u,106.,.4165)
    bd.put(bd.chimney(h,tone='b7aa9c'),'Kokerei Prosper • Kamin',x,d,z,0.,haze=.2,paint=True)
for u,h,m,l in ((5.9,1.9,.2,.7),(10.35,2.3,.24,.8),(7.5,1.5,.09,.9)):
    x, d, z = auf_horizont(u,103.,.4165)
    bd.plume('Kokerei Prosper • Dampf',x,d,z+(1.08 if u != 7.5 else 2.9),h,mouth=m,lean=l,haze=.1,seed=round(9*u))
for u,h,a in ((-15.9,2.9,.3),(-18.3,2.5,.9),(12.4,2.8,.2),(14.1,2.4,.8),(20.4,2.8,.5)):
    x, d, z = auf_horizont(u,134.,.4175)
    bd.put(bd.turbine(h*1.35,angle=a),'Windrad',x,d,z,0.,haze=.2,paint=True)


# --- The Kaisergarten ----------------------------------------------------------------------

group('21  •  Kaisergarten')
RUNDWEG = Weg([*see.aussen(-1.15)[::4],see.aussen(-1.15)[0]],4)
LEINPFAD = Weg([(float(reihe(d,1.75)),d) for d in (-62.,-54.,-46.,-38.,-31.,-25.,-20.,-15.,-10.,-6.,-3.2)]+[(-1.9,-.6),(-1.2,.6)])
INSELWEG = Weg([(2*float(kx(d))-float(reihe(d,1.6)),d) for d in (-34.,-26.,-20.,-14.,-8.,-2.,4.,10.,13.5)])
WEGE = [(RUNDWEG,.52),(LEINPFAD,.42),(INSELWEG,.36),
        (Weg([(1.6,-64.),(2.4,-54.),(1.4,-45.),(2.4,-37.),(3.,-32.6)]),.62),
        (Weg([(-13.2,-44.6),(-8.,-41.4),(-3.,-40.4),(1.8,-41.),(8.,-42.6),(14.,-43.4),(24.,-41.)]),.5),
        (Weg([(-2.9,-22.),(-2.7,-20.9)]),.4),
        (Weg([(-.9,-14.6),(-.6,-10.),(.2,-5.6),(1.4,-2.4),(1.9,-.4)]),.42),
        (Weg([(16.,-22.),(16.5,-26.),(17.6,-31.),(17.4,-37.),(15.,-43.)]),.42),
        (Weg([(16.3,-20.6),(17.2,-15.8),(16.2,-11.6),(14.2,-7.6),(13.2,-4.6)]),.4),
        (Weg([(-17.4,-14.2),(-15.2,-15.6),(-13.4,-16.1)]),.36)]
b = city_parts()
for i,(weg,w) in enumerate(WEGE):          # where two of them cross, one lies on top
    band(b,weg,-w,w,'Sandweg',.45,.03+.006*i,quer=2)
b.draw('Compacted gravel',0,0,0)
b = city_parts()                            # paving round the drum and in front of the castle
ring_ = [(GX+4.15*cos(a),GD+4.15*sin(a)) for a in (tau*i/64 for i in range(64))]
b.face([(x,d,.045) for x,d in ring_],'Pflaster')
band(b,Weg([(5.2,2.6),(6.8,1.9),(8.6,1.6)]),-.9,.9,'Pflaster',.4,.05)
q = Plot(b,SX,SD,0.,ST)
for u0,u1,v0,v1,z in ((-4.7,4.7,-3.3,-1.4,.05),(-4.7,-3.55,-1.4,8.,.05),(3.75,5.2,-1.4,8.,.05),(-1.95,1.95,1.4,8.6,.045)):
    q.face([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],'Kies')
b.draw('Gravel',0,0,0)


def zu_nah(x, d, r):
    """No tree on water, paths, roads, rails or houses."""
    if vom_kanal(x,d) < .9+.4*r or float(see(x,d)) > -.35 and float(insel(x,d)) < .3 and d < -10.:
        return True
    if any(w.near(x,d) < o+.3*r+.12 for w,o in WEGE) or min(ALLEE.near(x,d),ARENAWEG.near(x,d)) < 1.+.25*r or TRASSE.near(x,d) < .75+.5*r:
        return True
    if hypot(x-GX,d-GD) < 4.1+.5*r or (d < GD and hypot(x-GX,d-GD) < 6.2+.5*r) or hypot((x-AX)/4.6,(d-AD)/3.8) < 1. or BAND.near(x,d) < .9+.6*r or abs(x-emscher(d)) < 2.+.3*r:
        return True
    q = Plot(None,SX,SD,0.,ST)
    u, v = (x-SX)*q.c+(d-SD)*q.s, (d-SD)*q.c-(x-SX)*q.s
    if abs(u) < 4.2+.5*r and -3.6-.5*r < v < 8.2+.4*r:
        return True
    if any(hypot(x-e,d-f) < 1.75+.55*r for e,f,*_ in VILLEN) or any(hypot(x-e,d-f) < .85+.4*r for e,f in HAUS):
        return True
    X, D, _, A = neben(9.2,5.75)
    u, v = (x-X)*cos(A)+(d-D)*sin(A), (d-D)*cos(A)-(x-X)*sin(A)
    return abs(u) < 3.2+.4*r and abs(v) < 2.6+.4*r


# --- Trees ---------------------------------------------------------------------------------

group('22  •  Bäume')
crowns = Batch([foliage('Laub '+h,h) for h in ('2b462b','3a5a31','517a38','6d9540','92aa4b','4a6e44','7b9e55','a2b664','c2c878','5a2f35','7c4048','9c5a55')])
twigs, wood = city_parts(), Random(1812)
linde, eiche, weide, blutbuche, ahorn = (0,1,2,3), (0,1,5,2), (5,6,7,8), (9,9,10,11), (1,2,3,4)


def zweig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, h, spread=1., shade=linde, sprigs=30, n=14, leaf=.7):
    """An upright tree with a full crown."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Rinde',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%3 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Rinde',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def altbaum(x, d, h, weit=1., shade=eiche, dicht=1., blatt=.62, n=13):
    """An old park tree: a thick trunk, limbs that reach far out and a crown in separate clouds."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    a0, fork = wood.uniform(0,tau), (x+.03*h,d,z+.24*h)
    twigs.tube((x,d,z-.15),(x,d,z+.05*h),.07*h,'Rinde',.046*h,8)
    twigs.tube((x,d,z+.05*h),fork,.046*h,'Rinde',.04*h,8)
    wolken = [(0.,.1,.86)]+[(tau*i/5+.3,.27,.72) for i in range(5)]+[(tau*i/8,.4,.5+.06*(i%2)) for i in range(8)]
    for a,w,e in wolken:
        a, w = a+a0+wood.uniform(-.2,.2), w*h*weit*wood.uniform(.9,1.1)
        c = x+w*cos(a), d+w*sin(a), z+h*(e+wood.uniform(-.03,.03))
        knie = x+.5*w*cos(a+.2), d+.5*w*sin(a+.2), z+h*(.26+.42*(e-.26))
        twigs.tube(fork,knie,.027*h,'Rinde',.018*h,5)
        twigs.tube(knie,c,.018*h,'Rinde',.006*h,5)
        k = .155*h
        for j in range(round(5*dicht)):
            b_, s = 2.4*j+a, (0. if j == 0 else .62*k)
            q = c[0]+s*cos(b_)*weit, c[1]+s*sin(b_)*weit, c[2]+(.35*k if j == 0 else wood.uniform(-.3,.3)*k)
            zweig(xyz(*q),.92*k*weit,.66*k,shade,n,blatt)
    span.finish()


def trauerweide(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Rinde',.024*h,6)
    for j in range(16):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/16)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Rinde',.005*h,4)
        zweig(xyz(*c),.13*h,.1*h,weide,8)
    for j in range(76):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side, shade = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0), wood.choice(weide)
        for i in range(wood.randint(7,11)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],shade if i%3 else wood.choice(weide))
            q = e
    span.finish()


def pappel(x, d, h, shade=ahorn):
    """A slim poplar."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.6*h),.02*h,'Rinde',.008*h,5)
    for j in range(16):
        t, a = (j+.5)/16, 2.4*j
        w = .075*h*sin(pi*(.12+.8*t))
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.14+.78*t)),.09*h,.1*h,shade,9,.8)
    span.finish()


def busch(x, d, r, shade=None):
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(5):
        a = 2.4*j
        zweig(xyz(x+.5*r*cos(a),d+.5*r*sin(a),z+r*wood.uniform(.35,.7)),.7*r,.6*r,shade or wood.choice((linde,weide,eiche)),8)
    span.finish()


def hain():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x,d,h,weit,ton in ((15.6,-47.4,6.6,1.05,blutbuche),(-13.6,-50.6,6.2,1.05,eiche),(20.4,-35.6,5.8,1.05,eiche),(-10.4,-34.6,4.2,1.05,linde),
                       (16.8,-23.6,4.4,1.,blutbuche),(-19.6,-22.6,4.6,1.05,eiche),(20.6,-29.6,5.,1.,linde)):
    altbaum(x,d,h,weit,ton,1.,*((.44,21) if d < -45. else (.54,15)))
hain()
for x,d,h,weit,ton in ((9.9,-11.9,3.2,1.,eiche),(-.9,-6.4,2.2,1.,linde),(11.4,-7.9,3.,1.,blutbuche),(16.4,-14.8,3.1,1.,linde),(20.8,-9.,3.,1.,eiche),
                       (-11.,-11.6,3.,1.,linde),(-15.8,-9.4,3.2,1.05,eiche),(25.4,-12.8,3.4,1.,linde),(-.2,-3.1,1.9,1.,ahorn)):
    altbaum(x,d,h,weit,ton,.8)
hain()
trauerweide(11.,-25.7,3.,-.1)
trauerweide(15.9,-18.4,3.3,-.18)
trauerweide(-2.6,-26.2,3.,.18)
hain()
r = Random(77)
STAND = []


def streuen(zahl, x0, x1, d0, d1, h0, h1, art=baum, abstand=.62, ok=lambda x,d: True, **mehr):
    """Scatter trees where there is room for them."""
    for _ in range(40*zahl):
        if zahl <= 0:
            return
        x, d, h = r.uniform(x0,x1), r.uniform(d0,d1), r.uniform(h0,h1)
        if ok(x,d) and not zu_nah(x,d,.42*h) and all(hypot(x-e,d-f) > abstand*.5*(h+g) for e,f,g in STAND):
            STAND.append((x,d,h))
            art(x,d,h,**mehr)
            zahl -= 1


fern = dict(sprigs=13,n=9,leaf=.85)
streuen(13,.4,11.6,-5.6,.6,1.3,2.,**dict(sprigs=18,n=11,leaf=.8))      # between the castle and the drum
streuen(9,5.4,8.,1.5,13.2,1.2,1.7,**fern)
streuen(16,10.,23.,-9.,3.,1.7,2.7,**dict(sprigs=18,n=11,leaf=.8))      # Grafenbusch
streuen(10,16.5,26.,-26.,-9.,2.3,3.3,**dict(sprigs=22,n=12,leaf=.76))
streuen(14,9.6,24.,9.8,14.,1.1,1.6,**fern)                             # before the tram line
hain()
for d in schritte(-15.,14.,2.1):                                       # poplars on the dike of the Emscher
    pappel(float(emscher(d))+2.55+r.uniform(-.1,.1),d+r.uniform(-.2,.2),r.uniform(2.,2.7))
streuen(12,-17.,-7.4,-26.,4.6,1.3,2.2,**dict(sprigs=18,n=11,leaf=.8))
streuen(10,-15.,-3.6,12.2,19.8,1.1,1.6,**fern)
hain()
streuen(34,-18.,6.,19.6,36.4,.8,1.25,ok=lambda x,d: x < kx(d) and all(g.near(x,d) > .5 for g in GASSEN),**dict(sprigs=9,n=8,leaf=.95))
streuen(20,1.,30.,26.,36.,1.,1.4,**dict(sprigs=9,n=8,leaf=.95))
hain()
for x,d,h in ((-6.2,-46.8,3.4),(6.8,-48.6,3.2),(-17.6,-38.4,3.6),(-3.6,-36.9,2.6),(19.,-52.,5.),(-19.4,-31.,3.4)):
    baum(x,d,h,1.1,wood.choice((linde,ahorn)),24,13,.72)
for x,d,r_ in ((-1.2,-34.4,.5),(8.2,-34.4,.5),(14.8,-30.6,.6),(-4.3,-30.6,.5),(-7.6,-23.6,.5),(-6.,-17.4,.42),(-.8,-15.6,.36),(12.6,-14.2,.45),(14.9,-15.6,.5),(-9.2,-43.6,.6),
               (5.4,-52.,.6),(-3.6,-50.8,.6),(11.4,-51.,.7),(-15.6,-13.4,.5),(-10.2,-7.8,.4),(1.,-7.8,.3),(9.6,-26.6,.4),(12.4,-26.1,.36)):
    busch(x,d,r_)
hain()


# --- Beds, boats, animals and gardens ------------------------------------------------------

group('23  •  Beete, Boote und Tiergehege')
blueten = Batch([foliage('Blüte '+h,h) for h in ('d8412f','f4c534','f7efdf','e07a9c','8a62a8','4f7d39','6f9943','f08a3c')])
schilf_ = Random(8)
for x,d in see.aussen(-.12)+insel.aussen(-.05):      # reeds along the water
    if schilf_.random() < (.0 if 1. < x < 8. and d > -17.5 else .5):
        for _ in range(11):
            a, c, h = x+schilf_.uniform(-.3,.3), d+schilf_.uniform(-.24,.24), schilf_.uniform(.28,.6)
            root = xyz(a,c,max(TEICH,gelaende(a,c))-.05)
            bend, w = xyz(schilf_.uniform(-.1,.14),schilf_.uniform(-.08,.08),0), xyz(1,schilf_.uniform(-.6,.6),0)*.02
            crowns.face([root-w,root+w,root+up*h+bend],schilf_.choice((3,4,6,7,8)))
crowns.flush('Crown clusters • Schilf')['breeze'] = .3


def beet(line, width, tones, per=70, h=.13):
    """A flower bed along a line."""
    for x,d,u,v in bd._walk(line,.25):
        for _ in range(round(.25*per)):
            o, t, r_, turn = wood.uniform(-.5,.5)*width, wood.uniform(-.13,.13), wood.uniform(.032,.055), wood.uniform(0,pi)
            a, c = x+u*t-v*o, d+v*t+u*o
            p, tilt = xyz(a,c,gelaende(a,c)+wood.uniform(.35,1.)*h), up*wood.uniform(-.5,.5)*r_
            e, f = xyz(cos(turn),sin(turn),0)*r_, xyz(-sin(turn),cos(turn),0)*r_
            blueten.face([p+e+tilt,p+f-tilt,p-e+tilt,p-f-tilt],wood.choice(tones))


S = Plot(None,SX,SD,0.,ST)                  # the parterre in front of the castle
b, erde = city_parts(), city_parts()
for s in (-1,1):
    for u0,u1,v0,v1,tones in ((.75,2.45,-4.75,-3.6,(0,3,2,5,6)),(2.75,4.35,-4.6,-3.6,(1,7,2,5,6))):
        ecken = [S.point(s*u,v)[:2] for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0))]
        hecke(b,ecken,.15,.12)
        erde.face([(x,d,gelaende(x,d)+.05) for x,d in ecken[:4]][::s],'Gartenerde')
        for k in range(4):
            v = v0+.24+(v1-v0-.48)*k/3
            beet([S.point(s*(u0+.2),v)[:2],S.point(s*(u1-.2),v)[:2]],.3,tones,60,.17)
    for v in (-4.8,-3.5):
        x, d, z = S.point(s*.5,v)
        lathe(b,x,d,[(gelaende(x,d),.09),(gelaende(x,d)+.14,.16),(gelaende(x,d)+.26,.15),(gelaende(x,d)+.36,.05)],'Hecke',9)
    for u in (1.6,3.1,4.4):                 # clipped limes in tubs on the terrace
        x, d, z = S.point(s*u,-1.95)
        lathe(b,x,d,[(.05,.09),(.2,.12)],'Beton hell',8)
        lathe(b,x,d,[(.4,.1),(.48,.17),(.6,.19),(.72,.14),(.78,.04)],'Hecke',9)
        b.vertical(x,d,.2,.42,.02,'Rinde',n=5)
b.draw('Clipped hedges • Parterre',0,0,0)
for line,w,tones in (([(-5.6,-39.7),(-2.2,-39.4)],.5,(0,1,7,5,6)),([(5.,-40.7),(8.6,-41.7)],.5,(3,4,2,5,6)),([(.2,-34.9),(.6,-37.6)],.46,(3,2,4,5)),([(4.7,-34.9),(4.2,-37.6)],.46,(1,7,2,5)),
                     ([(-1.2,-46.6),(-.6,-50.6)],.5,(1,2,0,6)),([(3.4,-47.),(4.,-51.)],.5,(4,3,2,6))):
    beet(line,w,tones,80)
    p = [(x-v*o,d+u*o) for (x,d,u,v),o in zip([*bd._walk(line,9.)][:1]*2,(-.5*w-.05,.5*w+.05))]
    (x0,d0), (x1,d1) = line
    l = hypot(x1-x0,d1-d0)
    n_ = (-(d1-d0)/l*(w/2+.06),(x1-x0)/l*(w/2+.06))
    erde.face([(x,d,gelaende(x,d)+.045) for x,d in ((x0-n_[0],d0-n_[1]),(x1-n_[0],d1-n_[1]),(x1+n_[0],d1+n_[1]),(x0+n_[0],d0+n_[1]))],'Gartenerde')
erde.draw('Beete',0,0,0)
blueten.flush('Quayside planting • Beete')['breeze'] = .2


def kahn(p, x, d, turn, L=1.9, m='Holz', ruderer=None):
    """A rowing boat, on its own or with somebody at the oars."""
    q = Plot(p,x,d,TEICH,turn)
    form = ((-.5,.62),(-.3,.92),(0,1.),(.24,.84),(.4,.46),(.5,.03))
    w, rows = .17*L, []
    for z,k in ((-.06,.6),(.07,.88),(.2,1.),(.22,1.07)):
        rand_ = [(u*L*(1+.08*k),-v*w*k,z+.09*max(0,u)) for u,v in form]
        rows.append(rand_+[(u,-v,o) for u,v,o in rand_[::-1]])
    rings(q,rows[:3],m,False)
    rings(q,rows[2:],'Putz weiß',False)
    q.face([(u,v,.09) for u,v,_ in rows[1]],'Holz dunkel')
    for u in (-.27,-.02,.22):
        q.block(u*L,0,.15,.07*L,1.5*w,.025,'Holz')
    if ruderer:
        q.vertical(-.02*L,0,.15,.42,.06,ruderer,.045,n=7)
        lathe(q,-.02*L,0,[(.4,.02),(.44,.045),(.49,.045),(.53,.015)],'c1845a',7)
        for s in (-1,1):
            q.tube((-.02*L+.05,s*.05,.34),(-.02*L+.2,s*(w+.42),.04),.012,'Holz',n=4)


def tretboot(p, x, d, turn, m):
    """A pedal boat with two people under its little roof."""
    q = Plot(p,x,d,TEICH,turn)
    rumpf(q,[(-.7,.03,-.02,.04,.16),(-.4,.34,-.04,.04,.15),(.5,.36,-.04,.04,.15),(.68,.28,-.02,.04,.15)],m,'Schiffsweiß','Schiffsweiß')
    for v,hemd in ((-.13,'c9503f'),(.13,'f1e6d2')):
        q.block(.12,v,.2,.2,.18,.1,m)
        q.vertical(.12,v,.22,.42,.055,hemd,.045,6)
        lathe(q,.12,v,[(.4,.02),(.44,.042),(.49,.042),(.53,.015)],'c1845a',6)
    for u,v in ((-.12,-.24),(-.12,.24),(.32,-.24),(.32,.24)):
        q.vertical(u,v,.14,.66,.012,'Stahl weiß',n=4)
    q.block(.1,0.,.68,.6,.62,.03,m)


def schwan(p, x, d, turn, k=1.2, m='Schiffsweiß'):
    q = Plot(p,x,d,TEICH,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),c*sin(j*pi/4),z) for j in range(8)] for u,a,c,z in
             ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],m)
    for a,c in zip(((.14,.08),(.2,.2),(.17,.31),(.2,.37)),((.2,.2),(.17,.31),(.2,.37),(.28,.35))):
        q.tube((a[0],0,a[1]),(c[0],0,c[1]),.026,m,.024,n=6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'d9762e',.006,n=5)


def ente(p, x, d, turn, k=.6):
    q = Plot(p,x,d,TEICH,turn,k)
    m = hand.choice(('8a6a4c','a99a86','6f5b48'))
    rings(q,[[(u+a*cos(j*pi/3),c*sin(j*pi/3),z) for j in range(6)] for u,a,c,z in ((0.,.13,.07,-.02),(0.,.18,.09,.05),(-.04,.13,.07,.12),(-.12,.03,.02,.15))],m)
    q.tube((.12,0,.08),(.16,0,.22),.035,hand.choice(('2f6b4a','6f5b48')),.04,6)
    q.tube((.18,0,.21),(.26,0,.2),.02,'e0a93c',.01,5)


p = city_parts()
steg = Plot(p,*S.point(0.,-8.9)[:2],0.,ST)
for i in range(15):                         # the jetty of the boat hire
    steg.block(0.,1.05-.155*i,-.02,1.1,.14,.045,'Holz')
for i in range(3):
    for s in (-1,1):
        steg.vertical(s*.5,.7-.9*i,-1.,.2 if i else .02,.04,'Holz dunkel',n=6)
kahn(p,*S.point(.95,-9.7)[:2],1.15,1.8,'c9503f')
kahn(p,*S.point(1.95,-9.6)[:2],1.2,1.8,'3f6a8f')
kahn(p,4.6,-24.6,.3,1.9,'Holz','f1e6d2')
kahn(p,.6,-28.6,-.5,1.8,'4f7d56','c9503f')
for x,d,turn,m in ((7.4,-20.4,2.6,'Gold'),(4.1,-19.2,1.4,'Signalrot'),(10.4,-19.6,-.4,'Schiffsblau'),(8.,-28.4,.5,'Signalrot')):
    tretboot(p,x,d,turn,m)
for x,d,turn in ((2.2,-22.2,.4),(3.1,-21.6,.2),(8.8,-23.8,2.8),(6.3,-29.6,3.),(5.5,-29.2,2.8)):
    schwan(p,x,d,turn,hand.uniform(1.05,1.25))
for i in range(16):
    x, d = hand.choice(((6.8,-26.4),(1.,-25.4),(11.8,-21.2),(13.4,-22.6)))
    ente(p,x+hand.uniform(-.8,.8),d+hand.uniform(-.6,.6),hand.uniform(0.,tau),hand.uniform(.5,.65))
p.draw('Boote und Schwäne',0,0,0)


def zaunlinie(b, punkte, h=.34, m='Holz'):
    """A paddock fence with two rails."""
    for (x,d),(e,f) in zip(punkte,punkte[1:]):
        n = max(1,round(hypot(e-x,f-d)/.7))
        for i in range(n):
            u, v = x+(e-x)*i/n, d+(f-d)*i/n
            b.vertical(u,v,gelaende(u,v)-.05,gelaende(u,v)+h+.05,.028,m,n=5)
        for z in (.45,.95):
            for i in range(n):
                p, q = ((x+(e-x)*k/n,d+(f-d)*k/n) for k in (i,i+1))
                b.tube((*p,gelaende(*p)+z*h),(*q,gelaende(*q)+z*h),.018,m,n=4)


def tier(b, x, d, turn, k=1., m='e9e0cf', hoerner=False):
    """A goat, a sheep or a donkey, by size and coat."""
    q = Plot(b,x,d,gelaende(x,d),turn,k)
    for u in (-.13,.13):
        for v in (-.05,.05):
            q.vertical(u,v,0.,.17,.018,m,n=4)
    rings(q,[[(u,w*cos(j*pi/3),z+t*sin(j*pi/3)) for j in range(6)] for u,w,t,z in ((-.2,.03,.04,.24),(-.16,.08,.09,.24),(.12,.075,.08,.24),(.2,.04,.05,.28))][::-1],m)
    q.tube((.17,0.,.28),(.27,0.,.4),.038,m,.034,6)
    q.tube((.26,0.,.41),(.37,0.,.36),.036,m,.02,6)
    if hoerner:
        for s in (-1,1):
            q.tube((.27,s*.02,.44),(.22,s*.04,.54),.01,'Holz dunkel',.004,4)


b, r = city_parts(), Random(33)
ZX, ZD = 12.2, -36.8                        # the animal enclosure
Z = Plot(None,ZX,ZD,0.,-.1)
zaunlinie(b,[Z.point(u,v)[:2] for u,v in ((-3.6,-2.6),(3.4,-2.6),(3.9,.6),(3.4,2.7),(-2.8,2.7),(-3.9,.8),(-3.6,-2.6))])
q = Plot(b,*Z.point(.5,1.5)[:2],gelaende(*Z.point(.5,1.5)[:2]),-.3)
q.block(0.,0.,.4,2.3,1.3,.8,'Holz')
for i in range(12):
    q.block(-1.1+.2*i,-.66,.4,.03,.03,.78,'Holz dunkel')
satteldach(q,2.3,1.3,.8,.62,'Pfannen','Holz',.16)
tafel(q,-.4,.02,.7,.62,'Holz dunkel',-.685)
tafel(q,.65,.3,.3,.26,'Fenster hell',-.69)
for u,v,k,m,h in ((-2.2,-.9,1.,'efe6d6',False),(-1.7,-1.5,.9,'efe6d6',False),(-2.7,-1.7,.62,'efe6d6',False),(-.4,-1.4,1.,'8a6a4c',True),(.3,-1.9,.95,'5d4a3b',True),(-.9,.3,.7,'b08a62',True),
                  (1.7,-1.,1.45,'8d857c',False),(2.5,-1.7,1.35,'7a6a5c',False),(-2.5,.9,.95,'efe6d6',False),(2.6,.9,1.3,'8d857c',False),(2.,1.7,.8,'b08a62',True)):
    tier(b,*Z.point(u,v)[:2],r.uniform(0.,tau),k*1.15,m,h)
q = Plot(b,*Z.point(-.6,-.4)[:2],0.,.3)     # hay in its rack
q.block(0.,0.,.2,.7,.3,.3,'d8b45c')
for u in (-.36,.36):
    q.block(u,0.,.22,.04,.36,.44,'Holz dunkel')
b.draw('Tiergehege',0,0,0)

b = city_parts()                            # the playground, with a wooden ship in the sand
PX, PD = -5.9,-29.4
b.face([(PX+2.3*cos(a)*(1+.08*sin(3*a)),PD+1.9*sin(a)*(1+.06*cos(2*a)),gelaende(PX+2.3*cos(a),PD+1.9*sin(a))+.05) for a in (tau*i/36 for i in range(36))],'Spielsand')
q = Plot(b,PX-.3,PD+.2,gelaende(PX,PD)+.03,.35)
rumpf(q,[(-1.1,.1,0.,.18,.6),(-.7,.34,0.,.14,.46),(.5,.36,0.,.14,.44),(.9,.26,0.,.16,.6)],'Holz','Holz dunkel','Holz')
q.vertical(-.1,0.,.4,1.75,.03,'Holz',n=6)
q.face([(-.1,-.42,.95),(-.1,.42,.95),(-.22,.36,1.6),(-.22,-.36,1.6)],'Signalrot')
q.face([(-.115,-.42,.95),(-.115,.42,.95),(-.235,.36,1.6),(-.235,-.36,1.6)][::-1],'Signalrot')
for s in (-1,1):
    q.tube((.6,s*.3,.46),(-.1,0.,1.5),.01,'Holz dunkel',n=3)
q.face([(.95,-.12,.5),(1.75,-.12,.03),(1.75,.12,.03),(.95,.12,.5)],'Gold')
q.face([(.95,-.12,.49),(1.75,-.12,.02),(1.75,.12,.02),(.95,.12,.49)][::-1],'Gold')
q = Plot(b,PX+.9,PD-1.1,gelaende(PX,PD)+.03,-.2)
for u in (-.7,.7):
    for s in (-1,1):
        q.tube((u,s*.3,0.),(u,0.,.95),.026,'Holz',n=5)
q.tube((-.75,0.,.95),(.75,0.,.95),.026,'Holz',n=5)
for u,m in ((-.33,'Signalrot'),(.33,'Schiffsblau')):
    for s in (-.1,.1):
        q.tube((u+s,0.,.94),(u+s,.06,.26),.006,'Stahl dunkel',n=3)
    q.block(u,.06,.25,.26,.1,.025,m)
b.draw('Spielplatz',0,0,0)

b, r = city_parts(), Random(1914)           # allotments behind the dike of the Emscher
lauben, gruen = ('Signalrot','Schiffsblau','Hecke','Putz ocker','Holz'), city_parts()
for i in range(3):
    for j in range(8):
        d = -9.4+3.05*j
        x = float(emscher(d))-4.1-2.75*i
        if x < -30.:
            continue
        q = Plot(b,x,d,0.,atan2(1.,.2235)-pi/2)
        q.block(.5,.5,.3,.95,.75,.6,r.choice(('Holz','Putz weiß','Putz creme','Holz')))
        satteldach(Plot(q,.5,.5),.95,.75,.6,.3,r.choice(('Pfannen','Pfannen alt','Schiefer')),'Holz',.1)
        tafel(Plot(q,.5,.125),-.2,.02,.2,.44,r.choice(lauben))
        tafel(Plot(q,.5,.125),.22,.22,.22,.2,'Fenster hell' if r.random() < .6 else 'Fenster')
        for k in range(3):
            q.block(-.75,-1.+.52*k,.03,.95,.3,.08,'Beet' if k%2 else 'Gartenerde')
            for m in range(5):
                q.block(-1.1+.18*m,-1.+.52*k,.1,.08,.16,.1,r.choice(('Hecke','Rasen','Gold','Signalrot')))
        zaun_ = Plot(gruen,x,d,0.,atan2(1.,.2235)-pi/2)
        zaun_.block(0.,1.42,.12,2.5,.1,.3,'Hecke')
        zaun_.block(-1.25,0.,.12,.1,2.75,.3,'Hecke')
b.draw('Kleingärten',0,0,0)
gruen.draw('Clipped hedges • Kleingärten',0,0,0)
for i in range(26):
    d = r.uniform(-10.,13.)
    x = float(emscher(d))-r.uniform(3.2,10.5)
    baum(x,d,r.uniform(1.,1.6),1.2,wood.choice((linde,ahorn,weide)),11,9,.86)
hain()

wiese = Batch([foliage('Wiesenblume '+h,h) for h in ('fbf6ea','f4d34c','f3ead6','d9b7d8')])
for _ in range(5200):                       # daisies and buttercups in drifts
    x, d = wood.uniform(-20.,20.), wood.uniform(-62.,-6.)
    if sin(.6*x+.3*d)+sin(.41*d-.7*x)+wood.uniform(-1,1) < .5 or zu_nah(x,d,0.) or hypot(x-PX,(d-PD)*1.2) < 2.7 or hypot(x-ZX,d-ZD) < 4.8 or (d > -17. and x > -1.8):
        continue
    c, k = xyz(x,d,gelaende(x,d)+.045), wood.uniform(.03,.05)
    wiese.face([c+xyz(cos(t),sin(t),.2)*k for t in (0.,1.57,3.14,4.71)],wood.choice((0,0,1,1,2,3)))
wiese.flush('Ground cover • Wiesenblumen')


# --- Visitors and light --------------------------------------------------------------------

group('24  •  Besucher und Licht')
sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
r = Random(404)


def leute(weg, breit, count, a=0., c=1.):
    for _ in range(count):
        x, d, _ = weg.at(weg.length*(a+(c-a)*r.random()),r.uniform(-.75,.75)*breit)
        yield x, d, 0., r.choice((1,2,2,3))


vorn = [*leute(WEGE[3][0],.6,12,.12),*leute(WEGE[4][0],.5,14,.05,.95)]
mitte_ = [*leute(RUNDWEG,.5,40),*leute(LEINPFAD,.4,9,.3,.8),*leute(WEGE[7][0],.4,6),*leute(WEGE[5][0],.3,2)]
mitte_ += [(PX+r.uniform(-1.7,1.9),PD+r.uniform(-1.4,1.5),0.,r.choice((1,1,2))) for _ in range(9)]
mitte_ += [(*Z.point(u,v)[:2],0.,n) for u,v,n in ((-2.,-3.,3),(.3,-3.05,2),(2.1,-3.,3),(-4.4,-1.1,2),(-.2,-1.,1))]
hinten = [(*S.point(r.uniform(-4.4,4.4),r.uniform(-3.1,-2.15))[:2],0.,r.choice((1,2,2))) for _ in range(15)]
hinten += [*leute(WEGE[6][0],.4,8),*leute(LEINPFAD,.4,7,.8,1.),*leute(WEGE[8][0],.35,6),*leute(INSELWEG,.3,9,.2,.75)]
fuss = [(GX+rad*cos(a),GD+rad*sin(a),0.,r.choice((1,2,2,3))) for rad,a in ((r.uniform(3.6,4.1),r.uniform(-2.9,-.3)) for _ in range(26))]
fuss += [(r.uniform(5.6,7.9),r.uniform(1.2,2.6),0.,r.choice((1,2,3))) for _ in range(9)]
fuss += [(*Plot(None,AX,AD,0.,AT).point(r.uniform(-4.,1.),r.uniform(-4.,-3.3))[:2],0.,r.choice((1,2,3))) for _ in range(16)]
for label,seed,gruppe,k,hoch_ in (('Besucher im Park',1,vorn,.46,.035),('Besucher am Teich',2,mitte_,.4,.035),('Besucher am Schloss',3,hinten,.32,.05),('Besucher am Gasometer',4,fuss,.22,.05)):
    strollers(label,seed,gruppe,sommer,k,ground=lambda x,d,z,h=hoch_: gelaende(x,d)+h)
auf_dach = [(GX+.98*cos(a),GD+.98*sin(a),TOP-.02,n) for a,n in ((-2.4,2),(-1.7,1),(-1.1,3),(-.4,2),(.5,1))]
strollers('Aussicht auf dem Gasometer',5,auf_dach,sommer,.22)
bruecke = [(*rahmen(s)[0][:2],rahmen(s)[0][2]+.01,n) for s,n in ((2.4,1),(5.,2),(8.6,1),(11.8,2),(15.2,2),(18.4,1),(21.6,2),(25.4,1),(30.4,2))]
strollers('Auf der Brücke',6,bruecke,sommer,.32)
halt = [(*fahrweg(HALT+u,.62)[:2],fahrweg(HALT+u,.62)[2]+.03,n) for u,n in ((.5,2),(1.4,1),(2.3,3),(3.4,2))]
strollers('Haltestelle Neue Mitte',7,halt,sommer,.2)
b, r = city_parts(), Random(21)
for x,d,turn,m in ((-6.6,-37.3,.3,'Signalrot'),(6.2,-37.,-.4,'Schiffsblau'),(-7.6,-45.4,.7,'Gold'),(7.6,-47.2,.2,'Putz weiß'),(-2.4,-43.6,-.3,'Schiffsblau'),
                   (-10.8,-39.4,-.2,'Putz weiß'),(12.2,-47.6,.5,'Signalrot')):
    q = Plot(b,x,d,gelaende(x,d),turn)     # picnics
    q.block(0.,0.,.03,1.05,.78,.02,m)
    q.block(.1,.05,.09,.2,.14,.1,'Holz')
    for i in range(r.choice((2,3,4))):
        a = 1.9*i+r.uniform(-.3,.3)
        p = Plot(q,.42*cos(a),.3*sin(a),.04,a)
        hemd = r.choice(sommer)
        p.vertical(0.,0.,0.,.24,.075,hemd,.055,6)
        lathe(p,0.,0.,[(.23,.03),(.27,.052),(.33,.052),(.38,.02)],r.choice(('c1845a','ebad87','a36643')),7)
        for v in (-.05,.05):
            p.tube((0.,v,.05),(-.26,v,.04),.032,r.choice(('293445','4a595f','594236')),.026,5)
b.draw('Picknick',0,0,0)
b = city_parts()
q = Plot(b,*(GX+3.75*cos(-2.45),GD+3.75*sin(-2.45)),.05,-.75)              # a flywheel on the forecourt
q.block(0.,0.,.05,.5,.24,.1,'Beton')
schlauch(q,[(.3*cos(t),0.,.4+.3*sin(t)) for t in (tau*i/24 for i in range(25))],.032,'Rost',6)
for i in range(4):
    q.tube((-.3*cos(pi*i/4),0.,.4-.3*sin(pi*i/4)),(.3*cos(pi*i/4),0.,.4+.3*sin(pi*i/4)),.014,'Rost',n=4)
for a in (-2.75,-2.2,-1.95,-1.1,-.75):      # box trees in tubs
    x, d = GX+3.95*cos(a), GD+3.95*sin(a)
    lathe(b,x,d,[(.05,.07),(.16,.09)],'Rost',8)
    lathe(b,x,d,[(.16,.05),(.24,.13),(.33,.14),(.42,.04)],'Hecke',8)
b.draw('Vorplatz',0,0,0)
b = city_parts()
for u,s in ((-3.6,1),(-2.8,-1),(-2.,1),(2.1,-1),(2.9,1),(3.7,-1)):       # the café on the terrace
    q = Plot(b,*S.point(u,-2.55+.24*s)[:2],.05)
    lathe(q,0.,0.,[(0.,.05),(.02,.02),(.14,.012)],'Stahl dunkel',6)
    lathe(q,0.,0.,[(.14,.11),(.155,.11)],'Putz weiß',10)
    q.vertical(0.,0.,.15,.5,.01,'Holz',n=4)
    lathe(q,0.,0.,[(.43,.3),(.435,.3),(.54,.02)],('Schiffsweiß','Signalrot')[s > 0],8)
    for a in (.4,2.2,4.1):
        q.block(.19*cos(a),.19*sin(a),.07,.07,.07,.02,'Holz')
        q.block(.225*cos(a),.225*sin(a),.12,.03,.03,.1,'Holz')
b.draw('Schlosscafé',0,0,0)


def radler(b, x, d, h, m, k=1.2):
    q = Plot(b,x,d,gelaende(x,d)+.035,h,k)
    for u in (-.13,.13):
        ring = [(u+.075*cos(i*tau/10),0.,.075+.075*sin(i*tau/10)) for i in range(11)]
        for a,c in zip(ring,ring[1:]):
            q.tube(a,c,.006,'Stahl dunkel',n=3)
    for a,c in (((-.13,0.,.075),(0.,0.,.075)),((0.,0.,.075),(-.05,0.,.19)),((-.04,0.,.17),(.1,0.,.18)),((.1,0.,.2),(.13,0.,.075))):
        q.tube(a,c,.008,m,n=4)
    q.tube((-.05,0.,.2),(.02,0.,.34),.035,m,.045,6)
    q.vertical(.03,0.,.35,.41,.026,'ebad87',.022,6)
    q.tube((.02,0.,.31),(.1,0.,.22),.012,m,n=4)
    q.tube((-.04,0.,.19),(.03,0.,.09),.018,'293445',.012,4)


b = city_parts()
for weg,s,u,m,z in ((LEINPFAD,30.,.2,'c8442f',0.),(LEINPFAD,31.2,-.1,'3f6fa4',0.),(LEINPFAD,45.,.15,'e2b23c',pi),(INSELWEG,14.,.1,'4f7d56',0.),
                    (INSELWEG,24.,-.1,'f2ece0',pi),(WEGE[4][0],9.,.1,'d9793a',0.),(WEGE[4][0],24.,-.2,'3f6fa4',pi)):
    x, d, h = weg.at(s,u)
    radler(b,x,d,h+z,m,1.45 if d < -36. else 1.2)
b.draw('Radfahrer',0,0,0)


def bank(p, x, d, turn, k=1.):
    q = Plot(p,x,d,gelaende(x,d),turn,k)
    for u in (-.22,.22):
        q.block(u,0,.08,.04,.17,.2,'Stahl dunkel')
    q.block(0,0,.19,.62,.19,.03,'Holz')
    q.block(0,.1,.31,.62,.03,.14,'Holz')


def laterne(p, x, d, h):
    z = gelaende(x,d)
    lathe(p,x,d,[(z-.05,.05*h),(z+.08*h,.045*h),(z+.12*h,.022*h),(z+.88*h,.016*h)],'Stahl dunkel',6)
    lathe(p,x,d,[(z+.87*h,.05*h),(z+.9*h,.075*h),(z+.98*h,.08*h),(z+h,.05*h)],'Lampenkopf',8)
    lathe(p,x,d,[(z+h,.1*h),(z+1.05*h,.02*h)],'Stahl dunkel',8)


p, lichter = city_parts(), []
for weg,w,h,schritt,seite,jede in ((RUNDWEG,.52,1.15,4.4,1,2),(LEINPFAD,.42,.95,4.2,1,2),(WEGE[3][0],.62,1.3,4.6,1,1),(WEGE[4][0],.5,1.3,5.2,1,2),
                                   (INSELWEG,.36,.8,4.6,-1,3),(WEGE[6][0],.42,.8,3.4,-1,2),(ALLEE,.95,.95,2.9,1,2),(ARENAWEG,.88,.9,3.6,-1,2)):
    for i,s in enumerate(schritte(1.8,weg.length-1.2,schritt)):
        x, d, t = weg.at(s,seite*(w+.16))
        if not (-62. < d < 17.) or vom_kanal(x,d) < .8 or hypot(x-GX,d-GD) < 3.6:
            continue
        laterne(p,x,d,h)
        if i%jede == 0 and abs(x) < 24. and d > -50.:
            lichter.append((x,d,gelaende(x,d)+.93*h,h))
        if weg not in (ALLEE,ARENAWEG) and i%2:
            x, d, t = weg.at(s+1.3,seite*(w+.22))
            bank(p,x,d,t+(pi if seite > 0 else 0.),1.15 if d < -30. else 1.)
p.draw('Laternen und Bänke',0,0,0)
for x,d,z,h in lichter:
    licht('Laterne',x,d-.05,z,34.*h*h,.08)
for a,z,power in ((-2.75,0.,130.),(-2.05,0.,150.),(-1.2,0.,150.),(-.62,0.,120.)):      # floodlights up the drum
    ort_ = (GX+5.7*cos(a),GD+5.7*sin(a),.25)
    strahler('Gasometer • Strahler',ort_,(GX+2.6*cos(a),GD+2.6*sin(a),4.8),3.7*power,'ffc58a',.4,1.6)
for a in (-2.5,-1.57,-.7):
    strahler('Gasometer • Dach',(GX+1.7*cos(a),GD+1.7*sin(a),TOP+.55),(GX+2.6*cos(a),GD+2.6*sin(a),WAND+.1),16.,'ffd9a8',.2,2.6)
for u,v,z,ziel,power in ((-2.6,-3.6,.2,(-2.4,-1.5,1.5),48.),(0.,-3.7,.2,(0.,-1.7,1.8),62.),(2.6,-3.6,.2,(2.4,-1.5,1.5),48.),(5.6,.2,.2,(3.6,.2,1.4),30.),(5.6,4.4,.2,(3.7,4.4,.9),30.)):
    strahler('Schloss • Strahler',S.point(u,v,z),S.point(*ziel),power,'ffcf98',.35)
for s in (6.6,12.4,17.,22.4,28.6):          # the lit deck of the bridge
    p_, t, side, auf = rahmen(s)
    licht('Slinky Springs',*(p_+auf*.5),15.,.12,'fff0d6')
M = Plot(None,*neben(9.2,5.75))
for u,v in MASTEN:
    strahler('Flutlicht',M.point(u,v,2.55),M.point(.3*u,.3*v,0.),70.,'f2f6ff',.25,1.7)
A_ = Plot(None,AX,AD,0.,AT)
for u,v in ((-2.6,-4.3),(1.4,-4.3)):
    strahler('Arena • Strahler',A_.point(u,v,.2),A_.point(.7*u,-2.2,1.),46.,'8fb4ff',.4)
C_ = Plot(None,CX,CD,float(basis(CD)),CT)
for u in (-5.4,-2.4,.8,4.2):
    licht('Centro • Promenade',*C_.point(u,-3.1,1.1),26.,.2)
licht('Centro • Kuppel',*C_.point(-5.2,-.35,1.7),20.,.3)
licht('Haltestelle',*fahrweg(HALT+2.)[:2],fahrweg(HALT)[2]+.5,9.,.12)
for i,g in enumerate(GASSEN[:3]):
    for s in (6.,12.5):
        x, d, _ = g.at(s+1.3*i,.3)
        licht('Eisenheim',x,d,gelaende(x,d)+.8,17.,.12)
print('Lampen',anzahl[0])
