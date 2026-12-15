"""Flux hillside. Run in Blender 5.2 from the project root.
blender -b -t 6 --factory-startup -P tools/hillside.py -- 2096 56 save dawn day evening dusk night
The native scene, lighting timeline and camera renders go to build/hillside.
Generate the mobile scene with tools/export_hillside.py and tools/pack_hillside.ps1.
"""
import math
import random
import sys
from pathlib import Path
from math import cos, sin, pi, exp, radians, sqrt, atan2
import bpy
from mathutils import Vector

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
sc.cycles.transparent_max_bounces = 12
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
if 'OPTIX' in {d[0] for d in cycles.get_device_types(bpy.context)}:
    cycles.compute_device_type = 'OPTIX'
    cycles.refresh_devices()
    for device in cycles.devices:
        device.use = device.type == 'OPTIX'
        if device.use:
            sc.cycles.device = 'GPU'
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
camera = obj('Portrait • solar terrace', bpy.data.cameras.new('Architectural elevation'))
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 44.7
camera.data.clip_end = 400
camera.location = center + xyz(0, -110*cos(pitch), 110*sin(pitch))
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = camera
sun = obj('Sun • daily arc', bpy.data.lights.new('Solar light', 'SUN'))
sun.data.angle = radians(2.25)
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


# Direction, direct sunlight, sky fill, interior dimmer.
lighting = {
    'dawn': ((-1, -.4, .30), 'ffb580', 3.9, 'b2bde6', .68, .68),
    'day': ((.7, -.82, 1.22), 'fff1d7', 6.2, 'c5e0ff', 1.04, .18),
    'evening': ((1, -.35, .36), 'ffbf81', 7.6, 'c8d7ff', .67, .84),
    'dusk': ((.8, -.3, .21), 'ff916f', .58, '9fafff', .37, 1.15),
    'night': ((-.9, -.35, .75), 'abbfff', .61, '708ae7', .235, 1.25)
}
previous = None
for frame, name in moments:
    direction, tint, power, sky, fill, dim = lighting[name]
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
        noise.inputs['Detail'].default_value = 5
        noise.inputs['Roughness'].default_value = .7
        nt.links.new(mult.outputs[0], noise.inputs[0])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        a,b = ramp.color_ramp.elements
        a.position, b.position = .25, .72
        a.color, b.color = color(shade), color(tone)
        nt.links.new(noise.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bs.inputs['Base Color'])
        normal = nt.nodes.new('ShaderNodeBump')
        normal.inputs['Strength'].default_value = .38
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
    box((-3.52,2.98,3.245),(5.31,6.48,.08),'494832',.015)
    # Broad floating eaves with an oak soffit and a thin fascia.
    box((4.28,2.98,6.145),(11.87,7.59,.11),oak)
    box((4.28,2.98,6.36),(11.94,7.67,.33),stone,.032)
    box((4.28,2.98,6.535),(11.56,7.35,.04),'354252')
    group('03  •  Roof photovoltaic array')
    for i in range(6):
        for j in range(6):
            x,y = -1.32 + .93 + 1.866*i, -.43 + .554 + 1.13*j
            box((x,y,6.628),(1.842,1.106,.068),'Aluminium',.006)
            box((x,y,6.667),(1.79,1.06,.019),'PV cells',.002)
            for k in range(1,10):
                box((x-.894+k*.179,y,6.678),(.014,1.053,.002),'93aed1',0)
            for k in range(1,6):
                box((x,y-.53+k*.177,6.678),(1.788,.014,.002),'93aed1',0)

    group('04  •  Terrace & joinery')
    box((4.92,-1.68,3.013),(8.91,3.68,.325),stone,.022)
    for k in range(32):
        box((4.92,-3.4+k*.108,3.179),(8.8,.101,.016),'Floor',.002)
    for a,b,count in [((.5,-3.44),(9.28,-3.44),7),((.5,0),(.5,-3.44),3),((9.28,-3.44),(9.28,0),3)]:
        a,b = Vector((*a,3.18)),Vector((*b,3.18))
        for j in range(count+1):
            p=a.lerp(b,j/count)
            rod(p,p+Vector((0,0,1.04)),.022,trim)
        for h in [.52,1.04]:
            rod(a+Vector((0,0,h)),b+Vector((0,0,h)),.022 if h==1.04 else .007,trim)
    for x in [2.43,8.65]:
        column(x,-3.23,-.06,.075,2.98,trim)
    box((1.8,-1.39,-.1),(15.7,3.28,.19),'Travertine')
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
surface('Meadow','899144',texture=('2c3814',(.87,.87,3),.085))
surface('Granite','afa597',texture=('464440',(4.1,4.1,4.1),.15))
surface('Gneiss','b5a08c',texture=('564b47',(3.6,3.6,4),.17))
surface('Lichen','828251',texture=('394128',(3.5,3.5,4),.12))
surface('Bark','90603f',texture=('35281a',(9,9,1.35),.06))


