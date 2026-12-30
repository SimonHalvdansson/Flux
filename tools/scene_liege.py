"""Liège. The white vault of Guillemins station below the Cointe hill, over the Meuse from above the Boverie park.

The camera looks along bearing 249 degrees, west-south-west, from the museum to the station. The tracks run from 339 to 159 degrees,
so the station shows its open front to us, and the evening sun stands on the right. Every landmark is on its true side: the Finance
Tower to the right of the esplanade that leads to the footbridge, the memorial tower and the basilica of Cointe (161 and 167 degrees
from the station) and the Fragnée bridge (114) on the left, where the river bends away up the valley to Sclessin and Ougrée. The slag
heaps of Piron and Gosson stand on the right.
Drawn closer together than they are: the top of the hill, which lies further to the left, the Fragnée bridge and the bend of the river.
The Kennedy tower at the right edge and the cybernetic tower in the park have moved in from the right.
"""
from math import atan2, ceil, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from hillside import aim_camera

pitch, distance, target = 14., 210., 4.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,460.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

plots, lens, hasard = Plots(), bd.Lens(), Random(4000)


# --- Materials -------------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Enduit blanc','f3ecdf','d8ccb8'), ('Enduit crème','ecdcb9','cdb68a'), ('Enduit gris','cdc9c0','aaa498'), ('Béton','c5c0b5','a39d92'), ('Béton blanc','f1eee6','d9d5ca'),
        ('Pavé','a59b90','857b71'), ('Dalles','c4baab','a69b8c'), ('Dalles claires','ddd6c9','c2b9ab'), ('Asphalte','6f6d73','58565c'), ('Ballast','786f69','5b534e'),
        ('Pelouse','7f9c50','5a7a38'), ('Talus','728c4b','516a37'), ('Toit plat','8f8b88','716d6b'), ('Gravillon','cdbfa6','ac9d84'), ('Haie','4f7440','36552f')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Brique rouge','ab5843','84402f'), ('Brique brune','8c5241','693a2d'), ('Brique orangée','c0714d','985238'), ('Brique sombre','78453a','573027'),
                        ('Brique jaune','d3b380','b08f5c')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.9,3.1,3.6),.01)),course=.045)
for name,tone,shade in (('Pierre bleue','8d949b','6d747c'), ('Pierre bleue claire','b1b6b9','90969b'), ('Pierre de taille','ece1cb','cfc0a4'), ('Pierre du mémorial','d9cfbb','b9ad95')):
    city_bond(surface(name,tone,.7,texture=(shade,(2.6,2.8,3.1),.013)),True)
for name,tone,shade in (('Ardoise','616a76','454d58'), ('Ardoise bleue','6b7887','4c5866'), ('Ardoise sombre','4f5762','383f49')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.4,1.6,2.3),.014)),course=.07)
tuiles = [city_pantiles(*row,rib=.1) for row in (('Tuile rouge','b3573d','7d3627'), ('Tuile brune','8a4f3e','603227'), ('Tuile orange','c4704b','904a31'))]
ardoises = ['Ardoise','Ardoise bleue','Ardoise sombre']
surface('Pierre blanche','efe6d3',.7,texture=('d2c4aa',(2.4,2.6,2.9),.01))
surface('Cuivre vert','74b7a7',.5,.2,('4f9083',(3.1,3.3,1.4),.012))
surface('Bronze','5b4a35',.38,.55,('3f3324',(5.,5.,5.),.01))
surface('Or','f0bf58',.28,.65)
surface('Fer','32383d',.45,.35)
surface('Acier','aab4b8',.4,.35,('8e999e',(2.2,2.4,.9),.006))
surface('Acier pâle','c9d2cf',.45,.2,('acb8b4',(2.2,2.4,.9),.006))
surface('Miroir','dfe8ec',.12,.85)
surface('Zinc','9aa5ae',.42,.4,('7d8891',(1.2,1.3,1.1),.006))
surface('Bois','9a7248',.6,texture=('6d4c2d',(4.,4.,.6),.012))
surface('Toile','fbf3e0',.7)
surface('Lanterne','ffe3ab',.3,glow=5.2)
surface('Écume','bcd3cf',.5)


def eclaire(name, chaud, fort, jour=.03):
    """Light that comes on in a material after dark."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(chaud)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',fort*dict(night=1.15,dusk=1.1,evening=.5,dawn=.6,day=jour)[phase],frame)


for name,tone,shade,chaud,fort in (
        ('Vitre chaude','6c8088','44575f','ffa047',1.15), ('Vitre claire','84979c','57696f','ffbb68',1.8), ('Vitre mate','5d6f78','3a4b54','ff9440',.55),
        ('Verre de tour','8fb6c9','6a97ae','ffc98a',.06), ('Verre de tour clair','aecbd8','88afc1','ffc98a',.09), ('Verrière','8db2c3','6c95a9','ffe0b0',.4),
        ('Verrière claire','b0ccd6','8fb2c0','ffe6c0',.55), ('Verrière bleue','739fb6','587f98','ffd9a4',.3), ('Sous-face','e6edec','cfd9d8','ffe4bc',.85), ('Verrière du musée','b4cbd0','93afb6','ffd294',.6)):
    surface(name,tone,.16,.25,(shade,(4.8,4.8,1.2),.001))
    eclaire(name,chaud,fort)
surface('Acier de la voûte','f8f7f3',.42,texture=('e6e5df',(1.5,1.5,1.5),.004))
eclaire('Acier de la voûte','fff0d6',.16,0.)
vitres = ('cool','cool','smoke','cool','Vitre mate','smoke','cool','Vitre chaude','cool','smoke','Vitre claire','cool')
briques = ('Brique rouge','Brique brune','Brique orangée','Brique sombre','Brique jaune')
murs = ('Brique rouge','Brique brune','Enduit blanc','Brique orangée','Brique rouge','Enduit crème','Brique sombre','Brique jaune','Enduit gris','Brique orangée','Brique rouge','Brique brune')


# --- Tools ----------------------------------------------------------------------------------------------------------------------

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


class Ligne:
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
        i = min(max(int(np.searchsorted(self.s,s,'right'))-1,0),len(self.p)-2)
        def cap(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h, g = cap(i), cap(i+1)
        h += ((g-h+pi)%tau-pi)*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    def suite(self, s0, s1, u=0., pas=1.):
        n = max(1,round(abs(s1-s0)/pas))
        return [self.at(s0+(s1-s0)*i/n,u)[:2] for i in range(n+1)]

    def pres(self, x, d):
        """Station of the nearest point, and how far (x, d) lies to the right of the line."""
        p = np.array(self.p)
        a, b = p[:-1], p[1:]-p[:-1]
        t = np.clip(((x-a[:,0])*b[:,0]+(d-a[:,1])*b[:,1])/(b*b).sum(1),0,1)
        q = a+b*t[:,None]
        r = np.hypot(q[:,0]-x,q[:,1]-d)
        i = int(np.argmin(r))
        cote = 1. if b[i,0]*(d-a[i,1])-b[i,1]*(x-a[i,0]) < 0 else -1.
        return self.s[i]+float(t[i])*(self.s[i+1]-self.s[i]), cote*float(r[i])


def doux(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def ruban(p, ligne, s0, s1, coupe, m, haut, pas=.7):
    """A strip along a line. coupe lists (offset, height) from left to right."""
    n = max(1,round((s1-s0)/pas))
    rows = [[(*ligne.at(s,u)[:2],haut(*ligne.at(s,u)[:2])+z) for u,z in coupe] for s in (s0+(s1-s0)*i/n for i in range(n+1))]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(coupe)-1):
            p.face([a[k],a[k+1],b[k+1],b[k]],m)


def terrain(name, contour, pas, haut, m):
    """A patch of ground inside an outline of (x, d), counterclockwise, with a point every pas metres."""
    bord = []
    for (a,b),(c,e) in zip(contour,contour[1:]+contour[:1]):
        n = max(1,ceil(hypot(c-a,e-b)/pas-.01))
        bord += [(a+(c-a)*i/n,b+(e-b)*i/n) for i in range(n)]
    q = np.array(bord)
    r = np.roll(q,-1,0)
    if (q[:,0]*r[:,1]-r[:,0]*q[:,1]).sum() < 0:
        bord, q = bord[::-1], q[::-1]
        r = np.roll(q,-1,0)
    xs, ds = (np.arange(q[:,i].min()+.5*pas,q[:,i].max(),pas) for i in (0,1))
    X, D = (g.ravel() for g in np.meshgrid(xs,ds))
    X = X+np.where(np.round((D-ds[0])/pas)%2 > 0,.5*pas,0.)
    dedans, loin = np.zeros(len(X),bool), np.full(len(X),9e9)
    for (a,b),(c,e) in zip(q,r):
        if b != e:
            dedans ^= ((b > D) != (e > D)) & (X < (c-a)*(D-b)/(e-b)+a)
        t = np.clip(((X-a)*(c-a)+(D-b)*(e-b))/((c-a)**2+(e-b)**2),0,1)
        loin = np.minimum(loin,np.hypot(a+t*(c-a)-X,b+t*(e-b)-D))
    plein = bord+[(float(x),float(d)) for x,d,k in zip(X,D,dedans & (loin > .45*pas)) if k]
    vs, _, fs, *_ = delaunay_2d_cdt([Vector(v) for v in plein],[],[list(range(len(bord)))],1,1e-5)
    def tourne(f):
        a, b, c = (vs[i] for i in f[:3])
        return f if (b-a).cross(c-a) > 0 else f[::-1]
    return mesh(name,[xyz(x,d,haut(x,d)) for x,d in vs],[tourne(f) for f in fs],m,True)


def panneau(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def faces(turn):
    """How far each of the four sides of a block looks towards the viewer: front, right, back, left."""
    return cos(turn), -sin(turn), -cos(turn), sin(turn)


def poutre(q, pts, w, h, m, caps=True):
    """A bar of w x h along a path in a plane of constant v. The path runs from left to right."""
    rows = []
    for i,(u,v,z) in enumerate(pts):
        a, b = pts[max(0,i-1)], pts[min(len(pts)-1,i+1)]
        l = hypot(b[0]-a[0],b[2]-a[2]) or 1.
        x, y = -(b[2]-a[2])/l*h/2, (b[0]-a[0])/l*h/2
        rows.append([(u-x,v-w/2,z-y),(u-x,v+w/2,z-y),(u+x,v+w/2,z+y),(u+x,v-w/2,z+y)])
    rings(q,rows,m,caps)


# --- The lie of the land ----------------------------------------------------------------------------------------------------------

TOUR, GARE = .16, (-1.2,2.6)          # bearing of the tracks against the picture, and the middle of the station
EAU, BAS = -.8, -.42                   # the Meuse and the lower quay. The town stands at zero
RIVE = Ligne([(48.,-32.),(32.,-26.),(21.,-22.2),(12.,-19.4),(5.,-17.7),(-2.,-17.1),(-7.,-16.7),(-9.9,-15.2),(-11.5,-11.6),(-12.9,-5.5),(-14.1,1.),(-14.8,9.),(-15.1,18.),
              (-15.,28.),(-14.4,38.),(-13.2,46.),(-11.,52.),(-7.,56.),(0.,58.)])                      # left bank, upstream
BOVERIE = Ligne([(48.,-47.),(32.,-39.6),(21.,-35.4),(12.,-32.5),(5.,-30.9),(-2.,-30.3),(-7.,-30.4),(-10.8,-31.3),(-13.4,-33.2),(-14.9,-36.4),(-15.3,-41.5),(-15.1,-50.),(-14.6,-62.),(-14.2,-84.)])
ANGLEUR = Ligne([(-27.,-84.),(-26.4,-50.),(-25.4,-36.),(-24.2,-26.),(-23.2,-16.),(-22.7,-6.),(-22.5,4.),(-22.4,14.),(-22.,24.),(-21.2,34.),(-19.6,44.),(-17.2,52.),(-13.,58.5),(-7.,62.),(0.,63.5)])


def ici(u, v):
    """The place u metres along the tracks and v metres behind the middle of the station."""
    return GARE[0]+cos(TOUR)*u-sin(TOUR)*v, GARE[1]+sin(TOUR)*u+cos(TOUR)*v


def recul(x, d):
    """How far a place lies behind the middle of the tracks."""
    return cos(TOUR)*(d-GARE[1])-sin(TOUR)*(x-GARE[0])


def rive(ligne):
    """The bank of the upper river as x over d."""
    pts = sorted((d,x) for x,d in ligne.p if x < -9. and -15.2 < d < 60.)
    return lambda d: float(np.interp(d,[q[0] for q in pts],[q[1] for q in pts]))


gauche, droite = rive(RIVE), rive(ANGLEUR)       # the quay on the side of the town, and the shore opposite
town = bd.City('Liège',595,near=10.,far=104.,top=.42,level=0.,turn=.31,shrink=.4,cell=(6.,4.9),storey=.42,pitch=.31,street=.44,haze=(.02,.42),paint=66.,start=7.5)


def sol(x, d):
    """Height of the ground behind the tracks: Cointe, the slopes of Laveu on the right, the woods of Kinkempois on the left."""
    v = recul(x,d)
    if v < 4.4:
        return 0.
    if x < droite(d):
        return town.base(d)+2.4*doux((droite(d)-1.2-x)/8.)*doux((d-10.)/20.)
    b = doux((x-gauche(d)-1.2)/5.4)
    cointe = 4.45*doux((v-4.4)/19.)*(1.-doux((d-33.)/18.))*b*(1.-.78*doux((x-1.5)/8.5))
    laveu = 2.3*doux((v-9.)/36.)*(1.-.6*doux((d-52.)/30.))*doux((x-5.)/9.)
    return town.base(d)+cointe+laveu+(.07*sin(.9*x+.3*d)+.05*sin(.5*d-1.3*x))*doux((v-6.)/8.)*b


town.ground = sol


def niveau(d):
    return EAU if d < 10. else town.base(d)+EAU*town.size(d)


def onde(x, d):
    t = sin(.7*x+.5*d)+.5*sin(.3*x-1.1*d)
    return niveau(d)+.014*cos(1.5*x-.7*d+t)+.007*sin(3.7*x+1.3*d+.6*t)


plat = lambda x,d: 0.
loin = lambda tone,**k: bd._matter(tone,town.haze,town.sky,**k)       # colours that fade with the town


group('10  •  La Meuse')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .024
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('274e58'), color('5b8a92')
terrain('Meuse',RIVE.suite(0.,RIVE.long,.3)+ANGLEUR.suite(ANGLEUR.long,0.,-.3)+BOVERIE.suite(BOVERIE.long,0.,-.3),.9,onde,'Fjord')
AMONT = RIVE.pres(gauche(6.),6.)[0]        # above this place the quay turns into a green bank
QUAI = .9                               # width of the lower quay
terrain('Road bed',RIVE.suite(0.,AMONT,QUAI)+[ici(u,4.5) for u in (-11.4,-6.,0.,8.,16.,26.,36.,46.)],1.6,plat,'Pavé')
terrain('Continuous park',[(48.,-84.)]+BOVERIE.suite(0.,BOVERIE.long,-1.2),1.3,lambda x,d: .05*sin(.4*x+.3)*sin(.33*d),'Pelouse')


def bande(name, ligne, s0, s1, coupe, m, haut, pas=1.2):
    """A strip of ground along a line, from left to right."""
    n = max(1,round((s1-s0)/pas))
    vs = [(*q[:2],haut(*q[:2],z)) for i in range(n+1) for u,z in coupe for q in (ligne.at(s0+(s1-s0)*i/n,u),)]
    k = len(coupe)
    mesh(name,[xyz(*v) for v in vs],[(i*k+j,i*k+j+1,i*k+k+j+1,i*k+k+j) for i in range(n) for j in range(k-1)],m,True)


bande('Bank',BOVERIE,0.,BOVERIE.long,[(-1.35,-.03),(-.8,-.1),(-.25,-.5),(.25,-1.2)],'Talus',lambda x,d,z: z)
# Banks of the upper river: z is a share of the way from the ground (0) to the water (1)
amont = lambda x,d,z: sol(x,d)*(1.-z)+(niveau(d)+.03)*z
bande('Bank',RIVE,AMONT-.6,RIVE.long,[(-.3,1.3),(.05,.9),(.8,.1),(1.9,.02),(3.2,.03)],loin('7a8f55'),amont)
i = ANGLEUR.pres(-22.4,9.)[0]
bande('Bank',ANGLEUR,0.,i,[(-20.,0.),(-14.,0.),(-6.,0.),(-1.4,.03),(-.4,.6),(.3,1.3)],'Talus',lambda x,d,z: .02+(EAU-.05)*z)
bande('Bank',ANGLEUR,i,ANGLEUR.pres(-13.,58.5)[0],[(-4.6,.03),(-1.4,.03),(-.4,.6),(.3,1.3)],loin('75894f'),amont)


def paroi(p, ligne, s0, s1, u, z0, z1, m, dos=False, pas=1.):
    """A wall along a line, seen from its left, or from its right with dos."""
    pts = ligne.suite(s0,s1,u,pas)
    for a,b in zip(pts,pts[1:]):
        v = [(*b,z0),(*a,z0),(*a,z1),(*b,z1)]
        p.face(v[::-1] if dos else v,m)


def rue(p, ligne, s0, s1, demi, trottoir, u=0., axe=True, m='Asphalte', haut=plat):
    """A street with kerbs and pavements, its middle u metres beside a line."""
    ruban(p,ligne,s0,s1,[(u-demi,.03),(u,.03),(u+demi,.03)],m,haut)
    for e in (-1,1):
        for coupe,f in (([(demi,.02),(demi,.07)],'Pierre bleue claire'),([(demi,.07),(demi+trottoir,.07)],'Dalles'),([(demi+trottoir,.07),(demi+trottoir,-.05)],'Pierre bleue claire')):
            ruban(p,ligne,s0,s1,[(u+e*o,z) for o,z in (coupe if e > 0 else coupe[::-1])],f,haut)
    if axe:
        for i in range(int((s1-s0)/1.3)):
            ruban(p,ligne,s0+1.3*i+.2,s0+1.3*i+.8,[(u-.013,.036),(u+.013,.036)],'e9e4d8',haut)


p = city_parts()
paroi(p,RIVE,0.,AMONT,0.,EAU-.4,BAS,'Pierre bleue')
ruban(p,RIVE,0.,AMONT,[(-.05,BAS+.04),(.2,BAS+.04)],'Pierre bleue claire',plat)
ruban(p,RIVE,0.,AMONT,[(.2,BAS+.02),(QUAI+.02,BAS+.02)],'Dalles',plat)
paroi(p,RIVE,0.,AMONT,-.05,BAS-.1,BAS+.04,'Pierre bleue claire')
paroi(p,RIVE,0.,AMONT,QUAI,BAS,.02,'Pierre bleue')
ruban(p,RIVE,0.,AMONT,[(QUAI-.05,-.08),(QUAI-.05,.09),(QUAI+.2,.09),(QUAI+.2,.0)],'Pierre bleue claire',plat)
S_PONT = RIVE.pres(gauche(-9.4),-9.4)[0]       # the Fragnée bridge
rue(p,RIVE,0.,AMONT+1.,.48,.26,2.15)
p.draw('Quai de Rome',0,0,0)


group('11  •  Gare de Liège-Guillemins')
LONG, PROF, DALLE, AUVENT = 7.9, 3.2, .5, 1.02     # half length and half depth of the vault, the platforms, the top of their canopies


def coque(s, t, o=0.):
    """The glass shell: s from end to end along the tracks (-1 to 1), t from the square (-1) to the hill (1)."""
    c = max(0.,1.-s*s)
    return LONG*s, t*(PROF+1.1*c**.7), AUVENT+(3.02+.34*t*t)*c**1.35+o


def voute(q):
    """Santiago Calatrava's roof: 39 white steel arches side by side, one for every two metres of depth, with glass between them."""
    ns, nt, bout = 56, 38, .985
    S, T = [-bout+2*bout*i/ns for i in range(ns+1)], [-1+2*j/nt for j in range(nt+1)]
    r = Random(39)
    for o,dos in ((.0,False),(-.03,True)):
        for i in range(ns):
            for j in range(nt):
                v = [coque(S[i],T[j],o),coque(S[i+1],T[j],o),coque(S[i+1],T[j+1],o),coque(S[i],T[j+1],o)]
                q.face(v[::-1] if dos else v,'Sous-face' if dos else r.choices(('Verrière','Verrière claire','Verrière bleue'),(5,3,2))[0])
    for k,t in enumerate(T):
        bord = k in (0,nt)
        large = .2 if bord else .1 if k%3 == 0 else .05       # every third arch is drawn bolder
        poutre(q,[coque(-.99+1.98*i/48,t,-.12 if bord else -.06) for i in range(49)],large,.32 if bord else .15,'Acier de la voûte')
        for e in (-1,1):
            # The lower limb leaves the arch and stands on the concrete at the end of the hall
            (a,_,c), v = coque(e*.6,t), t*(PROF+.45)
            (x0,z0), (x1,z1), (x2,z2) = (e*6.75,DALLE-.06), (e*6.2,1.75), (a,c)
            pts = [((1-f)**2*x0+2*f*(1-f)*x1+f*f*x2,v+(coque(e*.6,t)[1]-v)*f,(1-f)**2*z0+2*f*(1-f)*z1+f*f*z2) for f in (0.,.2,.4,.6,.8,1.)]
            poutre(q,pts if e < 0 else pts[::-1],.16 if bord else .05,.2 if bord else .1,'Acier de la voûte')
    for i in range(1,20):
        # Fine purlins between the arches
        s, w = -bout+2*bout*i/20, .0022
        for a,b in zip(T,T[1:]):
            q.face([coque(s-w,a,.012),coque(s+w,a,.012),coque(s+w,b,.012),coque(s-w,b,.012)],'Acier de la voûte')


