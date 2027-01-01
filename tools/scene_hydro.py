"""River station in a Norwegian valley. Built with the shared helpers in landscapes.py.

Above the dam the reservoir winds between a mountain farm and the penstocks of an upper power station.
"""
from math import exp, hypot, radians
from random import Random
from city_kit import city_parts
from civic import rings
from country_homes import Frame, finish
from hillside import aim_camera, bevel, color, foliage

# Lift above the spillways to see the impoundment between the crest and the
# wooded bank. Keep the station windows clear at the standard portrait crop.
distance, elevation = 187, 18.5
angle = radians(elevation)
aim_camera(xyz(0, -distance*cos(angle), 4.4+distance*sin(angle)), elevation, 348)
import backdrop as bd
import numpy as np
for i in range(5):
    bpy.data.objects.remove(sc.objects['Valley %d' % i])

surface('Dam wall','bdb8aa',.73,texture=('807e75',(3,3,.48),.017))
surface('Coping','d4cabc',.65,texture=('a39883',(3,4,2),.009))
surface('Gunmetal','3d525d',.34,.57,('243541',(3,3,.8),.009))
surface('Verdigris','74a393',.37,.52,('386865',(2,2,.62),.009))
surface('Weathered brick','b7603d',.76,texture=('773923',(4,2,6),.018))

group('09  •  Cascades')
level = -1.62
# End the lower river inside the dam (crest centre at d=12.12), so its
# water cannot appear beyond the gorge when the full width is visible.
water(level, near=-87, far=13, setback=distance-focus+8)

# Stretch the aerated streaks along the stream, in the dam's own coordinates.
# Keep the named materials for the phone's shoreline and spray masks.
nt = material('Spillway').node_tree
nodes = {n.type:n for n in nt.nodes}

bs = nodes['BSDF_PRINCIPLED']
bs.inputs['Roughness'].default_value = .56
bs.inputs['Metallic'].default_value = 0
bs.inputs['Specular IOR Level'].default_value = .09
rotate = nt.nodes.new('ShaderNodeVectorRotate')
rotate.inputs['Angle'].default_value = yaw
nt.links.new(nodes['TEX_COORD'].outputs['Object'],rotate.inputs['Vector'])
nt.links.new(rotate.outputs[0],nodes['VECT_MATH'].inputs[0])
nodes['VECT_MATH'].inputs[1].default_value = (8.7,.77,.85)
nodes['TEX_NOISE'].inputs['Distortion'].default_value = .51
nodes['TEX_NOISE'].inputs['Detail'].default_value = 3.5
nodes['BUMP'].inputs['Distance'].default_value = .029
ramp = nodes['VALTORGB']
ramp.color_ramp.elements[0].color = color('095367')
ramp.color_ramp.elements[1].color = color('accfdc')
# The coherent, darker lip breaks into white water as it drops.
height = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(nodes['TEX_COORD'].outputs['Generated'],height.inputs[0])
air = nt.nodes.new('ShaderNodeMapRange')
air.inputs['From Max'].default_value = .46
air.inputs['To Min'].default_value = .49
air.inputs['To Max'].default_value = 0
nt.links.new(height.outputs['Z'],air.inputs[0])
mist = nt.nodes.new('ShaderNodeMixRGB')
mist.inputs[2].default_value = color('e5f5f5')
nt.links.new(air.outputs[0],mist.inputs[0])
nt.links.new(ramp.outputs[0],mist.inputs[1])
nt.links.new(mist.outputs[0],bs.inputs['Base Color'])

group('09  •  Power station')

def wall(x):
    return 3.53-.039*x*x

def reservoir(i,j):
    x=(i-60)*.19
    # Keep both ends underwater inside the concrete or the slopes beside
    # the lake. An overlong sheet shows through behind them at high tilt.
    start=wall(x)+.94
    d=start+(23.9-.052*x*x-start)*j/84
    return xyz(x,d,6.44+.011*sin(2*x+9*d)+.008*sin(2.4*x-16*d))
grid_mesh('Reservoir',120,84,reservoir,'Fjord')

def arch_band(z,h,front,back,m):
    # Continuous curved soffits and fascia avoid overlapping slab seams.
    vs,fs=[],[]
    for i in range(33):
        x=(i-16)*.71
        k=len(vs)
        for d,v in ((front,z),(back,z),(back,z+h),(front,z+h)):
            vs.append(xyz(x,wall(x)+d,v))
        if k:
            for j in range(4):
                a,b=k+j,k+(j+1)%4
                fs.append((a-4,b-4,b,a))
    fs.extend([(3,2,1,0),(k,k+1,k+2,k+3)])
    return bevel(mesh('Dam • '+m,vs,fs,m),.022)

arch_band(-2.1,8.97,0,2.1,'Dam wall')
arch_band(6.55,.12,-.18,.7,'Basalt')
arch_band(6.86,.24,-.27,1.32,'Coping')
# The spillways run straight across the curved face. Key each pier and
# the lintel behind its gate into the arch, including the deep left bay.
for i in range(4):
    x=-.56+i*2.27
    back=wall(x)+.34
    slab(x,(1.115+back)/2,2.16,.6,back-1.115,8.94,'Dam wall',.08)
    slab(x,(1.055+back)/2,6.75,.69,back-1.055,.75,'Basalt',.045)
    slab(x,(.965+back)/2,7.15,.77,back-.965,.19,'Coping',.035)
    if i<3:
        slab(x+1.135,(2.43+back)/2,6.78,1.84,back-2.43,.57,'Dam wall')
        slab(x+1.135,2.33,5.86,1.72,.54,1.54,'Gunmetal',.04)

rng.seed(195)
for index in range(3):
    x=.575+index*2.27
    phase=rand(0,2*pi)
    # export_hillside.py recovers flight time from the local height.
    # A fluted sheet contracts at release and fans into uneven filaments.
    def cascade(i,j):
        u,t=.5-i/24,j/64
        a=phase+t*5.4
        rill=sin(22*u+.4*sin(a+8*u))+.47*sin(49*u-1.2*a+phase)
        flutter=sin(13*u+2.2*a)+.55*sin(46*u-5*a)+.33*sin(78*u+13*a)
        width=1.62-.09*sin(pi*t)+.35*t**3
        dx=u*width+(.009+.023*t*t+.093*t**5*(2*u)**6)*flutter
        d=1.96-4.17*t+(.017+.051*t*t)*rill+.054*t*t*flutter
        return xyz(x+dx,d,5.26-7.16*t*t+.024*t*flutter)
    grid_mesh('Falls',24,64,cascade,'Spillway')
    # Rolling impact lip, then progressively lower, wider waves intersecting
    # the rippled river. Only the exposed froth gets the moving spray shader.
    def surge(i,j):
        u,v=1-i/10,j/20
        dx=u*(1.24+.85*v)+.14*sin(9*v+phase)+.06*sin(14*u+7*v)
        d=-1.87-v*(3.54+.25*sin(12*u)+.3*cos(9*u+phase))
        edge=max(0,1-u*u)
        crest=(.65+.14*sin(3*u+phase))*exp(-((v-.17)/.19)**2)
        wave=sin(7*u+27*v+phase)+.56*sin(21*u-12*v)+.28*sin(34*u+52*v)
        h=crest*(.88+.19*wave)+(.21+.14*wave)*(1-v)**1.65
        return xyz(x+dx,d,level-.048+edge**.53*h)
    grid_mesh('Tailwater',20,20,surge,'Foam')

# Details are baked into the static projection. Only the moving water and the
# major structural pieces need to travel in the mobile triangle stream.
group('12  •  Power station')
for i in range(-10,11):
    x=i*1.06
    d=wall(x)-.15
    rod(xyz(x,d,7.05),xyz(x,d,7.61),.022,trim)
    if i<10:
        for z in [7.32,7.58]:
            rod(xyz(x,d,z),xyz(x+1.06,wall(x+1.06)-.15,z),.024,trim)
    if i%3==0:
        p=xyz(x,d+.16,7.08)
        rod(p,p+up*.86,.039,trim,.027)
        rod(p+up*.82,p+up*.91,.057,trim,.115)
        rod(p+up*.9,p+up*1.095,.091,'Light',.099,16)
        rod(p+up*1.095,p+up*1.15,.135,'Gunmetal',.041,16)
        lamp('Bridge light',p+xyz(0,-.14,.94),18,.29)
    # Fine expansion joints between concrete pours.
    if x<-.61 or x>6.65:
        rod(xyz(x,d+.149,-1.64),xyz(x,d+.149,6.59),.014,'Basalt')
