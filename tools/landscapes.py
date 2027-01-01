"""Alternative Flux landscapes using the camera, sky, light timeline and planting in hillside.py.
Preview: blender -b --factory-startup -P tools/landscapes.py -- 1140 16 city
Export:  blender -b --factory-startup -P tools/landscapes.py -- 1872 34 hydro export
Names: see viewer/catalog.json. Use pack_landscapes.py or pack_hillside.ps1 to encode the mobile files.
"""
from pathlib import Path
import sys
import runpy
from math import sqrt, sin, cos, pi, atan2, exp
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).parent))
from hillside import (sc, args, group, mesh, material, box, rod, rock, lamp, column, ball,
    surface, glazing, glazing_wall, screen, wood, trim, oak, stone, frames, up, sofa, Batch,
    far_mesh, back, xyz, yaw, C, S, pine, birch, tuft, needles, leaves, tussock,
    atmosphere, grid_mesh, rotor_blades, rng, choose, rand, city_view, focus)

name = args[2]
out = Path(__file__).resolve().parents[1] / 'build' / 'mobile' / name
if 'wide' in args: out = out / 'wide'
out.mkdir(exist_ok=True, parents=True)
sc['landscape'] = name
rng.seed(337)
surface('Slate','4b5562',.36,.45,('1e2939',(2,5,9),.012))
surface('Mortar','bd9778',texture=('644e38',(16,8,8),.023))
surface('Basalt','425060',texture=('232937',(3,4,6),.09))
surface('Concrete','c7beab',texture=('666864',(4,3,.65),.039))
surface('Clinker','c36843',texture=('742f23',(2,3,5),.03))
surface('Oxide','b22f21',texture=('7b150f',(3,2,1),.018))
surface('Pearl','fff5df',texture=('afa99c',(3,4,2),.018))
surface('Fjord','277188',.084,.53,('0c3040',(.97,7.8,1),.089))
surface('Spillway','c8eeef',.34,.04,('13525c',(6,6,.36),.062))
surface('Foam','efffff',.27,texture=('74bfc3',(5,5,5),.065))
surface('Reed','bf9c51',texture=('71813d',(1.2,1.5,3),.062))
surface('Amber','ffd59c',glow=2.3)
surface('Shade','fff2db',glow=.7)
surface('Blue glass','51697e',.21,.34)
surface('Blue steel','2b4658',.32,.61)
surface('Patina','63978b',.44,.62,('345954',(2,4,.9),.014))


def slab(x,d,z,w,l,h,m,b=.012):
    return box(xyz(x,d,z),(w,l,h),m,b,-yaw)


def pull_back(distance):
    """Fit a tall landmark without resizing its buildings, lights or surroundings."""
    from hillside import aim_camera, camera, pitch
    aim_camera(camera.location - xyz(0,cos(pitch),-sin(pitch))*distance, 9.7, 340)
    for layer in sc.objects:
        if layer.name.startswith('Valley '):
            layer.parent = sc.objects['Sun and sky']


def planting(p,h,n=15):
    for _ in range(n):
        root=Vector(p)+Vector((rand(-.4,.4),rand(-.35,.35),0))
        tuft(root,rand(.35,1.15)*h,h*.55,63,choose([0,1,2]))


def wet_stone(level):
    # Tide marks follow world height across the stones and the shore. Break up
    # the top of the band with the original mineral grain, not a second texture.
    for mat in ('Granite','Gneiss','Lichen'):
        nt=material(mat).node_tree
        bs=nt.nodes['Principled BSDF']
        height=nt.nodes.new('ShaderNodeSeparateXYZ')
        geometry=nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(geometry.outputs['Position'],height.inputs[0])
        grain=nt.nodes.new('ShaderNodeMath')
        grain.operation='MULTIPLY_ADD'
        nt.links.new(nt.nodes['Noise Texture'].outputs['Fac'],grain.inputs[0])
        grain.inputs[1].default_value=.34
        nt.links.new(height.outputs['Z'],grain.inputs[2])
        damp=nt.nodes.new('ShaderNodeMapRange')
        damp.interpolation_type='SMOOTHERSTEP'
        nt.links.new(grain.outputs[0],damp.inputs[0])
        damp.inputs['From Min'].default_value=level+.32
        damp.inputs['From Max'].default_value=level+.61
        damp.inputs['To Min'].default_value=1
        damp.inputs['To Max'].default_value=0
        stain=nt.nodes.new('ShaderNodeMixRGB')
        stain.blend_type='MULTIPLY'
        nt.links.new(damp.outputs[0],stain.inputs[0])
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket,stain.inputs[1])
        stain.inputs[2].default_value=(.24,.31,.34,1)
        nt.links.new(stain.outputs[0],bs.inputs['Base Color'])
        gloss=nt.nodes.new('ShaderNodeMath')
        gloss.operation='MULTIPLY_ADD'
        nt.links.new(damp.outputs[0],gloss.inputs[0])
        gloss.inputs[1].default_value=-.46
        gloss.inputs[2].default_value=.77
        nt.links.new(gloss.outputs[0],bs.inputs['Roughness'])


