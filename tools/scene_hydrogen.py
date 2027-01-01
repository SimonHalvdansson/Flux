"""A solar-powered hydrogen plant on a dry headland in Almería.

The camera looks north along the coast. The sun goes down inland on the left, the sea lies on the right.
"""
from math import hypot, radians
from random import Random
from hillside import aim_camera, color, key, moments


# Look along the service aisles and over the front corner of the compound.
# The same eye and the same yard serve both crops.
distance, target, elevation = 147.2, 2.05, 13.4
tilt, angle = radians(elevation), -.595
# Favour the storage end of the site. Leave both vessels between the
# price readout and the landscape card, even on a short phone.
aim_camera(xyz(2.55, -distance*cos(tilt), target+distance*sin(tilt)), elevation, 274)
along = xyz(cos(angle), sin(angle), 0)
across = xyz(-sin(angle), cos(angle), 0)


def yard(x, y, z=0):
    return along*x + across*y + up*z


def block(x, y, z, w, d, h, mat, edge=0):
    return box(yard(x,y,z), (w,d,h), mat, edge, angle-yaw)


def shaft(x, y, z, r, h, mat, tip=None, sides=12):
    return rod(yard(x,y,z), yard(x,y,z+h), r, mat, tip, n=sides)


def ease(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


group('10  •  Salt flats and limestone coves')
surface('Caliche', 'dfba80', .86, texture=('995e42', (2.54,3.18,3.1), .04))
surface('Chalk', 'd7b684', .79, texture=('96725b', (2.8,3.7,5.1), .079))
surface('Umber', 'ae835f', .76, texture=('624936', (3.4,3.6,6.3), .062))
surface('Sandstone', 'bf956b', .82, texture=('674739', (2.14,2.35,3.4), .12))
surface('Dusty verge', 'c8ac8f', .82, texture=('88725a', (6,6,3), .021))
surface('Bitumen', '777070', .7, texture=('514f57', (7,6,1), .015))
surface('Paint', 'e7dec1', .57)


def coastal_air(name, start, end, amount):
    nt = material(name).node_tree
    depth = nt.nodes.new('ShaderNodeVectorMath')
    depth.operation = 'DOT_PRODUCT'
    depth.inputs[1].default_value = xyz(0,1,0)
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'], depth.inputs[0])
    fade = nt.nodes.new('ShaderNodeMapRange')
    fade.inputs['From Min'].default_value = start
    fade.inputs['From Max'].default_value = end
    fade.inputs['To Max'].default_value = amount
    nt.links.new(depth.outputs['Value'], fade.inputs[0])
    mist = nt.nodes.new('ShaderNodeEmission')
    tones = dict(day='bdd9fc', evening='efd1c6', dawn='eeafb1', dusk='996890', night='4c5890')
    for frame, phase in moments:
        key(mist.inputs[0], 'default_value', color(tones[phase]), frame)
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fade.outputs[0], mix.inputs[0])
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0], mix.inputs[1])
    nt.links.new(mist.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes['Material Output'].inputs['Surface'])


# A deep blue channel between two pale headlands. The rough surface catches
# skylight between the long, nearly parallel lines of the swell.
coastal_air('Sandstone', 25, 53, .61)
coastal_air('Fjord', 23, 50, .29)
for node in material('Fjord').node_tree.nodes:
    if node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('0a435a')
        node.color_ramp.elements[1].color = color('1b9499')
    elif node.type == 'BSDF_PRINCIPLED':
        node.inputs['Roughness'].default_value = .155
        node.inputs['Metallic'].default_value = .35
    elif node.type == 'BUMP':
        node.inputs['Distance'].default_value = .044


def swell(i,j):
    x, d = i*.2-41, 11+j*.14
    ripple = .016*sin(.83*x+2.37*d+.88*cos(.79*x-d))+.011*sin(.31*x-6.2*d)
    return xyz(x,d,-1.07+ripple*ease((52.3-d)*.3))


grid_mesh('Strait', 410, 295, swell, 'Fjord')


def mouth(x):
    return 18.7-.118*x+1.3*cos(.5*x)+.68*sin(.91*x)+.36*sin(2.62*x)


# The road comes up from the valley round two outcrops. Distances measured
# from the sliding gate. Ease into the bends so both verges follow the grade.
gate = 8.23
gate_x, gate_d = gate*cos(angle)+7.25*sin(angle), gate*sin(angle)-7.25*cos(angle)


def route(s):
    if s < 2.8:
        t = max(0,s/2.8)
        return gate_x+2.8*sin(angle)/cos(angle)*t*(1-.5*t)
    for start,end,left,right in ((2.8,11.4,gate_x+1.4*sin(angle)/cos(angle),8.63),
                                 (11.4,26.5,8.63,-2.91),(26.5,47.2,-2.91,13.2)):
        if s <= end:
            return left+(right-left)*ease((s-start)/(end-start))
    return 13.2


def ground(x,d):
    # Level aprons below the solar field, yard and access road blend into
    # a shallow arroyo and the dunes in the foreground.
    a, b = x*cos(angle)+d*sin(angle), -x*sin(angle)+d*cos(angle)
    setback = max(-8.4-a, a-11.1, b-8.3, -7.86-b)
    if -28 < a < -7 and -4 < b < 13:
        setback = min(setback, max(-22-a, a+9, b-10.8, -1.6-b))
    relief = ease(setback*.21)*ease(max(-x*.31+.43, (-22-d)*.21, (d+10)*.28))
    fold = .18*sin(.48*x+.29*d)+.23*cos(.37*d-.26*x)+.086*sin(.97*x+.55*d)
    fold += .053*cos(2.36*x-.64*d)+.029*sin(1.2*x+1.28*d)
    fold += 1.1*exp(-((x+9+.16*(d+31))/3.4)**2-((d+31)/14)**2)
    fold += .69*exp(-((x-6-.12*(d+53))/4.3)**2-((d+53)/16)**2)
    if d < gate_d:
        s = gate_d-d
        shoulder = ease((abs(x-route(s))-2.13)*.38)
        grade = -.66*ease((s-6)/24)-.46*ease((s-32)/18)
        fold += 1.55*ease(s/5)*exp(-((x-1.3)/4.8)**2-((s-12)/8.45)**2)
        fold += 1.27*exp(-((x-6.7)/6.7)**2-((s-24)/9.)**2)
        return -.032+grade+shoulder*relief*(.095+fold)
    return -.032+relief*(.095+fold)-.346*max(0, d-mouth(x))**1.45


def plain(i,j):
    x, d = -36+72*i/301, -78+108*j/491
    return xyz(x,d,ground(x,d))


grid_mesh('Plain', 301, 491, plain, 'Caliche')


# Small sand-coloured boulders and patches of loose material in the washes.
# Share the rock topology and its progressively lighter mobile silhouettes.
for name, high, low in [('Granite','bc9674','6e5042'), ('Gneiss','c1a284','846c62'),
                        ('Lichen','a89969','644a3a')]:
    for node in material(name).node_tree.nodes:
        if node.type == 'VALTORGB':
            node.color_ramp.elements[0].color = color(low)
            node.color_ramp.elements[1].color = color(high)


def gravel(x,d,r):
    h = ground(x,d)
    rock(xyz(x,d,h-.058*r), (r*1.36, r*.91, r*rand(.46,.81)))


for j in range(92):
    x = rand(-31,30)
    d = mouth(x)+rand(-1.9,2.53)
    gravel(x,d,rand(.19,.69))


# The approach road leaves the gate at right angles, then bends around
# the foot of the mesa. All the stripes and shoulders share its curvature.
group('10  •  Desert road')
road = Batch(['Dusty verge','Bitumen','Paint'])
centerline = [(route(i*.125),gate_d-i*.125) for i in range(530)]


def verge(i, offset, lift):
    x,d = centerline[i]
    a,b = centerline[min(i+1,len(centerline)-1)]
    c,e = centerline[max(0,i-1)]
    normal = atan2(a-c,e-b)
    u,v = x+offset*cos(normal), d+offset*sin(normal)
    return xyz(u,v,ground(u,v)+lift)


for left,right,lift,mat in [(-1.33,1.33,.014,0), (-1.14,1.14,.029,1),
                           (-1.033,-.98,.039,2),(.98,1.033,.039,2)]:
    for i in range(len(centerline)):
        pair = [verge(i,offset,lift) for offset in (left,right)]
        if i:
            road.face([prev[0],pair[0],pair[1],prev[1]], mat)
        prev = pair
road.flush('Ground cover • road and markings')


surface('Porcelain', 'fffaf1', .32, .18)
surface('Panel joint', 'c6c4bf', .49, .11)
surface('Manifold', '00928d', .28, .31)
surface('Aquamarine', '09aba5', .32, .12)
surface('Fitting', '597078', .27, .52)
surface('Brushed steel', 'cbcbca', .32, .56)
surface('Galvanised steel', '949ba6', .37, .54)
surface('Chrome', 'e3e1d9', .22, .68)
surface('Graphite', '363d45', .42, .31)
surface('Access orange', 'f19135', .42, .1)
surface('Resin', 'fffcf2', .43, .12, ('d5d4d6',(4,3,3),.003))
surface('Cast slab', 'c1b9b1', .76, texture=('979294',(4,4,.8),.009))
surface('Expansion joint', '7b7472', .69)
surface('Enclosure', 'eceae3', .48, .15)
surface('Louvre', '159299', .38, .21)
surface('Intake', '163747', .57, .15)
surface('Heat exchanger', '697883', .39, .4)
surface('Control glass', '344955', .18, .36)
surface('Status', '78f5db', glow=2.9)
surface('Security amber', 'f89047', glow=3.2)
surface('Fence mesh', '898380', .41, .51)


def work_light(name, position, power, radius, tint, target=None):
    # The yard lights come on after sunset. The low evening sun can still
    # paint a continuous warm stripe across the fronts of the vessels.
    ob = lamp(name,position,power,radius,tint,target)
    levels = dict(day=0, dawn=.43, evening=.29, dusk=1, night=1.13)
    for f,phase in moments:
        key(ob.data,'energy',power*levels[phase],f)


# Keep each assembly a single mesh with shared normals along its pipes.
# The same tube generator handles close bends and circular guardrails.
hardware = Batch([])


def tube(points, radius, finish='Brushed steel', sides=6):
    if finish not in hardware.palette:
        hardware.palette.append(finish)
    slot = hardware.palette.index(finish)
    axis = up
    for j,p in enumerate(points):
        direction = (points[min(len(points)-1,j+1)]-points[max(j-1,0)]).normalized()
        if abs(axis.dot(direction)) > .98:
            axis = along
        normal = direction.cross(axis).normalized()
        axis = normal.cross(direction).normalized()
        k = len(hardware.vs)
        for i in range(sides):
            t = 2*pi*i/sides
            hardware.vs.append(p+radius*(axis*cos(t)+normal*sin(t)))
        if j:
            for i in range(sides):
                a, b = k+i, k+(i+1)%sides
                hardware.fs.append((a-sides,b-sides,b,a))
                hardware.ids.append(slot)


def finish_metal(name):
    ob = mesh(name, hardware.vs, hardware.fs, hardware.palette, True, hardware.ids)
    hardware.vs.clear()
    hardware.fs.clear()
    hardware.ids.clear()
    hardware.palette.clear()
    return ob


