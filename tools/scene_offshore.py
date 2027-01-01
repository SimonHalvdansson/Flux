"""Offshore wind. Parallel rows of full-sized turbines run out to sea.

The farm stands on Horns Rev, off the west coast of Jutland, drawn from memory. The camera looks north, so
the sun goes down on the left over the open North Sea. The low coast of Blåvandshuk with its square white
lighthouse lies on the right.
"""
from math import copysign
from random import Random
from hillside import aim_camera, color, key, moments, solar_position
from scene_paths import art

wide = 'wide' in args
# Raise the eye so the launch and the first line of foundations read
# separately, with the taller lead turbine still below the horizon.
setback = 97.6
aim_camera(xyz(0, -setback, 13.65), 7.06)
# Keep the low sun on the waterline as the view tilts down. The disc and
# gradient lie behind the camera plane on the shared, scaled sky rig.
for sky_piece in ('Sky','Afterglow'):
    sc.objects[sky_piece].delta_location = xyz(0,0,4.99)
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
    sea_haze(material(name), 3, 326, .63)
sea = material('Fjord')
sea_haze(sea, -16, 365, .94)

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
shade = dict(dawn=.49, day=.44, evening=.355, dusk=.57, night=.69)
amber = dict(dawn=1.12, day=.18, evening=1.58, dusk=.4, night=.11)
for frame,phase in moments:
    key(fill.inputs['To Max'],'default_value',shade[phase],frame)
    key(sheen.inputs[1],'default_value',amber[phase],frame)

# The mesh carries the rolling swells. A gentle, coarse normal texture
# catches the little ripples without turning the reflections into grain.
for node in sea.node_tree.nodes:
    if node.type == 'VECT_MATH' and node.operation == 'MULTIPLY':
        node.inputs[1].default_value = (1.27, 4.16, 1)
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .071
    elif node.type == 'TEX_NOISE':
        node.inputs['Detail'].default_value = 3
    elif node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('043052')
        node.color_ramp.elements[1].color = color('147d85')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .098
        node.inputs['Metallic'].default_value = .49

# Resolve crossing swells near the vessel, easing out subpixel ripples offshore.
wave_rng = Random(102)
waves = []
for period, amp, drift in [(16,.069,.41),(11,.047,-.73),(8,.031,.21),(6.3,.021,-.47),
                           (4.8,.019,.31),(3.4,.013,-.96),(2.5,.011,-.24),(2,.008,.49),
                           (1.61,.005,-.65),(1.34,.004,.54),(1.17,.003,-.95)]:
    waves.append((2*pi/period * sin(drift), 2*pi/period * cos(drift), amp, wave_rng.uniform(0,2*pi)))

def level(x,d):
    strength = .94/(1+max(0,d+4)*.015)
    u = x+.26*sin(.37*d)+.22*sin(.67*x-.23*d)
    v = d+.27*cos(.59*x+.1*d)+.21*sin(.38*d)
    return strength*sum(amp*sin(kx*u+kd*v+phase) for kx,kd,amp,phase in waves)

# Keep nearly uniform screen-space detail all the way to the last row.
half = 24 if wide else 16
nx, ny = round(half*14), 890
margin = 34
def swell(i, j):
    depth = 8*((381+setback)/8)**(j/ny)
    # Keep the detailed patch on the original rays. Progressively coarser
    # swells to either side carry the sea beyond the normal orbit range.
    u = i-margin
    edge = max(-u, u-nx, 0)/margin
    x = (half*(2*u/nx-1) + copysign(64*edge**2,u-nx/2))*depth/focus
    d = depth-setback
    return xyz(x,d,level(x,d))
grid_mesh('Open sea',nx+2*margin,ny,swell,'Fjord')

# Break only the highest peaks of the two crossing swells. Foam is part
# of the surface pigment, so it follows the water in both mobile views.
def whitecaps():
    nt = sea.node_tree
    def node(kind, *inputs):
        n = nt.nodes.new('ShaderNode'+kind)
        for field,value in zip(n.inputs,inputs):
            if isinstance(value,bpy.types.NodeSocket):
                nt.links.new(value,field)
            else:
                field.default_value = value
        return n
    position = node('NewGeometry').outputs['Position']
    wave = node('SeparateXYZ',position).outputs['Z']
    highest = node('MapRange',wave,.041,.138,0.,.63).outputs[0]
    streak = node('VectorMath',position,(.91,4.7,1.))
    streak.operation = 'MULTIPLY'
    noise = node('TexNoise',streak.outputs[0])
    noise.inputs['Scale'].default_value = 1.8
    noise.inputs['Detail'].default_value = 2.6
    crest = node('Math',highest,noise.outputs[0])
    crest.operation = 'ADD'
    mix = node('MapRange',crest.outputs[0],1.02,1.235,0.,.86).outputs[0]
    water = nt.nodes.get('Principled BSDF')
    pigment = water.inputs['Base Color']
    tint = node('MixRGB',mix,pigment.links[0].from_socket,color('d7f6ef'))
    nt.links.new(tint.outputs[0],pigment)
    rough = node('MapRange',mix,0.,1.,.098,.6)
    nt.links.new(rough.outputs[0],water.inputs['Roughness'])
    metal = node('MapRange',mix,0.,1.,.49,.01)
    nt.links.new(metal.outputs[0],water.inputs['Metallic'])


whitecaps()

