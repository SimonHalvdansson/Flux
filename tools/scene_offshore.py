"""Offshore wind. The orthographic elevation uses receding rows of scaled turbines."""
from random import Random
from hillside import color, key, moments, solar_position

wide = 'wide' in args
group('09  •  North Sea')
surface('Enamel', 'fafafa', .25, .2)
surface('Rotor enamel', 'afc3da', .38, .14)
surface('Beacon red', 'ff4422', glow=3.1)
surface('Safety yellow', 'ffbd09', .37, .12)
surface('Rustline', 'a85c16', .54, .13, ('684436', (13, 9, 20), .008))
surface('Rescue orange', 'fd6d12', .34, .13)
surface('Rubber', '1c2839')
surface('Spindrift', 'f8ffff', .38, .1, ('7ca8b7', (12, 9, 1), .033), glow=.1)
window = surface('Wheelhouse glass', '16354f', .27, .21)
glass = window.node_tree.nodes.get('Principled BSDF')
glass.inputs['Specular IOR Level'].default_value = .19
glass.inputs['Emission Color'].default_value = color('ffb060')
strength = dict(day=.002, evening=.018, dawn=.06, dusk=.62, night=1.36)
for frame,phase in moments:
    key(glass.inputs['Emission Strength'],'default_value',strength[phase],frame)

