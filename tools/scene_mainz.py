"""Mainz. The red cathedral over the old town, seen from above the citadel. The camera looks almost due north (bearing about 356 degrees)."""
from math import atan2, cos, exp, hypot, pi, radians, sin, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 14.2, 205., 4.65
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments

plots, paint, lens = Plots(), Random(1184), bd.Lens()

for name,tone,shade in (
        ('Putz weiß','f3ebdc','d6c9b3'), ('Putz creme','efdcb6','cfb68a'), ('Putz ocker','e0bb82','bc925d'),
        ('Putz rosa','d9ab95','b58371'), ('Putz grau','cbc6bc','a59d92'), ('Putz grün','c3cab2','99a386'),
        ('Putz blau','b8c4c9','8f9ea7'), ('Putz rot','b87462','945645'),
        ('Pflaster','968b80','766d65'), ('Platten','b7a998','96897a'), ('Band','8b8075','70665c'), ('Asphalt','6f6d70','57555a'),
        ('Kies','c4b08c','a08c6b'), ('Rasen','6f8a4a','4d6637'), ('Aue','7d8a66','5c6a4c')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Domstein','a87261','895a4b'), ('Domstein hell','cc9682','ae7763'), ('Domstein tief','83554a','684038'),
                        ('Domstein alt','94675b','704b42'), ('Mainsandstein','b9806c','98614f'), ('Bruchstein','b9a68c','877762'),
                        ('Sandstein','d8c29c','b29a74'), ('Kalkstein','e4dccb','c0b5a0')):
    surface(name,tone,.74,texture=(shade,(2.6,2.8,3.1),.013))
for name in ('Domstein','Domstein alt','Bruchstein'):
    city_bond(material(name),course=.13)
for name,tone,shade in (('Domschiefer','56626f','3b4550'), ('Schiefer','5a6470','3d4651'), ('Schiefer dunkel','4a525e','31373f'),
                        ('Schiefer hell','737c86','545c66'), ('Schiefer braun','655c61','463e44'), ('Pfanne rot','a5614a','764436'), ('Pfanne braun','7e5546','583a30')):
    city_bond(surface(name,tone,.68,texture=(shade,(1.2,1.4,2.1),.018)),course=.11)
surface('Blei','a3abb0',.46,.35,('7a8389',(2.2,2.4,.9),.01))
surface('Bronze','5f7a68',.42,.4,('3d5447',(3.,3.,2.),.012))
surface('Gold','edbd5a',.3,.65)
surface('Eisen','30363c',.45,.35)
surface('Balken','6e3f2e',.66,texture=('4a2a1f',(4.,4.,.6),.012))
surface('Holz','7a4e35',.6,texture=('4f3022',(4.,4.,.6),.012))
surface('Tuch','fbf3e0',.7)
surface('Leuchte','ffe6b0',.3,glow=5.4)
for name,tone,shine,glow in (('Glas tief','2b3140','c98f58',.42), ('Glas warm','4a4038','ffc27a',1.1), ('Glas blau','24427e','2456ee',2.),
                              ('Glas azur','315c9c','3f7cf6',1.7)):
    glass = surface(name,tone,.55).node_tree.nodes['Principled BSDF']
    glass.inputs['Emission Color'].default_value = color(shine)
    for frame,phase in moments:
        share = dict(night=1.,dusk=.8,dawn=.3,day=.03,evening=.16)[phase]
        key(glass.inputs['Emission Strength'],'default_value',glow*share,frame)


class Riss(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def stufe(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# The Rhine comes in on the right and swings away to the left. d is the depth of a bank over x.
WASSER = -2.6


def nah(x):
    """The left bank, at the foot of the town."""
    return 34.-24./(1.+exp((12.-x)/9.))


def fern(x):
    """The right bank, below Kastel."""
    return 43.-.05*x-.01*max(0.,x-10.)**2


def boden(x, d):
    """The town lies on a terrace that runs out to the river. St Stephen's hill rises on the left."""
    t = (d-5.)/(nah(x)-5.)
    z = (WASSER+.42)*(.45*stufe(t)+.55*min(1.,max(0.,t)))
    return z+1.5*stufe(1.9-hypot((x+6.)/4.6,(d+16.8)/3.4))


group('10  •  Boden')


def netz(name, xs, ds, hoehe, m):
    """A floor over a grid of x and d."""
    n = len(xs)
    mesh(name,[xyz(x,d,hoehe(x,d)) for d in ds for x in xs],
         [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(ds)-1) for i in range(n-1)],m,True)


def band(name, xs, near, far, hoehe, m, steps):
    """A floor between two lines, each a depth over x."""
    n = len(xs)
    vs = [(x,near(x)+(far(x)-near(x))*t/steps) for t in range(steps+1) for x in xs]
    mesh(name,[xyz(x,d,hoehe(x,d)) for x,d in vs],[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(steps) for i in range(n-1)],m,True)


xs = [-40.+1.*i for i in range(81)]
netz('Road bed',xs,[-62.+2.*i for i in range(32)],boden,'Pflaster')
band('Road bed',xs,lambda x: 0.,nah,boden,'Pflaster',24)
band('Rhein',xs,nah,fern,lambda x,d: WASSER+.012*sin(1.7*x+.9*d)+.01*sin(1.3*d-.7*x),'Fjord',36)


group('11  •  Dom')
M, H, T, A, S = 'Domstein', 'Domstein hell', 'Domstein tief', 'Domstein alt', 'Domschiefer'
# Real metres from the middle of the cathedral: u to the east choir, v to the north. The axis lies ten degrees off the frame.
K, DREH, DOM = .135, radians(10.), (.1,1.3)
SICHT = (-pi,-.75*pi,-.5*pi,-.25*pi)   # the sides of an octagon that the camera sees


def dom(p):
    return Riss(p,*DOM,0.,DREH,K)


def am_dom(u, v):
    """Scene position (x, d) of a point in the plan of the cathedral."""
    c, s = cos(DREH)*K, sin(DREH)*K
    return DOM[0]+c*u-s*v, DOM[1]+s*u+c*v


def seite(q, cu, cv, r, a, n=8):
    """The side of a regular tower that looks in the direction a, with the wall at v = 0. Returns its length too."""
    s = r*cos(pi/n)
    return Riss(q,cu+s*cos(a),cv+s*sin(a),0.,a+pi/2), 2*r*sin(pi/n)


def dach(q, u0, u1, v0, v1, z, h, m=S, walm=0.):
    """A pitched roof, ridge along u."""
    vm = (v0+v1)/2
    q.add([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z),(u0+walm,vm,z+h),(u1-walm,vm,z+h)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],m)
    q.tube((u0+walm,vm,z+h),(u1-walm,vm,z+h),.2,'Blei',n=4)


def sims(f, L, z, out=.4, h=.5, m=H):
    """A cornice along a wall."""
    f.block(0,-out/2+.05,z,L+.3*out,out+.1,h,m)


def ring(q, cu, cv, r, z, out=.4, h=.6, m=H, n=8):
    """A cornice around a tower."""
    lathe(q,cu,cv,[(z-h,r+.03),(z-.45*h,r+out),(z,r+out),(z+.25*h,r+.03)],m,n,pi/n,caps=False)


def lisenen(f, us, z0, z1, w=.7, out=.28, m=H):
    for u in us:
        f.block(u,-out/2,(z0+z1)/2,w,out,z1-z0,m)


def bogenfries(f, L, z, n, m=H, out=.3):
    """The row of small round arches below a Romanesque eave. z is the crown."""
    t = L/n
    r = t/2-.18
    for i in range(n):
        archivolt(f,((i+.5)/n-.5)*L,-out,z-r-.2,r,r,.26,out,m,4)


def rundfenster(f, u, z, w, h, pane='Glas tief', b=.34, out=.24, m=H, steg=True):
    """A round-arched window in a dressed frame."""
    arch(f,u,-.04,z,w,h,w/2,pane,6)
    archivolt(f,u,-out,z+h-w/2,w/2,w/2,b,out,m,6)
    for s in (-1,1):
        f.block(u+s*(w+b)/2,-out/2,z+(h-w/2)/2,b,out,h-w/2,m)
    f.block(u,-.18,z-.16,w+2*b+.3,.4,.32,m)
    if steg:
        f.block(u,-.07,z+.48*h,.13,.06,.94*h,'Eisen')


def klangarkade(f, u, z, w, h, n=2, m=H, pane='reveal'):
    """A round-arched belfry opening with n lights on slender shafts."""
    arch(f,u,-.04,z,w,h,w/2,pane,8)
    archivolt(f,u,-.38,z+h-w/2,w/2,w/2,.36,.38,m,8)
    for s in (-1,1):
        f.block(u+s*(w/2+.18),-.19,z+(h-w/2)/2,.36,.38,h-w/2,m)
    k, t = w/n, z+h-w/2
    for i in range(n):
        archivolt(f,u+((i+.5)/n-.5)*w,-.2,t-.3,k/2-.13,k/2-.13,.2,.16,m,4)
    for i in range(1,n):
        f.vertical(u+(i/n-.5)*w,-.14,z,t-.2,.17,m,n=6)
    f.block(u,-.24,z-.17,w+1.1,.5,.34,m)


def blendbogen(f, L, z0, z1, n, m=H, fond=None):
    """A blind arcade across a wall."""
    t = L/n
    r = t/2-.2
    for i in range(n):
        u = ((i+.5)/n-.5)*L
        if fond:
            arch(f,u,-.04,z0,2*r,z1-z0,r,fond,6)
        archivolt(f,u,-.3,z1-r,r,r,.32,.3,m,6)
    lisenen(f,[(i/n-.5)*L for i in range(n+1)],z0,z1-r,.42,.3,m)


def galerie(f, L, z0, z1, n, m=H):
    """A dwarf gallery: arches on small columns before a dark passage."""
    f.face([(-L/2,-.03,z0),(L/2,-.03,z0),(L/2,-.03,z1),(-L/2,-.03,z1)],'reveal')
    t = L/n
    r, y = t/2-.17, -.5
    k = z1-r-.35
    for i in range(n):
        u = ((i+.5)/n-.5)*L
        for s in (-1,1):
            arc = [(u+s*r*cos(j*pi/8),k+r*sin(j*pi/8)) for j in range(5)]
            e = [[(a,y,b),(a,y,z1),(c,y,z1),(c,y,d)] for (a,b),(c,d) in zip(arc,arc[1:])]
            e.append([(u+s*r,y,k),(u+s*t/2,y,k),(u+s*t/2,y,z1),(u+s*r,y,z1)])
            for g in e:
                f.face(g if s > 0 else g[::-1],m)
    for i in range(n+1):
        f.vertical((i/n-.5)*L,y+.12,z0,k,.16,m,n=5)
    f.block(0,-.28,z0-.2,L+.4,.7,.4,m)
    f.block(0,-.32,z1+.25,L+.5,.8,.5,m)


def spitz(w, n=5):
    """Half a pointed arch of width w: (x, z) from the springing on the left to the apex."""
    return [(w/2+w*cos(pi-i*pi/3/n),w*sin(pi-i*pi/3/n)) for i in range(n+1)]


def lanzette(f, u, y, z0, z1, w, m, n=5):
    """A pointed pane, z1 is the springing."""
    a = spitz(w,n)
    f.face([(u-w/2,y,z0),(u+w/2,y,z0)]+[(u-x,y,z1+z) for x,z in a]+[(u+x,y,z1+z) for x,z in a[-2::-1]],m)


def spitzbogen(f, u, y, w, z, t, dep, m, n=5):
    """The moulding of a pointed arch, t wide, that springs at z."""
    a, b = spitz(w,n), spitz(w+2*t,n)
    for s in (-1,1):
        for (x0,z0),(x1,z1),(X0,Z0),(X1,Z1) in zip(a,a[1:],b,b[1:]):
            front = [(u-s*x0,y,z+z0),(u-s*X0,y,z+Z0),(u-s*X1,y,z+Z1),(u-s*x1,y,z+z1)]
            f.face(front if s > 0 else front[::-1],m)
            soffit = [(u-s*x0,y,z+z0),(u-s*x1,y,z+z1),(u-s*x1,y+dep,z+z1),(u-s*x0,y+dep,z+z0)]
            f.face(soffit if s > 0 else soffit[::-1],m)


def masswerk(f, u, z0, z1, w, lights=3, pane='Glas tief', m=H, t=.2):
    """A Gothic window with tracery. z1 is the springing of its arch."""
    lanzette(f,u,-.05,z0,z1,w,pane)
    spitzbogen(f,u,-.34,w,z1,.34,.34,m)
    for s in (-1,1):
        f.block(u+s*(w/2+.17),-.17,(z0+z1)/2,.34,.34,z1-z0,m)
    k = w/lights
    for i in range(1,lights):
        f.block(u+(i/lights-.5)*w,-.12,(z0+z1)/2+.1*w,t,.14,z1-z0+.2*w,m)
    for i in range(lights):
        spitzbogen(f,u+((i+.5)/lights-.5)*w,-.18,k-.2,z1-.5*k,t*.8,.1,m,3)
    archivolt(f,u,-.2,z1+.42*w,.2*w,.2*w,t,.12,m,8,0,tau)
    f.block(u,-.2,z0-.15,w+1.,.44,.3,m)


def fiale(q, u, v, z, h, r, m=H):
    """A pinnacle of height h."""
    q.block(u,v,z+.2*h,2*r,2*r,.4*h,m)
    q.block(u,v,z+.4*h,2.6*r,2.6*r,.07*h,m)
    lathe(q,u,v,[(z+.42*h,1.4*r),(z+.92*h,.25*r),(z+.94*h,.62*r),(z+h,.1*r)],m,4,pi/4)


def bruestung(f, L, z, h, m=H, step=1.2, y=-.1):
    """An openwork parapet along a wall."""
    f.block(0,y,z+.08*h,L,.3,.16*h,m)
    f.block(0,y,z+.92*h,L+.1,.36,.16*h,m)
    n = max(1,round(L/step))
    for i in range(n):
        f.block(((i+.5)/n-.5)*L,y,z+.5*h,.26,.2,.72*h,m)


