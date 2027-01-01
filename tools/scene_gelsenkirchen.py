"""Gelsenkirchen. The Nordstern park from the south bank of the Rhine-Herne Canal, up to Hercules on the pit tower.

The camera looks north. The canal runs east-northeast and crosses the picture from the lower left
to the upper right. One unit is seven metres at the bridge, ten at the pit and more in the town.
"""
from bisect import bisect
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 13.5, 190., 4.25
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import frieze, lathe, polygon, rings, strollers
from hillside import Batch, TreeSpan, color, foliage, key, lighting, moments

hand = Random(1951)
garten_hand = Random(1997)

for name,tone,shade in (
        ('Kanalstein','a39b8c','4f4a43'), ('Uferstein','a89f90','70685c'), ('Sandweg','d8c8a6','b39f7b'), ('Kies','ead9b2','c6af84'), ('Pflaster','bcb3a6','90877b'), ('Basalt grau','8b8378','655e56'),
        ('Rasen','86a349','5a7c36'), ('Wiese','8c9f4b','5f7836'), ('Haldengras','969d51','636f39'), ('Kohle','4a4744','2b2a2a'),
        ('Beton','cac3b6','9b9488'), ('Beton hell','ece4d4','cbc1ae'), ('Beton dunkel','7b7772','56534f'),
        ('Putz weiß','f3ecdf','d8cfbe'), ('Putz creme','eed9b0','cfb687'), ('Putz ocker','dfae69','b98647'), ('Putz grau','cdc7bc','a7a095'),
        ('Rost','a9603a','6c3922'), ('Kiesdach','a8a197','827b72'), ('Beet','56743a','3d5529'), ('Gartenerde','7a6246','584531'), ('Spielfeld','799742','53732f'), ('Sand','ead4a4','cdb27e')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.014))
for name,tone,shade in (('Klinker','87493b','5d3329'), ('Klinker dunkel','6d3a30','4a2821')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.6,1.8,2.1),.012)),course=.05)
for name,tone in (('Ziegel','b4573d'), ('Ziegel dunkel','7d4a3e'), ('Pappe rot','c4503a'), ('Pappe grün','5d8a62'), ('Pappe blau','5b86a8')):
    surface(name,tone,.72)
surface('Brückenrot','cf2b26',.36,texture=('ab1f1e',(1.2,1.2,1.2),.003))
surface('Förderrot','b8452f',.5,texture=('8a3022',(3.,3.,3.),.004))
surface('Stahl','8f959b',.42,.5)
surface('Stahl dunkel','3c4147',.5,.35)
surface('Gitterrost','b4b1a8',.6,texture=('918e87',(4.,4.,9.),.004))
surface('Stahl weiß','ecebe6',.45,.1)
surface('Gold','e9b44b',.3,.5,glow=.5)
surface('Aluminium hell','ece5da',.5,.12,texture=('cfc7bb',(5.,5.,5.),.012))
surface('Herkulesblau','2c62c0',.55)
surface('Schiffsweiß','f7f3ea',.4)
surface('Schiffsblau','2a5c9c',.4)
surface('Unterwasser','6e2a26',.55)
surface('Rumpf schwarz','2f3338',.42)
surface('Holz','a4754a',.62,texture=('6f4a2c',(4.,4.,.8),.01))
surface('Lampenkopf','ffd9a0',.3,glow=5.2)
surface('Hecke','4c6b34',.85,texture=('304a24',(6.,6.,6.),.03))
surface('Pappel','48603a',.85)
surface('Pappel hell','5f7743',.85)