QUAIS = -2.53,-1.19,.15,1.49,2.83           # five platforms between nine tracks
VOIES = -3.04,-2.02,-1.70,-.68,-.36,.66,.98,2.0,2.32
GAUCHE, DROITE = -11.9, 15.                 # ends of the platforms


def quais(q):
    """Platforms, their glass canopies outside the vault, benches and signs."""
    for v in QUAIS:
        for a,b,z0,z1,m in ((-.35,-.29,.36,DALLE+.04,'Béton blanc'),(-.29,.29,.36,DALLE+.035,'Dalles claires'),(.29,.35,.36,DALLE+.04,'Béton blanc')):
            q.block((GAUCHE+DROITE)/2,v+(a+b)/2,(z0+z1)/2,DROITE-GAUCHE,b-a,z1-z0,m)
        for e in (-1,1):
            q.block((GAUCHE+DROITE)/2,v+.25*e,DALLE+.038,DROITE-GAUCHE,.014,.006,'d9b23c')
        for u0,u1 in ((GAUCHE+.2,-7.45),(7.45,DROITE-1.)):
            n = round((u1-u0)/.36)
            for i in range(n+1):
                u = u0+(u1-u0)*i/n
                poutre(q,[(u-.02,v,AUVENT-.02),(u+.02,v,AUVENT-.02)],.84,.05,'Acier de la voûte')
                if i%3 == 1:
                    q.vertical(u,v,DALLE,AUVENT-.02,.03,'Acier de la voûte',.022,n=6)
                    for e in (-1,1):
                        q.tube((u,v,.76),(u,v+.36*e,AUVENT-.02),.016,'Acier de la voûte',n=4)
            for e in (-1,1):
                w = [(u0,v),(u1,v),(u1,v+.4*e),(u0,v+.4*e)]
                q.face([(a,b,AUVENT+.012+.05*(abs(b-v) > .1)) for a,b in (w if e > 0 else w[::-1])],'Verrière claire' if e < 0 else 'Verrière')
            for i in range(3):
                q.block(u0+(u1-u0)*(i+.5)/3,v,.86,.44,.05,.12,'2f5d9c')
        for u in (-5.,-2.3,1.2,4.6,9.4,12.2,-9.6):
            q.block(u,v,.64,.44,.13,.03,'Bois')
            q.block(u,v,.59,.36,.05,.09,'Fer')


def proue(u):
    """Front edge of the hall floor, a bow under the edge of the roof."""
    return -(PROF+.12+.86*max(0.,1.-(u/7.1)**2)**.7)


def hall(q):
    """The white concrete below the tracks: the lit hall behind its ribs, the steps, the terrace above."""
    n, porte, vitrage = 58, 1.75, Random(58)
    U = [-7.1+14.2*i/n for i in range(n+1)]
    for i,(a,b) in enumerate(zip(U,U[1:])):
        m, h = (a+b)/2, atan2(proue(b)-proue(a),b-a)
        f = Repere(q,m,proue(m),0.,h)
        w = hypot(b-a,proue(b)-proue(a))
        q.face([(a,proue(a)-.05,.532),(b,proue(b)-.05,.532),(b,-PROF,.532),(a,-PROF,.532)],'Dalles claires')
        if abs(m) > porte:
            panneau(f,0.,.02,0.,w+.01,.42,'Béton blanc')
            f.block(w/2,-.02,.21,.05,.13,.42,'Béton blanc')
            arch(f,0.,-.004,.03,w-.07,.37,.1,vitrage.choice(('Vitre chaude','cool','Vitre chaude','Vitre claire','smoke')),6)
        f.block(0.,-.03,.483+.004*(i%2),w+.004,.15,.12,'Béton blanc')
        f.block(0.,-.08,.73,w+.02,.014,.02,'Acier')
        f.block(0.,-.08,.64,.014,.014,.2,'Acier')
        f.block(0.,-.08,.64,w+.02,.008,.012,'Acier')
    for i in range(5):
        # Broad steps lead from the square into the hall
        y = -PROF-.95+.17*i
        q.block(0.,y+.1,.02+.02*i,2*porte,.2,.04+.04*i,'Pierre bleue claire')
    q.face([(-porte,-PROF-.02,0.),(porte,-PROF-.02,0.),(porte,-PROF-.02,.42),(-porte,-PROF-.02,.42)],'Vitre claire')
    q.block(0.,-PROF-.42,.5,2*porte+.1,.9,.05,'Verrière claire')
    q.block(0.,-PROF-.87,.5,2*porte+.14,.05,.07,'Acier de la voûte')
    for i in range(9):
        q.block(porte*(i/4-1),-PROF-.04,.21,.05,.08,.42,'Béton blanc')
    for e in (-1,1):
        # Escalators up to the platforms
        for u,w,m in ((1.25,.2,'Béton blanc'),(1.25,.12,'Acier')):
            y0, y1 = -PROF-.95, -PROF-.05
            k = .03 if m == 'Acier' else 0.
            q.add([(e*u+a*w/2,y,z+k) for y,z in ((y0,.06),(y1,.56)) for a in (-1,1)]+[(e*u+a*w/2,y,0.) for y in (y0,y1) for a in (-1,1)],[(0,1,3,2),(4,5,1,0),(5,7,3,1),(6,4,0,2)],m)
    for e in (-1,1):
        # Footbridges over the tracks, with stairs to every platform
        u, n = 3.7*e, 16
        pts = [(-PROF-.35+(2*PROF+1.)*i/n) for i in range(n+1)]
        h = lambda v: 1.36+.16*cos(pi*v/8.)
        for a,b in zip(pts,pts[1:]):
            q.face([(u-.24,a,h(a)),(u+.24,a,h(a)),(u+.24,b,h(b)),(u-.24,b,h(b))],'Dalles claires')
            for k in (-1,1):
                v = [(u+k*.24,a,h(a)-.09),(u+k*.24,b,h(b)-.09),(u+k*.24,b,h(b)+.16),(u+k*.24,a,h(a)+.16)]
                q.face(v if k > 0 else v[::-1],'Acier de la voûte')
        q.face([(u-.24,pts[0],h(pts[0])-.09),(u+.24,pts[0],h(pts[0])-.09),(u+.24,pts[0],h(pts[0])),(u-.24,pts[0],h(pts[0]))],'Acier de la voûte')
        for v in QUAIS:
            a, b = (u-e*.24,h(v)-.05), (u-e*(.24+1.45*(h(v)-DALLE)),DALLE+.05)
            for i in range(8):
                t = (i+.5)/8
                q.block(a[0]+t*(b[0]-a[0]),v,a[1]+t*(b[1]-a[1])-.02,.15,.28,.03,'Béton blanc')
            for s in (-1,1):
                poutre(q,[(x,v+s*.15,z-.02) for x,z in sorted((a,b))],.022,.1,'Acier de la voûte')
                poutre(q,[(x,v+s*.15,z+.17) for x,z in sorted((a,b))],.012,.014,'Acier')
    q.block(0.,PROF+.62,.55,13.6,.9,1.1,'Béton blanc')          # the hall on the side of the hill
    for i in range(24):
        panneau(q,-6.5+.565*i,PROF+.16,.62,.42,.34,'Vitre chaude')


p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
voute(q)
p.draw('Voûte des Guillemins',0,0,0)
p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
quais(q)
hall(q)
p.draw('Quais et hall des Guillemins',0,0,0)
plots.reserve(*GARE,16.4,9.8,TOUR,fixed=True)
EST_VOIES = 46.                       # the tracks run on past the right edge
terrain('Gravel',[ici(u,v) for u,v in ((-12.4,-3.28),(0.,-3.28),(EST_VOIES,-3.28),(EST_VOIES,3.4),(0.,3.4),(-12.4,3.4))],1.5,lambda x,d: .42,'Ballast')
p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
for u0,u1 in ((-12.4,-7.05),(7.05,EST_VOIES)):
    n = round((u1-u0)/.8)
    q.face([(u0,-3.3,-.1),(u1,-3.3,-.1),(u1,-3.3,.42),(u0,-3.3,.42)],'Pierre bleue claire')
    q.block((u0+u1)/2,-3.3,.45,u1-u0,.12,.07,'Béton blanc')
    for i in range(n):
        arch(q,u0+(i+.5)*(u1-u0)/n,-3.312,0.,.5,.34,.14,'Vitre mate' if i%3 else 'smoke',6)
q.face([(-12.4,3.42,.42),(EST_VOIES,3.42,.42),(EST_VOIES,4.5,-.02),(-12.4,4.5,-.02)],'Talus')
PONT_RAIL = -36., -12.4
for v in VOIES:
    a = PONT_RAIL[0] if -2.2 < v < 0. else -12.3
    for e in (-.075,.075):
        q.block((a+EST_VOIES)/2,v+e,.455,EST_VOIES-a,.022,.05,'c3c9cc')
    for i in range(round((26.-max(a,-24.))/.2)):
        u = max(a,-24.)+.2*i
        if v < -2.9 or not -10. < u < 13.5 and v < 1.:
            q.block(u,v,.43,.06,.27,.03,'82776e')
