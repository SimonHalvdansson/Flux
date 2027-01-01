"""Karlsruhe. Over the fan-shaped town to the palace and the rides of the Hardtwald.

Thirty-two bearings meet at the palace tower, which stands at the origin. Nine of
them are streets to the south, the others are straight rides through the forest.
One unit is about ten metres for the buildings. The distances between them are shorter.
"""
from math import asin, hypot, radians
from random import Random

from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, foliage, key, moments

incline = 17.
slope = radians(incline)
aim = 3.1
aim_camera(xyz(0,-focus*cos(slope),aim+focus*sin(slope)),incline,470)
import backdrop as bd

ray = pi/16
near = focus+aim*sin(slope)
base = -aim*cos(slope)*focus/near             # height of the tower's foot in the frame
rate = sin(slope)-base*cos(slope)/focus


def lens(v):
    """How much smaller things look v metres behind the tower.

    Up to 6 m this is the camera itself. From there the ground turns gently down, so that
    the forest ends below the mountains. Lines through the tower remain straight.
    """
    t = max(0.,(v-6)/16)
    return near/focus+v*cos(slope)/focus+.299*(t**3-.5*t**4 if t<1 else t-.5)


def reach(v):
    return v if v<30 else 30+60*(1-exp(-(v-30)/60))


def size(v):
    """Scale of an object that stands at lay(u, v)."""
    return (near+cos(slope)*reach(v))/(focus*lens(v))


def lay(u,v,h=0.):
    """A point of the flat map, u metres east and v metres north of the tower."""
    f, g = near+cos(slope)*reach(v), lens(v)
    k, rise = f/(focus*g), (base+rate*v/g)*f/focus
    return u*k, (f-focus)*cos(slope)+rise*sin(slope), aim+(focus-f)*sin(slope)+rise*cos(slope)+h*k


def seen(u,v,more=0.):
    """Inside the frame, with room at both ends of the scene for the travelling camera."""
    return abs(u)<(24.3+more+3.6*min(1,max(0,(-v-8)/25,(v-18)/25)))*lens(v)


def street(r,i,t=0.):
    """r metres down the southern bearing i, and t metres to its right."""
    a = i*ray
    return r*sin(a)+t*cos(a), t*sin(a)-r*cos(a)


def ride(r,i,t=0.):
    a = i*ray
    return r*sin(a)+t*cos(a), r*cos(a)-t*sin(a)


def ring(r,a=-pi,b=pi,n=128):
    return [(r*sin(a+(b-a)*i/n),r*cos(a+(b-a)*i/n)) for i in range(n+1)]


def winding(points,closed=False,steps=7):
    """A smooth path through the given points of the map."""
    n, path = len(points), []
    pick = (lambda i: points[i%n]) if closed else (lambda i: points[max(0,min(n-1,i))])
    for i in range(n if closed else n-1):
        a,b,c,d = (pick(i+j) for j in (-1,0,1,2))
        for j in range(steps):
            t = j/steps
            path.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3)
                              for p,q,r,s in zip(a,b,c,d)))
    return path if closed else path+[points[-1]]


class Plan(city_parts):
    """Draw every part where it stands, so that a whole quarter shares one mesh."""
    def __init__(self):
        super().__init__()
        self.move()

    def move(self,x=0.,d=0.,z=0.,a=0.,k=1.):
        self.at = x,d,z,k*cos(a),k*sin(a),k
        return self

    def grow(self,u,v,a=0.,h=0.,k=1.):
        return self.move(*lay(u,v,h),a,k*size(v))

    def within(self,home,x=0.,y=0.,z=0.,a=0.):
        """Continue from a point of an earlier frame."""
        u,d,h,c,s,k = home
        self.at = u+c*x-s*y,d+s*x+c*y,h+k*z,c*cos(a)-s*sin(a),s*cos(a)+c*sin(a),k
        return self

    def add(self,vs,fs,m):
        x,d,z,c,s,k = self.at
        super().add([(x+c*u-s*v,d+s*u+c*v,z+k*h) for u,v,h in vs],fs,m)

    def done(self,name,smooth=False,haze=0.,flood=0.,sky=0.):
        if not self.vs:
            return None
        if haze or flood:
            bd.veil(self,haze,flood,sky)
        ob = self.draw(name,0,0,0)
        if smooth:
            ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
        return ob


def sheet(name,rows,m,h=0.,smooth=True):
    """Ground through rows of map points, west to east and south to north."""
    n = len(rows[0])
    # A few metres of painted floor and road run under the live edge. Tilt can
    # uncover them. Sink them together and taper the drop to zero at the join.
    def height(v):
        return h-.114*min(1.,max(0.,(34-v)*.83)) if name.startswith('Valley •') else h
    vs = [xyz(*lay(u,v,height(v))) for row in rows for u,v in row]
    fs = [(k,k+1,k+n+1,k+n) for i in range(len(rows)-1) for k in range(i*n,i*n+n-1)]
    return mesh(name,vs,fs,m,smooth)


def ribbon(name,path,width,m,h=.045,closed=False):
    """A walk, road or railway along points of the map."""
    n, rows = len(path), []
    for i,(u,v) in enumerate(path):
        a = path[i-1] if i or closed else path[0]
        b = path[(i+1)%n] if i<n-1 or closed else path[-1]
        long = hypot(b[0]-a[0],b[1]-a[1])
        p, q = -(b[1]-a[1])/long*width/2, (b[0]-a[0])/long*width/2
        rows.append([(u+p,v+q),(u-p,v-q)])
    return sheet(name,rows+rows[:1] if closed else rows,m,h)


group('09  •  Schlossgelb und Schiefer')
surface('Schlossgelb','ffd45c',.72,texture=('ecb441',(5,5,6),.005))
city_bond(surface('Rustika','fbd98a',.74,texture=('e2b968',(6,6,7),.005)),course=.105)
surface('Lisene','fff7e6',.66,texture=('e6d9be',(7,7,8),.004))
surface('Sockel','cdb296',.72,texture=('a48970',(8,8,8),.005))
city_bond(surface('Schiefer','69748e',.5,.12,('475069',(6,6,13),.005)),course=.062)
surface('Dachkante','97a0b2',.44,.4)
surface('Wappengold','ffcf62',.34,.55,('d9912c',(9,9,9),.002),.3)
surface('Bronze','5f7a68',.44,.5,('3b4f45',(7,7,7),.004))
surface('Putz','f7e8c8',.74,texture=('e0cba6',(6,6,7),.005))
surface('Rotsandstein','b9634c',.78,texture=('8f4838',(6,6,8),.01))
surface('Kupfer','7fb09a',.5,.3,('568574',(5,5,9),.006))
surface('Kies','e3cb9b',.92,texture=('c9ab76',(9,9,9),.004))
surface('Waldsand','d5ba85',.92,texture=('ac945f',(3,3,3),.006))
surface('Asphalt','a69c9a',.86,texture=('8d8486',(4,4,4),.004))
surface('Trottoir','c9b8a2',.86,texture=('ac9a86',(7,7,7),.004))
surface('Marktpflaster','d6bd9b',.8,texture=('b99f7f',(6,6,6),.004))
surface('Rasen','86ab49',.92,texture=('6c9340',(2.2,2.2,2.2),.01))
surface('Wiese','98b354',.92,texture=('7f9f49',(1.6,1.6,1.6),.01))
surface('Waldboden','44603a',.95,texture=('364d30',(3,3,3),.02))
surface('Hof','8fa65c',.92,texture=('748c49',(5,5,5),.006))
surface('Steg','4d94b4',.42,.1,('35708f',(6,6,6),.003))
surface('Glashaus','b9d3d2',.14,.35,('86a9ad',(5,5,5),.001))
surface('Laterne','3c4a4c',.45,.5)
surface('Stillwasser','dcecf6',.12,.85)
for name,light,dark in (('Ziegel rot','cb5a38','9c3c28'),('Ziegel braun','b0573c','843c2c'),
                        ('Ziegel hell','dc7a4e','b65a38'),('Naturschiefer','5f6b80','434d61')):
    city_bond(surface(name,light,.66,texture=(dark,(4,4,9),.006)),course=.085)
rng = Random(1715)
plots = Plots()
panes = ('cool','smoke','cool','curtain','smoke','cool','amber','honey')
laub = [foliage('Laub '+h,h) for h in ('3c5c2c','557d35','719940','93b04c','b4bf5a','2f4c2a','c9a94e')]


class Grove:
    """Broadleaf trees. Lobes of overlapping leaves close round a dark core."""
    def __init__(self,name,breeze=.37):
        self.name, self.breeze = name, breeze
        self.leaves, self.wood = Batch(laub), Plan()

    def tree(self,u,v,h,r,*,n=300,tones=(1,1,2,2,3),level=.03,trunk=.3,square=False):
        x, d, z = lay(u,v,level)
        k = size(v)
        look = Random(round(u*971)+round(v*389))
        span = TreeSpan(x,d,z,self.leaves)
        self.wood.move(x,d,z,0,k).vertical(0,0,0,.56*h,.028*h+.008,'Bark',.018*h,5)
        middle, tall = h*(1+trunk)/2, h*(1-trunk)/2
        if square:
            lobes = [(0.,0.,0.,1.)]
        else:
            first = look.uniform(0,pi)
            lobes = [(0.,0.,-.08,.8),(look.uniform(-.1,.1),look.uniform(-.1,.1),.42,.58)]
            lobes += [(.47*cos(first+j*2*pi/5),.47*sin(first+j*2*pi/5),look.uniform(-.34,.16),look.uniform(.48,.62))
                      for j in range(5)]
        total = sum(q*q for *_,q in lobes)

        def at(a,b,c):
            return xyz(x+k*a,d+k*b,z+k*c)
        for a,b,c,q in lobes:
            m, turn = max(8,round(n*q*q/total)), look.uniform(0,2*pi)
            for j in range(m):
                s = 1-1.7*(j+.5)/m
                e, t = sqrt(1-s*s), turn+2.39996*j
                o = Vector((e*cos(t),e*sin(t),s))
                out = 1/(abs(o.x)**5+abs(o.y)**5+abs(o.z)**5)**.2 if square else 1.
                f = q*out*look.uniform(.9,1.07)
                p = Vector(((a+o.x*f)*r,(b+o.y*f)*r,middle+(c+o.z*f)*tall))
                along = Vector((-sin(t),cos(t),0)).lerp(o.cross(Vector((-sin(t),cos(t),0))),look.random())
                along = (along+o*look.uniform(-.34,.34)).normalized()
                wide = (o.cross(along)+o*look.uniform(-.3,.3)).normalized()
                l = r*look.uniform(.1,.165)
                i = look.choice(tones)
                if s<-.2 and look.random()<.6:
                    i = 0
                self.leaves.face([at(*(p+w)) for w in (-along*l,wide*l*.62,along*l,-wide*l*.62)],i)
        # The core keeps the light from shining straight through the crown.
        core = [[(r*q*cos(j*pi/3),r*q*sin(j*pi/3),middle+tall*c) for j in range(6)]
                for c,q in ((-.8,.4),(-.1,.78),(.62,.5))]
        for low,high in zip(core,core[1:]):
            for j in range(6):
                self.leaves.face([at(*w) for w in (low[j],low[(j+1)%6],high[(j+1)%6],high[j])],5)
        self.leaves.face([at(*w) for w in core[2]],5)
        span.finish()

    def done(self):
        ob = self.leaves.flush(self.name)
        ob['breeze'] = self.breeze
        self.wood.done('Stämme')


def quad(p,x,z,w,h,m,y=-.012):
    p.add([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],[(0,1,2,3)],m)


def facing(p,a):
    """Whether a wall with its outward normal at local angle a shows to the camera."""
    x,d,_,c,s,k = p.at
    nx, ny = (c*sin(a)+s*cos(a))/k, (s*sin(a)-c*cos(a))/k
    return -x*nx-(focus*cos(slope)+d)*ny > .1*hypot(x,focus*cos(slope)+d)


group('10  •  Stadt und Wald auf der Karte')
# The road surface runs under every block. The forest floor starts beside the palace.
across = [U*1.6 for U in range(-20,21)]
sheet('Road bed',[[(U*lens(v),v) for U in across] for v in range(-64,3,6)],'Asphalt')
def forest_floor(name,depths):
    sheet(name,[[(U*lens(v),v) for U in across] for v in depths],'Waldboden')


# Stop the modelled floor just inside the last bank of 3D trees. At full
# tilt, a floor that continues beneath the painted trees rises over them.
forest_floor('Wooded shore',range(2,35,2))
forest_floor('Valley • Waldboden',range(26,49,2))
garden, circle_road = 17.6, 18.9
sheet('Continuous park',[ring(r) for r in (.1,3,6,9,12,15,garden)],'Rasen',.02)
sheet('Road bed',[ring(r) for r in (garden,(garden+circle_road)/2,circle_road)],'Asphalt',.03)
for r in (garden+.06,circle_road-.06):
    sheet('Gravel',[ring(r-.05),ring(r+.05)],'Trottoir',.05)
for i in range(-8,9):
    if abs(i)<8:
        far = min(47.4/cos(i*ray),(26 if abs(i)>4 else 30)*lens(30)/max(.1,abs(sin(i*ray))))
        seam = min(far,34/cos(i*ray))
        for name,lo,hi in (('Allée',circle_road,seam),('Valley • Allée',seam,far)):
            if hi<=lo: continue
            path = [ride(lo+(hi-lo)*j/18,i) for j in range(19)]
            if lo==seam:
                path[:0] = [ride(v/cos(i*ray),i) for v in range(26,34,2)]
            ribbon(name,path,.86,'Waldsand',.039)
            # The grassy centre between the wheel tracks tapers off near the town.
            ribbon(name,path[3:] if lo==circle_road else path,.21,'7c8747',.054)
    ribbon('Allée',[ride(r,i) for r in (4,7,10,13,garden)],.3,'Kies')

