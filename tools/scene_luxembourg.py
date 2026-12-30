"""Luxembourg. The gorge of the Alzette with Grund and Neumünster Abbey, seen from above the edge of the Plateau du
Saint-Esprit towards the north-east (bearing 40 degrees).

The order from left to right is the real one: red bridge (354), St Michael's (16), Fort Thüngen (24), museum (26),
Philharmonie (29), Bock (30), St John's (34), abbey (40), Rham plateau (66). The bridge, the Kirchberg and the viaduct
stand nearer and larger than they are, and the bends of the river are simplified. Both churches have their choir in the east.
Plain or from memory: towers and doors of the churches, the abbey's portal and side wing, openings of the castle bridge,
towers and barracks of the Rham, gardens, square and fountain, office towers, wind turbines and all lighting.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from hillside import TreeSpan, aim_camera, color, foliage, key, moments

plongee, recul = radians(15.), 190.
aim_camera(xyz(0.,-recul*cos(plongee),3.6+recul*sin(plongee)),15.,480.)
sc['orbit_target'] = tuple(xyz(0.,-3.,2.))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, lathe, polygon, rings, tricolour

sort = Random(963)

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit blanc','fbf6ea','e6decd'), ('Enduit crème','f6e9cc','dfcca4'), ('Enduit beurre','f1dca6','d8bd80'), ('Enduit rose','ecccb6','d3a991'),
        ('Enduit gris','dedad0','bfb9ac'), ('Enduit bleu','ccd7da','a8b7bc'), ('Enduit ocre','dfb97c','c1965b'), ('Enduit vert','d3d9c2','b0ba9c'),
        ('Neumünster','f3e2b4','e0c88f'), ('Grès','dfc696','ba9c6e'), ('Grès clair','ecdcb8','d0ba8f'), ('Pierre','cbbda4','a59780'), ('Dalles','cfc4b1','aca08c'),
        ('Terre','8a6b4a','664b32'), ('Gravier','d9c7a3','b9a47c'), ('Béton','c5c0b6','a29c91'), ('Calcaire','eee2c8','d6c7a6'), ('Asphalte','7d7a77','64615f')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.7),.012))
for name,tone,shade,course in (('Muraille','d3b888','a98d61',.2), ('Muraille grise','bfb096','93856d',.2), ('Muret','b9a98b','8c7d63',.13),
                               ('Pavé','b0a594','8a7f6f',.12), ('Pavé clair','cdc1ac','aa9d87',.13)):
    city_bond(surface(name,tone,.84,texture=(shade,(2.4,2.6,2.9),.018)),True,course=course)
for name,tone,shade in (('Ardoise','627182','485663'), ('Ardoise foncée','505c6c','3a4552'), ('Ardoise claire','75838f','5a6873'), ('Ardoise violette','676579','4c4a5d')):
    city_bond(surface(name,tone,.5,.04,(shade,(1.4,1.5,2.4),.01)),course=.085)
for name,tone,shade in (('Chêne','8a6a48','5f452c'), ('Planches','a8906f','7f684b')):
    surface(name,tone,.7,texture=(shade,(4.,4.,.9),.01))
surface('Lit','37564c',.6)
surface('Fer','2f3634',.45,.45)
surface('Zinc','9ea8ae',.45,.35,('7e898f',(1.2,1.2,1.8),.006))
surface('Menuiserie','f9f6ee',.5)
surface('Porte','6d4631',.6)
surface('Porte verte','33584a',.55)
surface('Or','f6b93c',.26,.6,('de9420',(3.,3.,3.),.004))
surface('Pont rouge','c23a2c',.5,.1,('9c2c22',(2.,2.,2.),.004))
surface('Écume','f4f9f7',.5)
surface('Écume légère','c9dcd9',.5)
surface('Toile','f4ead3',.8)
vitres = ('cool','smoke','cool','curtain','cool','honey','smoke','curtain','amber','cool')


# --- Geometry --------------------------------------------------------------------------------------------------------
class Lieu(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from it, w up."""
    def __init__(self, dans, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.dans, self.at, self.turn = dans, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def point(self, u, v, w=0.):
        """From local metres to the scene."""
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.dans.point(*p) if isinstance(self.dans,Lieu) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.dans.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def carre(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def disque(f, u, y, z, r, m, n=14):
    f.face([(u+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n)],m)


def cotes(q, w, l, tous=False):
    """The walls of a block of w x l that the camera sees: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f = Lieu(q,0,0,0,k*pi/2)
        a, b = f.point(0,0), f.point(0,1)
        if tous or b[1]-a[1] > .05*hypot(b[0]-a[0],b[1]-a[1]):
            yield k, f, (l if k%2 else w), -(w if k%2 else l)/2


def tourne(q, pts, m, dedans):
    """A face whose normal points away from the inner point."""
    a, b, c, i = (Vector(p) for p in (*pts[:3],dedans))
    q.face(pts if (b-a).cross(c-a).dot(a-i) > 0 else pts[::-1],m)


def doux(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def lisse(points, pas_):
    """Even samples of a smooth line through the points."""
    n, fin = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fin.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                 +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(p[0]))))
    fin.append(tuple(points[-1]))
    out, reste = [], 0.
    for p,q in zip(fin,fin[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while reste < l:
            out.append(tuple(a+reste/l*(b-a) for a,b in zip(p,q)))
            reste += pas_
        reste -= l
    return out+[fin[-1]]


def parallele(points, o):
    """The line o metres to the left of a line."""
    n, out = len(points), []
    for i,p in enumerate(points):
        a, b = points[max(0,i-1)], points[min(n-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        k = o(p[1]) if callable(o) else o
        out.append((p[0]-(b[1]-a[1])/l*k,p[1]+(b[0]-a[0])/l*k))
    return out


def pas(line, step, start=None):
    """Points and headings at a regular distance along a line."""
    out, reste = [], step/2 if start is None else start
    for p,q in zip(line,line[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while reste < l:
            t = reste/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            reste += step
        reste -= l
    return out


def a_cote(x, d, a, o):
    """o metres to the left of a line with heading a."""
    return x-o*sin(a), d+o*cos(a)


# ---------------------------------------------------------------------------------------------------------------------
group('08  •  Vallée de l’Alzette')
vale = bd.City('Vallée de l’Alzette',963,near=0.,far=112.,top=.424,level=0.,turn=.38,shrink=.3,cell=(6.6,5.4),storey=.46,pitch=.3,
               street=.1,warp=.2,haze=(.02,.46),sky=.1,paint=64.,start=16.)
lens = vale.lens
_d = np.linspace(-84.,112.,600)
_z, _k = np.array([vale.base(d) for d in _d]), np.array([vale.size(d) for d in _d])


def fond(d):
    """The valley floor, level in front and falling away behind the abbey."""
    return np.interp(d,_d,_z)


def taille(d):
    return np.interp(d,_d,_k)


def au_fond(u, haut):
    """The place on the valley floor that appears at u and haut in the frame."""
    a, b = -84., vale.far
    for _ in range(40):
        d = (a+b)/2
        a, b = (d,b) if lens.see(0.,d,vale.base(d))[1] > haut else (a,d)
    return u/lens.scale(d,vale.base(d)), d


def selon(*points):
    """A smooth function of depth through (d, value) points."""
    line = lisse(points,.4)
    ds, vs = np.array([p[0] for p in line]), np.array([p[1] for p in line])
    return lambda d: np.interp(d,ds,vs)


# The Alzette as it appears in the frame, from the viewer downstream. It comes from the right, passes under the bridge
# of Grund and bends to the right again at the foot of the Bock.
AXE = lisse([au_fond(*p) for p in ((24.5,1.30),(21.,1.17),(17.2,1.07),(12.8,.98),(8.4,.905),(4.3,.852),(.6,.808),(-2.6,.768),(-5.1,.728),(-7.,.69),(-8.2,.655),(-8.8,.622),
                                   (-8.7,.597),(-8.1,.573),(-6.6,.551),(-3.8,.533),(.4,.521),(5.4,.511),(11.,.502),(18.,.493),(27.,.484))],.4)
DEMI = 1.72                                                         # half the width of the river
GAUCHE, DROITE = parallele(AXE,DEMI), parallele(AXE,-DEMI)
NIVEAU, CHUTE = -.62, .3                                            # water above the weir, and its fall


def en_x(line):
    ds = np.maximum.accumulate(np.array([p[1] for p in line]))
    xs = np.array([p[0] for p in line])
    return lambda d: np.interp(d,ds,xs)


rive_g, rive_d = en_x(GAUCHE), en_x(DROITE)
# The upper town ends at a rampart on the left, the Rham plateau at a wall on the right. Below them lie the slopes.
bord_g = selon((-84.,-22.6),(-60.,-20.6),(-38.,-18.7),(-24.,-18.),(-14.,-17.8),(-6.,-17.),(0.,-15.2),(4.4,-12.6),(8.,-11.),(10.,-11.4),(13.,-13.),(20.,-18.))
haut_g = selon((-84.,6.6),(-56.,6.4),(-38.,6.),(-20.,5.2),(-8.,4.7),(0.,4.3),(8.,3.8),(14.,3.4),(24.,2.6))
pied_d = selon((-84.,27.),(-56.,20.4),(-42.,17.6),(-30.,14.8),(-19.,12.2),(-9.,10.5),(0.,9.9),(6.,10.5),(9.,11.4),(20.,16.))
bord_d = selon((-84.,35.),(-56.,27.),(-42.,23.4),(-30.,20.),(-19.,17.),(-9.,15.),(-1.,14.1),(5.,14.7),(9.,16.2),(20.,22.))
haut_d = selon((-84.,6.6),(-42.,6.2),(-20.,5.7),(-8.,5.2),(0.,4.8),(8.,4.2),(14.,3.7),(24.,2.8))
FIN = 8.6                                                           # behind this depth the ground is one piece
# Terraces: share of the way from the river to the wall, and share of the height of the wall's foot.
GRADINS_G = ((.13,.18),(.31,.38),(.49,.58),(.67,.79),(.84,1.))
GRADINS_D = ((.0,.24),(.27,.5),(.52,.76),(.77,1.))
MUR_G, MUR_D = .58, .74


def ravin_g(d):
    """The terraces die out towards the ravine under the castle bridge."""
    return 1.-doux((np.asarray(d,float)-.4)/4.6)


def ravin_d(d):
    """On the right they end where the valley opens behind the Rham."""
    return 1.-doux((np.asarray(d,float)-2.6)/4.2)


def ville(x, d):
    """Ground of the upper town. Its back falls towards the Pfaffenthal on the left."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    return haut_g(d)-1.7*doux((d+1.)/7.)*doux((-15.6-x)/4.)


def rham(x, d):
    """Ground of the Rham plateau, which ends behind its corner tower."""
    f = fond(d)
    return f+(haut_d(d)-f)*ravin_d(d)


def bute(k, d):
    """The terraces are not quite parallel."""
    return .022*np.sin(.23*d+1.7*k)+.012*np.sin(.61*d+2.9*k)


def ligne_g(k):
    t = GRADINS_G[k][0]
    return lambda d: rive_g(d)-.3+(bord_g(d)-rive_g(d)+.3)*(t+bute(k,d))


def ligne_d(k):
    t = GRADINS_D[k][0]
    return lambda d: pied_d(d)+(bord_d(d)-pied_d(d))*(t+bute(k+5,d)*(k > 0))


def plat(d):
    return np.minimum(0.,fond(d))


def etage_g(k, d):
    return plat(d)+((GRADINS_G[k][1]*MUR_G*haut_g(d))*ravin_g(d) if k >= 0 else 0.)


def etage_d(k, d):
    return .04+plat(d)+((GRADINS_D[k][1]*MUR_D*haut_d(d))*ravin_d(d) if k >= 0 else 0.)


def lointain(x, d):
    """The ground behind the abbey: the valley of Clausen, the Kirchberg and the hills beside it."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    z = fond(d)
    u = x*recul/((d-lens.d)*lens.c-(z-lens.z)*lens.s)
    def nappe(haut0, d0, haut1, d1):
        """A plateau that shows at haut0 in the frame at depth d0 and at haut1 at depth d1."""
        haut = haut0+(haut1-haut0)*np.clip((d-d0)/(d1-d0),-.6,1.)
        v, a = (.5-haut)*lens.rise, d-lens.d
        return lens.z+a*(v*lens.c-recul*lens.s)/(recul*lens.c+v*lens.s)
    onde = .5*np.sin(.23*x+.17*d)+.3*np.sin(.41*x-.31*d+1.)
    kirchberg = doux((d-34.-2.*onde)/13.)*doux((u+15.6)/2.6)*(1.-doux((u-11.)/5.))
    z1 = np.maximum(z,z+(nappe(.4335,48.,.4225,106.)-z)*kirchberg)
    cents = doux((d-22.-2.*onde)/16.)*doux((u-7.+.06*(d-22.))/4.)
    z1 = np.maximum(z1,z+(nappe(.437,38.,.4215,100.)-z)*cents)
    limpert = doux((d-30.)/14.)*doux((-20.6-u)/1.6)
    z1 = np.maximum(z1,z+(nappe(.436,44.,.4225,106.)-z)*limpert)
    # The upper town reaches a little way back.
    return z1+(ville(x,d)-.03-z1)*doux((bord_g(d)-x)/.5+1.)*(1.-doux((d-9.4-.3*np.sin(x))/3.4))


def sol(x, d):
    """Height of the ground anywhere outside the river."""
    x, d = float(x), float(d)
    if d > FIN:
        return float(lointain(x,d))
    if x < rive_g(d):
        if x <= bord_g(d):
            return float(ville(x,d))
        k = max((i for i in range(len(GRADINS_G)) if x <= ligne_g(i)(d)),default=-1)
        return float(etage_g(k,d))
    if x <= pied_d(d):
        return .04+float(plat(d))
    if x >= bord_d(d):
        return float(rham(x,d))
    k = max((i for i in range(len(GRADINS_D)) if x >= ligne_d(i)(d)),default=-1)
    return float(etage_d(k,d))


vale.ground = sol


def prairie(name, a, b, c, haze=False):
    """Grass with darker and drier patches."""
    g = bd._Graph(surface(name,a,.92))
    fin, large = g.noise(1.,4.,(2.3,2.3,2.3)), g.noise(1.,2.,(.4,.4,.4))
    herbe = g.blend(g.node('MapRange',fin,.3,.7).outputs[0],color(b),color(a))
    herbe = g.blend(g.math('MULTIPLY',g.node('MapRange',large,.48,.68).outputs[0],.6),herbe,color(c))
    g.set(g.bs.inputs['Base Color'],herbe)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4, .05
    g.set(bump.inputs['Height'],fin)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if haze:
        bd._fade(material(name),vale.haze,vale.sky)


prairie('Prairie','8fa85a','607f3c','a9a262')
prairie('Versant','7d9650','4f6c37','95924f',True)


def bande(name, a, b, za, zb, d0, d1, m, n=1, step=.7, relief=0.):
    """Ground between the lines x = a(d) and x = b(d), a on the left, with the heights za(d) and zb(d) along them."""
    D = np.linspace(d0,d1,max(2,round((d1-d0)/step)+1))
    A, B, P, Q = (np.broadcast_to(np.asarray(f(D),float),D.shape) for f in (a,b,za,zb))
    T = np.linspace(0.,1.,n+1)
    X, Z = A+(B-A)*T[:,None], P+(Q-P)*T[:,None]
    if relief:
        Z = Z+relief*np.sin(pi*T)[:,None]*(np.sin(.9*X+.7*D)+.6*np.sin(1.7*X-1.1*D))
    return grid_mesh(name,n,len(D)-1,lambda i,j: xyz(X[i,j],D[j],Z[i,j]),m)


def profil(b, line, rows, m, sol_=None):
    """Sweep (offset to the left, height) pairs along a line. sol_(x, d) gives the ground, else it is the valley floor."""
    pied = [sol_(*p[:2]) if sol_ else float(fond(p[1])) for p in line]
    voies = [[(x,d,f+z) for (x,d),f in zip(parallele(line,o),pied)] for o,z in rows]
    for k,(p,q) in enumerate(zip(voies,voies[1:])):
        for i in range(len(line)-1):
            b.face([p[i],p[i+1],q[i+1],q[i]],m[k%len(m)] if isinstance(m,tuple) else m)


def plateau(name, a, b, ground, m, n, d0=-76., d1=FIN, step=.7):
    """Ground between x = a(d) and x = b(d) whose height is a function of the place."""
    D = np.linspace(d0,d1,round((d1-d0)/step)+1)
    X = a(D)+(b(D)-a(D))*np.linspace(0.,1.,n+1)[:,None]
    Z = ground(X,np.broadcast_to(D,X.shape))
    return grid_mesh(name,n,len(D)-1,lambda i,j: xyz(X[i,j],D[j],Z[i,j]),m)


def bord_cadre(d, s):
    return lens.x+s*(np.array([lens.reach(v) for v in np.atleast_1d(d)])+3.5)


def terrain():
    # Left bank: a path along the water, terraces, and the plateau of the upper town behind the rampart.
    n = len(GRADINS_G)
    bande('Castle hill',ligne_g(0),lambda d: rive_g(d)-.3,lambda d: .03+plat(d),plat,-76.,FIN,'Pavé clair',2)
    for k in range(n):
        gauche = ligne_g(k+1) if k+1 < n else lambda d: bord_g(d)-.05
        bande('Castle hill',gauche,ligne_g(k),lambda d,k=k: etage_g(k,d)+.05,lambda d,k=k: etage_g(k,d),-76.,FIN,'Prairie',3,.7,.02)
    plateau('Castle hill',lambda d: np.minimum(bord_cadre(d,-1),bord_g(d)-2.),lambda d: bord_g(d)+.05,ville,'Gravier',14)
    # Right bank: the floor of the gorge with Grund, the slope below the Rham and its plateau.
    bande('Castle hill',lambda d: rive_d(d)+.3,pied_d,lambda d: .04+plat(d),lambda d: .04+plat(d),-76.,FIN,'Pavé',6)
    n = len(GRADINS_D)
    for k in range(n):
        droite = ligne_d(k+1) if k+1 < n else lambda d: bord_d(d)+.05
        bande('Castle hill',ligne_d(k),droite,lambda d,k=k: etage_d(k,d),lambda d,k=k: etage_d(k,d)+.05,-76.,FIN,'Prairie',3,.7,.02)
    plateau('Castle hill',lambda d: bord_d(d)-.05,lambda d: np.maximum(bord_cadre(d,1),bord_d(d)+2.),rham,'Prairie',8)
    # The river bed, and everything behind.
    bande('Castle hill',lambda d: rive_g(d)-.1,lambda d: rive_d(d)+.1,lambda d: -1.7+plat(d),lambda d: -1.7+plat(d),-76.,FIN,'Lit',2)
    axe = np.array([p[:2] for p in AXE if 5. < p[1] < 17.])
    for name,d0,d1,step,nx in (('Castle hill',FIN-.4,14.,.3,210),('Castle hill',13.6,64.8,.8,100),('Valley • versant',63.2,112.,1.6,100)):
        m = round((d1-d0)/step)
        D = np.linspace(d0,d1,m+1)
        W = np.array([lens.reach(d) for d in D])+3.
        def sommet(i, j):
            x = lens.x+(2*i/nx-1)*W[j]
            z = float(lointain(x,D[j]))
            if d0 < 10. and D[j] < 13.6 and np.hypot(axe[:,0]-x,axe[:,1]-D[j]).min() < DEMI+.02:
                z -= 5.
            return xyz(x,D[j],z-(.03 if d0 < 10. else .05 if d0 < 60. else .09))    # the nearer sheet lies on top
        grid_mesh(name,nx,m,sommet,'Versant')


terrain()


def murs_de_terrasse():
    b = city_parts()
    D = np.linspace(-72.,FIN-.1,170)
    for k in range(len(GRADINS_G)):
        x, z0, z1 = ligne_g(k)(D), etage_g(k-1,D), etage_g(k,D)
        for i in range(len(D)-1):
            if z1[i]-z0[i] < .07:
                continue
            a, c = (x[i],D[i]), (x[i+1],D[i+1])
            b.face([(*a,z1[i]+.07),(*a,z0[i]-.1),(*c,z0[i+1]-.1),(*c,z1[i+1]+.07)],'Muret')
            b.face([(a[0]-.2,a[1],z1[i]+.07),(*a,z1[i]+.07),(*c,z1[i+1]+.07),(c[0]-.2,c[1],z1[i+1]+.07)],'Pierre')
            b.face([(a[0]-.2,a[1],z1[i]+.07),(c[0]-.2,c[1],z1[i+1]+.07),(c[0]-.2,c[1],z1[i+1]-.05),(a[0]-.2,a[1],z1[i]-.05)],'Pierre')
    for k in range(len(GRADINS_D)):
        x, z0, z1 = ligne_d(k)(D), etage_d(k-1,D), etage_d(k,D)
        for i in range(len(D)-1):
            if z1[i]-z0[i] < .07:
                continue
            a, c = (x[i],D[i]), (x[i+1],D[i+1])
            b.face([(*a,z0[i]-.1),(*a,z1[i]+.07),(*c,z1[i+1]+.07),(*c,z0[i+1]-.1)],'Muret')
            b.face([(*a,z1[i]+.07),(a[0]+.2,a[1],z1[i]+.07),(c[0]+.2,c[1],z1[i+1]+.07),(*c,z1[i+1]+.07)],'Pierre')
            b.face([(a[0]+.2,a[1],z1[i]+.07),(a[0]+.2,a[1],z1[i]-.05),(c[0]+.2,c[1],z1[i+1]-.05),(c[0]+.2,c[1],z1[i+1]+.07)],'Pierre')
    b.draw('Murs de terrasse',0,0,0)


murs_de_terrasse()

# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Alzette')


def riviere():
    """Green water. Ripples too short for the mesh go into the normal and draw out the reflections."""
    g = bd._Graph(material('Fjord'))
    a, b = g.nt.nodes['Color Ramp'].color_ramp.elements
    a.color, b.color = color('1d453f'), color('5b9184')
    g.bs.inputs['Roughness'].default_value, g.bs.inputs['Metallic'].default_value = .1, .42
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    place = g.node('NewGeometry').outputs['Position']
    def onde(u, v):
        return g.node('VectorMath',place,xyz(u,v,0.),operation='DOT_PRODUCT').outputs['Value']
    courbe, haut = g.math('MULTIPLY',g.math('SINE',onde(.51,-.43)),.9), 0.
    for u,v,h in ((1.33,6.95,.007),(2.71,-13.7,.004),(4.43,16.1,.002)):
        haut = g.math('MULTIPLY_ADD',g.math('SINE',g.math('ADD',onde(u,v),courbe)),h,haut)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = 1., 1.
    g.set(bump.inputs['Height'],haut)
    g.nt.links.new(bump.outputs[0],g.nt.nodes['Bump'].inputs['Normal'])


riviere()
_s = np.concatenate(([0.],np.cumsum([hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(AXE,AXE[1:])])))


def sur_eau(s, o=0.):
    """A point s metres down the river and o metres left of its middle, with the heading."""
    x, d = np.interp(s,_s,[p[0] for p in AXE]), np.interp(s,_s,[p[1] for p in AXE])
    a, b = np.interp(s-.3,_s,[p[0] for p in AXE]), np.interp(s-.3,_s,[p[1] for p in AXE])
    p, q = np.interp(s+.3,_s,[p[0] for p in AXE]), np.interp(s+.3,_s,[p[1] for p in AXE])
    t = atan2(q-b,p-a)
    return float(x-o*sin(t)), float(d+o*cos(t)), t


def aval(d):
    """Distance along the river to the place at depth d."""
    return float(np.interp(d,[p[1] for p in AXE],_s))


SEUIL = aval(-18.6)                                                 # the weir
BAS = NIVEAU-CHUTE


def nappes():
    def rides(x, d):
        return .011*sin(1.31*x+1.9*d+.67*sin(.8*x+.9*d))+.007*sin(2.3*x+4.4*d+.7*cos(1.9*d))
    fin = aval(13.)
    for name,s0,s1,z in (('Alzette',0.,SEUIL,NIVEAU),('Alzette • aval',SEUIL+1.3,fin,BAS)):
        m, n = round((s1-s0)/.35), 12
        def at(i, j):
            x, d, _ = sur_eau(s0+(s1-s0)*j/m,-(DEMI+.05)*(2*i/n-1))
            return xyz(x,d,z+min(0.,float(fond(d)))*1.+rides(x,d))
        grid_mesh(name,n,m,at,'Fjord')


nappes()


def seuil():
    """An old weir: a stone sill, a sheet of white water on its apron, foam below."""
    b, n = city_parts(), 28
    def p(s, o, z):
        x, d, _ = sur_eau(SEUIL+s,o)
        return x, d, z
    rows = ((-.16,NIVEAU+.02,0.,'Écume légère'),(.05,NIVEAU+.05,1.,'Écume'),(.5,NIVEAU-.12,-1.,'Écume'),(.95,BAS+.06,1.,'Écume légère'),(1.34,BAS+.02,0.,None))
    def bosse(o, q):
        return q*(.018*sin(5.1*o+q)+.012*sin(11.7*o+1.))
    for i in range(n):
        o0, o1 = (DEMI+.05)*(2*i/n-1), (DEMI+.05)*(2*(i+1)/n-1)
        for (s0,a,q,m),(s1,c,r,_) in zip(rows,rows[1:]):
            if i%5 == 2 and s0 > 0.:
                m = 'Écume légère'
            b.face([p(s0,o1,a+bosse(o1,q)),p(s0,o0,a+bosse(o0,q)),p(s1,o0,c+bosse(o0,r)),p(s1,o1,c+bosse(o1,r))],m)
    # Streaks of foam drift downstream.
    alea = Random(5)
    for k in range(44):
        o, s, l, w = alea.uniform(-1.45,1.45), 1.25+alea.random()**2*4.2, alea.uniform(.16,.55), alea.uniform(.012,.03)
        for j in range(4):
            q = [p(s+l*(j+e)/4,o+.08*sin(3.*(s+l*(j+e)/4))+t*w*sin(pi*(j+e+.12)/4.24),BAS+.03) for e,t in ((0,1),(0,-1),(1,-1),(1,1))]
            b.face(q,'Écume légère' if k%2 else 'Écume')
    b.draw('Seuil • écume',0,0,0)


seuil()


def quais():
    """Dressed walls on both sides. The one under the houses of Grund is higher."""
    b = city_parts()
    droite = [p for p in DROITE if p[1] < 13.][::2]
    gauche = [p for p in GAUCHE if p[1] < 13.][::2]
    # With the river on the right of each line the faces look at the water.
    profil(b,droite[::-1],((0.,-1.7),(0.,.06),(-.05,.06),(-.05,.16),(.47,.16),(.47,-.1)),('Muraille grise','Pierre','Pierre','Pierre','Pierre'))
    profil(b,gauche,((0.,-1.7),(0.,-.02),(-.05,-.02),(-.05,.08),(.47,.08),(.47,-.1)),('Muraille grise','Pierre','Pierre','Pierre','Pierre'))
    b.draw('Quais',0,0,0)


quais()

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Pont du Grund')
libre = vale.plots                                                  # shared with the houses that the kit builds further back


def encadre(f, u, y, z, w, h, k, out, m='Grès'):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def fenetre(f, u, y, z, w, h, *, pierre='Grès', niv=2, verre=None, volet=None, appui=True):
    """A casement in the wall v = y. The bars keep clear of the quarter points of the glass."""
    verre = verre or sort.choice(vitres)
    if niv < 2:
        carre(f,u,y-.012,z-.035,w+.09,h+.08,pierre)
        carre(f,u,y-.02,z,w,h,verre)
        if niv:
            carre(f,u+.026,y-.026,z,.02,h,'Menuiserie')
            carre(f,u,y-.027,z+.62*h,w,.018,'Menuiserie')
    else:
        encadre(f,u,y,z,w,h,.05,.035,pierre)
        carre(f,u,y-.008,z,w,h,verre)
        for a in (-w/2+.012,.022,w/2-.012):
            carre(f,u+a,y-.016,z,.02,h,'Menuiserie')
        for a in (.01,.36*h,.67*h,h-.01):
            carre(f,u,y-.018,z+a-.008,w,.016,'Menuiserie')
        if appui:
            f.block(u,y-.035,z-.07,w+.16,.07,.035,pierre)
    if volet:
        for s in (-1,1):
            f.block(u+s*(.73*w+.055),y-.016,z+h/2,.44*w,.024,h+.02,volet)


def arches(q, v0, v1, u0, u1, arcs, haut, bas, m, *, n=10, dessous=None, anneau=None, pas_=.5):
    """A wall from v0 to v1 with arched openings through it: (middle, half width, springing, rise) each.

    haut(u) and bas(u) bound it. anneau adds a ring of voussoirs in this material to the front.
    """
    bord = [(u0,bas(u0),0)]
    def droit(b):
        a = bord[-1][0]
        k = max(1,round((b-a)/pas_))
        bord.extend((a+(b-a)*i/k,bas(a+(b-a)*i/k),0) for i in range(1,k+1))
    for c,r,z,fl in sorted(arcs):
        droit(c-r)
        bord.extend((c-r*cos(pi*i/n),z+fl*sin(pi*i/n),1) for i in range(n+1))
        bord.append((c+r,bas(c+r),1))
    droit(u1)
    for (a,p,_),(c,r,creux) in zip(bord,bord[1:]):
        if c-a > 1e-6:
            q.face([(a,v0,p),(c,v0,r),(c,v0,haut(c)),(a,v0,haut(a))],m)
            q.face([(c,v1,r),(a,v1,p),(a,v1,haut(a)),(c,v1,haut(c))],m)
        if creux:
            q.face([(a,v0,p),(a,v1,p),(c,v1,r),(c,v0,r)],dessous or m)
    if anneau:
        for c,r,z,fl in arcs:
            archivolt(q,c,v0-.035,z,r,fl,.11,.05,anneau,n)


PONT = aval(-27.6)


def pont_du_grund():
    """Two round arches of sandstone with a cutwater between them. The roadway climbs to the middle."""
    x, d, t = sur_eau(PONT)
    b = city_parts()
    q = Lieu(b,x,d,0.,t-pi/2)
    L, l = 2.95, .82                                                # half the length and half the width
    route = lambda u: .1+.52*cos(min(1.,abs(u)/L)*pi/2)**2
    arcs = [(s*.93,.72,-.52,.66) for s in (-1,1)]
    arches(q,-l,l,-L,L,arcs,lambda u: route(u)-.02,lambda u: -1.8,'Muraille',n=14,anneau='Grès clair',pas_=.3)
    n = 22
    for i in range(n):
        a, c = (2*i/n-1)*L, (2*(i+1)/n-1)*L
        p, r = route(a), route(c)
        q.face([(a,-l+.1,p),(c,-l+.1,r),(c,l-.1,r),(a,l-.1,p)],'Pavé')
        for v in (-l-.03,l-.13):
            for z0,z1,o,m in ((-.03,.03,.03,'Grès clair'),(.03,.3,0.,'Muraille'),(.3,.36,.035,'Grès clair')):
                q.add([(e,w,z+h) for e,h in ((a,p),(c,r)) for z in (z0,z1) for w in (v-o,v+.16+o)],
                      [(0,4,6,2),(5,1,3,7),(2,6,7,3)],m)
    for s in (-1,1):
        rings(q,[[(-.2,s*l,z),(0.,s*(l+.42*k),z),(.2,s*l,z)][::1 if s < 0 else -1] for z,k in ((-1.8,1.),(-.1,1.),(.12,.1))],'Muraille')
        for e in (-1,1):
            q.block(e*(L-.02),s*(l+.02),.22,.34,.34,.62,'Grès clair')
            q.block(e*(L-.02),s*(l+.02),.56,.42,.42,.08,'Grès clair')
    b.draw('Pont du Grund',0,0,0)
    libre.reserve(x,d,6.4,2.4,t-pi/2,fixed=True)
    return q


pont = pont_du_grund()

# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Maisons du Grund')
enduits = ('Enduit blanc','Enduit blanc','Enduit crème','Enduit crème','Enduit beurre','Enduit rose','Enduit gris','Enduit bleu','Enduit ocre','Enduit vert')
ardoises = ('Ardoise','Ardoise','Ardoise foncée','Ardoise claire','Ardoise violette')
teintes = ('Porte verte','6b3f34','5f7480','8b9a8c','f1ece0')


def toiture(q, w, l, z, haut, m='Ardoise', *, mur='Enduit blanc', croupe=0., o=.1, evase=0., rive='Zinc'):
    """A steep slate roof. The ridge runs along u. croupe is the run of its hips, evase the width of the flare at the eaves."""
    a, b = w/2+(o if croupe else .06), l/2+o
    marches = [(0.,0.)]+([(evase,.5*evase)] if evase else [])+[(b,haut)]
    for (r0,h0),(r1,h1) in zip(marches,marches[1:]):
        for s in (-1,1):
            c0, c1 = (croupe*h0/haut if croupe else 0.), (croupe*h1/haut if croupe else 0.)
            if evase and croupe:
                c0, c1 = (r0 if h0 < haut else croupe), (r1 if h1 < haut else croupe)
            p, r = a-c0, max(.03,a-c1)
            tourne(q,[(-p,s*(b-r0),z+h0),(p,s*(b-r0),z+h0),(r,s*(b-r1),z+h1),(-r,s*(b-r1),z+h1)],m,(0,0,z-1))
            if croupe:
                tourne(q,[(s*p,-(b-r0),z+h0),(s*p,b-r0,z+h0),(s*r,b-r1,z+h1),(s*r,-(b-r1),z+h1)] if b-r1 > .01 else
                         [(s*p,-(b-r0),z+h0),(s*p,b-r0,z+h0),(s*r,0.,z+h1)],m,(0,0,z-1))
    for s in (-1,1):
        tourne(q,[(-a,s*b,z-.05),(a,s*b,z-.05),(a,s*b,z),(-a,s*b,z)],rive,(0,0,z-.02))
        tourne(q,[(-a,s*b,z-.05),(a,s*b,z-.05),(a,s*(l/2-.02),z-.05),(-a,s*(l/2-.02),z-.05)],rive,(0,0,z+1))
        if croupe:
            tourne(q,[(s*a,-b,z-.05),(s*a,b,z-.05),(s*a,b,z),(s*a,-b,z)],rive,(0,0,z-.02))
        else:
            tourne(q,[(s*w/2,-l/2,z),(s*w/2,l/2,z),(s*w/2,l/2,z+haut*o/b),(s*w/2,0,z+haut-.02),(s*w/2,-l/2,z+haut*o/b)],mur,(0,0,z))
            for t in (-1,1):
                tourne(q,[(s*a,t*b,z-.05),(s*a,t*b,z),(s*a,0,z+haut),(s*a,0,z+haut-.06)],rive,(0,0,z))
    e = max(.03,a-croupe)
    q.tube((-e,0,z+haut+.005),(e,0,z+haut+.005),.026,rive,n=5)
    return haut/b                                                   # its slope


def lucarne(q, u, v0, z, pente, w=.42, h=.4, r=.24, *, mur='Enduit blanc', toit='Ardoise', niv=2, verre=None, pierre='Grès'):
    """A gabled dormer whose front stands in the plane v = v0 at the height z of the roof there."""
    o, k = .045, 2*r/w
    v1, v2 = v0+h/pente, v0+(h+r)/pente
    q.face([(u-w/2,v0,z-.03),(u+w/2,v0,z-.03),(u+w/2,v0,z+h),(u,v0,z+h+r),(u-w/2,v0,z+h)],mur)
    for s in (-1,1):
        tourne(q,[(u+s*w/2,v0,z-.03),(u+s*w/2,v0,z+h),(u+s*w/2,v1,z+h)],toit,(u,v1,z))
        tourne(q,[(u+s*(w/2+o),v0-.05,z+h-k*o),(u,v0-.05,z+h+r),(u,v2,z+h+r),(u+s*(w/2+o),v1-k*o/pente,z+h-k*o)],toit,(u,v1,z-1))
        tourne(q,[(u+s*(w/2+o),v0-.05,z+h-k*o-.04),(u+s*(w/2+o),v0-.05,z+h-k*o),(u,v0-.05,z+h+r),(u,v0-.05,z+h+r-.05)],'Menuiserie',(u,v1,z))
    fenetre(q,u,v0,z+.05,w-.16,h-.06,niv=min(1,niv),verre=verre,pierre=pierre)


def cheminee(q, u, v, z0, z1, w=.26, l=.2, m='Enduit blanc', pots=2):
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m)
    q.block(u,v,z1+.02,w+.07,l+.07,.05,'Grès')
    for i in range(pots):
        q.vertical(u+((i+.5)/pots-.5)*(w-.04),v,z1+.04,z1+.17,.035,'terracotta',.03,n=6)


def maison(q, w, l, n, *, h=.7, mur=None, toit=None, niv=2, volet=None, luc=None, pignon=False, croupe=False, fondation=1.1, lumiere=.3,
           boutique=False, pierre='Grès', balcon=False, porte=True, cotes_=True):
    """A house of Grund: plaster, sandstone round the openings and a steep slate roof with dormers."""
    mur, toit = mur or sort.choice(enduits), toit or sort.choice(ardoises)
    H = n*h+.16
    q.block(0,0,(H-fondation)/2,w,l,H+fondation,mur)
    for k,f,span,y in cotes(q,w,l):
        f.block(0,y-.012,(.18-fondation)/2,span+.03,.05,.18+fondation,pierre)
        if niv > 1:
            f.block(0,y-.03,H-.05,span+.06,.08,.07,pierre)
        m = max(1,int((span-.16)/.57))
        entree = sort.randrange(m) if k == 0 and porte else -1
        for i in range(n):
            for j in range(m):
                if k and (not cotes_ or (i+j)%2):
                    continue
                u, z = ((j+.5)/m-.5)*(span-.2), .12+i*h
                clair = i and sort.random() < lumiere
                verre = sort.choice(('honey','curtain','amber','honey')) if clair else sort.choice(('cool','smoke','cool','smoke','curtain'))
                if i == 0 and j == entree:
                    encadre(f,u,y,.02,.32,.6,.055,.04,pierre)
                    carre(f,u,y-.012,.02,.32,.6,sort.choice(('Porte','Porte verte','Porte')))
                    carre(f,u,y-.018,.48,.26,.1,'honey')
                    f.block(u,y-.1,-.03,.5,.2,.08,pierre)
                elif i == 0 and boutique and k == 0:
                    carre(f,u,y-.014,.14,.46,.5,'Porte verte')
                    carre(f,u,y-.022,.19,.4,.38,'honey')
                else:
                    fenetre(f,u,y,z+.13,.27,.42-.05*(i == n-1),niv=niv,verre=verre,pierre=pierre,volet=volet if i else None)
                if balcon and i and k == 0 and j%2 == i%2:
                    f.block(u,y-.14,z+.08,.6,.28,.04,'Pierre')
                    grille(f,u,y-.27,z+.1,.58,.26)
    if pignon:
        g, a, b = Lieu(q,0,0,0,pi/2), l, w
    else:
        g, a, b = q, w, l
    rise = sort.uniform(.6,.7)*b
    pente = toiture(g,a,b,H,rise,toit,mur=mur,croupe=.32*b if croupe else 0.)
    luc = max(1,int(w/.95)) if luc is None else luc
    if luc and not pignon:
        zl = H+.2*rise
        for j in range(luc):
            lucarne(q,((j+.5)/luc-.5)*(w-.35),-l/2-.1+(zl-H)/pente,zl,pente,mur=mur if sort.random() < .5 else toit,toit=toit,niv=niv,
                    verre='honey' if sort.random() < lumiere else 'smoke',pierre='Menuiserie')
    elif pignon:
        fenetre(q,0,-l/2,H+.08,.25,.36,niv=niv,pierre=pierre,verre='curtain')
    u, v = sort.choice((-1,1))*(w/2-.2), .14*l
    if pignon:
        u, v = sort.choice((-1,1))*.16*w, .2*l
    cheminee(q,u,v,H+.3*rise,H+rise+.22,m=mur)
    return H


def grille(f, u, y, z, w, h=.26, gap=.09, m='Fer'):
    """An iron railing in the plane v = y."""
    for t,r in ((h,.024),(.03,.016)):
        f.block(u,y,z+t,w,.022,r,m)
    n = max(3,round(w/gap))
    for i in range(n+1):
        carre(f,u+(i/n-.5)*(w-.02),y-.002,z,.013,h,m)


def assise(x, d, w, l, turn, k):
    """The highest and the lowest ground under a house."""
    c, s = cos(turn), sin(turn)
    z = [sol(x+k*(c*u-s*v),d+k*(s*u+c*v)) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2)]
    return .7*max(z)+.3*sum(z)/len(z), min(z)


rues, maisons = {}, []


def batir(x, d, turn, w=1.9, l=2.1, n=3, *, k=1., jeu=.1, zone='Grund', **style):
    """Build a house if its plot is free. k is its scale."""
    if not libre.fits(x,d,k*(w+jeu),k*(l+jeu),turn):
        return False
    libre.reserve(x,d,k*(w+jeu),k*(l+jeu),turn,fixed=True)
    z, bas = assise(x,d,w,l,turn,k)
    q = Lieu(rues.setdefault((zone,round(d/11.)),city_parts()),x,d,z,turn,k)
    style.setdefault('niv',2 if d < -8. else 1)
    H = maison(q,w,l,n,fondation=max(.6,(z-bas)/k+.4),**style)
    maisons.append((x,d,z,turn,w*k,l*k,H*k))
    return True


def rangee(line, cote, recul_, d0=-90., d1=60., *, trou=.08, etages=(2,3,3,3,4), larg=(1.6,2.3), prof=(1.9,2.3), vire=0., serre=1.01, **style):
    """A row of houses beside a line, with their fronts towards it. cote is 1 on its left, -1 on its right."""
    fin = 0.
    for x,d,a in pas(line,.2):
        fin -= .2
        if fin > 0. or not d0 < d < d1:
            continue
        w, l = sort.uniform(*larg), sort.uniform(*prof)
        if sort.random() < trou:
            fin = sort.uniform(.7,1.4)
            continue
        px, pd = a_cote(x,d,a,cote*(recul_+l/2))
        style = {k:v for k,v in style.items() if v is not None}
        look = dict(pignon=sort.random() < .24,croupe=sort.random() < .2,volet=sort.choice(teintes) if sort.random() < .34 else None,boutique=sort.random() < .12)
        if batir(px,pd,a+(0. if cote > 0 else pi)+vire+sort.uniform(-.03,.03),w,l,sort.choice(etages),jeu=.02,**{**look,**style}):
            fin = w*serre


# Keep clear: the abbey with its forecourt, the church, the river and the lanes.
ABBAYE = 2.1,-.35,.06,-.2                                           # x, d, ground and turn
EGLISE = -3.5,-9.1,.06,radians(-31.)


def a_l_abbaye(u, v):
    c, s = cos(ABBAYE[3]), sin(ABBAYE[3])
    return ABBAYE[0]+c*u-s*v, ABBAYE[1]+s*u+c*v


libre.reserve(*a_l_abbaye(0.,3.),10.8,9.8,ABBAYE[3],fixed=True)
libre.reserve(*a_l_abbaye(1.4,-5.4),11.4,7.6,ABBAYE[3],fixed=True)
libre.reserve(EGLISE[0],EGLISE[1],3.2,6.8,EGLISE[3],fixed=True)
for x,d,a in pas(AXE,.8):
    libre.reserve(x,d,.9,2*DEMI+.12,a,fixed=True)
BISSER = lisse([(23.5,-62.),(18.,-53.),(13.2,-45.6),(8.,-38.8),(4.2,-33.4),(1.7,-28.4),(-.5,-24.4)],.5)
MUNSTER = lisse([(-.6,-26.),(-1.2,-22.),(-2.2,-18.),(-2.6,-15.2),(-1.5,-12.8),(.6,-11.2)],.4)
WEIS = lisse([(1.4,-26.2),(4.6,-24.6),(8.4,-23.4),(12.4,-22.8)],.4)
HAUTE = lisse([(8.,-38.8),(9.6,-34.4),(10.4,-29.4),(10.,-24.),(9.6,-18.8),(9.,-14.4)],.4)
VOIES = (BISSER,.62),(MUNSTER,.62),(WEIS,.5),(HAUTE,.5)
for i,(line,large) in enumerate(VOIES):
    p, r = parallele(line,large), parallele(line,-large)
    if line is BISSER:
        p = [(min(a[0],float(rive_d(a[1]))+.2),a[1]) if a[1] < -28. else a for a in p]
    pts = [xyz(*e,max(sol(*e),sol(*c[:2]))+.009+.004*i) for e,g,c in zip(p,r,line) for e in (e,g)]
    mesh('Road bed',pts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(p)-1)],'Pavé clair')
    for x,d,a in pas(line,.6):
        libre.reserve(x,d,.65,2*large-.08,a,fixed=True)

quai_d = [p for p in DROITE if p[1] < 0.]
rangee(quai_d[::-1],1,.16,-62.,-29.8,trou=.05,etages=(3,3,3,4),pignon=False,balcon=False,porte=False)
rangee(quai_d[::-1],1,.16,-24.6,-19.4,trou=.05,etages=(2,3,3),porte=False,prof=(1.7,2.))
rangee(BISSER,-1,.66,-60.,-27.)
rangee(MUNSTER,-1,.68,-24.4,-18.6,etages=(2,3,3))
rangee(WEIS,1,.56,trou=.1)
rangee(WEIS,-1,.56,trou=.1)
rangee(HAUTE,1,.56,-37.,-20.,trou=.12)
rangee(HAUTE,-1,.56,-37.,-14.,trou=.12)
BASSE = [(float(ligne_g(0)(d)),d) for d in np.arange(-72.,-16.,.4)]
rangee(BASSE,1,.06,-48.,-19.,trou=.24,etages=(2,2,3,3),prof=(1.7,2.),pignon=None)

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Abbaye de Neumünster')


def pierres_d_angle(f, span, y, z0, z1, m='Grès', pas_=.2):
    """Alternating quoins at both ends of a wall."""
    n = max(2,round((z1-z0)/pas_))
    for i in range(n):
        a = (.24,.16)[i%2]
        for s in (-1,1):
            f.block(s*(span/2-a/2+.02),y-.01,z0+(i+.5)*(z1-z0)/n,a,.045,.94*(z1-z0)/n,m)


def portail(f, y, w=.62, h=1.02):
    """The main door: pilasters, an entablature and a broken pediment with a niche."""
    encadre(f,0,y,.04,w,h,.07,.07)
    arch(f,0,y-.014,.04,w,h,.2,'Porte',8)
    carre(f,.02,y-.022,.04,.02,h-.1,'Fer')
    for s in (-1,1):
        f.block(s*(w/2+.17),y-.05,.6,.14,.12,1.16,'Grès clair')
        f.block(s*(w/2+.17),y-.06,.08,.2,.16,.12,'Grès')
    f.block(0,y-.07,1.24,w+.66,.18,.1,'Grès clair')
    f.block(0,y-.09,1.32,w+.76,.24,.06,'Grès')
    for s in (-1,1):
        polygon(f,[(s*.16,1.35),(s*(w/2+.36),1.35),(s*.16,1.62)][::s],y-.12,.12,'Grès clair')
    encadre(f,0,y,1.42,.2,.36,.045,.06,'Grès clair')
    arch(f,0,y-.012,1.42,.2,.36,.1,'reveal',6)
    lathe(f,0,y-.05,[(1.44,.05),(1.6,.045),(1.68,.03),(1.73,.035),(1.76,.01)],'Grès clair',6)
    for i in range(3):
        f.block(0,y-.2-.11*i,.0-.05*i,w+.7+.2*i,.4+.22*i,.07,'Dalles')


def aile(q, w, l, h, etages, travees, *, mur='Neumünster', faite=2.1, croupe=1., lucarnes=(), souches=(), porte=False, fond_=.8):
    """A wing of the abbey: plain plaster, sandstone surrounds, many windows and a steep roof with small dormers."""
    q.block(0,0,(h-fond_)/2,w,l,h+fond_,mur)
    for k,f,span,y in cotes(q,w,l):
        f.block(0,y-.02,(.24-fond_)/2,span+.06,.07,.24+fond_,'Grès')
        pierres_d_angle(f,span,y,.24,h-.14)
        for z in etages[1:]:
            f.block(0,y-.008,z[0]-.2,span,.04,.05,'Grès')
        f.block(0,y-.03,h-.12,span+.08,.1,.08,'Grès')
        f.block(0,y-.06,h-.045,span+.16,.16,.07,'Grès clair')
        n = travees if k == 0 else max(2,round(l/.62))
        for e,(z,hf) in enumerate(etages):
            for j in range(n):
                u = ((j+.5)/n-.5)*(span-.36)
                if porte and k == 0 and abs(u) < (.7 if e == 0 else .1 if e == 1 else 0.):
                    continue
                verre = sort.choice(('honey','honey','curtain','amber')) if sort.random() < .34 else sort.choice(('cool','smoke','cool','smoke'))
                fenetre(f,u,y,z,.24,hf,verre=verre,appui=True)
        if porte and k == 0:
            portail(f,y)
    pente = toiture(q,w,l,h,faite,'Ardoise',croupe=croupe,o=.2,evase=.3)
    b, ev = l/2+.2, .3
    pente = (faite-.5*ev)/(b-ev)                                    # above the flare
    for z,n,lw,lh in lucarnes:
        for j in range(n):
            lucarne(q,((j+.5)/n-.5)*(w-1.1-1.5*(z-h)),-b+ev+(z-h-.5*ev)/pente,z,pente,lw,lh,.62*lw,mur=mur,niv=1,
                    verre='honey' if sort.random() < .3 else 'smoke',pierre='Menuiserie')
    for u,v in souches:
        cheminee(q,u,v,h+.4*faite,h+faite+.34,.34,.24,mur,3)


def abbaye():
    b = city_parts()
    q = Lieu(b,*ABBAYE)
    aile(q,10.,3.3,3.32,((.44,.6),(1.5,.56),(2.48,.44)),19,faite=2.2,croupe=1.15,lucarnes=((3.72,9,.36,.34),(4.5,5,.26,.22)),souches=((-3.1,.3),(-.9,.32),(1.4,.32),(3.4,.3)),porte=True)
    # The wings round the cloister, and its glass roof.
    for s in (-1,1):
        g = Lieu(q,s*3.7,4.4,0.,-s*pi/2)
        aile(g,5.4,2.6,2.7,((.44,.56),(1.46,.5)),8,faite=1.7,croupe=.0,fond_=1.5)
    aile(Lieu(q,0,8.2),9.8,2.4,2.7,((.44,.56),(1.46,.5)),15,faite=1.6,croupe=1.,fond_=1.7)
    for s in (-1,1):
        tourne(q,[(s*2.35,1.8,2.5),(s*2.35,6.9,2.5),(0,6.9,3.3),(0,1.8,3.3)],'Blue glass',(0,4,0))
    # The Tutesall, a lower range on the right of the forecourt. Its long side looks to the evening sun.
    g = Lieu(q,6.35,-4.75,0.,-pi/2)
    aile(g,5.5,2.1,2.05,((.4,.5),(1.3,.42)),9,faite=1.45,croupe=.7,lucarnes=((2.36,4,.32,.28),),souches=((-1.4,.2),(1.5,.2)))
    b.draw('Abbaye de Neumünster',0,0,0)


abbaye()


def parvis():
    """The paved forecourt."""
    city_paving(surface('Parvis','d8cbb4',.84,texture=('b7a88f',(2.2,2.4,2.6),.01)),.42,.42,ABBAYE[3])
    pts = [a_l_abbaye(*p) for p in ((-4.9,-1.7),(-4.8,-4.4),(-3.1,-6.),(-3.,-9.6),(1.2,-10.4),(4.9,-9.9),(5.2,-7.6),(5.2,-1.7))]
    mesh('Road bed',[xyz(x,d,.075) for x,d in pts],[tuple(range(len(pts)))],'Parvis')
    b = city_parts()
    for (x,d),(X,D) in zip(pts,pts[1:]):                              # its kerb
        L = hypot(X-x,D-d)
        Lieu(b,(x+X)/2,(d+D)/2,0.,atan2(D-d,X-x)).block(0,-.03,.03,L+.1,.14,.106,'Dalles')
    b.draw('Bordure du parvis',0,0,0)


parvis()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Église Saint-Jean')


def croix(q, u, v, z, h=.5, m='Or'):
    q.block(u,v,z+h/2,.09*h,.09*h,h,m)
    q.block(u,v,z+.66*h,.52*h,.085*h,.1*h,m)


def nef(q, w, l, h, faite, mur, *, travees=4, toit='Ardoise', pierre='Grès', fond_=.8, chevet=True):
    """The body of a church along v, with its choir at the back."""
    q.block(0,0,(h-fond_)/2,w,l,h+fond_,mur)
    toiture(Lieu(q,0,0,0,pi/2),l,w,h,faite,toit,mur=mur,o=.12)
    for k,f,span,y in cotes(q,w,l):
        f.block(0,y-.015,(.22-fond_)/2,span+.05,.06,.22+fond_,pierre)
        f.block(0,y-.03,h-.05,span+.08,.09,.08,pierre)
        if k in (1,3):
            for i in range(travees):
                u = ((i+.5)/travees-.5)*(span-.3)
                arch(f,u,y-.012,.52,.46,h-.86,.23,pierre,8)
                arch(f,u,y-.02,.58,.34,h-1.,.17,'honey' if i%2 else 'cool',8)
                carre(f,u+.03,y-.027,.58,.016,h-1.02,'Menuiserie')
            for i in range(travees+1):
                f.block((i/travees-.5)*(span-.16),y-.05,h/2-.2,.14,.12,h+.2,mur)
    if chevet:
        lathe(q,0,l/2,[(-fond_,.46*w),(h-.16,.46*w)],mur,10,pi/10)
        lathe(q,0,l/2,[(h-.16,.5*w),(h-.08,.5*w),(h+.7*faite,.02)],toit,10,pi/10)


def saint_jean():
    """St John's in Grund: a plain white church with a square tower and a long slate needle."""
    b = city_parts()
    q = Lieu(b,*EGLISE)
    w, l, h = 2.5,4.7,2.35
    nef(q,w,l,h,1.75,'Enduit blanc')
    f = Lieu(q,0,-l/2)
    for s in (-1,1):
        pierres_d_angle(Lieu(f,s*(w/2-.3),0),.6,0,.2,h-.1,pas_=.22)
        encadre(f,s*.92,0,.55,.24,.62,.045,.035)
        arch(f,s*.92,-.012,.55,.24,.62,.12,'curtain',6)
    # The tower stands half in the front.
    a, t = 1.32, Lieu(q,0,-l/2-.32)
    t.block(0,0,2.2,a,a,6.,'Enduit blanc')
    for k,g,span,y in cotes(t,a,a,True):
        g.block(0,y-.015,-.15,span+.05,.06,.8,'Grès')
        pierres_d_angle(g,span,y,.25,5.1,pas_=.23)
        for z in (1.9,3.55):
            g.block(0,y-.02,z,span+.08,.09,.09,'Grès')
        g.block(0,y-.05,5.14,span+.16,.14,.12,'Grès clair')
        arch(g,0,y-.012,3.86,.62,.98,.31,'Grès',10)
        arch(g,0,y-.02,3.92,.46,.86,.23,'reveal',10)
        for i in range(4):
            g.block(0,y-.03,4.02+.17*i,.44,.05,.035,'Chêne')
        disque(g,0,y-.02,2.86,.27,'Grès clair',18)
        disque(g,0,y-.028,2.86,.22,'opal',18)
        for r,x_ in ((.16,.2),(.11,1.9)):
            g.tube((0,y-.034,2.86),(r*sin(x_),y-.034,2.86+r*cos(x_)),.012,'Fer',n=3)
        if k:
            fenetre(g,0,y,1.1,.2,.4,niv=1,verre='smoke')
    encadre(t,0,-a/2,.04,.56,.98,.08,.07)
    arch(t,0,-a/2-.014,.04,.56,.98,.28,'Porte',10)
    polygon(t,[(-.44,1.14),(.44,1.14),(0,1.4)],-a/2-.1,.1,'Grès clair')
    for i in range(3):
        t.block(0,-a/2-.2-.1*i,-.0-.05*i,1.+.2*i,.4+.2*i,.07,'Dalles')
    # A square foot that turns into an eight-sided needle.
    pied, r = 5.2, .77
    carre_ = [(r*1.36*cos(pi/8+i*pi/4),r*1.36*sin(pi/8+i*pi/4)) for i in range(8)]
    base = [(max(-r,min(r,x)),max(-r,min(r,y))) for x,y in carre_]
    anneaux = [[(x,y,pied) for x,y in base],[(.86*x,.86*y,pied+.2) for x,y in base]]
    for z,s in ((1.05,.47),(3.6,.235),(6.1,.045)):
        anneaux.append([(s*cos(pi/8+i*pi/4),s*sin(pi/8+i*pi/4),pied+z) for i in range(8)])
    rings(t,anneaux,'Ardoise foncée')
    for i in range(4):
        g = Lieu(t,0,0,0,i*pi/2)
        lucarne(g,0,-.5,pied+.62,2.6,.24,.26,.2,mur='Ardoise foncée',toit='Ardoise foncée',niv=0,verre='reveal',pierre='Zinc')
    lathe(t,0,0,[(pied+6.02,.05),(pied+6.1,.1),(pied+6.2,.1),(pied+6.28,.03)],'Or',8)
    croix(t,0,0,pied+6.26,.62)
    b.draw('Église Saint-Jean du Grund',0,0,0)


saint_jean()

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Bock')


def falaise_(name, a, b, c, dessus):
    """Sandstone in beds with dark joints, stained by rain, with grass on its ledges."""
    g = bd._Graph(surface(name,a,.93))
    lits, minces = g.noise(1.,4.,(.34,.34,2.3)), g.noise(1.,3.,(.9,.9,5.))
    taches, pluie, joints = g.noise(1.,4.,(1.2,1.2,.8)), g.noise(1.,3.,(2.9,2.9,.3)), g.noise(1.,2.,(1.9,1.9,.55))
    part = lambda v,lo,hi,k: g.math('MULTIPLY',g.node('MapRange',v,lo,hi).outputs[0],k)
    trait = lambda v,w: g.node('MapRange',g.math('ABSOLUTE',g.math('SUBTRACT',v,.5)),w,.2*w).outputs[0]
    roche = g.blend(part(lits,.4,.6,1.),color(b),color(a))
    roche = g.blend(part(minces,.5,.68,.4),roche,color('f0d8a8'))
    roche = g.blend(part(taches,.5,.7,.75),roche,color(c))
    roche = g.blend(part(pluie,.52,.7,.55),roche,color('75654f'))
    roche = g.blend(g.math('MULTIPLY',trait(joints,.016),.55),roche,color('64503a'))
    pente = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    herbe = g.math('MULTIPLY',g.node('MapRange',pente,.42,.7).outputs[0],g.node('MapRange',taches,.34,.52).outputs[0])
    g.set(g.bs.inputs['Base Color'],g.blend(herbe,roche,color(dessus)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .8, .09
    g.set(bump.inputs['Height'],g.math('ADD',g.math('ADD',lits,minces),g.math('MULTIPLY',taches,.6)))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


falaise_('Falaise','deb97c','a67d48','94836a','6f8a45')


class Falaise:
    """A cliff to the right of a line. face(s, t) is the point s metres along it at the share t of its height."""
    def __init__(self, line, haut, fruit=.9, seed=3, ds=.17, nz=25):
        self.line = lisse(line,ds)
        P = np.array([p[:2] for p in self.line])
        T = np.gradient(P,axis=0)
        T /= np.hypot(*T.T)[:,None]
        self.ds, self.n, self.nz, self.a = ds, len(P), nz, np.arctan2(T[:,1],T[:,0])
        s, t = np.arange(self.n)*ds, np.linspace(0.,1.,nz+1)[:,None]
        z0 = np.array([sol(*p) for p in P])-.3
        Z = z0+(np.array([haut(*p) for p in P])-z0)*t
        lit = Z*1.55+.5*bd._noise(.3*s,0*s,seed)
        R = fruit*(1.-t)**1.5+.2*(1.-(lit-np.floor(lit)))+.42*bd._fractal(.42*s+0*t,.3*Z,seed+1,3)*(1.-.4*t)+.13*bd._fractal(1.6*s+0*t,1.3*Z,seed+5,2)
        self.P, self.T, self.R, self.Z = P, T, R, Z
        self.place()

    def place(self):
        self.X, self.D = self.P[:,0]+self.T[:,1]*self.R, self.P[:,1]-self.T[:,0]*self.R

    def aplanir(self, s, z, w, h, saillie=.1):
        """Dress the rock behind an opening and give the point in the middle of its sill."""
        S = np.arange(self.n)*self.ds
        i, j = int(round(s/self.ds)), int(np.argmin(abs(self.Z[:,min(self.n-1,int(round(s/self.ds)))]-z-.5*h)))
        fond_ = self.R[j,i]
        k = doux(1.-(abs(S-s)-.5*w-.1)/.35)*doux(1.-(abs(self.Z-z-.5*h)-.5*h-.1)/.3)
        self.R = self.R+(fond_-self.R)*k
        self.place()
        x, d = self.P[i]+np.array((self.T[i,1],-self.T[i,0]))*(fond_+saillie)
        return float(x), float(d), float(z), float(self.a[i])

    def face(self, s, t):
        i, j = min(self.n-1,max(0,round(s/self.ds))), min(self.nz,max(0,round(t*self.nz)))
        return float(self.X[j,i]), float(self.D[j,i]), float(self.Z[j,i]), float(self.a[i])

    def draw(self, name, m):
        return grid_mesh(name,self.n-1,self.nz,lambda i,j: xyz(self.X[j,i],self.D[j,i],self.Z[j,i]),m)

    def crete(self):
        return [(float(x),float(d),float(z)) for x,d,z in zip(self.X[-1],self.D[-1],self.Z[-1])]


def au_haut(d, top):
    """The height at depth d that appears at top in the frame."""
    return float(lens.at(0.,top,d)[1])


BOCK = Falaise([(-10.,13.6),(-9.8,11.6),(-9.2,10.4),(-8.3,10.7),(-7.4,11.8),(-6.1,13.8),(-3.6,15.6),(-.4,16.8),(3.,17.7),(5.6,18.8),(5.8,20.4)],
               lambda x, d: au_haut(d,.4445)-.5*float(doux((-7.8-x)/1.6))-.5*float(doux((x-1.)/4.)))


def bock():
    """The long rock with the openings of the casemates."""
    b = city_parts()
    # Openings in three rows, each in dressed stone.
    L = (BOCK.n-1)*BOCK.ds
    for r,(t,s0,pas_,w,h) in enumerate(((.2,2.35,1.34,.42,.58),(.47,1.9,1.12,.44,.58),(.74,2.4,1.12,.38,.5))):
        s, k = s0, 0
        while s < L-2.6:
            f = Lieu(b,*BOCK.aplanir(s,BOCK.face(s,t)[2],w+.3,h+.2))
            f.block(0,.3,h/2-.02,w+.34,.62,h+.34,'Grès')
            f.block(0,-.03,-.1,w+.4,.1,.07,'Grès clair')
            arch(f,0,-.022,0.,w,h,w/2,'amber' if (k+2*r)%3 == 1 else 'reveal',10)
            archivolt(f,0,-.06,h-w/2,w/2,w/2,.07,.05,'Grès clair',10)
            for e in (-1,1):
                f.block(e*(w/2+.035),-.035,(h-w/2)/2,.07,.05,h-w/2,'Grès clair')
            s += pas_*(1.+.1*sin(5.*s))
            k += 1
    BOCK.draw('Bock • rocher','Falaise')
    crete = BOCK.crete()
    dos = parallele([p[:2] for p in crete],2.5)
    n = len(crete)
    pts = [xyz(x,d,z-.02) for x,d,z in crete]+[xyz(x,d,c[2]-.05) for (x,d),c in zip(dos,crete)]
    mesh('Castle hill',pts,[(i+1,i,n+i,n+i+1) for i in range(n-1)],'Versant')
    route = [parallele([p[:2] for p in crete],o) for o in (.55,1.5)]
    pts = [xyz(x,d,c[2]+.03) for r in route for (x,d),c in zip(r,crete)]
    mesh('Road bed',pts,[(i+1,i,n+i,n+i+1) for i in range(6,n-9)],'Pavé clair')
    # Parapet along the edge.
    ligne = [(x,d) for x,d,_ in crete][3:-6]
    zs = {p:c[2] for p,c in zip(ligne,crete[3:-6])}
    profil(b,ligne,((.0,-.35),(.0,.2),(-.03,.2),(-.03,.27),(.2,.27),(.2,-.1)),('Muraille','Grès clair','Grès clair','Grès clair','Muraille'),lambda x,d: zs[(x,d)])
    # What is left of the castle: a hollow tower and a piece of wall.
    i = min(range(n),key=lambda i: abs(crete[i][0]*lens.scale(crete[i][1])+3.9))
    x, d = parallele([p[:2] for p in crete],1.7)[i]
    z = crete[i][2]
    r0, m = .46, 20
    hs = [z+.62+.3*sin(1.3*k)+.18*sin(3.1*k+1.) for k in range(m)]
    for k in range(m):
        if k in (3,4):
            continue
        p, q = [(cos(2*pi*(k+e)/m),sin(2*pi*(k+e)/m)) for e in (0,1)]
        h0, h1 = hs[k], hs[(k+1)%m]
        for a,c,o in ((p,q,r0),(q,p,r0-.17)):
            e, f = (h0,h1) if a is p else (h1,h0)
            b.face([(x+o*a[0],d+o*a[1],z-.2),(x+o*c[0],d+o*c[1],z-.2),(x+o*c[0],d+o*c[1],f),(x+o*a[0],d+o*a[1],e)],'Muraille')
        b.face([(x+r0*p[0],d+r0*p[1],h0),(x+r0*q[0],d+r0*q[1],h1),(x+(r0-.17)*q[0],d+(r0-.17)*q[1],h1),(x+(r0-.17)*p[0],d+(r0-.17)*p[1],h0)],'Pierre')
    b.draw('Bock • casemates',0,0,0)
    libre.reserve(x,d,1.3,1.3,fixed=True)
    for x,d,a in pas([p[:2] for p in crete],.8):
        libre.reserve(*a_cote(x,d,a,.4),.9,4.4,a,fixed=True)
    return crete


crete = bock()


def pont_du_chateau():
    """The bridge from the upper town to the rock: a large lower arch and a row of small ones under the road."""
    (x0,d0), (x1,d1) = (-12.,9.),(-8.7,10.9)
    L, t = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
    b = city_parts()
    q = Lieu(b,(x0+x1)/2,(d0+d1)/2,0.,t)
    z0, z1 = float(haut_g(d0)), min(BOCK.crete()[n][2] for n in range(14,24))
    route = lambda u: z0+(z1-z0)*(u/L+.5)+.02
    bas, etage = float(fond(d0))-.4, z0-1.45
    arches(q,-.62,.62,-L/2,L/2,[(.3,.82,etage-1.0,.82)],lambda u: etage,lambda u: bas,'Muraille',n=16,anneau='Grès clair')
    q.block(0,0,etage+.05,L,1.34,.12,'Grès clair')
    arches(q,-.52,.52,-L/2,L/2,[(c,.29,etage+.62,.29) for c in (-1.05,-.35,.35,1.05)],route,lambda u: etage,'Muraille',n=10,anneau='Grès clair')
    for a,c in ((-L/2,0.),(0.,L/2)):
        q.face([(a,-.5,route(a)),(c,-.5,route(c)),(c,.5,route(c)),(a,.5,route(a))],'Pavé')
        for v in (-.58,.42):
            q.add([(e,w,route(e)+h) for e in (a,c) for h in (-.04,.3) for w in (v,v+.16)],[(0,4,6,2),(5,1,3,7),(2,6,7,3)],'Muraille')
            q.add([(e,w,route(e)+h) for e in (a,c) for h in (.3,.36) for w in (v-.035,v+.195)],[(0,4,6,2),(5,1,3,7),(2,6,7,3)],'Grès clair')
    for u in (-.75,1.36):
        q.block(u,-.68,etage/2+bas/2,.3,.26,etage-bas,'Muraille')
    b.draw('Pont du Château',0,0,0)
    libre.reserve((x0+x1)/2,(d0+d1)/2,L+.6,2.2,t,fixed=True)
    return x0, d0, z0, x1, d1, z1


chateau = pont_du_chateau()

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Ville haute')


def tour_ronde(b, x, d, z0, z1, r, *, toit=None, m='Muraille', n=20, creneaux=True, fentes=3, vers=0.):
    """A round wall tower with a ring of corbels, a parapet and perhaps a conical slate roof."""
    q = Lieu(b,x,d,0.,vers)
    lathe(q,0,0,[(z0,1.1*r),(z0+.5,1.04*r),(z1-.42,r),(z1-.3,1.1*r),(z1,1.1*r)],m,n)
    lathe(q,0,0,[(z1-.34,1.12*r),(z1-.27,1.15*r),(z1-.22,1.12*r)],'Grès clair',n)
    if toit:
        lathe(q,0,0,[(z1-.05,1.3*r),(z1+.06,1.24*r),(z1+toit,.03)],'Ardoise foncée',n)
        lathe(q,0,0,[(z1+toit-.05,.05),(z1+toit+.12,.02),(z1+toit+.16,.045),(z1+toit+.2,.01)],'Zinc',6)
    elif creneaux:
        # Open below, or its own lid would lie in the same plane and leave the platform black.
        lathe(q,0,0,[(z1+.012,1.12*r),(z1+.012,.02)],'Pierre',n,caps=False)
        for k in range(8):
            f = Lieu(q,0,0,0,2*pi*(k+.5)/8)
            f.block(0,-.98*r,z1+.13,.42*r,.24*r,.28,m)
    for k in range(fentes):
        f = Lieu(q,0,0,0,(k-(fentes-1)/2)*.8)
        for z in ((z0+z1)/2-.2,z1-.95) if k%2 == 0 else ((z0+z1)/2+.35,):
            carre(f,0,-1.05*r-.012,z,.16,.42,'Grès clair')
            carre(f,0,-1.05*r-.02,z+.05,.07,.32,'reveal')


def corniche():
    """The rampart of the upper town with its walk, called the most beautiful balcony of Europe."""
    b = city_parts()
    ligne = [(float(bord_g(d)),float(d)) for d in np.arange(-74.,11.6,.6)]
    profil(b,ligne,((-.3,-4.6),(0.,-.1),(-.06,-.1),(-.06,.03),(0.,.03),(0.,.33),(-.04,.33),(-.04,.41),(.26,.41),(.26,-.05)),
           ('Muraille','Grès clair','Grès clair','Grès clair','Muraille','Grès clair','Grès clair','Grès clair','Muraille'),lambda x,d: float(ville(x,d)))
    for i,(x,d,a) in enumerate(pas(ligne,2.4)):
        if d < -52.:
            continue
        f, z, h = Lieu(b,x,d,0.,a), float(ville(x,d)), (1.-MUR_G*float(ravin_g(d)))*float(haut_g(d))
        # Buttresses, and relieving arches between them.
        f.add([(u,v,w) for u in (-.2,.2) for v,w in ((-.75,z-h-.6),(-.12,z-.35),(.1,z-.35),(.1,z-h-.6))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2)],'Muraille')
        if h > 1.9:
            arch(f,1.2,-.16,z-1.75,1.25,1.2,.62,'Muraille grise',12)
            archivolt(f,1.2,-.2,z-1.17,.625,.62,.1,.05,'Grès clair',12)
    # Watch turrets on the corners.
    for d in (-24.5,-7.2,7.9):
        x, z = float(bord_g(d)), float(ville(float(bord_g(d)),d))
        q = Lieu(b,x+.18,d,z)
        lathe(q,0,0,[(-1.1,.04),(-.8,.2),(-.45,.36),(-.3,.42),(.95,.42)],'Grès clair',14)
        lathe(q,0,0,[(.95,.52),(1.,.52),(1.75,.03)],'Ardoise foncée',14)
        for k in range(5):
            carre(Lieu(q,0,0,0,(k-1.)*.72),0,-.43,.35,.09,.34,'reveal')
    b.draw('Corniche',0,0,0)


corniche()


def saint_michel():
    """St Michael's church on the edge: a pale nave, a square tower with a slate onion and a lantern."""
    b = city_parts()
    x, d, turn = -15.2,4.6,radians(-50.)
    q = Lieu(b,x,d,float(ville(x,d)),turn)
    w, l, h = 2.1,3.9,1.85
    nef(q,w,l,h,1.45,'Enduit crème',toit='Ardoise',fond_=1.4)
    t, a = Lieu(q,-.1,-l/2-.45), 1.16
    t.block(0,0,1.1,a,a,5.,'Enduit crème')
    for k,g,span,y in cotes(t,a,a,True):
        pierres_d_angle(g,span,y,.1,3.5,pas_=.22)
        for z in (1.5,2.55,3.55):
            g.block(0,y-.03,z,span+.12,.1,.08,'Grès clair')
        arch(g,0,y-.012,2.7,.44,.72,.22,'Grès',10)
        arch(g,0,y-.02,2.74,.32,.62,.16,'reveal',10)
        if k:
            fenetre(g,0,y,.7,.2,.42,niv=1,verre='smoke')
    encadre(t,0,-a/2,.03,.46,.84,.07,.06)
    arch(t,0,-a/2-.014,.03,.46,.84,.23,'Porte',10)
    r = a/2*1.42
    rings(t,[[(k_*r*cos(pi/4+i*pi/2),k_*r*sin(pi/4+i*pi/2),z) for i in range(4)] for z,k_ in ((3.59,1.12),(3.64,1.1))],'Zinc')
    lathe(t,0,0,[(3.62,.8),(3.72,.74),(3.92,.66),(4.12,.5),(4.26,.31),(4.32,.27)],'Ardoise foncée',8,pi/8)
    lathe(t,0,0,[(4.32,.25),(4.62,.25)],'Enduit crème',8,pi/8)
    for i in range(8):
        carre(Lieu(t,0,0,0,i*pi/4),0,-.24,4.36,.09,.2,'reveal')
    lathe(t,0,0,[(4.62,.33),(4.66,.32),(4.76,.24),(4.9,.09),(5.3,.02)],'Ardoise foncée',8,pi/8)
    croix(t,0,0,5.26,.4)
    b.draw('Église Saint-Michel',0,0,0)
    libre.reserve(x-.4*sin(-turn),d-.35,w+.9,l+2.6,turn,fixed=True)


saint_michel()
for x,d,a in pas([(float(bord_g(d)),float(d)) for d in np.arange(-74.,9.6,.6)],.8):
    libre.reserve(*a_cote(x,d,a,.9),.9,2.3,a,fixed=True)
# A few houses behind the walk. None stands where it would take the evening sun from the abbey.
for x,d,turn,w,l,n in ((-20.2,1.6,.32,2.2,2.2,2),(-22.6,.7,.36,2.1,2.2,2),(-25.,-.2,.3,2.1,2.2,2),
                       (-22.2,-3.4,1.25,2.1,2.2,3),(-22.9,-6.,1.3,2.2,2.2,3),(-23.9,-8.6,1.3,2.2,2.2,3),(-24.6,-11.2,1.32,2.2,2.2,3),(-25.2,-24.,1.4,2.2,2.2,3),(-22.9,-26.4,1.42,2.2,2.2,3),
                       (-23.2,-28.9,1.42,2.2,2.2,3),(-23.6,-31.4,1.45,2.2,2.2,3),(-24.1,-34.,1.45,2.2,2.2,3),(-25.6,-14.,1.35,2.2,2.2,3)):
    batir(x,d,turn,w,l,n,zone='Ville haute',croupe=x < -21.)

# ---------------------------------------------------------------------------------------------------------------------
group('16  •  Plateau du Rham')


def rham_():
    b = city_parts()
    ligne = [(float(bord_d(d)),float(d)) for d in np.arange(3.6,-74.,-.6)]
    pied = lambda d: (1.-MUR_D*float(ravin_d(d)))
    profil(b,ligne,((-.26,-3.6),(0.,-.05),(-.05,-.05),(-.05,.06),(0.,.06),(0.,.42),(-.04,.42),(-.04,.5),(.24,.5),(.24,-.05)),
           ('Muraille','Grès clair','Grès clair','Grès clair','Muraille','Grès clair','Grès clair','Grès clair','Muraille'),lambda x,d: float(rham(x,d)))
    # Merlons
    for x,d,a in pas(ligne,.78):
        if d > -50.:
            Lieu(b,x,d,float(rham(x,d)),a).block(0,.1,.6,.4,.24,.24,'Muraille')
    for d,r,h,toit in ((3.4,.86,2.,1.25),(-4.6,.62,1.3,0),(-12.4,.8,1.9,1.15),(-20.6,.66,1.3,0),(-29.,.84,1.9,1.2),(-38.,.7,1.4,0)):
        x = float(bord_d(d))+.25
        z = float(rham(x,d))
        tour_ronde(b,x,d,z-3.9,z+h,r,toit=toit,vers=-.7,fentes=5)
        libre.reserve(x,d,2.7*r,2.7*r,fixed=True)
    # The old wall goes down to the abbey in steps, past a gate tower.
    (x0,d0,z0), (x1,d1,z1) = (14.,1.2,float(rham(14.2,1.2))+.3), (9.5,.2,1.5)
    L, t, n = hypot(x1-x0,d1-d0), atan2(d0-d1,x0-x1), 9
    q = Lieu(b,x1,d1,0.,t)
    for i in range(n):
        u, z = (i+.5)*L/n, z1+(z0-z1)*(i+.6)/n
        q.block(u,0,z/2-.4,L/n+.004,.44,z+.8,'Muraille')
        q.block(u,0,z+.03,L/n,.54,.07,'Grès clair')
        for e in (-.25,.25):
            q.block(u+e*L/n,-.1,z+.17,.18,.2,.22,'Muraille')
    g = Lieu(b,x1-.35,d1-.1,0.,t)
    g.block(0,0,1.4,1.3,1.3,3.6,'Muraille')
    for k,f,span,y in cotes(g,1.3,1.3):
        pierres_d_angle(f,span,y,.1,3.1,'Grès clair',.24)
        f.block(0,y-.04,3.16,span+.14,.14,.1,'Grès clair')
        arch(f,0,y-.012,.05,.66,1.1,.33,'Grès clair' if k else 'reveal',10)
        fenetre(f,0,y,2.05,.2,.42,niv=1,verre='amber')
    toiture(g,1.3,1.3,3.2,1.15,'Ardoise foncée',croupe=.63,o=.1)
    b.draw('Enceinte du Rham',0,0,0)
    libre.reserve((x0+x1)/2,(d0+d1)/2,L+1.6,1.5,t,fixed=True)
    # Three long barracks.
    b = city_parts()
    for x,d,turn,w in ((18.4,-7.6,-.3,5.6),(20.6,-15.4,-.34,6.2),(24.6,-2.2,-.26,5.6),(24.4,-24.6,-.38,6.4)):
        q = Lieu(b,x,d,float(rham(x,d)),turn)
        aile(q,w,1.9,1.72,((.16,.34),(.72,.34),(1.26,.3)),round(w/.5),mur='Enduit crème',faite=1.15,croupe=.7,lucarnes=((1.98,round(w/1.1),.26,.22),),souches=((-.3*w,.15),(.3*w,.15)),fond_=.6)
        libre.reserve(x,d,w+.6,2.6,turn,fixed=True)
    b.draw('Casernes du Rham',0,0,0)
    for i,pts in enumerate(([(16.6,1.4),(17.6,-4.2),(19.2,-10.6),(21.6,-19.4),(23.8,-30.)],[(17.4,-4.4),(21.,-5.),(28.,-6.6)],[(19.3,-11.),(24.,-12.4),(30.,-14.)])):
        line = lisse(pts,.8)
        p, r = parallele(line,.55), parallele(line,-.55)
        mesh('Gravel',[xyz(*e,float(rham(*e))+.03+.006*i) for a in zip(p,r) for e in a],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(p)-1)],'Gravier')
        for x,d,a in pas(line,.8):
            libre.reserve(x,d,.9,1.2,a,fixed=True)


rham_()

# ---------------------------------------------------------------------------------------------------------------------
group('17  •  Viaduc de Clausen')


def viaduc():
    """A railway viaduct with tall piers and a train."""
    (x0,d0), (x1,d1) = (6.2,25.4), (23.8,8.2)
    L, t = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
    b = city_parts()
    q = Lieu(b,x0,d0,0.,t)
    c, s = cos(t), sin(t)
    ds = lambda u: d0+s*u
    tablier = lambda u: au_haut(ds(u),.4415)
    k = lambda u: float(taille(ds(u)))
    arcs, u, bords = [], .5, []
    while u < L-1.2:
        e = 1.72*k(u)
        r = .39*e
        arcs.append((u+e/2,r,tablier(u+e/2)-.42*k(u)-r,r))
        bords.append((u,e))
        u += e
    bas = lambda u: float(sol(x0+c*u,ds(u)))-.4
    arches(q,-.36,.36,0.,L,arcs,lambda u: tablier(u)-.08,bas,'Muraille',n=12,anneau='Grès clair',pas_=.6)
    for u,e in bords:
        h, f = tablier(u)-.55*k(u), .12*k(u)
        q.add([(u+a,v,w) for a in (-f,f) for v,w in ((-.62*k(u),bas(u)),(-.4,h),(-.3,h),(-.3,bas(u)))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2)],'Muraille')
    m = 26
    for i in range(m):
        a, e = L*i/m, L*(i+1)/m
        q.add([(p,v,tablier(p)+w) for p in (a,e) for v,w in ((-.46,-.1),(-.46,.02),(-.4,.02),(-.4,.2),(-.33,.2),(-.33,.04),(.36,.04))],
              [(j,j+7,j+8,j+1) for j in range(6)],'Grès clair')
    # The train: red and white, no operator's mark.
    def rame(u0, n, l):
        for j in range(n):
            a = u0+j*(l+.05)
            for i in range(4):
                p, r = a+l*i/4, a+l*(i+1)/4
                for lo,hi,w,m_ in ((.1,.2,.2,'2e3338'),(.2,.34,.25,'c8322b'),(.34,.55,.252,'smoke'),(.55,.66,.25,'f2efe8')):
                    q.add([(e,v,tablier(e)+z*1.12) for e in (p,r) for z in (lo,hi) for v in (-w,w)],[(0,4,6,2),(5,1,3,7),(2,6,7,3)]+([(0,2,3,1)] if i == 0 else [(4,5,7,6)] if i == 3 else []),m_)
                q.add([(e,v,tablier(e)+z) for e in (p,r) for v,z in ((-.25,.74),(-.17,.8),(.17,.8),(.25,.74))],[(0,4,5,1),(1,5,6,2),(2,6,7,3)],'d5d3cc')
                e = (p+r)/2
                f = tablier(e)
                for o in (-.13,.13):
                    q.block(e+o*l/1.6,-.256,f+.5,.6*l/8,.012,.15,'honey')
    rame(.42*L,5,1.5)
    b.draw('Viaduc de Clausen',0,0,0)
    libre.reserve((x0+x1)/2,(d0+d1)/2,L,1.1,t,fixed=True)


