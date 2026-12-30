"""Larissa: Agios Achillios on Frourio hill above the first ancient theatre, with Olympus and Ossa on the horizon.

The camera looks north, bearing 10 degrees, from above the pedestrian streets of the old centre. The church shows its south
flank and, on the left, its west front. Both ancient theatres open to the south, towards the viewer. The Pineios comes from
the right, passes behind the hill and turns away to the north-west, with the Alcazar park on its far bank. The evening sun
stands on the left. The horizon is pressed together: Olympus (354 degrees) has moved in to the church, Ossa (53) from beyond
the right edge, and the first theatre (27) closer to the middle. The stairs, the square with its fountain, the plan of the
streets and the details of the bell tower are invented.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving
from civic import saloon
from country_homes import Frame, finish
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 15., 2.9
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
horizon = .4098                                            # where the plain meets the mountains, from the top of the frame
town = bd.City('Λάρισα',411,near=22.6,far=52.,top=.4295,level=0.,turn=.27,shrink=.42,cell=(5.6,4.6),storey=.36,pitch=.27,street=.42,
               haze=(.07,.36),start=21.6)


# --- Lines and ground ------------------------------------------------------------------------

def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


class Line:
    """A curved river or street. Offsets run to the right of its direction."""
    def __init__(self, points, step=.6):
        p, line = [points[0],*points,points[-1]], []
        for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
            n = max(1,round(hypot(c[0]-b[0],c[1]-b[1])/step))
            for t in (j/n for j in range(n)):
                line.append([.5*(2.*q+(r-o)*t+(2.*o-5.*q+4.*r-s)*t*t+(3.*q-o-3.*r+s)*t**3) for o,q,r,s in zip(a,b,c,e)])
        self.p = np.array(line+[points[-1]])
        self.leg = np.diff(self.p,axis=0)
        self.long = np.hypot(*self.leg.T)
        self.s = np.concatenate(([0.],np.cumsum(self.long)))
        self.length = float(self.s[-1])

    def at(self, s, offset=0.):
        i = int(np.clip(np.searchsorted(self.s,s)-1,0,len(self.leg)-1))
        u, v = self.leg[i]/self.long[i]
        t = s-self.s[i]
        return float(self.p[i,0]+u*t+offset*v), float(self.p[i,1]+v*t-offset*u)

    def turn(self, s):
        """Heading in degrees from the x axis."""
        (x,d), (u,v) = self.at(max(0.,s-.3)), self.at(min(self.length,s+.3))
        return degrees(atan2(v-d,u-x))

    def near(self, x, d):
        """Offset from the line, positive on its right, and the station beside the point."""
        a = np.array((x,d))-self.p[:-1]
        t = np.clip((a*self.leg).sum(1)/self.long**2,0.,1.)
        q = a-self.leg*t[:,None]
        r = np.hypot(*q.T)
        i = int(r.argmin())
        return float(r[i])*(1. if a[i,0]*self.leg[i,1] > a[i,1]*self.leg[i,0] else -1.), float(self.s[i]+t[i]*self.long[i])


river = Line([(38.,16.4),(27.,15.9),(16.,15.6),(6.,15.8),(-2.,16.3),(-8.,17.2),(-13.4,19.4),(-18.,23.4),(-22.,29.6),(-26.,38.),(-30.,50.)])
wide, wet = 1.8, -.62                                      # half the width of the Pineios and the height of its surface

church_x, church_d, church_turn, top = -1., 2.4, 20., 2.44  # the nave points to the east, 78 degrees. top is the hill's
tower_x, tower_d = 4.95, .45
stair_x, stair_d0, stair_d1 = -3.55, -10.5, -3.24
grid, corner = 14., (-3.4,-17.)                            # bearing of the streets, and where the main one enters the square


class Theatre:
    """An ancient theatre that opens towards the viewer. Its zones are (rows, tread, rise, walk above, wedges)."""
    def __init__(self, x, d, turn, floor, r0, zones, half, bank, wall):
        self.x, self.d, self.turn, self.floor, self.r0, self.zones, self.half, self.bank = x, d, turn, floor, r0, zones, radians(half), bank
        self.wall = r0+wall                                # masonry holds the ends of the seats this far, then grass
        self.rows, r, z = [], r0, 0.
        for k,(rows,tread,rise,walk,_) in enumerate(zones):
            for i in range(rows):
                z += rise
                self.rows.append((k,i,r,z,tread,rise))
                r += tread
            r += walk
        self.r, self.z = r, z

    def frame(self, name):
        return Frame(name,self.x,self.d,self.floor,self.turn)

    def height(self, r):
        return max([0.]+[z for _,_,q,z,_,_ in self.rows if q <= r])

    def polar(self, x, d):
        c, s = cos(radians(self.turn)), sin(radians(self.turn))
        u, v = (x-self.x)*c+(d-self.d)*s, (d-self.d)*c-(x-self.x)*s
        return hypot(u,v), atan2(u,v)

    def ground(self, x, d, z):
        """The hill here: cut away below the seats, banked up behind them and level in front."""
        r, a = self.polar(x,d)
        if r > self.r+self.bank+3.:
            return z
        front = r*sin(min(pi/2,abs(a)-self.half)) if abs(a) > self.half else -r*sin(min(pi/2,self.half-abs(a)))
        rim = self.floor+self.z-.02
        if front > -.38:                                   # level ground up to the walls, a grassy bank beside them
            low = min(z,self.floor-.05+.8*max(0.,r-self.r-.7))
            if r < self.wall:
                return low
            lift = self.floor+self.height(r-.12)-.1 if r < self.r else rim*(1.-ease((r-self.r-.5)/self.bank))
            return max(low,lift*(1.-ease((front+.1)/(.5+.75*lift)))*ease((r-self.wall)/.16))
        if r < self.r-.05:
            return self.floor+self.height(r-.3)-.22
        return max(z,rim*(1.-ease((r-self.r-.7)/self.bank)))


first = Theatre(3.3,-6.2,8.,.1,1.72,((11,.19,.14,.27,11),(5,.17,.135,.0,22)),104.,2.7,1.36)
second = Theatre(-6.55,-6.9,4.,.16,.78,((7,.14,.11,.0,5),),96.,1.4,.5)


def plateau(x, d):
    c, s = cos(radians(church_turn)), sin(radians(church_turn))
    p, q = (x-church_x)*c+(d-church_d)*s, (d-church_d)*c-(x-church_x)*s
    a = max(0.,-5.9-p)/3.1 if p < 0. else max(0.,p-6.5)/4.
    b = max(0.,-4.4-q)/6.3 if q < 0. else max(0.,q-3.3)/4.4
    return top*(1.-ease(hypot(a,b)))


def ramp(d):
    return top*min(1.,max(0.,(d-stair_d0)/(stair_d1-stair_d0)))


road = Line([(-11.6,-14.6),(-13.1,-10.4),(-14.1,-5.),(-14.5,1.),(-13.9,7.4),(-11.3,11.),(-8.7,13.2),(-7.75,14.4)],.7)


def verge(x, d):
    """Lawns between the hill and the streets on both sides of it."""
    if x < -9. and -12. < d < 9.2:
        return .1*ease((road.near(x,d)[0]-1.)/.35)*ease((d+11.6)/.4)*ease((9.1-d)/.6)
    if x > 9.8 and -11.6 < d < 4.4:
        return .1*ease((15.7+.05*d-x)/.35)*ease((d+11.4-.9*max(0.,11.6-x))/.4)*ease((4.4-d)/.5)
    return 0.


def terrain(x, d):
    """Frourio hill with its theatres, the channel of the Pineios and the level town."""
    z = plateau(x,d)
    if -10.6 < d < -1. and -10.9 < x < -1.4:               # lawns behind a low wall
        z = max(z,.16*ease((d+10.6)/.2)*ease((x+10.9)/.3)*ease((-1.-d)/1.5))
    z = max(second.ground(x,d,first.ground(x,d,z)),verge(x,d))
    if stair_d0 < d < stair_d1+.4:
        z += (ramp(d)-.05-z)*(1.-ease((abs(x-stair_x)-.86)/.8))
    if d > 8.:
        q, _ = river.near(x,d)
        k = town.size(d)
        z += town.base(d)-1.3*k*(1.-ease((abs(q)/k-wide+.35)/1.5))
    return z


def street_at(a, b):
    """From the plan of the streets, right of the main one and along it, to the scene."""
    c, s = cos(radians(grid)), sin(radians(grid))
    return corner[0]+a*c-b*s, corner[1]+a*s+b*c


# --- Materials -------------------------------------------------------------------------------

panes = []


def finishes():
    for name,tone,shade in (
            ('Church plaster','f8e8c8','dfc79a'), ('Church ashlar','ecd9b4','c7ad80'), ('Church trim','fffaf0','e6dac4'), ('Church brick','c8744f','985034'),
            ('Wall white','fbf7ee','e2d9c9'), ('Wall cream','f4e4c0','d8c094'), ('Wall pearl','ebe8e1','c8c3b9'), ('Wall sand','e7c998','c5a26e'), ('Wall peach','eebd9c','cb9474'),
            ('Wall butter','f0d892','cfb067'), ('Wall sky','bfd3de','97aebc'), ('Wall mint','c5d8bf','9eb497'), ('White paint','fffcf5','e8dfcf'), ('Concrete','cfc7b9','a89e90'),
            ('Clay floor','c98d6c','a5694c'), ('Cement floor','e0d5c1','bfb19a'), ('Pale floor','efe8da','d0c6b4'), ('Grey felt','b0aaa0','8d867c'),
            ('Paving','e6dac3','c6b697'), ('Paving rose','d9ae92','b58a6e'), ('Paving pale','f0e7d6','d5c7ac'), ('Paving grey','beb7ab','9b9488'), ('Marble','f8f2e6','dacfbd'), ('Asphalt','74727a','57565f'),
            ('Seat marble','fdf8ec','e3d9c6'), ('Seat worn','efe6d3','cfc2a9'), ('Riser','cdc0a8','a39478'), ('Stage stone','e9e1d0','b9ad97'), ('Orchestra earth','dcc7a0','bfa678'),
            ('Gravel path','e3d2b0','c4ae86'), ('Wall stone','d6c6a6','aa9778'), ('Earth','b89c74','937650'), ('Turf step','a3a964','7d8648'),
            ('Bark','7e6652','55432f'), ('Timber','9a6b43','69462b'), ('Bridge stone','d9ccb2','b0a083')):
        surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
    for name,tone,rough,metal in (
            ('White','fbf8f0',.5,0.), ('Red','cc3b2f',.5,0.), ('Blue','2263ad',.5,0.), ('Navy','20365c',.5,0.), ('Pale blue','86b8d3',.5,0.), ('Green','2f7f58',.6,0.), ('Yellow','f0be43',.6,0.),
            ('Orange','ea7c38',.6,0.), ('Black','27272c',.6,0.), ('Wine','8f3444',.6,0.), ('Teal','2f9192',.6,0.), ('Straw','f1dca8',.7,0.), ('Pink','e28fa1',.6,0.), ('Lilac','a797c9',.6,0.),
            ('Skin','d99d74',.6,0.), ('Hair','3a2a21',.7,0.), ('Rubber','2a2a2e',.8,0.), ('Door brown','6b4531',.6,0.), ('Recess','5c4a3f',.9,0.), ('Iron','34373c',.45,.4),
            ('Steel','c9ced1',.3,.7), ('Tank','eef0f2',.3,.3), ('Collector','1f3254',.14,.35), ('Glass','31444f',.18,.3), ('Terracotta','c4714d',.7,0.), ('Pool','3f9db0',.08,.1),
            ('Spray','eaf6f8',.3,0.), ('Bronze','4f5a4c',.45,.5), ('Zinc','aab4b8',.45,.3), ('Blind','e9dfca',.7,0.), ('Rail glass','a9c6cb',.14,.15)):
        surface(name,tone,rough,metal)
    gold = surface('Gold','e2ae49',.26,.75).node_tree.nodes['Principled BSDF']
    gold.inputs['Emission Color'].default_value = color('ffb648')
    for frame,phase in moments:
        key(gold.inputs['Emission Strength'],'default_value',{'night':.55,'dusk':.35,'evening':.1}.get(phase,0.),frame)
    surface('Bell chamber','6a5647',.9,glow=.12)
    for name,tone,glow in (('Lamp glass','ffdc9c',5.5),('Shop light','ffcb84',2.3)):
        surface(name,tone,.35,glow=glow)
    city_pantiles('Church tile','d88a63','a95c3d',rib=.15,course=.11)
    city_paving(material('Paving'),.62,.46,radians(grid))
    city_paving(material('Paving pale'),.4,.4,radians(grid))
    city_paving(material('Paving grey'),.26,.17,radians(grid))
    city_paving(material('Marble'),.62,.62,radians(church_turn))
    for name,course in (('Church ashlar',.13),('Wall stone',.1),('Stage stone',.12),('Bridge stone',.12)):
        city_bond(material(name),True,course=course)
    # Rooms are lit one by one. Dark panes mirror the sky.
    for i,(tone,shade,tint,gain) in enumerate((('5a7486','35475a','ffb060',.02), ('66808c','394c58','ffb060',.05), ('4d6271','2b3746','ffb060',.35),
                                               ('4f4a4a','2a2526','ffc074',1.7), ('5a4a40','30231f','ff9a42',1.25), ('625a52','302c2e','ffdc9e',2.1))):
        panes.append('Pane %d'%i)
        bs = surface(panes[-1],tone,.2,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color(tint)
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',{'night':1.05,'dusk':.95,'evening':.7,'dawn':.5,'day':.02}[phase]*gain,frame)
    for family,tones in {'Plane':('2f5230','3f6a38','558343','6f9b4c','8db359','abc76a','c8da84'), 'Citrus':('23412b','2f5730','437138','5c8a40','7ba34d','9ab95f','b9cd7e'),
                         'Pine':('223b2a','2e4d30','40633a','577b43','728f4d','90a65a','adbc70'), 'Cypress':('1b3325','25432c','325535','44693f','5a7f49','74934f','90a863'),
                         'Park':('41604a','4f7053','608260','72936a','87a677','9db888','b3c99c'), 'Olive':('566650','687a5b','7c8d6a','91a07d','a7b390','bcc6a5','d0d8bb')}.items():
        for i,tone in enumerate(tones):
            foliage(f'{family} {i}',tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
    for i,tone in enumerate(('c4306f','da4f90','ec86b5','f7efe2')):
        foliage(f'Bloom {i}',tone,(tone,(9.,9.,9.),.02))
    # Grass with drier patches, for the hill and the banks.
    for name,green,dry,share in (('Hill grass','7f9a4e','b9ad68',.52),('River grass','6f9348','9cab5c',.6)):
        g = bd._Graph(surface(name,green,.9,texture=('5f7d3c',(3.1,3.1,3.1),.05)))
        base = g.bs.inputs['Base Color']
        patch = g.node('MapRange',g.noise(.55,4.),share-.06,share+.12,0.,.85).outputs[0]
        g.set(base,g.blend(patch,base.links[0].from_socket,color(dry)))


def pane(rng, lit=.5):
    return panes[rng.choice((2,3,3,4,4,5)) if rng.random() < lit else rng.choice((0,0,1,1,2))]


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    """An upright sheet that faces the front of its frame, z at its centre."""
    f.face([(x-w/2.,d,z-h/2.),(x+w/2.,d,z-h/2.),(x+w/2.,d,z+h/2.),(x-w/2.,d,z+h/2.)],mat)


def slab(f, x, d, z, w, l, mat):
    f.face([(x-w/2.,d-l/2.,z),(x+w/2.,d-l/2.,z),(x+w/2.,d+l/2.,z),(x-w/2.,d+l/2.,z)],mat)


def turned(f, rows, mat, n=12, phase=None, lid=True):
    """Stacked regular polygons given as (radius, height)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2.*pi*i/n),sin(phase+2.*pi*i/n)) for i in range(n)]
    faces = [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)]
    if lid and rows[-1][0] > .001:
        faces.append(tuple(range(n*len(rows)-n,n*len(rows))))
    f.shape([(r*u,r*v,z) for r,z in rows for u,v in ring],faces,mat)


def disc(f, r0, r1, z, mat, n=36, a0=0., a1=2.*pi):
    """A flat ring, or the part of it between two angles. Angle zero points away from the viewer."""
    for i in range(n):
        p, q = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        inner = [(r0*sin(q),r0*cos(q),z),(r0*sin(p),r0*cos(p),z)] if r0 else [(0.,0.,z)]
        f.face([(r1*sin(q),r1*cos(q),z),(r1*sin(p),r1*cos(p),z)]+inner[::-1],mat)