def kreuz(q, u, v, z, h, m='Gold'):
    lathe(q,u,v,[(z,.03*h),(z+.1*h,.13*h),(z+.2*h,.13*h),(z+.3*h,.03*h)],m,7)
    q.block(u,v,z+.62*h,.08*h,.08*h,.76*h,m)
    q.block(u,v,z+.72*h,.46*h,.08*h,.08*h,m)


def helm(q, u, v, rows, m, n=8, rib=.16):
    """A slated spire with lead on its arrises. rows are (z, radius)."""
    lathe(q,u,v,rows,m,n,pi/n)
    for i in range(n):
        a = pi/n+tau*i/n
        for (z,r),(Z,R) in zip(rows,rows[1:]):
            q.tube((u+r*cos(a),v+r*sin(a),z),(u+R*cos(a),v+R*sin(a),Z),rib,'Blei',n=4)


def gaupe(f, u, y, z, w, h, k, wall=S, roof=S, pane='reveal'):
    """A small gabled dormer on a slope that starts at (y, z) and climbs by k."""
    t = z+h
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,t),(u,y,t+.8*w),(u-w/2,y,t)],wall)
    f.face([(u-.3*w,y-.03,z+.12*h),(u+.3*w,y-.03,z+.12*h),(u+.3*w,y-.03,t),(u-.3*w,y-.03,t)],pane)
    for s in (-1,1):
        e = [(u+s*w/2,y,z),(u+s*w/2,y+h/k,t),(u+s*w/2,y,t)]
        f.face(e if s > 0 else e[::-1],wall)
        e = [(u+s*.62*w,y-.15,t-.1*w),(u+s*.62*w,y+(h-.1*w)/k,t-.1*w),(u,y+(h+.85*w)/k,t+.85*w),(u,y-.15,t+.85*w)]
        f.face(e if s > 0 else e[::-1],roof)


def wimperg(f, w, z, h, m=H, y=-.3, loch=True):
    """A steep ornamental gable over an opening."""
    polygon(f,[(-w/2,z),(w/2,z),(0,z+h)],y,.4,m)
    if loch:
        r = .16*w
        f.face([(r*cos(i*tau/10),y-.04,z+.3*h+r*sin(i*tau/10)) for i in range(10)],'reveal')
    for s in (-1,1):
        f.tube((s*(w/2+.1),y,z),(0,y,z+h+.3),.2,m,n=4)
    lathe(f,0,y,[(z+h,.1),(z+h+.5,.42),(z+h+.8,.42),(z+h+1.3,.06)],m,5)


def langhaus(q):
    """Nave, aisles and the row of Gothic chapels on the south side."""
    q.block(7,0,23.,53,17.2,14.,M)
    dach(q,-20.5,33.5,-9.2,9.2,30.,9.4)
    f = Riss(q,7,-8.6)
    sims(f,52,30.,.55)
    lisenen(f,[(i-2.5)*10.4 for i in range(6)],17.,29.6,.9)
    for i in range(5):
        g = Riss(f,(i-2)*10.4)
        bogenfries(g,9.4,29.2,6)
        for s in (-1,1):
            rundfenster(g,s*2.25,19.4,2.5,7.)
    k = 9.4/9.2
    for u,t in ((-12.,.2),(-1.,.2),(10.,.2),(21.,.2),(-6.5,.52),(4.5,.52),(15.5,.52)):
        gaupe(q,u,-9.2*(1-t),30.+9.4*t,1.5,1.4,k)
    q.block(7,0,7.1,52,45,14.2,M)
    for s in (-1,1):
        e = [(-19,s*22.7,14.3),(33,s*22.7,14.3),(33,s*8.5,18.4),(-19,s*8.5,18.4)]
        q.face(e if s < 0 else e[::-1],S)
    f = Riss(q,7,-22.5)
    sims(f,52,14.2,.5)
    bruestung(f,52,14.5,1.5)
    for i in range(10):
        masswerk(f,(i-4.5)*5.2,5.2,9.8,3.1)
    for i in range(11):
        u = (i-5)*5.2
        f.block(u,-.7,7.,1.1,1.6,14.,M)
        f.block(u,-1.1,8.4,1.2,1.,.5,H)
        fiale(f,u,-.6,14.2,5.2,.5)


def querhaus(q):
    """The western transept. Its south gable looks over the cloister to the citadel."""
    cu = -27.5
    q.block(cu,0,15.,17.,49.,30.,M)
    r = Riss(q,cu,0,0.,pi/2)
    dach(r,-24.5,24.9,-9.1,9.1,30.,12.8)
    for t in (.18,.5):
        for u in (-19.,-13.):
            gaupe(Riss(q,cu,0,0.,-pi/2),-u,-9.1*(1-t),30.+12.8*t,1.4,1.3,12.8/9.1)
    f = Riss(q,cu,-24.5)
    lisenen(f,(-8.,8.),0.,30.,1.1,.4)
    lisenen(f,(-2.8,2.8),12.,29.4,.7)
    for z in (11.4,30.):
        sims(f,17.,z,.55,.6)
    for u in (-5.4,0,5.4):
        rundfenster(f,u,13.2,2.3,8.6)
        bogenfries(Riss(f,u),4.6,29.2,3)
        klangarkade(f,u,23.6,1.9,3.6,2,pane='Glas tief')
    polygon(f,[(-9.1,30.2),(9.1,30.2),(0,43.4)],-.2,.9,M)
    for i,h in enumerate((2.6,5.4,8.,9.6,8.,5.4,2.6)):
        u = (i-3)*2.05
        arch(f,u,-.24,31.2,1.25,h,.62,T if i != 3 else 'reveal',5)
        archivolt(f,u,-.42,31.2+h-.62,.62,.62,.26,.2,H,5)
    lisenen(f,[(i-3.5)*2.05 for i in range(1,7)],31.,33.,.4,.46)
    for s in (-1,1):
        f.tube((s*9.4,-.3,30.4),(0,-.3,43.9),.36,H,n=4)
    kreuz(f,0,-.2,43.6,2.6,H)


def westchor(q):
    """St Martin's choir: three polygonal apses around a square bay, with galleries under the eaves."""
    cu = -46.5
    q.block(cu,0,14.2,17.4,17.4,28.4,M)
    lathe(q,cu,0,[(28.2,12.9),(28.8,12.9),(39.6,.5)],S,4,pi/4)
    for u,v,sides in ((cu,8.,(-pi,)),(cu-8.6,0,SICHT[:3]),(cu,-8.,SICHT)):
        lathe(q,u,v,[(0,8.7),(26.2,8.7)],M,8,pi/8)
        lathe(q,u,v,[(26.2,9.5),(26.9,9.5),(35.6,.6)],S,8,pi/8)
        for a in sides:
            f, L = seite(q,u,v,8.7,a)
            sims(f,L,8.,.4)
            sims(f,L,19.6,.4)
            galerie(f,L-1.1,20.8,25.2,4)
            rundfenster(f,0,9.4,2.5,8.8,b=.45)
            lisenen(f,(-L/2,L/2),0.,26.,1.1,.34)
            f, L = seite(q,u,v,9.5,a)
            f.tube((-L/2,0,26.9),(0,0,29.9),.2,H,n=4)
            f.tube((L/2,0,26.9),(0,0,29.9),.2,H,n=4)
            polygon(f,[(-L/2,26.8),(L/2,26.8),(0,29.8)],0.,.5,M)
            f.face([(.62*cos(i*tau/8),-.04,28.+.62*sin(i*tau/8)) for i in range(8)],'reveal')
    for u,v in ((cu-8.4,-8.4),(cu+8.4,-8.4),(cu-8.4,8.4)):
        lathe(q,u,v,[(0,1.9),(33.,1.9)],M,8,pi/8)
        ring(q,u,v,1.9,27.,.25)
        ring(q,u,v,1.9,33.,.3)
        for a in SICHT:
            f, L = seite(q,u,v,1.9,a)
            arch(f,0,-.04,28.2,.8,3.6,.4,'reveal',5)
        lathe(q,u,v,[(33.,2.1),(38.4,.15)],A,8,pi/8)
        kreuz(q,u,v,38.2,1.8)
    # St Martin on his horse shares the cloak on the ridge of the choir.
    h = Riss(q,cu-.6,0,39.2)
    h.block(0,0,.5,2.8,1.6,1.,H)
    h.tube((-1.1,0,2.7),(1.,0,2.8),.62,'Bronze',.55,n=6)
    h.tube((.8,0,3.),(1.7,0,4.2),.36,'Bronze',.24,n=5)
    h.tube((1.6,0,4.2),(2.2,0,3.8),.24,'Bronze',.14,n=5)
    for u in (-1.,-.7,.7,.95):
        h.tube((u,.2*(-1 if u in (-1.,.95) else 1),2.5),(u+.1,0,1.),.17,'Bronze',.12,n=4)
    h.tube((-1.1,0,2.8),(-1.7,0,1.7),.16,'Bronze',.06,n=4)
    h.tube((0,0,3.1),(-.1,0,4.6),.42,'Bronze',.3,n=6)
    lathe(h,-.1,0,[(4.6,.1),(4.9,.28),(5.2,.24),(5.4,.05)],'Bronze',6)
    h.tube((0,-.2,4.3),(.9,-.3,5.1),.12,'Bronze',n=4)


def westturm(q):
    """The great western tower: two Romanesque storeys, the Gothic belfry and Neumann's stone crown in three tiers."""
    u, r = -27.5, 8.3
    lathe(q,u,0,[(28.,r),(57.,r)],M,8,pi/8)
    for z,o in ((31.4,.3),(38.8,.4),(46.8,.5),(57.2,.75)):
        ring(q,u,0,r,z,o,.8)
    for a in SICHT:
        f, L = seite(q,u,0,r,a)
        blendbogen(f,L-1.1,32.,37.6,3,fond=T)
        lisenen(f,(-L/2,L/2),31.4,46.,1.2,.35)
        klangarkade(f,0,39.8,3.3,5.8)
        lanzette(f,0,-.05,48.,52.4,2.7,'reveal')
        spitzbogen(f,0,-.4,2.7,52.4,.38,.4,H)
        for s in (-1,1):
            f.block(s*1.54,-.2,50.2,.38,.4,4.4,H)
            f.block(s*2.75,-.2,51.6,.5,.4,9.6,H)
        f.block(0,-.14,51.6,.26,.16,7.2,H)
        f.block(0,-.16,50.4,2.7,.14,.24,H)
        wimperg(f,4.6,56.,6.4,y=-.72)
        bruestung(f,L+.5,57.4,1.7,step=.95,y=-.5)
    for i in range(8):
        a = pi/8+i*pi/4
        c = Riss(q,u+r*cos(a),r*sin(a),0.,a+pi/2)
        c.block(0,-.35,52.,1.3,1.3,10.,M)
        fiale(c,0,-.35,57.,8.4,.72)
        c = Riss(q,u+5.1*cos(a),5.1*sin(a),0.,a+pi/2)
        fiale(c,0,0,66.4,5.4,.42,A)
    lathe(q,u,0,[(57.,6.7),(62.,6.5)],A,8,pi/8)
    lathe(q,u,0,[(61.8,7.2),(62.4,7.2),(62.9,6.5),(64.2,5.6),(65.8,5.1),(66.6,5.1)],A,8,pi/8)
    lathe(q,u,0,[(66.4,5.5),(66.9,5.5),(67.1,4.4)],H,8,pi/8)
    lathe(q,u,0,[(66.9,4.3),(71.2,4.15)],A,8,pi/8)
    lathe(q,u,0,[(71.,4.8),(71.5,4.8),(71.9,4.2),(73.,3.1),(74.4,2.6),(75.,2.6)],A,8,pi/8)
    lathe(q,u,0,[(74.9,2.9),(75.3,2.9),(75.4,2.2),(78.5,2.1)],H,8,pi/8)
    lathe(q,u,0,[(78.4,2.6),(78.8,2.6),(79.4,2.1),(80.3,1.1),(81.2,.4)],S,8,pi/8)
    for a in SICHT:
        f, _ = seite(q,u,0,6.6,a)
        arch(f,0,-.12,58.,1.7,4.6,.85,'reveal',6)
        polygon(f,[(-1.6,62.2),(1.6,62.2),(0,65.2)],-.5,1.2,A)
        f, _ = seite(q,u,0,4.3,a)
        arch(f,0,-.05,67.6,1.4,3.,.7,'reveal',6)
        archivolt(f,0,-.2,69.9,.7,.7,.24,.2,H,6)
        f, _ = seite(q,u,0,2.2,a)
        arch(f,0,-.05,75.7,.85,2.5,.42,'reveal',5)
    lathe(q,u,0,[(81.,.12),(81.5,.55),(82.,.12)],'Gold',8)
    q.block(u,0,82.6,.14,.14,1.8,'Gold')
    q.add([(u-1.1,0,83.),(u+.5,0,82.9),(u+1.,0,83.9),(u+.2,0,83.5),(u-.9,0,84.1)],[(0,1,2,3,4),(4,3,2,1,0)],'Gold')


def treppenturm(q, u, v):
    """One of the slender octagons beside the western choir."""
    r = 3.8
    lathe(q,u,v,[(0,r),(48.,r)],M,8,pi/8)
    for z,o in ((26.4,.25),(33.4,.3),(40.6,.3),(48.2,.55)):
        ring(q,u,v,r,z,o)
    for a in SICHT:
        f, L = seite(q,u,v,r,a)
        lisenen(f,(-L/2,L/2),10.,47.6,.55,.22)
        arch(f,0,-.05,28.,.8,3.2,.4,'reveal',5)
        klangarkade(f,0,34.6,1.6,4.4)
        klangarkade(f,0,41.6,1.6,4.8)
        wimperg(f,2.9,48.2,3.4,y=-.3,loch=False)
    helm(q,u,v,[(48.2,3.9),(49.4,3.55),(60.4,.14)],A,rib=.13)
    kreuz(q,u,v,60.2,2.4)


