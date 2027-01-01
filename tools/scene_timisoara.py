"""Timișoara. Victory Square from above the Opera, looking 197 degrees to the Orthodox cathedral, the Bega and the Banat plain.

The square narrows more than it does in life, so that both rows of palaces show: the Corso on the right is the west side.
The cathedral turns its entrance to the square, its altar lies south-south-west. The evening sun stands over Iosefin, on the right.
"""
from math import atan2, cos, exp, hypot, log, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 15.5, 185., 4.45
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))
eye = 0., -distance*cos(tilt)

import backdrop as bd  # reads the camera above
from city_plots import Plots, tramway
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

look, plots = Random(1919), Plots()

for name,tone,shade in (
        ('Piatră','eadfc8','cbb999'), ('Stuc','f7eedb','ddcfb4'), ('Soclu','b7aa98','978a79'), ('Bordură','ded5c6','bdb2a1'),
        ('Dale roz','bd9684','9f7a69'), ('Asfalt','77727a','5f5b63'), ('Trotuar','bdb0a0','a19484'), ('Alee','dcc9a6','c2ad8a'),
        ('Gazon','7a9e4b','587f38'), ('Fresc','eee8dc','d5cdbf'), ('Beton','bcb5ab','9e978e'), ('Bitum','8b858a','706b71'),
        ('Crem','f4e1b7','d9c08f'), ('Ocru','e9bc6c','c8954e'), ('Alb','f8f1e2','ded3be'), ('Roz','e5ab95','c5856f'), ('Verde','c0cfa4','9cb080'),
        ('Gri','cbc5bc','aba49b'), ('Bleu','b9cad1','90a5ae'), ('Piersică','efc39b','d19f75'), ('Nisip','dccaa6','bfa983'),
        ('Tablă gri','7c8791','616b75'), ('Tablă verde','6a9a86','4d7a69'), ('Tablă roșie','a24e3e','813a2e'), ('Tablă brună','74564a','5a4138')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))
city_paving(surface('Dale','cdbba2',.78,texture=('b2a088',(2.6,2.8,3.1),.008)),.56,.56,radians(-3.))
city_paving(surface('Pavaj','a99a8b',.8,texture=('8d7f72',(2.6,2.8,3.1),.008)),.4,.4,radians(-3.))
for name,tone,shade in (('Olane','b95a3c','8a3e2a'), ('Olane vechi','94573f','6d3d2d'), ('Olane deschise','c8784f','a0573a')):
    city_bond(surface(name,tone,.72,texture=(shade,(4,4,9),.006)),course=.09)
for name,tone,shade in (('Verde smalț','3d8a5c','285f42'), ('Galben smalț','e5b442','b98a2c'), ('Roșu smalț','b04a33','833323'), ('Țiglă albastră','4f7f9c','365c76')):
    city_bond(surface(name,tone,.34,texture=(shade,(4,4,9),.004)),course=.07)
surface('Nișă','a5683a',.8,texture=('87502c',(3.,3.,3.),.008))
surface('Aur','f0c25e',.28,.7)
surface('Fier','2f3336',.45,.4)
surface('Bronz','6b5743',.42,.5,('3f342a',(3.,3.,2.),.012))
surface('Inox','c9ced2',.25,.7)
surface('Spumă','eef5f5',.3)
zid = ('Crem','Ocru','Alb','Roz','Verde','Gri','Crem','Piersică','Bleu','Nisip','Alb')
tabla = ('Olane','Olane vechi','Olane','Olane deschise','Tablă gri','Olane vechi','Tablă roșie','Tablă brună')
camere = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','honey')


