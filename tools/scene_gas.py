"""Coastal combined-cycle station. Executed by landscapes.py with its shared builders.

The bay behind it follows the coast of Granada, drawn from memory: Salobreña with its Moorish fort on the
rock, the Sierra Nevada, and the lighthouse of Cabo Sacratif. The camera looks north. The sun goes down
on the left, over the valley of the Guadalfeo.
"""
from random import Random
from math import hypot, radians
from country_homes import Frame, finish
from hillside import aim_camera, color, foliage, key, moments, solar_position

wide = 'wide' in args
distance, centre, target = (178.,.33,4.05) if wide else (218.,.84,3.72)
elevation = 13.4
tilt = radians(elevation)
aim_camera(xyz(centre,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+80)
radius = 24.6 if wide else 20.1
group('10  •  Costa del Sol')
surface('Macchia', 'bc9c5c', texture=('636b36', (.63,.84,1.3), .062))
surface('Limewashed', 'f6e7cf', texture=('bfa484', (3,3,6), .013))
surface('Pantiles', 'be7654', texture=('7a402b', (18,2,2), .017))
surface('Distant pines', '566b38', texture=('233324', (8,9,9), .071))
surface('Coastal scrub', '8b9143', texture=('384c2f', (11,8,7), .09))
surface('Breakwater', 'bca981', texture=('47524d', (4,5,3), .048))
surface('Olive', '7a8e60', texture=('34422a', (7,7,6), .097))
surface('Cypress', '525e26', texture=('1f321f', (6,7,6), .062))
surface('Stone pine', '757b3a', texture=('2e421d', (5,7,7), .089))
surface('Olive bark', '7b6546', texture=('372e28', (13,11,2.05), .05))
surface('Coast guardrail', 'dcdbca', .44, .26, ('93938e',(7,7,7), .005))
surface('Blue agave', '598f86', texture=('275050', (3,4,6), .02))
# Cast the apron in bays. Both the fine aggregate and the saw cuts are
# in metres, so they continue across the two ends of the cooling bank.
def apron():
    paving=surface('Paving','b7b2aa',texture=('827e78',(3.7,3.7,1),.012))
    graph=paving.node_tree
    bs=graph.nodes['Principled BSDF']
    aggregate=bs.inputs['Base Color'].links[0].from_socket
    coord=next(n for n in graph.nodes if n.type=='TEX_COORD')
    bays=graph.nodes.new('ShaderNodeTexBrick')
    bays.offset=0
    graph.links.new(coord.outputs['Object'],bays.inputs['Vector'])
    for key,value in [('Scale',1.),('Mortar Size',.018),('Mortar Smooth',.68),
                      ('Brick Width',2.93),('Row Height',2.61)]:
        bays.inputs[key].default_value=value
    for key,tone in [('Color1','fffcf6'),('Color2','dddedf'),('Mortar','8d8a87')]:
        bays.inputs[key].default_value=color(tone)
    mix=graph.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.82
    graph.links.new(aggregate,mix.inputs[1])
    graph.links.new(bays.outputs['Color'],mix.inputs[2])
    graph.links.new(mix.outputs[0],bs.inputs['Base Color'])


apron()
surface('Asphalt', '6d6a6c', texture=('4b484d', (5,5,1), .016))
surface('Turbine steel', 'eaeaea', .246, .65, ('dbdfe6', (1.4,1.4,3.6), .0009))
surface('Coastal blue', '1d737e', .42, .18, ('1a6373',(4,5,5), .001))
surface('Marine trim', '49888d', .34, .46)
surface('Standing seam', 'e7e6df', .43, .26, ('bac3c5',(2,4,4), .003))
surface('Silencer blade', '6c8191', .46, .29)
surface('Intake lining', '293948', .58)
surface('Beacon cap', 'ff643d', glow=4)
surface('Safety yellow', 'ffc329', .31, .19)
surface('Enclosure', '9daeb7', .39, .43, ('848f96', (1.5,3,4), .002))

# A broad open bay behind a breakwater.
def coastal_mist(m, start, end, density):
    # Both views share the depth of the coastal mist.
    graph = material(m).node_tree
    depth = graph.nodes.new('ShaderNodeVectorMath')
    depth.operation = 'DOT_PRODUCT'
    depth.inputs[1].default_value = xyz(0,1,0)
    graph.links.new(graph.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
    fade = graph.nodes.new('ShaderNodeMapRange')
    fade.interpolation_type = 'SMOOTHSTEP'
    fade.inputs['From Min'].default_value = start
    fade.inputs['From Max'].default_value = end
    fade.inputs['To Max'].default_value = density
    graph.links.new(depth.outputs['Value'], fade.inputs['Value'])
    haze = graph.nodes.new('ShaderNodeEmission')
    tones = {'dawn':'edb9ae', 'day':'d2e5fe', 'evening':'ffd2b1', 'dusk':'c588a1', 'night':'485990'}
    for frame, phase in moments:
        key(haze.inputs[0], 'default_value', color(tones[phase]), frame)
    mix = graph.nodes.new('ShaderNodeMixShader')
    graph.links.new(fade.outputs[0], mix.inputs[0])
    graph.links.new(graph.nodes.get('Principled BSDF').outputs[0], mix.inputs[1])
    graph.links.new(haze.outputs[0], mix.inputs[2])
    graph.links.new(mix.outputs[0], graph.nodes.get('Material Output').inputs['Surface'])


coastal_mist('Fjord',40,58,.66)
for name in ('Limewashed','Pantiles','Distant pines','Coastal scrub','Breakwater'):
    coastal_mist(name,37,56,.186)
for node in material('Fjord').node_tree.nodes:
    if node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('075479')
        node.color_ramp.elements[1].color = color('0db7b6')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Metallic'].default_value = .32
        node.inputs['Roughness'].default_value = .128
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .053


def sun_path(graph):
    # Follow the ray through the disc across the bay, including the extra
    # lateral distance out at the breakwater in the telephoto view.
    axis=graph.nodes.new('ShaderNodeVectorMath')
    axis.operation='DOT_PRODUCT'
    graph.links.new(graph.nodes.new('ShaderNodeNewGeometry').outputs['Position'],axis.inputs[0])
    offset=graph.nodes.new('ShaderNodeMath')
    offset.operation='SUBTRACT'
    graph.links.new(axis.outputs['Value'],offset.inputs[0])
    radius=graph.nodes.new('ShaderNodeMath')
    radius.operation='ABSOLUTE'
    graph.links.new(offset.outputs[0],radius.inputs[0])
    falloff=graph.nodes.new('ShaderNodeMapRange')
    falloff.interpolation_type='SMOOTHSTEP'
    falloff.inputs['From Max'].default_value=1.68
    falloff.inputs['To Min'].default_value=1
    falloff.inputs['To Max'].default_value=0
    graph.links.new(radius.outputs[0],falloff.inputs['Value'])
    ripple=next(n for n in graph.nodes if n.type=='TEX_NOISE')
    peak=graph.nodes.new('ShaderNodeMapRange')
    peak.inputs['From Min'].default_value=.434
    peak.inputs['From Max'].default_value=.727
    graph.links.new(ripple.outputs[0],peak.inputs['Value'])
    strength=graph.nodes.new('ShaderNodeMath')
    strength.operation='MULTIPLY'
    graph.links.new(peak.outputs[0],strength.inputs[0])
    graph.links.new(falloff.outputs[0],strength.inputs[1])
    bs=graph.nodes.get('Principled BSDF')
    graph.links.new(strength.outputs[0],bs.inputs['Emission Strength'])
    for frame,phase in moments:
        ray=solar_position(phase)[0]/focus
        key(axis.inputs[1],'default_value',xyz(1,-ray*cos(tilt),ray*sin(tilt)),frame)
        key(offset.inputs[1],'default_value',centre+ray*(distance+target*sin(tilt)),frame)
        gain={'dawn':1.16,'evening':1.81,'dusk':.21}.get(phase,0)
        key(bs.inputs['Emission Color'],'default_value',color('ffae60',gain),frame)


sun_path(material('Fjord').node_tree)


def swell(i,j):
    x,d = .2*i-38, .145*j+7.5
    return xyz(x,d,-1.1+.016*sin(.86*x+3*d+sin(.7*x))+.009*sin(.47*x-7.1*d))

grid_mesh('Cala',380,345,swell,'Fjord')


# Sheltered harbour protected by a low arm of irregular limestone armour.
def riprap(x,d,z,r):
    stone=rock(xyz(x,d,z),(r,r*1.14,r*rand(.45,.9)))
    stone.data.materials[0]=material('Breakwater')


box(xyz(10,39.3,-1.185),(18,.7,.39),'Breakwater',0,.122-yaw)
for i in range(162):
    x=1+i*.111
    riprap(x,38.96+.123*(x-10)+rand(-.33,.22),-1.105,rand(.124,.308))
p=xyz(9.3,39.22,-1.005)
rod(p,p+up*.68,.164,'Limewashed',.089)
rod(p+up*.68,p+up*.79,.092,'Oxide')
rod(p+up*.79,p+up*.829,.123,'Slate')
ball(p+up*.875,(.05,.05,.063),'Light')

# The hall sits askew relative to the camera. Local X follows the long facade.
angle=-.26
def site(x,d,z):
    return xyz(-1.5+x*cos(angle)-d*sin(angle),-1.42+x*sin(angle)+d*cos(angle),z)

def block(x,d,z,w,l,h,m,b=.012):
    return box(site(x,d,z),(w,l,h),m,b,angle-yaw)


def cylinder(a,b,r,m,n):
    # Keep the rolled faces smooth without rounding the highlight into a dome.
    ob=rod(a,b,r,m,n=n)
    for cap in ob.data.polygons[-2:]:
        cap.use_smooth=False


def pipe(points,r,metal='Turbine steel'):
    # Round elbows sweep between two straight runs.
    path=[site(*a) for a in points]
    start=path[0]
    for a,b,c in zip(path,path[1:],path[2:]):
        u=(a-b).normalized()
        v=(c-b).normalized()
        curve=min(1.71*r,(b-a).length*.48,(c-b).length*.48)
        center=b+(u+v)*curve
        cylinder(start,b+u*curve,r,metal,18)
        def elbow(i,j):
            t=i*pi/16
            radial=u*sin(t)+v*cos(t)
            return center-radial*curve+r*(radial*sin(j*pi/9)+u.cross(v)*cos(j*pi/9))
        grid_mesh('Elbow',8,18,elbow,metal)
        start=b+v*curve
    cylinder(start,path[-1],r,metal,18)

def railings(x,d,z,w,l,ladder):
    # Leave openings opposite the stair landing and the service ladder.
    def span(a,b):
        u,v=site(x+a[0],d+a[1],z),site(x+b[0],d+b[1],z)
        count=round((v-u).length/.61)
        for j in range(count+1):
            box(u.lerp(v,j/count)+up*.151,(.024,.024,.313),'Safety yellow',0,angle-yaw)
        for h in (.15,.3):
            rod(u+up*h,v+up*h,.014,'Safety yellow',n=6)
    span((-w/2,l/2),(w/2,l/2))
    span((-w/2,-l/2),(-w/2,l/2))
    span((w/2,-1.18),(w/2,l/2))
    span((-ladder*w/2,-l/2),(ladder*1.18,-l/2))


def grille(x,d,z,w,h,n,blade='Silencer blade'):
    # Sloped sill on each intake blade. Leave room below for the dark return.
    block(x,d,z,w,.08,h,'Intake lining',0)
    for j in range(n):
        louver=block(x,d-.103,z+h*((j+.5)/n-.5),w,.168,.044,blade,0)
        louver.rotation_euler.x=.41
    for side in [-1,1]:
        block(x+side*w*.5,d-.094,z,.072,.212,h,'Enclosure',0)
        block(x,d-.094,z+side*h*.5,w+.07,.238,.072,'Enclosure',0)


# Project the main volumes onto the mobile mesh. Fine trims, fixings and
# machinery behind the glazing are captured in the lighting plates.
group('09  •  Turbine hall')
slab(0,2,-1.14,2*radius+4,23.8,2.22,'Concrete')
slab(0,2,-.05,2*radius+4,23.76,.11,'Paving')
block(-.977,0,2.14,9.604,6.3,4.28,'Standing seam',.042)
block(-.977,0,4.29,9.664,6.37,.11,'Aluminium')
block(-.977,0,4.36,9.574,6.22,.06,'Standing seam')
block(-.977,-3.21,2.98,9.815,.15,.84,'Coastal blue')
block(3.864,0,2.98,.15,6.4,.84,'Coastal blue')
block(-.977,-3.246,1.59,8.374,.16,2.06,'Blue steel')
block(-.977,-3.766,1.59,8.204,.014,1.89,glazing,0)
for z in [.58,2.58]:
    block(-.977,-3.47,z,8.504,.75,.14,'Coastal blue')
for i in range(3):
    block(-4+i*1.42,1.86,4.62,1.23,1.56,.56,'Enclosure')

group('10  •  Hall cladding and plant')
for i in range(57):
    x=-5.737+i*.17
    block(x,-3.162,2.15,.025,.047,4.17,'Limestone',0)
    if i%3==0:
        block(x,0,4.4,.036,6.12,.035,'Limestone',0)
for i in range(37):
    block(3.835,-3.06+i*.17,2.16,.043,.042,4.19,'Limestone',0)
for z in [2.68,3.398]:
    block(-.977,-3.317,z,9.84,.076,.034,'Marine trim',0)
    block(3.96,-.07,z,.071,6.47,.034,'Marine trim',0)
for i in range(9):
    block(-5.069+i*1.023,-3.292,3.03,.022,.031,.71,'14505d',0)
for x in [-5.56,3.62]:
    block(x,-3.231,1.26,.101,.095,2.49,'Aluminium')
block(3.87,-2.281,.652,.097,.724,1.29,'Coastal blue')
block(3.931,-2.281,.843,.044,.51,.535,'Blue glass')
block(4.126,-2.281,1.423,.679,.937,.076,'Standing seam')
block(4.119,-2.281,1.365,.291,.352,.065,'Amber')
block(4.135,-2.281,.059,.735,1.034,.119,'Concrete')
block(-.977,-3.53,.164,9.86,.945,.33,'Concrete')
block(-.977,-3.793,.446,8.53,.095,.092,'Marine trim')
block(-.977,-3.801,2.668,8.52,.204,.046,'Standing seam')

for i in range(2,10):
    x=-6.604+i*1.023
    block(x,-3.329,1.59,.966,.022,1.88,'Strip' if i in (2,3,6,7) else 'Shade',0)
    for offset in [-.51,0]:
        block(x+offset,-3.79,1.59,.034,.063,1.92,trim,0)
    block(x,-3.544,2.393,.627,.219,.055,'Light',0)
block(-.977,-3.79,2.11,8.214,.04,.04,trim,0)

# Three turbine casings on plinths behind the illuminated ribbon glazing.
for x in [-3.714,-.975,1.764]:
    block(x,-3.51,.794,2.308,.32,.342,'Slate')
    block(x,-3.516,1.054,1.876,.348,.116,'Silencer blade')
    cylinder(site(x-1.154,-3.352,1.437),site(x-.643,-3.352,1.437),.232,'Turbine steel',20)
    cylinder(site(x-.722,-3.352,1.437),site(x+.263,-3.352,1.437),.351,'Brass',24)
    rod(site(x+.263,-3.352,1.437),site(x+1.173,-3.352,1.437),.34,'Brass',.22,24)
    for offset,r in [(-.786,.342),(-.636,.386),(-.348,.371),(.152,.398),(.517,.335),(1.03,.271)]:
        cylinder(site(x+offset,-3.352,1.437),site(x+offset+.069,-3.352,1.437),r,'Blue steel',20)
    pipe([(x+.996,-3.493,1.437),(x+.996,-3.493,1.914),(x-.415,-3.493,1.914),
          (x-.415,-3.493,1.646)],.038,'Turbine steel')
for i in range(3):
    x=-4+i*1.42
    block(x,1.86,4.92,1.26,1.59,.053,'Aluminium')
    grille(x,1.06,4.634,1.049,.366,4)
    rod(site(x,1.86,4.945),site(x,1.86,4.985),.397,'Slate',n=24)
for x in [.7,2.41]:
    block(x,.31,4.423,1.173,3.663,.097,'Aluminium')
    block(x,.31,4.493,1.019,3.467,.066,'Blue glass')
    for j in range(5):
        block(x,-1.36+.834*j,4.535,1.109,.047,.047,'Standing seam',0)
for x in [-4,-1,2]:
    lamp('Hall wash',site(x,-3.753,2.186),19,.633,'ffb55e',site(x,-3.58,1.146))
    lamp('Canopy light',site(x,-3.911,.511),4,.413,'ffcb9c',site(x,-4.42,.043))

trains=[(-.55,-1),(5.64,1)]
for i,(x,ladder) in enumerate(trains):
    d=6.6
    top=10.43+i*1.22
    group('09  •  Heat recovery train '+str(i+1))
    block(x,d,3.7,3.87,3.66,7.4,'Enclosure',.047)
    block(x,d,7.53,4.04,3.82,.23,'Slate')
    cylinder(site(x,d,7.64),site(x,d,top),.64,'Turbine steel',48)
    rod(site(x,d,8.19),site(x,d,8.285),.98,'Slate',n=48)
    rod(site(x,d,top),site(x,d,top+.105),.692,'Slate',n=48)
    group('10  •  Economiser and service stairs '+str(i+1))
    railings(x,d,7.65,3.93,3.69,ladder)
    block(x,d-1.907,7.267,3.84,.171,.202,'Coastal blue')
    for side in [-1,1]:
        for f in [-1,0,1]:
            block(x+side*1.935,d+f*1.81,3.7,.099,.1,7.49,'Turbine steel')
        for h in [2.34,4.78,6.88]:
            block(x+side*1.976,d,h,.082,3.65,.088,'Turbine steel')
    for j in range(3):
        z=2.57+1.844*j
        grille(x,d-1.86,z,3.569,1.646,9)
        for dx in [-1.086,.348]:
            block(x+dx,d-2.064,z,.058,.076,1.77,'Enclosure',0)
    for j in range(4):
        z=.05+j*1.89
        # Alternating exposed stair flights and landings.
        sign=(-1)**j
        for k in range(12):
            block(x+2.3,d+sign*(k/11-.5)*3.1,z+.156*k,.67,.303,.071,'Enclosure',0)
        for a in [2.02,2.6]:
            for level in [0,.34]:
                rod(site(x+a,d-1.57*sign,z+level),site(x+a,d+1.57*sign,z+level+1.712),.024,'Safety yellow',n=8)
        block(x+2.31,d+sign*1.78,z+1.819,.78,.57,.11,'Slate')
        if sign<0:
            block(x+2.253,d-2.086,z+1.78,.239,.048,.079,'Amber',0)
            lamp('Stairwell',site(x+2.26,d-1.895,z+1.606),4,.196,'ffbb77')
    for y in [d-1.85,d+1.85]:
        block(x+2.62,y,3.8,.072,.081,7.6,'Turbine steel')
    # Rolled steel cans, flanges and maintenance galleries.
    def ring(h,r,thick,m):
        cylinder(site(x,d,h),site(x,d,h+thick),r,m,48)
    for j in range(1,6):
        ring(7.65+j*(top-7.65)/6,.651,.029,'Enclosure')
    ring(7.644,.825,.329,'Enclosure')
    ring(top-.226,.653,.141,'Enclosure')
    ring(top-.097,.668,.068,'Turbine steel')
    for j in range(18):
        def at(k,h):
            return site(x+.93*cos(k*pi/9),d+.93*sin(k*pi/9),h)
        if j%3==0:
            rod(at(j,7.638),at(j,8.21),.038,'Blue steel',n=8)
            rod(at(j,7.661),at(j+3,8.21),.024,'Enclosure',n=8)
        rod(at(j,8.28),at(j,8.62),.019,'Safety yellow',n=6)
        for z in [8.45,8.62]:
            rod(at(j,z),at(j+1,z),.017,'Safety yellow',n=6)
    ring(top+.106,.592,.009,'101726')
    lamp('Stack wash',site(x+.71,d-.78,8.39),28,.49,'ffce94',site(x,d,9.09))
    # A narrow reflected strip of low sky in the brushed stainless finish.
    # Keep the rim warm at dawn and sunset and let the base floodlights
    # take over when the sun goes down.
    mid=(top+8.41)*.5
    reflection=lamp('Sky reflection',site(x-2.4,d-.372,mid),0,.427,'ffb778',site(x,d,mid))
    reflection.data.shape='RECTANGLE'
    reflection.data.size_y=top-7.7
    reflection.data.diffuse_factor=0
    for frame,phase in moments:
        key(reflection.data,'energy',{'dawn':38,'evening':76,'dusk':9}.get(phase,0),frame)
    block(x-.993,d-2.152,7.369,.374,.213,.088,'Amber')
    lamp('Ladder flood',site(x-.931,d-2.44,7.272),37,.74,'ffc583',site(x-.61,d-1.991,5.45))
    # One return per recovery train. The common run used to double back
    # through itself and exit at the corner of the hall.
    inlet=1.84+i*1.35
    pipe([(x,d-1.72,4.92),(x,4.25,4.92),(x,4.25,3.23),
          (inlet,4.25,3.23),(inlet,2.96,3.23)],.22)
    cylinder(site(inlet,3.14,3.23),site(inlet,3.32,3.23),.296,'Enclosure',24)
    for h in [3.79,4.419]:
        rod(site(x,4.25,h),site(x,4.25,h+.071),.247,'Enclosure',n=20)

group('09  •  Transformer yard')
for x in [6.61,9.1]:
    block(x,-2.82,.88,1.39,1.52,1.75,'Enclosure')
    block(x,-2.83,.124,1.61,2.16,.231,'Concrete')

group('10  •  Transfer pipe rack')
for x in [5.8,7.9]:
    for d in [.764,1.235]:
        block(x,d,1.178,.099,.083,2.378,'Slate')
    for z in [1.29,1.76,2.23]:
        block(x,1,z-.181,.142,.549,.081,'Enclosure',0)
    block(x,1,.131,.296,.861,.242,'Concrete')
    block(x,.774,1.079,.13,.088,.088,'Amber')
    lamp('Pipe rack',site(x,.621,1.167),7,.22,'ffb272')
for i in range(3):
    z=1.29+i*.47
    pipe([(3.82,-1.5,z),(5,-1.5,z),(5,1,z),(9.16,1,z),(9.16,5.73,z)],.146)
    for x in [5.73,7.83]:
        rod(site(x,1,z),site(x+.14,1,z),.174,'Enclosure',n=18)
    for d in [-.66,.37]:
        rod(site(5,d,z),site(5,d+.09,z),.17,'Enclosure',n=18)
# Collect the three pipes in a header on the side of the first cooler.
block(9.16,5.73,.12,.48,.54,.24,'Concrete')
cylinder(site(9.16,5.73,.22),site(9.16,5.73,2.49),.204,'Enclosure',24)
cylinder(site(9.16,5.73,2.23),site(9.6,5.73,2.23),.184,'Turbine steel',24)
for z in [.28,1.02,2.46]:
    cylinder(site(9.16,5.73,z),site(9.16,5.73,z+.056),.235,'Silencer blade',24)

for x in [6.61,9.1]:
    for j in range(10):
        block(x-.61+j*.137,-3.68,.91,.055,.35,1.189,'Silencer blade',0)
    for z in [.427,1.346]:
        block(x,-3.856,z,1.36,.064,.063,'Enclosure',0)
    for dx in [-.42,0,.42]:
        rod(site(x+dx,-2.8,1.739),site(x+dx,-2.8,2.25),.068,'Blue steel')
        for j in range(4):
            z=1.77+j*.117
            rod(site(x+dx,-2.8,z),site(x+dx,-2.8,z+.057),.098,'Silencer blade')

# Air-cooled banks on cross-braced frames behind the hall.
group('09  •  Cooling banks')
coolers=[side*((11 if side>0 else 12.28)+i*3.2) for side in [-1,1] for i in range(3)]
cooler_depth=7
for x in coolers:
    block(x,cooler_depth,2.629,3.084,4.3,1.89,'Enclosure')
    block(x,cooler_depth,3.57,3.143,4.45,.12,'Standing seam')
    for side in [-1,1]:
        for d in [cooler_depth-1.899,cooler_depth+1.92]:
            block(x+side*1.35,d,.822,.169,.181,1.732,'Enclosure')

group('10  •  Heat exchanger fins')
for x in coolers:
    d=cooler_depth
    grille(x,d-2.162,2.617,2.753,1.374,9)
    block(x,d-2.269,1.861,3.15,.216,.14,'Coastal blue')
    block(x,d-2.351,2.638,.046,.081,1.351,'Enclosure',0)
    block(x,d-2.144,1.326,3.22,.107,.105,'Silencer blade',0)
    block(x,d-2.164,1.258,.48,.103,.051,'Strip',0)
    lamp('Cooling bank',site(x,d-2.233,1.147),17,.451,'ffbf82',site(x,d-3,.086))
    for side in [-1,1]:
        rod(site(x+side*1.35,d-1.87,.042),site(x,d-1.87,1.68),.048,'Silencer blade',n=6)
        block(x+side*1.35,d-1.899,.203,.398,.422,.405,'Concrete')
    for d in [cooler_depth-1.079,cooler_depth+1.06]:
        rod(site(x,d,3.62),site(x,d,3.724),.947,'Enclosure',n=40)
        rod(site(x,d,3.725),site(x,d,3.746),.842,'Intake lining',n=40)
        rod(site(x,d,3.747),site(x,d,3.821),.22,'Enclosure')
        # Swept impeller blades sit just below the protective star.
        for k in range(7):
            a=k*2*pi/7+x*.72+d
            blade=[site(x+r*cos(a+t),d+r*sin(a+t),z) for r,t,z in
                   [(.18,0,3.751),(.78,.28,3.751),(.81,.59,3.769),(.21,.56,3.769)]]
            mesh('Axial fan',blade,[(0,1,2,3)],'Silencer blade')
        for k in range(4):
            block(x,d,3.792,1.73,.038,.031,'Enclosure',0).rotation_euler.z+=k*pi*.25

# Vertical access ladders and red mast lights.
for x,ladder in trains:
    # Keep the entire climb outside the inlet elbows and extend the
    # handholds over the parapet into the gap in the top railing.
    block(x+ladder*1.555,4.52,7.597,.63,.424,.095,'Slate')
    for offset in [ladder*1.7,ladder*1.41]:
        block(x+offset,4.27,3.98,.031,.033,7.935,'Safety yellow',0)
        for j in range(7):
            block(x+offset,4.54,.29+1.18*j,.033,.55,.033,'Enclosure',0)
        block(x+offset,4.517,7.94,.031,.51,.033,'Safety yellow',0)
    for j in range(41):
        block(x+ladder*1.555,4.27,.166+j*.185,.32,.035,.026,'Safety yellow',0)
    rod(site(x+1.64,5.23,7.61),site(x+1.64,5.23,8.36),.031,'Turbine steel')
    rod(site(x+1.64,5.23,8.36),site(x+1.64,5.23,8.49),.056,'Beacon cap')
    lamp('Beacon',site(x+1.64,5.23,8.49),2,.12,'ff622e')

# Small service van on the apron provides a familiar scale.
group('10  •  Apron')
block(-3.59,-5.84,.467,1.277,.707,.687,'Standing seam',.056)
block(-2.687,-5.84,.346,.576,.692,.399,'Standing seam',.056)
block(-2.749,-5.84,.571,.424,.711,.273,'Blue glass',.038)
block(-2.749,-5.84,.714,.467,.727,.055,'Limestone')
block(-3.59,-6.197,.45,1.16,.032,.141,'Coastal blue')
block(-2.406,-5.84,.304,.075,.682,.111,'Slate')
block(-2.384,-6.061,.428,.071,.12,.078,'Amber')
for x in [-3.89,-2.733]:
    for side in (-1,1):
        rod(site(x,-5.84+side*.228,.168),site(x,-5.84+side*.389,.168),.163,'19232a',n=20)
        rod(site(x,-5.84+side*.389,.168),site(x,-5.84+side*.406,.168),.083,'Aluminium')
for d in [-5.21,-6.469]:
    block(-3.398,d,.014,2.467,.047,.011,'Limestone',0)
for x in [5.44,7.873,10.316]:
    block(x,-4.234,.234,.079,.083,.472,'Safety yellow')
    block(x,-4.234,.331,.083,.087,.078,'Slate')
for x in [-5.48,3.517,10.738]:
    # Low shielded lights along the service footway.
    block(x,-4.103,.863,.074,.072,1.694,'Slate')
    block(x,-4.207,1.74,.176,.328,.078,'Silencer blade')
    block(x,-4.257,1.674,.126,.215,.054,'Amber')
    lamp('Footway',site(x,-4.284,1.561),22,.49,'ffcf98',site(x,-5.328,.071))

# Marked footway across the service entrance, inside the guardrail posts.
for j in range(8):
    slab(-.514+j*.44,-8.543,.018,.251,1.024,.011,'Limestone',0)
for x in [-2.972,5.032]:
    slab(x,-8.023,.012,4.176,.046,.01,'Limestone',0)

# A low sea wall behind the exchanger banks and a marked maintenance
# turnout on the west apron, both visible past the ends of the hall.
slab(0,13.57,.134,2*radius+4,.52,.264,'Concrete')
slab(0,13.57,.28,2*radius+4,.57,.042,'Limestone')
for i in range(6):
    slab(-18.43+1.26*i,-3.32,.018,.048,2.79,.014,'Limestone',0)
    if i<5:
        slab(-17.8+1.26*i,-2.05,.071,.847,.134,.133,'Concrete')
slab(-15.28,-1.89,.018,6.34,.045,.014,'Limestone',0)

group('11  •  Cypress road')
rng.seed(9357)
road_start=-89


def road(d):
    # Ease the last bend perpendicular to the zebra crossing and gate.
    t=min(1,max(0,(-9-d)/5.5))
    return 5.37*sin((d+9)*.145)*t*(2-t)+1.18


def cross_section(d):
    # A strip cut across the bend must be slightly wider where the road
    # runs diagonally, to keep the lanes and shoulders at the same gauge.
    return .94*sqrt(1+((road(d+.001)-road(d-.001))/.002)**2)


def clearance(x,d):
    return abs(x-road(d))/cross_section(d)


def grade(d):
    # Ease the approach into the level concrete apron.
    slope=max(0,-d-9.93)
    bend=min(slope,4)
    return .012-.166*(slope-bend+bend*bend/8)


def ground(x,d):
    # Keep the bank outside the stone shoulder after terrain simplification.
    shoulder = min(1, max(0, (clearance(x,d)-2.06)*.57))
    shoulder = shoulder*shoulder*(3-2*shoulder)
    bank = .44 + .24*sin(x+d*.3) + .11*cos(.7*d) + .13*cos(.52*x-.26*d)
    return grade(d)-.095 + shoulder*bank*min(1,max(0,(-d-9.81)*.49))


def verge(offset,d,h):
    return xyz(road(d)+offset*cross_section(d), d, grade(d)+h)


def hillside(i,j):
    x,d=(i/110-1)*radius,road_start+.25*j
    return xyz(x,d,ground(x,d))


rows=4*(-9-road_start)
grid_mesh('Sunlit hillside',220,rows,hillside,'Macchia')
# Turn the top layers down at the edges so there is no light under the
# tarmac or between the stone shoulder and the thyme on the embankment.
for width,h,m in [(1.885,-.042,'Sandstone'),(1.645,0,'Asphalt')]:
    profile=[(-width,-.14),(-width,h),(width,h),(width,-.14)]
    grid_mesh('Access road',3,rows,lambda i,j:verge(profile[i][0],road_start+.25*j,profile[i][1]),m)
for offset in (-1.43,1.43):
    grid_mesh('Access road',1,rows,lambda i,j:verge(offset+.047*(i-.5),road_start+.25*j,.004),'Limestone')
for i in range(40):
    d=-10.21-i*1.97
    grid_mesh('Centre stripe',1,5,lambda a,b: verge(.041*(a-.5),d-.16*b,.004), 'Limestone')


def guardrail(side, d, count):
    # Bent galvanized steel following the outside of each curve. The profiled
    # strip catches two lines of skylight, and tapers into the shoulder.
    fold=[(-.05,0),(.037,.037),(.006,.084),(.037,.132),(-.049,.162)]
    def position(j, k):
        x, z=fold[k]
        drop=max(0, 1-min(j, count*4-j)/4)**2
        return verge(side*(1.78-x+.15*drop), d-.245*j, .226+z-.31*drop)
    grid_mesh('Profiled barrier',count*4,len(fold)-1,position,'Coast guardrail')
    for j in range(1,count):
        y=d-.98*j
        a=verge(side*1.84,y,-.137)
        rod(a,a+up*.496,.042,'Slate',n=6)
        if j%3==1:
            slab(road(y)+side*1.737*cross_section(y),y,.331+grade(y),.073,.097,.091,'Amber',.004)


guardrail(1,-10.8,6)
guardrail(-1,-13.65,13)
guardrail(1,-34.72,11)
guardrail(-1,-54.14,9)
guardrail(1,-75.82,10)

# Galvanized handrail, stone bases and low lights around the turbine yard.
for way, offset in [(-1,-1.22),(1,3.584)]:
    for i in range(18):
        x=offset+way*1.47*i
        if abs(x)>radius-.45: break
        slab(x,-9,.345,.051,.067,.69,'Slate',0)
        for z in [.3,.634]:
            slab(x+.735*way,-9,z,1.47,.038,.04,'Coast guardrail',0)
        slab(x+.735*way,-9,.055,1.465,.17,.116,'Sandstone',.009)
        if i%4==0:
            slab(x,-9,.39,.169,.155,.78,'Slate')
            slab(x,-9,.81,.148,.143,.106,'Light')
            slab(x,-9,.9,.193,.19,.054,'Slate')
            lamp('Apron light', xyz(x,-9.116,.85), 7,.12)

for i in range(36):
    d=-13.6-2.08*i
    x=road(d)+2.05*(-1)**i*cross_section(d)
    p=xyz(x,d,ground(x,d)-.08)
    rod(p,p+up*.432,.051,'Slate')
    rod(p+up*.432,p+up*.505,.049,'Amber')
    rod(p+up*.505,p+up*.56,.051,'Slate')
    if i%3==0: lamp('Road light',p+up*.57,6,.17)

# Medium values on olive leaves keep their silhouette distinct from the
# darker, tightly packed sprays of the evergreen cypresses.
sprays=Batch([foliage('Coastal leaf '+h,h)
              for h in ('495631','818c46','a7af66','566746','b7be91','8a9c73','53612f','2f4226')])


def shift_change():
    """The staff shuttle coming down the right-hand lane as the day shift walks in."""
    surface('Shuttle white','fff5d8',.39,.08)
    surface('Shuttle blue','13639b',.32,.18)
    surface('Shuttle turquoise','22b9b1',.32,.19)
    surface('Shuttle tyre','1c2023')
    surface('Workwear','314a65',.74)
    surface('Reflective strip','fff3c3',.41,.36)
    surface('High visibility','ff6618',.6)
    surface('Crew','b87658')
    window = surface('Shuttle window','244052',.184,.22)
    shader = window.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffca87')
    for k,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',
            dict(day=0.,dawn=.233,evening=.11,dusk=.532,night=.78)[phase],k)
    # Intersect each axle with the curve. The body pitches with the grade, with
    # just the wheels and the lane markings touching the surface.
    middle = -13.7
    lane = -.724
    dz = 1.129/cross_section(middle)*.94
    back, front = (verge(lane,middle+s*dz,.005) for s in (1,-1))
    bus = Frame('Turno • autocar')
    bus.origin = (back+front)*.5
    bus.x = (front-back).normalized()
    # The bank drops across the width of a turning vehicle, as well as along it.
    normal = xyz(0,-(grade(middle+.1)-grade(middle-.1))/.2,1)
    bus.d = normal.cross(bus.x).normalized()
    bus.z = bus.x.cross(bus.d)
    axle = (front-back).length*.5
    ivory, blue, glass = 'Shuttle white','Shuttle blue','Shuttle window'
    bus.box(0,0,.262,3.611,.914,.154,'Slate')
    bus.box(0,0,.464,3.936,1.037,.398,ivory)
    bus.box(-.036,0,.923,3.851,1.015,.525,glass)
    bus.box(-.023,0,1.231,3.914,1.066,.105,ivory)
    bus.box(-.252,0,1.342,1.356,.825,.133,ivory)
    for j in range(6):
        bus.box(-.742+.104*j,0,1.411,.061,.639,.014,'Slate')
    for s in (-1,1):
        bus.box(0,.521*s,.418,3.94,.023,.221,blue)
        bus.box(0,.523*s,.573,3.941,.02,.056,'Shuttle turquoise')
        for i,x in enumerate((-1.881,-1.341,-.761,-.159,.468,1.067,1.872)):
            bus.box(x,.508*s,.927,.062 if 0<i<6 else .135,.039,.54,ivory)
        bus.box(1.9,.569*s,1.108,.059,.247,.039,'Slate')
        bus.box(1.892,.683*s,1.017,.071,.064,.183,blue)
        bus.box(1.973,.381*s,.422,.044,.192,.096,'Light')
        bus.box(-1.975,.392*s,.499,.032,.129,.189,'Beacon cap')
        bus.light('On the asphalt',(2.051,.36*s,.436),14.,.194,'ffebc5',(4.94,.464*s,-.107))
        for x in (-axle,axle):
            contact = bus.p(x,s*.451,0)
            z = .223+(grade(contact.dot(xyz(0,1,0)))-contact.z)/bus.z.z
            bus.tube((x,s*.325,z),(x,s*.557,z),.224,'Shuttle tyre',n=20)
            bus.tube((x,s*.55,z),(x,s*.564,z),.133,'Aluminium',n=12)
            bus.tube((x,s*.558,z),(x,s*.581,z),.069,'Slate',n=9)
        # Two-tone skirts sweep up towards the engine compartment.
        for i,mat in enumerate((blue,'Shuttle turquoise')):
            z = .382+i*.092
            bus.face([(.341,.54*s,z),(-.074,.54*s,z+.07),(-.794,.54*s,z+.082),(-.51,.54*s,z)][::s],mat)
        bus.box(1.914,s*.489,.918,.074,.06,.555,ivory)
        bus.box(-.758,s*.534,.886,.033,.013,.407,'Slate')
        bus.box(1.583,s*.526,.418,.036,.026,.338,ivory)
        for j in (0,1,3,4):
            x = -1.636+j*.593
            bus.lump(x,s*.511,.753,.101,.012,.085,'Workwear',n=7,bands=4)
            bus.lump(x+.04,s*.513,.862,.058,.013,.072,'Slate',n=7,bands=4)
    bus.box(1.897,0,.846,.031,.954,.408,'Blue glass')
    bus.box(1.928,0,.866,.039,.034,.443,'Slate')
    bus.box(1.948,0,.661,.039,.986,.047,blue)
    bus.box(1.968,0,.31,.08,1.07,.127,'Coastal blue')
    bus.box(1.979,0,.497,.058,.481,.175,'Slate')
    bus.box(1.907,0,1.073,.063,.957,.142,'Slate')
    bus.box(1.951,0,1.075,.035,.466,.049,'Amber')
    for i in range(4):
        bus.box(2.011,0,.438+i*.041,.018,.44,.015,'Aluminium')
    for x,d,turn,vest in ((1.266,-8.657,-14.,'High visibility'),(.213,-8.442,14.,'Safety yellow')):
        f = Frame('Turno • acceso',x,d,.026,turn)
        for s in (-1,1):
            f.tube((s*.061,s*.106,.038),(s*.043,0,.381),.044,'Workwear',.053)
            f.box(s*.061,s*.106+.027,.032,.083,.129,.063,'Slate')
            f.tube((s*.098,0,.606),(s*.131,-s*.091,.332),.043,'Workwear',.035)
            f.lump(s*.131,-s*.093,.328,.036,.043,.051,'Crew')
        f.tube((0,0,.363),(0,0,.624),.107,vest,.129,8)
        for h in (.429,.508):
            f.tube((0,0,h),(0,0,h+.04),.127,'Reflective strip',n=8)
        f.lump(0,.009,.693,.078,.079,.103,'Crew')
        f.tube((0,.013,.736),(0,.013,.761),.112,ivory,n=9)
        f.lump(0,.009,.772,.094,.09,.079,ivory)
    finish()


shift_change()


def sprig(p, length, a, shade, slope):
    u=Vector((cos(a),sin(a),slope)).normalized()
    side=u.cross(xyz(0,1,-.17)).normalized()*length*.218
    mid=p+u*length*.46+up*length*.166
    sprays.face([p,mid+side,p+u*length,mid-side],shade)


def crown(p, size, mat, name='Macchia canopy'):
    # Uneven sprays break up the outline of each lobe. Use shared vertices
    # across rings so normals stay continuous around the branches.
    phase=rand(0,6.28)
    nx,ny=9,6
    vs,fs=[(0,0,-size[2])],[]
    for j in range(1,ny):
        v=pi*(j/ny-.5)
        for i in range(nx):
            a=i*2*pi/nx
            f=1+(.21*sin(3*a+phase)+.122*cos(5*a-4*v))*cos(v)+rand(-.15,.15)
            vs.append((size[0]*cos(a)*cos(v)*f, size[1]*sin(a)*cos(v)*f,
                       size[2]*sin(v)*f))
            k=1+(j-1)*nx+i
            l=1+(j-1)*nx+(i+1)%nx
            fs.append((0,l,k) if j==1 else (k-nx,l-nx,l,k))
    top=len(vs)
    vs.append((0,0,size[2]))
    for i in range(nx):
        fs.append((top-nx+i,top-nx+(i+1)%nx,top))
    mesh(name,vs,fs,mat,True).location=p


def branch(points, r0, r1):
    # Offset twisting trunks and tapered boughs, without a common fork height.
    radius=r0
    for k,(a,b) in enumerate(zip(points,points[1:])):
        tip=r0+(r1-r0)*(k+1)/(len(points)-1)
        direction=(b-a).normalized()
        rod(a-direction*radius*.39,b+direction*tip*.39,radius,'Olive bark',tip,8)
        radius=tip


def cypress(p,h):
    rod(p,p+up*h*.9,h*.017,'Bark',h*.007)
    bend=rand(-.034,.038)
    breadth=rand(.09,.138)
    for j in range(9):
        t=j/8
        q=p+xyz(bend*t*t,0,.241+.71*t)*h
        w=h*breadth*(.94-t*.667)*rand(.87,1.15)
        crown(q,(w,w,min(.153*h,(1.06-(.241+.71*t))*h)),'Cypress')
        for k in range(83):
            a=rand(0,2*pi)
            start=q+Vector((.91*w*cos(a),.91*w*sin(a),rand(-.107,.11)*h))
            sprig(start,h*rand(.015,.036),a,choose([7,7,6,0]),rand(.57,1.8))


def tree(p,h,kind):
    parasol=kind=='pine'
    lean=rand(-.09,.09)
    fork_height=.42 if parasol else .254
    knee=p+xyz(lean*.23+.035,.023,.31*fork_height)*h
    shoulder=p+xyz(lean-.034,-.012,fork_height*.72)*h
    fork=p+xyz(lean,0,fork_height)*h
    bark=h*(.041 if parasol else .057)
    branch([p-up*.09,knee,shoulder,fork],bark,bark*.62)
    # Several bent roots lead into the flare at ground level.
    for j in range(4):
        a=j*1.57+lean*6
        branch([p.lerp(knee,.57),p+xyz(cos(a)*.07,sin(a)*.07,-.022)*h],bark*.51,bark*.09)
    for j in range(8):
        a=j*2.4+rand(-.26,.26)
        ray=Vector((cos(a),sin(a),0))
        side=Vector((-sin(a),cos(a),0))
        reach=rand(.19,.377)
        root=shoulder.lerp(fork,rand(.08,.97))
        height=rand(.66,.866) if parasol else rand(.476,.841)
        if j==7:
            reach=.076
            height=.906
        tip=p+ray*reach*h+up*h*height+xyz(.56*lean*h,0,0)
        elbow=root.lerp(tip,.36)+side*h*rand(-.068,.068)+ray*h*.092
        bow=elbow.lerp(tip,.51)+side*h*rand(-.051,.051)-ray*h*.032
        branch([root,elbow,bow,tip],bark*rand(.31,.53),.012)
        # The lower sprays hang below the tips. Small irregular lobes, with
        # silver leaf undersides, admit flecks of light between the boughs.
        for k in range(7):
            phase=k*2.41
            dist=h*rand(.065,.185) if k else 0
            q=tip+(ray*cos(phase)+side*sin(phase))*dist
            q+=up*h*rand(-.134,.057)*(.69 if parasol else 1)
            if k: branch([bow,q],.009*h,.006)
            width=h*rand(.064,.126)
            z=width*rand(.52,.81)*(.81 if parasol else 1)
            crown(q,(width,width*.89,z),'Stone pine' if parasol else 'Olive')
            for m in range(29):
                ang=rand(0,2*pi)
                slope=rand(-.96,1)
                span=sqrt(1-slope*slope)*width*rand(.86,1.23)
                start=q+Vector((span*cos(ang),.93*span*sin(ang),z*slope))
                shade=choose([0,1,1,2] if parasol else [3,4,5,5])
                for offset in [-.86,0,.83]:
                    sprig(start,h*rand(.022,.047),ang+offset,shade,slope+rand(-.61,.86))

# Planting beds between the access lanes and the western condenser bank.
for x,d,h in [(-9.78,0,2.52),(-8.64,1,3.27),(-10.61,1,2.97),(-9.21,4,2.08),(-10.97,4.91,2.92)]:
    slab(x,d,.082,.936,.977,.151,'Concrete')
    cypress(xyz(x,d,0),h)
    for k in range(7):
        a=k*pi*2/7
        pos=xyz(x+cos(a)*.3,d+sin(a)*.33,.14)
        crown(pos,(.237,.223,rand(.169,.357)),'Olive')
        tuft(pos,.354,.423,32,1)
slab(-9.64,-1.263,.048,4.4,.137,.083,'Limestone')
for x,d,h,kind in [(-8.62,-27,4.74,'olive'),(8.82,-29,5.73,'pine'),
                   (-8.86,-52,5.96,'pine'),(8.4,-51,5.05,'olive'),
                   (-2.8,-41,3.1,'olive'),(6.69,-19,2.5,'olive')]:
    tree(xyz(x,d,ground(x,d)),h,kind)
for d,offset,h in [(-14,4.21,2.21),(-17.4,-4.987,2.54),(-17,3.76,2.83),
                   (-22,3.76,2.79),(-24,4.87,3.18),(-25.9,3.91,2.37),
                   (-31,-3.89,3.32),(-34,-4.37,2.44),(-36,-4.12,2.92),
                   (-45.5,-4.038,2.58),(-47,-5.47,3.37),(-49,-3.89,2.48)]:
    x=road(d)+offset
    cypress(xyz(x,d,ground(x,d)),h)
if wide:
    for i in range(22):
        x,d=choose([-1,1])*rand(11.1,22.6),rand(-45,-14)
        tree(xyz(x,d,ground(x,d)),rand(2.64,5.34),choose(['olive','pine']))
for x,d,h in [(-19.76,-1.38,2.85),(-18.24,-1.38,2.47),(-15.37,-1.38,1.94),
              (19.58,-2.83,2.23),(20.97,-2.83,3.18)]:
    slab(x,d,.073,1.24,1,.137,'Concrete')
    cypress(xyz(x,d,.096),h)
    for k in (-1,1):
        crown(xyz(x+k*.36,d,.24),(.33,.29,.24),'Olive')
sprays.flush('Wind • Coastal foliage')

# Drought-tolerant ground cover in drifts, interrupted by patches of bare ochre.
rng.seed(169)
for i in range(168 if wide else 133):
    x,d=rand(-radius,radius),rand(road_start+3,-12)
    if clearance(x,d)<3.11: continue
    m=choose(['Olive','Stone pine','Olive'])
    for j in range(5):
        a,b=x+rand(-.57,.57),d+rand(-.57,.57)
        p=xyz(a,b,ground(a,b))
        r=rand(.132,.49)
        crown(p,(r,1.29*r,r*rand(.57,.94)),m,'Hillside scrub')
        tuft(p,1.33*r,1.14*r,25,1 if i%3 else 2)

rng.seed(218)
for i in range(5560):
    x,d=rand(-radius,radius),rand(road_start+1,-10)
    if clearance(x,d)<2.17: continue
    p=xyz(x,d,ground(x,d)-.026)
    if i%30==0:
        r=rand(.22,.86)
        if clearance(x,d)>2.31+r*1.4:
            rock(p,(r,r*1.18,r*.76))
    else:
        clump=sin(.6*x+.12*d)+cos(d*.71-x*.26)
        tuft(p,rand(.19,.54),rand(.26,.62),23,2 if clump>1.33 else (1 if clump<-.83 else 0))

# Succulent rosettes along the rocky bank.
def agave(x,d,size):
    p=xyz(x,d,ground(x,d)-.05)
    for j in range(19):
        az=j*2.4+rand(-.17,.17)
        v=Vector((cos(az),sin(az),0))
        u=Vector((-sin(az),cos(az),0))
        length=.21+.75*j/19
        end=p+(v*length+up*(1.41-length))*size*rand(.86,1.12)
        mid=p.lerp(end,.43)+up*.11*size
        width=u*.105*size
        ridge=(up*length-v*(1-length))*.067*size
        mesh('Agave',[p,mid+width,mid+ridge,mid-width,end],
             [(0,1,2),(0,2,3),(4,2,1),(4,3,2)],'Blue agave')


rng.seed(327)
for i in range(52):
    d=rand(road_start+3,-25)
    x=road(d)+choose([-1,1])*rand(3.44,7.8)
    if abs(x)<radius: agave(x,d,rand(.56,1.07))
for x,d,size in [(-5.8,-57,1.77),(6.56,-58,1.26),(-.91,-45,1.24),
                 (-6.2,-39,1.21),(4.1,-28,1.14),(-11.06,-31,1.55)]:
    agave(x,d,size)


def flowering_bank():
    """Tall yellow candelabra above the blue-green rosettes, with carmine oleanders."""
    stems = Frame('Wind • Agave blossom')
    look = Random(2073)
    surface('Agave stem','708246')
    surface('Agave buds','ffbd37')
    surface('Adelfa','e7516b')
    surface('Adelfa clara','ff9b9d')
    for sign,d,offset,h in ((-1,-19.31,3.94,2.76),(1,-21.33,4.94,2.29),
                            (-1,-32.24,4.71,3.51),(1,-42.15,4.76,3.08),(-1,-55.6,3.93,2.626)):
        x=road(d)+sign*offset
        agave(x,d,.417*h)
        stem=stems.child(x,d,ground(x,d))
        stem.tube((0,0,.14),(.121,0,h),.068,'Agave stem',.021,6)
        for j in range(12):
            a = j*2.4
            z = h*(.591+.033*j)
            r = (.186-.012*j)*h
            u, v = .121*z/h+r*cos(a), r*sin(a)
            stem.line([(.121*z/h,0,z),(u,v,z+.053),(u,v,z+.166)],.024,'Agave stem',5)
            for i in range(4):
                stem.lump(u+.079*cos(i*1.57),v+.079*sin(i*1.57),z+.186,.066,.052,.089,'Agave buds',look,5,2)
    for side,depth in ((1,-15.74),(-1,-21.7),(1,-27.86),(-1,-35.28),(1,-47.49)):
        for j in range(5):
            d = depth-.473*j
            x = road(d)+side*cross_section(d)*look.uniform(2.624,3.34)
            bush = stems.child(x,d,ground(x,d))
            r = look.uniform(.293,.49)
            bush.lump(0,0,r*.719,r,r*.929,r,'Coastal scrub',look,8,4)
            for i in range(15):
                a = 2.4*i
                t = look.uniform(.24,1.26)
                size = look.uniform(.059,.112)
                bush.lump(r*cos(a)*sin(t),r*sin(a)*sin(t),r*(.695+cos(t)),size,size,size*.753,
                          look.choice(('Adelfa','Adelfa clara')),look,5,3)
    finish()


field_state=rng.getstate()
flowering_bank()
rng.setstate(field_state)

# Clumps of sea lavender and straw-coloured grass between the stones.
blooms=Batch([foliage('Wildflower '+h,h) for h in ('747e47','d8b760','93558d','cf85a7','eaaf57')])
for i in range(139):
    x,d=rand(-radius,radius),rand(road_start+3,-21)
    if clearance(x,d)<3.13: continue
    straw=i%3==0
    for j in range(31):
        a=j*2.398
        dx=rand(.14,.83)*cos(a)
        dy=rand(.14,.75)*sin(a)
        p=xyz(x+dx,d+dy,ground(x+dx,d+dy)-.024)
        q=p+xyz(dx*.16,dy*.23,rand(.25,.56))
        tip=q+xyz(dx*.14,dy*.09,rand(.127,.22))
        blooms.leaf(p,q,.013,1-yaw,0)
        blooms.leaf(q,tip,.039,-yaw,choose([1,4,4] if straw else [2,2,3]))
blooms.flush('Wind • Sea lavender')

# --- The bay behind the plant -------------------------------------------------------------
#
# The app hangs the painted sky across the back of the bay, 37 m behind the plant. The old town on its
# rock, the hill on the left, the railway between them and the gas terminal are modelled in front of that.
# The water goes on to its own horizon, and everything painted rises from that line. `u` is the place in
# the frame (metres right of the middle), h the height above the horizon.

import bmesh
import numpy as np
import backdrop as bd
from city_kit import city_parts
from civic import lathe, rings
from hillside import C, S
from mathutils.bvhtree import BVHTree

group('12  •  Peñón')
bd.air(dawn='c39fac', day='98bbdf', evening='c0a2ae', dusk='7c6590', night='273965')
lens, sea = bd.Lens(), -1.1
horizon = (.5-lens.see(0,57.5,sea)[1])*lens.rise
whim = Random(1492)


def tierra(name, soil, dust, rock_, seam, bush, haze, *, scrub=.62, cliff=(.84,.66)):
    """Dry ground: earth and thyme on the level, bare limestone where it is steep."""
    g = bd._Graph(surface(name,soil,.94))
    lean = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    rough = g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.4),.5),.3)
    steep = g.node('MapRange',g.math('ADD',lean,rough),*cliff,0.,1.).outputs[0]
    level = g.blend(g.node('MapRange',g.noise(.62,4.),.38,.62,0.,1.).outputs[0],color(soil),color(dust))
    level = g.blend(g.node('MapRange',g.noise(4.6,4.),.5,.58,0.,scrub).outputs[0],level,color(bush))
    face = g.blend(g.node('MapRange',g.noise(1.,4.,(.7,.7,6.4)),.38,.62,0.,1.).outputs[0],color(rock_),color(seam))
    g.set(g.bs.inputs['Base Color'],g.blend(steep,level,face))
    lump = g.node('Bump')
    g.set(lump.inputs['Height'],g.noise(3.1,5.))
    lump.inputs['Strength'].default_value, lump.inputs['Distance'].default_value = .6, .12
    g.set(g.bs.inputs['Normal'],lump.outputs[0])
    bd._fade(material(name),haze,.1)
    return name