def ostbau(q):
    """The eastern group: a plain block of the first cathedral, two round towers, the slated lantern and the apse."""
    q.block(40.,0,11.4,14.,40.,22.8,M)
    r = Riss(q,40.,0,0.,pi/2)
    dach(r,-20.,20.4,-7.4,7.4,22.8,9.6)
    f = Riss(q,40,-20)
    lisenen(f,(-6.5,-2.2,2.2,6.5),0.,22.,.8)
    for z in (11.,22.8):
        sims(f,14.,z,.5)
    for u in (-4.35,0,4.35):
        bogenfries(Riss(f,u),3.6,22.2,3)
    rundfenster(f,0,13.2,2.2,6.)
    polygon(f,[(-7.4,23.),(7.4,23.),(0,32.6)],-.2,.8,M)
    for s in (-1,1):
        f.tube((s*7.6,-.25,23.),(0,-.25,33.),.32,H,n=4)
    for i,h in enumerate((2.6,4.8,2.6)):
        arch(f,(i-1)*2.4,-.24,24.,1.3,h,.65,T,5)
    q.block(38.4,0,15.,15.4,16.4,30.,M)
    # The lantern above the eastern choir
    u, r = 38.4, 7.6
    lathe(q,u,0,[(28.,r),(48.4,r)],M,8,pi/8)
    for z,o in ((31.2,.3),(39.4,.4),(48.4,.6)):
        ring(q,u,0,r,z,o,.8)
    for a in SICHT:
        f, L = seite(q,u,0,r,a)
        lisenen(f,(-L/2,L/2),31.2,48.,1.,.34)
        blendbogen(f,L-1.2,32.4,38.2,3,fond='reveal')
        for s in (-1,1):
            klangarkade(f,s*1.35,40.6,1.9,5.6)
        polygon(f,[(-L/2,48.4),(L/2,48.4),(0,53.8)],-.4,.7,M)
        for s in (-1,1):
            f.tube((s*(L/2+.1),-.4,48.4),(0,-.4,54.2),.26,H,n=4)
        f.face([(.8*cos(i*tau/10),-.45,50.4+.8*sin(i*tau/10)) for i in range(10)],'reveal')
        archivolt(f,0,-.55,50.4,.8,.8,.24,.14,H,10,0,tau)
        lathe(f,0,-.1,[(53.8,.1),(54.4,.4),(54.9,.4),(55.4,.06)],H,5)
    helm(q,u,0,[(48.6,7.7),(50.4,7.),(65.6,.18)],S,rib=.18)
    kreuz(q,u,0,65.3,4.)
    # The round towers have flanked the eastern front since about 1000.
    for v in (16.4,-16.4):
        u, r = 46.4, 4.75
        lathe(q,u,v,[(0,r),(43.4,r-.15)],M,18,pi/18)
        for z,o in ((12.,.25),(20.4,.25),(28.4,.25),(36.,.3),(43.6,.6)):
            ring(q,u,v,r-.08,z,o,.6,n=18)
        for i in range(9):
            a = -pi+.1+i*pi/8
            f, _ = seite(q,u,v,r-.04,a,18)
            if i%2 == 0:
                lisenen(f,(0,),20.4,43.,.55,.24)
            else:
                klangarkade(f,0,37.2,1.35,4.4,2 if v < 0 else 1)
                arch(f,0,-.06,30.6,.8,2.8,.4,'reveal',5)
                arch(f,0,-.06,22.6,.7,2.4,.35,'reveal',5)
        lathe(q,u,v,[(43.6,5.5),(44.2,5.4),(56.6,.14)],S,18,pi/18)
        for a in (-pi*.8,-pi/2,-pi*.2):
            f = Riss(q,u,v,0.,a+pi/2)
            gaupe(f,0,-4.3,46.5,1.2,1.2,2.35)
        kreuz(q,u,v,56.4,2.8)
    # Apse
    n, r = 14, 9.2
    lathe(q,47.4,0,[(0,r),(24.,r)],M,n,pi/n)
    for i in range(n):
        a = tau*i/n
        if not -pi/2 < a-(tau if a > pi else 0) < .3:
            continue
        f, L = seite(q,47.4,0,r,a,n)
        galerie(f,L-.2,18.6,22.8,3)
        lisenen(f,(-L/2,L/2),0.,18.,.5)
        rundfenster(f,0,8.,1.7,6.4)
        sims(f,L,24.,.5)
    lathe(q,47.4,0,[(24.,9.9),(24.6,9.9),(32.4,.3)],S,n,pi/n)