plots.reserve(*ici(16.,.1),58.,7.4,TOUR,fixed=True)
p.draw('Voies',0,0,0)


def rame(q, u, v, modules, livree, z=.49, w=.122, h=.4, nez=.5):
    """A straight train from u to the right. livree lists (low, high, finish, extra half width), nez is the length of its pointed ends."""
    for i,L in enumerate(modules):
        coupes = [(u,1.,1.),(u+L,1.,1.)]
        profil = ((0.,.42,.4),(.2*nez,.7,.58),(.55*nez,.92,.86),(nez,1.,1.))
        if nez and i == 0:
            coupes[:1] = [(u+a,k,t) for a,k,t in profil]
        if nez and i == len(modules)-1:
            coupes[-1:] = [(u+L-a,k,t) for a,k,t in profil[::-1]]
        for low,high,m,o in livree:
            rings(q,[[(a,v+e*(w+o)*k,z+h*t*y) for e,y in ((-1,low),(1,low),(1,high),(-1,high))] for a,k,t in coupes],m)
        a, b = (u+(nez if i == 0 else .08)), u+L-(nez if i == len(modules)-1 else .08)
        n = max(1,round((b-a)/.19))
        for j in range(n+1):
            panneau(q,a+(b-a)*j/n,v-w-.006,z+.5*h,.035,.32*h,livree[-2][2])
        q.block((a+b)/2,v,z+1.03*h,.6*(b-a),1.1*w,.04,'929a9d')
        if i%3 == 1:
            q.tube(((a+b)/2-.1,v,z+1.05*h),((a+b)/2+.05,v,z+1.4*h),.01,'Fer',n=4)
        u += L+.03
    return u


eurostar = ((.03,.16,'3b4148',-.012),(.16,.5,'8e1f2f',0.),(.5,.82,'smoke',-.003),(.82,.97,'8e1f2f',0.),(.97,1.03,'b9bdbf',-.03))
ice = ((.03,.16,'3b4148',-.012),(.16,.42,'f1f1ed',0.),(.42,.49,'c5202b',.002),(.49,.82,'smoke',-.003),(.82,.97,'f1f1ed',0.),(.97,1.03,'d9dbdb',-.03))
sncb = ((.03,.16,'3b4148',-.012),(.16,.34,'2f5d9c',0.),(.34,.41,'f0c02f',.002),(.41,.5,'e4e6e6',0.),(.5,.82,'smoke',-.003),(.82,.96,'e4e6e6',0.),(.96,1.03,'aab0b4',-.03))
intercity = ((.03,.16,'3b4148',-.012),(.16,.38,'a8322b',0.),(.38,.44,'f0c02f',.002),(.44,.52,'dfe2e2',0.),(.52,.82,'cool',-.003),(.82,.96,'dfe2e2',0.),(.96,1.03,'9aa1a5',-.03))

p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
rame(q,-1.6,VOIES[0],[2.05]+[1.62]*7+[2.05],eurostar)
rame(q,-9.8,VOIES[3],[2.]+[1.9]*6+[2.],ice)
rame(q,-31.,VOIES[1],[1.9]*9,intercity,nez=.18)
rame(q,-6.8,VOIES[5],[1.7]*4,sncb,nez=.18)
rame(q,9.6,VOIES[6],[1.7]*5,sncb,nez=.18)
rame(q,-11.,VOIES[7],[1.7]*4,sncb,nez=.18)
rame(q,24.,VOIES[4],[1.9]*7,intercity,nez=.18)
for u in [-11.6,-9.6]+[16.4+2.6*i for i in range(12)]:
    # Portals that carry the overhead line
    for v in (-3.18,3.3):
        q.vertical(u,v,.42,1.46,.028,'Acier',n=4)
    q.block(u,.06,1.42,.05,6.5,.07,'Acier')
    for v in VOIES:
        q.vertical(u,v,1.2,1.4,.012,'Fer',n=4)
for v in VOIES:
    for u0,u1 in ((-12.4 if not -2.2 < v < 0. else PONT_RAIL[0],-7.95),(7.95,EST_VOIES)):
        q.block((u0+u1)/2,v,1.17,u1-u0,.012,.012,'Fer')
p.draw('Trains et caténaires',0,0,0)

group('12  •  Ponts')
p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
# The railway crosses the river on low steel girders
q.block(-24.2,-1.18,.36,23.6,2.1,.14,'Ballast')
q.block(-24.2,-1.18,.25,23.6,2.16,.14,'Acier')
for v in (-2.27,-.09):
    q.block(-24.2,v,.66,23.6,.05,.05,'Acier')
    for i in range(48):
        u = -36.+.5*i
        q.tube((u,v,.3),(u+.25,v,.66),.018,'Acier',n=4)
        q.tube((u+.25,v,.66),(u+.5,v,.3),.018,'Acier',n=4)
for u in (-13.,-15.8,-18.8,-21.8,-24.8):
    rings(q,[[(u+a*k,-1.18+b*k,z) for a,b in ((-.17,-1.05),(0.,-1.3),(.17,-1.05),(.17,1.05),(0.,1.3),(-.17,1.05))] for z,k in ((-1.4,1.15),(-.2,1.),(.2,1.))],'Pierre bleue claire')
for i in range(6):
    u = -34.6+4.4*i
    for v in (-2.36,0.):
        q.vertical(u,v,.3,1.46,.026,'Acier',n=4)
    q.block(u,-1.18,1.42,.05,2.4,.06,'Acier')
p.draw('Pont du chemin de fer',0,0,0)

FA, FB = (gauche(-9.2)+.7,-9.2), (droite(-11.2)-.7,-11.2)         # the ends of the Fragnée bridge
CAP_F, PORTEE_F = atan2(FA[1]-FB[1],FA[0]-FB[0]), hypot(FA[0]-FB[0],FA[1]-FB[1])
MILIEU = (FA[0]+FB[0])/2, (FA[1]+FB[1])/2


def bombe(u):
    """The deck of the Fragnée bridge, a little higher in the middle."""
    return .1+.2*max(0.,1.-(u/6.2)**2)


def renommee(q, u, v, z, h, cap):
    """A gilded figure of Fame with spread wings on a ball, blowing her trumpet."""
    f = Repere(q,u,v,z,cap,h)
    lathe(f,0.,0.,[(0.,.05),(.06,.1),(.12,.1),(.18,.04)],'Or',8)
    lathe(f,0.,0.,[(.17,.05),(.24,.13),(.42,.1),(.56,.08),(.7,.11),(.76,.05)],'Or',7,stretch=.75)
    lathe(f,.02,0.,[(.76,.035),(.8,.06),(.87,.06),(.91,.02)],'Or',6)
    for s in (-1,1):
        aile = [(0.,.62),(.16,.86),(.42,1.14),(.5,1.06),(.4,.78),(.22,.56),(.06,.5)]
        v = [(s*a,.07+.18*a,b) for a,b in aile]
        f.face(v if s < 0 else v[::-1],'Or')
        f.face(v[::-1] if s < 0 else v,'Or')
    f.tube((.06,-.04,.74),(.34,-.16,.98),.016,'Or',.034,5)
    f.tube((-.06,-.02,.68),(-.2,-.12,.5),.022,'Or',n=4)


p = city_parts()
q = Repere(p,*MILIEU,0.,CAP_F)
PILES = -5.85,-1.95,1.95,5.85
for a,b in zip(PILES,PILES[1:]):
    # Three flat steel arches, copied from the bridge of Alexander III in Paris
    n, m = 14, (a+b)/2
    r = (b-a)/2-.2
    pts = [m-r+2*r*i/n for i in range(n+1)]
    for v in (-.8,-.4,0.,.4,.8):
        arc = [(u,v,-.42+.36*(1-((u-m)/r)**2)) for u in pts]
        poutre(q,arc,.05,.1 if abs(v) > .7 else .07,'Acier pâle')
        if abs(v) > .7:
            for (u,_,z) in arc[1:-1]:
                q.block(u,v,(z+bombe(u))/2,.03,.04,max(.02,bombe(u)-z),'Acier pâle')
xs = [-6.6+13.2*i/33 for i in range(34)]
for a,b in zip(xs,xs[1:]):
    za, zb = bombe(a), bombe(b)
    for v0,v1,o,m in ((-.88,-.5,.05,'Dalles claires'),(-.5,.5,.02,'Asphalte'),(.5,.88,.05,'Dalles claires')):
        q.face([(a,v0,za+o),(b,v0,zb+o),(b,v1,zb+o),(a,v1,za+o)],m)
    for s in (-1,1):
        w = [(a,s*.88,za-.09),(b,s*.88,zb-.09),(b,s*.88,zb+.06),(a,s*.88,za+.06)]
        q.face(w if s < 0 else w[::-1],'Pierre blanche')
        q.block((a+b)/2,s*.88,(za+zb)/2+.26,b-a+.01,.05,.035,'Pierre blanche')
        for i in range(3):
            q.vertical(a+(b-a)*(i+.5)/3,s*.88,(za+zb)/2+.05,(za+zb)/2+.25,.02,'Pierre blanche',.014,n=5)
for u in PILES:
    fort = abs(u) > 5.
    rings(q,[[(u+a*k,b*k,z) for a,b in ((-.2,-.95),(0.,-1.2),(.2,-.95),(.2,.95),(0.,1.2),(-.2,.95))] for z,k in ((-1.4,1.2),(-.35,1.05),(-.3,1.12),(-.22,1.12),(-.18,1.),(bombe(u)-.02,1.))],'Pierre de taille')
    for s in (-1,1):
        if fort:
            # Tall columns with winged figures at both ends
            c = Repere(q,u+(.2 if u > 0 else -.2),s*1.04,bombe(u))
            c.block(0.,0.,.2,.38,.38,.5,'Pierre de taille')
            c.block(0.,0.,.47,.46,.46,.06,'Pierre blanche')
            lathe(c,0.,0.,[(.5,.14),(.56,.12),(1.5,.1),(1.56,.14),(1.62,.15)],'Pierre blanche',12)
            c.block(0.,0.,1.65,.34,.34,.06,'Pierre blanche')
            renommee(c,0.,0.,1.67,.62,-pi/2*.4*s)
        else:
            q.block(u,s*.93,bombe(u)+.18,.3,.18,.4,'Pierre blanche')
            lathe(q,u,s*.93,[(bombe(u)+.38,.03),(bombe(u)+.62,.02),(bombe(u)+.66,.055),(bombe(u)+.76,.05),(bombe(u)+.8,.01)],'Bronze',6)
p.draw('Pont de Fragnée',0,0,0)
plots.reserve(*MILIEU,PORTEE_F+2.6,2.4,CAP_F,fixed=True)


# La Belle Liégeoise: a slender suspended deck, 163 m between its masts, from the esplanade to the lawn of the park
PASSERELLE = Ligne([(1.15,-11.4),(1.5,-13.),(1.95,-15.4),(2.9,-19.3),(4.1,-24.2),(5.3,-29.),(6.4,-33.4),(7.,-35.6),(8.2,-37.1),(10.2,-37.4),(12.,-36.8)])
S_MATS = 6.7, 20.7


def pont_haut(s):
    """Height of the walking deck over its length."""
    return .06+.98*doux(s/4.8)*(1.-doux((s-22.6)/(PASSERELLE.long-23.4)))


p = city_parts()
n = round(PASSERELLE.long/.4)
S = [PASSERELLE.long*i/n for i in range(n+1)]
def traverse(s, u, z=0.):
    x, d, _ = PASSERELLE.at(s,u)
    return x, d, pont_haut(s)+z
for a,b in zip(S,S[1:]):
    for u0,u1,z,m in ((-.32,.32,0.,'Bois'),(-.41,-.32,.02,'Acier pâle'),(.32,.41,.02,'Acier pâle')):
        p.face([traverse(a,u0,z),traverse(a,u1,z),traverse(b,u1,z),traverse(b,u0,z)],m)
    for s in (-1,1):
        w = [traverse(a,s*.41,-.13),traverse(a,s*.41,.02),traverse(b,s*.41,.02),traverse(b,s*.41,-.13)]
        p.face(w if s < 0 else w[::-1],'Acier pâle')
        p.tube(traverse(a,s*.4,.27),traverse(b,s*.4,.27),.012,'Acier',n=4)
        for t in (0.,.5):
            p.tube(traverse(a+t*(b-a),s*.4,0.),traverse(a+t*(b-a),s*.4,.27),.009,'Acier',n=4)
        for z in (.09,.18):
            p.tube(traverse(a,s*.4,z),traverse(b,s*.4,z),.005,'Acier',n=4)
    p.face([traverse(a,-.41,-.13),traverse(b,-.41,-.13),traverse(b,.41,-.13),traverse(a,.41,-.13)],'Acier')
HMAT = 3.3
for s0,sens in zip(S_MATS,(-1,1)):
    for e in (-1,1):
        # Leaning masts, the cables hang between them and go down to the banks
        pied, tete = traverse(s0,.56*e,-1.55), traverse(s0,.9*e,HMAT-1.)
        p.tube(pied,tete,.085,'Acier pâle',.045,8)
        ancre = PASSERELLE.at(max(.3,min(PASSERELLE.long,s0+sens*3.6)),e*1.05)
        p.tube(tete,(*ancre[:2],.1),.016,'Acier',n=4)
        p.block(*ancre[:2],.08,.24,.24,.2,'Béton')
    a, b = PASSERELLE.at(s0,-.75), PASSERELLE.at(s0,.75)
    p.tube((*a[:2],-.35),(*b[:2],-.35),.24,'Pierre bleue claire',n=8)
    for w in (a,b):
        p.vertical(*w[:2],-1.4,-.2,.26,'Pierre bleue claire',.22,n=10)
for e in (-1,1):
    def cable(s):
        t = 2*(s-S_MATS[0])/(S_MATS[1]-S_MATS[0])-1.
        x, d, _ = PASSERELLE.at(s,e*(.45+.45*t*t))
        return x, d, pont_haut(s)+.42+(HMAT-1.42)*t*t+(pont_haut(S_MATS[0])-pont_haut(s))*t*t
    n = 34
    for i in range(n):
        a, b = (S_MATS[0]+(S_MATS[1]-S_MATS[0])*k/n for k in (i,i+1))
        p.tube(cable(a),cable(b),.02,'Acier',n=4)
        if i:
            p.tube(cable(a),traverse(a,.41*e,0.),.006,'Acier',n=4)
p.draw('Passerelle La Belle Liégeoise',0,0,0)
for i in range(18):
    x, d, _ = PASSERELLE.at((i+.5)/18*PASSERELLE.long)
    plots.reserve(x,d,1.7,1.7,0.,fixed=True)


group('13  •  Place des Guillemins et tour des Finances')
p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
q.face([(-7.3,-10.35,.02),(7.7,-10.35,.02),(7.7,-3.3,.02),(-7.3,-3.3,.02)],'Dalles')
for i in range(9):
    # Rings of pale stone run out from the doors over the square
    r, n = 2.5+.72*i, 40
    pts = [(cos(a),sin(a)) for a in (pi*(1.08+.84*k/n) for k in range(n+1))]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        w = [(k*u,-2.4+k*v,.028) for u,v,k in ((a,b,r+.13),(c,e,r+.13),(c,e,r),(a,b,r))]
        if all(-10.25 < v < -4.3 and abs(u) < 7.2 for u,v,_ in w):
            q.face(w,'Dalles claires' if i%3 else 'Pierre bleue')