viaduc()

# ---------------------------------------------------------------------------------------------------------------------
group('18  •  Kirchberg')


def pose(u, top):
    """The place on the far ground that appears at u and top, and the size of a frame metre there."""
    a, b = 30., 111.
    for _ in range(36):
        d = (a+b)/2
        z = float(lointain(lens.x+u/lens.scale(d,fond(d)),d))
        a, b = (d,b) if lens.see(0.,d,z)[1] > top else (a,d)
    k = lens.scale(d,z)
    return lens.x+u/k, d, z, 1./k


def au_loin(b, name, u, top, turn=0., *, haze=None, flood=.5, scale=1., sink=.06):
    x, d, z, k = pose(u,top)
    bd.put(b,name,x,d,z-sink,turn,haze=vale.air(d)*.8 if haze is None else haze,flood=flood,scale=k*scale,paint=d > vale.paint,sky=vale.sky)
    libre.reserve(x,d,1.6*k*scale,1.2*k*scale,fixed=True)


def thungen():
    """Fort Thüngen: a broad wall with three round towers, each with a gilded acorn on its roof."""
    b = city_parts()
    b.block(0,.35,.32,1.5,.9,.84,'Muraille')
    b.block(0,.35,.77,1.56,.96,.07,'Grès clair')
    toiture(Lieu(b,0,.35),1.5,.9,.8,.3,'Ardoise',croupe=.4,o=.02)
    for u,v in ((-.72,-.02),(0,-.2),(.72,-.02)):
        lathe(b,u,v,[(-.2,.31),(.1,.285),(.86,.27),(.9,.3),(.97,.3)],'Muraille',18)
        lathe(b,u,v,[(.97,.335),(1.,.33),(1.26,.04)],'Ardoise foncée',18)
        lathe(b,u,v,[(1.24,.03),(1.27,.075),(1.31,.085),(1.33,.07),(1.39,.05),(1.44,.012)],'Or',10)
        for k in range(3):
            f = Lieu(b,u,v,0.,(k-1)*.8)
            carre(f,0,-.285,.55,.075,.16,'reveal')
            carre(f,0,-.292,.18,.05,.17,'reveal')
    au_loin(b,'Fort Thüngen',-8.25,.4342,.04,haze=.13,scale=1.16)


