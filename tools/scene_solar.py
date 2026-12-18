"""Solar polder. Executed in the landscapes.py namespace."""

from math import degrees, radians
from random import Random
from country_homes import Frame, finish
from hillside import aim_camera, color, key, moments, palettes, pitch

# Look down on a level polder. The higher, distant eye separates the panel
# rows and lets both cameras show the arrays around the storage yard.
portrait = 'wide' not in args
distance, elevation, centre_x = (417.,25.5,1.8) if portrait else (372.,26.,7.16)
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
surface('Mint', '4cd6ac', .35, .24)
surface('Signal', '82ffd4', glow=1.45)
surface('Hardware', '5a6c74', .41, .38)
surface('Fin', 'a4afb0', .33, .27)
surface('Lid', 'dfdfd6', .47, .115, ('c2c6c6', (3,3,7), .003))
surface('Service lane', 'ada495', .65, texture=('837d77', (5,7,2), .009))
surface('Inverter', '597578', .36, .23, ('465860', (3,3,7), .012))
surface('Enclosure', 'faf6e8', .32, .079)
surface('Warning', 'edb24d')
surface('Drain', '899bab', .12, .58, ('345f70', (1,4,1), .007))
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

# Keep the low willow silhouettes in the studio's backdrop layer. Light
# changes gently across the woods instead of tracing mountain relief.
# Carry the woods with the sky rig so the last row of crops always sits
# in front of the trees when we step back to include the switchyard.
rise = 2.31-centre_z
far_edge = focus*(31*sin(angle)+rise*cos(angle))/(distance+31*cos(angle)-rise*sin(angle))
tree_line = far_edge+3.76*cos(pitch)+.48
# An elevated view looks past the last field. Continue the woods below
# the horizon and out to both sides, keeping the original planting seed.
wood_base = -12
outer_woods = Random(735)
sky_transform = sc.objects['Sky'].parent.matrix_world
for layer in range(3):
    canopies = Batch([atmosphere('Range • willow woods %s'%layer,
                                 [(0,3+layer),(1,4+layer)],1.07)])
    d = 62-layer*7
    def line(t):
        return (tree_line - layer*.092 + .043*sin(1.7*t+layer)
                + .058*sin(3.7*t+8*layer) + .025*cos(7.6*t))
    def skyline(x,z):
        return sky_transform @ back(x,z,d)
    for i in range(-600,1800):
        x = -24+i*.04
        canopies.face([skyline(x,wood_base),skyline(x+.04,wood_base),
                       skyline(x+.04,line(x+.04)),skyline(x,line(x))],0)
        if sin(.84*x+2*layer) > -.3:
            z = line(x)
            h = rand(.04,.12) if 0<=i<1200 else outer_woods.uniform(.04,.12)
            canopies.face([skyline(x-.051,z-.08),skyline(x+.044,z-.04),
                           skyline(x+.022,z+h*.86),skyline(x-.008,z+h),
                           skyline(x-.035,z+h*.71)],0)
    woods = canopies.flush('Low woods')
    woods.visible_shadow = woods.visible_diffuse = woods.visible_glossy = False
    light = woods.data.attributes.new('Hillside light','FLOAT','POINT')
    light.data.foreach_set('value', [1 + .042*sin(v.co.dot(across)*2.67 + layer)
                                     for v in woods.data.vertices])


# Pasture and grain share parcel edges beneath the shelterbelts.
borders = (18, 20.6, 22.83, 24.67, 26.57, 28.18, 29.61, 31)
crops = [('d4ae5e','97713b'), ('97a657','566c33'), ('c8b165','897f3c'),
         ('8b9651','556337'), ('bc8c62','916742')]
field = Batch([veiled(surface('Polder • crop '+light, light,
                              texture=(dark, (.71,.94,1), .004))) for light,dark in crops])