for i in range(4):
    x=-.56+i*2.27
    slab(x,1.035,6.665,.512,.138,.086,'Gunmetal')
    slab(x,1.028,6.6,.41,.066,.082,'Light')
    lamp('Spillway light',xyz(x,.86,6.53),22,.42)
    if i==3: break
    x+=1.135
    for side in (-1,1):
        slab(x+.756*side,2.005,5.91,.073,.184,1.32,'Slate')
        rod(xyz(x+.51*side,1.85,5.37),xyz(x+.51*side,1.85,6.54),.034,'Brass')
        for z in (5.37,6.352):
            slab(x+.51*side,1.89,z,.147,.165,.118,'Gunmetal')
    for k in range(4):
        slab(x,1.993,5.37+k*.328,1.62,.185,.085,'Blue steel')
        slab(x,1.922,5.41+k*.328,1.62,.062,.025,'Aluminium')
    slab(x,2,5.175,1.75,.34,.17,'Basalt')
    # Broken radial wakes and fine spray follow the current from each chute.
    spray=Batch(['Foam'])
    for k in range(185):
        u=rand(-1,1)
        p=xyz(x+u,-2.59+rand(-.43,.33),level+rand(.42,1.26)*(1-.4*u*u))
        h=rand(.02,.27)**1.35
        q=p+xyz(rand(-.4,.4)+.45*u,-.72,1)*h
        spray.leaf(p,q,rand(.005,.016),-yaw,0,.011)
    # Tapered scallops of froth ride over and under the low waves. Offset the
    # three currents as they spread out from the apron into a single channel.
    for k in range(16):
        t=(k+rand(.11,.98))/16
        a=rand(-.9,.9)
        width=rand(.31,.91)
        radius=1.29+1.14*t
        cx=x*(1-.19*t)
        def eddy(j,m):
            f=j/17
            theta=a+width*(f-.5)
            ripple=sin(13*f+k)*.075+.03*sin(24*f+x)
            r=radius+ripple+.149*m*sin(pi*f)*(1-.48*t)
            return xyz(cx+r*sin(theta),-2.95-4.61*t-r*cos(theta),
                       level+.034+.02*cos(14*f+3*k))
        grid_mesh('Broken wake',17,1,eddy,'Foam')
    for k in range(85):
        t=rand(.2,1)
        u=rand(-1,1)
        p=xyz(x*(1-.21*t)+u*(1.14+t),-3.1-6.5*t+.32*u*u,level+rand(.008,.062))
        axis=xyz(rand(.07,.38),rand(-.056,.057),.002)
        spray.leaf(p-axis,p+axis,rand(.023,.094)*(1-.55*t),pi/2-yaw,0,.009)
    spray.flush('River spray')

# The front of the turbine hall is open behind the glazed wall. Each penstock
# feeds one dynamo, with a corresponding outlet in the masonry plinth below.
hall=-4.44
bays=[hall+2.22*i for i in (-1,0,1)]
slab(hall,-.03,-.96,7.12,4.08,2.44,'Basalt',.045)
slab(hall,-.54,.24,7.12,5.36,.29,'Dam wall',.03)
slab(hall,.62,1.84,6.9,.29,3.08,'Coping')
for side in (-1,1):
    slab(hall+side*3.38,-.21,1.85,.23,5.94,3,'Weathered brick')
slab(hall,-3.01,3.115,6.92,.39,.29,'Weathered brick')
slab(hall,-3.11,.43,7.04,.28,.18,'Weathered brick')
slab(hall,-3.13,.53,7.12,.39,.086,'Coping')
slab(hall,-.08,3.31,7.17,6.53,.19,'Slate',.027)
slab(hall,-3.32,3.28,7.26,.11,.17,'Gunmetal',.02)
for i in range(21):
    slab(hall-3.5+.35*i,-.08,3.42,.025,6.5,.037,'Gunmetal',.006)
for i in range(4):
    x=hall+(i-1.5)*2.22
    slab(x,-2.68,-.92,.53,1.19,2.08,'Dam wall',.044)
    slab(x,-3.11,1.78,.245,.36,2.91,'Weathered brick',.024)
    for z in (.62,2.91):
        slab(x,-3.15,z,.31,.36,.135,'Coping')
    if i in (0,3):
        rod(xyz(x,-3.34,.39),xyz(x,-3.34,3.28),.045,'Gunmetal')
    else:
        slab(x,-3.33,1.84,.112,.103,.26,'Amber')
        slab(x,-3.34,1.99,.178,.127,.054,trim)
        lamp('Wall sconce',xyz(x,-3.5,1.84),9,.31)

for i,x in enumerate(bays):
    # True arch openings, extruded back to the dark tailrace recess.
    def soffit(j,k):
        angle=pi*j/24
        return xyz(x+.86*cos(angle),-3.244+1.23*k,-.84+.76*sin(angle))
    grid_mesh('Outlet soffit',24,1,soffit,'Basalt')
    def spandrel(j,k):
        p=soffit(j,0)
        return p+up*k*(.11-p.z)
    grid_mesh('Arch face',24,1,spandrel,'Dam wall')
    def trim_arch(j,k):
        angle=pi*j/24
        return xyz(x+(.852+.082*k)*cos(angle),-3.286,-.84+(.76+.082*k)*sin(angle))
    grid_mesh('Arch trim',24,1,trim_arch,'Coping')
    for j in range(1,12):
        rod(trim_arch(2*j,0),trim_arch(2*j,1),.012,'Dam wall',n=6)
    slab(x,-3.282,-.045,.176,.102,.164,'Coping',.015)
    for side in [-1,1]:
        slab(x+side*.893,-3.27,-1.37,.084,.038,1.07,'Coping')
    for j in range(-4,5):
        rod(xyz(x+j*.17,-2.34,-1.87),xyz(x+j*.17,-2.34,-.06),.021,'Slate')
    slab(x,-2.375,-1.09,1.72,.047,.038,'Gunmetal')
    lamp('Outlet light',xyz(x,-2.97,-.61),8,.53,'ffcea1',xyz(x,-2.16,-1.26))
    # Warm pendant light picks out forged rims and the vertical cooling ribs.
    p=xyz(x,-1.81,.37)
    for z,r,h,m in ((0,.75,.14,'Gunmetal'),(.14,.68,.57,'Verdigris'),(.71,.72,.084,'Brass'),
                    (.79,.62,.12,'Gunmetal'),(.91,.38,.15,'Verdigris'),(1.06,.29,.065,'Brass')):
        rod(p+up*z,p+up*(z+h),r,m,n=40)
    for j in range(13):
        a=pi*(j+.5)/13
        q=p+xyz(.674*cos(a),-.674*sin(a),.15)
        rod(q,q+up*.55,.022,'Gunmetal',n=7)
    for sign in (-1,1):
        q=p+xyz(sign*.82,.46,.01)
        rod(q,q+up*1.24,.049,'Brass')
        rod(q+up*1.24,q+up*1.24+xyz(0,1.87,0),.049,'Brass')
    slab(x,-1.7,2.56,.88,.28,.087,'Gunmetal')
    slab(x,-1.7,2.495,.79,.26,.056,'Light')
    for j in (-.37,.37):
        rod(xyz(x+j,-1.7,2.56),xyz(x+j,-1.7,3.24),.016,trim)
    lamp('Machine bay',xyz(x,-1.45,2.26),[106,86,119][i],.86,'ffbc74')
    lamp('Work light',xyz(x,-.17,1.63),29,.67,'ffb45f',xyz(x,.44,1.94))
    # Slender transoms, paired high clerestory panes and a recessed sill.
    slab(x,-3.1,1.765,2.067,.034,2.43,glazing,0)
    for dx in (-.964,-.49,0,.49,.964):
        slab(x+dx,-3.14,1.765,.043,.066,2.41,trim,.006)
    for z in (.61,1.21,1.806,2.39,2.94):
        slab(x,-3.145,z,1.987,.064,.054 if z==2.39 else .033,trim,.005)
    # A bent penstock enters the hall vertically through a flashed sleeve.
    # Sweep circular sections perpendicular to a cubic's analytic tangent.
    a=xyz(x,wall(x)+.35,6.016)
    b=xyz(x,wall(x)-1.5,6.016)
    c=xyz(x,-.93,5.46)
    e=xyz(x,-.93,3.28)
    axis=xyz(1,0,0)
    def bend(t):
        v=1-t
        p=a*v**3+3*b*v*v*t+3*c*v*t*t+e*t**3
        direction=((b-a)*v*v+2*(c-b)*v*t+(e-c)*t*t).normalized()
        return p,direction,direction.cross(axis)
    def jacket(j,k):
        p,_,normal=bend(k/24)
        return p+.46*(axis*cos(pi*j/18)+normal*sin(pi*j/18))
    grid_mesh('Penstock',36,24,jacket,'Verdigris')
    # The outermost pipe meets a steep part of the arch. Embed the full
    # perimeter of each sleeve and carry its front clear of the concrete.
    def sleeve(j,k):
        a=pi*j/18
        u=x+.533*cos(a)
        depth=wall(x)-.319 if k else wall(u)+.045
        return xyz(u,depth,6.016+.533*sin(a))
    grid_mesh('Penstock socket',36,1,sleeve,'Gunmetal')
    rod(xyz(x,wall(x)-.342,6.016),xyz(x,wall(x)-.295,6.016),.55,'Gunmetal',n=36)
    slab(x,-.93,3.482,1.25,1.21,.15,'Basalt',.044)
    rod(xyz(x,-.93,3.5),xyz(x,-.93,3.72),.55,'Gunmetal',.515,36)
    for t in (.158,.418,.659,.853):
        p,direction,normal=bend(t)
        rod(p-.052*direction,p+.052*direction,.522,'Gunmetal',n=36)
        for j in range(12):
            q=p+.49*(axis*cos(pi*j/6)+normal*sin(pi*j/6))
            rod(q-.077*direction,q+.077*direction,.023,'Brass',n=6)
    lamp('Inspection light',xyz(x,-1.57,3.55),7,.45,'ffcc87',xyz(x,-.7,4.31))

