"""Grenoble. The Bastille above the Isère with its cable car of round cabins, seen from the west over the market on the near bank.

The camera looks along a bearing of 80 degrees, a little north of east: x points to 170, d to 80. From left to right as on the map stand the
wooded flank of the Chartreuse, the fort (80 degrees), the footbridge of Saint-Laurent and behind it the Grand Pic de Belledonne (both 97),
the cathedral (101), the road bridge (103), the lower station of the cable car (106) and the Tour Perret (118). These bearings are drawn
about four times closer together than they are. The evening sun belongs in the west and stands on the left.

From the research notes: the bearings, the fort's 476 m above the sea, trains of four or five clear round cabins trimmed in red and silver on
fixed grips, the lower station on the quay beside the Jardin de Ville, the cables across the river, Belledonne with 2,977 m. From memory
and not checked: the plan of the walls and both stations, the shapes of the bridges, churches and the Tour Perret, the crest of Belledonne and
its snow, the colours of the tram. The ridge that climbs on behind the fort is lowered so that the fort stands against the sky. The river bends
round the foot of the spur more tightly than it does, and the near bank with its avenue, market, roof terraces and gardens is made up.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, cible = 12.5, 8.
pente = radians(pitch)
aim_camera(xyz(0.,-focus*cos(pente),cible+focus*sin(pente)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, saloon, strollers, tricolour, tyre_offset
from hillside import TreeSpan, color, foliage, key, moments

sort, lentille = Random(1934), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
for nom,ton,creux in (
        ('Crépi ocre','e6b566','c79244'), ('Crépi rose','ebb9a2','cf9580'), ('Crépi jaune','f3d684','d9b65c'), ('Crépi crème','f5e8c9','dcc79d'), ('Crépi abricot','eba679','cb835a'), ('Crépi blanc','f8f2e4','e0d6c3'),
        ('Crépi gris','d9d4c9','bbb4a7'), ('Crépi vert','cbd6b6','a9b893'), ('Crépi bleu','bdd0d6','9bb2ba'), ('Crépi brique','cf8063','ab6048'), ('Ciment','cfc6b6','ada393'), ('Cadre','f3ecdd','d9cfbd'),
        ('Soubassement','b7ae9f','938a7c'), ('Gravier','dccaa4','bfab81'), ('Asphalte','8f8d8d','777579'), ('Béton','d8d2c4','b5ae9f'), ('Bois','946d4b','6a4a31'), ('Terre','6b5540','4c3b2b'), ('Buis','4c713a','325229'),
        ('Souche','cdb9a2','a28d77'), ('Pierre claire','efe6d2','d3c6ab'), ('Bois gris','a49a8c','7d7468'), ('Écorce de platane','b9ab8f','84765c')):
    surface(nom,ton,.84,texture=(creux,(1.9,2.1,2.6),.01))
for nom,ton,creux in (('Pelouse','8bab52','65863c'), ('Talus','85a04f','5c7b3b')):
    surface(nom,ton,.93,texture=(creux,(1.5,1.5,1.5),.05))
city_paving(surface('Pavé','b7a892',.84,texture=('948672',(1.8,1.8,2.2),.01)),.56,.34,.35)
city_paving(surface('Dalles','dacfba',.82,texture=('c0b49e',(2.2,2.4,2.8),.01)),.7,.46,.35)
for nom,ton,creux in (('Tuile brune','a37f6c','775a50'), ('Tuile grise','9b948a','716a63'), ('Tuile rousse','b57a5c','86543f'), ('Tuile sombre','8b7a6f','62544d'), ('Ardoise','777a80','54565d')):
    city_pantiles(nom,ton,creux,rib=.12,course=.09)
city_bond(surface('Pierre du quai','c3b8a2',.86,texture=('9a8f7c',(2.2,2.4,2.8),.013)),True)
city_bond(surface('Quai mouillé','7f8272',.6,texture=('5e6257',(2.2,2.4,2.8),.013)),True)
for nom in ('Brique','Brique des tours'):
    city_bond(surface(nom,'c98d70',.82,texture=('a5664f',(2.6,2.8,3.1),.012)))
surface('Pierre des tours','efe6d2',.84,texture=('d3c6ab',(1.9,2.1,2.6),.01))
for nom,ton,rude,metal in (
        ('Zinc','9aa6ae',.42,.4), ('Zinc patiné','8c8b89',.5,.25), ('Fonte','33393c',.45,.35), ('Acier','b7c0c4',.36,.4), ('Acier vert','a9c9b6',.45,.1), ('Argent','d9dfe2',.28,.5), ('Rouge cabine','cf2f2b',.3,.1), ('Câble','474c50',.5,.3),
        ('Sombre','2c2b2f',.9,0.), ('Meurtrière','3b3738',.95,0.), ('Bronze','55644f',.4,.5), ('Or','edbc58',.3,.7), ('Laque blanche','fbfaf5',.32,.03), ('Laque rouge','c5362a',.38,.05),
        ('Laque bleue','2c62a8',.36,.05), ('Laque verte','2f6b52',.4,.05), ('Laque jaune','f2bf33',.4,.02), ('Tram argent','dfe3e4',.3,.2), ('Tram bleu','2f6fb3',.34,.08), ('Toile','fbf5e8',.75,0.),
        ('Toile rouge','cc4438',.72,0.), ('Toile jaune','f0c14b',.72,0.), ('Toile verte','55906c',.72,0.), ('Toile bleue','3f78b0',.72,0.), ('Toile orange','e58a3d',.72,0.), ('Peau','d9a27c',.7,0.), ('Gomme','26282b',.8,0.),
        ('Voie cyclable','c98a6b',.85,0.), ('Rail','8f959a',.35,.6), ('Bassin','7fb4b0',.12,0.)):
    surface(nom,ton,rude,metal)


def graphe(nom):
    return bd._Graph(material(nom))


def appareil(nom, ton, creux, b=.42, h=.17, joint='f1e8d6'):
    """Coursed limestone with wandering joints."""
    g = bd._Graph(surface(nom,ton,.88,texture=(creux,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    lieu = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    lieu = g.node('VectorMath',lieu,g.node('VectorMath',g.node('TexNoise',lieu,None,2.6,2.).outputs[1],(.05,.035,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    pierre = g.node('TexBrick',lieu,color('ffffff'),color('d2c6b2'),color('b3a897'),1.,.011,.5,-.1,b,h)
    mix = g.blend(.6,g.bs.inputs['Base Color'].links[0].from_socket,pierre.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',pierre.outputs[1],.4),mix,color(joint)))


def illuminer(nom, pied, haut, force):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = graphe(nom)
    ton = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    couche = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    feu = g.math('MULTIPLY',g.node('MapRange',z,pied,haut,1.25,.6).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',couche,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color('ffbd7c'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',feu,g.daily(dict(day=0.,evening=.03,dusk=.4*force,night=.55*force,dawn=.05))))


appareil('Calcaire','eadfc8','c6b99c')                 # the fort and its walls on the slope
appareil('Calcaire fort','eadfc8','c6b99c')
surface('Couvertine','f6efdf',.84,texture=('ddd2bb',(1.4,1.6,.9),.012))
illuminer('Calcaire fort',8.,10.6,1.05)
illuminer('Calcaire',0.,9.,.62)
illuminer('Brique des tours',.5,5.5,.5)
illuminer('Pierre des tours',1.,8.,.62)


def falaise(nom, clair, sombre, mousse, herbe):
    """Grey limestone on steep faces, turf and undergrowth on every ledge."""
    g = bd._Graph(surface(nom,clair,.93,texture=(sombre,(1.3,1.3,2.6),.1)))
    roc = g.bs.inputs['Base Color'].links[0].from_socket
    roc = g.blend(g.node('MapRange',g.noise(1.,3.,(.6,.6,7.)),.48,.62,0.,.65).outputs[0],roc,color(sombre,.72))       # beds that weather back
    roc = g.blend(g.node('MapRange',g.noise(1.,3.,(3.4,3.4,.5)),.58,.7,0.,.45).outputs[0],roc,color(mousse))          # and streaks below the springs
    raide = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    part = g.node('MapRange',g.math('MULTIPLY_ADD',g.noise(1.8,4.),.42,raide),.7,.88,0.,1.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(part,roc,g.blend(g.node('MapRange',g.noise(2.4,3.),.36,.64,0.,1.).outputs[0],color(mousse),color(herbe))))


falaise('Roche','c3beb2','837f79','4d6a37','7c9a4c')


def lumineux(nom, ton, verre=None, **force):
    """A surface that shines by itself, with a strength for each time of day. verre is its colour without the light."""
    mat = surface(nom,ton,.6 if verre is None else .2,0,None,1.)
    if verre:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(verre)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',force[m],f)


lumineux('Vitre allumée','ffb765','5b6a70',day=.03,evening=.3,dusk=.75,night=.85,dawn=.26)
lumineux('Vitrine','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
lumineux('Lanterne','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
lumineux('Verre clair','ffcf90','86a3ad',day=.0,evening=.09,dusk=.45,night=.6,dawn=.07)
lumineux('Bulle','ffd9a0','c5e0ea',day=.0,evening=.05,dusk=.35,night=.55,dawn=.05)
lumineux('Bulle basse','ffc98a','8fb4c4',day=.0,evening=.04,dusk=.25,night=.4,dawn=.04)
VITRES = ('cool','smoke','Vitre allumée','cool','smoke','cool','Vitre allumée','smoke','cool','smoke','Vitre allumée')
VETEMENTS = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
CHEVEUX = ('49342a','322a23','c9a279','dcc08a')
lampes = []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Cadre(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, dans, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.dans, self.at, self.k = dans, (x,d,z), k
        self.turn = turn+(dans.turn if isinstance(dans,Cadre) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def lieu(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.dans.lieu(*p) if isinstance(self.dans,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.dans.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def doux(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Ligne:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, points, pas=.4):
        way = np.array(bd._walk(points,pas))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.long = float(self.s[-1])

    def a(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def ecart(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, loin, cours = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            reste = r-t[:,:,None]*b
            dist = np.hypot(reste[:,:,0],reste[:,:,1])
            k, i = dist.argmin(1), np.arange(len(r))
            loin.append(dist[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            cours.append(self.s[k]+t[i,k]*l[k])
        loin, cours = np.concatenate(loin), np.concatenate(cours)
        return (float(loin[0]),float(cours[0])) if np.ndim(x) == 0 else (loin.reshape(np.shape(x)),cours.reshape(np.shape(x)))

    def pres(self, x, d):
        """How far along the line its point nearest to (x, d) lies."""
        return float(self.s[np.hypot(self.p[:,0]-x,self.p[:,1]-d).argmin()])

    def pas(self, s0=0., s1=None, l=.6):
        s1 = self.long if s1 is None else s1
        return [self.a(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/l)+1))]


def ruban(p, way, o0, o1, m, z, bord=0.):
    """A strip between two offsets to the left of a way, at height z or z(x, d). bord is the depth of its edges."""
    haut = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,Y,A) in zip(way,way[1:]):
        un, deux = ([(q,r,float(haut(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,Y+cos(A)*o))] for o in (o0,o1))
        p.face([un[0],un[1],deux[1],deux[0]],m)
        for (e,f),k in (((un[0],un[1]),1),((deux[0],deux[1]),-1)) if bord else ():
            p.face([(*e[:2],e[2]-bord),(*f[:2],f[2]-bord),f,e][::k],m)


def nappe(nom, ligne, s0, s1, profil, m, pas=.5, onde=0.):
    """A smooth sheet with a cross-section of (offset, height, material index) swept along a line."""
    n, ss = len(profil), np.linspace(s0,s1,round((s1-s0)/pas))
    vs = []
    for s in ss:
        for j,(o,z,_) in enumerate(profil):
            x, d, _ = ligne.a(float(s),o+(onde*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(nom,vs,fs,m,onde > 0,[profil[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


def relief(nom, xs, ds, haut, vaut, m, lisse=True):
    """A height field over a grid, only the cells that vaut allows."""
    X, Y = np.meshgrid(xs,ds,indexing='ij')
    milieu = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(vaut(milieu(X),milieu(Y)))
    n = X.shape[1]
    pris, retour = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[pris], Y.ravel()[pris]
    z = np.broadcast_to(haut(x,d),x.shape)
    return mesh(nom,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],retour.reshape(-1,4).tolist(),m,lisse)


def barre(p, points, b, h, m, bouts=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, rang = len(points), []
    for i,(x,d,z) in enumerate(points):
        (a,c,_), (e,f,_) = points[max(0,i-1)], points[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        rang.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(rang,rang[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if bouts:
        p.face([rang[0][j] for j in (0,3,2,1)],m)
        p.face(rang[-1],m)


def plat(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y, centred on u, from z up."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def cotes(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Cadre(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rect = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def croupe(q, w, l, h, rise, toit, over=.08, u=0., v=0., raide=1.):
    """A hipped roof over a body of w x l. raide below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-raide*b),.03) if w > l else (.03,max(.03,b-raide*a))
    rings(q,[rect(a+over,b+over,h-.05,u,v),rect(a+over,b+over,h,u,v),rect(e,f,h+rise,u,v)],toit)


def deux_pans(q, w, l, h, rise, toit, pignon=None, over=.07, turn=0., u=0., v=0., rive='Bois'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Cadre(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*(b+over),-k*over),(t*(a+over),t*(b+over),-k*over),(0,t*(b+over),rise),(0,-t*(b+over),rise)],toit)
        r.face([(t*(a+over),-t*(b+over),-k*over-.05),(0,-t*(b+over),rise-.05),(0,t*(b+over),rise-.05),(t*(a+over),t*(b+over),-k*over-.05)],rive)
        if pignon:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,rise)],pignon)
        for e in (-1,1):
            y = e*(b+over)
            f = [(t*(a+over),y,-k*over-.07),(0,y,rise-.07),(0,y,rise+.012),(t*(a+over),y,-k*over+.012)]
            r.face(f[::-1] if t*e < 0 else f,rive)


def croisee(f, u, y, z, w, h, cadre='Cadre', soin=1, verre=None, volet=None):
    """A window in the wall v = y. soin 2 adds a sill and sash bars, volet a pair of shutters."""
    plat(f,u,y-.012,z-.028,w+.056,h+.056,cadre)
    plat(f,u,y-.021,z,w,h,verre or sort.choice(VITRES))
    if volet:
        for s in (-1,1):
            plat(f,u+s*(.77*w+.02),y-.018,z-.01,.5*w,h+.02,volet)
    if soin > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,cadre)
        plat(f,u+.03*w,y-.029,z,.022,h,cadre)
        plat(f,u,y-.028,z+.6*h,w,.02,cadre)


def fil(q, points, r, m, n=6):
    for a,b in zip(points,points[1:]):
        q.tube(a,b,r,m,n=n)


# --- Plants -----------------------------------------------------------------------------------------------------------
vert, haut_ = Random(1888), xyz(0,0,1)-xyz(0,0,0)
feuilles = Batch([foliage('Feuille '+h,h) for h in ('2f4f2b','487233','679b3d','8ab04c','a9c75c','3d5e33','5d8040','7f9f50','9fb864','2a4629','3b6233','567f41','6b8f4a','37532f','f3e6ee','e58fa9')])
petales = Batch([foliage('Pétale '+h,h) for h in ('47743c','d6352b','f6c832','fcf4e8','ee7fa2','7d4ea6','f2843a','a8283a')])
branches = city_parts()
TILLEUL, PLATANE, SAPIN, CHENE, CHARME = (1,2,3,4), (5,6,7,8), (9,10,11,11), (0,1,2,3), (13,12,2,3)
ROUGE, JAUNE, BLANC, ROSE, LILAS, ORANGE, GRENAT = range(1,8)


def boule(c, r, h, ton, n):
    """One mass of a crown: a dented ball, dark below and light above, with n sprays of leaves on it."""
    turn = vert.uniform(0.,tau)
    cercles = [[c+xyz(r*w*k*cos(turn+t+i*tau/6),r*w*k*sin(turn+t+i*tau/6),h*(t+vert.uniform(-.1,.1))) for i in range(6) for k in (vert.uniform(.84,1.16),)] for t,w in ((-.55,.72),(.02,1.),(.58,.7))]
    bas, sommet = c-haut_*h*.92, c+haut_*h*1.02
    for i in range(6):
        j = (i+1)%6
        feuilles.face([bas,cercles[0][j],cercles[0][i]],ton[0])
        feuilles.face([cercles[0][i],cercles[0][j],cercles[1][j],cercles[1][i]],ton[vert.random() < .35])
        feuilles.face([cercles[1][i],cercles[1][j],cercles[2][j],cercles[2][i]],vert.choice(ton[1:3]))
        feuilles.face([cercles[2][i],cercles[2][j],sommet],vert.choice(ton[1:]))
    for i in range(n):
        a, t = i*2.399+turn, vert.uniform(-.55,.95)
        loin = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+haut_*h*t
        pied, bout = c+loin*.82, c+loin*vert.uniform(1.12,1.36)+haut_*h*.1
        v = xyz(-sin(a),cos(a),0)*r*vert.uniform(.16,.28)
        milieu = pied.lerp(bout,.5)+haut_*h*.08
        feuilles.face([pied,milieu+v,bout,milieu-v],vert.choice(ton[1:] if t > .05 else ton[:2]))


def arbre_du_bois(x, d, z, h, ton=CHENE, large=1., n=6, masses=4):
    """A tree of the woods, seen from afar."""
    span = TreeSpan(x,d,z,feuilles,branches)
    branches.tube((x,d,z-.15),(x,d,z+.4*h),.034*h,'Bark',.02*h,n=4)
    turn = vert.uniform(0,tau)
    for i,(aus,hoch,r) in enumerate(([(.17,.46,.23)]*3 if masses > 3 else [(.12,.45,.27)]*2)+[(.03,.72,.23)]):
        a = turn+i*tau/(3 if masses > 3 else 2)+vert.uniform(-.25,.25)
        aus, r = aus*h*large*vert.uniform(.85,1.15), r*h*large*vert.uniform(.88,1.14)
        boule(xyz(x+aus*cos(a),d+aus*sin(a),z+h*hoch*vert.uniform(.96,1.04)),r,1.08*r/large,ton,n)
    span.finish()


def sapin(x, d, z, h):
    """A spruce: four tiers of hanging boughs."""
    span = TreeSpan(x,d,z,feuilles,branches)
    branches.tube((x,d,z-.15),(x,d,z+.3*h),.028*h,'Bark',.02*h,n=4)
    turn = vert.uniform(0.,tau)
    for t,r,l in ((.16,.2,.36),(.36,.165,.32),(.55,.12,.27),(.74,.075,.27)):
        bout = xyz(x,d,z+h*(t+l))
        bord = [xyz(x+h*r*k*cos(turn+t*9+tau*i/10),d+h*r*k*sin(turn+t*9+tau*i/10),z+h*(t-(.035 if i%2 else -.02))) for i in range(10) for k in (1.1 if i%2 else .72,)]
        for i in range(10):
            feuilles.face([bord[i],bord[(i+1)%10],bout],vert.choice(SAPIN[:3] if i%2 else SAPIN[1:]))
        feuilles.face(bord[::-1],SAPIN[0])
    span.finish()