def round_head(w, h, n=8):
    """Outline of an opening with a round head, anticlockwise from the lower left."""
    r = w/2.
    return [(-r,0.),(r,0.)]+[(r*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1)]


def opening(f, w, h, mat, frame=None, border=.05, proud=.03, n=8):
    """A round-headed window or door on the wall, its sill at zero, with a raised surround."""
    if frame:
        outer, inner = round_head(w+2.*border,h+border,n), round_head(w,h,n)
        m = len(outer)
        rings = [(x,-proud,z) for x,z in outer]+[(x,-proud,z) for x,z in inner]+[(x,0.,z) for x,z in outer]+[(x,-.004,z) for x,z in inner]
        faces = []
        for i in range(1,m):
            j = (i+1)%m
            faces += [(i,j,j+m,i+m),(i+2*m,j+2*m,j,i),(i+m,j+m,j+3*m,i+3*m)]
        f.shape(rings,faces,frame)
    f.face([(x,-.008,z) for x,z in round_head(w,h,n)],mat)


def arcade(f, x, w, h, rise, high, deep, mat, n=8):
    """One bay of solid wall over a passable arch: the spandrels in front, and the curved soffit."""
    points, faces = [], []
    for i in range(n+1):
        u, v = x-w/2.*cos(pi*i/n), h+rise*sin(pi*i/n)
        points += [(u,0.,v),(u,0.,high),(u,deep,v)]
        if i:
            k = 3*i-3
            faces += [(k,k+3,k+4,k+1),(k+3,k,k+2,k+5)]
    f.shape(points,faces,mat)


def archivolt(g, r, width, proud, spring, mat, n=12, foot=0.):
    """A moulded half ring on the wall, continued down to its foot."""
    def bow(r):
        return [(-r,-foot),*((-r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)),(r,-foot)]
    m = n+3
    points = [(x,d,spring+z) for line,d in ((bow(r+width),0.),(bow(r+width),-proud),(bow(r),-proud),(bow(r),0.)) for x,z in line]
    g.shape(points,[(j*m+i,j*m+m+i,j*m+m+i+1,j*m+i+1) for j in range(3) for i in range(m-1)],mat)


def cross(f, z, h, mat='Gold', r=.03):
    f.tube((0.,0.,z),(0.,0.,z+h),r,mat,n=5)
    f.tube((-.3*h,0.,z+.66*h),(.3*h,0.,z+.66*h),r,mat,n=5)


def smooth(name, x, d, z, rows, mat, n=48):
    """A smooth surface of revolution about an upright axis, rows as (radius, height)."""
    vs = [xyz(x+r*cos(2.*pi*i/n),d+r*sin(2.*pi*i/n),z+h) for r,h in rows for i in range(n)]
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    return mesh(name,vs,fs,mat,True)


def local(f, x=0., d=0.):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*bd.C-p.y*bd.S, p.x*bd.S+p.y*bd.C


def facing(f):
    """How squarely the front of a frame looks at the camera."""
    (x,d), (u,v) = local(f), local(f,0.,-1.)
    return ((u-x)*(lens.x-x)+(v-d)*(lens.d-d))/hypot(lens.x-x,lens.d-d)


# --- The hill, the river and the plain -------------------------------------------------------

def relief(name, xs, ds, sink, mat, keep=lambda x,d: True):
    """The ground as a net of squares. Where it sinks below the paving, the paving shows."""
    points = [(x,d,terrain(x,d)-sink) for x in xs for d in ds]
    n, faces = len(ds), []
    for i in range(len(xs)-1):
        for j in range(n-1):
            q = [i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1]
            if max(points[k][2] for k in q) > -sink+.004 or ds[-1] > 9.45 or xs[0] > 0.:
                if any(keep(*points[k][:2]) for k in q):
                    faces.append(tuple(q))
    mesh(name,[xyz(*p) for p in points],faces,mat,True)


def steps(a, b, by):
    n = max(1,round((b-a)/by))
    return [a+(b-a)*i/n for i in range(n+1)]


def land():
    """Grass on the hill, the banks of the Pineios and the paving below the town."""
    def open_(x, d):
        return all(t.polar(x,d)[0] > t.r-.5 or abs(t.polar(x,d)[1]) > t.half for t in (first,second))
    relief('Castle hill',steps(-15.2,16.4,.34),steps(-12.4,9.4,.34),.04,'Hill grass',open_)
    relief('Bank',steps(-37.,38.,.62),steps(9.1,24.,.5),.07,'River grass')
    relief('Bank',steps(-40.,-8.,.8),steps(24.,48.,.8),.1,'River grass')
    relief('Bank',steps(8.6,38.,.8),steps(4.3,9.1,.8),.07,'River grass')


