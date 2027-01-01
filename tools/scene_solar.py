"""Solar farm on the plains of Extremadura. Executed in the landscapes.py namespace."""

from math import atan, degrees, hypot, radians, sqrt
from random import Random
from country_homes import Frame, broadleaf, finish
from hillside import aim_camera, color, foliage, key, moments, palettes, sunset

# Keep the rows separate, with the batteries at the centre and the two
# fields meeting at the canal just below them.
portrait = 'wide' not in args
distance, elevation, centre_x = (361.,25.5,1.8) if portrait else (342.,26.,6.25)
centre_z = 4.05 if portrait else 1.92
angle = radians(elevation)
eye = xyz(centre_x,-distance*cos(angle),centre_z+distance*sin(angle))
aim_camera(eye,elevation,560)
turn = .581
across = xyz(1, 0, 0)
depth = xyz(0, 1, 0)
normal = up
row = cos(turn)*across - sin(turn)*depth
aisle = sin(turn)*across + cos(turn)*depth
origin = 2.36*up
orientation = Matrix((row, aisle, normal)).transposed().to_euler()
track = 14.716
crossing = -47.52


def plot(x, y, z=0):
    return origin + x*row + y*aisle + z*normal


def block(x, y, z, w, l, h, m, edge=0):
    ob = box(plot(x,y,z), (w,l,h), m, edge)
    ob.rotation_euler = orientation


# Consolidate the numerous corrugations, louvers and fence wires into batches.
aluminium = 'Aluminium'
surface('Galvanized', '657583', .35, .62)
pasture = surface('Polder', 'b1ab4c', texture=('394f2e', (.83,1.17,1.2), .089))
grass = next(n.color_ramp for n in pasture.node_tree.nodes if n.type=='VALTORGB')
grass.elements.new(.501).color = color('6d7d2e')
surface('Aggregate', 'beb5a8', texture=('756e6b', (11,11,10), .022))
surface('Wheel tracks', 'baae9d', texture=('746d65', (8,8,10), .013))
surface('Mint', '00b791', .35, .24)
surface('Signal', '82ffd4', glow=1.45)
surface('Hardware', '5a6c74', .41, .38)
surface('Fin', 'a4afb0', .33, .27)
surface('Lid', 'dfdfd6', .47, .115, ('c2c6c6', (3,3,7), .003))
surface('Service lane', 'ada495', .65, texture=('837d77', (5,7,2), .009))
surface('Inverter', '597578', .36, .23, ('465860', (3,3,7), .012))
surface('Enclosure', 'faf6e8', .32, .079)
surface('Warning', 'edb24d')
surface('Drain', '6ca69e', .14, .42, ('235e69', (1,5,1), .019))
details = Batch([])


def rib(x,y,z,w,l,h,finish):
    if finish not in details.palette:
        details.palette.append(finish)
    idx = details.palette.index(finish)
    p = plot(x-w/2, y-l/2, z-h/2)
    a, b, c = w*row, l*aisle, h*normal
    details.face([p, p+a, p+a+c, p+c],idx)
    details.face([p+a, p+a+b, p+a+b+c, p+a+c],idx)
    details.face([p+a+b, p+b, p+b+c, p+a+b+c],idx)
    details.face([p+b, p, p+c, p+b+c],idx)
    details.face([p+c, p+a+c, p+a+b+c, p+b+c],idx)
    details.face([p+b, p+a+b, p+a, p],idx)


group('07  •  Reclaimed farmland')


def projection(nt, axis):
    pos = nt.nodes.new('ShaderNodeNewGeometry')
    dot = nt.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = axis
    nt.links.new(pos.outputs['Position'], dot.inputs[0])
    return dot.outputs['Value']


# Key the colour of atmospheric perspective to the same changing sky hue.
# Fields and hedgerows share one depth curve beyond the service track.
def veiled(m):
    nt = m.node_tree
    mist = nt.nodes.new('ShaderNodeEmission')
    mix = nt.nodes.new('ShaderNodeMixShader')
    haze = nt.nodes.new('ShaderNodeMapRange')
    haze.interpolation_type = 'SMOOTHSTEP'
    haze.inputs['From Min'].default_value = 18.3
    haze.inputs['From Max'].default_value = 31
    haze.inputs['To Min'].default_value = .052
    haze.inputs['To Max'].default_value = .43
    nt.links.new(projection(nt, depth), haze.inputs['Value'])
    nt.links.new(haze.outputs[0], mix.inputs[0])
    for f, phase in moments:
        key(mist.inputs[0], 'default_value', color(palettes[phase][3], .68), f)
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0], mix.inputs[1])
    nt.links.new(mist.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes.get('Material Output').inputs['Surface'])
    return m


def plain(x, d, h=0):
    return origin + across*x + depth*d + normal*h


# Form a shallow drainage ditch between the service road and the PV meadow.
# The far edge of the ground meets the crop fields along a shared seam.
def ground_level(x,y):
    bank = abs(y+15.82)
    if bank < 1.84:
        return -.34 + .44*min(1,max(0,(bank-.83)*1.96)) - .15*max(0,(bank-1.34)*2)
    if y > -17.66:
        return -.05
    hummock = .075*sin(x*1.6+cos(y)) + .078*cos(.58*x+1.2*y) + .043*sin(3*y-.45*x)
    shoulder = min(1,max(0,(min(abs(x-track),abs(y-crossing))-.83)*2))
    return -.05 + hummock*min(1,(-17.66-y)*.4)*shoulder


# The camera sees across the row diagonals. Extend the support plane along
# both axes and keep the far edge registered to the first crop at d=18.
depth_steps = 840 if portrait else 640
half_width = 42 if portrait else 60


def ground(i,j):
    x, d = .25*i-half_width, .18*(j-depth_steps)+18
    return plain(x, d, ground_level(x*cos(turn)-d*sin(turn), x*sin(turn)+d*cos(turn)))


grid_mesh('Plain',8*half_width,depth_steps,ground,'Polder')

group('07  •  Dehesa and sierra')
# Behind the farm the meadow rises to a brow with olives and holm oaks. The plain beyond it, with
# a castle, a reservoir and three ranges, is painted on the sky.
# One perspective covers both. A real metre takes t/eye_height metres of the frame, where t is
# the distance down from the horizon, so every building is drawn in real metres.
import backdrop as bd
from city_kit import city_parts
from civic import lathe, rings
rng.getrandbits(32*55641)     # As many draws as the earlier hedges, which leaves the grass in front as it was.
land = Random(735)
bd.air(dawn='c79db0',day='a8c3e2',evening='b7a0b6',dusk='7d6790',night='2a3766')
lens, eye_height, level = bd.Lens(), 36., 2.31
horizon, sunrise = (.37,2.29) if portrait else (.343,6.47)
sc.objects['Sun and sky'].location += xyz(0,sin(angle),cos(angle))*sunrise
mist, low_sky = (18.,.0,106.,.5), .12
vanish, fields_turn = 2.6, .62
lake = -7.1, 1.22, 2.5, .24


def below(d):
    return (lens.see(0.,d,level)[1]-horizon)*lens.rise


def knoll(x, d):
    """The rise behind the farm, in model metres. Its back drops away behind the skyline."""
    w = min(1.,max(0.,(d-19.8)/7.4))
    hill = .95+.42*sin(.19*x+.6)+.3*sin(.43*x-1.1)+.12*sin(1.1*x+.4*d)
    return w*w*(3-2*w)*hill-.34*max(0.,d-27.6)**2


lomas = ((-13.5,1.05,20.,3.4,.2),(-2.6,.72,13.,3.,.13),(6.4,1.02,40.,1.7,.17),(12.6,.82,24.,3.2,.17),
         (1.4,.46,10.,2.6,.1),(-9.5,.5,14.,2.8,.1),(17.8,1.05,20.,2.6,.2),(-19.5,.7,22.,3.,.15),(9.,.42,16.,2.,.09))


def loma(u, t):
    """Height of the painted plain in real metres."""
    p, q = eye_height*(u-vanish)/max(t,.05), 324/max(t,.05)
    h = min(1.,t/.5)*(3.4*sin(p/66+q/91)+2.6*sin(p/37-q/120+1.)+2.*sin(q/52+p/190))
    h += sum(a*exp(-((u-b)/w)**2-((t-c)/s)**2) for b,c,a,w,s in lomas)
    shore = sqrt(((u-lake[0])/lake[2])**2+((t-lake[1])/lake[3])**2)
    return h*min(1.,max(0.,(shore-1.)/.7))


def spot(u, t, distant=None, h=None):
    """Ground at u and t, and the model size of a real metre there."""
    distant = t < 2.12 if distant is None else distant
    if distant:
        d = 106-72*min(1.,t/2.7)**.62
        h = loma(u,t) if h is None else h
        x, z = lens.at(u,horizon+t*(1-h/eye_height)/lens.rise,d)
    else:
        near, far = -60., 31.
        for _ in range(36):
            d = (near+far)/2
            near, far = (d,far) if below(d) > t else (near,d)
        x = lens.x+u/lens.scale(d,level)
        z = level+knoll(x,d)
    return x, d, z, t/eye_height/lens.scale(d,z)


