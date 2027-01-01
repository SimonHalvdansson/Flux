"""Flux hillside. Run in Blender 5.2 from the project root.
blender -b -t 6 --factory-startup -P tools/hillside.py -- 2096 56 save dawn day evening dusk night
The native scene, lighting timeline and camera renders go to build/hillside.
Generate the mobile scene with tools/export_hillside.py and tools/pack_hillside.ps1.
"""
import math
import random
import sys
from pathlib import Path
from math import cos, sin, pi, exp, radians, sqrt
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
height, samples = (int(args[0]), int(args[1])) if args else (1900, 48)
out = Path(__file__).resolve().parents[1] / 'build' / 'hillside'
if __name__ == '__main__':
    out.mkdir(parents=True, exist_ok=True)
rng = random.Random(5129)
rand, choose = rng.uniform, rng.choice
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 7
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 3
sc.cycles.sample_clamp_indirect = 4
sc.cycles.transparent_max_bounces = 16
# Keep fine foliage and railings subpixel filtered before the mobile downsample.
sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
sc.cycles.filter_width = 1.65
sc.cycles.adaptive_threshold = .012 if samples >= 32 else 0.0
sc.render.resolution_x = round(height * .47)
sc.render.resolution_y = height
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '16'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 289
sc.render.use_persistent_data = True
cycles = bpy.context.preferences.addons['cycles'].preferences
backend = 'METAL' if 'metal' in args else 'OPTIX'
if backend in {d[0] for d in cycles.get_device_types(bpy.context)}:
    cycles.compute_device_type = backend
    cycles.refresh_devices()
    for device in cycles.devices:
        device.use = device.type == backend
        if device.use:
            sc.cycles.device = 'GPU'
            if hasattr(sc.cycles,'denoising_use_gpu'):
                sc.cycles.denoising_use_gpu = True
print('Cycles', sc.cycles.device, flush=True)
sc.world = bpy.data.worlds.new('Skylight')
sc.world.use_nodes = True
world = sc.world.node_tree.nodes.get('Background')


def group(name):
    global coll
    coll = bpy.data.collections.new(name)
    sc.collection.children.link(coll)


def obj(name, data):
    ob = bpy.data.objects.new(name, data)
    coll.objects.link(ob)
    return ob


# Horizontal and depth axes in camera space. All measurements are metres.
group('01  •  Camera & sun')
yaw, pitch = radians(36), radians(9.7)
C, S = cos(yaw), sin(yaw)


def xyz(x, d, z):
    return Vector((C*x + S*d, -S*x + C*d, z))


center = Vector((0, 0, 3.76))
camera = obj('Landscape camera', bpy.data.cameras.new('Miniature perspective'))
camera.data.type = 'PERSP'
camera.data.sensor_fit = 'VERTICAL'
camera.data.sensor_height = 36
camera.data.clip_end = 600
sc.camera = camera
sun = obj('Sun • daily arc', bpy.data.lights.new('Solar light', 'SUN'))
sun.data.angle = radians(3.65)
sun.rotation_mode = 'QUATERNION'
frames = {'night': 1, 'dawn': 79, 'day': 151, 'evening': 211, 'dusk': 235}
# Animate all light sources on one 24 h loop (12 frames per hour).
moments = [(1, 'night'), (61, 'night'), (79, 'dawn'), (151, 'day'),
           (211, 'evening'), (235, 'dusk'), (253, 'night'), (289, 'night')]
for frame, name in moments:
    sc.timeline_markers.new(name.title(), frame=frame)


def rgb(h):
    return tuple((i/255.)**2.2 for i in bytes.fromhex(h))


def color(h, gain=1):
    return tuple(i*gain for i in rgb(h)) + (1.,)


def key(node, attr, value, frame):
    setattr(node, attr, value)
    node.keyframe_insert(data_path=attr, frame=frame)


# The horizon belongs to the site. Heights are measured on the camera plane.
# A tiny separate random stream keeps the architecture and planting reproducible.
site = args[2] if __name__ != '__main__' else 'alpine'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_cache import catalog
from scene_paths import art
entry = next(scene for scene in catalog() if scene['id']==site)
city_view = entry.get('collection') == 'Cities'
# Give landmarks and the river beneath them enough vertical space on
# wide phones, while retaining the original camera in portrait.
wide_extent = 42.24 if city_view else 34.56
# Leave an extra eight percent around each composition for the wide lens.
coverage = 1.08
sc['coverage'] = coverage
wide_horizon = site in ('alpine', 'beacon', 'city', 'vineyard', 'polder', 'tuscany',
                        'loch', 'azulejo', 'hydrogen', 'wave')
if city_view:
    from city_skies import SKIES
    sky_plan = SKIES[site]
    sky_width = sky_plan.width
else:
    sky_width = 56 if wide_horizon else 46
sky_top = 32
# Make room for the dashboard price above the tallest landmarks. City
# cameras share the same centre so both orientations can use one image.
lift = {'stockholm':.76, 'paris':1.44, 'edinburgh':1.1}.get(site,0.)
if 'wide' not in args:
    lift += {'oil':.89,'coal':1.2,'csp':1.28}.get(site,0.)
# Both orientations measure their coverage on a common reference plane.
# A focus= override lets artists audition a lens before updating the catalog.
focus = next((float(arg[6:]) for arg in args if arg.startswith('focus=')),
             entry['perspectiveDistance'])
camera.data.lens = camera.data.sensor_height * focus / (coverage * (30.72 if 'wide' in args else 44.7))
camera.location = center + xyz(0,-focus*cos(pitch),focus*sin(pitch)) + xyz(0,-sin(pitch)*lift,cos(pitch)*lift)
camera.rotation_euler = xyz(0,cos(pitch),-sin(pitch)).to_track_quat('-Z','Y').to_euler()
sc['city_view'] = city_view
if city_view:
    seed, summit = sky_plan.seed, sky_plan.sun_z
    spacing = relief = 0
    sunset, sky_tint = sky_plan.sun_x, sky_plan.tint
else:
    seed, summit, spacing, relief, sunset, sky_tint = {
        'vineyard': (111, 12.22, .81, .64, 5.85, '8fa9d1'),
        'tuscany': (117, 12.86, .76, .54, 6.73, 'a1b8db'),
        'azulejo': (119, 12.47, .82, .79, 5.82, '87a9de'),
        'polder': (114, 10.47, 0, 0, -5.55, '8fa9d6'),
        'loch': (151, 12.21, 0, 0, 6.79, '809ac7'),
        'hydrogen': (123, 10.6, 0, 0, -8.45, '7c9bd3'),
        'wave': (124, 12.86, 0, 0, -7.28, '789bc9'),
        'alpine': (83, 11.25, 1.16, 1.12, 6.35, '809cd4'),
        'city':   (27, 10.45, .88, .48, 4.91, '92a8d7'),
        'hydro':  (12, 10.88, 1.09, 1.08, 3.66, '6d95c3'),
        'beacon': (71, 8.78, .87, .38, -5.1, '75a1de'),
        'wind':   (46, 10.87, 1.32, .64, 7.38, '6892c7'),
        'oil': (52, 5.17, .45, .16, -8.18, '7194cc'),
        'offshore': (13, 9.27, 0, 0, -7.65, '739edc'),
        'nuclear': (67, 8.6, .88, .7, 6.1, '7796d0'),
        'solar': (23, 10, 0, 0, -6.81, '7e9fd7'),
        'coal': (37, 9.8, 1, .8, -6.2, '758fc2'),
        'gas': (81, 9.7, 0, 0, -7.6, '6e9cdc'),
        'geothermal': (101, 11.35, 0, 0, 7.1, '7797c5'),
        'csp': (102, 11.35, 0, 0, 5.48, '7499db'),
        'biogas': (103, 11.15, 0, 0, -8.55, '719cdb'),
    }[site]

# A city sees the sun rise opposite the place where it sets. The country scenes
# keep both on the left, some of them with a fixed reflection of the disc.
sunrise = -sunset if city_view else -abs(sunset)

# Direction, direct sunlight, sky fill, interior dimmer.
lighting = {
    'dawn': ((-1, -.4, .30), 'ffb580', 3.9, 'b2bde6', .68, .68),
    'day': ((.7, -.82, 1.22), 'fff1d9', 6.05, 'c1ddff', 1.1, .145),
    'evening': ((1, -.35, .36), 'ffbe84', 7.2, 'bdd6ff', .79, .74),
    'dusk': ((.8, -.3, .21), 'ff916f', .58, '9fafff', .37, 1.15),
    'night': ((-.9, -.35, .75), 'adc8ff', .68, '748edf', .25, 1.12)
}
if city_view:
    # Low-angle sunlight reaches the windows, tile ridges and warm stone of
    # the streets. A little more cool fill preserves the shaded alleys.
    lighting['evening'] = ((1,-.42,.33),'ffba7b',8.35,'b6d4ff',.86,.83)
previous = None
for frame, name in moments:
    direction, tint, power, sky, fill, dim = lighting[name]
    if (sunset < 0 and name in ('evening','dusk')) or (sunrise > 0 and name == 'dawn'):
        direction=(-direction[0],*direction[1:])
    q = xyz(*direction).to_track_quat('Z', 'Y')
    if previous and previous.dot(q) < 0:
        q.negate()
    previous = q
    key(sun, 'rotation_quaternion', q, frame)
    key(sun.data, 'color', rgb(tint), frame)
    key(sun.data, 'energy', power, frame)
    key(world.inputs[0], 'default_value', color(sky, fill), frame)


def lamp(name, pos, power, size, tint='ffbc78', target=None):
    ob = obj(name, bpy.data.lights.new(name, 'AREA' if target else 'POINT'))
    ob.location = pos
    ob.data.color = rgb(tint)
    if target:
        ob.data.shape = 'DISK'
        ob.data.size = size
        ob.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        ob.data.shadow_soft_size = size
    for f, m in moments:
        key(ob.data, 'energy', power * lighting[m][-1], f)
    return ob


mats = {}


