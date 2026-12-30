"""Charleroi. The Art Deco town hall and its belfry on the hill, above the Sambre and the lower town.

The camera hangs over the tracks of Charleroi-Central and looks along bearing 20 degrees, a little east of due north. The streets
are drawn on the true compass grid, so east points up to the right and the evening sun stands on the left. We see the southern and
western sides of everything: the flank of the town hall (its front faces the square, to the east) and the station from its platforms.
Drawn closer together than they stand: river, hill and station, the blue police tower on the right and the spoil heap of Les Piges on
the left. The blast furnace, the steelworks, the winding tower and the cooling tower lie due west and have moved in to the left horizon.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 14., 220., 3.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,460.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

plots, lens = Plots(), bd.Lens()
tirage = Random(6000)

for name,tone,shade in (
        ('Enduit blanc','f3ecdf','d8ccb8'), ('Enduit crème','ecdcb9','cdb68a'), ('Enduit gris','cdc9c0','aaa498'), ('Enduit saumon','e0ab8b','bd8464'),
        ('Enduit bleu','b4c7cf','8ea5b0'), ('Enduit ocre','d8a869','b5854a'), ('Pierre blanche','efe6d3','d2c4aa'), ('Béton','c5c0b5','a39d92'),
        ('Pavé','a0968b','7d746b'), ('Dalles','c2b7a7','a0958a'), ('Dalles claires','d8d0c2','bbb1a2'), ('Asphalte','6f6d73','58565c'),
        ('Ballast','8d8279','6d635c'), ('Pelouse','7f9a50','5a7638'), ('Talus','728c4b','516a37'), ('Toit plat','8f8b88','716d6b'), ('Gravillon','b9b0a3','978e82')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Brique rouge','ab5843','84402f'), ('Brique brune','8c5241','693a2d'), ('Brique orangée','c0714d','985238'),
                        ('Brique sombre','78453a','573027'), ('Brique jaune','d3b380','b08f5c')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.9,3.1,3.6),.01)),course=.05)
for name,tone,shade in (('Pierre bleue','8d949b','6d747c'), ('Pierre bleue claire','a9afb3','878e94'), ('Pierre de taille','ece1cb','cfc0a4')):
    city_bond(surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.013)),True)
for name,tone,shade in (('Ardoise','616a76','454d58'), ('Ardoise bleue','6b7887','4c5866'), ('Ardoise sombre','4f5762','383f49')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.4,1.6,2.3),.014)),course=.08)
tuiles = [city_pantiles(*row,rib=.12) for row in (('Tuile rouge','b3573d','7d3627'), ('Tuile brune','8a4f3e','603227'), ('Tuile orange','c4704b','904a31'))]
ardoises = ['Ardoise','Ardoise bleue','Ardoise sombre']
city_bond(surface('Brique bleue','2c4a86',.22,.12,('1f3568',(1.7,1.9,3.1),.006)),course=.07)
surface('Cuivre vert','6fb3a4',.5,.2,('4b8a80',(3.1,3.3,1.4),.012))
surface('Bronze patiné','6d6a55',.48,.35,('524d3f',(2.6,2.8,1.4),.01))
surface('Bronze sombre','5b4a35',.38,.55,('3f3324',(5.,5.,5.),.01))
surface('Or','edbd5a',.3,.65)
surface('Fer','32383d',.45,.35)
surface('Acier','aab4b8',.4,.35,('8e999e',(2.2,2.4,.9),.006))
surface('Zinc','9aa5ae',.42,.4,('7d8891',(1.2,1.3,1.1),.006))
surface('Bois','845a3c',.6,texture=('593a26',(4.,4.,.6),.012))
surface('Toile','fbf3e0',.7)
surface('Cadran','fff3d2',.35,glow=1.7)
surface('Lanterne','ffe3ab',.3,glow=5.2)
for name,tone,shade,chaud,fort in (('Vitre chaude','6c8088','44575f','ffa047',1.15), ('Vitre claire','84979c','57696f','ffbb68',1.8),
                                   ('Vitre mate','5d6f78','3a4b54','ff9440',.55), ('Verrière','8fb0b8','6a8c96','ffb866',.62)):
    # Cool by day, with the light of the rooms after dark
    verre = surface(name,tone,.16,.3,(shade,(4.8,4.8,1.2),.001)).node_tree.nodes['Principled BSDF']
    verre.inputs['Emission Color'].default_value = color(chaud)
    for frame,phase in moments:
        key(verre.inputs['Emission Strength'],'default_value',fort*dict(night=1.15,dusk=1.1,evening=.6,dawn=.7,day=.03)[phase],frame)
vitres = ('cool','cool','smoke','cool','Vitre mate','smoke','cool','Vitre chaude','cool','smoke','Vitre claire','cool')
briques = ('Brique rouge','Brique brune','Brique orangée','Brique sombre','Brique jaune')
murs = ('Brique rouge','Brique brune','Enduit blanc','Brique orangée','Brique rouge','Enduit crème','Brique sombre','Brique jaune','Enduit gris',
        'Brique orangée','Enduit saumon','Brique rouge','Enduit blanc','Brique brune','Enduit bleu')


class Repere(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Repere) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def doux(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


# --- The lie of the land ------------------------------------------------------------------
EST = radians(20.)                       # east, measured from the picture's right
EAU, BAS, QUAI = -4.2, -3.8, -3.3      # water, lower promenade, lower town


def nord(x, o=0.):
    """The northern bank, a depth over x, or a line o metres beyond it."""
    return -17.6+.33*x+.003*x*x+o


def sud(x, o=0.):
    """The southern bank, or a line o metres nearer to us."""
    return -29.2+.33*x+.002*x*x-o


PIED, BORD = 8.5, 16.6                    # foot and edge of the hill, measured from the northern bank


def sol(x, d):
    """Height of the ground on the northern side."""
    return QUAI*(1-doux((d-nord(x,PIED))/(BORD-PIED))) if d < 20. else town.ground(x,d)


town = bd.City('Charleroi',611,near=20.,far=104.,top=.42,level=0.,turn=EST,shrink=.4,cell=(8.4,6.8),storey=.54,pitch=.37,haze=(.03,.43),paint=64.,start=-2.)
HDV = (-2.9,6.6)                         # middle of the town hall


def grille(e, n):
    """The place e metres east and n metres north of the middle of the town hall."""
    return HDV[0]+cos(EST)*e-sin(EST)*n, HDV[1]+sin(EST)*e+cos(EST)*n


def nappe(name, xs, near, far, haut, m, steps):
    """A floor between two lines, each a depth over x."""
    n = len(xs)
    vs = [(x,near(x)+(far(x)-near(x))*t/steps) for t in range(steps+1) for x in xs]
    mesh(name,[xyz(x,d,haut(x,d)) for x,d in vs],[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(steps) for i in range(n-1)],m,True)


def paroi(p, xs, ligne, z0, z1, m, dos=False):
    """A wall along a line. It looks towards the viewer unless dos is set."""
    for a,b in zip(xs,xs[1:]):
        v = [(a,ligne(a),z0),(b,ligne(b),z0),(b,ligne(b),z1),(a,ligne(a),z1)]
        p.face(v[::-1] if dos else v,m)


def couronnement(p, xs, ligne, z, w=.32, m='Pierre bleue claire'):
    """Coping stones along a quay."""
    for a,b in zip(xs,xs[1:]):
        (e,f), (g,h) = (ligne(a),ligne(b)), (ligne(a)+w,ligne(b)+w)
        for v in ([(a,e,z),(b,f,z),(b,h,z),(a,g,z)],[(a,e,z-.12),(b,f,z-.12),(b,f,z),(a,e,z)],[(b,h,z-.12),(a,g,z-.12),(a,g,z),(b,h,z)]):
            p.face(v,m)


class Voie:
    """A polyline by arc length with rounded corners. Offsets u are metres to its right."""
    def __init__(self, points, rond=3):
        for _ in range(rond):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]])
        self.p, self.s = [points[0]], [0.]
        for q in points[1:]:
            n = hypot(q[0]-self.p[-1][0],q[1]-self.p[-1][1])
            if n > 1e-4:
                self.p.append(q)
                self.s.append(self.s[-1]+n)
        self.long = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(sum(t <= s for t in self.s)-1,0),len(self.p)-2)
        def cap(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = cap(i)+(cap(i+1)-cap(i))*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h


def ruban(p, voie, s0, s1, coupe, m, haut, pas=.7):
    """A strip along a line. coupe lists (offset, height) from left to right."""
    n = max(1,round((s1-s0)/pas))
    rows = [[(*voie.at(s,u)[:2],haut(*voie.at(s,u)[:2])+z) for u,z in coupe] for s in (s0+(s1-s0)*i/n for i in range(n+1))]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(coupe)-1):
            p.face([a[k],a[k+1],b[k+1],b[k]],m)


plat = lambda x,d: QUAI


def rue(p, voie, s0, s1, demi, trottoir, haut=plat, axe=True, m='Asphalte'):
    """A street with kerbs and pavements."""
    ruban(p,voie,s0,s1,[(-demi,.03),(0.,.03),(demi,.03)],m,haut)
    for coupe,f in (([(demi,.02),(demi,.08)],'Pierre bleue claire'),([(demi,.08),(demi+trottoir,.08)],'Dalles'),([(demi+trottoir,.08),(demi+trottoir,-.06)],'Pierre bleue claire')):
        ruban(p,voie,s0,s1,coupe,f,haut)
        ruban(p,voie,s0,s1,[(-u,z) for u,z in coupe[::-1]],f,haut)
    if axe:
        for i in range(int((s1-s0)/1.5)):
            ruban(p,voie,s0+1.5*i+.2,s0+1.5*i+.9,[(-.014,.038),(.014,.038)],'e9e4d8',haut)


def libre(voie, w, s0=0., s1=None):
    """Keep a street clear of houses and trees."""
    s1 = s1 or voie.long
    n = max(1,round((s1-s0)/1.6))
    for i in range(n):
        x, d, h = voie.at(s0+(s1-s0)*(i+.5)/n)
        plots.reserve(x,d,(s1-s0)/n+.2,w,h,fixed=True)
        if d > town.start:
            town.reserve(x,d,(s1-s0)/n+.2,w,h)


group('10  •  La Sambre et la colline')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .026
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2a4a4c'), color('5d8480')


def onde(x, d):
    t = sin(.7*x+.5*d)+.5*sin(.3*x-1.1*d)
    return EAU+.014*cos(1.5*x-.7*d+t)+.007*sin(3.7*x+1.3*d+.6*t)+.004*sin(2.3*x-6.2*d)


PROM = 1.25                              # width of the lower promenade
nappe('Sambre',[-60.+.34*i for i in range(354)],lambda x: sud(x)-.3,lambda x: nord(x)+.2,onde,'Fjord',34)
gros = [-60.+1.*i for i in range(121)]
nappe('Road bed',gros,lambda x: -96.,sud,lambda x,d: QUAI,'Pavé',24)
nappe('Bank',gros,lambda x: nord(x)-.02,lambda x: nord(x,PROM+.1),lambda x,d: BAS,'Dalles',2)
nappe('Road bed',gros,lambda x: nord(x,PROM),lambda x: nord(x,PIED),lambda x,d: QUAI,'Pavé',5)
nappe('Castle hill',gros,lambda x: nord(x,PIED),lambda x: nord(x,BORD),lambda x,d: sol(x,d),'Talus',14)
nappe('Road bed',gros,lambda x: nord(x,BORD),lambda x: max(nord(x,BORD)+1.,20.),lambda x,d: -.03,'Pavé',14)
p = city_parts()
paroi(p,gros,sud,EAU-.4,QUAI,'Pierre bleue',True)
paroi(p,gros,nord,EAU-.4,BAS,'Pierre bleue')
paroi(p,gros,lambda x: nord(x,PROM),BAS-.05,QUAI,'Pierre bleue')
couronnement(p,gros,lambda x: nord(x)-.05,BAS+.06)
couronnement(p,gros,lambda x: nord(x,PROM)-.05,QUAI+.07)
couronnement(p,gros,lambda x: sud(x)-.28,QUAI+.07)
p.draw('Murs de quai',0,0,0)


group('11  •  Hôtel de ville et beffroi')
def panneau(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def faces(turn):
    """How far each of the four sides of a block looks towards the viewer: front, right, back, left."""
    return cos(turn), -sin(turn), -cos(turn), sin(turn)


def cadran(f, y, z, r):
    """A clock face in a stone square, with gilded hands."""
    f.block(0,y,z,2.5*r,.07,2.5*r,'Pierre blanche')
    disque = [(r*cos(tau*i/20),y-.05,z+r*sin(tau*i/20)) for i in range(20)]
    f.face(disque,'Cadran')
    for i in range(12):
        a = tau*i/12
        c, s = cos(a), sin(a)
        f.face([(.72*r*c-.05*r*s,y-.06,z+.72*r*s+.05*r*c),(.72*r*c+.05*r*s,y-.06,z+.72*r*s-.05*r*c),
                (.93*r*c+.05*r*s,y-.06,z+.93*r*s-.05*r*c),(.93*r*c-.05*r*s,y-.06,z+.93*r*s+.05*r*c)],'Fer')
    for a,l in ((2.35,.52),(1.05,.8)):
        c, s = cos(a), sin(a)
        f.face([(-.06*r*s,y-.07,z+.06*r*c),(.06*r*s,y-.07,z-.06*r*c),(l*r*c+.03*r*s,y-.07,z+l*r*s-.03*r*c),(l*r*c-.03*r*s,y-.07,z+l*r*s+.03*r*c)],'Fer')


def beffroi(p, x, d, z, turn):
    """The 70 m belfry: a brick shaft between corners of white stone, clock, bell chamber and a stepped copper cap."""
    q = Repere(p,x,d,z,turn)
    def corps(z0, z1, w, m):
        q.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
    corps(-.3,.62,1.92,'Pierre bleue')
    corps(.62,.7,1.98,'Pierre bleue claire')
    corps(.7,6.3,1.58,'Brique orangée')
    for a in (-1,1):
        for b in (-1,1):
            q.block(.69*a,.69*b,3.5,.34,.34,5.6,'Pierre de taille')
    corps(6.3,6.42,1.86,'Pierre blanche')
    corps(6.42,7.36,1.62,'Pierre de taille')
    corps(7.36,7.44,1.78,'Pierre blanche')
    corps(7.44,7.52,1.9,'Pierre blanche')
    corps(7.52,8.66,1.2,'Fer')
    for a in (-1,1):
        for b in (-1,1):
            q.block(.6*a,.6*b,8.09,.3,.3,1.14,'Pierre de taille')
            q.block(.68*a,.68*b,9.02,.2,.2,.42,'Pierre de taille')
            lathe(q,.68*a,.68*b,[(9.23,.13),(9.42,.05),(9.5,.01)],'Cuivre vert',8)
    corps(8.66,8.74,1.6,'Pierre blanche')
    corps(8.74,8.83,1.72,'Pierre blanche')
    corps(8.83,9.28,1.02,'Pierre de taille')
    for k in range(4):
        f = Repere(q,0,0,0,k*pi/2)
        if faces(turn)[k] < .05:
            continue
        for u in (-.29,0.,.29):
            # Three narrow strips of windows run up the whole shaft
            panneau(f,u,-.8,1.05,.2,4.95,'Pierre blanche')
            for j in range(9):
                panneau(f,u,-.812,1.12+.55*j,.13,.44,'cool' if (j+k)%3 else 'Vitre claire')
        for u in (-.145,.145):
            f.block(u,-.8,3.5,.07,.1,5.1,'Brique orangée')
        cadran(f,-.82,6.89,.33)
        for u in (-.3,0.,.3):
            f.block(u-.15,-.6,8.09,.1,.24,1.14,'Pierre de taille')
            for j in range(6):
                f.block(u,-.61,7.68+.15*j,.2,.05,.05,'Bronze patiné')
        f.block(.45,-.6,8.09,.1,.24,1.14,'Pierre de taille')
        arch(f,0,-.522,8.86,.26,.34,.13,'Vitre chaude',6)
        for u in (-.33,.33):
            f.block(u,-.53,9.05,.1,.06,.44,'Pierre blanche')
        for i in range(7):
            f.block((i-3)*.17,-.8,8.94,.05,.05,.2,'Pierre blanche')
        f.block(0,-.8,9.06,1.2,.07,.045,'Pierre blanche')
    for z0,z1,a,b in ((9.28,9.4,1.16,1.12),(9.4,9.66,1.0,.86),(9.66,9.9,.74,.6),(9.9,10.1,.48,.36)):
        rings(q,[[(u*w/2,v*w/2,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,w in ((z0,a),(z1,b))],'Cuivre vert')
    lathe(q,0,0,[(10.1,.17),(10.32,.15),(10.4,.05),(10.5,.028),(10.95,.008)],'Or',8)


def hotel_de_ville(p, x, d, z, turn, c=6.8):
    """A square block of brick and white stone below three receding attics with bronze roofs."""
    q, m = Repere(p,x,d,z,turn), c/2
    def corps(z0, z1, r, finish):
        q.block(0,0,(z0+z1)/2,c-2*r,c-2*r,z1-z0,finish)
    corps(-.3,.85,0.,'Pierre bleue claire')
    corps(.85,.93,-.05,'Pierre blanche')
    corps(.93,2.85,.06,'Brique orangée')
    corps(2.85,2.98,-.045,'Pierre blanche')
    corps(2.98,3.1,-.14,'Pierre blanche')
    for z0,z1,r in ((3.1,3.62,.36),(3.62,4.1,.98),(4.1,4.52,1.62)):
        corps(z0,z1,r,'Brique orangée' if r < 1.5 else 'Pierre de taille')
        corps(z1,z1+.07,r-.07,'Pierre blanche')
        rings(q,[[(u*(m-e),v*(m-e),h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,e in ((z1+.07,r-.02),(z1+.19,r+.5))],'Bronze patiné')
    rings(q,[[(u*e,v*e,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,e in ((4.66,1.62),(5.05,.5))],'Bronze patiné')
    for k in range(4):
        f = Repere(q,0,0,0,k*pi/2)
        if faces(turn)[k] < .05:
            continue
        n = 12
        t = (c-.5)/n
        tour = lambda u: k == 0 and u < -1.7 or k == 3 and u > 1.7          # the belfry stands here
        for i in range(n):
            u = (i+.5)*t-(c-.5)/2
            if tour(u):
                continue
            panneau(f,u,-m-.012,.3,.3,.42,tirage.choice(vitres))
            panneau(f,u,-m+.048,1.02,.34,1.76,'Pierre blanche')
            for w,h in ((1.08,.66),(1.86,.84)):
                panneau(f,u,-m+.036,w,.24,h,tirage.choice(('cool','smoke','Vitre mate','cool','smoke','Vitre chaude')))
                for j in range(1,4):
                    panneau(f,u,-m+.03,w+h*j/4,.24,.018,'Bronze patiné')
            for e in (-.04,.04):
                panneau(f,u+e,-m+.028,1.08,.014,1.62,'Bronze patiné')
            panneau(f,u,-m+.026,1.74,.26,.12,'Bronze patiné')
        for i in range(n+1):
            if not tour(i*t-(c-.5)/2):
                f.block(i*t-(c-.5)/2,-m+.05,1.89,.14,.12,1.92,'Pierre de taille')
        for r,z0,h,n in ((.36,3.18,.32,14),(.98,3.72,.26,10),(1.62,4.18,.24,7)):
            l = c-2*r-.4
            for i in range(n):
                panneau(f,((i+.5)/n-.5)*l,-m+r-.012,z0,.42*l/n,h,tirage.choice(('cool','Vitre chaude','smoke','cool')))


group('12  •  Les monuments de la ville haute')
p = city_parts()
hotel_de_ville(p,*HDV,0.,EST)
beffroi(p,*grille(-2.62,-2.62),0.,EST)
p.draw('Hôtel de ville',0,0,0)
town.reserve(*HDV,7.6,7.6,EST)
plots.reserve(*HDV,7.4,7.4,EST,fixed=True)


def terrasse(p):
    """Paving, parterres and a balustrade south of the town hall, and the fountain on Place Charles II."""
    def dalle(e0, e1, n0, n1, z, m):
        p.face([(*grille(e,n),z) for e,n in ((e0,n0),(e1,n0),(e1,n1),(e0,n1))],m)
    dalle(-6.6,3.7,-8.1,-3.3,.065,'Dalles claires')
    dalle(3.7,5.9,-6.3,5.,.06,'Dalles')
    dalle(5.9,14.6,-5.8,1.6,.055,'Dalles')
    q = Repere(p,*HDV,0.,EST)
    for e0,e1 in ((-6.2,-3.9),(-1.4,.7),(1.3,3.3)):
        q.block((e0+e1)/2,-6.35,.07,e1-e0+.16,2.3,.14,'Pierre blanche')
        q.block((e0+e1)/2,-6.35,.08,e1-e0,2.14,.15,'Pelouse')
    q.block(-1.45,-8.12,-.5,10.4,.2,1.2,'Pierre bleue claire')
    q.block(-1.45,-8.12,.42,10.4,.17,.06,'Pierre blanche')
    for i in range(53):
        q.block(-6.6+.198*i,-8.12,.25,.07,.09,.3,'Pierre blanche')
    for i in range(7):
        q.block(-6.65+1.733*i,-8.12,.27,.26,.26,.42,'Pierre blanche')
    f = Repere(p,*grille(4.75,-3.2),.05)
    lathe(f,0,0,[(0,.82),(.17,.82),(.17,.7),(.1,.7)],'Pierre bleue claire',20)
    lathe(f,0,0,[(.1,.7),(.12,.69)],'Verrière',20)
    lathe(f,0,0,[(.1,.14),(.42,.1),(.46,.36),(.5,.38),(.5,.06),(.72,.05),(.76,.16),(.79,.16)],'Pierre blanche',12)


def saint_christophe(p, x, d, z, turn):
    """The church on the square: a baroque front, a nave and the great copper dome of 1957."""
    q = Repere(p,x,d,z,turn)
    q.block(1.95,0,1.,3.5,2.5,2.4,'Brique orangée')
    q.block(1.95,0,.12,3.56,2.58,.34,'Pierre bleue claire')
    q.block(1.95,0,2.2,3.6,2.66,.1,'Pierre blanche')
    rings(q,[[(2.05+u*1.75,v*w,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,w in ((2.25,1.4),(3.1,.02))],'Ardoise')
    for i in range(5):
        q.block(.5+.74*i,-1.25,1.2,.13,.14,2.,'Pierre blanche')
        if i < 4:
            arch(q,.87+.74*i,-1.262,.62,.38,1.24,.19,'Pierre blanche',8)
            arch(q,.87+.74*i,-1.274,.68,.26,1.12,.13,('Vitre mate','smoke','Vitre chaude','smoke')[i],8)
    # The front of pale stone looks west over the square
    f = Repere(q,0,0,0,-pi/2)
    polygon(f,[(-1.45,-.2),(1.45,-.2),(1.45,2.3),(1.2,2.36),(1.02,2.62),(.94,3.02),(.62,3.3),(.3,3.62),(0,3.7),(-.3,3.62),(-.62,3.3),(-.94,3.02),(-1.02,2.62),(-1.2,2.36),(-1.45,2.3)],0.,.26,'Pierre de taille')
    for z0 in (.1,1.3,2.26):
        f.block(0,-.02,z0,2.98,.14,.09,'Pierre blanche')
    for u in (-1.3,-.62,.62,1.3):
        f.block(u,-.03,1.2,.17,.1,2.2,'Pierre blanche')
    arch(f,0,-.02,0.,.86,1.16,.4,'Pierre bleue claire',10)
    arch(f,0,-.035,0.,.6,.98,.3,'6b3a2c',10)
    arch(f,0,-.02,1.5,.52,.68,.26,'smoke',10)
    for u in (-.96,.96):
        arch(f,u,-.02,.5,.3,.62,.15,'smoke',8)
        arch(f,u,-.02,1.5,.3,.58,.15,'smoke',8)
    archivolt(f,0,-.03,2.66,.27,.27,.07,.06,'Pierre blanche',18,0,2*pi)
    # Bell turret
    q.block(1.2,.85,2.1,.86,.86,3.9,'Brique orangée')
    q.block(1.2,.85,4.08,1.,1.,.1,'Pierre blanche')
    for k in (0,3):
        g = Repere(q,1.2,.85,0,k*pi/2)
        arch(g,0,-.442,3.24,.34,.66,.17,'Pierre blanche',8)
        arch(g,0,-.454,3.28,.22,.56,.11,'Fer',8)
    lathe(q,1.2,.85,[(4.13,.6),(4.2,.6),(4.45,.48),(4.7,.2),(4.8,.24),(5.,.2),(5.2,.03),(5.6,.01)],'Cuivre vert',8,pi/8)
    # Rotunda, drum, dome and lantern
    c, r = 5.05, 1.62
    lathe(q,c,0,[(-.2,r+.05),(.3,r+.05),(.3,r),(2.62,r)],'Brique orangée',32)
    lathe(q,c,0,[(2.62,r+.1),(2.74,r+.1),(2.74,r+.2),(2.84,r+.2),(2.84,r-.12)],'Pierre blanche',32)
    lathe(q,c,0,[(2.84,r-.14),(3.24,r-.14)],'Pierre de taille',32)
    lathe(q,c,0,[(3.24,r-.04),(3.34,r-.04)],'Pierre blanche',32)
    for i in range(16):
        a = tau*i/16
        g = Repere(q,c,0,0,a)
        g.block(0,-r-.02,1.45,.17,.12,2.3,'Pierre blanche')
        h = Repere(q,c,0,0,a+pi/16)
        arch(h,0,-r*cos(pi/32)-.012,.72,.34,1.42,.17,'Pierre blanche',8)
        arch(h,0,-r*cos(pi/32)-.024,.78,.22,1.3,.11,('Vitre chaude','smoke','Vitre mate')[i%3],8)
        h.block(0,-r+.13,3.04,.2,.04,.2,'smoke')
    dome = [(3.34,1.5)]+[(3.34+1.56*sin(a),1.5*cos(a)) for a in (.16,.32,.48,.64,.8,.96,1.1,1.24)]
    lathe(q,c,0,dome,'Cuivre vert',32)
    for i in range(16):
        a = tau*i/16
        for (z0,r0),(z1,r1) in zip(dome,dome[1:]):
            q.tube((c+r0*cos(a),r0*sin(a),z0),(c+r1*cos(a),r1*sin(a),z1),.022,'Cuivre vert',n=4)
    top = dome[-1][0]
    lathe(q,c,0,[(top,.52),(top+.1,.52),(top+.1,.34),(top+.68,.34),(top+.68,.45),(top+.76,.45),(top+.98,.25),(top+1.08,.05),(top+1.46,.014)],'Cuivre vert',12)
    for i in range(8):
        a = tau*(i+.5)/8
        Repere(q,c,0,0,a).block(0,-.335,top+.4,.12,.03,.42,'Vitre chaude')
    q.block(7.,0,1.,1.5,2.1,2.4,'Brique orangée')
    q.block(7.,0,2.22,1.6,2.24,.1,'Pierre blanche')
    rings(q,[[(7.+u*a,v*b,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,a,b in ((2.27,.78,1.1),(2.8,.5,.03))],'Ardoise')


EGLISE = grille(5.7,-.6)
p = city_parts()
terrasse(p)
for e in (-6.35,3.4):
    p.vertical(*grille(e,-7.75),.05,1.95,.022,'Enduit blanc',n=6)
p.draw('Terrasse et place Charles II',0,0,0)
for e in (-6.35,3.4):
    x, d = grille(e,-7.75)
    tricolour('Drapeau belge',x+.02,d,1.92,.62,['26262b','f2c230','cf3730'],.12,vertical=True)
p = city_parts()
saint_christophe(p,*EGLISE,0.,EST)
p.draw('Saint-Christophe',0,0,0)
town.reserve(*grille(10.2,-2.2),9.,7.4,EST)
town.reserve(*grille(5.4,-1.6),3.6,9.8,EST)


def tour_bleue(p, x, d, z, turn, h=7.4):
    """Jean Nouvel's police tower: an ellipse of blue glazed brick that tapers towards the top."""
    q = Repere(p,x,d,z,turn)
    def rayon(t):
        return 1.08-.5*t**.8, .74-.32*t**.8
    n = 36
    rows = []
    for i in range(13):
        t = i/12
        a, b = rayon(t)
        rows.append([(a*cos(tau*k/n),b*sin(tau*k/n),h*t) for k in range(n)])
    rings(q,rows,'Brique bleue')
    a, b = rayon(1.)
    lathe(q,0,0,[(h,a*.86),(h+.16,a*.86)],'1f3260',24,stretch=b/a)
    r = Random(75)
    for j in range(24):
        t = .05+.9*j/24
        a, b = rayon(t)
        for k in range(26):
            w = pi+pi*(k+.5)/26
            if r.random() < .58:
                continue
            c, s = a*cos(w)*1.008, b*sin(w)*1.008
            tx, ty = -a*sin(w), b*cos(w)
            l = hypot(tx,ty)
            tx, ty = tx/l*.034, ty/l*.034
            q.face([(c-tx,s-ty,h*t),(c+tx,s+ty,h*t),(c+tx,s+ty,h*t+.13),(c-tx,s-ty,h*t+.13)],r.choice(('6f8fb8','Vitre mate','8fabc8','smoke','Vitre chaude','5f80ab')))


