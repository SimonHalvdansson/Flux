"""Articulated wave-energy converters moored off an Atlantic headland."""
from math import radians
from random import Random
from hillside import aim_camera, color, key, moments, solar_position


# A low enough eye to read the breaking crests in profile, raised enough
# for all three rows and the intervening water to remain distinct on a phone.
elevation, distance, target = 5.96, 126.5, 2.75
tilt = radians(elevation)
setback = distance*cos(tilt)
aim_camera(xyz(0,-setback,target+distance*sin(tilt)), elevation, 482)

group('09  •  Atlantic swell')
surface('Signal vermilion','fb552c',.34,.117,('d3381f',(1.6,1.4,2.5),.004),glow=.054)
surface('Rust red','a93416',.326,.24)
surface('Painted flange','f2602c',.28,.24)
surface('Reflective band','ffe8bb',.33,.092,glow=.103)
surface('Sea boot','272935',.42,.08)
surface('Hinge ring','434553',.31,.33)
surface('Stainless','d7d6ce',.28,.51)
surface('Galvanised','8995a4',.34,.44)
surface('Access deck','b9afa0',.34,.48)
surface('Marker yellow','ffc013',.32,.24)
surface('Dial','4c473f',.247,.35)
surface('Navigation glass','ffab46',.24,.13,glow=2.85)
surface('Whitewater','f6ffff',.48,texture=('aad7d3',(3,5,2),.047),glow=.063)
surface('Sea lace','cce6e4',.276,.054,('518e99',(2.5,6,3),.044))
surface('Broken spray','fffdf5',.41,texture=('c4dadf',(6,5,3),.067),glow=.081)


def fade_with_distance(name, start, end, strength):
    # Depth is measured along the channel. The spur behind a sunny cliff
    # stays blue even when both are seen from the opposite end of the orbit.
    nt = material(name).node_tree
    depth = nt.nodes.new('ShaderNodeVectorMath')
    depth.operation = 'DOT_PRODUCT'
    depth.inputs[1].default_value = xyz(0,1,0)
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
    gain = nt.nodes.new('ShaderNodeMapRange')
    gain.inputs['From Min'].default_value = start
    gain.inputs['From Max'].default_value = end
    gain.inputs['To Max'].default_value = strength
    nt.links.new(depth.outputs['Value'], gain.inputs[0])
    haze = nt.nodes.new('ShaderNodeEmission')
    palette = dict(dawn='eab6ac', day='b8d6f7', evening='e8c7b3', dusk='a16c94', night='3c5389')
    for frame, phase in moments:
        key(haze.inputs[0], 'default_value', color(palette[phase]),frame)
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(gain.outputs[0],mix.inputs[0])
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    nt.links.new(haze.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


# Short ripples ride over the mesh. In grazing light the ocean reflects a
# darker band of sky than the soft overhead fill on the decks and cliffs.
sky = sc.world.node_tree
fill = sky.nodes.new('ShaderNodeMapRange')
sky.links.new(sky.nodes.new('ShaderNodeLightPath').outputs['Is Glossy Ray'],fill.inputs[0])
fill.inputs['To Min'].default_value = 1
sky.links.new(fill.outputs[0],sky.nodes['Background'].inputs['Strength'])
for frame,phase in moments:
    shade = dict(day=.454, dawn=.38, evening=.375, dusk=.59, night=.832)
    key(fill.inputs['To Max'],'default_value',shade[phase],frame)
water_nodes = material('Fjord').node_tree
for node in water_nodes.nodes:
    if node.type == 'VECT_MATH' and node.operation == 'MULTIPLY':
        node.inputs[1].default_value = (1.628,5.29,1)
    elif node.type == 'TEX_NOISE':
        node.inputs['Detail'].default_value = 3.2
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .081
    elif node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('214859')
        node.color_ramp.elements[1].color = color('376e74')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .168
        node.inputs['Metallic'].default_value = .34
        node.inputs['Specular IOR Level'].default_value = .385
fade_with_distance('Fjord',42,294,.6)

# Blend a fine, discontinuous edge of bubbles into the breaking part of
# a wave. The crest attribute is evaluated on the same grid as the swell.
def lace(nt,low,high):
    grain = nt.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 5.87
    grain.inputs['Detail'].default_value = 3.1
    grain.inputs['Roughness'].default_value = .635
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'],grain.inputs[0])
    mask = nt.nodes.new('ShaderNodeMapRange')
    mask.interpolation_type = 'SMOOTHSTEP'
    mask.inputs['From Min'].default_value = low
    mask.inputs['From Max'].default_value = high
    nt.links.new(grain.outputs['Fac'],mask.inputs[0])
    return mask.outputs[0]


def crest_shader(nt):
    crests = nt.nodes.new('ShaderNodeAttribute')
    crests.attribute_name = 'Wind shear'
    mask = nt.nodes.new('ShaderNodeMath')
    mask.operation = 'MULTIPLY'
    nt.links.new(crests.outputs['Fac'],mask.inputs[0])
    nt.links.new(lace(nt,.427,.657),mask.inputs[1])
    light = nt.nodes.new('ShaderNodeBsdfDiffuse')
    light.inputs['Color'].default_value = color('d7eced')
    out = nt.nodes['Material Output'].inputs['Surface']
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mask.outputs[0],mix.inputs[0])
    nt.links.new(out.links[0].from_socket,mix.inputs[1])
    nt.links.new(light.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out)


