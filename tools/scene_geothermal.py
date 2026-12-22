"""Icelandic geothermal station on a moss-covered lava field. Built by landscapes.py."""
from math import radians
from mathutils.noise import noise
from hillside import aim_camera, color, key, lighting, moments

wide = 'wide' in args
extent = 20.4 if wide else 13.4
rng.seed(372)
deck = .66

# The elevated view opens up the glacial trough and the space between the
# buildings and the first bend. Hold the inlet and the plume in either crop.
distance = 155. if wide else 170.
elevation = 12.2
angle = radians(elevation)
aim_camera(xyz(0,-distance*cos(angle),3.57+distance*sin(angle)),elevation,340)


def clamp(t):
    return max(0,min(1,t))


def fade(t):
    t = clamp(t)
    return t*t*(3-2*t)


def grain(x,y,seed=0):
    return noise((x,y,seed+1.23),noise_basis='PERLIN_NEW')


def valley_mist(mat,depth):
    # Airlight in the glacial valleys. Retain the rock's real normals for raking light.
    nt = mat.node_tree
    haze = nt.nodes.new('ShaderNodeEmission')
    tones = {'day':'b9d1ef','dawn':'e8c1c7','evening':'cac0d0','dusk':'916b9f','night':'3c5091'}
    for f,phase in moments:
        key(haze.inputs[0],'default_value',color(tones[phase],lighting[phase][4]),f)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = depth
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    nt.links.new(haze.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return mat


group('12  •  Volcanic highlands')
# Three rows of tuff peaks and a glacial trough. Looking up the valley, the ice
# runs out between the two darker ridges and the snow lies in narrow gullies.
tuff = valley_mist(surface('Tuff','4e505e',.83,texture=('292834',(1.4,.51,.88),.038)),.225)
ash = valley_mist(surface('Ash','45414b',.9,texture=('2e2c35',(1.62,.61,.34),.061)),.126)
massifs = [
    (-27,56,9.7,13,3.35),(-22,45,6.2,9,2.5),(-23,29,6.3,7,1.97),
    (22.2,55.5,7.7,12,3.41),(27,41,7.1,9,2.56),(22.8,32,6.4,8,2.25),
    (-16,53,7,10,3.55),(-10,59,5.9,7,2.68),(-5.86,61.5,4.25,8,2.72),
    (3.11,56,5.52,7.44,4.33),(7.36,55.7,4.8,6.7,2.85),(14.1,57,4,11,3.15),
    (-6.11,49.6,5.41,5.16,2.12),(-13.2,43.5,5.47,9.7,3.06),(-7.51,38.8,5.6,7,3.39),(-3.21,36,4,7,2.45),
    (.52,45,4.3,7.2,3.74),(4.39,42.2,7.07,8,3.28),(9.95,38.3,6.72,7,3.54),
    (16,39,7.8,8.3,3.68),(-14.7,28.44,7.61,5.7,2.1),(-2.51,29.4,5.9,6,2.01),
    (6.58,28.2,4.04,6,1.46),(15.68,26.2,4.21,5,1.87),
]


def mountain(x,d):
    fold = grain(x*.48,d*.2)
    run = x + .43*fold + .24*grain(x*.94,d*.39) + .063*grain(x*3.4,d*1.77)
    u = run + .55*sin(.37*d)
    z = max(h*min(1,1.18-.82*abs((u-a)/w)-.72*abs((d-b)/l)) for a,b,w,l,h in massifs)
    # Snowfields feed a tongue of ice. Lateral moraines make a trough for the flow.
    axis = -2.1+.25*(d-56)+.35*sin(d*.63)
    ice = exp(-.71*((x-axis)/5.28)**2) * fade((d-47)/8)
    shelf = .35 + 1.32*ice + .047*grain(x*.95,d*.53,12) + .051*grain(x*6.61,d*1.26,23)
    # Rough out a succession of crevasses across the flow and darker seams
    # of scree that follow the turn in the valley.
    if d>48:
        across = x-axis+.24*fold
        fissure = grain(across*.64, d*1.41 + .11*across*across, 21)
        moraine = grain(across*2.7+.74*fissure, d*.21, 33)
        moraine += .47*grain(across*8.3,d*1.83,32)
        shelf += ice * (.106*fissure + .072*moraine)
    relief = .106*grain(x*1.1,d*.5,6) + .102*grain(x*4.61,d*.84) + .047*grain(x*8.4,d*2.3)
    relief += .044*grain(x*13.4,d*5.67)
    ridge = .15+z+.18*fold+relief
    height = max(ridge,shelf) - max(0,d-66)*.25
    if d>48:
        tongue = fade((shelf-ridge+.10)/.28)*fade((ice-.16)/.09)
        firn = tongue*fade((d-57-.43*fold+.62*moraine+fissure)/3.6)
        firn += (.31+.41*fissure)*tongue*fade((moraine+.29)*1.46)*(1.-firn)
        tongue *= 1.-.44*fade((moraine+.03)*1.88)
        striation = x+.265*d+fold*.47
        snow = height+.76*grain(striation*1.9,d*.66)+.53*grain(x*4.26,d*1.92)
        snow += .36*grain(striation*7.1,d*2.31)+.22*grain(striation*11.2,d*4.26)
        cover = fade((snow-2.51-.22*max(0,run+3.1))/.56)*fade((.5-run)/.51)
        return height,0,(tongue,max(firn,cover),0.)
    slope = grain(x*.66,d*.26,31)+.18*grain(x*4,d*3,1)
    return height,1,(0.,0.,fade((slope+.48-(d-21)*.042)/.51))


def deposit(mat,channel,tone,amount):
    # Interpolate snow, glacial ice and moss between vertices. In particular,
    # the blue tongue cuts diagonally across the long faces of the trough.
    nt = mat.node_tree
    attr = nt.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = channel
    mix = nt.nodes.new('ShaderNodeMixRGB')
    strength = nt.nodes.new('ShaderNodeMath')
    strength.operation = 'MULTIPLY'
    field = attr.outputs['Fac']
    if channel == 'Firn':
        # Break up the transition with the same mineral grain as the substrate.
        grain = nt.nodes.new('ShaderNodeMath')
        grain.operation = 'MULTIPLY_ADD'
        nt.links.new(nt.nodes['Noise Texture'].outputs['Fac'],grain.inputs[0])
        grain.inputs[1].default_value = .76
        nt.links.new(field,grain.inputs[2])
        edge = nt.nodes.new('ShaderNodeMapRange')
        edge.interpolation_type = 'SMOOTHSTEP'
        nt.links.new(grain.outputs[0],edge.inputs[0])
        edge.inputs[1].default_value = .46
        edge.inputs[2].default_value = 1.19
        field = edge.outputs[0]
    nt.links.new(field,strength.inputs[0])
    strength.inputs[1].default_value = amount
    nt.links.new(strength.outputs[0],mix.inputs[0])
    base = nt.nodes['Principled BSDF'].inputs['Base Color']
    nt.links.new(base.links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(tone)
    nt.links.new(mix.outputs[0],base)


def terrain(name,w,nx,ny,start,end,sample,mats,channels):
    palette = []
    fields = [[] for _ in channels]
    def vertex(i,j):
        d = start+(end-start)*j/ny
        x = (w+2.5)*(1+max(0,d)/focus)*(2*i/nx-1)
        z,idx,weights = sample(x,d)
        for field,weight in zip(fields,weights):
            field.append(weight)
        if i<nx and j<ny:
            palette.append(idx)
        return xyz(x,d,z)
    land = grid_mesh(name,nx,ny,vertex,mats)
    land.data.polygons.foreach_set('material_index',palette)
    for channel,values in zip(channels,fields):
        attr = land.data.attributes.new(channel,'FLOAT','POINT')
        attr.data.foreach_set('value',values)
    return land


deposit(tuff,'Ice','7ea6cb',.95)
deposit(tuff,'Firn','e2def2',.96)
deposit(ash,'Lichen','655e38',.70)

moss = [
    surface('Olivine','808d2d',.85,texture=('394621',(2.62,2.34,3.23),.072)),
    surface('Reindeer moss','8f9935',.78,texture=('526521',(3.9,3.6,5.1),.044)),
    surface('Heath','7e7328',.88,texture=('49391e',(3.53,3.6,4.1),.086)),
]
crust = [
    surface('Vesicular lava','514d49',.8,texture=('211c1b',(4.5,4.2,5.1),.101)),
    surface('Obsidian','343039',.65,texture=('191822',(3.1,3.8,5.27),.081)),
]
for mat in moss:
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value = .066


def grade(d):
    return 1.68+.029*(d+4-sqrt((d+4)**2+3))


def floor_height(d):
    return grade(d) - 1.12 + .023*min(0,d)


def lava_level(x,d):
    # Rounded lava pillows with very small angular scoria exposed at the edges.
    edge = max(fade((-d+1)/8),fade((abs(x)-9.5)/4.8),fade((d-14)/7))
    ridge = 1-abs(grain(.76*x,.47*d,6))
    folds = 1-abs(grain(1.76*x+.46*ridge,1.01*d,9))
    lumps = .44*ridge+.27*folds+.108*grain(2.62*x,1.51*d)+.065*grain(5.4*x,d*3.93)
    wave = .84*grain(.194*x,.146*d,2) + .33*sin(x*.46-d*.18)
    h = floor_height(d)+edge*(wave+lumps-.5)+.077*grain(.7*x,d)
    if d>15:
        h += fade((d-15)/9)*(.23+.25*sin(.71*x+.29*d)+.21*grain(.83*x,.26*d,5))
    return h


# The near edge of the glacial mesh used to overhang hollows in the lava
# field. Give both meshes the same rolling profile through the transition,
# then tuck the last rows under each other on opposite sides of the join.
def foothills(x,d,near,far):
    seam=23.6+.82*sin(.41*x)+.43*cos(.96*x+.291)
    u=fade(.5+(d-seam)/7.8)
    return near+(far-near)*u,u


def trough(x,d):
    z,idx,weights=mountain(x,d)
    if d<29:
        z,u=foothills(x,d,lava_level(x,d),z)
        z-=.41*(1-u)**2
    return z,idx,weights


def seep(x,d):
    # The two lobes of a small mineral spring share an irregular silica rim.
    u,v=(x-14.04)/1.99,(d-11.93)/2.21
    lateral=v+.31*u
    a=sqrt((u-.22)**2+1.69*lateral*lateral)
    b=sqrt((u+.48)**2+1.31*(lateral+.18)**2)+.36
    return min(a,b)+.187*grain(x*1.42,d*.85,7)+.057*grain(x*3.4,d*2.3,5)


def field(x,d):
    z=lava_level(x,d)
    if d>18:
        z,u=foothills(x,d,z,mountain(x,d)[0])
        z-=.41*u*u
    clay=sinter=pool=0.
    if 9.<x<19. and 7.<d<17.:
        r=seep(x,d)
        clay=fade((1.44-r)/.44)
        sinter=fade((1.24-r)/.27)
        pool=fade((.976-r)/.173)
        rim=.173+.125*grain(x*2.2,d*1.9,11)
        z+=fade((1.76-r)/.62)*(.645+rim*(1-pool)-z)
    return z,0,(fade((d-14.5-.93*sin(x)-.27*sin(4*x))/4.),clay,sinter,pool)


terrain('Glacial valley',27,806,286,19,70,trough,[tuff,ash],['Ice','Firn','Lichen'])

group('12  •  Eldhraun')
soil = surface('Moss and clinker','888d3c',.95,texture=('364020',(5.8,5.22,4.7),.056))
nt = soil.node_tree
tex = nt.nodes.new('ShaderNodeTexNoise')
tex.inputs['Scale'].default_value = .48
tex.inputs['Detail'].default_value = 5.8
tex.inputs['Roughness'].default_value = .595
nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],tex.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = .371
ramp.color_ramp.elements[0].color = color('312925')
ramp.color_ramp.elements[1].position = .582
ramp.color_ramp.elements[1].color = color('7c8828')
ramp.color_ramp.elements.new(.449).color = color('55481f')
nt.links.new(tex.outputs[0],ramp.inputs[0])
mottling = nt.nodes.new('ShaderNodeMixRGB')
mottling.inputs[0].default_value = .145
nt.links.new(ramp.outputs[0],mottling.inputs[1])
nt.links.new(nt.nodes['Color Ramp'].outputs[0],mottling.inputs[2])
nt.links.new(mottling.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
deposit(soil,'Heath','4b462e',.81)
deposit(soil,'Clay','986232',.73)
deposit(soil,'Silica','c3b597',.84)
deposit(soil,'Spring','46898b',.964)
wet=nt.nodes.new('ShaderNodeAttribute')
wet.attribute_name='Spring'
gloss=nt.nodes.new('ShaderNodeMath')
gloss.operation='MULTIPLY_ADD'
gloss.inputs[1].default_value=-.484
gloss.inputs[2].default_value=.95
nt.links.new(wet.outputs['Fac'],gloss.inputs[0])
nt.links.new(gloss.outputs[0],nt.nodes['Principled BSDF'].inputs['Roughness'])
terrain('Lava field',extent+1.8,409 if wide else 323,591,-76 if wide else -111,29,
        field,[soil],['Heath','Clay','Silica','Spring'])

# Natural silk finish over spiral-jointed insulation.
silver = surface('Aluminium jacket','dce0e4',.193,.86,('b1b7bf',(1.12,1.76,21),.00158))
steel = surface('Stainless bands','afb6c0',.28,.81)
gasket = surface('Pipe seam','44434b',.48,.57)
surface('Safety ochre','f9a438',.33,.37)
surface('Plate','596473',.29,.78)
surface('Plinth','b9aaa1',.66,texture=('88786c',(4,4,3),.021))
surface('Timber','d69c66',.45,texture=('805332',(16,14,.46),.007))
surface('Charcoal larch','5a5555',.52,texture=('322f31',(10,7,.84),.009))
surface('Roof zinc','697284',.46,.55,('394459',(4,3,2),.006))
surface('Generator','567572',.34,.42)
surface('Lamp glass','ffe3a0',glow=7.2)
surface('Hall glow','ffb65b',glow=.66)


def duct(path,r,mat=silver,fillet=.24):
    # Round elbows with tangent-continuous straight runs.
    pts = [xyz(*p) for p in path]
    curve = [pts[0]]
    for i,p in enumerate(pts[1:-1],1):
        u = p+(pts[i-1]-p).normalized()*min(fillet,(pts[i-1]-p).length*.47)
        v = p+(pts[i+1]-p).normalized()*min(fillet,(pts[i+1]-p).length*.47)
        for j in range(10):
            t = j/9
            curve.append((1-t)**2*u+2*t*(1-t)*p+t*t*v)
    curve.append(pts[-1])
    # Carry a rotation-minimising frame around each bend.
    ts = [(curve[min(i+1,len(curve)-1)]-curve[max(i-1,0)]).normalized() for i in range(len(curve))]
    axis = ts[0].orthogonal().normalized()
    frames = []
    for i,tangent in enumerate(ts):
        axis = (axis-axis.dot(tangent)*tangent).normalized()
        frames.append((axis,tangent.cross(axis)))
    def point(i,j):
        u,v = frames[j]
        return curve[j] + r*(cos(i*pi/12)*u+sin(i*pi/12)*v)
    return grid_mesh('Insulated elbow',24,len(curve)-1,point,mat)


# One centreline for both cameras. Let the mains sweep into the station with a
# little mossy ground still visible beyond the far side of the first bend.
waypoints = [
    (-112,17.6,-.23),(-40,1.1,-.21),(-23,-1.61,0),
    (-12,4.8,.94),(-7.43,7.1,0),(-.25,3.28,0)
]


def route(d):
    for (a,u,s),(b,v,t) in zip(waypoints,waypoints[1:]):
        if d<=b:
            f = (d-a)/(b-a)
            return u+(v-u)*fade(f)+(b-a)*f*(1-f)*(s*(1-f)-t*f)
    return waypoints[-1][1]


jacket = .244
offset = 1.34*jacket+.093
separators = (4.72,7.32)


def tangent(d):
    return (route(d+.006)-route(d-.006))/.012


def trace(d,sign):
    # Fan out after the final bend. Enter each separator square to
    # the platform and pass above its front edge, below the outlets.
    fork,center,_ = waypoints[-1]
    if d>fork:
        start = center+sign*offset
        x = separators[0 if sign<0 else 1]
        return xyz(start+(x-start)*fade((d-fork)/3.96),d,grade(d)+.328)
    side = xyz(1,-tangent(d),0).normalized()
    return xyz(route(d),d,grade(d)+.328*fade((d+6)/5.75)) + side*(sign*offset)


def ring(d,sign):
    axis = (trace(d+.012,sign)-trace(d-.012,sign)).normalized()
    side = axis.cross(up).normalized()
    return trace(d,sign),axis,side,axis.cross(side),jacket


def main_pipe(start,end,sign,steps,sides):
    rings = [ring(start+(end-start)*i/steps,sign) for i in range(steps+1)]
    def sample(i,j):
        p,axis,u,v,r = rings[j]
        return p+(u*cos(i*pi*2/sides)+v*sin(i*pi*2/sides))*r
    pipe = grid_mesh('Steam main',sides,steps,sample,silver)
    # Each short section is a separate mobile draw surface. Give neighbouring
    # sections matching end normals so the reflected stripe crosses the joints.
    pipe.data.normals_split_custom_set_from_vertices([
        (vertex.co-rings[k%(steps+1)][0]).normalized()
        for k,vertex in enumerate(pipe.data.vertices)
    ])


group('10  •  Cross-country pipeline')
for sign in (-1,1):
    main_pipe(-106,-26,sign,158,32)
    d, k = -105,0
    while d<3.83:
        p,t,u,v,r = ring(d,sign)
        rod(p-t*r*.029,p+t*r*.029,r*1.009,gasket,n=36)
        rod(p+t*r*.029,p+t*r*.061,r*1.012,steel,n=36)
        if k%2==0:
            z = field(p.x*C-p.y*S,p.x*S+p.y*C)[0]
            depth = max(.27,p.z-r-z+.43)
            az = atan2(u.y,u.x)
            support = p-up*(r+.13)
            box(support-up*depth*.5,(2.15*r,1.52*r,depth),'Plinth',.019,az)
            box(support+up*.054,(1.74*r,1.3*r,.17),'Plate',.015,az)
            box(support-up*(depth-.04),(2.45*r,1.73*r,.22),'Plinth',.028,az)
            if (sign<0 and k%6==2) or (sign>0 and k in (34,40,46)):
                a = support+sign*u*r*1.58
                chin = a+up*(r*2.42+.19)
                rod(support,a,.067*r,steel,n=8)
                rod(a,chin,.059*r,'Plate',n=8)
                box(chin,(.17*r,.24*r,.17*r),'Light',.018,az)
                box(chin+up*r*.123,(.21*r,.27*r,.054*r),'Plate',.013,az)
                lamp('Cradle light',chin-sign*u*r*.24,61*r*r,.31*r,'ffb456')
                lamp('Pipe wash',chin-sign*u*r*.36,132*r*r,.77*r,'ffbd62',p-sign*u*r*.43)
        d += 1.23+1.24*r
        k += 1

group('09  •  Station inlet')
for sign in (-1,1):
    for i in range(20):
        main_pipe(-26+i*1.5,-24.5+i*1.5,sign,7,32)

group('09  •  Powerhouse')
# Turn the whole hall, including the generator beds, about its front
# corner. Each bay is square to the gable and shares the same eaves.
heading = radians(27)
front = xyz(cos(heading),sin(heading),0)
backward = xyz(-sin(heading),cos(heading),0)


def hall(u,v,h):
    return xyz(-5.32,2.27,deck+h)+u*front+v*backward


def beam(a,b,width,m):
    return rod(hall(*a),hall(*b),width,m,n=8)


def panel(title,points,m):
    return mesh(title,[hall(*v) for v in points],[tuple(range(len(points)))],m)


box(hall(3.5,3.05,-.216),(7.13,6.21,.476),'Plinth',.024,heading-yaw)
panel('Gable end',[(0,0,0),(0,0,2.53),(0,6.1,2.53),(0,6.1,0)],'Charcoal larch')
panel('East end',[(7,0,0),(7,6.1,0),(7,6.1,2.53),(7,0,2.53)],'Charcoal larch')
panel('Larch floor',[(0,0,0),(7,0,0),(7,6.1,0),(0,6.1,0)],'Floor')
panel('Lit interior',[(0,5.98,0),(7,5.98,0),(7,5.98,2.43),(0,5.98,2.43)],'Hall glow')
panel('Lit east wall',[(6.94,.24,.23),(6.94,5.84,.23),(6.94,5.84,2.34),(6.94,.24,2.34)],'Hall glow')
for i in range(2):
    root = i*3.5
    top = 3.55
    wall = [(root,0,0),(root+3.5,0,0),(root+3.5,0,2.47),(root+1.75,0,top),(root,0,2.47)]
    panel('Full-height glazing',wall,glazing)
    for a,b in zip(wall,wall[1:]+wall[:1]):
        beam(a,b,.145,'Timber')
    for j in range(1,6):
        u = j*3.5/6
        beam((root+u,-.03,0),(root+u,-.03,2.47+1.08*(1-abs(u-1.75)/1.75)),.031,trim)
    for z in (.12,.83,1.79,2.43):
        beam((root,-.036,z),(root+3.5,-.036,z),.037,trim)
    for sign in (-1,1):
        # Stop both inner falls at the same valley gutter.
        inner = (sign>0) == (i==0)
        a = root+1.75
        b = a+sign*(1.75 if inner else 1.88)
        eave = top+.12-(top+.12-2.46)*abs(a-b)/1.88
        roof = [(a,-.29,top+.12),(b,-.29,eave),(b,6.19,eave),(a,6.19,top+.12)]
        panel('Standing seam',roof if sign>0 else roof[::-1],'Roof zinc')
        beam(roof[0],roof[1],.103,'Timber')
        if not inner or i==0:
            beam(roof[1],roof[2],.063,steel)
        for j in range(18):
            d = -.24+j*.37
            beam((a,d,top+.14),(b,d,eave+.02),.017,steel)
    beam((root+1.75,-.32,top+.13),(root+1.75,6.25,top+.13),.058,steel)
    panel('High window',[(root,5.94,2.41),(root+1.75,5.94,3.48),(root+3.5,5.94,2.41)],'Hall glow')
    beam((root+.16,2.13,2.13),(root+3.34,2.13,2.13),.052,'Lamp glass')
    group('10  •  Gallery machinery')
    for j in range(3):
        u = root+.67+j*1.08
        p = hall(u,.89,2.22)
        ball(p,(.087,.087,.056),'Lamp glass')
        lamp('Hall pendant',p-up*.04,33,.62,'ffad54',hall(u,1.88,.36))
        beam((u,.89,2.22),(u,.89,2.93),.012,trim)
    a,b = hall(root+.2,1.81,.77),hall(root+3.07,1.81,.77)
    rod(a,b,.46,'Generator',.29,n=32)
    for j in range(7):
        t = .05+.136*j
        rod(a.lerp(b,t),a.lerp(b,t+.028),.504-.178*t,'Brass',n=32)
    beam((root+.11,1.11,.41),(root+3.39,1.11,.41),.046,'Plate')
    for j in range(7):
        u = root+.22+j*.51
        beam((u,1.11,.02),(u,1.11,.42),.017,'Safety ochre')
    for j in range(2):
        u = root+.7+1.87*j
        box(hall(u,1.81,.22),(.52,1.11,.49),'Plate',.023,heading-yaw)
    for t in (.41,1.22,2.81):
        u = root+t
        beam((u,2.08,.19),(u,2.08,1.43),.064,steel)
        beam((u,2.08,1.43),(u+.44,2.08,1.43),.064,steel)
        beam((u+.44,2.08,1.43),(u+.44,2.08,.85),.064,steel)
    for j in range(3):
        u = root+.28+j*1.18
        beam((u,3.91,.01),(u,3.91,2.37),.11,'Charcoal larch')
    beam((root+.12,3.83,1.8),(root+3.41,3.83,1.8),.094,'Generator')
    for v in (.42,2.17,4.16):
        beam((root,v,2.45),(root+3.5,v,2.45),.065,'Timber')
        beam((root,v,2.45),(root+1.75,v,3.42),.068,'Timber')
        beam((root+3.5,v,2.45),(root+1.75,v,3.42),.068,'Timber')
        beam((root+1.75,v,2.45),(root+1.75,v,3.48),.053,'Timber')
    group('09  •  Powerhouse')

group('10  •  Cladding')
for j in range(8):
    d = .4+j*.72
    beam((6.87,d,0),(6.87,d,2.41),.068,'Timber')
for z in (.61,1.94):
    beam((6.87,.39,z),(6.87,5.68,z),.091,'Generator')
for j in (0,1):
    box(hall(6.36,2.99+.84*j,.62),(.61,.77,1.2),'Generator',.021,heading-yaw)
    ball(hall(6.36,2.99+.84*j,1.27),(.27,.31,.19),'Aluminium')
for j in range(44):
    d = .14*j
    beam((-.018,d,0),(-.018,d,2.45),.031,'Charcoal larch')
for j in range(8):
    d = .31+j*.692
    panel('Side light',[(-.065,d,.42),(-.065,d+.53,.42),(-.065,d+.53,1.28),(-.065,d,1.28)],'Strip')
    beam((-.082,d+.26,.42),(-.082,d+.26,1.28),.021,trim)
    beam((-.081,d,.88),(-.081,d+.53,.88),.023,trim)

# A shorter workshop gable steps down towards the pedestrian entrance.
def shed(x,d,w,h,depth):
    def point(u,v,z):
        return xyz(x+u,d+v,deck+z)
    wall = [(-w,0,0),(w,0,0),(w,0,h),(0,0,h+.64),(-w,0,h)]
    mesh('Service wing',[point(*p) for p in wall],[tuple(range(5))],'Charcoal larch')
    mesh('Workshop rear',[point(u,depth,z) for u,_,z in wall[::-1]],
         [tuple(range(5))],'Charcoal larch')
    slab(x,d+depth*.5,deck-.231,2*w+.167,depth+.092,.47,'Plinth')
    slab(x,d-.31,deck-.127,1.16,.646,.211,'Plinth')
    for side in (-1,1):
        slab(x+side*w,d+.5*depth,deck+h*.5,.11,depth,h,'Charcoal larch')
        a = point(0,-.16,h+.69)
        b = point(side*(w+.11),-.16,h)
        roof = [a,b,b+xyz(0,depth+.28,0),a+xyz(0,depth+.28,0)]
        mesh('Workshop roof',roof,[(0,1,2,3) if side>0 else (3,2,1,0)],'Roof zinc')
        rod(a,b,.073,'Timber')
        rod(b,roof[2],.04,steel)
        for j in range(12):
            q = xyz(0,(depth+.21)*j/12,0)
            rod(a+q,b+q,.015,steel,n=8)
    slab(x,d-.047,deck+h*.5,.86,.16,h,'Timber')
    slab(x,d-.14,deck+h*.46,.68,.051,h*.92,'Plate')
    slab(x,d-.18,deck+h*.59,.47,.029,h*.47,'Strip')
    slab(x,d-.20,deck+h*.59,.044,.037,h*.49,trim)
    slab(x,d-.22,deck+h+.04,.39,.078,.069,'Light')
    lamp('Porch',point(0,-.33,h),2.89,.31,'ffc679')


shed(-9.11,8.08,.89,1.87,4.39)
shed(-6.14,11.56,1.68,2.13,4.18)

group('09  •  Steam separation')
slab(4.29,10.47,2.01,7.70,4.18,2.95,'Charcoal larch')
slab(4.29,10.47,3.52,7.91,4.39,.23,'Roof zinc')
slab(4.29,10.47,.471,7.88,4.31,.378,'Plinth')
slab(5.94,5.92,.53,6.93,5.86,.26,'Plinth')
slab(5.95,6.055,1.48,6.66,4.29,.23,'Plate')
for x in (3.02,4.62,7.17,8.88):
    for d in (4.31,7.42):
        slab(x,d,1.07,.18,.19,.82,'Plate')
for x in separators:
    d = 5.17
    a = xyz(x,d,1.58)
    rod(a,xyz(x,d,5.47),.754,silver,n=64)
    rod(a,xyz(x,d,1.89),.782,steel,n=64)
    group('10  •  Separator details')
    ball(xyz(x,d,5.46),(.749,.749,.46),silver)
    for h in (1.91,2.71,3.46,4.19,4.94,5.45):
        rod(xyz(x,d,h),xyz(x,d,h+.027),.767,steel,n=48)
    duct([(x,d,5.79),(x,d,7),(x-1.34,d+.28,7),(x-1.34,d+.28,3.34),
          (x-1.34,8.58,3.34)],.226,fillet=.43)
    duct([(x,d,2.48),(x,4.15,2.48),(x+1.21,4.15,2.48),
          (x+1.21,4.15,.69)],.165,fillet=.35)
    rod(xyz(x+1.21,4.15,.653),xyz(x+1.21,4.15,.754),.235,steel,n=24)
    rod(xyz(x+1.21,4.15,1.571),xyz(x+1.21,4.15,1.643),.213,steel,n=24)
    group('09  •  Steam separation')

group('10  •  Pipework and gantries')


def rail(a,b,h=.57):
    a,b = xyz(*a),xyz(*b)
    count = max(2,round((a-b).length/.59))
    for z in (h*.45,h):
        rod(a+up*z,b+up*z,.021,'Safety ochre',n=8)
    for j in range(count+1):
        p = a.lerp(b,j/count)
        rod(p,p+up*h,.018,'Safety ochre',n=8)


for a,b in [((2.78,3.94,1.59),(4.09,3.94,1.59)),((5.46,3.94,1.59),(6.53,3.94,1.59)),
            ((8.03,3.94,1.59),(9.22,3.94,1.59)),((2.77,3.94,1.59),(2.77,6.03,1.59)),
            ((2.77,6.81,1.59),(2.77,8.14,1.59)),((9.22,3.94,1.59),(9.22,8.14,1.59)),
            ((.45,8.34,3.64),(4.89,8.34,3.64)),((5.54,8.34,3.64),(8.17,8.34,3.64)),
            ((8.17,8.34,3.64),(8.17,12.6,3.64))]:
    rail(a,b)
# The stair faces the aisle between the hall and the separator deck.
slab(1.998,6.42,.482,1.731,1.084,.358,'Plinth')
for i in range(1,6):
    slab(1.39+i*.223,6.42,.632+i*.156,.239,.79,.055,steel)
for d in (6.03,6.81):
    rod(xyz(1.392,d,.64),xyz(2.731,d,1.578),.058,'Plate',n=6)
    rail((1.392,d,.66),(2.73,d,1.595))
for x in (1.34,2.05,7.45):
    slab(x,10.81,3.86,.51,1.26,.44,'Plate')
    for k in range(5):
        slab(x,10.17,3.69+.071*k,.46,.045,.029,steel)
    slab(x,10.81,4.12,.56,1.34,.079,steel)
for j in range(38):
    x = .504+.204*j
    slab(x,8.33,2.07,.052,.091,2.83,'Charcoal larch',0)
for a in (2.51,4.29,6.61,7.74):
    slab(a,8.19,2.58,.91,.18,.68,'Blue steel')
    for j in (-1,0,1):
        slab(a+j*.274,8.07,2.58,.238,.061,.51,'Strip')
for x in separators:
    for j in range(9):
        a = pi+pi*(j+.5)/9
        p = xyz(x+.753*cos(a),5.17+.753*sin(a),1.91)
        rod(p,p+up*3.55,.009,steel,n=6)
    for z in (5.83,6.28):
        rod(xyz(x,5.17,z),xyz(x,5.17,z+.043),.258,steel,n=28)
    for z in (3.76,4.51,5.91):
        rod(xyz(x-1.34,5.45,z),xyz(x-1.34,5.45,z+.023),.243,gasket,n=28)
    p = xyz(x-.72,4.16,3.89)
    rod(p,xyz(x-.36,5.17,3.89),.048,'Plate',n=16)
    rod(p-up*1.69,p+up*1.31,.032,'Safety ochre',n=10)
    for j in range(6):
        q = p+up*(j*.49-1.37)
        rod(q,q+xyz(.22,.55,0),.019,steel,n=8)
# Route the ladder from the working platform up to the roof opening.
for a,x in ((4.988,4.89),(5.448,5.54)):
    rod(xyz(a,8.082,1.58),xyz(a,8.082,4.21),.035,steel)
    for z in (1.71,2.52,3.48):
        rod(xyz(a,8.082,z),xyz(a,8.41,z),.026,'Plate')
    rod(xyz(a,8.082,4.21),xyz(x,8.34,4.21),.028,'Safety ochre')
for j in range(11):
    z = 1.76+j*.181
    rod(xyz(4.988,8.082,z),xyz(5.448,8.082,z),.023,steel,n=10)
for sign,x in zip((-1,1),separators):
    first = trace(4,sign)
    rod(first,xyz(x,5.11,first.z),jacket,silver,n=32)
    for d in (4.041,4.12):
        rod(xyz(x,d,first.z),xyz(x,d+.054,first.z),.285,steel,n=32)
    rod(xyz(x,4.093,first.z),xyz(x,4.123,first.z),.266,gasket,n=32)
duct([(7.3,5.68,3.04),(7.3,3.74,3.04),(9.67,3.74,3.04),(9.67,3.74,.91),
      (9.67,9.21,.91),(8.04,9.21,.91)],
     .176,fillet=.37)
for d in (4.73,6.63,8.53):
    slab(9.67,d,.53,.46,.32,.412,'Plinth')
    slab(9.67,d,.737,.401,.286,.043,'Plate')
for j in range(5):
    x = 7.61+.39*j
    rod(xyz(x,3.74,3.04),xyz(x+.025,3.74,3.04),.19,steel,n=24)
for j in range(4):
    z = 1.14+.48*j
    rod(xyz(9.67,3.74,z),xyz(9.67,3.74,z+.029),.187,steel,n=24)

# Localised amber pools on the steel cladding and inlets.
for a in (3.17,5.91,8.68):
    q = xyz(a,3.86,2.14)
    ball(q,(.071,.071,.049),'Lamp glass')
    lamp('Platform light',q,.68,.14,'ffb465')
for a in separators:
    q = xyz(a-.68,4.04,1.94)
    lamp('Jacket wash',q,24,.71,'ffd39b',xyz(a,4.79,4.37))
    lamp('Inspection light',xyz(a-.86,2.27,2.61),11,1.44,'ffbf86',xyz(a,4.71,4.61))
for u in (.14,3.5,6.86):
    q = hall(u,-.17,2.04)
    ball(q,(.051,.051,.081),'Lamp glass')
    lamp('Exterior light',q,5.2,.22,'ffad67')
for u in (1.75,5.25):
    lamp('Window spill',hall(u,-.61,.95),6.74,.68,'ffb250',hall(u,-2.14,-.22))
for x in (3.4,5.93):
    lamp('High bay',xyz(x-.41,5.03,4.11),16,.47,'ffad64',xyz(x,5.61,6.78))
    rod(xyz(x,8.02,3.46),xyz(x,8.02,4.74),.031,steel,n=10)
    box(xyz(x,8.02,4.74),(.28,.21,.13),'Plate',.029,-yaw)
    box(xyz(x,7.89,4.72),(.21,.061,.078),'Lamp glass',.006,-yaw)
    lamp('Service light',xyz(x,7.73,4.7),8,.16,'ffb461')

# Only the steam is exported on the moving alpha plate. Its opacity depends on
# position and view direction, never on lighting or the animation clock.
group('11  •  Fumaroles')
# Trace all of the intersecting wisps so roulette doesn't dither the cutout.
sc.cycles.min_transparent_bounces = 32
sc.cycles.transparent_max_bounces = 32


def steam_shader():
    mat = surface('Vapour geothermal','fff6ef',.89)
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    for f,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',.86*lighting[phase][4],f)
    light = nt.nodes.new('ShaderNodeAttribute')
    light.attribute_name = 'Steam rim'
    mix = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(light.outputs['Fac'],mix.inputs[0])
    for f,phase in moments:
        tint = {'dawn':'ffdfc6','day':'ffffff','evening':'ffc586',
                'dusk':'ffc29c','night':'c1d4ff'}[phase]
        shade = {'dawn':'a59c9c','day':'a1abcd','evening':'9f96a3',
                 'dusk':'92859c','night':'7388b3'}[phase]
        key(mix.inputs[1],'default_value',color(shade),f)
        key(mix.inputs[2],'default_value',color(tint,1.35),f)
    nt.links.new(mix.outputs[0],bs.inputs['Emission Color'])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    emission = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(mix.outputs[0],emission.inputs[0])

    def op(kind,a,b):
        calc = nt.nodes.new('ShaderNodeMath')
        calc.operation = kind
        for j,value in enumerate((a,b)):
            if isinstance(value,(float,int)):
                calc.inputs[j].default_value = value
            else:
                nt.links.new(value,calc.inputs[j])
        return calc.outputs[0]

    coord = nt.nodes.new('ShaderNodeNewGeometry')
    texture = nt.nodes.new('ShaderNodeTexNoise')
    texture.inputs['Scale'].default_value = 1.22
    texture.inputs['Detail'].default_value = 4.8
    texture.inputs['Distortion'].default_value = .49
    nt.links.new(coord.outputs['Position'],texture.inputs['Vector'])
    # Emission and transmission leave no diffuse closure to sample. A soft
    # directional gradient supplies the sunlit edges without changing opacity.
    glow = nt.nodes.new('ShaderNodeVectorMath')
    glow.operation = 'DOT_PRODUCT'
    nt.links.new(coord.outputs['Normal'],glow.inputs[0])
    glow.inputs[1].default_value = xyz(-.82,.13,.55)
    gain = nt.nodes.new('ShaderNodeValue')
    for f,phase in moments:
        strength = {'day':1.81,'night':1.45,'dawn':2.07,'evening':2.17,'dusk':1.86}[phase]
        key(gain.outputs[0],'default_value',strength*lighting[phase][4],f)
    radiance = op('ADD',.94,op('MULTIPLY',glow.outputs['Value'],.37))
    nt.links.new(op('MULTIPLY',gain.outputs[0],radiance),emission.inputs[1])
    travel = nt.nodes.new('ShaderNodeAttribute')
    travel.attribute_name = 'Steam age'
    base = op('SUBTRACT',1,travel.outputs['Fac'])
    density = op('MULTIPLY',op('POWER',texture.outputs[0],3.25),3.12)
    edge = op('POWER',op('SUBTRACT',1,nt.nodes.new('ShaderNodeLayerWeight').outputs['Facing']),1.44)
    extinction = op('MULTIPLY',density,op('MULTIPLY',op('POWER',base,.92),edge))
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(extinction,mix.inputs[0])
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(emission.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return mat


vapour = steam_shader()


def fumarole(start,height,spread,drift,seed):
    def shade(puff,offset=None):
        shading = puff.data.attributes.new('Steam rim','FLOAT','POINT')
        values = []
        for v in puff.data.vertices:
            dx = v.co.x if offset is None else v.co.x*C-v.co.y*S
            dz = v.co.z
            if offset is not None:
                dx += offset[0]
                dz += offset[1]
            t = clamp(dz/height)
            axis = drift*(.59*t+.41*t**1.28)
            values.append(fade(.43+.54*(axis-dx)/(spread*(.09+.78*t))))
        shading.data.foreach_set('value',values)
        puff.visible_diffuse = puff.visible_glossy = puff.visible_shadow = False

    for k in range(2):
        def point(i,j):
            a,t = i*pi/23,j/83
            phase = k*2*pi/3 + seed
            curl = 2.4*pi*t+phase
            turbulence = .33*grain(2.4*cos(a)+seed,2.4*sin(a),13*t+phase)
            turbulence += .19*grain(4.85*cos(a),4.85*sin(a),25*t+phase)
            boil = 1 + .17*sin(23*t+phase)+.08*cos(15*t+phase-a)
            radius = spread*(.061+.462*t**.89)*(boil+.37*turbulence)*(1-.985*t**10)
            x = drift*(.59*t+.41*t**1.28) + .14*t*spread*sin(t*15+seed)
            y = .24*spread*sin(18*t+seed)
            z = height*t + .21*spread*t*sin(19*t+phase)
            lateral = radius*cos(a) + spread*(.026+.43*t)*sin(curl)
            updraft = (.34+.34*t)*lateral
            return Vector((x+lateral,
                           y+radius*sin(a)+spread*(.09+.65*t)*cos(curl),
                           z-updraft+.036*radius*cos(5*a+22*t)))
        puff = grid_mesh('Wind • geothermal steam',46,83,point,vapour)
        age = puff.data.attributes.new('Steam age','FLOAT','POINT')
        age.data.foreach_set('value',[.22+.78*j/83 for j in range(84)]*47)
        puff.location = start
        puff.rotation_euler.z = -yaw
        shade(puff)

    for k in range(21):
        t = .091+.042*k
        x = drift*(.59*t+.41*t**1.28) + spread*rand(-1,1)*(.12+.81*t)
        y = spread*rand(-.56,.58)*t
        z = height*t
        r = spread*rand(.55,.92)*(.26+1.16*t)
        # The portrait cutout starts at .22 of the frame. Leave a margin for drift.
        r = min(r,(height*1.049-z)/1.16)
        puff = ball(start+xyz(x,y,z),(r,r*.86,r*1.12),vapour)
        puff.name = 'Wind • geothermal billow'
        shade(puff,(x,z))
        attr = puff.data.attributes.new('Steam age','FLOAT','POINT')
        attr.data.foreach_set('value',[min(1,t*.91)]*len(puff.data.vertices))


vent = (.94,9.26)
slab(*vent,3.76,.78,.78,.31,'Plate')
rod(xyz(*vent,3.72),xyz(*vent,4.28),.236,silver,n=36)
rng.seed(9214)
fumarole(xyz(*vent,4.12),9.38,2.17,8.36,.4)
for x,d,h in [(-9.49,21,3.02),(8.72,19.9,3.72)]:
    footing=field(x,d)[0]
    p = xyz(x,d,max(1.68,footing+.53))
    rod(xyz(x,d,footing-.45),p,.182,steel,n=24)
    rod(p-up*.136,p-up*.081,.236,'Plate',n=24)
    fumarole(p-.1*up,h,.79*h/3,1.06*h,x)

# The station and the curved silver jackets reflect a narrow warm horizon
# and cool skylight. These cards appear only to glossy rays.
def horizon(side):
    mat = surface('Iceland horizon','efcdaa')
    nt = mat.node_tree
    xyz_node = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],xyz_node.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    ramp.color_ramp.elements[0].color = color('251f24')
    for t,gain in [(.178,.22),(.223,.52),(.263,5.97),(.328,1.33),(.48,.92),(.86,.87)]:
        stop = ramp.color_ramp.elements.new(t)
        for f,phase in moments:
            tint = ('c2dcff' if t>.3 else 'ffae61') if phase!='night' else '90a3cd'
            if phase=='day':
                tint = 'c3d9ff' if t>.41 else 'fff1e9'
            factor = {'day':1.2,'evening':1.,'dawn':.95,'night':.24,'dusk':.58}[phase]
            if phase=='night' and t==.263 and side==-1:
                tint,factor = 'ffa338',.57
            key(stop,'color',color(tint,gain*factor),f)
    nt.links.new(xyz_node.outputs['Z'],ramp.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(ramp.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    if side==0:
        points = [xyz(x,71,z) for x,z in [(-22,-16),(22,-16),(22,75),(-22,75)]]
    else:
        points = [xyz(side*22,d,z) for d,z in [(-119,-10),(71,-10),(71,47),(-119,47)]]
    ob = far_mesh('Metal reflection',points,[(0,1,2,3)],mat)
    ob.visible_glossy = True
    ob.visible_camera = False


horizon(-1)
horizon(1)
horizon(0)

group('12  •  Moss cushions')
# The solid clumps of woolly fringe-moss pick up grazing light above the lava.
# Use closed, irregular rings to model the broken crags and their softer caps.
outcrops = Batch(moss+crust)


def hummock(x,d,z,r,l,h,idx):
    rocky = idx>=3
    sides = 19 if rocky else 11
    layers = 12 if rocky else 7
    start = len(outcrops.vs)
    outcrops.vs.append(xyz(x,d,z-h))
    seed = rand(.5,9)
    for j in range(1,layers):
        b = pi*(j/layers-.5)
        for i in range(sides):
            a = 2*pi*i/sides
            u,v,w = cos(a)*cos(b),sin(a)*cos(b),sin(b)
            lump = grain(1.2*u,1.27*v,seed+w)
            fissure = grain(3.7*u,2.87*v,seed+2.1*w)
            rough = .57*lump+.35*fissure if rocky else .32*lump+.16*fissure
            scale = 1+rough*(1-w**8)
            dx = (u*scale+.16*w*sin(seed))*r
            dy = v*scale*l
            dz = (w*scale+.12*u*cos(seed))*h
            outcrops.vs.append(xyz(x+dx,d+dy,z+dz))
            k = start+1+(j-1)*sides
            a0,a1 = k+i,k+(i+1)%sides
            outcrops.fs.append((start,a1,a0) if j==1 else (a0-sides,a1-sides,a1,a0))
            outcrops.ids.append(idx)
    top = len(outcrops.vs)
    outcrops.vs.append(xyz(x,d,z+h*.97))
    for i in range(sides):
        outcrops.fs.append((top-sides+i,top-sides+(i+1)%sides,top))
        outcrops.ids.append(idx)


def lava(x,d,r,covered):
    z = field(x,d)[0]-.24*r
    height = r*rand(.61,1.08)
    length = r*rand(1.14,1.92)
    hummock(x,d,z,r,length,height,choose([3,4]))
    for j in range(6 if covered else 2):
        a = rand(0,2*pi)
        t = rand(.12,.94) if covered else rand(.81,1.23)
        u = x+r*t*cos(a)
        v = d+length*t*sin(a)
        s = r*rand(.44,.76)
        level = max(field(u,v)[0],z+height*max(0,.89-.77*t*t))
        hummock(u,v,level-.12*s,s,1.54*s,s*rand(.45,.69),choose([0,0,1]))


def free_space(x,d,r):
    if 1.1-r<d<16+r and abs(x)<9.9+r:
        return False
    if 8.<x<20. and 6.<d<18. and seep(x,d)<1.32+r:
        return False
    # Clear the full width normal to the pipes, including the cradle feet.
    if d<5 and abs(route(d)-x)<(r+offset+1.25*jacket)*sqrt(1+tangent(d)**2):
        return False
    return True


rng.seed(3553)
near = -66 if wide else -95
for i in range(124 if wide else 111):
    x = rand(-extent,extent)
    d = rand(near,20)
    r = rand(.16,1.25)*clamp(.62-.0087*d)
    if free_space(x,d,r):
        lava(x,d,r,i%4!=0)
for x,d,r,cap in [(-8.6,-9,1.46,False),(-9.66,-21,1.55,True),(-6.5,-29,1.34,True),
                  (-9.2,-46,1.98,False),(-8.48,-69,2.33,True),(-6.63,-80,2.29,False),
                  (9.7,-32,1.49,False),(8.2,-39,1.46,True),(8.3,-58,1.05,True)]:
    if wide:
        x *= 1.58
        d *= .65
    lava(x,d,r,cap)
for i in range(161):
    x,d = rand(-extent,extent),rand(near,9)
    r = rand(.25,.78)
    if free_space(x,d,r):
        for j in range(4):
            u,v = x+rand(-r,r),d+rand(-r,r)
            z = field(u,v)[0]
            hummock(u,v,z-.09*r,r*1.19,r*1.69,r*rand(.22,.42),choose([0,0,1,2]))
for i in range(143):
    x,d = rand(-extent,extent),rand(-4.12,2)
    if free_space(x,d,.21):
        r = rand(.12,.42)
        z = field(x,d)[0]
        hummock(x,d,z-.13*r,r,r*1.49,r*rand(.42,.92),choose([0,1,3]))
for i in range(2510):
    x,d = rand(-extent,extent),rand(near,12)
    if free_space(x,d,.01):
        h = rand(.137,.36)
        p = xyz(x,d,field(x,d)[0]-.027)
        tuft(p,h,h*1.63,21,1 if i%7==0 else 0)
cushions = outcrops.flush('Mossy clinker').data
cushions.polygons.foreach_set('use_smooth',[True]*len(cushions.polygons))
tussock.flush('Arctic grasses')