def wall(x):
    return min(3.22, S/C*x - 3.22/C)


def walk(d):
    return 2.56 + 2.4*sin(-d*.285+.44) + 1.63*sin(d*.414+.45)


def path_height(d):
    return -.17 - .32*max(0,-d-2.2)


def soil(x,d):
    t=wall(x)-d
    if t < 0:
        return -.14+.04*sin(d*1.5)*sin(x)
    z = -.88-t*.318 + .28*sin(x*.72+d*.26)+.2*cos(.4*d-.24*x)+.09*sin(x*2.2+d*.4)
    q = min(1,max(0,(abs(x-walk(d))-1.34)/2.5))
    if d>-.75: q=1
    return q*z + (1-q)*(path_height(d)-.24)


def ground(x,d,h=0):
    return xyz(x,d,soil(x,d)+h)


def grid_mesh(name, nx, ny, vertex, m):
    vs=[vertex(i,j) for i in range(nx+1) for j in range(ny+1)]
    s=ny+1
    fs=[(i*s+j,i*s+j+s,i*s+j+s+1,i*s+j+1) for i in range(nx) for j in range(ny)]
    return mesh(name,vs,fs,m,True)


if __name__ == '__main__':
    grid_mesh('Sloping meadow',220,340,lambda i,j:ground(i*.14-15.4,j*.2-47),'Meadow')
# Irregular mineral surfaces. Smooth normals over many displaced facets.
def rock(p,dims,wall_stone=False):
    r0=rand(1,5)
    def v(i,j):
        a=i*pi/10
        b=-pi/2+j*pi/12
        q = .32 if wall_stone else .78
        def edge(t):
            return math.copysign(abs(t)**q,t)
        f = 1+.063*sin(4*a+2*b+r0)+.032*cos(9*b+r0)+.027*cos(9*a-3*b)+rand(-.023,.023)
        return (dims[0]*edge(cos(a)*cos(b))*f, dims[1]*edge(sin(a)*cos(b))*f, dims[2]*edge(sin(b))*f)
    ob=grid_mesh('Fieldstone',20,12,v,choose(['Granite','Gneiss','Granite','Lichen' if not wall_stone else 'Travertine']))
    ob.location = p
    ob.rotation_euler.z=rand(-.07,.07) if wall_stone else rand(0,6)
    return ob