def glas(name, tone, light, power, rough=.16, metal=.35, evening=.35):
    """Glass that mirrors the sky by day and shines in its own colour after dark."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*dict(evening=evening,day=.05).get(m,1.),frame)


glas('Fenster','5d6a74','ffc277',.02,.14,.5)
glas('Fenster hell','7b7a72','ffbf6e',1.8,.2,.3,.45)
glas('Turmglas rot','8fb0c4','ff2016',1.15,evening=.08)
glas('Turmglas blau','93b6ca','2f8dff',1.15,evening=.08)
glas('Turmglas magenta','8fb0c4','e0218e',1.1,evening=.08)
glas('Turmglas grün','93b6ca','1fc45c',1.,evening=.08)
glas('Fuge','c4472c','ff7a22',2.6,.5,0.,.35)
glas('Arenaglas','8fa3b6','4a90ff',2.6,evening=.35)
glas('Arenadach','f4f5f2','cfe2ff',.16,.6,0.,.2)
glas('Zeltbahn','fbf6ea','eef3c4',.42,.62,0.,0.)
glas('Flamme','ffa648','ff7d22',7.,.6,0.,.9)
glas('Bühnenlicht warm','f5a45e','ff903b',4.3,.45,0.,.21)
glas('Bühnenlicht kühl','5b9baf','45c3ff',3.8,.45,0.,.24)
glas('Backbord','cc271c','ff290d',5.5,evening=.69)
glas('Steuerbord','217f65','34ff8c',4.,evening=.74)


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
    """A smooth way through (x, d) points, measured in metres along it."""
    def __init__(self, points, n=10):
        q = [points[0],*points,points[-1]]
        self.p = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*four))
                  for four in zip(q,q[1:],q[2:],q[3:]) for t in (i/n for i in range(n))]+[tuple(points[-1])]
        self.s = [0.]
        for a,b in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.length = self.s[-1]

    def _on(self, s):
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        a, b = self.p[i], self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i] or 1.)
        return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t

    def at(self, s, u=0.):
        """x, d and heading at s metres, u metres to the right of the way."""
        (a,b), (c,e), (x,d) = self._on(s-.15), self._on(s+.15), self._on(s)
        h = atan2(e-b,c-a)
        return x+u*sin(h), d-u*cos(h), h

    def near(self, x, d):
        return min(hypot(x-a,d-b) for a,b in self.p)


def schritte(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def band(b, weg, u0, u1, z, m, step=.7, s0=0., s1=None):
    """A strip between two offsets of a way. z is a level or a function of (x, d)."""
    hoch = z if callable(z) else lambda x,d: z
    reihe = [[(x,d,hoch(x,d)) for x,d,_ in (weg.at(s,u1),weg.at(s,u0))] for s in schritte(s0,weg.length if s1 is None else s1,step)]
    for (a,c),(e,f) in zip(reihe,reihe[1:]):
        b.face([a,e,f,c],m)


def schlauch(b, punkte, r, m, n=10):
    """A smooth tube through the points."""
    ps, seite, reihen = [Vector(p) for p in punkte], None, []
    for i,p in enumerate(ps):
        t = (ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        seite = t.orthogonal().normalized() if seite is None else (seite-t*seite.dot(t)).normalized()
        quer_ = t.cross(seite)
        reihen.append([tuple(p+(seite*cos(k*tau/n)+quer_*sin(k*tau/n))*r) for k in range(n)])
    rings(b,reihen,m)


def tafel(q, u, z, w, h, m, y=-.012):
    """A flat panel on the front of a wall."""
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def seiten(q, w, l):
    """The front, the left and the right wall of a block w across and l deep, each with its width."""
    return (Plot(q,0.,-l/2),w),(Plot(q,-w/2,0.,0.,-pi/2),l),(Plot(q,w/2,0.,0.,pi/2),l)


anzahl = [0]


def licht(name, x, d, z, power, size=.1, tint='ffbe78', ziel=None):
    anzahl[0] += 1
    ob = lamp(name,xyz(x,d,z),power,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False                # the canal mirrors the lamp heads, not the light source
    return ob


A, BX, BD = .47, 3.8, -4.5              # bearing of the canal and the middle of the bridge
W, WASSER, EMSCHER = 4.1, -.62, 10.4
TX, TY = -8.9, 4.5                      # the round stage


def kanal(X, Y):
    """Scene position X metres along the canal from the middle of the bridge, Y toward the north bank."""
    return BX+cos(A)*X-sin(A)*Y, BD+sin(A)*X+cos(A)*Y


def ufer(x, d):
    """Canal axes of a scene position, the reverse of kanal."""
    return (x-BX)*cos(A)+(d-BD)*sin(A), (d-BD)*cos(A)-(x-BX)*sin(A)


def linie(x, Y):
    """Depth at which the line Y crosses the column x."""
    return BD+(Y+(x-BX)*sin(A))/cos(A)


town = bd.City('Horst',358,near=20.,far=104.,top=.406,level=-.03,turn=.45,shrink=.42,cell=(8.8,7.2),
               storey=.33,pitch=.25,haze=(.05,.5),start=11.,paint=70.)


group('09  •  Rhein-Herne-Kanal')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1f4d55'), color('5f9d98')


def welle(X, Y, level=WASSER):
    x, d = kanal(X,Y)
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,level+.011*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d))


grid_mesh('Rhein-Herne-Kanal',224,24,lambda i,j: welle(-40.+.35*i,-4.2+8.4*j/24),'Fjord')
grid_mesh('Hafenbecken',16,10,lambda i,j: welle(TX-1.85+3.7*i/16,4.2+j/10*(TY-4.2+sqrt(max(.01,1.86**2-(1.85*(i/8-1))**2)))),'Fjord')


def bogenlauf(X):
    """The Emscher swings a little to both sides of its line."""
    return .2*sin(.42*X)+.12*sin(.93*X+1.)


grid_mesh('Emscher',146,3,lambda i,j: welle(-35.+.49*i,EMSCHER+bogenlauf(-35.+.49*i)-.8+.533*j,-.15),'Fjord')


def nord(X, Y):
    """Level of the north bank: the park, the bed of the Emscher and the hole for the amphitheatre."""
    if hypot(X-TX,Y-TY) < 3.05 or (abs(X-TX) < 3.05 and Y < TY):
        return -1.4
    e, d = abs(Y-EMSCHER-bogenlauf(X)), kanal(X,Y)[1]
    z = -.42 if e < .56 else -.42+.46*(e-.56)/.34 if e < .9 else .04 if e < 1.05 else 0.
    return z if d < 16. else min(z,(town.base(max(20.,d))-.14)*min(1.,(d-16.)/3.))   # below the streets of the town


reihen = [4.85,5.3,6.,6.8,7.6,8.4,9.1,9.35,9.5,9.67,9.84,10.4,10.96,11.13,11.3,11.45,11.9]


def parkpunkt(i, j):
    X, Y = -35.+.5*i, reihen[min(j,16)]
    if 7 <= j <= 15:
        Y += bogenlauf(X)
    if j > 16:                              # past the Emscher the sheet fans out to the edge of the town
        x, d = kanal(X,Y)
        d += (max(27.,d+3.)-d)*(j-16)/12
        return xyz(x,d,nord(*ufer(x,d)))
    return xyz(*kanal(X,Y),nord(X,Y))


TEICH = (-13.4,-29.5,3.5,2.7)                # the pond among the trees


def sued(x, d):
    """Level of the south bank, a lawn with a hollow for the pond."""
    r = hypot((x-TEICH[0])/TEICH[2],(d-TEICH[1])/TEICH[3])+.07*sin(3*atan2(d-TEICH[1],x-TEICH[0])+.6)
    return -.012+.012*sin(.7*x+.3*d)*sin(.23*d-.4*x)-.42*max(0.,min(1.,(1.12-r)/.24))


grid_mesh('Continuous park',144,28,parkpunkt,'Wiese')
grid_mesh('Continuous park',96,104,lambda i,j: (lambda x: (lambda d: xyz(x,d,sued(x,d)))(-82.+(linie(x,-4.85)+82.)*j/104))((i/48-1)*(17.+12.*j/104)),'Rasen')
grid_mesh('Teich',24,18,lambda i,j: xyz(x:=TEICH[0]-4.2+.35*i,d:=TEICH[1]-3.3+6.6*j/18,-.16+.004*sin(3.1*x+2.*d)),'Fjord')

stein = Random(5)
for s in (1,-1):
    hang = [(-.28,-1.05),(-.1,-.78),(.05,-.61),(.2,-.47),(.36,-.32),(.52,-.18),(.68,-.06),(.8,.015)]
    for x0,x1 in ((-40.,TX-3.),(TX+3.,38.)) if s > 0 else ((-40.,38.),):
        n = round((x1-x0)/(.2 if s > 0 else .5))

        def schuettung(i, j):
            o, z = hang[j]
            rau = .075*(0 < j < 7)
            x, d = kanal(x0+(x1-x0)*i/n+stein.uniform(-.07,.07)*(0 < i < n),s*(W+o+stein.uniform(-rau,rau)))
            return xyz(x,d,z+stein.uniform(-rau,rau))

        ob = grid_mesh('Canal bank',n,7,schuettung,'Kanalstein')
        ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))
        if s < 0:
            ob.data.flip_normals()
b = city_parts()
for _ in range(900):                        # loose blocks along the waterline
    X, Y = stein.uniform(-40.,38.), W+stein.uniform(-.05,.62)
    if TX-3.3 < X < TX+3.3 or -21. < X < -13.4:
        continue
    r, t = stein.uniform(.05,.12), stein.uniform(0,tau)
    x, d = kanal(X,Y)
    ring = [(x+r*stein.uniform(.75,1.15)*cos(t+k*tau/5),d+r*stein.uniform(.6,.95)*sin(t+k*tau/5)) for k in range(5)]
    z = -.61+.72*(Y-W)
    rings(b,[[(u,v,z-.03) for u,v in ring],[(x+.75*(u-x),d+.75*(v-d),z+r*.75) for u,v in ring]],'Uferstein')
b.draw('Ufersteine',0,0,0)
b = city_parts()
for x0,x1,Y in ((-40.,TX-4.1,5.2),(-3.6,38.,5.2),(-40.,38.,-5.2)):
    band(b,Weg([kanal(x0,Y),kanal(x1,Y)],2),-.27,.27,.014,'Sandweg',2.)
b.draw('Towpath',0,0,0)


group('10  •  Amphitheater')
b = city_parts()
q = Plot(b,*kanal(TX,TY),0.,A)
R0, STUFEN, TIEFE, HOCH = 1.75, 6, .25, .17
a0, a1 = -.1, pi+.1
lathe(q,0.,0.,[(-1.,1.3),(-.36,1.3),(-.36,1.36),(-.29,1.36)],'Beton hell',40)
lathe(q,0.,0.,[(-.289,1.2),(-.27,1.2)],'Holz',40)
for i in range(STUFEN):
    r, z = R0+i*TIEFE, -.18+(i+1)*HOCH
    for k in range(36):
        (c,s),(e,f) = ((cos(a),sin(a)) for a in (a0+(a1-a0)*k/36,a0+(a1-a0)*(k+1)/36))
        q.face([(r*e,r*f,z-HOCH),(r*c,r*s,z-HOCH),(r*c,r*s,z),(r*e,r*f,z)],'Beton')
        q.face([(r*c,r*s,z),((r+TIEFE)*c,(r+TIEFE)*s,z),((r+TIEFE)*e,(r+TIEFE)*f,z),(r*e,r*f,z)],'Beton hell')
    for k in range(1,6):                    # the stairs between the blocks
        t = a0+(a1-a0)*k/6
        Plot(q,(r+.06)*cos(t),(r+.06)*sin(t),z,t-pi/2).block(0.,0.,.04,.2,.12,.09,'Beton')
RA = R0+STUFEN*TIEFE
oben = -.18+STUFEN*HOCH
for k in range(36):                         # the gangway along the top row
    (c,s),(e,f) = ((cos(a),sin(a)) for a in (a0+(a1-a0)*k/36,a0+(a1-a0)*(k+1)/36))
    q.face([(RA*c,RA*s,oben),((RA+.28)*c,(RA+.28)*s,oben),((RA+.28)*e,(RA+.28)*f,oben),(RA*e,RA*f,oben)],'Pflaster')
    if k%2 == 0:
        q.vertical((RA+.25)*c,(RA+.25)*s,oben,oben+.16,.008,'Stahl dunkel',n=4)
schlauch(q,[((RA+.25)*cos(a),(RA+.25)*sin(a),oben+.16) for a in (a0+(a1-a0)*k/36 for k in range(37))],.01,'Stahl dunkel',4)


def spundwand(p, a, c, z0, z1):
    """Rusty sheet piling with a coping between two points."""
    l = hypot(c[0]-a[0],c[1]-a[1])
    q, n = Plot(p,*a,0.,atan2(c[1]-a[1],c[0]-a[0])), max(1,round(l/.16))
    k = l/n
    for i in range(n):
        for (u,v),(e,f) in (((0.,0.),(.3,0.)),((.3,0.),(.5,.06)),((.5,.06),(.8,.06)),((.8,.06),(1.,0.))):
            q.face([((i+u)*k,v,z0),((i+e)*k,f,z0),((i+e)*k,f,z1),((i+u)*k,v,z1)],'Rost')
    q.block(l/2,.04,z1+.02+.004*(a[0] == c[0]),l+.06,.16,.05,'Beton dunkel')


K = Plot(b,BX,BD,0.,A)
for s in (-1,1):
    wand = [(TX+s*1.8,TY+.3),(TX+s*1.8,4.2)]
    spundwand(K,*wand[::s],-1.1,.08)   # the ribs face the harbour of the stage
    lo, hi = sorted((TX+s*1.8,TX+s*4.1))
    spundwand(K,(lo,4.2),(hi,4.2),-1.1,.08)
    K.block((lo+hi)/2,4.72,-.06,hi-lo,.95,.26,'Pflaster')
b.draw('Amphitheater • Ränge',0,0,0)


def boeschung(i, j):
    t = a0-.06+(a1-a0+.12)*i/44
    r, z = ((RA+.27,oben-.02),(RA+.45,oben-.1),(RA+.95,.32),(RA+1.35,.06),(RA+1.6,-.05))[j]
    return xyz(*q.point(r*cos(t),r*sin(t),z))


grid_mesh('Sunlit hillside',44,4,boeschung,'Wiese').data.flip_normals()
b = city_parts()
q = Plot(b,*kanal(TX,TY),0.,A)
for t,s in ((a0-.06,1),(a1+.06,-1)):         # walls close both ends of the tiers and the bank behind them
    profil = [(R0-.05,-1.1),(R0-.05,-.02)]+[(R0+i*TIEFE,-.18+(i+1)*HOCH+.05) for i in range(STUFEN)]+[(RA+.45,oben+.02),(RA+.95,.4),(RA+1.62,.03),(RA+1.62,-1.1)]
    seite = [[(r*cos(t+w),r*sin(t+w),z) for r,z in profil] for w in (-.03,.03)]
    q.face(seite[0] if s > 0 else seite[0][::-1],'Rost')
    q.face(seite[1][::-1] if s > 0 else seite[1],'Rost')
    for i in range(18):
        r = R0+.03+.17*i
        z = min(oben+.03,-.18+(int((r-R0)/TIEFE)+1)*HOCH) if r < RA+.4 else oben-(r-RA-.4)*.75
        if z > .02:
            rib = Plot(q,(r+.04)*cos(t),(r+.04)*sin(t),0.,t)
            rib.block(0.,0.,(z-1.)/2,.054,.083*r+.035,z+1.,'723823')
            if i%2:
                rib.block(0.,-s*(.042*r+.031),z-.237,.034,.019,.287,'Bühnenlicht warm')
    for k in range(len(profil)-1):
        q.face([seite[0][k+1],seite[0][k],seite[1][k],seite[1][k+1]],'Beton hell')
b.draw('Amphitheater • Wangen',0,0,0)

MASTEN, ZV = .86, 1.2                       # the two peaks of the tent and its middle behind the stage


def zelt(i, j):
    """The membrane hangs from two masts and is tied down at ten points."""
    t, k = i*tau/80, j/14
    zacke = abs(cos(5*t))
    r = 1/sqrt((cos(t)/2.25)**2+(sin(t)/1.75)**2)*(.88+.12*zacke**3)
    u, v = k*r*cos(t), k*r*sin(t)
    spitze = sum(exp(-hypot(u-s*MASTEN,v)/.56) for s in (-1,1))
    rand = 1.42-.12*zacke**2+.2*max(0.,-sin(t))
    return u, v+ZV, rand*k**2.4+(1-k**2.4)*1.5+1.18*spitze


grid_mesh('Zelt',80,14,lambda i,j: xyz(*q.point(*zelt(i,j))),'Zeltbahn')
b = city_parts()
q = Plot(b,*kanal(TX,TY),0.,A)
for s in (-1,1):
    q.vertical(s*MASTEN,ZV,.2,2.98,.035,'Stahl weiß',.02,8)
    q.vertical(s*MASTEN,ZV,2.66,2.74,.1,'Stahl weiß',.05,10)
for i in range(4,80,8):
    u, v, z = zelt(i,14)
    a = atan2(v-ZV,u)
    f = (u+.42*cos(a),v+.5*sin(a))
    q.tube((*f,oben-.35 if v > 0 else -.1),(u+.05*cos(a),v+.05*sin(a),z+.14),.02,'Stahl weiß',.014,6)
    q.tube((f[0]+.35*cos(a),f[1]+.3*sin(a),0.),(u+.05*cos(a),v+.05*sin(a),z+.13),.007,'Stahl dunkel',n=3)
for s in (-1,1):                            # sewn seams run down from the peaks
    for j in range(10):
        a = j*tau/10+.2
        punkte = []
        for r in (.12,.3,.55,.85):
            u, v = s*MASTEN+r*cos(a), .8*r*sin(a)
            punkte.append((u,v+ZV,1.515+1.18*sum(exp(-hypot(u-m*MASTEN,v)/.56) for m in (-1,1))))
        schlauch(q,punkte,.006,'Stahl',3)
b.draw('Zelt • Masten',0,0,0)


group('11  •  Doppelbogenbrücke')
SPITZE, SPANN, HOEHE = 2.4, 5.8, 5.2
DX, DY, LANG = .7006, -.7135, 7.28          # the deck runs from the north-west to the south-east head


def bogen(s, t):
    """A point of the western (s = -1) or eastern arch, t metres north along its plane. Each one peaks off centre."""
    o = t+s*SPITZE
    kurz = o*s < 0
    z = HOEHE*(1-(abs(o)/(SPANN-SPITZE if kurz else SPANN+SPITZE))**(2. if kurz else 1.5))
    return s*2.32-.122*t, .9925*t, z


def deck(e, v=0.):
    """A point of the deck, e metres from the middle toward the south-east and v to its left."""
    return DX*e-DY*v, DY*e+DX*v, .42+.16*(1-(e/LANG)**2)


b = city_parts()
K = Plot(b,BX,BD,0.,A)
for s in (-1,1):
    schlauch(K,[bogen(s,t) for t in schritte(-SPANN,SPANN,.2)],.095,'Brückenrot',12)
    for t in (-SPANN,SPANN):
        x, y, _ = bogen(s,t)
        K.block(x,y,.02,.62,.8,.3,'Beton')
        lathe(K,x,y,[(.16,.17),(.24,.17)],'Stahl dunkel',12)
    for i in range(12):
        t = (i-5.5)/5.5
        oben_ = bogen(s,-s*SPITZE+2.75*t)
        for v in (-.36,.36):
            K.tube(deck(s*3.35-3.3*t,v),oben_,.012,'Stahl dunkel',n=3)
halt = [[deck(e,v) for v in (-.36,.36)] for e in schritte(-LANG,LANG,.35)]
for (a,c),(e,f) in zip(halt,halt[1:]):
    K.face([a,e,f,c],'Beton hell')
    for p,r,o in ((a,e,-1),(c,f,1)):
        unten = [(x,y,z-.13) for x,y,z in (p,r)]
        K.face([unten[0],unten[1],r,p] if o < 0 else [unten[1],unten[0],p,r],'Brückenrot')
        for h,dicke in ((.2,.011),(.14,.005),(.08,.005)):
            K.tube((p[0],p[1],p[2]+h),(r[0],r[1],r[2]+h),dicke,'Stahl dunkel',n=4)
        K.tube(p,(p[0],p[1],p[2]+.2),.008,'Stahl dunkel',n=4)
b.draw('Doppelbogenbrücke',0,0,0)

# Both heads run down to the park on low banks, the northern one crosses the Emscher on a small bridge.
steg = Weg([kanal(*deck(-LANG)[:2]),kanal(-5.75,6.1),kanal(-5.5,7.7),kanal(-4.7,9.3),kanal(-4.3,11.4),kanal(-4.4,12.6)])
allee = Weg([kanal(*deck(LANG)[:2]),kanal(6.8,-6.95),kanal(12.,-12.6),kanal(18.,-19.4)])
bank, kies = city_parts(), city_parts()
for weg,lang in ((steg,2.4),(allee,2.6)):
    rampe = lambda s: .42*max(0.,1-s/lang)**1.3+.014
    for s,t in zip(schritte(0.,lang,.4),schritte(0.,lang,.4)[1:]):
        (a,c),(e,f) = (([(*weg.at(r,u)[:2],rampe(r)) for u in (.4,-.4)]) for r in (s,t))
        kies.face([a,e,f,c],'Sandweg')
        for u in (1,-1):
            p, r = (*weg.at(s,.4*u)[:2],rampe(s)-.004), (*weg.at(t,.4*u)[:2],rampe(t)-.004)
            p0, r0 = (*weg.at(s,u*(.42+1.6*rampe(s)))[:2],-.01), (*weg.at(t,u*(.42+1.6*rampe(t)))[:2],-.01)
            bank.face([p0,r0,r,p] if u > 0 else [r0,p0,p,r],'Wiese')
band(kies,steg,-.4,.4,.014,'Sandweg',.5,2.4,steg.length)
band(kies,allee,-.55,.55,.014,'Sandweg',.7,2.6,allee.length)
bank.draw('Bank',0,0,0)


group('12  •  Zeche Nordstern')
T = .45
ZX, ZD = -4.2, 10.4
b = city_parts()
q = Plot(b,ZX,ZD,0.,T,.955)


def riegel(p, u, v, w, l, h, n, turn=0., wand='Klinker', hell=.35):
    """A brick block w across and l deep with n rows of ribbon windows."""
    q = Plot(p,u,v,0.,turn)
    q.block(0.,0.,h/2,w,l,h,wand)
    q.block(0.,0.,h+.01,w+.04,l+.04,.05,'Klinker dunkel')
    q.block(0.,0.,h+.03,w-.1,l-.1,.02,'Kiesdach')
    for s,breit in seiten(q,w,l):
        for i in range(n):
            z, hoch = h*(i+.3)/n, .4*h/n
            s.block(0.,0.,z+hoch/2,breit-.16,.02,hoch+.035,'Stahl weiß')
            m = max(1,round((breit-.2)/.2))
            for k in range(m):
                tafel(s,(k+.5-m/2)*(breit-.2)/m,z,(breit-.2)/m-.022,hoch,'Fenster hell' if hand.random() < hell else 'Fenster',-.014)
    return q


# The shaft of the pit tower in its steel grid, the glass storeys and the open frame of the roof terrace.
frieze(q,0.,0.,[(0.,3.1,3.2),(1.35,3.1,3.2),(1.35,3.18,3.28),(1.42,3.18,3.28)],'Klinker')
for s,breit in seiten(q,3.1,3.2):
    for i in range(3):
        s.block(0.,0.,.3+.4*i,breit-.3,.02,.2,'Stahl weiß')
        for k in range(12):
            tafel(s,(k-5.5)*(breit-.36)/12,.22+.4*i,(breit-.36)/12-.025,.16,'Fenster hell' if hand.random() < .4 else 'Fenster',-.014)
q.block(0.,0.,2.9,1.94,1.94,3.1,'Klinker')
for s,breit in seiten(q,1.94,1.94):
    for u in (-.96,-.6,-.27,.27,.6,.96):
        s.block(u,-.008,2.9,.035,.03,3.1,'Stahl dunkel')
    for i in range(9):
        s.block(0.,-.006,1.5+.36*i,1.94,.022,.028,'Stahl dunkel')
        for u,w in ((-.13,.23),(.13,.23)):
            tafel(s,u,1.53+.36*i,w,.29,'Fenster hell' if hand.random() < .34 else 'Fenster',-.012) if i < 8 else None
    for i in (2,4,6):                       # small red balconies
        s.block(0.,-.09,1.53+.36*i,.5,.17,.03,'Förderrot')
        s.block(0.,-.17,1.6+.36*i,.5,.012,.12,'Förderrot')
q.block(0.,0.,4.53,1.99,1.99,.17,'Fuge')
for i,m in enumerate(('Turmglas grün','Turmglas magenta','Turmglas blau','Turmglas rot')):
    z = 4.62+.46*i
    q.block(0.,0.,z+.24,1.93,1.93,.4,m)
    q.block(0.,0.,z+.025,2.03,2.03,.06,'Förderrot')
    for s,breit in seiten(q,1.93,1.93):
        for k in range(11):
            s.block((k-5)*.19,-.008,z+.24,.012,.02,.4,'Stahl')
        s.block(0.,-.01,z+.3,1.93,.014,.012,'Stahl')
q.block(0.,0.,6.48,2.03,2.03,.06,'Förderrot')
q.block(0.,0.,6.515,1.9,1.9,.02,'Beton')
for a in range(4):
    s = Plot(q,0.,0.,0.,a*pi/2)
    for k in range(6):
        s.vertical((k-3)*.33,-.99,6.5,6.96,.016,'Stahl',n=4)
    for z in (6.72,6.95):
        s.tube((-1.,-.99,z),(1.,-.99,z),.015,'Stahl',n=4)
for k in range(5):
    q.tube((-1.,(k-2)*.5,6.95),(1.,(k-2)*.5,6.95),.012,'Stahl',n=4)
# The lift stands beside the shaft: a concrete wall on the west, a grating toward the visitor.
q.block(1.34,-1.0,3.45,.6,1.3,6.9,'Beton dunkel')
s = Plot(q,1.34,-1.65)
s.block(0.,-.02,3.455,.62,.05,6.91,'Gitterrost')
for k in range(23):
    s.block(0.,-.05,.3*k+.15,.6,.02,.018,'Beton dunkel')
for u in (-.29,-.1,.1,.29):
    s.block(u,-.05,3.45,.014,.03,6.9,'Beton dunkel')

SCHRIFT = dict(N=('10001','11001','10101','10011','10001'),O=('01110','10001','10001','10001','01110'),R=('11110','10001','11110','10010','10001'),
               D=('11110','10001','10001','10001','11110'),S=('01111','10000','01110','00001','11110'),T=('11111','00100','00100','00100','00100'),
               E=('11111','10000','11110','10000','11111'))
s = Plot(q,-.97,0.,0.,-pi/2)
for k,letter in enumerate('NORDSTERN'):
    for j,row in enumerate(SCHRIFT[letter]):
        for i,bit in enumerate(row):
            if bit == '1':
                s.block(-.82+.186*k+.03*i,-.05,4.3-.036*j,.032,.03,.038,'Gold')


def herkules(p, u, v, z, turn, k=1.):
    """The aluminium Hercules by Markus Lüpertz: one arm, a big head, blue hair and a blue beard. He looks along +u."""
    q = Plot(p,u,v,z,turn,k)

    def leib(rows, m, n=10, o=0.):
        rings(q,[[(x+rx*cos(i*tau/n),y+o+ry*sin(i*tau/n),h) for i in range(n)] for h,x,y,rx,ry in rows],m)

    haut = 'Aluminium hell'
    leib([(0.,.0,-.16,.19,.09),(.07,-.01,-.16,.18,.085),(.14,-.08,-.16,.08,.07),(.34,-.09,-.16,.105,.095),(.48,-.06,-.16,.08,.08),(.7,-.03,-.14,.135,.125),(.9,-.01,-.12,.15,.13)],haut)
    leib([(0.,.36,.16,.19,.09),(.07,.34,.16,.18,.085),(.14,.26,.16,.08,.07),(.34,.24,.16,.105,.095),(.48,.23,.15,.08,.08),(.7,.12,.13,.135,.125),(.9,.02,.11,.15,.13)],haut)
    leib([(.82,.01,0.,.17,.24),(.95,.0,0.,.18,.235),(1.06,-.01,0.,.14,.19),(1.2,.03,0.,.2,.26),(1.33,.05,0.,.22,.31),(1.44,.02,0.,.17,.3),(1.51,.0,0.,.1,.15),(1.56,.0,0.,.09,.1)],haut,12)
    leib([(1.5,.02,0.,.09,.09),(1.58,.05,0.,.15,.14),(1.72,.07,0.,.19,.17),(1.86,.06,0.,.18,.165),(1.94,.03,0.,.1,.1)],haut,12)
    leib([(1.6,-.08,0.,.11,.14),(1.7,-.07,0.,.19,.2),(1.85,-.03,0.,.215,.205),(1.97,.0,0.,.18,.17),(2.05,.01,0.,.07,.07)],'Herkulesblau',12)
    leib([(1.46,.2,0.,.03,.04),(1.53,.2,0.,.09,.1),(1.62,.19,0.,.1,.13),(1.69,.17,0.,.05,.1)],'Herkulesblau',8)
    for punkte,dick in (((( .02,-.3,1.4),(.12,-.4,1.18)),(.1,.075)),(((.12,-.4,1.18),(.42,-.38,1.2)),(.075,.06)),(((.42,-.38,1.2),(.56,-.37,1.25)),(.07,.05)),(((.02,.28,1.4),(.03,.35,1.27)),(.1,.06))):
        q.tube(*punkte,dick[0],haut,dick[1],8)


herkules(b,*q.point(1.,-.62,6.92),.36,.9)
q.block(1.05,-.6,6.9,.9,.7,.05,'Stahl')
b.draw('Nordsternturm',0,0,0)

b = city_parts()
q = Plot(b,ZX,ZD,0.,T)
riegel(q,-2.4,.2,1.8,3.,1.1,3)                          # the wings round the foot of the tower
riegel(q,-.4,3.2,6.,1.6,1.25,3,hell=.45)
riegel(q,5.2,-2.4,6.6,1.6,1.1,3,wand='Klinker dunkel',hell=.45)
riegel(q,-8.6,5.4,8.6,2.2,1.5,2,hell=.3)
for i in range(7):
    q.block(-11.8+1.05*i,5.4,1.62,.5,1.7,.22,'Fenster')
riegel(q,3.6,5.2,5.2,1.8,1.2,3,wand='Putz weiß',hell=.45)
riegel(q,9.4,1.4,1.7,4.6,1.15,3,hell=.45)
b.draw('Zeche Nordstern • Hallen',0,0,0)

# The headframe of shaft 2: an upright guide frame and two raking legs that lean toward the lost winding house.
b = city_parts()
q = Plot(b,*Plot(b,ZX,ZD,0.,T).point(-3.95,1.9)[:2],0.,T)
q.block(0.,0.,.45,1.3,1.4,.9,'Klinker')
q.block(0.,0.,.92,1.36,1.46,.06,'Beton dunkel')
for u in (-.3,.3):
    for v in (-.3,.3):
        q.block(u,v,1.9,.07,.07,2.2,'Förderrot')
for z in (1.3,1.75,2.2,2.65):
    for a in range(4):
        s = Plot(q,0.,0.,0.,a*pi/2)
        s.tube((-.3,-.3,z),(.3,-.3,z),.022,'Förderrot',n=4)
        s.tube((-.3,-.3,z-.42),(.3,-.3,z),.016,'Förderrot',n=4)
for z,w in ((2.42,1.),(2.98,1.05)):
    q.block(0.,-.05,z,w,1.1,.045,'Förderrot')
    for a,c in (((-w/2,-.6),(w/2,-.6)),((-w/2,.5),(w/2,.5)),((-w/2,-.6),(-w/2,.5)),((w/2,-.6),(w/2,.5))):
        q.tube((*a,z+.17),(*c,z+.17),.009,'Förderrot',n=4)
for u in (-.42,.42):                        # the portal over the sheaves
    for v in (-.45,.35):
        q.block(u,v,3.2,.055,.055,.62,'Förderrot')
    q.block(u,-.05,3.5,.07,.95,.07,'Förderrot')
q.block(0.,-.45,3.5,.9,.07,.09,'Förderrot')
q.block(0.,.35,3.5,.9,.07,.09,'Förderrot')
for u,z in ((-.17,2.78),(.17,3.24)):
    ring = [(u,.27*cos(i*tau/18)-.08,z+.27*sin(i*tau/18)) for i in range(19)]
    schlauch(q,ring,.026,'Förderrot',5)
    for i in range(0,18,3):
        q.tube((u,-.08,z),ring[i],.01,'Förderrot',n=3)
for s in (-1,1):
    q.tube((.1+.3*s,-.4,2.95),(.75+.42*s,-1.75,.0),.055,'Förderrot',.075,4)
for t in (.22,.45,.68):
    a, c = ((.1+.3*s+(.65+.12*s)*t,-.4-1.35*t,2.95-2.95*t) for s in (-1,1))
    q.tube(a,c,.03,'Förderrot',n=4)
b.draw('Fördergerüst',0,0,0)


group('13  •  Pyramide und Emscher')
PX, PD, PH, PR = -8.1, 6.1, 1.9, 2.75


def halde(u, v):
    m = (abs(u)**5+abs(v)**5)**.2
    t = max(0.,1-m/PR)
    return PH*min(.93,t*1.08+.03*sin(5*u+v)*t)


H = Plot(None,PX,PD,0.,A)
grid_mesh('Sunlit hillside',36,36,lambda i,j: xyz(*H.point(u:=PR*1.04*(i/18-1),v:=PR*1.04*(j/18-1),halde(u,v)-.02)),'Haldengras')


def auf_halde(x, d):
    u, v = (x-PX)*cos(A)+(d-PD)*sin(A), (d-PD)*cos(A)-(x-PX)*sin(A)
    return halde(u,v)+.012


for punkte in ([(2.7,-2.3),(1.2,-1.75),(-.4,-1.5),(-1.3,-.7),(-.5,-.3),(0.,0.)],[(-2.6,-2.6),(-1.6,-1.6),(-.9,-.6),(-.3,-.1)],[(2.4,2.2),(1.,1.),(.2,.2)]):
    band(kies,Weg([H.point(*p)[:2] for p in punkte]),-.07,.07,auf_halde,'Kies',.14)
kohle = city_parts()
kohle.face([kanal(*p)+(.016,) for p in ((-3.6,11.55),(3.6,11.55),(3.4,13.5),(-3.4,13.6))],'Kohle')
kohle.draw('Coal stockpile',0,0,0)
band(kies,Weg([kanal(X,Y) for X,Y in ((-35.,9.),(-15.,9.05),(-10.,9.25),(-5.,9.2),(2.,9.15),(12.,9.15),(37.,9.15))]),-.2,.2,.014,'Sandweg',.7)
band(kies,Weg([kanal(X,Y) for X,Y in ((-13.1,5.2),(-13.3,6.8),(-11.7,8.4),(-8.9,9.),(-6.2,8.2))]),-.22,.22,.015,'Sandweg',.5)
b = city_parts()
K = Plot(b,BX,BD,0.,A)
for X,w in ((-4.45,.8),(18.,1.9),(-24.,.8)):  # small bridges over the Emscher
    K.block(X,EMSCHER,.07,w,2.5,.09,'Beton hell')
    for u in (.02-w/2,w/2-.02):
        K.tube((X+u,EMSCHER-1.2,.32),(X+u,EMSCHER+1.2,.32),.012,'Stahl dunkel',n=4)
        for i in range(7):
            K.vertical(X+u,EMSCHER-1.2+.4*i,.1,.32,.008,'Stahl dunkel',n=4)
for Y in (12.1,13.05):                      # steel trestles of the old coal conveyors
    for i in range(7):
        for v in (-.17,.17):
            K.vertical(-3.1+i,Y+v,0.,.98,.02,'Rost',n=4)
        K.tube((-3.1+i,Y-.17,.1),(-3.1+i,Y+.17,.9),.012,'Rost',n=3)
    K.block(-.1,Y,1.,6.3,.42,.05,'Rost')
    for v in (-.2,.2):
        K.tube((-3.2,Y+v,1.2),(3.,Y+v,1.2),.01,'Rost',n=4)
        for i in range(13):
            K.vertical(-3.2+.52*i,Y+v,1.02,1.2,.007,'Rost',n=3)
b.draw('Kohlenband',0,0,0)
b = city_parts()
q = Plot(b,PX,PD,PH*.93,A)
for i in range(16):
    a, c = tau*i/16, tau*(i+1)/16
    q.vertical(.34*cos(a),.34*sin(a),-.02,.13,.007,'Stahl dunkel',n=3)
    q.tube((.34*cos(a),.34*sin(a),.13),(.34*cos(c),.34*sin(c),.13),.007,'Stahl dunkel',n=3)

# The coal bunker on the canal, its conveyor over the Emscher and the mixing plant.
q = Plot(b,*kanal(-20.2,7.3),0.,A)
for u in (-.7,.7):
    for v in (-1.1,0.,1.1):
        q.block(u,v,.45,.24,.24,.9,'Beton')
q.block(0.,0.,2.05,1.8,2.9,2.5,'Beton hell')
for s,breit in seiten(q,1.8,2.9):
    for k in range(-2,3):
        s.block(k*breit/5,-.02,2.05,.07,.05,2.5,'Beton')
    for z in (1.1,2.1,3.1):
        s.block(0.,-.02,z,breit,.045,.05,'Beton')
q.block(0.,0.,3.75,1.9,3.,.9,'Klinker')
for s,breit in seiten(q,1.9,3.):
    s.block(0.,-.012,3.8,breit-.3,.02,.24,'Stahl weiß')
    for k in range(6):
        tafel(s,(k-2.5)*(breit-.36)/6,3.7,(breit-.36)/6-.03,.2,'Fenster hell' if k in (1,4) else 'Fenster',-.026)
q.block(0.,0.,4.23,2.,3.1,.07,'Kiesdach')
ziel = Plot(b,*kanal(-13.4,14.8),0.,A)
ziel.block(0.,0.,1.1,2.1,1.7,2.2,'Klinker')
ziel.block(0.,0.,2.23,2.2,1.8,.07,'Kiesdach')
for k in range(5):
    tafel(ziel,-.8+.4*k,1.35,.24,.5,'Fenster hell' if k%2 else 'Fenster',-.862)
(x0,d0,_),(x1,d1,_) = q.point(.5,1.5), ziel.point(-.4,-.8)
lauf = Plot(b,x0,d0,0.,atan2(d1-d0,x1-x0))
l = hypot(x1-x0,d1-d0)
for v in (-.22,.22):
    for z in (0.,.42):
        lauf.tube((0.,v,3.5+z),(l,v,1.6+z),.024,'Rost',n=4)
    for i in range(13):
        a, c = (3.5-1.9*(i+k)/13 for k in (0,1))
        lauf.tube((l*i/13,v,a),(l*(i+1)/13,v,c+.42),.014,'Rost',n=3)
        lauf.tube((l*i/13,v,a),(l*i/13,v,a+.42),.014,'Rost',n=3)
lauf.add([(0.,-.2,3.52),(l,-.2,1.62),(l,.2,1.62),(0.,.2,3.52),(0.,-.2,3.8),(l,-.2,1.9),(l,.2,1.9),(0.,.2,3.8)],
         [(0,1,5,4),(4,5,6,7),(2,3,7,6)],'Beton dunkel')
for t in (.36,.7):
    for v in (-.24,.24):
        lauf.tube((l*t,v*1.6,0.),(l*t,v,3.5-1.9*t),.03,'Rost',n=4)
b.draw('Kohlenbunker',0,0,0)


group('14  •  Schiffe')


def rumpf(q, halt, m, unten='Unterwasser', oberseite=None):
    """A hull from (u, half width, keel, waterline, deck) sections."""
    rows = [[(u,-w,hi),(u,-w,mid),(u,-.8*w,lo),(u,.8*w,lo),(u,w,mid),(u,w,hi)] for u,w,lo,mid,hi in halt]
    for p,r in zip(rows,rows[1:]):
        for k in range(5):
            q.face([p[k],p[k+1],r[k+1],r[k]],m if k in (0,4) else unten)
        q.face([p[0],r[0],r[5],p[5]],oberseite or m)
    q.face(rows[0],m)
    q.face(rows[-1][::-1],m)


def frachter(b, X, Y, lang, turn=0., deckel=('Stahl weiß','Stahl')):
    """A motor barge with a long hold. The bow points along -u, the wheelhouse stands at the stern."""
    q = Plot(b,*kanal(X,Y),WASSER,A+turn)
    h = lang/2
    rumpf(q,[(-h,.1,-.05,.12,.52),(-h+.35,.38,-.1,.08,.48),(-h+1.,.6,-.1,.05,.42),(-h+1.8,.62,-.1,.05,.38),(h-1.4,.62,-.1,.05,.38),(h-.5,.58,-.1,.05,.42),(h,.42,-.05,.08,.46)],
          'Rumpf schwarz','Unterwasser','Stahl dunkel')
    q.block(.1*h-.55,0.,.43,1.52*h,1.02,.18,'Rost')
    for i in range(9):                      # curved hatch covers
        o = Plot(q,-.68*h+.171*h*i,0.,0.,pi/2)
        polygon(o,[(-.5,.52),(.5,.52),(.38,.6),(0.,.64),(-.38,.6)],-.08*h,.155*h,deckel[i%2])
    q.block(h-1.05,0.,.5,1.25,.96,.22,'Schiffsweiß')
    q.block(h-1.05,0.,.62,1.35,1.04,.03,'Schiffsblau')
    q.block(h-.95,0.,.76,.66,.72,.26,'Schiffsweiß')
    for s,breit in seiten(Plot(q,h-.95,0.),.66,.72):
        for k in (-.5,.5):
            tafel(s,k*.48*breit,.73,.38*breit,.12,'Fenster hell',-.008)
    q.block(h-.95,0.,.905,.8,.84,.035,'Schiffsblau')
    q.vertical(h-.75,0.,.9,1.3,.012,'Stahl weiß',n=4)
    q.vertical(-h+.7,0.,.44,1.05,.014,'Stahl weiß',n=4)
    q.block(-h+.7,0.,1.06,.05,.05,.05,'Lampenkopf')
    q.block(-h+.42,0.,.53,.16,.3,.08,'Brückenrot')
    for u in (h-.2,h-1.5):
        q.block(u,.36,.56,.2,.12,.08,'Brückenrot')
    q.block(h-.18,.0,.74,.02,.012,.36,'Stahl weiß')
    for i,m in enumerate(('Gold','Brückenrot','Rumpf schwarz')):
        q.block(h-.05,.0,.789+.05*i,.26,.01,.049,m)
    # Navigation lights, raised gunwales, access ladders and rubbing strips.
    for side in (-1,1):
        m = 'Backbord' if side<0 else 'Steuerbord'
        q.block(h-1.27,side*.42,.922,.114,.052,.077,m)
        q.block(.135,side*.616,.341,2*h-3.23,.046,.061,'Schiffsblau')
        q.block(.135,side*.623,.393,2*h-3.23,.034,.027,'Schiffsweiß')
        for i in range(7):
            u = (i/6-.5)*(2*h-3.89)
            q.block(u,side*.629,.226,.077,.033,.303,'Stahl dunkel')
            q.block(u,side*.615,.449,.057,.023,.091,'Gold')
        for u in (-h+1.46,h-1.23):
            q.block(u,side*.623,.32,.395,.036,.056,'Stahl weiß')
            for j in range(6):
                q.block(u-.169+.063*j,side*.645,.32,.017,.01,.043,'Rumpf schwarz')
    q.vertical(h-.97,0,.917,1.167,.021,'Stahl dunkel',n=6)
    q.block(h-.97,0,1.182,.086,.44,.058,'Stahl weiß')
    for k in range(9):
        u = (-.68+.171*k)*h
        q.block(u,.0,.65,.106*h,.071,.019,'Aluminium hell')
        for s in (-1,1):
            q.tube((u-.066*h,0,.649),(u-.066*h,s*.461,.593),.016,'Stahl dunkel',n=4)

    # Low broken wash on either side of the prow and in the propeller stream.
    foam = Random(1852)
    for side in (-1,1):
        for k in range(102):
            u = foam.uniform(-h+.25,h+3.51)
            v = .21+.512*min(1,(u+h)/.79)+.046*(u+h)+foam.gauss(0,.096)
            if u>h and foam.random()<.5:
                v *= foam.random()
            if abs(v)<.643 and u<h:
                continue
            r = foam.uniform(.057,.271)
            q.face([(u-r,side*v,.026),(u,side*(v-.029),.029),
                    (u+r,side*(v+.044),.024),(u,side*(v+.056),.031)],
                   foam.choice(('9cbcb3','78a7a5','c1d4c7')))


def fahrgastschiff(b, X, Y):
    """The white excursion boat at its landing beside the theatre."""
    q = Plot(b,*kanal(X,Y),WASSER,A)
    rumpf(q,[(-2.9,.16,0.,.14,.5),(-2.5,.42,-.05,.1,.44),(-1.9,.55,-.05,.08,.42),(2.3,.55,-.05,.08,.4),(2.8,.42,-.05,.1,.42)],'Schiffsweiß','Schiffsblau','Stahl weiß')
    q.block(.15,0.,.55,4.,.86,.3,'Schiffsweiß')
    for s,breit in seiten(Plot(q,.15,0.),4.,.86):
        m = round(breit/.28)
        for k in range(m):
            tafel(s,(k+.5-m/2)*breit/m,.47,.21,.17,'Fenster hell' if hand.random() < .6 else 'Fenster',-.008)
    q.block(.15,0.,.72,4.3,.98,.035,'Schiffsweiß')
    q.block(-1.3,0.,.85,.62,.6,.24,'Schiffsweiß')
    tafel(Plot(q,-1.62,0.,0.,-pi/2),0.,.82,.5,.12,'Fenster',-.008)
    q.block(.75,0.,1.13,2.4,.84,.03,'Schiffsblau')
    for u in (-.35,.75,1.85):
        for v in (-.38,.38):
            q.vertical(u,v,.73,1.12,.012,'Stahl weiß',n=4)
    for v in (-.47,.47):
        q.tube((-1.,v,.92),(2.2,v,.92),.008,'Stahl weiß',n=4)


b = city_parts()
frachter(b,-2.1,1.55,11.4)
frachter(b,20.,-1.7,11.,pi,('Pappe grün','Stahl'))
fahrgastschiff(b,-17.2,3.2)
q = Plot(b,*kanal(8.6,-1.9),WASSER,A+pi)
rumpf(q,[(-1.,.05,0.,.08,.24),(-.6,.2,-.03,.05,.2),(.5,.24,-.03,.05,.18),(.85,.2,-.02,.06,.18)],'Schiffsweiß','Schiffsblau','Holz')
q.block(.1,0.,.25,.7,.34,.14,'Schiffsweiß')
b.draw('Schiffe',0,0,0)
b = city_parts()
spundwand(Plot(b,BX,BD,0.,A),(-20.8,4.),(-13.6,4.),-1.1,.06)
Plot(b,BX,BD,0.,A).block(-17.2,4.5,-.05,7.2,.9,.2,'Pflaster')
b.draw('Schiffsanleger',0,0,0)


group('15  •  Gartenschau')
TG, OX, OD, ENDE = .12, -2.6, -15., 64.
QUER = (8.6,20.4,32.8,46.)                  # cross paths


def garten(p, q):
    """Garden axes: p to the right of the long path, q toward the viewer from the canal."""
    return OX+p*cos(TG)+q*sin(TG), OD+p*sin(TG)-q*cos(TG)


def im_garten(x, d):
    return (x-OX)*cos(TG)+(d-OD)*sin(TG), (x-OX)*sin(TG)-(d-OD)*cos(TG)


def rand(p):
    """Where the garden begins behind the towpath."""
    return ((OD-BD)*cos(A)-(OX-BX)*sin(A)+p*sin(TG-A)+5.7)/cos(TG-A)


def offen(q, lang=0., luft=.25):
    """Whether a piece of a strip stays clear of the cross paths."""
    return not any(q < c+.75+luft and q+lang > c-luft for c in QUER)


def streif(b, p0, p1, q0, q1, z, m, step=2.5):
    q0 = max(q0,rand(p0),rand(p1))
    for a,c in zip(schritte(q0,q1,step),schritte(q0,q1,step)[1:]):
        b.face([(*garten(p0,c),z),(*garten(p1,c),z),(*garten(p1,a),z),(*garten(p0,a),z)],m)


streif(kies,-.85,.85,-5.,ENDE,.02,'Kies')
for p,w in ((3.45,.13),(7.1,.11),(-3.45,.13),(-7.1,.11)):
    streif(kies,p-w,p+w,-9.,ENDE,.018,'Kies')
for i,q0 in enumerate(QUER):
    streif(kies,-10.4,10.4,q0,q0+.75,.026,'Pflaster' if i%2 else 'Kies',.8)
q = 1.
while q < ENDE-2.:                          # dark bars cross the path like a bar code
    for breit in garten_hand.choice(((.1,),(.32,),(.1,.1,.24),(.24,.1),(.1,.1,.1))):
        if offen(q,breit,.05):
            streif(kies,-.83,.83,q,q+breit,.024,'Basalt grau',5.)
        q += breit+.12
    q += garten_hand.uniform(.5,2.1)
BAHN, CAFE = (-2.65,26.3,32.3), (2.62,26.4,32.3)     # p and the reach in q of the mine train and of the café
streif(kies,BAHN[0]-.34,BAHN[0]+.34,*BAHN[1:],.018,'Pflaster')
streif(kies,CAFE[0]-.68,CAFE[0]+.68,*CAFE[1:],.018,'Pflaster')
KX, KD = 14.2, -31.                         # the children's park
SAND = ((KX,KD,2.6),(KX+3.2,KD+4.6,1.7),(KX-1.6,KD-6.,1.9))
WEGE = [Weg(p) for p in ([garten(10.3,8.98),(10.6,-23.1),(11.8,-26.6),(KX-1.8,KD+1.4)],[garten(10.3,20.78),(11.7,-34.2),(KX-.9,KD-2.2)],[(KX+2.3,KD+.6),(19.5,-29.4),(25.,-32.)],
                         [garten(-10.3,8.98),(-14.6,-25.2),(-18.2,-26.8),(-19.6,-30.),(-24.5,-32.)],[garten(-10.3,20.78),(-13.2,-35.4),(-17.2,-33.8),(-19.6,-30.2)])]
for weg in WEGE:
    band(kies,weg,-.26,.26,.017,'Sandweg',.5)
kies.draw('Gravel',0,0,0)

BLUETEN = ('e0302b','f6c52d','fbf3e4','d4498f','7f58b8','f1812e','f5a9b8','5c4bb0','4f7a36','6f9a42','3f6a2e')
blueten = Batch([foliage('Blüte '+t,t) for t in BLUETEN])


def bluete(x, d, z, r, ton):
    t = garten_hand.uniform(0,tau)
    c, s, k = r*cos(t), r*sin(t), garten_hand.uniform(-.5,.5)*r
    blueten.face([xyz(x-c,d-s,z-k),xyz(x+.7*s,d-.7*c,z),xyz(x+c,d+s,z+k),xyz(x-.7*s,d+.7*c,z)],ton)


def beet(p0, p1, q0, q1, tones, per=110, h=.12):
    """A bed of small tilted petals over green, taller in the middle."""
    for _ in range(round(per*(p1-p0)*(q1-q0))):
        p, q = garten_hand.uniform(p0,p1), garten_hand.uniform(q0,q1)
        gruen = garten_hand.random() < .3
        hoch = h*(.7+.5*sin(pi*(p-p0)/(p1-p0)))
        x, d = garten(p,q)
        bluete(x,d,hoch*(garten_hand.uniform(.35,.65) if gruen else garten_hand.uniform(.75,1.1)),garten_hand.uniform(.042,.069),
               garten_hand.choice((8,9,10)) if gruen else garten_hand.choice(tones))


FARBEN = ((0,0,5),(1,1,2),(3,6,3),(4,7,4),(5,1,5),(2,2,6),(0,3,0),(4,3,6),(1,5,1),(7,2,4))
erde, hecken = city_parts(), city_parts()
for reihe,(p0,p1,dicht) in enumerate(((1.,1.85,260),(-1.85,-1.,260),(5.75,6.75,170),(-6.75,-5.75,170))):
    q, i = max(rand(p0),rand(p1))+.35, reihe*3
    while q < 60.:
        ende = min([c-.3 for c in QUER if c > q]+[60.])
        lang = min(garten_hand.uniform(2.2,5.),ende-q)
        if ende-q-lang < 1.4:
            lang = ende-q
        erde.face([(*garten(p,r),.014) for p,r in ((p0,q+lang),(p1,q+lang),(p1,q),(p0,q))],'Beet')
        beet(p0+.03,p1-.03,q+.03,q+lang-.03,FARBEN[i%10],dicht if q < 40 else .55*dicht)
        q += lang+.12
        i += garten_hand.choice((1,3))
        if q > ende-.5:
            q = ende+1.4
erde.draw('Worked earth',0,0,0)
for p0,w in ((3.95,.26),(-3.95,.26),(4.6,.16),(-4.6,.16)):
    q = rand(p0)+.9
    while q < 60.:
        lang = garten_hand.choice((1.4,2.2,2.2,3.)) if w > .2 else .9
        if offen(q,lang):
            Plot(hecken,*garten(p0,q+lang/2),0.,TG).block(0.,0.,.15,w,lang,.32 if w > .2 else .22,'Hecke')
            for _ in range(round(110*w*lang+60*lang)):   # leaves break the straight edges
                p, r = p0+garten_hand.uniform(-.55,.55)*w, q+garten_hand.uniform(0.,1.)*lang
                x, d = garten(p,r)
                bluete(x,d,(.31 if w > .2 else .26)*garten_hand.uniform(.35 if abs(p-p0) > .42*w else .95,1.06),garten_hand.uniform(.035,.055),garten_hand.choice((8,10,10,9)))
        q += lang+garten_hand.choice((.6,.6,1.5))
hecken.draw('Clipped hedges • Kern',0,0,0)
blueten.flush('Clipped hedges • Blumenbänder')
for _ in range(42000):                      # poppies, daisies and tall grass in the meadows on both sides
    p, q = garten_hand.choice((-1,1))*garten_hand.uniform(7.5,21.), garten_hand.uniform(-6.,56.)
    if q > rand(p)+.4 and offen(q,0.,.1) and sin(.8*p+.5*q)+sin(.33*q-1.1*p) > .8:
        x, d = garten(p,q)
        if hypot((x-TEICH[0])/TEICH[2],(d-TEICH[1])/TEICH[3]) > 1.25 and all(hypot(x-u,d-v) > r+.35 for u,v,r in SAND) and all(w.near(x,d) > .4 for w in WEGE):
            bluete(x,d,.05,garten_hand.uniform(.035,.065),garten_hand.choice((0,0,2,1,4,9,9,8)))
blueten.flush('Ground cover • Blumenwiese')

b = city_parts()
for p in (-1.25,1.25):                      # climbing roses on steel posts
    for q in schritte(rand(p)+.5,7.4,.98):
        x, d = garten(p,q)
        b.vertical(x,d,0.,1.04,.016,'Stahl',n=5)
        b.tube((*garten(p-.22,q),1.),(*garten(p+.22,q),1.),.012,'Stahl',n=4)
        for i in range(34):
            z = garten_hand.random()
            a, r = garten_hand.uniform(0,tau), .05+.16*z*z
            bluete(x+r*cos(a),d+r*sin(a),.12+.95*z,garten_hand.uniform(.035,.055),garten_hand.choice((0,0,3,8,10)))
for i,q in enumerate(schritte(2.6,57.,2.72)):  # benches face the path
    if offen(q,.5):
        s = (-1,1)[i%2]
        o = Plot(b,*garten(.98*s,q),0.,TG+s*pi/2)
        o.block(0.,0.,.11,.5,.13,.02,'Holz')
        o.block(0.,.07,.2,.5,.015,.09,'Holz')
        for u in (-.2,.2):
            o.block(u,.02,.055,.02,.14,.11,'Stahl dunkel')
for i in range(6):                          # banners of the garden show
    x, d = garten(-9.4+.8*i,rand(-9.4+.8*i)+.35)
    b.vertical(x,d,0.,1.5,.013,'Stahl weiß',n=5)
    b.block(x+.1,d,1.12,.17,.01,.68,('Schiffsblau','Gold','Pappe grün','Brückenrot')[i%4])
# An old mine train stands beside the path, its tubs planted with flowers.
o = Plot(b,*garten(BAHN[0],BAHN[1]),.02,TG-pi/2)
lang = BAHN[2]-BAHN[1]
for v in (-.1,.1):
    o.block(lang/2,v,.05,lang-.2,.022,.03,'Rost')
for u in schritte(.2,lang-.2,.27):
    o.block(u,0.,.02,.09,.36,.03,'Holz')
for i in range(5):
    w = Plot(o,1.55+.88*i,0.)
    frieze(w,0.,0.,[(.13,.44,.2),(.2,.62,.34),(.4,.68,.36)],'Rost')
    w.block(0.,0.,.41,.72,.4,.03,'Rost')
    for u in (-.17,.17):
        for v in (-.115,.115):
            w.tube((u,v-.012,.1),(u,v+.012,.1),.058,'Stahl dunkel',n=10)
    w.block(.4,0.,.16,.2,.04,.03,'Stahl dunkel')
    for _ in range(90):
        x, d, z = w.point(garten_hand.uniform(-.32,.32),garten_hand.uniform(-.17,.17),garten_hand.uniform(.43,.54))
        bluete(x,d,z,garten_hand.uniform(.03,.05),garten_hand.choice(((0,5,8),(1,2,8),(3,6,8),(4,7,9),(0,1,8))[i]))
w = Plot(o,.55,0.)
w.block(0.,0.,.22,.92,.32,.2,'Gold')
w.block(.18,0.,.42,.42,.3,.24,'Gold')
w.block(.18,0.,.56,.5,.36,.03,'Förderrot')
w.block(-.26,0.,.36,.34,.24,.1,'Förderrot')
for u in (-.46,.46):
    w.block(u,0.,.2,.04,.36,.1,'Brückenrot')
for u in (-.26,.26):
    for v in (-.115,.115):
        w.tube((u,v-.012,.11),(u,v+.012,.11),.068,'Stahl dunkel',n=10)
for side,breit in seiten(Plot(w,.18,0.),.42,.3):
    tafel(side,0.,.41,.62*breit,.12,'Fenster hell',-.006)
w.block(-.48,0.,.36,.05,.07,.07,'Lampenkopf')
# Tables under parasols and a small kiosk on the other side.
o = Plot(b,*garten(CAFE[0],CAFE[1]),.02,TG-pi/2)
o.block(.5,0.,.3,.62,1.,.6,'Holz')
o.block(.5,0.,.63,.86,1.24,.05,'Schiffsblau')
for side,breit in seiten(Plot(o,.5,0.),.62,1.):
    tafel(side,0.,.28,.72*breit,.22,'Fenster hell',-.008)
for i in range(8):
    u, v = 1.55+.62*i, (-.3,.3)[i%2]
    m = ('Schiffsweiß','Gold','Schiffsweiß','Brückenrot')[i%4]
    lathe(o,u,v,[(.56,.36),(.585,.36),(.71,.03),(.76,.012)],m,8)
    o.vertical(u,v,0.,.6,.012,'Stahl weiß',n=5)
    lathe(o,u,v,[(.18,.13),(.2,.13)],'Holz',8)
    for k in range(3):
        a = 2.1*k+i
        o.block(u+.24*cos(a),v+.24*sin(a),.07,.09,.09,.14,'Stahl weiß')
blueten.flush('Clipped hedges • Kletterrosen')
b.draw('Garten • Möbel',0,0,0)

# Steps lead down to the water opposite the stage.
b = city_parts()
K = Plot(b,BX,BD,0.,A)
for i in range(5):
    K.block(TX+.6,-5.2+.27*i+.6,-.07-.14*i,6.4,.3,.16,'Beton hell')
K.block(TX+.6,-5.05,-.02,6.6,.5,.09,'Pflaster')
for X in (TX-2.7,TX+3.9):
    K.block(X,-4.5,-.3,.14,1.4,.72,'Beton')
b.draw('Kanalterrasse',0,0,0)

# The children's park with its red roof, sand, slides and planted cones.
b = city_parts()
sand = city_parts()
for x,d,r in SAND:
    sand.face([(x+r*(1+.12*sin(3*a+x))*cos(a),d+r*(1+.1*cos(2*a))*sin(a),.02) for a in (tau*i/28 for i in range(28))],'Sand')
sand.draw('Compacted gravel',0,0,0)
q = Plot(b,KX+.4,KD+.3)
lathe(q,0.,0.,[(1.,1.42),(1.05,1.46),(1.7,.24),(1.95,.05)],'Pappe rot',16)
lathe(q,0.,0.,[(0.,.5),(.95,.5)],'Putz creme',12)
for i in range(8):
    a = tau*i/8
    q.vertical(1.25*cos(a),1.25*sin(a),0.,1.05,.035,'Holz',n=6)
    tafel(Plot(q,.5*sin(a),-.5*cos(a),0.,a),0.,.2,.26,.55,'Fenster hell' if i%2 else 'Fenster',-.02)
for x,d,h,m in ((KX+3.,KD+4.4,.9,'Pappe blau'),(KX+3.9,KD+5.,.7,'Gold'),(KX-1.9,KD-6.2,.8,'Pappe grün'),(KX-.7,KD-5.6,.6,'Gold')):
    lathe(b,x,d,[(0.,.62*h),(h,.03)],'Haldengras',14)
    b.vertical(x,d,h-.05,h+.5,.018,'Stahl weiß',n=5)
    lathe(b,x,d,[(h+.5,.02),(h+.55,.09),(h+.62,.09),(h+.68,.02)],m,8)
for x,d,t in ((KX-1.5,KD-1.3,.5),(KX+2.2,KD-1.6,-.9)):   # climbing frames with slides
    q = Plot(b,x,d,0.,t)
    for u in (-.28,.28):
        for v in (-.28,.28):
            q.vertical(u,v,0.,1.,.02,'Holz',n=5)
    q.block(0.,0.,.55,.62,.62,.03,'Holz')
    frieze(q,0.,0.,[(1.,.74,.74),(1.26,.05,.05)],'Schiffsblau')
    q.add([(.3,-.13,.56),(.3,.13,.56),(1.25,.13,.05),(1.25,-.13,.05)],[(0,3,2,1)],'Gold')
b.draw('Kinderland',0,0,0)
b = city_parts()                            # a deck over the pond
q = Plot(b,TEICH[0]+2.5,TEICH[1]+2.1,0.,-.85)
for i in range(12):
    q.block(0.,-.62+.115*i,.045,1.7,.1,.035,'Holz')
for u in (-.75,.75):
    for v in (-.6,.55):
        q.vertical(u,v,-.4,.05,.03,'Holz',n=6)
q.block(-.2,.4,.17,.7,.2,.03,'Holz')
for u in (-.45,.05):
    q.block(u,.4,.11,.03,.18,.12,'Stahl dunkel')
b.draw('Teichsteg',0,0,0)


group('16  •  Kleingärten')
b, beete = city_parts(), city_parts()
K, G = Plot(b,BX,BD,0.,A), Plot(beete,BX,BD,0.,A)
obst = []


def satteldach(p, w, l, z, h, m, wand, o=.05):
    """A gabled roof with its ridge along u over a house w across and l deep."""
    a, c, t = w/2+o, l/2+o, z-2*h*o/l
    p.face([(-a,-c,t),(a,-c,t),(a,0.,z+h),(-a,0.,z+h)],m)
    p.face([(a,c,t),(-a,c,t),(-a,0.,z+h),(a,0.,z+h)],m)
    p.face([(-w/2,l/2,z),(-w/2,-l/2,z),(-w/2,0.,z+h)],wand)
    p.face([(w/2,-l/2,z),(w/2,l/2,z),(w/2,0.,z+h)],wand)


band(beete,Weg([kanal(-3.6,7.35),kanal(30.,7.35)],2),-.13,.13,.013,'Sandweg',2.)
for X in schritte(-2.7,29.,1.62):
    for Y,s in ((6.5,1),(8.2,-1)):
        if min(hypot(X-u,Y-v) for u,v in ((1.6,5.76),(-3.03,5.76))) < 1.25:
            continue
        G.face([(X-.74,Y-.66,.012),(X+.74,Y-.66,.012),(X+.74,Y+.66,.012),(X-.74,Y+.66,.012)],'Rasen')
        for k in range(hand.choice((2,3))):
            u = X-.5+.3*k
            G.face([(u,Y-.5,.017),(u+.2,Y-.5,.017),(u+.2,Y+.1,.017),(u,Y+.1,.017)],'Gartenerde')
            for v in (-.4,-.2,0.):
                K.block(u+.1,Y+v,.045,.14,.09,.07,hand.choice(('Hecke','Pappe grün','Gold','Brückenrot','Hecke')))
        wand, dach = hand.choice(('Putz weiß','Holz','Putz creme','Pappe grün','Putz ocker')), hand.choice(('Pappe rot','Ziegel','Pappe blau','Ziegel dunkel','Pappe rot'))
        q = Plot(K,X+hand.uniform(.12,.4),Y+hand.uniform(.15,.4),0.,hand.choice((0.,pi/2)))
        q.block(0.,0.,.14,.52,.42,.28,wand)
        satteldach(q,.52,.42,.28,.17,dach,wand)
        for side,breit in seiten(q,.52,.42)[:2]:
            tafel(side,-.1,.09,.12,.12,'Fenster hell' if hand.random() < .5 else 'Fenster',-.006)
            tafel(side,.1,.01,.1,.21,'Holz',-.006)
        for u,v,w,l in ((0.,-.68,1.52,.07),(-.77,0.,.06,1.4)):
            K.block(X+u,Y+v,.07,w,l,.15,'Hecke')
        if hand.random() < .7:
            obst.append((*kanal(X-.4,Y+.35),hand.uniform(.55,.85)))
        if hand.random() < .3:
            K.vertical(X+.62,Y-.5,0.,.95,.01,'Stahl weiß',n=4)
            K.block(X+.73,Y-.5,.87,.22,.008,.12,hand.choice(('Schiffsblau','Brückenrot','Gold')))
b.draw('Kleingärten',0,0,0)

# A football pitch between the Emscher and the first houses, blue against white.
b = city_parts()
SPIEL = (8.9,13.9)
G, q = Plot(beete,*SPIEL,.012,A), Plot(b,*SPIEL,.02,A)
for i in range(10):
    G.face([(-2.6+.52*i,-1.6,0.),(-2.08+.52*i,-1.6,0.),(-2.08+.52*i,1.6,0.),(-2.6+.52*i,1.6,0.)],('Rasen','Spielfeld')[i%2])
for u,v,w,l in ((0.,-1.5,5.,.03),(0.,1.5,5.,.03),(-2.5,0.,.03,3.),(2.5,0.,.03,3.),(0.,0.,.03,3.),(-1.75,0.,.03,1.7),(1.75,0.,.03,1.7),
                (-2.12,-.85,.76,.03),(-2.12,.85,.76,.03),(2.12,-.85,.76,.03),(2.12,.85,.76,.03)):
    G.face([(u-w/2,v-l/2,.006),(u+w/2,v-l/2,.006),(u+w/2,v+l/2,.006),(u-w/2,v+l/2,.006)],'Schiffsweiß')
for i in range(24):
    (c,e),(g,h) = ((cos(a),sin(a)) for a in (tau*i/24,tau*(i+1)/24))
    G.face([(.42*c,.42*e,.006),(.45*c,.45*e,.006),(.45*g,.45*h,.006),(.42*g,.42*h,.006)],'Schiffsweiß')
for s in (-1,1):
    for v in (-.3,.3):
        q.vertical(s*2.52,v,0.,.24,.014,'Schiffsweiß',n=4)
    q.tube((s*2.52,-.3,.24),(s*2.52,.3,.24),.014,'Schiffsweiß',n=4)
for i in range(18):
    u, v, m = hand.uniform(-2.2,2.2), hand.uniform(-1.3,1.3), ('Schiffsblau','Schiffsweiß')[i%2]
    q.vertical(u,v,0.,.1,.03,'293445',.03,5)
    q.vertical(u,v,.1,.2,.04,m,.03,5)
    q.vertical(u,v,.2,.25,.022,'c1845a',.016,5)
for u in (-2.6,2.6):
    for v in (-1.95,1.95):
        q.vertical(u,v,0.,1.5,.02,'Stahl',.012,5)
        q.block(u,v,1.5,.2,.05,.1,'Lampenkopf')
b.draw('Fußballplatz',0,0,0)
beete.draw('Farm parcels',0,0,0)


group('17  •  Horst, Buer und Scholven')


def oval(w, l, z, k=1., n=44, e=.6):
    """A rounded rectangle as a ring of points."""
    return [(k*w/2*(abs(cos(t))**e)*(1 if cos(t) > 0 else -1),k*l/2*(abs(sin(t))**e)*(1 if sin(t) > 0 else -1),z) for t in (tau*i/n for i in range(n))]


def arena(w):
    """The Veltins-Arena: a glazed bowl under a white membrane, with a lid over the pitch."""
    b, l, h = city_parts(), .82*w, .27*w
    rings(b,[oval(w,l,z*h,k) for z,k in ((0.,.92),(.16,.95),(.18,.95))],'Beton',False)
    rings(b,[oval(w,l,z*h,k) for z,k in ((.18,.96),(.44,.99))],'Arenaglas',False)
    rings(b,[oval(w,l,z*h,k) for z,k in ((.44,1.03),(.56,1.04))],'Stahl weiß',False)
    rings(b,[oval(w,l,z*h,k) for z,k in ((.56,1.04),(.76,.95),(.9,.8),(.98,.58))],'Arenadach')
    b.block(0.,0.,1.*h,.44*w,.36*l,.07*h,'Stahl')
    b.block(0.,0.,1.04*h,.4*w,.32*l,.03*h,'Arenadach')
    dach = [oval(w,l,z*h+.012*w,k) for z,k in ((.56,1.045),(.76,.955),(.9,.805),(.98,.585))]
    for i in range(0,44,4):
        for a,c in zip(dach,dach[1:]):
            b.tube(a[i],c[i],.006*w,'Stahl',n=4)
    return b


def rungenberg(a, h):
    """The heap of Rungenberg, a pyramid split by a valley. A rusty light tube leans on each summit."""
    b, n, m = city_parts(), 44, 26

    def hoch(u, v):
        p = 1-(abs(u)**5+abs(v)**5)**.2
        return h*max(0.,min(p,.32+1.3*abs(u+.3*v)))+.012*h*sin(9*u+4*v)*(p > .1)

    punkte = [[(a*(2*i/n-1),.8*a*(2*j/m-1),hoch(2*i/n-1,2*j/m-1)) for j in range(m+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(m):
            ecken = punkte[i][j],punkte[i+1][j],punkte[i+1][j+1],punkte[i][j+1]
            z = sum(p[2] for p in ecken)/(4*h)
            b.face(ecken,'Kanalstein' if z > .5 and abs(ecken[0][0]) < .3*a else 'Haldengras')
    for p,w in ((.17,.022),(.36,.02),(.52,.016)):      # paths on the terraces
        ring = [[((1-q)*cos(t)/k,(1-q)*sin(t)/k) for q in (p-w,p+w)] for t,k in ((t,(abs(cos(t))**5+abs(sin(t))**5)**.2) for t in (tau*i/90 for i in range(91)))]
        for (c,e),(g,o) in zip(ring,ring[1:]):
            b.face([(a*u,.8*a*v,hoch(u,v)+.03) for u,v in (c,g,o,e)],'Sandweg')
    for s in (-1,1):
        b.tube((s*.36*a,0.,.63*h),(s*.2*a,0.,.63*h+.2*h),.028*a,'Rost',.028*a,10)
        b.vertical(s*.31*a,0.,.6*h,.72*h,.02*a,'Stahl dunkel',n=6)
    return b


def hoheward(a, h):
    """The table mountain of Hoheward with the two arches of its horizon observatory and the obelisk."""
    b, n, m = city_parts(), 40, 24

    def hoch(u, v):
        p = 1-(abs(u)**3+abs(v)**3)**(1/3)
        return h*max(0.,min(.72+.04*sin(4*u),1.5*p))+.014*h*sin(8*u+5*v)*(p > .08)

    punkte = [[(a*(2*i/n-1),.7*a*(2*j/m-1),hoch(2*i/n-1,2*j/m-1)) for j in range(m+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(m):
            b.face((punkte[i][j],punkte[i+1][j],punkte[i+1][j+1],punkte[i][j+1]),'Haldengras')
    for p,w in ((.15,.018),(.3,.016)):
        ring = [[((1-q)*cos(t)/k,(1-q)*sin(t)/k) for q in (p-w,p+w)] for t,k in ((t,(abs(cos(t))**3+abs(sin(t))**3)**(1/3)) for t in (tau*i/90 for i in range(91)))]
        for (c,e),(g,o) in zip(ring,ring[1:]):
            b.face([(a*u,.7*a*v,hoch(u,v)+.03) for u,v in (c,g,o,e)],'Sandweg')
    r, z = .3*a, .72*h
    for neig in (.12,.9):                   # meridian and celestial equator
        schlauch(b,[(-.15*a+r*cos(t),r*sin(t)*sin(neig),z+r*sin(t)*cos(neig)) for t in (pi*i/24 for i in range(25))],.02*a,'Stahl',6)
    b.block(.42*a,0.,z+.13*a,.03*a,.03*a,.28*a,'Stahl')
    return b


def raffinerie(seed, count=9, tanks=6, fackeln=(1.,)):
    """Columns, spheres, tanks and flares of a refinery."""
    b, r = city_parts(), Random(seed)
    for i in range(count):
        u, h, k = -1.5+3.*i/(count-1)+r.uniform(-.1,.1), r.uniform(.6,1.75), r.uniform(.045,.085)
        v = r.uniform(-.3,.5)
        b.vertical(u,v,0.,h,k,('Stahl weiß','Stahl','Putz grau')[i%3],.75*k if h > 1.2 else k,8)
        for z in schritte(.3,h,.32):
            b.vertical(u,v,z,z+.02,k+.04,'Stahl dunkel',n=8)
            b.block(u+(k+.04)*r.choice((-1,1)),v-.02,z+.05,.035,.035,.035,bd._spark('ffd9a0',8.))
        b.block(u+.14,v,h*.3,.035,.035,h*.6,'Stahl')
    for i in range(4):
        b.block(-1.3+.85*i,.1,r.uniform(.12,.3),.5,.4,.4,r.choice(('Stahl','Beton','Klinker')))
    for z in (.3,.42):
        b.block(0.,-.42,z,3.5,.06,.03,'Stahl')
    for i in range(15):
        b.block(-1.7+.243*i,-.42,.2,.02,.02,.4,'Stahl dunkel')
    for i in range(tanks):
        u, k = 1.95+.72*(i%4)+.3*(i//4), r.uniform(.24,.33)
        lathe(b,u,-.5+.75*(i//4),[(0.,k),(.3,k),(.36,.02)],('Stahl weiß','Putz creme')[i%2],16)
    for i in range(3):
        u = -2.1-.42*i
        lathe(b,u,-.2,[(.08,.05),(.13,.13),(.24,.18),(.35,.13),(.4,.04)],'Stahl weiß',12)
        for a in range(5):
            b.vertical(u+.14*cos(a*tau/5),-.2+.14*sin(a*tau/5),0.,.22,.012,'Stahl',n=4)
    for i,u in enumerate(fackeln):
        b.tube((u,.6,0.),(u,.6,2.35),.028,'Putz grau',.018,6)
        for a in range(3):
            b.tube((u+.4*cos(a*tau/3),.6+.4*sin(a*tau/3),0.),(u,.6,1.7),.006,'Stahl dunkel',n=3)
        rings(b,[[(u+dx+k*cos(t*tau/7),.6+k*sin(t*tau/7),z) for t in range(7)] for z,k,dx in ((2.35,.02,0.),(2.43,.07,.02),(2.55,.075,.05),(2.7,.045,.11),(2.86,.004,.19))],'Flamme')
    return b


def kraftwerk():
    """The boiler houses of Scholven."""
    b = city_parts()
    for u,w,h,m in ((-1.35,.95,1.05,'Putz grau'),(-.2,1.05,1.3,'Stahl'),(.95,.95,1.1,'Putz grau')):
        b.block(u,0.,h/2,w,.7,h,m)
        b.block(u,-.03,h*.93,w+.02,.7,.09,'Schiffsblau')
        for k in range(4):
            b.block(u+(k-1.5)*w/4,-.36,h*.45,.03,.03,h*.86,'Beton dunkel')
        for k in range(6):
            b.block(u+(k-2.5)*w/6,-.37,h*(.2 if k%2 else .6),.05,.02,.05,bd._spark('ffd9a0',7.))
        b.block(u+.1,-.45,.2,w*1.1,.5,.4,'Beton')
    return b


def schloss(w=3.):
    """Schloss Horst: wings of brick and pale stone, the corner tower with its hood and the glazed court."""
    b = city_parts()
    for u,v,lang,tief,t in ((0.,0.,w,.62,0.),(-w/2+.31,1.2,1.9,.62,pi/2),(w/2-.31,1.1,1.7,.6,pi/2)):
        q = Plot(b,u,v,0.,t)
        q.block(0.,0.,.42,lang,tief,.84,'Klinker')
        for z in (.05,.44,.83):
            q.block(0.,0.,z,lang+.04,tief+.04,.045,'Putz creme')
        satteldach(q,lang,tief,.85,.5,'Ziegel dunkel','Klinker',.05)
        n = round(lang/.27)
        for s,breit in seiten(q,lang,tief):
            m = max(2,round(breit/.27))
            for k in range(m):
                for z in (.13,.52):
                    s.block((k+.5-m/2)*breit/m,-.004,z+.11,.13,.02,.25,'Putz creme')
                    tafel(s,(k+.5-m/2)*breit/m,z,.085,.21,'Fenster hell' if hand.random() < .5 else 'Fenster',-.018)
    for u in (-w/2+.1,w/2-.1):
        q = Plot(b,u,-.1)
        frieze(q,0.,0.,[(0.,.82,.82),(1.15,.82,.82),(1.17,.9,.9),(1.23,.9,.9)],'Klinker')
        for z in (.05,.6,1.19):
            q.block(0.,0.,z,.88,.88,.05,'Putz creme')
        frieze(q,0.,0.,[(1.22,.9,.9),(1.5,.62,.62),(1.64,.34,.34)],'Ziegel dunkel')
        frieze(q,0.,0.,[(1.64,.26,.26),(1.8,.26,.26)],'Putz creme')
        frieze(q,0.,0.,[(1.8,.34,.34),(1.95,.2,.2),(2.25,.02,.02)],'Ziegel dunkel')
        for k in (-.2,.2):
            for z in (.16,.7):
                tafel(q,k,z,.12,.27,'Fenster hell',-.42)
    return b


def ort(u, d):
    """The ground at depth d that appears u metres from the middle of the frame."""
    return u/town.lens.scale(d,town.base(d)), d


def viertel(x, d):
    """Miners' rows and gardens near the pit, denser blocks along the road, woods and fields before the hills."""
    r, u = town.rng.random(), x*distance/(distance+d)
    if hypot(u+16.6,.3*(d-58.)) < 5.4:
        return 'field'                      # the bare heap of Mottbruch
    if -7.9 < u < -4.6 and d < 31.:
        return 'park' if d > 25. else 'field'   # the castle stands in its park
    if 6.4 < u < 11. and 29. < d < 40.:
        return 'field'                      # Berger Feld, the open ground before the arena
    if d < 34:
        return 'villas' if r < .6 else 'quarter' if r < .82 else 'park'
    if d < 47:
        return ('villas','quarter','park','villas','quarter','field')[int(6*r)]
    if -3. < u < 7.8:                       # open country in front of the works and the heap
        return ('field','copse','field','villas','field','copse')[int(6*r)]
    if d < 66:
        return ('quarter','villas','copse','estate','field','quarter')[int(6*r)]
    return ('copse','field','villas','copse','field','copse')[int(6*r)]


