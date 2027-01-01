"""Icelandic geothermal station on a moss-covered lava field. Built by landscapes.py.

Behind the station the lava plain runs on past more boreholes, a second power station, a warm lagoon with its bath
house and a farm with a church, up to a fall over basalt columns, a glacier and a snow-capped volcano.
"""
from math import atan2, exp, hypot, radians
from mathutils.noise import noise
from random import Random
from city_kit import city_parts
from civic import lathe, rings
from country_homes import Frame, finish
from hillside import aim_camera, color, key, lighting, moments

wide = 'wide' in args
extent = 20.4 if wide else 13.4
rng.seed(372)
deck = .66

# The elevated view opens up the plain and the space between the
# buildings and the first bend. Hold the inlet and the plume in either crop.
distance = 155. if wide else 170.
elevation = 12.2
angle = radians(elevation)
aim_camera(xyz(0,-distance*cos(angle),3.57+distance*sin(angle)),elevation,340)
import backdrop as bd
import numpy as np


def clamp(t):
    return max(0,min(1,t))


def fade(t):
    t = clamp(t)
    return t*t*(3-2*t)


def grain(x,y,seed=0):
    return noise((x,y,seed+1.23),noise_basis='PERLIN_NEW')


group('12  •  Lava plain')
# Laid out in the picture: `u` metres to the right of its centre and `v` metres above it. Portrait and landscape are
# models of their own, so things may stand elsewhere in each. The plain is modelled up to its far rim. The hills,
# the glacier and the volcano behind it belong to the painted sky.
lens = bd.Lens()
bd.air(dawn='d3adb6', day='a3c3e6', evening='c0a6b3', dusk='75608f', night='24386d')
LAGOON = .4
HAZE = 21., .02, 48., .24
rim = 44.5 if wide else 47.5
# Middle and half axes in the picture of the lagoon, the home field and the yard of the second station.
pool = (-1.9, 3.36, 3.1, .5) if wide else (-1.95, 3.24, 3.1, .5)
tun = (13.6, 4.1, 3.6, .6) if wide else (-1.7, 4.24, 2.9, .46)
yard = (-13.4, 3.1, 2.9, .5) if wide else (-9.5, 2.95, 2.4, .5)
bank = -11.4 if wide else -7.3


def picture(x,d,z=.5):
    u,top = lens.see(x,d,z)
    return u,(.5-top)*lens.rise


def oval(u,v,at):
    return hypot((u-at[0])/at[2],(v-at[1])/at[3])


def shore(x,d):
    # Two lobes with a rough edge. 1 is the waterline.
    u,v = picture(x,d,LAGOON)
    p,q = (u-pool[0])/pool[2],(v-pool[1])/pool[3]
    r = min(hypot(p+.24,q+.1)/.8,hypot((p-.42)/.6,(q-.14)/.86))
    return r+.13*grain(p*2.6,q*1.4,61)+.05*grain(p*7.3,q*3.4,62)


def moor(x,d):
    # Pillows of old lava. The home field and the yards are level.
    u,v = picture(x,d)
    r = shore(x,d)
    hay = 1-fade((oval(u,v,tun)-.78+.12*grain(x*.7,d*.5,8))/.24)
    works = 1-fade((oval(u,v,yard)-.8+.14*grain(x*.8,d*.6,9))/.24)
    ridge = 1-abs(grain(.76*x,.47*d,6))
    folds = 1-abs(grain(1.76*x+.46*ridge,1.01*d,9))
    crust = .4*ridge+.22*folds-.46+.06*grain(2.62*x,1.51*d,3)
    z = .66+.24*grain(.15*x,.11*d,51)+(1-.94*max(hay,works))*crust
    # A shoulder on the left carries the pylons out of the valley. The far rim hides the join with the painted hills.
    z += 2.6*fade((bank-u)/4.6)*fade((v-3.2)/1.4)*(1+.3*grain(.31*x,.2*d,23))
    z += .42*fade((d-rim+9)/6.5)*(.8+.8*grain(.23*x,1.7,55))
    z -= .4*max(0,d-rim+1.6)**1.6
    if r<1.62:
        z += fade((1.62-r)/.5)*(LAGOON+.13+.07*grain(1.9*x,1.3*d,12)-z)
        z = max(z,LAGOON+.06)
        z += fade((1.03-r)/.17)*(LAGOON-.32-z)
    stripes = .74+.26*sin(5.2*x+1.9*d)
    return z,0,(hay*stripes,fade((1.36+.1*grain(3.1*x,2*d,14)-r)/.26),works*(1-hay))


def deposit(mat,channel,tone,amount):
    # Interpolate hay, silica and moss between vertices.
    nt = mat.node_tree
    attr = nt.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = channel
    mix = nt.nodes.new('ShaderNodeMixRGB')
    strength = nt.nodes.new('ShaderNodeMath')
    strength.operation = 'MULTIPLY'
    field = attr.outputs['Fac']
    nt.links.new(field,strength.inputs[0])
    strength.inputs[1].default_value = amount
    nt.links.new(strength.outputs[0],mix.inputs[0])
    base = nt.nodes['Principled BSDF'].inputs['Base Color']
    nt.links.new(base.links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(tone)
    nt.links.new(mix.outputs[0],base)


def terrain(name,w,nx,ny,start,end,sample,mats,channels):
    palette = []
    fields = [[] for _ in channels]
    def vertex(i,j):
        d = start+(end-start)*j/ny
        x = (w+2.5)*(1+max(0,d)/focus)*(2*i/nx-1)
        z,idx,weights = sample(x,d)
        for field,weight in zip(fields,weights):
            field.append(weight)
        if i<nx and j<ny:
            palette.append(idx)
        return xyz(x,d,z)
    land = grid_mesh(name,nx,ny,vertex,mats)
    land.data.polygons.foreach_set('material_index',palette)
    for channel,values in zip(channels,fields):
        attr = land.data.attributes.new(channel,'FLOAT','POINT')
        attr.data.foreach_set('value',values)
    return land


heath = surface('Lava and moss','7e8c36',.93,texture=('4d5226',(2.9,2.5,2.4),.05))
g = bd._Graph(heath)
speck = g.bs.inputs['Base Color'].links[0].from_socket
patches = g.noise(.5,5.4)
cover = g.blend(g.node('MapRange',patches,.40,.46).outputs[0],color('3a312c'),color('665a2e'))
cover = g.blend(g.node('MapRange',patches,.46,.56).outputs[0],cover,speck)
g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',g.noise(.13,2.),.38,.66,0.,.5).outputs[0],cover,color('8d8a4b')))
deposit(heath,'Meadow','7ea043',.9)
deposit(heath,'Silica','d9d6cb',.88)
deposit(heath,'Gravel','6f6660',.8)
bd._fade(heath,HAZE,.05)

moss = [
    surface('Olivine','808d2d',.85,texture=('394621',(2.62,2.34,3.23),.072)),
    surface('Reindeer moss','8f9935',.78,texture=('526521',(3.9,3.6,5.1),.044)),
    surface('Heath','7e7328',.88,texture=('49391e',(3.53,3.6,4.1),.086)),
]
crust = [
    surface('Vesicular lava','514d49',.8,texture=('211c1b',(4.5,4.2,5.1),.101)),
    surface('Obsidian','343039',.65,texture=('191822',(3.1,3.8,5.27),.081)),
]
for mat in moss:
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value = .066


def grade(d):
    return 1.68+.029*(d+4-sqrt((d+4)**2+3))


def floor_height(d):
    return grade(d) - 1.12 + .023*min(0,d)


def lava_level(x,d):
    # Rounded lava pillows with very small angular scoria exposed at the edges.
    edge = max(fade((-d+1)/8),fade((abs(x)-9.5)/4.8),fade((d-14)/7))
    ridge = 1-abs(grain(.76*x,.47*d,6))
    folds = 1-abs(grain(1.76*x+.46*ridge,1.01*d,9))
    lumps = .44*ridge+.27*folds+.108*grain(2.62*x,1.51*d)+.065*grain(5.4*x,d*3.93)
    wave = .84*grain(.194*x,.146*d,2) + .33*sin(x*.46-d*.18)
    h = floor_height(d)+edge*(wave+lumps-.5)+.077*grain(.7*x,d)
    if d>15:
        h += fade((d-15)/9)*(.23+.25*sin(.71*x+.29*d)+.21*grain(.83*x,.26*d,5))
    return h


# The near edge of the plain used to overhang hollows in the lava
# field. Give both meshes the same rolling profile through the transition,
# then tuck the last rows under each other on opposite sides of the join.
def foothills(x,d,near,far):
    seam=23.6+.82*sin(.41*x)+.43*cos(.96*x+.291)
    u=fade(.5+(d-seam)/7.8)
    return near+(far-near)*u,u


def trough(x,d):
    z,idx,weights=moor(x,d)
    if d<29:
        z,u=foothills(x,d,lava_level(x,d),z)
        z-=.41*(1-u)**2
    return z,idx,weights


def seep(x,d):
    # The two lobes of a small mineral spring share an irregular silica rim.
    u,v=(x-14.04)/1.99,(d-11.93)/2.21
    lateral=v+.31*u
    a=sqrt((u-.22)**2+1.69*lateral*lateral)
    b=sqrt((u+.48)**2+1.31*(lateral+.18)**2)+.36
    return min(a,b)+.187*grain(x*1.42,d*.85,7)+.057*grain(x*3.4,d*2.3,5)


# The public walk runs from the workshop threshold to the edge of a hot spring.
# Its centreline is also the clearance envelope for the lava field and the moss.
WALK = [(-9.11,7.47,.64),(-9.11,1.6,.75),(-8.5,-3.8,.81),(-9.24,-8.7,.64),
        (-8.71,-12.48,.53),(-7.21,-15.21,.38),(-5.77,-16.12,.32),(-3.41,-16.12,.32)]


def walkway(x,d):
    nearest,level = 99.,0.
    for (a,b,h),(u,v,k) in zip(WALK,WALK[1:]):
        t = clamp(((x-a)*(u-a)+(d-b)*(v-b))/((u-a)**2+(v-b)**2))
        distance = hypot(x-a-t*(u-a),d-b-t*(v-b))
        if distance<nearest:
            nearest,level = distance,h+t*(k-h)
    return nearest,level


def spring(x,d):
    a = hypot((x+4.58)/2.84,(d+9.58)/3.11)
    b = hypot((x+5.45)/1.83,(d+12.09)/2.41)
    return min(a,b)+.139*grain(.91*x,.73*d,15)+.071*grain(2.8*x,2.2*d,27)


def field(x,d):
    z=lava_level(x,d)
    if d>18:
        z,u=foothills(x,d,z,moor(x,d)[0])
        z-=.41*u*u
    clay=sinter=pool=shallows=0.
    if 9.<x<19. and 7.<d<17.:
        r=seep(x,d)
        clay=fade((1.44-r)/.44)
        sinter=fade((1.24-r)/.27)
        pool=fade((.976-r)/.173)
        rim=.173+.125*grain(x*2.2,d*1.9,11)
        z+=fade((1.76-r)/.62)*(.645+rim*(1-pool)-z)
    if -12<x<2 and -19<d<-3:
        r=spring(x,d)
        clay=fade((1.49-r)/.45)
        sinter=fade((1.27-r)/.31)
        pool=fade((1.-r)/.115)
        shallows=pool*(.17+.83*fade((r-.34+.21*grain(x,d,45))/.55))
        rim=.163+.124*grain(x*1.8,d*1.3,19)
        z+=fade((1.68-r)/.59)*(-.17+rim*(1-pool)-z)
    if -11<x<-2 and -18<d<9:
        gap,height=walkway(x,d)
        z-=fade((1.24-gap)/.51)*max(0.,z-height+.15)
    return z,0,(fade((d-14.5-.93*sin(x)-.27*sin(4*x))/4.),clay,sinter,pool,shallows)


terrain('Glacial valley',27,412,122,19,rim+1.6,trough,[heath],['Meadow','Silica','Gravel'])

group('12  •  Eldhraun')
soil = surface('Moss and clinker','888d3c',.95,texture=('364020',(5.8,5.22,4.7),.056))
nt = soil.node_tree
tex = nt.nodes.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value = .48
tex.inputs['Detail'].default_value = 5.8
tex.inputs['Roughness'].default_value = .595
nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],tex.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = .371
ramp.color_ramp.elements[0].color = color('312925')
ramp.color_ramp.elements[1].position = .582
ramp.color_ramp.elements[1].color = color('7c8828')
ramp.color_ramp.elements.new(.449).color = color('55481f')
nt.links.new(tex.outputs[0],ramp.inputs[0])
mottling = nt.nodes.new('ShaderNodeMixRGB')
mottling.inputs[0].default_value = .145
nt.links.new(ramp.outputs[0],mottling.inputs[1])
nt.links.new(nt.nodes['Color Ramp'].outputs[0],mottling.inputs[2])
nt.links.new(mottling.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
deposit(soil,'Heath','4b462e',.81)
deposit(soil,'Clay','986232',.73)
deposit(soil,'Silica','c3b597',.84)
deposit(soil,'Spring','46898b',.964)
deposit(soil,'Shallows','95e6de',.91)
wet=nt.nodes.new('ShaderNodeAttribute')
wet.attribute_name='Spring'
gloss=nt.nodes.new('ShaderNodeMath')
gloss.operation='MULTIPLY_ADD'
gloss.inputs[1].default_value=-.484
gloss.inputs[2].default_value=.95
nt.links.new(wet.outputs['Fac'],gloss.inputs[0])
nt.links.new(gloss.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])
terrain('Lava field',extent+1.8,409 if wide else 323,591,-76 if wide else -111,29,
        field,[soil],['Heath','Clay','Silica','Spring','Shallows'])