crest_shader(water_nodes)
for mat in ('Whitewater','Sea lace','Broken spray'):
    fade_with_distance(mat,51,282,.58)
    nt = material(mat).node_tree
    out = nt.nodes['Material Output'].inputs['Surface']
    airy = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lace(nt,.31 if mat=='Whitewater' else .387,.638),airy.inputs[0])
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],airy.inputs[1])
    nt.links.new(out.links[0].from_socket,airy.inputs[2])
    nt.links.new(airy.outputs[0],out)
for mat in ('Signal vermilion','Painted flange','Rust red','Sea boot','Hinge ring'):
    fade_with_distance(mat,4,163,.165)

# Broad amber light catches only the facets that face the setting sun.
# Keep this reflection out of the camera, diffuse, and shadow passes.
reflection = far_mesh('Western sky on rollers',
                      [xyz(x,298,z) for x,z in [(-57,-2),(57,-2),(57,147),(-57,147)]],
                      [(0,1,2,3)],surface('Warm horizon','ffffff'))
reflection.visible_camera = False
reflection.visible_glossy = True
nt = material('Warm horizon').node_tree
axis = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],axis.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.interpolation = 'EASE'
nt.links.new(axis.outputs['X'],ramp.inputs[0])
stops = ramp.color_ramp.elements
stops[0].color = stops[1].color = (0,0,0,1)
for x,power,tone in [(.19,.076,'ff9a59'),(.394,.28,'ffa362'),(.5,1,'ffbc79'),
                     (.606,.28,'ffa362'),(.81,.076,'ff9a59')]:
    stop = stops.new(x)
    for frame,phase in moments:
        strength = dict(dawn=1.27, day=.29, evening=1.48, dusk=.38, night=.063)
        tint = {'day':'fff8ec','night':'b5ceff'}.get(phase,tone)
        key(stop,'color',color(tint,power*strength[phase]),frame)