x, d = town.spot(7.9,.527)
p = city_parts()
tour_bleue(p,x,d,town.ground(x,d),EST)
p.draw('Tour Bleue',0,0,0)
town.reserve(x,d,3.4,2.8,EST)


group('13  •  Maisons de la ville basse')
def fenetre(f, u, y, z, w, h, pierre, soin=1):
    """A tall window in a white frame with a sill and a lintel of stone."""
    panneau(f,u,y-.018,z-.03,w+.07,h+.06,'f0e9db')
    panneau(f,u,y-.026,z,w,h,tirage.choice(vitres))
    if soin:
        f.block(u,y-.03,z-.055,w+.15,.08,.05,pierre)
        f.block(u,y-.012,z+h+.06,w+.17,.045,.075,pierre)
        if soin > 1:
            f.block(u,y-.031,z+.68*h,w,.008,.022,'f0e9db')
            f.block(u,y-.031,z+.34*h,.02,.008,.66*h,'f0e9db')


def lucarne(q, u, b, h, k, t, w, f, mur, toit):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crete = h+k*(v+b), f+.42*w
    fond, faite = v+f/k, v+crete/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crete),(u-w/2,v,z+f)],mur)
    panneau(q,u,v-.012,z+.14*f,.62*w,.78*f,tirage.choice(vitres))
    q.face([(u+w/2,v,z),(u+w/2,fond,z+f),(u+w/2,v,z+f)],mur)
    q.face([(u-w/2,v,z+f),(u-w/2,fond,z+f),(u-w/2,v,z)],mur)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,fond,o),(u,faite,z+crete+.02),(u,v-.05,z+crete+.02)],toit)
    q.face([(u,v-.05,z+crete+.02),(u,faite,z+crete+.02),(u-e,fond,o),(u-e,v-.05,o)],toit)