surface('Moss bank','6e8048',.84,texture=('293922',(1.03,.86,1.3),.028))

# A floating safety boom bows gently towards the intakes. Use short amber
# sleeves on the cable, each with one pale reflective band near its end.
surface('Float orange','ee632b',.42,texture=('b93c23',(11.,9.,5.),.004))
def mooring(t):
    return xyz(-7.83+14.94*t,9.43+1.14*t-1.19*sin(pi*t),6.465+.018*cos(11*t))

for i in range(17):
    a,b=mooring(i/17),mooring((i+1)/17)
    rod(a,b,.014,'Gunmetal',n=5)
    rod(a.lerp(b,.22),a.lerp(b,.77),.106,'Float orange',n=9)
    rod(a.lerp(b,.55),a.lerp(b,.64),.11,'Coping',n=9)
for t in (0,1):
    p=mooring(t)
    rod(p-up*.37,p+up*.42,.082,'Gunmetal',n=7)
    rod(p+up*.42,p+up*.483,.115,'Coping',n=7)

# Broken shoulders rise steeply to meet the abutments, then flatten at the
# river. A continuous planted slope sits under the glacial ledges and scree.
surface('Gorge strata','88836c',.86,texture=('41443a',(.72,.65,3.9),.073))
rng.seed(27)
for side in (-1,1):
    def abutment(s,d):
        x=(8.34 if side<0 else 7.26)+.42*sin(d*.53+side)+.36*sin(.9*d)+s
        rise=.61+2.52*max(0,min(1,(d+7)/6))
        rise*=max(0,min(1,(d+16)/6))
        z=level-.32+min(9.13,s*rise)+.16*sin(x*2+d)+.12*sin(1.4*d)
        seam=sin(2.9*z-.81*d)+.55*cos(5.31*z+1.24*d)
        x+=.096*rise*seam+.138*sin(4.36*d+z)
        return xyz(side*x,d,z)
    grid_mesh('Abutment',54,116,lambda i,j:abutment((i if side>0 else 54-i)*.145-.55,j*.25-16),'Gorge strata')
    for i in range(65):
        d=rand(-14,10)
        s=rand(.45,5.32)
        r=rand(.44,1.47)
        p=abutment(s,d)
        h=r*rand(.41,.87) if d>-5 else r*.59
        # Embed shelf-like outcrops in the steep sides of the ravine.
        steep=d>-5 and s<3.46
        anchor=p+xyz(side*r*.46 if steep else 0,0,-h*.58)
        ledge=rock(anchor,(r*.86,r*1.42,h*(.61 if steep else 1)))
        ledge.rotation_euler.z=-yaw+.18*sin(d)
        ledge.rotation_euler.x=.096*cos(s+d)
        if i%3==0:
            pine(p-up*.21,rand(2.97,6.9),1.26)
        else:
            for _ in range(4):
                q=abutment(s+rand(-.32,.32),d+rand(-.47,.47))
                tuft(q-up*.11,rand(.31,.64),.32,49)
    for i in range(74):
        p=abutment(rand(-.21,.97),rand(-15,-4))
        r=rand(.19,1.03)
        rock(p-up*.13,(r,1.25*r,r*.61))
# Move the station up the gorge while retaining the common phone projection.
# Include the whole tree canopy in this transform, leaving the banks nearby.
needles.flush('Pine foliage')
tussock.flush('Heather')
pivot=xyz(0,0,level)
scale=.715
retreat=Matrix.Translation(pivot+xyz(0,9.6,0)) @ Matrix.Scale(scale,4) @ Matrix.Translation(-pivot)
for ob in sc.objects:
    if ob.users_collection[0].name.endswith('Power station'):
        ob.location=retreat @ ob.location
        ob.scale*=scale

group('12  •  Gorge')
rng.seed(117)
for side in (-1,1):
    def gorge(s,d):
        edge=6.64+.76*sin(.34*d+side)+.52*cos(.81*d+.6*side)
        rise=.51+.22*sin(.4*d)+.37*max(0,d+6)/17
        z=level-.26+s*rise+.24*sin(s+d*.64)+.13*cos(2*s-d)
        return xyz(side*(edge+s),d,z-2.1*max(0,-21-d)-2.84*max(0,s-5.22))
    grid_mesh('Gorge',24,87,lambda i,j:gorge((i if side>0 else 24-i)*.36-.7,.42*j-24),'Moss bank')
    for i in range(79):
        d=rand(-22,10)
        s=rand(.4,5.3)
        radius=rand(.44,1.76)
        h=radius*rand(.43,.86)
        p=gorge(s,d)
        rock(p-up*h*.65,(radius,1.38*radius,h))
        planting(p-up*.11,rand(.38,.95),6)
        if i%4==0 and s>2:
            pine(p-up*.21,rand(2.7,7.4),1.2)
    for i in range(66):
        p=gorge(rand(-.53,1.2),rand(-22,7))
        r=rand(.16,.81)
        rock(p,(r,1.38*r,.54*r))
    d=-3.72+.81*side
    p=gorge(2.96,d)
    pine(p-up*.26,15.26-.41*side,1.14,True)
    planting(p-up*.09,.71,8)


def footbridge():
    """A timber trail bridge a little way below the spray from the spillways."""
    group('13  •  River walk')
    for name,light,dark in [('Pine boards','dda66b','a76d3c'),
                            ('Pine boards • sun','edba7a','b98456'),
                            ('Red lead','c34429','96271f')]:
        surface(name,light,.56,texture=(dark,(6,.85,4),.008))
    surface('Galvanised','a7b1b2',.44,.5)
    surface('Oilskin','ffb416',.61)
    surface('Anorak','e94c23',.61)
    surface('Rucksack','2c7280',.6)
    surface('Walker','c78866',.69)
    frame=Frame('River walk • crossing',0,-12.74,0,14)
    span,half=8.16,.84
    iron,rail='Gunmetal','Red lead'
    def deck(t):
        return 1.38+.36*t*t
    def cable(t):
        return 2.69+2.53*t*t

    # Each sling catches a floor beam between two planks. The walkway
    # sags much less than the main cables. Continue it over the abutments.
    for i in range(-45,45):
        t=(i+.5)/36
        frame.box(t*span,0,deck(min(1.,abs(t)))-.045,.221,1.68,.09,
                  'Pine boards • sun' if (i*17)%11<3 else 'Pine boards')
    for i in range(-9,10):
        x=span*i/9
        frame.box(x,0,deck(i/9)-.257,.145,2.06,.17,iron)
    for s in (-1,1):
        y=half*s
        for h,r,mat in ((-.151,.084,rail),(.35,.022,'Galvanised'),
                        (.69,.022,'Galvanised'),(1.02,.054,rail)):
            frame.line([(span*i/9,y,deck(min(1,abs(i/9)))+h) for i in range(-11,12)],r,mat)
        frame.line([(span*i/18,y,cable(i/18)) for i in range(-18,19)],.05,iron)
        for i in range(-8,9):
            t=i/9
            frame.tube((span*t,y,deck(t)-.31),(span*t,y,cable(t)),.028,'Galvanised')
            frame.box(span*t,y,deck(t)+.46,.068,.066,1.19,iron)
            frame.box(span*t,y,cable(t),.129,.119,.124,iron)
            if i in (-5,0,5) or (i==2 and s==1):
                h=deck(t)+1.135
                frame.tube((span*t,y,h-.11),(span*t,y,h+.07),.078,'Light',n=8)
                frame.tube((span*t,y,h+.07),(span*t,y,h+.107),.098,iron,.05,8)
                frame.light('Trail lamp',(span*t,y*.79,h+.06),17 if i in (0,2) else 12,.28)

    for s in (-1,1):
        # Masonry footings reach below the uneven rock surface.
        x=s*span
        frame.box(x+.82*s,0,-.62,2.67,2.58,3.92,'Gorge strata')
        for j in range(7):
            # Courses of granite wrap around the face towards the river.
            z=1.12-.434*j
            for k in range(3):
                frame.box(x+s*(k*.89+.82-.89),-1.296,z,.873,.121,.416,
                          'Dam wall' if (k+j)%3==2 else 'Concrete')
                frame.box(x-s*.506,(k-1)*.865,z,.11,.843,.416,
                          'Dam wall' if k==1 else 'Concrete')
            if j%2:
                frame.box(x+.18*s,-1.375,z,.19,.04,.087,'Pearl')
        frame.box(x+.82*s,0,-1.586,2.86,2.75,.3,'Basalt')
        frame.box(x+.82*s,0,1.46,2.79,2.69,.22,'Coping')
        frame.box(x,0,4.88,.295,2.27,.274,rail)
        frame.box(x,0,4.69,.29,.48,.115,iron)
        frame.box(x,0,4.613,.26,.44,.058,'Light')
        frame.light('Portal downlight',(x,0,4.51),52,.31,'ffce91',(x-s*.89,0,1.76))
        for y in (-half,half):
            frame.box(x,y,3.42,.254,.256,3.79,rail)
            frame.box(x,y,1.95,.43,.41,.77,iron)
            frame.box(x,y,5.23,.33,.34,.23,iron)
            frame.beam((x,0,4.87),(x,y,4.03),.128,.13,rail)
            frame.tube((x,y,5.22),(x+s*3.76,y*1.48,.651),.052,iron)
            frame.box(x+s*3.76,y*1.48,-.47,.69,.57,2.44,'Concrete')
            frame.tube((x+.74*s,y,1.58),(x+.74*s,y,2.78),.047,iron)
        for j in range(12):
            frame.box(x+s*(2.153+j*.278),0,.185-j*.076,.278,1.72,2.96-j*.155,'Concrete')
        for y in (-half,half):
            for u,h in ((1.82,1.74),(3.52,.916),(5.22,-.012)):
                frame.tube((x+s*u,y,h-.25),(x+s*u,y,h+.99),.047,iron)
            frame.line([(x+s*1.82,y,2.76),(x+s*5.22,y,.985)],.055,rail)

    # The pair have stopped at the upstream rail to watch the sluices.
    for x,a,coat,pack in ((.75,14,'Oilskin','Rucksack'),(1.65,-21,'Anorak','Blue steel')):
        f=frame.child(x,.34,deck(x/span),a)
        for s in (-1,1):
            foot=s*.13,s*.07
            f.box(*foot,.07,.143,.29,.138,'Basalt')
            f.tube((*foot,.11),(s*.088,.016,.82),.078,iron,.106,7)
            elbow=(s*.247,.212,1.114)
            f.tube((s*.185,.081,1.29),elbow,.092,coat,.076,7)
            f.tube(elbow,(s*.154,.43,1.073),.081,coat,.061,7)
            f.lump(s*.154,.456,1.083,.062,.08,.061,'Walker')
        f.lump(0,.053,1.059,.248,.184,.406,coat,n=10,bands=5)
        f.lump(0,-.113,1.139,.173,.131,.268,pack,n=9,bands=5)
        f.box(0,-.239,1.159,.193,.023,.036,'Pearl')
        f.lump(0,.097,1.5,.116,.125,.164,'Walker',n=9,bands=5)
        f.lump(0,.088,1.616,.136,.139,.099,'Pearl' if x<1 else 'Oilskin',n=9,bands=5)
    finish()