group('11  •  Der Zirkel und die neun Straßen')
lane = .6
kaiser = -26.,-27.6
walls = ('f4e0b6','efc67c','eab792','f6ecd6','d99c69','e6d3ba','d5bd8b','c3cdb2','f1cb9f','f4d88f','e0a27c','d39a86','b9c5c4','eacb9a')
roofs = ('Ziegel rot','Ziegel rot','Ziegel rot','Ziegel braun','Ziegel braun','Ziegel hell','Ziegel hell','Naturschiefer')


def cross(i,t,d):
    """Where the kerb of street i meets a road that runs east and west."""
    a = i*ray
    return street((t*sin(a)-d)/cos(a),i,t)


def circle(i,t,r):
    return street(sqrt(r*r-t*t),i,t)


def house(p,x,d,w,dep,h,a,wall,roof,*,z=.03,floors=3,rise=.4,style='gable',dormers=2,shop=False,
          chimneys=1,trim='joinery'):
    """A plastered town house. Only the sides that face the camera get windows."""
    if not seen(x,d):
        return
    p.move(x,d,z,a)
    home, look = p.at, Random(rng.random())
    s, m, n = h/floors, w/2, dep/2
    p.add([(i*m,j*n,k) for k in (0,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],wall)
    p.block(0,0,h,w+.035,dep+.07,.036,trim)
    for side in range(4):
        p.within(home,0,0,0,side*pi/2)
        if not facing(p,0):
            continue
        span, off = (dep,m) if side%2 else (w,n)
        bays = max(2,round(span/.27))
        step = span/(bays+.3)
        for j in range(floors):
            low, tall, wide, glass = (j+.25)*s, .53*s, .46*step, panes
            if shop and not j:
                low, tall, wide, glass = .1*s,.7*s,.82*step,('honey','cool','amber','smoke','honey')
                quad(p,0,.84*s,span*.97,.07*s,'iron',-off-.02)
            for i in range(bays):
                q = (i-(bays-1)/2)*step
                if j or not shop:
                    quad(p,q,low-.025,wide+.05,tall+.05,trim,-off-.008)
                quad(p,q,low,wide,tall,look.choice(glass),-off-.016)
    p.within(home)
    e, m, n = h+.012, m+.015, n+.045
    if style=='flat':
        p.block(0,0,h+.05,w,dep,.07,trim)
        p.block(-.2*w,.1*dep,h+.14,.3*w,.4*dep,.14,'zinc')
        return
    if style=='mansard':
        frieze(p,0,0,[(e,2*m,2*n),(e+.62*rise,2*m-.02,2*n-.24),(e+rise,2*m-.06,.12)],roof)
    else:
        end = m if style=='gable' else m-min(.85*n,.8*m)
        corners = [(-m,-n,e),(m,-n,e),(m,n,e),(-m,n,e),(-end,0,e+rise),(end,0,e+rise)]
        p.add(corners,[(0,1,5,4),(5,2,3,4)],roof)
        p.add(corners,[(1,2,5),(3,0,4)],wall if style=='gable' else roof)
    for face in (0,1):
        p.within(home,0,0,0,face*pi)
        if not facing(p,0):
            continue
        room = 2*m if style!='hip' else 2*end+.4*n
        flat = .95 if style=='mansard' else .7
        for i in range(dormers):
            q = ((i+.5)/dormers-.5)*room*.94
            p.block(q,-.5*flat*n,e+.33*rise,.13,flat*n,.36*rise,wall)
            p.block(q,-.5*flat*n,e+.51*rise+.012,.17,flat*n+.05,.024,roof)
            quad(p,q,e+.2*rise,.08,.25*rise,look.choice(panes),-flat*n-.012)
    p.within(home)
    for i in range(chimneys):
        p.block((.62 if i else -.56)*m*look.uniform(.7,1.2),look.uniform(-.2,.2)*n,e+rise+.02,.075,.1,.24,'brick')


def terrace(p,P,Q,*,dep=(.95,1.15),h=(.76,1.),floors=(3,),setback=.2,inset=(0.,0.),width=1.25,shop=False,
            styles=('gable','gable','gable','mansard','hip')):
    """Row of houses along a kerb, with the street on the right on the way from P to Q."""
    a = atan2(Q[1]-P[1],Q[0]-P[0])
    long = hypot(Q[0]-P[0],Q[1]-P[1])-sum(inset)
    if long<.7:
        return
    n = max(1,round(long/width))
    parts, at = [rng.uniform(.76,1.28) for _ in range(n)], inset[0]
    for q in parts:
        w = q*long/sum(parts)
        deep, tall, storeys = rng.uniform(*dep), rng.uniform(*h), rng.choice(floors)
        u, v = at+w/2, setback+deep/2
        x, d = P[0]+u*cos(a)-v*sin(a), P[1]+u*sin(a)+v*cos(a)
        at += w
        style = rng.choice(styles) if n>1 else 'hip'
        if style=='hip' and w<1.3:
            style = 'gable'
        if not plots.reserve(x,d,w-.05,deep-.05,a):
            continue
        house(p,x,d,w-.004,deep,tall,a,rng.choice(walls),
              'Naturschiefer' if style=='mansard' and rng.random()<.6 else rng.choice(roofs),
              floors=storeys,shop=shop and rng.random()<.8,style=style,chimneys=rng.choice((1,1,2)),
              rise=rng.uniform(.34,.44)*(1.2 if style=='mansard' else 1),
              dormers=max(1,round(w/.5))-rng.choice((0,0,1,2)))


def pavement(p,corners,z=.03,m='Trottoir'):
    n = len(corners)
    p.move()
    p.add([(x,d,h) for h in (-.02,z) for x,d in corners],
          [tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)


höfe = Grove('Courtyard trees')


def inside(point,corners,margin=0.):
    """Distance test against a convex block, anticlockwise from above."""
    for (x,d),(u,v) in zip(corners,corners[1:]+corners[:1]):
        long = hypot(u-x,v-d)
        if ((u-x)*(point[1]-d)-(v-d)*(point[0]-x))/long < margin:
            return False
    return True


def yard(p,corners,count):
    """Rear buildings, sheds and a few trees behind the street fronts."""
    xs, ds = zip(*corners)
    for _ in range(count):
        for _ in range(9):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            a = atan2(corners[1][1]-corners[0][1],corners[1][0]-corners[0][0])+rng.choice((0,pi/2))
            if not inside((x,d),corners,1.35) or not seen(x,d):
                continue
            if rng.random()<.24:
                w, deep = rng.uniform(.7,1.3), rng.uniform(.5,.7)
                if plots.reserve(x,d,w+.1,deep+.1,a):
                    house(p,x,d,w,deep,rng.uniform(.4,.62),a,rng.choice(walls),rng.choice(roofs),floors=2,
                          rise=.2,dormers=0,style=rng.choice(('gable','flat')))
                    break
            elif plots.reserve(x,d,.62,.62):
                m = rng.uniform(.3,.45)
                höfe.tree(x,d,m*rng.uniform(1.9,2.4),m,n=260,tones=rng.choice(((1,1,2,3),(1,2,2,3),(2,3,3,4))))
                break


def block(name,i,near_edge,far_edge,*,cap=1.2,width=(lane,lane),courts=4,**kind):
    """The quarter between streets i and i+1. Edges are ('r', radius) or ('d', depth)."""
    def corner(j,t,edge):
        return (circle if edge[0]=='r' else cross)(j,t,edge[1])
    west, east = width
    corners = [corner(i,west,far_edge),corner(i+1,-east,far_edge),
               corner(i+1,-east,near_edge),corner(i,west,near_edge)]
    if not any(seen(x,d,1.5) for x,d in corners):
        return
    sw, se, ne, nw = corners
    p, q = Plan(), Plan()
    pavement(q,corners)
    a, b, c, e = ((x+(sum(u for u,_ in corners)/4-x)*.16,d+(sum(v for _,v in corners)/4-d)*.16) for x,d in corners)
    q.move().face([(x,d,.045) for x,d in (a,b,c,e)],'Hof')
    q.done('Gravel')
    terrace(p,sw,se,**kind)
    terrace(p,ne,nw,**kind)
    terrace(p,se,ne,inset=(cap,cap),**kind)
    terrace(p,nw,sw,inset=(cap,cap),**kind)
    yard(p,corners,courts)
    p.done(name)


rondell = -41.1
for x,d,w,deep,a in ((0,rondell,3.9,3.9,0),(-9.6,-31.4,3.,3.6,0),(6.75,-24.9,1.3,1.5,0),(-16.3,-29.,4.,1.9,0),
                     (-16.6,-12.,3.,1.8,-1.),):
    plots.reserve(x,d,w,deep,a,fixed=True)

# The arcaded crescent keeps one eaves line all the way round the square.
crescent = 17.05
for i in range(-4,4):
    p = Plan()
    a, b = i*ray+asin(lane/crescent), (i+1)*ray-asin(lane/crescent)
    for j in range(3):
        t = a+(j+.5)*(b-a)/3
        x, d = crescent*sin(t), -crescent*cos(t)
        plots.reserve(x,d,1.,.95,t,fixed=True)
        house(p,x,d,crescent*(b-a)/3+.05,.98,.6,t,('f7dfa8','f3d596','f7dfa8')[j],'Naturschiefer' if i in (-1,0) else 'Ziegel rot',
              floors=2,rise=.33,dormers=2,chimneys=1)
    p.done('Zirkel • Arkadenhäuser')
for i in range(-4,4):
    axis = i in (-1,0)
    block('Innenstadt • Zirkel',i,('r',circle_road+.06),('d',kaiser[0]),courts=5 if axis else 11,
          h=(.8,1.02) if axis else (.76,1.),shop=axis)
for i in (-4,-3,-2,1,2,3):
    block('Innenstadt • Kaiserstraße',i,('d',kaiser[1]),('d',-35.8),h=(.84,1.14),floors=(3,4),shop=True,courts=14)
for i in (-3,-2,-1,0,1,2):
    block('Südstadt • Dächer',i,('d',-37.1),('d',-45.),h=(.8,1.05),courts=18)
    block('Südstadt • Dächer',i,('d',-46.3),('d',-56.),h=(.8,1.05),courts=8)
for i in (-8,-7,-6,-5):
    block('Weststadt',i,('r',circle_road+.06),('r',24.4),courts=9)
    block('Weststadt',i,('r',25.4),('r',31.),courts=3)
block('Oststadt',4,('r',24.4),('r',31.),courts=4)

group('12  •  Schlossplatz')
platz = Plan()
pavement(platz,[street(r,j*.5) for r,j in ((8.9,-8.4),(9.7,-6),(10.2,-4),(10.5,-2),(10.6,0),(10.5,2),(10.2,4),(9.7,6),(8.9,8.4))]
         +[(4.6,-3.2),(-4.6,-3.2)],.055,'Kies')
platz.done('Gravel')
for i in range(-4,5):
    ribbon('Allée',[street(garden,i),street(9.8,i)],.42 if i else .9,'Kies')
sheet('Allée',[ring(r,pi*.745,pi*1.255,48) for r in (15.55,15.95)],'Kies',.04)

group('13  •  Das Schloss')
salon = ('cool','smoke','cool','cool','curtain','smoke','honey','cool','amber')
look = Random(1752)


def window(p,x,z,w,h,*,arched=False,hood=0,out=0.):
    """A casement in white joinery. The wall face stands `out` in front of y = 0."""
    glass, here = look.choice(salon), p.at
    p.within(here,0,-out)
    b, y = .026, -.03
    if arched:
        spring = z+h-w/2
        archivolt(p,x,y,spring,w/2,w/2,b,.03,'Lisene',6)
        for s in (-1,1):
            p.block(x+s*(w+b)/2,-.015,(z+spring)/2,b,.03,spring-z,'Lisene')
        arch(p,x,-.008,z,w,h,w/2,glass,6)
    else:
        a, c = w/2, w/2+b
        outer = [(-c,-b),(c,-b),(c,h+b),(-c,h+b)]
        inner = [(-a,0),(a,0),(a,h),(-a,h)]
        vs = [(x+u,q,z+v) for path,q in ((outer,0),(outer,y),(inner,y),(inner,0)) for u,v in path]
        p.add(vs,[(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(3) for i in range(4)],'Lisene')
        quad(p,x,z,w,h,glass,-.008)
    quad(p,x,z,.014,h-(w*.1 if arched else 0),'Lisene',-.013)
    quad(p,x,z+.62*h,w,.014,'Lisene',-.014)
    p.block(x,-.03,z-b-.014,w+.09,.075,.028,'Sockel')
    if hood==1:
        p.block(x,-.035,z+h+b+.03,w+.1,.08,.026,'Lisene')
    elif hood==2:
        polygon(p,[(x-w/2-.06,z+h+b+.02),(x+w/2+.06,z+h+b+.02),(x,z+h+b+.105)],-.065,.065,'Lisene')
    p.at = here


def pilaster(p,x,z,h,w=.075,out=.04):
    p.block(x,-out/2,z+h/2,w,out,h,'Lisene')
    p.block(x,-out*.65,z+.03,w+.03,out*1.3,.06,'Lisene')
    p.block(x,-out*.75,z+h-.05,w+.035,out*1.5,.05,'Lisene')
    p.block(x,-out*.75,z+h-.012,w+.055,out*1.6,.024,'Lisene')


def column_order(p,x,y,z,h,r):
    lathe(p,x,y,[(z,r*1.4),(z+.03,r*1.35),(z+.045,r),(z+h*.4,r),(z+h-.07,r*.84),(z+h-.055,r*1.1),(z+h-.02,r*1.4),(z+h,r*1.4)],
          'Lisene',8)


def balustrade(p,x0,x1,y,z,h=.13,m='Lisene'):
    n = max(2,round((x1-x0)/.075))
    p.block((x0+x1)/2,y,z+.012,x1-x0,.045,.024,m)
    p.block((x0+x1)/2,y,z+h,x1-x0+.02,.05,.024,m)
    for i in range(n+1):
        wide = .05 if i%7==0 or i==n else .022
        p.block(x0+(x1-x0)*i/n,y,z+h/2,wide,wide,h,m)


def urn(p,x,y,z,h,m='Lisene'):
    lathe(p,x,y,[(z,.24*h),(z+.12*h,.2*h),(z+.22*h,.09*h),(z+.42*h,.27*h),(z+.66*h,.3*h),(z+.76*h,.16*h),(z+h,.02*h)],m,7)


def figure(p,x,y,z,h,m,turn=0.):
    """A draped statue with one arm raised."""
    lathe(p,x,y,[(z,.17*h),(z+.3*h,.13*h),(z+.55*h,.12*h),(z+.74*h,.15*h),(z+.81*h,.06*h),(z+.84*h,.075*h),
                 (z+.93*h,.085*h),(z+h,.03*h)],m,6)
    c, s = cos(turn), sin(turn)
    p.tube((x+.13*h*c,y+.13*h*s,z+.72*h),(x+.3*h*c,y+.3*h*s,z+.93*h),.035*h,m,n=4)
    p.tube((x-.13*h*c,y-.13*h*s,z+.72*h),(x-.2*h*c,y-.2*h*s,z+.42*h),.038*h,m,n=4)


def mansard(p,w,dep,eaves,knee,top,dormers,*,inset=.2,ends=True):
    """Slate roof with a steep lower slope. Dormers are x positions on the front."""
    W, D = w-2*inset*ends, dep-2*inset
    frieze(p,0,0,[(eaves,w+.1,dep+.1),(knee,W,D)],'Schiefer')
    frieze(p,0,0,[(knee-.02,W+.07,D+.07),(knee+.025,W+.06,D+.06)],'Dachkante')
    ridge = max(.1,W-D*.9) if ends else W
    frieze(p,0,0,[(knee+.02,W,D),(top,ridge,.06)],'Schiefer')
    p.block(0,0,top,ridge+.05,.07,.035,'Dachkante')
    for s in (-1,1):
        p.tube((s*(w+.1)/2,-(dep+.1)/2,eaves),(s*W/2,-D/2,knee),.018,'Dachkante',n=4)
        p.tube((s*W/2,-D/2,knee),(s*ridge/2,0,top),.018,'Dachkante',n=4)
    front = -(dep+.1)/2
    for x in dormers:
        z, h, y = eaves+.12*(knee-eaves), .6*(knee-eaves), front+.03
        p.block(x,y+.13,z+h*.42,.21,.26,h*.84,'Lisene')
        arch(p,x,y-.008,z+.04,.13,h*.86,.065,look.choice(salon),5)
        archivolt(p,x,y-.02,z+h*.8,.085,.075,.035,.3,'Schiefer',5)


def chimney(p,x,y,z,h):
    p.block(x,y,z+h/2,.13,.17,h,'Lisene')
    p.block(x,y,z+h,.17,.21,.03,'Sockel')
    p.block(x,y,z+h+.03,.08,.11,.05,'brick')


schloss = Plan()
half, front, rear, eaves = 3.22, -4.75, -2.45, 2.3
deep = rear-front
schloss.move(0,(front+rear)/2,.045)
corps = schloss.at
schloss.block(0,0,eaves/2,2*half,deep,eaves,'Schlossgelb')
schloss.block(0,0,.39,2*half+.03,deep+.03,.78,'Rustika')
schloss.block(0,0,.05,2*half+.1,deep+.1,.1,'Sockel')
schloss.block(0,0,.79,2*half+.07,deep+.07,.045,'Lisene')
frieze(schloss,0,0,[(eaves-.13,2*half+.05,deep+.05),(eaves-.05,2*half+.07,deep+.07),(eaves-.02,2*half+.17,deep+.17),
                    (eaves+.03,2*half+.19,deep+.19)],'Lisene')
bays = [s*(1.3+(i+.5)*.375) for s in (-1,1) for i in range(5)]
mansard(schloss,2*half,deep,eaves+.03,2.98,3.4,bays)
for s in (-1,1):
    for x in (1.55,2.7):
        chimney(schloss,s*x,.05,2.95,.56)
schloss.within(corps,0,-deep/2)
for x in bays:
    window(schloss,x,.2,.19,.46,arched=True,out=.016)
    window(schloss,x,.93,.19,.47,hood=2 if round(abs(x)*10)%2 else 1)
    window(schloss,x,1.67,.19,.34)
for s in (-1,1):
    for x in (half-.06,1.36):
        pilaster(schloss,s*x,.82,eaves-.95,.11)
# Five bays step forward under the pediment with the arms of Baden.
schloss.within(corps,0,-deep/2-.22)
schloss.block(0,.24,1.18,2.5,.5,2.36,'Schlossgelb')
schloss.block(0,.24,.39,2.53,.53,.78,'Rustika')
schloss.block(0,.24,.05,2.6,.6,.1,'Sockel')
schloss.block(0,.24,.79,2.57,.57,.045,'Lisene')
frieze(schloss,0,.24,[(2.2,2.56,.56),(2.28,2.6,.6),(2.31,2.72,.72),(2.37,2.74,.74)],'Lisene')
polygon(schloss,[(-1.37,2.37),(1.37,2.37),(0,2.98)],-.12,1.4,'Lisene')
polygon(schloss,[(-1.12,2.42),(1.12,2.42),(0,2.9)],-.128,.02,'Schlossgelb')
for s in (-1,1):
    schloss.tube((s*1.38,-.13,2.39),(0,-.13,3.),.032,'Lisene',n=4)
    schloss.add([(s*1.42,-.16,2.38),(0,-.16,3.02),(0,1.3,3.02),(s*1.42,1.3,2.38)],[(0,1,2,3) if s<0 else (3,2,1,0)],'Schiefer')
    # Two griffins hold the shield.
    schloss.tube((s*.17,-.15,2.47),(s*.33,-.15,2.6),.045,'Wappengold',.03,5)
    schloss.tube((s*.33,-.15,2.6),(s*.24,-.15,2.72),.035,'Wappengold',.02,5)
    schloss.tube((s*.3,-.15,2.53),(s*.62,-.15,2.46),.04,'Lisene',.012,5)
    urn(schloss,s*1.36,-.03,2.42,.3)
polygon(schloss,[(-.13,2.62),(-.11,2.48),(0,2.43),(.11,2.48),(.13,2.62),(.13,2.74),(-.13,2.74)],-.16,.04,'Wappengold')
polygon(schloss,[(-.035,2.47),(.035,2.45),(.1,2.7),(.04,2.72)],-.172,.02,'c8372c')
figure(schloss,0,-.02,3.02,.36,'Lisene',.4)
for i in range(5):
    x = (i-2)*.47
    window(schloss,x,.12,.24,.56,arched=True,out=.027)
    window(schloss,x,.9,.24,.66,arched=True,out=.012)
    window(schloss,x,1.76,.2,.3,out=.012)
for i in range(6):
    pilaster(schloss,(i-2.5)*.47,.82,1.4,.085,.055)
for x in (-.82,-.66,-.3,-.14,.14,.3,.66,.82):
    column_order(schloss,x,-.4,.02,.72,.036)
schloss.block(0,-.23,.785,1.86,.5,.09,'Lisene')
schloss.block(0,-.24,.025,2.1,.6,.05,'Sockel')
schloss.block(0,-.28,.01,2.3,.76,.03,'Sockel')
balustrade(schloss,-.9,.9,-.44,.83)
for s in (-1,1):
    schloss.block(s*.9,-.22,.9,.04,.44,.15,'Lisene')


def arm(s):
    """One of the two outstretched wings, from the hinge pavilion to its far end."""
    p, a = schloss, -s*pi/4
    x0, d0 = 3.78, -4.0
    # The hinge turns half of the angle.
    p.move(s*x0,d0,.045,a/2)
    home = p.at
    p.block(0,0,.97,1.5,1.75,1.94,'Schlossgelb')
    p.block(0,0,.36,1.53,1.78,.72,'Rustika')
    p.block(0,0,.73,1.56,1.81,.04,'Lisene')
    frieze(p,0,0,[(1.86,1.55,1.8),(1.93,1.58,1.83),(1.97,1.68,1.93)],'Lisene')
    mansard(p,1.5,1.75,1.97,2.6,2.92,(-.36,0,.36))
    p.within(home,0,-.875)
    for x in (-.4,0,.4):
        window(p,x,.18,.2,.42,arched=True,out=.016)
        window(p,x,.86,.2,.46,hood=1)
        window(p,x,1.5,.2,.24)
    for x in (-.68,.68):
        pilaster(p,x,.76,1.1,.09)
    # The long range has nine arches below and dormers in the slate.
    c, t = cos(a), sin(a)
    long, wide, tall = 3.0, 1.5, 1.46
    mid = .55+long/2
    p.move(s*(x0+mid*cos(pi/4)),d0-mid*sin(pi/4),.045,a)
    home = p.at
    p.block(0,0,tall/2,long+.3,wide,tall,'Schlossgelb')
    p.block(0,0,.36,long+.3,wide+.03,.72,'Rustika')
    p.block(0,0,.05,long+.3,wide+.1,.1,'Sockel')
    p.block(0,0,.73,long+.3,wide+.06,.04,'Lisene')
    frieze(p,0,0,[(tall-.1,long+.3,wide+.04),(tall-.03,long+.3,wide+.08),(tall+.01,long+.3,wide+.18)],'Lisene')
    xs = [(i-4)*long/9.2 for i in range(9)]
    mansard(p,long+.6,wide,tall+.01,1.98,2.28,xs[::2],ends=False)
    p.within(home,0,-wide/2)
    for i,x in enumerate(xs):
        window(p,x,.14,.2,.48,arched=True,out=.016)
        window(p,x,.87,.19,.42,hood=1)
        if i%3==0:
            pilaster(p,x-long/18.4,.76,.62,.07)
    for x in (-.8,.9):
        p.within(home,x,.1)
        chimney(p,0,0,1.95,.45)
    # The pavilion at the end looks back to the axis and out to the town.
    out = .55+long+.62
    p.move(s*(x0+out*cos(pi/4)),d0-out*sin(pi/4),.045,a)
    home = p.at
    p.block(0,0,.81,1.4,1.74,1.62,'Schlossgelb')
    p.block(0,0,.36,1.43,1.77,.72,'Rustika')
    p.block(0,0,.05,1.5,1.84,.1,'Sockel')
    p.block(0,0,.73,1.46,1.8,.04,'Lisene')
    frieze(p,0,0,[(1.52,1.44,1.78),(1.59,1.48,1.82),(1.63,1.58,1.92)],'Lisene')
    mansard(p,1.4,1.74,1.63,2.24,2.56,(-.3,.3))
    for turn,span,off in ((0,1.4,.87),(s*pi/2,1.74,.7)):
        p.within(home,0,0,0,turn)
        p.within(p.at,0,-off)
        for x in (-.4,0,.4):
            window(p,x*span/1.45,.14,.2,.48,arched=True,out=.016)
            window(p,x*span/1.45,.88,.2,.48,hood=2)
        for x in (-.5,.5):
            pilaster(p,x*(span-.1),.76,.78,.09)
    p.within(home)
    urn(p,0,0,2.56,.22,'Dachkante')


arm(1)
arm(-1)

# The octagonal tower stands behind the main block, tied to it by a narrow range.
schloss.move(0,-1.55,.045)
schloss.block(0,0,.85,.95,2.,1.7,'Schlossgelb')
frieze(schloss,0,0,[(1.66,1.1,2.),(1.72,1.12,2.),(2.05,.2,2.)],'Schiefer')
schloss.move(0,0,.045)
turm = schloss.at
r8 = 1/cos(pi/8)
lathe(schloss,0,0,[(0,.72*r8),(5.6,.68*r8)],'Schlossgelb',8,pi/8)
for z,r in ((2.5,.715),(3.5,.708),(4.5,.7),(5.36,.695)):
    lathe(schloss,0,0,[(z,r*r8),(z+.02,(r+.04)*r8),(z+.06,(r+.04)*r8),(z+.08,r*r8)],'Lisene',8,pi/8)
lathe(schloss,0,0,[(5.56,.7*r8),(5.66,.75*r8),(5.72,.86*r8),(5.8,.88*r8),(5.82,.6*r8)],'Lisene',8,pi/8)
lathe(schloss,0,0,[(5.8,.5*r8),(6.66,.49*r8)],'Schlossgelb',8,pi/8)
lathe(schloss,0,0,[(6.6,.5*r8),(6.66,.55*r8),(6.72,.62*r8),(6.77,.63*r8)],'Lisene',8,pi/8)
lathe(schloss,0,0,[(6.77,.62*r8),(6.86,.61*r8),(6.99,.56*r8),(7.13,.46*r8),(7.26,.33*r8),(7.35,.24*r8),(7.42,.21*r8)],'Schiefer',8,pi/8)
lathe(schloss,0,0,[(7.4,.23*r8),(7.45,.24*r8)],'Lisene',8,pi/8)
lathe(schloss,0,0,[(7.45,.13*r8),(7.86,.13*r8)],'honey',8,pi/8)
lathe(schloss,0,0,[(7.84,.22*r8),(7.89,.23*r8)],'Lisene',8,pi/8)
lathe(schloss,0,0,[(7.89,.22*r8),(7.98,.2*r8),(8.08,.12*r8),(8.16,.05*r8)],'Schiefer',8,pi/8)
lathe(schloss,0,0,[(8.15,.02),(8.19,.055),(8.24,.055),(8.28,.02)],'Wappengold',8)
schloss.tube((0,0,8.26),(0,0,9.05),.014,'Dachkante',.009,5)
for j in range(8):
    b = j*pi/4
    c, s = cos(b+pi/8), sin(b+pi/8)
    # White corner strips, posts of the lantern and ribs over the dome.
    schloss.within(turm,0,0,0,b+pi/8)
    for z0,z1,q,w in ((0,5.58,.7,.12),(5.8,6.62,.5,.075)):
        schloss.block(q*r8-.012,0,(z0+z1)/2,.045,w,z1-z0,'Lisene')
    schloss.block(.2*r8,0,7.64,.045,.045,.4,'Lisene')
    path = [(.63,6.77),(.57,6.99),(.47,7.13),(.34,7.26),(.25,7.35)]
    for (u,z0),(v,z1) in zip(path,path[1:]):
        schloss.tube((u*r8,0,z0),(v*r8,0,z1),.016,'Dachkante',n=4)
    schloss.within(turm,0,0,0,b)
    if not facing(schloss,0):
        continue
    schloss.within(schloss.at,0,-.695)
    for z in (2.72,3.76,4.72):
        window(schloss,0,z,.2,.42,hood=1)
    schloss.within(turm,0,0,0,b)
    schloss.within(schloss.at,0,-.5)
    window(schloss,0,5.98,.2,.5,arched=True)
    schloss.within(turm,0,0,0,b)
    balustrade(schloss,-.34,.34,-.83,5.8,.17)
schloss.done('Schloss')
flag = tricolour('Badische Fahne',0,0,9.05,.62,('f6c52c','c22f2b','f6c52c'),-.3)
flag['breeze'] = 1.

group('14  •  Marktplatz')
markt = Plan()
pavement(markt,[cross(-1,lane,-35.8),cross(1,-lane,-35.8),cross(1,-lane,kaiser[1]),cross(-1,lane,kaiser[1])],.03,'Marktpflaster')
markt.move().face([(x,d,.02) for x,d in ((-26,kaiser[1]+.12),(26,kaiser[1]+.12),(26,kaiser[0]-.12),(-26,kaiser[0]-.12))],'Marktpflaster')
lathe(markt,0,rondell,[(.03,2.2),(.062,2.2)],'Marktpflaster',40)
lathe(markt,0,rondell,[(.06,1.0),(.09,1.0)],'Rasen',24)
markt.done('Gravel')
rails = Plan()
for d in (kaiser[0]-.5,kaiser[0]-.66,kaiser[0]-.94,kaiser[0]-1.1):
    rails.block(0,d,.03,52,.022,.02,'iron')
rails.done('Straßenbahn • Gleise')

markt = Plan()
markt.move(0,-30.3,.04)
for w,h,z in ((1.5,.05,.02),(1.34,.05,.07)):
    markt.block(0,0,z,w,w,h,'Sockel')
frieze(markt,0,0,[(.09,1.16,1.16),(.2,1.16,1.16),(.21,1.08,1.08),(1.36,.03,.03)],'Rotsandstein')
quad(markt,0,.3,.2,.13,'Sockel',-.5)
# Grand Duke Ludwig watches over the southern half of the square.
markt.move(0,-34.3,.04)
lathe(markt,0,0,[(0,.6),(.13,.6),(.15,.56)],'Sockel',16)
lathe(markt,0,0,[(.1,.13),(.5,.11),(.52,.17),(.56,.17)],'Rotsandstein',8)
figure(markt,0,0,.56,.5,'Sockel',-.6)
# The constitutional column stands in the round square on the way to the station.
markt.move(0,rondell,.09)
lathe(markt,0,0,[(0,.62),(.1,.62),(.11,.56)],'Sockel',20)
frieze(markt,0,0,[(.1,.42,.42),(.46,.38,.38),(.48,.46,.46),(.53,.46,.46),(.54,.27,.27),(1.75,.15,.15),(1.9,.01,.01)],'Rotsandstein')
for s in (-1,1):
    markt.block(s*.36,0,.2,.2,.14,.2,'Bronze')
markt.done('Marktplatz • Pyramide und Brunnen')
nass = [xyz(.55*cos(j*pi/10),-34.3+.55*sin(j*pi/10),.175) for j in range(20)]
mesh('Mirror pool',nass,[tuple(range(20))],'Fjord')

for s in (-1,1):
    # Weinbrenner gave both sides of the square the same arcaded fronts.
    p = Plan()
    plots.reserve(s*3.98,-29.35,1.7,2.9,0,fixed=True)
    house(p,s*3.98,-29.35,1.7,2.8,1.,0,'f7dfa8','Naturschiefer',floors=3,rise=.32,style='hip',dormers=2,shop=True,chimneys=2)
    p.done('Marktplatz • Arkadenhäuser')

kirche = Plan()
kirche.move(0,-33.1,.04)
home = kirche.at
x0, x1, side, h = 2.95, 5.05, .86, 1.5
kirche.block((x0+x1)/2,0,h/2,x1-x0,2*side,h,'Putz')
kirche.block((2.2+x1)/2,0,.07,x1-2.2+.1,2*side+.14,.14,'Sockel')
frieze(kirche,(2.2+x1)/2,0,[(h-.24,x1-2.2+.02,2*side+.02),(h-.06,x1-2.2+.04,2*side+.04),(h-.02,x1-2.2+.14,2*side+.14),(h+.04,x1-2.2+.16,2*side+.16)],'Lisene')
kirche.add([(u,v*(side+.1),z) for u in (2.12,x1+.05) for v,z in ((-1,h+.03),(1,h+.03),(0,h+.58))],[(0,2,1),(3,4,5),(1,2,5,4),(0,3,5,2)],'Lisene')
kirche.add([(u,v*(side+.13),z) for u in (2.08,x1+.07) for v,z in ((-1,h+.05),(1,h+.05),(0,h+.63))],[(0,3,5,2),(2,5,4,1)],'Naturschiefer')
for j in range(6):
    column_order(kirche,2.3,(j-2.5)*.31,.14,1.14,.066)
for s in (-1,1):
    column_order(kirche,2.62,s*.775,.14,1.14,.066)
for j in range(3):
    kirche.block(2.1-.07*j,0,.12-.045*j,.22,2*side+.1,.045,'Sockel')
kirche.within(home,(x0+x1)/2,-side)
for i in range(6):
    window(kirche,(i-2.5)*.345,.28,.13,.24)
    window(kirche,(i-2.5)*.345,.68,.16,.46,arched=True)
# The tower rises in steps to a copper pyramid with the gilded angel of peace.
kirche.within(home,5.45,0)
helm = kirche.at
for z,top,w in ((0,2.45,.86),(2.45,3.5,.74),(3.5,4.05,.58)):
    kirche.block(0,0,(z+top)/2,w,w,top-z,'Putz')
    frieze(kirche,0,0,[(top-.1,w+.03,w+.03),(top-.03,w+.05,w+.05),(top,w+.17,w+.17),(top+.05,w+.18,w+.18)],'Lisene')
frieze(kirche,0,0,[(4.1,.62,.62),(4.2,.52,.52),(4.98,.03,.03)],'Kupfer')
lathe(kirche,0,0,[(4.95,.02),(4.99,.045),(5.04,.02)],'Wappengold',7)
figure(kirche,0,0,5.03,.34,'Wappengold',.2)
for s in (-1,1):
    kirche.add([(s*.03,.03,5.2),(s*.17,.06,5.36),(s*.13,.06,5.14)],[(0,1,2)],'Wappengold')
for turn in (0,-pi/2):
    kirche.within(helm,0,0,0,turn)
    kirche.within(kirche.at,0,-.37)
    window(kirche,0,2.62,.26,.68,arched=True)
    for s in (-1,1):
        pilaster(kirche,s*.3,2.5,.9,.09,.05)
    kirche.within(helm,0,0,0,turn)
    kirche.within(kirche.at,0,-.29)
    kirche.tube((0,.01,3.78),(0,-.02,3.78),.15,'Lisene',n=12)
    kirche.tube((0,0,3.78),(0,-.03,3.78),.125,'opal',n=12)
    kirche.within(helm,0,0,0,turn)
    kirche.within(kirche.at,0,-.43)
    window(kirche,0,.5,.18,.4,arched=True)
    window(kirche,0,1.5,.18,.5,arched=True)
kirche.done('Stadtkirche')
plots.reserve(3.95,-33.1,3.8,1.9,0,fixed=True)
p = Plan()
house(p,3.7,-34.75,2.3,.8,.62,0,'f7dfa8','Naturschiefer',floors=2,rise=.24,style='hip',dormers=0)
house(p,3.7,-31.35,2.3,.7,.66,0,'f7dfa8','Naturschiefer',floors=2,rise=.24,style='hip',dormers=0)
p.done('Stadtkirche • Seitenflügel')

rathaus = Plan()
house(rathaus,-3.35,-33.3,1.9,4.1,1.22,0,'f6d594','Naturschiefer',floors=3,rise=.42,style='hip',dormers=3,chimneys=2)
rathaus.move(0,-33.3,.04,pi/2)
home = rathaus.at
# Local x runs north. The front with its loggia looks east across the square.
rathaus.block(0,2.28,.24,1.7,.4,.48,'Sockel')
for j in range(4):
    column_order(rathaus,(j-1.5)*.42,2.14,.48,.7,.055)
frieze(rathaus,0,2.28,[(1.18,1.7,.4),(1.3,1.72,.42),(1.33,1.84,.54),(1.37,1.86,.56)],'Lisene')
polygon(rathaus,[(-.9,1.37),(.9,1.37),(0,1.68)],2.0,.12,'Lisene')
rathaus.add([(u*.96,y,z) for y in (1.98,3.) for u,z in ((-1,1.36),(1,1.36),(0,1.72))],[(0,2,5,3),(2,1,4,5)],'Naturschiefer')
rathaus.within(home,0,4.85)
turm2 = rathaus.at
for z,top,w in ((0,2.5,.66),(2.5,3.1,.54)):
    rathaus.block(0,0,(z+top)/2,w,w,top-z,'f6d594')
    frieze(rathaus,0,0,[(top-.05,w+.02,w+.02),(top,w+.16,w+.16),(top+.05,w+.17,w+.17)],'Lisene')
frieze(rathaus,0,0,[(3.15,.6,.6),(3.4,.2,.2)],'Kupfer')
figure(rathaus,0,0,3.4,.32,'Wappengold',1.)
for turn in (-pi/2,0):
    rathaus.within(turm2,0,0,0,turn)
    rathaus.within(rathaus.at,0,-.33)
    balustrade(rathaus,-.36,.36,-.05,2.55,.11)
    for z in (.6,1.3,1.95):
        window(rathaus,0,z,.16,.34)
    rathaus.within(turm2,0,0,0,turn)
    rathaus.within(rathaus.at,0,-.27)
    rathaus.tube((0,.01,2.84),(0,-.03,2.84),.13,'opal',n=12)
rathaus.done('Rathaus')
plots.reserve(-3.7,-33.3,3.2,4.3,0,fixed=True)

# Round square: four curved corners.
p = Plan()
for a in (pi/4,3*pi/4,-pi/4,-3*pi/4):
    for t in (-.27,.27):
        b = a+t
        house(p,2.95*sin(b),rondell-2.95*cos(b),1.55,.95,1.0,b+pi,'f3d596','Naturschiefer',floors=3,rise=.36,style='mansard',dormers=2)
p.done('Rondellplatz')

group('15  •  Türme der Innenstadt')
stephan = Plan()
stephan.move(-9.6,-31.6,.03)
stephan.block(0,0,.62,2.5,2.5,1.24,'Putz')
frieze(stephan,0,0,[(1.16,2.52,2.52),(1.24,2.62,2.62),(1.3,2.64,2.64)],'Lisene')
stephan.block(0,-1.45,.55,1.5,.5,1.1,'Putz')
stephan.add([(u*.825,-1.45+v*.35,z) for v in (-1,1) for u,z in ((-1,1.1),(1,1.1),(0,1.46))],[(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],'Lisene')
for j in range(4):
    column_order(stephan,(j-1.5)*.38,-1.77,.05,1.02,.06)
lathe(stephan,0,0,[(1.3,1.2),(1.62,1.2),(1.64,1.27),(1.7,1.27)],'Putz',28)
lathe(stephan,0,0,[(1.7,1.24),(1.95,1.16),(2.2,.98),(2.4,.7),(2.5,.42),(2.54,.3)],'Kupfer',28)
lathe(stephan,0,0,[(2.5,.27),(2.7,.27),(2.72,.33),(2.76,.3),(2.86,.12),(2.9,.02)],'Kupfer',14)
stephan.move(-9.6,-29.75,.03)
stephan.block(0,0,1.35,.72,.72,2.7,'Putz')
frieze(stephan,0,0,[(2.6,.74,.74),(2.68,.86,.86),(2.74,.86,.86)],'Lisene')
stephan.block(0,0,3.05,.56,.56,.7,'Putz')
frieze(stephan,0,0,[(3.36,.58,.58),(3.4,.7,.7),(3.45,.7,.7),(3.5,.58,.58),(3.95,.03,.03)],'Kupfer')
stephan.within(stephan.at,0,-.28)
window(stephan,0,2.84,.2,.44,arched=True)
stephan.done('St. Stephan')

klein = Plan()
klein.move(6.75,-24.7,.03)
klein.block(0,.2,.5,1.,1.2,1.,'Putz')
frieze(klein,0,.2,[(1.,1.1,1.3),(1.42,.1,1.3)],'Naturschiefer')
klein.block(0,-.5,.85,.52,.42,1.7,'Rotsandstein')
frieze(klein,0,-.5,[(1.66,.54,.44),(1.7,.64,.56),(1.75,.64,.56)],'Lisene')
klein.block(0,-.5,1.95,.38,.36,.42,'Putz')
lathe(klein,0,-.5,[(2.14,.31),(2.24,.29),(2.36,.18),(2.44,.09),(2.52,.12),(2.62,.12),(2.72,.05),(3.1,.008)],'Naturschiefer',8,pi/8)
klein.within(klein.at,0,-.71)
window(klein,0,.7,.16,.4,arched=True)
window(klein,0,1.8,.14,.28,arched=True)
klein.done('Kleine Kirche')

post = Plan()
house(post,-16.3,-29.,3.6,1.7,1.3,0,'eacb9d','Kupfer',floors=3,rise=.5,style='mansard',dormers=5,shop=True,chimneys=0)
for x in (-17.95,-14.65):
    post.move(x,-29.75,.03)
    lathe(post,0,0,[(0,.4),(1.55,.4),(1.58,.47),(1.63,.47)],'eacb9d',10)
    lathe(post,0,0,[(1.63,.44),(1.8,.42),(1.98,.32),(2.1,.16),(2.16,.09),(2.3,.09),(2.34,.12),(2.5,.01)],'Kupfer',10)
post.done('Postgalerie')

group('16  •  Gärten und Campus')


def modern(p,u,v,w,deep,h,a,wall,floors,*,level=.03,glass=('cool','cool','smoke','cool','honey','curtain','amber'),plant=True):
    """A flat-roofed building with bands of windows."""
    if not seen(u,v,1.):
        return
    p.grow(u,v,a,level)
    home, s = p.at, h/floors
    p.block(0,0,h/2,w,deep,h,wall)
    p.block(0,0,h+.02,w+.03,deep+.03,.05,'Lisene')
    p.block(0,0,h+.05,w-.08,deep-.08,.02,'zinc')
    if plant:
        p.block(.18*w,.05*deep,h+.14,.3*w,.45*deep,.2,'zinc')
    for side in range(4):
        p.within(home,0,0,0,side*pi/2)
        if not facing(p,0):
            continue
        span, off = (deep,w/2) if side%2 else (w,deep/2)
        n = max(2,round(span/.34))
        for j in range(floors):
            for i in range(n):
                quad(p,((i+.5)/n-.5)*span*.96,(j+.3)*s,span*.96/n-.02,.5*s,rng.choice(glass),-off-.012)
    p.within(home)


def shell(p,u,v,w,deep,h,a):
    """A glasshouse with white ribs under a curved roof."""
    p.grow(u,v,a,.03)
    path = [(-deep/2,0),(-deep/2,.55*h)]+[(-deep/2*cos(t*pi/10),.55*h+.45*h*sin(t*pi/10)) for t in range(1,10)]+[(deep/2,.55*h),(deep/2,0)]
    n = max(3,round(w/.24))
    for (y0,z0),(y1,z1) in zip(path,path[1:]):
        for i in range(n):
            x = (i/n-.5)*w
            p.face([(x+.012,y0,z0),(x+w/n-.012,y0,z0),(x+w/n-.012,y1,z1),(x+.012,y1,z1)],'Glashaus' if (i+round(9*y0))%5 else 'curtain')
    for i in range(n+1):
        x = (i/n-.5)*w
        for (y0,z0),(y1,z1) in zip(path,path[1:]):
            p.tube((x,y0,z0),(x,y1,z1),.014,'Lisene',n=4)
    for s in (-1,1):
        p.face([(s*w/2,y,z) for y,z in path][::s],'Glashaus')
    p.block(0,0,h+.02,w,.05,.03,'Lisene')


sheet('Continuous park',[ring(r,pi/2,pi*.75-.03,24) for r in (circle_road+.08,22,25,28,33)],'Wiese',.022)
campus = Plan()
for u,v,w,deep,h,a,wall,floors in ((20.3,-1.9,2.5,.72,2.9,-.1,'f3efe6',11),(16.4,-11.6,2.1,1.7,1.05,.85,'e7d9c4',4),
        (17.6,-7.5,1.35,1.25,1.9,.42,'d8a877',8),(20.,-9.4,2.3,.8,1.0,.5,'e9e4da',4),(21.6,-5.,.95,.95,2.15,.2,'d9dde0',8),
        (19.6,-4.7,1.9,1.1,.55,.18,'efe2cc',2),(17.4,-3.6,1.,1.8,.95,.2,'e4c9a0',4),(18.9,-13.6,2.4,.8,1.15,.75,'ead8bd',4),
        (23.,-8.,1.,2.4,1.1,.4,'e6e0d4',5),(23.4,-2.1,1.2,1.2,1.4,.1,'e9d2ae',6),(22.4,-12.2,2.,.9,.95,.6,'dfe2e2',4),
        (15.1,-14.6,1.7,.8,1.05,.9,'f0d7a4',4)):
    plots.reserve(u,v,w+.2,deep+.2,a,fixed=True)
    modern(campus,u,v,w,deep,h,a,wall,floors)
campus.done('KIT • Campus Süd')

bernhard = Plan()
bernhard.grow(19.7,-15.6,.5,.03)
bernhard.block(.75,0,.7,1.7,.95,1.4,'Rotsandstein')
bernhard.add([(u,v*.5,z) for u in (-.1,1.62) for v,z in ((-1,1.38),(1,1.38),(0,2.05))],[(0,2,1),(3,4,5),(1,2,5,4),(0,3,5,2)],'Naturschiefer')
bernhard.block(-.35,0,1.25,.66,.66,2.5,'Rotsandstein')
bernhard.block(-.35,0,2.85,.54,.54,.8,'Rotsandstein')
for s in (-1,1):
    for t in (-1,1):
        lathe(bernhard,-.35+s*.3,t*.3,[(2.4,.07),(3.1,.06),(3.45,.005)],'Rotsandstein',4,pi/4)
lathe(bernhard,-.35,0,[(3.2,.31),(3.3,.29),(5.1,.012)],'Naturschiefer',8,pi/8)
bernhard.within(bernhard.at,-.35,-.28)
window(bernhard,0,2.55,.17,.55,arched=True)
bernhard.done('St. Bernhard')
plots.reserve(20.,-15.5,2.6,1.4,.5,fixed=True)

# Constitutional court: glass cubes on a raised frame, tied by a corridor.
gericht = Plan()
for u,v,w,h in ((-12.9,-4.4,1.75,1.),(-10.9,-2.7,1.3,.72),(-14.9,-2.8,1.4,.78),(-12.8,-1.2,1.2,.66),(-10.6,-5.4,1.2,.7)):
    plots.reserve(u,v,w+.3,w+.3,0,fixed=True)
    gericht.move(u,v,.03)
    home = gericht.at
    gericht.block(0,0,.05,w-.1,w-.1,.1,'Sockel')
    gericht.block(0,0,h/2+.05,w-.14,w-.14,h-.1,'Dachkante')
    gericht.block(0,0,h+.02,w+.1,w+.1,.07,'Lisene')
    gericht.block(0,0,h*.52,w+.02,w+.02,.05,'Lisene')
    gericht.block(0,0,h+.11,w*.5,w*.5,.12,'cool')
    gericht.block(0,0,h+.18,w*.55,w*.55,.03,'Lisene')
    for i in range(6):
        for s in (-1,1):
            t = (i-2.5)*w/5.2
            gericht.block(t,s*(w/2-.04),h/2,.03,.03,h,'Laterne')
            gericht.block(s*(w/2-.04),t,h/2,.03,.03,h,'Laterne')
    for i in range(5):
        for z in (.12,.6):
            quad(gericht,(i-2)*w/5.2,z*h,w/5.2-.05,.34*h,rng.choice(('honey','cool','Glashaus','amber','cool')),-w/2+.055)
for (u,v),(x,d) in (((-12.9,-4.4),(-10.9,-2.7)),((-12.9,-4.4),(-14.9,-2.8)),((-12.8,-1.2),(-10.9,-2.7)),((-12.9,-4.4),(-10.6,-5.4))):
    a = atan2(d-v,x-u)
    gericht.move((u+x)/2,(v+d)/2,.03,a).block(0,0,.3,hypot(x-u,d-v)-1.2,.24,.16,'cool')
    gericht.block(0,0,.4,hypot(x-u,d-v)-1.2,.3,.04,'Lisene')
gericht.done('Bundesverfassungsgericht')

# Orangery and winter garden along the wall of the botanical garden.
orangerie = Plan()
orangerie.move(-12.3,-8.6,.03,.62)
home = orangerie.at
plots.reserve(-12.3,-8.6,5.2,1.3,.62,fixed=True)
orangerie.block(0,0,.4,4.6,.8,.8,'e9b777')
orangerie.block(0,0,.82,4.7,.9,.06,'Rotsandstein')
frieze(orangerie,0,0,[(.85,4.66,.86),(1.08,4.4,.1)],'Kupfer')
orangerie.block(0,-.06,.55,1.15,1.05,1.1,'e9b777')
orangerie.block(0,-.06,1.12,1.25,1.15,.07,'Rotsandstein')
lathe(orangerie,0,-.06,[(1.14,.5),(1.3,.5),(1.33,.54),(1.42,.5),(1.62,.36),(1.74,.16),(1.78,.08),(1.9,.08),(2.0,.01)],'Kupfer',16)
orangerie.within(home,0,-.4)
for i in range(11):
    if abs(i-5)>1:
        window(orangerie,(i-5)*.4,.1,.24,.56,arched=True)
orangerie.within(home,0,-.585)
for i in range(3):
    window(orangerie,(i-1)*.34,.1,.23,.78,arched=True)
orangerie.done('Botanischer Garten • Orangerie')
glas = Plan()
for u,v,w in ((-10.2,-9.9,1.5),(-9.5,-8.7,1.1),(-13.4,-11.,1.7)):
    plots.reserve(u,v,w+.2,.9,.62,fixed=True)
    shell(glas,u,v,w,.7,.62,.62)
glas.done('Botanischer Garten • Gewächshäuser')

kunst = Plan()
house(kunst,-16.6,-12.,2.7,1.4,1.1,-1.0+pi/2,'e7ad6f','Naturschiefer',floors=2,rise=.38,style='hip',dormers=0,chimneys=0,trim='Rotsandstein')
kunst.done('Staatliche Kunsthalle')

marstall = Plan()
for r in (11.6,13.9):
    u, v = r*sin(1.02), -r*cos(1.02)
    plots.reserve(u,v,4.6,1.1,1.02,fixed=True)
    house(marstall,u,v,4.3,.85,.62,1.02,'f6d890','Ziegel rot',floors=2,rise=.34,style='hip',dormers=5,chimneys=2)
marstall.done('Marstall')

group('17  •  Schlossgarten')
see = [(-3.3+3.1*cos(t)*(1+.16*sin(2*t+.6)+.08*cos(3*t)),11.7+1.75*sin(t)*(1+.2*cos(2*t)+.1*sin(3*t+1))) for t in (j*pi/24 for j in range(48))]
mitte_see = (-3.3,11.7)
for name,m,shares,h in (('Bank','Kies',(.6,1.09),.03),('Mirror pool','Fjord',(.02,.25,.5,.75,1.),.045)):
    sheet(name,[[(mitte_see[0]+(u-mitte_see[0])*q,mitte_see[1]+(v-mitte_see[1])*q) for u,v in (see+see[:1])[::-1]] for q in shares],m,h)
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .01
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .09
wege = [winding(path) for path in ([(-15.6,4.5),(-11,7.4),(-7.6,8.6),(-3,8.6),(1,9.4),(5,11.4),(8,14.4),(9.4,14.8)],
        [(-9.4,14.8),(-7.4,14.6),(-3.5,14.4),(0,13.),(3.2,9.4),(8,7.2),(12.2,6.6),(16,4.6)],
        [(-16.6,2.),(-12.6,3.),(-9.4,1.6),(-8.2,-1.4),(-9.,-5.6)],[(16.6,2.),(12.6,3.),(9.4,1.6),(8.2,-1.4),(9.,-5.6)])]
for path in wege:
    ribbon('Allée',path,.26,'Kies',.052)
# A line of blue tiles leads from the tower to the ceramics works at the edge of the wood.
ribbon('Majolika • Blauer Strahl',[ride(r,-3) for r in (3,8,12,garden+.1)],.075,'Steg',.066)
bahn = winding([(3.6,9.4),(5.4,7.),(9.4,5.4),(12.8,6.6),(13.2,9.6),(10.6,12.6),(7.4,13.),(4.6,12.)],True,9)
ribbon('Schlossgartenbahn • Bettung',bahn,.24,'Trottoir',.06,True)
ribbon('Schlossgartenbahn • Gleis',bahn,.1,'8a7468',.075,True)

# Majolika works at the end of the tiles, and the pheasantry with its twin pavilions.
majolika = Plan()
for x,d,w,deep,h,a in ((*ride(16.5,-3.),1.9,.6,.5,.58),(*ride(15.7,-3.42),.9,.55,.42,.58)):
    plots.reserve(x,d,w+.2,deep+.3,a,fixed=True)
    majolika.grow(x,d,a,.02)
    majolika.block(0,0,h/2,w,deep,h,'efd2a2')
    frieze(majolika,0,0,[(h,w+.06,deep+.1),(h+.26,w+.04,.03)],'Ziegel rot')
    for i in range(round(w/.22)):
        quad(majolika,(i+.5)*.22-w/2,.4*h,.1,.36*h,look.choice(('cool','honey','smoke')),-deep/2-.01)
majolika.grow(*ride(16.8,-3.2),0,.02)
lathe(majolika,0,0,[(0,.09),(1.05,.055),(1.07,.08),(1.12,.08)],'brick',8)
for s in (-1,1):
    x, d = 8.6+s*.95, 9.5
    plots.reserve(x,d,1.2,1.,0,fixed=True)
    majolika.grow(x,d,0,.02)
    majolika.block(0,0,.25,.8,.6,.5,'f6d890')
    majolika.block(0,0,.51,.88,.68,.03,'Lisene')
    frieze(majolika,0,0,[(.52,.9,.7),(.72,.62,.42),(.92,.1,.06)],'Naturschiefer')
    for q in (-.25,0,.25):
        quad(majolika,q,.08,.13,.3,look.choice(('cool','honey')),-.312)
majolika.done('Majolika und Fasanenschlösschen')
x, d, z = lay(-4.2,11.9,.05)
fontäne = Plan()
fontäne.move(x,d,z,0,size(11.9))
lathe(fontäne,0,0,[(0,.05),(.8,.03),(1.3,.005)],'Foam',6)
lathe(fontäne,0,0,[(0,.26),(.02,.2),(.09,.07),(.34,.03)],'Foam',11)
fontäne.done('See • Fontäne')

group('18  •  Bäume im Park')


def lawn(u,v,m):
    """Open ground for a tree with a crown of radius m inside the great circle."""
    r, a = hypot(u,v), abs(u)
    if r>garden-.2-m or (r<11.4 and (a+v+.2)/1.414<1.3+m) or (v<0 and a<-v*1.02+.3):
        return False
    if (a<4.8+m and -5.4<v<-1.) or (a<1.5+m and v>-2.6):
        return False
    if ((u-mitte_see[0])/(3.9+m))**2+((v-mitte_see[1])/(2.6+m))**2<1:
        return False
    if any(abs(u*cos(i*ray)-v*sin(i*ray))<.17+.55*m for i in range(-8,9)):
        return False
    return min(hypot(u-x,v-y) for w in (*wege,bahn) for x,y in w)>.2+.6*m and plots.fits(u,v,1.5*m,1.5*m)


look = Random(1967)
park = Grove('Crown clusters • Schlossgarten')
count = 0
for _ in range(9000):
    a, r = look.uniform(-2.36,2.36), garden*sqrt(look.random())
    u, v = r*sin(a), r*cos(a)
    m = look.uniform(.36,.58)
    thick = sin(.83*u+.4*v+.6)+cos(.9*v-.5*u+1.1)
    if thick<(1.0 if r<9 else .35 if r<13.4 else -.5) or not lawn(u,v,m):
        continue
    plots.reserve(u,v,1.3*m,1.3*m)
    h = m*look.uniform(2.,2.5)
    park.tree(u,v,h,m,n=round(420+320*m),tones=look.choice(((1,1,2,2,3),(1,2,2,3,3),(1,1,1,2,5),(2,3,3,4,4),(1,2,2,2,3))))
    count += 1
    if count>=250:
        break
park.done()

campusgrün = Grove('Crown clusters • Campus')
for _ in range(900):
    a, r = look.uniform(pi/2-.05,pi*.76), look.uniform(circle_road+.5,29)
    u, v = r*sin(a), r*cos(a)
    m = look.uniform(.3,.46)
    if seen(u,v) and plots.fits(u,v,1.9*m,1.9*m):
        plots.reserve(u,v,1.7*m,1.7*m)
        campusgrün.tree(u,v,m*2.2,m,n=360)
campusgrün.done()

linden = Grove('Lime trees • Schlossplatz',.3)
for i in range(-4,4):
    for t in (.24,.5,.76):
        linden.tree(*street(14.5,i+t),.74,.29,n=380,tones=(1,2,2,3),square=True,trunk=.36)
for s in (-1,1):
    for r in (11.7,12.7,13.7,14.7):
        linden.tree(s*.98,-r,.52,.2,n=210,tones=(1,1,2),square=True,trunk=.3)
linden.done()

group('19  •  Ehrenhof und Brunnen')
hof = Plan()
for s in (-1,1):
    hof.move(s*3.3,-8.15,.06)
    lathe(hof,0,0,[(0,1.5),(.02,1.5)],'Rasen',32)
    lathe(hof,0,0,[(.01,.98),(.03,.98)],'Kies',32)
    # The bowl has a rounded sandstone rim around the water.
    rim = [[(q*cos(j*pi/16),q*sin(j*pi/16),z) for j in range(32)] for z,q in ((0,.74),(.13,.76),(.17,.73),(.16,.66),(.08,.65))]
    rings(hof,rim,'Sockel',False)
    lathe(hof,0,0,[(.02,.2),(.2,.13),(.26,.24),(.3,.25)],'Lisene',12)
    lathe(hof,0,0,[(.28,.035),(.8,.02),(1.02,.004)],'Foam',6)
    for j in range(10):
        c, t = cos(j*pi/5), sin(j*pi/5)
        for (q0,z0),(q1,z1) in (((.6,.12),(.44,.42)),((.44,.42),(.24,.34))):
            hof.tube((q0*c,q0*t,z0),(q1*c,q1*t,z1),.011,'Foam',.007,4)
    mesh('Mirror pool',[xyz(s*3.3+.7*cos(j*pi/16),-8.15+.7*sin(j*pi/16),.17) for j in range(32)],[tuple(range(32))],'Fjord')
# Charles Frederick, elector and first grand duke, with the four circles of his land.
hof.move(0,-9.,.06)
lathe(hof,0,0,[(0,.92),(.02,.92)],'Rasen',28)
for w,z in ((.86,.05),(.74,.1),(.62,.15)):
    hof.block(0,0,z-.02,w,w,.05,'Sockel')
frieze(hof,0,0,[(.17,.42,.42),(.22,.36,.36),(.62,.32,.32),(.65,.42,.42),(.69,.42,.42)],'Rotsandstein')
figure(hof,0,0,.69,.56,'Bronze',-1.1)
for a in range(4):
    figure(hof,.29*cos(a*pi/2+pi/4),.29*sin(a*pi/2+pi/4),.17,.3,'Bronze',a*pi/2)
for j in range(-7,8):
    if j%2:
        hof.move(*street(10.95,j*.52),.04)
        hof.block(0,0,.13,.17,.17,.26,'Lisene')
        hof.block(0,0,.27,.21,.21,.03,'Lisene')
        figure(hof,0,0,.28,.36,'Lisene',j*1.3)
hof.done('Ehrenhof • Brunnen und Denkmal')

blüten = Batch(['e0482f','f6c832','f8efdf','c93b57','557d35','719940'])


def bed(points,width,tones,per=70,h=.05,level=.045):
    """Flowers along a line, as small tilted petals over green."""
    for (a,b),(c,e) in zip(points,points[1:]):
        long = hypot(c-a,e-b)
        for _ in range(round(per*long)):
            t, w = look.random(), look.uniform(-.5,.5)*width
            u, v = a+(c-a)*t-(e-b)/long*w, b+(e-b)*t+(c-a)/long*w
            x, d, z = lay(u,v,level+look.uniform(.4,1.)*h)
            q, turn = look.uniform(.022,.036)*size(v), look.uniform(0,pi)
            tilt = look.uniform(-.5,.5)*q
            c1, s1 = q*cos(turn), q*sin(turn)
            blüten.face([xyz(x+c1,d+s1,z+tilt),xyz(x-s1,d+c1,z-tilt),xyz(x-c1,d-s1,z+tilt),xyz(x+s1,d-c1,z-tilt)],look.choice(tones))


for s in (-1,1):
    bed([(s*.66,-r) for r in (11.2,13.2,15.2)],.2,(0,0,1,1,4))
    bed([(s*3.3+1.24*cos(j*pi/10),-8.15+1.24*sin(j*pi/10)) for j in range(21)],.18,((0,3,2,4),(1,2,1,4))[s>0],60)
    bed([(s*x,-d) for x,d in ((2.1,11.3),(3.4,11.0),(4.8,10.5),(6.1,9.8))],.2,(1,1,2,4))
bed([(.8*cos(j*pi/8),-9.+.8*sin(j*pi/8)) for j in range(17)],.16,(0,1,0,1,4),80)
# Broader drifts of red and white around the two fountains. The paths
# to the wings stay clear of the circular beds.
garden_seed = look.getstate()
for s in (-1,1):
    for i in range(6):
        for rad,tones in ((1.12,(0,0,3,3,4)),(1.36,(0,1,1,2,4))):
            bed([(s*3.3+rad*cos(a),-8.15+rad*sin(a))
                 for a in ((i+.09+.14*j)*pi/3 for j in range(7))],.16,tones,150,.12,.084)
    for j in (1,2,3):
        a = s*(j+.5)*ray
        for d,w in ((11.8,.24),(12.3,.32),(12.8,.41)):
            bed([(d*sin(a)+t*w*cos(a),-d*cos(a)+t*w*sin(a)) for t in (-1,1)],
                .3,(0,0,3,1,4,5) if j%2 else (1,2,2,3,5),170,.12,.04)
for j in (1,2,3,4,5,8,9,10,11,12,13,14,15,16,21,22,23):
    bed([see[j],see[j+1]],.2,(1,4,5,4,5),84,.15,.042)
look.setstate(garden_seed)
blüten.flush('Terrace flowers • Schlossplatz')['breeze'] = .2

group('20  •  Leben in der Stadt')
linien = Plan()
for i in range(-4,5):
    for j in range(5):
        linien.move(*street(circle_road+.42,i,(j-2)*.2),.012,i*ray).block(0,0,0,.09,.34,.008,'Lisene')
    for r in range(21,58,1):
        u, v = street(r+.5,i)
        if i and seen(u,v) and not kaiser[1]-.3<v<kaiser[0]+.3:
            linien.move(u,v,.012,i*ray).block(0,0,0,.02,.34,.006,'Lisene')
for j in range(72):
    a = j*pi/36
    linien.grow((garden+circle_road)/2*sin(a),(garden+circle_road)/2*cos(a),-a,.034).block(0,0,0,.6,.022,.006,'Lisene')
linien.done('Straßen • Markierung')

# Flower market under striped awnings.
stände = Plan()
for j,(u,v,a) in enumerate(((-1.95,-28.7,0),(-1.05,-28.6,0),(1.05,-28.6,0),(1.95,-28.7,0),(-1.72,-30.2,0),(1.72,-30.2,0),
                            (-1.1,-32.,0),(1.1,-32.,0))):
    stände.move(u,v,.03,a)
    tint = ('c8402f','3d7a4d','e3a72f','c8402f','3f6f9e')[j%5]
    stände.block(0,0,.1,.6,.3,.2,'timber')
    for s in (-1,1):
        for t in (-1,1):
            stände.block(s*.31,t*.18,.2,.02,.02,.4,'Laterne')
    for i in range(6):
        x = (i-2.5)*.12
        stände.add([(x+q*.06,y,z) for q in (-1,1) for y,z in ((-.26,.36),(0,.5),(.26,.36))],[(0,3,4,1),(1,4,5,2)],tint if i%2 else 'f7f0e2')
    for i in range(9):
        stände.block(look.uniform(-.26,.26),look.uniform(-.1,.1),.225,.06,.06,.05,look.choice(('e0482f','f6c832','c93b57','557d35','f8efdf')))
stände.done('Marktplatz • Blumenmarkt')
kleider = ['c8473a','3f6c9a','e9dcc3','e0a53b','5b7f5a','7f4f73','35414f','d9d9d4','b86b4b']
gruppen = [(look.uniform(-5.4,5.4),look.uniform(-9.9,-5.6),.06,look.choice((1,2,2,3,4))) for _ in range(26)]
gruppen = [g for g in gruppen if abs(abs(g[0])-3.3)>1. or abs(g[1]+8.15)>1.]
gruppen += [(look.uniform(-.3,.3),-r,.05,look.choice((1,2,2))) for r in (10.9,12.3,13.6,15.,16.2)]
gruppen += [(look.choice((-1,1))*look.uniform(.9,2.1),look.uniform(-35.2,-28.2),.05,look.choice((1,2,3,3,4))) for _ in range(26)]
gruppen += [(look.uniform(-.45,.45),look.uniform(-35.5,-28),.05,2) for _ in range(6)]
gruppen += [(1.55*cos(a),rondell+1.55*sin(a),.08,2) for a in (.4,1.7,2.8,4.1,5.3)]
gruppen += [(x,look.choice((kaiser[0]-.24,kaiser[1]+.24)),.05,look.choice((1,2,3))) for x in (-13,-8.4,-6,-4.2,-2.9,-1.7,1.9,3.2,4.7,7.1,9.6,12.7)]
strollers('Fußgänger • Innenstadt',1801,gruppen,kleider,.225)
strollers('Fußgänger • Schlossgarten',1802,[(*lay(u,v,.05),n) for u,v,n in ((-9.4,1.6,2),(9.4,1.5,2),(-13,3,3),(12.5,3.,2),(-9.6,8,3),
          (-6.4,8.5,2),(-2.2,8.6,3),(2.6,10.2,2),(5.4,11.7,2),(-6,14.4,2),(-1.8,13.7,3),(8.2,7.2,2),(-5.4,8.4,2),(11.4,6.7,3))],kleider,.2)


def car(p,u,v,a,paint):
    p.grow(u,v,a,.02)
    rings(p,[[(x*c,y*c,z) for x,y in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for z,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(p,[[(x,y,z) for x,y in q] for z,q in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),
          (.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    p.block(0,0,.03,.31,.17,.05,'iron')
    for y in (-.05,.05):
        p.block(.198,y,.075,.012,.03,.022,'opal')
        p.block(-.198,y,.075,.012,.03,.022,'c0392b')


wagen = Plan()
lacke = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6')
for i in range(-4,5):
    for r in (20.8,23.5,30.5,34.,38.4,42.5,47.8):
        if look.random()<.62 and abs(i)+(r>29)*2>0 and not (i==0 and r<44):
            s = look.choice((-1,1))
            wagen_at = street(r+look.uniform(-.8,.8),i,s*.21)
            if seen(*wagen_at) and abs(wagen_at[1]-kaiser[0]+.8)>1.2:
                car(wagen,*wagen_at,i*ray+(pi/2 if s>0 else -pi/2),look.choice(lacke))
for j in range(46):
    a, s = look.uniform(-pi,pi), look.choice((-1,1))
    if abs(abs(a)-pi)<.75:
        continue
    r = (garden+circle_road)/2+s*.24
    car(wagen,r*sin(a),r*cos(a),-a+(0 if s<0 else pi),look.choice(lacke))
wagen.done('Autos')


def tram(p,x,d,a,length=3.5):
    """A low-floor tram in the yellow and red of the city."""
    n, w, h = 5, .13, .36
    p.move(x,d,.03,a)
    for i in range(n):
        lo, hi = -length/2+i*length/n+.02, -length/2+(i+1)*length/n-.02
        nose0, nose1 = (.1 if i==0 else 0), (.1 if i==n-1 else 0)
        def hull(z0,z1,out,m,cut=0.):
            rings(p,[[(lo+nose0*(z>.2)*cut,-w*out,z),(hi-nose1*(z>.2)*cut,-w*out,z),(hi-nose1*(z>.2)*cut,w*out,z),(lo+nose0*(z>.2)*cut,w*out,z)]
                     for z in (z0,z1)],m)
        hull(.03,.07,.94,'iron')
        hull(.07,.17,1.,'f6c334')
        hull(.17,.29,.985,'honey' if i%2 else 'cool',.6)
        hull(.29,.33,1.,'c93a2c',1.)
        hull(.33,.37,.8,'d9dcdf',1.)
        for q in (.25,.5,.75):
            for s in (-1,1):
                p.block(lo+(hi-lo)*q,s*w,.23,.03,.012,.12,'f6c334')
        if i<n-1:
            p.block(hi+.02,0,.19,.05,.2,.24,'iron')
    p.tube((0,-.04,.37),(.16,0,.5),.008,'iron',n=4)
    p.tube((.16,0,.5),(.02,0,.58),.008,'iron',n=4)
    p.block(.02,0,.585,.03,.2,.012,'iron')


bahnen = Plan()
tram(bahnen,-1.5,kaiser[0]-.58,0)
tram(bahnen,-14.,kaiser[0]-1.02,0)
tram(bahnen,10.6,kaiser[0]-1.02,0)
bahnen.done('Straßenbahn')
oberleitung = Plan()
for d in (kaiser[0]-.58,kaiser[0]-1.02):
    oberleitung.block(0,d,.63,46,.008,.008,'iron')
for x in range(-20,21,4):
    if abs(x)>1:
        oberleitung.block(x,kaiser[0]-.24,.36,.025,.025,.72,'Laterne')
        oberleitung.block(x,kaiser[0]-.7,.68,.012,.95,.012,'Laterne')
oberleitung.done('Straßenbahn • Oberleitung')

# The little steam train of the palace garden.
zug = Plan()
n = len(bahn)
for j in range(6):
    i = 46-2*j
    (u,v),(a,b) = bahn[i%n], bahn[(i+1)%n]
    zug.grow(u,v,atan2(b-v,a-u),.07,1.25)
    if j:
        zug.block(0,0,.07,.42,.16,.07,('b8322b','e8b53a','3d6f4a')[j%3])
        zug.block(0,0,.22,.42,.18,.02,'efe6d2')
        for s in (-1,1):
            zug.block(s*.17,0,.15,.015,.15,.14,'efe6d2')
        for q in (-.09,.06):
            zug.block(q,0,.13,.06,.09,.08,look.choice(kleider))
    else:
        zug.tube((-.02,0,.12),(.22,0,.12),.06,'2f5a45',n=8)
        zug.block(-.1,0,.13,.14,.15,.17,'b8322b')
        zug.vertical(.17,0,.16,.27,.02,'iron',.028,6)
        zug.block(.03,0,.045,.44,.13,.05,'iron')
zug.done('Schlossgartenbahn • Zug')

group('21  •  Hardtwald')
wald = []
for light,dark in (('507635','355126'),('6c903d','405622'),('3d6537','274728'),('8ca749','566c2d'),('a4a642','806c2c'),
                   ('275345','173737'),('355e40','1c422c')):
    surface('Wald '+light,light,.88,texture=(dark,(6,6,6),.05))
    wald.append('Wald '+light)


def crown(p,r,h,m,look,n=6):
    """The irregular round top of one forest tree, standing on the local origin."""
    turn, vs = look.uniform(0,pi), []
    for z,q in ((0,.62),(.46,1.),(.8,.68)):
        for j in range(n):
            a, s = turn+2*pi*j/n, r*q*look.uniform(.82,1.18)
            vs.append((s*cos(a),s*sin(a),h*(z+look.uniform(-.06,.06)*(z>0))))
    vs.append((look.uniform(-.1,.1)*r,look.uniform(-.1,.1)*r,h))
    fs = [(k+j,k+(j+1)%n,k+(j+1)%n+n,k+j+n) for k in (0,n) for j in range(n)]
    p.add(vs,fs+[(2*n+j,2*n+(j+1)%n,3*n) for j in range(n)],m)


# Clearings: the stadium, the chapel of the grand dukes, two housing estates.
stadion, kapelle = ride(27.6,2.5), ride(22.6,3.5)
lichtungen = [(*stadion,2.35,1.95),(*kapelle,.8,.6),(31.,38.6,6.,2.9),(-32.,39.,6.,2.6)]


def clear(u,v,margin):
    """Whether a tree may stand here without closing one of the rides."""
    if hypot(u,v)<circle_road+.45 or any(((u-a)/w)**2+((v-b)/q)**2<1 for a,b,w,q in lichtungen):
        return False
    return all(abs(u*cos(i*ray)-v*sin(i*ray))>margin or u*sin(i*ray)+v*cos(i*ray)<0 for i in range(-8,9))


look = Random(32)
woods = Random(1914)
bands = [(1.6,24,0.),(24,30,.05),(30,36,.1),(36,42,.17),(42,52,.25)]
for lo,hi,haze in bands:
    p = Plan()
    for i in range(-7,8):
        for t in (-1,1):
            r = circle_road+.5
            while r<60:
                u, v = ride(r,i,t*woods.uniform(.7,.88))
                if lo<=v<hi and seen(u,v,1.2) and v<47:
                    p.grow(u,v)
                    crown(p,look.uniform(.25,.376),look.uniform(.39,.78),look.choice(wald[:4]),look)
                r += look.uniform(.42,.52)
    v = lo
    while v<hi:
        step = .54+.01*max(0,v-16)
        u = -29.*lens(v)
        while u<29.*lens(v):
            a, b = u+look.uniform(-.2,.2), v+look.uniform(-.2,.2)
            limit = 47.8+1.86*sin(.46*a)+1.24*cos(.85*a)+.93*sin(1.87*a)
            if b<limit and seen(a,b,1.2) and clear(a,b,1.14):
                p.grow(a,b)
                patch = sin(1.19*a-.83*b)+.64*cos(.74*b+.4*a)+.63*sin(.45*b)
                fir = patch<-.56 and woods.random()<.73
                h = look.uniform(.41,.94)+.12*sin(.7*a+.68*b)
                tone = look.choice(wald[5:] if fir else wald[2:5] if patch>1.3 else wald[:4])
                r = look.uniform(.46,.73)*step
                if fir:
                    lathe(p,0,0,[(.05,.31*r),(.17,r),(.74*h,.53*r),(1.39*h,.014)],tone,6)
                else:
                    crown(p,r,h,tone,look)
                    if woods.random()<.36:
                        p.grow(a+woods.uniform(-r,r),b+woods.uniform(-r,r),h=.27*h)
                        crown(p,.65*r,.82*h,woods.choice((tone,*wald[:3])),woods,4)
            u += step
        v += step*.86
    # At the outermost tab the modelled trees lean forward against the
    # sky. Paint the distant crowns with their shadows so the view
    # behind them stays wooded all the way to the edge of the fields.
    p.done('Wooded shore' if lo<36 else 'Valley • Hardtwald',True,haze)

# A short tunnel of arching branches where each ride runs into the
# distant woods. Their overlap keeps the far stretch peeking through
# foliage as the camera tips forward over the near edge of the path.
canopy=Plan()
branches=Random(533)
overhang=Random(2462)
for i in range(-4,5):
    crossing=33.4/cos(i*ray)
    for j in range(5):
        for s in (-1,1):
            r=crossing+(j-2)*.587+branches.uniform(-.16,.16)
            u,v=ride(r,i,s*branches.uniform(.72,.89))
            if not seen(u,v,1.1):
                continue
            canopy.grow(u,v)
            canopy.tube((0,0,0),(-s*.35*cos(i*ray),s*.35*sin(i*ray),.66),.055,'Hof',n=5)
            canopy.grow(*ride(r,i,s*branches.uniform(.29,.457)),h=.391)
            crown(canopy,branches.uniform(.52,.68),branches.uniform(.57,.941),
                  branches.choice(wald[:4]),branches)
            if j==0:
                # The compressed ground runs nearly edge-on here.
                # A lower bough over the ride shades the join between
                # the modelled path and its distant continuation.
                canopy.grow(*ride(30.85/cos(i*ray),i,s*.79))
                canopy.tube((0,0,0),(-s*.55*cos(i*ray),s*.55*sin(i*ray),.573),.071,'Hof',n=5)
                canopy.grow(*ride(30.91/cos(i*ray),i,s*.194),h=.312)
                crown(canopy,.674,.693,overhang.choice(wald[:4]),overhang,8)
canopy.done('Wooded shore',True,.103)

arena = Plan()
arena.grow(*stadion,-2.5*ray,.03)
home = arena.at
for i in range(10):
    x = (i-4.5)*.236
    arena.face([(x+u*.118,v*.8,.05) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],'6cb23c' if i%2 else '86c64e')
for x,y,w,d in ((0,0,.03,1.44),(-1.08,0,.03,1.44),(1.08,0,.03,1.44),(0,-.72,2.19,.03),(0,.72,2.19,.03),(-.86,0,.025,.7),(.86,0,.025,.7)):
    arena.block(x,y,.055,w,d,.008,'f4f4ec')
for turn,long,off,top,roof in ((0,2.42,.84,.15,3.3),(pi/2,1.68,1.22,.24,1.68),(pi,2.42,.84,.34,3.3),(-pi/2,1.68,1.22,.24,1.68)):
    # The near stand is drawn lower than the far one, or its roof would cover the field.
    arena.within(home,0,0,0,turn)
    q, out = long/2, off+.42
    arena.add([(-q,-off,.05),(q,-off,.05),(q,-out,top),(-q,-out,top),(q,-out,0),(-q,-out,0)],[(1,0,3,2),(3,5,4,2),(0,5,3),(1,2,4)],'7fa0cc')
    arena.block(0,-off-.3,top+.09,roof,.4,.035,'eef0f0')
    arena.block(0,-out-.05,top/2+.03,long+.6,.04,top+.12,'dfe3e6')
    for x in (-.4,-.2,0,.2,.4):
        arena.block(x*long,-off-.09,top+.06,.07,.02,.025,'opal')
arena.done('Wildpark')
grab = Plan()
grab.grow(*kapelle,-.5,.0)
grab.block(0,0,.3,.42,.8,.6,'Rotsandstein')
grab.add([(u*.25,v*.42,z) for v in (-1,1) for u,z in ((-1,.6),(1,.6),(0,1.0))],[(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],'Naturschiefer')
grab.block(0,.1,.75,.24,.24,.6,'Rotsandstein')
lathe(grab,0,.1,[(1.02,.17),(1.1,.15),(1.8,.008)],'Rotsandstein',8,pi/8)
grab.done('Großherzogliche Grabkapelle')
siedlung = Plan()
look = Random(1957)
for cu,cv,w,q in lichtungen[2:]:
    for _ in range(60):
        u, v = cu+look.uniform(-.86,.86)*w, cv+look.uniform(-.8,.8)*q
        if ((u-cu)/w)**2+((v-cv)/q)**2<.74 and plots.fits(u,v,1.5,.9) and all(abs(u*cos(i*ray)-v*sin(i*ray))>1.3 for i in range(-8,9)):
            plots.reserve(u,v,1.7,1.)
            modern(siedlung,u,v,look.uniform(1.,1.5),.45,look.choice((.55,.7,.9,1.7)),look.uniform(-.2,.2),
                   look.choice(('f1eadc','e8d8bd','f3efe6')),look.choice((4,5,6)),level=0.,plant=False)
siedlung.done('Waldstadt und Nordstadt',haze=.12)

group('22  •  Rheinebene')
look = Random(8)
flur = Plan()
fields = ('b9c25a','dcc06a','86a84c','e6cf85','a2b85e','6f9148','c99a5a','8fb055')
rows = [46.4,48.6,51,53.6,56.6,60,64,68.6,74,80.5,88]
for v0,v1 in zip(rows,rows[1:]):
    u = -34*lens(v0)
    while u<33*lens(v0):
        w = look.uniform(.7,2.)*(v1-v0)
        flur.move().face([lay(a+b*.25,b,.02) for a,b in ((u,v0),(u+w,v0),(u+w,v1),(u,v1))],look.choice(fields))
        u += w
# Carry the fields a little way under the thinning edge of the trees.
# Match the two-metre rows of the sloping forest floor.
under = Random(46)
rows = [*range(38,47,2),46.4]
for v0,v1 in zip(rows,rows[1:]):
    u = -40*lens(v0)
    while u<36*lens(v0):
        w = under.uniform(2.,6.)
        tone = under.choice(('8b9d49','709350','a9b56b','b8a764','5e874a','9f9947','a5b770'))
        flur.move().face([lay(a+b*.25,b,.019) for a,b in ((u,v0),(u+w,v0),(u+w,v1),(u,v1))],tone)
        u += w
flur.done('Valley • Rheinebene',haze=.3,sky=.1)
gehölz = Plan()
for _ in range(54):
    v = look.uniform(48,80)
    u, a = look.uniform(-30,28)*lens(v), look.uniform(.6,3.)
    for _ in range(look.randint(8,24)):
        gehölz.grow(u+look.gauss(0,a),v+look.gauss(0,.35))
        crown(gehölz,look.uniform(.4,.62),look.uniform(.45,.8),look.choice(wald),look,5)
gehölz.done('Valley • Feldgehölze',True,.32,sky=.1)
waldrand = Plan()
for j in range(34):
    v = look.uniform(85.6,87.4) if j%2 else look.uniform(76,86)
    u, a = look.uniform(-30,29)*lens(v), look.uniform(1.2,6.)
    for _ in range(look.randint(8,26)):
        waldrand.grow(u+look.gauss(0,a),v+look.gauss(0,.8))
        crown(waldrand,look.uniform(.42,.8),look.uniform(.4,.9),look.choice(wald),look,5)
waldrand.done('Valley • Waldrand der Haardt',True,.42,sky=.12)
rhein = Plan()
ufer = winding([(-70,58),(-50,61.5),(-38,60.5),(-27,64),(-20,70),(-9,72.5),(-4,80),(6,86)])
for (a,b),(c,e) in zip(ufer,ufer[1:]):
    rhein.move().face([lay(a,b-1.7,.06),lay(c,e-1.7,.06),lay(c,e+1.7,.06),lay(a,b+1.7,.06)],'Stillwasser')
for u,v,w in ((-15,54,2.6),(11,57,3.),(24,52.5,2.6),(3.4,62,3.),(-24,51.5,2.2),(38,63,4.)):
    rhein.face([lay(u+w*cos(j*pi/10),v+.34*w*sin(j*pi/10),.05) for j in range(20)],'Stillwasser')
rhein.done('Valley • Rhein und Baggerseen',haze=.12,sky=.1)


def hamlet(p,u,v,n,*,spire=1.3,spread=1.5):
    """Farmhouses about a church. A lit window or two for the night."""
    for j in range(n):
        a, b = u+look.gauss(0,spread), v+look.gauss(0,.34*spread)
        w, h, t = look.uniform(.4,.62), look.uniform(.26,.36), look.uniform(-.5,.5)
        p.grow(a,b,t)
        p.block(0,0,h/2,w,.36,h,look.choice(('f3e6cc','efd9b2','f7f0e2','e5c69c')))
        p.add([(x*w*.54,y*.22,z) for x in (-1,1) for y,z in ((-1,h),(1,h),(0,h+.22))],
              [(0,2,1),(3,4,5),(0,3,5,2),(2,5,4,1)],look.choice(('Ziegel rot','Ziegel braun','Ziegel hell')))
        for q in (-.13,.13):
            quad(p,q,.4*h,.09,.4*h,look.choice(('honey','amber','cool')),-.186)
    if spire:
        p.grow(u,v)
        p.block(0,0,.36,.2,.2,.72,'f3e6cc')
        frieze(p,0,0,[(.72,.24,.24),(spire,.01,.01)],'Naturschiefer')
        p.block(.36,0,.2,.5,.3,.4,'f3e6cc')
        frieze(p,.36,0,[(.4,.54,.34),(.62,.4,.02)],'Ziegel braun')


dörfer = Plan()
for i,n in ((-3,14),(-2,16),(-1,12),(0,18),(1,14),(2,16),(3,14)):
    # Every ride was cut towards the steeple of a village.
    hamlet(dörfer,*ride(48.9/cos(i*ray),i),n,spire=1.5)
for u,v,n in ((-44,57,14),(-30,55,12),(-8,58,12),(9,66,12),(20,58,16),(33,56,14),(46,60,14),(-14,66,10),(28,70,14),(50,72,14),(-3,70,10),(40,50,10)):
    hamlet(dörfer,u,v,n,spire=1.4,spread=2.)
dörfer.done('Valley • Dörfer der Hardt',haze=.2,sky=.1)


def stand(parts,name,u,v,turn=0.,scale=1.,**look):
    x, d, z = lay(u,v)
    return bd.put(parts,name,x,d,z,turn,scale=scale*size(v),paint=True,**look)


stand(bd.bridge(9.,2.1,'stayed',deck=.2),'Rheinbrücke Maxau',-41.5,60.6,.25,haze=.24)
for j,(u,v,h) in enumerate(((-49,63.5,4.3),(-46.4,64.3,3.2),(-45,63.8,2.4),(-31.5,68,2.5),(-29.6,69,2.9),(-27.3,68,2.1),(-34.,69.,1.8))):
    stand(bd.chimney(h),f'Schornstein {j}',u,v,haze=.22)
werk = Plan()
for u,v,w,h in ((-47.6,62.6,2.4,1.5),(-45.6,62.8,1.6,1.1),(-50.4,62.6,1.5,.9),(-43.4,63.4,1.8,.55)):
    werk.grow(u,v)
    werk.block(0,0,h/2,w,1.,h,'d8d2c6')
    werk.block(0,0,h+.04,w*.96,.9,.08,'a7b3bd')
    for j in range(4):
        quad(werk,(j-1.5)*w/4,.2*h,w/7,.45*h,'honey' if j%2 else 'cool',-.52)
for j in range(9):
    u, v = -36+1.35*j, 66.5+look.uniform(-.8,.8)
    werk.grow(u,v)
    lathe(werk,0,0,[(0,.5),(.34,.5),(.42,.3)],'eceae4',12)
for j in range(10):
    u, v, h = -34.5+.95*j, 68.2+look.uniform(-.6,.6), look.uniform(.8,1.7)
    werk.grow(u,v)
    lathe(werk,0,0,[(0,.13),(h,.13),(h+.06,.05)],'c3c8ca',8)
    werk.block(.24,0,.4,.3,.3,.8,'9aa3a8')
    werk.block(0,-.14,h*.8,.05,.03,.05,'opal')
werk.done('Valley • Raffinerie und Rheinhafen',haze=.24)

group('23  •  Höhenzüge')
bd.mountains('Donnersberg',[(-17,.3),(-12.6,1.),(-9.4,1.5),(-7.2,1.75),(-5.6,2.15),(-3.6,2.25),(-2,2.05),(-.4,1.4),(1.6,.95),(4,.5),(7,.1)],
             166.,.3675,haze=.82,sky=.34,mist=.3,rugged=.3,soft=True,treeline=1.5,seed=12,detail=.55)
bd.mountains('Pfälzerwald',[(-31,1.9),(-28.6,2.3),(-26.5,2.),(-24.2,2.55),(-21.6,2.3),(-19.4,2.9),(-17.2,2.6),(-15.2,2.75),(-13.4,2.2),(-11.2,2.05),
             (-9.4,1.5),(-6.8,1.3),(-4.8,1.05),(-2,.85),(.6,.6),(4,.35),(8,.1)],
             154.,.3675,haze=.7,sky=.24,mist=.34,rugged=.42,soft=True,treeline=1.5,seed=4,detail=.62)
bd.mountains('Kalmit',[(-31,1.25),(-28.4,1.),(-26.,1.55),(-23.8,1.2),(-21.4,1.75),(-19.,1.3),(-16.6,1.7),(-14.4,1.25),(-12.,1.4),(-9.8,.95),
             (-7.6,1.),(-5.4,.6),(-3,.5),(0,.2),(3,.04)],
             146.,.3685,haze=.5,sky=.06,mist=.26,rugged=.45,soft=True,treeline=1.5,seed=14,detail=.62)
bd.mountains('Odenwald',[(-8,.05),(-3,.3),(.4,.62),(2.6,1.05),(4.4,1.3),(6.2,1.12),(8.6,1.5),(11.,1.2),(14,1.3),(18,1.),(24,.9),(31,.8)],
             156.,.3675,haze=.74,sky=.28,mist=.3,rugged=.35,soft=True,treeline=1.5,seed=5,detail=.6)
bd.hills('Haardtrand',[(-31,.95),(-26,.7),(-21,1.),(-16.5,.72),(-12,.8),(-8,.45),(-3,.25),(3,.06)],
         138.,.3705,haze=.44,woods=('5f7a45','93994f'),seed=6,detail=.6,lights=26)
bd.mountains('Schwarzwald',[(8,.05),(11.4,.6),(14,1.15),(16.6,1.8),(18.6,2.05),(21,2.7),(25,3.),(31,3.3)],
             144.,.3705,haze=.54,sky=.1,mist=.26,rugged=.42,soft=True,treeline=1.5,seed=7,detail=.6)
bd.hills('Kraichgau',[(-3,.04),(2,.16),(5.4,.42),(8,.36),(10.6,.7),(13.6,.62),(17,.95),(21,.85),(26,1.1),(31,1.1)],
         132.,.3725,haze=.42,woods=('66813f','b0a857'),seed=8,detail=.6,lights=30)
turmberg = bd.hills('Turmberg',[(9.4,.03),(11.6,.4),(13.6,.98),(15.,1.42),(16.1,1.5),(17.4,1.2),(19.4,.95),(22,1.35),(26,1.9),(31,2.2)],
                    124.,.3755,haze=.27,woods=('4d7040','7f9347'),seed=9,detail=.62,lights=34)
burg = city_parts()
lathe(burg,0,0,[(0,.17),(.86,.15),(.88,.19),(.95,.19)],'b79a78',10)
burg.block(.5,.05,.14,.7,.3,.28,'e9d3a8')
burg.block(.5,.05,.33,.76,.36,.1,'a65a41')
bd.put(burg,'Turmberg • Turmruine',*turmberg.crest(15.7),haze=.16,flood=.35,paint=True)

group('24  •  Laternen')
laternen = Plan()


def leuchte(u,v,power=0.,h=.44):
    laternen.grow(u,v,0,.03)
    lathe(laternen,0,0,[(0,.03),(.05,.015),(h,.01)],'Laterne',5)
    lathe(laternen,0,0,[(h,.018),(h+.035,.042),(h+.085,.036),(h+.1,.008)],'opal',6)
    if power:
        x, d, z = lay(u,v,.03+h+.12)
        lamp('Straßenlaterne',xyz(x,d,z),power*size(v)**2,.07,'ffbd74')


# Strings of light draw the fan after dark.
for i in range(-4,5):
    for j in range(24):
        r, t = 19.5+1.75*j, (lane-.07)*(1 if j%2 else -1)
        u, v = street(r,i,t)
        if not seen(u,v) or kaiser[1]-.2<v<kaiser[0]+.2 or (i==0 and -36<v<-27) or (i==0 and abs(v-rondell)<2.3):
            continue
        leuchte(u,v,7. if j%3==(i%3) and r<46 and abs(u)<19 else 0.)
for j in range(64):
    a = j*pi/32
    if abs(a-pi)>.8:
        leuchte(*ride(circle_road+.12,a/ray),7. if j%4==2 else 0.)
for s in (-1,1):
    for d,power in ((-28.6,0),(-30.6,7.),(-32.4,0),(-34.8,7.)):
        leuchte(s*1.75,d,power,.5)
    for r,j in ((10.6,1.2),(10.5,3.),(10.1,4.8)):
        leuchte(*street(r,s*j),3.,.5)
    for r in (12.2,14.2,16.1):
        leuchte(s*.5,-r)
laternen.done('Laternen')


def wash(name,p,q,power,wide,tint='ffc684'):
    """A floodlight. Brighter at night and dusk, dark by day."""
    ob = lamp(name,xyz(*p),power,wide,tint,xyz(*q))
    for frame,phase in moments:
        key(ob.data,'energy',power*dict(day=.0,dawn=.4,evening=.12,dusk=.75,night=1.)[phase],frame)


for x in (-2.4,0,2.4):
    wash('Schloss • Fassade',(x,-6.9,.25),(x,-4.7,1.7),34,1.1)
for s in (-1,1):
    wash('Schloss • Flügel',(s*3.6,-7.2,.25),(s*5.2,-5.2,1.1),30,1.)
    wash('Schloss • Pavillon',(s*5.6,-9.,.25),(s*6.7,-6.9,1.1),20,.8)
    wash('Schloss • Turm',(s*1.7,-2.2,3.6),(s*.1,-.4,5.6),30,.7)
    wash('Schlossplatz • Fontäne',(s*3.3,-8.6,.23),(s*3.3,-8.15,.48),5.9,.27,'b9eaff')
wash('Gartensee • Fontäne',lay(-4.2,11.34,.15),lay(-4.2,11.9,.62),3.6,.31,'ccecff')
wash('Schloss • Laterne',(0,-1.9,5.2),(0,0,7.),16,.5)
wash('Stadtkirche',(5.2,-35.6,1.6),(5.4,-33.4,3.2),22,.7)
wash('Rathaus',(-4.4,-35.8,1.6),(-4.8,-33.6,2.4),16,.7)
wash('Pyramide',(0.,-31.8,.2),(0,-30.6,.7),9,.5)
wash('St. Stephan',(-9.6,-34.4,1.5),(-9.6,-31.8,2.1),22,.9)
wash('Wildpark',(stadion[0]*size(stadion[1]),lay(*stadion)[1],lay(*stadion,1.6)[2]),lay(*stadion),13,1.4,'e8f0ff')
höfe.done()