def musee():
    """The museum behind the fort: pale limestone volumes and glass roofs that rise to a point."""
    b = city_parts()
    for u,v,w,l,h in ((0,0,1.5,.8,.62),(-.62,.3,.6,.9,.8),(.62,.3,.6,.9,.74)):
        b.block(u,v,h/2-.1,w,l,h+.2,'Calcaire')
        b.block(u,v,h+.02,w+.03,l+.03,.05,'Grès clair')
    for i in range(6):
        carre(b,-.5+.2*i,-.41,.14,.11,.34,'honey' if i%2 else 'cool')
    for u,v,r,z0,z1 in ((0,.1,.34,.6,1.3),(-.62,.3,.24,.8,1.16),(.62,.3,.24,.74,1.1)):
        rings(b,[[(u+k*r*cos(pi/4+i*pi/2),v+k*r*sin(pi/4+i*pi/2),z) for i in range(4)] for z,k in ((z0,1.1),(z0+.22,1.),(z1,.04))],'Blue glass')
        for i in range(4):
            a = pi/4+i*pi/2
            b.tube((u+r*cos(a),v+r*sin(a),z0+.22),(u,v,z1),.014,'f4efe4',n=3)
    au_loin(b,'Musée du Kirchberg',-6.95,.4292,-.06,haze=.2,scale=1.3)