# A graduated halo visible only in glossy rays. It adds to the reflected
# skylight and disappears at night, leaving the water free of dark streaks.
reflection = far_mesh('Sun on water', [xyz(x*5,382,z*3) for x,z in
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
    key(reflection,'location',xyz(solar_position(phase)[0]*(382+setback)/focus,0,0),frame)

foundations = []

def turbine(index, x, d, z, r):
    # Shaft and blade coordinates match the three-bladed mobile rotor.
    axis = xyz(.588, .809, 0)
    lateral = xyz(.809, -.588, 0)
    k = r/4.66
    hub = xyz(x,d,z)
    center = hub + axis*(.72*k)
    base = center - up*z
    n = 32 if d < 80 else 12
    def sleeve(h, end, radius, mat, top=None):
        rod(base+up*(h*k),base+up*(end*k),radius*k,mat,
            None if top is None else top*k,n)
    sleeve(-.22,.075,.286,'Rustline')
    sleeve(.075,1.03,.285,'Safety yellow')
    rod(base+up*(.99*k),center,.27*k,'Enamel',.153*k,n)
    sleeve(.92,1,.493,'Safety yellow')
    if d < 100:
        foundations.append((base,center,k,d))
        sleeve(.78,.94,.289,'Safety yellow',.456)
        sleeve(.075,.14,.289,'Rustline',.285)
        lamp('Platform light',base+xyz(-.37,-.28,1.24)*k,2*k*k,.12)
        lamp('Tower wash',base+xyz(.26,-.42,1.08)*k,11*k*k,.14,'ffbd75',base+up*3.8*k)
        if index == 0:
            sleeve(.306,.408,.287,'Rubber')
            sleeve(.762,.791,.288,'Enamel')
            lamp('Lee side',base+xyz(-.28,-.46,.78)*k,2.4,.126,'ffb539')
    angle = atan2(lateral.y,lateral.x)
    box(center+axis*.08*k,(.57*k,1.22*k,.46*k),'Enamel',.105*k,angle)
    box(center+(axis*.11+up*.209)*k,(.5*k,1.04*k,.064*k),'Aluminium',.019*k,angle)
    rod(hub,hub+axis*.4*k,.19*k,'Blue steel',n=n)
    ball(hub,(.224*k,.244*k,.222*k),'Enamel')
    p = center+axis*.39*k+up*.24*k
    rod(p,p+up*.08*k,.033*k,'Slate',n=8)
    ball(p+up*.096*k,(.052*k,.052*k,.061*k),'Beacon red')
    if d < 60:
        lamp('Mast marker',p+up*.15*k,1.2*k,.06,'ff6137')
        for i in range(7):
            box(center+(axis*(.23+i*.04)+lateral*.284)*k,
                (.012*k,.018*k,.17*k),'Slate',.002*k,angle)
    rotor_blades(index,hub,r,axis,lateral)

table = art('offshore')/('wide' if wide else '')/'turbines.csv'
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
    if k > .92:
        # Davit and winch above the landing ladder.
        rod(landing(1.,-.28,.2),landing(1.56,-.28,.2),.028,'Safety yellow')
        rod(landing(1.56,-.28,.2),landing(1.71,-.28,.65),.029,'Safety yellow')
        rod(landing(1.34,-.28,.2),landing(1.64,-.28,.45),.019,'Safety yellow')
        rod(landing(1.71,-.28,.63),landing(1.45,-.28,.63),.008,'Slate',n=6)
        ball(landing(1.45,-.28,.63),(.042,.042,.061),'Rescue orange')
    for h in (.36,.64,.91):
        p = base.lerp(center,h)
        rod(p,p+up*.018*k,(.296-.143*h)*k,'Aluminium',n=24)

# Keep distant fittings grouped separately for the lighter camera.
for nearby in (False, True):
    group('09  •  Landing hardware' if nearby else '10  •  Distant fittings')
    for base, center, k, d in foundations:
        if (d < 0) == nearby:
            service_deck(base,center,k)

# The launch is tied to a mooring buoy in front of the nearest tower.
group('09  •  Service boat')
boat_d,boat_x = -18.5,-2.31
origin = xyz(boat_x,boat_d,level(boat_x,boat_d))
heading = -.39
launch_scale = 1.36
forward = xyz(cos(heading),sin(heading),0)
port = xyz(-sin(heading),cos(heading),0)

def launch(x,y,z):
    return origin+(forward*x+port*y+up*z)*launch_scale

def cabin(x,y,z,w,l,h,m,b=.013):
    box(launch(x,y,z),(w*launch_scale,l*launch_scale,h*launch_scale),m,b,heading-yaw)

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
    shell('Twin hull',(-.105,-.72,.56,.06,.022),(.18,-.79,.78,.105,.038),'Blue steel',s*.196)
    cabin(-.143,s*.288,.145,1.32,.055,.051,'Rubber')
    cabin(-.139,s*.301,.096,1.296,.017,.023,'Enamel',.002)
    for x in (-.681,-.258,.225,.481):
        rod(launch(x,s*.32,.204),launch(x+.026,s*.327,.074),.035,'Rubber',n=10)
    rod(launch(.51,s*.293,.145),launch(.77,s*.23,.145),.027,'Rubber')
    for x in (-.73,-.58,-.43,-.28):
        rod(launch(x,s*.27,.23),launch(x,s*.27,.323),.007,'Aluminium',n=6)
    rod(launch(-.73,s*.27,.323),launch(-.28,s*.27,.323),.009,'Enamel',n=6)
shell('Deck',(.16,-.8,.79,.31,.239),(.23,-.8,.79,.31,.239),'Rescue orange')
shell('Cabin',(.23,-.324,.538,.24,.184),(.333,-.287,.417,.23,.171),'Rescue orange')
shell('Bridge',(.333,-.287,.417,.23,.171),(.463,-.32,.476,.247,.186),'Wheelhouse glass')
for x in (-.293,-.094,.108,.27):
    cabin(x,0,.404,.021,.492,.139,'Enamel',.004)
rod(launch(.412,0,.33),launch(.477,0,.468),.012,'Enamel',n=6)
shell('Canopy',(.46,-.364,.52,.275,.202),(.505,-.36,.515,.263,.194),'Enamel')
cabin(-.655,0,.273,.234,.365,.106,'Rescue orange')
# Knuckle crane, storage bins and the liferaft canister aft.
cabin(-.64,0,.335,.231,.362,.022,'Enamel',.004)
rod(launch(-.477,.133,.23),launch(-.477,.133,.515),.053,'Safety yellow')
rod(launch(-.477,.133,.515),launch(-.745,.134,.611),.039,'Safety yellow')
rod(launch(-.745,.134,.611),launch(-.576,.133,.435),.026,'Blue steel')
rod(launch(-.57,-.186,.32),launch(-.37,-.186,.32),.073,'Enamel')
for x in (-.52,-.416):
    rod(launch(x,-.186,.32),launch(x+.018,-.186,.32),.075,'Slate')
cabin(.788,0,.207,.096,.554,.148,'Rubber',.028)
cabin(-.105,0,.55,.235,.212,.098,'Rescue orange')
rod(launch(-.07,0,.57),launch(-.155,0,.994),.022,'Enamel',.01,n=8)
rod(launch(.139,0,.491),launch(.105,0,.741),.013,'Blue steel',.008,n=8)
cabin(-.105,0,.733,.228,.079,.049,'Enamel')
cabin(.225,0,.554,.097,.527,.077,'Rescue orange')
for y in (-.222,.222):
    cabin(.223,y,.594,.09,.089,.051,'Light')
rod(launch(.19,.03,.613),launch(.27,.03,.613),.068,'Enamel')
ball(launch(-.158,0,1.009),(.023,)*3,'Light')
lamp('Navigation lamp',launch(-.158,0,1.04),.21,.046)
lamp('Deck light',launch(-.45,-.16,.43),.68,.095)
lamp('Bow light',launch(.54,-.15,.42),.8,.078,'ffdeaf')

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

# A slack bridle tied off at the bow. Keep the buoy, line and hull in
# the static pass so the water carries their contact shadows at all hours.
buoy = crest(launch(1.37,.08,0),.022)
ball(buoy,(.145,.145,.119),'Safety yellow')
rod(buoy+up*.069,buoy+up*.288,.046,'Rescue orange',.034,n=8)
rod(buoy+up*.198,buoy+up*.238,.041,'Enamel',n=8)
ball(buoy+up*.3,(.032,.032,.041),'Light')
for s in (-1,1):
    # Small broken arcs where the current divides around each bow.
    for n in range(6):
        reach = rand(.52,1.02)
        def lap(j, edge):
            t = j/16
            point = launch(.77-reach*t,s*(.224+.015*n+.19*t+edge*.024*sin(pi*t)),0)
            return crest(point,.009+.011*sin(18*t+n))
        foam('Bow ripple',16,lap,'Spindrift' if n%3 else 'Foam')
    cleat = launch(.721,s*.21,.253)
    rod(cleat-up*.036,cleat+up*.021,.017,'Blue steel',n=6)
    p = cleat
    for i in range(1,9):
        t = i/8
        q = cleat.lerp(buoy+up*.123,t)-up*(.334*t*(1-t))
        rod(p,q,.009,'Rubber',n=5)
        p = q


# --- Beyond the last row ------------------------------------------------------------------
#
# The model's sea ends 381 m out, at its own horizon, and the app hangs the painted sky just behind it.
# Everything below is painted and rises from that line. `u` is the place in the frame (metres right of
# the middle), h the height above the horizon. The turbines that turn stay in turbines.csv.

import bmesh
import numpy as np
import backdrop as bd
from city_kit import city_parts
from civic import lathe, rings
from hillside import C, S

group('11  •  Horns Rev')
bd.air(dawn='b98a9d',day='8fabca',evening='ab8a9c',dusk='7b5a86',night='2c3671')
lens = bd.Lens()
skyline = (.5-lens.see(0,381,0)[1])*lens.rise
crew = Random(2002)
cabin_window, deck_light, red_light = bd._spark('ffbe72',3.8), bd._spark('ffe2b4',8.), bd._spark('ff4a30',12.)


def above(u, h, d):
    """The point at depth d that shows h above the horizon."""
    x, z = lens.at(u,.5-(skyline+h)/lens.rise,d)
    return x, d, z


def set_down(parts, name, spot, size, haze, low=.15, **options):
    """Stand a drawing at a point. One of its metres becomes `size` metres of the frame."""
    x, d, z = spot
    return bd.put(parts,name,x,d,z,haze=haze,sky=low,paint=True,scale=size/lens.scale(d,z),**options)


def offing(parts, name, u, d, size, haze, low=.2, **options):
    """Stand a drawing on the horizon."""
    return set_down(parts,name,above(u,0.,d),size,haze,low,**options)


def truss(b, a, c, foot, tip, bays, r, mat, sides=4):
    """A braced mast or boom from a to c."""
    run = np.subtract(c,a)
    side = np.cross(run/np.linalg.norm(run),(0.,1.,0.))
    def at(i, f):
        t, w = (i+.5)*2*pi/sides, (foot+(tip-foot)*f)/2/cos(pi/sides)
        return tuple(float(p+q*f+w*(cos(t)*s+sin(t)*v)) for p,q,s,v in zip(a,run,side,(0.,1.,0.)))
    for i in range(sides):
        b.tube(at(i,0),at(i,1),r,mat,n=4)
        for k in range(bays):
            b.tube(at(i+k%2,k/bays),at(i+1-k%2,(k+1)/bays),.6*r,mat,n=3)


def wing(b, x, y, z, angle, length):
    """A rotor blade seen face on, with its root at the point and two red bands near the tip."""
    c, s = cos(angle), sin(angle)
    outline = ((0,-.02,.02),(.07,-.024,.022),(.2,-.052,.023),(.45,-.036,.018),(.62,-.027,.014),(.72,-.021,.012),
               (.82,-.016,.01),(.92,-.01,.008),(1,-.004,.004))
    for (t,p,q),(u,v,w),mat in zip(outline,outline[1:],('c3cfdb',)*4+('d23f2c','c3cfdb','d23f2c','c3cfdb')):
        ring = [(x+length*(a*c-e*s),y,z+length*(a*s+e*c)) for a,e in ((t,p),(u,v),(u,w),(t,q))]
        b.face(ring,mat)
        b.face([(i,j+.012*length,k) for i,j,k in reversed(ring)],mat)


def cabins(b, x, y, z, w, l, floors, mat='ece9e2', lit=.72):
    """A block of cabins with a row of windows on every floor."""
    b.block(x,y,z+2*floors,w,l,4*floors,mat)
    n = round(w/4.4)
    for k in range(floors):
        for i in range(n):
            b.block(x+((i+.5)/n-.5)*w*.93,y-l/2-.1,z+4*k+2.3,2.2,.4,1.8,
                    cabin_window if crew.random() < lit else '4d5866')


def helideck(b, x, y, z, r):
    lathe(b,x,y,[(z-1.8,.84*r),(z,r)],'c3c8c8',8,pi/8)
    lathe(b,x,y,[(z,.93*r),(z+.4,.93*r)],'5b8f72',8,pi/8)
    for k in range(8):
        a = (k+.5)*pi/4
        b.block(x+r*cos(a),y+r*sin(a),z+.6,1.1,1.1,1.1,deck_light)


# --- Work at sea, drawn in real metres ---

def installer():
    """A jack-up ship that has lifted itself out of the water, setting the last blade of a new turbine."""
    b = city_parts()
    blue, white, grey, orange = '24507f', 'ece9e2', '6f7c8a', 'd4512a'
    plan = [(-80,0),(-71,-15),(-57,-23),(74,-23),(74,23),(-57,23),(-71,15)]
    for low, high, k, mat in ((8.5,12.5,.97,'9c3a2c'),(12.5,20.5,1.,blue),(20.5,22.5,1.,white)):
        rings(b,[[(x*q,y*q,z) for x,y in plan] for z,q in ((low,k),(high,1.))],mat)
    for x in (-42,46):
        for y in (-16,16):
            truss(b,(x,y,-7),(x,y,122),9.5,9.5,11,1.25,grey)
            b.block(x,y,27,15,13,9.5,white)
            b.block(x,y,123,2.6,2.6,2.6,red_light)
    # Quarters, bridge and helicopter deck over the bow.
    cabins(b,-63,0,22,21,38,5)
    b.block(-63,0,44.5,25,43,5.,'33475c')
    b.block(-63,0,47.6,26,44,1.4,white)
    b.vertical(-60,0,48,67,1.3,grey,.8,n=4)
    b.block(-60,0,58,7,1.4,1.4,grey)
    helideck(b,-84,0,49,13)
    for s in (-1,1):
        b.tube((-88,s*7,47.5),(-73,s*7,34),1.,'c3c8c8',n=4)
    # Towers standing ready on the deck, blades in their racks.
    for x in (-24,-12,0):
        b.block(x,9,24.5,9,9,4,'e8ab24')
        b.vertical(x,9,26,91,3.3,'f1f1ee',2.3,n=8)
    for x in (-18,22):
        for s in (-1,1):
            b.vertical(x+s*2,-20,22,41,.8,'e8ab24',n=4)
    for z in (27.5,33.5,39.5):
        wing(b,-32,-21,z,0.,66)
    b.block(22,6,28,17,9,10,'f1f1ee')
    # The big crane turns around the after leg.
    b.block(46,-16,35,25,21,8,orange)
    b.block(40,-16,42,16,18,8,orange)
    for s in (-1,1):
        b.tube((52,-16+7*s,39),(33,-16+3*s,88),1.2,orange,n=4)
        b.tube((32,-16+7*s,39),(33,-16+3*s,88),1.,orange,n=4)
        b.tube((33,-16+3*s,88),(112,-16+2*s,170),.5,grey,n=3)
    truss(b,(57,-16,41),(112,-16,170),10.,4.5,10,1.3,orange)
    b.block(113,-16,172,6,6,5,orange)
    b.block(113,-16,176.5,2.6,2.6,2.6,red_light)
    # The last blade hangs level in its yoke, a few metres from the hub.
    hub, reach = (139,-18,87), 58
    b.tube((114,-16,170),(114,-18,113),.6,grey,n=3)
    b.block(114,-18,111,5,4,6,'e8ab24')
    for s in (-1,1):
        b.tube((114,-18,110),(114+9*s,-18,93),.5,grey,n=3)
    b.block(114,-18,92,22,4,3.4,'e8ab24')
    wing(b,hub[0]-5.5,-18,hub[2],pi,reach)
    b.vertical(139,-8,-7,16,4.6,'e8ab24',n=8)
    lathe(b,139,-8,[(15.4,6.6),(17,6.6)],'e8ab24',8)
    b.vertical(139,-8,16,85,3.7,'f1f1ee',2.4,n=8)
    b.block(139,-6,87.5,9,20,8.6,'f1f1ee')
    lathe(b,139,-17.4,[(82.6,1.4),(84.6,3.8),(87,4.4),(89.4,3.8),(91.4,1.4)],'f1f1ee',8)
    for a in (pi/3,-pi/3):
        wing(b,hub[0]+3*cos(a),-18.4,hub[2]+3*sin(a),a,reach)
    b.block(139,-4,93.4,2.4,2.4,2.4,red_light)
    for k in range(9):
        b.block(-52+15*k,-23.4,23.4,1.7,1.,1.7,deck_light)
    for x,y,z in ((57,-24,47),(33,-20,89),(-60,0,68),(14,-22,36),(134,-14,18.6)):
        b.block(x,y,z,2.1,2.1,2.1,deck_light)
    return b


def converter():
    """The platform that gathers the cables of the farm, and a bridge to the one where the crew lives."""
    b = city_parts()
    yellow, wall, trim, dark = 'e8ab24', 'd3d9d9', '8c98a2', '465260'
    def jacket(x0, half, deep, top, r):
        for y in (-deep,deep):
            legs = [x0+t*half for t in ((-1,0,1) if half > 20 else (-1,1))]
            for x in legs:
                b.tube((x+.12*(x-x0),1.12*y,-7),(x,y,top),r,yellow,n=6)
            for p,q in zip(legs,legs[1:]):
                b.tube((p+.1*(p-x0),1.1*y,-3),(q,y,top-2),.55*r,yellow,n=4)
                b.tube((q+.1*(q-x0),1.1*y,-3),(p,y,top-2),.55*r,yellow,n=4)
    jacket(0,33,15,25,2.)
    b.block(0,0,26.4,84,43,3.4,yellow)
    for x in range(-36,37,12):
        for s in (-1,1):
            b.tube((x,-20,28),(x+6*s,-20,35),.7,yellow,n=3)
    b.block(0,2,31.5,74,34,7,dark)
    # Two halls of different height with a stair tower between them.
    for x,w,z in ((-19,40,65),(24,34,56)):
        b.block(x,0,(35+z)/2,w,41,z-35,wall)
        for h in (35.6,45.5,z):
            b.block(x,-.2,h,w+1.6,42,1.3,trim)
        for i in range(3):
            b.block(x+(i-1)*w*.3,-20.8,40.4,w*.2,.5,5.4,dark)
    b.block(-19,-20.8,55,30,.5,9,'b9c3c9')
    b.block(3.6,-3,49,7,38,33,trim)
    for i in range(4):
        b.block(12+7.6*i,4,58.6,5.6,24,4.4,trim)
    helideck(b,-37,-6,74,14)
    for s in (-1,1):
        b.tube((-44,-6+8*s,72.4),(-33,-6+8*s,65),1.,'c3c8c8',n=4)
        b.tube((-30,-6+8*s,72.4),(-30,-6+8*s,65),1.,'c3c8c8',n=4)
    truss(b,(-8,6,65),(-8,6,104),6,2.4,5,.8,'c94a34')
    b.block(-8,6,105,2.8,2.8,2.8,red_light)
    b.vertical(-1,8,65,83,.8,'c3c8c8',n=4)
    lathe(b,-1,8,[(83,1.6),(85,3.2),(87.6,3.2),(89.4,1.4)],'f1f1ee',8)
    b.vertical(33,-10,56,72,2.3,yellow,n=6)
    b.block(33,-10,73.4,7,7,5.4,yellow)
    for s in (-1,1):
        b.tube((33,-10+2.4*s,74),(66,-10,92),.95,yellow,.6,n=4)
    b.tube((28,-10,80),(66,-10,92),.45,dark,n=3)
    b.tube((66,-10,92),(66,-10,74),.45,dark,n=3)
    for x in (-34,-27):
        b.block(x,-22.4,38.6,5.4,3,3.4,'d4512a')
    # Crew quarters
    jacket(-84,11,9,24,1.6)
    b.block(-84,0,25,32,25,2.6,yellow)
    cabins(b,-84,0,26,28,21,5,'c8c9c6')
    b.block(-84,0,47,30,23,2.2,'c94a34')
    b.block(-79,3,51,9,9,6,trim)
    b.vertical(-92,4,48,66,.7,'c3c8c8',n=4)
    b.block(-92,4,67,2.2,2.2,2.2,red_light)
    for y in (-2,2):
        for z in (29,35):
            b.tube((-68,y,z),(-41,y,z),.8,'e8ab24',n=4)
        for i in range(4):
            b.tube((-68+6.75*i,y,29 if i%2 else 35),(-61.25+6.75*i,y,35 if i%2 else 29),.6,'e8ab24',n=3)
    for x,z in [(-38+12.6*i,29.4) for i in range(7)]+[(-97+13*i,28) for i in range(3)]+[(6.4,z) for z in (38,48,58)]+[
            (-54,37),(33,78),(-36,47),(-3,47),(10,47),(38,47)]:
        b.block(x,-22.4,z,1.9,1.4,1.9,deck_light)
    return b


def container_ship():
    """A big container ship, its bow to the left and its bridge well forward."""
    b = city_parts()
    plan = [(-183,0),(-170,-14),(-142,-24),(168,-24),(181,-17),(181,17),(168,24),(-142,24),(-170,14)]
    for low, high, k, mat in ((-8,4.5,.97,'8c3527'),(4.5,19,.985,'214463'),(19,21,1.,'d9d6cd')):
        rings(b,[[(x*q,y*q,z) for x,y in plan] for z,q in ((low,k),(high,1.))],mat)
    rings(b,[[(x*q,y*q,z) for x,y in ((-187,0),(-170,-14),(-146,-23),(-146,23),(-170,14))]
             for z,q in ((21,1.),(27,1.02))],'214463')
    crates = ('a8452e','2f5f86','c08f2f','4f7a5b','c9c4b6','8f3440','34506b','b86f3c')
    for i in range(22):
        x = -138+14.2*i
        if -72 < x < -46 or 84 < x < 106:
            continue
        z, tiers = 21., min(crew.randint(6,8),4+round((x+145)/9))
        while tiers > 0:
            n = min(tiers,crew.randint(1,3))
            b.block(x,0,z+1.45*n,12.9,47,2.9*n-.25,crew.choice(crates))
            z, tiers = z+2.9*n, tiers-n
    cabins(b,-59,0,21,14,40,8)
    b.block(-59,0,55,13,52,4,'33475c')
    b.block(-59,0,57.6,14,53,1.4,'ece9e2')
    b.vertical(-59,0,58,72,.9,'ece9e2',.5,n=4)
    b.block(94,0,35,17,40,28,'ece9e2')
    b.block(95,0,54,10,14,12,'214463')
    b.block(95,0,56,10.4,14.4,3,'a8452e')
    b.block(-168,0,28,2,2,12,'ece9e2')
    for x,z in ((-59,73),(-168,35),(177,24),(-59,60),(94,50),(-110,24),(-20,24),(60,24),(140,24)):
        b.block(x,-24.4 if z == 24 else 0,z,2.6,2.,2.6,deck_light)
    return b


def ferry():
    """A white ferry on its way out, its bow to the left."""
    b = city_parts()
    plan = [(-84,0),(-76,-8),(-58,-14),(80,-14),(84,-11),(84,11),(80,14),(-58,14),(-76,8)]
    for low, high, k, mat in ((-6,2.4,.95,'8c3527'),(2.4,11.5,.97,'24507f'),(11.5,16,1.,'f1f1ee')):
        rings(b,[[(x*q,y*q,z) for x,y in plan] for z,q in ((low,k),(high,1.))],mat)
    for x,w,z,n in ((4,142,16,2),(6,130,24,1),(-34,46,28,1)):
        cabins(b,x,0,z,w,27-.2*z,n,'f1f1ee',.86)
        b.block(x,0,z+4*n,w+2,28-.2*z,.8,'c3c8c8')
    b.block(-52,0,34,13,30,3.4,'33475c')
    b.block(48,0,36,13,11,16,'24507f')
    b.block(48,0,40,13.4,11.4,3.4,'f1f1ee')
    b.vertical(-44,0,34,49,.6,'f1f1ee',n=4)
    for i in range(3):
        b.block(8+13*i,-12,30.4,9,2.6,2.8,'d4512a')
    for x,z in ((-44,50),(-78,18),(82,18),(48,45)):
        b.block(x,0,z,1.8,1.8,1.8,deck_light)
    return b


offing(installer(),'Installationsskib',1.36,384.6,.0155,.14,flood=.55)
offing(converter(),'Transformerplatform',-5.45,384.6,.015,.14,flood=.6)
offing(container_ship(),'Containerskib',-1.72,388.4,.0062,.34,low=.3)
offing(ferry(),'Færge',4.98,386.6,.0092,.26,low=.25)
offing(bd.ship(150,'cargo',hull='34506b'),'Coaster',-13.9,388.4,.0066,.42,low=.3)


# --- The farms farther out, in metres of the frame ---

def small_turbine(b, u, hub, r, spin):
    """It stands still, turned into the same wind as the others."""
    b.vertical(u,0,-.2,hub,.06*r,'cdd7e0',.036*r,n=5)
    b.block(u-.02*r,0,hub,.25*r,.1*r,.105*r,'aebccb')
    for k in range(3):
        c, s = cos(spin+2*pi*k/3), sin(spin+2*pi*k/3)
        ring = [(u-.09*r+.82*r*(t*c-w*s),-.09*r,hub+r*(t*s+w*c)) for t,w in (
            (0,-.022),(.2,-.052),(1,-.007),(1,.007),(.2,.026),(0,.022))]
        b.face(ring,'cdd7e0')
        b.face([(x,y+.012*r,z) for x,y,z in reversed(ring)],'cdd7e0')
    b.block(u+.05*r,-.02,hub+.075*r+.012,*([.024+.02*r]*3),red_light)


# Rows of a second and a third farm run towards one point on the horizon. The feet of the far ones
# have sunk behind it.
keep_clear = ((-99.,-29.),(-9.,-7.05),(-6.95,-4.75),(-.2,3.95),(5.75,99.))
for j,(k,sunk) in enumerate(((.141,.05),(.118,.08),(.099,.115),(.083,.15),(.07,.18))):
    b = city_parts()
    for i in range(-13,4):
        u = 2.1+25.*i*k
        if not any(p < u < q for p,q in keep_clear):
            small_turbine(b,u,5.03*k-sunk,3.65*k,crew.uniform(0,2*pi/3))
    offing(b,'Vindmøllepark %d'%j,0.,389.2+j,1.,.34+.08*j,low=.15+.05*j)


# --- The coast ---

def trim(name, left):
    """Drop the part of a range that lies under water, left of u."""
    ob, form = sc.objects['Valley • '+name], bmesh.new()
    form.from_mesh(ob.data)
    gone = [v for v in form.verts if lens.see(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z)[0] < left]
    bmesh.ops.delete(form,geom=gone,context='VERTS')
    form.to_mesh(ob.data)
    form.free()


def coast(name, profile, d, haze, seed, *, grass, sand, beach=.06, bare=.5, **options):
    """Low land. Pale sand along the water and in the blowouts, marram grass and heath on the rest."""
    found = bd.mountains(name,profile,d,.5-skyline/lens.rise,haze=haze,seed=seed,
                         **dict(dict(rugged=.36,spread=1.5,sky=.2,mist=.06,detail=1.,treeline=1.),**options))
    X, D, Z = np.moveaxis(found.points,-1,0)
    U, top = lens.see(X,D,Z)
    shown = (.5-top)*lens.rise-skyline
    patch = bd._fractal(U*1.7,shown*5.,seed+3,4)+.6*bd._fractal(U*6.3,shown*16.,seed+4,3)
    green = np.clip((shown-beach)/.05,0,1)*np.clip((patch+bare)/.16,0,1)
    blend = np.clip(.5+.9*bd._fractal(U*.9,shown*9.,seed+6,3),0,1)[...,None]
    turf = np.array(color(grass[0])[:3])*(1-blend)+np.array(color(grass[1])[:3])*blend
    tone = np.array(color(sand)[:3])*(1-green[...,None])+turf*green[...,None]
    rgba = np.concatenate((tone,np.ones(tone.shape[:2]+(1,))),-1).astype(np.float32)
    sc.objects['Valley • '+name].data.attributes['Tint'].data.foreach_set('color',rgba.ravel())
    trim(name,profile[1][0]+.3)
    return found


def foothold(row, u, h):
    """The lowest place on the front of a range that shows h above the horizon."""
    k = int(np.argmin(np.abs(row.us-u)))
    shown = [(.5-lens.see(*p)[1])*lens.rise-skyline for p in row.points[k]]
    j = max((j for j,v in enumerate(shown) if v >= h),default=int(np.argmax(shown)))
    return tuple(float(v) for v in row.points[k,j])


group('12  •  Blåvandshuk')
coast('Holmsland Klit',[(-31,-1.2),(1.,-1.2),(2.8,-.2),(4.2,.07),(5.4,.13),(7,.2),(9,.28),(11,.24),(13,.33),(16,.28),(20,.36),
    (25,.28),(31,.36)],398.6,.6,5,grass=('6f7f6d','8a8f6c'),sand='d8c7a4',beach=.03,spread=1.,sky=.3)
bd.hills('Plantage',[(-31,-1.6),(6.2,-1.6),(7.7,0),(8.7,.4),(9.8,.6),(11,.5),(12.2,.68),(13.8,.58),(15.6,.74),(17.2,.62),(19,.7),
    (22,.6),(26,.72),(31,.62)],396.6,.5-skyline/lens.rise,haze=.4,woods=('34422f','56603a'),canopy=.07,spread=1.5,seed=8,detail=1.1,sky=.2)
trim('Plantage',6.8)
dunes = coast('Klitter',[(-31,-1.5),(3.9,-1.5),(5.2,-.16),(6.,.07),(6.6,.16),(7.2,.3),(7.7,.43),(8.1,.5),(8.7,.34),(9.3,.46),(9.9,.33),(10.6,.5),
    (11.5,.35),(12.4,.52),(13.4,.35),(14.5,.5),(15.6,.37),(17,.56),(18.4,.41),(20,.54),(22,.43),(24.5,.54),(28,.43),(31,.5)],
    393.,.2,21,grass=('737645','a0955c'),sand='efdfb8',beach=.1,bare=.34)


def house(b, x, y, z, w, l, h, wall, roof, panes=1, lit=.6):
    """A long house with a pitched roof along x."""
    b.block(x,y,z+.3*h,w,l,1.4*h,wall)
    a, e = .55*w, .6*l
    vs = [(x+p,y+q,z+h) for p,q in ((-a,-e),(a,-e),(a,e),(-a,e))]+[(x+p,y,z+h+.72*l) for p in (-a,a)]
    b.add(vs,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],roof)
    for i in range(panes):
        b.block(x+((i+.5)/panes-.5)*w*.8,y-.52*l,z+.5*h,.2*h+.05*w,.04*l,.42*h,
                cabin_window if crew.random() < lit else '4d5866')


def lighthouse():
    """Blåvandshuk Fyr, a square white tower with a red cap, among the houses of its keepers. Real metres."""
    b = city_parts()
    for z0,w0,z1,w1,mat in ((-9,10.6,31,8.4,'f5f1e8'),(31,8.4,32.4,11.4,'f5f1e8'),(32.4,11.4,33.6,11.4,'d8d3c8')):
        rings(b,[[(x*w/2,y*w/2,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,w in ((z0,w0),(z1,w1))],mat)
    lathe(b,0,0,[(33.6,3.7),(39.6,3.7)],bd._spark('fff0c8',18.),8,pi/8)
    lathe(b,0,0,[(39.6,4.6),(43.4,1.),(45.6,.3)],'b5382a',8,pi/8)
    for z in (6,15,24):
        b.block(0,-5.,z,1.7,.7,2.6,cabin_window)
    for x,w,z in ((-19,19,-3),(17,15,-4)):
        house(b,x,-2,z,w,9,5.2,'f1ece0','a84a35',2)
    return b


def village(name, row, spots, haze):
    """Houses on the dunes between u0 and u1, h0 to h1 above the horizon."""
    b = city_parts()
    for u0,u1,h0,h1,n in spots:
        for _ in range(n):
            x, d, z = foothold(row,crew.uniform(u0,u1),crew.uniform(h0,h1))
            k = .0135/lens.scale(d,z)
            house(b,x,d,z,k*crew.uniform(10,21),k*8,k*crew.uniform(3.6,5.4),
                  crew.choice(('f1ece0','f1ece0','e3cfae','a8513e','5b4a44')),
                  crew.choice(('a84a35','b8604a','8c4334','7c6f62','9a8a70')),crew.randint(1,2))
    bd.veil(b,haze,.3,.15).draw('Valley • '+name,0,0,0).visible_shadow = False


def church():
    """A whitewashed village church. The tower ends in a stepped gable. Real metres."""
    b = city_parts()
    white, lead = 'f5f1e8', '8a5a48'
    b.block(0,0,11,9,9,30,white)
    for i in range(4):
        b.block(0,0,26.8+1.8*i,9-2.3*i,9,1.9,white)
    b.block(0,-4.7,21,2.,.4,4,'4d5866')
    house(b,17,0,0,26,10,9,white,lead,3,1.)
    return b


def harbour():
    """The fishing harbour up the coast: sheds, a silo, a water tower and two cranes on the quay. Real metres."""
    b = city_parts()
    b.block(0,-6,1,176,16,5,'a9a498')
    for x,w,h,wall,roof in ((-62,34,8,'c9cfcf','8c98a2'),(-22,38,10,'a8513e','7c6f62'),(24,30,8,'e3e0d6','8c98a2'),
                            (64,32,9,'5f7f94','8c98a2')):
        house(b,x,0,3,w,13,h,wall,roof,4,.8)
    for i in range(4):
        b.vertical(-2+7.4*i,9,3,37,3.6,'e6e2d6',n=8)
    b.block(9,9,40,30,8,5,'d3d0c6')
    b.vertical(-44,12,3,33,2.6,'e6e2d6',2.2,n=8)
    lathe(b,-44,12,[(31,2.4),(37,8.6),(44,8.6),(47,1.)],'e6e2d6',10)
    for x,s in ((-84,1),(44,-1)):
        truss(b,(x,-10,3),(x,-10,24),6,4.4,3,.9,'e8ab24')
        b.block(x,-10,27,7,6,6,'e8ab24')
        truss(b,(x,-10,29),(x+34*s,-10,51),4.4,1.6,5,.75,'e8ab24')
        b.block(x+34*s,-10,52,2.2,2.2,2.2,red_light)
    for i in range(12):
        b.block(-84+15.4*i,-15,9,1.8,1.4,1.8,deck_light)
    for x,h,tone in ((-50,9,'24507f'),(-34,7,'a8452e'),(8,8,'f1f1ee'),(26,10,'2f6f6a'),(78,8,'24507f')):
        b.block(x,-17,2.6,17,5,4.4,tone)
        b.block(x+3,-17,6.6,5,4,4.4,'f1f1ee')
        b.vertical(x-1,-17,4,5+h,.5,'6f7c8a',n=4)
    return b


set_down(harbour(),'Hvide Sande',above(13.55,.01,384.6),.0125,.24,flood=.5)
set_down(lighthouse(),'Blåvandshuk Fyr',foothold(dunes,8.05,.42),.0205,.14,flood=.9)
set_down(church(),'Kirke',foothold(dunes,9.05,.33),.0168,.22,flood=.8)
village('Sommerhuse',dunes,((8.5,9.9,.13,.32,15),(6.9,7.7,.12,.22,4),(10.2,11.4,.14,.4,9),(12.2,14.9,.22,.4,20),
    (16.2,17.4,.14,.4,8),(18.6,20.4,.14,.36,9),(22,27,.14,.4,16)),.24)


# --- Cloud ---

group('13  •  Weather')


def cumulus(name, tops, base, d, seed, share, haze=.5, low=.65, lobe=.3, foot=.3):
    """A cloud with a level base. tops are (u, h) points of its outline, base its height above the horizon.
    The base fades out over the share foot of its height."""
    rng = Random(seed)
    us, hs = zip(*tops)
    left, right, tall, step = us[0]-lobe, us[-1]+lobe, max(hs)-base, .014+.086*lobe
    n, m = round((right-left)/step), max(12,round(1.35*tall/step/.7))
    U, H = np.meshgrid(np.linspace(left,right,n+1),np.linspace(base-.22*tall,base+1.13*tall,m+1),indexing='ij')
    curl = .2*lobe*bd._fractal(U*2.6,H*2.6,seed,4,.6), .2*lobe*bd._fractal(U*2.6+7.,H*2.6,seed+1,4,.6)
    a, b = U+curl[0], H+curl[1]
    # Heads piled up under the outline: a row of them along the crown, larger ones at random below.
    def roof(u):
        return float(np.mean(np.interp([u+k*lobe for k in (-.5,-.25,0,.25,.5)],us,hs)))-base
    heads, u = [], us[0]
    while u < us[-1]:
        size = rng.uniform(.5,1.05)
        heads.append((u,size,1.))
        u += 1.1*lobe*size
    area = sum((q-p)*(g+h-2*base)/2 for (p,g),(q,h) in zip(tops,tops[1:]))
    heads += [(rng.uniform(us[0],us[-1]),rng.uniform(.7,1.3),rng.random()**.8)
              for _ in range(round(3.2*area/lobe/lobe))]
    solid = np.clip((np.array([roof(u) for u in U[:,0]])[:,None]+base-H)/lobe-.5,0,1)
    bulge = np.zeros_like(U)
    for u,size,t in heads:
        room = roof(u)
        r = lobe*size*min(1.,.3+room/lobe/2.,.2+.5*min(u-us[0],us[-1]-u)/lobe)
        h = base+t*max(0.,room-.7*r)
        dome = np.clip(1-((a-u)**2+(1.1*(b-h))**2)/(r*r),0,1)
        solid = np.maximum(solid,dome)
        bulge = np.maximum(bulge,np.where(dome > 0,r*np.sqrt(dome)+.5*lobe*rng.random(),0))
    def soft(t):
        t = np.clip(t,0,1)
        return t*t*(3-2*t)
    bulge = bd._blur(bulge,1)
    level = np.clip((H-base)/tall,0,1)
    cover = share*soft(bd._blur(solid,1)/.5)*soft((H-base)/(foot*tall)+.33+.33*bd._fractal(U*.6,0*U+4.,seed+5,3))
    gu, gh = np.gradient(bulge,U[:,0],H[0])
    light = [np.clip((-1.3*gu*x-1.1*gh*z+w)/np.sqrt(gu*gu+gh*gh+1),0,1)**1.4*(.5+.5*level)
             for x,w,z in (bd._suns()[p] for p in ('evening','dawn','day'))]
    mat = bd._painted(name,haze,low,(3.,.02),'eceaee')
    nt = mat.node_tree
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, share_ = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    share_.attribute_name = 'Cover'
    # Thinner in the dark, where nothing lights them.
    g = bd._Graph(mat)
    g.set(shown.inputs[0],g.math('MULTIPLY',share_.outputs['Fac'],g.daily(dict(night=.5,dusk=.42,dawn=1.,day=1.,evening=1.))))
    nt.links.new(clear.outputs[0],shown.inputs[1])
    nt.links.new(end.links[0].from_socket,shown.inputs[2])
    nt.links.new(shown.outputs[0],end)
    x, z = lens.at(U,.5-(skyline+H)/lens.rise,d)
    i, j = np.meshgrid(np.arange(n),np.arange(m),indexing='ij')
    k = (i*(m+1)+j)[np.maximum(np.maximum(cover[1:,1:],cover[:-1,:-1]),np.maximum(cover[1:,:-1],cover[:-1,1:])) > .004]
    ob = mesh('Valley • '+name,np.stack((C*x+S*d,-S*x+C*d,z),-1).reshape(-1,3).tolist(),
              np.stack((k,k+m+1,k+m+2,k+1),1).tolist(),mat,True)
    ones = np.ones_like(U)
    for label,kind,slot,data in (('Sunlight','FLOAT_COLOR','color',np.stack((1.5*light[0],1.5*light[1],1.05*light[2],ones),-1)),
                                 ('Tint','FLOAT_COLOR','color',np.stack((.84*ones,.83*ones,.86*ones,ones),-1)),
                                 ('Openness','FLOAT','value',.38+.42*level),
                                 ('Mist','FLOAT','value',np.clip(haze+.35*(1-level)*(1-haze),0,.95)),('Cover','FLOAT','value',cover)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


def puffs(name, spots, d, seed, share, haze, lobe):
    """Small fair-weather clouds, ragged and all of different shapes. spots are (u, h, width, height)."""
    rng = Random(seed)
    for i,(u,h,w,t) in enumerate(spots):
        crown, n = rng.uniform(.25,.6), max(5,round(w/lobe/1.6))
        tops = [(u+w*(k/n-.5),h+t*(1-abs(k/n-crown)/max(crown,1-crown))**.7*rng.uniform(.45,1.)+.08*t)
                for k in range(n+1)]
        cumulus(name+' %d'%i,tops,h,d,seed+i,share,haze,lobe=lobe)


# Heaps over the warm land, away from the sun, and a lower row out at sea. Their level bases sink towards
# the horizon with the distance and leave a strip of sky below, so that they are clouds in any light.
for i,(base,lobe,tops) in enumerate((
        (.66,.17,[(3.9,.66),(4.,.84),(4.35,.9),(4.55,1.14),(4.9,1.24),(5.15,1.06),(5.5,.98),(5.62,.82),(5.75,.66)]),
        (.9,.28,[(5.7,.9),(5.85,1.25),(6.3,1.38),(6.55,1.75),(7.,2.06),(7.35,2.02),(7.6,1.68),(8.1,1.72),(8.45,1.5),
            (8.6,1.18),(9.1,1.12),(9.3,.9)]),
        (1.2,.38,[(9.9,1.2),(10.05,1.6),(10.6,1.75),(10.9,2.25),(11.5,2.66),(12.1,2.56),(12.45,2.1),(13.,2.16),(13.5,2.4),
            (14.,2.22),(14.3,1.8),(15.,1.66),(15.3,1.45),(15.6,1.2)]),
        (1.5,.46,[(16.6,1.5),(16.8,2.),(17.5,2.16),(17.9,2.66),(18.7,2.95),(19.5,2.8),(20.,2.35),(21.,2.5),(21.8,2.2),
            (22.4,1.9),(23.6,1.85),(24.3,1.5)]),
        (.5,.14,[(-12.8,.5),(-12.7,.64),(-12.3,.68),(-12.05,.84),(-11.7,.8),(-11.45,.66),(-11.05,.64),(-10.9,.5)]),
        (.58,.2,[(-16.4,.58),(-16.25,.8),(-15.8,.86),(-15.4,1.12),(-14.9,1.08),(-14.55,.86),(-14.,.92),(-13.5,.78),(-13.1,.58)]),
        (.7,.27,[(-21.9,.7),(-21.7,1.02),(-21.1,1.1),(-20.6,1.46),(-20.,1.4),(-19.5,1.08),(-18.8,1.2),(-18.2,1.42),(-17.7,1.1),
            (-17.1,.98),(-16.8,.7)]),
        (.85,.34,[(-27.6,.85),(-27.3,1.3),(-26.4,1.44),(-25.8,1.76),(-25.,1.6),(-24.4,1.24),(-23.2,1.2),(-22.5,.85)]))):
    cumulus('Skybanke %d'%i,tops,base,398.4-.06*i,3+i,.82,.56-.1*min(1.,max(0.,base-.5)),lobe=lobe,foot=.12)
puffs('Sky lav',((-4.3,.8,1.5,.2),(-1.9,.84,2.5,.24),(1.1,.78,1.2,.16),(-9.7,.86,1.2,.15)),398.,21,.6,.56,.13)
puffs('Sky mellem',((-5.4,1.42,2.8,.34),(-1.7,1.6,1.3,.22),(1.2,1.5,3.2,.4),(-11.6,1.56,2.6,.32),(-16.8,1.7,4.2,.46)),397.8,41,.62,.52,.19)
puffs('Sky høj',((-3.,2.7,4.8,.6),(-13.,2.9,5.2,.62),(-20.5,2.8,5.,.6)),397.6,71,.52,.48,.27)