def lean(d):
    """The painted plain falls away below the raised camera. Buildings on it lean back by as much."""
    if d < 32:
        return 0.
    a, b = (lens.at(0.,horizon+2.7*max(0.,(106-v)/72)**(1/.62)/lens.rise,v)[1] for v in (d-.4,d+.4))
    return atan((a-b)/.8)


def air(d):
    a, p, b, q = mist
    return p+(q-p)*min(1.,max(0.,(d-a)/(b-a)))**.75


def campos(name, furrows=0.):
    """Wheat, stubble, red fallow and pasture in long strips, from a coordinate in the mesh."""
    mat = surface(name,'b99a56',.93)
    g = bd._Graph(mat)
    at = g.node('Attribute',attribute_name='Parcel').outputs['Vector']
    cell = g.node('TexVoronoi',at,voronoi_dimensions='2D')
    verge = g.node('TexVoronoi',at,voronoi_dimensions='2D',feature='DISTANCE_TO_EDGE')
    for n in (cell,verge):
        n.inputs['Scale'].default_value, n.inputs['Randomness'].default_value = 1., .62
    pick = g.node('SeparateColor',cell.outputs['Color'])
    ramp = g.node('ValToRGB',pick.outputs[0])
    ramp.color_ramp.interpolation = 'CONSTANT'
    stops = ((0.,'d3ad5b'),(.2,'b9a55a'),(.35,'8f974d'),(.5,'c99d60'),(.63,'a86a46'),(.74,'7d8a4a'),(.86,'d9c081'))
    for k,(p,tone) in enumerate(stops):
        e = ramp.color_ramp.elements[k] if k < 2 else ramp.color_ramp.elements.new(p)
        e.position, e.color = p, color(tone)
    wear = g.math('MULTIPLY',g.node('MapRange',g.noise(.6,4.),.3,.7,.86,1.1).outputs[0],
                  g.node('MapRange',pick.outputs[1],0.,1.,.88,1.1).outputs[0])
    if furrows:
        drill = g.math('SINE',g.math('MULTIPLY',g.node('SeparateXYZ',at).outputs[0],88.))
        wear = g.math('MULTIPLY',wear,g.math('MULTIPLY_ADD',g.math('MULTIPLY',drill,pick.outputs[2]),furrows,1.))
    tone = g.node('VectorMath',ramp.outputs[0],operation='SCALE')
    g.set(tone.inputs['Scale'],wear)
    edge_share = g.node('MapRange',verge.outputs['Distance'],.011,.019,.6,0.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(edge_share,tone.outputs[0],color('77743f')))
    return bd._fade(mat,mist,low_sky)


def tierra(name, columns, lines, point, mat):
    """A sheet of land. point(i, j) gives u, t and the place in the model."""
    vs, parcel = [], []
    c, s = cos(fields_turn), sin(fields_turn)
    for j in range(lines+1):
        for i in range(columns+1):
            u, t, p = point(i,j)
            t = max(t,.05)
            a, b = eye_height*(u-vanish)/t, 324/t
            vs.append(p)
            parcel.extend(((a*c+b*s)/36+.06*sin(b/31),(b*c-a*s)/104+.05*sin(a/47),0.))
    n = columns+1
    fs = [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(lines) for i in range(columns)]
    ob = mesh(name,vs,fs,mat,True)
    ob.data.attributes.new('Parcel','FLOAT_VECTOR','POINT').data.foreach_set('vector',parcel)
    return ob


def near_land(i, j):
    x, d = lens.x+(i/160*2-1)*(60 if portrait else 74), 18+12.6*j/26
    return (x-lens.x)*lens.scale(d,level), below(d), xyz(x,d,level+knoll(x,d))


def far_land(i, j):
    # The first row reaches far down behind the farm, for the tabs that look past its sides.
    u, t = -25.5+51*i/190, 2.7*(1-(j-1)/169)**1.6 if j else 14.
    x, d, z, _ = spot(u,t,True)
    return u, t, xyz(x,d,z)


tierra('Crop rotation',160,26,near_land,campos('Campos de labor',.11))
tierra('Valley • Llanos',190,170,far_land,campos('Llanos de Trujillo'))

# The castle hill is nearer than the haze around it: dry grass with granite and scrub.
hill_tone = surface('Cerro',"8f8455",.95,texture=('5d5f3c',(1.1,1.1,2.),.05))
bd._fade(hill_tone,.12,low_sky)
def hillside(i, j):
    a, r = i*pi/24, (j/12)**.8*(1+.12*sin(3*i*pi/24+.6)+.07*sin(7*i*pi/24))
    u, t = 6.4+2.35*r*cos(a), 1.03+.215*r*sin(a)
    x, d, z, m = spot(u,t,True)
    return xyz(x,d-.05,z+(1.6-1.4*r+(1-r)*1.4*sin(9*a)*sin(5*r))*m)
grid_mesh('Valley • Cerro',48,12,hillside,'Cerro')


# Three ranges close the plain, each a step paler, with a pass below the evening sun.
foot = horizon+.0012
bd.mountains('Sierra de Montánchez',[(-25,.6),(-18,.85),(-13.5,.52),(-10.2,.72),(-8.4,.36),(-6.9,.17),(-5.3,.4),(-3,.66),
    (0,.42),(3,.64),(5.4,.3),(8.6,.5),(12,.92),(16,.6),(20,.95),(25,.5)],110,foot,haze=.36,sky=.08,rugged=.7,
    treeline=.95,cover=('55613f','75734a'),rock=('9a8878','77685f'),mist=.2,seed=4,lights=(40,-22.,22.))
bd.mountains('Villuercas',[(-25,1.05),(-20,1.35),(-15.5,.8),(-11.6,1.3),(-8.8,.74),(-7.1,.42),(-5.2,.92),(-2.4,1.2),(.5,.8),
    (3.2,1.08),(5.2,.7),(8.6,1.25),(10.9,1.55),(14,1.),(18,1.5),(25,.9)],118,foot,haze=.5,sky=.15,rugged=.95,
    treeline=.55,cover=('5f6a52','7a7a58'),rock=('9c8c86','776c72'),mist=.2,seed=9)
bd.mountains('Gredos',[(-25,1.4),(-20.5,1.7),(-16.5,2.1),(-12.2,1.5),(-9.7,1.85),(-8.1,1.05),(-6.7,.62),(-4.7,1.35),
    (-1.7,1.9),(1.4,1.45),(3.6,1.75),(6.2,1.35),(8.7,2.3),(11.6,1.6),(15.2,2.2),(19.2,1.5),(25,1.9)],126,foot,
    haze=.64,sky=.24,rugged=1.15,treeline=.3,snow=1.3,mist=.16,seed=23)

# The reservoir lies in the path of the low sun.
shore = []
for i in range(40):
    a = i*pi/20
    r = .92*(1+.17*sin(3*a+.4)+.1*sin(5*a+1.)+.05*sin(9*a))
    x, d, z, _ = spot(lake[0]+lake[2]*r*cos(a),lake[1]-lake[3]*r*sin(a),True,.5)
    shore.append(xyz(x,d,z))
water_tone = bd._open_sea(40.,90.,(.0,.25),.1,'2f5c74',0.,lens,0.)
g = bd._Graph(water_tone)
out = g.nt.nodes['Material Output'].inputs['Surface']
at = g.node('NewGeometry').outputs['Position']
x, d = (g.node('VectorMath',at,tuple(v),operation='DOT_PRODUCT').outputs['Value'] for v in (across,depth))
aside = g.math('SUBTRACT',g.math('DIVIDE',x,g.math('MULTIPLY',g.math('SUBTRACT',d,lens.d),lens.c/focus)),sunset-.1)
chop = g.noise(1.,3.,(1.4,1.4,1.4))
path = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',aside,aside),-1.7))
deep, gold = g.node('Emission'), g.node('Emission',color('ffc384'),1.9)
for f,phase in moments:
    key(deep.inputs[0],'default_value',color(dict(dawn='7886ab',day='5a94c4',evening='7a90b6',dusk='46557f',night='132347')[phase]),f)
body = g.node('MixShader',.72,out.links[0].from_socket,deep.outputs[0])
share = g.math('MULTIPLY',g.math('MULTIPLY',path,g.node('MapRange',chop,.36,.56,.25,1.).outputs[0]),
               g.daily(dict(evening=.95,dawn=.8,dusk=.3,day=0.,night=0.)))
g.nt.links.new(g.node('MixShader',share,body.outputs[0],gold.outputs[0]).outputs[0],out)
mesh('Valley • Embalse',shore,[tuple(range(40))],water_tone).visible_shadow = False


# Holm oaks, olives and the poplars along the stream, each crown flat below and uneven on top.
crown_tones = ('3a482b','4b5a33','65713f', '66714f','818b62','a0a67a', '4c5c2f','667539','8a9048', '5d4b3b')
groves = [bd._fade(surface('Copa '+tone,tone,.9),mist,low_sky) for tone in crown_tones]
near_trees, far_trees = Batch(groves), Batch(groves)
oak, olive, poplar = 0, 3, 6


