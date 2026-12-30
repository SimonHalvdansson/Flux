"""Hamm. The Glass Elephant in the Maximilian Park, a coal washery that an artist turned into an animal in 1984.

The camera looks north-east, bearing about 48 degrees, over the perennial borders and the lake. The canal behind the
park runs due east, so it crosses the picture from the near left to the power station far right. Oberwerries Castle lies
north of the river on the left, the Hindu temple near the canal on the right, the hills of Beckum straight ahead.
One unit is about 3.3 metres at the elephant, which is 53 m long, 18 m wide and 35 m tall. Everything behind it shrinks.
"""
from bisect import bisect
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from hillside import aim_camera

pitch, distance, target = 14., 190., 4.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import frieze, lathe, polygon, rings, strollers
from hillside import Batch, TreeSpan, color, foliage, key, lighting, moments

lens = bd.Lens()
hand = Random(1984)

for name,tone,shade in (
        ('Rasen','7fa045','55793a'), ('Sandweg','dccba8','b7a27c'), ('Pflaster','c4baac','988e80'),
        ('Uferstein','bdb4a6','8b8276'), ('Beton','cdc8bd','a59f94'), ('Beton hell','e7e0d1','c8bfae'),
        ('Putz weiß','f6efe1','dcd1be'), ('Blechdach','8f979c','6d757b'),
        ('Spielsand','ead4a4','cdb27e'), ('Schotter','9a9288','6f6860')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.014))
for name,tone,shade in (('Klinker','a5563f','743a2d'), ('Klinker dunkel','7d4536','552e27'), ('Klinker hell','bfab91','97826a')):
    city_bond(surface(name,tone,.76,texture=(shade,(1.6,1.8,2.1),.012)),course=.075)
for name,tone,shade in (('Pfannen','b4553b','87402e'), ('Pfannen alt','8f5141','693b30')):
    city_pantiles(name,tone,shade)
surface('Stahl','8f959b',.42,.5)
surface('Stahl hell','dfe3e4',.36,.35)
surface('Stahl dunkel','3c4147',.5,.35)
surface('Stahl weiß','f2f0ea',.42,.1)
surface('Elfenbein','fbf6ea',.3)
surface('Pupille','23262b',.2)
surface('Signalrot','cf3a2c',.45)
surface('Signalblau','2a5c9c',.4)
surface('Signalgelb','efb832',.42)
surface('Signalgrün','3f8a55',.45)
surface('Signalorange','e8812c',.45)
surface('Schwan','fdfaf2',.4)
surface('Gischt','eef6f6',.45,texture=('b4d0d5',(7.,7.,7.),.02))
surface('Unterwasser','6e2a26',.55)
surface('Rumpf schwarz','2e3338',.45)
surface('Kohle','26272a',.7,texture=('45474b',(9.,9.,9.),.03))
surface('Rost','8e5338',.75,texture=('5e3626',(5.,5.,5.),.015))
surface('Reisig','6f5a40',.9)
surface('Seerosenblatt','5f8f45',.5)
surface('Holz','a87b4e',.62,texture=('74502f',(4.,4.,.8),.01))
surface('Holz dunkel','5d4534',.7,texture=('3a2b21',(4.,4.,.8),.01))
surface('Hecke','4c6b34',.85,texture=('304a24',(6.,6.,6.),.03))
surface('Lampenkopf','ffd9a0',.3,glow=5.2)
surface('Rinde','6d5a49',.9,texture=('45372b',(5.,5.,3.),.02))
surface('Platanenrinde','b3a88e',.85,texture=('7c715c',(2.6,2.6,2.),.012))


def glas(name, tone, light, power, rough=.16, metal=.35, evening=.35):
    """Glass that mirrors the sky by day and shines in its own colour after dark."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*dict(evening=evening,day=.05).get(m,1.),frame)
    return name


glas('Fenster','5d6a74','ffc277',.02,.14,.5)
glas('Fenster hell','7b7a72','ffbf6e',1.7,.2,.3,.45)
glas('Lift','c9b48c','ffd28c',1.7,.2,.2,.12)
glas('Auge','fbf6ea','fff3dc',.75,.3,0.,.05)
glas('Glasdach','86a0ac','ffc982',.42,.1,.55,.3)
# The washery's new skin. At night light bands run through it in every colour.
HAUT = {part: [glas(f'{part} {i}',tone,light,power,.09,.42,.2) for i,tone in enumerate(tones)]
        for part,tones,light,power in (('Kopf',('9fcacd','8dbec3','b0d6d7','81b3b9'),'19c9c0',.8),
                                       ('Ohr',('a9ced5','99c2cb','bbdbdf','8db7c1'),'8a3dff',1.),
                                       ('Rüssel',('97c6ce','89bac5','abd4d9','7fb0bc'),'1f74ff',.95),
                                       ('Rücken',('97c0c0','89b4b4','a8cdcb','7da8a8'),'22cf80',.42),
                                       ('Palmen',('82b096','74a488','93bd9f','679a7c'),'4fd860',.5))}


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


def spline(points, n=8, closed=False):
    """Points on a smooth curve through the given ones."""
    m = len(points)
    q = [points[(i+k)%m] for i in range(m) for k in (-1,0,1,2)] if closed else None
    fours = [q[4*i:4*i+4] for i in range(m)] if closed else list(zip([points[0],*points],points,points[1:],[*points[2:],points[-1]]))
    line = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*four)) for four in fours for t in (i/n for i in range(n))]
    return line if closed else line+[tuple(points[-1])]


class Weg:
    """A smooth way through (x, d) points, measured in metres along it."""
    def __init__(self, points, n=10):
        self.p, self.s = spline(points,n), [0.]
        for a,b in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(*(v-u for u,v in zip(a,b))))
        self.length = self.s[-1]
        self.array = np.array(self.p)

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
        return float(np.hypot(self.array[:,0]-x,self.array[:,1]-d).min())


def schritte(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Umriss:
    """A closed smooth outline, clockwise from above. Calling it gives the distance to the line, positive inside."""
    def __init__(self, points, n=8):
        self.line = spline(points,n,True)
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
            out.append((x-(h-f)*k/l,d+(g-e)*k/l))
        return out


# --- The lie of the land -------------------------------------------------------------------

EX, ED, ET, EM = 1.1, 5., pi+radians(41.), .94   # the elephant: middle of its body, the way it looks (west by north) and its size
NAH, FERN, HORIZONT = 15., 60., .4385        # the ground falls away from here, painted from there, up to this height in the frame
WASSER, SEE = -.32, -.34

town = bd.City('Werries',722,near=NAH,far=112.,top=HORIZONT,level=-.03,turn=.5,shrink=.34,cell=(9.4,7.6),storey=.52,pitch=.4,haze=(.03,.44),paint=74.)
stufen = np.arange(-80.,80.,.5)
senke = [float(smooth((d-NAH)/3.))*(town.base(max(d,NAH))-.06) for d in stufen]


def basis(d):
    """Level of the flat land: zero in the park, falling behind it."""
    return np.interp(d,stufen,senke)


KW, KB, KS = 1.65, 30.5, .9                  # the canal: half its width, depth on the view axis, slope in the plan
KL = hypot(1.,KS)


def kanal(x, d):
    """Distance from the middle of the canal, positive on the far side."""
    return (d-KB-KS*x)/KL


def am_kanal(s, o):
    """The point s metres along the canal from the view axis and o metres across it."""
    return (s-KS*o)/KL, KB+(KS*s+o)/KL


see = Umriss([(-16.8,-7.6),(-13.,-5.4),(-8.6,-4.7),(-4.,-5.3),(.6,-6.6),(4.6,-8.8),(6.6,-12.4),(5.8,-16.8),(3.2,-20.8),(.6,-25.6),(-3.6,-29.6),(-9.4,-30.4),(-14.6,-27.2),(-18.,-21.2),(-18.9,-14.)])


def gelaende(x, d):
    """Level of the ground. Takes numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = .07*np.sin(.41*x+.31*d)*np.sin(.23*d-.37*x)*smooth((-30.-d)/6.)
    z = np.where(d < 0.,z-1.1*smooth((see(x,d)+.45)/1.5),z)
    z = z+basis(d)
    return float(z) if np.ndim(z) == 0 else z


def band(b, weg, u0, u1, m, step=.5, lift=.03, s0=0., s1=None, quer=1):
    """A strip between two offsets of a way, laid on the ground."""
    reihen = [[(x,d,gelaende(x,d)+lift) for x,d,_ in (weg.at(s,u1+(u0-u1)*k/quer) for k in range(quer+1))] for s in schritte(s0,weg.length if s1 is None else s1,step)]
    for p,q in zip(reihen,reihen[1:]):
        for k in range(quer):
            b.face([p[k],q[k],q[k+1],p[k+1]],m)


def schlauch(b, punkte, r, m, n=8, caps=True):
    """A smooth tube through the points, without a seam between its pieces. r is a number or one for each point."""
    ps, seite, reihen = [Vector(p) for p in punkte], None, []
    for i,p in enumerate(ps):
        t = (ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        seite = t.orthogonal().normalized() if seite is None else (seite-t*seite.dot(t)).normalized()
        quer, w = t.cross(seite), r if isinstance(r,(int,float)) else r[i]
        reihen.append([tuple(p+(seite*cos(k*tau/n)+quer*sin(k*tau/n))*w) for k in range(n)])
    rings(b,reihen,m,caps)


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


# --- Water and ground ----------------------------------------------------------------------

group('09  •  Maximilianpark')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .012
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .07
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1b4a55'), color('4d8f92')


def welle(x, d, level):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,level+.009*cos(1.9*x-.7*d+t)+.005*sin(4.1*x+1.3*d+.6*t)+.003*sin(2.3*x-6.2*d))


grid_mesh('Maxisee',66,64,lambda i,j: welle(-20.2+28.2*i/66,-31.8+28.4*j/64,SEE),'Fjord')
SK = schritte(-38.,62.,.6)
grid_mesh('Datteln-Hamm-Kanal',8,len(SK)-1,lambda i,j: (lambda p: welle(*p,WASSER+float(basis(p[1]))))(am_kanal(SK[j],(KW+.35)*(1-i/4))),'Fjord').data.flip_normals()


def nahufer(x):
    """Depth of the towpath's edge on the park's side."""
    return KB+KS*x-(KW+.75)*KL


XS = schritte(-46.,48.,.5)


def parkpunkt(i, j):
    x, t = XS[i], j/150
    d = -66.+(max(-20.,min(nahufer(x),FERN))+66.)*(t if x > -40. else t)
    return xyz(x,d,gelaende(x,d))


grid_mesh('Continuous park',len(XS)-1,150,parkpunkt,'Rasen')
ferne = bd._matter('8fa458',(24.,.0,FERN+20.,.3),.1,shade=.8,grain=.6)


def wiesenpunkt(i, j):
    x = XS[i]
    a = KB+KS*x+(KW+.75)*KL
    d = min(a+(max(FERN+1.5,a+1.)-a)*(j/40)**1.1,FERN+22.)
    return xyz(x,d,gelaende(x,d))


grid_mesh('Farm pasture',len(XS)-1,40,wiesenpunkt,ferne)
stein = Random(5)
for name,hang,rau in (('Canal bank',[(-.3,-.8),(-.12,-.5),(.02,-.35),(.09,-.28)],.05),('Continuous park • Böschung',[(.09,-.28),(.24,-.13),(.46,-.04),(.75,0.)],0.)):
    for s in (-1,1):                         # stone at the water, grass above it
        def boeschung(i, j):
            (o, z), w = hang[i], rau*(0 < i < 3)
            x, d = am_kanal(SK[j],s*(KW+o+stein.uniform(-w,w)))
            return xyz(x,d,z+float(basis(d))+stein.uniform(-w,w)*.6)
        ob = grid_mesh(name,3,len(SK)-1,boeschung,'Uferstein' if rau else ferne if s > 0 else 'Rasen')
        if rau:
            ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))
        if s > 0:
            ob.data.flip_normals()


# --- The elephant --------------------------------------------------------------------------

group('10  •  Glaselefant')
U0, U1, BR, LEIB, RAND = -6., 4., 2.6, 3., 7.4        # tail end, breast, half the width, underside, parapet
b = city_parts()
E = Plot(b,EX,ED,0.,ET,EM)


def glashaut(q, P, scheibe, mitte, r=.03, quer=None, rund=False, stab='Stahl hell'):
    """A skin of flat panes over a grid of points, with steel bars along every joint. Panes turn away from `mitte`."""
    n, m, innen = len(P), len(P[0]), Vector(mitte)
    for i in range(n-1):
        for j in range(m if rund else m-1):
            k = (j+1)%m
            ecken = [Vector(p) for p in (P[i][j],P[i][k],P[i+1][k],P[i+1][j])]
            aussen = (ecken[2]-ecken[0]).cross(ecken[3]-ecken[1])
            if aussen.dot(sum(ecken,Vector())/4-innen) < 0:
                ecken.reverse()
            q.face([tuple(p) for p in ecken],scheibe(i,j))
    for i in range(n):
        for j in range(m if rund else m-1):
            q.tube(P[i][j],P[i][(j+1)%m],quer or r,stab,n=4)
    for i in range(n-1):
        for j in range(m):
            q.tube(P[i][j],P[i+1][j],r,stab,n=4)