VT = -9.55                                  # the tram line crosses the front of the square
for u0,u1,m in ((-9.4,-7.3,'Pavé'),(7.7,30.,'Pelouse')):
    q.face([(u0,VT-.42,.024),(u1,VT-.42,.024),(u1,VT+.42,.024),(u0,VT+.42,.024)],m)
for v in (VT-.2,VT+.2):
    for e in (-.055,.055):
        q.block(10.3,v+e,.036,39.4,.018,.012,'8b8f90')
    q.block(10.3,v,.86,39.4,.009,.009,'Fer')
for i in range(12):
    u = -6.9+3.05*i
    q.vertical(u,VT+.42,0.,.98,.02,'Acier',.014,n=5)
    q.tube((u,VT+.42,.92),(u,VT-.3,.9),.012,'Acier',n=4)
q.block(3.6,VT+.56,.05,3.8,.3,.08,'Pierre bleue claire')
for u in (2.7,4.5):
    q.block(u,VT+.6,.52,1.,.26,.025,'Acier')
    q.block(u,VT+.7,.3,.94,.012,.4,'Verrière claire')
    q.block(u,VT+.62,.2,.5,.08,.02,'Bois')
tram = ((.03,.16,'3b4148',-.01),(.16,.4,'e9e6dd',0.),(.4,.47,'c5302c',.002),(.47,.52,'f0c02f',.002),(.52,.86,'smoke',-.003),(.86,.97,'e9e6dd',0.),(.97,1.05,'b9bdbf',-.025))
rame(q,-4.6,VT-.2,[.62]+[.46]*5+[.62],tram,.045,.112,.36,.3)
rame(q,13.4,VT+.2,[.62]+[.46]*5+[.62],tram,.045,.112,.36,.3)


def bus(q, u, v, a, teinte='f0c02f', z=.03):
    """A city bus with its nose along u."""
    f = Repere(q,u,v,z,a)
    f.block(0,0,.17,1.02,.24,.22,teinte)
    f.block(0,0,.225,1.026,.246,.1,'Vitre claire')
    f.block(0,0,.08,1.024,.244,.05,'c23b2e')
    f.block(0,0,.29,.9,.2,.03,'d9d5ca')
    for x in (-.32,.32):
        for s in (-1,1):
            f.tube((x,s*.09,.05),(x,s*.127,.05),.05,'Fer',n=8)


def voiture(q, u, v, a, teinte, z=.03, taxi=False):
    """A car with its nose along u."""
    f = Repere(q,u,v,z,a,.68)
    f.block(0,0,.13,.6,.25,.13,teinte)
    rings(f,[[(x*s+.02,y*t,w) for x,y in ((-.2,-.115),(.17,-.115),(.17,.115),(-.2,.115))] for w,s,t in ((.195,1.05,1.),(.29,.76,.86))],'smoke')
    f.block(0,0,.293,.27,.19,.012,teinte)
    if taxi:
        f.block(0,0,.32,.05,.12,.04,'honey')
    for x in (-.19,.19):
        for s in (-1,1):
            f.tube((x,s*.09,.06),(x,s*.132,.06),.062,'Fer',n=8)
    for s in (-1,1):
        f.block(.302,s*.085,.14,.012,.05,.03,'opal')
        f.block(-.302,s*.09,.15,.012,.045,.03,'b43020')


for u,v,a in ((-6.4,-5.5,.5),(-6.4,-6.7,.5),(-6.4,-7.9,.5)):
    q.block(u+.5,v+.05,.04,1.3,.2,.06,'Pierre bleue claire')
    q.block(u+.5,v+.05,.52,1.,.24,.025,'Acier')
    for x in (.1,.9):
        q.vertical(u+x,v+.05,.06,.52,.013,'Acier',n=4)
bus(q,-5.95,-5.95,.04)
bus(q,-5.9,-7.15,.04)
for i in range(5):
    voiture(q,4.3+.52*i,-5.05-.05*i,.0,'22262b' if i%2 else 'e8e6df',.03,True)
p.draw('Place Pierre Clerdent',0,0,0)
plots.reserve(*ici(.2,-7.),15.4,7.2,TOUR,fixed=True)
plots.reserve(*ici(18.,VT),25.,1.1,TOUR,fixed=True)

p = city_parts()
q = Repere(p,*GARE,0.,TOUR)
q.face([(-2.1,-18.3,.02),(2.3,-18.3,.02),(2.3,-10.3,.02),(-2.1,-10.3,.02)],'Dalles')
q.face([(-.75,-18.3,.026),(.75,-18.3,.026),(.75,-10.3,.026),(-.75,-10.3,.026)],'Dalles claires')
for e in (-1,1):
    q.block(1.36*e+.05,-14.4,.05,.72,7.2,.08,'Pierre bleue claire')
    q.block(1.36*e+.05,-14.4,.062,.62,7.1,.08,'Pelouse')
    for i in range(6):
        q.block(.86*e,-11.4-1.15*i,.13,.1,.5,.03,'Bois')
        q.block(.86*e,-11.4-1.15*i,.08,.07,.4,.09,'Béton blanc')
p.draw('Esplanade des Guillemins',0,0,0)
plots.reserve(*ici(.1,-14.4),4.4,8.4,TOUR,fixed=True)


def tour_des_finances(q):
    """Two curved shells of glass, 28 floors high, with a dark joint between them and a sail of glass on top."""
    etage, W, L, n, r = .42, 1.05, 2.2, 12, Random(28)
    q.block(0,0,5.6,.19,2*L-.24,11.2,'3f5663')      # just behind the glass
    for s,N in ((-1,26),(1,28)):
        bord = [(s*(.1+(W-.1)*max(0.,1-(2*i/n-1)**2)**.72),L*(2*i/n-1)) for i in range(n+1)]
        def pan(a, b, z0, z1, zb0, zb1, m, o=0.):
            v = [(a[0]+s*o,a[1],z0),(b[0]+s*o,b[1],zb0),(b[0]+s*o,b[1],zb1),(a[0]+s*o,a[1],z1)]
            q.face(v if s > 0 else v[::-1],m)
        for j in range(N):
            z, allume = j*etage, 0
            for i,(a,b) in enumerate(zip(bord,bord[1:])):
                allume = allume-1 if allume > 0 else r.randint(1,4) if r.random() < .085 else 0
                m = 'Vitre claire' if allume else r.choice(('Verre de tour','Verre de tour','Verre de tour clair'))
                pan(a,b,z+.045,z+etage,z+.045,z+etage,m)
                pan(a,b,z-.012,z+.05,z-.012,z+.05,'Acier pâle',.014)
        haut = [N*etage+(.12 if s < 0 else .34+.62*(1-i/n)) for i in range(n+1)]
        for i in range(n):
            pan(bord[i],bord[i+1],N*etage,haut[i],N*etage,haut[i+1],'Verre de tour clair')
            pan(bord[i],bord[i+1],haut[i]-.05,haut[i],haut[i+1]-.05,haut[i+1],'Acier pâle',.014)
            v = [(*bord[i],haut[i]),(*bord[i+1],haut[i+1]),(bord[i+1][0]-s*.03,bord[i+1][1],haut[i+1]),(bord[i][0]-s*.03,bord[i][1],haut[i])]
            q.face(v if s > 0 else v[::-1],'Acier pâle')
        toit = [(*b,N*etage) for b in bord]+[(s*.02,L-.1,N*etage),(s*.02,.1-L,N*etage)]
        q.face(toit if s > 0 else toit[::-1],'Toit plat')
        q.face([(s*.1,L-.12,0.),(s*.1,.12-L,0.),(s*.1,.12-L,N*etage+.1),(s*.1,L-.12,N*etage+.1)][::-s],'3f5663')
        for i in range(0,n+1,2):
            a = bord[i]
            q.vertical(a[0]+s*.012,a[1],0.,haut[i],.017,'Acier pâle',n=4)
    q.block(.5,.3,28*etage+.16,.5,1.5,.34,'Zinc')
    q.vertical(.42,.2,28*etage,13.85,.05,'Acier pâle',.014,n=6)
    q.vertical(.42,.2,13.8,13.92,.035,'c9402f',n=6)
    # A low glass hall around the foot
    rings(q,[[(a*1.75,b*2.8,z) for a,b in ((-1,-.86),(-.8,-1),(.8,-1),(1,-.86),(1,1),(-1,1))] for z in (0.,.62)],'Vitre chaude')
    rings(q,[[(a*1.9,b*2.95,z) for a,b in ((-1,-.86),(-.8,-1),(.8,-1),(1,-.86),(1,1),(-1,1))] for z in (.62,.7)],'Béton blanc')
    for i in range(11):
        q.vertical(-1.35+.27*i,-2.83,0.,.62,.022,'Béton blanc',n=4)
    for i in range(17):
        for s in (-1,1):
            q.vertical(s*1.77,-2.3+.3*i,0.,.62,.022,'Béton blanc',n=4)


p = city_parts()
tour_des_finances(Repere(p,*ici(6.15,-14.4),.02,TOUR+.05))
p.draw('Tour des Finances',0,0,0)
plots.reserve(*ici(6.15,-14.4),4.1,6.4,TOUR,fixed=True)


def paradis_express(q, w, l, n, phase, etage=.36):
    """A house with rippling terraces and hedges on every floor."""
    m, r = 44, Random(round(phase*100))
    def ligne(k, z, v=1.):
        out = []
        for i in range(m):
            a = tau*i/m
            c, s = cos(a), sin(a)
            f = (abs(c)**5+abs(s)**5)**-.2
            g = k+v*.055*sin(4*a+phase)+v*.035*sin(7*a+2*phase)
            out.append((w/2*c*f*g,l/2*s*f*g,z))
        return out
    for j in range(n):
        z, k = j*etage, 1.-.035*max(0,j-n+3)
        verre = [ligne(.9*k,z,.3),ligne(.9*k,z+etage-.05,.3)]
        for i in range(m):
            a, b = i, (i+1)%m
            q.face([verre[0][a],verre[0][b],verre[1][b],verre[1][a]],r.choice(('cool','smoke','Vitre chaude','cool','Enduit blanc','Vitre mate','Vitre claire')) if j else 'Vitre claire')
        rings(q,[ligne(k,z+etage-.055),ligne(k,z+etage)],'Enduit blanc')
        if j < n-1:
            for i in range(m):
                if r.random() < .8:
                    (a,b,_),(c,e,_) = (ligne(.965*k,0.)[t%m] for t in (i,i+1))
                    f = Repere(q,(a+c)/2,(b+e)/2,z+etage,atan2(e-b,c-a))
                    f.block(0,0,.045,hypot(c-a,e-b)*1.05,.07,r.uniform(.07,.13),r.choice(('Haie','567f3c','6d8650')))
    rings(q,[ligne(.93*k,n*etage),ligne(.93*k,n*etage+.05)],'Pelouse')
    q.block(.1*w,0,n*etage+.14,.3*w,.4*l,.22,'Enduit blanc')


p = city_parts()
for u,v,w,l,n,t in ((-3.95,-14.9,2.6,2.3,7,.4),(-4.9,-12.1,3.,1.9,5,1.7),(-7.5,-14.1,2.3,2.4,7,2.9)):
    paradis_express(Repere(p,*ici(u,v),.02,TOUR+.03*t),w,l,n,t)
    plots.reserve(*ici(u,v),w+.2,l+.2,TOUR,fixed=True)
p.draw('Paradis Express',0,0,0)


group('14  •  Maisons des Guillemins')
tirage, ECH = Random(1500), .68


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


def maison(p, x, d, z, w, l, h, n, mur, toit, turn=0., forme='pente', *, k=ECH, vitrine=False, lucarnes=0, souches=1, soin=2, logette=False, dos=False, pente=.36, socle=.7, bouts=()):
    """A Liège town house, w x l on plan and h to the eaves (times k), with its front towards -v.

    forme  pente (ridge along the street), mansarde, pignon (stepped gable to the street) or deco (flat, behind a parapet)
    dos    the viewer sees the yard side: plain windows there, none on the front
    """
    q = Repere(p,x,d,z,turn,k)
    s, a, b = h/n, w/2, l/2
    baies = max(2,round(w/(.86*s)))
    t, brique = w/baies, mur in briques
    pierre = tirage.choice(('Pierre bleue claire','Pierre blanche')) if brique else 'Pierre bleue claire'
    q.block(0,0,(h-socle)/2,w,l,h+socle,mur)
    q.block(0,-b,.1*s,w-.02,.06,.2*s,'Pierre bleue')
    porte = tirage.randrange(baies)
    for j in range(n):
        for i in range(baies):
            u = (i+.5)*t-a
            if dos:
                f = Repere(q,0,0,0,pi)
                panneau(f,u,-b-.01,(j+.25)*s,.36*s,.52*s,'f0e9db')
                panneau(f,u,-b-.018,(j+.28)*s,.29*s,.45*s,tirage.choice(vitres))
            elif j == 0 and vitrine:
                panneau(q,u,-b-.034,.02,.9*t,.84*s,'3d4247')
                panneau(q,u,-b-.044,.12*s,.78*t,.6*s,tirage.choice(('Vitre chaude','Vitre claire','cool','Vitre chaude','smoke')))
            elif j == 0 and i == porte:
                panneau(q,u,-b-.034,0.,min(.5*t,.36*s),.84*s,pierre)
                panneau(q,u,-b-.042,0.,min(.38*t,.27*s),.62*s,tirage.choice(('6b3a2c','2f4a44','3a4a66','5a4632')))
                panneau(q,u,-b-.042,.66*s,min(.38*t,.27*s),.13*s,'Vitre claire')
            else:
                fenetre(q,u,-b,(j+.23)*s,min(.46*t,.36*s),(.56 if j < n-1 or n < 3 else .47)*s,pierre,soin)
    if vitrine and not dos:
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
    if logette and n > 2 and not dos:
        # A bay window over two floors
        u, g = 0. if baies%2 else (.5*t if porte < baies/2 else -.5*t), min(.95*t,.62)
        q.block(u,-b-.12,2.05*s,g,.24,1.62*s,'Enduit blanc')
        for j in (1,2):
            for e in (-.25,.25):
                panneau(q,u+e*g,-b-.25,(j+.3)*s,.38*g,.52*s,tirage.choice(vitres))
            panneau(Repere(q,u-g/2,-b-.12,0,-pi/2),0,-.008,(j+.3)*s,.15,.52*s,'cool')
        q.block(u,-b-.12,2.9*s,g+.08,.3,.05,'Zinc')
    for i in (1,3):
        # The odd window in a party wall that stands free
        if faces(turn)[i] > .08 and i in bouts:
            for j in range(n):
                for e in (-.24,.2):
                    fenetre(Repere(q,0,0,0,i*pi/2),e*l,-a,(j+.25)*s,.3*s,.5*s,pierre,1)
        elif faces(turn)[i] > .08 and tirage.random() < .5:
            fenetre(Repere(q,0,0,0,i*pi/2),tirage.uniform(-.2,.2)*l,-a,(n-1+.25)*s,.24*s,.45*s,pierre,0)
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
        g, r = Repere(q,0,0,0,pi/2), .5*w*1.05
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
            i, v = 2*rise/l, -.42*b
            y, u = h+i*(v+b), tirage.uniform(-.2,.2)*w
            q.face([(u-.13,v-.16,y-.16*i+.02),(u+.13,v-.16,y-.16*i+.02),(u+.13,v+.16,y+.16*i+.02),(u-.13,v+.16,y+.16*i+.02)],'smoke')
    if lucarnes:
        lucarnes = max(1,min(lucarnes,int(.86*w/(.7*s))))
        for i in range(lucarnes):
            lucarne(q,((i+.5)/lucarnes-.5)*.86*w,b,h,2*rise/l,.2,.46*s,.42*s,'Enduit blanc' if toit in ardoises else mur,toit)
    for i in range(souches):
        souche(q,(.42 if (i+n)%2 else -.42)*w,tirage.uniform(.02,.2)*l,h,h+rise+tirage.uniform(.16,.36)*s)