def touffe(p, r, h, ton, n, feuille=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+vert.uniform(-.4,.4), vert.uniform(-.85,1.)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+aus*r*sqrt(1-.8*u*u)+haut_*h*u
        b = p.lerp(e,1.08-feuille)
        m, t = b.lerp(e,.52)+haut_*.1*h*feuille, quer*r*feuille*vert.uniform(.2,.33)
        feuilles.face([b,m-t,e,m+t],vert.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(e,vert.uniform(.35,1.05))
            s = q+(aus*.3+quer*vert.choice((-.42,.42))+haut_*vert.uniform(-.3,.24))*r*feuille
            w = (s-q).cross(haut_).normalized()*r*feuille*vert.uniform(.1,.17)
            m = q.lerp(s,.6)+haut_*.05*r*feuille
            feuilles.face([q,m-w,s,m+w],vert.choice(ton[1:] if u > -.1 else ton[:2]))


def coeur(x, d, z, r, h, ton):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    cercles = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (vert.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(cercles,cercles[1:]):
        for i in range(9):
            feuilles.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],ton)
    feuilles.face(cercles[-1],ton)
    feuilles.face(cercles[0][::-1],ton)


def arbre(x, d, z, h, ton=TILLEUL, large=1., rameaux=34, n=10, feuille=.72, tronc=.3):
    """A broadleaf tree near the viewer."""
    span = TreeSpan(x,d,z,feuilles,branches)
    branches.tube((x,d,z-.12),(x,d,z+.44*h),.03*h,'Écorce de platane' if ton is PLATANE else 'Bark',.017*h,6)
    coeur(x,d,z+h*(tronc+.95)/2,.18*h*large,.225*h*(1.2-tronc)/.86,ton[0])
    for j in range(rameaux):
        t, a = (j+.5)/rameaux, 2.4*j+vert.uniform(-.2,.2)
        w = large*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(tronc+(.86-tronc)*t)
        if j%3 == 0:
            branches.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*vert.uniform(.16,.2)*(18/rameaux)**.36
        touffe(xyz(*c),k*large,k,ton,n,feuille)
    span.finish()


def buisson(x, d, z, r, ton=None, n=10):
    ton = ton or vert.choice((TILLEUL,CHENE,CHARME))
    span = TreeSpan(x,d,z,feuilles,branches)
    coeur(x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(n):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/n)
        touffe(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*vert.uniform(.7,1.)),.44*r,.38*r,ton,7,.86)
    span.finish()


def fleur(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = vert.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(petales.fs)//2%7))
    petales.face([q-s*1.1-haut_*.014,q-t*.8,q+s*1.1+haut_*.014,q+t*.8],0)      # tilted, so that neighbours never share a plane
    q = q+haut_*vert.uniform(.03,.06)
    petales.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+haut_*.02,q-s*.5+t*.62+haut_*.02],m)


def massif(x, d, z, r, tons=(ROUGE,JAUNE,BLANC), n=14):
    """A small bed or tub of flowers."""
    for j in range(n):
        a, w = 2.4*j, r*sqrt((j+.5)/n)
        fleur(x+w*cos(a),d+w*sin(a),z+vert.uniform(.02,.08),vert.choice(tons))


def bac(p, q, u, v, w, tons=(ROUGE,ROUGE,BLANC), turn=0., m='Bois', h=.16, l=.18, n=None, k=.075):
    """A long flower box in the frame q."""
    r = Cadre(q,u,v,0.,turn)
    r.block(0,0,h/2,w,l,h,m)
    for j in range(n or round(w*16)):
        x, d, z = r.lieu(((j+.5)/(n or round(w*16))-.5)*(w-.06),vert.uniform(-.32,.32)*l,h+vert.uniform(0.,.07))
        fleur(x,d,z,vert.choice(tons),k)


def planter(nom):
    """Hand over what has been planted so far."""
    if feuilles.fs:
        feuilles.flush('Crown clusters • '+nom)['breeze'] = .32
    if petales.fs:
        petales.flush('Terrace flowers • '+nom)['breeze'] = .2
    if branches.vs:
        branches.draw('Bark • '+nom,0,0,0)
        branches.__init__()


# --- Small things -----------------------------------------------------------------------------------------------------
def assis(q, u, v, z, m, h=.4):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Peau',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,sort.choice(CHEVEUX),.06*h,n=6)


def debout(q, u, v, z, m, h=.38, pas=.045):
    for s in (-1,1):
        q.tube((u+s*pas*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,sort.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Peau',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,sort.choice(CHEVEUX),.06*h,n=6)


def parasol(p, x, d, z, m, r=.5, h=.8, n=8, autre='Toile'):
    """A sunshade with panels in two colours."""
    p.tube((x,d,z),(x,d,z+h),.015,'Bois',n=4)
    bord = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.13) for i in range(n)]
    for i in range(n):
        t = m if i%2 else autre
        p.face([bord[i],bord[(i+1)%n],(x,d,z+h+.05)],t)
        p.face([bord[(i+1)%n],bord[i],(x,d,z+h+.035)],t)


def lanterne(p, x, d, z, h=1.1, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Fonte',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Fonte',n=5)
    lathe(p,x,d,[(z+h,.042),(z+h+.15,.075)],'Lanterne',6,pi/6)
    lathe(p,x,d,[(z+h+.15,.095),(z+h+.23,.012)],'Fonte',6,pi/6)
    if watt:
        lampes.append(((x,d,z+h-.08),watt))


def table(p, x, d, z, turn, convives=2, k=1.):
    q = Cadre(p,x,d,z,turn,k)
    q.vertical(0,0,0.,.2,.016,'Fonte',n=5)
    q.vertical(0,0,.2,.22,.17,'Laque blanche',n=9)
    n = 4 if convives > 2 else 2
    for i in range(n):
        a = tau*i/n
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Bois')
        if i < convives:
            assis(q,.27*cos(a),.27*sin(a),.16,sort.choice(VETEMENTS))


def banc(p, x, d, z, turn, gens=0, k=1.):
    q = Cadre(p,x,d,z,turn,k)
    for u in (-.26,.26):
        q.block(u,0,.07,.045,.19,.18,'Fonte')
    q.block(0,0,.17,.72,.2,.03,'Bois')
    q.block(0,.11,.29,.72,.03,.14,'Bois')
    for i in range(gens):
        assis(q,-.16+.3*i,-.01,.18,sort.choice(VETEMENTS))


def velo(p, x, d, z, a, m, cycliste=None, k=1.15):
    """A bicycle, with someone on it or on its stand."""
    q = Cadre(p,x,d,z,a,k)
    for u in (-.17,.17):
        fil(q,[(u+.115*cos(tau*i/9),0,.125+.115*sin(tau*i/9)) for i in range(10)],.012,'Gomme',3)
    for f,t in (((-.17,.125),(-.05,.27)),((-.05,.12),(-.05,.3)),((-.05,.12),(.12,.29)),((.17,.125),(.11,.33)),((-.05,.27),(.12,.29)),((-.17,.125),(-.05,.12))):
        q.tube((f[0],0,f[1]),(t[0],0,t[1]),.013,m,n=4)
    q.tube((.1,-.075,.34),(.1,.075,.34),.011,'Fonte',n=4)
    q.block(-.06,0,.31,.1,.05,.025,'Sombre')
    q.block(.17,0,.3,.1,.1,.07,m)
    if cycliste:
        q.tube((-.06,0,.32),(.0,0,.5),.052,cycliste,.06,6)
        q.vertical(.02,0,.5,.6,.032,'Peau',.036,n=6)
        q.vertical(.018,0,.575,.625,.042,sort.choice(CHEVEUX),.026,n=6)
        for s in (-1,1):
            q.tube((-.05,s*.03,.32),(.03,s*.035,.22),.026,'39506a',n=4)
            q.tube((.03,s*.035,.22),(-.04+s*.03,s*.035,.09),.02,'39506a',n=4)
            q.tube((.0,s*.05,.48),(.1,s*.065,.35),.016,cycliste,n=4)


# --- Houses -----------------------------------------------------------------------------------------------------------
CREPIS = ('Crépi crème','Crépi ocre','Crépi rose','Crépi gris','Crépi jaune','Crépi blanc','Crépi abricot','Crépi crème','Crépi vert','Ciment','Crépi bleu')
TUILES = ('Tuile brune','Tuile grise','Tuile brune','Tuile sombre','Tuile brune','Tuile grise','Tuile rousse','Tuile sombre')
VOLETS = ('5f7f8c','7d8f7a','8a5a45','c9c3b3','4f6b5a','9a6b4f','6d7f95','a8604c')
STORES = ('Toile rouge','Toile verte','Toile jaune','Toile bleue','Toile orange','Toile')
_rang = [0]


def souche(q, u, v, z0, z1, l=.3):
    """A broad chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,.15,l,z1-z0,'Souche')
    q.block(u,v,z1+.015,.2,l+.05,.03,'Soubassement')
    for i in (-1,1):
        q.vertical(u,v+i*.22*l,z1+.03,z1+.12,.032,'b5694a',.026,5)


def devanture(f, u, y, w, h, tissu=None):
    """A shop window under a fascia, with an awning."""
    plat(f,u,y-.012,.02,w,h,sort.choice(('5b4636','3f5a55','6a3a34','40506a','efe6d2')))
    for i in (-1,1):
        plat(f,u+i*.23*w,y-.02,.12,.4*w,.66*h,'Vitrine')
    if tissu:
        n, u0 = max(2,round(w/.16)), u-w/2
        for i in range(n):
            a, b, m = u0+w*i/n, u0+w*(i+1)/n, tissu if i%2 else 'Toile'
            f.face([(a,y-.36,.7*h),(b,y-.36,.7*h),(b,y-.02,.94*h),(a,y-.02,.94*h)],m)
            f.face([(a,y-.36,.61*h),(b,y-.36,.61*h),(b,y-.36,.7*h),(a,y-.36,.7*h)],m)
            f.face([(b,y-.35,.69*h),(a,y-.35,.69*h),(a,y-.02,.92*h),(b,y-.02,.92*h)],m)


def balcon(f, u, y, z, w, fleurs=False, q=None, k=1.):
    """A slab with an iron rail, and flowers on it."""
    f.block(u,y-.11*k,z-.02,w,.22*k,.04,'Pierre claire')
    for e in (0,1):
        f.block(u,y-.21*k,z+(.05,.24)[e]*k,w,.014,.014,'Fonte')
    n = max(3,round(w/(.085*k)))
    for i in range(n+1):
        f.block(u+(i/n-.5)*w,y-.21*k,z+.13*k,.011,.011,.24*k,'Fonte')
    for s in (-1,1):
        f.block(u+s*w/2,y-.11*k,z+.24*k,.012,.2*k,.012,'Fonte')
    if fleurs:
        r = Cadre(f,u,y-.26*k,z+.08*k)
        r.block(0,0,.05*k,.9*w,.1*k,.1*k,'9a5b3f')
        for j in range(round(w/(.06*k))):
            x, d, c = r.lieu(vert.uniform(-.43,.43)*w,vert.uniform(-.05,.05)*k,.1*k+vert.uniform(0.,.06)*k)
            fleur(x,d,c,vert.choice((ROUGE,ROUGE,ROSE,BLANC,GRENAT)),.062*k)


def maison(p, x, d, z, turn, w, l, n, crepi, toit=None, s=.42, soin=1, fronts=(0,), bas=0, boutique=.5, forme='croupe', volet=None, travee=.46, brise=0., fleuri=0., rail=0.):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bas is the first storey that can be seen."""
    _rang[0] += 1
    q = Cadre(p,x,d,z+.008*(_rang[0]%3),turn)       # no two neighbours share the plane of a cornice
    a, b, h = w/2, l/2, n*s+.06
    rings(q,[rect(a,b,-.5),rect(a,b,h)],crepi,caps=False)
    rings(q,[rect(a+.006,b+.006,-.5),rect(a+.006,b+.006,.13)],'Soubassement',caps=False)
    for f,long,aus,k in cotes(q,w,l):
        if k not in fronts:
            continue
        m = max(1 if k%2 else 2,round((long-.1)/travee))
        t, y = (long-.1)/m, -aus
        ouvre = k == 0 and bas == 0 and sort.random() < boutique
        for j in range(max(bas,1 if ouvre else 0),n):
            for i in range(m):
                u = (i-(m-1)/2)*t
                if j == 0 and k == 0 and i == m//2:
                    arch(f,u,y-.012,0.,.46*t,.74*s,.1,'Bois',6)
                    continue
                if k%2 and sort.random() < .3:
                    continue
                ww, hh = min(.42*t,.4*s), (.6 if j < n-1 or n < 4 else .46)*s
                croisee(f,u,y,(j+.2)*s,ww,hh,'Cadre',soin,None,volet if j and k == 0 else None)
                if rail and k == 0 and 0 < j < n-1 and sort.random() < rail:
                    balcon(f,u,y,(j+.16)*s,1.5*ww+.1,sort.random() < fleuri,k=s/.6)
                elif fleuri and k == 0 and j and sort.random() < fleuri:
                    r = Cadre(f,u,y-.07,(j+.2)*s-.02)
                    r.block(0,0,.03,1.15*ww,.1,.07,'9a5b3f')
                    for _ in range(round(ww*32)):
                        fx, fd, fz = r.lieu(vert.uniform(-.55,.55)*ww,vert.uniform(-.05,.05),.07+vert.uniform(0.,.05))
                        fleur(fx,fd,fz,vert.choice((ROUGE,ROUGE,ROSE,BLANC)),.05)
        if ouvre:
            e = max(1,round(w/.9))
            for i in range(e):
                devanture(f,((i+.5)/e-.5)*(w-.1),y,(w-.1)/e-.06,s,sort.choice(STORES) if sort.random() < .7 else None)
        plat(f,0,y-.008,s-.02,long,.035,'Cadre')
    rings(q,[rect(a+.01,b+.01,h-.1),rect(a+.055,b+.055,h-.03),rect(a+.055,b+.055,h)],'Cadre')
    toit, rise = toit or sort.choice(TUILES), sort.uniform(.3,.38)*min(w,l)
    if forme == 'terrasse':
        rings(q,[rect(a+.05,b+.05,h),rect(a+.05,b+.05,h+.16),rect(a-.06,b-.06,h+.16),rect(a-.06,b-.06,h+.03)],'Cadre',caps=False)
        q.face(rect(a-.05,b-.05,h+.03),'Dalles')
        return q
    if forme == 'pans':
        deux_pans(q,l,w,h,rise,toit,crepi,.07,pi/2)
        souche(q,sort.choice((-1,1))*(a-.1),0.,h+.5*rise,h+rise+.16)
        k = 2*rise/l
    elif forme == 'mansarde':
        rise = .5
        rings(q,[rect(a+.03,b+.03,h),rect(a-.14,b-.14,h+rise)],'Ardoise')
        rings(q,[rect(a-.11,b-.11,h+rise),rect(a-.11,b-.11,h+rise+.03)],'Zinc')
        rings(q,[rect(a-.16,b-.16,h+rise+.03),rect(max(.03,a-.75*b),.03,h+rise+.03+.22*b)],'Zinc patiné')
        for f,long,aus,_ in cotes(q,w,l):
            m = max(1,round(long/.62))
            for i in range(m):
                u = ((i+.5)/m-.5)*(long-.3)
                f.block(u,-aus+.1,h+.24,.24,.24,.36,'Cadre')
                f.block(u,-aus+.09,h+.44,.3,.3,.04,'Zinc')
                plat(f,u,-aus-.03,h+.09,.15,.27,sort.choice(VITRES))
        souche(q,.5*a,0.,h+rise,h+rise+.42)
        k = 0.
    else:
        croupe(q,w,l,h,rise,toit,.08)
        souche(q,sort.uniform(-.5,.5)*a,sort.uniform(-.2,.3)*b,h+.5*rise,h+rise+.2)
        k = rise/b if w > l else 0.
    if k and soin and sort.random() < .5:           # a skylight in the front slope
        u, v = sort.uniform(-.4,.4)*a, -.62*b
        zz = h+k*(b+v if forme == 'pans' else b+v)
        q.face([(u-.09,v-.11,zz-.11*k+.02),(u+.09,v-.11,zz-.11*k+.02),(u+.09,v+.11,zz+.11*k+.02),(u-.09,v+.11,zz+.11*k+.02)],sort.choice(('smoke','cool')))
    return q


plan = Plots()                                      # footprints in the town


def rangee(p, ligne, s0, s1, o, seed, large=(1.2,2.), fond=(1.8,2.1), etages=(3,4,4,5), tourne=0., vide=0., formes=('croupe','pans','pans','croupe','mansarde'), ou=None, joue=False, **look):
    """Houses side by side along a line, their fronts o metres to its left and looking back at it (tourne=pi: away from it)."""
    r, s, avant = Random(seed), s0, None
    while s < s1:
        w = r.uniform(*large)
        l = r.uniform(*fond)
        x, d, a = ligne.a(s+w/2,o+l/2 if not tourne else o-l/2)
        s += w+.015
        if r.random() < vide or ou and not ou(x,d) or not plan.fits(x,d,w-.06,l-.1,a+tourne):
            continue
        plan.reserve(x,d,w,l,a+tourne,fixed=True)
        avant = r.choice([c for c in CREPIS if c != avant])
        maison(p,x,d,0.,a+tourne,w,l,r.choice(etages),avant,forme=r.choice(formes),volet=r.choice(VOLETS) if r.random() < .6 else None,**look)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Isère')
EAU = -1.
# The two banks of the river, from the left edge round the foot of the spur and away behind it. Land lies left of the far bank and right of the near one.
LOIN = Ligne([(-46.,8.2),(-34.,7.8),(-22.,7.1),(-12.,6.2),(-5.,4.9),(.2,4.1),(3.1,5.),(4.5,7.6),(4.6,10.6),(4.,14.2),(3.,17.8),(1.6,21.5),(-.3,25.5),(-3.,30.),(-10.,34.),(-24.,37.)])
PRES = Ligne([(-46.,-17.6),(-34.,-16.),(-22.,-14.4),(-12.,-12.7),(-4.5,-10.4),(2.,-6.9),(6.1,-2.2),(7.6,2.6),(7.9,7.4),(7.6,11.8),(6.7,16.4),(5.4,21.),(3.7,26.),(1.4,31.5),(-3.,36.),(-11.,40.),(-24.,43.)])
# The crest of the spur: x, d, its height, the width of the street at its foot and half the width of its flat top. It drops from the fort to the river on the right.
CRETE = np.array([(-46.,41.,10.6,3.2,.5), (-34.,36.,9.6,3.2,.5), (-24.,31.,8.,3.2,.5), (-16.,27.4,6.1,3.2,.5), (-11.,24.4,6.2,3.2,.6), (-8.,21.9,7.1,3.1,.8), (-6.2,20.3,8.5,3.,1.5), (-4.6,19.,9.3,2.9,2.1), (-2.4,17.6,9.4,2.8,2.4),
                  (-.4,16.2,9.4,2.3,1.7), (.5,15.2,9.1,1.85,.7), (.98,13.8,6.8,1.85,.3), (1.62,11.8,3.9,1.85,.2), (2.15,9.8,1.,1.8,.1)])
FAITE = Ligne([tuple(q[:2]) for q in CRETE])
_faite = np.array([FAITE.pres(*q[:2]) for q in CRETE])