def water(level, near=-118, far=37, setback=0):
    wet_stone(level)
    # Two crossing swells, with short waves broken by patches of shelter.
    # Give the long reflections room to read at a grazing camera angle.
    wide=city_view or 'wide' in args
    scale={'wind':.82,'hydro':1.09,'beacon':1.,'oil':1.38}.get(name,1.)
    nt=material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value=.042*scale
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.105
    # City views keep the same water in both cameras. A shallower grid
    # is sufficient for their sheltered canals and harbour reflections.
    nx,dx,dd=(288,.15,.12) if city_view else (400 if wide else 280,.09,.08)
    nx += 2*round(nx*setback/(2*focus))
    def wave(i,j):
        d=j*dd+near
        x=(i-nx/2)*dx*(1.16+max(d,0)*1.16/focus)
        shear=.54*cos(x*.68+d*.33)+.42*sin(.51*x-.43*d)
        gust=.68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
        z=.023*sin(.39*x+1.64*d+shear)+.012*sin(1.17*x-2.36*d+.81*sin(.48*d))
        z+=gust*(.008*sin(1.03*x+6.95*d+2*shear)+.004*sin(2.41*x-13.7*d+cos(x*2)+shear))
        z+=.0018*sin(4.43*x+16.1*d+1.13*cos(2.38*x+3.47*d))
        return xyz(x,d,level+z*scale*(1-.007*max(0,d)))
    grid_mesh('Inlet',nx,round((far-near)/dd),wave,'Fjord')


def buoy(x,d,level):
    p=xyz(x,d,level)
    def band(z,radius,h,mat,end=None):
        rod(p+up*z,p+up*(z+h),radius,mat,end,32)
    band(-.18,.32,.29,'Oxide',.44)
    band(.105,.45,.08,'Slate')
    band(.185,.43,.12,'Oxide',.38)
    band(.305,.33,.07,'Oxide',.18)
    for i in range(4):
        a=pi*.5*i
        v=xyz(cos(a),sin(a),0)
        rod(p+v*.27+up*.33,p+v*.128+up*1.11,.026,'Oxide',n=8)
    band(.34,.095,.96,'Oxide')
    band(.68,.217,.24,'Pearl',.185)
    band(.92,.185,.24,'Oxide',.164)
    band(1.16,.184,.045,'Slate')
    band(1.205,.073,.15,'Amber')
    band(1.355,.087,.04,'Oxide')
    lamp('Fairway',p+up*1.35,3.5,.135)
    for i in range(4):
        a=1.94*i
        def ripple(j,k):
            theta=a+1.97*j/26
            r=.53+i*.22+.043*k*sin(pi*j/26)
            return xyz(x+r*cos(theta),d+r*sin(theta),level+.012+.014*cos(3*theta))
        grid_mesh('Wake',26,1,ripple,'Foam')


