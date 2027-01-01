"""Articulated wave-energy converters moored off an Atlantic headland."""
from math import floor, hypot, radians
from random import Random

import backdrop as bd
import numpy as np
from city_kit import city_parts
from civic import rings
from hillside import aim_camera, color, key, moments, solar_position
from mathutils.bvhtree import BVHTree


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
        # Use the same cross-swell as sea(). Break up the foam on the
        # shoulder of each crest, leaving dark water between the streaks.
        cross = ease((sin(.283*x+.657*depth+.729*cos(.288*depth-.181*x))-.946)*19)
        gust = .087*sin(2.57*x+.39*depth)+.135*cos(1.19*x-.77*depth)
        foam = .698*peak*ease(shear+.184+gust)+.317*cross*ease(.15-shear+gust)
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
                (.609,1,1),(.644,1.003,2),(.688,1,0),(.86,1,3)]
        lip = [(.139,.791,1),(.159,.889,1),(.177,.966,0),(.211,1.012,2),
               (.262,1.014,2),(.287,.991,1),(.375,1,0),(.579,1,3)]
        front = nose if j==0 else lip
        aft = nose if j==3 else lip
        profile = list(front)
        # Two narrow welds catch the sun across the long red barrels.
        for offset in (1.69, length-1.69):
            profile.extend(((offset-.042,1.,0),(offset,1.013,2),(offset+.031,1.,1)))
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
stone = ['Black ledge','Pillar basalt','Old basalt','Stonecrop']
moor = ['Sea grass','Burnet','Heather heath']
for mat in stone+moor:
    fade_with_distance(mat,100,242,.529)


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


def gannet(b, x, d, h, turn, bank, wing):
    """A low glide over the swell. Bank the whole bird around the line of flight."""
    c, s = cos(turn), sin(turn)
    cr, sr = cos(bank), sin(bank)
    def at(span, forward, up):
        u = cr*span-sr*up
        return x+c*u-s*forward, d-s*u-c*forward, h+sr*span+cr*up

    white, pearl, ink = 'fffdf3', 'e6e7e1', '272c39'
    # The wedge tail runs into a full breast, a long neck and a buff head.
    body = []
    for t,w,r,z,tone in ((-.48,.018,.007,.023,pearl),(-.34,.082,.016,.017,pearl),
                          (-.23,.055,.052,.006,white),(-.066,.105,.104,0,white),
                          (.085,.10,.095,.004,white),(.207,.053,.058,.011,white),
                          (.30,.058,.058,.023,'ffe6af'),(.351,.038,.036,.016,'f7cb75')):
        ring = [at(w*cos(i*pi/4),t,z+r*sin(i*pi/4)) for i in range(8)]
        if body:
            for i in range(8):
                b.face([body[i-1],body[i],ring[i],ring[i-1]],tone)
        else:
            b.face(ring[::-1],pearl)
        body = ring
    b.face(body,'d7c292')
    b.tube(at(0,.347,.014),at(0,.51,-.021),.034,'9eaeb6',.003,n=6)
    for side in (-1,1):
        b.tube(at(side*.047,.309,.029),at(side*.033,.376,.014),.014,ink,.004,n=5)
        # A cambered hollow section gives the long primaries a lit top and
        # shaded underside even as the bird banks away from the camera.
        previous = None
        for u,trail,lead,z,r,tone in (
                (.046,-.168,.119,.022,.048,white),(.278,-.119,.143,.085,.032,white),
                (.492,-.072,.166,.115+wing*.15,.027,white),
                (.674,-.088,.125,.089+wing*.46,.018,pearl),
                (.767,-.105,.086,.054+wing*.63,.014,ink),
                (.937,-.118,-.025,-.017+wing*.91,.009,ink),
                (1.03,-.101,-.099,-.07+wing,.002,ink)):
            section = [at(side*u,t,q) for t,q in ((trail,z-.011),(.35*trail+.65*lead,z+r),
                                                   (lead,z),(.35*trail+.65*lead,z-r))]
            if previous:
                for i in range(4):
                    quad = [previous[i-1],previous[i],section[i],section[i-1]]
                    b.face(quad if side > 0 else quad[::-1],tone)
            previous = section


group('10  •  Above the swell')
birds = city_parts()
gannet(birds,.91,-28.3,1.49,.69,.36,-.09)
gannet(birds,3.76,-24.2,1.65,.57,-.29,.18)
gannet(birds,7.22,-19.8,1.16,.83,.13,.028)
birds.draw('Gannets',0,0,0)


# --- The coast behind the machines ---------------------------------------------------------------
#
# `u` is a place in the frame (metres right of the centre), `v` the height in it. A real metre is REAL long,
# which makes the near cliffs thirty metres high. The capes, the village and the ships are modelled.
# The mountains, the islands on the horizon and the turbines belong to the painted sky.

bd.air(dawn='eab6ac', day='b8d6f7', evening='e8c7b3', dusk='a16c94', night='3c5389')
lens = bd.Lens()
REAL = .12
WHITE, BUFF, SLATE, RUBBLE, RUST = 'f3eee2', 'd49a3e', '595d67', 'a89b8c', 'a5492f'
for i, (tone, glow) in enumerate((('ffc36e', 2.6), ('f29a4a', 1.8), ('', 0.), ('', 0.))):
    pane = surface('Small window %d' % i, ('30373d', '30373d', '3a444c', '262c31')[i], .26, .1, glow=glow)
    if glow:
        pane.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


def thin(d):
    """The share of air that the cliffs have at this depth."""
    return .529*min(1., max(0., (d-100)/142))


def tint(name, tone, dark=.72, share=None, *, scale=(2.2,)*3, sky=0., rough=.88):
    """A mottled colour behind this share of air. Returns the name of the material."""
    name = '%s • %s' % (name, tone)
    if name not in bpy.data.materials:
        surface(name, tone, rough, texture=(dark if isinstance(dark, str) else bd._shade(tone, dark), scale, .02))
        if share is not None:
            bd._fade(material(name), share, sky)
    return name


# --- Places on the capes -------------------------------------------------------------------------------

capes_ = [ob for ob in sc.objects if ob.name.split('.')[0] == 'Shore']
_points, _faces = [], []
for ob in capes_:
    _faces.extend(tuple(len(_points)+i for i in f.vertices) for f in ob.data.polygons)
    _points.extend(v.co for v in ob.data.vertices)
coast = BVHTree.FromPolygons(_points, _faces)


def level_at(x, d):
    """The height of the ground."""
    return coast.ray_cast(xyz(x, d, 40.), Vector((0, 0, -1)))[0].z


def seen(u, v):
    """The ground that shows at a place in the frame, or None."""
    x, z = lens.at(u, .5-v/lens.rise, 60.)
    eye = xyz(lens.x, lens.d, lens.z)
    p = coast.ray_cast(eye, (xyz(x, 60., z)-eye).normalized())[0]
    return p and (C*p.x-S*p.y, S*p.x+C*p.y, p.z, REAL)


def settle(at, turn=0., deep=6.):
    """Sink a house into the slope until its front stands on the ground."""
    x, d, _, m = at
    return x, d, level_at(x+.5*deep*m*sin(turn), d-.5*deep*m*cos(turn))+.15*m, m


def skyline(u):
    """The top of the modelled land in the frame."""
    return next(v for v in np.arange(9.8, 5., -.02) if seen(u, v))


def afloat(u, v, size=REAL):
    """A point on the water."""
    (a, h), (b, g) = (lens.at(u, .5-v/lens.rise, d) for d in (0., 100.))
    t = h/(h-g)
    return a+t*(b-a), 100.*t, sea(a+t*(b-a), 100.*t), size


# --- Parts. p(a, q, h) turns metres to the right, inwards and up into the scene.

def local(at, turn=0., size=1.):
    x, d, z, m = at
    m *= size
    c, s = cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=False):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def turned(b, p, a, q, profile, mat, sides=8, caps=False):
    """Round or many-sided about the upright axis (a, q). The profile lists (height, radius)."""
    rings(b, [[p(a+r*cos((k+.5)*2*pi/sides), q+r*sin((k+.5)*2*pi/sides), h) for k in range(sides)]
              for h, r in profile], mat, caps)


def panel(b, f, u, low, wide, tall, mat, out=.06):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


