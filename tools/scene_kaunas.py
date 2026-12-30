"""Kaunas. The castle above the green point where the Neris joins the Nemunas, looking up the valley."""
from bisect import bisect
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17., 215., 4.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots = Plots()
paint = Random(1361)

for name,tone,shade in (
        ('Tinkas kreminis','f5e6c6','dbc49b'), ('Tinkas geltonas','efca86','d0a05c'), ('Tinkas rožinis','e6b39c','c78a75'),
        ('Tinkas pilkas','d9d1c5','b5a999'), ('Tinkas žalias','c6cfae','9ca986'), ('Tinkas baltas','f8f1e4','dcd1be'),
        ('Tinkas melsvas','c4d0d2','98a8ae'), ('Balta','fdf7ec','e8dcc8'),
        ('Granitas','a69c92','857a70'), ('Granitas šviesus','cfc5b7','afa495'), ('Grindinys','978c82','736960'),
        ('Riedulys pilkas','a19a92','6f6862'), ('Riedulys rudas','a08672','6d5648'), ('Riedulys rausvas','b58f82','7d5b52'),
        ('Takas','cdb797','a88f6e'), ('Smėlis','d9c39a','b39a70'),
        ('Putos','e6f0f1','c4d9de'), ('Pieva','84994c','5c7738'), ('Krantas','7d9147','566f35')):
    surface(name,tone,.78,texture=(shade,(2.2,2.4,2.9),.014))
city_bond(surface('Akmuo','a0958a',.8,texture=('675e57',(4.3,4.5,5.2),.02)),True)
for name,tone,shade in (('Čerpės','cb5532','9d3b26'), ('Čerpės tamsios','9c4030','6a2c24'), ('Čerpės šviesios','cf6a42','9c452e'),
                        ('Čerpės senos','a5634a','6e4236'), ('Skarda','8f9596','666d70')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.7,1.9,2.6),.02)),course=.12)
keep = .8, .2, 2.9  # the round tower of the castle: x, d and its radius