def tree(u, t, tall, wide, kind, distant=None, sides=9, sprays=34):
    """A tree of the given height and width in real metres."""
    x, d, z, m = spot(u,t,distant)
    batch = far_trees if (t < 2.12 if distant is None else distant) else near_trees
    h, r = tall*m, wide*m/2
    trunk = across*.05*h
    p = xyz(x,d,z)
    batch.face([p-trunk,p+trunk,p+trunk*.7+up*h*.5,p-trunk*.7+up*h*.5],9)
    for off,low,size in ((0.,.26,1.),(land.uniform(-.55,.55),.2,.72)):
        q = p+across*off*r-depth*abs(off)*.5*r+up*low*h
        loops = []
        for f,g in ((0.,.6),(.2,.98),(.47,1.),(.74,.76),(.93,.38)):
            loop = []
            for i in range(sides):
                a = (i+.5*f)*2*pi/sides
                w = r*g*size*land.uniform(.86,1.12)
                loop.append(q+across*w*cos(a)+depth*w*sin(a)+up*h*(1-low)*size*(f+land.uniform(-.04,.04)))
            loops.append(loop)
        for k,(a,b) in enumerate(zip(loops,loops[1:])):
            for i in range(sides):
                batch.face([a[i],a[(i+1)%sides],b[(i+1)%sides],b[i]],kind+((0,1,1,2) if i%3 else (0,0,1,2))[k])
        batch.face(loops[-1],kind+2)
        batch.face(loops[0][::-1],kind)
        # Loose sprays break up the outline.
        for i in range(sprays):
            a, f = land.uniform(0,2*pi), land.uniform(.05,1.05)
            g = r*size*sqrt(max(.05,1-(1.2*f-.32)**2))*land.uniform(.9,1.05)
            v = q+across*g*cos(a)+depth*g*sin(a)+up*h*(1-low)*size*.96*f
            side = (across*cos(a+1.4)+depth*sin(a+1.4))*r*land.uniform(.07,.13)
            rise = up*h*land.uniform(.035,.075)+across*r*land.uniform(-.06,.06)
            batch.face([v-side,v-rise,v+side,v+rise],kind+min(2,int(land.uniform(.3,1.)*(1+2*f))))


road = [(26,3.42),(16,3.3),(11,3.16),(7.2,3.02),(4.2,2.92),(2.1,2.75),(.95,2.5),(.6,2.24),(.62,1.95)]
far_road = [(.62,2.6),(.62,2.2),(.85,1.85),(1.6,1.58),(2.9,1.4),(4.1,1.29),(5.,1.23),(5.7,1.18)]


def off_road(u, t, gap=.35):
    return all(hypot(u-a,(t-b)*2.4) > gap for path in (road[1:],far_road[1:]) for (p,q),(v,w) in zip(path,path[1:])
               for a,b in [(p+(v-p)*k/6,q+(w-q)*k/6) for k in range(7)])


# An olive grove on the right hand slope, in rows that follow the fields.
for i in range(-4,34):
    for j in range(5):
        t = 324/(116+7.4*j)
        u = vanish+(8.2*i+3.*j)*t/eye_height
        if 2.4 < u < (12.5 if portrait else 21) and off_road(u,t,.5) and (portrait or hypot(u-14.8,2*(t-2.7)) > 2.):
            tree(u+land.gauss(0,.03),t,land.uniform(4.2,5.4),land.uniform(4.6,6.),olive,False)
# Holm oaks stand along the brow and thinly over the pasture on the left.
for i in range(44 if portrait else 62):
    u = land.uniform(-15,15) if portrait else land.uniform(-24,24)
    t = land.uniform(2.16,2.42)
    if off_road(u,t,.5):
        tree(u,t,land.uniform(6.5,10.),land.uniform(8.,12.5),oak,False)
for i in range(30):
    u, t = land.uniform(-21,-6.4), land.uniform(2.4,3.25)
    if hypot(u+5.9,2*(t-2.7)) > 1.7 and abs(u+8.1) > .6:
        tree(u,t,land.uniform(6.5,9.),land.uniform(8.,11.5),oak,False)

# The plain: dehesa in loose groups, groves in rows and trees along the stream.
stream = [(-5.6,1.27),(-3.9,1.36),(-2.2,1.24),(-.8,1.05),(.4,.9),(1.9,.8),(3.2,.68),(5.,.6),(7.6,.55),(10.4,.47),(14.,.45),(19.,.38),(25,.3)]
for i in range(760):
    t = .16+2.*land.random()**1.7
    u = land.uniform(-25,25)
    x, y = eye_height*(u-vanish)/t, 324/t
    if sin(x/83+1.3)+sin(y/61+x/140)+.8*sin(x/37-y/48) < .35 or not off_road(u,t,.16):
        continue
    if hypot((u-lake[0])/lake[2],(t-lake[1])/lake[3]) < 1.2 or hypot((u-6.2)/2.2,(t-1.08)/.22) < 1.:
        continue
    tree(u,t,land.uniform(7,10.5),land.uniform(9,14),oak,True,6,8 if t > .7 else 0)
for (a,b),(p,q) in zip(stream,stream[1:]):
    n = round(9*hypot(p-a,3*(q-b))/max(.3,b))
    for k in range(n):
        f = (k+land.random())/n
        tree(a+(p-a)*f,(b+(q-b)*f)*land.uniform(.98,1.02),land.uniform(9,17),land.uniform(5,8.5),poplar,True,5,6)
for u0,t0,columns,lines in ((-12.6,.92,15,9),(-2.7,.7,15,8),(11.6,.94,16,9),(2.9,1.72,9,4),(-1.5,1.75,8,3),(15.9,1.6,10,5),(-15.8,1.7,10,4)):
    for i in range(columns):
        for j in range(lines):
            t = 324/(324/t0+11*(j-lines/2))
            tree(u0+10*(i-columns/2+.4*j)*t/eye_height,t,5.,6.4,olive,True,5,0)
for i in range(46):
    a, r = land.uniform(0,2*pi), land.uniform(.45,.98)
    u, t = 6.4+2.3*r*cos(a), 1.03+.2*r*sin(a)
    if abs(u-6.35) > 1.35 or t < 1.05:
        tree(u,t,land.uniform(5,9),land.uniform(6,11),oak,True,6,4)
far_trees.flush('Valley • Encinas y olivos')


def way(points, width, name, mat, distant):
    """A road with a level crown, through u and t."""
    path = []
    for k in range(len(points)-1):
        a, b, c, e = points[max(0,k-1)], points[k], points[k+1], points[min(len(points)-1,k+2)]
        for i in range(10):
            f = i/10
            path.append(tuple(.5*(2*q+(r-p)*f+(2*p-5*q+4*r-s)*f*f+(3*q-p-3*r+s)*f**3) for p,q,r,s in zip(a,b,c,e)))
    path.append(points[-1])
    real = [(eye_height*u/t,324/t) for u,t in path]
    vs = []
    for k in range(len(real)):
        (a,b), (p,q) = real[max(0,k-1)], real[min(len(real)-1,k+1)]
        n = hypot(p-a,q-b)
        for side in (1,-1):
            v, y = real[k][0]-side*width/2*(q-b)/n, real[k][1]+side*width/2*(p-a)/n
            t = 324/y
            x, d, z, m = spot(v*t/eye_height,t,distant)
            vs.append(xyz(x,d,z+(.35*m if distant else .035)))
    return mesh(name,vs,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(real)-1)],mat,True)


way(road,8.6,'Road bed',bd._fade(surface('Arcén','b9a582',.95),mist,low_sky),False)
for v in way(road,6.6,'Farm lanes',bd._fade(surface('Carretera','8d8782',.9),mist,low_sky),False).data.vertices:
    v.co.z += .02
way(far_road,7.4,'Valley • Carretera',material('Arcén'),True)

surface('Ventana','4b4a45',.4)
surface('Farola','565a50',.6)
for name,glow in (('Ventana',dict(night=3.4,dusk=3.,dawn=1.1,evening=.45,day=0.)),
                  ('Farola',dict(night=5.6,dusk=4.6,dawn=1.4,evening=.35,day=0.))):
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color('ffb765')
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow[phase],f)


def casa(b, at, p, q, w, l, eave, ridge, turn=0., wall='f4ecdd', roof='a8664a', lit=0, hip=0.):
    """A house in real metres, p to the right of `at` and q behind it. The ridge runs along w."""
    x, d, z, m = at
    c, s, back = cos(turn), sin(turn), lean(d)
    def corner(u, v, h):
        v, w = (q+u*s+v*c)*m, p+u*c-v*s
        return x+w*m, d+v*cos(back)+h*m*sin(back), z+h*m*cos(back)-v*sin(back)
    def loop(a, e, h):
        return [corner(-a/2,-e/2,h),corner(a/2,-e/2,h),corner(a/2,e/2,h),corner(-a/2,e/2,h)]
    rings(b,[loop(w,l,-3.),loop(w,l,eave)],wall)
    e = loop(w+.9,l+.9,eave-.2)
    r = [corner(-w/2-.45+hip,0,ridge),corner(w/2+.45-hip,0,ridge)]
    b.face([e[0],e[1],r[1],r[0]],roof)
    b.face([e[2],e[3],r[0],r[1]],roof)
    for (i,j,o),side in zip(((1,2,1),(3,0,0)),(1,-1)):
        if hip:
            b.face([e[i],e[j],r[o]],roof)
        else:
            u = side*(w/2+.02)
            b.face([corner(u,-side*l/2,eave),corner(u,side*l/2,eave),corner(u,0,ridge-.2)],wall)
    for j in range(lit):
        u = ((j+.5)/lit-.5)*w*.84
        low, high = .45*eave, min(.45*eave+1.6,eave-.4)
        b.face([corner(u+a,-l/2-.08,h) for a,h in ((-.6,low),(.6,low),(.6,high),(-.6,high))],'Ventana')


