"""Ulm. From the southern bank of the Danube, looking north-north-west (336 degrees) on the Monday in July when the whole
town goes on the water.

The river flows to the right. From left to right stand the fishermen's quarter at the mouth of the Blau, the leaning
Butchers' Tower, the town hall, the glass pyramid of the library, the minster with its single spire, the Herd bridge and
the Goose Tower. The fortress of Wilhelmsburg lies on its hill behind the minster, then follow the university, the plateau
of the Swabian Alb and its wooded ridges.

Turned or moved for the picture: the minster by some 20 degrees, so that its west front and both choir towers show, the
town hall towards the viewer, and the Herd bridge, which really comes almost straight at him. The fishermen live nearer to
the tower than they do. The jousters and the candles on the water belong to other days of the same feast, the monastery
to a valley farther west. One metre is about 18 m at the minster, 5 m at the town wall and 2.5 to 4 m among the boats.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments, sunrise, sunset

kipp, ZIEL = radians(12.5), 4.2
aim_camera(xyz(0,-focus*cos(kipp),ZIEL+focus*sin(kipp)),12.5,480)
sc['orbit_target'] = tuple(xyz(0,2,3.2))

import backdrop as bd                       # reads the camera above
from city_kit import city_bond, city_parts
from civic import lathe, polygon, rings

lens, los = bd.Lens(), Random(1166)


# --- Lines and ground --------------------------------------------------------------------

def weich(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def dreh(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def glatt(points,n=4):
    """A smooth curve through the points, n steps for each of them."""
    out,p = [],[points[0],*points,points[-1]]
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        for t in (i/n for i in range(n)):
            out.append(tuple(.5*(2*w+(y-v)*t+(2*v-5*w+4*y-z)*t*t+(3*w-v-3*y+z)*t**3) for v,w,y,z in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


# The foot of the town wall, the edge of the near bank in its wide bay, and the little river Blau, upstream.
KAI = glatt([(-70,-19),(-48,-11.6),(-34,-7.4),(-24,-4.7),(-16,-2.7),(-8,-1),(0,.2),(8,1.3),(16,2.5),(24,4),(34,6.6),(48,11),(70,20)])
NAH = glatt([(-70,-18),(-40,-27),(-22,-34.4),(-16,-38),(-8,-42.4),(0,-44.4),(8,-42.8),(16,-38.6),(22,-34.8),(40,-26),(70,-14)])
BLAU,BREIT = glatt([(-9.1,-3.4),(-9.35,-.6),(-9.9,2.4),(-11.1,5.8),(-13.,9.2)]),.84
XA = -6.6                                   # the western end of the town wall
kai,nah = (lambda x,l=tuple(zip(*line)):np.interp(x,*l) for line in (KAI,NAH))


def blau(x,d):
    """Distance from the edge of the Blau, negative on the water."""
    best = np.full(np.shape(x),1e9)
    for (a,b),(p,q) in zip(BLAU,BLAU[1:]):
        u,v = p-a,q-b
        t = np.clip(((x-a)*u+(d-b)*v)/(u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(x-a-t*u,d-b-t*v))
    return best-BREIT


stadt = bd.City('Ulm',1166,near=13.,far=98.,top=.476,level=1.4,turn=.24,shrink=.36,cell=(5.8,4.8),storey=.37,pitch=.27,street=.38,
                haze=(.03,.4),paint=64.,start=5.)
plots = stadt.plots


def boden(x,d):
    """The ground behind the wall climbs to the minster square. The fishermen live just above the water."""
    tief,steig = .74-.32*weich((-6.2-x)/1.6),weich((d-float(kai(x))-.6)/10.)
    if -20. < x < -4. and d < 15.:
        rand_ = min(hypot(x-a-t*u,d-b-t*v) for a,b,u,v,t in ((a,b,p-a,q-b,min(1.,max(0.,((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2))))
                                                             for (a,b),(p,q) in zip(BLAU,BLAU[1:])))
        steig *= weich((rand_-BREIT-.3)/3.6)
    return stadt.base(d)-(1.4-tief)*(1-steig)


def wiese(x,d):
    """The near bank."""
    t = float(nah(x))-d
    return -.35+.55*weich(t/.9)+.22*weich((t-.9)/2.4)


stadt.ground = boden


def schnitte(line,profil):
    """Paths along a line. profil(x, d) lists (metres to the right, height), None for the ground itself."""
    rows = []
    for (x,d),(p,q),(u,v) in zip(line,[line[0],*line],[*line[1:],line[-1]]):
        l = hypot(u-p,v-q)
        rows.append([])
        for o,z in profil(x,d):
            X,D = x+o*(v-q)/l,d-o*(u-p)/l
            rows[-1].append((X,D,boden(X,D) if z is None else z))
    return [list(p) for p in zip(*rows)]


def streifen(name,paths,m,batch=None):
    """Faces between neighbouring paths, laid from the left of the line to its right. m is one material or one per strip."""
    b = batch or city_parts()
    for k,(p,q) in enumerate(zip(paths,paths[1:])):
        mat = m[k%len(m)] if isinstance(m,(tuple,list)) else m
        for i in range(len(p)-1):
            b.face([p[i],q[i],q[i+1],p[i+1]],mat)
    return None if batch else b.draw(name,0,0,0)


def gelaende(name,xs,ds,z,wo,mat,ganz=False):
    """A grid of ground or water, kept where wo(x, d) holds at a corner of the cell, or at all four with ganz."""
    X,D = np.meshgrid(xs,ds,indexing='ij')
    keep = wo(X,D)
    ecken = np.stack((keep[:-1,:-1],keep[1:,:-1],keep[:-1,1:],keep[1:,1:]))
    n = len(ds)
    i,j = np.nonzero(ecken.all(0) if ganz else ecken.any(0))
    used,quads = np.unique(np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1),return_inverse=True)
    X,D = X.ravel()[used],D.ravel()[used]
    return mesh(name,[xyz(x,d,z(x,d)) for x,d in zip(X.tolist(),D.tolist())],quads.reshape(-1,4).tolist(),mat,True),X,D


# --- Materials ---------------------------------------------------------------------------

for name,tones in {'Pflaster': 'a89c8c 877b6d', 'Platten': 'c4b8a2 a4967e', 'Kies': 'd8c8a4 b8a47e', 'Rasen': '7fa04b 547533', 'Uferstein': 'aea591 877d6a',
                   'Mauerstein': 'c9bb9d a4946f', 'Sockel': 'a89c88 82776a', 'Gesims': 'efe4cf d2c2a4', 'Putz weiß': 'f4eee0 dbcfb9', 'Putz creme': 'f0dfb8 d4bd8e',
                   'Putz gelb': 'e8bb62 c4934a', 'Putz rosa': 'dfa08a bb7a66', 'Putz grün': 'bfc9a4 98a57e', 'Putz ocker': 'd6a66a b08048',
                   'Putz blau': 'b2c2cc 8b9fac', 'Eiche': '4d3629 2f211a', 'Eiche braun': '70482f 4a2d1f', 'Eiche rot': '7f3a2a 55251c', 'Eiche grau': '6d655c 4b4641',
                   'Holz': 'a5763f 6f4a27', 'Holz hell': 'c99c60 966c3b', 'Holz dunkel': '6b472e 442c1d', 'Holz grau': 'a89a84 7d705e',
                   'Schiefer': '5c5a5e 3c3a3f', 'Kupfer': '7fb39c 4f8672', 'Kalkfels': 'd8d0bd a89e8a'}.items():
    tone,shade = tones.split()
    surface(name,tone,.78,texture=(shade,(3.1,3.3,3.9),.01))
ZIEGEL = [f'Ziegel {i}' for i in range(6)]
for name,(tone,shade) in zip(ZIEGEL,(('a5503a','74352a'),('b76246','84422f'),('8c4434','5e2c24'),('ab6a4e','7b4837'),('98503a','693428'),('c07150','8d4f38'))):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.6,2.6),.014)),course=.055)
for name,tone,shade in (('Mauerziegel','99644e','704535'),('Mauerziegel dunkel','85533f','5f3a2b'),('Turmziegel','a5674e','7c4838')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.6),.012)),course=.062)
for name in ('Mauerstein','Uferstein','Sockel'):
    city_bond(material(name),True,course=.13)
# The minster is modelled in full metres, so its grain is coarser.
for name,tone,shade in (('Münsterstein','bdb29a','90856f'),('Münsterstein hell','d3c9b2','a89d86'),('Münsterziegel','b09a80','84705a'),('Maßwerk','dcd3be','b3a994')):
    city_bond(surface(name,tone,.76,texture=(shade,(.16,.17,.11),.12)),True,course=1.2)
city_bond(surface('Münsterdach','6d5a4e',.74,texture=('493c35',(.26,.26,.26),.1)),course=.8)
for name,tone,rough in (('Öffnung','35302c',.9),('Rahmen','f1e8d8',.6),('Schaum','f2f8f1',.5),('Schaum leicht','c8e0cc',.5),('Schaum fein','9cc4a4',.5),
                        ('Lack weiß','f6f3ea',.4),('Lack schwarz','232527',.45),('Lack rot','c8281f',.4),('Lack blau','2c69ab',.4),('Lack gelb','f0bb32',.4),
                        ('Lack orange','ee7428',.4),('Lack grün','3f8f56',.4),('Lack grau','aab0b2',.45),('Stroh','dcb75f',.85),('Stadthausweiß','f4f3ef',.6),
                        ('Glasur grün','3f7a55',.24),('Glasur gelb','d9a63c',.24),('Glasur rot','a23c2b',.24),('Glasur braun','5b3426',.24)):
    surface(name,tone,rough)
surface('Eisen','32343a',.45,.5)
surface('Gold','dca43e',.35,.8)
surface('Messing','e8b64a',.3,.75)
surface('Stahl','a9b4b8',.35,.6)
surface('Rinde','6f5b4b',.85,texture=('493a2f',(5.,5.,2.),.01))
for name,tone in (('Margerite','f6f2e4'),('Butterblume','efc83a'),('Klee','c9799c'),('Mohn','dc4526')):
    foliage(name,tone)
for i,tone in enumerate(('2f4a20','47692b','628337','7f9c45','9fb253','c0c269','a9b98a')):
    foliage(f'Blatt {i}',tone)
scheiben = 'cool','smoke','honey','cool','curtain','cool','amber','smoke'
wache = dict(night=1.,dusk=.85,evening=.16,dawn=.4,day=.01)     # floodlights and lanterns


def leuchtend(name,tone,scheibe,rough=.3,**kraft):
    """Glass or a flame that glows by itself, with a strength for each time of day."""
    bs = surface(name,scheibe,rough,.1).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',kraft[phase],frame)


leuchtend('Kirchenfenster','ffb566','474b5c',night=.9,dusk=.6,dawn=.15,day=.01,evening=.06)
leuchtend('Schallladen','ffb566','4b4640',night=.12,dusk=.08,dawn=.03,day=.01,evening=.01)
leuchtend('Bibliothek','ffe2ae','8fb4c4',.16,night=.8,dusk=.6,dawn=.12,day=.02,evening=.08)
leuchtend('Leuchte','ffdc9c','ffe9bd',night=5.6,dusk=5.4,dawn=3.,day=.35,evening=3.)
leuchtend('Licht','ffc069','f3e6cc',.6,night=5.,dusk=4.,dawn=.6,day=.02,evening=.5)


# --- Walls and houses --------------------------------------------------------------------

class Lage(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from it, w up."""
    def __init__(self,into,x=0.,d=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.at,self.k = into,(x,d,z),k
        self.winkel = turn+(into.winkel if isinstance(into,Lage) else 0.)
        self.c,self.s = cos(turn)*k,sin(turn)*k

    def punkt(self,u,v,w=0.):
        x,d,z = self.at
        p = x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Lage) else p

    def add(self,vs,fs,m):
        x,d,z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def seiten(q,w,l,grenze=-.12):
    """The numbers of the walls of a house that show now or on the last tab."""
    blick = q.punkt(0.,0.)[0]/focus
    return [k for k in range(4) if cos(q.winkel+k*pi/2)-blick*sin(q.winkel+k*pi/2) > grenze]