def gabled(b, p, w, l, eave, rise, wall_, roof, a=0., q=0., base=-3.):
    """Walls, gables and a roof with its ridge along the front."""
    i, j, drop = w/2, l/2, .35*rise/(l/2)
    solid(b, p, [(base, w, l, a, q), (eave, w, l, a, q)], wall_)
    for s in (-1, 1):
        gable = [p(a+s*i, q-j, eave), p(a+s*i, q+j, eave), p(a+s*i, q, eave+rise)]
        b.face(gable if s > 0 else gable[::-1], wall_)
        slope = [p(a-i, q+s*(j+.35), eave-drop), p(a+i, q+s*(j+.35), eave-drop), p(a+i, q, eave+rise), p(a-i, q, eave+rise)]
        b.face(slope if s < 0 else slope[::-1], roof)


def cot(b, at, turn, rng, *, w=9., l=5.8, eave=2.9, rise=2.8, wall_=WHITE, roof=SLATE, size=1.15, lit=.6, end=False):
    """A harled house with a chimney on each gable. With `end` its gable looks at the water."""
    p = local(at, turn+(pi/2 if end else 0.), size)
    gabled(b, p, w, l, eave, rise, wall_, roof)
    for s in (-1, 1):
        solid(b, p, [(eave+.5*rise, 1.1, 1.3, s*(w/2-.62)), (eave+rise+1.1, 1.1, 1.3, s*(w/2-.62))], wall_, True)
        solid(b, p, [(eave+rise+1.1, .8, 1., s*(w/2-.62)), (eave+rise+1.6, .7, .9, s*(w/2-.62))], 'a8653f', True)
    light = lambda: 'Small window %d' % (rng.choice((0, 0, 1)) if rng.random() < lit else rng.choice((2, 3)))
    front, side_ = (lambda u, h, out: p(u, -l/2-out, h)), (lambda u, h, out: p(-w/2-out, -u, h))
    for h in (.9,) if eave < 4 else (.9, 3.5):
        for u in ((-.31*w, .31*w) if w < 9.5 else (-.36*w, -.16*w, .32*w)):
            panel(b, front, u, h, 1.15, 1.35, light())
        for u in (-1.5, 1.5) if end else ():
            panel(b, side_, u, h, 1.1, 1.35, light())
    panel(b, front, .06*w, 0., 1.15, 2.1, rng.choice(('7a3027', '2f4a5c', '3f5b4c')))
    if end:
        panel(b, side_, 0., eave+.3, .9, 1.1, light())


def lantern_(b, p, a, q, base, tall=4.6):
    turned(b, p, a, q, [(base, .15), (base+tall, .1)], '3f4347', 4)
    turned(b, p, a, q, [(base+tall, .4), (base+tall+.7, .34)], bd._spark('ffc67a', 15.), 6, True)


def dyke(b, corners, mat, tall=1.45, wide=.8):
    """A wall over the ground through points (x, d)."""
    path = []
    for (x, d), (i, j) in zip(corners, corners[1:]):
        n = max(1, round(hypot(i-x, j-d)/.3))
        path += [(x+(i-x)*k/n, d+(j-d)*k/n) for k in range(n)]
    path = [(*q, level_at(*q)) for q in (*path, corners[-1])]
    for (x, d, z), (i, j, e) in zip(path, path[1:]):
        n = max(1e-6, hypot(i-x, j-d))/(.5*wide*REAL)
        a, c = (d-j)/n, (i-x)/n
        h, g = (tall*REAL*(1+.13*sin(31.*q+17.*w)) for q, w in ((x, d), (i, j)))
        b.add([(x-a, d-c, z-.06), (i-a, j-c, e-.06), (i-.6*a, j-.6*c, e+g), (x-.6*a, d-.6*c, z+h),
               (i+.6*a, j+.6*c, e+g), (x+.6*a, d+.6*c, z+h), (i+a, j+c, e-.06), (x+a, d+c, z-.06)],
              [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], mat)


def ragged(b, p, start, end, tops, mat, holes=(), thick=1.6, foot=-4.):
    """A broken wall between two points (a, q). tops are heights at even steps, holes lists (step, low, high)."""
    n, (a, q), (c, r) = len(tops)-1, start, end
    long = hypot(c-a, r-q)
    i, j = (q-r)/long*thick/2, (c-a)/long*thick/2
    for k in range(n):
        spans = [(foot, foot, tops[k], tops[k+1])]
        for step, low, high in holes:
            if step == k:
                spans[-1:] = [(*spans[-1][:2], low, low), (high, high, *spans[-1][2:])]
        for e, f, g, h in spans:
            pts = []
            for t, low, high in ((k/n, e, g), ((k+1)/n, f, h)):
                x, y = a+(c-a)*t, q+(r-q)*t
                pts += [p(x-i, y-j, low), p(x+i, y+j, low), p(x+i, y+j, high), p(x-i, y-j, high)]
            b.add(pts, [(0, 4, 7, 3), (5, 1, 2, 6), (3, 7, 6, 2), (1, 0, 3, 2), (4, 5, 6, 7), (1, 5, 4, 0)], mat)


# --- The near cape: a lighthouse, walled fields and a farm ------------------------------------------

for name, tone, dark in (('In-bye • grass', '7f8c3c', '4b5626'), ('In-bye • young grass', '949c4a', '5d6a30'), ('In-bye • hay', 'b09a52', '75602f'),
                         ('In-bye • track', 'b8a07c', '86704f')):
    surface(name, tone, .82, texture=(dark, (.74, .77, 1.12), .12))
    fade_with_distance(name, 100, 242, .529)


def station():
    """A white tower with ochre trim, flat-roofed houses for the keepers and the fog signal on the brow."""
    x, d, z, m = at = seen(5.5, 7.44)
    turn, b, p = .12, city_parts(), local(at, .12)
    plan = lambda a, q: p(a, q, 0)[:2]
    sow([plan(*q) for q in ((-17.5, -7.), (2., -11.5), (31., -11.), (31., 10.), (-17.5, 10.))], 'In-bye • grass')
    dyke(b, [plan(*q) for q in ((-17.5, 10.), (-17.5, -7.), (2., -11.5), (31., -11.), (31., 10.))], WHITE, 1.35)
    turned(b, p, 0, 0, [(-3., 4.9), (1.6, 4.7)], BUFF, 16, True)
    turned(b, p, 0, 0, [(1.6, 4.), (8., 3.45), (15., 3.), (21.6, 2.75)], WHITE, 16)
    turned(b, p, 0, 0, [(21.6, 2.8), (22.7, 3.7), (23.3, 3.9), (23.7, 3.9)], BUFF, 16, True)
    for h in (24.5, 25.2):
        turned(b, p, 0, 0, [(h, 3.75), (h+.16, 3.75)], '2a2c30', 16)
    turned(b, p, 0, 0, [(23.7, 2.5), (25., 2.5)], WHITE, 12)
    turned(b, p, 0, 0, [(25., 2.25), (28.4, 2.25)], bd._spark('ffe6ae', 34.), 12)
    turned(b, p, 0, 0, [(28.4, 2.75), (29., 2.7), (30.2, 1.9), (31., .8), (31.3, .3)], '2a2c30', 12, True)
    turned(b, p, 0, 0, [(31.3, .5), (32.1, .45)], BUFF, 6, True)
    b.tube(p(0, 0, 32.), p(0, 0, 34.), .1*m, '2a2c30', n=3)
    for k in range(12):
        c, s = (f((k+.5)*2*pi/12) for f in (cos, sin))
        b.tube(p(3.75*c, 3.75*s, 23.7), p(3.75*c, 3.75*s, 25.3), .06*m, '2a2c30', n=3)
        b.tube(p(2.3*c, 2.3*s, 25.), p(2.3*c, 2.3*s, 28.4), .08*m, '2a2c30', n=3)
    for h, r in ((5.4, 3.7), (11., 3.3), (16.6, 2.96)):
        for f in (lambda u, e, out: p(u, -r-out, e), lambda u, e, out: p(-r-out, -u, e)):
            panel(b, f, 0, h-.3, 1.7, 2.5, BUFF, .02)
            panel(b, f, 0, h, 1.05, 1.8, 'Small window %d' % (h < 12.), .08)
    for a, q, w, l in ((17., -2.5, 21., 9.), (-11.5, .5, 11., 8.)):
        o = local(settle((*plan(a, q), 0., m), turn, l), turn)
        solid(b, o, [(-3., w, l), (4.4, w, l)], WHITE)
        solid(b, o, [(4.4, w+.7, l+.7), (5.2, w+.7, l+.7)], BUFF, True)
        front, side_ = (lambda u, h, out: o(u, -l/2-out, h)), (lambda u, h, out: o(-w/2-out, -u, h))
        for s in (-1, 1):
            solid(b, o, [(5., 1.6, 2.6, s*.28*w, 1.), (7.6, 1.6, 2.6, s*.28*w, 1.)], WHITE, True)
            solid(b, o, [(7.6, 1.9, 2.9, s*.28*w, 1.), (8.1, 1.9, 2.9, s*.28*w, 1.)], BUFF, True)
        n = round(w/3.4)
        for k in range(n):
            u = (k+.5-n/2)*(w-1.6)/n
            panel(b, front, u, .9, 1.8, 2.4, BUFF, .04)
            panel(b, front, u, 1.2, 1.2, 1.8, 'Small window %d' % (0, 1, 0, 2, 0, 1)[k], .1)
        for u in (-2., 2.):
            panel(b, side_, u, 1.2, 1.2, 1.8, 'Small window %d' % (u > 0), .06)
    # The horn turns towards the open sea on the left.
    o = local(settle(seen(4.1, 6.9), 0., 5.), .1)
    solid(b, o, [(-3., 5., 5.), (3., 5., 5.)], WHITE, True)
    solid(b, o, [(3., 5.6, 5.6), (3.5, 5.6, 5.6)], BUFF, True)
    b.tube(o(.6, 0, 4.2), o(-2., -.8, 5.), .4*m, 'b8382a', .55*m, 8)
    b.tube(o(-2., -.8, 5.), o(-5.4, -2.2, 5.5), .55*m, 'b8382a', 1.4*m, 8)
    bd.veil(b, thin(d)).draw('Lighthouse station', 0, 0, 0)
    lamp('Station light', xyz(*p(8., -9.6, 3.6)), 20., .5*m, 'ffc27a')