STRASSE = [(14.9,13.7),(13.7,16.4),(11.1,20.6),(9.,26.5),(7.7,36.),(7.3,50.),(8.6,70.),(9.4,104.)]  # Kurt-Schumacher-Straße leads to Buer
town.avenue(STRASSE,2.,lamps=False)
town.hill(*ort(-5.6,84.),7.,1.3)
town.hill(*ort(-16.6,58.),4.8,3.2)
for u in (-1.9,-1.3,-.7):
    town.put(bd.chimney(3.9,r=.1,tone='e0d8cc'),*ort(u,90.),name='Kraftwerk Scholven • Kamin')
town.put(bd.cooling_tower(1.8,steam=3.),*ort(.55,86.),name='Kraftwerk Scholven • Kühlturm')
town.put(kraftwerk(),*ort(-1.,82.),.12,name='Kraftwerk Scholven • Kesselhäuser')
town.put(raffinerie(12,9,3,(-.9,1.35)),*ort(1.9,71.),.1,name='Raffinerie Scholven')
town.put(raffinerie(5,8,8,(.6,)),*ort(-12.4,52.),-.1,name='Raffinerie Horst')
town.put(rungenberg(4.7,3.4),*ort(4.8,74.),0.,name='Halde Rungenberg',sink=-.9)
town.put(arena(4.),*ort(7.95,41.),.25,name='Veltins-Arena')
town.put(bd.church(3.1,1,wall='stone',roof='slate',cap='copper'),*ort(6.35,57.),.4,name='St. Urbanus',flood=.35)
town.put(bd.tower(3.4,.75,wall='stone',cap='copper',head='dome'),*ort(7.35,55.),.2,name='Rathaus Buer',flood=.35)
town.put(schloss(2.9),*ort(-6.55,28.),.4,name='Schloss Horst',flood=.35)
for u,d,h in ((-6.4,84.,3.),(-5.,84.,3.),(-16.6,58.,3.4),(20.4,88.,3.)):
    town.put(bd.turbine(h,angle=.4+u),*ort(u,d),name='Windrad')