def pineios():
    """Slow green water between grassy banks."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .1
    g.bs.inputs['Metallic'].default_value = .2
    ramp_ = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp_.elements[0].color, ramp_.elements[1].color = color('2f6660'), color('5f978c')
    stations, across = steps(.5,river.length-.5,.5), [(-1.+k/4.)*(wide+.8) for k in range(9)]
    points = []
    for s in stations:
        for o in across:
            k = town.size(river.at(s)[1])
            x, d = river.at(s,o*k)
            points.append(xyz(x,d,town.base(d)+wet*k+.008*sin(2.1*x-2.6*d+sin(.8*x))+.004*sin(4.3*x+3.1*d)))
    n = len(across)
    mesh('Πηνειός',points,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j)[::-1] for i in range(len(stations)-1) for j in range(n-1)],'Fjord',True)


def mountains():
    """Snow lies on Olympus and Ossa. Between them the wooded lower Olympus falls to the vale of Tempe."""
    bd.air(evening='aa9fc6',day='a6c5e6')
    rocks = dict(rock=('9a95a2','6b6480'),cover=('57705a','78845c'))
    bd.mountains('Τίταρος',[(-32,1.2),(-25,1.5),(-21,1.75),(-18.4,1.95),(-16,1.6),(-13,1.1),(-9,.8),(0,.5),(32,.3)],
                 214.,horizon,haze=.5,sky=.2,rugged=.6,seed=5,snow=1.25,detail=.55)
    bd.mountains('Όλυμπος',[(-32,.3),(-14,.4),(-11.8,.7),(-10.2,.9),(-8.8,1.),(-7.7,1.25),(-6.9,1.75),(-6.2,2.35),(-5.7,2.45),(-5.2,2.85),(-4.75,2.78),(-4.3,2.98),(-3.8,2.65),(-3.1,2.55),(-2.3,2.1),(-1.2,1.75),
                            (.4,1.5),(2.2,1.2),(4.5,.9),(8,.6),(32,.3)],
                 200.,horizon,haze=.29,sky=.09,rugged=.74,seed=3,snow=1.12,treeline=.36,mist=.24,spread=6.6,detail=.95,**rocks)
    bd.mountains('Όσσα',[(-32,.2),(9.,.3),(11.2,.6),(13.,1.1),(14.4,1.75),(15.5,2.45),(16.2,2.85),(16.7,3.),(17.3,2.75),(18.2,2.2),(19.6,1.6),(21.4,1.2),(24,.95),(32,.7)],
                 176.,horizon,haze=.27,sky=.08,rugged=.7,seed=17,snow=1.55,treeline=.42,mist=.22,spread=6.4,detail=.9,**rocks)
    bd.hills('Κάτω Όλυμπος',[(-32,.35),(-16,.5),(-9,.35),(-3,.5),(0,.8),(2.6,1.15),(5.,1.3),(7.2,1.05),(9.4,.7),(11.,.42),(13,.5),(17,.62),(22,.6),(32,.8)],
             158.,horizon+.0004,haze=.3,seed=8,rugged=.5,lights=(60,-20.,24.),canopy=.05,detail=.7,woods=('48654f','7f8a58'))


def kampos():
    """The plain of Thessaly: striped fields with rows of poplars between them."""
    draw = Random(32)
    land_ = bd.City('Θεσσαλικός κάμπος',31,near=52.,far=136.,level=town.base(52.)-.05,top=horizon+.0003,turn=.38,shrink=.3,cell=(11.,4.2),
                    storey=.17,pitch=.2,street=.07,warp=.24,haze=(.2,.44),sky=.1,paint=52.)
    land_.fill(lambda x,d: 'copse' if draw.random() < .05 else 'field',cypress=.6,leafy=.55,trees=('55753f','71894a','466640'),paving='a39a68',lamps=0,glow=.1,
               crops=('d9c062','7f9f49','e6d596','a9b957','c79f63','8fae50','d3b45a'),lawn='93a05a')


def villages():
    """White houses with red roofs around a small domed church, out in the fields."""
    rng = Random(18)
    base = bd.Site('Κάμπος',1,52.,136.,town.base(52.)-.05,horizon+.0003).ground
    for x,d,n,k in ((-31.,74.,30,.6),(-14.5,84.,30,.58),(3.8,96.,24,.55),(14.5,72.,30,.6),(34.,88.,34,.58),(24.,108.,26,.52),(-24.5,106.,24,.52),(-38.,100.,26,.52),(9.6,116.,22,.5)):
        haze = .2+.2*(d-52.)/84.
        wall, roof, leaf_ = bd._matter('f2e8d6',haze,.1), [bd._matter(t,haze,.1) for t in ('b9654a','a9583f','c27a58')], bd._matter('56744a',haze,.1)
        f = Frame('Valley • χωριά',x,d,base(x,d))
        for i in range(n):
            a, r = 2.39996*i, 1.05*k*sqrt(i)
            u, v = r*cos(a)*1.5, r*sin(a)*.9
            if i == 0:
                f.box(0.,0.,.32*k,.8*k,.7*k,.64*k,wall)
                turned(f.child(0.,0.,.62*k),[(.3*k,0.),(.3*k,.22*k),(.24*k,.36*k),(.1*k,.46*k),(0.,.49*k)],roof[0],10)
                f.box(.66*k,0.,.5*k,.24*k,.24*k,1.*k,wall)
                turned(f.child(.66*k,0.,1.*k),[(.19*k,0.),(0.,.24*k)],roof[0],4,pi/4.)
                continue
            g, w, l, h = f.child(u,v,0.,rng.uniform(-30.,30.)), rng.uniform(.6,.95)*k, rng.uniform(.5,.7)*k, rng.uniform(.3,.52)*k
            g.box(0.,0.,h/2.,w,l,h,wall)
            tile = rng.choice(roof)
            for s in (-1,1):
                g.face([(-w*.56,s*l*.58,h-.02),(w*.56,s*l*.58,h-.02),(w*.56,0.,h+.24*k),(-w*.56,0.,h+.24*k)][::-s],tile)
            for s in (-1,1):
                g.face([(s*w*.5,-l*.5,h),(s*w*.5,l*.5,h),(s*w*.5,0.,h+.21*k)][::s],wall)
            if i%2:
                t = f.child(u+.7*k,v+.3*k)
                t.lump(0.,0.,.34*k,.26*k,.26*k,.36*k,leaf_,rng,n=6,bands=3)


# --- The ancient theatres --------------------------------------------------------------------

def around(r, a, z=0.):
    return r*sin(a), r*cos(a), z


def cavea(t, rng, ruined):
    """Rows of marble seats with an overhanging lip, cut by stairs. Where the seats are lost, grass grows on the steps."""
    g, bush = t.frame('Worn stone'), t.frame('Terrace flowers • αρχαίο θέατρο')
    for k,i,r,z,tread,rise in t.rows:
        wedges = t.zones[k][4]
        m = .085/r
        for w in range(wedges):
            a0, a1 = -t.half+2.*t.half*w/wedges+m*(w > 0), -t.half+2.*t.half*(w+1)/wedges-m*(w < wedges-1)
            n = max(1,round((a1-a0)*r/.44))
            for j in range(n):
                p, q = a0+(a1-a0)*j/n, a0+(a1-a0)*(j+1)/n
                if ruined(k,i,(p+q)*.5):
                    h, e = z-rng.uniform(.0,.05), r+tread+.03
                    g.face([around(r+.05,p,z-rise-.03),around(r+.05,q,z-rise-.03),around(r+.09,q,h),around(r+.09,p,h)],'Turf step')
                    g.face([around(r+.09,p,h),around(r+.09,q,h),around(e,q,z-.01),around(e,p,z-.01)],'Hill grass')
                    if rng.random() < .05:
                        bush.spray(*around(r+.12,(p+q)*.5,z+.04),.13,.13,.1,'Olive %d'%rng.randint(1,3),rng,n=5)
                    continue
                h, e = z-rng.uniform(0.,.006), r+tread+.034
                mat = rng.choice(('Seat marble',)*6+('Seat worn',)*(2+3*k))
                g.face([around(r+.03,p,z-rise-.012),around(r+.03,q,z-rise-.012),around(r+.03,q,h-.04),around(r+.03,p,h-.04)],'Riser')
                g.face([around(r,p,h-.045),around(r,q,h-.045),around(r,q,h),around(r,p,h)],mat)
                g.face([around(r,p,h),around(r,q,h),around(e,q,h),around(e,p,h)],mat)
                if j == 0:
                    low = h-rise-.02 if w else -.1
                    g.face([around(r+tread,p,low),around(r,p,low),around(r,p,h),around(r+tread,p,h)],'Seat worn')
                if j == n-1:
                    low = h-rise-.02 if w < wedges-1 else -.1
                    g.face([around(r,q,low),around(r+tread,q,low),around(r+tread,q,h),around(r,q,h)],'Seat worn')
        for w in range(1,wedges):
            a = -t.half+2.*t.half*w/wedges
            if ruined(k,i,a):
                continue
            for j in (0,1):                                # two steps to a row
                s, e, h = r+tread*j*.5, r+tread*(j+1)*.5+.01, z-rise*.5*(1-j)
                g.face([around(s,a-m,h-rise*.5-.01),around(s,a+m,h-rise*.5-.01),around(s,a+m,h),around(s,a-m,h)],'Riser')
                g.face([around(s,a-m,h),around(s,a+m,h),around(e,a+m,h),around(e,a-m,h)],'Seat worn')
    z = 0.
    for k,(rows,tread,rise,walk,_) in enumerate(t.zones):
        z += rows*rise
        if walk:
            r = [q for z_,_,q,_,_,_ in t.rows if z_ == k][-1]+tread
            disc(g,r,r+walk+.03,z-.004,'Gravel path',48,-t.half,t.half)
            for a in (-t.half,t.half):
                g.face([around(r,a,-.1),around(r+walk,a,-.1),around(r+walk,a,z-.004),around(r,a,z-.004)][::1 if a > 0. else -1],'Seat worn')
    # The orchestra with its marble gutter, and gravel on both sides.
    disc(g,0.,t.r0-.17,.0,'Orchestra earth',44)
    disc(g,t.r0-.17,t.r0+.04,.012,'Seat worn',44,-t.half-.12,t.half+.12)


def end_walls(t, rng):
    """The two walls that hold the ends of the lower seats. Farther out a grassy bank has taken their place."""
    f, tilt = t.frame('Αρχαίο θέατρο • αναλήμματα'), 90.-degrees(t.half)
    for s in (-1,1):
        g = f.child(turn=s*tilt)
        r = t.r0-.02
        while r < t.wall:
            w = min(rng.uniform(.26,.36),t.wall-r+.01)
            high, x = t.height(r+w-.02)+.05, s*(r+w/2.)
            g.box(x,-.11,high/2.-.2,w-.008,.22,high+.4,rng.choice(('Stage stone','Stage stone','Seat worn')))
            g.box(x,-.115,high+.015,w+.004,.27,.04,'Seat marble')
            r += w
        x, high = s*(t.wall+.13), t.height(t.wall)+.13
        g.box(x,-.12,high/2.-.2,.27,.32,high+.4,'Stage stone')
        g.box(x,-.12,high+.02,.33,.38,.05,'Seat marble')


def skene(t, rng):
    """What is left of the stage building: a row of half columns and the footings of four rooms."""
    f = t.frame('Αρχαίο θέατρο • σκηνή')
    slab(t.frame('Worn stone'),0.,-t.r0-1.02,-.012,2.*t.r+1.2,2.5,'Gravel path')
    slab(t.frame('Worn stone'),0.,(-t.r0+.23-.25)/2.,-.012,2.*t.wall+.2,t.r0-.48,'Gravel path')
    f.box(0.,-t.r0-2.27,-.05,2.*t.r+1.3,.14,.16,'Seat worn')
    for s in (-1,1):
        f.box(s*(t.r+.6),-t.r0-1.02,-.055,.12,2.4,.15,'Seat worn')
    y = -t.r0-.42
    f.box(0.,y,.03,5.3,.24,.1,'Stage stone')
    whole = {2:.72,3:.72,4:.72,5:.4,8:.72,9:.72,11:.5,1:.3,10:.36}
    for i in range(13):
        x, h = (i-6)*.42, whole.get(i,rng.choice((.12,.2,.28)))
        f.box(x,y+.02,.08+h/2.,.13,.1,h,'Seat worn')
        f.tube((x,y-.04,.08),(x,y-.04,.08+h),.062,'Seat marble',.054,n=8)
    for x,w in ((-1.26,1.06),(1.05,.64)):
        f.box(x,y,.86,w,.2,.13,'Seat marble')
        f.box(x,y-.01,.945,w+.06,.26,.04,'Seat worn')
    front, back = y-.5, y-1.42
    def wall(x0, d0, x1, d1):
        n = max(1,round(hypot(x1-x0,d1-d0)/.4))
        for i in range(n):
            t0, t1 = i/n, (i+1)/n
            h = rng.uniform(.16,.42)
            f.box(x0+(x1-x0)*(t0+t1)/2.,d0+(d1-d0)*(t0+t1)/2.,h/2.-.05,abs(x1-x0)/n+.15*(x0 == x1)-.006,abs(d1-d0)/n+.15*(d0 == d1)-.006,h+.1,rng.choice(('Stage stone','Stage stone','Seat worn')))
    for a,b in ((-3.,-1.72),(-1.3,-.24),(.24,1.3),(1.72,3.)):      # three doors
        wall(a,front,b,front)
    wall(-3.,back,3.,back)
    for x in (-3.08,-1.5,0.,1.5,3.08):
        wall(x,back+.09,x,front-.09)
    for s in (-1,1):                                               # the wings beside the stage
        f.box(s*3.62,y-.36,.07,.84,1.2,.2,'Stage stone')
        for i in range(3):
            f.tube((s*(3.32+.3*i),y+.12,.17),(s*(3.32+.3*i),y+.12,.17+(.3,.16,.42)[i]),.07,'Seat worn',.06,n=8)
    for _ in range(16):                                            # loose blocks beside the way in
        s, x, d = rng.choice((-1,1)), rng.uniform(4.2,5.1), rng.uniform(-3.3,-1.75)
        f.child(s*x,d,.03,rng.uniform(0.,90.)).box(0.,0.,.06,rng.uniform(.14,.3),.14,.14,rng.choice(('Seat worn','Stage stone')))


def second_scene(t, rng):
    f = t.frame('Δεύτερο θέατρο • σκηνή')
    slab(t.frame('Worn stone'),0.,-t.r0-.55,-.012,2.*t.r+.5,1.5,'Gravel path')
    slab(t.frame('Worn stone'),0.,(-t.r0+.2-.1)/2.,-.012,2.*t.wall+.1,t.r0-.3,'Gravel path')
    f.box(0.,-t.r0-1.3,-.08,2.*t.r+.6,.12,.2,'Seat worn')
    for s in (-1,1):
        f.box(s*(t.r+.25),-t.r0-.55,-.085,.1,1.42,.19,'Seat worn')
    for i in range(9):
        h = rng.choice((.1,.16,.22,.36))
        f.box((i-4)*.29,-t.r0-.2,h/2.-.04,.2,.14,h+.08,'Stage stone')
    for x0,x1 in ((-1.3,-.3),(.3,1.3)):
        for i in range(3):
            f.box(x0+(x1-x0)*(i+.5)/3.,-t.r0-.62,.08,.33,.13,rng.uniform(.18,.3),'Stage stone')


# --- Agios Achillios -------------------------------------------------------------------------

def biforium(g, u, z, w, h, light):
    """Two round-headed lights with a marble shaft between them, below one arch of brick."""
    opening(g.child(u,0.,z),w,h,'Church trim','Church brick',.075,.04)
    for s in (-1,1):
        opening(g.child(u+s*.235*w,-.012,z+.04),.36*w,h-.3*w-.02,light)
    g.tube((u,-.035,z+.04),(u,-.035,z+h-.52*w),.02,'Marble',n=6)
    g.box(u,-.035,z+h-.5*w,.08,.07,.045,'Marble')
    g.box(u,-.04,z-.02,w+.18,.09,.05,'Church trim')


def cornice(g, x, z, w, teeth=True):
    """A moulding under the eaves with a row of bricks set on edge."""
    g.box(x,-.05,z-.03,w,.12,.06,'Church trim')
    g.box(x,-.012,z-.17,w,.03,.04,'Church brick')
    if teeth:
        n = round(w/.11)
        for i in range(n):
            g.box(x+w*((i+.5)/n-.5),-.03,z-.1,.055,.06,.07,'Church brick')


def gable_roof(h, half, d0, d1, z, rise, wall=True, over=.13):
    """Two slopes of tiles. The ridge runs away from the gable at d0."""
    k = rise/half
    foot = z-k*over
    for s in (-1,1):
        x = s*(half+over)
        h.face([(0.,d0-over,z+rise),(x,d0-over,foot),(x,d1,foot),(0.,d1,z+rise)][::s],'Church tile')
        h.face([(x,d0-over,foot-.06),(x,d1,foot-.06),(x,d1,foot),(x,d0-over,foot)][::s],'Terracotta')
        h.beam((x,d0-over+.03,foot-.045),(0.,d0-over+.03,z+rise-.045),.07,.06,'Church trim')
    h.tube((0.,d0-over,z+rise+.012),(0.,d1,z+rise+.012),.045,'Terracotta',n=5)
    if wall:
        h.face([(-half,d0,z),(half,d0,z),(0.,d0,z+rise)],'Church plaster')


def great_window(g, r, sill, spring):
    """Three tall lights and a lunette inside a wide arch of brick, as in the end walls of the transept."""
    opening(g.child(0.,0.,sill),2.*r,spring-sill+r,'Church trim','Church brick',.1,.07,14)
    for x,w in ((-.66*r,.5*r),(0.,.58*r),(.66*r,.5*r)):
        opening(g.child(x,-.012,sill+.06),w,spring-sill-.1,panes[2],n=6)
    for i,(a,b) in enumerate(((.08,.3),(.36,.64),(.7,.92))):          # glass between the ribs of the lunette
        ring = [(q*r*cos(pi*(a+(b-a)*k/4.)),-.02,spring+.05+q*r*sin(pi*(a+(b-a)*k/4.))) for q,ks in ((.36,range(4,-1,-1)),(.88,range(5))) for k in ks]
        g.face(ring,panes[(2,1,2)[i]])
    for x in (-.35*r,.35*r):
        g.tube((x,-.05,sill+.04),(x,-.05,spring-.12),.032,'Marble',n=6)
        g.box(x,-.05,spring-.09,.11,.1,.07,'Marble')
    g.box(0.,-.03,spring+.01,2.*r,.06,.06,'Church trim')
    archivolt(g,r+.2,.07,.05,spring,'Church trim',16,spring-sill-.1)


def drum(g, r, z, h, sides, light):
    """The drum below the dome: a window on every side, shafts at the corners, tiled brows above the arches."""
    turned(g,[(r+.1,z-.1),(r+.1,z),(r+.02,z+.04)],'Church trim',sides,0.)
    turned(g,[(.8*r,z),(.8*r,z+h)],'Bell chamber',sides,0.)
    side = 2.*r*sin(pi/sides)
    for i in range(sides):
        a = 2.*pi*(i+.5)/sides
        b = g.child(r*cos(pi/sides)*sin(a),-r*cos(pi/sides)*cos(a),z,degrees(a))
        if facing(b) < -.3:
            panel(b,0.,0.,h*.5,side,h,'Church plaster')
            continue
        w = .52*side
        spring = h-.5*w-.12
        for s in (-1,1):
            b.box(s*(side+w)/4.,.05,.5*h-.004*(i%2),(side-w)/2.,.1,h,'Church plaster')
        arcade(b,0.,w,spring,.5*w,h,.1,'Church plaster',8)
        archivolt(b,.5*w,.05,.03,spring,'Church brick',8,spring-.1)
        panel(b,0.,.07,.5*(h-.1),w,h-.1,light[i%len(light)])
        b.tube((side/2.,-.015,0.),(side/2.,-.015,h-.16),.036,'Marble',n=6)
        b.box(side/2.,-.015,h-.13,.1,.09,.06,'Church trim')
        m = 8                                              # the brow
        bow = [(x_*cos(pi*k/m),q,h-.12+x_*.62*sin(pi*k/m)) for q in (-.12,.16) for x_ in (.5*side,) for k in range(m+1)]
        b.shape(bow,[(k,k+1,k+m+2,k+m+1) for k in range(m)],'Church tile')
        b.face(bow[:m+1],'Church brick')


def church():
    """A broad domed church on a cross plan: nave and transept under gabled roofs, low aisles in the corners, one great dome."""
    f = Frame('Άγιος Αχίλλιος',church_x,church_d,top+.02,church_turn)
    P, T, B, R = 'Church plaster', 'Church trim', 'Church brick', 'Church tile'
    west, east, half, arm = 4.8, 3.8, 2.8, 1.5
    aisle, nave, rise = 2.1, 3.25, .72
    for o,h in ((.46,.07),(.26,.14)):
        f.box((east-west)/2.,0.,h/2.,west+east+2.*o,2.*half+.4+2.*o,h,'Marble')
    g = f.child(z=.14)
    bays = ((-3.5,-arm),(arm,3.2))
    for s in (-1,1):
        for p0,p1 in bays:
            m, w = (p0+p1)/2., p1-p0
            g.box(m,s*(half+arm)/2.,aisle/2.,w,half-arm,aisle,P)
            q = [(p0,s*(half+.13),aisle-.05),(p1,s*(half+.13),aisle-.05),(p1,s*arm,aisle+.6),(p0,s*arm,aisle+.6)]
            g.face(q[::-s],R)
            g.face([(p0,s*(half+.13),aisle-.11),(p1,s*(half+.13),aisle-.11),(p1,s*(half+.13),aisle-.05),(p0,s*(half+.13),aisle-.05)][::-s],'Terracotta')
            g.face([(p1,s*half,aisle-.05),(p1,s*arm,aisle-.05),(p1,s*arm,aisle+.59)][::-s],P)
    g.box(-2.475,0.,nave/2.,2.05,2.*arm,nave,P)
    g.box(2.325,0.,nave/2.,1.75,2.*arm,nave,P)
    for s in (-1,1):
        g.box(0.,s*2.22,nave/2.,2.*arm,1.6,nave,P)
    for turn,d0 in ((0.,-3.02),(180.,-3.02),(-90.,-3.5),(90.,-3.2)):
        gable_roof(g.child(turn=turn),arm,d0,-1.3,nave,rise)
    # The south flank, which faces the viewer.
    south = g.child(0.,-half)
    for p0,p1 in bays:
        m, w = (p0+p1)/2., p1-p0
        south.box(m,-.02,.2,w,.05,.4,'Church ashlar')
        for u in (m-.25*w,m+.25*w):
            biforium(south,u,.72,.54,.98,panes[1 if u < 0. else 2])
        south.box(m,-.006,1.18,w,.02,.045,B)
        cornice(south,m,aisle-.08,w)
        clear = g.child(m,-arm)
        for u in (-.28*w,.28*w):
            opening(clear.child(u,0.,aisle+.72),.2,.34,panes[2],B,.04,.03,6)
        cornice(clear,0.,nave-.02,w,False)
    end = g.child(0.,-3.02)
    for u in (-arm+.11,arm-.11):
        end.box(u,-.03,nave/2.,.2,.08,nave-.01,'Church ashlar')
    end.box(0.,-.02,.2,2.*arm,.05,.4,'Church ashlar')
    great_window(end,.92,1.52,2.22)
    opening(end.child(0.,0.,3.42),.24,.24,panes[3],B,.05,.04,8)
    door = end.child(0.,-.05)
    opening(door,.62,1.02,'Door brown',T,.07,.04)
    for s in (-1,1):
        door.tube((s*.56,-.42,0.),(s*.56,-.42,.98),.045,'Marble',.04,n=8)
        door.box(s*.56,-.42,1.,.13,.13,.07,T)
        door.box(s*.56,-.2,1.06,.09,.5,.06,T)
    door.face([(-.74,-.56,1.08),(.74,-.56,1.08),(.74,.03,1.34),(-.74,.03,1.34)],R)
    door.box(0.,-.555,1.05,1.48,.04,.06,T)
    # Narthex: a cross roof in front of the nave, with its gables to the south and the north.
    n = g.child(-4.15,0.)
    n.box(0.,0.,1.25,1.3,2.*half+.02,2.5,P)
    gable_roof(n,.65,-half-.01,half+.13,2.5,.42)
    e = n.child(0.,-half-.01)
    e.box(0.,-.02,.2,1.3,.05,.4,'Church ashlar')
    biforium(e,0.,.78,.56,1.18,panes[3])
    cornice(e,0.,2.44,1.3)
    e.box(0.,-.006,1.28,1.3,.02,.045,B)
    # The west front with its porch of three arches.
    w = g.child(-west,0.,0.,-90.)
    w.box(0.,-.02,.2,2.*half,.05,.4,'Church ashlar')
    for u in (-2.2,2.2):
        biforium(w,u,.78,.56,1.18,panes[4])
    cornice(w,0.,2.44,2.*half)
    deep = .85
    for i in (-1,0,1):
        arcade(w.child(0.,-deep),i*1.02,.8,1.02,.38,1.7,.14,P,10)
        archivolt(w.child(i*1.02,-deep),.4,.07,.035,1.02,B,10)
        opening(w.child(i*1.02,-.01),.6,1.12,'Door brown',T,.06,.04)
    for i in range(4):
        u = (i-1.5)*1.02
        w.tube((u,-deep+.07,0.),(u,-deep+.07,.92),.065,'Marble',.056,n=8)
        w.box(u,-deep+.07,.97,.2,.18,.1,T)
        w.box(u,-deep+.07,1.36,.22,.14,.68,P)
    for s in (-1,1):
        w.box(s*1.6,-deep/2.,1.36,.14,deep,.68,P)
    w.face([(-1.78,-deep-.14,1.66),(1.78,-deep-.14,1.66),(1.78,.0,2.06),(-1.78,.0,2.06)],R)
    w.box(0.,-deep-.13,1.63,3.56,.05,.07,T)
    top_ = g.child(-3.5,0.,0.,-90.)
    opening(top_.child(0.,0.,2.98),.74,.7,panes[3],B,.06,.04,10)
    # Three apses at the east end.
    for q,r,h in ((0.,1.08,2.5),(-2.1,.56,1.7),(2.1,.56,1.7)):
        a = g.child(3.2,q)
        turned(a,[(r,0.),(r,h)],P,14,0.,False)
        turned(a,[(r+.03,h-.16),(r+.03,h-.1)],B,14,0.,False)
        turned(a,[(r+.09,h-.05),(r+.09,h),(r*.55,h+.34*r),(0.,h+.46*r)],R,14,0.,False)
        for t in (-50.,-10.):
            b = a.child(turn=t+90.)
            opening(b.child(0.,-r*cos(pi/14.)-.004,.5*h-.3),.22 if r > 1. else .16,.34*h,panes[2],B,.045,.03,6)
    # Crossing, drum and dome.
    g.box(0.,0.,3.64,3.06,3.06,1.28,P)
    for turn in (0.,-90.):
        c = g.child(turn=turn).child(0.,-1.53)
        cornice(c,0.,4.3,3.06)
    turned(g,[(1.66*sqrt(2.),4.3),(1.5,4.46)],R,4,pi/4.,False)
    z, h = 4.44, .82
    drum(g,1.4,z,h,14,(panes[1],panes[2],panes[1],panes[3]))
    rows = [(1.5,-.05),(1.47,.03)]+[(1.47*cos(pi/2.*i/12.)**.92,.03+.94*sin(pi/2.*i/12.)) for i in range(1,12)]+[(.08,.98)]
    x, d = local(g)
    smooth('Άγιος Αχίλλιος • τρούλος',x,d,top+.16+z+h,rows,R,56)
    crown = z+h+.98
    turned(g,[(.15,crown-.04),(.17,crown+.02),(.08,crown+.07)],'Gold',10)
    g.lump(0.,0.,crown+.11,.08,.08,.075,'Gold',n=8,bands=4)
    cross(g.child(turn=-20.),crown+.15,.5,r=.032)
    for x,d,z,watts,toward in ((-5.2,-5.,.1,30.,(-3.2,-2.8,2.)), (-1.3,-5.2,.1,26.,(-.4,-3.,2.4)), (2.6,-4.8,.1,24.,(2.,-2.8,1.8)), (-7.6,-1.6,.1,30.,(-4.8,-.6,1.8)), (-7.4,1.8,.1,22.,(-4.8,.8,1.8)),
                                (-2.3,-1.9,4.4,11.,(-.6,-.8,5.4)), (1.9,-2.,4.4,11.,(.6,-.9,5.4)), (-2.,.6,4.6,8.,(-.8,.2,5.5))):
        g.light('Άγιος Αχίλλιος • προβολείς',(x,d,z),watts,.25,'ffd3a0',toward)


def bell_tower():
    """The free-standing bell tower: a plain shaft, a window storey, an open belfry and the flag."""
    f = Frame('Καμπαναριό',tower_x,tower_d,top,church_turn)
    P, T, B = 'Church plaster', 'Church trim', 'Church brick'
    w = 1.22
    f.box(0.,0.,.07,w+.5,w+.5,.14,'Marble')
    f.box(0.,0.,.4,w+.1,w+.1,.62,'Church ashlar')
    f.box(0.,0.,1.75,w,w,2.4,P)
    for z,q in ((2.98,.2),(4.24,.2),(5.5,.24)):
        f.box(0.,0.,z,w+q,w+q,.09,T)
        f.box(0.,0.,z-.09,w+.1,w+.1,.07,B)
    f.box(0.,0.,3.58,w-.06,w-.06,1.2,P)
    for a in (-1,1):
        for b in (-1,1):
            f.box(a*(w/2.-.07),b*(w/2.-.07),1.8,.2,.2,2.24,'Church ashlar')
            f.box(a*(w/2.-.1),b*(w/2.-.1),3.58,.16,.16,1.16,'Church ashlar')
            f.box(a*(w/2.-.13),b*(w/2.-.13),4.84,.2,.2,1.2,P)
    f.box(0.,0.,4.75,.3,.3,1.,'Bell chamber')
    for turn in (0.,-90.,90.,180.):
        g = f.child(turn=turn).child(0.,-w/2.)
        for z in (.95,1.95):
            opening(g.child(0.,0.,z),.15,.52,panes[1],B,.045,.035,6)
        biforium(g.child(0.,.03),0.,3.22,.56,.78,'Recess')
        b = g.child(0.,.03,4.29)                           # the open belfry
        for s in (-1,1):
            arcade(b,s*.2,.32,.66,.16,1.16,.13,P,7)
            archivolt(b.child(s*.2),.16,.04,.03,.66,B,7)
        b.tube((0.,.06,0.),(0.,.06,.66),.036,'Marble',n=6)
        b.box(0.,.06,.68,.12,.14,.06,T)
        b.box(0.,.03,.1,.82,.04,.05,T)
    for x in (-.24,.24):
        turned(f.child(x,-.28,4.62),[(.13,0.),(.11,.05),(.075,.17),(.04,.21)],'Bronze',10)
    turned(f,[((w/2.+.2)*sqrt(2.),5.55),(.03,6.28)],'Church tile',4,pi/4.)
    f.lump(0.,0.,6.3,.055,.055,.055,'Gold',n=8)
    cross(f.child(turn=-20.),6.33,.34,r=.024)
    px, pd = w/2.+.1, -w/2.-.06
    f.tube((px,pd,4.3),(px,pd,7.42),.022,'White',.014,n=6)
    f.lump(px,pd,7.44,.036,.036,.036,'Gold',n=6)
    for z in (4.36,5.5):
        f.box(px-.06,pd+.05,z,.16,.12,.04,'Iron')
    x, d = local(f,px,pd)
    flag('Ελληνική σημαία',x+.02,d,top+6.6,1.2,.78)
    for x,d,toward in ((-1.5,-1.6,(-.3,-.5,2.6)),(1.2,-1.9,(.2,-.6,2.6))):
        f.light('Καμπαναριό • προβολείς',(x,d,.1),16.,.2,'ffd3a0',toward)
    f.light('Καμπαναριό • φως',(0.,-.42,4.9),2.6,.1,'ffc887')


def flag(name, x, d, z, w, h):
    """Nine stripes and a cross in the canton. The cloth streams to the right of its pole."""
    cols, rows = 18, 9
    def silk(i, j):
        u, v = i/cols, j/rows
        return xyz(x+w*u*(.97-.02*v),d+.07*w*sin(7.4*u+.8*v)*u+.02*w*sin(15.*u-1.3*v)*u,z+h*v-.09*w*u*u+.04*w*sin(5.9*u)*u)
    cloth = grid_mesh(name,cols,rows,silk,['Blue','White'])
    for k,p in enumerate(cloth.data.polygons):
        i, j = divmod(k,rows)
        p.material_index = int(i in (2,3) or j == 6) if i < 6 and j > 3 else (8-j)%2
    cloth['breeze'] = 1.



# --- Outlines and lines of sight -------------------------------------------------------------

def cut(loop, u, v, c):
    """The part of a convex outline with u*x + v*d below c."""
    out = []
    for a,b in zip(loop,loop[1:]+loop[:1]):
        p, q = a[0]*u+a[1]*v-c, b[0]*u+b[1]*v-c
        if p <= 0:
            out.append(a)
        if p*q < 0:
            t = p/(p-q)
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return out


def sides(loop):
    """Every side of an anticlockwise outline as (u, v, c). A point lies u*x+v*d-c metres inside it."""
    out = []
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        out.append(((b-e)/n,(c-a)/n,((b-e)*a+(c-a)*b)/n))
    return out


def inside(loop, x, d, margin=0.):
    return all(u*x+v*d-c >= margin for u,v,c in sides(loop))


# How tall the town is at every spot, so nothing is drawn where a nearer house hides it.
cell, map_x, map_d = .2, -40., -80.
heights = np.full((400,500),-9.)


def raise_map(loop, h):
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(399,int((v-map_x)/cell))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(499,int((v-map_d)/cell))) for v in (min(ds),max(ds))]
    x, d = map_x+cell*(np.arange(i0,i1+1)+.5)[:,None], map_d+cell*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in sides(loop):
        mask &= u*x+v*d-c >= 0.
    part = heights[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def roofline(x, d):
    i, j = int((x-map_x)/cell), int((d-map_d)/cell)
    return heights[i,j] if 0 <= i < 400 and 0 <= j < 500 else -9.


def sight(x, d, z):
    """Direction from a point towards the camera, and how much the line rises for each metre."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    return u/n, v/n, (lens.z-z)/n


