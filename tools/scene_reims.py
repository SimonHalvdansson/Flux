"""Reims. The cathedral above its roofs, seen across the vineyards of the Montagne de Reims in October.

The view looks north, at 4 degrees, from the slope between Rilly and Villers-Allerand, ten kilometres away. The choir of
the cathedral points to about 58 degrees, so this side sees the west front with its two flat-topped towers at a slant on
the left, the long south flank with the flying buttresses and the angel spire over the choir on the right. St Remi lies
more than a kilometre nearer and to the right, the estate on the chalk pits farther right. The canal comes from the right
foreground and leaves on the left. The evening sun is in the west, on the left. Arranged for the picture: St Remi and the
estate have moved up to the cathedral, the post mill of Verzenay has come eight kilometres west, and the slope in front
is drawn two and a half times larger than the town.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 12.4, 200., 4.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,4.,3.72))

import backdrop as bd  # reads the camera above
from civic import lathe, polygon, rings, saloon, strollers, tricolour
from hillside import Batch, TreeSpan, color, foliage, key, moments

hasard = Random(1211)            # the year of the first stone

# --- Materials ---------------------------------------------------------------------------

for name,tone,shade in (
        ('Craie','e2c595','ba935f'), ('Piste','f8e4b9','dcc391'), ('Herbe','9a9f4d','6d7a37'), ('Pré','8f9c4b','667a3a'),
        ('Pavé','c3b59d','9f9078'), ('Chaussée','a59c90','837a70'), ('Quai','d2c5ad','ab9c83'), ('Berge','7f8a48','565f32'),
        ('Enduit crème','f1e0ba','d2ba8c'), ('Enduit pierre','e6d4b0','c0a981'), ('Enduit blanc','f5eddc','d9ccb4'),
        ('Enduit rose','e2bd9f','bf9476'), ('Craie taillée','ece2cb','c6b99d'), ('Béton','cfc6b6','a69c8c'), ('Voûte','a9a599','86827a'), ('Enduit bleu','8ea3b4','6d8296')):
    surface(name,tone,.82,texture=(shade,(1.7,1.8,2.),.012))
# The monuments are drawn at a tenth of their size, so their stone has a finer grain.
for name,tone,shade in (('Pierre','e8d0a0','c4a673'), ('Pierre claire','f6e7c5','dac497'), ('Pierre grise','c9b48a','9d875f'),
                        ('Remi','dccfb3','b3a382'), ('Remi clair','eadfc8','c9baa0')):
    surface(name,tone,.78,texture=(shade,(2.9,3.1,1.7),.01))
for name,tone,shade in (('Brique','b8694c','8a4635'), ('Brique pâle','d3a183','ab7858')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.01)),course=.05)
for name,tone,shade in (('Tuile','a5583c','75392a'), ('Tuile brune','84503b','5a3429'), ('Tuile claire','ba7450','8a4d36'),
                        ('Ardoise','5d6874','424b57')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.4,1.6,2.3),.014)),course=.07)
surface('Plomb','b6b2a6',.5,.2,('9c988d',(3.4,3.4,1.6),.008))
surface('Ombre','4a3d31',.9)
surface('Bardage','6b4630',.78,texture=('452b1f',(7.,7.,.8),.014))
surface('Bois','8b6644',.76,texture=('634429',(5.,5.,.8),.012))
surface('Bois gris','a3937c',.8,texture=('7a6b58',(5.,5.,.8),.01))
surface('Voile','f3e9d2',.8)
surface('Fer','34363a',.45,.45)
surface('Menuiserie','efe7d6',.6)
surface('Écume','f1f5f2',.5)
surface('Osier','b98d54',.85,texture=('8a6236',(9.,9.,14.),.02))
surface('Raisin','4b3058',.45,texture=('2d1d3c',(16.,16.,16.),.03))
surface('Raisin blanc','b9b45a',.45,texture=('8c8a3a',(16.,16.,16.),.03))
surface('Bronze vert','6f9384',.55,.3)
surface('Dorure','d9ab46',.35,.6)
for name,tone,glow in (('Vitrail','39415a',.2), ('Vitrail bleu','35497e',.34), ('Vitrail rouge','7c3038',.34),
                       ('Vitrail or','a7803c',.34), ('Abat-son','4c4136',.1)):
    shader = surface(name,tone,.32,glow=glow).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffa95c')


def mosaique(name, teintes, maille=8.):
    """Leaves as small cells, each in one of four tones: the dark gap, the leaf, the light tip and a stray colour."""
    mat = surface(name,teintes[1],.85)
    nt = mat.node_tree
    lieu, cellule, part, rampe, relief = (nt.nodes.new('ShaderNode'+k) for k in ('TexCoord','TexVoronoi','SeparateColor','ValToRGB','Bump'))
    cellule.inputs['Scale'].default_value = maille
    nt.links.new(lieu.outputs['Object'],cellule.inputs['Vector'])
    nt.links.new(cellule.outputs['Color'],part.inputs['Color'])
    nt.links.new(part.outputs['Red'],rampe.inputs['Fac'])
    rampe.color_ramp.interpolation = 'CONSTANT'
    while len(rampe.color_ramp.elements) < 4:
        rampe.color_ramp.elements.new(.5)
    for e,place,teinte in zip(rampe.color_ramp.elements,(0.,.24,.6,.86),teintes):
        e.position, e.color = place, color(teinte)
    relief.invert = True
    relief.inputs['Strength'].default_value, relief.inputs['Distance'].default_value = .7, .05
    nt.links.new(cellule.outputs['Distance'],relief.inputs['Height'])
    bs = nt.nodes['Principled BSDF']
    nt.links.new(rampe.outputs['Color'],bs.inputs['Base Color'])
    nt.links.new(relief.outputs['Normal'],bs.inputs['Normal'])
    return name


VIGNES = {name: mosaique('Vigne '+name,teintes) for name,teintes in (
    ('or',('94611c','dc9f2c','f0c04e','bd7a27')), ('paille',('8f7a30','ccac46','e8d070','a39a3a')), ('ambre',('8c4619','d07a2a','e9a33e','b65623')),
    ('rousse',('702b18','b24d26','d37830','94351f')), ('pourpre',('4c1b1c','8d2d2c','b2473a','6d2326')), ('verte',('4c632a','80993e','a8b54e','668330')),
    ('citron',('787c2c','b3ad3e','d6c658','90973a')), ('sombre',('38511f','608137','879b40','4b6b2b')))}
VITRES = 'cool','cool','smoke','cool','curtain','amber','honey'


class Repere(city_parts):
    """Local axes inside a shared batch: u across the front, v into the building, w up. long stretches u."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., long=1.):
        super().__init__()
        self.into, self.at, self.long = into, (x,d,z), long
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u *= self.long
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        c, s, k, l = self.c, self.s, self.k, self.long
        self.into.add([(x+c*u*l-s*v,d+s*u*l+c*v,z+k*w) for u,v,w in vs],fs,m)


def lisse(points, n=8):
    """A smooth line through (x, d) points."""
    out = []
    p = [points[0],*points,points[-1]]
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out+[tuple(points[-1])]


class Voie:
    """A track, a road or a bank, measured along its middle."""
    def __init__(self, points, pas=.5):
        p = np.array(lisse(points))
        s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))])
        self.long = float(s[-1])
        self.s = np.linspace(0.,self.long,max(2,round(self.long/pas)+1))
        self.p = np.stack([np.interp(self.s,s,p[:,k]) for k in (0,1)],1)

    def at(self, s, o=0.):
        """Point and bearing at s, moved o to the left of someone who walks along it."""
        x, d = (float(np.interp(s,self.s,self.p[:,k])) for k in (0,1))
        a, b = ([float(np.interp(min(self.long,max(0.,s+e)),self.s,self.p[:,k])) for k in (0,1)] for e in (-.25,.25))
        t = atan2(b[1]-a[1],b[0]-a[0])
        return x-o*sin(t), d+o*cos(t), t

    def pres(self, x, d):
        """Where the way passes a point: s, and the distance, positive on its left."""
        i = int(np.argmin((self.p[:,0]-x)**2+(self.p[:,1]-d)**2))
        X, D, t = self.at(self.s[i])
        return float(self.s[i]), (d-D)*cos(t)-(x-X)*sin(t)


# --- The lie of the land -------------------------------------------------------------------

MX, MD = -5.9, -22.              # the mill
M, LONG, PHI = .101, .92, radians(36.)    # one metre of the cathedral, a slightly shorter nave, and its turn
CX, CD = -6.9, 6.                # the middle of its west front
RX, RD, RPHI = 6.7, -3.2, .6     # St Remi, turned until its two towers stand apart
DEMI = 1.6                       # half the width of the canal

CANAL = Voie([(50,-23.),(38,-18.4),(25,-13.8),(14,-10.4),(5,-7.8),(-4,-5.4),(-10.4,-2.9),(-14.4,1.4),(-16.2,8),(-16.8,18),(-18.6,29),(-24.,39),(-34,46.5),(-50,52)])
PISTE = Voie([(2.,-94),(3.6,-81),(4.7,-71.5),(2.6,-63),(-2.4,-56.4),(-5.4,-50),(-4.2,-43.6),(1.4,-38.8),(5.3,-34.4),(4.5,-29.6),(.2,-27.2),(-2.6,-26.2),(-4.7,-24.2)])
ROUTE = Voie([(5.1,-32.8),(7.2,-28.6),(8.4,-24.2),(7.6,-19.9),(4.4,-16.8),(0.,-14.6),(-3.4,-12.2),(-4.9,-9.2),(-4.5,-5.8),(-3.6,-3.),(-4.8,-.4),(-7.6,2.)])
RUE = Voie([(8.3,-22.7),(11.5,-21.7),(15.,-21.5),(19.,-22.7),(26.,-25.4),(34.,-27.)])

ville = bd.City('Reims',1211,near=17.,far=104.,top=.4285,level=0.,turn=PHI+.03,shrink=.36,cell=(5.7,4.8),storey=.36,pitch=.27,street=.36,
                haze=(.05,.42),paint=64.,start=-9.)


def sol(x, d):
    """The slope of the Montagne de Reims, the mound of the mill, then the level ground of the town."""
    s = max(0.,-17.5-d-1.8*sin(.12*x+.5)-.05*x)
    z = .085*s*s/(s+9.)+.0006*s*s
    z += 2.*exp(-((x-MX)/5.2)**2-((d-MD)/4.4)**2)
    z += 1.3*exp(-((x+22.)/9.)**2-((d+42.)/9.)**2)+1.1*exp(-((x-20.)/9.)**2-((d+47.)/8.)**2)
    return z+float(ville.base(d))


def pied(x):
    """The foot of the vineyards."""
    return -16.6-1.8*sin(.12*x+.5)-.05*x+4.6*exp(-((x-MX)/5.4)**2)


def cote(x, d):
    """Distance from the middle of the canal, positive on the side of the town."""
    return -CANAL.pres(x,d)[1]


def cath(u, v, w=0.):
    """From the axes of the cathedral in real metres: u from the west front to the choir, v to the north."""
    c, s = cos(PHI), sin(PHI)
    return CX+M*(c*u*LONG-s*v), CD+M*(s*u*LONG+c*v), M*w


# --- Gothic parts --------------------------------------------------------------------------

def bloc(q, u0, u1, v0, v1, w0, w1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(w0+w1)/2,u1-u0,v1-v0,w1-w0,m)


def pan(q, points, m, sens=1):
    """A roof or wall face, turned over for the other side of a building."""
    q.face(points if sens > 0 else points[::-1],m)


def ogive(w, h, n=4, lance=.86):
    """Outline of a pointed arch, anticlockwise from its lower left corner."""
    a, r = w/2, min(lance*w,.9*h)
    R = (a*a+r*r)/(2*a)
    top = atan2(r,R-a)
    right = [(a-R+R*cos(top*i/n),h-r+R*sin(top*i/n)) for i in range(n+1)]
    return [(-a,0.),(a,0.)]+right+[(-x,z) for x,z in right[-2::-1]]


def cintre(w, h, n=8):
    """Outline of a round arch, anticlockwise from its lower left corner."""
    a = w/2
    return [(-a,0.),(a,0.)]+[(a*cos(pi*i/n),h-a+a*sin(pi*i/n)) for i in range(n+1)]


def vitre(q, u, w, forme, m, y=-.07):
    q.face([(u+a,y,w+b) for a,b in forme],m)


def rond(r, n=12, t=0.):
    return [(r*cos(t+tau*i/n),r*sin(t+tau*i/n)) for i in range(n)]


def cadre(q, u, w, dedans, dehors, saillie, m, y=0.):
    """A moulding between two outlines with the same number of points, open at the sill."""
    a, b = dedans[1:]+dedans[:1], dehors[1:]+dehors[:1]
    for (i,j),(k,l),(e,f),(g,h) in zip(a,b,a[1:],b[1:]):
        P = [(u+i,w+j),(u+k,w+l),(u+g,w+h),(u+e,w+f)]
        q.face([(s,y-saillie,t) for s,t in P],m)
        q.face([(P[1][0],y-saillie,P[1][1]),(P[1][0],y,P[1][1]),(P[2][0],y,P[2][1]),(P[2][0],y-saillie,P[2][1])],m)
        q.face([(P[0][0],y-saillie,P[0][1]),(P[3][0],y-saillie,P[3][1]),(P[3][0],y,P[3][1]),(P[0][0],y,P[0][1])],m)


def fenetre(q, u, w, l, h, m='Vitrail', pierre='Pierre claire', saillie=.55):
    """The window invented in Reims: two lancets below a rose, inside one pointed arch."""
    for s in (-1,1):
        vitre(q,u+s*.245*l,w,ogive(.42*l,h-.72*l,3),m)
    vitre(q,u,w+h-.52*l,rond(.22*l,10,.2),m)
    cadre(q,u,w-.3,ogive(l,h+.3),ogive(l+1.1,h+.95),saillie,pierre)


def statue(q, x, y, w, h, m='Pierre claire'):
    q.vertical(x,y,w,w+.78*h,.17*h,m,.13*h,5)
    q.vertical(x,y,w+.78*h,w+h,.08*h,m,.06*h,5)


def pinacle(q, x, y, w, h, r, m='Pierre claire', n=4):
    lathe(q,x,y,[(w,r),(w+.24*h,r),(w+.27*h,1.35*r),(w+.32*h,1.05*r),(w+h,.05)],m,n,pi/4 if n == 4 else 0.)


def galerie(q, u0, u1, y, w, h, pas, m='Pierre claire', e=.5):
    """An openwork parapet along u."""
    n = max(1,round((u1-u0)/pas))
    q.block((u0+u1)/2,y,w+.09*h,u1-u0,e,.18*h,m)
    q.block((u0+u1)/2,y,w+.89*h,u1-u0,e+.1,.22*h,m)
    for i in range(n+1):
        q.block(u0+.25+(u1-u0-.5)*i/n,y,w+.485*h,.24*pas,.8*e,.6*h,m)


def percee(q, u0, u1, w0, w1, t, baies, m, y=0.):
    """A wall t thick with open pointed arches (centre, width, sill, height)."""
    def deux(P):
        q.face([(a,y,b) for a,b in P],m)
        q.face([(a,y+t,b) for a,b in P[::-1]],m)
    bord = u0
    for c,l,s,h in baies:
        deux([(bord,w0),(c-l/2,w0),(c-l/2,w1),(bord,w1)])
        deux([(c-l/2,w0),(c+l/2,w0),(c+l/2,s),(c-l/2,s)])
        o = [(c+a,s+b) for a,b in ogive(l,h)]
        for (a,b),(e,f) in zip(o[2:],o[3:]):
            deux([(e,f),(a,b),(a,w1),(e,w1)])
        for (a,b),(e,f) in zip(o,o[1:]+o[:1]):
            q.face([(a,y,b),(e,y,f),(e,y+t,f),(a,y+t,b)],m)
        bord = c+l/2
    deux([(bord,w0),(u1,w0),(u1,w1),(bord,w1)])


def volee(q, u, v0, w0, v1, w1, creux=3.6, e=1., t=1., n=5, m='Pierre'):
    """A flying buttress in the plane u, from its pier at v0 up to the wall at v1."""
    haut = [(v0+(v1-v0)*i/n,w0+(w1-w0)*i/n) for i in range(n+1)]
    bas = [(v,w-e-creux*(1-i/n)**2.2) for i,(v,w) in enumerate(haut)]
    sens = 1 if v1 > v0 else -1
    for (a,b),(c,f),(g,h),(k,l) in zip(bas,bas[1:],haut,haut[1:]):
        for s in (-1,1):
            pan(q,[(u+s*t/2,a,b),(u+s*t/2,c,f),(u+s*t/2,k,l),(u+s*t/2,g,h)],m,s*sens)
        pan(q,[(u-t/2,g,h),(u+t/2,g,h),(u+t/2,k,l),(u-t/2,k,l)],'Pierre claire',sens)
        pan(q,[(u-t/2,a,b),(u+t/2,a,b),(u+t/2,c,f),(u-t/2,c,f)],m,-sens)


def culee(q, u, v0, v1, w1, pointe, large=2.2, ange=True, m='Pierre'):
    """A buttress from v0 (outside) to v1, with its tabernacle, an angel under the canopy and a spire."""
    g = large/2
    bloc(q,u-g,u+g,v0,v1,0.,19.6,m)
    q.block(u,v0+.4,19.9,large+.5,1.4,.7,'Pierre claire')
    bloc(q,u-g+.12,u+g-.12,v0+.7,v0+4.1,19.5,w1,m)
    vc, l = v0+2.3, 2.7
    q.block(u,vc,w1+.3,large+.7,l+.7,.7,'Pierre claire')
    if ange:
        q.block(u,vc+.3,w1+3.4,large-1.1,l-1.3,5.6,'Ombre')
        for a in (-1,1):
            for b in (-1,1):
                q.vertical(u+a*(g-.2),vc+b*(l/2-.2),w1+.6,w1+6.2,.24,'Pierre claire',n=4)
        statue(q,u,v0+1.25,w1+.6,4.7)
    else:
        q.block(u,vc,w1+3.4,large-.2,l-.2,5.6,m)
    q.block(u,vc,w1+6.5,large+.4,l+.4,.7,'Pierre claire')
    for a in (-1,1):
        pinacle(q,u+a*g*.86,vc-l*.42,w1+6.8,3.4,.34)
    lathe(q,u,vc,[(w1+6.8,1.25),(w1+8.2,1.2),(w1+8.5,1.45),(pointe,.05)],'Pierre claire',8,pi/8)


