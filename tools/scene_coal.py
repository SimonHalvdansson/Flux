"""Brick riverside powerhouse in late autumn. Loaded by landscapes.py."""

from math import radians
from random import Random
from country_homes import Frame, finish
from hillside import aim_camera, color, key, moments, foliage

# Fit the chimney and quay between the price and the chart.
wide = 'wide' in args
distance, target = (196.,4.04) if wide else (220.,4.11)
elevation = 12.9
tilt = radians(elevation)
aim_camera(xyz(0,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+90)
# The hills of the mining valley at the end of this script take the place of the plain ridges.
for layer in range(5):
    bpy.data.objects.remove(sc.objects[f'Valley {layer}'])

group('09  •  Navigation and quay')
# This reach is sheltered by the quay. Dampen the inlet's small waves so
# the warm window streaks remain legible between the cold reflected hills.
water(-2.05, near=-105, far=4, setback=distance-focus+6)
canal = bpy.data.objects['Inlet']
canal.scale.z = .38
canal.location.z = -2.05*(1-canal.scale.z)
ripples = material('Fjord').node_tree.nodes
ripples['Bump'].inputs['Distance'].default_value = .022
ripples['Principled BSDF'].inputs['Roughness'].default_value = .047
surface('Soot', '4d4745', .52, .13, ('10101b', (16, 14, 15), .081))
surface('Quay blocks', '947e6d', texture=('453c37', (3, 5, 8), .09))
surface('Iron sash', '342b27', .36, .52)
surface('Stack marker', 'fc3c1f', glow=1.55)
surface('Weathered zinc', '78868a', .49,.37, ('49525c', (6,5,.74),.021))
surface('Flue iron', '60525a', .39, .48, ('332e2c', (5, 6, 3), .012))
surface('Furnace glow', 'f9ac57', glow=.88)
surface('Mill panel', 'f4c481', .61, texture=('ad6430', (3, 3, 1), .018), glow=.21)
surface('Wheat', '878d43', texture=('343e1c', (.52, .52, .88), .088))
surface('Towpath', 'b99a79', texture=('826549', (4, 4, 7), .046))
surface('Oak paling', 'b68452', texture=('754a31', (8, 13, .4), .021))
brick, sash, light = 'Red brick', 'Iron sash', 'Furnace glow'

# In local wall space either X or Y runs along a facade. Use the same vertical
# pitch on both sides of each corner and on the cylindrical brick chimney.
def masonry(name, dark, warm, joint, course):
    m = surface(name, warm, .72)
    nt = m.node_tree
    bs = nt.nodes.get('Principled BSDF')
    tex = nt.nodes.new('ShaderNodeTexCoord')
    axes = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tex.outputs['Object'], axes.inputs[0])
    u = nt.nodes.new('ShaderNodeMath')
    u.operation = 'ADD' if name == brick else 'ARCTAN2'
    for i in (0, 1):
        nt.links.new(axes.outputs[i], u.inputs[i])
    uv = nt.nodes.new('ShaderNodeCombineXYZ')
    if name != brick:
        # Convert the angle around the axis to distance along a typical course.
        along = nt.nodes.new('ShaderNodeMath')
        along.operation = 'MULTIPLY'
        along.inputs[1].default_value = .58
        nt.links.new(u.outputs[0], along.inputs[0])
        u = along
    nt.links.new(u.outputs[0], uv.inputs[0])
    nt.links.new(axes.outputs[2], uv.inputs[1])
    pattern = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(uv.outputs[0], pattern.inputs[0])
    for k, value in [('Color1', color(dark)), ('Color2', color(warm)), ('Mortar', color(joint)),
                     ('Scale', 1), ('Mortar Size', .007), ('Mortar Smooth', .6),
                     ('Brick Width', course*2.56), ('Row Height', course)]:
        pattern.inputs[k].default_value = value
    relief = nt.nodes.new('ShaderNodeBump')
    relief.invert = True
    relief.inputs['Strength'].default_value = .32
    relief.inputs['Distance'].default_value = .014
    nt.links.new(pattern.outputs[1], relief.inputs['Height'])
    nt.links.new(pattern.outputs[0], bs.inputs['Base Color'])
    nt.links.new(relief.outputs[0], bs.inputs['Normal'])

masonry(brick, '843829', 'bc5e3d', 'a9755e', .116)
masonry('Kiln', '753324', 'b2563a', '93604b', .108)
masonry('Limewash', 'c1af97', 'fff6e6', 'dfd0bd', .108)
slab(0, 7.5, -1.4, 64, 24, 2.68, 'Quay blocks')
slab(0, -4.55, -.02, 64, .81, .18, 'Concrete')
group('10  •  Masonry joints')
# The lowest course is stained by the waterline. Narrow offset joints sit
# behind the coping and keep the masonry from reading as a tiled pattern.
stonework = [surface('Riverstone %d'%i, tone, .68, .04, (shadow, (3, 4, 7), .056))
             for i, (tone, shadow) in enumerate([('ab957c','6c675d'), ('9c8574','53493d'),
                         ('93816d','534f45'), ('91897d','605952'), ('635f4b','383e34')])]
for j in range(5):
    x = -30+rand(-.5,.1)
    while x < 30:
        length = rand(.63, 1.19)
        tone = choose(stonework[:4]) if j < 4 else stonework[4]
        slab(x+length/2, -4.57+rand(-.026,.026), -.316-.394*j, length-.009,
             .576, .386, tone, .023)
        x += length
group('09  •  Railings')
for i in range(-10, 10):
    x = 2.94*i+.46
    slab(x, -4.5, .34, .27, .38, .63, 'Quay blocks')
    slab(x, -4.5, .67, .37, .45, .074, 'Concrete')
    for z in (.28, .57):
        slab(x+1.47, -4.46, z, 2.72, .057, .046, sash, 0)
    if -9 < x < 10:
        lamp('Quay', xyz(x, -4.89, .5), 4, .19)
        slab(x, -4.71, .52, .145, .05, .072, 'Strip')
for x in (-5.42, 6.35):
    slab(x, -4.885, -1, .34, .38, 2.42, 'Oak paling')
    for z in (.106,-.67,-1.74):
        slab(x, -4.88, z, .402, .437, .087, 'Flue iron')
    slab(x, -4.89, .216, .38, .41, .065, 'Patina')

# Tall, slightly tapering chimney with a banded crown, ladder and inspection gallery.
cx, cd = 3.37, 7.25
def stack(z, h, r, end, mat):
    rod(xyz(cx, cd, z), xyz(cx, cd, z+h), r, mat, end, 56)

stack(0, 9.26, .89, .49, 'Kiln')
for i, mat in enumerate(['Limewash', 'Kiln', 'Limewash', 'Kiln']):
    stack(9.26+i*.68, .68, .49-.018*i, .472-.018*i, mat)
stack(11.98, .18, .476, .476, 'Kiln')
stack(12.16, .18, .351, .351, 'Soot')
for z in (2.8, 5.6, 8.4, 9.23, 11.8, 12.13):
    r = max(.46, .9-.043*z)
    stack(z, .05, r, r, sash)
stack(11.58, .055, .65, .65, 'Blue steel')
for i in range(18):
    def rim(n, h):
        a = n*pi/9
        return xyz(cx+.62*cos(a), cd+.62*sin(a), 11.6+h)
    rod(rim(i, .27), rim(i+1, .27), .018, trim, n=6)
    rod(rim(i, 0), rim(i, .27), .013, trim, n=6)
pilot = rim(-4,.32)
ball(pilot,(.055,.055,.087),'Stack marker')
lamp('Stack marker',pilot+xyz(0,-.08,.08),1.1,.07,'ff4d2b')
for x in (.37, .50):
    rod(xyz(cx+x+.24, cd-.64, 5.9), xyz(cx+x, cd-.35, 11.6), .016, trim)
for i in range(30):
    t = i/30
    p = xyz(cx+.61-.24*t, cd-.64+.29*t, 5.9+5.7*t)
    rod(p, p+xyz(.13, 0, 0), .012, trim, n=6)
lamp('Chimney wash', xyz(cx+1.07, cd-1.86, 7.92), 95, 1.62, 'ffad66', xyz(cx, cd, 9.86))

# Offset the clerestory and front wall in plan, exposing the left gable.
angle = .24
def pos(x, d, z):
    return xyz(2.23+x*cos(angle)-d*sin(angle), .17+x*sin(angle)+d*cos(angle), z)

def block(x, d, z, w, depth, h, mat, bevel=.009):
    return box(pos(x, d, z), (w, depth, h), mat, bevel, angle-yaw)

def hall(w, depth, z, h, rise, mat):
    for side in (-1, 1):
        x = side*w/2
        mesh('Gable', [pos(x, d, k) for d,k in [(-depth/2, z+h), (depth/2, z+h), (0,z+h+rise)]],
             [(0, 1, 2)], mat)
        slope = atan2(rise, depth/2)
        roof = block(0, side*depth/4, z+h+rise/2+.05, w+.33, depth/2/cos(slope)+.28, .12, 'Slate')
        roof.rotation_euler.x = -side*slope
        for i in range(27):
            x = (i/26-.5)*w
            rod(pos(x, 0, z+h+rise+.13), pos(x, side*(depth/2+.1), z+h+.085), .017, trim, n=6)
        block(0, side*depth/2, z+h, w+.28, .27, .16, sash)

hall(9.9, 4.5, 0, 3.87, .9, brick)
hall(8.1, 2.3, 4.24, .9, .6, brick)
block(0, 0, 4.73, 8.1, 2.3, .94, brick)
block(0, 0, .22, 10.04, 4.68, .49, 'Concrete')
block(0, 2.05, 2.08, 9.68, .33, 3.6, 'Mill panel')
block(0, -2.065, 3.564, 9.84, .37, .612, brick)
block(0, -2.174, 3.71, 9.97, .38, .116, 'Clinker')
for sign in (-1, 1):
    block(sign*4.77, 0, 2.07, .34, 4.49, 3.6, brick)
    rod(pos(sign*4.91,-2.39,.23),pos(sign*4.91,-2.39,3.95),.067,'Flue iron')
    for z in (.7, 2.72, 3.72):
        rod(pos(sign*4.91,-2.39,z),pos(sign*4.91,-2.39,z+.056),.085,'Patina')

group('09  •  Arched windows')
for i in range(6):
    x = (i-2.5)*1.88
    block(x, -2.164, 2.04, .484, .565, 3.55, brick)
    block(x, -2.34, .43, .548, .396, .29, 'Travertine')
    block(x, -2.34, 3.58, .526, .314, .17, 'Clinker')
    if i == 5: break
    x += .94
    # Segmental voussoir arch over real window openings.
    block(x, -2.175, .61, 1.458, .51, .26, 'Travertine')
    for j in range(13):
        a = 1.06*(j/12-.5)
        q = block(x+1.337*sin(a), -2.198, 2.137+1.337*cos(a), .116, .495, .257,
                  choose([brick, 'Clinker']))
        q.rotation_euler.y = a
    for sign in (-1,1):
        block(x+sign*.662, -2.139, 2, .081, .185, 2.636, sash)
    mesh('Tall sash', [pos(x+a,-2.05,b) for a,b in
         [(-.682,.681),(.682,.681),(.682,3.3),(-.682,3.3)]], [(0,1,2,3)], glazing)
    for j in range(1,7):
        block(x, -2.098, .704+j*.38, 1.342, .072, .037, sash, 0)
    for dx in (-.317, 0, .317):
        block(x+dx, -2.098, 2, .049 if dx == 0 else .028, .067, 2.67, sash, 0)
    block(x, -2.379, .695, 1.404, .19, .087, 'Limestone')
    if i != 4:
        x = (i-1.5)*1.86
        block(x, -1.17, 4.826, 1.64, .088, .48, sash)
        block(x, -1.218, 4.826, 1.53, .04, .388, light if i%2 else 'Strip')
        for j in range(-2, 3):
            block(x+j*.25, -1.25, 4.826, .04, .04, .44, trim, 0)