def straturi(m, other, period):
    """Rows of a second brick in an even rhythm up the wall."""
    nt = m.node_tree
    n, link = nt.nodes.new, nt.links.new
    bs, coords = nt.nodes['Principled BSDF'], nt.nodes['Texture Coordinate']
    split, wave, step, blend = n('ShaderNodeSeparateXYZ'), n('ShaderNodeMath'), n('ShaderNodeMapRange'), n('ShaderNodeMixRGB')
    scale = n('ShaderNodeMath')
    scale.operation, wave.operation = 'MULTIPLY', 'SINE'
    scale.inputs[1].default_value = 2*pi/period
    link(coords.outputs['Object'],split.inputs[0])
    link(split.outputs['Z'],scale.inputs[0])
    link(scale.outputs[0],wave.inputs[0])
    link(wave.outputs[0],step.inputs['Value'])
    step.inputs['From Min'].default_value, step.inputs['From Max'].default_value = -.1, .35
    link(step.outputs[0],blend.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
    blend.inputs[2].default_value = color(other)
    link(blend.outputs[0],bs.inputs['Base Color'])


straturi(surface('Cărămidă','e6b061',.8,texture=('cf9348',(2.2,2.4,3.),.012)),'b8653f',.155)


class Plot(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k, self.a = into, (x,d,z), scale, turn+getattr(into,'a',0.)
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def seen(self, least=.03):
        """Whether a wall along u shows its front to the camera."""
        x, d, _ = self.point(0,0,0)
        return (sin(self.a)*(eye[0]-x)-cos(self.a)*(eye[1]-d))/hypot(eye[0]-x,eye[1]-d) > least


def corp(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def lant(q, points, m, n=7):
    """A limb through (u, v, w, radius) points."""
    for a,b in zip(points,points[1:]):
        q.tube(a[:3],b[:3],a[3],m,b[3],n)


def geam(f, u, y, z, w, h, trim='Stuc', glass=None, rich=True):
    """A window with its frame. Rich ones have a lintel and a mullion."""
    k = .032
    f.face([(u-w/2-k,y-.012,z-k),(u+w/2+k,y-.012,z-k),(u+w/2+k,y-.012,z+h+k),(u-w/2-k,y-.012,z+h+k)],trim)
    f.face([(u-w/2,y-.024,z),(u+w/2,y-.024,z),(u+w/2,y-.024,z+h),(u-w/2,y-.024,z+h)],glass or look.choice(camere))
    if rich:
        f.block(u,y-.035,z+h+.05,w+.12,.07,.035,trim)
        f.block(u,y-.028,z+h/2,.018,.012,h,trim)


def bolta(q, u, w, spring, top, y, deep, m, steps=8):
    """The wall over a round-arched opening, from the spring of the arch to the top."""
    curve = [(u-w/2*cos(pi*i/steps),spring+w/2*sin(pi*i/steps)) for i in range(steps+1)]
    for (a,b),(c,e) in zip(curve,curve[1:]):
        q.face([(a,y,b),(c,y,e),(c,y,top),(a,y,top)],m)
        q.face([(c,y,e),(a,y,b),(a,y+deep,b),(c,y+deep,e)],m)


def acoperis(q, u0, u1, v0, v1, z, rows, ends, m, wall, lid=None):
    """A roof in courses of (rise, setback). An end of 0 stops at a fire wall, 1 makes a hip."""
    def ring(up, i):
        return [(u0+ends[0]*i,v0+i,z+up),(u1-ends[1]*i,v0+i,z+up),(u1-ends[1]*i,v1-i,z+up),(u0+ends[0]*i,v1-i,z+up)]
    for j,((a,i),(b,o)) in enumerate(zip(rows,rows[1:])):
        lo, hi = ring(a,i), ring(b,o)
        for k in range(4):
            bare = k%2 and not ends[k//2 == 0]
            q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],wall if bare else lid if lid and j == len(rows)-2 else m)
    q.face(ring(*rows[-1]),lid or m)


def sarpanta(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Olane', wall='Crem', o=.08):
    """A steep roof with its ridge along u. a and b are the lengths of the hips, 0 makes a gable."""
    v, top = (v0+v1)/2, z+rise
    low = z-o*rise/((v1-v0)/2)
    A, B = (o if a else 0.), (o if b else 0.)
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(u1-b,v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    if u1-b-u0-a > .1:
        q.block((u0+a+u1-b)/2,v,top+.01,u1-b-u0-a+.04,.07,.06,'Olane vechi' if m.startswith('Olane') else m)


def lucarna(q, u, v, z, w, h, deep, wall, roof, glass=None):
    """A gabled dormer whose front stands at v."""
    q.block(u,v+deep/2,z+h/2,w,deep,h,wall)
    geam(q,u,v,z+.12*h,.62*w,.72*h,'Stuc',glass,rich=False)
    e, up = .6*w, .55*w
    for s in (-1,1):
        a = [(u+s*e,v-.06,z+h-.04),(u,v-.06,z+h+up),(u,v+deep,z+h+up),(u+s*e,v+deep,z+h-.04)]
        q.face(a if s > 0 else a[::-1],roof)
    q.face([(u-w/2,v-.004,z+h),(u+w/2,v-.004,z+h),(u,v-.004,z+h+.88*up)],wall)


def semi(q, u, y, profile, m, n=8):
    """Half a turned shape that stands out from the wall at y."""
    circle = [(cos(pi+pi*i/n),sin(pi+pi*i/n)) for i in range(n+1)]
    rows = [[(u+r*c,y+r*s,z) for c,s in circle] for z,r in profile]
    for lo,hi in zip(rows,rows[1:]):
        for i in range(n):
            q.face([lo[i],lo[i+1],hi[i+1],hi[i]],m)
    q.face(rows[-1],m)


axis, flare, near = radians(-3.), tan(radians(8.5)), 5.
mouth = -8.6


def half(s):
    """Half the width of the square, s metres from the boulevard towards the Opera."""
    return 3.6+flare*s


def pt(t, s):
    """A point of the square: t metres right of its axis."""
    return .3+t*cos(axis)+s*sin(axis), mouth+t*sin(axis)-s*cos(axis)


def lat(side, o, s):
    """A point o metres behind the front of the palaces on one side."""
    return pt(side*(half(s)+o),s)


town = bd.City('Elisabetin',1716,near=near,far=104.,top=.42,level=0.,turn=.28,shrink=.4,cell=(7.6,6.4),storey=.42,
               pitch=.32,haze=(.03,.5),paint=60.,start=19.)


def soft(t, w):
    return t if t > 30*w else w*log(1+exp(t/w))


half_bega = 3.6


def bega(x):
    """Centre line of the canal."""
    return 15.4-.3*soft(-x-13.,3.)+.3*soft(x-22.,4.)


def sol(x, d):
    """Height of the ground."""
    return 0. if d < near else town.ground(x,d)


def foaie(name, points, z, m):
    """A sheet of ground through (x, d) points, anticlockwise from above."""
    mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


def banda(name, a, b, s0, s1, z, m, n=1):
    """A strip along the square between two shares of its half width."""
    p = city_parts()
    for i in range(n):
        u, v = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        p.face([(*pt(t*half(s),s),z) for t,s in ((a,v),(b,v),(b,u),(a,u))],m)
    ob = p.draw(name,0,0,0)
    return ob


group('09  •  Piața Victoriei')
foaie('Road bed',((-60,-66),(60,-66),(60,near),(-60,near)),-.02,'Asfalt')
foaie('Plain',[pt(t,s) for t,s in ((-half(47),47),(half(47),47),(half(0),-.1),(-half(0),-.1))],.0,'Dale')
for a in (-1,1):
    # Two bands of darker flags lead to the cathedral.
    for lo,hi in ((.335,.37),(.56,.6)):
        banda('Plain',*sorted((a*lo,a*hi)),0.,47.,.014,'Dale roz')
paturi = ((2.6,6.8),(7.7,12.1),(13.,17.),(21.1,24.),(29.4,33.8),(34.8,39.4),(40.4,45.6))
for s0,s1 in paturi:
    banda('Continuous park',-.29,.29,s0,s1,.03,'Gazon')

# Boulevard of King Ferdinand I with its tram line, and the forecourt.
foaie('Plain',[pt(t,s) for t,s in ((-60,-2.35),(60,-2.35),(60,-2.75),(-60,-2.75))],.03,'Trotuar')
foaie('Plain',[pt(t,s) for t,s in ((-4.6,-2.75),(4.6,-2.75),(3.6,-4.9),(-3.3,-4.9))],.02,'Dale')
for side in (-1,1):
    foaie('Continuous park',[pt(4.6,-2.75),pt(60,-2.75),(60,near),(2.6,near),pt(3.6,-4.9)] if side > 0 else
          [pt(-60,-2.75),pt(-4.6,-2.75),pt(-3.3,-4.9),(-1.4,near),(-60,near)],.0,'Gazon')
foaie('Plain',[pt(-3.3,-4.9),pt(3.6,-4.9),(3.7,-.6),(3.1,near),(-1.4,near),(-2.7,-1.6)],.006,'Dale')
near_bank, far_bank = -half_bega-.9, half_bega+1.4


def panta(i, j):
    x = -60+2.4*i
    d = near+(bega(x)+near_bank-near)*j/6
    return xyz(x,d,sol(x,d)-.002)


grid_mesh('Continuous park',50,6,panta,'Gazon')


group('10  •  Catedrala Mitropolitană')
V, G, R = 'Verde smalț', 'Galben smalț', 'Roșu smalț'
mare = ((.06,V,V),(.13,V,V),(.18,V,G),(.23,G,V),(.3,V,V),(.345,V,R),(.39,R,V),(.47,V,V),(.52,V,G),(.57,G,V),(.66,V,V),(.72,V,R),(.78,R,V),(1.,V,V))
mic = ((.08,V,V),(.2,V,V),(.29,V,G),(.38,G,V),(.52,V,V),(.61,V,R),(.7,R,V),(1.,V,V))
lumini = ('cool','smoke','cool','honey')
surface('Mozaic','dcae4a',.35,.35,('41679c',(5.,5.,5.),.004))


def coif(q, u, v, z0, z1, r, n, bands, split=1, eave=1.24):
    """A spire of glazed tiles on n sides. Bands list (share of the height, tiles of the teeth, tiles between them)."""
    corner = [(cos(pi/n+2*pi*i/n),sin(pi/n+2*pi*i/n)) for i in range(n)]
    def ring(t):
        k = r*(eave-(eave-1.02)*t/.06 if t < .06 else 1.02*(1.-(t-.06)/.94)+.025)
        return [(u+k*sum(w*corner[(i+e)%n][0] for e,w in ((0,1-j/split),(1,j/split))),
                 v+k*sum(w*corner[(i+e)%n][1] for e,w in ((0,1-j/split),(1,j/split))),z0+(z1-z0)*t) for i in range(n) for j in range(split)]
    low = ring(0.)
    q.face(low[::-1],'Piatră')
    for t,teeth,ground in bands:
        high = ring(t)
        for i in range(len(low)):
            j = (i+1)%len(low)
            if teeth == ground:
                q.face([low[i],low[j],high[j],high[i]],ground)
                continue
            m = tuple((a+b)/2 for a,b in zip(high[i],high[j]))
            q.face([low[i],low[j],m],teeth)
            q.face([low[i],m,high[i]],ground)
            q.face([low[j],high[j],m],ground)
        low = high


def cruce(q, u, v, z, h):
    """A gilded cross on its ball."""
    lathe(q,u,v,[(z,.05*h),(z+.09*h,.1*h),(z+.18*h,.05*h)],'Aur',6)
    q.block(u,v,z+.58*h,.09*h,.09*h,.84*h,'Aur')
    q.block(u,v,z+.7*h,.48*h,.085*h,.09*h,'Aur')


def arcada(f, u0, u1, n, z0, z1, y=0., slit=True):
    """Tall blind arches between slender shafts, with a window in each."""
    t = (u1-u0)/n
    w = .68*t
    for i in range(n):
        u = u0+(i+.5)*t
        arch(f,u,y-.1,z0,w,z1-z0,w/2,'Nișă',7)
        archivolt(f,u,y-.3,z1-w/2,w/2,w/2,.11*t,.3,'Piatră',7)
        if slit:
            arch(f,u,y-.22,z0+.16*(z1-z0),.46*w,.68*(z1-z0),.23*w,look.choice(lumini),5)
    for i in range(n+1):
        f.vertical(u0+i*t,y-.12,z0-.3,z1-.4*w,.075*t,'Piatră',n=5)


def discuri(f, u0, u1, n, z, r, y=0.):
    """Glazed discs under the eaves."""
    for i in range(n):
        u = u0+(i+.5)*(u1-u0)/n
        f.face([(u+r*cos(k*pi/4+.39),y-.14,z+r*sin(k*pi/4+.39)) for k in range(8)],(G,V,G,R)[i%4])


def turla(q, u, v, z0, z1, z2, r, n=8, bands=mic, cross=3.4):
    """A round-looking tower: windows in deep niches, a band of discs, a flared spire and its cross."""
    t = Plot(q,u,v)
    side, out, h = 2*r*sin(pi/n), r*cos(pi/n), z1-z0
    lathe(t,0,0,[(z0-.02*h,r),(z1,r)],'Cărămidă',n,pi/n)
    lathe(t,0,0,[(z0,1.1*r),(z0+.05*h,1.1*r),(z0+.08*h,1.02*r)],'Piatră',n,pi/n)
    lathe(t,0,0,[(z1-.08*h,1.02*r),(z1-.04*h,1.16*r),(z1,1.16*r)],'Piatră',n,pi/n)
    w, top = .72*side, z0+.8*h
    for i in range(n):
        f = Plot(t,0,0,0,2*pi*i/n)
        if f.seen():
            arch(f,0,-out-.1,z0+.12*h,w,top-z0-.12*h,w/2,'Nișă',6)
            archivolt(f,0,-out-.26,top-w/2,w/2,w/2,.12*side,.26,'Piatră',6)
            arch(f,0,-out-.22,z0+.2*h,.5*w,.52*h,.25*w,look.choice(lumini),5)
            discuri(f,-.5*side,.5*side,2 if side > 2.6 else 1,z0+.865*h,.13*side if side > 2.6 else .2*side,-out)
    coif(t,0,0,z1,z2,r,n,bands)
    cruce(t,0,0,z2-.02*(z2-z1),cross)


def turnulet(q, u, v, z0, z1, z2, r):
    """One of the four small turrets at the corners of the bell tower."""
    lathe(q,u,v,[(z0,.9*r),(z1,r)],'Cărămidă',6)
    lathe(q,u,v,[(z1-.3,1.2*r),(z1,1.2*r)],'Piatră',6)
    lathe(q,u,v,[(z1,1.35*r),(z1+.5,r),(z2,.04)],V,6)
    lathe(q,u,v,[(z2-.2,.1),(z2+.2,.24),(z2+.6,.05)],'Aur',5)


p = city_parts()
q = Plot(p,.3,-3.6,0.,radians(-10.),.125)
for i in range(5):                                     # steps on three sides of the porch
    w, front = 10.4+.75*i, -3.2-1.*i
    corp(q,-w,w,front,3.6,-.05-.05*i,1.6-.32*i,'Piatră')
for s in (-1,1):
    corp(q,s*12.5-4.4,s*12.5+4.4,3.1,11.9,-.05,1.7,'Piatră')
    corp(q,s*12.5-4.,s*12.5+4.,3.5,11.5,0.,21.4,'Cărămidă')
    corp(q,s*12.5-4.3,s*12.5+4.3,3.2,11.8,20.6,21.9,'Piatră')
    frieze(q,s*12.5,7.5,[(21.9,8.8,8.8),(24.4,6.,6.)],V)
    arcada(Plot(q,s*12.5,3.5),-3.6,3.6,3,4.6,18.4)
    discuri(Plot(q,s*12.5,3.5),-3.7,3.7,6,19.6,.42)
    turla(q,s*12.5,7.5,23.2,36.4,53.5,3.7)
f = Plot(q,16.5,7.5,0.,pi/2)
arcada(f,-3.6,3.6,3,4.6,18.4)
discuri(f,-3.7,3.7,6,19.6,.42)

corp(q,-8.7,8.7,4.,17.,0.,22.,'Cărămidă')
corp(q,-8.8,8.8,4.2,17.2,22.,22.7,V)
corp(q,-8.8,8.8,3.6,4.2,10.2,11.,'Piatră')             # the great arch with the mosaic over the porch
arch(q,0.,3.88,11.,11.,10.4,5.5,'Nișă',14)
archivolt(q,0.,3.5,15.9,5.5,5.5,.75,.5,'Piatră',14)
archivolt(q,0.,3.66,15.9,4.5,4.5,.3,.3,'Galben smalț',12)
for u,w,z in ((-3.4,1.3,3.6),(3.4,1.3,3.6)):
    arch(q,u,3.7,11.8,w,z+1.4,w/2,'honey',6)
arch(q,0.,3.68,11.9,3.5,5.6,1.75,'Piatră',10)
arch(q,0.,3.54,12.3,2.8,4.8,1.4,'Mozaic',10)

for u in (-6.,-2.,2.,6.):                                # porch on marble columns
    corp(q,u-.75,u+.75,-2.6,-1.1,1.6,2.6,'Piatră')
    lathe(q,u,-1.85,[(2.6,.62),(2.9,.5),(6.2,.44)],'Stuc',8)
    corp(q,u-.7,u+.7,-2.5,-1.2,6.2,6.9,'Piatră')
for s in (-1,1):
    corp(q,s*7.9-.8,s*7.9+.8,-2.7,3.9,1.6,10.2,'Cărămidă')
    corp(q,s*7.9-.95,s*7.9+.95,-2.85,3.9,6.2,6.9,'Piatră')
for u in (-4.,0.,4.):
    bolta(q,u,2.9,6.9,10.2,-2.5,1.2,'Cărămidă',8)
    archivolt(q,u,-2.72,6.9,1.45,1.45,.36,.3,'Piatră',8)
for u in (-6.,-2.,2.,6.):
    corp(q,u-.56,u+.56,-2.5,-1.3,6.9,10.2,'Cărămidă')
corp(q,-7.2,7.2,-1.3,3.9,9.6,10.2,'Nișă')
q.face([(-7.1,3.8,1.62),(7.1,3.8,1.62),(7.1,3.8,9.6),(-7.1,3.8,9.6)],'Nișă')
for u in (-4.,0.,4.):
    arch(q,u,3.6,1.7,2.9,5.6,1.45,'Piatră',8)
    corp(q,u-1.05,u+1.05,3.3,3.5,1.65,4.9,'timber')
    q.block(u,3.27,3.2,.09,.06,3.2,'Aur')
    arch(q,u,3.42,5.1,2.1,1.9,1.05,'honey',8)
corp(q,-9.,9.,-3.,4.,10.2,11.1,'Piatră')
discuri(q,-8.,8.,11,9.4,.36,-2.62)
q.face([(-9.2,-3.2,11.1),(9.2,-3.2,11.1),(7.4,3.9,13.4),(-7.4,3.9,13.4)],V)
q.face([(9.2,-3.2,11.1),(9.2,3.9,11.1),(7.4,3.9,13.4)],V)
q.face([(-9.2,3.9,11.1),(-9.2,-3.2,11.1),(-7.4,3.9,13.4)],V)

corp(q,-6.5,6.5,4.,17.,22.,36.,'Cărămidă')               # bell tower: five windows in every face
corp(q,-6.9,6.9,3.6,17.4,22.7,23.5,'Piatră')
for f in (Plot(q,0.,4.),Plot(q,6.5,10.5,0.,pi/2)):
    arcada(f,-5.7,5.7,5,24.6,33.2)
    discuri(f,-6.,6.,9,34.5,.42)
corp(q,-7.,7.,3.5,17.5,35.3,36.4,'Piatră')
coif(q,0.,10.5,36.4,51.,6.5*sqrt(2),4,mare[:3]+((.2,V,G),(.27,G,V),(.38,V,V),(.45,V,R),(.52,R,V),(.66,V,V),(.74,V,G),(.82,G,V),(1.,V,V)),4,1.12)
cruce(q,0.,10.5,50.6,4.4)
for s in (-1,1):
    for v in (4.7,16.3):
        turnulet(q,s*5.9,v,36.2,40.2,46.6,1.15)

corp(q,-10.,10.,17.,50.,0.,20.4,'Cărămidă')               # nave with an apse on either side
corp(q,-10.3,10.3,17.,50.3,19.4,20.4,'Piatră')
corp(q,-10.4,10.4,17.,50.4,-.05,1.7,'Piatră')
frieze(q,0.,33.6,[(20.4,21.2,34.),(26.,7.,31.)],V)
f = Plot(q,10.,0.,0.,pi/2)
arcada(f,17.8,27.4,4,4.6,16.8)
arcada(f,40.8,49.6,4,4.6,16.8)
discuri(f,17.6,27.6,8,18.2,.42)
for s in (-1,1):
    lathe(q,s*9.5,34.,[(0.,6.9),(1.7,6.9)],'Piatră',12,pi/12)
    lathe(q,s*9.5,34.,[(1.7,6.5),(19.,6.5)],'Cărămidă',12,pi/12)
    lathe(q,s*9.5,34.,[(18.,6.6),(18.6,7.1),(19.2,7.1)],'Piatră',12,pi/12)
    coif(q,s*9.5,34.,19.2,27.4,6.6,12,((.1,V,V),(.3,V,V),(.42,V,G),(.54,G,V),(1.,V,V)),1,1.12)
for i in range(12):
    f = Plot(q,9.5,34.,0.,2*pi*i/12)
    if f.seen():
        arcada(f,-1.6,1.6,1,4.6,16.4,-6.5*cos(pi/12))
corp(q,-9.,9.,25.,43.,20.4,32.6,'Cărămidă')
corp(q,-9.4,9.4,24.6,43.4,31.6,32.8,'Piatră')
f = Plot(q,9.,34.,0.,pi/2)
arcada(f,-5.,5.,5,25.8,30.8,slit=False)
lathe(q,0.,34.,[(32.8,12.2),(35.,8.6),(37.4,7.6)],V,8,pi/8)
for s in (-1,1):
    for v in (25.6,42.4):
        turla(q,s*9.2,v,24.4,38.6,54.6,2.9)
turla(q,0.,34.,37.,58.6,80.4,6.4,16,mare,10.2)
corp(q,-8.,8.,50.,57.,0.,18.,'Cărămidă')
lathe(q,0.,57.,[(0.,7.),(17.,7.)],'Cărămidă',12)
coif(q,0.,57.,17.,24.,7.,12,((.1,V,V),(1.,V,V)),1,1.1)
turla(q,0.,51.,20.,34.,46.,2.6)
p.draw('Catedrala Mitropolitană',0,0,0)
plots.reserve(-.4,.4,5.2,9.2,radians(-10.),fixed=True)


group('11  •  Palatele Secession')
forme = dict(
    triunghi=((1,0),(0,1),(-1,0)),
    curb=((1,0),(.98,.16),(.8,.27),(.72,.52),(.5,.72),(.28,.92),(0,1.),(-.28,.92),(-.5,.72),(-.72,.52),(-.8,.27),(-.98,.16),(-1,0)),
    arc=tuple((cos(i*pi/10),sin(i*pi/10)) for i in range(11)),
    ogiva=((1,0),(.97,.24),(.84,.48),(.62,.68),(.34,.85),(0,1.),(-.34,.85),(-.62,.68),(-.84,.48),(-.97,.24),(-1,0)),
    atic=((1,0),(1,.5),(.88,.56),(.82,.8),(.5,.88),(.3,1.),(-.3,1.),(-.5,.88),(-.82,.8),(-.88,.56),(-1,.5),(-1,0)))


def fronton(q, u, z, w, h, kind, wall, roof, deep, k=1., y=0., trim='Stuc', light=True):
    """A gable that rises from the cornice, with a saddle of roof behind it."""
    form = forme[kind]
    polygon(q,[(u+a*(w/2+.07*k),z+b*(h+.08*k)) for a,b in form],y-.05*k,.19*k,trim)
    polygon(q,[(u+a*(w/2-.02*k),z+b*(h-.02*k)) for a,b in form],y-.1*k,.05*k,wall)
    low = [(u+a*.46*w,z+b*.88*h) for a,b in form]
    for (a,b),(c,e) in zip(low,low[1:]):
        q.face([(a,y+.12*k,b),(a,y+deep,b),(c,y+deep,e),(c,y+.12*k,e)],roof)
    if light:
        t = .15*w
        arch(q,u,y-.115*k,z+.12*h,2*t+.08*k,.56*h+.05*k,t,trim,8)
        arch(q,u,y-.13*k,z+.14*h,2*t,.52*h,t,look.choice(('honey','cool','amber')),8)
        q.block(u,y-.14*k,z+.36*h,.03*k,.02*k,.46*h,trim)


cupole = dict(
    clopot=((0,1.18),(.12,1.18),(.16,1.04),(.5,.92),(.95,.66),(1.3,.32),(1.6,.12),(2.3,.02)),
    con=((0,1.22),(.12,1.22),(.2,1.02),(1.4,.45),(2.7,.02)),
    dom=((0,1.15),(.12,1.15),(.17,1.02),(.6,.9),(.95,.6),(1.15,.24),(1.35,.1),(1.9,.02)),
    coroana=((0,1.18),(.12,1.18),(.18,1.),(.5,.86),(.78,1.02),(.95,.8),(1.3,.36),(1.45,.44),(1.6,.14),(2.3,.02)))


def cupola(q, u, v, z, r, kind, roof, n=12):
    lathe(q,u,v,[(z+a*r,b*r) for a,b in cupole[kind]],roof,n,pi/n)
    top = z+cupole[kind][-1][0]*r
    lathe(q,u,v,[(top-.12*r,.02*r),(top,.09*r),(top+.12*r,.02*r)],'Aur',5)


def bovindou(q, u, r, z0, z1, floors, wall, cap='dom', roof='Tablă gri', n=6, trim='Stuc'):
    """A round bay on a corbel, with a dome or a balcony on top."""
    s, chord = (z1-z0)/floors, 2*r*sin(pi/2/n)
    semi(q,u,0.,[(z0-.6*r,.24*r),(z0-.18*r,.82*r),(z0,r),(z1,r)],wall,n)
    for j in range(floors+1):
        semi(q,u,0.,[(z0+j*s-.05*r,1.07*r),(z0+j*s+.05*r,1.09*r)],trim,n)
    for i in range(n):
        f = Plot(q,u,0.,0.,(i+.5)*pi/n-pi/2)
        if f.seen():
            for j in range(floors):
                geam(f,0.,-r*cos(pi/2/n),z0+(j+.24)*s,.6*chord,.54*s,trim,rich=False)
    if cap == 'balcon':
        semi(q,u,0.,[(z1,1.1*r),(z1+.24*r,1.1*r)],trim,n)
    else:
        cupola(q,u,.12*r,z1+.04*r,r,cap,roof,2*n)


def turn(q, u, v, r, z0, z1, floors, wall, cap, roof, n=10, trim='Stuc'):
    """A tower at the corner of a palace."""
    s, side = (z1-z0)/floors, 2*r*sin(pi/n)
    lathe(q,u,v,[(z0-.6*r,.3*r),(z0,r),(z1,r)] if z0 > .5 else [(z0,r),(z1,r)],wall,n,pi/n)
    for j in range(floors+1):
        lathe(q,u,v,[(z0+j*s-.04*r,1.06*r),(z0+j*s+.06*r,1.08*r)],trim,n,pi/n)
    for i in range(n):
        f = Plot(q,u,v,0.,2*pi*i/n)
        if f.seen():
            for j in range(floors):
                geam(f,0.,-r*cos(pi/n),z0+(j+.24)*s,.5*side,.54*s,trim,rich=False)
    cupola(q,u,v,z1+.05*r,r,cap,roof,n)


def balcon(q, u, z, w, out, k=1.):
    """A balcony with an iron rail."""
    q.block(u,-out/2,z-.025*k,w,out,.05*k,'Stuc')
    q.block(u,-out+.015,z+.2*k,w,.025*k,.025*k,'Fier')
    for s in (-1,1):
        q.block(u+s*(w/2-.012),-out/2,z+.2*k,.025*k,out,.025*k,'Fier')
    n = max(3,round(w/(.1*k)))
    for i in range(n+1):
        q.block(u-w/2+w*i/n,-out+.015,z+.1*k,.014*k,.014*k,.2*k,'Fier')


def cosuri(q, L, D, z, k, n, wall='Olane vechi'):
    """Chimney stacks beside the ridge."""
    for i in range(n):
        u, v = (i+look.uniform(.3,.7))*L/n, D*look.uniform(.52,.66)
        w = look.uniform(.3,.5)*k
        q.block(u,v,z,w,.17*k,.62*k,look.choice((wall,'Nisip')))
        q.block(u,v,z+.32*k,w+.06*k,.23*k,.05*k,'Bordură')
        for e in (-1,1):
            q.vertical(u+e*.26*w,v,z+.34*k,z+.45*k,.04*k,'Olane',n=5)


def palat(p, side, a, b, h, floors, wall, roof, *, lid=None, rise=1., ends=(0.,0.), bays=0, end=0, awnings=.4,
          stripe=None, deep=3.4, dormers=0, wide=.44):
    """The shell of a palace between two stations of the square. Returns its frame and sizes.

    The front looks at the square. u runs from the near end on the left and from the far end on the right.
    end is -1 or 1 when the wall at u = 0 or u = L is free, and so has windows.
    """
    A, B = pt(side*half(a),a), pt(side*half(b),b)
    if side < 0:
        A, B = B, A
    k = 1+.3*(a+b)/72
    q = Plot(p,*A,0.,atan2(B[1]-A[1],B[0]-A[0]))
    L, D, H = hypot(B[0]-A[0],B[1]-A[1]), deep*k, h*k
    g = 1.35*H/(floors+.35)
    s = (H-g)/(floors-1)
    corp(q,0,L,0,D,-.02,H,wall)
    corp(q,0,L,-.05*k,0,-.02,.1*k,'Soclu')
    n = bays or max(2,round(L/(.64*k)))
    t = L/n
    for i in range(n):
        u = (i+.5)*t
        q.face([(u+e*.41*t,-.02,z) for e,z in ((-1,.08*k),(1,.08*k),(1,g-.24*k),(-1,g-.24*k))],look.choice(('honey','amber','honey','cool','smoke')))
        q.block(u,-.03,g-.38*k,.82*t,.03,.03*k,'Stuc')
        if look.random() < awnings:
            tint = look.choice(('b8402f','2f6a58','e3b04a','3f5f8a','f1e6d2','f1e6d2'))
            q.face([(u-.44*t,-.03,g-.2*k),(u-.44*t,-.36*k,g-.36*k),(u+.44*t,-.36*k,g-.36*k),(u+.44*t,-.03,g-.2*k)],tint)
        for j in range(floors-1):
            geam(q,u,0.,g+(j+.22)*s,wide*t,.56*s)
        if stripe:
            q.face([(u-.3*t,-.02,H-.2*k),(u+.3*t,-.02,H-.2*k),(u+.3*t,-.02,H-.1*k),(u-.3*t,-.02,H-.1*k)],stripe)
    q.block(L/2,-.05*k,g-.08*k,L,.16*k,.08*k,'Stuc')
    q.block(L/2,-.09*k,H-.03*k,L,.26*k,.1*k,'Stuc')
    if end:
        f = Plot(q,L if end > 0 else 0.,D/2,0.,end*pi/2)
        m = round(D/(.7*k))
        for i in range(m):
            u = ((i+.5)/m-.5)*D
            for j in range(floors-1):
                geam(f,u,0.,g+(j+.22)*s,.42*D/m,.56*s)
            f.face([(u+e*.36*D/m,-.02,z) for e,z in ((-1,.08*k),(1,.08*k),(1,g-.24*k),(-1,g-.24*k))],look.choice(('honey','amber','cool')))
        f.block(0.,-.05*k,g-.08*k,D,.16*k,.08*k,'Stuc')
        f.block(0.,-.09*k,H-.03*k,D+.16*k,.26*k,.1*k,'Stuc')
    if rise:
        acoperis(q,0.,L,0.,D,H,((.02,-.12*k),(.66*rise*k,.62*k),(rise*k,D/2-.1)),ends,roof,'Olane vechi' if wall == 'Gri' else 'Nisip',lid)
        for e,u in ((ends[0],.045*k),(ends[1],L-.045*k)):
            if not e:                                # fire walls stand a little above the tiles
                q.add([(u+c*.06*k,v,z) for c in (-1,1) for v,z in ((-.05*k,H),(.7*k,H+.74*rise*k),(D/2,H+(rise+.07)*k),(D-.7*k,H+.74*rise*k),(D,H))],
                      [(4,3,2,1,0),(5,6,7,8,9),(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8)],'Nisip')
        for i in range(dormers):
            lucarna(q,(i+.5)*L/dormers,-.02*k,H+.1*k,.36*k,.36*k,.72*k,'Stuc',lid or roof)
    return q, L, D, H, k, g, s


p = city_parts()
# The Corso, on the west side, from the cathedral towards the Opera.
q, L, D, H, k, g, s = palat(p,1,.3,5.4,2.75,4,'Crem','Olane',ends=(1.,0.),awnings=.3,dormers=4)      # Széchenyi
turn(q,.3*k,.24*k,.62*k,g,H+.5*k,3,'Crem','clopot','Tablă verde')
for u in (.5*L,.8*L):
    fronton(q,u,H,1.05*k,.95*k,'triunghi','Crem','Olane',1.3*k,k)
for u,z in ((.5*L,g+s),(.8*L,g+s),(.5*L,g),(.8*L,g)):
    balcon(q,u,z+.05*k,.9*k,.26*k,k)
cosuri(q,L,D,H+.9*k,k,3)

q, L, D, H, k, g, s = palat(p,1,5.4,9.2,2.6,4,'Roz','Tablă gri',lid='Tablă gri',awnings=.5)          # Hilt and Vogel
bovindou(q,.24*L,.42*k,g+.1*k,H,3,'Roz','clopot','Tablă gri')
bovindou(q,.76*L,.42*k,g+.1*k,H,3,'Roz','clopot','Tablă gri')
fronton(q,.5*L,H,1.2*k,.85*k,'curb','Roz','Tablă gri',1.2*k,k)
cosuri(q,L,D,H+.9*k,k,2)

q, L, D, H, k, g, s = palat(p,1,9.2,15.2,2.95,5,'Gri','Olane vechi',ends=(0.,1.),end=1,awnings=.2)   # Dauerbach
for u in (.17,.5,.83):
    fronton(q,u*L,H,1.45*k,1.15*k,'ogiva','Gri','Olane vechi',1.7*k,k)
    bovindou(q,u*L,.34*k,g+.1*k,H-.1*k,4,'Gri','balcon')
cosuri(q,L,D,H+.95*k,k,3)

q, L, D, H, k, g, s = palat(p,1,16.8,20.4,2.5,4,'Alb','Olane deschise',ends=(1.,0.),stripe='Țiglă albastră',awnings=.5)   # Merbl
turn(q,.36*k,.3*k,.66*k,g,H+.45*k,3,'Alb','coroana','Tablă gri')
bovindou(q,.68*L,.46*k,g+.1*k,H,3,'Alb','balcon')
fronton(q,.68*L,H,1.5*k,1.15*k,'curb','Alb','Olane deschise',1.5*k,k)
cosuri(q,L,D,H+.95*k,k,2)

q, L, D, H, k, g, s = palat(p,1,20.4,25.,2.75,4,'Piersică','Olane vechi',lid='Tablă gri',awnings=.5)                   # Neuhausz
for e in (.17,.83):
    bovindou(q,e*L,.52*k,g+.1*k,H+.1*k,3,'Piersică','dom','Tablă verde')
for j in range(3):
    q.face([(.32*L,-.03,g+(j+.12)*s),(.68*L,-.03,g+(j+.12)*s),(.68*L,-.03,g+(j+.86)*s),(.32*L,-.03,g+(j+.86)*s)],'smoke' if j%2 else 'honey')
    balcon(q,.5*L,g+(j+.06)*s,.4*L,.3*k,k)
fronton(q,.5*L,H,.52*L,1.3*k,'atic','Piersică','Olane vechi',1.5*k,k)
cosuri(q,L,D,H+.95*k,k,2)

q, L, D, H, k, g, s = palat(p,1,25.,30.6,2.65,3,'Ocru','Olane',ends=(0.,1.),end=1,awnings=.6)  # Lloyd
turn(q,L-.36*k,.3*k,.66*k,g,H+.2*k,2,'Ocru','dom','Tablă verde')
bovindou(q,.13*L,.5*k,g+.1*k,H,2,'Ocru','dom','Tablă verde')
fronton(q,.5*L,H,.5*L,1.35*k,'atic','Ocru','Olane',1.5*k,k)
for u in (.36,.5,.64):
    balcon(q,u*L,g+.06*k,.6*k,.26*k,k)
cosuri(q,L,D,H+.95*k,k,3)

q, L, D, H, k, g, s = palat(p,1,33.,37.4,2.6,4,'Verde','Tablă brună',lid='Tablă gri',ends=(1.,0.),awnings=.5)          # Weiss
turn(q,.36*k,.3*k,.64*k,g,H+.3*k,3,'Verde','clopot','Tablă gri')
fronton(q,.64*L,H,1.7*k,1.05*k,'arc','Verde','Tablă brună',1.4*k,k)
for j in (0,1):
    balcon(q,.64*L,g+(j+.06)*s,1.1*k,.28*k,k)
cosuri(q,L,D,H+.95*k,k,2)



def terasa(q, u0, u1, v0, v1, z, k, seed):
    """A roof garden: decking, planted troughs along the edge, parasols and tables."""
    look = Random(seed)
    corp(q,u0,u1,v0,v1,z-.03,z+.02,'timber')
    for v in (v0+.09*k,v1-.09*k):
        corp(q,u0+.05,u1-.05,v-.07*k,v+.07*k,z+.01,z+.13*k,'Olane vechi')
        for i in range(round((u1-u0)/(.24*k))):
            u = u0+.15*k+.24*k*i
            r = look.uniform(.09,.14)*k
            lathe(q,u,v,[(z+.1*k,.7*r),(z+.2*k,r),(z+.1*k+2.2*r,.3*r)],'Gard viu',6,look.uniform(0,1))
    n, m = max(1,round((u1-u0)/(.7*k))), max(1,round((v1-v0-.4*k)/(.75*k)))
    for i in range(n):
        for j in range(m):
            u, v = u0+(i+.5)*(u1-u0)/n, v0+.2*k+(j+.5)*(v1-v0-.4*k)/m
            q.vertical(u,v,z,z+.44*k,.014,'Fier',n=4)
            lathe(q,u,v,[(z+.34*k,.27*k),(z+.36*k,.27*k),(z+.47*k,.02)],('f3ead6','c9402f','f3ead6','2f6a58')[(i+j+seed)%4],8)
            lathe(q,u,v,[(z,.03),(z+.13*k,.03),(z+.14*k,.12*k),(z+.155*k,.12*k)],'Alb',6)
            for e in range(3):
                q.block(u+.2*k*cos(2.1*e+i),v+.2*k*sin(2.1*e+i),z+.05*k,.08*k,.08*k,.09*k,'timber')


surface('Gard viu','4d7a35',.85,texture=('355a26',(7.,7.,7.),.03))
q, L, D, H, k, g, s = palat(p,1,37.4,46.,2.35,5,'Nisip',None,rise=0,awnings=.2,wide=.66)                # Hotel Timișoara
corp(q,-.02,L+.02,-.1,D+.05,H,H+.12*k,'Stuc')
corp(q,.1,L-.1,.04,D-.1,H+.03,H+.14*k,'Bitum')
corp(q,.1*L,.52*L,.44*D,.92*D,H+.1*k,H+.74*k,'Nisip')
corp(q,.09*L,.53*L,.4*D,.94*D,H+.74*k,H+.84*k,'Stuc')
for i in range(8):
    geam(Plot(q,(.13+.05*i)*L,.44*D),0.,0.,H+.2*k,.3*k,.44*k,'Alb',rich=False)
f = Plot(q,.52*L,.68*D,0.,pi/2)
for i in range(3):
    geam(f,(i-1)*.52*k,0.,H+.2*k,.36*k,.46*k,'Alb',('honey','amber','honey')[i],rich=False)
terasa(q,.56*L,.97*L,.1*D,.9*D,H+.14*k,k,3)
terasa(q,.05*L,.52*L,.05*D,.34*D,H+.14*k,k,4)
for u in (.16,.3,.44):
    corp(q,u*L-.3*k,u*L+.3*k,.56*D,.78*D,H+.84*k,H+.96*k,'cool')

# The Surogat, on the east side.
q, L, D, H, k, g, s = palat(p,-1,23.4,36.6,2.7,4,'Crem','Olane',lid='Tablă gri',ends=(1.,0.),end=-1,awnings=.55)   # Löffler
turn(q,.36*k,.32*k,.7*k,g,H+.2*k,3,'Crem','dom','Tablă verde')
for u in (.27,.44,.66,.83):
    bovindou(q,u*L,.58*k,g+.1*k,H+.06*k,3,'Crem','dom','Tablă verde')
for u in (.355,.745):
    fronton(q,u*L,H,.115*L,1.25*k,'curb','Crem','Olane',1.5*k,k)
    for j in range(3):
        w = .1*L
        q.face([(u*L-w/2,-.03,g+(j+.1)*s),(u*L+w/2,-.03,g+(j+.1)*s),(u*L+w/2,-.03,g+(j+.86)*s),(u*L-w/2,-.03,g+(j+.86)*s)],('honey','smoke','amber')[j])
        balcon(q,u*L,g+(j+.06)*s,w,.34*k,k)
fronton(q,.55*L,H,.09*L,.8*k,'arc','Crem','Olane',1.2*k,k)
for u in (.355,.745):
    q.vertical(u*L,0.,H+1.3*k,H+1.62*k,.05*k,'Bronz',.03*k,5)
cosuri(q,L,D,H+.95*k,k,6)

q, L, D, H, k, g, s = palat(p,-1,16.4,22.6,2.6,4,'Nisip','Tablă brună',ends=(0.,1.),awnings=.4,dormers=5)      # Chamber of Commerce
fronton(q,.5*L,H,1.9*k,1.1*k,'arc','Nisip','Tablă brună',1.5*k,k)
turn(q,L-.34*k,.3*k,.6*k,g,H+.2*k,3,'Nisip','con','Tablă verde')
for j in range(2):
    balcon(q,.5*L,g+(j+.06)*s,1.5*k,.28*k,k)
cosuri(q,L,D,H+.95*k,k,3)


for name,tone,shade in (('Loggii verzi','7fa58c','5f8670'), ('Loggii ocru','d99a55','b97a3c')):
    surface(name,tone,.76,texture=(shade,(2.6,2.8,3.1),.01))


def bloc60(p, a_, b_, wall, band, end=0):
    """Shops and flats of 1961 to 1963 with rows of loggias under a flat roof."""
    q, L, D, H, k, g, s = palat(p,-1,a_,b_,2.75,5,wall,None,rise=0,bays=max(4,round((b_-a_)/.8)),awnings=.0,wide=.56,end=end)
    n = max(4,round((b_-a_)/.8))
    t = L/n
    q.block(L/2,-.22*k,g-.05*k,L,.5*k,.07*k,'Beton')
    for i in range(n):
        if i%3 != 1:
            for j in range(4):
                q.block((i+.5)*t,-.17*k,g+(j+.2)*s,.9*t,.28*k,.34*s,band)
                q.face([((i+.5)*t+e*.4*t,-.03,g+z*s) for e,z in ((-1,j+.36),(1,j+.36),(1,j+.94),(-1,j+.94))],look.choice(('smoke','honey','smoke','reveal','cool')))
    for i in range(n+1):
        q.block(i*t,-.16*k,(g+H)/2,.05*k,.3*k,H-g,wall)
    corp(q,-.02,L+.02,-.34*k,D+.05,H,H+.12*k,'Stuc')
    corp(q,.08,L-.08,-.22*k,D-.08,H+.03,H+.13*k,'Bitum')
    m = 2 if L < 6.8 else 3
    for i in range(m):                               # studios with a glazed front, and their terraces
        a, b = (i+.08)*L/m, (i+.56)*L/m
        corp(q,a,b,.34*D,.86*D,H+.1*k,H+.6*k,wall)
        corp(q,a-.06*k,b+.06*k,.3*D,.9*D,H+.6*k,H+.68*k,'Stuc')
        for f,span in ((Plot(q,(a+b)/2,.34*D),b-a),(Plot(q,a,.6*D,0.,-pi/2),.52*D)):
            if f.seen():
                for j in range(4):
                    geam(f,(j-1.5)*.23*span,0.,H+.18*k,.17*span,.34*k,'Alb',look.choice(('honey','cool','amber','honey')),rich=False)
        corp(q,a+.2*k,b-.2*k,.48*D,.7*D,H+.68*k,H+.76*k,'cool')
        terasa(q,b+.08*k,(i+1.03)*L/m-.04,.1*D,.9*D,H+.13*k,.8*k,i+round(a_))
        q.block(b-.16*k,.8*D,H+.84*k,.13*k,.2*k,.36*k,'Olane vechi')


bloc60(p,.6,7.2,'Alb','Loggii verzi')
bloc60(p,7.7,14.2,'Crem','Loggii ocru',-1)
p.draw('Palatele din Piața Victoriei',0,0,0)
for side,a,b in ((1,.3,15.2),(1,16.8,30.6),(1,33.,46.),(-1,.6,14.2),(-1,16.4,36.6)):
    for i in range(12):
        s0 = a+(b-a)*(i+.5)/12
        plots.reserve(*lat(side,1.9*(1+.3*s0/36),s0),4.2*(1+.3*s0/36),(b-a)/12+.1,axis+side*radians(8.5)*-1.,fixed=True)


group('12  •  Cartierul Cetate')


def casa(p, x, d, w, l, h, floors, wall, roof, a=0., style='hip', rise=.6, *, shop=False, attic=0, stacks=1, rich=True):
    """A plastered town house, w x l on plan and h to the eaves. Only walls in sight have windows."""
    q = Plot(p,x,d,0.,a)
    s, m, n = h/floors, w/2, l/2
    q.block(0,0,h/2-.02,w,l,h+.04,wall)
    q.block(0,0,.05,w+.04,l+.04,.14,'Soclu')
    for side in range(4):
        out = m if side%2 else n
        f, span = Plot(q,*((0,-n),(m,0),(0,n),(-m,0))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen():
            continue
        bays = max(2,round(span/.5))
        t = span/bays
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if shop and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.028,b) for e,b in ((-1,.07),(1,.07),(1,.66*s),(-1,.66*s))],look.choice(('honey','amber','cool','honey','smoke')))
                else:
                    geam(f,u,0.,(j+.26)*s,min(.21,.44*t),.5*s,rich=rich)
        if floors > 1:
            f.block(0,0,.97*s,span+.04,.07,.05,'Stuc')
    q.block(0,0,h-.03,w+.17,l+.17,.09,'Stuc')
    if style == 'flat':
        q.block(0,0,h+.05,w+.04,l+.04,.12,'Stuc')
        q.block(0,0,h+.115,w-.1,l-.1,.02,'Bitum')
        return
    if style == 'mansard':
        acoperis(q,-m,m,-n,n,h,((.01,-.07),(.72*rise,.2),(rise,n-.08)),(1.,1.),roof,wall,look.choice(('Tablă gri',None)))
    else:
        e = 0. if style == 'gable' else min(.9*n,.8*m)
        sarpanta(q,-m,m,-n,n,h,rise,e,e,roof,wall)
    for i in range(attic):
        u = ((i+.5)/attic-.5)*(w-.4)
        if style == 'mansard':
            lucarna(q,u,-n+.06,h+.08*rise,.24,.4*rise,.4,'Stuc',roof)
        else:
            lucarna(q,u,-.72*n,h+.24*rise,.22,.2,.6*n,wall,roof)
    for i in range(stacks):
        u = (.3 if i else -.28)*w*look.uniform(.7,1.2)
        q.block(u,look.uniform(.05,.3)*l,h+.8*rise,.13,.18,.62*rise+.24,look.choice(('Nisip','Olane vechi','Alb')))


def front(p, A, B, *, w=(1.7,2.7), l=(1.5,1.85), h=(1.35,1.95), inset=(0.,0.), shop=0., gaps=.04, styles=('hip','gable','gable','mansard','hip')):
    """Houses side by side from A to B. The street is on the right hand."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), inset[0]
    long, last = hypot(B[0]-A[0],B[1]-A[1])-inset[1], None
    while at < long-.9:
        wide = look.uniform(*w)
        if long-at-wide < 1.1:
            wide = long-at
        deep = look.uniform(*l)
        u, v = at+wide/2, deep/2
        x, d = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        at += wide+(look.uniform(.5,1.1) if look.random() < gaps else .02)
        if abs(x) > 23.-.13*max(0.,-d-8.) or not plots.fits(x,d,wide-.1,deep-.1,t):
            continue
        plots.reserve(x,d,wide,deep,t,fixed=True)
        style, tall = look.choice(styles), look.uniform(*h)
        wall = look.choice([m for m in zid if m != last])
        last = wall
        casa(p,x,d,wide,deep,tall,max(2,round(tall/.52)),wall,look.choice(tabla),t,style,deep*look.uniform(.28,.42)*(1.2 if style == 'mansard' else 1.),
             shop=look.random() < shop,attic=look.choice((0,0,1,2)) if style != 'mansard' else max(1,round(wide/.8)),stacks=look.choice((1,1,2)))


curti = []                                  # open ground in the yards, for the trees


def insula(name, corners, seed, rows=(1,1,1,1), **kind):
    """A block of houses round its yard. Corners run anticlockwise from the near left one."""
    global look
    keep, look = look, Random(seed)
    foaie('Gravel',corners,.012,'Trotuar')
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    foaie('Continuous park',[(x+(a-x)*.66,d+(b-d)*.72) for a,b in corners],.026,'Gazon')
    p, (a,b,c_,e) = city_parts(), corners
    for (m,n),inset,built in zip(((a,b),(c_,e),(b,c_),(e,a)),((0.,0.),(0.,0.),(1.9,1.9),(1.9,1.9)),(rows[0],rows[2],rows[1],rows[3])):
        if built:
            front(p,m,n,inset=inset,**kind)
    p.draw(name,0,0,0)
    curti.append(corners)
    look = keep


def bloc_din_spate(name, side, s0, s1, seed):
    """The street behind a row of palaces, and the wings that close the yard."""
    o = 4.*(1+.3*(s0+s1)/72)
    near_in, near_out, far_out, far_in = lat(side,o,s1), lat(side,o+3.7,s1), lat(side,o+3.7,s0), lat(side,o,s0)
    if side > 0:
        insula(name,(near_in,near_out,far_out,far_in),seed,(1,1,1,0))
    else:
        insula(name,(near_out,near_in,far_in,far_out),seed,(1,0,1,1))


bloc_din_spate('Strada Alba Iulia',1,.4,15.1,21)
bloc_din_spate('Strada Piatra Craiului',1,16.9,30.5,22)
bloc_din_spate('Strada Hector',1,33.1,46.,23)
bloc_din_spate('Strada Lucian Blaga',-1,.6,14.1,24)
bloc_din_spate('Piața Huniade',-1,16.5,36.4,25)
for side,o,l,s0,s1,seed in ((1,9.6,6.2,.4,15.1,31),(1,17.2,6.,.6,15.,32),(1,10.8,6.,16.9,30.5,33),(-1,9.6,6.2,.6,14.1,34),(-1,17.2,6.,.6,14.1,35),
                            (-1,17.4,6.,16.5,30.,37),(1,10.8,6.,33.1,47.,38)):
    a, b, c_, e = lat(side,o,s1), lat(side,o+l,s1), lat(side,o+l,s0), lat(side,o,s0)
    insula('Cetate',(a,b,c_,e) if side > 0 else (b,a,e,c_),seed,shop=.4)


def castel(q):
    """Huniade Castle: brick wings with stepped battlements round a yard, and a square crenellated tower."""
    for u,v,w,l in ((0.,-1.75,4.6,1.1),(0.,1.75,4.6,1.1),(-1.75,0.,1.1,2.5),(1.75,0.,1.1,2.5)):
        corp(q,u-w/2,u+w/2,v-l/2,v+l/2,-.02,1.5,'Cărămidă veche')
        if w > l:
            sarpanta(q,u-w/2+.1,u+w/2-.1,v-l/2+.1,v+l/2-.1,1.5,.42,.5,.5,'Olane vechi')
        else:
            sarpanta(Plot(q,u,v,0.,pi/2),-1.7,1.7,-.45,.45,1.5,.4,0.,0.,'Olane vechi')
    for f,span in ((Plot(q,0.,-2.3),4.6),(Plot(q,2.3,0.,0.,pi/2),4.6),(Plot(q,-2.3,0.,0.,-pi/2),4.6)):
        if f.seen():
            n = round(span/.3)
            for i in range(n):
                f.block((i+.5)*span/n-span/2,.06,1.66,.17,.13,.4,'Cărămidă veche')
            f.block(0.,-.03,1.42,span,.1,.08,'Piatră')
            for i in range(7):
                u = (i-3)*.62
                arch(f,u,-.02,.72,.3,.56,.15,'Piatră',6)
                arch(f,u,-.035,.76,.21,.48,.105,look.choice(('honey','cool','smoke')),6)
                arch(f,u,-.02,.12,.24,.36,.12,'cool',6)
    corp(q,1.4,2.7,-2.7,-1.4,-.02,2.7,'Cărămidă veche')
    corp(q,1.34,2.76,-2.76,-1.34,2.36,2.46,'Piatră')
    for i in range(4):
        for j in range(4):
            if i in (0,3) or j in (0,3):
                corp(q,1.4+.36*i,1.62+.36*i,-2.7+.36*j,-2.48+.36*j,2.7,2.95,'Cărămidă veche')
    corp(q,1.5,2.6,-2.6,-1.5,2.7,2.74,'Bitum')
    for z in (.7,1.5):
        for f in (Plot(q,2.05,-2.7),Plot(q,2.7,-2.05,0.,pi/2)):
            if f.seen():
                arch(f,0.,-.03,z,.2,.42,.1,'cool',6)


city_bond(surface('Cărămidă veche','b06a4a',.8,texture=('8a4c36',(2.2,2.4,3.),.012)))
p = city_parts()
cx, cd = lat(-1,11.4,20.6)
castel(Plot(p,cx,cd,0.,radians(12.),1.02))
p.draw('Castelul Huniade',0,0,0)
plots.reserve(cx,cd,6.4,6.4,radians(12.),fixed=True)
foaie('Plain',[(cx+a,cd+b) for a,b in ((-3.4,-5.),(3.6,-4.6),(3.4,3.2),(-3.4,3.2))],.012,'Pavaj')


# The green beside the Opera, in the near corner.
foaie('Plain',[(-19.4,-60.),(-9.4,-60.),(-10.5,-45.6),(-17.6,-45.2)],.012,'Trotuar')
foaie('Continuous park',[(-17.6,-59.),(-10.4,-59.),(-11.3,-47.),(-16.4,-46.6)],.026,'Gazon')


group('13  •  Bega și podurile')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .16
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2f6466'), color('82ab98')
level = town.base(15.1)-.55
quay, hw = level+.2, half_bega


def val(i, j):
    x = -60+.4*i
    d = bega(x)+(hw+.15)*(j/8-1)
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,level+.012*cos(1.9*x-.7*d+t)+.006*sin(4.1*x+1.3*d+.6*t))


grid_mesh('Bega',300,16,val,'Fjord')
shore = [-60.+1.2*i for i in range(101)]
p, walk, grass, wall, lawn = (city_parts() for _ in range(5))


def fasie(b, a, c, o0, z0, o1, z1, m):
    """A strip along the canal between two offsets from its centre line, from x = a to c."""
    b.face([(a,bega(a)+o0,z0(a) if callable(z0) else z0),(c,bega(c)+o0,z0(c) if callable(z0) else z0),
            (c,bega(c)+o1,z1(c) if callable(z1) else z1),(a,bega(a)+o1,z1(a) if callable(z1) else z1)],m)


for j,(a,c) in enumerate(zip(shore,shore[1:])):
    fasie(grass,a,c,near_bank,lambda x: sol(x,bega(x)+near_bank),-hw-.45,quay+.01,'Gazon')
    fasie(walk,a,c,-hw-.45,quay,-hw,quay,'Alee')
    fasie(walk,a,c,hw,quay,hw+.65,quay,'Alee')
    fasie(grass,a,c,hw+.65,quay-.01,far_bank,lambda x: sol(x,bega(x)+far_bank),'Gazon')
    fasie(wall,a,c,hw,level-.3,hw,quay,'Piatră')
    fasie(grass,a,c,far_bank,lambda x: sol(x,bega(x)+far_bank),hw+3.1,lambda x: sol(x,bega(x)+hw+3.1),'Gazon')
    for i in range(8):                               # under the first streets of the town
        o, r = hw+3.1+i, hw+4.1+i
        fasie(lawn,a,c,o,lambda x: sol(x,bega(x)+o)-.022*(i > 0),r,lambda x: sol(x,bega(x)+r)-.022,'Gazon')
    t = atan2(bega(c)-bega(a),c-a)
    Plot(wall,(a+c)/2,(bega(a)+bega(c))/2+hw+.06,quay+.004*(j%2),t).block(0,0,0,hypot(c-a,bega(c)-bega(a))+.02,.16,.07,'Bordură')
    Plot(wall,(a+c)/2,(bega(a)+bega(c))/2-hw-.06,quay+.004*(j%2),t).block(0,0,0,hypot(c-a,bega(c)-bega(a))+.02,.16,.07,'Bordură')
# Return the quay behind the eastern bridge. From the far tab the eye
# can see the waterline under the oblique span, behind the kerb.
Plot(wall,10.8,bega(10.8)+hw+.16,quay-.25,.017).block(0,0,0,2.4,.26,.44,'Beton')
walk.draw('Towpath',0,0,0)
grass.draw('Bank',0,0,0)
lawn.draw('Continuous park',0,0,0)
wall.draw('Bega • cheiuri',0,0,0)


class Rampa(Plot):
    """Local axes that climb with v, for a bridge between banks of unequal height."""
    slope = 0.

    def add(self, vs, fs, m):
        super().add([(u,v,w+self.slope*v) for u,v,w in vs],fs,m)


def pod(p, x, turn, w, tint):
    """A concrete bridge in three flat arches, with four pillars at its heads. Returns its deck as z(v)."""
    d, l = bega(x), 2*hw+2.1
    z0, z1 = (sol(x-v*sin(turn),d+v*cos(turn)) for v in (-l/2,l/2))
    q = Rampa(p,x,d,level,turn)
    q.slope = (z1-z0)/l
    top = (z0+z1)/2-level+.05
    for s in (-1,1):
        f = Plot(q,s*w/2,0.,0.,s*pi/2)
        for c,b in ((-2.3,1.9),(0.,2.3),(2.3,1.9)):
            u = [(c*s-b/2*cos(pi*i/10),.1+.5*sin(pi*i/10)) for i in range(11)]
            for (a,h),(e,g) in zip(u,u[1:]):
                f.face([(a,0.,h),(e,0.,g),(e,0.,top),(a,0.,top)],tint)
                f.face([(e,0.,g),(a,0.,h),(a,w/2,h),(e,w/2,g)],'Beton')
        for c in (-1.25,1.25):
            f.block(c*s,0.,(top-.4)/2,.3,.14,top+.4,tint)
        for c in (-3.65,3.65):
            f.block(c*s,.02,top/2-.1,.86,.04,top+.2,tint)
        f.block(0.,-.03,top+.03,l,.12,.07,'Bordură')
        f.block(0.,.02,top+.27,l,.06,.05,'Bordură')
        for i in range(41):
            f.block((i-20)*.195,.02,top+.15,.07,.05,.2,'Bordură')
    q.block(0.,0.,top-.03,w-.02,l,.08,'Asfalt')
    for s in (-1,1):
        q.block(s*(w/2-.13),0.,top+.03,.24,l,.06,'Trotuar')
        for e in (-1,1):
            q.block(s*(w/2+.02),e*(l/2-.05),top+.24,.34,.34,.82,tint)
            q.block(s*(w/2+.02),e*(l/2-.05),top+.68,.42,.42,.08,'Bordură')
            lathe(q,s*(w/2+.02),e*(l/2-.05),[(top+.72,.12),(top+.8,.06),(top+1.05,.05)],'Fier',6)
            lathe(q,s*(w/2+.02),e*(l/2-.05),[(top+1.05,.06),(top+1.13,.11),(top+1.22,.1),(top+1.28,.03)],'opal',6)
    return lambda v: top+level+.012+q.slope*v


def drum(points, w, m='Asfalt', name='Road bed', up=.012):
    """A road or a path on the lie of the land."""
    p, run = city_parts(), []
    for (x0,d0),(x1,d1) in zip(points,points[1:]):
        n = max(1,round(hypot(x1-x0,d1-d0)/.5))
        run += [(x0+(x1-x0)*i/n,d0+(d1-d0)*i/n) for i in range(n)]
    run.append(points[-1])
    edge = []
    for i,(x,d) in enumerate(run):
        (a,b), (c,e) = run[max(0,i-1)], run[min(len(run)-1,i+1)]
        k = w/2/hypot(c-a,e-b)
        edge.append([(x+s*(e-b)*k,d-s*(c-a)*k,sol(x,d)+up) for s in (-1,1)])
    for (a,b),(c,e) in zip(edge,edge[1:]):
        p.face([a,b,e,c],m)
    p.draw(name,0,0,0)


p = city_parts()
stanga, dreapta = -9.4, 10.2
z_stanga = pod(p,stanga,radians(-24.),1.6,'Nisip')
z_dreapta = pod(p,dreapta,radians(24.),2.2,'Piatră')
p.draw('Podurile',0,0,0)



def pe(points, d):
    """Where a road crosses depth d."""
    for (x0,d0),(x1,d1) in zip(points,points[1:]):
        if min(d0,d1) <= d <= max(d0,d1):
            return x0+(x1-x0)*(d-d0)/(d1-d0)
    return points[0][0] if abs(d-points[0][1]) < abs(d-points[-1][1]) else points[-1][0]


vest = [(dreapta+(hw+.6)*sin(radians(24.)),bega(dreapta)-(hw+.6)*cos(radians(24.))),(dreapta+(hw+1.8)*sin(radians(24.)),bega(dreapta)-(hw+1.8)*cos(radians(24.))),(12.9,6.8),(13.5,0.),(13.7,-6.4)]
est = [(stanga-(hw+.6)*sin(radians(24.)),bega(stanga)-(hw+.6)*cos(radians(24.))),(stanga-(hw+1.8)*sin(radians(24.)),bega(stanga)-(hw+1.8)*cos(radians(24.))),(-12.2,6.8),(-12.9,0.),(-13.1,-5.2)]
for way,w in ((est,1.5),(vest,2.1)):
    drum(way,w+.5,'Trotuar','Plain',.016)
    drum(way,w,up=.03)


group('14  •  Elisabetin, Iosefin și câmpia')
town.avenue([(stanga+1.8,bega(stanga)+hw+1.),(-5.9,34.),(-2.6,56.),(1.6,104.)],1.5)
town.avenue([(dreapta-1.8,bega(dreapta)+hw+1.),(10.6,32.),(17.,50.),(30.,90.)],1.7)
town.put(bd.church(5.,2,wall='e9dcc4',cap='4c5b64',roof='8d5a48',head='needle',pointed=True),*town.spot(-6.9,.477),.42,name='Biserica romano-catolică din Elisabetin',flood=.35)
town.put(bd.church(3.8,1,wall='f1dfb4',cap='5d8f7e',roof='a8553d',head='helm'),*town.spot(9.2,.462),-.5,name='Biserica romano-catolică din Iosefin',flood=.35)
town.put(bd.tower(4.,1.15,sides=16,top=1.4,wall='c58a5e',cap='a8553d'),*town.spot(12.6,.458),name='Turnul de apă din Iosefin',flood=.3)
town.put(bd.chimney(4.4,bands='c2503a'),*town.spot(5.7,.428),name='CET Sud')
town.put(bd.skyscraper(3.1,2.,1.,style='slab',tone='d9cdbb'),*town.spot(-3.9,.444),.3,name='Institutul de Sudură')


def zona(x, d):
    """Villas and gardens behind the canal, then streets, then the estates of Girocului and Șagului before the fields."""
    k = int(abs(3.7*x+1.9*d)//7)
    if d < 30.:
        return ('villas','quarter','villas','park','villas')[k%5]
    if d < 52.:
        return ('quarter','villas','quarter','villas','quarter','park')[k%6]
    if d < 78.:
        return ('quarter','estate','villas','estate','park','villas','estate')[k%7]
    return ('villas','copse','village','field','villas','copse','field')[k%7]


town.fill(zona,walls=('f0dfbb','e8c48f','efe6d3','dfae90','d3d2c4','cfd6b6','e9cfa8'),roofs=('a8583f','86503f','a0664c','776a63','b06f52','6d6864'),
          roof=('hip','gable','hip','mansard'),slabs=(4,4,5,8,10),parks=.1,lamps=3,leafy=1.9,where=lambda x,d: d > bega(x)+hw+3.2)
town.stats()
bd.air(day='a9c4e2',evening='c9a7ae')
bd.plain('Câmpia Banatului',7,near=100.,far=165.,level=town.base(100.)-.05,top=.395,haze=(.24,.56),paint=60.)
bd.hills('Munții Vârșețului',[(-40,.2),(-25,.36),(-21,.62),(-18.6,.8),(-16.8,1.05),(-15.2,.86),(-13.2,.66),(-10.5,.5),(-7.6,.26),(-3,.1),(40,.08)],d=184.,foot=.396,haze=.66,sky=.24)


group('15  •  Parcuri și straturi')
frunze = [foliage('Frunze '+h,h) for h in ('476f33','5f8d3c','7aa545','96b852','b2c466','43692f','d0b254','8fa54a','a9ba5e')]


class Dumbrava:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self, name, breeze=.34):
        self.name, self.breeze, self.leaves, self.wood = name, breeze, Batch(frunze), city_parts()

    def pom(self, x, d, h, r, *, n=230, tones=(1,1,2,2,3), z=None, trunk=.2):
        look = Random(round(x*971)+round(d*389))
        z = sol(x,d)+.02 if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.56*h,.028*h+.008,'Bark',.018*h,5)
        middle, tall, first = z+h*(1+trunk)/2, h*(1-trunk)/2, look.uniform(0,pi)
        lobes = [(0.,0.,-.1,.72),(look.uniform(-.2,.2),look.uniform(-.2,.2),.5,.5)]
        for j in range(6):
            a, o = first+j*pi/3+look.uniform(-.3,.3), look.uniform(.42,.62)
            lobes.append((o*cos(a),o*sin(a),look.uniform(-.42,.24),look.uniform(.38,.58)))
        total = sum(q*q for *_,q in lobes)
        for a,b,c_,q in lobes:
            m, spin = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), spin+2.39996*j
                o, f = Vector((e*cos(t),e*sin(t),s)), q*look.uniform(.86,1.1)
                at = Vector((x+(a+o.x*f)*r,d+(b+o.y*f)*r,middle+(c_+o.z*f)*tall))
                side = Vector((-sin(t),cos(t),0))
                along = side.lerp(o.cross(side),look.random())
                along = (along+o*look.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
                l = r*look.uniform(.1,.165)*(260/n)**.42
                tone = 0 if s < -.2 and look.random() < .6 else look.choice(tones)
                self.leaves.face([xyz(*(at+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],tone)
        # The core keeps the light from shining straight through the crown.
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),middle+tall*c_) for j in range(6)] for c_,q in ((-.8,.36),(-.15,.74),(.6,.42))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([xyz(*w) for w in core[2]],5)
        span.finish()

    def brad(self, x, d, h, r, *, z=None, n=170):
        """A spruce: whorls of short boughs round a cone."""
        look = Random(round(x*613)+round(d*277))
        z = sol(x,d) if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.3*h,.03*h,'Bark',.02*h,5)
        core = [[(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),z+h*c_) for j in range(6)] for c_,q in ((.14,.72),(.5,.4),(.97,.02))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        for j in range(n):
            t = ((j+.5)/n)**.62
            a, w = 2.39996*j, r*(1.04*t+.02)
            out, side = Vector((cos(a),sin(a),0)), Vector((-sin(a),cos(a),0))
            at = Vector((x,d,z+h*(1.-.88*t)))+out*w*.72
            l = r*look.uniform(.2,.3)
            tip = at+out*l-Vector((0,0,.5*l))
            self.leaves.face([xyz(*w) for w in (at-out*.3*l,(at+tip)/2-side*.4*l,tip,(at+tip)/2+side*.4*l)],look.choice((0,0,5,1)))
        span.finish()

    def salcie(self, x, d, h, *, z=None, strands=150):
        """A weeping willow. The strands hang almost to the ground."""
        look = Random(round(x*571)+round(d*311))
        z = sol(x,d) if z is None else z
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.05,z+.6*h,.045*h,'Bark',.02*h,6)
        core = [[(x+h*q*cos(j*pi/3),d+h*q*sin(j*pi/3),z+h*c_) for j in range(6)] for c_,q in ((.34,.24),(.62,.3),(.86,.16))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([xyz(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],1)
        self.leaves.face([xyz(*w) for w in core[2]],2)
        for j in range(strands):
            a, w = 2.39996*j, h*look.uniform(.14,.44)
            at, out, side = Vector((x+w*cos(a),d+w*sin(a),z+h*(1.-1.1*(w/h)**1.7))), Vector((cos(a),sin(a),0)), Vector((-sin(a),cos(a),0))
            low = z+h*look.uniform(.08,.26)
            while at.z > low:
                e = at-Vector((0,0,look.uniform(.09,.12)*h))+out*look.uniform(-.006,.012)*h+side*look.uniform(-.016,.016)*h
                l, tone = .021*h, look.choice((3,4,4,7,8,2))
                self.leaves.face([xyz(*w) for w in (at,(at+e)/2-side*l+out*.01*h,e-Vector((0,0,.03*h)),(at+e)/2+side*l+out*.01*h)],tone)
                at = e
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.draw('Trunchiuri',0,0,0)


lampi = ((-6.4,-2.6,15.),(-9.8,2.4,15.),(-13.6,-3.6,14.),(7.2,-2.4,15.),(9.6,2.6,15.),(15.4,-3.4,14.),(-4.2,4.6,14.),(4.6,4.9,14.),(-17.6,4.1,14.),(18.6,3.9,14.),
         (14.8,4.6,12.),(-14.9,6.4,12.),(-2.2,8.3,13.),(3.9,8.4,13.),(20.4,-3.,14.),(-19.4,-3.6,14.),(16.6,-.4,13.),(-10.8,4.2,13.),(10.8,-3.4,0.))
for x,d,_ in lampi:
    plots.reserve(x,d,.6,.6,fixed=True)

tei = Dumbrava('Lime avenue')
for side in (-1,1):
    for i in range(18):
        s = 1.9+2.5*i
        h = look.uniform(1.25,1.65)*(1+.2*s/45)
        tei.pom(*pt(side*.655*half(s),s+look.uniform(-.25,.25)),h,h*look.uniform(.34,.4),n=560,trunk=.24,tones=look.choice(((1,2,2,3),(2,2,3,3),(1,1,2,2),(2,3,3,4))))
tei.done()

parc = Dumbrava('Museum gardens')
for x,d,h,r in ((-4.7,-1.,1.9,.8),(-6.3,.9,2.3,1.),(-5.,3.4,2.,.86),(-7.7,-3.4,1.9,.8),(-8.9,-.6,2.4,1.05),(-7.9,3.9,2.,.9),(5.5,-1.5,1.8,.76),(6.8,.6,2.3,1.),(5.5,3.5,2.,.86),(8.3,-3.4,1.9,.8),(9.2,-.4,2.4,1.05),(8.4,4.2,2.,.9)):
    parc.pom(x,d,h,r,n=520,tones=look.choice(((1,1,2),(1,2,2,3),(2,2,3))))
    plots.reserve(x,d,1.7,1.7,fixed=True)
for x,d,h in ((-3.9,1.4,1.5),(4.5,1.2,1.4),(-10.6,1.4,2.2),(10.9,1.9,2.1),(-15.6,-2.6,2.4),(16.4,-4.1,2.3),(-17.1,2.7,2.2),(18.3,1.2,2.4),(-6.6,5.7,1.6),(7.1,5.9,1.6)):
    parc.brad(x,d,h,.3*h)
    plots.reserve(x,d,.9,.9,fixed=True)
for i in range(1300):
    side = look.choice((-1,1))
    x, d = side*look.uniform(4.6,24.), look.uniform(-10.8,7.9)
    if d < pt(x,-3.2)[1]+.4 or abs(x-pe(est,d)) < 1.75 or abs(x-pe(vest,d)) < 2.05 or abs(d-4.9-.06*x) < .5 or hypot(abs(x)-17.6,d-2.) < 1.7:
        continue
    r = look.uniform(.55,1.)
    if plots.fits(x,d,1.5*r,1.5*r):
        plots.reserve(x,d,1.5*r,1.5*r,fixed=True)
        parc.pom(x,d,r*look.uniform(2.1,2.7),r,n=round(330*r+60),tones=look.choice(((1,1,2),(1,2,2),(2,2,3),(1,2,3),(0,1,1,2),(2,3,6))))
parc.done()

mal = Dumbrava('Riverside avenue')
for x,o,h in ((-21.4,1.7,2.3),(-18.2,1.9,2.4),(-15.,1.7,2.2),(-12.2,1.9,2.3),(-5.1,1.7,2.3),(-2.9,1.9,2.5),(2.6,1.7,2.3),(4.7,1.9,2.5),(6.6,1.7,2.1),(12.9,1.9,2.4),(15.6,1.7,2.3),(18.4,1.9,2.4),(21.6,1.7,2.3)):
    mal.salcie(x,bega(x)+hw+o,h)
for x,h in ((-14.6,1.7),(-7.6,1.35),(6.4,1.35),(15.4,1.7),(19.8,1.6)):
    mal.salcie(x,bega(x)-hw-1.05,h)
for i in range(52):
    x = -25.+i+look.uniform(-.3,.3)
    if min(abs(x-stanga-2.2),abs(x-dreapta+2.2)) > 1.4:
        mal.pom(x,bega(x)+hw+look.uniform(2.7,3.6),look.uniform(1.3,2.),look.uniform(.55,.78),n=190,tones=look.choice(((1,1,2),(1,2,2),(2,2,3),(1,2,3))))
for x,h in ((-20.,2.8),(-13.6,2.7),(-6.4,2.5),(-3.9,2.8),(3.6,2.6),(7.6,2.7),(14.2,2.8),(20.,2.7)):
    mal.pom(x,bega(x)+hw+2.9,h,.32*h,n=260,tones=(0,1,1,2),trunk=.12)
mal.done()

curte = Dumbrava('Courtyard trees')
for x,d,h,r in ((-15.6,-47.6,1.9,.72),(-13.7,-47.9,2.1,.8),(-12.1,-47.6,1.7,.64),(-15.,-49.6,2.,.76),(-12.8,-49.8,1.9,.72),(-14.3,-51.9,2.1,.8),(-12.,-52.2,1.8,.7),(-16.4,-51.6,1.9,.72),(-13.4,-54.2,2.1,.8),(-11.4,-54.6,1.8,.7)):
    curte.pom(x,d,h,r,n=420,z=.03,tones=look.choice(((1,1,2),(1,2,2,3),(2,2,3))))
for side in (-1,1):                                    # young trees along the streets behind the palaces
    for i in range(15):
        s = 1.2+2.35*i
        for o in (3.95,5.35):
            x, d = lat(side,4.*(1+.3*s/36)+o,s)
            if abs(x) < 19 and i%5 != 3 and plots.fits(x,d,.4,.4):
                curte.pom(x,d,look.uniform(.95,1.25),look.uniform(.34,.42),n=150,z=.0,trunk=.3,tones=look.choice(((1,2,2,3),(2,2,3,3))))
for a,b,c_,e in curti:
    for _ in range(34):
        m, f = look.uniform(.12,.88), look.uniform(.12,.88)
        x, d = ((a[i]*(1-m)+b[i]*m)*(1-f)+(e[i]*(1-m)+c_[i]*m)*f for i in (0,1))
        if abs(x) < 22 and plots.fits(x,d,.75,.75):
            plots.reserve(x,d,.75,.75,fixed=True)
            curte.pom(x,d,look.uniform(1.1,1.7),look.uniform(.42,.62),n=190,tones=look.choice(((1,1,2),(1,1,2),(2,3,3),(1,2,3),(2,3,6))))
curte.done()

# Flower beds. Ribbons of begonias and marigolds between clipped hedges.
flori = []
for tone,shade in (('d8433a','96292a'),('f2c13a','c98a22'),('8a57a6','5d3a78'),('f6f1e6','cfd3b0'),('e0709a','a9446c'),('e8823a','b3551f')):
    flori.append('Flori '+tone)
    surface(flori[-1],tone,.85,texture=(shade,(9.,9.,9.),.04))
p, verde_ = city_parts(), city_parts()


def panglica(points, w, m, h=.09):
    """A ribbon of flowers along (t, s) points of the square."""
    run = [pt(*q) for q in points]
    edge = []
    for i,(x,d) in enumerate(run):
        (a,b), (c,e) = run[max(0,i-1)], run[min(len(run)-1,i+1)]
        k = w/2/max(1e-6,hypot(c-a,e-b))
        edge.append([(x+s*(e-b)*k*g,d-s*(c-a)*k*g,z) for s,g,z in ((-1,1.,.03),(-1,.7,.03+h),(1,.7,.03+h),(1,1.,.03))])
    for lo,hi in zip(edge,edge[1:]):
        for j in range(3):
            p.face([lo[j],lo[j+1],hi[j+1],hi[j]],m)
    p.face(edge[0][::-1],m)
    p.face(edge[-1],m)


for j,(s0,s1) in enumerate(paturi):
    w0, w1 = .29*half(s0), .29*half(s1)
    for a in (-1,1):
        (x0,d0), (x1,d1) = pt(a*w0,s0), pt(a*w1,s1)
        Plot(verde_,(x0+x1)/2,(d0+d1)/2,0.,atan2(d1-d0,x1-x0)).block(0,0,.09,hypot(x1-x0,d1-d0),.14,.2,'Gard viu')
        for o,m in ((.2,2*j),(.36,2*j+1)):
            panglica([(a*(w0-o),s0+o),(a*(w1-o),s1-o)],.15,flori[m%6])
    for s,w,o in ((s0,w0,.2),(s1,w1,-.2)):
        panglica([(-w+.5,s+o),(w-.5,s+o)],.15,flori[(2*j)%6])
    # Two waves cross down the middle, with a round bed in every eye.
    n, turns = round((s1-s0)/.09), 2 if s1-s0 > 3.5 else 1
    for shift,m in ((0.,j+3),(pi,j+4)):
        panglica([((.36*w0+.36*(w1-w0)*i/n)*sin(2*pi*turns*i/n+shift),s0+.6+(s1-s0-1.2)*i/n) for i in range(n+1)],.17,flori[m%6],.1 if shift else .085)
    for i in range(2*turns):
        s = s0+.6+(s1-s0-1.2)*(i+.5)/(2*turns)
        lathe(p,*pt(0.,s),[(.02,.17),(.1,.15),(.16,.06)],flori[(j+i)%6],9)
    for s in (s0,s1):
        x, d = pt(0.,s)
        Plot(verde_,x,d,0.,axis).block(0,0,.075,.58*half(s)+.1,.14,.2,'Gard viu')
    for a in (-1,1):
        for s,w in ((s0+.36,w0),(s1-.36,w1)):
            lathe(verde_,*pt(a*(w-.6),s),[(0.,.1),(.12,.17),(.62,.02)],'Gard viu',7)
p.draw('Piața Victoriei • flori',0,0,0)
verde_.draw('Piața Victoriei • gard viu',0,0,0)

# Timfloralis. Each side of the parterre has a walk through three gates.
# Work in the flared paths, with the feet clear of the lamps and hedges.
def poarta(q, width, palette, rng):
    h = .46
    archivolt(q,0.,-.074,h,width-.077,width-.077,.154,.148,'Gard viu',16)
    archivolt(q,0.,-.057,h,width-.095,width-.095,.022,.114,'Aur',16)
    for sign in (-1,1):
        x = sign*width
        lathe(q,x,0.,[(.01,.105),(.17,.14),(.196,.13)],'Tablă roșie',8)
        lathe(q,x,0.,[(.152,.143),(.18,.145)],'Bordură',8)
        lathe(q,x,0.,[(.18,.09),(h+.01,.078)],'Gard viu',8)
    # Loose sprays of two colours. The denser side changes as the garland
    # winds over the frame. Each cluster has a distinct front and back.
    petals = [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)]
    n = round(pi*width/.085)
    for i in range(-3,n+4):
        a = pi*max(0,min(i,n))/n
        z = h+.078*min(0,i,n-i)
        for j,radial in enumerate((.064*sin(5*a),.087)):
            r = width+radial+rng.uniform(-.025,.025)
            x,y = r*cos(a), (.008 if j else -.093)+rng.uniform(-.026,.026)
            w = z+r*sin(a)
            size = rng.uniform(.076,.118) if not j else rng.uniform(.054,.09)
            tone = palette[(i//4+j)%len(palette)]
            vs = [(x+size*cos(k*pi/2+a),y,w+size*sin(k*pi/2+a)) for k in range(4)]
            q.add(vs+[(x,y-size,w),(x,y+size,w)],petals,flori[tone])
    for i in range(1,10):
        a = i*pi/10
        x, z = (width-.103)*cos(a), h+(width-.103)*sin(a)
        lathe(q,x,-.055,[(z-.034,.009),(z,.034),(z+.03,.012)],'opal',5)


p, rose = city_parts(), Random(2015)
for s,tones in ((14.25,(5,1,3,0)),(23.35,(2,4,3,4)),(32.85,(0,4,3,0))):
    for side in (-1,1):
        x, d = pt(side*.408*half(s),s)
        radius = .091*half(s)
        poarta(Plot(p,x,d,0.,axis+side*.408*flare),radius,tones,rose)
        lamp('Timfloralis',xyz(x,d-.19,.34+radius),8.,.14,'ffd493')
p.draw('Piața Victoriei • Timfloralis',0,0,0)

# Cathedral Park: walks, round beds and low shrubs between the apse and the canal, so that the water stays in view.
drum([(-11.05,7.5),(-6.,8.6),(-1.6,9.1),(3.2,9.),(7.,8.4),(11.45,7.5)],.62,'Alee','Allée',.016)
drum([(-1.2,4.8),(-1.6,9.1)],.6,'Alee','Allée',.018)
drum([(2.2,4.8),(3.2,9.)],.6,'Alee','Allée',.018)
for t0,t1 in ((-24.,-13.45),(-11.45,-3.4),(4.,11.75),(14.35,24.)):
    drum([(t0,4.9+.06*t0),(t1,4.9+.06*t1)],.6,'Alee','Allée',.018)
p, verde_ = city_parts(), city_parts()
for x,d,r,m in ((.8,6.9,.62,0),(-3.9,7.1,.46,1),(5.3,7.,.46,4),(-7.4,7.3,.4,2),(8.8,6.6,.4,5),(-17.6,2.,.8,0),(17.6,2.,.8,1)):
    z = sol(x,d)
    for k,(a,b,h) in enumerate(((1.,.8,.05),(.78,.5,.09),(.48,.2,.13))):
        rings(p,[[(x+r*c_*cos(i*pi/8),d+r*c_*sin(i*pi/8),z+w) for i in range(16)] for w,c_ in ((-.02,a),(h,a),(h+.02,b))],flori[(m+2*k)%6] if k else 'Gard viu')
    lathe(verde_,x,d,[(z,.1),(z+.16,.17),(z+.6,.02)],'Gard viu',7)
for i in range(60):
    x = look.uniform(-8.6,9.4)
    d = bega(x)-hw-1.25+look.uniform(-.1,.1)
    if abs(x-.6) > .8 and i%3:
        r = look.uniform(.12,.2)
        lathe(verde_,x,d,[(sol(x,d)-.03,.8*r),(sol(x,d)+.6*r,r),(sol(x,d)+1.3*r,.3*r)],'Gard viu',7,look.uniform(0,1))
p.draw('Parcul Catedralei • straturi',0,0,0)
verde_.draw('Parcul Catedralei • tufe',0,0,0)


group('16  •  Fântâna, Lupa și răstignirea')
FANTANA, LUPA, CRUCE = 26.6, 19., .9


def peste(q, a, r, h):
    """A leaping fish: a bent body with a forked tail."""
    f = Plot(q,r*cos(a),r*sin(a),h,a+pi/2)
    lant(f,[(0.,.3,-.06,.03),(0.,.2,.0,.07),(0.,.02,.12,.12),(0.,-.16,.2,.1),(0.,-.28,.2,.04)],'Bronz',7)
    for s in (-1,1):
        f.add([(0.,.28,-.07),(s*.1,.42,.02),(s*.02,.36,-.02)],[(0,1,2),(2,1,0)],'Bronz')
    f.add([(0.,.1,.16),(0.,-.06,.29),(0.,-.1,.24)],[(0,1,2),(2,1,0)],'Bronz')


p = city_parts()
q = Plot(p,*pt(0.,FANTANA),0.,axis)
lathe(q,0.,0.,[(-.02,2.),(.06,2.),(.06,1.62)],'Bordură',24,caps=False)
rings(q,[[(r*cos(i*pi/12),r*sin(i*pi/12),z) for i in range(24)] for z,r in ((.06,1.62),(.24,1.58),(.24,1.44),(.05,1.44))],'Piatră',False)
lathe(q,0.,0.,[(.02,.5),(.3,.42),(.34,.62),(.4,.62)],'Piatră',12)
for i in range(3):
    peste(q,i*2*pi/3+.5,.26,.46)
lathe(q,0.,0.,[(.4,.1),(.7,.07),(.74,.2),(.78,.2)],'Bronz',8)
for i in range(20):
    a = 2*pi*i/20
    curve = [((1.33-.72*t)*cos(a),(1.33-.72*t)*sin(a),.12+.2*t+1.9*t*(1.-t)) for t in (.0,.14,.3,.47,.64,.82,1.)]
    for u,v in zip(curve,curve[1:]):
        q.tube(u,v,.013,'Spumă',n=4)
lant(q,[(0.,0.,.78,.03),(0.,0.,1.12,.045),(0.,0.,1.36,.012)],'Spumă',6)
p.draw('Fântâna cu pești',0,0,0)
x, d = pt(0.,FANTANA)
mesh('Fântâna • apă',[xyz(x+1.46*cos(i*pi/12),d+1.46*sin(i*pi/12),.17) for i in range(24)],[tuple(range(24))],'Fjord')
for i in range(3):
    a = 2*pi*i/3-pi/2
    # Light the jets without reflecting the three bulbs on the surface.
    lamp('Fântâna • pești',xyz(x+.87*cos(a),d+.87*sin(a),.34),11.,.21,'bceceb').visible_glossy = False

p = city_parts()
q = Plot(p,*pt(0.,LUPA),0.,axis)
for w,z in ((1.5,.05),(1.15,.13),(.8,.21)):
    q.block(0.,0.,z,w,w,.09,'Piatră')
corp(q,-.24,.24,-.24,.24,.25,.62,'Piatră')
lathe(q,0.,0.,[(.62,.17),(.68,.15),(1.36,.12),(1.4,.13)],'Stuc',12)
corp(q,-.17,.17,-.17,.17,1.4,1.46,'Piatră')
corp(q,-.27,.27,-.12,.12,1.46,1.52,'Bronz')
f = Plot(q,0.,0.,1.52,0.,1.25)                         # the she-wolf turns her head to the square
lant(f,[(-.19,0.,.17,.04),(-.08,0.,.17,.05),(.08,0.,.18,.06),(.16,0.,.21,.045)],'Bronz',7)
lant(f,[(.16,0.,.22,.045),(.23,-.03,.25,.035),(.29,-.09,.23,.018)],'Bronz',6)
for u,v in ((-.17,-.03),(-.15,.03),(.13,-.03),(.15,.03)):
    lant(f,[(u,v,.15,.022),(u,v,0.,.014)],'Bronz',4)
lant(f,[(-.2,0.,.17,.014),(-.25,0.,.08,.01)],'Bronz',4)
for u in (-.05,.05):
    lant(f,[(u,-.01,0.,.022),(u,-.01,.07,.026),(u,-.01,.1,.012)],'Bronz',5)
p.draw('Lupa Capitolina',0,0,0)

p = city_parts()
q = Plot(p,*pt(0.,CRUCE),0.,axis)
corp(q,-.4,.4,-.3,.3,-.02,.1,'Piatră')
q.tube((0.,.05,.1),(0.,-.02,1.02),.045,'Inox',.03,4)
q.tube((-.3,0.,.72),(.3,0.,.78),.035,'Inox',n=4)
q.tube((-.2,.02,.3),(.0,0.,.62),.02,'Inox',n=4)
p.draw('Răstignirea lui Paul Neagu',0,0,0)


group('17  •  Tramvaie, mașini și terase')
road, wire = city_parts(), city_parts()
linie = [pt(t,-1.22) for t in (-62.,-20.,0.,20.,62.)]
tramway(road,wire,linie,[(s*.3,-.004,.46,'Pavaj') for s in (-1,1)]+[(s*.3+e*.08,.008,.03,'Fier') for s in (-1,1) for e in (-1,1)],(-.3,.3),.84,wire_mat='Fier',wire_radius=.006)
road.draw('Road bed',0,0,0)
for i in range(9):
    for s in (-1,1):
        t = -21.+5.2*i
        q = Plot(wire,*pt(t,-1.22+s*1.16),0.,axis)
        q.vertical(0,0,0.,.94,.02,'Fier',.014,5)
        q.tube((0,0,.86),(0,s*1.16,.86),.008,'Fier',n=4)
wire.draw('Tramvai • fire',0,0,0)


def tramvai(p, x, d, a, length=3.3, low='6a3f8f', high='f6f2ec'):
    """An articulated tram in violet and white."""
    p, n, w = Plot(p,x,d,.0,a,1.22), 5, .13
    for i in range(n):
        lo, hi = -length/2+i*length/n+.02, -length/2+(i+1)*length/n-.02
        nose0, nose1 = .1*(i == 0), .1*(i == n-1)
        for z0,z1,out,m,cut in ((.03,.07,.94,'Fier',0.),(.07,.17,1.,low,0.),(.17,.29,.985,'honey' if i%2 else 'cool',.6),(.29,.34,1.,high,1.),(.34,.38,.8,'d9dcdf',1.)):
            a0, a1 = lo+nose0*(z0 > .1)*cut, hi-nose1*(z0 > .1)*cut
            rings(p,[[(a0,-w*out,z),(a1,-w*out,z),(a1,w*out,z),(a0,w*out,z)] for z in (z0,z1)],m)
        for k in (.25,.5,.75):
            for s in (-1,1):
                p.block(lo+(hi-lo)*k,s*w,.23,.03,.012,.12,high)
        if i < n-1:
            p.block(hi+.02,0,.19,.05,.2,.24,'Fier')
    p.tube((0,-.04,.37),(.16,0,.5),.008,'Fier',n=4)
    p.tube((.16,0,.5),(.02,0,.66),.008,'Fier',n=4)
    p.block(.02,0,.665,.03,.2,.012,'Fier')
    for s in (-1,1):
        p.block(s*(length/2+.01),0,.12,.02,.16,.03,'opal')


p = city_parts()
tramvai(p,*pt(-1.3,-1.52),axis)
tramvai(p,*pt(5.6,-.92),axis+pi)
p.draw('Tramvaie',0,0,0)


def masina(p, x, d, a, paint, k=1.4, z=.0):
    q = Plot(p,x,d,z,a,k)
    rings(q,[[(x*c,y*c,z) for x,y in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for z,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(x,y,z) for x,y in r] for z,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),(.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    q.block(0,0,.03,.31,.17,.05,'Fier')
    for y in (-.05,.05):
        q.block(.198,y,.075,.012,.03,.022,'opal')
        q.block(-.198,y,.075,.012,.03,.022,'c0392b')


vopsea = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')
p = city_parts()
for t,s,a in ((-14.5,-.5,pi),(-11.8,-.5,pi),(-2.9,-.45,pi),(2.2,-.5,pi),(11.6,-.45,pi),(16.,-.5,pi),(-17.,-2.,0.),(-9.7,-1.98,0.),(-2.2,-2.,0.),(4.4,-1.98,0.),(9.8,-2.,0.),(13.4,-2.,0.),(18.4,-2.,0.)):
    masina(p,*pt(t,s),axis+a,look.choice(vopsea))
for side,o0 in ((-1,8.4),(1,8.4)):
    for i in range(13):                              # the streets behind the palaces
        s = 1.4+2.2*i+look.uniform(-.3,.3)
        wide = 4.*(1+.3*s/36)+3.7
        x, d = lat(side,wide+look.choice((.45,1.15)),s)
        if abs(x) < 18.5 and plots.fits(x,d,.3,.6):
            masina(p,x,d,axis+pi/2-side*radians(8.5)+look.choice((0.,pi)),look.choice(vopsea))
for t,s in ((7.6,16.),(10.4,15.8),(9.4,31.6),(12.,32.2),(-7.7,15.2),(-11.,15.4)):
    masina(p,*pt(t,s),axis+look.choice((0.,pi)),look.choice(vopsea))
for x0,z,turn_ in ((stanga,z_stanga,radians(-24.)),(dreapta,z_dreapta,radians(24.))):
    for v,o in ((-1.6,.36),(1.1,-.36),(2.3,.36)):
        masina(p,x0-v*sin(turn_)+o*cos(turn_),bega(x0)+v*cos(turn_)+o*sin(turn_),turn_+pi/2+pi*(o < 0),look.choice(vopsea),1.3,z(v))
p.draw('Mașini',0,0,0)

p = city_parts()


def umbrela(x, d, tone, r=.27, z=.0):
    p.vertical(x,d,z,z+.42,.012,'Fier',n=4)
    lathe(p,x,d,[(z+.34,r),(z+.36,r),(z+.48,.02)],tone,8)
    lathe(p,x,d,[(z,.03),(z+.13,.03),(z+.135,.11),(z+.15,.11)],'Alb',6)
    for k in range(3):
        p.block(x+.19*cos(2.1*k+d),d+.19*sin(2.1*k+d),z+.045,.075,.075,.09,'timber')


for side in (-1,1):
    for k,(a,b) in enumerate(((3.6,8.4),(10.,13.6),(18.4,22.),(24.6,28.6),(30.4,35.2),(37.6,42.))):
        for i in range(round((b-a)/.72)):
            s = a+.36+.72*i
            for j,share in enumerate((.76,.86)):
                umbrela(*pt(side*share*half(s),s+.36*j),('f3ead6','c9402f','2f6a58','f3ead6','e0a63e','7c4f9c')[(k+(side > 0)*2)%6],.25)
    for i in range(24):                              # benches face the beds
        s = 2.9+1.78*i
        q = Plot(p,*pt(side*.53*half(s),s),0.,axis+side*(pi/2+radians(4.)))
        q.block(0,0,.075,.32,.09,.02,'timber')
        q.block(0,.05,.14,.32,.015,.07,'timber')
        for u in (-.12,.12):
            q.block(u,.01,.035,.02,.09,.07,'Fier')
for x,o in ((-6.5,-1.3),(-5.9,-1.75),(-5.3,-1.35),(-4.7,-1.8),(-4.1,-1.35),(3.3,-1.3),(3.9,-1.75),(4.5,-1.35),(5.1,-1.8),(7.6,-1.35),(8.2,-1.75)):
    umbrela(x,bega(x)-hw+o,('f3ead6','c9402f','f3ead6','e0a63e')[round(x*2)%4],.29,sol(x,bega(x)-hw+o))
p.draw('Terase și bănci',0,0,0)


def vapor(p, x, o, turn, L, hull, cover):
    """A ferry of the Bega line, or a rowing boat without a cover."""
    q = Plot(p,x,bega(x)+o,level,turn)
    form = [(-.5,.62),(-.42,.86),(-.2,1.),(.1,1.),(.3,.82),(.42,.5),(.5,.06)]
    def ring(k, z):
        side = [(u*L*(1-.03*(1-k)),w*.155*L*k,z+.05*max(0.,u)**2*4) for u,w in form]
        return [(u,-w,z) for u,w,z in side]+[(u,w,z) for u,w,z in side[::-1]]
    rings(q,[ring(.74,-.12),ring(.95,.08),ring(1.,.18)],hull,False)
    rings(q,[ring(1.,.18),ring(1.04,.21),ring(.92,.21)],'Alb',False)
    q.face(ring(.9,.12),'timber')
    if cover:
        rings(q,[[(a*.36*L-.08*L,b*w,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((.2,.135*L),(.4,.13*L))],'honey',False)
        rings(q,[[(a*.38*L-.08*L,b*w,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((.4,.15*L),(.44,.15*L),(.47,.1*L))],cover)
    else:
        for s in (-1,1):
            q.tube((0.,s*.12*L,.22),(-.1*L,s*.5*L,.03),.012,'timber',n=4)
        q.vertical(-.06*L,0.,.14,.4,.05,look.choice(('b8433a','2f4d6e','e8dcc4')),.06,6)
        q.vertical(-.06*L,0.,.4,.5,.04,'ebad87',n=6)


p = city_parts()
vapor(p,-4.6,.7,.02,2.4,'f1ead8','f4c430')
vapor(p,15.6,.2,.1,2.4,'f1ead8','f4c430')
for x,o,t in ((2.9,-1.1,.06),(5.1,1.1,3.2),(-14.6,.4,-.1),(6.8,-.5,.1),(-2.6,-1.4,.2),(-16.2,1.3,3.),(18.4,1.4,.2)):
    vapor(p,x,o,t,1.05,look.choice(('8a5a3a','b8433a','2f5a48')),None)
p.draw('Bărci pe Bega',0,0,0)

group('18  •  Oameni')
haine = ['b8433a','2f4d6e','e8dcc4','6b7f4f','c98d3a','7a4a68','3b3f46','d9d4c8','4f8a8b','a35a3a']
grup = []
for i in range(74):
    s = look.uniform(.4,45.)
    share = look.choice((-1,1))*look.choice((.45,.46,.44,.93,.7))
    grup.append((*pt(share*half(s),s),.0,look.choice((1,2,2,3))))
for i in range(12):
    a = 2*pi*i/12
    x, d = pt(0.,FANTANA)
    grup.append((x+2.3*cos(a),d+2.3*sin(a),.0,look.choice((1,2,3))))
grup += [(*pt(t,s),.0,n) for t,s,n in ((-1.2,LUPA,2),(1.1,LUPA+.3,3),(-.9,1.5,2),(1.2,.7,2),(0.,-.3,3),(.6,-1.9,2),(-.7,-2.6,2),(.9,-3.2,3),(-1.6,-3.5,2),(2.3,-3.7,2),(-2.9,-3.1,1),(3.2,-3.,2),(-.4,-4.,2))]
strollers('Oameni • piață',51,grup,haine,.26)
strollers('Oameni • mal',53,[(x,bega(x)-hw-.25,quay,look.choice((1,2,2))) for x in (-16.3,-13.1,-8.2,-6.1,-3.3,-1.2,2.1,4.9,6.6,9.3,15.1,18.3)]+
          [(x,bega(x)+hw+.35,quay,look.choice((1,2))) for x in (-17.1,-8.8,-6.7,-2.1,1.4,3.9,8.7,15.4,20.1)],haine,.25)


group('19  •  Lumini')
stalpi = city_parts()


def felinar(x, d, power=0., h=.72, arms=2, z=None, tint='ffbd74'):
    """A cast-iron lantern with one or two globes. Only those with power light the ground."""
    z = sol(x,d) if z is None else z
    q = Plot(stalpi,x,d,z,axis)
    lathe(q,0,0,[(-.03,.045),(.08,.02),(h,.013)],'Fier',5)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.06),(s*.11,0,h),.01,'Fier',n=4)
        lathe(q,s*.11,0,[(h,.022),(h+.045,.05),(h+.1,.044),(h+.13,.01)],'opal',6)
    if power:
        lamp('Felinar',xyz(x,d,z+h+.2),power,.08,tint)


for i in range(14):
    for side in (-1,1):
        s = 3.4+3.1*i
        felinar(*pt(side*.5*half(s),s),17.+.2*s if (i+(side > 0))%2 == 0 else 0.)
for i in range(6):
    for side in (-1,1):
        s = 5.6+6.6*i
        if i%2 == (side > 0):
            felinar(*pt(side*.93*half(s),s),9.,.66,1)
for t,power in ((-18.,0.),(-14.,9.),(-9.,0.),(-5.4,9.),(5.4,9.),(9.,0.),(14.,9.),(18.,0.)):
    felinar(*pt(t,-2.55),power,.8)
for t,s,power in ((-2.6,-3.1,8.),(2.6,-3.1,8.),(-2.7,-4.6,0.),(2.7,-4.6,0.)):
    felinar(*pt(t,s),power)
for x,power in ((-17.6,8.),(-13.8,0.),(-8.4,9.),(-5.,0.),(-1.8,9.),(1.6,0.),(4.6,9.),(8.,0.),(10.2,9.),(15.6,0.),(18.6,8.)):
    felinar(x,bega(x)-hw-.36,power,.66,1,quay)
    felinar(x+1.6,bega(x+1.6)+hw+.56,8. if power == 0. else 0.,.66,1,quay)
for x,d,power in lampi:
    felinar(x,d,power,.7,1)
for side in (-1,1):                                    # the streets behind the palaces
    for s in (2.4,8.25,20.,25.9):
        felinar(*lat(side,4.*(1+.3*s/36)+5.3,s),12.,.8,1)
stalpi.draw('Felinare',0,0,0)


def spot(name, a, b, power, wide, tint='ffc684'):
    """A floodlight from a to b. Bright at night and dusk, dark by day."""
    ob = lamp(name,xyz(*a),power,wide,tint,xyz(*b))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.35,evening=.1,dusk=.75,night=1.)[phase],frame)


catedrala = Plot(None,.3,-3.6,0.,radians(-10.),.125)
for (a,b,power,wide) in (((-15.,-14.,2.),(-11.,3.,16.),60,.8),((15.,-14.,2.),(11.,3.,16.),60,.8),((0.,-12.,2.),(0.,4.,18.),40,.7),((25.,-2.,2.),(14.,12.,20.),46,.8),
                         ((24.,28.,2.),(12.,34.,14.),50,.8),((-11.,-4.,24.),(-4.,6.,40.),34,.5),((13.,-5.,24.),(5.,6.,40.),34,.5),((9.,15.,37.),(2.,33.,56.),30,.5),((-9.,15.,37.),(-2.,33.,56.),30,.5),
                         ((15.,12.,24.),(3.,31.,72.),95,.6),((-15.,12.,24.),(-3.,31.,72.),70,.6)):
    spot('Catedrala • proiector',catedrala.point(*a),catedrala.point(*b),power,wide)
for side,s,power in ((-1,34.,26),(-1,28.,26),(-1,19.6,20),(1,28.,22),(1,18.6,20),(1,12.,20),(1,35.,24)):
    x, d = pt(side*.8*half(s),s)
    a, b = lat(side,.1,s-.4)
    spot('Palate • proiector',(x,d,.15),(a,b,2.2),power,.8)