# --- The cathedral -------------------------------------------------------------------------

def tour(K, u, v, dehors):
    """One of the flat-topped west towers, open to the sky. dehors is the side away from the nave."""
    q = Repere(K,u,v)
    bloc(q,-7.3,7.3,-7.6,7.6,0.,46.2,'Pierre')
    lathe(q,0,0,[(46.2,10.75),(47.,11.1),(52.4,11.1),(53.2,10.85)],'Pierre',4,pi/4)
    for k in range(4):
        f = Repere(q,0.,0.,0.,k*pi/2)
        percee(f,-5.6,5.6,53.,76.,1.5,[(-2.75,3.9,54.4,19.6),(2.75,3.9,54.4,19.6)],'Pierre',-6.7)
        for s in (-1,1):
            cadre(f,s*2.75,54.4,ogive(3.9,19.6),ogive(4.6,20.1),.4,'Pierre claire',-6.7)
            f.vertical(s*5.75,-6.9,53.,77.,.34,'Pierre claire',n=5)
        f.vertical(0.,-6.95,53.,76.,.4,'Pierre claire',n=5)
        galerie(f,-6.4,6.4,-7.1,79.8,2.,1.5)
        a, b = (6.6,-6.6)
        t = Repere(q,*((a,b),(a,-b),(-a,-b),(-a,b))[k])
        lathe(t,0,0,[(46.2,1.95),(64.4,1.8),(65.,2.1),(65.6,1.75),(79.6,1.7),(80.2,2.1),(80.8,1.7),(82.,1.6),(85.4,.06)],'Pierre claire',8,pi/8)
        for j in range(8):
            g = Repere(t,0.,0.,0.,j*pi/4)
            for w,h in ((54.,8.6),(67.,10.8)):
                vitre(g,0.,w,ogive(.8,h,2),'Ombre',-1.76)
    lathe(q,0,0,[(75.9,9.6),(76.6,10.2),(79.6,10.2),(80.,9.9)],'Pierre',4,pi/4)


def portail(q, u, l, h, pointe):
    """One of the three deep west doors under its gable."""
    percee(q,u-l/2-2.1,u+l/2+2.1,0.,h+1.6,1.4,[(u,l,.02,h)],'Pierre',-5.6)
    for i in range(3):
        k = .84-.14*i
        cadre(q,u,.02,ogive(k*l-.14*l,h*(k-.1)),ogive(k*l,h*k+.4),.6,('Pierre claire','Pierre','Pierre claire')[i],-3.6+1.1*i)
    vitre(q,u,.02,ogive(.6*l,.62*h),'Ombre',-.12)
    vitre(q,u,.5*h,rond(.15*l,10),'Vitrail or',-.2)
    polygon(q,[(u-l/2-2.,h+1.5),(u+l/2+2.,h+1.5),(u,pointe)],-6.,1.3,'Pierre claire')
    statue(q,u,-6.3,h+2.6,5.)
    pinacle(q,u,-5.4,pointe-.6,3.6,.5)


def rose(q, u, w, r, y):
    """A rose window: coloured petals set into a disc of stone."""
    vitre(q,u,w,rond(r,24),'Pierre grise',y)
    for i in range(12):
        a = tau*(i+.5)/12+.07
        for k,(r0,r1,b,m) in enumerate(((.3,.62,.085,'Vitrail bleu'),(.66,.93,.19,'Vitrail rouge' if i%2 else 'Vitrail'))):
            petale = [(r0,-.6*b),(r1-.06,-b),(r1,0.),(r1-.06,b),(r0,.6*b)]
            q.face([(u+r*(e*cos(a)-f*sin(a)),y-.09,w+r*(e*sin(a)+f*cos(a))) for e,f in petale],m)
    vitre(q,u,w,rond(.2*r,10,.1),'Vitrail or',y-.09)
    n = 24
    for i in range(n):
        A, B = ([(u+g*cos(tau*k/n),w+g*sin(tau*k/n)) for g in (r,1.16*r)] for k in (i,i+1))
        q.face([(A[0][0],y-.5,A[0][1]),(A[1][0],y-.5,A[1][1]),(B[1][0],y-.5,B[1][1]),(B[0][0],y-.5,B[0][1])],'Pierre claire')
        q.face([(A[0][0],y-.5,A[0][1]),(B[0][0],y-.5,B[0][1]),(B[0][0],y,B[0][1]),(A[0][0],y,A[0][1])],'Pierre claire')
        q.face([(A[1][0],y-.5,A[1][1]),(A[1][0],y,A[1][1]),(B[1][0],y,B[1][1]),(B[1][0],y-.5,B[1][1])],'Pierre claire')


def facade_ouest(K):
    q = Repere(K,0.,0.,0.,-pi/2)                # u runs to the south, v into the nave
    for s in (-1,1):
        tour(K,7.6,s*16.8,s)
    bloc(q,-9.4,9.4,-.05,14.4,0.,46.2,'Pierre')
    polygon(q,[(-8.6,46.),(8.6,46.),(0.,58.6)],4.,2.,'Pierre')
    portail(q,0.,9.6,17.6,30.)
    for s in (-1,1):
        portail(q,s*16.4,7.4,15.,25.4)
        for u in (9.3,23.6):                    # the four great buttresses with their canopies
            bloc(q,s*u-1.7,s*u+1.7,-3.6,.4,0.,34.,'Pierre')
            q.block(s*u,-1.6,34.4,4.,4.6,.8,'Pierre claire')
            q.block(s*u,-1.3,37.8,1.7,2.4,6.2,'Ombre')
            for a in (-1,1):
                q.vertical(s*u+a*1.35,-3.1,34.8,41.,.3,'Pierre claire',n=5)
            statue(q,s*u,-3.,34.8,5.4)
            q.block(s*u,-1.6,41.4,3.8,4.2,.8,'Pierre claire')
            lathe(q,s*u,-1.6,[(41.8,1.6),(43.6,1.5),(44.,1.8),(53.4,.06)],'Pierre claire',8,pi/8)
        for u in (13.4,19.4):                   # tall lancets through the foot of the towers
            vitre(q,s*u,26.4,ogive(3.4,16.6),'Ombre')
            cadre(q,s*u,26.4,ogive(3.4,16.6),ogive(4.5,17.3),.7,'Pierre claire')
    rose(q,0.,34.2,6.1,-.12)
    cadre(q,0.,25.6,ogive(14.4,19.),ogive(16.2,20.2),1.1,'Pierre claire')
    q.block(0.,-.6,24.4,17.,1.4,.8,'Pierre claire')
    # The gallery of kings runs across the front and round the south tower.
    f = Repere(K,7.6,-24.6,0.,0.)
    for g,l in ((q,49.),(f,14.6)):
        n = round(l/2.25)
        for w,h,o in ((46.,.7,.75),(52.1,1.,.95)):
            g.block(0.,-.35,w+h/2,l+1.2,o+.7,h,'Pierre claire')
        for i in range(n):
            u = (i+.5-n/2)*l/n
            vitre(g,u,47.,ogive(.82*l/n,4.9,3),'Ombre',-.32)
            statue(g,u,-.72,46.8,4.6)
    # South face of the south tower.
    for u in (-3.1,3.1):
        vitre(f,u,26.4,ogive(3.,16.),'Ombre')
        cadre(f,u,26.4,ogive(3.,16.),ogive(4.1,16.7),.7,'Pierre claire')
    for u in (-6.4,6.4):
        bloc(f,u-1.4,u+1.4,-3.2,.3,0.,38.,'Pierre')
        lathe(f,u,-1.5,[(38.,1.5),(41.,1.4),(41.4,1.7),(49.6,.06)],'Pierre claire',8,pi/8)


def abside(K, u):
    """The choir's round end: clerestory, ring of chapels, piers and flyers in two spans."""
    sommets = [radians(a) for a in (-90,-54,-18,18,54,90)]
    for a,b in zip(sommets,sommets[1:]):
        m = (a+b)/2
        f = Repere(K,u+7.8*cos(pi/10)*cos(m),7.8*cos(pi/10)*sin(m),0.,m+pi/2)
        l = 2*7.8*sin(pi/10)
        bloc(f,-l/2,l/2,0.,1.2,0.,41.,'Pierre')
        fenetre(f,0.,24.6,3.5,14.4)
        f.block(0.,-.35,40.1,l+.5,1.2,.7,'Pierre claire')
        galerie(f,-l/2-.1,l/2+.1,-.7,40.5,2.9,1.2)
        K.face([(u+8.1*cos(a),8.1*sin(a),41.2),(u+8.1*cos(b),8.1*sin(b),41.2),(u,0.,56.9)],'Plomb')
        K.face([(u+16.8*cos(a),16.8*sin(a),18.9),(u+16.8*cos(b),16.8*sin(b),18.9),(u+7.6*cos(b),7.6*sin(b),23.6),(u+7.6*cos(a),7.6*sin(a),23.6)],'Plomb')
        g = Repere(K,u+16.6*cos(pi/10)*cos(m),16.6*cos(pi/10)*sin(m),0.,m+pi/2)
        bloc(g,-5.2,5.2,0.,1.2,0.,18.8,'Pierre')
    for k in range(-2,3):                       # five chapels
        a = k*radians(36.)
        q = Repere(K,u+17.4*cos(a),17.4*sin(a),0.,a+pi/2)
        lathe(q,0,0,[(0.,5.8),(17.4,5.7),(17.8,6.2),(18.6,6.1)],'Pierre',10,pi/10+pi/2)
        lathe(q,0,0,[(18.5,5.5),(25.4,.5),(28.,.1)],'Plomb',10,pi/10+pi/2)
        for j in range(-3,4):
            f = Repere(q,0.,0.,0.,j*pi/5)
            if abs(j) < 3:
                vitre(f,0.,6.4,ogive(2.4,10.),'Vitrail',-5.62)
                cadre(f,0.,6.2,ogive(2.4,10.2),ogive(3.3,10.8),.45,'Pierre claire',-5.55)
            galerie(f,-1.75,1.75,-5.75,18.5,2.5,.9)
    for a in sommets[:-1]:
        f = Repere(K,u,0.,0.,a+pi/2)
        culee(f,0.,-28.2,-22.4,31.,46.5,2.)
        culee(f,0.,-17.4,-14.4,32.,46.,1.5,False)
        for w0,w1 in ((24.5,27.),(33.,34.6)):
            volee(f,0.,-24.4,w0,-17.2,w1,2.6,.8,.9,4)
        for w0,w1 in ((27.6,30.4),(35.,38.6)):
            volee(f,0.,-15.4,w0,-7.7,w1,3.,.8,.9)


def cathedrale():
    p = city_parts()
    K = Repere(p,CX,CD,0.,PHI,M,LONG)
    E, T, U = 41.2, 57., 127.                   # eaves, ridge, centre of the apse
    travees = [15.2+7.3*i for i in range(11)]   # ten bays between the towers and the transept
    bloc(K,12.,U,-7.6,7.6,0.,41.,'Pierre')
    for s in (-1,1):
        pan(K,[(11.,s*8.2,E),(U,s*8.2,E),(U,0.,T),(11.,0.,T)],'Plomb',-s)
        bloc(K,14.,89.,*sorted((s*15.2,s*7.4)),0.,18.6,'Pierre')
        pan(K,[(14.8,s*15.5,18.9),(89.,s*15.5,18.9),(89.,s*7.5,23.6),(14.8,s*7.5,23.6)],'Plomb',-s)
        bloc(K,109.,U,*sorted((s*22.6,s*7.4)),0.,18.6,'Pierre')
        pan(K,[(109.,s*22.9,18.9),(U,s*22.9,18.9),(U,s*7.5,23.6),(109.,s*7.5,23.6)],'Plomb',-s)
    haut, bas = Repere(K,0.,-7.6), Repere(K,0.,-15.2)
    for a,b in zip(travees,travees[1:]):
        fenetre(haut,(a+b)/2,24.8,5.2,14.4)
        fenetre(bas,(a+b)/2,6.4,4.7,10.6)
    for a,b in ((travees[0],89.),(109.6,U)):
        haut.block((a+b)/2,-.35,40.1,b-a,1.2,.7,'Pierre claire')
        galerie(haut,a,b,-.8,40.5,2.9,1.3)
    galerie(bas,travees[0],88.,-.35,18.6,2.,1.4)
    for i,u in enumerate(travees[1:-1]):
        culee(K,u,-20.5,-15.2,32.6,47.4,1.75)
        volee(K,u,-17.4,28.4,-7.7,32.2)
        volee(K,u,-17.4,35.8,-7.7,39.4)
    for u in [travees[0]+7.3*(i+.5)/2 for i in range(20)]:
        haut.face([(u-.5,7.55,T-.1),(u+.5,7.55,T-.1),(u,7.6,T+1.3)],'Plomb')
    # The transept with its rose and the stumps of two more towers.
    bloc(K,90.4,107.6,-30.4,30.4,0.,41.,'Pierre')
    bloc(K,87.9,110.1,-30.,30.,0.,18.6,'Pierre')
    for u,w,l,h in ((90.4,24.8,6.4,14.4),(87.9,6.4,5.4,10.6)):       # the wall towards the west front
        f = Repere(K,u,-22.6,0.,-pi/2)
        fenetre(f,0.,w,l,h)
        for v in (-6.4,6.4):
            bloc(f,v-.9,v+.9,-1.2,.2,0.,(36.,18.)[u < 90.],'Pierre')
    galerie(Repere(K,87.9,-22.6,0.,-pi/2),-7.,7.,-.1,18.6,2.,1.4)
    for s in (-1,1):                            # the far arm ends in a hip, hidden behind the ridge
        pan(K,[(99.+s*9.2,30.6,E),(99.+s*9.2,-30.6,E),(99.,-30.6,T),(99.,7.,T)],'Plomb',-s)
    K.face([(108.2,30.6,E),(89.8,30.6,E),(99.,7.,T)],'Plomb')
    f = Repere(K,99.,-30.4)
    polygon(f,[(-8.6,41.),(8.6,41.),(0.,58.4)],-.9,1.6,'Pierre claire')
    vitre(f,0.,47.4,rond(2.3,12),'Vitrail',-1.)
    statue(f,0.,-.2,58.2,4.6)
    for u in (-3.7,0.,3.7):
        vitre(f,u,11.4,ogive(2.5,11.4),'Vitrail')
        cadre(f,u,11.4,ogive(2.5,11.4),ogive(3.3,12.),.5,'Pierre claire')
    galerie(f,-5.8,5.8,-.6,24.4,2.6,1.2)
    rose(f,0.,33.4,5.2,-.12)
    cadre(f,0.,27.4,ogive(11.8,14.),ogive(13.2,15.),.9,'Pierre claire')
    galerie(f,-6.,6.,-1.1,41.,2.9,1.2)
    for s in (-1,1):
        t = Repere(f,s*9.1,2.6)
        bloc(t,-2.9,2.9,-3.6,2.6,0.,49.4,'Pierre')
        for u in (-1.2,1.2):
            vitre(t,u,27.,ogive(1.5,14.),'Ombre',-3.67)
        cadre(t,0.,26.6,ogive(4.4,16.4),ogive(5.3,17.),.5,'Pierre claire',-3.6)
        g = Repere(t,-2.9,-.5,0.,-pi/2)
        for u in (-1.2,1.2):
            vitre(g,u,27.,ogive(1.5,14.),'Ombre')
        lathe(t,0.,-.5,[(49.2,4.),(49.8,4.5),(50.4,4.3)],'Pierre claire',4,pi/4)
        lathe(t,0.,-.5,[(50.3,3.7),(56.4,.1)],'Plomb',4,pi/4)
        for a in (-2.6,2.6):
            for b in (-3.3,2.3):
                pinacle(t,a,b,50.,6.,.5)
    # The choir and its angel. The spire ends at 83 m instead of 87, or its tip would stand behind the time pill.
    large = Repere(K,0.,-22.6)
    for u in (114.4,122.7):
        fenetre(haut,u,24.8,5.2,14.4)
        fenetre(large,u,6.4,4.9,10.6)
    galerie(large,110.,U,-.35,18.6,2.,1.4)
    for u in (118.5,):
        culee(K,u,-27.6,-22.6,31.,46.6,1.8)
        culee(K,u,-17.4,-14.4,32.,46.,1.5,False)
        for v0,w0,v1,w1 in ((-24.6,24.5,-17.2,27.),(-24.6,33.,-17.2,34.6),(-15.4,27.6,-7.7,30.4),(-15.4,35.,-7.7,38.6)):
            volee(K,u,v0,w0,v1,w1,2.8,.8,.9)
    abside(K,U)
    s = Repere(K,U-3.2,0.)
    lathe(s,0,0,[(52.,2.1),(58.4,2.),(58.8,2.5),(59.4,1.5),(64.4,1.4),(64.9,2.),(65.5,1.4),(79.6,.12)],'Plomb',8,pi/8)
    for k in range(8):
        pinacle(s,2.2*cos(k*pi/4),2.2*sin(k*pi/4),58.6,5.,.3,'Plomb')
        vitre(Repere(s,0.,0.,0.,k*pi/4),0.,59.8,ogive(.7,4.2,2),'Ombre',-1.42)
    statue(s,0.,0.,79.2,3.8,'Plomb')
    facade_ouest(K)
    bd.veil(p,.04).draw('Cathédrale',0,0,0)


group('01  •  Cathédrale')
cathedrale()


# --- St Remi -------------------------------------------------------------------------------