# Render marine haze into both the water and far towers. A distance fade
# leaves the near surfaces fully textured and keeps the horizon soft even
# when the view rotates to the second camera.
def sea_haze(mat, start, horizon, amount):
    graph = mat.node_tree
    depth = graph.nodes.new('ShaderNodeVectorMath')
    depth.operation = 'DOT_PRODUCT'
    depth.inputs[1].default_value = xyz(0,1,0)
    graph.links.new(graph.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
    fade = graph.nodes.new('ShaderNodeMapRange')
    fade.interpolation_type = 'LINEAR'
    fade.inputs['From Min'].default_value = start
    fade.inputs['From Max'].default_value = horizon
    fade.inputs['To Max'].default_value = amount ** (1/3)
    graph.links.new(depth.outputs['Value'], fade.inputs['Value'])
    veil = graph.nodes.new('ShaderNodeEmission')
    haze = {'dawn':'efb3ad', 'day':'cedcfb', 'evening':'efc8c0', 'dusk':'ce8492', 'night':'736c98'}
    for frame,phase in moments:
        key(veil.inputs[0], 'default_value', color(haze[phase]), frame)
    mix = graph.nodes.new('ShaderNodeMixShader')
    curve = graph.nodes.new('ShaderNodeMath')
    curve.operation = 'POWER'
    curve.inputs[1].default_value = 3
    graph.links.new(fade.outputs[0], curve.inputs[0])
    graph.links.new(curve.outputs[0], mix.inputs[0])
    graph.links.new(graph.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    graph.links.new(veil.outputs[0],mix.inputs[2])
    graph.links.new(mix.outputs[0], graph.nodes.get('Material Output').inputs['Surface'])

for name in ('Enamel','Rustline','Safety yellow','Beacon red','Aluminium','Blue steel',
             'Rotor enamel','Rescue orange'):
    sea_haze(material(name), 2, 26, .42)
sea = material('Fjord')
sea_haze(sea, -3, 26.5, .7)

# From the water the sky is darker than the overhead fill on the towers.
# Keep the low sun bright enough to catch the crests, with amber glints
# tracking the yellow paint of the landing platforms.
sky = sc.world.node_tree
fill = sky.nodes.new('ShaderNodeMapRange')
sky.links.new(sky.nodes.new('ShaderNodeLightPath').outputs['Is Glossy Ray'],fill.inputs['Value'])
fill.inputs['To Min'].default_value = 1
sky.links.new(fill.outputs[0],sky.nodes.get('Background').inputs['Strength'])
paint = material('Safety yellow').node_tree
sheen = paint.nodes.new('ShaderNodeMath')
sheen.operation = 'MULTIPLY'
paint.links.new(paint.nodes.new('ShaderNodeLightPath').outputs['Is Glossy Ray'],sheen.inputs[0])
paint_bs = paint.nodes.get('Principled BSDF')
paint_bs.inputs['Emission Color'].default_value = color('ff851c')
paint.links.new(sheen.outputs[0],paint_bs.inputs['Emission Strength'])
shade = dict(dawn=.54, day=.52, evening=.43, dusk=.67, night=.86)
amber = dict(dawn=1.12, day=.18, evening=1.58, dusk=.4, night=.11)
for frame,phase in moments:
    key(fill.inputs['To Max'],'default_value',shade[phase],frame)
    key(sheen.inputs[1],'default_value',amber[phase],frame)

# The mesh carries the rolling swells. A gentle, coarse normal texture
# catches the little ripples without turning the reflections into grain.
for node in sea.node_tree.nodes:
    if node.type == 'VECT_MATH' and node.operation == 'MULTIPLY':
        node.inputs[1].default_value = (.79, 3.04, 1)
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .068
    elif node.type == 'TEX_NOISE':
        node.inputs['Detail'].default_value = 3
    elif node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('073149')
        node.color_ramp.elements[1].color = color('225e68')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .098
        node.inputs['Metallic'].default_value = .49

# Cross seas break up the strips of repeated highlights. The swell flattens
# with distance to match the changing scale of towers towards the horizon.
wave_rng = Random(102)
waves = []
for period, amp, drift in [(16,.069,.41),(11,.047,-.73),(8,.031,.21),(6.3,.021,-.47),
                           (4.8,.019,.31),(3.4,.013,-.96),(2.5,.011,-.24),(2,.008,.49),
                           (1.61,.005,-.65),(1.34,.004,.54),(1.17,.003,-.95)]:
    waves.append((2*pi/period * sin(drift), 2*pi/period * cos(drift), amp, wave_rng.uniform(0,2*pi)))

def level(x,d):
    distance = max(0, (26.5-d)/68)
    strength = distance**.78*(1.19+.38*max(0,distance-.8))
    u = x+.26*sin(.37*d)+.22*sin(.67*x-.23*d)
    v = d+.27*cos(.59*x+.1*d)+.21*sin(.38*d)
    return strength*sum(amp*sin(kx*u+kd*v+phase) for kx,kd,amp,phase in waves)

half = 18 if wide else 11.5
nx = round(half*15)
near = -73 if wide else -112
ny = round((26.5-near)*7)
def swell(i, j):
    x = half*(2*i/nx-1)
    d = near + j*(26.5-near)/ny
    return xyz(x,d,level(x,d))
grid_mesh('Open sea',nx,ny,swell,'Fjord')

# A graduated halo visible only in glossy rays. It adds to the reflected
# skylight and disappears at night, leaving the water free of dark streaks.
reflection = far_mesh('Sun on water', [xyz(x,33,z) for x,z in
                      [(-5,0),(5,0),(5,43),(-5,43)]], [(0,1,2,3)], surface('Sea glow','ffffff'))
reflection.visible_camera = False
reflection.visible_glossy = True
graph = material('Sea glow').node_tree
coord = graph.nodes.new('ShaderNodeTexCoord')
split = graph.nodes.new('ShaderNodeSeparateXYZ')
graph.links.new(coord.outputs['Generated'],split.inputs[0])
ramp = graph.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.interpolation = 'EASE'
stops = ramp.color_ramp.elements
graph.links.new(split.outputs['X'],ramp.inputs[0])
stops[0].color = stops[1].color = (0,0,0,1)
gain = dict(evening=11, dawn=7.5, dusk=1.2, day=1.7, night=0)
# Add stops in index order. Animated ramps bind their keys by index.
for position, power, tint in [(.28,.026,'ff8052'),(.463,.128,'ff8646'),(.5,1,'ffaf52'),
                              (.537,.128,'ff8646'),(.72,.026,'ff8052')]:
    stop = stops.new(position)
    for frame,phase in moments:
        hue = 'fff9eb' if phase == 'day' else tint
        key(stop,'color',color(hue,power*gain[phase]),frame)
emission = graph.nodes.new('ShaderNodeEmission')
graph.links.new(ramp.outputs[0],emission.inputs[0])
add = graph.nodes.new('ShaderNodeAddShader')
graph.links.new(emission.outputs[0],add.inputs[0])
graph.links.new(graph.nodes.new('ShaderNodeBsdfTransparent').outputs[0],add.inputs[1])
graph.links.new(add.outputs[0],graph.nodes.get('Material Output').inputs['Surface'])
for frame,phase in moments:
    key(reflection,'location',xyz(solar_position(phase)[0],0,0),frame)

foundations = []

def turbine(index, x, d, z, r):
    # Shaft and blade coordinates match the three-bladed mobile rotor.
    axis = xyz(.588, .809, 0)
    lateral = xyz(.809, -.588, 0)
    k = r/4.66
    hub = xyz(x,d,z)
    center = hub + axis*(.72*k)
    base = center - up*z
    n = 32 if r > 2 else 12
    def sleeve(h, end, radius, mat, top=None):
        rod(base+up*(h*k),base+up*(end*k),radius*k,mat,
            None if top is None else top*k,n)
    sleeve(-.22,.075,.286,'Rustline')
    sleeve(.075,1.03,.285,'Safety yellow')
    rod(base+up*(.99*k),center,.27*k,'Enamel',.153*k,n)
    sleeve(.92,1,.493,'Safety yellow')
    if r > 1:
        foundations.append((base,center,k,d))
        sleeve(.78,.94,.289,'Safety yellow',.456)
        sleeve(.075,.14,.289,'Rustline',.285)
        lamp('Platform light',base+xyz(-.37,-.28,1.24)*k,2*k*k,.12)
        lamp('Tower wash',base+xyz(.26,-.42,1.08)*k,7*k*k,.14,'ffbd75',base+up*3.8*k)
    angle = atan2(lateral.y,lateral.x)
    box(center+axis*.08*k,(.57*k,1.22*k,.46*k),'Enamel',.105*k,angle)
    box(center+(axis*.11+up*.209)*k,(.5*k,1.04*k,.064*k),'Aluminium',.019*k,angle)
    rod(hub,hub+axis*.4*k,.19*k,'Blue steel',n=n)
    ball(hub,(.224*k,.244*k,.222*k),'Enamel')
    p = center+axis*.39*k+up*.24*k
    rod(p,p+up*.08*k,.033*k,'Slate',n=8)
    ball(p+up*.096*k,(.052*k,.052*k,.061*k),'Beacon red')
    if r > 2:
        lamp('Mast marker',p+up*.15*k,1.2*k,.06,'ff6137')
        for i in range(7):
            box(center+(axis*(.23+i*.04)+lateral*.284)*k,
                (.012*k,.018*k,.17*k),'Slate',.002*k,angle)
    rotor_blades(index,hub,r,axis,lateral)

asset_dir = Path(__file__).resolve().parents[1]/'app/src/main/assets/hillside/offshore'
table = (asset_dir/'wide' if wide else asset_dir)/'turbines.csv'
for index,row in enumerate(table.read_text().splitlines()):
    turbine(index,*map(float,row.split(',')))

def service_deck(base, center, k):
    # The landing ladder is recessed behind two fender piles.
    def landing(h,u,t):
        return base + xyz(.53*t+.848*u,-.848*t+.53*u,h)*k
    if k > .43:
        for s in (-1,1):
            rod(landing(-.08,s*.165,.453),landing(.92,s*.165,.453),
                .029*k,'Safety yellow',n=8)
            rod(landing(.12,s*.165,.456),landing(.76,s*.165,.456),
                .032*k,'Rubber',n=8)
            for h in (.18,.75):
                rod(landing(h,s*.165,.17),landing(h,s*.165,.45),
                    .023*k,'Safety yellow',n=6)
            rod(landing(.08,s*.082,.35),landing(.94,s*.082,.35),
                .015*k,'Aluminium',n=6)
        for j in range(8):
            h = .16+j*.097
            rod(landing(h,-.08,.35),landing(h,.08,.35),.011*k,'Aluminium',n=6)
    # Raised service deck and two courses of guardrails.
    for j in range(14):
        a = 2*pi*j/14
        v = base + xyz(.46*cos(a),.46*sin(a),1)*k
        w = base + xyz(.46*cos(a+2*pi/14),.46*sin(a+2*pi/14),1)*k
        rod(v,v+up*(.28*k),.012*k,'Safety yellow',n=6)
        for h in (.14,.28):
            rod(v+up*h*k,w+up*h*k,.011*k,'Safety yellow',n=6)
    for h in (.36,.64,.91):
        p = base.lerp(center,h)
        rod(p,p+up*.018*k,(.296-.143*h)*k,'Aluminium',n=24)

# The mobile camera moves only nearby objects. Distant rails and ladders
# stay baked into the static plate, with their towers retained for depth.
for nearby in (False, True):
    group('09  •  Landing hardware' if nearby else '10  •  Distant fittings')
    for base, center, k, d in foundations:
        if (d < 0) == nearby:
            service_deck(base,center,k)

# Crew transfer launch, heading across the frame. Sliding the hull toward
# the gallery edge in landscape keeps the bow and its wake inside the crop.
group('09  •  Service boat')
boat_d = -18.2 if wide else -32
boat_x = -3.32
origin = xyz(boat_x,boat_d,level(boat_x,boat_d))
heading = -.61
forward = xyz(cos(heading),sin(heading),0)
port = xyz(-sin(heading),cos(heading),0)

def launch(x,y,z):
    return origin+forward*x+port*y+up*z

def cabin(x,y,z,w,l,h,m,b=.013):
    box(launch(x,y,z),(w,l,h),m,b,heading-yaw)

def shell(name, bottom, top, material, offset=0):
    # Waterline, deck and bridge all taper towards the push bow.
    rings = []
    for z, stern, prow, width, tip in (bottom,top):
        rings.extend(launch(x,y+offset,z) for x,y in [
            (stern,-width), (prow*.65,-width), (prow,-tip), (prow,tip),
            (prow*.65,width), (stern,width)])
    faces = [(j,(j+1)%6,6+(j+1)%6,j+6) for j in range(6)]
    mesh(name,rings,faces+[(5,4,3,2,1,0),(6,7,8,9,10,11)],material)

for s in (-1,1):
    shell('Twin hull',(-.105,-.72,.56,.06,.022),(.18,-.79,.78,.105,.038),'Rescue orange',s*.196)
    cabin(-.143,s*.288,.145,1.32,.055,.051,'Rubber')
    rod(launch(.51,s*.293,.145),launch(.77,s*.23,.145),.027,'Rubber')
    for x in (-.73,-.58,-.43,-.28):
        rod(launch(x,s*.27,.23),launch(x,s*.27,.323),.007,'Aluminium',n=6)
    rod(launch(-.73,s*.27,.323),launch(-.28,s*.27,.323),.009,'Enamel',n=6)
shell('Deck',(.163,-.8,.79,.31,.239),(.23,-.8,.79,.31,.239),'Rescue orange')
shell('Cabin',(.23,-.324,.538,.24,.184),(.333,-.287,.417,.23,.171),'Enamel')
shell('Bridge',(.333,-.287,.417,.23,.171),(.463,-.32,.476,.247,.186),'Wheelhouse glass')
for x in (-.293,-.094,.108,.27):
    cabin(x,0,.404,.021,.492,.139,'Enamel',.004)
rod(launch(.412,0,.33),launch(.477,0,.468),.012,'Enamel',n=6)
shell('Canopy',(.46,-.364,.52,.275,.202),(.505,-.36,.515,.263,.194),'Enamel')
cabin(-.655,0,.273,.234,.365,.106,'Rescue orange')
cabin(.788,0,.207,.096,.554,.148,'Rubber',.028)
cabin(-.105,0,.55,.235,.212,.098,'Rescue orange')
rod(launch(-.07,0,.57),launch(-.155,0,.994),.022,'Enamel',.01,n=8)
rod(launch(.139,0,.491),launch(.105,0,.741),.013,'Blue steel',.008,n=8)
cabin(-.105,0,.733,.228,.079,.049,'Enamel')
ball(launch(-.158,0,1.009),(.023,)*3,'Light')
lamp('Navigation lamp',launch(-.158,0,1.04),.21,.046)
lamp('Deck light',launch(-.45,-.16,.43),.23,.067)

# Follow the swells to keep the eddies and bow wave at the waterline.
# These fine surface details are baked into the water pass.
group('10  •  Surface currents')
side_axis, depth_axis = xyz(1,0,0), xyz(0,1,0)

def crest(point, lift):
    point.z = level(point.dot(side_axis),point.dot(depth_axis)) + lift
    return point

def foam(name, steps, vertex, mat):
    fleck = grid_mesh(name,steps,1,vertex,mat)
    fleck.visible_shadow = False
    fleck.visible_glossy = False

for base, _, k, _ in foundations:
    for i in range(22):
        a = rand(0,2*pi)
        span = rand(.46,1.61)
        distance = rand(.286,.41) if i < 7 else rand(.406,.79)
        width = rand(.035,.165) * (.91-distance*.68)
        def ripple(j, edge):
            t = a + j*span/14
            r = distance + .018*sin(27*t) + edge*width*sin(j*pi/14)
            p = base + xyz(r*cos(t)*1.16, r*sin(t), 0)*k
            return crest(p,rand(.003,.018)*k)
        foam('Eddy',14,ripple,'Foam' if i%4 else 'Spindrift')

# Each bow sheds a small wave curving out into the divergent wake. Broken
# whitecaps leave a less regular, wider band of churn behind the propellers.
for side in (-1,1):
    def wash(t, spread):
        return launch(.754-t,side*spread+.052*max(0,t-1.44)**2,0)

    for i in range(5):
        width = rand(.049,.13)
        spread = .215 + i*.025
        angle = .19 + i*.017
        phase = rand(0,2*pi)
        def wake(j,edge):
            t = j/19
            fade = max(0,min(1,(9.86-i*.48-t)/5.28))
            rough = sin(t*14 + 1.7*cos(6.3*t+phase))
            offset = spread + angle*t + .028*rough + .045*sin(t*5.3+phase)
            w = offset + edge*width*fade*(1+.43*rough + .28*sin(t*3.6))
            spray = max(0,1-t*1.7)*rand(.014,.089)
            return crest(wash(t,w),.004+spray+fade*rand(-.006,.045))
        foam('Bow wash',188,wake,'Foam' if i%2 else 'Spindrift')

    for i in range(155):
        start = rand(1.27,9.81)
        dist = rand(.13,.75)
        spread = rand(-.015,.251)
        angle = rand(-.03,.172)
        fade = max(.02,1-(start-1.27)/9.66)
        width = rand(.064,.183)*fade
        def streak(j,edge):
            t = start + dist*j/7
            w = spread + angle*t + edge*width*sin(pi*j/7) + .028*sin(t*18+start)
            return crest(wash(t,w),rand(.005,.032)*fade)
        foam('Prop wash',7,streak,'Spindrift' if i%2 else 'Foam')