for k, (near,far) in enumerate(zip(borders, borders[1:])):
    shift = .73*(near-18)
    x = -52
    slope = .73*(far-near)
    if not portrait:
        field.face([plain(x+shift-19,near,-.05),plain(x+shift,near,-.05),
                    plain(x+shift+slope,far,-.05),plain(x+shift+slope-19,far,-.05)],k%len(crops))
    while x < 47:
        length = rand(4.7,10.12)
        field.face([plain(x+shift,near,-.05),plain(x+shift+length,near,-.05),
                    plain(x+shift+length+slope,far,-.05),plain(x+shift+slope,far,-.05)],
                   rng.randrange(len(crops)))
        x += length
    if not portrait:
        field.face([plain(x+shift,near,-.05),plain(x+shift+19,near,-.05),
                    plain(x+shift+slope+19,far,-.05),plain(x+shift+slope,far,-.05)],(k+2)%len(crops))
field.flush('Crop rotation')


clumps = Batch([veiled(surface('Polder • canopy '+tone,tone))
                for tone in ('47563c','576134','77793b','90914b','53503a')])


def shelterbelt(x, d, size, count, spacing, height):
    # Small overlapping branch sprays break up the outline of each crown.
    for i in range(count):
        base = plain(x+i*spacing+rand(-.055,.055), d+rand(-.14,.14), -.052)
        h = size*height*rand(.67,1.18)
        w = size*rand(.12,.191)
        trunk = across*.014*size
        lean = across*rand(-.072,.072)*size
        clumps.face([base-trunk,base+trunk,base+up*h*.85+lean],4)
        alpha = rng.randrange(2)
        for j in range(7):
            t = j/6
            spine = base + up*h*(.1+t*.8) + lean*t
            spread = w*(.72+sin(pi*t)*.41-.47*t)
            for q in range(7):
                a = q*2*pi/7+j*.7
                radial = (across*cos(a)+depth*sin(a))*rand(.66,1.1)*spread
                side = (depth*cos(a)-across*sin(a))*spread*.49
                tip = spine + radial + up*h*rand(.05,.14)
                idx = alpha + (1 if t > .6 else 0) + (1 if q%3 == 1 else 0)
                clumps.face([spine-up*h*.079,tip-side,tip+up*h*.067,tip+side],idx)


for hedge in [(-35,24.3,.84,15,.23,1),(-29,21.3,.84,22,.21,.91),
              (-23,19.2,.96,14,.21,1.12),(-17,22.2,.59,17,.19,1), (-13,21.4,.45,14,.121,.64),
              (-7.8,19.35,1.12,7,.344,1.21), (-6.2,19.15,.72,15,.21,.56),
              (-3.8,22,.43,16,.106,1), (-.9,21.7,.65,14,.168,.85),
              (1.6,19,.84,7,.29,.74), (3.2,18.9,.42,12,.152,.74),
              (7.34,21,.85,11,.216,1.11), (9.88,21.3,.6,11,.126,.68),
              (14.54,19.1,1.08,12,.27,1.09), (20.91,22.6,.74,21,.21,1.11),
              (25.47,20.12,.67,24,.19,1.06),(32.31,23.1,1.18,13,.26,1.04)]:
    shelterbelt(*hedge)
# The last crops give way to an irregular riverbank. Scatter the same
# branch sprays as the windbreaks in front of the edge of the plain.
orchard = Random(571)
field_state = rng.getstate()


def willow(x, d, radius, height):
    size = 5.4*radius
    shelterbelt(x, d, size, 1, 0, height/size)


x = -41
while x < (42 if portrait else 59):
    radius = orchard.uniform(.16, .52)
    crest = .61 + .24*sin(.59*x) + .19*sin(1.33*x)
    willow(x, 30.33 + .37*sin(.77*x), radius, (crest+radius)*orchard.uniform(.82, 1.36))
    if orchard.random() < .37:
        willow(x+.19, 29.52, .24, orchard.uniform(.28,.61))
    x += radius*orchard.uniform(.56, 1.14)