for d in (-1.29, 0, 1.29):
    block(-4.98, d, 1.943, .11, .91, 2.48, sash)
    block(-5.04, d, 1.943, .04, .77, 2.36, light)
    for j in range(-2,3):
        block(-5.08, d, 1.943+j*.394, .052, .88, .04, sash, 0)
    block(-5.08, d, 1.943, .052, .043, 2.4, sash, 0)

# Recessed door, weather hood and a warm sconce on the small gable annex.
block(-5.6,-1.216,.729,1.35,2.126,1.575,brick)
block(-5.6,-1.216,1.564,1.54,2.38,.131,'Flue iron').rotation_euler.y = -.115
block(-5.58,-2.31,.542,.81,.092,1.172,sash)
block(-5.58,-2.373,.537,.69,.068,1.086,'Weathered zinc')
for sign in (-1,1):
    x = -5.58+.167*sign
    block(x,-2.42,.862,.232,.039,.272,light)
block(-5.58,-2.448,1.259,.36,.22,.071,sash)
block(-5.58,-2.471,1.204,.21,.14,.048,'Light')
lamp('Side entry',pos(-5.58,-2.72,1.22),11,.245,'ffad63',pos(-5.58,-2.3,.48))
lamp('Facade washer',pos(3.1,-3.72,.21),39,1.44,'ffb56f',pos(3,-2.7,2.38))
lamp('Facade washer',pos(-2.3,-3.55,.21),29,1.42,'ffb56f',pos(-1.82,-2.7,2.08))

# A few independently lit bays behind the glass, with copper feed pipes,
# cylindrical generators and an upper service gallery. Bake the small fittings.
group('10  •  Turbine hall interior')
block(4.59, 0, 2.16, .024, 3.917, 3.36, 'Mill panel')
for z in (1.78,2.16):
    block(0, .59, z, 9.54, .047, .042, sash, 0)
for i in range(14):
    block((i-6.5)*.709, .59, 1.95, .035, .046, .432, trim, 0)
for i, watt in enumerate([60,104,54,25,117]):
    x = (i-2)*1.88
    lamp('Service gantry',pos(x,.49,2.82),watt,.77,'ffbb71',pos(x+.47,2,1.72))
    block(x, -.47, 3.083, .73, .21, .052, 'Light' if i%2 == 0 else 'Strip')
    block(x, -.47, 3.17, .81, .244, .104, trim)
    for dx in (-.68,.62):
        h = 1.72+.21*sin(x+dx)
        rod(pos(x+dx,-.66,.45),pos(x+dx,-.66,h),.061,'Brass')
        rod(pos(x+dx,-.66,h),pos(x+dx,.51,h),.061,'Brass')
    if i in (1,2,4):
        block(x,-.75,.624,1.39,.862,.33,'Blue steel')
        for a,b,r,m in [(-.7,.66,.224,'Flue iron'),(-.58,.21,.41,'Patina'),
                        (-.6,-.53,.43,'Aluminium'),(.15,.23,.424,'Brass')]:
            rod(pos(x+a,-.71,1.069),pos(x+b,-.71,1.069),r,m,n=20)
    else:
        for dx in (-.297,.161):
            rod(pos(x+dx,-.873,.44),pos(x+dx,-.873,1.257+dx),.187,'Blue steel')
    lamp('Bench',pos(x,-1.28,2.184),watt*.22,.47,'ffc879')
    # Small enamel pendants silhouetted against the lit upper gallery.
    rod(pos(x,-1.08,3.61),pos(x,-1.08,2.836),.021,sash,n=6)
    rod(pos(x,-1.08,2.719),pos(x,-1.08,2.849),.155,sash,.04)
    rod(pos(x,-1.08,2.68),pos(x,-1.08,2.719),.084,'Light')


group('09  •  Boiler and truss')
# Blue zinc boiler house, exhaust elbows and delivery truss.
for x in (4.48,7.12):
    rod(xyz(x, 5.34, 6.7), xyz(x, 5.34, 7.94), .112, 'Aluminium')
    rod(xyz(x, 5.34, 7.94), xyz(x, 5.34, 8.05), .165, 'Slate')
slab(6.12, 5.3, 3.41, 4.75, 4.8, 6.95, 'Weathered zinc')
for i in range(25):
    slab(3.75+i*.197, 2.86, 3.45, .045, .084, 6.92, 'Blue steel', 0)
for sign in (-1, 1):
    panel = slab(6.12+1.19*sign, 5.3, 7.25, 2.69, 5.12, .154, 'Slate')
    panel.rotation_euler.y = sign*.278
    for j in range(14):
        d = 2.824+j*.38
        rod(xyz(6.12,d,7.678), xyz(6.12+sign*2.47,d,6.967),.021,trim,n=6)
    mesh('Boiler end', [xyz(6.12+x, 5.3+sign*2.4, z) for x,z in
                        [(-2.38,6.88), (2.38,6.88), (0,7.59)]], [(0,1,2)], 'Slate')
    x = 7.62+.344*sign
    slab(x, 2.78, 5.034, .42, .135, 2.99, sash)
    slab(x, 2.695, 5.034, .32, .06, 2.86, light if sign==1 else 'Strip')
    slab(x, 2.639, 5.034, .028, .052, 2.91, sash, 0)
    for j in range(-4, 5):
        slab(x, 2.644, 5.034+j*.3, .38, .053, .046, trim, 0)
    x = 6.15+.339*sign
    rod(xyz(x, 2.16, 3.3), xyz(x, 2.16, 5.704), .244, 'Aluminium', n=20)
    for h in (4.96,5.62):
        rod(xyz(x,2.16,h),xyz(x,2.16,h+.071),.265,'Flue iron',n=20)
    for i in range(9):
        def bend(k):
            a = k*pi/18
            return xyz(x, 2.67-.51*cos(a), 5.704+.51*sin(a))
        rod(bend(i), bend(i+1), .244, 'Aluminium', n=20)
    rod(bend(9), xyz(x, 2.97, 6.214), .244, 'Aluminium', n=20)
lamp('Plant room',xyz(7.35,1.2,6.12),27,.82,'ffc278',xyz(5.91,2.83,5.81))

# Short doghouse where the conveyor meets the boiler house.
slab(4.77, 2.48, 6.54, 1.52, 1.55, 1.32, 'Slate')
slab(4.77, 2.48, 7.24, 1.68, 1.71, .125, 'Blue steel')
for x in (4.44,5.1):
    slab(x, 1.64, 6.8, .44, .08, .3, light)
    slab(x, 1.58, 6.8, .032, .05, .33, sash)

def belt(i, front, h):
    return xyz(-7.85+i*.888, 2.33+front, 2.46+i*.265+h)

belt_case = slab(-1.19, 2.33, 4.86, 13.98, .82, .78, 'Concrete')
belt_case.rotation_euler.y = -atan2(.265, .888)
for i in (0, 4, 9):
    x = -7.85+i*.888
    slab(x, 2.33, 1.05+i*.1325, .35, .73, 2.1+i*.265, 'Concrete')
    slab(x, 2.33, 2.06+i*.265, .58, 1.02, .19, 'Concrete')
    if i:
        lamp('Truss light',xyz(x,1.75,2.11+i*.265),6.5,.24)
        slab(x,1.798,2.06+i*.265,.19,.066,.061,'Strip')
for i in range(15):
    for f in (-.46,.46):
        for h in (0,.87):
            rod(belt(i,f,h), belt(i+1,f,h), .064, sash, n=6)
        h = .87*(i%2)
        rod(belt(i,f,h), belt(i+1,f,.87-h), .055, trim, n=6)
        rod(belt(i,f,0), belt(i,f,.87), .037, trim, n=6)

slab(-7.82, 2.29, 2.84, 1.57, 1.63, 1.41, 'Slate')
slab(-7.82, 2.29, 3.6, 1.85, 1.82, .175, 'Blue steel')
slab(-7.82, 2.25, 1.64, .85, .8, 1.08, sash)
for x in (-8.15, -7.51):
    slab(x, 1.444, 2.88, .402, .083, .57, 'Strip')
    slab(x, 1.374, 2.88, .037, .062, .61, sash, 0)
    slab(x, 1.374, 2.916, .419, .061, .047, sash, 0)
for x in (-8.48,-7.16):
    slab(x,1.52,1.05,.112,.12,2.26,'Flue iron')
    rod(xyz(x,1.52,2.17),xyz(-7.81,1.52,1.72),.052,'Flue iron')
for j in range(9):
    slab(-8.57+j*.19,1.45,2.42,.046,.081,.46,'Blue steel')
slab(-7.82,1.395,2.149,1.69,.17,.136,sash)
slab(-7.82,1.31,2.069,.31,.17,.043,'Strip')
lamp('Stockyard',xyz(-7.97,.72,2.03),16,.688,'ffbc71',xyz(-7.32,-.86,.39)).visible_glossy = False

def coal(i, j):
    x, d = -12+i*.089, -3+j*.084
    z = 2.09-.639*sqrt((x+7.54)**2+(d-1.95)**2)+rand(-.054,.098)
    z += .11*sin(1.38*x+.73*d)+.054*cos(2.75*x-1.96*d)
    return xyz(x, d, max(-.07,z))
grid_mesh('Coal stockpile', 100, 100, coal, 'Soot')

# One translucent, undulating shell. Keep its axis in object space so both
# the view-dependent feathering and distance fade follow the exhaust on orbit.
group('10  •  Flue')
vapour = surface('Vapour coal', '6d6866', .92)
nt = vapour.node_tree
tex = nt.nodes.new('ShaderNodeTexCoord')
axes = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tex.outputs['Generated'], axes.inputs[0])
wind = nt.nodes.new('ShaderNodeMapRange')
wind.inputs[1].default_value = .08
wind.inputs[2].default_value = .97
wind.inputs[3].default_value = 0
wind.inputs[4].default_value = .72
nt.links.new(axes.outputs['X'], wind.inputs[0])
noise = nt.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 3.6
noise.inputs['Detail'].default_value = 3.1
nt.links.new(tex.outputs['Object'], noise.inputs[0])
wisp = nt.nodes.new('ShaderNodeMath')
wisp.operation = 'MULTIPLY'
nt.links.new(noise.outputs[0], wisp.inputs[0])
nt.links.new(wind.outputs[0], wisp.inputs[1])
plume_edge = nt.nodes.new('ShaderNodeMapRange')
plume_edge.inputs[2].default_value = .79
plume_edge.inputs[4].default_value = 0
nt.links.new(nt.nodes.new('ShaderNodeLayerWeight').outputs['Facing'], plume_edge.inputs[0])
nt.links.new(wisp.outputs[0], plume_edge.inputs[3])
nt.links.new(plume_edge.outputs[0], nt.nodes['Principled BSDF'].inputs['Alpha'])