town.put(hoheward(5.6,2.7),*ort(15.6,78.),0.,name='Halde Hoheward',sink=-1.)
town.reserve(8.9,13.9,6.4,4.4,A)
town.reserve(10.6,35.2,4.8,7.6,.25)         # open ground before the arena and a lawn before the castle
town.reserve(-7.3,24.6,3.8,5.8)
town.fill(viertel,walls=('ead9b8','b7705a','d9a77c','e6dccb','a9583f','cfc8bc','c98a6c'),roofs=('a4553f','8c4c3a','7b5a52','b9694a'),
          lamps=0,glow=1.3,lit=.34,leafy=1.4,apron=.15,paving='938a80',slabs=(4,5,5,6),
          where=lambda x,d: ufer(x,d)[1] > (17. if x < 13. else 13.6) and not (x < 7. and d < 18.5) and (d > 19. or x > -13.5-.6*(d-11.)))
town.stats()

b = city_parts()                            # after dark the beams of both tubes meet above the heap


def strahl(kraft):
    """Air lit by a searchlight, clear until dusk."""
    mat = surface(f'Lichtstrahl {kraft}','dfe9ff')
    n = mat.node_tree.nodes
    luft, licht_, misch = (n.new('ShaderNode'+k) for k in ('BsdfTransparent','Emission','MixShader'))
    licht_.inputs[0].default_value, licht_.inputs[1].default_value = color('dce8ff'), 1.5
    for a,c in ((luft,1),(licht_,2)):
        mat.node_tree.links.new(a.outputs[0],misch.inputs[c])
    mat.node_tree.links.new(misch.outputs[0],n['Material Output'].inputs['Surface'])
    for frame,m in moments:
        key(misch.inputs[0],'default_value',kraft*dict(night=1.,dusk=.6,dawn=.15).get(m,0.),frame)
    return mat