def sow(corners, mat):
    """Give the ground inside a convex outline (x, d) another colour."""
    for ob in capes_:
        flat = np.empty(3*len(ob.data.polygons))
        ob.data.polygons.foreach_get('center', flat)
        p = flat.reshape(-1, 3)
        x, d = C*p[:, 0]-S*p[:, 1], S*p[:, 0]+C*p[:, 1]
        inside = np.ones(len(x), bool)
        for (a, c), (e, g) in zip(corners, corners[1:]+corners[:1]):
            inside &= (e-a)*(d-c)-(g-c)*(x-a) > 0
        if inside.any():
            if mat not in ob.data.materials:
                ob.data.materials.append(material(mat))
            for k in np.flatnonzero(inside):
                if ob.data.polygons[k].material_index > 3:
                    ob.data.polygons[k].material_index = ob.data.materials.find(mat)


def grazing(columns, lines, kinds, seed, sheep=4, tall=1.45):
    """Walled fields with sheep in them. Each line lists the heights in the frame at which a wall meets the columns.
    kinds gives the crop for every field, row by row, or None where the land stays open."""
    rng, b = Random(seed), city_parts()
    stone_, built, share = tint('Dry stone', '9d9080', '5d534b', scale=(6., 6., 9.)), set(), []
    knots = [[seen(u+.2*j*sin(2.3*i+seed), v)[:2] for i, (u, v) in enumerate(zip(columns, line))] for j, line in enumerate(lines)]
    for j, row in enumerate(kinds):
        for i, kind in enumerate(row):
            if not kind:
                continue
            corners = [knots[j][i], knots[j][i+1], knots[j+1][i+1], knots[j+1][i]]
            sow(corners, 'In-bye • '+kind)
            share += [thin(q[1]) for q in corners]
            # Neighbours share a wall.
            for q, r in zip(corners, corners[1:]+corners[:1]):
                if (q, r) not in built and (r, q) not in built:
                    built.add((q, r))
                    dyke(b, [q, r], stone_, tall)
            for _ in range(sheep if kind != 'hay' else 0):
                s, t = rng.uniform(.12, .88), rng.uniform(.12, .88)
                x, d = (sum(w*q[k] for w, q in zip(((1-s)*(1-t), s*(1-t), s*t, (1-s)*t), corners)) for k in (0, 1))
                p = local((x, d, level_at(x, d), REAL), rng.uniform(0, 6), 1.5)
                solid(b, p, [(.3, .9, .4), (.6, 1.3, .66), (1.05, 1.2, .6), (1.25, .7, .25)], 'f1eadb', True)
                solid(b, p, [(.8, .32, .32, .8), (1.3, .24, .26, .9)], '3a322e', True)
    bd.veil(b, sum(share)/len(share)).draw('Fields and sheep', 0, 0, 0)


def farm(b, at, turn, rng):
    """A farmhouse of two storeys, a long byre with a rusty roof and a barn."""
    p = local(at, turn)
    cot(b, settle(at, turn, 7.), turn, rng, w=12., l=7., eave=5.4, rise=3.2, size=1.1, lit=.9)
    for a, q, w, l, eave, rise, wall_, roof, doors in ((21., 4., 22., 7., 3.4, 3.2, 'b3a797', RUST, ((-6., 2.6, 2.8), (6., 2.6, 2.8))),
                                                       (20., -9., 10., 8., 4.6, 3.6, 'c9beac', SLATE, ((0., 4., 3.8),))):
        o = local(settle((*p(a, q, 0)[:2], 0., REAL), turn, l), turn)
        gabled(b, o, w, l, eave, rise, wall_, roof)
        for u, wide, tall in doors:
            panel(b, lambda e, h, out: o(e, -l/2-out, h), u, 0., wide, tall, '4a3a30')


# --- The second cape: a harbour village under the cliff, crofts and a ruin on the skyline ------------

def ruin():
    """What the wind has left of a tower house. One can see the sky through its windows."""
    at = seen(-5.05, skyline(-5.05)-.1)
    b, p = city_parts(), local(at, .3, 1.1)
    stone_ = tint('Castle rubble', '8f7d6c', '5a4d45', scale=(4., 4., 5.))
    ragged(b, p, (-6., -5.), (6., -5.), [18., 19., 17.5, 12.5, 9., 10.5, 7.5], stone_, ((1, 10.5, 14.), (1, 4., 7.), (4, 3.6, 6.4)))
    ragged(b, p, (-6., 5.), (-6., -5.), [16., 20., 22.5, 20., 18.], stone_, ((1, 9., 12.5), (2, 3.5, 6.)))
    ragged(b, p, (6., 5.), (-6., 5.), [13., 12., 7., 6., 9.5, 16.], stone_, ((4, 4., 6.5),))
    ragged(b, p, (6., -5.), (6., 5.), [7.5, 5., 6.5, 11., 13.], stone_)
    ragged(b, p, (6., -4.), (25., -7.), [5.5, 6.5, 4., 2.4, 4.6, 5.4, 2.8, 1.6], stone_)
    ragged(b, p, (25., -7.), (27., 6.), [1.6, 6., 11.5, 13.5, 8.5, 3.], stone_, ((2, 4., 8.),))
    ragged(b, p, (27., 6.), (8., 8.), [3., 4.6, 3.8, 6., 5., 2.5], stone_, ((3, 1.6, 3.8),))
    ragged(b, p, (-6., 4.), (-19., 1.), [6., 3.2, 4.4, 2., .6], stone_)
    bd.veil(b, .7*thin(at[1])).draw('Castle ruin', 0, 0, 0)


def brae(x, t):
    """The green shelf under the cliff. t runs from the quay to the foot of the rock."""
    inner = shore(capes[1], x)+5.
    end = ease((abs(x+.9)-4.1)/2.1)
    front = (143.2+.6*cos(.42*x+.5))*(1-end)+(inner-1.2)*end
    z = .37+1.62*min(1., max(0., (t-.1)/.7))*(1-.4*end)+.05*sin(1.7*x+9*t)*min(1., 6*t)
    return front+(inner-front)*t, z


HARLED = (WHITE, 'f0e6cf', WHITE, 'e4bf6a', WHITE, 'c96f4a', 'f0e6cf', '8fabb0', WHITE, 'e9d3b0')