soils = [[],[]]


def terrain(X, D, Z, mat):
    """A height field from arrays, ordered like grid_mesh. Its steep faces keep their edges."""
    nx, ny = X.shape
    vs = [xyz(*p) for p in np.stack((X,D,Z),-1).reshape(-1,3).tolist()]
    fs = [(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]
    k = len(soils[0])
    soils[0].extend(vs)
    soils[1].extend(tuple(k+q for q in f) for f in fs)
    for face in mesh('Headland',vs,fs,mat,True).data.polygons:
        face.use_smooth = face.normal.z > .8


def ravines(X, D, seed, size=1.):
    """Water-worn furrows, -1 at the bottom, that run down towards the viewer."""
    bend = .5*bd._noise(X*.7,D*.7,seed+8)
    h, a, b = bd._gullies(X/size+bend,D/size*.45,.18+0*X,1.+0*X,seed)
    f, _, _ = bd._gullies(X/size*2.3,D/size,.3*a,1.+.3*b,seed+3)
    return (.6*h+.4*f-.6)*(.75+.8*bd._noise(X*.42,D*.42,seed+5))


def coastline(ring, X, D):
    """Distance to a rounded outline, positive on land."""
    for _ in range(3):
        ring = [(a+t*(p-a),b+t*(q-b)) for (a,b),(p,q) in zip(ring,ring[1:]+ring[:1]) for t in (.25,.75)]
    best, land = np.full(X.shape,1e9), np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(ring,ring[1:]+ring[:1]):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0,1)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
        if v:
            land ^= ((b > D) != (q > D)) & (X < a+u*(D-b)/v)
    return np.where(land,best,-best)