class Wand:
    """A wall seen from outside. u runs along it, z up and out towards the viewer."""
    def __init__(self,b,x=0.,y=0.,a=0.,out=0.):
        self.b,self.c,self.s = b,cos(a),sin(a)
        self.x,self.y = x+out*self.s,y-out*self.c

    def at(self,u,z,out=0.):
        return self.x+u*self.c+out*self.s,self.y+u*self.s-out*self.c,z

    def flat(self,outline,out,m):
        self.b.add([self.at(u,z,out) for u,z in outline],[tuple(range(len(outline)))],m)

    def raised(self,outline,out,m,back=0.):
        n = len(outline)
        self.b.add([self.at(u,z,o) for o in (back,out) for u,z in outline],
                   [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

    def bar(self,u,z,w,h,out,m,back=0.):
        self.raised([(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)],out,m,back)

    def ring(self,outer,inner,out,m,back=0.):
        """Moulding between two open paths with the same number of points."""
        n = len(outer)
        vs = [self.at(u,z,o) for o in (back,out) for path in (outer,inner) for u,z in path]
        self.b.add(vs,[q for i in range(n-1) for q in ((i+2*n,i+2*n+1,i+3*n+1,i+3*n),
                   (i,i+1,i+2*n+1,i+2*n),(i+n+1,i+n,i+3*n,i+3*n+1))],m)


def spitz(u,z,w,h,rise=None,n=4):
    """Pointed opening, counterclockwise from the lower left."""
    r = w/2
    rise = rise or min(.92*w,.55*h)
    k = (r*r+rise*rise)/w
    t = atan2(rise,k-r)
    side = [(u+r-k+k*cos(t*i/n),z+h-rise+k*sin(t*i/n)) for i in range(n+1)]
    return [(u-r,z),(u+r,z)]+side+[(2*u-p,q) for p,q in side[-2::-1]]


def rund(u,z,w,h,n=6):
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def kreis(u,z,r,n=16):
    return [(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n+1)]


def feld(f,u0,u1,z0,z1,y,m):
    """An upright rectangle in the plane v = y, seen from the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def balken(f,a,b,w,y,m):
    """A flat timber of width w from a to b, both (u, z), in the plane v = y."""
    (u,z),(s,t) = a,b
    L = hypot(s-u,t-z)
    i,j = -(t-z)/L*w/2,(s-u)/L*w/2
    f.face([(u-i,y,z-j),(s-i,y,t-j),(s+i,y,t+j),(u+i,y,z+j)],m)


def fenster(f,u,y,z,w,h,rahmen='Gesims',fein=True,glas=None):
    """A window in the wall v = y, with sash bars where they can be seen."""
    feld(f,u-w/2-.028,u+w/2+.028,z-.03,z+h+.028,y-.011,rahmen)
    feld(f,u-w/2,u+w/2,z,z+h,y-.02,glas or los.choice(scheiben))
    if fein:
        feld(f,u+.04*w-.01,u+.04*w+.01,z,z+h,y-.027,rahmen)
        feld(f,u-w/2,u+w/2,z+.6*h-.01,z+.6*h+.01,y-.0275,rahmen)


def kasten(f,u,y,z,w):
    """A window box full of geraniums."""
    f.block(u,y-.06,z-.05,w,.09,.07,'Eiche braun')
    n = max(3,round(w/.07))
    for i in range(n):
        c = u+((i+.5)/n-.5)*w
        f.block(c,y-.065+.02*(i%2),z+.015+.014*(i%3),.06,.06,.06,los.choice(('d8303c','e2485a','d8303c','f0c8d2','5d8a45')))


def fachwerk(f,L,y,z,s,n,holz,muster,fein,laden=None):
    """One storey of timber framing on the wall v = y: sill, rail, plate, posts and braces or crosses below the windows."""
    t = L/n
    for lo,hi in ((0.,.085),(.34*s,.34*s+.045),(s-.055,s)):
        feld(f,-L/2,L/2,z+lo,z+hi,y-.012,holz)
    for i in range(n+1):
        u = min(L/2-.03,max(-L/2+.03,-L/2+i*t))
        feld(f,u-.03,u+.03,z,z+s,y-.0155,holz)
    for i in range(n):
        u,w = -L/2+(i+.5)*t,min(.36,.56*t)
        fenster(f,u,y,z+.46*s,w,.4*s,fein=fein)
        if laden:
            for c in (-1,1):
                feld(f,u+c*.72*w-.13*w,u+c*.72*w+.13*w,z+.45*s,z+.87*s,y-.03,laden)
        lo,hi,e = z+.085,z+.34*s,t/2-.03
        if muster == 1 and i%2 == 0:
            balken(f,(u-e,lo),(u+e,hi),.042,y-.013,holz)
            balken(f,(u-e,hi),(u+e,lo),.042,y-.0143,holz)
        elif muster == 2:
            for c in (-1,1):
                balken(f,(u+c*e,hi),(u+c*.2*e,lo),.046,y-.013,holz)
        elif i in (0,n-1):
            c = -1 if i == 0 else 1
            balken(f,(u+c*e,z+s-.06),(u+c*(e-.3*t),z+.36*s),.046,y-.0138,holz)
        feld(f,u-.016,u+.016,lo,hi,y-.0148,holz)


def lehnt(f,L,h,rise,holz,wand,s,fein=True):
    """A framed gable whose loft floors lean out one over the other. Returns how far the last one stands proud."""
    j,z,vor = 0,0.,0.
    L,rise = L-.07,rise-.05                 # a little inside the roof
    while z < .86*rise:
        o = min(rise,z+s)
        a,b = L/2*(1-z/rise),L/2*(1-o/rise)
        vor = .015+.05*j
        polygon(f,[(-a,h+z),(a,h+z),(b,h+o),(-b,h+o)] if b > .04 else [(-a,h+z),(a,h+z),(0,h+rise)],-vor,vor+.03,wand)
        y = -vor
        feld(f,-a,a,h+z,h+z+.085,y-.012,holz)
        if b > .2:
            feld(f,-b,b,h+o-.05,h+o,y-.012,holz)
        n = max(1,round(2*b/.5))
        if b > .16:
            t = 2*b/n
            for i in range(n+1):
                u = min(b-.025,max(-b+.025,-b+i*t))
                feld(f,u-.026,u+.026,h+z,h+o,y-.0155,holz)
            for i in range(n):
                u = -b+(i+.5)*t
                fenster(f,u,y,h+z+.42*(o-z),min(.3,.6*t),.4*(o-z),fein=fein)
                feld(f,u-t/2,u+t/2,h+z+.33*(o-z),h+z+.33*(o-z)+.035,y-.0135,holz)
        for c in (-1,1):
            balken(f,(c*(a-.03),h+z),(c*max(.0,b-.03),h+o),.06,y-.0145,holz)
        z,j = o,j+1
    return vor


def dach(q,w,l,h,rise,m,wand=None,rand='Gesims',*,über=.1,ort=.07,walm=0.,dick=.06):
    """A roof over w x l with its wall plate at h and its ridge along u. walm is the share of the gable that is hipped."""
    a,b,k = w/2,l/2,2*rise/l
    A,B,e,first = a+ort,b+über,h-k*über,h+rise
    g,z = min(walm*b,A-.03),h+(1-walm)*rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,-s*walm*b,z),(s*(A-g),0,first),(-s*(A-g),0,first),(-s*A,-s*walm*b,z)] if walm else
               [(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,first),(-s*A,0,first)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],rand)
        if wand:
            q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,s*walm*b,z),(s*a,-s*walm*b,z)] if walm else [(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,first)],wand)
        if walm:
            q.face([(s*A,-s*walm*b,z),(s*A,s*walm*b,z),(s*(A-g),0,first)],m)
            q.face([(s*A,-s*walm*b,z-dick),(s*A,s*walm*b,z-dick),(s*A,s*walm*b,z),(s*A,-s*walm*b,z)],rand)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,-t*s*walm*b,z-dick),(s*A,-t*s*walm*b,z),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],rand)
    if not walm:
        q.block(0,0,first+.005,2*A,.09,.05,m)


def dachhaus(q,u,v,z,w,f,k,m,wand):
    """A dormer whose front foot stands at (u, v, z) on a slope of pitch k that climbs along v."""
    back,crest = v+f/k,f+.55*w
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u-w/2,v,z+f)],wand)
    feld(q,u-.33*w,u+.33*w,z+.14*f,z+.88*f,v-.012,los.choice(scheiben))
    feld(q,u+.03*w-.01,u+.03*w+.01,z+.14*f,z+.88*f,v-.019,'Gesims')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    e = w/2+.05
    q.face([(u-w/2,v,z+f),(u+w/2,v,z+f),(u,v,z+crest-.02)],wand)
    o,ridge = z+f-.05,v+crest/k
    q.face([(u+e,v-.07,o),(u+e,back,o),(u,ridge,z+crest),(u,v-.07,z+crest)],m)
    q.face([(u,v-.07,z+crest),(u,ridge,z+crest),(u-e,back,o),(u-e,v-.07,o)],m)


def haus(p,x,d,z,turn,w,l,stock,*,k=.66,s=.64,holz=None,wand='Putz creme',ziegel='Ziegel 0',first=None,front=False,walm=0.,gauben=0,
         muster=0,blumen=0.,fein=True,kamine=1,laden=None,keller=.6):
    """A town house of w x l. holz names the timber of a framed one, front turns its gable to the river."""
    q = Lage(p,x,d,z,turn,k)
    w,l = w/k,l/k
    über = .055 if holz else 0.
    top,trimm = stock*s,holz or 'Gesims'
    tief = [l+2*über*j for j in range(stock)]
    q.block(0,0,-keller/2+.02,w-.03,l-.03,keller+.04,'Sockel')
    for j,L in enumerate(tief):
        q.block(0,0,(j+.5)*s,w,L,s,wand)
    breite,länge = (tief[-1],w) if front else (w,tief[-1])      # along the ridge and across it
    first = first or .62*länge
    ort = .08
    for t in seiten(q,w,l):
        quer = t%2 == 0
        g = Lage(q,0,0,0,t*pi/2)
        for j,L in enumerate(tief):
            span,y = (w,-L/2) if quer else (L,-w/2)
            n = max(2,round(span/(.62 if quer else .8)))
            if holz and j:
                fachwerk(g,span,y,j*s,s,n,holz,muster,fein,laden if quer else None)
                if quer:                                         # the heads of the joists below the overhang
                    for i in range(2*n+1):
                        u = min(span/2-.035,max(-span/2+.035,-span/2+i*span/(2*n)))
                        g.block(u,y+.03,j*s-.045,.06,.08,.085,holz)
            else:
                for i in range(n):
                    u,b = (i+.5)*span/n-span/2,min(.32,.46*span/n)
                    fenster(g,u,y,(j+.24)*s,b,.54*s,fein=fein)
                    if laden and quer and j:
                        for c in (-1,1):
                            feld(g,u+c*.78*b-.16*b,u+c*.78*b+.16*b,(j+.23)*s,(j+.79)*s,y-.024,laden)
                if j:
                    g.block(0,y-.015,j*s,span+.03,.04,.045,'Gesims')
            if quer and j:
                for i in range(n):
                    if los.random() < blumen:
                        kasten(g,(i+.5)*span/n-span/2,y,(j+(.42 if holz else .2))*s,min(.4,.6*span/n))
        if quer == front:
            f = Lage(g,0,-(tief[-1] if quer else w)/2)
            if holz and not walm:
                ort = max(ort,.09+lehnt(f,länge,top,first,holz,wand,.92*s,fein))
            else:
                for u,t_,b in ((-.17*länge,.1,.24),(.17*länge,.1,.24),(0,.5,.2)) if länge > 1.7 else ((0,.14,.26),):
                    b = min(b,.92-walm-t_) if walm else b         # below the hip
                    if b > .1:
                        fenster(f,u,0,top+t_*first,min(.3,.12*länge),b*first,fein=fein)
    r = Lage(q,0,0,0,pi/2) if front else q
    dach(r,breite,länge,top,first,ziegel,wand,trimm,ort=ort,walm=walm)
    steil = 2*first/länge
    if not front:
        for i in range(gauben):
            u,v = ((i+.5)/gauben-.5)*.88*w,-länge/2+.12*länge
            dachhaus(q,u,v,top+steil*(v+länge/2),min(.36,.5*w/gauben),.3*s+.08,steil,ziegel,wand)
    for i in range(kamine):
        u,v = (.3 if i else -.28)*breite*los.uniform(.7,1.05),los.choice((-1,1))*los.uniform(.06,.16)*länge
        c = top+first+los.uniform(.1,.24)
        r.block(u,v,(top+.3*first+c)/2,.2,.27,c-top-.3*first,'Mauerziegel')
        r.block(u,v,c,.26,.33,.05,'Sockel')
    return q


# --- River and quays ---------------------------------------------------------------------

group('10  •  Donau')


def donau():
    """Green water, with paler threads along the current and the glitter of a low sun."""
    welle = lambda x,d:.008*sin(1.3*x+1.9*d+.7*sin(.8*x+.9*d))+.005*sin(2.3*x+4.4*d+.7*cos(1.9*d))
    ob,X,D = gelaende('Inlet',np.arange(-31.,33.,.42),np.arange(-45.6,11.,.4),welle,
                      lambda x,d:((d > nah(x)-.8)&(d < kai(x)+.3))|(blau(x,d) < .2),'Fjord')
    unten,oben = np.maximum(0.,D-nah(X)),np.maximum(0.,kai(X)-D)
    quer = unten/np.maximum(unten+oben,.01)
    quer = quer+.016*np.sin(.5*X+5.*quer)*np.sin(pi*quer)
    seicht = np.exp(-np.minimum(unten,oben)/.7)
    glanz = lambda at:np.exp(-((X*lens.scale(D)-at)/(1.2-.02*D))**2)*np.interp(D,(-44.,-26.,-6.),(.2,.7,1.))
    data = ob.data.attributes
    data.new('Strom','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack((.2*X,23.*quer,0.*X),1).astype(np.float32).ravel())
    for label,v in (('Seicht',seicht),('Abend',glanz(sunset)),('Morgen',glanz(sunrise))):
        data.new(label,'FLOAT','POINT').data.foreach_set('value',v.astype(np.float32))
    g = bd._Graph(material('Fjord'))
    zahl = lambda label:g.node('Attribute',attribute_name=label).outputs['Fac']
    lauf = g.node('Attribute',attribute_name='Strom').outputs['Vector']
    def faden(scale,detail,shift,low,high):
        at = g.node('VectorMath',lauf,(shift,shift,shift),operation='ADD').outputs[0]
        return g.node('MapRange',g.node('TexNoise',at,None,scale,detail,.62).outputs[0],low,high,0.,1.).outputs[0]
    ton = g.blend(faden(.62,4.,0.,.32,.68),color('2f6d4e'),color('6da878'))
    ton = g.blend(g.math('MULTIPLY',faden(2.1,4.,7.,.52,.72),.42),ton,color('bfdcc0'))
    ton = g.blend(g.math('MULTIPLY',zahl('Seicht'),.5),ton,color('a3b48a'))
    g.set(g.bs.inputs['Base Color'],ton)
    g.bs.inputs['Metallic'].default_value = 0.
    g.bs.inputs['Roughness'].default_value = .18
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    sonne = g.node('MixRGB',None,zahl('Abend'),zahl('Morgen'))
    for frame,phase in moments:
        key(sonne.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(g.bs.inputs['Emission Color'],'default_value',color('ffcb8f',dict(dawn=.45,evening=.7,dusk=.12).get(phase,0.)),frame)
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',sonne.outputs[0],faden(1.7,2.4,3.,.5,.7)))


donau()

group('11  •  Ufer')
abstand = lambda line,o:[p[:2] for p in schnitte(line,lambda x,d:((o,0.),))[0]]
land = lambda p:p[1] > float(kai(p[0]))+.12
WESTKAI = [(x,float(kai(x))) for x in np.linspace(-49.,-10.4,70).tolist()]+[p for p in abstand(BLAU,-BREIT) if land(p)]
OSTKAI = [p for p in abstand(BLAU,BREIT)[::-1] if land(p)]+[(x,float(kai(x))) for x in np.linspace(-8.36,XA+.1,5).tolist()]
for line in (WESTKAI,OSTKAI):
    rows = schnitte(line,lambda x,d:((-.8,None),(-.14,None),(-.14,boden(x,d)+.04),(.03,boden(x,d)+.04),(.03,boden(x,d)-.03),(0.,boden(x,d)-.03),(0.,-.5)))
    streifen('Road bed',rows[:2],'Pflaster')
    streifen('Quay coping',rows[1:],'Uferstein')
PROMENADE,GANG,KRONE = .2,1.4,1.6          # the walk at the foot of the wall, the walk on top of it and its parapet
MAUER = [(x,float(kai(x))) for x in np.arange(XA,49.,.5).tolist()]
rows = schnitte(MAUER,lambda x,d:((-.02,PROMENADE),(.62,PROMENADE),(.62,PROMENADE+.02),(.76,PROMENADE+.02),(.76,-.5)))
streifen('Gravel',rows[:2],'Kies')
streifen('Quay coping',rows[1:],'Uferstein')
gelaende('Road bed',np.arange(-40.,50.,.5),np.arange(-9.,16.,.5),lambda x,d:boden(x,d)-.05,
         lambda x,d:(d > kai(x)+np.where(x > XA-.4,.45,.12))&(blau(x,d) > .12),'Pflaster',True)

# The near bank: lawn, a path and lawn again.
rows = schnitte(NAH,lambda x,d:[(t,wiese(x,d-t)) for t in (0.,.3,.6,.9,1.4,2.1,2.9,3.6,4.6,5.8,7.4,9.6,12.4,16.,20.,25.,31.)])
streifen('Bank',rows[:8],'Rasen')
streifen('Gravel',rows[7:9],'Kies')
streifen('Bank',rows[8:],'Rasen')


# --- Trees, people and lamps -------------------------------------------------------------

laub,staemme,laternen = {},city_parts(),city_parts()
GRUEN = dict(linde=(0,1,2,3),obst=(1,2,3,3),kastanie=(0,1,1,2),pappel=(1,2,3,4),weide=(2,3,4,4),silber=(1,2,6,4))
KLEIDER = 'c8503c','f0e6d2','3f6d8f','d9a23c','6f8f5a','8d6b94','2f3a4a','e3a08c','e8c14a','4fa3a5','d9607e'
KOSTÜM = 'e0412f','f2c230','2b78c2','35a56b','e2559a','f0762a','7c4fa0','f5f3ec','2fb5c9'
HOSEN = '293445','443b3a','4a595f','c9b79a'
HAUT = 'ebad87','d99a72','c1845a','a36643'
HAAR = '49342a','322a23','c9a279','8a6a4c'


def mass(d):
    """Height of a grown-up. The boats and the near bank are drawn larger than the town."""
    return .36+.36*weich((-d-1.)/34.)


def bueschel(c,p,w,r,tones,n,size=.1):
    """A dark heart of foliage under a skin of loose leaves."""
    rows = []
    for i,(z,k) in enumerate(((-.7,.38),(-.22,.74),(.36,.7),(.74,.32))):
        ring = [2*pi*(j+.31*i)/6 for j in range(6)]
        rows.append([p+Vector((cos(t)*(q:=w*k*r.uniform(.86,1.08)),sin(t)*q,.86*w*z)) for t in ring])
    rings(c,rows,f'Blatt {tones[0]}')
    for j in range(n):
        t,z = 2.4*j+r.uniform(-.4,.4),r.uniform(-.8,1.)
        q = sqrt(1-z*z)
        ray = Vector((q*cos(t),q*sin(t),z))
        at = p+Vector((ray.x,ray.y,.86*z))*w*r.uniform(.72,1.16)
        u = ray.orthogonal().normalized()
        v,s = ray.cross(u),r.uniform(0,2*pi)
        long = (u*cos(s)+v*sin(s))*w*size*r.uniform(1.2,1.9)
        flat = (v*cos(s)-u*sin(s)+ray*r.uniform(-.8,.8))*w*size
        c.face([at-long,at-flat,at+long,at+flat],f'Blatt {tones[r.choice((1,2,2,3,3) if z > .1 else (0,1,1,2))]}')


def baum(x,d,h,kind='linde',n=11,leaves=130,z=None,group='Lime trees',size=.105,breit=1.):
    z = boden(x,d) if z is None else z
    c,r = laub.setdefault(group,city_parts()),Random(round(x*317)+round(d*1291))
    span = TreeSpan(x,d,z,c)
    fork = Vector((x+.03*h,d,z+.36*h))
    staemme.tube((x,d,z-.05),fork,.034*h,'Rinde',.02*h,n=6)
    for i in range(n):
        a,t = 2.4*i+r.uniform(-.2,.2),i/max(1,n-1)
        out = breit*h*.25*sqrt(max(0.,1-(1.7*t-.62)**2))*r.uniform(.8,1.12) if t < .93 else 0.
        p = Vector((x+out*cos(a),d+out*sin(a),z+h*(.47+.4*t)))
        if i < 7:
            staemme.tube(fork,p,.013*h,'Rinde',.004*h,n=3)
        bueschel(c,p,h*r.uniform(.14,.19),r,GRUEN[kind],leaves,size)
    span.finish()


def pappel(x,d,h,z=None,leaves=230):
    """A Lombardy poplar, a column of upright boughs."""
    z = wiese(x,d) if z is None else z
    c,r = laub.setdefault('Riverside avenue',city_parts()),Random(round(x*77)+round(d*41))
    span = TreeSpan(x,d,z,c)
    staemme.tube((x,d,z-.05),(x,d,z+.8*h),.022*h,'Rinde',.004*h,n=6)
    for i in range(19):
        t = i/18
        w,a = h*(.05+.046*sin(pi*min(1.,t*1.2+.1))),2.4*i
        out = .5*w if t < .92 else 0.
        bueschel(c,Vector((x+out*cos(a),d+out*sin(a),z+h*(.12+.83*t))),w*(1. if t < .86 else .66),r,GRUEN['pappel'],leaves,.085)
    span.finish()


def busch(x,d,w,kind='linde',leaves=70,z=None,group='Bank scrub'):
    z = boden(x,d) if z is None else z
    c = laub.setdefault(group,city_parts())
    span,r = TreeSpan(x,d,z,c),Random(round(x*213)+round(d*911))
    a = r.uniform(0,2*pi)
    for i,(o,k) in enumerate(((.1,.78),(.62,.56),(.7,.48))[:1 if w < .25 else 3]):
        bueschel(c,Vector((x+o*w*cos(a+2.3*i),d+o*w*sin(a+2.3*i),z+.62*k*w)),k*w,r,GRUEN[kind],leaves,.13)
    span.finish()


def trauerweide(x,d,h,lean=0.,z=None,straehnen=300):
    """Weeping willow. Its strands hang down almost to the water."""
    z = wiese(x,d) if z is None else z
    c,r = laub.setdefault('Riverside avenue',city_parts()),Random(round(x*91)+round(d*57))
    span = TreeSpan(x,d,z,c)
    X,D = x+lean*h*cos(.6),d+lean*h*sin(.6)
    staemme.tube((x,d,z-.05),(X,D,z+.5*h),.045*h,'Rinde',.026*h,7)
    for i in range(9):
        a,w = 2.4*i,h*.27*sqrt((i+.5)/9)
        p = Vector((X+w*cos(a),D+w*sin(a),z+h*(.84-.9*(w/h)**1.5)))
        staemme.tube((X,D,z+.48*h),p,.016*h,'Rinde',.006*h,n=4)
        bueschel(c,p,.15*h,r,GRUEN['weide'],150,.075)
    for i in range(straehnen):
        a,w = 2.4*i+r.uniform(-.2,.2),h*r.uniform(.2,.43)
        aus,q = Vector((cos(a),sin(a),0)),Vector((-sin(a),cos(a),0))
        p = Vector((X+w*cos(a),D+w*sin(a),z+h*(.98-1.15*(w/h)**1.5)))
        m = r.choice(GRUEN['weide'][1:])
        for j in range(r.randint(6,10)):
            e = p-Vector((0,0,.062*h))+aus*r.uniform(-.008,.014)*h+q*r.uniform(-.012,.012)*h
            s = q*.0088*h*(1-.05*j)+aus*r.uniform(-.005,.005)*h
            c.face([p-s*.6,e-s,e+s,p+s*.6],f'Blatt {m if j%3 else r.choice(GRUEN["weide"])}')
            p = e
    span.finish()


def strohhut(b,x,d,z,h,m='Stroh'):
    """A hat with a wide brim on a head whose crown is at z."""
    lathe(b,x,d,[(z-.05*h,.165*h),(z-.03*h,.165*h),(z-.02*h,.085*h),(z+.055*h,.07*h)],m,7)


def mensch(b,x,d,z,h,r,hemd=None,hut=None,a=None,arm=None):
    """Somebody on foot, h tall. arm=2 throws up both arms."""
    a = r.uniform(0,2*pi) if a is None else a
    c,s,hose,haut = cos(a),sin(a),r.choice(HOSEN),r.choice(HAUT)
    arm = (r.random() < .14)+(r.random() < .1) if arm is None else arm
    for t in (-.055,.055):
        b.tube((x+t*h*c,d+t*h*s,z),(x+.6*t*h*c,d+.6*t*h*s,z+.46*h),.043*h,hose,n=4)
    hemd = hemd or r.choice(KLEIDER)
    b.vertical(x,d,z+.4*h,z+.8*h,.1*h,hemd,.135*h,n=6)
    b.vertical(x,d,z+.8*h,z+.95*h,.06*h,haut,.083*h,n=6)
    for i,t in enumerate((-1,1)):
        hoch = i < arm
        b.tube((x+t*.13*h*c,d+t*.13*h*s,z+.77*h),(x+t*(.27 if hoch else .19)*h*c,d+t*(.27 if hoch else .19)*h*s,z+(1.1 if hoch else .46)*h),.034*h,
               haut if hoch else hemd,n=4)
    if hut:
        strohhut(b,x,d,z+h,h,hut)
    else:
        b.vertical(x,d,z+.915*h,z+h,.093*h,r.choice(HAAR),.062*h,n=6)


def sitzen(b,x,d,z,a,k,r,hemd=None,hut=None):
    """Somebody who sits and looks along a. k is the height of a grown-up."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),z+h*k)
    haut,hemd = r.choice(HAUT),hemd or r.choice(KLEIDER)
    b.tube(at(0,0,.03),at(-.04,0,.34),.085*k,hemd,.105*k,n=6)
    for s in (-1,1):
        b.tube(at(0,.06*s,.07),at(.24,.09*s,.12),.05*k,haut,.04*k,n=5)
        b.tube(at(.24,.09*s,.12),at(.32,.09*s,0.),.038*k,haut,.028*k,n=4)
        b.tube(at(-.03,.11*s,.31),at(.12,.14*s,.14),.028*k,haut,n=4)
    b.tube(at(-.04,0,.34),at(-.035,0,.47),.055*k,haut,.075*k,n=6)
    if hut:
        strohhut(b,*at(-.04,0,.53)[:2],z+.55*k,k,hut)
    else:
        b.tube(at(-.05,0,.43),at(-.04,0,.53),.082*k,r.choice(HAAR),.05*k,n=6)


def laterne(x,d,z=0.,h=.9,power=0.):
    """Cast-iron street lamp. All of them share one mesh, and only some carry a real light."""
    b = laternen
    lathe(b,x,d,[(z,.05*h),(z+.1*h,.034*h),(z+.2*h,.018*h),(z+.78*h,.013*h),(z+.8*h,.045*h)],'Eisen',6)
    lathe(b,x,d,[(z+.8*h,.042*h),(z+.92*h,.068*h)],'Leuchte',6)
    lathe(b,x,d,[(z+.92*h,.08*h),(z+.97*h,.035*h),(z+h,.008*h)],'Eisen',6)
    if power:
        schein('Laterne',(x,d,z+.86*h),power,.1*h,'ffc27c')


def schein(name,p,power,size=.3,tint='ffc27c',ziel=None):
    """A lamp that burns from dusk to dawn, or a floodlight if it has a target."""
    ob = lamp(name,xyz(*p),power,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False               # no bright spot on the river without a flame above it
    for frame,phase in moments:
        key(ob.data,'energy',power*wache[phase],frame)


def fahne(x,d,z,h,s,farben,a=0.,lang=1.5,batch=None):
    """A flag in horizontal bands on a white pole. It is lang times as long as it is high."""
    b = batch or city_parts()
    b.vertical(x if batch else 0,d if batch else 0,z if batch else 0,(z if batch else 0)+h,.025*s+.008,'Lack weiß',.012*s+.006,6)
    if not batch:
        b.draw('Fahnenmast',x,d,z)
    b,n,m = city_parts(),12,max(4,2*len(farben))
    def at(i,j):
        u,v = i/n,j/m
        curl = sin(u*7.4+.7*v)+.25*sin(u*14.3-v*1.3)
        return lang*s*(.95+.02*curl)*u+.02*s,.11*s*u*curl,h-.05*s-s*(v+u*(.08+.05*curl))
    for i in range(n):
        for j in range(m):
            b.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],farben[j*len(farben)//m])
    b.draw('Fahne',x,d,z,a)['breeze'] = 1.


# --- The minster, in metres. x runs along the axis to the east, y to the north -------------

group('12  •  Münster')
MÜNSTER,ACHSE,MASS = (.2,10.6),radians(20.),.0557
M,MH,MD,MW = 'Münsterstein','Münsterstein hell','Münsterziegel','Maßwerk'


def fiale(b,x,y,z,w,h,m=M,cap=MW):
    """Square pinnacle with a gabled shoulder and a pointed top."""
    b.block(x,y,z+.21*h,w,w,.42*h,m)
    b.block(x,y,z+.43*h,1.3*w,1.3*w,.05*h,cap)
    k = .52*w
    b.add([(x-k,y-k,z+.45*h),(x+k,y-k,z+.45*h),(x+k,y+k,z+.45*h),(x-k,y+k,z+.45*h),(x,y,z+h)],
          [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cap)
    b.block(x,y,z+.9*h,.5*w,.5*w,.04*h,cap)


def maßwerk(f,u,z,w,h,glass='Kirchenfenster',lights=2,band=.12,m=MW,out=0.):
    """Traceried window: dark reveal, glass, moulded arch, mullions and an eye."""
    e = band*w
    f.flat(spitz(u,z,w,h),out+.05*w,'Öffnung')
    f.flat(spitz(u,z+.03*w,.88*w,h-.09*w),out+.08*w,glass)
    outer,inner = spitz(u,z-.02*h,w+2*e,h+.02*h+1.3*e),spitz(u,z-.02*h,w,h+.02*h)
    f.ring(outer[1:]+outer[:1],inner[1:]+inner[:1],out+.2*w,m)
    rise = min(.92*w,.55*h)
    for i in range(1,lights):
        f.bar(u+w*(i/lights-.5),z,.055*w,h-rise,out+.14*w,m,out)
    if lights > 1:
        r = .2*w
        f.ring(kreis(u,z+h-.55*rise,r,8),kreis(u,z+h-.55*rise,.6*r,8),out+.13*w,m,out)
        f.bar(u,z+h-1.02*rise,.94*w,.05*w,out+.12*w,m,out)


def pfeiler(f,u,w,stufen,m=M,cap=MW):
    """Buttress on a wall. stufen holds (height, projection) from the ground up, with a sloping weathering on each."""
    z0 = 0.
    for i,(z1,o) in enumerate(stufen):
        n = stufen[i+1][1] if i+1 < len(stufen) else 0.
        f.bar(u,z0,w-.06*i,z1-z0,o,m)
        t,e = 1.3*(o-n),w/2-.03*i
        f.b.face([f.at(u-e,z1,o),f.at(u+e,z1,o),f.at(u+e,z1+t,n),f.at(u-e,z1+t,n)],cap)
        for s in (-1,1):
            f.b.face([f.at(u+s*e,z1,o),f.at(u+s*e,z1,n),f.at(u+s*e,z1+t,n)][::s],m)
        z0 = z1


def bruestung(f,u0,u1,z,h,out,step=1.7,m=MW):
    """Openwork parapet along a wall."""
    n = max(1,round((u1-u0)/step))
    f.bar((u0+u1)/2,z+.84*h,u1-u0,.17*h,out,m,out-.4)
    f.bar((u0+u1)/2,z,u1-u0,.16*h,out+.02,m,out-.42)
    for i in range(n):
        f.bar(u0+(i+.5)*(u1-u0)/n,z+.16*h,.3,.68*h,out-.04,m,out-.34)


def turm(b):
    """The west tower up to its first gallery: three stages between doubled buttresses, spun over with slender bars."""
    for i,(z0,z1,w,o) in enumerate(((0.,24.,23.4,4.2),(24.,47.,22.6,3.5),(47.,69.5,21.8,2.8))):
        b.block(0,0,(z0+z1)/2,w,w,z1-z0,M)
        b.block(0,0,z1-.3,w+1.4,w+1.4,1.1,MH)
        for a in (0.,-pi/2,pi/2)[:3 if i else 2]:
            f,west = Wand(b,0,0,a,w/2),a < 0
            for s in (-1,1):
                u,e = s*(w/2-1.7),1.7
                f.bar(u,z0,3.4,z1-z0-3.4,o,M)
                f.b.face([f.at(u-e,z1-3.4,o),f.at(u+e,z1-3.4,o),f.at(u+e,z1-.6,.4),f.at(u-e,z1-.6,.4)],MW)
                for t in (-1,1):
                    f.b.face([f.at(u+t*e,z1-3.4,o),f.at(u+t*e,z1-3.4,0),f.at(u+t*e,z1-.6,.4)][::t],M)
                    f.bar(u+t*1.05,z0+1.,.5,z1-z0-6.,o+.32,MW,o)
                fiale(b,*f.at(u,0,o-.4)[:2],z1-7.5,2.,13.5)
            stäbe = (6.9,8.2) if i else (7.6,)
            if not i and west:
                # The porch opens in three tall arches.
                for u,h in ((-5.5,17.),(0.,19.),(5.5,17.)):
                    maßwerk(f,u,.3,4.5,h,'Öffnung',1,.16,out=1.6)
                    f.raised([(u-2.9,h-.6),(u+2.9,h-.6),(u,h+5.4)],1.5,MH,.2)
                f.bar(0,0,17.,21.,1.5,M)
            elif not i:
                maßwerk(f,0,4.4,8.6,15.4,lights=4)
            elif i == 1:
                if west:
                    maßwerk(f,0,z0+1.2,10.,19.6,lights=5)
                    stäbe = (6.4,7.6)
                else:
                    for s in (-1,1):
                        maßwerk(f,s*3.7,z0+1.4,4.8,18.6,lights=3)
            else:
                for s in (-1,1):
                    maßwerk(f,s*3.7,z0+1.3,5.,19.2,'Schallladen',3)
            for u in stäbe:
                for s in (-1,1):
                    f.bar(s*u,z0+.8,.46,z1-z0-2.4,.62,MW)
            if i:
                f.bar(0,z0+.8,.6,z1-z0-2.,.9,MW)
    for g in range(4):
        bruestung(Wand(b,0,0,g*pi/2,11.4),-11.4,11.4,69.9,2.6,.3)


def achteck(b):
    """The open octagon: eight piers with tall traceried arches, the sky between them, and four free stair turrets."""
    z0,z1,r0,r1 = 69.8,99.,9.,8.6
    for i in range(8):
        a = i*pi/4+pi/8
        c,s = cos(a),sin(a)
        b.vertical(r0*c,r0*s,z0,z1,1.3,M,1.1,n=6)
        b.vertical((r0+1.1)*c,(r0+1.1)*s,z0,z1-7.,.5,MW,.42,n=5)
        fiale(b,(r1+.9)*c,(r1+.9)*s,z1-8.,1.3,16.)
        f = Wand(b,0,0,i*pi/4,8.7*cos(pi/8))
        f.bar(0,z0,4.8,3.4,.35,M,-.5)
        for u in (-.8,.8):
            f.bar(u,z0+3.4,.32,18.4,.2,MW,-.2)
        for z in (82.4,91.4):
            f.bar(0,z,4.8,.5,.24,MW,-.24)
        f.ring(kreis(0,93.4,1.2,8),kreis(0,93.4,.7,8),.2,MW,-.2)
        bogen = spitz(0,z0+3.4,4.7,24.,4.8)[2:]
        for (p,q),(t,g) in zip(bogen,bogen[1:]):
            f.flat([(t,g),(p,q),(p,z1),(t,z1)],.4,M)
            b.face([f.at(p,q,-.5),f.at(t,g,-.5),f.at(t,z1,-.5),f.at(p,z1,-.5)],M)
            b.face([f.at(p,q,.4),f.at(t,g,.4),f.at(t,g,-.5),f.at(p,q,-.5)],MH)
        f.raised([(-3.1,z1-2.6),(3.1,z1-2.6),(0,z1+7.4)],1.,MW,.42)
        f.flat(kreis(0,z1+.6,1.,8)[:-1],1.05,'Öffnung')
    lathe(b,0,0,[(z1-.6,r1+.3),(z1+.2,r1+1.1),(z1+1.,r1+1.1)],MH,8,pi/8)
    for s in (-1,1):
        for t in (-1,1):
            x,y = 9.*s,9.*t
            lathe(b,x,y,[(z0,1.),(97.,.9)],M,6)
            for k in range(6):
                c,g = x+1.65*cos(k*pi/3),y+1.65*sin(k*pi/3)
                b.vertical(c,g,z0,97.4,.27,MW,n=4)
            for j in range(6):
                z = z0+4.6*(j+.8)
                lathe(b,x,y,[(z,1.95),(z+.7,1.95)],MH,6)
            lathe(b,x,y,[(96.8,2.1),(97.8,2.1),(98.,1.7),(110.,.08)],MW,6)
            for z in (76.4,85.4):
                b.tube((x,y,z),(.72*x,.72*y,z),.45,MH,n=4)


def helm(b):
    """The openwork spire: eight crocketed ribs, rings and circles of tracery, and nothing between them."""
    fuss,spitze,r0,r1 = 100.,153.5,7.7,.5
    weit = lambda z:r0+(r1-r0)*((z-fuss)/(spitze-fuss))**.9
    stufen = [100.6,108.8,116.4,123.4,129.8,135.6,140.8,145.4,149.4]
    for i in range(8):
        a = i*pi/4+pi/8
        way = [fuss+(spitze-fuss)*j/7 for j in range(8)]
        for p,q in zip(way,way[1:]):
            b.tube((weit(p)*cos(a),weit(p)*sin(a),p),(weit(q)*cos(a),weit(q)*sin(a),q),.66-.0068*(p-fuss),MW,n=5)
        for j in range(21):
            z = fuss+1.6+2.4*j
            r = weit(z)+.62
            b.block(r*cos(a),r*sin(a),z,.72,.72,.8,MH)
        for j,z in enumerate(stufen):
            p,q = [(weit(z)*cos(t),weit(z)*sin(t),z) for t in (a,a+pi/4)]
            b.tube(p,q,.4-.02*j,MW,n=4)
            if j+1 < len(stufen):
                m,h = (z+stufen[j+1])/2,stufen[j+1]-z
                w = weit(m)*cos(pi/8)
                s = min(.42*h,.8*w*.4142)
                f = Wand(b,0,0,a+pi/8+pi/2,w)
                f.ring(kreis(0,m,s,8),kreis(0,m,.6*s,8),.17,MW,-.17)
    lathe(b,0,0,[(141.8,weit(142.)+.1),(142.4,weit(142.)+1.1),(143.6,weit(142.)+1.1)],MH,8,pi/8)      # the highest gallery
    lathe(b,0,0,[(spitze-.8,.6),(spitze+.4,.6),(spitze+1.2,1.5),(spitze+2.,.5),(spitze+3.4,.45),(spitze+4.2,1.1),(spitze+5.,.4),(spitze+8.4,.08)],MH,8,pi/8)


def dachfirst(b,x0,x1,half,z0,z1,m='Münsterdach'):
    """Gabled roof along the axis of the church."""
    for s in (-1,1):
        side = [(x0,s*half,z0),(x1,s*half,z0),(x1,0,z1),(x0,0,z1)]
        b.face(side if s < 0 else side[::-1],m)
    b.tube((x0,0,z1),(x1,0,z1),.3,MW,n=5)
    for x,s in ((x0,-1),(x1,1)):
        b.face([(x,-half*.92,z0),(x,half*.92,z0),(x,0,z1-.6)][::s],M)


def langhaus(b):
    """Ten bays with broad aisles, flying buttresses, a clerestory and one steep roof."""
    x0,x1,n = -10.,75.,10
    c,l,joch = (x0+x1)/2,x1-x0,(x1-x0)/n
    b.block(c,0,10.5,l,48.6,21.,MD)
    b.block(c+6.,0,31.5,l-12.,16.6,23.,MD)
    f,g = Wand(b,c,0,0,24.3),Wand(b,c,0,0,8.3)
    for s,w in ((-1,f),(1,Wand(b,c,0,pi,24.3))):
        b.face([w.at(-l/2,20.6,.2),w.at(l/2,20.6,.2),w.at(l/2,28.6,-16.2),w.at(-l/2,28.6,-16.2)],'Münsterdach')
        b.face([(x0,s*24.3,20.6),(x0,s*8.1,20.6),(x0,s*8.1,28.6)][::-s],MD)
    f.bar(0,0,l,1.6,.5,M)
    f.bar(0,19.8,l,1.1,.7,MW)
    bruestung(f,-l/2,l/2,20.9,2.2,.7)
    g.bar(0,41.8,l,1.,.7,MW)
    for i in range(n):
        u = -l/2+(i+.5)*joch
        maßwerk(f,u,3.8,5.,14.4,lights=3)
        if i > 1:
            maßwerk(g,u,30.4,4.6,10.2,lights=3)
    for i in range(1,n+1):
        u = -l/2+i*joch-.8*(i == n)
        pfeiler(f,u,1.7,((9.,3.2),(17.2,2.6)))
        fiale(b,*f.at(u,0,1.3)[:2],16.4,2.,14.6)
        if i > 1:
            g.bar(u,28.,1.3,14.,.7,M)
            fiale(b,*g.at(u,0,.5)[:2],41.,1.3,6.4)
            # A flying buttress from the pier of the aisle to the nave.
            p0,p1,h0,h1 = -24.4,-8.3,23.6,38.4
            unten = [(p1+(p0-p1)*(1-cos(pi*k/12)),h0-2.2+(h1-h0-.6)*sin(pi*k/12)) for k in range(7)]
            lines = [(p0,h0+1.1),(p1,h1),*unten]
            x,m = c+u,len(lines)
            vs = [(x+s*.6,y,z) for s in (-1,1) for y,z in lines]
            b.add(vs,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i_,i_+m,(i_+1)%m+m,(i_+1)%m) for i_ in range(m)],MH)
    west = Wand(b,x0,0,-pi/2)
    maßwerk(west,18.,4.,5.,13.,lights=3)
    west.bar(18.,19.8,12.8,1.1,.6,MW)
    dachfirst(b,6.,x1+1.,8.9,42.6,60.5)
    # The town's sparrow sits on the ridge.
    lathe(b,38.,0,[(60.6,.3),(61.4,1.1),(62.4,1.),(63.3,.4)],'Gold',8,stretch=.6)
    lathe(b,39.3,0,[(62.6,.3),(63.2,.8),(64.,.7),(64.4,.2)],'Gold',8,stretch=.8)
    b.tube((37.4,0,61.6),(35.2,0,61.9),.5,'Gold',.2,n=5)


def chor(b):
    """The lower choir with tall windows between slender buttresses, and the two eastern towers."""
    x0,x1,r = 75.,99.,8.
    rand = lambda k,z:[(x0,-k,z),(x1,-k,z)]+[(x1+k*sin(t),-k*cos(t),z) for t in (pi/8+i*pi/4 for i in range(4))]+[(x1,k,z),(x0,k,z)]
    def mantel(p,q,m):
        for i in range(len(p)-1):
            b.face([p[i],p[i+1],q[i+1],q[i]],m)
    mantel(rand(r,0.),rand(r,27.),MD)
    mantel(rand(r+.7,25.9),rand(r+.7,27.1),MW)
    eave,first = rand(r+1.1,27.),(x1,0,43.)
    b.face([eave[0],eave[1],first,(x0,0,43.)],'Münsterdach')
    b.face([eave[-2],eave[-1],(x0,0,43.),first],'Münsterdach')
    for i in range(1,6):
        b.face([eave[i],eave[i+1],first],'Münsterdach')
    b.tube((x0,0,43.),(x1,0,43.),.3,MW,n=5)
    rim = rand(r,0.)
    for i in range(1,6):
        (x,y,_),(u,v,_) = rim[i],rim[i+1]
        f = Wand(b,(x+u)/2,(y+v)/2,atan2(v-y,u-x))
        if f.c > -.5:
            maßwerk(f,0,5.,3.2,19.,lights=2)
    f = Wand(b,(x0+x1)/2,0,0,r)
    for u in (-.5,6.2):
        maßwerk(f,u,5.,4.2,19.,lights=3)
    for x,y,t in [(x1-9.4,-r,-pi/2),(x1-2.4,-r,-pi/2)]+[(p[0],p[1],atan2(p[1],p[0]-x1)) for p in rim[2:6]]:
        u,v = x+1.5*cos(t),y+1.5*sin(t)
        lathe(b,u,v,[(0,1.6),(12.,1.4),(23.,1.1)],M,4,t+pi/4)
        fiale(b,u,v,22.,1.5,11.)
    b.block(90.,-13.6,5.,11.,8.,10.,MD)             # the small chapel beside it
    b.face([(84.,-18.2,9.6),(96.,-18.2,9.6),(96.,-8.2,16.),(84.,-8.2,16.)],'Münsterdach')
    f = Wand(b,90.,0,0,17.6)
    for u in (-3.2,0,3.2):
        maßwerk(f,u,2.4,1.9,5.6,lights=1)
    for y in (-12.8,12.8):
        chorturm(b,79.,y)


def chorturm(b,x,y,w=9.2):
    b.block(x,y,25.,w,w,50.,M)
    for z in (21.,35.6,49.8):
        b.block(x,y,z,w+1.1,w+1.1,1.,MH)
    for a in (0.,-pi/2,pi/2):
        f = Wand(b,x,y,a,w/2)
        for s in (-1,1):
            f.bar(s*(w/2-.8),0,1.6,47.6,1.,M)
        for z,h in ((23.2,10.6),(37.4,10.4)):
            maßwerk(f,0,z,4.,h,'Schallladen',2)
        bruestung(f,-w/2,w/2,50.2,1.8,.4)
        f.raised([(-1.9,60.4),(1.9,60.4),(0,66.8)],-.3,MW,-1.4)
    for s in (-1,1):
        for t in (-1,1):
            fiale(b,x+3.9*s,y+3.9*t,48.6,1.4,13.)
    lathe(b,x,y,[(50.,4.4),(63.,4.2)],M,8,pi/8)
    for i in range(8):
        f = Wand(b,x,y,i*pi/4,3.98)
        if f.c > -.5:
            maßwerk(f,0,51.6,2.1,10.,'Schallladen',2)
    lathe(b,x,y,[(62.4,4.4),(63.,5.),(63.8,5.)],MH,8,pi/8)
    lathe(b,x,y,[(63.8,4.5),(86.,.2)],MH,8,pi/8)
    for i in range(8):
        a = i*pi/4+pi/8
        for j in range(8):
            r = 4.5*(1-(j+.6)/8.6)+.15
            b.block(x+r*cos(a),y+r*sin(a),63.8+22.2*(j+.6)/8.6,.6,.6,.7,MW)
    lathe(b,x,y,[(85.4,.3),(86.,.9),(86.8,.3),(89.,.05)],'Gold',6)


def am_muenster(x,y,z=0.):
    """A point by the minster, in its own metres."""
    return *dreh(*MÜNSTER,ACHSE,x*MASS,y*MASS),boden(*MÜNSTER)+z*MASS


for bauen,label in ((langhaus,'Langhaus'),(chor,'Chor'),(turm,'Turm'),(achteck,'Achteck'),(helm,'Helm')):
    b = city_parts()
    bauen(b)
    b.draw('Münster • '+label,*MÜNSTER,boden(*MÜNSTER)-.02,ACHSE).scale = (MASS,)*3
plots.reserve(*dreh(*MÜNSTER,ACHSE,46.*MASS,0),124*MASS,60*MASS,ACHSE,fixed=True)


# --- The town wall and the Butchers' Tower -------------------------------------------------

group('13  •  Stadtmauer')
TURM = -5.


def stadtmauer():
    profil = ((-.95,.3),(-.95,GANG),(-.17,GANG),(-.17,KRONE-.07),(-.21,KRONE-.07),(-.21,KRONE),(.05,KRONE),(.05,KRONE-.07),(0.,KRONE-.07),
              (0.,.4),(.05,.36),(.05,.1))
    stoffe = 'Mauerziegel','Platten','Mauerziegel',*['Mauerstein']*5,'Mauerziegel','Mauerstein','Mauerstein'
    rows,r = schnitte(MAUER,lambda x,d:profil),Random(3)
    for i in range(0,len(MAUER)-1,16):
        p = city_parts()
        streifen(None,[path[i:i+17] for path in rows],stoffe,p)
        for k in range(i,min(i+16,len(MAUER)-1)):
            (x,d),(u,v) = MAUER[k],MAUER[k+1]
            if abs(x-TURM) < .9:
                continue
            f = Lage(p,x,d,0.,atan2(v-d,u-x))
            if k%5 == 0:
                f.block(0,-.035,.82,.2,.11,.92,'Mauerziegel dunkel')
                f.face([(-.1,-.09,1.28),(.1,-.09,1.28),(.1,0.,1.4),(-.1,0.,1.4)],'Mauerstein')
            elif k%5 in (2,4):
                feld(f,.07,.13,.86,1.14,-.004,'Öffnung')
                feld(f,.04,.16,1.14,1.19,-.005,'Mauerstein')
        p.draw(f'Stadtmauer {i//16+1}',0,0,0)
    p = city_parts()
    for i,x in enumerate((-2.9,2.1,4.7,7.1,12.2,14.7,19.7,22.2)):
        f = Lage(p,x,float(kai(x)),0.,atan2(float(kai(x+.2)-kai(x-.2)),.4))
        for k,m in enumerate((('Lack schwarz','Lack weiß'),('Lack rot','Lack weiß'),('Lack schwarz','Gold'))[i%3]):
            for j in range(6):
                z0,z1 = 1.55-.15*j,1.55-.15*(j+1)
                y0,y1 = [-.06-.018*sin(2.4*t) if t else -.052 for t in (j,j+1)]
                f.face([(-.17+.17*k,y1,z1),(.17*k,y1,z1),(.17*k,y0,z0),(-.17+.17*k,y0,z0)],m)
    p.draw('Banner an der Mauer',0,0,0)
    p = city_parts()                          # a stair down to the quay at its western end
    d = float(kai(XA))
    p.block(XA-.06,d+.42,.8,.16,1.12,1.68,'Mauerstein')
    for i in range(3):
        p.block(XA-.2-.13*i,d-.36,.31-.07*i-.2,.14,.74,.4,'Uferstein')
    p.draw('Mauertreppe',0,0,0)


stadtmauer()


def efeu(x0,x1,hoch,n):
    """Ivy on the town wall, hoch metres up from the walk."""
    c,r,m = laub.setdefault('Bank scrub',city_parts()),Random(round(x0*50)),(x0+x1)/2
    span = TreeSpan(m,float(kai(m)),PROMENADE,c)
    for i in range(n):
        x = r.uniform(x0,x1)
        z = PROMENADE+.04+hoch*(1-r.uniform(.2,.9)*abs(2*(x-x0)/(x1-x0)-1)**1.6)*r.random()**.75
        d,w,a = float(kai(x))-r.uniform(.03,.1),r.uniform(.045,.085),r.uniform(0,2*pi)
        u,v = w*cos(a),w*sin(a)
        c.face([(x+u,d,z+v),(x-.7*v,d-.02,z+.7*u),(x-u,d,z-v),(x+.7*v,d-.02,z-.7*u)],f'Blatt {r.choice((0,1,1,2,2,3))}')
    span.finish()


for x0,x1,h,n in ((-6.4,-5.75,1.,240),(-4.05,-3.2,1.2,360),(-1.5,-.2,1.28,560),(1.,1.8,.9,300),(3.5,4.4,1.24,420),(5.1,5.8,.7,200),(10.4,11.8,1.26,560),(15.4,17.,1.2,560),(18.,18.8,.9,300),
                  (20.4,21.9,1.28,560),(23.4,25.6,1.2,700)):
    efeu(x0,x1,h,n)


def metzgerturm():
    """The Butchers' Tower, square and out of plumb, under glazed tiles in four colours."""
    b,w = city_parts(),1.14
    z0,z1,z2 = .1,3.42,4.86
    b.block(0,0,(z0+z1)/2,w,w,z1-z0,'Turmziegel')
    for z,o,h in ((.3,.1,.36),(1.62,.05,.05),(2.62,.05,.05),(3.4,.13,.07)):
        b.block(0,0,z,w+o,w+o,h,'Mauerstein')
    for a in (0.,-pi/2,pi/2):
        f = Wand(b,0,0,a,w/2)
        for s in (-1,1):
            for j in range(15):
                f.bar(s*(w/2-.05-.02*(j%2)),.5+.195*j,.1+.04*(j%2),.15,.016,'Mauerstein')
        for i in range(6):
            f.raised(rund((i-2.5)*.18,3.16,.12,.18,3),.045,'Mauerstein')
        for z,us in ((1.84,(0.,)),(2.24,(-.24,.24)),(2.8,(-.24,.24))):
            for u in us:
                f.raised(rund(u,z,.2,.3,4),.02,'Mauerstein')
                f.flat(rund(u,z+.02,.13,.25,4),.028,los.choice(('honey','smoke','amber')))
    f = Wand(b,0,0,0,w/2)
    f.raised(spitz(0,.44,.62,.92),.06,'Mauerstein')
    f.flat(spitz(0,.44,.46,.8),.068,'Öffnung')
    f.raised([(-.15,2.02),(-.08,1.9),(.0,1.84),(.08,1.9),(.15,2.02),(.15,2.3),(-.15,2.3)][::1],.04,'Lack weiß')
    f.flat([(-.12,2.09),(.12,2.09),(.12,2.27),(-.12,2.27)],.046,'Lack schwarz')
    n,e0,e1 = 14,w/2+.13,.05
    muster = 'Glasur grün','Glasur gelb','Glasur rot','Glasur braun'
    for g in range(4):
        for i in range(n):
            p,q = [e0+(e1-e0)*(t/n)**.96 for t in (i,i+1)]
            h0,h1 = [3.43+(z2-3.43)*t/n for t in (i,i+1)]
            m = max(1,round(2*p/.1))
            for j in range(m):
                c = [dreh(0,0,g*pi/2,u,-v) for u,v in ((p*(2*j/m-1),p),(p*(2*(j+1)/m-1),p),(q*(2*(j+1)/m-1),q),(q*(2*j/m-1),q))]
                # Lozenges, counted from the middle of each side.
                k = int(abs(2*(j+.5)/m-1)*p/.1+.5)
                b.face([(*c[0],h0),(*c[1],h0),(*c[2],h1),(*c[3],h1)],muster[(1,0,2,0,3,0)[(k+i)%6] if (k-i)%6 else 1])
    lathe(b,0,0,[(z2-.05,.05),(z2+.04,.075),(z2+.12,.02),(z2+.2,.05),(z2+.26,.012),(z2+.52,.008)],'Gold',6)
    b.face([(.01,0,z2+.4),(.2,0,z2+.38),(.2,0,z2+.48),(.01,0,z2+.5)],'Gold')
    b.vs = [(x-.072*(z-.2),y+.03*(z-.2),z) for x,y,z in b.vs]        # it leans to the north-west
    b.draw('Metzgerturm',TURM,float(kai(TURM))+w/2-.16,0.,.09)


metzgerturm()
plots.reserve(TURM,float(kai(TURM))+.4,1.7,1.7,fixed=True)


# --- Town hall, library, town house ---------------------------------------------------------

group('14  •  Rathaus')


def stufengiebel(q,w,z,h,dick,wand,n=5,rand='Gesims'):
    """Stepped gable whose front lies in v = 0. The steps carry little pinnacles."""
    s = w/2/n
    for k in range(n):
        a = w/2-s*k
        q.block(0,dick/2,z+h*(k+.5)/n,2*a,dick,h/n,wand)
        for t in (-1,1):
            q.block(t*(a-s/2),dick/2,z+h*(k+1)/n+.012,s+.03,dick+.05,.03,rand)
            q.vertical(t*(a-s/2),dick/2,z+h*(k+1)/n+.02,z+h*(k+1)/n+.15,.03,rand,.006,n=4)


def gemälde(f,u,z,w,h,r):
    """A faded fresco: robed figures below a painted arch, before hills and sky."""
    feld(f,u-w/2,u+w/2,z,z+h,-.006,'b06a3c')
    feld(f,u-w/2+.02,u+w/2-.02,z+.02,z+h-.02,-.01,'cfd3c4')
    feld(f,u-w/2+.02,u+w/2-.02,z+.02,z+.3*h,-.014,'a8a271')
    n = max(1,round(w/.17))
    for i in range(n):
        c,g = u-w/2+.02+(w-.04)*(i+.5)/n,h*r.uniform(.46,.6)
        k = min(.07,.36*(w-.04)/n)
        f.face([(c-k,-.018,z+.05),(c+k,-.018,z+.05),(c+.45*k,-.018,z+g),(c-.45*k,-.018,z+g)],r.choice(('a8503c','5c7a92','c48f42','7c8a58','8d5a6a')))
        feld(f,c-.02,c+.02,z+g,z+g+.05,-.018,'d9a684')
    f.face([(u+(.5*w-.02)*x_,-.018,z+h*y_) for x_,y_ in ((1.,.74),(1.,.96),(-1.,.96),(-1.,.74),(-.6,.84),(0.,.88),(.6,.84))],'d9b06a')


def rathaus():
    p,r = city_parts(),Random(12)
    x,d = -2.95,5.15
    z = boden(x,d)
    q = Lage(p,x,d,z,radians(-30.))
    w,l,s,wand = 2.9,1.8,.58,'Putz ocker'
    top = 3*s
    q.block(0,0,top/2-.1,w,l,top+.2,wand)
    dach(q,w-.1,l,top,1.16,'Ziegel 4',wand,ort=0.,über=.08)
    for s_ in (-1,1):                          # the gables, the eastern one with the clock
        stufengiebel(Lage(q,s_*(w/2+.014),0,0,s_*pi/2),l+.1,top-.04,1.4,.14,wand)
    g = Lage(q,-.55,-l/2-.32)                  # a wing with its own gable towards the river
    g.block(0,.3,top/2-.1,1.3,.6,top+.2,wand)
    stufengiebel(Lage(g,0,-.014),1.4,top-.04,1.14,.14,wand)
    dach(Lage(g,0,.75,0,pi/2),1.5,1.3,top,.94,'Ziegel 4',None,ort=0.,über=.05)
    for f,w_,h,us in ((Lage(q,0,-l/2),w,top,(-1.28,.34,1.24)),(Lage(g,0,0),1.3,top,(-.46,.46)),(Lage(q,w/2,0,0,pi/2),l,top,(-.7,0.,.7))):
        for j in range(3):
            feld(f,-w_/2,w_/2,(j+1)*s-.05,(j+1)*s-.02,-.02,'a8503c')
            for u in us:
                fenster(f,u,-.004,(j+.2)*s,.2,.56*s,'8f4a35')
        for a,b in zip(us,us[1:]):
            for j in (0,1,2):
                gemälde(f,(a+b)/2,(j+.12)*s,b-a-.3,.72*s,r)
        for i in range(round(w_/.1)):                              # a painted frieze below the eaves
            u = -w_/2+(i+.5)*w_/round(w_/.1)
            feld(f,u-.032,u+.032,h-.13,h-.07,-.008,('a8503c','5c7a92')[i%2])
    f = Lage(q,w/2,0,0,pi/2)
    for rr,y,m in ((.36,-.03,'Gold'),(.32,-.036,'2f4c7c'),(.2,-.042,'d8c08a'),(.13,-.048,'2f4c7c')):
        f.face([(rr*cos(i*pi/12),y,top+.42+rr*sin(i*pi/12)) for i in range(24)],m)
    for a,k in ((1.1,.3),(3.6,.2)):
        balken(f,(0,top+.42),(k*cos(a),top+.42+k*sin(a)),.025,-.055,'Gold')
    fenster(g,0,-.02,top+.34,.24,.34,'8f4a35')
    lathe(q,0,0,[(top+1.12,.13),(top+1.5,.13)],'Gesims',6)
    lathe(q,0,0,[(top+1.5,.17),(top+1.94,.01)],'Kupfer',6)
    p.draw('Rathaus',0,0,0)
    plots.reserve(x,d,3.3,2.9,q.winkel,fixed=True)


def pyramide():
    """The library, a slim pyramid of glass on a frame of steel."""
    p,x,d,a,h = city_parts(),-1.22,5.5,.98,2.95
    q = Lage(p,x,d,boden(x,d)-.05,radians(28.))
    n = 9
    for g in range(4):
        f = Lage(q,0,0,0,g*pi/2)
        at = lambda u,t:(u*a*(1-t),-a*(1-t),h*t)
        f.face([at(-1,0),at(1,0),at(0,1)],'Bibliothek')
        if cos(f.winkel) < -.2:
            continue
        for i in range(1,n):
            t = i/n
            y = .012
            f.tube((-a*(1-t),-a*(1-t)-y,h*t),(a*(1-t),-a*(1-t)-y,h*t),.012,'Stahl',n=4)
        for i in range(-3,4):
            u = i/4
            f.tube((u*a,-a-.016,0),(u*a*(abs(u)+.0),-a*abs(u)-.016,h*(1-abs(u))),.012,'Stahl',n=4)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*a,t*a,0),(0,0,h+.02),.03,'Stahl',n=5)
    p.draw('Bibliothek',0,0,0)
    plots.reserve(x,d,2.4,2.4,fixed=True)