def philharmonie():
    """The Philharmonie: a white oval drum behind rows of slender columns."""
    b = city_parts()
    m, a, c = 44, .72, .46
    ovale = lambda k, z: [(k*a*cos(2*pi*i/m),k*c*sin(2*pi*i/m),z) for i in range(m)]
    rings(b,[ovale(.8,-.2),ovale(.8,.66)],'cool')
    rings(b,[ovale(1.12,-.2),ovale(1.12,.04),ovale(.8,.04)],'Calcaire')
    for r,n in ((1.04,56),(.94,46)):
        for i in range(n):
            t = 2*pi*(i+.5*(r < 1.))/n
            if sin(t) < .35:
                b.vertical(r*a*cos(t),r*c*sin(t),.03,.68,.0155,'fbf9f3',n=4)
    rings(b,[ovale(1.1,.66),ovale(1.1,.74),ovale(.75,.76),ovale(.72,.95),ovale(.6,.99)],'fbf9f3')
    b.face([(x,y,.985) for x,y,_ in ovale(.6,0.)],'e4e4df')
    au_loin(b,'Philharmonie',-6.02,.4328,.1,haze=.15,flood=.8,scale=.98)


thungen()
musee()
philharmonie()
for u,top,h,w,l,style,crown,tone,turn in (
        (-12.3,.4295,1.55,.7,.6,'glass','flat','6f8ba0',.3), (-11.2,.428,2.05,.62,.56,'fins','flat',None,.25), (-10.1,.4288,1.25,.95,.5,'ribbon','flat',None,.2),
        (-3.95,.4288,1.5,.8,.5,'glass','flat','6f8ba0',.12), (-2.75,.428,1.2,1.,.5,'ribbon','flat',None,-.1), 
        (.75,.4282,1.1,1.3,.55,'ribbon','flat',None,.05), (2.15,.4275,1.7,.66,.56,'glass','slope','7b97a8',-.2), (3.3,.4285,1.2,.9,.5,'stone','flat',None,-.1), (4.75,.4285,1.05,1.2,.5,'glass','flat','6f8ba0',-.15),
        (6.3,.428,1.5,.62,.52,'glass','flat','86a3b3',-.25), (7.6,.4285,.95,1.1,.5,'slab','flat',None,-.2)):
    au_loin(bd.skyscraper(h,w,l,style=style,crown=crown,tone=tone,pitch=.11,storey=.125,lit=.42,podium=False),'Kirchberg • tour',u,top,turn,haze=.2+.3*(top < .4285),flood=0.)


