"""Lakeside power station. Executed with the modelling helpers from landscapes.py."""
from math import radians
from hillside import aim_camera, lighting, key, moments, foliage, color

# Both crops use the same plant and shoreline. Leave room at the sides for
# landscape travel, and carry the inlet below the portrait frame.
distance, elevation = 177.,16.4
tilt = radians(elevation)
aim_camera(xyz(0,-distance*cos(tilt),4.16+distance*sin(tilt)),elevation,distance+83)
# The elevated eye sees just past the left ridge on a full landscape tilt.
sc.objects['Sky'].data.transform(Matrix.Scale(1.045,4,xyz(1,0,0)))
# The hills of the river valley at the end of this script take the place of the plain ridges.
for i in range(5):
    bpy.data.objects.remove(sc.objects[f'Valley {i}'])
extent = 28.2
near_edge = -80.
waterline = -1.14

surface('Cast stone', 'e5ded2', .71, texture=('afa69e', (5.6, 5.6, .69), .009))
surface('Oxide paint','b64d34',.62,texture=('90382b',(7,7,3),.011))
surface('Signal ochre','f3ae36',.42,.2)
surface('Cooling green','28787a',.4,.27)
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
lake.nodes['Principled BSDF'].inputs['Roughness'].default_value = .045
lake.nodes['Bump'].inputs['Distance'].default_value = .022
for node in lake.nodes:
    if node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('123744')
        node.color_ramp.elements[1].color = color('32786d')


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
    falloff = mathnode(nt,'POWER',axes.outputs['X'],1.51)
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
            lift = 1.83*t + .21*sin(2.69*t) + .37*k*t
            wave = .14*sin(9*t+k+x) + .09*cos(21*t+2.7*k-x)
            cloud = .62 + .14*sin(25*t+3*a+k) + .08*cos(38*t-4*a)
            width = cloud * (.87+.66*t) * (1-.98*t**9)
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
    # The high-visibility rings follow the flare of the concrete shell.
    # Colour the uppermost course rather than the drifting vapour above it.
    for lo,hi in ((.902,.915),(.938,.99)):
        grid_mesh('Painted crown',64,2,lambda u,v:point(lo+(hi-lo)*v/2,u*pi/32,.013),'Oxide paint')
    for t in (0,1):
        def lip(i,j):
            radius, z = ((0,-.055),(.035,-.047),(.049,.032),(.031,.063),
                         (-.046,.063),(-.084,.031),(-.084,-.052))[j]
            return point(t,i*pi/48,radius) + up*z
        grid_mesh('Shell rim',96,6,lip,'Cast stone')
    grid_mesh('Cooling throat',64,5,lambda u,v:point(1-v*.085,u*pi/32,-.082),'Concrete')
    rod(xyz(x,d,h*.54),xyz(x,d,h*.57),r*.63,'Basalt',n=48)
    plume(x,d,h,r*.72)
    for i in range(12):
        a = i*pi/6
        footlight = xyz(x+cos(a)*(r+.124),d+sin(a)*(r+.124),.078)
        rod(footlight,footlight+up*.211,.047,'Blue steel',n=6)
        rod(footlight+up*.211,footlight+up*.262,.05,'Light',n=6)
    for sign in (-1,1):
        p = xyz(x+sign*r*.58,d-r*1.25,.29)
        target = xyz(x+sign*r*.31,d-r*.58,h*.69)
        lamp('Shell wash',p,52,.76,'fed5a9',target)
        ball(point(1,pi*(.75+.5*sign))+up*.086,(.027,.027,.037),'Ruby lamp')


shells = [(-7.48,10.2,5.32,2.27),(-.25,18.4,6.63,2.72)]
for spec in shells:
    tower(*spec)

# Separate the silvery shells against the pasture with a concrete ring
# and a low return gallery. The two runs end behind the main roof.
group('09  •  Service court')
for x,d,h,r in shells:
    rod(xyz(x,d,-.05),xyz(x,d,.016),r+.653,'Slate',n=64)
    rod(xyz(x,d,.012),xyz(x,d,.035),r+.518,'Concrete',n=64)


def arcade(x0,d0,x1,d1):
    a,b = xyz(x0,d0,0),xyz(x1,d1,0)
    n = max(2,round((b-a).length/1.54))
    side = (b-a).normalized().cross(up)
    for i in range(n+1):
        p = a.lerp(b,i/n)
        for s in (-1,1):
            shoe = p+side*s*.381
            rod(shoe-up*.093,shoe+up*.848,.069,'Concrete',n=6)
        rod(p-side*.512+up*.838,p+side*.512+up*.838,.064,'Slate',n=6)
    for s in (-1,1):
        offset = side*s*.214+up*1.066
        rod(a+offset,b+offset,.188,'Cooling green' if s==1 else 'Aluminium',n=12)
        for i in range(n+1):
            p = a.lerp(b,i/n)+offset
            rod(p,p+(b-a).normalized()*.057,.217,'Concrete',n=12)


arcade(-5.6,9.04,-2.62,6.11)
arcade(-.25,15.42,-.25,6.16)
slab(-.25,15.27,.729,1.626,1.13,1.43,'Sage panels')
slab(-.25,15.27,1.492,1.73,1.24,.116,'Patina')
slab(.15,9.76,-.036,7.68,6.43,.139,'Concrete')
slab(2.02,10.6,.721,2.75,3.46,1.411,'Sage panels')
slab(2.02,10.6,1.46,2.9,3.61,.121,'Patina')
for i in range(7):
    slab(1.084+.302*i,8.853,1.06,.21,.095,.473,'Blue glass' if i%3==0 else 'Window light',0)
for d in (9.68,10.64,11.6):
    rod(xyz(2.38,d,1.48),xyz(2.38,d,1.68),.41,'Aluminium',n=16)
    rod(xyz(2.38,d,1.68),xyz(2.38,d,1.71),.355,'Slate',n=16)
for x in (-2.63,3.59):
    for d in (7.22,12.17):
        rod(xyz(x,d,.018),xyz(x,d,1.51),.029,'Slate',n=6)
        slab(x,d,1.51,.21,.206,.107,'Light')
        lamp('Courtyard',xyz(x,d,1.44),4.8,.29,'ffd499')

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
rod(base+up*2.74,base+up*2.887,r+.047,'Cooling green',n=64)
ball(cap(0,pi/2)+up*.31,(.032,.032,.043),'Ruby lamp')
lamp('Dome wash',base+xyz(1,-2.6,.35),32,.61,'ffc680',base+xyz(.7,-1.4,3))