def stadthaus():
    """The white house by the minster: a drum with a wall curled round it and three pointed skylights."""
    p,x,d,weiß = city_parts(),-6.9,7.6,'Stadthausweiß'
    q = Lage(p,x,d,boden(x,d),-.35)
    lathe(q,0,0,[(-.2,1.02),(2.34,1.02)],weiß,24)
    for i in range(3):
        z = .3+.68*i
        for k in range(-6,7):
            f = Lage(q,0,0,0,k*pi/12)
            if abs(k) != 3:
                feld(f,-.12,.12,z,z+.42,-1.024,('smoke','honey','cool')[(k+i)%3])
    for k in range(13):
        a = -2.7+k*.16
        f = Lage(q,0,0,0,a)
        f.block(0,-1.26,1.3,.22,.06,2.8,weiß)
    q.block(1.3,.35,.95,1.2,1.3,2.1,weiß)
    f = Lage(q,1.3,-.31)
    feld(f,-.48,.48,.5,.9,-.006,'honey')
    feld(f,-.48,.48,1.2,1.62,-.006,'cool')
    for i in range(3):
        u = -.6+.6*i
        q.add([(u-.27,-.55,2.34),(u+.27,-.55,2.34),(u,-.55,2.86),(u-.27,.55,2.34),(u+.27,.55,2.34),(u,.55,2.86)],
              [(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5)],'Bibliothek' if i == 1 else 'cool')
    p.draw('Stadthaus',0,0,0)
    plots.reserve(x+.3,d,3.2,2.6,fixed=True)


