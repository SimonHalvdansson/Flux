"""Lakeside power station. Executed with the modelling helpers from landscapes.py."""
from math import radians
from hillside import aim_camera, lighting, key, moments, foliage, color

# Both crops use the same plant and shoreline. Leave room at the sides for
# landscape travel, and carry the inlet below the portrait frame.
distance, elevation = 177.,16.4
tilt = radians(elevation)
aim_camera(xyz(0,-distance*cos(tilt),4.16+distance*sin(tilt)),elevation,distance+83)
# The elevated eye sees just past the left ridge on a full landscape tilt.
overscan = Matrix.Scale(1.045,4,xyz(1,0,0))
for backdrop in [sc.objects['Sky']]+[sc.objects[f'Valley {i}'] for i in range(5)]:
    backdrop.data.transform(overscan)
    backdrop.parent = sc.objects['Sun and sky']
extent = 28.2
near_edge = -80.
waterline = -1.14

surface('Cast stone', 'd9cfc3', .71, texture=('b4a99f', (5.6, 5.6, .69), .009))
surface('Formwork seam', '877c77', .76)
surface('Pale enamel','e1dfd4', .37, .09, ('c7c2b8', (3.8,3.8,2.3),.008))
surface('Sage panels','7b968b', .39, .13, ('587768', (8,4,.87),.006))
surface('Window light','ffac5f',glow=2.89)
surface('Ruby lamp','ff462e',glow=8)
surface('Hall lights','ffdc9a',glow=6.2)
surface('Machine enamel','537976',.31,.26)

group('09  •  Lake')
# On the sheltered lake, patches of quick ripples interrupt the longer
# bands of reflected gold from the turbine gallery.
wet_stone(waterline)
lake = material('Fjord').node_tree
lake.nodes['Principled BSDF'].inputs['Roughness'].default_value = .029
lake.nodes['Bump'].inputs['Distance'].default_value = .015


def ripples(i, j):
    x = (i/210-1)*extent
    d = j*.125 + near_edge
    wave = .0032*sin(.94*x+3.35*d+cos(x+.61*d))
    wave += .0017*cos(.92*x-7.4*d+sin(.51*x+2.3*d))
    wave += .0008*sin(2.31*x+13.6*d+1.33*cos(1.73*x))
    wind = .84 + .24*cos(.56*x+.39*d) + .22*sin(.15*d-.93*x)
    return xyz(x,d,waterline+wave*wind)


grid_mesh('Lake',420,round((6-near_edge)/.125),ripples,'Fjord')


def mathnode(tree, op, a, b):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = op
    for i, v in enumerate((a,b)):
        if isinstance(v, (float,int)):
            node.inputs[i].default_value = v
        else:
            tree.links.new(v, node.inputs[i])
    return node.outputs[0]