def stepped(H, step, share):
    """Dry-stone terraces: level beds with a wall between them."""
    k = np.floor(H/step)
    f = H/step-k
    return H*(1-share)+share*step*(k+.14*f+.86*np.clip((f-.72)/.28,0,1))


# The old town climbs its rock from the harbour on the left. The far side drops sheer into the sea.
X, D = np.meshgrid(np.linspace(-11.2,-2.5,112),np.linspace(29.4,36.25,81),indexing='ij')
shore_ = coastline([(-10.1,31.7),(-9.,30.8),(-7.6,30.4),(-6.1,30.5),(-4.9,31.),(-3.9,31.9),(-3.4,33.2),(-3.3,34.8),(-3.6,35.7),
                    (-4.6,36.1),(-6.5,36.2),(-8.4,36.2),(-9.8,35.9),(-10.5,35.),(-10.5,33.4)],X,D)+.13*bd._fractal(X*.9,D*.9,5,3)
inland = np.maximum(0,shore_)
i, j = X+5.7, D-35.
r = np.hypot(i/np.where(i < 0,4.9,2.6),j/np.where(j < 0,5.,2.3))
hill = 3.35*np.clip(1-r**(1.25+1.7*np.clip(i/1.6,0,1)),0,1)
crag = .34+.8*np.clip((i+1.)/2.2,0,1)
H = crag*(1-np.exp(-(inland/.26)**2))+hill*np.clip(shore_/.9,0,1)+np.minimum(0,shore_)*1.7
H = stepped(H,.34,.7*np.clip((H-.5)/.4,0,1)*np.clip((3.3-H)/.5,0,1)*np.clip((.9-i)/.6,0,1))
H += np.clip(inland,0,1)*(.07*bd._fractal(X*.7,D*.7,3,4)+.04*bd._fractal(X*2.1,D*2.1,7,3))
H += .34*ravines(X,D,11,1.1)*np.clip((i+.2)/1.2,0,1)*np.exp(-((inland-.35)/.5)**2)
summit = np.clip(1.75-np.hypot((X+5.75)/1.45,(D-35.05)/.8),0,1)
H += (3.62-H)*summit*summit*(3-2*summit)
terrain(X,D,sea+H,tierra('Peñón','b99c68','d3bb8c','cdb491','93795c','76804a',.05))