rathaus()
pyramide()
stadthaus()


# --- Rows of houses behind the wall ----------------------------------------------------------

group('15  •  Altstadt')
PUTZ = 'Putz weiß','Putz creme','Putz gelb','Putz rosa','Putz grün','Putz ocker','Putz creme','Putz blau'
HELL = 'Putz weiß','Putz creme','Putz creme','Putz weiß','Putz gelb'
EICHE = 'Eiche','Eiche braun','Eiche rot','Eiche','Eiche grau'
BRÜCKE = 8.7                                  # the head of the Herd bridge


def zeile(name,x0,x1,off,seed,*,k=.66,breite=(1.15,1.6),tiefe=(1.7,2.1),stock=(3,3,4),holz=.55,quer=.6,fein=True,niedrig=(),frei=()):
    """Houses side by side along the wall, off metres behind its foot. frei leaves gaps, niedrig keeps some of them low."""
    r,p,x,ziegel,wand = Random(seed),city_parts(),x0,None,None
    while x < x1-.7:
        w = r.uniform(*breite)
        w = x1-x if x+w > x1-.8 else w
        m = x+w/2
        zu = [b for a,b in frei if a < x+w and x < b]
        if zu:
            x = max(x+.05,max(zu) if any(a <= x+.6 for a,b in frei if a < x+w and x < b) else x+.05)
            continue
        a,l = atan2(float(kai(m+.4)-kai(m-.4)),.8),r.uniform(*tiefe)
        d = float(kai(m))+off+l/2+r.uniform(0,.14)
        n = 2 if any(u < m < v for u,v in niedrig) else r.choice(stock)
        ziegel = r.choice([z for z in ZIEGEL if z != ziegel])
        balken_ = r.choice(EICHE) if r.random() < holz else None
        wand = r.choice([z for z in (HELL if balken_ else PUTZ) if z != wand])
        giebel = r.random() < quer
        if plots.reserve(m,d,w-.06,l-.1,a):
            haus(p,m,d,boden(m,d)-.03,a,w-.03,l,n,k=k*r.uniform(.96,1.05),holz=balken_,wand=wand,ziegel=ziegel,front=giebel,
                 walm=r.choice((0.,0.,.35)),gauben=0 if giebel else r.choice((2,3)),muster=r.choice((0,1,2)),blumen=.3,fein=fein,
                 first=(w if giebel else l)/k*r.uniform(.58,.76),laden=r.choice((None,None,'5f7d5a','8a4436')))
        x += w+.02
    p.draw(name,0,0,0)