# Natural silk finish over spiral-jointed insulation.
silver = surface('Aluminium jacket','dce0e4',.193,.86,('b1b7bf',(1.12,1.76,21),.00158))
steel = surface('Stainless bands','afb6c0',.28,.81)
gasket = surface('Pipe seam','44434b',.48,.57)
surface('Safety ochre','f9a438',.33,.37)
surface('Plate','596473',.29,.78)
surface('Plinth','b9aaa1',.66,texture=('88786c',(4,4,3),.021))
surface('Timber','d69c66',.45,texture=('805332',(16,14,.46),.007))
surface('Charcoal larch','5a5555',.52,texture=('322f31',(10,7,.84),.009))
surface('Roof zinc','697284',.46,.55,('394459',(4,3,2),.006))
surface('Generator','567572',.34,.42)
surface('Lamp glass','ffe3a0',glow=7.2)
surface('Hall glow','ffb65b',glow=.66)


def duct(path,r,mat=silver,fillet=.24):
    # Round elbows with tangent-continuous straight runs.
    pts = [xyz(*p) for p in path]
    curve = [pts[0]]
    for i,p in enumerate(pts[1:-1],1):
        u = p+(pts[i-1]-p).normalized()*min(fillet,(pts[i-1]-p).length*.47)
        v = p+(pts[i+1]-p).normalized()*min(fillet,(pts[i+1]-p).length*.47)
        for j in range(10):
            t = j/9
            curve.append((1-t)**2*u+2*t*(1-t)*p+t*t*v)
    curve.append(pts[-1])
    # Carry a rotation-minimising frame around each bend.
    ts = [(curve[min(i+1,len(curve)-1)]-curve[max(i-1,0)]).normalized() for i in range(len(curve))]
    axis = ts[0].orthogonal().normalized()
    frames = []
    for i,tangent in enumerate(ts):
        axis = (axis-axis.dot(tangent)*tangent).normalized()
        frames.append((axis,tangent.cross(axis)))
    def point(i,j):
        u,v = frames[j]
        return curve[j] + r*(cos(i*pi/12)*u+sin(i*pi/12)*v)
    return grid_mesh('Insulated elbow',24,len(curve)-1,point,mat)


# One centreline for both cameras. Let the mains sweep into the station with a
# little mossy ground still visible beyond the far side of the first bend.
waypoints = [
    (-112,17.6,-.23),(-40,1.1,-.21),(-23,-1.61,0),
    (-12,4.8,.94),(-7.43,7.1,0),(-.25,3.28,0)
]


def route(d):
    for (a,u,s),(b,v,t) in zip(waypoints,waypoints[1:]):
        if d<=b:
            f = (d-a)/(b-a)
            return u+(v-u)*fade(f)+(b-a)*f*(1-f)*(s*(1-f)-t*f)
    return waypoints[-1][1]


jacket = .244
offset = 1.34*jacket+.093
separators = (4.72,7.32)


def tangent(d):
    return (route(d+.006)-route(d-.006))/.012


def trace(d,sign):
    # Fan out after the final bend. Enter each separator square to
    # the platform and pass above its front edge, below the outlets.
    fork,center,_ = waypoints[-1]
    if d>fork:
        start = center+sign*offset
        x = separators[0 if sign<0 else 1]
        return xyz(start+(x-start)*fade((d-fork)/3.96),d,grade(d)+.328)
    side = xyz(1,-tangent(d),0).normalized()
    return xyz(route(d),d,grade(d)+.328*fade((d+6)/5.75)) + side*(sign*offset)


def ring(d,sign):
    axis = (trace(d+.012,sign)-trace(d-.012,sign)).normalized()
    side = axis.cross(up).normalized()
    return trace(d,sign),axis,side,axis.cross(side),jacket


def main_pipe(start,end,sign,steps,sides):
    rings = [ring(start+(end-start)*i/steps,sign) for i in range(steps+1)]
    def sample(i,j):
        p,axis,u,v,r = rings[j]
        return p+(u*cos(i*pi*2/sides)+v*sin(i*pi*2/sides))*r
    pipe = grid_mesh('Steam main',sides,steps,sample,silver)
    # Each short section is a separate mobile draw surface. Give neighbouring
    # sections matching end normals so the reflected stripe crosses the joints.
    pipe.data.normals_split_custom_set_from_vertices([
        (vertex.co-rings[k%(steps+1)][0]).normalized()
        for k,vertex in enumerate(pipe.data.vertices)
    ])


group('10  •  Cross-country pipeline')
for sign in (-1,1):
    main_pipe(-106,-26,sign,158,32)
    d, k = -105,0
    while d<3.83:
        p,t,u,v,r = ring(d,sign)
        rod(p-t*r*.029,p+t*r*.029,r*1.009,gasket,n=36)
        rod(p+t*r*.029,p+t*r*.061,r*1.012,steel,n=36)
        if k%2==0:
            z = field(p.x*C-p.y*S,p.x*S+p.y*C)[0]
            depth = max(.27,p.z-r-z+.43)
            az = atan2(u.y,u.x)
            support = p-up*(r+.13)
            box(support-up*depth*.5,(2.15*r,1.52*r,depth),'Plinth',.019,az)
            box(support+up*.054,(1.74*r,1.3*r,.17),'Plate',.015,az)
            box(support-up*(depth-.04),(2.45*r,1.73*r,.22),'Plinth',.028,az)
            if (sign<0 and k%6==2) or (sign>0 and k in (34,40,46)):
                a = support+sign*u*r*1.58
                chin = a+up*(r*2.42+.19)
                rod(support,a,.067*r,steel,n=8)
                rod(a,chin,.059*r,'Plate',n=8)
                box(chin,(.17*r,.24*r,.17*r),'Light',.018,az)
                box(chin+up*r*.123,(.21*r,.27*r,.054*r),'Plate',.013,az)
                lamp('Cradle light',chin-sign*u*r*.24,61*r*r,.31*r,'ffb456')
                lamp('Pipe wash',chin-sign*u*r*.36,132*r*r,.77*r,'ffbd62',p-sign*u*r*.43)
        d += 1.23+1.24*r
        k += 1

group('09  •  Station inlet')
for sign in (-1,1):
    for i in range(20):
        main_pipe(-26+i*1.5,-24.5+i*1.5,sign,7,32)

group('09  •  Powerhouse')
# Turn the whole hall, including the generator beds, about its front
# corner. Each bay is square to the gable and shares the same eaves.
heading = radians(27)
front = xyz(cos(heading),sin(heading),0)
backward = xyz(-sin(heading),cos(heading),0)


def hall(u,v,h):
    return xyz(-5.32,2.27,deck+h)+u*front+v*backward


def beam(a,b,width,m):
    return rod(hall(*a),hall(*b),width,m,n=8)


def panel(title,points,m):
    return mesh(title,[hall(*v) for v in points],[tuple(range(len(points)))],m)


box(hall(3.5,3.05,-.216),(7.13,6.21,.476),'Plinth',.024,heading-yaw)
panel('Gable end',[(0,0,0),(0,0,2.53),(0,6.1,2.53),(0,6.1,0)],'Charcoal larch')
panel('East end',[(7,0,0),(7,6.1,0),(7,6.1,2.53),(7,0,2.53)],'Charcoal larch')
panel('Larch floor',[(0,0,0),(7,0,0),(7,6.1,0),(0,6.1,0)],'Floor')
panel('Lit interior',[(0,5.98,0),(7,5.98,0),(7,5.98,2.43),(0,5.98,2.43)],'Hall glow')
panel('Lit east wall',[(6.94,.24,.23),(6.94,5.84,.23),(6.94,5.84,2.34),(6.94,.24,2.34)],'Hall glow')
for i in range(2):
    root = i*3.5
    top = 3.55
    wall = [(root,0,0),(root+3.5,0,0),(root+3.5,0,2.47),(root+1.75,0,top),(root,0,2.47)]
    panel('Full-height glazing',wall,glazing)
    for a,b in zip(wall,wall[1:]+wall[:1]):
        if i and a[0]==b[0]==root:
            continue  # the two gables share their central timber post
        beam(a,b,.145,'Timber')
    for j in range(1,6):
        u = j*3.5/6
        beam((root+u,-.03,0),(root+u,-.03,2.47+1.08*(1-abs(u-1.75)/1.75)),.031,trim)
    for z in (.12,.83,1.79,2.43):
        beam((root,-.036,z),(root+3.5,-.036,z),.037,trim)
    for sign in (-1,1):
        # Stop both inner falls at the same valley gutter.
        inner = (sign>0) == (i==0)
        a = root+1.75
        b = a+sign*(1.75 if inner else 1.88)
        eave = top+.12-(top+.12-2.46)*abs(a-b)/1.88
        roof = [(a,-.29,top+.12),(b,-.29,eave),(b,6.19,eave),(a,6.19,top+.12)]
        panel('Standing seam',roof if sign>0 else roof[::-1],'Roof zinc')
        beam(roof[0],roof[1],.103,'Timber')
        if not inner or i==0:
            beam(roof[1],roof[2],.063,steel)
        for j in range(18):
            d = -.24+j*.37
            beam((a,d,top+.14),(b,d,eave+.02),.017,steel)
    beam((root+1.75,-.32,top+.13),(root+1.75,6.25,top+.13),.058,steel)
    panel('High window',[(root,5.94,2.41),(root+1.75,5.94,3.48),(root+3.5,5.94,2.41)],'Hall glow')
    beam((root+.16,2.13,2.13),(root+3.34,2.13,2.13),.052,'Lamp glass')
    group('10  •  Gallery machinery')
    for j in range(3):
        u = root+.67+j*1.08
        p = hall(u,.89,2.22)
        ball(p,(.087,.087,.056),'Lamp glass')
        lamp('Hall pendant',p-up*.04,33,.62,'ffad54',hall(u,1.88,.36))
        beam((u,.89,2.22),(u,.89,2.93),.012,trim)
    a,b = hall(root+.2,1.81,.77),hall(root+3.07,1.81,.77)
    rod(a,b,.46,'Generator',.29,n=32)
    for j in range(7):
        t = .05+.136*j
        rod(a.lerp(b,t),a.lerp(b,t+.028),.504-.178*t,'Brass',n=32)
    beam((root+.11,1.11,.41),(root+3.39,1.11,.41),.046,'Plate')
    for j in range(7):
        u = root+.22+j*.51
        beam((u,1.11,.02),(u,1.11,.42),.017,'Safety ochre')
    for j in range(2):
        u = root+.7+1.87*j
        box(hall(u,1.81,.22),(.52,1.11,.49),'Plate',.023,heading-yaw)
    for t in (.41,1.22,2.81):
        u = root+t
        beam((u,2.08,.19),(u,2.08,1.43),.064,steel)
        beam((u,2.08,1.43),(u+.44,2.08,1.43),.064,steel)
        beam((u+.44,2.08,1.43),(u+.44,2.08,.85),.064,steel)
    for j in range(3):
        u = root+.28+j*1.18
        beam((u,3.91,.01),(u,3.91,2.37),.11,'Charcoal larch')
    beam((root+.12,3.83,1.8),(root+3.41,3.83,1.8),.094,'Generator')
    for v in (.42,2.17,4.16):
        beam((root,v,2.45),(root+3.5,v,2.45),.065,'Timber')
        beam((root,v,2.45),(root+1.75,v,3.42),.068,'Timber')
        beam((root+3.5,v,2.45),(root+1.75,v,3.42),.068,'Timber')
        beam((root+1.75,v,2.45),(root+1.75,v,3.48),.053,'Timber')
    group('09  •  Powerhouse')