# The angled lines follow the parcels. Leave gaps for the access lanes.
for start, d, count in [(-27, 27, 17), (-20, 23.5, 8), (-11, 24, 12),
                        (-8, 26.8, 13), (-3, 27.9, 11), (1.25, 23, 8),
                        (6.4, 24, 10), (16, 22.8, 11), (22, 26.6, 12)]:
    for i in range(count):
        y = .31*i
        willow(start + .73*y + orchard.uniform(-.17,.17), d+y,
               orchard.uniform(.13,.32), orchard.uniform(.39,1.12))
if not portrait:
    for x,d,count in ((34.6,19.6,23),(37.7,23.6,9),(44.6,26.5,12),(48.1,21.2,20),
                      (-42.1,27.1,13),(-39.4,19.6,21),(-48.1,30.1,32)):
        shelterbelt(x,d,1.04,count,.254,1.07)
clumps.flush('Lowland windbreak')['breeze'] = .14
rng.setstate(field_state)

# Gravel lanes follow the rectangular parcels to the barns.
lanes = Batch([veiled(surface('Farm track','ab966f',texture=('64583b',(.8,1,1),.01)))])


def lane(x, d, u, v, half_width):
    edge = (depth*(u-x) - across*(v-d)).normalized() * half_width
    p, q = plain(x,d,-.042), plain(u,v,-.042)
    lanes.face([p-edge, q-edge, q+edge, p+edge], 0)


lane(-50,22.78,61,22.78,.106)
for x, d in [(-30,24.44), (-15.57,25.3), (-5.3,23.49), (4.63,27.41), (11.6,24.42), (28.,25.4)]:
    lane(x-.73*(d-22.78),22.78,x,d,.077)
if not portrait:
    lane(39.6,22.78,41.36,25.19,.08)
lanes.flush('Farm lanes')

# Barn gables and their lit windows break the horizontal bands at night.
stead = Batch([veiled(surface('Farm limewash','c8b39a')),
               veiled(surface('Farm tile','7c5241')), 'Amber',
               veiled(surface('Farm doors','4b594d')),
               veiled(surface('Farm brick','a4583c')), veiled(surface('Farm slate','4d5061'))])


def barn(x,d,w,wall=0,roof=1):
    p = plain(x,d,-.05)
    angle = .284*sin(x+d)
    u = (across*cos(angle)+depth*sin(angle))*w
    v = (depth*cos(angle)-across*sin(angle))*(w*.51)
    h = up*(w*.247)
    e = h*1.61
    stead.face([p,p+u,p+u+h,p+h],wall)
    stead.face([p+v+u,p+v,p+v+h,p+v+u+h],wall)
    stead.face([p+u,p+u+v,p+u+v+h,p+u+.5*v+e,p+u+h],wall)
    stead.face([p+v,p,p+h,p+.5*v+e,p+v+h],wall)
    stead.face([p+h,p+u+h,p+u+.5*v+e,p+.5*v+e],roof)
    stead.face([p+.5*v+e,p+u+.5*v+e,p+u+v+h,p+v+h],roof)
    q = p + .41*u - .008*v
    stead.face([q,q+.223*u,q+.223*u+.87*h,q+.87*h],3)
    for t in (.09,.23,.731,.871):
        q = p + t*u + .35*h - .03*v
        stead.face([q,q+.064*u,q+.064*u+.28*h,q+.28*h],2 if t<.5 else 3)


for farm in [(-31.7,24.1,2.17),(-29.3,24.53,2.04),
             (-18.44,25.83,1.69,4,5),(-16.57,25.12,2.89),(-13.51,26.61,1.6,0,5),
             (-6.27,23.41,2.18),(-4.11,25.03,1.56,4,5),(3.61,27.31,2.12,4,5),
             (10.19,24.17,2.96,4,1),(13.48,24.72,1.47,0,5),(26.8,25.21,2.84),(29.91,24.63,1.94,4,5)]:
    barn(*farm)