RX, RD = ort(4.8,74.)
RZ = min(town.ground(RX+u,RD+v) for u in (-4.7,4.7) for v in (-3.76,3.76))+.9
for s in (-1,1):
    for i in range(12):                     # from the tube to the top of the pyramid and a little beyond
        for breit,kraft in ((.05,.3),(.13,.14)):
            punkte = [(s*(.2-.16*t)*4.7,(.83+.2*t)*3.4,breit*(1+.35*t)) for t in (.17*i,.17*i+.17)]
            (u,z,w),(e,g,o) = punkte
            b.face([(RX+u,RD-.3-breit,RZ+z-w),(RX+e,RD-.3-breit,RZ+g-o),(RX+e,RD-.3-breit,RZ+g+o),(RX+u,RD-.3-breit,RZ+z+w)],strahl(round(kraft*(1-i/12)**.8,3)))
b.draw('Valley • Lichtstrahlen',0,0,0).visible_shadow = False
MX, MD = ort(-16.6,58.)                     # bare slag covers the heap of Mottbruch and the lanes below it
grid_mesh('Halde Mottbruch',22,44,lambda i,j: xyz(x:=MX+.4*i*cos(tau*j/44),d:=MD+.36*i*sin(tau*j/44),town.ground(x,d)+.16*(1-(i/22)**6)-.12*(i == 22)+.05*sin(1.9*x)*sin(2.3*d)*(0 < i < 20)),
          bd._matter('83845a',town.air(58.),town.sky,shade=.62,grain=.8))