def fluegel(q, u, v, L, T, h, rise, a, zeigt=True):
    """A wing of the cloister, L long. Tracery below, square library windows above."""
    f = Riss(q,u,v,0.,a)
    f.block(0,0,h/2,L,T,h,M)
    dach(f,-L/2-.4,L/2+.4,-T/2-.5,T/2+.5,h,rise)
    g = Riss(f,0,-T/2)
    if not zeigt:
        return
    n = round(L/4.8)
    t = L/n
    sims(g,L,5.6,.35,.4)
    sims(g,L,h,.45,.5)
    for i in range(n):
        x = ((i+.5)/n-.5)*L
        masswerk(g,x,1.3,3.,2.5,3,'Glas warm',t=.18)
        for s in (-1,1):
            g.face([(x+s*.85+e*.62,-.05,z) for e,z in ((-1,6.6),(1,6.6),(1,9.4),(-1,9.4))],'Glas warm' if (i*2+s)%5 else 'cool')
        g.block(x,-.12,8.,.34,.24,3.,H)
        g.block(x,-.13,8.3,3.1,.2,.22,H)
        for z in (6.45,9.55):
            g.block(x,-.12,z,3.5,.26,.3,H)
    for i in range(n+1):
        g.block((i/n-.5)*L,-.55,4.8,.8,1.2,9.6,M)
        g.block((i/n-.5)*L,-.75,5.2,.9,.9,.4,H)
    k = rise/(T/2+.5)
    for i in range(n//2):
        gaupe(f,((i+.5)/(n//2)-.5)*L,-(T/2+.5)*.78,h+.22*rise,1.7,1.4,k,pane='Glas warm')


p = city_parts()
q = dom(p)
langhaus(q)
querhaus(q)
for v in (12.8,-12.8):
    treppenturm(q,-37.6,v)
westchor(q)
westturm(q)
ostbau(q)
p.draw('Dom',0,0,0)
p = city_parts()
q = dom(p)
fluegel(q,-33.6,-45.,40.,9.,10.,6.4,pi/2,False)
fluegel(q,8.8,-45.,40.,9.,10.,6.4,-pi/2,False)
fluegel(q,-12.4,-61.5,51.4,9.4,10.,6.6,0.)
q.face([(-29,-57,.25),(4.4,-57,.25),(4.4,-24.,.25),(-29,-24.,.25)],'Rasen')
for a,b,c,d in ((-13.,-57.,-11.4,-24.),(-29.,-41.,4.4,-39.4)):
    q.face([(a,b,.4),(c,b,.4),(c,d,.4),(a,d,.4)],'Kies')
p.draw('Kreuzgang',0,0,0)
for u,v,w,l in ((0.,0.,122.,52.),(-12.4,-46.,54.,42.)):
    plots.reserve(*am_dom(u,v),w*K,l*K,DREH,fixed=True)


group('12  •  Altstadt')
glaeser = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','honey')
oben = ('cool','smoke','honey','cool','amber')
putze = ('Putz weiß','Putz creme','Putz weiß','Putz ocker','Putz rosa','Putz creme','Putz grau','Putz weiß','Putz grün','Putz rot','Putz creme','Putz blau')
schiefer = ('Schiefer','Schiefer dunkel','Schiefer hell','Schiefer braun','Schiefer')
pfannen = ('Pfanne rot','Pfanne braun','Pfanne rot')


def balken(f, y, u0, w0, u1, w1, t=.05, m='Balken'):
    """A timber in the plane of a wall."""
    L = hypot(u1-u0,w1-w0)
    a, b = -(w1-w0)/L*t/2, (u1-u0)/L*t/2
    f.face([(u0-a,y,w0-b),(u1-a,y,w1-b),(u1+a,y,w1+b),(u0+a,y,w0+b)],m)


def fenster(f, u, y, z, w, h, trim, detail, laden=None):
    """A casement in the wall v = y, in a frame of red sandstone, with shutters if they have a colour."""
    k = .04
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],paint.choice(glaeser))
    if laden:
        for s in (-1,1):
            c, e = u+s*(w/2+k+.052), .046
            f.face([(c-e,y-.03,z-.01),(c+e,y-.03,z-.01),(c+e,y-.03,z+h+.01),(c-e,y-.03,z+h+.01)],laden)
    if detail > 1:
        f.block(u,y-.035,z-.05,w+.13,.07,.035,trim)
        f.block(u,y-.026,z+h/2,.022,.012,h,'Kalkstein')
        f.block(u,y-.026,z+.66*h,w,.012,.022,'Kalkstein')


def fachwerk(f, L, y, z0, z1, n, floors, streben=True):
    """Timber framing over the floors between z0 and z1, n window bays wide."""
    s, t = (z1-z0)/floors, L/n
    for j in range(floors):
        a = z0+j*s
        balken(f,y-.016,-L/2,a+.03,L/2,a+.03,.07)
        balken(f,y-.016,-L/2,a+.23*s,L/2,a+.23*s,.04)
        balken(f,y-.016,-L/2,a+.8*s,L/2,a+.8*s,.04)
        for i in range(n+1):
            u = max(-L/2+.03,min(L/2-.03,(i/n-.5)*L))
            balken(f,y-.0195,u,a,u,a+s,.055)
        for i in range(n):
            u = ((i+.5)/n-.5)*L
            for e in (-1,1):
                balken(f,y-.0085,u+e*.04*t,a+.05*s,u+e*.36*t,a+.22*s,.036)
            if streben and i in (0,n-1):
                e = -1 if i == 0 else 1
                balken(f,y-.0085,u+e*.46*t,a+.78*s,u+e*.31*t,a+.24*s,.036)
    balken(f,y-.016,-L/2,z1-.03,L/2,z1-.03,.06)


def dachgaube(q, u, b, h, k, t, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope, t its place on the way up."""
    v = -b*(1-t)
    z, crest = h+k*(v+b), f+.42*w
    back, ridge = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.32*w,v-.012,z+.12*f),(u+.32*w,v-.012,z+.12*f),(u+.32*w,v-.012,z+.94*f),(u-.32*w,v-.012,z+.94*f)],paint.choice(oben))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.045, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back,o),(u,ridge,z+crest+.02),(u,v-.05,z+crest+.02)],roof)
    q.face([(u,v-.05,z+crest+.02),(u,ridge,z+crest+.02),(u-e,back,o),(u-e,v-.05,o)],roof)


def schornstein(q, u, v, z0, z1, w=.18):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('Pfanne braun','Mainsandstein','Putz grau','Pfanne braun')))
    q.block(u,v,z1,w*1.3,w*1.6,.05,'Bruchstein')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.065,.065,.065,.09,'Pfanne rot')


def satteldach(q, w, l, h, rise, m, wall, trim, over=.1, verge=.05):
    """A gabled roof, ridge along u, over a body w x l with its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.06),(s*A,s*-B,e-.06),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.06),(s*A,0,top-.06),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def markise(f, u, y, z, w, tief, m):
    """The awning of a shop."""
    a, b = u-w/2, u+w/2
    f.add([(a,y-.01,z),(b,y-.01,z),(b,y-tief,z-.13),(a,y-tief,z-.13),(b,y-tief,z-.19),(a,y-tief,z-.19)],[(3,2,1,0),(5,4,2,3),(0,1,4,5)],m)


def haus(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='trauf', rise=None, *, bays=None, shop=False, dormers=0,
         stacks=1, detail=1, trim=None, holz=0, laden=None, ecken=False):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v.

    holz counts the timber-framed floors from the eaves down, ecken adds quoins of red sandstone.
    """
    q = Riss(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    trim = trim or paint.choice(('Mainsandstein','Mainsandstein','Domstein hell','Kalkstein'))
    bays = bays or max(2,round(w/(.8*s)))
    q.block(0,0,h/2-.15,w,l,h+.3,wall)
    if .5*min(.4*w/bays,.34*s)+.145 > .5*w/bays:
        laden = None   # no room for shutters between the windows
    low = h-holz*s
    if holz:
        q.block(0,0,low+holz*s/2+.02,w+.1,l+.1,holz*s-.04,'Putz weiß' if wall != 'Putz weiß' else 'Putz creme')
        a, b = a+.05, b+.05
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w*.8)) if side%2 else bays
        f, t = Riss(q,0,0,0,side*pi/2), span/n
        f.block(0,-out+(.05 if holz else 0.),.04*s,span+.02,.05,.14*s,'Mainsandstein')
        for j in range(floors):
            o = out-(.05 if holz and j < floors-holz else 0.)
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    k = .37*t
                    f.face([(u+e*(k+.04),-o-.012,c) for e,c in ((-1,.02),(1,.02),(1,.78*s),(-1,.78*s))],trim)
                    f.face([(u+e*k,-o-.022,c) for e,c in ((-1,.05*s),(1,.05*s),(1,.72*s),(-1,.72*s))],paint.choice(('honey','amber','cool','honey','smoke')))
                elif j == 0 and side == 0 and i == bays//2:
                    f.face([(u+e*.16*s,-o-.012,c) for e,c in ((-1,0.),(1,0.),(1,.7*s),(-1,.7*s))],trim)
                    f.face([(u+e*.12*s,-o-.02,c) for e,c in ((-1,0.),(1,0.),(1,.64*s),(-1,.64*s))],paint.choice(('Holz','Balken','Laden grün')))
                else:
                    fenster(f,u,-o,(j+.26)*s,min(.4*t,.34*s),.52*s,trim,detail if side == 0 else min(detail,1),laden if j >= floors-holz or not holz else None)
        if shop and side == 0 and paint.random() < .6:
            markise(f,0,-out+(.05 if holz else 0.),.86*s,span*.92,.3,paint.choice(('Tuch','Tuch','a8443a','3f6b52','c9a45c')))
        if holz:
            fachwerk(f,span+.1,-out,low,h,n,holz)
        elif floors > 2:
            f.block(0,-out,s*.99,span+.04,.08,.05,trim)
        if ecken and not holz:
            for e in (-1,1):
                for i in range(int(h/.2)):
                    f.block(e*(span/2-.05-.02*(i%2)),-out,.1+.2*i,.1+.04*(i%2),.05,.17,'Mainsandstein')
    q.block(0,0,h-.045,2*a+.09,2*b+.09,.09,trim)
    w, l = 2*a, 2*b
    rise = rise or min(.55*l,1.5*s)
    top, k = h+rise, 0.
    if style == 'giebel':
        g = Riss(q,0,0,0,pi/2)
        satteldach(g,l,w,h,rise,roof,wall if not holz else 'Putz creme',trim)
        f = Riss(q,0,0,0,0. if cos(turn) > 0 else pi)
        for u,o in ((-.17*w,.1),(.17*w,.1)) if w > 1.5 else ((0,.12),):
            fenster(f,u,-b,h+o*rise,.24*s,.38*s,trim,detail)
        if rise > 1.1:
            fenster(f,0,-b,h+.52*rise,.18*s,.26*s,trim,1)
        if holz:
            for e in (-1,1):
                balken(f,-b-.016,e*w*.47,h+.06*rise,e*.02,h+.95*rise,.05) if e > 0 else balken(f,-b-.016,-.02,h+.95*rise,-w*.47,h+.06*rise,.05)
            balken(f,-b-.0195,-.27*w,h+.46*rise,.27*w,h+.46*rise,.05)
            balken(f,-b-.0085,0,h,0,h+.46*rise,.045)
    elif style == 'walm':
        k = 2*rise/l
        e = max(.03,a-.9*b)
        base = [(-a-.09,-b-.09),(a+.09,-b-.09),(a+.09,b+.09),(-a-.09,b+.09)]
        rings(q,[[(u,v,h-.05) for u,v in base],[(u,v,h) for u,v in base],[(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansarde':
        knee, inset = h+.62*rise, .2*b
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,m in ((h-.04,.1),(h+.02,.09),(knee,-inset))]
                +[[(u*max(.03,a-.75*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
        n = max(1,dormers or round(.7*bays))
        for side in range(4):
            f = Riss(q,0,0,0,side*pi/2)
            if (cos(turn),-sin(turn),-cos(turn),sin(turn))[side] < .2:
                continue
            span, out = (l,a) if side%2 else (w,b)
            m = n if side%2 == 0 else max(1,round(n*l/w))
            for i in range(m):
                u, g = ((i+.5)/m-.5)*(span-.2), min(.34,.5*span/m)
                f.block(u,-out+.5*inset,h+.32*rise,g,1.3*inset,.44*rise,trim)
                f.block(u,-out+.5*inset,h+.56*rise,g+.08,1.5*inset,.05,roof)
                f.face([(u+e*.32*g,-out-.16*inset,h+c*rise) for e,c in ((-1,.15),(1,.15),(1,.5),(-1,.5))],paint.choice(oben))
    else:
        k = 2*rise/l
        satteldach(q,w,l,h,rise,roof,wall if not holz else 'Putz creme',trim)
        if style == 'zwerch':
            # A cross gable in the middle of the front
            g, r = .46*w, min(.86*rise,.5*w)
            y = -b-.02
            f = Riss(q,0,0,0,0.)
            t = h+.62*s
            f.face([(-g/2,y,h-.1),(g/2,y,h-.1),(g/2,y,t),(0,y,t+r*.9),(-g/2,y,t)],wall if not holz else 'Putz creme')
            for e in (-1,1):
                back = -b+(t-h)/k
                v = [(e*g/2,y,h-.1),(e*g/2,back,t),(e*g/2,y,t)]
                f.face(v if e > 0 else v[::-1],wall if not holz else 'Putz creme')
                c, o = g/2+.05, t-.05
                v = [(e*c,y-.06,o),(e*c,back,o),(0,min(-.01,-b+(t+.9*r-h)/k),t+.9*r+.02),(0,y-.06,t+.9*r+.02)]
                f.face(v if e > 0 else v[::-1],roof)
            fenster(f,0,y,h+.12*s,.26*s,.46*s,trim,detail)
            dormers = 0
    if style in ('trauf','zwerch') and rise > .8:
        for side in (1,3):
            if (0,-sin(turn),0,sin(turn))[side] > .08:
                fenster(Riss(q,0,0,0,side*pi/2),0,-a,h+.18*rise,.24*s,.38*s,trim,1)
    room = 2*a-1.5*b if style == 'walm' else w*.9
    if room < .5*dormers*s:
        dormers = min(dormers,1)
    for i in range(dormers if k else 0):
        width = min(.5*s,.6*w/dormers)
        for g,facing in ((q,cos(turn)),(Riss(q,0,0,0,pi),-cos(turn))):
            if facing > .2:
                dachgaube(g,((i+.5)/dormers-.5)*room,b,h,k,.24,width,.42*s,'Schiefer dunkel' if roof in schiefer else trim,roof)
    if k and not dormers and style == 'trauf':
        for u in paint.sample((-.36,-.12,.14,.37),paint.choice((0,1,2,2))):
            v, n = -b*paint.uniform(.42,.62), hypot(k,1.)
            for o,m,j in ((.02,'Eisen',.13),(.032,paint.choice(('cool','cool','honey')),.1)):
                q.face([(u*w+c*j,v+t*1.35*j/n-o*k/n,h+k*(v+t*1.35*j/n+b)+o/n) for c,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    for i in range(stacks):
        front = style == 'giebel'
        u = (.24 if (i+floors)%2 else -.24)*w if front else (.32 if i else -.34)*w*paint.uniform(.75,1.12)
        v = paint.uniform(-.1,.35)*l if front else paint.uniform(.1,.28)*l
        schornstein(q,u,v,h,top+paint.uniform(.06,.24)*s,.135)


for name,tone,shade in (('Laden grün','4d6b57','36493f'), ('Laden rot','7d3b33','5a2923'), ('Laden grau','8f9ba0','6d787d')):
    surface(name,tone,.6,texture=(shade,(5.,5.,7.),.01))


# The edge of the citadel's terrace, a depth over x: two bastions and the curtain between them
RAND, TERRASSE = [(-44.,-46.),(-30.,-45.),(-20.,-47.),(-13.4,-41.6),(-7.,-49.4),(6.6,-50.4),(13.,-42.6),(19.,-48.),(30.,-46.),(44.,-46.)], 2.6


def rand(x):
    for (a,b),(c,d) in zip(RAND,RAND[1:]):
        if x <= c:
            return b+(d-b)*(x-a)/(c-a)
    return RAND[-1][1]


def zeile(name, seed, line, t0=0, t1=99, *, side=1, w=(1.35,2.05), l=(1.95,2.4), h=(1.2,1.6), storey=.48, detail=1, shop=False, gaps=.05,
          styles=('trauf','trauf','trauf','zwerch','mansarde','giebel','giebel','walm'), red=.3, steep=.62, skip=None, back=0., holz=.2):
    """Terraced houses along a polyline. side=1 lets the fronts look to the right of the walking direction."""
    r, p = Random(seed), city_parts()
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(line,line[1:])]
    def point(t):
        for i,(a,b,L) in enumerate(legs):
            if t <= L or i == len(legs)-1:
                return a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L, atan2(b[1]-a[1],b[0]-a[0])
            t -= L
    whole, t, last = sum(L for *_,L in legs), t0, (None,None)
    t1 = min(whole,t1)
    while t < t1:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        x, d, a = point(t+k/2)
        a += (0. if side > 0 else pi)+r.uniform(-.03,.03)
        t += k+(r.uniform(.7,1.4) if r.random() < gaps else 0.)
        o = m/2+back+r.uniform(0.,.12)
        x, d = x-o*sin(a), d+o*cos(a)
        if abs(x) > 27.+.1*d or d < rand(x)+1.9 or (skip and skip(x,d)) or not plots.fits(x,d,.86*k,.86*m,a):
            continue
        plots.reserve(x,d,k,m,a,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in putze if q != last[0]]), r.choice([q for q in (pfannen if r.random() < red else schiefer) if q != last[1]])
        if style == 'mansarde':
            last = last[0], r.choice(schiefer)
        timber = r.random() < holz and style != 'mansarde'
        floors = max(2,round(e/storey))
        z = min(boden(x+u*k/2,d+v*m/2) for u in (-1,1) for v in (-1,1))
        haus(p,x,d,z,k,m,e,floors,*last,a,style,(steep*(k*1.02 if style == 'giebel' else m))*r.uniform(.92,1.12),
             shop=shop and r.random() < .9,detail=detail,dormers=r.choice((0,1,2,2)) if style not in ('giebel','zwerch') else 0,stacks=r.choice((0,1,1,1,2)),
             holz=min(floors-1,r.choice((1,2,2))) if timber else 0,laden=r.choice((None,None,'Laden grün','Laden rot','Laden grau')),ecken=r.random() < .4)
    if p.vs:
        p.draw(name,0,0,0)


def gasse(points, w):
    """Keep a street free of houses and pave it."""
    for a,b in zip(points,points[1:]):
        plots.reserve((a[0]+b[0])/2,(a[1]+b[1])/2,hypot(b[0]-a[0],b[1]-a[1])+.3*w,w,atan2(b[1]-a[1],b[0]-a[0]),fixed=True)


def pflaster(name, points, w, m, lift=.02):
    """A strip of paving over the terrain."""
    way = []
    for a,b in zip(points,points[1:]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.))
        way += [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    way.append(points[-1])
    vs = []
    for i,(x,d) in enumerate(way):
        a, b = way[max(0,i-1)], way[min(len(way)-1,i+1)]
        L = hypot(b[0]-a[0],b[1]-a[1])
        n = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
        for s in (1,-1):
            vs.append(xyz(x+s*n[0],d+s*n[1],boden(x+s*n[0],d+s*n[1])+lift))
    mesh(name,vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(way)-1)],m,True)


AUGUSTINER = [(9.4,-48.),(7.6,-39.),(5.6,-30.),(3.8,-22.),(2.3,-15.6),(1.2,-12.4)]
WEISSLILIEN = [(-7.2,-48.),(-9.4,-37.),(-11.2,-27.),(-12.4,-18.),(-13.1,-9.),(-13.4,1.),(-13.4,7.)]
GREBEN = [(20.2,-48.),(17.,-36.),(14.4,-26.),(12.6,-17.),(11.8,-9.),(11.6,-5.)]
RHEINSTR = [(28.,-38.),(24.4,-25.),(22.4,-13.),(21.8,-3.),(21.4,7.)]
for way,w,m in ((AUGUSTINER,1.7,'Platten'),(WEISSLILIEN,1.8,'Asphalt'),(GREBEN,1.35,'Pflaster'),(RHEINSTR,2.2,'Asphalt')):
    gasse(way,w)
    if m != 'Pflaster':
        pflaster('Road bed',way,w-.4,m)


def feld(name, corners, m, lift=.012):
    """A paved field on level ground."""
    mesh(name,[xyz(x,d,lift) for x,d in corners],[tuple(range(len(corners)))],m)


group('13  •  Kirchen und Plätze')
STEPHAN, KS = (-5.5,-16.9), .096


def stephan(q):
    """St Stephen's on its hill: a white hall church with red buttresses, blue windows and the octagonal western tower."""
    W, R = 'Putz weiß', 'Mainsandstein'
    q.block(-2.,0,8.5,33.,22.,17.,W)
    dach(q,-18.6,14.6,-11.9,11.9,17.,12.8,'Schiefer')
    q.block(8.6,0,8.5,9.4,31.,17.,W)
    r = Riss(q,8.6,0,0.,pi/2)
    dach(r,-15.45,15.9,-5.4,5.4,17.,9.8,'Schiefer')
    f = Riss(q,8.6,-15.5)
    polygon(f,[(-4.7,17.),(4.7,17.),(0,25.6)],-.15,.6,W)
    for s in (-1,1):
        f.tube((s*5.4,-.2,16.8),(0,-.2,27.),.3,R,n=4)
        f.block(s*4.6,-.5,8.,1.1,1.4,16.,R)
    masswerk(f,0,4.6,10.6,4.4,4,'Glas azur',R,.24)
    f.face([(.9*cos(i*tau/10),-.2,20.+.9*sin(i*tau/10)) for i in range(10)],'Glas azur')
    q.block(17.6,0,8.5,9.,13.,17.,W)
    dach(q,13.,22.4,-7.1,7.1,17.,9.4,'Schiefer')
    lathe(q,22.,0,[(0,6.98),(17.,6.98)],W,8,pi/8)
    lathe(q,22.,0,[(17.,7.7),(26.3,.2)],'Schiefer',8,pi/8)
    for a in (-pi/2,-pi/4,0.):
        f, L = seite(q,22.,0,7.03,a)
        masswerk(f,0,4.4,12.,2.9,3,'Glas blau',R,.22)
        lisenen(f,(-L/2,L/2),0.,15.6,.9,1.1,R)
        sims(f,L,17.,.4,.5,R)
    f = Riss(q,16.6,-6.5)
    masswerk(f,0,4.4,12.,2.7,3,'Glas blau',R,.22)
    f = Riss(q,-7.2,-11.)
    sims(f,22.4,17.,.45,.6,R)
    for i in range(4):
        masswerk(f,(i-1.5)*5.4,4.4,11.4,3.1,3,('Glas blau','Glas azur')[i%2],R,.22)
    for i in range(5):
        f.block((i-2)*5.4,-.8,7.,1.05,1.7,14.,R)
        f.add([(x,y,z) for x in ((i-2)*5.4-.6,(i-2)*5.4+.6) for y,z in ((-1.8,14.),(0,14.),(0,16.4))],[(0,2,1),(3,4,5),(0,3,5,2)],'Domstein hell')
    for u,t in ((-13.,.2),(-7.,.2),(-1.,.2),(-10.,.55),(-4.,.55)):
        gaupe(q,u,-11.9*(1-t),17.+12.8*t,1.7,1.5,12.8/11.9,'Schiefer','Schiefer')
    # Tower
    u = -24.
    q.block(u,0,13.,14.4,14.4,26.,W)
    for k in range(4):
        f = Riss(q,u,0,0.,k*pi/2)
        g = Riss(f,0,-7.2)
        sims(g,14.4,26.,.5,.7,R)
        lisenen(g,(-6.6,6.6),0.,25.6,1.3,.25,R)
        for z in (7.,16.5):
            masswerk(g,0,z,z+4.4,2.2,2,'Glas tief',R)
    lathe(q,u,0,[(26.,7.5),(48.,7.4)],W,8,pi/8)
    for z,o in ((37.,.35),(48.2,.7)):
        ring(q,u,0,7.45,z,o,.8,R)
    for a in SICHT:
        f, L = seite(q,u,0,7.45,a)
        lisenen(f,(-L/2,L/2),26.,47.6,1.1,.25,R)
        masswerk(f,0,28.6,32.6,1.9,2,'Glas tief',R)
        masswerk(f,0,39.,43.4,2.4,2,'reveal',R)
    lathe(q,u,0,[(48.2,8.4),(49.,8.4),(51.,7.9),(53.6,6.4),(55.6,4.2),(57.,3.),(58.,2.7)],'Schiefer',8,pi/8)
    lathe(q,u,0,[(57.8,2.2),(61.8,2.2)],W,8,pi/8)
    for a in SICHT:
        f, _ = seite(q,u,0,2.2,a)
        arch(f,0,-.05,58.4,1.,2.8,.5,'reveal',5)
    lathe(q,u,0,[(61.7,2.9),(62.2,2.9),(63.4,2.2),(64.4,1.),(65.6,.5),(67.,.12)],'Schiefer',8,pi/8)
    kreuz(q,u,0,66.6,4.4)


def augustiner(q):
    """The Augustinian church with its baroque front of red sandstone. The front stands at v = 0."""
    R, L = 'Mainsandstein', 'Domstein hell'
    q.block(0,15.4,7.4,15.,30.,14.8,'Putz creme')
    r = Riss(q,0,15.4,0.,pi/2)
    dach(r,-15.2,15.2,-8.1,8.1,14.8,9.4,'Schiefer')
    f = Riss(q,0,0)
    f.block(0,.1,8.2,17.4,1.2,16.4,R)
    for z in (1.,8.6,16.6):
        f.block(0,-.55,z,18.2,1.3,.8 if z > 2 else 2.,L)
    for u in (-7.7,-3.,3.,7.7):
        f.block(u,-.75,5.,1.2,.6,6.4,L)
        f.block(u,-.75,12.7,1.1,.5,7.,L)
    polygon(f,[(-8.8,17.),(8.8,17.),(7.4,18.8),(5.2,19.5),(4.5,22.6),(3.4,24.6),(1.6,25.4),(0,26.8),(-1.6,25.4),(-3.4,24.6),(-4.5,22.6),(-5.2,19.5),(-7.4,18.8)],-.5,1.,R)
    f.block(0,-.9,23.8,7.4,.7,.5,L)
    arch(f,0,-.62,17.8,1.9,4.4,.95,'cool',6)
    archivolt(f,0,-.85,21.25,.95,.95,.3,.3,L,6)
    for u in (-5.35,5.35):
        arch(f,u,-.55,10.,1.8,4.4,.9,'Glas warm',6)
        archivolt(f,u,-.8,13.5,.9,.9,.3,.3,L,6)
        arch(f,u,-.55,2.6,1.8,4.,.9,'Glas warm',6)
    arch(f,0,-.6,10.,2.4,5.2,1.2,'Glas warm',6)
    archivolt(f,0,-.85,14.,1.2,1.2,.35,.3,L,6)
    arch(f,0,-.6,0.,2.6,5.6,1.3,'Holz',6)
    archivolt(f,0,-1.,4.3,1.3,1.3,.5,.5,L,6)
    lathe(f,0,-1.,[(8.8,.5),(10.2,.36),(11.2,.46),(11.8,.2),(12.3,.3),(12.8,.05)],'Kalkstein',6)
    kreuz(f,0,0,26.6,3.)
    for s in (-1,1):
        fiale(f,s*7.6,.12,17.,4.2,.5,L)


def torturm(q, h, w, wall, first, ecken=False):
    """A gate tower of the city wall under a steep hipped roof."""
    q.block(0,0,h/2,w,w,h,wall)
    for k in range(4):
        f = Riss(Riss(q,0,0,0.,k*pi/2),0,-w/2)
        for e in (-1,1):
            for i in range(int(h/1.6)):
                f.block(e*(w/2-.45-.2*(i%2)),-.05,.8+1.6*i,.9+.4*(i%2),.24,1.4,'Mainsandstein')
        for z in (h*.33,h*.62,h):
            sims(f,w,z,.35,.45,'Mainsandstein')
        if k%2 == 0:
            arch(f,0,-.06,0.,w*.4,h*.24,w*.2,'reveal',6)
            archivolt(f,0,-.3,h*.24-w*.2,w*.2,w*.2,.5,.3,'Mainsandstein',6)
        for z in (.4,.53,.7,.84):
            for u in (-.2,.2):
                f.face([(u*w+e*.42,-.06,z*h+c) for e,c in ((-1,0),(1,0),(1,1.7),(-1,1.7))],paint.choice(('cool','smoke','honey')))
                f.block(u*w,-.1,z*h-.12,1.3,.24,.24,'Mainsandstein')
    lathe(q,0,0,[(h,.77*w),(h+.4,.77*w),(h+first*.55,.4*w),(h+first,.06*w)],'Schiefer',4,pi/4)
    if ecken:
        for a in (.25,.75,1.25,1.75):
            u, v = .66*w*cos(a*pi), .66*w*sin(a*pi)
            lathe(q,u,v,[(h-2.6,.2),(h-1.4,1.),(h+1.6,1.)],wall,8,pi/8)
            lathe(q,u,v,[(h+1.6,1.3),(h+4.8,.06)],'Schiefer',8,pi/8)
    kreuz(q,0,0,h+first-.2,2.2)


def theater(q):
    """The State Theatre: Moller's half round of arcades, with the glass drum of today on top."""
    W, R = 'Sandstein', 'Domstein hell'
    q.block(0,16.,8.5,44.,26.,17.,W)
    q.block(0,20.,20.,26.,20.,8.,'Putz grau')
    lathe(q,0,2.,[(0,17.),(8.2,17.)],W,24)
    lathe(q,0,2.,[(8.2,16.),(15.6,16.)],W,24)
    for z,r in ((8.2,17.),(15.6,16.),(1.,17.1)):
        ring(q,0,2.,r,z,.5,.8,R,24)
    for i in range(1,12):
        a = -pi+i*pi/12+pi/24
        for r,z,h in ((17.,1.4,5.6),(16.,9.4,4.6)):
            f, _ = seite(q,0,2.,r,a,24)
            arch(f,0,-.08,z,2.4,h,1.2,'Glas warm',6)
            archivolt(f,0,-.3,z+h-1.2,1.2,1.2,.36,.3,R,6)
    lathe(q,0,4.,[(15.8,13.),(20.6,13.)],'Glas warm',24)
    for i in range(24):
        q.vertical(13.1*cos(i*tau/24),4.+13.1*sin(i*tau/24),15.8,20.8,.16,'Eisen',n=4)
    lathe(q,0,4.,[(20.6,13.8),(21.2,13.8),(22.4,12.),(23.,.4)],'Blei',24)


def marktbrunnen(p, x, d, k=.16):
    """The Renaissance fountain of 1526: three carved pillars, a painted crown and the Virgin on top."""
    q = Riss(p,x,d,.03,.2,k)
    lathe(q,0,0,[(0,3.4),(.3,3.4),(.3,2.9)],'Bruchstein',12)
    lathe(q,0,0,[(.3,2.5),(1.5,2.6),(1.7,2.75),(1.7,2.3),(1.3,2.3)],'Mainsandstein',12,caps=False)
    q.face([(2.3*cos(i*tau/12),2.3*sin(i*tau/12),1.35) for i in range(12)],'Wasser')
    for i in range(3):
        a = -pi/2+i*tau/3
        u, v = 1.9*cos(a), 1.9*sin(a)
        q.block(u,v,2.6,.6,.6,5.,'Mainsandstein')
        q.block(u,v,3.4,.7,.7,.4,'Gold')
        q.block(u,v,5.2,.85,.85,.36,'Domstein hell')
        q.tube((u,v,5.4),(0,0,7.),.24,'Mainsandstein',n=5)
        lathe(q,u,v,[(5.4,.2),(6.,.34),(6.5,.1)],'Gold',5)
    lathe(q,0,0,[(5.4,1.7),(6.,1.9),(6.3,1.5),(7.,1.),(7.4,.5)],'Mainsandstein',6)
    lathe(q,0,0,[(5.9,1.98),(6.1,1.98)],'Gold',6)
    lathe(q,0,0,[(7.4,.34),(8.6,.22),(9.,.3),(9.3,.05)],'Kalkstein',6)


surface('Wasser','6d8c96',.12,.2,('4f6f7c',(1.6,1.8,1.),.01))
p = city_parts()
stephan(Riss(p,*STEPHAN,boden(*STEPHAN),0.,KS))
plots.reserve(STEPHAN[0],STEPHAN[1],6.4,4.2,0.,fixed=True)
p.draw('St. Stephan',0,0,0)
p = city_parts()
AUGUSTINERKIRCHE, KA = (6.05,-26.9), .118
augustiner(Riss(p,*AUGUSTINERKIRCHE,0.,-pi/2+.22,KA))
plots.reserve(AUGUSTINERKIRCHE[0]+1.8,AUGUSTINERKIRCHE[1]+.4,4.4,2.5,.22,fixed=True)
augustiner(Riss(p,16.4,-20.4,0.,-pi/2+.18,.11))
plots.reserve(18.,-20.1,4.2,2.3,.18,fixed=True)
torturm(Riss(p,18.6,-11.4,0.,.12,.13),21.,8.6,'Bruchstein',14.,True)
plots.reserve(18.6,-11.4,1.8,1.8,.12,fixed=True)
theater(Riss(p,-19.4,2.4,0.,.25,.082))
plots.reserve(-19.6,3.2,4.4,4.4,.25,fixed=True)
marktbrunnen(p,8.95,2.1)
p.draw('Altstadt • Wahrzeichen',0,0,0)

# Squares: the Leichhof below the western choir, the garden side of the cloister and the Liebfrauenplatz in the east
for x,d,w,l,a in ((-8.6,-6.6,7.4,8.4,.1),(.4,-10.7,8.2,4.4,.16),(11.4,-.6,6.,10.,.1)):
    plots.reserve(x,d,w,l,a,fixed=True)
feld('Road bed',[(-12.4,-11.6),(-5.6,-10.6),(-4.,-13.2),(4.9,-12.4),(4.6,-7.2),(-3.4,-9.2),(-4.6,-3.),(-12.2,-2.8)],'Platten')
feld('Road bed',[(8.3,-6.2),(14.5,-5.4),(14.2,4.4),(8.2,4.2)],'Platten')

# The green on St Stephen's hill
mesh('Continuous park',[xyz(x,d,boden(x,d)+.03) for d in (-20.6,-20.,-19.4,-18.8,-18.2) for x in (-9.3,-8.3,-7.3,-6.3,-5.3,-4.3,-3.3,-2.3)],
     [(j*8+i,j*8+i+1,j*8+i+9,j*8+i+8) for j in range(4) for i in range(7)],'Rasen',True)
p = city_parts()
for i in range(14):
    # Its retaining wall steps down on both sides
    x = -9.05+.5*i
    z = boden(x,-20.65)
    p.block(x,-20.65,z-.1,.5,.14,.5,'Mainsandstein')
    p.block(x,-20.65,z+.17+.004*(i%2),.52,.2,.05,'Domstein hell')
p.draw('St. Stephan • Mauer',0,0,0)

group('12  •  Altstadt')
schmal = dict(w=(1.15,1.6),l=(1.8,2.1),h=(1.25,1.65))
zeile('Augustinerstraße • Ost',11,[(x+.95,d) for x,d in AUGUSTINER[:-1]],side=-1,shop=True,detail=2,holz=.35,gaps=0.,**schmal)
zeile('Augustinerstraße • West',12,[(x-.95,d) for x,d in AUGUSTINER[:-1]],side=1,shop=True,detail=2,holz=.35,gaps=0.,**schmal)
zeile('Weißliliengasse • Ost',13,[(x+1.02,d) for x,d in WEISSLILIEN],side=-1,shop=True,detail=2,holz=.1)
zeile('Weißliliengasse • West',14,[(x-1.02,d) for x,d in WEISSLILIEN],side=1,shop=True,holz=.1)
zeile('Grebenstraße • Ost',15,[(x+.8,d) for x,d in GREBEN],side=-1,detail=2,holz=.3,**schmal)
zeile('Grebenstraße • West',16,[(x-.8,d) for x,d in GREBEN],side=1,holz=.3,**schmal)
zeile('Rheinstraße • Ost',17,[(x+1.25,d) for x,d in RHEINSTR],side=-1,h=(1.5,2.),holz=0.)
zeile('Rheinstraße • West',18,[(x-1.25,d) for x,d in RHEINSTR],side=1,h=(1.5,2.),holz=0.)
zeile('Leichhof',19,[(-12.4,-1.9),(-8.6,-2.3)],shop=True,detail=2,gaps=0.,holz=.4,h=(1.25,1.5),**{k:schmal[k] for k in 'wl'})
zeile('Domstraße',20,[(4.7,-7.),(8.3,-6.1)],shop=True,detail=2,gaps=0.,holz=.3,h=(1.05,1.3),w=(1.1,1.4),l=(1.5,1.7))
zeile('Liebfrauenplatz',21,[(8.8,5.),(15.4,5.6)],shop=True,detail=2,gaps=0.,holz=0.,h=(1.4,1.7),styles=('giebel','zwerch','giebel','mansarde'),**{k:schmal[k] for k in 'wl'})
for j,d in enumerate((-15.5,-20.4,-25.4,-30.6,-36.,-41.4)):
    zeile(f'Gassen {j}',60+j,[(-30.,d+.9),(-14.,d-.3),(-3.,d+.3),(4.,d-.1),(15.,d-.5),(31.,d+.7)],shop=j == 0,detail=2 if j in (0,3,4,5) else 1,holz=.28)
for j,d in enumerate((-10.4,-5.4,-.4)):
    zeile(f'Westen {j}',70+j,[(-31.,d+.6),(-14.4,d-.2)],holz=.12)
    zeile(f'Osten {j}',80+j,[(13.6,d+.2),(31.,d-.8)],holz=.12)
zeile('Schusterstraße',90,[(-31.,4.2),(-9.6,3.6)],holz=.1)


group('14  •  Stadt am Rhein')
HORIZONT = .4295


def stelle(u, top):
    """The ground (x, d) that appears at u and top in the frame."""
    d = 2.
    while d < 60.:
        x = lens.x+u/lens.scale(d,boden(0.,d))
        if lens.see(x,d,boden(x,d))[1] <= top:
            break
        d += .1
    return x, d


BRUECKE = (-3.4,nah(-3.4)-.1), (12.4,fern(12.4)+.2)
stadt = bd.City('Stadt am Rhein',455,near=3.,far=44.,top=.44,level=0.,turn=.3,shrink=.55,cell=(7.4,6.),storey=.42,pitch=.32,haze=(.02,.16),start=3.)
stadt.base = lambda d: boden(0.,d)
stadt.ground = lambda x,d: boden(x,d)+.02
stadt.reserve(*am_dom(0,-10),130*K,92*K,DREH)


def ufer(x, d):
    """The town stops a promenade short of the river."""
    return 6.6 < d < nah(x)-2.4


def rathaus():
    """Jacobsen's town hall: grey Norwegian marble behind a metal grid, on a terrace above the river."""
    b = city_parts()
    grau = bd.facade('868d92',.2,.3,pane=(.62,.74),lit=.4)
    b.block(0,-.2,.16,4.6,2.6,.32,'b9b7b0')
    b.block(0,0,1.36,3.3,1.25,2.1,grau)
    b.block(0,0,2.47,3.42,1.37,.14,'c3c6c6')
    b.block(-.3,.1,2.66,2.1,.7,.26,'8d9294')
    for i in range(18):
        b.block((i-8.5)*.194,-.68,1.36,.035,.09,2.1,'c9cdce')
    for i in range(7):
        b.block(0,-.68,.42+.3*i,3.4,.07,.035,'c9cdce')
        for s in (-1,1):
            b.block(s*1.7,0,.42+.3*i,.07,1.3,.035,'c9cdce')
    for i in range(6):
        for s in (-1,1):
            b.block(s*1.7,(i-2.5)*.22,1.36,.09,.035,2.1,'c9cdce')
    return b


def halle():
    """The Rheingoldhalle, long and low beside the town hall."""
    b = city_parts()
    b.block(0,0,.5,4.4,2.6,1.,'d4d0c6')
    for i in range(14):
        b.face([((i-6.5)*.3+s*.11,-1.31,z) for s,z in ((-1,.14),(1,.14),(1,.8),(-1,.8))],'honey' if i%3 else 'cool')
    b.block(0,0,1.05,4.6,2.8,.12,'aeb3b4')
    b.block(.5,.2,1.4,2.6,1.5,.7,'c08b4e')
    b.block(.5,.2,1.78,2.7,1.6,.08,'9aa0a2')
    return b


stadt.avenue([(-34.,8.4),(-24.,14.5),(-11.4,27.4)],1.7,lamps=False)
stadt.put(bd.domed(5.4,3.6,wall='sandstone',cap='copper',wings=1.2),*stelle(-8.5,.4815),.2,name='Christuskirche',scale=.84,flood=.3)
stadt.put(bd.church(3.4,2,wall='d9a08c',trim='sandstone',head='onion',cap='slate',roof='slate',nave=.62,pointed=False),*stelle(-12.2,.533),.5,name='St. Peter',flood=.2)
stadt.put(rathaus(),10.9,16.8,.22,name='Rathaus',flood=.12,scale=1.22)
stadt.put(halle(),15.6,14.6,.3,name='Rheingoldhalle')
b = city_parts()
torturm(Riss(b,0,0,0,0.,.125),19.,8.4,'Putz weiß',11.)
stadt.put(b,13.2,10.6,.16,name='Eisenturm')
for u,h in ((-21.,4.2),(-19.6,4.2)):
    stadt.put(bd.skyscraper(h,1.6,1.1,style='slab',tone='8f8a84',pitch=.2,storey=.22),*stelle(u,.512),.4,name='Bonifaziusturm',haze=.06)
for i in range(52):
    # The promenade along the Rhine
    x = -32.+1.25*i
    if abs(x-BRUECKE[0][0]) > 1.5:
        stadt.tree(x,nah(x)-1.3,stadt.rng.uniform(.4,.52),boden(x,nah(x)-1.3)-.05)
stadt.fill(('old','quarter','quarter'),where=ufer,fit=True,roofs=('4f5866','5d6673','6b727b','545d68','8c4a3a','7a5a50'),
           walls=('f1e6d0','e6d2ab','d9a68e','cfc9be','c98f78'),roof=('gable','gable','mansard','hip'),lamps=0,lit=.36,parks=.04,squares=0.)
stadt.stats()


group('15  •  Rheinbrücke und Kastel')


def bruecke(p, a, b, z, hoch):
    """The Theodor Heuss Bridge: five flat steel arches between piers of red stone, the road on top."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Riss(p,(a[0]+b[0])/2,(a[1]+b[1])/2,z,atan2(b[1]-a[1],b[0]-a[0]))
    w, h, n = 1.05, hoch, 5
    q.block(0,0,h,L+1.2,w,.1,'8f9ba4')
    q.block(0,0,h+.06,L+1.2,w*.8,.03,'Asphalt')
    for s in (-1,1):
        q.block(0,s*w/2,h+.14,L+1.2,.03,.03,'c3ccd2')
        q.block(0,s*w/2,h-.03,L+1.2,.05,.17,'b4bfc7')
    t = -L/2
    for i,share in enumerate((.17,.2,.26,.2,.17)):
        g = L*share
        u0, u1 = t+.2, t+g-.2
        t += g
        m, half, rise = (u0+u1)/2, (u1-u0)/2, h-.42
        arc = [(m+half*c/8,.3+rise*(1-(c/8)**2)) for c in range(-8,9)]
        for s in (-1,-.33,.33,1):
            v = s*(w/2-.07)
            for (x0,z0),(x1,z1) in zip(arc,arc[1:]):
                q.add([(x0,v-.035,z0-.07),(x1,v-.035,z1-.07),(x1,v-.035,z1+.07),(x0,v-.035,z0+.07),
                       (x0,v+.035,z0-.07),(x1,v+.035,z1-.07),(x1,v+.035,z1+.07),(x0,v+.035,z0+.07)],
                      [(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,0,4,5)],'aeb9c1')
            if abs(s) == 1:
                for x,y in arc[1:-1]:
                    if h-.1-y > .1:
                        q.block(x,v,(y+h-.06)/2,.035,.035,h-.06-y,'b4bfc7')
        if i < n-1:
            q.block(t,0,.5,.34,w*1.24,1.5,'Mainsandstein')
            q.block(t,0,1.28,.44,w*1.34,.1,'Domstein hell')
            for s in (-1,1):
                lathe(q,t,s*w*.62,[(-.2,.18),(.9,.18),(1.08,.02)],'Mainsandstein',8,pi/8)
                q.block(t,s*w*.55,(1.3+h+.2)/2,.26,.16,h-1.1,'Mainsandstein')
    for s in (-1,1):
        q.block(s*(L/2+.35),0,h/2-.3,.6,w*1.1,h+.5,'Mainsandstein')
        for e in (-1,1):
            q.block(s*(L/2+.1),e*w*.62,h+.12,.26,.26,.5,'Mainsandstein')
            lathe(q,s*(L/2+.1),e*w*.62,[(h+.37,.22),(h+.52,.02)],S,4,pi/4)
    # The ramp that brings the road down to Kastel
    u0, u1, g = L/2+.62, L/2+4.2, .42
    q.add([(u0,-w*.5,h+.05),(u1,-w*.5,g),(u1,w*.5,g),(u0,w*.5,h+.05),(u0,-w*.5,-.1),(u1,-w*.5,-.1),(u1,w*.5,-.1),(u0,w*.5,-.1)],
          [(4,5,1,0),(5,6,2,1),(6,7,3,2)],'Mainsandstein')
    q.face([(u0,-w*.5,h+.05),(u1,-w*.5,g),(u1,w*.5,g),(u0,w*.5,h+.05)],'Asphalt')
    for i in range(4):
        x = u0+.5+.72*i
        t = h+(g-h)*(x+.3-u0)/(u1-u0)-.2
        arch(q,x,-w*.5-.012,-.05,.46,t,.23,'reveal',6)
        archivolt(q,x,-w*.5-.03,t-.28,.23,.23,.06,.03,'Domstein hell',6)
    for i in range(14):
        u = ((i+.5)/14-.5)*L
        for s in (-1,1):
            q.vertical(u,s*w*.47,h+.1,h+.52,.014,'Eisen',n=4)
            q.block(u,s*w*.42,h+.53,.07,.07,.05,'Leuchte')
    for i in range(12):
        u = ((i+.5)/12-.5)*L
        q.block(u,(-1)**i*.22,h+.13,.26,.13,.1,('d8dcdf','8d3b34','2f3b4a','c9a24a')[i%4])


p = city_parts()
bruecke(p,*BRUECKE,WASSER,1.9)
bd.put(p,'Theodor-Heuss-Brücke',0,0,0,haze=.07)


def reduit(q):
    """The Reduit of Kastel, a long fort of yellow sandstone right at the head of the bridge."""
    q.block(0,0,.42,4.6,.9,.84,'Sandstein')
    dach(q,-2.35,2.35,-.5,.5,.84,.3,'Schiefer')
    for s in (-1,1):
        q.block(s*2.1,0,.55,.9,1.1,1.1,'Sandstein')
        dach(q,s*2.1-.5,s*2.1+.5,-.6,.6,1.1,.3,'Schiefer',.2)
    for i in range(16):
        x = (i-7.5)*.29
        out = -.555 if abs(x) > 1.62 else -.455
        for z in (.12,.5):
            arch(q,x,out,z,.13,.24,.065,'cool' if (i+int(z*10))%3 else 'honey',5)


def kahn(q, L, bunt):
    """A motor barge, deep in the water, with the wheelhouse aft. The bow points along u."""
    b = L*.055
    rumpf = [(-.5,-.7),(-.47,-1.),(.42,-1.),(.48,-.55),(.5,0.),(.48,.55),(.42,1.),(-.47,1.),(-.5,.7)]
    rings(q,[[(u*L*g,v*b*g,z) for u,v in rumpf] for z,g in ((-.06,.96),(.09,1.))],bunt)
    q.block(-.01*L,0,.11,.72*L,b*1.62,.06,'3b4148')
    if bunt == '2f3b46':
        for i in range(6):
            lathe(q,L*(-.31+.12*i),0,[(.13,.055*L),(.13+.03*L,.008)],'2a2c30',7)
    else:
        for i in range(9):
            for j in (-1,1):
                q.block(L*(-.33+.08*i),j*b*.4,.2,L*.074,b*.74,.14,('3f6a8f','a8463a','d9a33f','e6e1d6','6d7f5a')[(i*2+j*3)%5])
    q.block(-.43*L,0,.17,.09*L,b*1.5,.16,'e9e5da')
    q.block(-.42*L,0,.3,.05*L,b*1.1,.12,'e9e5da')
    q.block(-.42*L,0,.31,.052*L,b*1.12,.05,'cool')


def schiff(q, L):
    """A white excursion boat of the Rhine fleet with two decks."""
    b = L*.08
    rumpf = [(-.5,-.72),(-.46,-1.),(.22,-1.),(.4,-.62),(.5,0.),(.4,.62),(.22,1.),(-.46,1.),(-.5,.72)]
    rings(q,[[(u*L*g,v*b*g,z) for u,v in rumpf] for z,g in ((-.06,.96),(.045,.99))],'2f5478')
    rings(q,[[(u*L*g,v*b*g,z) for u,v in rumpf] for z,g in ((.045,.99),(.05*L,1.015))],'f3efe4')
    z = .05*L
    for j in range(2):
        l, u = L*(.74-.13*j), -L*(.05+.02*j)
        q.block(u,0,z+.02*L,l,b*(1.75-.1*j),.04*L,'f3efe4')
        for s in (-1,1):
            for i in range(14-2*j):
                a = u+((i+.5)/(14-2*j)-.5)*l*.96
                v = s*b*(.88-.05*j)
                e = [(a+c*.028*l,v,z+.02*L+t*.011*L) for c,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
                q.face([(x,y+s*.004,w) for x,y,w in (e if s < 0 else e[::-1])],'honey' if (i+j)%3 else 'cool')
        z += .042*L
        q.block(u,0,z,l*1.05,b*1.95,.006*L,'fbf8ef')
    q.block(.2*L,0,z+.018*L,.07*L,b*.9,.036*L,'f3efe4')
    q.block(.2*L,0,z+.022*L,.072*L,b*.92,.014*L,'cool')
    q.tube((-.14*L,0,z),(-.15*L,0,z+.06*L),.013*L,'2f5478',n=6)
    q.tube((.18*L,0,z+.03*L),(.18*L,0,z+.1*L),.008,'Eisen',n=4)


surface('Gischt','a8c4d2',.5)


def kielwasser(q, L):
    """Two flat bow waves and a broken line of foam astern."""
    for s in (-1,1):
        for e,z in (([(.5,.02),(.46,.045),(-.35,.21),(-.36,.195)],.03),([(-.5,.03),(-.52,.05),(-1.15,.085),(-1.12,.068)],.028)):
            v = [(u*L,s*w*L,z) for u,w in e]
            q.face(v if s > 0 else v[::-1],'Gischt')
    q.face([(-.95*L,-.01*L,.026),(-.5*L,-.02*L,.026),(-.5*L,.02*L,.026),(-.86*L,.012*L,.026)],'Gischt')


# River traffic keeps to the right-hand side: upstream on the far half, downstream on the near one.
p = city_parts()
for art,x,d,L,kurs in ((schiff,10.4,33.2,3.2,2.62),('2f3b46',1.4,39.8,3.,2.85),('7d3b33',17.6,30.2,4.6,-.42),('2f3b46',-12.6,38.2,4.,3.02),
                       (schiff,-19.4,37.6,3.4,-.1),('35524a',23.4,24.4,4.4,2.5),(schiff,24.6,34.8,3.6,-.5)):
    q = Riss(p,x,d,WASSER+.02,kurs)
    schiff(q,L) if art is schiff else kahn(q,L,art)
    kielwasser(q,L)
for x,L in ((7.6,2.9),(20.4,3.4)):
    # Hotel ships at the quay
    d = nah(x)+.45
    schiff(Riss(p,x,d,WASSER+.02,atan2(nah(x+1)-nah(x-1),2.)),L)
p.draw('Rheinschifffahrt',0,0,0)

kastel = bd.City('Kastel',77,near=39.,far=78.,top=HORIZONT+.0045,level=WASSER+.35,turn=.34,shrink=.5,cell=(5.2,4.2),storey=.24,pitch=.2,street=.3,haze=(.14,.36),paint=58.)
band('Bank',xs,fern,lambda x: fern(x)+5.6,lambda x,d: WASSER-.05+(kastel.base(d)-WASSER+.02)*stufe((d-fern(x))/.8),'Aue',14)
p = city_parts()
reduit(p)
bd.put(p,'Reduit',18.2,fern(18.2)+1.9,WASSER+.35,-.14,haze=.18)
kastel.reserve(18.2,fern(18.2)+1.9,5.4,1.6,-.14)
kastel.reserve(BRUECKE[1][0]+1.9,BRUECKE[1][1]+1.5,5.4,1.7,atan2(BRUECKE[1][1]-BRUECKE[0][1],BRUECKE[1][0]-BRUECKE[0][0]))
kastel.put(bd.church(2.6,1,wall='white',trim='sandstone',head='onion',cap='slate',roof='slate',pointed=False),6.4,46.,.5,name='St. Georg Kastel')
for x,d,h,r in ((-19.4,49.5,3.1,1.),(-17.6,50.6,2.5,0.),(-21.,51.5,2.7,0.)):
    kastel.put(bd.chimney(h,steam=1.1*r),x,d,.2,name=f'Zementwerk Amöneburg {-x:.0f}')
# Petersaue, the wooded island in the Rhine, and the trees on the bank of Kastel
INSEL = -13., 9.6


def aue(x):
    return fern(x)-2.1


for i in range(120):
    t = kastel.rng.uniform(-.97,.97)
    b = .6*(1-t*t)**.5
    x = INSEL[0]+INSEL[1]*t
    kastel.tree(x,aue(x)+kastel.rng.uniform(-b,b),kastel.rng.uniform(.3,.55),WASSER+.12)
for i in range(70):
    x = -30.+.88*i+kastel.rng.uniform(-.3,.3)
    if abs(x-BRUECKE[1][0]) > 1.2 and not 15.4 < x < 21.:
        kastel.tree(x,fern(x)+kastel.rng.uniform(.6,1.),kastel.rng.uniform(.24,.42),WASSER+.36)
kastel.fill(('old','quarter','villas','villas'),where=lambda x,d: d > fern(x)+1.3,fit=True,lamps=0,roofs=('8c5648','7a5a50','5d6673','6b727b','9a6450'),leafy=1.)
kastel.stats()
bd.plain('Maaraue',1244,near=77.,far=150.,level=kastel.base(77.)-.05,top=HORIZONT,haze=(.22,.4),paint=60.,shrink=.46,cell=(19.,9.),woods=.12,villages=.14,leafy=.34)
p = city_parts()
n = 28
umriss = [(INSEL[0]+INSEL[1]*cos(i*tau/n),aue(INSEL[0]+INSEL[1]*cos(i*tau/n))+.8*sin(i*tau/n)) for i in range(n)]
rings(p,[[(INSEL[0]+(x-INSEL[0])*g,aue(x)+(d-aue(x))*g,WASSER+z) for x,d in umriss] for g,z in ((1.,-.05),(.97,.1),(.8,.2))],'Aue')
p.draw('Shore',0,0,0)


group('16  •  Taunus')
bd.air(day='9db9dd',evening='b3a2c2')
hoch = bd.hills('Hochtaunus',[(-31,.35),(-12,.4),(-4,.5),(1,.65),(4.2,1.1),(6.6,1.75),(8.2,2.15),(9.2,2.12),(10.6,1.6),(11.8,1.42),(13.2,1.82),(14.4,1.72),(16.2,1.15),
    (19,.85),(24,.6),(31,.4)],d=205.,foot=HORIZONT-.001,haze=.5,seed=3)
bd.hills('Taunuskamm',[(-31,1.25),(-25,1.1),(-21,1.3),(-17.4,1.75),(-14.4,1.35),(-11,.95),(-8,1.25),(-5,1.),(-2,1.05),(1.2,1.4),(4,1.),(7,.7),(12,.55),(20,.4),(31,.25)],
         d=178.,foot=HORIZONT-.001,haze=.36,seed=5)
vorland = bd.hills('Vorland',[(-31,.75),(-24,.6),(-17,.5),(-10,.42),(-4,.5),(3,.32),(12,.38),(22,.3),(31,.3)],d=146.,foot=HORIZONT,haze=.22,seed=9,woods=('5d7448','a09a5c'),lights=60)
bd.put(bd.tv_tower(1.7,pod=.6,mast='c8503c'),'Fernmeldeturm Feldberg',*hoch.crest(8.8),.2,haze=.4,paint=True)
bd.put(bd.tower(.95,.22,wall='stone',head='tent',cap='zinc',storeys=4,clock=False),'Aussichtsturm Feldberg',*hoch.crest(8.),.3,haze=.4,paint=True)
bd.put(bd.church(1.7,2,wall='redbrick',trim='sandstone',head='needle',cap='slate',roof='slate'),'Marktkirche Wiesbaden',*vorland.crest(-10.4),.3,haze=.24,paint=True)


group('17  •  Zitadelle')
def hang(x, d):
    """The lawn of the terrace, with a low bank behind the parapet."""
    return TERRASSE+.35*stufe((rand(x)-d-3.4)/7.)+.05*sin(.9*x+.4*d)


xs = sorted({-44.+1.*i for i in range(89)} | {x for x,_ in RAND})
band('Continuous park',xs,lambda x: -86.,rand,hang,'Rasen',26)
p = city_parts()
for j,((a,b),(c,d)) in enumerate(zip(RAND,RAND[1:])):
    L = hypot(c-a,d-b)
    f = Riss(p,(a+c)/2,(b+d)/2,.014*(j%2),atan2(d-b,c-a))   # every second length a touch higher, so that no two tops share a plane
    f.block(0,.12,(TERRASSE+.3)/2,L+.3,.5,TERRASSE+.3,'Bruchstein')
    f.block(0,.12,TERRASSE+.34,L+.36,.62,.12,'Mainsandstein')
    if abs(a) < 30 or abs(c) < 30:
        for i in range(int(L/1.6)):
            # Embrasures for the guns of the fortress
            f.block(((i+.5)/int(L/1.6)-.5)*L,.12,TERRASSE+.46,.86,.5,.16,'Bruchstein')
p.draw('Zitadelle • Brustwehr',0,0,0)


def weg(points, w, m='Kies', lift=.04):
    """A gravel walk over the lawn."""
    way = []
    for a,b in zip(points,points[1:]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.8))
        way += [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    way.append(points[-1])
    vs = []
    for i,(x,d) in enumerate(way):
        a, b = way[max(0,i-1)], way[min(len(way)-1,i+1)]
        L = hypot(b[0]-a[0],b[1]-a[1])
        n = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
        for t in (1,.33,-.33,-1):
            u, v = x+t*n[0], d+t*n[1]
            vs.append(xyz(u,v,hang(u,v)+lift))
    mesh('Gravel',vs,[(4*i+j,4*i+j+1,4*i+j+5,4*i+j+4) for i in range(len(way)-1) for j in range(3)],m,True)


weg([(-34.,-48.4),(-20.4,-50.),(-13.6,-45.2),(-7.6,-52.4),(6.8,-53.2),(13.,-46.),(19.6,-51.),(34.,-48.6)],1.3)
weg([(-1.,-52.8),(-1.8,-60.),(-6.,-68.),(-8.,-84.)],1.5)
weg([(-1.6,-58.6),(3.6,-59.6),(12.,-57.4),(21.,-60.),(36.,-58.)],1.2)


def drususstein(p, x, d, k):
    """What is left of the Roman cenotaph for Drusus: a drum of rubble on a square base, without its facing."""
    q, r = Riss(p,x,d,hang(x,d)-.06,.2,k), Random(9)
    q.block(0,0,2.,13.,13.,4.,'Bruchstein')
    q.block(0,0,4.6,12.,12.,1.4,'Bruchstein')
    rows = [(4.6,6.),(6.,5.7),(7.4,5.9),(8.8,5.5),(10.2,5.8),(11.6,5.5),(13.,5.7),(14.4,5.3),(15.8,5.5),(17.2,5.),(18.4,4.5),(19.3,3.3),(19.9,1.6)]
    n = 30
    rings(q,[[((rr+k)*cos(i*tau/n),(rr+k)*sin(i*tau/n),z+(r.uniform(-.5,.5) if z > 15 else r.uniform(-.2,.2)))
              for i in range(n) for k in (r.uniform(-.3,.3),)] for z,rr in rows],'Drusus')
    arch(q,-1.,-6.54,0.,2.2,3.4,1.1,'reveal',6)
    q.block(3.4,-6.7,2.2,2.2,.2,1.4,'Kalkstein')


city_bond(surface('Drusus','a3907a',.86,texture=('6b5b49',(1.1,1.2,1.5),.05)),course=.1)
p = city_parts()
drususstein(p,-5.6,-56.8,.128)


def bank(p, x, d, a):
    q = Riss(p,x,d,hang(x,d),a,.66)
    q.block(0,0,.2,1.,.26,.04,'Holz')
    q.block(0,-.14,.36,1.,.04,.2,'Holz')
    for u in (-.4,.4):
        q.block(u,0,.09,.06,.24,.18,'Eisen')


for x,d,a in ((-10.4,-51.2,.55),(-2.6,-54.3,.05),(2.6,-54.7,.05),(9.6,-52.,-.7),(-16.6,-49.4,-.6),(17.,-51.4,.6)):
    bank(p,x,d,a+pi)
p.draw('Zitadelle • Drususstein und Bänke',0,0,0)


group('18  •  Straßenleben')
leben = Random(1816)


def schirm(p, x, y, z=.03, r=.4, h=.78, m='Tuch'):
    p.vertical(x,y,z,z+h,.018,'Eisen',n=4)
    lathe(p,x,y,[(z+h-.19,r),(z+h-.14,r),(z+h,.03)],m,8,pi/8,caps=False)


def terrasse(p, x, y, a, n, rows, m):
    """The tables of one café below its parasols."""
    q = Riss(p,x,y,0.,a)
    for i in range(n):
        for j in range(rows):
            u, v = (i-(n-1)/2)*.94, (j-(rows-1)/2)*.9
            if leben.random() < .85:
                schirm(q,u,v,m=m)
            for s in (-1,1):
                w = Riss(q,u+s*.24,v+.05*s,.03,leben.uniform(0,pi))
                w.vertical(0,0,0,.16,.02,'Eisen',n=4)
                w.vertical(0,0,.15,.17,.12,'Kalkstein',n=7)
                for e in (-1,1):
                    w.block(e*.23,0,.1,.11,.11,.02,'Holz')
                    w.block(e*.28,0,.17,.02,.11,.13,'Holz')


def stand(p, x, y, a, m):
    """A stall of the Mainz market below its canopy."""
    q = Riss(p,x,y,.03,a)
    q.block(0,0,.14,.8,.4,.28,'Holz')
    for i in range(5):
        q.block((i-2)*.155,0,.31,.13,.34,.07,leben.choice(('c8452f','e4a23a','6f9a3f','f1d9a0','8a3f5c','e06f3a')))
    for u in (-.38,.38):
        for v in (-.24,.24):
            q.block(u,v,.32,.025,.025,.64,'Holz')
    frieze(q,0,0,[(.58,.96,.68),(.63,.96,.68),(.82,.96,.02)],m)


def wagen(p, x, y, a, tone, z=None):
    """A parked car."""
    q = Riss(p,x,y,boden(x,y)+.03 if z is None else z,a)
    q.block(0,0,.13,.6,.25,.13,tone)
    rings(q,[[(u*s+.02,v*t,w) for u,v in ((-.2,-.115),(.17,-.115),(.17,.115),(-.2,.115))] for w,s,t in ((.195,1.05,1.),(.29,.76,.86))],'smoke')
    q.block(-.0,0,.293,.27,.19,.012,tone)
    for u in (-.19,.19):
        for s in (-1,1):
            q.tube((u,s*.09,.06),(u,s*.132,.06),.062,'Eisen',n=8)


p = city_parts()
terrasse(p,-2.,-11.9,.12,4,2,'Tuch')
terrasse(p,2.9,-11.2,.12,2,2,'a8443a')
for x,d in ((-3.,-10.2),(-1.7,-9.95),(2.,-9.3)):
    stand(p,x,d,.17,leben.choice(('b8402f','Tuch','3f6f52','c9862f')))
terrasse(p,-10.6,-5.6,.2,2,3,'Tuch')
terrasse(p,-10.4,-9.2,.1,2,2,'3f6b52')
terrasse(p,11.6,3.4,.1,5,1,'Tuch')
for i in range(4):
    for j in (0,1):
        stand(p,9.4+1.35*i,-.6-1.35*j,.05,leben.choice(('b8402f','Tuch','Tuch','3f6f52','c9862f')))
lack = ('d6d9da','2c333b','8d3b34','5f7384','c7c2b6','3e4a44','d6d9da','55585c')
for way,off,step in ((WEISSLILIEN,.62,1.15),(RHEINSTR,.72,1.3)):
    t = 0.
    for a,b in zip(way,way[1:]):
        L, w = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
        while t < L:
            for s in (-1,1):
                x, d = a[0]+(b[0]-a[0])*t/L-s*off*sin(w), a[1]+(b[1]-a[1])*t/L+s*off*cos(w)
                if leben.random() < .5 and d > rand(x)+1.4:
                    wagen(p,x,d,w+(0. if s < 0 else pi),leben.choice(lack))
            t += step
        t -= L
for t,s in ((.3,-1),(.52,1),(.8,-1)):
    # A few cars on the move in the Weißliliengasse
    x, d = -9.4-3.*t, -37.+19.*t
    wagen(p,x+.24*s,d,pi/2+.15+(0. if s > 0 else pi),leben.choice(lack))
p.draw('Straßenleben',0,0,0)


group('19  •  Kastanien und Platanen')
crowns = Batch([foliage('Laub '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','4d6650','647d5e','7f956f','95a881')])
twigs, wood = city_parts(), Random(1455)
linde, platane, kastanie, ferne = (0,1,2,3), (1,10,3,4), (0,9,1,10), (11,12,13,14)


def zweig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*(1-.8*u*u)**.5+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def baum(x, d, h, spread=1., shade=linde, sprigs=18, n=9, leaf=1., z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        zweig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def pflanzung():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


# St Stephen's hill, the garden of the cloister and the squares
for x,d,h in ((-10.2,-18.4,1.5),(-10.4,-15.4,1.6),(-1.6,-18.6,1.3),(-1.6,-15.4,1.4),(-6.6,-13.4,1.4),(-4.,-13.3,1.35),(-9.7,-20.8,1.4),(-2.1,-20.9,1.1),(-8.9,-23.6,1.7),(-8.4,-29.4,1.8)):
    baum(x,d,h,1.05,wood.choice((linde,kastanie)),22,10,.84,z=boden(x,d))
for u,v,h in ((-22.,-50.,1.5),(-6.,-49.,1.45),(-20.,-32.,1.5),(-3.,-33.,1.4)):
    baum(*am_dom(u,v),h,1.,kastanie)
for x,d,h in ((-3.9,-9.9,1.35),(-3.1,-12.6,1.2),(4.3,-9.6,1.35),(-5.8,-10.9,1.4),(-11.8,-4.4,1.5),(-11.6,-7.6,1.4),(-6.4,-7.4,1.25)):
    baum(x,d,h,1.05,linde,24,10,.82)
for x,d,h in ((8.9,-4.9,1.4),(11.3,-4.6,1.55),(13.6,-4.2,1.5),(13.9,-1.4,1.5),(14.,1.6,1.45),(10.6,-1.9,1.3)):
    baum(x,d,h,1.1,platane,24,10,.82)
pflanzung()
# Yards between the rows of houses
hof = Random(44)
for d in (-18.,-23.,-28.1,-33.4,-38.8,-43.4):
    for i in range(19):
        x = -27.+3.*i+hof.uniform(-.9,.9)
        if d < rand(x)+1.8 or not plots.fits(x,d+hof.uniform(-.2,.2),.5,.5):
            continue
        near = d < -36
        baum(x,d,hof.uniform(1.75,2.35),.9,hof.choice((linde,kastanie,platane)),30 if near else 24,12 if near else 10,.8,boden(x,d))
for d in (-13.,-8.,-3.,2.):
    for x in (-27.,-24.,-21.,-17.6,16.6,20.4,24.6,27.4):
        if plots.fits(x,d,.6,.6):
            baum(x,d,hof.uniform(1.5,2.),.95,hof.choice((linde,kastanie)),20,9,.88,boden(x,d))
pflanzung()
# Trees along the Weißliliengasse and in the ditch below the citadel
for i in range(9):
    d = -45.+4.7*i
    for s in (-1,1):
        x = next(a[0]+(b[0]-a[0])*(d-a[1])/(b[1]-a[1]) for a,b in zip(WEISSLILIEN,WEISSLILIEN[1:]) if a[1] <= d <= b[1])
        if (i+(s > 0))%2 == 0:
            baum(x+.92*s,d,wood.uniform(1.15,1.4),.8,linde,13,8,1.,boden(x,d))
for x in (-9.1,-8.4,-7.7,-7.,-4.7,-4.1,-3.4,-2.7):
    # Roses and box along the wall below St Stephen's
    zweig(xyz(x,-20.3,boden(x,-20.3)+.2),.24,.19,(0,9,1,2),10,.75)
for x,d,h in ((-9.,-19.5,1.),(-2.7,-19.7,.95)):
    baum(x,d,h,1.05,linde,18,9,.85,boden(x,d))
for x in (-27.,-24.2,-19.6,-5.2,-2.6,.4,3.4,17.6,20.8,26.4):
    d = rand(x)+1.
    baum(x+wood.uniform(-.4,.4),d+.3,wood.uniform(2.9,3.6),.9,wood.choice((linde,kastanie)),32,13,.76)
pflanzung()
# Old chestnuts on the terrace
for x,d,h in ((-16.4,-57.4,5.3),(-21.6,-53.8,4.8),(16.2,-58.,5.4),(20.8,-54.4,4.8),(-11.6,-64.,5.),(11.,-65.,5.2)):
    baum(x,d,h,1.1,kastanie,46,20,.62,hang(x,d))
for x,d,h in ((-17.4,-69.,5.),(-7.4,-73.4,5.),(1.2,-74.,4.6),(5.4,-73.,5.),(16.6,-69.6,5.2)):
    # Crowns that reach into the frame from below
    baum(x,d,h,1.15,wood.choice((linde,kastanie)),26,14,.8,hang(x,d))
pflanzung()
for i in range(30):
    x = wood.uniform(-22.,22.)
    d = rand(x)-wood.choice((.75,.8,9.6,11.))-wood.uniform(0.,.3)
    for _ in range(5):
        zweig(xyz(x+wood.uniform(-.4,.4),d+wood.uniform(-.15,.15),hang(x,d)+wood.uniform(.1,.24)),.27,.22,(0,9,1,2),10,.72)
pflanzung()


# Hedges and beds along the walks of the citadel
def beet(x, d, w, l, a, blooms):
    c, s = cos(a), sin(a)
    for _ in range(int(150*w*l)):
        u, v = wood.uniform(-w/2,w/2), wood.uniform(-l/2,l/2)
        if (2*u/w)**2+(2*v/l)**2 > 1:
            continue
        a_, b_ = x+c*u-s*v, d+s*u+c*v
        p, k = xyz(a_,b_,hang(a_,b_)+wood.uniform(.05,.13)), wood.uniform(.05,.085)
        q = wood.uniform(0,tau)
        out, side = xyz(cos(q),sin(q),0)*k, xyz(-sin(q),cos(q),0)*k
        beds.face([p-out,p-side+up*.03,p+out,p+side+up*.03],wood.choice(blooms if wood.random() < .62 else (0,1)))


beds = Batch([foliage('Beet '+h,h) for h in ('3b5e33','5d8040','c8452f','f0ead8','e8b23c','8c5a9c','e07f96')])
for x,d,w,l,a,blooms in ((.8,-56.8,2.2,1.,.05,(2,3)),(4.8,-56.6,2.2,1.,.02,(4,3)),(-3.2,-57.2,1.5,.9,.1,(2,4)),(9.6,-55.8,2.4,1.,-.1,(5,3)),(-10.4,-56.4,2.2,1.,.3,(6,3)),(14.,-53.,1.8,.9,.4,(2,4)),(2.4,-63.4,2.6,1.1,.04,(4,6)),(-7.4,-61.4,2.,1.,-.5,(3,2))):
    beet(x,d,w,l,a,blooms)
beds.flush('Terrace flowers • Zitadelle')
for (x0,d0),(x1,d1) in (((-13.,-47.4),(-8.4,-54.)),((13.6,-48.2),(19.4,-53.2)),((4.6,-61.2),(12.,-59.)),((-2.4,-62.8),(-5.,-66.6)),((-15.4,-48.4),(-20.,-52.2))):
    for i in range(int(hypot(x1-x0,d1-d0)/.3)):
        t = i*.3/hypot(x1-x0,d1-d0)
        x, d = x0+(x1-x0)*t, d0+(d1-d0)*t
        zweig(xyz(x,d,hang(x,d)+.15),.22,.18,(0,9,1,2),9,.8)
pflanzung()


group('20  •  Menschen und Licht')
r = Random(1962)
sommer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


def entlang(way, off, count, gruppen=(1,2,2,3)):
    """People at random places along a street, off to either side."""
    out = []
    for _ in range(count):
        a, b = r.choice(list(zip(way,way[1:])))
        t, s = r.random(), r.uniform(-off,off)
        x, d = a[0]+(b[0]-a[0])*t+s, a[1]+(b[1]-a[1])*t
        if d > rand(x)+1.6:
            out.append((x,d,boden(x,d)+.02,r.choice(gruppen)))
    return out


walks = entlang(AUGUSTINER,.5,46)+entlang(GREBEN,.4,16)
walks += [(x+e*.88,d,z,c) for x,d,z,c in entlang(WEISSLILIEN,0.,24) for e in (r.choice((-1,1)),)]
walks += [(r.uniform(-4.,4.4),r.uniform(-14.4,-8.9),.03,r.choice((1,2,2,3))) for _ in range(34)]
walks += [(r.uniform(-12.,-6.),r.uniform(-10.4,-3.2),.03,r.choice((1,2,2,3))) for _ in range(26)]
walks += [(r.uniform(8.6,14.),r.uniform(-5.6,2.6),.03,r.choice((1,2,2,3))) for _ in range(30)]
walks += [(r.uniform(-9.,-3.),r.uniform(-21.6,-20.9),.0,r.choice((1,2,2,3))) for _ in range(9)]
walks += [(r.uniform(-9.6,-7.6),r.uniform(-33.,-24.),.02,r.choice((1,2,2))) for _ in range(8)]
walks += [(8.95+.85*cos(a),2.1+.8*sin(a),.03,2) for a in (.4,2.6,3.9,5.)]
strollers('Mainzer',7,walks,sommer,.31)
besuch = [(x,rand(x)-r.uniform(.7,1.5),0.,r.choice((1,2,2,3))) for x in (-11.6,-9.8,-6.4,-4.6,-2.9,-.6,1.3,3.1,5.2,7.6,10.2,12.6,14.6,-14.8,-18.,17.6)]
besuch += [(x+r.uniform(-.4,.4),d+r.uniform(-.3,.3),0.,r.choice((1,2,2,3))) for x,d in ((-4.9,-56.),(-8.8,-54.2),(-3.,-59.2),(3.,-59.6),(8.4,-58.3),(-6.4,-52.4),(5.6,-53.2),(1.2,-57.),(4.4,-65.2),(-.2,-64.6),(-9.6,-62.6),(6.8,-62.6),(-3.6,-63.4))]
strollers('Besucher der Zitadelle',8,besuch,sommer,.36,ground=lambda x,d,z: hang(x,d)+.05)

glows = []
p = city_parts()


def leuchte(x, d, h=1.05, k=1.2, z=None):
    z = boden(x,d) if z is None else z
    p.vertical(x,d,z,z+h-.16,.024,'Eisen',.016,n=6)
    p.vertical(x,d,z,z+.1,.045,'Eisen',n=6)
    p.vertical(x,d,z+h-.16,z+h-.02,.05,'Leuchte',.075,n=6)
    p.vertical(x,d,z+h-.02,z+h+.05,.085,'Eisen',.02,n=6)
    if k:
        glows.append(((x,d,z+h-.1),k))


def reihe(way, step, off, k, h=1.05):
    """Lamps along a street, on alternating sides."""
    t, s = step*.5, 1
    for a,b in zip(way,way[1:]):
        L, w = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
        while t < L:
            x, d = a[0]+(b[0]-a[0])*t/L-s*off*sin(w), a[1]+(b[1]-a[1])*t/L+s*off*cos(w)
            if d > rand(x)+1.6:
                leuchte(x,d,h,k)
            t += step
            s = -s
        t -= L


reihe(AUGUSTINER,4.2,.62,1.3)
reihe(WEISSLILIEN,5.4,.84,1.5,1.25)
reihe(GREBEN,6.6,.5,1.1)
reihe(RHEINSTR,7.4,.95,1.4,1.25)
for x,d in ((-3.2,-11.6),(.6,-10.2),(3.6,-9.8),(-11.6,-10.2),(-8.4,-8.),(-7.2,-4.2),(-11.2,-2.9),(8.5,-1.4),(12.4,-2.8),(11.,1.),(14.2,3.2),(-2.,-13.7),(-9.6,-21.),(-7.4,-23.4),(-1.6,-23.6),(-4.4,-28.6),(1.,-29.2),(-6.,-34.),(-.6,-34.2),(-3.4,-39.4),(3.,-39.6),(9.8,-22.6),(10.6,-33.),(-15.8,-23.4),(-17.,-34.)):
    leuchte(x,d,1.,1.2)
for x in (-26.,-18.,-12.,8.2,14.,20.):
    leuchte(x,nah(x)-1.,1.,1.2)
for x,d in ((-9.6,-53.8),(-.6,-55.),(8.8,-55.4),(-4.6,-62.),(15.4,-50.6),(-17.4,-50.2),(5.6,-60.8),(-9.8,-59.)):
    leuchte(x,d,1.25,1.4,hang(x,d))
p.draw('Laternen',0,0,0)
for (x,d,z),k in glows:
    lamp('Laterne • Licht',xyz(x,d,z),40.*k,.1,'ffc47c')
# Floodlights on the cathedral, from the roofs of the cloister and the squares around it
for (u,v,z),(a,b,c),watts in (((-64.,-46.,3.),(-49.,-8.,17.),150.),((-40.,-52.,18.),(-28.,-24.,30.),80.),((-22.,-52.,20.),(-27.,-6.,48.),150.),((-52.,-30.,30.),(-32.,-6.,52.),110.),
                              ((-4.,-54.,18.),(2.,-9.,25.),120.),((20.,-54.,18.),(16.,-9.,25.),120.),((24.,-44.,18.),(37.,-6.,42.),150.),((62.,-44.,3.),(47.,-14.,28.),150.),
                              ((-20.,-20.,56.),(-27.5,-3.,70.),40.),((-12.,-88.,1.),(-12.,-64.,6.),40.)):
    lamp('Dom • Strahler',xyz(*am_dom(u,v),z*K),watts*.5,.5,'ffcf9c',xyz(*am_dom(a,b),c*K))
lamp('Drususstein • Strahler',xyz(-4.4,-58.6,TERRASSE+.35),14.,.3,'ffd6a0',xyz(-5.5,-57.,TERRASSE+1.6))
lamp('St. Stephan • Strahler',xyz(-7.1,-20.7,2.1),58.,.4,'ffe2bc',xyz(-7.8,-17.2,5.4))