# The hill on the left hides the horizon behind it. Olives stand on old terraces between its spurs.
reach_ = -34.5 if wide else -23.5
front = ((-44,28.6),(-32,29.6),(-28.5,30.),(-26,31.1),(-23.6,31.7),(-21.,30.9),(-18.8,31.6),(-17.2,32.7),(-15.2,33.7),(-14.1,34.7),(-14.4,35.7),(-14.9,36.7))
X, D = np.meshgrid(np.linspace(reach_,-13.7,round((-13.7-reach_)/.095)),np.linspace(28.4,36.25,84),indexing='ij')
shore_ = coastline([*front,(-20,41),(-44,41)],X,D)+.24*bd._fractal(X*.6,D*.6,15,3)
inland = np.maximum(0,shore_)
ends = np.interp(X,*zip(*front[:9],(-14.2,36)))
climb = np.clip((D-ends)/(36.-np.minimum(ends,34.)),0,1)
crest = np.interp(X,(-40,-30,-26,-23.4,-21,-18.6,-17.,-15.9,-15.,-14.),(5.1,5.3,5.6,4.8,5.1,4.6,4.2,3.4,2.4,1.))
spur = bd._noise(X*.42+.16*D,D*0+3.,29)+.5*bd._noise(X*1.1-.2*D,D*.2,30)
H = .45*(1-np.exp(-(inland/.3)**2))+np.minimum(crest*climb**(1.05-.5*spur),2.2*inland)+np.minimum(0,shore_)*1.7
H += .55*spur*np.sin(pi*climb)*np.clip(inland,0,1)
beds = np.clip(2.4*bd._noise(X*.24+5.,D*.4,21)+.5,0,1)*np.clip((H-.6)/.4,0,1)*np.clip((3.7-H)/.6,0,1)
H = stepped(H,.38,.8*beds)
H += np.clip(inland,0,1)*(.2*bd._fractal(X*.45,D*.45,13,4)+.06*bd._fractal(X*1.7,D*1.7,17,3))
H += .5*ravines(X,D,23,2.2)*(1-beds)*np.clip(inland/.8,0,1)
terrain(X,D,sea+H,tierra('Bancales','9d9156','bcab74','bda786','8b785d','74803f',.14,scrub=.8,cliff=(.6,.42)))
tree_ = BVHTree.FromPolygons(*soils)