def pente_nue(x, d, rude=1.):
    """The spur before anything was built: a share of its crest that falls towards the streets along the river."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    e, s = FAITE.ecart(x,d)
    haut, rue, plate = (np.interp(s,_faite,CRETE[:,k]) for k in (2,3,4))
    f, e = LOIN.ecart(x,d)[0]-rue, np.asarray(e)
    devant = np.maximum(np.where(e < 0,-e-plate,e-np.maximum(plate,.35)),0.)
    t = devant/np.maximum(devant+np.maximum(f,0.),1e-6)
    z = haut*np.interp(t,(0.,.05,.3,.6,.85,1.),(1.,.985,.74,.4,.12,0.))
    onde = .05*np.sin(.55*x)+.035*np.sin(1.7*x+1.)+.05*bd._fractal(x*.4,d*.1,11,3)          # two bands of grey cliffs in the wooded flank on the left
    marche = haut*np.interp(t+onde,(0.,.1,.24,.275,.5,.62,.65,.86,1.),(1.,.95,.86,.62,.47,.4,.2,.07,0.))
    part = doux((-12.5-x)/5.)*np.where(e < 0,1.,0.)
    z = z*(1-part)+marche*part
    z = np.where(f < 0,-.5,z)
    grain = .3*bd._fractal(x*.7,d*.7,5)+.15*bd._fractal(x*1.9,d*1.9,8,2)
    return z+rude*doux(t/.16)*doux((1.-t)/.12)*grain*np.minimum(1.,haut/4.)


def au(x, z):
    """The place on the front of the spur, x to the right, that lies z high."""
    d0, d1 = 5.5, 17.
    for _ in range(26):
        d = (d0+d1)/2
        d0, d1 = (d,d1) if float(pente_nue(x,d,0.)) < z else (d0,d)
    return x, d0


class Chemin(Ligne):
    """A way cut into the slope through points (x, d, z)."""
    def __init__(self, points):
        super().__init__([q[:2] for q in points],.25)
        self.ou, self.hauts = np.array([self.pres(*q[:2]) for q in points]), np.array([q[2] for q in points])

    def z(self, s):
        return np.interp(s,self.ou,self.hauts)


def lacet(*points):
    return Chemin([(*au(x,z),z) for x,z in points])


# The ramps between the walls: four flights that wind down from the fort to the gate, and the guards' ways along both outer walls.
LACETS = [lacet((-1.,8.),(-3.4,7.5),(-5.7,6.9)), lacet((-5.7,6.9),(-2.8,6.1),(-.1,5.4)), lacet((-.1,5.4),(-3.2,4.6),(-6.3,3.9)), lacet((-6.3,3.9),(-2.8,3.),(.7,2.2))]
FLANCS = [Chemin([(-6.3,18.6,8.4),(*au(-7.4,6.9),6.9),(*au(-8.2,5.),5.),(*au(-8.8,2.8),2.8),(*au(-9.2,1.),1.)]), Chemin([(.72,14.3,8.),(1.15,12.9,6.1),(1.6,11.4,3.9),(2.02,9.9,1.6)])]
CHEMINS = LACETS+FLANCS


def mont(x, d, rude=1.):
    """The spur with its ways."""
    z = pente_nue(x,d,rude)
    for way in CHEMINS:
        e, s = way.ecart(x,d)
        k = doux((.66-np.abs(e))/.34)
        z = z*(1-k)+way.z(s)*k
    return float(z) if np.ndim(z) == 0 else z


_d = np.linspace(-80.,130.,500)
_r = np.array([lentille.reach(float(d)) for d in _d])


def visible(x, d, plus=3.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+plus


relief('Road bed',np.arange(-46.,46.1,.8),np.arange(-64.,46.,.8),lambda x,d: 0.*x,lambda x,d: (PRES.ecart(x,d)[0] < .3)&visible(x,d,6.)&(d < 36.),'Pavé')
relief('Road bed',np.arange(-46.,12.,.6),np.arange(3.,40.,.6),lambda x,d: 0.*x,lambda x,d: (LOIN.ecart(x,d)[0] > -.3)&visible(x,d,6.)&(mont(x,d,0.) < .3),'Pavé')
relief('Castle hill',np.concatenate((np.arange(-46.,-10.,.42),np.arange(-10.,5.,.2))),np.concatenate((np.arange(6.,19.,.2),np.arange(19.,48.,.45))),lambda x,d: np.maximum(mont(x,d),-.4),
       lambda x,d: (mont(x,d) > -.3)&(LOIN.ecart(x,d)[0] > .6)&visible(x,d,5.)&(FAITE.ecart(x,d)[0] < 7.),'Roche')
for ligne,sens in ((PRES,1.),(LOIN,-1.)):
    profil = [(.34,-2.2,1),(.3,-.8,1),(.28,-.8,0),(.22,-.02,0),(.3,-.02,2),(.3,.07,2),(-.16,.07,2),(-.16,-.05,2)]
    nappe('Quai',ligne,2.,ligne.long-1.,[(o*sens,z,i) for o,z,i in (profil if sens > 0 else profil[::-1])],['Pierre du quai','Quai mouillé','Couvertine'],.5)


def isere():
    ts = np.linspace(0.,1.,260)
    a, b = (np.array([l.a(float(t)*l.long)[:2] for t in ts]) for l in (PRES,LOIN))
    n = 40
    w = np.linspace(-.05,1.05,n)
    points = a[:,None]*(1-w[None,:,None])+b[:,None]*w[None,:,None]
    x, d = points[:,:,0].ravel(), points[:,:,1].ravel()
    z = EAU+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ts)-1) for j in range(n-1)]
    mesh('Isère',[xyz(float(p),float(q),float(r)) for p,q,r in zip(x,d,z)],fs,'Fjord',True)


g = graphe('Fjord')
rampe = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('3f7f78'),color('8dbfae')
g.bs.inputs['Roughness'].default_value = .1
isere()

# --- The Bastille -----------------------------------------------------------------------------------------------------
group('10  •  Bastille')
FORT = 9.4                                          # the level of its court
F = Cadre(city_parts(),-2.15,17.,FORT,-.3)          # only used to find places


def mur(p, points, crete, m='Calcaire', ep=.26, fruit=.08, fond=.35, trous=.8):
    """A battered wall with a string course through points (x, d). Its outer face is on the right of the way, crete the height at each point."""
    crete, n, travers = crete if isinstance(crete,(list,tuple)) else [crete]*len(points), len(points), []
    for i,(x,d) in enumerate(points):
        normales = []
        for (a,b),(e,f) in ((points[i-1],(x,d)),) if i == n-1 else (((x,d),points[1]),) if i == 0 else ((points[i-1],(x,d)),((x,d),points[i+1])):
            l = hypot(e-a,f-b)
            normales.append(((f-b)/l,(a-e)/l))
        a, b = normales[0], normales[-1]
        k = 1+a[0]*b[0]+a[1]*b[1]
        travers.append(((a[0]+b[0])/k,(a[1]+b[1])/k))
    for i in range(n-1):
        (x0,d0), (x1,d1), (a0,b0), (a1,b1) = points[i], points[i+1], travers[i], travers[i+1]
        l = hypot(x1-x0,d1-d0)
        parts, coupe = max(1,round(l/.45)), []
        for k in range(parts+1):
            t = k/parts
            x, d, a, b, z = (v+(w-v)*t for v,w in ((x0,x1),(d0,d1),(a0,a1),(b0,b1),(crete[i],crete[i+1])))
            pied = min(mont(x+o*a,d+o*b) for o in (0.,.3))-fond
            g = fruit*(z-pied)
            coupe.append([(x+a*o,d+b*o,h) for o,h in ((g,pied),(0.,z-.36),(.045,z-.36),(.045,z-.28),(0.,z-.28),(0.,z),(-ep,z),(-ep,z-.7))])
        for r,s in zip(coupe,coupe[1:]):
            for j in range(7):
                p.face([r[j],s[j],s[j+1],r[j+1]],m if j not in (2,5) else 'Couvertine')
        for k in range(round(l/trous) if trous else 0):
            t, h = (k+.5)/round(l/trous), .06/l
            r, s = ((x0+(x1-x0)*w+a0*.008,d0+(d1-d0)*w+b0*.008) for w in (t-h,t+h))
            z = crete[i]+(crete[i+1]-crete[i])*t
            p.face([(*r,z-.21),(*s,z-.21),(*s,z-.07),(*r,z-.07)],'Meurtrière')


def gradins(p, way, o, h=.3, pas=.72, ep=.2, s0=0., s1=None, m='Calcaire', trous=True):
    """A wall beside a way that goes down with it in steps. o is its distance to the left of the way, h its height above it."""
    s1 = way.long if s1 is None else s1
    n = max(1,round((s1-s0)/pas))
    ts = [s0+(s1-s0)*i/n for i in range(n+1)]
    hauts = [max(way.z(a),way.z(b))+h for a,b in zip(ts,ts[1:])]
    bord = lambda s, e: way.a(s,o+e)[:2]
    for i,(a,b) in enumerate(zip(ts,ts[1:])):
        z = hauts[i]
        for e in (-ep/2,ep/2):
            r, s = bord(a,e), bord(b,e)
            f = [(*r,mont(*r)-.3),(*s,mont(*s)-.3),(*s,z),(*r,z)]
            p.face(f if e < 0 else f[::-1],m)
            c, k = [(*bord(a,1.3*e),z),(*bord(b,1.3*e),z),(*bord(b,1.3*e),z+.05),(*bord(a,1.3*e),z+.05)], 1 if e < 0 else -1
            p.face(c[::k],'Couvertine')
            if trous and (e < 0) == (o < 0):
                x, d, t = way.a((a+b)/2,o+1.08*e)
                q = Cadre(p,x,d,z-.24,t if e < 0 else t+pi)
                plat(q,0.,0.,0.,.055,.15,'Meurtrière')
        c = [(*bord(a,-.65*ep),z+.05),(*bord(b,-.65*ep),z+.05),(*bord(b,.65*ep),z+.05),(*bord(a,.65*ep),z+.05)]
        p.face(c,'Couvertine')
        for s,autre,k in ((a,hauts[i-1] if i else -9.,1),(b,hauts[i+1] if i < n-1 else -9.,-1)):          # the end of a step above its lower neighbour
            if autre < z:
                bas = max(autre,mont(*bord(s,0.))-.3)
                c = [(*bord(s,.5*ep),bas),(*bord(s,-.5*ep),bas),(*bord(s,-.5*ep),z),(*bord(s,.5*ep),z)]
                p.face(c[::k],m)
                c = [(*bord(s,.65*ep),z),(*bord(s,-.65*ep),z),(*bord(s,-.65*ep),z+.05),(*bord(s,.65*ep),z+.05)]
                p.face(c[::k],'Couvertine')


def casemate(p, x, d, z, turn=0., w=.8, l=.62, h=.58, feu=False):
    """A small vaulted guard house of stone with one arched opening."""
    q = Cadre(p,x,d,z,turn)
    voute = [(w/2*cos(a),h+.24*sin(a)) for a in np.linspace(0,pi,8)]
    coupe = [(-w/2,-.7),(w/2,-.7)]+voute
    for y,sens in ((-l/2,1),(l/2,-1)):
        q.face([(u,y,v) for u,v in coupe][::sens],'Calcaire')
    for (a,b),(c,e) in zip(coupe[1:],coupe[2:]):
        q.face([(a,-l/2,b),(a,l/2,b),(c,l/2,e),(c,-l/2,e)],'Couvertine' if b > h-.01 and e > h-.01 else 'Calcaire')
    q.face([(coupe[-1][0],-l/2,coupe[-1][1]),(coupe[-1][0],l/2,coupe[-1][1]),(-w/2,l/2,-.7),(-w/2,-l/2,-.7)],'Calcaire')
    arch(q,0,-l/2-.012,.03,.4*w,.8*h,.2*w,'Vitre allumée' if feu else 'Meurtrière',8)
    archivolt(q,0,-l/2-.05,.03+.8*h-.2*w,.2*w,.2*w,.06,.05,'Couvertine',8)


def bastille():
    p = city_parts()
    q = Cadre(p,*F.at,F.turn)
    P = lambda u, v: F.lieu(u,v)[:2]
    # The outer wall with its salient, the platform behind it and the block of casemates with a guard tower.
    mur(p,[P(*o) for o in ((-3.5,1.2),(-3.9,-.4),(-2.7,-1.5),(-1.3,-1.6),(-.35,-2.45),(.75,-1.7),(1.5,-1.65))],FORT+.42,'Calcaire fort',fond=.5,fruit=.1)
    p.face([(*P(u,v),FORT+.1) for u,v in ((-3.4,1.2),(-3.75,-.35),(-2.62,-1.35),(-1.3,-1.45),(-.35,-2.25),(.75,-1.5),(1.6,-1.45),(1.6,1.2))],'Gravier')
    r = Cadre(q,-1.1,.35)
    rings(r,[rect(2.05,.95,-.2),rect(2.,.9,1.02)],'Calcaire fort',caps=False)
    rings(r,[rect(2.06,.96,1.02),rect(2.06,.96,1.1)],'Couvertine')
    for a,b,u,v in ((2.03,.09,0.,-.84),(.09,.75,-1.94,0.),(.09,.75,1.94,0.),(2.03,.09,0.,.84)):
        r.block(u,v,1.24,2*a,2*b,.28,'Calcaire fort')
        r.block(u,v,1.405,2*a+.05,.23 if v else 1.45,.05,'Couvertine')
    r.face(rect(1.9,.78,1.12),'Dalles')
    for i in range(7):                              # the casemates, a restaurant behind their panes
        u = (i-3)*.54
        arch(r,u,-.99,.12,.38,.72,.19,'Vitre allumée' if i not in (0,6) else 'Meurtrière',8)
        archivolt(r,u,-1.03,.65,.19,.19,.055,.05,'Couvertine',8)
        for s in (-1,1):
            r.block(u+s*.217,-1.01,.36,.055,.05,.58,'Couvertine')
        plat(r,u,-1.045,.12,.022,.66,'Couvertine')
        plat(r,(i-3)*.54+.27,-.938,1.2,.09,.12,'Meurtrière')
    r = Cadre(q,-2.75,.55)                          # the guard tower at the left end
    rings(r,[rect(.56,.58,-.4),rect(.52,.54,1.72)],'Calcaire fort',caps=False)
    rings(r,[rect(.55,.57,1.4),rect(.56,.58,1.47)],'Couvertine')
    croupe(r,1.04,1.08,1.72,.42,'Tuile brune',.09)
    for f,_,aus,k in cotes(r,1.04,1.08):
        for u in (-.24,.24):
            plat(f,u,-aus-.03,1.0,.09,.22,'Vitre allumée' if u < 0 else 'Meurtrière')
        plat(f,0.,-aus-.045,.3,.07,.2,'Meurtrière')
    q.vertical(-.35,.5,1.1,2.72,.028,'Laque blanche',.016,n=6)
    lathe(q,-.35,.5,[(2.7,.035),(2.76,.03),(2.79,.01)],'Or',6)
    for i,(u,v) in enumerate(((-1.7,-.12),(-1.05,.12),(.3,-.1))):
        parasol(p,*F.lieu(u,v,1.12),('Toile rouge','Toile jaune','Toile rouge')[i],.34,.5,8)
    p.draw('Bastille • fort',0,0,0)
    tricolour('Drapeau',*F.lieu(-.35,.5,2.66),.86,('2f56a6','f8f4ec','d5382f'),0.,vertical=True)
    # The walls on the slope: along the ramps, and one that goes down each side of the spur to the river.
    p = city_parts()
    for way,o in zip(LACETS,(.36,-.36,.36,-.36)):
        gradins(p,way,o,.24,.7,.17,.25,way.long-.25)
    gradins(p,FLANCS[0],-.3,.5,.62,.24)
    gradins(p,FLANCS[1],.3,.5,.55,.24)
    for way,t in zip(LACETS,(-.2,.1,-.2,.15)):         # a bastion where the ramps turn
        x, d, _ = way.a(way.long)
        x, z = x+(-.25 if x < -3. else .25), float(way.hauts[-1])
        lathe(p,x,d,[(z-1.1,.62),(z+.34,.55),(z+.34,.6),(z+.42,.6)],'Calcaire',12)
        casemate(p,x,d,z+.42,t,.7,.56,.5,True)
    for way,s in ((LACETS[1],2.1),(LACETS[1],4.2),(LACETS[3],2.4),(LACETS[3],4.8),(LACETS[2],3.2),(FLANCS[0],2.6),(FLANCS[0],5.2),(FLANCS[0],7.8),(FLANCS[1],2.8)):
        x, d, t = way.a(s)
        casemate(p,x,d,float(way.z(s)),(t if abs(t) < 1.2 else 0.),.72,.6,.56)
    p.draw('Bastille • remparts',0,0,0)
    p = city_parts()
    for way in CHEMINS:
        ruban(p,way.pas(0.,None,.4),-.26,.26,'Gravier',lambda x,d: mont(x,d,0.)+.03)
    p.draw('Bastille • rampes',0,0,0)


bastille()

# --- The cable car ----------------------------------------------------------------------------------------------------
group('11  •  Téléphérique')
GARE, PERCHOIR = (9.55,9.6), (.35,15.4)              # the lower station and the round one on the edge of the cliff
CAP = atan2(PERCHOIR[1]-GARE[1],PERCHOIR[0]-GARE[0])
BAS = GARE[0]+1.5*cos(CAP), GARE[1]+1.5*sin(CAP), 2.5
HAUT = PERCHOIR[0]-1.35*cos(CAP), PERCHOIR[1]-1.35*sin(CAP), 10.25


def corde(t, cote):
    """A point of the ropes, t from the lower station to the upper one. cote is -1 for the near track and 1 for the far one."""
    o = .56*cote
    return tuple(a+(b-a)*t+c*o-(.55*sin(pi*t) if i == 2 else 0.) for i,(a,b,c) in enumerate(zip(BAS,HAUT,(sin(CAP),-cos(CAP),0.))))


def bulle(p, x, d, z, turn, r=.5):
    """A round cabin of clear panes between silver ribs, with a red floor. (x, d, z) is where it hangs from the rope."""
    q = Cadre(p,x,d,z-.36-r,turn)
    lat = lambda a0, a1, n, k=1.: [(k*r*sin(a),k*r*cos(a)) for a in np.linspace(radians(a0),radians(a1),n)]
    lathe(q,0,0,[(-r,.12*r)]+lat(-78,-36,5),'Rouge cabine',18)
    lathe(q,0,0,lat(-36,-7,4),'Bulle basse',18,caps=False)
    lathe(q,0,0,[(-.13*r,1.*r),(-.12*r,1.035*r),(.015*r,1.035*r),(.02*r,1.*r)],'Argent',18,caps=False)
    lathe(q,0,0,[(-.085*r,1.05*r),(-.03*r,1.05*r)],'Rouge cabine',18,caps=False)
    lathe(q,0,0,lat(0,64,7),'Bulle',18,caps=False)
    lathe(q,0,0,lat(63,82,3,1.015)+[(1.03*r,.1*r)],'Argent',18)
    for i in range(6):
        a = (i+.5)*tau/6
        fil(q,[(1.012*r*cos(e)*cos(a),1.012*r*cos(e)*sin(a),1.012*r*sin(e)) for e in np.linspace(radians(-36),radians(64),8)],.017,'Argent',4)
    sur = lambda a, e, k=1.012: (k*r*cos(e)*cos(a),k*r*cos(e)*sin(a),k*r*sin(e))
    for i in range(9):                              # passengers behind the panes
        a, m, g = (i+.25+.4*sort.random())*tau/9, sort.choice(VETEMENTS), sort.uniform(-.05,.05)
        q.face([sur(a+u,e+g) for u,e in ((-.17,.03-g),(.17,.03-g),(.16,.26),(.07,.36),(-.07,.36),(-.16,.26))],m)
        q.face([sur(a+.105*cos(b),.47+g+.125*sin(b),1.018) for b in np.linspace(0,tau,8)[:-1]],'Peau')
        q.face([sur(a+.11*cos(b),.52+g+.085*sin(b),1.024) for b in np.linspace(0,pi,5)],sort.choice(CHEVEUX))
    q.vertical(0,0,r,r+.36,.03,'Argent',n=6)
    q.block(0,0,r+.38,.34,.1,.09,'Fonte')


def perchoir():
    """The upper station: a round pavilion of glass and concrete with a terrace, and the dock where the ropes come in."""
    p = city_parts()
    q = Cadre(p,*PERCHOIR,0.,CAP)
    lathe(q,0,0,[(6.6,1.06),(9.5,1.),(9.5,1.12),(9.63,1.12)],'Béton',24)
    lathe(q,0,0,[(9.63,.95),(10.32,.95)],'Vitrine',24,caps=False)
    for i in range(24):
        q.vertical(.965*cos(i*tau/24),.965*sin(i*tau/24),9.63,10.32,.018,'Argent',n=4)
    lathe(q,0,0,[(10.32,1.24),(10.34,1.27),(10.44,1.27),(10.44,1.21)],'Pierre claire',24)
    lathe(q,0,0,[(10.44,.55),(10.86,.55)],'Vitrine',16,caps=False)
    lathe(q,0,0,[(10.86,.7),(10.95,.7),(10.98,.62)],'Pierre claire',16)
    cercle = [(1.2*cos(i*tau/28),1.2*sin(i*tau/28),10.68) for i in range(29)]
    fil(q,cercle,.012,'Acier',3)
    for u,v,_ in cercle[:-1]:
        q.vertical(u,v,10.44,10.68,.009,'Acier',n=3)
    for i in range(9):
        debout(q,.95*cos(i*.7+2.6),.95*sin(i*.7+2.6),10.45,sort.choice(VETEMENTS),.3)
    r = Cadre(q,-1.15,0.)                           # the dock looks down along the ropes
    r.block(-.05,0,9.24,1.5,2.05,.12,'Béton')
    r.block(-.08,0,10.63,1.66,2.2,.1,'Pierre claire')
    r.block(-.08,0,10.545,1.7,2.24,.07,'Rouge cabine')
    r.block(.42,0,9.9,.5,1.78,1.2,'Béton')
    for s in (-1,1):
        r.block(-.05,s*.97,9.42,1.46,.09,.26,'Béton')
        f = Cadre(r,0.,0.,0.,0. if s < 0 else pi)
        plat(f,-.05 if s < 0 else .05,-.965,9.55,1.42,.96,'cool')
        plat(f,-.05 if s < 0 else .05,-.94,9.55,1.42,.96,'smoke')
        for i in range(6):
            r.block(-.74+i*.276,s*.972,10.03,.035,.06,.96,'Laque blanche')
        r.block(-.05,s*.972,10.06,1.4,.05,.03,'Laque blanche')
    r.block(-.74,0.,9.9,.09,.09,1.2,'Béton')
    for v in (-.5,.5):
        r.tube((-.55,v-.05,10.2),(-.55,v+.05,10.2),.24,'Laque jaune',n=16)
        r.tube((-.3,v,9.2),(.35,v,7.9),.075,'Béton',n=6)
    p.draw('Téléphérique • gare haute',0,0,0)


def gare():
    """The lower station on the quay: a glass hall on concrete legs whose upper floor opens towards the fort."""
    p = city_parts()
    q = Cadre(p,*GARE,0.,CAP+pi)                    # u leads away from the fort
    a, b = 1.45, 1.28
    q.block(.1,0,.06,2*a,2*b,.18,'Soubassement')
    q.block(.35,0,.62,2*a-.8,2*b-.36,1.1,'Vitrine')
    for f,long,aus,k in cotes(Cadre(q,.35,0),2*a-.8,2*b-.36):
        for i in range(round(long/.34)+1):
            f.block((i/round(long/.34)-.5)*long,-aus-.015,.62,.03,.03,1.1,'Fonte')
        f.block(0,-aus-.015,.86,long,.03,.035,'Fonte')
    for u in (-1.2,1.4):
        for v in (-1.12,1.12):
            q.block(u,v,.62,.2,.2,1.1,'Béton')
    q.block(0.,0,1.27,2*a+.24,2*b+.2,.22,'Béton')
    coupe = [(-1.62,1.38),(1.5,1.38),(1.5,2.65),(-.2,3.05),(-1.95,3.55),(-1.72,2.4)]     # the hall in profile, its mouth on the left
    for s in (-1,1):
        f = [(u,s*(b-.04),z) for u,z in coupe]
        q.face(f if s < 0 else f[::-1],'Verre clair')
        for (u,z),(u1,z1) in zip(coupe,coupe[1:]+coupe[:1]):
            q.tube((u,s*b,z),(u1,s*b,z1),.05,'Rouge cabine' if z > 2. and z1 > 2.5 and u1 < u else 'Béton',n=4)
        for u in (-1.2,-.75,-.3,.15,.6,1.05):
            z = float(np.interp(u,(-1.95,-.2,1.5),(3.55,3.05,2.65)))
            q.block(u,s*(b-.02),(1.38+z)/2,.035,.05,z-1.38,'Laque blanche')
        q.block(-.1,s*(b-.02),1.98,3.2,.05,.035,'Laque blanche')
        for i in range(3):                          # three discs instead of a name
            f = Cadre(q,0,0,0,0. if s < 0 else pi)
            u, v = s*(-.55+.0*i)-.42*(i-1), -b-.05
            f.face([(u+.17*cos(t),v,2.42+.17*sin(t)) for t in np.linspace(0,tau,15)[:-1]],'Rouge cabine')
            f.face([(u+.12*cos(t),v-.008,2.45+.09*sin(t)) for t in np.linspace(0,tau,13)[:-1]],'Laque blanche')
    q.face([(-.2,-b-.12,3.08),(1.62,-b-.12,2.68),(1.62,b+.12,2.68),(-.2,b+.12,3.08)],'Zinc')
    q.face([(-2.1,-b-.12,3.62),(-.2,-b-.12,3.08),(-.2,b+.12,3.08),(-2.1,b+.12,3.62)],'Zinc')
    q.face([(-.2,-b-.12,3.),(-2.1,-b-.12,3.54),(-2.1,b+.12,3.54),(-.2,b+.12,3.)],'Béton')
    for u0,z0,u1,z1 in ((-2.1,3.54,-.2,3.),(-.2,3.,1.62,2.6)):
        for s in (-1,1):
            f = [(u0,s*(b+.12),z0),(u1,s*(b+.12),z1),(u1,s*(b+.12),z1+.08),(u0,s*(b+.12),z0+.08)]
            q.face(f if s < 0 else f[::-1],'Rouge cabine')
    q.face([(-2.1,b+.12,3.54),(-2.1,-b-.12,3.54),(-2.1,-b-.12,3.62),(-2.1,b+.12,3.62)],'Rouge cabine')
    q.block(1.52,0,2.,.05,2*b-.1,1.24,'Verre clair')
    for v in (-.8,-.27,.27,.8):
        q.block(1.555,v,2.,.03,.035,1.24,'Laque blanche')
    q.face([(-1.1,b-.1,1.39),(-1.1,-b+.1,1.39),(-1.1,-b+.1,3.2),(-1.1,b-.1,3.2)],'Sombre')
    q.block(-1.3,0,2.3,.5,.1,1.7,'Béton')
    for v in (-.56,.56):
        q.tube((-1.25,v-.05,2.5),(-1.25,v+.05,2.5),.3,'Laque jaune',n=18)
    p.draw('Téléphérique • gare basse',0,0,0)
    plan.reserve(*GARE,3.6,3.,CAP,fixed=True)


def ligne_de_corde():
    p = city_parts()
    for s in (-1,1):
        points = [corde(float(t),s) for t in np.linspace(-.06,1.03,40)]
        fil(p,points,.03,'Câble',6)
        fil(p,[(x,d,z-.16) for x,d,z in points],.014,'Câble',4)
    p.draw('Téléphérique • câbles',0,0,0)
    p = city_parts()
    l = hypot(HAUT[0]-BAS[0],HAUT[1]-BAS[1],HAUT[2]-BAS[2])
    for s,t0 in ((-1,.1),(1,.63)):                  # two trains of four on fixed grips: one comes up while the other goes down
        for i in range(4):
            bulle(p,*corde(t0+i*1.07/l,s),CAP)
    p.draw('Téléphérique • bulles',0,0,0)


perchoir()
gare()
ligne_de_corde()

# --- Bridges ----------------------------------------------------------------------------------------------------------
group('13  •  Ponts')


def rambarde(p, points, h=.3, m='Fonte', pas=.17, r=.012):
    """An iron railing along points (x, d, z)."""
    fil(p,[(x,d,z+h) for x,d,z in points],1.5*r,m,4)
    fil(p,[(x,d,z+.22*h) for x,d,z in points],r,m,3)
    for (x,d,z),(X,Y,Z) in zip(points,points[1:]):
        n = max(1,round(hypot(X-x,Y-d)/pas))
        for i in range(n):
            t = i/n
            a, b, c = x+(X-x)*t, d+(Y-d)*t, z+(Z-z)*t
            p.vertical(a,b,c,c+h*(1.08 if i == 0 else 1.),r*(1.5 if i == 0 else .7),m,n=3)


def pont_routier(p, a, b, W=2.):
    """The road bridge: three flat arches of pale stone. Returns its frame and the height of the road."""
    L = hypot(b[0]-a[0],b[1]-a[1])/2
    q = Cadre(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    route = lambda u: .05+.3*(1-(u/L)**2)
    arches, pied = ((-1.36,.56),(0.,.62),(1.36,.56)), EAU+.16
    bords = [-L]
    for c,h in arches:
        bords += [c-h,c+h]
    bords.append(L)
    for i,(u0,u1) in enumerate(zip(bords,bords[1:])):
        vide, n = i%2, 14 if i%2 else 3
        c, h = arches[i//2] if vide else (0.,1.)
        haut = route(c)-.17-pied
        bas = (lambda u: pied+haut*sqrt(max(0.,1-((u-c)/h)**2))) if vide else (lambda u: -1.9)
        us = [u0+(u1-u0)*((.5-.5*cos(pi*k/n)) if vide else k/n) for k in range(n+1)]
        for e,f in zip(us,us[1:]):
            for s in (-1,1):
                w = [(e,s*W/2,bas(e)),(f,s*W/2,bas(f)),(f,s*W/2,route(f)),(e,s*W/2,route(e))]
                q.face(w if s < 0 else w[::-1],'Pierre du quai')
            if vide:
                q.face([(e,-W/2,bas(e)),(e,W/2,bas(e)),(f,W/2,bas(f)),(f,-W/2,bas(f))],'Pierre du quai')
        if vide:
            for s,u in ((1,u0),(-1,u1)):
                w = [(u,-W/2,-1.9),(u,W/2,-1.9),(u,W/2,pied),(u,-W/2,pied)]
                q.face(w if s > 0 else w[::-1],'Pierre du quai')
            for s in (-1,1):                        # voussoirs
                ring = [(c+k*h*cos(t),pied+(haut+(k-1)*h)*sin(t)) for k in (1.,1.17) for t in np.linspace(pi,0.,15)]
                for j in range(14):
                    w = [(ring[j][0],s*(W/2+.02),ring[j][1]),(ring[j+1][0],s*(W/2+.02),ring[j+1][1]),(ring[j+16][0],s*(W/2+.02),ring[j+16][1]),(ring[j+15][0],s*(W/2+.02),ring[j+15][1])]
                    q.face(w if s < 0 else w[::-1],'Couvertine')
        elif 0 < i < 6:
            for s in (-1,1):                        # cutwaters
                r = [(u0+.01,s*(W/2-.03)),((u0+u1)/2,s*(W/2+.24)),(u1-.01,s*(W/2-.03))][::-s]
                rings(q,[[(*w,z) for w in r] for z in (-1.9,pied+.34)],'Pierre du quai')
    us = [-L+2*L*k/22 for k in range(23)]
    for e,f in zip(us,us[1:]):
        for v0,v1,m,z in ((-.62,.62,'Asphalte',0.),(-W/2+.06,-.62,'Dalles',.045),(.62,W/2-.06,'Dalles',.045)):
            q.face([(e,v0,route(e)+z),(f,v0,route(f)+z),(f,v1,route(f)+z),(e,v1,route(e)+z)],m)
        for s in (-1,1):
            w = [(e,s*.62,route(e)-.02),(f,s*.62,route(f)-.02),(f,s*.62,route(f)+.045),(e,s*.62,route(e)+.045)]
            q.face(w[::-1] if s > 0 else w,'Couvertine')
    for s in (-1,1):
        barre(q,[(u,s*(W/2+.02),route(u)-.06) for u in us],.13,.13,'Couvertine')
        rambarde(q,[(u,s*(W/2-.005),route(u)+.07) for u in us],.25,'Fonte',.12)
        for j,u in enumerate((-2.,-.68,.68,2.)):
            lanterne(p,*q.lieu(u,s*(W/2-.1),route(u)+.06),.86,17. if s < 0 and j in (0,2) or s > 0 and j == 3 else 0.)
            if s < 0:                               # flower boxes on the parapet
                bac(p,q,u+.33 if u < 1. else u-.34,-W/2-.09,.42,(ROUGE,ROSE,BLANC),0.,'Bois gris',.09,.1,9,.055)
    return q, route


def passerelle(p, a, b, W=.66, h=1.75):
    """The suspension footbridge: a portal on each bank, two cables, hangers and a deck of planks."""
    L = hypot(b[0]-a[0],b[1]-a[1])/2
    q = Cadre(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    P = L-.62
    sol = lambda u: .07+.2*(1-(u/L)**2)
    us = np.linspace(-L,L,31)
    for e,f in zip(us,us[1:]):
        q.face([(e,-W/2,sol(e)),(f,-W/2,sol(f)),(f,W/2,sol(f)),(e,W/2,sol(e))],'Bois gris')
        q.face([(e,W/2,sol(e)-.1),(f,W/2,sol(f)-.1),(f,-W/2,sol(f)-.1),(e,-W/2,sol(e)-.1)],'Acier vert')
        for s in (-1,1):
            w = [(e,s*(W/2+.012),sol(e)-.12),(f,s*(W/2+.012),sol(f)-.12),(f,s*(W/2+.012),sol(f)+.03),(e,s*(W/2+.012),sol(e)+.03)]
            q.face(w if s < 0 else w[::-1],'Acier vert')
    chaine = lambda u: sol(0.)+.32+(h-.32-sol(0.)+sol(P))*(u/P)**2
    for s in (-1,1):
        v = s*(W/2+.05)
        fil(q,[(u,v,chaine(u)) for u in np.linspace(-P,P,25)],.022,'Acier vert',5)
        for t in (-1,1):
            fil(q,[(t*P,v,chaine(P)),(t*(L+.62),v,.1)],.022,'Acier vert',5)
            q.block(t*(L+.62),v,.1,.3,.2,.36,'Pierre du quai')
        n = 24
        for i in range(1,n):
            u = -P+2*P*i/n
            q.vertical(u,v,sol(u)-.05,chaine(u),.008,'Acier vert',n=3)
        rambarde(q,[(float(u),s*(W/2-.01),sol(u)+.02) for u in us[::3]],.24,'Acier vert',.11,.009)
    for t in (-1,1):                                # portals of riveted steel on stone feet
        for s in (-1,1):
            v = s*(W/2+.05)
            q.block(t*P,v,-.55,.42,.24,1.3,'Pierre du quai')
            q.vertical(t*P,v,.1,sol(P)+h+.06,.07,'Acier vert',.045,4)
            lathe(q,t*P,v,[(sol(P)+h+.06,.07),(sol(P)+h+.13,.06),(sol(P)+h+.19,.0)],'Acier vert',8)
        z = sol(P)+h
        q.block(t*P,0.,z-.02,.07,W+.1,.09,'Acier vert')
        q.block(t*P,0.,z-.36,.06,W+.08,.05,'Acier vert')
        for i in range(4):                          # lattice between the two beams
            v0, v1 = (-.5+i/4)*W, (-.5+(i+1)/4)*W
            q.tube((t*P-.004,v0,z-.33),(t*P-.004,v1,z-.06),.012,'Acier vert',n=3)
            q.tube((t*P+.004,v1,z-.33),(t*P+.004,v0,z-.06),.012,'Acier vert',n=3)
    for t,s in ((-1,-1),(1,-1)):
        x, d, z = q.lieu(t*P,s*(W/2+.05),1.)
        lampes.append(((x,d-.2,1.1),9.))
    return q, sol


p = city_parts()
PONT, chaussee = pont_routier(p,(3.05,6.5),(8.35,5.))
p.draw('Pont Marius-Gontard',0,0,0)
p = city_parts()
PASSERELLE, planches = passerelle(p,(1.75,20.45),(6.15,19.75))
p.draw('Passerelle Saint-Laurent',0,0,0)
# --- The old town ------------------------------------------------------------------------------------------------------
group('12  •  Vieille ville')


def baies(f, y, z, w, h, n, m='Meurtrière', cadre='Pierre claire', pas=None):
    """n arched openings side by side in the wall v = y."""
    for i in range(n):
        u = (i-(n-1)/2)*(pas or 1.5*w)
        arch(f,u,y-.012,z-.03,w+.07,h+.06,w/2+.035,cadre,8)
        arch(f,u,y-.022,z,w,h,w/2,m,8)


def cathedrale(p, x, d, turn, k=1.):
    """Notre-Dame: a square tower of brick over a porch of stone, and the nave behind it."""
    q = Cadre(p,x,d,0.,turn,k)
    a = .72
    rings(q,[rect(a+.08,a+.08,-.3),rect(a+.08,a+.08,.42),rect(a+.03,a+.03,.5)],'Calcaire',caps=False)
    rings(q,[rect(a,a,.4),rect(a,a,1.5)],'Pierre des tours',caps=False)
    rings(q,[rect(a+.05,a+.05,1.5),rect(a+.05,a+.05,1.6)],'Pierre des tours')
    rings(q,[rect(a-.03,a-.03,1.6),rect(a-.03,a-.03,5.1)],'Brique des tours',caps=False)
    for z in (2.72,3.86):
        rings(q,[rect(a+.02,a+.02,z),rect(a+.02,a+.02,z+.09)],'Pierre des tours')
    for s in (-1,1):
        for t in (-1,1):
            for z0,z1 in ((1.6,2.72),(2.81,3.86),(3.95,5.1)):
                q.block(s*(a-.09),t*(a-.09),(z0+z1)/2,.2,.2,z1-z0,'Brique des tours')
    for f,_,aus,i in cotes(q,2*a-.06,2*a-.06):
        baies(f,-aus,1.86,.26,.62,2,pas=.56)
        baies(f,-aus,2.98,.24,.66,2,pas=.52)
        baies(f,-aus,4.1,.25,.78,2,'Vitre allumée',pas=.52)
        for j in range(9):
            f.block((j-4)*.155,-aus-.045,5.03,.075,.09,.14,'Pierre des tours')
    rings(q,[rect(a+.08,a+.08,5.1),rect(a+.1,a+.1,5.2)],'Pierre des tours')
    croupe(q,2*a+.02,2*a+.02,5.2,.55,'Tuile brune',.06)
    q.vertical(0,0,5.7,6.35,.022,'Fonte',.012,5)
    q.block(0,0,6.17,.24,.02,.025,'Fonte')
    f = Cadre(q,0.,-a-.08)
    arch(f,0,-.012,0.,.62,1.02,.31,'Sombre',10)
    archivolt(f,0,-.05,.71,.31,.31,.1,.07,'Couvertine',10)
    r = Cadre(q,0.,3.6)
    rings(r,[rect(1.5,2.9,-.3),rect(1.5,2.9,2.1)],'Crépi crème',caps=False)
    deux_pans(r,3.,5.8,2.1,1.25,'Tuile brune','Crépi crème',.09)


def saint_andre(p, x, d, turn, k=1.):
    """The collegiate church of Saint-André: a belfry of brick and stone under a tall eight-sided spire with four pinnacles."""
    q = Cadre(p,x,d,0.,turn,k)
    a = .52
    rings(q,[rect(a+.05,a+.05,-.3),rect(a+.05,a+.05,1.2)],'Pierre des tours',caps=False)
    rings(q,[rect(a,a,1.2),rect(a,a,3.95)],'Brique des tours',caps=False)
    for z in (1.2,2.45,3.95):
        rings(q,[rect(a+.05,a+.05,z),rect(a+.05,a+.05,z+.09)],'Pierre des tours')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*(a-.05),t*(a-.05),2.6,.16,.16,2.7,'Pierre des tours')
            lathe(q,s*(a-.04),t*(a-.04),[(4.04,.13),(4.4,.13),(4.4,.16),(4.46,.15),(5.05,.0)],'Pierre des tours',8,pi/8)
    for f,_,aus,i in cotes(q,2*a,2*a):
        baies(f,-aus,1.5,.2,.6,1)
        baies(f,-aus,2.75,.2,.86,2,'Vitre allumée',pas=.36)
    lathe(q,0,0,[(4.04,.47),(4.2,.47),(4.2,.45),(7.3,.035)],'Pierre des tours',8,pi/8)
    for i in range(8):                              # ribs, and small gables with openings at the foot of the spire
        t = (i+.5)*tau/8
        q.tube((.45*cos(t),.45*sin(t),4.2),(.035*cos(t),.035*sin(t),7.3),.022,'Couvertine',n=4)
        f = Cadre(q,0,0,0,i*tau/8)
        for y,w,z in ((-.4,.16,4.35),(-.27,.09,5.35),(-.2,.07,5.95)):
            arch(f,0,y-.03,z,w,1.9*w,w/2,'Meurtrière',6)
    q.vertical(0,0,7.25,7.75,.018,'Fonte',.01,5)
    q.block(0,0,7.6,.2,.018,.022,'Fonte')
    r = Cadre(q,1.5,1.3)
    rings(r,[rect(2.2,.95,-.3),rect(2.2,.95,1.75)],'Brique des tours',caps=False)
    deux_pans(r,1.9,4.4,1.75,.85,'Tuile brune','Brique des tours',.08,pi/2)


p = city_parts()                                    # the narrow houses at the foot of the hill, seen across the river
s0, s1 = LOIN.pres(-13.2,6.3), LOIN.pres(2.9,4.9)
r, s, avant = Random(26), s0, None
while s < s1:
    w = r.uniform(.98,1.42)
    if s+w > s1+.4:
        break
    x, d, a = LOIN.a(s+w/2,1.05+.8)
    avant = r.choice([c for c in ('Crépi ocre','Crépi rose','Crépi jaune','Crépi crème','Crépi abricot','Crépi ocre','Crépi rose','Crépi gris','Crépi vert') if c != avant])
    maison(p,x,d,0.,a,w,1.6,r.choice((4,4,5,5,5,6)),avant,s=.4,forme=r.choice(('pans','pans','croupe')),volet=r.choice(VOLETS),travee=.4,boutique=.45,fronts=(0,1,3),fleuri=.12,toit=r.choice(('Tuile brune','Tuile grise','Tuile rousse','Tuile brune')))
    plan.reserve(x,d,w,1.6,a,fixed=True)
    s += w+.012
p.draw('Quai Perrière',0,0,0)
p = city_parts()                                    # Saint-Laurent, along the river beyond the road bridge
rangee(p,LOIN,LOIN.pres(4.5,7.9),LOIN.pres(2.9,18.),.62,27,(.95,1.3),(1.05,1.15),(3,4,3,5),s=.38,travee=.4,fronts=(0,1,3),boutique=.3,fleuri=.12)
p.draw('Saint-Laurent',0,0,0)
p = city_parts()                                    # villas and low houses along the road below the woods, on the left
rangee(p,LOIN,LOIN.pres(-40.,8.),LOIN.pres(-14.2,6.5),1.5,31,(1.5,2.4),(1.6,1.9),(2,2,3,3),vide=.34,formes=('croupe','croupe','pans'),s=.42,travee=.46,fronts=(0,1,3),boutique=.12,fleuri=.12,
       toit='Tuile rousse')
p.draw('Quai de France',0,0,0)
# The left bank. Two churches first, then the fronts along the quay and the rows behind them as far as the plain.
p = city_parts()
cathedrale(p,5.65,28.6,-.12,.86)
plan.reserve(5.75,30.3,3.,6.6,-.12,fixed=True)
saint_andre(p,7.55,22.2,-.15)
plan.reserve(8.4,22.9,5.2,3.2,-.15,fixed=True)
p.draw('Notre-Dame et Saint-André',0,0,0)
AVAL = Ligne([tuple(q) for q in PRES.p[::-12]])     # the near bank walked the other way, the town on its left
visibles = lambda x,d: visible(x,d,1.5)
p = city_parts()
rangee(p,AVAL,AVAL.pres(-2.,35.2),AVAL.pres(7.7,12.6),1.55,41,(1.1,1.6),(1.5,1.8),(4,4,5,5),s=.4,travee=.42,fronts=(0,1,3),boutique=.5,formes=('pans','croupe','pans','croupe','mansarde'),ou=visibles)
p.draw('Quai Stéphane-Jay',0,0,0)
libre = lambda x,d: PRES.ecart(x,d)[0] < -3.3 and visible(x,d,1.5)
for i,(o,x0) in enumerate(((0.,11.4),(3.1,10.4),(6.2,9.6),(9.2,8.8),(12.2,8.),(15.2,7.2),(18.4,6.2))):
    p = city_parts()
    ligne = Ligne([(x0,8.4+o),(18.,9.2+o),(28.,11.+o),(44.,15.+o)])
    rangee(p,ligne,0.,ligne.long-.5,0.,60+i,(1.3,2.2),(1.9,2.3),(4,4,5,5) if i < 2 else (3,4,4,5),ou=libre,vide=.05,fronts=(0,1,3) if i < 1 else (0,),bas=0 if i < 1 else 1 if i < 3 else 2,boutique=.8 if i < 1 else 0.,soin=1,
           formes=('croupe','pans','pans','croupe','pans','mansarde'))
    if i > 1:
        bd.veil(p,.012*i)
    p.draw(f'Vieille ville • {i+1}',0,0,0)
# --- The quay wall across the river ------------------------------------------------------------------------------------
lierre_ = Random(5)


def lierre(ligne, s, sens, w, h):
    """Ivy that hangs over a quay wall. sens is the side of the line on which the water lies."""
    for _ in range(round(46*w*h)):
        u = lierre_.uniform(-w/2,w/2)
        t = lierre_.random()**1.3*(1-(2*u/w)**2*.7)
        x, d, a = ligne.a(s+u,sens*(.36+.04*lierre_.random()))
        z, r = .06-h*t, lierre_.uniform(.055,.1)
        c, v = xyz(x,d,z), xyz(cos(a),sin(a),0)*r
        b = haut_*r*.9
        feuilles.face([c-v*.9,c-b,c+v*.9,c+b][::1 if sens < 0 else -1],lierre_.choice((0,1,2,5,6,9,10,11)))


def escalier(p, ligne, s, sens, pas=.17, n=11, large=.42):
    """Steps along a quay wall down to a landing at the water."""
    for i in range(n+1):
        l = pas if i < n else 5*pas                 # the last one is the landing
        x, d, a = ligne.a(s+i*pas+(l-pas)/2,sens*(.3+large/2))
        z = -.075*(i+1)
        Cadre(p,x,d,0.,a).block(0,0,(z-1.9)/2,l,large-.004*(i%2),z+1.9,'Pierre du quai')
        Cadre(p,x,d,0.,a).block(0,0,z+.012,l+.03,large+.03,.024,'Couvertine')


def barque(p, x, d, a, tone, k=1.):
    q = Cadre(p,x,d,EAU,a,k)
    coupes = [(.66,.02,.2),(.45,.15,.16),(.1,.22,.13),(-.3,.2,.13),(-.56,.15,.15)]
    for (u,b,h),(u1,b1,h1) in zip(coupes,coupes[1:]):
        for s in (-1,1):
            f = [(u,.0,-.05),(u1,.0,-.05),(u1,s*b1,h1),(u,s*b,h)]
            q.face(f if s < 0 else f[::-1],tone)
            f = [(u,0,.03),(u1,0,.03),(u1,s*(b1-.03),h1-.01),(u,s*(b-.03 if b > .05 else 0.),h-.01)]
            q.face(f[::-1] if s < 0 else f,'Bois')
    q.face([(-.56,-.15,.15),(-.56,0,-.05),(-.56,.15,.15)][::-1],tone)
    for u,w in ((.2,.38),(-.18,.38)):
        q.block(u,0,.11,.1,w,.025,'Bois gris')


p = city_parts()
for x in (-9.4,-24.5):
    escalier(p,LOIN,LOIN.pres(x,6.),-1)
for x,o,a,m in ((-6.7,-.72,.05,'Laque rouge'),(-5.1,-.7,-.04,'Laque blanche'),(-21.6,-.72,.05,'Laque bleue'),(-20.,-.74,.0,'Laque verte')):
    X, D, A = LOIN.a(LOIN.pres(x,6.),o)
    barque(p,X,D,A+a+pi,m)
for x in np.arange(-32.,3.,3.1):                    # iron rings and ladders
    X, D, A = LOIN.a(LOIN.pres(float(x),6.),-.345)
    for e in (-.09,.09):
        q = Cadre(p,X,D,0.,A)
        q.block(e,0,-.55,.02,.03,1.1,'Fonte')
    for i in range(7):
        q.block(0,0,-.06-.15*i,.18,.025,.018,'Fonte')
p.draw('Quai • escaliers',0,0,0)
for x,w,h in ((-33.,2.6,.8),(-28.6,1.8,.6),(-18.,2.8,.85),(-14.6,1.4,.5),(-11.6,2.2,.7),(-3.6,2.,.62),(-1.4,1.2,.45),(1.,1.8,.75),(4.45,1.6,.7),(3.9,1.8,.8),(2.4,1.8,.7)):
    d = 6. if x < 3. else 13.
    lierre(LOIN,LOIN.pres(x,d) if x < 3. else LOIN.pres(x,9. if x > 4. else 14.6),-1,w,h)
planter('Lierre')
# --- The near bank: promenade, avenue and the ground of the market -----------------------------------------------------
group('14  •  Quai et cours')
# The avenue with the tram winds from the lower right past the market to the lower station and on along the old town. Left of it lies the road.
COURS = Ligne([(25.,-68.),(17.4,-57.),(10.,-47.),(3.4,-39.2),(-.5,-31.),(-.1,-23.),(3.9,-15.6),(8.2,-9.),(11.,-2.),(14.5,2.9),(20.,5.),(30.,6.9),(46.,10.9)])
RETOUR = Ligne([tuple(q) for q in COURS.p[::-12]])
S = lambda x, d: COURS.pres(x,d)
CARREFOUR = S(11.4,-1.)                             # where the road from the bridge comes in
FIN_PONT = PRES.pres(7.75,4.1)


def sur_cours(s, o, z=.035):
    x, d, a = COURS.a(s,o)
    return x, d, z, a


PASSAGES = (S(-.4,-28.),S(5.4,-13.2),S(17.,4.1))     # where people cross the avenue


def lignes(p, way, o, m, z, l=.5, vide=.5, b=.035):
    """A broken line painted on the road, open at the crossings."""
    s = 0.
    while s < way.long-l:
        if not any(-l-.1 < s-a < 1.5 for a in PASSAGES):
            ruban(p,way.pas(s,s+l,.5),o-b,o+b,m,z)
        s += l+vide


route, dalle, pre, sable, bord = (city_parts() for _ in range(5))
tout = COURS.pas(0.,None,.5)
ruban(route,tout,1.18,2.95,'Asphalte',.03)
lignes(route,COURS,2.06,'Laque blanche',.036,.4,.55)
ruban(route,COURS.pas(0.,CARREFOUR-3.2,.5),3.12,3.78,'Voie cyclable',.031)
lignes(route,Ligne([COURS.a(float(s),3.45)[:2] for s in np.linspace(0.,CARREFOUR-3.6,90)]),0.,'Laque blanche',.037,.3,.5,.018)
venue = Ligne([(7.9,5.13),(9.2,4.6),(10.6,3.6),(12.1,2.9)])
ruban(route,venue.pas(0.,None,.4),-.66,.66,'Asphalte',.038)
for s in PASSAGES:                                  # zebra crossings
    for i in range(6):
        ruban(route,COURS.pas(s+.24*i,s+.24*i+.12,.12),1.24,2.9,'Laque blanche',.0365)
for o in (1.12,2.98,3.82):
    ruban(dalle,COURS.pas(0.,None if o < 2. else CARREFOUR-3.2,.5),o-.03,o+.06,'Couvertine',.06,.06)
ruban(dalle,tout,-3.02,-1.12,'Dalles',.032)
ruban(dalle,tout,-1.14,-1.05,'Couvertine',.06,.06)
ruban(pre,tout,-1.05,1.09,'Pelouse',.04)
for s in PASSAGES:                                  # paths across the lawn
    ruban(dalle,COURS.pas(s,s+1.4,.35),-1.05,1.09,'Dalles',.05)
rails = city_parts()
for c in (-.52,.55):
    for r in (-.2,.2):
        ruban(rails,tout,c+r-.02,c+r+.02,'Rail',.062,.02)
rails.draw('Tram • rails',0,0,0)
# The promenade on the river: slabs, a strip of gravel under the plane trees, a lawn behind it.
rive = PRES.pas(0.,FIN_PONT,.5)
ruban(dalle,rive,-1.7,-.12,'Dalles',.033)
ruban(sable,PRES.pas(0.,PRES.pres(2.6,-6.4),.5),-2.9,-1.7,'Gravier',.03)
ruban(pre,PRES.pas(0.,PRES.pres(-13.2,-12.8),.5),-4.2,-2.9,'Pelouse',.042)
ruban(dalle,PRES.pas(PRES.pres(7.9,6.6),PRES.pres(-4.,36.6),.5),-1.45,-.12,'Dalles',.033)
# The square: bands of pale stone in the cobbles.
for d in np.arange(-48.2,-15.,3.4):
    x1 = COURS.a(COURS.pres(-6. if d > -38. else -1.,float(d)),4.2)[0]-.3
    ruban(dalle,[(-14.6,float(d),0.),(min(x1,1.2),float(d),0.)],-.09,.09,'Pierre claire',.012)
for x in np.arange(-14.6,-4.4,3.4):
    ruban(dalle,[(float(x),-50.,pi/2),(float(x),-15.4,pi/2)],-.09,.09,'Pierre claire',.018)
route.draw('Road bed',0,0,0)
dalle.draw('Quay coping',0,0,0)
pre.draw('Continuous park',0,0,0)
sable.draw('Gravel',0,0,0)

p = city_parts()                                    # railings on both banks, with flower boxes hung on the near one
for ligne,sens in ((PRES,1.),(LOIN,-1.)):
    for s0,s1 in ((2.,ligne.pres(*((7.85,4.) if sens > 0 else (3.2,5.1)))),(ligne.pres(*((7.9,6.4) if sens > 0 else (4.4,7.5))),ligne.pres(*((5.95,19.) if sens > 0 else (2.5,19.6))))):
        rambarde(p,[(x,d,.07) for x,d,_ in ligne.pas(s0,s1,.85)],.29,'Fonte',.15,.012)
p.draw('Garde-corps',0,0,0)
p = city_parts()
for i,s in enumerate(np.arange(PRES.pres(-25.,-15.),PRES.pres(6.,-2.4),2.1)):
    x, d, a = PRES.a(float(s),-.17)
    bac(p,Cadre(p,x,d,.2,a),0.,0.,1.15,((ROUGE,ROSE,BLANC),(LILAS,BLANC,JAUNE),(ROUGE,ORANGE,JAUNE))[i%3],0.,'Bois gris',.13,.17,20,.08)
p.draw('Jardinières du quai',0,0,0)
planter('Quai')

group('15  •  Tram')


def rame(p, s, voie, sens=1, longs=(2.1,1.15,1.9,1.15,2.1)):
    """A low-floor tram of five modules in silver and blue, without any lettering. s is its middle on the avenue."""
    u, b = s-sens*(sum(longs)+.1*(len(longs)-1))/2, .43
    for i,l in enumerate(longs):
        x, d, a = COURS.a(u+sens*l/2,voie)
        u += sens*(l+.1)
        q = Cadre(p,x,d,.05,a+(0. if sens > 0 else pi))
        nez = {0:-1,len(longs)-1:1}.get(i,0)

        def coupe(z, r=0., e=0.):
            """The outline at height z, its nose drawn back by r and its sides by e."""
            c = b-e
            k = [(-l/2,-c),(l/2-.42-r,-c),(l/2-.1-r,-.68*c),(l/2-r,-.3*c),(l/2-r,.3*c),(l/2-.1-r,.68*c),(l/2-.42-r,c),(-l/2,c)] if nez else [(-l/2,-c),(l/2,-c),(l/2,c),(-l/2,c)]
            return [(x*nez,y*nez,z) for x,y in k] if nez else [(x,y,z) for x,y in k]
        rings(q,[coupe(.05,.12,.03),coupe(.12,.02),coupe(.36)],'Tram argent')
        rings(q,[coupe(.33,-.006,-.006),coupe(.4,.0,-.006)],'Tram bleu',caps=False)
        rings(q,[coupe(.36,.01,.01),coupe(.82,.2,.025)],'cool')
        rings(q,[coupe(.82,.17,.0),coupe(.93,.24,.0),coupe(1.,.36,.07)],'Tram argent')
        rings(q,[coupe(.825,.165,-.005),coupe(.86,.18,-.005)],'Tram bleu',caps=False)
        q.block(0,0,1.03,.66*l,.44,.1,'Tram argent' if i%2 else 'Acier')
        for c in (-1,1):
            f = Cadre(q,0,0,0,0. if c < 0 else pi)
            n = max(1,round(l/.52))
            t = (l-.12-(.45 if nez else 0.))/n
            for j in range(n):
                v = ((j+.5)-n/2)*t+nez*c*.22
                if j == n//2 and i != 1:
                    plat(f,v,-b-.01,.09,.8*t,.72,'Tram bleu')
                    for e in (-1,1):
                        plat(f,v+e*.19*t,-b-.016,.14,.31*t,.62,'Vitre allumée')
                else:
                    plat(f,v,-b-.004,.42,.86*t,.36,('Vitre allumée','cool','Vitre allumée','smoke')[(i+j)%4])
                    if j%2:                          # someone at the window
                        f.vertical(v+.05,-b+.02,.42,.56,.07,sort.choice(VETEMENTS),.06,6)
                        f.vertical(v+.05,-b+.02,.56,.66,.042,'Peau',.05,6)
                plat(f,v-t/2,-b-.012,.38,.035,.45,'Tram argent')
        if i < len(longs)-1:
            q.block(sens and (l/2+.05),0,.5,.13,.68,.82,'Gomme')
        if nez:
            for e in (-1,1):
                q.block(nez*(l/2-.05),e*.24,.27,.07,.13,.06,'Lanterne' if (nez > 0) else 'b43020')
            q.block(nez*(l/2-.35),0,.9,.16,.5,.05,'Sombre')
        for e in (-1,1):                            # wheels in the shade of the skirts
            q.block(0,e*.36,.05,.7*l,.05,.12,'Sombre')
    x, d, a = COURS.a(s,voie)
    q = Cadre(p,x,d,.05,a)
    fil(q,[(-.36,0,1.06),(.06,0,1.24),(-.2,0,1.52)],.016,'Fonte',4)
    q.block(-.2,0,1.53,.05,.42,.025,'Fonte')


p = city_parts()
RAMES = ((S(1.9,-37.),.55,-1),(S(8.,-9.4),-.52,1),(S(27.,6.3),.55,-1))
for s,o,sens in RAMES:
    rame(p,s,o,sens)
p.draw('Tram',0,0,0)
p = city_parts()
for i,s in enumerate(np.arange(S(9.,-45.6),S(34.,8.),6.2)):          # posts with the wires, on the right
    x, d, a = COURS.a(float(s),-1.32)
    q = Cadre(p,x,d,0.,a)
    q.vertical(0,0,0.,2.15,.045,'Fonte',.028,6)
    q.vertical(0,0,0.,.2,.07,'Fonte',.05,6)
    fil(q,[(0,0,1.95),(0,1.92,1.86)],.017,'Fonte',4)
    fil(q,[(0,0,2.1),(0,1.2,1.9)],.009,'Fonte',3)
    if i%2 == 0:                                    # every other one carries a street lamp
        fil(q,[(0,0,2.1),(0,-.42,2.18)],.016,'Fonte',4)
        q.block(0,-.5,2.17,.12,.3,.035,'Fonte')
        q.block(0,-.5,2.147,.1,.26,.012,'Lanterne')
        lampes.append((q.lieu(0,-.5,2.05),46.))
for o in (-.52,.55):
    fil(p,[(*COURS.a(float(s),o)[:2],1.63) for s in np.arange(S(9.,-45.6),S(34.,8.),1.55)],.008,'Fonte',3)
p.draw('Tram • caténaire',0,0,0)


def abri(p, s, o, sens=-1, l=2.2):
    """A tram shelter of glass on the platform."""
    x, d, a = COURS.a(s,o)
    q = Cadre(p,x,d,.03,a+(0. if sens > 0 else pi))
    q.block(0,0,.04,3.6,.72,.1,'Dalles')
    for u in (-l/2,0.,l/2):
        q.block(u,.28,.62,.04,.04,1.1,'Fonte')
    q.block(0,.05,1.19,l+.24,.72,.05,'Fonte')
    q.block(0,.05,1.222,l+.1,.6,.012,'Verre clair')
    for u in (-l/4,l/4):
        plat(q,u,.27,.24,l/2-.08,.84,'Verre clair')
        q.face([(u+l/4-.04,.275,.24),(u-l/4+.04,.275,.24),(u-l/4+.04,.275,1.08),(u+l/4-.04,.275,1.08)],'Verre clair')
    q.block(-.2,.16,.3,1.1,.2,.035,'Bois')
    q.block(l/2+.32,.1,.6,.3,.05,1.,'Tram bleu')
    q.block(l/2+.32,.068,.64,.24,.01,.8,'Toile')
    for i in range(3):
        if i < 2:
            assis(q,-.5+.42*i,.13,.32,sort.choice(VETEMENTS),.46)
        else:
            debout(q,.75,-.05,.09,sort.choice(VETEMENTS),.47)


p = city_parts()
abri(p,S(.2,-22.),-1.62)
p.draw('Arrêt du tram',0,0,0)
# --- The market --------------------------------------------------------------------------------------------------------
group('16  •  Marché')
foire = Random(38)


def pile(q, u, v, z, w, l, tons, n=3):
    """Fruit heaped in a crate."""
    q.block(u,v,z+.045,w,l,.09,'Bois')
    q.face([(u-w/2+.015,v-l/2+.015,z+.092),(u+w/2-.015,v-l/2+.015,z+.092),(u+w/2-.015,v+l/2-.015,z+.092),(u-w/2+.015,v+l/2-.015,z+.092)],tons)
    for i in range(n):
        for j in range(2):
            q.vertical(u+((i+.5)/n-.5)*w*.84,v+(j-.5)*l*.46,z+.07,z+.155,.066,tons,.032,5)


FRUITS = ('d8432e','ec9a2f','86a83c','f0c53c','8f3a52','e5673a','5f8b3e','f3e2b0','b7472f')


def etal(p, x, d, turn, toile, genre='fruits', k=1.35, w=1.75):
    """A market stall under a striped canopy: fruit, flowers, cheese, walnuts or bread, and whoever sells it."""
    q = Cadre(p,x,d,.02,turn,k)
    for u in (-w/2+.04,w/2-.04):
        for v in (-.5,.52):
            q.block(u,v,.53,.035,.035,1.06,'Bois gris')
    n = 8                                           # the canopy, higher at the back
    for i in range(n):
        u0, u1, m = (i/n-.5)*w*1.1, ((i+1)/n-.5)*w*1.1, (toile,'Toile')[i%2]
        q.face([(u0,-.72,.98),(u1,-.72,.98),(u1,-.02,1.3),(u0,-.02,1.3)],m)
        q.face([(u1,.62,1.04),(u0,.62,1.04),(u0,-.02,1.3),(u1,-.02,1.3)],m)
        q.face([(u0,-.72,.86),(u1,-.72,.86),(u1,-.72,.98),(u0,-.72,.98)],m)
        q.face([(u1,-.71,.96),(u0,-.71,.96),(u0,-.02,1.27),(u1,-.02,1.27)],'Toile')
    for s in (-1,1):
        f = [(s*w*.55,-.72,.98),(s*w*.55,.62,1.04),(s*w*.55,-.02,1.3)]
        q.face(f if s > 0 else f[::-1],toile)
        q.face(f[::-1] if s > 0 else f,toile)
    if genre == 'fleurs':
        for i in range(3):                          # flowers in buckets on three steps
            q.block(0,-.62+.3*i,.09+.11*i,w-.08,.28,.18+.22*i,'Bois')
            for j in range(6):
                u, v, z = ((j+.5)/6-.5)*(w-.16), -.62+.3*i, .19+.22*i
                q.vertical(u,v,z,z+.13,.07,'Zinc',.09,7)
                tons = foire.choice(((ROUGE,),(JAUNE,),(BLANC,ROSE),(ROSE,),(LILAS,),(ORANGE,JAUNE)))
                for _ in range(6):
                    fleur(*q.lieu(u+foire.uniform(-.08,.08),v+foire.uniform(-.08,.08),z+foire.uniform(.13,.24)),foire.choice(tons),.085*k)
    else:
        q.block(0,-.2,.2,w-.1,.62,.4,'Bois')
        q.face([(-w/2+.05,-.52,.4),(-w/2+.05,-.52,.06),(w/2-.05,-.52,.06),(w/2-.05,-.52,.4)][::-1],toile)
        if genre == 'fruits':
            for i in range(5):
                u = ((i+.5)/5-.5)*(w-.14)
                pile(q,u,-.36,.4,(w-.14)/5-.03,.26,foire.choice(FRUITS))
                pile(q,u,-.05,.47,(w-.14)/5-.03,.26,foire.choice(FRUITS))
        elif genre == 'fromage':
            for i in range(7):                      # blue-veined and white wheels
                u = ((i+.5)/7-.5)*(w-.2)
                for v,z in ((-.38,.4),(-.12,.4),(-.25,.47)):
                    if foire.random() < .85:
                        q.vertical(u+.02*(z > .45),v,z,z+.07,.095,foire.choice(('f3e3b5','efe9dc','e2b45e','dcd8cb')),n=10)
        else:
            for i in range(5):
                u = ((i+.5)/5-.5)*(w-.2)
                if genre == 'noix':
                    q.vertical(u,-.3,.4,.58,.11,'d9c39a',.13,8)
                    q.vertical(u,-.3,.57,.61,.12,'a87a48',.06,8)
                    q.vertical(u,-.02,.4,.52,.1,'d9c39a',.11,8)
                    q.vertical(u,-.02,.51,.55,.1,'8f6238',.05,8)
                else:
                    for j in range(4):
                        q.tube((u-.12,-.42+.14*j,.45),(u+.12,-.4+.14*j,.46),.045,foire.choice(('c98a45','b8733a','dca45d')),.03,6)
    debout(q,foire.uniform(-.4,.4),.3,0.,foire.choice(VETEMENTS),.62/k*1.0)
    if foire.random() < .4:
        q.block(w/2-.2,.42,.12,.3,.24,.24,'Bois')


def fontaine(p, x, d, k=1.):
    """A round basin with a bowl. Its water only brims over."""
    q = Cadre(p,x,d,0.,.2,k)
    lathe(q,0,0,[(0.,1.5),(.1,1.5),(.1,1.36)],'Dalles',20)
    lathe(q,0,0,[(.1,1.16),(.34,1.12),(.34,1.18),(.42,1.18),(.42,1.02),(.3,1.02)],'Pierre claire',20,caps=False)
    lathe(q,0,0,[(.3,1.03),(.345,1.03)],'Bassin',20)
    lathe(q,0,0,[(.3,.3),(.5,.26),(.56,.15),(.98,.12),(1.04,.2),(1.12,.52),(1.17,.54),(1.17,.48),(1.13,.46)],'Pierre claire',16)
    lathe(q,0,0,[(1.12,.47),(1.142,.47)],'Bassin',16)
    lathe(q,0,0,[(1.1,.1),(1.36,.075),(1.4,.14),(1.46,.13),(1.5,.03),(1.62,.09),(1.72,.0)],'Bronze',12)
    for i in range(8):                              # thin threads from the bowl into the basin
        a = (i+.5)*tau/8
        fil(q,[(.52*cos(a),.52*sin(a),1.14),(.6*cos(a),.6*sin(a),1.02),(.66*cos(a),.66*sin(a),.35)],.014,'Bassin',4)


GENRES = ('fruits','fleurs','fruits','fromage','fruits','noix','pain','fruits','fleurs')
clients = []                                        # where people stand in front of the stalls
p, n = city_parts(), 0
for j,d in enumerate((-16.4,-19.8,-23.3,-27.,-30.6,-34.2,-37.6)):
    x1 = COURS.a(COURS.pres(-5. if d > -36. else -3.,d),4.7)[0]-1.1
    x = -12.6+(0.,.8,.1,1.,.4,.9,.2)[j]
    while x < x1:
        if hypot(x+7.6,d+24.) > 2.7 and foire.random() > .06:
            y, k = d+foire.uniform(-.18,.18), foire.uniform(1.02,1.14)
            etal(p,x,y,foire.uniform(-.09,.09),foire.choice(STORES[:5]),GENRES[(n*2+j)%9],k)
            plan.reserve(x,y,2.1,1.6,0.,fixed=True)
            for e in (-.55,.35):
                if foire.random() < .8:
                    clients.append((x+e+foire.uniform(-.15,.15),y-1.12*k+foire.uniform(-.16,.06),.02,foire.choice((1,2,2,3))))
        x += foire.uniform(2.2,2.65)
        n += 1
fontaine(p,-7.6,-24.,1.1)
p.draw('Marché • étals',0,0,0)
planter('Marché')
# --- Strings of lights over the market and the cafés ---------------------------------------------------------------------
group('16  •  Guirlandes')


def guirlande(p, a, b, z, fleche=.22, pas=.42):
    """A wire with small lamps from pole to pole."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n = max(4,round(l/pas))
    points = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,z-4*fleche*(i/n)*(1-i/n)) for i in range(n+1)]
    fil(p,points,.008,'Fonte',3)
    for x,d,c in points[1:-1]:
        lathe(p,x,d,[(c-.075,.0),(c-.05,.034),(c-.015,.02)],'Lanterne',5)