def pipe(points, radius, finish='Manifold'):
    path = [yard(*point) for point in points]
    elbows = [path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        reach = min(2.45*radius, .43*(b-a).length, .43*(c-b).length)
        start = b+(a-b).normalized()*reach
        end = b+(c-b).normalized()*reach
        for i in range(6):
            t = i/5
            elbows.append(start.lerp(b,t).lerp(b.lerp(end,t), t))
    tube(elbows+[path[-1]], radius, finish, 10)


group('09  •  Hydrogen storage')
block(1.39,.18,.007,18.68,14.86,.182, 'Cast slab', .019)
mesh('Driveway apron',[yard(gate+i*1.14,d,z) for d,z in
     [(-7.23,.105),(-7.86,-.006)] for i in (-1,1)], [(0,2,3,1)],'Cast slab')
for i in range(1,7):
    block(-7.95+18.68*i/7,.18,.099,.012,14.82,.002,'Expansion joint')
for i in range(1,6):
    block(1.39,-7.25+14.86*i/6,.099,18.65,.012,.002,'Expansion joint')


def sphere(index, x, y):
    # Turn a single continuous shell through the weld bands and the green
    # enamel stripe. Each edge ring has the same number of meridians.
    h, r, n = 3.29, 2.55, 72
    def ray(a):
        return along*cos(a)+across*sin(a)
    def radial(a,d,z):
        return yard(x,y,z)+ray(a)*d
    vs, fs, ids = [], [], []
    levels = [pi*(i/32-.5) for i in range(1,32)]
    levels.extend([-.077,-.061,-.036,.043])
    for lat in (-.93, -.44, .44, .93):
        levels.extend([lat-.0037, lat+.0037])
    levels.sort()
    for j,lat in enumerate(levels):
        for i in range(n):
            vs.append(radial(2*pi*i/n, r*cos(lat), h+r*sin(lat)))
            if j:
                a,b = j*n+i,j*n+(i+1)%n
                fs.append((a-n,b-n,b,a))
                ids.append(1 if -.036<lat<=.043 or lat==-.061
                           else 2 if lat-levels[j-1]<.008 else 0)
    bottom = len(vs)
    vs.extend((yard(x,y,h-r),yard(x,y,h+r)))
    for i in range(n):
        j = (i+1)%n
        fs.extend([(bottom,j,i),(bottom-n+i,bottom-n+j,bottom+1)])
        ids.extend([0,0])
    mesh('Hydrogen sphere '+str(index), vs, fs, ['Porcelain','Aquamarine','Panel joint'], True, ids)
    for i in range(12):
        a = (i+.5)*pi/6
        for sign in (-1,1):
            tube([radial(a,(r+.003)*cos(t),h+(r+.003)*sin(t))
                  for t in levels if .037<=sign*t<1.1],.008,'Panel joint',4)

    # Anchor shoes, haunches and crossed tension rods between the uprights.
    for i in range(8):
        a = pi*(i/4+.124)
        b = a+pi/4
        p = radial(a,2.519,0)
        box(p+up*.183,(.39,.39,.167),'Concrete',.012,a+angle-yaw)
        box(p+up*.284,(.29,.31,.045),'Fitting',.005,a+angle-yaw)
        rod(p+up*.305,p+up*2.93,.091,'Brushed steel',n=12)
        rod(p+up*2.86,p+up*3.02,.119,'Enclosure',.076,n=12)
        for side in (-1,1):
            q = p+ray(a+side*pi/2)*.103
            tube([q+up*.281,q+up*.345],.022,'Graphite')
        tube([radial(a,2.506,.41),radial(b,2.506,2.86)], .026)
        tube([radial(b,2.532,.41),radial(a,2.532,2.86)], .021,'Galvanised steel')
    shaft(x,y,.52,.208,.41,'Fitting')
    shaft(x,y,.65,.285,.067,'Chrome')
    shaft(x,y,.343,.151,.21,'Manifold')
    pipe([(x,y,.64),(x,y,.357),(x,1.166,.357)], .101)

    # Crown access, paired pressure reliefs and a pipe loop with flanges.
    z = h+r+.038
    shaft(x,y,z-.118,1.386,.116,'Galvanised steel',sides=40)
    shaft(x,y,z-.053,1.403,.053,'Brushed steel',sides=40)
    for i in range(8):
        foot = radial(i*pi/4,1.19,h+sqrt(r*r-1.19**2))
        rod(foot-up*.036,foot+up*(z-.083-foot.z),.052,'Fitting',n=8)
    shaft(x,y,z,.29,.108,'Fitting',sides=20)
    shaft(x,y,z+.107,.325,.037,'Brushed steel',sides=20)
    shaft(x,y,z+.144,.121,.445,'Resin')
    shaft(x,y,z+.544,.169,.05,'Fitting')
    shaft(x,y,z+.594,.101,.174,'Chrome')
    for offset in (-.43,.47):
        shaft(x+offset,y,z,.095,.24,'Brushed steel')
        shaft(x+offset,y,z+.21,.146,.045,'Fitting')
        shaft(x+offset,y,z+.248,.06,.18,'Chrome')
    pipe([(x-.43,y,z+.375),(x-.43,y,z+.533),(x,y,z+.533)],.042,'Brushed steel')
    pipe([(x+.47,y,z+.33),(x+.47,y-.36,z+.33),(x+.47,y-.36,z)],.039,'Manifold')

    # Radial access stair to an offset landing. Its inner stringer clears
    # the sphere along the full run. A caged ladder serves the lower legs.
    a = -.476 if index==1 else .17
    outward, side = ray(a), ray(a+pi*.5)
    for i in range(17):
        t = a+.173+(2*pi-.346)*i/16
        tube([radial(t,1.34,z),radial(t,1.34,z+.404)], .018)
    for dz in (.179,.401):
        tube([radial(a+.173+(2*pi-.346)*i/48,1.34,z+dz) for i in range(49)],.018)
    p, q = radial(a,1.32,z), radial(a,2.86,z-1.73)
    for i in range(11):
        step = p.lerp(q,(i+1)/12)
        box(step-up*.017,(.144,.47,.04),'Galvanised steel',0,angle+a-yaw)
    for s in (-1,1):
        edge = side*(.232*s)
        tube([p+edge-up*.037,q+edge-up*.037],.044,'Fitting')
        # Triangular brackets tie the landing to the vessel. Leave
        # the risers and both sides of the ladder clear of the shell.
        joint = radial(a,2.50,h+.09)+edge
        tube([joint,q+edge+.409*outward-up*.041],.036,'Fitting')
        tube([radial(a,2.398,q.z-.05)+edge,q+edge-up*.047],.033,'Fitting')
        for j in range(4):
            u = p.lerp(q,j/3)+edge
            tube([u,u+up*.383],.015)
        for dz in (.18,.383):
            tube([p+edge+up*dz,q+edge+up*dz,q+edge+up*dz+.48*outward],.017,
                 'Access orange' if dz>.3 else 'Brushed steel')
    box(q+outward*.24-up*.02,(.55,.57,.062),'Brushed steel',.006,angle+a-yaw)
    ladder = q+.48*outward
    for s in (-1,1):
        u = ladder+side*(.215*s)
        foot = u-up*(u.z-.117)
        tube([foot,u+up*.388],.024)
        box(foot,(.169,.126,.041),'Fitting',.005,angle+a-yaw)
    for i in range(23):
        u = ladder-up*(.065+.169*i)
        tube([u-side*.215,u+side*.215],.013,'Galvanised steel')
    def cage(t,delta):
        return ladder+.265*(outward*cos(t)+side*sin(t))-up*delta
    for j in range(6):
        tube([cage(i*pi/10,.28+.51*j) for i in range(-5,6)], .012)
    for a in (-.97,0,.97):
        tube([cage(a,.28),cage(a,2.83)],.01,'Galvanised steel')
    finish_metal('Tank access and cross braces')
    for bearing in (-2.032,-.76):
        p = radial(bearing,3.046,.489)
        rod(p-up*.376,p,.037,'Graphite',n=8)
        box(p,(.227,.157,.11),'Fitting',.012,bearing+angle-yaw)
        box(p+up*.063,(.19,.134,.019),'Shade',0,bearing+angle-yaw)
        work_light('Vessel flood',p+up*.104,24,.404,'ffc480',radial(bearing,2.5,3.05))
    work_light('Landing',ladder+up*.13+.185*outward,6.24,.232,
               'ffbd68',ladder-up*1.49-.31*outward)


sphere(1,-1.48,3.76)
sphere(2,4.09,3.76)


group('09  •  Electrolysers')


def cooler(x,y,z):
    # Roof-mounted heat exchanger, inlet grille and fan guard.
    block(x,y,z+.028,.774,1.16,.057,'Fitting')
    block(x,y,z+.154,.74,1.13,.268,'Enclosure',.017)
    block(x,y-.57,z+.151,.445,.028,.189,'Intake')
    block(x+.37,y,z+.145,.014,.939,.168,'Fitting')
    for i in range(5):
        block(x,y-.59,z+.086+i*.031,.411,.017,.012,'Heat exchanger')
        block(x+.381,y,z+.079+i*.03,.019,.905,.013,'Galvanised steel')
    shaft(x,y,z+.287,.276,.02,'Fitting',sides=16)
    shaft(x,y,z+.304,.237,.015,'Graphite',sides=16)
    shaft(x,y,z+.319,.061,.018,'Brushed steel')
    for i in range(4):
        t = pi*i/4
        spoke = (along*cos(t)+across*sin(t))*.242
        p = yard(x,y,z+.326)
        tube([p-spoke,p+spoke],.011,'Galvanised steel',4)


def isolator(x,y,z):
    shaft(x,y,z-.071,.089,.142,'Fitting')
    for dz in (-.084,.084):
        shaft(x,y,z+dz,.099,.026,'Brushed steel')
    tube([yard(x,y,z),yard(x,y-.143,z)],.023,'Fitting')
    tube([yard(x+.086*cos(i*pi/7),y-.143,z+.086*sin(i*pi/7))
          for i in range(15)],.014,'Access orange',5)


def electrolyser(x):
    y = -2.40
    for offset in (-1.92,0,1.92):
        block(x,y+offset,.169,1.789,.299,.14,'Concrete',.009)
    block(x,y,.257,1.558,4.91,.114,'Fitting')
    block(x,y,.926,1.52,4.89,1.292,'Resin',.025)
    for z in (.305,1.56):
        block(x,y,z,1.566,4.947,.086,'Enclosure',.009)
    for side in (-1,1):
        block(x+side*.736,y-2.447,.945,.088,.091,1.23,'Enclosure')
        for j in range(13):
            block(x-.637+.106*j,y+side*2.451,.94,.057,.043,1.197,'Enclosure')
    for j in range(28):
        dy = -2.325+.172*j
        if -1.68<dy<.772:
            continue
        block(x+.763,y+dy,.958,.044,.068,1.167,'Enclosure')
    # Recessed, graphite-backed louvres on the aisle side.
    block(x+.772,y-.433,.969,.033,2.567,.858,'Intake')
    for i in range(14):
        blade = block(x+.802,y-.433,.593+.058*i,.064,2.55,.028,'Louvre')
        blade.rotation_euler.y = .42
    for j in range(4):
        block(x+.837,y-1.711+.854*j,.968,.026,.031,.878,'Aquamarine')
    block(x+.79,y+1.527,.885,.023,.673,1.149,'Panel joint')
    block(x+.811,y+1.528,.879,.026,.609,1.093,'Resin')
    block(x+.839,y+1.733,.87,.039,.024,.137,'Fitting')
    for offset in (-1.29,1.28):
        cooler(x,y+offset,1.611)
    # Paired stainless drops into the pipe trench.
    for j,(dx,dy) in enumerate([(-.401,-5.694),(-.07,-5.407),(.329,-5.126)]):
        z = .948-.051*j
        x1 = x+dx
        pipe([(x1,-4.817,z),(x1,dy,z),(x1,dy,.344)],.044,
             'Manifold' if j==1 else 'Chrome')
        isolator(x1,dy,.621)
        block(x1,-4.91,z,.176,.084,.214,'Galvanised steel')
    block(x+.58,-4.876,.987,.192,.068,.282,'Fitting')
    block(x+.58,-4.92,1.047,.104,.018,.079,'Status')
    block(x,-4.971,1.51,.309,.165,.049,'Shade')
    work_light('Service light',yard(x,-5.071,1.426),6.14,.211,
               'ffce8c',yard(x,-5.323,.239))


for x in (-5.10,-2.34,.42):
    electrolyser(x)

# The plinths continue around both corners of the manifold. Broad teal
# risers thread between parallel silver lines and the three cooling skids.
for row, (radius, finish) in enumerate([(.067,'Chrome'),(.085,'Manifold'),(.055,'Brushed steel')]):
    y = -5.694+.284*row
    x = 2.676-.267*row
    y1 = .047+.249*row
    x1 = -6.273+.239*row
    pipe([(x1,-4.806,.129),(x1,-4.806,.35),(x1,y,.35),(x,y,.35),(x,y1,.35),
          (4.337-.247*row,y1,.35),(4.337-.247*row,.846,.35)],radius,finish)
    for u in (-5.685,-3.736,-1.024,1.643):
        rod(yard(u-.066,y,.35),yard(u+.066,y,.35),1.253*radius,'Fitting',n=10)
pipe([(-1.48,1.166,.357),(-1.48,.846,.357),(4.09,.846,.357),(4.09,1.166,.357)],.101)
pipe([(4.337,.846,.357),(4.09,.846,.357)],.082,'Chrome')
for u in (-5.685,-3.736,-1.024,1.643):
    block(u,-5.42,.173,.18,.906,.15,'Concrete')
    block(u,-5.42,.262,.14,.922,.036,'Fitting')
for i in range(4):
    block(2.39,-4.473+i*1.32,.173,.921,.18,.15,'Concrete')
    block(2.39,-4.473+i*1.32,.262,.926,.132,.036,'Fitting')
for u in (-1.12,.72,2.78,3.58):
    block(u,.84,.174,.17,.34,.15,'Concrete')
for u in (-4.924,-2.164,.596):
    pipe([(u,-.09,.648),(u,.366,.648)],.047,'Brushed steel')
pipe([(-4.924,.366,.648),(.596,.366,.648)],.047,'Brushed steel')
pipe([(-1.101,.366,.648),(-1.101,.847,.648),(-1.101,.847,.35)],.047,'Brushed steel')
for u in (-4.75,-3.61,-.93,.45):
    block(u,.372,.327,.079,.079,.462,'Fitting')
block(-2.16,.372,.575,5.63,.146,.052,'Fitting')
finish_metal('Electrolyser pipework')


group('09  •  Control building and switching yard')
# A glazed control room overlooking the aisle and a solid utility closet.
u,v = 7.886,-.51
block(u,v,.186,3.87,3.55,.181,'Concrete',.015)
block(u,v+1.61,1.041,3.73,.184,1.66,'Resin',.021)
block(u-1.786,v,1.041,.16,3.346,1.66,'Resin',.02)
block(u+1.344,v,1.041,1.036,3.367,1.66,'Resin',.016)
for z,h in [(.361,.238),(1.632,.419)]:
    block(u,v-1.629,z,3.683,.165,h,'Resin',.012)
block(u-.425,v-1.621,.921,2.636,.035,1.001,glazing)
for i in range(7):
    block(u-1.724+i*.43,v-1.681,.93,.032,.068,1.007,'Brushed steel')
for z in (.488,1.086,1.444):
    block(u-.426,v-1.69,z,2.655,.068,.036,'Brushed steel')
for x in (-1.37,-.71,-.05,.58):
    block(u+x,v-.32,.743,.47,.23,.328,'Fitting')
    block(u+x,v-.461,.744,.357,.063,.214,'Blue glass')
    block(u+x+.14,v-.495,.741,.079,.01,.051,'Status')
block(u-.41,v-.28,.539,2.579,.56,.121,'Heat exchanger')
for i in range(4):
    block(u-.42,v-1.573,.537+.193*i,2.638,.016,.015,'Fitting')
for x in (-1.177,.284):
    block(u+x,v,1.736,.821,.154,.039,'Shade')
    work_light('Control room',yard(u+x,v-.65,1.344),13.1,.377,'ffbc74')
    work_light('Office spill',yard(u+x,v-1.902,1.267),5.35,.49,
               'ffb46f',yard(u+x,v-2.346,.096))
block(u,v,1.884,3.781,3.45,.127,'Enclosure',.018)
# A teal sunshade and perforated side screens over the south-facing windows.
block(u-.41,v-1.927,1.569,2.818,.55,.065,'Manifold',.012)
for i in range(3):
    block(u-.41,v-1.827-.158*i,1.661,2.818,.087,.122,'Louvre')
for dx in (-1.719,.861):
    block(u+dx,v-1.852,1.019,.044,.42,1.068,'Fitting')
    block(u+dx,v-2.063,.992,.036,.061,1.115,'Access orange')
for dy in (-1.718,1.718):
    block(u,v+dy,1.969,3.79,.069,.117,'Resin')
for dx in (-1.871,1.871):
    block(u+dx,v,1.966,.083,3.47,.133,'Resin')
for dz in range(2):
    y = v+.405+.67*dz
    block(u+1.874,y,.89,.061,.641,1.263,'Panel joint')
    block(u+1.932,y-.114,.824,.077,.037,.19,'Graphite')
block(u+2.031,v+.74,.149,.38,1.472,.102,'Concrete',.012)
block(u+2.181,v+.74,.204,.048,1.462,.011,'Access orange')
block(u+1.869,v-.797,.822,.059,.583,.692,'Intake')
for j in range(9):
    block(u+1.91,v-.795,.537+.069*j,.053,.589,.023,'Heat exchanger')
for dx in (-1.061,.866):
    cooler(u+dx,v+.173,1.953)

# Radiator fins, stacked porcelain bushings and a small open switch frame.
u,v = 5.27,-4.396
block(u,v,.164,2.78,1.689,.13,'Concrete',.019)
block(u+.402,v,.294,1.412,1.09,.129,'Graphite')
block(u+.402,v,.695,1.234,.914,.742,'Heat exchanger',.027)
block(u+.402,v,1.097,1.385,1.053,.081,'Galvanised steel',.009)
for i in range(12):
    block(u-.104+.093*i,v-.499,.698,.045,.211,.683,'Fitting')
for i in range(10):
    block(u+1.089,v-.364+.08*i,.71,.25,.042,.641,'Galvanised steel')
for x in (-1.16,-.508):
    block(u+x,v,.914,.061,.061,1.364,'Brushed steel')
for z in (.705,1.445):
    block(u-.831,v,z,.801,.089,.066,'Brushed steel')
for i in range(3):
    x = u+.015+.357*i
    y = v-.298+.284*i
    for a,b,z,r in [(x,v-.125,1.135,.074),(u-.838,y,1.428,.061)]:
        shaft(a,b,z,.056,.298,'Graphite',.045,8)
        for j in range(5):
            shaft(a,b,z+.03+.053*j,r,.028,'Fitting',.88*r,8)
    cable = [yard(x*(1-t)+(u-.838)*t,(v-.125)*(1-t)+y*t,
                  1.439+.281*t+.392*sin(pi*t)) for t in (0,.17,.333,.5,.667,.833,1)]
    tube(cable,.013,'Graphite',5)
finish_metal('Roof guards and switchgear')


group('09  •  Solar terraces')
surface('Cell boundary', '7588a9', .34, .41)
mullions = Batch(['Cell boundary','Brushed steel'])


def solar_table(x, start, count):
    # Two courses of modules facing the plant. The front and rear bearings
    # are at different heights, so the gaps reveal both rows of legs.
    width, rise = 2.12, .624
    length = .887*count
    def face(u,v,h=0):
        return yard(x+(u-.5)*width, start+v*length, 1.158-rise*u+h)
    border = [face(0,0),face(1,0),face(1,1),face(0,1)]
    mesh('Solar table',border,[(0,1,2,3)],'PV cells')
    for a,b in zip(border,border[1:]+border[:1]):
        tube([a,b],.029,'Brushed steel')
        tube([a-up*.061,b-up*.061],.037,'Fitting')
    for i in range(count*4+1):
        dv = (.012 if i%4==0 else .004)/length
        v = i/(count*4)
        mullions.face([face(0,v-dv,.005),face(1,v-dv,.005),face(1,v+dv,.005),
                       face(0,v+dv,.005)],int(i%4==0))
    for i in range(1,8):
        du = (.012 if i==4 else .004)/width
        u = i/8
        mullions.face([face(u-du,0,.006),face(u+du,0,.006),face(u+du,1,.006),
                       face(u-du,1,.006)],int(i==4))
    for p in (.045,.5,.955):
        for side in (.093,.907):
            q = face(side,p)
            rod(q-up*(q.z+.23),q,.034,'Brushed steel',n=6)
            box(q-up*(q.z-.067),(.263,.227,.173),'Concrete',.009,angle-yaw)
        tube([face(0,p,-.048),face(1,p,-.048)],.041,'Fitting')
        tube([face(.907,p)-up*.31,face(.492,p)],.019,'Galvanised steel')


for j,x in enumerate((-9.87,-14.22,-18.57)):
    solar_table(x, -.923, 6)
    solar_table(x, 4.51, 6-j)
for x in (-9.42,-9.03):
    block(x,-1.365,.34,.346,.274,.78,'Enclosure',.012)
    block(x,-1.515,.445,.227,.018,.236,'Louvre')
    block(x,-1.53,.51,.128,.019,.027,'Status')
finish_metal('Array frames')
mullions.flush('Panel mullions')


group('09  •  Site boundary')
net = Batch(['Fence mesh'])


def fence(a, b, sliding=False):
    start, end = yard(*a), yard(*b)
    length = (end-start).length
    direction = (end-start).normalized()
    n = max(1,round(length/(1.35 if not sliding else .87)))
    z = .208 if sliding else .134
    for i in range(n+1):
        p = start.lerp(end,i/n)
        box(p+up*.474,(.048,.048,.773),'Galvanised steel',0,angle-yaw)
    for h in (z,.847):
        tube([start+up*h,end+up*h],.022 if sliding else .014,'Galvanised steel')
    for i in range(1,7):
        p,q = start+up*(z+.089*i),end+up*(z+.089*i)
        net.face([p,q,q+up*.005,p+up*.005],0)
    for i in range(1,round(length/.078)):
        p = start+direction*(.078*i)
        q = p+direction*.006
        net.face([p+up*z,q+up*z,q+up*.85,p+up*.85],0)
    if sliding:
        tube([start+up*z, end+up*.843],.018,'Fitting')


for a,b in [((-7.884,-7.192),(gate-1.306,-7.192)),
            ((gate+1.306,-7.192),(10.667,-7.192)),
            ((-7.884,7.55),(10.667,7.55))]:
    fence(a,b)
for x in (-7.884,10.667):
    fence((x,-7.192),(x,7.55))
for side in (-1,1):
    x = gate+side*1.306
    fence((x,-7.159),(gate,-7.159),True)
    block(x,-7.191,.603,.107,.116,1.016,'Fitting')
    block(x,-7.191,1.139,.117,.136,.079,'Security amber',.017)
    for dz in (.343,.522):
        block(x,-7.264,dz,.115,.02,.055,'Access orange')
    block(x+.161*side,-6.823,.328,.305,.511,.449,'Enclosure')
    block(x+.161*side,-7.086,.376,.181,.014,.161,'Fitting')
    work_light('Gate light',yard(x,-7.32,1.11),4.2,.34,'ffc276',yard(x-side*.58,-8.43,.02))

# A handful of shielded lights cast small, separated pools across the yard.
for x,y,direction in [(-7.48,-5.4,1),(-6.36,6.75,1),(9.92,5.91,-1),
                      (9.97,-3.74,-1),(3.73,-6.94,-1),(-3.82,-6.94,1)]:
    shaft(x,y,.109,.103,.268,'Fitting')
    shaft(x,y,.36,.032,1.83,'Galvanised steel',.025,8)
    dx = direction*.132
    block(x+dx,y,2.243,.41,.166,.082,'Fitting',.014)
    block(x+dx,y,2.194,.298,.135,.031,'Light')
    work_light('Compound',yard(x+dx,y,2.135),22.8,.364,'ffd198',
               yard(x+direction*.89,y*.805,.164))
net.flush('Security fence')
finish_metal('Fence rails')


group('10  •  Descent to the port')
# Keep the inside of each bend clear. Along the drop the corrugations in
# the galvanised guardrail catch the light independently of the asphalt.
for start,end,side in ((67,123,1),(175,255,-1),(330,399,1)):
    for i in range(start,end+1,8):
        p = verge(i,side*1.29,-.05)
        box(p+up*.21,(.043,.066,.46),'Fitting',0,-yaw)
        if (i-start)%24 == 0:
            box(p+up*.45,(.074,.072,.072),'Access orange',0,-yaw)
    for h in (.275,.363):
        tube([verge(i,side*1.257,h) for i in range(start,end+1,2)],
             .038,'Galvanised steel',6)
finish_metal('Crash barriers')


def trailer(s):
    # The short tube trailer takes the straight stretch between the gate
    # and the first turn. A pair of skids supports each bank of cylinders.
    i = round(s*8)
    axle = (verge(i+10,0,0)-verge(i-10,0,0)).normalized()
    left = up.cross(axle).normalized()
    bearing = atan2(axle.y,axle.x)
    origin = verge(i,-.31,.029)
    def at(x,y,z):
        return origin+axle*x+left*y+up*z
    def panel(x,y,z,w,d,h,tone,r=0):
        box(at(x,y,z),(w,d,h),tone,r,bearing)
    panel(0,0,.34,4.36,.81,.155,'Graphite')
    for x in (-1.8,-1.37,.88,1.78):
        for side in (-1,1):
            rod(at(x,.272*side,.205),at(x,.455*side,.205),.214,'1e2026',n=14)
            rod(at(x,.448*side,.205),at(x,.468*side,.205),.123,'Brushed steel',n=10)
            rod(at(x,.468*side,.205),at(x,.481*side,.205),.064,'Fitting',n=8)
    # Squat cab with wraparound glazing, a white visor and exterior mirrors.
    panel(1.73,0,.615,.963,.956,.409,'Manifold',.052)
    panel(1.713,0,.985,.859,.91,.399,'Intake',.053)
    panel(1.702,0,1.216,.97,.976,.119,'Porcelain',.039)
    panel(1.321,0,1.013,.188,.937,.44,'Aquamarine')
    panel(2.22,0,.497,.056,.566,.222,'Graphite')
    for z in (.418,.48,.55):
        panel(2.255,0,z,.018,.53,.014,'Brushed steel')
    panel(2.219,0,.315,.09,.962,.121,'Enclosure',.013)
    for side in (-1,1):
        panel(2.099,.448*side,.994,.061,.036,.431,'Manifold')
        panel(2.082,.535*side,1.087,.032,.2,.036,'Fitting')
        panel(2.076,.608*side,.998,.055,.068,.172,'Graphite')
        panel(2.219,.372*side,.51,.047,.147,.097,'Light')
        panel(1.405,.385*side,1.315,.19,.106,.076,'Access orange',.024)
    panel(-.581,0,.455,3.316,.976,.099,'Manifold')
    for z in (.676,1.):
        for y in (-.306,0,.306):
            rod(at(-2.075,y,z),at(.927,y,z),.149,'Resin',n=12)
            rod(at(-2.139,y,z),at(-2.073,y,z),.072,'Fitting',.147,n=10)
    for x in (-2.187,-1.35,.21,1.015):
        panel(x,0,1.18,.075,.989,.057,'Brushed steel')
        for side in (-1,1):
            panel(x,.472*side,.813,.078,.059,.705,'Manifold')
            panel(x,.503*side,.459,.096,.024,.065,'Access orange')
    work_light('Dipped beams',at(2.29,0,.529),19,.47,'ffe2af',at(3.82,0,0))


trailer(6.99)


group('12  •  Esparto and rock roses')
# Patchy vegetation follows drainage cuts. Compacted soil at the fence and
# alongside the road stays clear, as do the graded photovoltaic terraces.
def open_ground(x,d,r):
    a,b = x*cos(angle)+d*sin(angle),-x*sin(angle)+d*cos(angle)
    if -8.19-r<a<10.93+r and -7.57-r<b<7.89+r:
        return False
    if -20.37-r<a<-8.44+r and -1.81-r<b<10.44+r:
        return False
    if d<gate_d+2+r:
        at = round((gate_d-d)*8)
        span = int((1.55+r)*8)+2
        if any((x-u)**2+(d-v)**2 < (1.46+r)**2
               for u,v in centerline[max(0,at-span):max(0,at+span):2]):
            return False
    return d<mouth(x)-.78


chips = Batch(['Chalk','Umber','Dusty verge'])
rockrose = Batch([surface('Scrub '+tone,tone,.75) for tone in
                  ('604e32','81713c','a69c52','c3aa62','74543a','7f8050',
                   '95945d','b4ab67','d3af6e','f1d1a1')])
esparto = Batch([surface('Stipa '+tone,tone,.72) for tone in
                 ('926944','ba9257','bc9d60','dbc076','efd59b','a99c61')])
sage = Batch([surface('Artemisia '+tone,tone,.72) for tone in
              ('3f4e34','737747','9a9856','a4a26c','a8ab88')])


def shard(x,d,r):
    p = xyz(x,d,ground(x,d)-.085*r)
    top = p+xyz(r*.17,0,r*rand(.32,.89))
    start = rand(0,6.28)
    corners = []
    for j in range(5):
        t = start+2*pi*j/5
        corners.append(p+xyz(1.22*cos(t),.84*sin(t),rand(-.19,.19))*r)
    idx = choose([0,0,1,1,2])
    for a,b in zip(corners,corners[1:]+corners[:1]):
        chips.face([a,b,top],idx)


def rose(x,d,r):
    p = xyz(x,d,ground(x,d)-.088*r)
    k = choose((0,0,4))
    for i in range(11):
        t = 2.4*i
        s = (i+.6)/11
        radius = r*sqrt(s)
        root = p+xyz(cos(t),sin(t),0)*radius*.32
        tip = p+xyz(cos(t),sin(t),1.02-s)*radius+up*(r*rand(.19,.598))
        side = xyz(-sin(t),cos(t),0)*r*.071
        rockrose.face([root-side,root+side,tip],k)
        for j in range(7):
            a = t+j*2.71
            shoot = tip+xyz(cos(a),sin(a),rand(.31,1.08))*r*rand(.15,.41)
            rockrose.leaf(root.lerp(tip,.44),shoot,r*rand(.084,.178),
                          a+pi*.5, k+choose((1,1,2,2,3)),r*.067)
            if j==1:
                rockrose.leaf(shoot,shoot+up*(.08*r),r*.054,t,choose((8,9)))


def tussle(x,d,r):
    p = xyz(x,d,ground(x,d)-r*.082)
    for j in range(29):
        t = j*2.38
        spread = rand(.26,1.)
        spoke = xyz(cos(t),sin(t),0)*r
        blade = xyz(-sin(t),cos(t),0)*r*.044
        base = p+spoke*spread*.31
        top = p+spoke*spread+up*r*(1.35-spread)+xyz(.18,0,0)*r
        bend = p+up*(1.168*r)+spoke*.49*spread
        esparto.arch(base,bend,top,blade,choose((0,1,1,2,3,5)))
        if j%7==0:
            ear = top+up*r*.51
            esparto.face([base-blade*.31,base+blade*.31,ear],1)
            esparto.leaf(ear-up*(.22*r),ear,r*.043,t,4)


def sagebrush(x,d,r):
    p = xyz(x,d,ground(x,d)-r*.118)
    for i in range(23):
        t = i*2.4
        reach = (i+1)/23
        base = p+xyz(cos(t),sin(t),0)*r*.14
        tip = p+xyz(cos(t)*reach,sin(t)*reach,1.53-reach)*r*rand(.74,1.19)
        edge = xyz(-sin(t),cos(t),.053)*r*.117
        bend = base.lerp(tip,.47)+up*(r*.144)
        sage.face([base,bend-edge,tip,bend+edge],choose((0,1,1,2,3,4)))


rng.seed(847)
for i in range(1084):
    d = rand(-73,19)
    x = rand(-1,1)*(23+.119*d)
    r = rand(.157,.484)
    if not open_ground(x,d,r):
        continue
    cover = cos(.41*x+sin(.38*d))+.79*sin(.57*x+.74*d)
    if i%7==1:
        gravel(x,d,r*1.15)
    elif i%3==0:
        tussle(x,d,r*.79)
    elif cover>-.74:
        rose(x,d,r)
    if cover>.37:
        for j in range(3):
            u = x+rand(-1.45,1.45)*r
            v = d+rand(-1.25,1.25)*r
            if open_ground(u,v,.157):
                rose(u,v,r*rand(.29,.67))
    for j in range(5):
        u,v = x+rand(-.86,.86),d+rand(-.69,.69)
        if open_ground(u,v,.14):
            shard(u,v,rand(.027,.148))

# Shattered stone on the spines of the dunes catches the last grazing
# sunlight. Keep occasional fleshy leaves as separate silhouettes.
for u,v,slope in [(-9,-31,-.16),(6,-53,.12),(-14,-14,.56),(14,8,-.38)]:
    for i in range(17):
        d = v+rand(-7.5,7.5)
        x = u+slope*(d-v)+rand(-1.31,1.31)
        r = rand(.177,.551)
        if open_ground(x,d,r):
            gravel(x,d,r)
            for j in range(7):
                shard(x+rand(-.57,.57),d+rand(-.55,.55),r*rand(.16,.47))
    for j in range(18):
        x,d = u+rand(-6.9,6.9), v+rand(-9.3,9.3)
        if open_ground(x,d,.53):
            sagebrush(x,d,rand(.26,.448))


def ledge(x,d,angle,length,height):
    # Short strata dip under the caliche. The jagged exposed edge is
    # steep on the windward side, with a fan of fine chips at its base.
    phase = rand(0,2*pi)
    vs, fs, ids = [], [], []
    for i in range(23):
        t = i/22
        u = (t-.5)*length
        profile = height*sin(pi*t)**.42*(.896+.17*cos(3.24*u+phase)+rand(-.12,.13))
        offset = .136*cos(2.4*u+phase)+.37*sin(u*.92+phase)
        for j,(dist,rise) in enumerate([(-1.17,-.24),(-.67,.35),(-.48,.89),
                                        (.16,1),(.79,.67),(2.63,-.32)]):
            v = offset+dist*height+rand(-.07,.07)
            xx = x+u*cos(angle)-v*sin(angle)
            dd = d+u*sin(angle)+v*cos(angle)
            h = ground(xx,dd)+profile*rise+rand(-.035,.037)-.05
            k = len(vs)
            vs.append(xyz(xx,dd,h))
            if i and j:
                fs.append((k-7,k-1,k,k-6))
                ids.append((0,1,0,1,2)[j-1])
            if j==0 and i%2==1:
                for _ in range(4):
                    shard(xx+rand(-.26,.26),dd+rand(-.65,-.2),rand(.054,.181))
    mesh('Worn stone',vs,fs,['Umber','Sandstone','Chalk'],False,ids)


for args_ in [(-8.3,-28,-.32,5.36,.48),(-6.4,-29.5,-.17,3.37,.342),
              (-12.4,-14,.38,4.63,.45),(-15.1,-13.8,.45,3.87,.31),
              (8.4,-40,.31,5.69,.51),(7.8,-41.8,.28,3.25,.34),
              (-.6,-21.5,-.16,6.84,.69),(-.4,-22.95,-.15,4.3,.36),
              (-7.9,-39.8,.36,5.34,.64),(4.65,-36.,-.24,5.6,.52),
              (-1.5,-53,.3,4.3,.46),(-3.7,-51.9,.22,6.4,.67),
              (12.5,-32,.49,6.23,.48),(17.3,6.27,-.47,5.13,.57)]:
    ledge(*args_)
chips.flush('Shale chips')
rockrose.flush('Dry thyme')
esparto.flush('Wind • Esparto grass')
sage.flush('Silver sage')


# Stands of agave on the schist banks. A folded blade has a blue shadow
# on one side of its rib and a sunlit yellow edge on the other. Only a few
# old rosettes have sent up a candelabra above the clump.
rosettes = Batch([surface('Pita '+tone,tone,.63) for tone in
                  ('34544a','557a62','659381','93af82','b6bb68','906036','e7ab3e')])


def agave(x,d,r,flower):
    p = xyz(x,d,ground(x,d)-.08*r)
    for i in range(24):
        a = 2.4*i
        reach = (i+1)/24
        step = xyz(cos(a),sin(a),0)*r*rand(.82,1.12)
        width = xyz(-sin(a),cos(a),0)*r*rand(.07,.144)
        edge = p+step*(.12+.41*reach)+up*r*(.999-.704*reach)
        crest = edge-up*.082*r
        end = p+step*reach+up*r*(1.76-1.52*reach)
        k = choose((0,0,1,1,2))
        for sign in (-1,1):
            wing = edge+width*sign
            rosettes.face([p,wing,crest],k)
            rosettes.face([crest,wing,end],k+(1 if sign==1 else 2))
    if flower:
        top = p+xyz(.17,0,3.76)*r
        rod(p,top,.043*r,'8e673e',.022*r,n=6)
        for i in range(11):
            a = 2.4*i
            v = top.lerp(p,.03+.038*i)
            point = v+xyz(cos(a),sin(a),.028)*r*(.18+.037*i)
            rosettes.face([v-up*r*.023,point,point+up*r*.043,v+up*r*.025],5)
            for j in range(5):
                u = a+2.4*j
                rosettes.leaf(point,point+xyz(cos(u),sin(u),1.61)*.113*r,.062*r,u,6)


rng.seed(1518)
for x,d,r in ((-3.7,-18,.7),(12,-19,.89),(-.5,-24,.8),(-8,-32,.78),
              (11,-31,.61),(4.3,-37,.7),(-6.4,-42,.75),(1.8,-50,.67),(8,-51,.81)):
    for j in range(12):
        u,v = x+rand(-2,2),d+rand(-1,1)
        size = r*rand(.41,1.21)
        if open_ground(u,v,size):
            agave(u,v,size,j==1 or j==6)
    for j in range(68):
        u,v = x+rand(-4,4),d+rand(-3,3)
        if open_ground(u,v,.42):
            if j%3:
                tussle(u,v,rand(.18,.51))
            else:
                rose(u,v,rand(.25,.59))
rosettes.flush('Ground cover • agaves')
rockrose.flush('Dry thyme • barranco')
esparto.flush('Wind • Esparto grass on the banks')


# --- The coast behind the plant ------------------------------------------------------------
#
# Whatever stands in front of the sea's horizon is modelled: the slope that carries the solar field on,
# the bay with its village, the cape and the terminal. The ranges beyond belong to the painted sky.
# Positions are (u, d): metres right of the middle of the frame, and depth behind the plant.

import bmesh
import numpy as np
import backdrop as bd
from city_kit import city_parts
from civic import lathe, rings
from hillside import C, S
from mathutils.bvhtree import BVHTree

bd.air(dawn='c3a3b4', day='aac6e2', evening='bfa3b4', dusk='76658f', night='24345f')
lens, sea = bd.Lens(), -1.07


def spread(u, d, z=sea):
    return lens.x+u/lens.scale(d,z)


def tierra(name, soil, dust, rock, seam, bush, air, *, scrub=.62):
    """Dry ground: earth and thyme on the level, bare strata where it is steep."""
    g = bd._Graph(surface(name,soil,.94))
    tilt_ = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Normal']).outputs[2]
    rough = g.math('MULTIPLY',g.math('SUBTRACT',g.noise(2.4),.5),.3)
    steep = g.node('MapRange',g.math('ADD',tilt_,rough),.93,.76,0.,1.).outputs[0]
    level = g.blend(g.node('MapRange',g.noise(.62,4.),.38,.62,0.,1.).outputs[0],color(soil),color(dust))
    tufts = g.node('MapRange',g.noise(4.6,4.),.52,.6,0.,scrub).outputs[0]
    level = g.blend(tufts,level,color(bush))
    face = g.blend(g.node('MapRange',g.noise(1.,4.,(.5,.5,6.4)),.38,.62,0.,1.).outputs[0],color(rock),color(seam))
    g.set(g.bs.inputs['Base Color'],g.blend(steep,level,face))
    lump = g.node('Bump')
    g.set(lump.inputs['Height'],g.noise(3.1,5.))
    lump.inputs['Strength'].default_value, lump.inputs['Distance'].default_value = .6, .12
    g.set(g.bs.inputs['Normal'],lump.outputs[0])
    bd._fade(material(name),air,.1)
    return name


soils = [[],[]]


def terrain(X, D, Z, mat):
    """A height field from arrays, ordered like grid_mesh. Its steep faces keep their edges."""
    nx, ny = X.shape
    vs = [xyz(*p) for p in np.stack((X,D,Z),-1).reshape(-1,3).tolist()]
    fs = [(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]
    k = len(soils[0])
    soils[0].extend(vs)
    soils[1].extend(tuple(k+q for q in f) for f in fs)
    for face in mesh('Shore',vs,fs,mat,True).data.polygons:
        face.use_smooth = face.normal.z > .8


def ravines(X, D, seed, size=1.):
    """Water-worn furrows, -1 at the bottom, that run down towards the viewer."""
    bend = .5*bd._noise(X*.7,D*.7,seed+8)
    h, a, b = bd._gullies(X/size+bend,D/size*.45,.18+0*X,1.+0*X,seed)
    f, _, _ = bd._gullies(X/size*2.3,D/size,.3*a,1.+.3*b,seed+3)
    return (.6*h+.4*f-.6)*(.75+.8*bd._noise(X*.42,D*.42,seed+5))


def swept(points, n):
    """A rounded line with n points through (u, d)."""
    a = np.linspace(0,1,len(points))
    t = np.linspace(0,1,n)
    out = []
    for k in (0,1):
        v = np.interp(t,a,[p[k] for p in points])
        r = max(1,n//len(points)//2)
        out.append(np.convolve(np.pad(v,r,'reflect',reflect_type='odd'),np.ones(2*r+1)/(2*r+1),'valid'))
    return out


# The hill above the array comes down to the bay in a rocky bluff.
west = [(17.4,-1.9),(19.5,-3.4),(22,-4.4),(25,-5.1),(29,-6.3),(33,-7.7),(36.5,-8.7),(42,-9.2)]
S_, T_ = np.meshgrid(np.linspace(0,1,68),np.linspace(0,1,46),indexing='ij')
D = 17.4+(41.-17.4)*T_
inland = 30.*(1-S_)**1.75-.8
shoreline = np.interp(D,*zip(*west))+.3*bd._noise(D*.55,D*0+2.,5)
X = shoreline-inland+.45*bd._noise(D*.31,inland*.22,8)
rim = 18.7-.118*X+1.3*np.cos(.5*X)+.68*np.sin(.91*X)+.36*np.sin(2.62*X)
climb = np.clip((D-rim+.6)/(37.-rim),0,1.3)
climb = np.minimum(1.,climb)**1.25
crown = .46*np.maximum(0,inland-.2)**.7
bluff = 1-np.exp(-(np.maximum(0,inland)/.55)**1.6)
H = bluff*(.94-.12*climb)+climb*crown+np.minimum(0,inland)*1.5
H += np.clip(inland,0,1)*climb*(.2*bd._fractal(X*.3,D*.36,3,4)+.05*bd._fractal(X*1.4,D*1.5,7,3))
H += .2*ravines(X,D,11,1.5)*np.exp(-((inland-.55)/.6)**2)
H -= np.maximum(0,D-37.4-.8*np.sin(X*.42))**1.4*.3
front = np.clip((rim-.35-D)/.8,0,1)
H = H*(1-front)+front*(.6+.38*bluff-.08)
terrain(X,D,sea+H,tierra('Ladera','b98a58','cfab78','8c6147','644639','6a693a',(18.,.02,42.,.17)))

# Around the bay: a beach below the village, cliffs from there out to the cape.
shore_u, shore_d = swept([(-25.,43.),(-20.,43.4),(-15.,44.2),(-12.,44.2),(-9.9,43.6),(-8.6,42.),(-7.9,40.),(-7.,38.2),(-5.7,37.),
    (-4.2,37.),(-3.,38.1),(-1.6,39.6),(0.,40.5),(2.2,41.1),(4.2,42.),(5.6,43.2),(6.5,44.8),(6.9,46.6),(6.3,48.4)],148)
a = np.linspace(0,1,148)
shore_u, shore_d = shore_u+.24*bd._fractal(a*41,a*0,4,3), shore_d+.42*bd._fractal(a*31,a*0+3,6,3)
shore_x = spread(shore_u,shore_d)
back_u = np.interp(a,(0,.12,.4,.8,1),(-25.,-21.,-9.,3.4,5.8))
back_x, back_d = spread(back_u,51.7), 51.7-1.9*np.exp(-((back_u+8.6)/2.4)**2)
T_ = np.linspace(-.07,1,36)[None,:]
T_ = np.sign(T_)*np.abs(T_)**1.35
X, D = shore_x[:,None]*(1-T_)+back_x[:,None]*T_, shore_d[:,None]*(1-T_)+back_d[:,None]*T_
inland = np.hypot(X-shore_x[:,None],D-shore_d[:,None])*np.sign(T_)
beach = np.exp(-((shore_u+5.9)/2.5)**6)[:,None]
far_side = np.clip((-shore_u-9.)/2,0,1)[:,None]
cliff = .1*beach+(1-beach)*(.86+.2*bd._noise(shore_u*.8,shore_u*0,9)[:,None]-.5*far_side)
H = cliff*(1-np.exp(-(np.maximum(0,inland)/(.34+.7*beach))**2))+np.minimum(0,inland)*1.6
H += np.clip(inland*.7,0,1)*(.07*bd._fractal(X*.4,D*.4,13,4)+.04*bd._fractal(X*1.5,D*1.5,17,3))
H += .42*ravines(X,D,23,1.6)*(1-beach)*np.exp(-((inland-.4)/.5)**2)
for x0,d0,wide_,deep,high in ((-4.7,43.1,2.4,3.5,2.05),(-2.,46.,3.2,2.6,.75),(7.2,46.8,2.2,1.9,.42),(-16.,49.,5.,2.4,.7)):
    lift = high*np.exp(-((X-x0)/wide_)**2-((D-d0)/deep)**2)*np.clip(inland/1.2,0,1)
    H += lift*(1+.16*ravines(X,D,31,2.2))
terrain(X,D,sea+H,tierra('Bahía','bd9160','d3b282','91684f','6c5044','71733f',(36.,.13,52.,.3)))

# The point on the right, across the mouth of the bay.
S_, T_ = np.meshgrid(np.linspace(-.04,1,48),np.linspace(0,1,27),indexing='ij')
S_ = np.sign(S_)*np.abs(S_)**1.3
along_ = 17.*S_
near_, far_ = 21.4-.6*S_-1.6*np.sin(S_*3.)-.4*bd._noise(S_*9,S_*0,3), 25.4+4.4*S_+.5*bd._noise(S_*8,S_*0+4,5)
D = near_*(1-T_)+far_*T_
X = spread(13.6,24.)+along_+.35*bd._noise(D*.7,D*0+1.,9)
inland = np.minimum(np.minimum(D-near_,(far_-D)*1.),along_*1.1)
H = (1.02+.1*bd._noise(X*.5,D*.2,7))*(1-np.exp(-(np.maximum(0,inland)/.42)**1.8))+np.minimum(0,inland-.06)*1.8
H += np.clip(inland,0,1)*(.34*np.maximum(0,along_-1.)**.62*np.sin(pi*np.clip(T_*.9+.05,0,1))+.1*bd._fractal(X*.5,D*.6,3,4))
H += .5*ravines(X,D,41,1.7)*np.exp(-((inland-.5)/.6)**2)
terrain(X,D,sea+H-.12*(T_==0)-.12*(T_==1),tierra('Punta','b98a58','cfab78','8a5f46','624438','6a693a',(18.,.02,42.,.17)))

# An island on the horizon.
S_, T_ = np.meshgrid(np.linspace(-1,1,44),np.linspace(-1,1,17),indexing='ij')
r = np.hypot(S_,T_)
X, D = spread(9.9,48.)+2.05*S_*(1+.1*bd._noise(T_*2.,S_*0,4)), 48.+1.7*T_
H = np.clip(1-r**2.6,0,1)*(.6+.75*np.exp(-((S_+.36)/.32)**2)+.22*np.exp(-((S_-.4)/.25)**2))
H = 1.05*H*(1+.2*ravines(X,D,51,1.3))-.16*(r>.985)-.05
terrain(X,D,sea+H,tierra('Isla','a8815c','b99a70','8a6450','6d5046','6f7049',(36.,.24,52.,.44)))
tree = BVHTree.FromPolygons(*soils)


def footing(x, d, sunk=0.):
    hit = tree.ray_cast(xyz(x,d,20),Vector((0,0,-1)))[0]
    return (hit.z if hit else sea)-sunk


horizon = 6.55
nearer = []


def sierra(name, d, haze, line, limit, **options):
    """A range that ends where it meets the open sea, limit metres right of the middle."""
    options = dict(dict(rugged=.62,treeline=1.1,extent=28.5,rock=('a98c78','85706a'),cover=('93845c','ab9468'),mist=.2),**options)
    found = bd.mountains(name,[(u,v-horizon) for u,v in line],d,.5-horizon/lens.rise,haze=haze,**options)
    # Leave out what lies in the sea or behind the ranges in front.
    form, ob = bmesh.new(), sc.objects['Valley • '+name]
    form.from_mesh(ob.data)
    gone = []
    for v in form.verts:
        u, top = lens.see(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z)
        front, own = (max((float(np.interp(u,r.us,r.heights)) for r in rows),default=0.) for rows in (nearer,[found]))
        if u > limit or front > .5 and (.5-top)*lens.rise-horizon < min(front,own)-1.1:
            gone.append(v)
    bmesh.ops.delete(form,geom=gone,context='VERTS')
    form.to_mesh(ob.data)
    form.free()
    nearer.append(found)


# The two volcanic cones of the Frailes by the sea, the bare ranges of the desert, and snow on the Sierra
# Nevada far behind them. All of them leave a gap for the low sun.
sierra('Los Frailes',70.,.32,[(-31,7.4),(-24,8.),(-18.5,7.5),(-15.4,8.1),(-12.6,7.3),(-10.6,6.6),(-9.5,4.6),(-7.6,4.6),(-6.8,6.6),(-5.,7.),(-2.6,7.1),(-.6,7.5),(.5,8.3),(1.25,9.05),(1.6,9.2),(2.,9.05),
    (2.8,8.1),(3.4,7.7),(3.9,8.1),(4.4,8.5),(4.8,8.3),(5.6,7.5),(6.5,6.9),(7.2,6.4),(7.8,6.2)],7.2,sky=.12,rugged=.86,rock=('9e7056','624d56'),cover=('726937','8f7648'),extent=34.,detail=1.3,seed=5)
sierra('Sierra Alhamilla',88.,.52,[(-31,8.4),(-26,8.),(-21,8.6),(-17,7.9),(-13.6,8.2),(-11.8,7.3),(-10.2,6.6),(-9.5,4.6),(-7.6,4.6),(-7.2,6.6),(-6.2,7.3),(-4.4,8.3),(-2.6,7.9),(-.4,8.3),
    (1.8,7.7),(4.6,8.),(6.4,7.3),(7.7,6.8),(8.4,6.4),(9,6.2)],8.4,sky=.2,detail=.74,seed=8)
sierra('Sierra Nevada',104.,.64,[(-31,8.6),(-24,9.1),(-18,8.3),(-14.4,9.),(-12.6,8.),(-11.2,7.2),(-10.,6.5),(-9.5,4.6),(-7.6,4.6),(-7.2,6.7),(-6.3,7.8),(-4.9,9.3),(-3.9,9.7),(-2.7,9.2),
    (-1.5,9.8),(-.2,9.),(1.8,8.3),(4.4,7.4),(6.,6.7),(8,6.5)],6.4,snow=1.8,rugged=.9,sky=.3,mist=.3,cover=('8b8078','9a8c80'),treeline=.4,detail=.74,seed=21)


# --- What people built there --------------------------------------------------------------

whim = Random(1947)
WHITES = ('fbf5e9','f6ecda','f1e4cd','fbf7ef')


def cube(b, x, d, z, w, l, h, turn, wall, roof=None):
    """A flat-roofed block without its underside. Returns a function that draws on its walls."""
    c, s = cos(turn), sin(turn)
    def at(u, v, q):
        return x+u*c-v*s, d+u*s+v*c, z+q
    vs = [at(u*w/2,v*l/2,q) for q in (0,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.add(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],wall)
    b.add(vs[4:],[(0,1,2,3)],roof or wall)

    def pane(side, u, q, a, e, mat):
        # side 0 looks towards the viewer, 1 to the right, -1 to the left
        k = .012
        p = [(u-a/2,q),(u+a/2,q),(u+a/2,q+e),(u-a/2,q+e)]
        b.face([at(i,-l/2-k,j) if not side else at(side*(w/2+k),side*i,j) for i,j in p],mat)
    return pane


def casa(b, x, d, w, l, h, turn, wall, lit=.45, z=None):
    """A whitewashed house with a few small windows, some of them lit at night."""
    z = min(footing(x+a*w,d+c*l) for a in (-.45,0,.45) for c in (-.45,.45)) if z is None else z
    pane = cube(b,x,d,z-.12,w,l,h+.12,turn,wall,whim.choice(('e6d3b8','efe2cd','d9c4a8')))
    for side, wide_ in ((0,w),(-1,l),(1,l)):
        n = max(1,round(wide_/.3))
        for i in range(n):
            for floor in range(1 if h < .5 else 2):
                if whim.random() < .3:
                    continue
                door = not floor and whim.random() < .3
                mat = bd._spark('ffb868',3.4) if whim.random() < lit else whim.choice(('4b545c','3d6f8e','5a5148'))
                pane(side,(i+.5-n/2)*wide_/n+whim.uniform(-.03,.03),.14+(0 if door else .11)+.27*floor,.085,.17 if door else .11,mat)
    return z+h


def palma(b, x, d, z, h):
    lean = whim.uniform(-.12,.12)*h
    b.tube((x,d,z-.05),(x+lean,d,z+h),.028*h,'8a6d52',.02*h,n=5)
    for k in range(12):
        a, r = 2*pi*(k+whim.uniform(-.3,.3))/12, h*whim.uniform(.34,.46)
        up_ = whim.uniform(.05,.2)*h if k%2 else whim.uniform(-.02,.08)*h
        rib = [(0,0),(.4*r,up_+.03*h),(.78*r,up_-.05*h),(r,up_-.22*h)]
        for (p,q),(i,j),t,v in zip(rib,rib[1:],(.018,.05,.04),(.05,.04,.008)):
            c, s = cos(a), sin(a)
            b.face([(x+lean+p*c+t*h*s,d+p*s-t*h*c,z+h+q),(x+lean+i*c+v*h*s,d+i*s-v*h*c,z+h+j),
                    (x+lean+i*c-v*h*s,d+i*s+v*h*c,z+h+j),(x+lean+p*c-t*h*s,d+p*s+t*h*c,z+h+q)],'6f7f45' if k%3 else '5b6b3a')


def drape(points, width, mat, lift=.03, step=.45):
    """A strip painted on the ground."""
    vs, fs = [], []
    for x,d,u,v in bd._walk(points,step):
        for s in (-1,1):
            p, q = x-s*v*width/2, d+s*u*width/2
            vs.append(xyz(p,q,footing(p,q)+lift))
        if len(vs) > 2:
            k = len(vs)-4
            fs.append((k,k+1,k+3,k+2))
    mesh('Ground cover • '+mat,vs,fs,mat)


for name, tone, shade in (('Pista','dcc09a','b89a76'),('Balate','8a6a50','5f4a3b'),('Pitas','6a7440','4f5a34')):
    bd._fade(surface(name,tone,.92,texture=(shade,(1.7,1.7,1.7),.02)),(18.,.02,52.,.28),.1)


# The array goes on in terraces up the hill, each on its own shelf above a dry-stone wall.
group('21  •  Levante • placas')
b = city_parts()
for row in range(7):
    d0, k = 22.+3.05*row-.105*row*row, 1-.08*row
    edge = float(np.interp(d0,*zip(*west)))-1.5-.25*row
    shelf = []
    x = edge
    while x > -31:
        shelf.append((x,d0+.8*float(bd._noise(np.array(x*.13),np.array(.4+.1*row),5))))
        x -= .5
    level = [footing(p,q) for p,q in shelf]
    level = np.convolve(np.pad(level,4,'edge'),np.ones(9)/9,'valid')
    way, high = np.array(shelf), np.maximum(level,[footing(p,q) for p,q in shelf])
    drape([(p,q-.12) for p,q in shelf[::3]],1.35*k,'Pista',.025)
    drape([(p,q-.86*k) for p,q in shelf[::3]],.2*k,'Balate',.03)
    x, run = edge-.3, 0
    gap = whim.randrange(4,9)
    while x > -30.4:
        w, run = 1.75*k, run+1
        if run != gap and (row != 3 or run > 2):
            def corner(a, t):
                p = x-w/2+a*(w/2-.02)
                q, z = (float(np.interp(-p,-way[:,0],v)) for v in (way[:,1],high))
                return p, q+(t-.5)*.6*k, z+(.12+.44*t)*k
            for m in range(3):
                a0, a1 = -1+2*m/3, -1+2*(m+1)/3
                b.face([(i,j+.03,z-.034) for i,j,z in (corner(a0,-.04),corner(a1,-.04),corner(a1,1.04),corner(a0,1.04))],'d6d8da')
                a0, a1 = a0+.016, a1-.016
                for t0,t1 in ((0,.485),(.515,1)):
                    b.face([corner(a0,t0),corner(a1,t0),corner(a1,t1),corner(a0,t1)],'Placas')
            for a in (-.8,.8) if row < 2 else ():
                i, j, z = corner(a,.6)
                b.vertical(i,j,footing(i,j)-.05,z-.03,.022,'8f9296',n=4)
        elif run == gap:
            gap += whim.randrange(4,9)
        x -= w+.05
surface('Placas','22396b',.2,.3)
bd.put(b,'Terrazas solares',0,0,0,haze=.08)

# A white village climbs the crag above its beach.
group('21  •  Levante • pueblo')
b = city_parts()
taken = []


def free(x, d, r):
    if any(hypot(x-p,(d-q)*1.2) < r+t for p,q,t in taken):
        return False
    taken.append((x,d,r))
    return True


church_x, church_d = spread(-5.15,42.7), 42.7
taken.append((church_x,church_d,.75))
for row in range(9):
    d0 = 38.3+.62*row
    k = 1-.045*row
    half = (3.1,3.3,3.2,2.9,2.6,2.2,1.9,1.6,1.3)[row]
    for i in range(round(2*half/(.5*k))):
        u = -5.45+.09*row-half+.5*k*(i+.5)+whim.uniform(-.1,.1)
        d = d0+whim.uniform(-.2,.2)
        x, w = spread(u,d), k*whim.uniform(.5,.86)
        if whim.random() < .1 or min(footing(x-.6*w,d-.4),footing(x+.6*w,d-.4)) < sea+.05 or not free(x,d,.36*w):
            continue
        l, h, turn = k*whim.uniform(.5,.7), k*whim.choice((.34,.38,.42,.55,.6)), whim.choice((-.3,-.1,.12,.35))+whim.uniform(-.1,.1)
        wall = whim.choice(WHITES) if whim.random() < .84 else whim.choice(('e2b47c','dfc49a','d9a588','bcd0d6'))
        top = casa(b,x,d,w,l,h,turn,wall)
        if whim.random() < .3:
            cube(b,x-.12*w,d+.1*l,top,.5*w,.55*l,.2*k,turn,wall)
bd.put(b,'Pueblo blanco',0,0,0,haze=.16)

b = city_parts()
ground_ = min(footing(church_x+i,church_d+j) for i in (-.5,0,.5) for j in (-.3,.3))
pane = cube(b,.2,0,-.2,1.05,.62,.68,0,'fbf5e9')
for i in (-.3,0,.3):
    pane(0,i,.5,.07,.14,bd._spark('ffb868',4.))
b.add([(x_,y_,z_) for x_ in (-.36,.76) for y_,z_ in ((-.36,.47),(0,.72),(.36,.47))],[(0,3,4,1),(1,4,5,2),(3,5,4),(0,1,2)],'b9694a')
pane = cube(b,-.46,-.1,-.2,.36,.36,1.3,0,'fbf5e9')
for i in (-1,0,1):
    pane(i,0,.95,.12,.2,bd._spark('ffc27a',5.))
pane(0,0,0,.13,.3,'5a4632')
for z_,w_ in ((1.09,.43),(.86,.4)):
    b.block(-.46,-.1,z_,w_,w_,.045,'e8c89c')
lathe(b,-.46,-.1,[(1.1,.15),(1.24,.16),(1.33,.11),(1.39,.03),(1.46,.02)],'3f86a0',10)
b.vertical(-.46,-.1,1.45,1.62,.01,'4c4d52',n=4)
b.block(-.46,-.1,1.56,.08,.012,.012,'4c4d52')
bd.put(b,'Iglesia',church_x,church_d,ground_,.16,haze=.14,flood=.5)

# Date palms by the beach and beside the church, boats drawn up on the sand and at their moorings.
b = city_parts()
for u,d,h in ((-7.35,38.15,.95),(-6.9,37.75,1.15),(-6.55,37.95,.9),(-4.55,37.75,1.1),(-4.05,37.95,.85),(-3.5,38.8,1.),(-6.,42.2,.8),(-4.25,42.4,.85),
              (-7.7,40.4,.8),(-3.05,40.6,.75)):
    palma(b,spread(u,d),d,footing(spread(u,d),d),h)
bd.put(b,'Palmeras',0,0,0,haze=.14)
b = city_parts()
for u,d,turn,tone,line in ((-6.35,37.25,.5,'f4efe4','2f7f9e'),(-5.75,37.1,.3,'3b86a4','f4efe4'),(-5.05,37.2,.9,'f4efe4','b8503a'),(-6.75,35.3,-.2,'f4efe4','2f7f9e'),
                           (-7.65,34.1,.2,'f4efe4','b8503a'),(-8.4,36.6,.5,'3b86a4','f4efe4'),(-5.3,34.9,.1,'f4efe4','3d6f8e')):
    x, l = spread(u,d), .62
    z, c, s = max(sea-.02,footing(x,d)+.02), cos(turn), sin(turn)
    for lo,hi,mat,q in ((-.03,.09,tone,1.),(.09,.125,line,1.06)):
        rings(b,[[(x+(i*f*l)*c-(j*f*l*q)*s,d+(i*f*l)*s+(j*f*l*q)*c,z+v) for i,j in ((-.5,-.13),(.2,-.17),(.5,0),(.2,.17),(-.5,.13))]
                 for v,f in ((lo,.84),(hi,1.))],mat)
    if u < -6.7:
        b.block(x-.08*c,d-.08*s,z+.18,.14,.11,.13,'fbf5e9')
        b.vertical(x+.06*c,d+.06*s,z+.1,z+.42,.008,'8a6d52',n=3)
bd.put(b,'Barcas',0,0,0,haze=.13)

# Plastic greenhouses cover the plain, as everywhere along this coast, and catch the low light.
group('21  •  Levante • invernaderos')
for name, tone, warm in (('Plástico','c9d0cb',1.),('Lona','a3aeaa',.25)):
    sheet = bd._Graph(surface(name,tone,.26))
    sheet.bs.inputs['Emission Color'].default_value = color('ffddb8')
    sheet.set(sheet.bs.inputs['Emission Strength'],sheet.math('MULTIPLY',sheet.daily({p: warm*v for p,v in dict(day=.1,evening=.34,dawn=.24,dusk=.05,night=.01).items()}),
              sheet.node('MapRange',sheet.noise(.4,2.),.4,.62,.05,1.).outputs[0]))
b = city_parts()
for left,right,d0,d1,turn in ((-22.5,-13.4,45.9,50.2,.05),(-12.6,-9.5,45.,48.7,-.05),(-3.,5.,43.6,50.4,.05)):
    d = d0
    while d < d1:
        u = left+whim.uniform(0,.5)
        while u < right:
            wide_, deep = whim.uniform(1.1,1.9), whim.uniform(.55,.8)
            x, spans = spread(u+wide_/2,d), round(wide_/.2)
            inside = footing(x-1.,d-.5) > sea+.35 and footing(x+1.,d-.5) > sea+.35
            u += wide_+whim.uniform(.12,.3)
            if not inside or whim.random() < .16 or hypot(u-wide_/2-5.7,(d-45.4)*.5) < 1.3 or not free(x,d,.3):
                continue
            z, w = max(footing(x+i,d+j) for i in (-.7,0,.7) for j in (-.4,.4))-.03, wide_/spans/lens.scale(d)
            for m in range(spans):
                i = (m-spans/2)*w
                rows = [(x+i+e*w,d+j+turn*(i+e*w),z+q) for j in (-deep/2,deep/2) for e,q in ((0,.1),(.5,.17),(1,.1))]
                b.add(rows,[(0,1,4,3),(1,2,5,4)],'Plástico')
                b.add(rows[:3]+[(p,q,z-.15) for p,q,_ in (rows[0],rows[2])],[(3,4,2,1,0)],'Lona')
        d += whim.uniform(.95,1.2)
bd.put(b,'Invernaderos',0,0,0,haze=.2)

# Rows of agave between the greenhouses and the village.
for u0,u1,d0,d1,lean in ((-12.4,-10.7,45.2,48.6,.8),(-10.4,-8.9,45.6,48.2,.5),(-8.6,-7.6,43.4,46.4,.2)):
    for k in range(round((u1-u0)/.18)):
        u = u0+.18*k
        drape([(spread(u,d0),d0),(spread(u,d1)+lean,d1)],.09,'Pitas',.03,.7)

# The lighthouse and its keeper's house on the cape.
group('21  •  Levante • faro')
x, d = spread(5.75,45.4), 45.4
z = footing(x,d)
bd.put(bd.lighthouse(1.95,wall='f7f1e4',bands=None),'Faro',x,d,z-.05,haze=.14)
b = city_parts()
casa(b,x-.72,d+.1,.95,.5,.34,.1,'fbf5e9')
casa(b,x-1.5,d+.3,.5,.42,.28,.1,'f1e4cd')
bd.put(b,'Casa del farero',0,0,0,haze=.14)

# --- The terminal ---------------------------------------------------------------------------
#
# The pipeline crosses the dunes to two cold tanks on a quay. From there a trestle carries it out to the
# loading arms, and a white carrier takes the hydrogen on board.

group('21  •  Terminal')
quay_z = -.42
root, head = (8.75,23.4), (12.35,33.1)


def line(b, points, r, mat, n=7):
    for p,q in zip(points,points[1:]):
        b.tube(p,q,r,mat,n=n)


bd._fade(surface('Escollera','a08c74',.95,texture=('6b5a4a',(1.6,1.6,2.2),.12)),.05)
b = city_parts()
quay = [(8.1,17.6),(14.,17.2),(14.6,22.9),(13.5,24.),(8.4,24.2),(7.7,22.6)]
rings(b,[[(x+(x-11.2)*k,d+(d-20.8)*k,z) for x,d in quay] for z,k in ((-1.8,.09),(-.95,.035),(quay_z-.12,0))],'Escollera')
rings(b,[[(x+(x-11.2)*.014,d+(d-20.8)*.014,z) for x,d in quay] for z in (quay_z-.12,quay_z+.02)],'cdbfa8')
r = 1.02
for x,d in ((9.55,20.2),(12.15,19.9)):
    z = quay_z+.02
    lathe(b,x,d,[(z,r*1.09),(z+.1,r*1.09)],'a9a198',28)
    lathe(b,x,d,[(z+.1,r),(z+.86,r)],'Porcelain',28,caps=False)
    lathe(b,x,d,[(z+.86,r*1.004),(z+.97,r*1.004)],'Aquamarine',28,caps=False)
    lathe(b,x,d,[(z+.97+.36*sin(t),r*cos(t)) for t in (0,.25,.5,.75,1.,1.25,1.5)],'Porcelain',28)
    lathe(b,x,d,[(z+1.3,.15),(z+1.43,.15)],'Galvanised steel',10)
    for k in range(20):
        a = pi*k/10
        b.vertical(x+r*.97*cos(a),d+r*.97*sin(a),z+.97,z+1.12,.011,'Galvanised steel',n=3)
        c = a+pi/10
        b.tube((x+r*.97*cos(a),d+r*.97*sin(a),z+1.12),(x+r*.97*cos(c),d+r*.97*sin(c),z+1.12),.011,'Galvanised steel',n=3)
    # The stair winds up the shell towards the viewer.
    for k in range(12):
        a = -2.5+.12*k
        b.block(x+(r+.07)*cos(a),d+(r+.07)*sin(a),z+.08+.078*k,.15,.13,.03,'Galvanised steel')
cube(b,13.75,20.6,quay_z,.7,1.05,.46,.05,'Enclosure')(0,0,.05,.18,.3,'Graphite')
bd.put(b,'Terminal • depósitos',0,0,0,haze=.04)

# Two pipes on low sleepers from the yard over the dunes, then along the trestle.
b = city_parts()
way = [(9.75,2.55),(9.75,7.4),(8.9,8.),(8.9,17.9),(8.2,18.6),(8.2,22.6),(root[0],root[1])]
for s_,mat,r in ((-.1,'Manifold',.05),(.08,'Chrome',.04)):
    spine = []
    for k,((x,d),(p,q)) in enumerate(zip(way,way[1:])):
        n = max(1,round(hypot(p-x,q-d)/1.1))
        for i in range(n+(k == len(way)-2)):
            u, v = x+(p-x)*i/n, d+(q-d)*i/n
            z = max(quay_z+.02 if v > 17.5 else -9,ground(u,min(v,mouth(u)-.2)))+.2
            spine.append((u+s_,v,z))
    spine = [(u,v,(a[2]+2*z+c[2])/4) for a,(u,v,z),c in zip(spine[:1]+spine,spine,spine[1:]+spine[-1:])]
    line(b,spine,r,mat)
for x,d,z in spine[1::2]:
    b.block(x-.1,d,z-.13,.4,.1,.1,'Concrete')
    b.vertical(x-.1,d,z-.9,z-.13,.045,'Concrete',n=4)
b.block(way[0][0]-.02,way[0][1],ground(*way[0])+.16,.62,.5,.36,'Concrete')
bd.put(b,'Terminal • hidroducto',0,0,0)

b = city_parts()
(x0,d0),(x1,d1) = root, head
span = hypot(x1-x0,d1-d0)
ux, ud = (x1-x0)/span, (d1-d0)/span
deck = quay_z+.16


def pier(u, v, z):
    return x0+ux*u-ud*v, d0+ud*u+ux*v, z


def slab(u0, u1, w, z, t, mat):
    vs = [pier(u,v,q) for q in (z-t,z) for u,v in ((u0,-w/2),(u1,-w/2),(u1,w/2),(u0,w/2))]
    b.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)


slab(-.6,span,.56,deck,.08,'cfc6b8')
for k in range(10):
    u = .4+(span-.6)*k/9
    slab(u-.08,u+.08,.74,deck-.08,.09,'aaa195')
    for v in (-.29,.29):
        b.tube(pier(u,1.4*v,sea-.5),pier(u,v,deck-.1),.04,'8f877e',n=6)
    b.vertical(*pier(u,.24,0)[:2],deck,deck+.55,.013,'Galvanised steel',n=4)
    b.block(*pier(u,.18,deck+.55),.05,.05,.03,bd._spark('ffd9a0',7.))
for v,mat,r in ((-.17,'Manifold',.045),(-.06,'Chrome',.035)):
    line(b,[pier(-.6,v,deck+.1),pier(span+.2,v,deck+.1)],r,mat)
for s_ in (-.27,.27):
    for h in (.11,.22):
        line(b,[pier(0,s_,deck+h),pier(span,s_,deck+h)],.008,'Galvanised steel',3)
# The platform at the end lies along the ship, with a dolphin on either side.
px, pd = pier(span+.25,0,0)[:2]
rings(b,[[(px+i*k,pd+j*k,z) for i,j in ((-1.,-.36),(1.,-.36),(1.,.4),(-1.,.4))] for z,k in ((deck-.14,.98),(deck+.02,1.))],'cfc6b8')
for i in (-.85,0,.85):
    for j in (-.28,.3):
        b.vertical(px+i,pd+j,sea-.5,deck-.1,.05,'8f877e',n=6)
for s_ in (-1,1):
    i = px+2.*s_
    lathe(b,i,pd+.26,[(sea-.4,.11),(deck-.16,.11),(deck-.16,.17),(deck-.08,.17)],'b7ab9b',8)
    b.tube((px+1.*s_,pd+.16,deck),(i,pd+.26,deck-.1),.026,'Galvanised steel',n=4)
for i,mat in ((-.4,'Enclosure'),(0,'Manifold'),(.4,'Enclosure')):
    b.vertical(px+i,pd+.05,deck,deck+.58,.042,mat,n=7)
    b.tube((px+i,pd+.05,deck+.56),(px+i+.04,pd-.16,deck+1.2),.03,mat,n=6)
    b.tube((px+i+.04,pd-.16,deck+1.2),(px+i+.02,pd+.66,deck+.86),.026,mat,n=6)
    b.block(px+i+.02,pd-.24,deck+1.02,.09,.12,.12,'Fitting')
    b.vertical(px+i+.02,pd+.66,deck+.62,deck+.86,.026,'Access orange',n=6)
bd.put(b,'Terminal • pantalán',0,0,0,haze=.06)

# The carrier: a long white hull with a teal sheer line and three cold tanks under capsule domes.
b = city_parts()
l, w = 6., 1.
plan = ((-.5,-.36),(-.47,-.47),(.26,-.5),(.4,-.34),(.47,-.14),(.5,0),(.47,.14),(.4,.34),(.26,.5),(-.47,.47),(-.5,.36))


def hull(rows, mat, caps=True):
    rings(b,[[(x*l+(x > .3)*z*2.1*(x-.3),y*w*s_,z) for x,y in plan] for z,s_ in rows],mat,caps)


hull(((-.3,.9),(.03,.95),(.06,.95)),'a8553f')
hull(((.06,.951),(.38,.985)),'f4f1ea',False)
hull(((.38,.986),(.47,1.)),'Aquamarine',False)
hull(((.47,.998),(.55,1.),(.56,.97)),'f4f1ea')
for x in (-.72,.5,1.72):
    n, m, r, half = 14, 7, .47, .13
    vs = []
    for i in range(2*m):
        t = (i if i < m else i-1)/(2*m-2)*pi
        vs.extend((x+(-half if i < m else half)-r*cos(t),.92*r*sin(t)*cos(pi*j/n),.56+1.02*r*sin(t)*sin(pi*j/n)) for j in range(n+1))
    b.add(vs,[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(2*m-1) for j in range(n)],'Porcelain')
    b.vertical(x,0,1.02,1.12,.05,'Galvanised steel',n=6)
line(b,[(-1.35,-.05,1.09),(2.2,-.05,1.09)],.026,'Manifold')
line(b,[(-1.35,.05,1.09),(2.2,.05,1.09)],.02,'Chrome')
b.vertical(2.62,0,.55,1.22,.02,'f4f1ea',n=5)
z = .55
for k,(a,q,t) in enumerate(((.86,.9,.2),(.76,.84,.19),(.7,.8,.19),(.6,1.,.2))):
    b.block(-2.12+.03*k,0,z+t/2,a,q*w,t,'f8f5ee')
    b.block(-2.12+.03*k,0,z+t*.55,a+.012,q*w+.012,.05 if k < 3 else .08,bd._spark('ffd08a',2.6) if k in (1,2) else '3b4650')
    z += t
b.block(-2.7,0,.95,.28,.42,.8,'f8f5ee')
b.block(-2.7,0,1.28,.29,.43,.1,'Aquamarine')
b.block(-2.7,0,1.4,.2,.26,.1,'Graphite')
b.vertical(-2.06,0,z,z+.4,.018,'f8f5ee',n=4)
b.block(-2.06,0,z+.28,.03,.34,.03,'f8f5ee')
b.block(-2.06,0,z+.41,*([.045]*3),bd._spark('ffe2b0',8.))
bd.put(b,'Terminal • metanero blanco',px+.02,pd+1.22,sea+.02,.04,haze=.08)

for x,d,z,power,size in ((10.85,18.75,quay_z+.9,20,.3),(12.9,18.55,quay_z+.9,13,.3),(px-.6,pd-.3,deck+1.,9,.25)):
    work_light('Terminal light',xyz(x,d,z),power,size,'ffcf94')
for u,d,h,power in ((-6.6,38.2,1.,17),(-5.4,39.6,1.3,17),(-4.2,40.8,1.3,13)):
    x = spread(u,d)
    work_light('Farola',xyz(x,d,footing(x,d)+h),power,.3,'ffb469')

# Sails off the cape, a freighter on the horizon and the old watchtower on the point.
for u,d,size,turn in ((7.9,43.4,.8,.25),(9.2,46.6,.55,2.9),(10.5,40.6,.95,-.3),(13.6,43.5,.85,.35),(16.4,47.,.6,2.8)):
    bd.put(bd.ship(size,'sail'),'Vela',spread(u,d),d,sea,turn,haze=.0025*d)
bd.put(bd.ship(3.3,'container',hull='4a5668'),'Carguero',spread(15.1,50.6),50.6,sea-.05,.04,haze=.34)
x, d = spread(16.4,24.4), 24.4
b = city_parts()
lathe(b,0,0,[(-.4,.66),(.9,.55),(1.5,.5),(1.56,.57),(1.74,.57)],'c79f72',14)
b.block(-.05,-.545,.95,.17,.06,.24,'4a3a30')
b.block(.3,-.42,1.68,.12,.2,.2,'c79f72')
bd.put(b,'Torre vigía',x,d,footing(x,d),0,haze=.05)

# Turbines stand along the ridge behind the village, still and small. They belong to the painted sky.
for u,h,a in ((-3.5,2.6,.4),(-2.1,2.4,1.2),(-.8,2.25,.1),(.3,2.1,.8),(-20.5,3.2,.9),(-18.3,3.,.2),(-16.2,2.8,1.3),(-14.2,2.65,.6),(-12.4,2.5,1.7)):
    x, z = lens.at(u,.5-6.95/lens.rise,58.)
    bd.put(bd.turbine(h,angle=a),'Aerogenerador',x,58.,z,haze=.2,paint=True)