def rangee(name, seed, ligne, *, w=(.72,1.05), l=(1.25,1.5), n=(3,4,3), etage=.62, k=ECH, soin=2, vitrine=0., trous=0., recul=0., haut=plat, voile=0., dos=False,
           formes=('pente','pente','deco','mansarde','pente','pignon'), couleurs=murs, toits=None, pente=(.32,.42)):
    """Terraced houses along a polyline. The fronts look to the right of the walking direction. k shrinks all details, voile adds haze."""
    r, p = Random(seed), city_parts()
    toits = toits or ardoises+tuiles
    voie = Ligne(ligne,0)
    t, avant = 0., (None,None)
    while t < voie.long-.6*w[0]:
        a, m, e = r.uniform(*w), r.uniform(*l), r.choice(n)
        if t+a > voie.long-.7*w[0]:
            a = voie.long-t
        x, d, h = voie.at(t+a/2,-(m/2+recul+r.uniform(0.,.03)))
        bouts = (3,)*(t == 0.)+(1,)*(t+a > voie.long-.05)
        t += a
        if not plots.fits(x,d,.9*a,.86*m,h) or abs(x-lens.x) > lens.reach(d)+.8 or RIVE.pres(x,d)[1] < 2.7+.4*m and x > -20.:
            t += .3-a
            continue
        plots.reserve(x,d,a,m,h,fixed=True)
        if d > town.start:
            town.reserve(x,d,a+.1,m+.1,h)
        if r.random() < trous:
            t += r.uniform(.4,1.)
        avant = r.choice([q for q in couleurs if q != avant[0]]), r.choice([q for q in toits if q != avant[1]] or toits)
        c, s = cos(h), sin(h)
        coins = [haut(x+c*u*a/2-s*v*m/2,d+s*u*a/2+c*v*m/2) for u in (-1,1) for v in (-1,1)]
        maison(p,x,d,coins[0]*.5+coins[2]*.5,a/k,m/k,e*etage*r.uniform(.95,1.1),e,*avant,h,r.choice(formes),k=k,soin=soin,vitrine=r.random() < vitrine,
               lucarnes=r.choice((0,1,2)),souches=r.choice((1,1,2)),logette=r.random() < .2,dos=dos,bouts=bouts,pente=r.uniform(*pente),socle=max(.7,(max(coins)-min(coins))/k+.3))
    if p.vs:
        (bd.veil(p,voile,0.,town.sky) if voile else p).draw(name,0,0,0)


def immeuble(p, x, d, z, w, l, n, mur, turn=0., etage=.36, balcons=True, k=1.):
    """A block of flats from the sixties with bands of windows, balconies and a lift house on the roof."""
    q, h = Repere(p,x,d,z,turn,k), n*etage
    q.block(0,0,h/2-.3,w,l,h+.6,mur)
    for c,(a,b) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        if faces(turn)[c] < -.35:
            continue
        f, m = Repere(q,0,0,0,c*pi/2), max(2,round(a/.42))
        for j in range(n):
            for i in range(m):
                u = ((i+.5)/m-.5)*a*.96
                g = a/m*(.8 if j == 0 else .62)
                panneau(f,u,-b/2-.01,(j+.2)*etage,g,.62*etage,tirage.choice(vitres) if j else 'Vitre claire')
                panneau(f,u+.04*g,-b/2-.014,(j+.2)*etage,.03,.62*etage,'f0e9db')
            if j and c%2 == 0:
                f.block(0,-b/2-.012,(j+.03)*etage,a,.026,.07*etage,'Béton blanc')
                if balcons:
                    for i in range(0,m,2):
                        u = ((i+.5)/m-.5)*a*.96
                        f.block(u,-b/2-.1,(j+.05)*etage,a/m*.9,.2,.03,'Béton blanc')
                        f.block(u,-b/2-.19,(j+.19)*etage,a/m*.9,.014,.26*etage,'Verrière bleue' if i%4 else 'Béton blanc')
    q.block(0,0,h+.04,w+.05,l+.05,.09,'Béton blanc')
    q.block(0,0,h+.07,w-.1,l-.1,.06,'Gravillon')
    q.block(-.2*w,.05*l,h+.2,.24*w,.4*l,.26,mur)
    q.block(.22*w,-.1*l,h+.13,.2*w,.24*l,.1,'Zinc')
    q.vertical(.3*w,.2*l,h,h+.5,.012,'Fer',n=4)


def au_quai(u, o=2.8):
    """Where a street at u reaches the quay road."""
    v = -12.
    while RIVE.pres(*ici(u,v))[1] > o:
        v -= .1
    return v


def sur(d):
    """Station on the left bank at depth d."""
    return RIVE.pres(gauche(d),d)[0]


# The brick quarter between the station and the quay, cut by streets that run to the river
RUES, LONGUES = (9.2,15.8,22.6,29.8), (-6.3,-12.,-17.4,-23.)
p = city_parts()
for v in LONGUES:
    u0 = RUES[0]+.6
    while RIVE.pres(*ici(u0,v))[1] < 3.6:
        u0 += .2
    rue(p,Ligne([ici(u0,v),ici(36.,v)],0),0.,36.-u0,.42,.26)
    plots.reserve(*ici(u0/2+18.,v),36.-u0,1.36,TOUR,fixed=True)
for u in RUES:
    # From one long street to the next. The last piece lies a little higher where it meets the quay
    w = au_quai(u,2.7)
    noeuds = [-3.4]+[v for v in LONGUES if v > w+1.4 and u > RUES[0]]+[w-.7]
    for a,b in zip(noeuds,noeuds[1:]):
        a, b = a-.7, b+.7
        rue(p,Ligne([ici(u,a),ici(u,b)],0),0.,a-b,.36,.22,axe=False,haut=lambda x,d: .014*(b < w+.1))
    plots.reserve(*ici(u,w/2-1.8),1.16,-3.6-w,TOUR,fixed=True)
OBSERVATOIRE = Ligne([(FA[0]+.6,FA[1]+.1),(-9.6,-8.75),(-7.9,-8.25)])
rue(p,OBSERVATOIRE,0.,OBSERVATOIRE.long,.44,.26,haut=lambda x,d: .014)
plots.reserve(-9.6,-8.75,4.2,1.4,.2,fixed=True)
p.draw('Rues des Guillemins',0,0,0)
p = city_parts()
u, v = 19.2, -20.
immeuble(p,*ici(u,v),0.,1.9,1.7,20,'Brique jaune',TOUR+.1,.375)
plots.reserve(*ici(u,v),2.3,2.1,TOUR,fixed=True)
p.draw('Tour Kennedy',0,0,0)
p = city_parts()
immeuble(p,-9.2,-12.35,0.,2.,1.25,8,'Enduit gris',-.6)
plots.reserve(-9.2,-12.35,2.,1.25,-.6,fixed=True)
p.draw('Immeuble du quai de Rome',0,0,0)
RIVERAINS = dict(n=(4,3,5,4),formes=('mansarde','deco','pente','pignon'),vitrine=.2)
rangee('Quai de Rome, amont',500,RIVE.suite(sur(1.6),sur(-8.),3.),**RIVERAINS)
rangee('Quai de Rome, aval',501,RIVE.suite(RIVE.pres(8.6,-18.5)[0],0.,3.),**RIVERAINS)
for i,(a,b) in enumerate(zip(RUES,RUES[1:]+(36.,))):
    a, b = a+.62, b-.62
    rangee(f'Rue du Plan Incliné {i}',510+i,[ici(a,-5.55),ici(b,-5.55)],n=(3,3,4),vitrine=.3)
    for v,sens,m in ((-7.05,-1,(3,3,2)),(-11.25,1,(3,4,3)),(-12.75,-1,(3,3,2)),(-16.65,1,(3,3,4)),(-18.15,-1,(3,3,2)),(-22.25,1,(3,4,3)),(-23.75,-1,(3,3,2)),(-27.8,1,(3,3,4))):
        rangee(f'Rue de Fragnée {i} {-v:.0f}',520+7*i-round(v),[ici(a,v),ici(b,v)][::sens],n=m,vitrine=.35 if v == -11.25 else .15,dos=sens < 0)
rangee('Rue de Serbie',560,[(-11.3,-7.6),(-8.6,-7.05)],n=(3,4,3),vitrine=.6)
rangee('Rue de Sclessin',561,[(-11.9,-3.9),(-8.1,-3.2)],n=(3,3,4))
rangee('Rue Mandeville',562,[ici(9.,6.),ici(46.,6.)],n=(3,3,2))
# Fétinne and Angleur on the shore opposite
p = city_parts()
for d,x1 in ((-11.9,-23.9),(5.6,-23.6)):
    rue(p,Ligne([(-46.,d-1.),(x1,d)],0),0.,hypot(46.+x1,1.),.42,.26)
p.draw('Rue de Fétinne',0,0,0)
for i,(d,x1,sens) in enumerate(((-10.9,-24.3,1),(-7.9,-24.2,-1),(-6.6,-24.2,1),(.4,-23.9,1),(3.4,-23.8,1),(6.6,-23.8,1),(-13.3,-25.4,-1),(-16.,-25.6,1))):
    rangee(f'Rue de Fétinne {i}',570+i,[(-45.,d-.5),(x1,d)][::sens],n=(2,3,3) if i < 6 else (2,3,2),trous=.12,dos=sens < 0)