# Warm sidelight from the low western sky, kept out of the lake's reflections.
rim = lamp('Sunset rim',xyz(17.2,11.8,8.2),0,7.6,'ff9550',xyz(0,8,4))
rim.visible_glossy = False
for frame, phase in moments:
    key(rim.data,'energy',{'evening':2750,'dusk':230}.get(phase,0),frame)

group('09  •  Turbine gallery')
# Set the glazing back from the limestone piers and the wide roof eave.
slab(-.045,3.34,-.049,9.94,6.699,.16,'Concrete')
for i in range(12):
    slab(-3.68+.676*i,.21,.035,.632,.036,.008,'Pale enamel',0)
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
# Glazed roof monitor between the shallow ribs of the gallery.
slab(.12,2.06,2.459,6.43,1.18,.285,'Cooling green')
for i in range(11):
    slab(-2.773+i*.578,1.454,2.46,.519,.031,.194,'Window light' if i%3 else 'Blue glass',0)
slab(.12,2.06,2.626,6.61,1.32,.076,'Patina')
slab(.12,.431,2.008,7.94,.096,.087,'Signal ochre')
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
# An access road runs between the trees and the cooling tower to the
# terrace. Both bends lead around the concrete apron at the foot.
surface('River gravel','b8a891',.84,texture=('837562',(10,10,8),.013))
lane = []
for controls in (((-4.76,2.58),(-7.07,2.6),(-6.05,4.56),(-8.82,6.24)),
                 ((-8.82,6.24),(-13.67,9.17),(-11.84,13.93),(-8.63,15.63)),
                 ((-8.63,15.63),(-6.67,16.67),(-6.65,21.82),(-9.58,23.96))):
    points = [xyz(x,d,.011) for x,d in controls]
    for i in range(25):
        t = i/25
        a,b,c,d = points
        lane.append(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3)


def drive(i,j):
    side = (lane[min(i+1,len(lane)-1)]-lane[max(0,i-1)]).cross(up).normalized()
    return lane[i]+side*(j-.5)*1.08


grid_mesh('Road bed',len(lane)-1,1,drive,'River gravel')
for i in range(6,len(lane),13):
    p = drive(i,0)
    rod(p,p+up*.732,.021,'Slate',n=6)
    rod(p+up*.732,p+up*.804,.053,'Light',n=8)
    lamp('Road marker',p+up*.679,2.15,.168,'ffce97')

# Loose copses of pines leave the view into the valley open.
state = rng.getstate()
rng.seed(88)
for a,d,h in [(-29,21,3.1),(-27.6,18.6,3.5),(-26.4,21.8,2.7),(-25.2,19.9,3.3),(-13.6,21.4,2.5),(-12.4,22.6,2.9),
              (17.9,21.8,2.6),(19.1,20.4,3.1),(20.4,22.3,2.7),(28.6,19.3,3.2),(29.5,21.7,2.8)]:
    pine(xyz(a,d,-.2),h,1.6)
rng.setstate(state)
# As many draws as the forest that stood here, which leaves the trees round the plant as they were.
rng.getrandbits(32*5520589)
for sign in (-1,1):
    for i in range(32):
        a,d = sign*rand(9.2,extent-.21),rand(.47,12.5)
        if not clearing(a,d):
            p = xyz(a,d,-.06)
            if a<0 and any((q-p).length<.86 for q in lane):
                p -= xyz(1.79,0,0)
            pine(p,rand(1.85,4.91),1.41)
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
    d = -49 + 24*exp(-((x+12)/6.8)**2) + 16*exp(-((x-12)/5.8)**2)
    return d + 1.44*sin(x*.69) + .72*sin(x*1.6) + .264*cos(x*3.1)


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


def landing_clear(x,t):
    # Leave a way to the little landing from the left bank.
    return abs(x+9.1+.26*t)<1.02 and t<8


for a,t,h in [(-11.71,5.2,5.56),(-13.12,3.47,3.97),(11.23,7.68,5.66),
              (13.44,4.46,4.),(8.86,8.14,2.45)]:
    pine(near_bank(a,t)-up*.14,h,1.52)
leaves.flush('Birch canopy')
leaves.palette = [foliage('Lakeside '+tone,tone) for tone in
                  ('ae581f','bd812e','e49822','f3b752','986820')]
for a,t,h in [(-10.1,3.77,3.36),(-7.12,6.1,3.78),(-6.31,6.61,2.6),
              (8.67,4.17,4.22),(9.58,5.09,3.29)]:
    birch(near_bank(a,t)-up*.054,h,1.4)
for a,t,h in [(-14.44,12.,3.13),(-12.5,7.34,2.61),(10.83,9.44,3.04),(13.52,6.23,4.13)]:
    birch(xyz(a,t,-.096),h,1.57)

# Low meadow and the taller sedges along the inlet.
rng.seed(1132)
for i in range(round(extent*923)):
    a = rand(-extent,extent)
    t = rand(1,shore(a)-near_edge)
    if not landing_clear(a,t):
        sedge(near_bank(a,t),rand(.11,.34))
groundcover.flush('Ground cover')
for i in range(round(extent*64)):
    a = rand(-extent,extent)
    t = rand(1,shore(a)-near_edge)
    h = rand(.34,.78)+.16*sin(a+t*.41)
    if not landing_clear(a,t):
        tuft(near_bank(a,t)-up*.077,h,.89,47,1 if i%16==0 else 0)
tussock.flush('Heather')
# The tall sedges rise beyond the outline of the bank. Keep them with
# the lakeside trees so the 3D terrain does not clip them at the waterline.
for a,n in [(-.67,11),(-.53,13),(-.34,9),(-.07,6),(.36,15),(.46,10),(.84,14)]:
    for i in range(n):
        x = a*extent + rand(-.66,.66)
        depth = rand(-.29,2)
        if landing_clear(x,depth):
            continue
        p = near_bank(x,depth)
        h = rand(1.18,2.47)
        tip = p + xyz(rand(-.06,.31),rand(-.39,.39),h)
        rod(p,tip,.022,'Reed',.012,6)
        rod(tip-up*.18,tip+up*.064,.041,'Warm oak',.021,7)
        if i%2==0:
            tuft(p,.91*h,.61,42)
tussock.flush('Bank scrub • sedges')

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
        if shore(x)-depth > near_edge and not landing_clear(x,depth):
            willowherb(near_bank(x,depth)-up*.06,h*rand(.51,1.32))
bloom.flush('Heather')