footbridge()


# --- The valley above the dam --------------------------------------------------------------------
#
# Laid out in the picture: `u` metres to the right of its centre and `v` metres above it. The shores of the
# reservoir with the farm, the penstocks and the woods are modelled. The mountains belong to the painted sky.

group('08  •  Upper valley')
lens = bd.Lens()
bd.air(dawn='c3a9b8', day='9dbfe0', evening='b3a0b8', dusk='6d6793', night='1f3159')
LAKE = level+scale*(6.44-level)
dice = Random(1907)
bare = []       # (u, v, radius) that the woods keep away from


def deep(v, z=LAKE):
    """How far away level ground at the height z appears at v."""
    return lens.d+(z-lens.z)*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)


def afloat(u, v):
    """A place on the lake."""
    return lens.x+u/lens.scale(deep(v), LAKE), deep(v), LAKE


def metre(v):
    """Model metres for one real metre. Whatever stands higher in the picture is drawn smaller."""
    return .105-.0125*(v-4.5)


class Slope:
    """Ground seen from the dam, from the foot at `low` up to a crest at `high`.

    line    (u, low, high, depth of the foot, gradient). Without a depth the foot is the shore of the lake.
    calm    (u, v, u, v, width) strips without gullies, for a road or a pipe."""

    def __init__(self, line, seed, relief=.8, calm=()):
        u, low, high, near, steep = zip(*line)
        self.us = np.linspace(u[0], u[-1], min(105, round((u[-1]-u[0])/.12)+1))
        soft = lambda q: np.convolve(np.pad(np.interp(self.us, u, q), 2, 'edge'), (.1, .2, .4, .2, .1), 'valid')
        self.low, self.high, steep = soft(low), soft(high), soft(steep)
        self.high = self.high+np.minimum(.13, .3*(self.high-self.low))*bd._fractal(self.us*1.4, self.us*0+seed, seed, 3)
        self.shore = shore = soft([q is None for q in near])
        fixed = [(a, q) for a, q in zip(u, near) if q is not None] or [(0., 0.)]
        foot = shore*deep(self.low)+(1-shore)*soft(np.interp(u, *zip(*fixed)))
        # The crest lies where the line of sight meets a slope of this gradient.
        sight = (focus*lens.s-self.high*lens.c)/(focus*lens.c+self.high*lens.s)
        back = (lens.z+lens.d*sight-lens.at(self.us, .5-self.low/lens.rise, foot)[1]+foot*steep)/(sight+steep)
        self.ts = np.linspace(0, 1, 37)
        U, T = np.meshgrid(self.us, self.ts, indexing='ij')
        V = self.low[:, None]+(self.high-self.low)[:, None]*T
        rough = bd._fractal(U*.75, V*1.15+seed, seed, 4)+.55*np.abs(bd._fractal(U*1.5+seed, V*.7, seed+3, 3))
        for a, b, c, e, r in calm:
            t = np.clip(((U-a)*(c-a)+(V-b)*(e-b))/((c-a)**2+(e-b)**2), 0, 1)
            rough = rough*(1-np.exp(-((U-a-t*(c-a))**2+(V-b-t*(e-b))**2)/r**2))
        room = np.clip((self.high-self.low)/1.6, 0, 1)[:, None]
        even = foot[:, None]+(back-foot)[:, None]*(1-(1-T)**(1+.5*np.minimum(1, steep/.35))[:, None])
        # No gully may cut below the level of the lake.
        self.D = np.where(shore[:, None] > .3, np.minimum(even+relief*room*rough*np.sin(pi*T)**.8, even+.7*np.maximum(0, deep(V)-even)),
                          even+relief*room*rough*np.sin(pi*T)**.8)

    def at(self, u, v, lift=0.):
        i = min(max((u-self.us[0])/(self.us[1]-self.us[0]), 0), len(self.us)-1.001)
        a, f = int(i), i-int(i)
        low, high = ((1-f)*q[a]+f*q[a+1] for q in (self.low, self.high))
        j = min(max((v-low)/max(.01, high-low), 0), 1)*(len(self.ts)-1.001)
        b, g = int(j), j-int(j)
        d = sum(self.D[a+m, b+n]*(f if m else 1-f)*(g if n else 1-g) for m in (0, 1) for n in (0, 1))
        x, z = lens.at(u, .5-v/lens.rise, d)
        return x, d, z+lift

    def draw(self, name, mat, paint):
        """paint(U, V, T) gives the shares of woodland, rock and mown grass."""
        T = self.ts
        U, V = np.meshgrid(self.us, T, indexing='ij')[0], self.low[:, None]+(self.high-self.low)[:, None]*T
        top = lens.at(U, .5-V/lens.rise, self.D)
        X, D, Z = top[0], self.D, top[1]
        # Lead the foot below the water and the crest down behind itself.
        rows = [(X[:, :1], D[:, :1]-.7, Z[:, :1]-.7), (X, D, Z), (X[:, -1:], D[:, -1:]+.7, Z[:, -1:]-.25), (X[:, -1:], D[:, -1:]+2.6, Z[:, -1:]-3.)]
        X, D, Z = (np.concatenate([r[k] for r in rows], 1) for k in range(3))
        n = X.shape[1]
        ob = grid_mesh(name, len(X)-1, n-1, lambda i, j: xyz(X[i, j], D[i, j], Z[i, j]), mat)
        tint = np.ones((*X.shape, 4))
        for k, share in enumerate(paint(U, V, np.broadcast_to(T, U.shape))):
            tint[:, 1:-2, k] = np.clip(share, 0, 1)
            tint[:, 0, k], tint[:, -2:, k] = tint[:, 1, k], tint[:, -3:-2, k]
        tint[..., 3] = self.shore[:, None]
        ob.data.attributes.new('Cover', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', tint.astype(np.float32).ravel())
        return ob


def ground(name, haze, sky=.04):
    """Pasture, forest floor, grey rock and hay stubble, with a pale rim where the lake was drawn down."""
    mat = surface(name, '87a04b', .9, texture=('4d6a2f', (.95, .95, 1.6), .035))
    g = bd._Graph(mat)
    grass = g.bs.inputs['Base Color'].links[0].from_socket
    cover = g.node('Attribute', attribute_name='Cover')
    share = g.node('SeparateXYZ', cover.outputs['Color'])
    speck = g.noise(3.4, 3.)
    stone = g.blend(g.node('MapRange', g.noise(1.3, 4., (1, 1, 2.6)), .35, .62).outputs[0], color('5c5c5a'), color('a49f95'))
    out = g.blend(g.math('MULTIPLY', share.outputs[0], .92), grass, g.blend(speck, color('23331c'), color('3d5228')))
    out = g.blend(share.outputs[2], out, g.blend(speck, color('a99c4a'), color('c4b566')))
    out = g.blend(g.node('MapRange', g.math('ADD', share.outputs[1], g.math('MULTIPLY_ADD', speck, .7, -.35)), .38, .62).outputs[0], out, stone)
    height = g.math('ADD', g.node('SeparateXYZ', g.node('NewGeometry').outputs['Position']).outputs[2], g.math('MULTIPLY_ADD', speck, .08, -.04))
    dry = g.math('MAXIMUM', g.node('MapRange', height, LAKE+.07, LAKE+.12).outputs[0], g.math('LESS_THAN', cover.outputs['Alpha'], .5))
    out = g.blend(dry, g.blend(speck, color('8d8272'), color('c8bca6')), out)
    g.set(g.bs.inputs['Base Color'], out)
    return bd._fade(mat, haze, sky)


HAZE = 13., .03, 34., .2
near_ground = ground('Alpine meadow', HAZE)

# The farm on the left lies in the evening sun. The slope sinks towards the gap where the sun comes up.
seterlia = Slope((
    (-21.5, 3.2, 8.0, 23.5, .4), (-18, 3.0, 7.7, 23.5, .4), (-15, 2.6, 8.1, 23.5, .42), (-12.5, 2.2, 7.6, 23, .4), (-10, 2.2, 7.4, 21, .38),
    (-8.4, 2.9, 7.3, 19.4, .36), (-7.4, 2.7, 7.2, None, .36), (-6.6, 2.85, 7., None, .36), (-5.6, 3.5, 6.6, None, .33), (-4.8, 3.9, 6.2, None, .29),
    (-4.2, 4.15, 5.85, None, .25), (-3.7, 4.4, 5.7, None, .22), (-3., 4.68, 5.66, None, .19), (-2.2, 5., 5.62, None, .16), (-1.5, 5.3, 5.52, None, .13), (-1.1, 5.44, 5.47, None, .1)),
    4, .8, ((-5.6, 4.2, -2.6, 5.2, .9),))
# On the right the pipes come down from the upper lake. The spur below them ends in a low point.
rorgata = Slope((
    (.1, 4.9, 4.93, None, .1), (.6, 4.82, 5.12, None, .14), (1.2, 4.75, 5.36, None, .17), (1.8, 4.7, 5.65, None, .24), (2.4, 4.62, 6., None, .32), (3.2, 4.45, 6.55, None, .43),
    (3.7, 4.3, 6.85, None, .48), (4.1, 4.2, 7.1, None, .52), (4.8, 3.9, 7.7, None, .55), (5.6, 3.5, 8.2, None, .55), (6.6, 2.85, 8.7, None, .55),
    (7.4, 2.7, 8.9, None, .54), (8.4, 2.9, 8.9, 19.4, .5), (10, 2.2, 8.6, 21, .46), (12.5, 2.2, 8.1, 23, .42), (15, 2.6, 8.4, 23.5, .44), (18, 3., 8.1, 23.5, .42), (21.5, 3.2, 8.6, 23.5, .44)),
    11, .8, ((3.2, 4.9, 5.1, 7.5, .5), (4., 4.55, 5.2, 4.5, .5)))
innsjo = Slope((
    (-5., 5., 5.4, None, .1), (-3.7, 5.35, 5.78, None, .12), (-2.4, 5.6, 6., None, .13), (-1.2, 5.72, 6.15, None, .14), (0, 5.8, 6.2, None, .14), (1.4, 5.74, 6.25, None, .15),
    (2.8, 5.6, 6.3, None, .15), (4.2, 5.25, 6.2, None, .14), (5.2, 5., 5.9, None, .12)), 23, .4)


def fields(U, V, T):
    """Mown strips around the farm, woods above them and rock along the gullies."""
    n = bd._fractal(U*.8, V*1.2, 31, 3)
    farm = np.exp(-(((U+4.1)/1.7)**2+((V-5.05)/.75)**2)**2)
    open_ = np.maximum(farm, np.maximum(np.exp(-((U+12.6)/2.1)**2-((V-5.7)/.8)**2), np.exp(-((U+16.4)/1.9)**2-((V-6.3)/.7)**2)))
    strips = (np.sin(9.*(U*.75+V*1.15)) > .1)*np.clip(3*open_-1.6, 0, 1)*np.clip((.95-T)*6, 0, 1)
    return .95-1.5*open_+.5*n, .9*np.clip(n*1.4-.25, 0, 1)*(1-open_)+.7*np.clip((T-.86)*5, 0, 1)*np.clip(n+.1, 0, 1), .8*strips


def forest(U, V, T):
    n = bd._fractal(U*.8, V*1.2, 37, 3)
    clear = np.maximum(np.exp(-((U-12.4)/1.6)**2-((V-6.)/.7)**2), np.exp(-((U-16.6)/1.6)**2-((V-6.6)/.6)**2))
    clear = np.maximum(clear, .8*np.exp(-(((U-4.7)-.55*(V-5.4))/.8)**2))
    return 1.-1.2*clear+.5*n, .95*np.clip(n*1.5-.2, 0, 1)*(1-clear), .5*clear*(np.sin(8*(U+V)) > .2)*(U > 9)


seterlia.draw('Glacial valley', near_ground, fields)
rorgata.draw('Glacial valley', near_ground, forest)
innsjo.draw('Wooded shore', near_ground, lambda U, V, T: (.8+0*U, .3*np.clip(bd._fractal(U*1.3, V*2., 3, 3), 0, 1), 0*U))


# --- Buildings. p(a, q, h) turns real metres to the right, inwards and up into the scene.

def local(at, m, turn=0.):
    (x, d, z), c, s = at, cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=True):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def panel(b, f, u, low, wide, tall, mat, out=.06):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