def exhaust(i,j):
    a, t = 2*pi*i/18, j/102
    bend = atan2(9.52*t**.67, 1.355)
    radius = (.125+.74*t**.87)*(1+.18*sin(47*t-2*a)+.21*cos(54*t+3*a))
    x = -8.85*t**1.39
    z = 2.15*t**.72 + .098*sin(38*t)*t**.39+.051*sin(19*t)
    return x+radius*cos(a)*cos(bend),radius*sin(a)+.14*t*cos(16*t),z+radius*cos(a)*sin(bend)

cloud = grid_mesh('Wind • Coal plume',18,102,exhaust,vapour)
cloud.location = xyz(cx,cd,12.321)
cloud.rotation_euler.z = -yaw
cloud.visible_shadow = False

# Copper trees mingle with the evergreens on the far bank.
group('11  •  Copper woods')
leaves.palette = [foliage('Leaf '+tone,tone) for tone in
                  ('c17a22','99482a','ca6227','e49321','faad33')]
slab(0, 16, 0, 64, 9, .32, 'Wheat')
# The boulders lie low here, and copses of pines at the sides leave the view into the valley open.
state = rng.getstate()
rng.seed(88)
for i in range(74):
    x, d = -31+62*(i+rand(0,1))/74, rand(11,17.6)
    rock(xyz(x,d,-.1), (rand(1.5,2.5),rand(1.4,2.2),rand(.62,1.32)+(.5 if abs(x) > 17 else 0)))
# Smaller stones lie along the edge of the grass.
for i in range(46):
    x = -31+62*(i+rand(0,1))/46
    rock(xyz(x,rand(11.1,11.8),-.12), (rand(.8,1.5),rand(.7,1.1),rand(.5,.95)))
for x,d,h in [(-29.6,14,4.9),(-27.1,16.2,4),(-23.6,13.2,5.2),(-21.9,15.9,4.1),(-18.9,13.6,4.5),(-17.3,16,3.5),
              (16.9,15.8,3.3),(18.4,13.4,4.6),(22.7,15.6,4.2),(24.2,13.1,5.1),(28.3,14.6,4.7),(30.2,16.3,3.9)]:
    pine(xyz(x,d,.06),h,1.43)
rng.setstate(state)
# As many draws as the wood that stood here, which leaves the trees and stones round the station as they were.
rng.getrandbits(32*2362276)
for x,d,h in [(-13,3,6),(-10.6,6,7),(-8.8,8,5.1),(-6,9,4.8),(-3.6,10,5.4),
              (-1,11,4.5),(9.8,6,6.74),(12,7,6.3),(16,-.3,7.2),
              (-11.7,-1,5.2),(11.5,1,4.9),(9.2,-2,3.5)]:
    birch(xyz(x,d,0),h,1.38)
for x,d,h in [(-14.4,-.5,7.4),(-10.6,.8,8.18),(11,-1,8.9),(14,4,5.44)]:
    pine(xyz(x,d,-.1), h, 1.4)
for sign in (-1,1):
    for offset in (18.6,21.3,24.7,28.1):
        birch(xyz(sign*offset, 2, 0), 5.6 + cos(offset), 1.36)
        pine(xyz(sign*(offset+.7), 6, -.12), 6.7, 1.45)
    for i in range(65):
        x, d = sign*rand(9,29), rand(-10,-4.2)
        r = rand(.36,1.58)
        p = xyz(x,d,-2.14+.205*(d+10))
        stone = rock(p,(r,1.9*r,r))
        if i%3 == 0:
            stone.data.materials[0] = material('Lichen')
        if i%3==0: planting(p+up*r,.66,4)
for i in range(151):
    x = choose([-1,1])*rand(9.1,29)
    d = rand(-3.9,3)
    rock(xyz(x,d,.04),(.71,1.22,rand(.34,1.1)))
    planting(xyz(x,d,.47),.65,2)