tor = (BRÜCKE-1.1,BRÜCKE+1.1)
zeile('Häuser an der Mauer 1',XA+.05,-.2,1.12,41,niedrig=((-4.3,-.3),),frei=((TURM-.75,TURM+.75),))
zeile('Häuser an der Mauer 2',-.18,7.55,1.12,7)
zeile('Häuser an der Mauer 3',9.85,28.,1.12,19,frei=((16.2,18.4),))
zeile('Zweite Reihe 1',.5,7.7,4.,23,k=.68,fein=False,stock=(3,4),tiefe=(1.7,2.))
zeile('Zweite Reihe 2',9.9,27.,4.,29,k=.68,fein=False,stock=(3,4),tiefe=(1.7,2.),frei=((16.,18.6),))


# --- The fishermen's quarter -----------------------------------------------------------------

group('16  •  Fischerviertel')


def schief(b,x,d,nach_x,nach_d,bauch=0.):
    """Push a house at (x, d) out of plumb, by so many metres for each metre of height."""
    b.vs = [(u+(z-.42)*nach_x+bauch*sin(1.7*(z-.42)),v+(z-.42)*nach_d,z) for u,v,z in b.vs]


def fischerviertel():
    # x, metres behind the quay, turn, width, length, storeys, timber, wall, gable to the river, lean, pattern
    for i,(x,t,a,w,l,n,holz,wand,front,lx,ld,muster) in enumerate((
            (-7.68,.5,.1,1.36,2.1,3,'Eiche','Putz weiß',True,-.13,-.06,1),
            (-11.35,.42,.13,1.7,2.1,3,'Eiche rot','Putz creme',True,.08,-.05,2),
            (-13.15,.5,.16,1.55,1.9,2,'Eiche braun','Putz gelb',False,-.04,0.,0),
            (-14.95,.36,.14,1.75,2.2,4,'Eiche','Putz weiß',True,-.04,-.05,1),
            (-16.75,.5,.2,1.6,2.,3,None,'Putz rosa',True,-.02,0.,0),
            (-18.45,.44,.2,1.6,2.,3,'Eiche grau','Putz creme',True,.04,-.02,2),
            (-20.2,.5,.2,1.7,2.1,2,'Eiche braun','Putz weiß',False,0.,0.,1),
            (-22.05,.4,.22,1.75,2.1,4,'Eiche rot','Putz weiß',True,-.03,-.02,0),
            (-24.,.5,.24,1.8,2.1,3,'Eiche','Putz gelb',True,.02,0.,2),
            (-26.,.5,.24,1.8,2.1,3,None,'Putz creme',False,0.,0.,0))):
        p,d = city_parts(),float(kai(x))+t+l/2
        haus(p,x,d,boden(x,d)-.02,a,w,l,n,k=.68,holz=holz,wand=wand,ziegel=ZIEGEL[(2*i+1)%6],front=front,muster=muster,blumen=.75,
             first=(w if front else l)/.68*(.74 if front else .6),gauben=0 if front else 2,laden=('5f7d5a' if i in (1,4) else None),keller=1.2)
        schief(p,x,d,lx,ld,.02 if holz else 0.)
        p.draw(f'Fischerhaus {i+1}',0,0,0)
        plots.reserve(x,d,w,l,a,fixed=True)
    r = Random(8)
    for i,(x,d,a,w,l,n) in enumerate(((-7.75,3.7,.3,1.7,1.9,3),(-12.,5.,.4,1.8,2.,4),(-14.3,4.1,.2,1.9,2.,3),(-16.5,3.5,.1,1.8,2.,4),(-18.7,2.9,.25,1.9,2.,3),
                                      (-20.9,2.4,.2,1.8,2.,4),(-23.2,1.7,.2,1.9,2.,3),(-25.6,1.2,.2,1.9,2.,4),(-10.6,8.2,.5,2.,1.8,3),(-8.7,6.3,.35,1.7,1.8,3))):
        p = city_parts()
        haus(p,x,d,boden(x,d)-.02,a,w,l,n,k=.68,holz=r.choice((*EICHE,None)),wand=r.choice(HELL),ziegel=ZIEGEL[i%6],front=i%3 != 1,muster=i%3,blumen=.2,
             fein=False,gauben=2 if i%3 == 1 else 0,first=(w if i%3 != 1 else l)/.68*.66)
        p.draw(f'Hinterhaus {i+1}',0,0,0)
        plots.reserve(x,d,w,l,a,fixed=True)
    # The Oath House behind them, large and pale with a curved gable.
    p,x,d = city_parts(),-13.6,7.
    q = Lage(p,x,d,boden(x,d),.12)
    q.block(0,0,1.,2.6,2.8,2.4,'Putz weiß')
    dach(Lage(q,0,.1,0,pi/2),2.7,2.6,2.2,1.5,'Ziegel 3',None,ort=0.)
    f = Lage(q,0,-1.414)
    stufengiebel(f,2.7,2.16,1.64,.16,'Putz weiß',6)
    for j in range(3):
        for i in range(5):
            fenster(f,(i-2)*.48,-.004,.2+.68*j,.22,.4,'b9a98a')
    for u in (-.4,.4):
        fenster(f,u,-.004,2.36,.2,.34,'b9a98a')
    f.face([(.17*cos(i*pi/8),-.02,3.02+.17*sin(i*pi/8)) for i in range(16)],'Lack weiß')
    p.draw('Schwörhaus',0,0,0)
    plots.reserve(x,d,2.9,3.1,fixed=True)
    # A little bridge over the Blau, with flower boxes on its rail.
    p = city_parts()
    q = Lage(p,-9.86,2.3,.5,.16)
    for i in range(8):
        a,b = -1.1+2.2*i/8,-1.1+2.2*(i+1)/8
        z0,z1 = .34*cos(1.35*a),.34*cos(1.35*b)
        q.add([(a,-.3,z0),(b,-.3,z1),(b,.3,z1),(a,.3,z0)],[(0,1,2,3)],'Platten')
        for v,s in ((-.3,1),(.3,-1)):
            q.face([(a,v,z0-.13),(b,v,z1-.13),(b,v,z1+.22),(a,v,z0+.22)][::s],'Mauerziegel')
            q.face([(a,v+s*.07,z0-.13),(b,v+s*.07,z1-.13),(b,v+s*.07,z1+.22),(a,v+s*.07,z0+.22)][::-s],'Mauerziegel')
            q.add([(a,v-s*.02,z0+.22),(b,v-s*.02,z1+.22),(b,v+s*.09,z1+.22),(a,v+s*.09,z0+.22)],[(0,1,2,3)[::s]],'Mauerstein')
        q.face([(a,.3,z0-.13),(b,.3,z1-.13),(b,-.3,z1-.13),(a,-.3,z0-.13)],'Mauerziegel')
    for i in range(18):
        a = -.95+1.9*i/17
        q.block(a,-.27,.34*cos(1.35*a)+.27,.09,.1,.1,('d8303c','e2485a','5d8a45')[i%3])
    p.draw('Blaubrücke',0,0,0)


fischerviertel()


# --- The Herd bridge and the Goose Tower -----------------------------------------------------

group('17  •  Herdbrücke')
BA,BB = (BRÜCKE,float(kai(BRÜCKE))+.1),(BRÜCKE+17.2,-28.6)
BL,BW,BB_ = hypot(BB[0]-BA[0],BB[1]-BA[1]),atan2(BB[1]-BA[1],BB[0]-BA[0]),1.7
fahrbahn = lambda u:GANG+.02+.3*sin(pi*min(1.,max(0.,u/BL)))


def herdbruecke():
    """Four flat arches of pale stone, with people at the rail and flags between them."""
    p,r = city_parts(),Random(77)
    q = Lage(p,*BA,0.,BW)
    n,dick = 4,.8
    weite = (BL-(n-1)*dick)/n
    for i in range(n):
        u0 = i*(weite+dick)
        way = [(u0+weite*j/14,.16+1.02*sin(pi*j/14)**.62) for j in range(15)]
        for (a,b),(c,e) in zip(way,way[1:]):
            for s,v in ((1,-BB_/2),(-1,BB_/2)):
                q.face([(a,v,b),(c,v,e),(c,v,fahrbahn(c)),(a,v,fahrbahn(a))][::s],'Mauerstein')
                q.face([(a,v-s*.03,b),(c,v-s*.03,e),(c,v-s*.03,e+.13),(a,v-s*.03,b+.13)][::s],'Gesims')
            q.face([(a,BB_/2,b),(c,BB_/2,e),(c,-BB_/2,e),(a,-BB_/2,b)],'Mauerstein')
        if i:
            c = u0-dick/2
            q.block(c,0,(fahrbahn(c)-.55)/2,dick,BB_,fahrbahn(c)+.45,'Mauerstein')
            rings(q,[[(c-dick/2,-BB_/2+.01,z),(c,-BB_/2-t,z),(c+dick/2,-BB_/2+.01,z)] for z,t in ((-.5,.5),(.62,.5),(.95,.06))],'Mauerstein')
    N = 40
    for i in range(N):
        a,c = BL*i/N,BL*(i+1)/N
        q.face([(a,-BB_/2,fahrbahn(a)),(c,-BB_/2,fahrbahn(c)),(c,BB_/2,fahrbahn(c)),(a,BB_/2,fahrbahn(a))],'Platten')
        for s in (-1,1):
            v = s*(BB_/2-.03)
            z0,z1 = fahrbahn(a),fahrbahn(c)
            for y,t in ((v-.07,1),(v+.07,-1)):
                q.face([(a,y,z0-.1),(c,y,z1-.1),(c,y,z1+.2),(a,y,z0+.2)][::t],'Mauerstein')
            q.face([(a,v-.1,z0+.2),(c,v-.1,z1+.2),(c,v+.1,z1+.2),(a,v+.1,z0+.2)],'Gesims')
            q.face([(a,v-.1,z0+.14),(c,v-.1,z1+.14),(c,v-.1,z1+.2),(a,v-.1,z0+.2)],'Gesims')
    for i in range(70):
        u = BL*(i+r.random())/70
        v = r.choice((-BB_/2+.24,-BB_/2+.24,BB_/2-.24,r.uniform(-.4,.4)))
        mensch(q,u,v,fahrbahn(u),.36*r.uniform(.8,1.06)*(1+.35*u/BL),r,hut=r.choice((None,None,'Stroh')),a=0.)
    p.draw('Herdbrücke',0,0,0)
    for i,u in enumerate((1.2,5.6,10.,14.6,19.4,24.4)):
        x,d,z = q.punkt(u,-BB_/2+.03,fahrbahn(u)+.18)
        fahne(x,d,z,1.7,.66,(('Lack schwarz','Lack weiß'),('Lack schwarz','Gold'),('Lack rot','Lack weiß'))[i%3],a=.12,lang=1.35)
        laterne(*q.punkt(u+2.1,-BB_/2+.03)[:2],fahrbahn(u+2.1)+.18,.9)


herdbruecke()


def gaensturm():
    """The Goose Tower, a square gate of brick under a slender roof."""
    b,w = city_parts(),1.24
    b.block(0,0,1.7,w,w,3.6,'Turmziegel')
    for z in (1.9,2.7,3.5):
        b.block(0,0,z,w+.08,w+.08,.07,'Mauerstein')
    for a in (0.,-pi/2,pi/2):
        f = Wand(b,0,0,a,w/2)
        for s in (-1,1):
            for j in range(17):
                f.bar(s*(w/2-.06-.02*(j%2)),.1+.195*j,.12+.04*(j%2),.15,.014,'Mauerstein')
        for z in (2.1,2.95):
            for u in (-.27,.27):
                f.raised(rund(u,z,.22,.36,4),.02,'Mauerstein')
                f.flat(rund(u,z+.03,.14,.3,4),.028,los.choice(('honey','smoke','amber')))
        f.raised([(-.3,3.52),(.3,3.52),(.3,3.8),(0,4.12),(-.3,3.8)],.03,'Turmziegel',-.4)
        f.flat(rund(0,3.6,.2,.3,4),.036,'smoke')
    lathe(b,0,0,[(3.54,.96),(3.62,.96),(4.1,.62),(6.1,.03)],'Ziegel 2',4,pi/4)
    lathe(b,0,0,[(6.04,.04),(6.14,.08),(6.22,.02),(6.5,.01)],'Gold',6)
    x = 17.3
    d = float(kai(x))+1.9
    b.draw('Gänsturm',x,d,boden(x,d),.14)
    plots.reserve(x,d,1.7,1.7,fixed=True)


gaensturm()


# --- The town up to the hills ------------------------------------------------------------------

group('18  •  Ulm')
for x,d,h,arten,a,m in ((8.6,9.4,3.3,dict(head='onion',wall='cream',roof='redtile'),1.1,1.),(12.6,28.,3.4,dict(head='needle',wall='redbrick',roof='slate'),.9,1.),
                        (20.5,42.,2.5,dict(spires=2,head='helm',wall='stone',roof='redtile'),.5,1.),(-16.8,24.,2.6,dict(head='helm',wall='cream',roof='redtile'),-.9,1.)):
    stadt.put(bd.church(h,**arten),x,d,a,flood=.12)


def frei(x,d):
    """Where the far city may stand."""
    return d > float(kai(x))+(6.1 if x > XA else 5.4) and float(blau(x,d)) > .9


def arten(x,d):
    r = stadt.rng.random()
    if d < 26.:
        return 'old' if r < .82 else 'quarter' if r < .94 else 'park'
    if d < 46.:
        return 'quarter' if r < .62 else 'villas' if r < .86 else 'park'
    if d < 70.:
        return 'villas' if r < .6 else 'quarter' if r < .74 else 'copse' if r < .88 else 'field'
    return 'field' if r < .4 else 'copse' if r < .66 else 'villas' if r < .9 else 'village'


stadt.fill(arten,where=frei,fit=True,drape=True,lamps=0,leafy=.95,walls=('efe2c6','e8cfa4','f1e9da','dcb896','e2d7bd','cfae8e'),
           roofs=('a4523c','8a4a37','a8674c','74483a','96543f','7f6353'),trees=('48683a','65813f','3a5a34','7f9049'))
stadt.stats()


# --- Horizon ------------------------------------------------------------------------------------

group('19  •  Schwäbische Alb')
bd.hills('Hochfläche fern',[(-31,.95),(-24,1.2),(-17,1.05),(-10,1.34),(-4,1.16),(2,1.28),(8,1.06),(14,1.32),(21,1.14),(31,.98)],d=214.,foot=.447,haze=.76,detail=.6)
bd.hills('Hochfläche mitte',[(-31,1.2),(-26,.96),(-19,1.3),(-13,1.04),(-6,1.22),(1,1.),(7,1.24),(13,.94),(19,1.26),(26,1.06),(31,1.2)],d=192.,foot=.453,haze=.58,detail=.6)
bd.hills('Alb',[(-31,1.1),(-25,1.36),(-18,1.12),(-11,1.26),(-5,1.),(1,1.16),(7,1.42),(14,1.12),(21,1.34),(31,1.14)],d=170.,foot=.461,haze=.4,lights=30,detail=.7)
heide = bd.mountains('Wacholderheide',[(-31,1.5),(-26,1.7),(-21.6,1.56),(-18.4,.9),(-15.6,1.4),(-12.,1.24),(-8,.7),(-3,.5),(4,.6),(12,1.),(17,1.36),(22,1.2),(31,1.5)],
                      d=150.,foot=.469,haze=.27,rugged=.5,rock=('c9c4b2','8f8b7c'),cover=('5f7550','7f9159'),treeline=.92,seed=4,detail=.8)
michel = bd.hills('Michelsberg',[(-31,.9),(-22,1.),(-15,1.16),(-12.4,1.5),(-9.4,1.6),(-6.6,1.84),(-4.2,1.96),(-1.8,1.8),(1.4,1.4),(5.,1.3),(9.4,1.5),(14,1.2),(19,1.1),(24.,1.36),(31,1.2)],
                  d=128.,foot=.479,haze=.2,woods=('4a653f','7f9355'),lights=40,detail=.9)


def wilhelmsburg():
    """The fortress on the Michelsberg: a long keep of pale limestone, four storeys high, with round towers at its corners, above its outworks."""
    b,m,r = city_parts(),'cfc2a4',Random(4)
    b.block(0,0,.42,6.2,.9,1.1,m)
    for z in (.3,.62,.95):
        b.block(0,-.01,z,6.24,.93,.03,'e2d8bd')
    for s in (-1,1):
        lathe(b,s*3.2,0,[(-.2,.56),(1.12,.56)],m,12)
        lathe(b,s*3.2,0,[(1.12,.64),(1.42,.08)],'5f514a',12)
        for j in range(3):
            for k in (-1,0,1):
                Wand(b,s*3.2,0,.62*k,.545).flat(rund(0,.06+.32*j,.12,.18,3),0.,'4d423c')
    b.add([(-3.1,-.56,1.),(3.1,-.56,1.),(2.9,0,1.32),(-2.9,0,1.32)],[(0,1,2,3)],'5f514a')
    for j in range(3):
        for i in range(22):
            Wand(b,0,0,0,.46).flat(rund(-2.6+5.2*(i+.5)/22,.06+.32*j,.12,.18,3),0.,'4d423c')
    for i in range(6):
        b.block(-2.2+.88*i,-.2,1.3,.1,.1,.3,'9a6f52')
    b.block(0,-1.4,-.14,8.4,.3,.36,'bdb092')
    for i in range(190):                                 # the trees on its glacis
        x,h,y = r.uniform(-6.4,6.4),r.uniform(.2,.44),r.uniform(-3.6,-1.7)
        z = .16*(y+1.7)-.34
        lathe(b,x,y,[(z-.3,.62*h),(z+.2*h,.66*h),(z+.55*h,.6*h),(z+.85*h,.36*h),(z+h,.08*h)],r.choice(('4a653f','587547','3d5838','6c8650','527044')),8,r.random())
    return b


def felsen():
    """Low bands of pale limestone along the edge of the plateau, with juniper below them."""
    b,r = city_parts(),Random(21)
    for u0,u1,t in ((-26.4,-24.8,.1),(-23.6,-22.6,.16),(16.2,17.8,.1),(19.4,20.2,.2)):
        for i in range(round(7*(u1-u0))):
            x,d,z = heide.slope(u0+(u1-u0)*(i+r.random())/round(7*(u1-u0)),t+r.uniform(-.03,.05))
            w,h = r.uniform(.18,.34),r.uniform(.16,.42)
            lathe(b,x,d-.3,[(z-.3,1.1*w),(z+.7*h,w),(z+h,.6*w)],r.choice(('bdb39b','aba18a','c8bfa8')),6,r.uniform(0,6),stretch=.6)
    for i in range(130):
        x,d,z = heide.slope(r.choice((r.uniform(-27.,-21.),r.uniform(-17.4,-11.4),r.uniform(12.6,21.))),r.uniform(.12,.62))
        h = r.uniform(.24,.5)
        lathe(b,x,d-.4,[(z-.1,.26*h),(z+.4*h,.3*h),(z+h,.03*h)],r.choice(('41593c','4d6844')),5)
    return b


