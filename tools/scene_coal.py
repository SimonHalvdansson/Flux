"""Brick riverside powerhouse in late autumn. Loaded by landscapes.py."""

from math import radians
from hillside import aim_camera, color, foliage

# Fit the chimney and quay between the price and the chart.
wide = 'wide' in args
distance, target = (196.,4.04) if wide else (220.,4.82)
elevation = 12.9
tilt = radians(elevation)
aim_camera(xyz(0,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+90)
for layer in range(5):
    sc.objects[f'Valley {layer}'].parent = sc.objects['Sun and sky']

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
for i in range(88):
    x, d = rand(-31, 31), rand(11, 17)
    pine(xyz(x, d, .06), rand(2.5, 5.2), 1.43)
    rock(xyz(x, d, -.1), (2.4,2.1,rand(1.01,2.48)))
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