def lighter_train():
    """A small river pusher, coupled short to a loaded lighter on the bend."""
    hull, deck, rail = 'Barge pitch', 'Hatch boards', 'Bollard'
    red, white, green = 'Hull red', 'Boat enamel', 'River green'
    surface(hull,'223342',.41,.21,('101923',(2.,5.,8.),.008))
    surface(deck,'b79b72',.73,texture=('6d5142',(2.,15.,10.),.006))
    surface(rail,'1c1c20',.44,.17)
    surface(red,'bd3820',.43,.11,('611d13',(2.,5.,6.),.011))
    surface(white,'fff0c9',.33,.06)
    surface(green,'1c655c',.36,.21)
    surface('Manila rope','c59451',.81)
    surface('Cut foam','c6d9d5',.52)
    surface('Washed coal','343438',.39,.12,('15141a',(9.,13.,11.),.029))
    surface('Signal green','47ff9c',.37,glow=2.1)
    glass = surface('Wheelhouse glass','416875',.18,.31)
    shader = glass.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffb058')
    for frame, phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',
            dict(day=.012,dawn=.24,evening=.235,dusk=1.42,night=1.86)[phase],frame)
    boat = Frame('Navigation • lighter',.524,-15.53,-2.05,-19.)
    tug = boat.child(-4.55,0,0,name='Navigation • tug')
    load = boat.child(2.72)
    details = Random(1843)

    def hull_at(f, end, beam, top, colour):
        # Hard chines, a rising bow and a dark rubbing strake just under the gunwale.
        previous = None
        for h, k, length_, mat in ((-.34,.79,.86,None),(.19,.94,.93,red),(.25,.96,.943,white),
                                   (top-.13,1.,.989,colour),(top-.067,1.024,1.,rail),(top,.997,1.,colour)):
            sheer = [(-1,.61),(-.951,.894),(-.83,1.),(.52,1.),(.821,.94),(.971,.73),(1.,.51)]
            points = [(x*end*length_,s*y*beam*k,h+max(0.,x-.58)**2*.96)
                      for s in (-1,1) for x,y in sheer[::-s]]
            if previous:
                for i in range(len(points)):
                    f.face([previous[i-1],previous[i],points[i],points[i-1]],mat)
            else:
                f.face(points[::-1],hull)
            previous = points
        for i in range(len(points)//2-1):
            f.face([points[i],points[i+1],points[-2-i],points[-1-i]],deck)
        for side in (-1,1):
            for offset in (-.784,.693):
                p = f.child(end*offset,beam*.764*side,top+.018)
                p.box(0,0,.053,.344,.182,.086,rail)
                for s in (-1,1):
                    p.tube((s*.094,0,.079),(s*.094,0,.231),.039,rail,n=6)
                    p.tube((s*.094,0,.227),(s*.094,0,.255),.067,rail,n=7)

    def tyre(f, x, y, h, r, mat):
        f.line([(x+r*cos(i*pi/8),y,h+r*sin(i*pi/8)) for i in range(17)],.229*r,mat,6)

    hull_at(load,4.419,1.208,.706,hull)
    hull_at(tug,2.783,1.073,.768,green)
    # The steel hatch coaming and ribs keep the dark cargo distinct from the gunwale.
    for s in (-1,1):
        load.box(0,s*.954,.912,6.691,.073,.45,'Weathered zinc')
        load.box(0,s*.949,1.157,6.784,.103,.086,red)
        load.box(s*3.33,0,.949,.122,1.837,.461,hull)
        for j in range(13):
            load.box((j-6)*.539,s*.996,.957,.063,.05,.363,hull)
        for x in (-2.26,.08,2.27):
            tyre(load,x,s*1.244,.473,.194,rail)
            load.tube((x,s*1.1,.73),(x,s*1.234,.607),.018,'Manila rope',n=5)
        for x in (-1.62,1.44):
            tyre(tug,x,s*1.115,.485,.24,rail)
            tug.tube((x,s*.947,.804),(x,s*1.122,.644),.023,'Manila rope',n=5)
        boat.tube((-2.03,s*.65,.887),(-1.295,s*.651,.77),.068,rail,n=7)
        boat.line([(-2.623,s*.82,.972),(-1.79,s*.872,.944),(-.742,s*.925,.901)],.024,'Manila rope',5)
        for z in (.608,.746):
            tug.box(2.71,s*.313,z,.183,.319,.253,rail)
    for i in range(4):
        x = (i-1.5)*1.526
        load.lump(x,0,1.,1.084,.91,details.uniform(.489,.74),'Soot',details,11,6)
        for j in range(34):
            u,v = details.uniform(-.71,.71),details.uniform(-.662,.662)
            z = 1.57-.339*(u*u+v*v)
            r = details.uniform(.073,.182)
            load.lump(x+u,v,z,r,r,r*1.18,details.choice(('Washed coal','Soot')),details,6,3)

    # The raised pilothouse sees over the load. A low stack leaves the station's silhouette clear.
    tug.box(.36,0,1.05,2.791,1.577,.562,white)
    tug.box(.36,0,1.329,2.863,1.649,.096,green)
    tug.box(.618,0,1.59,1.532,1.41,.46,white)
    tug.box(.618,0,1.794,1.617,1.473,.099,green)
    tug.box(.618,0,2.104,1.484,1.379,.592,'Wheelhouse glass')
    tug.box(.618,0,2.443,1.769,1.634,.098,white)
    tug.box(.618,0,2.512,1.832,1.68,.057,green)
    for s in (-1,1):
        for i in range(4):
            tug.box(-.11+i*.486,s*.701,2.095,.064,.064,.607,white if i in (0,3) else green)
            tug.tube((-.623+i*.615,s*.774,1.069),(-.623+i*.615,s*.825,1.069),.102,hull,n=9)
            tug.tube((.618+s*.755,i*.461-.692,1.77),(.618+s*.755,i*.461-.692,2.427),.032,white,n=6)
        tug.box(.67,s*.811,2.559,.175,.092,.104,'Stack marker' if s==1 else 'Signal green')
        tyre(tug,-.471,s*.838,1.197,.254,red)
        for x in (-1.91,-1.15,-.404,.32,1.067,1.803):
            tug.tube((x,s*.948,.742),(x,s*.948,1.27),.019,white,n=5)
        tug.tube((-1.95,s*.948,1.259),(1.816,s*.948,1.259),.026,white,n=5)
    for z,top,mat in ((.76,1.51,hull),(1.51,1.885,red),(1.885,1.97,white),(1.97,2.104,rail)):
        tug.tube((-1.556,0,z),(-1.556,0,top),.233,mat,n=12)
    tug.tube((.31,0,2.514),(.31,0,3.273),.037,white,.024)
    tug.tube((.31,-.397,2.907),(.31,.397,2.907),.025,white)
    tug.tube((.83,-.19,2.63),(1.171,-.19,2.63),.043,'Manila rope',.097,8)
    tug.tube((.91,-.19,2.52),(.91,-.19,2.628),.038,rail)
    tug.tube((-.029,-.449,2.51),(-.327,-.449,3.321),.015,rail,.008,5)
    tug.box(.819,0,2.362,1.281,1.47,.051,hull)
    tug.lump(.31,0,3.291,.053,.053,.082,'Strip')
    tug.light('Wheelhouse lamp',(-.128,-.868,1.836),12.,.188,'ffba6c')
    load.tube((3.91,0,.718),(3.91,0,1.492),.031,white)
    load.lump(3.91,0,1.519,.063,.063,.094,'Strip')
    load.light('Foredeck lamp',(3.856,0,1.464),6.,.126,'ffce96')
    load.tube((-3.861,0,.697),(-3.861,0,1.88),.033,green)
    load.tube((-3.861,0,1.86),(-3.47,0,1.86),.046,green)
    load.lump(-3.483,0,1.793,.063,.062,.071,'Strip')
    load.light('Hatch lamp',(-3.394,-.084,1.746),11.,.134,'ffb15d',(-1.832,-.661,1.235))

    # Fine broken lines in the wash, with the far ends disappearing into the little swells.
    for s in (-1,1):
        for begin, width, reach, spread in ((7.08,.633,9.2,.167),(-1.98,.742,6.412,.19),(-7.056,.268,6.791,.122)):
            for j in range(52):
                t = (j+details.uniform(0.,.29))/52
                if details.random()<t*.592:
                    continue
                x = begin-t*reach
                y = width+.515*(1.-exp(-17.*t))+t*reach*spread+.074*sin(39*t)
                k = details.uniform(.087,.171)*(1.-.85*t)
                z = .021+.004*cos(21.*t)
                boat.face([(x,s*(y-k),z),(x+.144,s*y,z),(x,s*(y+k),z),
                           (x-details.uniform(.131,.427),s*(y+.072),z-.008)][::s],'Cut foam')
    finish()


group('11  •  River traffic')
lighter_train()

# A shallow bend in the canal. The near bank wraps around the wider camera
# so that both compositions include the towpath and the water's reflection.
group('12  •  Towpath')
rng.seed(466)
bank_span = 34 if wide else 29
path_end = -27 if wide else -41


def edge(x):
    # Round the tip of the promontory before it reaches the far quay.
    bend=x if x<16 else 16+6*(1-exp(-(x-16)/6))
    return (-39 if wide else -51)+.97*bend+1.65*cos(x*.47)+.27*sin(x*2.4)
def path_x(d):
    t = d + (52 if wide else 77)
    # Keep curving around the inlet until the rails leave the moving frame.
    turn = max(0,d-path_end+17)
    return (11.72 if wide else 5.84)+t*.278-1.55*cos(.155*t+.08)+.038*turn*turn
def shore(x,d):
    t = edge(x)-d
    ripple = .23*sin(.45*x+.23*d)+.12*sin(.61*x-.13*d)+.045*sin(1.2*x+.4*d)
    verge = max(.04, min(1, .59*(abs(x-path_x(d))-1.86)))
    return -2.48+min(1,max(0,t*.147))*(1.63+verge*ripple)
def path(i,j):
    d = -119+(119+path_end)*j/294
    width = 4.82+.142*sin(3.64*d)+.076*sin(.81*d)
    x = path_x(d)+(i/14-.5)*width
    return xyz(x,d,shore(x,d)+.04-.024*abs(i-7)/7)
grid_mesh('Canal bank',bank_span*8,320,lambda i,j:
          xyz(i*.25-bank_span,j*.34-120,shore(i*.25-bank_span,j*.34-120)),'Wheat')
grid_mesh('Towpath',14,294,path,'Towpath')

# Split rails, dark end-grain feet and warm weathered wood.
for i in range(30 if wide else 25):
    d = path_end-i*3.13
    x = path_x(d)-2.64
    p = xyz(x,d,shore(x,d))
    top = p+up*rand(.9,1.04)+xyz(rand(-.049,.049),0,0)
    rod(p-up*.16,top,.151,'Oak paling',.127,7)
    rod(p-up*.05,p+up*.11,.16,'Flue iron',.153,7)
    if i:
        for h in (.34,.73):
            rod(prev.lerp(prev_top,h),p.lerp(top,h),.082,'Oak paling',.074,7)
    prev, prev_top = p, top

# Clusters of water-worn rocks, with quieter pockets between them.
for x, scale in [(-20,1.16),(-16,1.41),(-10,.76),(-6.22,1.64),(-3.4,1.12),(1.56,.72),
                 (6.27,1.4),(8.34,.89),(13,1.23),(16.8,1.1),(21.3,.96)]:
    d = edge(x)-3.37
    for j in range(6):
        a = j*2.4
        u, v = x+cos(a)*scale*1.44, d+sin(a)*scale*1.38
        s = scale*rand(.32,.94) if j else scale
        rock(xyz(u,v,shore(u,v)-.12*s),(.86*s,1.45*s,s*rand(.58,.96)))

# Broad sweeps of dry grass, moss and rushes at the waterline. Keep the short
# blade carpet in the ground pass and animate only the seed heads above it.
sward = Batch([foliage('Sedge '+h,h) for h in
               ('464e25','67712c','909138','c1af68','c58d42','80502b','75412c','b04b1c','ed9f46')])
spread = 26 if wide else 19
for i in range(38400):
    x = rand(-spread,spread)
    d = rand(-72 if wide else -113,edge(x)-1.37)
    if abs(x-path_x(d)) < rand(2.17,2.54): continue
    seed = xyz(x,d,shore(x,d)-.027)
    patch = .32*sin(.71*x+.23*d)+.28*sin(.38*x-.48*d)+.29*sin(.95*x-.17*d)
    patch += .16*cos(2.1*x-.57*d)+.087*sin(3.7*x+.71*d)
    h = (.207+.128*patch)*rand(.46,1.34)
    a = rand(0,2*pi)
    blade = xyz(h*(.57*cos(a)-.34),.55*h*sin(a),h)
    tone = choose((0,1,1,2)) if patch<0 else choose((1,2,2,3,4))
    sward.leaf(seed,seed+blade,rand(.022,.054),a,tone,.026)
for i in range(212):
    x = rand(-spread,spread)
    d = edge(x)-rand(2.5,5.57) if i%2 else rand(-72 if wide else -108,edge(x)-4.3)
    if i%2 and sin(1.15*x)+.65*sin(1.8*x+.33*d) > .47: continue
    if abs(x-path_x(d)) < 2.67: continue
    h = rand(.34,.91)
    for j in range(18):
        u,v = x+rand(-.46,.46),d+rand(-.79,.79)
        p = xyz(u,v,shore(u,v)-.027)
        peak = p+xyz(rand(-.44,.16),rand(-.43,.37),rand(.42,1.15))*h
        tone = choose((1,2,3,4,5))
        width = rand(.018,.038)
        a = rand(0,pi)
        sward.arch(p,p.lerp(peak,.56)+up*.128,peak,xyz(cos(a),sin(a),0)*width,tone)
        if j%5==1:
            tussock.leaf(peak,peak+xyz(-.055,0,.146),.029,.17,choose((3,4,5)),.012)

# A few sheltered heather clumps rooted between the stones and the rails.
for x,d in [(-6.6,-71),(-2.5,-66),(1.3,-76),(3,-84),(5.4,-65),(8.1,-55),
            (12,-61),(16,-65),(-13,-73),(-1.7,-95),(8.4,-100),(-5.2,-101)]:
    if wide: d += 18
    for j in range(15):
        u,v = x+rand(-1.1,1.24),d+rand(-.97,1.68)
        if abs(u-path_x(v))>2.82 and edge(u)-v>3.7:
            tuft(xyz(u,v,shore(u,v)-.04),rand(.44,.76),.387,56,choose((1,2)))

# Autumn leaves lie in drifts along the footpath and shelter of the fence.
for i in range(2410):
    d = rand(-81,-29) if wide else rand(-115,-49)
    x = path_x(d)+choose((-1,1))*rand(1.54,2.68)
    a = rand(0,2*pi)
    p = xyz(x,d,shore(x,d)+.048)
    sward.leaf(p,p+xyz(.181*cos(a),.181*sin(a),.04),.083,a-yaw+pi/2,choose((5,6,7,8)),.015)
# Wind carries a few leaves out onto the sheltered water.
for i in range(18):
    x = rand(-spread,spread)
    d = edge(x)+rand(2,17)
    for j in range(6):
        a = rand(0,2*pi)
        p = xyz(x+rand(-.8,.8),d+rand(-1.7,1.7),-2.037)
        sward.leaf(p,p+xyz(.202*cos(a),.202*sin(a),.01),.103,a-yaw+pi/2,choose((4,7,8)),.022)
sward.flush('Sedge meadow')
near_trees = ([(-16.34,-62,5.51),(-14.41,-73,4.26),(19.74,-52,4.2)] if wide else
              [(-10.74,-68,5.62),(-9.41,-85,5.26),(16.34,-74,5.7),(8.73,-105,2.92)])
for x,d,h in near_trees:
    birch(xyz(x,d,shore(x,d)),h,1.42)


# Scrub growing through the riprap, with low copper sprays at the path edge.
shrubs = Batch([foliage('Riparian '+h,h) for h in
                ('514820','797529','99431d','cc6e29','dda340','db9536')])
def brush(x,d,z,h):
    p = xyz(x,d,z)
    warm = choose((True,True,False))
    for j in range(11):
        a = j*2.424
        radius = h*rand(.28,.84)
        q = p+xyz(radius*cos(a),radius*sin(a),rand(.5,1.14)*h)
        rod(p,q,.016*h,'Bark',.003,5)
        for k in range(45):
            t = rand(.42,1.07)
            u = q.lerp(p,1-t)+xyz(rand(-.18,.18),rand(-.18,.18),rand(-.08,.16))*h
            tilt = rand(0,2*pi)
            v = u+xyz(.142*cos(tilt),.142*sin(tilt),rand(-.087,.123))
            tone = choose((2,3,4,5)) if warm and t>.65 else choose((0,0,1,1,2))
            shrubs.leaf(u,v,.051,tilt+1.57,tone,.019)
for x,d,z,h in [(-15.58,-5,-.25,1.97),(-12.85,-4,.04,1.44),(-9.25,-6,.07,1.31),
                (-9.96,-8,-.47,1.22),(-8.5,-7.8,-.87,.82),(8.66,-6.91,-.46,1.11),
                (9.48,-4.44,-.15,1.78),(11.82,-7.41,-.64,1.09),
                (14.32,-4.66,-.16,2.16),(16.91,-7.26,-.67,1.26)]:
    brush(x,d,z,h)
for x,d,h in [(-3.08,-77,.79),(-3.71,-78,.58),(-9,-86,.82),(-12,-70,1.29),(5.83,-91,.86),(6.41,-92,.62),
              (9.84,-88,.82),(15.63,-69,.77)]:
    d += 18 if wide else 0
    if abs(x-path_x(d))>3.62:
        brush(x,d,shore(x,d),h)
shrubs.flush('Bank scrub')

# Pale seedheads and late clover gather where the rails shelter the verge.
for sign, offset, flower in [(-1,-22,2),(-1,-15,1),(-1,-6,2),(-1,9,1),
                             (1,-25,1),(1,-11,2),(1,1,1),(1,7,2)]:
    for i in range(14):
        d = (-52 if wide else -77)+offset+rand(-2.16,2.14)
        x = path_x(d)+sign*rand(2.83,3.69)
        if abs(x) < spread:
            tuft(xyz(x,d,shore(x,d)-.05),rand(.48,.86),.33,49,flower)


group('13  •  Mining valley')
# Behind the boulders the ground falls into the valley of the pit that feeds the station, and all of that is
# painted on the sky. p and v are frame metres right of and above the middle of the portrait picture. The
# landscape view stretches both, so that the same things show between the trees and the tall stack.
import numpy as np
import backdrop as bd
from bisect import bisect
from city_kit import city_parts
from civic import lathe, rings
land=Random(1926)
bd.air(dawn='b8a3ba',day='94b2d2',evening='aa94ac',dusk='70628a',night='24335e')
lens=bd.Lens()
across,rise,lifted=(1.111,1.153,.5) if wide else (1.,1.,0.)
mist,low_sky=(31.,.03,46.,.2),.12
# The valley floor is a plane seen from 220 m above it. Its horizon is far above the picture, because the
# land climbs towards the hills.
height,zoom,vanish,centre=220.,70.,12.6,1.
crest=((-33,4.4),(-22,4.3),(-15,4.05),(-10,3.8),(-6.5,3.6),(-4,3.6),(0,3.75),(4,3.85),(8,3.95),(12,4.1),(18,4.3),(33,4.4))


def ease(points,p):
    k=min(len(points)-1,max(1,bisect([a for a,_ in points],p)))
    (a,b),(c,e)=points[k-1],points[k]
    t=min(1,max(0,(p-a)/(c-a)))
    return b+(e-b)*t*t*(3-2*t)


def top(v):
    return .5-(lifted+rise*v)/lens.rise


def valley(p,v,lift=0.):
    """Ground of the valley at p and v, as x, d, z and the model size of a real metre."""
    s=max(-.2,(v-.5)/(ease(crest,p)-.5))
    d=30+15*min(1.,s)+9*max(0.,s-1)
    m=across*(vanish-v)/height
    fold=.1*sin(.61*p+3.1*s+.8)+.06*sin(1.5*p-4.4*s+2.3)+.025*sin(3.9*p+8*s)
    v+=fold*sin(pi*min(1.,max(0.,s)))**.7-max(0.,s-1)*9
    x,z=lens.at(p*across,top(v),d)
    m/=lens.scale(d,z)
    return x,d,z+lift*m,m


def acre(a,b):
    """p and v of a place in the valley, a metres right and b metres away."""
    return centre+a*zoom/b,vanish-height*zoom/b


def metres(p,v):
    b=height*zoom/(vanish-v)
    return (p-centre)*b/zoom,b


def haze_at(d):
    return bd.mix((mist[1],),(mist[3],),min(1,max(0,(d-31)/15))**.75)[0]


def matter(tone,**options):
    return bd._matter(tone,mist,low_sky,**options)


def lay(batch,tone,na,nb,vertex):
    k=len(batch.vs)
    batch.vs.extend(vertex(i/na,j/nb) for j in range(nb+1) for i in range(na+1))
    for j in range(nb):
        for i in range(na):
            q=k+j*(na+1)+i
            batch.fs.append((q,q+1,q+na+2,q+na+1))
            batch.ids.append(tone)


def smooth(name,batch):
    ob=batch.flush('Valley • '+name)
    ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    return ob


def curve(points,steps=10):
    """A soft line in metres through places given as p and v."""
    points=[metres(*q) for q in points]
    line=[tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e))
          for a,b,c,e in zip(points[:1]+points,points,points[1:],points[2:]+points[-1:]) for t in (k/steps for k in range(steps))]
    return line+points[-1:]


