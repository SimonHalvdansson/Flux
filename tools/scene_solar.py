"""Solar polder. Executed in the landscapes.py namespace."""

from math import degrees
from random import Random
from hillside import aim_camera, color, key, moments, palettes, pitch

# Keep the polder level and pitch the camera down over the oblique grid.
# In portrait the dashboard leaves a narrow strip for the switchyard and
# its surrounding panels. Step back to show the array on all four sides.
portrait = 'wide' not in args
rise = .154
turn = .581
across = xyz(1, 0, 0)
depth = xyz(0, 1, 0)
normal = up
row = cos(turn)*across - sin(turn)*depth
aisle = sin(turn)*across + cos(turn)*depth
origin = 2.36*up
orientation = Matrix((row, aisle, normal)).transposed().to_euler()
track = 14.716
level = Matrix.Rotation(-rise, 3, across)
distance, shift = (132, 1.8) if portrait else (38, .8)
retreat = xyz(shift, -distance*cos(pitch), distance*sin(pitch))


def level_view(p):
    return origin + level @ (p - origin + retreat)


aim_camera(level_view(sc.camera.location), degrees(pitch + rise))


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
    haze.inputs['To Max'].default_value = .53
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
    shoulder = min(1,max(0,(abs(x-track)-.83)*2))
    return -.05 + hummock*min(1,(-17.66-y)*.4)*shoulder


# Continue the near field to meet the wider portrait footprint. Keep the
# same spacing so the irregular banks still line up with the culvert.
extra_rows = 300 if portrait else 0


def ground(i,j):
    x, d = .25*i-30, .18*(j-extra_rows)-63
    return plain(x, d, ground_level(x*cos(turn)-d*sin(turn), x*sin(turn)+d*cos(turn)))


grid_mesh('Plain',240,450+extra_rows,ground,'Polder')

# Keep the low willow silhouettes in the studio's backdrop layer. Light
# changes gently across the woods instead of tracing mountain relief.
# Carry the woods with the sky rig so the last row of crops always sits
# in front of the trees when we step back to include the switchyard.
tree_line = 7.54 if portrait else 9.19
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
    x = -40
    slope = .73*(far-near)
    while x < 30:
        length = rand(4.7,10.12)
        field.face([plain(x+shift,near,-.05),plain(x+shift+length,near,-.05),
                    plain(x+shift+length+slope,far,-.05),plain(x+shift+slope,far,-.05)],
                   rng.randrange(len(crops)))
        x += length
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


for hedge in [(-17,22.2,.59,17,.19,1), (-13,21.4,.45,14,.121,.64),
              (-7.8,19.35,1.12,7,.344,1.21), (-6.2,19.15,.72,15,.21,.56),
              (-3.8,22,.43,16,.106,1), (-.9,21.7,.65,14,.168,.85),
              (1.6,19,.84,7,.29,.74), (3.2,18.9,.42,12,.152,.74),
              (7.34,21,.85,11,.216,1.11), (9.88,21.3,.6,11,.126,.68),
              (14.54,19.1,1.08,12,.27,1.09)]:
    shelterbelt(*hedge)
clumps.flush('Lowland windbreak')

# Barn gables and their lit windows break the horizontal bands at night.
stead = Batch([veiled(surface('Farm limewash','c8b39a')),
               veiled(surface('Farm tile','7c5241')), 'Amber',
               veiled(surface('Farm doors','4b594d'))])


def barn(x,d,w):
    p = plain(x,d,-.05)
    angle = .284*sin(x+d)
    u = (across*cos(angle)+depth*sin(angle))*w
    v = (depth*cos(angle)-across*sin(angle))*(w*.51)
    h = up*(w*.247)
    e = h*1.61
    stead.face([p,p+u,p+u+h,p+h],0)
    stead.face([p+v+u,p+v,p+v+h,p+v+u+h],0)
    stead.face([p+u,p+u+v,p+u+v+h,p+u+.5*v+e,p+u+h],0)
    stead.face([p+v,p,p+h,p+.5*v+e,p+v+h],0)
    stead.face([p+h,p+u+h,p+u+.5*v+e,p+.5*v+e],1)
    stead.face([p+.5*v+e,p+u+.5*v+e,p+u+v+h,p+v+h],1)
    q = p + .41*u - .008*v
    stead.face([q,q+.223*u,q+.223*u+.87*h,q+.87*h],3)
    for t in (.09,.23,.731,.871):
        q = p + t*u + .35*h - .03*v
        stead.face([q,q+.064*u,q+.064*u+.28*h,q+.28*h],2 if t<.5 else 3)


for farm in [(-19.28,24.63,2.47),(-16.57,25.12,2.89),(-13.51,25.76,1.75),
             (-4.75,24.75,2.18),(-2.45,25.63,1.88),(3.61,27.31,2.12),
             (10.19,24.17,2.96),(13.48,24.72,2.13)]:
    barn(*farm)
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
block(0,-13.12,.013,80,1.56,.084,'Aggregate')
block(1.95,-12.14,.033,2.4,.9,.094,'Concrete')
for s in (-1,1):
    # Keep shoulders a little irregular outside the compacted wheel paths.
    grid_mesh('Access track edge',133,1,lambda i,j: plot(i*.45-29,
            -13.12+s*(.75+j*(.123+.051*sin(i*.942)+.047*cos(i*1.19))),.055-j*.119),
            'Aggregate')
    grid_mesh('Compacted gravel',155,1,lambda i,j: plot(i*.36-26,
            -13.12+s*(.211+j*.207)+.046*sin(i*.205),.058),'Wheel tracks')
