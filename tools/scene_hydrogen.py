"""A solar-powered hydrogen plant on a dry, windswept Mediterranean headland."""
from math import radians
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
surface('Caliche', 'd6b98c', .86, texture=('9d7f65', (2.94,3.18,3.1), .052))
surface('Chalk', 'd7b684', .79, texture=('96725b', (2.8,3.7,5.1), .079))
surface('Umber', 'ae835f', .76, texture=('624936', (3.4,3.6,6.3), .062))
surface('Siliceous marl', 'a18975', .78, texture=('61524e', (1.4,1.65,2.9), .081))
surface('Sandstone', 'bf956b', .82, texture=('674739', (2.14,2.35,3.4), .12))
surface('Dusty verge', 'c8ac8f', .82, texture=('88725a', (6,6,3), .021))
surface('Bitumen', '72696a', .7, texture=('514949', (7,6,1), .015))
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
coastal_air('Siliceous marl', 11, 55, .81)
coastal_air('Fjord', 23, 50, .45)
for node in material('Fjord').node_tree.nodes:
    if node.type == 'VALTORGB':
        node.color_ramp.elements[0].color = color('144160')
        node.color_ramp.elements[1].color = color('318597')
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
    return -.032+relief*(.095+fold)-.346*max(0, d-mouth(x))**1.45


def plain(i,j):
    x, d = -36+72*i/301, -78+108*j/491
    return xyz(x,d,ground(x,d))


grid_mesh('Plain', 301, 491, plain, 'Caliche')


def promontory(label, near, point, height, width, mat, phase, sign=1):
    # Cross sections taper below the waterline at the lip and seaward end.
    # Eroded flutes run down the cliff faces into the inlets between spurs.
    erosion = Random(791+round(100*phase))
    distant = label.startswith('Sierra')
    columns = 192 if distant else 246
    def contour(i,j):
        u, v = i/columns if sign>0 else 1-i/columns, j/34
        x = -43+(43+point)*u
        x += (.25-.5*v)*.665*cos(.74*x+phase)
        notch = abs(sin(3.13*x+1.31*cos(.67*x)+1.7*v+phase))
        gully = sin(1.63*x+.46*sin(.7*x)+1.71*v+phase)+.4*cos(3.66*x-2.82*v)
        shoulder = .42*cos(.37*x+phase)+.07*cos(1.46*x+.65*v)+.26*sin(.44*x+2.1*phase)
        d = near+width*v+1.41*shoulder+.235*gully+.154*notch
        cap = height*ease((point-x)*.225)*(.86-.012*x+.194*cos(x*.31+phase)+.086*sin(.64*x))
        face = (.53+.4*sin(pi*v)+.068*sin(24*v-.22*x))
        detail = (.087*gully+.156*notch+erosion.uniform(-.052,.052))*(1.45-v)
        relief = cap*(face+.187*shoulder+detail*(.19 if distant else .93))
        z = -1.03+relief-2.4*(max(0,1-4.5*v)**2+max(0,4*v-3)**2)
        z -= .76*max(0, 1.3-(point-x))**2
        return xyz(sign*x,d,z)
    ob = grid_mesh(label, columns, 34, contour, mat)
    if not distant:
        for polygon in ob.data.polygons:
            polygon.use_smooth = False


promontory('Shore', 21.7, -5.6, 1.52, 5.7, 'Sandstone', .15)
promontory('Shore', 29.3, -.7, 1.29, 4.4, 'Sandstone', 2.43)
promontory('Shore', 37.3, 6.7, 1.38, 5.2, 'Sandstone', 5.1)
promontory('Shore', 22.1, -17.7, 1.62, 6.4, 'Sandstone', 6.25, -1)
promontory('Sierra • West range', 41.5, 10.4, 1.73, 4.8, 'Siliceous marl', 4.55)
promontory('Sierra • Outer range', 44.8, 15.6, 1.43, 4.1, 'Siliceous marl', 2.98)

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
gate = 8.23
gate_x, gate_d = gate*cos(angle)+7.25*sin(angle), gate*sin(angle)-7.25*cos(angle)
road = Batch(['Dusty verge','Bitumen','Paint'])
centerline = []
for i in range(161):
    t = i/160
    x = gate_x+3*(1-t)**2*t*(5.45*sin(angle))+3*(1-t)*t*t*(5.9-gate_x)+t**3*(31-gate_x)
    d = gate_d-3*(1-t)**2*t*(5.45*cos(angle))+3*(1-t)*t*t*(-17.1-gate_d)+t**3*(-24-gate_d)
    centerline.append((x,d))
for left,right,lift,mat in [(-1.33,1.33,.014,0), (-1.14,1.14,.029,1),
                           (-1.033,-.993,.039,2),(.993,1.033,.039,2)]:
    for i,(x,d) in enumerate(centerline):
        a,b = centerline[min(i+1,160)]
        c,e = centerline[max(0,i-1)]
        normal = atan2(a-c,e-b)
        pair = []
        for offset in (left,right):
            u,v = x+offset*cos(normal), d+offset*sin(normal)
            pair.append(xyz(u,v,ground(u,v)+lift))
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
    levels.extend([-.037,.037])
    for lat in (-.93, -.44, .44, .93):
        levels.extend([lat-.0037, lat+.0037])
    levels.sort()
    for j,lat in enumerate(levels):
        for i in range(n):
            vs.append(radial(2*pi*i/n, r*cos(lat), h+r*sin(lat)))
            if j:
                a,b = j*n+i,j*n+(i+1)%n
                fs.append((a-n,b-n,b,a))
                ids.append(1 if abs((lat+levels[j-1])*.5)<.037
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


group('12  •  Esparto and rock roses')
# Patchy vegetation follows drainage cuts. Compacted soil at the fence and
# alongside the road stays clear, as do the graded photovoltaic terraces.
def open_ground(x,d,r):
    a,b = x*cos(angle)+d*sin(angle),-x*sin(angle)+d*cos(angle)
    if -8.19-r<a<10.93+r and -7.57-r<b<7.89+r:
        return False
    if -20.37-r<a<-8.44+r and -1.81-r<b<10.44+r:
        return False
    if -27<d<-8 and x>-.67-r:
        if any((x-u)**2+(d-v)**2 < (1.42+r)**2 for u,v in centerline[::2]):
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
              (6.24,-48,.31,5.69,.51),(5.12,-50.7,.28,3.25,.34),
              (12.5,-32,.49,6.23,.48),(17.3,6.27,-.47,5.13,.57)]:
    ledge(*args_)
chips.flush('Shale chips')
rockrose.flush('Dry thyme')
esparto.flush('Wind • Esparto grass')
sage.flush('Silver sage')