def footing(x, d, sunk=0.):
    hit = tree_.ray_cast(xyz(x,d,20),Vector((0,0,-1)))[0]
    return (hit.z if hit else sea)-sunk


# --- What people built there --------------------------------------------------------------

WHITES = ('fbf5e9','f6ecda','f1e4cd','fbf7ef')
TILES = ('b9694a','a85c40','c47a56')


def cube(b, x, d, z, w, l, h, turn, wall, roof=None):
    """A block without its underside. Returns a function that draws on its walls."""
    c, s = cos(turn), sin(turn)
    def at(u, v, q):
        return x+u*c-v*s, d+u*s+v*c, z+q
    vs = [at(u*w/2,v*l/2,q) for q in (0,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],wall)
    b.add(vs[4:],[(0,1,2,3)],roof or wall)

    def pane(side, u, q, a, e, mat):
        # side 0 looks towards the viewer, 1 to the right, -1 to the left
        k = .012
        p = [(u-a/2,q),(u+a/2,q),(u+a/2,q+e),(u-a/2,q+e)]
        b.face([at(i,-l/2-k,j) if not side else at(side*(w/2+k),side*i,j) for i,j in p],mat)
    pane.at = at
    return pane


def casa(b, x, d, w, l, h, turn, wall, *, tiled=True, lit=.42, z=None):
    """A whitewashed house with a few small windows, some of them lit at night."""
    z = min(footing(x+a*w,d+c*l) for a in (-.45,0,.45) for c in (-.45,.45)) if z is None else z
    pane = cube(b,x,d,z-.14,w,l,h+.14,turn,wall,whim.choice(('e6d3b8','efe2cd','d9c4a8')))
    for side, wide_ in ((0,w),(-1,l),(1,l)):
        n = max(1,round(wide_/.26))
        for i in range(n):
            for floor in range(1 if h < .46 else 2):
                if whim.random() < .3:
                    continue
                mat = bd._spark('ffb868',3.4) if whim.random() < lit else whim.choice(('4b545c','3f6a74','5a5148'))
                pane(side,(i+.5-n/2)*wide_/n+whim.uniform(-.03,.03),.24+.23*floor,.08,.15,mat)
    if tiled:
        a, e, t = w/2+.035, l/2+.035, h+.14
        ridge = [(-a+e*.9,0),(a-e*.9,0)] if w > l else [(0,-e+a*.9),(0,e-a*.9)]
        vs = [pane.at(u,v,t) for u,v in ((-a,-e),(a,-e),(a,e),(-a,e))]+[pane.at(u,v,t+.42*min(a,e)) for u,v in ridge]
        b.add(vs,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)] if w > l else [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],whim.choice(TILES))
    return z+h


taken = []


def free(x, d, r):
    if any(hypot(x-p,(d-q)*1.15) < r+t for p,q,t in taken):
        return False
    taken.append((x,d,r))
    return True