def village():
    """Whitewashed and painted houses in three rows above the quay, the kirk and a stone pier."""
    rng, share = Random(4), thin(147.)
    for name, tone, dark in (('Harbour wall', '8d8075', '564c47'), ('Harbour street', 'b3a591', '877866'), ('Harbour green', '87893c', '4f5226')):
        surface(name, tone, .84, texture=(dark, (1.4, 1.4, 2.2), .08))
        fade_with_distance(name, 100, 242, .529)
    columns, rows, points, faces, slots = 88, 28, [], [], []
    for i in range(columns+1):
        x = -7.4+13.*i/columns
        for j in range(rows+1):
            d, z = brae(x, max(0, j-1)/(rows-1))
            points.append(xyz(x, d-.02*(j < 1), z-2.2*(j < 1)))
            if i and j:
                k = len(points)-1
                faces.append((k-rows-2, k-1, k, k-rows-1))
                slots.append(0 if j == 1 else 1 if j < 4 else 2)
    ob = mesh('Shore', points, faces, ['Harbour wall', 'Harbour street', 'Harbour green'], False, slots)
    for poly in ob.data.polygons:
        poly.use_smooth = poly.material_index == 2
    b = city_parts()

    def lot(x, t):
        d, z = brae(x, t)
        return x, d, z, REAL
    # Four rows as (t, across, two storeys, gable to the water).
    for r, (t, places, tall, ends) in enumerate(((.105, (-4.95, -3.8, -2.62, -1.45, -.28, .9, 2.1, 3.2), (0, 2, 3, 5, 7), (1, 6)),
                                                 (.29, (-5.1, -4.05, -3.05, -1.95, -.8, .35, 1.5, 2.65, 3.7), (1, 4, 6), (3, 7)),
                                                 (.49, (-4.8, -3.75, -.35, .75, 1.9, 3.05), (1, 3), (4,)),
                                                 (.72, (-4.4, -3.3, .1, 1.25, 2.4), (), ()))):
        for k, x in enumerate(places):
            cot(b, lot(x+rng.uniform(-.06, .06), t+.02*sin(3.*x)), rng.uniform(-.1, .1), rng, w=rng.uniform(7.8, 9.2), eave=5.3 if k in tall else 2.9,
                wall_=HARLED[(k+4*r) % 10], end=k in ends)
    # The kirk stands on the brae in the middle, its tower towards the sea on the left.
    p = local(lot(-1.75, .53), .08, 1.15)
    gabled(b, p, 15., 7.6, 5.2, 4.6, WHITE, SLATE)
    for u in (-4.6, -1.4, 1.8, 5.):
        panel(b, lambda e, h, out: p(e, -3.8-out, h), u, 1.4, 1.2, 3., 'Small window %d' % (u < 4))
    solid(b, p, [(-3., 4.6, 4.6, -9.), (12., 4.4, 4.4, -9.)], WHITE)
    solid(b, p, [(12., 5., 5., -9.), (12.5, 5., 5., -9.)], RUBBLE, True)
    solid(b, p, [(12.5, 4.4, 4.4, -9.), (21.5, .1, .1, -9.)], SLATE, True)
    for f in (lambda e, h, out: p(e-9., -2.25-out, h), lambda e, h, out: p(-11.25-out, -e, h)):
        panel(b, f, 0, 8.6, 1.5, 2.2, '3d3f42')
        panel(b, f, 0, 4., 1., 1.9, 'Small window 1')
    # The mole bends around the boats. A light stands at its head.
    way = [(3.1, 144.4), (3.2, 141.6), (2.6, 139.4), (1.3, 138.1), (-.3, 137.5), (-1.9, 137.4)]
    sections = []
    for k, (x, d) in enumerate(way):
        (i, j), (a, c) = way[max(0, k-1)], way[min(len(way)-1, k+1)]
        n = hypot(a-i, c-j)
        i, j = (c-j)/n, (i-a)/n
        # From the berths over the parapet down to the sea on the outside.
        sections.append([(x-i*s, d-j*s, z) for s, z in ((-.36, -1.4), (-.3, .46), (.27, .46), (.27, .72), (.4, .72), (.45, .16), (.52, -1.4))])
    stone_, wet = tint('Mole', 'b5a898', '7d7066', scale=(3., 3., 5.)), tint('Mole', '5a514b')
    for q, r in zip(sections, sections[1:]):
        for k in range(6):
            b.face([q[k], r[k], r[k+1], q[k+1]], stone_ if k < 5 else wet)
    b.face(sections[-1], stone_)
    x, d = way[-1]
    p = local((x+.1, d, .46, REAL))
    turned(b, p, 0, 0, [(0., 1.3), (5.4, 1.)], WHITE, 8)
    turned(b, p, 0, 0, [(5.4, 1.4), (5.8, 1.4)], BUFF, 8, True)
    turned(b, p, 0, 0, [(5.8, .75), (7.2, .75)], bd._spark('62e08c', 26.), 8, True)
    for x, d in way[1:-1]:
        lantern_(b, local((x, d, .46, REAL)), 0, 0, 0.)
    for k in range(7):
        x = -4.6+1.2*k
        d, z = brae(x, .012)
        lantern_(b, local((x, d, z, REAL)), 0, 0, 0.)
    for x, d, tone, turn in ((-1.2, 141.2, '2f6388', .2), (.4, 141.4, 'd8b04a', 3.3), (1.8, 141.9, '3f7a5f', 3.), (-3.5, 140.4, '3f7a5f', .25), (-3.9, 133.4, '2f6388', .2),
                             (.35, 133.8, 'b2402c', 3.)):
        creel_boat(b, (x, d, sea(x, d), REAL), turn, tone, rng)
    bd.veil(b, share).draw('Harbour village', 0, 0, 0)
    for x in (-3.2, 1.2):
        d, z = brae(x, .01)
        lamp('Harbour light', xyz(x, d-.1, z+.62), 14., .05, 'ffb868')


def crofts():
    """White houses that lie scattered over the slopes, each with a byre."""
    rng = Random(12)
    for u, v, turn, wall_ in ((4.05, 8.1, .2, WHITE), (6.35, 8.4, -.1, WHITE), (7.75, 8.2, .3, 'f0e6cf'), (9.5, 8.42, .1, WHITE), (10.7, 8.2, .1, WHITE), (12.3, 8.4, -.2, WHITE),
                              (14.6, 8.3, .2, 'f0e6cf'), (17.2, 8.4, .1, WHITE), (-3.7, 7.42, .2, WHITE), (-1.1, 7.9, -.1, WHITE)):
        x, d, z, m = seen(u, v)
        b = city_parts()
        cot(b, settle((x, d, z, m), turn, 5.8), turn, rng, w=9.5, wall_=wall_, lit=1., size=1.)
        o = local((x, d, z, m), turn)(rng.choice((-11., 11.5)), -1.5, 0)
        gabled(b, local(settle((*o[:2], 0., m), turn, 5.), turn), 7., 4.6, 2.4, 2.2, 'b3a797', rng.choice((RUST, SLATE)))
        bd.veil(b, thin(d)).draw('Croft', 0, 0, 0)


# --- Rocks that the sea has cut from the capes --------------------------------------------------------

def beds(z, cut={}):
    """Stone in level beds. Wet and black at the foot."""
    k = floor(z/.31)
    return 0 if z < .42 else cut.setdefault(k, 1+(sin(12.9*k)*43758 % 1 > .42))


def seastack(x, d, r, h, seed, lean=0., sides=15):
    """A pointed stack of level beds. Every bed has broken back a little differently along its joints."""
    cut = Random(seed)
    spin, form = cut.uniform(0, 6), [cut.uniform(.8, 1.18) for _ in range(sides)]
    z, previous, tip = -1.3, None, h*cut.uniform(.93, .97)
    while z < tip:
        top = min(h, z+cut.uniform(.16, .42))
        t = max(0., .5*(z+top)/h)
        wide = r*(.94*(1-t)**.74+.06)*cut.uniform(.94, 1.06)*(1.22 if top < .5 else 1.)
        side, m = lean*max(0., z)+cut.uniform(-.07, .07)*r, beds((z+top)/2)
        for e, g in ((z, 1.), (top, cut.uniform(.9, .99))):
            ring = []
            for i in range(sides):
                a = spin+2*pi*i/sides
                q = wide*g*form[i]*(1+.1*sin(3*a+2.3*z+seed))*cut.uniform(.93, 1.07)
                ring.append(xyz(x+side+q*cos(a), d+.75*q*sin(a), e+cut.uniform(-.05, .05)))
            for i in range(sides) if previous else ():
                basalt.face([previous[i-1], previous[i], ring[i], ring[i-1]], m if e > z else 2)
            previous = ring
        z = top
    crown = xyz(x+lean*h, d, h+.12*r)
    for i in range(sides):
        basalt.face([previous[i-1], previous[i], crown], 2)


