"""Bielefeld. The Sparrenburg on its ridge, looking down towards the Neustadt.

The camera looks north, on a bearing of about 2 degrees. The Teutoburg Forest and the evening
sun lie on the left, the Spinnerei and the way to Porta Westfalica on the right.
"""
from math import atan2, cos, degrees, exp, floor, hypot, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 14.811,334.779,9.281
angle = radians(pitch)
aim_camera(xyz(0.,-distance*cos(angle),target+distance*sin(angle)),pitch,570.)
import backdrop as bd    # reads the camera
sc['orbit_target'] = tuple(xyz(0.,0.,target))
origin, turn = (-2.763,-1.134),24.317
cs,sn = cos(radians(turn)),sin(radians(turn))
city = Frame('Sparrenberg',*origin,.0,turn)
keep_x,keep_d = -.719,2.37
castle, threshold = 5.311,4.617
front,back = -12.217,12.763


def world(x,d):
    return origin[0]+cs*x-sn*d,origin[1]+sn*x+cs*d


def local(x,d):
    u,v = x-origin[0],d-origin[1]
    return cs*u+sn*v,-sn*u+cs*v


def ashlar(name,warm,cool,mortar,course,center=None):
    """Irregular beds of local limestone. Wrap courses around the keep without stretching."""
    mat = surface(name,warm,.797,texture=(cool,(12.,9.,13.),.026))
    tree = mat.node_tree
    add,link = tree.nodes.new,tree.links.new
    position = add('ShaderNodeNewGeometry').outputs['Position']
    def axes(axis,offset):
        dot = add('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = axis
        link(position,dot.inputs[0])
        sub = add('ShaderNodeMath')
        sub.operation = 'SUBTRACT'
        link(dot.outputs[1],sub.inputs[0])
        sub.inputs[1].default_value = offset
        return sub.outputs[0]
    if center:
        x,d,r = center
        angle = add('ShaderNodeMath')
        angle.operation = 'ARCTAN2'
        link(axes(city.x,x),angle.inputs[0])
        link(axes(-city.d,-d),angle.inputs[1])
        scaled = add('ShaderNodeMath')
        scaled.operation = 'MULTIPLY'
        scaled.inputs[1].default_value = r
        link(angle.outputs[0],scaled.inputs[0])
        along = scaled.outputs[0]
    else:
        along = axes(city.x+city.d,.0)
    uv = add('ShaderNodeCombineXYZ')
    link(along,uv.inputs[0])
    link(axes(city.z,.0),uv.inputs[1])
    # Break up straight bedding joints and individual edges.
    cracks = add('ShaderNodeTexNoise')
    cracks.inputs['Scale'].default_value = 2.971
    cracks.inputs['Roughness'].default_value = .611
    cracks.inputs['Detail'].default_value = 3.4
    link(position,cracks.inputs[0])
    shift = add('ShaderNodeVectorMath')
    shift.operation = 'MULTIPLY'
    link(cracks.outputs['Color'],shift.inputs[0])
    shift.inputs[1].default_value = (.181,.113,.0)
    coords = add('ShaderNodeVectorMath')
    coords.operation = 'ADD'
    link(shift.outputs[0],coords.inputs[0])
    link(uv.outputs[0],coords.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(coords.outputs[0],bond.inputs[0])
    for attr,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),
                       ('Scale',1.),('Brick Width',2.314*course),('Row Height',course),
                       ('Mortar Size',.061*course),('Mortar Smooth',.864)):
        bond.inputs[attr].default_value = value
    bond.offset = .437
    brick = tree.nodes['Principled BSDF']
    mix = add('ShaderNodeMixRGB')
    mix.inputs[0].default_value = .817
    link(brick.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(bond.outputs[0],mix.inputs[2])
    link(mix.outputs[0],brick.inputs['Base Color'])
    relief = add('ShaderNodeBump')
    relief.invert = True
    relief.inputs['Strength'].default_value = .581
    relief.inputs['Distance'].default_value = .139*course
    link(bond.outputs['Fac'],relief.inputs['Height'])
    link(brick.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs[0],brick.inputs['Normal'])


ashlar('Muschelkalk','eedfbf','977764','69523f',.171,(keep_x,keep_d,2.241))
ashlar('Bergfried','c2ad97','685447','44382e',.199,(keep_x,keep_d,2.471))
ashlar('Kurtine','dacbb5','8e7663','67594b',.191)
ashlar('Ravelin','c6b09c','745940','514839',.217)
ashlar('Obernkirchen','f1d4a2','b29772','937659',.226)
ashlar('Kalkstein','edd6ae','b09371','6c5343',.147)
ashlar('Bruchstein','af9b90','69564e','463735',.164)
ashlar('Pforte','d8cab8','89756a','5c524d',.206)
for x in (-9.619,9.619):
    for d in (front,back):
        ashlar('Rondell %.0f %.0f'%(x,d),'dec6a7','7d6757','53493e',.191,(x,d,3.391))


for name,tone,shade in (
        ('Porcelain','fffcf3','f1e5d6'), ('White lime','f8eee6','e4d7cb'),
        ('Cold lime','eee8e2','bfbebd'), ('Limestone','fff1d3','d7bc9f'),
        ('Undercoat','d5c9c3','a69389'), ('Pale courses','decfc3','bfa99a'),
        ('Sandstone','f6d39e','d3ab7c'), ('Granite','af9683','877160'),
        ('Ash grey','aea09a','796862'), ('Mica','ab8580','775953'),
        ('Porphyry','ad7970','744d41'), ('Basalt','726567','483e41'),
        ('Arch shade','3a2726','191419'), ('Tar','292627','121015'),
        ('Tin sheet','87929b','474f5b'), ('Grey seams','677280','333c4c'),
        ('Lead','4d5667','272b37'), ('Zinc','c4bdb0','887867'),
        ('Maroon','af4f38','702d27'), ('Clay','d37743','954827'),
        ('Copper roof','56897b','27554b'), ('Sea patina','38786c','204742'),
        ('Old copper','3a5751','20383c'), ('Roof ribs','75a596','4d7d74'),
        ('Golden ochre','f7bf67','da9431'), ('Lemon','ffd982','e7ae49'),
        ('Mustard','e5a44f','bf752f'), ('Butter','fff3c2','f1d18f'),
        ('Ochre wash','f4d29e','d7b277'), ('Pale blue','c1d6dc','7995a3'),
        ('Rose','efac86','cc7459'), ('Seafoam','bbcdbe','89a293'), ('Celadon','a2bfa4','638771'),
        ('Empire cream','ffe6bf','f6d295'), ('Cream paint','fff3dd','e5ceb8'),
        ('Cafe brick','c37855','9a513c'), ('Shutter','534747','2a292e'),
        ('Cobble I','bab4ae','897e77'), ('Cobble II','b7aca6','7f7071'),
        ('Cobble III','c3b8b1','948883'), ('Pavement','c9bfb4','a69a8c'),
        ('Oak','9e653a','5b311e'), ('Mast','c18143','794424'),
        ('Walnut','723a23','321913'), ('Teak','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

for name,tone,shade in (
        ('Carved stone','ffebc4','e0bf90'), ('Buff','edc99d','c79670'),
        ('Cornice','fcd7a7','cb996f'), ('Old stone','8b6d56','4a3d35'),
        ('Moulding','ffe5b9','d5a979'), ('Carving','f4cb94','ba915c'),
        ('Shadow','8e755a','5b4638'), ('Hollow','694e3d','302827'),
        ('Pitch','372b2b','20181c'), ('Rafter','6a3931','401b1b'),
        ('Russet tile','cf5738','96331c'), ('Dark tile','af503b','652126'),
        ('Baroque rose','edb6a3','cf7867'), ('Jade','93bfb4','5e997e'),
        ('Plane tree','685042','3a2f27'), ('Trunk','42312d','281e19')):
    surface(name,tone,.716,texture=(shade,(13.,12.,19.),.017))
surface('Green copper','387769',.423,.317,('19463f',(6.,8.,12.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Brass','f2bd55',.321,.618)
surface('Smoke glass','273746',.269,.467)
surface('Canvas','ffdda3',.619)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Bark','795338',.492,texture=('613e21',(11.,32.,7.),.013))
surface('Varnish','924925',.324,texture=('432012',(8.,19.,7.),.009))
surface('Cord','655342',.461)
surface('Orange','ff6819',.547,glow=.124)
surface('Tangerine','ed4911',.579,glow=.087)
surface('Canary','ffb21c',.428)
surface('Scarlet','c83123',.534)
surface('Emerald','1a7656',.561)
surface('Teal','166d84',.47)
surface('Wool','9e5945',.624)
surface('Skin','e8a670',.57)
surface('Lilac','ae60bb',.529)
surface('Berries','e63247',.537,glow=.129)
surface('Carnation','f07286',.572)
surface('Moss','778537',.671,texture=('2f4525',(13.,11.,9.),.019))
for family,tones in (
        ('Plane',('1a361b','304f1e','4f691f','65802b','849338','a0b238','cacf4b')),
        ('Poplar',('263d29','3f5428','647631','80902a','98a337','b4c647','d2de74'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        crown = foliage(name,tone,(tones[max(0,i-2)],(4.91,5.37,4.84),.183))
        crown.node_tree.nodes['Bump'].inputs['Strength'].default_value = .571
        leaves.append(name)
    haze(leaves,11.,46.,.133)

panes = []
for i, (base, shade, tint, gain) in enumerate((
        ('405463', '182331', '986549', .026), ('584b46', '241f27', 'c78747', .072),
        ('394d58', '222635', 'ffc065', .547), ('35444a', '17171e', 'ffbe73', 1.69),
        ('514139', '251d23', 'ef8b35', 1.226), ('605957', '262331', 'ffd291', 2.27),
        ('584c48', '2d2120', 'ffb36c', .213))):
    panes.append('Apartment %d' % i)
    mat = surface(panes[-1], base, .247, .218, (shade, (13., 14., 2.), .001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn': .631, 'day': .021, 'evening': .812, 'dusk': .913, 'night': 1.01}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)



surface('Brunswick','27483f',.381,.259)
surface('Bronze','96714c',.333,.613,('624124',(11.,5.,8.),.013))
surface('Blue slate','526173',.516,.2,('282c3e',(11.,8.,11.),.016))
surface('Old slate','697278',.634,texture=('3a404a',(14.,7.,11.),.039))
surface('Park grass','869944',.857,texture=('466126',(6.31,6.61,9.13),.031))
surface('Deep grass','6f8d39',.817,texture=('2d4f20',(3.13,3.79,4.31),.063))
surface('Stone path','d5b697',.813,texture=('a2876a',(17.,18.,11.),.019))
surface('Westphalian red','eb1825',.559,glow=.197)
surface('Flax','fff9ee',.661,glow=.119)
surface('Sconce','ffc25c',.397,glow=5.269)
surface('Torch','ffa838',.279,glow=3.31)
surface('Iron','3c3f43',.341,.497)
surface('Parchment','ffebb2',.419,.123,glow=.136)
haze(panes+['Old slate','Blue slate','Pale blue','Seafoam','Cafe brick','Kalkstein',
            'Clay','Russet tile','Rafter','Obernkirchen','Maroon','Rose'],17.,54.,.271)


def pane(rng, warm=False):
    choices = (1, 2, 2, 3, 3, 4, 5, 6) if warm else (0, 0, 0, 1, 1, 1, 2, 3, 4, 5, 6, 6)
    return panes[rng.choice(choices)]


def radial(r, a, z=0.):
    return r*sin(a), -r*cos(a), z


def spoke(f, r, a, z=0.):
    return f.child(*radial(r, a, z), turn=a*180./pi)


def profile(f, levels, mat, n=16, phase=0., closed=False):
    """A section of circular or polygonal masonry specified as (height, radius)."""
    vs = [radial(r, phase+i*2*pi/n, z) for z, r in levels for i in range(n)]
    fs = []
    for i in range(n):
        for j in range(len(levels)-1):
            k, t = j*n+i, j*n+(i+1)%n
            fs.append((k, t, t+n, k+n))
    if closed:
        fs += [tuple(reversed(range(n))), tuple(range(len(vs)-n, len(vs)))]
    f.shape(vs, fs, mat)


def panel(f, x, d, z, w, h, mat):
    f.face([(x+dx*w*.5, d, z+dz*h*.5) for dx, dz in ((-1,-1), (1,-1), (1,1), (-1,1))], mat)


def hip(f, width, depth, rise, mat, inset=None):
    a, b = width*.5, depth*.5
    u = a-min(a*.856, b*.76) if inset is None else a-inset
    f.shape([(-a,-b,0.), (a,-b,0.), (a,b,0.), (-a,b,0.), (-u,0.,rise), (u,0.,rise)],
            [(0,1,5,4), (1,2,5), (2,3,4,5), (3,0,4)], mat)


def arch(f, w, h, rise, frame, mat, glass=None, *, n=8, pointed=False, deep=False):
    """An arch with a cut stone reveal, springing at h. The sill is at zero."""
    contour = [(-w*.5,0.)]
    for i in range(n+1):
        t = 2.*i/n-1.
        z = (1.-abs(t)**1.31)**.793 if pointed else sqrt(max(0.,1.-t*t))
        contour.append((w*.5*t, h+rise*z))
    contour.append((w*.5,0.))
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(contour)], glass)
    if frame:
        vs, faces = [], []
        section = ((.0,.0), (.0,.91), (.34,1.39), (1.,.73), (1.,.0)) if deep else (
            (0.,.0), (.0,.946), (1.,.618))
        for i,(x,z) in enumerate(contour):
            a, b = contour[max(0,i-1)], contour[min(len(contour)-1,i+1)]
            u, v = b[0]-a[0], b[1]-a[1]
            s = frame/max(.00001,sqrt(u*u+v*v))
            vs.extend((x-v*s*edge, -.004-frame*depth, z+u*s*edge) for edge,depth in section)
            if i:
                for j in range(len(section)-1):
                    k = (i-1)*len(section)+j
                    faces.append((k,k+1,k+1+len(section),k+len(section)))
        f.shape(vs, faces, mat)


def paver(f,x,d,z,width,depth,mat):
    f.face([(x+width*i*.5,d+depth*j*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def body(f,outline,z0,z1,mat):
    n = len(outline)
    pts = [(x,d,z) for z in (z0,z1) for x,d in outline]
    fs = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    f.shape(pts,fs,mat)


def rafter(name,a,b,height,width,tone):
    """Square section in the vertical plane joining a to b."""
    x,y = b[0]-a[0], b[1]-a[1]
    p = Frame(name,a[0],a[1],a[2],degrees(atan2(y,x)))
    p.beam((.0,.0,.0),(hypot(x,y),.0,b[2]-a[2]),height,width,tone)


def sweep(f,section,start,end,tone,steps):
    """Solid arc segment, specified from the outside bottom upwards."""
    m = len(section)
    points = [radial(r,start+(end-start)*i/steps,z)
              for i in range(steps+1) for z,r in section]
    faces = []
    for i in range(steps):
        for j in range(m):
            a,b = i*m+j,i*m+(j+1)%m
            faces.append((a,a+m,b+m,b))
    if end-start<2.*pi-.0001:
        faces.extend((tuple(range(m)),tuple(reversed(range(m*steps,m*(steps+1))))))
    f.shape(points,faces,tone)


def course(f,r,inside,z,top,tone,start=.0,end=2.*pi,n=48):
    sweep(f,[(z,r),(top,r),(top,inside),(z,inside)],start,end,tone,n)


def voussoirs(f,w,h,rise,band,stones,*,depth=.127,n=13):
    """Individual wedge-shaped stones, a projecting keystone, two coursed reveals."""
    def arc(t,v):
        a = t*pi
        extra = v*band
        return (.5*w+extra)*cos(a),h+(rise+extra)*sin(a)
    for i in range(n):
        a,b = (i+.021)/n,(i+.979)/n
        key = int(i==n//2)
        v = 1.+.29*key
        outline = [arc(a,.0),arc(a,v),arc(b,v),arc(b,.0)]
        f.prism(outline,-depth-.071*key,depth+.141,stones[i%len(stones)])
    rows = max(1,round(h/(1.431*band)))
    step = h/rows
    for s in (-1,1):
        for i in range(rows):
            f.box(s*(.5*w+.49*band),-.21*depth,(i+.5)*step,.971*band,depth*1.469,
                  step*.968,stones[(i+(s>0))%len(stones)])


def banner(f):
    """Three red chevrons on silver, arms of the Counts of Ravensberg."""
    f.tube((.0,.0,-1.491),(.0,.0,3.281),.064,'Iron',.037,n=9)
    f.tube((.0,.0,.117),(.0,.0,3.117),.049,'Tin',n=7)
    f.lump(.0,.0,3.317,.079,.081,.113,'Gilt',n=7)
    f.tube((-.103,.0,-.41),(-.093,.0,3.184),.011,'Cord',n=4)
    def cloth(t,u):
        depth = t*(.289*sin(7.773*t+1.17*u)+.169*sin(14.37*t+1.664*u))
        slack = -.047*sin(pi*t)+.071*t*sin(7.71*t+u)
        return .057+2.347*t,depth,3.117+slack-1.734*u
    def bands(t):
        v = abs(t-.5)*.419
        return (.0,.016+v,.167+v,.331+v,.474+v,.63+v,.784+v,1.)
    for i in range(34):
        x,y = i/34.,(i+1)/34.
        a,b = bands(x),bands(y)
        for j in range(7):
            f.face([cloth(x,a[j+1]),cloth(y,b[j+1]),cloth(y,b[j]),cloth(x,a[j])],
                   'Westphalian red' if j%2 else 'Flax')


def merlons(f,r,base,h,count,wall,cap,depth=.389):
    step = 2.*pi/count
    for i in range(count):
        a,b = step*(i-.291),step*(i+.291)
        course(f,r,r-depth,base,base+h,wall,a,b,4)
        course(f,r+.036,r-depth-.041,base+h-.037,base+h+.083,cap,
               a-.013,b+.013,4)


def tower():
    """Battered thirteenth-century base and the later crenellated upper works."""
    f = city.child(keep_x,keep_d,castle-.461,name='Bergfried')
    profile(f,[(-1.437,2.793),(.311,2.627),(1.143,2.51),(3.234,2.48)],
            'Bergfried',56,closed=True)
    profile(f,[(3.21,2.477),(3.287,2.536),(3.461,2.491),(3.651,2.249)],
            'Pale courses',56,closed=True)
    archstone = ('Obernkirchen','Pale courses','Limestone','Kalkstein')
    gate = spoke(f,2.584,-.277,.637)
    arch(gate,.971,1.176,.457,.081,'Hollow','Pitch',deep=True)
    voussoirs(gate,.96,1.181,.461,.197,archstone,depth=.203)
    for j in range(7):
        x = -.381+.127*j
        h = 1.177+.444*sqrt(1.-(x/.476)**2)
        gate.box(x,-.066,.5*h,.114,.066,h,'Oak' if j%3 else 'Walnut')
    for h in (.214,.971):
        gate.box(.0,-.114,h,.874,.041,.087,'Iron')
    for h in (.317,.991):
        q = gate.child(.759,-.281,h)
        q.lump(.0,.0,.0,.053,.061,.103,'Bronze',n=5)
    gate.box(.0,-.233,-.097,1.491,.619,.211,'Pale courses')
    # The slit windows run through the near shell to a recessed inner wall.
    rng = Random(1256)
    r = 2.247
    profile(f,[(3.529,1.911),(11.881,1.911)],'Hollow',48,closed=True)
    z = 3.571
    for row,level in enumerate((4.117,6.537,8.957)):
        top = level+1.171
        course(f,r,1.899,z,level,'Muschelkalk')
        start,step = -1.026+row*.017,2.*pi/5.
        for i in range(5):
            a = start+i*step
            half = .09
            course(f,r,1.894,level,top,'Muschelkalk',a+half,a+step-half,10)
            p = spoke(f,r,a,level)
            q = p.child(d=.251)
            q.box(.0,.013,.533,.394,.131,1.224,'Arch shade')
            arch(q.child(d=-.079,z=.039),.26,.874,.149,.037,'Bronze',pane(rng,True),n=7)
            q.box(.0,-.134,.471,.029,.044,.94,'Iron')
            q.box(.0,-.134,.793,.299,.043,.027,'Iron')
            voussoirs(p,.407,.954,.207,.103,('Kalkstein','Sandstone','Obernkirchen'),
                      depth=.061,n=7)
            p.box(.0,-.019,-.053,.786,.263,.119,'Carved stone')
        z = top
    course(f,r,1.881,z,11.313,'Muschelkalk')
    # Projecting ring of corbels and little round-headed blind arches.
    for j in range(24):
        a = j*2.*pi/24.
        p = spoke(f,2.278,a,10.731)
        p.box(.0,.0,.0,.207,.397,.201,'Pale courses')
        p.box(.0,-.093,.173,.243,.539,.211,'Kalkstein')
        p.box(.0,-.139,.421,.261,.647,.346,'Obernkirchen')
        q = spoke(f,2.547,a+pi/24.,11.027)
        arch(q,.431,.041,.214,.133,'Limestone',n=7)
    profile(f,[(11.243,2.537),(11.416,2.537),(11.516,2.624),(11.661,2.624)],
            'Pale courses',72,closed=True)
    course(f,2.586,2.149,11.564,12.107,'Muschelkalk',n=72)
    course(f,2.621,2.129,12.071,12.177,'Kalkstein',n=72)
    merlons(f,2.583,12.117,.706,18,'Muschelkalk','Limestone',.463)
    for i in range(7):
        k = 2.*pi*i/7.
        q = spoke(f,1.813,k,11.617)
        q.box(.0,.0,.297,.116,.193,.731,'Iron')
    f.tube((.0,.0,11.637),(.0,.0,12.314),.249,'Zinc',.207,n=9)
    banner(f.child(z=12.889,turn=-34.481))
    for j in (-1,1):
        q = spoke(f,2.561,-.391+j*.913)
        q.light('Turm',(.0,-2.613,1.613),117.731,1.661,'ffc989',(.0,.0,6.14))
        q.light('Kranz',(.0,-1.916,10.139),26.147,.816,'ffc77a',(.0,.0,11.797))
    f.light('Mauerlicht',(-4.119,-4.611,7.193),83.739,2.417,'ffc686',(.0,.0,7.713))


def portal(f,w,h,rise,b,top,stone,n=23):
    """Masonry above a real open passage of depth b."""
    arcs = []
    for i in range(n+1):
        a = i*pi/n
        x,z = .5*w*cos(a),h+rise*sin(a)
        arcs.extend(((x,.0,z),(x,b,z),(x,.0,top),(x,b,top)))
    faces = []
    for i in range(n):
        k = 4*i
        faces.extend(tuple(k+t for t in face) for face in (
            (4,0,2,6),(0,4,5,1),(1,5,7,3),(2,3,7,6)))
    f.shape(arcs,faces,stone)


def rampart(f):
    """The court rises behind the gateway. A second entrance looks onto the well."""
    f.box(.0,(front+back)*.5,1.279,19.231,back-front,6.676,'Kurtine')
    f.box(.0,1.607,4.887,15.79,18.79,.849,'Kurtine')
    for s in (-1,1):
        q = f.child(9.619*s,(front+back)*.5,turn=90.*s)
        q.box(.0,.0,1.191,back-front-6.237,.819,7.93,'Kurtine')
        q.box(.0,.0,5.451,back-front-6.237,.673,.677,'Ravelin')
        q.box(.0,.0,5.791,back-front-6.237,.751,.139,'Pale courses')
        p = f.child(s*3.973,front-.04)
        p.box(.0,.0,1.341,5.333,.714,8.173,'Kurtine')
        p.box(.0,.0,5.489,5.333,.789,.151,'Pale courses')
    f.box(.0,back,.7,12.811,1.019,8.986,'Kurtine')
    f.box(.0,back,5.49,12.817,.746,.673,'Kurtine')
    f.box(.0,back,5.823,12.824,.789,.109,'Pale courses')
    f.box(.0,(front+back)*.5,threshold+.004,18.861,back-front-.271,.041,'Stone path')
    f.box(.0,1.607,castle+.014,15.813,18.79,.049,'Stone path')


def entry(f):
    w,b = 2.611,1.45
    portal(f,w,1.657,1.101,b,3.711,'Pforte')
    for s in (-1,1):
        q = f.child(s*(w*.5+.931))
        q.box(.0,b*.5,1.341,1.867,b,4.64,'Pforte')
        q.box(.817*s,b*.5,1.507,.321,1.551,3.967,'Kurtine')
        q.box(.793*s,b*.5,3.427,.493,1.626,.207,'Limestone')
    f.box(.0,b*.5,3.664,6.417,b+.106,.126,'Pale courses')
    f.box(.0,b*.5,3.783,6.527,b+.143,.117,'Carved stone')
    voussoirs(f,w,1.657,1.101,.297,
              ('Pale courses','Carved stone','Obernkirchen','Limestone'),depth=.111,n=15)
    arch(f.child(d=-.046),w+.611,1.657,1.43,.076,'Pale courses',n=17)
    for s in (-1,1):
        q = f.child(2.193*s,-.127,1.817)
        q.box(.0,.0,.0,.343,.243,.491,'Brunswick')
        q.box(.0,-.153,.0,.249,.181,.361,'Sconce')
        q.tube((.0,-.104,.207),(.0,-.104,.369),.297,'Iron',.049,n=4)
        q.light('Tor',(.0,-.317,.0),6.861,.231,'ffb94d')
    f.light('Pforte',(.0,.711,1.939),11.241,.361,'ffbc5c')
    f.light('Mauerkrone',(-1.947,-3.214,1.336),28.961,1.719,'ffcc91',(.0,.0,3.196))


def rondel(x,d):
    f = city.child(x,d,name='Rondell')
    tone = 'Rondell %.0f %.0f'%(x,d)
    profile(f,[(-3.431,3.961),(.0,3.66),(4.779,3.396)],tone,60,closed=True)
    profile(f,[(4.749,3.411),(4.831,3.414),(4.917,3.347)],'Pale courses',60,closed=True)
    f.face([radial(3.317,j*pi/24.,4.946) for j in range(48)],'Stone path')
    a = .0 if d==front else pi
    a += .717 if x*d<.0 else -.717
    lo,hi = a-.871*pi,a+.871*pi
    course(f,3.374,2.851,4.897,5.697,tone,lo,hi,n=50)
    course(f,3.413,2.814,5.671,5.803,'Pale courses',lo,hi,n=50)
    for i in range(11):
        q = spoke(f,3.113,lo+.126+(hi-lo-.252)*i/10.)
        q.box(.0,.0,5.829,.639,.477,.157,tone)
    for i in range(6):
        p = spoke(f,3.539,a+.69*(i-2.5),1.637)
        p.box(.0,.0,.0,.914,.219,.587,'Kalkstein')
        p.box(.0,-.137,.0,.631,.153,.319,'Arch shade')
        panel(p,.0,-.229,.0,.471,.161,'Tar')


def stronghold():
    rampart(city.child(name='Ringwall'))
    entry(city.child(.0,front-.613,threshold,name='Burgtor'))
    for x in (-9.619,9.619):
        for d in (front,back):
            rondel(x,d)


def wall_lantern(f):
    f.box(.0,.0,.53,.187,.191,1.071,'Brunswick')
    f.box(.0,.0,1.117,.229,.223,.086,'Bronze')
    f.box(.0,.0,1.294,.196,.197,.321,'Sconce')
    for i in range(4):
        p = spoke(f,.114,.5*pi*i+.25*pi)
        p.box(.0,.0,1.287,.023,.024,.346,'Iron')
    f.tube((.0,.0,1.447),(.0,.0,1.607),.239,'Brunswick',.043,n=4)
    f.lump(.0,.0,1.619,.044,.046,.061,'Gold leaf',n=6,bands=2)
    f.light('Laterne',(.0,.0,1.293),4.197,.297,'ffbe75')


def bridge():
    """Stone causeway over the dry ditch. The three openings continue through the bridge."""
    w,b,step = 3.497,2.719,4.417
    q = front-.497
    f = city.child(.0,q,name='Halsgraben • Bogenbrücke')
    for i in range(3):
        d = -(i+.5)*step
        p = f.child(-.5*b,d,.0,-90.)
        portal(p,w,1.919,1.749,b,threshold-.141,'Ravelin')
        voussoirs(p,w,1.917,1.749,.291,
                  ('Pale courses','Limestone','Sandstone','Obernkirchen'),depth=.149,n=17)
        arch(p.child(d=-.081),w+.614,1.917,2.059,.083,'Pale courses',n=17)
        p = f.child(.5*b,d,.0,90.)
        arch(p,w,1.917,1.749,.311,'Obernkirchen',n=17)
        if i<2:
            p.light('Unterführung',(.13,-.169,.631),11.831,.521,'ffb54c',(.0,1.563,2.361))
    for i in range(4):
        p = f.child(d=-i*step)
        p.box(.0,.0,1.061,b,step-w,6.829,'Kurtine')
        p.box(.0,.0,-.461,b+.413,step-w+.31,3.21,'Bruchstein')
        for s in (-1,1):
            p.box(s*(.5*b+.041),.0,1.196,.317,.937,.237,'Kalkstein')
            p.box(s*(.5*b-.099),.0,threshold+.237,.434,.434,.849,'Kalkstein')
            p.box(s*(.5*b-.099),.0,threshold+.699,.493,.497,.091,'Limestone')
            if i>0:
                wall_lantern(p.child(s*(.5*b-.099),.0,threshold+.711))
    p = f.child(.0,-step*1.51,threshold)
    p.box(.0,.0,-.079,b+.177,step*3.063,.169,'Pale courses')
    p.box(.0,.0,.011,b-.36,step*3.057,.059,'Stone path')
    # Ease the last paving stones down to the sloping trail. Keep the
    # threshold above the bedding slab all the way to its outer edge.
    end = q-step*(1.51+3.057*.5)
    landing = city.child(name='Halsgraben • Bogenbrücke')
    def stone(row,x):
        t = row/5.
        d = end-.87*t
        x *= 1.057+.262*t
        return x,d,(1.-t)*(threshold+.042)+t*(hill(x,d)+.068)
    for j in range(5):
        for u,v,mat in ((-1.,-.894,'Pale courses'),(-.894,.894,'Stone path'),
                        (.894,1.,'Pale courses')):
            landing.face([stone(j,u),stone(j+1,u),stone(j+1,v),stone(j,v)],mat)
    for s in (-1,1):
        p.box(s*(.5*b-.116),.0,.249,.291,step*3.013,.516,'Kurtine')
        p.box(s*(.5*b-.116),.0,.513,.373,step*3.061,.121,'Pale courses')
        for i in range(63):
            p.box(s*(.5*b-.303),(i-31)*.211,.034,.089,.201,.061,'Ash grey')
    # Wide, slightly rising stair from the outer gate to the court.
    for i in range(6):
        p = city.child(.0,-9.921+.421*i,threshold,name='Burghof')
        p.box(.0,.0,.057+i*.116,3.997,.449,.137,'Limestone' if i%2 else 'Pale courses')
        for s in (-1,1):
            p.box(s*2.133,.0,.18+i*.061,.357,.431,.41+i*.121,'Pforte')
    for s in (-1,1):
        p = city.child(3.745*s,-8.814,threshold,name='Burghof')
        p.box(.0,.0,.351,3.17,1.317,.741,'Obernkirchen')
        p.box(.0,.0,.741,3.281,1.417,.121,'Pale courses')
        p.box(.0,.0,.953,2.931,1.146,.391,'Moss')


def sash(p,w,h,glass,lintel=True):
    p.box(.0,-.041,.0,w+.143,.136,h+.117,'Pale courses')
    panel(p,.0,-.126,.0,w,h,glass)
    panel(p,.0,-.167,.0,.043,h,'Cream paint')
    for j in range(3):
        panel(p,.0,-.171,(j-1)*h*.24,w,.036,'Cream paint')
    p.box(.0,-.141,-h*.5-.046,w+.276,.246,.099,'Kalkstein')
    if lintel:
        p.box(.0,-.087,h*.5+.061,w+.191,.181,.134,'Carved stone')


def clay_roof(f,w,b,h,roof):
    """A broad hipped tile roof with raised hips and a short ridge along the house."""
    u,v = w*.5+.167,b*.5+.171
    p = f.child(turn=90.)
    hip(p,2.*v,2.*u,h,roof,u*.943)
    r = v-u*.943
    f.tube((.0,-r,.0+h),(.0,r,.0+h),.071,'Dark tile',n=7)
    for s in (-1,1):
        for k in (-1,1):
            f.tube((u*s,v*k,.0),(.0,r*k,h),.063,'Russet tile',n=6)
    for j in range(round(h/.154)):
        t = j*.154/h
        x,d = u*(1.-t),v*(1.-t)+t*r
        for s in (-1,1):
            f.tube((-x,s*d,t*h),(x,s*d,t*h),.017,'Dark tile',n=4)
            f.tube((s*x,-d,t*h),(s*x,d,t*h),.014,'Dark tile',n=4)
    f.box(.0,.0,-.041,2.*u,2.*v,.106,'Rafter')


def hall(f,w,b,h,rng,principal):
    f.box(.0,.0,h*.5,w,b,h,'Empire cream' if principal else 'White lime')
    f.box(.0,.0,.231,w+.081,b+.094,.487,'Kalkstein')
    for z,v,a,m in ((.501,.113,.111,'Pale courses'),(h-.207,.137,.084,'Pale courses'),
                    (h-.079,.181,.146,'Limestone')):
        f.box(.0,.0,z,w+v,b+v,a,m)
    floors = 2 if principal else 1
    for face in range(4):
        wid,depth = (b,w) if face%2 else (w,b)
        q = f.child(turn=90.*face).child(d=-depth*.5)
        count = 5 if face%2 else 3
        for j in range(count):
            x = (wid-.187)*((j+.5)/count-.5)
            for k in range(floors):
                z = 1.221+.041*(not principal)+1.633*k
                p = q.child(x)
                if face==0 and j==count//2 and k==0:
                    p.box(.0,-.046,.833,.931,.161,1.661,'Obernkirchen')
                    panel(p,.0,-.149,.827,.731,1.653,'Varnish')
                    panel(p,.0,-.163,1.171,.619,.676,pane(rng,True))
                    p.box(.21,-.197,.781,.044,.074,.191,'Brass')
                    for i in (-1,1):
                        p.box(.113*i,-.183,1.171,.023,.034,.666,'Bronze')
                    p.box(.0,-.241,.043,1.183,.541,.109,'Limestone')
                    p.light('Gasthaus',(.0,-1.217,1.417),7.113,.414,'ffcf8c',(.0,.0,.537))
                else:
                    sash(p.child(z=z),.519,.897 if principal else 1.014,pane(rng,k==0))
        for s in (-1,1):
            for i in range(int(h/.347)):
                q.box(s*(wid*.5-.124),.0,(i+.5)*.347,.329 if i%2 else .219,
                      .121,.336,'Limestone')
    clay_roof(f.child(z=h),w,b,1.74 if principal else 1.491,'Russet tile' if principal else 'Dark tile')
    for s in (-1,1):
        if principal:
            q = f.child(.617*s,b*.271*s,h+1.081)
            q.box(.0,.0,.601,.489,.536,1.617,'Kalkstein')
            q.box(.0,.0,1.421,.594,.641,.197,'Dark tile')
            q.box(.0,.0,1.53,.369,.474,.051,'Pitch')
        p = f.child(turn=-90*s).child(d=-w*.281,z=h+.387)
        for a in (-1,1):
            q = p.child(a*b*.219)
            q.box(.0,.214,.294,.711,1.319,.669,'Sandstone')
            q.box(.0,.217,.661,.811,1.536,.114,'Old slate')
            sash(q.child(d=-.463,z=.314),.431,.426,pane(rng),False)
    if principal:
        q = f.child(d=-b*.5,z=h-.117)
        q.box(.0,.094,.363,1.696,.961,.947,'Sandstone')
        q.prism([(-.966,.731),(.966,.731),(.0,1.691)],-.361,1.649,'Obernkirchen')
        for s in (-1,1):
            q.beam((s*1.047,-.469,.707),(.0,-.469,1.736),.121,.217,'Dark tile')
            sash(q.child(.357*s,-.359,.501),.353,.664,pane(rng))
        q.tube((.0,-.34,1.207),(.0,-.39,1.207),.16,'Lapis',n=12)


def well(f):
    """A bucket and crank over the circular draw well, under a covered frame."""
    course(f,1.031,.611,.0,.179,'Pale courses',n=20)
    profile(f,[(.0,.613),(.167,.613)],'Tar',24,closed=True)
    for j in range(4):
        for i in range(13):
            a = (i+j*.51)*2.*pi/13.
            course(f,.813,.592,.181+.161*j,.337+.161*j,'Kalkstein' if (i+j)%2 else 'Pforte',
                   a,a+.467,2)
    course(f,.911,.591,.803,.93,'Limestone',n=20)
    for s in (-1,1):
        p = f.child(.729*s)
        p.box(.0,.0,1.613,.131,.169,1.583,'Rafter')
        p.box(.0,.0,.994,.221,.243,.314,'Bronze')
        for i in (-1,1):
            p.beam((.0,.0,1.914),(.447*i,.0,2.316),.091,.139,'Oak')
    f.tube((-.979,.0,1.436),(.981,.0,1.436),.119,'Oak',n=9)
    f.tube((.0,.0,.269),(.0,.0,1.427),.021,'Cord',n=5)
    f.line([(.947,.0,1.436),(.986,.0,1.174),(1.213,.0,1.174)],.049,'Bronze')
    f.tube((.0,.0,.379),(.0,.0,.687),.149,'Teak',.194,n=7)
    f.box(.0,.0,2.33,2.619,1.463,.113,'Walnut')
    hip(f.child(z=2.386),2.747,1.627,.71,'Dark tile')
    f.tube((-.914,.0,3.101),(.916,.0,3.101),.073,'Clay',n=7)


def court():
    rng = Random(1248)
    hall(city.child(-5.611,-3.367,castle,name='Burghof • Gasthaus'),4.073,7.289,3.631,rng,True)
    hall(city.child(5.84,.731,castle,name='Burghof • Wirtschaftsgebäude'),3.263,5.913,2.534,rng,False)
    well(city.child(2.371,-3.931,castle,name='Burghof • Brunnen'))
    # The modern visitor centre stands just clear of the original wall.
    f = city.child(5.806,-5.471,castle,name='Besucherzentrum')
    f.box(.0,.0,1.113,3.841,4.671,2.211,'Buff')
    f.box(.0,.0,2.341,3.856,4.681,.254,'Cornice')
    f.box(.0,.0,2.483,3.617,4.441,.047,'Ash grey')
    for i in (0,2,3):
        q = f.child(turn=90.*i).child(d=(-2.344 if i!=3 else -1.927))
        w = 2.441 if i==3 else 1.917
        x = .781 if i!=2 else -.736
        q.box(x,.0,.863,w+.18,.079,1.723,'Hollow')
        panel(q,x,-.059,.863,w,1.661,pane(rng,True))
        for j in (-1,0,1):
            q.box(x+j*.61,-.071,.849,.034,.097,1.717,'Bronze')
    f.light('Infopunkt',(.0,-2.881,1.917),7.483,.671,'ffcb7b')


def ease(t):
    u = max(.0,min(1.,t))
    return u*u*(3.-2.*u)


def trail(v):
    """Follow the wooded crest south from the bridge."""
    s = max(.0,-25.811-v)
    return (-7.57*(1.-exp(-(.091*s)**2))-.444*s*(1.-exp(-s/6.))+
            3.791*sin(.129*s)*ease(s/9.3))


def hill(u,v):
    """Cut across the ridge to isolate the gateway and the three-arched causeway."""
    radius = hypot(u/17.4,v/21.6)
    waves = (.591*sin(u*.233+v*.164)+.431*cos(v*.377-u*.184)+
             .214*sin(v*.726+u*.617)+.137*cos(.97*u-.747*v))
    z = -5.931+8.617*exp(-(.831*radius)**3)+waves*.73
    z = max(-1.014+.269*waves-1.771*max(.0,radius-1.193)**2,z)
    pit = (1.-ease((abs(u)-8.67)*.133))*(1.-ease((abs(v+18.779)-2.991)*.163))
    z = (1.-pit)*z+pit*(-1.491+.169*waves)
    if v<-21.331:
        t = ease((-v-21.331)/4.273)
        s = max(.0,-25.813-v)
        center = trail(v)
        dist = abs(u-center)
        grade = threshold-.063-.0243*s-.194*sin(s*.181)
        margin = max(.0,dist-2.073)
        wood = -6.197+waves+.67*cos(.246*u+.141*v)
        lane = grade-.0071*min(dist,4.)**2
        blend = exp(-((.061+.211*exp(-(.091*s)**2))*margin)**2)
        approach = wood*(1.-blend)+lane*blend
        approach += ease((dist-2.776)*.127)*waves
        z = (1.-t)*z+t*approach
    return z


def height(x,d):
    return hill(*local(x,d))


def ground():
    def vertex(i,j):
        x,d = (i-113)*.617,-122.771+j*.751
        return xyz(x,d,height(x,d))
    grid_mesh('Road bed',226,222,vertex,'Deep grass')


def path():
    """Cobble strip, double borders and grass verge all share the hillside gradient."""
    f = city.child(name='Marble tiles • Promenade')
    for i in range(327):
        def edge(row,a):
            v = -25.837-.293*row
            offset = 1.+.174*sin(row*.073)+.099*sin(row*.179)
            x = trail(v)+offset*a
            return x,v,hill(x,v)+.047
        for a,b,m in ((-1.781,-1.511,'Moss'),(-1.511,-1.363,'Pale courses'),
                      (-1.363,-1.059,'Cobble I'),(-1.059,1.059,'Stone path'),
                      (1.059,1.363,'Cobble I'),(1.363,1.511,'Pale courses'),(1.511,1.781,'Moss')):
            f.face([edge(i,a),edge(i+1,a),edge(i+1,b),edge(i,b)],m)


def citadel():
    """Scherpentiner, the acute western works, and the line of the old shield wall."""
    f = city.child(name='Scherpentiner')
    edge = [(-17.797,16.494),(-12.17,4.571),(-9.369,3.437),(-9.311,14.791)]
    body(f,edge,-2.967,4.741,'Ravelin')
    body(f,edge,4.717,4.831,'Park grass')
    for i in (0,1,3):
        x,d = edge[i]
        a,y = edge[(i+1)%4]
        q = f.child((x+a)*.5,(d+y)*.5,4.827,degrees(atan2(y-d,a-x)))
        w = hypot(a-x,y-d)
        q.box(.0,.229,.211,w+.141,.614,.497,'Kurtine')
        q.box(.0,.217,.493+i*.006,w+.184,.681,.161,'Pale courses')
        for j in range(round(w/2.761)):
            t = (j+.5)/round(w/2.761)-.5
            arch(q.child(t*w,-.113,-2.371),.389,.384,.191,.134,'Pforte','Arch shade')
    f = city.child(.0,keep_d,castle,name='Schildmauer')
    for s,w,c in ((-1,4.833,5.307),(1,6.134,4.864)):
        q = f.child(s*c)
        q.box(.0,.0,.511,w,.763,1.017,'Kurtine')
        for i in range(3):
            p = q.child((i-1)*w/3.)
            h = (1.937,1.841,2.469)[i]
            p.box(.0,.0,.5*h,w/3.,.9,h,'Pforte')
            p.box(.0,.0,h,w/3.+.041,.986,.161,'Pale courses')
            if i!=1:
                arch(p.child(.0,-.464,.711),.34,.418,.179,.097,'Obernkirchen','Hollow')
    f.box(.0,4.391,.014,15.171,7.793,.087,'Park grass')
    for x,d,w,b in ((-4.367,3.714,3.19,3.341),(2.191,5.479,7.531,3.157)):
        q = f.child(x,d)
        q.box(.0,.0,.086,w,b,.146,'Cobble I')
        for i in (-1,1):
            q.box(.0,b*.5*i,.211,w+.349,.377,.431,'Bruchstein')
            q.box(w*.5*i,.0,.209,.41,b,.394,'Bruchstein')
    for s in (-1,1):
        for d in (-7.136,-1.131,5.169):
            q = city.child(10.03*s,d,.0,turn=90.*s,name='Ringwall')
            q.light('Walllicht',(.0,-1.331,.731),23.771,.741,'ffba61',(.0,.0,4.417))
            arch(q.child(z=1.63),.513,.531,.157,.159,'Kalkstein','Arch shade')
    for d in (front,back):
        for x in (-9.619,9.619):
            base = city.child(x,d,.0,name='Rondell')
            a = .0 if d==front else pi
            p = spoke(base,4.376,a+.411*(-1 if x<0. else 1))
            p.light('Rondell',(.0,-1.797,1.473),52.913,1.173,'ffbf70',(.0,.97,4.199))


def church_window(p,w,h,glass):
    arch(p,w,h,.93*w,.061,'Kalkstein',glass,n=8,pointed=True)
    for i in range(2):
        q = p.child((-.229+.461*i)*w,-.029)
        arch(q,w*.389,h*.886,.326*w,.023,'Limestone',n=6,pointed=True)
    p.box(.0,-.061,.0,w+.247,.186,.111,'Pale courses')
    p.box(.0,-.046,h*.51,.041,.062,h,'Buff')


def saint_mary():
    """Twin copper spires of the Neustädter Marienkirche."""
    f = Frame('Neustädter Marienkirche',9.347,31.736,-2.631,-34.197)
    rng = Random(1293)
    wall = 'Obernkirchen'
    f.box(.0,4.479,1.627,4.113,8.963,4.617,wall)
    f.box(.0,4.479,3.887,4.237,9.136,.174,'Kalkstein')
    g = f.child(.0,4.479,3.967)
    hip(g.child(turn=90.),9.317,4.48,2.34,'Dark tile',inset=.03)
    g.tube((.0,-4.703,2.347),(.0,4.703,2.347),.059,'Clay',n=6)
    for i in (-1,1):
        q = g.child(d=4.61*i)
        q.prism([(-2.059,-.137),(2.059,-.137),(.0,2.391)],-.091,.259,wall)
        for s in (-1,1):
            q.beam((2.153*s,-.146,-.031),(.0,-.146,2.413),.14,.169,'Kalkstein')
        arch(q.child(d=-.114,z=.387),.511,.387,.321,.071,'Pale courses','Arch shade',
             pointed=True)
    for s in (-1,1):
        face = f.child(2.056*s,4.443,turn=90*s)
        for i in range(6):
            q = face.child((i-2.5)*1.351)
            church_window(q.child(z=1.419),.653,1.419,pane(rng,i%3==1))
        for i in range(7):
            p = face.child((i-3)*1.346,-.165)
            p.box(.0,.0,1.671,.214,.413,3.421,'Kalkstein')
            p.box(.0,.0,3.341,.313,.547,.144,'Pale courses')
            p.box(.0,-.047,1.616,.299,.437,.131,'Pale courses')
        p = f.child(s*1.259,-.081)
        p.box(.0,.0,3.364,1.476,1.519,7.037,wall)
        for z,scale in ((1.191,1.581),(3.977,1.627),(5.211,1.577),(6.853,1.634)):
            p.box(.0,.0,z,scale,scale,.113,'Kalkstein')
        for i in range(4):
            q = p.child(turn=90.*i).child(d=-.77)
            for j in (-1,1):
                arch(q.child(.269*j,.0,5.617),.349,.697,.201,.059,'Kalkstein',
                     'Arch shade',pointed=True)
                q.box(j*.707,.0,3.681,.121,.144,6.117,'Kalkstein')
            if i<2:
                church_window(q.child(z=2.147),.549,.971,pane(rng))
            q.prism([(-.781,6.901),(.781,6.901),(.0,7.963)],-.023,.175,wall)
            for j in (-1,1):
                q.beam((.837*j,-.113,6.911),(.0,-.113,8.043),.111,.119,'Kalkstein')
            q.tube((.0,.0,7.283),(.0,-.101,7.283),.191,'Lapis',n=10)
        profile(p,[(6.871,1.081),(7.897,.736),(11.711,.049)],
                'Sea patina',8,pi*.125,True)
        for j in range(8):
            a = (j+.5)*pi/4.
            p.tube(radial(.749,a,7.873),radial(.056,a,11.716),.029,'Roof ribs',n=5)
        p.lump(.0,.0,11.741,.09,.09,.131,'Gold leaf',n=7)
        p.box(.0,.0,12.041,.044,.047,.597,'Bronze')
        p.box(.0,.0,12.087,.323,.043,.049,'Bronze')
        p.light('Neustädter',(-.417,-2.337,4.611),43.017,.871,'ffbd70',(.0,.0,6.671))
    q = f.child(.0,-.739,3.371)
    f.box(.0,-.476,1.974,1.167,.496,4.157,wall)
    arch(f.child(d=-.738,z=.229),.794,1.527,.449,.117,'Kalkstein','Hollow',pointed=True)
    q.tube((.0,.0,.0),(.0,-.116,.0),.537,'Kalkstein',n=20)
    q.tube((.0,-.116,.0),(.0,-.134,.0),.449,panes[4],n=20)
    for i in range(10):
        t = i*pi*.2
        q.beam((.0,-.143,.0),(.437*cos(t),-.143,.437*sin(t)),.037,.049,'Pale courses')


# The town recedes from the foot of the castle hill to the farmland of Ravensberg. The view is as
# wide as a phone, so whatever stands beyond the frame in the real panorama moves in from its side.
bielefeld = bd.City('Bielefeld',1214,near=44.,far=128.,top=.419,level=-6.2,turn=.29,shrink=.38,
                    cell=(15.4,12.4),storey=.95,pitch=.7,street=.9,warp=.17,haze=(.07,.36),start=42.)


def stand(name,parts,u,top,turn=0.,*,scale=1.,yard=None,**look):
    """Set a monument at a place in the frame, as small as the houses round it. yard keeps the view free."""
    x,d = bielefeld.spot(u,top)
    k = bielefeld.size(d)
    if yard:
        w,l = yard
        bielefeld.reserve(x,d-.5*l*k-1.7*k,w*k,l*k)
        for i in range(round(l*.7)):
            bielefeld.tree(x+(.43 if i%2 else -.43)*w*k+.6*k*sin(2.4*i),d-(2.9+1.31*i)*k,.61*k)
    bielefeld.put(parts,x,d,turn,name=name,scale=scale*k,**look)
    return x,d


def windows(p,w,l,rows,n,m,size,mats=('smoke','cool','honey'),sides=(0,1,3),x=.0,y=.0,pointed=False):
    for a in sides:
        span,out,count = (w,l*.5,n) if a%2==0 else (l,w*.5,m)
        for j,z in enumerate(rows):
            for i in range(count):
                bd._pane(p,x,y,a*pi*.5,out+.017,((i+.5)/count-.5)*span,z,*size,
                         mats[(3*i+5*j+a)%len(mats)],pointed,3)


def saddle(p,x,y,w,l,eave,ridge,mat,over=.07):
    """A roof with its ridge along the depth of the house."""
    a,b = .5*w+over,.5*l+over
    p.add([(x-a,y-b,eave),(x+a,y-b,eave),(x,y-b,ridge),(x-a,y+b,eave),(x+a,y+b,eave),(x,y+b,ridge)],
          [(0,3,5,2),(4,1,2,5),(0,1,2),(4,3,5)],mat)


def gable(p,x,y,w,low,top,mat,kind='steps',thick=.21):
    """The show side of a merchant's house, in steps or in the curves of the Weser Renaissance."""
    if kind=='steps':
        right = [(.5*w*(1.-k/5.),low+(top-low)*(k+a)/5.) for k in range(5) for a in (0,1)]
    else:
        right = [(w*a,low+(top-low)*t) for a,t in ((.5,.0),(.49,.13),(.39,.21),(.35,.31),(.37,.4),
                                                    (.26,.47),(.21,.57),(.23,.66),(.13,.73),(.12,.86),(.02,1.))]
    bd.polygon(p,[(x+a,z) for a,z in right]+[(x-a,z) for a,z in right[::-1]],y,thick,mat)


def alter_markt():
    """Four merchants' houses. The Crüwell-Haus has the tall late Gothic gable in steps."""
    p = bd.city_parts()
    for x,w,eave,top,wall,roof,kind in ((-3.43,2.43,2.91,5.17,'f1ead9','8d4632','curves'),
                                        (-.71,2.87,3.24,6.31,'d9bd8e','9f4b35','steps'),
                                        (1.87,2.16,2.87,4.96,'e9cfa1','7b4637','curves'),
                                        (4.06,2.13,3.09,5.13,'e3a98a','a3503a','steps')):
        p.block(x,.0,.5*eave,w,4.27,eave,wall)
        saddle(p,x,.0,w,4.27,eave,top-.27,roof)
        gable(p,x,-2.27,w,eave-.13,top,wall,kind)
        for j in range(5):
            z = .91+.83*j
            n = 4 if z<eave-.4 else 2 if z<top-1.31 else 1
            if z>top-.87:
                break
            for i in range(n):
                bd._pane(p,x,.0,.0,2.287,(i-.5*n+.5)*w*(.227 if n>2 else .213),z,.293,.531,
                         ('smoke','honey','cool')[(2*i+3*j+round(x))%3],kind=='steps',3)
        for i in range(3):
            bd._pane(p,x,.0,.0,2.151,(i-1)*w*.307,.0,.459,.757,('honey','smoke','honey')[i],steps=3)
    return p


def kunsthalle():
    """Philip Johnson's cube of 1968: red Main sandstone on fins and glass."""
    p = bd.city_parts()
    red,shade = '9c4a37','7f3b2d'
    p.block(.0,.0,.13,7.13,6.57,.26,'c4b49b')
    p.block(.0,.0,.83,3.49,3.49,1.17,'honey')
    for k in range(4):
        for u in (-2.17,-1.31,-.44,.44,1.31,2.17):
            q = bd._turned(.0,.0,k*pi*.5,u,2.06)
            p.block(*q,.84,*((.197,.83) if k%2==0 else (.83,.197)),1.19,red)
    p.block(.0,.0,2.39,5.06,5.06,1.93,red)
    p.block(.0,.0,1.47,5.17,5.17,.13,shade)
    p.block(.0,.0,3.39,5.19,5.19,.14,shade)
    p.block(.0,.0,3.57,2.27,2.27,.31,'8b9196')
    for k in range(4):
        for u in (-1.63,.23,1.49):
            p.face([(*bd._turned(.0,.0,k*pi*.5,u+a,2.549),z) for a,z in
                    ((-.107,1.61),(.107,1.61),(.107,3.23),(-.107,3.23))],'smoke')
    return p


def rathaus():
    """The old town hall of 1904: steep roofs, the big gable of the council hall and an off-centre tower."""
    p = bd.city_parts()
    wall = bd.facade('d3b88a',.49,.97,pane=(.5,.62),frame='f0e2c4',lit=.5)
    stone,roof = 'e4d0a6','8a4534'
    p.block(.0,.0,1.96,10.43,3.91,3.92,wall)
    for z in (.97,2.93,3.91):
        p.block(.0,.0,z,10.61,4.09,.117,stone)
    bd.frieze(p,.0,.0,[(3.93,10.71,4.17),(6.61,8.13,.11)],roof)
    for x,w,top,kind in ((-2.93,3.47,7.37,'curves'),(3.91,2.03,6.13,'steps')):
        p.block(x,-1.03,2.31,w,2.61,4.61,wall)
        saddle(p,x,.17,w,4.93,4.61,top-.31,roof)
        gable(p,x,-2.41,w,4.49,top,stone,kind)
        for j,n in ((0,3),(1,1)):
            for i in range(n):
                bd._pane(p,x,.0,.0,2.427,(i-.5*n+.5)*.23*w,4.67+.97*j,.141*w,.71,
                         ('honey','smoke','honey')[i],True)
    for i in range(3):
        bd._pane(p,-2.93,.0,.0,2.351,(i-1)*.97,1.87,.617,1.61,'honey',True)
        bd._pane(p,.61,.0,.0,1.973,(i-1)*.93,.0,.637,.93,'smoke',steps=5)
    bd._shaft(p,1.93,-.37,.0,8.43,1.27,'d3b88a',stone,5,clock=True)
    bd._head(p,1.93,-.37,8.43,1.27,3.17,'helm','copper',stone)
    return p


def theater():
    """Stadttheater by Bernhard Sehring, 1904: a broken pediment over a great arch between obelisks."""
    p = bd.city_parts()
    pale,trim = 'eee3cb','fbf3e0'
    p.block(.0,1.57,1.83,7.13,6.41,3.66,pale)
    bd.frieze(p,.0,1.57,[(3.67,7.33,6.61),(4.71,4.83,3.71)],'6f7f78')
    p.block(.0,3.61,3.31,5.23,3.17,6.61,pale)
    p.block(.0,3.61,6.67,5.39,3.33,.153,trim)
    bd.frieze(p,.0,3.61,[(6.73,5.23,3.13),(7.43,3.81,.31)],'5f8578')
    # The front stands forward of the house.
    p.block(.0,-1.91,2.29,5.17,.77,4.57,pale)
    p.block(.0,-1.93,4.61,5.41,.97,.171,trim)
    bd._pane(p,.0,-1.91,.0,.397,.0,1.37,2.51,2.93,trim,steps=12)
    bd._pane(p,.0,-1.91,.0,.411,.0,1.43,2.17,2.67,'honey',steps=12)
    for u in (-.55,.0,.55):
        p.block(u,-2.337,2.47,.071,.043,2.17,trim)
    p.block(.0,-2.71,1.11,4.13,1.19,.193,trim)
    for i in range(6):
        p.vertical((i-2.5)*.757,-3.17,.0,1.03,.093,trim,n=7)
    for i in range(3):
        bd._pane(p,.0,-1.91,.0,.403,(i-1)*1.29,.0,.61,.91,'honey',steps=3)
    half = [(.53,4.71),(2.63,4.71),(2.63,4.88),(.53,5.81)]
    for s in (-1,1):
        bd.polygon(p,half if s>0 else [(-a,z) for a,z in half[::-1]],-2.29,.67,trim)
        for x,y,z in ((2.41,-2.03,4.71),(3.39,-1.37,3.67)):
            bd._square(p,s*x,y,[(z,.391),(z+1.37,.277),(z+1.71,.013)],trim)
        bd._pane(p,.0,-1.91,.0,.401,2.03*s,1.63,.591,1.37,'smoke',steps=5)
    windows(p,7.13,6.41,(.61,1.93),5,5,(.479,.871),('smoke','honey','cool'),(1,3),y=1.57)
    return p


def battlements(p,x,y,w,l,z,mat,step=.519,size=.271):
    for a in range(4):
        span,out = ((w,.5*l),(l,.5*w))[a%2]
        n = max(2,round(span/step))
        for i in range(a%2,n+1-a%2):
            p.block(*bd._turned(x,y,a*pi*.5,(i/n-.5)*(span-size),out-.5*size*.7),z+.5*size,
                    *((size,.7*size) if a%2==0 else (.7*size,size)),size,mat)


def spinnerei():
    """Ravensberger Spinnerei of 1857, the mill like a castle: shell limestone with darker dressings."""
    p = bd.city_parts()
    tone,trim = 'dccfae','a58d68'
    wall = bd.facade(tone,.63,1.07,pane=(.46,.62),frame='b59d76',lit=.46)
    p.block(.0,.0,2.23,14.17,4.13,4.46,wall)
    p.block(.0,.0,4.51,14.37,4.33,.141,trim)
    p.block(.0,-.31,2.77,3.61,4.69,5.54,wall)
    p.block(.0,-.31,5.59,3.79,4.87,.147,trim)
    bd.frieze(p,.0,.0,[(4.47,13.61,3.57),(5.13,11.9,.31)],'6a5a55')
    battlements(p,.0,.0,14.31,4.27,4.57,tone,.617)
    battlements(p,.0,-.31,3.73,4.81,5.65,tone)
    for x,y in ((-7.03,-2.),(7.03,-2.),(-7.03,2.),(7.03,2.)):
        bd._square(p,x,y,[(.0,1.31),(5.73,1.31),(5.73,1.53),(5.97,1.53)],tone)
        battlements(p,x,y,1.53,1.53,5.96,tone,.47,.241)
        for z in (.71,2.23,3.77):
            bd._pane(p,x,y,.0,.667,.0,z,.277,.83,'smoke',steps=3)
    for x in (-1.87,1.87):
        bd.lathe(p,x,-2.71,[(.0,.531),(7.13,.507),(7.13,.637),(7.43,.637)],tone,8,pi*.125)
        for i in range(8):
            a = (i+.5)*pi*.25
            p.block(x+.561*cos(a),-2.71+.561*sin(a),7.56,.203,.203,.263,tone)
        for z in (1.07,2.77,4.47,5.97):
            bd._pane(p,x,-2.71,.0,.493,.0,z,.197,.79,'smoke',steps=3)
            bd.lathe(p,x,-2.71,[(z-.37,.557),(z-.29,.557)],trim,8,pi*.125)
    bd._pane(p,.0,-.31,.0,2.363,.0,.0,1.27,1.77,'honey',steps=8)
    bd._pane(p,.0,-.31,.0,2.363,.0,3.61,.97,1.43,'honey',steps=8)
    # The stack of the boiler house, the accent of the whole quarter.
    p.block(4.71,5.17,1.31,4.37,3.13,2.61,'a9583f')
    saddle(p,4.71,5.17,4.37,3.13,2.61,3.77,'74463a')
    stack(p,4.13,7.13,12.71)
    return p


def stack(p,x,y,h,mat='a4604a'):
    r = .025*h
    bd.lathe(p,x,y,[(.0,1.41*r),(.11*h,1.37*r),(.11*h,1.13*r),(.93*h,.69*r),(.93*h,.91*r),(.97*h,.97*r),
                    (.97*h,.74*r),(h,.71*r)],mat,8,pi*.125)


def sheds(p,x,y,w,l,h,n,wall,roof='8b5546'):
    """Weaving sheds: saw teeth with glass on the steep sides."""
    s,rise = w/n,.61*h
    outline = [(x-.5*w,.0),(x+.5*w,.0)]
    for i in range(n,0,-1):
        a = x-.5*w+i*s
        outline += [(a,h),(a-s,h+rise)]
    bd.polygon(p,outline,y-.5*l,l,wall)
    for i in range(n):
        a = x-.5*w+i*s
        b,f = y+.5*l,y-.5*l
        p.face([(a,f-.05,h+rise+.03),(a+s,f-.05,h+.03),(a+s,b+.05,h+.03),(a,b+.05,h+rise+.03)],roof)
        p.face([(a-.027,b-.13,h+.11),(a-.027,f+.13,h+.11),(a-.027,f+.13,h+.91*rise),(a-.027,b-.13,h+.91*rise)],'cool')
        for k in (.27,.73):
            bd._pane(p,a+k*s,y,.0,.5*l+.017,.0,.21*h,.27*s,.61*h,('honey','smoke')[(i+round(4*k))%2],steps=3)


def weaving_mill():
    p = bd.city_parts()
    sheds(p,-1.31,.0,8.31,5.13,2.43,4,'c98f6e','8a4a3a')
    p.block(4.61,.37,2.03,3.13,4.79,4.06,bd.facade('a95d43',.59,1.01,pane=(.5,.6),frame='e2c9a1',lit=.4))
    bd.frieze(p,4.61,.37,[(4.07,3.31,4.97),(4.93,1.43,2.63)],'6d4a42')
    stack(p,-3.37,4.13,10.61)
    return p


def duerkopp():
    """Dürkopp built sewing machines and cars between the railway and the old town."""
    p = bd.city_parts()
    sheds(p,2.11,.0,7.13,4.71,2.31,4,'d9c29a','8a4a3a')
    p.block(-3.57,.0,2.51,4.31,4.17,5.02,bd.facade('c79c74',.59,1.01,pane=(.66,.66),frame='ecd9b7',lit=.45))
    p.block(-3.57,.0,5.07,4.47,4.33,.137,'ecd9b7')
    p.block(-4.91,.31,5.91,1.37,1.61,1.71,'c79c74')
    bd.frieze(p,-4.91,.31,[(6.77,1.57,1.81),(7.61,.31,.31)],'6d4a42')
    stack(p,.71,4.37,9.67)
    return p


def stadthalle():
    """The Stadthalle of 1990, white and long like a ship, with a glass bow and flags in front."""
    p = bd.city_parts()
    plan = [(-4.7,-1.9),(2.3,-1.9),(3.7,-1.27),(4.6,.0),(3.7,1.27),(2.3,1.9),(-4.7,1.9)]
    for low,high,k,mat in ((.0,.67,.95,'honey'),(.67,1.67,1.,'f8f6f0'),(1.67,2.27,.89,'cool'),(2.27,2.51,.97,'fbfaf6')):
        bd.rings(p,[[(k*x,k*y,z) for x,y in plan] for z in (low,high)],mat)
    p.block(-2.03,.0,3.01,3.17,2.47,1.03,'f3f1ea')
    for i in range(6):
        p.vertical(-4.1+1.23*i,-2.61,.0,4.13,.041,'f4f2ec',n=5)
        p.block(-3.87+1.23*i,-2.61,3.77,.431,.031,.571,('2f5f9e','f4f2ec','b8353a')[i%3])
    return p


def arena():
    """SchücoArena, the Alm of Arminia: four straight stands and a floodlight mast at every corner."""
    p = bd.city_parts()
    w,l = 5.13,3.57
    p.block(.0,.0,.06,2.*w-1.1,2.*l-1.3,.12,'5f9a48')
    seats = ('2d5c9c','20242c','2d5c9c','20242c')
    for a in range(4):
        half,out = ((w,l),(l,w))[a%2]
        def at(u,v,z):
            return (*bd._turned(.0,.0,a*pi*.5,u,v),z)
        e = half+(.93 if a%2==0 else -.13)
        inner,outer = out-.61,out+1.07
        p.face([at(-e,inner,.31),at(-e,outer,1.91),at(e,outer,1.91),at(e,inner,.31)],seats[a])
        p.face([at(-e,outer,.0),at(e,outer,.0),at(e,outer,2.43),at(-e,outer,2.43)],'dfe2e4')
        for s in (-1,1):
            q = [at(s*e,inner,.0),at(s*e,outer,.0),at(s*e,outer,2.43),at(s*e,inner,.31)]
            p.face(q[::s],'c9cdd0')
        roof = [at(-e-.1,inner+.23,2.71),at(e+.1,inner+.23,2.71),at(e+.1,outer+.13,2.43),at(-e-.1,outer+.13,2.43)]
        p.face(roof,'f4f4f1')
        p.face([(x,y,z-.11) for x,y,z in roof[::-1]],'aeb3b7')
        p.face([at(-e,outer+.017,1.31),at(e,outer+.017,1.31),at(e,outer+.017,1.79),at(-e,outer+.017,1.79)],'2d5c9c')
    for x in (-1,1):
        for y in (-1,1):
            u,v = x*(w+1.41),y*(l+1.37)
            p.vertical(u,v,.0,5.61,.103,'dcdeda',.071,n=5)
            p.block(u-.13*x,v-.09*y,5.83,1.03,.171,.71,'dcdeda')
            p.block(u-.13*x,v-.09*y-.11,5.83,.93,.071,.61,bd._spark('fff0d0',7.))
    return p


def university():
    """Long concrete slabs of ten floors along one glazed hall, below the woods of the Teutoburg Forest."""
    p = bd.city_parts()
    wall = bd.facade('c6c2b8',.43,.47,pane=(1.1,.5),frame='dcd8cd',glass=('38444e','8fa0ab'),lit=.5)
    p.block(.0,.0,.71,25.3,2.61,1.42,'bcb8ad')
    p.block(.0,.0,1.61,23.7,1.31,.43,'cool')
    for i,(x,y,w,h) in enumerate(((-9.1,-2.91,6.03,4.7),(-.3,-3.03,7.31,5.17),(8.9,-2.79,6.03,4.23),
                                  (-5.1,2.97,6.87,6.11),(4.7,3.07,7.31,6.58))):
        p.block(x,y,.5*h,w,1.73,h,wall)
        p.block(x,y,h+.07,w+.13,1.86,.14,'d9d5ca')
        p.block(x+w*(.23,-.27)[i%2],y,h+.47,1.13,1.13,.79,'b2aea4')
    return p


def porta():
    """The emperor's monument above the Weser gap: a pavilion of six pillars on a ring wall."""
    p = bd.city_parts()
    stone = '8c8073'
    bd.lathe(p,.0,.0,[(-.5,1.13),(.31,1.07),(.31,.79),(.53,.79)],stone,14)
    for i in range(6):
        a = (i+.5)*pi/3.
        p.block(.47*cos(a),.47*sin(a),.93,.171,.171,.91,stone)
    p.vertical(.0,.0,.53,1.21,.131,'4f5b52',.071,n=6)
    bd.lathe(p,.0,.0,[(1.33,.67),(1.51,.67),(1.61,.53),(1.97,.37),(2.17,.17),(2.37,.17),(2.71,.013)],stone,12)
    return p


def landmarks():
    # The Johannisberg west of the pass, then the first rise of the Teutoburg Forest.
    bielefeld.hill(-49.,76.,17.,4.3,11.).hill(-69.,103.,20.,4.1,14.)
    stand('Kunsthalle',kunsthalle(),1.07,.4637,.33,scale=1.13,yard=(9.,14.),flood=.3)
    stand('Altstädter Nicolaikirche',bd.church(13.1,1,wall='e6dac0',trim='cbb994',roof='9a4d38',cap='copper',
          head='spire',nave=.59,slim=1.03,storeys=4,pointed=True),7.63,.4793,-1.13,flood=.37)
    stand('Alter Markt',alter_markt(),5.31,.4567,.11,scale=1.09,yard=(11.,9.),flood=.2)
    stand('Altes Rathaus',rathaus(),10.13,.4811,.31,yard=(12.,9.),flood=.33)
    stand('Stadttheater',theater(),12.93,.4743,.39,yard=(9.,11.),flood=.3)
    x,d = stand('Ravensberger Spinnerei',spinnerei(),16.61,.4771,-.21,flood=.33)
    bielefeld.reserve(x,d-6.3,14.,5.7,-.21)
    for i in range(26):
        a = 2.39996*i
        r = sqrt((i+.5)/26.)
        bielefeld.tree(x+6.7*r*cos(a),d-6.3+2.6*r*sin(a),.66)
    stand('Dürkoppwerke',duerkopp(),20.17,.4573,.17,scale=1.13,yard=(14.,21.))
    stand('Mechanische Weberei',weaving_mill(),-10.73,.4467,-.13,scale=1.19,yard=(14.,22.))
    stand('Stadthalle',stadthalle(),2.13,.4397,-.07,scale=1.29,yard=(14.,16.),flood=.4)
    stand('SchücoArena',arena(),-7.79,.4407,.23,scale=1.13,yard=(16.,14.))
    stand('Telekom-Hochhaus',bd.skyscraper(15.3,3.3,2.2,style='ribbon',crown='mast',tone='e6e6e2',pitch=.31,
          storey=.6,lit=.42),-5.87,.4487,.29)
    stand('Universität',university(),-14.31,.4319,.13,yard=(28.,11.))
    bielefeld.avenue([(-11.,44.),(-14.,62.),(-17.,84.),(-21.,112.)],2.1)
    bielefeld.avenue([(16.5,44.),(20.5,62.),(27.,82.),(36.,112.)],1.9)
    bielefeld.avenue([(-70.,91.),(-20.,81.),(26.,80.5),(80.,92.)],1.9)


def zone(rng,x,d):
    """The narrow old town, then the blocks of the west and the station, factories, estates and fields."""
    if bielefeld.ground(x,d)-bielefeld.base(d)>.87:
        return rng.choice(('copse','copse','copse','villas'))
    if d>113.:
        return rng.choice(('field','field','village','copse','villas','field'))
    if hypot((x-19.)/19.,(d-65.)/17.)<1.:
        return 'old'
    if d<91.:
        return rng.choice(('quarter',)*6+('villas','park'))
    kind = rng.choice(('quarter','quarter','estate','villas','industry','park'))
    return 'villas' if kind=='estate' and d<109. and 0.<x<41. else kind


def ranges():
    foot = .4183
    def ridge(name,tops,d,make=bd.hills,**look):
        return make(name,[(u,(foot-t)*bielefeld.lens.rise) for u,t in tops],d=d,foot=foot,**look)
    wiehen = ridge('Wiehengebirge',((-31.,.3931),(-12.,.3961),(-4.,.4003),(-1.,.3989),(2.,.3927),(5.1,.3889),(8.,.3853),
        (10.7,.3867),(13.,.3813),(15.3,.3797),(16.9,.3767),(18.03,.3737),(18.71,.3791),(19.07,.3957),(19.53,.3967),
        (19.97,.3797),(20.73,.3761),(22.3,.3787),(25.,.3837),(31.,.3871)),196.,haze=.47,sky=.1,seed=5,detail=.55,
        woods=('39505c','4c6468'))
    bd.put(porta(),'Porta Westfalica',*wiehen.crest(18.03),haze=.37,paint=True,scale=.87)
    bd.put(bd.tv_tower(4.1,pods=1,wide=1.3),'Jakobsberg',*wiehen.crest(20.73),haze=.4,paint=True)
    farms = ridge('Ravensberger Hügelland',((-31.,.4113),(-6.,.4121),(-3.,.4107),(.0,.4051),(2.7,.4003),(5.3,.4041),
        (8.1,.3977),(10.9,.3947),(13.7,.3999),(16.7,.3947),(20.1,.3979),(24.,.3931),(31.,.3961)),163.,haze=.31,
        sky=.1,seed=8,detail=.55,woods=('6f8a4c','b3a75c'),lights=(120,-3.,23.))
    for u,h,a in ((2.31,6.1,.3),(3.17,5.5,1.1),(9.61,6.3,.7),(10.73,5.7,1.7),(11.91,6.2,.1),(14.57,5.6,1.3)):
        bd.put(bd.turbine(h,angle=a,tone='b7bbc0'),'Windrad',*farms.crest(u),haze=.17,paint=True)
    osning = ridge('Teutoburger Wald',((-31.,.3577),(-26.,.3613),(-22.3,.3667),(-19.3,.3691),(-17.31,.3673),(-15.1,.3733),
        (-12.7,.3757),(-10.3,.3831),(-8.1,.3861),(-6.1,.3937),(-4.3,.4017),(-2.7,.4087),(-1.1,.4147),(.7,foot),(31.,foot)),
        144.,haze=.19,seed=12,detail=.65,woods=('2d4a37','587341'))
    bd.put(bd.tv_tower(5.7,pods=2,pod=.57,wide=1.9,tone='c4bdb2'),'Hünenburg',*osning.crest(-17.31),haze=.1,paint=True)


def horizon():
    ranges()
    landmarks()
    rng = Random(1843)
    bielefeld.fill(kinds=lambda x,d: zone(rng,x,d),where=lambda x,d: d>42.7,fit=True,
                   walls=('f0e6d0','e8d3ab','f3efe6','dcb88f','cd9270','e4dccb','b8694c'),
                   roofs=('b2553a','9b4835','a75b42','5f606a','6e5650'),floors=(3,3,4,4,5),
                   roof=('gable','hip','gable','mansard'),old=('gabled','gable','gabled'),rise=.44,
                   lit=.4,glow=.8,lamps=4,slabs=(5,6,8),paving='a39a90',lawn='7b9152',
                   crops=('8fa052','cbb767','a9a957','74904e','d3c184'))
    bielefeld.stats()


lots = []


def town():
    rng = Random(1346)
    sides = District('Bielefeld • Villen',811,.043,spaced_dormers=True,roof_course=.136)
    old = District('Bielefeld • Neustadt',742,.097,spaced_dormers=True,roof_course=.136)
    for j in range(11):
        d = -16.719+j*5.611
        x = -56.413+rng.uniform(-1.191,1.617)
        while x<57.19:
            w,b = rng.uniform(3.136,4.991),rng.uniform(2.714,3.624)
            a,c = x+.5*w,d+.479*cos(x*.117+j*.731)+rng.uniform(-.149,.111)
            x += w+rng.uniform(.753,1.697)
            u,v = local(a,c)
            if (-23.<u<18.19 and -21.37<v<21.193) or (v<-19. and abs(u-trail(v))<29.):
                continue
            if c>=26. and 3.717<a<20.149:
                continue
            if rng.random()<.129:
                continue
            stage = height(a,c)
            foundation = min(height(a+r*w*.49,c+s*b*.49) for r in (-1,1) for s in (-1,1))
            if stage-foundation>1.367:
                continue
            wall = rng.choice(('brick','stone','ochre','white','white','cream','rose',
                               'sandstone','redbrick','cream','sage'))
            roof = rng.choice(('tile','tile','redtile','slate','slate','zinc'))
            floors = rng.choice((2,2,3,3,3,4))
            if 6.<a<22. and c>17.:
                floors = 2
            h = floors*rng.uniform(1.144,1.451)
            houses = sides if j<6 else old
            rot = radians(rng.uniform(-14.,13.))
            houses.house(a,c,stage-.211,w,b,h,floors,wall,roof,rot,
                         style=rng.choice(('front','hip','gable','front')),rise=rng.uniform(.917,1.643),
                         bays=max(3,round(w*1.137)),dormers=j%3!=1,chimneys=rng.choice((1,1,2)))
            p = Frame('Bielefeld • Sockel',a,c,stage,degrees(rot))
            p.box(.0,.0,-.737,w+.116,b+.109,1.717,'Bruchstein')
            lots.append((a,c,w*.5,b*.5,cos(rot),sin(rot)))


def beech(f,h,rng,close):
    """Forks of smooth grey bark under broken clouds of yellow-green beech leaves."""
    crown = f.child(name='Crown clusters • Buchen')
    lean = (rng.uniform(-.291,.236),rng.uniform(-.327,.319),h*.461)
    bark = rng.choice(('Trunk','Bark','Plane tree'))
    f.tube((.0,.0,-.613),lean,.041*h,bark,.021*h,n=7)
    size = rng.uniform(.277,.361)
    tone = rng.choice(('Plane','Plane','Poplar'))
    hue = rng.choice((0,0,1,1,2))
    count = 19 if close else 10
    angle = rng.uniform(.0,6.283)
    for j in range(count):
        a = angle+j*2.39996
        t = sqrt((j+.36)/count)
        r = h*size*t*rng.uniform(.693,1.176)
        x,d = lean[0]+r*cos(a),lean[1]+r*sin(a)
        z = h*(.981-.37*t*t+rng.uniform(-.066,.069))
        spread = h*rng.uniform(.121,.207)*(1.-.11*t)
        index = min(6,hue+int(2.971*(1.-t*t))+rng.randint(0,2))
        mat = '%s leaf %d'%(tone,index)
        crown.spray(x,d,z,spread,.871*spread,1.113*spread,mat,rng,close=close)
        if j%4==0:
            joint = (x*.547,d*.547,z*.718)
            crown.tube(lean,joint,.017*h,bark,.013*h,n=5)
            crown.tube(joint,(x,d,z),.013*h,bark,.007*h,n=5)
        for k in range(11 if close else 2):
            p = a+2.39996*k
            b = rng.uniform(-.891,.916)
            radius = spread*rng.uniform(.796,1.161)
            u,v = radius*cos(p)*cos(b),radius*sin(p)*cos(b)
            point = (x+u,d+v,z+radius*sin(b))
            shader = '%s leaf %d'%(tone,max(0,min(6,index+rng.choice((-1,0,1,1)))))
            if k%4==0:
                s = spread*rng.uniform(.153,.343)
                crown.lump(*point,s,s*.85,s*1.137,shader,rng,n=5,bands=2)
            leaf(crown,point,.419*spread,.184*spread,p,rng.uniform(-.121,.217),shader)


def fir(f,h,rng):
    crown = f.child(name='Crown clusters • Fichten')
    f.tube((.0,.0,-.319),(.0,.0,.24*h),.026*h,'Trunk',.021*h,n=6)
    crown.tube((.0,.0,.23*h),(.0,.0,.98*h),.021*h,'Trunk',.006*h,n=6)
    for j in range(11):
        a = j*2.399
        t = j/11.
        r = h*(.207-.14*t)
        width = rng.uniform(.611,.973)*r
        p = crown.child(.481*r*cos(a),.481*r*sin(a),(.196+t*.703)*h,turn=degrees(a))
        shade = 'Plane leaf %d'%min(5,rng.randint(0,2)+int(2.79*t))
        points = [(.0,.0,h*(.213-.04*t))]
        for i in range(14):
            angle = i*pi/7.
            u = width*(.691 if i%2 else 1.073)
            points.append((u*cos(angle),.866*u*sin(angle),(.029 if i%2 else -.039)*h))
        p.shape(points,[(0,i+1,(i+1)%14+1) for i in range(14)]+[tuple(range(14,0,-1))],shade)


def woodlands():
    chosen = []
    canopy = Random(1773)
    def plant(u,v,h,needle=False,detail=True):
        x,d = world(u,v)
        chosen.append((x,d))
        z = hill(u,v)
        f = city.child(u,v,z,name='Sparrenberg • Bäume')
        if needle:
            fir(f,h,canopy)
        else:
            beech(f,h,canopy,detail)
    for u,v,h in ((-13.931,-9.191,8.19),(-12.639,-5.181,6.716),(-12.861,.391,8.177),
                  (-15.193,-2.91,7.73),(-16.737,1.914,9.417),(-17.137,6.916,8.41),
                  (-13.791,-13.371,5.61),(-13.81,-17.741,5.413),(-9.63,-18.11,3.136),
                  (-4.91,-16.717,3.037),(-1.917,-16.67,2.141),(-17.61,-8.173,8.716),
                  (3.419,-16.93,4.13),(7.061,-17.317,3.147),(11.341,-16.273,3.618),
                  (14.181,-12.497,6.918),(12.619,-6.691,5.911),(13.419,-1.781,7.971),
                  (11.171,4.469,7.631),(6.017,15.391,6.891),(1.391,16.11,8.313),
                  (-3.631,15.871,7.616),(-8.917,17.641,6.537)):
        plant(u,v,h)
    # City streets remain visible between the broken canopies behind the fortress.
    rng = Random(1843)
    for i in range(617):
        x,d = rng.uniform(-53.,51.),rng.uniform(-18.,38.)
        u,v = local(x,d)
        if (-19.<u<14. and -17.<v<19.) or (5.33<x<20.61 and d>28.319) or v< -21.311:
            continue
        if any(abs((x-a)*cs+(d-c)*sn)<w+.494 and abs((d-c)*cs-(x-a)*sn)<b+.419
               for a,c,w,b,cs,sn in lots):
            continue
        if any(hypot(x-a,d-c)<3.167 for a,c in chosen):
            continue
        size = rng.uniform(3.193,6.167)
        if 6.<x<18. and d>14.:
            size -= 1.441
        plant(u,v,size,rng.random()<.176,False)
    # Forest ridge. Keep the view down the lane open at the bridge and the lookout.
    for i in range(1364):
        v = rng.uniform(-111.,-21.763)
        side = rng.choice((-1,1))
        q = rng.uniform(4.091,44.917)
        u = trail(v)+side*q
        x,d = world(u,v)
        if abs(x)>49.+.143*d or d< -113.491:
            continue
        if -57.<v< -43. and side==1 and q<16.:
            continue
        if -41.<v< -23. and q<7.47:
            continue
        if any(hypot(x-a,d-c)<3.671 for a,c in chosen):
            continue
        h = rng.uniform(3.637,8.317)
        if v> -41. and abs(x)<12.:
            h *= .66
        if q<6.31 and v> -73.:
            h *= .647
        plant(u,v,h,rng.random()<.157,abs(x)<20. and v> -64.)


def creeper(f,rng,length,count):
    """Strings of small heart-shaped ivy leaves hanging over the stonework."""
    for j in range(count):
        x,d,z = ((j-.5*count)*.197,-.186,.0)
        start = x,d,z
        strands = max(3,int(length*rng.uniform(.39,1.03)/.17))
        for i in range(strands):
            a = rng.uniform(-.087,.097)
            p = x+a,-.156+.049*cos(j+i*.71),z-.177
            stem = rng.choice(('Plane leaf 1','Poplar leaf 1','Moss'))
            if i%2:
                f.tube(start,p,.029,stem,.017,n=4)
                start = p
            x,d,z = p
            mat = rng.choice(('Plane leaf 2','Plane leaf 3','Plane leaf 4','Poplar leaf 3'))
            f.lump(x,d,z,.166,.156,.187,mat,rng,n=4,bands=2)
            for s in (-1,1):
                t = rng.choice(('Plane leaf 3','Plane leaf 5','Poplar leaf 2'))
                leaf(f,p,.193,.129,-1.57+s*1.093,-.137,t)


def wall_gardens():
    rng = Random(1789)
    ivy = city.child(name='Mauerefeu')
    for x in (-9.619,9.619):
        p = ivy.child(x,front)
        turns = (-1.303,-.471,.614) if x<.0 else (-1.036,.117,1.911)
        for j,a in enumerate(turns):
            creeper(spoke(p,3.334,a,5.83),rng,(2.137,1.717,3.619)[j],7)
        for i in range(7):
            a = -1.179+i*.411
            q = spoke(p,3.547,a)
            for k in range(7):
                mat = 'Plane leaf %d'%rng.randint(0,4)
                q.lump(k*.154-.517,-.197,rng.uniform(-.839,.0),.491,.411,.536,
                       mat,rng,n=6)
    for x,n,h in ((-5.73,6,2.77),(-4.314,8,3.791),(4.19,9,2.647),(5.614,6,1.961)):
        creeper(ivy.child(x,front-.401,5.611),rng,h,n)
    for d in (-5.619,-1.481,2.741,6.917):
        creeper(ivy.child(-9.953,d,5.819,-90.),rng,rng.uniform(1.931,4.311),11)
    p = ivy.child(.0,front-.613,threshold)
    creeper(p.child(-2.739,-.089,3.797),rng,1.691,6)
    creeper(p.child(1.893,-.067,3.797),rng,1.311,7)
    # Ravensberg arms on the keystone.
    p = p.child(d=-.173,z=3.419)
    p.prism([(-.279,.279),(-.239,-.103),(.0,-.31),(.239,-.103),(.279,.279)],
            -.094,.17,'Parchment')
    for j in range(3):
        z = .227-.148*j
        for s in (-1,1):
            p.beam((.0,-.114,z),(s*(.244-.026*j),-.114,z-.123),.069,.041,'Westphalian red')
    for x in (-3.741,3.741):
        f = city.child(x,-8.814,threshold+1.133,name='Rosen')
        for j in range(27):
            m = rng.choice(('Moss','Plane leaf 2','Poplar leaf 2','Plane leaf 3'))
            point = rng.uniform(-1.337,1.351),rng.uniform(-.421,.447),.06
            f.lump(*point,.269,.243,.21,m,rng,n=5,bands=2)
            for i in range(4):
                s = rng.choice(('Berries','Carnation','Sail','Scarlet'))
                x,d,z = point
                f.lump(x+.107*cos(i*1.97),d+.141*sin(i*1.977),z+.139,.107,.093,.126,
                       s,rng,n=5,bands=2)


def visitor(f,rng,h=.817,seated=False,child=False):
    h *= rng.uniform(.86,1.121)*(.737 if child else 1.)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint','Emerald',
                        'Orange','Wool','Lapis','Lilac','Black paint','Pale blue'))
    pants = rng.choice(('Black paint','Lapis','Teal','Walnut'))
    stance = rng.uniform(.0,.106)
    body = f.child(z=-.191*h if seated else .0)
    for side in (-1,1):
        s = side*h
        a = (.093*s,.0,.426*h)
        b = (.099*s,-.197*h,.347*h) if seated else (.097*s,.61*stance*s,.207*h)
        c = (.104*s,-.221*h,.153*h) if seated else (.113*s,stance*s,.0)
        body.tube(a,b,.064*h,pants,.057*h,n=4)
        body.tube(b,c,.051*h,pants,.043*h,n=4)
        body.tube((.121*s,.0,.721*h),(.187*s,-.076*h,.436*h),
                  .053*h,cloth,.041*h,n=5)
        body.lump(.183*s,-.079*h,.421*h,.044*h,.041*h,.054*h,'Skin',n=5,bands=2)
    body.tube((.0,.0,.363*h),(.0,.0,.753*h),.157*h,cloth,.141*h,n=6)
    body.lump(.0,-.034*h,.873*h,.123*h,.124*h,.163*h,'Skin',n=6)
    hair = rng.choice(('Walnut','Walnut','Mast','Black paint','Oak','Black paint','Zinc'))
    body.lump(.0,.017*h,.931*h,.149*h,.149*h,.137*h,hair,n=6)
    if rng.random()<.177:
        body.tube((.0,.0,.964*h),(.0,.0,1.049*h),.184*h,cloth,.116*h,n=6)
    if rng.random()<.251 and not child:
        body.box(.187*h,-.087*h,.309*h,.176*h,.263*h,.267*h,'Canvas')



def visitors():
    rng = Random(269)
    court = city.child(name='Burghof • Gäste')
    for x,d,a in ((-2.313,-3.041,73.),(-1.719,-2.637,53.),(.876,-3.946,-33.),
                  (2.37,-5.61,133.),(2.917,-5.347,161.),(-.914,-6.187,179.),
                  (-5.341,1.631,127.),(-6.417,3.734,91.)):
        visitor(court.child(x,d,castle+.029,a),rng)
    for x,d in ((-9.619,front),(9.619,front),(-9.619,back)):
        for i in range(4):
            t = .41*i-.67
            q = spoke(court.child(x,d,4.96),2.313,t)
            visitor(q.child(turn=rng.uniform(-43.,43.)),rng,child=i==1)
    for x,d,a in ((-.337,-14.13,14.),(.541,-17.361,173.),(.314,-17.937,179.),
                  (-.571,-22.417,-11.),(-.173,-22.13,-13.),(.419,-24.617,117.)):
        visitor(court.child(x,d,threshold+.043,a),rng)


def half_timber(f,w,b,h,rise,rng):
    """White infill panels, crossed oak braces and a steep clay roof."""
    f.box(.0,.0,h*.5,w,b,h,'White lime')
    f.prism([(-.5*w,h),(.5*w,h),(.0,h+rise)],-.5*b,b,'White lime')
    for side in (-1,1):
        u,v = side*(.5*w+.231),b*.5+.324
        corners = ((u,-v,h-.151),(.0,-v,h+rise+.079),
                   (.0,v,h+rise+.079),(u,v,h-.151))
        f.face(corners[::-side],'Russet tile')
        for i in range(17):
            t = i/17.
            z = h-.151+t*(rise+.23)
            f.tube((u*(1.-t),-v,z),(u*(1.-t),v,z),.026,'Dark tile',n=5)
        f.beam(corners[0],corners[1],.149,.124,'Walnut')
        f.beam((u,-v,h-.224),(.0,-v,h+rise+.001),.061,.134,'Canvas')
    f.tube((.0,-b*.5-.379,h+rise+.133),(.0,b*.5+.387,h+rise+.133),.091,'Clay',n=6)
    p = f.child(d=-b*.5)
    for x in (-.417,-.222,.0,.222,.417):
        length = (1.-2.*abs(x))*rise
        p.box(x*w,-.071,h+length*.5,.131,.147,length+.054,'Rafter')
    for s in (-1,1):
        p.beam((.469*w*s,-.061,h),(.0,-.061,h+rise-.083),.134,.171,'Rafter')
        p.beam((.411*w*s,-.074,h),(.227*w*s,-.074,h+rise*.416),.123,.153,'Rafter')
        sash(p.child(.099*w*s,.0,h+.66),.466,.616,pane(rng,True),False)
    p.box(.0,-.091,h+1.164,w*.507,.191,.134,'Walnut')
    for s in (-1,1):
        q = f.child(s*w*.186,.217*b,h+rise-.193)
        q.box(.0,.0,.046,.434,.313,1.576,'Kalkstein')
        q.box(.0,.0,.837,.53,.434,.147,'Dark tile')
        q.box(.0,.0,.937,.379,.269,.046,'Pitch')
    for face in (0,1,2,3):
        width,depth = (b,w) if face%2 else (w,b)
        count = 3 if face%2 else 4
        bay = width/count
        q = f.child(turn=90*face).child(d=-depth*.5)
        for z in (.094,h*.5-.067,h*.5+.093,h):
            q.box(.0,-.03,z,width+.147,.173,.114,'Rafter')
        for i in range(count+1):
            q.box(width*(i/count-.5),-.047,h*.5,.137,.149,h,'Walnut')
        for i in range(count):
            x = width*((i+.5)/count-.5)
            p = q.child(x)
            if i in (0,count-1):
                for s in (-1,1):
                    p.beam((bay*.487*s,-.071,h*.5+.027),(-bay*.469*s,-.071,h-.031),
                           .116,.129,'Rafter')
            else:
                sash(p.child(z=h*.76),.623,1.073,pane(rng,True))
                p.box(.0,-.251,h*.541,.974,.281,.169,'Oak')
                for j in range(13):
                    tone = rng.choice(('Berries','Carnation','Sail','Moss','Scarlet'))
                    p.lump(rng.uniform(-.431,.437),rng.uniform(-.353,-.134),h*.591,
                           .123,.111,.096,tone,rng,n=5,bands=2)
            if not face and i==1:
                p.box(.0,-.063,.801,.991,.147,1.634,'Brunswick')
                panel(p,.0,-.143,1.113,.811,.811,panes[4])
                p.box(.0,-.174,.414,.734,.073,.424,'Brunswick')
                p.box(.349,-.217,.779,.049,.057,.174,'Brass')
            else:
                arch(p.child(z=.334),.771,.831,.307,.081,'Kalkstein',pane(rng,True))
                p.box(.0,-.074,.829,.049,.073,.997,'Cream paint')
                p.box(.0,-.097,1.161,.773,.053,.046,'Cream paint')
            if face!=2:
                p.face([(-.493*bay,-.067,1.737),(-.493*bay,-.786,1.346),
                        (.493*bay,-.786,1.346),(.493*bay,-.067,1.737)],'Emerald')
                for j in range(5):
                    a = (j-2)*.171*bay
                    panel(p,a,-.793,1.291,.171*bay,.124,'Canvas' if j%2 else 'Emerald')
    f.light('Gaststube',(-1.134,-3.127,1.013),6.179,.621,'ffc85d')


def umbrella(f):
    f.tube((.0,.0,.0),(.0,.0,1.644),.041,'Oak',n=6)
    for j in range(10):
        a,b = j*.2*pi,(j+1)*.2*pi
        mat = 'Sail' if j%2 else 'Canary'
        u,v = radial(1.037,a,1.37),radial(1.037,b,1.37)
        f.face([(.0,.0,1.731),u,v],mat)
        f.face([u,radial(1.037,a,1.261),radial(1.037,b,1.261),v],mat)
    f.lump(.0,.0,1.749,.046,.047,.079,'Bronze',n=6)


def inn():
    f = Frame('Waldgaststätte',10.617,-47.936,4.237,-18.371)
    rng = Random(1873)
    f.box(-1.034,-1.551,-2.697,8.721,8.213,5.391,'Kurtine')
    f.box(-1.034,-1.551,-.039,8.833,8.317,.137,'Stone path')
    for i in range(13):
        q = f.child((i-6)*.661-1.027,-5.597)
        q.box(.0,.0,.331,.091,.091,.631,'Brunswick')
        q.box(.0,.0,.617,.674,.111,.089,'Oak')
    for i in range(12):
        q = f.child(3.243,(i-5.5)*.681-1.551)
        q.box(.0,.0,.331,.091,.091,.631,'Brunswick')
        q.box(.0,.0,.617,.111,.697,.089,'Oak')
    half_timber(f.child(z=.031),5.391,3.974,3.617,2.361,rng)
    for x,d in ((-4.171,1.173),(-4.217,-1.236),(-3.63,-4.016),(-.897,-4.143),(1.661,-4.067)):
        p = f.child(x,d,.031,turn=rng.uniform(-23.,29.))
        p.tube((.0,.0,.0),(.0,.0,.431),.047,'Cast iron',n=5)
        p.tube((.0,.0,.391),(.0,.0,.471),.446,'Teak',n=11)
        if d< -2.:
            umbrella(p)
        for s in (-1,1):
            q = p.child(.637*s,turn=-90.*s)
            q.box(.0,.0,.241,.299,.284,.07,'Oak')
            for k in (-1,1):
                q.box(.119*k,.0,.117,.049,.071,.231,'Mast')
                q.box(.119*k,.147,.241,.033,.073,.483,'Mast')
            q.box(.0,.143,.473,.317,.063,.081,'Oak')
            if rng.random()<.739:
                visitor(q,rng,h=.89,seated=True)


def verge(v,s,offset=.0):
    i = (-v-25.837)/.293
    spread = 1.+.174*sin(i*.073)+.099*sin(i*.179)
    # Line up with the two stone posts on the end of the causeway,
    # then flare out to the full width of the hillside walk.
    t = ease((-v-25.97)/1.31)
    u = trail(v)+s*(1.26*(1.-t)+1.737*spread*t+offset)
    return u,v,hill(u,v)


def walk_wall(s):
    f = city.child(name='Promenade • Brüstung')
    def point(i,t,z):
        u,v,h = verge(-25.97-.237*i,s,t)
        return u,v,h+z
    for i in range(73):
        for a,b,base,top,mat in ((-.101,.144,-2.717,.381,'Kurtine'),
                                  (-.141,.197,.381,.493,'Pale courses')):
            points = [point(i+j,t,h) for h in (base,top) for j,t in
                      ((0,a),(1,a),(1,b),(0,b))]
            faces = [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
            f.shape(points,[q[::s] for q in faces],mat)
    for i in (4,28,52,72):
        x,d,_ = point(i-1,.011,.0)
        a,b,_ = point(i+1,.011,.0)
        p = f.child(*point(i,.011,.0),turn=degrees(atan2(a-x,d-b)))
        p.box(.0,.0,.271,.431,.431,.743,'Kalkstein')
        p.box(.0,.0,.667,.539,.539,.119,'Limestone')
        if i in (4,52):
            wall_lantern(p.child(z=.717))


def waymark(f):
    f.tube((.0,.0,-.211),(.0,.0,2.031),.083,'Mast',.069,n=7)
    f.lump(.0,.0,2.017,.097,.097,.11,'Gilt',n=6)
    for i in (-1,1):
        p = f.child(z=1.571+i*.157,turn=90.*(i+1))
        p.prism([(-.277,-.119),(.896,-.119),(1.116,.0),(.896,.119),(-.277,.119)],
                -.101,.183,'Walnut')
        for j in range(2):
            p.box(.291,-.109,.031-.061*j,.736-.171*j,.014,.031,'Parchment')
        for j in (-1,1):
            p.beam((.797,-.119,j*.057),(.89,-.119,.0),.036,.039,'Westphalian red')


def walkers():
    rng = Random(1988)
    f = city.child(name='Hermannsweg')
    for s in (-1,1):
        walk_wall(s)
    for v,s in ((-31.,-1),(-39.,1),(-46.47,-1),(-52.41,-1),(-58.17,1),
                (-65.37,-1),(-71.47,1),(-80.33,-1),(-88.177,1),(-97.13,-1)):
        x,d,z = verge(v,s,.717 if v> -44. else .374)
        q = f.child(x,d,z,turn=-16.371)
        q.box(.0,.0,.036,.473,.447,.367,'Bruchstein')
        q.box(.0,.0,.241,.497,.511,.136,'Pale courses')
        if v==-31.:
            waymark(q.child(z=.287))
        else:
            wall_lantern(q.child(z=.304))
    for v in (-29.,-36.,-38.71,-47.,-49.63,-54.71,-62.,-69.719,-78.,-92.61):
        direction = rng.choice((.0,180.))
        for i in range(rng.choice((1,2,2,3))):
            d = v+rng.uniform(-.343,.417)
            x = trail(d)+(i-1)*.496
            p = f.child(x,d,hill(x,d)+.053,direction+rng.uniform(-36.,27.))
            visitor(p,rng,child=i==2)


def grasses():
    """Wildflower patches beside the paths and a broken fringe of woodland understory."""
    rng = Random(1081)
    f = city.child(name='Marble tiles • Waldsaum')
    for i in range(641):
        s = rng.choice((-1,1))
        d = rng.uniform(-106.3,-26.761)
        u,v,z = verge(d,s,rng.uniform(.489,3.21))
        if -56.<v< -42.7 and s>0:
            continue
        if rng.random()<.217:
            continue
        scale = rng.uniform(.16,.431)
        mat = rng.choice(('Moss','Plane leaf 3','Poplar leaf 3','Poplar leaf 5'))
        point = (u,v,z+.027)
        f.lump(*point,scale,scale*1.114,scale*.911,mat,rng,n=5,bands=2)
        flowers = sin(d*.741)>rng.uniform(-1.541,1.736)
        color = rng.choice(('Sail','Lemon','Lilac','Canary','Sail','Carnation','Scarlet'))
        for j in range(8):
            a = j*2.399
            leaf(f,point,scale,.066,a,scale*rng.uniform(.491,1.739),mat)
            if flowers:
                p = u+.249*cos(a),v+.266*sin(a),z+scale*rng.uniform(.719,1.379)
                f.lump(*p,.081,.076,.061,color,rng,n=4,bands=2)
    for i in range(971):
        u,v = rng.uniform(-39.,39.),rng.uniform(-36.,11.)
        if -10.11<u<10.11 and v>front or (v<-22. and abs(u-trail(v))<3.13):
            continue
        x,d = world(u,v)
        if any(abs((x-a)*c+(d-b)*t)<w and abs((d-b)*c-(x-a)*t)<h for a,b,w,h,c,t in lots):
            continue
        z = hill(u,v)
        size = rng.uniform(.196,.611)
        mat = 'Plane leaf %d'%rng.randint(0,4)
        p = (u,v,z)
        f.lump(*p,size*1.091,size,size*.891,mat,rng,n=5)
        for j in range(11):
            a = j*2.399
            leaf(f,p,size*1.194,.237*size,a,size*rng.uniform(.447,1.187),mat)


def glade():
    """The lower path winds down through a small clearing towards Johannisberg."""
    f = Frame('Marble tiles • Lichtung')
    def track(u):
        return -27.13+3.471*cos(u*.207)-1.171*sin(u*.439)
    for i in range(147):
        x = -49.717+i*.237
        for s,t,m in ((-.841,-.697,'Park grass'),(-.697,.697,'Stone path'),
                      (.697,.841,'Moss')):
            points = []
            for u,v in ((x,s),(x+.237,s),(x+.237,t),(x,t)):
                d = track(u)+v
                points.append((u,d,height(u,d)+.061))
            f.face(points,m)
    rng = Random(1993)
    for x,d,h in ((-37.71,-22.81,6.17),(-35.77,-28.13,5.11),(-32.78,-27.61,4.41),
                  (-28.33,-21.11,6.41),(-23.39,-22.83,5.37),(-17.81,-22.37,7.61),
                  (-40.71,-29.79,6.11),(-37.64,-35.63,6.34),(-32.71,-32.41,5.39),
                  (-28.37,-30.27,7.87),(-24.11,-33.77,6.73),(-21.31,-32.41,7.01),
                  (-14.61,-28.94,6.619),(-11.317,-23.317,6.711)):
        if abs(d-track(x))<1.161:
            d += 1.871
        p = Frame('Sparrenberg • Bäume',x,d,height(x,d))
        beech(p,h,rng,False)
    for x in (-34.317,-29.713,-21.811,-16.71):
        d = track(x)
        p = Frame('Hermannsweg',x,d,height(x,d)+.061,rng.uniform(61.,139.))
        visitor(p,rng)
    for x in (-37.636,-30.761,-23.731,-17.133):
        d = track(x)+1.223
        wall_lantern(Frame('Hermannsweg',x,d,height(x,d)))


group('10  •  Sparrenburg')
tower()
stronghold()
bridge()
group('20  •  Hof')
court()
group('30  •  Sparrenberg')
ground()
path()
citadel()
group('40  •  Neustadt')
saint_mary()
horizon()
town()
group('50  •  Buchenwald')
woodlands()
wall_gardens()
visitors()
group('60  •  Promenade')
inn()
walkers()
grasses()
glade()
finish()