def steam_material():
    # The fading edge of each wisp follows its angle to the viewer. No volume pass.
    vapour = surface('Vapour', 'fff6eb')
    nt = vapour.node_tree
    bs = nt.nodes.get('Principled BSDF')
    for f, phase in moments:
        sky, fill = lighting[phase][3:5]
        key(bs.inputs['Emission Strength'], 'default_value', 1.16 * fill, f)
        key(bs.inputs['Emission Color'], 'default_value', color(sky if phase=='night' else 'fff8ef'), f)
    coord = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.66
    noise.inputs['Detail'].default_value = 5
    noise.inputs['Distortion'].default_value = .57
    nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
    axes = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coord.outputs['Generated'],axes.inputs[0])
    falloff = mathnode(nt,'POWER',axes.outputs['X'],1.71)
    cloud = mathnode(nt,'MULTIPLY',mathnode(nt,'POWER',noise.outputs[0],2.89),2.57)
    edge = mathnode(nt,'SUBTRACT',1,nt.nodes.new('ShaderNodeLayerWeight').outputs['Facing'])
    alpha = mathnode(nt,'MULTIPLY',falloff,mathnode(nt,'MULTIPLY',cloud,edge))
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alpha,mix.inputs[0])
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(bs.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return vapour


steam = steam_material()


def plume(x, d, z, r):
    # Two intersecting streams rise, roll over and disperse in the same breeze.
    for k in range(2):
        def sample(i, j):
            a, t = pi*i/17, j/54
            drift = (.19 + .09*k)*t + (3.26 + .39*k)*t*t
            lift = 1.52*t + .21*sin(2.69*t) + .27*k*t
            wave = .14*sin(9*t+k+x) + .09*cos(21*t+2.7*k-x)
            cloud = .62 + .14*sin(25*t+3*a+k) + .08*cos(38*t-4*a)
            width = cloud * (.8+.53*t) * (1-.98*t**9)
            lateral = cos(a)*width
            return Vector((
                (-drift + .13*k + wave*t + lateral*(1-.78*t)) * r,
                (sin(a)*width + .18*k + .04*cos(16*t + 3*a)) * r,
                (lift + t*wave + lateral*t + .045*sin(19*t + 4*a)) * r,
            ))
        puff = grid_mesh('Wind • Water vapour',34,54,sample,steam)
        puff.location = xyz(x-r*.11, d, z-r*.12)
        puff.rotation_euler.z = -yaw
        puff.visible_shadow = False


def tower(x, d, h, r):
    # A thin, open shell. The shadowed inner lip is visible from the raised camera.
    foot = h*.113

    def point(t,a,delta=0):
        radius = r*(.652+.348*((t-.668)/.668)**2)+delta
        return xyz(x+radius*cos(a),d+radius*sin(a),foot+(h-foot)*t)

    group('09  •  Cooling shell')
    rod(xyz(x,d,-.086),xyz(x,d,.048),r+.21,'Concrete',n=64)
    # Arc strips stay below the mobile exporter's 150 vertex limit. Include
    # only the envelope, with pour joints in the projected lighting.
    for i in range(8):
        grid_mesh('Cooling shell',8,15,lambda u,v:point(v/15,(8*i+u)*pi/32),'Cast stone')
    for i in range(30):
        a = i*pi/15
        for sign in (-1,1):
            b = a + sign*pi/30
            rod(xyz(x+r*cos(a),d+r*sin(a),-.06),point(0,b),r*.024,'Concrete',n=6)

    group('10  •  Shuttering and cornice')
    for i in range(14):
        grid_mesh('Lift seam',64,1,lambda u,v:point((i+1+.025*v)/15,u*pi/32,.004),'Formwork seam')
    for i in range(32):
        grid_mesh('Form joint',1,15,lambda u,v:point(v/15,(2*i+.041*u)*pi/32,.004),'Formwork seam')
    for t in (0,1):
        def lip(i,j):
            radius, z = ((0,-.055),(.035,-.047),(.049,.032),(.031,.063),
                         (-.046,.063),(-.084,.031),(-.084,-.052))[j]
            return point(t,i*pi/48,radius) + up*z
        grid_mesh('Shell rim',96,6,lip,'Cast stone')
    grid_mesh('Cooling throat',64,5,lambda u,v:point(1-v*.085,u*pi/32,-.082),'Concrete')
    rod(xyz(x,d,h*.54),xyz(x,d,h*.57),r*.63,'Basalt',n=48)
    plume(x,d,h,r*.72)
    for sign in (-1,1):
        p = xyz(x+sign*r*.58,d-r*1.25,.29)
        target = xyz(x+sign*r*.31,d-r*.58,h*.69)
        lamp('Shell wash',p,52,.76,'fed5a9',target)
        ball(point(1,pi*(.75+.5*sign))+up*.086,(.027,.027,.037),'Ruby lamp')


shells = [(-7.48,10.2,5.32,2.27),(-.25,18.4,6.63,2.72)]
for spec in shells:
    tower(*spec)

before_hall = set(sc.objects)
group('09  •  Containment')
x,d,r,h = 6.36,5.2,1.95,3.12
base = xyz(x,d,0)
rod(base,base+up*h,r,'Pale enamel',n=64)
for z,width in [(0,.21),(.23,.09),(h-.09,.11),(h+.03,.051)]:
    rod(base+up*z,base+up*(z+width),r+.058,'Concrete',n=64)


def cap(a,t):
    return xyz(x+r*cos(a)*cos(t),d+r*sin(a)*cos(t),h+1.53*sin(t))


for j in range(8):
    grid_mesh('Dome',8,15,lambda u,v:cap((8*j+u)*pi/32,v*pi/30),'Pale enamel')
group('10  •  Enamel joints')
for i in range(24):
    a = i*pi/12
    rod(xyz(x+r*cos(a),d+r*sin(a),.2),cap(a,0),.008,'Concrete',n=5)
    grid_mesh('Dome joint',1,15,lambda u,v:cap(a+u*.006,v*pi/30)+up*.004,'Concrete')
for j in range(10):
    a = pi*(j/5+.05)
    b = base+xyz((r+.014)*cos(a),(r+.014)*sin(a),1.39)
    box(b,(.082,.11,2.16),'Concrete',.014,a-yaw)
rod(cap(0,pi/2),cap(0,pi/2)+up*.31,.021,trim)
ball(cap(0,pi/2)+up*.31,(.032,.032,.043),'Ruby lamp')
lamp('Dome wash',base+xyz(1,-2.6,.35),32,.61,'ffc680',base+xyz(.7,-1.4,3))

# Warm sidelight from the low western sky, kept out of the lake's reflections.
rim = lamp('Sunset rim',xyz(17.2,11.8,8.2),0,7.6,'ff9550',xyz(0,8,4))
rim.visible_glossy = False
for frame, phase in moments:
    key(rim.data,'energy',{'evening':2750,'dusk':230}.get(phase,0),frame)

group('09  •  Turbine gallery')
# Set the glazing back from the limestone piers and the wide roof eave.
slab(.12,4.73,1.09,7.95,2.41,2.18,'Sage panels')
slab(.12,2.06,.15,7.95,3.02,.30,'Concrete')
slab(.12,2.11,1.91,7.95,3.02,.54,'Sage panels')
slab(.12,3.21,2.24,8.08,5.68,.13,'Patina')
slab(.12,.45,2.135,8.05,.15,.086,'Aluminium')
for a in (-3.6,3.84):
    slab(a,2.12,1,.49,3.04,2,'Sage panels')
for k in range(6):
    a = .12 + (k-2.5)*1.16
    panel = [xyz(a+s*.58,.79,z) for s,z in [(-1,.28),(1,.28),(1,1.66),(-1,1.66)]]
    mesh('Curtain wall',panel,[(0,1,2,3)],glazing)
    slab(a-.58,.69,.96,.093,.26,1.47,'Limestone')
    for j in (-1,0,1):
        slab(a+.29*j,.764,.96,.021,.046,1.39,'Blue steel',0)
    for z in (.32,.71,1.15,1.48,1.64):
        slab(a,.739,z,1.13,.056,.028,'Blue steel',0)
slab(3.6,.69,.96,.093,.26,1.47,'Limestone')
slab(.12,.50,.296,7.14,.29,.083,'Limestone')
slab(.12,.50,1.65,7.14,.29,.087,'Slate')

group('10  •  Gallery interior')
# Pool the light under the pendant fixtures. The generator silhouettes
# break up the golden clerestory band and lend depth at dusk.
slab(.12,3.48,.98,7.02,.11,1.38,'Window light')
for i in range(6):
    a = .12 + (i-2.5)*1.16
    slab(a,1.25,1.305,.77,.126,.067,'Hall lights')
    lamp('Pendant',xyz(a,1.29,1.25),11,.42,'ffbb7a',xyz(a,1.72,.63))
    slab(a+.47,2.73,.87,.067,.27,1.29,'Sage panels')
    slab(a,.54,1.93,1.142,.081,.39,'Sage panels')
    for j in range(9):
        slab(a+(j-4)*.125,.476,1.93,.038,.058,.39,'Sage panels',0)
    if i%2==0:
        a += .56
        lamp('Gallery spill',xyz(a,.16,1.1),3.6,.61,'ffad60')
        slab(a,1.99,.37,1.72,.83,.17,'Slate')
        rod(xyz(a-.85,1.93,.66),xyz(a+.63,1.93,.66),.277,'Machine enamel',.157,24)
        for offset in (-.76,-.5,-.42,.51):
            b = .31-(.85+offset)*.081
            rod(xyz(a+offset,1.93,.67),xyz(a+offset+.048,1.93,.67),b,'Brass',n=24)
        slab(a+.68,1.94,.61,.29,.47,.36,'Patina')
        slab(a,2.88,.78,1.96,.37,.051,'Slate')
        for j in range(5):
            slab(a-.95+j*.475,2.66,.898,.025,.024,.23,trim,0)
        slab(a,2.66,1.01,1.96,.027,.021,trim,0)

for i in range(30):
    slab(-3.78+i*.269,3.21,2.318,.025,5.64,.03,'Blue steel',0)
for a,d in [(-2.65,4.45),(-1.64,4.45),(1.68,3.63),(2.76,3.63)]:
    slab(a,d,2.49,.81,.95,.35,'Concrete')
    slab(a,d-.49,2.49,.73,.04,.31,'Blue steel')
    for z in (2.39,2.46,2.53,2.6):
        slab(a,d-.53,z,.73,.042,.016,'Aluminium',0)
    slab(a,d,2.68,.84,.97,.047,'Aluminium')

group('09  •  Service pavilions')
for a in (-4.26,4.59,5.45):
    height = 1.55 if a==4.59 else 1.23
    slab(a,2.64,height*.5,.92,2.64,height,'Limestone')
    slab(a,2.64,height,.97,2.65,.11,'Concrete')
    slab(a,1.31,.39,.4,.04,.76,'Slate')
    for j in range(7):
        slab(a,1.276,.1+j*.1,.37,.027,.013,'Blue steel',0)
    for sign in (-1,1):
        slab(a+sign*.238,1.26,.41,.027,.133,.84,'Concrete')
    slab(a,1.2,.88,.59,.35,.043,'Aluminium')
    slab(a,1.23,.831,.32,.064,.045,'Light')
    lamp('Entry',xyz(a,1.11,.82),1.08,.17)

# Turn the hall and its adjoining dome on the terrace. The raised eye can
# now see the end wall and the rear tower's open arches above the roof.
centre = xyz(0,3.15,0)
turn = (Matrix.Translation(centre+xyz(0,.86,0)) @ Matrix.Rotation(radians(-13),4,'Z')
        @ Matrix.Translation(-centre))
bpy.context.view_layer.update()
for part in set(sc.objects)-before_hall:
    part.matrix_world = turn @ part.matrix_world

group('12  •  Lakeside forest')
surface('Moss bed','8d904e',.86,texture=('485125',(1.17,1.32,1.54),.078))
groundcover = Batch([foliage('Meadow grass '+c,c) for c in
                     ('50562d','566026','727735','938c43','a3964f')])


def sedge(p, h):
    a = rand(0,2*pi)
    q = p + Vector((.76*cos(a),.76*sin(a),1))*h
    groundcover.leaf(p-up*.043,q,rand(.12,.24)*h,a+pi/2,choose([0,0,1,2,2,3,4]),h*.25)


def clearing(a,d):
    # Keep the approach to each tower clear of trees.
    return any((a-x)**2+max(0,d-y)**2 < (r+.67)**2 for x,y,_,r in shells)


woodland = extent+2
slab(0,12,-.9,2*woodland,24,1.78,'Moss bed')
# Uneven clearings and loose copses break the transition to the distant forest.
for i in range(round(woodland*4)):
    a,d = -woodland+i*.5,rand(17.6,23.4)
    if not clearing(a,d):
        pine(xyz(a,d,-.2),rand(1.72,2.83)+.46*cos(a*.61),1.73)
for i in range(round(extent*4)):
    a,d = rand(-extent,extent),rand(12.1,16.85)
    if not clearing(a,d):
        pine(xyz(a,d,-.01),rand(1.74,3.68)+.51*sin(a*.93),1.48)
for sign in (-1,1):
    for i in range(32):
        a,d = sign*rand(9.2,extent-.21),rand(.47,12.5)
        if not clearing(a,d):
            pine(xyz(a,d,-.06),rand(1.85,4.91),1.41)
for a,d,h in [(-8.3,2.1,3),(-5.2,1.5,2.26),(3.8,7.45,3.13),
              (4.9,7.5,3.5),(8.38,.93,2.15),(-10.32,4.6,4.71)]:
    pine(xyz(a,d,-.12),h,1.56)
leaves.palette = [foliage('Aspen '+tone,tone)
                  for tone in ('9c6522','b19045','b88235','ffd474','7c6931')]
for a,d,h in [(-8.91,.12,3.55),(9.52,.75,3.29),(-11.35,1.91,2.77),
              (12.07,1.2,2.64),(14.7,2.4,4.42),(-15.5,1.64,4.69)]:
    if abs(a)<extent:
        birch(xyz(a,d,-.04),h,1.14)

leaves.flush('Birch canopy')
leaves.palette = [foliage('Willow '+tone,tone)
                  for tone in ('5a632f','939d50','6f7f3d','afab62','41522a')]
for a,d,h in [(-14.23,1.15,2.76),(-11.93,.49,1.37),(-10.23,.27,1.81),
              (11.21,1.32,1.39),(13.83,1.11,3.53),(16.38,.43,2.31)]:
    if abs(a)<extent:
        birch(xyz(a,d,-.08),h,1.55)

# A low grassy slope gradually turns to ochre gravel at the water.
surface('Shingle','907f68',.77,texture=('564333',(3.11,2.53,1.95),.024))


def far_bank(x,t):
    shelf = 3.31 + .89*sin(x*.73) + .41*cos(x*1.57) + .21*sin(4.02*x)
    depth = -t*shelf
    height = -.01 + (waterline+.01)*t**1.56 + .145*sin(3.1*x+.74)*sin(pi*t)
    return xyz(x,depth,height)


def slope(i,j):
    return far_bank((i/124-1)*extent,1.2-j/25)


opposite = grid_mesh('Bank',248,30,slope,'Moss bed')
opposite.data.materials.append(material('Shingle'))
for f in opposite.data.polygons:
    if f.center.z < waterline+.26:
        f.material_index = 1
rng.seed(322)
for i in range(round(extent*295)):
    sedge(far_bank(rand(-extent,extent),rand(0,.97)),rand(.094,.228))
for i in range(round(extent*17)):
    a = rand(-extent,extent)
    t = rand(.03,.9)
    p = far_bank(a,t)
    h = rand(.18,.46)
    tuft(p-up*.05,h,h*1.53,41,2 if i%6==0 else 0)
for a,h in [(-16.3,1.45),(-13.09,1.25),(-12.36,1.79),(-10.4,.81),(-7.2,1.97),
            (-6.68,2.49),(-4.1,1.36),(-2.06,1.39),(1.41,1.31),(3.91,1.96),
            (6.21,1.61),(6.92,2.43),(10.44,1.65),(13.83,1.36),(15.47,1.84)]:
    if abs(a)<extent:
        p = far_bank(a,rand(.22,.42))-up*.091
        pine(p,h,1.39)
        pine(p,h*.85,1.57)
for side in (-1,1):
    slab(side*5.91,.07,.021,4.68,.58,.065,'Concrete')
    for k in range(3):
        a = side*(4.14+k*1.86)
        slab(a,-.26,.21,.085,.085,.45,'Slate')
        slab(a,-.26,.42,.11,.11,.046,'Light')
        lamp('Path',xyz(a,-.32,.41),1.21,.18)

for a in (-8.41,-4.92,-2.68,.61,2.29,5.41,7.91,10.83,15.27,-12.6):
    if abs(a)<extent:
        for j in range(6):
            p = far_bank(a+rand(-.57,.57),rand(.41,.75))
            tuft(p,rand(.36,.62),.23,53,2)

# Clusters of partly buried stone taper out into the open shallows.
rng.seed(1248)
for i in range(round(extent*.86)):
    a = rand(-extent,extent)
    for j in range(8):
        t = rand(.8,1.19)
        b = a+rand(-1.16,1.16)
        r = rand(.22,.59)*(1.17-.29*t)
        rock(far_bank(b,t)-up*r*.18,(r,r*rand(.72,1.13),r*rand(.46,.78)))
for i in range(round(extent*4)):
    a = rand(-extent,extent)
    r = rand(.08,.28)
    rock(far_bank(a,rand(.9,1.08)),(r,r*.77,r*.56))
    if i%3==0:
        tuft(far_bank(a,.95),rand(.32,.65),.19,25,1)

group('12  •  Reed beds')


def shore(x):
    # The left headland frames the reflected light. The right bank recedes
    # to leave a longer reach of open water in front of the dome.
    u = x/18.8
    d = -61+13.4*u*u-16*u
    return d + 1.53*sin(x*.69) + .71*sin(x*1.6)


def near_bank(x,t):
    rise = min(1,max(0,t/6))
    ridges = .31*sin(.62*x-.26*t) + .19*cos(.88*x+.17*t) + .08*sin(1.4*x+.63*t)
    # Let the rise level out beneath the bottom edge of the portrait framing.
    depth = shore(x)-t
    relief = min(1,max(0,(depth-near_edge)/9))
    z = waterline + min(.33,.124*t) + (.41+ridges*relief)*rise
    return xyz(x,depth,z)


def inlet(i,j):
    x = (i/135-1)*extent
    return near_bank(x,(shore(x)-near_edge)*(1-j/84))


near = grid_mesh('Headland',270,88,inlet,'Moss bed')
near.data.materials.append(material('Shingle'))
for f in near.data.polygons:
    if f.center.z < waterline+.38:
        f.material_index = 1

# Broad slabs set low into the bank, and a few scattered offshore stones.
rng.seed(421)
for x,t,r in [(-.84,24,1.99),(-.68,13,1.67),(-.47,27,2.08),(-.78,7,1.16),
              (-.3,-2,1.29),(.12,1,1.12),(.36,16,1.35),(.71,-1.1,1.22),
              (.94,10,1.94),(.89,26,2.22),(.12,32,2.28),(-.21,32,1.21)]:
    a = x*extent
    if shore(a)-t < near_edge+2:
        continue
    rock(near_bank(a,t)-up*(r*.15),(r,r*1.28,r*.66))
    for k in range(3):
        b = a + rand(-1,1)*r
        f = t + rand(-2.4,2.4)
        s = r*rand(.25,.71)
        rock(near_bank(b,f)-up*.09,(s,s*1.17,s*.59))
for i in range(30):
    a = rand(-extent,extent)
    r = rand(.17,.66)
    rock(xyz(a,shore(a)+rand(.13,6),waterline-.082),(r,r*1.18,r*.57))
for a,d,r in [(-.18,8,.62),(-.13,9,.31),(.25,4,.38),(.67,4.8,.74),(.72,5.1,.32)]:
    x = a*extent
    rock(xyz(x,shore(x)+d,waterline-.125),(r,r*1.19,r*.59))
pine(near_bank(-.88*extent,10.3),6.76,1.52,True)
for a,t,h in [(-.88,10.3,5.93),(-.79,12,5.05),(-.71,14,4.51),(-.69,12,2.77)]:
    pine(near_bank(a*extent,t),h,1.37)

# Low meadow and the taller sedges along the inlet.
rng.seed(1132)
for i in range(round(extent*923)):
    a = rand(-extent,extent)
    t = rand(1,shore(a)-near_edge)
    sedge(near_bank(a,t),rand(.11,.34))
groundcover.flush('Ground cover')
for i in range(round(extent*64)):
    a = rand(-extent,extent)
    t = rand(1,shore(a)-near_edge)
    h = rand(.34,.78)+.16*sin(a+t*.41)
    tuft(near_bank(a,t)-up*.077,h,.89,47,1 if i%16==0 else 0)
for a,n in [(-.67,11),(-.53,13),(-.34,9),(-.07,6),(.36,15),(.46,10),(.84,14)]:
    for i in range(n):
        x = a*extent + rand(-.66,.66)
        p = near_bank(x,rand(-.29,2))
        h = rand(1.18,2.47)
        tip = p + xyz(rand(-.06,.31),rand(-.39,.39),h)
        rod(p,tip,.022,'Reed',.012,6)
        rod(tip-up*.18,tip+up*.064,.041,'Warm oak',.021,7)
        if i%2==0:
            tuft(p,.91*h,.61,42)

# Willowherb flower spikes, tucked in the pockets between the glacial stones.
bloom = Batch([foliage('Willowherb '+c,c) for c in
               ('435c22','74883b','9caa50','db577f','f691a1','ffd2c4')])


def willowherb(p,h):
    sway = xyz(rand(-.39,.44),rand(-.32,.32),0)*h
    stem = xyz(.011*h,0,0)
    root = p
    for j in range(12):
        f = (j+1)/12
        q = p + up*h*f + sway*(f*f)
        bloom.face([root-stem,root+stem,q+stem,q-stem],0)
        root = q
        a = 2.4*j + sway.x*8
        direction = Vector((cos(a),sin(a),.45))
        if j<8:
            bloom.leaf(q,q+direction*h*(.38-.204*f),.06*h,a+1.57,choose([0,1,2]),.044*h)
        else:
            bud = q + direction*.041*h
            r = (.076 if j<11 else .047)*h
            for k in range(4):
                angle = a+k*pi/2
                end = bud + xyz(cos(angle),.29,sin(angle))*r
                bloom.leaf(bud,end,r*.43,-angle-yaw,choose([3,3,4,4,5]),.014)
            bloom.leaf(q,q+up*r*.29,r*.31,-yaw,5)


for a,t,h in [(-.78,15,1.41),(-.86,31,1.88),(-.45,12,1.48),(-.58,39,1.56),
              (-.23,9,.94),(-.24,23,1.26),(.09,15,.85),(.58,9,1.09),(.78,21,1.44),
              (-.71,56,1.93),(-.57,48,1.96),(.54,26,1.21)]:
    for i in range(28):
        x = a*extent+rand(-1.41,1.41)
        depth = t+rand(-4.76,4.76)
        if shore(x)-depth > near_edge:
            willowherb(near_bank(x,depth)-up*.06,h*rand(.51,1.32))
bloom.flush('Heather')