church_, castle_ = (-8.55,34.1), (-5.75,35.05)
taken += [(*church_,.72),(castle_[0]-.7,castle_[1],.75),(castle_[0]+.6,castle_[1],.75)]
b = city_parts()
for row in range(11):
    d0 = 31.05+.43*row
    for k in range(17):
        x, d = -10.2+.43*k+whim.uniform(-.13,.13)+.2*(row%2), d0+whim.uniform(-.1,.1)
        w, l, h = whim.uniform(.34,.56), whim.uniform(.34,.5), whim.choice((.28,.33,.38,.46,.52))
        low = min(footing(x+a*w,d+c*l) for a in (-.5,.5) for c in (-.5,.5))
        high = max(footing(x+a*w,d+c*l) for a in (-.5,.5) for c in (-.5,.5))
        if low < sea+.28 or high-low > .62 or low > sea+3.1 or whim.random() < .07 or not free(x,d,.44*w):
            continue
        turn = .1*(x+6.4)+whim.uniform(-.16,.16)
        casa(b,x,d,w,l,h+min(.2,high-low),turn,whim.choice(WHITES) if whim.random() < .86 else whim.choice(('e6bf8c','dfc49a','d9a588')),
             tiled=whim.random() < .6)
bd.put(b,'Pueblo viejo',0,0,0,haze=.07)

# The church stands on the left shoulder, so its bell tower shows against the bay.
b = city_parts()
base = min(footing(church_[0]+a,church_[1]+c) for a in (-.6,0,.6) for c in (-.3,.3))
pane = cube(b,.22,0,-.3,1.2,.66,1.02,0,'fbf5e9')
for a in (-.4,-.1,.2,.5):
    pane(0,a-.05,.62,.08,.2,bd._spark('ffb868',4.))
b.add([(p,q,e) for p in (-.42,.88) for q,e in ((-.38,.7),(0,1.),(.38,.7))],[(0,3,4,1),(1,4,5,2),(3,5,4),(0,1,2)],'b9694a')
pane = cube(b,-.52,-.16,-.3,.42,.42,2.02,0,'fbf5e9')
for side in (-1,0,1):
    for a in (-.09,.09):
        pane(side,a,1.6,.09,.24,bd._spark('ffc27a',5.))
pane(0,0,1.12,.1,.18,'5a4632')
pane(0,0,.3,.16,.36,'5a4632')
for e,w in ((.74,.46),(1.24,.47),(1.72,.5)):
    b.block(-.52,-.16,e,w,w,.05,'dfb98c')
lathe(b,-.52,-.16,[(1.74,.24),(1.8,.22),(2.12,.02)],'2f8f96',8,pi/8)
b.vertical(-.52,-.16,2.1,2.32,.012,'4c4d52',n=4)
b.block(-.52,-.16,2.24,.09,.014,.014,'4c4d52')
bd.put(b,'Iglesia',*church_,base,.12,haze=.07,flood=.45)

# A Moorish fort on the summit. Half of its walls have come down.
b = city_parts()
TAPIA, WORN = 'd8b98c', 'c3a077'


def wall_(a, c, h0, h1, t=.1, ragged=0.):
    """A battlemented wall between two plan points. A ruin loses its crest."""
    n = max(2,round(hypot(c[0]-a[0],c[1]-a[1])/.13))
    ux, uy = (c[0]-a[0])/n, (c[1]-a[1])/n
    s = hypot(ux,uy)
    vx, vy = -uy/s*t/2, ux/s*t/2
    tops = [h0+(h1-h0)*k/n-ragged*whim.random()*sin(pi*k/n) for k in range(n+1)]
    vs = [(a[0]+ux*k+e*vx,a[1]+uy*k+e*vy,q) for k,top in enumerate(tops) for e,q in ((-1,-.5),(1,-.5),(1,top),(-1,top))]
    fs = [(4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i) for k in range(n) for i in range(1,4)]
    b.add(vs,fs+[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)],WORN if ragged else TAPIA)
    if not ragged:
        for k in range(n):
            q = (tops[k]+tops[k+1])/2
            b.block(a[0]+ux*(k+.5),a[1]+uy*(k+.5),q+.035,.066,.066,.07,TAPIA)


def torre(x, y, w, h, mat=TAPIA, broken=False):
    pane = cube(b,x,y,-.5,w,w,h+.5,0,mat,'a98660')
    if broken:
        b.add([(x-w/2,y-w/2,h),(x-.1*w,y-w/2,h),(x-w/2,y+w/2,h),(x-w/2,y-w/2,h+.32),(x-w/2,y+w/2,h+.2)],
              [(0,1,3),(0,3,4,2),(1,2,4,3)],mat)
        return
    n = max(3,round(w/.12))
    for k in range(n):
        e = ((k+.5)/n-.5)*w
        for p,q in ((e,-w/2+.03),(e,w/2-.03),(-w/2+.03,e),(w/2-.03,e)):
            b.block(x+p,y+q,h+.04,.062,.062,.08,mat)
    pane(0,0,h+.5-.26,.05,.14,'5a4632')
    pane(1,0,h+.5-.26,.05,.14,'5a4632')


ring = [(-1.45,-.42),(-.35,-.66),(.8,-.6),(1.3,.12),(.55,.55),(-1.15,.42)]
wall_(ring[0],ring[1],.34,.4)
wall_(ring[1],ring[2],.4,.36,ragged=.2)
wall_(ring[2],ring[3],.42,.26,ragged=.3)
wall_(ring[3],ring[4],.3,.5,ragged=.3)
wall_(ring[4],ring[5],.5,.42)
wall_(ring[5],ring[0],.42,.34)
torre(*ring[0],.34,.72)
torre(*ring[1],.3,.6)
torre(*ring[2],.4,.86)
torre(*ring[3],.34,.4,WORN,True)
torre(.05,.24,.52,1.3,'dfc399')
torre(*ring[5],.32,.74)
torre(-.62,-.02,.3,.52,WORN,True)
b.vertical(.05,.24,1.3,1.74,.011,'8d8a86',n=4)
b.face([(.06,.24,1.72),(.31,.24,1.68),(.31,.24,1.56),(.06,.24,1.59)],'c5452f')
b.face([(.06,.242,1.59),(.31,.242,1.56),(.31,.242,1.68),(.06,.242,1.72)],'c5452f')
bd.put(b,'Alcazaba',*castle_,footing(*castle_)-.02,-.06,haze=.07,flood=.36)
# Its outer wall follows the slope down to the left. Only stumps are left of it.
b = city_parts()
way = [(-7.3,34.75),(-7.75,34.2),(-7.7,33.5),(-7.35,32.9),(-6.7,32.55)]
for k,((x,d),(p,q)) in enumerate(zip(way,way[1:])):
    n = 5
    for i in range(n):
        u, v = x+(p-x)*(i+.5)/n, d+(q-d)*(i+.5)/n
        cube(b,u,v,footing(u,v)-.3,hypot(p-x,q-d)/n+.01,.1,.3+whim.uniform(.16,.42),atan2(q-d,p-x),WORN)
    cube(b,p,q,footing(p,q)-.3,.25,.25,.3+whim.uniform(.4,.62),.1,TAPIA)
bd.put(b,'Muralla',0,0,0,haze=.07)

# A stone viaduct carries the coast railway from tunnel to tunnel across the strait.
x0, x1, d = -14.95, -9.75, 35.5
bd.put(bd.bridge(x1-x0,1.95,'stone',spans=7,width=.36,stone='cdb088',lights=False),'Viaducto',(x0+x1)/2,d,sea,0,haze=.1)
b = city_parts()
for x in (x0-.1,x1+.1):
    cube(b,x,d,sea+1.4,.5,.66,1.15,0,'bfa27a')
    b.add([(x+.253*s,d+.17*cos(a),sea+1.86+.2*sin(a)+.24) for s in ((1,) if x < -12 else (-1,)) for a in (k*pi/6 for k in range(7))]
          +[(x+(.253 if x < -12 else -.253),d+e,sea+1.8) for e in (-.17,.17)],[(0,1,2,3,4,5,6,7,8)],'2f2a28')
bd.put(b,'Túneles',0,0,0,haze=.08)