def seaarch(x, d, wide, tall, deep, gap, rise, off, seed):
    """A block of the cape with a hole that the swell has broken through it."""
    cut = Random(seed)
    n, m, spring = 40, 5, .45*rise
    shape = []
    for i in range(n+1):
        t, s = i/n, -1 if i < n/2 else 1
        foot = min(1., 4*min(t, 1-t))
        a = pi*(1-min(1., max(0., 2*t-.5)))
        inner = (off+(.5*gap*s*(1.+.1*sin(5.*t)) if foot < 1 else .5*gap*cos(a)), -1.3+(spring+1.3)*foot if foot < 1 else spring+(rise-spring)*sin(a))
        across = -.5+min(1., max(0., 2*t-.5))
        top = tall*(.86+.14*sin(3.4*across+1.9)+.05*sin(13.*across))
        outer = (wide*(s*.5 if foot < 1 else across)*(1.+.12*(1-foot)), -1.3+(top+1.3)*foot if foot < 1 else top)
        rows = ([], [])
        for k in range(m+1):
            f = k/m
            a, z = (p+(q-p)*f+cut.uniform(-.05, .05) for p, q in zip(inner, outer))
            for side, row in zip((-1, 1), rows):
                row.append(xyz(x+a, d+side*(.5*deep*(1.25-.4*max(0., z)/tall)*(1-.24*f**3)+cut.uniform(-.09, .09)), z))
        shape.append(rows)
    for q, r in zip(shape, shape[1:]):
        for k in range(m):
            z = (q[0][k].z+r[0][k+1].z)/2
            basalt.face([q[0][k], q[0][k+1], r[0][k+1], r[0][k]], beds(z))
            basalt.face([r[1][k], r[1][k+1], q[1][k+1], q[1][k]], beds(z))
        level_ = min(q[0][m].z, r[0][m].z)
        basalt.face([q[0][m], q[1][m], r[1][m], r[0][m]], 3 if level_ > .72*tall else beds(level_))
        basalt.face([r[0][0], r[1][0], q[1][0], q[0][0]], beds(r[0][0].z))


def collar(x, d, a, b, seed, wide=.42):
    """Surf around the foot of a rock."""
    for j in range(3):
        def foam(t):
            w = pi*(1.06*t+.97)
            r = 1.02+.16*j+.05*sin(9*w+j+seed)
            return x+a*r*cos(w), d+b*r*sin(w)
        breaker(foam, 30, wide*(1-.2*j), .5*wide, .16+.1*j)
    spray(x-.5*a, d-b, .4*a, .55*a, 18)


# --- Ships -------------------------------------------------------------------------------------------

PLAN = ((-.5, -.36), (-.36, -.48), (.1, -.5), (.3, -.4), (.42, -.2), (.5, 0), (.42, .2), (.3, .4), (.1, .5), (-.36, .48), (-.5, .36))


def hull(b, p, long, beam, sheer, mat, boot='8a3a2a', inside='8c7a64', low=-.8, lift=.6, band=None):
    """A hull with a raised bow towards +a. `band` is a white line below the rail."""
    def ring(h, s, w, up_=0.):
        return [p(a*long*s, q*beam*w, h+up_*sheer*lift*max(0., a+.05)**1.7*2.8) for a, q in PLAN]
    rings(b, [ring(low, .86, .7), ring(.1*sheer, .93, .93)], boot, False)
    rings(b, [ring(.1*sheer, .931, .931), ring(.55*sheer, .97, .985, .6), ring(sheer, 1., 1., 1.)], mat, False)
    if band:
        rings(b, [ring(.8*sheer, .99, 1.004, .9), ring(.93*sheer, 1., 1.008, .97)], band, False)
    b.face(ring(.72*sheer, .97, .95, .8), inside)


def creel_boat(b, at, turn, tone, rng):
    """A small open boat with its wheelhouse forward."""
    p, m = local(at, turn, 1.1), at[3]
    hull(b, p, 10.5, 3.7, 1.6, tone, band=WHITE, low=-.5)
    solid(b, p, [(1.1, 2.9, 2.3, 1.2), (3.9, 2.7, 2.1, 1.2)], WHITE, True)
    solid(b, p, [(3.9, 3.3, 2.6, 1.25), (4.1, 3.3, 2.6, 1.25)], tone, True)
    for s in (-1, 1):
        panel(b, lambda u, h, out: p(1.2+s*u, -s*(1.13+out), h), 0, 2.5, 2., .9, 'Small window %d' % rng.choice((0, 2)))
    b.tube(p(-.2, 0, 3.9), p(-.2, 0, 8.4), .09*m, WHITE, .05*m, 4)
    for k in range(3):
        solid(b, p, [(1.1, .9, 1.1, -2.2-.95*k), (1.8, .8, 1., -2.2-.95*k)], ('4f5f63', 'c0642f')[k % 2], True)


def gulls(b, p, places, rng, size=1.35):
    """Birds on spread wings."""
    for a, q, h in places:
        turn, roll, w = rng.uniform(-.9, .9), rng.uniform(-.5, .5), size*rng.uniform(.8, 1.2)
        c, s = cos(turn), sin(turn)
        wing = lambda e, f, g: p(a+w*(e*c-f*s), q+w*(e*s+f*c), h+w*(g+roll*e))
        for side in (-1, 1):
            quad = [wing(0, -.22, 0), wing(side*.55, -.2, .3), wing(side*1.15, .1, .12), wing(side*.5, .16, .28)]
            b.face(quad, 'f6f3ea')
            b.face(quad[::-1], 'c9cdd0')
        solid(b, lambda i, j, k: wing(i, j, k), [(-.12, .16, .7), (.1, .1, .5)], 'f6f3ea', True)


def trawler(at, turn, share):
    """Homeward bound with the catch, a cloud of gulls behind her."""
    rng, b, p, m = Random(8), city_parts(), local(at, turn), at[3]
    hull(b, p, 27., 7.6, 3.3, '2c5a80', band=WHITE, inside='7d6a58', low=-1.2)
    solid(b, p, [(2.2, 10., 5.6, -.5), (5.4, 9.6, 5.4, -.5)], WHITE, True)
    solid(b, p, [(5.4, 5., 4.8, 2.), (8.2, 4.6, 4.4, 1.8)], WHITE, True)
    solid(b, p, [(8.2, 5.8, 5.4, 1.9), (8.6, 5.6, 5.2, 1.9)], '2c5a80', True)
    solid(b, p, [(5.4, 1.6, 1.4, -3.4), (9., 1.5, 1.3, -3.6)], BUFF, True)
    for s in (-1, 1):
        for u in (-1.3, 0., 1.3):
            panel(b, lambda e, h, out: p(2.+s*e, -s*(2.3+out), h), u, 6.5, 1.05, 1.1, 'Small window 0', .1)
        for u in (-3.4, -1.2, 1., 3.2):
            panel(b, lambda e, h, out: p(-.5+s*e, -s*(2.75+out), h), u, 3.6, .8, .8, 'Small window %d' % (u > 0), .1)
        b.tube(p(-11.4, s*2.7, 2.6), p(-11.4, s*2.3, 9.4), .28*m, 'd8b04a', n=5)
    panel(b, lambda e, h, out: p(4.25+out, e, h), 0, 6.5, 3.6, 1.1, 'Small window 0', .12)
    b.tube(p(-11.4, -2.5, 9.3), p(-11.4, 2.5, 9.3), .26*m, 'd8b04a', n=5)
    b.tube(p(.6, 0, 8.6), p(.3, 0, 15.6), .2*m, 'd8b04a', .1*m, 5)
    b.tube(p(9., 0, 5.2), p(8.7, 0, 11.6), .18*m, 'd8b04a', .1*m, 5)
    for q, r in (((.3, 0, 15.), (8.7, 0, 11.4)), ((.3, 0, 15.), (-11.4, 0, 9.4)), ((8.7, 0, 11.4), (13., 0, 6.2)), ((.4, 0, 12.4), (-7., 0, 7.6))):
        b.tube(p(*q), p(*r), .05*m, '6f675c', n=3)
    b.tube(p(-8., -2.2, 3.7), p(-8., 2.2, 3.7), 1.15*m, '3f7f6a', n=8)
    solid(b, p, [(2.3, 2.4, 4.6, -5.4), (3.6, 2.2, 4.4, -5.4)], 'c0642f', True)
    turned(b, p, .3, 0, [(15.6, .32), (16.3, .32)], bd._spark('ffe2b0', 24.), 5, True)
    turned(b, p, -11.4, 0, [(9.6, .3), (10.2, .3)], bd._spark('ffe2b0', 20.), 5, True)
    gulls(b, p, [(rng.uniform(-40., -6.)*rng.uniform(.5, 1.), rng.uniform(-7., 7.), rng.uniform(3., 17.)) for _ in range(34)], rng)
    bd.veil(b, share).draw('Trawler', 0, 0, 0)