def ton(part, seed, palmen=lambda i,j: False):
    """Picks a pane. The tones drift in patches, and palmen says where plants stand behind the glass."""
    r = Random(seed)

    def scheibe(i, j):
        k = sin(1.1*i+.7*j+seed)+sin(.8*j-1.4*i+2.1*seed)+r.uniform(-.9,.9)
        return HAUT['Palmen' if palmen(i,j) and k > -.9 else part][min(3,max(0,int(1.1*k+2.)))]
    return scheibe


def fenster(q, u, z, w, h, hell, teile=3, m='Stahl dunkel'):
    """A steel window in single panes. No bar crosses the middle or a quarter of a pane."""
    q.block(u,-.02,z+h/2,w+.1,.05,h+.1,m)
    for k in range(teile):
        for j in (0,1):
            tafel(q,u-w/2+w*(k+.5)/teile,z+j*h/2+.02,w/teile-.045,h/2-.04,'Fenster hell' if hell else 'Fenster',-.05)


def bogen(a, c):
    """The haunched beam between two legs: an arch with a flat crown, as the concrete frames of 1913 had them."""
    t = [(a+(c-a)*.27*(1-cos(w)),2.+LEIB*.33*sin(w)) for w in (pi/2*i/6 for i in range(7))]
    return [(a,LEIB+.3),*t,*[(a+c-u,z) for u,z in t[::-1]],(c,LEIB+.3)][::-1]


