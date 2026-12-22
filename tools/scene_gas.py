"""Coastal combined-cycle station. Executed by landscapes.py with its shared builders."""
from random import Random
from math import radians
from hillside import aim_camera, color, foliage, key, moments, solar_position

wide = 'wide' in args
distance, centre, target = (178.,.33,4.05) if wide else (218.,.84,3.72)
elevation = 13.4
tilt = radians(elevation)
aim_camera(xyz(centre,-distance*cos(tilt),target+distance*sin(tilt)),elevation,distance+80)
radius = 24.6 if wide else 20.1
group('10  •  Costa del Sol')
surface('Macchia', 'bc9c5c', texture=('636b36', (.63,.84,1.3), .062))
limestone=surface('Chalk bluff','ccac72',texture=('535e31',(1.69,2.14,4.2),.14))
bluff_colors=next(n.color_ramp for n in limestone.node_tree.nodes if n.type=='VALTORGB')
bluff_colors.elements.new(.45).color=color('838040')
bluff_colors.elements.new(.574).color=color('b4995e')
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

# A broad open bay, a low peninsula, a seaside village and the breakwater.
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
for name in ('Chalk bluff','Limewashed','Pantiles','Distant pines','Coastal scrub','Breakwater'):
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


def shore(x):
    return 41.3+1.15*sin(x*.76)+.38*cos(2.55*x)


def bluff(x,d):
    slope=min(1,max(0,(d-shore(x))/10))
    crest=.62+(-x-4)*.169+.187*sin(x*.93)+.21*cos(1.8*x+.27*d)
    # Keep the leading mesh edge below the soundings, including wave troughs.
    falloff=max(0,shore(x)-d)*.32+max(0,d-51.7)**2*.27+max(0,x+3.6)**2*.56
    return -1.16+slope*crest+.089*sin(x+.79*d)+.023*cos(5*d-3*x)-falloff


grid_mesh('Headland',300,103,lambda i,j: xyz(i*.12-37.6,39+j*.166,bluff(i*.12-37.6,39+j*.166)), 'Chalk bluff')