emission = nt.nodes.new('ShaderNodeEmission')
add = nt.nodes.new('ShaderNodeAddShader')
nt.links.new(ramp.outputs[0],emission.inputs[0])
nt.links.new(emission.outputs[0],add.inputs[0])
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],add.inputs[1])
nt.links.new(add.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
for frame,phase in moments:
    x = solar_position(phase)[0]*(298+setback)/focus
    key(reflection,'location',xyz(x,0,0),frame)


# Each of the three strings has four full-size pontoons of equal length.
# Oblique moorings and genuine distance account for their diminishing span.
segment = 5.67
section_radius = .62
machines = [
    (.31,-1.36,.743,(-.022,-.156, .289,-.294, .132)),
    (-1.72,31.,.88, (-.135,-.211, .232,-.195, .151)),
    (-3.32,73.,1.01,(-.139,-.231, .223,-.256, .161)),
]
marker_x, marker_d = 9.05, 26.4


def ease(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)


def profile(heights, s):
    t = min(4,max(0,s/segment+2))
    i = min(3,int(t))
    return heights[i]+(heights[i+1]-heights[i])*(t-i)


def phase_at(x,d):
    return (.449*d-.144*x+.531*sin(.324*x+.143*d)
            +.361*cos(.219*x-.257*d)+.172*sin(.493*x-.096*d))


def sea(x,d):
    # Crossing seas with steep crests and more rounded troughs. Fade small
    # wavelengths first to retain a calm, unbroken line at the horizon.
    a = phase_at(x,d)
    b = .283*x+.657*d+.729*cos(.288*d-.181*x)
    c = 1.168*d+.336*x+.71*sin(.327*x+.11*d)
    energy = .971+.173*cos(.26*x+.117*d)+.138*sin(.31*d-.094*x)
    short = 1-ease((d-55)/143)
    height = (.248*sin(a)-.055*cos(2*a)+.116*sin(b)+.047*sin(1.81*a-.237*x))
    height += short*(.058*sin(c)+.041*cos(.546*x-1.49*d+.62*sin(b))
                     +.028*cos(2.62*d-.337*x+1.61*sin(a))
                     +.022*sin(4.68*d+.462*x+.81*cos(.58*x+.243*d))
                     +.021*cos(2.74*d+.738*x+1.19*sin(.639*x+.773*d)))
    height *= energy*(1-ease((d-142)/142))
    # A long pontoon damps the short chop next to its hull. Preserve the
    # different waterline at each hinge and blend back into the free sea.
    for cx,cd,heading,z in machines:
        if abs(d-cd)>15 or abs(x-cx)>15:
            continue
        s = (x-cx)*cos(heading)+(d-cd)*sin(heading)
        offset = -(x-cx)*sin(heading)+(d-cd)*cos(heading)
        separation = sqrt(offset**2+max(0,abs(s)-2*segment)**2)
        if separation < 4.8:
            loss = 1-ease((separation-.59)/4.21)
            height += loss*(profile(z,s)-.854*height+.031*sin(4.11*d+.72*x))
    return height


def ocean_band(name, front, far, rows):
    # All three grids meet along identical sample rows, including after
    # reduction for the phone. Detail is concentrated at the moorings.
    bubbles = []
    def wave(i,j):
        depth = front+(far-front)*j/rows
        u = i/216-1
        x = (depth+setback)/focus*u*(31.6+26.*ease((abs(u)-.902)/.098))
        phase = phase_at(x,depth)
        shear = cos(.424*x+.117*depth)+.577*sin(.612*depth-.275*x)+.358*sin(.848*x+.316*depth)
        peak = ease((sin(phase+.094)-.942)*18)
        cross = ease((sin(.283*x+.657*depth+.729*cos(.288*x-.181*depth))-.946)*19)
        foam = .488*peak*ease(shear+.136)+.214*cross*ease(.146-shear)
        bubbles.append(foam*(1-ease((depth-107)/97)))
        return xyz(x,depth,sea(x,depth))
    ob = grid_mesh(name,432,rows,wave,'Fjord')
    values = ob.data.attributes.new(name='Wind shear',type='FLOAT',domain='POINT')
    values.data.foreach_set('value',bubbles)


ocean_band('Approaching swell', -92, -22, 336)
ocean_band('Mooring field', -22, 96, 612)
ocean_band('Outer sound', 96, 284, 207)


def ring_shell(name, center, axis, side, rise, profile, sides, finishes):
    # Turn the entire pressure shell, nose, rub bands and weld collars in
    # one mesh. The profile gives axial station, fraction of the full
    # radius, and the material of the interval ending at that station.
    vs, fs, slots = [], [], []
    for j,(s,r,slot) in enumerate(profile):
        for i in range(sides):
            t = i*2*pi/sides
            vs.append(center+axis*s+(side*cos(t)+rise*sin(t))*(r*section_radius))
            if j:
                a,b = j*sides+i,j*sides+(i+1)%sides
                fs.append((a-sides,b-sides,b,a))
                slots.append(slot)
    fs.extend([tuple(reversed(range(sides))),tuple(range(len(vs)-sides,len(vs)))])
    slots.extend([0,0])
    ob = mesh(name,vs,fs,finishes,True,slots)
    for face in ob.data.polygons[-2:]:
        face.use_smooth = False


def foredeck(point, axis, side, rise, ladder):
    # Build in the pitched frame of the shell. The treads sit on two
    # stringers above the crown, clear of the round barrel in the middle.
    def at(x,d,z):
        return point+axis*x+side*d+rise*(section_radius+z)
    for s in (-1,1):
        d = .226*s
        rod(at(-.929,d,.015),at(.929,d,.015),.034,'Galvanised',n=6)
        for x in (-.894,-.259,.259,.894):
            rod(at(x,d,-.076),at(x,d,.388),.018,'Stainless',n=7)
            rod(at(x,d,-.063),at(x,d,.034),.036,'Painted flange',n=8)
        spans = ((-.894,-.259),(.259,.894)) if ladder and s<0 else ((-.894,.894),)
        for a,b in spans:
            for z in (.217,.388):
                rod(at(a,d,z),at(b,d,z),.018,'Stainless',n=7)
        for k in (-1,1):
            rod(at(k*.894,d,.062),at(k*.259,d,.217),.011,'Galvanised',n=5)
    for i in range(11):
        x = .168*(i-5)
        points = [at(x+u,d,z) for z in (.037,.074) for d in (-.222,.222)
                  for u in (-.073,.073)]
        mesh('Grating',points,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),
                               (3,2,6,7),(2,0,4,6)],'Access deck')
    if ladder:
        # Access from the lee side. Both stiles are welded to the deck and
        # tied back into the hull above the highest moving waterline.
        for x in (-.174,.174):
            rod(at(x,-.202,.054),at(x,-.663,.054),.019,'Stainless',n=6)
            rod(at(x,-.663,.054),at(x,-.663,-.526),.019,'Stainless',n=6)
            rod(at(x,-.663,-.5),at(x,-.583,-.5),.024,'Galvanised',n=6)
        for z in (-.063,-.209,-.356,-.498):
            rod(at(-.174,-.663,z),at(.174,-.663,z),.017,'Marker yellow',n=6)
    # Circular inspection cover with a chain of visible fasteners.
    rod(at(1.459,0,-.089),at(1.459,0,.012),.257,'Rust red',n=18)
    rod(at(1.459,0,.007),at(1.459,0,.038),.222,'Painted flange',n=18)
    for j in range(6):
        t = j*pi/3
        x,d = 1.459+.171*cos(t),.171*sin(t)
        rod(at(x,d,.036),at(x,d,.059),.021,'Galvanised',n=6)
    # Mooring eye at the other end of the grating.
    for x in (-1.591,-1.347):
        rod(at(x,0,-.041),at(x,0,.093),.035,'Painted flange',n=8)
    rod(at(-1.593,0,.093),at(-1.343,0,.093),.033,'Painted flange',n=8)