# A larch landing on the near side of the reservoir. The deck and
# gunwales run on the same axes, about half a metre above the waves.
group('12  •  Autumn landing')
surface('Honey larch','c89554',texture=('905434',(3,13,4),.017))
surface('Old pile','6e4937',texture=('422f28',(9,9,1),.027))
surface('Hull red','ba3226',.31,.06)
surface('Fender','282e37',.61)
azimuth = -.53
start = xyz(-9.24,-32.05,waterline)
deck_x, deck_d = xyz(cos(azimuth),sin(azimuth),0), xyz(-sin(azimuth),cos(azimuth),0)


def quay(x,d,z):
    return start+deck_x*x+deck_d*d+up*z


def board(x,d,z,w,l,h,tone,edge=0):
    box(quay(x,d,z),(w,l,h),tone,edge,azimuth-yaw)


for side in (-1,1):
    board(.466*side,5.22,.366,.134,10.65,.206,'Old pile')
for i in range(55):
    board(0,i*.193,.512,1.43,.18,.089,'Honey larch' if i%4 else 'Warm oak',.007)
for i in range(11):
    board(-.88,10.65+.194*i,.512,3.22,.18,.089,'Warm oak' if i%3 else 'Honey larch',.007)
for x in (-2.29,.534):
    board(x,11.51,.362,.134,2.22,.206,'Old pile')
for d in (1.12,3.45,5.78,8.11,10.49,12.62):
    for x in ((-2.396,.63) if d>10.3 else (-.65,.65)):
        rod(quay(x,d,-.24),quay(x,d,.829),.101,'Old pile',.097,n=10)
        rod(quay(x,d,.793),quay(x,d,.838),.11,'Aluminium',n=10)
        if x<-.5 and d>3.3:
            rod(quay(x,d,.833),quay(x,d,.922),.071,'Light',n=8)
            lamp('Landing lantern',quay(x,d,.97),3.25,.155,'ffc270')
for x,d in ((.65,8.11),(.63,10.49)):
    rod(quay(x,d,.838),quay(x,d,1.433),.041,'Old pile',n=8)
    rod(quay(x,d,1.433),quay(x,d,1.595),.094,'Hall lights',n=8)
    rod(quay(x,d,1.595),quay(x,d,1.641),.141,'Patina',.074,n=8)
    lamp('Mooring lantern',quay(x,d,1.487),5.2,.162,'ffb964')
for d in (3.45,5.78):
    rod(quay(-.65,d,.734),quay(-.65,d+1.165,.599),.023,'Reed',n=5)
    rod(quay(-.65,d+1.165,.599),quay(-.65,d+2.33,.734),.023,'Reed',n=5)

# A clinker-built skiff, with the bow tethered to the last pile.
def skiff(i,side,z):
    t = i/24
    w = sin(.49+2.64*t)**.76
    return quay(1.608+side*w*(.403+.157*z),6.62+3.195*t+.09*z,
                -.143+.536*z+(.031+.16*t**4)*z)


for side in (-1,1):
    for low,high,tone in ((0,.24,'Blue steel'),(.24,.843,'Hull red'),
                          (.843,.921,'Pale enamel'),(.921,1.,'Hull red')):
        grid_mesh('Gunwale',24,1,lambda i,j:skiff(i,side,low+j*(high-low)),tone)
    for i in range(24):
        rod(skiff(i,side,1.),skiff(i+1,side,1.),.034,'Honey larch',n=5)
for i in (0,24):
    mesh('Transom',[skiff(i,s,z) for s,z in ((-1,0),(1,0),(1,1),(-1,1))],[(0,1,2,3)],'Hull red')
grid_mesh('Floorboards',24,1,lambda i,j:skiff(i,2*j-1,.46),'Old pile')
for d,w in ((7.14,.84),(8.21,1.01),(9.21,.76)):
    board(1.608,d,.315,w,.231,.068,'Honey larch',.011)
board(1.608,6.55,.298,.212,.219,.531,'Fender',.045)
board(1.608,6.49,.531,.339,.317,.229,'Blue steel',.057)
for x,s in ((1.49,1),(1.73,-1)):
    rod(quay(x+s*.127,7.22,.371),quay(x-s*.083,9.18,.409),.024,'Reed',n=6)
    board(x+s*.109,7.476,.382,.117,.562,.052,'Honey larch',.019)
for i,d in ((0,5.78),(24,10.49)):
    rod(skiff(i,-1,1),quay(.63,d,.725),.019,'Reed',n=6)


group('13  •  River valley')
# Behind the terrace of the plant the land falls into the valley of the river, and all of that is painted
# on the sky. p and v are frame metres right of and above the middle of the portrait picture.
import backdrop as bd
from bisect import bisect
from random import Random
from city_kit import city_parts
from civic import lathe, rings
land=Random(1978)
bd.air(dawn='c0a6ae',day='a0c0dd',evening='bda5a8',dusk='75668b',night='24335e')
lens=bd.Lens()
mist,low_sky=(31.,.03,46.,.2),.12
# The valley floor is a plane seen from 200 m above it. Its horizon is far above the picture, because the
# land climbs towards the hills.
height,zoom,vanish,centre=200.,70.,10.,2.
crest=((-30,5.3),(-22,5.),(-15,4.75),(-9,4.45),(-4,4.2),(0,4.),(4,3.85),(7,3.95),(10,4.15),(14,4.4),(19,4.8),(24,5.),(30,5.1))


def ease(points,p):
    k=min(len(points)-1,max(1,bisect([a for a,_ in points],p)))
    (a,b),(c,e)=points[k-1],points[k]
    t=min(1,max(0,(p-a)/(c-a)))
    return b+(e-b)*t*t*(3-2*t)


def valley(p,v,lift=0.):
    """Ground of the valley at p and v, as x, d, z and the model size of a real metre."""
    s=max(-.2,(v-1.)/(ease(crest,p)-1.))
    d=30+15*min(1.,s)+9*max(0.,s-1)
    m=(vanish-v)/height
    fold=.14*sin(.61*p+3.1*s+.8)+.08*sin(1.5*p-4.4*s+2.3)+.03*sin(3.9*p+8*s)
    fold*=min(1.,max(.15,(abs(p-5.5)-3.)/5.))
    v+=fold*sin(pi*min(1.,max(0.,s)))**.7-max(0.,s-1)*9
    x,z=lens.at(p,.5-v/lens.rise,d)
    m/=lens.scale(d,z)
    return x,d,z+lift*m,m


def acre(a,b):
    """p and v of a place in the valley, a metres right and b metres away."""
    return centre+a*zoom/b,vanish-height*zoom/b


def metres(p,v):
    b=height*zoom/(vanish-v)
    return (p-centre)*b/zoom,b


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
    """A soft line through points in metres."""
    return [tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e))
            for a,b,c,e in zip(points[:1]+points,points,points[1:],points[2:]+points[-1:]) for t in (k/steps for k in range(steps))]