def tours_dorees():
    """Two slim slabs with a golden mesh in front of their windows."""
    mur = bd.facade('d8a63c',.11,.125,pane=(.62,.55),frame='e8bd58',glass=('4a3a24','b08f55'),lit=.42)
    for u in (-1.3,-.5):
        b = city_parts()
        b.block(0,0,1.,.52,.4,2.1,mur)
        b.block(0,0,2.07,.54,.42,.05,'c79433')
        au_loin(b,'Kirchberg • tour dorée',u,.4275,.1,haze=.26,flood=.2)


tours_dorees()


def pont_rouge():
    """The red steel bridge high across the valley: a box girder on two pairs of raking legs."""
    d = 31.
    k = 1./lens.scale(d,float(fond(d)))
    z1 = au_haut(d,.4065)
    b = city_parts()
    q = Lieu(b,lens.x-20.4*k,d,0.,.04,k)
    z1 /= k
    bas = float(fond(d))/k-.3
    q.block(0,0,z1-.14,12.4,.5,.24,'Pont rouge')
    q.block(0,0,z1,12.4,.72,.05,'a8a49c')
    for v in (-.35,.35):
        q.block(0,v,z1+.14,12.4,.03,.025,'Pont rouge')
        for i in range(62):
            q.block(-6.15+.2*i,v,z1+.08,.02,.03,.13,'Pont rouge')
    for s in (-1,1):
        for v in (-.17,.17):
            q.add([(s*u,v+w,z) for u,z in ((3.25,bas),(3.6,bas),(1.55,z1-.2),(1.05,z1-.2)) for w in (-.09,.09)],
                  [(0,2,4,6)[::-s],(1,3,5,7)[::s],(0,1,3,2)[::s],(2,3,5,4)[::s],(4,5,7,6)[::s],(6,7,1,0)[::s]],'Pont rouge')
        q.block(s*3.4,0,bas+.1,.7,.7,.4,'Béton')
    q.block(6.25,.1,(z1+bas)/2-.2,1.1,1.3,z1-bas+.36,'Muraille')
    q.block(6.25,.1,z1+.02,1.2,1.4,.09,'Grès clair')
    for i in range(7):
        q.block(-5.6+1.86*i,-.3,z1+.36,.02,.02,.7,'Zinc')
    b.draw('Pont Grande-Duchesse Charlotte',0,0,0)