def saint_remi():
    p = city_parts()
    q = Repere(p,RX,RD,0.,RPHI,M,.84)
    w = Repere(q,0.,0.,0.,-pi/2)
    m, c = 'Remi', 'Remi clair'
    # West front: a gabled wall between two slim square towers.
    bloc(q,.2,7.,-7.,7.,0.,31.,m)
    polygon(w,[(-7.,31.),(7.,31.),(0.,39.4)],.1,1.4,m)
    for u,l,h,z in ((-3.6,1.8,6.,10.5),(0.,1.8,6.,10.5),(3.6,1.8,6.,10.5)):
        vitre(w,u,z,cintre(l,h),'Vitrail')
        cadre(w,u,z,cintre(l,h),cintre(l+.9,h+.45),.35,c)
    vitre(w,0.,.1,cintre(3.6,6.4),'Ombre')
    cadre(w,0.,.1,cintre(3.6,6.4),cintre(5.4,7.4),.6,c)
    vitre(w,0.,24.4,rond(2.7,14),'Vitrail or')
    for i in range(9):
        vitre(w,(i-4)*1.4,18.6,cintre(.8,3.2,6),'Ombre')
    for z in (9.4,17.6,23.,30.6):
        w.block(0.,-.1,z,14.2,.7,.5,c)
    for s in (-1,1):
        t = Repere(q,3.6,s*10.5)
        bloc(t,-3.6,3.6,-3.6,3.6,0.,41.,m)
        for k in range(4):
            f = Repere(t,0.,0.,0.,k*pi/2)
            for z,h,l in ((12.,4.6,1.1),(20.4,5.2,1.1),(29.4,8.2,1.5)):
                for u in (-1.25,1.25):
                    vitre(f,u,z,cintre(l,h,6),'Ombre' if z < 25 else 'Abat-son',-3.67)
                    cadre(f,u,z,cintre(l,h,6),cintre(l+.7,h+.35,6),.3,c,-3.6)
            for u in (-3.3,3.3):
                f.block(u,-3.7,20.,.8,.4,40.,c)
            f.block(0.,-3.7,18.8,7.4,.6,.5,c)
            f.block(0.,-3.7,27.8,7.4,.6,.5,c)
        lathe(t,0,0,[(40.8,5.2),(41.5,5.7),(42.,5.6)],c,4,pi/4)
        lathe(t,0,0,[(41.9,5.3),(46.,3.5),(57.4,.08)],'Ardoise',4,pi/4)
    # The long Romanesque nave.
    U = 104.
    bloc(q,6.,U,-6.8,6.8,0.,28.,m)
    for s in (-1,1):
        pan(q,[(5.,s*7.4,28.),(U,s*7.4,28.),(U,0.,38.6),(5.,0.,38.6)],'Ardoise',-s)
        for a,b,v in ((7.,72.,14.),(86.,U,15.5)):
            bloc(q,a,b,*sorted((s*v,s*6.6)),0.,17.,m)
            pan(q,[(a,s*(v+.4),17.),(b,s*(v+.4),17.),(b,s*6.7,22.6),(a,s*6.7,22.6)],'Ardoise',-s)
    haut, bas, choeur = Repere(q,0.,-6.8), Repere(q,0.,-14.), Repere(q,0.,-15.5)
    n = 11
    for i in range(n):
        u = 7.2+(i+.5)*64.4/n
        vitre(haut,u,22.9,cintre(1.9,4.2,6),'Vitrail')
        cadre(haut,u,22.9,cintre(1.9,4.2,6),cintre(2.8,4.65,6),.35,c)
        for z,h in ((3.4,4.6),(11.,3.8)):
            vitre(bas,u,z,cintre(1.7,h,6),'Vitrail')
            cadre(bas,u,z,cintre(1.7,h,6),cintre(2.5,h+.4,6),.35,c)
        if i:
            v = u-.5*64.4/n
            bloc(q,v-.8,v+.8,-17.4,-14.,0.,15.5,m)
            pan(q,[(v-.8,-17.4,15.5),(v+.8,-17.4,15.5),(v+.8,-14.,18.4),(v-.8,-14.,18.4)],c)
            volee(q,v,-15.4,17.6,-6.8,25.6,2.6,.9,1.,4,m)
            bloc(q,v-.9,v+.9,-17.2,-14.6,15.4,19.4,m)
            lathe(q,v,-15.9,[(19.3,1.5),(22.8,.06)],c,4,pi/4)
    # The transept front rebuilt in the last Gothic years.
    bloc(q,72.,86.,-28.,28.,0.,28.,m)
    for s in (-1,1):
        pan(q,[(79.+s*7.6,28.6,28.),(79.+s*7.6,-28.6,28.),(79.,-28.6,38.6),(79.,6.,38.6)],'Ardoise',-s)
    q.face([(86.6,28.6,28.),(71.4,28.6,28.),(79.,6.,38.6)],'Ardoise')
    f = Repere(q,72.,-20.8,0.,-pi/2)
    for u in (-3.2,3.2):
        for z,h in ((6.,7.),(19.,6.)):
            vitre(f,u,z,cintre(2.2,h),'Vitrail')
            cadre(f,u,z,cintre(2.2,h),cintre(3.2,h+.5),.35,c)
    f = Repere(q,79.,-28.)
    polygon(f,[(-7.2,28.),(7.2,28.),(0.,41.)],-.8,1.6,c)
    fenetre(f,0.,9.,8.6,17.6,'Vitrail',c,.7)
    vitre(f,0.,31.4,rond(1.7,10),'Vitrail',-.9)
    for u in (-7.,7.):
        bloc(f,u-1.2,u+1.2,-1.8,.6,0.,29.,c)
        pinacle(f,u,-.7,29.,10.,.8,c)
    # The early Gothic choir: chapels, flyers and a round end.
    for i in range(3):
        u = 89.+5.4*i
        vitre(haut,u,20.6,ogive(2.6,7.),'Vitrail')
        cadre(haut,u,20.6,ogive(2.6,7.),ogive(3.5,7.5),.35,c)
        vitre(choeur,u,4.,ogive(2.4,9.),'Vitrail')
        cadre(choeur,u,4.,ogive(2.4,9.),ogive(3.3,9.6),.35,c)
        v = u+2.7
        bloc(q,v-.7,v+.7,-20.,-15.4,0.,20.,m)
        lathe(q,v,-18.2,[(20.,1.2),(25.,.06)],c,4,pi/4)
        volee(q,v,-17.4,18.8,-6.8,26.4,2.8,.8,.9,4,m)
    lathe(q,U,0,[(0.,6.9),(28.,6.9)],m,16)
    lathe(q,U,0,[(27.9,7.5),(38.6,.06)],'Ardoise',16)
    lathe(q,U,0,[(0.,15.6),(17.,15.6),(17.2,16.),(22.6,6.6)],m,16)
    lathe(q,U,0,[(17.2,16.1),(22.8,6.8)],'Ardoise',16)
    for k in range(-2,3):
        a = k*radians(36.)
        t = Repere(q,U+15.4*cos(a),15.4*sin(a),0.,a+pi/2)
        lathe(t,0,0,[(0.,4.9),(12.4,4.9),(12.8,5.2)],m,10,pi/10+pi/2)
        lathe(t,0,0,[(12.7,5.3),(18.,.1)],'Ardoise',10,pi/10+pi/2)
        for j in (-2,-1,0,1,2):
            f = Repere(t,0.,0.,0.,j*pi/5)
            vitre(f,0.,3.6,ogive(1.7,6.8),'Vitrail',-4.74)
            cadre(f,0.,3.6,ogive(1.7,6.8),ogive(2.4,7.2),.3,c,-4.68)
        if k < 2:
            f = Repere(q,U,0.,0.,a+pi/10+pi/2)
            bloc(f,-.7,.7,-22.,-17.,0.,20.4,m)
            lathe(f,0.,-20.2,[(20.4,1.2),(25.6,.06)],c,4,pi/4)
            volee(f,0.,-19.4,18.8,-6.9,26.4,3.,.8,.9,5,m)
    bd.veil(p,.03).draw('Saint-Remi',0,0,0)


group('02  •  Saint-Remi')
saint_remi()


# --- Ground --------------------------------------------------------------------------------

group('03  •  Coteaux')


def large(d):
    """Half the width of the slope that the widest crop can see at a depth."""
    return 21.12/ville.lens.scale(d)+8.5


def coteau(i, j):
    x, t = i/48-1., j/104
    d = -88.+(pied(x*large(-88.+71.*t))+88.)*t
    x *= large(d)
    return xyz(x,d,sol(x,d))


grid_mesh('Worked earth',96,104,coteau,'Craie')


def ruban(name, voie, large_, haut, m, s0=0., s1=None, n=2, pas=.5, z=sol, o=0.):
    """A track laid over the ground, o metres to the left of its line."""
    s1 = voie.long if s1 is None else s1
    k = max(2,round((s1-s0)/pas))
    def at(i, j):
        x, d, _ = voie.at(s0+(s1-s0)*j/k,o+large_*(.5-i/n))
        return xyz(x,d,z(x,d)+haut)
    return grid_mesh(name,n,k,at,m)


PONT = min(ROUTE.s,key=lambda s:abs(cote(*ROUTE.at(s)[:2])))        # where the road crosses the canal
VERS_PONT = PONT-DEMI-.3
ruban('Gravel',PISTE,1.5,.06,'Piste')
ruban('Farm pasture',PISTE,.24,.075,'Herbe',n=1,pas=1.)
ruban('Compacted gravel',ROUTE,1.2,.045,'Piste',.9,VERS_PONT)
ruban('Compacted gravel',RUE,1.1,.035,'Piste')


def plat(x, d):
    return float(ville.base(d))


def nappe(name, m, rive, but, s0, s1, n, haut, z, face=1):
    """Ground between a line beside the canal and a second line, both walked from right to left."""
    k = max(2,round((s1-s0)/.8))
    def at(i, j):
        s, t = s0+(s1-s0)*i/k, j/n
        (x,d), (u,v) = CANAL.at(s,rive)[:2], but(s)
        x, d = x+(u-x)*t, d+(v-d)*t
        return xyz(x,d,z(x,d)+haut)
    ob = grid_mesh(name,k,n,at,m)
    if face < 0:
        ob.data.flip_normals()


COUDE = min(CANAL.s,key=lambda s:abs(CANAL.at(s)[0]+9.)+abs(CANAL.at(s)[1]+3.5))     # the canal turns north here
FOND = max(s for s in CANAL.s if CANAL.at(s)[1] < 12.)


def but_sud(s):
    """The foot of the vineyards, then the left edge of the picture."""
    x, d, _ = CANAL.at(s)
    if s < COUDE:
        return x, pied(x)-.4
    t = (s-COUDE)/(FOND-COUDE)
    if t < .6:
        x = -9.-41.*t/.6
        return x, pied(x)-.4
    return -50., (pied(-50.)-.4)+(12.-pied(-50.))*(t-.6)/.4 if t < 1. else d


def but_nord(s):
    x, d, _ = CANAL.at(s)
    return max(x,-9.+.1*(x+9.)), 26.


nappe('Sedge meadow','Pré',DEMI+.45,but_sud,0.,CANAL.long,16,-.03,sol)
nappe('Open forum','Pavé',-DEMI-1.,but_nord,0.,COUDE+3.,12,-.034,plat,-1)
nappe('Open forum','Pavé',-DEMI-1.,lambda s: CANAL.at(s,-DEMI-6.)[:2],COUDE,CANAL.long,3,-.03,plat,-1)

# --- Vines ---------------------------------------------------------------------------------

group('04  •  Vignes')
PAS = .2
gx, gd = np.arange(-30.,30.01,PAS), np.arange(-86.,-9.9,PAS)
X, D = np.meshgrid(gx,gd,indexing='ij')


def ecart(points):
    """Distance of every cell of the map from a line."""
    best = np.full(X.shape,1e9)
    for (a,b),(p,q) in zip(points,points[1:]):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
    return best


# Grass tracks across the slope, and the limits between the plots of each terrace from left to right.
CHEMINS = [Voie(p) for p in ([(-30,-32.),(-16,-31.4),(-7,-31.2),(4.4,-31.8),(14,-32.8),(30,-31.4)],
                             [(-30,-45.),(-13,-46.2),(-4.6,-46.8),(8,-45.8),(17,-47.),(30,-46.4)],
                             [(-30,-61.4),(-12,-60.8),(1.,-60.9),(14,-61.8),(30,-60.6)])]
LIMITES = [[(-20.6,-.12),(-13.4,.05),(-1.2,.1),(17.4,-.1)],
           [(-17.4,.16),(-9.4,-.08),(9.6,.1),(17.2,-.12)],
           [(-15.2,.12),(-8.6,.05),(8.6,-.1),(14.6,.14)],
           [(-11.6,-.1),(-4.2,.08),(9.8,-.06)]]
HUTTE, MOULIN = (5.5,-53.4), (MX,MD)
MOULE = 7.4, -55.6                # room for the harvest lunch beside the hut
VILLAGE = 11.6, -21.6, 9.4, 6.2
bandes = sum((D < np.interp(X,v.p[:,0],v.p[:,1])).astype(int) for v in CHEMINS)
libre = np.minimum.reduce([ecart(v.p[::2])-.44 for v in CHEMINS])
libre = np.minimum(libre,ecart(PISTE.p[::2])-1.02)
libre = np.minimum(libre,ecart(ROUTE.p[::2])-.95)
libre = np.minimum(libre,np.interp(X,gx,[pied(x) for x in gx])-D-.4)
libre = np.minimum(libre,np.array([large(d)-5. for d in gd])[None,:]-np.abs(X-.6))
colonne = np.zeros(X.shape,int)
piste = np.interp(D[0],PISTE.p[:,1],PISTE.p[:,0])
for b,limites in enumerate(LIMITES):
    ici = bandes == b
    for x,k in limites:
        o = X-x-k*(D-(-24.,-39.,-53.,-72.)[b])-.35*np.sin(.3*D+x)
        colonne += ici & (o > 0)
        libre = np.where(ici,np.minimum(libre,np.abs(o)-.36),libre)
    colonne += 40*(ici & (X > piste[None,:]) & (b > 0))              # the white track parts the plots too
libre = np.minimum(libre,(np.hypot((X-VILLAGE[0])/VILLAGE[2],(D-VILLAGE[1])/VILLAGE[3])-1.)*6.)
for (x,d),r in ((MOULIN,2.5),(HUTTE,1.45),(MOULE,1.25)):
    libre = np.minimum(libre,np.hypot(X-x,D-d)-r)
parcelle = np.where(libre > 0,100*bandes+colonne,-1)

FEUILLES = 'efb83c','dd9430','c25a26','8f2a26','9aa840','66803a','d6c552','b7401f'
pampres = Batch([foliage('Pampre '+h,h) for h in FEUILLES])
# Hedge tones and loose leaves of a plot, by grape and by how far the autumn has come.
PALETTES = {'or': (('or','or','paille'),(0,0,1,6)), 'ambre': (('ambre','or','ambre'),(1,1,0,2)), 'rousse': (('rousse','ambre','rousse'),(2,2,7,1)),
            'pourpre': (('pourpre','rousse','pourpre'),(3,3,7,2)), 'paille': (('paille','citron','or'),(6,0,4,1)), 'verte': (('verte','verte','sombre'),(4,5,4,6)), 'citron': (('citron','paille','citron'),(6,4,0,6)),
            'sombre': (('sombre','verte','sombre'),(5,5,4,5))}
# Colour of each plot and the way its rows run: 0 straight away from the viewer, positive to the right.
CEPAGES = {0:('pourpre',.05), 1:('pourpre',.1), 2:('rousse',.09), 3:('ambre',-.24), 4:('or',.05), 100:('verte',.05), 101:('citron',-.04), 102:('ambre',.1),
           142:('verte',.21), 143:('or',-.1), 144:('rousse',.14), 200:('rousse',-.14), 201:('or',.06), 202:('or',-.13), 242:('citron',.16), 243:('ambre',-.06),
           244:('verte',.07), 300:('or',.12), 301:('verte',.2), 302:('ambre',.16), 342:('rousse',-.15), 343:('citron',-.05)}
haies, nus, rangs = ([],[],[]), city_parts(), []
tons_haies = list(VIGNES)


def rang(points, e, n, ton, feuilles, r, dense):
    """One hedge of vines from its first to its last stock, with loose leaves along the top."""
    vs, fs, ids = haies
    k0, m = len(vs), tons_haies.index(ton)
    bord = []
    for i,(x,d) in enumerate(points):
        bout = .68 if i in (0,len(points)-1) else 1.
        h, w, o, z = r.uniform(.33,.42)*bout, r.uniform(.115,.155)*bout, r.uniform(-.03,.03), sol(x,d)-.02
        bord.append((x,d,z,h,w,o))
        vs.extend(xyz(x+n[0]*a,d+n[1]*a,z+c) for a,c in ((-.05,0.),(o-w,.42*h),(o-.5*w,.93*h),(o+.5*w,.96*h),(o+w,.44*h),(.05,0.)))
    for i in range(len(points)-1):
        for j in range(5):
            a = k0+6*i+j
            fs.append((a,a+1,a+7,a+6))
            ids.append(m)
    fs.extend((tuple(range(k0+5,k0-1,-1)),tuple(range(len(vs)-6,len(vs)))))
    ids.extend((m,m))
    across, along = xyz(n[0],n[1],0.), xyz(e[0],e[1],0.)
    for (x,d,z,h,w,o),(X_,D_,Z_,H_,W_,O_) in zip(bord,bord[1:]):
        for _ in range(dense if r.random() < .8 else dense-1):
            t, a = r.random(), r.uniform(-1.,1.)
            p = xyz(x+(X_-x)*t,d+(D_-d)*t,z+(Z_-z)*t+(h+(H_-h)*t)*(.95-.42*a*a))+across*(o+a*.86*w)
            out = (across*a*1.2+along*r.uniform(-.8,.8)+up*(.95-.7*abs(a))).normalized()
            l = r.uniform(.085,.15)
            cote_ = out.cross(up+along*r.uniform(-.6,.6)).normalized()*l*r.uniform(.38,.52)
            milieu = p+out*l*.5+up*.012
            pampres.face([p-out*.02,milieu-cote_,p+out*l,milieu+cote_],r.choice(feuilles))
    for i in range(0,len(points),7):
        x, d = points[i]
        nus.tube((x,d,sol(x,d)-.04),(x,d,sol(x,d)+.5),.02,'Bois gris',n=3)