bd.hills('Hohe Mark',[(-40,1.),(-30,1.2),(-22,1.),(-15,1.18),(-8,.95),(-2,1.15),(4,1.3),(10,1.1),(18,1.25),(26,1.1),(40,.9)],d=178.,foot=.4045,haze=.46,detail=.7,seed=4)
bd.hills('Die Haard',[(-40,.3),(-20,.42),(-8,.3),(-1,.45),(4,.8),(8,1.15),(12,1.4),(17,1.2),(22,1.42),(28,1.05),(40,.7)],d=152.,foot=.4045,haze=.3,detail=.75,seed=8)
bd.hills('Emscherbruch',[(-40,.4),(-28,.5),(-20,.34),(-13,.46),(-7,.28),(-1.,.34),(5,.26),(11,.42),(17,.3),(24,.46),(40,.4)],d=132.,foot=.405,haze=.17,detail=.8,seed=15,lights=50)
b = city_parts()                            # poplar rows on the last fields
for u0,u1,d in ((-23.,-17.8,80.),(-10.,-7.2,86.),(1.6,3.8,92.),(4.4,9.6,84.),(13.4,17.6,78.),(19.,24.4,88.)):
    for u in schritte(u0,u1,.3):
        x, c = ort(u,d+3.*sin(.7*u))
        h = hand.uniform(.75,1.1)
        lathe(b,x+hand.uniform(-.05,.05),c,[(town.ground(x,c)+z*h,k*h) for z,k in ((0.,.03),(.12,.1),(.45,.15),(.8,.09),(1.,.01))],hand.choice(('Pappel','Pappel hell')),6)