grid_mesh('Channel',240,16,lambda i,j: plot(-18+.24*i, -17.02+.15*j,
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
    # Shade all tables in one world-space gradient, with a slight angle
    # between the azimuth of the sun and the glass.
    offset = nt.nodes.new('ShaderNodeMath')
    offset.operation = 'ADD'
    offset.inputs[1].default_value = 9.18
    nt.links.new(projection(nt, across + .072*depth), offset.inputs[0])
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
    perspective.inputs['From Min'].default_value = -46
    perspective.inputs['From Max'].default_value = 14
    perspective.inputs['To Min'].default_value = 1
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
    for i in range(4):
        u=(i-1.5)*.25
        a = corner(u,0)
        rod(a-normal*.74*size,a,.02*size,'Fin',n=5)
        if y < -17:
            rod(a-normal*.26*size,corner(u,-.43),.014*size,'Galvanized',n=4)


# Two banks meet along a service track beyond the switchyard. Trim the
# oblique panel rows at its centreline, measured in camera coordinates.
edge = 11.34
grade = .112
for j in range(14):
    y = -10.65+j*2.93
    boundary = ((cos(turn)-grade*sin(turn))*y-edge)/(sin(turn)+grade*cos(turn))
    for i in range(-4,5):
        x, width = 2.15+9.55*i, 9.13
        if -2 < i < 2 and y < 13:
            if i != -1: continue
            # A short table fits the strip between the fence and the next
            # block, which ends at x = -12.385.
            x, width = -10.71, 2.89
        left = max(x-width*.5, boundary)
        right = x+width*.5
        if portrait:
            left = max(left,(-29.5-y*sin(turn))/cos(turn))
            right = min(right,(29.5-y*sin(turn))/cos(turn))
        elif abs(x*cos(turn)+y*sin(turn)) > 24:
            continue
        if right-left < .19: continue
        array((left+right)/2,y,right-left)

# The gate road continues over a box culvert into the lower fields.
# A single maintenance aisle breaks the rows, leaving both banks readable.
rows, banks, near_edge = (25, 6, -111) if portrait else (11, 5, -59)
for j in range(rows):
    y = -19.4 - j*2.96
    for side in (-1,1):
        for k in range(banks):
            x = track + side*(5.79+k*9.55)
            if abs(x*cos(turn)+y*sin(turn)) < 26 and -x*sin(turn)+y*cos(turn) > near_edge:
                array(x,y,9.13)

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
    for a in range(7):
        x = a*8-24
        end = min(x+3.91,(18.7-d)/grade)
        for left,right in beside_yard(x-3.91,end,d):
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
block(track,.12,-.033,1.616,24.94,.071,'Aggregate')
block(track,-15.89,-.13,1.62,4.25,.38,'Concrete')
track_start = -69 if portrait else -51
block(track,(track_start-18)/2,-.08,1.58,-18-track_start,.28,'Aggregate')
for s in (-1,1):
    grid_mesh('Wheel path',72,1,lambda i,j: plot(
        track+s*(.188+j*.21)+.034*cos(i*.252), i*.341-12.34,.005),'Wheel tracks')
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
road = edge+2.15


def verge(x,offset):
    return plain(x,road+grade*x+offset,-.031)


for left,right in beside_yard(-21,21,road):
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
meadow_start = -92 if portrait else -48
for i in range(43500 if portrait else 27800):
    y = rand(meadow_start,-17.22)
    x = (rand(-19,19)-y*sin(turn))/cos(turn)
    if abs(x-track)<.89: continue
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
for i in range(1350):
    x = rand(-12,30)
    if abs(x-track)<.91: continue
    y = choose([-17.23,-14.41])+rand(-.14,.14)
    tuft(plot(x,y,ground_level(x,y)-.043),rand(.203,.531),.243,15,1 if i%17==0 else 0)
for i in range(648):
    x = choose([13.38,15.99,-9.1])+rand(-.377,.377)
    tuft(plot(x,rand(-12,11),-.036),rand(.134,.38),.179,15)
for i in range(424):
    y = rand(meadow_start,-17.8)
    x = (rand(-18,18)-y*sin(turn))/cos(turn)
    if abs(x-track)<1.48: continue
    for j in range(5):
        a,b = x+rand(-.63,.63),y+rand(-.29,.29)
        tuft(plot(a,b,ground_level(a,b)-.042),rand(.182,.317),.226,14,1 if i%6==0 else 0)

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
for x,d,h in [(-26,25,4.91),(-11,22,4.91),(5.48,21,4.91),(20,24,4.91),(35,26,4.91)]:
    stations = list(pylon(x,d,h))
    if previous:
        for p,q in zip(previous,stations):
            def wire(t):
                return p.lerp(q,t)-up*(q-p).length*.18*t*(1-t)
            for k in range(18):
                beam(wire(k/18),wire((k+1)/18),.0055)
    previous = stations
truss.flush('Powerlines')