p = city_parts()
mats = [(-13.6,-14.9),(-13.6,-25.2),(-13.6,-35.8),(-2.6,-14.6),(-5.1,-22.4),(-5.4,-29.),(-4.2,-36.4),(-13.2,-39.4),(-13.2,-47.4),(-1.9,-39.6),(-2.3,-47.2)]
for x,d in mats:
    p.vertical(x,d,0.,2.02,.032,'Fonte',.022,6)
    p.vertical(x,d,0.,.16,.06,'Fonte',.045,6)
for i,j in ((0,3),(3,1),(1,4),(1,5),(4,0),(5,2),(2,6),(1,6),(7,9),(9,8),(8,10),(7,10)):
    guirlande(p,mats[i],mats[j],1.98)
p.draw('Guirlandes',0,0,0)
for x,d,w in ((-10.6,-18.2,34.),(-5.4,-18.,30.),(-11.6,-25.4,30.),(-5.2,-25.6,26.),(-10.6,-32.4,34.),(-6.6,-32.6,30.),(-9.4,-42.4,36.),(-4.6,-42.4,32.),(-7.6,-38.8,26.)):
    lampes.append(((x,d,1.72),w))
for x,d,z,w in ((14.6,-19.4,1.5,24.),(19.6,-19.,1.5,20.),(15.4,-26.4,1.5,24.),(20.4,-26.,1.5,20.),(15.,-33.8,1.5,24.),(-20.,-27.8,1.5,26.),(-26.,-28.4,1.5,24.),(-19.,-21.2,1.5,20.),(7.4,-21.,1.3,16.),(7.8,-28.4,1.3,16.),(12.,7.2,1.4,20.),(16.4,7.7,1.4,20.),(21.4,8.6,1.4,20.),
                (26.5,9.4,1.4,18.),(8.2,17.6,1.2,12.),(11.8,14.4,1.4,14.),(17.,15.2,1.4,14.),(22.6,16.,1.4,14.),(14.4,20.6,1.6,14.),(20.,21.4,1.6,14.),(26.,19.4,1.6,14.),(17.6,26.4,1.8,14.),(24.6,25.8,1.8,14.),(11.,25.8,1.8,14.)):
    lampes.append(((x,d,z),w))