def ribbon(name,path,width,mat,lift,sides=2):
    """A road or a river of so many metres along a path."""
    vs=[]
    for i,(a,b) in enumerate(path):
        (e,f),(g,h)=path[max(0,i-1)],path[min(len(path)-1,i+1)]
        n=max(1e-6,((g-e)**2+(h-f)**2)**.5)
        w=width(i/(len(path)-1)) if callable(width) else width
        for k in range(sides+1):
            t=(k/sides-.5)*w
            vs.append(xyz(*valley(*acre(a+(h-f)/n*t,b-(g-e)/n*t),lift)[:3]))
    m=sides+1
    ob=mesh('Valley • '+name,vs,[(i,i+1,i+m+1,i+m) for i in range(len(vs)-m) if i%m<sides],mat,True)
    ob.visible_shadow=False
    return ob


# The ground goes on far below the edge of the terrace, for the tabs that look over it.
sheet=Batch([matter('8b9b52',grain=.9)])
lay(sheet,0,480,90,lambda a,b: xyz(*valley(-33+66*a,-1.6+(ease(crest,-33+66*a)+1.6)*(b*1.045)**.75 if b else -9.5)[:3]))
smooth('Talweg',sheet)

# Upstream the river comes round a town and runs under an old stone bridge.
river=curve([metres(p,v) for p,v in ((6.6,.4),(6.1,1.2),(5.35,2.),(4.95,2.7),(5.6,3.18),(7.8,3.46),(10.8,3.6),(14.2,3.76),(17.2,3.98),(16.8,4.2),(13.6,4.24))])


def off_river(a,b,gap=44.):
    return all((a-c)**2+(b-e)**2>gap*gap for c,e in river)


# Stubble, sunflowers, meadows and plough between hedges.
crops=('dcb558','e6c67c','93a84c','7a9843','55763a','c9a640','9b744c','a9ab58')
fields=Batch([matter(tone,grain=2.2) for tone in crops])
hedges=[]


def corner(i,j):
    b=(1610,1690,1780,1880,1990,2110,2240,2380,2530,2700)[j]
    return 104*i+.13*(b-2000)+21*sin(2.3*i+1.6*j),b+26*sin(1.2*i+.9*j)


def parcel(quad,strips,turned):
    (a,b),(c,e),(f,g),(h,i)=quad
    last=None
    for k in range(strips):
        last=tone=land.choice([t for t in (0,0,1,1,2,2,3,3,4,5,6,7) if t!=last])
        def vertex(u,w):
            t=(k+.03+.94*u)/strips
            u,w=(w,t) if turned else (t,w)
            u,w=.02+.96*u,.03+.94*w
            p,v=acre((a*(1-u)+c*u)*(1-w)+(h*(1-u)+f*u)*w,(b*(1-u)+e*u)*(1-w)+(i*(1-u)+g*u)*w)
            return xyz(*valley(p,min(v,ease(crest,p)),1.9 if tone in (4,5) else .6)[:3])
        lay(fields,tone,4,12,vertex)


def in_town(p,v,edge=1.):
    return ((p-8.7)/2.6)**2+((v-2.78)/.52)**2<edge*edge


for j in range(9):
    for i in range(-8,8):
        quad=[corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)]
        middle=[sum(q[k] for q in quad)/4 for k in (0,1)]
        if abs(acre(*middle)[0])>28 or not off_river(*middle,75.) or in_town(*acre(*middle)): continue
        parcel(quad,land.randint(1,4),land.random()<.4)
        hedges.append((quad[0],quad[1]))
        if land.random()<.6: hedges.append((quad[0],quad[3]))
smooth('Champs',fields)
ribbon('Fleuve',river,lambda t: 66-14*t,bd._open_sea(30.,46.,(.02,.2),low_sky,'3d6f86',.55,lens,0.),1.,6)


# Hedges, copses and poplars. Crowns are lumps of a few faces, with their own light and shade.
leaf_tones=('4a6532','5f7b38','7d9446','3b5531','95903f')
groves=Batch([matter(tone,grain=3.4) for tone in leaf_tones])
def lump(x,d,z,r,h,tone):
    k=len(groves.vs)
    for a in range(5):
        w=pi*(a/4-.5)
        for b in range(7):
            c=b*2*pi/7+.4*a
            g=land.uniform(.82,1.14)
            groves.vs.append(xyz(x+r*g*cos(w)*cos(c),d+r*g*cos(w)*sin(c),z+h*sin(w)*(g if 0<a<4 else 1)))
    for a in range(4):
        for b in range(7):
            i,j=k+7*a+b,k+7*a+(b+1)%7
            groves.fs.append((i,j,j+7,i+7))
            groves.ids.append(tone)


def tree_at(p,v,tall,girth,tone=None,low=.18,lumps=2):
    """A tree or a bush of so many real metres."""
    x,d,z,m=valley(p,v)
    for n in range(lumps):
        r=girth*m/2*(1 if n==0 else land.uniform(.55,.8))
        h=tall*m*(1-low)/2*(1 if n==0 else land.uniform(.6,.85))
        lump(x+(land.uniform(-.7,.7)*girth*m/2 if n else 0),d-.2*r*n,z+low*tall*m+h,r,h,
             land.choice((0,0,1,1,2)) if tone is None else tone)


for (a,b),(c,e) in hedges:
    n=round(((c-a)**2+(.4*(e-b))**2)**.5/5.5)
    keep=land.uniform(.5,1.)
    for k in range(n):
        t=(k+land.random())/n
        x,y=a+(c-a)*t,b+(e-b)*t
        p,v=acre(x,y)
        if v>ease(crest,p)-.03 or in_town(p,v) or not off_river(x,y) or land.random()>keep: continue
        big=land.random()<.2
        tree_at(p,v,land.uniform(9,14) if big else land.uniform(3,5.5),land.uniform(8,11) if big else land.uniform(5,8),
                None,.2 if big else 0.,2 if big else 1)
# Poplars stand along the bank.
for i,(a,b) in enumerate(river):
    if not 22<i<92 or sin(.9*i)+.8*sin(.37*i+1.)<-.25: continue
    (e,f),(g,h)=river[i-1],river[i+1]
    n=((g-e)**2+(h-f)**2)**.5
    for side in ((-1,) if i<52 else (-1,1)):
        p,v=acre(a+(h-f)/n*41*side,b-(g-e)/n*41*side)
        if in_town(p,v,1.05): continue
        tree_at(p,v,land.uniform(19,25),land.uniform(5.5,7),land.choice((1,1,2)),.06,1)