# A whitewashed cortijo around its courtyard, with a dovecote, sheds and a pair of cypresses.
def cortijo(name, u, t, power):
    x, d, z, m = spot(u,t)
    m *= .8
    at = x, d, z, m
    b = city_parts()
    casa(b,at,0,14,34,10,7.6,11.,0.,lit=6)
    casa(b,at,-15,1,26,8,4.8,7.6,pi/2)
    casa(b,at,15,1,26,8,4.8,7.6,pi/2)
    casa(b,at,-15,-11.6,8.4,1.2,4.8,6.6)
    for p,w in ((-6.6,9.),(6.6,9.)):
        b.block(x+p*m,d-11.7*m,z+1.2*m,w*m,.7*m,3.6*m,'f4ecdd')
    for p in (-2.4,2.4):
        b.block(x+p*m,d-11.9*m,z+2.4*m,1.3*m,1.2*m,6.*m,'f4ecdd')
    b.block(x,d-11.9*m,z+5.6*m,6.6*m,1.3*m,1.2*m,'a8664a')
    b.block(x-15*m,d-12.4*m,z+2.*m,1.7*m,.2*m,3.*m,'Ventana')
    b.block(x+15*m,d-12.*m,z+2.*m,2.6*m,.3*m,3.4*m,'5f4a38')
    casa(b,at,31,10,22,12,5.2,8.6,-.12,'e9d9bd','a65a3c')
    casa(b,at,-14.5,17,6.6,6.6,12.4,15.4,0.,hip=3.6,lit=1)
    bd.veil(b,air(d),0.,low_sky).draw(name,0,0,0)
    for p,q,h in ((22.6,-9,13.),(25.4,-10.5,11.),(-22.5,6,12.)):
        cypress = xyz(x+p*m,d+q*m,z)
        loops = [[cypress+(across*cos(a)+depth*sin(a))*r*m+up*f*h*m for a in (k*pi/3 for k in range(6))]
                 for f,r in ((.05,.5),(.25,1.25),(.6,1.05),(1.,.06))]
        for a,c in zip(loops,loops[1:]):
            for k in range(6):
                near_trees.face([a[k],a[(k+1)%6],c[(k+1)%6],c[k]],oak+k%2)
    lamp(name,xyz(x+1.5*m,d-15.*m,z+5.4*m),power,.12,'ffb768')


cortijo('Cortijo',-5.5,2.8,34.)
if not portrait:
    cortijo('Finca',14.6,2.72,34.)
near_trees.flush('Lowland windbreak')['breeze'] = .14

# A lorry on the way to the plain, and retinto cattle between the oaks.
x, d, z, m = spot(3.75,2.91)
b = city_parts()
b.block(1.6,0,2.55,11.2,2.5,2.9,'f0ebe0')
b.block(1.6,-1.27,2.3,11.2,.06,.5,'b8442f')
b.block(-5.7,0,1.9,2.5,2.4,2.5,'b8442f')
b.block(-5.95,-.02,2.45,2.1,2.44,.9,'2c3a48')
b.block(.6,0,.95,13.,2.2,.4,'3a3b3d')
for p in (-5.6,-2.4,4.6,5.9):
    b.tube((p,-1.25,.5),(p,1.25,.5),.52,'2a2a2c',n=8)
for p,mat in ((-7.,'Ventana'),(7.25,'b8442f')):
    for q in (-.8,.8):
        b.block(p,q,1.3,.12,.4,.3,mat)
bd.put(b,'Camión',x,d,z+.05,-.055,haze=air(d),sky=low_sky,scale=m)


def cow(b, u, t, turn, coat, distant=None):
    x, d, z, m = spot(u,t,distant)
    m *= 1.4
    c, s = cos(turn)*m, sin(turn)*m
    def part(p, q, h, w, l, tall):
        k = len(b.vs)
        b.block(0,0,z+h*m,w,l,tall*m,coat)
        b.vs[k:] = [(x+(a+p)*c-(e+q)*s,d+(a+p)*s+(e+q)*c,v) for a,e,v in b.vs[k:]]
    part(0,0,1.05,1.9,.64,.74)
    down = land.random() < .6
    part(1.14,0,.6 if down else 1.4,.6,.32,.34)
    part(.92,0,.86 if down else 1.22,.4,.3,.5)
    for p in (-.76,.7):
        for q in (-.2,.2):
            part(p,q,.34,.16,.14,.72)


b = city_parts()
for u0,t0,count,coat in ((-.1,2.66,6,'7d3f24'),(-10.6,2.8,6,'7d3f24'),(-10.3,3.2,5,'2b2624'),(-15.2,2.7,7,'2b2624')):
    for j in range(count):
        cow(b,u0+land.gauss(0,.55),t0*land.uniform(.92,1.08),land.uniform(-.5,.5)+pi*land.randrange(2),coat)
bd.veil(b,.06,0.,low_sky).draw('Vacas retintas',0,0,0)


# The castle hill with its white town, and smaller villages farther out.
def pueblo(name, places, haze):
    b = city_parts()
    for u,t in places:
        casa(b,spot(u,t,True),0,0,land.uniform(8,14),land.uniform(7,10),land.uniform(4.6,8.),land.uniform(8.6,11.4),
             land.uniform(-.6,.6),land.choice(('f6efe1','efe4d0','f4ecdd','e8d6b8')),land.choice(('a8664a','96583f','b98460','a87353')),
             land.randrange(3))
    return bd.veil(b,haze,0.,low_sky).draw('Valley • '+name,0,0,0)


def stand(parts, name, u, t, turn=0., sink=0., **options):
    x, d, z, m = spot(u,t,True,loma(u,t)-sink)
    options.setdefault('haze',air(d))
    ob = bd.put(parts,name,x,d,z,turn,paint=True,sky=low_sky,scale=m,**options)
    ob.rotation_euler = (Matrix.Rotation(-lean(d),3,across) @ ob.rotation_euler.to_matrix()).to_euler()


pueblo('Pueblo blanco',[(6.35+land.gauss(0,1.1),1.065+.235*land.random()**1.1) for j in range(118)],.14)
stand(bd.castle(33,64,wall='b98f66',style='fort'),'Castillo',6.4,1.03,.3,2.4,flood=.9,haze=.16)
stand(bd.church(36,wall='c9a985',roof='redtile',cap='slate',head='pyramid',slim=1.25),'Santa María',5.2,1.17,.85,flood=.8,haze=.14)
for u,t,count in ((-1.4,.34,15),(10.8,.36,18),(-12.2,.4,20),(15.6,.5,22),(-17.4,.32,16),(2.6,.22,12),(20.4,.3,14)):
    pueblo('Aldea',[(u+land.gauss(0,46)*t/eye_height,t*land.uniform(.93,1.07)) for j in range(count)],air(106-72*(t/2.7)**.62))
    stand(bd.church(27,wall='cream',roof='redtile',cap='slate',head='pyramid'),'Iglesia',u,t,.7,flood=.5)

# Street lamps in the villages, along the road and at the farms on the plain.
b = city_parts()
for u,t in ([(6.3+land.gauss(0,1.2),1.04+.26*land.random()) for j in range(26)]
            +[(a+(p-a)*k/3,b0+(q-b0)*k/3) for (a,b0),(p,q) in zip(far_road[1:],far_road[2:]) for k in range(3)]
            +[(v+land.gauss(0,.5),w*land.uniform(.92,1.08)) for v,w in ((-1.4,.34),(10.8,.36),(-12.2,.4),(15.6,.5),(-17.4,.32),(2.6,.22),(20.4,.3)) for j in range(6)]
            +[(land.uniform(-24,24),land.uniform(.05,.3)) for j in range(46)]+[(land.uniform(-24,24),land.uniform(.3,1.5)) for j in range(22)]):
    x, d, z, m = spot(u,t,True)
    r = max(.4*m,.021/lens.scale(d,z))
    b.face([(x-r,d-.05,z+5*m-r),(x+r,d-.05,z+5*m-r),(x+r,d-.05,z+5*m+r),(x-r,d-.05,z+5*m+r)],'Farola')
bd.veil(b,.25,0.,low_sky).draw('Valley • Farolas',0,0,0).visible_shadow = False

group('09  •  Storage yard')
block(2,0,.025,21.9,24.4,.13,'Aggregate')
block(1.95,0,.097,1.65,23.4,.025,'Service lane')
for side in (-1,1):
    rib(1.95+side*.811,0,.112,.063,23.36,.012,'Lid')
for j in range(11):
    rib(1.95,-10.73+2.16*j,.112,1.56,.04,.012,'Concrete')