# --- Houses of the near bank -------------------------------------------------------------------------------------------
group('17  •  Quartier du cours')
VERRES = ('Toile rouge','Toile verte','Toile jaune','Toile bleue','Toile orange')
fil_ = Random(47)


def toit_terrasse(p, q, w, l, h):
    """Life on a flat roof: the stair house at the back, flower boxes along the parapet, a parasol or a pergola, tables, loungers, tubs."""
    r = Cadre(q,0,0,h+.035)
    c = fil_.choice((-1,1))
    r.block(c*(w/2-.52),l/2-.46,.36,.72,.62,.72,'Crépi crème')
    r.block(c*(w/2-.52),l/2-.46,.74,.82,.72,.05,'Zinc patiné')
    plat(r,c*(w/2-.52)-.08*c,l/2-.78,0.,.26,.56,'Vitre allumée')
    for k in range(round((w-.3)/.62)):              # boxes along the front and one side
        u = -w/2+.42+k*.62
        bac(p,r,u,-l/2+.2,.54,fil_.choice(((ROUGE,ROSE,BLANC),(JAUNE,ORANGE),(LILAS,ROSE,BLANC),(ROUGE,JAUNE))),0.,fil_.choice(('Bois','Bois gris','9a5b3f')),.17,.18,13,.082)
    for k in range(round((l-1.1)/.6)):
        bac(p,r,-c*(w/2-.2),-l/2+.72+k*.6,.52,(ROSE,BLANC,GRENAT) if k%2 else (ROUGE,JAUNE,BLANC),pi/2,'Bois',.17,.18,12,.082)
    ton, genre = fil_.choice(VERRES), fil_.random()
    if genre < .62:
        n = 2 if w > 2.3 and l > 2. else 1
        for k in range(n):
            u, v = (k-(n-1)/2)*1.12-.06*c, -.18+.25*(k%2)-.1*l/2
            parasol(p,*r.lieu(u,v,0.),ton,.62,1.02,8)
            table(p,*r.lieu(u,v,0.),fil_.uniform(0,3),fil_.choice((2,3,4)),1.28)
    elif genre < .82:                               # a pergola with vines
        for u in (-.62,.62):
            for v in (-.42,.42):
                r.block(u,v,.45,.05,.05,.9,'Bois')
            r.block(u,0,.92,.06,1.05,.05,'Bois')
        for k in range(7):
            r.block(0,-.45+.15*k,.965,1.45,.035,.035,'Bois')
        for k in range(9):
            x, d, z = r.lieu(fil_.uniform(-.6,.6),fil_.uniform(-.42,.42),.98)
            touffe(xyz(x,d,z),.2,.1,vert.choice((TILLEUL,CHENE)),7,.9)
        table(p,*r.lieu(0,0,0.),.4,4,1.28)
    else:
        for k in (-1,1):                            # deck chairs
            g = Cadre(r,.42*k-.1*c,-.15,0.,.15*k)
            g.block(0,.1,.13,.34,.62,.04,fil_.choice(('Toile rouge','Toile bleue','Toile jaune')))
            g.face([(-.17,.4,.15),(.17,.4,.15),(.17,.62,.42),(-.17,.62,.42)],'Toile')
            g.face([(.17,.41,.14),(-.17,.41,.14),(-.17,.63,.41),(.17,.63,.41)],'Toile')
        parasol(p,*r.lieu(-.1*c,.22,0.),ton,.55,.98,8)
    x, d, z = r.lieu(-c*(w/2-.36),l/2-.34,0.)
    p.vertical(x,d,z,z+.24,.13,'9a5b3f',.17,8)
    buisson(x,d,z+.2,.3,n=7)