def seen(x, d, z, slack=.12):
    """Whether the camera sees a point over the houses in front of it, inside the frame."""
    p, q = lens.see(x,d,z)
    if abs(p) > 27.5 or q > 1.12:
        return False
    u, v, rise = sight(x,d,z)
    return all(z+rise*s+slack > roofline(x+u*s,d+v*s) for s in (.25,.5,.8,1.2,1.7,2.3,3.,3.8,4.7,5.7,6.8,8.,9.5,11.,13.))


# --- Planting --------------------------------------------------------------------------------

def tree(f, family, h, r, rng, count=6, flat=.7, label='Crown clusters • δέντρα', trunk=.62, tones=(2,4)):
    """A broadleaf crown of a few sprays around a short trunk."""
    f.tube((0.,0.,-.03),(.03*h,0.,h*trunk),.045*h**.7,'Bark',.03*h**.7,n=6)
    crown = f.child(name=label)
    first_ = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.6*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.32-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,'%s %d'%(family,rng.randint(*tones)),rng,n=6)
    crown.finish_crown(first_)


def plane_tree(f, h, rng, count=8):
    """A plane tree, the shade of every Greek square."""
    r = .43*h
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube((0.,0.,.36*h),(.22*h*cos(a),.22*h*sin(a),.66*h),.022*h**.8,'Bark',.012*h**.8,n=4)
    tree(f,'Plane',h,r,rng,count,.78,'Plane trees • πλατάνια',.5,(2,4))


def orange_tree(f, h, rng):
    """A clipped bitter orange, with fruit."""
    f.tube((0.,0.,-.02),(0.,0.,h*.5),.035,'Bark',n=5)
    crown = f.child(name='Crown clusters • νεραντζιές')
    first_ = len(crown.parts.faces)
    for i in range(3):
        a, s = 2.1*i+rng.random(), h*rng.uniform(.25,.31)
        crown.spray(.1*h*cos(a),.1*h*sin(a),h*(.66+.05*(i%2)),s,s,s*.92,'Citrus %d'%rng.randint(2,3),rng,n=6)
    for i in range(7):
        a, z = 2.4*i+rng.random(), rng.uniform(-.55,.6)
        crown.lump(.3*h*cos(a)*sqrt(1.-z*z),.3*h*sin(a)*sqrt(1.-z*z),h*(.68+.26*z),.034,.034,.034,'Orange',n=4,bands=2)
    crown.finish_crown(first_)


def pine(f, h, rng):
    """An Aleppo pine with an open, wind-blown crown."""
    lean = rng.uniform(-.12,.12)*h
    f.tube((0.,0.,-.05),(lean*.5,0.,.4*h),.035*h**.8,'Bark',.026*h**.8,n=6)
    f.tube((lean*.5,0.,.4*h),(lean,0.,.8*h),.026*h**.8,'Bark',.012*h**.8,n=5)
    crown = f.child(name='Pinus pinea • Φρούριο')
    first_ = len(crown.parts.faces)
    for i in range(5):
        a, z = 2.4*i+rng.random(), .54+.1*i
        s = h*(.29-.032*i)
        crown.spray(lean*z+.17*h*cos(a)*(1.-.17*i),.17*h*sin(a)*(1.-.17*i),h*z,s,s,.5*s,'Pine %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first_)


def cypress(f, h, rng):
    f.tube((0.,0.,-.03),(0.,0.,.2*h),.03*h**.7,'Bark',n=5)
    crown = f.child(name='Crown clusters • κυπαρίσσια')
    first_ = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5.
        r = .115*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Cypress %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first_)


def poplar(f, h, rng):
    """A slender poplar, as they stand along the Pineios."""
    f.tube((0.,0.,-.03),(0.,0.,.25*h),.026*h**.7,'Bark',n=5)
    crown = f.child(name='Crown clusters • λεύκες')
    first_ = len(crown.parts.faces)
    for i in range(4):
        t = (i+.5)/4.
        r = .15*h*(1.05-.62*abs(t-.35))
        crown.spray(rng.uniform(-.02,.02)*h,0.,h*(.2+.74*t),r,r,.17*h,'Park %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first_)


def shrub(f, r, rng, bloom=None):
    """A garden bush, in flower if bloom names a colour."""
    g = f.child(name='Terrace flowers • κήποι')
    family, tone = rng.choice((('Citrus',3),('Citrus',4),('Pine',4),('Olive',2)))
    g.spray(0.,0.,.55*r,r,r,.75*r,f'{family} {tone}',rng,n=5)
    if bloom is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(.72*r*cos(a),.72*r*sin(a),r*rng.uniform(.8,1.5),.27*r,.27*r,.25*r,f'Bloom {bloom}',rng,n=5,bands=2)


def pot(f, r, rng, tone='Terracotta'):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,tone,r,n=7)
    f.child(name='Terrace flowers • γλάστρες').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Citrus 3','Citrus 4','Olive 3','Bloom 0','Bloom 2','Citrus 2')),rng,n=6,bands=3)


def bushy(f, w, l, h, z, rng, bloom=.4, families=('Citrus','Citrus','Olive','Pine')):
    """A loose row of plants of uneven height, dotted with flowers."""
    n, family = max(3,round(w/.12)), rng.choice(families)
    tops = [h*rng.uniform(.62,1.2)*(.75 if i in (0,n) else 1.) for i in range(n+1)]
    push = [rng.uniform(-.18,.18)*l for _ in range(n+1)]
    def profile(i):
        x, t, o = w*(i/n-.5), tops[i], push[i]
        return [(x,-.5*l,z),(x,-.62*l+o*.4,z+.5*t),(x,-.2*l+o,z+t),(x,.28*l+o,z+.96*t),(x,.55*l,z+.4*t)]
    tone = rng.randint(2,4)
    for i in range(n):
        p, q = profile(i), profile(i+1)
        if rng.random() < .3:
            tone = min(4,max(2,tone+rng.choice((-1,1))))
        for j in range(4):
            f.face([p[j],q[j],q[j+1],p[j+1]],'%s %d'%(family,min(6,tone+(j == 2)+(j == 1)*rng.choice((0,1)))))
    for i,x in ((0,-.5*w),(n,.5*w)):
        f.face(profile(i)[::-1 if i == 0 else 1],f'{family} 2')
    if rng.random() < bloom*2.:
        tone = rng.randint(0,3)
        for _ in range(round(w/.13)):
            i, t = rng.randrange(n), rng.random()
            r = rng.uniform(.028,.045)
            f.lump(w*((i+t)/n-.5),rng.uniform(-.55,.2)*l,z+(tops[i]*(1.-t)+tops[i+1]*t)*rng.uniform(.75,1.05),r,r,r,f'Bloom {tone if rng.random() < .8 else rng.randint(0,3)}',rng,n=5,bands=2)


def planter(f, w, rng, l=.16, h=.15, tone='White paint', bloom=.4):
    """A long trough full of green."""
    f.box(0.,0.,h/2.,w,l,h,tone)
    bushy(f.child(name='Terrace flowers • ζαρντινιέρες'),w-.03,l,rng.uniform(.11,.19),h-.01,rng,bloom)


# --- People and street furniture -------------------------------------------------------------

shirts = ('White','White','Blue','Red','Yellow','Pale blue','Green','Pink','Lilac','Navy','Orange','Teal','Straw')
heads = ('Hair','Hair','Hair','Timber','Straw','White')


def person(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    legs, step = rng.choice(('Navy','Navy','Straw','Door brown','Zinc','Black')), rng.uniform(.02,.1)*h
    shirt = rng.choice(shirts)
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,'Skin',n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,shirt,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,'Skin',n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(heads),.045*h,n=6)


def sitter(f, rng, h=.33):
    """Someone who sits at the origin and looks along -d."""
    legs, shirt = rng.choice(('Navy','Navy','Straw','Door brown','Zinc','Black')), rng.choice(shirts)
    for s in (-1,1):
        f.tube((s*.06*h,0.,.05*h),(s*.075*h,-.26*h,.07*h),.055*h,legs,.045*h,n=4)
        f.tube((s*.075*h,-.26*h,.07*h),(s*.07*h,-.28*h,-.24*h),.045*h,legs,.035*h,n=4)
        f.tube((s*.11*h,0.,.36*h),(s*.09*h,-.17*h,.12*h),.03*h,'Skin',n=3)
    f.tube((0.,0.,0.),(0.,-.02*h,.42*h),.1*h,shirt,.12*h,n=6)
    f.lump(0.,-.03*h,.52*h,.065*h,.07*h,.085*h,'Skin',n=6,bands=2)
    f.tube((0.,-.015*h,.54*h),(0.,-.015*h,.62*h),.076*h,rng.choice(heads),.045*h,n=6)


def people(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2.*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            person(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def lantern_post(f, h=1., globes=2, power=None, tone='ffc27c'):
    """A street lamp with milk-glass globes. Only a few of them carry a light source."""
    turned(f,[(.085*h,0.),(.085*h,.05*h),(.05*h,.08*h),(.022*h,.24*h),(.016*h,.8*h)],'Iron',6)
    reach = .15*h if globes == 2 else 0.
    for s in ((-1,1) if globes == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*reach,0.,.82*h)],.012*h,'Iron',n=4)
        f.tube((s*reach,0.,.8*h),(s*reach,0.,.85*h),.02*h,'Iron',.045*h,n=6)
        f.lump(s*reach,0.,.92*h,.068*h,.068*h,.078*h,'Lamp glass',n=7)
    if power:
        f.light('Φανάρι',(0.,-.02,.8*h),power*h*h,.12*h,tone)


def bench(f, w=.55):
    f.box(0.,0.,.12,w,.17,.035,'Timber')
    f.box(0.,.09,.22,w,.025,.1,'Timber')
    for s in (-1,1):
        f.box(s*w*.38,0.,.055,.03,.15,.11,'Iron')


def chair(f, tone):
    """A chair that looks along -d."""
    f.box(0.,0.,.085,.09,.09,.018,tone)
    f.box(0.,.045,.15,.09,.014,.12,tone)
    for s in (-1,1):
        f.box(s*.036,0.,.04,.012,.08,.08,'Iron')


def cafe_table(f, rng, tone, seats=4, guests=.55):
    f.tube((0.,0.,0.),(0.,0.,.145),.012,'Iron',n=4)
    f.tube((0.,0.,.145),(0.,0.,.16),.1,rng.choice(('White','Marble','Straw')),n=8)
    if rng.random() < .7:
        f.tube((.03,.02,.16),(.03,.02,.2),.014,rng.choice(('Orange','White','Red')),n=5)
    a = rng.uniform(0.,90.)
    for i in range(seats):
        t = a+360.*i/seats
        c, s = cos(radians(t)), sin(radians(t))
        g = f.child(-.19*s,.19*c,0.,t)
        chair(g,tone)
        if rng.random() < guests:
            sitter(g.child(0.,.005,.095),rng,.31)