def dedans(x, d, id_):
    i, l = round((x-gx[0])/PAS), round((d-gd[0])/PAS)
    return 0 <= i < len(gx) and 0 <= l < len(gd) and parcelle[i,l] == id_


def planter():
    ecart_, herbes = .57, city_parts()
    for id_ in np.unique(parcelle):
        ici = np.argwhere(parcelle == id_)
        if id_ < 0 or len(ici) < 90:
            continue
        b, r = int(id_)//100, Random(1729+int(id_))
        cepage, a = CEPAGES.get(int(id_),('paille',.1))
        tons, feuilles = PALETTES[cepage]
        e, n = (sin(a),cos(a)), (cos(a),-sin(a))
        x, d = gx[ici[:,0]], gd[ici[:,1]]
        s, t = x*n[0]+d*n[1], x*e[0]+d*e[1]
        pas, vert = (.62,.62,.5,.5)[b], cepage in ('verte','citron','rousse','sombre')
        for k in range(int((s.max()-s.min())/ecart_)+1):
            s0, lauf = s.min()+.2+ecart_*k, []
            for j in range(int((t.max()-t.min())/pas)+3):
                t0 = t.min()+pas*(j-.5)
                p = n[0]*s0+e[0]*t0, n[1]*s0+e[1]*t0
                if dedans(*p,id_) and r.random() > .003:
                    lauf.append(p)
                    continue
                if len(lauf) > 3:
                    rang(lauf,e,n,r.choice(tons),feuilles,r,(3,3,4,4)[b])
                    rangs.append((lauf,e,n,b))
                    if vert:
                        q = [(x+n[0]*ecart_/2,d+n[1]*ecart_/2) for x,d in lauf[1:-1:2]]
                        for (x,d),(u,v) in zip(q,q[1:]):
                            if not (dedans(x+n[0]*ecart_/2,d+n[1]*ecart_/2,id_) and dedans(u+n[0]*ecart_/2,v+n[1]*ecart_/2,id_)):
                                continue
                            herbes.face([(x-.1*n[0],d-.1*n[1],sol(x,d)+.02),(x+.1*n[0],d+.1*n[1],sol(x,d)+.02),
                                         (u+.1*n[0],v+.1*n[1],sol(u,v)+.02),(u-.1*n[0],v-.1*n[1],sol(u,v)+.02)],'Herbe')
                lauf = []
    herbes.draw('Farm pasture',0,0,0)


planter()
# Rows, posts and loose leaves share the layer of the flowers. Its cards keep the leaf mosaic, which would
# shrink to a single tone per face among the walls of the town.
for ob in (mesh('Clipped hedges • rangs',haies[0],haies[1],[VIGNES[t] for t in tons_haies],True,haies[2]),
           pampres.flush('Clipped hedges'),nus.draw('Clipped hedges • piquets',0,0,0)):
    ob['breeze'] = .08
for v in CHEMINS:
    ruban('Farm pasture',v,.92,.035,'Herbe',pas=.8)


# --- Village -------------------------------------------------------------------------------

group('05  •  Village')
bourg = city_parts()


def regard(q, k):
    """The four sides of a block on q as fronts: 0 is its own front. Tells whether the viewer sees it."""
    a = atan2(q.s,q.c)+k*pi/2
    return cos(a) > -.05


def croisee(q, u, w, l, h, m=None, volets=None):
    """A casement window. Its two panes lie before one pale board, so no bar stands in front of the glass."""
    q.face([(u+a,-.05,w+b) for a,b in ((-l/2-.12,-.12),(l/2+.12,-.12),(l/2+.12,h+.12),(-l/2-.12,h+.12))],'Menuiserie')
    m = m or hasard.choice(VITRES)
    for s in (-1,1):
        q.face([(u+s*.25*l+a*.21*l,-.1,w+b) for a,b in ((-1,.05),(1,.05),(1,h-.05),(-1,h-.05))],m)
        if volets:
            q.block(u+s*(l/2+.32),-.05,w+h/2,.4,.12,h+.1,volets)


def toiture(q, w, l, h, pente, m, over=.32):
    """A gable roof with its ridge along u, thick eaves and verges. Returns the height of the ridge."""
    a, f, e, t = w/2+over, h+pente*l/2, h-pente*over, .2
    for s,v in ((1,-over),(-1,l+over)):
        pan(q,[(-a,v,e),(a,v,e),(a,l/2,f),(-a,l/2,f)],m,s)
        pan(q,[(-a,v,e-t),(a,v,e-t),(a,v,e),(-a,v,e)],'Bois gris',s)
    for s in (-1,1):
        pan(q,[(s*w/2,0.,h),(s*w/2,l,h),(s*w/2,l/2,f-.03)],q.mur,s)
        pan(q,[(s*a,-over,e-t),(s*a,l/2,f-t),(s*a,l/2,f),(s*a,-over,e)],'Bois gris',s)
        pan(q,[(s*a,l/2,f-t),(s*a,l+over,e-t),(s*a,l+over,e),(s*a,l/2,f)],'Bois gris',s)
    q.block(0.,l/2,f+.02,2*a,.34,.16,'Tuile brune' if m != 'Ardoise' else 'Plomb')
    return f


def lucarne(q, u, v, w, m, l=1.3, h=1.5):
    """A gabled dormer whose front stands at v."""
    bloc(q,u-l/2,u+l/2,v,v+1.9,w-.6,w+h,'Craie taillée')
    q.face([(u+a*(l/2-.2),v-.05,w+b) for a,b in ((-1,.12),(1,.12),(1,h-.16),(-1,h-.16))],hasard.choice(VITRES))
    for s in (-1,1):
        pan(q,[(u+s*(l/2+.18),v-.2,w+h-.05),(u+s*(l/2+.18),v+2.4,w+h-.05),(u,v+2.4,w+h+.75),(u,v-.2,w+h+.75)],m,s)
    q.face([(u-l/2-.1,v-.03,w+h),(u+l/2+.1,v-.03,w+h),(u,v-.03,w+h+.68)],'Craie taillée')


def maison(x, d, turn, w=10., l=7.5, n=2, mur='Enduit pierre', toit='Tuile', k=.2, pente=.95, coin='Craie taillée', volets=None, porte=0,
           lucarnes=0, porche=False, into=None, z=None):
    """A farmhouse of the wine villages: limestone or render with brick or stone corners. porte is the bay of the door."""
    q = Repere(into or bourg,x,d,sol(x,d) if z is None else z,turn,k)
    q.mur, h = mur, 3.*n+.5
    bloc(q,-w/2,w/2,0.,l,-1.6,h,mur)
    q.block(0.,l/2,.1,w+.14,l+.14,1.,'Craie taillée')
    toiture(q,w,l,h,pente,toit)
    for i in range(4):
        if not regard(q,i):
            continue
        W, L = (w,l) if i%2 == 0 else (l,w)
        f = Repere(q,*((0.,0.),(w/2,l/2),(0.,l),(-w/2,l/2))[i],0.,i*pi/2)
        for s in (-1,1):
            f.block(s*(W/2-.24),-.02,h/2,.6,.16,h,coin)
        f.block(0.,-.02,h-.12,W,.2,.24,coin)
        baies = max(1,round(W/2.7))
        for j in range(baies):
            u = (j-(baies-1)/2)*W/(baies+.3)
            for e in range(n):
                if e == 0 and i == 0 and j == porte and not porche:
                    f.block(u,-.03,1.2,1.5,.16,2.6,coin)
                    f.face([(u+a,-.14,b) for a,b in ((-.5,0.),(.5,0.),(.5,2.2),(-.5,2.2))],hasard.choice(('3f5d6b','6b3f34','4d6148','7a5a3c')))
                elif e or i%2 == 0 or j%2 == 0:
                    croisee(f,u,1.+3.*e,1.15,1.55,None,volets if i%2 == 0 else None)
        if porche and i == 0:                   # the wide gate of a wine grower's yard
            forme = cintre(3.4,3.5)
            vitre(f,w/2-2.6,0.,forme,'Bois',-.12)
            cadre(f,w/2-2.6,0.,forme,cintre(4.2,3.9),.24,coin)
    pas = w/(lucarnes+1)
    for i in range(lucarnes):
        lucarne(q,-w/2+pas*(i+1),.55,h+.75,toit)
    f = h+pente*l/2
    for s in hasard.choice(((-1,),(1,),(-1,1))):
        q.block(s*(w/2-.9),l/2,f+.35,.9,.7,1.5,'Brique')
        q.block(s*(w/2-.9),l/2,f+1.15,1.1,.9,.2,'Craie taillée')
    return q


def eglise(x, d, turn, k):
    """The village church: a low nave, a transept and a square Romanesque tower with a slate spire."""
    q = Repere(bourg,x,d,sol(x,d),turn,k)
    q.mur, m, c = 'Remi', 'Remi', 'Remi clair'
    bloc(q,-9.,8.,-3.8,3.8,-1.5,6.4,m)
    r = Repere(q,-.5,-3.8)
    r.mur = m
    toiture(r,17.,7.6,6.4,1.05,'Tuile brune')
    lathe(q,8.,0.,[(-1.,3.6),(5.6,3.6),(5.7,4.),(9.,.1)],'Tuile brune',10)
    lathe(q,8.,0.,[(-1.,3.66),(5.55,3.66)],m,10)
    bas = Repere(q,0.,-3.8)
    for u in (-7.4,-4.6,4.4,7.2):
        vitre(bas,u,2.2,cintre(1.1,3.,6),'Vitrail')
        cadre(bas,u,2.2,cintre(1.1,3.,6),cintre(1.9,3.4,6),.2,c)
    for u in (-6.,5.8):
        bloc(bas,u-.45,u+.45,-1.,.1,-1.,5.,c)
    ouest = Repere(q,-9.,0.,0.,-pi/2)
    vitre(ouest,0.,0.,cintre(1.8,3.2),'Bois')
    cadre(ouest,0.,0.,cintre(1.8,3.2),cintre(3.,3.8),.4,c)
    vitre(ouest,0.,5.,rond(1.,10),'Vitrail or')
    t = Repere(q,0.,-1.4)
    bloc(t,-2.7,2.7,-2.7,2.7,-1.,12.,m)
    lathe(t,0.,0.,[(11.9,4.1),(12.5,4.2)],c,4,pi/4)
    lathe(t,0.,0.,[(12.4,4.05),(14.2,2.5),(20.6,.06)],'Ardoise',4,pi/4)
    t.vertical(0.,0.,20.4,22.,.07,'Dorure',n=4)
    for i in range(4):
        f = Repere(t,0.,0.,0.,i*pi/2)
        for u in (-1.05,1.05):
            vitre(f,u,8.2,cintre(1.1,2.7,6),'Abat-son',-2.77)
            cadre(f,u,8.2,cintre(1.1,2.7,6),cintre(1.8,3.1,6),.2,c,-2.7)
        f.block(0.,-2.72,7.3,5.6,.24,.36,c)
        vitre(f,0.,5.2,rond(.72,12),'Menuiserie',-2.8)


eglise(4.7,-20.5,.3,.18)
for a in ((5.,-24.6,.12,10.,7.,2,'Brique pâle','Tuile brune'),(1.9,-22.4,.42,8.,6.6,1,'Enduit crème','Tuile'),(6.1,-28.2,.2,8.6,6.6,2,'Enduit pierre','Tuile'),
          (12.2,-24.9,-.1,12.,7.2,2,'Craie taillée','Ardoise'),(15.1,-25.4,.1,9.,7.,1,'Enduit rose','Tuile claire'),(18.3,-26.1,.22,10.5,7.2,2,'Brique','Tuile brune'),
          (10.6,-28.4,-.35,8.6,6.8,2,'Enduit blanc','Tuile brune'),(14.1,-28.9,.05,10.,7.,2,'Enduit crème','Tuile'),
          (13.7,-19.6,-.04,11.,7.4,2,'Enduit rose','Ardoise'),(16.6,-19.9,.14,9.6,7.,2,'Craie taillée','Tuile claire'),(19.6,-20.8,.3,10.,7.2,2,'Enduit pierre','Tuile brune'),
          (11.4,-15.9,.1,9.,7.,1,'Enduit crème','Tuile'),(14.8,-16.4,-.2,10.,7.,2,'Brique pâle','Tuile brune'),(8.6,-15.,.3,8.4,6.8,2,'Enduit pierre','Tuile'),
          (18.4,-17.,.1,9.,7.,1,'Enduit blanc','Tuile'),(.4,-12.8,.35,8.,6.6,2,'Enduit crème','Tuile brune')):
    maison(*a,coin=hasard.choice(('Brique','Craie taillée','Craie taillée')),volets=hasard.choice((None,'7f97a3','a9b59a','c9bfa9','8a5044')),
           porte=hasard.randrange(3),porche=a[3] > 9.8 and hasard.random() < .7,lucarnes=2 if a[3] > 9.4 and hasard.random() < .5 else 0)
# The town hall of the village, with its clock and the flag.
mairie = maison(10.4,-19.,.02,11.,8.,2,'Craie taillée','Ardoise',coin='Brique pâle',porte=1,lucarnes=2)
polygon(mairie,[(-2.2,6.4),(2.2,6.4),(2.2,8.3),(0.,9.7),(-2.2,8.3)],-.3,.5,'Craie taillée')
vitre(mairie,0.,7.9,rond(.75,14),'Menuiserie',-.38)
mairie.block(0.,-.42,8.12,.09,.05,.5,'Fer')
mairie.block(.16,-.42,7.9,.36,.05,.09,'Fer')
mairie.tube((1.9,-.2,5.),(1.9,-1.6,7.6),.05,'Fer',n=4)
bourg.draw('Village',0,0,0)
tricolour('Village • drapeau',*mairie.point(1.9,-1.6,7.6),.34,('2c4a9a','f4efe4','c8372e'),.1,vertical=True)


# --- The post mill of Verzenay -------------------------------------------------------------

group('06  •  Moulin')


def moulin():
    p = city_parts()
    q = Repere(p,MX,MD,sol(MX,MD)-.05,-.5,.245)
    lathe(q,0,0,[(-1.5,3.7),(2.7,3.4),(2.9,3.6),(3.1,3.6)],'Craie taillée',18)
    lathe(q,0,0,[(3.05,4.),(4.5,2.2)],'Bardage',18)
    porte = Repere(q,0.,0.,0.,.45)
    vitre(porte,0.,.1,cintre(1.3,2.1),'Bois',-3.58)
    cadre(porte,0.,.1,cintre(1.3,2.1),cintre(2.,2.5),.18,'Pierre claire',-3.5)
    # The cage: weather boards on a frame that leans out a little.
    a, l, z0, z1 = 2.45, 3.2, 4., 11.4
    rings(q,[[(-a*e,-l*e,z),(a*e,-l*e,z),(a*e,l*e,z),(-a*e,l*e,z)] for z,e in ((z0,.96),(z1,1.04))],'Bardage')
    f = z1+3.4
    for s in (-1,1):                            # the ridge follows the shaft
        pan(q,[(s*3.,-l-.7,z1-.55),(s*3.,l+.6,z1-.55),(0.,l+.6,f),(0.,-l-.7,f)],'Bois gris',s)
        pan(q,[(s*3.,-l-.7,z1-.75),(s*3.,l+.6,z1-.75),(s*3.,l+.6,z1-.55),(s*3.,-l-.7,z1-.55)],'Bardage',s)
        for v in (-2.,.4,2.4):
            q.block(s*2.5,v,7.7,.16,.22,7.4,'Bois')
    q.face([(-2.6,-l*1.04-.02,z1-.1),(2.6,-l*1.04-.02,z1-.1),(0.,-l*1.04-.02,f-.2)],'Bardage')
    q.face([(2.6,l*1.04+.02,z1-.1),(-2.6,l*1.04+.02,z1-.1),(0.,l*1.04+.02,f-.2)],'Bardage')
    for u in (-2.4,0.,2.4):
        q.block(u,-l-.12,7.7,.2,.16,7.4,'Bois')
    for u in (-1.2,1.2):
        croisee(Repere(q,u,-l-.06),0.,6.6,.7,.9,'honey')
    croisee(Repere(q,2.62,-.8,0.,pi/2),0.,7.6,.8,1.,'cool')
    q.block(0.,0.,3.9,5.4,6.8,.4,'Bois')
    # Shaft, stocks and four lattice sails, two of them with their canvas set.
    w, v = 11.6, -l-1.35
    q.tube((0.,-l+.2,w),(0.,v-.35,w),.42,'Fer',.36,8)
    for i in range(4):
        t = .36+i*pi/2
        def P(r, c, y=0.):
            return r*cos(t)-c*sin(t), v+y, w+r*sin(t)+c*cos(t)
        q.tube(P(0.,0.),P(8.2,0.),.19,'Bois',.1,4)
        for c in (1.,1.95):
            q.tube(P(1.7,c,-.04),P(8.,c,-.04),.055,'Bois gris',n=4)
        for j in range(9):
            q.tube(P(1.75+.77*j,-.25,-.09),P(1.75+.77*j,2.,-.09),.05,'Bois gris',n=4)
        r0, r1 = (1.8,7.8) if i%2 else (4.6,7.8)
        toile = [P(r0,.1,-.2),P(r1,.1,-.2),P(r1,1.9,-.2),P(r0,1.9,-.2)]
        q.face(toile,'Voile')
        q.face([(a_,b_+.03,c_) for a_,b_,c_ in toile[::-1]],'Voile')
    # Tail pole and stair on the lee side.
    q.tube((0.,l,4.4),(0.,l+7.4,.7),.17,'Bois',.12,5)
    for s in (-1,1):
        q.tube((s*.55,l+.1,4.2),(s*.55,l+5.2,.1),.08,'Bois gris',n=4)
        q.tube((s*2.3,l+.3,z1-1.),(0.,l+7.2,.9),.05,'Bois gris',n=4)
    for j in range(9):
        q.block(0.,l+.5+.52*j,3.8-.42*j,1.1,.3,.08,'Bois gris')
    p.draw('Moulin de Verzenay',0,0,0)