def maisons(p, ligne, s0, s1, o, seed, etages=(2,2,3), s=.6, large=(2.1,2.9), fond=(2.3,2.7), terrasses=.6, formes=('croupe','pans','mansarde'), vide=0., ou=None, fronts=(0,1,2,3), **look):
    """Houses near the viewer: balconies, flower boxes, awnings, and a garden on many a roof."""
    r, at, avant = Random(seed), s0, None
    while at < s1:
        w, l, n = r.uniform(*large), r.uniform(*fond), r.choice(etages)
        x, d, a = ligne.a(at+w/2,o+l/2)
        at += w+.02
        if r.random() < vide or ou and not ou(x,d) or not plan.fits(x,d,w-.08,l-.14,a):
            continue
        plan.reserve(x,d,w,l,a,fixed=True)
        avant = r.choice([c for c in ('Crépi crème','Crépi ocre','Crépi rose','Crépi jaune','Crépi abricot','Crépi blanc','Crépi vert','Crépi gris') if c != avant])
        plate = r.random() < terrasses
        q = maison(p,x,d,0.,a,w,l,n,avant,s=s,soin=2,travee=.62,fronts=fronts,forme='terrasse' if plate else r.choice(formes),volet=r.choice(VOLETS) if r.random() < .75 else None,
                   fleuri=.45,rail=.38,**dict(dict(boutique=.75),**look))
        if plate:
            toit_terrasse(p,q,w,l,n*s+.06)


p = city_parts()                                    # along the avenue, on the inside of its bend
maisons(p,RETOUR,RETOUR.pres(7.4,-10.6),RETOUR.pres(1.9,-19.6),3.15,71,(2,2),terrasses=.85)
maisons(p,RETOUR,RETOUR.pres(1.2,-20.4),RETOUR.pres(3.2,-38.6),3.15,72,(2,3,2),terrasses=.7)
maisons(p,RETOUR,RETOUR.pres(4.6,-40.8),RETOUR.pres(19.,-59.),3.15,73,(2,2,3),terrasses=.85)
p.draw('Maisons du cours',0,0,0)
planter('Maisons du cours')
droite = lambda x,d: visible(x,d,2.) and COURS.ecart(x,d)[0] < -7.2
for i,(d,x0,n) in enumerate(((-18.6,11.2,(3,3,4)),(-25.4,12.4,(3,3,2)),(-32.6,12.4,(2,3,3)),(-40.4,14.6,(2,2,3)))):
    p = city_parts()                                # three rows of side streets on the right, their fronts to the viewer
    maisons(p,Ligne([(x0,d),(x0+8.,d+.5),(x0+22.,d+2.2)]),0.,20.,0.,80+i,n,terrasses=.45,formes=('croupe','pans','croupe','mansarde'),ou=droite,vide=.06)
    p.draw(f'Rues à droite • {i+1}',0,0,0)