# The cast plinth, raised lid and two cooling cassettes retain their
# silhouettes at thumbnail size. Seams and recessed doors read close up.
def battery(x, y):
    block(x,y,.19,3.4,1.44,.18,'Concrete')
    block(x,y,.93,3.15,1.25,1.35,'Enclosure',.027)
    rib(x,y,.31,3.22,1.27,.075,'Galvanized')
    rib(x,y,1.584,3.19,1.29,.044,'Hardware')
    rib(x,y,1.626,3.23,1.32,.064,'Enclosure')
    for side in (-1,1):
        rib(x,y+side*.58,1.675,3.16,.054,.04,'Lid')
        rib(x+side*1.551,y,1.675,.054,1.16,.04,'Lid')
    for k in range(4):
        rib(x-1.131+.754*k,y,1.662,.733,1.083,.026,'Lid')
    # Cooling fans and a painted service end, legible from the higher eye.
    for side in (-1,1):
        p = plot(x+1.118,y+.279*side,1.675)
        rod(p,p+up*.036,.219,'Fin',n=10)
        rod(p+up*.036,p+up*.048,.173,'Hardware',n=10)
        rod(p+up*.048,p+up*.061,.059,'Galvanized',n=6)
    rib(x-1.49,y,1.682,.156,1.094,.025,'Mint')
    for k in range(3):
        end = x-1.495+k*.672
        rib(end+.323,y-.642,.93,.624,.05,1.154,'Lid')
        for j in range(3):
            rib(end+.12+j*.199,y-.678,.915,.048,.044,1.063,'Enclosure')
        rib(end+.025,y-.687,.92,.027,.049,1.132,'Hardware')
        rib(end+.118,y-.72,.864,.034,.047,.179,'Slate')
    rib(x-.512,y-.716,1.472,1.984,.059,.131,'Mint')
    rib(x+1.01,y-.673,.937,.904,.093,1.162,'Enclosure')
    rib(x+1.01,y-.734,.942,.742,.06,.895,'Hardware')
    for k in range(7):
        rib(x+1.01,y-.781,.571+.123*k,.721,.049,.048,'Fin')
    rib(x+1.61,y,1.472,.085,1.053,.131,'Mint')
    for side in (-1,1):
        rib(x+1.58,y+side*.548,.95,.062,.084,1.237,'Enclosure')
    rib(x+1.6,y,.902,.065,.891,.981,'Hardware')
    for k in range(9):
        rib(x+1.65,y-.401+k*.101,.903,.088,.046,.932,'Fin')
    rib(x+1.645,y,.88,.081,.91,.04,'Enclosure')
    rib(x+1.507,y-.675,1.282,.091,.047,.102,'Warning')
    rib(x+1.507,y-.675,1.438,.078,.047,.059,'Signal')


for x in (-5.42, -.88):
    for j in range(10):
        y = -9.76+j*2.16
        battery(x,y)
        if j%2 == 0:
            block(x-1.86,y,.54,.45,1.02,.87,'Inverter',.018)
            rib(x-1.86,y,.997,.52,1.05,.066,'Lid')
            rib(x-1.86,y-.514,.61,.344,.041,.507,'Hardware')
            for k in range(4):
                rib(x-1.86,y-.536,.451+k*.089,.311,.04,.034,'Fin')

# Transformers with radiator banks, bushings and overhead buswork.
for y in (-7,-2,3,8):
    block(5,y,.17,3.7,3.9,.18,'Concrete')
    block(5,y,1,1.8,1.74,1.42,'Inverter',.04)
    rib(5,y,1.69,1.89,1.836,.099,'Hardware')
    for k in range(12):
        rib(4.17+k*.15,y-.99,.953,.066,.28,1.14,'Hardware')
        rib(6,y-.8+k*.15,.953,.25,.059,1.19,'Hardware')
    for z in (.42,1.49):
        rib(5,y-1.098,z,1.8,.076,.062,'Fin')
        rib(6.101,y,z,.085,1.782,.062,'Fin')
    rib(4.54,y-1.127,1.084,.317,.066,.302,'Aluminium')
    rib(4.54,y-1.168,1.128,.253,.029,.137,'Warning')
    rod(plot(4.14,y+.46,1.91),plot(5.85,y+.46,1.91),.211,'Aluminium')
    for k in range(3):
        x=4.45+.55*k
        rod(plot(x,y-.44,1.6),plot(x,y-.44,2.43),.063,'Basalt',n=7)
        for i in range(5):
            rib(x,y-.44,1.82+.1*i,.185,.185,.036,'Slate')
        rod(plot(x,y-.44,2.42),plot(7.4,y+.55*k,3.46),.024,'Galvanized',n=4)
        rod(plot(7.4,y+.55*k,3.46),plot(11.9,y+.55*k,3.46),.046,'Aluminium',n=6)
    # A row of three ceramic disconnectors under the bus.
    block(9.56,y+.55,.165,1.15,2.5,.139,'Concrete')
    for j in range(3):
        cable = y+.55*j
        rib(9.56,cable,1.2,.12,.12,2.04,'Galvanized')
        rib(9.56,cable,2.54,.09,.09,1.77,'Slate')
        for i in range(7):
            rib(9.56,cable,2.25+i*.132,.24,.24,.049,'Slate')
        rib(9.56,cable,3.15,.176,.176,.127,'Aluminium')
    for x in (7.4,11.9):
        rib(x,y+.55,3.32,.135,3,.14,'Galvanized')
        for dy in (-.7,1.8):
            rib(x,y+dy,1.7,.13,.13,3.28,'Galvanized')
    block(3.39,y-1,.69,.72,.7,1.12,'Pearl',.012)
    rib(3.39,y-1,1.27,.76,.78,.073,'Aluminium')
    rib(3.39,y-1.372,.77,.59,.096,.871,'Lid')
    rib(3.393,y-1.43,.94,.34,.031,.17,'Hardware')
    rib(3.473,y-1.451,.94,.054,.012,.044,'Signal')
    rib(3.611,y-1.441,.676,.057,.073,.177,'Slate')

# Wire mesh perimeter, sliding gate and maintenance lane.
for x0,y0,x1,y1 in [(-8,-11.55,.9,-11.55),(3.15,-11.55,12.6,-11.55),
                      (-8,11.55,12.6,11.55),(-8,-11.55,-8,11.55),
                      (12.6,-11.55,12.6,11.55)]:
    dx,dy=x1-x0,y1-y0
    n=round((dx+dy)/1.65)
    for i in range(n*10+1):
        width=.051 if i%10==0 else .011
        rib(x0+dx*i/(n*10),y0+dy*i/(n*10),.62,width,width,1.04,'Galvanized')
    for z in (.19,.68,1.08):
        rib(x0+dx/2,y0+dy/2,z,dx+.025,dy+.025,.028,'Galvanized')
for i in range(17):
    rib(.9+i*.14,-11.57,.64,.046,.05,1.04,'Slate')
for z in (.19,1.14):
    rib(2.02,-11.57,z,2.29,.07,.06,'Slate')

# Gate piers, warning bands and bollards.
for x in (.88,3.16):
    rib(x,-11.57,.729,.159,.178,1.29,'Hardware')
    rib(x,-11.57,1.355,.175,.184,.086,'Amber')
    rib(x,-11.68,.827,.129,.058,.208,'Warning')
for x in (.59,3.46):
    for y in (-11.83,-11.31):
        rib(x,y,.39,.116,.116,.61,'Warning')
        rib(x,y,.571,.121,.121,.12,'Slate')
for x in (-7.21,2.94,12.1):
    for y in (-11,0,10.3):
        p = plot(x,y,.11)
        rod(p,p+up*2.53,.033,'Galvanized',.022,n=8)
        arm = p+up*2.52 + row*(.133 if x < 0 else -.133)
        box(arm,(.276,.162,.078),'Light',.021,-yaw-turn)
        rib(x,y,.265,.152,.152,.347,'Hardware')
        box(arm+up*.064,(.332,.213,.064),'Galvanized',.016,-yaw-turn)
        # Direct the pool of light into the yard and away from the lenses.
        lamp('Yard lantern',arm-up*.069,54 if x<0 else 72,.35,'ffbe86',
             p+row*(.58 if x<0 else -.58)+aisle*(.61 if y<0 else -.61))

# A high-roof maintenance van gives the aisle a familiar scale.
def service_van(x, y):
    block(x,y,.452,.885,2.05,.427,'Warning',.073)
    block(x,y+.392,.847,.873,1.267,.574,'Warning',.058)
    block(x,y-.508,.853,.849,.641,.411,'Blue glass',.067)
    block(x,y-.482,1.06,.864,.622,.111,'Lid',.044)
    rib(x,y-.995,.391,.886,.106,.12,'Slate')
    rib(x,y-1.032,.539,.421,.02,.106,'Hardware')
    rib(x,y+.384,1.124,.558,1.23,.03,'Lid')
    for rail in (-.19,.19):
        rib(x+rail,y+.18,1.176,.055,1.89,.068,'Hardware')
    for step in range(7):
        rib(x,y-.62+.25*step,1.212,.433,.049,.048,'Enclosure')
    for side in (-1,1):
        offset = x+.436*side
        for axle in (y-.674,y+.697):
            rod(plot(offset-.063,axle,.286),plot(offset+.063,axle,.286),.177,'Basalt')
            rib(offset+.063*side,axle,.286,.016,.114,.114,'Fin')
        rib(x+.317*side,y-1.026,.564,.173,.045,.092,'Amber')
        rib(offset,y-.716,.846,.123,.127,.089,'Slate')
        rib(offset,y-.311,.832,.057,.058,.493,'Enclosure')
        rib(offset,y+.363,.462,.026,1.156,.062,'Hardware')
        rib(offset,y+.516,.799,.022,.897,.027,'Mint')
        rib(offset,y+.946,.739,.016,.053,.311,'Oxide')