def parasol(f, r, cloth, h=.56):
    """A square canvas parasol of a cafe."""
    f.tube((0.,0.,0.),(0.,0.,h+.1),.012,'Timber',n=4)
    p = [(-r,-r),(r,-r),(r,r),(-r,r)]
    for (a,b),(c,e) in zip(p,p[1:]+p[:1]):
        f.face([(a,b,h),(c,e,h),(0.,0.,h+.16)],cloth)
        f.face([(a,b,h-.045),(c,e,h-.045),(c,e,h),(a,b,h)],cloth)


def awning(g, u, z, w, tones, out=.3, drop=.15, n=None):
    """A striped canvas awning, wound out over a shop or a balcony."""
    n = n or max(3,2*round(w/.26)+1)
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        g.face([(a,-out,z-drop),(b,-out,z-drop),(b,-.015,z),(a,-.015,z)],tones[i%2])
        g.face([(a,-out,z-drop-.055),(b,-out,z-drop-.055),(b,-out,z-drop),(a,-out,z-drop)],tones[i%2])


def festoon(f, a, b, sag=.16, every=.24):
    """Bulbs on a wire between two points."""
    n = max(2,round(sqrt(sum((q-p)**2 for p,q in zip(a,b)))/every))
    at = [tuple(p+(q-p)*i/n for p,q in zip(a,b)) for i in range(n+1)]
    at = [(x,d,z-4.*sag*(i/n)*(1.-i/n)) for i,(x,d,z) in enumerate(at)]
    f.line(at,.004,'Iron',n=3)
    for x,d,z in at[1:-1]:
        f.lump(x,d,z-.03,.022,.022,.028,'Lamp glass',n=5,bands=2)


def kiosk(f, rng):
    """A periptero: newspapers and drinks under a wide awning."""
    f.box(0.,0.,.4,.62,.5,.8,'Pale blue')
    f.box(0.,0.,.52,.66,.54,.3,'Shop light')
    f.box(0.,0.,.85,1.05,.92,.06,'White')
    f.box(0.,-.02,.93,.9,.05,.14,'Yellow')
    for turn in (0.,90.,180.,270.):
        awning(f.child(0.,0.,0.,turn).child(0.,-.44),0.,.84,1.,('Green','White'),.26,.1)
    for s in (-1,1):
        f.box(s*.5,-.32,.24,.2,.2,.48,'White')
        f.box(s*.5,-.425,.26,.15,.01,.36,'Red')
    for i in range(6):
        f.box(-.3+.12*i,-.33,.14,.1,.12,.26,rng.choice(shirts))


def bicycle(f, tone):
    """Larissa is flat, and full of bicycles. The front points towards +x."""
    for x in (-.1,.1):
        f.line([(x+.062*cos(pi*i/4.),0.,.065+.062*sin(pi*i/4.)) for i in range(9)],.007,'Rubber',n=3)
    f.line([(-.1,0.,.065),(-.045,0.,.15),(.075,0.,.16),(-.01,0.,.07),(-.1,0.,.065)],.008,tone,n=3)
    f.line([(-.01,0.,.07),(-.05,0.,.18)],.008,tone,n=3)
    f.line([(.1,0.,.065),(.07,0.,.2),(.045,0.,.205)],.008,'Steel',n=3)
    f.box(-.055,0.,.185,.06,.03,.014,'Black')


paints = ('f2f1ec','f2f1ec','dfe2e4','b9bfc4','c03a2e','2f62a0','31353c','e8b23b','8d9aa3','4f7f72')


def car(label, a, b, along, rng):
    """A parked car on the plan of the streets."""
    x, d = street_at(a,b)
    saloon(label,x,d,.0,.84,radians(grid+(90. if along else 0.)+rng.choice((0.,180.))),rng.choice(paints))


# --- Blocks of flats -------------------------------------------------------------------------

storey, shop = .6, .84
walls = ('Wall white','Wall white','Wall cream','Wall cream','Wall cream','Wall pearl','Wall sand','Wall peach','Wall butter','Wall sky','Wall mint')
cloths = (('Green','White'),('Orange','Straw'),('Blue','White'),('Wine','Straw'),('Teal','White'),('Yellow','White'),('Straw','White'),('Terracotta','Straw'))
floors_ = ('Clay floor','Clay floor','Cement floor','Cement floor','Pale floor','Grey felt')


class Look:
    """What the balconies, doors and awnings of one building have in common."""
    def __init__(self, rng, **given):
        self.wall = rng.choice(walls)
        self.accent = rng.choice((self.wall,'Wall white','White paint','Concrete','Wall sand','Wall peach','Wall sky','Wall butter'))
        self.trim = rng.choice(('White paint','White paint','Wall white','Concrete'))
        self.rail = rng.choice(('solid','solid','glass','lines','bars','mixed'))
        self.metal = rng.choice(('Iron','White','Steel','Door brown'))
        self.cloth = rng.choice(cloths)
        self.span = rng.choice(('full','full','pair','ends','middle'))
        self.sash = rng.choice(('White','White','White','Door brown','Steel'))
        self.shade, self.odd = rng.uniform(.2,.5), rng.randrange(3)
        for k,v in given.items():
            setattr(self,k,v)

    def spans(self, n):
        if n < 3 or self.span == 'full':
            return [(0,n)]
        if self.span == 'pair':
            return [(0,n//2),(n-n//2,n)]
        return [(0,1),(n-1,n)] if self.span == 'ends' else [(1,n-1)]


def glazing(g, u, z, w, h, sash, rng, lit=.5):
    """A glass door or a window. Every pane is a sheet of its own, sometimes behind a blind."""
    g.box(u,-.008,z+h/2.,w+.05,.03,h+.045,sash)
    glass, n = pane(rng,lit), 2 if w > .4 else 1
    for i in range(n):
        panel(g,u+w*((i+.5)/n-.5),-.026,z+h/2.,w/n-.03,h-.03,glass)
    if rng.random() < .4:
        q = h*rng.choice((.25,.35,.5,.75))
        panel(g,u,-.031,z+h-q/2.,w-.01,q,rng.choice(('Blind','Blind','White','Wall sand')))


def balcony(g, x0, x1, z, look, rng, deep=.46):
    m, w, e = (x0+x1)/2., x1-x0-.05, -deep+.018
    g.box(m,-deep/2.,z-.03,w,deep,.075,look.trim)
    solid = look.rail in ('solid','mixed')
    if solid:
        for u,q in ([(m,w)] if look.rail == 'solid' else [(m-.33*w,.34*w),(m+.33*w,.34*w)]):
            g.box(u,e,z+.1,q,.03,.19,look.accent)
        if look.rail == 'mixed':
            for k in range(3):
                g.box(m,e,z+.04+.06*k,.32*w,.012,.014,look.metal)
    elif look.rail == 'glass':
        n = max(1,round(w/.5))
        for i in range(n):
            panel(g,m+w*((i+.5)/n-.5),e,z+.115,w/n-.03,.19,'Rail glass')
    elif look.rail == 'lines':
        for k in range(4):
            g.box(m,e,z+.045+.05*k,w,.012,.015,look.metal)
    else:
        n = max(3,round(w/.095))
        for i in range(n+1):
            panel(g,m+(w-.02)*(i/n-.5),e,z+.115,.014,.22,look.metal)
    g.box(m,e,z+.235,w,.022,.02,look.metal)
    for s in (-1,1):
        x = m+s*(w/2.-.012)
        if solid:
            g.box(x,-deep/2.+.012,z+.1,.024,deep-.05,.19,look.accent)
        else:
            for h in (.045,.13):
                g.box(x,-deep/2.+.012,z+h,.012,deep-.05,.014,look.metal)
        g.box(x,-deep/2.+.012,z+.235,.018,deep-.05,.02,look.metal)
    if w > 2.4:                                            # a screen between two flats
        g.box(m,-deep/2.+.02,z+.25,.025,deep-.08,.5,look.trim)


def flats(g, w, floors, look, rng, see, foot=0., first_=1):
    """The storeys above the shops: glass doors behind balconies, with awnings, blinds and plants."""
    bays = max(2,round(w/1.16))
    step, green = w/bays, g.child(name='Terrace flowers • μπαλκόνια')
    for j in range(first_,floors+1):
        z = foot+shop+storey*(j-1)
        if not any(see(u*w,z+.5) for u in (-.42,0.,.42)):
            continue
        spans = look.spans(bays)
        held = [any(a <= i < b for a,b in spans) for i in range(bays)]
        if look.accent != look.wall:
            for a,b in spans:
                panel(g,(a+b)*step/2.-w/2.,-.003,z+.29,(b-a)*step-.05,.52,look.accent)
        for i in range(bays):
            u = (i+.5)*step-w/2.
            if held[i]:
                glazing(g,u,z+.02,step*(.74 if (i+look.odd)%3 else .54),.47,look.sash,rng)
                if rng.random() < .2:                      # the outdoor part of an air conditioner
                    q = u+step*.43*rng.choice((-1,1))
                    g.box(q,-.07,z+.41,.17,.11,.13,'White')
                    panel(g,q-.02,-.127,z+.41,.09,.09,'Zinc')
            else:
                glazing(g,u,z+.15,step*.52,.3,look.sash,rng)
                g.box(u,-.025,z+.13,step*.52+.1,.05,.03,look.trim)
                if rng.random() < .3:
                    awning(g,u,z+.5,step*.6,look.cloth,.24,.15)
        for a,b in spans:
            x0, x1 = a*step-w/2., b*step-w/2.
            balcony(g,x0,x1,z,look,rng)
            for i in range(a,b):
                if rng.random() < look.shade:
                    awning(g,(i+.5)*step-w/2.,z+storey-.075,step*.95,look.cloth if rng.random() < .85 else rng.choice(cloths),rng.choice((.4,.46,.5)),rng.choice((.16,.2,.26)),5)
            for _ in range(rng.choice((0,1,2,2,3))*(b-a)//2):
                r = rng.uniform(.06,.11)
                green.lump(rng.uniform(x0+.12,x1-.12),-.42,z+.25+.3*r,r,.07,r,rng.choice(('Citrus 2','Citrus 3','Citrus 4','Citrus 5','Olive 3','Bloom 0','Bloom 1','Bloom 2')),rng,n=6,bands=3)


def shopfronts(g, w, look, rng, foot=0.):
    n = max(1,round(w/1.3))
    step = w/n
    for i in range(n+1):
        g.box(-w/2.+step*i+(.07 if i == 0 else -.07 if i == n else 0.),-.03,foot+shop/2.-.04,.12,.08,shop-.08,look.trim)
    for i in range(n):
        u, k = (i+.5)*step-w/2., rng.random()
        panel(g,u,-.008,foot+.35,step-.18,.66,look.sash)
        glass = 'Shop light' if k < .62 else pane(rng,.6)
        q, s = step-.24, rng.choice((-1,1))
        panel(g,u-s*.16*q,-.014,foot+.34,.66*q-.02,.58,glass)
        panel(g,u+s*.34*q,-.014,foot+.31,.32*q-.02,.56,rng.choice((glass,'Glass','Door brown')))
        g.box(u,-.03,foot+.755,step-.14,.05,.11,rng.choice(('White','Red','Blue','Green','Yellow','Teal','Wine','Orange','Navy',look.trim)))
        if rng.random() < .6:
            awning(g,u,foot+.7,step*.94,rng.choice(cloths),.44,.15,7)
    g.box(0.,-.06,foot+shop-.03,w,.14,.06,look.trim)


def volume(f, x0, x1, d0, d1, z0, z1, wall, floor, rail=.16, edge=.07):
    """A block with a flat roof behind a parapet."""
    ring = [(x0,d0),(x1,d0),(x1,d1),(x0,d1)]
    inner = [(x0+edge,d0+edge),(x1-edge,d0+edge),(x1-edge,d1-edge),(x0+edge,d1-edge)]
    for a,b,c,e in zip(ring,ring[1:]+ring[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1+rail),(*a,z1+rail)],wall)
        f.face([(*a,z1+rail),(*b,z1+rail),(*e,z1+rail),(*c,z1+rail)],'White paint')
        f.face([(*e,z1),(*c,z1),(*c,z1+rail),(*e,z1+rail)],wall)
    f.face([(*p,z1) for p in inner],floor)


# What stands on the roofs.

def heater(f, rng):
    """A solar water heater. Every Greek roof has some, turned to the south."""
    south = xyz(sin(radians(10.)),-cos(radians(10.)),0.)
    x, d = south.dot(f.x), south.dot(f.d)
    g, w = f.child(turn=degrees(atan2(x,-d))+rng.uniform(-6.,6.)), rng.uniform(.36,.46)
    g.face([(-w/2.,-.27,.07),(w/2.,-.27,.07),(w/2.,.13,.37),(-w/2.,.13,.37)],'Collector')
    g.beam((-w/2.,-.27,.065),(w/2.,-.27,.065),.02,.03,'Steel')
    g.beam((-w/2.,.13,.375),(w/2.,.13,.375),.02,.03,'Steel')
    g.face([(-w/2.,.13,.36),(w/2.,.13,.36),(w/2.,.13,0.),(-w/2.,.13,0.)][::-1],'Steel')
    g.tube((-w*.58,.16,.41),(w*.58,.16,.41),.08,'Tank',n=8)


def washing(f, w, rng):
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Iron',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Iron',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],rng.choice(('White','White','White','Red','Pale blue','Yellow','Pink','Teal','Blue','Lilac')))


def pergola(f, w, l, rng):
    """Laths or a vine over a table and chairs."""
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'White')
        f.box(x,0.,.49,.04,l+.08,.04,'White')
    n = round(l/.13)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.525,w+.12,.045,.018,'White')
    cafe_table(f,rng,rng.choice(('White','Straw')),3,.3)
    festoon(f,(-w*.5,-l*.5-.03,.5),(w*.5,-l*.5-.03,.5),.05,.19)
    if rng.random() < .7:
        g = f.child(name='Bougainvillea • μπουκαμβίλιες')
        shades = [f'Bloom {i}' for i in range(3)] if rng.random() < .5 else [f'Citrus {i}' for i in range(2,6)]
        for i in range(5):
            g.spray(-w*.5+rng.uniform(-.02,.3),l*rng.uniform(-.5,.5),rng.uniform(.4,.62),.17,.17,.13,rng.choice(shades),rng,n=5,shades=shades)


def aerial(f, rng):
    h = rng.uniform(.5,.7)
    f.tube((0.,0.,0.),(0.,0.,h),.009,'Zinc',n=3)
    for z,w in ((-.02,.13),(-.07,.18),(-.12,.24)):
        f.box(0.,0.,h+z,w,.009,.009,'Zinc')


def dish(f, rng):
    f.tube((0.,0.,0.),(0.,0.,.13),.01,'Zinc',n=3)
    f.tube((0.,0.,.15),(.035,-.05,.18),.09,'White',.085,n=8)


def cooler(f, rng):
    f.box(0.,0.,.1,.22,.12,.17,'White')
    panel(f,-.02,-.062,.1,.12,.12,'Zinc')


def lounger(f, rng):
    f.box(0.,0.,.06,.15,.34,.03,rng.choice(('White','Straw','Pale blue')))
    f.face([(-.075,.1,.07),(.075,.1,.07),(.075,.24,.19),(-.075,.24,.19)],rng.choice(('White','Straw','Pale blue')))


def small_tree(f, rng):
    f.box(0.,0.,.09,.24,.24,.18,rng.choice(('White paint','Terracotta','Concrete')))
    f.tube((0.,0.,.16),(0.,0.,.36),.016,'Bark',n=4)
    g = f.child(name='Olive crowns • ταράτσες')
    first_ = len(g.parts.faces)
    for i in range(2):
        g.spray(.05*(2*i-1),.02,.5+.07*i,.16,.16,.15,'%s %d'%(rng.choice(('Olive','Citrus')),rng.randint(2,4)),rng,n=5)
    g.finish_crown(first_)