gauche = lambda x,d: visible(x,d,2.)
for i,(d,x1,n) in enumerate(((-19.6,-15.4,(3,4,3)),(-26.8,-16.,(3,3,4)),(-37.4,-20.6,(2,2,3)))):
    p = city_parts()                                # and on the left of the market
    maisons(p,Ligne([(x1-18.,d-1.4),(x1-9.,d-.4),(x1,d)]),.0,17.6,0.,90+i,n,terrasses=.5,formes=('croupe','pans','croupe','mansarde'),ou=gauche)
    p.draw(f'Rues à gauche • {i+1}',0,0,0)
planter('Toits')
# --- The Jardin de Ville, squares and trees ----------------------------------------------------------------------------
group('18  •  Jardin de Ville')
JARDIN = (19.4,-5.6,.2)                             # beside the lower station, inside the bend of the avenue
sable, pre = city_parts(), city_parts()


def champ(p, q, u0, u1, v0, v1, z, m, pas=1.4):
    """A flat field in the frame q, in cells of about pas."""
    us, vs = (np.linspace(a,b,max(2,round((b-a)/pas)+1)) for a,b in ((u0,u1),(v0,v1)))
    for a,b in zip(us,us[1:]):
        for c,e in zip(vs,vs[1:]):
            p.face([q.lieu(float(u),float(v),z) for u,v in ((a,c),(b,c),(b,e),(a,e))],m)


def haie(p, q, points, h=.22, b=.16):
    """A clipped hedge of box."""
    barre(q,[(u,v,.02) for u,v in points],b,h,'Buis')


