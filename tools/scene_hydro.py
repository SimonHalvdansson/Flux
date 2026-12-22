"""River station. Built with the shared helpers in landscapes.py."""
from math import exp, radians
from hillside import aim_camera, bevel, color

# Lift above the spillways to see the impoundment between the crest and the
# wooded bank. Keep the station windows clear at the standard portrait crop.
distance, elevation = 187, 18.5
angle = radians(elevation)
aim_camera(xyz(0, -distance*cos(angle), 4.4+distance*sin(angle)), elevation, 348)
for layer in sc.objects:
    if layer.name.startswith('Valley '):
        layer.parent = sc.objects['Sun and sky']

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

def shoreline(x):
    return 13.6-.069*x*x+.85*sin(.91*x)+.43*cos(1.53*x)

def reservoir(i,j):
    x=(i-60)*.19
    # Keep both ends underwater inside the concrete or the tree-covered
    # bank. An overlong sheet shows through behind the woods at high tilt.
    start=wall(x)+.94
    d=start+(shoreline(x)+2.74-start)*j/48
    return xyz(x,d,6.44+.011*sin(2*x+9*d)+.008*sin(2.4*x-16*d))
grid_mesh('Reservoir',120,48,reservoir,'Fjord')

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

# The reservoir curves away behind the crest. Keep the middle shoreline low
# to reveal water between the parapet and the mixed clumps of distant trees.
rng.seed(334)
surface('Moss bank','6e8048',.84,texture=('293922',(1.03,.86,1.3),.028))
def far_shore(x,s):
    d=shoreline(x)+s
    z=6.41+.34*(1-exp(-.85*s))+.13*sin(x*2.1+d)+.083*cos(.72*x-2*d)
    return xyz(x,d,z)
grid_mesh('Wooded shore',106,18,lambda i,j:far_shore(.25*i-13.25,j*.4-.74),'Moss bank')
for i in range(89):
    x=rand(-11.2,11.2)
    r=rand(.12,.57)
    p=far_shore(x,rand(-.18,.92))
    rock(p-up*r*.35,(r,r*.84,.55*r))
for i in range(246):
    p=far_shore(rand(-10.1,10.1),rand(.03,3.94))
    tuft(p-up*.072,rand(.18,.54),.35,29)
for center,n in ((-8.5,13),(-5.3,14),(-2.3,18),(1.1,7),(4.17,16),(7.4,15)):
    for j in range(n):
        x=center+rand(-1.48,1.48)
        h=rand(.67,2.13)+.079*abs(x)
        p=far_shore(x,rand(.46,3.3))-up*.12
        if j%6==3:
            birch(p,h*.75,1.1)
        else:
            pine(p,h,1.26)
leaves.flush('Birch canopy')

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