group('10  •  Cladding')
for j in range(8):
    d = .4+j*.72
    beam((6.87,d,0),(6.87,d,2.41),.068,'Timber')
for z in (.61,1.94):
    beam((6.87,.39,z),(6.87,5.68,z),.091,'Generator')
for j in (0,1):
    box(hall(6.36,2.99+.84*j,.62),(.61,.77,1.2),'Generator',.021,heading-yaw)
    ball(hall(6.36,2.99+.84*j,1.27),(.27,.31,.19),'Aluminium')
for j in range(44):
    d = .14*j
    beam((-.018,d,0),(-.018,d,2.45),.031,'Charcoal larch')
for j in range(8):
    d = .31+j*.692
    panel('Side light',[(-.065,d,.42),(-.065,d+.53,.42),(-.065,d+.53,1.28),(-.065,d,1.28)],'Strip')
    beam((-.082,d+.26,.42),(-.082,d+.26,1.28),.021,trim)
    beam((-.081,d,.88),(-.081,d+.53,.88),.023,trim)

# A shorter workshop gable steps down towards the pedestrian entrance.
def shed(x,d,w,h,depth):
    def point(u,v,z):
        return xyz(x+u,d+v,deck+z)
    wall = [(-w,0,0),(w,0,0),(w,0,h),(0,0,h+.64),(-w,0,h)]
    mesh('Service wing',[point(*p) for p in wall],[tuple(range(5))],'Charcoal larch')
    mesh('Workshop rear',[point(u,depth,z) for u,_,z in wall[::-1]],
         [tuple(range(5))],'Charcoal larch')
    slab(x,d+depth*.5,deck-.231,2*w+.167,depth+.092,.47,'Plinth')
    slab(x,d-.31,deck-.127,1.16,.646,.211,'Plinth')
    for side in (-1,1):
        slab(x+side*w,d+.5*depth,deck+h*.5,.11,depth,h,'Charcoal larch')
        a = point(0,-.16,h+.69)
        b = point(side*(w+.11),-.16,h)
        roof = [a,b,b+xyz(0,depth+.28,0),a+xyz(0,depth+.28,0)]
        mesh('Workshop roof',roof,[(0,1,2,3) if side>0 else (3,2,1,0)],'Roof zinc')
        rod(a,b,.073,'Timber')
        rod(b,roof[2],.04,steel)
        for j in range(12):
            q = xyz(0,(depth+.21)*j/12,0)
            rod(a+q,b+q,.015,steel,n=8)
    slab(x,d-.047,deck+h*.5,.86,.16,h,'Timber')
    slab(x,d-.14,deck+h*.46,.68,.051,h*.92,'Plate')
    slab(x,d-.18,deck+h*.59,.47,.029,h*.47,'Strip')
    slab(x,d-.20,deck+h*.59,.044,.037,h*.49,trim)
    slab(x,d-.22,deck+h+.04,.39,.078,.069,'Light')
    lamp('Porch',point(0,-.33,h),2.89,.31,'ffc679')


shed(-9.11,8.08,.89,1.87,4.39)
shed(-6.14,11.56,1.68,2.13,4.18)


def spring_walk():
    group('12  •  Hot spring')
    frame = Frame('Hot spring • timber walkway')
    surface('Wet larch','b37c52',.52)
    surface('Wool','efe5cf',.8)
    surface('Shell jacket','dd4021',.55)
    surface('Wool cap','1e4555',.73)
    surface('Face','ce855d',.64)
    # Mitre the boards, sleepers and handrail on the same line at each bend.
    normals = []
    for (x,d,_),(u,v,_) in zip(WALK,WALK[1:]):
        length = hypot(u-x,v-d)
        normals.append(((d-v)/length,(u-x)/length))
    edges = []
    for j,(x,d,z) in enumerate(WALK):
        a,b = normals[max(j-1,0)]
        u,v = normals[min(j,len(normals)-1)]
        scale = (.89 if j>=6 else .58)/(1+a*u+b*v)
        edges.append([(x+s*(a+u)*scale,d+s*(b+v)*scale,z) for s in (-1,1)])
    rng_ = Random(453)
    post = 0
    for j,(start,end) in enumerate(zip(edges,edges[1:])):
        length = hypot(WALK[j+1][0]-WALK[j][0],WALK[j+1][1]-WALK[j][1])
        def p(i,t,h=0.):
            (x,d,z),(u,v,w) = start[i],end[i]
            return x+t*(u-x),d+t*(v-d),z+t*(w-z)+h
        boards = round(length/.19)
        frame.face([p(0,0,-.024),p(0,1,-.024),p(1,1,-.024),p(1,0,-.024)],'Charcoal larch')
        for k in range(boards):
            a,b = k/boards,(k+.94)/boards
            frame.face([p(0,a),p(0,b),p(1,b),p(1,a)],rng_.choice(('Timber','Wet larch','Timber')))
        n = round(length/1.38)
        for i in (0,1):
            for h,r,mat in ((-.058,.075,'Wet larch'),(.43,.016,'Stainless bands'),(.79,.038,'Timber')):
                frame.tube(p(i,0,h),p(i,1,h),r,mat)
            for k in range(n+(j==len(WALK)-2)):
                x,d,z = p(i,k/n)
                bottom = field(x,d)[0]-.35
                frame.box(x,d,(bottom+z+.8)*.5,.094,.094,z+.8-bottom,'Charcoal larch')
                if (post+k)%4==(0 if i else 2):
                    frame.box(x,d,z+.868,.113,.113,.147,'Lamp glass')
                    frame.box(x,d,z+.961,.149,.149,.054,'Plate')
                    frame.light('Path light',(x,d,z+.87),5.,.167,'ffb760')
                else:
                    frame.box(x,d,z+.8,.102,.102,.082,'Safety ochre')
        post+=n
    for h,r in ((.43,.016),(.79,.038)):
        frame.tube(p(0,1,h),p(1,1,h),r,'Timber')
    # One visitor pauses with a camera. The other is still walking up the ramp.
    for x,d,z,a,photo in ((-4.47,-15.91,.32,-22,True),(-8.93,-11.,.574,-151,False)):
        f = frame.child(x,d,z,a,name='Hot spring • walkers')
        shell = 'Shell jacket' if photo else 'Safety ochre'
        for s in (-1,1):
            foot = (s*.118,s*(.07 if photo else .18))
            f.box(*foot,.061,.14,.27,.12,'Charcoal larch')
            f.tube((*foot,.106),(s*.086,0,.788),.067,'Wool cap',.099)
            elbow = (s*.247,.194 if photo else -s*.16,1.077)
            wrist = (s*.107,.306,1.45) if photo else (s*.26,.11-s*.25,.921)
            f.tube((s*.157,.055,1.26),elbow,.093,shell,.076)
            f.tube(elbow,wrist,.079,shell,.057)
            f.lump(*wrist,.059,.064,.063,'Face')
        f.tube((0,.01,.705),(0,.043,1.266),.196,shell,.209,n=9)
        f.lump(0,.02,1.244,.224,.193,.171,shell,n=9,bands=4)
        f.lump(0,-.159,1.049,.172,.133,.255,'Plate',n=9,bands=5)
        f.box(0,-.277,1.096,.204,.018,.034,'Wool')
        f.lump(0,.08,1.486,.118,.127,.157,'Face',n=9,bands=5)
        f.lump(0,.056,1.594,.144,.151,.121,'Wool' if photo else 'Wool cap',n=9,bands=5)
        if photo:
            f.box(0,.285,1.49,.227,.141,.152,'Pipe seam')
            f.tube((0,.321,1.49),(0,.492,1.49),.071,'Plate')
    finish()


spring_walk()

group('09  •  Steam separation')
slab(4.29,10.47,2.01,7.70,4.18,2.95,'Charcoal larch')
slab(4.29,10.47,3.52,7.91,4.39,.23,'Roof zinc')
slab(4.29,10.47,.471,7.88,4.31,.378,'Plinth')
slab(5.94,5.92,.53,6.93,5.86,.26,'Plinth')
slab(5.95,6.055,1.48,6.66,4.29,.23,'Plate')
for x in (3.02,4.62,7.17,8.88):
    for d in (4.31,7.42):
        slab(x,d,1.07,.18,.19,.82,'Plate')
for x in separators:
    d = 5.17
    a = xyz(x,d,1.58)
    rod(a,xyz(x,d,5.47),.754,silver,n=64)
    rod(a,xyz(x,d,1.89),.782,steel,n=64)
    group('10  •  Separator details')
    ball(xyz(x,d,5.46),(.749,.749,.46),silver)
    for h in (1.91,2.71,3.46,4.19,4.94,5.45):
        rod(xyz(x,d,h),xyz(x,d,h+.027),.767,steel,n=48)
    duct([(x,d,5.79),(x,d,7),(x-1.34,d+.28,7),(x-1.34,d+.28,3.34),
          (x-1.34,8.58,3.34)],.226,fillet=.43)
    duct([(x,d,2.48),(x,4.15,2.48),(x+1.21,4.15,2.48),
          (x+1.21,4.15,.69)],.165,fillet=.35)
    rod(xyz(x+1.21,4.15,.653),xyz(x+1.21,4.15,.754),.235,steel,n=24)
    rod(xyz(x+1.21,4.15,1.571),xyz(x+1.21,4.15,1.643),.213,steel,n=24)
    group('09  •  Steam separation')

group('10  •  Pipework and gantries')


def rail(a,b,h=.57):
    a,b = xyz(*a),xyz(*b)
    count = max(2,round((a-b).length/.59))
    for z in (h*.45,h):
        rod(a+up*z,b+up*z,.021,'Safety ochre',n=8)
    for j in range(count+1):
        p = a.lerp(b,j/count)
        rod(p,p+up*h,.018,'Safety ochre',n=8)


for a,b in [((2.78,3.94,1.59),(4.09,3.94,1.59)),((5.46,3.94,1.59),(6.53,3.94,1.59)),
            ((8.03,3.94,1.59),(9.22,3.94,1.59)),((2.77,3.94,1.59),(2.77,6.03,1.59)),
            ((2.77,6.81,1.59),(2.77,8.14,1.59)),((9.22,3.94,1.59),(9.22,8.14,1.59)),
            ((.45,8.34,3.64),(4.89,8.34,3.64)),((5.54,8.34,3.64),(8.17,8.34,3.64)),
            ((8.17,8.34,3.64),(8.17,12.6,3.64))]:
    rail(a,b)
# The stair faces the aisle between the hall and the separator deck.
slab(1.998,6.42,.482,1.731,1.084,.358,'Plinth')
for i in range(1,6):
    slab(1.39+i*.223,6.42,.632+i*.156,.239,.79,.055,steel)
for d in (6.03,6.81):
    rod(xyz(1.392,d,.64),xyz(2.731,d,1.578),.058,'Plate',n=6)
    rail((1.392,d,.66),(2.73,d,1.595))
for x in (1.34,2.05,7.45):
    slab(x,10.81,3.86,.51,1.26,.44,'Plate')
    for k in range(5):
        slab(x,10.17,3.69+.071*k,.46,.045,.029,steel)
    slab(x,10.81,4.12,.56,1.34,.079,steel)
for j in range(38):
    x = .504+.204*j
    slab(x,8.33,2.07,.052,.091,2.83,'Charcoal larch',0)
for a in (2.51,4.29,6.61,7.74):
    slab(a,8.19,2.58,.91,.18,.68,'Blue steel')
    for j in (-1,0,1):
        slab(a+j*.274,8.07,2.58,.238,.061,.51,'Strip')