def souche(q, u, v, z0, z1, w=.2):
    """A brick stack with two pots."""
    q.block(u,v,(z0+z1)/2,w*.8,w*1.7,z1-z0,tirage.choice(('Brique brune','Brique rouge','Brique sombre')))
    q.block(u,v,z1,w*1.05,w*1.95,.05,'Béton')
    for e in (-.45,.45):
        q.vertical(u,v+e*w,z1,z1+.12,.035,'Tuile orange',n=5)


def versants(q, w, l, h, rise, m, mur, rive, over=.09, bout=.02):
    """A gabled roof, ridge along u, over a body w x l with its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+bout, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],rive)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],mur)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rive)


def maison(p, x, d, z, w, l, h, n, mur, toit, turn=0., forme='pente', *, baies=None, vitrine=False, lucarnes=0, souches=1, soin=2,
           logette=False, pente=.36, socle=.7):
    """A town house, w x l on plan and h to the eaves, with its front towards -v.

    forme  pente (ridge along the street), mansarde, pignon (stepped gable to the street) or deco (flat, behind a stepped parapet)
    """
    q = Repere(p,x,d,z,turn)
    s, a, b = h/n, w/2, l/2
    baies = baies or max(2,round(w/(.86*s)))
    t, brique = w/baies, mur in briques
    pierre = tirage.choice(('Pierre bleue claire','Pierre blanche')) if brique else 'Pierre bleue claire'
    q.block(0,0,(h-socle)/2,w,l,h+socle,mur)
    q.block(0,-b,.1*s,w-.02,.06,.2*s,'Pierre bleue')
    porte = tirage.randrange(baies)
    for j in range(n):
        for i in range(baies):
            u = (i+.5)*t-a
            if j == 0 and vitrine:
                panneau(q,u,-b-.034,.02,.9*t,.84*s,'3d4247')
                panneau(q,u,-b-.044,.12*s,.78*t,.6*s,tirage.choice(('Vitre chaude','Vitre claire','cool','Vitre chaude','smoke')))
            elif j == 0 and i == porte:
                panneau(q,u,-b-.034,0.,min(.5*t,.36*s),.84*s,pierre)
                panneau(q,u,-b-.042,0.,min(.38*t,.27*s),.62*s,tirage.choice(('6b3a2c','2f4a44','3a4a66','5a4632')))
                panneau(q,u,-b-.042,.66*s,min(.38*t,.27*s),.13*s,'Vitre claire')
            else:
                fenetre(q,u,-b,(j+.23)*s,min(.46*t,.36*s),(.56 if j < n-1 or n < 3 else .47)*s,pierre,soin)
    if vitrine:
        q.block(0,-b,.9*s,w-.04,.12,.13*s,tirage.choice(('8f3a2f','2f4d5e','3d5a45','d9c9a6','3d4247','b98a3c')))
        if tirage.random() < .5:
            c, e, y = w*.45, .3, .84*s
            m = tirage.choice(('Toile','a8443a','3f6b52','c9a45c'))
            q.add([(-c,-b-.06,y),(c,-b-.06,y),(c,-b-e,y-.12),(-c,-b-e,y-.12),(c,-b-e,y-.18),(-c,-b-e,y-.18)],[(3,2,1,0),(5,4,2,3),(0,1,4,5)],m)
    if brique and tirage.random() < .6:
        for j in range(1,n):
            for e in (.2,.82):
                q.block(0,-b,(j+e)*s,w-.012,.022,.05,'Pierre blanche')
    elif n > 1:
        q.block(0,-b,.98*s,w-.012,.07,.05,pierre)
    if logette and n > 2:
        # A bay window over two floors
        u, g = 0. if baies%2 else (.5*t if porte < baies/2 else -.5*t), min(.95*t,.62)
        q.block(u,-b-.12,2.05*s,g,.24,1.62*s,'Enduit blanc')
        for j in (1,2):
            for e in (-.25,.25):
                panneau(q,u+e*g,-b-.25,(j+.3)*s,.38*g,.52*s,tirage.choice(vitres))
            panneau(Repere(q,u-g/2,-b-.12,0,-pi/2),0,-.008,(j+.3)*s,.15,.52*s,'cool')
        q.block(u,-b-.12,2.9*s,g+.08,.3,.05,'Zinc')
    for k in (1,3):
        # The odd window in a party wall that stands free
        if faces(turn)[k] > .08 and tirage.random() < .4:
            fenetre(Repere(q,0,0,0,k*pi/2),tirage.uniform(-.2,.2)*l,-a,(n-1+.25)*s,.24*s,.45*s,pierre,0)
    rise = pente*l
    if forme == 'deco':
        g = h+.24*s
        for u,v,x1,y1,e in ((0,-b+.06,w,.12,.05),(0,b-.06,w,.12,.05),(-a+.06,0,.12,l-.24,-.05),(a-.06,0,.12,l-.24,-.05)):
            q.block(u,v,(h+g)/2,x1,y1,g-h,mur)
            q.block(u,v,g+.02,x1+.04,y1+e,.05,'Pierre blanche')
        for i,r in enumerate((.62,.34)):
            q.block(0,-b+.045,g+.095+.1*i,r*w,.13,.1,'Pierre blanche' if i else mur)
        q.block(0,0,h+.03,w-.2,l-.2,.05,tirage.choice(('Toit plat','Gravillon','Toit plat')))
        q.block(.18*w,.2*l,h+.22,.34*w,.3*l,.4,mur)
        q.block(.18*w,.2*l,h+.43,.38*w,.34*l,.04,'Zinc')
        q.block(-.2*w,-.06*l,h+.09,.3*w,.22*l,.1,'Verrière')
        souche(q,-.36*w,.28*l,h,h+.5*s+.2)
        return
    q.block(0,-b-.03,h-.05,w-.004,.17,.09,tirage.choice(('Enduit blanc','Enduit blanc','6b4a37','4b5a55')))
    if forme == 'pignon':
        g = Repere(q,0,0,0,pi/2)
        r = .5*w*1.05
        versants(g,l,w,h,r,toit,mur,mur,.03,.0)
        m, pas = 5, a/5.5
        for i in range(m+1):
            # Steps climb the front gable
            y = h+r*(1-i/m)
            for e in ((-1,1) if i else (0,)):
                q.block(e*i*pas,-b+.05,(h+y)/2+.05,pas,.14,y-h+.2,mur)
                q.block(e*i*pas,-b+.05,y+.17,pas*1.06,.18,.045,'Pierre blanche')
        fenetre(q,0,-b-.02,h+.12*r,.26*s,.42*s,pierre,1)
        lucarnes = 0
    elif forme == 'mansarde':
        knee, inset = h+.62*rise+.12, .2*b
        for e in (-1,1):
            q.face([(-e*a,-e*(b+.05),h),(e*a,-e*(b+.05),h),(e*a,-e*(b-inset),knee),(-e*a,-e*(b-inset),knee)],toit)
            q.face([(-e*a,-e*(b-inset),knee),(e*a,-e*(b-inset),knee),(e*a,0,h+rise+.1),(-e*a,0,h+rise+.1)],'Zinc')
            q.face([(e*a,-e*b,h),(e*a,e*b,h),(e*a,e*(b-inset),knee),(e*a,0,h+rise+.1),(e*a,-e*(b-inset),knee)],mur)
        for i in range(baies):
            u, g = (i+.5)*t-a, min(.4*t,.3)
            q.block(u,-b+.5*inset,h+.36*rise+.04,g+.1,1.25*inset,.5*rise+.08,'Enduit blanc')
            panneau(q,u,-b-.125*inset-.012,h+.18*rise,g,.4*rise+.04,tirage.choice(vitres))
            q.block(u,-b+.5*inset,h+.63*rise+.1,g+.18,1.5*inset,.045,'Zinc')
        lucarnes = 0
    else:
        versants(q,w,l,h,rise,toit,mur,'Zinc')
        if tirage.random() < .3:
            k = 2*rise/l
            v = -.42*b
            y = h+k*(v+b)
            u = tirage.uniform(-.2,.2)*w
            q.face([(u-.13,v-.16,y-.16*k+.02),(u+.13,v-.16,y-.16*k+.02),(u+.13,v+.16,y+.16*k+.02),(u-.13,v+.16,y+.16*k+.02)],'smoke')
    if lucarnes:
        lucarnes = max(1,min(lucarnes,int(.86*w/(.7*s))))
        for i in range(lucarnes):
            lucarne(q,((i+.5)/lucarnes-.5)*.86*w,b,h,2*rise/l,.2,.46*s,.42*s,'Enduit blanc' if toit in ardoises else mur,toit)
    for i in range(souches):
        souche(q,(.42 if (i+n)%2 else -.42)*w,tirage.uniform(.02,.2)*l,h,h+rise+tirage.uniform(.16,.36)*s)


def rangee(name, seed, ligne, *, w=(1.15,1.9), l=(2.1,2.5), n=(3,4,3), etage=.62, soin=2, vitrine=0., trous=0., recul=0., garder=None,
           formes=('pente','pente','deco','mansarde','pente','pignon'), couleurs=murs, toits=None, pente=(.32,.42)):
    """Terraced houses along a polyline. The fronts look to the right of the walking direction."""
    r, p = Random(seed), city_parts()
    toits = toits or ardoises+tuiles
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(ligne,ligne[1:])]
    long = sum(L for *_,L in legs)
    def point(t):
        for i,(a,b,L) in enumerate(legs):
            if t <= L or i == len(legs)-1:
                return a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L, atan2(b[1]-a[1],b[0]-a[0])
            t -= L
    t, avant = 0., (None,None)
    while t < long-.6*w[0]:
        k, m, e = r.uniform(*w), r.uniform(*l), r.choice(n)
        if t+k > long-.7*w[0]:
            k = long-t
        x, d, a = point(t+k/2)
        t += k
        o = m/2+recul+r.uniform(0.,.05)
        x, d = x-o*sin(a), d+o*cos(a)
        if garder and not garder(x,d) or not plots.fits(x,d,.9*k,.86*m,a):
            t += .3-k
            continue
        plots.reserve(x,d,k,m,a,fixed=True)
        if d > town.start:
            town.reserve(x,d,k+.1,m+.1,a)
        if r.random() < trous:
            t += r.uniform(.5,1.4)
        avant = r.choice([q for q in couleurs if q != avant[0]]), r.choice([q for q in toits if q != avant[1]] or toits)
        c, s = cos(a), sin(a)
        coins = [haut(x+c*u*k/2-s*v*m/2,d+s*u*k/2+c*v*m/2) for u in (-1,1) for v in (-1,1)]
        forme = r.choice(formes)
        maison(p,x,d,coins[0]*.5+coins[2]*.5,k,m,e*etage*r.uniform(.95,1.1),e,*avant,a,forme,soin=soin,vitrine=r.random() < vitrine,
               lucarnes=r.choice((0,1,2)),souches=r.choice((1,1,2)),logette=r.random() < .2,pente=r.uniform(*pente))
    if p.vs:
        p.draw(name,0,0,0)


def haut(x, d):
    """Height of the ground on either bank."""
    return sol(x,d) if d > nord(x) else QUAI


def berge(o, x0, x1, pas=2.):
    """A line o metres behind the northern bank."""
    n = max(1,round(abs(x1-x0)/pas))
    return [(x0+(x1-x0)*i/n,nord(x0+(x1-x0)*i/n,o)) for i in range(n+1)]


A = (-.7,sud(-.7))                       # southern end of the bridge, which crosses the river at a right angle
AXE = atan2(.33+.004*A[0],1.)+pi/2
ax, ay = cos(AXE), sin(AXE)
PORTEE = next(s/50 for s in range(2000) if A[1]+ay*s/50 >= nord(A[0]+ax*s/50))
B = (A[0]+ax*PORTEE,A[1]+ay*PORTEE)
PONT = Voie([(A[0]-6.*ax,A[1]-6.*ay),A,B,(B[0]+4.8*ax,B[1]+4.8*ay)],0)
SA, SB = 6., 6.+PORTEE
MONTAGNE = Voie([(B[0]+7.9*ax,B[1]+7.9*ay),(-5.4,-9.4),(-2.6,-7.2),(.6,-4.3),(2.6,-1.6),(3.3,1.6)])
TIROU = Voie(berge(6.6,-8.4,34.,2.4))
TIROU_OUEST = Voie(berge(6.6,-15.6,-34.,2.4))
VIADUC = Voie([(-9.6,-62.),(-12.6,-48.),(-14.4,-37.),(-16.2,-27.),(-19.4,-18.6),(-25.5,-12.4),(-37.,-8.)])
RG = (-10.9,nord(-10.9,6.4))             # the shopping quarter Rive Gauche


def tablier(x, d):
    """Level of the roadway: a gentle hump over the river."""
    s = (x-A[0])*ax+(d-A[1])*ay
    return QUAI+.05+.24*sin(pi*min(1.,max(0.,s/PORTEE)))


p = city_parts()
rue(p,MONTAGNE,0.,MONTAGNE.long,.46,.2,lambda x,d: sol(x,d)+.02,False,'Dalles claires')
rue(p,TIROU,0.,TIROU.long,.86,.42)
rue(p,TIROU_OUEST,0.,TIROU_OUEST.long,.86,.42)
rue(p,PONT,SB,PONT.long,.8,.42)
p.draw('Rues',0,0,0)
libre(MONTAGNE,1.5)
libre(TIROU,2.7)
libre(TIROU_OUEST,2.7)
libre(PONT,2.5)
libre(VIADUC,1.7)
plots.reserve(-4.,nord(-4.,3.5),5.4,3.6,atan2(.32,1),fixed=True)               # Place Buisset
plots.reserve(*RG,9.6,8.4,atan2(.27,1),fixed=True)
plots.reserve(*grille(-1.6,-5.8),9.6,4.4,EST,fixed=True)                       # terrace below the town hall
town.reserve(*grille(-1.2,-5.8),9.6,4.6,EST)
TOUR = (17.4,nord(17.4,10.2))
b = bd.skyscraper(6.6,2.1,1.5,style='ribbon',crown='flat',tone='d5cfc2',pitch=.3,storey=.36,podium=False)
b.block(0,0,.35,3.,2.3,.7,'Pierre bleue claire')
b.block(.3,.1,6.8,1.,.8,.5,'Béton')
CAP_TOUR = atan2(.43,1.)
bd.put(b,'Centre Albert',*TOUR,QUAI,CAP_TOUR)
plots.reserve(*TOUR,3.2,2.5,CAP_TOUR,fixed=True)
# The shopping street that climbs to the town hall, then the terraces from the river up to the edge of the plateau
rangee('Rue de la Montagne',61,[MONTAGNE.at(1.1+.5*i,-.74)[:2] for i in range(15)],w=(1.1,1.4),l=(1.8,2.),n=(2,3,2),etage=.6,vitrine=.8)
rangee('Quai de Brabant',21,berge(2.5,-1.1,32.),n=(3,4,3,4,2),etage=.7,vitrine=.5)
rangee('Quai Rimbaud',22,berge(2.5,-32.,-16.),n=(3,3,4,2),etage=.7,vitrine=.4)
rangee('Boulevard Tirou',31,berge(8.7,-5.,32.),n=(3,4,4,3),etage=.66,vitrine=.5)
rangee('Boulevard Tirou Ouest',32,berge(8.7,-32.,-15.6),n=(3,4,4,3),etage=.66,vitrine=.5)
rangee('Coteau',41,berge(11.8,-32.,32.),n=(2,3,3),etage=.62,soin=1,trous=.12)
rangee('Rue du Fort',42,berge(14.7,-32.,32.),n=(2,2,3),etage=.6,soin=1,trous=.15)


group('14  •  Pont Baudouin et bronzes de Meunier')
p = city_parts()
halte = [i/32 for i in range(33)]
for e in (-1,1):
    def bord(s, u, z):
        x, d = A[0]+ax*s+ay*u*e, A[1]+ay*s-ax*u*e
        return x, d, tablier(x,d)+z
    for t0,t1 in zip(halte,halte[1:]):
        s0, s1 = t0*PORTEE, t1*PORTEE
        g0, g1 = (.2+.3*(1-abs(sin(3*pi*t)))**1.6 for t in (t0,t1))    # haunches over the piers
        for f,m in (([(0.,.0),(.86,.0)],'Asphalte'),([(.86,.0),(.86,.06)],'Pierre bleue claire'),([(.86,.06),(1.34,.06)],'Dalles'),
                    ([(1.34,.06),(1.34,-.1)],'Pierre bleue claire')):
            v = [bord(s0,*f[0]),bord(s0,*f[1]),bord(s1,*f[1]),bord(s1,*f[0])]
            p.face(v if e > 0 else v[::-1],m)
        for v,m in (([bord(s0,1.34,-.1),bord(s0,1.3,-g0),bord(s1,1.3,-g1),bord(s1,1.34,-.1)],'Béton'),
                    ([bord(s0,1.3,-g0),bord(s0,0.,-g0),bord(s1,0.,-g1),bord(s1,1.3,-g1)],'Béton')):
            p.face(v if e > 0 else v[::-1],m)
    for i in range(41):
        s = PORTEE*i/40
        x, d, z = bord(s,1.28,.06)
        p.vertical(x,d,z,z+.3,.012,'Fer',n=4)
    for h,r in ((.3,.022),(.19,.009),(.1,.009)):
        for i in range(20):
            p.tube(bord(PORTEE*i/20,1.28,.06+h),bord(PORTEE*(i+1)/20,1.28,.06+h),r,'Fer',n=4)
for t in (1/3,2/3):
    x, d = A[0]+ax*t*PORTEE, A[1]+ay*t*PORTEE
    q = Repere(p,x,d,0.,AXE)
    contour = [(a*.26,b*1.16) for a,b in ((-1,-1),(-.7,-1.18),(0,-1.28),(.7,-1.18),(1,-1),(1,1),(.7,1.18),(0,1.28),(-.7,1.18),(-1,1))]
    rings(q,[[(u*k,v*(.97+.03*k),z) for u,v in contour] for z,k in ((EAU-.5,1.2),(EAU+.2,1.14),(EAU+.26,1.),(tablier(x,d)-.46,.96))],'Pierre bleue')


def ouvrier(q, h, outil):
    """One of Constantin Meunier's workers in bronze: the miner with his pick or the smith with his hammer."""
    m = 'Bronze sombre'
    for s in (-1,1):
        q.tube((s*.1*h,-.02*h*s,0),(s*.075*h,0,.27*h),.05*h,m,.055*h,8)
        q.tube((s*.075*h,0,.27*h),(s*.055*h,.01*h,.5*h),.058*h,m,.075*h,8)
        q.block(s*.105*h,-.05*h-.02*h*s,.018*h,.075*h,.17*h,.045*h,m)
    lathe(q,0,0,[(.46*h,.125*h),(.56*h,.12*h),(.68*h,.15*h),(.78*h,.165*h),(.83*h,.12*h),(.86*h,.05*h),(.89*h,.045*h)],m,10,stretch=.68)
    lathe(q,0,-.01*h,[(.87*h,.03*h),(.9*h,.062*h),(.95*h,.068*h),(.985*h,.05*h),(1.*h,.015*h)],m,10)
    lathe(q,0,.012*h,[(.955*h,.074*h),(.975*h,.076*h),(1.01*h,.05*h),(1.025*h,.012*h)],m,10)       # leather cap
    q.tube((-.15*h,0,.79*h),(-.2*h,-.03*h,.6*h),.045*h,m,.038*h,7)
    q.tube((-.2*h,-.03*h,.6*h),(-.11*h,-.13*h,.5*h),.036*h,m,.028*h,7)
    q.tube((.15*h,0,.79*h),(.24*h,-.02*h,.64*h),.045*h,m,.038*h,7)
    q.tube((.24*h,-.02*h,.64*h),(.2*h,-.12*h,.5*h) if outil == 'pic' else (.26*h,-.1*h,.52*h),.036*h,m,.028*h,7)
    if outil == 'pic':
        q.tube((.2*h,-.2*h,.42*h),(.25*h,.1*h,.99*h),.016*h,m,n=6)
        q.tube((.2*h,-.1*h,1.02*h),(.25*h,.09*h,1.*h),.01*h,m,.023*h,6)
        q.tube((.25*h,.09*h,1.*h),(.34*h,.26*h,.9*h),.023*h,m,.009*h,6)
    else:
        q.tube((.27*h,-.12*h,.02*h),(.27*h,-.1*h,.56*h),.017*h,m,n=6)
        q.block(.27*h,-.12*h,.05*h,.09*h,.2*h,.1*h,m)