bd.put(b,'Pappelreihen',0.,0.,0.,haze=.42,paint=True)


group('18  •  Bäume')
rinde = city_parts()
surface('Rinde','6d5a49',.9,texture=('45372b',(5.,5.,3.),.02))
kronen = Batch([foliage('Laub '+t,t) for t in ('2f4a2a','4c6c30','6f8f3c','97ac4c','bcc460','d8a944','c8692f','557a40','3b5a4a','87a07a','b7a65c')])
LAUB = ((0,1,2),(0,1,2),(1,2,3),(0,7,2),(1,2,3),(1,7,3))
HERBST = ((1,3,5),(2,4,5),(1,5,6))


def krone(c, r, h, ton, n, hang=0.):
    """One mass of a crown: a dark heart in a broken fringe of leaf sprays."""
    dark, mid, light = ton
    herz = [c+xyz(.76*r*cos(a),.76*r*sin(a),h*garten_hand.uniform(-.16,.16)) for a in (i*tau/6+garten_hand.random() for i in range(6))]
    low, top = c-up*h*.6, c+up*h*.62
    for p,q in zip(herz,herz[1:]+herz[:1]):
        kronen.face([low,q,p],dark)
        kronen.face([p,q,top],garten_hand.choice((dark,mid,mid,light)))
    for i in range(n):
        a, t = i*2.399+garten_hand.uniform(-.2,.2), garten_hand.uniform(-.6,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.55, c+reach*garten_hand.uniform(.98,1.22)-up*hang*h*garten_hand.uniform(.5,1.2)
        mitte = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*garten_hand.uniform(.17,.3)
        tone = garten_hand.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        kronen.face([bud,mitte+v,tip,mitte-v],tone)
        if i%2:
            for s in (-1,1):
                stem, end = mitte+v*s*.4, tip+s*v*garten_hand.uniform(.6,1.1)+up*h*garten_hand.uniform(-.11,.09)
                body, w = stem.lerp(end,.42)+up*h*.08, v*garten_hand.uniform(.3,.55)
                kronen.face([stem,body+w,end,body-w],garten_hand.choice((mid,tone,light)))


def baum(x, d, h, ton=None, weit=1., z=0.):
    """A lime, a maple or a robinia: a ring of low boughs and a smaller one on top. Coarser farther away."""
    span = TreeSpan(x,d,z,kronen,rinde)
    ton = ton or garten_hand.choice(LAUB)
    nah = d < -14
    rinde.tube((x,d,z-.1),(x+garten_hand.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Rinde',.016*h,n=5)
    teile = [(.21,.47,.215)]*5+[(0.,.66,.27)]+[(.13,.8,.18)]*3 if nah else [(.2,.47,.23)]*4+[(.05,.64,.26),(.05,.83,.18)]
    turn = garten_hand.uniform(0,tau)
    for i,(aus,hoch,r) in enumerate(teile):
        a = turn+i*tau/(5 if nah and i < 5 else 3 if nah else 4)+garten_hand.uniform(-.25,.25)
        aus, r = aus*h*weit*garten_hand.uniform(.85,1.15), r*h*weit*garten_hand.uniform(.88,1.14)
        krone(xyz(x+aus*cos(a),d+aus*sin(a),z+h*hoch*garten_hand.uniform(.96,1.04)),r,.86*r/sqrt(weit),ton,17 if d < -34 else 13)
    span.finish()


def saeule(x, d, h, ton=(0,1,7)):
    """A columnar oak or a poplar."""
    span = TreeSpan(x,d,0.,kronen,rinde)
    rinde.vertical(x,d,-.1,.3*h,.025*h,'Rinde',.02*h,5)
    for hoch,r in ((.24,.12),(.4,.15),(.57,.14),(.74,.11),(.9,.07)):
        krone(xyz(x+garten_hand.uniform(-.02,.02)*h,d,hoch*h),r*h,.15*h,ton,10 if d > -14 else 14)
    span.finish()


def weide(x, d, h):
    """A willow that hangs over the water."""
    span = TreeSpan(x,d,0.,kronen,rinde)
    rinde.vertical(x,d,-.1,.5*h,.04*h,'Rinde',.025*h,6)
    for i in range(6):
        a = i*tau/5
        aus = .27*h if i < 5 else 0.
        krone(xyz(x+aus*cos(a),d+aus*sin(a),(.6 if i < 5 else .82)*h),.24*h,.22*h,(8,2,9),14,1.1)
    span.finish()


def busch(x, d, r, ton=None):
    span = TreeSpan(x,d,0.,kronen,rinde)
    ton, a = ton or garten_hand.choice(LAUB+HERBST[:1]), garten_hand.uniform(0,tau)
    for i in range(3):
        krone(xyz(x+.42*r*cos(a+i*tau/3),d+.42*r*sin(a+i*tau/3),(.4+.12*(i == 0))*r),.62*r,.5*r,ton,11)
    span.finish()


def kugel(x, d, h, r):
    """A clipped ball on a straight stem."""
    span = TreeSpan(x,d,0.,kronen,rinde)
    rinde.vertical(x,d,-.05,h-r*.6,.022,'Rinde',.018,6)
    c = xyz(x,d,h)
    n = 150 if d < -30 else 84
    for i in range(n):
        t = 1-2*(i+.5)/n
        a, e = i*2.39996, sqrt(1-t*t)
        o, s = xyz(e*cos(a),e*sin(a),t), xyz(-sin(a),cos(a),0)
        w, g, k = o.cross(s), r*garten_hand.uniform(.24,.33)*sqrt(60/n), garten_hand.uniform(-.3,.3)
        s, w = (s+k*w)*g, (w-k*s)*g
        p = c+o*r*garten_hand.uniform(.92,1.04)
        kronen.face([p-s,p-w+o*.03,p+s,p+w+o*.03],garten_hand.choice((1,2,2,3) if t > .2 else (0,1,7)))
    span.finish()


def frei(x, d, r):
    """Room for a crown: clear of the ways, the water and the sights."""
    X, Y = ufer(x,d)
    if abs(Y) < 5.6+r or abs(Y-EMSCHER) < .95+.5*r or steg.near(x,d) < .5+r or allee.near(x,d) < .6+.6*r:
        return False
    if Y > 0 and (hypot(X-TX,Y-TY) < 5.1+r or hypot(x-PX,d-PD) < 3.9+.5*r or abs(Y-9.1) < .25+.6*r or hypot(X+20.2,Y-7.3) < 2.+r):
        return False
    if Y < 0 and (hypot((x-TEICH[0])/(TEICH[2]+r),(d-TEICH[1])/(TEICH[3]+r)) < 1.1 or hypot(x-KX,d-KD) < 4.4+r or hypot(x-KX-3.2,d-KD-4.6) < 2.+r or hypot(x-KX+1.6,d-KD+6.) < 2.2+r):
        return False
    return all(w.near(x,d) > .4+.7*r for w in WEGE)


def hain(count, x0, x1, d0, d1, h, abstand, ok=lambda x,d: True, art=baum, **jak):
    """A stand of trees with clearings."""
    found = []
    for _ in range(count*30):
        x, d = garten_hand.uniform(x0,x1), garten_hand.uniform(d0,d1)
        if len(found) < count and ok(x,d) and frei(x,d,.2*h) and all(hypot(x-a,d-c) > abstand for a,c in found):
            found.append((x,d))
    for x,d in found:
        art(x,d,h*garten_hand.uniform(.75,1.2),**jak)


def aussen(x, d):
    """Woodland on both sides of the garden, open in places."""
    p, q = im_garten(x,d)
    return abs(p) > 10.8+1.3*sin(.31*d) and sin(.41*x+.2*d)+sin(.23*d-.5*x+1.) > -.55 and abs(x) < 25.6-.115*max(0.,-d-8.)


for s in (-1,1):
    for q in schritte(rand(2.65*s)+1.5,60.,2.7):
        if offen(q,0.,.3) and not 26.2 < q < 32.4:
            kugel(*garten(2.65*s,q),.82,.35)
    for q in schritte(rand(8.4*s)+3.2,58.,2.9):
        if offen(q,0.,.3):
            baum(*garten(8.4*s,q),2.05 if q > 14 else 1.6,(1,2,3),.92)
for s in schritte(3.,allee.length-1.,1.9):
    for u in (-.9,.9):
        baum(*allee.at(s,u)[:2],1.5,(0,1,2))
hain(105,-25.,-6.,-68.,-17.,2.1,1.35,aussen)
hain(115,6.,26.,-68.,-9.,2.1,1.35,aussen)
hain(26,-26.,-9.,-66.,-17.,1.2,1.2,aussen,saeule)
hain(80,-27.,-12.,-14.,17.,1.8,1.05,lambda x,d: ufer(x,d)[1] > 5.9 and ufer(x,d)[0] < -13.6)
hain(34,9.,28.,7.,18.,1.5,1.05,lambda x,d: 11.6 < ufer(x,d)[1] < 13.6)
hain(20,-13.5,-9.6,2.,16.,1.5,1.)
for X in schritte(-30.,-14.,1.5):           # columnar oaks along the northern path
    x, d = kanal(X,6.05)
    if hypot(X+20.2,-1.3) > 2.2:
        saeule(x,d,1.35)
for x,d,h in obst:
    baum(x,d,h)
for a in (.4,1.5,2.3,3.4,4.4,5.6):
    x, d = TEICH[0]+1.32*TEICH[2]*cos(a), TEICH[1]+1.35*TEICH[3]*sin(a)
    weide(x,d,1.7) if a in (.4,2.3,4.4) else busch(x,d,.35)
for X in schritte(-42.,38.,.62):            # shrubs on both banks, open where people look at the water
    for Y in (4.72,-4.62):
        if garten_hand.random() < (.34 if Y < 0 else .55) and not (Y > 0 and (-21.6 < X < -4.4 or min(abs(X-1.6),abs(X+3.03)) < .7)) and not (Y < 0 and (-12.4 < X < -4.6 or min(abs(X+1.6),abs(X-3.03)) < .7)):
            x, d = kanal(X+garten_hand.uniform(-.2,.2),Y)
            busch(x,d,garten_hand.uniform(.13,.27) if Y < 0 else garten_hand.uniform(.16,.34))


def schilf(x, d, z, h):
    """A clump of reeds."""
    span = TreeSpan(x,d,z,kronen)
    for _ in range(13):
        a, hoch = garten_hand.uniform(0,tau), h*garten_hand.uniform(.6,1.15)
        u, v = x+.09*cos(a), d+.06*sin(a)
        p, w = xyz(u,v,z-.03), xyz(.011,.004,0.)
        q, o = xyz(u+.05*cos(a),v+.04*sin(a),z+.6*hoch), xyz(u+.13*cos(a)*hoch/h,v+.1*sin(a),z+hoch)
        ton = garten_hand.choice((7,8,3,10))
        kronen.face([p-w,p+w,q+w,q-w],ton)
        kronen.face([q-w,q+w,o],ton)
    span.finish()


for i in range(64):
    a = tau*garten_hand.random()
    if not .15 < a < 1.2:                   # the timber deck keeps its view
        r = .98+.07*sin(3*a+.6)+garten_hand.uniform(-.05,.04)
        schilf(TEICH[0]+r*TEICH[2]*cos(a),TEICH[1]+r*TEICH[3]*sin(a),-.14,garten_hand.uniform(.24,.42))
for X in schritte(-33.,35.,.42):
    for s in (-1,1):
        if garten_hand.random() < .6 and min(abs(X+4.45),abs(X-18.),abs(X+24.)) > 1.2:
            u = X+garten_hand.uniform(-.2,.2)
            schilf(*kanal(u,EMSCHER+bogenlauf(u)+s*garten_hand.uniform(.68,.82)),-.16,garten_hand.uniform(.16,.3))
q = Plot(None,ZX,ZD,0.,T)
for u in schritte(2.4,8.6,.95):             # plane trees in front of the pit buildings
    for v in (-4.4,-3.75):
        x, d, _ = q.point(u,v)
        if frei(x,d,.16):
            baum(x,d,.85,(0,1,2))
kronen.flush('Crown clusters')['breeze'] = .34
rinde.draw('Crown clusters • Stämme',0,0,0)


group('19  •  Besucher und Licht')
jacken = ('c8442f','e2b23c','3f6fa4','f2ece0','4f7d56','8a4a78','d9793a','2f3d52')
orte = []
for q in schritte(1.,58.,1.5):
    orte.append((*garten(garten_hand.uniform(-.6,.6),q),.022,garten_hand.choice((1,2,2,3))))
for c in QUER:
    for p in schritte(-9.,9.,3.1):
        if abs(p) > 1.4:
            orte.append((*garten(p+garten_hand.uniform(-.8,.8),c+.38),.03,garten_hand.choice((1,2))))
for X in schritte(-20.,20.,2.2):
    for Y in (5.2,-5.2):
        if not (Y > 0 and -13.1 < X < -3.6):
            orte.append((*kanal(X+garten_hand.uniform(-.9,.9),Y),.016,garten_hand.choice((1,2,2,3))))
for p,q in ((2.3,28.2),(3.,29.6),(2.4,30.7),(2.9,31.6),(-1.98,29.)):
    orte.append((*garten(p,q),.022,3))
for e in (-5.2,-2.2,1.4,4.6):
    x, y, z = deck(e)
    orte.append((*kanal(x,y),z,2))
for u,v in ((-.12,.05),(.15,-.1),(.05,.18)):
    orte.append((*H.point(u,v)[:2],PH*.93-.01,2))
for x,d in ((KX-1.,KD+1.8),(KX+1.6,KD-.4),(KX+2.6,KD+3.9),(KX-2.6,KD-5.5),(KX-.6,KD-2.)):
    orte.append((x,d,.03,3))
for i in range(5):
    orte.append((*kanal(TX-1.8+1.25*i,-4.55+.27*(i%3)),-.02-.14*(i%3),2))
strollers('Besucher',46,orte,jacken,.25)
b = city_parts()
q = Plot(b,*kanal(TX,TY),0.,A)
for i in range(STUFEN):                     # the audience
    r = R0+(i+.62)*TIEFE
    for k in range(5,52):
        t = a0+(a1-a0)*(k+.5)/57
        if garten_hand.random() < .89 and min(abs(t-a0-(a1-a0)*j/6) for j in range(7)) > .061:
            u, v, z = r*cos(t), r*sin(t), -.18+(i+1)*HOCH
            q.vertical(u,v,z,z+.12,.035,garten_hand.choice(jacken),.028,5)
            q.vertical(u,v,z+.12,z+.17,.022,garten_hand.choice(('c1845a','ebad87','875644')),.018,5)
for u,v,m in ((-.49,.03,'2f3d52'),(.0,.44,'c8442f'),(.06,-.46,'f2ece0'),(.56,.08,'3f6fa4')):
    for side in (-1,1):
        q.tube((u+.051*side,v,-.274),(u+.021*side,v,-.138),.021,'293445',.027,5)
        q.tube((u+.047*side,v,-.049),(u+.087*side,v+.08,-.121),.018,m,.014,5)
    q.vertical(u,v,-.144,-.032,.054,m,.047,6)
    q.vertical(u,v,-.027,.039,.03,'ebad87',.022,6)
    if abs(u)>.3:
        q.tube((u-.093,v+.097,-.161),(u+.157,v+.113,-.068),.013,'Holz',n=5)
        q.tube((u-.043,v+.077,-.131),(u-.043,v+.119,-.131),.06,'Gold',n=8)
b.draw('Amphitheater • Publikum',0,0,0)

# The round stage floats just in front of the open tent. Seen from the far
# bank the low backlights and band sit clear of the terraced seating.
b = city_parts()
q = Plot(b,*kanal(TX,TY),-.264,A)
for side in (-1,1):
    x = side*1.071
    tone = 'Bühnenlicht kühl' if side<0 else 'Bühnenlicht warm'
    for u in (x-.073,x+.073):
        q.vertical(u,0,0,1.277,.019,'Stahl dunkel',n=5)
    for j in range(7):
        q.tube((x-.073*(-1)**j,0,.181*j),(x+.073*(-1)**j,0,.181*(j+1)),.013,'Stahl',n=4)
    for i in range(4):
        q.block(x,-.067,.119+i*.133,.214,.192,.129,'17212c')
        q.block(x,-.169,.142+i*.133,.141,.014,.019,tone)
        q.tube((x,.016,.731+.132*i),(x,-.152,.731+.132*i),.062,'Stahl dunkel',n=8)
        q.tube((x,-.151,.731+.132*i),(x,-.176,.731+.132*i),.05,tone,n=8)
    for j in range(7):
        t = -.991+.117*j
        u,v = side*1.01*cos(t),1.01*sin(t)
        h = .19+.443*sin(.67*j+.16)**2
        q.vertical(u,v,0,h,.047,'Stahl dunkel',n=5)
        q.vertical(u,v-.023,.056,h-.014,.041,tone,n=5)
    q.block(.43*side,-.517,.106,.243,.141,.216,'18182b')
    q.tube((.424*side,-.592,.106),(.424*side,-.608,.106),.071,'Stahl dunkel')
    q.vertical(.201*side,-.276,.0,.292,.008,'Stahl',n=5)
    lathe(q,.201*side,-.276,[(.292,.079),(.312,.025)],'Gold',9)
q.tube((.016,-.427,.099),(.016,-.187,.099),.102,'Brückenrot',n=12)
q.tube((.016,-.443,.099),(.016,-.427,.099),.097,'Stahl weiß',n=12)
for j in range(23):
    a = -pi*j/22
    q.block(1.359*cos(a),1.359*sin(a),-.072,.054,.054,.044,'Bühnenlicht warm')
b.draw('Konzert am Kanal',0,0,0)

b = city_parts()


def radler(x, d, h, m):
    q = Plot(b,x,d,.02,h)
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


for x,d,h,m in ((*garten(-.35,41.),TG+pi/2,'c8442f'),(*garten(.42,28.5),TG-pi/2,'3f6fa4'),(*garten(.3,13.),TG-pi/2,'e2b23c'),(*kanal(3.4,-5.15),A,'4f7d56'),(*kanal(-2.8,-5.25),A+pi,'d9793a'),(*garten(-4.6,33.2),TG,'f2ece0')):
    radler(x,d,h,m)
b.draw('Radfahrer',0,0,0)

b = city_parts()


def leuchte(x, d, h=.62, power=0., z=0.):
    """A slim post with a flat head."""
    b.vertical(x,d,z,z+h,.014,'Stahl dunkel',.01,5)
    b.block(x,d,z+h+.012,.11,.11,.024,'Stahl dunkel')
    b.block(x,d,z+h-.012,.085,.085,.026,'Lampenkopf')
    if power:
        licht('Laterne',x,d-.02,z+h-.07,power,.06)


i = 0
for q in schritte(4.6,58.,2.95):
    for s in (-1,1):
        if offen(q,0.,.15):
            leuchte(*garten(.92*s,q),.62,13. if (i%3 == 0 and q < 54.) else 0.)
            i += 1
for c in QUER[:3]:                          # lamps where the narrow paths cross
    for p in (-7.1,-3.45,3.45,7.1):
        leuchte(*garten(p+.3,c-.18),.62,10. if abs(p) > 5. or c < 30. else 0.)
for X in schritte(-27.,27.,3.):
    for Y in (5.55,-5.55):
        if not (Y > 0 and -13.4 < X < -3.2) and min(hypot(X-u,Y-v) for u,v in ((1.6,5.76),(-3.03,5.76),(-1.6,-5.76),(3.03,-5.76))) > .7:
            leuchte(*kanal(X,Y),.6,12. if abs(X) < 13. and i%2 == 0 else 0.)
            i += 1
for s in (-1,1):                            # along the rows of limes and round the pond
    for q in (14.6,26.6,39.4):
        leuchte(*garten(7.35*s,q),.62,11.)
for weg,s in ((WEGE[3],2.2),(WEGE[3],6.4),(WEGE[4],4.),(WEGE[0],4.2),(WEGE[2],3.)):
    leuchte(*weg.at(s,.42)[:2],.62,11.)
for X in schritte(-1.6,22.,3.4):            # the lane of the allotments
    leuchte(*kanal(X,7.12),.5,6. if X < 13. else 0.)
K = Plot(b,BX,BD,0.,A)
for e in schritte(-LANG+.4,LANG-.4,.8):     # points of light in the railing of the bridge
    for v in (-.36,.36):
        x, y, z = deck(e,v)
        K.block(x,y,z+.21,.035,.035,.03,'Lampenkopf')
b.draw('Laternen',0,0,0)
nachts = dict(night=1.1,dusk=1.,dawn=.45,evening=.1,day=0.)


def strahler(name, ort, ziel, power, tint, size=.4):
    """A floodlight that stays dim until dusk."""
    ob = licht(name,*ort,power,size,tint,ziel)
    ob.data.spread = 1.8
    for frame,m in moments:
        key(ob.data,'energy',power*nachts[m],frame)


q = Plot(None,ZX,ZD,0.,T)
for ort,ziel,power,tint in (((-1.1,-3.7,1.75),(-.3,-1.,3.),110.,'5f86ff'),((.5,-3.7,1.75),(.3,-1.,3.2),110.,'5f86ff'),((-3.4,-.4,1.5),(-1.,0.,3.),90.,'5f86ff'),
                            ((2.1,-4.4,1.6),(1.34,-1.6,4.),120.,'ffe6b4'),((3.8,-4.4,6.6),(1.,-.62,8.),46.,'fff4e2'),((-1.4,-4.6,7.),(1.,-.62,8.),30.,'fff4e2'),
                            ((-5.,-1.2,.6),(-3.9,1.6,2.2),240.,'9a7cff'),((-2.4,-.2,1.5),(-3.7,1.4,2.3),70.,'9a7cff'),((5.4,-5.2,.3),(5.2,-3.2,.8),34.,'ffc98a'),((8.2,-5.,.3),(8.,-3.2,.8),34.,'ffc98a')):
    strahler('Nordsternturm • Strahler',q.point(*ort),q.point(*ziel),power,tint)
K = Plot(None,BX,BD,0.,A)
for s in (-1,1):
    for t in (-SPANN,SPANN):
        x, y, _ = bogen(s,t)
        strahler('Bogenbrücke • Strahler',K.point(x+.5,y-.6 if t < 0 else y-.9,.15),K.point(*bogen(s,.35*t-s*1.2)),190.,'ffcfc0',.25)
q = Plot(None,*kanal(TX,TY),0.,A)
for u,v,z,tint,power in ((-.9,1.2,1.5,'8198ff',17.),(.9,1.2,1.5,'ffa674',19.),(0.,2.,1.7,'ff94a4',8.),
                         (-.5,-.47,.66,'ff647b',23.),(.6,-.4,.69,'68baff',24.),(.08,.68,.96,'ffe29a',13.)):
    ob = licht('Amphitheater',*q.point(u,v,z),power,.2,tint)
    for frame,m in moments:
        key(ob.data,'energy',power*nachts[m],frame)
for s in (-1,1):
    strahler('Konzert',q.point(.84*s,-.73,.633),q.point(2.46*s,-.431,.13),14.,
             '6eabff' if s<0 else 'ff6c48',.31)
q = Plot(None,*kanal(-2.1,1.55),WASSER,A)
for x in (-4.67,4.65):
    strahler('Deck',q.point(x,-.47,1.043),q.point(x*.49,-.632,.39),9.,'ffcc82',.147)
q = Plot(None,*SPIEL,0.,A)
for u in (-2.6,2.6):                        # an evening match
    for v in (-1.95,1.95):
        strahler('Flutlicht',q.point(u,v,1.5),q.point(.45*u,.35*v,0.),46.,'f2f6ff',.2)
licht('Kinderland',KX+.4,KD-.72,.8,20.,.12)   # under the canopy, the red cloth would glare
licht('Kinderland',KX+3.4,KD+3.,1.3,18.,.15)
licht('Kohlenbunker',*kanal(-20.2,4.9),2.6,46.,.2,'ffcf94')
licht('Schiffsanleger',*kanal(-17.2,4.9),1.2,26.,.12,'ffcf94')
print('Lampen',anzahl[0])