moulin()


# --- Round the cathedral -------------------------------------------------------------------

group('07  •  Autour de la cathédrale')


def rangee(q, w, n, z, l, h, m=None, cadre_='Pierre claire', y=0., arc=False):
    """A row of n equal windows, w metres in all, in the front of q."""
    for i in range(n):
        u = (i-(n-1)/2)*w/n
        f = cintre(l,h,6) if arc else [(-l/2,0.),(l/2,0.),(l/2,h),(-l/2,h)]
        g = cintre(l+.7,h+.35,6) if arc else [(-l/2-.35,0.),(l/2+.35,0.),(l/2+.35,h+.35),(-l/2-.35,h+.35)]
        vitre(q,u,z,f,m or hasard.choice(VITRES),y-.08)
        cadre(q,u,z,f,g,.3,cadre_,y)


def palais_du_tau():
    """The archbishops' palace: a long wing south of the choir, its classical front to the court on the west."""
    p = city_parts()
    K = Repere(p,CX,CD,0.,PHI,M,LONG)
    q = Repere(K,108.,-61.,0.,-pi/2)
    q.mur, w, l, h = 'Pierre', 48., 14., 13.5
    bloc(q,-w/2,w/2,0.,l,0.,h,'Pierre')
    toiture(q,w,l,h,1.5,'Ardoise',.7)
    q.block(0.,-.3,h-.1,w+1.,1.,.8,'Pierre claire')
    q.block(0.,-.15,6.6,w,.5,.5,'Pierre claire')
    rangee(q,w-3.,11,1.2,1.9,4.2)
    rangee(q,w-3.,11,7.6,1.9,4.2)
    polygon(q,[(-6.6,h+.3),(6.6,h+.3),(0.,h+4.6)],-.9,1.6,'Pierre claire')
    for u in (-6.4,6.4):
        q.block(u,-.5,h/2,1.1,.9,h,'Pierre claire')
    for i in range(7):
        lucarne(q,-19.5+6.5*i,2.,h+2.6,'Ardoise',1.8,2.4)
    sud = Repere(q,w/2,l/2,0.,pi/2)
    rangee(sud,12.,3,1.2,1.7,4.)
    rangee(sud,12.,3,7.6,1.7,4.)
    vitre(sud,0.,17.,rond(1.4,12),'Vitrail')
    for u in (-17.,15.):
        q.block(u,l/2,h+11.,2.4,1.4,4.,'Brique pâle')
    mur = Repere(K,84.,-84.,0.,0.)              # the wall and gate of the court
    bloc(mur,-21.,24.,0.,1.,0.,4.4,'Pierre')
    mur.block(1.5,.5,4.7,46.,1.8,.6,'Pierre claire')
    for u in (-4.,4.):
        mur.block(u,.4,3.6,1.8,2.2,7.2,'Pierre claire')
        lathe(mur,u,.4,[(7.2,.8),(8.6,1.),(9.6,.2)],'Pierre claire',8)
    vitre(mur,0.,0.,cintre(5.,5.6),'Fer',-.2)
    bd.veil(p,.03).draw('Palais du Tau',0,0,0)


def bibliotheque(x, d, turn, k=.125):
    """The Carnegie library of 1928: a plain limestone block with a tall portal and a lantern of glass."""
    p = city_parts()
    q = Repere(p,x,d,0.,turn,k)
    m, c = 'Craie taillée', 'Pierre claire'
    bloc(q,-11.,11.,0.,13.,0.,9.6,m)
    q.block(0.,6.5,9.8,23.,14.,.6,c)
    q.block(0.,6.5,10.5,21.,12.,.9,m)
    bloc(q,-4.6,4.6,-2.6,.3,0.,11.6,m)
    q.block(0.,-1.1,11.9,10.,3.7,.6,c)
    q.block(0.,-1.1,12.6,7.,2.8,.9,m)
    vitre(q,0.,.6,[(-1.9,0.),(1.9,0.),(1.9,7.2),(-1.9,7.2)],'Bronze vert',-2.72)
    for u in (-1.2,0.,1.2):
        q.block(u,-2.8,4.2,.14,.12,7.,'Dorure')
    vitre(q,0.,8.6,[(-3.2,0.),(3.2,0.),(3.2,1.7),(-3.2,1.7)],'Vitrail bleu',-2.7)
    for u in (-2.2,0.,2.2):
        vitre(q,u,9.45,rond(.5,8),'Dorure',-2.78)
    for i in range(3):
        q.block(0.,-3.4-.7*i,.5-.18*i,8.+1.6*i,1.6,.24,c)
    for s in (-1,1):
        for u in (6.4,8.8):
            vitre(q,s*u,1.6,[(-.75,0.),(.75,0.),(.75,6.4),(-.75,6.4)],'honey')
            for z in (3.2,4.8,6.4):
                q.block(s*u,-.14,z+.1,1.6,.1,.16,c)
        q.block(s*7.6,-1.6,.5,5.6,1.4,1.,'Craie taillée')
        f = Repere(q,s*11.,6.5,0.,s*pi/2)
        rangee(f,11.,4,1.6,1.4,6.4,'honey',c)
    lathe(q,0.,7.,[(10.9,4.2),(11.6,4.2)],c,8,pi/8)
    lathe(q,0.,7.,[(11.5,3.6),(13.8,3.6)],'honey',8,pi/8)
    for i in range(8):
        q.vertical(3.7*cos(pi/8+i*pi/4),7.+3.7*sin(pi/8+i*pi/4),11.5,13.9,.22,c,n=4)
    lathe(q,0.,7.,[(13.8,4.),(14.2,4.),(15.,2.6),(15.4,2.5),(16.,.6)],c,8,pi/8)
    p.draw('Bibliothèque Carnegie',0,0,0)


def fuseau(q, stations, m, n=8):
    """A body lofted along u through (u, height of the middle, half width, half height)."""
    rings(q,[[(u,a*cos(i*tau/n),w+h*sin(i*tau/n)) for i in range(n)] for u,w,a,h in stations],m)


def cheval(q, robe='Robe', crin='Crin', pas=.16):
    """A draught horse that looks along +u, 1.65 metres at the withers."""
    fuseau(q,[(-.98,1.22,.1,.14),(-.88,1.24,.27,.3),(-.55,1.22,.34,.37),(-.1,1.16,.33,.36),(.3,1.17,.33,.38),(.6,1.24,.26,.34),(.76,1.32,.16,.24)],robe)
    fuseau(q,[(.5,1.36,.15,.3),(.8,1.66,.12,.25),(1.06,1.98,.1,.17)],robe)
    fuseau(q,[(.96,2.02,.09,.12),(1.1,2.05,.11,.16),(1.32,1.9,.09,.12),(1.54,1.73,.075,.09),(1.6,1.7,.05,.06)],robe)
    fuseau(q,[(.36,1.66,.035,.12),(.7,1.92,.04,.15),(1.0,2.2,.03,.08)],crin,5)
    for s in (-1,1):
        q.tube((1.0,s*.07,2.14),(1.02,s*.1,2.32),.05,robe,.01,4)
        for u,e in ((-.68,-s*pas),(.52,s*pas)):
            q.tube((u,s*.2,1.12),(u+.5*e,s*.19,.56),.14,robe,.075,6)
            q.tube((u+.5*e,s*.19,.58),(u+e,s*.19,.02),.075,robe,.1,6)
    q.tube((-.98,0.,1.36),(-1.16,0.,.6),.08,crin,.03,5)


surface('Robe','efe9dd',.75)
surface('Crin','cdc3b3',.85)


def jeanne_d_arc(x, d, turn):
    """Joan of Arc on horseback before the west front, sword raised, in green bronze."""
    p = city_parts()
    q = Repere(p,x,d,0.,turn,.2)
    q.block(0.,0.,.2,5.,3.6,.4,'Pierre claire')
    q.block(0.,0.,1.3,3.3,1.7,2.,'Pierre claire')
    q.block(0.,0.,2.4,3.6,2.,.24,'Pierre claire')
    h = Repere(q,0.,0.,2.5,0.,1.15)
    cheval(h,'Bronze vert','Bronze vert')
    h.vertical(-.05,0.,1.4,2.2,.24,'Bronze vert',.19,7)
    h.vertical(-.05,0.,2.2,2.5,.1,'Bronze vert',.12,7)
    for s in (-1,1):
        h.tube((0.,s*.3,1.5),(.3,s*.4,.8),.1,'Bronze vert',.07,5)
    h.tube((-.05,-.2,2.1),(.35,-.42,2.55),.07,'Bronze vert',.05,5)
    h.tube((.35,-.42,2.5),(.5,-.5,3.5),.035,'Dorure',.012,4)
    p.draw('Jeanne d’Arc',0,0,0)


def fontaine_sube(x, d):
    """The Subé fountain: a gilded Victory on a tall column over its basin."""
    p = city_parts()
    q = Repere(p,x,d,0.,.3,.125)
    lathe(q,0,0,[(0.,5.2),(.9,5.2),(1.,5.5),(1.3,5.5)],'Pierre claire',12)
    lathe(q,0,0,[(1.31,4.9),(1.33,4.9)],'Écume',12)
    lathe(q,0,0,[(1.,2.6),(4.4,2.2),(4.8,3.),(5.2,2.4),(7.,1.5),(7.4,1.9)],'Pierre',8,pi/8)
    for i in range(4):
        statue(q,2.7*cos(i*pi/2+.4),2.7*sin(i*pi/2+.4),2.,3.4,'Bronze vert')
    lathe(q,0,0,[(7.3,1.),(16.4,.8),(16.6,1.4),(17.4,1.5)],'Pierre claire',10)
    q.vertical(0.,0.,17.3,20.4,.6,'Dorure',.36,7)
    q.vertical(0.,0.,20.4,21.4,.34,'Dorure',.24,7)
    for s in (-1,1):                            # her wings, seen from both sides
        for y in (.25,.33):
            pan(q,[(s*.2,y,19.2),(s*1.,y,18.2),(s*2.1,y,21.6),(s*.9,y,21.)],'Dorure',s if y < .3 else -s)
    q.tube((.2,-.1,20.4),(.7,-.4,22.4),.14,'Dorure',.1,5)
    p.draw('Fontaine Subé',0,0,0)


palais_du_tau()
BIBLI = -1.15, -.5
bibliotheque(*BIBLI,.2)
JEANNE = -5.75, 2.1
jeanne_d_arc(*JEANNE,-2.6)
fontaine_sube(-9.9,4.4)

# --- The town ------------------------------------------------------------------------------

group('08  •  Ville')
for u,v,w,l in ((62.,0.,184.,62.),(-22.,0.,40.,62.),(96.,-60.,58.,56.)):
    ville.reserve(*cath(u,v)[:2],w*M*LONG,l*M,PHI)
ville.reserve(RX+M*cos(RPHI)*.84*56,RD+M*sin(RPHI)*.84*56,132*M*.84,58*M,RPHI)
ville.reserve(BIBLI[0]-.1,BIBLI[1]+.5,3.6,3.2,.2)
ville.reserve(-9.9,4.4,1.7,1.7)
ville.reserve(*JEANNE,1.6,1.4)
DOMAINE = 18.6, -6.8, .06
ville.reserve(DOMAINE[0],DOMAINE[1],9.8,5.6,DOMAINE[2])
HALLES = 8.6, 33., .62
ville.reserve(*HALLES[:2],10.6,6.2,HALLES[2])
MAIRIE = 10.3, 18.4, .5
ville.reserve(*MAIRIE[:2],7.,3.6,MAIRIE[2])
QUAI = DEMI+2.7
# The houses that look on the canal: place along it, width, storeys, wall, ornament, top.
RANG = []
for x0,maisons in ((5.6,((10.4,4,'Craie taillée','Brique pâle','mansarde'),(9.4,5,'Brique pâle','Craie taillée','fronton'),
                          (10.6,4,'Enduit crème','Craie taillée','mansarde'),(9.6,4,'Brique','Craie taillée','fronton'))),
                   (-10.6,((10.4,4,'Enduit crème','Craie taillée','mansarde'),(10.,5,'Craie taillée','Brique','fronton'),(10.6,4,'Brique pâle','Craie taillée','mansarde')))):
    s = min(CANAL.s,key=lambda s: abs(CANAL.at(s)[0]-x0))
    for w,*reste in maisons:
        l = w*M*1.08*(1.16 if x0 < -9. else 1.)
        x, d, t = CANAL.at(s+l/2,-QUAI-.05)
        RANG.append((x,d,t+pi,w,*reste))
        ville.reserve(x+.62*sin(t),d-.62*cos(t),l,1.3,t)
        s += l


for x,d,t,w,*reste in ((-3.95,2.5,.36,10.8,4,'Craie taillée','Brique','fronton'),(-2.65,3.5,.4,11.,5,'Brique pâle','Craie taillée','mansarde'),
                       (1.35,1.5,.3,10.4,5,'Enduit crème','Craie taillée','fronton'),(2.75,2.2,.34,11.,4,'Brique pâle','Craie taillée','mansarde'),
                       (4.35,1.2,.4,10.4,4,'Craie taillée','Brique','fronton')):
    RANG.append((x,d,t,w,*reste))
    ville.reserve(x-.62*sin(t),d+.62*cos(t),w*M*1.12,1.34,t)


def en_ville(x, d):
    return cote(x,d) > QUAI


def quartier(x, d):
    r = ville.rng.random()
    if d > 84:
        return 'villas' if r < .45 else 'field' if r < .72 else 'industry' if r < .84 else 'copse'
    if x < -13. and d > 26:
        return 'industry' if r < .4 else 'quarter' if r < .75 else 'park'
    if d > 52:
        return 'quarter' if r < .5 else 'villas' if r < .72 else 'estate' if r < .84 else 'park'
    if x > 14 or (d < -3. and x > 3.):
        return 'villas' if r < .5 else 'quarter' if r < .85 else 'park'
    return 'quarter' if r < .84 else 'old' if r < .93 else 'square'


for x,d,h,n,o in ((-10.3,14.5,5.2,1,dict(head='onion',cap='slate',roof='slate',wall='stone')),       # Saint-Jacques
                  (15.8,14.,4.6,1,dict(head='spire',cap='slate',roof='slate',wall='cream')),
                  (6.4,47.,4.4,2,dict(head='spire',cap='slate',roof='slate',wall='stone')),
                  (-13.6,33.,4.4,1,dict(head='spire',cap='slate',roof='slate',wall='cream')),
                  (18.6,38.,4.8,1,dict(head='needle',cap='slate',roof='slate',wall='cream')),
                  (13.4,60.,4.2,1,dict(head='spire',cap='slate',roof='slate',wall='cream'))):
    ville.put(bd.church(h,n,**o),x,d,.5,name='Église',flood=.12)
MURS = 'f3e6cb','ead8b6','e0c6a2','efe8da','dcbd9b','d2a98c','e6dccb'
TOITS = '6a7480','5e6773','78818b','8d5846','a0654c','707a86','5c6470'
ville.fill(quartier,walls=MURS,roofs=TOITS,roof=('mansard','gable','mansard','hip'),old=('gable','gabled','gable'),
           trees=('7f8f42','b09a3e','66803c','c07f32','93903e'),where=en_ville,fit=True,lamps=0,lit=.32,leafy=.8,glow=.8,slabs=(5,6,8),paving='b8ab9a')
ville.stats()


def halles():
    """The Halles du Boulingrin of 1929: a thin parabolic vault of concrete with glazed ends."""
    p = city_parts()
    q = Repere(p,*HALLES[:2],plat(*HALLES[:2]),HALLES[2],M*.78)
    n, w, l, h = 12, 19., 52., 20.
    arc = [(-w*(1-2*i/n),h*(1-(1-2*i/n)**2)+1.2) for i in range(n+1)]
    for (a,b),(e,f) in zip(arc,arc[1:]):
        q.face([(a,-l,b),(a,l,b),(e,l,f),(e,-l,f)][::-1],'Voûte')
    for j in range(9):
        v = -l+2*l*j/8
        for (a,b),(e,f) in zip(arc[::2],arc[2::2]):
            q.tube((a,v,b+.3),(e,v,f+.3),.5,'Béton',n=4)
    q.face([(a,-l+.6,b) for a,b in arc],'honey')
    for i in range(1,n,2):
        q.block(arc[i][0],-l+.3,arc[i][1]/2+.4,.6,.4,arc[i][1]-1.,'Craie taillée')
    q.block(0.,-l+.2,4.6,34.,.7,.9,'Craie taillée')
    for s in (-1,1):
        bloc(q,*sorted((s*w,s*(w+7.))),-l+4.,l-4.,0.,5.4,'Craie taillée')
        for j in range(10):
            f = Repere(q,s*(w+7.),-l+9.+9.6*j,0.,s*pi/2)
            vitre(f,0.,1.,[(-3.4,0.),(3.4,0.),(3.4,3.),(-3.4,3.)],'amber')
    bd.veil(p,ville.air(HALLES[1])).draw('Halles du Boulingrin',0,0,0)