for e,outil in ((-1,'pic'),(1,'marteau')):
    # The bronzes stand on their plinths where the bridge meets the station square
    q = Repere(p,A[0]-.5*ax+ay*1.92*e,A[1]-.5*ay-ax*1.92*e,QUAI,AXE-pi/2)
    q.block(0,0,.1,1.02,1.02,.3,'Pierre bleue')
    frieze(q,0,0,[(.25,.84,.84),(.32,.74,.74),(1.12,.68,.68),(1.12,.84,.84),(1.24,.84,.84),(1.24,.7,.7),(1.3,.7,.7)],'Pierre bleue claire')
    panneau(q,0,-.372,.5,.4,.3,'Bronze sombre')
    ouvrier(Repere(q,0,0,1.3,.35*e),1.42,outil)
p.draw('Pont Baudouin',0,0,0)
p = city_parts()
q = Repere(p,-2.35,nord(-2.35,3.7),QUAI,AXE-pi/2)
lathe(q,0,0,[(0,.72),(.12,.72),(.12,.62),(.1,.62)],'Pierre bleue claire',20)
lathe(q,0,0,[(.1,.62),(.2,.5),(.24,.1)],'Pelouse',16)
q.vertical(0,0,.1,.62,.05,'Fer',n=8)
bulle = [(.62*cos(tau*i/20),1.08+.4*sin(tau*i/20)) for i in range(20)]
polygon(q,bulle,-.09,.18,'Enduit blanc')
polygon(q,[(-.34,.78),(-.44,.38),(-.1,.72)],-.088,.176,'Enduit blanc')
for i,(m,k) in enumerate((('f0c02f',1.),('d8442f',.62))):
    polygon(q,[(k*(.3 if j%2 else .15)*cos(tau*j/16),1.08+k*(.3 if j%2 else .15)*sin(tau*j/16)) for j in range(16)],-.105-.012*i,.01,m)