service_van(1.81,-7.68)

# The service track runs along the drainage ditch.
group('07  •  Access and drainage')
west,east = (-40,56) if portrait else (-50,83)
span = east-west
block((west+east)*.5,-13.12,.013,span,1.56,.084,'Aggregate')
block(1.95,-12.14,.033,2.4,.9,.094,'Concrete')
for s in (-1,1):
    # Keep shoulders a little irregular outside the compacted wheel paths.
    grid_mesh('Access track edge',216,1,lambda i,j: plot(west+i*span/216,
            -13.12+s*(.75+j*(.123+.051*sin(i*.942)+.047*cos(i*1.19))),.055-j*.119),
            'Aggregate')
    grid_mesh('Compacted gravel',268,1,lambda i,j: plot(west+i*span/268,
            -13.12+s*(.211+j*.207)+.046*sin(i*.205),.058),'Wheel tracks')
grid_mesh('Channel',400,16,lambda i,j: plot(west+span*i/400, -17.02+.15*j,
          -.076 + .009*sin(j*1.12+.31*i)+.006*cos(2*j-.44*i)), 'Drain')
details.flush('Steelwork and fence')

group('03  •  Photovoltaic fields')


# Thin low-iron glass over dark silicon. The low sun reflects along the west
# edge of the tables. Keep the broad glow in the bake, with the small moving
# highlight handled by the same 'PV cells' pass as the terrace scene.
def solar_glass():
    nt = material('PV cells').node_tree
    bs = nt.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value = .29
    bs.inputs['Roughness'].default_value = .23
    bs.inputs['Coat Weight'].default_value = .162
    bs.inputs['Coat Roughness'].default_value = .13
    ramp = next(node.color_ramp for node in nt.nodes if node.type == 'VALTORGB')
    ramp.elements[0].color = color('1d2449')
    ramp.elements[1].color = color('273c65')
    # The racks share a sun direction. Small differences in adjustment
    # move the glint slightly between neighbouring tables.
    rack = nt.nodes.new('ShaderNodeObjectInfo').outputs['Random']
    skew = nt.nodes.new('ShaderNodeMath')
    skew.operation = 'MULTIPLY_ADD'
    nt.links.new(rack,skew.inputs[0])
    skew.inputs[1].default_value = 1.49
    skew.inputs[2].default_value = 14.86 if portrait else 5.85
    offset = nt.nodes.new('ShaderNodeMath')
    offset.operation = 'ADD'
    nt.links.new(skew.outputs[0],offset.inputs[1])
    nt.links.new(projection(nt, across + .041*depth), offset.inputs[0])
    # A tight core and soft falloff let the silicon show through the glare.
    falloff = nt.nodes.new('ShaderNodeMath')
    falloff.operation = 'MULTIPLY_ADD'
    nt.links.new(offset.outputs[0], falloff.inputs[0])
    nt.links.new(offset.outputs[0], falloff.inputs[1])
    falloff.inputs[2].default_value = .673
    glare = nt.nodes.new('ShaderNodeMath')
    glare.operation = 'DIVIDE'
    glare.inputs[0].default_value = 1
    nt.links.new(falloff.outputs[0], glare.inputs[1])
    perspective = nt.nodes.new('ShaderNodeMapRange')
    perspective.inputs['From Min'].default_value = -83
    perspective.inputs['From Max'].default_value = 14
    perspective.inputs['To Min'].default_value = .49
    perspective.inputs['To Max'].default_value = .17
    nt.links.new(projection(nt, depth), perspective.inputs['Value'])
    bright = nt.nodes.new('ShaderNodeMath')
    bright.operation = 'MULTIPLY'
    nt.links.new(perspective.outputs[0], bright.inputs[0])
    nt.links.new(glare.outputs[0], bright.inputs[1])
    nt.links.new(bright.outputs[0], bs.inputs['Emission Strength'])
    reflected = {
        'dawn': ('ffb785', .54), 'day': ('99cfff', .19), 'evening': ('ffa55b', 1.28),
        'dusk': ('ffa772', .27), 'night': ('638adc', .012),
    }
    for frame, phase in moments:
        key(bs.inputs['Emission Color'], 'default_value', color(*reflected[phase]), frame)


solar_glass()
surface('Cell joint','7988a7',.41,.34)
surface('Laser contact','53617f',.37,.31)
lines = Batch([aluminium,'Cell joint','Laser contact'])


# All racks use two rows of the same modules. Only the level of detail
# changes near the camera, including interconnects and the steel braces.
module_depth = 1.12


def array(x,y,w):
    size = module_depth
    centre = plot(x,y,.52*size)
    slope = aisle*.88 + normal*.48
    def corner(u,v):
        return centre+row*(u*w)+slope*(v*size)
    mesh('PV glass',[corner(-.5,-.5),corner(.5,-.5),corner(.5,.5),corner(-.5,.5)],
         [(0,1,2,3)],'PV cells')
    lift = normal*.006
    n = max(1,round(w/(size*.34)))
    t=size*.0049/w
    for i in range(n+1):
        u=i/n-.5
        lines.face([corner(u-t,-.5)+lift,corner(u+t,-.5)+lift,
                    corner(u+t,.5)+lift,corner(u-t,.5)+lift],
                   0 if i in (0, n) else 1)
    for i in range(3):
        v=i*.5-.5
        lines.face([corner(-.5,v-.006)+lift,corner(.5,v-.006)+lift,
                    corner(.5,v+.006)+lift,corner(-.5,v+.006)+lift],0 if i != 1 else 1)
    if y < -17:
        for i in range(1,n*3):
            if i%3 == 0: continue
            u=i/(n*3)-.5
            t=.002/w
            lines.face([corner(u-t,-.5)+lift,corner(u+t,-.5)+lift,
                        corner(u+t,.5)+lift,corner(u-t,.5)+lift],2)
        for i in range(1,8):
            v=i/8-.5
            lines.face([corner(-.5,v-.002)+lift,corner(.5,v-.002)+lift,
                        corner(.5,v+.002)+lift,corner(-.5,v+.002)+lift],2)
        for sign in (-1,1):
            rod(corner(-.5,.5*sign),corner(.5,.5*sign),.009,aluminium,n=6)
        # Reflective edge profiles, including the short end facing the
        # camera. Keep the inset lip in the same pass as the grid lines.
        for a,b in ((corner(-.5,-.5),corner(.5,-.5)),(corner(.5,-.5),corner(.5,.5))):
            lines.face([a-normal*.043,b-normal*.043,b+lift,a+lift],0)
    for i in range(4):
        u=(i-1.5)*.25
        a = corner(u,0)
        rod(a-normal*.74*size,a,.02*size,'Fin',n=5)
        if y < -17:
            rod(a-normal*.26*size,corner(u,-.43),.014*size,'Galvanized',n=4)


# Clip the oblique racks to the supported field. Coordinate the same edges
# across the two sides of the canal, including partially visible end tables.
field_half = 38 if portrait else 56
near_edge = -128 if portrait else -91
def table(left,right,y):
    left = max(left,(-field_half-y*sin(turn))/cos(turn))
    right = min(right,(field_half-y*sin(turn))/cos(turn),(y*cos(turn)-near_edge)/sin(turn))
    for a,b in [(left,min(right,track-1.15)),(max(left,track+1.15),right)]:
        if b-a >= .19:
            array((a+b)/2,y,b-a)


# Two banks meet along a service track beyond the switchyard.
edge = 11.34
grade = .112
for j in range(18 if portrait else 21):
    y = -10.65+j*2.93
    boundary = ((cos(turn)-grade*sin(turn))*y-edge)/(sin(turn)+grade*cos(turn))
    for i in range(-8,9):
        x, width = 2.15+9.55*i, 9.13
        if -2 < i < 2 and y < 13:
            if i != -1: continue
            # A short table fits the strip between the fence and the next
            # block, which ends at x = -12.385.
            x, width = -10.71, 2.89
        left = max(x-width*.5, boundary)
        right = x+width*.5
        table(left,right,y)

# A strip of dehesa follows an old wall through the lower field. End each
# table at a whole bay on either side of the trees and grazing land.
def meadow(y):
    t = -y-19
    middle = 22.6+.59*t+4.35*sin(t*.14+.22)
    half = 4.93+1.43*cos(.31*t-2.27)+.54*sin(t*.19)
    return middle,half