pont_rouge()

# ---------------------------------------------------------------------------------------------------------------------
group('19  •  Collines')
loin = bd.hills('Collines du Grünewald',[(-31,1.3),(-22,1.45),(-14,1.25),(-7,1.),(-1,1.05),(5,1.3),(11,1.62),(17,1.7),(24,1.45),(31,1.3)],d=182.,foot=.4195,haze=.6,sky=.16,seed=4,detail=.6)
milieu = bd.hills('Grünewald',[(-31,.9),(-24,.85),(-17,.7),(-10,.55),(-3,.5),(3,.62),(9,.95),(15,1.2),(22,1.15),(31,1.)],d=150.,foot=.422,haze=.42,sky=.1,seed=8,detail=.7,lights=10)
pres = bd.hills('Bois de Weimershof',[(-31,.6),(-22,.5),(-14,.3),(-6,.2),(2,.2),(8,.38),(14,.62),(20,.72),(31,.7)],d=126.,foot=.4245,haze=.28,seed=11,detail=.76,lights=12)
for u,h,a in ((3.5,1.45,.2),(4.6,1.55,1.2),(5.75,1.45,.7),(12.4,1.5,1.7),(13.7,1.45,.5),(-13.2,1.4,1.4),(-12.,1.45,.9)):
    bd.put(bd.turbine(h,angle=a,tone='a3afb9'),'Éolienne',*loin.crest(u),.2,haze=.08,sky=.2,paint=True)

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Arbres')
TONS = ('46632f','5f8238','7c9f48','9aba5c','b9cc72',      # 0-4 beech, lime, apple
        '3c5a33','54773a','6f9346','8dac58',                # 5-8 chestnut, alder
        '2c4a38','3d6147','557a55',                         # 9-11 spruce
        '7f9c56','9cb76b','bccd86',                         # 12-14 willow, poplar
        '5d2f33','7c3f3c','9c5647',                         # 15-17 copper beech
        'b98a2e','dcae45','efcf6c',                         # 18-20 maple
        'd8412f','f0b545')                                  # 21-22 apples and pears
feuille = Batch([foliage('Feuille '+h,h) for h in TONS]
                +[foliage('Cime '+h,h,(k,(8.,8.,8.),.05)) for h,k in (('486a34','2f4a24'),('3b5a3b','284029'),('2f5240','1f3a2c'),('7c9653','566f39'),('532c2e','361b1e'),('a87d2c','7a5a20'))])
ESSENCES = {'hetre':((0,1,2,2,3),23), 'tilleul':((1,2,3,3,4),23), 'marronnier':((5,6,7,7,8),24), 'epicea':((9,10,11,11,10),25), 'saule':((12,13,14,13,14),26),
            'peuplier':((12,13,14,13,8),26), 'pourpre':((15,16,17,16,17),27), 'erable':((18,19,20,19,20),28), 'pommier':((1,2,3,2,7),23)}
bois, vent, plantes = city_parts(), Random(77), []
for name,tone,shade in (('Écorce claire','b9ad98','8b7f6c'), ('Écorce','6d5442','4a382b')):
    surface(name,tone,.85,texture=(shade,(5.,5.,1.2),.01))


def touffe(p, w, h, tones, n, leaf=1.):
    """Leaves round the end of a branch, the light ones on top."""
    for j in range(n):
        a, u = 2.4*j+vent.uniform(-.4,.4), vent.uniform(-.8,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*vent.uniform(.2,.32)
        feuille.face([base,mid-t,tip,mid+t],vent.choice(tones[1:] if u > .1 else tones[:2]))
        for _ in range(2):
            q = p.lerp(tip,vent.uniform(.35,1.05))
            e = q+(out*.3+side*vent.choice((-.42,.42))+up*vent.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*vent.uniform(.14,.21)
            m = q.lerp(e,.3)
            feuille.face([m-s,e,m+s],vent.choice(tones[1:] if u > -.1 else tones[:2]))


def coeur(x, d, z, w, h, tone, n=7):
    """The dark inside of a crown."""
    rows, turn = [], vent.uniform(0.,1.)
    for t in (-.95,-.4,.3,.93):
        row = []
        for j in range(n):
            q, a = vent.uniform(.8,1.16)*w*sqrt(1-t*t), 2*pi*(j+turn)/n
            row.append(xyz(x+q*cos(a),d+q*sin(a),z+h*t*vent.uniform(.9,1.1)))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            feuille.face([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],tone)
    feuille.face(rows[-1],tone)


def arbre(x, d, h, kind='hetre', z=None, large=1., pres_=None):
    """One tree. Its kind decides about trunk, outline and colour."""
    z = sol(x,d) if z is None else z
    n = pres_ if pres_ is not None else 2 if d < -34. else 1 if d < 8. else 0
    tones, core = ESSENCES[kind]
    span = TreeSpan(x,d,z,feuille,bois)
    if kind in ('epicea','peuplier'):
        # A cone of drooping branches, or a slender column.
        cone = kind == 'epicea'
        m = ((26,20),(44,30),(64,44),(80,60))[n][0 if cone else 1]
        bois.tube((x,d,z-.2),(x,d,z+.5*h),.022*h,'Écorce',.01*h,5)
        coeur(x,d,z+(.46 if cone else .52)*h,(.13 if cone else .1)*h*large,(.4 if cone else .46)*h,core,6)
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+vent.uniform(-.2,.2)
            w = large*h*((.27*(1.02-t)) if cone else (.13*sin(pi*(.14+.8*t))**.7))
            p, side = xyz(x+w*cos(a),d+w*sin(a),z+h*(.1+.86*t)), xyz(-sin(a),cos(a),0)
            if cone:
                q = xyz(x+.2*w*cos(a),d+.2*w*sin(a),z+h*(.17+.83*t))
                feuille.face([q,p-side*(.4*w+.02*h)+up*.015*h,p-up*.045*h,p+side*(.4*w+.02*h)+up*.015*h],vent.choice(tones[1:] if j%3 else tones[:2]))
            else:
                side = side*.05*h
                feuille.face([p-side-up*.05*h,p+up*.12*h-xyz(cos(a),sin(a),0)*.03*h,p+side-up*.05*h,p-up*.12*h],vent.choice(tones[1:] if j%3 else tones[:2]))
    else:
        low = {'saule':.12,'pommier':.28}.get(kind,.24)
        m, leaves_ = ((8,7),(15,9),(25,11),(44,12))[n]
        bois.tube((x,d,z-.2),(x,d,z+(low+.2)*h),.03*h,'Écorce',.014*h,5)
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+vent.uniform(-.2,.2)
            w = large*h*.31*sin(pi*(.2+.74*t))*(1. if j%5 else .6)
            c = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.86-low)*t))
            k = h*vent.uniform(.16,.2)*(15/m)**(.34 if m > 15 else .42)
            touffe(c,k*large,k*(1.35 if kind == 'saule' else 1.),tones,leaves_,(.86,.84,.78,.72)[n])
            if kind == 'pommier' and n and j%2:
                e = c+xyz(cos(a),sin(a),.2)*k*.8
                feuille.face([e-up*.035,e+xyz(.035,-.02,0),e+up*.035,e-xyz(.035,-.02,0)],21 if (j+round(9*h))%3 else 22)
        coeur(x,d,z+h*(.5*low+.46),(.2,.19,.18,.18)[n]*large*h,(.4-.5*low)*h,core)
    span.finish()


def buisson(x, d, r, kind='marronnier', z=None):
    """A low bush."""
    z = sol(x,d) if z is None else z
    tones, core = ESSENCES[kind]
    span = TreeSpan(x,d,z,feuille)
    coeur(x,d,z+.45*r,.72*r,.6*r,core,6)
    touffe(xyz(x,d,z+.5*r),1.05*r,.85*r,tones,11 if d < -8. else 7,.9)
    span.finish()


def range_():
    """Hand the trees over in rows, so that near ones hide far ones."""
    global bois
    bois.draw('Crown clusters • branches',0,0,0)
    bois = city_parts()
    ob = feuille.flush('Crown clusters')
    if ob:
        ob['breeze'] = .3


def plante(x, d, h, kind='hetre', large=1., z=None, libre_=None, pres_=None):
    """Note a tree. It is dropped where something stands already."""
    r = (.13 if kind in ('epicea','peuplier') else .2)*h if libre_ is None else libre_
    if r and not libre.fits(x,d,2*r,2*r):
        return False
    plantes.append((d,x,h,kind,large,z,pres_))
    libre.reserve(x,d,1.2*r,1.2*r,fixed=True)
    return True


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Jardins en terrasses')
surface('Verre de serre','c4dcd8',.14,.1)
surface('Haie','55783a',.9,texture=('36532a',(6.,6.,6.),.03))
potager, verdure, fleurs, vigne, serres = city_parts(), city_parts(), city_parts(), Batch(feuille.palette), city_parts()
jardin = Random(12)
CULTURES = (('Feuille 9aba5c','Feuille b9cc72',.1,.075), ('Feuille 5f8238','Feuille 7c9f48',.13,.06), ('7ea468','a2c07f',.11,.085), ('Feuille 7c3f3c','Feuille 9c5647',.09,.07),
            ('Feuille 7c9f48','Feuille 9aba5c',.16,.055), ('Feuille bccd86','Feuille 9cb76b',.12,.07))


def fleur(x, d, z, tone, r=.05):
    a = jardin.uniform(0,pi)
    for t in (a,a+pi/2):
        u, v = r*cos(t), r*sin(t)
        fleurs.face([(x-u,d-v,z),(x,d,z-r*.5),(x+u,d+v,z),(x,d,z+r*.9)],tone)


def rang(p, q, h, w, a, b):
    """A planted ridge between two points, with a ragged top."""
    L = hypot(q[0]-p[0],q[1]-p[1])
    n = max(3,round(L/.15))
    ux, ud = (q[0]-p[0])/L, (q[1]-p[1])/L
    line = [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,p[2]+(q[2]-p[2])*i/n,h*jardin.uniform(.62,1.15)*(.25 if i in (0,n) else 1.)) for i in range(n+1)]
    for i,((x,d,z,e),(X,D,Z,E)) in enumerate(zip(line,line[1:])):
        for s in (-1,1):
            g = [(x+s*w*ud,d-s*w*ux,z),(X+s*w*ud,D-s*w*ux,Z),(X,D,Z+E),(x,d,z+e)]
            verdure.face(g if s > 0 else g[::-1],a if (i+(s > 0))%2 else b)


def planche(P, m='Terre', h=.055):
    """A raised bed through four corners."""
    top = [(x,d,z+h) for x,d,z in P]
    potager.face(top,m)
    for i in range(4):
        a, b = P[i], P[(i+1)%4]
        potager.face([(a[0],a[1],a[2]-.05),(b[0],b[1],b[2]-.05),(b[0],b[1],b[2]+h),(a[0],a[1],a[2]+h)],m)


def haie(p, q, h=.26, t=.13):
    x, d, z = ((a+b)/2 for a,b in zip(p,q))
    h += .006*(len(verdure.fs)%7)
    Lieu(verdure,x,d,z-.04,atan2(q[1]-p[1],q[0]-p[0])).block(0,0,h/2,hypot(q[0]-p[0],q[1]-p[1]),t,h,'Haie')


def cloture(p, q, h=.3):
    """A wooden fence."""
    L = hypot(q[0]-p[0],q[1]-p[1])
    f = Lieu(potager,*((a+b)/2 for a,b in zip(p,q)),atan2(q[1]-p[1],q[0]-p[0]))
    n = max(2,round(L/.5))
    for i in range(n+1):
        f.block((i/n-.5)*L,0,h/2-.05,.045,.045,h+.1,'Chêne')
    for z in (.42*h,.86*h):
        f.block(0,-.03,z,L,.02,.05,'Planches')


def cabane(x, d, z, turn, w=1., l=.8):
    q = Lieu(potager,x,d,z,turn)
    m = jardin.choice(('Planches','Chêne','6d8a7b','8a5546','Planches'))
    q.block(0,0,.3,w,l,.78,m)
    for i in range(6):
        carre(q,((i+.5)/6-.5)*w,-l/2-.006,.0,.012,.66,'Chêne')
    carre(q,-.18*w,-l/2-.014,.02,.27,.5,'Porte verte')
    fenetre(q,.24*w,-l/2,.26,.2,.2,niv=1,verre='honey' if jardin.random() < .4 else 'smoke',pierre='Menuiserie')
    toiture(q,w,l,.68,.34,jardin.choice(('Ardoise claire','Zinc','Ardoise')),mur=m,o=.08,rive='Chêne')