for x in separators:
    for j in range(9):
        a = pi+pi*(j+.5)/9
        p = xyz(x+.753*cos(a),5.17+.753*sin(a),1.91)
        rod(p,p+up*3.55,.009,steel,n=6)
    for z in (5.83,6.28):
        rod(xyz(x,5.17,z),xyz(x,5.17,z+.043),.258,steel,n=28)
    for z in (3.76,4.51,5.91):
        rod(xyz(x-1.34,5.45,z),xyz(x-1.34,5.45,z+.023),.243,gasket,n=28)
    p = xyz(x-.72,4.16,3.89)
    rod(p,xyz(x-.36,5.17,3.89),.048,'Plate',n=16)
    rod(p-up*1.69,p+up*1.31,.032,'Safety ochre',n=10)
    for j in range(6):
        q = p+up*(j*.49-1.37)
        rod(q,q+xyz(.22,.55,0),.019,steel,n=8)
# Route the ladder from the working platform up to the roof opening.
for a,x in ((4.988,4.89),(5.448,5.54)):
    rod(xyz(a,8.082,1.58),xyz(a,8.082,4.21),.035,steel)
    for z in (1.71,2.52,3.48):
        rod(xyz(a,8.082,z),xyz(a,8.41,z),.026,'Plate')
    rod(xyz(a,8.082,4.21),xyz(x,8.34,4.21),.028,'Safety ochre')
for j in range(11):
    z = 1.76+j*.181
    rod(xyz(4.988,8.082,z),xyz(5.448,8.082,z),.023,steel,n=10)
for sign,x in zip((-1,1),separators):
    first = trace(4,sign)
    rod(first,xyz(x,5.11,first.z),jacket,silver,n=32)
    for d in (4.041,4.12):
        rod(xyz(x,d,first.z),xyz(x,d+.054,first.z),.285,steel,n=32)
    rod(xyz(x,4.093,first.z),xyz(x,4.123,first.z),.266,gasket,n=32)
duct([(7.3,5.68,3.04),(7.3,3.74,3.04),(9.67,3.74,3.04),(9.67,3.74,.91),
      (9.67,9.21,.91),(8.04,9.21,.91)],
     .176,fillet=.37)
for d in (4.73,6.63,8.53):
    slab(9.67,d,.53,.46,.32,.412,'Plinth')
    slab(9.67,d,.737,.401,.286,.043,'Plate')
for j in range(5):
    x = 7.61+.39*j
    rod(xyz(x,3.74,3.04),xyz(x+.025,3.74,3.04),.19,steel,n=24)
for j in range(4):
    z = 1.14+.48*j
    rod(xyz(9.67,3.74,z),xyz(9.67,3.74,z+.029),.187,steel,n=24)

# Localised amber pools on the steel cladding and inlets.
for a in (3.17,5.91,8.68):
    q = xyz(a,3.86,2.14)
    ball(q,(.071,.071,.049),'Lamp glass')
    lamp('Platform light',q,.68,.14,'ffb465')
for a in separators:
    q = xyz(a-.68,4.04,1.94)
    lamp('Jacket wash',q,24,.71,'ffd39b',xyz(a,4.79,4.37))
    lamp('Inspection light',xyz(a-.86,2.27,2.61),11,1.44,'ffbf86',xyz(a,4.71,4.61))
for u in (.14,3.5,6.86):
    q = hall(u,-.17,2.04)
    ball(q,(.051,.051,.081),'Lamp glass')
    lamp('Exterior light',q,5.2,.22,'ffad67')
for u in (1.75,5.25):
    lamp('Window spill',hall(u,-.61,.95),6.74,.68,'ffb250',hall(u,-2.14,-.22))
for x in (3.4,5.93):
    lamp('High bay',xyz(x-.41,5.03,4.11),16,.47,'ffad64',xyz(x,5.61,6.78))
    rod(xyz(x,8.02,3.46),xyz(x,8.02,4.74),.031,steel,n=10)
    box(xyz(x,8.02,4.74),(.28,.21,.13),'Plate',.029,-yaw)
    box(xyz(x,7.89,4.72),(.21,.061,.078),'Lamp glass',.006,-yaw)
    lamp('Service light',xyz(x,7.73,4.7),8,.16,'ffb461')

# Only the steam is exported on the moving alpha plate. Its opacity depends on
# position and view direction, never on lighting or the animation clock.
group('11  •  Fumaroles')
# Trace all of the intersecting wisps so roulette doesn't dither the cutout.
sc.cycles.min_transparent_bounces = 32
sc.cycles.transparent_max_bounces = 32