def service_ship(at, turn, share):
    """She tends the machines: a broad working deck with a knuckle-boom crane, the bridge far forward."""
    b, p, m = city_parts(), local(at, turn), at[3]
    navy, yellow, white = '27435f', 'e8a922', 'f4efe4'
    hull(b, p, 40., 10.6, 3.2, navy, band=white, inside='8f5138', low=-1.4, lift=.34)
    # The raised forecastle.
    fore = ((3., -.485), (4., -.5), (12., -.4), (16.8, -.2), (20.1, 0.), (16.8, .2), (12., .4), (4., .5), (3., .485))
    lift = lambda a: .34*3.2*max(0., a/40.+.05)**1.7*2.8
    rings(b, [[p(a, q*10.6, 3.1+lift(a)) for a, q in fore], [p(1.02*a, q*10.8, 6.+lift(a)) for a, q in fore]], white, False)
    b.face([p(1.01*a, q*10.7, 5.3+lift(a)) for a, q in fore], 'a9aeb0')
    b.face([p(3., 5.2, 2.4), p(3., -5.2, 2.4), p(3.02, -5.3, 6.1), p(3.02, 5.3, 6.1)], white)
    solid(b, p, [(5.2, 10., 8.8, 8.6), (8.6, 9.6, 8.6, 8.6)], white, True)
    solid(b, p, [(8.6, 11., 9.8, 8.6), (8.9, 11., 9.8, 8.6)], 'cfd3d2', True)
    solid(b, p, [(8.9, 7., 8., 9.), (10., 7.2, 8.2, 9.), (11.2, 7.8, 8.6, 9.2), (11.6, 7., 8., 8.8)], white, True)
    solid(b, p, [(11.6, 8.2, 9., 9.), (12., 8., 8.8, 9.)], navy, True)
    for s in (-1, 1):
        for u in (-2.6, -.9, .8, 2.5):
            panel(b, lambda e, h, out: p(9.+s*e, -s*(4.12+.27*(h-9.9)/1.2+out), h), u, 9.9, 1.45, 1.3, 'Small window 0', .12)
        for u in (-3.6, -1.2, 1.2, 3.6):
            panel(b, lambda e, h, out: p(8.6+s*e, -s*(4.36+out), h), u, 6.6, 1., 1., 'Small window %d' % (u > 0), .1)
        for a in (5.5, 9., 12.5):
            panel(b, lambda e, h, out: p(a+s*e, -s*(5.35-.62*max(0., a-4.)/8.+out), h), 0, 4.3+lift(a), .8, .8, 'Small window 1', .14)
        solid(b, p, [(5.3, 2., 1.5, 4.3, s*3.6), (12.2, 1.8, 1.4, 4.2, s*3.6)], yellow, True)
        solid(b, p, [(12.2, 1.9, 1.5, 4.2, s*3.6), (13.2, 1.8, 1.4, 4.2, s*3.6)], '2b2d31', True)
        # The A-frame at the stern, and rails.
        b.tube(p(-17.6, s*3.8, 3.), p(-19.2, s*3.2, 9.4), .34*m, yellow, n=5)
        b.tube(p(-18.6, s*5., 4.4), p(2.6, s*5.2, 4.4), .07*m, white, n=3)
        for k in range(8):
            b.tube(p(-18.6+3.*k, s*5.1, 3.), p(-18.6+3.*k, s*5.1, 4.4), .07*m, white, n=3)
    b.tube(p(-19.2, -3.4, 9.3), p(-19.2, 3.4, 9.3), .34*m, yellow, n=5)
    for u in (-2.7, -.9, .9, 2.7):
        panel(b, lambda e, h, out: p(12.8+.3*(h-9.9)/1.2+out, e, h), u, 9.9, 1.5, 1.3, 'Small window 0', .14)
        panel(b, lambda e, h, out: p(5.35-out, -e, h), u, 9.9, 1.4, 1.1, 'Small window 0', .14)
    # Mast, radar and a dome.
    b.tube(p(8., 0, 12.), p(7.6, 0, 18.5), .32*m, white, .14*m, 6)
    solid(b, p, [(14.6, .5, 4.6, 7.9), (15., .5, 4.6, 7.9)], white, True)
    solid(b, p, [(16.6, .4, 3., 7.8), (16.9, .4, 3., 7.8)], 'b8382a', True)
    turned(b, p, 11., 2.2, [(12., .5), (12.8, 1.), (13.8, .9), (14.4, .3)], white, 8, True)
    # The crane swings a mooring buoy over the deck.
    turned(b, p, -2.4, 2.6, [(2.3, 1.2), (6.6, 1.05), (6.7, 1.5), (7.8, 1.4)], yellow, 9, True)
    for q, r, w in (((-2.4, 2.6, 7.4), (-7.2, 1.4, 15.4), .62), ((-7.2, 1.4, 15.4), (-14.4, -.2, 13.4), .42)):
        b.tube(p(*q), p(*r), w*m, yellow, .8*w*m, 5)
    b.tube(p(-3.6, 2.3, 7.6), p(-6.3, 1.6, 12.6), .22*m, 'c9ccc9', n=5)
    b.tube(p(-14.4, -.2, 13.3), p(-14.4, -.2, 8.6), .08*m, '3a3d42', n=3)
    turned(b, p, -14.4, -.2, [(6., .4), (6.5, 1.25), (7.6, 1.3), (8.2, .8), (8.7, .2)], yellow, 9, True)
    solid(b, p, [(2.3, 6.1, 2.5, -9., -3.), (4.9, 6.1, 2.5, -9., -3.)], '3b7396', True)
    b.tube(p(-9.4, 2., 4.1), p(-9.4, 4., 4.1), 1.8*m, 'b8382a', n=10)
    for a in (-13.6, -16.):
        turned(b, p, a, -3.4, [(2.3, .7), (2.9, 1.1), (3.7, 1.05), (4.3, .3)], 'e0622c', 8, True)
    # A rescue boat in its davit.
    for s in (-1, 1):
        q = lambda i, j, h: p(4.6+i, s*4.9+j, 6.3+h)
        hull(b, q, 5., 1.9, 1., 'e0622c', 'e0622c', '4c4e52', low=0., lift=.3)
    for a, h, tone in ((7.6, 18.5, 'ffe2b0'), (7.9, 15.1, 'ff4a32'), (-19.2, 9.7, 'ffe2b0')):
        turned(b, p, a, 0, [(h, .34), (h+.7, .3)], bd._spark(tone, 26.), 5, True)
    bd.veil(b, share).draw('Service ship', 0, 0, 0)
    lamp('Deck light', xyz(*p(-3., -.5, 10.6)), 26., .5*m, 'ffdba6')