group('15  •  Parc de la Boverie')
def musee(q):
    """The palace of the fair of 1905 in pale stone, and the glass hall on thin columns that was added towards the water."""
    def corps(u0, u1, v0, v1, h, baies):
        u, v, w, l = (u0+u1)/2, (v0+v1)/2, u1-u0, v1-v0
        q.block(u,v,h/2-.1,w,l,h+.2,'Pierre de taille')
        q.block(u,v,.11,w+.08,l+.08,.22,'Pierre blanche')
        for z,o,t in ((h-.26,.05,.05),(h-.02,.14,.07),(h+.05,.06,.05)):
            q.block(u,v,z,w+o,l+o,t,'Pierre blanche')
        for c,(a,b,x,y) in enumerate(((w,l,u,v),(l,w,u,v),(w,l,u,v),(l,w,u,v))):
            if c == 2:
                continue
            f, n = Repere(q,x,y,0,c*pi/2), baies if c == 0 else max(2,round(a/.7))
            for i in range(n):
                x = ((i+.5)/n-.5)*(a-.12)
                arch(f,x,-b/2-.012,.24,.4*a/n+.1,h-.62,.2*a/n+.05,'Pierre blanche',8)
                arch(f,x,-b/2-.022,.28,.4*a/n,h-.7,.2*a/n,'Verrière du musée' if i%3 else 'Vitre claire',8)
                f.block(x,-b/2-.026,.28+.4*(h-.7),.4*a/n,.01,.02,'f3ecdf')
            for i in range(n+1):
                f.block((i/n-.5)*(a-.12),-b/2-.01,(h-.28)/2+.1,.1,.06,h-.5,'Pierre blanche')
            f.block(0,-b/2,h+.3,a-.08,.06,.04,'Pierre blanche')
            for i in range(int(a/.13)):
                f.vertical(-a/2+.07+.13*i,-b/2,h+.07,h+.29,.03,'Pierre blanche',.02,n=5)
            for i in range(c > 0,n+(c == 0)):
                f.block((i/n-.5)*(a-.06),-b/2,h+.192,.1,.1,.27,'Pierre blanche')
    def lanterneau(u, v, w, l, z, r):
        """A long skylight."""
        a, b, m = w/2, l/2, max(.03,w/2-.5*l)
        vs = [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z),(u-m,v,z+r),(u+m,v,z+r)]
        q.add(vs,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Verrière du musée')
        for i in range(round(w/.28)):
            x = u-a+w*(i+.5)/round(w/.28)
            t = min(1.,(a-abs(x-u))/(a-m))
            q.tube((x,v-b,z+.01),(x,v-b*(1-t),z+r*t+.01),.01,'Pierre blanche',n=4)
    corps(-3.9,-1.7,.4,4.,1.42,4)
    corps(1.7,3.9,.4,4.,1.42,4)
    corps(-1.8,1.8,0.,4.3,1.85,3)
    for s in (-1,1):
        corps(*sorted((s*3.8,s*4.8)),.1,4.2,1.62,1)
        q.add([(s*4.3+a*.46,2.15+b*1.95,z) for z,k in ((1.68,1.),(2.02,.55)) for a,b in ((-k,-k),(k,-k),(k,k),(-k,k))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Ardoise bleue')
        lanterneau(s*2.75,2.2,1.6,2.8,1.5,.3)
    lanterneau(0.,2.15,2.7,3.2,1.94,.55)
    # The portico
    for u in (-1.35,-1.1,-.42,.42,1.1,1.35):
        lathe(q,u,-.42,[(.16,.09),(.2,.075),(1.12,.062),(1.18,.09),(1.22,.09)],'Pierre blanche',10)
    q.block(0,-.24,.08,3.1,.6,.16,'Pierre bleue claire')
    for i in range(3):
        q.block(0,-.66-.12*i,.06-.02*i,3.1,.14,.1-.03*i,'Pierre bleue claire')
    q.block(0,-.28,1.3,3.1,.5,.16,'Pierre de taille')
    q.block(0,-.28,1.4,3.24,.6,.05,'Pierre blanche')
    for i in range(22):
        q.vertical(-1.5+.143*i,-.52,1.42,1.6,.028,'Pierre blanche',.02,n=5)
    q.block(0,-.52,1.62,3.12,.06,.04,'Pierre blanche')
    polygon(q,[(-.62,1.96),(.62,1.96),(.5,2.12),(0.,2.34),(-.5,2.12)],-.06,.12,'Pierre blanche')
    lathe(q,0.,-.04,[(2.3,.05),(2.38,.09),(2.5,.06),(2.6,.02)],'Bronze',7)
    # The hall of 2016
    a0, a1, v0, v1 = -6.7,-1.95,-2.9,-.35
    q.block((a0+a1)/2,(v0+v1)/2,.05,a1-a0+.3,v1-v0+.3,.1,'Béton blanc')
    q.block((a0+a1)/2,(v0+v1)/2,1.04,a1-a0+.36,v1-v0+.36,.07,'Béton blanc')
    q.block((a0+a1)/2,(v0+v1)/2,1.085,a1-a0+.1,v1-v0+.1,.03,'Gravillon')
    q.block((a0+a1)/2,(v0+v1)/2+.1,.55,a1-a0-.5,v1-v0-.5,.9,'Verrière du musée')
    for i in range(12):
        u = a0+.12+(a1-a0-.24)*i/11
        lathe(q,u,v0+.08,[(.1,.05),(.4,.022),(.78,.026),(1.,.085)],'Béton blanc',7)
        q.block(u,v0+.34,.55,.02,.02,.9,'Acier pâle')
    for i in range(7):
        lathe(q,a0+.08,v0+.45+.33*i,[(.1,.05),(.4,.022),(.78,.026),(1.,.085)],'Béton blanc',7)


p = city_parts()
MUSEE = -5.4, -42.6, .0, -.1
musee(Repere(p,*MUSEE))
p.draw('Musée de la Boverie',0,0,0)
plots.reserve(-5.6,-41.,10.4,5.6,-.1,fixed=True)
plots.reserve(-9.6,-44.4,5.4,3.4,-.1,fixed=True)


def tour_cybernetique(q, h=4.9):
    """Nicolas Schöffer's tower of 1961: a frame of steel with turning blades and mirrors."""
    r = Random(1961)
    pieds = [(-.3,-.24),(.3,-.24),(.3,.24),(-.3,.24)]
    for (a,b),k in zip(pieds,(1.,.9,.97,.84)):
        q.vertical(a,b,0.,h*k,.03,'Acier',.024,n=4)
    z = .7
    while z < .84*h:
        for (a,b),(c,e) in zip(pieds,pieds[1:]+pieds[:1]):
            q.tube((a,b,z),(c,e,z),.02,'Acier',n=4)
        a, b, t = r.uniform(-.2,.2), r.uniform(-.16,.16), r.uniform(0.,pi)
        w, g = r.uniform(.26,.46), r.uniform(.14,.3)
        for s in (1,-1):
            v = [(a+w*cos(t)*i,b+w*sin(t)*i,z+.18+g*j*.5+.05*i) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            q.face(v[::s],'Miroir' if r.random() < .7 else 'e8ecec')
        if r.random() < .5:
            q.tube((a,b,z),(a+.75*cos(t+1.),b+.4*sin(t+1.),z+.1),.013,'Acier',n=4)
            lathe(q,a+.75*cos(t+1.),b+.4*sin(t+1.),[(z+.0,.02),(z+.05,.13),(z+.1,.02)],'Miroir',10)
        z += .36
    q.block(0,0,.05,1.3,1.1,.1,'Pierre bleue claire')


p = city_parts()
tour_cybernetique(Repere(p,13.6,-41.2,0.,.35))
p.draw('Tour cybernétique',0,0,0)
plots.reserve(13.6,-41.2,1.6,1.6,0.,fixed=True)
ALLEES = [Ligne(v) for v in ([(-13.4,-47.6),(-9.5,-48.3),(-4.6,-48.2),(0.2,-46.9),(3.8,-44.2),(8.4,-42.4),(14.,-43.4),(22.,-46.6),(31.,-50.)],
                             [(12.4,-36.7),(12.,-38.6),(8.4,-42.4)], [(-11.6,-34.2),(-6.,-32.4),(-1.,-32.1),(5.,-33.),(11.,-34.4),(20.,-37.6),(31.,-42.)],
                             [(-4.9,-48.2),(-4.9,-52.),(-3.,-58.),(-2.,-70.)], [(8.4,-42.4),(7.6,-47.),(8.4,-52.),(11.,-60.)], [(-11.6,-34.2),(-13.,-38.),(-13.4,-47.6),(-13.,-58.)])]
p = city_parts()
herbe = lambda x,d: .05*sin(.4*x+.3)*sin(.33*d)
for i,v in enumerate(ALLEES):
    w = .5 if i in (0,2) else .38
    ruban(p,v,0.,v.long,[(-w,.012+.003*i),(w,.012+.003*i)],'Gravillon',herbe)
    for k in range(round(v.long/1.2)):
        x, d, _ = v.at(1.2*k+.6)
        plots.reserve(x,d,2*w+.1,2*w+.1,0.,fixed=True)
q = Repere(p,*MUSEE[:2],0.,MUSEE[3])
q.block(0,-3.05,0.,4.8,4.7,.09,'Gravillon')
# The pond in front of the palace
ETANG = [(4.4+2.7*cos(a)*(1.+.12*sin(3*a)),-48.6+1.35*sin(a)*(1.+.16*cos(2*a))) for a in (tau*i/36 for i in range(36))]
for i,((a,b),(c,e)) in enumerate(zip(ETANG,ETANG[1:]+ETANG[:1])):
    f = Repere(p,(a+c)/2,(b+e)/2,.004*(i%2),atan2(e-b,c-a))
    f.block(0,0,.03,hypot(c-a,e-b)*1.06,.14,.14,'Pierre bleue claire')
p.draw('Allées de la Boverie',0,0,0)
mesh('Étang',[xyz(x,d,.045) for x,d in ETANG],[tuple(range(36))],'Fjord')
plots.reserve(4.4,-48.6,6.2,3.6,0.,fixed=True)


group('16  •  Cointe')
VERTS = '6f8b4f'
terrain('Castle hill',[ici(u,4.38) for u in (17.,13.,9.,4.,-1.,-6.,-11.)]+[(gauche(d)+3.1,d) for d in (6.,9.,13.,17.,21.,25.,29.,33.)]+[(-4.,34.),(3.,34.),(10.,34.),(17.,32.),(17.5,20.),(17.,12.)],
        .85,lambda x,d: sol(x,d)-.02-.07*doux((x-10.5)/1.5),loin(VERTS))


def crete(x, bas=12., haut=33.):
    """The place on the hill at x that stands highest in the picture."""
    return min((lens.see(x,bas+.2*i,sol(x,bas+.2*i))[1],bas+.2*i) for i in range(int((haut-bas)/.2)))[1]


def memorial(h):
    """The tower of the Allies: a tall square shaft of pale stone with narrow windows between its ribs."""
    b, m, t = city_parts(), 'Pierre du mémorial', .083*h
    for z0,z1,w in ((0.,.05,3.4),(.05,.1,2.7),(.1,.15,2.2)):
        b.block(0,0,(z0+z1)*h/2,2*w*t,2*w*t,(z1-z0)*h,'Pierre bleue claire' if z0 else 'Pierre de taille')
    rings(b,[[(x*k*t,y*k*t,z*h) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((.15,1.06),(.2,1.),(.8,.9),(.8,.98),(.825,.98),(.825,.82),(.9,.78),(.9,.86),(.915,.86),(.915,.62),(.965,.58),(.965,.66),(.978,.66),(1.,.1))],m)
    for i in range(4):
        f = Repere(b,0,0,0,i*pi/2)
        for u in (-.62,0.,.62):
            k = .95
            f.face([((u-.13)*t,-1.*t-.004,.24*h),((u+.13)*t,-1.*t-.004,.24*h),((u+.12)*t*.92,-.905*t-.004,.77*h),((u-.12)*t*.92,-.905*t-.004,.77*h)],'5b6670')
        for u in (-.92,-.31,.31,.92):
            f.tube((u*t,-1.01*t,.2*h),(u*t*.9,-.91*t,.8*h),.055*t,'Pierre blanche',n=4)
        for u in (-.45,.45):
            panneau(f,u*t,-.82*t,.835*h,.34*t,.055*h,'honey')
        arch(f,0.,-1.05*t,.15*h,.5*t,.045*h,.02*h,'3d4247',6)
    return b


def basilique(h):
    """The church of the Sacred Heart: pale walls, a high drum and a copper dome among smaller ones."""
    b, w = city_parts(), .36*h
    mur = 'Pierre de taille'
    for x,y,a,c,z in ((0,0,1.9,1.5,.36),(0,-.2,1.05,1.85,.42),(0,0,1.32,1.32,.46)):
        b.block(x*w,y*w,z*h/2-.1*h,a*w,c*w,z*h+.2*h,mur)
        b.block(x*w,y*w,z*h,a*w+.05*w,c*w+.05*w,.014*h,'Pierre blanche')
    for i in range(3):
        f = Repere(b,0,-.2*w,0,(0,pi/2,-pi/2)[i])
        y = (-.925,-.525,-.525)[i]*w
        for u in (-.3,0.,.3):
            arch(f,u*w,y-.006,.09*h if u else .02*h,.16*w,.22*h if u else .27*h,.05*h,'Vitre claire',6)
    lathe(b,0,0,[(.45*h,.62*w),(.47*h,.6*w),(.62*h,.6*w),(.63*h,.66*w),(.645*h,.66*w)],mur,20)
    for i in range(12):
        a = tau*(i+.5)/12
        f = Repere(b,.602*w*cos(a),.602*w*sin(a),0,a+pi/2)
        arch(f,0.,-.004,.5*h,.15*w,.1*h,.04*h,'Vitre claire',5)
    lathe(b,0,0,[(.645*h+.27*h*sin(t),.62*w*cos(t)+.02*w) for t in [pi/2*k/9 for k in range(9)]]+[(.92*h,.07*w)],'Cuivre vert',24)
    for i in range(12):
        a = tau*i/12
        for k in range(6):
            p, q = ((.65*w*cos(t),.647*h+.272*h*sin(t)) for t in (pi/2*k/6.4,pi/2*(k+1)/6.4))
            b.tube((p[0]*cos(a),p[0]*sin(a),p[1]),(q[0]*cos(a),q[0]*sin(a),q[1]),.012*w,'8fcab9',n=4)
    lathe(b,0,0,[(.91*h,.09*w),(.965*h,.08*w),(.985*h,.02*w),(1.05*h,.008*w)],'Pierre blanche',8)
    for x,y in ((-.72,-.55),(.72,-.55),(-.72,.55),(.72,.55)):
        lathe(b,x*w,y*w,[(.3*h,.2*w),(.47*h,.2*w),(.48*h,.23*w)],mur,10)
        lathe(b,x*w,y*w,[(.48*h+.09*h*sin(t),.21*w*cos(t)) for t in [pi/2*k/5 for k in range(6)]],'Cuivre vert',12)
    return b


def observatoire():
    """The observatory of the university, brick with white domes."""
    b = city_parts()
    for x,y,w,l,h in ((0,0,1.5,.6,.42),(-.62,0,.42,.7,.62),(.62,0,.42,.7,.62)):
        b.block(x,y,h/2-.1,w,l,h+.2,'Brique orangée')
        b.block(x,y,h+.02,w+.05,l+.05,.05,'Pierre blanche')
        for i in range(max(1,round(w/.24))):
            panneau(b,x+((i+.5)/max(1,round(w/.24))-.5)*w,y-l/2-.008,.12,.1,.2,'smoke' if i%2 else 'honey')
    for x,r,z in ((-.62,.25,.64),(.62,.2,.64)):
        lathe(b,x,0,[(z,r),(z+.1,r)]+[(z+.1+r*sin(t),r*cos(t)) for t in [pi/2*k/6 for k in range(1,7)]],'e9ece9',14)
    return b


def sur_la_colline(parts, u, d, turn, name, flou=None, enfonce=.05):
    """Stand something on the hill at u in the picture, faded like the town at that depth."""
    x = lens.x+u/lens.scale(d,sol(0.,d))
    z = min(sol(x+a,d+b) for a in (-.4,.4) for b in (-.4,.4))-enfonce
    town.reserve(x,d,1.6,1.6)
    bd.put(parts,name,x,d,z,turn,haze=town.air(d)*.6 if flou is None else flou,sky=town.sky)
    plots.reserve(x,d,1.8,1.8,turn,fixed=True)
    return x, d, z


# The memorial stands to the left of the church, as it does seen from the park
MEMO = sur_la_colline(memorial(3.9),-7.6,29.4,-.5,'Tour du mémorial interallié')
SACRE = sur_la_colline(basilique(2.55),-5.05,27.6,-.35,'Basilique du Sacré-Cœur')
OBS = sur_la_colline(observatoire(),.9,26.,.1,'Observatoire de Cointe')
en_ville = dict(haut=sol,soin=1,formes=('pente','pente','mansarde','pignon'))
for i,(v,u0,u1,n) in enumerate(((5.9,5.6,13.,(3,3,2)),(8.4,3.4,13.4,(3,3,2)),(11.2,2.2,13.8,(2,3,3)),(14.2,1.6,13.8,(2,3,2)),(17.4,2.6,13.4,(2,2,3)),(20.8,3.2,12.4,(2,2,3)))):
    k = town.size(v+3.)
    rangee(f'Rue de Cointe {i}',600+i,[ici(u,v+.25*sin(.6*u)) for u in [u0+(u1-u0)*j/6 for j in range(7)]],n=n,k=ECH*k*.92,w=(.68*k,.95*k),l=(1.05*k,1.25*k),trous=.16,voile=town.air(v+4.),**en_ville)
p = city_parts()
for u,d,n,m in ((-2.9,25.4,4,'Enduit blanc'),(-1.3,24.6,3,'Brique orangée'),(2.8,24.8,4,'Enduit crème'),(-6.3,24.6,2,'Enduit blanc'),(-4.2,22.8,2,'Brique rouge'),(-2.2,21.6,2,'Enduit blanc'),(.3,22.4,2,'Brique orangée')):
    x = lens.x+u/lens.scale(d,sol(0.,d))
    if plots.fits(x,d,1.1,.9):
        maison(p,x,d,sol(x,d)-.03,1.25,1.3,.62*n,n,m,tirage.choice(ardoises+tuiles),tirage.uniform(-.3,.3),'mansarde' if n > 2 else 'pente',k=ECH*town.size(d),soin=1,lucarnes=1)
        plots.reserve(x,d,1.1,.9,0.,fixed=True)
        town.reserve(x,d,1.,.9)
bd.veil(p,town.air(24.),0.,town.sky).draw('Villas de Cointe',0,0,0)


def colline(x, d):
    """The wooded hill between the station and the river, which carries trees and houses of its own."""
    return x > gauche(d) and d < 33.5 and x < 12.9-.09*(d-10.) and recul(x,d) > 4.3


def bord(t):
    """An edge of the station roof in the picture, as two lists of u and top."""
    return list(zip(*(lens.see(*ici(u,v),z) for u,v,z in (coque(s/20,t) for s in range(-20,21)))))


AVANT, ARRIERE = bord(-1.), bord(1.)


def cache(x, d, z):
    """Does the roof of the station hide this place?"""
    u, f = lens.see(x,d,z)
    return ARRIERE[0][0] < u < ARRIERE[0][-1] and np.interp(u,*ARRIERE)+.012 < f < np.interp(u,*AVANT)+.004


r = Random(1905)
for _ in range(3600):
    # Woods on the steep flank above the river and around the monuments
    x, d = r.uniform(-14.,12.9), r.uniform(8.6,33.)
    if not colline(x,d) or x < gauche(d)+1.2:
        continue
    k = town.size(d)*r.uniform(.25,.37)
    if r.random() < (.95 if x < 1.5 or x > 9.5 else .3) and plots.fits(x,d,1.3*k,1.3*k) and not cache(x,d,sol(x,d)+2.1*k):
        plots.reserve(x,d,1.3*k,1.3*k)
        town.tree(x,d,k)


group('17  •  La ville, Sclessin et Ougrée')
def ville(x, d):
    """Where the kit may build: behind the tracks and away from the river and the hill."""
    if recul(x,d) < 7.4 or colline(x,d):
        return False
    return x > gauche(min(d,58.))+2.2*town.size(d) or x < droite(min(d,63.))-1.2*town.size(d) or d > 65.


def quartier(x, d):
    """Works along the river, brick terraces everywhere else, woods and villas on the slopes."""
    t = (sin(12.9*x+78.2*d)*43758.5)%1.
    if x < droite(min(d,63.)):
        return 'copse' if x < -31. or t < .3 and d > 30. else 'industry' if d > 44. and t < .75 else 'quarter' if t < .8 else 'villas'
    if d > 78.:
        return 'copse' if t < .35 else 'villas' if t < .7 else 'quarter'
    if x < 9. and d > 40.:
        return 'industry' if t < .5 else 'quarter'
    return 'quarter' if t < .62 else 'old' if t < .8 else 'villas' if t < .9 else 'park'


def pointe(x, d, top):
    """Height that something at (x, d) needs to reach top in the picture."""
    return lens.at(0.,top,d)[1]-town.ground(x,d)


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


for u,t,t1,vapeur in ((-15.,.4335,.392,2.6),(-16.6,.4325,.396,0.),(-18.4,.4315,.394,0.),(-12.9,.4275,.4,0.)):
    x, d = town.spot(u,t)
    town.put(bd.chimney(pointe(x,d,t1),steam=vapeur),x,d,0.)
x, d = town.spot(-17.4,.435)
town.put(haut_fourneau(pointe(x,d,.4)),x,d,.15,name="Haut fourneau d'Ougrée")
for u,t,w,l in ((-19.4,.4365,7.,2.4),(-15.7,.4355,5.,2.)):
    x, d = town.spot(u,t)
    town.put(bd.hall(l,w,1.,naves=3,wall='a8a29a',roof='76848b'),x,d,1.5)
x, d = town.spot(-11.2,.4395)
town.put(bd.stadium(3.4,2.7,.9,roof='c9403a',tone='e4e0d8'),x,d,.35,name='Stade de Sclessin')
for u,t,h,nom,tour in ((17.2,.4385,3.4,'Saint-Gilles',.25),(12.1,.4545,2.6,'Sainte-Marie-des-Anges',-.1),(22.4,.446,2.8,'Saint-Jacques',.3)):
    x, d = town.spot(u,t)
    town.put(bd.church(h,1,wall='b98a63' if h < 3 else 'c9beab',roof='5d6672',cap='5d6672'),x,d,tour,flood=.3,name=nom)
VB0, VB1 = (gauche(16.)+1.2,16.2), (droite(15.)-1.2,14.6)
vb = bd.bridge(hypot(VB0[0]-VB1[0],VB0[1]-VB1[1]),.62,'beam',tone='cfcac0',deck=.62)
bd.put(vb,'Pont du Val-Benoît',(VB0[0]+VB1[0])/2,(VB0[1]+VB1[1])/2,niveau(15.4),atan2(VB0[1]-VB1[1],VB0[0]-VB1[0]),haze=town.air(15.),sky=town.sky)
town.avenue([(8.4,36.),(15.,31.),(27.,34.),(44.,42.)],.95)
p = city_parts()
i, n = sur(8.), sur(40.)
ruban(p,RIVE,i,n,[(1.3,.05),(2.3,.05)],loin('6f6d73'),sol)
p.draw('Quai Banning',0,0,0)
for k in range(46):
    s = i+(n-i)*(k+.5)/46
    for o in (.95,2.75):
        x, d, _ = RIVE.at(s,o)
        town.tree(x,d,town.size(d)*hasard.uniform(.24,.36))
a, b = (ANGLEUR.pres(droite(d),d)[0] for d in (9.,56.))
for k in range(64):
    x, d, _ = ANGLEUR.at(a+(b-a)*(k+hasard.random())/64,-hasard.choice((.75,.95,1.9)))
    town.tree(x,d,town.size(d)*hasard.uniform(.26,.42))
town.fill(quartier,where=ville,fit=True,drape=True,lamps=2,
          walls=('b0614a','9a5341','c98a63','e6d8bd','a8543f','d8c8a4','8f5445','cfc9bd'),roofs=('5d6672','4f5863','8a4f40','6b7584','a35a43','565d68'),
          floors=(3,3,4,2),slabs=(5,6,8),leafy=.9,lit=.34,trees=('4d6638','6b8245','3c5736','7f8f4d'))
town.stats()
bd.hills('Kinkempois et Sart-Tilman',[(-34.,3.6),(-27.,3.3),(-22.5,2.9),(-18.6,2.2),(-14.6,1.15),(-11.4,.5),(-7.,.35),(0.,.3),(34.,.3)],122.,.4235,haze=.2,seed=5,detail=.55,lights=16)
terre = dict(rock=('5b535c','3d3843'),cover=('47593a','70824a'),rugged=.42,snow=None,soft=False)
bd.mountains('Terrils du Piron et du Gosson',[(-34.,0.),(6.4,.1),(7.8,.5),(9.2,1.6),(10.1,2.15),(10.9,2.05),(12.1,1.1),(13.1,.95),(14.3,1.7),(15.,1.75),(16.4,.95),(18.2,.4),(34.,.3)],
             128.,.4225,haze=.24,treeline=.64,canopy=.04,seed=9,detail=.65,**terre)
bd.hills('Condroz et Hesbaye',[(-34.,1.6),(-24.,1.45),(-14.,1.3),(-9.,1.1),(-2.,.95),(5.,1.05),(12.,.9),(19.,1.1),(27.,1.),(34.,1.2)],188.,.4205,haze=.46,seed=14,detail=.6,lights=20)


group('18  •  Bateaux')
def fleuve(x, t=.5):
    """The river at x: depth t of the way from the park to the town, and the bearing downstream."""
    a, b = (min(((abs(p[0]-x),p[1]) for p in v.suite(0.,60.,0.,.25)))[1] for v in (BOVERIE,RIVE))
    c, e = (min(((abs(p[0]-x-1.),p[1]) for p in v.suite(0.,60.,0.,.25)))[1] for v in (BOVERIE,RIVE))
    return x, a+t*(b-a), atan2((c+t*(e-c))-(a+t*(b-a)),1.)


def peniche(q, L, coque, charge):
    """A river barge, deep in the water, with the wheelhouse aft."""
    b = .062*L
    plan = [(-.5,-.62),(-.485,-.92),(-.44,-1.),(.4,-1.),(.455,-.74),(.49,-.3),(.49,.3),(.455,.74),(.4,1.),(-.44,1.),(-.485,.92),(-.5,.62)]
    for z0,z1,k0,k1,m in ((-.12,.2,.95,1.,coque),(.2,.26,1.01,1.01,'e8e2d2')):
        rings(q,[[(u*L*k,v*b*k,h) for u,v in plan] for h,k in ((z0,k0),(z1,k1))],m)
    q.block(-.005*L,0,.29,.7*L,1.62*b,.08,'3d4247')
    if charge:
        for i in range(8):
            lathe(q,L*(-.3+.084*i),0,[(.32,1.3*b),(.32+.03*L,.02)],charge,9,.3*i,stretch=.56)
    else:
        for i in range(9):
            q.block(L*(-.305+.075*i),0,.36,.07*L,1.6*b,.06,'7d868b')
    q.block(-.425*L,0,.35,.105*L,1.5*b,.22,'efe9dc')
    q.block(-.41*L,0,.56,.055*L,1.16*b,.24,'efe9dc')
    q.block(-.41*L,0,.6,.058*L,1.18*b,.1,'Vitre claire')
    q.block(-.41*L,0,.7,.07*L,1.34*b,.03,coque)
    q.vertical(.43*L,0,.25,.66,.011,'Fer',n=4)
    voiture(q,-.33*L,0,pi/2,'8d3b34',.33)


def sillage(q, L, b=.08):
    """Two flat bow waves and a line of foam astern."""
    for s in (-1,1):
        for e,z in (([(.5,.1),(.46,.6),(-.35,2.6),(-.36,2.4)],.024),([(-.5,.35),(-.52,.62),(-1.15,1.05),(-1.12,.84)],.022)):
            v = [(u*L,s*w*b*L,z) for u,w in e]
            q.face(v if s > 0 else v[::-1],'Écume')
    q.face([(-.98*L,-.12*b*L,.02),(-.5*L,-.25*b*L,.02),(-.5*L,.25*b*L,.02),(-.86*L,.14*b*L,.02)],'Écume')


def navette(q, L=2.2):
    """The river shuttle: a low white hull under a long glazed roof."""
    plan = [(-.5,-.8),(-.44,-1.),(.3,-1.),(.44,-.6),(.5,0.),(.44,.6),(.3,1.),(-.44,1.),(-.5,.8)]
    for z0,z1,m in ((-.08,.12,'f1efe8'),(.12,.15,'c5302c'),(.15,.18,'f1efe8')):
        rings(q,[[(u*L,.15*L*v,z) for u,v in plan] for z in (z0,z1)],m)
    q.block(-.06*L,0,.29,.68*L,.25*L,.2,'Vitre claire')
    q.block(-.06*L,0,.41,.74*L,.28*L,.04,'f1efe8')
    for i in range(9):
        for s in (-1,1):
            q.block(L*(-.38+.08*i),s*.127*L,.29,.02,.01,.21,'f1efe8')
    q.vertical(-.46*L,0,.18,.46,.01,'Fer',n=4)


def huit(q, L=2.5, n=8):
    """A rowing eight with its cox."""
    plan = [(-.5,0.),(-.3,-.7),(0.,-1.),(.3,-.7),(.5,0.),(.3,.7),(0.,1.),(-.3,.7)]
    rings(q,[[(u*L*k,.05*v*k,z) for u,v in plan] for z,k in ((-.03,.9),(.05,1.))],'e8e0c8')
    for i in range(n+1):
        u = L*(.3-.075*i)
        q.vertical(u,0,.04,.17,.032,'c5302c' if i < n else 'f1efe8',.026,n=6)
        q.vertical(u,0,.17,.23,.022,'c1845a',n=5)
        if i < n:
            s = 1 if i%2 else -1
            q.tube((u+.05,s*.03,.1),(u+.13,s*.5,.0),.007,'f1efe8',n=4)


p = city_parts()
for x,t,L,teinte,charge,sens in ((-5.6,.6,7.2,'2f4b46','6b6056',pi),(17.6,.42,6.8,'6d2f2a','8a6a4c',0.)):
    x, d, h = fleuve(x,t)
    q = Repere(p,x,d,EAU,h+sens)
    peniche(q,L,teinte,charge)
    sillage(q,L)
for s,L,teinte in ((RIVE.pres(14.5,-20.2)[0],6.2,'33475c'),(RIVE.pres(-13.2,-4.6)[0],3.9,'5b3a2c')):
    x, d, h = RIVE.at(s,-.56)
    peniche(Repere(p,x,d,EAU,h),L,teinte,None)
d = 27.
peniche(q := Repere(p,(gauche(d)+droite(d))/2+.4,d,niveau(d),pi/2+.08,town.size(d)),5.4,'3d3a38','4a4440')
sillage(q,5.4)
x, d, h = fleuve(9.6,.62)
navette(q := Repere(p,x,d,EAU,h))
sillage(q,2.2,.1)
for x,d,h in ((-19.3,-25.5,1.35),(-1.8,-27.6,pi+.02)):
    huit(q := Repere(p,x,d,EAU,h))
    q.face([(-1.25,-.03,.012),(-1.25,.03,.012),(-2.2,.1,.012),(-2.2,-.1,.012)][::-1],'Écume')
# The rowing club of the park with its landing stage
q = Repere(p,-9.2,-34.9,0.,-.05)
q.block(0,0,.36,2.7,1.,.76,'Enduit blanc')
q.block(0,0,.77,2.86,1.2,.06,'Béton blanc')
q.block(.3,.1,.97,1.5,.7,.36,'Enduit blanc')
q.block(.3,.1,1.17,1.64,.84,.05,'c5302c')
for i in range(7):
    panneau(q,-1.14+.38*i,-.512,.16,.26,.36,'Vitre chaude' if i%2 else 'cool')
    q.vertical(-1.36+.453*i,-.56,.8,.96,.012,'Acier',n=4)
    q.vertical(-1.36+.453*i,.56,.8,.96,.012,'Acier',n=4)
for s in (-1,1):
    q.block(0,.56*s,.97,2.74,.02,.02,'Acier')
for i in range(3):
    panneau(q,-.2+.48*i,-.262,.86,.34,.22,'cool')
q.vertical(-1.2,.2,.8,1.75,.018,'Acier',n=5)
q.block(-2.4,4.3,EAU+.1,4.6,.7,.08,'Bois')
q.block(-1.4,3.35,-.34,.4,1.7,.05,'Bois')
for i in range(5):
    q.vertical(-4.4+i,4.68,-1.4,EAU+.34,.035,'Acier',n=5)
huit(Repere(q,-2.6,4.9,EAU,0.),2.3,0)
p.draw('Péniches et avirons',0,0,0)
plots.reserve(-9.2,-34.9,3.2,1.6,-.05,fixed=True)
tricolour('Drapeau du club',-10.38,-34.64,1.74,.44,['c5302c','f0c02f'],.15,vertical=True)


group('19  •  Circulation')
laques = ('d6d9da','2c333b','8d3b34','5f7384','c7c2b6','3e4a44','d6d9da','55585c','b9862f')
r = Random(6001)
p = city_parts()


def trafic(voie, s0, s1, u, part, pas, haut=plat, o=0.):
    """Cars in both lanes of a street, the traffic keeps to the right."""
    s = s0
    while s < s1:
        for k in (-1,1):
            if r.random() < part:
                x, d, h = voie.at(s+r.uniform(0.,.5*pas),o+u*k)
                if abs(x) < 30.:
                    voiture(p,x,d,h+(0. if k > 0 else pi),r.choice(laques),haut(x,d)+.04)
        s += pas


trafic(RIVE,8.,AMONT-1.,.24,.5,1.5,plat,2.15)
for v in LONGUES:
    trafic(Ligne([ici(9.8,v),ici(35.,v)],0),0.,25.,.2,.34,1.4)
for u in RUES:
    trafic(Ligne([ici(u,-4.),ici(u,au_quai(u)+.6)],0),0.,-4.6-au_quai(u),.17,.36,1.3)
trafic(OBSERVATOIRE,.4,OBSERVATOIRE.long-.4,.22,.6,1.1)
for u,v,a in ((-4.6,.26,0.),(-3.1,-.26,pi),(-.6,.26,0.),(1.2,-.26,pi),(2.4,.26,0.),(4.4,-.26,pi)):
    q = Repere(p,*MILIEU,0.,CAP_F)
    voiture(q,u,v,a,r.choice(laques),bombe(u)+.03)
q = Repere(p,*MILIEU,0.,CAP_F)
bus(q,-1.8,-.25,pi,z=bombe(-1.8)+.03)
x, d, h = RIVE.at(RIVE.pres(8.6,-18.6)[0],2.4)
bus(p,x,d,h,'e9e6dd',.04)
p.draw('Circulation',0,0,0)


group('20  •  Arbres et parterres')
crowns = Batch([foliage('Feuille '+h,h) for h in ('2f4b2d','3f6336','567f3c','739a43','95ae4e','4d7147','7ea158','a6b968','c5cb7c','375e3e','5a8241','526b45','6d8650','8b9c5c','a9b974','f3ecd9')])
twigs, fleurs, wood = city_parts(), city_parts(), Random(1666)
tilleul, platane, marronnier, saule = (1,2,3,4), (1,10,3,4), (9,1,10,2), (11,12,13,14)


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


def assise(x, d):
    """The ground under a tree."""
    if d < -29. and x > -16. and BOVERIE.pres(x,d)[1] < 0.:
        return herbe(x,d)
    return sol(x,d) if recul(x,d) > 4.4 else 0.


def arbre(x, d, h, spread=1., shade=tilleul, sprigs=16, n=8, leaf=.95, z=None, bougies=0):
    """A tree of height h. bougies adds the white candles of a chestnut."""
    z = assise(x,d) if z is None else z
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
    for j in range(bougies):
        a, t = wood.uniform(0.,tau), wood.uniform(.4,1.)
        w = spread*h*(.3*sin(pi*(.24+.7*t))+.1)
        c, k = xyz(x+w*cos(a),d+w*sin(a),z+h*(.41+.54*t)), .036*h
        for s in (0.,pi/2):
            e = xyz(.42*k*cos(s),.42*k*sin(s),0)
            crowns.face([c-e,c+e,c+up*1.5*k],15)
    span.finish()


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
        return True


# Old chestnuts and planes of the park. The view of the palace and of the river stays open
PARC = [(-13.2,-51.5,3.),(-14.,-45.6,2.5),(-14.1,-40.6,2.4),(-12.9,-36.4,2.2),(-10.6,-53.2,3.1),(-7.4,-55.4,3.),(-1.2,-54.6,3.1),(.9,-57.,3.3),(5.8,-54.4,2.8),(10.4,-55.2,3.3),(13.6,-52.2,3.2),
        (10.6,-48.4,2.9),(12.4,-45.6,2.6),(16.4,-48.8,3.),(18.8,-52.2,3.3),(21.6,-49.2,3.),(24.6,-51.6,3.2),(24.8,-46.6,2.8),(17.4,-42.4,2.5),(20.6,-43.6,2.6),(23.2,-41.4,2.4),(26.8,-43.6,2.6),
        (1.2,-41.4,2.5),(1.6,-37.6,2.3),(3.4,-39.6,2.4),(-.4,-35.2,1.9),(-3.8,-35.2,1.8),(5.4,-41.,2.3),(10.6,-39.6,2.2),(15.8,-38.7,2.2),(19.2,-39.8,2.2),(22.2,-38.8,2.2),(26.,-40.,2.3),(-12.4,-56.6,3.2),
        (15.4,-56.,3.3),(4.6,-58.4,3.2),(-4.,-60.,3.2),(-14.2,-58.6,3.2)]
for x,d,h in PARC:
    arbre(x,d,h*wood.uniform(.94,1.06),1.1,wood.choice((marronnier,marronnier,platane,tilleul)),24,9,bougies=wood.choice((0,34,34)))
    plots.reserve(x,d,1.4,1.4)
planter()
for _ in range(150):
    # Smaller trees and shrubs between them
    x, d = wood.uniform(-14.5,24.), wood.uniform(-56.,-32.)
    if BOVERIE.pres(x,d)[1] < -.9 and not (-12.5 < x < 1.6 and -53. < d < -44.) and not (-10. < x < 1. and d > -39.) and (d < -36.5 or wood.random() < .25):
        plante(x,d,wood.uniform(.7,1.5) if d < -36.5 else wood.uniform(.5,.9),1.1,shade=wood.choice((tilleul,saule,platane)),sprigs=9)
planter()
# The rows along the quay, on the esplanade and on the square
s = 3.
while s < AMONT-.6:
    x, d, _ = RIVE.at(s,1.28)
    if not (.6 < x < 3.4) and abs(s-S_PONT) > 1.6 and abs(x) < 29.:
        arbre(x,d,wood.uniform(.95,1.2),1.,platane if int(s)%5 else tilleul,12)
    s += 1.75
for i in range(6):
    for e in (-1,1):
        arbre(*ici(1.4*e+.05,-11.5-1.16*i),wood.uniform(.9,1.05),.95,tilleul,12,z=.1)
for u,v in ((8.35,-10.4),(8.4,-8.4),(8.4,-6.6),(8.4,-4.8),(3.1,-11.7),(3.3,-13.6),(3.3,-15.6),(3.2,-17.3),(-2.8,-10.9),(-7.9,-5.),(-8.,-7.2),(-9.2,-5.6),(-9.4,-10.6)):
    plante(*ici(u,v),wood.uniform(1.,1.35),.3,shade=wood.choice((platane,tilleul)),sprigs=14)
planter()
for _ in range(700):
    # Gardens behind the houses and the slope below the tracks
    u, v = wood.uniform(9.5,34.), wood.choice((wood.uniform(-9.8,-8.4),wood.uniform(-15.3,-14.1),wood.uniform(-20.8,-19.5),wood.uniform(-26.6,-25.1),wood.uniform(-4.1,-3.5)))
    x, d = ici(u,v)
    if abs(x) < lens.reach(d) and RIVE.pres(x,d)[1] > 3.2:
        plante(x,d,wood.uniform(.6,1.1),.42,shade=wood.choice((tilleul,platane,saule,marronnier)),sprigs=7,n=6)
for _ in range(240):
    # The slope behind the tracks
    u = wood.uniform(-11.6,34.)
    x, d = ici(u,wood.uniform(3.7,5.))
    if abs(x) < lens.reach(d) and not cache(x,d,1.):
        plante(x,d,wood.uniform(.5,1.),.44,shade=wood.choice((tilleul,saule,marronnier)),sprigs=7,n=6)
planter()
for _ in range(420):
    # Fétinne on the shore opposite, and the gardens at the end of the bridge
    x, d = wood.uniform(-27.,-22.9), wood.uniform(-42.,9.)
    if ANGLEUR.pres(x,d)[1] < -.7 and x > -lens.reach(d)-.4:
        plante(x,d,wood.uniform(1.3,2.3) if d < -13. else wood.uniform(.8,1.4),.95,shade=wood.choice((platane,tilleul,saule,marronnier)),sprigs=11,n=7)
planter()


def massif(x, d, w, l, teintes, count, z=0., turn=0.):
    """A bed of flowers."""
    c, s = cos(turn), sin(turn)
    for _ in range(count):
        a, b = wood.uniform(-w/2,w/2), wood.uniform(-l/2,l/2)
        u, v = x+c*a-s*b, d+s*a+c*b
        r, t = wood.uniform(.05,.09), wood.uniform(0.,tau)
        h = z+assise(u,v)
        for i in range(3):
            a = t+tau*i/3
            fleurs.face([(u,v,h+.03),(u+r*cos(a-.5),v+r*sin(a-.5),h+.08),(u+1.3*r*cos(a),v+1.3*r*sin(a),h+.16),(u+r*cos(a+.5),v+r*sin(a+.5),h+.08)],teintes[0] if i else wood.choice(teintes[1:]))


ROSES = ('4f7a3a','d8455a','f2b7c0','c9304a','f5e6dc'), ('4f7a3a','f0c02f','f6ead2','e8893a'), ('4f7a3a','f2ede0','d8455a','f2b7c0')
for i,(u,v) in enumerate(((-3.2,-1.9),(3.2,-1.9),(-3.2,-3.6),(3.2,-3.6),(3.2,-5.2),(-3.2,-5.2))):
    c, e = cos(MUSEE[3]), sin(MUSEE[3])
    if u > 0:
        massif(MUSEE[0]+c*u-e*v,MUSEE[1]+e*u+c*v,1.2,1.1,ROSES[i%3],120,0.,MUSEE[3])
for x,d,w,l,k in ((8.9,-46.,1.2,2.6,0),(2.2,-45.,2.4,.8,1),(-1.2,-50.6,3.,1.,2),(-7.6,-50.2,3.,1.,0),(13.2,-39.4,1.4,.9,1),(6.6,-37.6,1.6,.9,2)):
    massif(x,d,w,l,ROSES[k],150)
fleurs.draw('Terrace flowers • Boverie',0,0,0)


group('21  •  Passants et lumières')
r = Random(1603)
tenues = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


def le_long(voie, s0, s1, u, count, haut=lambda x,d: .08, large=.1):
    out = []
    for _ in range(count):
        x, d, _ = voie.at(r.uniform(s0,s1),u+r.uniform(-large,large))
        out.append((x,d,haut(x,d),r.choice((1,1,2,2,3))))
    return out


pas = [(*ici(r.uniform(GAUCHE+.5,DROITE-.5),v+r.uniform(-.14,.14)),DALLE+.036,r.choice((1,1,2,2,3))) for v in QUAIS for _ in range(18)]
pas += [(*ici(r.uniform(-6.6,7.2),r.uniform(-9.,-4.6)),.03,r.choice((1,1,2,2,3))) for _ in range(44)]
pas += [(*ici(r.uniform(-1.4,1.4),r.uniform(-6.,-4.2)),.03,r.choice((1,2,2))) for _ in range(14)]
pas += [(*ici(r.uniform(1.8,5.4),VT+.56+r.uniform(-.1,.1)),.09,r.choice((1,2))) for _ in range(8)]
pas += [(*ici(r.choice((-1,1))*r.uniform(.2,.7),r.uniform(-18.,-13.2)),.03,r.choice((1,2,2,3))) for _ in range(12)]
strollers('Voyageurs',7,pas,tenues,.21)
pas = le_long(RIVE,6.,AMONT-2.,.5,30,lambda x,d: BAS+.03,.25)+le_long(RIVE,6.,AMONT-2.,2.76,24)+le_long(RIVE,6.,AMONT-2.,1.5,16)
for u in RUES[:3]:
    pas += le_long(Ligne([ici(u,-4.2),ici(u,au_quai(u))],0),0.,12.,.46,6)
strollers('Liégeois',8,pas,tenues,.22)
pas = [(*traverse(s,r.uniform(-.2,.2),.01),r.choice((1,1,2))) for s in [r.uniform(1.,PASSERELLE.long-.5) for _ in range(20)]]
strollers('Sur la passerelle',9,pas,tenues,.22)
pas = [q for v in ALLEES[:5] for q in le_long(v,.5,v.long-.5,0.,round(.8*v.long),lambda x,d: herbe(x,d)+.02,.25) if q[1] > -56. and abs(q[0]) < 27.]
q = Repere(city_parts(),*MUSEE[:2],0.,MUSEE[3])
pas += [(*q.point(r.uniform(-2.2,2.2),r.uniform(-5.,-1.))[:2],.07,r.choice((1,2,2,3))) for _ in range(14)]
pas += [(x,d,herbe(x,d),r.choice((2,2,3))) for x,d in ((1.4,-49.6),(7.9,-49.4),(3.2,-51.2),(5.2,-46.6),(-9.,-50.4),(9.8,-44.),(18.2,-45.4))]
strollers('Promeneurs de la Boverie',10,pas,tenues,.26)
lueurs, p = [], city_parts()


def lampadaire(x, d, z=0., h=.8, k=0.):
    """A street lamp. k gives it a real light."""
    p.vertical(x,d,z,z+h-.08,.014,'Fer',.01,n=5)
    p.vertical(x,d,z,z+.09,.03,'Fer',n=5)
    p.vertical(x,d,z+h-.09,z+h-.01,.034,'Lanterne',.05,n=6)
    p.vertical(x,d,z+h-.01,z+h+.025,.06,'Fer',.015,n=6)
    if k:
        lueurs.append((x,d,z+h-.08,k))


def mat(u, v, h=1.5, k=0.):
    """A curved white mast on the square."""
    pts = [(*ici(u,v),0.),(*ici(u,v),.7*h),(*ici(u+.05,v),.88*h),(*ici(u+.2,v),h)]
    for a,b in zip(pts,pts[1:]):
        p.tube(a,b,.024,'Acier de la voûte',n=5)
    x, d = ici(u+.3,v)
    p.block(x,d,h,.26,.07,.03,'Lanterne')
    if k:
        lueurs.append((x,d,h-.06,k))


for i in range(20):
    s = 6.+2.7*i
    if s < AMONT-1.:
        x, d, _ = RIVE.at(s,1.5 if i%2 else 2.8)
        if abs(x) < 27. and not .4 < x < 3.6:
            lampadaire(x,d,.06,.85,.8 if abs(x) < 24. and i%2 == 0 else 0.)
for i in range(6):
    for e in (-1,1):
        u = -5.+2.*i
        q = Repere(city_parts(),*MILIEU,0.,CAP_F)
        lampadaire(*q.point(u,.8*e)[:2],bombe(u)+.05,.8,.8 if (i+(e > 0))%3 == 0 else 0.)
for u,v,k in ((-5.,-9.9,.0),(-2.4,-9.9,.9),(1.,-10.1,0.),(5.8,-9.9,.9),(-6.9,-5.2,.9),(6.9,-5.6,.9),(-2.2,-12.4,.0),(2.4,-12.4,.8),(-2.2,-15.4,.8),(2.4,-15.4,0.)):
    mat(u,v,1.45,k)
for u in RUES[:3]:
    for i,v in enumerate((-4.6,-8.4,-14.2,-19.2)):
        if v > au_quai(u):
            lampadaire(*ici(u+.44,v),.07,.8,.7 if i%2 == 0 else 0.)
for i,(x,d) in enumerate(((-9.4,-47.6),(-5.6,-47.5),(-.4,-46.6),(3.4,-43.6),(9.2,-43.2),(14.6,-44.2),(11.4,-37.8),(5.4,-33.7),(-1.4,-32.8),(-6.6,-33.1),(20.4,-45.2),(17.6,-36.2),(8.2,-49.6),(-12.6,-41.6))):
    lampadaire(x,d,herbe(x,d),1.05,1. if i%3 != 2 else 0.)
p.draw('Lampadaires',0,0,0)
for x,d,z,k in lueurs:
    lamp('Lampadaire • lumière',xyz(x,d,z),20.*k,.08,'ffc47c')
# The station glows from within
for u in (-5.2,-1.75,1.75,5.2):
    for v in (-1.86,1.):
        lamp('Gare • lumière sous la voûte',xyz(*ici(u,v),1.5 if abs(u) > 4 else 2.),38.,.5,'fff0d2')
for u in (-4.6,0.,4.6):
    lamp('Gare • projecteur du parvis',xyz(*ici(u,-6.6),1.1),20.,.4,'fff2da',xyz(*ici(u,-2.),2.4))
for u in (-3.4,3.8):
    lamp('Tour des Finances • projecteur',xyz(*ici(6.15+u*.8,-19.),.6),60.,.5,'dfeaff',xyz(*ici(6.15,-14.4),7.))
for (x,d,z),dx,h,k in ((MEMO,-1.4,2.6,46.),(MEMO,1.3,2.,30.),(SACRE,-1.3,1.6,34.),(SACRE,1.2,1.6,26.)):
    lamp('Cointe • projecteur',xyz(x+dx,d-1.9,z+.5),k,.3,'ffe0b0',xyz(x,d,z+h))
q = Repere(city_parts(),*MUSEE)
for u,v,h,k in ((-1.4,-2.2,1.,34.),(1.4,-2.2,1.,34.),(3.4,-1.8,.8,24.),(-4.2,-4.6,.5,26.)):
    a, b = q.point(u,v,.3), q.point(u,.4,h)
    lamp('Musée • projecteur',xyz(*a),k,.4,'ffd9a4',xyz(*b))
q = Repere(city_parts(),*MILIEU,0.,CAP_F)
lamp('Renommées • projecteur',xyz(*q.point(4.4,-1.8,.6)),30.,.3,'ffd9a0',xyz(*q.point(6.05,0.,2.2)))
for s in (7.,13.7,20.4):
    lamp('Passerelle • lumière',xyz(*traverse(s,0.,.7)),16.,.1,'fff0d2')