def hotel_de_ville():
    """The town hall in the style of Louis XIII with its slim bell tower."""
    p = city_parts()
    q = Repere(p,*MAIRIE[:2],plat(*MAIRIE[:2]),MAIRIE[2],M)
    q.mur, w, l, h = 'Pierre', 58., 15., 13.
    bloc(q,-w/2,w/2,0.,l,0.,h,'Pierre')
    toiture(q,w,l,h,1.35,'Ardoise',.7)
    q.block(0.,-.2,6.4,w,.8,.7,'Pierre claire')
    rangee(q,w-3.,13,1.2,2.2,4.2,None,arc=True)
    rangee(q,w-3.,13,7.4,2.,4.4)
    for u in (-24.,0.,24.):
        r = Repere(q,u,-1.6)
        r.mur = 'Pierre claire'
        bloc(r,-5.2,5.2,0.,17.,0.,h+1.4,'Pierre claire')
        rings(r,[[(-5.6*k,-.4+8.9*(1-k),z),(5.6*k,-.4+8.9*(1-k),z),(5.6*k,17.4-8.9*(1-k),z),(-5.6*k,17.4-8.9*(1-k),z)] for z,k in ((h+1.3,1.),(h+12.,.42))],'Ardoise')
        vitre(r,0.,7.4,cintre(3.,5.6),'Vitrail')
        cadre(r,0.,7.4,cintre(3.,5.6),cintre(4.4,6.3),.4,'Pierre')
    t = Repere(q,0.,7.)
    lathe(t,0,0,[(24.,3.2),(29.,3.),(29.6,3.8),(30.2,2.7),(35.4,2.6),(36.,3.3),(38.6,2.8),(40.4,1.2),(43.,1.1),(43.4,1.5),(47.4,.1)],'Ardoise',8,pi/8)
    lathe(t,0,0,[(30.4,2.75),(35.2,2.65)],'Pierre claire',8,pi/8)
    for i in range(4):
        vitre(Repere(t,0.,0.,0.,i*pi/2),0.,30.9,cintre(1.5,3.8,6),'Ombre',-2.7)
    bd.veil(p,ville.air(MAIRIE[1])).draw('Hôtel de Ville',0,0,0)


halles()
hotel_de_ville()

# --- Canal ---------------------------------------------------------------------------------

group('09  •  Canal')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .012
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .08
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('23494d'), color('5b8d88')
EAU = -.16


def onde(i, j):
    s = CANAL.long*j/250
    x, d, _ = CANAL.at(s,(DEMI+.3)*(1-i/3))
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,EAU+plat(x,d)+.006*cos(1.9*x-.7*d+t)+.004*sin(4.1*x+1.3*d+.6*t))


grid_mesh('Canal',6,250,onde,'Fjord')
p = city_parts()
bords = [[CANAL.at(s,-DEMI-o)[:2] for o in (0.,.16,1.35)]+[plat(*CANAL.at(s,-DEMI)[:2])] for s in CANAL.s[::2]]
for (a,b,c,za),(e,f,g,ze) in zip(bords,bords[1:]):
    p.face([(*a,za+.05),(*e,ze+.05),(*e,ze-.5),(*a,za-.5)],'Craie taillée')
    p.face([(*b,za+.05),(*f,ze+.05),(*e,ze+.05),(*a,za+.05)],'Craie taillée')
    p.face([(*b,za+.02),(*b,za+.05),(*f,ze+.05),(*f,ze+.02)],'Craie taillée')
    p.face([(*c,za+.02),(*g,ze+.02),(*f,ze+.02),(*b,za+.02)],'Quai')
p.draw('Quai',0,0,0)


def berge(i, j):
    o, z = ((-.05,-.36),(.12,-.14),(.26,-.08),(.42,-.02),(.62,-.02))[i]
    x, d, _ = CANAL.at(CANAL.s[2*j],DEMI+o)
    return xyz(x,d,plat(x,d)+z)


grid_mesh('Canal bank',4,(len(CANAL.s)-1)//2,berge,'Berge').data.flip_normals()
ruban('Road bed',CANAL,.72,-.012,'Chaussée',z=plat,o=-DEMI-2.05,pas=.8)
ruban('Towpath',CANAL,.5,-.012,'Piste',z=plat,o=DEMI+1.,pas=.8)


def pont():
    """The stone bridge that carries the vineyard road into the town."""
    p = city_parts()
    x, d, t = ROUTE.at(PONT)
    q = Repere(p,x,d,plat(x,d),t)
    l, n = DEMI+.75, 10
    dos = [(-l+2*l*i/n,.03+.27*(1.-(2*i/n-1.)**2)) for i in range(n+1)]
    for (a,b),(e,f) in zip(dos,dos[1:]):
        q.face([(a,-.62,b),(e,-.62,f),(e,.62,f),(a,.62,b)],'Piste')
        for s in (-1,1):
            v0, v1 = s*.62, s*.76
            pan(q,[(a,v1,-.5),(e,v1,-.5),(e,v1,f+.2),(a,v1,b+.2)],'Craie taillée',-s)
            pan(q,[(a,v0,b),(e,v0,f),(e,v0,f+.2),(a,v0,b+.2)],'Craie taillée',s)
            pan(q,[(a,v0,b+.2),(e,v0,f+.2),(e,v1,f+.2),(a,v1,b+.2)],'Pierre claire',s)
    for s in (-1,1):
        f = Repere(q,0.,s*.76,0.,0. if s < 0 else pi)
        vitre(f,0.,-.5,[(-1.3,0.),(1.3,0.)]+[(1.3*cos(pi*i/10),.24+.34*sin(pi*i/10)) for i in range(11)],'Ombre',-.012)
        for u in (-l+.1,l-.1):
            q.block(u,s*.7,.2,.24,.24,.5,'Pierre claire')
            q.block(u,s*.7,.48,.3,.3,.07,'Craie taillée')
    p.draw('Pont du canal',0,0,0)


pont()


def canal_x(x):
    """The place on the canal before the town at a given x."""
    return min((s for s in CANAL.s if s < COUDE+2.),key=lambda s:abs(CANAL.at(s)[0]-x))


bateaux = city_parts()


def peniche(s, o, sens, coque, bache, charge=True):
    """A Freycinet barge, 38 metres long, with its wheelhouse aft."""
    x, d, t = CANAL.at(s,o)
    q = Repere(bateaux,x,d,EAU+plat(x,d),t+(0. if sens > 0 else pi),M)
    contour = (-19,-1.5),(-17.6,-2.5),(15,-2.5),(18.2,-1.4),(19.2,0.),(18.2,1.4),(15,2.5),(-17.6,2.5),(-19,1.5)
    for z0,z1,k0,k1,m in ((-1.2,.9,.95,1.,'2d3036'),(.9,1.3,1.02,1.02,'Écume'),(1.3,1.9,1.,1.03,coque)):
        rings(q,[[(u*k,v*k,z) for u,v in contour] for z,k in ((z0,k0),(z1,k1))],m)
    if charge:
        rings(q,[[(u,1.95*cos(i*pi/6),1.85+1.15*sin(i*pi/6)) for i in range(7)] for u in (-11.,13.)],bache)
        for u in (-5.,1.,7.):
            rings(q,[[(u+e,2.02*cos(i*pi/6),1.85+1.24*sin(i*pi/6)) for i in range(7)] for e in (-.2,.2)],'Craie taillée')
    else:                                       # a floating tavern under an awning
        q.block(0.,0.,2.2,25.,4.2,.5,'Bois')
        for u in range(-11,13,4):
            for v in (-1.9,1.9):
                q.vertical(u,v,2.4,4.8,.1,'Menuiserie',n=4)
        q.block(1.,0.,4.9,25.4,4.8,.2,bache)
        for i in range(5):
            q.block(-9.+4.6*i,0.,3.,1.5,1.4,.16,'Voile')
    q.block(-14.2,0.,3.1,3.8,3.6,2.6,'Enduit blanc')
    q.block(-14.2,0.,4.55,4.6,4.4,.3,coque)
    for s in (-1,1):
        f = Repere(q,-14.2,s*1.8,0.,0. if s < 0 else pi)
        vitre(f,0.,2.9,[(-1.5,0.),(1.5,0.),(1.5,1.2),(-1.5,1.2)],'honey')
        q.block(16.4,s*.8,2.3,.5,.5,.8,'Fer')
    f = Repere(q,-12.3,0.,0.,pi/2)
    vitre(f,0.,2.9,[(-1.4,0.),(1.4,0.),(1.4,1.2),(-1.4,1.2)],'honey')
    q.vertical(-18.2,0.,1.8,4.8,.08,'Fer',n=4)
    tricolour('Péniche • pavillon',*q.point(-18.2,0.,4.8),.17,('2c4a9a','f4efe4','c8372e'),t+(pi if sens > 0 else 0.),vertical=True)


for x,o,sens,coque,bache,charge in ((9.4,-1.1,1,'7c2f35','4c6b58',True),(1.6,-1.08,1,'2f5a72','c25a3c',False),(-13.6,.2,1,'3f6a52','b9a98a',True),
                                    (24.,.3,-1,'35506e','8d3b34',True),(15.2,-1.1,-1,'5a4336','6d7f8f',True)):
    s = canal_x(x) if x > -12. else min(CANAL.s,key=lambda s:abs(CANAL.at(s)[1]-1.4)+abs(CANAL.at(s)[0]+14.4))
    peniche(s,o,sens,coque,bache,charge)
bateaux.draw('Péniches',0,0,0)


rue = city_parts()


def immeuble(x, d, turn, w, n, mur, accent, haut):
    """A house of the rebuilding after 1919: shops, an oriel, a carved frieze and a stepped gable or a mansard."""
    q = Repere(rue,x,d,plat(x,d),turn,M*1.08)
    q.mur, l, h = mur, 11.5, 3.3*n+1.4
    bloc(q,-w/2,w/2,0.,l,-1.,h,mur)
    q.block(0.,l/2,2.,w+.03,l+.3,4.1,'Craie taillée')
    toile = hasard.choice(('c4513c','e9dfc8','4f7a63','d9a441','3f6480'))
    for u in (-w/3,w/3):
        vitre(q,u,.5,[(-w*.13,0.),(w*.13,0.),(w*.13,2.7),(-w*.13,2.7)],'honey',-.22)
        for s,b in ((1,3.),(-1,2.97)):
            pan(q,[(u-w*.15,-1.5,b-.4),(u+w*.15,-1.5,b-.4),(u+w*.15,-.2,b+.5),(u-w*.15,-.2,b+.5)],toile,s)
    vitre(q,0.,0.,[(-.8,0.),(.8,0.),(.8,2.9),(-.8,2.9)],'Bois',-.22)
    o = 1.75
    bloc(q,-o,o,-1.1,.1,4.3,h-1.6,accent)
    q.block(0.,-.6,h-1.5,2*o+.4,1.5,.3,'Craie taillée')
    for e in range(1,n):
        z = 3.3*e+1.7
        vitre(q,0.,z,[(-1.3,0.),(1.3,0.),(1.3,1.9),(-1.3,1.9)],hasard.choice(VITRES),-1.18)
        for s in (-1,1):
            f = Repere(q,s*o,-.5,0.,s*pi/2)
            vitre(f,0.,z,[(-.35,0.),(.35,0.),(.35,1.9),(-.35,1.9)],hasard.choice(VITRES))
            u = s*(w/2-1.55)
            croisee(q,u,z,1.35,2.,None)
            q.block(u,-.34,z-.3,2.2,.6,.14,'Craie taillée')
            if e%2:
                q.block(u,-.62,z+.2,2.2,.06,.8,'Fer')
    q.block(0.,-.1,h-.75,w,.3,.9,accent)
    for i in range(int(w/1.3)):
        vitre(q,(i+.5)*1.3-int(w/1.3)*.65,h-.75,rond(.34,6),'Dorure' if haut == 'fronton' else 'Craie taillée',-.32)
    q.block(0.,l/2,h+.1,w+.05,l+.5,.3,'Craie taillée')
    rings(q,[[(a*(w/2-r),b*(l/2-r)+l/2,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((h+.2,.1),(h+3.6,1.5),(h+4.7,4.))],'Ardoise')
    if haut == 'fronton':
        for i in range(3):
            q.block(0.,.16,h+.9+1.5*i,w*(.66-.2*i),.7,1.5,mur)
            q.block(0.,.16,h+1.72+1.5*i,w*(.66-.2*i)+.3,.9,.2,'Craie taillée')
        vitre(q,0.,h+1.6,cintre(1.9,2.1),hasard.choice(VITRES),-.3)
        cadre(q,0.,h+1.6,cintre(1.9,2.1),cintre(2.6,2.5),.18,'Craie taillée',-.25)
    else:
        for u in (-w/3.2,0.,w/3.2):
            lucarne(q,u,.25,h+.9,'Ardoise',1.7,1.7)
    for u in (-w/2+1.4,w/2-1.4):
        q.block(u,l*.6,h+4.6,1.5,1.,2.2,'Brique')
    for k in (1,3):                             # windows in the side walls
        if regard(q,k):
            f = Repere(q,(w/2 if k == 1 else -w/2),l/2,0.,k*pi/2)
            for u in (-3.,2.6):
                for e in range(1,n):
                    croisee(f,u,3.3*e+1.7,1.2,1.9)


for a in RANG:
    immeuble(*a)
rue.draw('Quai • maisons',0,0,0)

# --- Left bank -----------------------------------------------------------------------------

group('10  •  Rive gauche')
faubourg = bd.City('Faubourg',77,near=17.,far=104.,top=.4285,level=0.,turn=.2,shrink=.36,cell=(6.2,5.1),storey=.36,pitch=.28,street=.42,
                   haze=(.05,.42),paint=64.,start=-13.4)
STADE, COMEDIE, CLOTILDE = (-24.6,16.,.3), (-19.6,-.6,.2), (-19.2,-7.8,.3)
for x,d,w,l,t in ((*STADE[:2],8.6,10.4,STADE[2]),(COMEDIE[0],COMEDIE[1]+.6,5.6,4.6,COMEDIE[2]),(CLOTILDE[0]+.3,CLOTILDE[1]-.9,4.6,7.2,CLOTILDE[2])):
    faubourg.reserve(x,d,w,l,t)


def rive_gauche(x, d):
    r = faubourg.rng.random()
    if d > 30 or x < -30.:
        return 'industry' if r < .34 else 'field' if r < .7 else 'copse' if r < .82 else 'villas'
    if d > 6:
        return 'estate' if r < .4 else 'quarter' if r < .6 else 'villas' if r < .8 else 'park'
    return 'villas' if r < .6 else 'quarter' if r < .76 else 'park'


faubourg.reserve(-14.9,-9.7,4.4,5.4,.2)
faubourg.fill(rive_gauche,walls=MURS,roofs=('8d5846','a0654c','6a7480','7d5140','78818b'),trees=('7f8f42','b09a3e','66803c','c07f32','93903e'),
              where=lambda x,d: cote(x,d) < -DEMI-2.1 and x < -12.6 and d > pied(x)+1.6,fit=True,lamps=0,lit=.3,leafy=.8,glow=.7,slabs=(6,8,9),
              paving='b8ab9a',crops=('8fa254','c9b27a','7f9a4e'))
bd.put(bd.stadium(5.6,7.6,1.5,masts=4),'Stade Auguste-Delaune',*STADE[:2],plat(*STADE[:2]),STADE[2],haze=.05)
bd.put(bd.domed(4.4,3.,wall='cream',cap='slate',turrets=4),'Sainte-Clotilde',*CLOTILDE[:2],0.,CLOTILDE[2],haze=.01)


def comedie():
    """The Comédie of 1969: interlocking blocks of concrete behind tall upright fins."""
    p = city_parts()
    q = Repere(p,*COMEDIE[:2],plat(*COMEDIE[:2]),COMEDIE[2],M)
    bloc(q,-23.,23.,0.,38.,0.,6.,'Béton')
    vitre(q,0.,.6,[(-20.,0.),(20.,0.),(20.,3.6),(-20.,3.6)],'honey',-.1)
    for i in range(12):
        q.block(-20.5+41*i/11,-.2,2.4,.5,.5,4.4,'Béton')
    for u0,u1,v0,v1,z0,z1 in ((-19.,5.,3.,30.,5.9,15.),(1.,21.,7.,34.,5.8,12.),(-11.,9.,14.,35.,11.,22.5)):
        bloc(q,u0,u1,v0,v1,z0,z1,'Béton')
        n = round((u1-u0)/2.4)
        for i in range(n+1):
            q.block(u0+(u1-u0)*i/n,v0-.4,(z0+z1)/2+.6,.7,1.,z1-z0+.8,'Craie taillée')
        f = Repere(q,u0,(v0+v1)/2,0.,-pi/2)
        for i in range(9):
            f.block((v1-v0)*(i/8-.5),-.4,(z0+z1)/2+.6,.7,1.,z1-z0+.8,'Craie taillée')
    p.draw('Comédie',0,0,0)


comedie()
banlieue = city_parts()
for a in ((-14.9,-8.2,.28,9.,7.4,2,'Brique pâle','Tuile brune'),(-13.6,-10.2,.2,8.4,7.,2,'Enduit crème','Ardoise'),(-15.8,-11.4,.12,9.6,7.4,2,'Brique','Tuile'),
          (-23.6,-12.2,.24,9.,7.4,2,'Enduit pierre','Ardoise')):
    maison(*a,k=.145,into=banlieue,coin='Craie taillée',volets=hasard.choice((None,'7f97a3','a9b59a')),lucarnes=hasard.choice((0,2)))
banlieue.draw('Faubourg • maisons',0,0,0)

# --- The champagne estate ------------------------------------------------------------------

group('11  •  Domaine')


def domaine():
    """A champagne estate in the manner of an Elizabethan castle, blue render striped with red brick, over its chalk pits."""
    p = city_parts()
    x, d, t = DOMAINE
    q = Repere(p,x,d-1.6,plat(x,d),t,.115)
    q.mur = 'Enduit bleu'

    def tourelle(u, v, r, h, chapeau, m='Enduit bleu'):
        lathe(q,u,v,[(0.,r),(h,r)],m,12)
        for z in range(3,int(h),4):
            lathe(q,u,v,[(z,1.03*r),(z+.7,1.03*r)],'Brique',12)
        lathe(q,u,v,[(h-.1,r),(h+.7,1.2*r),(h+1.9,1.2*r)],'Craie taillée',12)
        for i in range(8):
            g = Repere(q,u,v,0.,i*pi/4)
            if i%2 == 0:
                for z in (h*.35,h*.68):
                    vitre(g,0.,z,cintre(.45*r,1.9,6),'amber',-1.02*r)
            g.block(0.,-1.12*r,h+2.3,.5*r,.3*r,.9,'Craie taillée')
        if chapeau:
            lathe(q,u,v,[(h+1.8,1.12*r),(h+1.8+2.6*r,.05)],chapeau,12)
            q.vertical(u,v,h+1.7+2.6*r,h+3.4+2.6*r,.1,'Dorure',n=4)

    def corps(u, v, w, l, h, m, pignon=True, toit='Ardoise'):
        r = Repere(q,u,v)
        r.mur = m
        bloc(r,-w/2,w/2,0.,l,0.,h,m)
        for z in (3.6,7.2):
            if z < h:
                r.block(0.,l/2,z,w+.16,l+.16,.6,'Craie taillée' if m == 'Brique' else 'Brique')
        toiture(r,w,l,h,1.1,toit,.4)
        n = max(2,round(w/3.4))
        rangee(r,w-1.6,n,1.,1.5,2.1,None,'Craie taillée')
        if h > 6.5:
            rangee(r,w-1.6,n,4.6,1.5,2.,None,'Craie taillée')
        if pignon:                              # a stepped gable in the middle of the front
            for i in range(4):
                r.block(0.,-.2,h+.7+1.4*i,6.4-1.5*i,.9,1.4,m)
                r.block(0.,-.2,h+1.45+1.4*i,6.8-1.5*i,1.1,.2,'Craie taillée')
            vitre(r,0.,h+1.,cintre(1.4,2.4),'amber',-.68)
        return r

    corps(-1.,3.,26.,12.,9.,'Enduit bleu')
    corps(21.,5.,17.,11.,6.2,'Brique',False,'Tuile brune')
    corps(-23.5,4.5,18.,11.,6.2,'Enduit bleu')
    tourelle(-14.4,3.2,2.7,13.,'Ardoise')
    tourelle(12.4,3.2,2.3,11.,None)
    tourelle(8.2,14.,3.1,21.,'Brique')
    tourelle(-33.,6.,2.4,8.,'Ardoise')
    # Two round towers guard the gate. The road to the cellars passes between them.
    for u in (-5.,5.):
        tourelle(u-1.,-15.,1.8,7.4,'Ardoise','Brique')
    bloc(q,-4.2,2.2,-15.6,-14.4,0.,6.4,'Enduit bleu')
    vitre(q,-1.,0.,cintre(3.8,5.),'Bois',-15.7)
    cadre(q,-1.,0.,cintre(3.8,5.),cintre(4.8,5.6),.3,'Craie taillée',-15.6)
    for u0,u1 in ((-34.,-7.6),(5.6,34.)):
        bloc(q,u0,u1,-15.3,-14.7,0.,1.6,'Craie taillée')
        for i in range(8):
            q.block(u0+(u1-u0)*i/7,-15.,2.1,.5,.5,1.,'Brique')
    # The mouth of a Gallo-Roman chalk pit beside the park.
    for a in range(6):
        w = 12.-1.4*a
        q.block(38.,6.+1.*a,.9+1.1*a,w,9.-a,1.2,'Craie taillée')
    vitre(q,38.,.1,cintre(3.4,3.6),'Ombre',1.42)
    p.draw('Domaine de champagne',0,0,0)


domaine()
tricolour('Domaine • drapeau',DOMAINE[0]-1.66,DOMAINE[1]-1.23,2.35,.34,('2c4a9a','f4efe4','c8372e'),.1,vertical=True)
nappe_parc = lambda i,j: xyz(DOMAINE[0]-4.6+9.4*i/6,DOMAINE[1]-3.1+2.6*j/3,plat(0,DOMAINE[1])+.004)
grid_mesh('Continuous park',6,3,nappe_parc,'Pré')

# --- Trees ---------------------------------------------------------------------------------

group('12  •  Arbres')
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('56662d','7b8836','a9a23c','dcb441','ebcb55','cd852e','ab532b','7c3526','4c6a35','86a046')])
twigs, bois = city_parts(), Random(1920)
peuplier, tilleul, erable, hetre, chene, noyer, pommier, prunier = (2,3,4,4), (1,2,3,4), (6,5,3,4), (7,6,5,3), (0,8,1,9), (0,1,2,3), (8,1,9,2), (7,6,5,5)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+bois.uniform(-.4,.4), bois.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bois.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bois.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bois.uniform(.35,1.05))
            e = q+(out*.3+side*bois.choice((-.42,.42))+up*bois.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bois.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bois.choice(shade[1:] if u > -.1 else shade[:2]))