def lantern(p, axis, scale):
    def part(z,h,r,m):
        return rod(p+axis*z*scale,p+axis*(z+h)*scale,r*scale,m,n=10)
    part(0,.077,.079,'Dial')
    part(.065,.147,.063,'Navigation glass').visible_shadow = False
    part(.204,.032,.072,'Galvanised')
    lamp('Navigation light',p+axis*.157*scale,5.34*scale**2,.112*scale,'ffab4b')


def tag_parts(previous, label):
    # Both the lightweight cutout and the live model use this same set.
    # The sea beneath it remains available for every point on the wave.
    for ob in set(sc.objects)-previous:
        if ob.type=='MESH':
            ob.name = 'Wind • '+label+' • '+ob.name
            ob['swell'] = True


def string(index,x,d,heading,heights):
    before = set(sc.objects)
    forward = xyz(cos(heading),sin(heading),0)
    side = xyz(-sin(heading),cos(heading),0)
    joints = [xyz(x,d,z+.095)+forward*((i-2)*segment) for i,z in enumerate(heights)]
    for j,(a,b) in enumerate(zip(joints,joints[1:])):
        axis = (b-a).normalized()
        rise = axis.cross(side).normalized()
        length = (b-a).length
        # Ellipsoidal end caps, a subtle dark seam, then the cylindrical
        # barrel. Rings along the centreline let it ride the live swell.
        nose = [(.001,.076,0),(.018,.238,2),(.061,.446,0),(.127,.614,0),
                (.238,.802,0),(.387,.936,0),(.539,.997,0),(.583,1,2),
                (.609,1,1),(.644,1.003,2),(.688,1,0),(.799,1,3)]
        lip = [(.139,.791,1),(.159,.889,1),(.177,.966,0),(.211,1.012,2),
               (.262,1.014,2),(.287,.991,1),(.375,1,0),(.512,1,3)]
        front = nose if j==0 else lip
        aft = nose if j==3 else lip
        profile = list(front)
        for offset in (.976,1.79,2.62,3.34,4.19,4.747):
            profile.append((offset,1,0))
        for i in range(len(aft)-1,-1,-1):
            t,r,_ = aft[i]
            profile.append((length-t,r,aft[i+1][2] if i+1<len(aft) else 0))
        ring_shell('Pontoon',a,axis,side,rise,profile,32,
                   ['Signal vermilion','Rust red','Painted flange','Reflective band'])
        foredeck(a.lerp(b,.479),axis,side,rise,ladder=j in (1,2))
        if j in (0,3):
            point = a.lerp(b,.147 if j==0 else .853)
            rod(point+rise*.549,point+rise*.693,.113,'Painted flange',.081,n=10)
            lantern(point+rise*.694,rise,.898)
    # Flexible dark knuckles enter both collars. Each bellows has a
    # slightly different axis because adjacent spans pitch independently.
    for j in (1,2,3):
        axis = (joints[j+1]-joints[j-1]).normalized()
        ring_shell('Hinge',joints[j],axis,side,axis.cross(side),
                   [(-.31,.811,0),(-.171,.862,0),(-.146,.948,1),(-.117,.959,1),
                    (-.089,.923,0),(-.071,.952,0),(-.04,.957,0),(-.019,.926,0),
                    (.019,.926,0),(.04,.957,0),(.071,.952,0),(.089,.923,0),
                    (.117,.959,1),(.146,.948,1),(.171,.862,1),(.31,.811,0)],
                   24,['Sea boot','Hinge ring'])
    tag_parts(before,'Wave attenuator '+str(index))


