"""Salzburg. The Hohensalzburg above the old town, seen across the Salzach from the right bank.

The camera looks along a bearing of 188 degrees, almost due south: x points to 278, d to 188. From left to right as on the map stand the
Mozartsteg (186 degrees), the fortress (188), the cathedral (195), the Untersberg (198), St Peter's (201) and the Staatsbrücke (213). The
evening sun belongs in the west, on the right.

Drawn from research notes and from memory, without photographs or a map. The notes give the bearings, the length of the fortress, its pale
curtain walls, towers and pitched roofs, the tall rectangular tower on the right, the two towers and the dome of the cathedral, the green
church roofs, the blue-green river and the height of the Untersberg. Unchecked are the order of the towers, all windows and gates, the shape
of both bridges, the smaller churches, the convent on the left, the carillon, the funicular, the towers on the cliff, the palace on the plain
and the lines of the farther Alps. The cathedral, whose true axis is unchecked, is turned towards us so that its front with both towers
shows. The flower garden follows the one of Mirabell, which lies outside the picture on the right. The beer garden, the market, the palace on
the right and the houses of this bank are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 13., 7.6
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_pantiles, city_parts, city_paving
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, saloon, strollers, tricolour, tyre_offset
from hillside import TreeSpan, color, foliage, key, moments

wurf, linse = Random(1816), bd.Lens()

# --- Materials --------------------------------------------------------------------------------------------------------
PUTZ = ('creme','ocker','minze','rosa','grau','weiß','himmel','lachs','gelb','sand')
for name,ton,tief in (
        ('Putz creme','f5e9cc','dfcda6'), ('Putz ocker','ecca8b','cfa561'), ('Putz minze','cfdfc0','aec39d'), ('Putz rosa','f0c9b7','d8a590'), ('Putz grau','e0dbd1','c4beb2'), ('Putz weiß','f9f4e9','e1d9c9'),
        ('Putz himmel','cadbe1','a9bec7'), ('Putz lachs','e6aa89','c98867'), ('Putz gelb','f5dc90','dbbc65'), ('Putz sand','e5d4b5','c9b38f'), ('Weiß','faf7ee','e4decf'), ('Gesims','efe8d9','d5cbb8'),
        ('Sockel','b9b0a2','958b7e'), ('Domstein','f1e9da','d6cab6'), ('Kies','e0cda6','c4ae80'), ('Flusskies','cdc4b1','a59b88'), ('Holz','8f6a4a','66482f'), ('Asphalt','918e8a','7a7774'), ('Erde','5b4833','413425'),
        ('Buchs','486c37','2f4f2a'), ('Blattwerk','5d8447','3c5d33'), ('Schornstein','cbbba6','a2917c'), ('Fels','bcb19c','8c8272')):
    surface(name,ton,.84,texture=(tief,(1.9,2.1,2.6),.01))
surface('Kupfer','86bfaa',.55,.15,texture=('5f9a88',(2.6,2.6,.7),.01))
for name,ton,tief in (('Rasen','8aa651','647f3a'), ('Böschung','7f9a4a','55713a')):
    surface(name,ton,.93,texture=(tief,(1.5,1.5,1.5),.05))
city_paving(surface('Pflaster','b9ad98',.84,texture=('978b7a',(1.8,1.8,2.2),.01)),.56,.34,-.2)
city_paving(surface('Platten','d8cdb9',.82,texture=('beb29d',(2.2,2.4,2.8),.01)),.7,.46,.1)
for name,ton,tief in (('Dach grau','8f908f','666869'), ('Dach braun','8c7b6f','64564d'), ('Dach rostrot','a2705a','754a3b'), ('Festungsdach','8a7a70','5f534c')):
    city_pantiles(name,ton,tief,rib=.12,course=.09)
for name,ton,rauh,metall in (
        ('Kupfer dunkel','5f9485',.5,.2), ('Blech','8d9594',.45,.3), ('Eisen','2f3538',.45,.35), ('Stahl','a5afb3',.4,.35), ('Brückengrün','5f8f84',.45,.25), ('Gold','f1bf58',.3,.7),
        ('Dunkel','2b2a2d',.9,0.), ('Scharte','3a3536',.95,0.), ('Bronze','4c5a4a',.4,.5), ('Marmor','f0ece2',.6,0.), ('Lack weiß','fbfaf5',.32,.03), ('Lack rot','c5362a',.38,.05), ('Lack schwarz','25272b',.3,.1),
        ('Lack grün','2f6b52',.4,.05), ('Lack blau','2e5c92',.38,.05), ('Leder','7b3f2b',.6,0.), ('Tuch weiß','fbf6ea',.7,0.), ('Tuch rot','cc4a3c',.7,0.), ('Tuch gelb','efc452',.7,0.), ('Tuch grün','5d9471',.7,0.),
        ('Haut','d9a27c',.7,0.), ('Gummi','26282b',.8,0.), ('Schimmel','ece6da',.7,0.), ('Fuchs','8a5333',.7,0.), ('Mähne','cfc4b2',.8,0.)):
    surface(name,ton,rauh,metall)


def mauerwerk(name, ton, tief, b=.42, h=.17, fuge='efe7d6'):
    """Coursed rubble with wandering joints under a worn lime wash."""
    g = bd._Graph(surface(name,ton,.88,texture=(tief,(1.3,1.5,.8),.02)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    ort = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    ort = g.node('VectorMath',ort,g.node('VectorMath',g.node('TexNoise',ort,None,2.6,2.).outputs[1],(.07,.05,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    stein = g.node('TexBrick',ort,color('ffffff'),color('cbbda8'),color('b3a897'),1.,.011,.5,-.1,b,h,squash=.62,squash_frequency=2)
    mix = g.blend(.62,g.bs.inputs['Base Color'].links[0].from_socket,stein.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',stein.outputs[1],.4),mix,color(fuge)))
    beule = g.node('Bump')
    beule.invert = True
    beule.inputs['Distance'].default_value, beule.inputs['Strength'].default_value = .02,.4
    g.nt.links.new(stein.outputs[1],beule.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,beule.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],beule.outputs[0])


def anstrahlen(name, fuß, hoch, kraft):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    ton = g.bs.inputs['Base Color'].links[0].from_socket
    z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    flach_ = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    licht = g.math('MULTIPLY',g.node('MapRange',z,fuß,hoch,1.25,.5).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',flach_,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,ton,color('ffbd7c'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',licht,g.daily(dict(day=0.,evening=.03,dusk=.4*kraft,night=.55*kraft,dawn=.05))))


mauerwerk('Festungsmauer','e4d9c3','bfb097')
surface('Festungsputz','f1e7d3',.86,texture=('d3c5ab',(1.4,1.6,.9),.012))
anstrahlen('Festungsmauer',3.,6.,1.)
anstrahlen('Festungsputz',4.4,8.6,.95)
anstrahlen('Domstein',.6,5.6,.95)


def fels(name, hell, dunkel, moos, gras):
    """Pale conglomerate on steep faces, turf and undergrowth on every ledge."""
    g = bd._Graph(surface(name,hell,.93,texture=(dunkel,(1.3,1.3,2.6),.1)))
    stein = g.bs.inputs['Base Color'].links[0].from_socket
    stein = g.blend(g.node('MapRange',g.noise(1.,3.,(.7,.7,8.)),.5,.62,0.,.6).outputs[0],stein,color(dunkel,.72))      # beds that weather back
    stein = g.blend(g.node('MapRange',g.noise(1.,3.,(3.4,3.4,.5)),.58,.7,0.,.5).outputs[0],stein,color(moos))          # and dark streaks below the springs
    steil = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    teil = g.node('MapRange',g.math('MULTIPLY_ADD',g.noise(1.8,4.),.6,steil),.9,1.1,0.,1.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(teil,stein,g.blend(g.node('MapRange',g.noise(2.4,3.),.36,.64,0.,1.).outputs[0],color(moos),color(gras))))


fels('Konglomerat','cbbfa6','93876f','43602f','6f8b42')


def leuchten(name, ton, glas=None, **kraft):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,ton,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kraft[m],f)


leuchten('Fensterlicht','ffb765','5b6a70',day=.03,evening=.3,dusk=.75,night=.85,dawn=.26)
leuchten('Schaufenster','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
leuchten('Laternenglas','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
SCHEIBEN = ('cool','smoke','Fensterlicht','cool','smoke','cool','Fensterlicht','smoke','cool','smoke','Fensterlicht')
KLEIDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HAAR = ('49342a','322a23','c9a279','dcc08a')
lampen = []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Teil(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., dreh=0., k=1., hoch=None):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), hoch or k
        self.dreh = dreh+(i.dreh if isinstance(i,Teil) else 0.)
        self.c, self.s = cos(dreh)*k, sin(dreh)*k

    def ort(self, u, v, w=0.):
        """The place of a point in the axes of the picture."""
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.ort(*p) if isinstance(self.i,Teil) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.i.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def weich(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linie:
    """A smooth line through (x, d) points. Offsets count to its left."""
    def __init__(self, punkte, schritt=.4):
        weg = np.array(bd._walk(punkte,schritt))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lang = float(self.s[-1])

    def bei(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def nah(self, x, d):
        """The distance from the line, positive on its left, and how far along it."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        l, weit, lauf = np.diff(self.s), [], []
        for r in np.array_split(q,max(1,len(q)//3000)):
            r = r[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            fern = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = fern.argmin(1), np.arange(len(r))
            weit.append(fern[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            lauf.append(self.s[k]+t[i,k]*l[k])
        weit, lauf = np.concatenate(weit), np.concatenate(lauf)
        return (float(weit[0]),float(lauf[0])) if np.ndim(x) == 0 else (weit.reshape(np.shape(x)),lauf.reshape(np.shape(x)))

    def quer(self, x):
        """How far along the line it crosses x."""
        return float(self.s[np.abs(self.p[:,0]-x).argmin()])

    def weg(self, s0=0., s1=None, schritt=.6):
        s1 = self.lang if s1 is None else s1
        return [self.bei(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/schritt)))]


def streifen(p, weg, o0, o1, m, z, kante=0.):
    """A strip between two offsets to the left of a way, at height z or z(x, d). kante is the depth of its edges."""
    hoch = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,Y,A) in zip(weg,weg[1:]):
        inn, aus = ([(q,r,float(hoch(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,Y+cos(A)*o))] for o in (o0,o1))
        p.face([inn[0],inn[1],aus[1],aus[0]],m)
        for (e,f),k in (((inn[0],inn[1]),1),((aus[0],aus[1]),-1)) if kante else ():
            p.face([(*e[:2],e[2]-kante),(*f[:2],f[2]-kante),f,e][::k],m)


def matte(name, linie, s0, s1, profil, m, schritt=.5, welle=0., bänke=()):
    """A smooth sheet with a cross-section of (offset, height, material index) swept along a line. bänke pushes its wet edge out into the river."""
    n, ss = len(profil), np.linspace(s0,s1,round((s1-s0)/schritt))
    vs = []
    for i,s in enumerate(ss):
        for j,(o,z,_) in enumerate(profil):
            for mitte, halb, weit in bänke:         # (station, half its length, its width)
                o -= weit*max(0.,1-((s-mitte)/halb)**2)**1.4*(1. if z < -1.01 else .82 if z < -.8 else .15 if z < -.6 else 0.)
            x, d, _ = linie.bei(float(s),o+(welle*(sin(.9*s+j)+.6*sin(2.3*s+2*j)) if 0 < j < n-1 else 0.))
            vs.append(xyz(x,d,z))
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    return mesh(name,vs,fs,m,True,[profil[j][2] for _ in range(len(ss)-1) for j in range(n-1)])


def gelände(name, xs, ds, höhe, gilt, m, glatt=True):
    """A height field over a grid, only the cells that gilt allows."""
    X, Y = np.meshgrid(xs,ds,indexing='ij')
    mitte = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(gilt(mitte(X),mitte(Y)))
    n = X.shape[1]
    used, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[used], Y.ravel()[used]
    z = np.broadcast_to(höhe(x,d),x.shape)
    return mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,glatt)


def balken(p, punkte, b, h, m, enden=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, reihe = len(punkte), []
    for i,(x,d,z) in enumerate(punkte):
        (a,c,_), (e,f,_) = punkte[max(0,i-1)], punkte[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        reihe.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(reihe,reihe[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if enden:
        p.face([reihe[0][j] for j in (0,3,2,1)],m)
        p.face(reihe[-1],m)


def tafel(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def seiten(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Teil(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def walm(q, w, l, h, hoch, dach, über=.08, u=0., v=0., steil=1.):
    """A hipped roof over a body of w x l. steil below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-steil*b),.03) if w > l else (.03,max(.03,b-steil*a))
    rings(q,[rekt(a+über,b+über,h-.05,u,v),rekt(a+über,b+über,h,u,v),rekt(e,f,h+hoch,u,v)],dach)


def sattel(q, w, l, h, hoch, dach, giebel=None, über=.07, dreh=0., u=0., v=0., ort='Holz'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Teil(q,u,v,h,dreh)
    a, b, k = w/2, l/2, 2*hoch/w
    for t in (-1,1):
        r.face([(t*(a+über),-t*(b+über),-k*über),(t*(a+über),t*(b+über),-k*über),(0,t*(b+über),hoch),(0,-t*(b+über),hoch)],dach)
        r.face([(t*(a+über),-t*(b+über),-k*über-.05),(0,-t*(b+über),hoch-.05),(0,t*(b+über),hoch-.05),(t*(a+über),t*(b+über),-k*über-.05)],ort)
        if giebel:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,hoch)],giebel)
        for e in (-1,1):
            y = e*(b+über)
            f = [(t*(a+über),y,-k*über-.07),(0,y,hoch-.07),(0,y,hoch+.012),(t*(a+über),y,-k*über+.012)]
            r.face(f[::-1] if t*e < 0 else f,ort)


def fenster(f, u, y, z, w, h, rahmen='Weiß', fein=1, glas=None):
    """A window in the wall v = y. fein = 2 adds a sill and sash bars."""
    tafel(f,u-w/2-.028,u+w/2+.028,z-.028,z+h+.028,y-.012,rahmen)
    tafel(f,u-w/2,u+w/2,z,z+h,y-.021,glas or wurf.choice(SCHEIBEN))
    if fein > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,rahmen)
        tafel(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.029,rahmen)
        tafel(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.028,rahmen)


def zug(q, punkte, r, m, n=6):
    for a,b in zip(punkte,punkte[1:]):
        q.tube(a,b,r,m,n=n)


def schirm(p, x, d, z, m, r=.5, h=.8, n=8, zweite='Tuch weiß'):
    """A parasol with panels in two colours."""
    p.tube((x,d,z),(x,d,z+h),.015,'Holz',n=4)
    kante = [(x+r*cos(tau*(i+.5)/n),d+r*sin(tau*(i+.5)/n),z+h-.13) for i in range(n)]
    for i in range(n):
        t = m if i%2 else zweite
        p.face([kante[i],kante[(i+1)%n],(x,d,z+h+.05)],t)
        p.face([kante[(i+1)%n],kante[i],(x,d,z+h+.035)],t)


def laterne(p, x, d, z, h=1.1, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Eisen',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.042),(z+h+.15,.075)],'Laternenglas',6,pi/6)
    lathe(p,x,d,[(z+h+.15,.095),(z+h+.23,.012)],'Eisen',6,pi/6)
    if watt:
        lampen.append(((x,d,z+h-.08),watt))


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Salzach')
SALZACH = Linie([(-75.,30.3),(-54.,21.8),(-38.,15.7),(-26.,11.2),(-14.,7.4),(0.,3.9),(12.,.9),(18.,-1.6),(24.,-5.7),(29.2,-12.2),(32.3,-21.),(34.3,-35.),(35.3,-75.)])
B, PEGEL = 5.,-1.                                   # half the width of the river and its level
GRAT = Linie([(-19.,28.6),(-13.5,27.6),(-10.,27.2),(-7.6,26.9),(-5.8,26.7),(0.,26.4),(4.2,26.3),(6.4,26.7),(8.6,26.8),(12.,26.),(17.,23.6),(22.,19.6),(27.,14.),(33.,5.5),(40.,-6.)])
# The ridge from the Nonnberg over the fortress to the Mönchsberg: x, its height, half its flat top, the run of its front and of its back.
RÜCKEN = np.array([(-19.,.1,.6,3.,4.), (-16.,.9,.8,3.,4.), (-13.4,2.1,1.5,2.9,4.), (-10.4,2.9,1.9,3.2,4.), (-8.9,3.3,2.2,3.8,4.), (-7.4,4.55,3.1,5.,4.), (-3.,4.6,3.2,5.8,4.), (.4,4.6,3.2,5.,4.), (2.6,4.6,3.2,3.7,4.), (5.3,4.5,3.,3.,4.),
                   (7.2,3.5,2.,2.4,4.), (9.,3.4,2.,1.8,4.), (12.,3.9,2.2,1.4,4.), (17.,4.1,2.3,1.2,4.), (22.,4.,2.4,1.3,4.), (27.,3.8,2.5,1.3,4.), (33.,3.6,2.5,1.5,4.), (40.,3.,2.5,2.,4.)])


def boden(x, d):
    """Street level: flat on this bank, rising gently through the old town to the foot of the rock."""
    return .4*weich((SALZACH.nah(x,d)[0]-B-4.4)/9.)


def berg(x, d, rau=1.):
    """The rock behind the old town, with cliffs under its edge and slopes at its foot."""
    e, s = GRAT.nah(x,d)
    g = np.interp(s,GRAT.s,GRAT.p[:,0])
    oben, halb, vorn, hinten = (np.interp(g,RÜCKEN[:,0],RÜCKEN[:,k]) for k in (1,2,3,4))
    t = np.where(np.asarray(e) < 0,(-e-halb)/vorn,(e-halb)/hinten)
    z = oben*np.interp(t,(0.,.1,.3,.5,.75,1.,1.7),(1.,.86,.55,.38,.18,0.,-.4))
    z = np.where(t < 1.6,z+rau*weich(t/.12)*weich((1.2-t)/.4)*(.36*bd._fractal(np.asarray(x)*.8,np.asarray(d)*.8,5)+.17*bd._fractal(np.asarray(x)*2.1,np.asarray(d)*2.1,8,2)+.15*np.sin(6.5*z+1.3*np.asarray(x))),-2.)
    return float(z) if np.ndim(z) == 0 else z


def sicht(x, d, mehr=3.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+mehr


_d = np.linspace(-80.,130.,500)
_r = np.array([linse.reach(float(d)) for d in _d])
_s = np.linspace(0.,SALZACH.lang,200)
S0, S1 = SALZACH.quer(-60.), SALZACH.lang-6.
BÄNKE = [(SALZACH.quer(5.6),4.6,1.25), (SALZACH.quer(-13.2),5.4,1.5), (SALZACH.quer(22.),4.,1.1)]
FERN, NAH = lambda n: B+n, lambda n: -B-n           # n metres from the edge of the water on either bank
matte('Bank',SALZACH,S0,S1,[(FERN(-2.4),-1.9,0),(FERN(-.5),-1.35,0),(FERN(0.),-1.02,0),(FERN(.25),-.9,0),(FERN(.38),-.7,1),(FERN(.68),-.28,1),(FERN(.88),-.03,1),(FERN(1.02),.02,1)],['Flusskies','Böschung'],.5,.05,BÄNKE)
matte('Bank',SALZACH,S0,S1,[(NAH(1.6),.02,1),(NAH(1.3),-.03,1),(NAH(1.),-.3,1),(NAH(.6),-.7,0),(NAH(.4),-.9,0),(NAH(0.),-1.02,0),(NAH(-.5),-1.35,0),(NAH(-2.4),-1.9,0)],['Flusskies','Böschung'],.5,.05)
gelände('Road bed',np.arange(-46.,46.1,.8),np.arange(-64.,18.,.8),lambda x,d: 0.*x,lambda x,d: (SALZACH.nah(x,d)[0] < NAH(2.1))&sicht(x,d,6.),'Pflaster')
gelände('Road bed',np.arange(-46.,46.1,.8),np.arange(-60.,29.,.8),boden,lambda x,d: (SALZACH.nah(x,d)[0] > FERN(1.5))&sicht(x,d,6.)&(berg(x,d,0.) < boden(x,d)+.15),'Pflaster')
gelände('Castle hill',np.arange(-22.,42.,.27),np.arange(-14.,33.,.27),lambda x,d: np.maximum(berg(x,d),boden(x,d)-.35),lambda x,d: (berg(x,d) > boden(x,d)-.3)&sicht(x,d,5.),'Konglomerat',False)

ufer = SALZACH.weg(S0,S1,.6)
p = city_parts()
streifen(p,ufer,FERN(1.),FERN(1.5),'Kies',.03,.08)
streifen(p,ufer,NAH(2.3),NAH(1.6),'Kies',.03,.08)
p.draw('Gravel',0,0,0)
p = city_parts()
streifen(p,ufer,FERN(1.8),FERN(2.5),'Asphalt',.03,.05)
streifen(p,ufer,NAH(4.7),NAH(2.9),'Asphalt',.03,.05)
p.draw('Road bed',0,0,0)
p = city_parts()
streifen(p,ufer,FERN(1.5),FERN(1.8),'Rasen',.045,.08)
streifen(p,ufer,NAH(2.9),NAH(2.3),'Rasen',.045,.08)
p.draw('Continuous park',0,0,0)
p = city_parts()
streifen(p,ufer,FERN(2.5),FERN(3.),'Platten',.032,.05)
streifen(p,ufer,NAH(5.3),NAH(4.7),'Platten',.032,.05)
p.draw('Quay coping',0,0,0)


# --- The fortress -----------------------------------------------------------------------------------------------------
group('10  •  Hohensalzburg')
HF = 4.6                                            # the level of its courts
BURG = -1.2,26.3,1.1                                # its middle and its scale


def mauer(p, punkte, krone, m='Festungsmauer', dicke=.26, anlauf=.08, tief=.35, scharten=.8, dach=None):
    """A battered wall with a string course through points (x, d). Its outer face is on the right of the way, krone the height at each point."""
    krone, n, quer = krone if isinstance(krone,(list,tuple)) else [krone]*len(punkte), len(punkte), []
    for i,(x,d) in enumerate(punkte):
        normal = []
        for (a,b),(e,f) in ((punkte[i-1],(x,d)),) if i == n-1 else (((x,d),punkte[1]),) if i == 0 else ((punkte[i-1],(x,d)),((x,d),punkte[i+1])):
            l = hypot(e-a,f-b)
            normal.append(((f-b)/l,(a-e)/l))
        a, b = normal[0], normal[-1]
        k = 1+a[0]*b[0]+a[1]*b[1]
        quer.append(((a[0]+b[0])/k,(a[1]+b[1])/k))
    for i in range(n-1):
        (x0,d0), (x1,d1), (a0,b0), (a1,b1) = punkte[i], punkte[i+1], quer[i], quer[i+1]
        l = hypot(x1-x0,d1-d0)
        teile, lauf = max(1,round(l/.45)), []
        for k in range(teile+1):
            t = k/teile
            x, d, a, b, z = (v+(w-v)*t for v,w in ((x0,x1),(d0,d1),(a0,a1),(b0,b1),(krone[i],krone[i+1])))
            fuß = min(max(berg(x+o*a,d+o*b),boden(x+o*a,d+o*b)) for o in (0.,.3))-tief
            g = anlauf*(z-fuß)
            lauf.append([(x+a*o,d+b*o,h) for o,h in ((g,fuß),(0.,z-.36),(.045,z-.36),(.045,z-.28),(0.,z-.28),(0.,z),(-dicke,z),(-dicke,z-.7))])
        for r,s in zip(lauf,lauf[1:]):
            for j in range(7):
                p.face([r[j],s[j],s[j+1],r[j+1]],m if j not in (2,5) else 'Festungsputz')
        for k in range(round(l/scharten) if scharten else 0):
            t, h = (k+.5)/round(l/scharten), .06/l
            r, s = ((x0+(x1-x0)*w+a0*.008,d0+(d1-d0)*w+b0*.008) for w in (t-h,t+h))
            z = krone[i]+(krone[i+1]-krone[i])*t
            p.face([(*r,z-.21),(*s,z-.21),(*s,z-.08),(*r,z-.08)],'Scharte')
        if dach:                                    # a tiled roof over the wall walk
            r, s = ([(x+a*o,d+b*o,z+h) for o,h in ((.1,.1),(-dicke/2,.1+dach),(-dicke-.1,.1))] for x,d,a,b,z in ((x0,d0,a0,b0,krone[i]),(x1,d1,a1,b1,krone[i+1])))
            p.face([r[0],s[0],s[1],r[1]],'Festungsdach')
            p.face([r[1],s[1],s[2],r[2]],'Festungsdach')
            p.face([r[2],s[2],s[0],r[0]],'Holz')
            for q,o in ((r,1),(s,-1)):
                p.face(q[::o],'Festungsputz')


def luken(q, w, y, reihen, b=.1, h=.16, licht=.25, rahmen=None):
    """Rows of small windows (height, how many) in the wall v = y."""
    for z,n in reihen:
        for i in range(n):
            u = ((i+.5)/n-.5)*(w-.12)
            if rahmen:
                tafel(q,u-b/2-.025,u+b/2+.025,z-.025,z+h+.025,y-.008,rahmen)
            tafel(q,u-b/2,u+b/2,z,z+h,y-.016,'Fensterlicht' if wurf.random() < licht else 'Scharte')


def bau(q, u, v, w, l, h, hoch, reihen=((.9,4),), art='walm', dreh=0., fuß=-.4, steil=1., m='Festungsputz', dach='Festungsdach', licht=.25):
    """A plain house of the castle with small windows on all sides under a tiled roof."""
    r = Teil(q,u,v,0.,dreh)
    rings(r,[rekt(w/2,l/2,fuß),rekt(w/2,l/2,h)],m,caps=False)
    rings(r,[rekt(w/2+.035,l/2+.035,h-.09),rekt(w/2+.05,l/2+.05,h-.01)],'Gesims')
    for f,breit,aus,k in seiten(r,w,l):
        luken(f,breit,-aus,[(z,n if k%2 == 0 else max(1,round(n*l/w))) for z,n in reihen],licht=licht)
    if art == 'walm':
        walm(r,w,l,h,hoch,dach,.07,steil=steil)
    else:
        sattel(r,l if w > l else w,w if w > l else l,h,hoch,dach,m,.05,pi/2 if w > l else 0.)
    return r


def rundturm(q, u, v, r, fuß, h, spitze, m='Festungsputz', dach='Festungsdach', n=20, reihen=((.62,3),)):
    lathe(q,u,v,[(fuß,1.14*r),(fuß+.55*(h-fuß),r),(h-.32,r),(h-.32,r+.045),(h-.25,r+.045),(h-.25,r),(h,r)],m,n,caps=False)
    lathe(q,u,v,[(h-.01,r+.09),(h+.03,r+.09),(h+.36*spitze,.62*r),(h+spitze,.015)],dach,n)
    for t,k in reihen:
        for i in range(k):
            f = Teil(q,u,v,0.,((i+.5)/k-.5)*2.4)
            tafel(f,-.045,.045,fuß+t*(h-fuß),fuß+t*(h-fuß)+.17,-r*1.03-.012,'Fensterlicht' if wurf.random() < .3 else 'Scharte')


def festung():
    p = city_parts()
    q = Teil(p,*BURG[:2],HF,0.,BURG[2],.9)
    F = lambda u, v: q.ort(u,v)[:2]
    # The outer ring, from its left end round the town side to the right and back.
    mauer(p,[F(*o) for o in ((-5.4,2.4),(-6.1,-.5),(-5.,-2.35),(-2.9,-2.7))],HF+1.)
    mauer(p,[F(*o) for o in ((1.5,-2.6),(3.4,-2.6),(5.1,-1.95),(5.85,-.2),(5.3,2.4),(-5.4,2.4))],[HF+z for z in (1.08,1.08,.95,.85,.85,.95)],dach=.22)
    mauer(p,[F(*o) for o in ((-2.95,-2.4),(-2.8,-3.2),(-.7,-3.62),(1.45,-3.2),(1.6,-2.4))],HF+.55,tief=.5,anlauf=.1)       # the bastion above the town
    p.face([(*F(u,v),HF+.38) for u,v in ((-2.9,-2.3),(-2.7,-3.05),(-.7,-3.46),(1.35,-3.05),(1.5,-2.3))],'Kies')
    mauer(p,[F(*o) for o in ((-2.95,-2.42),(1.55,-2.42))],HF+1.2,scharten=.55,anlauf=.02)
    for i,u in enumerate((-2.2,-1.35,-.5,.35,1.1)):     # guests on its terrace
        schirm(p,*F(u,-2.88-.12*(i%2)),HF+.38,('Tuch rot','Tuch gelb')[i%2],.27,.4,7)
    mauer(p,[(-10.9,27.2),(-10.7,25.7),(-9.4,24.4),(-7.9,23.95),(-6.6,24.1)],[HF-.75,HF-.75,HF-.62,HF-.4,HF-.2],anlauf=.12)       # the lower bastion on the left
    p.face([(x,d,HF-.95) for x,d in ((-10.8,27.),(-10.6,25.7),(-9.3,24.5),(-7.9,24.1),(-6.6,24.2),(-6.6,27.))],'Kies')
    for x,d,z in ((-10.62,25.6,HF-1.05),(-7.95,24.02,HF-.75)):                              # sentry turrets
        lathe(p,x,d,[(z-.3,.03),(z,.19),(z+.55,.19),(z+.55,.24),(z+.98,.012)],'Festungsputz',10)
        lathe(p,x,d,[(z+.56,.26),(z+1.,.012)],'Festungsdach',10)
    # From left to right: the lower wing, the round tower, the high palace with its corner turrets, the bell tower, the long wing and the tall tower.
    bau(q,-4.75,.35,1.6,1.9,1.55,.62,((.98,4),))
    rundturm(q,-3.95,-1.25,.6,-.6,2.7,1.05,reihen=((.6,4),(.82,4)))
    bau(q,-2.75,.05,2.2,1.8,2.2,.85,((1.1,4),(1.62,5)),'sattel')
    r = bau(q,-.3,-.2,3.1,2.4,3.1,1.05,((1.3,6),(1.88,7),(2.5,8)),steil=.75,licht=.32)
    for s in (-1,1):
        lathe(r,s*1.55,-1.2,[(.8,.04),(1.15,.2),(3.28,.2),(3.28,.235),(3.34,.235)],'Festungsputz',12)
        lathe(r,s*1.55,-1.2,[(3.34,.26),(3.92,.012)],'Festungsdach',12)
        for z in (1.9,2.6):
            tafel(r,s*1.55-.04,s*1.55+.04,z,z+.16,-1.212,'Scharte')
        r.vertical(s*.75,0.,3.8,4.5,.09,'Schornstein',n=4)
        r.block(s*.5,-1.,3.42,.28,.4,.3,'Festungsputz')                                 # dormers
        tafel(r,s*.5-.08,s*.5+.08,3.36,3.54,-1.212,'Fensterlicht')
        sattel(r,.3,.44,3.57,.14,'Festungsdach',None,.03,u=s*.5,v=-1.)
    r = Teil(q,-1.95,.95)                           # the bell tower
    rings(r,[rekt(.36,.36,1.),rekt(.36,.36,3.72)],'Festungsputz',caps=False)
    rings(r,[rekt(.41,.41,3.24),rekt(.41,.41,3.3)],'Gesims')
    for f,_,aus,k in seiten(r,.72,.72):
        arch(f,0,-aus-.012,3.36,.2,.27,.1,'Scharte',6)
    walm(r,.72,.72,3.72,.66,'Festungsdach',.07)
    r.vertical(0,0,4.32,4.58,.012,'Gold',n=4)
    bau(q,1.95,.3,1.5,1.9,1.95,.75,((.95,3),(1.42,3)),'sattel')
    r = Teil(q,3.3,-.85)                            # the tall tower that stands out on the right
    rings(r,[rekt(.7,.64,-.9),rekt(.62,.57,.6),rekt(.62,.57,3.42)],'Festungsputz',caps=False)
    rings(r,[rekt(.66,.61,2.94),rekt(.67,.62,3.02)],'Gesims')
    for f,breit,aus,k in seiten(r,1.24,1.14):
        luken(f,breit,-aus,((1.1,2),(1.85,2),(2.45,2),(3.12,3)),licht=.3)
    walm(r,1.24,1.14,3.42,.6,'Festungsdach',.08)
    r.vertical(0,0,3.9,4.74,.02,'Weiß',.014,n=6)
    bau(q,4.5,.35,1.4,2.5,1.4,.62,((.85,3),),'sattel')
    rundturm(q,5.2,-1.6,.54,-.9,1.7,.55,reihen=((.7,3),))
    bau(q,.6,1.8,2.4,.9,1.5,.7,((.9,4),),'sattel')  # the chapel and its ridge turret, behind the palace
    r.vertical(-1.4,1.9,1.6,2.75,.13,'Festungsputz',n=6)
    lathe(r,-1.4,1.9,[(2.75,.19),(3.35,.01)],'Kupfer',6)
    p.draw('Hohensalzburg',0,0,0)
    tricolour('Fahne auf dem Turm',*q.ort(3.3,-.85,4.7),.72,('c8332c','f6f2ea','c8332c'),0.)


BAHN = (-6.3,17.7,.6), (-4.3,23.45,HF+.1)        # the two ends of the funicular


def seilbahn():
    """The funicular climbs on a low viaduct from the old town into the left wall."""
    p, (x0,d0,z0), (x1,d1,z1) = city_parts(), *BAHN
    l = hypot(x1-x0,d1-d0)
    a, b = (d1-d0)/l, -(x1-x0)/l                    # to the right of the way
    P = lambda t, s, h: (x0+(x1-x0)*t+a*s,d0+(d1-d0)*t+b*s,z0+(z1-z0)*t+h)
    for s,b_,h,m in ((0.,.27,.0,'Fels'),(-.11,.018,.035,'Stahl'),(.11,.018,.035,'Stahl')):
        r, t = ([P(e,s-b_,h),P(e,s+b_,h),P(e,s+b_,h-.1),P(e,s-b_,h-.1)] for e in (0.,1.))
        p.face([r[0],r[1],t[1],t[0]],m)
        p.face([r[1],r[2],t[2],t[1]],m)
        p.face([r[3],r[0],t[0],t[3]],m)
    for t in np.linspace(.04,.9,8):                 # its piers
        x, d, z = P(float(t),0.,-.08)
        fuß = max(berg(x,d),float(boden(x,d)))-.3
        if z-fuß > .2:
            Teil(p,x,d,0.,atan2(d1-d0,x1-x0)-pi/2).block(0,0,(z+fuß)/2,.42,.16,z-fuß,'Fels')
    c, e = [P(.56+u,s,h) for h in (.07,) for u,s in ((0.,-.17),(0.,.17),(.115,.17),(.115,-.17))], .36
    rings(p,[[(x,d,z+h) for x,d,z in c] for h in (0.,.13)],'Lack rot')
    rings(p,[[(x,d,z+h) for x,d,z in c] for h in (.13,.29)],'smoke')
    rings(p,[[(x,d,z+h) for x,d,z in c] for h in (.29,e)],'Lack rot')
    p.draw('Festungsbahn',0,0,0)


festung()
seilbahn()
WARTEN = ((10.6,26.,.75,1.75,'zelt'), (20.4,20.6,.8,1.6,'zelt'), (14.6,24.6,1.7,1.15,'haus'), (27.2,13.2,1.8,1.1,'haus'))
p = city_parts()
for x,d,w,h,art in WARTEN:                          # old wall towers and two villas in the woods of the Mönchsberg
    q = Teil(p,x,d,berg(x,d,0.)-.05,-.3)
    if art == 'zelt':
        bau(q,0.,0.,w,w,h,.55,((.7,2),(1.2,2)),fuß=-.8)
        mauer(p,[(x-2.2,d+.6),(x-.3,d-.2)],berg(x,d,0.)+.45,scharten=.5,tief=.5)
    else:
        bau(q,0.,0.,w,1.2,h,.6,((.22,4),(.66,4)),m='Putz creme',dach='Dach rostrot',fuß=-.8,licht=.5)
p.draw('Mönchsberg',0,0,0)

# --- Churches of the old town -----------------------------------------------------------------------------------------
group('11  •  Dom und Kirchen')
plan = Plots()                                      # footprints in the old town


def simse(q, w, l, höhen, m='Gesims', aus=.05, dick=.07):
    """String courses round a body of w x l."""
    for z in höhen:
        rings(q,[rekt(w/2+.4*aus,l/2+.4*aus,z-dick),rekt(w/2+aus,l/2+aus,z-.3*dick),rekt(w/2+aus,l/2+aus,z)],m)


def haube(q, u, v, z, r, h, m='Kupfer', n=8, laterne_=True):
    """A curved copper cap with a small lantern, a ball and a cross."""
    lathe(q,u,v,[(z,1.16*r),(z+.05*h,1.18*r),(z+.12*h,1.02*r),(z+.3*h,.88*r),(z+.44*h,.56*r),(z+.52*h,.3*r)],m,n,pi/n)
    lathe(q,u,v,[(z+.52*h,.27*r),(z+.7*h,.27*r)],'Domstein' if laterne_ else m,n,pi/n)
    lathe(q,u,v,[(z+.7*h,.36*r),(z+.76*h,.33*r),(z+.86*h,.12*r),(z+h,.02)],m,n,pi/n)
    q.vertical(u,v,z+h-.02,z+h+.05,.035,'Gold',.035,n=6)
    q.vertical(u,v,z+h+.04,z+h+.24,.011,'Gold',n=4)
    q.tube((u-.05,v,z+h+.17),(u+.05,v,z+h+.17),.01,'Gold',n=4)


def domturm(q, u, v, w, geschosse, h8, haube_, m='Domstein'):
    """A baroque tower: square storeys, an octagon with sound holes and a curved copper cap."""
    r, unten = Teil(q,u,v), 0.
    for i,z in enumerate(geschosse):
        b = w*(1-.045*i)
        rings(r,[rekt(b/2,b/2,unten),rekt(b/2,b/2,z)],m,caps=False)
        for sx in (-1,1):                           # pilasters at the corners
            for sy in (-1,1):
                r.block(sx*(b/2-.05),sy*(b/2-.05),(max(unten,z-1.2)+z)/2,.14,.14,min(1.2,z-unten)-.02,'Gesims')
        simse(r,b,b,(z,),aus=.09,dick=.1)
        for f,_,aus,k in seiten(r,b,b):
            arch(f,0,-aus-.012,z-.74,.24,.46,.12,'Fensterlicht' if i == 1 and k == 0 else 'Scharte',6)
            tafel(f,-.17,.17,z-.8,z-.76,-aus-.03,'Gesims')
        unten = z
    b = w*(1-.045*len(geschosse))
    lathe(r,0,0,[(unten-.02,.5*b),(unten+h8,.5*b)],m,8,pi/8)
    lathe(r,0,0,[(unten+h8-.08,.53*b),(unten+h8-.02,.58*b),(unten+h8+.01,.58*b)],'Gesims',8,pi/8)
    for k in range(8):
        f = Teil(r,0,0,0,k*pi/4)
        arch(f,0,-.5*b*cos(pi/8)-.012,unten+.1,.17,h8-.26,.085,'Scharte',6)
    haube(r,0,0,unten+h8,.5*b,haube_)


def schiffswand(f, breit, aus, h, n, b=.2, hoch=.62, z=None, m='Weiß', licht=2):
    """Tall round-headed windows between flat pilasters."""
    z = h-hoch-.24 if z is None else z
    for i in range(n+1):
        f.block((i/n-.5)*(breit-.12),-aus-.012,h/2-.06,.1,.05,h-.16,'Gesims')
    for i in range(n):
        u = ((i+.5)/n-.5)*(breit-.12)
        arch(f,u,-aus-.01,z-.035,b+.07,hoch+.07,(b+.07)/2,m,8)
        arch(f,u,-aus-.02,z,b,hoch,b/2,'Fensterlicht' if i%licht == 0 else 'smoke',8)


def dom(x, d, dreh):
    """The cathedral: a nave with aisles, three round arms under a dome on a drum and the front with two towers. The front lies at +u."""
    p = city_parts()
    q = Teil(p,x,d,boden(x,d),dreh)
    for w,l,h,u in ((4.1,1.9,2.75,.75),(1.9,3.5,2.72,-1.75)):                       # the nave and the crossing arms
        r = Teil(q,u,0.)
        rings(r,[rekt(w/2,l/2,-.4),rekt(w/2,l/2,h)],'Domstein',caps=False)
        simse(r,w,l,(h,),aus=.1,dick=.12)
        for f,breit,aus,k in seiten(r,w,l):
            if (w > l) == (k%2 == 0):
                schiffswand(f,breit,aus,h,5 if w > l else 2)
        sattel(r,l if w > l else w,w if w > l else l,h,.85,'Kupfer','Domstein',.09,pi/2 if w > l else 0.,ort='Kupfer dunkel')
    for s in (-1,1):                                # the aisles
        r = Teil(q,.95,s*1.32)
        rings(r,[rekt(1.7,.42,-.4),rekt(1.7,.42,1.5)],'Domstein',caps=False)
        simse(r,3.4,.84,(1.5,),aus=.07,dick=.09)
        rings(r,[[(u,s*v,z) for u,v,z in f][::s] for f in ([(-1.76,-.42,1.5),(1.76,-.42,1.5),(1.76,.48,1.5),(-1.76,.48,1.5)],[(-1.76,-.42,1.98),(1.76,-.42,1.98),(1.76,-.38,1.98),(-1.76,-.38,1.98)])],'Kupfer')
        for f,breit,aus,k in seiten(r,3.4,.84):
            if k == (0 if s < 0 else 2):
                for i in range(5):
                    arch(f,((i+.5)/5-.5)*3.3,-aus-.012,.55,.2,.5,.1,'smoke' if i%2 else 'Fensterlicht',6)
    for u,v,a in ((-2.7,0.,pi),(-1.75,-1.75,-pi/2),(-1.75,1.75,pi/2)):              # the three round arms
        r = Teil(q,u,v,0.,a)
        bogen = [(.95*cos(t),.95*sin(t)) for t in np.linspace(-pi/2,pi/2,13)]
        rings(r,[[(a_,b_,z) for a_,b_ in bogen] for z in (-.4,2.35)],'Domstein')
        rings(r,[[(k*a_,k*b_,z) for a_,b_ in bogen] for z,k in ((2.24,1.02),(2.31,1.09),(2.35,1.09))],'Gesims')
        rings(r,[[(k*a_,k*b_,z) for a_,b_ in bogen] for z,k in ((2.35,1.1),(2.62,.94),(2.9,.6),(3.06,.05))],'Kupfer')
        for t in (-1.05,-.35,.35,1.05):
            f = Teil(r,0,0,0,t+pi/2)
            arch(f,0,-.968,1.38,.27,.69,.13,'Weiß',8)
            arch(f,0,-.98,1.42,.2,.62,.1,'Fensterlicht' if t > .5 else 'smoke',8)
    r = Teil(q,-1.75,0.)                            # the drum and the dome
    rings(r,[rekt(1.02,1.02,2.6),rekt(1.02,1.02,3.32)],'Domstein')
    lathe(r,0,0,[(3.3,1.),(4.05,1.)],'Domstein',8,pi/8)
    lathe(r,0,0,[(3.96,1.02),(4.03,1.1),(4.07,1.1)],'Gesims',8,pi/8)
    for k in range(8):
        f = Teil(r,0,0,0,k*pi/4)
        arch(f,0,-.93,3.44,.32,.52,.16,'Weiß',8)
        arch(f,0,-.942,3.48,.24,.45,.12,'Fensterlicht' if k%2 else 'smoke',8)
        a, b = ((1.03*cos(t),1.03*sin(t)) for t in (-pi/2-pi/8,-pi/2+pi/8))
        f.vertical(*a,3.3,3.98,.06,'Gesims',n=6)
        zug(f,[(k_*b[0],k_*b[1],z) for z,k_ in ((4.07,1.02),(4.36,.98),(4.66,.84),(4.9,.62),(5.06,.36))],.025,'Kupfer dunkel',4)
    lathe(r,0,0,[(4.07,1.03),(4.36,.98),(4.66,.83),(4.9,.61),(5.07,.33)],'Kupfer',24,pi/8)
    lathe(r,0,0,[(5.05,.25),(5.37,.25)],'Domstein',8,pi/8)
    for k in range(8):
        tafel(Teil(r,0,0,0,k*pi/4),-.05,.05,5.12,5.32,-.242,'Fensterlicht')
    lathe(r,0,0,[(5.37,.31),(5.42,.3),(5.55,.12),(5.66,.03)],'Kupfer',8,pi/8)
    r.vertical(0,0,5.64,5.74,.045,'Gold',n=6)
    r.vertical(0,0,5.72,5.96,.013,'Gold',n=4)
    r = Teil(q,2.95,0.,0.,pi/2)                     # the front between the towers: three arches, statues and a gable
    rings(r,[rekt(.68,.42,-.4),rekt(.68,.42,3.25)],'Domstein',caps=False)
    simse(r,1.36,.84,(1.35,2.5,3.25),aus=.08)
    for i in (-1,0,1):
        arch(r,i*.42,-.44,.0,.3,.95,.15,'Scharte',8)
        arch(r,i*.42,-.44,1.6,.24,.62,.12,'Fensterlicht' if i == 0 else 'smoke',8)
        r.vertical(i*.42,-.34,3.25,3.58,.05,'Marmor',.03,n=6)
    sattel(r,1.3,.7,3.25,.55,'Kupfer','Domstein',.05,ort='Gesims')
    for s in (-1,1):
        domturm(q,2.85,s*1.16,1.02,(1.4,2.62,3.55),.72,1.35)
    p.draw('Dom',0,0,0)


DOM = (3.95,16.5,-.56)
dom(*DOM)
plan.reserve(DOM[0],DOM[1],7.8,4.6,DOM[2],fixed=True)


def kirche(name, x, d, dreh, w, l, h, hoch, dach, wand='Putz weiß', türme=(), n=4):
    """A church with its ridge along v and its gable towards us. türme holds (u, v, width, storeys, octagon, cap)."""
    p = city_parts()
    q = Teil(p,x,d,boden(x,d),dreh)
    rings(q,[rekt(w/2,l/2,-.4),rekt(w/2,l/2,h)],wand,caps=False)
    simse(q,w,l,(h,),aus=.08)
    for f,breit,aus,k in seiten(q,w,l):
        if k:
            schiffswand(f,breit,aus,h,n if k%2 else 1,.18,min(.7,.45*h))
    y = -l/2
    simse(q,w,l,(.52*h,),aus=.06)
    for z0,z1 in ((0.,.5*h),(.53*h,h-.08)):         # the front
        for u in (-.47,-.2,.2,.47):
            q.block(u*w,y-.02,(z0+z1)/2,.1,.07,z1-z0-.02,'Gesims')
    arch(q,0,y-.012,0.,.44,.78,.22,'Holz',8)
    archivolt(q,0,y-.07,.56,.23,.23,.07,.06,'Gesims',8)
    arch(q,0,y-.012,.6*h,.3,.3*h,.15,'Fensterlicht',8)
    for u in (-.335,.335):
        arch(q,u*w,y-.012,.22*h,.2,.2*h,.1,'smoke',6)
        arch(q,u*w,y-.012,.62*h,.2,.24*h,.1,'smoke',6)
    sattel(q,w,l,h,hoch,dach,wand,.08,ort='Gesims')
    f = [(.13*cos(tau*i/12),y-.012,h+.36*hoch+.13*sin(tau*i/12)) for i in range(12)]
    q.face(f,'smoke')
    for turm in türme:
        domturm(q,*turm,m=wand)
        plan.reserve(*q.ort(*turm[:2])[:2],turm[2]+.2,turm[2]+.2,dreh,fixed=True)
    p.draw(name,0,0,0)
    plan.reserve(x,d,w+.3,l+.3,dreh,fixed=True)


# St Peter's with its slim tower, the choir of the Franciscans, the Kollegienkirche and three towers between the roofs.
kirche('Stift Sankt Peter',7.95,18.1,.35,1.7,3.4,2.1,.95,'Kupfer','Putz creme',[(1.,-1.35,.82,(1.5,2.75),.6,1.3)])
kirche('Franziskanerkirche',12.1,16.6,-.3,1.7,3.,2.6,1.35,'Dach grau','Putz sand',[(-.9,1.3,.6,(2.6,3.8),.3,1.5)])
kirche('Kollegienkirche',15.9,11.9,.12,2.1,3.2,2.7,.9,'Kupfer','Putz weiß',[(u,-1.35,.72,(1.9,3.),.3,.6) for u in (-.95,.95)])


def stadtturm(name, x, d, w, geschosse, h8, haube_, putz):
    p = city_parts()
    domturm(Teil(p,x,d,boden(x,d),SALZACH.bei(SALZACH.quer(x))[2]),0.,0.,w,geschosse,h8,haube_,putz)
    p.draw(name,0,0,0)
    plan.reserve(x,d,w+.1,w+.1,0.,fixed=True)


p = city_parts()                                    # the carillon stands on the wing of a long palace
x, d, a = SALZACH.bei(SALZACH.quer(1.5),FERN(4.))
q = Teil(p,x,d,boden(x,d),a)
rings(q,[rekt(1.55,.98,-.4),rekt(1.55,.98,1.86)],'Putz grau',caps=False)
simse(q,3.1,1.96,(.5,1.86),aus=.08)
walm(q,3.1,1.96,1.86,.6,'Dach grau',.1)
for f,breit,aus,k in seiten(q,3.1,1.96):
    if k != 2:
        for i in range(7 if k == 0 else 4):
            u = (i-(3 if k == 0 else 1.5))*.42
            arch(f,u,-aus-.012,.0 if i == 3 else .08,.24,.34,.12,'Dunkel' if i == 3 else 'Schaufenster',6)
            for z in (.66,1.08,1.5):
                fenster(f,u,-aus,z,.16,.24 if z < 1.4 else .16)
domturm(q,-1.12,.42,.74,(1.95,2.75),.42,.75,'Putz grau')
p.draw('Glockenspiel',0,0,0)
plan.reserve(x,d,3.2,2.06,a,fixed=True)
stadtturm('Rathausturm',12.35,8.05,.66,(1.4,2.6),.3,.8,'Putz rosa')
p = city_parts()                                    # the low dome of Saint Cajetan
q = Teil(p,-6.2,14.6,boden(-6.2,14.6),-.24)
rings(q,[rekt(1.5,1.2,-.4),rekt(1.5,1.2,2.2)],'Putz weiß',caps=False)
simse(q,3.,2.4,(1.1,2.2),aus=.08)
for f,breit,aus,k in seiten(q,3.,2.4):
    schiffswand(f,breit,aus,2.2,4 if k%2 == 0 else 3,.2,.5)
walm(q,3.,2.4,2.2,.5,'Kupfer',.05)
lathe(q,0,0,[(2.3,.8),(2.95,.8)],'Putz weiß',12)
lathe(q,0,0,[(2.9,.84),(2.99,.88),(3.02,.88)],'Gesims',12)
lathe(q,0,0,[(3.02,.83),(3.22,.76),(3.42,.58),(3.56,.3)],'Kupfer',20)
lathe(q,0,0,[(3.55,.16),(3.76,.16)],'Putz weiß',8)
lathe(q,0,0,[(3.76,.2),(4.,.02)],'Kupfer',8)
for k in range(12):
    tafel(Teil(q,0,0,0,(k+.5)*tau/12),-.07,.07,2.48,2.82,-.786,'Fensterlicht' if k%3 else 'smoke')
p.draw('Kajetanerkirche',0,0,0)
plan.reserve(-6.2,14.6,3.3,2.7,-.24,fixed=True)
p = city_parts()                                    # the convent on the Nonnberg
q = Teil(p,-11.9,27.,2.25,.1)
rings(q,[rekt(1.3,.62,-.5),rekt(1.3,.62,.95)],'Putz creme',caps=False)
sattel(q,1.24,2.6,.95,.95,'Dach rostrot','Putz creme',.06,pi/2)
for i in range(5):
    arch(q,(i-2)*.46,-.632,.3,.14,.48,.07,'Fensterlicht' if i%2 else 'smoke',6)
domturm(q,1.62,-.1,.62,(1.,1.9),.3,1.1,'Putz creme')
for u,v,w,l,h in ((-2.3,-.5,2.,1.1,.85),(-3.2,.6,1.2,1.8,.7),(2.9,-.35,1.6,1.,.75)):
    bau(q,u,v,w,l,h,.5,((.25,5),(.55,5)),'sattel',m='Putz weiß',dach='Dach rostrot')
mauer(p,[(-16.2,26.6),(-14.4,25.4),(-11.6,24.9),(-10.5,25.2)],[1.7,2.3,2.75,3.],anlauf=.06,scharten=0,m='Putz sand')
p.draw('Stift Nonnberg',0,0,0)


# --- Houses -----------------------------------------------------------------------------------------------------------
group('12  •  Altstadt')
STOCK = .42                                         # the height of a storey in the old town
FARBEN = ('Putz creme','Putz ocker','Putz creme','Putz minze','Putz rosa','Putz grau','Putz weiß','Putz himmel','Putz sand','Putz gelb','Putz creme','Putz lachs')
LADEN = ('Tuch rot','Tuch gelb','Tuch grün','Tuch weiß')
STUFE = [0]


def fassade(f, w, y, n, g, fein=1, ab=1, laden=True, achse=.42):
    """Windows in rows over a ground floor with arches and shops. ab is the first storey that can be seen."""
    m = max(2,round((w-.14)/achse))
    t = (w-.16)/m
    b, hoch = min(.17 if fein < 2 else .21,.44*t), g*.56
    for k in range(max(1,ab),n):
        for i in range(m):
            fenster(f,(i-(m-1)/2)*t,y,k*g+.1+.17*g,b,hoch if k < n-1 or n < 4 else .74*hoch,fein=fein)
    if ab > 0 or not laden:
        return
    tür = wurf.randrange(m)
    for i in range(m):
        u = (i-(m-1)/2)*t
        arch(f,u,y-.012,0.,.62*t,.8*g,min(.3*t,.3*g),'Dunkel' if i == tür else 'Schaufenster',6)
        if i == tür:
            arch(f,u,y-.018,0.,.4*t,.66*g,.2*t,'Holz',6)
    if wurf.random() < .45:                         # an awning
        u0, u1, m_ = -w/2+.12, w/2-.12, wurf.choice(LADEN)
        f.face([(u0,y-.26,.8*g),(u1,y-.26,.8*g),(u1,y-.02,.98*g),(u0,y-.02,.98*g)],m_)
        f.face([(u0,y-.02,.96*g),(u1,y-.02,.96*g),(u1,y-.26,.78*g),(u0,y-.26,.78*g)],m_)
        tafel(f,u0,u1,.72*g,.8*g,y-.262,m_)


def haus(p, x, d, z, dreh, w, l, n, putz, dach=None, g=STOCK, fein=1, fronten=(0,), ab=0, laden=True, form='falten', achse_=.42):
    """A town house of the Inn and Salzach type: a straight parapet hides low roofs that drain to a gutter between them."""
    STUFE[0] += 1
    q = Teil(p,x,d,z+.008*(STUFE[0]%3),dreh)        # no two neighbours share the plane of a cornice
    a, b, h = w/2, l/2, n*g+.1
    H = h+.13
    rings(q,[rekt(a,b,-.5),rekt(a,b,H-.02)],putz,caps=False)
    rings(q,[rekt(a+.006,b+.006,-.5),rekt(a+.006,b+.006,.12)],'Sockel',caps=False)
    for f,breit,aus,k in seiten(q,w,l):
        if k in fronten:
            fassade(f,breit,-aus,n,g,fein,ab if k == 0 else max(1,ab),laden and k == 0,achse_)
            rings(f,[rekt(breit/2+.004,.03,H-.33,0,-aus),rekt(breit/2+.004,.045,H-.27,0,-aus)],'Gesims')
    if form in ('walm','sattel'):                   # an eave instead of the parapet
        rings(q,[rekt(a+.01,b+.01,H-.12),rekt(a+.06,b+.06,H-.03),rekt(a+.06,b+.06,H-.01)],'Gesims')
        dach = dach or wurf.choice(('Dach grau','Dach braun','Dach rostrot','Dach braun'))
        if form == 'walm':
            walm(q,w,l,H-.01,.62*min(w,l)/1.9,dach,.1)
        else:
            sattel(q,l,w,H-.01,.72*l/1.9,dach,putz,.07,pi/2)
        q.block(.3*a,.1*b,H+.5,.2,.16,.6,'Schornstein')
        return q
    if form == 'terrasse':                          # a flat roof with tubs of green
        rings(q,[rekt(a+.01,b+.01,H-.09),rekt(a+.05,b+.05,H-.03),rekt(a+.05,b+.05,H+.03),rekt(a-.07,b-.07,H+.03),rekt(a-.07,b-.07,h-.06)],'Gesims',caps=False)
        q.face(rekt(a-.05,b-.05,h-.04),'Platten')
        q.block(-.25*a,.35*b,h+.16,.8,.6,.44,putz)
        q.block(-.25*a,.35*b,h+.4,.88,.68,.05,'Gesims')
        for u,v in ((.6,-.55),(.62,.1),(-.6,-.6),(0.,-.62),(.25,.6)):
            q.block(u*a,v*b,h+.05,.26,.2,.18,'Holz')
            q.vertical(u*a,v*b,h+.12,h+.34,.13,'Blattwerk',.05,n=6)
        return q
    rings(q,[rekt(a+.01,b+.01,H-.09),rekt(a+.05,b+.05,H-.03),rekt(a+.05,b+.05,H+.015),rekt(a-.07,b-.07,H+.015),rekt(a-.07,b-.07,h-.1)],'Gesims',caps=False)
    dach = dach or wurf.choice(('Dach grau','Dach braun','Dach grau','Dach braun','Dach grau','Dach rostrot'))
    m = max(1,round(w/1.15))
    a, b = a-.06, b-.06
    for i in range(m):                              # folds whose ridges run away from the street
        u0, u1 = -a+2*a*i/m, -a+2*a*(i+1)/m
        c, tief, hoch = (u0+u1)/2, h-.06, h+.12+.2*min(1.,(u1-u0)/1.1)
        q.face([(u0,-b,tief),(c,-b,hoch),(c,b,hoch),(u0,b,tief)],dach)
        q.face([(c,-b,hoch),(u1,-b,tief),(u1,b,tief),(c,b,hoch)],dach)
        for s in (-1,1):
            q.face([(u0,s*b,tief),(u1,s*b,tief),(c,s*b,hoch)][::-s],putz)
    for i in range(1+(w > 1.7)):
        u, v = wurf.uniform(-.7,.7)*a, wurf.uniform(-.5,.6)*b
        q.block(u,v,h+.16,.2,.15,.5,'Schornstein')
        q.block(u,v,h+.42,.25,.2,.04,'Sockel')
    return q


# Three to five rows between the river and the rock, broken by lanes, squares and the churches.
MARKTPLATZ = [(-1.55,12.9,1.5,4.)]                  # the square behind the footbridge
for x,d,w,l in MARKTPLATZ:
    plan.reserve(x,d,w,l,-.24,fixed=True)
BRÜCKE = 14.6                                       # where the Staatsbrücke crosses
häuser, bauten = Random(41), []


def setzen(x, d, a, w, l, reihe, eng):
    """Build a house where the ground is free and the rock has not begun."""
    if berg(x+.7*sin(a),d+.8*cos(a)) > boden(x,d)+.45 or (-9. < x < 1.4 and d > 16.2) or not sicht(x,d,2.) or not plan.fits(x,d,w-.02+eng,l+.08+eng,a):
        return False
    plan.reserve(x,d,w-.02,l+.08,a,fixed=True)
    n = häuser.choice((4,5,5,5,4,6)) if reihe < 2 else häuser.choice((3,4,4,5,5))
    n = max(3,min(n,4 if abs(x-DOM[0]) < 4.4 else 9)-(abs(x-DOM[0]) < 4.4 and 0 < reihe)-(x < -19))
    bauten.append((reihe,x,d,a,w,l,n))
    return True


for reihe,o in enumerate((3.,5.9,8.75,11.6,14.45)):
    s, zahl = SALZACH.quer(-37.), 0
    while s < SALZACH.quer(31.):
        w = häuser.choice((1.45,1.7,1.9,2.1,2.4))
        x, d, a = SALZACH.bei(s+w/2,FERN(o+1.))
        if reihe == 0 and abs(SALZACH.quer(BRÜCKE)-s-w/2) < 1.75+w/2 or not setzen(x,d,a+häuser.uniform(-.02,.02),w,häuser.uniform(1.84,2.),reihe,0.):
            s += .3
            continue
        zahl += 1
        s += w+(.6 if zahl%5 == 0 else .02)
for o in np.arange(4.,17.4,.45):                    # smaller houses in what is left over
    for s in np.arange(SALZACH.quer(-34.),SALZACH.quer(30.),.45):
        x, d, a = SALZACH.bei(float(s),FERN(float(o)))
        if o < 5.4 and abs(x-BRÜCKE) < 3.4:
            continue
        for w,l in ((2.,1.8),(1.5,1.7),(1.3,1.3)):
            if setzen(x,d,a,w,l,2,.22):
                break
for reihe in range(5):
    p = city_parts()
    for r,x,d,a,w,l,n in bauten:
        if r == reihe:
            haus(p,x,d,boden(x,d),a,w,l,n,häuser.choice(FARBEN),ab=0 if r == 0 else max(1,n-3),fronten=(0,1,3) if r == 0 else (0,),form=häuser.choice(('falten','falten','falten','falten','walm','sattel','terrasse')))
    if p.vs:
        p.draw(f'Altstadt • Zeile {reihe+1}',0,0,0)


# --- Plants -----------------------------------------------------------------------------------------------------------
grün, auf = Random(1816), xyz(0,0,1)-xyz(0,0,0)
laub = Batch([foliage('Laub '+h,h) for h in ('31502b','4a7434','689a3e','8bb14d','aac85d','38592c','527b36','6f9b43','f6efe4','2a4728','3d6334','598443','6b333d','8e4a51','3c5d35','55793f','769749','96b05a','e7b7c1')])
blüte = Batch([foliage('Blüte '+h,h) for h in ('47743c','d6352b','f6c832','fcf4e8','ee7fa2','7d4ea6','f2843a','a8283a')])
holz = city_parts()
LINDE, KASTANIE, EIBE, WALD, BUCHE = (1,2,3,4), (5,6,7,2), (9,10,11,11), (14,15,16,17), (12,12,13,13)
ROT, GELB, WEISS, ROSA, LILA, ORANGE, DUNKELROT = range(1,8)


def knolle(c, r, h, ton, n):
    """One mass of a crown: a dented ball, dark below and light above, with n sprays of leaves on it."""
    dreh = grün.uniform(0.,tau)
    ringe = [[c+xyz(r*w*k*cos(dreh+t+i*tau/6),r*w*k*sin(dreh+t+i*tau/6),h*(t+grün.uniform(-.1,.1))) for i in range(6) for k in (grün.uniform(.84,1.16),)] for t,w in ((-.55,.72),(.02,1.),(.58,.7))]
    unten, oben = c-auf*h*.92, c+auf*h*1.02
    for i in range(6):
        j = (i+1)%6
        laub.face([unten,ringe[0][j],ringe[0][i]],ton[0])
        laub.face([ringe[0][i],ringe[0][j],ringe[1][j],ringe[1][i]],ton[grün.random() < .35])
        laub.face([ringe[1][i],ringe[1][j],ringe[2][j],ringe[2][i]],grün.choice(ton[1:3]))
        laub.face([ringe[2][i],ringe[2][j],oben],grün.choice(ton[1:]))
    for i in range(n):
        a, t = i*2.399+dreh, grün.uniform(-.55,.95)
        reich = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+auf*h*t
        fuß, spitze = c+reich*.82, c+reich*grün.uniform(1.12,1.36)+auf*h*.1
        v = xyz(-sin(a),cos(a),0)*r*grün.uniform(.16,.28)
        mitte = fuß.lerp(spitze,.5)+auf*h*.08
        laub.face([fuß,mitte+v,spitze,mitte-v],grün.choice(ton[1:] if t > .05 else ton[:2]))
        s = grün.choice((-1,1))
        ende = spitze+s*v*1.1+auf*h*grün.uniform(-.1,.12)
        laub.face([mitte,mitte.lerp(ende,.5)+auf*h*.07,ende,mitte.lerp(ende,.55)-auf*h*.05],grün.choice(ton[1:]))


def waldbaum(x, d, z, h, ton=WALD, weit=1., n=7):
    """A tree of the woods, seen from afar."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.15),(x,d,z+.4*h),.034*h,'Bark',.02*h,n=4)
    dreh = grün.uniform(0,tau)
    for i,(aus,hoch,r) in enumerate([(.17,.46,.23)]*3+[(.03,.72,.23)]):
        a = dreh+i*tau/3+grün.uniform(-.25,.25)
        aus, r = aus*h*weit*grün.uniform(.85,1.15), r*h*weit*grün.uniform(.88,1.14)
        knolle(xyz(x+aus*cos(a),d+aus*sin(a),z+h*hoch*grün.uniform(.96,1.04)),r,1.08*r/weit,ton,n)
    span.finish()


def fichte(x, d, z, h):
    """A spruce: four tiers of hanging boughs."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.15),(x,d,z+.3*h),.028*h,'Bark',.02*h,n=4)
    dreh = grün.uniform(0.,tau)
    for t,r,l in ((.16,.2,.36),(.36,.165,.32),(.55,.12,.27),(.74,.075,.27)):
        spitze = xyz(x,d,z+h*(t+l))
        kante = [xyz(x+h*r*k*cos(dreh+t*9+tau*i/10),d+h*r*k*sin(dreh+t*9+tau*i/10),z+h*(t-(.035 if i%2 else -.02))) for i in range(10) for k in (1.1 if i%2 else .72,)]
        for i in range(10):
            laub.face([kante[i],kante[(i+1)%10],spitze],grün.choice(EIBE[:3] if i%2 else EIBE[1:]))
        laub.face(kante[::-1],EIBE[0])
    span.finish()


def büschel(p, r, h, ton, n, blatt=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+grün.uniform(-.4,.4), grün.uniform(-.85,1.)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+aus*r*sqrt(1-.8*u*u)+auf*h*u
        b = p.lerp(e,1.08-blatt)
        m, t = b.lerp(e,.52)+auf*.1*h*blatt, quer*r*blatt*grün.uniform(.2,.33)
        laub.face([b,m-t,e,m+t],grün.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(e,grün.uniform(.35,1.05))
            s = q+(aus*.3+quer*grün.choice((-.42,.42))+auf*grün.uniform(-.3,.24))*r*blatt
            w = (s-q).cross(auf).normalized()*r*blatt*grün.uniform(.1,.17)
            m = q.lerp(s,.6)+auf*.05*r*blatt
            laub.face([q,m-w,s,m+w],grün.choice(ton[1:] if u > -.1 else ton[:2]))


def kern(x, d, z, r, h, ton):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    ringe = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (grün.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(ringe,ringe[1:]):
        for i in range(9):
            laub.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],ton)
    laub.face(ringe[-1],ton)
    laub.face(ringe[0][::-1],ton)


def baum(x, d, z, h, ton=LINDE, weit=1., äste=34, n=10, blatt=.72, stamm=.3, kerzen=0):
    """A broadleaf tree near the viewer. kerzen is the number of flower spikes of a chestnut."""
    span = TreeSpan(x,d,z,laub,holz)
    holz.tube((x,d,z-.12),(x,d,z+.44*h),.028*h,'Bark',.016*h,6)
    kern(x,d,z+h*(stamm+.95)/2,.18*h*weit,.225*h*(1.2-stamm)/.86,ton[0])
    for j in range(äste):
        t, a = (j+.5)/äste, 2.4*j+grün.uniform(-.2,.2)
        w = weit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stamm+(.86-stamm)*t)
        if j%3 == 0:
            holz.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*grün.uniform(.16,.2)*(18/äste)**.36
        büschel(xyz(*c),k*weit,k,ton,n,blatt)
        if j < kerzen:
            q = xyz(c[0]+.7*k*weit*cos(a),c[1]+.7*k*weit*sin(a),c[2]+.75*k)
            for e in (xyz(1,0,0)*.028*h,xyz(0,1,0)*.028*h):
                laub.face([q-e,q+e,q+auf*.085*h],8)
    span.finish()


def strauch(x, d, z, r, ton=None):
    ton = ton or grün.choice((LINDE,KASTANIE,LINDE))
    span = TreeSpan(x,d,z,laub,holz)
    kern(x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(10):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/10)
        büschel(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grün.uniform(.7,1.)),.44*r,.38*r,ton,7,.86)
    span.finish()


def kugelbaum(p, x, d, z=.03):
    """A small round tree in a tub."""
    p.block(x,d,z+.12,.3,.3,.26,'Weiß')
    p.block(x,d,z+.255,.24,.24,.01,'Erde')
    holz.tube((x,d,z+.2),(x,d,z+.8),.024,'Bark',.02,5)
    strauch(x,d,z+.62,.34,LINDE)


def kegel(x, d, z, h, r, ton=EIBE, n=60):
    """A clipped yew: a cone of short dark sprays."""
    span = TreeSpan(x,d,z,laub,holz)
    ringe = [[xyz(x+r*w*cos(tau*i/9),d+r*w*sin(tau*i/9),z+h*t) for i in range(9)] for t,w in ((0.,.86),(.35,.62),(.7,.29),(.96,.02))]
    for a,b in zip(ringe,ringe[1:]):
        for i in range(9):
            laub.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],ton[0])
    for j in range(n):
        t, a = 1-sqrt(1-(j+.5)/n), 2.4*j
        q = xyz(x+r*(1-t)*.86*cos(a),d+r*(1-t)*.86*sin(a),z+h*t*.97)
        aus, quer = xyz(cos(a),sin(a),.9)-xyz(0,0,0), xyz(-sin(a),cos(a),0)-xyz(0,0,0)
        k = .2*r*(1.2-t)
        laub.face([q-quer*k,q+aus*k*.6-auf*k*.6,q+quer*k,q+aus*k*.9+auf*k],grün.choice(ton[1:]))
    span.finish()


def blume(x, d, z, m, k=.075):
    """A flower head over two leaves."""
    a = grün.uniform(0.,pi)
    s, t, q = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k, xyz(x,d,z+.006*(len(blüte.fs)//2%7))
    blüte.face([q-s*1.1-auf*.014,q-t*.8,q+s*1.1+auf*.014,q+t*.8],0)      # tilted, so that neighbours never share a plane
    q = q+auf*grün.uniform(.03,.06)
    blüte.face([q-s*.62-t*.5,q+s*.5-t*.62,q+s*.62+t*.5+auf*.02,q-s*.5+t*.62+auf*.02],m)


def beet(x, d, z, r, farben=(ROT,GELB,WEISS), n=14):
    """A small bed or tub of flowers."""
    for j in range(n):
        a, w = 2.4*j, r*sqrt((j+.5)/n)
        blume(x+w*cos(a),d+w*sin(a),z+grün.uniform(.02,.08),grün.choice(farben))


def gepflanzt(was):
    """Hand over what has been planted so far."""
    if laub.fs:
        laub.flush('Crown clusters • '+was)['breeze'] = .32
    if blüte.fs:
        blüte.flush('Terrace flowers • '+was)['breeze'] = .2
    if holz.vs:
        holz.draw('Bark • '+was,0,0,0)
        holz.__init__()


# --- Small things -----------------------------------------------------------------------------------------------------
def sitzt(q, u, v, z, m, h=.4):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Haut',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,wurf.choice(HAAR),.06*h,n=6)


def steht(q, u, v, z, m, h=.38, schritt=.045):
    for s in (-1,1):
        q.tube((u+s*schritt*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,wurf.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Haut',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,wurf.choice(HAAR),.06*h,n=6)


def tisch(p, x, d, z, dreh, gäste=2):
    q = Teil(p,x,d,z,dreh)
    q.vertical(0,0,0.,.2,.016,'Eisen',n=5)
    q.vertical(0,0,.2,.22,.17,'Weiß',n=9)
    n = 4 if gäste > 2 else 2
    for i in range(n):
        a = tau*i/n
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Holz')
        if i < gäste:
            sitzt(q,.27*cos(a),.27*sin(a),.16,wurf.choice(KLEIDER))


def biertisch(p, x, d, z, dreh, gäste=4):
    """A long table between two benches."""
    q = Teil(p,x,d,z,dreh)
    q.block(0,0,.225,1.05,.24,.025,'Holz')
    for v in (-.24,.24):
        q.block(0,v,.13,1.05,.12,.025,'Holz')
        for u in (-.42,.42):
            q.block(u,v,.055,.04,.1,.12,'Eisen')
    for u in (-.42,.42):
        q.block(u,0,.1,.04,.18,.22,'Eisen')
    for i in range(gäste):
        sitzt(q,(i//2-.8+.55*(i%2))*.36,(-.24,.24)[i%2],.14,wurf.choice(KLEIDER))
    for i in range(3):
        q.vertical(-.3+.3*i,wurf.uniform(-.06,.06),.237,.29,.02,'Tuch gelb',n=5)


def bank(p, x, d, z, dreh, gäste=0):
    q = Teil(p,x,d,z,dreh)
    for u in (-.26,.26):
        q.block(u,0,.07,.045,.19,.18,'Eisen')
    q.block(0,0,.17,.72,.2,.03,'Weiß')
    q.block(0,.11,.29,.72,.03,.14,'Weiß')
    for i in range(gäste):
        sitzt(q,-.16+.3*i,-.01,.18,wurf.choice(KLEIDER))


def rad(p, x, d, z, a, m, fahrer=None, k=1.15):
    """A bicycle, with someone on it or on its stand."""
    q = Teil(p,x,d,z,a,k)
    for u in (-.17,.17):
        zug(q,[(u+.115*cos(tau*i/9),0,.125+.115*sin(tau*i/9)) for i in range(10)],.012,'Gummi',3)
    for f,t in (((-.17,.125),(-.05,.27)),((-.05,.12),(-.05,.3)),((-.05,.12),(.12,.29)),((.17,.125),(.11,.33)),((-.05,.27),(.12,.29)),((-.17,.125),(-.05,.12))):
        q.tube((f[0],0,f[1]),(t[0],0,t[1]),.011,m,n=4)
    q.tube((.1,-.075,.34),(.1,.075,.34),.011,'Eisen',n=4)
    q.block(-.06,0,.31,.1,.05,.025,'Dunkel')
    if fahrer:
        q.tube((-.06,0,.32),(.0,0,.5),.052,fahrer,.06,6)
        q.vertical(.02,0,.5,.6,.032,'Haut',.036,n=6)
        q.vertical(.018,0,.575,.625,.042,wurf.choice(HAAR),.026,n=6)
        for s in (-1,1):
            q.tube((-.05,s*.03,.32),(.03,s*.035,.22),.026,'39506a',n=4)
            q.tube((.03,s*.035,.22),(-.04+s*.03,s*.035,.09),.02,'39506a',n=4)
            q.tube((.0,s*.05,.48),(.1,s*.065,.35),.016,fahrer,n=4)


def pferd(q, u, v, z, a, m, mähne='Mähne', k=1., steigt=0., schritt=.1):
    """A horse that walks along its own u, or rears up by the angle steigt."""
    r = Teil(q,u,v,z,a,k)
    c, s = cos(steigt), sin(steigt)
    P = lambda x,y,w: (-.24+c*(x+.24)-s*(w-.36),y,.36+s*(x+.24)+c*(w-.36))         # turned about the hind quarters
    for x0,x1,r0,r1,z0,z1 in ((-.36,-.26,.07,.125,.5,.5),(-.26,-.06,.125,.115,.5,.48),(-.06,.14,.115,.12,.48,.49),(.14,.27,.12,.075,.49,.54)):
        r.tube(P(x0,0,z0),P(x1,0,z1),r0,m,r1,8)
    r.tube(P(.18,0,.54),P(.37,0,.8),.088,m,.055,7)
    r.tube(P(.34,0,.81),P(.52,0,.7),.055,m,.032,6)
    for t in (-1,1):
        r.tube(P(.345,t*.03,.84),P(.35,t*.035,.91),.016,m,.004,4)
        for x0,f in ((.17,1.),(-.27,-1.)):
            if steigt and f > 0:
                g, h = P(x0+.17,t*.07,.32), P(x0+.03,t*.07,.2)
            else:
                g, h = (x0+t*f*schritt*.5,t*.065,.22), (x0+t*f*schritt,t*.065,0.)
                if steigt:
                    g, h = (-.3+t*.03,t*.075,.2), (-.24+t*.05,t*.075,0.)
            r.tube(P(x0,t*.06,.46),g,.042,m,.027,5)
            r.tube(g,h,.027,m,.024,5)
    for i in range(4):
        r.tube(P(.2+.05*i,0,.6+.075*i),P(.13+.05*i,0,.63+.075*i),.03,mähne,.008,4)
    r.tube(P(-.35,0,.55),P(-.46,0,.4),.03,mähne,.035,5)
    r.tube(P(-.46,0,.4),P(-.48,0,.2),.035,mähne,.008,5)
    return r, P


def fiaker(p, x, d, z, a):
    """An open carriage behind two horses, with a coachman in a bowler hat and three guests."""
    q = Teil(p,x,d,z,a)
    for t,m in ((-1,'Schimmel'),(1,'Fuchs')):
        pferd(q,1.12,t*.17,0.,0.,m,'Mähne' if t < 0 else 'Dunkel',.98,schritt=t*.1)
    q.tube((.2,0,.24),(1.5,0,.42),.016,'Holz',n=4)
    for t in (-1,1):
        q.tube((.86,t*.17,.6),(.12,t*.04,.62),.007,'Dunkel',n=3)
    for u,r in ((-.5,.21),(.12,.16)):
        for t in (-1,1):
            zug(q,[(u+r*cos(tau*i/12),t*.25,r+.01+r*sin(tau*i/12)) for i in range(13)],.018,'Lack schwarz',4)
            for i in range(4):
                b = pi*i/4
                q.tube((u-r*cos(b),t*.25,r+.01-r*sin(b)),(u+r*cos(b),t*.25,r+.01+r*sin(b)),.009,'Tuch gelb',n=3)
        q.tube((u,-.25,r+.01),(u,.25,r+.01),.016,'Eisen',n=4)
    rings(q,[[(u,v,w) for u,v in ((-.72,-.15),(.02,-.15),(.02,.15),(-.72,.15))] for w in (.25,)]+[[(-.82,-.22,.48),(.06,-.22,.36),(.06,.22,.36),(-.82,.22,.48)]],'Lack schwarz')
    q.block(-.6,0,.42,.2,.38,.1,'Tuch rot')
    q.block(-.72,0,.54,.06,.4,.24,'Tuch rot')
    q.block(-.16,0,.4,.16,.38,.08,'Tuch rot')
    for i in range(4):                              # the folded hood
        b = radians(100+22*i)
        q.face([(-.72+.02*i,-.23,.5),(-.72+.02*i,.23,.5),(-.72+.3*cos(b),.23,.5+.3*sin(b)),(-.72+.3*cos(b),-.23,.5+.3*sin(b))],'Lack schwarz')
    q.block(.16,0,.52,.16,.3,.05,'Leder')
    q.block(.12,0,.42,.05,.26,.2,'Lack schwarz')
    sitzt(q,.16,0.,.54,'Lack schwarz',.42)
    q.vertical(.16,0,.8,.815,.075,'Dunkel',n=8)
    q.vertical(.16,0,.81,.87,.05,'Dunkel',.04,n=8)
    q.tube((.2,.06,.68),(.44,.05,.62),.018,'Lack schwarz',n=4)
    for u,v,m in ((-.6,-.1,'f1e6d2'),(-.6,.1,'c9503f'),(-.16,.08,'5e7f63')):
        sitzt(q,u,v,.45,m,.4)


def figur(p, x, d, z, k=1., m='Marmor'):
    """A baroque statue on its pedestal."""
    q = Teil(p,x,d,z,wurf.uniform(-.4,.4),k)
    q.block(0,0,.05,.36,.36,.1,'Domstein')
    q.block(0,0,.27,.26,.26,.36,'Domstein')
    q.block(0,0,.47,.34,.34,.05,'Domstein')
    lathe(q,0,0,[(.49,.09),(.62,.1),(.78,.075),(.92,.1),(1.,.045)],m,7)
    q.vertical(0,0,.99,1.12,.045,m,.05,n=7)
    s = wurf.choice((-1,1))
    zug(q,[(s*.08,0,.95),(s*.2,-.03,1.),(s*.18,-.05,1.18)],.026,m,5)
    zug(q,[(-s*.08,0,.94),(-s*.16,-.05,.82),(-s*.06,-.1,.76)],.026,m,5)
    q.tube((s*.05,.06,.5),(s*.1,.07,.84),.05,m,.03,5)


def vase(p, x, d, z, k=1., farben=(ROT,ROSA)):
    lathe(p,x,d,[(z,.07*k),(z+.04*k,.07*k),(z+.07*k,.035*k),(z+.13*k,.09*k),(z+.25*k,.13*k),(z+.28*k,.14*k),(z+.28*k,.11*k)],'Domstein',10)
    beet(x,d,z+.28*k,.13*k,farben,7)


# --- The flower garden on this bank -----------------------------------------------------------------------------------
group('20  •  Blumengarten')
GARTEN = 3.6,-30.,.0855                             # its middle and its turn: the axis points at the fortress
TIEF, WEIT = 15.4,4.4                               # half its length and half its width


def feld(q, u0, u1, v0, v1, z, m, schritt=1.3):
    """Level ground in cells."""
    n, k = max(1,round((u1-u0)/schritt)), max(1,round((v1-v0)/schritt))
    for i in range(n):
        for j in range(k):
            a, b, c, e = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n, v0+(v1-v0)*j/k, v0+(v1-v0)*(j+1)/k
            q.face([(a,c,z),(b,c,z),(b,e,z),(a,e,z)],m)


def balustrade(p, a, b, z, h=.34, vasen=True, abstand=2.1):
    """Stone balusters between posts from a to b, with vases on the posts."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Teil(p,(a[0]+b[0])/2,(a[1]+b[1])/2,z,atan2(b[1]-a[1],b[0]-a[0]))
    q.block(0,0,.03,l,.17,.1,'Domstein')
    q.block(0,0,h-.02,l,.16,.05,'Domstein')
    n = max(1,round(l/abstand))
    for i in range(n+1):
        u = (i/n-.5)*l
        q.block(u,0,h/2+.01,.2,.2,h+.06,'Domstein')
        q.block(u,0,h+.05,.26,.26,.04,'Gesims')
        if vasen and i%2 == 0:
            vase(p,*q.ort(u,0.)[:2],z+h+.07,.9)
        for j in range(round(l/n/.17)-1 if i < n else 0):
            q.vertical(u+.17*(j+1),0,.08,h-.04,.034,'Domstein',.026,n=5)


def parterre(g, u0, u1, v0, v1, innen, unten):
    """A lawn in a low box hedge with a border of flowers and a scroll of red and white. innen and unten say on which side the axis and the basin lie."""
    w, l = u1-u0, v1-v0
    X = lambda a, b: g.ort(u0+a if innen else u1-a,v0+b if unten else v1-b)[:2]
    feld(g,u0,u1,v0,v1,.05,'Rasen')
    for m,k,weit in ((ROT,.26,.1),(GELB,.36,.1),(WEISS,.46,.1)):                    # the border, in three rows
        ecken = [(k,k),(w-k,k),(w-k,l-k),(k,l-k),(k,k)]
        for (a,b),(c,e) in zip(ecken,ecken[1:]):
            n = round(hypot(c-a,e-b)/.115)
            for i in range(n):
                t = (i+.5)/n
                blume(*X(a+(c-a)*t+grün.uniform(-.02,.02),b+(e-b)*t+grün.uniform(-.02,.02)),.07,m if grün.random() < .97 else ORANGE)
    welle, mitte = (l-2.)/2, w/2
    lage = lambda b: mitte+.42*(w/2-.55)/.7*sin(tau*(b-1.)/welle)*1.35
    n = round((l-2.)*1.35/.1)
    for i in range(n):                              # the scroll
        b = 1.+(l-2.)*(i+.5)/n
        s = (lage(b+.02)-lage(b-.02))/.04
        k = 1/sqrt(1+s*s)
        for o,m in ((-.17,WEISS),(-.06,ROT),(.05,ROT),(.16,WEISS)):
            blume(*X(lage(b)+o*k+grün.uniform(-.015,.015),b-o*k*s+grün.uniform(-.015,.015)),.07,m)
    for i in range(4):                              # a rosette in each of its bends
        b, seite = 1.+welle*(.25+.5*i), (-1)**i
        a = mitte-seite*.36*(w/2-.55)/.7
        for r,m,anzahl in ((.36,ORANGE,20),(.26,GELB,14),(.15,DUNKELROT,8),(.05,WEISS,2)):
            for j in range(anzahl):
                t = tau*j/anzahl
                blume(*X(a+r*cos(t),b+r*sin(t)),.07,m)


g = Teil(p := city_parts(),*GARTEN[:2],0.,GARTEN[2])
feld(g,-WEIT,WEIT,-TIEF-2.,TIEF,.03,'Kies',1.6)
p.draw('Gravel',0,0,0)
LAWN = (.8,3.25)
p, hecken = city_parts(), city_parts()
g, h = (Teil(b,*GARTEN[:2],0.,GARTEN[2]) for b in (p,hecken))
for s in (-1,1):
    for t in (-1,1):
        u0, u1 = sorted((s*LAWN[0],s*LAWN[1]))
        v0, v1 = sorted((t*2.35,t*13.3))
        parterre(g,u0,u1,v0,v1,s > 0,t > 0)
        for a,b,c,e in ((u0,v0,u1,v0),(u1,v0,u1,v1),(u1,v1,u0,v1),(u0,v1,u0,v0)):       # box round the lawn
            l = hypot(c-a,e-b)
            Teil(h,(a+c)/2,(b+e)/2,.03,atan2(e-b,c-a)).block(0,0,.06,l+.13,.13,.13,'Buchs')
        for a,b in ((u0,v0),(u1,v0),(u1,v1),(u0,v1)):
            x, d, _ = g.ort(a,b)
            kegel(x,d,.03,.92,.24)
    for v0,v1 in ((-13.6,-8.2),(-7.4,-1.5),(1.5,7.4),(8.2,13.6)):                       # clipped hedges along the outer walks
        h.block(s*(WEIT-.22),(v0+v1)/2,.3,.4,v1-v0,.6,'Buchs')
        for i in range(round((v1-v0)/.13)):
            for o in (-.2,.2):
                x, d, _ = h.ort(s*(WEIT-.22)+o,v0+.13*(i+.5))
                k, q = grün.uniform(.05,.08), xyz(x,d,grün.uniform(.5,.62))
                a = grün.uniform(0.,tau)
                e = xyz(cos(a),sin(a),.7)-xyz(0,0,0)
                f = xyz(-sin(a),cos(a),0)-xyz(0,0,0)
                laub.face([q-f*k,q-e*k,q+f*k,q+e*k],grün.choice((9,10,11,11)))
    for v in (-7.8,-1.05,1.05,7.8):
        figur(p,*g.ort(s*(WEIT-.22),v)[:2],.03,1.02)
    for v,n in ((-10.6,2),(-4.4,1),(4.4,2),(10.8,0)):
        bank(p,*g.ort(s*(WEIT-.62),v)[:2],.03,GARTEN[2]-s*pi/2,n)
hecken.draw('Clipped hedges • Garten',0,0,0)
p.draw('Continuous park',0,0,0)
p = city_parts()
g = Teil(p,*GARTEN[:2],0.,GARTEN[2])
balustrade(p,g.ort(-WEIT-.1,TIEF-.1)[:2],g.ort(-.85,TIEF-.1)[:2],.03)
balustrade(p,g.ort(.85,TIEF-.1)[:2],g.ort(WEIT+.1,TIEF-.1)[:2],.03)
balustrade(p,g.ort(-WEIT-.1,-1.)[:2],g.ort(-WEIT-.1,TIEF-.5)[:2],.03,vasen=False)
balustrade(p,g.ort(-WEIT-.1,-TIEF-2.)[:2],g.ort(-WEIT-.1,-2.2)[:2],.03,vasen=False)
for s in (-1,1):
    figur(p,*g.ort(s*.85,TIEF-.1)[:2],.42,1.1)
for s in (-1,1):
    for i in range(4):
        x, d, _ = g.ort(s*(1.05+1.12*i),-TIEF-1.9)
        p.block(x,d,.34,.24,.24,.7,'Domstein')
        p.block(x,d,.71,.31,.31,.05,'Gesims')
        if i:
            for z in (.16,.56):
                p.tube(g.ort(s*(1.05+1.12*i-1.),-TIEF-1.9,z),g.ort(s*(1.05+1.12*i-.12),-TIEF-1.9,z),.014,'Eisen',n=4)
            for j in range(8):
                x, d, _ = g.ort(s*(1.05+1.12*i-1.+.125*j),-TIEF-1.9)
                p.vertical(x,d,.1,.68,.011,'Eisen',n=4)
        else:
            vase(p,x,d,.74,1.1,(ROT,WEISS,ROSA))
lathe(g,0,0,[(-.05,1.72),(.1,1.72),(.12,1.6),(.3,1.56),(.34,1.62),(.38,1.62),(.38,1.36),(.1,1.36)],'Domstein',36,caps=False)      # the basin
lathe(g,0,0,[(.0,.5),(.24,.46),(.4,.34),(.52,.2)],'Fels',9,.3)
pf, P = pferd(g,0.,0.,.42,-2.2,'Bronze','Bronze',1.5,steigt=.62)
for t in (-1,1):                                    # the wings of Pegasus
    for i in range(6):
        a = 1.15+.24*i
        q0, q1 = P(.1-.04*i,t*.1,.6), P(.1-.04*i,t*.1,.6)
        e = (q0[0]-(.52-.03*i)*sin(a)*.8,t*(.16+.05*i),q0[2]+(.5-.04*i)*cos(a-.75))
        f = [(q0[0]+.03,q0[1],q0[2]),(q0[0]-.05,q0[1],q0[2]-.03),(e[0]-.05,e[1],e[2]-.04),(e[0]+.02,e[1],e[2]+.02)]
        pf.face(f,'Bronze')
        pf.face(f[::-1],'Bronze')
p.draw('Steine des Gartens',0,0,0)
stilles = material('Fjord').copy()
stilles.name = 'Brunnenwasser'
x, d, _ = g.ort(0.,0.)
mesh('Brunnen',[xyz(x+1.4*cos(tau*i/36),d+1.4*sin(tau*i/36),.27) for i in range(36)],[tuple(range(36))],stilles)
gepflanzt('Garten')

# --- Streets and houses of this bank ----------------------------------------------------------------------------------
group('21  •  Rechtes Ufer')
G = lambda u, v: Teil(None,*GARTEN[:2],0.,GARTEN[2]).ort(u,v)[:2]
p = city_parts()
g = Teil(p,*GARTEN[:2],0.,GARTEN[2])
for u0,u1,ende in ((-6.75,-6.35,22.2),(-4.85,-4.5,22.4),(4.5,4.85,15.9),(6.3,6.7,20.6)):
    feld(g,u0,u1,-22.,ende,.032,'Platten',2.)
for v in np.arange(-20.4,20.,2.9):
    for u0,u1 in ((-6.35,-4.85),(4.85,6.3)):
        if u0 < 0 or v < 15.:
            g.face([(u0,float(v),.032),(u1,float(v),.032),(u1,float(v)+.14,.032),(u0,float(v)+.14,.032)],'Platten')
feld(p,-2.4,6.9,-13.2,-7.6,.036,'Platten',1.6)
p.draw('Quay coping',0,0,0)
NAHFARBEN = ('Putz rosa','Putz creme','Putz minze','Putz ocker','Putz himmel','Putz gelb','Putz weiß','Putz lachs','Putz creme','Putz grau')


def bürgerhaus(p, x, d, dreh, w, l, n, putz, dach=None, g=.5, fronten=(0,), kästen=True, läden=None, form='falten'):
    """A house near the viewer, with sash bars, shutters and flower boxes."""
    q = haus(p,x,d,0.,dreh,w,l,n,putz,dach,g,2,fronten,form=form,achse_=.52)
    m = max(2,round((w-.14)/.52))
    t = (w-.16)/m
    for k in range(1,n):
        for i in range(m):
            u = (i-(m-1)/2)*t
            z = k*g+.1+.17*g
            if läden:
                for s in (-1,1):
                    q.block(u+s*.17,-l/2-.02,z+.28*g,.1,.025,.6*g,läden)
            if kästen and (k+i)%2 == 0:
                q.block(u,-l/2-.09,z-.05,.3,.1,.07,'Holz')
                for j in range(5):
                    a, b, c = q.ort(u-.12+.06*j,-l/2-.09,z)
                    blume(a,b,c,ROT if (k*7+i)%3 else ROSA,.055)
    return q


REIHEN = []                                         # x, d of the front, turn, width, depth, storeys, colour, shutters
x = -3.3
for w,n,putz,laden_ in ((2.3,4,'Putz creme','Lack grün'),(2.55,3,'Putz rosa',None),(2.2,4,'Putz minze',None),(2.6,3,'Putz ocker','Lack grün'),(2.4,4,'Putz himmel',None)):
    REIHEN.append((x-w/2,-29.2,.03,w-.03,2.4,n,putz,laden_))
    x -= w
p = city_parts()
for x,d,a,w,l,n,putz,laden_ in REIHEN:
    bürgerhaus(p,x,d+l/2,a,w,l,n,putz,läden=laden_,fronten=(0,1) if x > -5. else (0,))
for v in (-14.5,-10.4,-6.2,-2.2,2.4,6.4,10.6,14.4):  # round trees in tubs along both sides of the garden
    kugelbaum(p,*G(-5.05,v),0.)
    if v > -12.:
        kugelbaum(p,*G(4.98,v),0.)
p.draw('Häuser am Garten',0,0,0)
for x,d,h in ((-13.2,-18.6,2.1),(-10.9,-21.6,2.3),(-8.2,-22.,2.4),(-5.4,-22.4,2.2)):
    baum(x,d,0.,h,wurf.choice((LINDE,LINDE,BUCHE,KASTANIE)),1.15,26,9)

def flügel(p, x, d, dreh, w, l, n, putz, dach='Dach grau', g=.52, hoch=.75, fronten=(0,), giebel=False, achse_=.56):
    """A wing under a hipped roof, with a cornice and a taller first floor."""
    q = Teil(p,x,d,0.,dreh)
    h = n*g+.12
    rings(q,[rekt(w/2,l/2,-.4),rekt(w/2,l/2,h)],putz,caps=False)
    rings(q,[rekt(w/2+.006,l/2+.006,-.4),rekt(w/2+.006,l/2+.006,.14)],'Sockel',caps=False)
    rings(q,[rekt(w/2+.02,l/2+.02,h-.12),rekt(w/2+.09,l/2+.09,h-.03),rekt(w/2+.09,l/2+.09,h)],'Gesims')
    rings(q,[rekt(w/2+.015,l/2+.015,g-.03),rekt(w/2+.035,l/2+.035,g),rekt(w/2+.035,l/2+.035,g+.03)],'Gesims',caps=False)
    walm(q,w,l,h,hoch,dach,.12)
    for f,breit,aus,k in seiten(q,w,l):
        if k in fronten:
            fassade(f,breit,-aus,n,g,2,0,False,achse_)
            m = max(2,round((breit-.14)/achse_))
            for i in range(m):                      # arches along the ground floor
                u = (i-(m-1)/2)*(breit-.16)/m
                arch(f,u,-aus-.012,.0 if i == m//2 else .1,.3,.4,.14,'Dunkel' if i == m//2 else 'smoke',7)
    for u in np.arange(-w/2+1.1,w/2-1.,2.2):
        q.block(float(u),.18,h+.8*hoch,.2,.16,.6,'Schornstein')
        q.block(float(u),-l/4-.02,h+.2,.3,.3,.3,putz)
        tafel(q,float(u)-.09,float(u)+.09,h+.1,h+.3,-l/4-.182,'Fensterlicht')
        sattel(q,.34,.34,h+.35,.14,dach,None,.03,u=float(u),v=-l/4-.02)
    if giebel:
        y = -l/2-.1
        q.block(0,-l/2-.03,h/2,2.,.14,h,putz)
        sattel(q,2.,.5,h,.6,dach,putz,.05,v=-l/2+.13,ort='Gesims')
        for u in (-.95,-.34,.34,.95):
            q.block(u,y-.01,h/2,.11,.05,h-.02,'Gesims')
        fassade(q,1.9,y,n,g,2,1,False,.62)
        arch(q,0,y-.014,0.,.42,.48,.2,'Holz',8)
        for u in (-.62,.62):
            arch(q,u,y-.014,.0,.3,.42,.15,'smoke',7)
        q.block(0,y-.1,g+.02,1.2,.26,.05,'Gesims')
        for i in range(9):
            q.vertical(-.56+.14*i,y-.2,g+.04,g+.2,.012,'Eisen',n=4)
        q.tube((-.58,y-.2,g+.2),(.58,y-.2,g+.2),.014,'Eisen',n=4)
        q.face([(.16*cos(tau*i/10),y-.03,h+.24+.13*sin(tau*i/10)) for i in range(10)],'Weiß')
    return q


def dachgarten(p, x, d, dreh, w, l, h, putz, gäste=2):
    """A low annexe with a planted roof terrace."""
    q = Teil(p,x,d,0.,dreh)
    rings(q,[rekt(w/2,l/2,-.4),rekt(w/2,l/2,h+.16)],putz,caps=False)
    rings(q,[rekt(w/2+.04,l/2+.04,h+.12),rekt(w/2+.04,l/2+.04,h+.19),rekt(w/2-.07,l/2-.07,h+.19),rekt(w/2-.07,l/2-.07,h-.05)],'Gesims',caps=False)
    q.face(rekt(w/2-.05,l/2-.05,h),'Platten')
    n = max(2,round(w/.62))
    for i in range(n):
        u = ((i+.5)/n-.5)*(w-.1)
        arch(q,u,-l/2-.012,0.,.36,.7*h,.16,'Schaufenster' if i%2 else 'Holz',7)
    for u,v,a in ((-w/2+.24,0.,pi/2),(w/2-.24,.1,pi/2),(0.,l/2-.24,0.)):
        lang = (l if a else w)-.6
        r = Teil(q,u,v,h,a)
        r.block(0,0,.09,lang,.2,.18,'Holz')
        for j in range(round(lang/.3)):
            s, t, z = r.ort((j+.5)*.3-lang/2,0.,.16)
            (strauch if (j+round(9*x))%3 == 0 else beet)(s,t,z,.17,*(((ROT,GELB,ROSA,WEISS),9) if (j+round(9*x))%3 else ()))
    s, t, z = q.ort(-.1,-.1,h)
    tisch(p,s,t,z,.4,gäste)
    schirm(p,s,t,z,'Tuch gelb',.5,.8)
    return q


def leine(p, a, b, z):
    """Washing on a line."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Teil(p,*a,z,atan2(b[1]-a[1],b[0]-a[0]))
    for u in (0.,l):
        q.vertical(u,0,-.1,.72,.02,'Holz',n=5)
    q.tube((0,0,.68),(l,0,.68),.006,'Weiß',n=3)
    u = .12
    while u < l-.3:
        w, h, m = wurf.uniform(.16,.34), wurf.uniform(.2,.36), wurf.choice(('Tuch weiß','Tuch weiß','cadbe1','Tuch rot','efc452'))
        for t in (0,1):
            f = [(u,.004-.008*t,.67-h),(u+w,.004-.008*t,.67-h),(u+w,.004-.008*t,.68),(u,.004-.008*t,.68)]
            q.face(f if t else f[::-1],m)
        u += w+.05


def mauerzug(p, punkte, h=.42, m='Putz sand', dicke=.12):
    """A plastered garden wall under a row of tiles."""
    balken(p,[(x,d,-.1) for x,d in punkte],dicke,h+.1,m)
    balken(p,[(x,d,h-.004) for x,d in punkte],dicke+.09,.045,'Dach rostrot')


# Four courts in front of the houses, open towards us.
p, rasen, kies, leute = city_parts(), city_parts(), city_parts(), []
HÖFE = (-3.3,-5.6,-8.15,-10.35,-12.95,-15.35)
for i,x in enumerate(HÖFE):
    mauerzug(p,[(x-.02*(i == 0),-41.2),(x-.02*(i == 0),-29.3)])
for a,b in zip(HÖFE,HÖFE[1:]):                      # the wall along the lane, with a gate to every court
    mitte = (a+b)/2+.35
    for e,f in ((b,mitte-.32),(mitte+.32,a)):
        mauerzug(p,[(e,-41.2),(f,-41.2)],.412)
    for e in (mitte-.32,mitte+.32):
        p.block(e,-41.2,.3,.2,.2,.72,'Putz sand')
        p.block(e,-41.2,.69,.26,.26,.05,'Gesims')
feld(kies,-5.55,-3.36,-41.1,-29.4,.03,'Kies')                                       # the first belongs to a café
for j,(x,d,n,m) in enumerate(((-4.9,-32.,2,'Tuch rot'),(-4.,-33.5,3,'Tuch rot'),(-5.,-35.1,2,'Tuch gelb'),(-3.95,-36.6,2,'Tuch rot'),(-4.95,-38.2,3,'Tuch gelb'),(-4.,-39.6,2,'Tuch rot'))):
    tisch(p,x,d,.03,.5*j,n)
    schirm(p,x,d,.03,m,.56,.92)
for d in (-30.6,-32.7,-34.9,-37.2,-39.4):
    for x in (-3.55,-5.36):
        lathe(p,x,d+.3*(x < -5.),[(.02,.13),(.2,.17),(.2,.14),(.17,.14)],'Dach rostrot',9)
        beet(x,d+.3*(x < -5.),.2,.16,(ROT,ROSA,WEISS,GELB),10)
steht(p,-4.5,-34.4,.03,'eff0ea')
feld(rasen,-8.1,-5.66,-41.1,-34.4,.03,'Rasen')                                      # the second has a roof terrace, an apple tree and beds
feld(kies,-8.1,-5.66,-34.4,-29.4,.03,'Kies')
dachgarten(p,-6.9,-31.6,.0,2.3,2.7,1.02,'Putz sand')
leine(p,(-7.8,-35.6),(-6.,-35.3),.03)
baum(-7.35,-38.6,.03,1.55,(1,2,3,8),1.15,26,9)
for j in range(3):
    x, d = -6.35,-37.1-1.05*j
    p.block(x,d,.09,1.,.62,.16,'Holz')
    p.block(x,d,.165,.92,.54,.02,'Erde')
    for a in range(3):
        for b in range(6):
            blume(x-.38+.15*b,d-.17+.17*a,.17,(ORANGE,WEISS,LILA,GELB)[(a+j)%4],.07)
steht(p,-7.,-36.7,.03,'3f6a8f')
feld(kies,-10.3,-8.2,-41.1,-29.4,.03,'Kies')                                        # the third keeps bicycles under a walnut
baum(-9.35,-36.2,.03,2.1,LINDE,1.2,36,10)
bank(p,-9.3,-37.6,.03,0.,2)
for j in range(4):
    rad(p,-9.9+.34*j,-30.3,.03,1.35,('Lack rot','Lack blau','Lack grün','Lack weiß')[j])
for x,d in ((-8.5,-34.),(-10.,-33.4),(-8.6,-40.2)):
    strauch(x,d,.03,.34)
feld(rasen,-12.9,-10.4,-41.1,-29.4,.03,'Rasen')
baum(-11.8,-33.,.03,1.7,BUCHE,1.05,28,9)
baum(-11.2,-38.8,.03,1.5,(1,2,3,8),1.1,24,9)
tisch(p,-12.1,-36.,.03,.4,3)
schirm(p,-12.1,-36.,.03,'Tuch grün',.56,.92)
feld(rasen,-15.3,-13.,-41.1,-29.4,.03,'Rasen')
baum(-14.2,-35.4,.03,2.,LINDE,1.15,30,9)
baum(-14.,-31.4,.03,1.6,KASTANIE,1.1,26,9)
feld(rasen,-20.,-16.,-41.,-30.2,.03,'Rasen')                                        # a green at the foot of the Kapuzinerberg
for x,d,h in ((-16.7,-39.4,1.8),(-16.9,-34.6,2.),(-16.6,-31.4,1.6),(-18.6,-31.2,1.9)):
    baum(x,d,.03,h,LINDE,1.15,26,9)
bank(p,-17.4,-36.8,.03,1.5,1)
leute += [(-4.6,-30.3,.03,2),(-9.,-32.,.03,2),(-11.,-35.4,.03,1),(-3.95,-42.4,0.,2),(-7.4,-42.5,0.,3),(-11.6,-42.3,0.,2),(-14.2,-42.6,0.,2)]
p.draw('Höfe',0,0,0)

# The front row at the lower edge: low houses with planted roofs.
p = city_parts()
x = -3.5
for j,(w,putz,h) in enumerate(((2.7,'Putz ocker',1.05),(2.4,'Putz weiß',1.3),(2.8,'Putz rosa',1.05),(2.5,'Putz creme',1.25),(2.6,'Putz minze',1.05),(2.6,'Putz gelb',1.2))):
    dachgarten(p,x-w/2,-46.,.02,w-.06,3.1,h,putz,1+j%3)
    x -= w
p.draw('Dachgärten',0,0,0)
rasen.draw('Continuous park',0,0,0)
kies.draw('Gravel',0,0,0)

# Behind them and up to the quay: rows that leave the river in view.
p, reihen = city_parts(), Random(12)
NAHPLAN = Plots()
NAHPLAN.reserve(-8.,-11.6,6.6,8.4,0.,fixed=True)    # the beer garden
for d0,x0,x1,etagen in ((-27.,-24.,-15.8,4),(-21.4,-24.,-11.6,4),(-15.6,-26.,-11.9,4),(-10.3,-27.,-12.4,3)):
    x = x1
    while x > x0:
        w = reihen.choice((2.1,2.4,2.6,2.2))
        n = etagen-(reihen.random() < .4)
        bürgerhaus(p,x-w/2,d0+1.2+.2*(d0 > -12.)*(x1-x)/3,-.06 if d0 > -12. else reihen.uniform(-.03,.03),w-.03,2.3,n,reihen.choice(NAHFARBEN),läden=reihen.choice((None,None,'Lack grün')),form=reihen.choice(('falten','falten','walm','falten','terrasse','sattel')),fronten=(0,1) if x == x1 else (0,))
        x -= w+(.7 if reihen.random() < .2 else 0.)
p.draw('Linzer Gasse',0,0,0)

# On the right a palace round a court, and houses behind it.
p, q0 = city_parts(), city_parts()
PALAIS = 15.9,-34.,.05
q = Teil(p,*PALAIS[:2],0.,PALAIS[2])
A = lambda u, v: q.ort(u,v)[:2]
flügel(p,*A(0.,3.2),PALAIS[2],10.2,2.3,3,'Putz gelb',fronten=(0,),giebel=True)
for s in (-1,1):
    flügel(p,*A(s*4.1,-1.9),PALAIS[2],2.,7.8,2,'Putz gelb',hoch=.7,fronten=(0,1,3))
feld(Teil(q0,*PALAIS[:2],0.,PALAIS[2]),-3.05,3.05,-9.,1.95,.03,'Kies')
q0.draw('Gravel',0,0,0)
q0 = city_parts()
g = Teil(q0,*PALAIS[:2],0.,PALAIS[2])
for s in (-1,1):
    feld(g,*sorted((s*.75,s*2.5)),-5.3,.6,.05,'Rasen')
    for u,v in ((s*1.6,-.6),(s*1.6,-3.9)):
        x, d = A(u,v)
        baum(x,d,.03,1.35,KASTANIE if s < 0 else LINDE,1.1,24,9)
q0.draw('Continuous park',0,0,0)
lathe(q,0.,-2.3,[(-.05,.62),(.26,.62),(.26,.5),(.1,.5)],'Domstein',20,caps=False)
figur(p,*A(0.,-2.3),.0,1.25)
balustrade(p,A(-3.1,-6.1),A(-.7,-6.1),.03)
balustrade(p,A(.7,-6.1),A(3.1,-6.1),.03)
leute += [(*A(-.4,-4.4),.03,2),(*A(.5,-.2),.03,3),(*A(.2,-7.4),.03,2)]
p.draw('Palais',0,0,0)
p = city_parts()
for d0,x0,x1,etagen in ((-46.,12.,24.,2),(-26.4,10.2,25.,4),(-20.4,9.7,26.,3),(-14.6,9.3,12.2,2),(-15.,15.8,27.,2)):
    x = x0
    while x < x1:
        w = reihen.choice((2.1,2.4,2.6,2.2))
        n = max(2,etagen-(reihen.random() < .35))
        bürgerhaus(p,x+w/2,d0+1.2,reihen.uniform(-.03,.03) if d0 < -16. else -.12,w-.03,2.3,n,reihen.choice(NAHFARBEN),läden=reihen.choice((None,None,'Lack grün')),form=reihen.choice(('falten','falten','walm','falten','terrasse','sattel')),fronten=(0,3) if x == x0 else (0,))
        x += w+(.7 if reihen.random() < .2 else 0.)
p.draw('Häuser am Platzl',0,0,0)
gepflanzt('Höfe')

# --- Beer garden and market -------------------------------------------------------------------------------------------
group('22  •  Gastgarten und Markt')
p = city_parts()
feld(p,-11.1,-5.15,-15.5,-7.7,.03,'Kies')
p.draw('Gravel',0,0,0)
p = city_parts()
for x,d,h in ((-10.4,-9.,2.15),(-8.5,-8.7,2.25),(-6.6,-9.,2.1),(-9.5,-11.1,2.2),(-7.5,-11.,2.15),(-5.8,-11.3,2.),(-10.6,-13.2,2.),(-5.7,-14.,1.9)):
    baum(x,d,.03,h,KASTANIE,1.35,40,10,.86,.34,16)
for i,(x,d) in enumerate(((-9.7,-14.9),(-8.2,-14.8),(-6.7,-15.),(-9.2,-13.6),(-7.7,-13.5),(-6.6,-12.7),(-8.6,-12.4),(-8.,-9.8))):
    biertisch(p,x,d,.03,(.06,-.04,.1)[i%3],(6,5,4,6)[i%4])
q = Teil(p,-10.45,-14.6,.03,.12)                    # the bar
rings(q,[rekt(.5,.42,-.1),rekt(.5,.42,.78)],'Holz',caps=False)
tafel(q,-.4,.4,.34,.68,-.432,'Schaufenster')
q.block(0,-.5,.33,.94,.18,.04,'Weiß')
sattel(q,.84,1.,.78,.4,'Dach rostrot','Holz',.1,pi/2)
for i in range(6):
    a, b, m = -.5+i/6, -.5+(i+1)/6, ('Tuch grün','Tuch weiß')[i%2]
    q.face([(a,-.78,.62),(b,-.78,.62),(b,-.44,.76),(a,-.44,.76)],m)
MASTEN = ((-11.,-15.4),(-8.,-15.6),(-5.3,-15.5),(-5.25,-11.9),(-5.3,-8.),(-11.,-11.8),(-11.,-7.9),(-8.,-7.8))
for x,d in MASTEN:
    p.vertical(x,d,-.05,1.12,.022,'Holz',n=5)
for (a,b),(c,e) in ((MASTEN[0],MASTEN[1]),(MASTEN[1],MASTEN[2]),(MASTEN[2],MASTEN[3]),(MASTEN[3],MASTEN[4]),(MASTEN[0],MASTEN[5]),(MASTEN[5],MASTEN[6]),(MASTEN[1],MASTEN[3]),(MASTEN[1],MASTEN[5])):
    seil = [(a+(c-a)*i/12,b+(e-b)*i/12,1.1-.26*sin(pi*i/12)) for i in range(13)]    # strings of bulbs
    zug(p,seil,.005,'Dunkel',3)
    for x,d,z in seil[1:-1]:
        lathe(p,x,d,[(z-.07,.012),(z-.045,.032),(z-.01,.012)],'Laternenglas',5)
mauerzug(p,[(-11.2,-15.7),(-8.5,-15.75)],.3)
mauerzug(p,[(-7.5,-15.75),(-5.05,-15.65),(-5.1,-7.7)],.3)
p.draw('Gastgarten',0,0,0)


def marktstand(p, x, d, a, tuch, waren):
    """A stall with crates under a striped awning."""
    q = Teil(p,x,d,.032,a)
    for u in (-.5,.5):
        for v in (-.3,.3):
            q.tube((u,v,0),(u,v,.72+.1*(v > 0)),.016,'Holz',n=4)
    q.block(0,0,.14,1.,.5,.28,'Holz')
    for i in range(8):
        u, u1, m = -.62+.155*i, -.62+.155*(i+1), tuch if i%2 else 'Tuch weiß'
        q.face([(u,-.5,.62),(u1,-.5,.62),(u1,.42,.86),(u,.42,.86)],m)
        q.face([(u,.42,.85),(u1,.42,.85),(u1,-.5,.61),(u,-.5,.61)],m)
        tafel(q,u,u1,.53,.62,-.502,m)
    for i in range(4):
        for v in (-.13,.12):
            u = -.375+.25*i
            q.block(u,v,.31,.22,.22,.07,'Holz')
            if waren == 'blumen':
                a_, b_, c_ = q.ort(u,v,.34)
                beet(a_,b_,c_,.12,(wurf.choice((ROT,GELB,WEISS,ROSA,LILA,ORANGE)),),8)
            else:
                m = wurf.choice(('c5362a','f2a63c','7fa544','efc452','8e4a51','5d9471'))
                for j in range(5):
                    q.vertical(u+.06*cos(1.3*j),v+.06*sin(1.3*j),.34,.4,.045,m,.025,n=5)
    steht(q,.1,.42,0.,wurf.choice(KLEIDER))


p = city_parts()
for i,(x,d,a,m,w) in enumerate(((-1.55,-12.2,.08,'Tuch rot','obst'),(.1,-12.35,.05,'Tuch grün','blumen'),(3.1,-12.45,.1,'Tuch gelb','blumen'),(4.75,-12.3,.12,'Tuch rot','obst'),(-1.75,-9.7,.0,'Tuch gelb','blumen'),(-.1,-9.85,.04,'Tuch rot','obst'),(4.6,-9.9,.06,'Tuch grün','blumen'))):
    marktstand(p,x,d,a,m,w)
for x,d,m in ((1.55,-11.4,'Tuch rot'),(2.4,-10.1,'Tuch rot'),(1.35,-9.2,'Tuch rot'),(3.1,-9.,'Tuch rot'),(6.4,-11.6,'Tuch grün'),(6.3,-9.6,'Tuch grün')):
    tisch(p,x,d,.032,x,wurf.choice((2,3,3)))
    schirm(p,x,d,.032,m,.62,.98)
p.draw('Grünmarkt',0,0,0)
leute += [(x,d,.035,n) for x,d,n in ((-.8,-11.,3),(.9,-13.,2),(3.9,-11.1,3),(5.4,-10.9,2),(-1.,-8.4,2),(.6,-8.3,2),(2.2,-8.1,3),(5.4,-8.4,2),(2.6,-13.1,2))]
gepflanzt('Markt')

# --- Bridges and boats ------------------------------------------------------------------------------------------------
group('23  •  Brücken und Schiffe')
FAHRT = []                                          # boats under way: bow, course, length, half width and strength of the wake


def mozartsteg(p, x, half=1.75, w=.86):
    """A slim iron footbridge in three spans whose girders grow deeper over the piers."""
    cx, cd, a = SALZACH.bei(SALZACH.quer(x),-.3)
    q, L, P = Teil(p,cx,cd,0.,a), B+half, 1.7
    deck = lambda v: .06+.52*(1-(v/L)**2)
    stützen = (-L+.75,-P,P,L-.75)
    def tief(v):
        for e,f in zip(stützen,stützen[1:]):
            if e <= v <= f:
                return .09+.34*(2*(v-e)/(f-e)-1)**2
        return .2
    vs = np.linspace(-L,L,49)
    for e,f in zip(vs,vs[1:]):
        q.face([(-w/2,e,deck(e)),(w/2,e,deck(e)),(w/2,f,deck(f)),(-w/2,f,deck(f))],'Holz')
        for s in (-1,1):
            u = s*(w/2+.02)
            t = [(u,e,deck(e)-tief(e)),(u,f,deck(f)-tief(f)),(u,f,deck(f)+.05),(u,e,deck(e)+.05)]
            q.face(t if s > 0 else t[::-1],'Brückengrün')
            t = [(u-s*.05,e,deck(e)-tief(e)),(u-s*.05,f,deck(f)-tief(f)),(u,f,deck(f)-tief(f)),(u,e,deck(e)-tief(e))]
            q.face(t if s < 0 else t[::-1],'Stahl')
    for s in (-1,1):
        u = s*(w/2+.02)
        zug(q,[(u,v,deck(v)+.34) for v in vs[::2]],.02,'Brückengrün',5)
        zug(q,[(u,v,deck(v)+.2) for v in vs[::2]],.009,'Brückengrün',3)
        zug(q,[(u+s*.012,v,deck(v)+.045) for v in vs[::2]],.022,'Stahl',4)
        for v in vs[::1]:
            q.vertical(u,v,deck(v)+.03,deck(v)+.34,.011 if abs(v*10%2) > .01 else .02,'Brückengrün',n=3)
        for v in (-L+.35,-P,P,L-.35):               # lamp standards over the piers and at both ends
            q.vertical(u,v,deck(v)-.05,deck(v)+.42,.05,'Brückengrün',.035,n=6)
            x_, d_, z_ = q.ort(u,v,deck(v)+.4)
            laterne(p,x_,d_,z_,.5,15. if s < 0 and v < 0 or s > 0 and v > 0 else 0.)
        r = Teil(q,0.,s*P)
        rings(r,[[(k*a_,.8*k*b_,z) for a_,b_ in ((-.62,0.),(-.42,-.24),(.42,-.24),(.62,0.),(.42,.24),(-.42,.24))] for z,k in ((-1.9,1.12),(deck(P)-.62,1.),(deck(P)-.62,1.1),(deck(P)-.5,1.1))],'Fels')
        q.block(0,s*(L-.32),-.55,w+.5,.86,1.08,'Fels')
    return [(*q.ort(u,v)[:2],deck(v)+.004,n) for u,v,n in ((.12,-4.4,2),(-.12,-2.,1),(.1,.4,3),(-.1,2.9,2),(.12,5.2,1))]


def staatsbrücke(p, x, half=1.95, W=3.3):
    """A road bridge of pale stone on three flat arches."""
    cx, cd, a = SALZACH.bei(SALZACH.quer(x),-.3)
    q, L = Teil(p,cx,cd,0.,a+pi/2), B+half           # u runs towards the old town
    deck = lambda u: .05+.52*(1-(u/L)**2)
    bögen, fuß, stich = ((-3.3,1.42),(0.,1.6),(3.3,1.42)), PEGEL+.05, 1.02
    kanten = [-L]
    for c,h in bögen:
        kanten += [c-h,c+h]
    kanten.append(L)
    for i,(u0,u1) in enumerate(zip(kanten,kanten[1:])):
        offen = i%2
        n = 12 if offen else 3
        c, h = bögen[i//2] if offen else (0.,1.)
        unten = (lambda u: fuß+stich*sqrt(max(0.,1-((u-c)/h)**2))*(1.05 if i == 3 else .98)) if offen else (lambda u: -1.9)
        us = [u0+(u1-u0)*(.5-.5*cos(pi*k/n)) if offen else u0+(u1-u0)*k/n for k in range(n+1)]
        for e,f in zip(us,us[1:]):
            for s in (-1,1):
                w = [(e,s*W/2,unten(e)),(f,s*W/2,unten(f)),(f,s*W/2,deck(f)),(e,s*W/2,deck(e))]
                q.face(w if s < 0 else w[::-1],'Platten')
            if offen:
                q.face([(e,-W/2,unten(e)),(e,W/2,unten(e)),(f,W/2,unten(f)),(f,-W/2,unten(f))],'Fels')
        if offen:
            for s,u in ((1,u0),(-1,u1)):
                w = [(u,-W/2,-1.9),(u,W/2,-1.9),(u,W/2,fuß),(u,-W/2,fuß)]
                q.face(w if s > 0 else w[::-1],'Fels')
        elif 0 < i < 6:
            for s in (-1,1):                        # cutwaters
                r = [(u0+.02,s*(W/2-.04)),((u0+u1)/2,s*(W/2+.36)),(u1-.02,s*(W/2-.04))][::-s]
                rings(q,[[(*w,z) for w in r] for z in (-1.9,fuß+.42)],'Fels')
    us = [-L+2*L*k/28 for k in range(29)]
    for e,f in zip(us,us[1:]):
        for v0,v1,m,z in ((-1.05,1.05,'Asphalt',0.),(-W/2+.08,-1.05,'Platten',.055),(1.05,W/2-.08,'Platten',.055)):
            q.face([(e,v0,deck(e)+z),(f,v0,deck(f)+z),(f,v1,deck(f)+z),(e,v1,deck(e)+z)],m)
        for s in (-1,1):
            w = [(e,s*1.05,deck(e)-.02),(f,s*1.05,deck(f)-.02),(f,s*1.05,deck(f)+.055),(e,s*1.05,deck(e)+.055)]
            q.face(w[::-1] if s > 0 else w,'Gesims')
    for s in (-1,1):
        balken(q,[(u,s*(W/2+.03),deck(u)-.1) for u in us],.14,.18,'Gesims')
        zug(q,[(u,s*(W/2-.02),deck(u)+.36) for u in us],.02,'Eisen',4)
        zug(q,[(u,s*(W/2-.02),deck(u)+.21) for u in us],.009,'Eisen',3)
        for u in us:
            q.vertical(u,s*(W/2-.02),deck(u)+.05,deck(u)+.36,.012,'Eisen',n=4)
        for i,u in enumerate((-5.4,-1.8,1.8,5.4)):
            x_, d_, z_ = q.ort(u,s*(W/2-.1),deck(u)+.05)
            laterne(p,x_,d_,z_,1.05,22. if s > 0 and i in (0,2) or s < 0 and i in (1,3) else 0.)
    return q, deck, [(*q.ort(u,v)[:2],deck(u)+.06,n) for u,v,n in ((-5.,1.32,2),(-2.8,-1.3,2),(-.6,1.34,1),(1.1,-1.32,3),(3.,1.3,2),(5.,-1.3,2))]


def rumpf(q, L, W, bord, farbe, streif, m='Holz', heck=.72):
    """A hull with its bow towards +u and the waterline at w = 0. bord is the height of the rail aft, amidships and at the bow."""
    breit = lambda t: (1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-(1-heck)*((-.1-t)/.4)**2
    höhe = lambda t: bord[1]+(bord[2]-bord[1])*max(0.,t/.5)**2+(bord[0]-bord[1])*max(0.,(-.1-t)/.4)**2
    spant = []
    for t in (-.5,-.46,-.36,-.2,-.02,.16,.3,.4,.465,.505):
        b, h = max(.012,breit(t))*W/2, höhe(t)
        spant.append([(t*L*g,b*k,w) for g,k,w in ((.93,.7,-.12),(.965,.9,.035),(.985,.98,.6*h),(1.,1.03,.6*h+.04),(1.,1.,h))])
    for s in (-1,1):
        for a,b in zip(spant,spant[1:]):
            for j,ton in enumerate(('Dunkel',farbe,streif,farbe)):
                f = [(a[j][0],s*a[j][1],a[j][2]),(b[j][0],s*b[j][1],b[j][2]),(b[j+1][0],s*b[j+1][1],b[j+1][2]),(a[j+1][0],s*a[j+1][1],a[j+1][2])]
                q.face(f if s < 0 else f[::-1],ton)
    a = spant[0]
    for j,ton in enumerate(('Dunkel',farbe,streif,farbe)):
        q.face([(a[j][0],a[j][1],a[j][2]),(a[j][0],-a[j][1],a[j][2]),(a[j+1][0],-a[j+1][1],a[j+1][2]),(a[j+1][0],a[j+1][1],a[j+1][2])],ton)
    for a,b in zip(spant,spant[1:]):
        q.face([(a[4][0],-a[4][1],a[4][2]-.05),(b[4][0],-b[4][1],b[4][2]-.05),(b[4][0],b[4][1],b[4][2]-.05),(a[4][0],a[4][1],a[4][2]-.05)],m)


def fahrt(x, d, a, L, W, kraft):
    """A boat under way: its wake follows the bow."""
    FAHRT.append((x+L/2*cos(a),d+L/2*sin(a),a,L,W/2,kraft))
    return x, d, a


def ausflugsschiff(p, x, d, a, L=3.5, W=.92):
    """The excursion boat: a flat white hull under a long glass saloon."""
    fahrt(x,d,a,L,W,.72)
    q = Teil(p,x,d,PEGEL,a)
    rumpf(q,L,W,(.3,.27,.4),'Lack weiß','Lack blau',heck=.86)
    form = lambda k, z: [(u*L,k*v*W,z) for u,v in ((-.27,-.4),(.2,-.4),(.31,-.27),(.355,0.),(.31,.27),(.2,.4),(-.27,.4))]
    rings(q,[form(1.,.2),form(1.,.32)],'Lack weiß',caps=False)
    rings(q,[form(.99,.32),form(.93,.55)],'Schaufenster')
    rings(q,[form(1.,.55),form(1.02,.58),form(.96,.62),form(.7,.66)],'Lack weiß')
    for i in range(9):                              # posts between the panes
        u = (-.265+.058*i)*L
        for s in (-1,1):
            q.tube((u,s*.402*W,.32),(u,s*.378*W,.56),.011,'Lack weiß',n=4)
    q.block(.12*L,0,.72,.36,.4,.16,'Lack weiß')
    q.block(.12*L+.03,0,.73,.34,.42,.09,'smoke')
    for s in (-1,1):                                # the open deck aft
        zug(q,[(-.49*L,s*.4*W,.47),(-.27*L,s*.43*W,.47)],.012,'Stahl',4)
        for u in (-.49,-.42,-.35,-.28):
            q.vertical(u*L,s*.41*W,.22,.47,.01,'Stahl',n=4)
    for u,v in ((-.45,-.2),(-.44,.18),(-.38,.02),(-.33,-.22),(-.32,.2)):
        sitzt(q,u*L,v*W,.24,wurf.choice(KLEIDER),.4)
    q.vertical(-.495*L,0,.25,.75,.012,'Weiß',n=4)
    x, d, z = q.ort(-.495*L,0.,.76)
    tricolour('Fahne am Heck',x,d,z,.34,('c8332c','f6f2ea','c8332c'),a+pi*.9)


p = city_parts()
steher = mozartsteg(p,-2.7)
p.draw('Mozartsteg',0,0,0)
p = city_parts()
brücke, deck, steher_ = staatsbrücke(p,BRÜCKE)
p.draw('Staatsbrücke',0,0,0)
leute += steher+steher_
p = city_parts()
ausflugsschiff(p,*SALZACH.bei(SALZACH.quer(-7.4),-.7))
for x,o,m,drehen in ((3.9,1.6,'Tuch rot',0.),(7.1,-1.7,'Tuch gelb',pi),(-14.4,1.3,'Tuch grün',pi)):          # kayaks
    x, d, a = SALZACH.bei(SALZACH.quer(x),o)
    fahrt(x,d,a+drehen,1.25,.3,.5)
    q = Teil(p,x,d,PEGEL,a+drehen)
    for s in (-1,1):
        for e,f in zip(((-.62,0.),(-.3,.12),(.1,.14),(.4,.09)),((-.3,.12),(.1,.14),(.4,.09),(.66,0.))):
            t = [(e[0],s*e[1],.09),(f[0],s*f[1],.09),(.94*f[0],.6*s*f[1],-.05),(.94*e[0],.6*s*e[1],-.05)]
            q.face(t[::-1] if s < 0 else t,m)
            t = [(e[0],s*e[1],.09),(f[0],s*f[1],.09),(f[0],0.,.12),(e[0],0.,.12)]
            q.face(t if s < 0 else t[::-1],m)
    sitzt(q,-.05,0.,.08,wurf.choice(KLEIDER),.4)
    q.tube((-.02,-.36,.12),(.12,.36,.34),.011,'Holz',n=4)
    for v,z in ((-.42,.08),(.42,.37)):
        q.tube((.05+.2*v,v*.86,z),(.05+.24*v,v*1.1,z+.05*v),.035,'Tuch weiß',n=4)
p.draw('Boote',0,0,0)

# --- Along the river --------------------------------------------------------------------------------------------------
group('24  •  Am Kai')
p = city_parts()
brücken = SALZACH.quer(-2.7), SALZACH.quer(BRÜCKE)
frei_ = lambda s, weit=1.: abs(s-brücken[0]) > weit and abs(s-brücken[1]) > weit+1.4
leben = Random(7)
for i,s in enumerate(np.arange(SALZACH.quer(-29.),SALZACH.quer(23.5),2.05)):        # chestnuts and limes before the old town
    s = float(s)+leben.uniform(-.2,.2)
    if frei_(s,.9):
        x, d, _ = SALZACH.bei(s,FERN(1.65))
        if not -8.4 < x < -4. or i%2:
            baum(x,d,.03,leben.uniform(1.15,1.5),leben.choice((KASTANIE,LINDE)),1.2,17,7,.95,.32,6)
for x in (-21.5,-18.9,-16.4,-13.8,-11.3,9.2,11.,18.6,21.):
    x, d, _ = SALZACH.bei(SALZACH.quer(x),NAH(2.6))
    baum(x,d,.03,leben.uniform(1.25,1.55),leben.choice((LINDE,KASTANIE)),1.1,26,9)
for i,s in enumerate(np.arange(SALZACH.quer(-20.5),SALZACH.quer(23.),3.05)):
    if frei_(s,.7):
        x, d, _ = SALZACH.bei(float(s),NAH(2.6))
        laterne(p,x,d,.03,1.15,26. if i%2 else 0.)
for i,s in enumerate(np.arange(SALZACH.quer(-24.),SALZACH.quer(23.),3.05)):
    if frei_(s,.7):
        x, d, _ = SALZACH.bei(float(s),FERN(1.12))
        laterne(p,x,d,.03,1.,26. if i%2 else 0.)
for x,n in ((-9.6,1),(-6.2,2),(-4.6,0),(.2,2),(2.8,1),(5.6,2),(8.,1)):
    x, d, a = SALZACH.bei(SALZACH.quer(x),NAH(2.45))
    bank(p,x,d,.045,a,n)
for x in (-7.6,-5.4,-.6,1.5,4.2,6.8):               # beds between the benches
    x, d, a = SALZACH.bei(SALZACH.quer(x),NAH(2.62))
    for j in range(26):
        u, v = (j-12.5)*.045, grün.uniform(-.13,.13)
        blume(x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a),.05,grün.choice((ROT,ROT,GELB,WEISS,ROSA)))
for i in range(46):                                 # bushes and people on the lawns of the far bank
    x = leben.uniform(-25.,23.)
    s = SALZACH.quer(x)
    if frei_(s,.9):
        x, d, _ = SALZACH.bei(s,FERN(leben.uniform(.55,.85)))
        strauch(x,d,-.4,leben.uniform(.15,.3),leben.choice((LINDE,WALD,KASTANIE)))
for x,n in ((4.2,2),(5.4,1),(6.6,3),(-12.2,2),(-14.,2)):                           # people on the gravel banks
    x, d, a = SALZACH.bei(SALZACH.quer(x),FERN(-.42))
    q = Teil(p,x,d,-.95,a)
    for i in range(n):
        q.block(.34*i,0,.012,.24,.5,.02,leben.choice(('Tuch rot','Tuch weiß','Tuch gelb','Tuch grün')))
        sitzt(q,.34*i,.05,.02,leben.choice(KLEIDER),.38)
for x,o,a_,m in ((-8.6,1.8,0.,'Lack rot'),(-1.4,2.05,pi,'Lack blau'),(3.6,1.8,0.,'Lack grün'),(7.5,2.1,pi,'Lack rot'),(-15.,1.8,0.,'Lack blau'),(16.8,1.9,0.,'Lack grün')):
    x, d, a = SALZACH.bei(SALZACH.quer(x),NAH(o))
    rad(p,x,d,.03,a+a_,m,leben.choice(KLEIDER))
for u,v,w in ((-5.25,-16.4,26.),(-5.25,-8.4,26.),(-5.25,-4.2,0.),(-5.25,.4,26.),(-5.25,8.4,26.),(-5.25,16.6,26.),(-6.9,20.6,0.),(5.2,-8.4,26.),(5.2,.4,26.),(5.2,8.4,26.),(6.9,17.4,26.),
              (.72,-15.2,24.),(-.72,-15.2,0.),(.72,-8.,24.),(-.72,-8.,0.),(1.95,1.95,22.),(-1.95,-1.95,22.),(.72,8.,0.),(-.72,8.,24.),(-3.6,-11.8,0.),(3.6,-5.,16.),(3.6,11.8,0.)):
    laterne(p,*G(u,v),.03,1.12,w)
for x,d,w in ((-.8,-10.9,24.),(3.9,-11.2,24.),(1.6,-7.9,0.),(6.7,-7.9,0.),(-4.5,-42.7,24.),(-9.2,-42.6,24.),(-14.4,-42.6,22.),(-13.4,-15.9,22.),(-9.7,-16.,0.),(9.4,-13.2,24.),(12.6,-9.2,0.),(17.2,-9.4,24.),
              (11.9,-42.2,22.),(17.4,-42.,22.),(15.2,-38.4,22.),(-11.8,-16.,0.),(-15.6,-28.6,20.),(10.4,-28.9,20.)):
    laterne(p,x,d,.0,1.12,w)
for x,d,w in ((-1.9,12.1,20.),(-1.2,15.6,20.),(8.7,12.1,20.),(13.6,12.5,20.),(-9.2,15.2,0.),(1.6,17.4,14.)):
    laterne(p,x,d,float(boden(x,d)),1.05,w)
p.draw('Am Kai',0,0,0)
for x,d in ((-9.4,-13.6),(-6.9,-13.4),(-8.2,-9.8)):    # the bulbs over the beer garden, the awnings of the café and the bronze horse
    lampen.append(((x,d,.95),13.))
lampen += [((-4.5,-33.4,1.05),13.),((-4.5,-37.4,1.05),13.),((-6.9,-31.6,1.9),9.),((*G(.3,-1.9),.5),12.)]
for s0,s1,schritt,o,z,g in ((-24.,24.,2.6,NAH(1.95),.03,(1,2,2,3)),(-24.,24.,3.1,NAH(5.),.035,(1,2,3)),(-26.,24.,2.4,FERN(1.25),.03,(1,2,2)),(-26.,24.,2.1,FERN(2.75),.035,(2,2,3,1))):
    for s in np.arange(SALZACH.quer(s0),SALZACH.quer(s1),schritt):
        s = float(s)+leben.uniform(-.9,.9)
        if frei_(s,.5):
            leute.append((*SALZACH.bei(s,o+leben.uniform(-.12,.12))[:2],z,leben.choice(g)))
LACKE = ('b23a33','ece9e2','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce')
for x0,x1,schritt,o,dreh,k in ((-24.,25.,4.3,NAH(4.22),pi,.98),(-22.,25.,5.1,NAH(3.36),0.,.98),(-26.,24.,4.6,FERN(2.15),0.,.86)):
    for s in np.arange(SALZACH.quer(x0),SALZACH.quer(x1),schritt):
        x, d, a = SALZACH.bei(float(s)+leben.uniform(-1.,1.),o)
        if leben.random() < .72:
            saloon('Auto',x,d,.03-tyre_offset(k),k,a+dreh,leben.choice(LACKE))
for u,v,r in ((-4.4,-.55,0.),(4.6,.52,pi),(2.3,.52,pi)):
    x, d, _ = brücke.ort(u,v)
    saloon('Auto',x,d,deck(u)-tyre_offset(.95),.95,brücke.dreh+r,leben.choice(LACKE))
for i in range(7):                                  # parked cars behind the houses and at the bridgehead
    x, d, a = ((-12.8+1.35*i,-16.6,.02) if i < 5 else (9.7+1.3*(i-5),-10.9,1.45))
    saloon('Auto',x,d,-tyre_offset(.95),.95,a,leben.choice(LACKE))
p = city_parts()                                    # a trolley bus on the bridge
x, d, _ = brücke.ort(-.4,-.55)
q = Teil(p,x,d,deck(-.4)-.01,brücke.dreh)
rings(q,[rekt(1.15,.24,.12),rekt(1.17,.255,.18),rekt(1.17,.255,.34)],'Lack rot')
rings(q,[rekt(1.165,.25,.34),rekt(1.15,.24,.6)],'smoke')
rings(q,[rekt(1.17,.255,.6),rekt(1.16,.25,.68),rekt(1.1,.2,.71)],'Lack weiß')
for s in (-1,1):
    for i in range(8):
        q.block(-1.05+.3*i,s*.248,.47,.03,.012,.26,'Lack weiß')
    for u in (-.72,.74):
        q.tube((u,s*.2,.11),(u,s*.262,.11),.11,'Gummi',n=12)
    q.tube((-.3,s*.07,.71),(-1.25,s*.1,1.12),.008,'Dunkel',n=3)
q.block(0.,0.,.75,.5,.26,.08,'Blech')
p.draw('Obus',0,0,0)
p = city_parts()
fiaker(p,*G(-5.75,9.4),.03,GARTEN[2]-pi/2)
fiaker(p,*G(-5.7,-11.6),.03,GARTEN[2]+pi/2)
p.draw('Fiaker',0,0,0)

# --- The woods on the rock and at the edges ---------------------------------------------------------------------------
group('25  •  Wald')


def kapuziner(x, d):
    """The foot of the Kapuzinerberg at the left edge of the picture."""
    q = np.hypot((np.asarray(x)+25.5)/9.5,(np.asarray(d)+36.)/10.5)
    return 3.7*(1-weich(q*1.02))-.25+.16*bd._fractal(np.asarray(x)*.6,np.asarray(d)*.6,3)*(q < 1.)


gelände('Castle slopes and paving',np.arange(-31.,-14.,.45),np.arange(-50.,-23.,.45),kapuziner,lambda x,d: (kapuziner(x,d) > -.2)&sicht(x,d,5.),'Konglomerat')


def wald(x0, x1, d0, d1, höhe, gilt, zahl, h0, h1, abstand=.45, n=5, nah=False):
    """Trees at random places that gilt allows, no two crowns inside each other. nah is for a wood beside the viewer."""
    x, d = (np.array([grün.uniform(a,b) for _ in range(zahl)]) for a,b in ((x0,x1),(d0,d1)))
    gut, z = gilt(x,d), höhe(x,d)
    raster = {}
    for a,b,c,ok in zip(x,d,z,gut):
        if not ok:
            continue
        h = grün.uniform(h0,h1)*(ok if ok is not True and ok < 1 else 1.)
        i, j = int(a//1.2), int(b//1.2)
        if any(hypot(a-e,b-f) < abstand*(h+g)/2+.12 for p_ in (-1,0,1) for q_ in (-1,0,1) for e,f,g in raster.get((i+p_,j+q_),())):
            continue
        raster.setdefault((i,j),[]).append((a,b,h))
        if nah and sicht(a,b,.4):
            baum(float(a),float(b),float(c),1.2*h,grün.choice((LINDE,KASTANIE,KASTANIE)),1.2,17,8)
        elif grün.random() < .13:
            fichte(float(a),float(b),float(c),1.3*h)
        else:
            waldbaum(float(a),float(b),float(c),h,grün.choice((WALD,WALD,LINDE,KASTANIE)),1.12,n)


def bewaldet(x, d):
    """Where trees stand on the rock, and how tall: not in the fortress, low under its walls, few on the cliffs."""
    z, e = berg(x,d), GRAT.nah(x,d)[0]
    steil = np.hypot(berg(x+.2,d,0.)-berg(x-.2,d,0.),berg(x,d+.2,0.)-berg(x,d-.2,0.))/.4
    u, v = (x-BURG[0])/BURG[2], (d-BURG[1])/BURG[2]
    burg = ((np.abs(u) < 6.3)&(v > -4.2)&(v < 3.2))|((x > -11.4)&(x < -6.)&(d > 23.6)&(d < 28.))
    stift = (x > -16.6)&(x < -8.)&(d > 24.6)&(d < 28.6)
    bahn_ = np.abs(x-np.interp(d,(BAHN[0][1],BAHN[1][1]),(BAHN[0][0],BAHN[1][0]))) < .5
    frei = np.min([np.hypot(x-a,(d-b+.5)*.8) for a,b,*_ in WARTEN],axis=0) > 1.15
    hoch = np.where((np.abs(u) < 7.)&(v < 0),np.clip((HF+.75-z)/1.1,.0,1.),1.)*np.where(steil > 1.5,.62,1.)
    ok = (z > boden(x,d)+.12)&(e < 3.4)&frei&~burg&~stift&~(bahn_&(d < 25.))&sicht(x,d,2.5)&(hoch > .42)&((steil < 1.7)|(np.sin(37.*x+91.*d) > .55))
    return np.where(ok,hoch,0.)


wald(-20.,40.,-10.,31.,berg,bewaldet,22000,.7,1.15)
wald(-29.,-15.,-48.,-24.,kapuziner,lambda x,d: (kapuziner(x,d) > .05)&sicht(x,d,3.),2600,1.1,1.6,nah=True)
gepflanzt('Wald')
strollers('Passanten',11,leute,KLEIDER,.37)
strollers('Im Garten',12,[(*G(u,v)[:2],.035,n) for u,v,n in ((.2,-13.,2),(-.3,-9.5,3),(.3,-5.6,2),(-.2,-3.2,2),(2.,-.3,2),(-2.1,.4,3),(.1,3.,2),(-.3,6.4,1),(.25,9.6,3),(-.1,12.6,2),(3.6,-11.,1),(-3.6,-6.2,2),(3.6,6.,2),(-3.6,9.,1),(1.6,14.2,2),(-2.2,14.1,3),(.3,-15.4,3))],KLEIDER,.38)
strollers('Gassen',13,[(*G(u,v)[:2],.035,n) for u,v,n in ((-6.55,-14.,2),(-6.55,-3.,3),(-6.5,4.,2),(-4.7,7.,2),(-4.7,-6.,1),(-6.5,13.,2),(4.7,-8.,2),(6.5,-1.,2),(6.5,8.,3),(4.7,12.,1),(5.6,17.,2),(-5.4,19.,2))]
          +[(x,d,float(boden(x,d))+.01,n) for x,d,n in ((-1.7,12.2,3),(-1.4,13.8,2),(-2.,14.8,1),(8.9,12.3,2),(13.8,12.,2),(-9.2,14.6,1))],KLEIDER,.36)

# --- The country behind -----------------------------------------------------------------------------------------------
group('30  •  Salzburger Becken')
HORIZONT = .437
süd = bd.City('Nonntal und Morzg',926,near=27.,far=104.,top=HORIZONT,level=.32,turn=.35,shrink=.4,cell=(8.6,7.),storey=.42,pitch=.33,street=.42,haze=(.05,.46),paint=58.)
süd.river([(-46.,24.),(-41.,38.),(-34.,52.),(-28.,68.),(-24.,86.),(-22.,106.)],4.5)
süd.avenue([(-21.,34.),(-19.4,48.),(-18.2,62.),(-17.6,74.)],1.1)
b = city_parts()
for u,v,w,l,h in ((0.,0.,4.2,1.5,1.5),(-2.7,-1.3,1.1,3.2,.85),(2.7,-1.3,1.1,3.2,.85),(0.,-.5,1.3,.7,1.75)):
    b.block(u,v,h/2-.2,w,l,h+.4,'efcf88')
    walm(b,w,l,h,.55 if l > 1. else .3,'8d8f92',.08,u,v)
    for i in range(round(w/.42)):
        for z in np.arange(.22,h-.25,.45):
            tafel(b,u+((i+.5)/round(w/.42)-.5)*w-.07,u+((i+.5)/round(w/.42)-.5)*w+.07,float(z),float(z)+.24,v-l/2-.012,'smoke')
süd.put(b,*süd.spot(-12.6,.452)[:2],.12,name='Schloss Hellbrunn',flood=.25)
würfel = Random(5)


def bebauung(x, d):
    """Villas and blocks near the town give way to fields, copses and villages."""
    q, t = würfel.random(), float(weich((d-30.)/26.))
    if q < .92-t:
        return würfel.choice(('quarter','villas','villas','park'))
    return würfel.choice(('field','field','field','field','copse','village','field','field'))


süd.fill(kinds=bebauung,where=lambda x,d: x < -13.5 or d > 42.,roofs=('8e5a45','7a6a62','a0664e','6f6560','8a4f3e'),leafy=1.4,lamps=5,lit=.3)
bd.mountains('Tennengebirge',[(-40,.7),(-30,.95),(-26,1.15),(-22.6,1.3),(-18,1.25),(-15.4,1.1),(-13,.7),(-10,.6),(-4,.5),(40,.5)],
             d=206.,foot=HORIZONT-.003,haze=.6,sky=.18,rugged=.9,snow=1.02,rock=('a5a3ae','7f8093'),treeline=.3,seed=14,detail=.7)
bd.mountains('Hoher Göll',[(-40,.2),(-19,.5),(-16.4,.8),(-13.6,1.15),(-11.4,1.55),(-9.6,1.95),(-8.4,2.15),(-7.2,1.9),(-5.4,1.7),(-3.4,1.4),(-1,1.1),(3,.9),(40,.6)],
             d=188.,foot=HORIZONT-.002,haze=.47,sky=.15,rugged=1.,snow=1.62,rock=('a9a5ab','7c7b8c'),treeline=.34,seed=8,detail=.8)
untersberg = bd.mountains('Untersberg',[(-40,-.6),(-3,-.4),(-.6,.2),(1.4,.9),(3.2,1.5),(4.4,1.72),(5.4,1.95),(6.4,2.75),(7.7,3.2),(8.9,3.),(10.4,3.1),(12.2,2.9),(14.,2.95),(15.8,2.5),(17.4,1.7),(19.6,1.),(23,.5),(40,.1)],
                          d=152.,foot=HORIZONT,haze=.25,sky=.1,rugged=.95,rock=('d6cbb8','958d92'),cover=('38553f','587649'),treeline=.52,seed=3,detail=.95)
bd.hills('Flachgau',[(-40,1.9),(-33,1.7),(-27,1.35),(-23,1.),(-19,.72),(-15,.4),(-11,.2),(-7,.26),(-3,.18),(2,.2),(6,.34),(10,.26),(15,.3),(20,.44),(26,.6),(40,1.)],
         d=126.,foot=HORIZONT,haze=.17,canopy=.1,seed=21,detail=.7)

# --- The river, drawn last because the boats leave their wakes on it ---------------------------------------------------
group('09  •  Salzach')


def gischt(x, d):
    """Where the wakes foam."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kraft in FAHRT:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        nach = np.maximum(e-L,0.)
        bug = np.exp(-((t-b-.17*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.2+.4*L))*(e > 0)
        heck = .9*np.exp(-(t/(.7*b+.05*nach))**2)*np.exp(-nach/(1.3+.4*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bug,heck))
    return f


def fluss():
    ss, os = np.linspace(S0,S1,round((S1-S0)/.4)), np.linspace(-B-.25,B+.25,31)
    punkte = np.array([[SALZACH.bei(float(s),float(o))[:2] for o in os] for s in ss])
    x, d, n = punkte[:,:,0].ravel(), punkte[:,:,1].ravel(), len(os)
    z = PEGEL+.006*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)
    fs = [(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)]
    ob = mesh('Salzach',[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],fs,'Fjord',True)
    seicht = np.exp(-np.maximum(0.,B-np.abs(np.tile(os,len(ss))))/.6)
    for name,w in (('Gischt',gischt(x,d)),('Seicht',seicht)):
        ob.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(w,np.float32))


w = bd._Graph(material('Fjord'))
rampe = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('1f6468'),color('58a99c')
w.bs.inputs['Roughness'].default_value = .1
merk = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
korn = w.noise(3.2,2.6)
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',merk('Seicht'),.6),w.bs.inputs['Base Color'].links[0].from_socket,color('9db69a')))
weiß = w.math('MULTIPLY_ADD',merk('Gischt'),1.35,w.math('SUBTRACT',w.node('MapRange',korn,.3,.62).outputs[0],.95))
weiß = w.math('MINIMUM',w.math('DIVIDE',weiß,.36,clamp=True),w.math('MULTIPLY',merk('Gischt'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',weiß,w.bs.outputs[0],w.node('BsdfDiffuse',color('e4efec')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
fluss()
for (x,d,z),watt in lampen:
    lamp('Laterne',xyz(x,d,z),watt,.12,'ffbe78')