def surface(name, tone, rough=.57, metal=0, texture=None, glow=0):
    mat = bpy.data.materials.new(name)
    mats[name] = mat
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = color(tone)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if texture:
        shade, scale, bump = texture
        coord = nt.nodes.new('ShaderNodeTexCoord')
        mult = nt.nodes.new('ShaderNodeVectorMath')
        mult.operation = 'MULTIPLY'
        nt.links.new(coord.outputs['Object'], mult.inputs[0])
        mult.inputs[1].default_value = scale
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 1
        # Limit the last few high-contrast octaves. At camera distance those
        # degrade to speckles and cost more to encode than the physical surface.
        noise.inputs['Detail'].default_value = 3.6
        noise.inputs['Roughness'].default_value = .53
        nt.links.new(mult.outputs[0], noise.inputs[0])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        a,b = ramp.color_ramp.elements
        a.position, b.position = .25, .72
        a.color, b.color = color(shade), color(tone)
        nt.links.new(noise.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bs.inputs['Base Color'])
        normal = nt.nodes.new('ShaderNodeBump')
        normal.inputs['Strength'].default_value = .27
        normal.inputs['Distance'].default_value = bump
        nt.links.new(noise.outputs[0], normal.inputs['Height'])
        nt.links.new(normal.outputs[0], bs.inputs['Normal'])
    if glow:
        bs.inputs['Emission Color'].default_value = color(tone)
        for f, m in moments:
            key(bs.inputs['Emission Strength'], 'default_value', glow * lighting[m][-1], f)
    return mat


def material(m):
    if not isinstance(m,str):
        return m
    return mats.get(m) or surface(m,m)


def mesh(name, vs, fs, m, smooth=False, indices=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vs, [], fs)
    data.update()
    data.materials.clear()
    for ma in (m if isinstance(m,list) else [m]):
        data.materials.append(material(ma))
    if indices:
        data.polygons.foreach_set('material_index', indices)
    if smooth:
        data.polygons.foreach_set('use_smooth', [True]*len(fs))
    return obj(name, data)


def bevel(ob, w):
    if w:
        mod = ob.modifiers.new('Rounded edges', 'BEVEL')
        mod.width = w
        mod.segments = 3
        mod.harden_normals = True
        ob.modifiers.new('Architectural normals', 'WEIGHTED_NORMAL')
    return ob


def box(p, dims, m, w=.008, rot=0, name=None):
    x,y,z = (v/2 for v in dims)
    vs = [(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    fs = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    ob = mesh(name or material(m).name,vs,fs,m)
    ob.location = p
    ob.rotation_euler.z = rot
    return bevel(ob,w)


def rod(a,b,r,m,tip=None,n=12):
    v = Vector(b)-Vector(a)
    r2 = tip if tip is not None else r
    vs = [(rad*cos(i*2*pi/n),rad*sin(i*2*pi/n),z) for rad,z in [(r,0),(r2,v.length)] for i in range(n)]
    fs = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)] + [tuple(reversed(range(n))),tuple(range(n,2*n))]
    ob = mesh(material(m).name,vs,fs,m,True)
    # Flat end caps and a continuous curved wall. Averaging the cap normals
    # into the sides put shiny triangular streaks down the turbine shafts.
    for face in ob.data.polygons[-2:]:
        face.use_smooth = False
    ob.location = a
    ob.rotation_euler = v.to_track_quat('Z','Y').to_euler()
    return ob


def column(x,y,z,r,h,m,top=None):
    return rod((x,y,z),(x,y,z+h),r,m,top,32)


def ball(p,size,m):
    vs,fs = [],[]
    for j in range(13):
        a = pi*j/12
        for i in range(20):
            u = 2*pi*i/20
            vs.append((sin(a)*cos(u)*size[0],sin(a)*sin(u)*size[1],cos(a)*size[2]))
            if j:
                k = (j-1)*20
                l = (i+1)%20
                fs.append((k+i,k+20+i,k+20+l,k+l))
    ob=mesh(material(m).name,vs,fs,m,True)
    ob.location = p
    return ob


surface('Limestone','efe7dd',.48,texture=('b7ab9e',(6,6,6),.016))
surface('Quarter sawn oak','d7a46d',texture=('764322',(12,12,.52),.012))
surface('Warm oak','b87647',texture=('47240f',(14,14,.36),.011))
surface('Floor','c09a72',texture=('845634',(.72,9,9),.009))
surface('Anodized bronze','302925',.27,.67)
surface('Linen','f6ecdc',texture=('d1c5b6',(52,52,52),.002))
surface('Silk','ffeacf',.58)
surface('Travertine','d7bba0',texture=('786854',(3,3,3),.027))
surface('Brass','be9051',.28,.66)
surface('Strip','ffb670',glow=1.35)
surface('Light','ffb462',glow=6)
surface('PV cells','16387e',.32,.49,('0f224a',(6,6,2),.002))
surface('Aluminium','b2bed2',.36,.48)
oak,wood,trim,stone = 'Quarter sawn oak','Warm oak','Anodized bronze','Limestone'
# Thin architectural glazing with a faint, angle-dependent reflection.
glazing = surface('Low iron glass','bdd8ef',.05,.5)
nt = glazing.node_tree
mix = nt.nodes.new('ShaderNodeMixShader')
mix.inputs[0].default_value = .167
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
group('02  •  Cross laminated timber shell')
# Main house: two occupied floors and a lower side wing.
def glazing_wall(a,b,z,h,count):
    a = Vector((*a,z))
    b = Vector((*b,z))
    for i in range(count+1):
        p = a.lerp(b,i/count)
        box(p+Vector((0,0,h/2)),(.058,.058,h),trim,.006)
    for y in [0,h]:
        rod(a+Vector((0,0,y)),b+Vector((0,0,y)),.045,trim)
    top = Vector((0,0,h))
    mesh('Glazing • single pane',[a,b,b+top,a+top],[(0,1,2,3)],glazing)


def screen(x,y,z,length,h,side=False):
    n = max(1,round(length/.143))
    def place(t,d,w,l,mat):
        p = (x-d,y+t,z+h/2) if side else (x+t,y-d,z+h/2)
        box(p,(l,w,h) if side else (w,l,h),mat,.006)
    place(length/2,0,length,.13,'502c17')
    for i in range(n):
        place((i+.5)*length/n,.114,.101,.126,choose([wood,oak,oak,oak]))