# Dwellings arranged on short, winding streets with gardens in between.
def casita(x,d):
    w,l,h=rand(.28,.58),rand(.35,.62),rand(.14,.42)
    angle=rand(-.64,.46)
    p=xyz(x,d,bluff(x,d)+h)
    def local(u,v,z):
        return p+xyz(u*cos(angle)-v*sin(angle),u*sin(angle)+v*cos(angle),z)
    # Carry the seaward corners down into the undulating rock.
    foot=min(bluff(x+u*cos(angle)-v*sin(angle),d+u*sin(angle)+v*cos(angle))
             for u in (-w/2,w/2) for v in (-l/2,l/2))
    depth=max(h+.26,p.z-foot+.14)
    box(p-up*(depth*.5),(w,l,depth),'Limewashed',0,angle-yaw)
    if rand(0,1)>.32:
        # Low, hipped roofs. The fascia sits just outside the stucco walls.
        a,b=w*.56,l*.54
        roof=[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a*.53,0,.097),(a*.53,0,.097)]
        mesh('Terracotta',[local(*v) for v in roof],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Pantiles')
    else:
        box(p,(w+.032,l+.032,.039),'Limewashed',0,angle-yaw)
        box(local(-w*.2,.06,.051),(.11,.19,.086),'Limewashed',0,angle-yaw)
    for offset in [-.24,.24]:
        pane=choose(['Slate','Strip','Blue glass','Slate'])
        box(local(w*offset,-l*.51,-.093),(.054,.019,.085),pane,0,angle-yaw)


for j in range(6):
    x=-30.2
    while x<-4.9:
        x+=rand(.44,.81)
        d=max(shore(x)+1.25,43.16)+j*.83+.46*cos(x+1.76*j)+rand(-.21,.21)
        if sin(x*1.67+j*.84)+rand(-.7,1.26)>.06 and (x<-6 or j<3):
            casita(x,d)

# A patchwork of olives, shrubs and tall cypress follows the coast.
# Reuse one indexed mesh for the crowns across the village.
grove=Random(202).uniform
trees,faces,tints=[],[],[]
def crown(p,w,h,kind):
    k=len(trees)
    axis=xyz(grove(-.26,.26)*w,grove(-.24,.24)*w,h)
    trees.append(p-up*h)
    n=7
    for j,(r,z) in enumerate(((.76,-.61),(1,.03),(.71,.69))):
        for i in range(n):
            u=2*pi*i/n+j*.39
            span=r*w*grove(.78,1.18)
            trees.append(p+axis*(z+grove(-.19,.15))+xyz(span*cos(u),span*sin(u),0))
            q=k+1+j*n+i
            t=k+1+j*n+(i+1)%n
            faces.append((k,t,q) if j==0 else (q-n,t-n,t,q))
            tints.append(kind)
    tip=len(trees)
    trees.append(p+axis)
    for i in range(n):
        faces.append((tip-n+i,tip-n+(i+1)%n,tip))
        tints.append(kind)

for i in range(638):
    x,d=rand(-31.5,-3.7),rand(42.3,52.1)
    p=xyz(x,d,bluff(x,d))
    if i%7==0 and d<49:
        w=rand(.036,.061)
        crown(p+up*.21,w*1.09,rand(.2,.46),0)
    elif d>48 or cos(x*1.74+.66*d)>.25:
        w=rand(.079,.178)
        rod(p-up*.105,p+up*(w*.83),w*.097,'Olive bark',w*.04,5)
        for j in range(5):
            a=2.4*j+.44*i
            origin=p+xyz(cos(a)*.56*w,sin(a)*.65*w,grove(.36,.94)*w)
            crown(origin,w*grove(.47,.81),w*grove(.45,.87),int(grove(0,1)>.56))
for i in range(716):
    x,d=grove(-31.1,-4.85),grove(42.9,51.45)
    if cos(1.481*x+2.31*d)+sin(.63*d+x)<-.58:continue
    for j in range(3):
        u=x+grove(-.13,.13)
        v=d+grove(-.15,.15)
        w=grove(.046,.117)
        crown(xyz(u,v,bluff(u,v)+.012),w,w*grove(.4,.92),int(j!=1))
mesh('Headland • pine and olive crowns',trees,faces,['Distant pines','Coastal scrub'],True,tints)

# The campanario stands out above the row of whitewashed homes.
p=xyz(-7.84,47.1,bluff(-7.84,47.1))
box(p+up*.36,(.34,.34,1.12),'Limewashed',0,-yaw)
box(p+up*.79,(.4,.4,.057),'Limewashed',0,-yaw)
box(p+up*.992,(.23,.23,.19),'Slate',0,-yaw)
for dx in [-.135,.135]:
    for dy in [-.135,.135]:
        box(p+xyz(dx,dy,.992),(.07,.07,.2),'Limewashed',0,-yaw)
box(p+up*1.1,(.39,.39,.07),'Limewashed',0,-yaw)
rod(p+up*1.127,p+up*1.34,.268,'Pantiles',.024,4)
rod(p+up*1.32,p+up*1.45,.018,'Brass')
lamp('Belfry',p+xyz(0,-.42,.711),3,.31,'ffd796',p+up*.94)
for x in [-14.33,-9.88,-6.44,-5.18]:
    lamp('Village lane',xyz(x,43.81,bluff(x,43.81)+.52),8,.26,'ffb776')

# Sheltered harbour protected by a low arm of irregular limestone armour.
def riprap(x,d,z,r):
    stone=rock(xyz(x,d,z),(r,r*1.14,r*rand(.45,.9)))
    stone.data.materials[0]=material('Breakwater')


for i in range(154):
    x=-19+i*.098
    riprap(x,shore(x)+rand(.08,.64),-1.114,rand(.114,.347))
for i in range(64):
    x,d=rand(-4.92,-3.36),rand(42,51)
    riprap(x,d,bluff(x,d),rand(.103,.313))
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