def steam_shader():
    mat = surface('Vapour geothermal','fff6ef',.89)
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',.86*lighting[phase][4],f)
    light = nt.nodes.new('ShaderNodeAttribute')
    light.attribute_name = 'Steam rim'
    mix = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(light.outputs['Fac'],mix.inputs[0])
    for f,phase in moments:
        tint = {'dawn':'ffdfc6','day':'ffffff','evening':'ffc586',
                'dusk':'ffc29c','night':'c1d4ff'}[phase]
        shade = {'dawn':'a59c9c','day':'a1abcd','evening':'9f96a3',
                 'dusk':'92859c','night':'7388b3'}[phase]
        key(mix.inputs[1],'default_value',color(shade),f)
        key(mix.inputs[2],'default_value',color(tint,1.35),f)
    nt.links.new(mix.outputs[0],bs.inputs['Emission Color'])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    emission = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(mix.outputs[0],emission.inputs[0])

    def op(kind,a,b):
        calc = nt.nodes.new('ShaderNodeMath')
        calc.operation = kind
        for j,value in enumerate((a,b)):
            if isinstance(value,(float,int)):
                calc.inputs[j].default_value = value
            else:
                nt.links.new(value,calc.inputs[j])
        return calc.outputs[0]

    coord = nt.nodes.new('ShaderNodeNewGeometry')
    texture = nt.nodes.new('ShaderNodeTexNoise')
    texture.inputs['Scale'].default_value = 1.22
    texture.inputs['Detail'].default_value = 4.8
    texture.inputs['Distortion'].default_value = .49
    nt.links.new(coord.outputs['Position'],texture.inputs['Vector'])
    # Emission and transmission leave no diffuse closure to sample. A soft
    # directional gradient supplies the sunlit edges without changing opacity.
    glow = nt.nodes.new('ShaderNodeVectorMath')
    glow.operation = 'DOT_PRODUCT'
    nt.links.new(coord.outputs['Normal'],glow.inputs[0])
    glow.inputs[1].default_value = xyz(-.82,.13,.55)
    gain = nt.nodes.new('ShaderNodeValue')
    for f,phase in moments:
        strength = {'day':1.81,'night':1.45,'dawn':2.07,'evening':2.17,'dusk':1.86}[phase]
        key(gain.outputs[0],'default_value',strength*lighting[phase][4],f)
    radiance = op('ADD',.94,op('MULTIPLY',glow.outputs['Value'],.37))
    nt.links.new(op('MULTIPLY',gain.outputs[0],radiance),emission.inputs[1])
    travel = nt.nodes.new('ShaderNodeAttribute')
    travel.attribute_name = 'Steam age'
    base = op('SUBTRACT',1,travel.outputs['Fac'])
    density = op('MULTIPLY',op('POWER',texture.outputs[0],3.25),3.12)
    edge = op('POWER',op('SUBTRACT',1,nt.nodes.new('ShaderNodeLayerWeight').outputs['Facing']),1.44)
    extinction = op('MULTIPLY',density,op('MULTIPLY',op('POWER',base,.92),edge))
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(extinction,mix.inputs[0])
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(emission.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return mat


vapour = steam_shader()


def fumarole(start,height,spread,drift,seed):
    def shade(puff,offset=None):
        shading = puff.data.attributes.new('Steam rim','FLOAT','POINT')
        values = []
        for v in puff.data.vertices:
            dx = v.co.x if offset is None else v.co.x*C-v.co.y*S
            dz = v.co.z
            if offset is not None:
                dx += offset[0]
                dz += offset[1]
            t = clamp(dz/height)
            axis = drift*(.59*t+.41*t**1.28)
            values.append(fade(.43+.54*(axis-dx)/(spread*(.09+.78*t))))
        shading.data.foreach_set('value',values)
        puff.visible_diffuse = puff.visible_glossy = puff.visible_shadow = False

    for k in range(2):
        def point(i,j):
            a,t = i*pi/23,j/83
            phase = k*2*pi/3 + seed
            curl = 2.4*pi*t+phase
            turbulence = .33*grain(2.4*cos(a)+seed,2.4*sin(a),13*t+phase)
            turbulence += .19*grain(4.85*cos(a),4.85*sin(a),25*t+phase)
            boil = 1 + .17*sin(23*t+phase)+.08*cos(15*t+phase-a)
            radius = spread*(.061+.462*t**.89)*(boil+.37*turbulence)*(1-.985*t**10)
            x = drift*(.59*t+.41*t**1.28) + .14*t*spread*sin(t*15+seed)
            y = .24*spread*sin(18*t+seed)
            z = height*t + .21*spread*t*sin(19*t+phase)
            lateral = radius*cos(a) + spread*(.026+.43*t)*sin(curl)
            updraft = (.34+.34*t)*lateral
            return Vector((x+lateral,
                           y+radius*sin(a)+spread*(.09+.65*t)*cos(curl),
                           z-updraft+.036*radius*cos(5*a+22*t)))
        puff = grid_mesh('Wind • geothermal steam',46,83,point,vapour)
        age = puff.data.attributes.new('Steam age','FLOAT','POINT')
        age.data.foreach_set('value',[.22+.78*j/83 for j in range(84)]*47)
        puff.location = start
        puff.rotation_euler.z = -yaw
        shade(puff)

    for k in range(21):
        t = .091+.042*k
        x = drift*(.59*t+.41*t**1.28) + spread*rand(-1,1)*(.12+.81*t)
        y = spread*rand(-.56,.58)*t
        z = height*t
        r = spread*rand(.55,.92)*(.26+1.16*t)
        # The portrait cutout starts at .22 of the frame. Leave a margin for drift.
        r = min(r,(height*1.049-z)/1.16)
        puff = ball(start+xyz(x,y,z),(r,r*.86,r*1.12),vapour)
        puff.name = 'Wind • geothermal billow'
        shade(puff,(x,z))
        attr = puff.data.attributes.new('Steam age','FLOAT','POINT')
        attr.data.foreach_set('value',[min(1,t*.91)]*len(puff.data.vertices))


vent = (.94,9.26)
slab(*vent,3.76,.78,.78,.31,'Plate')
rod(xyz(*vent,3.72),xyz(*vent,4.28),.236,silver,n=36)
rng.seed(9214)
fumarole(xyz(*vent,4.12),9.38,2.17,8.36,.4)
for x,d,h in [(-9.49,21,3.02),(8.72,19.9,3.72)]:
    footing=field(x,d)[0]
    p = xyz(x,d,max(1.68,footing+.53))
    rod(xyz(x,d,footing-.45),p,.182,steel,n=24)
    rod(p-up*.136,p-up*.081,.236,'Plate',n=24)
    fumarole(p-.1*up,h,.79*h/3,1.06*h,x)

# The station and the curved silver jackets reflect a narrow warm horizon
# and cool skylight. These cards appear only to glossy rays.
def horizon(side):
    mat = surface('Iceland horizon','efcdaa')
    nt = mat.node_tree
    xyz_node = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],xyz_node.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    ramp.color_ramp.elements[0].color = color('251f24')
    for t,gain in [(.178,.22),(.223,.52),(.263,5.97),(.328,1.33),(.48,.92),(.86,.87)]:
        stop = ramp.color_ramp.elements.new(t)
        for f,phase in moments:
            tint = ('c2dcff' if t>.3 else 'ffae61') if phase!='night' else '90a3cd'
            if phase=='day':
                tint = 'c3d9ff' if t>.41 else 'fff1e9'
            factor = {'day':1.2,'evening':1.,'dawn':.95,'night':.24,'dusk':.58}[phase]
            if phase=='night' and t==.263 and side==-1:
                tint,factor = 'ffa338',.57
            key(stop,'color',color(tint,gain*factor),f)
    nt.links.new(xyz_node.outputs['Z'],ramp.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(ramp.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    if side==0:
        points = [xyz(x,71,z) for x,z in [(-22,-16),(22,-16),(22,75),(-22,75)]]
    else:
        points = [xyz(side*22,d,z) for d,z in [(-119,-10),(71,-10),(71,47),(-119,47)]]
    ob = far_mesh('Metal reflection',points,[(0,1,2,3)],mat)
    ob.visible_glossy = True
    ob.visible_camera = False


horizon(-1)
horizon(1)
horizon(0)

group('12  •  Moss cushions')
# The solid clumps of woolly fringe-moss pick up grazing light above the lava.
# Use closed, irregular rings to model the broken crags and their softer caps.
outcrops = Batch(moss+crust)


def hummock(x,d,z,r,l,h,idx):
    rocky = idx>=3
    sides = 19 if rocky else 11
    layers = 12 if rocky else 7
    start = len(outcrops.vs)
    outcrops.vs.append(xyz(x,d,z-h))
    seed = rand(.5,9)
    for j in range(1,layers):
        b = pi*(j/layers-.5)
        for i in range(sides):
            a = 2*pi*i/sides
            u,v,w = cos(a)*cos(b),sin(a)*cos(b),sin(b)
            lump = grain(1.2*u,1.27*v,seed+w)
            fissure = grain(3.7*u,2.87*v,seed+2.1*w)
            rough = .57*lump+.35*fissure if rocky else .32*lump+.16*fissure
            scale = 1+rough*(1-w**8)
            dx = (u*scale+.16*w*sin(seed))*r
            dy = v*scale*l
            dz = (w*scale+.12*u*cos(seed))*h
            outcrops.vs.append(xyz(x+dx,d+dy,z+dz))
            k = start+1+(j-1)*sides
            a0,a1 = k+i,k+(i+1)%sides
            outcrops.fs.append((start,a1,a0) if j==1 else (a0-sides,a1-sides,a1,a0))
            outcrops.ids.append(idx)
    top = len(outcrops.vs)
    outcrops.vs.append(xyz(x,d,z+h*.97))
    for i in range(sides):
        outcrops.fs.append((top-sides+i,top-sides+(i+1)%sides,top))
        outcrops.ids.append(idx)


def lava(x,d,r,covered):
    z = field(x,d)[0]-.24*r
    height = r*rand(.61,1.08)
    length = r*rand(1.14,1.92)
    hummock(x,d,z,r,length,height,choose([3,4]))
    for j in range(6 if covered else 2):
        a = rand(0,2*pi)
        t = rand(.12,.94) if covered else rand(.81,1.23)
        u = x+r*t*cos(a)
        v = d+length*t*sin(a)
        s = r*rand(.44,.76)
        level = max(field(u,v)[0],z+height*max(0,.89-.77*t*t))
        hummock(u,v,level-.12*s,s,1.54*s,s*rand(.45,.69),choose([0,0,1]))


def free_space(x,d,r):
    if -14<x<4 and -21<d<10:
        if spring(x,d)<1.24+r or walkway(x,d)[0]<.94+2*r:
            return False
    if 1.1-r<d<16+r and abs(x)<9.9+r:
        return False
    if 8.<x<20. and 6.<d<18. and seep(x,d)<1.32+r:
        return False
    # Clear the full width normal to the pipes, including the cradle feet.
    if d<5 and abs(route(d)-x)<(r+offset+1.25*jacket)*sqrt(1+tangent(d)**2):
        return False
    return True


rng.seed(3553)
near = -66 if wide else -95
for i in range(124 if wide else 111):
    x = rand(-extent,extent)
    d = rand(near,20)
    r = rand(.16,1.25)*clamp(.62-.0087*d)
    if free_space(x,d,r):
        lava(x,d,r,i%4!=0)
for x,d,r,cap in [(-11.89,-10.5,1.35,False),(-9.66,-21,1.55,True),(-6.5,-29,1.34,True),
                  (-9.2,-46,1.98,False),(-8.48,-69,2.33,True),(-6.63,-80,2.29,False),
                  (9.7,-32,1.49,False),(8.2,-39,1.46,True),(8.3,-58,1.05,True)]:
    if wide:
        x *= 1.58
        d *= .65
    lava(x,d,r,cap)
for i in range(161):
    x,d = rand(-extent,extent),rand(near,9)
    r = rand(.25,.78)
    if free_space(x,d,r):
        for j in range(4):
            u,v = x+rand(-r,r),d+rand(-r,r)
            z = field(u,v)[0]
            hummock(u,v,z-.09*r,r*1.19,r*1.69,r*rand(.22,.42),choose([0,0,1,2]))
for i in range(143):
    x,d = rand(-extent,extent),rand(-4.12,2)
    if free_space(x,d,.21):
        r = rand(.12,.42)
        z = field(x,d)[0]
        hummock(x,d,z-.13*r,r,r*1.49,r*rand(.42,.92),choose([0,1,3]))
for i in range(2510):
    x,d = rand(-extent,extent),rand(near,12)
    if free_space(x,d,.01):
        h = rand(.137,.36)
        p = xyz(x,d,field(x,d)[0]-.027)
        tuft(p,h,h*1.63,21,1 if i%7==0 else 0)
cushions = outcrops.flush('Mossy clinker').data
cushions.polygons.foreach_set('use_smooth',[True]*len(cushions.polygons))
tussock.flush('Arctic grasses')

# --- What stands on the plain ---------------------------------------------------------------------

group('12  •  Far plain')
spring_mist = bd.plume('Warm spring',-3.34,-9.52,-.18,1.58,mouth=.55,lean=1.33,wide=.64,
                       haze=.13,seed=163,paint=False)
density = spring_mist.data.attributes['Cover'].data
share = np.empty(len(density),np.float32)
density.foreach_get('value',share)
density.foreach_set('value',.29*share)
dice = Random(1783)
kept = [(*pool[:2],pool[2]*1.3,pool[3]*1.45),(*tun[:2],tun[2]*1.12,tun[3]*1.15),(*yard[:2],yard[2]*1.12,yard[3]*1.2)]


def deep(v,z):
    """How far away level ground at the height z appears at v."""
    return lens.d+(z-lens.z)*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)


def stand(u,v,lift=0.):
    """The place on the plain that appears at (u, v). Nothing may stand beyond the rim, where the ground drops away."""
    z,last = .6,rim-1.8
    d = min(last,deep(v,z))
    for _ in range(12):
        x = lens.x+u/lens.scale(d,z)
        z = .5*(z+trough(x,d)[0])
        d = min(last,deep(v,z))
    return lens.x+u/lens.scale(d,z),d,trough(x,d)[0]+lift


def metre(v):
    """Model metres for one real metre. Whatever stands higher in the picture is drawn smaller."""
    return .088-.0075*(v-2.7)


def air(v):
    """Share of haze for a thing that stands at v."""
    return .06+.065*max(0.,v-2.2)


def local(at,m,turn=0.):
    """p(a, q, h) turns real metres to the right, inwards and up into the scene."""
    (x,d,z),c,s = at,cos(turn),sin(turn)
    return lambda a,q,h: (x+m*(a*c-q*s),d+m*(a*s+q*c),z+m*h)


def solid(b,p,loops,mat,caps=True):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h,w,l,*off in loops:
        a,q = (*off,0.,0.)[:2]
        rows.append([p(a+i*w/2,q+j*l/2,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
    rings(b,rows,mat,caps)


def pane(b,f,u,low,w,h,mat,out=.08):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-w/2,low,out),f(u+w/2,low,out),f(u+w/2,low+h,out),f(u-w/2,low+h,out)],mat)


for i,(tone,glow) in enumerate((('ffc672',2.5),('f7ab58',1.7),('',0.),('',0.))):
    glazed = surface('Far window %d'%i,('39434a','39434a','4a5660','2c343a')[i],.24,.1,glow=glow)
    if glow:
        glazed.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


def house(b,at,m,turn,w,l,eave,rise,wall,roof,*,bays=3,lit=.8,trim='f6f1e6',door=None,base=.5):
    """A house in painted iron with its ridge parallel to the front."""
    p = local(at,m,turn)
    solid(b,p,[(-3.,w+.3,l+.3),(base,w+.3,l+.3)],'8b857d')
    solid(b,p,[(base,w,l),(eave,w,l)],wall)
    for i in (-1,1):
        end = [p(i*w/2,l/2,eave),p(i*w/2,-l/2,eave),p(i*w/2,0,eave+rise)]
        b.face(end if i < 0 else end[::-1],wall)
        lid = [p(e*(w/2+.45),-i*s*(l/2+.45),eave+rise*(1-s)-.3*s+.14) for e,s in ((-1,1),(1,1),(1,0),(-1,0))]
        b.face(lid if i > 0 else lid[::-1],roof)
        for e in (-1,1):
            x = e*(w/2+.47)
            board = [p(x,-i*(l/2+.45),eave-.2),p(x,0,eave+rise+.16),p(x,0,eave+rise-.4),p(x,-i*(l/2+.45),eave-.7)]
            b.face(board,trim)
            b.face(board[::-1],trim)
    walls = (lambda u,h,out: p(u,-l/2-out,h)),(lambda u,h,out: p(w/2+out,u,h)),(lambda u,h,out: p(-w/2-out,-u,h))
    for f,span,n in zip(walls,(w,l,l),(bays,2*(bays > 0),2*(bays > 0))):
        for i in range(n):
            u = ((i+.5)/n-.5)*span*.92
            if f is walls[0] and door and i == n//2:
                pane(b,f,u,base,1.4,2.5,door)
                continue
            pane(b,f,u,base+.85,1.75,1.75,trim)
            pane(b,f,u,base+1.05,1.25,1.35,'Far window %d'%(dice.choice((0,0,1)) if dice.random() < lit else dice.choice((2,3))),.16)
    return p


def pylon(b,at,tall,turn,mat='7d848a'):
    """A lattice tower with one wide arm. Returns the ends of the insulators."""
    x,d,z = at
    c,s = cos(turn),sin(turn)
    p = lambda a,q,h: (x+tall*(a*c-q*s),d+tall*(a*s+q*c),z+tall*h)
    r = .0115*tall
    steps_ = (0.,.12),(.32,.074),(.58,.043),(.8,.026),(1.,.007)
    for (h,w),(k,e) in zip(steps_,steps_[1:]):
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            b.tube(p(i*w,j*w,h),p(i*e,j*e,k),r,mat,n=3)
        b.tube(p(-w,-w,h),p(e,-e,k),.7*r,mat,n=3)
        b.tube(p(w,-w,h),p(-e,-e,k),.7*r,mat,n=3)
    ends = []
    for a in (-.3,0.,.3):
        if a:
            b.tube(p(0,0,.86),p(a,0,.8),.8*r,mat,n=3)
            b.tube(p(0,0,.78),p(a,0,.8),.8*r,mat,n=3)
        b.tube(p(a,0,.8),p(a,0,.73),.9*r,'dfe4e4',n=3)
        ends.append(p(a,0,.73))
    return ends


def wires(b,runs,sag=.2,r=.0085):
    for one,two in zip(runs,runs[1:]):
        for (x,d,z),(i,j,h) in zip(one,two):
            points = [(x+(i-x)*t,d+(j-d)*t,z+(h-z)*t-sag*4*t*(1-t)) for t in (0,.25,.5,.75,1)]
            for a,e in zip(points,points[1:]):
                b.tube(a,e,r,'4e555c',n=3)


# --- The second station: six glazed gables in a row like the hall in front, and three stacks that steam.

bays,pitch,aisle = 6,9.,15.
at = stand(yard[0]+.1,yard[1]-.12)
works = city_parts()
p = local((at[0],at[1],at[2]+.03),metre(yard[1]),.3)
span = bays*pitch
solid(works,p,[(-5.,span+5,aisle+7),(.5,span+5,aisle+7)],'9a938a')
solid(works,p,[(.5,span,aisle),(6.4,span,aisle)],'4d4643')
for i in range(bays):
    a = -span/2+i*pitch
    gable = lambda points,out: [p(a+u,-aisle/2-out,h) for u,h in points]
    works.face(gable(((0,6.4),(pitch,6.4),(pitch/2,10.2)),0),'4d4643')
    works.face([p(a+pitch,aisle/2,6.4),p(a,aisle/2,6.4),p(a+pitch/2,aisle/2,10.2)],'4d4643')
    works.face(gable(((.8,1.1),(pitch-.8,1.1),(pitch-.8,6.1),(pitch/2,9.1),(.8,6.1)),.1),'Far window %d'%(i%2))
    for u,h in ((.45,6.4),(2.6,7.9),(pitch/2,9.6),(pitch-2.6,7.9),(pitch-.45,6.4)):
        works.face(gable(((u-.16,.6),(u+.16,.6),(u+.16,h-.3),(u-.16,h-.3)),.3),'c28a57' if u in (.45,pitch-.45) else '3d3a3a')
    works.face(gable(((.5,4.),(pitch-.5,4.),(pitch-.5,4.3),(.5,4.3)),.4),'3d3a3a')
    for s in (-1,1):
        q0,q1 = -aisle/2-1.,aisle/2+.6
        lid = [p(a+pitch/2,q0,10.55),p(a+pitch/2+s*pitch/2,q0,6.75),p(a+pitch/2+s*pitch/2,q1,6.75),p(a+pitch/2,q1,10.55)]
        works.face(lid if s > 0 else lid[::-1],'7a8799')
        edge_ = [p(a+pitch/2,q0-.05,10.6),p(a+pitch/2,q0-.05,9.9),p(a+pitch/2+s*pitch/2,q0-.05,6.1),p(a+pitch/2+s*pitch/2,q0-.05,6.8)]
        works.face(edge_ if s < 0 else edge_[::-1],'c28a57')
mouths = []
for k,(a,q,tall) in enumerate(((-15.,14.,25.),(-5.,15.,27.),(5.,16.,25.))):
    x,d,z = p(a,q,0)
    m = metre(yard[1])
    lathe(works,x,d,[(z-.2,2.*m),(z+m*tall*.5,1.75*m),(z+m*tall,1.6*m)],'cdd3d6',12)
    lathe(works,x,d,[(z+m*tall*.86,1.95*m),(z+m*tall*.9,1.95*m)],'b5442f',12)
    lathe(works,x,d,[(z+m*tall,1.9*m),(z+m*(tall+.7),1.9*m)],'7b8389',12)
    works.block(x,d-2.*m,z+m*tall*.93,.03,.03,.03,bd._spark('ff4a30',9.))
    mouths.append((x,d,z+m*(tall+.7)))
# The switchyard at the end of the hall.
gantry = [p(span/2+5+3.4*i,3.,0) for i in range(3)]
for x,d,z in gantry:
    for s in (-.07,.07):
        works.tube((x+s,d,z-.2),(x+s,d,z+.62),.014,'8d959b',n=4)
    works.tube((x-.1,d,z+.6),(x+.1,d,z+.6),.018,'8d959b',n=4)
solid(works,p,[(-2.,13.,9.,span/2+8.,0),(.55,13.,9.,span/2+8.,0)],'8a847c')
for k in (0,1):
    solid(works,p,[(.5,3.4,2.6,span/2+5.5+5*k,-2.2),(3.2,3.4,2.6,span/2+5.5+5*k,-2.2)],'5c6d77')
bd.veil(works,air(yard[1]),.1).draw('Second station',0,0,0)
for k,(x,d,z) in enumerate(mouths):
    bd.plume('Second station %d'%k,x,d,z,(1.35,1.6,1.35)[k],mouth=.1,lean=.8,wide=.16,haze=.12,seed=11+k,paint=False)

# The line leaves over the shoulder.
line = city_parts()
runs = [[(x,d,z+.6) for x,d,z in gantry]]
for (u,v),tall in zip(((-11.2,3.7),(-12.,4.3),(-12.8,4.8),(-13.7,5.3),(-14.7,5.75)) if wide else ((-7.0,3.5),(-7.75,4.08),(-8.5,4.55),(-9.35,5.),(-10.3,5.4)),
                      (2.25,1.95,1.65,1.4,1.2)):
    kept.append((u,v,.5,.2))
    runs.append(pylon(line,stand(u,v,-.05),tall,.45))
wires(line,runs)
bd.veil(line,.17).draw('Line over the shoulder',0,0,0)

# --- The lagoon: milky water over silica, a bath house of dark boards on its shore ----------------------

milk = surface('Silica water','63bfd8',.2,texture=('4aaccb',(.5,.34,1.),.002))
g = bd._Graph(milk)
g.bs.inputs['Specular IOR Level'].default_value = .22
g.bs.inputs['Emission Color'].default_value = color('5fc3dc')
g.set(g.bs.inputs['Emission Strength'],g.daily(dict(day=.05,dawn=.07,evening=.1,dusk=.09,night=.06)))
deposit(milk,'Shallow','c4e6e6',.9)
bd._fade(milk,.09,.05)
shallow = []


def sheet(i,j):
    t,s = i*2*pi/120,j/20*1.3
    u,v = pool[0]+pool[2]*s*cos(t),pool[1]+pool[3]*s*sin(t)
    d = deep(v,LAGOON)
    x = lens.x+u/lens.scale(d,LAGOON)
    shallow.append(fade((shore(x,d)-.66)/.36))
    return xyz(x,d,LAGOON)


grid_mesh('Silica lagoon',120,20,sheet,milk).data.attributes.new('Shallow','FLOAT','POINT').data.foreach_set('value',shallow)
baths = city_parts()
u,v = pool[0]+1.75,pool[1]+.45
m = metre(v)
at = stand(u,v,.05)
kept.append((u,v,1.2,.25))
p = local((at[0],at[1],max(at[2],LAGOON+.1)),m,.1)
solid(baths,p,[(-3.,36,13,0,-1),(.4,36,13,0,-1)],'b99b74')
for a,w,l,h in ((-6.,20,8,4.4),(9.,11,9,6.)):
    solid(baths,p,[(.4,w,l,a,0),(h,w,l,a,0)],'4a4240')
    solid(baths,p,[(h,w+1.6,l+1.6,a,-.3),(h+.7,w+1.6,l+1.6,a,-.3)],'77804a')
    f = lambda e,z,out: p(e,-l/2-out,z)
    n = round(w/2.5)
    for i in range(n):
        pane(baths,f,a+((i+.5)/n-.5)*(w-1),.8,2.,h-1.4,'Far window %d'%(0 if i%3 else 1))
    pane(baths,lambda e,z,out: p(a+w/2+out,e,z),0,1.,l-2.,h-1.8,'Far window 1')
# Steps and a footbridge into the warm water, and a few bathers.
solid(baths,p,[(-3.,3.,14.,-2.,-13.),(.3,3.,14.,-2.,-13.)],'a98a66')
for k in range(16):
    s,t = .74*sqrt(dice.random()),dice.uniform(0,2*pi)
    q,w = pool[0]+pool[2]*(s*cos(t)-.05),pool[1]+pool[3]*(s*sin(t)-.05)
    d = deep(w,LAGOON)
    baths.block(lens.x+q/lens.scale(d,LAGOON),d,LAGOON+.03,.05,.05,.075,dice.choice(('e0b394','c98f6b','f1ede2','d6574a')))
bd.veil(baths,air(v)).draw('Bath house',0,0,0)
for k,(s,t,h) in enumerate(((-.5,-.25,.62),(.0,.1,.75))):
    d = deep(pool[1]+t*pool[3],LAGOON)
    wisp = bd.plume('Lagoon %d'%k,lens.x+(pool[0]+s*pool[2])/lens.scale(d,LAGOON),d,LAGOON,h,mouth=.75,lean=1.1,wide=.7,haze=.2,seed=31+k,paint=False)
    density = wisp.data.attributes['Cover'].data
    share = np.empty(len(density),np.float32)
    density.foreach_get('value',share)
    density.foreach_set('value',.32*share)

# --- The farm: church, turf houses, dwelling and barn on the home field ------------------------------------

def kirkja(b,at,m,turn):
    """A country church in white iron: nave under a red roof, a stout tower over the door."""
    p = local(at,m,turn)
    white,red,trim_ = 'f6f3ea','b8372a','dcd6ca'
    solid(b,p,[(-3.,8.8,15.),(.6,8.8,15.)],'8b857d')
    solid(b,p,[(.6,8.2,14.),(5.4,8.2,14.)],white)
    for q in (-7.,7.):
        end = [p(-4.1,q,5.4),p(4.1,q,5.4),p(0,q,9.8)]
        b.face(end if q < 0 else end[::-1],white)
    for s in (-1,1):
        lid = [p(s*4.6,-7.4,4.95),p(0,-7.4,9.95),p(0,7.4,9.95),p(s*4.6,7.4,4.95)]
        b.face(lid if s < 0 else lid[::-1],red)
        for q in (-4.2,0,4.2):
            f = lambda e,z,out: p(s*(4.1+out),q+s*e,z)
            pane(b,f,0,1.7,1.5,3.,trim_)
            pane(b,f,0,1.9,1.,2.5,'Far window 0',.16)
    solid(b,p,[(.6,4.4,3.4,0,-8.),(11.2,4.2,3.2,0,-8.)],white)
    solid(b,p,[(11.2,4.9,3.9,0,-8.),(11.7,4.9,3.9,0,-8.)],red)
    solid(b,p,[(11.7,3.2,2.7,0,-8.),(13.9,3.2,2.7,0,-8.)],white)
    solid(b,p,[(13.9,4.,3.5,0,-8.),(14.6,3.2,2.8,0,-8.),(19.4,.2,.2,0,-8.)],red)
    solid(b,p,[(19.2,.22,.22,0,-8.),(21.6,.22,.22,0,-8.)],'e9dfc4')
    solid(b,p,[(20.5,1.3,.3,0,-8.),(20.8,1.3,.3,0,-8.)],'e9dfc4')
    f = lambda e,z,out: p(e,-9.7-out,z)
    pane(b,f,0,.6,1.9,3.2,'6b2a21')
    pane(b,f,0,5.2,1.2,2.3,'Far window 0')
    pane(b,f,0,11.95,1.2,1.6,'3a3a3c')
    pane(b,lambda e,z,out: p(1.6+out,-8.+e,z),0,11.95,1.1,1.6,'3a3a3c')
    pane(b,lambda e,z,out: p(-1.6-out,-8.-e,z),0,11.95,1.1,1.6,'3a3a3c')


def torfbaer(b,at,m,turn,n=4):
    """Wooden gables side by side, each under a thick coat of turf that reaches down to the grass."""
    p = local(at,m,turn)
    for i in range(n):
        a,tall = (i-(n-1)/2)*5.3,(5.4,6.6,6.,5.)[i%4]
        hull = [(-3.3,-.6),(-2.7,2.2),(0,tall+.7),(2.7,2.2),(3.3,-.6)]
        for (u,h),(w,k) in zip(hull,hull[1:]):
            b.face([p(a+w,-4.6,k),p(a+u,-4.6,h),p(a+u,6.,h),p(a+w,6.,k)][::-1],dice.choice(('75853f','687a39','83914a')))
        b.face([p(a+u,-4.5,h) for u,h in hull[::-1]][::-1],'66573c')
        b.face([p(a+u,6.,h) for u,h in hull][::-1],'66573c')
        b.face([p(a+u,-4.75,h) for u,h in ((-1.9,0),(1.9,0),(1.9,2.1),(0,tall),(-1.9,2.1))],('f4efe4','c9a45d','f4efe4','8f3a2c')[i%4])
        f = lambda e,z,out: p(a+e,-4.75-out,z)
        if i == 1:
            pane(b,f,0,0,1.2,2.2,'5a3021')
        else:
            pane(b,f,0,1.1,1.1,1.2,'Far window 0')
        pane(b,f,0,3.,.8,.9,'Far window %d'%(i%2))


def horse(b,at,m,turn,coat,mane):
    p = local(at,m,turn)
    rings(b,[[p(a,.42*g*cos(i*pi/3),1.15+.42*g*sin(i*pi/3)) for i in range(6)] for a,g in ((-.95,.6),(-.6,1.05),(.1,.95),(.6,1.05),(.95,.6))],coat)
    for a in (-.7,.65):
        for q in (-.2,.2):
            solid(b,p,[(-.2,.16,.14,a,q),(1.,.2,.18,a,q)],coat)
    rings(b,[[p(a+u*r,w*r,h) for u,w in ((-1,-.7),(1,-.7),(1,.7),(-1,.7))] for a,h,r in ((.8,1.3,.34),(1.25,1.95,.22))],coat)
    rings(b,[[p(a+u*r,w*r,h+.4*u*r) for u,w in ((-1,-.7),(1,-.7),(1,.7),(-1,.7))] for a,h,r in ((1.15,2.05,.2),(1.7,1.75,.13))],coat)
    rings(b,[[p(a+u*r,w*r,h) for u,w in ((-1,-.5),(1,-.5),(1,.5),(-1,.5))] for a,h,r in ((.6,1.55,.18),(1.02,2.2,.13))],mane)
    solid(b,p,[(.5,.1,.16,-1.05,0),(1.35,.16,.2,-1.,0)],mane)


farm = city_parts()
u,v = tun[:2]
k = 1.15 if wide else 1.
kirkja(farm,stand(u-1.35*k,v-.03,.02),1.15*metre(v),-.5)
torfbaer(farm,stand(u-2.55*k,v-.1,.02),1.25*metre(v),-.1)
house(farm,stand(u+.35*k,v+.12,.02),metre(v),.18,13,8,5.4,3.6,'f4f0e6','b8372a',door='39546b',lit=1.)
house(farm,stand(u+1.55*k,v+.2,.02),metre(v),.1,22,10,4.2,3.8,'d9d4c8','51606e',bays=5,lit=.35)
house(farm,stand(u+.9*k,v+.34,.02),metre(v),-.2,9,7,4.,3.,'a4382b','51606e',bays=2,lit=.3)
kept.extend((u+a*k,v+.05,.8,.25) for a in (-2.6,-1.3,.3,1.6))
# Bales in rows, and the horses.
for i in range(5):
    for j in range(3):
        if dice.random() < .2:
            continue
        q = local(stand(u+(.75+.36*i-.12*j+dice.uniform(-.05,.05))*k,v-.13+.09*j+dice.uniform(-.012,.012)),1.45*metre(v),dice.uniform(-.4,.4))
        rings(farm,[[q(a,.66*g*cos(i*pi/4),.62+.66*g*sin(i*pi/4)) for i in range(8)] for a,g in ((-.62,.9),(-.5,1.),(.5,1.),(.62,.9))],dice.choice(('f3f1ea','f3f1ea','e2e8d4')))
bd.veil(farm,air(v)-.02).draw('Farm on the home field',0,0,0)
herd = city_parts()
coats = ('7c4427','32a'),('2f2826','1e1a19'),('c08a4e','efe2c4'),('8f5a35','3b2a21'),('d8d1c4','f1ece0'),('5d3a28','2a201c')
for k_ in range(11):
    a,e = dice.uniform(-1.,1.5) if wide else dice.uniform(-2.2,.4),dice.uniform(-.78,-.5)
    coat,mane = dice.choice(coats[1:])
    horse(herd,stand(u+a*k,v+e*tun[3]/.5,.01),1.5*metre(v-.4),dice.choice((0.,pi))+dice.uniform(-.7,.7),coat,mane)
bd.veil(herd,air(v-.4)-.02).draw('Horses',0,0,0)

# --- Boreholes: a dome over the well, two silencers that steam, and thin pipes to the station -----------------

wells = city_parts()
heads = ((10.9,1.95,1.),(17.3,2.35,.95),(-17.4,2.35,1.05),(-9.9,2.75,.9)) if wide else ((10.3,1.95,.85),(10.1,3.6,.8),(-10.9,2.1,0.),(7.5,3.98,.65))
for k,(u,v,steam) in enumerate(heads):
    kept.append((u,v,.9,.25))
    m = 1.12*metre(v)
    at = stand(u,v)
    p = local((at[0],at[1],at[2]+.02),m,-.2)
    solid(wells,p,[(-4.,14.,8.,0,.4),(.12,14.,8.,0,.4)],'857c69')
    x,d,z = p(-3.2,.5,.25)
    lathe(wells,x,d,[(z+3.4*m*sin(a),3.6*m*cos(a)) for a in (0,.35,.7,1.05,1.36)],'e4e7e5',14)
    lathe(wells,x,d,[(z,3.75*m),(z+.5*m,3.75*m)],'8f9aa0',14)
    pane(wells,lambda e,h,out: p(-3.2+e,-3.1-out,h),0,.25,1.5,2.3,'3f6f7c')
    for a in (2.6,5.4):
        x,d,z = p(a,1.,.25)
        lathe(wells,x,d,[(z,1.15*m),(z+5.2*m,1.15*m)],'b9c1c6',10)
        lathe(wells,x,d,[(z+4.6*m,1.3*m),(z+5.3*m,1.3*m)],'7b8389',10)
    wells.tube(p(-.2,.8,1.2),p(2.,1.,1.2),.4*m,'cfd5d8',n=6)
    if steam:
        x,d,z = p(4.,1.,5.5)
        bd.plume('Borehole %d'%k,x,d,z,1.25*steam,mouth=.13,lean=.75,wide=.2,haze=air(v),seed=51+k,paint=False)


def pipe(points,r=.05):
    """An insulated pipe on low cradles that follows the ground through (u, v)."""
    way = [stand(u,v,.17) for u,v in points]
    for (x,d,z),(i,j,h) in zip(way,way[1:]):
        wells.tube((x,d,z),(i,j,h),r,'d9dee1',n=6)
    for x,d,z in way:
        wells.block(x,d,z-.18,.07,.07,.3,'8f8a82')


for way in (((-16.6,2.42),(-16.1,2.5),(-16.05,2.66),(-15.7,2.68),(-15.6,2.56),(-15.1,2.62)),
            ((-9.3,2.8),(-9.7,2.92),(-9.75,3.08),(-10.15,3.1),(-10.25,2.96),(-10.9,3.02),(-11.4,3.06)),
            ((11.6,2.02),(12.4,2.12),(12.5,2.3),(13.,2.32),(13.15,2.16),(14.2,2.24),(14.3,2.42),(14.8,2.44),(14.95,2.28),(16.5,2.36))) if wide else (
            ((-10.3,2.16),(-9.7,2.2),(-9.65,2.34),(-9.2,2.36),(-9.1,2.24),(-8.5,2.3),(-8.4,2.6)),
            ((9.8,3.55),(9.4,3.6),(9.35,3.76),(8.9,3.78),(8.8,3.66),(8.4,3.72),(8.35,3.88),(7.95,3.92))):
    pipe(way)
bd.veil(wells,.12).draw('Boreholes',0,0,0)

# --- Tracks, cars and far lava --------------------------------------------------------------------------------

surface('Far track','b7aa98',.88,texture=('8b8074',(5.,5.,5.),.01))
bd._fade(material('Far track'),HAZE,.05)


def lane(points,broad=.3):
    """A gravel road over the plain through (u, v), level from side to side. Returns its centre line as (u, x, d, z, heading)."""
    way = bd._walk([stand(u,v)[:2] for u,v in points],.22)
    high = np.array([max(trough(x+k*c*broad/2,d-k*a*broad/2)[0] for k in (-1,0,1)) for x,d,a,c in way])
    even = np.convolve(np.pad(high,4,'edge'),np.ones(9)/9,'valid')
    rows,line = [],[]
    for (x,d,a,c),low,z in zip(way,high,even):
        z = max(z,low)+.055
        u,v = picture(x,d,z)
        kept.append((u,v,.32,.11))
        line.append((u,x,d,z,atan2(c,a)))
        rows.append([(x+k*c*broad/2,d-k*a*broad/2,z+h) for k,h in ((-1,-.3),(-1,0),(0,.01),(1,0),(1,-.3))])
    grid_mesh('Road bed',len(rows)-1,4,lambda i,j: xyz(*rows[i][j]),'Far track')
    return line


if wide:
    roads = (lane(((-11.7,3.02),(-10.7,2.98),(-8.6,3.0),(-7.,3.3),(-5.6,3.62),(-4.8,3.98),(-3.,4.2),(-.4,4.16),(2.6,3.9),(5.6,3.55),(8.6,3.42)),.3),
             lane(((8.6,3.42),(10.2,3.5),(11.6,3.66),(13.,3.9),(14.2,4.2),(15.2,4.42)),.27))
    cars = (0,-8.2,'c0392b'),(0,-3.6,'2f6f96'),(0,5.3,'f2efe6'),(1,11.4,'e0b13a')
else:
    roads = (lane(((-7.95,2.9),(-7.4,2.92),(-6.8,3.08),(-6.2,3.4),(-5.7,3.8),(-5.2,4.08),(-4.4,4.18),(-3.2,4.14),(-2.,4.16),(-.8,4.34),(-.2,4.52)),.28),
             lane(((-5.7,3.8),(-6.8,4.),(-7.9,4.12),(-8.9,4.2),(-10.2,4.24),(-11.8,4.3)),.24))
    cars = (0,-6.5,'c0392b'),(0,-2.9,'2f6f96'),(1,-7.6,'f2efe6')
b = city_parts()
for i,at,tone in cars:
    _,x,d,z,turn = min(roads[i],key=lambda row: abs(row[0]-at))
    q = local((x,d,z),1.2*metre(picture(x,d,z)[1]),turn)
    solid(b,q,[(.3,4.4,1.9),(1.05,4.3,1.9)],tone)
    solid(b,q,[(1.05,2.9,1.7,-.3),(1.8,2.1,1.5,-.3)],'2f3a42')
bd.veil(b,.12).draw('Cars on the gravel road',0,0,0)

# The same cushions as in front, in the paler colours of the distance.
rng.seed(2214)
outcrops = Batch([bd._fade(surface(name,tone,.88,texture=(shade,(3.,2.8,3.4),.06)),HAZE,.05) for name,tone,shade in (
    ('Far moss 0','8d9a3e','59682a'),('Far moss 1','9aa34a','6d7a33'),('Far moss 2','87803f','5a4b2a'),('Far lava 0','6b635c','3d3735'),('Far lava 1','5a525a','383540'))])
half = 26. if wide else 17.
placed = 0
for i in range(2400):
    u,v = rand(-half,half),1.5+3.9*rand(0,1)**1.35
    if placed >= (210 if wide else 150):
        break
    if any(hypot((u-a)/r,(v-c)/q) < 1. for a,c,r,q in kept):
        continue
    x,d,z = stand(u,v)
    if not 21.5 < d < rim-1.5 or rand(0,1) < .35+.3*grain(.2*x,.2*d,71):
        continue
    r = rand(.2,.56)*(1.25-.015*d)
    hummock(x,d,z-.12*r,r,r*rand(1.2,1.9),r*rand(.34,.68),choose([0,0,0,1,1,1,2,2,3,4]))
    placed += 1
cushions = outcrops.flush('Mossy clinker').data
cushions.polygons.foreach_set('use_smooth',[True]*len(cushions.polygons))

for name,(u,v),lift,power,size in (
        ('Second hall light',(yard[0]-.8,yard[1]-.32),.5,14,.3),('Second hall light',(yard[0]+.9,yard[1]-.22),.5,14,.3),
        ('Bath light',(pool[0]+1.5,pool[1]+.2),.35,9,.25),('Lagoon light',(pool[0]-1.6,pool[1]+.1),.5,9,.3),('Lagoon light',(pool[0]+.2,pool[1]+.05),.5,8,.3),
        ('Church light',(tun[0]-1.7,tun[1]-.32),.5,8,.25),('Farmyard light',(tun[0]+.7,tun[1]-.1),.5,8,.25),
        ('Well light',heads[0][:2],.7,6,.25),('Well light',heads[1][:2],.7,6,.25)):
    x,d,z = stand(u,v)
    light = lamp(name,xyz(x,d-.25,max(z,LAGOON)+lift),power,size)
    # The water shows the lit windows, not the bulbs.
    light.visible_glossy = not name.startswith('Lagoon')

# --- The painted distance --------------------------------------------------------------------------------------

def wash(name,ridge_,tone,share):
    """Blend a colour into a painted slope. share(U, V) gives 0 to 1 over the picture."""
    points = ridge_.points
    T = lens.see(points[...,0],points[...,1],points[...,2])[1]
    k = np.clip(share(ridge_.us[:,None],(.5-T)*lens.rise),0,1).ravel()[:,None]
    data = bpy.data.objects['Valley • '+name].data.attributes['Tint'].data
    rgba = np.empty(4*len(data),np.float32)
    data.foreach_get('color',rgba)
    rgba = rgba.reshape(-1,4)
    rgba[:,:3] = rgba[:,:3]*(1-k)+np.array(color(tone)[:3])*k
    data.foreach_set('color',rgba.ravel())


def plane(name,d,foot,haze,ridge_,**options):
    return bd.mountains(name,[(u,v-foot) for u,v in ridge_],d,.5-foot/lens.rise,haze=haze,detail=.85,**options)


fall = 16.7 if wide else 9.35
plane('Jökull',131.,4.6,.5,(
    (-31,7.),(-25,7.5),(-20,7.1),(-16.5,7.6),(-13.6,8.),(-11.4,8.05),(-9.8,7.85),(-8.5,7.55),(-7.24,7.36),(-6.,7.1),(-5,6.7),(-3,6.2),(0,6.),(2.4,6.5),(4.4,6.9),(6,7.),(7.24,7.18),(8.6,7.45),
    (10.2,7.8),(11.6,7.6),(13.4,8.),(15.6,8.35),(17.6,7.9),(20,8.2),(24,7.6),(31,8.1)),
    rock=('8688a0','63657c'),cover=('8688a0','63657c'),treeline=0.,snow=2.3,rugged=.45,mist=.3,sky=.3,seed=7,spread=5.5)
cone = plane('Eldfell',112.,4.6,.4,(
    (-31,5.4),(-14,5.6),(-10,5.8),(-8,6.),(-6.6,6.3),(-5.5,6.72),(-4.7,7.2),(-4.05,7.7),(-3.55,8.12),(-3.2,8.42),(-2.95,8.4),(-2.65,8.3),(-2.35,8.44),(-2.,8.3),(-1.5,7.85),(-.85,7.32),
    (0,6.85),(1.1,6.45),(2.6,6.1),(5,5.8),(10,5.6),(31,5.5)),
    rock=('75707c','504d58'),cover=('74725e','65634f'),treeline=.2,snow=3.5,rugged=.3,mist=.4,sky=.16,seed=19,spread=5.)


def cap(U,V):
    """Snow on the cone: whole at the summit, then in the gullies that run down from it."""
    fall_ = 8.62-V
    run = np.arctan2(U+2.75,np.maximum(.12,fall_))
    reach = 1.12+.5*bd._fractal(run*5.2,run*0+2.,5,3)+.16*bd._fractal(run*17.,fall_*.9,6,2)
    return (reach-fall_)/.1*(np.abs(U+2.75) < 3.4)


wash('Eldfell',cone,'f4f3f6',cap)
plane('Móberg',94.,4.6,.3,(
    (-31,7.2),(-26,7.7),(-22,7.),(-18.6,7.4),(-16,7.5),(-14.6,7.),(-12.6,7.35),(-11.6,7.5),(-10.1,7.46),(-9.5,7.1),(-9.,6.5),(-8.5,5.9),(-8.,5.5),(-6.4,5.4),(-5.9,5.8),(-5.4,6.35),(-4.9,6.5),(-4.3,6.2),
    (-3.2,5.85),(-1.4,5.7),(.4,5.95),(1.4,6.5),(2.2,7.),(3.8,6.96),(4.5,6.5),(5.3,6.4),(6.2,6.8),(7.1,7.1),(8.1,7.2),(9.1,7.),(10.2,7.3),(11.6,7.5),(13.2,7.2),(15.,7.6),(17.4,7.7),(18.4,7.2),(21,7.5),(25,7.1),(31,7.5)),
    rock=('86705f','4f4542'),cover=('7d7a4a','676440'),treeline=.4,snow=2.55,rugged=1.,mist=.3,sky=.12,seed=43,spread=5.)
plateau = plane('Hlíðar',74.,4.3,.18,(
    (-31,6.6),(-24,6.2),(-19,6.7),(-16.4,6.4),(-14,6.6),(-12.4,6.75),(-11,6.5),(-9.6,6.1),(-8.6,5.6),(-7.4,5.3),(-6.,5.25),(-4.6,5.45),(-3.,5.62),(-1.4,5.45),(.4,5.3),(2,5.35),(3.6,5.6),(5.2,5.8),
    (6.6,5.75),(7.3,5.95),(7.9,6.3),(8.5,6.48),(9.6,6.5),(10.8,6.44),(12,6.52),(13.4,6.46),(15,6.55),(16.6,6.48),(18,6.42),(18.8,6.1),(20,5.9),(22,6.4),(25,6.2),(31,6.7)),
    rock=('75645a','3f3738'),cover=('868b47','72683a'),treeline=.78,rugged=.95,mist=.22,sky=.06,seed=29,spread=3.4)


def painted(name,U,V,d,tint,sun,haze,sky,openness=1.):
    """A sheet of the painted sky with its own colours. sun holds the shares of evening, dawn and day light."""
    x,z = lens.at(U,.5-V/lens.rise,d)
    world = np.stack((C*x+S*d,-S*x+C*d,z),-1)
    n,m = U.shape
    i,j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    k = (i*m+j).ravel()
    ob = mesh('Valley • '+name,world.reshape(-1,3).tolist(),np.stack((k,k+1,k+m+1,k+m),1).tolist(),
              bd._painted(name,haze,sky,(9.,.12),'b9c4cc'),True)
    ones = np.ones(U.shape)
    for label,kind,slot,data in (('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)),('Tint','FLOAT_COLOR','color',np.dstack((tint,ones))),
                                 ('Openness','FLOAT','value',openness*ones),('Mist','FLOAT','value',haze*ones)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = False


def tongue():
    """The glacier leaves the cap white, breaks up in the bend and ends blue between two bands of rubble."""
    way = np.array(((-7.7,7.2,.95),(-7.75,7.,.66),(-7.5,6.72,.47),(-7.15,6.4,.52),(-7.,6.08,.68),(-7.08,5.76,.92),(-7.2,5.5,1.06),(-7.2,5.2,1.1)))
    ts = np.linspace(0,1,len(way))
    T,W = np.meshgrid(np.linspace(0,1,110),np.linspace(-1,1,61),indexing='ij')
    soft = lambda q: sum(np.interp(T+o,ts,q) for o in (-.06,-.03,0,.03,.06))/5
    mid,v,half = (soft(way[:,k]) for k in range(3))
    U = mid+W*half*(1+.1*bd._fractal(T*9,W*0+np.sign(W),3,3))
    V = v-.12*half*W*W
    # Crevasses run across the flow and bend with it. Rubble follows it.
    split = bd._fractal(W*1.3+5,T*34+2.6*W*W,17,3)
    grit = bd._fractal(W*6.5,T*2.2,23,3)
    rows = np.maximum(np.exp(-((W+.36-.12*np.sin(5*T))/.075)**2),np.exp(-((W-.42+.1*np.sin(4*T))/.06)**2))
    rows = np.clip(1.2*rows*np.clip(T*2.4-.35,0,1)+np.clip((np.abs(W)-.84)*5,0,1)*.8*np.clip(T*3-.6,0,1)+np.clip((T-.72)*2.6,0,1)*np.clip(.3+grit,0,1),0,1)[...,None]
    white,blue,rubble = (np.array(color(k)[:3]) for k in ('f2f4f7','a4c4da','6a625e'))
    cold = np.clip(.15+.85*T+.5*split,0,1)[...,None]
    tint = (white*(1-cold)+blue*cold)*(1-.35*np.clip(-split*2.2,0,1))[...,None]
    tint = tint*(1-rows)+rubble*rows
    suns = bd._suns()
    face = np.stack((.62*W+.55*split,.5+.2*split,.72+0*W),-1)
    face /= np.linalg.norm(face,axis=-1,keepdims=True)
    painted('skriðjökull',U,V,101.,tint,[np.clip(face@np.array(suns[p]),.05,1) for p in ('evening','dawn','day')],.36,.2)


tongue()


def studlaberg(centre,half,low,d):
    """Columns of basalt around a fall, let into the hillside. Their broken ends hang at different heights."""
    tones = [bd._fade(surface('Basalt %d'%k,tone,.85),.15,.06) for k,tone in enumerate(('272527','343033','433d3e','544c4b','675e59'))]
    turf = [bd._fade(surface('Cliff turf %d'%k,tone,.95),.17,.05) for k,tone in enumerate(('7d8642','70763a','8a9049'))]
    b,edge_,u,shade = city_parts(),[],centre-half,1
    spot = lambda u,v,e: (lens.at(u,.5-v/lens.rise,e)[0],e,lens.at(u,.5-v/lens.rise,e)[1])
    rough = lambda u,k,q: float(bd._fractal(np.array(u*k),np.array(q),4,3))
    xs = (-.5,.14),(-.22,0.),(.22,0.),(.5,.14)
    while u < centre+half:
        step = dice.uniform(.09,.17)
        m = u+step/2
        u += step
        e = (m-centre)/half
        # The edge of the plateau is the rim of the wall. Grass climbs up to it at both ends.
        rim_ = lens.see(*plateau.slope(m,.02))[1]
        rim_ = (.5-rim_)*lens.rise-.06+.05*rough(m,3.1,.3)
        end = rim_-(rim_-low)*max(0.,1-abs(e)**2.6)**.7*(.86+.3*rough(m,.9,7.))+dice.uniform(-.07,.07)
        if rim_-end < .12:
            continue
        back_ = d+2.6*exp(-(e/.2)**2)+.35*dice.random()
        edge_.append((m,rim_,back_))
        shade = max(0,min(2,shade+dice.choice((-1,0,0,1))))
        crack = end+(rim_-end)*dice.uniform(.3,.75)
        for t0,t1,deeper,tint in ((end,crack,dice.choice((0.,.12)),shade),(crack,rim_,0.,min(2,shade+dice.choice((0,0,1))))):
            for k,((a,f),(c,h)) in enumerate(zip(xs,xs[1:])):
                b.face([spot(m+a*step,t0,back_+f+deeper),spot(m+c*step,t0,back_+h+deeper),spot(m+c*step,t1,back_+h+deeper),spot(m+a*step,t1,back_+f+deeper)],tones[tint+k])
        b.face([spot(m+a*step,end,back_+f) for a,f in xs]+[spot(m,end+.05,back_+.35)],tones[0])
    # A lip of turf hangs over the rim.
    lip = []
    for i,(u,c,e) in enumerate(edge_):
        f = min(q[2] for q in edge_[max(0,i-1):i+2])-.25
        lip.append((spot(u,c-dice.uniform(.03,.09),f),spot(u,c+.04,f),spot(u,c+dice.uniform(.09,.13),f+.9)))
    for i,(one,two) in enumerate(zip(lip,lip[1:])):
        if edge_[i+1][0]-edge_[i][0] < .3:
            tone = turf[dice.choice((0,0,1,2))]
            b.face([one[0],two[0],two[1],one[1]],tone)
            b.face([one[1],two[1],two[2],one[2]],tone)
    # A few broken lengths lie at its foot.
    for _ in range(int(7*half)):
        e = dice.gauss(0.,.4)
        if abs(e) > .8 or abs(e*half) < .3:
            continue
        x,z_,w,h = centre+e*half,low+.5*abs(e)**1.6-dice.uniform(.02,.2),dice.uniform(.08,.16),dice.uniform(.05,.09)
        q = d-1.-dice.random()
        b.face([spot(x-w/2,z_,q),spot(x+w/2,z_-.01,q),spot(x+.4*w,z_+h,q+.1),spot(x-.45*w,z_+.8*h,q+.1)],tones[dice.choice((0,1,2))])
    b.draw('Valley • stuðlaberg',0,0,0).visible_shadow = False
    top = (.5-lens.see(*plateau.slope(centre,.02))[1])*lens.rise
    # The fall drops clear of the wall, frays on the way and stands in its own mist.
    foam = [bd._fade(surface('Foss %d'%k,tone,.5),.14,.1) for k,tone in enumerate(('f3f8fa','cbdbe3'))]
    b,m = city_parts(),24
    for s,(off,size,start,end,k) in enumerate(((-.52,.16,.4,.97,1),(-.32,.24,.2,1.,0),(-.02,.6,-.3,1.,0),(.3,.26,.13,1.,0),(.52,.16,.48,.98,1))):
        rows = []
        for j in range(m+1):
            f = j/m
            mid = centre+off*.27*(.4+.8*f)+.006*sin(17*f+2.3*s)
            w = .5*.27*size*(.85+.45*f)*(1+.13*sin(23*f+3*s))*min(1.,max(.04,(f-start)/.22))
            v = top+.02+(low-.14-top)*f
            rows.append([spot(mid+q*w,v,d+1.7-.5*f**.5-.04*s) for q in (-1,1)])
        for j,((a,c),(e,h)) in enumerate(zip(rows,rows[1:])):
            if start <= j/m < end:
                b.face([e,h,c,a],foam[k])
    pool_ = [spot(centre+.05+.46*cos(t)*(1+.14*sin(3*t+1)),low-.19+.045*sin(t),d-1.6) for t in (k*pi/12 for k in range(24))]
    b.face(pool_,bd._fade(surface('Foss pool','9db9c2',.4),.16,.06))
    b.draw('Valley • foss',0,0,0).visible_shadow = False
    x,z = lens.at(centre-.02,.5-(low-.2)/lens.rise,d-1.8)
    bd.plume('foss mist',x,d-1.8,z,.75,mouth=.4,lean=.1,wide=.6,haze=.2,seed=4)


studlaberg(fall,3.1 if wide else 2.05,5.2,64.)