for i, (tone, glow) in enumerate((('ffc672', 2.4), ('f5a552', 1.6), ('', 0.), ('', 0.))):
    pane = surface('Farm window %d' % i, ('39434a', '39434a', '46525a', '2c343a')[i], .24, .1, glow=glow)
    if glow:
        pane.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


def timber(b, at, m, turn, w, l, eave, wall, roof, *, lit=.7, trim='f3eee2', base=-3.4, bays=3, floors=1, door=None, gable=False, rise=None, stack=True):
    """A Norwegian timber house with its ridge along the front. `gable` turns the end to the front."""
    p = local(at, m, turn)
    rise = rise or .36*(w if gable else l)+.4
    if base < .3:
        solid(b, p, [(base, w+.2, l+.2), (.3, w+.2, l+.2)], '8b8780')
    solid(b, p, [(.3, w, l), (eave, w, l)], wall, base > .2)
    along, across = (l, w) if gable else (w, l)
    r = (lambda e, s, h: p(s, e, h)) if gable else (lambda e, s, h: p(e, -s, h))
    for i in (-1, 1):
        end = [r(i*along/2, -across/2, eave), r(i*along/2, across/2, eave), r(i*along/2, 0, eave+rise)]
        b.face(end if i < 0 else end[::-1], wall)
        rim = [r(e*(along/2+.5), i*(s*across/2+(.5 if s else 0)), eave+rise*(1-s)-(.36*s if s else 0)+.12) for e, s in ((-1, 1), (1, 1), (1, 0), (-1, 0))]
        b.face(rim if i > 0 else rim[::-1], roof)
        for e in (-1, 1):
            x = e*(along/2+.52)
            board = [r(x, i*(across/2+.5), eave-.25), r(x, 0, eave+rise+.14), r(x, 0, eave+rise-.42), r(x, i*(across/2+.5), eave-.75)]
            b.face(board, trim or wall)
            b.face(board[::-1], trim or wall)
    walls = (lambda u, h, out: p(u, -l/2-out, h)), (lambda u, h, out: p(w/2+out, u, h)), (lambda u, h, out: p(-w/2-out, -u, h))
    for f, span, n in zip(walls, (w, l, l), (bays, 2 if bays else 0, 2 if bays else 0)):
        for k in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.92
                if f is walls[0] and k == 0 and door and i == n//2:
                    panel(b, f, u, .3, 1.8, 2.7, trim)
                    panel(b, f, u, .3, 1.2, 2.3, door, .12)
                    continue
                panel(b, f, u, 1.+2.7*k, 1.75, 1.85, trim)
                panel(b, f, u, 1.22+2.7*k, 1.2, 1.4, 'Farm window %d' % (dice.choice((0, 0, 1)) if dice.random() < lit else dice.choice((2, 3))), .12)
    if stack:
        solid(b, r if gable else p, [(eave+rise-.8, 1., 1., .18*along, 0), (eave+rise+1.2, .9, .9, .18*along, 0)], '8d5a48')
    return p


def hay_barn(b, at, m, turn, w=7., l=6.):
    """Dark logs on corner stones under a roof of turf."""
    p = local(at, m, turn)
    for a, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        solid(b, p, [(-3., .9, .9, .42*a*w, .42*q*l), (.7, .7, .7, .42*a*w, .42*q*l)], '8f8a82')
    timber(b, at, m, turn, w, l, 3.4, '5d432f', '71813f', base=.5, bays=0, trim='4a3626', stack=False)
    panel(b, lambda u, h, out: p(u, -l/2-out, h), 0, .5, 2., 2.4, '2b211a')