def bed(name,path,section,mats):
    """A road, a brook or a railway bank: a run of (metres across, metres up) along a line."""
    strip=Batch(mats)
    for i,(a,b) in enumerate(path):
        (c,e),(f,g)=path[max(0,i-1)],path[min(len(path)-1,i+1)]
        l=((f-c)**2+(g-e)**2)**.5 or 1
        shape=section(a) if callable(section) else section
        n=len(shape)
        for w,h in shape:
            p,v=acre(a+(g-e)/l*w,b-(f-c)/l*w)
            strip.vs.append(xyz(*valley(p,v,h)[:3]))
        if i:
            for j in range(n-1):
                k=n*i+j
                strip.fs.append((k-n,k-n+1,k+1,k)); strip.ids.append(min(j,len(mats)-1))
    return smooth(name,strip)


# The ground goes on far below the boulders, for the tabs that look over them.
sheet=Batch([matter('878648',grain=.9)])
lay(sheet,0,480,90,lambda a,b: xyz(*valley(-33+66*a,-1.6+(ease(crest,-33+66*a)+1.6)*(b*1.045)**.75 if b else -9.5)[:3]))
smooth('Meadows',sheet)
beck=curve([(-5.2,3.62),(-5.7,3.3),(-5.3,2.95),(-6.,2.6),(-5.95,2.3),(-5.35,1.95),(-5.25,1.5),(-4.6,1.02),(-3.3,.7),(-2.2,.3)])


def off_beck(p,v,gap=22.):
    a,b=metres(p,v)
    return all((a-c)**2+(b-e)**2>gap*gap for c,e in beck)


# Late in the year: stubble, winter corn, plough and pastures between hedges.
crops=('b59c5c','8f9448','7f9a45','6b5039','87633f','a99b5f','73803f')
fields=Batch([matter(tone,grain=2.2) for tone in crops])
hedges=[]
def corner(i,j):
    b=(1335,1392,1452,1515,1584,1660,1742,1832)[j]
    return 92*i+.12*(b-1500)+19*sin(2.3*i+1.6*j),b+17*sin(1.2*i+.9*j)


def country(p,v):
    """Open land, clear of the pit, the rows of houses and the works."""
    return not (-12.6<p<2.4 and (1.1 if p<-2.2 else 1.6)<v<3.05) and ((p-5.6)/3.9)**2+((v-2.55)/.62)**2>1 and off_beck(p,v,30.)


def parcel(quad,strips,turned):
    (a,b),(c,e),(f,g),(h,i)=quad
    last=None
    for k in range(strips):
        last=tone=land.choice([t for t in (0,0,1,1,2,2,3,4,5,6,6) if t!=last])
        def vertex(u,w):
            t=(k+.03+.94*u)/strips
            u,w=(w,t) if turned else (t,w)
            u,w=.02+.96*u,.03+.94*w
            p,v=acre((a*(1-u)+c*u)*(1-w)+(h*(1-u)+f*u)*w,(b*(1-u)+e*u)*(1-w)+(i*(1-u)+g*u)*w)
            return xyz(*valley(p,min(v,ease(crest,p)),.6)[:3])
        lay(fields,tone,4,10,vertex)


for j in range(7):
    for i in range(-8,8):
        quad=[corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)]
        spots=[acre(*q) for q in quad]
        if abs(spots[0][0])>29 or not country(*[sum(q[k] for q in spots)/4 for k in (0,1)]): continue
        parcel(quad,land.randint(1,4),land.random()<.4)
        hedges.append((quad[0],quad[1]))
        if land.random()<.6: hedges.append((quad[0],quad[3]))
smooth('Fields',fields)

# Crowns are lumps of a few faces, with their own light and shade. Most have turned by now.
leaf_tones=('b5732c','a7612c','c9993c','857d3a','5f6d39','42543a','96562a')
groves=Batch([matter(tone,grain=3.4) for tone in leaf_tones])
turned_tones,green_tones=(0,0,1,1,2,3,6),(3,4,4,5,5,1)
def lump(x,d,z,r,h,tone,batch=groves):
    k=len(batch.vs)
    for a in range(5):
        w=pi*(a/4-.5)
        for b in range(7):
            c=b*2*pi/7+.4*a
            g=land.uniform(.74,1.2)
            batch.vs.append(xyz(x+r*g*cos(w)*cos(c),d+r*g*cos(w)*sin(c),z+h*sin(w)*(g if 0<a<4 else 1)))
    for a in range(4):
        for b in range(7):
            i,j=k+7*a+b,k+7*a+(b+1)%7
            batch.fs.append((i,j,j+7,i+7)); batch.ids.append(tone)


def tree_at(p,v,tall,girth,tones=turned_tones,low=.18,lumps=1):
    """A tree or a bush of so many real metres. Larger crowns are made of several lumps."""
    x,d,z,m=valley(p,v)
    tone=land.choice(tones)
    r,h=girth*m/2,tall*m*(1-low)/2
    middle=z+low*tall*m+h
    if lumps==1: return lump(x,d,middle,r,h,tone)
    for n in range(lumps):
        a=2.4*n+land.uniform(-.5,.5)
        c=(n+.5)/lumps
        reach=r*.62*sin(pi*min(.92,.25+.75*c))
        q=land.uniform(.42,.6)
        lump(x+reach*cos(a),d-abs(reach*sin(a))*.6,middle+h*(1.5*c-.8),r*q,h*q*1.05,tone if land.random()<.65 else land.choice(tones))


for (a,b),(c,e) in hedges:
    n=round(((c-a)**2+(.5*(e-b))**2)**.5/5.)
    keep=land.uniform(.5,1.)
    for k in range(n):
        t=(k+land.random())/n
        p,v=acre(a+(c-a)*t,b+(e-b)*t)
        if v>ease(crest,p)-.03 or not country(p,v) or land.random()>keep: continue
        big=land.random()<.18
        tree_at(p,v,land.uniform(8,12) if big else land.uniform(2.2,4.),land.uniform(7,9) if big else land.uniform(3.4,5.6),
                (0,1,3,3,4,4,6),.2 if big else 0.,5 if big else 1)
# Woods on the slope below the station, along the beck and at the edge of the hills.
for k in range(800):
    p,v=land.uniform(-28,28),land.uniform(.1,.95)
    if sin(.9*p+1.)+.7*sin(2.3*p)+2.2*(.75-v)<0: continue
    tree_at(p,v,land.uniform(6,10.5),land.uniform(5.5,8.5),turned_tones if land.random()<.62 else green_tones,.08,6)
for k in range(1500):
    p=land.uniform(-28,28)
    if sin(.8*p+.4)+.7*sin(2.1*p+2.4)<-.1: continue
    v=ease(crest,p)-abs(land.gauss(0,.12))
    if off_beck(p,v,26.): tree_at(p,v,land.uniform(7,11.5),land.uniform(5.5,9),turned_tones if land.random()<.4 else green_tones,.08,3)
for a,b in beck[8:]:
    for side in (-1,1):
        if land.random()<.62: tree_at(*acre(a+side*land.uniform(13,20),b+land.uniform(-4,4)),land.uniform(5,9),land.uniform(4.,6.),(2,2,0,3),.06,3)
smooth('Hedges and woods',groves)
bed('Beck',beck,[(-6.5,.9),(0,.9),(6.5,.9)],[bd._open_sea(30.,46.,(.02,.2),low_sky,'4a6a7a',.6,lens,0.)])

for name,tone,glow in (('Miners windows','ffab58',dict(night=2.5,dusk=2.2,dawn=1.2,evening=.8,day=0.)),
                       ('Works windows','ffb566',dict(night=1.5,dusk=1.4,dawn=.9,evening=.6,day=0.)),
                       ('Street lamps','ffc27a',dict(night=6.,dusk=4.8,dawn=1.6,evening=.5,day=0.))):
    surface(name,'4b453d',.4)
    bs=material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=color(tone)
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow[phase],f)
        # A lamp that is out would be a dark speck.
        if name=='Street lamps': key(bs.inputs['Alpha'],'default_value',dict(day=0.,evening=.35).get(phase,1.),f)