# Four legs. Wagons once stood between them to be loaded with washed coal.
for u0,u1 in ((U0,-3.2),(1.2,U1)):
    for s in (-1,1):
        v0, v1, um, w = .72, BR, (u0+u1)/2, u1-u0
        vm = s*(v0+v1)/2
        rings(E,[[(um+a*(w/2+o),vm+c*((v1-v0)/2+o),z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,o in ((-.1,.18),(.24,.18),(.34,.05),(LEIB+.1,0.))],'Beton')
        for q,l in seiten(Plot(E,um,vm),w,v1-v0):
            for u in (-l/2+.16,l/2-.16):
                q.block(u,0.,1.7,.34,.15,2.7,'Beton hell')
            tafel(q,0.,.46,l-.7,2.2,'Klinker hell',-.05)
            for z,h in ((.95,.62),(1.82,.62)):
                fenster(Plot(q,0.,-.05),0.,z,l-1.24,h,hand.random() < .3,3 if l > 2. else 2)
B = Plot(E,(U0+U1)/2,0.)                     # the bunkers above
L = U1-U0
B.block(0.,0.,(LEIB+RAND)/2,L,2*BR,RAND-LEIB,'Klinker hell')
for q,l in seiten(B,L,2*BR):
    flanke = l > 6.
    a = L/2-2.8 if flanke else .72
    polygon(q,bogen(-a,a),-.03,.3,'Beton')
    n = 8 if flanke else 4
    for i in range(n+1):
        q.block(-l/2+l*i/n+(.07 if i == 0 else -.07 if i == n else 0.),0.,(LEIB+RAND)/2,.22,.13,RAND-LEIB-.02,'Beton hell')
    for z,h,t in ((LEIB+.2,.42,.18),(4.62,.17,.155),(6.02,.17,.155),(RAND-.13,.3,.21)):
        q.block(0.,0.,z,l+t*.9,t,h-(0. if flanke else .014),'Beton')
    for i in range(n):
        for k,(z,h) in enumerate(((3.66,.62),(4.88,.92),(6.28,.78))):
            u, w = -l/2+l*(i+.5)/n, l/n-(.62 if k else .7)
            if hand.random() < (.12 if k else .3):              # bricked up long ago
                q.block(u,-.02,z+h/2,w+.08,.05,h+.08,'Beton')
                tafel(q,u,z+.02,w-.04,h-.04,'Klinker hell',-.052)
            else:
                fenster(q,u,z,w,h,hand.random() < .32)


# The roof garden: a curved greenhouse from the shoulders down to the tail.
def ruecken(u):
    t = (u-U0-.15)/(U1+1.-U0)
    return 2.15*sin(pi/2*min(1.,max(0.,t)/.42)**.72)+.12*sin(pi*t), 2.12*min(1.,max(.0,t)/.16+.28)**.5


P = []
for u in schritte(U0+.15,U1+.8,.52):
    h, w = ruecken(u)
    P.append([(u,w*cos(a),RAND+.06+max(.04,h)*sin(a)**.8) for a in (pi*j/12 for j in range(13))])
glashaut(E,P,ton('Rücken',6,lambda i,j: j in (0,1,2,9,10,11)),(-1.,0.,6.),.03,.022)
for i in range(0,len(P),4):                  # a stronger arch at every other post
    schlauch(E,P[i],.055,'Stahl weiß',5)
E.block(-.9,0.,RAND+.03,10.,4.96,.06,'Beton hell')
for v in (-2.5,2.5):                         # the gallery beside it
    for h in (.2,.4):
        E.tube((U0+.08,v,RAND+h),(U1-.1,v,RAND+h),.018,'Stahl weiß',n=4)
    for u in schritte(U0+.08,U1-.1,.62):
        E.vertical(u,v,RAND,RAND+.42,.016,'Stahl weiß',n=4)

# The head. Slices from the chin to the crown: height, middle, half the length and half the width.
SCHEITEL = [(5.05,6.6,.55,.7),(5.5,6.45,1.2,1.28),(6.25,6.25,1.78,1.8),(7.15,6.1,2.16,2.14),(8.1,5.98,2.3,2.32),(9.1,5.82,2.24,2.34),(9.95,5.62,1.98,2.14),(10.6,5.4,1.52,1.68),(11.02,5.22,.96,1.08),(11.24,5.12,.4,.46)]


def kopf(z, a, k=1.):
    """A point on the head at this height, a from the line of sight, k times as far out."""
    i = max(0,min(len(SCHEITEL)-2,bisect([s[0] for s in SCHEITEL],z)-1))
    t = (z-SCHEITEL[i][0])/(SCHEITEL[i+1][0]-SCHEITEL[i][0])
    _, m, l, w = (p+(q-p)*t for p,q in zip(SCHEITEL[i],SCHEITEL[i+1]))
    return m+k*l*cos(a), k*w*sin(a), z


KANTEN = 18
P = [[kopf(z,tau*(j+.5)/KANTEN) for j in range(KANTEN)] for z,*_ in SCHEITEL]
glashaut(E,P,ton('Kopf',4,lambda i,j: i in (1,2)),(5.8,0.,8.),.036,.03,True)
E.face(P[-1],HAUT['Kopf'][2])
E.face(P[0][::-1],HAUT['Kopf'][1])

# Ears of glass on a fan of ribs, set back a little.
OHR = [(.1,10.55),(.85,11.08),(1.75,11.12),(2.6,10.68),(3.12,9.8),(3.28,8.65),(3.08,7.4),(2.55,6.2),(1.8,5.2),(1.05,4.55),(.35,4.95)]
OW = .07
for s in (-1,1):
    c, k = cos(OW), sin(OW)
    P = []
    for i,(a,z) in enumerate(OHR):
        innen = 10.1-3.8*i/(len(OHR)-1)
        P.append([(5.15-k*a*e-c*.3*sin(pi*e*.9),s*(1.95+c*a*e),innen+(z-innen)*e) for e in (0.,.34,.68,1.)])
    glashaut(E,P,ton('Ohr',20+s),(2.,0.,8.),.036,.026)
    hinten = [[(u-.09,v,z) for u,v,z in zeile] for zeile in P]
    for i in range(len(P)-1):
        for j in range(3):
            q = [hinten[i][j],hinten[i][j+1],hinten[i+1][j+1],hinten[i+1][j]]
            E.face(q[::-1] if s < 0 else q,HAUT['Ohr'][(i+j)%4])
    schlauch(E,[(u-.045,v,z) for u,v,z in spline([zeile[-1] for zeile in P],3)],.065,'Stahl weiß',5)

# The trunk. A lift climbs inside, and one walks in through the tip.
RUESSEL = spline([(7.3,8.6,1.32),(8.2,8.,1.27),(8.85,7.05,1.14),(9.15,5.95,1.01),(9.2,4.85,.91),(9.18,3.8,.84),(9.18,2.8,.78),(9.35,1.9,.73),(9.8,1.2,.68),(10.5,.84,.63),(11.2,.76,.61)],2)
P, SEITEN = [], 12
for i,(u,z,w) in enumerate(RUESSEL):
    (a,c,_), (e,f,_) = RUESSEL[max(0,i-1)], RUESSEL[min(len(RUESSEL)-1,i+1)]
    l = hypot(e-a,f-c)
    P.append([(u-(f-c)/l*w*sin(q),w*cos(q),z+(e-a)/l*w*sin(q)) for q in (tau*(j+.5)/SEITEN for j in range(SEITEN))])
scheibe = ton('Rüssel',9)
for i in range(1,len(P)-1):                  # ring by ring, each pane looks away from the middle of the tube
    (a,c,_), (e,f,_) = RUESSEL[i:i+2]
    glashaut(E,P[i:i+2],lambda _,j: 'Lift' if i == 10 else scheibe(i,j),((a+e)/2,0.,(c+f)/2),.03,.045 if i%2 else .03,True)
E.face([(u-.03,v,z) for u,v,z in P[-1]],'Fenster hell')
schlauch(E,[*P[-1],P[-1][0]],.07,'Stahl weiß',5)
for v,z,b_,h in ((-.27,.74,.05,1.02),(.27,.74,.05,1.02),(.02,.66,.03,.86),(0.,1.12,.98,.05)):     # the door of the lift
    E.block(11.2,v,z,.05,b_,h,'Stahl dunkel')
E.block(10.9,0.,.05,1.8,1.9,.1,'Beton hell')

for s in (-1,1):                             # tusks of seven metres and eyes of two
    zahn = spline([(7.75,s*1.12,6.95),(8.6,s*1.46,6.05),(9.5,s*1.62,5.62),(10.4,s*1.44,5.85)],6)
    schlauch(E,zahn,[.25-.21*(i/(len(zahn)-1))**1.4 for i in range(len(zahn))],'Elfenbein',9)
    p, n = Vector(kopf(9.05,s*.78,1.02)), Vector((cos(.45),s*sin(.45),.04)).normalized()
    q = n.orthogonal().normalized()
    o = n.cross(q)
    for t,dick,w,m in ((.08,.16,.38,'Auge'),(.1,.02,.17,'Pupille')):
        rings(E,[[tuple(p+n*(t-tief)+(q*cos(k*tau/20)+o*sin(k*tau/20))*w) for k in range(20)] for tief in (dick,0.)],m)
b.draw('Glaselefant',0,0,0)
E = Plot(None,EX,ED,0.,ET,EM)                # from here on only to find places
town.reserve(0.,8.,20.,24.)


# --- Paths and the park railway --------------------------------------------------------------

group('11  •  Wege')
ufer_ = see.aussen(1.05)
RUNDWEG = Weg([*ufer_[::4],ufer_[0]],4)
HAUPTWEG = Weg([(3.6,-70.),(6.2,-60.),(4.6,-51.),(6.8,-43.),(9.8,-36.),(9.2,-29.4),(6.6,-24.6),(4.5,-21.)])
WEGE = [(RUNDWEG,.46),(HAUPTWEG,.62),
        (Weg([(-10.4,-31.6),(-15.4,-33.),(-21.,-34.),(-32.,-33.)]),.46),
        (Weg([(9.5,-31.),(14.4,-29.6),(20.,-30.6),(32.,-33.)]),.46),
        (Weg([(7.5,-13.4),(11.4,-11.2),(16.,-9.8),(22.,-10.4),(32.,-12.)]),.46),
        (Weg([(-18.4,-7.4),(-22.4,-4.6),(-32.,-3.4)]),.42),
        (Weg([(6.2,-8.4),(8.6,-4.6),(11.4,1.2),(14.,3.6),(22.,3.2),(32.,2.6)]),.44),
        (Weg([(-9.6,-4.),(-10.4,-1.4),(-11.6,.6)]),.42)]
b = city_parts()
for i,(weg,w) in enumerate(WEGE):            # where two of them cross, one lies on top
    band(b,weg,-w,w,'Sandweg',.45,.03+.006*i,quer=2)
LEINPFAD = Weg([am_kanal(s,-(KW+1.3)) for s in schritte(-34.,30.,4.)],4)
band(b,LEINPFAD,-.3,.3,'Sandweg',.6,.03)
b.draw('Compacted gravel',0,0,0)
b = city_parts()
platz = [E.point(u,v)[:2] for u,v in spline([(-7.6,0.),(-6.6,-3.6),(-1.,-4.),(4.,-3.9),(8.6,-2.6),(12.4,-2.4),(13.5,0.),(12.4,2.4),(8.6,2.8),(4.6,3.9),(-1.,4.1),(-6.6,3.7)],6,True)]
b.face([(x,d,.026) for x,d in platz],'Pflaster')
b.draw('Gravel',0,0,0)

GLEIS = Weg([(34.,-6.2),(26.,-6.6),(20.,-6.6),(15.,-5.8),(11.,-3.6),*(E.point(-1.,v)[:2] for v in (8.6,4.6,0.,-4.4,-8.6)),(-7.,14.),(-11.2,13.2),(-15.2,9.8),(-18.4,5.4),(-23.,2.),(-34.,.4)],12)
b = city_parts()
band(b,GLEIS,-.3,.3,'Schotter',.5,.036,quer=2)
for s in schritte(.4,GLEIS.length-.4,.27):
    x, d, h = GLEIS.at(s)
    Plot(b,x,d,gelaende(x,d),h).block(0.,0.,.05,.08,.5,.04,'Holz dunkel')
for u in (-.16,.16):
    schlauch(b,[(x,d,gelaende(x,d)+.085) for x,d,_ in (GLEIS.at(s,u) for s in schritte(.4,GLEIS.length-.4,.6))],.017,'Stahl',4)
b.draw('Parkeisenbahn • Gleis',0,0,0)


def rad(q, u, v, r, m='Stahl dunkel'):
    ring = [(u+r*cos(tau*i/10),v,r+r*sin(tau*i/10)) for i in range(10)]
    q.face(ring if v < 0 else ring[::-1],m)


def kopfchen(q, u, v, z, hemd, k=1.):
    """Head and shoulders of a passenger."""
    q.vertical(u,v,z,z+.2*k,.07*k,hemd,.055*k,6)
    lathe(q,u,v,[(z+.19*k,.025*k),(z+.23*k,.05*k),(z+.29*k,.05*k),(z+.34*k,.02*k)],hand.choice(('c1845a','ebad87','a36643')),7)


sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
b = city_parts()
kopf_s = GLEIS.s[min(range(len(GLEIS.p)),key=lambda i: hypot(GLEIS.p[i][0]-E.point(-1.,4.6)[0],GLEIS.p[i][1]-E.point(-1.,4.6)[1]))]-1.2


def auf_gleis(s):
    x, d, h = GLEIS.at(s)
    return Plot(b,x,d,gelaende(x,d)+.1,h+pi)


q = auf_gleis(kopf_s)                       # a little steam engine in green and red, just out from under the belly
q.block(0.,0.,.2,1.36,.42,.1,'Signalrot')
for u in (-.42,0.,.4):
    for v in (-.215,.215):
        rad(q,u,v,.13)
kessel = [[(u,r*cos(tau*i/12),.44+r*sin(tau*i/12)) for i in range(12)] for u,r in ((-.12,.2),(.52,.2),(.54,.17),(.6,.17))]
rings(q,kessel,'Signalgrün')
q.vertical(.46,0.,.6,.92,.055,'Stahl dunkel',.075,9)
q.vertical(.12,0.,.62,.74,.07,'Signalgelb',.05,9)
for u,w in ((-.62,.05),(-.14,.05)):
    for v in (-.2,.2):
        q.block(u,v,.62,.05,.05,.76,'Signalgrün')
q.block(-.38,0.,.4,.5,.42,.34,'Signalgrün')
q.block(-.38,0.,1.02,.62,.54,.05,'Signalrot')
kopfchen(q,-.36,0.,.56,'39506a')
q.block(.66,0.,.24,.05,.46,.12,'Signalrot')
lathe(q,.63,0.,[(.52,.03),(.56,.05),(.62,.03)],'Lampenkopf',8)
for i,m in enumerate(('Signalrot','Signalgelb','Signalblau','Signalgrün','Signalrot')):
    q = auf_gleis(kopf_s+1.42*(i+1)-.02)
    q.block(0.,0.,.17,1.24,.46,.08,'Stahl dunkel')
    for u in (-.36,.36):
        for v in (-.235,.235):
            rad(q,u,v,.1)
    for v in (-.22,.22):
        q.block(0.,v,.32,1.2,.035,.22,m)
    for u in (-.59,-.2,.2,.59):
        q.block(u,0.,.34,.04,.42,.28 if abs(u) < .5 else .34,m)
    for u in (-.38,.02,.4):
        for v in (-.1,.1):
            if hand.random() < .82:
                kopfchen(q,u,v,.27,hand.choice(sommer),hand.choice((.8,.92,1.)))
    for u in (-.58,.58):
        for v in (-.2,.2):
            q.vertical(u,v,.4,.9,.014,'Stahl weiß',n=4)
    q.block(0.,0.,.915,1.28,.54,.03,'Putz weiß' if i%2 else m)
b.draw('Parkeisenbahn • Zug',0,0,0)


# --- The butterfly house and the halls of the mine -----------------------------------------------------

group('12  •  Schmetterlingshaus')
SX, SD, ST = -13.2, 3.4, .16
b = city_parts()
S = Plot(b,SX,SD,0.,ST)
S.block(0.,0.,.16,7.4,4.7,.4,'Klinker')
S.block(0.,0.,.38,7.5,4.8,.06,'Beton hell')
for i in range(3):                           # three vaults side by side, tropical green behind the glass
    u0 = 2.45*(i-1)
    P = [[(u0+1.2*cos(a),v,.42+(1.95+.35*(i == 1))*sin(a)**.75) for a in (pi*j/10 for j in range(11))] for v in schritte(-2.3,2.3,.58)]
    glashaut(S,P,ton('Rücken',31+i,lambda k,j: j in (0,1,2,7,8,9)),(u0,0.,.6),.026,.02)
    for v,s in ((-2.3,-1),(2.3,1)):          # glazed gables
        z1 = 1.95+.35*(i == 1)
        for k in range(8):
            a, c = pi*k/8, pi*(k+1)/8
            feld_ = [(u0,v,.42),(u0+1.2*cos(a),v,.42+z1*sin(a)**.75),(u0+1.2*cos(c),v,.42+z1*sin(c)**.75)]
            S.face(feld_ if s < 0 else feld_[::-1],HAUT['Palmen' if k in (0,1,6,7) else 'Rücken'][(k+i)%4])
            S.tube((u0,v+s*.02,.42),(u0+1.2*cos(a),v+s*.02,.42+z1*sin(a)**.75),.022,'Stahl weiß',n=4)
S.block(0.,-2.62,.75,1.5,.6,1.5,'Beton hell')
S.block(0.,-2.62,1.53,1.7,.8,.08,'Stahl weiß')
tafel(S,0.,.06,1.1,1.2,'Fenster hell',-2.93)
for u in (-.56,-.02,.56):
    S.block(u,-2.95,.68,.05,.05,1.26,'Stahl dunkel')
for z in (.52,1.29):
    S.block(0.,-2.955,z,1.16,.05,.05,'Stahl dunkel')
for s in (-1,1):                             # a butterfly of painted steel over the door
    for form,m,v in (([(0.,0.),(.34,.52),(.86,.74),(1.06,.4),(.78,.06),(.3,-.08)],'Signalgelb',-3.04),([(0.,-.04),(.32,-.12),(.62,-.3),(.6,-.66),(.3,-.66),(.06,-.3)],'Signalrot',-3.05)):
        q = [(s*u,v,1.98+z) for u,z in form]
        S.face(q if s > 0 else q[::-1],m)
    lathe(S,s*.66,-3.07,[(2.36,.02),(2.42,.12),(2.54,.12),(2.6,.02)],'Signalblau',8,stretch=.1)
S.tube((0.,-3.06,1.4),(0.,-3.06,2.2),.05,'Holz dunkel',n=6)
b.draw('Schmetterlingshaus',0,0,0)
S = Plot(None,SX,SD,0.,ST)

group('13  •  Zeche Maximilian')


def bogenfenster(q, u, z, w, h, hell=True, sprossen=True):
    """A tall window with a round head in a brick wall, its bars off the middle and the quarters."""
    n, r = 10, w/2
    form = [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]
    aus = [(u-r-.09,z-.02),(u+r+.09,z-.02)]+[(u+(r+.09)*cos(pi*i/n),z+h-r+(r+.09)*sin(pi*i/n)) for i in range(n+1)]
    polygon(q,aus,-.05,.08,'Beton hell')
    q.face([(a,-.056,c) for a,c in form],'Fenster hell' if hell else 'Fenster')
    if sprossen:
        for a in (-.17,.17):
            q.block(u+a*w*1.02,-.066,z+(h-.12*w)/2,.035,.02,h-.12*w,'Stahl dunkel')
        for c in (.2,.42,.64):
            q.block(u,-.07,z+c*h,w-.02,.02,.035,'Stahl dunkel')


def halle(b, x, d, turn, w, l, h, achsen, dach='Pfannen', wand='Klinker', giebel=True, steil=.34, laterne=True):
    """A hall of the mine: buttresses, tall round windows, stepped gables and a skylight along the ridge."""
    q = Plot(b,x,d,min(float(basis(d+o)) for o in (-l/2,l/2)),turn)
    f = steil*l
    q.block(0.,0.,h/2-.15,w,l,h+.3,wand)
    for r,breit in seiten(q,w,l):
        lang = abs(breit-w) < .01
        n = achsen if lang else max(2,round(achsen*l/w))
        for i in range(n+1):
            r.block(-breit/2+breit*i/n+(.13 if i == 0 else -.13 if i == n else 0.),-.02,h/2-.08,.26,.18,h+.16,wand)
        r.block(0.,-.02,h-.02,breit+.22,.24,.16,'Beton hell')
        r.block(0.,-.02,.2,breit+.16,.16,.4,'Klinker dunkel')
        for i in range(n):
            if lang or n > 2:
                bogenfenster(r,-breit/2+breit*(i+.5)/n,.7,min(1.05,breit/n-.55),h-1.15,hand.random() < .72)
        if not lang:
            if n <= 2:
                bogenfenster(r,0.,.6,1.5,h-1.,True)
            stufen_ = [(-breit/2-.06,h),(-breit/2-.06,h+.3)]
            m = 5
            for i in range(m):
                u0, u1 = -(breit/2+.06)*(1-i/m), -(breit/2+.06)*(1-(i+1)/m)
                stufen_ += [(u0,h+.3+(f+.1)*i/m),(u1-.03,h+.3+(f+.1)*i/m)] if i else [(u1-.03,h+.3)]
            links = []
            for p in stufen_:
                if not links or hypot(p[0]-links[-1][0],p[1]-links[-1][1]) > .01:
                    links.append(p)
            links.append((links[-1][0],h+.34+f))
            form = links+[(-u,z) for u,z in links[::-1]]
            polygon(r,form[::-1],-.08,.2,wand)
            lathe(Plot(r,0.,-.085),0.,0.,[(h+.3*f,.02),(h+.31*f,.3),(h+.31*f+.6,.3),(h+.31*f+.61,.02)],'Beton hell',12,stretch=.05)
    if dach:
        satteldach(q,w-.12,l,h+.06,f,dach,wand,.06)
    if laterne:
        q.block(0.,0.,h+f+.02,.62*w,.5,.36,'Stahl weiß')
        for s in (-1,1):
            r = Plot(q,0.,s*.25,0.,0. if s < 0 else pi)
            k = max(4,round(.62*w/.55))
            for i in range(k):
                tafel(r,(-.5+(i+.5)/k)*.6*w,h+f-.06,.6*w/k-.07,.2,'Glasdach',-.012)
        satteldach(q,.66*w,.66,h+f+.2,.17,'Blechdach','Stahl weiß',.04)
    return q


b = city_parts()
halle(b,15.9,7.9,-.1,11.2,4.7,3.1,6)         # the engine house
halle(b,22.8,12.6,-.1,9.,4.2,2.6,5,'Pfannen alt',laterne=False)
b.draw('Zeche Maximilian',0,0,0)
town.reserve(16.,9.,14.,9.)
town.reserve(22.8,12.6,12.,7.)


# --- Werries, the canal and the industry beyond --------------------------------------------

group('19  •  Werries')


def ort(u, d):
    """The ground at depth d that appears u metres from the middle of the frame."""
    return u/lens.scale(d,town.base(d)), d


def bebaut(x, d):
    return kanal(x,d) < -4. and d > 18.5 and x > 1.-.3*(d-18.5)


def tempel():
    """Sri Kamadchi Ampal: striped walls, a gopuram in five storeys full of painted figures and a second small tower over the shrine."""
    b, r = city_parts(), Random(2002)
    bunt = [bd._matter(t,shade=.86,grain=3.) for t in ('e2436c','2fb3b0','f4c22f','3d6fd0','f08a2c','53b04a','c13fae','f7efe0')]
    rot, weiss, gold = bd._matter('c8392f',shade=.9), bd._matter('f8f0e2',shade=.92), 'd9a53a'
    w = 2.7
    for s,(q,l) in enumerate(seiten(Plot(b),w,w)):
        for i in range(18):
            u = (-.5+(i+.5)/18)*l
            q.face([(u-l/36,0.,-.3),(u+l/36,0.,-.3),(u+l/36,0.,.62),(u-l/36,0.,.62)],rot if i%2 else weiss)
        q.block(0.,.03,.66,l+.08,.12,.09,bunt[2])
        for i in range(9):
            q.block((-.5+(i+.5)/9)*l,.03,.76,.1,.08,.12,bunt[(3*i+s)%7])
    b.block(0.,0.,.6,w-.04,w-.04,.06,bd._matter('cfc4b2'))
    q = Plot(b,0.,-w/2-.05)                  # the gopuram over the door
    q.block(0.,0.,.4,1.32,.86,1.,weiss)
    for i in range(7):
        q.block(-.57+.19*i,-.44,.4,.08,.05,.94,rot)
    tafel(q,0.,.0,.4,.62,'Fenster hell',-.475)
    z = .9
    for k in range(5):
        a, c, h = 1.36-.17*k, .92-.12*k, .34-.018*k
        q.block(0.,0.,z+h/2,a-.12,c-.12,h,bunt[(2*k+1)%7])
        q.block(0.,0.,z+.03,a+.06,c+.06,.06,bunt[(3*k+2)%7])
        for s,(p,l) in enumerate(seiten(q,a-.1,c-.1)):
            n = max(3,round(l/.15))
            for i in range(n):
                u = (-.5+(i+.5)/n)*l
                m = r.choice(bunt)
                p.block(u,-.03,z+.06+.3*(h-.06),.07,.07,.6*(h-.06),m)
                p.block(u,-.035,z+.06+.72*(h-.06),.05,.05,.26*(h-.06),bunt[7] if r.random() < .4 else r.choice(bunt))
            p.block(0.,-.05,z+.05+.42*(h-.06),.15,.08,.74*(h-.06),bunt[(k+s)%7])
        z += h
    q.block(0.,0.,z+.03,.66,.44,.06,bunt[2])
    tonne = [[(u,.19*cos(t),z+.06+.27*sin(t)) for t in (pi*i/8 for i in range(9))] for u in (-.31,.31)]
    for j in range(8):
        q.face([tonne[0][j],tonne[0][j+1],tonne[1][j+1],tonne[1][j]],bunt[(j//2)%2])
    q.face(tonne[0][::-1],bunt[4])
    q.face(tonne[1],bunt[4])
    for i in range(5):
        lathe(q,-.26+.13*i,0.,[(z+.3,.02),(z+.35,.04),(z+.4,.03),(z+.5,.004)],gold,6)
    q, z = Plot(b,.2,.5), .62                # the tower over the shrine
    for k in range(3):
        a = .74-.16*k
        q.block(0.,0.,z+.13,a,a,.26,bunt[(2*k+3)%7])
        q.block(0.,0.,z+.03,a+.07,a+.07,.05,bunt[2])
        z += .26
    lathe(q,0.,0.,[(z,.16),(z+.1,.2),(z+.2,.13),(z+.28,.03),(z+.42,.004)],gold,8)
    return b


def kraftwerk():
    """Two boiler houses, a turbine hall, stacks and a conveyor. Cooling towers stand on their own."""
    b = city_parts()
    grau, blau, hell, rot = bd._matter('a9b3b8',shade=.9), bd._matter('7f95a6',shade=.9), bd._matter('d9dcd8',shade=.92), bd._matter('a5604a',shade=.86)
    b.block(0.,-.9,.5,7.6,1.2,1.4,hell)
    b.block(0.,-.9,1.24,7.7,1.3,.1,grau)
    for i in range(15):
        b.block(-3.5+.5*i,-1.52,.62,.3,.04,.66,'Fenster hell' if i%3 else 'Fenster')
    for x,h,m in ((-1.9,3.7,grau),(1.5,4.5,blau)):
        b.block(x,.5,h/2-.2,2.,1.7,h+.4,m)
        for z in (.36,.62,.86):
            b.block(x,.5,z*h,2.05,1.75,.09,hell)
        b.block(x+.2,.5,h+.12,1.,1.,.34,grau)
        b.block(x+.05,2.,.42*h,1.5,1.3,.84*h,hell)
    b.tube((3.2,-.4,.1),(1.6,.5,3.6),.13,rot,n=5)
    b.tube((5.6,-1.4,.3),(3.2,-.4,.9),.12,rot,n=5)
    for i in range(3):
        lathe(b,-4.6-.75*i,.2,[(-.2,.32),(1.7,.32),(1.86,.1)],hell,12)
    b.block(-5.4,1.5,.4,2.,1.,1.,rot)
    return b


def zementwerk():
    """A cement works: the tall preheater tower, silos, the inclined kiln and a hall."""
    b = city_parts()
    hell, grau = bd._matter('d8d2c6',shade=.9), bd._matter('a7a49c',shade=.88)
    for z in range(6):
        b.block(0.,0.,.16+.4*z,.62,.6,.3,grau if z%2 else hell)
        b.block(0.,0.,.36+.4*z,.74,.72,.07,hell)
    b.block(.1,0.,2.62,.36,.36,.4,grau)
    for i in range(4):
        lathe(b,.95+.48*i,.1,[(-.2,.23),(1.35,.23),(1.45,.06)],hell,12)
    b.block(1.66,.1,1.5,1.9,.16,.12,grau)
    b.block(-1.4,.1,.3,1.7,.9,.9,hell)
    b.tube((-.2,-.3,.7),(-1.9,-.3,.35),.1,grau,n=7)
    return b


town.put(tempel(),*ort(7.85,37.5),.16,name='Hindutempel',haze=.03,flood=.35)
TEMPEL = ort(7.85,37.5)
KX, KD = 20.6, 61.5
KZ = float(town.base(KD))-.05
bd.put(kraftwerk(),'Kraftwerk Westfalen',KX,KD,KZ,-.12,haze=.2,flood=.2,sky=.1)
for x,d,h,p in ((KX-7.2,KD+5.5,3.9,3.2),(KX-3.4,KD+7.,3.9,0.)):
    bd.put(bd.cooling_tower(h,steam=p),'Kraftwerk • Kühlturm',x,d,float(town.base(d))-.05,0.,haze=.22,sky=.1)
for x,h,p in ((KX-.3,6.2,2.2),(KX+3.4,6.8,0.)):
    bd.put(bd.chimney(h,steam=p),'Kraftwerk • Kamin',x,KD+4.,float(town.base(KD+4.))-.05,0.,haze=.2,sky=.1)
town.reserve(KX-1.,KD+3.,18.,14.)


def viertel(x, d):
    if d > 33.+.3*x:
        return town.rng.choice(('industry','industry','villas'))
    return town.rng.choice(('villas','villas','villas','quarter','villas'))


town.fill(viertel,walls=('b7705a','ead9b8','f0e6d4','d9a77c','c98a6c','e6dccb'),roofs=('b4563e','a84e38','94503c','bb6a48'),lamps=0,apron=.3,slabs=(3,4),where=bebaut,leafy=1.2)
town.stats()

group('20  •  Beckumer Berge')
land = bd.plain('Münsterland',23,near=FERN,far=112.,level=town.base(FERN)-.02,top=HORIZONT,turn=.42,shrink=.46,cell=(11.,7.),haze=(.12,.36),woods=.12,villages=.06,leafy=.8)
bd.hills('Beckumer Berge',[(-40,.5),(-26,.75),(-17,1.05),(-11,.8),(-6,.7),(0,1.1),(5,1.25),(10,1.),(15,1.15),(22,.7),(40,.5)],d=165.,foot=HORIZONT-.001,haze=.42,seed=4,detail=.7)
kuppe = bd.hills('Mackenberg',[(-40,.2),(-24,.45),(-15,.62),(-9,.36),(-4,.3),(3,.4),(9,.66),(13,.5),(20,.62),(28,.36),(40,.2)],d=128.,foot=HORIZONT+.001,haze=.26,seed=9,detail=.8)
for u,h,a in ((-18.6,2.3,.3),(-16.2,2.6,.9),(-14.4,2.2,.1),(-11.6,2.5,.6),(9.9,2.4,.2),(18.4,2.4,.8),(20.4,2.7,.4)):
    x, d, z = kuppe.crest(u)
    bd.put(bd.turbine(h*1.25,angle=a),'Windrad',x,d,z-.1,0.,haze=.2,paint=True)
x, d, z = kuppe.crest(7.25)
bd.put(zementwerk(),'Zementwerk',x,d,z-.25,.1,haze=.2,flood=.25,paint=True,sky=.1,scale=.62)
bd.plume('Zementwerk • Dampf',x+.1,d,z+1.45,1.5,mouth=.1,lean=.8,haze=.12,seed=3)


def oberwerries():
    """Oberwerries: the brick house of 1692 with its corner pavilions, the gatehouse with a curved gable and the stables, all in a moat."""
    b = city_parts()
    ziegel, dach, stein_ = bd.facade('b0644e',.2,.27,pane=(.42,.62),lit=.4), bd._matter('97503f',shade=.8), bd._matter('dccfb8',shade=.9)
    schiefer = bd._matter('5f6a74',shade=.8)
    def fluegel(x, y, w, l, h, r, m=dach):
        b.block(x,y,h/2-.1,w,l,h+.2,ziegel)
        frieze(b,x,y,[(h-.02,w+.08,l+.08),(h+.03,w+.1,l+.1),(h+r,max(.05,w-l*.9),max(.05,l-w*.9))],m)
    fluegel(.5,.35,2.2,.75,.82,.5)
    fluegel(1.25,-.35,.7,1.1,.82,.46)
    for x,y in ((-.6,.3),(1.6,-1.)):         # pavilions with bell roofs
        b.block(x,y,.5,.5,.5,1.2,ziegel)
        frieze(b,x,y,[(1.1,.6,.6),(1.26,.46,.46),(1.44,.36,.36),(1.56,.16,.16),(1.72,.03,.03)],schiefer)
    b.block(-1.15,-.95,.34,.78,.5,.86,ziegel)                    # the gatehouse
    satteldach(Plot(b,-1.15,-.95,0.,pi/2),.5,.78,.77,.36,dach,ziegel,.03)
    polygon(Plot(b,-1.15,-1.2),[(-.39,.7),(.39,.7),(.39,.82),(.25,.86),(.2,1.02),(.09,1.08),(0.,1.24),(-.09,1.08),(-.2,1.02),(-.25,.86),(-.39,.82)],-.04,.07,stein_)
    b.block(-1.15,-1.21,.2,.26,.06,.44,'Pupille')
    fluegel(-1.9,.7,.6,1.6,.5,.36)
    return b


CX, CD = ort(-7.95,46.5)
CZ = float(basis(CD))
wasser_ = bd._wet((24.,.02,80.,.3),deep='1f4450')
b = city_parts()
b.face([(CX+2.9*cos(a)*(1+.06*sin(3*a)),CD+3.5*sin(a),float(basis(CD+3.5*sin(a)))+.05) for a in (tau*i/36 for i in range(36))],wasser_)
b.face([(CX+2.25*cos(a)*(1+.05*sin(4*a)),CD+2.6*sin(a),float(basis(CD+2.6*sin(a)))+.1) for a in (tau*i/30 for i in range(30))],bd._matter('8ba05a',(24.,.02,80.,.3)))
for k in range(5):
    q = Plot(b,CX-1.1,CD-2.7+.24*k,CZ+.12)
    q.block(0.,0.,0.,.3,.2,.1,bd._matter('b9a58c'))
b.draw('Schloss Oberwerries • Gräfte',0,0,0)
bd.put(oberwerries(),'Schloss Oberwerries',CX,CD+.3,CZ+.02,-.12,haze=.07,flood=.45,sky=.08,scale=.92)

group('21  •  Lippeauen')
LIPPE = Weg([(-36.,14.),(-29.,21.4),(-24.6,27.4),(-21.,26.6),(-17.6,31.),(-14.8,36.),(-11.,35.6),(-7.2,40.),(-3.4,46.),(1.,47.),(5.,52.4),(9.,58.)])
b = city_parts()
hell_ = bd._matter('6f8246',(24.,.02,80.,.3),shade=.8)
band(b,LIPPE,-.86,.86,hell_,.7,.02,quer=2)
band(b,LIPPE,-.6,.6,wasser_,.7,.045,quer=2)
for x,d,r_ in ((-13.4,28.4,.62),(-23.6,41.,.7)):        # shallow pools for the storks
    for k,z,m in ((1.22,.02,hell_),(1.,.045,wasser_)):
        b.face([(x+1.5*k*r_*cos(a)*(1+.22*sin(2*a+x)+.1*sin(5*a)),d+1.7*k*r_*sin(a),float(basis(d+1.7*k*r_*sin(a)))+z) for a in (tau*i/30 for i in range(30))],m)
b.draw('Lippe',0,0,0)


# --- Playground, boats and picnics -------------------------------------------------------------

group('14  •  Spielplatz')


def rumpf(q, halt, m, unten='Unterwasser', oberseite=None):
    """A hull from (u, half width, keel, waterline, deck) sections."""
    rows = [[(u,-w,hi),(u,-w,mid),(u,-.8*w,lo),(u,.8*w,lo),(u,w,mid),(u,w,hi)] for u,w,lo,mid,hi in halt]
    for p,r in zip(rows,rows[1:]):
        for k in range(5):
            q.face([p[k],p[k+1],r[k+1],r[k]],m if k in (0,4) else unten)
        q.face([p[0],r[0],r[5],p[5]],oberseite or m)
    q.face(rows[0],m)
    q.face(rows[-1][::-1],m)


PX, PD = 15.4, -17.2
b = city_parts()
sand = [(PX+5.3*cos(a)*(1+.07*sin(3*a)),PD+3.3*sin(a)*(1+.06*cos(2*a))) for a in (tau*i/44 for i in range(44))]
b.face([(x,d,gelaende(x,d)+.045) for x,d in sand],'Spielsand')
q = Plot(b,PX-1.4,PD+.7,.03,.2)              # the wooden ship, high and dry in the sand
rumpf(q,[(-2.7,.34,.02,.5,1.5),(-2.1,.66,0.,.4,1.34),(-.9,.8,0.,.34,.96),(.7,.78,0.,.34,.92),(1.8,.5,0.,.42,1.14),(2.5,.08,.24,.6,1.46)],'Holz','Holz dunkel','Holz')
for s in (-1,1):                             # planks, rails and a stripe of paint
    linie = [(-2.7,.34,1.5),(-2.1,.66,1.34),(-.9,.8,.96),(.7,.78,.92),(1.8,.5,1.14),(2.5,.08,1.46)]
    for tief,m,r in ((0.,'Signalblau',.045),(-.2,'Holz dunkel',.02),(-.36,'Holz dunkel',.02)):
        for (a,v,z),(c,w,y) in zip(linie,linie[1:]):
            q.tube((a,s*(v+.01),z+tief),(c,s*(w+.01),y+tief),r,m,n=4)
    for a,v,z in linie[:-1]:
        q.vertical(a,s*v,z,z+.36,.022,'Holz dunkel',n=4)
    for (a,v,z),(c,w,y) in zip(linie[:-1],linie[1:-1]):
        q.tube((a,s*v,z+.34),(c,s*w,y+.34),.02,'Holz dunkel',n=4)
q.block(-2.1,0.,1.62,.9,1.,.5,'Holz')         # the cabin on the poop
q.block(-2.1,0.,1.9,1.1,1.2,.06,'Signalrot')
for v in (-.28,.28):
    tafel(Plot(q,-1.65,0.,0.,pi/2),v,1.5,.26,.24,'Fenster hell',-.012)
for u,h,w in ((-.75,4.3,.95),(1.05,3.7,.8)):
    q.vertical(u,0.,.8,h,.06,'Holz dunkel',.035,7)
    lathe(q,u,0.,[(h-.85,.05),(h-.82,.2),(h-.6,.24),(h-.6,.2)],'Holz',10)
    for z,k in ((h-1.25,1.),(h-.35,.7)):
        q.tube((u,-w*k,z),(u,w*k,z),.028,'Holz dunkel',n=5)
        schlauch(q,[(u+.03,w*k*t,z-.06-.05*sin(3*pi*(t+1)/2)**2) for t in (-.92,-.7,-.45,-.2,0.,.2,.45,.7,.92)],.075,'Putz weiß',6)
    for s in (-1,1):                         # shrouds to climb
        for a in (-.35,0.,.35):
            q.tube((u+a,s*.74,.98),(u,s*.05,h-.8),.012,'Holz dunkel',n=3)
        for t in (.14,.28,.42,.56,.7):
            q.tube((u-.35*(1-t),s*(.74-.69*t),.98+(h-1.78)*t),(u+.35*(1-t),s*(.74-.69*t),.98+(h-1.78)*t),.01,'Holz dunkel',n=3)
q.tube((2.3,0.,1.3),(3.5,0.,1.86),.045,'Holz dunkel',.025,6)
for flanke,m in ((((1.35,-.72,.94),(1.35,-1.2,.9),(1.7,-2.5,.1),(1.7,-2.95,.09)),'Signalgelb'),):   # the slide
    for (a,v,z),(c,w,y) in zip(flanke,flanke[1:]):
        q.face([(a-.2,v,z),(c-.2,w,y),(c+.2,w,y),(a+.2,v,z)],m)
        for s in (-.2,.2):
            q.tube((a+s,v,z+.05),(c+s,w,y+.05),.035,m,n=5)
q.face([(-1.3,-.8,.92),(-1.3,-2.1,.05),(-.8,-2.1,.05),(-.8,-.8,.92)],'Holz')
KX_, KD_ = PX+3., PD+.2                      # a rope pyramid
for i in range(4):
    a, c = tau*i/4+.4, tau*(i+1)/4+.4
    p, r_ = (KX_+1.45*cos(a),KD_+1.45*sin(a)), (KX_+1.45*cos(c),KD_+1.45*sin(c))
    b.tube((*p,.05),(KX_,KD_,2.7),.022,'Signalrot',n=4)
    for t in (.12,.32,.52,.72):
        f, g = (tuple((o+(m-o)*t) for o,m in zip((*w,.05),(KX_,KD_,2.7))) for w in (p,r_))
        b.tube(f,g,.016,'Signalrot',n=3)
    for k in (.33,.67):
        m_ = tuple(o+(w-o)*k for o,w in zip(p,r_))
        b.tube((*m_,.05),(KX_,KD_,2.7),.014,'Signalrot',n=3)
b.vertical(KX_,KD_,0.,2.8,.05,'Stahl weiß',n=7)
q = Plot(b,PX+1.1,PD-2.1,.03,-.15)           # swings
for u in (-.9,.9):
    for s in (-1,1):
        q.tube((u,s*.42,0.),(u,0.,1.3),.035,'Holz',n=5)
q.tube((-1.,0.,1.3),(1.,0.,1.3),.035,'Holz',n=5)
for u,m in ((-.42,'Signalrot'),(.42,'Signalblau')):
    for s in (-.13,.13):
        q.tube((u+s,0.,1.29),(u+s,.1,.36),.008,'Stahl dunkel',n=3)
    q.block(u,.1,.35,.34,.13,.03,m)
b.draw('Spielplatz',0,0,0)

group('15  •  Maxisee')


def tretboot(p, x, d, turn, m):
    """A pedal boat with two people under its little roof."""
    q = Plot(p,x,d,SEE,turn)
    rumpf(q,[(-.72,.04,-.02,.05,.18),(-.4,.36,-.05,.05,.17),(.5,.38,-.05,.05,.17),(.7,.3,-.02,.05,.17)],m,'Putz weiß','Putz weiß')
    for v in (-.15,.15):
        q.block(.16,v,.24,.2,.2,.14,m)
        kopfchen(q,.12,v,.24,hand.choice(sommer))
    for u in (-.16,.4):
        for v in (-.27,.27):
            q.vertical(u,v,.16,.76,.014,'Stahl weiß',n=4)
    q.block(.12,0.,.775,.74,.68,.03,m)


def schwanenboot(p, x, d, turn, k=1.):
    """A pedal boat in the shape of a swan."""
    q = Plot(p,x,d,SEE,turn,k)
    rings(q,[[(u+a*cos(j*tau/14),c*sin(j*tau/14),z) for j in range(14)] for u,a,c,z in ((0.,.66,.34,-.05),(0.,.8,.44,.12),(-.02,.8,.44,.3),(-.06,.7,.38,.4))],'Schwan')
    for s in (-1,1):                         # raised wings, a seat between them
        rings(q,[[(u+a*cos(j*tau/10),s*v+.05*sin(j*tau/10),z) for j in range(10)] for u,a,v,z in ((-.1,.54,.35,.34),(-.17,.5,.41,.5),(-.32,.34,.44,.62),(-.56,.07,.42,.7))],'Schwan')
        kopfchen(q,-.02,s*.14,.36,hand.choice(sommer))
    schlauch(q,spline([(.62,0.,.24),(.86,0.,.5),(.78,0.,.84),(.66,0.,1.12),(.8,0.,1.34),(.98,0.,1.28)],4),[.15-.075*min(1.,i/9) for i in range(21)],'Schwan',9)
    q.tube((.98,0.,1.28),(1.18,0.,1.2),.06,'Signalorange',.02,7)
    for s in (-1,1):
        q.block(.95,s*.066,1.33,.05,.02,.04,'Pupille')


def schwan(p, x, d, turn, k=1.):
    q = Plot(p,x,d,SEE,turn,k)
    rings(q,[[(u+a*cos(j*pi/4),c*sin(j*pi/4),z) for j in range(8)] for u,a,c,z in ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],'Schwan')
    schlauch(q,[(.14,0,.08),(.2,0,.2),(.17,0,.31),(.2,0,.37),(.28,0,.35)],.026,'Schwan',6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'Signalorange',.006,n=5)


def ente(p, x, d, turn, k=.7):
    q = Plot(p,x,d,SEE,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),c*sin(j*pi/3),z) for j in range(6)] for u,a,c,z in ((0.,.13,.07,-.02),(0.,.18,.09,.05),(-.04,.13,.07,.12),(-.12,.03,.02,.15))],hand.choice(('8a6a4c','a99a86','6f5b48')))
    q.tube((.12,0,.08),(.16,0,.22),.035,hand.choice(('2f6b4a','6f5b48')),.04,6)
    q.tube((.18,0,.21),(.26,0,.2),.02,'e0a93c',.01,5)


p = city_parts()
steg = Plot(p,5.9,-15.2,0.,.12)              # the landing stage of the pedal boats
for i in range(22):
    steg.block(-.16*i,0.,-.03,.145,1.,.045,'Holz')
for i in range(4):
    for s in (-1,1):
        steg.vertical(-.2-1.05*i,s*.46,-1.1,.24,.045,'Holz dunkel',n=6)
steg.block(.6,1.25,.62,1.3,1.,1.2,'Putz weiß')
for i in range(6):
    steg.block(.06+.215*i,.73,.62,.11,.03,1.16,'Signalblau')
tafel(Plot(steg,.6,.75),0.,.62,.7,.4,'Fenster hell',-.045)
satteldach(Plot(steg,.6,1.25),1.3,1.,1.22,.4,'Signalrot','Putz weiß',.12)
for u,v,turn,m in ((-1.3,-.95,1.6,'Signalrot'),(-2.4,-.95,1.55,'Signalgelb'),(-1.1,1.,-1.6,'Signalgrün')):
    tretboot(p,*steg.point(u,v)[:2],turn+.12,m)
schwanenboot(p,*steg.point(-2.9,1.15)[:2],-1.45)
for x,d,turn,m in ((-12.2,-9.6,.5,'Signalrot'),(-8.4,-22.6,2.7,'Signalgelb'),(-4.6,-13.4,-.35,'Signalblau')):
    tretboot(p,x,d,turn,m)
schwanenboot(p,-9.6,-13.2,2.75,1.1)
schwanenboot(p,-13.6,-21.4,.5,1.1)
for x,d,turn in ((-2.6,-25.6,.4),(-1.8,-24.9,.2),(-16.2,-12.2,2.8),(-11.8,-26.6,3.)):
    schwan(p,x,d,turn,hand.uniform(1.15,1.35))
for i in range(15):
    x, d = hand.choice(((-6.4,-27.2),(-16.6,-16.6),(1.6,-18.6)))
    ente(p,x+hand.uniform(-.8,.8),d+hand.uniform(-.6,.6),hand.uniform(0.,tau),hand.uniform(.65,.8))
p.draw('Boote und Schwäne',0,0,0)

FX, FD = -11.8, -17.4                        # the fountain
b = city_parts()
for i in range(12):
    a = tau*i/12
    bahn_ = [(FX+(.3+1.15*t)*cos(a),FD+(.3+1.15*t)*sin(a),SEE+.02+4.4*t*(1-t)*.62) for t in (j/7 for j in range(8))]
    schlauch(b,bahn_,[.02+.016*j/7 for j in range(8)],'Gischt',4)
for r_,h in ((1.62,.012),(.5,.02)):
    b.face([(FX+(r_+.12*sin(5*a))*cos(a),FD+(r_+.12*sin(7*a))*sin(a),SEE+h) for a in (tau*i/30 for i in range(30))],'Gischt')
b.draw('Fontäne',0,0,0)
bd.plume('Fontäne',FX,FD,SEE,4.3,mouth=.1,lean=.07,wide=.085,haze=.02,paint=False)


# --- Trees -----------------------------------------------------------------------------------------

group('22  •  Bäume')
crowns = Batch([foliage('Laub '+h,h) for h in ('2b462b','3a5a31','517a38','6d9540','92aa4b','4a6e44','7b9e55','a2b664','c2c878','5a2f35','7c4048','9c5a55')])
twigs, wood = city_parts(), Random(1812)
linde, platane, weide, blutbuche, ahorn = (0,1,2,3), (1,2,3,4), (5,6,7,8), (9,9,10,11), (0,1,5,2)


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


def altbaum(x, d, h, weit=1., shade=platane, dicht=1., blatt=.62, n=13, rinde='Platanenrinde'):
    """An old park tree: a thick trunk, limbs that reach far out and a crown in separate clouds."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    a0, fork = wood.uniform(0,tau), (x+.03*h,d,z+.24*h)
    twigs.tube((x,d,z-.15),(x,d,z+.05*h),.066*h,rinde,.044*h,8)
    twigs.tube((x,d,z+.05*h),fork,.044*h,rinde,.038*h,8)
    wolken = [(0.,.1,.86)]+[(tau*i/5+.3,.27,.72) for i in range(5)]+[(tau*i/8,.4,.5+.06*(i%2)) for i in range(8)]+[(tau*i/4+.8,.17,.58) for i in range(4)]
    for a,w,e in wolken:
        a, w = a+a0+wood.uniform(-.2,.2), w*h*weit*wood.uniform(.9,1.1)
        c = x+w*cos(a), d+w*sin(a), z+h*(e+wood.uniform(-.03,.03))
        knie = x+.5*w*cos(a+.2), d+.5*w*sin(a+.2), z+h*(.26+.42*(e-.26))
        twigs.tube(fork,knie,.027*h,rinde,.018*h,5)
        twigs.tube(knie,c,.018*h,rinde,.006*h,5)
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
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for i in range(wood.randint(7,11)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],wood.choice(weide))
            q = e
    span.finish()


def kopfweide(x, d, h):
    """A pollard willow: a bare trunk with a shock of young branches."""
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x+.02*h,d,z+.42*h),.034*h,'Rinde',.046*h,6)
    for j in range(11):
        a, w = 2.4*j, .28*h*sqrt(j/11)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.82-1.1*w/h+wood.uniform(-.05,.05))),.19*h,.19*h,weide,9,.7)
    span.finish()


def busch(x, d, r, shade=None):
    z = gelaende(x,d)
    span = TreeSpan(x,d,z,crowns,twigs)
    shade = shade or wood.choice((linde,weide,ahorn))
    for j in range(12):
        a, w = 2.4*j, .74*r*sqrt(j/12)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+r*(.78-.62*(w/r)**2+wood.uniform(-.08,.08))),.44*r,.4*r,shade,11,.62)
    span.finish()


def hain():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def zu_nah(x, d, r):
    """No tree on water, paths, rails, playground or houses, and none in front of the elephant."""
    if float(see(x,d)) > -.6 or any(w.near(x,d) < o+.3*r+.12 for w,o in WEGE) or GLEIS.near(x,d) < .5+.4*r:
        return True
    if abs(kanal(x,d)) < KW+1.3+.4*r or (abs(x-PX) < 5.6 and abs(d-PD) < 3.6):
        return True
    for q,w,v0,v1 in ((E,(-8.,14.),-4.8,5.4),(S,(-4.2,4.2),-3.4,3.),(Plot(None,15.9,7.9,0.,-.1),(-6.4,6.4),-3.2,3.),(Plot(None,22.8,12.6,0.,-.1),(-5.,5.),-2.8,2.8)):
        u, v = ((x-q.at[0])*q.c+(d-q.at[1])*q.s)/q.k**2, ((d-q.at[1])*q.c-(x-q.at[0])*q.s)/q.k**2
        if w[0]-.4*r < u < w[1]+.4*r and v0-.4*r < v < v1+.4*r:
            return True
    return False


for x,d,h,weit,ton_ in ((-18.6,-42.4,6.6,1.05,platane),(20.2,-44.6,6.8,1.05,linde),(-21.8,-28.6,5.8,1.05,linde),(23.6,-24.4,6.,1.05,platane),(20.8,-23.6,4.2,1.,blutbuche)):
    altbaum(x,d,h,weit,ton_,1.,.54,15)
hain()
for x,d,h,weit,ton_ in ((-22.6,-14.,5.4,1.05,platane),(8.9,-19.9,4.,1.,platane),(22.6,-13.,4.8,1.,linde),(-20.6,-8.2,3.8,1.,blutbuche),(18.4,-.6,3.4,1.,linde),(24.,-1.,3.8,1.,platane),
                       (-21.8,3.8,3.8,1.,linde),(-7.6,7.4,2.6,1.,ahorn)):
    altbaum(x,d,h,weit,ton_,.8)
hain()
trauerweide(-19.4,-18.6,4.2,.16)
trauerweide(.8,-29.1,3.3,-.12)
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


mittel, fern = dict(sprigs=24,n=12,leaf=.72), dict(sprigs=20,n=10,leaf=.74,spread=1.15)
streuen(9,9.,28.,13.2,17.6,2.,2.8,**mittel)
streuen(9,1.,9.,11.,17.4,1.7,2.5,**mittel)
streuen(8,-30.,-15.6,-3.,12.,2.2,3.2,**mittel)
streuen(5,-13.,-5.,8.6,14.6,1.2,1.7,**mittel)
hain()
for s in (-27.,-24.2,-21.6,-19.2,-16.4,-13.8,-11.4,-8.2):                         # pollard willows along the far bank
    x, d = am_kanal(s+r.uniform(-.4,.4),KW+1.5)
    kopfweide(x,d,r.uniform(1.2,1.6))
streuen(18,-30.,-4.,24.,56.,1.,1.6,kopfweide,ok=lambda x,d: kanal(x,d) > 5. and LIPPE.near(x,d) > 1.1 and hypot(x-CX,d-CD) > 3.4)
streuen(9,-33.,-20.,50.,59.,1.3,1.9,ok=lambda x,d: LIPPE.near(x,d) > 1.1,**fern)
streuen(12,-30.,6.,34.,58.,1.1,1.7,ok=lambda x,d: kanal(x,d) > 6. and LIPPE.near(x,d) > 1.1 and hypot(x-CX,d-CD) > 3.,**fern)
for a in (.2,.9,2.4,3.3,4.2,5.5):
    baum(CX+3.1*cos(a),CD+3.6*sin(a),r.uniform(1.1,1.6),**fern)
hain()
for x,d,r_ in ((8.5,9.8,.6),(-9.,3.,.5),(-17.6,5.6,.6),(9.2,-22.8,.6),(12.4,-26.4,.7),(16.6,-26.8,.6),(-16.6,-31.6,.6),(-19.,-24.4,.6),(12.2,-13.4,.5),(19.8,-13.6,.6),(8.6,-9.6,.5)):
    busch(x,d,r_)
hain()


# --- Perennials ---------------------------------------------------------------------------------------

group('23  •  Stauden')
PAL = ['4f7d39','6f9943','5d8a4a','8aa85a']
ARTEN = {}
for art,form,h,toene in (('Salbei','kerze',.56,('5a45b0','7660c8','483894')), ('Federgras','gras',.66,('efdfb2','dcc78e','cbb074')), ('Sonnenhut','scheibe',.5,('f5b426','f9cb4a','e89a1e')),
                         ('Igelkopf','scheibe',.54,('dd6aa2','ea8fba','c44f8a')), ('Aster','scheibe',.44,('f8f4ec','ece4f4','fdfaf2')), ('Rittersporn','kerze',.62,('3e64c8','5f86dc','2f4fae')),
                         ('Sonnenbraut','scheibe',.5,('cf3f28','e4602a','aa3024')), ('Fetthenne','kissen',.4,('b8566c','cb7482','a04458')), ('Taglilie','scheibe',.52,('f28a28','f7a63c','dc6e1e')),
                         ('Katzenminze','kissen',.38,('9b8ede','b3a8ea','8374c8')), ('Rutenhirse','gras',.62,('a9b87c','c2ae78','8fa468'))):
    ARTEN[art] = form, h, range(len(PAL),len(PAL)+3)
    PAL += toene
stauden = Batch([foliage(f'Staude {i:02d}',h) for i,h in enumerate(PAL)])
FOLGE = ('Salbei','Sonnenhut','Igelkopf','Federgras','Sonnenbraut','Katzenminze','Aster','Taglilie','Rittersporn','Fetthenne','Rutenhirse')
BAENDER = [-33.6]
for w in (1.5,1.8,1.4,2.,1.6,2.1,1.7,2.2,1.8,2.3,1.9,2.4,2.3):
    BAENDER.append(BAENDER[-1]-w)


def schwung(x):
    """The curve that all ribbons follow."""
    return 1.7*sin(.16*x+.6)+.7*sin(.33*x-1.1)+.05*x


def staude(x, d, art):
    """One clump: a few flowers of its kind over a tuft of leaves."""
    form, h, toene = ARTEN[art]
    h *= wood.uniform(.8,1.12)
    p = xyz(x,d,gelaende(x,d))
    a = wood.uniform(0,pi)
    e = xyz(cos(a),.6*sin(a),.25)*wood.uniform(.12,.17)
    f = xyz(-.7*sin(a),.7*cos(a),.7)*wood.uniform(.1,.15)
    stauden.face([p+up*.36*h-e,p+up*.36*h-f,p+up*.36*h+e,p+up*.36*h+f],wood.randrange(4))
    if form == 'kerze':
        for _ in range(4):
            q = p+xyz(wood.uniform(-.13,.13),wood.uniform(-.13,.13),0)
            k, w = h*wood.uniform(.82,1.1), xyz(wood.uniform(.04,.055),wood.uniform(-.03,.03),0)
            lehne = xyz(wood.uniform(-.05,.05),wood.uniform(-.04,.04),0)
            stauden.face([q+up*.34*k,q+up*.55*k+w,q+up*k+lehne,q+up*.55*k-w],wood.choice(toene))
    elif form == 'gras':
        for i in range(5):
            t = 1.26*i+a
            aus, w = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)*.022+xyz(.02,0,0)
            k = h*wood.uniform(.8,1.1)
            stauden.face([p+up*.1*k,p+up*.66*k+aus*.07-w,p+up*k+aus*wood.uniform(.14,.24),p+up*.66*k+aus*.07+w],wood.choice(toene))
    else:
        n, r_ = (4,.085) if form == 'kissen' else (3,.078)
        for _ in range(n):
            q = p+xyz(wood.uniform(-.13,.13),wood.uniform(-.13,.13),h*wood.uniform(.78,1.06))
            t, k, n1, g = wood.uniform(0,pi), r_*wood.uniform(.8,1.2), wood.uniform(.35,.85), wood.uniform(-.35,.35)
            e, f = (xyz(a_,sqrt(1-n1*n1)*c_,n1*c_+g*a_)*k for a_,c_ in ((cos(t),sin(t)),(-sin(t),cos(t))))
            stauden.face([q-e,q-f,q+e,q+f],wood.choice(toene))


def im_feld(x, d):
    """Which species grows here, or None on paths and in the gaps between two ribbons."""
    c = d-schwung(x)
    if c > BAENDER[0] or c < BAENDER[-1] or any(w.near(x,d) < o+.16 for w,o in WEGE[1:4]):
        return None
    k = next(i for i in range(len(BAENDER)-1) if c > BAENDER[i+1])
    a, b_ = BAENDER[k], BAENDER[k+1]
    if min(a-c,c-b_) < .07:
        return None
    laenge = 9.5+3.*sin(2.3*k)
    i = int((x+60.+4.7*k+.9*(c-a))//laenge)
    return FOLGE[(4*k+3*i)%len(FOLGE)]


for _ in range(18200):
    d = wood.uniform(-60.,-31.)
    x = wood.uniform(-1.,1.)*(22.8+.09*(d+30.))
    if art := im_feld(x,d):
        staude(x,d,art)
stauden.flush('Quayside planting • Stauden')['breeze'] = .24


# --- Ships, animals and small things -------------------------------------------------------------------

group('24  •  Kanal und Auen')


def auf_kanal(b, s, o, turn=0., k=1.):
    """Axes on the water of the canal: u leads east, away from the viewer."""
    x, d = am_kanal(s,o)
    return Plot(b,x,d,WASSER+float(basis(d)),atan2(KS,1.)+turn,k)


def frachter(b, s, o, lang, turn=0., k=1.25):
    """A motor barge that carries coal. The bow points along -u, the wheelhouse stands at the stern."""
    q, h = auf_kanal(b,s,o,turn,k), lang/2
    rumpf(q,[(-h,.08,-.05,.12,.42),(-h+.3,.32,-.1,.08,.38),(-h+.8,.5,-.1,.05,.32),(-h+1.4,.52,-.1,.05,.29),(h-1.1,.52,-.1,.05,.29),(h-.4,.48,-.1,.05,.32),(h,.34,-.05,.08,.36)],
          'Rumpf schwarz','Unterwasser','Stahl dunkel')
    for v in (-.42,.42):
        q.block(-.1*h,v,.36,1.5*h,.03,.16,'Signalrot')
    for u in (-.85*h,.65*h):
        q.block(u,0.,.36,.03,.86,.16,'Signalrot')
    for i in range(5):                       # heaps of coal in the hold
        lathe(q,(-.7+.3*i)*h,0.,[(.3,.52),(.42,.38),(.5+.03*(i%2),.08)],'Kohle',9,.3*i,stretch=.78)
    q.block(-.1*h,0.,.33,1.5*h,.82,.04,'Kohle')
    q.block(h-.72,0.,.42,.86,.76,.22,'Stahl weiß')
    q.block(h-.72,0.,.54,.94,.84,.03,'Signalblau')
    q.block(h-.66,0.,.68,.46,.58,.26,'Stahl weiß')
    for r_,breit in seiten(Plot(q,h-.66,0.),.46,.58):
        for a in (-.5,.5):
            tafel(r_,a*.48*breit,.64,.38*breit,.12,'Fenster hell',-.008)
    q.block(h-.66,0.,.825,.58,.7,.03,'Signalblau')
    q.vertical(h-.5,0.,.82,1.16,.01,'Stahl weiß',n=4)
    q.vertical(-h+.55,0.,.3,.85,.012,'Stahl weiß',n=4)
    q.block(-h+.55,0.,.86,.045,.045,.045,'Lampenkopf')


def yacht(b, s, o, turn, k=1., m='Stahl weiß'):
    q = auf_kanal(b,s,o,turn,k)
    rumpf(q,[(-.95,.03,0.,.1,.3),(-.5,.24,-.03,.06,.26),(.4,.29,-.03,.06,.22),(.9,.24,-.02,.07,.22)],m,'Signalblau','Holz')
    q.block(.05,0.,.31,.86,.38,.18,'Stahl weiß')
    for r_,breit in seiten(Plot(q,.05,0.),.86,.38):
        tafel(r_,0.,.27,breit-.12,.09,'Fenster',-.008)
    q.block(.12,0.,.415,.8,.44,.03,'Stahl weiß')


b, gischt = city_parts(), city_parts()
for s,o,lang,turn in ((-9.2,.1,6.4,pi),(-28.,-.3,6.,0.),(21.,.2,6.4,pi)):
    frachter(b,s,o,lang,turn)
    q = auf_kanal(gischt,s,o,turn,1.25)
    for j in range(40):                      # broken wash along the hull and astern
        u, v = hand.uniform(-.5,1.2)*lang, hand.choice((-1,1))
        v = v*(.55+max(0.,u/lang+.5)*.2)+hand.uniform(-.07,.07)
        l, w = hand.uniform(.1,.3), hand.uniform(.012,.035)
        if u < .5*lang or hand.random() < .8:
            v = v if u < .5*lang else hand.uniform(-.5,.5)
            q.face([(u-l,v,.032),(u,v-w,.032),(u+l,v+.3*w,.032),(u,v+w,.032)],'Gischt')
yacht(b,-18.6,.7,pi,1.15)
yacht(b,-23.2,-.6,.05,1.,'Signalblau')
b.draw('Frachter',0,0,0)
gischt.draw('Kielwasser',0,0,0).visible_shadow = False


def rind(b, x, d, turn, k, m, fleck, grast):
    """A cow, black and white or red."""
    q = Plot(b,x,d,gelaende(x,d),turn,k)
    for u in (-.21,.19):
        for v in (-.07,.07):
            q.vertical(u,v,0.,.26,.03,m,n=4)
    leib = [(-.31,.05,.07,.37),(-.26,.12,.13,.36),(0.,.13,.15,.35),(.2,.11,.13,.37),(.3,.06,.08,.41)]
    rings(q,[[(u,w*cos(j*pi/4),z+t*sin(j*pi/4)) for j in range(8)] for u,w,t,z in leib][::-1],m)
    a = hand.uniform(-.27,-.16)
    for a,c in ((a,a+hand.uniform(.08,.17)),(.03+hand.uniform(-.03,.04),hand.uniform(.12,.2))):
        rings(q,[[(u,.139*cos(j*pi/4),.355+.158*sin(j*pi/4)) for j in range(8)] for u in (c,a)],fleck)
    z = .2 if grast else .55
    q.tube((.27,0.,.42),(.41,0.,z),.065,fleck,.055,6)
    q.tube((.4,0.,z+.02),(.54,0.,z-.06),.055,m,.034,6)


def storch(b, x, d, z, turn, k=1.):
    """A white stork, black at the wing tips, on red legs."""
    q = Plot(b,x,d,z,turn,k)
    for v in (-.025,.025):
        q.vertical(0.,v,0.,.24,.011,'Signalrot',n=4)
    rings(q,[[(u,w*cos(j*pi/3),z_+t*sin(j*pi/3)) for j in range(6)] for u,w,t,z_ in ((-.17,.02,.03,.24),(-.05,.06,.065,.27),(.08,.05,.06,.3),(.14,.02,.03,.34))][::-1],'Schwan')
    rings(q,[[(u,w*cos(j*pi/3),z_+t*sin(j*pi/3)) for j in range(6)] for u,w,t,z_ in ((-.24,.02,.015,.235),(-.09,.064,.04,.262))][::-1],'Pupille')
    q.tube((.11,0.,.33),(.17,0.,.49),.028,'Schwan',.022,5)
    lathe(q,.18,0.,[(.46,.015),(.49,.035),(.53,.03),(.55,.008)],'Schwan',6)
    q.tube((.19,0.,.5),(.38,0.,.45),.016,'Signalorange',.004,4)


b, r = city_parts(), Random(49)
fell = (('f3eee2','2c2a2a'),('f3eee2','2c2a2a'),('2c2a2a','f3eee2'),('8d4d36','f0e4d2'),('7f4632','7f4632'))
HERDE = []
for hx,hd,n in ((-10.2,29.6,7),(-19.6,22.4,7),(-26.8,36.,7),(-14.4,42.8,7),(-6.4,31.6,4),(-22.4,47.,6)):
    for _ in range(40*n):
        x, d = hx+r.uniform(-2.8,2.8), hd+r.uniform(-2.6,2.6)
        if n and kanal(x,d) > 3.4 and LIPPE.near(x,d) > 1.5 and hypot(x-CX,d-CD) > 3.8 and all(hypot(x-a,d-c) > 1. for a,c in HERDE) and all(hypot(x-e,d-f) > .6 for e,f,_ in STAND):
            HERDE.append((x,d))
            rind(b,x,d,r.uniform(0.,tau),r.uniform(1.1,1.25)*(1.-.013*max(0.,d-24.)),*r.choice(fell),r.random() < .6)
            n -= 1
b.draw('Rinder in den Lippeauen',0,0,0)
b = city_parts()
NX, ND = -10.4, 27.4                         # a nest on its pole
z = gelaende(NX,ND)
b.vertical(NX,ND,z,z+2.3,.06,'Holz dunkel',.045,7)
for a in (.3,1.9,3.4,4.9):
    b.tube((NX,ND,z+2.02),(NX+.28*cos(a),ND+.28*sin(a),z+2.28),.02,'Holz dunkel',n=4)
lathe(b,NX,ND,[(z+2.26,.25),(z+2.32,.4),(z+2.46,.43),(z+2.47,.27),(z+2.42,.08)],'Reisig',12)
storch(b,NX-.1,ND,z+2.42,pi+.3,1.35)
storch(b,NX+.16,ND+.1,z+2.42,.4,1.25)
for x,d,turn in ((-20.4,29.4,.3),(-21.6,30.2,2.6),(-12.9,32.4,3.3),(-8.4,34.8,.4),(-9.4,36.2,2.8),(-16.3,27.6,.9)):
    if LIPPE.near(x,d) > .9:
        storch(b,x,d,gelaende(x,d),turn,1.1)
b.draw('Störche',0,0,0)
r = Random(12)
for s in schritte(2.,LIPPE.length-6.,.42):   # reeds along the river
    for seite in (-1,1):
        if sin(.9*s+2.*seite)+r.uniform(-1.,1.) < -.2:
            continue
        x, d, _ = LIPPE.at(s,seite*r.uniform(.66,.98))
        for _ in range(9):
            a, c, h = x+r.uniform(-.34,.34), d+r.uniform(-.2,.2), r.uniform(.24,.52)
            root, w = xyz(a,c,gelaende(a,c)), xyz(1,r.uniform(-.6,.6),0)*.035
            crowns.face([root-w,root+w,root+up*h+xyz(r.uniform(-.1,.14),0,0)],r.choice((2,3,4,6,7)))
for x,d in see.aussen(-.14):                 # and at the lake
    if r.random() < (.12 if x > 1. and d > -20. or d > -7.6 else .62):
        for _ in range(12):
            a, c, h = x+r.uniform(-.34,.34), d+r.uniform(-.26,.26), r.uniform(.3,.72)
            root = xyz(a,c,max(SEE,gelaende(a,c))-.05)
            bend, w = xyz(r.uniform(-.1,.14),r.uniform(-.08,.08),0), xyz(1,r.uniform(-.6,.6),0)*.024
            crowns.face([root-w,root+w,root+up*h+bend],r.choice((3,4,6,7,8)))
crowns.flush('Crown clusters • Schilf')['breeze'] = .3
b = city_parts()
for hx,hd,n in ((-16.6,-20.4,26),(-14.4,-25.2,20),(-1.6,-27.2,10),(4.2,-17.8,12)):       # water lilies
    for _ in range(n):
        x, d, w = hx+r.gauss(0.,.75), hd+r.gauss(0.,.6), r.uniform(.13,.24)
        if float(see(x,d)) < .75:
            continue
        a = r.uniform(0.,tau)
        b.face([(x+w*cos(a+t),d+w*sin(a+t),SEE+.022+.004*r.random()) for t in (5.6*i/9 for i in range(10))]+[(x,d,SEE+.022)],'Seerosenblatt')
        if r.random() < .3:
            lathe(b,x,d,[(SEE+.03,.02),(SEE+.09,.085),(SEE+.12,.05)],r.choice(('f8e9ee','ec9bb8','fbf5ea')),7)
b.draw('Seerosen',0,0,0)

group('25  •  Haltepunkt, Loren und Fahnen')
b = city_parts()
HS = GLEIS.s[min(range(len(GLEIS.p)),key=lambda i: abs(GLEIS.p[i][0]-17.8))]
x, d, h = GLEIS.at(HS,.98)
H = Plot(b,x,d,0.,h-pi)                      # the halt of the park railway
H.block(0.,0.,.08,4.8,1.1,.2,'Pflaster')
H.block(0.,-.485,.185,4.76,.1,.02,'Putz weiß')
for u in (-1.2,1.2):
    for v in (-.12,.36):
        H.vertical(u,v,.17,1.3,.045,'Holz dunkel',n=6)
H.block(0.,.36,.72,2.4,.05,.8,'Holz')
H.block(0.,.2,.38,2.,.22,.05,'Holz dunkel')
satteldach(Plot(H,0.,.12),2.9,1.1,1.28,.36,'Signalrot','Holz',.12)
for u in (-2.1,2.1):
    H.vertical(u,.3,.17,1.36,.03,'Stahl dunkel',n=6)
    H.block(u,.3,1.2,.62,.04,.26,'Signalblau')
    H.block(u,.275,1.2,.42,.01,.05,'Putz weiß')
for x,d,turn,voll in ((15.2,4.55,.03,False),(17.,4.6,.03,True),(18.8,4.65,.03,False)):    # wagons that once ran underground
    q = Plot(b,x,d,.03,turn,1.1)
    for v in (-.16,.16):
        q.block(0.,v,.03,1.7,.04,.05,'Stahl')
    for u in (-.3,.3):
        for v in (-.2,.2):
            rad(Plot(q,0.,0.,.05),u,v,.11)
    q.block(0.,0.,.2,.92,.3,.06,'Stahl dunkel')
    rings(q,[[(a*w,c*t,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w,t in ((.22,.4,.2),(.4,.54,.32),(.68,.56,.33))],'Rost')
    if voll:
        lathe(q,0.,0.,[(.66,.52),(.8,.34),(.88,.08)],'Kohle',10,stretch=.62)
    else:                                    # today most of them carry flowers
        for _ in range(46):
            a, w = hand.uniform(0.,tau), sqrt(hand.random())
            u, v = .5*w*cos(a), .28*w*sin(a)
            k = hand.uniform(.05,.085)
            q.block(u,v,.7+.12*(1-w*w)+hand.uniform(-.02,.03),k,k,k,hand.choice(('Hecke','Hecke','d8412f','f4c534','f7efdf','e07a9c')))
b.draw('Haltepunkt und Loren',0,0,0)

b = city_parts()
def hamm(i, j):
    """Gold with a chequered bar of silver and red, the arms of the counts of the Mark."""
    return 'Signalgelb' if j in (0,1,5,6) else ('Signalrot','Putz weiß')[(i+j)%2]


def land_nrw(i, j):
    return ('Signalrot','Signalrot','Signalrot','Putz weiß','Putz weiß','Signalgrün','Signalgrün')[j]


def bund(i, j):
    return ('Signalgelb','Signalgelb','Signalrot','Signalrot','Signalrot','Pupille','Pupille')[j]


for i,(x,d,h,muster) in enumerate(((7.2,5.4,3.1,hamm),(8.05,5.9,3.1,land_nrw),(8.9,6.4,3.1,bund))):
    z = gelaende(x,d)
    b.vertical(x,d,z,z+h,.03,'Stahl weiß',.018,6)
    lathe(b,x,d,[(z+h,.03),(z+h+.05,.045),(z+h+.1,.01)],'Signalgelb',7)
    tuch, l, w = city_parts(), 1.05, .72

    def am_mast(i_, j_):
        u = i_/12
        return x+.02+u*l*.95,d-.32*u*l+.085*sin(5.2*u+i)*u,z+h-.06-w+w*j_/7-.13*l*u*u
    for i_ in range(12):
        for j_ in range(7):
            tuch.face([am_mast(i_,j_),am_mast(i_+1,j_),am_mast(i_+1,j_+1),am_mast(i_,j_+1)],muster(i_,j_))
    tuch.draw('Fahne',0,0,0)['breeze'] = 1.
b.draw('Fahnenmasten',0,0,0)

wiese = Batch([foliage('Wiesenblume '+h,h) for h in ('fbf6ea','f4d34c','f3ead6','d9b7d8')])
for _ in range(7000):                        # daisies and buttercups in drifts
    x, d = wood.uniform(-23.,25.), wood.uniform(-34.,16.)
    if sin(.6*x+.3*d)+sin(.41*d-.7*x)+wood.uniform(-1,1) < .4 or d-schwung(x) < -32.8 or zu_nah(x,d,0.) or hypot(x-H.at[0],(d-H.at[1])*2.) < 2.8:
        continue
    c, k = xyz(x,d,gelaende(x,d)+.045), wood.uniform(.03,.05)
    wiese.face([c+xyz(cos(t),sin(t),.2)*k for t in (0.,1.57,3.14,4.71)],wood.choice((0,0,1,1,2,3)))
wiese.flush('Ground cover • Wiesenblumen')


# --- Visitors and light --------------------------------------------------------------------

group('26  •  Besucher und Licht')
r = Random(404)


def leute(weg, breit, count, a=0., c=1.):
    for _ in range(count):
        x, d, _ = weg.at(weg.length*(a+(c-a)*r.random()),r.uniform(-.75,.75)*breit)
        yield x, d, 0., r.choice((1,2,2,3))


vorn = [*leute(HAUPTWEG,.55,13,.1,.72),*leute(WEGE[2][0],.35,4,.1,.6),*leute(WEGE[3][0],.35,5,.1,.7)]
mitte_ = [*leute(RUNDWEG,.4,34),*leute(WEGE[4][0],.35,6,.05,.7),*leute(WEGE[6][0],.35,7,.05,.8),*leute(WEGE[7][0],.3,2,.2,.9)]
tor = [(*E.point(u,v)[:2],0.,n) for u,v,n in ((12.6,1.6,2),(12.8,-.6,1),(11.4,2.,3),(9.6,2.2,2),(8.2,1.9,2),(7.2,2.4,3),(5.4,2.9,2),(3.4,3.5,2),(1.6,3.4,1),(.4,3.6,3),(-2.6,3.3,2),(6.4,.4,2),(5.2,-.5,1),(-.2,-.5,2))]
wache = [(*H.point(u,v)[:2],0.,n) for u,v,n in ((-1.7,-.2,2),(-.5,-.24,3),(.6,-.2,1),(1.7,-.22,2))]
kinder = [(PX+u,PD+v,0.,n) for u,v,n in ((-3.6,-1.4,2),(-2.2,-1.9,1),(.2,-2.2,2),(2.,-1.6,1),(3.8,-1.7,2),(-4.2,.6,1),(1.9,1.2,2),(4.4,1.2,1))]
strollers('Besucher zwischen den Stauden',1,vorn,sommer,.52,ground=lambda x,d,z: gelaende(x,d)+.045)
strollers('Besucher am Maxisee',2,mitte_,sommer,.45,ground=lambda x,d,z: gelaende(x,d)+.045)
strollers('Besucher am Elefanten',3,tor,sommer,.43,ground=lambda x,d,z: .026)
strollers('Fahrgäste',4,wache,sommer,.42,ground=lambda x,d,z: .18)
strollers('Kinder auf dem Spielplatz',5,kinder,('d8412f','f4c534','2a5c9c','e07a9c','3f8a55','f7efdf'),.33,ground=lambda x,d,z: gelaende(x,d)+.045)
strollers('Aussicht auf dem Elefanten',6,[(*E.point(u,2.32)[:2],EM*RAND+.04,1) for u in (-5.3,-3.9,-2.1,-1.7,.4,1.9)],sommer,.4)
strollers('Bootsverleih',7,[(*Plot(None,5.9,-15.2,0.,.12).point(u,v)[:2],.0,1) for u,v in ((-.7,.2),(-2.1,-.22),(-2.9,.2))],sommer,.42)

b = city_parts()
for x,d,turn,m in ((.9,-2.9,.3,'Signalrot'),(3.5,-4.5,-.4,'Signalblau'),(4.7,-1.5,.7,'Signalgelb'),(7.3,-3.3,.2,'Putz weiß'),(12.6,-23.4,-.3,'Signalblau'),(15.6,-25.2,.4,'Signalrot'),
                   (18.4,-23.9,-.2,'Putz weiß'),(10.3,-24.6,.5,'Signalgelb'),(14.2,-21.9,.1,'Signalgrün'),(13.8,-1.2,.3,'Signalrot'),(16.6,-.9,-.3,'Signalblau'),(-19.4,-32.6,.4,'Signalrot')):
    q = Plot(b,x,d,gelaende(x,d),turn,1.1)   # picnics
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
for u,v,m in ((-6.1,3.25,'Signalrot'),(-5.1,3.65,'Putz weiß'),(-4.1,3.25,'Signalrot'),(-3.2,3.75,'Putz weiß'),(5.6,3.7,'Signalgelb'),(6.7,3.,'Putz weiß')):      # the café beside the legs
    q = Plot(b,*E.point(u,v)[:2],.03,0.,1.3)
    lathe(q,0.,0.,[(0.,.05),(.02,.02),(.14,.012)],'Stahl dunkel',6)
    lathe(q,0.,0.,[(.2,.15),(.22,.15)],'Putz weiß',10)
    q.vertical(0.,0.,.14,.66,.012,'Holz',n=4)
    lathe(q,0.,0.,[(.56,.42),(.567,.42),(.7,.02)],m,8)
    for a in (.4,2.2,4.1):
        q.block(.27*cos(a),.27*sin(a),.09,.1,.1,.03,'Holz')
        q.block(.32*cos(a),.32*sin(a),.16,.04,.04,.14,'Holz')
b.draw('Café am Elefanten',0,0,0)


def radler(b, x, d, h, m, k=1.6):
    q = Plot(b,x,d,gelaende(x,d)+.045,h,k)
    for u in (-.13,.13):
        ring = [(u+.075*cos(i*tau/10),0.,.075+.075*sin(i*tau/10)) for i in range(11)]
        for a,c in zip(ring,ring[1:]):
            q.tube(a,c,.007,'Stahl dunkel',n=3)
    for a,c in (((-.13,0.,.075),(0.,0.,.075)),((0.,0.,.075),(-.05,0.,.19)),((-.04,0.,.17),(.1,0.,.18)),((.1,0.,.2),(.13,0.,.075))):
        q.tube(a,c,.009,m,n=4)
    q.tube((-.05,0.,.2),(.02,0.,.34),.035,m,.045,6)
    q.vertical(.03,0.,.35,.41,.026,'ebad87',.022,6)
    q.tube((.02,0.,.31),(.1,0.,.22),.012,m,n=4)
    q.tube((-.04,0.,.19),(.03,0.,.09),.018,'293445',.012,4)


b = city_parts()
for weg,s,u,m,z in ((HAUPTWEG,19.,.2,'c8442f',0.),(HAUPTWEG,33.4,-.2,'3f6fa4',pi),(WEGE[4][0],9.,.1,'e2b23c',0.),(LEINPFAD,20.,.1,'c8442f',0.),(LEINPFAD,21.4,-.1,'f2ece0',0.),(LEINPFAD,31.,.1,'4f7d56',pi),(WEGE[6][0],14.,-.1,'3f6fa4',0.)):
    x, d, h = weg.at(s,u)
    radler(b,x,d,h+z,m,1.9 if d < -36. else 1.6)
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
for weg,w,h,schritt,seite,jede in ((RUNDWEG,.46,1.3,4.6,-1,1),(HAUPTWEG,.62,1.5,5.4,-1,1),(WEGE[2][0],.46,1.3,5.,-1,2),(WEGE[3][0],.46,1.3,5.,-1,2),(WEGE[4][0],.46,1.3,4.8,-1,2),
                                   (WEGE[5][0],.42,1.2,4.6,1,2),(WEGE[6][0],.44,1.2,4.8,-1,1),(LEINPFAD,.3,.9,5.,-1,3)):
    for i,s in enumerate(schritte(1.6,weg.length-1.2,schritt)):
        x, d, t = weg.at(s,seite*(w+.18))
        if not (-62. < d < 30.) or abs(x) > 27. or any(v is not weg and v.near(x,d) < o+.1 for v,o in WEGE) or GLEIS.near(x,d) < .7:
            continue
        laterne(p,x,d,h)
        if i%jede == 0 and abs(x) < 24. and d > -52.:
            lichter.append((x,d,gelaende(x,d)+.83*h,h))
        if weg is not LEINPFAD:
            x, d, t = weg.at(s+1.5,seite*(w+.26))
            if not any(v is not weg and v.near(x,d) < o+.4 for v,o in WEGE) and GLEIS.near(x,d) > .9:
                bank(p,x,d,t+(pi if seite > 0 else 0.),1.25)
for x,d in ((-15.6,-38.),(-8.6,-41.2),(-2.4,-38.4),(-12.4,-48.4),(-4.6,-48.8),(.6,-55.4),(13.6,-38.4),(17.6,-47.),(11.4,-51.)):      # low lights among the perennials
    laterne(p,x,d,1.05)
    lichter.append((x,d,gelaende(x,d)+.9,1.05))
p.draw('Laternen und Bänke',0,0,0)
for x,d,z,h in lichter:
    licht('Laterne',x,d-.06,z,42.*h*h,.08)
for u,v,z,ziel,power in ((-4.6,6.6,.15,(-4.4,2.6,4.6),120.),(-.8,6.8,.15,(-.8,2.6,5.2),130.),(3.,6.6,.15,(2.6,2.6,4.8),110.),(7.6,4.6,.15,(4.,1.2,4.6),90.),(-1.,1.4,.3,(-1.,.2,2.9),40.),(-1.,3.4,.3,(-1.,.6,3.),30.)):
    strahler('Glaselefant • Strahler',E.point(u,v,z),E.point(*ziel),power,'ffce96',.4,1.7)
licht('Glaselefant • Rüssel',*E.point(12.2,0.,1.2),22.,.2,'ffd9a0')
for q,punkte in ((Plot(None,15.9,7.9,0.,-.1),(-4.2,0.,4.2)),(Plot(None,22.8,12.6,0.,-.1),(-1.8,))):
    for u in punkte:
        strahler('Zeche • Strahler',q.point(u,-4.1,.15),q.point(u,-2.35,2.2),52.,'ffc588',.35,1.9)
for u in (-2.4,0.,2.4):
    licht('Schmetterlingshaus',*S.point(u,-.4,1.2),13.,.3,'d8ffc0')
licht('Haltepunkt',*H.point(0.,-.1,1.05),12.,.12)
licht('Bootsverleih',*Plot(None,5.9,-15.2,0.,.12).point(.4,.2,1.1),12.,.12)
for u,v in ((-1.2,-2.6),(3.4,-1.5)):
    licht('Spielplatz',PX+u,PD+v,1.5,26.,.12)
licht('Fontäne',FX+.6,FD-1.3,.25,26.,.3,'bfe6ff')
licht('Schloss Oberwerries',CX-.4,CD-2.6,CZ+.9,26.,.2)
licht('Hindutempel',TEMPEL[0]-.2,TEMPEL[1]-2.6,float(town.base(TEMPEL[1]))+1.1,30.,.2)
print('Lampen',anzahl[0])