bd.put(felsen(),'Felsen',0,0,0,haze=.3,paint=True)
x,d,z = michel.crest(-4.3)
bd.put(wilhelmsburg(),'Wilhelmsburg',x,d-.6,z-.03,haze=.2,paint=True,flood=.12)


def universitaet():
    b,r = city_parts(),Random(6)
    for i in range(9):
        x,h = -3.6+.9*i,r.uniform(.3,.72)
        b.block(x,r.uniform(-.4,.4),h/2-.1,r.uniform(.6,1.),.6,h+.2,('f2f0ea','e2e4e4','cfd8dc')[i%3])
        for j in range(max(1,round(h/.16))):
            b.block(x,-.55,.06+.15*j,.5,.02,.05,'6f8795')
    return b


def kleingaerten():
    """Allotments on the slope of the hill: huts, hedges and beds."""
    b,r = city_parts(),Random(14)
    for i in range(120):
        u,t = r.choice((r.uniform(4.6,12.6),r.uniform(-12.6,-8.),r.uniform(16.,23.))),r.uniform(.3,.72)
        x,d,z = michel.slope(u,t)
        if i%3 == 0:
            b.block(x,d-.3,z+.18,.5,.4,.4,r.choice(('e9dcc0','c98a5c','8fae9c','d9b86a')))
            b.add([(x-.32,d-.56,z+.36),(x+.32,d-.56,z+.36),(x+.32,d-.3,z+.58),(x-.32,d-.3,z+.58)],[(0,1,2,3)],r.choice(('9a4e3a','6b5a50')))
        else:
            h = r.uniform(.3,.6)
            lathe(b,x,d-.3,[(z-.1,.4*h),(z+.4*h,.6*h),(z+.95*h,.1*h)],r.choice(('5d7f45','7f9a4e','486a3a','b9a94e')),6)
    return b


bd.put(kleingaerten(),'Kleingärten',0,0,0,haze=.2,paint=True)
x,d,z = michel.crest(-10.4)
bd.put(universitaet(),'Universität',x,d-.4,z-.06,haze=.24,paint=True)
x,d,z = heide.slope(-18.8,.42)
bd.put(bd.church(1.9,spires=2,head='onion',wall='cream',roof='redtile'),'Kloster',x,d-.5,z-.06,.5,haze=.27,paint=True)
b = city_parts()
b.block(0,0,.24,3.,.5,.6,'efe4cc')
b.add([(-1.56,-.32,.53),(1.56,-.32,.53),(1.5,0,.86),(-1.5,0,.86)],[(0,1,2,3)],'a4523c')
bd.put(b,'Klosterflügel',x+1.7,d-.8,z-.08,.1,haze=.27,paint=True)
for u,h in ((5.4,1.7),(7.2,1.8),(9.,1.7),(13.4,1.6),(16.2,1.7)):
    x,d,z = heide.crest(u)
    bd.put(bd.turbine(h,angle=.4+u),f'Windrad {u}',x,d+.4,z-.12,haze=.34,paint=True)


# --- The parade on the river -------------------------------------------------------------------

group('20  •  Nabada')
wasser = Random(1811)
belegt = bd.Plots()


def haut(b,rows,m,offen=False):
    """Skin over rows of rings, with corners shared so that it can be shaded smoothly. m may be a function of (row, sine)."""
    unten,n = b,len(rows[0])
    while isinstance(unten,Lage):
        unten = unten.into
    k = len(unten.vs)
    unten.vs.extend(b.punkt(*p) for row in rows for p in row)
    fs = [((j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i),(j,sin(2*pi*(i+1)/n))) for j in range(len(rows)-1) for i in range(n)]
    if not offen:
        fs += [(tuple(range(n))[::-1],(0,0.)),(tuple(range((len(rows)-1)*n,len(rows)*n)),(len(rows)-1,0.))]
    for f,ort in fs:
        ton = m(*ort) if callable(m) else m
        unten.fs.append(tuple(k+i for i in f))
        unten.ids.append(unten.slots.setdefault(ton,len(unten.slots)))


def schlauch(b,way,r,m,n=10):
    """A round tube through points in space. r is its radius at each of them."""
    way,rows,side = [Vector(p) for p in way],[],Vector((0,1,0))
    for i,p in enumerate(way):
        t = (way[min(i+1,len(way)-1)]-way[max(i-1,0)]).normalized()
        other = t.cross(side).normalized()
        side = other.cross(t)
        rows.append([tuple(p+(side*cos(a)+other*sin(a))*r[i]) for a in (2*pi*k/n for k in range(n))])
    haut(b,rows,m)