def banks(coast):
    group('12  •  Breakwater' if coast else '12  •  Tailrace')
    level=-1.33 if coast else -1.62
    # The lighthouse and the dam share one mobile mesh across orientations.
    # Generate the same shoreline for the two paintings too. Changing the
    # scatter bounds changes every rock and tree as the 3D view takes over.
    start,end=-107,28
    # Form continuous, meandering sills. Sheltered ground sits behind a low
    # shelf of wet rock, with a few detached skerries just below the surface.
    surface('Crowberry','74844c',.8,texture=('394429',(1.31,1.18,3.54),.067))
    for sign in (-1,1):
        rng.seed((157 if coast else 119)+sign)
        def edge(d):
            shore=(9.5 if coast else 7.63)+1.72*sin(.13*d+sign*1.68)+1.13*sin(.283*d+.71)
            shore+=.31*sin(.87*d+sign)+.25*sin(.55*d)
            if coast:
                shore+=5.2*exp(-((d+(46 if sign>0 else 76))/11)**2)
                shore+=8.9*exp(-((d-4)/19)**2)+.9*sin(.17*d+sign*2.1)
                if sign>0:
                    shore+=3.4*exp(-((d-16)/8)**2)
            return shore
        def bank(x,d):
            extra=x-edge(d)
            noise=.12*sin(x*1.16-d*.65)+.15*sin(.73*d+x*2)+.07*cos(1.9*x-2.2*d)
            rise=(.29 if coast else .48)*extra
            if coast and d>-23:
                rise*=.55
            # Carry both banks below the frame even where the banks are
            # several metres above the camera's nominal waterline.
            if coast:
                # Lead the sills back under the sea in small fingers of
                # rock. A straight cutoff shows across the bay on the orbit.
                point = 20.4+1.44*sin(.64*x+sign)+.79*cos(.99*x)
                taper = max(0,d-point)**2*.23
                noise += min(1,max(0,extra*.4))*(.19*sin(.52*x+.31*d)+.17*cos(.48*d-.22*x))
            else:
                taper=max(0,d-22)**2*.27
            return xyz(sign*x,d,level+min(rise,1.28 if coast else 5.1)+noise-taper)
        # The far banks are still visible past the old rectangular boundary
        # at x=19. Carry their slopes across the widest camera's outer rays.
        width=19
        reach=43 if coast else 28
        grid_mesh('Shore turf',138,645,lambda i,j:
                  bank(3+(reach-3)*((i if sign>0 else 138-i)/138),start+(end-start)*j/645),'Crowberry')
        for i in range(242):
            d=rand(start,22)
            x=edge(d)+rand(-.84,1.8)
            if x>width+1: continue
            r=rand(.41,1.49)
            # Sloping outcrops and a shattered fringe of smaller stones.
            h=r*rand(.33,.68)
            rock(bank(x,d)-up*.16,(1.07*r,1.44*r,h))
            if i%3==0:
                for j in range(5):
                    r1=r*rand(.12,.55)
                    rock(xyz(sign*(x-r*rand(.86,2.06)),d+rand(-1.3,1.3),level-.16*r1),
                         (r1,1.32*r1,.52*r1))
        for i in range(1840):
            d=rand(start,22)
            x=rand(5,width)
            if x<edge(d)+.62: continue
            h=rand(.23,.69)*(.78+.28*cos(x*.71+d*.53))
            p=bank(x,d)
            if i%12==0:
                r=rand(.38,1.31)
                rock(p-up*.16,(r,r*1.11,r*.65))
            elif i%22==1 and (not coast or (x>14 and d>16)):
                pine(p-up*.16,rand(1.5,3.4) if coast else rand(2.1,5.8),1.32)
            else:
                for _ in range(4):
                    q=bank(x+rand(-.5,.5),d+rand(-.48,.48))
                    tuft(q-up*.065,h*rand(.53,1),h*.69,26,choose([0,0,0,1,2]))
        if coast:
            # Continue the granite and crowberry around the outside of
            # the cove. These low headlands enter from the sides on a
            # tablet and during a tilt, well clear of the wooden landing.
            rng.seed(1926+sign)
            for i in range(105):
                d=rand(-24,22)
                x=edge(d)+rand(-.72,2.7) if i%3 else rand(15,35)
                if i%3==0: d=rand(18.5,23.6)
                r=rand(.23,1.24)
                rock(bank(x,d)-up*.11,(1.34*r,.88*r,.53*r))
            for i in range(490):
                x,d=rand(15,34),rand(-24,21)
                p=bank(x,d)
                if p.z<level+.16: continue
                if i%6==0:
                    r=rand(.28,1.42)
                    rock(p-up*.21,(r*1.25,r,.59*r))
                else:
                    h=rand(.11,.61)
                    tuft(p-up*.07,h,.91*h,37,choose([0,0,1,2]))
            for x,d,h in [(18,17,2.8),(23,12,4.7),(25,3,3.36),(22,-9,3.87),(18,-15,2.1)]:
                for _ in range(5):
                    a,b=x+rand(-2,2),d+rand(-2.6,2.6)+sign*1.4
                    p=bank(a,b)
                    if p.z>level+.28:
                        pine(p-up*.2,h*rand(.43,1.15),rand(1.04,1.32))
        # A ragged stand of spruce carries the planted gorge over the
        # shoulder, now visible from above the hydropower reservoir.
        if not coast:
            rng.seed(208+sign)
            for i in range(40):
                p=bank(rand(16.4,26.7),rand(2.4,21.6))
                pine(p-up*.16,rand(1.7,5.4),rand(1.17,1.54))
    if coast:
        for x,d in [(3.83,-54),(-4.32,-87)]:
            buoy(x,d,level)


if city_view:
    kit=Path(__file__).with_name('city_kit.py')
    shared=runpy.run_path(str(kit),init_globals=globals())
    globals().update({k:v for k,v in shared.items() if k.startswith('city_')})

runpy.run_path(str(Path(__file__).with_name('scene_' + name + '.py')), init_globals=globals())
if name in ('beacon','hydro'):
    banks(name == 'beacon')
crowns=leaves.flush('Birch canopy')
if city_view and crowns is not None:
    crowns['breeze']=.36
tussock.flush('Heather')
needles.flush('Pine foliage')
sc.frame_set(frames['evening'])
sc.render.filepath=str(out/'preview.png')
if 'review' in args:
    # The second Blender script exports the in-memory geometry without rebaking.
    pass
elif 'prepare-portrait' in args:
    # CPU preparation during the preceding city's bake. Leave the normal
    # .blend alone until the queue claims this revision for rendering.
    if not city_view or 'wide' in args:
        raise ValueError('Only a city portrait can be prepared')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.preparing.blend')),compress=True)
elif 'export' in args:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
    if name in ('wind','offshore'):
        sc.render.filepath=str(out/'thumbnail.png')
        bpy.ops.render.render(write_still=True)
    runpy.run_path(str(Path(__file__).with_name('export_hillside.py')))
else:
    bpy.ops.render.render(write_still=True)