p = city_parts()
q = Cadre(p,*JARDIN[:2],0.,JARDIN[2])
champ(sable,q,-5.6,6.6,-4.2,4.,.03,'Gravier')
for su in (-1,1):                                   # four lawns round a bed of flowers
    for sv in (-1,1):
        u0, u1, v0, v1 = *sorted((su*.75+(.4 if su > 0 else 0),su*4.9+(1. if su > 0 else 0.))), *sorted((sv*.6,sv*3.5))
        champ(pre,q,u0,u1,v0,v1,.05,'Pelouse')
        haie(p,q,[(u0+.1,v0+.1),(u1-.1,v0+.1),(u1-.1,v1-.1),(u0+.1,v1-.1),(u0+.1,v0+.22)],.17,.13)
        for i in range(26):
            t = (i+.5)/26
            massif(*q.lieu(u0+.45+(u1-u0-.9)*t,(v0 if sv > 0 else v1)+sv*.38,.06),.17,((ROUGE,JAUNE),(LILAS,BLANC),(ROSE,BLANC),(ORANGE,JAUNE))[(i//5+su+sv)%4],4)
r = Cadre(q,.2,0.)
lathe(r,0,0,[(.0,.95),(.16,.95),(.16,.86)],'Pierre claire',20)
for i in range(60):
    a, w = i*2.4, .8*sqrt((i+.5)/60)
    fleur(*r.lieu(w*cos(a),w*sin(a),.17+.12*(1-w)),(ROUGE if w < .3 else JAUNE if w < .55 else LILAS),.1)
k = Cadre(q,-2.9,2.1)                               # the bandstand
lathe(k,0,0,[(0.,.98),(.34,.98),(.34,.92)],'Pierre claire',8,pi/8)
for i in range(8):
    a = pi/8+i*tau/8
    k.vertical(.86*cos(a),.86*sin(a),.34,1.42,.03,'Laque verte',.026,6)
    b = a+tau/8
    k.tube((.86*cos(a),.86*sin(a),.56),(.86*cos(b),.86*sin(b),.56),.014,'Laque verte',n=4)
    k.tube((.86*cos(a),.86*sin(a),1.36),(.86*cos(b),.86*sin(b),1.36),.03,'Laque verte',n=4)
lathe(k,0,0,[(1.42,1.08),(1.47,1.08),(1.75,.56),(1.95,.16),(2.05,.13),(2.16,.0)],'Zinc',8,pi/8)
p.draw('Kiosque et parterres',0,0,0)
p = city_parts()
for u,v,t,n in ((-.4,-1.8,0.,2),(2.6,-.15,0.,1),(-2.4,-.15,0.,2),(4.4,.3,pi,0),(.55,2.1,pi/2,1),(-1.4,.45,pi,1)):
    x, d, z = q.lieu(u,v,.03)
    banc(p,x,d,z,JARDIN[2]+t,n,1.15)
for u,v,w in ((-.35,-3.9,14.),(6.3,.1,0.),(-5.3,.1,14.),(.6,3.8,0.)):
    lanterne(p,*q.lieu(u,v,.03),1.35,w)
p.draw('Bancs du jardin',0,0,0)
for u,v,h,ton in ((-4.4,-2.9,2.6,TILLEUL),(-2.9,-3.,2.3,CHARME),(3.,-3.,2.5,TILLEUL),(5.6,-2.8,2.8,CHENE),(5.5,2.9,2.7,TILLEUL),(3.1,3.,2.4,CHARME),(1.9,1.7,2.,CHENE),(-4.6,.95,2.4,TILLEUL),(4.3,-1.4,2.1,CHARME)):
    arbre(*q.lieu(u,v,.03),h*vert.uniform(.92,1.08),ton,1.05,26,9)
# A square with a pitch for boules under plane trees, at the lower left.
champ(sable,Cadre(sable),-20.6,-15.3,-35.4,-31.6,.03,'Gravier')
champ(pre,Cadre(pre),-24.,-15.,-52.,-37.,.045,'Pelouse')
p = city_parts()
for a,b,c,e in ((-20.6,-15.3,-35.4,-31.6),):
    barre(p,[(a,c,.0),(b,c,.0),(b,e,.0),(a,e,.0),(a,c+.1,.0)],.09,.12,'Bois')
for i,(x,d) in enumerate(((-19.4,-33.2),(-18.2,-34.3),(-17.1,-32.7),(-16.4,-34.1),(-19.9,-34.5))):
    debout(p,x,d,.03,VETEMENTS[i*2%10],.5)
for x,d in ((-17.9,-33.4),(-17.6,-33.7),(-17.75,-33.15),(-18.3,-33.6),(-17.4,-33.3)):
    lathe(p,x,d,[(.03,.02),(.05,.045),(.075,.05),(.1,.045),(.12,.0)],'Argent',8)
for x,d,t,n in ((-18.6,-31.2,0.,2),(-16.4,-31.2,0.,1),(-15.3,-40.4,-pi/2,2),(-15.3,-43.2,-pi/2,1),(-21.,-33.4,pi/2,1)):
    banc(p,x,d,.03,t,n,1.3)
for i,(x,d,tons) in enumerate(((-17.8,-40.8,(ROUGE,JAUNE,BLANC)),(-17.3,-43.2,(LILAS,ROSE,BLANC)),(-16.6,-48.2,(ORANGE,JAUNE,ROUGE)))):
    lathe(p,x,d,[(.02,.98),(.12,.98),(.12,.92)],'Pierre claire',18)
    for j in range(56):
        b, w = j*2.4, .86*sqrt((j+.5)/56)
        fleur(x+w*cos(b),d+w*sin(b),.12+.14*(1-w),tons[0 if w < .4 else 1 if w < .66 else 2],.12)
p.draw('Boulodrome',0,0,0)
for x,d,r in ((-15.6,-46.6,.5),(-18.9,-38.4,.45),(-19.2,-45.4,.5),(-15.7,-51.,.5)):
    buisson(x,d,.04,r)
for x,d,h in ((-20.9,-35.6,3.1),(-15.,-36.2,2.8),(-14.7,-31.,2.7),(-14.3,-26.2,2.6),(-14.3,-21.6,2.5),(-14.2,-17.4,2.4),(-17.2,-45.9,2.9),(-13.,-45.,2.7),(-19.6,-42.4,3.1),(-16.3,-38.4,2.7),(-21.,-47.,3.)):
    arbre(x,d,.03,h*vert.uniform(.94,1.06),PLATANE if d < -30. else TILLEUL,1.,28,9)
# The garden inside the block on the right: lawns, a path, vegetable beds, a swing and washing on the line.
INTERIEUR = Cadre(pre,7.6,-24.6,0.,.12)
champ(pre,INTERIEUR,-2.4,2.9,-6.2,6.6,.045,'Pelouse')
Isable = Cadre(sable,7.6,-24.6,0.,.12)
champ(sable,Isable,-3.2,-2.4,-6.2,6.6,.03,'Gravier')
champ(sable,Isable,2.9,3.6,-6.2,6.6,.03,'Gravier')
p = city_parts()
q = Cadre(p,7.6,-24.6,0.,.12)
for i in range(4):                                  # raised beds
    q.block(1.7,-5.2+1.05*i,.12,1.7,.7,.16,'Bois')
    for j in range(16):
        fleur(*q.lieu(.98+.096*j,-5.2+1.05*i+vert.uniform(-.24,.24),.2),(BLANC,JAUNE,ROUGE,ORANGE)[i] if j%3 == 0 else 0,.1)
        x, d, z = q.lieu(1.+.095*j,-5.2+1.05*i+vert.uniform(-.2,.2),.2)
        if j%2:
            touffe(xyz(x,d,z),.1,.08,(1,2,3,4),4,1.)
for s in (-1,1):                                    # the swing
    for t in (-1,1):
        q.tube((-1.3+.55*s,2.2+.3*t,.04),(-1.3+.55*s,2.2,.95),.022,'Laque rouge',n=5)
q.tube((-1.9,2.2,.95),(-.7,2.2,.95),.025,'Laque rouge',n=5)
for u in (-1.55,-1.05):
    for e in (-.07,.07):
        q.tube((u+e,2.2,.95),(u+e,2.2,.3),.006,'Fonte',n=3)
    q.block(u,2.2,.29,.2,.1,.025,'Bois')
assis(q,-1.05,2.2,.3,'Toile rouge',.32)
for i in range(2):                                  # washing
    v = 4.6+.9*i
    for u in (.2,2.4):
        q.vertical(u,v,0.,.9,.02,'Bois gris',n=5)
    q.tube((.2,v,.84),(2.4,v,.84),.007,'Fonte',n=3)
    for j in range(5):
        u, m = .48+.4*j, ('Toile','Toile bleue','Toile','Toile rouge','Toile jaune')[(j+2*i)%5]
        for f in ([(u-.15,v-.008,.46),(u+.15,v-.008,.46),(u+.15,v-.008,.84),(u-.15,v-.008,.84)],):
            q.face(f,m)
            q.face([(a_,v+.008,c_) for a_,_,c_ in f][::-1],m)
banc(p,*q.lieu(-2.1,-2.6,.04),.12-pi/2,2,1.15)
banc(p,*q.lieu(-2.1,.2,.04),.12-pi/2,1,1.15)
p.draw('Jardin intérieur',0,0,0)
for u,v,h,ton in ((-1.5,-5.,2.4,CHARME),(-1.2,-1.2,2.7,TILLEUL),(1.6,.4,2.2,CHENE),(-1.6,5.4,2.5,TILLEUL),(1.9,2.7,2.,CHARME),(3.3,-1.7,2.2,TILLEUL),(3.3,5.4,2.4,TILLEUL)):
    arbre(*q.lieu(u,v,.03),h*vert.uniform(.94,1.06),ton,1.05,28,9)
for u,v,r in ((.6,-1.7,.45),(2.6,1.4,.4),(-2.1,3.6,.4),(2.5,-1.1,.42),(.2,6.2,.45),(-2.,-3.8,.36)):
    buisson(*q.lieu(u,v,.03),r)
# Planters and a round bed where the promenade meets the avenue at the bottom.
p = city_parts()
for x,d,k in ((.4,-43.4,1.),(-13.4,-40.9,.9)):
    lathe(p,x,d,[(.0,1.12*k),(.22,1.12*k),(.22,1.02*k)],'Pierre claire',20)
    for i in range(70):
        a, w = i*2.4, .98*k*sqrt((i+.5)/70)
        fleur(x+w*cos(a),d+w*sin(a),.2+.16*(1-w/k),(ROUGE if w < .4*k else JAUNE if w < .72*k else ROSE),.13)
    arbre(x,d,.2,2.,CHARME,.9,24,9)
for x,d,t in ((-1.7,-42.2,.5),(2.4,-45.4,.6),(.8,-46.2,.1)):
    banc(p,x,d,.03,t,2,1.35)
q = Cadre(p,-13.2,-48.4,.0,.2,1.35)                   # a round pavilion that sells flowers and papers
lathe(q,0,0,[(0.,.52),(.1,.52),(.1,.46),(.95,.46)],'Laque verte',8,pi/8)
lathe(q,0,0,[(.36,.47),(.84,.47)],'Vitrine',8,pi/8,caps=False)
lathe(q,0,0,[(.95,.66),(1.02,.68),(1.2,.3),(1.42,.12),(1.5,.0)],'Zinc',8,pi/8)
p.draw('Kiosque du cours',0,0,0)
sable.draw('Gravel',0,0,0)
pre.draw('Continuous park',0,0,0)

# Plane trees on the promenade, lindens along the avenue.
p = city_parts()
for i,s in enumerate(np.arange(PRES.pres(-44.,-17.4),PRES.pres(1.2,-7.6),3.7)):
    x, d, a = PRES.a(float(s),-2.3)
    if -8.4 < x < -.8 and i%2:                      # a gap, so that the river stays open
        continue
    arbre(x,d,.03,vert.uniform(2.3,2.75),PLATANE,1.08,28,9)
    x, d, a = PRES.a(float(s)+1.85,-1.35)
    banc(p,x,d,.035,a+pi,i%3 if i%3 < 3 else 0,1.12)
    if i%2 == 0:
        lanterne(p,*PRES.a(float(s)+1.2,-.5)[:2],.035,1.45,18. if i%4 == 0 or -9. < x < 3. else 0.)
for i,s in enumerate(np.arange(S(8.4,-45.),S(24.,5.8),4.4)):
    x, d, a = COURS.a(float(s),-2.5)
    arbre(x,d,.03,vert.uniform(1.75,2.1),TILLEUL if i%3 else CHARME,.92,22,9)
for s in np.arange(S(-.6,-25.),S(7.4,-10.4),4.6):
    x, d, a = COURS.a(float(s),4.5)
    arbre(x,d,.02,vert.uniform(1.7,2.),TILLEUL,.9,22,9)
p.draw('Bancs et lanternes du quai',0,0,0)
planter('Quai et jardin')
# --- Cafés, cyclists, cars, people --------------------------------------------------------------------------------------
group('19  •  Cafés')
vie = Random(2025)


def cafe(p, places, ton, k=1.3, bacs=()):
    """Tables under parasols, and flower boxes round them: (x, d, number of guests)."""
    for i,(x,d,n) in enumerate(places):
        table(p,x,d,.03,vie.uniform(0,3),n,k)
        if i%2 == 0 or n > 2:
            parasol(p,x,d,.03,ton if isinstance(ton,str) else ton[i%len(ton)],.56*k,.88*k,8)
    for x,d,w,t,tons in bacs:
        bac(p,Cadre(p,x,d,.03,t),0,0,w,tons,0.,'Bois',.26,.28,round(w*22),.1)


p = city_parts()
cafe(p,[(-10.9,-41.2,2),(-8.9,-40.8,4),(-6.9,-41.3,2),(-4.9,-40.7,4),(-3.,-41.4,2),(-10.,-43.6,4),(-7.9,-43.4,2),(-5.9,-43.8,4),(-3.8,-43.6,2),(-9.,-46.2,4),(-6.8,-46.2,2),(-4.6,-46.,4)],('Toile rouge','Toile jaune','Toile rouge'),1.42,
     [(-9.9,-39.4,2.6,0.,(ROUGE,JAUNE,BLANC)),(-6.9,-39.4,2.6,0.,(ROSE,LILAS,BLANC)),(-3.9,-39.4,2.2,0.,(ROUGE,ORANGE,JAUNE)),(-12.4,-41.2,2.8,pi/2,(ROSE,BLANC,GRENAT)),(-12.4,-45.,2.8,pi/2,(ROUGE,JAUNE,BLANC))])
cafe(p,[(-28.+1.75*i,-29.+.5*(i%2),(2,4,2,3)[i%4]) for i in range(7)],('Toile verte','Toile jaune'),1.25)
cafe(p,[(12.6+1.8*i,-20.5+.12*i,(2,3,2,4)[i%4]) for i in range(6)],('Toile bleue','Toile'),1.2)
cafe(p,[(14.2+1.75*i,-27.6+.12*i,(2,4,2)[i%3]) for i in range(5)],('Toile rouge','Toile orange'),1.2)
p.draw('Cafés',0,0,0)
planter('Cafés')

group('20  •  Rues')
p = city_parts()
for i,(x,d,sens) in enumerate(((-1.6,-39.6,1),(-4.1,-32.8,1),(-4.3,-27.,-1),(-3.2,-20.6,1),(1.2,-13.2,-1),(3.9,-9.,1),(7.3,-1.7,1),(3.6,-44.6,-1))):
    x, d, a = COURS.a(S(x,d),3.28 if sens > 0 else 3.62)
    velo(p,x,d,.04,a+(0. if sens > 0 else pi),('Laque jaune','Laque rouge','Laque jaune','Laque bleue')[i%4],VETEMENTS[(3*i+1)%10],1.5 if d < -25 else 1.35)
for i in range(9):                                  # yellow bicycles for hire at the edge of the market
    x, d, a = COURS.a(S(-4.6,-34.)+.36*i,4.55)
    velo(p,x,d,.02,a+pi/2+.12,'Laque jaune',None,1.35)
for i in range(6):
    x, d, a = PRES.a(PRES.pres(3.2,-5.4)+.34*i,-2.5)
    velo(p,x,d,.02,a+pi/2-.1,'Laque jaune',None,1.2)
p.draw('Vélos',0,0,0)
LAQUES = ('Laque blanche','Laque rouge','Laque bleue','Argent','Laque verte','Sombre','Laque jaune')
for i,(s,o,sens) in enumerate(((S(12.4,-50.2),2.5,-1),(S(-.3,-24.6),1.62,1),(S(1.4,-19.4),2.5,-1),(S(5.6,-12.4),1.62,1),(S(9.6,-6.),2.5,-1),(S(12.6,1.2),1.62,1),(S(18.,4.4),2.5,-1),(S(22.4,5.6),1.62,1),(S(27.,6.4),2.5,-1))):
    x, d, a = COURS.a(s,o)
    k = 1.42 if d < -25. else 1.3
    saloon('Auto',x,d,.03-tyre_offset(k),k,a+(0. if sens > 0 else pi),LAQUES[(3*i+1)%7])
for u,v,r in ((-1.3,-.3,0.),(1.1,.3,pi)):
    x, d, z = PONT.lieu(u,v,chaussee(u))
    saloon('Auto',x,d,z-tyre_offset(1.),1.,PONT.turn+r,LAQUES[(2 if r else 1)])
for x in (-30.,-27.6,-20.4,-18.,-16.2):
    x, d, a = LOIN.a(LOIN.pres(x,7.),.78)
    saloon('Auto',x,d,-tyre_offset(1.),1.,a,vie.choice(LAQUES))
p = city_parts()
for x in np.arange(-40.,3.,4.4):                    # lamps on the far bank
    x, d, a = LOIN.a(LOIN.pres(float(x),6.),.34)
    lanterne(p,x,d,.02,1.05,13. if -22. < x < 3.4 else 0.)
for i,s in enumerate(np.arange(PRES.pres(7.9,8.),PRES.pres(3.,28.),3.4)):
    x, d, a = PRES.a(float(s),-.5)
    lanterne(p,x,d,.02,1.05,12. if i%2 == 0 else 0.)
p.draw('Lanternes',0,0,0)

group('21  •  Passants')
gens = list(clients)
for d,x0,x1 in ((-14.6,-13.,-1.8),(-18.4,-13.2,-3.4),(-22.,-13.4,-10.4),(-22.,-5.2,-4.),(-25.6,-13.2,-5.2),(-29.2,-13.,-5.6),(-32.8,-12.8,-5.8),(-36.2,-12.8,-5.4),(-39.,-12.6,-2.6)):
    x = x0
    while x < x1:
        gens.append((x,d+vie.uniform(-.3,.3),.02,vie.choice((1,2,2,3))))
        x += vie.uniform(1.8,3.4)
strollers('Au marché',21,gens,VETEMENTS,.5)
strollers('Sur le cours',22,[(*COURS.a(S(x,d),o)[:2],.035,n) for x,d,o,n in ((4.4,-40.4,-2.,2),(1.4,-36.4,-2.1,3),(-.2,-32.,-2.1,2),(-.4,-28.,-2.6,3),(.6,-19.6,-2.2,2),(2.6,-17.2,-2.4,2),(5.4,-13.4,-2.,3),(8.,-9.2,-2.6,2),(9.8,-5.,-2.2,2),
           (11.6,-1.,-2.3,3),(14.,2.6,-2.,2),(17.8,4.4,-2.4,2),(22.,5.6,-2.2,3),(27.,6.4,-2.,2),(-.4,-27.4,0.,2),(-.4,-27.,4.4,3),(12.6,1.4,3.9,3),(16.6,4.,3.8,2),(20.4,5.2,3.7,3),(25.,6.2,3.8,2),(29.4,7.,3.7,2),(9.2,-46.,-2.2,2),(13.,-50.,-2.,2))],VETEMENTS,.47)
strollers('Sur la promenade',23,[(*PRES.a(PRES.pres(x,-10.),-vie.uniform(.6,1.4))[:2],.035,vie.choice((1,2,2,3))) for x in np.arange(-34.,7.,2.6)]+[(*PRES.a(PRES.pres(x,d),-.8)[:2],.035,n) for x,d,n in ((7.9,8.6,2),(7.4,12.6,2),(6.4,17.4,3),(5.4,21.,2),(4.,25.,2))],VETEMENTS,.44)
strollers('Au jardin',24,[(*Cadre(city_parts(),*JARDIN[:2],0.,JARDIN[2]).lieu(u,v)[:2],.035,n) for u,v,n in ((-.1,-2.6,3),(.1,-1.3,2),(3.4,0.,2),(-3.,0.,3),(5.4,-.1,2),(.2,2.7,2),(-1.7,2.,3),(-5.2,-1.,2),(.2,-4.,2))],VETEMENTS,.44)
strollers('En face',25,[(*LOIN.a(LOIN.pres(x,6.),vie.uniform(.45,.85))[:2],.02,vie.choice((1,2,3))) for x in np.arange(-32.,3.,2.3)],VETEMENTS,.35)
strollers('Sur les ponts',26,[(*PONT.lieu(u,v)[:2],chaussee(u)+.045,n) for u,v,n in ((-1.9,-.8,2),(-.2,-.8,3),(1.5,-.8,2),(-1.,.8,2),(.9,.8,2))]+[(*PASSERELLE.lieu(u,v)[:2],planches(u)+.005,n) for u,v,n in ((-1.5,.1,2),(-.4,-.1,2),(.7,.08,3),(1.7,-.08,1))],VETEMENTS,.36)
strollers('Au fort',27,[(*F.lieu(u,v)[:2],FORT+w,n) for u,v,w,n in ((-2.4,-.9,.1,2),(-1.4,-1.05,.1,2),(-.35,-1.5,.1,3),(.6,-1.05,.1,2),(-2.2,.2,1.13,2),(-.6,-.2,1.13,2),(.5,.4,1.13,2))]+[(*way.a(s)[:2],float(way.z(s))+.03,2) for way,s in ((LACETS[0],1.6),(LACETS[1],3.),(LACETS[2],1.4),(LACETS[2],4.8),(LACETS[3],1.2),(LACETS[3],3.7),(FLANCS[1],1.6))],VETEMENTS,.33)
strollers('En ville',28,[(x,d,.02,n) for x,d,n in ((12.8,-22.6,2),(16.4,-22.4,3),(20.4,-22.,2),(13.,-29.8,2),(17.,-29.6,2),(21.,-29.,3),(-18.,-29.8,2),(-22.4,-30.2,3),(-26.4,-30.6,2),(-18.4,-23.2,2),(-24.,-23.6,2),(10.4,5.4,3),(11.6,6.8,2),(8.6,7.2,2),(9.4,3.,2),(-10.6,-47.6,2),(-2.2,-44.8,2))],VETEMENTS,.48)

group('22  •  Sur l’eau')


def aviron(p, x, d, a, n=8, L=4.4, tone='Laque blanche', k=1.):
    """A rowing shell with its crew, the blades in the water."""
    q = Cadre(p,x,d,EAU,a,k)
    coupes = [(L/2,.015,.07),(.36*L,.06,.075),(.1*L,.09,.08),(-.3*L,.085,.075),(-.42*L,.05,.07),(-.5*L,.015,.07)]
    for (u,b,h),(u1,b1,h1) in zip(coupes,coupes[1:]):
        for s in (-1,1):
            f = [(u,0,-.04),(u1,0,-.04),(u1,s*b1,h1),(u,s*b,h)]
            q.face(f if s < 0 else f[::-1],tone)
        q.face([(u,-b,h),(u,b,h),(u1,b1,h1),(u1,-b1,h1)][::-1],'Bois')
    pas = .74*L/(n+1)
    for i in range(n+1):
        u, m = .36*L-pas*(i+.5), 'Toile rouge' if i < n else 'Laque blanche'
        q.vertical(u,0,.07,.24,.055,m,.07,6)
        q.vertical(u,0,.24,.33,.034,'Peau',.042,6)
        q.vertical(u,0,.31,.35,.044,sort.choice(CHEVEUX),.03,6)
        if i == n:
            break
        s = 1 if i%2 else -1
        q.tube((u,s*.05,.2),(u-.14,s*.13,.15),.02,'Peau',n=4)
        q.tube((u-.14,s*.08,.15),(u-.24,s*.86,.02),.012,'Bois',n=4)
        f = [(u-.24,s*.82,.012),(u-.28,s*1.02,.012),(u-.22,s*1.02,.05),(u-.2,s*.82,.05)]
        q.face(f,'Laque rouge')
        q.face(f[::-1],'Laque rouge')


def kayak(p, x, d, a, tone, k=1.25):
    q = Cadre(p,x,d,EAU,a,k)
    coupes = [(.62,.01,.09),(.4,.075,.07),(0.,.115,.06),(-.4,.08,.07),(-.6,.01,.09)]
    for (u,b,h),(u1,b1,h1) in zip(coupes,coupes[1:]):
        for s in (-1,1):
            f = [(u,0,-.04),(u1,0,-.04),(u1,s*b1,h1),(u,s*b,h)]
            q.face(f if s < 0 else f[::-1],tone)
            f = [(u,0,h+.05),(u,s*b,h),(u1,s*b1,h1),(u1,0,h1+.05)]
            q.face(f if s < 0 else f[::-1],tone)
    q.vertical(-.06,0,.08,.27,.06,'Toile orange',.075,6)
    q.vertical(-.06,0,.27,.37,.038,'Peau',.046,6)
    lathe(q,-.06,0,[(.34,.055),(.39,.05),(.42,.0)],'Laque rouge',7)
    q.tube((.1,-.42,.12),(.06,.42,.34),.012,'Bois gris',n=4)
    for s,z in ((-1,.12),(1,.34)):
        f = [(.1-.02*(s > 0)-.02,s*.36,z-.05),(.1-.02*(s > 0)-.02,s*.52,z-.05),(.1-.02*(s > 0)-.02,s*.52,z+.05),(.1-.02*(s > 0)-.02,s*.36,z+.05)]
        q.face(f,tone)
        q.face(f[::-1],tone)


BATEAUX = [(-3.6,-4.4,.13,4.4),(-15.6,-1.6,pi+.05,4.4),(3.4,-1.2,.55,1.5),(-9.2,-8.2,.2,1.5),(-10.9,-7.2,.12,1.5),(-24.,-7.4,.05,1.5)]
p = city_parts()
for i,(x,d,a,l) in enumerate(BATEAUX):
    if l > 2.:
        aviron(p,x,d,a,8,4.4,('Laque blanche','Laque bleue')[i%2],1.)
    else:
        kayak(p,x,d,a,('Laque rouge','Laque jaune','Laque verte','Laque bleue')[i%4])
for x,d,a in ((-6.,1.9,.4),(-6.6,2.2,.7),(-7.1,1.7,.2),(1.6,2.,-.4),(-13.6,-9.9,.6),(-13.,-10.2,.3)):          # ducks
    q = Cadre(p,x,d,EAU,a,1.25)
    lathe(q,0,0,[(-.01,.03),(.02,.06),(.05,.065),(.075,.03),(.085,.0)],'7d6a55',8)
    q.tube((.05,0,.05),(.08,0,.12),.02,'2f6b52',tip=.022,n=5)
    q.tube((.09,0,.125),(.135,0,.118),.011,'Laque jaune',tip=.006,n=4)
p.draw('Aviron et kayaks',0,0,0)

# Tables before the old town, tubs and bicycles at the lower station.
group('19  •  Devant la vieille ville')
p = city_parts()
for i,(x,d) in enumerate(((13.1,7.7),(14.2,7.8),(15.4,7.9),(19.6,8.5),(20.8,8.6),(22.,8.8),(25.4,9.4),(26.6,9.6))):
    table(p,x,d,.02,vie.uniform(0,3),(2,3,2,4)[i%4],1.)
    if i%2 == 0:
        parasol(p,x,d,.02,VERRES[(i//2)%5],.52,.82,8)
for x,d,t in ((7.75,7.25,CAP),(8.35,7.05,CAP),(11.9,8.3,0.),(12.3,6.5,.4),(17.4,7.7,.1),(23.6,8.6,.15)):
    bac(p,Cadre(p,x,d,.02,t),0,0,.8,((ROUGE,BLANC),(ROSE,LILAS,BLANC),(JAUNE,ORANGE))[int(x)%3],0.,'Pierre claire',.2,.24,16,.085)
for i in range(5):
    velo(p,10.7+.3*i,6.35+.1*i,.02,pi/2+.3,('Laque jaune','Laque bleue','Laque jaune','Laque rouge','Laque jaune')[i],None,1.05)
p.draw('Terrasses de la vieille ville',0,0,0)
for x,d,h in ((11.55,7.35,1.5),(17.9,7.9,1.45),(24.4,8.9,1.5),(29.6,9.6,1.5)):
    arbre(x,d,.02,h,TILLEUL,.86,18,8)
planter('Vieille ville')
# --- The woods on the spur --------------------------------------------------------------------------------------------
group('25  •  Bois')


def bois(x0, x1, d0, d1, vaut, essais, h0, h1, ecart=.45, n=5, masses=4):
    """Trees at random places that vaut allows, no two crowns inside each other. vaut gives their height as a share."""
    x, d = (np.array([vert.uniform(a,b) for _ in range(essais)]) for a,b in ((x0,x1),(d0,d1)))
    part, z, grille = vaut(x,d), mont(x,d), {}
    for a,b,c,ok in zip(x,d,z,part):
        if ok <= 0:
            continue
        h = vert.uniform(h0,h1)*float(ok)
        i, j = int(a//1.2), int(b//1.2)
        if any(hypot(a-e,b-f) < ecart*(h+g)/2+.1 for p_ in (-1,0,1) for q_ in (-1,0,1) for e,f,g in grille.get((i+p_,j+q_),())):
            continue
        grille.setdefault((i,j),[]).append((a,b,h))
        if vert.random() < .12:
            sapin(float(a),float(b),float(c),1.3*h)
        else:
            arbre_du_bois(float(a),float(b),float(c),h,vert.choice((CHENE,CHENE,TILLEUL,CHARME)),1.12,n,masses if b < 19. else 3)


def loin_des_chemins(x, d):
    return np.min([np.abs(way.ecart(x,d)[0]) for way in CHEMINS],axis=0)


def boise(x, d):
    """Where trees stand on the spur, and how tall: none in the fort, few and low between its walls, few on the cliffs."""
    z, (e, s) = mont(x,d), FAITE.ecart(x,d)
    raide = np.hypot(mont(x+.2,d,0.)-mont(x-.2,d,0.),mont(x,d+.2,0.)-mont(x,d-.2,0.))/.4
    c, si = cos(F.turn), sin(F.turn)
    u, v = (x-F.at[0])*c+(d-F.at[1])*si, -(x-F.at[0])*si+(d-F.at[1])*c
    fort = (u > -4.4)&(u < 3.8)&(v > -3.1)&(v < 1.8)
    dedans = (FLANCS[0].ecart(x,d)[0] > 0)&(FLANCS[1].ecart(x,d)[0] < 0)&(e < 0)
    hoch = np.where(dedans,.52,1.)*np.where(raide > 1.5,.62,1.)
    ok = (x < 1.9)&(z > np.where(x < -13.6,.06,.3))&(e < 3.4)&~fort&(loin_des_chemins(x,d) > .62)&visible(x,d,2.5)&((raide < 1.9)|(np.sin(37.*x+91.*d) > .6))&(~dedans|(np.sin(23.*x+57.*d) > .2))
    pied = (x > 1.9)&(x < 3.)&(z > .5)&(np.sin(31.*x+47.*d) > -.2)&(loin_des_chemins(x,d) > .5)
    return np.where(ok,hoch,np.where(pied,.42,0.))


bois(-34.,4.,6.,42.,boise,16000,.75,1.2)
planter('Bois')

# --- The country behind -----------------------------------------------------------------------------------------------
group('30  •  Grésivaudan')
HORIZON = .44


def tour_perret(h):
    """The first tower of reinforced concrete: eight slender ribs, open lattice between them, a gallery and a lantern."""
    p = city_parts()
    k = h/95.
    huit = lambda r, z, t=pi/8: [(k*r*cos(t+i*tau/8),k*r*sin(t+i*tau/8),k*z) for i in range(8)]
    rings(p,[huit(9.4,-3.),huit(9.4,3.)],'Béton')
    rings(p,[huit(6.,0.),huit(5.1,60.)],'Tour ajourée',caps=False)
    rings(p,[huit(5.1,60.),huit(7.,64.),huit(7.,67.5),huit(6.6,67.5)],'Béton')
    rings(p,[huit(4.3,67.),huit(3.9,83.)],'Tour ajourée',caps=False)
    rings(p,[huit(3.9,82.),huit(5.,85.),huit(5.,87.),huit(2.9,87.),huit(2.6,95.),huit(1.2,97.)],'Béton')
    for i in range(8):
        t = pi/8+i*tau/8
        for r0,z0,r1,z1,e in ((6.5,0.,5.5,63.,1.25),(4.6,67.,4.2,85.,.9)):
            p.tube((k*r0*cos(t),k*r0*sin(t),k*z0),(k*r1*cos(t),k*r1*sin(t),k*z1),k*e,'Béton',n=4)
        f = Cadre(p,0,0,0,i*tau/8)
        for z in range(6,58,7):
            plat(f,0.,-k*(5.75-z*.0145),k*z,k*2.3,k*4.6,'Meurtrière')
        plat(f,0.,-k*4.1,k*70.,k*1.9,k*10.,'Meurtrière')
        plat(f,0.,-k*2.72,k*88.5,k*1.1,k*4.,'Vitre allumée')
    return p


surface('Tour ajourée','a59c8e',.85,0)
plaine = bd.City('Grenoble',1968,near=30.,far=104.,top=HORIZON,level=-.03,turn=.35,shrink=.4,cell=(8.6,7.),storey=.42,pitch=.33,street=.42,haze=(.05,.44),paint=60.)
plaine.put(tour_perret(5.6),*plaine.spot(12.6,.468)[:2],.2,name='Tour Perret',flood=.35,haze=.13)
plaine.fill(kinds=lambda x,d: 'old' if d < 42. and x < 26. else ('quarter','villas','quarter','park','estate','quarter','villas')[int(abs(3.1*sin(12.9*x+7.8*d)*17.)) % 7],
            where=lambda x,d: (PRES.ecart(x,d)[0] < -1.)&(x > .5+.02*d),roofs=('86604f','75645b','8a7365','6d6361','7d5b4c'),lamps=0,lit=.3)
pic = [(-40,.4),(-8,.8),(0,1.7),(1.4,2.1),(2.5,2.9),(3.1,3.5),(3.55,3.25),(4.0,3.95),(4.35,3.5),(4.8,3.6),(5.4,2.7),(6.4,2.35),(7.4,2.9),(8.1,2.55),(9.3,3.35),(10.2,2.75),(11.4,3.15),(12.6,2.5),(14.2,3.),(15.5,2.4),(17.2,2.75),(19.,2.),(21.4,2.3),(40,.9)]
bd.mountains('Taillefer',[(-40,.2),(6.,.6),(10.,2.2),(12.6,3.1),(14.,2.9),(16.4,3.7),(18.4,3.3),(20.4,3.95),(23.,3.1),(40,1.)],d=216.,foot=HORIZON-.002,haze=.6,sky=.18,rugged=.8,snow=1.2,rock=('a5a1ab','777689'),treeline=.2,seed=12,detail=.5)
bd.mountains('Belledonne',pic,d=190.,foot=HORIZON-.002,haze=.3,sky=.12,rugged=1.35,snow=1.25,rock=('a5a1ab','6c6b80'),treeline=.32,seed=8,detail=.86)
bd.hills('Balcons de Belledonne',[(-40,.3),(-4,.5),(1.4,1.2),(3.6,1.55),(5.6,1.15),(8,1.45),(10.4,1.),(13,1.5),(16,1.1),(19,1.6),(22,1.2),(40,.6)],d=150.,foot=HORIZON-.001,haze=.3,woods=('33513f','587050'),canopy=.05,seed=21,detail=.5,lights=24)
bd.hills('Collines du Grésivaudan',[(-40,.2),(2,.35),(4.6,.75),(7,.4),(9.4,.62),(12,.3),(15,.7),(18.,.45),(22,.8),(40,.4)],d=122.,foot=HORIZON,haze=.17,woods=('35553c','64804c'),canopy=.05,seed=33,detail=.5,lights=20)
bd.mountains('Saint-Eynard',[(-40,5.),(-24,4.6),(-21.6,4.75),(-19.6,4.3),(-17.4,4.45),(-16.,3.9),(-15.2,3.),(-13.6,2.5),(-11.6,1.75),(-9.4,1.35),(-6,1.),(-1,.5),(6,.0),(40,-.4)],d=128.,foot=HORIZON,haze=.2,sky=.06,rugged=.75,
             rock=('c6c1b7','8f8b86'),cover=('3f5d48','6b8457'),treeline=.62,seed=4,detail=.7)
for (x,d,z),watt in lampes:
    lamp('Lanterne',xyz(x,d,z),watt,.12,'ffbe78')