def serre(x, d, z, turn, w=1.5, l=.8):
    q = Lieu(serres,x,d,z,turn)
    q.block(0,0,.06,w,l,.16,'Muret')
    for s in (-1,1):
        tourne(q,[(-w/2,s*l/2,.14),(w/2,s*l/2,.14),(w/2,s*l/2,.44),(-w/2,s*l/2,.44)],'Verre de serre',(0,0,.2))
        tourne(q,[(-w/2,s*l/2,.44),(w/2,s*l/2,.44),(w/2,0,.74),(-w/2,0,.74)],'Verre de serre',(0,0,.2))
        tourne(q,[(s*w/2,-l/2,.14),(s*w/2,l/2,.14),(s*w/2,l/2,.44),(s*w/2,0,.74),(s*w/2,-l/2,.44)],'Verre de serre',(0,0,.2))
        for i in range(7):
            u = (i/6-.5)*w
            q.tube((u,s*(l/2+.006),.14),(u,s*(l/2+.006),.44),.011,'Menuiserie',n=3)
            q.tube((u,s*(l/2+.006),.44),(u,0,.748),.011,'Menuiserie',n=3)
    for s in (-1,1):
        for v,z in ((-l/2,.44),(-.13,.67),(.13,.67),(l/2,.44)):
            q.tube((s*(w/2+.006),v,.14),(s*(w/2+.006),v,z),.012,'Menuiserie',n=3)
        q.tube((s*(w/2+.006),-l/2,.44),(s*(w/2+.006),l/2,.44),.012,'Menuiserie',n=3)
    q.tube((-w/2,0,.75),(w/2,0,.75),.016,'Menuiserie',n=4)


def parcelle(cote, k, d0, L):
    """A function from shares of the plot (along the wall, away from the edge) to the scene."""
    n = len(GRADINS_G) if cote < 0 else len(GRADINS_D)
    a, b = (ligne_g(k),ligne_g(k+1) if k+1 < n else bord_g) if cote < 0 else (ligne_d(k),ligne_d(k+1) if k+1 < n else bord_d)
    def at(s, t):
        d = d0+s*L
        x0, x1 = float(a(d)), float(b(d))
        x = x0+cote*.3+(x1-x0-cote*.48)*t
        return x, d, float(etage_g(k,d) if cote < 0 else etage_d(k,d))+.02
    return at


def jardiner(at, L, kind):
    along = atan2(at(.6,.5)[1]-at(.4,.5)[1],at(.6,.5)[0]-at(.4,.5)[0])
    if kind == 'potager':
        n = max(2,round(L/1.35))
        for i in range(n):
            a, b = (i+.07)/n, (i+.93)/n
            P = [at(a,.1),at(b,.1),at(b,.86),at(a,.86)]
            planche(P if P[0][0] > P[3][0] else P[::-1])
            for j in range(3):
                c, s = jardin.choice(CULTURES), a+(b-a)*(j+.5)/3
                for t0,t1 in ((.13,.46),(.5,.83)):
                    if jardin.random() < .4:
                        c = jardin.choice(CULTURES)
                    p, q = at(s,t0), at(s,t1)
                    rang((*p[:2],p[2]+.05),(*q[:2],q[2]+.05),*c[2:],*c[:2])
    elif kind == 'vigne':
        for t in (.16,.5,.84):
            n = round(L/.42)
            for i in range(n+1):
                x, d, z = at(.03+.94*i/n,t)
                if i%2 == 0:
                    potager.vertical(x,d,z-.1,z+.56,.014,'Chêne',.012,n=4)
                p = xyz(x,d,z+.36)
                span = TreeSpan(x,d,z,vigne)
                for j in range(7):
                    a, u = 2.4*j+jardin.uniform(-.4,.4), jardin.uniform(-1.,1.)
                    c = p+xyz(.17*cos(along)*cos(a)+.05*sin(a),.17*sin(along)*cos(a)+.05*sin(a),.19*u)
                    s, v = xyz(cos(a),sin(a),.3)*.075, up*.07
                    vigne.face([c-s,c-v,c+s,c+v],jardin.choice((1,2,3,3,8) if u > -.2 else (0,1,5)))
                span.finish()
    elif kind in ('verger','ruches'):
        for i in range(max(2,round(L/1.15))):
            for t in (.28,.74):
                x, d, z = at((i+.5+jardin.uniform(-.2,.2))/max(2,round(L/1.15)),t+jardin.uniform(-.1,.1))
                plante(x,d,jardin.uniform(.85,1.25),'pommier',1.05,z,.2)
        if kind == 'ruches':
            for i in range(4):
                x, d, z = at(.3+.12*i,.93)
                Lieu(potager,x,d,z,along).block(0,0,.14,.2,.2,.24,('e8c25a','8fb0bd','f0ead8','c9705a')[i])
                Lieu(potager,x,d,z,along).block(0,0,.275,.25,.25,.03,'Zinc')
    elif kind in ('cabane','serre'):
        x, d, z = at(.26,.6)
        turn = along if at(.5,1.)[0] < at(.5,0.)[0] else along+pi
        (cabane if kind == 'cabane' else serre)(x,d,z,turn+jardin.uniform(-.06,.06))
        jardiner(lambda s,t: at(.55+.45*s,t),.45*L,'potager')
    elif kind == 'fleurs':
        for t in (.2,.5,.8):
            c = jardin.choice((('e2553f','f07a52'),('f4c33c','f8dd7a'),('e58fb1','f3bfd2'),('fbf4ea','c9a7dd'),('7f6bb5','b6a3d8')))
            p, q = at(.05,t), at(.95,t)
            rang(p,q,.09,.1,'Feuille 5f8238','Feuille 7c9f48')
            for i in range(round(L*7)):
                x, d, z = at(jardin.uniform(.05,.95),t+jardin.uniform(-.07,.07))
                fleur(x,d,z+jardin.uniform(.07,.13),jardin.choice(c))


def escalier(line, k, d, cote, bas, haut_, large=.42):
    """Stone steps along a terrace wall."""
    x, a = float(line(d)), atan2(1.,float(line(d+.4)-line(d-.4))/.8)
    n = max(3,round((haut_-bas)/.12))
    q = Lieu(potager,x,d,bas,a)
    for i in range(n):
        h = (haut_-bas)*(i+1)/n
        q.block(-1.2+1.25*(i+.5)/n,cote*(large/2),h/2-.1,1.25/n,large,h+.2,'Pierre')
    q.block(.3,cote*(large/2),(haut_-bas)/2-.1,.5,large,haut_-bas+.2,'Pierre')


def jardins():
    genres = ['potager','verger','vigne','cabane','potager','fleurs','verger','potager','ruches','vigne','serre','potager','verger','cabane']
    i = 0
    for cote,n,debut,fin in ((-1,5,-62.,1.),(1,4,-46.,4.5)):
        for k in range(n):
            d = debut+jardin.uniform(0.,2.)
            while d < fin:
                L = jardin.uniform(3.1,4.6)
                at = parcelle(cote,k,d,L)
                pts = [at(s,t)[:2] for s in (.1,.5,.9) for t in (.2,.8)]
                if all(libre.fits(*p,.3,.3) for p in pts):
                    kind = genres[i%len(genres)]
                    i += 1
                    if abs(at(.5,0.)[0]-at(.5,1.)[0]) < 1. and kind in ('cabane','serre'):
                        kind = 'fleurs'
                    if k == n-1 and i%3:
                        kind = 'pre'
                    jardiner(at,L,kind)
                    if kind != 'pre':
                        (haie if i%5 < 2 else cloture)(at(-.02,.06),at(-.02,.94))
                    if kind in ('potager','cabane','serre','vigne','fleurs'):
                        for s,t in ((.25,.5),(.75,.5)):
                            libre.reserve(*at(s,t)[:2],abs(at(.5,1.)[0]-at(.5,0.)[0])*.8,.46*L,0.,fixed=True)
                d += L+.35
    for k,d in ((1,-14.4),(2,-15.6),(3,-16.4),(4,-17.6),(1,-51.),(2,-50.),(3,-49.),(2,-34.),(3,-33.),(4,-31.6),(4,-50.)):
        escalier(ligne_g(k),k,d,-1,float(etage_g(k-1,d)),float(etage_g(k,d)))
    for k,d in ((0,-13.),(1,-14.6),(2,-16.),(3,-17.),(0,-34.),(1,-32.6),(2,-31.),(3,-29.6)):
        escalier(ligne_d(k),k,d,1,float(etage_d(k-1,d)),float(etage_d(k,d)))


# Houses fill the rest of Grund, then the gardens take the slopes.
for _ in range(900):
    d = sort.uniform(-64.,-13.5)
    x = sort.uniform(float(rive_d(d))+1.6,min(float(pied_d(d))-1.,24.))
    if d > -20. and x < 7.:
        continue
    a = float(np.interp(d,[p[1] for p in HAUTE],[atan2(1.,(q[0]-p[0])/max(.05,q[1]-p[1])) for p,q in zip(HAUTE,HAUTE[1:]+HAUTE[-1:])])) if d > -36. else 2.3
    batir(x,d,a+sort.choice((0.,pi/2,pi,-pi/2))+sort.uniform(-.06,.06),sort.uniform(1.6,2.),sort.uniform(1.8,2.1),sort.choice((2,2,3,3)),jeu=.16,pignon=sort.random() < .3,croupe=sort.random() < .2)
for x,d,turn,n in ((-14.4,-33.,1.75,2),(-14.,-36.2,1.72,2),(-14.2,-39.4,1.75,3),(-13.6,-42.6,1.8,2),(-9.4,-54.6,1.95,2),(-8.6,-57.2,2.,3)):
    batir(x,d,turn,sort.uniform(1.8,2.1),1.9,n,croupe=n == 3)
jardins()

# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Parvis, quais et promeneurs')
mobilier, foule, luzes = city_parts(), city_parts(), []
habits = ('c94f3d','f0c04a','3f6fa8','efe6d6','5f8f5a','8a4f7d','2f3f55','e08a4a','d9d2c4','7fa8b8')
cheveux, peaux = ('49342a','322a23','c9a279','8a8178','2a2422'), ('c98f68','e0ad86','a8714e','8a5a3c')


def quidam(x, d, z, a=0., h=.42, assis=False):
    """One person who looks along the heading a."""
    q = Lieu(foule,x,d,z,a,h)
    haut_, bas_ = sort.choice(habits), sort.choice(('293445','443b3a','4a595f','594236','c9bda6'))
    if assis:
        for s in (-1,1):
            q.tube((0,s*.075,.46),(.27,s*.075,.46),.05,bas_,n=4)
            q.tube((.27,s*.075,.46),(.29,s*.075,0.),.042,bas_,n=4)
        w = .02
    else:
        e = sort.uniform(.02,.1)
        for s in (-1,1):
            q.tube((s*e,s*.07,0.),(0,s*.045,.47),.052,bas_,n=4)
        w = 0.
    lathe(q,0,0,[(.42+w,.105),(.78+w,.14),(.83+w,.06)],haut_,6)
    lathe(q,0,0,[(.83+w,.05),(.88+w,.085),(.95+w,.075)],sort.choice(peaux),6)
    lathe(q,0,0,[(.92+w,.095),(.98+w,.085),(1.02+w,.02)],sort.choice(cheveux),6)


def groupe(x, d, z, n, r=.24):
    for i in range(n):
        a = 2*pi*i/n+sort.uniform(-.5,.5)
        k = r if n > 1 else 0.
        quidam(x+k*cos(a),d+k*sin(a),z,a+pi if n > 2 else sort.uniform(0,6.28),sort.uniform(.38,.44)*(.7 if i > 1 and sort.random() < .4 else 1.))


def lanterne(x, d, z, h=1.25, watts=0., mural=None):
    """A cast-iron lamp. Only some carry a real light."""
    lathe(mobilier,x,d,[(z-.05,.05*h),(z+.1*h,.036*h),(z+.2*h,.019*h),(z+.78*h,.014*h),(z+.8*h,.045*h)],'Fer',6)
    lathe(mobilier,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'opal',6)
    lathe(mobilier,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Fer',6)
    if watts:
        luzes.append((x,d,z+.86*h,watts))


def banc(x, d, z, turn):
    f = Lieu(mobilier,x,d,z,turn)
    for u in (-.28,.28):
        f.block(u,0,.08,.05,.2,.16,'Pierre')
    f.block(0,-.03,.175,.76,.2,.03,'Chêne')
    f.block(0,.09,.31,.76,.03,.11,'Chêne')


def table(x, d, z, tone):
    """A café table under a parasol, with two guests."""
    f = Lieu(mobilier,x,d,z,sort.uniform(0,1.5))
    f.vertical(0,0,0,1.0,.016,'Menuiserie',.016,n=5)
    lathe(f,0,0,[(.26,.2),(.285,.2)],'Chêne',10)
    f.face([(.2*cos(2*pi*i/10),.2*sin(2*pi*i/10),.287) for i in range(10)],'Chêne')
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(.6*cos(a),.6*sin(a),.82),(.6*cos(b),.6*sin(b),.82),(0,0,1.03)],tone if i%2 else 'Toile')
        f.face([(.6*cos(b),.6*sin(b),.82),(.6*cos(a),.6*sin(a),.82),(.6*cos(a),.6*sin(a),.76),(.6*cos(b),.6*sin(b),.76)][::-1],tone if i%2 else 'Toile')
    for a in (.4,2.6,4.4):
        f.block(.36*cos(a),.36*sin(a),.1,.16,.16,.2,'Chêne')
        if sort.random() < .75:
            X, D, Z = f.point(.36*cos(a),.36*sin(a),0.)
            quidam(X,D,Z,f.turn+a+pi,.4,True)


SOL_P = .078                                                        # the paving of the forecourt
for u,v in ((-1.7,-8.9),(.3,-9.2),(2.3,-9.),(4.2,-8.6),(-3.6,-3.3)):
    x, d = a_l_abbaye(u,v)
    lathe(mobilier,x,d,[(SOL_P-.05,.3),(SOL_P+.05,.3),(SOL_P+.05,.24)],'Pierre',8,pi/8)
    plante(x,d,sort.uniform(1.45,1.6),'tilleul',.95,SOL_P,0.,1)
for u,v,tone in ((3.9,-3.3,'c9503f'),(2.8,-3.9,'c9503f'),(4.2,-4.7,'c9503f'),(3.1,-5.2,'c9503f'),(4.4,-6.1,'c9503f')):
    table(*a_l_abbaye(u,v),SOL_P,tone)
for u,v,w in ((-2.6,-4.7,46.),(-.7,-7.6,46.),(1.5,-7.7,46.),(1.4,-3.2,0.),(-1.4,-3.2,0.),(4.6,-7.4,40.),(-2.7,-2.6,40.)):
    lanterne(*a_l_abbaye(u,v),SOL_P,1.35,w)
for u,v,a in ((-1.6,-7.9,0.),(.4,-8.1,0.),(2.4,-7.9,0.),(-3.3,-5.2,-1.6)):
    banc(*a_l_abbaye(u,v),SOL_P,ABBAYE[3]+a)
for u,v,n in ((0.,-2.9,3),(-1.9,-4.4,2),(.9,-5.2,4),(-.4,-6.3,2),(1.9,-6.6,3),(-2.7,-7.2,2),(1.1,-4.1,1),(-1.,-5.6,1),(2.2,-2.6,2),(-2.2,-3.,1),(3.4,-7.4,2)):
    groupe(*a_l_abbaye(u,v),SOL_P,n)
q = Lieu(mobilier,*sur_eau(PONT)[:2],0.,sur_eau(PONT)[2]-pi/2)
for u in (-2.7,2.7):
    for v in (-.95,.95):
        X, D, _ = q.point(u*1.12,v)
        lanterne(X,D,.1,1.2,34. if v < 0. else 0.)
for u,v in ((-.9,-.3),(-.5,-.4),(.6,.2),(1.7,-.2),(-2.2,.3)):
    X, D, _ = q.point(u,v)
    quidam(X,D,.08+.52*cos(min(1.,abs(u)/2.95)*pi/2)**2,sort.uniform(0,6.3))
for i,(line,large) in enumerate(VOIES):
    for j,(x,d,a) in enumerate(pas(line,4.4,2.)):
        if d < -56.:
            continue
        X, D = a_cote(x,d,a,(large-.1)*(1 if j%2 else -1))
        lanterne(X,D,.06,1.25,34. if j%2 == i%2 else 0.)
        X, D = a_cote(x,d,a,sort.uniform(-.3,.3))
        groupe(X+.6*cos(a),D+.6*sin(a),.075,sort.choice((1,2,2,3)),.17)
for j,(x,d,a) in enumerate(pas([p for p in DROITE if -30. < p[1] < 6.],4.2,1.5)):
    X, D = a_cote(x,d,a,-.72)
    if libre.fits(X,D,.1,.1) or d > -14.:
        lanterne(X,D,.06,1.25,34. if j%2 else 0.)
for j,(x,d,a) in enumerate(pas([p for p in GAUCHE if -58. < p[1] < 9.],4.6,2.)):
    X, D = a_cote(x,d,a,.72)
    lanterne(X,D,float(min(0.,fond(d)))+.03,1.2,30. if j%2 else 0.)
    if j%2 == 0:
        groupe(X+.5*cos(a)-.15*sin(a),D+.5*sin(a)+.15*cos(a),float(min(0.,fond(d)))+.03,sort.choice((1,2,2)),.16)