if __name__ == '__main__':
    for i in range(19):
        x=-6.82+i*.907
        if 1.50<x<4.32: continue
        for j in range(2):
            rock((x+.14*j,-3.22,-.758+j*.47),(.456,.41,rand(.247,.292)),True)
    for i in range(72):
        x,d=rand(-11,11),rand(-46,1.6)
        if d>wall(x)-1 or abs(x-walk(d))<2.6: continue
        r=rand(.15,1.2)
        rock(ground(x,d,-.12*r),(r,r*.84,r*rand(.42,.91)))
    for x,d,r in [(-8,-11,2.24),(-3.2,-31,1.73),(8,-21,1.87)]:
        rock(ground(x,d,-.31),(r,1.33*r,.73*r))
    # Sandstone paving. Treads follow an S-curve and step down towards camera.
    for i in range(58):
        d0=-.9-i*.66
        d1=d0-.624
        z=path_height((d0+d1)*.5)
        vs=[]
        for dz in [-.307,0]:
            for d in [d1,d0]:
                for sign in [-1,1]:
                    vs.append(xyz(walk(d)+sign*1.56,d,z+dz))
        ob=mesh('Garden step',vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],'Sandstone')
        bevel(ob,.014)
        if i%5==2:
            p=xyz(walk(d1),d1,z-.064)
            rod(p+xyz(-1.25,0,0),p+xyz(1.25,0,0),.016,'Strip')
            lamp('Step light',p+xyz(0,-.123,-.022),5.5,.72,target=p+xyz(0,-.63,-.52))


class Batch:
    def __init__(self, palette):
        self.vs, self.fs, self.ids = [], [], []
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

    def flush(self,name):
        if self.vs:
            ob=mesh(name,self.vs,self.fs,self.palette,False,self.ids)
            self.vs,self.fs,self.ids=[],[],[]
            return ob