def room(slope, u, v, r, lift=0.):
    """A plot on a slope that the woods keep free."""
    bare.append((u, v, r))
    return slope.at(u, v, lift)


# The mountain farm: white house, red barn, storehouse, old hay barns up the hill, hay on its racks and the flock.
b = city_parts()
timber(b, room(seterlia, -4.05, 4.92, .7), metre(4.9), .22, 11, 7.5, 5.6, 'f3eee2', '4a4f57', floors=2, door='2f5f73', lit=1.)
p = timber(b, room(seterlia, -4.95, 5.12, .9), metre(5.1), .3, 19, 10, 5.4, '9a3022', '5d6168', bays=5, lit=.25)
panel(b, lambda u, h, out: p(u, -5-out, h), 0, .3, 4.4, 4.3, 'f3eee2', .3)
panel(b, lambda u, h, out: p(u, -5-out, h), 0, .5, 3.8, 3.9, '6f2419', .5)
hay_barn(b, room(seterlia, -3.32, 5.02, .4), metre(5), -.2, 6.4, 5.6)
hay_barn(b, room(seterlia, -5.62, 5.85, .45), metre(5.8), .3)
hay_barn(b, room(seterlia, -4.7, 5.72, .45), metre(5.7), .1, 6.4)
timber(b, room(seterlia, -2.72, 5.18, .4), metre(5.2), -.3, 8, 6, 3., 'b9782f', '71813f', lit=1.)
for u, v, tone in ((-3.8, 5.36, 'b3a457'), (-3.45, 5.3, 'c2b266'), (-3.1, 5.25, 'b3a457')):
    solid(b, local(seterlia.at(u, v), metre(v), .1), [(.3, 7., .4), (1.3, 7.6, 1.3), (2.1, 7.2, .5)], tone)
for k in range(34):
    u, v = (dice.uniform(-5.4, -4.5), dice.uniform(4.35, 4.85)) if k % 3 else (dice.uniform(-4.4, -3.6), dice.uniform(5.35, 5.65))
    q = local(seterlia.at(u, v), 1.05*metre(v), dice.uniform(0, 6))
    solid(b, q, [(.3, 1., .45), (.7, 1.3, .7), (1.15, 1.1, .5)], 'f1ebde')
    solid(b, q, [(.8, .35, .3, .8), (1.25, .25, .25, .9)], '3b332f')
# Two more holdings and their barns on wide screens.
for u, v, turn in ((-12.6, 5.7, .15), (-16.3, 6.3, .1), (12.3, 6., -.15), (16.6, 6.6, -.1)):
    land = seterlia if u < 0 else rorgata
    timber(b, room(land, u, v, .9), metre(v), turn, 11, 7.5, 5.6, 'f3eee2', '4a4f57', floors=2, door='7a2f24', lit=1.)
    timber(b, room(land, u-1.1, v+.12, .9), metre(v), turn-.2, 17, 9, 5.2, '8d2a20', '5d6168', bays=4, lit=.2)
    hay_barn(b, room(land, u+1.15, v+.25, .5), metre(v), turn+.2)
    hay_barn(b, room(land, u-.3, v+.7, .5), metre(v+.6), turn)
bd.veil(b, .08).draw('Seter', 0, 0, 0)

# The cabin on the point, with its boat.
b = city_parts()
at = room(rorgata, .95, 5.02, .5)
timber(b, at, .1, .25, 9.5, 6.5, 3.2, '8d2a20', '71813f', door='f3eee2', lit=1.)
q = local(afloat(.42, 4.86), .1, .9)
solid(b, q, [(.35, 1.8, 9.), (.6, 1.8, 9.)], 'a58f73')
for k in (-4, 0, 4):
    solid(b, q, [(-2., 2., .3, 0, k), (1.1, 2., .3, 0, k)], '6a5a49')
q = local(afloat(.05, 4.8), .13, .35)
rings(b, [[q(4.6*a*s, 1.5*c*s, h) for a, c in ((-.5, -.35), (0, -.5), (.35, -.3), (.5, 0), (.35, .3), (0, .5), (-.5, .35))] for h, s in ((-.2, .8), (.7, 1.))], 'f1ece0')
bd.veil(b, .07).draw('Cabin on the point', 0, 0, 0)

# --- The upper power station --------------------------------------------------------------------

works = city_parts()
at = room(rorgata, 3.02, 4.66, .9, .1)
p = timber(works, at, .105, -.12, 17, 9.5, 8.6, 'e9dcc0', '4a4f57', base=-4., bays=0, trim='d8cbb0', stack=False, rise=3.2)
for k in range(5):
    u = -6.4+3.2*k
    front = lambda a, h, out: p(a, -4.75-out, h)
    panel(works, front, u, 1.2, 2.3, 5.4, 'd8cbb0')
    panel(works, front, u, 1.5, 1.8, 4.8, 'Farm window 0', .12)
    panel(works, front, u, 1.5, .14, 4.8, '5a5a52', .18)
    for h in (2.6, 3.8, 5.):
        panel(works, front, u, h, 1.8, .13, '5a5a52', .28)
for u in (-2.4, 2.4):
    panel(works, lambda a, h, out: p(8.5+out, a, h), u, 1.5, 1.8, 4.8, 'Farm window 0')
panel(works, front, 0, 7., 9., .9, '3f5f58', .1)
solid(works, p, [(-4.5, 21, 5, 0, -6.6), (.1, 21, 5, 0, -6.6)], 'a7a299')
bd.veil(works, .06, .16).draw('Upper power station', 0, 0, 0)

pipes = city_parts()
steel, block = '74a393', 'b7b1a5'
top, foot_ = (5.02, 7.32), (3.3, 4.98)
bare.extend((top[0]+(foot_[0]-top[0])*k/16, top[1]+(foot_[1]-top[1])*k/16, .34) for k in range(17))
way = [rorgata.at(top[0]+(foot_[0]-top[0])*k/6, top[1]+(foot_[1]-top[1])*k/6) for k in range(7)]
for k, (x, d, z) in enumerate(way):
    for s in (-1, 0, 1):
        if k:
            i, j, h = way[k-1]
            pipes.tube((i+.2*s, j-.05, h+.2), (x+.2*s, d-.05, z+.2), .078, steel, n=8)
    pipes.block(x, d-.02, z-.3, .78, .24, .56, block)
at = room(rorgata, 5.08, 7.42, .55)
timber(pipes, at, .085, -.3, 11, 7, 5., 'd9d2c4', '4a4f57', bays=3, lit=1., base=-4., trim='b7b1a5', stack=False)
bd.veil(pipes, .08).draw('Penstocks from the upper lake', 0, 0, 0)


def pylon(b, at, tall, turn, mat='70777d'):
    """A lattice tower with two arms. Returns the ends of the arms."""
    x, d, z = at
    c, s = cos(turn), sin(turn)
    p = lambda a, q, h: (x+tall*(a*c-q*s), d+tall*(a*s+q*c), z+tall*h)
    r = .012*tall
    level_ = (0., .105), (.3, .068), (.55, .042), (.76, .026), (1., .008)
    for (h, w), (k, e) in zip(level_, level_[1:]):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            b.tube(p(i*w, j*w, h), p(i*e, j*e, k), r, mat, n=3)
        b.tube(p(-w, -w, h), p(e, -e, k), .7*r, mat, n=3)
        b.tube(p(w, -w, h), p(-e, -e, k), .7*r, mat, n=3)
    ends = []
    for h, w in ((.72, .2), (.86, .15)):
        for i in (-1, 1):
            b.tube(p(0, 0, h+.05), p(i*w, 0, h), .8*r, mat, n=3)
            b.tube(p(0, 0, h-.012), p(i*w, 0, h), .8*r, mat, n=3)
            b.tube(p(i*w, 0, h), p(i*w, 0, h-.05), .8*r, 'c9d3d6', n=3)
            ends.append(p(i*w, 0, h-.05))
    return ends


# The switchyard on its terrace beside the station, and the line that climbs over the shoulder.
yard = city_parts()
x, d, z = room(rorgata, 4.5, 4.42, .85)
q = pad = local((x, d, z+.22), .1, -.1)
solid(yard, q, [(-7., 19, 10), (0., 19, 10)], 'a7a299')
for a in (-6, 0, 6):
    for s in (-2.4, 2.4):
        yard.tube(q(a+s, 2., 0), q(a+s, 2., 7.6), .022, '8d9499', n=4)
    yard.tube(q(a-2.6, 2., 7.4), q(a+2.6, 2., 7.4), .024, '8d9499', n=4)
    for s in (-1.6, 0, 1.6):
        yard.tube(q(a+s, -.6, 0), q(a+s, -.6, 2.6), .02, '8d9499', n=4)
        yard.tube(q(a+s, -.6, 2.6), q(a+s, -.6, 4.), .03, 'b9674a', n=5)
        yard.tube(q(a+s, -.6, 4.), q(a+s, 2., 7.2), .008, '4a5055', n=3)
