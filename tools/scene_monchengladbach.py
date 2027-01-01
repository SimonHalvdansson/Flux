"""Mönchengladbach. The Abteiberg from the south, with minster and museum above the abbey garden.

Buildings are drawn in real metres. lay() takes metres east and north of the minster's
nave, turns them by fifteen degrees, since the view runs towards the north-north-east,
and brings them to the size of the model. The gap between the choir and the museum and
the way down to the pond are shorter than in the real town.
"""
from math import atan2, hypot, radians
from random import Random

from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline, aim = radians(15.), -1.9
aim_camera(xyz(0.,-focus*cos(incline),aim+focus*sin(incline)),15.,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,aim))
import backdrop as bd

lens = bd.Lens()
metre, bearing, west = .146, radians(15.), -4.5
flat, pond = -2., -2.14                       # the lower town and the water of the Geroweiher


def lay(e,n):
    """A point e metres east and n metres north of the nave."""
    return west+metre*(e*cos(bearing)-n*sin(bearing)), metre*(e*sin(bearing)+n*cos(bearing))


def course(points,at):
    """Straight interpolation in a row of (place, value)."""
    for (a,p),(b,q) in zip(points,points[1:]):
        if at < b:
            return p+(q-p)*max(0.,at-a)/(b-a)
    return points[-1][1]


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


brink = ((-30,-1.),(-14.1,-2.),(-10.9,-4.2),(.8,-1.))       # southern edge of the abbey terrace


def land(x,d):
    """The hill. Church terrace on the left, sunken garden in the middle, open slope on the right."""
    edge = course(brink,x)
    t = (d+11.6)/(edge+11.6)
    church = course(((0,flat),(.25,-1.72),(.55,-1.15),(.96,-.26),(1.,0.)),t)
    church = flat+(church-flat)*course(((-30,.7),(-15,1.),(2,1.)),x)-1.2*smooth((d-7.)/5)
    garden = course(((-8.6,flat),(-7.9,-1.9),(-2.2,-1.64),(2.9,-1.64),(3.5,-.62),(8.5,-.6),(12,-1.15)),d)
    east = course(((-10,flat),(-3,-1.45),(4,-.9),(9,-.9),(12,-1.2)),d)
    a, b = smooth((x-.6)/.8), smooth((x-12.9)/1.4)
    return (church*(1-a)+garden*a)*(1-b)+east*b


def seen(x,d,more=2.6):
    """Inside the frame, with some room for the travelling camera."""
    return abs(lens.see(x,d,flat)[0]) < 22.8+more


def line(points,step=.45):
    """A smooth curve through the points, in even steps. Works for any number of coordinates."""
    out, P = [], [points[0],*points,points[-1]]
    for a,b,c,e in zip(P,P[1:],P[2:],P[3:]):
        n = max(1,round(hypot(c[0]-b[0],c[1]-b[1])/step))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-w)*t*t+(3*q-p-3*r+w)*t**3) for p,q,r,w in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


def beside(way,t):
    """The same line t metres further to the right."""
    out = []
    for i,(x,d,*_) in enumerate(way):
        (a,b,*_), (p,q,*_) = way[max(0,i-1)], way[min(len(way)-1,i+1)]
        k = t/max(1e-6,hypot(p-a,q-b))
        out.append((x+k*(q-b),d-k*(p-a)))
    return out