group('09  •  Wave attenuators')
for index,parameters in enumerate(machines,1):
    string(index,*parameters)


def navigation_mark(x,d):
    before = set(sc.objects)
    p = xyz(x,d,sea(x,d))
    def band(z,h,r,finish,end=None):
        rod(p+up*z,p+up*(z+h),r,finish,end,n=24)
    band(-.574,.582,.316,'Dial',.563)
    band(-.041,.098,.593,'Sea boot')
    band(.036,.113,.568,'Marker yellow',.543)
    band(.149,.061,.543,'Reflective band',.529)
    band(.210,.080,.529,'Marker yellow',.511)
    band(.282,.091,.512,'Marker yellow',.259)
    band(.371,.963,.059,'Marker yellow')
    band(1.312,.075,.158,'Dial')
    band(1.384,.056,.124,'Marker yellow')
    for i in range(4):
        a = i*pi/2+.42
        v,w = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        def post(u,t):
            return p+u*(.348-.257*t)+up*(.314+1.022*t)
        rod(post(v,0),post(v,1),.024,'Marker yellow',n=8)
        for j in range(3):
            rod(post(v,j/3),post(w,(j+1)/3),.013,'Marker yellow',n=6)
            rod(post(v,j/3),post(w,j/3),.013,'Marker yellow',n=6)
    lantern(p+up*1.439,up,1.164)
    tag_parts(before,'Channel mark')


navigation_mark(marker_x,marker_d)


group('10  •  Heather moors and sea caves')
surface('Black ledge','403535',.456,.081,('191e28',(1,2.8,2.1),.081))
surface('Pillar basalt','463731',.72,texture=('21222b',(1.139,1.57,.535),.172))
surface('Old basalt','68493a',.74,texture=('392d2e',(.898,2.047,.612),.189))
surface('Stonecrop','916533',.85,texture=('49361e',(.787,1.31,.726),.136))
surface('Sea grass','8b7e34',.82,texture=('413e20',(.74,.77,1.12),.193))
surface('Burnet','94803a',.77,texture=('423b1b',(.728,.714,.97),.128))
surface('Heather heath','817034',.76,texture=('42391c',(.762,.854,.67),.15))
surface('Outer isles','7f766b',.75,texture=('4b4b51',(.246,.295,.626),.16))
stone = ['Black ledge','Pillar basalt','Old basalt','Stonecrop']
moor = ['Sea grass','Burnet','Heather heath']
for mat in stone+moor:
    fade_with_distance(mat,100,242,.529)