for a in (-5.4, 5.):
    solid(yard, q, [(0, 3.6, 2.4, a, -3.), (2.6, 3.6, 2.4, a, -3.)], '5f7178')
    solid(yard, q, [(.3, 4.8, 1.5, a, -3.), (2.2, 4.8, 1.5, a, -3.)], '4d5d63')
yard.block(*q(8.2, 3.6, 0), .035, .035, .6, '8d9499')
yard.block(*q(8.2, 3.6, 6.), .1, .1, .05, bd._spark('ffd9a0', 10.))
line = [[q(a, 2., 7.2) for a in (-6, -2, 2, 6)]]
for (u, v), tall in zip(((5.65, 5.35), (6.25, 6.6), (6.85, 7.75), (7.55, 8.72)), (2.1, 1.85, 1.6, 1.4)):
    line.append(pylon(yard, room(rorgata, u, v, .3, -.05), tall, -.35))
for one, two in zip(line, line[1:]):
    for (x, d, z), (i, j, h) in zip(one, two):
        points = [(x+(i-x)*t, d+(j-d)*t, z+(h-z)*t-.28*4*t*(1-t)) for t in (0, .25, .5, .75, 1)]
        for a, e in zip(points, points[1:]):
            yard.tube(a, e, .009, '4a5055', n=3)
bd.veil(yard, .08).draw('Switchyard and line', 0, 0, 0)


# --- Roads, woods and stones ------------------------------------------------------------------------

surface('Farm road', 'c2b69f', .85, texture=('948a78', (7, 7, 7), .012))
bd._fade(material('Farm road'), HAZE, .04)


def lane(slope, points, wide=.24):
    """A road cut into a slope through (u, v). Level from side to side, with a low wall on the lower edge."""
    way = bd._walk(points, .1)
    bare.extend((u, v, .2) for u, v, _, _ in way[::2])
    rows = []
    for u, v, a, c in way:
        x, d, z = slope.at(u, v, .05)
        i, j, _ = slope.at(u+.05*a, v+.05*c)
        n = hypot(i-x, j-d) or 1.
        s, t = (j-d)/n*wide/2, (x-i)/n*wide/2
        rows.append([(x+k*s, d+k*t, z+h) for k, h in ((-1, -.3), (-1, 0), (0, .01), (1, 0), (1, -.3))])
    return grid_mesh('Road bed', len(rows)-1, 4, lambda i, j: xyz(*rows[i][j]), 'Farm road')


lane(seterlia, ((-6.4, 3.35), (-5.4, 3.95), (-4.6, 4.3), (-3.9, 4.6), (-3.2, 4.92), (-2.5, 5.27), (-1.6, 5.44)), .22)
lane(seterlia, ((-3.9, 4.6), (-4.5, 4.62), (-4.85, 4.75), (-4.4, 4.82), (-3.7, 4.86), (-3.5, 5.0)), .17)
hairpins = ((3.6, 4.5), (4.1, 4.75), (5., 4.98), (5.4, 5.13), (5., 5.3), (4.25, 5.36), (3.98, 5.5), (4.3, 5.66), (5.3, 5.82), (5.8, 5.98), (5.4, 6.18), (4.8, 6.24),
            (4.52, 6.38), (4.85, 6.54), (5.6, 6.68), (6., 6.86), (5.75, 7.05), (5.45, 7.2), (5.3, 7.35))
lane(rorgata, hairpins, .19)
b = city_parts()
for land, u, v, turn, tone in ((rorgata, 4.75, 5.33, -.1, 'b8392a'), (seterlia, -4.35, 4.42, .6, '3c6f96')):
    q = local(land.at(u, v, .07), .115, turn)
    solid(b, q, [(.3, 4.4, 1.9), (1.05, 4.3, 1.9)], tone)
    solid(b, q, [(1.05, 2.8, 1.7, -.2), (1.75, 2., 1.5, -.2)], '2f3a42')
bd.veil(b, .07).draw('Cars on the hill road', 0, 0, 0)

rng.seed(505)
wood = Batch([bd._fade(foliage('Mountain spruce '+h, h), HAZE, .04) for h in ('17261f', '22362a', '2f4631', '40593a', '5f7a44', '86984c')])


def spruce(at, tall):
    """Overlapping tiers with ragged skirts."""
    p, phase, shade = xyz(*at)-up*.08*tall, rand(0., 2*pi), choose([0, 0, 1, 1, 2])
    for k in range(4):
        tip, rim = p+up*tall*(.44+.187*k), []
        for j in range(6):
            a = j*pi/3+phase+.5*k
            r = (.235-.047*k)*tall*rand(.74, 1.2)
            rim.append(p+xyz(r*cos(a), r*sin(a), tall*(.12+.21*k+rand(-.05, .03))))
        for j in range(6):
            wood.face([rim[j-1], rim[j], tip], min(4, shade+(k > 1)+choose([0, 0, 1])))


def birch(at, tall):
    """A round crown of three clumps, light on top."""
    p = xyz(*at)
    for k in range(3):
        a, r = 2.1*k+rand(0, 1), tall*rand(.17, .25)
        q = p+xyz(.18*tall*cos(a), .18*tall*sin(a), tall*(.4+.17*k))
        rows = [[q+xyz(r*g*rand(.85, 1.15)*cos(i*pi/3), r*g*rand(.85, 1.15)*sin(i*pi/3), r*h) for i in range(6)] for h, g in ((-.8, .5), (0, 1.), (.75, .6))]
        for lo, hi, shade in zip(rows, rows[1:], (3, 4)):
            for i in range(6):
                wood.face([lo[i-1], lo[i], hi[i], hi[i-1]], shade)
        wood.face(rows[-1], 5)


def planted(slope, share, count, left, right, tall):
    """Woods where share(u, v, t) allows them, clear of the buildings, the pipes and the roads."""
    for _ in range(count):
        u, t = rand(left, right), rand(.02, .985)
        low, high = np.interp(u, slope.us, slope.low), np.interp(u, slope.us, slope.high)
        v = low+(high-low)*t
        if high-low < .12 or rand(0, 1) > share(u, v, t) or any(hypot(u-a, 1.1*(v-c+.3*r)) < r for a, c, r in bare):
            continue
        h = tall*rand(.6, 1.25)*(1-.1*(v-4.5))
        # Keep the gaps open where the sun comes up and goes down.
        for a, limit in ((-3.71, 6.12), (3.72, 7.42)):
            if abs(u-a) < .75:
                h = min(h, (limit-v)/.74)
        if h > .16:
            (birch if rand(0, 1) < .05 else spruce)(slope.at(u, v), h)


near_ = lambda u, v, a, c, r, q: exp(-((u-a)/r)**2-((v-c)/q)**2)
patchy = lambda u, v: float(bd._noise(u*.9, v*1.4, 77))
planted(seterlia, lambda u, v, t: .95+.4*patchy(u, v)-1.5*near_(u, v, -4.1, 5.05, 1.9, .85)-1.4*near_(u, v, -12.6, 5.7, 2.2, .8)-1.4*near_(u, v, -16.4, 6.3, 2., .7), 3400, -20.5, -1.2, 1.)
planted(rorgata, lambda u, v, t: .95+.4*patchy(u, v)-1.4*near_(u, v, 12.4, 6., 1.8, .7)-1.4*near_(u, v, 16.6, 6.6, 1.8, .6), 3600, .3, 20.5, 1.)
planted(innsjo, lambda u, v, t: .8, 420, -4.6, 5., .75)
wood.flush('Forest canopy')

b = city_parts()
for land, count, left, right in ((seterlia, 90, -6.4, -1.2), (rorgata, 110, .2, 6.4), (innsjo, 50, -4., 4.)):
    for _ in range(count):
        u = dice.uniform(left, right)
        v = float(np.interp(u, land.us, land.low))+dice.uniform(-.02, .07)
        x, d, z = land.at(u, v)
        r, spin, flat = dice.uniform(.07, .24), dice.uniform(0, 6), dice.uniform(.5, .8)
        loops = [[(x+r*g*dice.uniform(.82, 1.18)*cos(spin+k*pi/3.5), d+.8*r*g*dice.uniform(.82, 1.18)*sin(spin+k*pi/3.5), z+r*h*flat) for k in range(7)]
                 for h, g in ((-.5, 1.), (.25, 1.05), (.75, .8), (1., .35))]
        rings(b, loops, dice.choice(('b3a99c', '9b9388', '857f78')))
bd.veil(b, .07).draw('Stones along the lake', 0, 0, 0)

for name, at, power, size in (('Farmyard light', seterlia.at(-4.3, 4.72, .5), 9, .3), ('Barn light', seterlia.at(-4.9, 4.98, .6), 6, .3), ('Cabin light', rorgata.at(.8, 4.97, .3), 5, .25),
                              ('Station light', rorgata.at(3., 4.55, .7), 12, .3), ('Switchyard light', pad(0, -4., 8.), 10, .3), ('Valve house light', rorgata.at(4.95, 7.3, .5), 6, .3)):
    lamp(name, xyz(*at), power, size)


# --- The painted mountains --------------------------------------------------------------------------