class Place:
    """Real metres to the right of, behind and above a point of the valley."""
    def __init__(self,p,v,turn=0.,up=0.):
        self.x,self.d,self.z,self.m=valley(p,v,up)
        self.c,self.s=cos(turn),sin(turn)

    def __call__(self,u,w=0.,h=0.):
        return self.x+(u*self.c-w*self.s)*self.m,self.d+(u*self.s+w*self.c)*self.m,self.z+h*self.m

    def loop(self,u,w,h,du,dw):
        return [self(u+i*du/2,w+j*dw/2,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]

    def box(self,b,u,w,h,du,dw,dh,tone,taper=1.):
        rings(b,[self.loop(u,w,h,du,dw),self.loop(u,w,h+dh,du*taper,dw*taper)],tone)

    def strut(self,b,p,q,r,tone,n=4):
        b.tube(self(*p),self(*q),r*self.m,tone,n=n)

    def barn(self,b,u,w,du,dw,eave,ridge,wall,roof,foot=-3.,over=.5):
        """A building with a pitched roof along its longer side."""
        rings(b,[self.loop(u,w,foot,du,dw),self.loop(u,w,eave,du,dw)],wall)
        e=self.loop(u,w,eave-.3,du+2*over,dw+2*over)
        if du>=dw:
            r=[self(u+s*(du/2+over),w,ridge) for s in (-1,1)]
            slopes=([e[0],e[1],r[1],r[0]],[e[2],e[3],r[0],r[1]])
            ends=[[self(u+s*du/2,w+q*dw/2,h) for q,h in ((-1,eave),(1,eave),(0,ridge-.2))] for s in (-1,1)]
        else:
            r=[self(u,w+s*(dw/2+over),ridge) for s in (-1,1)]
            slopes=([e[3],e[0],r[0],r[1]],[e[1],e[2],r[1],r[0]])
            ends=[[self(u+q*du/2,w+s*dw/2,h) for q,h in ((-1,eave),(1,eave),(0,ridge-.2))] for s in (-1,1)]
        for face in slopes: b.face(face,roof)
        for face in ends: b.face(face,wall)

    def pane(self,b,u,w,h,broad,tall,mat):
        """A window, a door or a lamp that faces the viewer."""
        b.face([self(u+i*broad/2,w,h+j*tall) for i,j in ((-1,0),(1,0),(1,1),(-1,1))],mat)


def lit(share=.6,mat='Miners windows'):
    return mat if land.random()<share else '39424a'


def patch(name,p,v,a,b,tone,lift=.8,**options):
    """Worn ground round the works, with a ragged edge."""
    yard=Batch([matter(tone,grain=2.6,**options)])
    def vertex(i,j):
        t=2*pi*i
        r=j*(1+.13*sin(3*t+p)+.08*sin(7*t+2*v))
        return xyz(*valley(p+a*r*cos(t),v+b*r*sin(t),lift)[:3])
    lay(yard,0,64,10,vertex)
    smooth(name,yard)


# Two conical tips, the older one burnt red. Birches climb them from the foot.
birches=Batch([matter(tone,grain=3.) for tone in ('d3a03a','bd7328','a85a2a','8d8a3f','ded6c8')])
def heap(name,p,v,half,tall,seed,tones,track,trees):
    """A tip, tall in frame metres on a foot of radius half. track is the worn line to its top, as turns from
    the side that faces the viewer and shares of the way down."""
    x,d,z,_=valley(p,v)
    k=across/lens.scale(d,z)
    nr,na=74,300
    T,A=np.meshgrid(np.linspace(0,1.14,nr+1),np.linspace(0,2*pi,na,endpoint=False),indexing='ij')
    cx,cy=np.cos(A),np.sin(A)
    shoulder=bd._fractal(cx*1.4+seed,cy*1.4,seed,3)
    gully=bd._fractal(cx*7+seed,cy*7+.8*T,seed+3,4)
    flat=np.sqrt(T*T+.0016)
    H=np.where(T<.8,1-flat,.2*np.maximum(0,(1.14-T)/.34)**1.7)
    worn=np.sin(pi*np.minimum(1,T/1.05))
    H=H-.05*np.abs(gully)*worn
    R=T*(1+.1*shoulder*T+.03*gully*worn)
    X,Y,Z=x+k*half*R*cx,d+k*half*R*cy,z+k*tall*(H-.03)
    speck=bd._fractal(R*cx*7,R*cy*7,seed+9,4,.6)
    cloud=bd._fractal(R*cx*2.2+5,R*cy*2.2,seed+5,3)
    tone=np.where(gully+.5*speck>.06,0,1)
    tone=np.where((cloud+.4*speck>.1)&(T<.72),2,tone)
    tone=np.where(T+.5*speck+.3*cloud>.72,3,tone)
    tone=np.where(T+.5*speck+.2*shoulder>.98,4,tone)
    way=[(t*sin(a),-t*cos(a)) for a,t in track]
    for (a,t),(c,e) in zip(way,way[1:]):
        w=np.clip(((T*cx-a)*(c-a)+(T*cy-t)*(e-t))/((c-a)**2+(e-t)**2),0,1)
        tone=np.where(np.hypot(T*cx-a-(c-a)*w,T*cy-t-(e-t)*w)<.0095,5,tone)
    tip=Batch([matter(t,grain=2.8) for t in tones])
    tip.vs=[xyz(*q) for q in zip(X.ravel().tolist(),Y.ravel().tolist(),Z.ravel().tolist())]
    for j in range(nr):
        for i in range(na):
            q,r=j*na+i,j*na+(i+1)%na
            tip.fs.append((q,r,r+na,q+na)); tip.ids.append(int(tone[j,i]))
    smooth(name,tip)
    for n in range(trees):
        t=1.1-abs(land.gauss(0,.27))
        a=land.uniform(pi,2*pi)
        j,i=round(t/1.14*nr),round(a/(2*pi)*na)%na
        if t<.12 or shoulder[j,i]+.7*cloud[j,i]+.25<land.random()*.8: continue
        s=k*land.uniform(.7,1.15)*(.6+.4*t)
        q=tuple(float(w[j,i]) for w in (X,Y-.02,Z))
        shade=land.choice((0,0,1,1,2,3))
        for u,h,r in ((0,.1,.05),(land.uniform(-.03,.03),.155,.042),(land.uniform(-.02,.02),.205,.028)):
            lump(q[0]+u*s,q[1]-.01*s,q[2]+h*s,r*s,1.25*r*s,shade if land.random()<.8 else land.choice((0,1,3)),birches)
        if t>.6:
            g=len(birches.vs)
            birches.vs.extend(xyz(q[0]+u*s,q[1]-.07*s,q[2]+h*s) for u,h in ((-.006,-.02),(.006,-.02),(.004,.17),(-.004,.17)))
            birches.fs.append((g,g+1,g+2,g+3)); birches.ids.append(4)
    def slope(turn,t):
        """A point on the tip, turned from the side that faces the viewer, t from the top to the foot."""
        j,i=round(t/1.14*nr),round((turn-pi/2)/(2*pi)*na)%na
        return tuple(float(w[j,i]) for w in (X,Y,Z))
    return slope


black=('4c474b','5d565a','6e5049','77713f','8a7a42','867b72')
burnt=('7a4a3e','8c594a','5a5054','857041','8a7a42','b3a192')
heap('Great tip',-8.35,3.3,2.5,1.8,3,black,[(1.15,1.12),(-.75,.86),(.95,.6),(-.9,.38),(1.,.18),(0,.02)],420)
incline=heap('Burnt tip',-3.4,3.36,2.25,1.58,11,burnt,[(.95,1.12),(.8,.03)],330)
smooth('Birches on the tips',birches)

# The pit head. The winding tower stands over the shaft with its engine house on the left and the washery on the right.
patch('Pit yard',-.9,1.95,3.1,.42,'625a55')
b=city_parts()
steel,rust,redbrick,slate='4e5c58','7a4a38','a4523b','59616d'
t=Place(-.35,2.18)
H,foot=60.,-36.
waist=lambda h: 4.8-1.6*h
levels=[k/8*.84 for k in range(9)]
for i in (-1,1):
    for j in (-1,1): t.strut(b,(i*waist(0),j*3.8,0),(i*waist(.84),j*3.,.86*H),.62,steel)
for a,c in zip(levels,levels[1:]):
    for j in (-1,1):
        t.strut(b,(-waist(a),j*3.5,a*H),(waist(c),j*3.5,c*H),.3,steel,3)
        t.strut(b,(waist(a),j*3.5,a*H),(-waist(c),j*3.5,c*H),.3,steel,3)
        t.strut(b,(-waist(c),j*3.5,c*H),(waist(c),j*3.5,c*H),.36,steel,3)
# Raking stays, a ladder of struts between them.
stay=lambda j,s: (foot+(-2.6-foot)*s,j*(8.-4.6*s),.88*H*s)
for j in (-1,1): t.strut(b,stay(j,0),stay(j,1),.85,steel)
for k in range(1,10):
    t.strut(b,stay(-1,k/10),stay(1,k/10),.4,steel,3)
    t.strut(b,stay(-1,k/10),stay(1,(k+1)/10),.3,steel,3)
for h in (.72,.87): t.box(b,-.4,0,h*H,13.,9.,1.1,rust)
for h,u in ((.79,-1.),(.95,.4)):
    wheel=[(u+4.4*cos(k*pi/9),-2.2,h*H+4.4*sin(k*pi/9)) for k in range(18)]
    for q,r in zip(wheel,wheel[1:]+wheel[:1]): t.strut(b,q,r,.42,'2f3335',3)
    for q in wheel[::3]: t.strut(b,(u,-2.2,h*H),q,.16,'2f3335',3)
    t.strut(b,(u-3.,-2.2,h*H+3.2),(foot-13.,-2.,9.),.13,'2f3335',3)
for i in (-1,1): t.strut(b,(i*5.2,-3.,.87*H),(i*5.2,-3.,1.04*H),.32,steel)
t.barn(b,0,0,10.,12.,1.045*H,1.11*H,'474f52','474f52',foot=1.035*H,over=.5)
for h in (.72,.87): t.pane(b,-4.6,-5.,h*H+1.4,1.6,1.1,'Street lamps')
t.pane(b,0,-6.4,1.115*H,1.5,1.5,bd._spark('ff4a30',9.))
# Shaft hall, engine house and offices.
t.barn(b,1.,1.,24.,17.,11.,16.5,redbrick,slate)
for k in range(5): t.pane(b,-8.6+4.8*k,-7.6,3.2,2.4,5.4,lit(.85,'Works windows'))
t.barn(b,foot-14.,0,24.,13.,10.,15.5,redbrick,slate)
for k in range(4): t.pane(b,foot-22.+5.4*k,-6.6,2.8,2.3,5.2,lit(.9,'Works windows'))
t.barn(b,foot+13.,-7.,17.,9.,6.4,10.4,'b06046',slate)
for k in range(5): t.pane(b,foot+6.6+3.2*k,-11.6,2.2,1.4,2.2,lit(.7))
# The washery with its galleries.
t.box(b,30.,3.,-3.,20.,18.,31.,'8f4a37')
t.box(b,30.,3.,28.,21.4,19.4,1.2,'c4b7a2')
t.box(b,26.,3.,29.,10.,12.,6.,'7d4434')
for h in (4.5,10.5,16.5,22.5):
    for k in range(6): t.pane(b,22.4+3.05*k,-6.15,h,1.8,3.2,lit(.62,'Works windows'))
def gallery(b,t,p,q,w,h,wall,roof):
    """A covered conveyor between two points."""
    ends=[[(u,y+s*w/2,z+e) for s,e in ((-1,0),(1,0),(1,h),(0,h+.9),(-1,h))] for u,y,z in (p,q)]
    ends=[[t(*c) for c in e] for e in ends]
    for k in range(5):
        n=(k+1)%5
        b.face([ends[0][k],ends[0][n],ends[1][n],ends[1][k]],roof if k in (2,3) else wall)
    for s in range(9):
        f=(s+.5)/9
        a=[p[i]+(q[i]-p[i])*f for i in range(3)]
        b.face([t(a[0]+i*1.1,a[1]-w/2-.08,a[2]+g) for i,g in ((-1,1.2),(1,1.2),(1,2.3),(-1,2.3))],lit(.8))
gallery(b,t,(3.,-1.,22.),(21.,-1.,25.),3.4,3.2,'9aa09a','6b7176')
gallery(b,t,(40.,-3.,24.),(66.,-9.,10.),3.4,3.2,'9aa09a','6b7176')
for u,h in ((46.,20.),(53.,16.),(60.,13.)):
    for s in (-1,1): t.strut(b,(u+s*1.7,-6.,0),(u,-6.,h),.4,steel,3)
t.barn(b,69.,-9.,9.,8.,15.5,18.5,'8f4a37',slate)
for k in range(3): t.pane(b,66.6+2.4*k,-13.2,8.5,1.5,2.4,lit(.8))
bd.veil(b,haze_at(t.d),0.,low_sky).draw('Valley • Pit head',0,0,0)


def wagon(b,t,u,w,tone,h=0.):
    """A hopper wagon with its load."""
    t.box(b,u,w,h+.5,7.8,2.2,.7,'2e2d2f')
    t.box(b,u,w,h+1.2,7.,2.6,2.4,tone,1.16)
    t.box(b,u,w,h+3.6,7.2,2.4,.7,'29272a',.7)


b=city_parts()
for w,u,n in ((-22.,-58.,9),(-31.,-40.,11)):
    for k in range(n): wagon(b,t,u+9.2*k,w,land.choice(('74493a','665b53','59606a','7d5a3c')))
    t.box(b,-6.,w,-.6,112.,3.2,.9,'6c645e')
for u in (-44.,-12.,18.,44.):
    t.strut(b,(u,-26.5,0),(u,-26.5,13.),.22,'50585a',3)
    t.pane(b,u,-26.8,12.4,2.6,.9,'Street lamps')
bd.veil(b,haze_at(t.d-2),0.,low_sky).draw('Valley • Sidings',0,0,0)

# Rows of brick houses for the miners. Their gardens and sheds lie on this side.
def terrace(b,p,v,n,turn=0.):
    t=Place(p,v,turn)
    wall,roof=land.choice(('a4523b','98493a','ad5f47')),land.choice(('59616d','656c77','525a66','74503f'))
    w=6.5
    t.barn(b,0,0,n*w,8.8,5.6,9.4,wall,roof)
    for i in range(n+1):
        u=(i-n/2)*w*.985
        t.box(b,u,.3,7.8,2.1,1.,3.5,'8c4634')
        for s in (-.55,.55): t.box(b,u+s,.3,11.3,.5,.5,.9,'cf9566')
    for i in range(n):
        u=(i+.5-n/2)*w
        for q,h,a,c in ((-1.6,3.5,1.3,1.5),(1.6,3.5,1.3,1.5),(-1.6,.8,1.4,1.6)): t.pane(b,u+q,-4.5,h,a,c,lit(.55))
        t.pane(b,u+1.6,-4.5,0,1.1,2.2,land.choice(('43604e','6d3b2e','34495a','d9cfb8')))
        if i%2==0:
            t.box(b,u+w/2,-6.6,-3.,4.4,4.4,5.4,'9c5240')
            b.face([t(u+w/2+q*2.5,y,h) for q,y,h in ((-1,-9.1,2.3),(1,-9.1,2.3),(1,-4.4,4.),(-1,-4.4,4.))],roof)
        for y,tone in ((-9.5,'8a8440'),(-15.5,land.choice(('5f4733','6c5138','7f8a43')))):
            b.face([t(u+q*2.9,y+r*5.6,.35) for q,r in ((-1,-1),(1,-1),(1,0),(-1,0))],tone)
        t.box(b,u+w/2,-13.,-1.,.45,16.,2.1,land.choice(('6b5f3a','7b6a40','8a6a4a')))
        if land.random()<.62: t.barn(b,u+land.uniform(-1.6,1.),-19.,2.8,2.4,2.,3.1,land.choice(('7a5a42','6a6f62','94805e')),'4c4a48',over=.2)
        if land.random()<.55:
            q=t(u+land.uniform(-2,2),land.uniform(-17,-11),0)
            lump(q[0],q[1],q[2]+2.7*t.m,1.9*t.m,2.2*t.m,land.choice((0,0,1,2,3)),orchard)


orchard=Batch([matter(tone,grain=3.4) for tone in ('b8702a','cb9a3a','7d7c39','a0522a')])
rows=[(-10.35,2.24,10,.06),(-10.75,1.78,8,.05),(-7.65,1.84,6,-.04),(-9.55,1.34,8,.05),(-6.75,1.4,5,-.05),(-3.5,1.52,6,-.06),
      (-14.3,1.98,8,.1),(-13.9,1.48,7,.09)]
patch('Gardens',-9.6,1.75,5.4,.72,'7c7b45',.4)
patch('Gardens on the left bank',-3.3,1.42,1.5,.26,'7c7b45',.4)
b=city_parts()
for p,v,n,turn in sorted(rows,key=lambda q:-q[1]): terrace(b,p,v,n,turn)
bd.veil(b,haze_at(35.),0.,low_sky).draw('Valley • Miners rows',0,0,0)
smooth('Orchards',orchard)


def stand(parts,name,p,v,size,turn=0.,sink=.06,**options):
    """Something from the kit that is so many frame metres tall."""
    x,d,z,_=valley(p,v)
    options.setdefault('haze',haze_at(d))
    return bd.put(parts,name,x,d,z-sink*size,turn,paint=True,sky=low_sky,scale=across*size/lens.scale(d,z),**options)


stand(bd.church(1.9,wall='brick',trim='stone',roof='slate',cap='copper',head='spire',slim=1.05),'Miners church',-7.75,2.46,1.,.6,flood=.3)

# A railway bank crosses the valley, with a viaduct of brick over the beck and a coal train on it.
line=[(-33,3.55),(-20,3.05),(-14.6,2.84),(-10.6,2.62),(-7.9,2.5),(-6.1,2.47),(-4.2,2.49),(-1.6,2.66),(1.8,2.8),(5.2,2.92),(8.4,3.02),(12,3.2),(18,3.42),(33,3.8)]
track=curve(line,14)
left,right=metres(-7.75,2.5)[0],metres(-4.2,2.5)[0]
rail=lambda a: 10.5-4.*min(1,max(0,(a-right-40)/160))-3.*min(1,max(0,(left-60-a)/200))
def bank(name,path):
    bed(name,path,lambda a: [(-15.,0.),(-5.,rail(a)),(5.,rail(a)),(15.,0.)],[matter('76743c',grain=2.6),matter('7d726a',grain=3.),matter('76743c',grain=2.6)])


bank('Railway bank west',[q for q in track if q[0]<=left+3])
bank('Railway bank east',[q for q in track if q[0]>=right-3])
b=city_parts()
def on_track(a):
    """The place on the line that is so many metres right of the middle."""
    for (c,e),(f,g) in zip(track,track[1:]):
        if c<=a<=f: return a,e+(g-e)*(a-c)/(f-c)


arches=8
pitch,deck=(right-left)/arches,rail(left)
r=.42*pitch
stone,edge='a65a43','c9b79c'
for i in range(arches):
    p,v=acre(*on_track(left+(i+.5)*pitch))
    t=Place(p,v)
    spring=deck-1.6-r
    bow=[(-r*cos(k*pi/10),spring+r*sin(k*pi/10)) for k in range(11)]
    for half in ([(-pitch/2,-4.),(-r,-4.),*bow[:6],(0,deck),(-pitch/2,deck)],[(r,-4.),(pitch/2,-4.),(pitch/2,deck),(0,deck),*bow[5:]]):
        b.face([t(u,-4.4,h) for u,h in half],stone)
    for (u,h),(w,g) in zip([(-r,-4.)]+bow,bow+[(r,-4.)]):
        b.face([t(u,-4.4,h),t(u,4.4,h),t(w,4.4,g),t(w,-4.4,g)],'7f4636')
    t.box(b,0,-4.5,deck-.2,pitch*1.02,.8,1.5,edge)
    t.box(b,-pitch/2,-4.7,-4.,1.5,.8,deck+3.2,'93503c')
    t.box(b,0,0,deck-.4,pitch*1.02,8.6,.5,'7d726a')
bd.veil(b,haze_at(37.),0.,low_sky).draw('Valley • Railway viaduct',0,0,0)
b=city_parts()
head=left+27.
for k in range(19):
    long=17. if k==0 else 9.6
    head+=long/2
    a,e=on_track(head)
    p,v=acre(a,e)
    q,w=acre(*on_track(head+4))
    ahead,here=valley(q,w,rail(head+4)),valley(p,v,rail(head))
    t=Place(p,v,atan2(ahead[1]-here[1],ahead[0]-here[0]),rail(head)+.4)
    if k: wagon(b,t,0,0,('7a4a3a','6a5d53','5b636c','84603f')[(3*k)%4])
    else:
        t.box(b,0,0,.4,15.6,2.6,1.,'2b2a2c')
        t.box(b,1.6,0,1.4,11.6,2.5,2.9,'b8432e')
        t.box(b,-5.2,0,1.4,3.6,2.9,3.9,'c04a33')
        t.box(b,-5.2,0,5.3,4.,3.1,.35,'d9d2c2')
        t.box(b,1.6,-1.3,2.2,11.6,.12,.7,'ead9a8')
        t.pane(b,-5.2,-1.55,3.4,2.6,1.3,lit(1.))
        t.box(b,-7.9,0,2.2,.1,2.,.9,'Street lamps')
    head+=long/2
bd.veil(b,haze_at(37.),0.,low_sky).draw('Valley • Coal train',0,0,0)

# The old works behind the station: two cooling towers, stacks, a gasholder and long sheds.
patch('Works yard',5.1,2.5,2.9,.5,'766d62')
def old_tower(name,p,v,h,steam):
    x,d,z,_=valley(p,v)
    k=across/lens.scale(d,z)
    b=city_parts()
    lathe(b,0,0,[(u*h,r*h) for u,r in ((.06,.4),(.2,.345),(.4,.285),(.6,.252),(.75,.245),(.9,.257),(1.,.272))],'c1b6a8',28,caps=False)
    lathe(b,0,0,[(1.*h,.258*h),(.9*h,.243*h),(.8*h,.232*h)],'7f7a76',28,caps=False)
    lathe(b,0,0,[(.985*h,.275*h),(1.012*h,.281*h)],'9d9287',28,caps=False)
    lathe(b,0,0,[(-.05*h,.45*h),(.012*h,.45*h)],'6f675e',28)
    lathe(b,0,0,[(.01*h,.36*h),(.08*h,.35*h)],'3b3836',20)
    # Weather has drawn dark streaks down from the rim and up from the water.
    for n in range(26):
        a=pi+land.uniform(.05,.95)*pi
        low,high=((land.uniform(.5,.8),.985) if n%3 else (.07,land.uniform(.18,.4)))
        w=land.uniform(.015,.045)
        radius=lambda u: h*float(np.interp(u,(.06,.2,.4,.6,.75,.9,1.),(.4,.345,.285,.252,.245,.257,.272)))*1.004
        steps=[low+(high-low)*q/5 for q in range(6)]
        for u,s in zip(steps,steps[1:]):
            b.face([(radius(g)*cos(a+c),radius(g)*sin(a+c),g*h) for c,g in ((-w,u),(w,u),(w,s),(-w,s))],'a0958a' if n%2 else 'aba094')
    for n in range(20):
        a=n*pi/10
        for c in (-.08,.08): b.tube((.43*h*cos(a),.43*h*sin(a),0),(.4*h*cos(a+c),.4*h*sin(a+c),.065*h),.0075*h,'b3a99c',n=3)
    bd.put(b,name,x,d,z-.03*k,0,haze=haze_at(d),flood=.12,paint=True,sky=low_sky,scale=k)
    bd.plume(name,x,d,z+k*.97*h,steam*k,mouth=.24*h*k,lean=-.75,wide=.2,haze=.2,seed=int(10*p),paint=True)


old_tower('Cooling tower north',5.45,2.95,1.62,1.05)
old_tower('Cooling tower south',3.72,2.74,1.78,1.2)
for name,p,v,h,r in (('Works stack',6.42,2.98,2.05,.075),('Boiler stack',7.5,2.72,1.95,.07)):
    stand(bd.chimney(h,r=r,tone='a4553d',bands=None),name,p,v,1.)
x,d,z,_=valley(7.5,2.72)
k=across/lens.scale(d,z)
bd.plume('Boiler stack',x,d,z+1.87*k,.8*k,mouth=.05*k,lean=-1.3,wide=.19,haze=.4,seed=52,paint=True)
# The gasholder: a drum that rises and falls inside its frame of columns.
b=city_parts()
t=Place(6.72,2.5)
r,tall=13.5,22.
def drum(rows,tone): rings(b,[[t(q*cos(k*pi/16),q*sin(k*pi/16),h) for k in range(32)] for h,q in rows],tone)
drum([(-3,r),(7.,r)],'8a7d72')
drum([(7.,.95*r),(15.,.95*r),(16.2,.9*r),(17.6,.6*r),(18.1,.1*r)],'7b8a86')
for h in (6.6,14.4): drum([(h,1.02*r),(h+.8,1.02*r)],'5f6b68')
post=lambda a,h: (1.1*r*cos(a),1.1*r*sin(a),h*tall)
for k in range(16):
    a=(k+.5)*pi/8
    t.strut(b,post(a,-.1),post(a,1.),.34,'4e5c58')
    for h,g,thick in ((.5,.5,.3),(.98,.98,.3),(.5,.98,.13),(.98,.5,.13)): t.strut(b,post(a,h),post(a+pi/8,g),thick,'4e5c58',3)
# Long sheds with saw-tooth roofs.
s=Place(8.55,2.36,-.05)
for k in range(7):
    u=-21.+7*k
    rings(b,[s.loop(u,0,-3.,7.,20.),s.loop(u,0,7.,7.,20.)],'a4523b')
    b.face([s(u-3.5,-10.3,7.),s(u+3.5,-10.3,7.),s(u+3.5,-10.3,7.4),s(u-3.3,-10.3,11.)],'a4523b')
    b.face([s(u-3.5,-10.6,11.2),s(u+3.6,-10.6,7.2),s(u+3.6,10.6,7.2),s(u-3.5,10.6,11.2)],'59616d')
    s.pane(b,u,-10.1,1.6,2.8,3.4,lit(.8,'Works windows'))
bd.veil(b,haze_at(t.d),0.,low_sky).draw('Valley • Gasholder and sheds',0,0,0)

# A line of pylons walks from the station over the ridges on the right.
def pylon(b,x,d,z,h):
    """A lattice mast h frame metres tall. Returns the ends of its arms, where the wires hang."""
    k=h*across/lens.scale(d,z)
    at=lambda u,t: (x+u*k,d,z+t*k)
    r=.0062*k
    grey='46524f'
    for s in (-1,1):
        b.tube(at(.09*s,-.03),at(.028*s,.6),r,grey,n=3)
        b.tube(at(.028*s,.6),at(.01*s,1.),r,grey,n=3)
        for t,u in ((.62,.21),(.78,.15),(.92,.11)):
            b.tube(at(0,t+.03),at(u*s,t),r*.8,grey,n=3)
            b.tube(at(0,t-.02),at(u*s,t),r*.8,grey,n=3)
    for j in range(7):
        t,u=j*.09,(j+1)*.09
        w=[.09-.06*q/.6 for q in (t,u)]
        for s in (-1,1): b.tube(at(s*w[0],t),at(-s*w[1],u),r*.6,grey,n=3)
    return [at(s*u,t-.02) for t,u in ((.62,.21),(.78,.15)) for s in (-1,1)]+[at(0,1.)]

# Wooded hills in four planes. They stay low where the sun sets and rises, between the two tips.
def ridge(name,profile,d,foot,**options):
    """Hills from points of the skyline, given as p and v."""
    return bd.hills(name,[(p*across,(v-foot)*rise) for p,v in profile],d=d,foot=top(foot),extent=34.,**options)


wold=ridge('Wold',[(-33,4.5),(-20,4.65),(-15.5,4.3),(-12.4,4.45),(-9.5,3.95),(-7,3.72),(-5,3.72),(-2.2,4.),(.6,4.28),(3.4,4.05),(6.2,4.3),(8.6,4.12),(11.4,4.5),(14.6,4.75),(18.5,4.4),(33,4.6)],
           56,3.4,haze=.2,woods=('5a5a34','8a6a3a'),seed=8,sky=.05,rugged=.5,canopy=.09,lights=(46,-26.,26.))
moor=ridge('Moor',[(-33,5.),(-21,4.9),(-17,5.15),(-13,4.7),(-10,4.42),(-7.8,3.98),(-5,3.92),(-3,4.12),(-.6,4.62),(1.8,4.42),(4.6,4.78),(7.2,4.42),(9.8,4.95),(12.6,4.75),(16.4,5.2),(21,4.9),(33,5.1)],
           62,3.7,haze=.4,woods=('54593f','7c6b46'),seed=12,sky=.1,mist=.24,rugged=.55,canopy=.06,lights=(30,-26.,26.))
ridge('Fells',[(-33,5.5),(-19,5.3),(-14.6,5.45),(-11,4.85),(-8.2,4.2),(-5,4.08),(-2.4,4.38),(.2,4.72),(2.8,5.02),(5.4,4.72),(8.2,5.26),(11.2,5.12),(14.4,5.62),(18.5,5.3),(23,5.6),(33,5.5)],
       68,3.9,haze=.58,seed=19,sky=.18,mist=.24,rugged=.55,canopy=.03)
ridge('Horizon',[(-33,5.7),(-22,5.85),(-16.4,5.5),(-12.6,5.35),(-9.6,4.75),(-7.7,4.27),(-5,4.2),(-2.6,4.52),(.4,4.98),(3.4,4.92),(6.6,5.4),(9.6,5.35),(12.6,5.85),(16.8,5.75),(21,5.95),(33,5.8)],
      74,4.,haze=.74,seed=23,sky=.3,mist=.1,rugged=.5)

b=city_parts()
last=None
masts=[(*valley(p,v)[:3],h) for p,v,h in ((8.15,1.2,2.25),(8.95,1.98,1.9),(9.45,2.66,1.6),(9.8,3.2,1.34),(10.02,3.62,1.12))]
masts+=[(*wold.crest(10.2*across),.86),(*moor.crest(10.35*across),.64)]
for x,d,z,h in masts:
    ends=pylon(b,x,d,z,h)
    if last:
        for a,c in zip(last,ends):
            wire=[Vector(a).lerp(Vector(c),t/10)-up*(.5*h*t/10*(1-t/10)) for t in range(11)]
            for q,r in zip(wire,wire[1:]): b.tube(q,r,.0085,'5d6664',n=3)
    last=ends
bd.veil(b,.12,0.,low_sky).draw('Valley • Pylons',0,0,0).visible_shadow=False

# A village on the far side of the fields and a hamlet beyond the tips.
b=city_parts()
for p,v,n,reach in ((11.6,3.36,34,1.5),(-13.4,3.3,20,1.2)):
    for k in range(n):
        t=Place(p+land.gauss(0,reach*.5),v+land.gauss(0,.07),land.choice((-.3,.1,.35,1.3)))
        t.barn(b,0,0,land.uniform(9,14),8.,5.2,9.6,land.choice(('b0634a','cbb59a','ddd0ba','a4523b')),land.choice(('7c4a3a','8a5844','74503f','5f5a5c')))
        t.pane(b,land.uniform(-3,3),-4.2,1.4,1.7,1.9,lit(.9))
bd.veil(b,haze_at(41.),0.,low_sky).draw('Valley • Villages',0,0,0)
stand(bd.church(1.02,wall='stone',trim='stone',roof='slate',cap='slate',head='spire'),'Village church',11.5,3.4,1.,.5,flood=.35)

# Lamps along the rows, in the yards and on the road under the viaduct.
b=city_parts()
spots=[(p+(k-n/2)*.33+land.uniform(-.05,.05),v-.11) for p,v,n,_ in rows for k in range(0,n+1,2)]
spots+=[(-3.+land.uniform(-.3,4.6),1.92+land.gauss(0,.1)) for k in range(14)]+[(land.uniform(2.7,9.6),2.4+land.gauss(0,.12)) for k in range(16)]
spots+=[(11.6+land.gauss(0,.8),3.33+land.gauss(0,.05)) for k in range(12)]+[(-13.4+land.gauss(0,.6),3.27+land.gauss(0,.05)) for k in range(7)]
places=[(x,d,z+5.5*m,.028) for x,d,z,m in (valley(p,v) for p,v in spots)]
# A line of lamps climbs the incline of the burnt tip, and hamlets lie far off on the hills.
places+=[(x,d,z+.08,.024) for x,d,z in (incline(.9,t) for t in (.12,.3,.48,.66,.84,1.02))]
for side,groups in ((wold,((-14.5,7),(-11.6,8),(-1.2,6),(3.,7),(7.2,8),(9.3,7),(13.2,9))),(moor,((-12.4,5),(-.4,6),(4.7,6),(8.9,6),(12.,7),(16,6)))):
    for p,n in groups:
        for k in range(n):
            places.append((*side.slope((p+land.gauss(0,.34))*across,land.uniform(.28,.5)),.02))
for x,d,z,r in places:
    r*=across/lens.scale(d,z)
    b.face([(x+i*r,d-.1,z+j*r) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'Street lamps')
b.draw('Valley • Lamps',0,0,0).visible_shadow=False

group('13  •  Edge of the bank')
# Copper scrub between the boulders behind the station.
state = rng.getstate()
rng.seed(89)
shrubs = Batch(shrubs.palette)
for x,d,h in [(-28.2,12.4,1.3),(-25.4,17.8,1.1),(-20.6,11.4,1.2),(-16.1,12.2,1.),(-15.2,17.6,1.2),(-12.2,11.6,.9),(-9.7,16.8,.95),(-7.4,12.1,.8),
              (-4.9,17.3,.9),(-2.6,12.6,.75),(8.6,11.5,1.),(10.6,16.9,1.05),(13.4,12.3,1.1),(15.3,17.5,1.1),(19.9,11.7,1.2),(21.2,17.4,1.1),(26.1,12.2,1.3),(29.4,17.2,1.2)]:
    brush(x,d,.05,h)
shrubs.flush('Bank scrub')
rng.setstate(state)