p.draw('Bulle de bande dessinée',0,0,0)


group('15  •  Rive Gauche')
def ilot(q, w, l, n, s, r=.95, ton='Pierre de taille', graine=1):
    """A block with rounded corners: shop windows below, bands of windows between slender fins above, a garden on the roof."""
    g = Random(graine)
    contour = []
    for u,v,a in ((w/2-r,-l/2+r,-pi/2),(w/2-r,l/2-r,0.),(-w/2+r,l/2-r,pi/2),(-w/2+r,-l/2+r,pi)):
        contour += [(u+r*cos(a+pi*i/16),v+r*sin(a+pi*i/16)) for i in range(9)]
    def anneau(z0, z1, k, m, caps=True):
        rings(q,[[(u*(1-2*k/w),v*(1-2*k/l),z) for u,v in contour] for z in (z0,z1)],m,caps)
    anneau(-.3,.12,0.,'Pierre bleue')
    anneau(.12,.9*s,.07,'Vitre claire')
    anneau(.9*s,1.12*s,-.06,ton)
    for j in range(1,n):
        anneau((j+.12)*s,(j+.82)*s,.06,'smoke',False)
        anneau((j+.82)*s,(j+1.12)*s,0.,ton)
    anneau((n+.12)*s,(n+.24)*s,0.,ton,False)
    anneau((n+.1)*s,(n+.13)*s,.1,'Pelouse')
    pas = [(contour[i],contour[(i+1)%len(contour)]) for i in range(len(contour))]
    for (a,b),(c,d) in pas:
        t = hypot(c-a,d-b)
        m = max(1,round(t/.27))
        h = atan2(d-b,c-a)
        for i in range(m):
            f = (i+.5)/m
            u, v = a+(c-a)*f, b+(d-b)*f
            for j in range(n):
                if j and g.random() < .62:
                    panneau(Repere(q,u,v,0.,h),0,.048,(j+.14)*s,.25,.66*s,g.choice(('cool','cool','Vitre mate','cool','Vitre chaude','Vitre claire')))
                if j == 0 and i%2 or g.random() < (.0 if j == 0 else .16):
                    continue
                k = .1 if j == 0 else g.choice((.07,.07,.16))
                Repere(q,u,v,0.,h).block(0.,.03,(j+(.5 if j else .48))*s,k,.1,(.76 if j else .86)*s,ton if j else '4a4f55')
    # A smaller top floor behind a terrace
    q.block(.06*w,.05*l,(n+.45)*s,.62*w,.6*l,.72*s,'Vitre chaude')
    q.block(.06*w,.05*l,(n+.84)*s,.68*w,.66*l,.07,ton)
    q.block(-.1*w,.12*l,(n+.98)*s,.16*w,.2*l,.22*s,'Zinc')


CAP_RG = atan2(.27,1.)
p = city_parts()
q = Repere(p,*RG,QUAI,CAP_RG)
ilot(Repere(q,-2.75,0),4.3,7.6,4,.68,graine=3)
ilot(Repere(q,2.6,-.2),4.1,7.4,4,.72,graine=8)
for i in range(16):
    # The glazed vault of the arcade
    v = -3.5+.45*i
    pts = [(-.64+.2*k,v,2.2+.5*sin(pi*k/6)) for k in range(7)]
    for a,b in zip(pts,pts[1:]):
        q.face([a,b,(b[0],b[1]+.43,b[2]),(a[0],a[1]+.43,a[2])],'Verrière')
        q.tube(a,b,.018,'Acier',n=4)
q.block(-.04,0,1.,1.1,7.,.05,'Dalles claires')
p.draw('Rive Gauche',0,0,0)


group('16  •  Gare, quais et trains')
G = (5.7,sud(5.7,8.8))
CAP = atan2(.33+.004*G[0],1.)            # bearing of the station and the tracks