fade_with_distance('Outer isles',138,279,.94)


# Each arm of the headland turns toward the main coast in the east. The
# flat shelves on top run over a much steeper, wet basalt face below.
#               tip   depth   grade    scale   phase
capes = [(      3.66, 131.8,   .726,    1.00,   .49),
         (    -11.09, 165.5,   .411,     .85,  2.15),
         (    -20.44, 199.8,   .427,     .66,  4.93)]


def shore(cape,x):
    tip,front,grade,k,phase = cape
    d = x-tip
    return (front-grade*d+7.13*cos(.221*d+phase)+3.06*sin(.474*d+2.14*phase)
            +1.38*cos(.875*d-.74*phase)+.653*sin(1.937*d+.23*phase))


def headland(cape):
    tip,front,grade,k,phase = cape
    erosion = Random(161+round(phase*481))
    columns, rows = 276, 41
    vs, fs, indices = [], [], []
    for i in range(columns+1):
        x = tip-.77+(91-tip)*i/columns
        start = shore(cape,x)
        reach = ease((x-tip+.61)/6.79)*(.61+.39*ease((x-tip)/24))
        retreat = max(0,1.58+tip-x)
        shoulder = sin(.45*x+phase)+.52*cos(.317*x+2.92*phase)
        level = k*(4.25+.47*cos(.171*x+phase)+.361*shoulder+.336*sin(.792*x+1.17*phase))
        hill = k*(5.83+.37*sin(.096*x+phase)+1.147*cos(.112*x-.92*phase)
                  +1.4*ease((x-tip-3)/31))
        # Individual gullies lean into the rock along its tilted joints.
        for j in range(rows+1):
            t = min(j/16,1)
            u = max(0,(j-16)/(rows-16))
            xx = x+.742*t+.163*sin(.59*x+2.87*t+phase)+.161*cos(.421*x+.167*j)
            seam = abs(sin(2.18*x+.52*cos(1.79*x)+.29*t+phase))
            cut = .614*cos(3.961*x-.79*t+phase)+.29*cos(1.253*x+3.29*t)
            d = start+3.32*t+28.59*u+(.652*cut+.793*seam)*(1-ease(u*2.4))
            d += erosion.uniform(-.108,.108)+1.06*sin(1.3*x+phase+3.31*u)*u
            slope = (.038+.926*t+.072*sin(5.314*t))
            rocks = (seam-.41)*.532+.268*cut+.387*cos(1.794*x+phase+t)
            z = (level*slope+rocks+erosion.uniform(-.166,.166))*(1-.953*ease(u*2.57))
            z += hill*ease(u*2.53)+.21*cos(.44*x+9.71*u+phase)
            z += .16*sin(.41*x-.78*d)*u
            z *= reach
            # Set the entire skirt and back below the deepest offshore trough.
            z -= 2.52*max(0,1-t*5)**2+1.3*retreat**2+15*ease((u-.69)/.31)
            idx = len(vs)
            vs.append(xyz(xx,d,z))
            if i and j:
                fs.append((idx-rows-2,idx-1,idx,idx-rows-1))
                lip = 14+round(1.49*cos(1.19*x+phase)+.841*sin(.79*x+phase))
                if j<=lip:
                    slot = 0 if z<.79 else 1+int(cut+.32*sin(14*t)>.314)
                elif j<=lip+1:
                    slot = 3
                else:
                    patch = sin(1.16*u+phase+.41*x)+.318*sin(.461*x-13*u)+.842*cos(46*u+.213*x)
                    slot = 5 if patch>.687 else 6 if patch<-.93 else 4
                indices.append(slot)
    ob = mesh('Shore',vs,fs,stone+moor,False,indices)
    for poly in ob.data.polygons:
        if poly.material_index>=4:
            poly.use_smooth = True


for cape in capes:
    headland(cape)