rempart = [(float(bord_g(d)),float(d)) for d in np.arange(-60.,8.,.6)]
for j,(x,d,a) in enumerate(pas(rempart,2.5,1.1)):
    X, D = a_cote(x,d,a,1.75)
    if d < 1.:
        plante(X,D,sort.uniform(1.7,1.95),'tilleul',.95,float(ville(X,D)),0.)
    X, D = a_cote(x+1.2*cos(a),d+1.2*sin(a),a,.55)
    if j%2 == 0:
        lanterne(X,D,float(ville(X,D)),1.2,30. if j%4 == 0 else 0.)
    elif d < 1.5:
        banc(X,D,float(ville(X,D)),a+pi)
    if j%3 != 1:
        X, D = a_cote(x+.6*cos(a),d+.6*sin(a),a,1.)
        groupe(X,D,float(ville(X,D))+.01,sort.choice((1,2,2,3)),.17)
crete_l = [p[:2] for p in crete]
for j,(x,d,a) in enumerate(pas(crete_l,2.3,3.4)):
    X, D = a_cote(x,d,a,.9)
    z = au_haut(D,.4445)
    if x < 4. and j%2:
        lanterne(X,D,crete[min(len(crete)-1,round((3.4+2.3*j)/BOCK.ds))][2],1.1,22. if j%4 == 1 else 0.)
MAT = -2.55,17.9
tricolour('Drapeau luxembourgeois',*MAT,au_haut(MAT[1],.4445)+1.86,.98,('e0303a','f7f5f0','5cb8e4'),-.1)
mobilier.vertical(*MAT,au_haut(MAT[1],.4445)-.4,au_haut(MAT[1],.4445)+1.93,.024,'Zinc',.016,n=6)
x, d = -4.7,-16.6
lathe(mobilier,x,d,[(0.,.62),(.1,.62),(.1,.5),(.34,.46),(.4,.52),(.44,.52),(.44,.44),(.36,.42)],'Pierre',12)
lathe(mobilier,x,d,[(.39,.44),(.392,.02)],'Verre de serre',12)
lathe(mobilier,x,d,[(.3,.12),(.9,.09),(.95,.14),(1.02,.14),(1.05,.06),(1.2,.07),(1.36,.09),(1.44,.04),(1.5,.06),(1.58,.02)],'Grès clair',10)
libre.reserve(x,d,1.5,1.5,fixed=True)
for u,v,n in ((-.9,-.7,2),(1.,.3,2),(.2,-1.2,1),(1.6,1.4,3)):
    groupe(x+u,d+v,.045,n,.16)
banc(x-.2,d+1.2,.045,.15)
banc(x+1.2,d-1.,.045,2.4)


def cygne(s, o, k=1., tone='f7f5ef', sens=1.):
    """A swan or a duck with the wave it draws behind it."""
    x, d, a = sur_eau(s,o)
    z = (NIVEAU if s < SEUIL else BAS)+float(min(0.,fond(d)))
    q = Lieu(foule,x,d,z,a+(0. if sens > 0 else pi),k)
    rings(q,[[(u+r*.5*cos(2*pi*i/8),r*.62*sin(2*pi*i/8),h) for i in range(8)] for u,r,h in ((0,.3,-.03),(0,.36,.05),(-.03,.3,.12),(-.07,.1,.18))],tone)
    q.tube((.13,0,.08),(.2,0,.25),.028,tone,n=5)
    q.tube((.2,0,.25),(.25,0,.27),.03,tone,n=5)
    q.tube((.27,0,.27),(.33,0,.25),.014,'e8862e',n=4)
    for e in (-1,1):
        q.face([(-.08,e*.13,.014),(-.52,e*.27,.014),(-.5,e*.235,.014)][::e],'Écume légère')


for s,o,k,tone,sens in ((aval(-38.),.4,1.,'f7f5ef',-1),(aval(-39.4),-.3,.95,'f7f5ef',-1),(aval(-46.),-.5,1.,'f7f5ef',1),(aval(-9.6),.7,.95,'f7f5ef',1),(aval(-8.4),.1,.62,'8a6a4a',1),(aval(-7.6),.5,.6,'8a6a4a',1),(aval(-24.),-.6,.62,'8a6a4a',-1)):
    cygne(s,o,k,tone,sens)
mobilier.draw('Mobilier',0,0,0)
foule.draw('Promeneurs',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('23  •  Plantations')
for d in np.arange(-60.,3.,1.5):                                    # below the rampart
    if vent.random() < .74:
        x = float(bord_g(d))+vent.uniform(.75,1.35)
        plante(x,float(d),vent.uniform(1.5,2.7),vent.choice(('hetre','marronnier','hetre','erable','tilleul','pourpre','epicea','hetre')),1.05,float(etage_g(4,d)))
for _ in range(90):                                                 # the near corner on the left
    d = vent.uniform(-66.,-43.)
    x = vent.uniform(float(bord_g(d))+1.,float(rive_g(d))-1.8)
    if lens.see(x,d,sol(x,d))[1] > .84:
        plante(x,d,vent.uniform(2.4,3.6),vent.choice(('hetre','marronnier','tilleul','hetre')),1.05)
for d,h,kind in ((-17.2,2.1,'saule'),(-14.3,1.7,'marronnier'),(-11.6,2.3,'saule'),(-8.4,1.9,'saule'),(-5.2,2.2,'marronnier'),(-2.,1.9,'saule'),(1.4,1.7,'tilleul'),(4.4,1.5,'saule'),(6.8,1.4,'marronnier')):
    x = float(rive_g(d))-1.45
    plante(x,d,h,kind,1.05,sol(x,d),0.)
for _ in range(60):                                                 # foot of the rock and of the bridge
    d = vent.uniform(3.,11.5)
    x = vent.uniform(float(bord_g(d))+.8,float(rive_g(d))-1.3)
    if libre.fits(x,d,.5,.5):
        if vent.random() < .3:
            plante(x,d,vent.uniform(1.,1.5),vent.choice(('hetre','saule','marronnier')),1.05)
        else:
            buisson(x,d,vent.uniform(.22,.4),vent.choice(('marronnier','hetre','tilleul')))
for u,h,kind in ((-1.75,1.2,'hetre'),(-1.1,1.2,'marronnier'),(.3,1.3,'tilleul'),(1.7,1.2,'hetre'),(3.1,1.3,'tilleul'),(4.5,1.1,'marronnier')):
    i = min(range(len(crete)),key=lambda i: abs(crete[i][0]*lens.scale(crete[i][1])-u))
    x, d, z = crete[i]
    plante(x,d+2.,h,kind,1.,z-.05,0.,1)
for _ in range(150):                                                # Rham
    d = vent.uniform(-40.,2.5)
    x = vent.uniform(float(bord_d(d))+1.4,float(lens.reach(d))+1.)
    plante(x,d,vent.uniform(1.3,2.2),vent.choice(('marronnier','tilleul','hetre','tilleul','erable','epicea')),1.05,float(rham(x,d)),.5)
for d in np.arange(-44.,3.,1.7):                                    # below its wall
    if vent.random() < .6:
        x = float(bord_d(d))-vent.uniform(.7,1.1)
        plante(x,float(d),vent.uniform(1.,1.9),vent.choice(('hetre','marronnier','tilleul','pommier')),1.05,float(etage_d(3,d)))
for _ in range(420):                                                # yards of Grund
    d = vent.uniform(-64.,-11.)
    x = vent.uniform(float(rive_d(d))+1.,float(pied_d(d))-.4)
    if d > -18. and x < 6.:
        continue
    if vent.random() < .5:
        plante(x,d,vent.uniform(1.1,2.),vent.choice(('tilleul','pommier','marronnier','erable','hetre')),1.,.04)
    elif libre.fits(x,d,.5,.5):
        buisson(x,d,vent.uniform(.2,.34),vent.choice(('marronnier','hetre','tilleul')),.04)
for _ in range(260):                                                # bushes and trees on the slopes
    d = vent.uniform(-64.,3.)
    gauche = vent.random() < .6
    a, b = (float(bord_g(d))+.4,float(ligne_g(0)(d))-.4) if gauche else (float(pied_d(d))+.4,float(bord_d(d))-.4)
    x = vent.uniform(a,b)
    if not libre.fits(x,d,.5,.5):
        continue
    if vent.random() < .3:
        plante(x,d,vent.uniform(1.2,2.),vent.choice(('hetre','pommier','tilleul','marronnier','epicea','erable')),1.05)
    else:
        buisson(x,d,vent.uniform(.2,.38),vent.choice(('marronnier','hetre','tilleul','saule')))


def lierre(at, n, r=.09):
    """Ivy on a wall. at(s, t) gives a point and the direction the wall faces."""
    for _ in range(n):
        s, t = vent.random(), vent.random()**1.5
        (x,d,z), (nx,nd) = at(s,t*(.55+.45*sin(7.*s+1.3)**2))
        p, side = xyz(x+.05*nx,d+.05*nd,z), xyz(-nd,nx,0)*r*vent.uniform(.7,1.3)
        h = up*r*vent.uniform(.8,1.4)+xyz(nx,nd,0)*.04
        vigne.face([p-side,p-h,p+side,p+h],vent.choice((1,2,6,7,7,8)))


for d0,L in ((-27.,2.6),(-16.6,2.2),(-9.4,2.),(-1.6,2.4),(-34.,3.)):
    def sur_rham(s, t, d0=d0, L=L):
        d = d0+s*L
        return (float(bord_d(d))-.27*(1.-t),d,float(etage_d(3,d))+t*((1.-MUR_D)*float(haut_d(d))+.2)), (-1.,-.12)
    lierre(sur_rham,150)
for d0,L in ((-20.6,2.6),(-12.8,2.2),(-3.6,2.8),(-30.,3.)):
    def sur_corniche(s, t, d0=d0, L=L):
        d = d0+s*L
        return (float(bord_g(d))+.29*(1.-t),d,float(etage_g(4,d))+t*(1.-MUR_G)*float(haut_g(d))), (1.,-.12)
    lierre(sur_corniche,150)

for s0,t0 in ((.24,.0),(.4,.52),(.55,.0),(.63,.6),(.3,.62),(.47,.0)):
    def sur_roche(s, t, s0=s0, t0=t0):
        x, d, z, a = BOCK.face((s0+.07*s)*(BOCK.n-1)*BOCK.ds,t0+.36*t)
        return (x,d,z+.1), (sin(a),-cos(a))
    lierre(sur_roche,130,.1)
for parts,name in ((potager,'Jardins'),(verdure,'Boxwood • jardins'),(fleurs,'Terrace flowers • jardins'),(serres,'Serres')):
    parts.draw(name,0,0,0)
ob = vigne.flush('Bank scrub • vignes')
ob['breeze'] = .2
for (zone,_),parts in rues.items():
    parts.draw(zone,0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('24  •  Clausen et le lointain')


def relief(x, d):
    """Steepness of the hillside on top of the fall of the valley."""
    h = lambda a,b: float(lointain(a,b))-float(fond(b))
    return hypot(h(x+.6,d)-h(x-.6,d),h(x,d+.6)-h(x,d-.6))/1.2


def terre_libre(x, d):
    """The kit builds in the valley and on the hills at both sides. The Kirchberg stays green round its monuments."""
    u, top = lens.see(x,d,sol(x,d))
    if -13.8 < u < 10.4 and (d > 40. or top < .458):
        return False
    return d > 14. and relief(x,d) < .2 and (d > 26. or abs(x-float(np.interp(d,[p[1] for p in AXE],[p[0] for p in AXE]))) > 5.)


def usage(x, d):
    """Slate roofs of Clausen in the valley, offices and parks on the Kirchberg, farms on the hill to the right."""
    g, u = sort.random(), x*lens.scale(d,float(fond(d)))
    if d < 46.:
        return 'old' if g < .5 else 'quarter' if g < .72 else 'park' if g < .86 else 'copse'
    if d > 66.:
        return 'field' if g < .5 else 'copse' if g < .72 else 'villas'
    return 'villas' if g < .5 else 'field' if g < .8 else 'copse'


for x,d,turn,w,l,n in ((10.4,8.6,-.3,2.,2.1,3),(12.4,9.6,-.2,2.,2.,2),(11.2,11.8,-.25,2.1,2.1,3),(13.6,12.4,-.3,1.9,2.,3),(9.2,12.2,.1,2.,2.,2),(15.4,8.6,-.25,2.,2.,3),(16.2,12.2,-.2,2.1,2.,3),(18.4,9.8,-.3,2.,2.,2),(19.6,13.2,-.2,2.1,2.1,3),(22.4,11.6,-.2,2.,2.,3)):
    k = float(taille(d))
    if libre.fits(x,d,k*w,k*l,turn):
        rues.clear()
        batir(x,d,turn,w,l,n,k=k,zone='Clausen')
        for (zone,_),parts in rues.items():
            parts.draw(zone,0,0,0)
for _ in range(4000):
    d = 7.+97.*vent.random()**.85
    x = vent.uniform(-1.,1.)*(lens.reach(d)+1.)
    k = float(taille(d))
    if not libre.fits(x,d,.6*k,.6*k) or (x < bord_g(d)+1. and d < 13.) or abs(x-float(np.interp(d,[p[1] for p in AXE],[p[0] for p in AXE]))) < 2.6 and d < 22.:
        continue
    u, top = lens.see(x,d,sol(x,d))
    if -9.6 < u < 7.6 and top > .4475 and d > 13. and vent.random() < .92:
        continue                                                    # hidden by the rock and the abbey
    raide, bosquet = relief(x,d), float(bd._noise(.13*x,.09*d,5.))
    if vent.random() < (.75 if raide > .2 else (.62 if bosquet > .2 else .05) if d > 40. else .12 if d > 20. else .3):
        vale.tree(x,d,vent.uniform(.42,.72)*k)
vale.fill(usage,where=terre_libre,fit=True,drape=True,walls=('f6efe0','efe0c2','f4e7d2','e8d09a','e6cdb8','f8f4ea','dcd6ca'),roofs=('5d6b7a','6d7886','525c6b','7a7680'),roof=('hip','gable','mansard'),
          old=('hip','gable'),rise=.42,lamps=5,lit=.3,glow=.6,paving='a89d8e',lawn='7f9a50',crops=('8fa653','b9b562','a3b157','7f9a4c','c9bd70'),trees=('4a6a3a','66833f','3a5a38','7f9a4a'),leafy=.4,slabs=(4,5,6))
vale.stats()

# ---------------------------------------------------------------------------------------------------------------------
plantes.sort()
for i,(d,x,h,kind,large,z,pres_) in enumerate(plantes[::-1]):
    arbre(x,d,h,kind,z,large,pres_)
    if i%24 == 23:
        range_()
range_()
print('MAISONS',len(maisons),'ARBRES',len(plantes),flush=True)

# ---------------------------------------------------------------------------------------------------------------------
group('25  •  Lumières')
phases = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)


def projecteur(nom, p, q, watts, size, tint='ffca8c'):
    """A floodlight from p towards q. It is off by day."""
    ob = lamp(nom,xyz(*p),watts,size,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watts*phases[phase],frame)


for x,d,z,watts in luzes:
    lamp('Lanterne',xyz(x,d,z),watts,.14,'ffc27c')
for u,w in ((-3.6,44.),(-1.2,48.),(1.3,48.),(3.7,44.)):
    projecteur('Abbaye • Lumière',(*a_l_abbaye(u,-5.6),.25),(*a_l_abbaye(u*.96,-1.65),2.3),w,.7)
c, s_ = cos(EGLISE[3]), sin(EGLISE[3])
for u,v,z,p,w in ((-1.6,-6.2,.3,(0.,-2.9,4.6),40.),(3.6,-3.6,.3,(1.2,.2,2.),30.)):
    f = lambda a,b: (EGLISE[0]+c*a-s_*b,EGLISE[1]+s_*a+c*b)
    projecteur('Saint-Jean • Lumière',(*f(u,v),z),(*f(*p[:2]),p[2]),w,.5)
for s in (.2,.36,.5,.64):
    x, d, z, a = BOCK.face(s*(BOCK.n-1)*BOCK.ds,.0)
    X, D = a_cote(x,d,a,-2.1)
    projecteur('Bock • Lumière',(X,D,float(fond(D))+.35),(x,d,z+2.7),34.,.6,'ffc07a')
for d in (-26.,-15.,-5.,3.4):
    x = float(bord_g(d))
    projecteur('Corniche • Lumière',(x+2.6,d-1.4,float(etage_g(4,d))+.3),(x,d,float(haut_g(d))-.8),24.,.5,'ffc07a')
for d in (-24.6,-16.,-8.2,-.8):
    x = float(bord_d(d))
    projecteur('Rham • Lumière',(x-2.4,d-1.2,float(etage_d(3,d))+.25),(x,d,float(haut_d(d))-.3),24.,.5,'ffc07a')
for x,d in ((10.2,16.8),(13.6,13.6),(17.4,10.)):
    projecteur('Viaduc • Lumière',(x,d,float(sol(x,d))+.4),(x+1.6,d+2.4,float(sol(x,d))+3.),26.,.6,'ffc89a')
k = 1./lens.scale(31.,float(fond(31.)))
for u in (-22.4,-18.2):
    projecteur('Pont rouge • Lumière',(lens.x+u*k,27.,au_haut(27.,.436)),(lens.x+(u+.6)*k,31.,au_haut(31.,.41)),26.,.6,'ffd9b4')
projecteur('Saint-Michel • Lumière',(-17.2,.2,float(ville(-17.2,.2))+.3),(-16.6,3.2,float(ville(-17.,3.))+3.),24.,.4)
projecteur('Pont du Château • Lumière',(-9.4,6.6,float(fond(6.6))+.3),(-10.3,9.8,1.2),24.,.5,'ffc07a')