rows = 38 if portrait else 31
for j in range(rows):
    y = -19.4 - j*2.96
    middle,half = meadow(y)
    for side in (-1,1):
        for k in range(10):
            # Leave a grass headland for grazing and maintenance vehicles
            # to turn beside the culvert, clear of the inverter cabinet.
            if side == -1 and j == k == 0:
                continue
            x = track + side*(5.79+k*9.55)
            left,right = x-4.565,x+4.565
            for a,b in ((left,min(right,middle-half)),(max(left,middle+half),right)):
                bays = int((b-a+.01)/.38)
                if bays >= 7:
                    start = a if a == left else b-bays*.38
                    table(start,start+bays*.38,y)

# Distant arrays recede toward the flat agricultural horizon.
veiled(surface('Remote cells','344872',.34,.42))


# Clip the distant fields and farm road against the switchyard corner.
# These lines satisfy d = intercept + grade*x in the camera's ground plane.
def beside_yard(left, right, intercept):
    west = (-9.38+sin(turn)*intercept)/(cos(turn)-grade*sin(turn))
    east = (12.65-cos(turn)*intercept)/(sin(turn)+grade*cos(turn))
    if west < east:
        if left < west: yield left, min(west,right)
        if right > east: yield max(left,east), right
    else:
        yield left, right


for j in range(2):
    d = edge+3.32+j*3.29
    for a in range(-7,8):
        x = a*8
        start = max(x-3.91,-field_half)
        end = min(x+3.91,(18.7-d)/grade,field_half)
        for left,right in beside_yard(start,end,d):
            if right-left < .16: continue
            middle = (left+right)*.5
            centre = plain(middle,d+middle*grade,.52*module_depth)
            u = (across+depth*grade)*((right-left)*.5)
            v = (depth*.94+normal*.34)*(.5*module_depth)
            mesh('Far tables',[centre-u-v,centre+u-v,centre+u+v,centre-u+v],[(0,1,2,3)],'Remote cells')
            for k in range(4):
                p = centre+u*(k-1.5)*.5
                rod(p-up*.73,p,.024,'Fin',n=5)
            count = max(1,round((right-left)*2.5))
            for i in range(count):
                p = centre + u*(2*i/count-1) + normal*.009
                e = across*.007
                lines.face([p-v-e,p-v+e,p+v+e,p+v-e],1)
lines.flush('Panel mullions')

group('07  •  Maintenance tracks')
# Meet the cross road on its centreline beyond the far corner of the yard.
road = edge+2.15
track_end = (road+track*(sin(turn)+grade*cos(turn)))/(cos(turn)-grade*sin(turn))
block(track,(track_end-12.35)/2,-.033,1.616,track_end+12.35,.071,'Aggregate')
block(track,-15.89,-.13,1.62,4.25,.38,'Concrete')
track_start = -89 if portrait else -95
block(track,(track_start-18)/2,-.08,1.58,-18-track_start,.28,'Aggregate')
# The lower blocks share a narrow gravel access lane between two solar rows.
# Trim the lane at the same boundary as the modules, including on the right
# where a diagonal row can leave the site through its near edge.
cross_left = (-field_half-crossing*sin(turn))/cos(turn)
cross_right = min((field_half-crossing*sin(turn))/cos(turn),
                  (crossing*cos(turn)-near_edge)/sin(turn))
for a,b in [(cross_left,track-.78),(track+.78,cross_right)]:
    block((a+b)/2,crossing,-.08,b-a,1.39,.244,'Aggregate')
    for side in (-1,1):
        grid_mesh('Wheel path',120,1,lambda i,j: plot(a+(b-a)*i/120,
                  crossing+side*(.156+j*.21)+.042*sin(i*.183),.044),'Wheel tracks')
for s in (-1,1):
    grid_mesh('Wheel path',128,1,lambda i,j: plot(
        track+s*(.188+j*.21)+.034*cos(i*.252), i*(track_end+12.34)/128-12.34,.005),'Wheel tracks')
    grid_mesh('Wheel path',round((-18-track_start)/.343),1,lambda i,j: plot(
        track+s*(.188+j*.21)+.031*cos(i*.187), i*.343+track_start,.062),'Wheel tracks')
    block(track+s*.79,-15.89,.122,.112,4.25,.155,'Concrete')
    for y in (-17.81,-14):
        block(track+s*.79,y,.369,.088,.088,.42,'Hardware')
        block(track+s*.79,y,.51,.092,.092,.084,'Warning')
    for h in (.309,.515):
        block(track+s*.79,-15.905,h,.054,3.81,.044,'Warning')
    for y in (-16.86,-15.91,-14.95):
        block(track+s*.79,y,.36,.058,.06,.339,'Galvanized')
    block(track+s*.785,-17.83,.594,.145,.145,.077,'Amber')
    lamp('Culvert light',plot(track+s*.786,-17.84,.67),3.1,.17,'ffcc8c')
    # Rack-side junction cabinets, accessible from the gravel lane.
    for y in (-21,-32.84,-44.68):
        x = track + s*.998
        block(x,y,.081,.347,.67,.284,'Concrete')
        block(x,y,.456,.268,.571,.469,'Lid',.009)
        block(x,y,.698,.306,.619,.039,'Slate',.006)
        block(x-s*.137,y,.526,.012,.461,.031,'Mint')
        block(x-s*.137,y-.172,.427,.013,.068,.079,'Warning')
        block(x-s*.138,y+.16,.41,.015,.074,.068,'Signal')

# A compact tractor with a low flail mower. Its tyres sit in the two
# worn tracks of the service lane.
def mower(x,y):
    block(x,y,.453,.562,1.64,.218,'Slate')
    block(x,y-.435,.716,.633,.827,.389,'Oxide',.048)
    block(x,y-.853,.67,.51,.027,.25,'Hardware')
    block(x,y+.301,.683,.83,.722,.251,'Oxide',.018)
    block(x,y+.318,1.054,.775,.659,.548,'Blue glass',.055)
    block(x,y+.319,1.377,.943,.852,.13,'Enclosure',.047)
    for side in (-1,1):
        for axle,r in ((-.554,.26),(.485,.393)):
            tip = plot(x+.57*side,y+axle,.063+r)
            rod(tip,tip-row*.249*side,r,'252631',n=14)
            rod(tip,tip+row*.019*side,r*.56,'Warning',n=10)
        for dy in (.02,.624):
            block(x+.368*side,y+dy,1.068,.051,.059,.558,'Hardware')
        block(x+.503*side,y+.402,.887,.369,.767,.054,'Oxide')
        block(x+.251*side,y-.873,.813,.093,.039,.071,'Amber')
        rod(plot(x+.22*side,y+.83,.434),plot(x+.412*side,y+1.26,.314),.035,'Hardware',n=6)
    block(x,y+1.437,.321,1.317,.59,.317,'Warning',.055)
    block(x,y+1.75,.252,1.27,.045,.145,'Hardware')
    rod(plot(x-.309,y-.132,.877),plot(x-.309,y-.132,1.37),.036,'Slate',n=7)


mower(track,-27.4)


def verge(x,offset):
    return plain(x,road+grade*x+offset,-.031)


for left,right in beside_yard(-field_half,field_half,road):
    mesh('Crossing',[verge(left,-.38),verge(right,-.38),verge(right,.38),verge(left,.38)],
         [(0,1,2,3)],'Aggregate')
    count = round((right-left)*.28)
    for i in range(count):
        p = verge(left+(i+.58)*(right-left)/count,.411)
        rod(p,p+up*.81,.022,'Galvanized',.014,n=6)
        box(p+up*.82,(.111,.097,.061),'Amber',.008)

group('12  •  Canal banks')
# A broad understorey of short bent blades follows the bank contours.
# One triangle per blade is enough here, away from the silhouette.
meadow_start = -108 if portrait else -83
meadow_width = 29 if portrait else 44
for i in range(61000 if portrait else 44300):
    y = rand(meadow_start,-17.22)
    x = (rand(-meadow_width,meadow_width)-y*sin(turn))/cos(turn)
    if abs(x-track)<.89 or abs(y-crossing)<.81 or y*cos(turn)-x*sin(turn)<near_edge: continue
    p = plot(x,y,ground_level(x,y)-.039)
    gust = .62+.38*cos(x*.71+y*.53)
    blade = rand(.114,.261)*(.72+.41*gust)
    for j in range(5):
        a = rand(0,2*pi)
        side = row*cos(a)+aisle*sin(a)
        root = p + side*rand(.04,.221)
        tip = root + up*blade*rand(.51,1.08) + side*.089 + across*(.065*gust)
        width = (row*sin(a)-aisle*cos(a))*rand(.017,.037)
        tussock.face([root-width,root+width,tip],choose([0,0,1,2,2,3]))
tussock.flush('Low pasture')

# Only the taller clumps, rushes and seed heads use the animated cutout.
for i in range(2050):
    x = rand(-37,56)
    if abs(x-track)<.91: continue
    y = choose([-17.23,-14.41])+rand(-.14,.14)
    tuft(plot(x,y,ground_level(x,y)-.043),rand(.203,.531),.243,15,1 if i%17==0 else 0)
for i in range(648):
    x = choose([13.38,15.99,-9.1])+rand(-.377,.377)
    tuft(plot(x,rand(-12,11),-.036),rand(.134,.38),.179,15)