def foliage(name,tone):
    m=surface(name,tone)
    nt=m.node_tree
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.29
    translucent=nt.nodes.new('ShaderNodeBsdfTranslucent')
    translucent.inputs[0].default_value=color(tone)
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(translucent.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return m


tussock = Batch([foliage('Blade '+h,h) for h in ('849342','344624','5e7034','c9bf6c','ffefb6','efb65e','b451a3','edadc4','8b4d99')])
up=Vector((0,0,1))
def tuft(p,h,r,count,flowers=0):
    for i in range(count):
        a=rand(0,pi*2)
        v=Vector((cos(a),sin(a),0))
        f=rand(.26,1)
        root=p+v*(r*f*.21)
        b=root+up*(h*(1.16-.74*f)*rand(.5,1.2))+v*(r*f)
        idx=choose([1,1,2,2,0,3])
        half=root.lerp(b,.55)+up*h*.26
        edge=Vector((-sin(a),cos(a),.15))*rand(.009,.022)*min(1,h*2)
        tussock.face([root-edge,root+edge,half+edge,half-edge],idx)
        tussock.face([half-edge,half+edge,b],idx)
        if flowers and i%4==0:
            tip=p+v*(f*r*.81)+up*(rand(.86,1.59)*h)
            mid=root.lerp(tip,.78)+up*.034
            side=Vector((cos(a*.5),sin(a*.5),0))
            tussock.face([root-side*.005,root+side*.005,mid+side*.004,mid-side*.004],2)
            k=choose([4,4,5]) if flowers==1 else choose([6,6,7,8])
            for j in range(3):
                tussock.leaf(mid,tip,rand(.012,.034)*min(1,h*1.5),a+j*pi/3,k,.018)


if __name__ == '__main__':
    for i in range(1040):
        x,d=rand(-11,11),rand(-47,3)
        if d>wall(x)-.25 or abs(x-walk(d))<1.76: continue
        h=rand(.18,.73)
        tuft(ground(x,d,-.07),h,h*rand(.87,1.24),115,choose([0,0,0,1,2]))
        if len(tussock.vs)>240000: tussock.flush('Ornamental grasses')
    for i in range(77500):
        x,d=rand(-11,11),rand(-39,3)
        if d>wall(x)-.11 or abs(x-walk(d))<1.55: continue
        p=ground(x,d,-.025)
        a=rand(0,6.28)
        h=rand(.067,.26)
        tussock.leaf(p,p+Vector((.08*cos(a),.08*sin(a),h)),.019,a+1.57,choose([0,1,1,2,3]),.045)
    tussock.flush('Ground cover')
    for i in range(140):
        x,y=rand(-6.01,-1.23), rand(-.14,5.64)
        tuft(Vector((x,y,3.269)),rand(.12,.26),.24,54,2 if i%4==0 else 0)
    tussock.flush('Sedum & catmint • planted roof')
    for i in range(60):
        x,d=rand(-11,11),rand(-36,-29)
        if abs(x-walk(d))<2: continue
        tuft(ground(x,d,-.1),rand(.95,2.4),1.22,151,1 if i%3 else 2)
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
leaves=Batch([foliage('Leaf '+h,h) for h in ('384519','9aa440','657332','c2bb64','334620')])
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
needles=Batch([foliage('Needle '+h,h) for h in ('172e1a','1f3823','3b4f28','5b702f','798944','305343','365c3c','778c4a')]+['Bark'])


def pine(p,h,spread=1,hero=False):
    rod(p,p+up*h,.011*h,'Bark',.0018*h,14)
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
        bend=rand(-.21,.28)+.37*(1-f)
        joint=origin+vec*size*.51+up*(bend-.16)*size*.54
        tip=origin+vec*size+up*(bend+.056)*size
        if hero or i%6==0:
            rod(origin,joint,size*.03,'Bark',size*.018,6)
            rod(joint,tip,size*.018,'Bark',size*.006,5)
        else:
            needles.face([origin-up*.024,joint,tip,origin+up*.02],8)
        count=21 if hero else 10
        length=h*.031
        for j in range(count):
            s=rand(.34,1.02)
            seed = joint.lerp(tip,2*s-1)
            branch = vec*rand(.08,.18)+lateral*rand(-.36,.36)*sqrt(1.025-s)
            bud = seed+branch*size+up*rand(-.15,.52)*length
            needles.face([seed-up*.017,bud,seed+up*.017],8)
            for k in range(9 if hero else 4):
                start = seed.lerp(bud,rand(.35,1.1))
                a=rand(0,2*pi)
                w=Vector((cos(a),sin(a),rand(.24,1.14)))
                end=start+w*length*rand(.26,.71)
                shade=choose([0,1,2,2,3,4,5,6,7])
                needles.leaf(start,end,length*rand(.105,.26),a+1.57,shade,length*.16)
                if hero:
                    for l in range(3):
                        u=rand(0,6.28)
                        t=start.lerp(end,rand(.12,.96))
                        needles.leaf(t, t+Vector((cos(u),sin(u),rand(.08,.96)))*length*.23,
                                     length*.042,u+.76,shade,length*.057)
        if len(needles.vs)>240000: needles.flush('Crown clusters')


def birch(p,h,spread=1):
    for i in range(3):
        az=2*pi*i/3
        v=Vector((cos(az),sin(az),0))
        peak=p+up*h*rand(.67,1.02)+v*h*.09*spread
        rod(p,peak,.011*h,'c6b8a5',h*.001)
        for j in range(22):
            a=j*2.39
            side=Vector((cos(a),sin(a),0))
            f=rand(.26,.93)
            seed=p.lerp(peak,f)
            bud=seed+side*spread*h*.165*(1.22-f)+up*h*.13
            rod(seed,bud,.022,'Bark',.003,5)
            for k in range(72):
                phi=rand(0,2*pi)
                t=bud.lerp(seed,rand(-.16,.85))
                u=Vector((cos(phi),sin(phi),rand(-1,1)))
                t=t+u*h*rand(.01,.059)
                leaves.leaf(t,t+u*h*.021,.0055*h,phi+1.57,choose([0,1,2,3,4]),.026)


if __name__ == '__main__':
    # Higher rows farther back; taper the tops below the price and keep the ridge visible.
    for i in range(58):
        x,d=rand(-13,13),rand(11.4,20)
        pine(ground(x,d),rand(2.25,5.17)-.11*(d-12),1.29)
    for x,d,h in [(-8.1,7.4,6.54),(-6.4,10,6.8),(-5.3,7.2,7.78),(-3.9,9.13,6.63),
                  (-1.9,10,5.72),(6.77,10.9,6.1),(8.7,9.7,6.63),(10.4,9,7.7),
                  (-8.3,2.76,5.66),(-10.6,6.2,7.1)]:
        pine(ground(x,d),h,1.29)
    for x,d,h in [(-6.94,5.99,8.51),(-8.68,1,5.39),(9.93,7.98,7.79),(-8.81,-4.9,3.14),
                  (-5.18,-10.75,2.26),(9.77,-9.41,5.74)]:
        birch(ground(x,d),h)
    for x,d,h in [(-9.04,-3.22,15.21),(9.39,1,14.15),(-11.22,2,12.51)]:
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
    needles.flush('Woodland behind the house')
    for x0,d0 in [(-8.23,-3.09),(-8.25,-8.47),(-9.1,-9),(-7.74,-10.76),(9.59,4.3),(8.4,5.83),
                  (9.12,1.2),(-5.46,-9.21),(-2,-9.15),(7.04,-5.13)]:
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
    leaves.flush('Boxwood')
    tussock.flush('Heather')
    for i in range(30):
        x=-9.93+i*.117
        rock(ground(x,wall(x)+.05,.12),(.41,.51,rand(.27,.63)))

if 'wide' in args:
    sc['wide'] = True
    sc.camera.data.ortho_scale = 34.56
    sc.render.resolution_x = 1728
    sc.render.resolution_y = 1536
    out = out / 'wide'
    out.mkdir(exist_ok=True,parents=True)
    if __name__ == '__main__':
        group('12  •  Forest edge')
        grid_mesh('Extended soil',240,240,lambda i,j:ground(i*.16-19.2,j*.2-32,-.06),'Meadow')
        for side in [-1,1]:
            for i in range(68):
                x,d=rand(11.5,20)*side,rand(-16,18)
                pine(ground(x,d),rand(4.4,10.5),1.23)
                r=rand(.45,1.38)
                rock(ground(x,d),(r,1.16*r,r))
            for i in range(370):
                x,d=rand(10,18)*side,rand(-29,-3)
                tuft(ground(x,d),rand(.28,.79),.62,44,choose([1,0,2]))
        needles.flush('Pine foliage')
        tussock.flush('Heather')

group('08  •  Hazy ridgelines')
# A graduated sky and receding strata of forest, painted by emission ramps so
# the aerial perspective can be controlled independently of the near sun.
palettes = {
    'dawn': ['7783e4','d6badb','ffb475','ffc28c','c38e99','95798a','645568','434453','283f43'],
    'day': ['4580ec','a9ceff','fff6df','e1eafe','a2b9db','849fbb','5e8493','416a6b','214746'],
    'evening': ['3366ed','b0bef9','ffb47a','ffdab9','dcabb5','ab91a6','76738a','545868','36494f'],
    'dusk': ['273e9d','7365b7','ffa16a','fd927a','ae6f91','735e94','464c78','2a3858','18283b'],
    'night': ['070e2c','182e73','5b509e','7c6aaf','46458b','323e7a','253867','192953','0f1931']
}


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
            key(delta.inputs[1],'default_value',(.5+sx/36,0,(sz-4)/24),f)
        scale=nt.nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(2.1,0,1.27)
        nt.links.new(delta.outputs[0],scale.inputs[0])
        size=nt.nodes.new('ShaderNodeVectorMath')
        size.operation='LENGTH'
        nt.links.new(scale.outputs[0],size.inputs[0])
        haze=nt.nodes.new('ShaderNodeValToRGB')
        stops=haze.color_ramp.elements
        stops[1].position=.48
        stops[1].color=(0,0,0,1)
        mid=stops.new(.09)
        haze.color_ramp.interpolation='EASE'
        for f,phase in moments:
            v={'dawn':2.8,'day':.42,'evening':6.4,'dusk':1.05,'night':.014}[phase]
            key(stops[0],'color',color('ffcb99',v),f)
            key(mid,'color',color('ffab79',v*.13),f)
        nt.links.new(size.outputs['Value'],haze.inputs[0])
        add=nt.nodes.new('ShaderNodeVectorMath')
        add.operation='ADD'
        nt.links.new(haze.outputs[0],add.inputs[0])
        nt.links.new(ramp.outputs[0],add.inputs[1])
        nt.links.new(add.outputs[0],em.inputs[0])
    return mat


def back(x,z,d):
    return xyz(x,d,(z-d*sin(pitch))/cos(pitch))


def far_mesh(name,vs,fs,m):
    ob = mesh(name,vs,fs,m)
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_glossy = False
    return ob


# The horizon belongs to the site. Heights are measured on the camera plane.
# A tiny separate random stream keeps the architecture and planting reproducible.
site = args[2] if __name__ != '__main__' else 'alpine'
seed, summit, spacing, relief, sunset, tint = {
    'alpine': (83, 11.25, 1.16, 1.12, 6.35, '809cd4'),
    'city':   (27, 10.45, .88, .48, 4.91, '92a8d7'),
    'hydro':  (12, 10.88, 1.09, 1.08, 3.66, '6d95c3'),
    'beacon': (71, 8.78, .87, .38, -5.1, '75a1de'),
    'wind':   (46, 10.87, 1.32, .64, 7.38, '6892c7')
}[site]
palettes['evening'][:3] = [tint, 'd3d7f1', 'ffb17c']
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
        'city': .3*sin(.5*x+a)
    }[site]
    return summit-spacing*layer+relief*(undulation+shoulder)