if __name__ == '__main__':
    for x,y,z,dx,dy in [(-1,0,0,10.6,6.2),(-1,0,3.18,10.6,6.2),(-5.9,.12,0,4.9,5.62)]:
        box((x+dx/2,y+dy/2,z-.11),(dx,dy,.22),'Floor')
        box((x+dx/2,y+dy/2,z+2.99),(dx,dy,.14),'Silk')
        box((x+dx/2,y+dy,z+1.47),(dx,.18,2.94),oak)
        box((x+dx,y+dy/2,z+1.47),(.18,dy,2.94),wood)
        # Recessed perimeter lighting.
        box((x+dx/2,y+dy-.2,z+2.83),(dx-.25,.045,.055),'Light')
        lamp('Warm cove', (x+dx/2,y+dy/2,z+2.79), 216 if dx>6 else 135,3.0,'ffbc77',(x+dx/2,y+dy/2,z))
        for i in range(3):
            column(x+dx*(.2+i*.3),y+.71,z+2.903,.067,.015,'Light')
    for z in (0,3.18):
        screen(-1,0,z,1.53,2.94)
        screen(8.36,0,z,1.23,2.94)
        screen(-1,0,z,1.05,2.94,True)
        screen(-1,5.03,z,1.15,2.94,True)
        glazing_wall((.54,0),(8.36,0),z,2.94,5)
        glazing_wall((-1,1.06),(-1,5),z,2.94,3)
        box((4.3,3.1,z+3.033),(10.9,6.53,.22),wood)
    screen(-5.9,.12,0,1.26,2.93)
    screen(-5.9,.12,0,1.34,2.93,True)
    screen(-5.9,3.8,0,1.96,2.93,True)
    glazing_wall((-4.64,.12),(-1.05,.12),0,2.93,3)
    glazing_wall((-5.9,1.46),(-5.9,3.8),0,2.93,2)
    box((-1.05,3,1.47),(.14,5.9,2.94),oak)
    box((7.7,3.7,1.48),(.15,4.94,2.95),wood)
    box((-3.5,2.98,3.08),(5.62,6.82,.31),stone,.028)
    box((-3.52,2.98,3.245),(5.31,6.48,.08),'46402e',.015)
    for y in (-.27,6.23):
        box((-3.52,y,3.303),(5.41,.064,.13),trim,.008)
    box((-6.19,2.98,3.303),(.064,6.48,.13),trim,.008)
    # Broad floating eaves with an oak soffit and a thin fascia.
    box((4.28,2.98,6.145),(11.87,7.59,.11),oak)
    box((4.28,2.98,6.36),(11.94,7.67,.33),stone,.032)
    box((4.28,2.98,6.535),(11.56,7.35,.04),'354252')
    group('03  •  Roof photovoltaic array')
    # One low rack on the flat roof. Tilt the glass, mullions and frames
    # about the same front edge. The feet under the tracks end on the roof.
    tilt = radians(5.5)
    rack = Matrix.Rotation(tilt,3,'X')
    origin = Vector((-.41,-.446,6.699))
    surface('Roof rail','384255',.45,.58)
    surface('93aed1','718ab2',.42,.34)
    silicon = material('PV cells').node_tree.nodes['Principled BSDF']
    silicon.inputs['Roughness'].default_value = .265
    silicon.inputs['Metallic'].default_value = .31
    silicon.inputs['IOR'].default_value = 1.36

    def module(u,v,w,dims,mat,r=0,name=None):
        part = box(origin + rack @ Vector((u,v,w)),dims,mat,r,name=name)
        part.rotation_euler.x = tilt

    for i in range(6):
        x = i*1.874
        for u in (x-.581,x+.581):
            module(u,3.425,-.069,(.065,6.63,.074),'Roof rail',.004)
            for v in (.23,2.36,4.49,6.62):
                p = origin + rack @ Vector((u,v,-.102))
                box((p.x,p.y,(p.z+6.552)/2),(.082,.092,p.z-6.552),'Roof rail',.004)
                box((p.x,p.y,6.569),(.18,.218,.032),trim,.004)
        for j in range(6):
            y = .553 + 1.13*j + .047*(j//2)
            module(x,y,0,(1.842,1.106,.068),'Aluminium',.006,'Roof module frame')
            module(x,y,.039,(1.79,1.06,.019),'PV cells',.002)
            for k in range(1,10):
                module(x+(k-5)*.179,y,.049,(.012,1.053,.002),'93aed1')
            for k in range(1,6):
                module(x,y+(k-3)*.177,.049,(1.788,.012,.002),'93aed1')

    group('04  •  Terrace & joinery')
    box((4.92,-1.68,3.013),(8.91,3.68,.325),stone,.022)
    for k in range(32):
        box((4.92,-3.4+k*.108,3.179),(8.8,.101,.016),'Floor',.002)
    for a,b,count in [((.5,-3.44),(9.28,-3.44),7),((.5,0),(.5,-3.44),3),((9.28,-3.44),(9.28,0),3)]:
        a,b = Vector((*a,3.18)),Vector((*b,3.18))
        # The long front rail already carries both corner posts.
        for j in range(count+1):
            p=a.lerp(b,j/count)
            if a.x == b.x and p.y == min(a.y,b.y):
                continue
            rod(p,p+Vector((0,0,1.04)),.022,trim)
        for h in [.52,1.04]:
            rod(a+Vector((0,0,h)),b+Vector((0,0,h)),.022 if h==1.04 else .007,trim)
    # The supports land on the paving clear of the stair. Give the glazing
    # a continuous shadow line and the timber columns a raised bronze shoe.
    box((4.92,-3.16,2.792),(8.82,.206,.153),wood,.017)
    box((4.92,-2.99,2.765),(8.57,.034,.025),'Strip',.006)
    for x in [1.12,8.69]:
        box((x,-2.94,1.44),(.164,.176,2.78),oak,.017)
        box((x,-2.94,.092),(.192,.204,.174),trim,.012)
        box((x,-2.94,2.758),(.194,.224,.104),trim,.009)
    for x in [2.26,4.9,7.53]:
        lamp('Deck wash',(x,-2.76,2.73),9,.86,'ffca88',(x,-1.82,.22))
    # Carry the end slabs on the foundation down to the graded verge.
    box((1.59,-1.39,-.276),(15.74,3.28,.538),'Travertine')
    for i in range(17):
        box((-5.85+i*.93,-1.42,0),(.919,3,.035),stone,.006)


def sofa(x,y,z,width,az=0):
    def part(dx,dy,dz,dims,mat,r,angle=0):
        return box((x+dx*cos(az)-dy*sin(az),y+dy*cos(az)+dx*sin(az),z+dz),dims,mat,r,az+angle)
    part(0,0,.19,(width,.92,.19),wood,.05)
    part(0,.39,.58,(width,.26,.8),'Linen',.116)
    for p in [-1,1]:
        part(p*(width/2-.098),-.05,.47,(.20,.92,.56),'Linen',.09)
        part(p*(width-.38)*.25,-.12,.40,((width-.36)*.5,.77,.24),'Silk',.094)
        part(p*(width-.38)*.25,.2,.72,((width-.37)*.5,.26,.59),'Linen',.12).rotation_euler.x = -.17
    part(width*.23,-.09,.7,(.49,.23,.45),'ac7951',.102,.28).rotation_euler.y=.2


if __name__ == '__main__':
    sofa(3.38,2.06,3.18,3.15)
    sofa(6.88,1.85,3.18,1.15,-.72)
    box((4,1.85,3.196),(5.22,2.9,.02),'d0b498')
    # A low reading nook between the stair and side wing.
    box((-.78,2.93,3.49),(.29,2.96,.56),wood,.021)
    box((-.78,2.93,3.78),(.31,2.95,.046),'Travertine',.016)
    for y in [1.79,3.67]:
        for j in range(4):
            box((-.78,y+.062*j,3.94),(.21,.057,.28-.017*j),
                ('b07548','464f50','9c663c','c0a682')[j],.004)
    lamp('Reading nook',(-.44,2.89,5.56),29,.61,'ffb073',(-.82,2.62,3.42))
    for x,y,z in [(3.94,.9,3.18),(6.31,-2.06,3.18)]:
        column(x,y,z,.19,.43,wood,.27)
        column(x,y,z+.43,.51,.052,'Travertine')
        column(x,y,z+.49,.065,.12,'Silk')
    for x in [5.24,7.69]:
        sofa(x,-1.86,3.18,1.01,.52 if x<6 else -.52)
    # Dining table, chairs, pendants.
    box((3.75,1.27,.79),(3.18,1.16,.12),'Floor',.05)
    for x in [2.44,5.06]:
        box((x,1.27,.39),(.14,.86,.78),wood)
    for x in [2.81,3.76,4.68]:
        for sign in [-1,1]:
            y=1.27+sign*.87
            box((x,y,.49),(.56,.49,.12),'Linen',.052)
            box((x,y+sign*.22,.78),(.58,.086,.55),oak,.042)
            for u in [-1,1]:
                for v in [-1,1]:
                    rod((x+.22*u,y+.22*v,.02),(x+.16*u,y+.16*v,.48),.021,wood,.031)
        rod((x,1.27,2.92),(x,1.27,1.87),.011,trim)
        column(x,1.27,1.84,.23,.15,'Brass',.05)
        column(x,1.27,1.829,.188,.017,'Light')
    lamp('Dining', (3.76,1.27,1.76),42,.8,target=(3.76,1.27,.75))
    # Bed, folded linen, open shelves and soft curtains.
    box((-3.48,2.31,.32),(2.46,2.65,.41),wood,.12)
    box((-3.48,2.31,.64),(2.4,2.69,.33),'Linen',.142)
    box((-3.48,3.64,.86),(2.62,.22,1.36),'a68160',.09)
    box((-3.48,1.44,.856),(2.46,.64,.12),'d2a37a',.058)
    for x in [-4.06,-2.92]:
        box((x,3.13,.89),(1.08,.65,.27),'Silk',.132).rotation_euler.x=.27
    for x,y,z in [(-1.5,2.29,0),(6.26,5.88,3.18),(3.82,5.88,0)]:
        for j in range(5):
            box((x,y,z+.2+j*.57),(1.77,.39,.06),wood)
            for i in range(8):
                h=rand(.21,.41)
                box((x-.66+.09*i,y,z+.24+j*.57+h*.5),(.078,.29,h),choose(['b49777','70513b','716759','b9b1a1']))
    for x,y,z in [(.68,.24,3.18),(8.18,.27,3.18),(-1.42,.33,0),(-4.38,.32,0),(6.98,.17,0)]:
        for i in range(9):
            column(x-.235+.057*i,y+.025*cos(pi*i),z+.038,.052,2.83,'Linen')
    for x,y,z,h in [(5.67,2.37,3.18,1.86),(-5,2.77,0,1.21),(1.18,1.8,0,1.54)]:
        column(x,y,z,.19,.04,trim)
        column(x,y,z,.02,h,'Brass')
        column(x,y,z+h,.29,.31,'Light',.2)
        lamp('Lamp', (x,y,z+h-.12),32,.22)
group('05  •  Dry stone walls & garden')
surface('Sandstone','d8cdbd',texture=('938576',(3,3,4),.013))
surface('Meadow','82924b',.79,texture=('35472c',(.86,.78,1.9),.047))
surface('Granite','a29d98',.77,texture=('534e49',(1.43,1.56,3.79),.057))
surface('Gneiss','b19d87',.76,texture=('564e4d',(1.12,1.21,4.6),.062))
surface('Lichen','959267',.86,texture=('434834',(1.76,1.88,3.63),.048))
surface('Bark','704d37',texture=('2b211b',(9,9,1.35),.047))


def wall(x):
    return min(3.22, S/C*x - 3.22/C)


# The landing crosses the full depth of the garden wall. Ease from its
# perpendicular exit into the meadow with continuous position and tangents.
stair_start = S*3.085-C*3.019
stair_run = .524
bend_start = stair_start-stair_run
bend_end = -7.4

if __name__ == '__main__':
    # A level turning space on the straightest part of the descent. Include
    # the same flat stretch in the verge and the underside of the steps.
    landing_first, landing_last = 24, 27
    landing_start = stair_start-landing_first*stair_run
    level_run = (landing_last-landing_first)*stair_run


def meadow_path(d):
    if __name__ == '__main__':
        return 2.5+1.53*sin(-d*.272+.53)+.86*sin(d*.421+.47)
    return 2.56+1.97*sin(-d*.272+.53)+1.24*sin(d*.421+.47)


def walk(d):
    if d >= bend_start:
        return (3.085-S*d)/C
    if d <= bend_end:
        return meadow_path(d)
    run = bend_start-bend_end
    t = (bend_start-d)/run
    x0, x1 = (3.085-S*bend_start)/C, meadow_path(bend_end)
    slope = (meadow_path(bend_end+.01)-meadow_path(bend_end-.01))*50
    return ((1-t)**2*((1+2*t)*x0+t*run*S/C)
            + t**2*((3-2*t)*x1+(1-t)*run*slope))


def path_height(d):
    if __name__ == '__main__':
        d+=min(level_run,max(0,landing_start-d))
    return .005-.32*max(0,stair_start-d)


def path_section(x,d):
    # Refine the perpendicular projection on the tightest bend. One tangent
    # estimate can lift the verge through the inner edge of a tread.
    near=d
    for _ in range(3):
        slope=(walk(near+.02)-walk(near-.02))*25
        dx=x-walk(near)
        near+=(dx*slope+d-near)/(1+slope*slope)
    return near,math.hypot(x-walk(near),d-near)


def soil(x,d):
    t=wall(x)-d
    if t<0:
        return -.155+.04*sin(d*1.5)*sin(x)
    z=-.88-t*.318+.28*sin(x*.72+d*.26)+.2*cos(.4*d-.24*x)+.064*sin(x*2.2+d*.4)
    near,distance=path_section(x,d)
    q=min(1,max(0,(distance-1.32)/2.23))
    q=q*q*(3-2*q)
    clearance=.046
    if __name__ == '__main__':
        # The coarser meadow mesh interpolates across the change in grade
        # at the landing. Seat the limestone in a slightly deeper bed there.
        clearance+=.031+.071*min(1,max(0,(1.94-abs(near-landing_start))/.79))
    return q*z+(1-q)*(path_height(near)-clearance)



def ground(x,d,h=0):
    return xyz(x,d,soil(x,d)+h)


def grid_mesh(name, nx, ny, vertex, m):
    vs=[vertex(i,j) for i in range(nx+1) for j in range(ny+1)]
    s=ny+1
    fs=[(i*s+j,i*s+j+s,i*s+j+s+1,i*s+j+1) for i in range(nx) for j in range(ny)]
    return mesh(name,vs,fs,m,True)


if __name__ == '__main__':
    # Continue the meadow to the whole wide frame, including the forest edge.
    meadow_half_width = 27
    grid_mesh('Sloping meadow',280,360,
              lambda i,j:ground((i/140-1)*meadow_half_width,j*.21-54.6),'Meadow')

# Closed, weathered fieldstone. A single shared vertex ring at each latitude
# avoids the cracks left by two independently displaced ends of a rectangular grid.
def rock(p,dims,wall_stone=False):
    phase=rand(1,5)
    # Keep later objects' placement independent of tessellation and stone style.
    jitter=[rand(-1,1) for _ in range(21*13)]
    material_name=choose(['Granite','Gneiss','Granite','Lichen' if not wall_stone else 'Travertine'])
    outcrop = __name__ == '__main__' and not wall_stone and dims[0] > .82
    if outcrop:
        material_name = 'Alpine '+material_name
    q=.21 if wall_stone else .72+.13*jitter[0]
    def shape(v):
        return math.copysign(abs(v)**q,v)

    n,rows=20,12
    vs=[(0,0,-dims[2])]
    fs=[]
    for j in range(1,rows):
        b=pi*(j/rows-.5)
        for i in range(n):
            a=i*2*pi/n
            x,y,z=shape(cos(a)*cos(b)),shape(sin(a)*cos(b)),shape(sin(b))
            # Broad eroded facets, parallel seams and a gently sloped upper face.
            ridge=sin(3.2*x+1.6*y+phase)*cos(y*4.1-2.2*z+phase)
            seam=cos(2.2*x+3.7*y+7.1*z+phase)
            scale=1+(.53 if wall_stone else 1)*(.113*ridge+.024*seam+.013*jitter[j*n+i])
            drift=0 if wall_stone else .11*z*jitter[1]
            slope=0 if wall_stone else .14*(x*jitter[2]+y*jitter[3])
            if outcrop:
                # Weather one oblique face and break the slope at the
                # bedding plane. Leave the pole and shared rings closed.
                face = x*cos(phase)+y*sin(phase)
                scale = min(scale, (.85-.126*z)/max(.1,face))
                scale -= .071*exp(-((z-.28+.14*face)/.11)**2)
                slope -= .116*max(0.,face+.35*z)
            vs.append((dims[0]*(x*scale+drift),dims[1]*y*scale,
                       dims[2]*(z*(.53+.47*scale)+slope)))
            a0=1+(j-1)*n+i
            a1=1+(j-1)*n+(i+1)%n
            fs.append((0,a1,a0) if j==1 else (a0-n,a1-n,a1,a0))
    top=len(vs)
    vs.append((0,0,dims[2]))
    for i in range(n):
        fs.append((top-n+i,top-n+(i+1)%n,top))
    ob=mesh('Fieldstone',vs,fs,material_name,True)
    ob.location=p
    ob.rotation_euler.z=rand(-.07,.07) if wall_stone else rand(0,6)
    return ob


if __name__ == '__main__':
    # Broad mineral bands survive the mobile grass texture better than
    # a uniform fine grain on the large stones in the foreground.
    surface('Alpine Granite','a4a19a',.76,texture=('423f3b',(1.37,1.53,6.42),.074))
    surface('Alpine Gneiss','baab96',.74,texture=('524644',(1.05,1.31,7.56),.083))
    surface('Alpine Lichen','9c986c',.85,texture=('383e2f',(1.72,1.66,6.82),.061))
    # Lay the wall with offset joints, capstones and shadowed mortar.
    surface('Coursed sandstone','bbae9d',.74,texture=('82766c',(4,3,9),.022))
    for mid,length in [(-2.79,9.12),(7.05,5.3)]:
        box((mid,-3.18,-.61),(length,.56,1.15),'Coursed sandstone',.013)
        # The outer edge crosses the hollow below the first two courses.
        box((mid,-3.351,-1.274),(length+.041,.741,.578),'Coursed sandstone',.014)
        n=round(length/.82)
        for i in range(n):
            x=mid-length/2+(i+.5)*length/n
            box((x,-3.23,-.074),(length/n-.011,.84,.108),'Limestone',.017)
    for i in range(19):
        x=-6.82+i*.907
        if 1.50<x<4.32: continue
        for j in range(2):
            rock((x+.23*j,-3.22,-.791+j*.444),(.454,.425,rand(.226,.252)),True)
    for i in range(72):
        x,d=rand(-11,11),rand(-46,1.6)
        if d>wall(x)-1 or abs(x-walk(d))<2.6: continue
        r=rand(.15,1.2)
        rock(ground(x,d,-.12*r),(r,r*.84,r*rand(.42,.91)))
    for x,d,r in [(-8,-11,2.24),(-3.2,-31,1.73),(8,-21,1.87)]:
        rock(ground(x,d,-.31),(r,1.33*r,.73*r))
    # Sweep perpendicular cross sections through the turns. Each riser and
    # tread share their endpoints with the next one, including on the tight bend.
    surface('Honed limestone','c6b69e',.72,texture=('a08d78',(4,4,2),.011))
    surface('Fossil stone','bdac91',.73,texture=('937f69',(8,8,2),.012))
    def tread(d,x,z):
        slope=(walk(d+.02)-walk(d-.02))*25
        # Fill the full opening at the coping, taper down into the meadow.
        width=.9+.154*min(1,max(0,1+(d-bend_start)/(3*stair_run)))
        r=x*width/sqrt(1+slope*slope)
        return xyz(walk(d)+r,d-r*slope,z)

    def paver(d0,d1,z,left,right,base,mat,edge,name='Paving'):
        vs=[tread(d,x,z+dz) for dz in (-base,0) for d in (d1,d0) for x in (left,right)]
        fs=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
        return bevel(mesh(name,vs,fs,mat),edge)

    for i in range(98):
        d0=stair_start-i*stair_run
        d1=d0-stair_run
        z=path_height(d0)-.023
        bed = .371 if i < 2 else .275
        paver(d0,d1,z-.079,-1.236,1.236,bed,'Fossil stone',.009,'Garden step')
        # Flat stones meet across a fine joint. Only risers have a projecting lip.
        back_edge=d0+(-.004 if landing_first<i<=landing_last else .006)
        front_edge=d1+(.004 if landing_first<=i<landing_last else -.021)
        joint=(-.391,.276,-.24,.56)[i%4]
        for side,(left,right) in enumerate(((-1.246,joint-.005),(joint+.005,1.246))):
            mat='Honed limestone' if (i+2*side)%5 else 'Fossil stone'
            paver(back_edge,front_edge,z,left,right,.081,mat,.013)
        if 1 <= i <= 6:
            # Short returns on the retaining wall taper down into the banks.
            lip=(.164,.135,.117,.09,.064,.036)[i-1]
            for side in (-1,1):
                a,b=sorted((side*1.25,side*1.51))
                paver(d0,d1,z+lip-.078,a+.014,b-.014,.344,'Coursed sandstone',.013)
                paver(d0+.004,d1-.012,z+lip,a,b,.082,'Limestone',.011)
        if i%6==1 and not landing_first<=i<landing_last:
            # Small recessed lights in the riser, leaving the stone edges dark.
            for side in (-1,1):
                rod(tread(d1-.006,side*.92-.13,z-.124),
                    tread(d1-.006,side*.92+.13,z-.124),.014,'Strip')
                lamp('Step light',tread(d1-.065,side*.92,z-.118),1.44,.28,'ffbf73',
                     tread(d1-.48,side*.71,z-.32))


class TreeSpan:
    """Keep the leaves and branches of one tree in the same live-model row."""
    def __init__(self, x, d, z, *batches):
        self.root = xyz(x,d,z)
        self.starts = [(batch, len(batch.fs)) for batch in batches]

    def finish(self):
        for batch, first in self.starts:
            if first < len(batch.fs):
                batch.crown_faces.append((first, len(batch.fs), self.root))

    @staticmethod
    def save(ob, spans):
        if spans:
            # Store the root in mesh space so that later changes to the
            # street alignment also move the row used for each tree.
            local = ob.matrix_basis.inverted()
            ob['crown_faces'] = [float(v) for start, stop, p in spans
                                 for v in (start, stop, *(local @ p))]


class Batch:
    def __init__(self, palette):
        self.vs, self.fs, self.ids = [], [], []
        self.crown_faces = []
        self.palette = palette

    def face(self,pts,idx):
        k=len(self.vs)
        self.vs.extend(pts)
        self.fs.append(tuple(range(k,len(self.vs))))
        self.ids.append(idx)

    def leaf(self,a,b,width,side,idx,curve=0):
        dx,dy=cos(side)*width,sin(side)*width
        mid = a.lerp(b,.48)
        mid.z += curve
        self.face([a,mid+Vector((dx,dy,0)),b,mid-Vector((dx,dy,0))],idx)

    def arch(self,a,b,c,w,idx):
        # A continuous, tapered ribbon with a bent tip and no open joint.
        base=len(self.vs)
        p=a.lerp(b,.65)
        q=b.lerp(c,.35)
        crest=p.lerp(q,.62)
        self.vs.extend((a-w,a+w,p-w*.88,p+w*.88,
                        crest-w*.67,crest+w*.67,c))
        self.fs.extend(((base,base+1,base+3,base+2),
                        (base+2,base+3,base+5,base+4),(base+4,base+5,base+6)))
        self.ids.extend((idx,idx,idx))

    def flush(self,name):
        if self.vs:
            ob=mesh(name,self.vs,self.fs,self.palette,False,self.ids)
            TreeSpan.save(ob, self.crown_faces)
            self.crown_faces = []
            self.vs,self.fs,self.ids=[],[],[]
            return ob


def foliage(name,tone,texture=None):
    m=surface(name,tone,texture=texture)
    nt=m.node_tree
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.29
    translucent=nt.nodes.new('ShaderNodeBsdfTranslucent')
    translucent.inputs[0].default_value=color(tone)
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(translucent.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return m


tussock = Batch([foliage('Blade '+h,h) for h in ('849452','374a2c','5f7542','b3ad67','f9e7bd','e6ad5c','ba637e','e5a9bb','83578c')])
up=Vector((0,0,1))
def tuft(p,h,r,count,flowers=0):
    # A tuft is a stand of separate culms, all bent by the same local wind.
    lean=xyz(.105+.081*sin(p.x*1.3+p.y*.66),.062,0)*h
    for i in range(count):
        a=rand(0,pi*2)
        v=Vector((cos(a),sin(a),0))
        f=rand(.26,1)
        root=p+v*(r*(.34*f+.09*sin(i*3.73)))
        reach=h*(1.12-.52*f)*rand(.56,1.19)
        idx=choose([1,1,2,2,0,3])
        end=root+up*(reach*(1-.33*f))+v*(r*f*.85)+lean
        bend=root+up*(reach*.96)+v*(r*f*.21)+lean*.22
        width=rand(.008,.021)*min(1,h*2)
        edge=Vector((-sin(a),cos(a),.19*cos(i)))*width
        tussock.arch(root,bend,end,edge,idx)
        if flowers and i%4==0:
            tip=p+v*(f*r*.91)+up*(rand(.78,1.49)*h)+lean*1.4
            side=Vector((cos(a*.5),sin(a*.5),0))
            k=choose([4,4,5]) if flowers==1 else choose([6,6,7,8])
            scale=min(1,h*1.66)
            # Oat seed heads in amongst low sea thrift and clover.
            if i%12==0 and flowers==1:
                center=tip-up*(h*.085)-lean*.24
                tussock.face([root-side*.004,root+side*.004,center+side*.003,center-side*.003],2)
                for j in range(3):
                    w=rand(.009,.021)*scale
                    tassel=tip+side*(j-1)*.029*scale
                    tussock.leaf(center,tassel,w,a+j*1.05,k,.007)
            else:
                tussock.face([root-side*.004,root+side*.004,tip+side*.003,tip-side*.003],2)
                for j in range(3):
                    u=a+j*2*pi/3
                    r1=rand(.016,.039)*scale
                    petal=Vector((cos(u),sin(u),.5+.37*sin(i+u)))*r1
                    brim=Vector((-sin(u),cos(u),.22))*r1*.91
                    tussock.face([tip-up*r1*.43,tip+petal*.77+brim,
                                  tip+petal*1.47,tip+petal*.77-brim],k)


if __name__ == '__main__':
    for i in range(1510):
        x,d=rand(-11,11),rand(-47,3)
        if d>wall(x)-.72 or path_section(x,d)[1]<(1.84 if d>-5 else 1.38): continue
        h=rand(.22,.71)*(.95+.19*cos(.83*d+x))
        tuft(ground(x,d,-.07),h,h*rand(.94,1.27),91,choose([0,0,0,1,2]))
        if len(tussock.vs)>240000: tussock.flush('Ornamental grasses')
    for i in range(95600):
        x,d=rand(-11,11),rand(-45,3)
        if d>wall(x)-.56 or path_section(x,d)[1]<(1.55 if d>-5 else 1.15): continue
        p=ground(x,d,-.025)
        a=rand(0,6.28)
        h=rand(.067,.26)
        tussock.leaf(p,p+Vector((.08*cos(a),.08*sin(a),h)),.019,a+1.57,choose([0,1,1,2,3]),.045)
    tussock.flush('Ground cover')
    for i in range(920):
        x,y=rand(-6.1,-1.18),rand(-.23,6.14)
        bed=.67+.152*sin(3*x+.6*y)+.17*cos(y*2.72-x)
        h=rand(.215,.539)*bed
        bloom=(2 if x<-3.3 else 1) if bed>.82 and i%3==0 else 0
        tuft(Vector((x,y,3.252)),h,.225,32,bloom)
    tussock.flush('Sedum & catmint • planted roof')
    for i in range(84):
        x,d=rand(-11,11),rand(-39,-28)
        if abs(x-walk(d))<2: continue
        tuft(ground(x,d,-.1),rand(.63,1.47),1.06,111,1 if i%3 else 2)
    grasses=tussock.flush('Wind • foreground oat grass')
    # Animate just the blade tips. The same wind phase at every lighting stop
    # keeps corresponding pixels registered when the app blends two exposures.
    grasses.shape_key_add(name='Still')
    wave=grasses.shape_key_add(name='Breeze')
    for v in wave.data:
        x,y,z=v.co
        h=z-soil(x*C-y*S,x*S+y*C)
        v.co += xyz(max(0,h)*.105*sin(x*.77+y*.38),0,0)
    wave.slider_min = -1
    wave.value = 0
    fc=wave.driver_add('value')
    fc.driver.expression='sin(2*pi*(frame-1)/48) * 0.66 + sin(2*pi*(frame-1)/24) * 0.27'

group('06  •  Potted trees')
leaves=Batch([foliage('Leaf '+h,h) for h in ('37512d','90a350','627c41','aab668','2e482a')])
if __name__ == '__main__':
    for x,y,z,h in [(2.99,-2.91,3.18,2.1),(1.46,1.11,3.18,2.33),(-.53,.64,3.18,1.73),
                    (7.35,.83,0,2.39),(-5.32,-1.17,0,1.22),(3.72,1.27,.85,.57)]:
        r=h*.142
        column(x,y,z,r*.78,r*1.81,'Travertine',r)
        column(x,y,z+r*1.816,r*.9,.015,'402e1e')
        p=Vector((x,y,z+r*1.8))
        rod(p,p+up*(h*.63),r*.074,'Bark',.009)
        for j in range(25):
            a=rand(0,2*pi)
            root=p+up*rand(.1,.55)*h
            q=root+Vector((cos(a)*r*1.45,sin(a)*r*1.45,h*.14))
            rod(root,q,.012,'Bark',.004,6)
            for k in range(28):
                b=rand(0,2*pi)
                v=Vector((cos(b),sin(b),rand(-.5,1.2)))
                m=q.lerp(root,rand(-.21,1))+v*r*.35
                leaves.leaf(m,m+v*r*.45,r*.09,b+1.57,choose([0,1,2,3,4]),r*.16)
    leaves.flush('Olive leaves')
group('07  •  Scots pine & birch')
needles=Batch([foliage('Needle '+h,h) for h in ('183222','234130','394f31','4f683b','6a8447','2a5041','33563c','61814e')]+['Bark'])


def pine(p,h,spread=1,hero=False):
    rod(p,p+up*h,.0096*h,'Bark',.0016*h,14)
    # Long bare bole and irregular whorls of bent boughs, with upright shoots.
    depth=.54 if hero else .81
    n=85 if hero else 47
    for i in range(n):
        f=(i+rand(.03,.96))/n
        angle=i*2.395+rand(-.42,.42)
        vec=Vector((cos(angle),sin(angle),0))
        lateral=Vector((-sin(angle),cos(angle),0))
        origin=p+up*h*(1-depth*f)
        size=h*spread*(.022+.164*f**.68)*rand(.55,1.27)
        bend=rand(-.31,.12)+.44*(1-f)
        joint=origin+vec*size*.51+up*(bend-.16)*size*.54
        tip=origin+vec*size+up*(bend+.056)*size
        if hero or i%6==0:
            rod(origin,joint,size*.021,'Bark',size*.013,6)
            rod(joint,tip,size*.013,'Bark',size*.004,5)
        else:
            # Two narrow tapered segments instead of a brown sheet spanning
            # the whole arc of the bough. Thickness scales with tree height.
            w=up*(.0033*h)
            needles.face([origin-w,joint-w*.6,joint+w*.6,origin+w],8)
            needles.face([joint-w*.6,tip,joint+w*.6],8)
        count=21 if hero else 10
        length=h*(.0305 if hero else .047)
        for j in range(count):
            s=rand(.22 if hero else .27,1.02)
            seed = origin.lerp(joint,2*s) if s<.5 else joint.lerp(tip,2*s-1)
            branch = vec*rand(.08,.18)+lateral*rand(-.36,.36)*sqrt(1.025-s)
            bud = seed+branch*size+up*rand(-.15,.52)*length
            if hero:
                needles.face([seed-up*.012,bud,seed+up*.012],8)
            else:
                # Dark undergrowth connects the sprays into a single canopy.
                needles.leaf(seed,bud+up*.31*length,length*.37,angle+1.57,
                             1 if j%3 else 5,length*.13)
            for k in range(9 if hero else 4):
                start = seed.lerp(bud,rand(.35,1.1))
                a=rand(0,2*pi)
                w=Vector((cos(a),sin(a),rand(-.06,1.16)))+vec*.35
                end=start+w*length*rand(.26,.71)
                shade=choose([0,1,2,2,3,4,5,6,7])
                width=length*rand(.11,.28)
                needles.leaf(start,end,width*(.63 if hero else 1.15),a+1.57,shade,length*.1)
                if hero:
                    for l in range(3):
                        u=rand(0,6.28)
                        t=start.lerp(end,rand(.12,.96))
                        needles.leaf(t, t+Vector((cos(u),sin(u),rand(-.17,1.18)))*length*.32,
                                     length*.026,u+1.57,shade,length*.022)
        if len(needles.vs)>240000: needles.flush('Crown clusters')


def birch_spray(seed,bud,h):
    # Attach alternating leaf pairs to a dozen pendulous twigs. Keep six
    # samples per twig so subsequent branches retain their seeded positions.
    def sample():
        return rand(0,2*pi),rand(0.,1.),rand(-1,1),rand(0.,1.),choose([0,1,2,3,4])
    for k in range(12):
        seeds=[sample() for _ in range(6)]
        angle,dist,tilt,size,_=seeds[0]
        root=seed.lerp(bud,(k+dist)/12)
        side=Vector((cos(angle),sin(angle),tilt*.64))
        span=side*h*(.025+.039*size)
        elbow=root+span*.46+up*h*.004
        tip=root+span-up*h*(.012+.031*dist)
        thick=(tip-root).cross(xyz(0,1,-.17)).normalized()*(.00064*h)
        leaves.face([root-thick,elbow-thick*.71,elbow+thick*.71,root+thick],4)
        leaves.face([elbow-thick*.71,tip,elbow+thick*.71],4)
        pairs=4 if h<7 else 6 if h<10 else 8
        for j in range(pairs*2):
            turn,at,lift,scale,shade=seeds[j%6]
            t=.065+.931*(j+at)/(pairs*2)
            start=root.lerp(elbow,t*2) if t<.5 else elbow.lerp(tip,t*2-1)
            a=angle+(1 if j%2 else -1)*(.56+.204*turn)+.116*j
            length=min(.218,h*.0225)*(.678+.578*scale)
            axis=Vector((cos(a),sin(a),lift-.55)).normalized()*length
            across=Vector((-sin(a),cos(a),.62*tilt))*length*.342
            if h<7:
                leaves.leaf(start,start+axis,length*.388,a+pi/2,shade,length*.186)
            else:
                shoulder=start+axis*.194+up*.129*length
                mid=start+axis*.413+up*.187*length
                q=start+axis*.692+up*.117*length
                leaves.face([start,shoulder-.714*across,mid-across,q-.684*across,
                             start+axis,q+.639*across,mid+across,shoulder+.69*across],shade)


def birch(p,h,spread=1):
    for i in range(3):
        az=2*pi*i/3
        v=Vector((cos(az),sin(az),0))
        peak=p+up*h*rand(.67,1.02)+v*h*.09*spread
        rod(p,peak,.011*h,'c6b8a5',h*.001)
        if h>2.7:
            state=rng.getstate()
            for k in range(4):
                angle=az+2.39*k+.574
                foot=p.lerp(peak,.817+.053*k)
                tip=peak+Vector((cos(angle)*.043,sin(angle)*.043,.025*k-.063))*h
                rod(foot,tip,.00175*h,'Bark',.002,5)
                birch_spray(foot,tip,h)
            rng.setstate(state)
        for j in range(22):
            a=j*2.39
            side=Vector((cos(a),sin(a),0))
            f=rand(.26,.93)
            seed=p.lerp(peak,f)
            bud=seed+side*spread*h*.165*(1.22-f)+up*h*.13
            rod(seed,bud,min(.018,h*.003),'Bark',.002,5)
            if h>2.7:
                birch_spray(seed,bud,h)
                continue
            for k in range(72):
                phi=rand(0,2*pi)
                t=bud.lerp(seed,rand(-.16,.85))
                u=Vector((cos(phi),sin(phi),rand(-1,1)))
                t=t+u*h*rand(.003,.045)
                q=t+u*h*.024-up*h*(.009+.005*cos(a))
                leaves.leaf(t,q,.0068*h,phi+1.57,choose([0,1,2,3,4]),h*.007)


if __name__ == '__main__':
    rng.seed(1837)
    # Higher rows farther back; taper the tops below the price and keep the ridge visible.
    for i in range(58):
        x,d=rand(-13,13),rand(11.4,20)
        pine(ground(x,d),rand(2.25,5.17)-.11*(d-12),1.29)
    for x,d,h in [(-8.1,7.4,6.54),(-6.4,10,6.8),(-5.3,7.2,7.78),(-3.9,9.13,6.63),
                  (-1.9,10,5.72),(6.77,10.9,5.8),(8.7,9.7,5.71),(10.4,9,7.7),
                  (-8.3,2.76,5.66),(-10.6,6.2,7.1)]:
        pine(ground(x,d),h,1.29)
    for x,d,h in [(-6.94,5.99,8.51),(-8.68,1,5.39),(9.93,7.98,7.79),(-8.81,-4.9,3.14),
                  (-5.18,-10.75,2.26),(9.77,-9.41,5.74)]:
        birch(ground(x,d),h)
    for x,d,h in [(-9.04,-3.22,15.21),(11.98,1,14.15),(-11.22,2,12.51)]:
        pine(ground(x,d),h,.98,True)
    leaves.flush('Birch canopy')
    needles.flush('Pine foliage')
    # Warm pools rather than a uniformly lit facade.
    for x,y,z in [(-4.2,-.26,2.82),(-1.13,-.29,5.94),(.61,-.47,5.94),(7.8,-.49,5.94),
                  (1.4,-.23,2.74),(6.95,-.61,2.74)]:
        lamp('Soffit spot',(x,y,z),22,.44,'ffb660',(x+.14,y+.17,z-2.23))
    for x,d in [(-6.67,-10.7),(-8.8,-5.55),(8.36,.55),(6.56,-14.27),(-4,-25)]:
        p=ground(x,d,.28)
        lamp('Landscape light',p,21,.31,'ffcd86',p+xyz(.51,1.48,1.75))

    # Understorey and foundation planting help anchor the side wing in the meadow.
    rng.seed(348)
    for x,d,h in [(-10,5.2,6.3),(-8.5,6.4,7.12),(-6.2,8,6.8),(-3.3,10,6.27),(-.8,12,5.28),
                  (1.7,11,5.8),(9,9.9,5.44),(10.1,9.11,7.26),(-9.67,-6.9,3.14)]:
        birch(ground(x,d),h,1.4)
    leaves.flush('Woodland fringe')
    for i in range(55):
        x,d=rand(-14,14),rand(12,21)
        pine(ground(x,d),rand(3.25,6.57)-.14*(d-12),1.5)
    # A low screen of firs separates the house from the distant white
    # masts. Keep the crowns clear of the blades throughout a full turn.
    forest_state=rng.getstate()
    for x,d,h in [(7.727,17,5.566),(8.424,18.36,5.621),(8.872,16.8,5.714),(9.614,17.7,5.863),
                  (6.337,16.431,5.844),(6.852,17.922,6.184),(7.167,16.71,5.961)]:
        pine(ground(x,d),h,1.26)
    rng.setstate(forest_state)
    needles.flush('Woodland behind the house')
    for x0,d0 in [(-8.23,-3.09),(-8.25,-8.47),(-9.1,-9),(-7.74,-10.76),(9.59,4.3),(8.4,5.83),
                  (9.12,1.2),(-5.46,-9.21),(-2,-9.15),(8.642,-5.812)]:
        for j in range(12):
            x,d=x0+rand(-1.3,1.3),d0+rand(-1.05,1.05)
            p=ground(x,d)
            if -6.22<p.x<10 and -3.2<p.y<6.2: continue
            tuft(p,rand(.38,.87),.75,127,choose([0,0,2,2,1]))
        for j in range(18):
            x,d=x0+rand(-1.9,1.9),d0+rand(-.5,.5)
            p=ground(x,d)
            if -6.22<p.x<10 and -3.2<p.y<6.2: continue
            for k in range(94):
                a=rand(0,6.28)
                m=p+Vector((rand(-.6,.6),rand(-.6,.6),rand(.22,.87)))
                leaves.leaf(m,m+Vector((cos(a)*.23,sin(a)*.23,rand(.06,.21))),.048,a+1.57,choose([0,1,2,2,4]),.061)
    # Low drifts of herbs wrap the edge where the terrace meets the lawn.
    for j in range(164):
        x,y=rand(-7.51,-6.12),rand(-3.18,.21)
        tuft(Vector((x,y,-.21)),rand(.31,.64),.3,55,choose([0,0,1,2]))
    for center_x,d in [(-6.24,-12.51),(-.16,-9.67),(5.22,-14.55),
                       (-6.28,-28.6),(7.92,-31.41),(-1.18,-35.34)]:
        for j in range(40):
            x,y=center_x+rand(-1.12,1.12),d+rand(-1.12,1.12)
            if path_section(x,y)[1]<1.6: continue
            tuft(ground(x,y,-.068),rand(.43,.86),.57,48,1 if j%4==0 else 2)
    # Two low beds by the landing, leaving the stone cap clear.
    for side in (-1,1):
        for k in range(33):
            p=tread(bend_start-rand(.74,3.57),side*rand(1.74,2.33),0)
            x,d=p.x*C-p.y*S,p.x*S+p.y*C
            if d<wall(x)-.66:
                tuft(ground(x,d,-.07),rand(.26,.54),.32,52,2 if k%5 else 1)
    # Low drifts soften the base of the retaining wall and the birch trunks.
    for i in range(110):
        x=rand(-6.68,1.37)
        d=rand(-4.24,-3.91)+.12*cos(x*2.37)
        tuft(ground(x*C-d*S,x*S+d*C,-.067),rand(.16,.39),.277,31,1 if i%4==0 else 0)
    for i in range(34):
        tuft(ground(9.77+rand(-.76,.52),-9.41+rand(-.79,.23),-.05),
             rand(.34,.71),.45,46,1 if i%5==1 else 0)
    leaves.flush('Boxwood')
    tussock.flush('Heather')
    for i in range(30):
        x=-9.93+i*.117
        rock(ground(x,wall(x)+.05,.12),(.41,.51,rand(.27,.63)))

if 'wide' in args:
    sc['wide'] = True
    sc.render.resolution_x = round(height * wide_extent / 30.72)
    sc.render.resolution_y = height
    out = out / 'wide'
    out.mkdir(exist_ok=True,parents=True)

if __name__ == '__main__':
    # Carry the forest floor to the edge of the open lens, including the
    # narrow strips of meadow beside the house in the portrait view.
    group('12  •  Forest edge')
    wide_view='wide' in args
    forest_edge=23.6 if wide_view else 15.2
    for side in [-1,1]:
        for i in range(82 if wide_view else 17):
            x,d=rand(12.36,forest_edge)*side,rand(-16,18)
            pine(ground(x,d),rand(4.4,10.5),1.23)
            r=rand(.45,1.38)
            rock(ground(x,d),(r,1.16*r,r))
        for i in range(1090 if wide_view else 339):
            x,d=rand(10.45,forest_edge)*side,rand(-38,-2)
            tuft(ground(x,d,-.05),rand(.28,.79),.54,39,choose([0,0,0,1,2]))
        for i in range(16600 if wide_view else 5310):
            x,d=rand(10.45,forest_edge)*side,rand(-36,-1)
            p=ground(x,d,-.036)
            a=rand(0,6.28)
            h=rand(.08,.32)
            tussock.leaf(p,p+Vector((.12*cos(a),.12*sin(a),h)),.021,a+1.57,choose([0,1,1,2,3]),.049)
    needles.flush('Pine foliage')
    tussock.flush('Heather')

group('08  •  Hazy ridgelines')
# A graduated sky and receding strata of forest, painted by emission ramps so
# the aerial perspective can be controlled independently of the near sun.
palettes = {
    'dawn': ['7783e4','d6badb','ffb475','ffc28c','c38e99','95798a','645568','434453','283f43'],
    'day': ['3978cf','9cc6fc','f7eee7','d1ecff','a2b9db','859dbb','557e91','416a6b','214746'],
    'evening': ['3366ed','b0bef9','ffb47a','ffdab9','dcabb5','ab91a6','76738a','545868','36494f'],
    'dusk': ['273e9d','7365b7','ffa16a','fd927a','ae6f91','735e94','464c78','2a3858','18283b'],
    'night': ['060f2b','193966','535290','8570a1','464982','2d4076','263863','192952','0f1931']
}


# The long axis of each sky bank follows the local horizon. The city palette
# keeps the same five lighting stops while varying the low sky and cloud cover.
if city_view:
    upper_sky, horizon_tint, cirrus_tint, strands, cloud_amount = sky_plan.evening
    palettes['night'][1:4] = sky_plan.night


def cirrus(nt, generated, elevation, sky):
    # A thin bank of lit vapour near the horizon. The same pattern stays in
    # register while the sun and cloud colours change throughout the day.
    stretch=nt.nodes.new('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(5.,0,strands) if city_view else (4.4,0,14.8)
    nt.links.new(generated,stretch.inputs[0])
    cloud=nt.nodes.new('ShaderNodeTexNoise')
    cloud.noise_dimensions='4D'
    cloud.inputs['W'].default_value=seed/4.7
    cloud.inputs['Scale'].default_value=1.34
    cloud.inputs['Detail'].default_value=5
    cloud.inputs['Roughness'].default_value=.55
    cloud.inputs['Distortion'].default_value=.36
    nt.links.new(stretch.outputs[0],cloud.inputs['Vector'])
    edge=nt.nodes.new('ShaderNodeValToRGB')
    edge.color_ramp.interpolation='EASE'
    a,b=edge.color_ramp.elements
    a.position,b.position=(.492,.634) if city_view else (.465,.672)
    nt.links.new(cloud.outputs[0],edge.inputs[0])
    band=nt.nodes.new('ShaderNodeValToRGB')
    band.color_ramp.interpolation='EASE'
    points=band.color_ramp.elements
    points[0].color=(.1,.1,.1,1)
    points[1].color=(0,0,0,1)
    layers = [(.22,.46),(.39,1.),(.54,.49),(.72,0)] if city_view else [
        (.18,.71),(.35,1.),(.56,.15),(.72,0)]
    for t,v in layers:
        points.new(t).color=(v,v,v,1)
    nt.links.new(elevation,band.inputs[0])
    density=nt.nodes.new('ShaderNodeMath')
    density.operation='MULTIPLY'
    nt.links.new(band.outputs[0],density.inputs[0])
    nt.links.new(edge.outputs[0],density.inputs[1])
    clouded=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(sky,clouded.inputs[1])
    opacity=nt.nodes.new('ShaderNodeMath')
    opacity.operation='MULTIPLY'
    nt.links.new(density.outputs[0],opacity.inputs[0])
    nt.links.new(opacity.outputs[0],clouded.inputs[0])
    for f,phase in moments:
        hue,power,amount={
            'night':('899bbd',.34,.18), 'dawn':('ffd1ac',2.,.32),
            'day':('fff6ed',2.65,.52), 'evening':('ffd2b3',2.53,.37),
            'dusk':('f3a393',1.13,.36)
        }[phase]
        if city_view and phase=='evening':
            hue,power,amount=cirrus_tint,2.35,cloud_amount
        elif city_view and phase=='night':
            hue,power,amount=palettes[phase][3],.41,cloud_amount*.51
        key(clouded.inputs[2],'default_value',color(hue,power),f)
        key(opacity.inputs[1],'default_value',amount,f)
    return clouded.outputs[0]


def atmosphere(name, stops, strength=1):
    mat=surface(name,'ffffff')
    nt=mat.node_tree
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    el=ramp.color_ramp.elements
    ramp.color_ramp.interpolation='EASE'
    el[0].position,el[1].position=0,1
    for p, index in stops:
        if p not in (0,1):
            el.new(p)
    for frame, phase in moments:
        for stop, (p,index) in zip(el,stops):
            key(stop, 'color', color(palettes[phase][index],strength),frame)
    coords = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords.outputs['Generated'],sep.inputs[0])
    nt.links.new(sep.outputs['Z'],ramp.inputs[0])
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(ramp.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    if name=='Sky gradient':
        delta=nt.nodes.new('ShaderNodeVectorMath')
        delta.operation='SUBTRACT'
        nt.links.new(coords.outputs['Generated'],delta.inputs[0])
        for f,phase in moments:
            sx,sz = solar_position(phase)
            key(delta.inputs[1],'default_value',(.5+sx/sky_width,0,(sz-4)/(sky_top-4)),f)
        scale=nt.nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1.89*sky_width/36,0,1.19*(sky_top-4)/24)
        nt.links.new(delta.outputs[0],scale.inputs[0])
        size=nt.nodes.new('ShaderNodeVectorMath')
        size.operation='LENGTH'
        nt.links.new(scale.outputs[0],size.inputs[0])
        haze=nt.nodes.new('ShaderNodeValToRGB')
        stops=haze.color_ramp.elements
        stops[1].position=.53
        stops[1].color=(0,0,0,1)
        mid=stops.new(.098)
        if city_view:
            # Several scattering distances soften the edge of the solar halo.
            inner=stops.new(.043)
            outer=stops.new(.23)
        haze.color_ramp.interpolation='B_SPLINE' if city_view else 'EASE'
        for f,phase in moments:
            v={'dawn':3.5,'day':.31,'evening':6.15,'dusk':1.05,'night':.014}[phase]
            key(stops[0],'color',color('ffcb99',v),f)
            key(mid,'color',color('ffab79',v*.162),f)
            if city_view:
                key(inner,'color',color('ffba8c',v*.36),f)
                key(outer,'color',color('ff9973',v*.047),f)
        nt.links.new(size.outputs['Value'],haze.inputs[0])
        add=nt.nodes.new('ShaderNodeVectorMath')
        add.operation='ADD'
        nt.links.new(haze.outputs[0],add.inputs[0])
        nt.links.new(cirrus(nt,coords.outputs['Generated'],sep.outputs['Z'],ramp.outputs[0]),add.inputs[1])
        nt.links.new(add.outputs[0],em.inputs[0])
    elif name.startswith('Range '):
        # Lit folds and tree cover are encoded on the ridgeline mesh. The
        # vertical emission ramp supplies cooler peaks and valley mist.
        attr=nt.nodes.new('ShaderNodeAttribute')
        attr.attribute_name='Hillside light'
        detail=nt.nodes.new('ShaderNodeVectorMath')
        detail.operation='SCALE'
        nt.links.new(ramp.outputs[0],detail.inputs[0])
        nt.links.new(attr.outputs['Fac'],detail.inputs['Scale'])
        nt.links.new(detail.outputs[0],em.inputs[0])
    return mat


def back(x,z,d):
    """Intersect an artwork ray with an upright backdrop at world depth d."""
    if site == 'copenhagen':
        # The harbour has its own sky rig with an animated sun.
        return xyz(x,d,(z-d*sin(pitch))/cos(pitch))
    y = z - 3.76*cos(pitch) - lift
    scale = (d + focus*cos(pitch) + lift*sin(pitch)) / (focus*cos(pitch) - y*sin(pitch))
    return xyz(x*scale,d,(y*scale+3.76*cos(pitch)+lift-d*sin(pitch))/cos(pitch))


def aim_camera(eye, downward_degrees, sky_distance=500):
    """Re-aim a landmark view while retaining the sky's position in the frame."""
    before = Matrix.LocRotScale(camera.location, camera.rotation_euler, None)
    angle = radians(downward_degrees)
    camera.location = eye
    camera.rotation_euler = xyz(0,cos(angle),-sin(angle)).to_track_quat('-Z','Y').to_euler()
    after = Matrix.LocRotScale(camera.location, camera.rotation_euler, None)
    rig = obj('Sun and sky', None)
    rig.matrix_world = after @ Matrix.Scale(sky_distance/(focus+84),4) @ before.inverted()
    for layer in ('Sky','Afterglow'):
        sc.objects[layer].parent = rig


def rotor_blades(index,hub,r,axis,lateral):
    # A twisted elliptical section, matching the instanced airfoils on Android.
    segments = 32 if r > 2 else 16
    for blade in range(3):
        angle = .31 + 1.06*index + blade*2*pi/3
        def airfoil(j, side):
            t, theta = j/segments, side*pi/6
            chord = min(.015+.148*t,.049*(1-t)+.004)
            twist = .60*(1-t)**2+.045
            u = chord*cos(theta)
            v = chord*sin(theta)*(.13+.71*(1-t)**10)
            q = u*cos(twist)-v*sin(twist)+.046*t*t
            dz = u*sin(twist)+v*cos(twist)+.045*t*t+.01
            dx = cos(angle)*q-sin(angle)*t
            dy = sin(angle)*q+cos(angle)*t
            return hub+(lateral*dx + up*dy-axis*dz)*r
        blade_mesh = grid_mesh('Rotor blade',segments,12,airfoil,['Rotor enamel','Rescue orange'])
        tip = round(segments*.95)
        for face in blade_mesh.data.polygons[12*tip:]:
            face.material_index = 1


def far_mesh(name,vs,fs,m):
    ob = mesh(name,vs,fs,m)
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_glossy = False
    return ob


palettes['evening'][:3] = [sky_tint, 'b6c7e8', 'ffb480']
if site=='gas':
    palettes['day'][:4] = ['2375bc','65b5e1','b6def1','d4f0f9']
    palettes['evening'][1:4] = ['81b8de','ffba83','ffdc9c']
if city_view:
    palettes['evening'][1:4] = [upper_sky,horizon_tint,'ffce8e']
horizon = random.Random(seed)


def ridge(x, layer):
    a = seed + layer * 4.76
    undulation = sum(sin(x * freq + a * (k+1)) * amp for k, (freq,amp) in
                     enumerate(((.32,.72),(.86,.31),(1.84,.117),(4.5,.063),(10,.032),(23,.017),(63,.009))))
    shoulder = {
        'alpine': .56 * abs(sin(.48*x+a)) + .061*x,
        'hydro': .013*x*x - .45,
        'wind': .47*cos(.24*x-1.4) - .07*x,
        'beacon': .052*x,
        'city': .3*sin(.5*x+a),
        'oil': .1*sin(.9*x+a),
        'nuclear': .38*cos(.53*x-1.8),
        'coal': .035*x,
    }.get(site, 0)
    return summit-spacing*layer+relief*(undulation+shoulder)


def solar_position(phase):
    x = sunrise if phase == 'dawn' else sunset
    return x, ridge(x,0)+.12


edge=sky_width/2
far_mesh('Sky', [back(x,z,84) for x,z in [(-edge,4),(edge,4),(edge,sky_top),(-edge,sky_top)]],
         [(0,1,2,3)],atmosphere('Sky gradient',[(0,3),(.245,2),(.54,1),(1,0)],1.38))
radius = .315 if site == 'copenhagen' else .315*(1+79/(focus*cos(pitch)))
disc = far_mesh('Afterglow',[xyz(radius*cos(i*pi/32),0,radius*sin(i*pi/32)/cos(pitch)) for i in range(64)],
                [tuple(range(64))],surface('Solar limb','fff1cb',glow=15))
for f, phase in moments:
    x,z = solar_position(phase)
    key(disc,'location',back(x,z if phase in ('dawn','evening') else -12,79),f)

def foothills(layer):
    # Draw each slope as one continuous ribbon. Per-vertex shading replaces
    # thousands of overlapping triangular tree cards and hard white snow chips.
    d = 71-layer*8
    z0 = summit-spacing*layer
    spacing_x = .018
    # The last tab can see beyond the cape or around the corner house.
    extent = 26 if wide_horizon else 22
    count = round(2*extent/spacing_x)+1
    vs,fs,brightness=[],[],[]
    profile=[ridge(i*spacing_x-extent,layer) for i in range(count)]
    def elevation(i):
        return profile[max(0,min(count-1,i))]
    snow=layer==0 and site in ('alpine','hydro','wind')
    dist=layer*.25
    # Focus the detail along the skyline. Let it dissolve into the lower valley.
    levels=(0,.018,.06,.135,.26,.49,.83,1.4,2.25,3.45,6.1,9)
    for i,peak in enumerate(profile):
        x=i*spacing_x-extent
        aspect=(elevation(i-14)-elevation(i+14))*1.24+(elevation(i-3)-elevation(i+3))*2.3
        sun_face=max(-.9,min(1,aspect if sunset>0 else -aspect))
        grove=.54+.21*sin(3.17*x+seed)+.19*sin(9.35*x)+.06*sin(21*x)
        tree_height=0
        cover=0
        if layer and site!='oil':
            # A few taller treetops above a connected understorey.
            cover=grove*(.43+.57*horizon.random())
            tree_height=(.064+.42*dist)*cover
        offset=i*len(levels)
        for k,t in enumerate(levels):
            z=peak+tree_height-t*(1+.18*sin(x*2.58+seed))
            if k==len(levels)-1: z=z0-10
            # Let gullies cant with the slope. Vertical columns of constant
            # colour looked like scratches all the way down the far ridge.
            drift=(.17+.32*sin(.63*x+seed))*min(2.3,t)
            vs.append(back(x+drift,z,d))
            if k and i:
                a=offset+k
                fs.append((a-len(levels)-1,a-1,a,a-len(levels)))
            face=1+(.127*sun_face+.047*cos(4.3*x+t*4.35+seed))*exp(-t*.93)
            if layer:
                face-=cover*(.14+dist*.18)*exp(-t*1.84)
                face+=.056*dist*sin(x*2.8+.9*t)*exp(-t*.5)
            if snow:
                # Broken drifts stay on the upper shoulders facing the sun.
                shelf=(elevation(i-8)-elevation(i+8))
                width=min(.49,max(0,peak-summit-.24)*(.145+max(0,shelf)*.48))
                width*=.79+.17*sin(9.7*x+6*t)+.04*sin(29.4*x+seed)
                face+=.81*min(1,max(0,(width-.018-t)*13))
            brightness.append(face)
    tone=atmosphere('Range %d'%layer,[(0,3+layer),(1,4+layer)],1.04)
    bank=far_mesh('Valley %d'%layer,vs,fs,tone)
    values=bank.data.attributes.new('Hillside light','FLOAT','POINT')
    values.data.foreach_set('value',brightness)


if spacing:
    for layer in range(1 if site=='oil' else 5):
        foothills(layer)


if __name__ == '__main__':
    # Let the terrace fit between the trees without moving the ridge turbines.
    distance,elevation=128.,10.
    angle=radians(elevation)
    aim_camera(xyz(.37,-distance*cos(angle),3.75+distance*sin(angle)),elevation,520)
    # Keep the mountains and sky on their original rays, beyond the pasture.
    backdrop=sc.objects['Sun and sky']
    backdrop.name='Alpine horizon'
    for layer in range(5):
        sc.objects[f'Valley {layer}'].parent=backdrop

    group('10  •  Ridge turbines')
    surface('Ridge enamel','ced9e9',.48,.03,glow=.047)
    surface('Rotor enamel','d5dfe8',.38,.09)
    surface('Rescue orange','d7714b',.38,.09)
    table = art('alpine')/'turbines.csv'
    turbines=[tuple(map(float,row.split(','))) for row in table.read_text().splitlines()]
    # The meadow descends into a wooded valley. Ease off the smaller
    # undulations at the two level plinths on the far side of the slope.
    surface('Valley meadow','405849',.86,texture=('203638',(.17,.12,.37),.055))
    def slope(x,d):
        t=d-21
        clear=min(math.hypot(x-u,d-v) for u,v,_,_ in turbines)
        relief=.76*sin(.23*x+.142*t)+1.23*sin(.129*x-.073*t)+.38*cos(.49*x-.28*t)
        return soil(x,21)-.134*t+min(1,t/18)*min(1,max(0,clear-3)*.1)*relief

    def hillside(i,j):
        d=21+j*1.75
        x=(i/140-1)*(meadow_half_width+.187*(d-21))
        return xyz(x,d,slope(x,d))

    grid_mesh('Alpine pasture',280,130,hillside,'Valley meadow')
    # Stands of distant conifers give the slope a broken silhouette.
    grove=random.Random(821)
    evergreens=Batch(['Needle 183222','Needle 234130','Needle 2a5041','Needle 33563c','Bark'])
    for _ in range(72):
        d=grove.uniform(32,240)
        x=grove.uniform(-1,1)*(15+.187*(d-21))
        for _ in range(11):
            a,b=x+grove.uniform(-6,6),d+grove.uniform(-6,6)
            if any(math.hypot(a-u,b-v)<5 for u,v,_,_ in turbines):
                continue
            p=xyz(a,b,slope(a,b)-.22)
            h=grove.uniform(2.23,4.84)
            shade=grove.choice((0,1,2))
            for j in range(3):
                w=xyz(cos(j*pi/3),sin(j*pi/3),0)*h
                evergreens.face([p-w*.018,p+w*.018,p+up*h],4)
                root=p+up*h*.196
                evergreens.face([root-w*.097,root+w*.097,p+up*h],shade)
            # Irregular whorls break up the silhouette against the mist.
            for j in range(27):
                t=j/27
                u=xyz(cos(j*2.4),sin(j*2.4),0)
                branch=p+up*h*(.212+.746*t)
                reach=h*(.223-.181*t)*grove.uniform(.76,1.174)
                rim=branch+(u-up*.142)*reach
                side=up.cross(u)*reach*.563
                crest=branch+up*reach*.764
                evergreens.face([branch-side,branch+side,rim],shade)
                evergreens.face([branch-side,rim,crest],shade)
                evergreens.face([rim,branch+side,crest],shade+1)
    evergreens.flush('Mountain firs')
    for i,(x,d,z,r) in enumerate(turbines):
        hub=xyz(x,d,z)
        axis,lateral=xyz(.588,.809,0),xyz(.809,-.588,0)
        overhead=hub+axis*.147*r
        foot=overhead-up*2.95*r
        rod(foot-up*.57,foot+up*.16,.147*r,'Granite',n=24)
        rod(foot,overhead,.061*r,'Ridge enamel',.033*r,24)
        box(overhead,(.12*r,.258*r,.106*r),'Ridge enamel',.022*r,math.atan2(lateral.y,lateral.x))
        ball(hub,(.059*r,)*3,'Ridge enamel')
        rotor_blades(i,hub,r,axis,lateral)
    # The kits and the scripts that run after this one import these helpers.
    # Hand them this scene instead of letting them build a second one.
    import runpy
    import types
    shared=types.ModuleType('hillside')
    shared.__dict__.update(globals())
    sys.modules['hillside']=shared
    distance_art=Path(__file__).with_name('scene_alpine.py')
    if distance_art.is_file():
        runpy.run_path(str(distance_art),init_globals=globals())
    sc.frame_set(frames['evening'])
    sc.render.filepath = '//evening.png'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
    if 'save' in args:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Hillside.blend'),compress=True)
    for name in args[2:]:
        if name not in frames:
            continue
        sc.frame_set(frames[name])
        # Match the grass pose across the five color plates.
        fc.mute = True
        wave.value = 0.0
        sc.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