# The harbour under the town: sheds, two cranes, boats at the quay and a jetty of yachts.
group('12  •  Puerto')
bd._fade(surface('Escollera','a8957a',.95,texture=('6b5a4a',(1.6,1.6,2.2),.12)),.04)
quay_z = sea+.34
b = city_parts()
quay = [(-7.6,29.5),(-4.4,30.),(-3.7,31.),(-4.,32.4),(-8.6,31.9),(-8.7,30.2)]
mid = (sum(p[0] for p in quay)/6,sum(p[1] for p in quay)/6)
rings(b,[[(x+(x-mid[0])*k,d+(d-mid[1])*k,z) for x,d in quay] for z,k in ((sea-.7,.1),(quay_z-.1,0))],'Escollera')
rings(b,[[(x+(x-mid[0])*.012,d+(d-mid[1])*.012,z) for x,d in quay] for z in (quay_z-.1,quay_z+.02)],'cfc0a6')
for x,d,w in ((-5.35,30.95,1.15),(-6.75,30.85,1.05)):
    pane = cube(b,x,d,quay_z,w,.46,.34,.13,'efe2cd')
    for k in range(4):
        pane(0,(k-1.5)*w/4.3,.03,.15,.2,bd._spark('ffc27a',3.) if k%2 else '3f6a74')
    a, e = w/2+.03, .26
    b.add([pane.at(p,q,t) for p,q,t in ((-a,-e,.34),(a,-e,.34),(a,e,.34),(-a,e,.34),(-a,0,.46),(a,0,.46))],
          [(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'a85c40')
b.block(-9.35,29.35,sea+.13,1.9,.17,.06,'a88d6a')
for k in range(5):
    b.vertical(-10.2+.42*k,29.35,sea-.4,sea+.2,.03,'7d6a52',n=5)
bd.put(b,'Muelle',0,0,0,haze=.05)
for x,d,h,turn,tone in ((-4.75,30.4,1.75,2.5,'d8a53a'),(-7.7,29.95,1.6,.5,'3c7f8f')):
    bd.put(bd.crane(h,'slewing',tone=tone),'Grúa',x,d,quay_z,turn,haze=.04)


def barca(b, x, d, turn, l, tone, line, *, cabin=True, mast=.5, z=sea-.02):
    """A fishing boat, bow towards its local +x."""
    c, s = cos(turn), sin(turn)
    def at(p, q, h):
        return x+l*(p*c-q*s), d+l*(p*s+q*c), z+l*h
    plan = ((-.5,-.13),(-.1,-.17),(.25,-.13),(.5,0),(.25,.13),(-.1,.17),(-.5,.13))
    for (h0,f0),(h1,f1),mat in (((-.05,.8),(.12,.98),tone),((.12,1.),(.165,1.04),line)):
        rings(b,[[at(p*f,q*f,h+(.07*p if p > .3 and h > 0 else 0)) for p,q in plan] for h,f in ((h0,f0),(h1,f1))],mat)
    if cabin:
        pane = cube(b,*at(-.18,0,.16),.24*l,.17*l,.2*l,turn,'fbf5e9')
        pane(0,0,.1*l,.17*l,.06*l,bd._spark('ffd9a0',3.) if whim.random() < .6 else '3b4650')
    if mast:
        b.tube(at(.06,0,.12),at(.05,0,.12+mast),.011*l,'8a6d52',n=4)
        b.tube(at(.06,0,.2),at(.34,0,.12+.8*mast),.008*l,'8a6d52',n=3)


b = city_parts()
for x,d,turn,tone,line in ((-7.,29.15,.17,'f4efe4','2f7f9e'),(-6.05,29.35,.2,'2f6f8f','f4efe4'),(-5.15,29.5,2.95,'f4efe4','b8503a'),
                           (-3.35,30.6,1.2,'3b7f6a','f4efe4')):
    barca(b,x,d,turn,.8,tone,line)
for k in range(8):
    # Yachts on both sides of the jetty, moored stern to.
    x, near = -10.1+.42*(k//2)+.12*(k%2), k%2
    turn = -pi/2 if near else pi/2
    barca(b,x,29.35+(-.42 if near else .42),turn+whim.uniform(-.06,.06),.62,'fbf7ef',whim.choice(('2f5f86','b8503a','fbf7ef')),cabin=False,mast=0)
    y = 29.35+(-.44 if near else .44)
    b.vertical(x,y,sea+.05,sea+whim.uniform(.95,1.3),.012,'eceae4',n=4)
    b.tube((x,y,sea+.24),(x,y+(-.2 if near else .2),sea+.24),.013,'eceae4',n=4)
bd.put(b,'Barcos en el puerto',0,0,0,haze=.04)

# Boats out in the bay.
group('12  •  Bahía')
b = city_parts()
for x,d,turn,l,tone,line in ((-7.9,21.6,.35,1.35,'f4efe4','b8503a'),(-9.6,25.6,2.7,1.15,'2f6f8f','f4efe4'))+(
        ((23.6,19.,2.8,1.4,'f4efe4','2f7f9e'),(-23.9,24.6,.3,1.3,'f4efe4','b8503a')) if wide else ()):
    barca(b,x,d,turn,l,tone,line,mast=.55)
bd.put(b,'Traíñas',0,0,0,haze=.03)
for x,d,l,turn in ((-4.6,25.4,1.25,.3),)+(((-25.6,19.6,1.6,.25),(25.6,27.6,1.5,2.9)) if wide else ()):
    bd.put(bd.ship(l,'sail'),'Vela',x,d,sea,turn,haze=.03)

# --- The gas terminal ------------------------------------------------------------------------
#
# A carrier with four round tanks lies at the jetty inside the breakwater. Its cargo goes into the white
# storage tanks on the quay.

group('12  •  Terminal de gas')


def rounded(ob, limit=26):
    """Shade tanks and domes as round: faces that meet at a small angle share their light."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for edge in bm.edges:
        edge.smooth = len(edge.link_faces) == 2 and edge.calc_face_angle() < radians(limit)
    for face in bm.faces:
        face.smooth = any(edge.smooth for edge in face.edges)
    bm.to_mesh(ob.data)
    bm.free()


off = 1.3 if wide else 0.
quay_z = sea+.5
b = city_parts()
quay = [(15.9,32.9),(31.,32.4),(31.,35.65),(15.6,35.65),(15.3,34.5)]
rings(b,[[(x+off+(x-23)*k,d+(d-34.2)*k,z) for x,d in quay] for z,k in ((sea-.7,.05),(quay_z-.12,0))],'Escollera')
rings(b,[[(x+off+(x-23)*.004,d+(d-34.2)*.014,z) for x,d in quay] for z in (quay_z-.12,quay_z+.02)],'cfc0a6')
r = 1.05
for x in (17.2,19.65,22.1)+((24.55,) if wide else ()):
    x, d, z = x+off, 34.7, quay_z+.02
    lathe(b,x,d,[(z,r*1.07),(z+.1,r*1.07)],'a9a198',28)
    lathe(b,x,d,[(z+.1,r),(z+1.2,r)],'f3efe4',28,caps=False)
    lathe(b,x,d,[(z+1.2,r*1.02),(z+1.3,r*1.02)],'Coastal blue',28,caps=False)
    lathe(b,x,d,[(z+1.3+.34*sin(t),r*cos(t)) for t in (0,.3,.6,.9,1.2,1.5)],'f3efe4',28)
    lathe(b,x,d,[(z+1.62,.17),(z+1.74,.17)],'9daeb7',8)
    b.block(x+.62,d-.92,z+.72,.05,.05,1.45,'9daeb7')
    b.block(x+.5,d-.8,z+1.42,.44,.05,.05,'9daeb7')
    b.block(x+.62,d-.92,z+1.48,*([.06]*3),bd._spark('ffd9a0',7.))
rounded(bd.put(b,'Depósitos de gas',0,0,0,haze=.06))

# The jetty, with its loading arms between the ship and the quay.
b = city_parts()
deck, jx, jd = sea+.62, 12.4+off, 35.5
b.block((jx+15.8+off)/2,jd,deck,15.8+off-jx,.42,.07,'cfc6b8')
b.block(jx,jd,deck,1.9,.62,.1,'cfc6b8')
for x in (jx-.8,jx,jx+.8,jx+1.7,jx+2.6):
    for s in (-.18,.18):
        b.vertical(x,jd+s,sea-.5,deck,.045,'8f877e',n=6)
for s,mat in ((-.1,'9daeb7'),(.06,'Coastal blue')):
    b.tube((jx,jd+s,deck+.11),(16.4+off,jd+s,deck+.11),.04,mat,n=6)
for k,mat in enumerate(('9daeb7','Coastal blue','9daeb7')):
    x = jx-.45+.45*k
    b.vertical(x,jd-.05,deck,deck+.62,.045,mat,n=7)
    b.tube((x,jd-.05,deck+.6),(x+.04,jd+.1,deck+1.28),.032,mat,n=6)
    b.tube((x+.04,jd+.1,deck+1.28),(x+.02,jd-.72,deck+.86),.028,mat,n=6)
for s in (-1,1):
    lathe(b,jx+2.*s,jd-.25,[(sea-.4,.12),(deck-.1,.12),(deck-.1,.18),(deck,.18)],'b7ab9b',8)
bd.put(b,'Pantalán',0,0,0,haze=.06)

b = city_parts()
l, w = 6.7, 1.16
plan = ((-.5,-.36),(-.47,-.47),(.26,-.5),(.4,-.34),(.47,-.14),(.5,0),(.47,.14),(.4,.34),(.26,.5),(-.47,.47),(-.5,.36))


def casco(rows, mat, caps=True):
    rings(b,[[(x*l+(x > .3)*z*2.1*(x-.3),y*w*k,z) for x,y in plan] for z,k in rows],mat,caps)


casco(((-.3,.9),(.05,.955),(.09,.96)),'5d6b74')
casco(((.09,.961),(.44,.99)),'a5402f',False)
casco(((.44,.992),(.52,1.),(.53,.97)),'f4f1ea')
for x in (-1.05,.1,1.25,2.25):
    r = .56 if x < 2 else .46
    lathe(b,x,0,[(.5,r*1.02),(.66,r*1.02)],'d9d3c6',18,caps=False)
    lathe(b,x,0,[(.62+r*sin(t),r*cos(t)) for t in (.05,.3,.55,.8,1.05,1.3,1.5)],'f1e7d2',18)
    b.vertical(x,0,.6+r,.7+r,.05,'9daeb7',n=6)
b.block(.6,-.03,1.26,3.4,.07,.03,'9daeb7')
b.vertical(2.9,0,.5,1.35,.02,'f4f1ea',n=5)
z = .52
for k,(a,q,t) in enumerate(((.92,.92,.2),(.84,.86,.19),(.78,.82,.19),(.72,.82,.19),(.62,1.08,.2))):
    b.block(-2.42+.03*k,0,z+t/2,a,q*w,t,'f8f5ee')
    b.block(-2.42+.03*k,0,z+t*.55,a+.012,q*w+.012,.05 if k < 4 else .08,bd._spark('ffd08a',2.6) if k in (1,2,3) else '3b4650')
    z += t
b.block(-3.04,0,1.02,.28,.42,.98,'f8f5ee')
b.block(-3.04,0,1.36,.29,.43,.16,'Coastal blue')
b.vertical(-2.36,0,z,z+.42,.018,'f8f5ee',n=4)
b.block(-2.36,0,z+.28,.03,.34,.03,'f8f5ee')
b.block(-2.36,0,z+.43,*([.045]*3),bd._spark('ffe2b0',8.))
# The bow points to the left, out of the harbour.
rounded(bd.put(b,'Metanero',jx-.05,34.3,sea+.01,pi+.03,haze=.06))

# --- Power lines -------------------------------------------------------------------------------


def poste(b, x, d, z, h, turn, mat='6c767c'):
    """A lattice pylon. Returns the six ends of its cross-arms."""
    c, s = cos(turn), sin(turn)
    def at(p, q, t):
        return x+h*(p*c-q*s), d+h*(p*s+q*c), z+h*t
    feet = ((-1,-1),(1,-1),(1,1),(-1,1))
    rows = [(0,.12),(.3,.075),(.58,.036),(1.,.012)]
    for (t0,r0),(t1,r1) in zip(rows,rows[1:]):
        for k,(p,q) in enumerate(feet):
            b.tube(at(p*r0,q*r0,t0),at(p*r1,q*r1,t1),.0115*h,mat,n=3)
            i, j = feet[(k+1)%4]
            if t1 < 1.:
                b.tube(at(p*r0,q*r0,t0),at(i*r1,j*r1,t1),.0075*h,mat,n=3)
                b.tube(at(i*r0,j*r0,t0),at(p*r1,q*r1,t1),.0075*h,mat,n=3)
    ends = []
    for t,a in ((.62,.17),(.76,.21),(.9,.15)):
        for side in (-1,1):
            b.tube(at(0,0,t),at(side*a,0,t),.0095*h,mat,n=3)
            b.tube(at(0,0,t+.05),at(side*a,0,t),.008*h,mat,n=3)
            ends.append(at(side*a,0,t-.045))
    return ends


def cables(b, one, two, sag, r):
    for p,q in zip(one,two):
        way = [tuple(i+(j-i)*k/7-(sag*4*k/7*(1-k/7) if e == 2 else 0) for e,(i,j) in enumerate(zip(p,q))) for k in range(8)]
        for i,j in zip(way,way[1:]):
            b.tube(i,j,r,'6f7a82',n=3)


# From the cooling bank across the water to the hill on the left, and on into the mountains.
b = city_parts()
ends = [poste(b,x,d,footing(x,d)-.05,h,turn) for x,d,h,turn in ((-15.75,33.9,2.7,.95),(-18.1,35.4,2.5,1.15))]
start = [(-14.4+.3*(k%2),12.4,.9+.45*(k//2)) for k in range(6)]
cables(b,start,ends[0],1.1,.011)
cables(b,ends[0],ends[1],.12,.011)
bd.put(b,'Línea de alta tensión',0,0,0,haze=.08)

# --- Trees ---------------------------------------------------------------------------------------
#
# Umbrella pines around the fort and on the crest, olives along the terraces, cypresses among the houses.

grove = Random(202).uniform
crowns, leaves, tints, trunks = [], [], [], city_parts()


def copa(x, d, z, w, h, kind, n=7):
    """One small crown. It shares its vertices like the crowns of the old grove."""
    k = len(crowns)
    crowns.append(xyz(x,d,z-h))
    for j,(r,q) in enumerate(((.76,-.61),(1,.03),(.71,.69))):
        for i in range(n):
            a = 2*pi*i/n+j*.39
            span = r*w*grove(.78,1.18)
            crowns.append(xyz(x+span*cos(a),d+span*sin(a),z+h*(q+grove(-.19,.15))))
            p, t = k+1+j*n+i, k+1+j*n+(i+1)%n
            leaves.append((k,t,p) if j == 0 else (p-n,t-n,t,p))
            tints.append(kind)
    tip = len(crowns)
    crowns.append(xyz(x,d,z+h))
    for i in range(n):
        leaves.append((tip-n+i,tip-n+(i+1)%n,tip))
        tints.append(kind)


def pino(x, d, h):
    z, lean = footing(x,d), grove(-.12,.12)*h
    trunks.tube((x,d,z-.05),(x+lean,d,z+.72*h),.045*h,'Olive bark',.028*h,n=5)
    for k in range(6):
        a, r = 2.4*k, .24*h if k else 0
        copa(x+lean+r*cos(a),d+r*sin(a),z+h*(.8 if k else .9)+grove(-.03,.03)*h,h*grove(.2,.27),.13*h,0)


for x,d,h in ((-7.35,35.3,.85),(-7.05,35.6,.95),(-4.05,34.9,.9),(-3.95,35.5,.8),(-4.35,34.3,.75),(-7.75,35.,.7),(-9.6,35.2,.7)):
    pino(x,d,h)
for k in range(26 if wide else 11):
    x = grove(reach_+.5,-15.6)
    d = 35.7-grove(0,1.4)
    if footing(x,d) > sea+2.4:
        pino(x,d,grove(.7,1.15))
for k in range(3600 if wide else 1700):
    x, d = grove(reach_+.2,-14.6), grove(30.,35.85)
    z = footing(x,d)
    olives, thicket = (float(bd._noise(np.array(x*p+q),np.array(d*r),n)) for p,q,r,n in ((.24,5.,.4,21),(.9,2.,1.1,33)))
    t = ((z-sea)/.38)%1
    if z < sea+.6 or (not .14 < t < .55 if olives > 0. else thicket < .08) or not free(x,d,.11 if olives > 0. else .05):
        continue
    w = grove(.1,.15) if olives > 0. else grove(.07,.21)
    copa(x,d,z+(.85 if olives > 0. else .3)*w,w,(.85 if olives > 0. else .62)*w,1 if olives > 0. or thicket < .3 else 0)
for k in range(900):
    x, d = grove(-10.4,-3.3), grove(30.7,35.85)
    z = footing(x,d)
    if z < sea+.3 or not free(x,d,.075):
        continue
    if k%6 == 0:
        copa(x,d,z+.24,.055,grove(.24,.36),0)
    else:
        w = grove(.06,.13)
        copa(x,d,z+.5*w,w,.75*w,int(grove(0,1) > .5))
for name in ('Distant pines','Coastal scrub'):
    bd._fade(material(name),(30.,.05,37.,.16),.1)
mesh('Headland • pine and olive crowns',crowns,leaves,['Distant pines','Coastal scrub'],True,tints)
trunks.draw('Olive bark',0,0,0)

# A few white farms on the terraces and a row of fishermen's houses at the water.
b = city_parts()
for x,d in [(-16.9,33.3),(-17.5,33.),(-18.1,32.75),(-18.8,32.5),(-19.5,32.3),(-20.2,32.1),(-21.,32.),(-17.4,34.6),(-19.8,34.9)]+(
        [(-21.8,31.8),(-22.6,31.7),(-23.4,31.6),(-24.3,31.5),(-25.2,31.3),(-23.1,33.4),(-25.9,34.2),(-28.2,32.6),(-22.,35.3),(-27.2,35.4),(-30.4,33.8)] if wide else []):
    w = whim.uniform(.45,.7)
    while min(footing(x+a*w,d+c) for a in (-.5,.5) for c in (-.25,.25)) < sea+.2:
        d += .1
    drop = footing(x,d+.2)-min(footing(x+a*w,d-.2) for a in (-.5,0,.5))
    casa(b,x,d,w,whim.uniform(.4,.5),whim.choice((.36,.42,.5))+max(0,min(.4,drop)),whim.uniform(-.2,.1),whim.choice(WHITES),tiled=whim.random() < .7)
bd.put(b,'Cortijos',0,0,0,haze=.09)

for x,d,z,power,size in ((-6.1,30.35,-.05,17,.3),(-4.6,30.7,-.05,13,.3),(-9.,29.5,.05,9,.26),(-7.5,32.2,.75,15,.3),(-6.2,33.1,1.4,15,.3),(-8.95,33.3,1.,13,.3),
                         (12.9+off,35.15,.3,12,.3),(18.4+off,33.4,.35,20,.35),(20.9+off,33.4,.35,16,.35),(-18.6,31.95,-.1,13,.3)):
    lamp('Farola',xyz(x,d,z),power,size,'ffb469')

# --- The painted distance ---------------------------------------------------------------------
#
# The water ends 57 m behind the plant and the sky of this scene stands at 79 m. The ranges fit in between.
# The valley of the Guadalfeo opens under the evening sun. Right of it the coast ranges climb towards the
# snow of the Sierra Nevada, and all of them run out into the sea.

group('12  •  Sierra Nevada')
nearer = []


def sierra(name, d, deep, haze, line, left=-99., right=99., **options):
    """A range that rises from the sea between `left` and `right`, folded into `deep` metres of depth."""
    options = dict(dict(rugged=.62,treeline=1.05,extent=24. if wide else 16.5,rock=('a49286','7f7070'),cover=('75805c','988e62'),mist=.2,detail=.9),**options)
    found = bd.mountains(name,line,d,.5-horizon/lens.rise,haze=haze,**options)
    squeeze = deep/(d-found.points[...,1].min())

    def fold(p):
        # Slide along the line of sight, so the picture stays the same.
        u, top = lens.see(*p)
        q = d-(d-p[1])*squeeze
        x, z = lens.at(u,top,q)
        return (x,q,z), u, (.5-top)*lens.rise-horizon

    for i in range(found.points.shape[0]):
        for j in range(found.points.shape[1]):
            found.points[i,j] = fold(found.points[i,j])[0]
    form, ob = bmesh.new(), sc.objects['Valley • '+name]
    form.from_mesh(ob.data)
    gone = []
    for v in form.verts:
        p, u, shown = fold((C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z))
        v.co = xyz(*p)
        before, own = (max((float(np.interp(u,r.us,r.heights)) for r in rows),default=0.) for rows in (nearer,[found]))
        if not left < u < right or before > .5 and shown < min(before,own)-1.1:
            gone.append(v)
    bmesh.ops.delete(form,geom=gone,context='VERTS')
    form.to_mesh(ob.data)
    form.free()
    nearer.append(found)
    return found


coast, middle, high = dict(seed=5), dict(sky=.16,seed=8,cover=('5d6f50','7f8259'),mist=.26), dict(rugged=.85,sky=.3,mist=.34,treeline=.4,
    rock=('a79fab','857f90'),cover=('8f8a8e','9c9490'),seed=21)
if wide:
    near = sierra('Sierra del Chaparral',63.5,5.3,.32,[(-21,2.2),(-17.5,2.3),(-15.5,1.9),(-13.4,1.6),(-11.4,1.2),(-9.8,.6),(-8.8,.2),(-7.7,.1),(-6.7,.3),
        (-5.2,.95),(-3.6,1.5),(-2.,1.2),(-.4,.8),(1.4,1.1),(3.2,.9),(5.2,.55),(6.8,.25),(7.8,.0),(9.2,-.9)],right=9.1,**coast)
    sierra('Los Guájares',70.,5.8,.43,[(-21,3.3),(-18.2,3.6),(-15.8,3.),(-13.4,2.4),(-11.2,1.4),(-9.6,.5),(-8.6,.0),(-7.7,-.1),(-6.8,.15),(-5.6,1.4),(-4.3,2.5),
        (-3.,2.1),(-1.4,1.5),(.4,2.1),(2.,2.7),(3.6,2.1),(5.2,1.9),(6.8,1.2),(8.4,.5),(9.6,.0),(11.,-.9)],right=10.9,**middle)
    sierra('Sierra Nevada',78.,7.,.59,[(-21,3.4),(-17,4.1),(-14.4,3.4),(-12,2.2),(-10,.6),(-8.8,.0),(-7.7,-.3),(-7.,.0),(-6.,1.4),(-4.4,2.9),(-2.6,4.),(-2.,3.6),(-.4,3.8),(1.4,4.4),
        (2.6,4.45),(4.,4.),(5.2,4.1),(5.9,3.5),(7.6,2.6),(9.,1.5),(10.4,.6),(11.2,.0),(12.4,-1.1)],right=12.2,snow=2.5,**high)
    cape = sierra('Cabo Sacratif',63.,4.6,.22,[(12.2,-.5),(12.7,.15),(13.2,.5),(14,.66),(15.4,.75),(16.8,1.),(18.2,1.3),(19.4,1.45),(21,1.6)],left=12.4,rugged=.5,seed=3)
    isles = [(11.35,.62,.4),(12.2,.26,.17)]
else:
    near = sierra('Sierra del Chaparral',63.5,5.3,.32,[(-14,2.5),(-12,2.3),(-10.8,1.9),(-9.8,1.4),(-8.9,.85),(-7.7,.55),(-6.7,.75),(-5.4,1.2),(-4.3,1.6),(-3.3,1.4),
        (-2.2,1.),(-1.2,.75),(.2,1.),(1.3,.8),(2.3,.5),(3.2,.25),(3.9,.0),(4.9,-.9)],right=4.8,**coast)
    sierra('Los Guájares',70.,5.8,.43,[(-14,3.1),(-12.4,3.2),(-11,2.6),(-9.8,1.6),(-8.8,.75),(-7.7,.45),(-6.8,.8),(-5.9,1.7),(-4.9,2.5),(-3.9,2.1),(-2.7,1.6),(-1.4,1.95),
        (-.2,2.4),(1.,2.),(2.,1.95),(3.2,1.3),(4.2,.6),(4.9,.1),(5.9,-.9)],right=5.8,**middle)
    sierra('Sierra Nevada',78.,7.,.59,[(-14,3.7),(-12,3.3),(-10.6,2.2),(-9.5,1.),(-8.6,.4),(-7.7,.1),(-7.,.5),(-6.2,1.7),(-5.,3.),(-3.9,3.75),(-3.5,3.35),(-2.3,3.6),(-1.1,4.1),
        (-.3,4.05),(.5,3.7),(1.1,3.8),(1.6,3.2),(2.8,2.6),(4.,1.7),(5.,.8),(5.8,-.1),(6.4,-.8),(6.8,-1.4)],right=6.7,snow=2.4,**high)
    cape = sierra('Cabo Sacratif',63.,4.6,.22,[(6.9,-.5),(7.3,.1),(7.7,.42),(8.3,.55),(9.2,.62),(10.2,.85),(11.2,1.05),(12.2,1.2),(14,1.4)],left=7.05,rugged=.5,seed=3)
    isles = [(6.25,.42,.3),(6.86,.17,.13)]


def above(u, h, d):
    """The point at depth d that shows h above the horizon."""
    x, z = lens.at(u,.5-(horizon+h)/lens.rise,d)
    return x, d, z


def foothold(row, u, h):
    """The lowest place on the front of a range that shows h above the horizon."""
    k = int(np.argmin(np.abs(row.us-u)))
    shown = [(.5-lens.see(*p)[1])*lens.rise-horizon for p in row.points[k]]
    j = max((j for j,v in enumerate(shown) if v >= h),default=int(np.argmax(shown)))
    return tuple(float(v) for v in row.points[k,j])


# White villages along the far shore and on the slopes.
b = city_parts()
wall, roof = [bd._pale(t) for t in ('f7efe0','efe0c8','e8d2b4')], bd._pale('b06a4c')
size = 1/lens.scale(60.)
spots = ((-8.7,.5,.08,22),(-6.9,.5,.08,28),(-4.9,.3,.75,14),(.4,.8,.08,56),(2.,.4,.08,18),(-10.5,.3,1.,18)) if not wide else (
    (-9.4,.6,.08,26),(-6.9,.7,.08,30),(1.4,.9,.08,64),(3.1,.5,.08,24),(6.,.5,.06,18),(-12.6,.4,.7,22),(-15.8,.35,1.1,20),(-2.2,.4,.75,18))
for u0,wide_,h0,n in spots:
    for _ in range(n):
        u, up_ = u0+whim.gauss(0,wide_*.6), h0+abs(whim.gauss(0,.1))
        x, d, z = foothold(near,u,up_)
        w, h = whim.uniform(.08,.16)*size, whim.uniform(.07,.11)*size
        pane = cube(b,x,d-.05,z-.5*h,w,.7*w,1.7*h,0,whim.choice(wall),roof if whim.random() < .5 else None)
        for a in (-.25,.25):
            if whim.random() < .6:
                pane(0,a*w,.75*h,.2*w,.45*h,bd._lantern('ffbe6a',3.) if whim.random() < .75 else bd._pale('5a5a60'))
bd.put(b,'Pueblos blancos',0,0,0,haze=.24,paint=True)
for u,up_,h in ((.5,.2,.62),(-10.45,1.05,.5)) if not wide else ((1.4,.2,.7),(-15.8,1.2,.6)):
    x, d, z = foothold(near,u,up_)
    b = city_parts()
    pane = cube(b,0,0,-.1,.22,.22,.9,0,wall[0])
    pane(0,0,.66,.09,.16,bd._lantern('ffbe6a',3.))
    lathe(b,0,0,[(.8,.13),(1.,.01)],roof,6)
    cube(b,.34,.05,-.1,.6,.34,.5,0,wall[0],roof)
    bd.put(b,'Campanario',x,d-.3,z,haze=.24,paint=True,scale=h*size)

# Pines and the lighthouse on the cape.
b = city_parts()
needle, bark = bd._pale('4f6340'), bd._pale('6b5646')
size = 1/lens.scale(62.)
start = 13.9 if wide else 8.35
for k in range(64 if wide else 34):
    u, t = whim.uniform(start,20.4 if wide else 13.2), abs(whim.gauss(0,.12))
    x, d, z = cape.slope(u,t) if t > .06 else cape.crest(u)
    h = whim.uniform(.26,.44)*size
    b.vertical(x,d,z-.1*h,z+.75*h,.05*h,bark,n=4)
    for i in range(3):
        a = 2.1*i+u
        lathe(b,x+.2*h*cos(a),d+.1*h*sin(a),[(z+.62*h,.1*h),(z+.72*h,.3*h),(z+.86*h,.26*h),(z+.96*h,.06*h)],needle,7,a)
bd.put(b,'Pinar',0,0,0,haze=.2,paint=True)
x, d, z = cape.crest(13.35 if wide else 7.8)
bd.put(bd.lighthouse(1.3*size,wall='f7f1e4',bands=None),'Faro',x,d-.05,z-.1,haze=.12,paint=True)
b = city_parts()
cube(b,.5,0,-.2,.62,.3,.46,0,wall[0],roof)(0,0,.34,.2,.12,bd._lantern('ffbe6a',3.))
bd.put(b,'Casa del farero',x,d-.06,z,haze=.14,paint=True,scale=size)

# Two islets on the horizon.
for k,(u,w,h) in enumerate(isles):
    b = city_parts()
    n = 24
    line = [2*i/n-1 for i in range(n+1)]
    tall = [h*(1-abs(a)**3.2)*(.62+.38*exp(-((a+.3-.5*k)/.3)**2)+.12*float(bd._noise(np.array(5.*a),np.array(k+.5),7))) for a in line]
    vs = [above(u+w*a,q,60.-.4*(e == 0)) for a,t in zip(line,tall) for e,q in enumerate((-.5,.5*t,t))]
    for j,tone in enumerate(('a8977c','8f8c66')):
        b.add(vs,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(n)],bd._pale(tone))
    bd.put(b,'Islote',0,0,0,haze=.36,paint=True)

# The power line crosses the slopes behind the hill, smaller at every step.
b = city_parts()
row = [(-13.2,1.05,1.),(-11.9,.85,.86),(-10.9,.62,.74),(-10.1,.4,.64)] if wide else [(-11.6,1.5,.95),(-10.7,1.2,.82),(-9.95,.9,.7),(-9.35,.62,.58)]
last = None
for u,up_,h in row:
    x, d, z = foothold(near,u,up_)
    ends = poste(b,x,d-.2,z-.05,h*size,.7,'70767c')
    if last:
        cables(b,last,ends,.05*size,.008*size)
    last = ends
bd.put(b,'Torres en la sierra',0,0,0,haze=.2,paint=True)