def plane(name, d, foot, haze, line, **options):
    return bd.mountains(name, [(u, v-foot) for u, v in line], d, .5-foot/lens.rise, haze=haze, **options)


# Three planes. All leave the gaps open where the sun comes up on the left and goes down on the right.
plane('Snøhorn', 132., 4.9, .52, (
    (-31, 10.), (-27, 10.6), (-24, 11.), (-20.5, 9.9), (-18, 10.6), (-16, 10.), (-13.5, 10.2), (-11, 10.3), (-9.4, 9.9), (-8, 9.3), (-6.6, 8.5), (-5.8, 7.9), (-4.9, 6.9), (-4.2, 6.2),
    (-3.6, 5.95), (-3.1, 6.3), (-2.3, 7.3), (-1.4, 8.2), (-.2, 8.6), (1.2, 8.9), (2.1, 8.4), (2.8, 7.7), (3.4, 7.2), (3.9, 7.15), (4.6, 7.7), (5.6, 8.6), (7, 9.3), (8.4, 9.2),
    (10, 9.6), (11.4, 10.1), (12.8, 9.6), (15, 10.), (17.6, 10.6), (19, 10.1), (22, 10.8), (26, 10.), (31, 10.8)),
    rock=('83869a', '5f6379'), cover=('6f7d74', '788470'), treeline=.2, snow=3.9, rugged=.85, mist=.35, sky=.25, seed=12, detail=.8, spread=7.)
tind = plane('Tverrtind', 106., 4.7, .3, (
    (-31, 9.6), (-26, 11.), (-22.5, 9.4), (-19.5, 10.6), (-17.3, 9.2), (-15, 10.7), (-13.2, 11.6), (-11.6, 10.), (-10.2, 8.8), (-8.8, 9.), (-7.6, 9.5), (-6.7, 8.7), (-5.8, 7.6), (-5, 6.8),
    (-4.3, 6.05), (-3.6, 5.7), (-2.9, 6.1), (-2.2, 7.1), (-1.5, 8.4), (-.95, 9.35), (-.5, 9.8), (0, 9.25), (.5, 8.3), (1., 8.1), (1.6, 7.9), (2.3, 7.3), (3., 6.8), (3.7, 6.65), (4.5, 7.1),
    (5.5, 7.9), (6.6, 8.9), (7.8, 9.7), (9., 9.5), (10.4, 8.5), (11.8, 8.9), (13.4, 10.6), (14.6, 11.4), (16.2, 10.), (18, 9.3), (20.5, 10.6), (24, 9.6), (31, 10.4)),
    rock=('8a8580', '55545c'), cover=('4c6547', '65774b'), treeline=.38, snow=4.1, rugged=1., mist=.3, sky=.12, seed=5, spread=7.5)
lia = plane('Skogåsen', 80., 4.5, .17, (
    (-31, 8.4), (-26, 8.8), (-21, 7.9), (-18, 8.5), (-15.5, 7.8), (-13, 8.1), (-11, 8.4), (-9, 8.1), (-7.2, 7.5), (-5.8, 6.7), (-4.9, 6.1), (-4.2, 5.8), (-3.5, 5.7), (-2.6, 5.9), (-1.6, 6.2),
    (-.5, 6.25), (.6, 6.3), (1.8, 6.4), (2.8, 6.6), (3.7, 6.75), (4.6, 7.3), (5.6, 8.), (6.8, 8.6), (8.6, 9.), (10.6, 8.6), (12.6, 8.1), (15, 8.7), (17.5, 8.2), (21, 8.9), (26, 8.5), (31, 9.)),
    rock=('7a756f', '504d50'), cover=('2b4233', '56683f'), treeline=.82, rugged=.8, canopy=.05, mist=.2, sky=.06, seed=21, spread=4.2, lights=(16, -18., 18.))


def upon(ridge_, u, t):
    """A point between the vertices of a painted slope, t from 0 at the crest to 1 at the foot."""
    us, points = ridge_.us, ridge_.points
    i, j = (u-us[0])/(us[1]-us[0]), min(max(t, 0.), .999)*ridge_.rows
    a, e = min(len(us)-2, max(0, int(i))), int(j)
    i, j = i-a, j-e
    return tuple((1-i)*((1-j)*points[a, e]+j*points[a, e+1])+i*((1-j)*points[a+1, e]+j*points[a+1, e+1]))


def wash(name, ridge_, tone, share):
    """Blend a colour into a painted slope. share(U, V) gives 0 to 1 over the picture."""
    points = ridge_.points
    T = .5-((points[..., 1]-lens.d)*lens.s+(points[..., 2]-lens.z)*lens.c)*focus/((points[..., 1]-lens.d)*lens.c-(points[..., 2]-lens.z)*lens.s)/lens.rise
    k = np.clip(share(ridge_.us[:, None], (.5-T)*lens.rise), 0, 1).ravel()[:, None]
    data = bpy.data.objects['Valley • '+name].data.attributes['Tint'].data
    rgba = np.empty(4*len(data), np.float32)
    data.foreach_get('color', rgba)
    rgba = rgba.reshape(-1, 4)
    rgba[:, :3] = rgba[:, :3]*(1-k)+np.array(color(tone)[:3])*k
    data.foreach_set('color', rgba.ravel())


# The horn above the lake keeps its snow down to the shoulders.
wash('Tverrtind', tind, 'f4f3f6', lambda U, V: (V-8.75+.75*bd._fractal(U*2.1, V*1.6, 9, 4)+.3*(U+.5))/.16*(np.abs(U+.4) < 2.4))


def cascade_down(b, ridge_, u, high, low, wide, mats_, sway=.05):
    """A fall from a hanging valley: a narrow lip, then strands that spread and fray."""
    n = 30
    find = lambda v: min((abs(lens.see(*upon(ridge_, u, t))[1]-(.5-v/lens.rise)), t) for t in (k/120 for k in range(120)))[1]
    d = min(upon(ridge_, u, find(high+(low-high)*k/6))[1] for k in range(7))-.6
    for s, (off, size, start, end, mat) in enumerate(((-.46, .09, .43, .95, 1), (-.29, .13, .3, 1., 0), (-.08, .19, 0., 1., 0), (.12, .16, .12, .98, 0), (.3, .12, .34, 1., 0), (.47, .08, .46, .93, 1))):
        edge = []
        for k in range(n+1):
            f = k/n
            # It strikes a ledge on the way and spreads.
            step = 1/(1+exp(-26*(f-.42)))
            open_ = .16+.2*f+.64*step
            mid = u+sway*(step-.2*f)+off*wide*open_+.008*sin(15*f+2.4*s)
            half = .5*wide*size*(.75+.5*open_)*(1+.25*sin(19*f+3*s))*(start <= f <= end)
            v = high+(low-high)*f
            edge.append([(lens.at(q, .5-v/lens.rise, d-.05*s)[0], d-.05*s, lens.at(q, .5-v/lens.rise, d-.05*s)[1]) for q in (mid-half, mid+half)])
        for k, ((a, c), (e, g)) in enumerate(zip(edge, edge[1:])):
            if start <= k/n < end:
                b.face([e, g, c, a], mats_[mat])


# Woods climb the painted ridge behind the modelled ones and thin out towards the open fell.
b, tones = city_parts(), []
for tone in ('1d2d24', '294032', '3a5437'):
    surface('Ridge spruce '+tone, tone, .9)
    tones.append(bd._fade(material('Ridge spruce '+tone), .15, .05))
for _ in range(5200):
    u, t = dice.uniform(-23, 23), dice.uniform(.06, .8)
    if dice.random() > .25+1.1*t+.6*float(bd._noise(u*.8, t*4., 61)) or (abs(abs(u)-3.7) < .7 and t < .3):
        continue
    x, d, z = upon(lia, u, t)
    h, spin = dice.uniform(.16, .3)/lens.scale(d, z), dice.uniform(0, 6)
    foot = [(x+.24*h*cos(k*pi/2+spin), d+.24*h*sin(k*pi/2+spin), z-.1*h) for k in range(4)]
    for k in range(4):
        b.face([foot[k], foot[(k+1) % 4], (x, d, z+h)], tones[(k+dice.randrange(2)) % 3])
b.draw('Valley • ridge woods', 0, 0, 0).visible_shadow = False
white = [surface('Foss • %d' % k, tone, .5) for k, tone in enumerate(('eaf3f6', 'c4d4dc'))]
for mat in white:
    bd._fade(mat, .2, .1)
b = city_parts()
for u, high, low, wide in ((.9, 8.32, 6.2, .27), (-6.35, 7.95, 7., .19), (12.3, 9.2, 8.1, .2), (-14.9, 9.7, 8., .22)):
    cascade_down(b, tind, u, high, low, wide, white, .07)
    wash('Tverrtind', tind, '35343c', lambda U, V: .8*np.exp(-((U-u-.05)/(.16+.1*(high-V)))**2)*np.clip((high+.12-V)/.2, 0, 1))
b.draw('Valley • falls', 0, 0, 0).visible_shadow = False
x, z = lens.at(.98, .5-6.2/lens.rise, 84.)
bd.plume('fall mist', x, 84., z, .8, mouth=.3, lean=-.1, wide=.6, haze=.3, seed=4)