if not portrait:
    barn(40.37,25.11,2.83,4)
    barn(43.46,24.17,1.73,0,5)
stead.flush('Far farmsteads')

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
    block(x,y,.452,.885,2.05,.427,'Enclosure',.073)
    block(x,y+.392,.847,.873,1.267,.574,'Enclosure',.058)
    block(x,y-.508,.853,.849,.641,.411,'Blue glass',.067)
    block(x,y-.482,1.06,.864,.622,.111,'Lid',.044)
    rib(x,y-.995,.391,.886,.106,.12,'Slate')
    rib(x,y-1.032,.539,.421,.02,.106,'Hardware')
    rib(x,y+.384,1.124,.558,1.23,.03,'Enclosure')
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

# The gate road continues over a box culvert into the lower fields.
# A single maintenance aisle breaks the rows, leaving both banks readable.
rows = 38 if portrait else 31
for j in range(rows):
    y = -19.4 - j*2.96
    for side in (-1,1):
        for k in range(10):
            # Leave a grass headland for grazing and maintenance vehicles
            # to turn beside the culvert, clear of the inverter cabinet.
            if side == -1 and j == k == 0:
                continue
            x = track + side*(5.79+k*9.55)
            table(x-4.565,x+4.565,y)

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
    # Rack-side junction cabinets, accessible from the gravel lane.
    for y in (-21,-32.84,-44.68):
        x = track + s*.998
        block(x,y,.081,.347,.67,.284,'Concrete')
        block(x,y,.456,.268,.571,.469,'Lid',.009)
        block(x,y,.698,.306,.619,.039,'Slate',.006)
        block(x-s*.137,y,.526,.012,.461,.031,'Mint')
        block(x-s*.137,y-.172,.427,.013,.068,.079,'Warning')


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
finish()

# Thin steel lattice and sagging conductors against the sky.
group('12  •  Grid link')
truss = Batch(['Galvanized','Basalt'])


def beam(p,q,w,m=0):
    edge = (q-p).cross(depth).normalized()*w
    truss.face([p-edge,p+edge,q+edge,q-edge],m)


def pylon(x,d,h):
    ground = plain(x,d,-.05)
    side = across*.94-depth*.342
    cross = depth*.94+across*.342
    def rung(t,s,k):
        r = .021+.093*(1-t)**2
        return ground + (up*t+side*r*s+cross*r*.68*k)*h
    for i in range(8):
        for sign in (-1,1):
            for k in (-1,1):
                p=rung(i/8,sign,k)
                beam(p,rung((i+1)/8,sign,k),h*.0032)
                beam(p,rung((i+1)/8,-sign,k),h*.0013)
                beam(p,rung((i+1)/8,sign,-k),h*.0014)
                beam(p,rung(i/8,-sign,k),h*.0013)
    for i in range(3):
        p = ground+up*h*(.81-.119*i)
        for sign in (-1,1):
            end = p+side*sign*h*(.19 if i==1 else .14)
            beam(p,end,.0037*h)
            beam(p+up*.075*h,end,.0027*h)
            beam(end,end-up*.039*h,.007*h,1)
            yield end-up*.039*h
    beam(ground+up*h*.942,ground+up*h*1.064,.004*h)
    yield ground+up*h*1.064


previous = None
for x,d in [(-57,26),(-41,26),(-24.7,25),(-8.62,22),(6.02,21),(20,24),(35,26),(50,26),(65,25)]:
    stations = list(pylon(x,d,6.21))
    if previous:
        for p,q in zip(previous,stations):
            def wire(t):
                return p.lerp(q,t)-up*(q-p).length*.18*t*(1-t)
            for k in range(18):
                beam(wire(k/18),wire((k+1)/18),.0055)
    previous = stations
truss.flush('Powerlines')