def island(tip,distance,scale,phase):
    # Lower ridges dissolve into the salt haze behind the near grassland.
    def ridge(i,j):
        t = j/31
        x = tip+(124-tip)*i/318
        d = distance+24*t+2.71*cos(.211*x+.352*t+phase)+1.35*sin(.157*x+phase)
        fold = .64*sin(.63*x+.148*d)+.36*cos(1.77*x+.922*t)+.13*cos(3.98*x+.45*d)
        ridge = 7.26+1.92*cos(.159*x-.34*t+phase)+2.13*sin(.071*x-1.37*phase)
        z = scale*(ridge+fold)*(.35+.65*sin(pi*t))*ease((x-tip)/22)
        z -= 8.19*(max(0,1-t*4)**2+max(0,4*t-3)**2)+max(0,tip+3-x)
        return xyz(x,d,z)
    grid_mesh('Sierra • Atlantic hills',318,31,ridge,'Outer isles')


island(-22.6,210,.717,1.78)
island(-31.9,239,.651,3.17)
island(-27.6,260,.533,4.14)


group('10  •  Tidal ledges')
basalt = Batch(stone)
surf = Batch(['Whitewater','Sea lace','Broken spray'])
salt = Random(37419)
pick = salt.uniform


def skerry(x,d,r,h):
    # Broken joint blocks lean slightly towards the sea. Dark, wet stone
    # gives way to the drier iron-rich faces at the top of each block.
    n = 7
    phase = pick(0,2*pi)
    crown = xyz(x+.21*h,d+.09*h,h)
    profile = [(1.17,-1.32), (1.0,.163*h), (.762,.714*h), (.45,.915*h)]
    extent = [pick(.83,1.18) for i in range(n)]
    for j,(scale,z) in enumerate(profile):
        ring = []
        for i in range(n):
            a = phase+2*pi*i/n+.055*j
            k = scale*extent[i]*r
            xx = x+k*cos(a)+.21*max(0,z)
            dd = d+k*.78*sin(a)+.089*max(0,z)
            ring.append(xyz(xx,dd,z+pick(-.146,.134)*h))
        if j:
            for i in range(n):
                m = 0 if j==1 or z<.492 else salt.choice([1,1,1,2])
                basalt.face([prev[i-1],prev[i],ring[i],ring[i-1]],m)
        prev = ring
    for i in range(n):
        basalt.face([ring[i-1],ring[i],crown],1 if i%3 else 2)


def breaker(path, steps, width, lift, broken=.18):
    # Two independently coloured slopes meet at a broken white crest. The
    # outside edges run back below the local swell, even on a pitched wave.
    points = [path(i/steps) for i in range(steps+1)]
    phase = pick(0,6.28)
    for i,(x,d) in enumerate(points):
        t = i/steps
        u,v = points[min(i+1,steps)]
        a,b = points[max(0,i-1)]
        normal = atan2(u-a,b-v)
        fray = (.69+.218*sin(.751*i+phase)+.221*cos(.35*i+2*phase))*sin(t*pi)**.42
        w = width*pick(.593,1.314)*fray
        z = lift*pick(.624,1.145)*fray
        nx,nd = cos(normal)*w,sin(normal)*w
        x += .22*nx*sin(.66*i+phase)
        d += .24*nd*cos(.77*i+.5*phase)
        section = []
        for offset,dz in [(-.744,-.057),(0,z),(1.24,-.049)]:
            xx,dd = x+offset*nx,d+offset*nd
            section.append(xyz(xx,dd,sea(xx,dd)+dz))
        if i and salt.random()>broken and fray>.078:
            slot = salt.choice((0,0,1,2)) if fray>.49 else 1
            surf.face([prev[0],section[0],section[1],prev[1]],slot)
            surf.face([prev[1],section[1],section[2],prev[2]],1 if slot!=2 else 0)
        prev = section


def spray(x,d,r,h,count):
    # Fans of spray break free of a submerged ledge. Shorter fragments
    # trail downwind of the spray's root.
    level = sea(x,d)
    for i in range(count):
        amount = pick(.11,1)
        root = xyz(x+pick(-r,r),d+pick(-.36,.29)*r,level-.033)
        end = root+xyz(r*pick(-.38,.967),r*pick(-.19,.39),h*amount)
        side = xyz(r*pick(.022,.101),0,0)
        bottom = root.lerp(end,pick(.52,.86) if i%3==1 else 0)
        middle = bottom.lerp(end,.55)
        surf.face([bottom,middle+side,end,middle-side],salt.choice((0,1,1,2)))