for i in range(680):
    y = rand(meadow_start,-17.8)
    x = (rand(-meadow_width,meadow_width)-y*sin(turn))/cos(turn)
    if abs(x-track)<1.48 or abs(y-crossing)<1.48 or y*cos(turn)-x*sin(turn)<near_edge: continue
    for j in range(5):
        a,b = x+rand(-.63,.63),y+rand(-.29,.29)
        tuft(plot(a,b,ground_level(a,b)-.042),rand(.182,.317),.226,14,1 if i%6==0 else 0)

# The dry-stone wall breaks at the farm crossing. The taller trees and the
# stones have depth. Grass, poppies and broom are captured with the ground.
group('12  •  Cañada')
surface('Aged limb','896449',texture=('3c281c',(14,11,2),.037))
greens = ('303d23','435526','606c31','818643','a8a95e')
for i,tone in enumerate(greens):
    foliage('Olive leaf %d'%i,tone,(greens[max(0,i-1)],(8,9,8),.023))
wall_stones = ('938065','a89b7e','89795f','bbaa87','796b57')
field = Frame('Dry stone boundary',z=origin.z,turn=-degrees(turn))
prairie = Random(781)
for k in range(2):
    y = -18.33-.16*k
    while y > -83:
        length = prairie.uniform(.36,.75)
        v = y-.5*length
        y -= length
        if abs(v-crossing)<1.35 or -33.7<v<-31.4:
            continue
        x = meadow(v)[0]+1.24
        dx = meadow(v+.5)[0]-meadow(v-.5)[0]
        f = field.child(x,v,ground_level(x,v),-degrees(atan(dx)))
        f.box(0,0,.048+.22*k,.42-.073*k,length*hypot(1,dx)+.013,
              prairie.uniform(.285,.388),prairie.choice(wall_stones))
for y,offset,height in ((-23.3,-.86,4.15),(-28.2,2.49,2.84),(-38.6,-.73,3.35),
                        (-53.6,2.63,3.46),(-64.7,-1.08,4.11),(-71.3,-.72,2.78)):
    x = meadow(y)[0]+offset
    root = field.child(x,y,ground_level(x,y)-.07,name='Encina')
    broadleaf(root,height,prairie,'Olive',spread=1.38)

seedheads = Batch(['66832d','768432','b0a348','d5bb61','ffcd32','f67519','e63118','fff2b4'])
for i in range(1720):
    if i < 1280:
        y = prairie.uniform(-81,-18.1)
        mid,half = meadow(y)
        x = mid+prairie.uniform(-half,half)
        if abs(y-crossing)<1.09 or abs(x-mid-1.24)<.17:
            continue
    else:
        x = prairie.uniform(-23,44)
        y = prairie.choice((-17.37,-14.36))+prairie.uniform(-.13,.13)
        if abs(x-track)<1.4:
            continue
    p = plot(x,y,ground_level(x,y)-.062)
    patch = sin(1.15*x-.48*y)+.64*cos(1.16*y+.4*x)
    h = prairie.uniform(.28,.59)
    for j in range(12):
        a = j*2.4
        tip = p+row*cos(a)*h+aisle*sin(a)*h+up*h*prairie.uniform(.51,1.14)
        blade = (row*sin(a)-aisle*cos(a))*.047
        seedheads.face([p-blade,p+blade,tip],prairie.randrange(4))
        if patch>.76 or patch<-1.08:
            tone = (6 if patch<0 else prairie.choice((4,4,4,5,7)))
            seedheads.leaf(tip-blade*1.3,tip+blade*1.3+up*.06,.081,a-yaw-turn,tone,.051)
seedheads.flush('Ground cover • poppies and broom')

# Sheep graze the strips between tables, where a mower cannot reach.
# Keep a clear path along both banks and through the service gates.
surface('Fleece','efe5ce',.91,texture=('c8b890',(9.,9.,9.),.007))
surface('Charcoal wool','383336',.82)
flock = Frame('Grazing flock',z=origin.z,turn=-degrees(turn))


def sheep(x,y,heading,size=1.,raised=False):
    f=flock.child(x,y,ground_level(x,y),heading)
    f.x,f.d,f.z = f.x*size,f.d*size,f.z*size
    f.lump(0,0,.321,.311,.151,.177,'Fleece',n=8,bands=4)
    f.lump(-.282,0,.316,.071,.061,.083,'Fleece',n=5)
    for side in (-1,1):
        for pair in (-1,1):
            x0,d0=pair*.173,side*.078
            step=x0+.048*pair*side
            f.tube((x0,d0,.287),(step,d0,-.052),.041,'Charcoal wool',.023,n=5)
    h=.426 if raised else .182
    f.tube((.163,0,.324),(.334,0,h),.133,'Fleece',.073,n=6)
    f.lump(.36,0,h,.093,.082,.094,'Charcoal wool',n=7)
    f.lump(.404,0,h-.054,.073,.059,.067,'Charcoal wool',n=5)
    for side in (-1,1):
        f.lump(.337,side*.079,h+.033,.037,.06,.024,'Charcoal wool',n=5,bands=2)


for lamb in ((5.16,-19.66,-11.),(6.12,-19.44,193.,.71),(7.32,-17.94,166.,1.03,True),
             (10.19,-20.48,-21.),(11.54,-20.04,-7.),(24.32,-20.41,164.),
             (25.27,-20.74,142.,.76),(22.18,-35.4,176.,1.09),(20.77,-35.28,8.)):
    sheep(*lamb)
for y,offset,heading,size in ((-20.3,-1.1,211,1.05),(-21.,-2.7,89,.79),(-24.1,-3.4,30,1.2),
                              (-29.,-1.68,175,1.14),(-28.9,-.3,122,.74),(-30.2,-.8,0,1.2),
                              (-40.,2.87,36,1.17),(-41.,2.74,-9,.81),(-51.,-.2,-46,1.16),
                              (-58.,-1.18,187,1.13),(-59.,-2.71,154,.71),(-62.,2.67,-25,1.1)):
    sheep(meadow(y)[0]+offset,y,heading,1.13*size,heading in (30,175,187))
finish()

# Thin steel lattice and sagging conductors against the sky.
group('12  •  Grid link')
truss = Batch(['Galvanized','Basalt'])


def beam(p,q,w,m=0):
    edge = (q-p).cross(depth).normalized()*w
    truss.face([p-edge,p+edge,q+edge,q-edge],m)


def arms(h):
    """Where the conductors hang on a pylon of this height, from its foot."""
    side = across*.94-depth*.342
    for i in range(3):
        for sign in (-1,1):
            yield side*sign*h*(.19 if i==1 else .14)+up*h*(.771-.119*i)
    yield up*h*1.064


def pylon(x,d,z,h,least=0.):
    ground = xyz(x,d,z)
    side = across*.94-depth*.342
    cross = depth*.94+across*.342
    def rung(t,s,k):
        r = .021+.093*(1-t)**2
        return ground + (up*t+side*r*s+cross*r*.68*k)*h
    for i in range(8):
        for sign in (-1,1):
            for k in (-1,1):
                p=rung(i/8,sign,k)
                beam(p,rung((i+1)/8,sign,k),max(least,h*.0032))
                beam(p,rung((i+1)/8,-sign,k),max(least*.5,h*.0013))
                beam(p,rung((i+1)/8,sign,-k),max(least*.5,h*.0014))
                beam(p,rung(i/8,-sign,k),max(least*.5,h*.0013))
    for i in range(3):
        p = ground+up*h*(.81-.119*i)
        for sign in (-1,1):
            end = p+side*sign*h*(.19 if i==1 else .14)
            beam(p,end,max(least,.0037*h))
            beam(p+up*.075*h,end,max(least*.7,.0027*h))
            beam(end,end-up*.039*h,max(least,.007*h),1)
    beam(ground+up*h*.942,ground+up*h*1.064,max(least,.004*h))
    for hook in arms(h):
        yield ground+hook


# The line runs from the substation across the plain and shrinks towards the pass. The first
# pylon stands behind the farm, the others are painted. Conductors change over where the sky begins.
sky_card = 1.075*lens.pivot
far_truss = Batch([bd._fade(surface('Torre '+tone,tone,.5),mist,low_sky) for tone in ('57636f','3f454d')])
near_truss = truss
previous = None
for k in range(-1,17):
    t = 1/(.339+.2*k)
    x, d, z, m = spot(vanish-3.62*t,t)
    distant = t < 2.12
    if k < 0:
        stations = [xyz(x,d,z)+q for q in arms(40*m)]
    else:
        truss = far_truss if distant else near_truss
        stations = list(pylon(x,d,z,40*m,.012/lens.scale(d,z) if distant else 0.))
    if previous:
        for p,q in zip(previous,stations):
            def wire(f):
                return p.lerp(q,f)-up*(q-p).length*.1*f*(1-f)
            for i in range(20):
                a, b = wire(i/20), wire((i+1)/20)
                mid = (a+b)/2
                deep = (mid.dot(depth)-lens.d)*lens.c-(mid.z-lens.z)*lens.s
                truss = far_truss if deep > sky_card else near_truss
                beam(a,b,.0055 if deep < sky_card else .0062/lens.scale(mid.dot(depth),mid.z))
    previous = stations
near_truss.flush('Powerlines')
far_truss.flush('Valley • Powerlines')