def ferry(at, turn, share):
    """The island boat: black below, white above, with two red funnels."""
    b, p, m = city_parts(), local(at, turn), at[3]
    hull(b, p, 54., 11., 4., '262a33', '9c3a2c', '6d6f70', low=-1.2, lift=.3)
    solid(b, p, [(3., 40., 10.2, -2.), (8.2, 39., 10., -2.)], WHITE, True)
    solid(b, p, [(8.2, 27., 9., 1.), (11., 26., 8.8, 1.)], WHITE, True)
    solid(b, p, [(11., 7., 9.6, 12.), (13.8, 6., 9., 11.6)], WHITE, True)
    for s in (-1, 1):
        for low, n, half, mid in ((5.2, 13, 18., -2.), (9.1, 9, 12., 1.)):
            for k in range(n):
                panel(b, lambda e, h, out: p(mid+s*e, -s*((5.05 if mid < 0 else 4.45)+out), h), (2*k/(n-1)-1)*half, low, 1.6, 1.3, 'Small window %d' % (0, 1, 0)[k % 3], .12)
        panel(b, lambda e, h, out: p(11.8+s*e, -s*(4.65+out), h), 0, 12., 4.6, 1.1, 'Small window 0', .14)
        solid(b, p, [(11., 3.4, 2.4, -5., s*2.6), (15.6, 3.2, 2.2, -5.4, s*2.6)], 'b8382a', True)
        solid(b, p, [(15.6, 3.3, 2.3, -5.4, s*2.6), (17., 3.2, 2.2, -5.5, s*2.6)], '262a33', True)
    b.tube(p(9., 0, 13.8), p(8.6, 0, 20.5), .24*m, WHITE, .12*m, 5)
    turned(b, p, 8.6, 0, [(20.5, .45), (21.4, .45)], bd._spark('ffe2b0', 24.), 5, True)
    bd.veil(b, share).draw('Island ferry', 0, 0, 0)


def sloop(at, turn, share, heel=.13):
    """One sail, close to the wind."""
    x, d, z, m = at
    b, c, s = city_parts(), cos(turn), sin(turn)
    p = lambda a, q, h: (x+m*(a*c-(q+heel*h)*s), d+m*(a*s+(q+heel*h)*c), z+m*h)
    hull(b, p, 12.6, 3.7, 1.35, 'f1eadb', '27425f', 'b98d5d', low=-.6)
    solid(b, p, [(1., 4.6, 2., .4), (1.9, 3.8, 1.6, .3)], WHITE, True)
    b.tube(p(1., 0, 1.), p(1., 0, 16.4), .14*m, 'cbb99c', .08*m, 5)
    b.tube(p(1., 0, 2.4), p(-5.2, .8, 2.3), .12*m, 'cbb99c', n=4)

    def sail(tack, head, clew, belly, mat, n=5):
        rows = []
        for k in range(n+1):
            t = k/n
            a, e = [tack[i]+(head[i]-tack[i])*t for i in range(3)], [clew[i]+(head[i]-clew[i])*t**1.15 for i in range(3)]
            bow = belly*sin(pi*(.12+.8*t))
            rows.append([p(*a), p((a[0]+e[0])/2, (a[1]+e[1])/2+bow, (a[2]+e[2])/2), p(*e)])
        for q, r in zip(rows, rows[1:]):
            for i in (0, 1):
                quad = [q[i], q[i+1], r[i+1], r[i]]
                b.face(quad, mat)
                b.face([(e, f+.01*m, g) for e, f, g in quad[::-1]], mat)
    sail((.8, 0, 2.5), (.8, 0, 16.2), (-5.6, 1., 2.5), .7, tint('Sails', 'b85c3a', .85, rough=.8))
    sail((6.2, 0, 1.7), (1.5, 0, 14.6), (1.1, .9, 2.1), .5, tint('Sails', 'f3e7cf', .9, rough=.8))
    bd.veil(b, share).draw('Sloop', 0, 0, 0)


def moving(at, turn, long, beam, wake, wide=.13):
    """The bow wave along both sides of a ship and the churned water behind her."""
    p = local(at, turn)
    for s in (-1, 1):
        for j in range(2):
            def side_(t):
                x, d, _ = p(.5*long-t*(long+.4*wake), s*(.12+.42*min(1., 3*t)+.09*j+.14*max(0., t-.4))*beam*(1+.05*sin(23*t+j)), 0)
                return x, d
            breaker(side_, 34, wide*(1-.25*j), .6*wide, .22+.2*j)
        def astern(t):
            x, d, _ = p(-.5*long-t*wake, s*beam*(.2+.1*sin(9*t+s)), 0)
            return x, d
        breaker(astern, 26, 1.2*wide, .4*wide, .3)


# --- The painted distance ------------------------------------------------------------------------------

def plane(name, d, foot, haze, line, **options):
    return bd.mountains(name, [(u, v-foot) for u, v in line], d, .5-foot/lens.rise, haze=haze, **options)