def leib(b,way,m,n=14,v=0.):
    """A rounded body from tail to head: (u, z, half width, half height). m is a material or a function of (row, sine)."""
    rows = []
    for (u,z,w,h),p,q in zip(way,[way[0],*way],[*way[1:],way[-1]]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        tu,tz = (q[0]-p[0])/l,(q[1]-p[1])/l
        rows.append([(u-h*sin(t)*tz,v+w*cos(t),z+h*sin(t)*tu) for t in (2*pi*(i+.5)/n for i in range(n))])
    haut(b,rows,m)


def kugel(b,u,v,z,rx,ry,rz,m,n=12,k=6):
    lathe(b,u,v,[(z+rz*sin(t),max(.004,rx*cos(t))) for t in (pi*(i/k-.5) for i in range(k+1))],m,n,stretch=ry/rx)


def gischt(b,x,y,a,l,w,z,t=0.):
    """A sliver of foam, 2l long and 2w wide, lying along the direction a. It thins out as t goes to 1."""
    c,s = cos(a),sin(a)
    b.face([(x-l*c,y-l*s,z),(x+w*s,y-w*c,z),(x+l*c,y+l*s,z),(x-w*s,y+w*c,z)],('Schaum','Schaum leicht','Schaum fein')[min(2,int(3*t))])


kiel = city_parts()


def kielwasser(x,d,a,l,w,k=1.):
    """Ripples along both sides of a boat of l x w, and its wake."""
    r = Random(round(x*31+d*17))
    for i in range(round(9+4*l)):
        t = r.random()
        for s in (-1,1):
            u,v = l*(.5-1.35*t),s*w*(.5+.45*t*t)+s*.05
            gischt(kiel,*dreh(x,d,a,u,v),a-s*.16*t,k*.24*(1.2-.6*t),k*.026,.018+.0007*i,.2+.8*t)


def floss(q,l,w,fass='Lack blau',m=('Holz','Holz hell')):
    """A deck of planks on two rows of barrels."""
    n = round(l/.24)
    for i in range(n):
        q.block(-l/2+l*(i+.5)/n,0,.16-.004*(i%2),l/n-.012,w,.05,m[i%2])
    for v in (-.36*w,.36*w):
        for i in range(round(l/.62)):
            u = -l/2+l*(i+.5)/round(l/.62)
            q.tube((u-.27,v,.03),(u+.27,v,.03),.12,fass,n=8)


def paddel(b,x,d,z,h,a,s=1):
    """A paddle beside somebody who stands or sits at (x, d) and looks along a."""
    p,q = (*dreh(x,d,a,.12*h,s*.1*h),z+.62*h),(*dreh(x,d,a,.3*h,s*.42*h),z-.12*h)
    b.tube(p,q,.018*h,'Holz hell',n=4)
    b.block(q[0],q[1],q[2]+.05*h,.1*h,.1*h,.18*h,'Lack gelb')


def wimpel(b,p,q,n=9,s=.16,durch=.2):
    """Bunting between two points."""
    at = lambda t:tuple(a+(b_-a)*t-(4*durch*t*(1-t) if i == 2 else 0.) for i,(a,b_) in enumerate(zip(p,q)))
    for i in range(n):
        a,c = at(i/n),at((i+.86)/n)
        m = tuple((e+f)/2-(s if j == 2 else 0.) for j,(e,f) in enumerate(zip(a,c)))
        b.face([a,m,c],KOSTÜM[i%len(KOSTÜM)])
        b.face([c,m,a],KOSTÜM[i%len(KOSTÜM)])
        b.tube(a,at((i+1)/n),.006,'Lack weiß',n=3)


def lampions(b,p,q,n=9,durch=0.,k=.05):
    """A string of small lanterns that glow after dark."""
    for i in range(n+1):
        t = i/n
        u,v,w = [a+(c-a)*t for a,c in zip(p,q)]
        b.block(u,v,w-4*durch*t*(1-t),k,k,1.3*k,'Licht')


def rumpf(q,L,B,h=.42,sprung=.5,ende=.4,n=30,farben=('Lack schwarz','Lack weiß'),schräg=1.4,rand='Holz dunkel'):
    """A flat wooden hull of half length L and half width B with raised ends, painted in slanting stripes."""
    t_ = lambda u:max(0.,(abs(u)/L-.42)/.58)**1.8
    weit = lambda u:B*(1-(1-ende)*t_(u))
    tief = lambda u:-.12+.8*sprung*t_(u)
    hoch = lambda u:h+sprung*t_(u)
    halt = lambda u:min(L,max(-L,u))
    wand = lambda u,t,s,o=0.:(u,s*(weit(u)*(.86+.14*t)-o),tief(u)+(hoch(u)-tief(u))*t)
    for s in (-1,1):
        for i in range(-3,n+1):
            for j in range(4):
                t0,t1 = j/4,(j+1)/4
                a,b,c,e = [halt(-L+2*L*(i+k+schräg*t)/n) for k,t in ((0,t0),(1,t0),(1,t1),(0,t1))]
                if b-a+c-e > 1e-4:
                    v = [wand(a,t0,s),wand(b,t0,s),wand(c,t1,s),wand(e,t1,s)]
                    if b-a < 1e-4:
                        v = v[1:]
                    elif c-e < 1e-4:
                        v = v[:3]
                    q.face(v[::-s],farben[i%len(farben)])
        for i in range(n):
            a,b = -L+2*L*i/n,-L+2*L*(i+1)/n
            q.face([wand(a,.3,s,.05),wand(b,.3,s,.05),wand(b,1.,s,.05),wand(a,1.,s,.05)][::s],'Holz')
            q.face([wand(a,1.,s,-.02),wand(b,1.,s,-.02),wand(b,1.,s,.06),wand(a,1.,s,.06)][::-s],rand)
    for i in range(n):
        a,b = -L+2*L*i/n,-L+2*L*(i+1)/n
        q.face([wand(a,.3,-1),wand(b,.3,-1),wand(b,.3,1),wand(a,.3,1)],'Holz hell' if i%2 else 'Holz')
    for s in (-1,1):
        q.face([wand(s*L,0.,-s),wand(s*L,0.,s),wand(s*L,1.,s),wand(s*L,1.,-s)],farben[0])
        q.face([wand(s*L-s*.01,.3,s),wand(s*L-s*.01,.3,-s),wand(s*L-s*.01,1.,-s),wand(s*L-s*.01,1.,s)],'Holz')
    return weit,hoch,lambda u:tief(u)+(hoch(u)-tief(u))*.3


def zeichne(p,name,weich_=False):
    ob = p.draw(name,0,0,0)
    if weich_:
        ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return ob


def schachtel():
    """The river boat of the Ulm skippers: slanting stripes, a cabin amidships, long sweeps at bow and stern."""
    p,r,(x,d,a) = city_parts(),Random(5),(-.1,-22.4,.07)
    q,h = Lage(p,x,d,0.,a),mass(-22.)
    weit,hoch,deck = rumpf(q,4.3,.92,.5,.62,.42,34)
    z = deck(0.)
    for v,s in ((-.56,1),(.56,-1)):                                  # the cabin
        q.face([(-1.6,v,z),(1.4,v,z),(1.4,v,1.16),(-1.6,v,1.16)][::s],'Holz hell')
        for i in range(13):
            feld(Lage(q,0,v,0,0 if s > 0 else pi),-1.5+3.*i/13-.012,-1.5+3.*i/13+.012,z,1.16,-.006,'Holz dunkel')
        f = Lage(q,-.1,v,0,0 if s > 0 else pi)
        for u in (-1.05,-.35,.35,1.05):
            fenster(f,u,-.008,.66,.26,.26,'Lack weiß',glas='honey')
            kasten(f,u,-.006,.62,.34)
    for u,s in ((-1.6,-1),(1.4,1)):
        q.face([(u,-.56,z),(u,.56,z),(u,.56,1.16),(u,0,1.5),(u,-.56,1.16)][::s],'Holz')
        feld(Lage(q,u,0,0,s*pi/2),-.16,.16,z,.98,-.008,'Holz dunkel')
    for s in (-1,1):
        q.face([(-1.8,s*.72,1.07),(1.6,s*.72,1.07),(1.6,0,1.53),(-1.8,0,1.53)][::-s],'Schindeln')
        q.face([(-1.8,s*.72,1.02),(1.6,s*.72,1.02),(1.6,s*.72,1.07),(-1.8,s*.72,1.07)][::-s],'Holz dunkel')
    q.block(-.1,0,1.54,3.4,.1,.05,'Holz dunkel')
    for u in (-3.5,-2.9,2.7,3.3):                                    # the sweeps and their crews
        s = -1 if u < 0 else 1
        z = deck(u)
        mensch(q,u,.16*(1 if abs(u) > 3. else -1),z,h,r,'Lack weiß','Lack schwarz',pi/2,0)
    for u,v,s in ((-3.2,-.1,-1),(3.,.1,1)):
        q.tube((u-s*.9,v,1.34),(u+s*3.6,v-.9,-.04),.034,'Holz hell',n=6)
        q.face([(u+s*3.0,v-.62,.12),(u+s*3.05,v-.92,.12),(u+s*4.,v-1.12,-.03),(u+s*3.95,v-.82,-.03)][::s],'Holz')
        q.face([(u+s*3.0,v-.62,.12),(u+s*3.05,v-.92,.12),(u+s*4.,v-1.12,-.03),(u+s*3.95,v-.82,-.03)][::-s],'Holz')
        q.vertical(u+s*.8,v-.2,deck(u),1.12,.03,'Holz dunkel',n=5)
    for i in range(9):
        u = (-2.4,-2.1,1.75,2.05,2.35,-2.55,-1.95,1.9,2.2)[i]
        mensch(q,u,(-.42,.4)[i%2],deck(u),h*r.uniform(.86,1.02),r,r.choice(KOSTÜM),'Stroh')
    for i in range(5):
        sitzen(q,-1.2+.55*i,-.1,1.52,-pi/2,h,r,r.choice(KOSTÜM),'Stroh')
    for a_,b_,n in (((-4.,.02,2.15),(-1.86,0.,1.66),7),((1.66,0.,1.66),(4.,.02,2.15),7),((-1.76,-.75,1.),(1.56,-.75,1.),12)):
        lampions(q,a_,b_,n,.12 if n < 9 else 0.)
    p.draw('Ulmer Schachtel',0,0,0)
    for u,farben in ((-4.1,('Lack schwarz','Lack weiß')),(4.1,('Lack schwarz','Lack weiß'))):
        X,D,Z = q.punkt(u,.1,deck(u))
        fahne(X,D,Z,1.75,.5,farben,.1)
    kielwasser(x,d,a,9.2,1.9)
    belegt.reserve(x,d,10.8,2.9,a,fixed=True)
    return q


surface('Schindeln','8d6a48',.85,texture=('5f4530',(3.,3.,3.),.01))
city_bond(material('Schindeln'),course=.075)
schachtel()


def drache():
    """A painted dragon on barrels, with paddlers in fancy dress between its humps."""
    p,g,r,(x,d,a) = city_parts(),city_parts(),Random(15),(4.7,-13.6,-.05)
    q,o,h = Lage(p,x,d,0.,a),Lage(g,x,d,0.,a),mass(-13.6)
    schuppen = lambda j,s:'e8c14a' if s < -.35 else '43995a'
    floss(q,5.2,1.7,'Lack rot')
    leib(o,[(-3.3,.9,.03,.03),(-3.,.66,.08,.08),(-2.6,.42,.16,.17),(-2.1,.36,.24,.25),(-1.6,.55,.31,.32),(-1.1,.74,.37,.38),(-.6,.62,.42,.42),(-.1,.56,.46,.46),
            (.5,.72,.48,.48),(1.05,.98,.43,.44),(1.45,1.34,.33,.35),(1.7,1.74,.26,.28),(1.86,2.08,.24,.27),(2.06,2.34,.24,.25),(2.3,2.42,.22,.22)],schuppen,18)
    leib(o,[(1.98,2.4,.16,.16),(2.2,2.46,.3,.28),(2.5,2.46,.31,.27),(2.8,2.38,.24,.17),(3.12,2.33,.19,.12),(3.3,2.33,.15,.1),(3.38,2.33,.06,.05)],'43995a',16)
    leib(o,[(2.24,2.24,.2,.09),(2.6,2.12,.18,.07),(2.95,2.03,.14,.05),(3.16,2.02,.05,.03)],'e8c14a')
    for s in (-1,1):
        kugel(o,2.52,s*.2,2.7,.11,.1,.12,'Lack weiß',8,5)
        kugel(o,2.6,s*.235,2.71,.05,.05,.06,'Lack schwarz',6,4)
        q.tube((2.2,s*.16,2.66),(1.86,s*.27,3.04),.055,'Lack gelb',.012,n=6)
        for i in range(4):                       # wings of cloth on ribs
            a0,a1 = 2.35-.42*i,2.35-.42*(i+1)
            f0,f1 = [(.35+1.35*cos(t),s*(.42+.55*abs(sin(t))),1.05+1.15*sin(t)) for t in (a0,a1)]
            mitte = ((f0[0]+f1[0])/2-.12*cos(a0),(f0[1]+f1[1])/2,(f0[2]+f1[2])/2-.16)
            for w in ([(.6,s*.36,1.),f0,mitte],[(.6,s*.36,1.),mitte,f1]):
                q.face(w,('Lack orange','Lack gelb')[i%2])
                q.face(w[::-1],('Lack orange','Lack gelb')[i%2])
            q.tube((.6,s*.36,1.),f0,.03,'Lack rot',.012,n=4)
    for i in range(15):                           # the crest
        u,z,w = [np.interp(i/14,(0,.12,.3,.45,.6,.75,.86,1.),v) for v in ((-3.,-2.3,-1.1,-.2,.5,1.2,1.5,1.95),(.72,.6,1.1,1.02,1.18,1.52,1.86,2.62),(.1,.14,.2,.2,.22,.22,.2,.16))]
        q.face([(u-.13,-.02,z-.05),(u+.13,-.02,z-.05),(u-.06,-.02,z+w)],'Lack rot')
        q.face([(u+.13,.02,z-.05),(u-.13,.02,z-.05),(u-.06,.02,z+w)],'Lack rot')
    for i in range(8):
        u,s = -2.2+.62*i,-1 if i%2 else 1
        mensch(q,u,s*.66,.18,h,r,KOSTÜM[i%7],r.choice((None,'Stroh')),0.)
        paddel(q,u,s*.66,.18,h,0.,s)
    lampions(q,(-2.55,-.9,.27),(2.55,-.9,.27),13)
    zeichne(g,'Drache',True)
    p.draw('Drachenfloß',0,0,0)
    kielwasser(x,d,a,5.4,1.8)
    belegt.reserve(x,d,7.2,2.4,a,fixed=True)


def kapelle():
    """A brass band under a striped canopy on a pontoon."""
    p,r,(x,d,a) = city_parts(),Random(25),(-4.9,-12.8,.05)
    q,h = Lage(p,x,d,0.,a),mass(-12.8)*1.04
    floss(q,4.1,2.1,'Lack grün')
    for u in (-1.9,1.9):
        for v in (-.95,.95):
            q.vertical(u,v,.18,1.36,.035,'Lack weiß',n=6)
    n = 14
    for i in range(n):
        a0,a1,m = -2.05+4.1*i/n,-2.05+4.1*(i+1)/n,('Lack rot','Lack weiß')[i%2]
        for s in (-1,1):
            q.face([(a0,s*1.12,1.32),(a1,s*1.12,1.32),(a1,0,1.74),(a0,0,1.74)][::-s],m)
            q.face([(a0,0,1.72),(a1,0,1.72),(a1,s*1.12,1.3),(a0,s*1.12,1.3)][::-s],'Lack weiß')
            q.face([(a0,s*1.125,1.18),(a1,s*1.125,1.18),(a1,s*1.12,1.32),(a0,s*1.12,1.32)][::-s],m)
    for i in range(11):
        u,v = -1.6+.32*i,(-.55,.0,.4)[i%3]
        mensch(q,u,v,.18,h,r,('Lack weiß','c23b2e')[i%2],'2f4a35',0.,0)
        k = v-.14
        if i%4 == 0:                                    # tuba, horn, trumpet, clarinet
            q.tube((u,k,.18+.4*h),(u+.05,k-.02,.18+1.02*h),.035,'Messing',.05,n=6)
            q.tube((u+.05,k-.02,.18+.98*h),(u+.09,k-.04,.18+1.2*h),.05,'Messing',.17,n=8)
        elif i%4 == 1:
            q.tube((u-.06,k,.18+.66*h),(u+.02,k-.2,.18+.56*h),.025,'Messing',.1,n=8)
        elif i%4 == 2:
            q.tube((u,k+.02,.18+.84*h),(u+.02,k-.24,.18+.8*h),.014,'Messing',.06,n=7)
        else:
            q.tube((u,k+.02,.18+.82*h),(u+.02,k-.14,.18+.5*h),.016,'Lack schwarz',.026,n=5)
    q.tube((1.62,-.2,.55),(1.62,.2,.55),.26,'Lack weiß',n=12)
    q.tube((1.62,-.22,.55),(1.62,-.18,.55),.28,'Lack rot',n=12)
    wimpel(q,(-1.95,-1.06,1.24),(1.95,-1.06,1.24),16,.12,.05)
    lampions(q,(-2.02,-1.15,1.16),(2.02,-1.15,1.16),14)
    p.draw('Blaskapelle',0,0,0)
    kielwasser(x,d,a,4.2,2.2)
    belegt.reserve(x,d,4.9,2.9,a,fixed=True)


def stecher(x,d,a,s,farbe):
    """A slim boat with its jouster on the stern, lance upright, in white with a sash."""
    p,r = city_parts(),Random(round(x*7+90))
    q,h = Lage(p,x,d,0.,a),mass(d)
    rumpf(q,2.7,.42,.26,.34,.3,16,(farbe,'Lack weiß'),.9,farbe)
    for i,u in enumerate((-1.1,-.3,.5,1.3)):
        mensch(q,-s*u,0.,.03,h*.94,r,'Lack weiß',None,0.,0)
        paddel(q,-s*u,0.,.03,h*.94,0. if s > 0 else pi,(-1)**i)
    u = -s*2.25
    q.block(u,0,.52,.72,.62,.08,farbe)
    mensch(q,u,0.,.56,h*1.08,r,'Lack weiß','Lack schwarz',pi/2,0)
    q.tube((u-.0,-.13*h,.56+.6*h),(u+.0,.13*h,.56+.6*h),.13*h,farbe,n=8)
    q.tube((u+s*.17,-.06,.5),(u+s*.2,-.06,.5+4.1*h),.03,'Lack weiß',n=6)
    for i in range(7):
        q.tube((u+s*.17,-.06,.7+.52*h*i),(u+s*.18,-.06,.7+.52*h*(i+.45)),.034,farbe,n=6)
    kugel(q,u+s*.2,-.06,.5+4.15*h,.08,.08,.08,farbe,8,4)
    p.draw('Fischerstecher',0,0,0)
    kielwasser(x,d,a,5.4,.9)
    belegt.reserve(x,d,6.4,1.6,a,fixed=True)


def spatz():
    """The sparrow of Ulm with a straw in its beak, as big as a house, on a raft."""
    p,g,r,(x,d,a) = city_parts(),city_parts(),Random(35),(-3.9,-36.2,-.2)
    q,o,h = Lage(p,x,d,0.,a),Lage(g,x,d,.18,a),mass(-36.)
    floss(q,3.4,2.5,'Lack gelb')
    leib(o,[(-1.06,.86,.16,.12),(-.86,.88,.38,.32),(-.46,.92,.6,.56),(.02,1.,.7,.7),(.42,1.2,.63,.66),(.7,1.5,.48,.52),(.84,1.74,.36,.36)],
         lambda j,s:'8a5a36' if s > .25 else 'dccdb2',24)
    leib(o,[(.16,1.95,.1,.1),(.28,1.97,.34,.33),(.52,1.99,.5,.47),(.8,1.98,.52,.48),(1.04,1.94,.42,.39),(1.2,1.91,.24,.22)],
         lambda j,s:'7a4a2c' if s > .42 else '2b2725' if s < -.42 and j > 1 else 'efe6d4',24)
    leib(o,[(1.12,1.96,.17,.11),(1.36,1.92,.11,.08),(1.62,1.85,.02,.015)],'5c5a58')
    leib(o,[(1.12,1.82,.13,.07),(1.34,1.8,.08,.05),(1.52,1.79,.02,.012)],'4a4847')
    leib(o,[(-1.95,.6,.14,.035),(-1.5,.72,.22,.05),(-.95,.88,.26,.09)],'5e3d27')
    for s in (-1,1):
        leib(o,[(-1.5,.74,.02,.03),(-1.1,.82,.06,.17),(-.5,1.,.1,.35),(.0,1.14,.11,.42),(.32,1.26,.07,.3),(.46,1.32,.02,.1)],
             lambda j,s_:'5e3d27' if j < 3 else '7a4a2c',10,s*.66)
        leib(o,[(-.32,.9,.03,.06),(-.02,1.02,.035,.16),(.2,1.14,.03,.2)],'efe6d4',8,s*.755)
        kugel(o,.86,s*.45,2.08,.085,.06,.095,'Lack schwarz',8,5)
        kugel(o,.89,s*.495,2.12,.03,.02,.03,'Lack weiß',6,4)
        for t in (-.16,.16):
            q.tube((-.05,s*.26,.62),(.05+t,s*.27,.2),.05,'c98a4e',.035,n=5)
    for t in (-.03,.0,.035):
        q.tube((.72,.66,1.86+t),(2.18,-.72,2.26+1.4*t),.026,'Stroh',.02,n=5)
    for i,(u,v) in enumerate(((-1.4,-.95),(-.7,-1.),(.75,-1.),(1.45,-.8),(1.5,.5),(-1.45,.8))):
        mensch(q,u,v,.18,h,r,KOSTÜM[(2*i+1)%9],'Stroh',0.)
        if i%2:
            paddel(q,u,v,.18,h,0.,-1 if v < 0 else 1)
    lampions(q,(-1.66,-1.3,.27),(1.66,-1.3,.27),9,0.,.06)
    zeichne(g,'Spatz',True)
    p.draw('Spatzenfloß',0,0,0)
    kielwasser(x,d,a,3.6,2.6,1.2)
    belegt.reserve(x,d,4.6,3.3,a,fixed=True)


def wal():
    """A blue whale of canvas, ridden by its crew."""
    p,g,r,(x,d,a) = city_parts(),city_parts(),Random(45),(4.1,-36.4,.08)
    q,o,h = Lage(p,x,d,0.,a),Lage(g,x,d,0.,a),mass(-36.)
    farbe = lambda j,s:'e9eef0' if s < -.12 else '4184ad'
    leib(o,[(-2.7,1.5,.1,.05),(-2.5,1.22,.17,.11),(-2.2,.92,.25,.2),(-1.8,.68,.36,.33),(-1.2,.54,.56,.5),(-.4,.5,.8,.66),(.5,.52,.94,.76),(1.3,.5,.92,.74),
            (1.9,.44,.76,.62),(2.3,.36,.5,.42),(2.48,.32,.22,.2)],farbe,24)
    for s in (-1,1):
        leib(o,[(-3.16,1.72,.03,.03),(-2.96,1.68,.2,.05),(-2.7,1.52,.34,.06),(-2.52,1.36,.2,.05)],'3f7ea6',8,s*.32)
        leib(o,[(-.1,.12,.05,.03),(.3,.2,.2,.05),(.75,.32,.24,.06),(1.05,.4,.1,.05)],'3a7499',8,s*.98)
        kugel(o,1.62,s*.79,.72,.1,.07,.11,'Lack weiß',8,5)
        kugel(o,1.66,s*.84,.72,.05,.05,.06,'Lack schwarz',6,4)
        way = [(2.36,s*.44,.5),(2.05,s*.72,.42),(1.7,s*.87,.38),(1.36,s*.93,.44),(1.2,s*.95,.52)]
        for i,j in zip(way,way[1:]):
            q.tube(i,j,.024,'2b3f4e',n=4)
    for i,u in enumerate((-.9,-.3,.3,.9)):
        sitzen(q,u,0.,1.12+.12*sin(1.4+u),0.,h*1.05,r,KOSTÜM[(3*i)%9],'Stroh' if i%2 else None)
    q.vertical(-1.4,0,.9,2.5,.03,'Lack weiß',n=5)
    wimpel(q,(-1.4,0,2.45),(1.9,0,1.1),12,.15,.1)
    lampions(q,(-1.4,-.03,2.5),(1.9,-.03,1.2),11,.1,.06)
    zeichne(g,'Wal',True)
    p.draw('Walfänger',0,0,0)
    kielwasser(x,d,a,5.2,2.,1.2)
    belegt.reserve(x,d,6.4,2.8,a,fixed=True)


drache()
kapelle()
stecher(-6.1,-28.6,.1,1,'Lack rot')
stecher(5.9,-28.9,-.06,-1,'Lack blau')
spatz()
wal()


# --- The wide wings of the parade ----------------------------------------------------------------

def schneider():
    """The Tailor of Ulm on his scaffold, with the wings he trusted."""
    p,r,(x,d,a) = city_parts(),Random(55),(-13.4,-21.4,.12)
    q,h = Lage(p,x,d,0.,a),mass(-21.)
    floss(q,3.6,2.1,'Lack rot')
    for u in (-.5,.5):
        for v in (-.5,.5):
            q.tube((1.3*u,1.3*v,.18),(u,v,2.),.05,'Holz',n=5)
    for z in (.7,1.35):
        k = 1.3-.3*(z-.18)/1.82
        for s in (-1,1):
            q.tube((-.5*k,s*.5*k,z),(.5*k,s*.5*k,z),.03,'Holz hell',n=4)
            q.tube((s*.5*k,-.5*k,z),(s*.5*k,.5*k,z),.03,'Holz hell',n=4)
        q.tube((-.5*k,-.5*k-.03,z-.5),(.5*k,-.5*k-.03,z),.026,'Holz hell',n=4)
    q.block(0,0,2.02,1.3,1.3,.06,'Holz')
    mensch(q,.1,0,2.05,h*1.05,r,'Lack rot','Lack schwarz',pi/2,0)
    for s in (-1,1):
        for i in range(6):
            t0,t1 = i/6,(i+1)/6
            rib = lambda t:((.1+s*(.12+1.5*t),-.1,2.05+h*.78+.42*sin(2.4*t)),(.1+s*(.12+1.4*t),.34,2.05+h*.5-.18*t+.1*sin(9*t)))
            (a0,b0),(a1,b1) = rib(t0),rib(t1)
            for v in ([a0,b0,b1,a1],[a1,b1,b0,a0]):
                q.face(v,('Lack weiß','Lack rot')[i%2])
        q.tube((.1,-.1,2.05+h*.78),(.1+s*1.62,-.1,2.05+h*.78+.28),.022,'Holz dunkel',n=4)
    for i in range(6):
        u,v = -1.5+.6*i,-.9 if i%2 else .9
        mensch(q,u,v,.18,h,r,KOSTÜM[i],'Stroh',0.)
        paddel(q,u,v,.18,h,0.,-1 if v < 0 else 1)
    lampions(q,(-1.76,-1.1,.27),(1.76,-1.1,.27),9)
    p.draw('Schneider von Ulm',0,0,0)
    kielwasser(x,d,a,3.8,2.2)
    belegt.reserve(x,d,4.6,2.8,a,fixed=True)


def brezel():
    """A raft with a pretzel as tall as two men."""
    p,g,r,(x,d,a) = city_parts(),city_parts(),Random(65),(12.6,-19.6,-.1)
    q,o,h = Lage(p,x,d,0.,a),Lage(g,x,d,0.,a),mass(-20.)
    floss(q,3.4,2.1,'Lack blau')
    way = [(.36*(3.3-.4*t*t)*sin(t),.05*sin(2.1*t),1.38-.36*(2.5-.3*t*t)*cos(t)) for t in (4.*(i/44-1) for i in range(89))]
    dick = [.08+.1*sin(pi*i/88) for i in range(89)]
    schlauch(o,way,dick,'a05a26',12)
    for i in range(14,76,3):
        (u,v,w),k = way[i],dick[i]
        q.block(u+.05*(i%2),v-.9*k,w+.35*k*(-1)**i,.055,.055,.055,'Lack weiß')
    for i in range(6):
        u,v = -1.4+.56*i,-.85 if i%2 else .85
        mensch(q,u,v,.18,h,r,('Lack weiß','Lack rot')[i%2],'Lack weiß',0.)
        paddel(q,u,v,.18,h,0.,-1 if v < 0 else 1)
    lampions(q,(-1.66,-1.1,.27),(1.66,-1.1,.27),9)
    zeichne(g,'Brezel',True)
    p.draw('Brezelfloß',0,0,0)
    kielwasser(x,d,a,3.6,2.2)
    belegt.reserve(x,d,4.4,2.8,a,fixed=True)


def dampfer():
    """A home-made paddle steamer of painted boards."""
    p,r,(x,d,a) = city_parts(),Random(75),(-12.6,-32.4,.1)
    q,h = Lage(p,x,d,0.,a),mass(-32.)
    rumpf(q,2.4,.8,.42,.2,.5,16,('Lack weiß','Lack weiß','Lack blau'),0.,'Lack rot')
    q.block(-.2,0,.72,2.2,1.05,.86,'Lack gelb')
    q.block(-.2,0,1.17,2.4,1.25,.05,'Lack rot')
    f = Lage(q,-.2,-.525)
    for i in range(5):
        u = -.88+.44*i
        f.face([(u+.13*cos(k*pi/6),-.006,.82+.13*sin(k*pi/6)) for k in range(12)],'Lack weiß')
        f.face([(u+.095*cos(k*pi/6),-.012,.82+.095*sin(k*pi/6)) for k in range(12)],'cool')
    for u in (-.7,.3):
        q.vertical(u,0,1.19,2.1,.15,'Lack rot',.17,n=10)
        q.vertical(u,0,1.86,2.0,.18,'Lack schwarz',n=10)
    q.tube((.95,-.98,.5),(.95,-.8,.5),.52,'Lack rot',n=14)
    for i in range(7):
        q.tube((.95,-.99,.5),(.95+.48*cos(i*pi/3.5),-.99,.5+.48*sin(i*pi/3.5)),.03,'Lack weiß',n=4)
    for i,u in enumerate((-1.9,-1.6,1.3,1.6,1.9)):
        mensch(q,u,(-.2,.25)[i%2],.12,h,r,'Lack weiß',('Lack blau','Stroh')[i%2])
    for i in range(3):
        sitzen(q,-.95+.75*i,-.3,1.2,-pi/2,h,r,KOSTÜM[2*i],'Stroh')
    lampions(q,(-1.36,-.66,1.12),(.96,-.66,1.12),8,0.,.06)
    p.draw('Pappdampfer',0,0,0)
    kielwasser(x,d,a,4.8,1.7)
    belegt.reserve(x,d,5.8,2.4,a,fixed=True)


def südsee():
    """A raft with a beach, two cloth palms and a parasol."""
    p,r,(x,d,a) = city_parts(),Random(85),(-12.4,-10.2,.14)
    q,h = Lage(p,x,d,0.,a),mass(-10.)
    floss(q,3.4,1.9,'Lack orange')
    q.block(0,0,.21,3.2,1.7,.06,'ecd6a0')
    for u,v,k in ((-1.1,.3,1.5),(1.15,.4,1.25)):
        q.tube((u,v,.2),(u+.12,v,.2+k),.06,'8a6238',.04,n=6)
        for i in range(8):
            t = i*pi/4
            c,s = cos(t),sin(t)
            e = [(u+.12+m*c+n*s,v+m*s-n*c,.2+k+o) for m,n,o in ((0,.05,.02),(.4,.13,.12),(.85,0,-.2),(.4,-.13,.12),(0,-.05,.02))]
            for w in (e,e[::-1]):
                q.face(w,('3f9152','55a85a')[i%2])
    q.vertical(.1,.1,.2,1.3,.02,'Lack weiß',n=5)
    for i in range(10):
        t0,t1 = i*pi/5,(i+1)*pi/5
        q.face([(.1+.75*cos(t0),.1+.75*sin(t0),1.06),(.1+.75*cos(t1),.1+.75*sin(t1),1.06),(.1,.1,1.32)],('Lack gelb','Lack weiß')[i%2])
    for i in range(6):
        u,v = -1.35+.55*i,(-.6,.55)[i%2]
        (sitzen(q,u,v,.24,-pi/2+.4*i,h,r,KOSTÜM[i],'Stroh') if i%3 else mensch(q,u,v,.24,h,r,KOSTÜM[i],'Stroh'))
    lampions(q,(-1.66,-1.,.27),(1.66,-1.,.27),9)
    p.draw('Südseefloß',0,0,0)
    kielwasser(x,d,a,3.6,2.)
    belegt.reserve(x,d,4.2,2.6,a,fixed=True)


schneider()
brezel()
dampfer()
südsee()


def gummiboot(b,x,d,a,l,tone,n,r):
    """Rubber boat with n people in it. l is its length."""
    z,w,k = .02,.5*l,l/3.3
    oval = [(.42*l*(abs(cos(t))**.7)*(1 if cos(t) > 0 else -1),.38*w*(abs(sin(t))**.7)*(1 if sin(t) > 0 else -1)) for t in (2*pi*i/14 for i in range(14))]
    at = lambda u,v,h:(*dreh(x,d,a,u,v),z+h)
    for (p,q),(u,v) in zip(oval,oval[1:]+oval[:1]):
        b.tube(at(p,q,.17*k),at(u,v,.17*k),.21*k,tone,n=7)
    b.face([at(u,v,.12*k) for u,v in oval],'Lack grau')
    for i in range(n):
        u,v = ((-.27,.08),(.24,-.1),(-.02,-.14),(.05,.15))[i]
        sitzen(b,*dreh(x,d,a,u*l,v*w),z+.16*k,a+(0. if i%2 else pi)+r.uniform(-.4,.4),1.72*k,r,r.choice(KOSTÜM),r.choice((None,'Stroh')))
    for s in (-1,1) if n > 1 else ():
        p,q = at((-.27 if s > 0 else .24)*l,s*.1*w,.75*k),at((-.36 if s > 0 else .34)*l,s*.72*w,-.02*k)
        b.tube(p,q,.03*k,'Holz hell',n=4)
        b.block(*q[:2],q[2]+.04*k,.16*k,.16*k,.12*k,'Lack gelb')


def zuber(b,x,d,k,r):
    """A wooden tub with one or two people in it."""
    lathe(b,x,d,[(-.05,.36*k),(.34*k,.44*k)],'Holz',12)
    for z in (.06,.26):
        lathe(b,x,d,[(z*k,(.385+.13*z)*k),((z+.05)*k,(.395+.13*z)*k)],'Eisen',12)
    lathe(b,x,d,[(.345*k,.4*k),(.35*k,.4*k)],'Öffnung',12)
    for i in range(r.choice((1,2))):
        a = r.uniform(0,6.2)
        mensch(b,x+.16*k*cos(a+pi*i),d+.16*k*sin(a+pi*i),-.18*k,k,r,r.choice(KOSTÜM),r.choice(('Stroh','Lack weiß',None)))
        paddel(b,x+.16*k*cos(a+pi*i),d+.16*k*sin(a+pi*i),-.1*k,k,a+pi*i)


def schwimmring(b,x,d,k,tone,r):
    way = [(x+.42*k*cos(i*pi/6),d+.42*k*sin(i*pi/6)) for i in range(12)]
    for i,((p,q),(u,v)) in enumerate(zip(way,way[1:]+way[:1])):
        b.tube((p,q,.02+.1*k),(u,v,.02+.1*k),.17*k,tone if i%4 < 2 else 'Lack weiß',n=7)
    sitzen(b,x,d,.02+.04*k,r.uniform(0,6.2),1.5*k,r)


def fassfloß(b,x,d,a,k,r):
    q = Lage(b,x,d,0.,a,k/.5)
    floss(q,1.7,1.1,r.choice(('Lack blau','Lack rot','Lack orange')))
    for i in range(3):
        u,v = -.5+.5*i,(-.25,.2)[i%2]
        mensch(q,u,v,.18,.5,r,r.choice(KOSTÜM),r.choice(('Stroh','Lack rot',None)))
        if i != 1:
            paddel(q,u,v,.18,.5,0.,-1 if v < 0 else 1)
    if r.random() < .6:
        q.vertical(.0,.3,.18,1.5,.02,'Lack weiß',n=4)
        wimpel(q,(0,.3,1.46),(.8,0,.6),5,.12,.02)


def paddler(b,x,d,a,k,r):
    """Somebody who stands on a board."""
    at = lambda u,v,h:(*dreh(x,d,a,u*k,v*k),.03+h*k)
    umriss = [(1.7,0),(1.2,.3),(0,.38),(-1.2,.32),(-1.6,.14),(-1.6,-.14),(-1.2,-.32),(0,-.38),(1.2,-.3)][::-1]
    rings(b,[[at(u,v,h) for u,v in umriss[::-1]] for h in (-.05,.1)],r.choice(('Lack weiß','Lack gelb','Lack orange')))
    mensch(b,x,d,.03+.1*k,1.75*k,r,r.choice(KOSTÜM),'Stroh',a+pi/2,0)
    b.tube(at(.16,.3,1.3),at(.3,.6,-.05),.03*k,'Holz hell',n=4)


def kleinzeug():
    """Everybody else: rubber boats, tubs, barrel rafts, boards and rings, wherever there is room."""
    b,r,n,c = city_parts(),wasser,0,0
    art = 'boot','boot','zuber','boot','fass','ring','boot','brett','zuber','boot','fass','boot'
    feste = [(1.2,-6.4),(-1.6,-7.6),(8.,-7.2),(-8.2,-17.6),(1.6,-16.2),(8.2,-20.6),(-1.2,-29.6),(1.8,-31.4),(-7.6,-33.8),(.2,-38.6),(7.9,-33.),(-1.6,-41.2),(3.,-41.4),(-.6,-11.2)]
    for versuch in range(900):
        if n >= 46:
            break
        if feste:
            x,d = feste.pop(0)
        else:
            d = r.uniform(-41.,-4.4)
            x = r.uniform(-1.,1.)*(23.4/float(lens.scale(d)))
        k,a = mass(d),r.uniform(-.5,.5)
        l,w = (5.9*k,3.6*k) if art[n%12] in ('boot','fass') else (3.4*k,2.6*k)
        if d < float(nah(x))+1.5 or d > float(kai(x))-1.9-.4*w or not belegt.fits(x,d,l,w,a):
            continue
        u,v = (x-BA[0])*cos(BW)+(d-BA[1])*sin(BW),abs((d-BA[1])*cos(BW)-(x-BA[0])*sin(BW))
        if v < 2.6 and u < BL+1. or not belegt.reserve(x,d,l,w,a):
            continue
        t,tone = art[n%12],r.choice(('Lack gelb','Lack orange','Lack blau','Lack rot','Lack grün','Lack grau'))
        n += 1
        if t == 'boot':
            gummiboot(b,x,d,a,3.6*k*r.uniform(.92,1.1),tone,r.choice((2,3,4,4)),r)
        elif t == 'zuber':
            zuber(b,x,d,k*1.05,r)
        elif t == 'fass':
            fassfloß(b,x,d,a,k,r)
        elif t == 'ring':
            schwimmring(b,x,d,.8*k,tone,r)
        else:
            paddler(b,x,d,a,.58*k,r)
        kielwasser(x,d,a,.6*l,.5*w,.8)
        if n%12 == 0:
            b.draw(f'Nabada {n//12}',0,0,0)
            b = city_parts()
    b.draw('Nabada 5',0,0,0)
    # Little lights drift between the boats. They glow after dark.
    b = city_parts()
    for i in range(130):
        d = r.uniform(-42.,-3.4)
        x = r.uniform(-1.,1.)*(23./float(lens.scale(d)))
        if float(nah(x))+.8 < d < float(kai(x))-1.4 and belegt.fits(x,d,.3,.3):
            k = .4*mass(d)
            b.block(x,d,.02+.12*k,.34*k,.34*k,.24*k,'Lack weiß')
            b.block(x,d,.02+.42*k,.26*k,.26*k,.4*k,'Licht')
    b.draw('Lichter auf dem Fluss',0,0,0)


def anleger():
    """A landing stage on the near bank with a flat boat tied up beside it."""
    b,r,x = city_parts(),Random(121),1.9
    q = Lage(b,x,float(nah(x))-.5,0.,.12)
    h = mass(-43.)
    for i in range(17):
        q.block(0,.1+.21*i,.27-.004*(i%2),1.,.19,.05,('Holz','Holz hell','Holz grau')[i%3])
    for v in (.9,2.1,3.5):
        for s in (-.46,.46):
            q.vertical(s,v,-.4,.62,.055,'Holz dunkel',n=6)
    for i,(u,v) in enumerate(((-.2,.7),(.25,1.5),(-.24,2.3),(.2,2.7))):
        mensch(q,u,v,.3,h*(.98,.7,1.,.92)[i],r,KOSTÜM[2*i],(None,'Stroh')[i%2],arm=(0,2,1,0)[i])
    for s in (-1,1):
        sitzen(q,.24*s,3.38,.3,pi/2,h,r,None,'Stroh' if s > 0 else None)
    q = Lage(b,x+1.75,float(nah(x+1.75))+1.9,0.,1.42)
    rumpf(q,1.6,.4,.24,.26,.3,10,('Holz','Holz'),0.,'Holz dunkel')
    q.block(-.4,0,.2,.2,.7,.04,'Holz hell')
    q.block(.6,0,.2,.2,.7,.04,'Holz hell')
    b.draw('Anleger',0,0,0)
    belegt.reserve(x+.8,float(nah(x))+1.6,3.4,4.4,fixed=True)


anleger()
kleinzeug()
kiel.draw('Kielwasser',0,0,0)


# --- Spectators --------------------------------------------------------------------------------

group('21  •  Zuschauer')


def zuschauer():
    b,r = city_parts(),Random(99)
    x = XA+.3
    while x < 27.:                                      # on the wall
        if abs(x-TURM) > .75 and abs(x-BRÜCKE) > .95:
            a = atan2(float(kai(x+.2)-kai(x-.2)),.4)
            X,D = dreh(x,float(kai(x)),a,0.,r.uniform(.27,.4) if r.random() < .75 else r.uniform(.45,.8))
            mensch(b,X,D,GANG,.36*r.uniform(.86,1.07),r,hut=r.choice((None,None,None,'Stroh')),a=a)
        x += r.choice((.17,.2,.24,.3,.5))
    b.draw('Zuschauer auf der Mauer',0,0,0)
    b,x = city_parts(),XA+.3
    while x < 26.:                                      # at its foot
        X,D = x,float(kai(x))-r.uniform(.2,.52)
        if r.random() < .3:
            sitzen(b,x,float(kai(x))-.7,PROMENADE+.02,-pi/2,.4,r)
        else:
            mensch(b,X,D,PROMENADE,.34*r.uniform(.86,1.07),r)
        x += r.uniform(.24,.95)
    for i in range(34):                                 # at the head of the bridge
        x,d = r.uniform(7.9,9.6),r.uniform(2.7,6.4)
        mensch(b,x,d,boden(x,d)+.02,.36*r.uniform(.84,1.05),r)
    for x,d,m in ((8.,4.7,'Lack rot'),(9.4,5.3,'Lack gelb'),(8.,6.2,'Lack weiß')):
        z = boden(x,d)
        b.vertical(x,d,z,z+.66,.014,'Lack weiß',n=5)
        lathe(b,x,d,[(z+.5,.44),(z+.53,.44),(z+.7,.03)],m,8)
        for k in range(4):
            sitzen(b,x+.3*cos(1.6*k),d+.3*sin(1.6*k),z+.12,1.6*k+pi,.36,r)
    for i in range(46):                                 # on the fishermen's quay
        x = r.uniform(-24.,-6.9)
        d = float(kai(x))+r.uniform(.16,.36)
        if float(blau(x,d)) > .25:
            mensch(b,x,d,boden(x,d)+.02,.35*r.uniform(.8,1.06),r,hut=r.choice((None,None,'Stroh')))
    b.draw('Zuschauer am Wasser',0,0,0)


zuschauer()


def ufer():
    """The meadow on the near bank: blankets, willows and poplars, and people who wave."""
    b,r,p = city_parts(),Random(111),bd.Plots()
    bäume = ((-7.9,-46.,4.6,'w'),(-13.6,-42.2,6.,'w'),(-18.4,-38.6,5.4,'p'),(-19.8,-38.6,6.4,'p'),(8.4,-46.6,6.2,'p'),(9.6,-46.2,7.2,'p'),(13.6,-43.6,7.6,'p'),(15.,-42.8,6.6,'p'),
             (17.6,-40.4,5.4,'w'))
    for x,d,h,art in bäume:
        (trauerweide(x,d,h,.05) if art == 'w' else pappel(x,d,h))
        p.reserve(x,d,1.4,1.4,fixed=True)
    k = 0
    for versuch in range(600):
        if k >= 58:
            break
        x = r.uniform(-17.5,17.5)
        t = r.uniform(1.,3.1) if r.random() < .6 else r.uniform(5.2,13.)
        d = float(nah(x))-t
        a = r.uniform(-.5,.5)
        if not p.reserve(x,d,1.5,1.2,a):
            continue
        z,h = wiese(x,d),mass(d)
        if k%5 == 4:
            for i in range(r.choice((2,3))):
                mensch(b,x+.4*i,d+r.uniform(-.2,.2),z,h*r.uniform(.72,1.05),r,hut=r.choice((None,'Stroh')),arm=r.choice((0,1,2)))
        else:
            at = lambda u,v:(*dreh(x,d,a,u,v),z+.03)
            tuch = r.choice(('c8503c','f0e6d2','3f6d8f','e8c14a','6f8f5a','e3a08c'))
            b.face([at(-.68,-.46),at(.68,-.46),at(.68,.46),at(-.68,.46)],tuch)
            for i in range(-2,3):
                b.add([(*q_[:2],q_[2]+.005) for q_ in (at(.27*i-.03,-.46),at(.27*i+.03,-.46),at(.27*i+.03,.46),at(.27*i-.03,.46))],[(0,1,2,3)],'Lack weiß')
            for i in range(r.choice((2,3,3))):
                sitzen(b,*at(-.42+.42*i,r.uniform(-.2,.2))[:2],z+.04,pi/2+r.uniform(-.8,.8),h,r,hut=r.choice((None,None,'Stroh')))
            if r.random() < .5:
                b.block(*at(.5,-.26)[:2],z+.12,.26,.18,.16,'Holz hell')
        k += 1
    for i in range(16):                                 # on the path
        x = r.uniform(-19.,19.)
        d = float(nah(x))-4.1
        mensch(b,x,d,wiese(x,d),mass(d)*r.uniform(.8,1.06),r)
    b.draw('Zuschauer am Ufer',0,0,0)
    for x in (-15.2,-10.6,-4.4,.1,7.2,11.8,16.4):
        d = float(nah(x))-4.9
        laterne(x,d,wiese(x,d),2.1)
    for x,t,w in ((-3.4,.7,.34),(-1.4,.5,.26),(2.9,.6,.3),(5.6,.5,.34),(-10.6,.6,.42),(11.4,.6,.4),(-15.8,.7,.44),(15.2,.6,.42)):
        d = float(nah(x))-t
        busch(x,d,w,'silber',80,wiese(x,d))
    # Limes at the corners, elder bushes and wild flowers nearer to the viewer.
    for x,d,h in ((-15.2,-58.,4.6),(-17.2,-54.6,3.8),(15.8,-59.,4.8),(17.6,-55.4,3.9)):
        baum(x,d,h,'linde',13,190,wiese(x,d),size=.085)
    for x,d,w in ((-9.6,-61.6,.9),(-7.9,-62.4,.7),(-1.6,-63.,.8),(.2,-63.4,.6),(7.4,-62.2,.9),(9.2,-61.4,.7),(4.4,-63.6,.6),(-4.8,-63.4,.6)):
        busch(x,d,w,'obst',190,wiese(x,d))
    c = city_parts()
    for i in range(1500):
        x,t = r.uniform(-18.,18.),4.9+16.*r.random()**.8
        d = float(nah(x))-t
        k,z,a = r.uniform(.03,.06),wiese(x,d)+r.uniform(.05,.12),r.uniform(0,2*pi)
        u,v = k*cos(a),k*sin(a)
        c.face([(x+u,d+.4*v,z+.6*v),(x-v,d+.4*u,z+.6*u),(x-u,d-.4*v,z-.6*v),(x+v,d-.4*u,z-.6*u)],r.choice(('Margerite','Margerite','Butterblume','Butterblume','Klee','Mohn')))
    c.draw('Quayside planting',0,0,0)['breeze'] = .36


ufer()

for x,d,h in ((7.6,5.6,1.9),(8.6,7.2,2.2),(10.2,6.6,2.4),(-4.4,8.6,2.2),(-2.2,8.2,2.),(6.6,9.6,2.2),(15.,7.4,2.4),(19.6,7.2,2.6),(-6.7,4.7,1.8),(-9.3,4.9,1.7),(-7.3,8.9,2.),(-15.6,8.4,2.4),(-19.6,6.2,2.4),(22.6,8.6,2.4)):
    if plots.reserve(x,d,.7,.7):
        baum(x,d,h,'kastanie' if x < 0 else 'linde',11,120,group='Courtyard trees')
for i,x in enumerate(np.arange(XA+1.,27.,2.9).tolist()):
    if abs(x-TURM) > .9 and abs(x-BRÜCKE) > 1.4:
        a = atan2(float(kai(x+.2)-kai(x-.2)),.4)
        laterne(*dreh(x,float(kai(x)),a,0.,-.68),PROMENADE+.02,.84)
for x in (-22.,-19.,-15.9,-12.3,-7.):
    laterne(x,float(kai(x))+.14,boden(x,float(kai(x))+.14)+.04,.84)

for name,c in laub.items():
    c.draw(name,0,0,0)['breeze'] = .36
staemme.draw('Baumstämme',0,0,0)
laternen.draw('Laternen',0,0,0)


# --- Light -------------------------------------------------------------------------------------

group('22  •  Licht')
for x,y,z,p,power,size in ((-30.,-40.,6.,(0.,-8.,40.),70.,.5),(20.,-60.,10.,(0.,-6.,56.),70.,.5),(56.,-62.,8.,(46.,-10.,34.),60.,.5),(-34.,-30.,70.,(0.,0.,116.),90.,.4),
                           (14.,-26.,76.,(0.,0.,132.),70.,.4),(100.,-48.,8.,(82.,-10.,54.),46.,.4)):
    schein('Münster • Licht',am_muenster(x,y,z),power,size,'ffd29a',am_muenster(*p))
schein('Metzgerturm • Licht',(TURM-1.4,float(kai(TURM))-1.3,.5),34.,.4,'ffcf98',(TURM-.1,float(kai(TURM))+.3,3.))
schein('Metzgerturm • Dach',(TURM+1.5,float(kai(TURM))-.9,2.),20.,.3,'ffe0b0',(TURM-.2,float(kai(TURM))+.4,4.2))
for x in (-3.,.6,4.2,7.4,12.4,16.,20.,24.):
    schein('Stadtmauer • Licht',(x,float(kai(x))-1.,.4),13.,.8,'ffc58a',(x+.2,float(kai(x))+1.,2.2))
for x in (-20.4,-16.,-12.,-7.6):
    schein('Fischerviertel • Licht',(x,float(kai(x))-1.2,.7),16.,.7,'ffc27c',(x+.2,float(kai(x))+.8,1.8))
schein('Rathaus • Licht',(-1.9,3.2,2.),14.,.4,'ffd29a',(-2.7,4.6,2.7))
for u in (3.6,11.,19.,26.):
    q = Lage(city_parts(),*BA,0.,BW)
    schein('Herdbrücke • Licht',q.punkt(u,-BB_/2-1.6,.4),24.,.8,'ffcf98',q.punkt(u+1.,0.,1.2))
schein('Gänsturm • Licht',(16.2,float(kai(16.2))+.4,1.9),24.,.4,'ffcf98',(17.3,float(kai(17.3))+1.8,4.2))
for x,d,z,power in ((-5.6,-14.4,1.15,12.),(-4.,-14.4,1.15,12.),(3.4,-15.2,1.6,18.),(6.2,-15.2,2.1,18.),(-2.6,-24.2,1.8,22.),(.2,-24.2,1.8,22.),(2.8,-24.2,1.8,22.),
                    (-3.4,-39.,2.3,44.),(3.2,-39.2,2.2,40.),(5.8,-39.2,2.,34.),(-6.,-30.4,1.6,20.),(5.8,-30.6,1.6,20.),(-13.4,-23.4,2.3,26.),(12.6,-21.8,2.2,26.),
                    (-12.6,-34.6,2.,26.),(-12.4,-12.,1.6,16.),(-19.,-17.,1.8,20.),(9.4,-13.,1.8,18.),(-9.4,-20.,1.8,20.),(9.6,-34.,2.,26.)):
    schein('Nabada • Licht',(x,d,z),3.2*power,.3)
for x in (-15.2,-4.4,7.2,16.4):
    d = float(nah(x))-4.9
    schein('Ufer • Licht',(x,d,wiese(x,d)+1.82),52.,.24)