def murinys(name, tone, shade, *, row=.12, width=.34, joint='d9c7b3', around=False):
    """Brickwork with uneven firing and pale joints. around lays the courses in a circle about the tower."""
    mat = surface(name,tone,.84,texture=(shade,(1.3,1.5,1.9),.012))
    nt = mat.node_tree
    new, link, bs = nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']
    def math(op, a, b=None, c=None):
        n = new('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,(a,b,c)):
            if v is not None:
                link(v,socket) if hasattr(v,'links') else setattr(socket,'default_value',v)
        return n.outputs[0]
    split, uv, brick = new('ShaderNodeSeparateXYZ'), new('ShaderNodeCombineXYZ'), new('ShaderNodeTexBrick')
    link(nt.nodes['Texture Coordinate'].outputs['Object'],split.inputs[0])
    x, y, z = split.outputs
    if around:
        u = math('MULTIPLY',math('ARCTAN2',math('SUBTRACT',x,keep[0]),math('SUBTRACT',keep[1],y)),keep[2])
    else:
        u = math('ADD',x,y)
    link(u,uv.inputs[0])
    link(z,uv.inputs[1])
    link(uv.outputs[0],brick.inputs['Vector'])
    brick.squash, brick.squash_frequency = .5, 2
    for socket,v in (('Scale',1.),('Brick Width',width),('Row Height',row),('Mortar Size',.075*row),('Mortar Smooth',.6),
                     ('Bias',-.25),('Color1',color('ffffff')),('Color2',color('a58a80'))):
        brick.inputs[socket].default_value = v
    fired, pointed = new('ShaderNodeMixRGB'), new('ShaderNodeMixRGB')
    fired.blend_type = 'MULTIPLY'
    fired.inputs[0].default_value = .85
    link(bs.inputs['Base Color'].links[0].from_socket,fired.inputs[1])
    link(brick.outputs['Color'],fired.inputs[2])
    link(math('MULTIPLY',brick.outputs['Fac'],.5),pointed.inputs[0])
    link(fired.outputs[0],pointed.inputs[1])
    pointed.inputs[2].default_value = color(joint)
    link(pointed.outputs[0],bs.inputs['Base Color'])
    return mat

for name,tone,shade in (('Plyta','b9654c','a0523d'), ('Plyta šviesi','cb8060','b56c4e'), ('Plyta sena','9d6450','80503f'),
                        ('Plyta tamsi','6e4a3d','58392f')):
    murinys(name,tone,shade)
for name,tone,shade in (('Lentos geltonos','e6b75e','c1913f'), ('Lentos žalios','8fab86','66825f'), ('Lentos rudos','a9714a','754a33'),
                        ('Lentos raudonos','b35a45','853c2f'), ('Lentos melsvos','9fb8c4','748f9d')):
    murinys(name,tone,shade,row=.115,width=5.,joint='4a3b30')
murinys('Bokštas','c06a4e','a85740',around=True)
murinys('Bokštas senas','96604d','76493b',around=True)
murinys('Bokšto stogas','d2653f','b84f30',row=.17,width=.26,joint='6e2c1e',around=True)
surface('Bronza','5a5d4c',.44,.35,('3b4236',(3.,3.,2.),.012))
surface('Auksas','edbd5a',.3,.65)
surface('Ketus','2d3334',.45,.35)
surface('Medis','7d5236',.6,texture=('513322',(4.,4.,.6),.012))
surface('Drobė','fbf3e0',.7)
surface('Žibintas','ffe2ab',.3,glow=5.4)
roofs = ('Čerpės','Čerpės tamsios','Čerpės šviesios','Čerpės senos','Čerpės')
plasters = ('Tinkas kreminis','Tinkas geltonas','Tinkas rožinis','Tinkas pilkas','Tinkas žalias','Tinkas baltas',
            'Tinkas kreminis','Tinkas melsvas','Plyta sena')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def course(*points):
    """A smooth curve x(d) through points (d, x), straight past both ends."""
    ds, xs = zip(*points)
    rates = [(q-p)/(b-a) for a,b,p,q in zip(ds,ds[1:],xs,xs[1:])]
    slopes = [rates[0],*((p+q)/2 for p,q in zip(rates,rates[1:])),rates[-1]]
    def at(d):
        i = min(len(ds)-2,max(0,bisect(ds,d)-1))
        h = ds[i+1]-ds[i]
        t = (d-ds[i])/h
        if not 0 <= t <= 1:
            e = 0 if t < 0 else -1
            return xs[e]+(d-ds[e])*slopes[e]
        return ((1+2*t)*xs[i]+t*h*slopes[i])*(1-t)**2+((3-2*t)*xs[i+1]+(t-1)*h*slopes[i+1])*t*t
    return at


# The land lies between the Neris on the left and the Nemunas on the right.
tip, edge = -43., 17.
neris = course((tip,-3.),(-41.6,-4.5),(-38.,-5.7),(-33.,-6.4),(-26.,-7.),(-18.,-7.7),(-10.,-8.7),(0.,-10.1),(12.,-12.1),
               (25.,-14.6),(40.,-17.6),(60.,-21.8),(80.,-27.5),(112.,-38.5))
nemunas = course((tip,-3.),(-41.6,-1.2),(-38.,.9),(-33.,3.3),(-26.,6.1),(-18.,8.8),(-10.,10.9),(0.,12.7),(12.,13.6),(25.,13.5),
                 (38.,12.4),(50.,10.4),(62.,8.4),(75.,6.9),(90.,5.9),(112.,5.2))
vilijampole = course((-95.,-16.),(-60.,-14.4),(-43.,-14.6),(-26.,-16.6),(-10.,-18.4),(5.,-20.7),(edge,-22.7))
aleksotas = course((-95.,14.6),(-60.,13.),(-43.,13.4),(-26.,19.8),(-10.,24.2),(5.,26.3),(edge,26.7))
flows = [([(f(d)+s*w/2*hypot(1.,f(d+.5)-f(d-.5)),d) for d in range(12,118,6)],w)
         for f,s,w in ((neris,-1,9.5),(nemunas,1,13.))]
foot = course((-40.,38.),(-26.,51.),(-14.,66.),(-6.,82.),(-1.,99.),(4.,130.))


def beyond(x, d, margin=1.7):
    """True on dry land in the town."""
    return all(bd._apart(way,x,d)[0] > w/2+margin for way,w in flows)


def slope(e):
    """The section of a river bank, e metres in from the edge of the water."""
    return -1.25+1.25*smooth((e+.5)/2.7)


def wobble(d):
    return .17*sin(.53*d+1.)+.11*sin(1.31*d+2.)+.06*sin(2.9*d+.5)


def valley(x, d):
    """The floor of the valley between Žaliakalnis on the left and Aleksotas on the right."""
    z = 3.3*smooth(.62*(d-foot(x))/8.)*smooth((x-neris(d)-2.5)/7.) if x < 4 else 0.
    if x > nemunas(d)+14.:
        z += (5.+.5*sin(.13*d))*smooth((x-nemunas(d)-14.6)/8.5)*smooth((d-34.)/22.)
    return town.base(d)+z


town = bd.City('Kaunas',1408,near=6.,far=105.,top=.437,level=0.,turn=.3,shrink=.42,cell=(9.4,8.),storey=.6,
               pitch=.45,street=.6,haze=(.03,.42),paint=74.,start=edge)
town.ground = valley


def floor(d):
    """The ground between the rivers. It rolls over into the slope of the town without an edge."""
    t = smooth((d-12.)/5.)
    return t*town.base(d)+(1-t)*sum(town.base(d+e) for e in range(-6,7,2))/7


group('09  •  Nemunas ir Neris')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .034
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('21536a'), color('62a0b2')
# The Neris is greener than the Nemunas. They run side by side for a while below the point.
green, seam, blur, blend = (nt.nodes.new('ShaderNode'+k) for k in ('ValToRGB','VectorMath','MapRange','MixRGB'))
green.color_ramp.elements[0].color, green.color_ramp.elements[1].color = color('2c574c'), color('82aa85')
for e,o in zip(green.color_ramp.elements,ramp.color_ramp.elements):
    e.position = o.position
seam.operation = 'DOT_PRODUCT'
seam.inputs[1].default_value = xyz(1.,-.05,0.)
where = nt.nodes['Texture Coordinate'].outputs['Object']
nt.links.new(where,seam.inputs[0])
nt.links.new(ramp.inputs[0].links[0].from_socket,green.inputs[0])
for socket,value in (('From Min',-1.9),('From Max',0.)):
    blur.inputs[socket].default_value = value
nt.links.new(seam.outputs['Value'],blur.inputs['Value'])
nt.links.new(blur.outputs[0],blend.inputs[0])
nt.links.new(green.outputs[0],blend.inputs[1])
nt.links.new(ramp.outputs[0],blend.inputs[2])
nt.links.new(blend.outputs[0],shader.inputs['Base Color'])


def swell(x, d):
    t = .6*sin(.52*d+.7*x)+.5*sin(.7*x-.35*d)
    return .02*sin(.6*x+1.7*d+t)+.011*cos(1.5*x-2.8*d+.7*t)+.006*sin(5.1*d+1.4*x+t)


def level(d):
    """The surface of both rivers."""
    return floor(d)-.8*town.size(d)


def skin(x, d):
    """The height of the modelled water near the point."""
    i, j = (x+34.)/.42, (d+74.)/.34
    a, b = int(i), int(j)
    def at(i, j):
        x, d = .42*i-34., .34*j-74.
        return level(d)+swell(x,d)*town.size(d)
    u, v = i-a, j-b
    return (at(a,b)*(1-u)+at(a+1,b)*u)*(1-v)+(at(a,b+1)*(1-u)+at(a+1,b+1)*u)*v


def sheet(name, xs, ds, finish, dry):
    """A sheet of water, left out where the ground covers it."""
    index, vs, fs = {}, [], []
    def corner(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            x, d = xs[i], ds[j]
            vs.append(xyz(x,d,level(d)+swell(x,d)*town.size(d)))
        return index[i,j]
    for i in range(len(xs)-1):
        for j in range(len(ds)-1):
            if not dry((xs[i]+xs[i+1])/2,(ds[j]+ds[j+1])/2):
                fs.append(tuple(corner(*q) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
    return mesh(name,vs,fs,finish,True)


def dry(x, d):
    if d >= edge:
        return beyond(x,d)
    return neris(d)+2. < x < nemunas(d)-2. and d > tip+3 or x < vilijampole(d)-2.1 or x > aleksotas(d)+2.1


sheet('Santaka',[-34.+.42*i for i in range(163)],[-74.+.34*j for j in range(330)],'Fjord',dry)
far_water = material('Fjord').copy()
far_water.name = 'Upė • migla'
bd._fade(far_water,town.haze,town.sky)
sheet('Nemunas • aukštupys',[-44.+.8*i for i in range(111)],[37.8+.9*j for j in range(75)],far_water,beyond)
grass = material('Pieva').copy()
grass.name = 'Pieva • migla'
bd._fade(grass,town.haze,town.sky)


def krantine(points, width, drop, trees, street, levels):
    """Grass slopes with a row of trees in place of the quays of the kit."""
    way, lip = bd._walk(points,1.), {}
    for i,(p,q) in enumerate(zip(way,way[1:])):
        if not edge-4. < p[1] < town.far-1.2:
            continue
        for s in (-1,1):
            lines = []
            for x,d,u,v in ((p,q) if s < 0 else (q,p)):
                lines.append([])
                for e in (-.5,.2,.7,1.2,1.7,2.35,3.7):
                    a, b = x-v*s*(width/2+e-2.3), d+u*s*(width/2+e-2.3)
                    if b < edge:
                        a, b = a+(edge-b)*u/v, edge  # the park starts here
                    lines[-1].append((a,b,valley(a,min(town.far,b))+slope(e)*town.size(b)+.012))
            for line in lines:
                if all(b == edge for _,b,_ in line):
                    lip[s] = line
            for a,b,c,e in zip(lines[0],lines[0][1:],lines[1],lines[1][1:]):
                if max(a[1],b[1],c[1],e[1]) > edge+.02:
                    town.batch(max(edge,p[1]),'quays').face([c,a,b,e],grass)
            x, d, k = p[0]-p[3]*s*(width/2+.4), p[1]+p[2]*s*(width/2+.4), town.size(p[1])
            if d < edge+.5:
                continue
            if town.rng.random() < .8:
                town.trees.append((x,d,valley(x,d),town.storey*k*town.rng.uniform(.7,1.3)))
            if i%2 == 0:
                town.spark(x,d,1.)
    for s,line in lip.items():
        for (a,_,z),(b,_,w) in zip(line[::-s],line[::-s][1:]):
            town.batch(edge,'quays').face([(a,edge,z-.6),(b,edge,w-.6),(b,edge,w),(a,edge,z)],grass)


paved = town._floor
def _floor(quad, inner, street, yard):
    """No paving on the wooded slopes."""
    x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
    paved(quad,inner,yard if valley(x,d) > town.base(d)+.3 else street,yard)
town._floor = _floor
for way,width in flows:
    town.river(way,width+4.6,drop=.8)
town._river, town._water = krantine, lambda *_: None


group('10  •  Santakos parkas')


def santaka(x, d):
    """The ground of the park and the old town between the rivers."""
    a, b, wild = x-neris(d), nemunas(d)-x, smooth((12.-d)/8.)
    e = min(a,b)-.65*max(0.,1-abs(a-b)/2.6)**2  # a rounded ridge where the banks meet at the point
    z = slope(e+wobble(d+.25*x)*wild)*town.size(d)
    z += smooth((e-1.)/4.)*(.09*sin(.42*x+.31*d)+.06*sin(.7*d-.5*x))*smooth((-d-7.)/6.)
    z += 1.15*exp(-((x-.6)/2.7)**2-((d+25.5)/2.5)**2)
    return z+floor(d)


def bank(x, d):
    e, wild = max(vilijampole(d)-x,x-aleksotas(d)), smooth((12.-d)/8.)
    return slope(e+2.*wobble(d)*wild)*town.size(d)+(.12+.1*sin(.4*x+.5*d))*smooth(e/4.)*wild+floor(d)


def headland(i, j):
    d = tip+(edge+.05-tip)*j/170
    a, b = neris(d)-.9, nemunas(d)+.9
    x = a+(b-a)*i/72
    return xyz(x,d,santaka(x,d))


grid_mesh('Continuous park',72,170,headland,'Pieva')
for name,line,s in (('Bank',vilijampole,-1),('Shore',aleksotas,1)):
    def shore(i, j):
        d = -96.+(edge+.05+96.)*j/150
        x = line(d)-s*.9+s*(30.*(i/40)**1.4)
        return xyz(x,d,bank(x,d))
    grid_mesh(name,40,150,shore,'Krantas')


def path(p, points, width, m, ground, lift=.025, across=4):
    """A walk that follows the ground."""
    way = bd._walk(points,.45)
    rows = [[(x-v*o,d+u*o) for o in ((k/across-.5)*width for k in range(across+1))] for x,d,u,v in way]
    rows = [[(x,d,ground(x,d)+lift) for x,d in row] for row in rows]
    for a,b in zip(rows,rows[1:]):
        for k in range(across):
            p.face([a[k+1],b[k+1],b[k],a[k]],m)


alley = [(-2.7,-36.8),(-3.2,-32.),(-3.4,-27.),(-2.8,-21.),(-1.,-15.5),(1.9,-10.5),(4.2,-6.2),(5.4,-1.),(5.7,8.)]
walks_of = [(alley,1.35), ([(-3.4,-37.4),(-4.5,-33.),(-5.2,-26.),(-5.8,-18.),(-6.8,-10.),(-8.3,-1.),(-9.4,8.)],.8),
            ([(-1.7,-36.6),(1.4,-32.4),(4.1,-26.),(6.8,-18.),(8.8,-10.),(10.5,-2.),(11.3,8.)],.9),
            ([(-3.3,-23.4),(-4.4,-22.6),(-5.5,-22.4)],.7), ([(-2.,-18.4),(2.,-18.),(6.6,-18.6)],.75)]
p = city_parts()
for k,(points,width) in enumerate(walks_of):
    path(p,points,width,'Takas',santaka,.025+.004*k)
for points,width in [([(vilijampole(d)-2.2,d) for d in range(-70,16,5)],.75), ([(aleksotas(d)+3.,d) for d in range(-75,-15,5)],.9)]:
    path(p,points,width,'Takas',bank)
look = -2.6, -37.4, 1.75  # the round terrace at the point
for a,b,m in ((0.,.62,'Granitas šviesus'),(.62,.9,'Takas'),(.9,1.,'Granitas')):
    for i in range(36):
        ring = [(look[0]+look[2]*q*cos(t*pi/18),look[1]+look[2]*q*sin(t*pi/18)) for q,t in ((a,i),(b,i),(b,i+1),(a,i+1))]
        p.face([(x,d,santaka(x,d)+.075) for x,d in (ring if a else ring[:3])],m)
p.draw('Gravel',0,0,0)
p = city_parts()
for line,s in ((neris,1),(nemunas,-1)):
    # Sand and shingle around the point, washed out by both rivers.
    steps = [tip+.25+.4*i for i in range(36)]
    reach = {b: min((nemunas(b)-neris(b))/2-.1,.02+1.45*(1-smooth((b+37.)/8.))+2.4*(1-smooth((b+41.5)/2.6))) for b in steps}
    for d,e in zip(steps,steps[1:]):
        for k in range(4):
            q = [(line(b)+s*(.1+reach[b]*t/4),b) for b,t in ((d,k),(d,k+1),(e,k+1),(e,k))]
            p.face([(x,b,santaka(x,b)+.05) for x,b in q[::s]],'Smėlis')
p.draw('Fine shingle',0,0,0)
p = city_parts()
street = [edge+.05-.9*i for i in range(12)]
for d,e in zip(street,street[1:]):
    for k in range(20):
        a, b = (((neris(q)+2.4)+(nemunas(q)-neris(q)-4.8)*t/20,q) for q,t in ((e,k),(d,k)))
        f, g = (((neris(q)+2.4)+(nemunas(q)-neris(q)-4.8)*t/20,q) for q,t in ((e,k+1),(d,k+1)))
        p.face([(x,q,santaka(x,q)+.045) for x,q in (a,f,g,b)],'Grindinys')
p.draw('Road bed',0,0,0)


group('11  •  Kauno pilis')
old = Random(1407)


def riedulys(f, u, v, w, a, b):
    """A boulder set in the brickwork of the plane v."""
    turn, m = old.uniform(0,pi), old.choice(('Riedulys pilkas','Riedulys pilkas','Riedulys rudas','Riedulys rausvas'))
    ring = [(u+a*cos(turn+i*pi/3.5)*old.uniform(.85,1.1),v+.01,w+b*sin(turn+i*pi/3.5)*old.uniform(.85,1.1)) for i in range(7)]
    f.add(ring+[(u,v-.055,w)],[(i,(i+1)%7,7) for i in range(7)],m)


def langelis(f, y, z, w, h, glass, trim='Plyta šviesi'):
    """A small window with a segmental head."""
    arch(f,0,y-.012,z,w,h,.3*w,glass,6)
    archivolt(f,0,y-.05,z+h-.3*w,w/2,.3*w,.075,.06,trim,6)
    f.block(0,y-.03,z-.03,w+.2,.08,.06,trim)
    for s in (-1,1):
        f.block(s*(w/2+.035),y-.025,z+(h-.3*w)/2,.07,.06,h-.3*w,trim)
    f.block(0,y-.02,z+.45*h,.022,.012,.9*h,'Ketus')


def ragged(u0, u1, height, step=(.3,.75)):
    """The broken top of a ruined wall between u0 and u1, from right to left."""
    u, out = u0, []
    while u > u1:
        v = max(u1,u-old.uniform(*step))
        z = height((u+v)/2)+old.uniform(-.16,.16)
        out += [(u,z),(v,z+old.uniform(-.05,.05))]
        u = v
    return out


p = city_parts()
t, r = Plot(p,*keep[:2]), keep[2]
n = 60
circle = [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
break_ = [4.35+.2*round(2.2*sin(.13*i+1.)+1.3*sin(.52*i)+old.uniform(-.5,.5)) for i in range(n)]
lathe(t,0,0,[(-.7,r+.34),(.35,r+.2),(.48,r+.06),(3.,r)],'Bokštas senas',n)
rings(t,[[(r*u,r*v,3.) for u,v in circle],[(r*u,r*v,z) for (u,v),z in zip(circle,break_)]],'Bokštas senas',False)
lathe(t,0,0,[(3.2,r-.035),(7.62,r-.035)],'Bokštas',n)
lathe(t,0,0,[(5.72,r-.03),(5.76,r+.03),(5.86,r+.03),(5.9,r-.03)],'Plyta šviesi',n,caps=False)
lathe(t,0,0,[(7.36,r-.03),(7.42,r+.1),(7.62,r+.1)],'Plyta šviesi',n)
for i in range(n):
    Plot(t,0,0,0,(i+.5)*2*pi/n).block(0,-r-.05,7.29,.15,.13,.15,'Plyta šviesi')
lathe(t,0,0,[(7.56,r+.36),(7.6,r+.42),(7.68,r+.42),(10.86,.05)],'Bokšto stogas',n)
lathe(t,0,0,[(10.8,.1),(10.9,.12),(10.98,.05),(11.06,.13),(11.16,.13),(11.24,.03),(11.72,.012)],'Auksas',8)
for z,w,h,count,o in ((1.25,.13,.6,8,.3),(2.75,.27,.52,9,.05),(4.72,.3,.6,10,.5),(6.35,.31,.6,16,.5)):
    for i in range(count):
        a = (i+o)*2*pi/count
        if cos(a) > -.2 and (z > 2. or abs(a-.42) > .3):
            langelis(Plot(t,0,0,0,a),-r,z,w,h,('cool','smoke','honey','cool','amber')[(3*i+count)%5])
for i in range(16):
    # Pierced brickwork lets air into the gallery under the roof.
    f = Plot(t,0,0,0,i*2*pi/16)
    for u in (-.14,0.,.14):
        for w in (6.4,6.56,6.72,6.88):
            f.face([(u+a*.035,-r+.006,w+b*.045) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],'reveal')
for j in range(13):
    z = .12+.27*j
    count = 46
    for i in range(count):
        if old.random() < .62-.042*j:
            a = (i+.5*(j%2)+old.uniform(-.2,.2))*2*pi/count
            if cos(a) > -.35:
                riedulys(Plot(t,0,0,0,a),0,-r-(.2-.45*z if z < .4 else .02),z+old.uniform(-.04,.04),old.uniform(.13,.19),old.uniform(.09,.13))
f = Plot(t,0,0,0,.42)
arch(f,0,-r-.03,.36,.66,1.2,.3,'Medis',8)
archivolt(f,0,-r-.12,1.26,.33,.3,.11,.12,'Plyta šviesi',8)
for s in (-1,1):
    f.block(s*.385,-r-.06,.8,.11,.12,.92,'Plyta šviesi')
for i in range(3):
    f.block(0,-r-.36-.16*i,.2-.1*i,.9+.12*i,.4,.2,'Granitas')
for i in range(26):
    # Holes left by the scaffolding of the first builders.
    a, z = (i*.61)%(2*pi), 1.9+.95*(i%3)+.1*sin(5*i)
    if cos(a) > -.2:
        Plot(t,0,0,0,a).face([(g*.05,-r-.004 if z < 4 else -r+.02,z+w*.055) for g,w in ((-1,-1),(1,-1),(1,1),(-1,1))],'reveal')

mura = Plot(p,*keep[:2],0.,-.27)  # the curtain wall towards the Neris


def ruin(u):
    return 5.-.42*smooth((-u-3.6)/.8)-.75*smooth((-u-5.)/.5)+.45*smooth((-u-5.9)/.3)-.9*smooth((-u-7.)/.4)-1.9*smooth((-u-7.9)/1.)


polygon(mura,[(-9.1,-.9),(-2.6,-.9),*ragged(-2.6,-9.1,ruin)],-.42,1.15,'Plyta sena')
for u,w,h in ((-4.35,.9,2.3),(-5.75,.95,2.2),(-7.15,.9,1.9)):
    arch(mura,u,-.432,.5,w,h,.34,'Plyta tamsi',10)
    archivolt(mura,u,-.5,.5+h-.34,w/2,.34,.12,.08,'Plyta',10)
    mura.block(u,-.46,.44,w+.2,.1,.1,'Plyta')
    mura.block(u,-.44,1.15,.12,.03,.5,'reveal')
for j,z in enumerate((.95,1.75,2.55,3.35,4.15)):
    for i in range(12):
        u = -3.1-.52*i+.2*(j%2)
        if ruin(u) > z+.5 and all(abs(u-a) > .62 or z > 2.95 for a in (-4.35,-5.75,-7.15)):
            mura.face([(u+a*.05,-.432,z+b*.05) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],'reveal')
for _ in range(150):
    u, z = old.uniform(-8.6,-3.), 2.6*old.random()**1.7
    if z < ruin(u)-.4 and all(abs(u-a) > .68 or z < .35 for a in (-4.35,-5.75,-7.15)):
        riedulys(mura,u,-.43,z,old.uniform(.12,.19),old.uniform(.08,.13))
# The glazed stair of the restoration joins the tower to the wall.
mura.block(-3.,-.6,2.,.94,.5,4.6,'Ketus')
for j in range(4):
    for i in range(2):
        u, z = -3.22+.44*i, .2+1.02*j
        mura.face([(u+a*.19,-.862,z+b) for a,b in ((-1,0),(1,0),(1,.92),(-1,.92))],('cool','honey','cool','honey','cool')[(2*j+i)%5])


def pamatas(p, points, h=.42, w=.6):
    """Foundations of the lost walls, kept as low masonry on the lawn."""
    for (x,d),(e,g) in zip(points,points[1:]):
        L = hypot(e-x,g-d)
        z = min(santaka(x,d),santaka(e,g))
        q = Plot(p,e,g,z,atan2(d-g,x-e))
        polygon(q,[(0.,-.3),(L,-.3),*ragged(L,0.,lambda u: h+.1*sin(2.3*u),(.25,.6))],-w/2,w,'Akmuo')


pamatas(p,[(3.7,-3.9),(3.2,-7.2)])
pamatas(p,[(.9,-9.5),(-3.6,-8.9),(-6.1,-8.3),(-6.9,-4.6)])
pamatas(p,[(-7.2,-2.9),(-7.7,-.4)],.7)
pamatas(p,[(4.6,-7.7),(5.9,-8.),(5.4,-10.2),(3.6,-9.9),(3.8,-8.9)],.36,.5)
p.draw('Kauno pilis',0,0,0)
plots.reserve(*keep[:2],7.2,7.2,fixed=True)
plots.reserve(*mura.point(-6.,.1)[:2],7.2,2.2,-.27,fixed=True)


group('12  •  Laisvės karys')


def kunas(q, v, *spine, m='Bronza', n=12, flat=1.):
    """A smooth limb through points (u, w, radius) in the plane v."""
    rows = []
    for i,(u,w,r) in enumerate(spine):
        (a,b,_), (c,e,_) = spine[max(0,i-1)], spine[min(len(spine)-1,i+1)]
        k = hypot(c-a,e-b)
        rows.append([(u-(e-b)/k*r*cos(j*2*pi/n),v-flat*r*sin(j*2*pi/n),w+(c-a)/k*r*cos(j*2*pi/n)) for j in range(n)])
    rings(q,rows,m)


def karys(p, x, d, z, turn, k):
    """The freedom warrior: a knight with his sword raised on a leaping horse."""
    q = Plot(p,x,d,z,turn,k)
    lathe(q,0,0,[(0.,1.45),(.1,1.45),(.101,1.2),(.2,1.2),(.201,.95),(.3,.95)],'Granitas šviesus',32)
    q.block(0,0,.72,1.5,.62,.9,'Granitas')
    q.block(0,0,1.2,1.62,.74,.08,'Granitas')
    kunas(q,0.,(-.7,1.94,.06),(-.64,1.97,.19),(-.46,2.04,.265),(-.18,2.13,.24),(.1,2.27,.25),(.3,2.46,.23),(.43,2.68,.165),(.55,2.92,.125),
          (.64,3.1,.09),(.68,3.17,.04),n=14)
    kunas(q,0.,(.58,3.16,.05),(.68,3.16,.1),(.8,3.07,.09),(.93,2.95,.06),(1.03,2.86,.05),(1.06,2.83,.02))
    kunas(q,0.,(-.66,2.05,.05),(-.8,2.07,.08),(-.95,1.9,.08),(-1.02,1.66,.06),(-1.04,1.46,.015),n=8)
    for s in (-1,1):
        o = .07*s
        kunas(q,s*.15,(-.5,2.08,.15),(-.44+o,1.86,.16),(-.36+o,1.68,.1),(-.52+o,1.5,.065),(-.5+o,1.34,.045),(-.42+o,1.25,.06),n=9)
        kunas(q,s*.14,(.3,2.5,.12),(.5,2.42,.11),(.7,2.44-o,.065),(.82,2.3-o,.04),(.8,2.12-o,.036),(.86,2.05-o,.045),n=9)
        kunas(q,s*.25,(-.02,2.52,.1),(.14,2.4,.1),(.2,2.2,.065),(.13,1.98,.05),(.26,1.93,.035),n=8)
        q.block(.62,s*.05,3.27,.04,.03,.12,'Bronza')
    kunas(q,0.,(0.,2.36,.17),(0.,2.6,.155),(-.02,2.82,.2),(-.02,2.96,.17),(-.01,3.03,.07),(0.,3.1,.1),(0.,3.22,.11),
          (0.,3.32,.06),(0.,3.4,.01),flat=1.1)
    kunas(q,-.22,(-.02,2.92,.08),(-.17,3.08,.065),(-.12,3.28,.05),(-.04,3.36,.045),n=8)
    q.tube((-.05,-.22,3.35),(.42,-.24,4.05),.022,'Bronza',.012,n=5)
    q.tube((-.09,-.22,3.45),(.07,-.23,3.36),.022,'Bronza',n=5)
    kunas(q,.22,(-.02,2.9,.08),(.1,2.72,.06),(.26,2.68,.05),n=8)
    q.block(.24,.31,2.68,.4,.05,.46,'Bronza')


def palapine(p, x, d, r, h, tones):
    """A striped tent of the Hansa days in the courtyard."""
    q = Plot(p,x,d,santaka(x,d))
    n = 12
    at = lambda i,r,z: (r*cos(i*2*pi/n),r*sin(i*2*pi/n),z)
    for i in range(n):
        m = tones[i%2]
        q.face([at(i,r,-.05),at(i+1,r,-.05),at(i+1,1.06*r,.55*h),at(i,1.06*r,.55*h)],m)
        q.face([at(i,1.16*r,.52*h),at(i+1,1.16*r,.52*h),(0,0,h)],m)
        q.face([at(i,1.16*r,.44*h),at(i+1,1.16*r,.44*h),at(i+1,1.16*r,.52*h),at(i,1.16*r,.52*h)],tones[(i+1)%2])
    q.vertical(0,0,h-.05,h+.34,.012,'Medis',n=4)
    q.face([(0,0,h+.33),(.34,.03,h+.25),(0,0,h+.17)],tones[1])


p = city_parts()
statue = 6., -8.8
karys(p,*statue,santaka(*statue)-.05,.25,.78)
p.draw('Laisvės karys',0,0,0)
p = city_parts()
for x,d,r_,h,tones in ((-5.9,-4.2,.52,1.25,('Drobė','b8402f')),(-4.3,-3.1,.46,1.1,('Drobė','2f7a53')),(-4.6,-6.4,.5,1.2,('e9b53a','Drobė')),
                       (-2.9,-4.6,.42,1.,('Drobė','35608c')),(-6.2,-6.4,.4,.95,('Drobė','b8402f'))):
    palapine(p,x,d,r_,h,tones)
mast = 4.7, -4.4
q = Plot(p,*mast,santaka(*mast))
lathe(q,0,0,[(0,.2),(.12,.2),(.121,.045),(4.3,.022)],'Balta',8)
lathe(q,0,0,[(4.28,.02),(4.33,.05),(4.38,.02)],'Auksas',6)
p.draw('Hanzos dienos',0,0,0)
tricolour('Trispalvė',mast[0]+.03,mast[1],santaka(*mast)+4.2,1.35,('f2b632','2a7a4b','c1272d'),-.12)


group('13  •  Šventojo Jurgio bažnyčia')


def smaila(w, h, n=5):
    """The outline of a pointed window, from its sill."""
    s = h-.866*w
    right = [(-w/2+w*cos(i*pi/3/n),s+w*sin(i*pi/3/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*right,*((-u,z) for u,z in right[-2::-1])]


def langas_smailas(f, u, y, z, w, h, glass, trim):
    f.face([(u+a,y-.01,z+b) for a,b in smaila(w+.12,h+.12)],trim)
    f.face([(u+a,y-.024,z+.04+b) for a,b in smaila(w,h)],glass)
    f.block(u,y-.03,z+.42*h,.022,.012,.8*h,trim)


def nava(q, w, l, h, rise, bays, wall='Plyta', trim='Plyta šviesi', roof='Čerpės', steps=5, apse=True, gable=None):
    """A brick Gothic nave with buttresses. Its west front stands at v = 0, with a stepped or a plastered Baroque gable."""
    a, o = w/2, .13
    q.block(0,l/2,h/2,w,l,h,wall)
    q.block(0,l/2,.16,w+.12,l+.12,.32,'Akmuo')
    for s in (-1,1):
        rail = [(s*a,h-.16),(s*(a+o),h-.08),(s*(a+o),h),(s*a,h)]
        q.add([(u,v,z) for v in (.02,l) for u,z in rail],[(0,1,5,4),(1,2,6,5),(2,3,7,6)] if s < 0 else [(4,5,1,0),(5,6,2,1),(6,7,3,2)],trim)
        q.face([(s*(a+o),.05,h),(s*(a+o),l+.1,h),(0,l+.1,h+rise),(0,.05,h+rise)][::s],roof)
        f = Plot(q,0,0,0,s*pi/2)
        for i in range(bays):
            v = s*(.35+(l-.35)*(i+.5)/bays)
            langas_smailas(f,v,-a,.3*h,.3*(l/bays),.55*h,('cool','curtain','cool','amber')[i%4],trim)
        for i in range(bays+1):
            v = s*(.35+(l-.35)*i/bays-(.12 if i == bays else 0.))
            f.block(v,-a-.13,.36*h,.2,.3,.72*h,wall)
            f.add([(v+i_*.1,-a-j,z) for i_ in (-1,1) for j,z in ((.28,.72*h),(0.,.72*h),(0.,.86*h))],
                  [(0,3,5,2),(0,2,1),(3,4,5),(0,1,4,3)],'Čerpės tamsios')
    q.face([(-a,l,h),(a,l,h),(0,l,h+rise)][::-1],wall)
    if gable:
        q.block(0,.06,h/2,w+.16,.32,h+.12,wall)
        q.block(0,.02,h+.08,w+.3,.44,.08,trim)
        scroll = [(a+.08,h+.1),(a+.08,h+.34),(.86*a,h+.38),(.74*a,h+.32*rise),(.6*a,h+.52*rise),(.43*a,h+.68*rise),
                  (.4*a,h+.94*rise),(0.,h+rise+.34)]
        polygon(q,scroll+[(-u,z) for u,z in scroll[-2::-1]],-.1,.3,gable)
        steps = 0
    else:
        top = [(a+.08,0.),(a+.08,h+.06)]
        for i in range(steps):
            u, z = (a+.08)*(1-(i+.5)/steps), h+.06+(rise+.1)*(i+.9)/steps
            top += [(u,top[-1][1]),(u,z)]
        polygon(q,top+[(-u,z) for u,z in top[::-1]],-.1,.32,wall)
    for i in range(steps):
        u, z = (a+.08)*(1-(i+.5)/steps), h+.06+(rise+.1)*(i+.9)/steps
        for s in (-1,1):
            q.block(s*(u+.02),.06,z+.03,.17,.4,.06,trim)
    for i in range(5):
        u = (i-2)*w/6.4
        high = (1-abs(u)/a)*rise*.72
        q.face([(u+x,-.112,h+(.2 if gable else .08)+z) for x,z in smaila(.1*w,max(.3,high))],trim if gable else 'Tinkas baltas')
    langas_smailas(q,0,-.1,.5*h,.24*w,.46*h,'cool',trim)
    q.face([(u,-.112,z) for u,z in smaila(.32*w,.46*h)],trim)
    q.face([(u,-.125,z) for u,z in smaila(.22*w,.38*h)],'Medis')
    for s in (-1,1):
        q.face([(s*.31*w+u,-.112,.2*h+z) for u,z in smaila(.13*w,.56*h)],'Tinkas baltas')
        q.block(s*(a+.02),-.12,.36*h,.24,.3,.72*h,wall)
        q.block(s*(a+.02),-.12,.74*h,.28,.34,.06,trim)
    if apse:
        lathe(q,0,l,[(0,.8*a),(.92*h,.8*a)],wall,8,pi/8)
        lathe(q,0,l,[(.9*h,.88*a),(.96*h,.88*a),(h+.5*rise,.02)],roof,8,pi/8)


p = city_parts()
jurgis = Plot(p,8.5,-1.6,santaka(8.5,1.)-.05,.12)
nava(jurgis,3.,5.4,2.3,2.15,5)
jurgis.block(0,.9,4.86,.26,.26,.6,'Skarda')
lathe(jurgis,0,.9,[(5.1,.2),(5.6,.02),(5.95,.012)],'Skarda',8)
p.draw('Šv. Jurgio bažnyčia',0,0,0)
plots.reserve(*jurgis.point(0,2.9)[:2],3.9,7.6,.12,fixed=True)


group('14  •  Senamiestis')
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber')


def langas(f, u, y, z, w, h, trim, detail):
    """A casement in the wall v = y."""
    k = .036
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],trim)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],paint.choice(panes))
    if detail > 1:
        f.block(u,y-.04,z-.055,w+.15,.08,.04,trim)
        f.block(u,y-.028,z+h/2,.024,.014,h,trim)
        f.block(u,y-.028,z+.64*h,w,.014,.024,trim)


def dvislaitis(q, w, l, h, rise, m, wall, trim, over=.12, verge=.08):
    """A gabled roof with its ridge along u over a body w x l. h is the wall plate."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+verge, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,s*-B,e),(s*A,s*-B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,s*-B,e-.07),(s*A,s*-B,e-.07),(s*A,s*-B,e),(-s*A,s*-B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],wall)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-.07),(s*A,0,top-.07),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def stoglangis(q, u, b, h, k, w, f, wall, roof):
    """A gabled dormer on the slope above v = -b. k is the slope of the roof."""
    v = -.76*b
    z, crest = h+k*(v+b), f+.4*w
    back, far_ = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.12*f),(u+.33*w,v-.012,z+.94*f),(u-.33*w,v-.012,z+.94*f)],
           paint.choice(('cool','smoke','honey','cool','amber')))
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.05, z+f-.04
    q.face([(u+e,v-.06,o),(u+e,back,o),(u,far_,z+crest+.02),(u,v-.06,z+crest+.02)],roof)
    q.face([(u,v-.06,z+crest+.02),(u,far_,z+crest+.02),(u-e,back,o),(u-e,v-.06,o)],roof)


def kaminas(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,paint.choice(('Tinkas baltas','Plyta','Plyta sena','Tinkas kreminis')))
    q.block(u,v,z1,w*1.35,w*1.6,.05,'Granitas')


def namas(p, x, d, z, w, l, h, floors, wall, roof, turn=0., style='gable', rise=None, *, bays=None,
          shop=False, dormers=0, stacks=1, detail=1, trim='Balta'):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/floors, w/2, l/2
    bays = bays or max(2,round(w/(.8*s)))
    q.block(0,0,h/2-.3,w,l,h+.6,wall)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*bays/w)) if side%2 else bays
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        f.block(0,-out,.05*s,span+.02,.05,.1*s,'Granitas')
        for j in range(floors):
            for i in range(n):
                u = (i+.5)*t-span/2
                if j == 0 and shop and side == 0:
                    k = .36*t
                    f.face([(u-k-.04,-out-.012,.02),(u+k+.04,-out-.012,.02),(u+k+.04,-out-.012,.78*s),(u-k-.04,-out-.012,.78*s)],trim)
                    f.face([(u-k,-out-.022,.05*s),(u+k,-out-.022,.05*s),(u+k,-out-.022,.72*s),(u-k,-out-.022,.72*s)],
                           paint.choice(('honey','amber','cool','honey','smoke')))
                else:
                    langas(f,u,-out,(j+.24)*s,min(.42*t,.36*s),.52*s,trim,detail if side == 0 else min(detail,1))
    q.block(0,0,h-.05,w+.1,l+.1,.1,trim)
    rise = rise or min(.5*l,1.5*s)
    top, k = h+rise, 0.
    if style in ('front','steps'):
        dvislaitis(Plot(q,0,0,0,pi/2),l,w,h,rise,roof,wall,trim,verge=.08 if style == 'front' else -.02)
        f = Plot(q,0,0,0,0. if cos(turn) > 0 else pi)
        langas(f,0,-b,h+.2*rise,.26*s,.42*s,trim,detail)
        if style == 'steps':
            outline = [(a+.05,h-.1)]
            for i in range(4):
                u, e = (a+.05)*(1-(i+.5)/4), h+(rise+.12)*(i+1)/4
                outline += [(outline[-1][0],e),(u,e)]
            polygon(f,outline+[(-u,e) for u,e in outline[::-1]],-b-.08,.16,wall)
            for u in (-.24*w,0.,.24*w):
                f.face([(u+g,-b-.09,h+.1+e) for g,e in smaila(.13*w,(1-2*abs(u)/w)*rise*.66)],'Tinkas baltas')
    elif style == 'hip':
        o, k = .1, 2*rise/l
        e = max(.02,a-.9*b)
        base = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.06) for u,v in base],[(u,v,h) for u,v in base],
                 [(-e,-.01,top),(e,-.01,top),(e,.01,top),(-e,.01,top)]],roof)
    elif style == 'mansard':
        rings(q,[[(u*(a+m),v*(b+m),t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for t,m in ((h-.05,.12),(h+.02,.1),(h+.72*rise,-.26))]
                +[[(u*(a-.8*b),v*.01,top) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]],roof)
    else:
        k = 2*rise/l
        dvislaitis(q,w,l,h,rise,roof,wall,trim)
    for i in range(dormers if k else 0):
        room = 2*a-1.5*b if style == 'hip' else w*.9
        stoglangis(q,((i+.5)/dormers-.5)*room,b,h,k,min(.5*s,.6*w/dormers),.42*s,wall,roof)
    for i in range(stacks):
        u = (.3 if i else -.34)*w*paint.uniform(.7,1.15) if style not in ('front','steps') else paint.choice((-.24,.24))*w
        v = paint.uniform(.12,.3)*l if style not in ('front','steps') else paint.uniform(-.2,.35)*l
        kaminas(q,u,v,h,top+paint.uniform(.08,.3)*s,.2)


def eile(name, seed, x0, x1, line, w=(1.9,2.9), l=(2.1,2.6), h=(1.35,1.9), *, detail=1, shop=False,
         styles=('gable','gable','hip','front','gable','front'), steep=.48):
    """Houses side by side along the curve d = line(x), from x0 towards x1."""
    r, p = Random(seed), city_parts()
    x, last = x0, (None,None)
    while x < x1-1.5:
        k, m, e = min(r.uniform(*w),x1-x), r.uniform(*l), r.uniform(*h)
        a = x+k/2
        x += k+(r.uniform(.7,1.4) if r.random() < .14 else 0.)
        t = atan2(line(a+.4)-line(a-.4),.8)
        b = line(a)
        if not plots.fits(a,b,.84*k,.84*m,t):
            continue
        plots.reserve(a,b,k,m,t,fixed=True)
        style = r.choice(styles)
        last = r.choice([q for q in plasters if q != last[0]]), r.choice([q for q in roofs if q != last[1]])
        b += r.uniform(-.2,.2)
        namas(p,a,b,min(santaka(a+u*.4*k,b+v*.4*m) for u in (-1,1) for v in (-1,1)),k,m,e,2,*last,t,style,
              (steep*(k if style in ('front','steps') else m))*r.uniform(.9,1.12),shop=shop,detail=detail,
              dormers=r.choice((0,1,2,2,3)) if style not in ('front','steps') else 0,stacks=r.choice((1,1,2)))
    p.draw(name,0,0,0)


p = city_parts()
namas(p,10.9,14.6,santaka(10.9,14.6)-.1,2.3,3.2,2.1,2,'Plyta','Čerpės tamsios',.1,'steps',1.9,bays=3,detail=2)
p.draw('Perkūno namas',0,0,0)
plots.reserve(10.9,14.6,2.6,3.4,.1,fixed=True)
for k in range(3):
    eile(f'Pilies gatvė {k}',60+k,-9.3-.4*k,4.4,lambda x: 9.6+3.7*k+.04*x,shop=k == 0,detail=2-(k > 0))
    eile(f'Santakos gatvė {k}',70+k,7.,11.7+.2*k,lambda x: 8.9+3.7*k-.05*x,shop=k == 0,detail=2-(k > 0))

def tvora(p, points):
    """A picket fence."""
    way = bd._walk(points,.17)
    for i,((x,d,u,v),(e,g,_,_)) in enumerate(zip(way,way[1:])):
        z, w = bank(x,d), bank(e,g)
        if i%2 == 0:
            p.vertical(x,d,z-.03,z+.36,.024,'Balta',.012,n=3)
        for h in (.12,.27):
            p.face([(x,d,z+h-.02),(e,g,w+h-.02),(e,g,w+h+.02),(x,d,z+h+.02)],'Balta')


def veranda(q, u, v, w):
    """A glazed porch with a lean-to roof, on the side v < 0."""
    q.block(u,v-.32,.4,w,.64,.8,'Balta')
    q.block(u,v-.32,.5,w*.9,.66,.42,'honey')
    q.block(u,v-.32,.5,w+.02,.52,.42,'cool')
    for i in range(5):
        q.block(u+(i/4-.5)*w*.92,v-.65,.5,.04,.03,.44,'Balta')
    q.add([(u+a*(w/2+.08),v-j,z) for a in (-1,1) for j,z in ((.76,.8),(-.04,1.12),(.76,.74))],[(0,3,4,1),(2,5,3,0),(1,4,5,2)],'Skarda')
    q.block(u,v-.78,.05,.5,.24,.14,'Granitas šviesus')


p, r = city_parts(), Random(77)
sodybos = []  # the homesteads: position, width, length
for i,(d,wall,roof,style) in enumerate(((-37.4,'Lentos geltonos','Čerpės tamsios','front'),(-30.6,'Lentos žalios','Skarda','gable'),
        (-23.8,'Lentos raudonos','Skarda','front'),(-17.,'Lentos geltonos','Čerpės','gable'),(-10.4,'Lentos melsvos','Čerpės tamsios','front'),
        (-3.8,'Lentos rudos','Skarda','gable'),(2.8,'Tinkas kreminis','Čerpės','front'),(9.4,'Lentos žalios','Čerpės tamsios','gable'))):
    x, turn = vilijampole(d)-r.uniform(4.3,4.7), r.uniform(.2,.42)
    w, l, h = r.uniform(2.1,2.4), r.uniform(2.3,2.7), r.uniform(1.15,1.4) if i%3 else 1.75
    z = min(bank(x+a,d+b) for a in (-1,1) for b in (-1,1))-.04
    namas(p,x,d,z,w,l,h,2 if i%3 == 0 else 1,wall,roof,turn,style,.56*(w if style == 'front' else l),detail=2,bays=3)
    q = Plot(p,x,d,z,turn+pi/2)
    veranda(q,.2,-w/2,1.1)
    sodybos.append((x,d,w,l))
    tvora(p,[(x-2.6,d-2.1),(x+1.7,d-2.3),(x+1.95,d-.9)])
    tvora(p,[(x+1.95,d+.9),(x+1.6,d+2.2)])
p.draw('Vilijampolė • mediniai namai',0,0,0)


group('15  •  Miestas')


def rotuse():
    """The town hall, called the White Swan for its slender tower."""
    b = city_parts()
    b.block(0,0,1.,3.2,7.2,2.,'Balta')
    rings(b,[[(u*w,v*l,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for z,w,l in ((1.94,1.72,3.72),(2.04,1.72,3.72),(3.2,.02,2.4))],'Čerpės senos')
    for k,(span,out) in enumerate(((3.2,3.6),(7.2,1.6),(3.2,3.6),(7.2,1.6))):
        n = round(span/.62)
        for i in range(n):
            for z,h in ((.3,.62),(1.2,.56)):
                bd._pane(b,0,0,k*pi/2,out+.01,((i+.5)/n-.5)*span,z,.28,h,'cool' if (i+k)%3 else 'honey')
    y = 3.9
    for z0,z1,w in ((0.,2.9,1.24),(2.9,4.15,1.02),(4.15,5.2,.86)):
        b.block(0,y,(z0+z1)/2,w,w,z1-z0,'Balta')
        b.block(0,y,z1,w+.18,w+.18,.08,'Balta')
        for k in range(4):
            bd._pane(b,0,y,k*pi/2,w/2+.01,0,z1-.86,.34*w,.62,'cool')
            for s in (-1,1):
                b.block(*bd._turned(0,y,k*pi/2,s*.42*w,w/2+.01),(z0+z1)/2,.1*w,.1*w,z1-z0,'Balta')
    for z0,z1,r in ((5.2,6.1,.41),(6.1,6.7,.29)):
        lathe(b,0,y,[(z0,r),(z1,r*.96),(z1+.04,r*1.24),(z1+.1,r*1.2)],'Balta',8,pi/8)
        for k in range(8):
            bd._pane(b,0,y,k*pi/4,r*.93,0,z0+.16,.4*r,.62*(z1-z0),'cool')
    lathe(b,0,y,[(6.8,.33),(6.94,.24),(7.1,.13),(8.,.015)],'Skarda',8,pi/8)
    lathe(b,0,y,[(7.96,.02),(8.02,.06),(8.08,.06),(8.14,.01)],'Auksas',6)
    return b


def prisikelimas():
    """The Resurrection Church: white modernist volumes with a tall tower in front and a lower one behind."""
    b = city_parts()
    b.block(0,1.4,.8,1.9,4.4,1.6,'Balta')
    b.block(0,1.4,1.85,1.1,4.2,.5,'Balta')
    for k,s in enumerate((-1,1)):
        for i in range(9):
            b.block(s*.955,-.5+.48*i,.85,.03,.16,1.2,'cool')
            b.block(s*.555,-.4+.46*i,1.86,.03,.2,.34,'honey')
    b.block(0,-1.15,2.55,.95,.82,5.1,'Balta')
    b.block(0,3.3,1.9,.82,.8,3.8,'Balta')
    for u in (-.26,0.,.26):
        b.block(u,-1.57,2.7,.12,.04,4.1,'cool')
        b.block(u,2.89,3.1,.1,.04,1.1,'cool')
    for v in (-1.35,-.95):
        for s in (-1,1):
            b.block(s*.48,v,2.9,.04,.12,3.7,'cool')
    b.block(0,-1.15,5.5,.06,.06,.9,'Balta')
    b.block(0,-1.15,5.62,.36,.06,.06,'Balta')
    return b


def arkikatedra():
    """The cathedral: a vast brick nave with a plastered gable, and a square tower of 55 m at the corner of the front."""
    b = city_parts()
    nava(b,4.2,9.4,2.5,2.35,8,'Plyta','Plyta šviesi','Čerpės tamsios',gable='Tinkas kreminis')
    x, y = -2.35,.75
    for z0,z1,w,glass in ((0.,3.4,1.35,'cool'),(3.4,5.,1.25,'Tinkas baltas'),(5.,6.15,1.12,'cool')):
        b.block(x,y,(z0+z1)/2,w,w,z1-z0,'Plyta')
        b.block(x,y,z1,w+.14,w+.14,.1,'Plyta šviesi')
        for k in range(4):
            for s in (-.24,.24):
                bd._pane(b,x,y,k*pi/2,w/2+.01,s*w,z1-1.,.22*w,.76,glass,True)
    lathe(b,x,y,[(6.19,.94),(6.25,.94),(6.72,.32)],'Čerpės',4,pi/4)
    lathe(b,x,y,[(6.7,.21),(6.98,.2),(7.03,.28),(7.45,.02)],'Skarda',8,pi/8)
    return b


def vytauto():
    """Vytautas's church on the bank of the Nemunas: a Latin cross with a tower in front."""
    b = city_parts()
    nava(b,2.2,4.2,1.8,1.6,4,'Plyta','Plyta šviesi','Čerpės',4)
    nava(Plot(b,-2.1,2.6,0.,-pi/2),1.7,4.2,1.7,1.3,3,'Plyta','Plyta šviesi','Čerpės',4,False)
    b.block(0,-.5,1.6,1.2,1.1,3.2,'Plyta')
    b.block(0,-.5,3.24,1.32,1.22,.1,'Plyta šviesi')
    for k in range(4):
        for s in (-.22,.22):
            bd._pane(b,0,-.5,k*pi/2,.61 if k%2 else .56,s,2.1,.22,.76,'cool',True)
    lathe(b,0,-.5,[(3.28,.84),(3.5,.62),(5.3,.02)],'Čerpės senos',8,pi/8)
    lathe(b,0,-.5,[(5.25,.03),(5.32,.07),(5.4,.02),(5.7,.01)],'Auksas',6)
    return b


def mykolo():
    """The former garrison church: a great blue-grey dome with four smaller ones over pale stone."""
    b = city_parts()
    wall, lead = 'd9cbb4', '6f8598'
    b.block(0,0,.75,2.5,2.,1.5,wall)
    b.block(0,0,.75,1.6,2.8,1.5,wall)
    b.block(0,0,1.54,2.6,2.1,.08,'Balta')
    b.block(0,0,1.54,1.7,2.9,.08,'Balta')
    for i in range(8):
        b.vertical((i-3.5)*.2,-1.52,.12,1.2,.05,'Balta',n=6)
    for k in range(4):
        bd._pane(b,0,0,k*pi/2,(1.41 if k%2 == 0 else 1.26),0,.3,.5,1.,'honey')
    for x,y,r,z,h in ((0,0,.78,1.5,1.),(-.92,-.72,.3,1.5,.62),(.92,-.72,.3,1.5,.62),(-.92,.72,.3,1.5,.62),(.92,.72,.3,1.5,.62)):
        lathe(b,x,y,[(z,r),(z+h,r)],wall,16)
        for k in range(8):
            bd._pane(b,x,y,k*pi/4,r*.985,0,z+.3*h,.3*r,.56*h,'cool')
        lathe(b,x,y,[(z+h,1.12*r),(z+h+.05,1.12*r)]+[(z+h+.05+1.04*r*sin(a),1.06*r*cos(a)) for a in (.1,.4,.7,1.,1.25)],lead,16)
        lathe(b,x,y,[(z+h+.98*r,.16*r),(z+h+1.4*r,.14*r),(z+h+1.5*r,.2*r),(z+h+1.9*r,.01)],'Auksas',6)
    return b


def arena():
    """The Žalgiris Arena, a pale drum on the island with a green band of light."""
    b = city_parts()
    lathe(b,0,0,[(-.3,1.62),(.12,1.66),(.62,1.84)],'d5dadd',28,stretch=.82)
    lathe(b,0,0,[(.6,1.85),(.74,1.87)],bd._spark('6fdf8a',2.2),28,stretch=.82)
    lathe(b,0,0,[(.74,1.92),(.86,1.9),(1.04,1.5),(1.14,.9),(1.17,.02)],'eef0f0',28,stretch=.82)
    return b


def tiltas(length, width, spans, tone, buses):
    """A beam bridge with lamps, dams at both ends and trolleybuses on the deck."""
    b = bd.bridge(length,1.45,'beam',width=width,tone=tone,deck=.8,spans=spans)
    top = .8*1.45
    for s in (-1,1):
        b.block(s*(length/2+.35),0,top/2-.6,2.6,width+.3,top+1.1,'b3a38d')
        b.block(s*(length/2+1.),0,top-.02,3.,width-.06,.1,'6b6a6c')
        for i in range(round(length/1.5)):
            b.vertical((i+.5)*1.5-length/2,s*.44*width,top,top+.62,.018,'8a8f92',n=4)
            b.block((i+.5)*1.5-length/2,s*.4*width,top+.62,.07,.09,.05,bd._spark('ffc98a',9.))
    for x,s,tone in buses:
        b.block(x,s*.2*width,top+.29,1.5,.27,.36,tone)
        b.block(x,s*.2*width,top+.36,1.46,.285,.14,'cool')
        b.block(x,s*.2*width,top+.485,1.4,.25,.04,'eef0f0')
        for e in (-.05,.05):
            b.tube((x-.2,s*.2*width+e,top+.5),(x-.95,s*.2*width+e,top+.78),.008,'3a3f42',n=3)
    return b


def funikulierius():
    """The Aleksotas funicular of 1935: a straight track through the wood, two cars and a station at the top."""
    b = city_parts()
    x0, d0, run = nemunas(60.)+14.4, 60., 8.6
    z0 = valley(x0,d0)
    line = [(x0+run*i/20,d0+.35*i/20) for i in range(21)]
    rise = [max(valley(x,d) for x,d in line[max(0,i-1):i+2])+.12-z0 for i in range(21)]
    for i in range(20):
        (x,d),(e,g) = line[i],line[i+1]
        for o,w,m,h in ((0.,.62,'Granitas šviesus',0.),(-.2,.05,'Ketus',.04),(.2,.05,'Ketus',.04)):
            b.face([(x-x0,d-d0+o-w/2,rise[i]+h),(e-x0,g-d0+o-w/2,rise[i+1]+h),(e-x0,g-d0+o+w/2,rise[i+1]+h),(x-x0,d-d0+o+w/2,rise[i]+h)],m)
        b.face([(x-x0,d-d0-.31,rise[i]-.5),(e-x0,g-d0-.31,rise[i+1]-.5),(e-x0,g-d0-.31,rise[i+1]),(x-x0,d-d0-.31,rise[i])],'Granitas')
    for i in (4,14):
        x, d = line[i]
        b.block(x-x0,d-d0,rise[i]+.26,.72,.36,.36,'Tinkas geltonas')
        b.block(x-x0,d-d0,rise[i]+.3,.74,.38,.14,'honey')
        b.block(x-x0,d-d0,rise[i]+.46,.76,.4,.05,'c1272d')
    x, d = line[-1]
    b.block(x-x0+.5,d-d0,rise[-1]+.35,1.1,1.1,.9,'Balta')
    b.block(x-x0+.5,d-d0,rise[-1]+.84,1.3,1.3,.08,'Skarda')
    b.block(x-x0-.06,d-d0,rise[-1]+.35,.03,.8,.4,'honey')
    town.reserve(x0+run/2,d0+.2,run+1.6,1.3,.04)
    town.reserve(x0+run/2-.6,d0-5.2,run+.4,9.4,.12)  # a meadow keeps the track in sight
    return b, x0, d0, z0


town.reserve(*keep[:2],8.,8.)
town.avenue([(5.8,16.),(5.4,27.),(3.2,33.),(-1.8,40.),(-4.6,50.),(-6.,64.)],1.8)
town.put(rotuse(),8.1,27.,.3,name='Kauno rotušė',haze=.03,flood=.5)
town.put(arkikatedra(),8.3,40.,.3,name='Arkikatedra bazilika',haze=.08,flood=.55)
track, *place = funikulierius()
bd.put(track,'Aleksoto funikulierius',*place,haze=.12,sky=town.sky)
town.put(mykolo(),-6.2,68.,0.,scale=1.25,name='Šv. Mykolo Arkangelo bažnyčia',haze=.17,flood=.5)
town.put(vytauto(),11.,33.4,.1,name='Vytauto Didžiojo bažnyčia',haze=.06,flood=.5)
town.put(prisikelimas(),-10.8,88.,.25,name='Prisikėlimo bazilika',haze=.18,flood=.5)
town.put(tiltas(14.6,1.25,5,'a9b0b4',((-4.6,-1,'c8473a'),(2.2,1,'3f8a5c'))),19.,37.,0.,name='Aleksoto tiltas',haze=.1,sink=.7)
town.put(tiltas(11.4,1.15,4,'b8b2a6',((1.6,-1,'3f8a5c'),)),-20.3,30.,-.1,name='Vileišio tiltas',haze=.09,sink=.7)
town.island(15.2,66.,4.6,16.,.12,trees=22)
town.put(arena(),15.4,62.6,0.,name='Žalgirio arena',haze=.16,sink=-.1)


def rajonas(x, d):
    r = town.rng.random()
    if x < neris(d)-4:
        return 'villas' if r < .56 else 'estate' if r < .8 else 'park'
    if x > nemunas(d)+6:
        return 'villas' if r < .5 and x > nemunas(d)+19.5 else 'copse'
    up = d-foot(x)
    if -1 < up < 10 and x < 0:
        return 'copse'
    if up >= 10 and x < 0:
        return 'quarter' if r < .42 else 'villas' if r < .8 else 'copse'
    if d < 46:
        return 'old' if r < .92 else 'park'
    return 'quarter' if r < .74 else 'park' if r < .86 else 'villas'


for i in range(260):
    # The lanes of the old town and the streets on the hill.
    d = town.rng.uniform(edge,96.)
    x = neris(d)+3.+town.rng.random()*(nemunas(d)-neris(d)-6.)
    town.spark(x,d,1.1)
town.fill(rajonas,walls=('f0e2c6','e9cb9a','f6efe0','d8cfc2','e3b79f','c9cfc4','ece4d6'),
          roofs=('b5523a','a0452f','c4694a','7f8587','8d4a38'),roof=('gable','hip','gable','mansard'),lamps=16,glow=4.,lit=.72,
          slabs=(4,5,5,9),where=lambda x,d: not town._ashore(x,d))


group('16  •  Slėnio šlaitai')
bd.air(day='9fc0e2',evening='b7a3bd')
woods = '2c4a3c','53703f'
bd.hills('Rumšiškės',[(-40,4.),(-24,3.7),(-15,3.45),(-9,3.1),(-4,2.65),(1,2.3),(5,2.2),(9,2.4),(14,3.),(20,3.6),(40,4.)],
         d=172.,foot=.4362,haze=.76,canopy=.1,detail=.6,seed=3,woods=woods)
bd.hills('Pažaislis',[(-40,3.1),(-24,2.8),(-15,2.55),(-9,2.2),(-4,1.8),(0,1.5),(4,1.3),(7,1.35),(11,1.8),(17,2.6),(24,2.9),(40,3.1)],
         d=150.,foot=.4364,haze=.6,canopy=.12,detail=.6,seed=5,woods=woods)
rim = bd.hills('Petrašiūnai',[(-40,2.1),(-24,2.),(-15,1.85),(-9,1.5),(-4,1.05),(0,.75),(4,.65),(8,.85),(12,1.35),(17,1.9),(24,2.2),(40,2.3)],
               d=128.,foot=.4367,haze=.43,canopy=.15,detail=.7,seed=8,woods=woods)
estates = Random(65)
for u0,u1,count in ((-22.6,-13.6,12),(4.2,13.4,11)):
    # The housing estates of the sixties and seventies on both rims.
    for i in range(count):
        u = u0+(u1-u0)*(i+estates.uniform(.1,.9))/count
        h, w = estates.choice(((.5,1.3),(.6,1.7),(.95,.5),(1.1,.5),(.8,.9)))
        bd.put(bd.skyscraper(h,w,.45,style='slab',pitch=.2,storey=.2),'Mikrorajonai',*rim.crest(u),estates.choice((.2,.2,-.5)),
               haze=.38,paint=True)
for u,h,steam in ((-12.2,3.1,1.3),(-11.3,2.7,0.),(9.7,2.5,1.),(10.3,2.5,0.),(10.9,2.2,0.)):
    bd.put(bd.chimney(h,steam=steam),'Elektrinė',*rim.crest(u),haze=.32,paint=True)


group('17  •  Laivai ir žvejai')


def korpusas(q, L, beam, rows, form=((-.5,.6),(-.47,.8),(-.36,.95),(-.1,1.),(.12,.98),(.3,.8),(.42,.48),(.5,.04)), sheer=.2):
    """A hull through rows of (z, share of the beam, finish of the strake below)."""
    def ring(z, k):
        side = [(u*L*(1-.05*(1-k)),v*beam*k,z+sheer*max(0.,u)**2*L/3) for u,v in form]
        return [(u,-v,z) for u,v,z in side]+[(u,v,z) for u,v,z in side[::-1]]
    for (a,k,_),(b,e,m) in zip(rows,rows[1:]):
        rings(q,[ring(a,k),ring(b,e)],m,False)
    return ring


def kajute(q, u0, u1, b, z, h, m, nose=.35, glass=.5):
    """A cabin with a rounded front and a band of windows."""
    def plan(k, o=0.):
        side = [(u0-o,k*.86*b),(u0+.12-o,k*b),(u1-nose+o,k*b),(u1-.3*nose+o,k*.78*b),(u1+o,k*.4*b)]
        return [(u,-v) for u,v in side]+[(u,v) for u,v in side[::-1]]
    rings(q,[[(u,v,z+t*h) for u,v in plan(k)] for t,k in ((0.,1.),(1.,.95))],m)
    rings(q,[[(u,v,z+h+t) for u,v in plan(k,.07)] for t,k in ((0.,1.05),(.04,1.05))],'Balta')
    low, high = z+(.5-glass/2)*h+.06*h, z+(.5+glass/2)*h+.06*h
    n = max(2,round((u1-nose-u0-.2)/.3))
    for s in (-1,1):
        for i in range(n):
            a, c = (u0+.18+(u1-nose-u0-.22)*(i+e)/n for e in (.12,.88))
            y = s*(b*.985+.008)
            q.face([(a,y,low),(c,y,low),(c,y,high),(a,y,high)][::-s],paint.choice(('cool','honey','cool','cool','honey')))
        a, c = (u1-nose+.02,b*.985), (u1-.02,b*.42)
        q.face([(a[0],s*(a[1]+.004),low),(c[0]+.01,s*(c[1]+.004),low),(c[0]+.01,s*(c[1]+.004),high),(a[0],s*(a[1]+.004),high)][::-s],'cool')
    q.face([(u1+.008,s*.34*b,w) for s,w in ((1,low),(-1,low),(-1,high),(1,high))][::-1],'cool')


def veliava(q, u, z):
    q.vertical(u,0,z,z+.62,.012,'Balta',n=4)
    for i,m in enumerate(('c1272d','2a7a4b','f2b632')):
        q.block(u-.15,0,z+.4+.07*i,.28,.012,.07,m)


def laivas(p, x, d, turn, L, hull, decks=1):
    """A river boat with one or two decks of cabins."""
    q, b = Plot(p,x,d,level(d),turn), .085*L if decks > 1 else .13*L
    ring = korpusas(q,L,b,((-.12,.72,None),(.1,.94,hull),(.26,1.,hull),(.36,1.03,'Balta')))
    q.face(ring(.31,.98),'Medis')
    z = .3
    for k in range(decks):
        kajute(q,-.4*L+.04*L*k,(.27-.07*k)*L,b*(.8-.07*k),z,.42,'Balta')
        z += .46
    for s in (-1,1):
        q.tube((-.38*L,s*b*.72,z+.2),(.1*L,s*b*.72,z+.2),.01,'Balta',n=3)
        for i in range(7):
            q.vertical((-.38+.08*i)*L,s*b*.72,z,z+.2,.008,'Balta',n=3)
    kajute(q,.02*L,.02*L+.5,b*.46,z,.34,'Balta',.16,.56)
    q.vertical(-.12*L,0,z,z+.34,.09,hull,.075,n=10)
    veliava(q,-.47*L,.34)
    return q


def valtis(p, x, d, turn, L, hull, rowers=0):
    """An open boat, on its own or with people at the oars."""
    q = Plot(p,x,d,level(d),turn)
    b = .16*L
    ring = korpusas(q,L,b,((-.08,.6,None),(.06,.86,hull),(.18,1.,hull),(.205,1.06,'Balta')),sheer=.3)
    q.face(ring(.05,.8),'Medis')
    for u in (-.26,-.02,.2):
        q.block(u*L,0,.13,.07*L,1.6*b,.025,'Medis')
    for i in range(rowers):
        u = (-.02,.24,-.28)[i]*L
        q.vertical(u,0,.13,.4,.06,summer[(i*3+round(L*7))%len(summer)],.045,n=7)
        lathe(q,u,0,[(.38,.02),(.42,.045),(.47,.045),(.51,.015)],'c1845a',7)
        for s in (-1,1) if i == 0 else ():
            q.tube((u+.06,s*.05,.32),(u+.2,s*(b+.42),.04),.011,'Medis',n=4)
    return q


def raketa(p, x, d, turn, L=5.):
    """The Raketa, the hydrofoil that runs down to Nida. At speed it stands on its foils."""
    q, b = Plot(p,x,d,level(d)+.13,turn), .1*L
    form = ((-.5,.62),(-.44,.86),(-.2,1.),(.1,1.),(.26,.82),(.39,.46),(.5,.03))
    ring = korpusas(q,L,b,((-.02,.5,None),(.14,.86,'35608c'),(.2,.93,'Balta'),(.25,.96,'c1412f'),(.4,1.,'Balta')),form,.55)
    q.face(ring(.39,1.),'Balta')
    for u0,u1,k,h in ((-.45,-.2,.84,.3),(-.17,.1,.9,.32),(.13,.33,.72,.27)):
        kajute(q,u0*L,u1*L,b*k,.39,h,'Balta',.3,.62)
    kajute(q,-.02*L,.1*L,b*.56,.74,.26,'Balta',.22,.6)
    q.tube((-.19*L,0,.74),(-.24*L,0,1.12),.02,'Balta',.008,n=5)
    for u in (.24,-.36):
        q.block(u*L,0,-.12,.16,2.5*b,.03,'8a9498')
        for s in (-1,1):
            q.tube((u*L,s*.5*b,.12),(u*L,s*1.1*b,-.13),.03,'8a9498',n=5)
    return q


def putos(p, x, d, turn, L, b, reach, seed=1):
    """The broken wash astern of a moving boat."""
    q, r = Plot(p,x,d,0.,turn), Random(seed)
    for i in range(round(20*reach)):
        t = i/(20*reach)
        a, w = r.uniform(.18,.46)*(1-.4*t), r.uniform(.05,.13)*(1-.55*t)
        u, v = -.44*L-reach*t**1.4, r.uniform(-1,1)*b*(1.+.6*t)
        pts = [q.point(u+e*a/2,v+f*w/2)[:2] for e,f in ((-1,-.7),(-.2,-1.1),(1,-.2),(.7,.6),(0,1.),(-.9,.5))]
        p.face([(e,f,skin(e,f)+.012) for e,f in pts],'Putos')


def lieptas(p, x, d, turn, L, ground):
    """A wooden landing stage on piles, from the bank into the water."""
    q = Plot(p,x,d,level(d)+.34,turn)
    for i in range(round(L/.16)):
        q.block((i+.5)*.16-.6,0,0,.14,.72,.05,'Medis')
    for i in range(round(L/.9)):
        for s in (-1,1):
            q.vertical(i*.9-.3,s*.32,-.9,.26 if i%2 else .03,.04,'Medis',n=6)
    return q


summer = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
p = city_parts()
laivas(p,11.6,-17.,-2.34,6.6,'2f4f6b',2)
raketa(p,15.6,3.6,-1.72)
laivas(p,-11.4,-15.,-1.78,3.2,'8f3b2c')
laivas(p,18.4,20.,1.35,3.6,'6b2f2a',2)
laivas(p,-17.2,16.,1.72,2.7,'2f5a48')
lieptas(p,vilijampole(-26.4)-.5,-26.4,.12,3.2,bank)
lieptas(p,aleksotas(-33.6)+.6,-33.6,pi-.2,3.4,bank)
for x,d,turn,L,hull,rowers in ((-9.4,-31.,1.35,1.7,'8a5a3a',2),(3.4,-49.6,2.5,1.7,'d9762e',2),(5.4,-52.,2.42,1.7,'c9402f',1),
                               (vilijampole(-26.4)+1.2,-25.3,.2,1.6,'3f6a8f',0),(vilijampole(-26.4)+1.4,-27.5,.05,1.5,'c98a3a',0),
                               (aleksotas(-33.6)-1.3,-34.8,2.9,1.6,'5e7f63',0),(aleksotas(-33.6)-1.2,-32.5,3.05,1.5,'b8402f',0),
                               (8.6,-37.,1.1,1.6,'e2ad55',1)):
    valtis(p,x,d,turn,L,hull,rowers)
p.draw('Laivai',0,0,0)
p = city_parts()
for x,d,turn,L,b,reach in ((11.6,-17.,-2.34,6.6,.5,4.6),(15.6,3.6,-1.72,5.,.5,7.),(-11.4,-15.,-1.78,3.2,.34,2.6)):
    putos(p,x,d,turn,L,b,reach,round(L))
p.draw('Putos',0,0,0).visible_shadow = False


def gulbe(p, x, d, turn, k=1.):
    """A swan."""
    q = Plot(p,x,d,level(d),turn,k)
    rings(q,[[(u+a*cos(j*pi/4),b*sin(j*pi/4),z) for j in range(8)] for u,a,b,z in
             ((0.,.12,.06,-.03),(0.,.19,.1,.04),(-.02,.19,.1,.1),(-.06,.12,.06,.16),(-.1,.03,.02,.18))],'Drobė')
    for a,b in zip(((.14,.08),(.2,.2),(.17,.31),(.2,.37)),((.2,.2),(.17,.31),(.2,.37),(.28,.35))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.026,'Drobė',.024,n=6)
    q.tube((.28,0,.35),(.34,0,.33),.018,'d9762e',.006,n=5)


p, r = city_parts(), Random(12)
for x,d in ((-5.4,-46.4),(-4.6,-47.3),(-6.2,-47.9),(-3.2,-46.6),(5.9,-34.6),(6.9,-35.4),(6.3,-36.4),(-12.4,-34.),(-13.3,-34.9)):
    gulbe(p,x,d,r.uniform(-.6,.9),r.uniform(.78,.98))
p.draw('Gulbės',0,0,0)


group('18  •  Liepos, gluosniai ir tuopos')
crowns = Batch([foliage('Lapai '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(5150)
linden, poplar, willow, oak, birch = (0,1,2,3), (1,10,2,3), (5,6,7,8), (0,1,10,3), (2,3,4,7)


def sprig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip_ = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip_,1.08-leaf)
        mid, t = base.lerp(tip_,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip_,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip_,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def medis(x, d, z, h, spread=1., shade=linden, sprigs=18, n=9, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        sprig(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def tuopa(x, d, z, h):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(46):
        t, a = (j+.5)/46, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        sprig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,poplar,7)
    span.finish()


def gluosnis(x, d, z, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(16):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/16)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        sprig(xyz(*c),.13*h,.1*h,willow,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = wood.choice(willow)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            shade if i%3 else wood.choice(willow))
            q = e
    span.finish()


def krumas(x, d, z, r):
    """A low shrub on the bank."""
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(5):
        a = 2.4*j
        sprig(xyz(x+.5*r*cos(a),d+.5*r*sin(a),z+r*wood.uniform(.35,.7)),.7*r,.6*r,wood.choice((linden,willow,oak)),8)
    span.finish()


def giraite():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x,d,h,shade in ((3.,-16.6,2.7,linden),(8.6,-15.8,2.6,birch),(5.5,-20.9,3.3,oak),(2.8,-21.1,3.1,linden),(.2,-20.4,2.7,birch),
                    (3.5,-24.8,3.2,oak),(2.4,-28.8,3.,linden),(-1.,-28.,3.2,oak),(.6,-31.8,2.6,linden),(-1.1,-33.4,2.4,birch),
                    (-4.4,-20.6,2.8,linden),(-4.5,-26.,3.,oak),(-4.1,-15.4,2.4,birch),(-4.6,-30.6,2.6,linden)):
    medis(x,d,santaka(x,d),h,.8 if shade is birch else 1.12,shade,36,16,.68)
giraite()
for x,d,h in ((7.6,-21.,3.),(4.6,-27.8,3.1),(1.5,-34.4,2.8),(10.9,-11.7,2.8),(-6.4,-34.6,2.8),(-7.2,-25.6,2.6)):
    gluosnis(x,d,santaka(x,d),h,.12 if x > 0 else -.12)
for d,h in ((-41.4,2.7),(-20.6,2.3),(-6.6,2.1)):
    x = vilijampole(d)-.95
    gluosnis(x,d,bank(x,d),h,.12)
giraite()
for o,d,h in ((1.6,-63.,4.6),(3.6,-58.4,5.2),(1.5,-53.4,4.2),(4.4,-50.4,4.8),(3.6,-44.4,4.2),(6.5,-34.6,4.),(6.6,-26.6,3.8),(6.7,-13.8,3.6),
              (6.4,-6.8,3.4),(6.6,.2,3.4),(5.4,12.8,3.2)):
    x = vilijampole(d)-o
    medis(x,d,bank(x,d),h,1.1,wood.choice((linden,oak,poplar)),32,15,.7)
for o,d in ((3.1,-34.3),(5.,-33.7),(3.4,-27.4),(5.2,-20.7),(3.3,-13.9),(5.,-13.4),(3.4,-7.3),(5.2,-6.9),(3.2,-.6),(3.5,6.2),(5.1,5.8)):
    # Apple trees between the wooden houses.
    x = vilijampole(d)-o
    medis(x,d,bank(x,d),wood.uniform(1.35,1.75),1.3,birch,16,10,.8)
giraite()
for o,d,h in ((1.8,-60.,5.),(1.7,-53.,4.6),(5.2,-50.6,5.2),(1.6,-46.2,4.2),(5.8,-40.4,4.6),(6.,-30.6,4.4),(1.5,-26.8,3.),(4.6,-56.,5.2),
              (9.6,-55.,5.),(9.8,-46.4,4.8),(10.4,-38.4,4.6),(9.4,-32.,4.2)):
    x = aleksotas(d)+o
    medis(x,d,bank(x,d),h,1.1,wood.choice((linden,oak,poplar)),32,15,.7)
giraite()
for o,d,h in ((6.8,-46.,6.2),(6.9,-20.,4.8),(-7.2,-44.6,6.),(-7.4,-35.6,5.8),(-7.3,-38.,5.4)):
    x = (vilijampole(d) if o > 0 else aleksotas(d))-o
    tuopa(x,d,bank(x,d),h)
for i in range(52):
    d = wood.uniform(-60.,14.)
    line, s = (vilijampole,-1) if i%3 else (aleksotas,1)
    x = line(d)+s*wood.uniform(.7,1.3)
    if min(abs(d+26.4),abs(d+33.6)) > 1.6:
        krumas(x,d,bank(x,d),wood.uniform(.3,.6))
for i in range(38):
    d = wood.uniform(-38.,14.)
    line, s = (neris,1) if i%2 else (nemunas,-1)
    x = line(d)+s*wood.uniform(.7,1.3)
    krumas(x,d,santaka(x,d),wood.uniform(.28,.5))
giraite()


def nendres(line, s, d, ground):
    """A clump of reeds in the shallows."""
    x = line(d)+s*wood.uniform(.35,.62)
    for _ in range(11):
        a, b, h = x+wood.uniform(-.28,.28), d+wood.uniform(-.3,.3), wood.uniform(.35,.7)
        root = xyz(a,b,ground(a,b)-.05)
        bend, w = xyz(wood.uniform(-.1,.14),wood.uniform(-.08,.08),0), xyz(1,wood.uniform(-.6,.6),0)*.022
        crowns.face([root-w,root+w,root+up*h+bend],wood.choice((3,4,6,7,8)))


for i in range(96):
    line, s, a, b, ground = ((vilijampole,-1,-60.,15.,bank),(neris,1,-34.,15.,santaka),(aleksotas,1,-66.,-26.,bank),
                             (nemunas,-1,-32.,15.,santaka))[i%4]
    d = wood.uniform(a,b)
    if ground is santaka or min(abs(d+26.4),abs(d+33.6)) > 1.4:
        nendres(line,s,d,ground)
crowns.flush('Crown clusters • nendrės')['breeze'] = .3
for x,d,h in ((-9.6,7.2,2.2),(-5.4,7.,1.8),(4.3,8.4,1.7),(11.9,4.4,2.3),(12.2,8.,2.2),(4.5,13.4,1.7),(6.9,14.2,1.8),(12.4,12.6,2.3)):
    medis(x,d,santaka(x,d),h)
giraite()

blossoms = Batch([foliage('Žiedas '+h,h) for h in ('d8412f','f4c534','f7efdf','c8506f','8a62a8','4f7d39','6f9943')])


def gelynas(line, width, tones, per=64, h=.11):
    """A flower bed along a line in the park."""
    for x,d,u,v in bd._walk(line,.25):
        for _ in range(round(.25*per)):
            o, t, r, turn = wood.uniform(-.5,.5)*width, wood.uniform(-.13,.13), wood.uniform(.035,.055), wood.uniform(0,pi)
            a, b = x+u*t-v*o, d+v*t+u*o
            p, tilt = xyz(a,b,santaka(a,b)+wood.uniform(.3,1.)*h), up*wood.uniform(-.5,.5)*r
            e, f = xyz(cos(turn),sin(turn),0)*r, xyz(-sin(turn),cos(turn),0)*r
            blossoms.face([p+e+tilt,p+f-tilt,p-e+tilt,p-f-tilt],wood.choice(tones))


for k,tones in enumerate(((1,1,1,6),(5,6,5,6),(0,0,0,5))):
    # The national colours in three arcs around the warrior.
    gelynas([(statue[0]+1.42*cos(a),statue[1]+1.42*sin(a)) for a in (pi*(.72+.52*k+.1*i) for i in range(5))],.3,tones,80)
gelynas([(-5.9,-9.4),(-3.4,-10.),(.5,-10.6)],.4,(0,1,2,0,5))
for s,a,b,tones in ((1.02,-34.6,-30.4,(3,2,4,5)),(-1.02,-33.,-28.4,(1,2,0,5)),(1.02,-13.8,-11.4,(4,2,3,6))):
    way = bd._walk(alley,.6)
    gelynas([(x+v*s,d-u*s) for x,d,u,v in way if a < d < b],.3,tones)
for u in (-.98,.98):
    gelynas([jurgis.point(u+e,-.62)[:2] for e in (-.42,0.,.42)],.24,(0,2,3,5))
blossoms.flush('Quayside planting • gėlynai')['breeze'] = .2


group('19  •  Žmonės ir šviesos')
r = Random(404)
walks = []
for (points,width),count in zip(walks_of,(36,20,24,4,10)):
    way = bd._walk(points,.4)
    for _ in range(count):
        x, d, u, v = r.choice(way[2:])
        o = r.uniform(-.36,.36)*width
        walks.append((x-v*o,d+u*o,0.,r.choice((1,2,2,3))))
walks += [(r.uniform(-5.,2.4),r.uniform(-7.6,-3.6),0.,r.choice((1,2,3))) for _ in range(9)]
walks += [(r.uniform(-9.,11.),r.uniform(6.6,8.),0.,r.choice((1,2,2))) for _ in range(14)]
walks += [(look[0]+r.uniform(.2,.8)*look[2]*cos(a),look[1]+r.uniform(.2,.8)*look[2]*sin(a),0.,r.choice((1,2,3))) for a in range(6)]
strollers('Kauniečiai',9,walks,summer,.38,ground=lambda x,d,z: santaka(x,d)+.04)
shores = [(vilijampole(d)-2.2+r.uniform(-.2,.2),d,0.,r.choice((1,1,2,3))) for d in range(-40,14,4)]
shores += [(aleksotas(d)+3.+r.uniform(-.3,.3),d,0.,r.choice((1,2,2))) for d in (-41.,-38.5,-35.,-31.5,-29.)]
strollers('Vilijampoliečiai',10,shores,summer,.38,ground=lambda x,d,z: bank(x,d)+.03)


def zibintas(p, x, d, z):
    lathe(p,x,d,[(z-.1,.05),(z+.07,.045),(z+.12,.025),(z+1.02,.016)],'Ketus',6)
    lathe(p,x,d,[(z+1.,.04),(z+1.03,.08),(z+1.11,.092),(z+1.18,.072)],'Žibintas',8)
    lathe(p,x,d,[(z+1.18,.105),(z+1.24,.024)],'Ketus',8)


def suolas(p, x, d, z, turn):
    """A bench."""
    q = Plot(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Ketus')
    q.block(0,0,.15,.6,.18,.03,'Medis')
    q.block(0,.1,.26,.6,.03,.13,'Medis')


def dviratis(p, x, d, z, turn, shirt):
    """Somebody on a bicycle."""
    q = Plot(p,x,d,z,turn)
    for u in (-.12,.12):
        q.tube((u,-.008,.08),(u,.008,.08),.08,'iron',n=10)
    for a,b in (((-.12,.08),(-.04,.2)),((-.04,.2),(.09,.21)),((-.02,.08),(.09,.21)),((.12,.08),(.08,.26))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.01,shirt,n=4)
    q.tube((-.05,0,.22),(.02,0,.38),.05,shirt,.06,n=6)
    q.tube((.01,0,.36),(.09,0,.27),.02,shirt,n=4)
    q.tube((-.05,0,.22),(.02,0,.1),.025,'293445',n=4)
    lathe(q,.03,0,[(.39,.02),(.43,.042),(.48,.04),(.51,.01)],'c1845a',7)


def zvejys(p, x, d, z, turn, coat):
    """An angler with a long rod."""
    q = Plot(p,x,d,z,turn)
    q.vertical(0,0,0,.18,.045,'443b3a',n=6)
    q.vertical(0,0,.17,.32,.05,coat,.055,n=7)
    lathe(q,0,0,[(.32,.02),(.35,.04),(.4,.04),(.43,.05),(.44,.012)],'a98b5c',7)
    q.tube((.03,0,.24),(1.25,0,.72),.009,'Medis',.004,n=3)


glows, p = [], city_parts()
for points,width,step,s in ((alley,1.35,8,1),(walks_of[1][0],.8,11,-1),(walks_of[2][0],.9,10,1)):
    way = bd._walk(points,.4)
    for i in range(4,len(way),step):
        x, d, u, v = way[i]
        side = s*(1 if (i//step)%2 or s < 0 else -1)
        a, b = x+v*side*(width/2+.22), d-u*side*(width/2+.22)
        zibintas(p,a,b,santaka(a,b))
        glows.append((a,b,santaka(a,b)+1.1,1.5 if (i//step)%3 != 1 else 0.))
        a, b = x+v*side*(width/2+.3)+1.1*u, d-u*side*(width/2+.3)+1.1*v
        if b < 5.:
            suolas(p,a,b,santaka(a,b),atan2(v,u)+(pi if side > 0 else 0.))
for i,d in enumerate((-46.,-37.4,-29.,-21.,-14.4,-7.6,-1.6,5.,11.4)):
    x = vilijampole(d)-1.6
    zibintas(p,x,d,bank(x,d))
    glows.append((x,d,bank(x,d)+1.1,1.4 if i%3 != 2 else 0.))
for i,d in enumerate((-52.,-44.,-36.8,-29.6)):
    x = aleksotas(d)+2.3
    zibintas(p,x,d,bank(x,d))
    glows.append((x,d,bank(x,d)+1.1,1.4))
for a in (.25,1.1,1.95,2.8):
    # Benches face the water from the back of the terrace.
    x, d = look[0]+.84*look[2]*cos(a), look[1]+.84*look[2]*sin(a)
    suolas(p,x,d,santaka(x,d)+.05,a-pi/2)
p.draw('Žibintai',0,0,0)
p = city_parts()
for i,d in enumerate((-34.6,-25.,-18.4,-9.,.6)):
    x = vilijampole(d)-2.3
    dviratis(p,x,d,bank(x,d)+.03,1.62 if i%2 else -1.4,summer[(3*i)%10])
for k,t in ((0,.22),(0,.55),(1,.4),(2,.7),(2,.3)):
    way = bd._walk(walks_of[k][0],.4)
    x, d, u, v = way[int(t*len(way))]
    dviratis(p,x-.2*v,d+.2*u,santaka(x,d)+.04,atan2(v,u),summer[int(17*t+3*k)%10])
for x,d,turn in ((neris(-40.6)+1.1,-40.6,-2.6),(nemunas(-40.4)-1.1,-40.4,-.7),(nemunas(-38.2)-1.1,-38.2,-.4),(nemunas(-31.)-1.2,-31.,-.3)):
    zvejys(p,x,d,santaka(x,d)+.05,turn,summer[int(7-x)%10])
for x,d,turn in ((vilijampole(-26.4)+2.,-26.5,-.3),(aleksotas(-33.6)-2.3,-33.2,2.7)):
    zvejys(p,x,d,level(d)+.36,turn,'5e7f63')
p.draw('Žvejai ir dviratininkai',0,0,0)
for x,d,z,power in glows:
    if power:
        lamp('Santaka • žibintas',xyz(x,d,z),64.*power,.1,'ffc47c')
for i in range(5):
    # Uplights in the grass wash the brick from below.
    a = -1.15+.55*i
    x, d = keep[0]+(keep[2]+1.25)*sin(a), keep[1]-(keep[2]+1.25)*cos(a)
    lamp('Pilis • prožektorius',xyz(x,d,santaka(x,d)+.2),105.,.35,'ffcf98',xyz(keep[0]+keep[2]*sin(a),keep[1]-keep[2]*cos(a),santaka(x,d)+4.2))
for u in (-4.35,-5.75,-7.15):
    x, d = mura.point(u,-1.5)[:2]
    lamp('Pilis • prožektorius',xyz(x,d,santaka(x,d)+.15),58.,.3,'ffcf98',xyz(*mura.point(u,-.4,3.2)))
for x,d,z,watts,goal in ((5.8,-5.4,.6,105.,(8.4,-1.6,2.8)),(7.7,-11.2,.2,42.,(6.1,-8.8,2.1))):
    lamp('Bažnyčia • prožektorius',xyz(x,d,santaka(x,d)+z),watts,.5,'ffd3a0',xyz(*goal))