def arbre(x, d, z, h, spread=1., shade=tilleul, sprigs=12, n=7, leaf=1., tronc=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h*tronc,'Bark',.015*h*tronc,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bois.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*bois.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def colonne_(x, d, z, h):
    """A Lombardy poplar in gold: branches that climb close to the stem."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.7*h),.017*h,'Bark',.006*h,5)
    for j in range(40):
        t, a = (j+.5)/40, 2.4*j+bois.uniform(-.3,.3)
        r = .155*h*sin(pi*min(1.,.16+.86*t))**.75
        p = xyz(x+.25*r*cos(a),d+.25*r*sin(a),z+h*(.1+.72*t))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        for k in range(3):
            q = p+side*r*bois.uniform(-.55,.55)+up*h*bois.uniform(-.03,.03)
            tip = q+out*r*bois.uniform(.55,.9)+up*h*bois.uniform(.09,.15)
            w = side*r*bois.uniform(.26,.4)
            m = q.lerp(tip,.45)+out*.1*r
            crowns.face([q,m-w,tip,m+w],bois.choice(peuplier[1:] if t > .25 else peuplier[:3]))
    span.finish()


arbres_ = Random(4)
for s in np.arange(1.5,CANAL.long-13.,1.3):
    x, d, _ = CANAL.at(s,DEMI+.62+arbres_.uniform(-.06,.06))
    if x > 23.8 or 8.4 < x < 13. or -13.6 < x < -9.4 or (x < -14. and d < 24. and arbres_.random() < .75):
        colonne_(x,d,plat(x,d)-.02,arbres_.uniform(1.75,2.35)*(1. if x > -9. else .88))
# Lime trees along the quay, with a gap for the bridge and the squares.
for s in np.arange(9.,CANAL.long-20.,1.25):
    x, d, _ = CANAL.at(s,-DEMI-1.28)
    if (9.2 < x < 21.) or (-.9 > x > -2.9) or (.6 < x < 5.2) or (x < -10. and d < 26. and arbres_.random() < .8):
        arbre(x,d,plat(x,d)+.01,arbres_.uniform(1.05,1.3),.95,arbres_.choice((tilleul,noyer,chene,erable)),14,8,.74)
for u in (-13.,-21.,-29.,-37.):                 # two rows on the parvis
    for v in (-25.5,25.5):
        x, d, _ = cath(u,v)
        if cote(x,d) > QUAI-.6:
            arbre(x,d,0.,arbres_.uniform(1.05,1.25),1.05,tilleul,14,8,.74)
for x,d in ((.95,-1.6),(-3.3,-.6),(6.2,-5.7),(9.,-6.6)):
    arbre(x,d,0.,arbres_.uniform(1.1,1.35),1.,arbres_.choice((erable,tilleul)),14,8,.74)
# Orchards between the vineyards and the canal.
for (x0,d0),(ex,ed),(fx,fd),n,m in (((3.2,-13.5),(1.15,-.08),(.15,1.05),6,3),((-12.9,-12.1),(1.1,.02),(-.1,1.05),6,4),((19.8,-15.6),(1.15,-.3),(.3,1.05),6,3)):
    for i in range(n):
        for j in range(m):
            x, d = x0+ex*i+fx*j+arbres_.uniform(-.12,.12), d0+ed*i+fd*j+arbres_.uniform(-.1,.1)
            if abs(ROUTE.pres(x,d)[1]) > 1.05 and hypot(x-.4,d+12.) > 1.5 and cote(x,d) < -DEMI-1.5 and d > pied(x)+.3:
                arbre(x,d,sol(x,d),arbres_.uniform(.8,1.05),1.35,arbres_.choice((pommier,pommier,prunier,erable)),11,7,.85)
for x,d,h,e,t in ((7.4,-20.9,1.5,1.1,tilleul),(6.7,-18.6,1.35,1.1,tilleul),(9.6,-21.2,1.3,1.,erable),(12.,-18.,1.7,1.1,noyer),(17.2,-22.,1.4,1.1,erable),
                  (3.2,-17.9,1.5,1.05,chene),(21.6,-23.2,1.8,1.1,noyer),(8.9,-26.6,1.5,1.05,tilleul),(16.8,-28.4,1.6,1.1,chene),(-2.6,-14.6,1.4,1.1,noyer)):
    arbre(x,d,sol(x,d),h,e,t,18,8,.8)
# A walnut beside the hut, single trees at the crossings and a beech wood on both sides.
arbre(6.95,-52.1,sol(6.95,-52.1),2.5,1.15,noyer,24,9,.9,1.25)
for x,d,h,e,t in ((-11.9,-46.7,2.1,1.1,erable),(15.4,-47.3,2.2,1.1,chene),(9.3,-31.6,1.5,1.,prunier),(-8.3,-31.5,1.6,1.05,tilleul),(-13.8,-60.9,2.1,1.1,noyer)):
    arbre(x,d,sol(x,d),h,e,t,18,8,.95)
BOIS = ((-19.4,-26.6,2.6,3.2,11),(20.6,-31.2,2.6,3.4,11))
for x0,d0,a,b,n in BOIS:
    for i in range(n):
        w, r = 2.4*i, sqrt((i+.4)/n)
        x, d = x0+a*r*cos(w), d0+b*r*sin(w)
        arbre(x,d,sol(x,d),arbres_.uniform(2.,2.7),1.05,arbres_.choice((hetre,hetre,erable,chene,noyer)),13,7,1.05)
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34

# --- The harvest ---------------------------------------------------------------------------

group('13  •  Vendange')
TENUES = 'c5483a','e9e0cc','4a7394','e0a84a','5f8563','8b5f86','d98a70','f2ede0','3f5670','b9c0a4'
gens = city_parts()


def personne(x, d, z, turn, h=.5, pose='debout', into=None):
    """Someone at work: bent over the vines, upright, walking, seated, or with a basket on the back."""
    q = Repere(into or gens,x,d,z,turn,h/1.75)
    r = hasard
    peau, tissu, jambes = r.choice(('e3ad86','c98d66','8a5a42','f0c4a2')), r.choice(TENUES), r.choice(('35507a','4a4038','5b5a48','2f3f54'))
    chapeau = r.choice(('e6cf96','e6cf96','c5483a','f2ede0','4a7394'))
    if pose == 'penché':
        for s in (-1,1):
            q.tube((s*.13,.12,0.),(s*.11,.1,.9),.09,jambes,.1,5)
            q.tube((s*.2,-.42,1.14),(s*.12,-.62,.66),.055,tissu,.045,4)
        q.tube((0.,.14,.92),(0.,-.46,1.2),.19,tissu,.2,7)
        q.tube((0.,-.5,1.2),(0.,-.7,1.26),.1,peau,.1,6)
        lathe(q,0.,-.66,[(1.3,.24),(1.34,.23),(1.36,.12),(1.46,.09)],chapeau,8)
        return
    pas = .15 if pose in ('marche','hotte') else .04
    if pose == 'assis':
        for s in (-1,1):
            q.tube((s*.11,.05,.5),(s*.11,-.4,.5),.085,jambes,n=5)
            q.tube((s*.11,-.4,.5),(s*.11,-.4,.02),.075,jambes,n=5)
        z0 = -.36
    else:
        for s in (-1,1):
            q.tube((s*.1,s*pas,0.),(s*.09,0.,.88),.075,jambes,.095,5)
        z0 = 0.
    q.vertical(0.,0.,.84+z0,1.44+z0,.17,tissu,.2,7)
    for s in (-1,1):
        q.tube((s*.23,0.,1.38+z0),(s*.25,-.1-s*pas,.94+z0),.06,tissu,.05,4)
    q.vertical(0.,0.,1.44+z0,1.7+z0,.09,peau,.11,7)
    lathe(q,0.,0.,[(1.63+z0,.24),(1.66+z0,.23),(1.68+z0,.13),(1.79+z0,.1)],chapeau,8)
    if pose == 'hotte':
        lathe(q,0.,.34,[(.86,.15),(1.5,.26)],'Osier',8)
        lathe(q,0.,.34,[(1.49,.23),(1.6,.1)],'Raisin',7)


def panier(x, d, z, r=.13, plein=True, into=None, blanc=False):
    b = into or gens
    lathe(b,x,d,[(z,.72*r),(z+1.15*r,r),(z+1.3*r,1.08*r)],'Osier',8)
    if plein:
        lathe(b,x,d,[(z+1.29*r,.95*r),(z+1.62*r,.45*r)],'Raisin blanc' if blanc else 'Raisin',7)


def au_rang(x, d):
    """The nearest stock of a row: its place, the way along the row and the way across."""
    return min(((px,pd,e,n) for l,e,n,_ in rangs for px,pd in l[1:-1]),key=lambda p: hypot(p[0]-x,p[1]-d))


au_travail = []
for x0,d0,n_ in ((-4.6,-58.4,8),(3.9,-59.6,6),(-7.4,-54.2,4),(1.4,-52.6,5),(-1.,-41.4,4),(7.2,-41.,5),(-8.8,-37.4,4),(4.2,-66.6,4),(12.4,-52.6,5),(-14.6,-52.,5),(-2.2,-29.4,3),(14.6,-39.4,4)):
    for i in range(n_):
        x, d, e, n = au_rang(x0+hasard.uniform(-1.7,1.7),d0+hasard.uniform(-1.5,1.5))
        c = hasard.choice((-1,1))
        x, d = x+.3*c*n[0], d+.3*c*n[1]
        if any(hypot(x-a,d-b) < .5 for a,b in au_travail):
            continue
        au_travail.append((x,d))
        pose = hasard.choice(('penché','penché','penché','debout','hotte'))
        personne(x,d,sol(x,d)+.01,atan2(-c*n[0],c*n[1]) if pose != 'hotte' else atan2(e[0],-e[1]),hasard.uniform(.46,.53),pose)
        if pose != 'hotte':
            panier(x+.3*e[0],d+.3*e[1],sol(x,d)+.01,hasard.uniform(.095,.115),hasard.random() < .8,blanc=i%3 == 0)


def charrette(x, d):
    """A white horse draws a flat cart of wicker baskets up the chalk track."""
    s, _ = PISTE.pres(x,d)
    x, d, t = PISTE.at(s,-.1)
    q = Repere(gens,x,d,sol(x,d)+.07,t,.31)
    for v in (-.86,.86):
        ring = [(.66*cos(i*tau/14),.66+.66*sin(i*tau/14)) for i in range(14)]
        for (a,b),(e,f) in zip(ring,ring[1:]+ring[:1]):
            q.tube((a,v,b),(e,v,f),.05,'Bardage',n=4)
        for i in range(4):
            a = i*pi/4+.2
            q.tube((.62*cos(a),v,.66+.62*sin(a)),(-.62*cos(a),v,.66-.62*sin(a)),.03,'Bois',n=4)
    q.tube((0.,-.95,.66),(0.,.95,.66),.06,'Fer',n=5)
    q.block(-.1,0.,.98,3.1,1.5,.12,'Bois')
    for v in (-.74,.74):
        q.block(-.1,v,1.2,3.1,.06,.34,'Bois')
        q.tube((1.4,v*.6,1.),(3.9,v*.55,1.14),.045,'Bois',n=4)
    for i in range(4):
        for v in (-.36,.36):
            u = -1.3+.74*i
            lathe(q,u,v,[(1.04,.25),(1.62,.34),(1.68,.36)],'Osier',9)
            lathe(q,u,v,[(1.67,.32),(1.84,.16)],'Raisin' if (i+(v > 0))%3 else 'Raisin blanc',8)
    x, d, t = PISTE.at(s+.98,-.1)
    c = Repere(gens,x,d,sol(x,d)+.07,t,.31)
    cheval(c)
    c.tube((.46,0.,1.12),(.44,0.,1.74),.3,'7a3b2c',.2,9)
    c.block(-.1,0.,1.56,.5,.5,.08,'c5483a')
    x, d, t = PISTE.at(s+1.35,.36)
    personne(x,d,sol(x,d)+.07,t+pi/2,.53,'marche')
    for o in (-1.02,1.02):                      # crates wait on the verge
        for i in range(4):
            x, d, t = PISTE.at(s-1.9-.34*i,o)
            r = Repere(gens,x,d,sol(x,d)+.02,t,.3)
            for j in range(1+(i%3)):
                r.block(0.,0.,.17+.36*j,.96,.62,.32,('c5483a','d8b24a','e9e0cc')[(i+j)%3])
                r.block(0.,0.,.345+.36*j,.84,.5,.05,'Raisin' if (i+j)%2 else 'Raisin blanc')


def enjambeur(x, d):
    """A straddle tractor rides over a row on four tall legs."""
    x, d, e, n = au_rang(x,d)
    q = Repere(gens,x,d,sol(x,d)+.01,atan2(e[1],e[0])+pi,.3)
    m, f = '2f6c9c', 'Fer'
    for u in (-1.05,1.05):
        for v in (-.95,.95):
            q.tube((u,v-.13,.44),(u,v+.13,.44),.44,f,n=12)
            q.tube((u,v-.15,.44),(u,v+.15,.44),.2,'e0a92e',n=8)
            q.block(u,v,1.3,.2,.2,1.5,m)
    for v in (-.95,.95):
        q.block(0.,v,2.05,2.7,.34,.3,m)
        q.block(.1,v*1.18,1.62,1.3,.3,.7,'e9e0cc')
    q.block(0.,0.,2.24,2.7,1.9,.16,m)
    q.block(-.75,0.,2.66,1.1,1.2,.7,'c5483a')
    q.block(.2,0.,2.5,.5,.5,.4,f)
    personne(*q.point(.2,0.,2.45),q_turn(q),.5,'assis')
    for u in (-.2,1.):
        for v in (-.8,.8):
            q.tube((u,v,2.3),(u,v,4.1),.04,f,n=4)
    q.block(.4,0.,4.14,1.6,1.9,.09,'e9e0cc')
    q.tube((-1.1,.4,3.),(-1.1,.4,3.7),.05,f,n=5)


def q_turn(q):
    """The turn of someone who looks along +u of a frame."""
    return atan2(q.s,q.c)+pi/2


def hutte(x, d):
    """A vine grower's hut of chalk stone, where the tools stay and the harvesters eat."""
    q = Repere(gens,x,d,sol(x,d),.16,.33)
    q.mur = 'Craie taillée'
    bloc(q,-1.8,1.8,0.,2.9,-.8,2.2,'Craie taillée')
    toiture(q,3.6,2.9,2.2,1.05,'Tuile brune',.24)
    vitre(q,-.6,0.,cintre(.95,1.8,6),'Bois')
    cadre(q,-.6,0.,cintre(.95,1.8,6),cintre(1.4,2.05,6),.12,'Pierre claire')
    croisee(q,.95,.9,.6,.7,'honey')
    q.block(1.25,1.4,4.2,.5,.5,.9,'Brique pâle')
    f = Repere(q,-1.8,1.45,0.,-pi/2)
    croisee(f,.2,.9,.6,.7,'cool')
    for i in range(3):                          # tools and a barrel by the wall
        q.tube((1.5+.12*i,-.3,0.),(1.52+.1*i,-.03,1.7),.03,'Bois gris',n=4)
    lathe(q,-1.62,-.45,[(0.,.27),(.42,.35),(.84,.27)],'Bois',10)
    for z in (.18,.64):
        lathe(q,-1.62,-.45,[(z,.335),(z+.06,.335)],'Fer',10)


def repas(x, d):
    """The harvesters' long table under the walnut."""
    q = Repere(gens,x,d,sol(x,d),.2,.31)
    q.block(0.,0.,.76,3.4,.86,.06,'Voile')
    for s in (-1,1):
        q.block(0.,s*.45,.62,3.4,.02,.26,'Voile')
        q.block(0.,s*.86,.44,3.3,.3,.06,'Bois')
        for u in (-1.4,1.4):
            q.block(u,s*.86,.2,.08,.24,.42,'Bois')
            q.block(u,s*.3,.37,.08,.08,.72,'Bois')
        for i in range(4):
            if (i+s)%5:
                personne(*q.point(-1.2+.8*i,s*.84,.02),.2+(pi if s < 0 else 0.),.5,'assis')
    for i in range(7):
        q.vertical(-1.4+.46*i,.12*(-1)**i,.79,1.02,.05,('2f4a35','e9d9a8')[i%3 == 0],.02,6)
        q.vertical(-1.2+.46*i,-.24*(-1)**i,.79,.85,.12,'Osier' if i%3 else 'c5483a',.13,7)


def guinguette():
    """Tables under bright parasols between the canal and the inn by the bridge."""
    for i,(x,d) in enumerate(((1.75,-11.5),(2.7,-11.9),(3.6,-11.5),(2.2,-12.7),(-1.1,-12.2))):
        q = Repere(gens,x,d,sol(x,d)-.02,.3*i,.24)
        q.vertical(0.,0.,0.,2.5,.05,'Menuiserie',n=5)
        q.vertical(0.,0.,.72,.8,.62,'Voile',n=10)
        bord = [(1.35*cos(j*tau/8),1.35*sin(j*tau/8),2.05) for j in range(8)]
        for j in range(8):
            q.face([bord[j],bord[(j+1)%8],(0.,0.,2.62)],('c5483a','f2ede0')[j%2] if i%2 else ('d9a43c','f2ede0')[j%2])
        for j in range(3):
            a = 2.1*j+i
            x_, d_, z_ = q.point(1.02*cos(a),1.02*sin(a))
            if (i+j)%4:
                personne(x_,d_,z_,.3*i+a-pi/2,.42,'assis')
            q.block(1.05*cos(a),1.05*sin(a),.24,.42,.42,.46,'Bois')


charrette(.3,-59.9)
guinguette()
enjambeur(-6.9,-56.4)
hutte(*HUTTE)
repas(*MOULE)
gens.draw('Vendange',0,0,0)
# Rose bushes stand at the heads of the rows beside the white track.
roses = Batch([foliage('Rosier '+h,h) for h in ('4f7038','6d8c46','d2405a','f0a3b0','ea6a55','f7e6d8')])
semis = Random(1902)
for l,e,n,b in rangs:
    for (x,d),s in ((l[0],-1),(l[-1],1)):
        if abs(PISTE.pres(x,d)[1]) > 2.1 and not (s < 0 and semis.random() < .16):
            continue
        p = xyz(x+.24*s*e[0],d+.24*s*e[1],sol(x,d)+.17)
        teinte = semis.choice((2,2,3,4,5))
        for j in range(9):
            a, t = 2.4*j, semis.uniform(-.5,1.)
            out = (xyz(cos(a),sin(a),0)*sqrt(1.05-t*t)+up*t).normalized()
            c = out.cross(up+xyz(.1,.2,0)).normalized()
            roses.face([p,p+out*.09-c*.05,p+out*.17,p+out*.09+c*.05],j%2)
            if j%2 == 0:
                q = p+out*.15+up*.03
                g = c.cross(out)
                roses.face([q-c*.04,q-g*.04,q+c*.04,q+g*.04],teinte)
                roses.face([q-out*.03-c*.04,q-out*.03+c*.04,q+out*.05+c*.02,q+out*.05-c*.02],teinte)
roses.flush('Terrace flowers')['breeze'] = .1

# --- People, cars and the tram -------------------------------------------------------------

group('14  •  Rues')
paths = [(*CANAL.at(canal_x(x),-DEMI-o)[:2],.03,n) for x,o,n in ((6.4,.7,2),(3.6,.8,3),(.6,.6,2),(-1.6,.8,2),(-6.6,.8,3),(-8.6,.7,2),(9.8,.7,2),(12.6,.8,2),(4.6,2.5,2),(2.4,2.5,3),(6.8,2.6,3))]
paths += [(*cath(u,v)[:2],.03,n) for u,v,n in ((-9.,3.,4),(-14.,-9.,3),(-30.,6.,3),(-22.,14.,2),(-12.,16.,3),(-34.,-10.,3),(-7.,-14.,2),(40.,-46.,3),(28.,-38.,2))]
paths += [(BIBLI[0]+dx,BIBLI[1]-dd,.02,n) for dx,dd,n in ((.2,1.1,3),(-.8,1.4,2),(.9,1.9,2))]
strollers('Passants',17,paths,TENUES,.2)
strollers('Promeneurs',29,[(*CANAL.at(canal_x(x),DEMI+1.+o)[:2],.01,n) for x,o,n in ((7.2,.1,2),(3.4,-.1,3),(-1.4,.1,2),(-8.8,.1,2),(11.6,0.,2),(-11.8,.1,3))]
          +[(-6.6,-11.4,-.02,3),(5.8,-11.7,-.02,2),(-8.9,-9.6,-.02,2)],TENUES,.24)
strollers('Villageois',23,[(x,d,sol(x,d)+.05,n) for x,d,n in ((7.7,-22.3,3),(8.9,-19.4,2),(6.3,-18.3,3),(12.9,-21.4,2),(16.4,-21.7,3),(10.9,-20.,2),(3.,-15.6,2),(-2.6,-12.9,2))],TENUES,.42)
for i,(x,sens,teinte) in enumerate(((8.4,1,'b63b32'),(5.2,-1,'e8e4da'),(3.3,1,'35587a'),(-2.4,-1,'3a3d42'),(-7.6,1,'e8e4da'),(11.8,-1,'6f8f7a'),(-11.4,-1,'b9a27a'),(17.,1,'35587a'))):
    x, d, t = CANAL.at(canal_x(x),-DEMI-2.05+.17*sens)
    saloon('Voiture',x,d,plat(x,d)-.004,.43,t+(pi if sens < 0 else 0.),teinte)
for x,d,t,teinte in ((14.3,-21.95,.05,'7a3b36'),(9.2,-23.6,1.75,'dfe3e0'),(1.6,-15.6,.45,'4a6f8c')):
    saloon('Voiture',x,d,sol(x,d)+.055,.92,t,teinte)


def tramway(x):
    """One of the trams with a glass nose, a different bright colour for each."""
    p = city_parts()
    s = canal_x(x)
    for i,l in ((0,5.6),(1,7.4),(2,5.),(3,7.4),(4,5.6)):
        x, d, t = CANAL.at(s+(i-2)*.7,-DEMI-1.88)
        q = Repere(p,x,d,plat(x,d),t,M)
        q.block(0.,0.,.62,l+.8,2.3,.6,'Fer')
        q.block(0.,0.,1.9,l+.7,2.4,2.,'c94f6d')
        q.block(0.,0.,3.05,l+.5,2.2,.36,'Écume')
        for e in (-1,1):
            f = Repere(q,0.,e*1.2,0.,0. if e < 0 else pi)
            vitre(f,0.,1.6,[(-l/2,0.),(l/2,0.),(l/2,1.1),(-l/2,1.1)],'honey')
        if i in (0,4):
            e = -1 if i == 0 else 1
            f = Repere(q,e*(l/2+.35),0.,0.,e*pi/2)
            vitre(f,0.,1.1,[(-1.,0.),(1.,0.),(.8,1.7),(-.8,1.7)],'smoke')
    p.draw('Tramway',0,0,0)


tramway(6.7)

# --- Light ---------------------------------------------------------------------------------

group('15  •  Lumière')
postes = city_parts()


def lanterne(x, d, z=0., h=.62, power=0.):
    """A cast-iron lantern. Only some carry a real light."""
    lathe(postes,x,d,[(z-.02,.05*h),(z+.12*h,.036*h),(z+.2*h,.019*h),(z+.78*h,.014*h),(z+.8*h,.045*h)],'Fer',6)
    lathe(postes,x,d,[(z+.8*h,.045*h),(z+.92*h,.075*h)],'opal',6)
    lathe(postes,x,d,[(z+.905*h,.09*h),(z+.97*h,.04*h),(z+h,.01*h)],'Fer',6)
    if power:
        lamp('Lanterne',xyz(x,d,z+.88*h),power,.1*h,'ffc27c')


def projecteur(p, q, power, size, tint='ffca8a'):
    """A floodlight from p towards q that burns from dusk to dawn."""
    ob = lamp('Projecteur',xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(night=1.,dusk=.85,evening=.14,dawn=.4,day=.01)[phase],frame)


for i,x in enumerate((13.4,11.2,9.,6.8,4.6,2.4,.2,-2.2,-6.4,-8.4,-10.4,-12.4)):
    x, d, _ = CANAL.at(canal_x(x),-DEMI-.42)
    lanterne(x,d,.03,.62,7. if i%2 == 0 else 0.)
for i,(s,o) in enumerate(((3.4,.85),(6.8,-.85),(10.2,.85),(13.4,-.85),(17.,.85),(21.2,-.85))):
    x, d, _ = ROUTE.at(s,o)
    lanterne(x,d,sol(x,d),.95,13. if i%2 == 0 else 0.)
for i,(s,o) in enumerate(((3.6,-.8),(8.4,.8),(13.,-.8))):
    x, d, _ = RUE.at(s,o)
    lanterne(x,d,sol(x,d),.95,13.)
for i,(u,v) in enumerate(((-10.,-21.),(-10.,21.),(-32.,-19.),(-32.,19.),(-4.,-31.),(44.,-41.),(76.,-54.),(90.,-70.))):
    x, d, _ = cath(u,v)
    lanterne(x,d,0.,.62,8. if i%2 == 0 else 0.)
# The west front, the long south flank, the choir and the spire.
for u,v,w,a,b,c,puissance,size in ((-30.,-15.,2.,0.,-15.,34.,150.,1.3),(-30.,17.,2.,0.,13.,34.,130.,1.3),(-14.,0.,1.,0.,0.,24.,34.,.8),
                                   (16.,-52.,3.,10.,-24.,52.,70.,1.),(34.,-52.,3.,32.,-15.,26.,62.,1.2),(58.,-52.,3.,56.,-15.,26.,62.,1.2),(82.,-50.,3.,80.,-15.,26.,46.,1.),
                                   (99.,-56.,2.,99.,-30.,34.,70.,1.),(130.,-54.,4.,126.,-22.,26.,60.,1.1),(152.,-34.,4.,138.,-12.,24.,44.,1.),
                                   (-46.,-24.,26.,2.,-16.,66.,150.,1.2),(-46.,26.,26.,2.,14.,66.,130.,1.2),(4.,-62.,30.,8.,-25.,64.,80.,1.),
                                   (107.,-11.,54.,123.8,0.,72.,30.,.5)):
    projecteur(cath(u,v,w),cath(a,b,c),puissance,size)


def remi(u, v, w=0.):
    return RX+M*(cos(RPHI)*u*.84-sin(RPHI)*v), RD+M*(sin(RPHI)*u*.84+cos(RPHI)*v), M*w


for a,b,puissance in (((-20.,-7.,2.),(0.,-2.,24.),52.),((22.,-40.,2.),(24.,-14.,16.),44.),((54.,-42.,2.),(54.,-14.,16.),44.),((80.,-48.,2.),(80.,-28.,20.),36.),((108.,-42.,2.),(106.,-14.,16.),32.)):
    projecteur(remi(*a),remi(*b),puissance,.9,'ffd6a0')
projecteur((MX-1.2,MD-2.1,sol(MX-1.2,MD-2.1)+.35),(MX,MD,sol(MX,MD)+2.3),26.,.4)
projecteur((MX+1.9,MD-1.5,sol(MX+1.9,MD-1.5)+.35),(MX,MD,sol(MX,MD)+2.),14.,.4)
projecteur((BIBLI[0],BIBLI[1]-1.9,.2),(BIBLI[0],BIBLI[1],1.),12.,.5)
projecteur((DOMAINE[0]-2.6,DOMAINE[1]-3.6,.3),(DOMAINE[0]-1.4,DOMAINE[1]-.6,1.2),30.,.8)
projecteur((DOMAINE[0]+2.2,DOMAINE[1]-3.6,.3),(DOMAINE[0]+1.8,DOMAINE[1]-.6,1.2),26.,.8)
projecteur((CLOTILDE[0]+.6,CLOTILDE[1]-3.4,.3),(CLOTILDE[0],CLOTILDE[1],2.4),44.,.8)
projecteur((COMEDIE[0]+1.4,COMEDIE[1]-2.6,.2),(COMEDIE[0],COMEDIE[1]+.6,1.2),18.,.7)
x, d = MOULE
lamp('Table',xyz(x-.1,d,sol(x,d)+.75),7.,.1,'ffb866')
lanterne(HUTTE[0]+.85,HUTTE[1]-.35,sol(*HUTTE),.8,9.)
postes.draw('Lanternes',0,0,0)

# --- Horizon -------------------------------------------------------------------------------

group('16  •  Plaine de Champagne')
HORIZON = .4075
plaine = bd.plain('Champagne',51,near=104.,far=172.,level=ville.base(104.)-.05,top=HORIZON,haze=(.16,.38),paint=60.,cell=(13.,7.),
                  woods=.05,villages=.06,leafy=.45,crops=('c4b06c','8fa254','dcc68a','b0926e','cdb97e','7f9a4e'))
bd.hills('Massif de Saint-Thierry',[(-40,.5),(-30,.8),(-24,1.05),(-19,1.3),(-15.4,1.18),(-12.4,1.4),(-9.4,1.22),(-6.6,.8),(-4.,.42),(-1.6,.16),(2.,.08),(40.,.05)],
                   d=184.,foot=HORIZON-.0004,haze=.3,seed=5,detail=.5,canopy=.05,mist=.08,lights=26,woods=('566a48','8f8f4e'))
bd.hills('Mont de Brimont',[(-40,.05),(-2.,.1),(1.4,.26),(3.8,.52),(6.2,.6),(8.4,.4),(10.6,.24),(40,.2)],
         d=196.,foot=HORIZON-.0007,haze=.42,seed=8,detail=.4,canopy=.04)
bd.hills('Mont de Berru',[(-40,.05),(8.4,.08),(10.6,.34),(12.8,.9),(15.,1.5),(17.4,1.85),(20.,1.72),(23.,1.3),(27,.9),(32,.7),(40,.5)],
                 d=178.,foot=HORIZON-.0002,haze=.26,seed=12,detail=.5,canopy=.05,mist=.08,lights=22,woods=('5a6e46','9a9150'))
for i,(u,top,h) in enumerate(((9.6,.4135,2.3),(8.3,.4125,2.1),(6.9,.4135,2.2),(5.6,.4122,2.),(-8.6,.4135,2.),(-9.8,.4142,2.1),(12.2,.414,2.3),(-13.4,.4142,2.2))):
    x, d = plaine.spot(u,top)
    bd.put(bd.turbine(h/ville.lens.scale(d)**.5,angle=.3+.7*i),f'Éolienne {i+1}',x,d,plaine.ground(x,d),.2,haze=.3,paint=True)


def silo(n, h, r):
    """Grain silos beside a port or a railway: a row of concrete tubes with a gallery on top."""
    b = city_parts()
    for i in range(n):
        for v in (0.,1.9*r):
            lathe(b,(i-(n-1)/2)*1.95*r,v,[(0.,r),(h,r)],'cdc3b2',10)
    b.block(0.,.95*r,h+.12*h,n*1.95*r,2.4*r,.24*h,'c2b8a7')
    b.block(-(n/2-.4)*1.95*r,.95*r,.72*h,1.7*r,2.6*r,1.44*h,'b9ae9d')
    return b


for u,top,n,h,r in ((-9.9,.4395,5,1.5,.22),(13.4,.4185,4,1.3,.22)):
    champ = ville if top > .43 else plaine
    x, d = champ.spot(u,top)
    bd.put(silo(n,h,r),'Silo à grain',x,d,champ.ground(x,d),.35,haze=champ.air(d),paint=True)