class Bau(city_parts):
    """Local axes: u along the front, v away from it, w up. Nested parts end in the same mesh."""
    def __init__(self, into=None, x=0., d=0., z=0., angle=0., size=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = size*cos(angle), size*sin(angle), size
        self.heading = angle+(into.heading if into else 0.)

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if self.into else p

    def add(self, vs, fs, m):
        if self.into is None:
            return super().add(vs,fs,m)
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def faces(self):
        """Whether the front, which looks towards -v, shows to the camera."""
        x, d, _ = self.point(0,0)
        a = self.heading-pi/2
        return -x*cos(a)-(focus*cos(incline)+d)*sin(a) > .03*focus

    def pane(self, u, w, wide, high, m, v=0.):
        a = wide/2
        self.add([(u-a,v,w),(u+a,v,w),(u+a,v,w+high),(u-a,v,w+high)],[(0,1,2,3)],m)

    def walls(self, w, t, low, high, m):
        """Four walls round the centre, open at top and bottom."""
        a, b = w/2, t/2
        self.add([(i*a,j*b,k) for k in (low,high) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)

    def side(self, k, off):
        """The front turned by k quarters, off metres from the centre."""
        a = k*pi/2
        return Bau(self,off*sin(a),-off*cos(a),0.,a)

    def gable(self, w, t, eave, rise, roof, wall, out=.35, along=True):
        """A pitched roof on a w x t plan. The ridge runs along u, or along v."""
        a, b = (w/2,t/2+out) if along else (t/2,w/2+out)
        q = self if along else Bau(self,angle=pi/2)
        drop = rise*out/(b-out)
        q.add([(-a-out*.6,-b,eave-drop),(a+out*.6,-b,eave-drop),(a+out*.6,b,eave-drop),(-a-out*.6,b,eave-drop),
               (-a-out*.6,0,eave+rise),(a+out*.6,0,eave+rise)],[(0,1,5,4),(2,3,4,5)],roof)
        q.add([(-a,-b+out,eave),(a,-b+out,eave),(a,b-out,eave),(-a,b-out,eave),(-a,0,eave+rise-.05),(a,0,eave+rise-.05)],
              [(3,0,4),(1,2,5)],wall)

    def hip(self, w, t, eave, rise, roof, out=.35, ridge=None):
        """A hipped roof. ridge is the length of its top edge."""
        a, b = w/2+out, t/2+out
        r = max(.05,(a-b if ridge is None else ridge/2))
        self.add([(-a,-b,eave),(a,-b,eave),(a,b,eave),(-a,b,eave),(-r,0,eave+rise),(r,0,eave+rise)],
                 [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)


group('10  •  Baustoffe')


def stoff(name,tone,shade,grain=(2.2,2.4,2.8),bump=.012,rough=.78,metal=0.,course=None,stone=False):
    m = surface(name,tone,rough,metal,(shade,grain,bump))
    return city_bond(m,stone,course=course) if course else m


stoff('Wiese','6d9a45','4a7431',(1.1,1.2,1.),.03,.95)
stoff('Rasen','7dab4c','598a38',(1.6,1.7,1.),.02,.95)
stoff('Garten','5f8a3e','3f6a30',(1.4,1.5,1.),.03,.95)
stoff('Kies','dcc9a2','bfa87e',(2.4,2.6,1.),.01,.95)
stoff('Asphalt','6d6b70','55545b',(1.3,1.4,1.),.01,.9)
stoff('Pflaster','b9ab99','94877a',(2.,2.2,1.),.012,.9)
stoff('Gehweg','c9bdab','a79b8b',(2.,2.2,1.),.01,.9)
stoff('Kiesdach','8d8984','726e6b',(2.,2.,1.),.01,.95)
stoff('Granit','cfcac0','aba59b',(2.,2.2,1.),.01,.7)
stoff('Tuff','e2cd9b','bb9f69',course=.12,stone=True)
stoff('Tuff hell','f0e2ba','d3bd8c')
stoff('Basaltlava','6b6660','4c4844')
stoff('Schiefer','59616e','363c48',(1.8,2.,2.6),.01,.6,.1,course=.075)
stoff('Klinker','a4523b','79392b',course=.085)
stoff('Werkstein','ecdfc4','cdbb98')
stoff('Gartenziegel','b0614a','7f4334',course=.07)
stoff('Feldbrand','96604a','6c4336',course=.085)
stoff('Zink','a9b3ba','7c8890',(1.1,1.2,.9),.006,.44,.4)
stoff('Zinkfalz','ccd5da','a5b0b7',rough=.45,metal=.35)
stoff('Marmor','f7f4ec','ddd8cd',(1.2,1.3,1.),.004,.45)
stoff('Sandstein','ddc391','bb9c66',course=.15,stone=True)
stoff('Spiegelglas','9dbbcb','4c6d84',(1.3,1.3,.7),.002,.15,.6)
stoff('Cortenstahl','a5532f','6f331f',rough=.85)
stoff('Ziegel rot','b4634a','864434',(1.8,2.,2.4),.02,course=.075)
stoff('Ziegel braun','8f4f3a','64342a',(1.8,2.,2.4),.02,course=.075)
stoff('Ziegel hell','b9785a','8f5842',(1.8,2.,2.4),.02,course=.075)
stoff('Ziegel anthrazit','5d5a60','3d3b43',(1.8,2.,2.4),.02,course=.075)
stoff('Backstein','ab5a41','7f3d2e',course=.085)
stoff('Backstein dunkel','854538','5d2d27',course=.085)
stoff('Kreide','f4ecd9','d8ccb4')
putz = {h:stoff('Putz '+h,h,s) for h,s in (('f0d9a8','d0b27a'),('f1e6cf','d3c4a6'),('dfae62','ba8842'),('d99a7e','b5735a'),
        ('b9c49e','93a178'),('afc0c9','8799a5'),('e6c48e','c49c60'),('d2c2aa','ac9a80'))}


def leuchtglas(name,glas,licht,watt,schatten=None):
    """A window that is dark by day and glows from dusk to dawn. schatten mottles the light."""
    m = surface(name,licht,.2,.25,(schatten,(5.,5.,3.),.002) if schatten else None)
    links, bs = m.node_tree.links, m.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(licht)
    if schatten:
        ramp = bs.inputs['Base Color'].links[0]
        links.new(ramp.from_socket,bs.inputs['Emission Color'])
        links.remove(bs.inputs['Base Color'].links[0])
    bs.inputs['Base Color'].default_value = color(glas)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',watt*dict(day=0.,dawn=.4,evening=.2,dusk=.9,night=1.)[phase],frame)
    return m


kirchenglas = leuchtglas('Kirchenfenster','36425a','ffb24e',1.,'c24a2a')
leuchtglas('Fensterlicht','4b4a50','ffa33c',1.7)
leuchtglas('Fensterlicht matt','55504c','ff8a38',1.1)
leuchtglas('Museumsglas','4d6673','ffc470',.9)
scheiben = ('cool','smoke','cool','curtain','smoke','cool','Fensterlicht','Fensterlicht matt')
plots = Plots()

group('11  •  Gelände')
grid_mesh('Sloping meadow',150,56,lambda i,j:xyz(i*.44-33,j*.42-11.2,land(i*.44-33,j*.42-11.2)),'Wiese')
grid_mesh('Road bed',24,20,lambda i,j:xyz(i*2.75-33,j*2.1-68,flat),'Pflaster')

# The pond keeps its true outline: the meadows on both sides end in its shoreline.
shore = 1.6


def weiher(x):
    """Middle and half width of the pond at x."""
    w = 2.75+.5*sin(.52*x+1.)+.24*sin(1.13*x+.4)
    return -17.1-.075*(x+28)+.4*sin(.31*x+2.), w*sqrt(max(0.,1-max(0.,(x+4.4)/(shore+4.4))**2.4))


def ufer(x,side):
    m, w = weiher(min(x,shore))
    return m+side*w


# Closer columns towards the eastern end keep its curve round.
spalten = [-33+.44*i for i in range(65)]+[-4.4+(shore+4.4)*sin(pi/2*i/24) for i in range(25)]
wiese = spalten+[shore+.4*i for i in range(1,80)]
fein = [a+(b-a)*k/3 for a,b in zip(spalten,spalten[1:]) for k in range(3)]+[shore]
grid_mesh('Continuous park',len(wiese)-1,8,lambda i,j:xyz(wiese[i],-26.+(ufer(wiese[i],-1)+26.)*j/8,flat),'Rasen')
grid_mesh('Continuous park',len(wiese)-1,8,lambda i,j:xyz(wiese[i],ufer(wiese[i],1)+(-11.2-ufer(wiese[i],1))*j/8,flat),'Rasen')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .09


def welle(i,j):
    x = fein[i]
    d = ufer(x,-1)+(ufer(x,1)-ufer(x,-1))*j/24
    return xyz(x,d,pond+.005*sin(2.1*x+5.3*d+.9*sin(1.3*x))+.004*sin(4.7*d-1.9*x+cos(2*x)))


grid_mesh('Geroweiher',len(fein)-1,24,welle,'Fjord')
kante = Bau()
rund = [(x,ufer(x,1)) for x in spalten]+[(x,ufer(x,-1)) for x in spalten[-2::-1]]
for (a,b),(p,q) in zip(rund,rund[1:]):
    kante.add([(a,b,pond-.1),(p,q,pond-.1),(p,q,flat+.03),(a,b,flat+.03)],[(0,1,2,3)],'Basaltlava')
kante.draw('Ufermauer',0,0,0)


def band(name,way,left,right,m,lift=.03,cols=1):
    """A ribbon on the ground, from left to right of a line."""
    rows = [beside(way,right+(left-right)*j/cols) for j in range(cols+1)]
    return grid_mesh(name,len(way)-1,cols,lambda i,j:xyz(*rows[j][i],land(*rows[j][i])+lift),m)


band('Gravel',rund,-.1,.06,'Granit',.035)

ost = radians(5.)


def mauerzug(b,way,dick,hoch,m,kappe='Werkstein'):
    """A wall with a coping along a line. It follows the ground."""
    for low,high,w,mat in ((-.3,hoch,dick/2,m),(hoch-.01,hoch+.035,dick/2+.03,kappe)):
        left, right = beside(way,-w), beside(way,w)
        for i in range(len(way)-1):
            quad = right[i],right[i+1],left[i+1],left[i]
            level = [land(*way[k][:2]) for k in (i,i+1,i+1,i)]
            b.add([(*p,z+h) for h in (low,high) for p,z in zip(quad,level)],[(0,1,5,4),(2,3,7,6),(4,5,6,7)],mat)


def stadt(p,q):
    """The streets of the lower town: p along the pond, q towards the hill."""
    return 1.6+p*cos(ost)-q*sin(ost), -25.6+p*sin(ost)+q*cos(ost)


group('12  •  Wege und Straßen')
hitta = [stadt(p,-1.) for p in range(-34,35,2)]
allee = [stadt(0,q) for q in range(-46,-1,2)]
band('Road bed',hitta,-.62,.62,'Asphalt',.03)
band('Road bed',allee,-.5,.5,'Asphalt',.03)
for p in (-12.65,12.65):
    band('Road bed',[stadt(p,q) for q in range(-46,-1,2)],-.42,.42,'Asphalt',.028)
quer = (-9.75,-17.85,-25.95,-34.05)
for q in quer:
    band('Road bed',[stadt(p,q) for p in range(-34,35,2)],-.48,.48,'Asphalt',.025)
weiher_strasse = line([lay(-150,46),lay(-118,20),lay(-93,-24),lay(-70,-46),(-7.6,-10.4),(-3.6,-11.6),(1.4,-11.2),(7.,-10.),
                       (14.,-9.8),(24.,-9.3),(33.,-8.6)])
band('Road bed',weiher_strasse,-.42,.42,'Asphalt',.05,2)
band('Gravel',weiher_strasse,-.62,-.42,'Gehweg',.06)
band('Gravel',weiher_strasse,.42,.62,'Gehweg',.06)
ufer_weg = line([(-33.,-12.9),(-20.,-13.1),(-10.,-13.9),(-4.,-14.9),(1.,-15.6),(3.1,-17.6),(3.2,-21.),(1.9,-25.4)])
band('Gravel',ufer_weg,-.2,.2,'Kies',.03)
band('Gravel',line([(1.,-15.6),(.4,-13.4),(-.6,-11.9)]),-.2,.2,'Kies',.035)

laub = [foliage('Laub '+h,h) for h in ('3f6130','5a8537','76a043','9ab84f','bcc75c','2f4c2a','6f2a34','94423f','c98fa0',
                                        'df8597','f4b0bb','ffe1d6','fff0da','a94e69','93a440','537e44')]


class Hain:
    """Trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self,name,breeze=.34):
        self.name, self.breeze = name, breeze
        self.leaves, self.wood = Batch(laub), Bau()

    def baum(self,x,d,h,r,n=240,tones=(1,1,2,2,3),*,z=None,trunk=.15,core=5,droop=0.):
        if not seen(x,d,5.):
            return
        n = round(1.65*n)
        z = land(x,d) if z is None else z
        look = Random(round(x*977)+round(d*389))
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.vertical(x,d,z-.1,z+.6*h,.026*h+.012,'Bark',.018*h,5)
        middle, tall, first = h*(1+trunk)/2, h*(1-trunk)/2, look.uniform(0,pi)
        lobes = [(0.,0.,-.05,.73),(look.uniform(-.24,.24),look.uniform(-.24,.24),.49,.59)]
        for j in range(5):
            t = first+j*2*pi/5+look.uniform(-.23,.23)
            length = look.uniform(.42,.69)
            a,b,c = length*cos(t),length*sin(t),look.uniform(-.43,.3)
            lobes.append((a,b,c,look.uniform(.4,.62)))
            if r>.43:
                self.wood.tube((x,d,z+.27*h),(x+r*a,d+r*b,z+middle+tall*c),h*.016,'Bark',h*.007,5)
        total = sum(q*q for *_,q in lobes)
        for a,b,c,q in lobes:
            m, start = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.72*(j+.5)/m
                e, t = sqrt(1-s*s), start+2.39996*j
                o = Vector((e*cos(t),e*sin(t),s))
                f = q*look.uniform(.88,1.08)
                px, pd, pz = x+(a+o.x*f)*r, d+(b+o.y*f)*r, z+middle+(c+o.z*f)*tall
                round_ = Vector((-sin(t),cos(t),0))
                along = round_.lerp(o.cross(round_),look.random())
                along = (along+o*look.uniform(-.34,.34)-Vector((0,0,droop))).normalized()
                wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
                l = max(.04,r*look.uniform(.085,.14))
                i = look.choice(tones)
                if s < -.2 and look.random() < .6:
                    i = 0 if core == 5 else 9 if core == 13 else 6
                self.leaves.face([xyz(px+w.x,pd+w.y,pz+w.z) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],i)
        ring = [[xyz(x+r*q*cos(j*pi/3),d+r*q*sin(j*pi/3),z+middle+tall*c) for j in range(6)]
                for c,q in ((-.8,.4),(-.1,.78),(.62,.5))]
        for low,high in zip(ring,ring[1:]):
            for j in range(6):
                self.leaves.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],core)
        self.leaves.face(ring[2],core)
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.draw('Stämme',0,0,0)


def frei(x,d,r):
    return plots.reserve(x,d,r,r)


def haus(p,x,d,angle,w,t,stock=3,wand='Backstein',dach='Ziegel braun',*,z=None,art='sattel',laden=False,gauben=2,
         kamine=1,zier='Kreide',hoch=3.3,first=None,achse=2.35):
    """A town house of w x t metres. Only the sides towards the camera get windows."""
    q = Bau(p,x,d,land(x,d) if z is None else z,angle,metre)
    look, h = Random(round(x*811)+round(d*613)), stock*hoch+.7
    first = first or t*.4
    q.walls(w,t,-2.,h,wand)
    for k in range(4):
        long, off = (t,w/2) if k%2 else (w,t/2)
        s = q.side(k,off)
        if not s.faces():
            continue
        n = max(2,round(long/achse))
        step, door = long/(n+.2), look.randrange(n) if k == 0 else -1
        s.pane(0,-.3,long,1.1,'Basaltlava',-.05)
        s.block(0,-.12,h-.2,long+.2,.4,.45,zier)
        for j in range(stock):
            low, high, wide = .7+j*hoch+.85, hoch*.58, min(1.35,step*.55)
            if laden and not j:
                s.pane(0,.75,long*.95,2.5,look.choice(('honey','amber','cool')),-.08)
                s.block(0,-.55,3.45,long*.96,1.1,.22,look.choice(('Kreide','a9443a','48694f','iron')))
                continue
            for i in range(n):
                u = (i-(n-1)/2)*step
                if i == door and not j:
                    s.pane(u,.1,1.7,3.,zier,-.06)
                    s.pane(u,.1,1.15,2.6,look.choice(('5d3b2a','31483c','2f3f55')),-.1)
                    continue
                s.pane(u,low-.22,wide+.45,high+.45,zier,-.06)
                s.pane(u,low,wide,high,look.choice(scheiben),-.1)
    if art == 'flach':
        q.block(0,0,h+.2,w+.2,t+.2,.5,zier)
        q.block(0,0,h+.45,w-.7,t-.7,.2,'Kiesdach')
        q.block(-.2*w,.1*t,h+1.3,.3*w,.35*t,1.6,'zinc')
        return q
    if art == 'walm':
        q.hip(w,t,h,first,dach)
    else:
        q.gable(w,t,h,first,dach,wand)
    for k in (0,2):
        s = q.side(k,t/2)
        if not s.faces():
            continue
        room = w if art != 'walm' else max(2.4,w-t*.9)
        for i in range(gauben):
            u, low, deep = ((i+.5)/gauben-.5)*room, h+.24*first, .56*t/2
            s.block(u,deep/2+.12*t,low+.75,1.6,deep,1.5,wand)
            s.pane(u,low+.2,1.05,1.1,look.choice(scheiben),.12*t-.04)
            s.add([(u-1.05,.12*t-.3,low+1.4),(u+1.05,.12*t-.3,low+1.4),(u+1.05,.12*t+deep+.5,low+1.4),(u-1.05,.12*t+deep+.5,low+1.4),
                   (u,.12*t-.3,low+2.2),(u,.12*t+deep+.9,low+2.2)],[(0,4,5,3),(4,1,2,5),(0,1,4)],dach)
    for i in range(kamine):
        q.block((.36 if i else -.36)*w,look.uniform(-.14,.1)*t,h+first*.95,.7,1.1,2.2,'Backstein dunkel')
    return q


dächer = ('Ziegel rot','Ziegel rot','Ziegel braun','Ziegel braun','Ziegel anthrazit','Ziegel anthrazit','Ziegel anthrazit','Ziegel hell','Schiefer')
wände = ('Backstein','Backstein dunkel','Klinker',*putz.values(),'Putz f1e6cf','Putz f0d9a8')
los = Random(41061)


def zeile(p,P,Q,*,tief=(9.5,12.),stock=(2,3,3,4),breit=(6.4,9.),laden=0.,luecke=0.):
    """A row of houses along a kerb. The street is on the right on the way from P to Q."""
    a = atan2(Q[1]-P[1],Q[0]-P[0])
    long, at = hypot(Q[0]-P[0],Q[1]-P[1])/metre, 0.
    while at < long-5.5:
        w = min(los.uniform(*breit),long-at)
        if long-at-w < 5.5:
            w = long-at
        t = los.uniform(*tief)
        u, v = (at+w/2)*metre, t/2*metre
        x, d = P[0]+u*cos(a)-v*sin(a), P[1]+u*sin(a)+v*cos(a)
        at += w
        if not seen(x,d,5.) or los.random() < luecke or not plots.reserve(x,d,(w-.3)*metre,(t-.3)*metre,a):
            continue
        wand, art = los.choice(wände), los.choices(('sattel','walm','flach'),(9,1.2 if w > 7.6 else 0,1.1))[0]
        haus(p,x,d,a,w-.05,t,los.choice(stock),wand,los.choice(dächer),art=art,laden=los.random()<laden,
             gauben=los.choice((0,1,2,2)),kamine=los.choice((1,1,2)),first=t*los.uniform(.34,.46),
             zier='Werkstein' if wand in ('Backstein','Backstein dunkel','Klinker') else 'Kreide')


group('13  •  Unterstadt am Geroweiher')
for i,(near,far) in enumerate(((-8.95,-2.35),(-17.05,-10.55),(-25.15,-18.65),(-33.25,-26.75),(-41.35,-34.85))):
    p = Bau()
    for a,b in ((-23.5,-13.3),(-12.,-1.25),(1.25,12.),(13.3,23.5)):
        if (i,a) in ((0,-12.),(1,1.25)):
            continue                          # the green Geroplatz and the cotton mill
        if i < 4:
            zeile(p,stadt(a,near),stadt(b,near),laden=.25 if i%2 else .1)
        zeile(p,stadt(b,far),stadt(a,far),laden=.1)
        if i < 4:
            zeile(p,stadt(b,near+1.9),stadt(b,far-1.9),tief=(8.,10.))
            zeile(p,stadt(a,far-1.9),stadt(a,near+1.9),tief=(8.,10.))
    p.draw(f'Unterstadt • {i+1}',0,0,0)

# A spinning mill with stair tower and chimney stands for the textile town. It copies no particular one.
spinnerei = Bau()
x, d = stadt(6.9,-14.6)
plots.reserve(x,d,9.6,3.2,ost,fixed=True)
mill = Bau(spinnerei,x,d,flat,ost,metre)
w, t, h = 58.,16.,15.6
mill.block(0,0,h/2-1,w,t,h+2,'Klinker')
mill.block(0,0,h,w+.8,t+.8,.6,'Werkstein')
mill.hip(w,t,h+.3,3.2,'Ziegel anthrazit',out=.5,ridge=w-9)
for k,n,long in ((0,13,w),(3,4,t),(1,4,t)):
    f = mill.side(k,(t if k == 0 else w)/2)
    if f.faces():
        f.block(0,-.12,.2,long+.3,.4,1.5,'Werkstein')
        for i in range(n+1):
            f.block((i/n-.5)*(long-.8),-.2,h/2,.8,.5,h,'Backstein dunkel')
        for i in range(n):
            for j in range(4):
                u, low = ((i+.5)/n-.5)*(long-.8), 1.2+3.7*j
                arch(f,u,-.06,low-.2,3.1,3.1,.7,'Werkstein',5)
                arch(f,u,-.13,low,2.6,2.7,.55,los.choice(scheiben),5)
for i in range(6):
    mill.block((i-2.5)*8.4,-3.6,h+2.4,2.6,4.2,1.2,'zinc')
mill.block(-31.6,-3.,9.6,6.4,7.4,21.2,'Klinker')
mill.block(-31.6,-3.,20.2,7.,8.,.6,'Werkstein')
Bau(mill,-31.6,-3.).hip(6.4,7.4,20.4,4.6,'Ziegel anthrazit',ridge=.3)
f = Bau(mill,-31.6,-6.7)
for j in range(4):
    arch(f,0,-.08,2.4+3.7*j,1.7,2.4,.8,los.choice(scheiben),6)
lathe(mill,24.,12.6,[(-1,2.1),(3.4,2.),(3.5,1.7),(33.,1.1),(33.2,1.35),(34.6,1.3)],'Klinker',12)
for z in (12.,22.,30.):
    lathe(mill,24.,12.6,[(z,1.7-.6*(z-3.5)/29.5+.07),(z+.7,1.7-.6*(z-2.8)/29.5+.07)],'Backstein dunkel',12)
spinnerei.draw('Alte Spinnerei',0,0,0)
band('Continuous park',[stadt(p,-5.75) for p in (-12.,-9.,-6.,-3.,-1.3)],-3.25,3.25,'Rasen',.02,2)
band('Gravel',[stadt(p,-5.6+.5*sin(.6*p)) for p in range(-12,0)],-.2,.2,'Kies',.04)
band('Gravel',[stadt(-6.4+.12*q,-5.75+q) for q in (-3.2,-1.6,0.,1.6,3.2)],-.2,.2,'Kies',.045)

group('20  •  Münster St. Vitus')


def lanzette(u,w,wide,high,steps=5):
    """Outline of a pointed window on an equilateral arch."""
    a, s = wide/2, w+high-.866*wide
    bow = [(u-a+wide*cos(pi/3*i/steps),s+wide*sin(pi/3*i/steps)) for i in range(steps+1)]
    return [(u-a,w),(u+a,w),*bow,*((2*u-x,z) for x,z in bow[-2::-1])]


def spitz(p,u,w,wide,high,*,glas=kirchenglas,rand=.42,bahnen=2):
    """A Gothic window: surround, glass, mullions and a round light under the point."""
    for pts,v,m in ((lanzette(u,w-.3,wide+2*rand,high+.3+rand*1.6),-.12,'Tuff hell'),(lanzette(u,w,wide,high),-.2,glas)):
        p.add([(x,v,z) for x,z in pts],[tuple(range(len(pts)))],m)
    s = w+high-.866*wide
    for i in range(1,bahnen):
        p.block(u+(i/bahnen-.5)*wide,-.26,(w+s+.2*wide)/2,.24,.16,s+.2*wide-w,'Tuff hell')
    p.block(u,-.26,s+.1*wide,wide,.14,.2,'Tuff hell')


def rundbogen(p,u,w,wide,high,*,glas=kirchenglas,rand=.4,v=-.12,steps=8):
    """A Romanesque window or blind arch."""
    arch(p,u,v,w-.2,wide+2*rand,high+.2+rand,wide/2+rand,'Tuff hell',steps)
    arch(p,u,v-.08,w,wide,high,wide/2,glas,steps)


def bogenfries(p,wide,w,n):
    """Cornice on a row of small round arches."""
    p.block(0,-.22,w+.25,wide+.4,.5,.5,'Tuff hell')
    for i in range(n+1):
        p.block((i/n-.5)*(wide-.5),-.16,w-.3,.36,.34,.7,'Tuff hell')


def fiale(p,u,v,w,wide,high):
    """A pinnacle with its finial."""
    p.block(u,v,w+.14*high,wide,wide,.28*high,'Tuff hell')
    lathe(p,u,v,[(w+.28*high,wide*.62),(w+.94*high,.07)],'Tuff',4,pi/4)
    lathe(p,u,v,[(w+.84*high,.05),(w+.9*high,.26),(w+high,.03)],'Tuff hell',5)


münster = Bau()
dom = Bau(münster,*lay(0,0),0.,bearing+radians(2.5),metre)

# Nave: six bays with a pent-roofed aisle and round-arched windows.
dom.block(.5,0,7.25,25,10,18.5,'Tuff')
dom.gable(25.4,10,16.5,6.8,'Schiefer','Tuff')
dom.block(.5,0,2.2,25,20.8,8.4,'Tuff')
for s in (0,2):
    q = dom.side(s,0)
    x = .5 if s == 0 else -.5
    q.add([(x-12.7,-10.9,6.3),(x+12.7,-10.9,6.3),(x+12.7,-5,10.8),(x-12.7,-5,10.8)],[(0,1,2,3)],'Schiefer')
    q = Bau(q,x,-5)
    bogenfries(q,25,15.8,36)
    g = Bau(q,0,-5.4)
    bogenfries(g,25,5.7,36)
    g.block(0,-.2,.2,25,.6,1.4,'Basaltlava')
    for i in range(7):
        u = (i/6-.5)*24.6
        q.block(u,-.15,13.4,.8,.4,5.,'Tuff hell')
        g.block(u,-.15,2.9,.8,.4,5.6,'Tuff hell')
        if i < 6:
            rundbogen(q,u+2.05,11.9,1.5,3.1)
            rundbogen(g,u+2.05,1.9,1.9,2.9)
for u in (-6.5,-.5,5.5):
    dom.block(u,-3.5,19.6,1.3,2.,1.2,'Schiefer')

# Westwork: two storeys as wide as the whole church, with the octagon rising from its roof.
dom.block(-19.5,0,6.,15,21,16.6,'Tuff')
frieze(dom,-19.5,0,[(14.2,16,22),(14.5,16,22),(19.2,11.6,11.6)],'Schiefer')
for k,wide in ((0,15.),(3,21.)):
    f = Bau(dom,-19.5,0).side(k,10.5 if k == 0 else 7.5)
    n = 4 if k == 0 else 6
    f.block(0,-.2,.3,wide+.3,.6,1.6,'Basaltlava')
    bogenfries(f,wide,13.4,20 if k == 0 else 28)
    f.block(0,-.18,7.2,wide+.2,.45,.45,'Tuff hell')
    for i in range(n+1):
        f.block((i/n-.5)*(wide-.7),-.15,7.,.8,.4,13.,'Tuff hell')
    for i in range(n):
        u = ((i+.5)/n-.5)*(wide-.7)
        rundbogen(f,u,8.6,1.8,3.7,glas=kirchenglas if (i+k)%2 else 'Tuff')
        if k == 0 or i not in (2,3):
            rundbogen(f,u,1.7,2.,4.2,glas='Tuff' if (i+k)%2 else kirchenglas)
    if k == 3:
        for i,m in enumerate(('Tuff hell','Basaltlava','Werkstein','Basaltlava')):
            arch(f,0,-.3-.06*i,0.,4.8-.7*i,6.2-.45*i,2.4-.35*i,m,9)
        arch(f,0,-.6,0.,2.,4.5,1.,'5d3b2a',9)
        lathe(Bau(f,0,-.34,10.6),0,0,[(-.01,1.5),(.01,1.5)],'Tuff hell',4)
achteck = [(6.3,-3.8),(6.3,3.8),(3.8,6.3),(-3.8,6.3),(-6.3,3.8),(-6.3,-3.8),(-3.8,-6.3),(3.8,-6.3)]
turm = Bau(dom,-17.5,0)


def okt(rows,m):
    rings(turm,[[(x*q,y*q,z) for x,y in achteck] for z,q in rows],m)


okt([(14.,1.),(26.,1.)],'Tuff')
okt([(25.7,1.05),(26.6,1.07)],'Tuff hell')
okt([(26.6,1.1),(35.,.02)],'Schiefer')
for k in (0,1,2,3,.5,1.5,2.5,3.5):
    broad = k == int(k)
    f = turm.side(k,6.3 if broad else 7.14)
    long = 7.6 if broad else 3.54
    for s in (-1,1):
        f.block(s*(long/2-.35),-.12,21.9,.7,.35,7.6,'Tuff hell')
    for i in range(9 if broad else 4):
        n = 8 if broad else 3
        f.block((i/n-.5)*(long-.6),-.12,25.2,.36,.3,.8,'Tuff hell')
    if broad:
        spitz(f,0,19.4,3.1,5.3)
        f.block(0,-.2,18.7,long,.45,.4,'Tuff hell')
turm.vertical(0,0,34.6,37.2,.13,'iron')
turm.block(0,0,36.4,1.3,.2,.2,'iron')
lathe(turm,0,0,[(34.7,.1),(35.1,.42),(35.5,.1)],'bronze',8)

# Gothic choir. The wall between its buttresses is mostly window.
dom.block(18.7,0,8.35,11.6,9.2,20.7,'Tuff')
lathe(dom,24.5,0,[(-2,4.98),(18.7,4.98)],'Tuff',8,pi/8)
dom.block(18.7,0,18.5,11.8,9.9,.7,'Tuff hell')
lathe(dom,24.5,0,[(18.15,5.3),(18.85,5.45)],'Tuff hell',8,pi/8)
chor = Bau(dom,18.7,0)
chor.gable(11.18,9.2,18.8,6.7,'Schiefer','Tuff')
# The roof turns round the apse in the same plane as the long sides.
saumlinie = [(0,-4.95),(2.05,-4.95),(4.95,-2.05),(4.95,2.05),(2.05,4.95),(0,4.95)]
dom.add([(24.5+x,y,18.29) for x,y in saumlinie]+[(24.5,0,25.5)],[(i,i+1,6) for i in range(5)],'Schiefer')
s = chor.side(0,4.6)
for u in (-3.6,.9,5.4):
    spitz(s,u,7.6,2.3,9.8)
apsis = Bau(dom,24.5,0)
for k in (.5,1,1.5):
    spitz(apsis.side(k,4.6),0,4.6,2.1,12.8)


def strebe(p,u,off=0.):
    """A buttress with one set-off and a pinnacle."""
    p.block(u,-1.1-off,5.4,1.1,2.2,14.8,'Tuff')
    p.block(u,-.75-off,14.4,.95,1.5,4.,'Tuff')
    p.add([(u-.6,-2.3-off,12.4),(u+.6,-2.3-off,12.4),(u+.6,-1.4-off,13.8),(u-.6,-1.4-off,13.8)],[(0,1,2,3)],'Schiefer')
    fiale(p,u,-.95-off,16.4,.95,4.6)


for u in (-5.6,-1.35,3.15):
    strebe(s,u)
for k in (.25,.75,1.25):
    strebe(apsis.side(k,4.9),0)
lathe(dom,13.6,0,[(24.2,1.),(28.3,.95),(28.4,1.3),(33.6,.05)],'Schiefer',8,pi/8)

# Sacristy with its steep gable, and the Chapel of the Cross.
sakristei = Bau(dom,19.4,-8.3)
sakristei.block(0,0,3.75,12,7.4,11.5,'Tuff')
sakristei.gable(12,7.4,9.5,5.2,'Schiefer','Tuff',along=False)
kapelle = Bau(dom,-1.4,-12.1)
kapelle.block(0,0,2.1,10.3,6.4,8.2,'Tuff')
kapelle.gable(10.3,6.4,6.2,5.2,'Schiefer','Tuff',along=False)
for p,wide,front in ((sakristei,12,3.7),(kapelle,10.3,3.2)):
    f = p.side(0,front)
    for s in (-1,1):
        f.block(s*(wide/2-.4),-.5,3.4,1.2,1.4,7.6,'Tuff')
        f.add([(s*(wide/2-.4)+a,b,c) for a,b,c in ((-.6,-1.2,7.2),(.6,-1.2,7.2),(.6,-.02,8.8),(-.6,-.02,8.8))],[(0,1,2,3)],'Schiefer')
    f.block(0,-.2,-.2,wide,.5,1.6,'Basaltlava')
f = sakristei.side(0,3.7)
for u in (-3.3,0,3.3):
    spitz(f,u,5.6,1.5,3.4)
    rundbogen(f,u,1.2,1.4,2.4)
spitz(f,0,10.3,1.1,2.2,bahnen=1)
spitz(kapelle.side(0,3.2),0,2.2,3.,5.6,bahnen=3)
lathe(dom,13.2,-12.1,[(-2,1.4),(12.4,1.4),(12.5,1.7),(16.4,.05)],'Tuff',8,pi/8)
lathe(dom,13.2,-12.1,[(12.52,1.72),(16.45,.06)],'Schiefer',8,pi/8)
münster.draw('Münster St. Vitus',0,0,0)

group('21  •  Rathaus Abtei')
rathaus = Bau()
rat = Bau(rathaus,*lay(0,0),0.,bearing,metre)


def trakt(u,v,w,t,along=True,*,first=6.,wand=10.5,achse=3.3):
    """A two-storey wing of the abbey in brick with bands of light stone."""
    q = Bau(rat,u,v)
    q.block(0,0,wand/2-1,w,t,wand+2,'Klinker')
    q.block(0,0,wand,w+.7,t+.7,.5,'Werkstein')
    q.gable(w,t,wand+.2,first,'Schiefer','Klinker',along=along)
    for k in range(4):
        f, long = q.side(k,(t if k%2 == 0 else w)/2), w if k%2 == 0 else t
        if not f.faces():
            continue
        n = round(long/achse)
        f.block(0,-.12,.2,long+.2,.4,1.4,'Werkstein')
        f.block(0,-.1,.52*wand,long,.3,.45,'Werkstein')
        for i in range(n+1):
            f.block((i/n-.5)*(long-.6),-.1,wand/2,.65,.35,wand-.8,'Werkstein')
        for i in range(n):
            x = ((i+.5)/n-.5)*(long-.6)
            for low in (1.7,.63*wand):
                f.pane(x,low-.25,1.75,.29*wand,'Werkstein',-.12)
                f.pane(x,low,1.25,.24*wand,look.choice(scheiben),-.18)
            if (k%2 == 0) == along and i%2:
                f.block(x,1.6,wand+1.9,1.1,1.8,1.3,'Schiefer')
                f.pane(x,wand+1.45,.7,.75,'smoke',.68)
    return q


look = Random(1794)
süd = trakt(-45,13,34,10)
trakt(-56.5,38,11,40,False)
trakt(-40.5,63,43,11)
trakt(13,50,60,10.5,first=4.6,wand=9.2)
f = süd.side(0,5)
f.block(1.7,-.5,5.4,13.6,1.,10.8,'Klinker')
for i in range(5):
    f.block(1.7+(i/4-.5)*13,-1.1,5.6,.8,.4,10.2,'Werkstein')
for i in range(4):
    x = 1.7+((i+.5)/4-.5)*13
    for low in (1.7,6.7):
        f.pane(x,low-.25,2.,3.1,'Werkstein',-1.02)
        f.pane(x,low,1.45,2.55,look.choice(scheiben),-1.08)
f.block(1.7,-.7,10.9,14.4,1.7,.6,'Werkstein')
polygon(f,[(-5.3,11.2),(8.7,11.2),(1.7,15.2)],-1.2,1.,'Werkstein')
polygon(f,[(-3.6,11.5),(7.,11.5),(1.7,14.5)],-1.3,.1,'Kreide')
arch(f,12.2,-.25,0.,4.4,5.2,2.2,'Werkstein',9)
arch(f,12.2,-.33,0.,3.2,4.5,1.6,'reveal',9)
rathaus.draw('Rathaus Abtei',0,0,0)

group('22  •  Museum Abteiberg')
museum = Bau()
platz = -.34                                  # level of the granite square
hügel = Bau(museum,2.25,1.1,platz,bearing+radians(10.6),.135)


def halle(u,v,size=10.4,eave=3.,zähne=3,rise=2.7):
    """One of the seven halls under zinc. The upright, glazed side of each tooth faces north."""
    q, m = Bau(hügel,u,v), size/2
    q.walls(size,size,-4.2,eave,'Zink')
    for k in (0,3):
        f = q.side(k,m)
        f.pane(0,-3.7,size-.5,2.3,'Museumsglas',-.08)
        for i in range(5):
            f.block((i/4-.5)*(size-.1),-.05,.8,.14,.16,4.4,'Zink')
        for z in (-1.35,.8):
            f.block(0,-.06,z,size+.1,.22,.2,'Zink')
    for i in range(zähne):
        a, b = -m+size*i/zähne, -m+size*(i+1)/zähne
        q.add([(-m,a,eave),(m,a,eave),(m,b,eave+rise),(-m,b,eave+rise),(-m,b,eave),(m,b,eave)],[(0,1,2,3),(0,3,4),(1,5,2)],'Zink')
        q.pane(0,eave,-size,rise,'Museumsglas',b+.01)
        q.block(0,b-.08,eave+rise,size+.35,.4,.3,'Zinkfalz')
        for j in range(7):
            x = (j/6-.5)*(size-.2)
            q.tube((x,a+.05,eave+.02),(x,b-.1,eave+rise-.03),.12,'Zink',n=4)
        for x in (-m,m):
            q.tube((x,a,eave),(x,b,eave+rise),.15,'Zinkfalz',n=4)


for u,v in ((35.5,30.3),(47.,30.3),(29.7,18.8),(41.3,18.8),(58.8,18.8),(47.3,6.6),(58.8,6.6)):
    halle(u,v)

# The square, with the exhibition cube on its west side and the marble entrance pavilion.
hügel.block(11,34,-2.4,27,25,4.8,'Granit')
f = Bau(hügel,11,21.5)
f.pane(0,-3.7,25.5,3.,'Museumsglas',-.08)
for i in range(14):
    f.block((i/13-.5)*25.5,-.15,-2.2,.22,.25,3.2,'Zinkfalz')
f.block(0,.1,.45,27,.35,1.1,'Granit')
würfel = Bau(hügel,6,34.5)
würfel.block(0,0,4.,13,13,9.,'Sandstein')
würfel.block(0,0,8.6,13.4,13.4,.4,'Werkstein')
f = würfel.side(0,6.5)
f.pane(-2.6,1.2,4.6,4.6,'Werkstein',-.05)
f.pane(-2.6,1.5,4.,4.,'Spiegelglas',-.12)
f.pane(3.6,5.6,3.8,1.3,'Spiegelglas',-.08)
f = würfel.side(3,6.5)
f.pane(0,.4,8.,1.6,'Spiegelglas',-.08)
hügel.block(15.6,40.4,2.6,5.4,5.4,5.4,'Zink')
for i in range(4):
    hügel.block(15.6+(i/3-.5)*5.2,37.64,2.6,.16,.14,5.3,'Zinkfalz')
tempel = Bau(hügel,18.2,27.8)
tempel.block(0,0,.2,8.4,8.4,.5,'Marmor')
for i in (-1,1):
    for j in (-1,1):
        tempel.block(i*2.7,j*2.7,2.9,1.7,1.7,5.,'Marmor')
tempel.block(0,0,5.7,7.6,7.6,1.1,'Marmor')
tempel.block(0,0,6.6,4.4,4.4,1.,'Marmor')
tempel.block(0,0,2.6,4.6,4.6,4.6,'cool')
tempel.pane(0,.5,2.3,3.6,'Fensterlicht',-2.36)

# Office tower in sandstone. Its south-west corner opens in a rippling curtain of glass.
turm = Bau(hügel,24.6,46.4)
m, cut, high = 5.75, 5.6, 15.2
rings(turm,[[(x,y,z) for x,y in ((-m+cut,-m),(m,-m),(m,m),(-m,m),(-m,-m+cut))] for z in (-1.,high)],'Sandstein')


def vorhang(t,out=0.):
    wave = .55+.5*sin(t*6*pi)+out
    return -m+cut*t-wave*.7071, -m+cut*(1-t)-wave*.7071


for i in range(24):
    (a,b), (p,q) = vorhang(i/24), vorhang((i+1)/24)
    turm.add([(a,b,.2),(p,q,.2),(p,q,high-.8),(a,b,high-.8)],[(0,1,2,3)],'Spiegelglas')
for z,t0,t1 in ((3.3,0.,.6),(6.9,.22,.82),(10.5,.42,1.),(high-.8,0.,1.)):
    for i in range(10):
        (a,b), (p,q) = (vorhang(t0+(t1-t0)*k/10,1.1) for k in (i,i+1))
        (e,g), (r,w) = (vorhang(t0+(t1-t0)*k/10,-.8) for k in (i,i+1))
        rings(turm,[[(a,b,h),(p,q,h),(r,w,h),(e,g,h)] for h in (z,z+(1.1 if z < high-1 else .8))],'Marmor' if z < high-1 else 'Sandstein')
for k,u,long in ((0,cut/2,2*m-cut-.9),(3,-cut/2,2*m-cut-.9)):
    f = turm.side(k,m)
    for j in range(4):
        f.pane(u,1.6+3.55*j,long,1.7,'Spiegelglas',-.07)
        f.block(u,-.05,1.5+3.55*j,long+.3,.25,.22,'Werkstein')
turm.block(.8,.8,high+.6,7.,7.,1.4,'Zink')

# Workshops at the back and the round room with its folded dome between the halls.
hügel.block(41.5,47.5,2.6,22,12,8.4,'Sandstein')
hügel.block(41.5,47.5,7.,22.5,12.5,.5,'Zinkfalz')
Bau(hügel,41.5,41.5).pane(0,3.6,20.5,2.,'Spiegelglas',-.08)
lathe(hügel,52.9,24.8,[(-3,4.),(3.4,4.)],'Sandstein',16)
rings(hügel,[[(52.9+r*(1.06 if i%2 else .92)*cos(i*pi/10),24.8+r*(1.06 if i%2 else .92)*sin(i*pi/10),z) for i in range(20)]
             for z,r in ((3.3,4.2),(5.,3.6),(6.6,.9))],'Zink')
museum.draw('Museum Abteiberg',0,0,0)

group('23  •  Terrassen am Museum')
stufe, oben, terrassen = .165, platz-.5, 5
links, rechts = 2.1, 12.8


def saum(i,x):
    """Southern edge of terrace i, counted from the top. The brick walls swing like rice terraces."""
    bow = .95*sin(1.02*x-3.5)-.42*sin(1.9*x+.6)
    return 2.35-.98*i+(.2+.24*i)*bow+.24*sin(1.6*x+1.4*i)+.16*max(0.,x-9.6)**2


xs = [links+(rechts-links)*i/96 for i in range(97)]
mauern = Bau()
for i in range(terrassen):
    z = oben-stufe*i
    grid_mesh('Contour field',96,3,lambda a,b:xyz(xs[a],saum(i,xs[a])+((saum(i-1,xs[a]) if i else 4.9)+.02-saum(i,xs[a]))*b/3,z),'Rasen')
    for x,q in zip(xs,xs[1:]):
        a, b = saum(i,x), saum(i,q)
        mauern.add([(x,a,z-stufe-.04),(q,b,z-stufe-.04),(q,b,z+.02),(x,a,z+.02)],[(0,1,2,3)],'Gartenziegel')
        mauern.add([(x,a-.02,z+.02),(q,b-.02,z+.02),(q,b+.06,z+.04),(x,a+.06,z+.04),(q,b-.02,z-.01),(x,a-.02,z-.01)],
                   [(0,1,2,3),(5,4,1,0)],'Werkstein')
    for x in (links,rechts):
        a, b = saum(i,x), saum(i-1,x) if i else 4.6
        mauern.add([(x,a,-1.75),(x,b,-1.75),(x,b,z+.02),(x,a,z+.02)],[(0,1,2,3) if x > 5 else (3,2,1,0)],'Gartenziegel')
# Steps from the garden to the square, along the western wall.
for i in range(22):
    d, z = -2.4+.255*i, -1.64+(platz+1.64)*(i+1)/22
    mauern.block(links-.32,d+.13,z-.25,.64,.26,.5,'Granit')
for x in (links-.67,links+.01):
    mauern.add([(x-.05,-2.45,-1.75),(x+.05,-2.45,-1.75),(x+.05,3.3,-1.75),(x-.05,3.3,-1.75),
                (x-.05,-2.45,-1.42),(x+.05,-2.45,-1.42),(x+.05,3.3,platz+.12),(x-.05,3.3,platz+.12)],
               [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Granit')
mauern.draw('Terrassenmauern',0,0,0)

group('24  •  Abteigarten')
blumen = [foliage('Blüte '+h,h) for h in ('f4efe2','f1c545','e0607a','a67cc4','e88b45','4f7f38','6d9d45')]
hecken, beete = Batch(laub), Batch(blumen)
grün = Random(1985)


def hecke(way,wide=.15,high=.17,*,tones=(1,1,0,2),dense=15,z=None,batch=None):
    """A clipped hedge: small leaves on a solid core."""
    batch = batch or hecken
    left, right = beside(way,-wide/2), beside(way,wide/2)
    for i in range(len(way)-1):
        (a,b), (p,q), (e,f), (g,h) = left[i], left[i+1], right[i], right[i+1]
        la, lb = ((land(*way[k][:2]) if z is None else z) for k in (i,i+1))
        low = [xyz(a,b,la-.03),xyz(p,q,lb-.03),xyz(g,h,lb-.03),xyz(e,f,la-.03)]
        top = [xyz(a,b,la+high*.93),xyz(p,q,lb+high*.93),xyz(g,h,lb+high*.93),xyz(e,f,la+high*.93)]
        batch.face(top[::-1],1)
        batch.face([low[3],low[2],top[2],top[3]],0)
        batch.face([low[1],low[0],top[0],top[1]],0)
        long = hypot(p-a,q-b)
        for _ in range(max(2,round(long*dense))):
            t, side = grün.random(), grün.random()
            u, v = a+(p-a)*t+(e-a)*side, b+(q-b)*t+(f-b)*side
            if grün.random() < .5:
                c = xyz(u,v,la+(lb-la)*t+high*grün.uniform(.92,1.08))
            else:
                near = side < .5
                k = (0. if near else 1.)
                u, v = a+(p-a)*t+(e-a)*k, b+(q-b)*t+(f-b)*k
                c = xyz(u,v,la+(lb-la)*t+high*grün.uniform(.1,.95))
            x = Vector([grün.uniform(-1,1) for _ in range(3)]).normalized()*grün.uniform(.028,.05)
            y = x.orthogonal().normalized()*x.length*.7
            batch.face([c-x,c-y,c+x,c+y],grün.choice(tones))


def bunt(x,d,z,wide,deep,count,tones,high=.05):
    """Flowers scattered over a bed."""
    for _ in range(count):
        c = xyz(x+grün.uniform(-.5,.5)*wide,d+grün.uniform(-.5,.5)*deep,z+grün.uniform(.3,1.)*high)
        a = grün.uniform(0,pi)
        x_, y_ = Vector((cos(a),sin(a),grün.uniform(-.4,.4)))*.028, Vector((-sin(a),cos(a),grün.uniform(-.2,.6)))*.022
        beete.face([c-x_,c-y_,c+x_,c+y_],grün.choice(tones))


# Hedges and flowers follow the curved walls.
for i in range(terrassen):
    z = oben-stufe*i
    way = [(x,saum(i,x)+.2) for x in xs[1:-1]]
    for a,b in ((2,30),(34,62),(66,92)):
        hecke(way[a:b],.17,.15,z=z)
    tones = ((0,5,3),(2,5,0),(1,5,4),(3,5,2),(0,5,1))[i]
    for x,d in way[::1]:
        bunt(x,d+.24,z,.12,.14,5,tones)
for a,b in ((0,30),(34,60),(64,96)):
    hecke([(x,saum(4,x)-.22) for x in xs[a:b]],.2,.14,z=-1.65,tones=(1,2,2,3))

# Baroque parterre: four box-edged beds round a basin.
garten = Bau()
px, pd = 5.8,-5.4
for i,(way,wide) in enumerate(((line([(1.8,-2.75),(3.8,-3.55),(5.8,-3.7),(8.7,-3.55),(11.4,-2.6),(12.6,-1.2)]),.17),
                      ([(px,-3.6),(px,-4.4),(px,-5.2),(px,-6.2),(px,-7.),(px,-7.9)],.2),
                      ([(2.6+.4*j,pd) for j in range(17)],.17),
                      (line([(1.8,-2.75),(2.,-4.4),(2.6,-6.2),(3.8,-7.4),(5.8,-7.75),(8.6,-7.4),(10.4,-6.),(11.4,-4.2),(11.4,-2.6)]),.15))):
    band('Gravel',way,-wide,wide,'Kies',.035+.008*i)
for sx in (-1,1):
    for sd in (-1,1):
        bx, bd_ = px+sx*1.5, pd+sd*.98
        w, t = 1.05, .55
        ring = [(bx-w,bd_-t),(bx,bd_-t),(bx+w,bd_-t),(bx+w,bd_+t),(bx,bd_+t),(bx-w,bd_+t),(bx-w,bd_-t)]
        hecke(ring,.12,.13,dense=20)
        for k in range(3):
            q = bx+(k-1)*.62
            bunt(q,bd_,land(q,bd_),.5,.8,95,((0,1,5),(2,0,5),(4,1,5),(3,0,5))[(k+sx+sd)%4],.09)
        lathe(garten,bx-w*sx*.98,bd_-t*sd*.98,[(land(bx,bd_)-.05,.13),(land(bx,bd_)+.42,.02)],'Laub 3f6130',6)
z = land(px,pd)
lathe(garten,px,pd,[(z,.5),(z+.13,.5),(z+.13,.43),(z+.06,.43)],'Granit',20)
lathe(garten,px,pd,[(z+.1,.42),(z+.1,.01)],'Spiegelglas',20,caps=False)
lathe(garten,px,pd,[(z,.07),(z+.2,.05),(z+.22,.17),(z+.26,.17),(z+.27,.03),(z+.4,.02)],'Granit',10)

# Old town wall round the garden, with its two round brick towers.
wall = line([(1.3,-2.2),(1.2,-5.),(1.5,-7.9),(3.8,-8.35),(7.,-8.5),(10.4,-8.35),(12.3,-7.9),(12.9,-5.4),(12.8,-2.),(12.9,1.6)],.5)
mauerzug(garten,wall,.14,.36,'Feldbrand')
for x,d,r in ((1.5,-8.2,.5),(12.5,-8.1,.56)):
    z = land(x,d)
    lathe(garten,x,d,[(z-.3,r*1.04),(z+1.02,r)],'Feldbrand',14)
    lathe(garten,x,d,[(z+1.02,r*1.12),(z+1.1,r*1.12)],'Werkstein',14)
    lathe(garten,x,d,[(z+1.1,r*1.2),(z+1.95,.02)],'Schiefer',14)
    for a in (-2.2,-1.35,-.5):
        f = Bau(garten,x+(r+.01)*cos(a),d+(r+.01)*sin(a),z,a+pi/2)
        f.pane(0,.5,.12,.28,'smoke',-.012)

# Sculptures: a ring of weathering steel on the lawn, glass cubes in a basin.
r = Bau(garten,8.9,-4.6,land(8.9,-4.6)+.42,.35)
archivolt(r,0,-.09,0,.36,.36,.12,.18,'Cortenstahl',24,0,2*pi)
z = land(8.4,-3.0)
garten.block(7.7,-2.75,z+.03,1.5,.5,.14,'Granit')
garten.block(7.7,-2.75,z+.07,1.36,.38,.08,'Spiegelglas')
for i in range(3):
    garten.block(7.3+.4*i,-2.75,z+.24,.2,.2,.28,'Spiegelglas')
garten.draw('Abteigarten',0,0,0)
beete.flush('Terrace flowers')
hecken.flush('Clipped hedges')

group('25  •  Hang und Münsterstieg')
hang = Bau()
grid_mesh('Gravel',34,3,lambda i,j:xyz(*lay(-47+80*i/34,-16.6+5.6*j/3),.03),'Kies')
grid_mesh('Gravel',18,3,lambda i,j:xyz(*lay(-64+37*i/18,-3+11.5*j/3),.03),'Pflaster')
mauer = [lay(-66,-9),lay(-48,-17.4),lay(-47,-17.4),lay(33,-17.4),lay(37,-9)]
for (a,b),(p,q) in zip(mauer,mauer[1:]):
    f = Bau(hang,(a+p)/2,(b+q)/2,0.,atan2(q-b,p-a))
    f.block(0,0,-.2,hypot(p-a,q-b),.09,.54,'Tuff')
    f.block(0,0,.09,hypot(p-a,q-b)+.06,.14,.045,'Tuff hell')
stieg = line([lay(-31,-16.),(-8.1,-4.9),(-6.1,-6.2),(-3.9,-7.3),(-2.2,-8.6),(-1.1,-11.)],.16)
band('Gravel',stieg,-.28,.28,'Granit',.045,2)
for i in range(0,len(stieg)-1,2):
    (a,b), (p,q) = stieg[i:i+2]
    Bau(hang,a,b,land(a,b)+.05,atan2(q-b,p-a)).block(0,0,0,.035,.56,.03,'Tuff hell')
for t in (-.31,.31):
    mauerzug(hang,beside(stieg,t),.05,.1,'Tuff','Tuff hell')
hang.draw('Münsterstieg',0,0,0)
strauch = Batch(laub)
for t,(a,b) in ((-.52,(6,30)),(.52,(12,52)),(-.52,(38,len(stieg)-6))):
    hecke(beside(stieg,t)[a:b],.2,.2,dense=13,batch=strauch)
hecke([lay(-44+76*i/40,-18.6) for i in range(41)],.2,.24,dense=12,batch=strauch)
hecke([lay(-60+30*i/16,-4.4) for i in range(17)],.16,.18,dense=12,batch=strauch)
strauch.flush('Boxwood')

group('26  •  Häuser an der Weiherstraße')
hanghäuser = Bau()
for (a,b),(p,q),kind in (((-16.4,-7.),(-12.9,-9.),(2,3)),((-12.4,-9.05),(-8.3,-9.55),(2,2,3)),((-26.5,-5.),(-17.9,-5.4),(2,3)),
                         ((-27.,-.6),(-16.6,-1.2),(3,3,4)),((-27.,3.8),(-16.4,3.4),(3,3,4)),((-28.,8.2),(-15.6,8.),(3,4)),
                         ((11.4,-13.5),(26.,-12.4),(2,3,3)),((15.4,-4.8),(26.,-4.2),(2,2,3)),((20.6,.6),(27.,1.2),(2,3)),
                         ((14.6,8.4),(28.,9.),(3,3,4)),((3.6,10.6),(6.4,10.7),(2,3))):
    zeile(hanghäuser,(a,b),(p,q),stock=kind,laden=.08,luecke=.1)
# Lanes in front of the outer rows, with a pavement on the side of the houses.
gassen = [line(way,1.) for way in ([(-32.,-4.9),(-26.5,-5.),(-17.9,-5.4),(-16.6,-6.2)],[(-32.,-.5),(-27.,-.6),(-16.6,-1.2),(-15.2,-2.6)],
                                   [(-32.,4.),(-27.,3.8),(-16.4,3.4),(-14.6,2.6)],[(14.2,-6.),(15.4,-4.8),(26.,-4.2),(32.,-4.)],
                                   [(18.4,1.3),(20.6,.6),(27.,1.2),(32.,1.6)],[(14.,8.),(16.,8.44),(28.,9.),(32.,9.1)])]
for way in gassen:
    band('Gravel',way,.02,.2,'Gehweg',.05)
    band('Road bed',way,.2,.86,'Asphalt',.04)
band('Gravel',line([(9.6,-12.),(11.,-13.7),(18.,-13.3),(26.,-12.7),(32.,-12.3)],1.),.1,.4,'Kies',.035)

# School on the hill and the Haus Erholung in its park.
schule = Bau(hanghäuser,16.8,3.6,land(16.8,3.6),.32,metre)
schule.block(0,0,5.4,30,12,13.,'Backstein')
schule.hip(30,12,11.9,4.6,'Ziegel anthrazit')
for k in (0,3):
    f = schule.side(k,6 if k == 0 else 15)
    n = 10 if k == 0 else 4
    for i in range(n):
        for j in range(3):
            u = ((i+.5)/n-.5)*(28.5 if k == 0 else 11)
            f.pane(u,1.1+3.7*j,2.2,2.5,'Werkstein',-.06)
            f.pane(u,1.35+3.7*j,1.8,2.,los.choice(scheiben),-.12)
haus(hanghäuser,20.4,6.2,.2,22,12,2,'Putz f0d9a8','Schiefer',art='walm',gauben=3,hoch=4.2,achse=2.8)
hanghäuser.draw('Häuser am Abteiberg',0,0,0)

group('27  •  Stadtmauer und Kampenturm')
stadtmauer = Bau()
zug = line([(-27.,-11.9),(-19.,-12.),(-13.,-12.25),(-8.9,-12.6)],.55)
mauerzug(stadtmauer,zug,.17,.7,'Feldbrand')
for (a,b),(p,q) in list(zip(zug,zug[1:]))[1::2]:
    arch(Bau(stadtmauer,(a+p)/2,(b+q)/2,flat,atan2(q-b,p-a)),0,-.1,0.,.3,.46,.15,'reveal',6)
t = Bau(stadtmauer,-8.5,-12.75,flat)
lathe(t,0,0,[(-.2,.66),(1.62,.62)],'Feldbrand',16)
lathe(t,0,0,[(.62,.67),(.68,.67)],'Werkstein',16)
lathe(t,0,0,[(1.6,.7),(1.74,.7)],'Feldbrand',16)
lathe(t,0,0,[(1.74,.74),(2.35,.03)],'Schiefer',16)
for a in (-2.5,-1.7,-.9):
    f = Bau(t,.66*cos(a),.66*sin(a),0.,a+pi/2)
    f.pane(0,.95,.13,.32,'smoke',-.01)
# The stout tower of the northern wall, drawn closer than it stands.
t = Bau(stadtmauer,-15.5,5.5,land(-15.5,5.5))
lathe(t,0,0,[(-.4,.78),(1.7,.72)],'Feldbrand',18)
lathe(t,0,0,[(1.7,.84),(1.8,.84)],'Werkstein',18)
lathe(t,0,0,[(1.8,.88),(3.05,.02)],'Schiefer',18)
for a in (-2.4,-1.6,-.8):
    for z in (.35,1.1):
        f = Bau(t,.755*cos(a),.755*sin(a),0.,a+pi/2)
        f.pane(0,z,.15,.3,'smoke',-.02)
stadtmauer.draw('Stadtmauer und Türme',0,0,0)

group('28  •  Bäume')
hain, streu = Hain('Crown clusters'), Random(5)
rot = (6,6,7,7,6)
grüntöne = ((0,1,1,2),(1,1,2,3),(1,2,2,3),(2,3,3,4),(0,1,2,2))


def gruppe(x,d,count,wide,deep,h,*,tones=None,n=250,z=None):
    """A clump of trees of different height, the tall ones in the middle."""
    for i in range(count):
        a, q = streu.uniform(0,2*pi), sqrt((i+.3)/count)
        u, v = x+wide*q*cos(a), d+deep*q*sin(a)
        k = h*(1.08-.38*q)*streu.uniform(.88,1.1)
        if frei(u,v,.34*k):
            hain.baum(u,v,k,k*streu.uniform(.4,.47),n,tones or streu.choice(grüntöne))


for x,d,count,wide,deep,h in (
        # between the choir and the museum
        (.35,-1.9,4,.55,1.1,1.55),(.2,3.4,5,.7,1.6,2.1),(.6,-5.6,5,.45,1.7,1.7),(-2.6,4.9,5,2.,.6,2.1),
        # slope below town hall and minster
        (-12.3,-5.4,5,1.5,.8,1.6),(-9.6,-7.6,6,1.1,1.,1.6),(-5.2,-8.7,5,1.5,.6,1.55),(-3.4,-4.6,3,.8,.35,.95),(-1.3,-5.2,3,.6,.7,1.3),
        (-.5,-8.2,4,.55,1.,1.7),(-15.6,-3.4,4,.9,1.2,1.8),
        # behind the museum and round the school
        (3.4,10.6,4,1.4,.5,2.),(8.6,9.4,6,2.6,.6,2.2),(12.9,7.6,6,.9,1.6,2.4),(13.7,2.6,6,.7,2.2,2.2),(14.6,-2.6,5,.9,1.6,2.),
        (18.8,-1.2,5,2.2,.7,2.1),(20.6,8.2,5,2.6,.7,2.3),(23.6,3.4,5,1.6,1.8,2.2),
        # Geropark
        (-13.4,-13.6,3,1.2,.3,1.6),(-20.6,-13.2,4,2.4,.35,1.8),(5.6,-14.2,4,1.3,.7,1.8),(8.6,-17.4,6,1.8,1.4,2.1),(6.,-21.6,4,1.3,.9,1.9),
        (12.6,-17.,6,1.6,1.3,2.2),(17.6,-17.6,7,2.4,1.6,2.2),(23.2,-18.6,6,1.8,1.9,2.2),(12.4,-21.8,5,2.2,.8,2.),(19.,-22.,5,2.4,.8,2.),
        (-17.4,-23.4,6,2.8,.5,2.),(-10.4,-32.4,5,1.1,.9,2.),(-3.2,-32.6,5,1.1,1.1,1.9),(-6.6,-33.4,3,.9,.4,1.7),(-8.6,-28.6,3,.9,.4,1.5),
              (-1.4,-28.2,3,.5,.4,1.4),
        (-23.6,-23.2,4,1.8,.5,2.)):
    gruppe(x,d,count,wide,deep,h)
for x,d,h,r,n,tones in (
        (2.7,-6.8,1.8,.74,340,rot),(11.5,-5.2,2.3,.98,420,rot),(10.9,-7.,1.7,.74,280,(0,1,1,2)),(12.1,-3.3,1.6,.66,240,(1,2,2)),
        (2.5,-4.3,1.1,.45,200,(1,2,3,3)),(9.7,-16.6,2.1,.95,320,rot),(-16.8,-13.4,1.9,.8,280,rot)):
    if frei(x,d,.5*r):
        hain.baum(x,d,h,r,n,tones)
# Willows at the water. Bend the branch ends down in long uneven curtains,
# keeping small gaps so the water, path and people still show through.
def weide(x,d,h,r):
    rng = Random(round(535*x+31*d))
    hain.baum(x,d,h,r,400,(1,2,2,3,14,15),z=flat,droop=.85,trunk=.4)
    span = TreeSpan(x,d,flat,hain.leaves)
    for i in range(13):
        a = 2.4*i
        u,v = r*cos(a),r*sin(a)
        y = flat+h*rng.uniform(.59,.8)
        hain.wood.tube((x,d,flat+.39*h),(x+.81*u,d+.81*v,y),.037,'Bark',.012,5)
        low = rng.uniform(.09,.4)
        for j in range(8):
            t = a+j*.079-.25
            w = rng.uniform(.77,1.12)
            length = y-flat-h*low*rng.uniform(.65,1.4)
            tip = xyz(x+.71*u,d+.71*v,y)
            tone = rng.choice((1,2,2,3,3,4,14,15))
            for k in range(1,7):
                s = k/6
                q = w*(.81+.24*sin(s*2.9))
                end = xyz(x+r*q*cos(t)+.07*s,d+r*q*sin(t),y+.08*sin(s*6.2)-length*s)
                hain.leaves.leaf(tip,end,.038-.022*s,t+pi/2,tone)
                for side in (-1,1):
                    leaf = end+Vector((.083*sin(t)*side,.083*cos(t)*side,-.097))
                    hain.leaves.leaf(tip.lerp(end,.72),leaf,.019,t,rng.choice((tone,tone,3,14)))
                tip = end
    span.finish()


for x,d,h,r in ((2.1,-16.23,1.96,1.05),(-6.48,-15.43,2.26,1.12),(-4.98,-22.29,1.89,.96),(-14.1,-21.91,2.06,1.2)):
    weide(x,d,h,r)
    frei(x,d,.6)
# Limes along the road, with a gap in front of the parterre and the steps.
for i,(x,d) in enumerate(beside(weiher_strasse,.86)[2::4]):
    if not -2.9 < x < 1.2 and not 3.4 < x < 8.4 and frei(x,d,.4):
        hain.baum(x,d,1.5+.25*rand(-1,1),.62,230,grüntöne[i%4])
for way in gassen:
    for x,d in beside(way,1.12)[1:-1:3]:
        if frei(x,d,.36):
            hain.baum(x,d,streu.uniform(1.1,1.6),streu.uniform(.44,.6),190,streu.choice(grüntöne))
# Rows on the avenue, single trees in the yards of the lower town.
for j in range(18):
    for s in (-1,1):
        x, d = stadt(s*.79,-2.9-2.*j)
        if frei(x,d,.3):
            hain.baum(x,d,1.45+.15*rand(-1,1),.6,220,((1,2,3),(1,1,2),(2,2,3))[(j+s)%3])
for near,far in ((-8.95,-2.35),(-17.05,-10.55),(-25.15,-18.65),(-33.25,-26.75)):
    for a,b in ((-23.5,-13.3),(-12.,-1.25),(1.25,12.),(13.3,23.5)):
        for _ in range(13):
            x, d = stadt(streu.uniform(a+1.6,b-1.6),streu.uniform(near+2.,far-2.))
            if frei(x,d,.6):
                hain.baum(x,d,streu.uniform(1.5,2.5),streu.uniform(.6,.9),170,streu.choice(grüntöne))
for i in range(-15,16):
    x, d = stadt(1.75*i+streu.uniform(-.4,.4),-37.5+streu.uniform(-.4,.3))
    if frei(x,d,.5):
        hain.baum(x,d,streu.uniform(1.3,1.9),streu.uniform(.6,.85),200,streu.choice(grüntöne))
# Low shrubs on the slope and in the park.
for x,d,n,wide,deep in ((-7.6,-6.9,5,.8,.3),(-4.4,-6.2,4,.5,.3),(-2.6,-3.6,6,1.3,.25),(-.9,-7.1,4,.4,.5),(-10.3,-5.4,5,.5,.4),(-6.,-3.9,4,.9,.2),
                        (3.9,-13.6,5,.8,.25),(7.2,-15.4,5,.9,.3),(4.8,-17.8,6,.5,.8),(-3.2,-13.1,5,.9,.25),(-6.,-12.7,4,.7,.2),(9.,2.6,5,1.6,.3),
                        (11.6,4.8,6,.7,1.),(10.9,6.9,5,.9,.5),(-12.2,-3.,5,1.2,.25),(-9.6,-13.3,3,.4,.15),(8.4,-22.9,5,1.4,.3)):
    for _ in range(n):
        x_, d_ = x+streu.uniform(-wide,wide), d+streu.uniform(-deep,deep)
        k = streu.uniform(.22,.4)
        if frei(x_,d_,.8*k):
            hain.baum(x_,d_,1.5*k,k,46,streu.choice(((1,2,3),(0,1,2),(2,3,4),(1,2,8),(6,7,7))),trunk=.02)
# A handful of flowering cherries pick out the curves of the hill and pond.
for x,d,h,r in ((-10.19,-14.75,1.17,.71),(-8.54,-15.09,1.56,.95),(-4.12,-15.64,1.08,.62),
                (-2.76,-15.76,1.38,.85),(-1.35,-15.82,.94,.69),(4.36,-20.17,1.42,.89),
                (4.87,-21.54,1.76,1.31),(-9.36,-22.67,1.59,1.02),(-8.18,-21.97,1.21,.8)):
    hain.baum(x,d,h,r,480,(8,9,10,10,11,11,12),trunk=.35,core=13)
    for _ in range(7):
        bunt(x+grün.uniform(-r,r),d+grün.uniform(-.41,.41),flat,.62,.28,24,(0,2,2),.042)
hain.done()

group('29  •  Geropark')
geropark = Bau()


def bank(x,d,a):
    b = Bau(geropark,x,d,land(x,d)+.04,a)
    b.block(0,0,.075,.32,.09,.02,'timber')
    b.block(0,.05,.14,.32,.018,.07,'timber')
    for u in (-.12,.12):
        b.block(u,0,.035,.02,.08,.07,'iron')


for way,t,steps in ((ufer_weg,-.27,(9,13,17,21,25,29)),(ufer_weg,.27,(33,37,41))):
    for i in steps:
        (a,b), (p,q) = beside(way,t)[i:i+2]
        bank(a,b,atan2(q-b,p-a)+(0 if t < 0 else pi))
for e,n in ((-42,-15.6),(-14,-16.),(2,-16.),(14,-16.)):
    bank(*lay(e,n),bearing+pi)
for x,d,a in ((4.7,-3.9,0.),(6.9,-3.9,0.),(3.4,-5.1,0.),(8.3,-5.1,0.),(10.2,-2.9,.3)):
    bank(x,d,a)
# Playground on sand: a slide, swings and a climbing pyramid.
x, d = 6.3,-19.6
lathe(geropark,x,d,[(flat+.01,1.02),(flat+.035,1.02)],'Kies',24,stretch=.8)
spiel = Bau(geropark,x,d,flat+.03,.3)
for u in (-.12,.12):
    for v in (-.12,.12):
        spiel.block(-.5+u,.1+v,.24,.03,.03,.48,'timber')
spiel.block(-.5,.1,.28,.28,.28,.02,'d9a43a')
Bau(spiel,-.5,.1,.48).hip(.3,.3,0.,.16,'b8322b',out=.03,ridge=.01)
spiel.add([(-.36,.02,.28),(-.36,.18,.28),(.1,.18,.04),(.1,.02,.04)],[(0,3,2,1)],'5f9fc4')
for u in (.18,.72):
    spiel.tube((u,-.2,0),(u,-.05,.42),.014,'b8322b',n=5)
    spiel.tube((u,.1,0),(u,-.05,.42),.014,'b8322b',n=5)
spiel.tube((.18,-.05,.42),(.72,-.05,.42),.014,'b8322b',n=5)
for u in (.34,.56):
    spiel.block(u,-.05,.12,.09,.05,.015,'2f5d86')
    for v in (-.035,.035):
        spiel.tube((u+v,-.05,.12),(u+v,-.05,.42),.005,'iron',n=3)
lathe(spiel,.1,.5,[(0,.3),(.5,.01)],'31475f',4)
# Swans, ducks and water lilies.
for i,(x,d) in enumerate(((-3.6,-18.2),(-3.1,-18.5),(-7.8,-17.4),(-8.3,-17.9),(-12.4,-18.6),(-1.2,-19.2),(-5.9,-19.6),(-15.4,-17.6))):
    v = Bau(geropark,x,d,pond,.7*i)
    tone = 'f7f5ee' if i%3 != 2 else '6b5a48'
    k = 1. if i%3 != 2 else .7
    rings(v,[[(k*u*a,k*w*b,k*z) for u,w in ((-1,0),(-.5,-1),(.5,-1),(1,0),(.5,1),(-.5,1))] for z,a,b in ((-.01,.1,.045),(.05,.13,.06),
    (.09,.07,.03))],tone)
    v.tube((.09*k,0,.05*k),(.12*k,0,.17*k),.016*k,tone,n=5)
    v.block(.14*k,0,.17*k,.06*k,.028*k,.028*k,tone)
for _ in range(90):
    x, side = streu.uniform(-12.,1.), streu.choice((-1,1,1))
    d = ufer(x,side)-side*abs(streu.gauss(.25,.18))-side*.08
    if sin(1.7*x+side) > .1:
        k = .055*streu.uniform(.7,1.3)
        geropark.face([(x+k*cos(a*pi/3),d+k*sin(a*pi/3),pond+.014) for a in range(6)],'Laub 76a043')

# Two shallow benches curve into the pond opposite the old town. Set every
# tread from the same arc so the radial cuts line up across all three rows.
def seeufer(s,t):
    return 1.13-.61*s*s+t,-19.09+1.72*s+.32*s*t


for j in range(36):
    s = j/18-1
    for i in range(3):
        t, z = .29*i,pond+.074+.068*i
        corners = [seeufer(s+a/18,t+b) for a,b in ((0,0),(.986,0),(.986,.29),(0,.29))]
        geropark.add([(*pt,k) for k in (pond-.045,z) for pt in corners],
                     [(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,7,6,5)],
                     ('b47c50','d4a76e','cc945c','d9aa6f','c58d5f')[j%5])
        if (j+2)%6==0 and i==1:
            x,d = seeufer(s,t-.01)
            geropark.block(x,d,z-.022,.016,.061,.013,'opal')
            lamp('Steg',xyz(x-.09,d,z-.018),.84,.057,'ffad49')
band('Gravel',line([(2.91,-20.82),(2.38,-22.19),(1.83,-22.79),(.37,-22.91),(-1.91,-23.66),
                    (-5.2,-24.24),(-8.45,-23.42),(-13.49,-23.85)]),-.19,.19,'Kies',.028)
lathe(geropark,.73,-22.97,[(flat-.01,1.91),(flat+.036,1.91)],'Kies',32,stretch=.69)

# A travelling ice-cream bar with a scalloped awning under the trees.
wagen = Bau(geropark,.58,-22.47,flat+.042,-.14)
wagen.block(0,0,.161,.92,.417,.235,'22665f')
wagen.block(0,0,.283,1.02,.464,.041,'edd9b9')
for u in (-.38,.38):
    for v in (-.207,.207):
        wagen.vertical(u,v,.27,.593,.012,'timber',n=5)
        side = .04 if v>0 else -.04
        wagen.tube((u,v,.079),(u,v+side,.079),.081,'iron',n=12)
        wagen.tube((u,v+side,.079),(u,v+side*1.14,.079),.043,'f4eacc')
for j in range(13):
    u = (j-6)*.085
    m = 'e55533' if j%2==0 else 'fff1ca'
    for side in (-1,1):
        wagen.face([(u-.0425,0,.67),(u+.0425,0,.67),(u+.0425,side*.38,.535),(u-.0425,side*.38,.535)],m)
        wagen.face([(u-.0425,side*.38,.535),(u+.0425,side*.38,.535),
                    (u+.0425,side*.38,.503),(u,side*.38,.48),(u-.0425,side*.38,.503)],m)
    if j%2 and j<9:
        wagen.block(u,-.1,.325,.109,.131,.044,('f2a6a4','723827','d8dc7f','fbe59a')[j//2])
wagen.block(.323,0,.37,.132,.147,.126,'f4ebc8')
wagen.block(.323,-.085,.391,.114,.024,.071,'Fensterlicht')
for i in range(3):
    wagen.block((i-1)*.273,-.216,.178,.192,.011,.111,'f0c77a')
lamp('Eiswagen',xyz(.6,-22.8,flat+.479),4.4,.17,'ffcb79')
for i,(x,d,a) in enumerate(((-.33,-23.26,.2),(1.75,-22.88,-.3),(1.02,-23.69,.4))):
    tisch = Bau(geropark,x,d,flat+.037,a)
    lathe(tisch,0,0,[(0,.041),(.113,.016),(.129,.141),(.145,.141)],'b07851',10)
    for j in range(3):
        seat = Bau(tisch,0,0,0,2*pi*j/3)
        lathe(seat,.21,0,[(0,.032),(.074,.033),(.079,.052),(.09,.052)],'2e756f',6)
        seat.block(.262,0,.126,.014,.086,.091,'2e756f')
    if i<2:
        tisch.vertical(0,0,.125,.622,.012,'f0dfbe',n=6)
        for j in range(10):
            a,b = pi*j/5,pi*(j+1)/5
            m = 'fff0c6' if j%2 else ('e58534' if i else 'd55036')
            tisch.face([(0,0,.612),(.353*cos(a),.353*sin(a),.47),(.353*cos(b),.353*sin(b),.47)],m)
        lamp('Schirm',xyz(x,d,flat+.426),1.7,.13,'ffce89')
geropark.draw('Geropark',0,0,0)
rohr, ufergrün = Batch(laub), Random(29)
for _ in range(3600):
    x, side = ufergrün.uniform(-17.,.46), ufergrün.choice((-1,1,1))
    if sin(1.45*x+2.2*side)+.6*cos(3.11*x+side) < -.46:
        continue
    d = ufer(x,side)-side*ufergrün.uniform(-.19,.27)
    a, h = xyz(x,d,pond-.02), ufergrün.uniform(.18,.42)
    rohr.leaf(a,a+Vector((ufergrün.uniform(-.11,.11),ufergrün.uniform(-.11,.11),h)),.021,ufergrün.uniform(0,pi),ufergrün.choice((1,2,3,4,14)))
    if ufergrün.random()<.06:
        bunt(x,d+side*.21,flat,.27,.17,11,(0,1,3,3,5),.24)
rohr.flush('Quayside planting')
for x,d,r in ((1.75,-14.1,.46),(-1.7,-13.3,.4),(-7.2,-14.95,.34),(-12.4,-14.75,.4),(4.5,-16.,.4)):
    ring = [(x+r*cos(a*pi/10),d+.8*r*sin(a*pi/10)) for a in range(21)]
    hecke(ring,.09,.1,dense=22)
    bunt(x,d,flat,1.5*r,1.2*r,round(520*r*r),((0,2,5),(1,4,5),(3,0,5))[round(9*r)%3],.13)
beete.flush('Terrace flowers')
hecken.flush('Clipped hedges')

group('30  •  Stadt')
bd.air(day='a4bedd',evening='a99fc0')
town = bd.City('Innenstadt',41061,near=12.,far=105.,top=.394,level=-1.1,turn=.27,shrink=.32,cell=(8.4,7.),storey=.43,pitch=.34,
               street=.5,haze=(.06,.5),paint=60.,start=11.6)


def wasserturm():
    """The art-nouveau tower of 1909: a hexagon of brick and pale plaster under two tiers of copper."""
    b, s = Bau(), pi/6
    lathe(b,0,0,[(0,1.2),(.5,1.06)],'Basaltlava',6,s)
    lathe(b,0,0,[(.5,1.02),(3.9,.8)],'Klinker',6,s)
    for k in range(6):
        for z,q,w,h in ((.95,.86,.62,1.35),(2.55,.77,.56,1.15)):
            f = Bau(b,angle=k*pi/3+pi/6)
            f.add([(x,-q+.02*(y-z)-.03,y) for x,y in ((-w/2,z),(w/2,z),(w/2*.94,z+h),(-w/2*.94,z+h))],[(0,1,2,3)],'Putz f0d9a8')
            f.pane(0,z+.3,.16,h-.5,'smoke',-q-.02)
        a = s+k*pi/3
        lathe(b,.93*cos(a),.93*sin(a),[(3.55,.06),(3.85,.24),(4.75,.24)],'Klinker',8)
        lathe(b,.93*cos(a),.93*sin(a),[(4.75,.3),(5.3,.02)],'copper',8)
    lathe(b,0,0,[(3.85,1.),(4.8,1.02)],'Putz f0d9a8',6,s)
    lathe(b,0,0,[(4.75,1.2),(5.7,.62)],'copper',6,s)
    lathe(b,0,0,[(5.7,.58),(6.05,.56)],'smoke',6,s)
    lathe(b,0,0,[(6.05,.72),(6.7,.2)],'copper',6,s)
    lathe(b,0,0,[(6.7,.15),(7.05,.15)],'Putz f0d9a8',8)
    lathe(b,0,0,[(7.05,.23),(7.2,.2),(7.5,.02)],'copper',8)
    return b


def konzerthaus():
    """The Kaiser-Friedrich-Halle under its broad slate roof."""
    b = Bau()
    b.block(0,0,.8,6.4,3.4,1.6,'Putz f1e6cf')
    b.block(0,-1.9,.95,3.,.7,1.9,'Putz f1e6cf')
    frieze(b,0,0,[(1.6,6.7,3.7),(2.5,5.2,2.5),(2.95,3.4,.5)],'Schiefer')
    frieze(b,0,-1.6,[(1.9,3.3,1.3),(2.6,1.6,.4)],'Schiefer')
    for x in (-2.7,2.7):
        b.block(x,-1.5,1.3,.9,.9,2.6,'Putz f1e6cf')
        lathe(b,x,-1.5,[(2.6,.62),(2.95,.5),(3.2,.2),(3.6,.03)],'copper',8)
    lathe(b,0,0,[(2.9,.3),(3.4,.3),(3.45,.4),(3.9,.03)],'copper',8)
    for i in range(9):
        b.pane((i-4)*.62,.4,.34,.85,'Fensterlicht',-1.72 if abs(i-4) > 2 else -2.27)
    return b


town.hill(8.8,28.,8.,1.1,6.)
town.put(bd.church(5.8,spires=1,wall='Tuff',roof='Schiefer',cap='Schiefer',head='spire'),-4.5,16.6,bearing+pi,flood=.4,name='Citykirche')
town.put(wasserturm(),*town.spot(-10.4,.412),.2,flood=.45,scale=.66,name='Wasserturm')
town.put(bd.church(4.6,spires=1,wall='Putz f0d9a8',roof='Schiefer',cap='Schiefer',head='spire'),*town.spot(.95,.412),bearing+pi,flood=.3,
         name='Christuskirche')
kfh = 8.8,27.
town.put(konzerthaus(),*kfh,.2,flood=.35,scale=.8,haze=.1,name='Kaiser-Friedrich-Halle')
town.put(bd.chimney(3.7,tone='a8604a',bands=None),*town.spot(15.6,.409),0.,name='Spinnerei • Schornstein')
bezirke = Random(77)


def viertel(x,d):
    """Old town round the market behind the minster, then blocks, villas and a few estates."""
    if 3.6 < x < 14. and d < 34:
        return 'park'                         # Kaiserpark and Bunter Garten
    if d < 26:
        return 'old' if x < 2 else bezirke.choice(('old','quarter','quarter'))
    return bezirke.choice(('quarter','quarter','villas','park') if d < 52 else ('villas','quarter','villas','villas','industry','park','estate'))


town.fill(kinds=viertel,walls=('ecd9b4','d99a78','c56f52','e6cfa6','b4583f','d8cdbd','e9ddc8'),
          roofs=('a4553c','7f4436','6b4b4a','5a5560','b5684a'),lit=.3,lamps=5,leafy=1.3,slabs=(4,5,6))
town.stats()

group('31  •  Leben')
menschen = ('c8452f','2f5d86','e3b23c','f1ece2','4d7a4a','7a4f86','c98a5a','39424f','d96f8d')


def leute(name,seed,paths,ground=None):
    strollers(name,seed,[(x,d,land(x,d)+.04 if z is None else z,n) for x,d,z,n in paths],menschen,.25,ground=ground)


leute('Spaziergänger • Kirchplatz',3,[(*lay(e,n),.05,k) for e,n,k in ((-31,-6,3),(-36,-13,2),(-20,-14,3),(-4,-16,2),(8,-15,4),(24,-15.5,2),(-44,-1,2),
      (-52,2,3),(-38,3,2),(30,-14,2))])
leute('Spaziergänger • Stieg',5,[(*stieg[i],None,k) for i,k in ((9,2),(18,3),(27,2),(38,2),(46,3),(55,2))])
leute('Besucher • Museumsplatz',7,[(*hügel.point(u,v)[:2],platz+.02,k) for u,v,k in ((14,24,3),(20.5,22.8,2),(9.5,25,2),(22.6,34,3),
      (13.4,29,2),(3,23,2))])
leute('Besucher • Garten',11,[(x,d,None,k) for x,d,k in ((5.8,-4.6,3),(4.4,-3.6,2),(7.6,-3.7,2),(5.7,-6.6,2),(2.3,-3.2,3),(10.1,-3.2,2),(8.,-5.45,2),
      (3.6,-5.4,2),(9.4,-5.6,2),(6.4,-7.7,2),(10.8,-5.4,2))])
leute('Besucher • Terrassen',13,[(x,.5*(saum(i,x)+saum(i-1,x))+.12,oben-stufe*i+.01,k) for i,x,k in ((1,4.4,2),(2,8.6,2),(3,3.6,2),
      (3,10.4,3),(4,6.3,2),(2,11.4,2))])
leute('Spaziergänger • Geroweiher',17,[(x,d,flat+.05,k) for x,d,k in ((-17.,-13.3,2),(-11.6,-13.75,3),(-8.,-14.25,2),(-4.6,-14.8,2),
      (-2.,-15.2,3),(1.2,-15.7,2),
      (3.2,-18.4,2),(3.1,-21.2,3),(.2,-12.9,2),(2.4,-24.2,2),(6.6,-16.,2),(8.,-20.6,4),(13.4,-19.4,3),(-7.,-22.8,2),(-12.4,-23.,2))])
leute('Am Wasser',61,[(.38,-23.03,flat+.04,3),(1.27,-22.61,flat+.04,2),(1.72,-18.36,flat+.08,2),
      (1.32,-20.32,flat+.08,2),(-2.36,-23.77,flat+.034,3)])
leute('Passanten • Unterstadt',19,[(*stadt(p,q),flat+.05,k) for p,q,k in ((.62,-3.4,2),(-.62,-6.4,2),(.62,-8.2,3),(-.62,-12.4,2),
      (.62,-15.,2),(-.62,-19.6,3),(.64,-23.,2),
      (-.62,-28.,2),(.62,-30.,2),(-3.,-1.9,2),(4.6,-1.9,3),(9.,-1.9,2),(-9.,-1.9,2))])
fahrzeuge = Bau()


def auto(x,d,a,lack,z=None):
    p = Bau(fahrzeuge,x,d,(land(x,d) if z is None else z)+.06,a)
    rings(p,[[(x*c,y*c,z) for x,y in ((-.31,-.125),(.31,-.125),(.31,.125),(-.31,.125))] for z,c in ((.04,.94),(.09,1.),(.15,.98))],lack)
    rings(p,[[(x,y,z) for x,y in q] for z,q in ((.15,((-.24,-.11),(.15,-.11),(.15,.11),(-.24,.11))),(.235,((-.17,-.09),(.05,-.09),
    (.05,.09),(-.17,.09))))],'cool')
    p.block(-.06,0,.24,.23,.18,.015,lack)
    for u in (-.19,.19):
        p.block(u,0,.05,.12,.262,.1,'iron')
    for v in (-.08,.08):
        p.block(.306,v,.115,.02,.05,.035,'opal')
        p.block(-.306,v,.115,.02,.05,.035,'c0392b')


def bus(x,d,a,farbe):
    """A city bus, nearly twelve metres long."""
    p = Bau(fahrzeuge,x,d,land(x,d)+.05,a)
    p.block(0,0,.13,1.62,.35,.16,farbe)
    p.block(0,0,.3,1.6,.34,.2,'cool')
    p.block(0,0,.43,1.62,.35,.08,'f2f0ea')
    for i in range(6):
        p.block((i/5-.5)*1.5,0,.3,.035,.352,.2,'f2f0ea')
    for u in (-.5,.52):
        p.block(u,0,.05,.17,.362,.14,'iron')
    p.block(.815,0,.3,.02,.3,.18,'Fensterlicht')


lacke = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','7d1f24','c9ced2')
fahrt = Random(12)
for p in range(-22,23,2):
    for q,a in ((-.72,0.),(-1.28,pi)):
        x, d = stadt(p+fahrt.uniform(-.6,.6),q)
        if seen(x,d,0) and fahrt.random() < .62 and abs(p-(6 if a else -7)) > 2:
            auto(x,d,ost+a,fahrt.choice(lacke))
bus(*stadt(-7.,-.72),ost,'2d6ea8')
bus(*stadt(6.,-1.28),ost+pi,'2d6ea8')
for j in range(24):
    for s in (-1,1):
        if fahrt.random() < .42:
            auto(*stadt(s*.22,-3.-1.42*j),ost+(pi/2 if s > 0 else -pi/2),fahrt.choice(lacke))
        for t in (-12.65,12.65):
            if fahrt.random() < .5:
                auto(*stadt(t+s*.27,-3.-1.42*j),ost+(pi/2 if s > 0 else -pi/2),fahrt.choice(lacke))
for i in range(3,len(weiher_strasse)-3,3):
    s = fahrt.choice((-1,1))
    (a,b), (p,q) = beside(weiher_strasse,.2*s)[i:i+2]
    if seen(a,b,0) and fahrt.random() < .55:
        auto(a,b,atan2(q-b,p-a)+(pi if s < 0 else 0),fahrt.choice(lacke),land(a,b)+.02)
for way in gassen:
    for i in range(1,len(way)-1,2):
        (a,b), (p,q) = beside(way,.36)[i:i+2]
        if seen(a,b,0) and fahrt.random() < .6:
            auto(a,b,atan2(q-b,p-a),fahrt.choice(lacke),land(a,b)+.01)
fahrzeuge.draw('Fahrzeuge',0,0,0)

group('32  •  Laternen und Flutlicht')
laternen = Bau()


def laterne(x,d,watt=0.,h=.52,z=None):
    z = land(x,d) if z is None else z
    lathe(laternen,x,d,[(z-.05,.03),(z+.05,.016),(z+h,.011)],'iron',5)
    lathe(laternen,x,d,[(z+h,.02),(z+h+.035,.045),(z+h+.09,.038),(z+h+.105,.008)],'opal',6)
    if watt:
        lamp('Laterne',xyz(x,d,z+h+.14),watt,.07,'ffbd74')


for x,d in ((-8.56,-23.52),(-5.82,-24.56),(-3.17,-24.17),(-.91,-23.02),(1.82,-23.7)):
    laterne(x,d,7.,.41,flat)
for x,d,h in ((-8.56,-15.09,1.31),(-2.86,-15.74,1.19),(-6.58,-15.44,1.69),
              (-9.36,-22.61,1.41),(-5.18,-22.37,1.61),(4.46,-21.47,1.54)):
    lamp('Blütenlicht',xyz(x+.31,d-.53,flat+.18),10.,.17,'ffcd91',xyz(x,d,flat+h))
for i,(x,d) in enumerate(beside(stieg,.4)[4::9]):
    laterne(x,d,6. if i%2 == 0 else 0.)
for i,(x,d) in enumerate(beside(weiher_strasse,-.72)[10:-4:4]):
    if seen(x,d,0):
        laterne(x,d,8. if i%3 == 1 and -17 < x < 17 else 0.)
for i,(x,d) in enumerate(beside(ufer_weg,.3)[8::4]):
    if seen(x,d,0):
        laterne(x,d,7. if i%3 == 0 and x > -14 else 0.)
for i in range(17):
    for s in (-1,1):
        laterne(*stadt(s*.56,-3.6-2.*i),8. if (i+(s > 0))%3 == 0 else 0.)
for way in gassen:
    for i,(x,d) in enumerate(beside(way,.94)[2:-1:4]):
        laterne(x,d,7. if i == 1 else 0.)
for q in range(4):
    for s in (-1,1):
        laterne(*stadt(12.65*s+.43,-5.6-8.1*q),5.)
        laterne(*stadt(12.65*s-.43,-9.75-8.1*q))
for q in (-3.6,-7.4):
    laterne(*stadt(-6.9,q),8.)
for i in range(-9,10):
    laterne(*stadt(2.3*i+1.1,-.2),8. if i%3 == 0 else 0.)
for x,d,w in ((3.2,-3.2,5.),(5.2,-4.2,0.),(6.4,-4.2,5.),(8.6,-3.2,0.),(10.6,-3.6,5.),(3.4,-7.2,0.),(5.2,-7.5,5.),(8.6,-7.1,0.),(2.2,-5.2,0.)):
    laterne(x,d,w,.42)
for u,v,w in ((1.,22.6,0.),(12.6,22.8,5.),(23.,23.,0.),(14.4,34.,5.),(22.8,38.,0.)):
    x, d, _ = hügel.point(u,v)
    laterne(x,d,w,.4,platz)
for e,n,w in ((-58,-3,0.),(-46,-2,6.),(-33,-7,0.),(-40,-14.6,0.),(-24,-16.4,0.),(-10,-16.4,0.),(6,-16.4,0.),(20,-16.4,0.),(31,-15,0.)):
    laterne(*lay(e,n),w,.42,.02)
laternen.draw('Laternen',0,0,0)


def wash(name,p,q,watt,wide,tint='ffc684'):
    """A floodlight for the night, dark by day."""
    ob = lamp(name,xyz(*p),watt,wide,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',watt*dict(day=0.,dawn=.4,evening=.12,dusk=.75,night=1.)[phase],frame)


for e,n,z,watt in ((-21,-27,1.4,26),(-6,-27,1.3,22),(9,-27,1.5,22),(24,-26,1.8,26)):
    wash('Münster • Südseite',(*lay(e,n),.05),(*lay(e+1.5,-8),z),watt,.8)
wash('Münster • Westfront',(*lay(-40,-7),.35),(*lay(-27,0),1.3),18,.7)
wash('Münster • Turm',(*lay(-17,-20),2.1),(*lay(-17.5,-5),3.3),20,.7)
wash('Münster • Turm',(*lay(-34,-6),2.3),(*lay(-22,0),3.3),12,.6)
wash('Münster • Chor',(*lay(37,-15),1.2),(*lay(26,-2),2.2),20,.7)
wash('Rathaus Abtei',(*lay(-44,-9),.1),(*lay(-44,8),1.),16,.9)
for u,v,a,b,z,watt in ((12,8,10,28,.2,14),(30,30,24,41,1.,12),(44,-9,40,14,.1,16),(60,-9,58,4,.1,14)):
    x, d, _ = hügel.point(u,v)
    p, q, _ = hügel.point(a,b)
    wash('Museum Abteiberg',(x,d,-.55),(p,q,z),watt,.9,'fff0dc')
for x,watt in ((3.4,20),(6.4,22),(9.6,20)):
    wash('Terrassen am Museum',(x,-3.6,-.7),(x+.4,.6,-1.1),watt,1.1,'ffd09a')
wash('Abteigarten',(5.8,-8.,-.6),(5.8,-4.6,-1.7),14,1.2,'ffd9a4')
wash('Kampenturm',(-6.8,-14.2,-1.7),(-8.5,-12.7,-1.),8,.5)

group('40  •  Niederrhein')
feld = bd.plain('Niederrhein',41747,near=104.,far=205.,level=town.ground(0,104.),top=.3735,paint=80.,haze=(.3,.6),villages=.045,woods=.22)
höhen = bd.hills('Süchtelner Höhen',[(-24,.55),(-20,.8),(-15,1.),(-11,.92),(-7,.62),(-3,.34),(3,.2),(12,.16),(24,.2)],d=214.,foot=.3745,haze=.42)
bd.hills('Halden im Nordosten',[(-24,.1),(-4,.2),(3,.42),(7,.34),(11,.6),(14,.56),(18,.4),(24,.5)],d=222.,foot=.3745,haze=.62)
bismarck = Bau()
bismarck.block(0,0,.32,.2,.2,.64,'c9b797')
bd.put(bismarck,'Süchtelner Höhen • Bismarckturm',*höhen.crest(-14.),haze=.4,flood=.3,paint=True)
for i,(u,top,high) in enumerate(((-1.2,.381,1.9),(2.6,.3795,1.7),(4.7,.3805,1.9),(10.9,.379,1.8),(13.2,.381,2.),(17.6,.3795,1.8),
      (20.4,.3805,1.9),(-19.4,.381,1.8))):
    x, d = feld.spot(u,top)
    bd.put(bd.turbine(high/lens.scale(d),angle=.3+.45*i),f'Windpark • {i+1}',x,d,feld.ground(x,d),.15,haze=.3,paint=True)
pappeln = Bau()
for u0,u1,top,n in ((-9.,-4.6,.3835,13),(1.6,5.6,.385,12),(8.4,13.2,.3825,14),(-22.,-16.,.384,14),(16.,21.,.3845,12)):
    for i in range(n):
        x, d = feld.spot(u0+(u1-u0)*i/(n-1),top)
        h = .62/lens.scale(d)*streu.uniform(.85,1.1)
        lathe(pappeln,x,d,[(feld.ground(x,d)+h*z,h*q) for z,q in ((0,.02),(.12,.09),(.45,.13),(.8,.08),(1.,.01))],'58754a',6)
bd.put(pappeln,'Pappelreihen',0,0,0,haze=.3,paint=True)