def roofscape(f, x0, x1, d0, d1, z, look, rng, garden=False, head=True):
    """Stair heads, solar heaters, washing, aerials, pergolas and pots between the parapets."""
    taken, area = [], (x1-x0)*(d1-d0)
    def spot(w, l, back=None):
        """A free place for something w wide and l deep, at the back if asked."""
        if x1-x0 < w+.24 or d1-d0 < l+.24:
            return None
        for _ in range(26):
            x = rng.uniform(x0+.12+w/2.,x1-.12-w/2.)
            d = rng.uniform(d0+.12+l/2.,d1-.12-l/2.) if back is None else d1-.12-l/2.-back
            if all(abs(x-a) > (w+p)/2.+.05 or abs(d-b) > (l+q)/2.+.05 for a,b,p,q in taken):
                taken.append((x,d,w,l))
                return f.child(x,d,z)
    if head and area > 7.:
        w, l = rng.uniform(1.1,1.7), rng.uniform(1.,1.4)
        g = spot(w,l,rng.uniform(0.,.5))
        if g:
            h = rng.uniform(.5,.58)
            volume(g,-w/2.,w/2.,-l/2.,l/2.,0.,h,rng.choice((look.wall,'Wall white')),'Cement floor',.05,.05)
            glazing(g.child(0.,-l/2.),.24*w,.02,.2,.4,'Door brown',rng)
            if w > 1.3:
                glazing(g.child(0.,-l/2.),-.2*w,.18,.34,.22,look.sash,rng,.7)
            for x,draw in ((-.24*w,rng.choice((heater,aerial,dish))),(.26*w,aerial)):
                draw(g.child(x,.05,h),rng)
    if garden:
        w = min(1.9,x1-x0-.5)
        g = spot(w,1.35)
        if g:                                              # a wooden deck with a pergola or a parasol
            slab(g,0.,0.,.02,w,1.35,'Timber')
            if rng.random() < .6:
                pergola(g.child(-w/2.+.55,.05,.02),.86,.8,rng)
            else:
                cafe_table(g.child(-w/2.+.5,.05,.02),rng,'White',4,.5)
                parasol(g.child(-w/2.+.5,.05,.02),.38,rng.choice(('White','Straw','Terracotta','Teal')),.52)
            for i in range(2 if w > 1.6 else 1):
                lounger(g.child(w/2.-.2-.28*i,-.1,.02,rng.uniform(-8.,8.)),rng)
            planter(g.child(0.,.58,.02),w-.1,rng)
        for _ in range(3):
            g = spot(.28,.28)
            if g:
                small_tree(g,rng)
        for s in (-1,1):
            planter(f.child((x0+x1)/2.+s*(x1-x0)*.24,d0+.13,z),(x1-x0)*.4,rng,h=.17)
    row = rng.choice((2,2,3,4)) if area > 9. else rng.choice((1,2))
    for _ in range(row):
        g = spot(.52,.5)
        if g:
            heater(g,rng)
    for chance,w,l,draw in ((.45*(area > 8.),1.15,.2,lambda g: washing(g,1.05,rng)), (.3*(area > 9.)*(not garden),1.,.9,lambda g: pergola(g,.84,.74,rng)),
                            (.7,.26,.1,lambda g: aerial(g,rng)), (.4,.26,.1,lambda g: aerial(g,rng)), (.5,.2,.2,lambda g: dish(g,rng)), (.6,.26,.18,lambda g: cooler(g,rng)), (.4,.26,.18,lambda g: cooler(g,rng))):
        if rng.random() < chance:
            g = spot(w,l)
            if g:
                draw(g)
    for _ in range(rng.choice((0,1,2,3))):
        g = spot(.16,.16)
        if g:
            pot(g,.065,rng)


class Block:
    """A building on the plan of the streets, from a0 to a1 and from b0 to b1, with shops below its flats.

    street  whether its left side stands on a street. back sets the top storey back from the front.
    """
    def __init__(self, a0, a1, b0, b1, floors, seed, street=False, back=0., garden=False, **given):
        self.a, self.b, self.floors, self.seed, self.street, self.garden = (a0,a1), (b0,b1), floors, seed, street, garden
        self.x, self.d = street_at((a0+a1)/2.,(b0+b1)/2.)
        self.w, self.l, self.back, self.given = a1-a0, b1-b0, back if floors > 1 else 0., given
        self.high = shop+storey*floors
        w, l = self.w, self.l
        self.parts = [(-w/2.,w/2.,-l/2.,l/2.,0.,self.high)] if not self.back else [
            (-w/2.,w/2.,-l/2.,l/2.,0.,self.high-storey),(-w/2.+.12,w/2.-.12,-l/2.+self.back,l/2.-.1,self.high-storey,self.high)]
        for x0,x1,d0,d1,_,h in self.parts:
            raise_map([street_at((a0+a1)/2.+x,(b0+b1)/2.+d) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1))],h+.16)

    def draw(self):
        rng = Random(self.seed)
        look = Look(rng,**self.given)
        f = Frame('Πολυκατοικίες',self.x,self.d,0.,grid)
        floor = rng.choice(floors_)
        for k,(x0,x1,d0,d1,z0,z1) in enumerate(self.parts):
            last = k == len(self.parts)-1
            volume(f,x0,x1,d0,d1,z0-.12*(k == 0),z1,look.wall if k == 0 else rng.choice((look.wall,'Wall white',look.accent)),floor)
            first_, top_ = (1,round((z1-shop)/storey)) if k == 0 else (self.floors,self.floors)
            for side,(gx,gd,turn,w) in enumerate((((x0+x1)/2.,d0,0.,x1-x0),(x0,(d0+d1)/2.,270.,d1-d0))):
                g = f.child(gx,gd,0.,turn)
                def see(u, z, g=g):
                    return seen(*local(g,u,-.3),z)
                if side and not self.street:
                    self.flank(g,w,first_,top_,look,rng,see)
                    continue
                if k:                                      # the set-back flat behind its terrace
                    if see(0.,z1-.05):
                        n = max(1,round(w/1.3))
                        for i in range(n):
                            glazing(g,w*((i+.5)/n-.5),z0+.02,.74*w/n,.46,look.sash,rng,.6)
                        awning(g,0.,z1-.04,w*.9,look.cloth,min(.55,self.back*.7),.17)
                else:
                    flats(g,w,top_,look,rng,see,0.,first_)
                    if see(-.4*w,shop) or see(.4*w,shop) or see(0.,shop):
                        shopfronts(g,w,look,rng)
        x0,x1,d0,d1,_,z = self.parts[-1]
        if any(seen(*local(f,x,d1),z+.6,.5) for x in (x0,0.,x1)):
            roofscape(f,x0+.07,x1-.07,d0+.07,d1-.07,z,look,rng,self.garden)
            if self.back:
                x0,x1,d0,d1,_,z = self.parts[0]
                n = f.child(0.,d0+self.back/2.,z)
                planter(n.child(0.,-self.back/2.+.16),self.w-.4,rng,h=.17,bloom=.6)
                for s in (-1,1):
                    if rng.random() < .75:
                        cafe_table(n.child(s*self.w*rng.uniform(.18,.34),.06),rng,rng.choice(('White','Straw')),3,.35)

    def flank(self, g, w, first_, last, look, rng, see):
        """A side wall above a lower neighbour or a yard: a few windows and what hangs beside them."""
        n = max(1,round(w/1.7))
        for j in range(first_,last+1):
            z = shop+storey*(j-1)
            for i in range(n):
                u = w*((i+.5)/n-.5)+.12
                if see(u,z+.3) and rng.random() < .85:
                    glazing(g,u,z+.17,.3,.28,look.sash,rng)
                    if rng.random() < .3:
                        g.box(u+.34,-.07,z+.24,.17,.11,.13,'White')


# --- The streets -----------------------------------------------------------------------------

rows = ((-51.8,-48.2),(-47.2,-43.6),(-40.8,-37.2),(-36.2,-32.6),(-29.8,-26.2),(-25.2,-21.6),(-18.8,-15.2),(-14.2,-10.6),       # up to the square
        (-8.6,-5.),(-4.,-.4),(1.8,5.4),(6.4,10.),(12.2,15.8),(16.8,20.4),(22.6,26.2),(27.2,30.8),(33.,36.6))
crossings = ((-43.6,-40.8),(-32.6,-29.8),(-21.6,-18.8),(-10.6,-8.6),(-.4,1.8),(10.,12.2),(20.4,22.6),(30.8,33.))
avenues = ((-16.6,-14.6),(15.4,17.4))
blocks = []


def open_views():
    """Places that no house may hide: the theatres, the square, the main street and the river."""
    out = [(-1.6+.6*i,-10.7,.05) for i in range(19)]+[(-9.+.6*i,-9.6,.1) for i in range(8)]
    out += [(*street_at(a,b),.05) for a in (.15,1.5) for b in range(-49,-5)]
    out += [(*street_at(a,b),.05) for a in (-6.5,-4.5,-2.5,-.5,1.5) for b in (-7.5,-5.,-2.5,0.,2.5)]
    out += [(x,14.2,-.6) for x in range(8,24)]+[(-10.,17.3,-.6),(-12.,18.3,-.6),(-14.,19.4,-.6),(-17.,22.,-.6),(-20.,25.6,-.6)]
    return [p for p in out if abs(lens.see(*p)[0]) < 23.4]


def ceiling(loop, views):
    """How tall a house on this plot may be."""
    best = 9.
    for x,d,z in views:
        u, v, rise = sight(x,d,z)
        for k in range(1,150):
            s = .3*k
            if inside(loop,x+u*s,d+v*s):
                best = min(best,z+rise*s)
                break
    return best


def allowed(loop):
    """The hill, the squares and the banks of the river stay free."""
    xs = [a[0]+(b[0]-a[0])*t for a,b in zip(loop,loop[1:]+loop[:1]) for t in (0.,.5)]
    ds = [a[1]+(b[1]-a[1])*t for a,b in zip(loop,loop[1:]+loop[:1]) for t in (0.,.5)]
    for x,d in zip(xs,ds):
        if d > (3.4 if x > 0. else 15.5) or terrain(x,d) > .03 or terrain(x,d) < -.05 or x > 9. and -11.4 < d < 5. and x < 15.9+.05*d:
            return False
        if -13.2 < x < 12.4 and d > -11.4 or -10. < x < 9.7 and d > -17.2:
            return False
    return True


def plan_town():
    """Every plot along the streets gets a house, as tall as the views allow."""
    rng, views, turn_ = Random(2917), open_views(), cos(radians(grid))
    for k,(b0,b1) in enumerate(rows):
        spans = [(-34.6,-16.6),(-14.6,-2.),(2.,15.4),(17.4,35.)]
        if k > 7:
            spans[1] = -14.6,-9.7 if k < 10 else (-12.4+.242*b1)/turn_
            spans[2:] = [(3.4,15.4),(17.4,35.)] if k == 8 else [(13.9,22.4),(22.5,35.)] if k == 9 else [((19.6+.242*b1)/turn_,35.+.25*b1)]
        for a0,a1 in spans:
            n = max(1,round((a1-a0)/4.1))
            q = [a0+(a1-a0)*(i+(rng.uniform(-.13,.13) if 0 < i < n else 0.))/n for i in range(n+1)]
            for i in range(n):
                p0, p1, seed = q[i]+.015*(i > 0), q[i+1]-.015*(i < n-1), rng.randrange(10**6)
                loop = [street_at(a,b) for a,b in ((p0,b0),(p1,b0),(p1,b1),(p0,b1))]
                wish = rng.choice((2,3,4,5,5) if k%2 == 0 else (1,2,3,4,4)) if k < 6 else rng.choice((2,3,4)) if k < 9 else rng.choice((1,2,2,3))
                if not allowed(loop) or not any(abs(lens.see(x,d,2.)[0]) < 27.5 and lens.see(x,d,3.4)[1] < 1.08 for x,d in loop):
                    continue
                floors = min(wish,int((ceiling(loop,views)-.2-shop)/storey))
                if floors < 1:
                    continue
                taken_plots.append(loop)
                x = lens.see(*loop[0],1.)[0]
                blocks.append(Block(p0,p1,b0,b1,floors,seed,street=i == 0 and a0 in (2.,3.4,17.4),
                                    back=rng.choice((0.,0.,0.,.8,1.)),garden=rng.random() < (.36 if abs(x) < 11. else .2)))