def cloud(name, u, v, wide, tall, d, seed, share=.92):
    """A bank of cloud that drags across a summit."""
    T, W = np.meshgrid(np.linspace(-1, 1, 121), np.linspace(-1, 1, 41), indexing='ij')
    puff = bd._fractal(T*wide*.6+seed, W*tall*.9, seed, 5, .5)
    # Dense against the slope on the left, torn into rags down the wind.
    edge = 1-np.abs(T)**(1.6+.9*(T < 0))-np.abs(W*(1+.35*T)+.2*np.sin(2.*T+seed))**1.8
    cover_ = np.clip(1.25*edge+(.55+.5*T)*puff-.08, 0, 1)
    cover_ = share*cover_*cover_*(3-2*cover_)*np.clip((1-np.abs(T))/np.where(T > 0, .6, .15), 0, 1)*np.clip((1-np.abs(W))/.35, 0, 1)
    light = np.clip(.55+.28*W+.5*puff, .25, 1.)
    mat = bd._painted(name, .45, .3, (3., .03), 'eceaee')
    nt = mat.node_tree
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, share_ = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader', 'BsdfTransparent', 'Attribute'))
    share_.attribute_name = 'Cover'
    nt.links.new(share_.outputs['Fac'], shown.inputs[0])
    nt.links.new(clear.outputs[0], shown.inputs[1])
    nt.links.new(end.links[0].from_socket, shown.inputs[2])
    nt.links.new(shown.outputs[0], end)
    points = []
    for a, e in zip((u+T*wide/2+.12*wide*W*.3).ravel(), (v+W*tall/2+.1*T*tall).ravel()):
        x, z = lens.at(a, .5-e/lens.rise, d)
        points.append(xyz(x, d, z))
    i, j = np.meshgrid(np.arange(120), np.arange(40), indexing='ij')
    k = (i*41+j).ravel()
    ob = mesh('Valley • '+name, points, np.stack((k, k+41, k+42, k+1), 1).tolist(), mat, True)
    ones = np.ones(T.shape)
    for label, kind, slot, data in (('Sunlight', 'FLOAT_COLOR', 'color', np.stack((.8*light, .8*light, .9*light, ones), -1)),
                                    ('Tint', 'FLOAT_COLOR', 'color', np.stack((.96*ones, .94*ones, .95*ones, ones), -1)),
                                    ('Openness', 'FLOAT', 'value', .5+.45*light), ('Mist', 'FLOAT', 'value', .45*ones), ('Cover', 'FLOAT', 'value', cover_)):
        ob.data.attributes.new(label, kind, 'POINT').data.foreach_set(slot, data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def far_coast():
    """Lone sandstone mountains behind the capes. The coast falls to the water under the sun."""
    moor_, rock_ = ('6f6a4c', '7f7250'), ('857a7a', '5f5a64')
    plane('Far mountains', 322., 7.6, .8, (
        (-31, 7.2), (-6.6, 7.2), (-6., 7.9), (-5.2, 8.5), (-3.6, 8.95), (-2.4, 9.05), (-1.7, 9.2), (-.2, 9.), (1., 9.15), (3.9, 9.3), (4.8, 9.55), (5.6, 9.4),
        (8.9, 9.3), (9.8, 9.6), (10.6, 9.45), (13.4, 9.4), (14.4, 9.65), (15.6, 9.4), (19., 9.5), (24., 9.3), (31., 9.6)),
        rock=rock_, cover=moor_, treeline=.3, rugged=.7, mist=.3, sky=.35, seed=12, detail=.6, skirt=0)
    plane('Sandstone mountains', 292., 7.55, .62, (
        (-31, 7.), (-7.2, 7.), (-6.7, 7.65), (-6.15, 8.1), (-5.6, 8.5), (-5.15, 9.1), (-4.85, 9.42), (-4.5, 9.5), (-4.15, 9.38), (-3.85, 9.1), (-3.4, 9.24), (-2.9, 9.12),
        (-2.3, 8.75), (-1.7, 8.7), (-1.1, 9.05), (-.6, 9.5), (-.35, 9.62), (.0, 9.42), (.6, 8.95), (1.3, 8.8), (1.8, 9.15), (2.15, 9.55), (2.45, 9.5), (2.75, 9.36),
        (3.1, 9.6), (3.5, 9.4), (4.2, 8.95), (5.4, 8.9), (6.3, 9.3), (7., 9.72), (7.45, 9.85), (7.9, 9.66), (8.7, 9.2), (10., 9.1), (11., 9.5), (11.7, 9.66), (12.5, 9.4),
        (14., 9.1), (15.6, 9.5), (16.4, 9.78), (17.3, 9.55), (19., 9.2), (22., 9.5), (26., 9.2), (31., 9.5)),
        rock=rock_, cover=moor_, treeline=.55, rugged=.9, mist=.35, sky=.2, seed=5, detail=.85, spread=6., skirt=0)
    plane('Foothills', 262., 7.42, .47, (
        (-31, 6.8), (-7.7, 6.8), (-7.35, 7.44), (-6.9, 7.62), (-6.5, 7.86), (-6., 8.), (-5.4, 8.28), (-4.6, 8.42), (-3.8, 8.3), (-2.8, 8.55), (-1.9, 8.4), (-.9, 8.5),
        (.2, 8.3), (1.4, 8.45), (2.6, 8.7), (4., 8.95), (5.4, 8.85), (7., 9.), (8.6, 8.95), (10.4, 9.05), (12., 8.85), (14., 9.), (16.4, 8.9), (19., 9.05), (24., 9.1), (31., 8.9)),
        rock=rock_, cover=('6d6a45', '80714a'), treeline=1.1, rugged=.6, mist=.2, sky=.06, seed=8, detail=.8, spread=4.4, lights=(26, -6.4, 3.),
        skirt=lambda u: 2.6*ease((u+5.6)/.6))


def far_islands():
    """Two islands on the empty horizon: a cluster of peaks under a cloud, and one of flat steps of lava."""
    rock_, moor_ = ('83787a', '5c5863'), ('6c6a50', '7a7156')
    plane('Cloud island', 274., 7.62, .55, (
        (-31, 7.), (-12.75, 7.), (-12.5, 7.75), (-12.1, 8.02), (-11.6, 8.12), (-11.2, 8.4), (-10.85, 8.86), (-10.6, 9.), (-10.3, 8.8), (-10., 8.74), (-9.6, 8.96),
        (-9.3, 9.28), (-9.05, 9.4), (-8.82, 9.22), (-8.6, 8.84), (-8.42, 8.68), (-8.2, 8.6), (-8., 8.2), (-7.85, 8.02), (-7.7, 7.9), (-7.55, 7.7), (-7.45, 7.), (31, 7.)),
        rock=rock_, cover=moor_, treeline=.42, rugged=1.05, mist=.3, sky=.2, seed=3, detail=1.2, spread=2.6, skirt=0)
    plane('Long island', 268., 7.56, .5, (
        (-31, 7.), (-20.2, 7.), (-20., 7.9), (-19.7, 8.3), (-18.9, 8.42), (-18.35, 8.5), (-18.2, 8.85), (-17.95, 9.2), (-17.2, 9.3), (-16.4, 9.27), (-16.2, 8.95), (-15.95, 8.72),
        (-15.2, 8.66), (-14.75, 8.6), (-14.55, 8.25), (-13.9, 8.12), (-13.5, 7.8), (-13.2, 7.), (31, 7.)),
        rock=rock_, cover=moor_, treeline=.5, rugged=.5, mist=.3, sky=.15, seed=16, detail=1.2, spread=2.6, skirt=0)


def turbines():
    """The village owns a few small ones. They stand behind the crest of the second cape."""
    for k, u in enumerate((6.9, 8.35, 9.9, 12.6, 14.4)):
        v, d = skyline(u)-.12, 236.
        x, z = lens.at(u, .5-v/lens.rise, d)
        h, angle = (1.3, 1.45, 1.25, 1.35, 1.28)[k]/lens.scale(d, z), (.3, 1.2, .75, .1, .95)[k]
        b, hub, r, white = city_parts(), .64*h, .36*h, 'f4f1ea'
        b.tube((0, 0, 0), (0, 0, hub), .021*h, white, .012*h, 7)
        b.block(0, .01*h, hub, .034*h, .07*h, .034*h, white)
        b.block(0, -.03*h, hub+.035*h, .03*h, .03*h, .03*h, bd._spark('ff4a30', 14.))
        for j in range(3):
            c, s = (f(angle+j*2*pi/3) for f in (cos, sin))
            edge = lambda t, w: (r*t*c-w*h*s, -.04*h, hub+r*t*s+w*h*c)
            b.face([edge(.02, -.01), edge(.2, -.021), edge(1., -.006), edge(1., .004), edge(.2, .014), edge(.02, .01)], white)
        bd.put(b, 'turbine', x, d, z, haze=.16, sky=.1, paint=True)


group('10  •  Lighthouse and farms')
station()
grazing((7., 8.3, 9.75, 11.4, 12.8), ((6.72, 6.82, 6.74, 6.78, 6.9), (7.2, 7.28, 7.2, 7.24, 7.25), (7.62, 7.72, 7.72, 7.74, 7.66)),
        (('grass', 'young grass', None, 'hay'), ('hay', 'grass', 'young grass', 'grass')), 31)
grazing((15.4, 16.9, 18.4, 20.), ((6.85, 6.95, 6.9, 6.9), (7.5, 7.55, 7.5, 7.5)), (('young grass', 'hay', 'grass'),), 33)
b = city_parts()
farm(b, seen(13.4, 7.25), .1, Random(6))
bd.veil(b, thin(130.)).draw('Farm', 0, 0, 0)
group('10  •  Harbour village')
grazing((4.7, 6., 7.4, 9., 10.6, 12.), ((7.95, 8.1, 8.05, 8.05, 8.05, 8.05), (8.3, 8.45, 8.45, 8.42, 8.45, 8.4)), (('grass', 'hay', 'young grass', 'grass', 'hay'),), 32, 3, 1.3)
village()
crofts()
ruin()
group('10  •  Stack and arch')
seastack(-19.4, 147., 1.45, 4.4, 5, .05)
seastack(-22.5, 150., 1., 2.8, 9, -.06, 13)
seaarch(-18.9, 193., 3.6, 2.7, 1.8, 1.25, 1.55, -.25, 7)
for x, d, r in ((-20.8, 146.2, .8), (-18., 145.9, .7), (-17.4, 147.4, .5), (-21.4, 148.4, .6), (-23.6, 149.4, .5), (-19.6, 145.2, .55)):
    skerry(x, d, r, r*pick(.7, 1.3))
basalt.flush('Worn stone')
collar(-19.4, 146.6, 2.3, 1.6, 1)
collar(-22.6, 149.8, 1.4, 1., 5, .34)
collar(-18.9, 193., 2.1, 1.1, 2, .34)
for k in range(3):
    breaker(lambda t: (3.3-5.9*t, 136.7+.8*(1-t)**2-.22*k+.09*sin(21*t+k)), 40, .26, .13, .25)
group('10  •  Ships')
ferry_at = afloat(-14.9, 6.4)
ship_at, boat_at, sail_at = afloat(6.95, 3.0, .135), afloat(-6.62, 5.68, .127), afloat(-2.2, 4.36, .13)
service_ship(ship_at, pi-.2, thin(ship_at[1]))
trawler(boat_at, .12, .7*thin(boat_at[1]))
sloop(sail_at, .1, .5*thin(sail_at[1]))
ferry(ferry_at, .14, thin(ferry_at[1]))
moving(ship_at, pi-.2, 38., 10.6, 14.)
moving(boat_at, .12, 25., 7.6, 26., .16)
moving(sail_at, .1, 11., 3.6, 14., .07)
moving(ferry_at, .14, 50., 11., 40., .16)
surf.flush('Breaking surf')
group('10  •  Far coast')
far_coast()
far_islands()
turbines()
cloud('Cloud on the island', -9.5, 9.24, 3.9, .75, 262., 3)