def solar_position(phase):
    x = -abs(sunset) if phase == 'dawn' else sunset
    return x, ridge(x,0)+.12


far_mesh('Sky', [back(x,z,84) for x,z in [(-18,4),(18,4),(18,28),(-18,28)]],
         [(0,1,2,3)],atmosphere('Sky gradient',[(0,3),(.245,2),(.54,1),(1,0)],1.38))
disc = far_mesh('Afterglow',[back(.315*cos(i*pi/32),.315*sin(i*pi/32),0) for i in range(64)],
                [tuple(range(64))],surface('Solar limb','fff1cb',glow=15))
for f, phase in moments:
    x,z = solar_position(phase)
    key(disc,'location',back(x,z if phase in ('dawn','evening') else -12,79),f)

for layer in range(5):
    d = 71-layer*8
    z0 = summit-spacing*layer
    vs,fs,ids=[],[],[]
    # Vary the tree line, then veil successive slopes in atmospheric perspective.
    stroke = [atmosphere('Range %d.%d'%(layer,j),[(0,3+layer),(1,4+layer)],v)
              for j,v in enumerate((1.05, .82, 1.23, 1.64))]
    for i in range(1801):
        x=i*.02-18
        z=ridge(x,layer)
        k=len(vs)
        vs.extend([back(x,z0-9,d),back(x,z,d)])
        if i:
            fs.append((prev,prev+1,k+1,k))
            ids.append(0)
        prev=k
        if not layer:
            if site in ('wind','alpine','hydro') and z>summit+.1:
                # Thin ribbons of lingering snow on sunlight-facing shoulders.
                run = max(0, ridge(x-.1,0)-z+.02)*horizon.uniform(.65,1.54)
                vs.extend([back(x,z-.04,d-.02),back(x+run,z-.04-run*1.16,d-.02),
                           back(x-.07,z-.083,d-.02)])
                fs.append((k+2,k+3,k+4))
                ids.append(3)
            continue
        for j in range(3):
            h=horizon.uniform(.024,.113)*layer*(1+.27*sin(x*4.7+layer))
            w=horizon.uniform(.11,.23)*h
            y=z-j*horizon.uniform(.09,.39)*layer
            dep=d-.02-.004*j
            vs.extend([back(x-w,y-.04,dep), back(x,y+h,dep), back(x+w,y-.04,dep)])
            r=len(vs)
            fs.append((r-3,r-2,r-1))
            ids.append(horizon.choice((0,0,1,1,2)))
    bank=far_mesh('Valley %d'%layer,vs,fs,stroke)
    bank.data.polygons.foreach_set('material_index',ids)

if __name__ == '__main__':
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