for cape in capes[:2]:
    tip = cape[0]
    for i in range(123):
        x = pick(tip-.71,62)
        r = pick(.225,1.24)
        skerry(x,shore(cape,x)-pick(-.4,2.5),r,r*pick(.42,1.29))
    for i in range(29):
        x = tip-.42+(63-tip)*i/29
        reach = pick(1.68,5.91)
        offshore = pick(.1,2.9)
        def foam_line(t):
            xx = x+t*reach
            return xx,shore(cape,xx)-offshore+.42*cos(t*8.16)
        breaker(foam_line,24,pick(.49,1.16),pick(.289,.647),.142)


def reef(x,d,r):
    for j in range(13):
        u,v = x+pick(-2.74,2.74)*r,d+pick(-.83,1.64)*r
        scale = pick(.214,1.08)*r
        skerry(u,v,scale,scale*pick(.34,1.19))
    for j in range(4):
        def lee(t):
            return x+r*(7.5*t-3.75), d+r*(.668*(j-3)-1.241*sin(pi*t)+.241*cos(18*t))
        breaker(lee,36,.694*r,.386*r)
    spray(x-1.34*r,d-.724*r,.62*r,1.11*r,29)


for x,d,r in [(-17.5,119.1,1.17),(-12.6,126.8,.827),(-8.61,138,1.43),
              (3.62,121,1.04),(10.05,110,1.477),(18.6,117,1.11),(29.68,96.42,.95),
              (38.19,102,1.21)]:
    reef(x,d,r)
basalt.flush('Worn stone')
surf.flush('Breaking surf')


group('10  •  Whitecaps')


def wash(cx,cd,angle,heights):
    def point(s,w):
        return cx+s*cos(angle)-w*sin(angle),cd+s*sin(angle)+w*cos(angle)
    for sign in (-1,1):
        # A deeper, curling lip wraps the two round ends. Leave water
        # showing through in the thinner eddies along each side.
        for j in range(3):
            def foam(t):
                a = (t-.5)*pi
                r = .729+j*.353+.227*t+.049*sin(a*11+.743*j)
                return point(sign*(2*segment-.511+r*cos(a)),r*sin(a))
            breaker(foam,28,.227-.036*j,.17-.037*j,.101+.097*j)
        x,d = point(sign*(2*segment-.31),-.461)
        spray(x,d,.198,.273,25)
        for j in range(4):
            start = segment*(j-2)
            def wash_line(t):
                s = start+t*segment
                return point(s,sign*(.711+.054*sin(s*3.21)+.037*cos(s*8.17)))
            breaker(wash_line,57,.163,.118,.198)
            for i in range(3):
                s0 = pick(.049,.421)*segment+start
                length = pick(.792,2.8)
                width = pick(.844,1.137)
                def trail(t):
                    return point(s0+t*length,sign*(width+.109*sin(pi*t)))
                breaker(trail,13,.112,.066,.35)
            if sign<0:
                x,d = point(start+pick(.59,3.91),-.597)
                spray(x,d,.181,pick(.121,.251),13)


for params in machines:
    wash(*params)
for j in range(4):
    def buoy_wave(t):
        a = j*1.53+2.041*t
        r = .617+.119*j
        return marker_x+r*cos(a),marker_d+r*sin(a)
    breaker(buoy_wave,21,.117,.084)
surf.flush('Pontoon wash')


def whitecap(x,crest,length):
    # Trace a continuous curve along one maximum of the low-frequency
    # swell. This keeps the spindrift out of the trough below each wave.
    def rim(t):
        xx = x+(t-.5)*length
        dd = (crest+.144*xx)/.449
        for _ in range(4):
            dd += (crest-phase_at(xx,dd))/.449
        return xx,dd+.116*sin(t*14.3)
    breaker(rim,27,pick(.054,.162),pick(.026,.072),.246)


# In the foreground, the wind-shear attribute resolves finer filaments
# than these small mesh strips. Add raised crests only out in the sound.
for k in range(-1,10):
    crest = (2*k+.5)*pi
    d = crest/.449
    side = 21*(setback+d)/focus
    for _ in range(round(side*.394)):
        x = pick(-side,side)
        if any(abs(x-cx)<11.3 and abs(d-cd)<9.9 for cx,cd,_,_ in machines):
            continue
        whitecap(x,crest,pick(1.32,4.67))
surf.flush('Windblown whitecaps')