def comble(q, w, l, h, rise, inset, m, over=.08):
    """A mansard roof with a flat top of zinc."""
    a, b = w/2+over, l/2+over
    rings(q,[[(u*(a-e),v*(b-e),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,e in ((h-.05,0.),(h,0.),(h+.78*rise,inset))],m)
    rings(q,[[(u*(a-e),v*(b-e),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,e in ((h+.78*rise,inset-.04),(h+.84*rise,inset-.04),(h+rise,min(a,b)-.05))],'Zinc')


def aile(q, u, w, l, n, s, baies, turn=CAP, toit='Ardoise bleue'):
    """A wing of the station: yellow brick and white stone, round-headed windows, a slate mansard."""
    f = Repere(q,u,0,0)
    h = n*s
    f.block(0,0,h/2-.1,w,l,h+.2,'Brique jaune')
    f.block(0,0,.1,w+.09,l+.09,.3,'Pierre bleue')
    for z in (s,h-.03):
        f.block(0,0,z,w+.07,l+.07,.07,'Pierre blanche')
    f.block(0,0,h+.04,w+.21,l+.21,.06,'Pierre blanche')
    for k in range(4):
        if faces(turn)[k] < .08:
            continue
        lng, out = (l,w/2) if k%2 else (w,l/2)
        c, m = Repere(f,0,0,0,k*pi/2), max(1,round(lng*baies/w))
        for i in range(m):
            x = ((i+.5)/m-.5)*(lng-.1)
            for j in range(n):
                arch(c,x,-out-.012,(j+.17)*s,.6*lng/m,.68*s,.2*s,'Pierre blanche',6)
                arch(c,x,-out-.022,(j+.2)*s,.42*lng/m,.58*s,.15*s,tirage.choice(('Vitre chaude','cool','Vitre claire','cool','Vitre chaude')),6)
        for i in range(m+1):
            c.block((i/m-.5)*(lng-.1),-out,h/2,.09,.05,h,'Pierre blanche')
        for i in range(max(1,m//2)):
            x = ((i+.5)/max(1,m//2)-.5)*(lng-.3)
            c.block(x,-out+.14,h+.33,.36,.34,.4,'Pierre blanche')
            panneau(c,x,-out-.035,h+.2,.22,.28,'Vitre chaude')
            c.block(x,-out+.16,h+.55,.44,.42,.05,'Zinc')
    comble(f,w,l,h+.07,.78,.36,toit)


def gare(q):
    """Charleroi-Central: a glazed hall across the building, between two wings of yellow brick."""
    w, l, h, r = 4.2, 4.3, 2.35, 2.1
    aile(q,-3.35,2.7,3.,2,.86,5)
    aile(q,4.85,5.5,3.,2,.86,10)
    aile(q,8.5,2.1,3.5,2,1.02,3)
    q.block(0,0,h/2-.1,w,l,h+.2,'Pierre de taille')
    q.block(0,0,.1,w+.06,l+.06,.3,'Pierre bleue')
    for z in (h-.3,h):
        q.block(0,0,z,w+.1,l+.1,.09,'Pierre blanche')
    arc = [(-r*cos(pi*i/18),h+.05+1.62*sin(pi*i/18)) for i in range(19)]
    for (a,b),(c,d) in zip(arc,arc[1:]):
        q.face([(a,-l/2,b),(a,l/2,b),(c,l/2,d),(c,-l/2,d)][::-1],'Verrière')
    for i in range(9):
        v = -l/2+l*i/8
        for (a,b),(c,d) in zip(arc,arc[1:]):
            q.tube((a,v,b+.02),(c,v,d+.02),.035,'Acier',n=4)
    for i in range(1,18):
        a, b = arc[i]
        q.tube((a,-l/2,b+.015),(a,l/2,b+.015),.018,'Acier',n=4)
    q.block(0,0,h+1.74,.5,l*.9,.16,'Zinc')
    for k in (0,2):
        f = Repere(q,0,0,0,k*pi/2)
        polygon(f,[(a,b) for a,b in arc[::-1]],-l/2+.06,.05,'Verrière')
        archivolt(f,0,-l/2-.06,h+.05,r-.16,1.62-.16,.24,.2,'Pierre blanche',18)
        for i in range(1,8):
            a = pi*i/8
            f.tube((0,-l/2-.01,h+.05),(.93*r*cos(a),-l/2-.01,h+.05+.92*1.62*sin(a)),.022,'Acier',n=4)
        archivolt(f,0,-l/2-.03,h+.05,.95,.74,.05,.06,'Acier',14)
        for u in (-1.35,0.,1.35):
            arch(f,u,-l/2-.02,.05,1.02,1.86,.5,'Pierre blanche',8)
            arch(f,u,-l/2-.035,.05,.84,1.74,.42,'Vitre claire',8)
            f.block(u,-l/2-.04,1.28,.84,.02,.04,'Acier')
            for e in (-.21,.21):
                f.block(u+e,-l/2-.04,.86,.03,.02,1.6,'Acier')
        for u in (-2.,2.):
            f.block(u,-l/2,h/2,.3,.3,h,'Pierre blanche')
    lathe(q,0,0,[(h+1.8,.2),(h+2.,.2),(h+2.1,.06),(h+2.9,.012)],'Zinc',8)


p = city_parts()
gare(Repere(p,*G,QUAI,CAP))
p.draw('Gare de Charleroi-Central',0,0,0)
plots.reserve(G[0]+2.4*cos(CAP),G[1]+2.4*sin(CAP),14.8,4.6,CAP,fixed=True)


def rail(o, x0=-40., x1=40.):
    """A track o metres behind the southern bank."""
    return Voie([(x,sud(x,o)) for x in (x0+(x1-x0)*i/24 for i in range(25))],0)


VOIES = [rail(o) for o in (12.7,13.7,17.,18.,21.3,22.3)]
nappe('Gravel',gros[14:107],lambda x: sud(x,23.4),lambda x: sud(x,11.5),lambda x,d: QUAI+.04,'Ballast',8)
p = city_parts()
for v in VOIES:
    for u in (-.115,.115):
        ruban(p,v,0.,v.long,[(u-.024,.115),(u+.024,.115)],'c3c9cc',plat,1.2)
    n = int(v.long/.34)
    for i in range(n):
        x, d, h = v.at((i+.5)*v.long/n)
        if abs(x) < 24:
            Repere(p,x,d,QUAI,h).block(0,0,.06,.1,.42,.05,'82776e')
p.draw('Voies',0,0,0)


def a_x(v, x):
    """The station at which a line passes x."""
    i = next((i for i,(a,_) in enumerate(v.p) if a >= x),len(v.p)-1)
    (a,_), (b,_) = v.p[max(0,i-1)], v.p[i]
    return v.s[max(0,i-1)]+(v.s[i]-v.s[max(0,i-1)])*((x-a)/(b-a) if b > a else 0.)


def quai_gare(p, o, x0, x1, c0, c1, w=1.5):
    """An island platform with benches, clocks and a glazed canopy from c0 to c1."""
    v = rail(o)
    s0, s1, c0, c1 = (a_x(v,x) for x in (x0,x1,c0,c1))
    ruban(p,v,s0,s1,[(-w/2,-.1),(-w/2,.24),(-w/2+.12,.24)],'Pierre bleue claire',plat)
    ruban(p,v,s0,s1,[(-w/2+.12,.24),(w/2-.12,.24)],'Dalles',plat)
    ruban(p,v,s0,s1,[(w/2-.12,.24),(w/2,.24),(w/2,-.1)],'Pierre bleue claire',plat)
    for e in (-1,1):
        ruban(p,v,s0,s1,[(e*(w/2-.2)-.02,.246),(e*(w/2-.2)+.02,.246)],'e9e4d8',plat)
        for coupe,m in (([(.05,1.08),(.24,1.12)],'Verrière'),([(.24,1.12),(.62,1.2)],'Zinc'),([(.62,1.13),(.62,1.2)],'2f5d7c')):
            coupe = coupe if e > 0 else [(-u,z) for u,z in coupe[::-1]]
            ruban(p,v,c0,c1,coupe,m,plat)
        ruban(p,v,c0,c1,[(.62,1.13),(0.,1.02)] if e > 0 else [(0.,1.02),(-.62,1.13)],'Enduit blanc',plat)
    n = max(2,round((c1-c0)/2.2))
    for i in range(n):
        x, d, h = v.at(c0+(i+.5)*(c1-c0)/n)
        q = Repere(p,x,d,QUAI,h)
        q.vertical(0,0,.2,1.06,.035,'2f5d7c',n=6)
        for e in (-1,1):
            q.tube((0,0,.84),(0,e*.54,1.12),.018,'2f5d7c',n=4)
        q.block(.7,0,.36,.6,.16,.03,'Bois')
        q.block(.7,0,.99,.7,.1,.025,'honey')
    s = s0+1.
    while s < s1:
        if not c0 < s < c1:
            x, d, h = v.at(s)
            q = Repere(p,x,d,QUAI,h)
            q.vertical(0,0,.24,1.02,.018,'Fer',n=4)
            q.block(0,0,1.03,.07,.5,.03,'honey')
            q.block(.8,0,.36,.6,.16,.03,'Bois')
            q.block(.8,0,.3,.5,.05,.1,'Fer')
        s += 2.6


p = city_parts()
quai_gare(p,11.75,-13.,17.,1.2,11.,.95)
quai_gare(p,15.35,-17.,19.,4.,14.)
quai_gare(p,19.65,-20.,21.,7.,17.)
p.draw('Quais de la gare',0,0,0)


def rame(p, v, s, u, modules, livree, haut=plat, w=.225, nez=.12, h=.62, z0=.1):
    """A train or tram, bent along the rails. livree lists (low, high, finish, extra half width) from the floor to the roof."""
    def coupe(q, k, low, high):
        z = haut(*v.at(q,u)[:2])+z0
        (a,c,_),(e,f,_) = v.at(q,u-k),v.at(q,u+k)
        return (a,c,z+low),(e,f,z+low),(e,f,z+high),(a,c,z+high)
    for i,long in enumerate(modules):
        bug, fin = i == 0, i == len(modules)-1
        tranches = [(s,.7*w if bug else w,nez if bug else 0.),(s+.09,.92*w if bug else w,.4*nez if bug else 0.),(s+.22,w,0.)]
        tranches += [(s+long-.22,w,0.),(s+long-.09,.92*w if fin else w,.4*nez if fin else 0.),(s+long,.7*w if fin else w,nez if fin else 0.)]
        for low,high,finish,large in livree:
            rows = [coupe(q,k+large,h*low-(c*.4 if low > .7 else 0.),h*high-(c*.6 if high > .7 else 0.)) for q,k,c in tranches]
            for r,q in zip(rows,rows[1:]):
                for k in range(4):
                    p.face([r[k],r[(k+1)%4],q[(k+1)%4],q[k]][::-1],finish)
            p.face(rows[0],finish)
            p.face(rows[-1][::-1],finish)
        n = max(2,round((long-.3)/.27))
        for j in range(n+1):
            for k in (-w,w):
                q = s+.15+(long-.3)*j/n
                x, d, _ = v.at(q,u+k)
                b = haut(x,d)+z0
                p.vertical(x,d,b+.5*h,b+.84*h,.015,livree[-2][2],n=4)
        x, d, cap = v.at(s+long/2,u)
        Repere(p,x,d,haut(x,d)+z0+h*1.04,cap).block(0,0,0,.5*long,1.1*w,.06,'929a9d')
        s += long+.04
    return s


sncb = ((.04,.16,'3b4148',-.02),(.16,.32,'2f5d9c',0.),(.32,.4,'f0c02f',.003),(.4,.5,'e4e6e6',0.),(.5,.82,'smoke',-.004),(.82,.95,'e4e6e6',0.),(.95,1.02,'aab0b4',-.04))
intercity = ((.04,.16,'3b4148',-.02),(.16,.36,'a8322b',0.),(.36,.42,'f0c02f',.003),(.42,.52,'dfe2e2',0.),(.52,.82,'cool',-.004),(.82,.95,'dfe2e2',0.),(.95,1.02,'9aa1a5',-.04))
tec = ((.04,.2,'3b4148',-.012),(.2,.48,'f0c02f',0.),(.48,.54,'c23b2e',.003),(.54,.84,'Vitre claire',-.004),(.84,.95,'f0c02f',0.),(.95,1.03,'d9d5ca',-.03))


def marchandises(p, v, s, wagons):
    """A goods train: a locomotive, then flat wagons with coils and open ones with scrap."""
    for k in range(wagons+1):
        x, d, h = v.at(s+1.35)
        q = Repere(p,x,d,QUAI+.1,h)
        q.block(0,0,.1,2.5,.3,.1,'3b4148')
        for u in (-.95,-.7,.7,.95):
            for e in (-1,1):
                q.tube((u,e*.1,.06),(u,e*.15,.06),.06,'Fer',n=8)
        if k == wagons:
            q.block(0,0,.36,2.4,.42,.42,'2f5d7c')
            q.block(0,0,.36,2.42,.43,.07,'f0c02f')
            for e in (-1,1):
                q.block(1.1*e,0,.46,.24,.43,.15,'smoke')
            q.block(0,0,.6,1.5,.26,.07,'8e989c')
        elif k%3 == 1:
            q.block(0,0,.32,2.4,.42,.34,('7a3b2d','4f5d52','8a5a35')[k%3])
            for i in range(9):
                lathe(q,-.95+.24*i,.06*(-1)**i,[(.48,.17),(.6,.03)],('8a7f78','6b5a50','9a8c80')[i%3],6,i)
        else:
            for i in range(4):
                u = -.84+.56*i
                q.tube((u,-.19,.36),(u,.19,.36),.2,'Acier' if (i+k)%2 else '8b95a0',n=12)
        s += 2.72


p = city_parts()
for i,x,m,l in ((1,-13.4,[3.7]*4,intercity),(2,-5.2,[3.8]*4,sncb),(3,-18.6,[3.7]*3,intercity)):
    rame(p,VOIES[i],a_x(VOIES[i],x),0.,m,l)
marchandises(p,VOIES[5],a_x(VOIES[5],-9.),9)
p.draw('Trains',0,0,0)


group('17  •  Métro léger sur son viaduc')
RAIL = -.75


def viaduc(x, d):
    return RAIL


p = city_parts()
v0, v1 = 0., VIADUC.long
for coupe,m in (([(-.62,.18),(-.62,-.12)],'Béton'),([(-.52,.18),(-.62,.18)][::-1],'Béton'),([(-.52,.02),(-.52,.18)][::-1],'Béton'),([(-.52,.02),(.52,.02)],'Gravillon'),
                ([(.52,.02),(.52,.18)],'Béton'),([(.52,.18),(.62,.18)],'Béton'),([(.62,.18),(.62,-.12)],'Béton'),
                ([(.62,-.12),(.34,-.2),(.26,-.42),(-.26,-.42),(-.34,-.2),(-.62,-.12)],'Béton')):
    ruban(p,VIADUC,v0,v1,coupe,m,viaduc,.8)
for u in (-.36,-.14,.14,.36):
    ruban(p,VIADUC,v0,v1,[(u-.013,.05),(u+.013,.05)],'Acier',viaduc,.9)
s = 1.6
while s < v1:
    x, d, h = VIADUC.at(s)
    fond = (EAU-.5 if sud(x) < d < nord(x) else BAS if nord(x) <= d < nord(x,PROM) else haut(x,d)-.4)
    q = Repere(p,x,d,0.,h)
    if fond < RAIL-.8:
        rings(q,[[(u*.13*k,v*.24*k,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((fond,1.),(RAIL-1.,1.),(RAIL-.42,1.5))],'Béton')
    for e in (-1,1):
        q.vertical(0.,.57*e,RAIL+.15,RAIL+1.1,.014,'Acier',n=4)
    q.tube((0,-.57,RAIL+1.06),(0,.57,RAIL+1.06),.012,'Acier',n=4)
    s += 3.
rame(p,VIADUC,34.,.25,(1.3,.86,1.3),tec,viaduc,.2,z0=.06)
p.draw('Viaduc du métro',0,0,0)


group('18  •  La ville et les terrils')
def pointe(x, d, top):
    """The height that brings a tip at (x, d) to a line of the frame."""
    return lens.at(0.,top,d)[1]-town.ground(x,d)


for u,t0,t1,art in ((3.4,.444,.398,dict(spires=1,wall='stone',head='spire',nave=.8)), (12.2,.452,.401,dict(spires=2,wall='brick',head='spire',nave=.8)),
                    (19.4,.446,.404,dict(spires=1,wall='brick',head='needle',nave=.8)), (-21.6,.458,.411,dict(spires=1,wall='brick',head='needle',nave=.8))):
    x, d = town.spot(u,t0)
    town.put(bd.church(pointe(x,d,t1),**art),x,d,.6,flood=.3)
x, d = town.spot(13.4,.484)
town.put(bd.stadium(6.4,4.8,1.7,tone='2f3136',roof='f1eee8'),x,d,.3,name='Stade du Pays de Charleroi')
# The Université du Travail with its slate-capped corner towers, and the Palais des Beaux-Arts on the Place du Manège
for u in (-9.2,-6.9):
    x, d = town.spot(u,.4655)
    town.put(bd.tower(pointe(x,d,.42),.85,wall='brick',trim='stone',head='pyramid',cap='slate',clock=False),x,d,EST)
x, d = town.spot(-14.3,.4365)
town.put(bd.headframe(pointe(x,d,.392),tone='6e2f27'),x,d,.35,name='Châssis à molettes du Martinet')


def haut_fourneau(h):
    """A blast furnace: the shaft in its frame, the inclined hoist, the downcomer and three hot stoves."""
    b = city_parts()
    lathe(b,0,0,[(0,.15*h),(.12*h,.18*h),(.5*h,.14*h),(.72*h,.09*h),(.86*h,.09*h)],'43322d',10)
    for a in (-.2,.2):
        for c in (-.17,.17):
            b.tube((a*h,c*h,0),(a*.8*h,c*.8*h,.9*h),.02*h,'5a4238',n=4)
    for i in range(5):
        b.block(0,0,h*(.2+.17*i),h*(.46-.035*i),h*(.4-.03*i),.018*h,'66503f')
    b.tube((-.85*h,-.05*h,0),(-.04*h,-.05*h,.98*h),.034*h,'5a4238',n=4)
    b.tube((0,0,.96*h),(.36*h,0,.7*h),.035*h,'87766b',n=6)
    b.tube((.36*h,0,.7*h),(.36*h,0,.3*h),.06*h,'87766b',n=8)
    for i in range(3):
        lathe(b,(.58+.19*i)*h,.04*h,[(0,.075*h),(.6*h,.075*h),(.635*h,.066*h),(.66*h,.045*h),(.672*h,.01*h)],'93867c',12)
    return b


# The last steelworks, the furnace kept as a monument and the empty cooling tower of Monceau
for u,t,t1,vapeur in ((-15.9,.4255,.391,0.),(-18.3,.424,.386,3.),(-20.4,.4235,.389,0.),(-23.6,.424,.387,2.6)):
    x, d = town.spot(u,t)
    town.put(bd.chimney(pointe(x,d,t1),steam=vapeur),x,d,0.)
x, d = town.spot(-17.1,.4275)
town.put(haut_fourneau(pointe(x,d,.3775)),x,d,.15,name='Haut fourneau 4')
x, d = town.spot(-22.,.4265)
town.put(bd.cooling_tower(pointe(x,d,.382)),x,d,0.,name='Tour de Monceau')
for u,t,w in ((-19.6,.4285,8.),(-14.9,.4262,6.)):
    x, d = town.spot(u,t)
    town.put(bd.hall(2.2,w,1.1,naves=3,wall='a8a29a',roof='76848b'),x,d,1.5)
PIGES = -13.9,-4.9                       # the heap stands inside the town, between these two lines of sight


def bati(x, d):
    """Where the kit may build: on the plateau, and not on the spoil heap."""
    if d < nord(x,BORD+.8):
        return False
    u = lens.see(x,d,town.base(d))[0]
    return not (PIGES[0] < u < PIGES[1] and 37.+.9*abs(u+9.4) < d < 66.)


town.avenue([(-9.6,14.),(-12.6,27.),(-19.5,52.),(-29.,104.)],1.25)
town.avenue([(12.6,13.),(17.4,28.),(22.6,52.),(31.,104.)],1.25)
town.avenue([(-40.,29.),(-12.6,27.),(3.,31.),(17.4,28.),(40.,35.)],1.1)


def quartier(x, d):
    """Works in the west, some blocks of flats, brick terraces and small parks everywhere else."""
    t = (sin(12.9*x+78.2*d)*43758.5)%1.
    if (7.3*t)%1. < .1:
        return 'park'
    if x < -12. and d > 58.:
        return 'industry' if t < .5 else 'old'
    if 38. < d < 60. and abs(x) > 10. and t < .16:
        return 'estate'
    return 'quarter' if t < (.7 if d < 30. else .3) else 'old' if t < .86 or d < 24. else 'villas'


town.fill(quartier,where=bati,fit=True,lamps=4,
          walls=('b0614a','9a5341','c98a63','e6d8bd','a8543f','d8c8a4','8f5445','cfc9bd'),roofs=('5d6672','4f5863','8a4f40','6b7584','a35a43','565d68'),
          floors=(3,3,4,2),slabs=(4,5),leafy=1.5,lit=.34,trees=('4d6638','6b8245','3c5736','7f8f4d'))
town.stats()
terre = dict(rock=('5b535c','3d3843'),cover=('47593a','70824a'),rugged=.42,snow=None,soft=False)
bd.mountains('Terril des Piges',[(-34.,0.),(-14.3,0.),(-13.2,.5),(-11.4,1.9),(-10.1,2.85),(-9.3,3.),(-8.5,2.75),(-7.2,1.75),(-5.6,.55),(-4.6,0.),(34.,0.)],57.,.4315,haze=.07,treeline=.66,canopy=.05,
             seed=4,detail=.75,**terre)
bd.mountains('Terrils de Lodelinsart',[(-34.,.3),(-6.,.5),(-3.4,.9),(-1.2,2.35),(-.1,2.7),(.9,2.5),(2.4,1.35),(3.9,1.2),(5.4,1.75),(6.4,1.8),(8.4,.8),(11.,.5),(34.,.4)],122.,.4225,haze=.26,treeline=.62,
             canopy=.04,seed=9,detail=.62,**terre)
bd.mountains('Terrils de Gilly',[(-34.,.9),(-26.,1.),(-21.5,1.9),(-19.8,2.1),(-17.,1.1),(-8.,.7),(8.,.8),(10.6,1.3),(13.,2.75),(14.1,3.),(15.2,2.7),(17.,1.5),(19.4,1.3),(21.6,2.2),(22.8,2.25),(25.,1.2),(34.,.8)],
             152.,.421,haze=.38,treeline=.6,seed=14,detail=.58,**terre)
bd.hills('Fagne et Condroz',[(-34.,1.3),(-26.,1.6),(-17.,1.35),(-9.,1.7),(-3.,1.5),(5.,1.75),(12.,1.5),(19.,1.8),(27.,1.5),(34.,1.7)],190.,.4195,haze=.47,seed=5,detail=.6)


group('19  •  Place de la gare')
QUAI_GARE = Voie([(x,sud(x,3.2)) for x in range(-36,37,3)])
SQ = min(QUAI_GARE.s,key=lambda t: abs(QUAI_GARE.at(t)[0]-PONT.at(2.8)[0]))
p = city_parts()
rue(p,QUAI_GARE,0.,QUAI_GARE.long,.8,.36)
ruban(p,PONT,3.6,SA,[(-.86,.044),(.86,.044)],'Asphalte',plat)
for e in (-1,1):
    ruban(p,PONT,3.6,SA,[(.86,.09),(1.34,.09)] if e > 0 else [(-1.34,.09),(-.86,.09)],'Dalles',plat)
p.draw('Quai de la Gare du Sud',0,0,0)
libre(QUAI_GARE,2.4)
nappe('Road bed',[-14.+.8*i for i in range(37)],lambda x: sud(x,11.3),lambda x: sud(x,4.38),lambda x,d: QUAI+.03,'Dalles',8)


def bus(p, x, y, a, z=QUAI+.05):
    """An articulated bus in yellow and red."""
    q = Repere(p,x,y,z,a)
    for u,l in ((-.72,1.2),(.66,1.36)):
        q.block(u,0,.24,l,.36,.32,'f0c02f')
        q.block(u,0,.33,l+.008,.368,.13,'Vitre claire')
        q.block(u,0,.13,l+.006,.366,.07,'c23b2e')
        q.block(u,0,.41,l-.1,.3,.05,'d9d5ca')
    q.block(-.07,0,.24,.14,.32,.28,'3b4148')
    for u in (-1.05,-.35,1.05,.3):
        for s in (-1,1):
            q.tube((u,s*.13,.07),(u,s*.19,.07),.07,'Fer',n=8)


def voiture(p, x, y, a, teinte, z=QUAI+.03, taxi=False):
    """A car with its nose along u."""
    q = Repere(p,x,y,z,a)
    q.block(0,0,.13,.6,.25,.13,teinte)
    rings(q,[[(u*s+.02,v*t,w) for u,v in ((-.2,-.115),(.17,-.115),(.17,.115),(-.2,.115))] for w,s,t in ((.195,1.05,1.),(.29,.76,.86))],'smoke')
    q.block(0,0,.293,.27,.19,.012,teinte)
    if taxi:
        q.block(0,0,.32,.05,.12,.04,'honey')
    for u in (-.19,.19):
        for s in (-1,1):
            q.tube((u,s*.09,.06),(u,s*.132,.06),.062,'Fer',n=8)
    for s in (-1,1):
        q.block(.302,s*.085,.14,.012,.05,.03,'opal')
        q.block(-.302,s*.09,.15,.012,.045,.03,'b43020')


def au_sud(x, o):
    """A place o metres behind the southern bank, with the bearing of the river."""
    return x, sud(x,o), atan2(.33+.004*x,1.)


laques = ('d6d9da','2c333b','8d3b34','5f7384','c7c2b6','3e4a44','d6d9da','55585c','b9862f')
r = Random(6001)
p = city_parts()
for i,x0 in enumerate((-3.4,-6.4,-9.4)):
    # Three bays of the bus station with their shelters
    x, d, h = au_sud(x0,8.)
    q = Repere(p,x,d,QUAI+.03,h+.5)
    q.block(0,0,.05,3.3,.52,.1,'Pierre bleue claire')
    for u in (-1.2,0.,1.2):
        q.vertical(u,.12,.1,.76,.022,'Acier',n=5)
    q.block(0,0,.78,3.,.6,.045,'f1ece0')
    q.block(0,0,.75,2.8,.44,.014,'honey')
    for u in (-.62,.62):
        q.block(u,.15,.44,1.1,.012,.42,'cool')
        q.block(u,0,.24,.8,.14,.03,'Bois')
    if i != 1:
        bus(p,x+.46*sin(h+.5),d-.46*cos(h+.5),h+.5+pi*(i > 1))
for i in range(3):
    x, d, h = au_sud(1.4+.95*i,5.05)
    voiture(p,x,d,h,'22262b' if i else 'e8e6df',QUAI+.05,True)
def trafic(voie, s0, s1, u, part, pas, haut):
    s = s0
    while s < s1:
        for k in (-1,1):
            if r.random() < part:
                x, d, h = voie.at(s+r.uniform(0.,.5*pas),u*k)
                voiture(p,x,d,h+(0. if k > 0 else pi),r.choice(laques),haut(x,d)+.03)
        s += pas
trafic(QUAI_GARE,1.,QUAI_GARE.long-1.,.4,.36,1.7,plat)
trafic(PONT,SA-1.6,SB-.4,.42,.45,1.7,lambda x,d: tablier(x,d)-.03)
trafic(TIROU,.6,24.,.42,.5,1.5,plat)
x, d, h = QUAI_GARE.at(SQ+7.5,-.4)
bus(p,x,d,h+pi)
x, d, h = PONT.at(SA+7.,.42)
bus(p,x,d,h,tablier(x,d)+.01)
for i in range(22):
    for o in (5.7,7.1):
        x, d, h = au_sud(-22.6+.42*i,o)
        if r.random() < .72 and plots.fits(x,d,.6,.34,h+pi/2):
            voiture(p,x,d,h+pi/2*(1 if o > 6 else -1),r.choice(laques))
p.draw('Circulation',0,0,0)
# Rows of brick houses on the southern bank: left of the viaduct, right of the station and beyond the tracks
def berge_sud(o, x0, x1, pas=2.):
    n = max(1,round(abs(x1-x0)/pas))
    return [(x0+(x1-x0)*i/n,sud(x0+(x1-x0)*i/n,o)) for i in range(n+1)]


rangee('Rue de la Villette',51,berge_sud(8.4,15.6,34.),n=(2,3,3),etage=.72)
rangee('Quai de Flandre',52,berge_sud(8.2,-34.,-16.8),n=(2,3,2),etage=.72)
rangee('Rue des Ateliers',53,berge_sud(27.4,-34.,34.),n=(2,2,3),etage=.74,trous=.1)


group('20  •  Péniches')
surface('Écume','b4cdc9',.5)


def peniche(q, L, coque, charge):
    """A river barge, deep in the water, with the wheelhouse aft."""
    b = .062*L if L > 6 else .078*L
    plan = [(-.5,-.62),(-.485,-.92),(-.44,-1.),(.4,-1.),(.455,-.74),(.49,-.3),(.49,.3),(.455,.74),(.4,1.),(-.44,1.),(-.485,.92),(-.5,.62)]
    for z0,z1,k0,k1,m in ((-.12,.2,.95,1.,coque),(.2,.27,1.01,1.01,'e8e2d2')):
        rings(q,[[(u*L*k,v*b*k,h) for u,v in plan] for h,k in ((z0,k0),(z1,k1))],m)
    q.block(-.005*L,0,.3,.7*L,1.62*b,.1,'3d4247')
    if charge:
        for i in range(8):
            lathe(q,L*(-.3+.084*i),0,[(.33,1.35*b),(.33+.034*L,.02)],charge,9,.3*i,stretch=.56)
    else:
        for i in range(9):
            q.block(L*(-.305+.075*i),0,.38,.07*L,1.6*b,.06,'7d868b')
    q.block(-.425*L,0,.36,.105*L,1.5*b,.24,'efe9dc')
    q.block(-.41*L,0,.6,.055*L,1.16*b,.3,'efe9dc')
    q.block(-.41*L,0,.64,.058*L,1.18*b,.13,'Vitre claire')
    q.block(-.41*L,0,.765,.07*L,1.34*b,.03,coque)
    q.vertical(.43*L,0,.25,.78,.012,'Fer',n=4)
    q.vertical(-.47*L,0,.4,.86,.01,'Fer',n=4)
    q.block(-.487*L,0,.8,.03*L,.01,.12,'c9a227')


def sillage(q, L, b=.08):
    """Two flat bow waves and a line of foam astern."""
    for s in (-1,1):
        for e,z in (([(.5,.1),(.46,.6),(-.35,2.6),(-.36,2.4)],.024),([(-.5,.35),(-.52,.62),(-1.15,1.05),(-1.12,.84)],.022)):
            v = [(u*L,s*w*b*L,z) for u,w in e]
            q.face(v if s > 0 else v[::-1],'Écume')
    q.face([(-.98*L,-.12*b*L,.02),(-.5*L,-.25*b*L,.02),(-.5*L,.25*b*L,.02),(-.86*L,.14*b*L,.02)],'Écume')


def sur_eau(x, o):
    """A place in the river, o metres from the northern bank."""
    return x, nord(x,-o), EAU, atan2(.33+.005*x,1.)


p = city_parts()
for x,o,L,coque,charge,sens,route in ((-9.2,5.,7.2,'2f4b46','4a4440',0.,True), (8.6,1.1,6.6,'6d2f2a','8a6a4c',0.,False), (18.4,1.1,8.6,'33475c',None,0.,False),
                                      (-24.6,1.1,7.2,'3d3a38','3f3b3a',0.,False), (29.,5.4,7.,'5b3a2c','8a6a4c',pi,True)):
    x, d, z, h = sur_eau(x,o)
    q = Repere(p,x,d,z,h+sens)
    peniche(q,L,coque,charge)
    if route:
        sillage(q,L)
p.draw('Péniches',0,0,0)


group('21  •  Arbres')
crowns = Batch([foliage('Feuille '+h,h) for h in ('2f4b2d','3f6336','567f3c','739a43','95ae4e','4d7147','7ea158','a6b968','c5cb7c','375e3e','5a8241','526b45','6d8650','8b9c5c','a9b974')])
twigs, fleurs, wood = city_parts(), city_parts(), Random(1666)
tilleul, platane, marronnier, bouleau = (0,1,2,3), (1,10,3,4), (0,9,1,10), (11,12,13,14)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top."""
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


def arbre(x, d, h, spread=1., shade=tilleul, sprigs=16, n=8, leaf=.95, z=None):
    z = haut(x,d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def massif(e0, e1, n0, n1, teintes, count):
    """A bed of flowers on the terrace, set out on the compass grid."""
    for _ in range(count):
        x, d = grille(wood.uniform(e0,e1),wood.uniform(n0,n1))
        r, t = wood.uniform(.04,.075), wood.uniform(0.,tau)
        for i in range(3):
            a = t+tau*i/3
            fleurs.face([(x,d,.16),(x+r*cos(a-.5),d+r*sin(a-.5),.2),(x+1.3*r*cos(a),d+1.3*r*sin(a),.26),(x+r*cos(a+.5),d+r*sin(a+.5),.2)],teintes[0] if i else wood.choice(teintes[1:]))


def planter():
    """Draw the trees made so far."""
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def plante(x, d, h, libre=.6, **look):
    """A tree where nothing else stands."""
    if plots.fits(x,d,libre,libre):
        plots.reserve(x,d,libre,libre)
        arbre(x,d,h,**look)


# Gardens on the slope below the town hall, and between the terraces
for x,d,h in ((-7.9,1.6,1.5),(-7.5,-.9,1.4),(-6.1,-3.,1.4),(-5.1,-4.6,1.3),(-3.8,-5.6,1.2),(-2.,-4.4,1.2),(-.6,-3.2,1.2),(-7.9,-3.,1.5),(-6.7,-4.8,1.4),(-2.7,-5.4,1.1)):
    arbre(x,d,h*wood.uniform(.9,1.1),1.08,wood.choice((tilleul,marronnier,platane)))
for i in range(7):
    arbre(*grille(6.7+1.15*i,-4.5+.25*(-1)**i),wood.uniform(1.05,1.3),1.05,tilleul,14)
planter()
for _ in range(420):
    x, o = wood.uniform(-25.,26.), wood.choice((wood.uniform(11.,11.8),wood.uniform(13.9,14.7),wood.uniform(16.6,18.4),wood.uniform(9.,17.)))
    plante(x,nord(x,o),wood.uniform(1.1,1.7),.62,shade=wood.choice((tilleul,marronnier,platane,bouleau)),sprigs=13)
planter()
for e0,e1 in ((-6.2,-3.9),(-1.4,.7),(1.3,3.3)):
    for n0,n1 in ((-7.35,-6.95),(-5.75,-5.35)):
        massif(e0+.1,e1-.1,n0,n1,('4f7a3a','d8452f','f0c02f','f2ede0'),70)
fleurs.draw('Terrace flowers • Hôtel de ville',0,0,0)
# Along the northern quay and the boulevard
for i in range(26):
    x = -31.+2.5*i
    if abs(x-B[0]) > 2.:
        arbre(x,nord(x,1.86),wood.uniform(1.05,1.3),.95,tilleul,13)
for i in range(9):
    x = -8.2+2.1*i
    for o in (5.3,7.95):
        if abs(x-PONT.at(PONT.long)[0]) > 1.5:
            plante(x,nord(x,o),wood.uniform(1.2,1.5),.3,shade=platane,sprigs=14)
planter()
# Station square, the banks beside it and the far side of the tracks
for x,o in ((-16.8,9.9),(-18.6,10.6),(-17.9,8.7),(-19.9,9.2),(-1.9,5.4),(-4.9,5.3),(-7.9,5.3),(-10.8,5.4),(-12.2,7.4),(-12.6,10.2),(-1.2,10.2),(-4.6,10.7),(-8.,10.7)):
    x, d, _ = au_sud(x,o)
    arbre(x,d,wood.uniform(1.7,2.1),1.08,wood.choice((platane,tilleul)),19)
for _ in range(230):
    x, o = (wood.uniform(15.4,29.) if wood.random() < .5 else wood.uniform(-30.,-16.6)), wood.uniform(4.6,11.2)
    x, d, _ = au_sud(x,o)
    plante(x,d,wood.uniform(1.4,2.2),.8,shade=wood.choice((platane,tilleul,marronnier,bouleau)),sprigs=17)
planter()
for _ in range(260):
    x, o = wood.uniform(-26.,30.), wood.uniform(24.2,34.)
    x, d, _ = au_sud(x,o)
    plante(x,d,wood.uniform(1.6,2.5),.85,shade=wood.choice((platane,tilleul,marronnier,bouleau)),sprigs=16)
planter()


group('22  •  Passants et lumières')
r = Random(1603)
tenues = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


def le_long(voie, s0, s1, u, count, haut):
    out = []
    for _ in range(count):
        x, d, _ = voie.at(r.uniform(s0,s1),r.choice((-1,1))*(u+r.uniform(-.1,.1)))
        out.append((x,d,haut(x,d),r.choice((1,1,2,2,3))))
    return out


pas = le_long(QUAI_GARE,18.,56.,1.,26,lambda x,d: QUAI+.09)+le_long(PONT,SA,SB,1.1,14,lambda x,d: tablier(x,d)+.07)
pas += [(*au_sud(r.uniform(-12.,3.),r.uniform(4.9,11.))[:2],QUAI+.05,r.choice((1,2,2,3))) for _ in range(46)]
for o,x0,x1 in ((11.75,-11.,16.),(15.35,-15.,18.),(19.65,-18.,20.)):
    pas += [(*au_sud(r.uniform(x0,x1),o+r.uniform(-.3,.3))[:2],QUAI+.26,r.choice((1,1,2,3))) for _ in range(22)]
strollers('Voyageurs',7,pas,tenues,.36)
pas = le_long(MONTAGNE,.5,MONTAGNE.long,.2,26,lambda x,d: sol(x,d)+.07)+le_long(TIROU,0.,14.,1.1,12,lambda x,d: QUAI+.09)
pas += [(x,nord(x,r.uniform(.3,.95)),BAS+.01,r.choice((1,2,2,3))) for x in [r.uniform(-26.,26.) for _ in range(34)]]
pas += [(x,nord(x,r.uniform(1.5,2.2)),QUAI+.02,r.choice((1,2,2,3))) for x in [r.uniform(-26.,26.) for _ in range(34)]]
pas += [(*grille(r.uniform(-5.4,3.),r.uniform(-6.6,-4.2)),.02,r.choice((1,2,2,3))) for _ in range(16)]
strollers('Carolos',8,pas,tenues,.32)
lueurs, p = [], city_parts()


def lampadaire(x, d, z=QUAI, h=1.15, k=0.):
    """A street lamp. k gives it a real light."""
    p.vertical(x,d,z,z+h-.1,.02,'Fer',.013,n=5)
    p.vertical(x,d,z,z+.12,.04,'Fer',n=5)
    p.vertical(x,d,z+h-.12,z+h-.02,.045,'Lanterne',.065,n=6)
    p.vertical(x,d,z+h-.02,z+h+.03,.08,'Fer',.02,n=6)
    if k:
        lueurs.append((x,d,z+h-.1,k))


for i in range(6):
    for e in (-1,1):
        x, d, _ = PONT.at(SA+.5+(PORTEE-1.)*i/5,1.2*e)
        lampadaire(x,d,tablier(x,d)+.06,1.05,1. if (i+(e > 0))%2 else 0.)
for i in range(21):
    x = -30.+3.*i
    if abs(x-A[0]) > 2.4:
        lampadaire(x,sud(x,.75),QUAI,1.2,1.3 if i%2 == 0 and abs(x) < 24 else 0.)
    if abs(x-B[0]) > 1.6:
        lampadaire(x,nord(x,1.5),QUAI+.05,1.,1.1 if i%2 and abs(x) < 25 else 0.)
s, e = .6, 1
while s < MONTAGNE.long:
    x, d, _ = MONTAGNE.at(s,.56*e)
    lampadaire(x,d,sol(x,d)+.06,.85,.8 if e > 0 else 0.)
    s, e = s+1.7, -e
for i in range(12):
    x, d, _ = TIROU.at(.9+2.6*i,1.02*(-1)**i)
    lampadaire(x,d,QUAI+.08,1.1,1. if i < 4 else 0.)
for x,o in ((-2.6,6.6),(-6.6,6.4),(-10.4,6.6),(-11.4,9.8),(-3.2,10.4),(-7.4,10.4),(1.2,5.5),(9.4,5.6),(13.4,5.8)):
    x, d, _ = au_sud(x,o)
    lampadaire(x,d,QUAI+.03,1.35,1.4)
for x,o in ((2.6,11.75),(8.,11.75),(-6.,15.35),(6.,15.35),(12.,15.35),(-2.,19.65),(10.,19.65)):
    x, d, _ = au_sud(x,o)
    lueurs.append((x,d,QUAI+.96,1.1))
lueurs.append((*RG,QUAI+1.7,2.))
for u,v in ((-5.4,-4.2),(-2.8,-4.4),(-.6,-4.4),(1.6,-4.3)):
    lampadaire(*grille(u,v),0.,.9,.8)
p.draw('Lampadaires',0,0,0)
for x,d,z,k in lueurs:
    lamp('Lampadaire • lumière',xyz(x,d,z),38.*k,.1,'ffc47c')
# Floodlights on the belfry, the town hall and the church
T = grille(-2.62,-2.62)
for (u,v),z0,z1,k in (((-3.4,-6.6),.6,5.6,150.),((-6.6,-3.4),.6,5.6,110.),((-3.2,-5.2),3.4,9.2,80.)):
    lamp('Beffroi • projecteur',xyz(*grille(u,v),z0),k,.4,'ffe0b0',xyz(*T,z1))
for u in (-.6,1.8):
    lamp('Hôtel de ville • projecteur',xyz(*grille(u,-5.8),.4),60.,.5,'ffcf98',xyz(*grille(u,-3.4),2.))
x, d = grille(11.3,-3.8)
lamp('Coupole • projecteur',xyz(x-1.2,d-1.4,3.),70.,.5,'d8f0e4',xyz(*grille(11.3,-.6),4.2))