def road_bed():
    """The level ground of the town as one sheet, paved or tarred by the plan of the streets."""
    f = Frame('Road bed')
    def tone(a, b):
        x, d = street_at(a,b)
        square_ = -8.9 < a < 14. and b > -10.6
        if any(p+.28 < a < q-.28 for p,q in avenues) and (b < -10.6 or a < 0.):
            return 'Asphalt'
        if any(p+.28 < b < q-.28 for p,q in crossings) and abs(a) > 2.4 and not (square_ and b > -10.) and not (b > -10. and a > 0. and a < 18.):
            return 'Asphalt'
        if abs(a) < 2. and b < -10.6:
            return 'Paving rose' if .1 < abs(a+.45) < .3 or 1.72 < abs(a) else 'Paving' if -1.7 < a < .4 else 'Paving pale'
        return 'Paving' if square_ else 'Paving grey'
    cuts_a = {-46.,46.,-2.,2.,-2.4,2.4,-1.72,1.72,-.75,-.55,-.35,-.15,.4,-8.9,14.,18.}|{q+s for p in avenues for q,s in ((p[0],0.),(p[0],.28),(p[1],-.28),(p[1],0.))}
    cuts_b = {-58.,44.,-10.}|{q+s for p in crossings for q,s in ((p[0],0.),(p[0],.28),(p[1],-.28),(p[1],0.))}
    def lines(cuts, by):
        cuts, out = sorted(cuts), []
        for p,q in zip(cuts,cuts[1:]):
            out += steps(p,q,by)[:-1] if q-p > by else [p]
        return out+[cuts[-1]]
    xs, ys = lines(cuts_a,4.), lines(cuts_b,4.)
    for a0,a1 in zip(xs,xs[1:]):
        for b0,b1 in zip(ys,ys[1:]):
            loop = [street_at(a,b) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
            if min(d for _,d in loop) > 9.35 or min(x for x,_ in loop) > 37. or max(x for x,_ in loop) < -37.:
                continue
            if all(-9. < x < 9. and -7. < d < 7. for x,d in loop):    # inside the hill
                continue
            back = cut(cut(cut(loop,0.,-1.,-4.6),0.,1.,9.35),1.,0.,8.8)
            for part in (cut(loop,0.,1.,4.6),back):        # the lawns by the river begin sooner on the right
                if len(part) > 2:
                    f.face([(*p,0.) for p in part],tone((a0+a1)/2.,(b0+b1)/2.))


def main_street():
    """The pedestrian street with its cafes, orange trees and lamps."""
    rng = Random(1881)
    f, g = Frame('Πεζόδρομος',*corner,0.,grid), Frame('Πεζόδρομος • φανάρια',*corner,0.,grid)
    clear_ = lambda b,m=.35: all(not p+.4-m < b < q-.4+m for p,q in crossings[:3])
    b, i, row = -48.6, 0, -.55
    while b < -11.4:
        if clear_(b) and lens.see(*street_at(row,b),1.)[1] < 1.05:
            kind = i%3
            if kind == 2:
                lantern_post(g.child(row,b),1.15,2,8.5)
            else:
                turned(f.child(row,b),[(.3,0.),(.3,.12),(.23,.12)],'Stage stone',12,lid=False)
                disc(f.child(row,b),0.,.24,.1,'Earth',12)
                orange_tree(f.child(row,b,.08),rng.uniform(1.,1.2),rng)
                if kind == 0:
                    bench(f.child(row+.4,b+.75,0.,90.))
        b += 1.32
        i += 1
    # Terraces in front of the shops on the right.
    tones = (('White','White'),('Straw','Timber'),('Terracotta','Straw'),('Teal','White'),('White','Teal'),('Wine','Straw'),('Yellow','White'),('White','Wine'))
    k = 0
    for b0,b1 in rows[:8]:
        cloth, seat = tones[k%len(tones)]
        k += 1
        n = 4
        for i in range(n):
            b = b0+.45+(b1-b0-.9)*i/(n-1)
            if lens.see(*street_at(1.2,b),.5)[1] > 1.06:
                continue
            for a in (1.02,1.62):
                p = f.child(a+rng.uniform(-.03,.03),b+rng.uniform(-.04,.04),0.,rng.uniform(-4.,4.))
                cafe_table(p,rng,seat,4 if a < 1.3 else 3,.62)
            if i%2 == 0 or rng.random() < .7:
                parasol(f.child(1.05,b),.35,cloth if i%2 == 0 else 'White',.62)
        for b in (b0+.15,b1-.15):
            planter(f.child(1.2,b),.9,rng)
        if lens.see(*street_at(1.2,b0),.5)[1] < 1.05:
            g.light('Καφετέριες',(1.25,(b0+b1)/2.,.55),5.,.3,'ffbe78')
    for k,b in enumerate((-46.2,-43.8,-40.6,-38.6,-35.4,-33.2,-28.6,-26.6,-24.4,-22.4,-17.8,-15.6,-13.2,-11.2)):
        festoon(f,(row+(.0 if k%2 else -.1),b,1.02),(1.96,b+rng.uniform(-.3,.3),1.12),.15)
    spots = []
    while len(spots) < 46:
        a, b = rng.choice((rng.uniform(-1.8,-.9),rng.uniform(-.1,.6),rng.uniform(-.1,.6))), rng.uniform(-47.,-9.)
        spots.append((*street_at(a,b),0.,rng.choice((1,1,2,2,2,3))))
    people('Πεζόδρομος • κόσμος',spots,rng)
    for a,b,t in ((-1.75,-27.,96.),(-1.72,-27.35,84.),(-1.75,-32.4,92.),(-1.73,-20.6,88.),(-1.76,-20.9,93.),(-1.72,-21.2,87.)):
        bicycle(f.child(a,b,0.,t-90.),rng.choice(('Red','Blue','Teal','Yellow','White','Black')))


def cross_streets():
    """Orange trees, parked cars and passers-by where the camera looks into the streets between the houses."""
    rng, spots = Random(404), []
    f, lit, n = Frame('Δέντρα των δρόμων',*corner,0.,grid), Frame('Δρόμοι • φανάρια',*corner,0.,grid), 0
    for k,(b0,b1) in enumerate(crossings[:4]):
        a = -30. if k < 3 else 3.
        while a < 30.:
            a += 1.75
            if -2.6 < a < 2.8 or any(p-.4 < a < q+.4 for p,q in avenues):
                continue
            x, d = street_at(a,b1-.42)
            if seen(x,d,1.,.1):
                n += 1
                if n%5 == 3:
                    lantern_post(lit.child(a,b1-.42),1.1,1,8. if n%10 == 3 and abs(lens.see(x,d,1.)[0]) < 13. else None)
                else:
                    orange_tree(f.child(a,b1-.42),rng.uniform(.95,1.15),rng)
            x, d = street_at(a+.8,b0+.62)
            if seen(x,d,.35,.1) and rng.random() < .7:
                car('Αυτοκίνητο',a+.8,b0+.62,0,rng)
            x, d = street_at(a+.4,b1-.75)
            if seen(x,d,.3,.05) and rng.random() < .6:
                spots.append((x,d,0.,rng.choice((1,2,2))))
    people('Δρόμοι • κόσμος',spots,rng)


def traffic():
    rng = Random(55)
    for a,b,along in ((-16.1,-34.,1),(-15.1,-28.,1),(-16.1,-24.,1),(-15.1,-16.,1),(-16.1,-13.,1),(-15.1,-6.4,1),(-16.1,-1.,1),(-15.1,5.,1),(-16.1,9.,1),(-15.1,16.,1),(16.9,-35.5,1),(15.9,-27.4,1),(16.9,-24.,1),(15.9,-17.,1),(16.9,-13.4,1)):
        x, d = street_at(a,b)
        if abs(lens.see(x,d,.3)[0]) < 23.4 and seen(x,d,.35,.2):
            car('Αυτοκίνητο',a,b,along,rng)
    g, k = Frame('Φανάρια των δρόμων',*corner,0.,grid), 0
    for a,b in ((-14.4,-31.),(-14.4,-20.),(-14.4,-9.4),(-14.4,.8),(-14.4,11.),(15.2,-31.),(15.2,-20.),(15.2,-9.4),(21.2,-9.4),(27.,-9.4)):
        x, d = street_at(a,b)
        if abs(lens.see(x,d,.5)[0]) < 23. and seen(x,d,1.,.1):
            lantern_post(g.child(a,b),1.15,1,9.)
            k += 1


# --- The square and the ground before the theatres -------------------------------------------

def fountain(x, d, r):
    f = Frame('Σιντριβάνι',x,d,.0)
    turned(f,[(r,0.),(r,.17),(r+.05,.18),(r+.05,.23),(r-.09,.23),(r-.09,.12)],'Marble',28,lid=False)
    turned(f,[(r-.08,.15),(0.,.15)],'Pool',28,lid=False)
    turned(f,[(.2,.1),(.13,.2),(.1,.46),(.42*r,.58),(.45*r,.64)],'Marble',18,lid=False)
    turned(f,[(.44*r,.625),(0.,.625)],'Pool',18,lid=False)
    turned(f,[(.08,.6),(.055,.86),(.18*r,.95),(.2*r,.99),(0.,.98)],'Marble',12)
    for n,rows_ in ((18,((.43,.64),(.5,.6),(.56,.42),(.6,.16))),(8,((.14,.99),(.22,.96),(.3,.64)))):
        for i in range(n):
            c, s = cos(2.*pi*i/n), sin(2.*pi*i/n)
            f.line([(q*r*c,q*r*s,z) for q,z in rows_],.014,'Spray',n=3)
    f.lump(0.,0.,1.04,.05,.05,.09,'Spray',n=6)
    f.light('Σιντριβάνι • φως',(0.,-r*.72,.3),4.,.15,'cfe6ff',(0.,0.,.7))


def square():
    """Plane trees around a round fountain, cafes on its right and the stairs to the hill beyond."""
    rng = Random(27)
    x0, d0 = street_at(-2.6,-4.4)
    ring = Frame('Πλατεία • δάπεδο',x0,d0,0.,grid)
    for r0,r1,mat in ((1.72,1.92,'Paving rose'),(2.7,2.95,'Paving rose')):
        disc(ring,r0,r1,.012,mat,48)
    for i in range(8):
        a = pi/8.+i*pi/4.
        disc(ring,1.92,2.7,.012,'Marble',2,a-.05,a+.05)
    fountain(x0,d0,1.35)
    f = Frame('Πλατεία',*corner,0.,grid)
    beds = [raised_bed(f,points,rng,14) for points in ([(-8.6,-9.7),(-6.5,-9.7),(-5.8,-7.7),(-6.3,-5.5),(-8.6,-5.5)], [(-8.6,-3.4),(-6.3,-3.4),(-5.8,-1.4),(-6.5,.8),(-8.6,.8)], [(-5.2,1.),(-.9,1.),(-.5,2.4),(-1.6,3.3),(-5.2,3.4)])]
    for a,b,h in ((-7.8,-8.4,2.),(-7.2,-6.4,1.75),(-7.8,-2.3,2.1),(-7.3,-.3,1.8),(-4.3,2.2,1.95),(-2.,2.3,1.75)):
        plane_tree(f.child(a,b,.09),h,rng)
    for a,b,h in ((-4.2,-9.3,1.6),(3.1,.4,1.6)):
        turned(f.child(a,b),[(.42,0.),(.42,.13),(.34,.13)],'Stage stone',14,lid=False)
        disc(f.child(a,b),0.,.35,.11,'Earth',14)
        plane_tree(f.child(a,b,.08),h,rng)
    for a,b in ((.9,-1.),(1.,-6.9),(-4.9,-6.9),(-5.1,-1.6)):
        orange_tree(f.child(a,b),1.05,rng)
    for i in range(6):
        t = 30.+60.*i
        bench(f.child(-2.6+2.32*sin(radians(t)),-4.4-2.32*cos(radians(t)),0.,t+180.))
    for i,(a,b) in enumerate(((-5.6,-9.9),(-6.2,-4.4),(.2,1.3),(1.7,-9.2),(1.9,-4.2))):
        lantern_post(Frame('Πλατεία • φανάρια',*corner,0.,grid).child(a,b),1.2,2,13.)
    kiosk(f.child(2.6,-2.6,0.,-6.),rng)
    for i in range(3):
        for j in range(2):
            p = f.child(2.35+.72*j,-9.4+1.25*i,0.,rng.uniform(-5.,5.))
            cafe_table(p,rng,'White',4,.6)
            if (i+j)%2 == 0:
                parasol(p,.42,'Straw' if j else 'White',.6)
    for i in range(7):
        bicycle(f.child(-6.1+.2*i,.35,0.,90.+rng.uniform(-6.,6.)),rng.choice(('Red','Blue','Teal','Yellow','White','Black','Green')))
    spots = []
    while len(spots) < 34:
        a, b = rng.uniform(-8.3,1.9), rng.uniform(-9.9,4.4)
        x, d = street_at(a,b)
        if hypot(a+2.6,b+4.4) > 1.65 and terrain(x,d) < .02 and d < -11.4 and not any(inside(bed,a,b,-.2) for bed in beds):
            spots.append((x,d,0.,rng.choice((1,1,2,2,3,4))))
    people('Πλατεία • κόσμος',spots,rng)


def hedge(f, x0, d0, x1, d1, h, rng, w=.17):
    """A clipped hedge between two points."""
    n = max(1,round(hypot(x1-x0,d1-d0)/.4))
    g = f.child((x0+x1)/2.,(d0+d1)/2.,0.,degrees(atan2(d1-d0,x1-x0)),name='Clipped hedges')
    l, tops, tone = hypot(x1-x0,d1-d0), [h*rng.uniform(.95,1.06) for _ in range(n+1)], 2
    for i in range(n):
        a, b, t, u = l*(i/n-.5), l*((i+1)/n-.5), tops[i], tops[i+1]
        if rng.random() < .2:
            tone = rng.randint(1,3)
        g.face([(a,-w/2.,0.),(b,-w/2.,0.),(b,-w/2.,u-.03),(a,-w/2.,t-.03)],f'Citrus {tone}')
        g.face([(a,-w/2.,t-.03),(b,-w/2.,u-.03),(b,-w/2.+.03,u),(a,-w/2.+.03,t)],f'Citrus {tone+1}')
        g.face([(a,-w/2.+.03,t),(b,-w/2.+.03,u),(b,w/2.,u),(a,w/2.,t)],f'Citrus {tone+1}')
        g.face([(b,w/2.,0.),(a,w/2.,0.),(a,w/2.,t),(b,w/2.,u)],f'Citrus {tone}')
    for a,t in ((-l/2.,tops[0]),(l/2.,tops[-1])):
        g.face([(a,-w/2.,0.),(a,w/2.,0.),(a,w/2.,t),(a,-w/2.,t)],'Citrus 2')


def soft(points, rounds=2):
    """Round the corners of a bed."""
    for _ in range(rounds):
        points = [tuple(.75*a+.25*b if k == 0 else .25*a+.75*b for a,b in zip(p,q)) for p,q in zip(points,points[1:]+points[:1]) for k in (0,1)]
    return points


def inset(loop, t):
    out = loop
    for u,v,c in sides(loop):
        out = cut(out,-u,-v,-c-t) if out else out
    return out


def raised_bed(f, points, rng, bushes, h=.1):
    """Lawn inside a marble kerb, with shrubs along the edge."""
    rim = soft(points)
    core, line = inset(rim,.09), inset(rim,.3)
    for a,b in zip(rim,rim[1:]+rim[:1]):
        f.face([(*a,0.),(*b,0.),(*b,h),(*a,h)],'Marble')
    f.face([(*p,h) for p in rim],'Marble')
    f.face([(*p,h+.012) for p in core],'River grass')
    n = len(line)
    for i in range(bushes):
        t = (i+rng.uniform(.2,.8))*n/bushes
        a, b = line[int(t)%n], line[(int(t)+1)%n]
        k = t-int(t)
        shrub(f.child(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,h),rng.uniform(.12,.19),rng,rng.choice((0,1,2,3,None,None)))
    return rim


def forecourt():
    """The walk in front of the ancient theatres, with a low wall along the lawns."""
    rng = Random(33)
    f = Frame('Τείχος του κήπου')
    for x0,x1 in ((-11.,-4.42),(-2.68,-1.62)):
        n = round((x1-x0)/.55)
        for i in range(n):
            f.box(x0+(x1-x0)*(i+.5)/n,-10.68,.13,(x1-x0)/n-.012,.2,.34,rng.choice(('Wall stone','Wall stone','Stage stone')))
        f.box((x0+x1)/2.,-10.68,.32,x1-x0+.04,.26,.05,'Seat worn')
    g = Frame('Περίπατος του θεάτρου')
    for x0,x1 in ((-1.4,2.3),(4.9,9.3)):
        hedge(g,x0,-11.05,x1,-11.05,.2,rng)
    for x,d in ((-1.2,-12.6),(1.4,-13.),(6.4,-12.9),(9.1,-12.2)):
        bench(g.child(x,d,0.,180.))
    for x,d,h in ((10.9,-12.4,1.7),(10.4,-15.4,1.5)):
        plane_tree(g.child(x,d),h,rng,7)
    for x,d in ((3.6,-13.6),(8.,-14.2),(-.2,-14.6)):
        lantern_post(Frame('Περίπατος • φανάρια').child(x,d),1.05,1,7.)
    # A board with a plan of the excavation, and a party around their guide.
    for x in (2.55,4.65):
        for s in (-.2,.2):
            g.tube((x+s,-11.5,0.),(x+s,-11.5,.3),.012,'Iron',n=4)
        g.face([(x-.26,-11.58,.22),(x+.26,-11.58,.22),(x+.26,-11.45,.36),(x-.26,-11.45,.36)],'White')
        g.face([(x-.22,-11.586,.236),(x+.02,-11.586,.236),(x+.02,-11.466,.352),(x-.22,-11.466,.352)],'Straw')
    spots = [(3.4,-12.3,0.,4),(3.9,-12.5,0.,3),(3.1,-11.9,0.,3)]
    while len(spots) < 22:
        x, d = rng.uniform(-1.6,10.), rng.uniform(-16.6,-11.5)
        spots.append((x,d,0.,rng.choice((1,1,2,2,3))))
    people('Περίπατος • κόσμος',spots,rng)


# --- On the hill -----------------------------------------------------------------------------

def court():
    """Marble paving around the church, with a low wall towards the slope."""
    c, s = cos(radians(church_turn)), sin(radians(church_turn))
    f = Frame('Αυλή του Αγίου Αχιλλίου',church_x,church_d,top,church_turn)
    p0, p1, q0, q1 = -6.2, 7.2, -4.1, 3.4
    n, m = 14, 8
    for i in range(n):
        for j in range(m):
            a, b, u, v = p0+(p1-p0)*i/n, p0+(p1-p0)*(i+1)/n, q0+(q1-q0)*j/m, q0+(q1-q0)*(j+1)/m
            f.face([(a,u,0.),(b,u,0.),(b,v,0.),(a,v,0.)],'Marble')
    f.face([(p0,q0,-.3),(p1,q0,-.3),(p1,q0,0.),(p0,q0,0.)],'Church ashlar')
    f.face([(p0,q1,-.3),(p0,q0,-.3),(p0,q0,0.),(p0,q1,0.)],'Church ashlar')
    f.face([(p1,q0,-.6),(p1,q1,-.6),(p1,q1,0.),(p1,q0,0.)],'Church ashlar')
    f.face([(p1,q1,-.6),(p0,q1,-.6),(p0,q1,0.),(p1,q1,0.)],'Church ashlar')
    landing = cut([(stair_x-.71,stair_d1+.003),(stair_x+.71,stair_d1+.003),(stair_x+.72,-1.5),(stair_x-.72,-1.5)],-s,c,q0-s*church_x+c*church_d)
    if len(landing) > 2:
        Frame('Αυλή του Αγίου Αχιλλίου').face([(*p,top) for p in landing],'Marble')
    x_gate = (stair_x-church_x)*c+(-3.1-church_d)*s
    for a,b in ((p0,x_gate-.85),(x_gate+.85,p1)):
        f.box((a+b)/2.,q0+.08,.09,b-a,.13,.2,'Church ashlar')
        f.box((a+b)/2.,q0+.08,.205,b-a+.03,.19,.04,'Church trim')
    f.box(p0+.08,(q0+q1)/2.+.1,.09,.13,q1-q0-.2,.2,'Church ashlar')
    f.box(p0+.08,(q0+q1)/2.+.1,.205,.19,q1-q0-.2,.04,'Church trim')


def stairs():
    """The long flight from the square to the church."""
    f, n = Frame('Σκάλα του Αγίου Αχιλλίου',stair_x,0.,0.), 28
    tread, rise = (stair_d1-stair_d0)/n, top/n
    for i in range(n):
        d, z = stair_d0+tread*i, rise*(i+1)
        f.face([(-.7,d,z-rise),(.7,d,z-rise),(.7,d,z),(-.7,d,z)],'Riser')
        f.face([(-.7,d,z),(.7,d,z),(.7,d+tread+.002,z),(-.7,d+tread+.002,z)],'Marble')
    for s in (-1,1):
        for k in range(7):
            a, b = stair_d0-.16+(stair_d1-stair_d0+.16)*k/7., stair_d0-.16+(stair_d1-stair_d0+.16)*(k+1)/7.
            z = ramp(b)+.2
            f.box(s*.79,(a+b)/2.,z/2.-.1,.17,b-a-.006,z+.2,'Church ashlar')
            f.box(s*.79,(a+b)/2.,z+.02,.23,b-a+.03,.045,'Church trim')
            if k in (1,4) and s > 0 or k in (2,5) and s < 0:
                lantern_post(Frame('Σκάλα • φανάρια',stair_x,0.,0.).child(s*.79,(a+b)/2.,z+.04),.72,1,9. if (k in (1,5)) else None)
    rng = Random(8)
    g = Frame('Σκάλα • κόσμος')
    for i,x in ((3,-.3),(3,-.05),(8,.35),(13,-.4),(14,.1),(19,.3),(24,-.2),(24,.05)):
        person(g.child(stair_x+x,stair_d0+tread*(i+.45),rise*(i+1),rng.choice((0.,180.))+rng.uniform(-12.,12.)),rng)


def green_hill():
    """Pines, cypresses and shrubs on Frourio hill. They leave the church and the seats free."""
    rng = Random(65)
    f = Frame('Φρούριο • φύτευση')
    def on(x, d):
        return f.child(x,d,terrain(x,d)-.05)
    for x,d,h in ((-7.6,-1.2,1.35),(-8.1,-.1,1.2),(-9.6,-1.9,1.2),(-9.9,-.2,1.25),(8.4,3.,1.5),(7.6,3.9,1.6),(-2.35,-4.4,1.05),(-2.3,-6.3,1.),(-4.9,-4.6,1.1),(10.4,-1.2,1.35)):
        cypress(on(x,d),h,rng)
    for x,d,h in ((-11.6,3.4,1.3),(-10.9,.4,1.35),(9.5,1.9,1.6),(10.7,3.4,1.5),(11.2,.2,1.3),(6.4,5.2,1.7),(3.8,6.6,1.9),(-11.6,-3.4,1.3),(-9.8,-4.6,1.35)):
        pine(on(x,d),h,rng)
    for x,d,h,r in ((-7.4,-2.6,1.05,.5),(-9.2,-8.2,1.,.48),(-10.2,-6.6,1.05,.5),(10.9,-3.4,1.05,.5),(9.9,-3.,.95,.45),(10.2,-6.9,1.,.48),(11.4,-5.6,1.05,.5),(9.4,-8.6,.85,.4),(-1.9,-8.3,.8,.38)):
        tree(on(x,d),'Olive',h,r,rng,5,.8,'Olive crowns • Φρούριο')
    n = 0
    while n < 74:
        x, d = (rng.uniform(-12.4,12.4), rng.uniform(-10.2,4.)) if n < 58 else (rng.uniform(8.4,12.6),rng.uniform(-9.6,-3.4))
        z = terrain(x,d)
        if z < .12 or abs(x-stair_x) < 1.25 and d < -2.4 or any(t.polar(x,d)[0] < t.r+1.4 and abs(t.polar(x,d)[1]) < t.half+.5 or hypot(x-t.x,d-t.d) < t.r+.9 for t in (first,second)):
            continue
        c, s = cos(radians(church_turn)), sin(radians(church_turn))
        p, q = (x-church_x)*c+(d-church_d)*s, (d-church_d)*c-(x-church_x)*s
        if -6.6 < p < 7.6 and q > -4.5:
            continue
        shrub(on(x,d),rng.uniform(.1,.2),rng,rng.choice((0,1,2,3,None,None,None,None)))
        n += 1


def audience():
    """Single visitors on the marble seats, and a few people in the orchestra."""
    rng = Random(41)
    f = first.frame('Αρχαίο θέατρο • επισκέπτες')
    def seat(row, a, company=1):
        k,i,r,z,tread,_ = first.rows[row]
        for j in range(company):
            t = a+j*.22/r
            sitter(f.child(*around(r+.1,t,z),-degrees(t)),rng)
    for row,a,n in ((3,-22.,2),(5,31.,1),(6,-48.,1),(8,4.,2),(9,-9.,1),(7,58.,2),(10,-66.,1),(4,-70.,1),(2,12.,1),(9,40.,1),(5,-3.,1),(10,20.,3),(1,-36.,1),(6,76.,1)):
        seat(row,radians(a),n)
    for x,d,t in ((.1,.2,180.),(-.35,-.55,20.),(.7,-.5,-40.),(.9,-.35,130.),(-.9,.5,160.)):
        person(f.child(x,d,.0,t),rng)
    for r,a in ((3.98,-30.),(3.98,24.),(3.98,-62.)):           # on the walk between the two zones
        person(f.child(*around(r,radians(a),first.rows[10][3]),rng.uniform(0.,360.)),rng)
    for x,d in ((-2.2,-2.3),(1.9,-2.5),(2.2,-2.6)):
        person(f.child(x,d,.0,rng.uniform(0.,360.)),rng)
    g = first.frame('Αρχαίο θέατρο • φώτα')
    for a in (-78.,-40.,0.,40.,78.):
        r = first.r0-.5
        g.light('Αρχαίο θέατρο',around(r,radians(a),.35),9.,.2,'ffcf96',around(first.r-.8,radians(a),1.5))
    r = [q for k,_,q,_,_,_ in first.rows if k == 0][-1]+.36
    for a in (-84.,-34.,34.,84.):
        g.light('Διάζωμα',around(r,radians(a),first.rows[10][3]+.22),5.,.15,'ffcf96',around(first.r+.2,radians(a),first.z+.1))
    for x in (-1.5,1.5):
        g.light('Σκηνή',(x,-2.95,.3),5.,.2,'ffcf96',(x*.8,-2.1,.6))
    g = second.frame('Δεύτερο θέατρο • φώτα')
    g.light('Δεύτερο θέατρο',(0.,-.2,.45),7.,.2,'ffcf96',(0.,1.4,.5))
    f = second.frame('Δεύτερο θέατρο • επισκέπτες')
    for row,a in ((2,-30.),(4,25.),(5,-8.)):
        _,_,r,z,_,_ = second.rows[row]
        sitter(f.child(*around(r+.07,radians(a),z),-a),rng,.3)




def ribbon(name, line, s0, s1, left, right, z, mat, step=.7):
    """A strip of paving between two offsets of a line."""
    f, n = Frame(name), max(1,round((s1-s0)/step))
    for i in range(n):
        a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        f.face([(*line.at(a,right),z),(*line.at(b,right),z),(*line.at(b,left),z),(*line.at(a,left),z)],mat)


def bridge():
    """The old stone bridge from the foot of the hill to the park."""
    f = Frame('Γέφυρα του Πηνειού',-9.1,17.7,0.,112.)
    l, w, deck, n = 7.2, 1.05, .2, 4
    step = l/n
    for y,flip in ((-w/2.,False),(w/2.,True)):
        g = f.child(0.,y,0.,180. if flip else 0.)
        for i in range(n):
            u = (i+.5)*step-l/2.
            arcade(g,u,step*.8,-.62,.5,deck,.12,'Bridge stone',9)
            archivolt(g.child(u,0.,-.62),.4*step,.06,.025,0.,'Stage stone',9)
        for i in range(n+1):
            u = i*step-l/2.
            g.box(u,.06,(deck-1.3)/2.,step*.2,.12,deck+1.3,'Bridge stone')
            if 0 < i < n:
                g.prism([(-.12+u,-1.3),(.12+u,-1.3),(.12+u,-.45),(-.12+u,-.45)],-.14,.14,'Stage stone')
        g.box(0.,.03,deck+.02,l+.5,.2,.05,'Seat worn')
        g.box(0.,.05,deck+.12,l+.5,.09,.18,'Bridge stone')
        g.box(0.,.05,deck+.225,l+.54,.13,.035,'Seat worn')
    slab(f,0.,0.,deck,l+.5,w-.1,'Asphalt')
    for s,o in ((-1,-1),(-1,1),(1,-1),(1,1)):
        lantern_post(f.child(s*l*.36,o*(w/2.-.05),deck+.22),.7,1,8. if s*o > 0 else None)
    for u,o,t in ((-1.4,-.3,90.),(-1.1,-.3,90.),(.7,.28,-90.),(1.9,-.28,80.)):
        person(f.child(u,o,deck,t),Random(round(10*u)),.32)
    return f


def beside_the_hill():
    """The road round the hill to the bridge, with trees and parked cars."""
    rng = Random(91)
    ribbon('Δρόμος προς τη γέφυρα',road,0.,road.length,-.62,.62,.014,'Asphalt')
    ribbon('Δρόμος προς τη γέφυρα',road,0.,road.length,-.9,-.62,.02,'Paving pale')
    ribbon('Δρόμος προς τη γέφυρα',road,0.,road.length,.62,.9,.02,'Paving pale')
    for s,o in ((7.4,.36),(8.7,.36),(11.,.36),(12.2,.36),(17.6,.36),(6.,-.36),(14.4,-.36),(21.5,-.36)):
        x, d = road.at(s,o)
        saloon('Αυτοκίνητο',x,d,.016,.84,radians(road.turn(s)),rng.choice(paints))
    f, lit = Frame('Δέντρα του λόφου'), Frame('Δρόμος προς τη γέφυρα • φανάρια')
    s = 2.6
    while s < road.length-2.:
        x, d = road.at(s,-1.25)
        if not any(inside(loop,x,d,-.25) for loop in taken_plots):
            tree(f.child(x,d),'Plane',rng.uniform(1.05,1.35),.46,rng,5,.8)
        x, d = road.at(s+1.2,1.2)
        if terrain(x,d) < .5:
            tree(f.child(x,d,max(0.,terrain(x,d)-.05)),'Citrus',rng.uniform(.9,1.1),.4,rng,4,.85)
        s += 2.5
    for s in (5.,10.8,16.6,22.4):
        lantern_post(lit.child(*road.at(s,-.8)),1.1,1,8.)
    # The other foot of the hill, on the right.
    for x,d,h in ((13.6,-9.6,1.5),(14.2,-6.6,1.35),(14.3,-3.4,1.5),(15.1,-.4,1.3),(14.6,2.4,1.4),(13.4,-12.6,1.6),(15.6,4.6,1.2),(17.8,5.4,1.2),(20.4,5.9,1.15),(23.2,6.1,1.2),(26.2,6.4,1.15),(14.2,6.8,1.2),(12.2,8.,1.25),(-11.4,8.2,1.15),(16.6,7.6,1.05),(19.2,8.2,1.),(22.,8.4,1.05),(24.9,8.,1.05),(28.6,7.4,1.1),(15.3,9.2,1.),(27.4,9.6,1.),(31.,8.,1.05)):
        plane_tree(f.child(x,d,max(0.,terrain(x,d)-.05)),h,rng,6)
    for x,d in ((13.1,-11.),(13.9,-8.1),(14.9,-4.9),(14.7,-1.8),(15.2,1.1)):
        for _ in range(3):
            p, q = x+rng.uniform(-.5,.5), d+rng.uniform(-.5,.5)
            shrub(f.child(p,q,max(0.,terrain(p,q)-.05)),rng.uniform(.14,.24),rng,rng.choice((0,1,2,None,None)))


taken_plots = []


def far_side():
    """The Alcazar park on the far bank with its stadium, and the northern half of the city."""
    rng = Random(12)
    def off(x, d):
        return river.near(x,d)[0]/town.size(d)
    stadium = -8.7, 28.2
    town.put(bd.stadium(5.4,6.4,1.15),*stadium,.2,name='Στάδιο Αλκαζάρ',haze=.07)
    for x,d,h,w in ((8.4,33.,1.75,1.1),(-19.6,40.,1.9,1.2),(18.6,41.,1.8,1.1)):
        town.put(bd.domed(h,w,wall='e9dcc4',cap='c07a58',turrets=0,portico=False),x,d,.3,name='Ενοριακός ναός')
    def green(x, d):
        o = off(x,d)
        return 1.9 < o < 7.6+1.2*sin(.45*x) and d < 34. and not (hypot((x-stadium[0])/3.4,(d-stadium[1])/4.2) < 1.) and not (abs(x-stadium[0]+.4) < 2.7 and d < stadium[1])
    f, near, n = Frame('Δέντρα του Αλκαζάρ'), [], 0
    while n < 760:
        x, d = rng.uniform(-24.,31.), rng.uniform(15.,34.)
        n += 1
        u = abs(lens.see(x,d,0.)[0])
        if not green(x,d) or abs(off(x,d)-4.3) < .5 or u > 24.:
            continue
        if all(hypot(x-p,d-q) > (1.55 if off(x,d) < 4.3 else .86 if u < 13.5 else 1.1) for p,q in near):
            near.append((x,d))
            g = f.child(x,d,town.base(d)-.05)
            if rng.random() < .28:
                poplar(g,rng.uniform(1.5,2.),rng)
            else:
                tree(g,'Park',rng.uniform(1.05,1.5),rng.uniform(.5,.66),rng,5 if u < 13.5 else 4,.8,'Crown clusters • Αλκαζάρ',.5,(1,4))
    for x,d in ((-15.4,16.6),(-13.,15.2),(-11.6,14.6),(-19.4,20.2),(8.2,12.1),(11.4,12.4),(12.6,12.),(16.2,12.3),(17.4,11.8),(21.4,12.4),(24.6,12.6)):
        g = f.child(x,d,town.base(d)-.06)
        poplar(g,rng.uniform(1.1,1.4),rng) if rng.random() < .5 else tree(g,'Park',.95,.46,rng,4,.85,'Crown clusters • Αλκαζάρ',.45,(2,4))
    for i in range(46):                                    # reeds and low bushes at the water's edge
        x, d = river.at(rng.uniform(3.,river.length-9.),rng.choice((-1,1))*rng.uniform(2.35,3.))
        if abs(x+9.) > 1.8 and abs(lens.see(x,d,0.)[0]) < 23.5:
            shrub(f.child(x,d,terrain(x,d)-.1),rng.uniform(.14,.26),rng)
    path = Frame('Gravel')
    for i in range(70):
        a, b = 4.+i*.8, 4.8+i*.8
        if b < river.length-6.:
            z = town.base(river.at(a)[1])-.045
            path.face([(*river.at(a,4.15),z),(*river.at(a,4.5),z),(*river.at(b,4.5),z),(*river.at(b,4.15),z)][::-1],'Gravel path')
    spots = []
    for _ in range(22):
        x, d = river.at(rng.uniform(6.,river.length-14.),4.3+rng.uniform(-.2,.2))
        spots.append((x,d,town.base(d)-.05,rng.choice((1,2,2))))
    people('Αλκαζάρ • κόσμος',spots,rng,.31)
    def kinds(x, d):
        chance = rng.random()
        return ('park' if chance < .07 else 'villas' if chance < .16 else 'industry' if chance > .97 and d > 38. else 'quarter') if d < 45. else rng.choice(('quarter','villas','field','copse'))
    town.fill(kinds,where=lambda x,d: (off(x,d) > 8.4 or off(x,d) < -3.4 and d > 24.),fit=True,
              walls=('fbf6ea','f3ead8','efe2c6','f6efe2','ecd7b8','e4dfd6','dbe2e2','f1d6bf'),roofs=('d9d0c0','cabdaa','e6dfd1','c08562','bdb6aa'),trees=('4f7040','6f8a4c','42633c','87995c'),
              floors=(2,3,3,4,5),roof='flat',old='flat',parks=.05,squares=0.,leafy=.9,lit=.32,lamps=0,paving='b9b0a2',lawn='86a058',cypress=.12,pines=.1)


def lost(k, i, a):
    """Where the seats of the first theatre are gone."""
    if k == 0:
        return i > 9 and sin(9.*a+1.) > .97
    return i > 1 and sin(2.6*a+.9)+.35*sin(9.*a) > (9.,9.,1.12,.9,.62)[i]


def lost_too(k, i, a):
    return i > 3 and sin(3.*a+1.9)+.4*sin(9.*a) > 1.9-.26*i


# --- Build -----------------------------------------------------------------------------------

finishes()
group('05  •  Plain and mountains')
mountains()
kampos()
villages()
finish()
group('10  •  Hill and river')
land()
pineios()
bridge()
finish()
group('12  •  Church')
court()
church()
bell_tower()
stairs()
finish()
group('14  •  Theatres')
cavea(first,Random(3),lost)
end_walls(first,Random(4))
skene(first,Random(5))
cavea(second,Random(6),lost_too)
end_walls(second,Random(7))
second_scene(second,Random(8))
audience()
finish()
group('16  •  Greenery on the hill')
green_hill()
finish()
group('20  •  Town')
plan_town()
road_bed()
for b in blocks:
    b.draw()
finish()
group('22  •  Streets and squares')
main_street()
cross_streets()
square()
forecourt()
traffic()
beside_the_hill()
finish()
group('08  •  North bank')
far_side()
finish()