# Woods on the edge of the valley, thick and thin.
for k in range(1400):
    p=land.uniform(-27,27)
    top=ease(crest,p)
    if sin(.8*p+.4)+.7*sin(2.1*p+2.4)<.1: continue
    v=top-abs(land.gauss(0,.12))
    if off_river(*metres(p,v),50.): tree_at(p,v,land.uniform(10,16),land.uniform(8,13),land.choice((0,0,3,3,1)),.08,1)
smooth('Haies et bosquets',groves)

surface('Fenêtres','4b453d',.4)
surface('Réverbères','55564f',.6)
for name,tone,glow in (('Fenêtres','ffb765',dict(night=3.2,dusk=2.8,dawn=1.2,evening=.7,day=0.)),
                       ('Réverbères','ffc27a',dict(night=6.,dusk=4.8,dawn=1.4,evening=.3,day=0.))):
    bs=material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=color(tone)
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow[phase],f)


def house(b,at,p,q,w,l,eave,ridge,turn=0.,wall='efe3cd',roof='6d7480',lit=0,hip=0.):
    """A house in real metres, p to the right of `at` and q behind it. The ridge runs along w."""
    x,d,z,m=at
    c,s=cos(turn),sin(turn)
    def corner(u,v,h): return x+(p+u*c-v*s)*m,d+(q+u*s+v*c)*m,z+h*m
    def loop(a,e,h): return [corner(i*a/2,j*e/2,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    rings(b,[loop(w,l,-4.),loop(w,l,eave)],wall)
    e=loop(w+1.,l+1.2,eave-.3)
    r=[corner(-w/2-.5+hip,0,ridge),corner(w/2+.5-hip,0,ridge)]
    b.face([e[0],e[1],r[1],r[0]],roof)
    b.face([e[2],e[3],r[0],r[1]],roof)
    for i,j,o,side in ((1,2,1,1),(3,0,0,-1)):
        if hip: b.face([e[i],e[j],r[o]],roof)
        else: b.face([corner(side*w/2,-side*l/2,eave),corner(side*w/2,side*l/2,eave),corner(side*w/2,0,ridge-.2)],wall)
    for j in range(lit):
        # On the side that faces the viewer, which is the gable of a house that stands end on.
        a=((j+.5)/lit-.5)*(l if turn>.8 else w)*.8
        low,high=.34*eave,min(.34*eave+1.9,eave-.3)
        wall_at=(lambda u,h: corner(-w/2-.1,-u,h)) if turn>.8 else (lambda u,h: corner(u,-l/2-.1,h))
        b.face([wall_at(a+u,h) for u,h in ((-.85,low),(.85,low),(.85,high),(-.85,high))],'Fenêtres')


def stand(parts,name,p,v,size,turn=0.,sink=.1,**options):
    x,d,z,_=valley(p,v)
    options.setdefault('haze',bd.mix((mist[1],),(mist[3],),min(1,max(0,(d-31)/15))**.75)[0])
    return bd.put(parts,name,x,d,z-sink*size,turn,paint=True,sky=low_sky,scale=size/lens.scale(d,z),**options)


# The old town between the river and the plant: tufa walls, slate and tiles round a church.
b=city_parts()
sites=[]
for k in range(2600):
    r,t=land.random()**.55,land.uniform(0,2*pi)
    p,v=8.7+2.45*r*cos(t),2.78+.44*r*sin(t)
    if abs(p-8.1)<.5 and -.17<v-2.72<.1 or not off_river(*metres(p,v),41.): continue
    if any(abs(p-q)<.37 and abs(v-w)<.095 for q,w in sites): continue
    sites.append((p,v))
    house(b,valley(p,v),0,0,land.uniform(10,15),land.uniform(8,10),land.uniform(5.5,8.5),land.uniform(11.,14.5),
          land.choice((-.4,-.15,.25,1.2,1.35)),land.choice(('f3e9d6','ece0c8','f7f1e2','e6d3b0','dcc9a6')),
          land.choice(('5f6977','6d7683','59616e','a2593f','8f4f3a','78828d')),land.randint(1,3))
bd.veil(b,.07,0.,low_sky).draw('Valley • Ville',0,0,0)
stand(bd.church(1.85,wall='cream',roof='slate',cap='slate',head='spire',slim=1.),'Église',8.1,2.64,1.,.55,haze=.06,flood=.4)
for p,v in sites:
    if land.random()<.6: tree_at(p+land.choice((-1,1))*land.uniform(.2,.34),v+land.uniform(-.04,.06),land.uniform(6,10),land.uniform(5.5,8))
smooth('Jardins',groves)

# The stone bridge carries the road from the town to the chateau.
x,d,z,m=valley(4.98,2.62)
bd.put(bd.bridge(112*m,11.5*m,kind='stone',spans=6,width=9*m,stone='cdb48c'),'Pont de pierre',x,d,z,.05,haze=.06,paint=True,sky=low_sky)

# A chateau with round towers on a wooded spur.
def foot(v): return .5-v/lens.rise
eperon=bd.hills('Éperon',[(-30,0.),(-1.2,0.),(.6,.22),(2.1,.72),(3.2,.86),(4.2,.62),(5.3,.12),(6.2,0.),(30,0.)],
                d=47,foot=foot(3.42),haze=.13,woods=('4c6340','6b7f49'),seed=5,spread=1.6,canopy=.05,skirt=lambda u: .9 if -1.<u<6. else 0.)
for k in range(230):
    u,t=land.gauss(2.9,1.1),land.uniform(.04,.85)
    if not -.4<u<5.2 or abs(u-3.1)<.75 and t<.22: continue
    x,d,z=eperon.slope(u,t)
    r=land.uniform(.1,.17)
    lump(x,d-.1,z+.7*r,r,r*land.uniform(.9,1.3),land.choice((0,0,1,3,3)))
smooth('Parc du château',groves)
x,d,z=eperon.crest(3.1)
bd.put(bd.castle(1.6,2.1,wall='cream',roof='slate',towers=4,keep=True),'Château',x,d,z-.2,-.18,haze=.08,flood=.5,paint=True,sky=low_sky)

# Wooded hills in four planes. They open towards the setting sun, where the river comes from.
cote=bd.hills('Côte',[(-30,1.5),(-22,1.75),(-17,1.35),(-12.5,1.55),(-8.4,.85),(-4.5,.62),(-1,.2),(2,.05),(8.4,.05),(10.6,.4),(13.6,.95),(17.5,.8),(22,1.3),(30,1.1)],
              d=54,foot=foot(3.95),haze=.2,woods=('43603f','6d8150'),seed=8,sky=.06,rugged=.5,canopy=.1,lights=(40,-26.,26.),extent=34.)
plateau=bd.hills('Plateau',[(-30,2.),(-24,1.75),(-19,2.35),(-14.5,2.05),(-10.5,1.5),(-6.6,1.15),(-3.4,.72),(0,.92),(2.6,.68),(4.8,.36),(7,.32),(9.2,.62),(11.8,1.3),(15.4,1.95),(19,1.6),(24,2.05),(30,1.8)],
         d=60,foot=foot(4.15),haze=.38,woods=('4a6552','6d8158'),seed=12,sky=.12,rugged=.5,canopy=.08,extent=34.)
morvan=bd.hills('Morvan',[(-30,2.3),(-23,2.6),(-17,2.2),(-12,2.35),(-8.8,1.5),(-7.2,.86),(-5.4,.8),(-2.6,1.45),(.6,1.62),(3.2,1.02),(5.2,.55),(7.1,.5),(9.4,1.05),(12.6,1.5),(16.6,1.9),(20.5,2.4),(25,2.2),(30,2.5)],
         d=65,foot=foot(4.25),haze=.56,seed=19,sky=.22,rugged=.45,canopy=.05,extent=34.)
bd.hills('Horizon',[(-30,2.5),(-20,2.65),(-14.5,2.75),(-10.5,2.15),(-7.5,.98),(-5.1,.92),(-1.,1.7),(2.4,1.42),(4.6,.62),(6.2,.44),(8.2,.78),(10.6,1.55),(14,1.95),(18,2.35),(24,2.6),(30,2.6)],
         d=70,foot=foot(4.35),haze=.72,seed=23,sky=.35,mist=.1,rugged=.35,extent=34.)

# A viaduct takes the railway across the side valley on the left, with a train on it.
x,d,z,m=valley(-7.4,3.22)
k=1/lens.scale(d,z)
b=city_parts()
long,tall,spans,deep=12.6*k,1.05*k,19,.26*k
pitch=long/spans
pier,r=.17*pitch,.415*pitch
spring=.9*tall-r
for i in range(spans):
    u=(i-(spans-1)/2)*pitch
    bow=[(u-r*cos(t*pi/8),spring+r*sin(t*pi/8)) for t in range(9)]
    for half in ([(u-pitch/2,-.5*tall),(u-r,-.5*tall),*bow[:5],(u,tall),(u-pitch/2,tall)],
                 [(u+r,-.5*tall),(u+pitch/2,-.5*tall),(u+pitch/2,tall),(u,tall),*bow[4:]]):
        b.face([(p,-deep/2,q) for p,q in half],'d3c0a0')
    for (p,q),(g,h) in zip([(u-r,-.5*tall)]+bow,bow+[(u+r,-.5*tall)]):
        b.face([(p,-deep/2,q),(p,deep/2,q),(g,deep/2,h),(g,-deep/2,h)],'b8a384')
b.block(0,0,1.015*tall,long,1.2*deep,.05*tall,'c4b191')
bd.veil(b,.13,0.,low_sky).draw('Valley • Viaduc',x,d,z-.1*k,.06)
b=city_parts()
for i in range(5):
    u=(-3.55+.7*i)*k
    b.block(u,0,1.15*k,.67*k,.16*k,.15*k,'e8e6e0')
    b.block(u,-.083*k,1.17*k,.6*k,.004*k,.045*k,'33475c')
    b.block(u,0,1.235*k,.66*k,.15*k,.025*k,'8a949e')
bd.veil(b,.12,0.,low_sky).draw('Valley • TER',x,d,z-.1*k,.06)

# Two lines of pylons leave the switchyard, one up the hills on the left and one past the town.
def pylon(b,x,d,z,h):
    k=h/lens.scale(d,z)
    at=lambda u,t: (x+u*k,d,z+t*k)
    r=.0062*k
    for s in (-1,1):
        b.tube(at(.09*s,-.03),at(.028*s,.6),r,'46524f',n=3)
        b.tube(at(.028*s,.6),at(.01*s,1.),r,'46524f',n=3)
        for t,u in ((.62,.21),(.78,.15),(.92,.11)):
            b.tube(at(0,t+.03),at(u*s,t),r*.8,'46524f',n=3)
            b.tube(at(0,t-.02),at(u*s,t),r*.8,'46524f',n=3)
    for j in range(7):
        t,u=j*.09,(j+1)*.09
        w=[.09-.06*q/.6 for q in (t,u)]
        for s in (-1,1): b.tube(at(s*w[0],t),at(-s*w[1],u),r*.6,'46524f',n=3)
    return [at(s*u,t-.02) for t,u in ((.62,.21),(.78,.15)) for s in (-1,1)]+[at(0,1.)]


lines=([((3.4,1.35),2.05),((2.35,2.05),1.95),((-2.9,2.62),1.62),((-8.7,3.55),1.32),((-13.,4.12),1.08),((-16.6,4.5),.9),((-19.8,4.85),.76),((-22.6,5.),.66)],
       [((13.2,1.3),2.05),((11.75,2.05),1.9),((10.75,2.92),1.56),((9.75,3.36),1.32),((9.05,3.88),1.1)])
for n,line in enumerate(lines):
    b=city_parts()
    last=None
    stations=[(*valley(p,v)[:3],h) for (p,v),h in line]
    if n: stations+=[(*plateau.crest(9.15),.84),(*morvan.crest(9.9),.56)]
    for x,d,z,h in stations:
        ends=pylon(b,x,d,z,h)
        if last:
            for a,c in zip(last,ends):
                wire=[Vector(a).lerp(Vector(c),t/10)-up*(.5*h*t/10*(1-t/10)) for t in range(11)]
                for q,r in zip(wire,wire[1:]): b.tube(q,r,.0085,'5d6664',n=3)
        last=ends
    bd.veil(b,.12,0.,low_sky).draw('Valley • Ligne '+'AB'[n],0,0,0).visible_shadow=False

# The lock beside the weir, with its keeper's house and a barge that waits above it.
canal=curve([metres(p,v) for p,v in ((4.35,1.5),(3.98,1.95),(3.72,2.3),(3.75,2.65),(4.2,3.),(5.2,3.2))])
ribbon('Canal',canal,11.,bd._wet(mist,low_sky,'3d6f86'),1.2)
b=city_parts()
for p,v in ((3.82,2.16),(3.72,2.36)):
    x,d,z,m=valley(p,v)
    b.block(x,d,z+1.6*m,13*m,1.5*m,3.6*m,'4a4640')
    for s in (-1,1): b.block(x+s*5.6*m,d-.6*m,z+3.8*m,9*m,.7*m,.6*m,'efeae0')
house(b,valley(3.18,2.3),0,0,11,7,4.4,8.4,.1,'f2ead9','a2593f',2)
bd.veil(b,.05,0.,low_sky).draw('Valley • Écluse',0,0,0)
ribbon('Barrage',curve([metres(p,v) for p,v in ((4.05,2.27),(5.1,2.25),(6.25,2.2))],4),4.,matter('eef2f0'),2.)
x,d,z,m=valley(6.35,3.2)
b=city_parts()
rings(b,[[(u*38*m*s,w*5.4*m*s,h*m) for u,w in ((-.5,-.4),(-.46,-.5),(.44,-.5),(.5,-.2),(.5,.2),(.44,.5),(-.46,.5),(-.5,.4))] for h,s in ((-.4,.97),(2.,1.))],'2f3a40')
b.block(-2*m,0,2.4*m,25*m,4.4*m,1.*m,'b9533a')
b.block(-15.5*m,0,3.4*m,4.6*m,4.2*m,3.*m,'f0ebdf')
b.block(-15.5*m,-2.2*m,3.7*m,3.8*m,.1*m,1.2*m,'3a4a56')
b.block(16*m,0,2.4*m,3.6*m,3.6*m,1.1*m,'f0ebdf')
bd.veil(b,.05,0.,low_sky).draw('Valley • Péniche',x,d,z+.3*m,.12)

# Lamps in the streets, on the quay and at the lock.
b=city_parts()
for p,v in ([(8.6+land.gauss(0,1.05),2.74+land.gauss(0,.19)) for k in range(34)]+[(3.2,2.2),(3.95,2.05),(3.55,2.42),(6.6,2.6),(6.75,2.85),(6.9,3.05)]):
    x,d,z,m=valley(p,v)
    r=max(.5*m,.026/lens.scale(d,z))
    b.face([(x+i*r,d-.1,z+5.5*m+j*r) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'Réverbères')
b.draw('Valley • Lanternes',0,0,0).visible_shadow=False

group('13  •  Fields behind the plant')
surface('Blé coupé','d9b45c',.85,texture=('b48c45',(1.3,6.,3.),.03))
surface('Regain','a2a650',.86,texture=('5d7a36',(1.2,1.5,2.),.05))
surface('Terre de vigne','b8a47c',.88,texture=('917c56',(2.,3.,2.),.04))
surface('Gravier','bfb4a2',.85,texture=('978c7c',(7.,7.,6.),.02))
surface('Vigne','71893a',.72,texture=('45602b',(6.,6.,7.),.08))


# The edge of the terrace is uneven and falls away behind the last hedge.
def brink(i,j):
    x=(i/150-1)*woodland
    edge=25.+.7*sin(.43*x+1.2)+.45*sin(1.13*x)
    d=23.6+j*(edge-21.4)/12
    fall=max(0.,d-edge+.9)
    return xyz(x,d,-.012-(.03 if j==0 else 0)-.16*fall*fall)
grid_mesh('Field',300,12,brink,'Moss bed')


def plot(quad,mat,lift=.03,wave=.05):
    """A field between four corners, laid on the level ground."""
    (a,b),(c,e),(f,g),(h,i)=quad
    def vertex(j,k):
        u,w=j/16,k/10
        x=(a*(1-u)+c*u)*(1-w)+(h*(1-u)+f*u)*w
        d=(b*(1-u)+e*u)*(1-w)+(i*(1-u)+g*u)*w
        return xyz(x+wave*sin(1.9*d+w),d+wave*sin(1.3*x+3*u),lift-(.05 if j in (0,16) or k in (0,10) else 0))
    grid_mesh('Farm parcels',16,10,vertex,mat)


plot([(-26,13.4),(-12,12.9),(-10.9,18.2),(-24.8,20.3)],'Blé coupé')
plot([(-24.7,20.7),(-10.8,18.7),(-9.6,23.1),(-21,23.6)],'Regain')
plot([(-7.1,20.6),(-3.6,21.4),(-3.9,23.8),(-8.6,23.5)],'Blé coupé')
plot([(3.4,19.4),(9.9,19.3),(10.7,23.6),(2.7,23.7)],'Blé coupé')
plot([(10.5,13.2),(23.4,13.),(25.6,22.),(11.9,22.8)],'Terre de vigne')
plot([(24.2,13.),(29.8,13.2),(29.9,21),(26.3,21.9)],'Regain')
plot([(3.,12.3),(8.5,12.3),(8.5,18.6),(3.,18.6)],'Gravier',.045,0.)

# Rows of vines run up the slope beside the switchyard.
vines=Batch(['Vigne'])
fringe_rng=Random(63)
for n in range(31):
    t=(n+.5)/31
    a,b=(10.7+12.6*t,13.45),(12.1+13.3*t,22.4-.6*t)
    k=len(vines.vs)
    for j in range(17):
        s=j/16
        w,h=fringe_rng.uniform(.07,.115),fringe_rng.uniform(.17,.25)
        x,d=a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s
        vines.vs.extend(xyz(x+u*w,d,z*h+.02) for u,z in ((-1,0),(-.8,.7),(0,1),(.8,.7),(1,0)))
        for i in range(4):
            if j: vines.fs.append((k+5*j+i-5,k+5*j+i-4,k+5*j+i+1,k+5*j+i)); vines.ids.append(0)
vines.flush('Rangs de vigne')

# Hedges and small trees on the edge of the terrace and between the fields.
fringe=Batch([surface('Haie '+tone,tone,.8,texture=(shade,(7,8,7),.12)) for tone,shade in
              (('6a8238','35491f'),('7f9443','43582a'),('56702f','2b401c'))]+['Bark'])
sprays=Batch([foliage('Haie feuille '+tone,tone) for tone in ('5c7430','7f9644','9dae55','4a6229')])


def crown(p,w,h,tips=5):
    tone=fringe_rng.choice((0,0,1,2))
    turn=fringe_rng.uniform(0,pi)
    k=len(fringe.vs)
    fringe.vs.append(p-up*h)
    for j in (1,2,3):
        v=pi*(j/4-.5)
        for i in range(7):
            a=2*pi*i/7
            r=fringe_rng.uniform(.78,1.2)+.15*sin(3*a+4*v+turn)
            fringe.vs.append(p+xyz(w*cos(v)*cos(a),w*cos(v)*sin(a),h*sin(v))*r)
            u,t=k+1+(j-1)*7+i,k+1+(j-1)*7+(i+1)%7
            fringe.fs.append((k,t,u) if j==1 else (u-7,t-7,t,u))
            fringe.ids.append(tone)
    fringe.vs.append(p+up*h)
    fringe.fs.extend((k+15+i,k+15+(i+1)%7,k+22) for i in range(7))
    fringe.ids.extend([tone]*7)
    for i in range(tips):
        a,slope=fringe_rng.uniform(0,2*pi),fringe_rng.uniform(-.4,.97)
        out=w*sqrt(1-slope*slope)*fringe_rng.uniform(.85,1.1)
        root=p+xyz(out*cos(a),out*sin(a),h*slope)
        size=fringe_rng.uniform(.22,.45)*w
        for u in (a-.56,a+.4):
            ray=xyz(cos(u),sin(u),fringe_rng.uniform(-.4,1.1))
            side=ray.cross(xyz(0,1,-.18)).normalized()*size*.27
            mid=root+ray*size*.46+up*size*.14
            sprays.face([root,mid-side,root+ray*size,mid+side],fringe_rng.choice((0,1,1,2,3)))


def broadleaf(x,d,h):
    p=xyz(x,d,-.05)
    rod(p,p+up*h*.5,.03*h,'Bark',.018*h,6)
    for i in range(7):
        a=i*2.4
        r=h*(.05+.17*(i%3)/2)
        crown(p+xyz(r*cos(a),r*sin(a),h*(.42+.075*i)),h*fringe_rng.uniform(.15,.22),h*fringe_rng.uniform(.14,.2),7)


def hedge(a,b,keep=.8,w=.17):
    n=round(((b[0]-a[0])**2+(b[1]-a[1])**2)**.5/.29)
    for i in range(n):
        t=(i+fringe_rng.random())/n
        x,d=a[0]+(b[0]-a[0])*t+fringe_rng.gauss(0,.05),a[1]+(b[1]-a[1])*t+fringe_rng.gauss(0,.05)
        if sin(1.7*x+.6*d)+.6*sin(3.9*x)>2.2*keep-1 or clearing(x,d): continue
        r=w*fringe_rng.uniform(.65,1.35)
        crown(xyz(x,d,.6*r),r,r*fringe_rng.uniform(.75,1.2),4)


for a,b,keep in (((-30,24.3),(-9,24.2),.85),((-9,24.2),(2.4,24.5),.7),((2.4,24.3),(16.5,24.6),.72),((16.5,24.2),(30,24.1),.85),
                 ((-10.7,18.4),(-24.8,20.5),.8),((-11.4,13),(-9.4,23.4),.6),((2.9,19),(10,18.95),.75),((10.2,12.9),(11.6,22.9),.7),((23.8,13),(26,22),.8)):
    hedge(a,b,keep)
for x,d,h in ((-23.4,23.9,1.5),(-18.2,24.1,1.25),(-16.9,23.8,1.6),(-11.6,24.4,1.2),(-9.2,24.,1.45),(-3.2,24.4,1.05),(-2.2,24.6,1.3),
              (3.1,24.3,1.),(7.4,24.6,.95),(9.9,24.5,1.25),(10.9,24.2,1.05),(14.7,24.4,1.35),(16.1,24.1,1.1),(22.6,24.2,1.5),(23.9,23.8,1.2),
              (-20.7,20.1,1.1),(-15.3,19.3,.95),(-8.6,20.6,.85),(-3.4,20.9,.8)):
    if not clearing(x,d): broadleaf(x,d,h)
fringe.flush('Woodland fringe')
sprays.flush('Woodland fringe')

# A farm between the two towers.
b=city_parts()
at=(-5.35,19.1,0.,.072)
house(b,at,0,0,17,8,4.6,9.6,.12,'eadfc8','a2593f',4)
house(b,at,-14.5,4,10,7.5,3.8,7.6,.12,'d9c7a4','8f4f3a',0)
house(b,at,11,9,9,14,5.,9.2,1.45,'cdb894','6d7480',1)
b.draw('Ferme',0,0,0)

# The switchyard: rows of steel portals with their conductors, breakers and two transformers.
b=city_parts()
steel='8f9a9c'
for r,d in enumerate((13.5,15.4,17.3)):
    for i in range(4):
        x=3.4+1.55*i
        for s in (-1,1): b.tube((x+.09*s,d,0),(x+.03*s,d,1.32),.02,steel,n=4)
        b.tube((x,d,1.3),(x,d,1.62),.014,steel,n=4)
        for j in range(4): b.tube((x-.085+.015*j,d,.3*j),(x+.07-.015*j,d,.3*j+.3),.01,steel,n=3)
    for z in (1.2,1.34): b.tube((3.3,d,z),(8.15,d,z),.018,steel,n=4)
    for j in range(20): b.tube((3.4+.2325*j,d,1.2+.14*(j%2)),(3.4+.2325*(j+1),d,1.34-.14*(j%2)),.009,steel,n=3)
    for i in range(3):
        for j in range(3):
            x=3.8+1.55*i+.375*j
            b.tube((x,d,1.2),(x,d,1.02),.022,'6b4a3c',n=5)
            if r:
                wire=[(x,d-1.9*t/6,1.02-.12*(1-(t/3-1)**2)) for t in range(7)]
                for p,q in zip(wire,wire[1:]): b.tube(p,q,.0075,'59615f',n=3)
            else:
                b.tube((x,d,1.02),(x,d-.62,.62),.0075,'59615f',n=3)
            if r<2:
                b.block(x,d+.95,.2,.05,.05,.4,steel)
                b.tube((x,d+.95,.4),(x,d+.95,.62),.03,'d8cdbb',n=6)
for x in (4.2,7.3):
    b.block(x,12.75,.31,.95,.5,.5,'7d8f8a')
    b.block(x,12.75,.03,1.2,.75,.07,'cfc8ba')
    for s in (-1,1):
        for j in range(5): b.block(x+(j-2)*.17,12.75+s*.31,.3,.05,.1,.42,'8d9d98')
    for j in (-1,0,1): b.tube((x+.26*j,12.75,.55),(x+.26*j,12.78,.86),.026,'6b4a3c',n=5)
    b.tube((x-.3,12.95,.68),(x+.3,12.95,.68),.07,'9aa8a3',n=8)
b.block(5.75,18.1,.24,1.5,.6,.48,'e6dcc8')
b.block(5.75,18.1,.5,1.62,.72,.05,'8a8f8e')
for j in range(4): b.block(5.2+.36*j,17.79,.29,.2,.02,.17,'Fenêtres')
b.draw('Poste électrique',0,0,0)
for x in (4.1,7.4): lamp('Poste',xyz(x,14.5,1.5),7,.25,'ffd9a0')
