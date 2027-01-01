"""Helsinki from the South Harbour. Engel's white cathedral rises over Kauppatori."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector, noise
from numpy import interp

from city_districts import District
from city_kit import city_parts
from city_plots import tramway
from civic import frieze, lathe, rings
from country_homes import Frame, finish, haze, street_linden
from hillside import aim_camera, color, foliage, key, lamp, mesh, moments, sc


pitch, distance, target = 16., 194.2, 3.4
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd

lens = bd.Lens()

# From the outer harbour the city grid runs obliquely inland.
# Shorten the southern blocks to keep a view of the monumental stairs.
origin, turn = (-1.321, 5.673), 13.964
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Kauppatori', *origin, 0., turn)
quay, steps, edge = .624, 2.193, -10.724
church = city.child(z=steps,name='Tuomiokirkko • crossing')


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Courses follow the city grid along both sides of the harbour."""
    mat = surface(name,warm,.731,texture=(cool,(7.,6.,14.),.019))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    coords = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = frame.x+frame.d
    link(coords,along.inputs[0])
    split = add('ShaderNodeSeparateXYZ')
    link(coords,split.inputs[0])
    uv = add('ShaderNodeCombineXYZ')
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for attr,val in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),
                     ('Scale',1.),('Brick Width',(2.364 if brick else 2.83)*course),
                     ('Row Height',course),('Mortar Size',(.064 if brick else .031)*course),
                     ('Mortar Smooth',.761)):
        bond.inputs[attr].default_value = val
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .761
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])
    relief = add('ShaderNodeBump')
    relief.invert = True
    relief.inputs['Strength'].default_value = .523
    relief.inputs['Distance'].default_value = .097*course
    link(bond.outputs['Fac'],relief.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs[0],bs.inputs['Normal'])


ashlar('Granite embankment','ac9490','725e5b','654e48',city,.137)
ashlar('Granite terrace','baa79c','866d66','6b5851',city,.163)
ashlar('Market brick','bf5835','863228','cf8c69',city,.049,True)
ashlar('Katajanokka brick','c1542e','813027','d18068',city,.054,True)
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
        ('Baltic blue','8eb1bf','557f93'), ('Rose','f2b7a7','d68e7c'),
        ('Seafoam','bbcdbe','89a293'), ('Celadon','a2bfa4','638771'),
        ('Empire cream','ffe6bf','f6d295'), ('Cream paint','fff3dd','e5ceb8'),
        ('Cafe brick','c37855','9a513c'), ('Shutter','534747','2a292e'),
        ('Cobble I','bab4ae','897e77'), ('Cobble II','b7aca6','7f7071'),
        ('Cobble III','c3b8b1','948883'), ('Pavement','c9bfb4','a69a8c'),
        ('Oak','9e653a','5b311e'), ('Mast','c18143','794424'),
        ('Walnut','723a23','321913'), ('Pier planks','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

surface('Green copper','387769',.423,.317,('19463f',(6.,8.,12.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Burnished bronze','64462b',.382,.474,('2a2926',(5.,7.,11.),.011))
surface('Bronze figure','3b625d',.397,.456,('182624',(14.,13.,16.),.013))
surface('Apostle','cdcdc4',.509,.143,('9a9992',(16.,16.,16.),.011))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Clock dial','fff0b7',.396,.128,glow=.438)
surface('Enamel','1b2232',.258,.293)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Boat windows','ffcd84',.273,glow=1.424)
surface('Smoke glass','273746',.269,.467)
surface('Signal red','ff3025',.271,glow=4.697)
surface('Signal green','31ed9c',.297,glow=4.671)
surface('Canvas','ffdda3',.619)
surface('Sail','f7ecd4',.527,glow=.087)
surface('Flax','e7d4a3',.68,texture=('c39867',(7.,6.,4.),.013),glow=.042)
surface('Tanbark','bc572f',.69,texture=('903c22',(8.,5.,3.),.015))
surface('Tar','2a353a',.46,texture=('11252e',(4.,6.,9.),.012))
surface('Nordic blue','004988',.357)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Deck','ba7941',.492,texture=('613e21',(11.,32.,7.),.013))
surface('Varnish','924925',.324,texture=('432012',(8.,19.,7.),.009))
surface('Cord','655342',.461)
surface('Hull red','943927',.499)
surface('Waterline','69251c',.343)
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
        ('Lime',('1c331e','294927','3c5b2a','546e28','70852f','90a833','b7c148')),
        ('Birch',('263d29','3f5428','647631','80902a','98a337','b4c647','cdda67'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(14.,13.,14.),.029))
        leaves.append(name)
    haze(leaves,9.,38.,.293)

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

haze(panes+['Golden ochre','Lemon','Mustard','Butter','Ochre wash','Pale blue','Baltic blue',
            'Rose','Seafoam','Celadon','Empire cream','Cream paint','Copper roof','Cafe brick',
            'Maroon','Tin sheet','Grey seams'],7.,34.,.399)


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


def clock(f, r, warm=True):
    # Ring of gold mosaic, enamel marks and two separately turned hands.
    field, ink = ('Clock dial', 'Enamel') if warm else ('Lapis', 'Gilt')
    for d, q, mat in ((.031,1.161,'Porcelain'), (.051,1.093,'Enamel'),
                      (.071,1.043,'Gilt'), (.082,.944,field)):
        f.tube((0.,-.003,0.), (0.,-d,0.), r*q, mat, n=32)
    for i in range(12):
        a = i*pi/6.
        start = .591 if i%3==0 else .709
        f.beam((start*r*sin(a),-.092,start*r*cos(a)),
               (.878*r*sin(a),-.092,.878*r*cos(a)), r*.079, .016, ink)
        if warm:
            f.tube((.494*r*sin(a),-.09,.494*r*cos(a)), (.494*r*sin(a),-.103,.494*r*cos(a)),
                   r*.039, 'Gilt', n=5)
    for a, size, thickness in ((-1.079,.58,.097), (.897,.837,.071)):
        f.beam((-.178*r*sin(a),-.113,-.178*r*cos(a)),
               (size*r*sin(a),-.113,size*r*cos(a)), r*thickness, .022, ink)
    f.tube((0.,-.11,0.), (0.,-.144,0.), .117*r, 'Gilt', n=9)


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



def star(f, radius, mat='Gilt', n=8):
    points = []
    for j in range(2*n):
        a = j*pi/n
        r = radius*(.437 if j%2 else 1.)
        points.append((r*sin(a),r*cos(a)))
    f.prism(points[::-1],-.038,.046,mat)



def paver(f,x,d,z,width,depth,mat):
    f.face([(x+width*i*.5,d+depth*j*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def finial(f,r,h):
    f.tube((.0,.0,-.173*h),(.0,.0,.091*h),.794*r,'Old copper',.661*r,n=10)
    f.lump(0.,0.,.197*h,r,r,1.036*r,'Gold leaf',n=10,bands=4)
    f.box(.0,.0,.631*h,.057*h,.053*h,.741*h,'Gold leaf')
    f.box(.0,.0,.739*h,.417*h,.061*h,.061*h,'Gold leaf')
    for s in (-1,1):
        f.lump(.201*h*s,.0,.739*h,.039*h,.04*h,.039*h,'Gilt',n=5)
    f.lump(.0,.0,.987*h,.041*h,.041*h,.047*h,'Gilt',n=6)


def dome(f,r,h,count,dotted=False,mat='Green copper'):
    """Flared eave, standing seams and a gently compressed copper hemisphere."""
    profile(f,[(.0,r*.981),(.041*h,1.069*r),(.091*h,1.057*r),(.126*h,r)],
            mat,count*2)
    levels = []
    for i in range(13):
        a = i*pi/24
        z = h*(.117+.883*sin(a))
        levels.append((z,r*(.093+.907*cos(a))))
    profile(f,levels,mat,count*2)
    for i in range(count):
        a = i*2.*pi/count
        p = [radial(q+.009,a,z) for z,q in levels]
        f.line(p,.009+r*.004,'Copper seam',n=4)
        if dotted and i%2:
            for j in (2,5):
                z,q = levels[j]
                mark = spoke(f,q+.007,a+pi/count,z)
                star(mark.child(d=.028),.049 if j==2 else .037,'Gold leaf',n=6)
    f.tube((.0,.0,.979*h),(.0,.0,h+.041),.156*r,mat,.127*r,n=12)


def muntins(f,w,h,frame,glass):
    panel(f,.0,-.018,.5*h,w,h,glass)
    f.box(0.,-.033,.5*h,.021,.024,h,frame)
    for j in range(2):
        f.box(0.,-.033,h*(j+1)/3.,w,.023,.019,frame)


def drum():
    base = church.child(z=3.054,name='Tuomiokirkko • clock lantern')
    profile(base,[(0.,1.277),(.173,1.281),(.261,1.181),(.414,1.103),
                  (1.941,1.103),(2.063,1.177)],'White lime',48)
    for z,r,h,mat in ((.081,1.343,.154,'Cold lime'),(.206,1.314,.096,'Porcelain'),
                      (.333,1.197,.089,'Undercoat'),(.406,1.227,.071,'Porcelain'),
                      (1.857,1.173,.061,'Porcelain'),(1.974,1.234,.116,'Cold lime'),
                      (2.031,1.276,.099,'Porcelain'),(2.128,1.213,.134,'White lime'),
                      (2.207,1.186,.067,'Old copper')):
        profile(base,[(z-h*.5,r-.047),(z-h*.351,r),(z+h*.497,r),
                      (z+h*.5,r-.069)],mat,48)
    for i in range(12):
        a = i*pi/6
        p = spoke(base,1.104,a,.521)
        # Tall timber lower panes, a blind roundel or a clock above each one.
        p.box(.0,-.017,.446,.391,.083,.903,'Cold lime')
        panel(p,.0,-.066,.447,.299,.784,'Undercoat')
        muntins(p.child(d=-.067,z=.086),.247,.713,'Walnut',
                panes[3] if i%3==0 else panes[(2,4,0,1)[i%4]])
        p.box(0.,-.063,.848,.381,.131,.063,'Porcelain')
        p.box(0.,-.061,.041,.397,.13,.083,'Porcelain')
        for s in (-1,1):
            p.box(s*.154,-.063,.453,.036,.087,.787,'White lime')
        cap = p.child(z=1.076)
        if i%3==0:
            clock(cap,.174,False)
        else:
            arch(p.child(d=-.013,z=.906),.254,.167,.144,.043,
                 'Porcelain','Arch shade',n=8)
            for k in range(4):
                panel(p,.0,-.037,.929+k*.047,.233,.021,'Zinc')
        q = spoke(base,1.111,a+pi/12,.411)
        q.box(.0,-.009,.722,.097,.143,1.457,'Porcelain')
        for z,w,h in ((.073,.171,.112),(.149,.131,.041),
                      (1.327,.133,.053),(1.411,.184,.097)):
            q.box(.0,-.041,z,w,.161,h,'Porcelain')
        if i%2==0 and cos(a)>-.4:
            p.light('Drum illumination',(0.,-.826,-.131),8.6,.647,
                    'ffcb89',(0.,0.,.742))
    cap = base.child(z=2.227)
    dome(cap,1.126,1.077,24)
    finial(cap.child(z=1.116),.132,.691)
    cap.light('Copper in moonlight',(.413,-1.786,.084),18.4,.799,
              'c3dfff',(0.,0.,.681))
    cap.light('Gold finial',(-.487,-.651,1.31),3.476,.369,
              'ffcb78',(0.,0.,1.49))


def lanterns():
    for x in (-1.646,1.646):
        for d in (-1.646,1.646):
            f = church.child(x,d,1.983,name='Tuomiokirkko • star domes')
            f.box(.0,.0,.767,1.093,1.093,1.781,'White lime')
            for z,w,h,tone in ((.084,1.19,.161,'Porcelain'),(.84,1.126,.041,'Cold lime'),
                               (1.411,1.164,.052,'Cold lime'),(1.479,1.236,.094,'Porcelain'),
                               (1.551,1.207,.048,'Old copper')):
                f.box(.0,.0,z,w,w,h,tone)
            for i in range(4):
                p = spoke(f,.549,i*pi/2,.227)
                p.box(.0,-.013,.609,.517,.054,.881,'Cold lime')
                panel(p,.0,-.047,.609,.431,.801,'Undercoat')
                panel(p,.0,-.053,.607,.396,.761,'White lime')
                p.tube((0.,-.041,1.041),(0.,-.091,1.041),.117,'Porcelain',n=12)
                p.tube((0.,-.091,1.041),(0.,-.097,1.041),.071,'Zinc',n=9)
                for s in (-1,1):
                    p.box(.461*s,.0,.613,.096,.119,1.211,'Porcelain')
                if i==0:
                    p.light('Corner tower',(0.,-.688,.241),4.116,.451,
                            'ffd690',(0.,0.,.964))
            p = f.child(z=1.577)
            p.tube((0.,0.,0.),(0.,0.,.114),.531,'Porcelain',.523,n=20)
            dome(p.child(z=.119),.481,.529,12,True)
            finial(p.child(z=.682),.059,.349)


def corinthian(f,h,r,detail=True):
    """A tapered shaft, stacked torus base, acanthus leaves and offset volutes."""
    f.box(0.,0.,.037,2.727*r,2.727*r,.081,'Porcelain')
    neck = h-1.937*r
    profile(f,[(.074,r*1.246),(.097,r*1.337),(.124,r*1.292),
               (.136,r*1.13),(.164,r*1.181),(.191,r),
               (h*.314,.991*r),(neck,.827*r),(neck+.037,r*.971)],
            'Porcelain',14 if detail else 9)
    profile(f,[(neck+.017,.919*r),(neck+.697*r,1.01*r),(h-.067,1.261*r)],
            'White lime',10)
    f.box(.0,.0,h-.027,2.929*r,2.939*r,.081,'Porcelain')
    if not detail:
        return
    for i in range(8):
        a = i*pi/4
        q = spoke(f,.821*r,a,neck+.027)
        q.tube((0.,0.,0.),(0.,-.389*r,.867*r),.119*r,
               'Cold lime',.271*r,n=5)
        q.lump(.0,-.41*r,.921*r,.247*r,.274*r,.292*r,'Porcelain',n=5,bands=2)
        if i%2:
            q.tube((0.,-.393*r,.977*r),(0.,-.741*r,1.227*r),.131*r,
                   'White lime',.164*r,n=5)
            q.lump(.0,-.798*r,1.178*r,.273*r,.288*r,.241*r,'Porcelain',n=6)


def apostle(f,h,pose):
    mat = 'Apostle'
    f.box(0.,0.,.029,.161,.166,.066,'Porcelain')
    statue = f.child(0.,0.,.054)
    statue.tube((0.,0.,0.),(.0,.0,h*.592),.191*h,mat,.131*h,n=7)
    statue.tube((0.,0.,.496*h),(.0,0.,h*.816),.126*h,mat,.173*h,n=7)
    statue.lump(.0,-.016*h,.909*h,.097*h,.111*h,.139*h,mat,n=6)
    for side in (-1,1):
        s = side*h
        lifted = side>0 if pose%2 else side<0
        hand = (.276*s,-.214*h,.891*h) if lifted else (.097*s,-.19*h,.573*h)
        statue.line([(.137*s,.0,.763*h),(.226*s,-.056*h,.644*h),hand],
                    .063*h,mat,n=5)
        statue.lump(*hand,.061*h,.049*h,.067*h,mat,n=5,bands=2)
        statue.tube((.131*s,.0,.716*h),(.176*s,.093*h,.119*h),.039*h,mat,.081*h,n=5)
        statue.tube((.131*s,-.067*h,.567*h),(.087*s,-.167*h,.03*h),.023*h,
                    'White lime',.029*h,n=4)
        if lifted and pose%3:
            statue.tube((.276*s,-.214*h,.039*h),(.276*s,-.214*h,1.183*h),
                        .019*h,'Zinc',n=4)
            if pose%3==2:
                statue.box(.276*s,-.214*h,1.037*h,.237*h,.023*h,.041*h,'Zinc')


def tympanum(f,w,rise,depth,detail=True):
    a = w*.5
    f.prism([(-a,.0),(a,.0),(.0,rise)],0.,depth,'Porcelain')
    f.prism([(-.853*a,.064),(.853*a,.064),(.0,rise*.891)],-.03,.064,'Cold lime')
    for s in (-1,1):
        f.beam((s*a,-.051,.0),(.0,-.051,rise),.092,.171,'Porcelain')
        f.beam((s*a,-.039,.047),(.0,-.039,rise+.047),.038,.237,'Old copper')
    f.box(.0,-.079,.0,w+.167,.196,.076,'Porcelain')
    if detail:
        p = f.child(0.,-.024,.229)
        p.prism([(-.18,-.039),(.18,-.039),(.0,.149)],-.063,.087,'Gold leaf')
        for i in range(22):
            a = 2.*pi*i/22
            x,z = cos(a),sin(a)
            p.beam((.201*x,-.051,.097*z),(.493*x,-.051,.15*z),.018,.023,'Gilt')


def portico(f):
    # All four arms have a six-column portico and a trio of cast-zinc figures.
    f.box(.0,.0,.081,3.771,1.681,.166,'Pale courses')
    f.box(.0,-.026,.164,3.697,1.589,.086,'Porcelain')
    for i in range(6):
        col = f.child((i-2.5)*.607,-.553,.187)
        corinthian(col,1.901,.13)
    f.box(.0,-.036,2.134,3.493,1.471,.171,'Porcelain')
    f.box(.0,-.036,2.244,3.566,1.497,.076,'Cold lime')
    f.box(.0,-.036,2.347,3.527,1.443,.164,'White lime')
    for j in range(29):
        f.box((j-14)*.119,-.813,2.439,.069,.119,.107,'Porcelain')
    f.box(.0,-.041,2.517,3.781,1.683,.136,'Porcelain')
    ped = f.child(0.,-.916,2.569)
    tympanum(ped,3.849,.667,.276)
    for j in (-1,0,1):
        p = ped.child(.0 if j==0 else 1.674*j,.079,.747 if j==0 else .173,
                      19.*j)
        apostle(p,.434 if j==0 else .394,5+j)
    if f.d.dot(city.d)<-.5:
        return
    for sign in (-1,1):
        f.light('Porch lanterns',(.771*sign,-.157,1.413),4.623,.379,'ffba69')
        f.light('Limestone illumination',(1.217*sign,-1.694,.273),13.824,.777,
                'ffda95',(.939*sign,-.47,1.913))


def entrance(f):
    # Deep green double doors beneath high, gridded transoms.
    f.box(.0,-.013,.921,1.044,.176,1.536,'Cold lime')
    f.box(.0,-.073,.891,.926,.111,1.379,'Porcelain')
    for s in (-1,1):
        q = f.child(.193*s,-.148,.187)
        q.box(.0,.0,.577,.377,.099,1.214,'Old copper')
        for j in (0,1):
            panel(q,.0,-.057,.341+.49*j,.254,.416,'Sea patina')
            panel(q,.0,-.068,.341+.49*j,.189,.36,'Arch shade')
        q.lump(-s*.137,-.083,.571,.026,.031,.034,'Gilt',n=5)
    f.box(.0,-.116,1.429,1.037,.153,.117,'Porcelain')
    muntins(f.child(0.,-.076,1.551),.679,.316,'Zinc',panes[3])
    f.box(.0,-.129,1.969,.883,.227,.087,'Porcelain')
    for s in (-1,1):
        p = f.child(1.061*s,-.047,.561)
        p.box(.0,.0,.511,.526,.109,1.233,'Cold lime')
        muntins(p.child(0.,-.059,.0),.351,1.014,'Zinc',panes[4])
        p.box(.0,-.049,-.074,.636,.173,.089,'Porcelain')
        for j in (-1,1):
            p.box(.311*j,.0,.543,.069,.143,1.531,'Porcelain')


def cathedral():
    f = church
    f.box(.0,.0,1.283,4.117,4.117,2.597,'White lime')
    f.box(.0,.0,2.547,4.347,4.347,.187,'Porcelain')
    f.box(.0,.0,2.903,3.496,3.497,.613,'Cold lime')
    f.box(.0,.0,3.149,3.611,3.616,.133,'Porcelain')
    for i in range(4):
        arm = spoke(f,1.13,i*pi/2.)
        arm.box(.0,.0,1.137,3.104,2.417,2.289,'White lime')
        arm.box(.0,.0,.306,3.367,2.626,.634,'Cold lime')
        arm.box(.0,.0,.618,3.337,2.617,.063,'Porcelain')
        wall = arm.child(d=-1.232)
        entrance(wall)
        portico(wall.child(d=-.724))
        arm.prism([(-1.839,2.573),(1.839,2.573),(.0,3.176)],-1.183,.786,'White lime')
        hip(arm.child(d=-1.251,z=2.586,turn=90.),3.113,3.756,.673,'Copper roof',.064)
        for s in (-1,1):
            flank = arm.child(1.577*s,-.563,.0,90.*s)
            flank.box(.0,.0,1.396,1.657,.141,1.678,'White lime')
            for j in (-1,0,1):
                flank.box(j*.537,-.037,1.341,.099,.13,1.619,'Porcelain')
            for k in (-1,1):
                panel(flank,.264*k,-.074,1.169,.326,.894,panes[4])
            for z in (.511,1.891,2.046):
                flank.box(.0,-.069,z,1.741,.151,.097,'Porcelain')
    drum()
    lanterns()


def pavilion(f, tower):
    """The bell pavilion to the west, and the matching chapel to the east."""
    f.box(.0,.0,.843,1.936,1.939,1.731,'White lime')
    for z,w,h,tone in ((.137,2.131,.291,'Cold lime'),(.281,2.196,.084,'Porcelain'),
                       (1.526,2.096,.077,'Cold lime'),(1.692,2.191,.139,'Porcelain')):
        f.box(.0,.0,z,w,w,h,tone)
    for j in range(4):
        face = spoke(f,.979,j*pi/2.)
        for k in (-1,0,1):
            x = .486*k
            p = face.child(x,.0,.443)
            arch(p,.277,.634,.177,.046,'Porcelain','Arch shade' if tower else panes[3],n=8)
            if tower:
                for i in range(9):
                    panel(p,.0,-.017,.041+.069*i,.271,.033,'Grey seams')
            else:
                p.box(.0,-.034,.311,.031,.046,.639,'Zinc')
                for z in (.199,.44,.634):
                    p.box(.0,-.037,z,.28,.041,.019,'Zinc')
            p.box(.0,-.047,-.046,.411,.161,.104,'Porcelain')
        for s in (-1,1):
            face.box(s*.831,.0,.924,.211,.167,1.287,'Porcelain')
            face.box(s*.831,-.031,1.424,.299,.221,.124,'Porcelain')
        if j==0:
            face.light('Terrace chapel',(.11,-1.131,.231),12.384,.871,'ffda9f',(0.,0.,1.147))
    hip(f.child(z=1.744),2.316,2.314,.496,'Copper roof',1.141)
    for j in range(4):
        x = (1 if j%2 else -1)*1.137
        d = (1 if j<2 else -1)*1.137
        f.tube((x,d,1.776),(0.,0.,2.247),.024,'Copper seam',n=5)
    finial(f.child(z=2.259),.059,.374)


def terrace():
    f = city.child(z=quay,name='Senate • stairs')
    height = steps-quay
    f.box(.0,.391,.5*height-.037,16.631,9.447,height+.034,'Granite terrace')
    f.box(.0,.381,height-.031,16.786,9.491,.097,'Pavement')
    f.box(.0,-4.317,height+.014,16.896,.231,.11,'Pale courses')
    for i in range(46):
        d = -6.883+(i+.5)*.056
        z = (i+1)*height/46
        f.box(.0,d,(z-.043)*.5,8.037,.058,z+.043,
              'Pale courses' if i%9 else 'Pavement')
        if i%5==0:
            f.box(.0,d-.023,z-.01,8.046,.034,.019,'Ash grey')
    for side in (-1,1):
        p = f.child(side*5.947,-2.816,height+.019)
        pavilion(p,side<0)
        p.light('Pavilion lantern',(.0,-1.767,.117),5.311,.416,
                'ffcc81',(.0,-.796,.946))
        for i in range(9):
            bay = f.child(side*(4.197+i*.476),-4.311,height)
            bay.box(0.,-.019,.133,.097,.106,.276,'Cold lime')
            bay.box(0.,-.019,.257,.181,.163,.057,'Porcelain')
            if i<8:
                for j in range(3):
                    x = (.106+.124*j)*side
                    bay.box(x,-.014,.151,.033,.057,.216,'Cast iron')
        f.box(side*6.171,-4.357,height+.281,4.061,.113,.041,'Porcelain')
        for i in range(4):
            x = side*(4.213+i*1.311)
            f.box(x,-4.346,.77,.394,.237,1.551,'Granite')
            f.box(x,-4.341,.141,.499,.273,.334,'Granite terrace')
            if i<3:
                p = f.child(x+side*.62,-4.358,.117)
                arch(p,.536,.564,.281,.083,'Granite','Arch shade',n=8)
                for j in range(5):
                    panel(p,(j-2)*.089,-.061,.291,.029,.566,'Cast iron')
        p = f.child(side*4.146)
        p.shape([(x,d,z) for x in (-.141,.141)
                 for d,z in ((-6.984,-.016),(-4.211,-.016),
                             (-4.211,height+.287),(-6.984,.196))],
                [(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,0,4,5),(2,1,5,6),(0,3,7,4)],'Granite')
        p.tube((.0,-6.984,.189),(.0,-4.211,height+.273),.082,'Pale courses',n=6)
        for d,z in ((-6.913,.331),(-4.367,height+.324)):
            p.box(.0,d,z-.161,.396,.399,.424,'Granite terrace')
            p.box(.0,d,z+.056,.489,.477,.119,'Limestone')
            p.lump(.0,d,z+.213,.106,.106,.131,'Porcelain',n=7)
    for j in range(4):
        p = spoke(f,3.849,j*pi/2,height+.011)
        for i in range(3):
            p.box(.0,-.181+.09*i,.023+.057*i,4.196-.164*i,.416-.087*i,.067,'Pavement')


# Everything under way in the harbour: its place in the picture (across and down), the heading in
# degrees from the right, length, beam, then strength, spread and length of the wake.
UNDERWAY = {'steamer': (6.1,.699,197.,5.4,1.2,1.,.17,17.), 'shuttle': (-4.7,.768,-36.,3.4,1.05,.95,.2,8.),
            'galeas': (-1.154,.726,-19.,4.63,.984,.747,.169,10.3),
            'launch': (-8.2,.884,9.,2.3,.72,.8,.2,6.), 'sloop': (17.6,.668,214.,3.5,.9,.42,.16,5.),
            'ketch': (20.6,.79,33.,4.1,1.05,.45,.16,6.), 'dinghy': (.4,.8,151.,2.4,.66,.36,.16,4.)}


def on_water(u, top):
    """The spot in the harbour that lies at this place in the picture."""
    v = (.5-top)*lens.rise
    a = -lens.z*(bd.focus*lens.c+v*lens.s)/(v*lens.c-bd.focus*lens.s)
    return lens.x+u*(a*lens.c+lens.z*lens.s)/bd.focus, lens.d+a


def afloat(name, vessel):
    u, top, heading, l, b, *_ = UNDERWAY[vessel]
    return Frame(name,*on_water(u,top),0.,heading), l, b


WAKES = [(*on_water(u,top),radians(a),*rest) for u,top,a,*rest in UNDERWAY.values()]
# The quays in the axes of the town, as t at each a.
QUAYS = ((-51.4,-32.17,-25.01,-20.63,-14.29,-10.86,-10.85,13.68,13.69,16.11,16.12,18.05,21.53,27.67,33.18,42.95),
         (-56.6,-52.7,-44.4,-34.8,-27.5,-24.9,-10.7,-10.7,.45,.45,-12.8,-14.8,-15.5,-19.7,-25.6,-28.7))
# Valkosaari with the walled lawn of the yacht club, and a bare skerry further in.
ISLE, LAWN, WALL = (6.5,-50.5), (-3.1,-.9), 3.45
SKERRY = 15.6,-37.4


def coast(t):
    """Distance from the middle of the islet to its shore in the direction t."""
    c, s = cos(t), sin(t)
    rock = (1+.07*sin(3*t+.8)+.055*sin(5*t-1.1)+.03*sin(9*t+.4))/hypot(c/7.6,s/4.5)
    # On the left the shore is a round wall. Its ends run into the rocks.
    along = LAWN[0]*c+LAWN[1]*s
    root = along*along-LAWN[0]**2-LAWN[1]**2+WALL**2
    wall = along+sqrt(max(0.,root))
    turn = (atan2(wall*s-LAWN[1],wall*c-LAWN[0])-radians(160.))%(2*pi)
    share = min(1.,turn/.3,max(0.,(radians(172.)-turn)/.3)) if root > 0 else 0.
    return rock+(wall-rock)*max(0.,share), share


def skerry_coast(t):
    return (1+.1*sin(2*t+.5)+.09*sin(5*t+2.)+.04*sin(8*t))/hypot(cos(t)/2.15,sin(t)/1.15)


def wash(x, d):
    """Foam and lift from the bow waves, the churned water behind each stern and the lapping shore."""
    foam = lift = 0.
    for x0,d0,a,l,b,power,spread,trail in WAKES:
        c, s = cos(a), sin(a)
        back = .5*l-(x-x0)*c-(d-d0)*s
        side = abs((d-d0)*c-(x-x0)*s)
        if not -.35 < back < trail or side > b+spread*back+1.:
            continue
        fade = 1-max(0.,back)/trail
        arm = .5*b*min(1.,(max(0.,back)/(.38*l))**.6)+.05+spread*max(0.,back-.25*l)
        crest = exp(-((side-arm)/(.2+.03*back))**2)*fade**1.3*min(1.,(back+.35)/.5)
        foam = max(foam,power*crest)
        lift += .03*power*crest
        if back > .93*l:
            half = .46*b+.045*(back-l)
            churn = min(1.,max(0.,(half+.16-side)/.3))
            foam = max(foam,1.15*power*churn*churn*(3-2*churn)*fade**1.7*(.6+.4*min(1.,side/half)**2))
    for (a,b),edge in ((ISLE,lambda t: coast(t)[0]),(SKERRY,skerry_coast)):
        r = hypot(x-a,d-b)
        if .5 < r < 10:
            foam = max(foam,.36*exp(-((r-edge(atan2(d-b,x-a))-.05)/.13)**2))
    return min(1.45,1.55*foam), lift


def ashore(x, d):
    """Well behind a quay wall or under an islet, where no water shows."""
    a, t = cs*(x-origin[0])+sn*(d-origin[1]), cs*(d-origin[1])-sn*(x-origin[0])
    r = hypot(x-ISLE[0],d-ISLE[1])
    return (all(t > float(interp(a+k,*QUAYS))+1.1 for k in (-1.1,0.,1.1))
            or r < 9 and r < coast(atan2(d-ISLE[1],x-ISLE[0]))[0]-.8)


def harbour():
    """The swell on a grid that widens with the frame. Nothing is drawn under the town."""
    near, far, nx, ny = -76., 12., 250, 540
    points, white, dry = [], [], []
    for i in range(nx+1):
        for j in range(ny+1):
            d = near+(far-near)*j/ny
            k = lens.scale(d)
            x = lens.x+(i/nx-.5)*2.06*(24.6+.093*bd.focus*abs(1-lens.pivot*k/bd.focus))/k
            foam, lift = wash(x,d)
            shear = .54*cos(.68*x+.33*d)+.42*sin(.51*x-.43*d)
            gust = .68+.19*sin(.72*x+.6*d)+.13*sin(.33*x-.78*d)
            z = .016*sin(.39*x+1.64*d+shear)+.0085*sin(1.17*x-2.36*d+.81*sin(.48*d))
            z += gust*(.0062*sin(1.03*x+6.95*d+2*shear)+.0025*sin(2.41*x-13.7*d+cos(2*x)+shear))
            points.append(xyz(x,d,z+lift))
            white.append(foam)
            dry.append(ashore(x,d))
    n = ny+1
    faces = [(i*n+j,i*n+j+n,i*n+j+n+1,i*n+j+1) for i in range(nx) for j in range(ny)]
    water = mesh('Eteläsatama',points,[f for f in faces if not all(dry[v] for v in f)],'Fjord',True)
    water.data.attributes.new(name='Wash',type='FLOAT',domain='POINT').data.foreach_set('value',white)

    mat = material('Fjord')
    tree = mat.node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('0c304c'),color('2b6882')
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    g = bd._Graph(mat)
    g.set(g.bs.inputs['Metallic'],.273)
    # The fine ripples lie across the view.
    place = g.node('TexCoord').outputs['Object']
    turn = g.node('Mapping',place)
    turn.inputs['Rotation'].default_value = 0.,0.,yaw+.12
    g.set(tree.nodes['Vector Math'].inputs[0],turn.outputs[0])
    def grain(scale, stretch, lo, hi, a=0., b=1.):
        across = g.node('Mapping',place)
        across.inputs['Scale'].default_value = stretch
        across.inputs['Rotation'].default_value = 0.,0.,yaw
        spots = g.node('TexNoise',across.outputs[0],None,scale,3.).outputs[0]
        return g.node('MapRange',spots,lo,hi,a,b,interpolation_type='SMOOTHSTEP').outputs[0]
    # Long lanes of ruffled water between smoother ones.
    g.set(g.bs.inputs['Roughness'],grain(1.,(.05,.19,1.),.4,.66,.095,.19))
    foam = g.node('Attribute',attribute_name='Wash').outputs['Fac']
    foam = g.math('ADD',foam,grain(3.6,(.62,1.5,1.),.27,.73))
    cover = g.node('MapRange',foam,1.,1.42,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0]
    out = tree.nodes['Material Output'].inputs['Surface']
    spray = g.node('BsdfDiffuse',color('eaf4f2')).outputs[0]
    g.set(out,g.node('MixShader',cover,g.bs.outputs[0],spray).outputs[0])


pilot_quay = ((-25.012,-44.376),(-20.628,-34.782))


def shoreline():
    # +x runs along the market. On the west quay it runs inland.
    # The paving ends on a common world-depth line behind the last houses.
    # Leave a pedestrian strip between the curving tramway and the
    # harbour lamps. The rail bed used to cross the granite coping.
    route = [(-51.381,-56.646),(-32.169,-52.687),*pilot_quay,
             (-14.285,-27.51),(-10.852,-24.931),
             (-10.852,edge),(13.683,edge),(13.683,.447),(16.119,.447),
             (16.119,-12.813),(18.054,-14.797),(21.531,-15.544),
             (27.671,-19.715),(33.179,-25.639),(42.954,-28.701)]
    road = city.child(name='Road bed')
    wall = city.child(name='Eteläranta • dock')
    marks = city.child(name='Marble tiles • Kauppatori')
    rng = Random(514)
    for i,((x,d),(u,v)) in enumerate(zip(route,route[1:])):
        if x!=u:
            road.face([(x,d,quay),(u,v,quay),
                       (u,(13.3-origin[1]-u*sn)/cs,quay),
                       (x,(13.3-origin[1]-x*sn)/cs,quay)],'Cobble I')
        length = hypot(u-x,v-d)
        a = atan2(v-d,u-x)*180./pi
        face = wall.child(.5*(x+u),.5*(d+v),.0,a)
        face.box(.0,.03,.183,length+.114,.211,.856,'Granite embankment')
        face.box(.0,.032,.592+.004*(i%2),length+.127,.327,.094,'Pale courses')
        if i==6:
            continue
        n = max(2,round(length/1.301))
        if 1 <= i <= 4:
            # Two courses of pale setts follow the water, with staggered
            # joints on the inside course. The end piers cover the joins.
            band = marks.child(.5*(x+u),.5*(d+v),quay+.004+.003*(i%2),a)
            for row in (0,1):
                step = length/(2*n)
                for k in range(2*n+row):
                    left = max(0.,(k-.5*row)*step)
                    right = min(length,(k+1-.5*row)*step)
                    paver(band,(left+right-length)*.5,.319+row*.294,.0,
                          right-left-.016,.278,'Cobble II' if (k+row)%3 else 'Cobble III')
        for j in range(n):
            pos = (j+.5)*length/n-length*.5
            p = face.child(pos,.0)
            p.box(.0,-.097,.243,.136,.153,.631,'Oak')
            p.tube((.0,.0,.567),(.0,.0,.804),.037,'Cast iron',.06,n=6)
            if j%3==1 and 2<=i<=13:
                street_lamp(p.child(d=.347,z=quay),.947,False,j%2==1 and 3<i<13 and i not in (7,8) and (i,j)!=(9,1))
            elif rng.random()<.34:
                p.box(.0,-.197,.406,.163,.061,.057,'Tin')
            if rng.random()<.411 and 3<=i<=12:
                visitor(p.child(d=.749,z=quay,turn=rng.uniform(-163,158)),rng,.237)
    # Stone paving bands and radial fan around the plinth. All flush ornament
    # shares the ground lighting pass, independent of the boats and people.
    for i in range(36):
        x = -8.691+.496*i
        for j in range(12):
            d = -10.292+j*.499
            if abs(x)<4.224 and d>-6.726:
                continue
            paver(marks,x,d,quay+.004,.47,.474,
                  rng.choice(('Cobble I','Cobble I','Cobble II','Cobble III')))
    for i in range(18):
        paver(marks,-8.452+.994*i,-7.542,quay+.008,.039,5.761,'Pale courses')
    for j in range(6):
        paver(marks,.0,-10.062+1.004*j,quay+.009,17.761,.039,'Pale courses')
    for k in range(24):
        p = spoke(marks.child(-.767,-7.951),1.036,k*pi/12,quay+.014)
        paver(p,.0,.0,.0,.248,.107,'Granite' if k%2 else 'Pale courses')
    # Low bridge over the narrow entrance to the Katajanokka canal.
    p = wall.child(14.901,-6.231,quay)
    p.box(.0,.0,.0,2.614,1.396,.176,'Basalt')
    p.box(.0,.0,.097,2.773,1.423,.051,'Pavement')
    for s in (-1,1):
        rail(p.child(.0,.691*s,.134),2.676,.233,13,'Cast iron')
        for t in (-1,1):
            q = p.child(1.297*t,.713*s,.0)
            q.box(.0,.0,.131,.273,.231,.466,'Granite terrace')
            street_lamp(q.child(z=.339),.683,False,False)


def casement(f,w,h,glass,detail=True,dress='Limestone',sash='White lime'):
    """Deep painted sashes and a stone sill catching the afternoon light."""
    panel(f,.0,-.014,.5*h,w+.074,h+.067,dress)
    panel(f,.0,-.021,.5*h,w+.026,h+.029,'Shutter')
    panel(f,.0,-.024,.5*h,w,h,glass)
    panel(f,.0,-.031,.5*h,.017,h,sash)
    panel(f,.0,-.033,.706*h,w,.019,sash)
    if detail:
        f.box(.0,-.044,-.037,w+.109,.103,.047,dress)
        f.box(.0,-.036,h+.048,w+.092,.089,.051,dress)
        if h>.421:
            panel(f,.0,-.032,.319*h,w,.016,sash)


def senate_front(f,width,count,rng,central):
    bay = width/count
    for i in range(count):
        p = f.child((i-(count-1)*.5)*bay)
        if central and abs(i-count//2)<2:
            arch(p.child(d=-.034,z=.052),.314,.399,.166,.052,'Limestone',
                 'Walnut',n=6)
            panel(p,.0,-.053,.416,.256,.29,pane(rng,True))
            panel(p,.0,-.057,.289,.017,.432,'Walnut')
        else:
            casement(p.child(d=-.031,z=.226),.231,.301,pane(rng),False)
        casement(p.child(z=.981),.281,.647,pane(rng,central))
        casement(p.child(z=1.987),.267,.433,pane(rng))
        if i%2==0:
            p.prism([(-.211,1.674),(.211,1.674),(.0,1.787)],-.107,.113,'Limestone')
        if not i or i==count-1:
            p.box(bay*(-.37 if not i else .37),-.014,1.699,.116,.101,1.911,'Limestone')
            p.box(bay*(-.37 if not i else .37),-.023,2.461,.182,.139,.092,'White lime')
    for z in (.192,.329,.473,.604):
        panel(f,.0,-.043,z,width,.022,'Sandstone')
    if central:
        for j in range(4):
            f.box(.0,-.417+.042*j,.022+.061*j,3.16-.093*j,.87-.06*j,.066,'Pavement')
        f.box(.0,-.273,.51,2.986,.573,.579,'Sandstone')
        f.box(.0,-.326,.794,3.147,.687,.081,'Limestone')
        for i in (-1,0,1):
            arch(f.child(.744*i,-.567,.238),.491,.196,.231,.067,
                 'Limestone','Walnut',n=6)
            panel(f,.744*i,-.587,.422,.37,.202,panes[4])
            panel(f,.744*i,-.592,.399,.024,.279,'Oak')
        for j in range(6):
            corinthian(f.child((j-2.5)*.517,-.498,.834),1.69,.092,False)
        f.box(.0,-.287,2.581,3.081,.71,.147,'Limestone')
        f.box(.0,-.287,2.714,3.233,.809,.117,'White lime')
        tympanum(f.child(.0,-.684,2.787),3.311,.511,.821,False)
        for s in (-1,1):
            panel_roof = [(s*1.719,-.66,2.811),(s*1.719,.936,2.811),
                          (.0,.936,3.347),(.0,-.66,3.347)]
            f.face(panel_roof[::s],'Grey seams')
        f.light('Senate Square',(.0,-.961,.556),6.193,.79,'ffba58',(.0,-.183,2.222))


def senate():
    rng = Random(174)
    for side in (-1,1):
        # The university and government palace face one another across the square.
        w,b = (7.981,2.814) if side<0 else (8.073,3.043)
        p = city.child((8.986+b*.5)*side,-5.757,quay,-side*90.,name='Senate • pavilions')
        p.box(.0,.0,1.327,w,b,2.712,'Butter' if side<0 else 'Golden ochre')
        p.box(.0,.0,.389,w+.066,b+.066,.789,'Ochre wash')
        p.box(.0,.0,.107,w+.086,b+.086,.19,'Granite')
        for z,thick,projection,mat in (
                (.69,.086,.11,'Limestone'),(.797,.097,.147,'White lime'),
                (1.821,.039,.047,'Sandstone'),(2.57,.056,.087,'Limestone'),
                (2.637,.056,.116,'Cold lime'),(2.703,.084,.19,'White lime'),
                (2.751,.034,.22,'Grey seams')):
            p.box(.0,.0,z,w+projection,b+projection,thick,mat)
        palace = side>0
        hip(p.child(z=2.763),w+.217,b+.217,.601,'Tin sheet' if palace else 'Grey seams')
        for j in range(4):
            x = w*(-.378+.249*j)+rng.uniform(-.146,.146)
            d = .371 if j%2 else .114
            p.box(x,d,3.339,.229,.219,.499,'Tin sheet')
            p.box(x,d,3.624,.266,.263,.084,'Lead')
        senate_front(p.child(d=-b*.5),w,15,rng,True)
        senate_front(p.child(x=w*.5*side,turn=90.*side),b,5,rng,False)
        if side<0:
            senate_front(p.child(d=b*.5,turn=180.),w,15,rng,False)
        p.light('Corner light',(side*(w*.5+1.241),.0,.681),6.96,.73,
                'ffba67',(side*(w*.5),.0,2.316))
        for i in (-1,1):
            x = i*w*.344
            p.box(x,-.517,3.19,.463,.729,.361,'Grey seams')
            panel(p,x,-.891,3.233,.326,.243,'Zinc')
            panel(p,x,-.899,3.233,.275,.197,pane(rng))
            p.prism([(x-.286,3.331),(x+.286,3.331),(x,3.513)],-.961,.871,'Lead')


def bronze(f,h,pose):
    mat = 'Bronze figure'
    f.tube((.0,.0,.0),(.0,.0,h*.193),h*.173,mat,.113*h,n=6)
    f.tube((.0,.0,h*.061),(.0,.0,h*.567),h*.196,mat,.131*h,n=8)
    f.tube((.0,.0,h*.547),(.0,.0,h*.801),h*.127,mat,.172*h,n=6)
    f.lump(.0,-.012*h,.896*h,.122*h,.115*h,.151*h,mat,n=6)
    for side in (-1,1):
        lift = side==(1 if pose%2 else -1)
        f.line([(.133*h*side,.0,h*.741),(.228*h*side,-.063*h,.611*h),
                (.321*h*side,-.266*h,h*(.889 if lift else .426))],.059*h,mat,n=5)
        if lift and pose:
            f.tube((.321*h*side,-.266*h,.12*h),(.321*h*side,-.266*h,1.188*h),
                   .027*h,'Burnished bronze',n=4)
    if not pose:
        f.tube((.0,.0,h*.949),(.0,.0,h*1.024),.162*h,mat,n=7)


def memorials():
    p = city.child(-.767,-7.951,quay,name='Senate • Alexander II')
    for z,h,w,tone in ((.0,.06,1.197,'Basalt'),(.06,.077,1.117,'Mica'),
                       (.137,.057,1.024,'Porphyry'),(.19,.19,.93,'Granite'),
                       (.371,.043,.986,'Porphyry'),(.403,.119,.639,'Basalt'),
                       (.509,.481,.561,'Porphyry'),(.983,.042,.619,'Porphyry'),
                       (1.013,.051,.721,'Bronze figure')):
        p.box(.0,.0,z+.5*h,w,w,h,tone)
    for i in range(4):
        q = spoke(p,.367,i*pi/2,.372)
        q.box(.0,.0,.031,.317,.361,.099,'Porphyry')
        bronze(q.child(z=.076),.411,i+1)
        panel(q,.0,.084,.331,.307,.334,'Burnished bronze')
    bronze(p.child(z=1.061),.469,0)
    # The rose granite obelisk at the harbour and its double-headed eagle.
    p = city.child(3.939,-8.528,quay,name='Kauppatori • Keisarinnankivi')
    for i in range(3):
        p.box(.0,.0,.038+.074*i,.83-.117*i,.824-.117*i,.076,'Porphyry')
    p.box(.0,.0,.411,.493,.493,.397,'Mica')
    p.box(.0,.0,.603,.533,.533,.071,'Porphyry')
    panel(p,.0,-.257,.409,.297,.239,'Burnished bronze')
    profile(p,[(.604,.271),(.717,.238),(1.906,.139),(2.041,.037)],
            'Porphyry',4,pi/4)
    p.lump(.0,.0,2.079,.093,.092,.093,'Gold leaf',n=8)
    p.lump(.0,.0,2.179,.079,.064,.119,'Burnished bronze',n=8)
    for s in (-1,1):
        wing = [(.0,2.176),(.199,2.137),(.302,2.363),(.143,2.261),(.0,2.217)]
        p.prism([(x*s,z) for x,z in wing[::s]],-.029,.054,'Gilt')
        p.lump(.063*s,.0,2.303,.042,.041,.057,'Gilt',n=5)
        p.tube((s*.072,.0,2.316),(s*.134,.0,2.299),.036,'Gold leaf',.005,n=5)


def visitor(f,rng,h=.244,seated=False):
    h *= rng.uniform(.857,1.134)
    cloth = rng.choice(('Teal','Canary','Nordic blue','Scarlet','White paint',
                        'Emerald','Orange','Wool','Lapis','Seafoam','Black paint'))
    top = f.child(z=(-.193*h if seated else .0))
    for s in (-1,1):
        a = (.079*h*s,.0,.381*h)
        end = (.094*h*s,-.217*h,.193*h) if seated else (.093*h*s,.119*h*s,.0)
        top.tube(a,end,.068*h,'Lapis',.052*h,n=4)
        top.tube((.116*h*s,.0,.729*h),(.173*h*s,-.119*h,h*.41),.056*h,cloth,n=4)
    top.tube((.0,.0,.361*h),(.0,.0,.779*h),.147*h,cloth,.131*h,n=6)
    top.lump(.0,.0,.881*h,.114*h,.117*h,.153*h,'Skin',n=6,bands=2)
    hat = rng.choice(('Sail','Walnut','Walnut','Lapis','Mast','Black paint','Orange'))
    top.tube((.0,.0,.923*h),(.0,.0,1.027*h),.133*h,hat,.076*h,n=6)


def ensign(f,h,w):
    f.tube((.0,.0,.0),(.0,.0,h),.013,'Tin',.008,n=6)
    f.lump(.0,.0,h,.019,.019,.024,'Gold leaf',n=5,bands=2)
    def cloth(i,j):
        u,v = i/18.,j/11.
        return f.p(u*w,w*u*(.141*sin(7.319*u+.639*v)-.071*u),
                   h-.036-w*(11./18.*(1.-v)+.077*u*u-.083*u*sin(6.312*u)))
    obj = grid_mesh('Siniristilippu',18,11,cloth,['White paint','Nordic blue'])
    for k,p in enumerate(obj.data.polygons):
        p.material_index = int(5<=k//11<8 or 4<=k%11<7)
    obj['breeze'] = 1.


def hull(f,length,beam,paint,stripe,sheer=1.,transom=False,trim='Varnish',deck='Deck'):
    """Swept hull. The short straight transom belongs to the passenger boats."""
    sections = [(-.491,.766 if transom else .271,.966),(-.412,.91 if transom else .619,.871),
                (-.231,.989,.811),(-.043,1.,.771),(.164,.921,.814),(.348,.691,.961),
                (.459,.253,1.129),(.512,.013,1.343)]
    last = None
    for u,b,h in sections:
        r = beam*.5*b
        top = h*sheer*length*.143
        rails = [(u-.028*abs(u),.0,-.111*length),(u*.974,.691,-.039*length),
                 (u*.981,.867,.013*length),(u*.998,.966,.429*top),(u,1.,.571*top),
                 (u,1.034,.931*top),(u,1.061,top),(u,.926,top),(u,.867,.793*top)]
        points = [[(x*length,s*r*w,z) for x,w,z in rails] for s in (-1,1)]
        if last is not None:
            for k,side in enumerate(points):
                for j,tone in enumerate(('Hull red','Waterline',paint,stripe,paint,
                                         trim,trim,trim)):
                    face = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(face[::-1] if k else face,tone)
            f.face([last[0][-1],points[0][-1],points[1][-1],last[1][-1]],deck)
        if u in (-.491,.512):
            end = points[0]+list(reversed(points[1][1:]))
            f.face(end if u==-.491 else end[::-1],paint)
        last = points


def lifering(f,r):
    for j in range(12):
        a,b = j*pi/6.,(j+1)*pi/6.
        f.beam((r*cos(a),.0,r*sin(a)),(r*cos(b),.0,r*sin(b)),r*.41,r*.343,
               'Orange' if j%3 else 'White paint')


def rail(f,w,h,n,mat='White paint',wood=False):
    for j in range(n+1):
        f.box((j/n-.5)*w,.0,h*.5,.016,.016,h,mat)
    for z in (.573*h,h):
        f.box(.0,.0,z,w+.023,.019,.021,'Varnish' if wood and z==h else mat)


def suomenlinna():
    """Harbour ferry with glazed lower saloon and an open observation deck aft."""
    ship = city.child(.781,-12.643,.0,8.4,name='Suomenlinna • ferry')
    rng = Random(1724)
    f = ship.child(turn=180.)
    hull(f,4.476,1.159,'Black paint','White paint',.784,True)
    f.box(-.211,.0,.423,3.603,.993,.281,'White paint')
    f.box(-.167,.0,.732,3.521,.931,.447,'White paint')
    f.box(-.217,.0,.479,3.554,1.021,.036,'Black paint')
    f.box(-.227,.0,.974,3.799,1.064,.106,'White paint')
    f.box(-.234,.0,1.02,3.821,1.079,.026,'Nordic blue')
    f.box(.083,.0,1.223,2.283,.804,.374,'White paint')
    f.box(.183,.0,1.429,2.367,.906,.083,'White paint')
    f.box(.641,.0,1.616,1.003,.691,.353,'White paint')
    f.box(.621,.0,1.829,1.116,.779,.061,'White paint')
    f.box(.633,.0,1.864,1.069,.756,.019,'Nordic blue')
    for s in (-1,1):
        side = f.child(turn=90.*(s+1))
        for j in range(12):
            x = (-1.789+.283*j)*-s
            panel(side,x,-.476,.742,.229,.269,'Smoke glass')
            panel(side,x,-.484,.738,.191,.224,
                  'Smoke glass' if j%4==0 else 'Boat windows')
            panel(side,x,-.491,.781,.213,.019,'Tin')
        for j in range(6):
            x = (-.877+.326*j)*-s
            panel(side,x,-.413,1.253,.256,.201,'Smoke glass')
            panel(side,x,-.422,1.251,.207,.159,'Boat windows' if j%2 else 'Smoke glass')
        for j in range(3):
            x = (.354+j*.291)*-s
            panel(side,x,-.354,1.667,.242,.161,'Smoke glass')
            if j==1:
                panel(side,x,-.36,1.67,.217,.143,'Boat windows')
        rail(side.child(.784*s,-.479,1.029),2.413,.206,11,wood=True)
        rail(side.child(-.643*s,-.414,1.471),1.316,.162,6)
        rail(side.child(.456*s,-.422,1.476),.833,.159,4)
        for x in (-1.837,-.96,.486,1.421):
            side.tube((-s*x,-.524,.367),(-s*x,-.524,.551),.043,'Tar',n=6)
        for x in (-1.536,-.137):
            lifering(side.child(-s*x,-.513,1.149),.076)
        side.lump(-s*1.181,-.429,1.504,.033,.038,.033,
                  'Signal green' if s<0 else 'Signal red',n=6)
        for j in range(3):
            f.lump(-.211-j*.231,s*.239,1.527,.114,.087,.087,'Orange',n=7)
    front = f.child(turn=90.)
    for x in (-1,0,1):
        panel(front,x*.219,-1.146,1.672,.173,.173,
              'Boat windows' if x==0 else 'Smoke glass')
        panel(front,x*.251,-1.237,1.25,.191,.207,'Boat windows')
        panel(front,x*.269,-1.617,.756,.179,.209,'Smoke glass')
    rail(f.child(-1.991,.0,1.029,-90.),.919,.211,5,wood=True)
    for k in range(4):
        visitor(f.child(-1.779+.161*k,rng.uniform(-.349,.314),1.037,rng.uniform(-78,90)),rng)
    # Air intakes, exhaust, radar bar and the short stern staff.
    f.tube((-.869,.0,1.421),(-.923,.0,1.991),.142,'Nordic blue',.121,n=12)
    f.tube((-.896,.0,1.777),(-.908,.0,1.856),.139,'White paint',n=12)
    f.tube((-.923,.0,1.941),(-.923,.0,2.034),.126,'Black paint',n=12)
    f.tube((.491,.0,1.819),(.41,.0,2.301),.026,'White paint',.012,n=6)
    f.box(.444,.0,2.144,.046,.37,.043,'White paint')
    f.line([(.481,.0,1.91),(.709,.0,2.051),(.79,.0,2.051)],.012,'Tin',n=4)
    f.lump(.41,.0,2.313,.036,.036,.039,'Lamp glass',n=6)
    ensign(ship.child(1.987,.0,1.109,-21.),.871,.457)
    f.light('Wheelhouse',(1.393,.0,1.596),2.136,.31,'ffb359')
    # Broken curls of foam draw the eye back to the market.
    for s in (-1,1):
        for j in range(63 if s<0 else 27):
            x = rng.uniform(-1.876,2.074)
            d = (.126+.524*min(1.,(2.187-x)*.791)+.044*(2.-x))
            d = s*(d+rng.uniform(-.046,.081))
            scale = rng.uniform(.037,.241)
            curl = [(x-scale,d+s*.014,.026),(x,d+s*.027,.037),
                    (x+scale,d-s*.063,.028),(x,d-s*.037,.041)]
            f.face(curl[::-s],'Sail')


def street_lamp(f,h=1.111,twin=False,light=True):
    mat = 'Cast iron'
    profile(f,[(.0,.069),(.041,.069),(.064,.051),(.179,.047),(.217,.033),
               (.284,.034),(.314,.021),(h-.091,.016),(h,.023)],mat,7)
    for s in ((-1,0,1) if twin else (0,)):
        if s:
            f.line([(.0,.0,h-.307),(.143*s,.0,h-.227),(.174*s,.0,h-.116)],
                   .016,mat,n=5)
            f.tube((.0,.0,h-.169),(.173*s,.0,h-.19),.012,'Gilt',n=4)
        cap = f.child(.174*s,.0,h-.136*abs(s))
        cap.tube((.0,.0,-.014),(.0,.0,.044),.024,mat,.057,n=6)
        cap.tube((.0,.0,.041),(.0,.0,.196),.05,'Lamp glass',.078,n=6)
        cap.tube((.0,.0,.187),(.0,.0,.241),.101,mat,.024,n=6)
        cap.lump(.0,.0,.251,.017,.017,.029,'Gilt',n=5,bands=2)
    if light:
        f.light('Satamatori',(.0,.0,h+.031),4.997 if twin else 2.634,.243,'ffab51')


def stall(f,w,b,h,tone,rng,goods,lit):
    for s in (-1,1):
        for t in (-1,1):
            f.box(s*w*.436,t*b*.436,h*.5,.021,.024,h,'Oak')
        f.box(.0,s*b*.437,h-.013,w*.903,.036,.042,'Walnut')
        f.box(.413*s*w,-.369*b,h-.089,.031,.041,.09,'Lamp glass')
        f.box(.418*s*w,-.327*b,.131,.021,.123,.254,'Oak')
    # Pagoda roofs and scalloped skirts on the orange awnings.
    hip(f.child(z=h),w,b,.311,tone,inset=.41*w)
    for j in range(4):
        width,depth = (w,b) if j%2==0 else (b,w)
        p = spoke(f,.5*depth,j*pi/2,h)
        n = 11 if j%2==0 else 9
        for i in range(n):
            tile = width/n
            x = (i-(n-1)*.5)*tile
            color0 = 'Sail' if i%2 and goods==3 else tone
            p.face([(x+dx*tile,.0,z) for dx,z in
                    ((-.5,-.061),(-.29,-.097),(.28,-.097),(.5,-.061),(.5,.0),(-.5,.0))],
                   color0)
        p.tube((-width*.499,.0,-.003),(.0,.5*depth,.313),.009,
               'Canary' if goods==0 else 'Canvas',n=4)
    f.box(.0,-.314*b,.213,w*.897,.233,.057,'Pier planks')
    f.box(.0,-.217*b,.107,w*.846,.287,.209,tone)
    f.box(.0,.437*b,.213,w*.883,.03,.427,tone)
    for j in range(5):
        x = (j-2)*.167*w
        f.box(x,-.326*b,.264,.15*w,.183,.053,'Mast')
        kinds = (('Berries','Lilac','Berries','Scarlet','Canary'),
                 ('Tin','Zinc','White paint','Tin','Smoke glass'),
                 ('Sail','Rose','Wool','Lemon','Teal'),
                 ('Canary','Carnation','Lilac','Berries','Carnation'))
        for k in range(4):
            xx = x+rng.uniform(-.046,.046)
            d = -.326*b+rng.uniform(-.054,.061)
            if goods==3:
                f.tube((x,-.326*b,.27),(xx,d,.417),.012,'Emerald',n=4)
                f.lump(xx,d,.421,.043,.041,.047,kinds[goods][j],rng,n=5,bands=2)
            elif goods==1:
                f.lump(xx,d,.296,.023,.089,.026,kinds[goods][j],n=5,bands=2)
            else:
                f.lump(xx,d,.317,.04,.039,.034,kinds[goods][j],rng,n=5,bands=2)
    visitor(f.child(rng.uniform(-.29,.29),.026,.0),rng,.274)
    if lit:
        f.light('Kauppatori',(.0,-.451,h-.158),2.733,.194,'ffce78')


def market():
    f = city.child(z=quay,name='Kauppatori • orange tents')
    rng = Random(713)
    plan = [
        (-7.839,-8.947,1.26,.967,10.,3),(-6.349,-9.227,1.373,1.084,1.,1),
        (-4.948,-9.166,1.28,.947,-2.,0),(-3.147,-9.053,1.354,.941,3.,2),
        (-2.387,-8.017,1.334,.917,-8.,0),(-4.739,-7.713,1.134,.929,14.,1),
        (-6.118,-7.697,1.146,.886,-7.,2),(-7.571,-7.711,1.1,.91,8.,3),
        (1.317,-9.028,1.237,.893,-6.,2),(2.684,-9.027,1.236,.994,1.,0),
        (2.129,-7.638,1.391,.901,7.,1),(5.053,-8.981,1.199,.861,-4.,0),
        (6.334,-9.014,1.227,.926,2.,1),(7.791,-8.667,1.343,.963,-6.,3),
        (5.456,-7.549,1.157,.926,13.,2),(6.817,-7.598,1.194,.891,7.,0)]
    for j,(x,d,w,b,turn,goods) in enumerate(plan):
        stall(f.child(x,d,.0,turn),w,b,rng.uniform(.573,.687),
              'Orange' if j%3 else 'Tangerine',rng,goods,j%3!=1)
    crowd = f.child(name='Kauppatori • morning trade')
    for j in range(26):
        x = -8.227+.64*j+rng.uniform(-.17,.17)
        for i in range(rng.randint(1,3)):
            visitor(crowd.child(x+.146*i,rng.uniform(-10.229,-9.844),.0,rng.uniform(-179,179)),
                    rng,.253)
    for x,d in ((-.041,-7.973),(-1.651,-7.62),(-2.981,-7.311),
                (.311,-7.344),(3.841,-7.38),(3.626,-9.127),(1.036,-8.061),
                (-1.673,-9.037),(-.164,-8.871),(-5.283,-6.714),
                (4.871,-6.52),(6.337,-6.249),(-6.119,-6.481)):
        for k in range(rng.randint(1,3)):
            visitor(crowd.child(x+.147*k,d+rng.uniform(-.101,.101),.0,rng.uniform(-178,178)),rng)
    for x,i in ((-3.33,12),(-2.834,32),(-2.632,32),(-1.759,19),(-1.57,21),
                (-2.511,6),(-.43,7),(-.241,7),(-.111,7),(.083,8),(1.136,42),
                (1.24,37),(1.413,37),(1.987,11),(2.249,16),(2.741,24),(3.449,33)):
        visitor(crowd.child(x,-6.883+(i+.5)*.056,(steps-quay)*(i+1)/46.,
                            rng.choice((-27.,194.,36.,8.))),rng,.243,i in (7,32,37))
    for x in (-3.697,-2.687,-.79,.271,1.341,2.82):
        visitor(crowd.child(x,-4.184,steps-quay+.037,rng.uniform(-161,161)),rng)
    lights = f.child(name='Kauppatori • gas lights')
    for s in (-1,1):
        for d in (-7.247,-4.67):
            street_lamp(lights.child(s*4.391,d),1.341,True)
        street_lamp(lights.child(s*4.339,-4.311,steps-quay+.247),1.174,True)
        street_lamp(lights.child(s*8.729,-8.221),1.167)
    for x in (-9.413,-6.911,-3.789,-1.906,.437,2.936,5.687,8.231,10.479,12.851):
        street_lamp(lights.child(x,-10.361),.916,False,x not in (-9.413,.437,10.479))
    for i in range(27):
        x = -10.436+i*.914
        p = lights.child(x,edge+.031)
        p.box(.0,.0,.041,.196,.194,.076,'Tar')
        p.tube((.0,.0,.04),(.0,.0,.197),.05,'Cast iron',.072,n=6)
        p.tube((-.104,.0,.164),(.104,.0,.164),.043,'Cast iron',n=6)
        p.box(.0,-.147,-.234,.17,.106,.501,'Oak')
        for j in range(2):
            p.box(.0,-.213,-.074-.31*j,.177,.037,.042,'Cast iron')
        if i%4==1:
            lifering(p.child(-.311,-.161,-.259),.126)


def schooner(f,length,paint,rng,berth):
    """Gaff schooner at her berth. Furled canvas, shrouds, ratlines and lanterns."""
    l = length
    hull(f,l,.224*l,paint,'Sail',.864,True)
    for s in (-1,1):
        side = f.child(turn=90.*(s+1))
        for j in range(10):
            u = -.348+j*.067
            d = -.114*l*(1.-1.286*abs(u+.061)**2)
            x = -s*u*l
            side.tube((x,d+.017,.077*l),(x,d-.021,.077*l),.009*l,'Gilt',n=7)
            side.tube((x,d-.022,.077*l),(x,d-.026,.077*l),.0068*l,'Lapis',n=7)
            upper = .106*l+.117*l*(u+.074)**2
            side.box(x,d,upper+.013*l,.016,.016,.049*l,'Oak')
        side.line([(-s*u*l,-.114*l*(1.-1.286*abs(u+.061)**2),
                    .143*l+.117*l*(u+.074)**2) for u in (-.348,-.241,.0,.111,.254)],
                  .013,'Mast',n=4)
        for i in range(3):
            u = -.303+.237*i
            x = -s*u*l
            d = -.119*l*(1.-1.286*abs(u+.051)**2)
            side.tube((x,d,.124*l),(x,d-.027,.051*l),.031,'Cord',.054,n=6)
    for j in range(2):
        x = (-.286+.397*j)*l
        f.box(x,.0,.119*l,.171*l,.136*l,.076*l,'Varnish')
        f.box(x,.0,.163*l,.189*l,.151*l,.017*l,'Canvas')
        for s in (-1,1):
            p = f.child(x,s*.071*l,.117*l,turn=90.*(s+1))
            for k in (-1,0,1):
                panel(p,k*.051*l,-.013,.013*l,.034*l,.031*l,'Boat windows')
    # Bowsprit extends to port of the ferry berth. Mast heights differ.
    spread = ((-.114,.971,.263),(.197,.859,.214))
    f.tube((.341*l,.0,.123*l),(.671*l,.0,.193*l),.042,'Mast',.026,n=7)
    for i,(u,height,boom) in enumerate(spread):
        p = f.child(u*l,.0,.0)
        z = height*l
        p.tube((.0,.0,.059*l),(.0,.0,z),.049,'Mast',.027,n=8)
        for h in (.706,.761,.984):
            p.tube((.0,.0,h*z),(.0,.0,h*z+.066),.058,'Tar',n=6)
        p.box(.0,.0,.714*z,.093,.156*l,.068,'Varnish')
        p.tube((.0,.0,.211*l),(-boom*l,.0,.239*l),.032,'Varnish',n=6)
        p.tube((.0,.0,.227*l),(-boom*l,.0,.252*l),.046,'Sail',.084,n=8)
        for j in range(9):
            k = (j+.5)/9.
            p.tube((-boom*k*l,.0,l*(.227+.025*k)),(-boom*(k+.037)*l,.0,l*(.227+.025*k)),
                   .053+.044*k,'Cord',n=6)
        p.tube((.0,.0,z*.653),(-boom*.829*l,.0,z*.799),.026,'Mast',n=7)
        p.line([(-boom*l,.0,.231*l),(-boom*.726*l,.0,.407*l),
                (-boom*l*.831,.0,.799*z),(.0,.0,z*.891)],.007,'Cord',n=4)
        for s in (-1,1):
            # The four lower stays share one upper shroud above the crosstrees.
            spreader = (.0,.073*l*s,.714*z)
            p.tube((.0,.0,z*.948),spreader,.006,'Tar',n=4)
            for j in range(4):
                end = ((j-1.5)*.037*l,s*(.109-.018*i)*l,.087*l)
                p.tube(spreader,end,.006,'Tar',n=4)
            for j in range(13):
                t = .077+j*.067
                d = s*l*((.109-.018*i)*(1.-t)+.073*t)
                h = .087*l*(1.-t)+t*.714*z
                b = .061*l*(1.-t)
                p.tube((-b,d,h),(b,d,h),.0043,'Tar',n=4)
            p.lump(.0,s*.066*l,.729*z,.027,.027,.029,'Lamp glass',n=6)
        p.lump(.0,.0,z,.043,.043,.053,'Gilt',n=6)
    for k in range(3):
        f.tube((.671*l,.0,.192*l),(.197*l,.0,(.837-.126*k)*l),.008,'Cord',n=4)
    f.line([(-.476*l,.0,.11*l),(-.114*l,.0,.947*l),(.197*l,.0,.837*l)],
           .008,'Cord',n=4)
    f.line([(-.456*l,.0,.12*l),(-.114*l,.0,.759*l),(.197*l,.0,.689*l)],
           .007,'Cord',n=4)
    for i in range(17):
        d = .019*l
        t = i/16
        h = (.178+.031*t-.027*sin(t*pi))*l
        if i%2:
            f.lump((t-.5)*.677*l,d,h,.021,.021,.029,'Lamp glass',n=5,bands=2)
        if i:
            f.tube(last,((t-.5)*.677*l,d,h),.006,'Cord',n=4)
        last = ((t-.5)*.677*l,d,h)
    ensign(f.child(-.477*l,.0,.108*l,149.),.231*l,.113*l)
    f.light('Deck lantern',(-.104*l,.0,.201*l),2.334,.324,'ffb864')
    for j in (-1,1):
        f.line([(.352*l*j,-.066*l,.121*l),(.41*l*j,-.15*l,.091*l),
                (.487*l*j,-berth,quay+.037)],.014,'Cord',n=5)
    for u in (-.181,-.063,.049,.236):
        visitor(f.child(u*l,.051*l,.092*l,rng.uniform(-173,187)),rng,.207)


def skiff(f,l,tone,rng,cabin=False):
    hull(f,l,.317*l,tone,'Sail',.921,True)
    for j in (-1,0,1):
        f.box(.209*j*l,.0,.103*l,.059*l,.211*l,.016*l,'Pier planks')
    if cabin:
        f.box(-.096*l,.0,.154*l,.473*l,.229*l,.149*l,'White paint')
        f.box(-.147*l,.0,.266*l,.281*l,.18*l,.119*l,tone)
        f.box(-.146*l,.0,.336*l,.333*l,.214*l,.031*l,'White paint')
        for s in (-1,1):
            p = f.child(-.147*l,s*.091*l,.267*l,turn=90.*(s+1))
            for j in (-1,0,1):
                panel(p,j*.086*l,-.009,.0,.064*l,.081*l,
                      'Boat windows' if j%2 else 'Smoke glass')
            lifering(p.child(.063*l,-.036*l,-.092*l),.024*l)
        for j in (-1,1):
            panel(f.child(.003*l,.0,.266*l,turn=90.),j*.044*l,-.013,.0,.067*l,.069*l,
                  'Boat windows')
        f.tube((-.091*l,.0,.341*l),(-.119*l,.0,.543*l),.018,'Tin',.011,n=6)
        f.lump(-.119*l,.0,.543*l,.033,.033,.037,'Lamp glass',n=5)
        ensign(f.child(-.417*l,.0,.104*l,174.),.249*l,.127*l)
        visitor(f.child(.18*l,.0,.119*l,-39.),rng,.229)
    else:
        for j in range(2):
            visitor(f.child((-.201+.202*j)*l,.0,.099*l,93.),rng,.217,True)
        f.tube((-.23*l,-.216*l,.017),(-.059*l,.171*l,.261*l),.017,'Mast',n=5)
        f.lump(-.223*l,-.199*l,.061,.071,.149,.024,'Oak',n=5)
        f.box(-.476*l,.0,.121*l,.076*l,.079*l,.086*l,'Tar')


def cutter(f,l):
    hull(f,l,.281*l,'White paint','Nordic blue',.717,True)
    f.box(-.034*l,.0,.094*l,.413*l,.194*l,.074*l,'White paint')
    f.box(-.047*l,.0,.143*l,.266*l,.16*l,.044*l,'Smoke glass')
    f.box(-.059*l,.0,.173*l,.282*l,.179*l,.024*l,'White paint')
    f.tube((.086*l,.0,.089*l),(.086*l,.0,1.217*l),.027,'Tin',.011,n=6)
    f.tube((.086*l,.0,.247*l),(-.377*l,.0,.271*l),.024,'Tin',n=6)
    f.line([(.493*l,.0,.103*l),(.086*l,.0,1.183*l),(-.481*l,.0,.114*l)],.006,'Cord',n=4)
    for s in (-1,1):
        f.tube((.086*l,.0,.813*l),(.0,s*.131*l,.087*l),.006,'Cord',n=4)
    # Two curved cloths cut as panels with a narrow blue foot stripe.
    for start,end,foot,head in ((-.371,.071,.264,1.143),(.103,.471,.146,1.129)):
        for i in range(6):
            for j in range(7):
                def cloth(a,b):
                    u,v = a/6.,b/7.
                    x = (1.-v)*(start+(end-start)*u)+.086*v
                    d = -.084*sin(u*pi)*(1.-v)-.023*sin(v*pi)
                    z = (1.-v)*(foot-.029*u)+v*head
                    return (x*l,d*l,z*l)
                pts = [cloth(i,j),cloth(i+1,j),cloth(i+1,j+1)]
                if j<6:
                    pts.append(cloth(i,j+1))
                f.face(pts,'Nordic blue' if not j and start<.0 else 'Sail')
    f.lump(.086*l,.0,1.217*l,.031,.031,.033,'Signal red',n=6)


def marina():
    rng = Random(1727)
    g = city.child(name='Eteläsatama • old schooners')
    schooner(g.child(7.843,-11.871,.0,180.),5.786,'Black paint',rng,1.171)
    schooner(g.child(23.936,-18.824,.0,145.61),4.721,'Hull red',rng,1.387)
    fleet = city.child(name='Eteläsatama • fishing boats')
    # Berth the pilot launch stern-to between two of the quay bollards.
    (x,d),(u,v) = pilot_quay
    heading = atan2(v-d,u-x)-pi/2
    spacing = hypot(u-x,v-d)/round(hypot(u-x,v-d)/1.301)
    berth = 1.933
    px = x-3*spacing*sin(heading)+berth*cos(heading)
    pd = d+3*spacing*cos(heading)+berth*sin(heading)
    launch = fleet.child(px,pd,.0,heading*180./pi)
    for side in (-1,1):
        launch.tube((-1.439,side*.337,.364),(-1.439,side*.337,.424),.021,'Tin',n=6)
        launch.line([(-1.439,side*.337,.409),(-1.684,side*.437,.487),
                     (-berth,side*spacing*.5,.763)],.013,'Cord',n=5)
    for x,d,turn,length,tone,cabin in (
            (-8.413,-11.711,8.,2.666,'Teal',True),
            (-5.239,-11.487,-4.,1.626,'Canary',False),
            (-9.953,-15.416,91.,2.997,'Hull red',True),
            (-8.314,-17.421,-2.,1.917,'Teal',False),
            (-8.249,-19.643,-6.,2.564,'White paint',True),
            (-9.958,-22.364,-88.,2.81,'Nordic blue',True),
            (-1.725,-23.79,-69.,2.263,'Orange',True),
            (px,pd,heading*180./pi,3.011,'Emerald',True),
            (12.729,-11.883,178.,2.697,'Hull red',True),
            (17.89,-16.343,-13.,1.849,'Orange',False),
            (23.496,-21.618,-48.,1.976,'Emerald',False)):
        skiff(fleet.child(x,d,.0,turn),length,tone,rng,cabin)
    cutter(fleet.child(10.197,-20.349,.0,-41.),3.381)
    cutter(fleet.child(-13.716,-30.619,.0,43.),2.449)
    for x,d,night in ((-6.114,-14.993,True),(-8.227,-23.06,False),(-5.609,-29.173,False),
                      (-1.938,-27.189,True),(4.746,-19.379,False),(9.381,-15.037,True),
                      (18.59,-22.463,False),(-6.212,-37.69,False)):
        buoy = fleet.child(x,d)
        buoy.tube((.0,.0,-.071),(.0,.0,.142),.123,'Orange',.097,n=8)
        buoy.tube((.0,.0,.142),(.0,.0,.183),.099,'White paint',.066,n=8)
        buoy.tube((.0,.0,.174),(.0,.0,.314),.046,'Scarlet',.036,n=6)
        buoy.lump(.0,.0,.321,.043,.043,.043,'Signal red' if night else 'Orange',n=6)
    pier = fleet.child(-8.877,-18.466,.0,.0)
    pier.box(.0,.0,.237,4.049,.921,.163,'Oak')
    for i in range(41):
        pier.box((i-20)*.097,.0,.339,.093,.942,.071,'Pier planks')
    for s in (-1,1):
        for j in range(5):
            pole = pier.child((j-2)*.944,.479*s)
            pole.tube((.0,.0,-.136),(.0,.0,.563),.046,'Walnut',n=6)
            pole.tube((.0,.0,.537),(.0,.0,.581),.051,'White paint',n=6)
    street_lamp(pier.child(1.811,-.227,.349),.813)
    for i in range(5):
        visitor(pier.child(rng.uniform(-1.611,1.491),rng.uniform(-.271,.271),
                           .372,rng.uniform(-178,174)),rng)


def linden(f,h,r,rng,close=False):
    street_linden(f,h,r,rng,close,name='Helsinki')


def parish():
    rng = Random(2374)
    trees = city.child(z=quay,name='Senate • linden trunks')
    for side in (-1,1):
        for x,d,h,r in ((5.234,-5.937,1.557,.549),(7.384,-5.284,2.104,.747),
                        (7.487,-6.564,1.654,.576),(8.495,-7.697,1.243,.417)):
            linden(trees.child(side*x,d),h,r,rng,True)
        for j in range(5):
            x = (7.329 if j%2 else 6.321)+rng.uniform(-.181,.286)
            d = -.679+j*1.277
            linden(trees.child(x*side,d,steps-quay),rng.uniform(1.31,2.553),
                   rng.uniform(.642,.937),rng,j<3)
        for x,d in ((10.611,-10.174),(11.924,-10.12),(12.973,-9.781)):
            if side<0 and x>11.:
                continue
            linden(trees.child(x*side,d),1.869,.641,rng,True)


def onion(f,r,golden=True):
    levels = [(0.,.794),(.271,.76),(.401,.931),(.694,1.),(.976,.881),
              (1.249,.586),(1.491,.243),(1.693,.117)]
    profile(f,[(r*z,r*b) for z,b in levels],'Gold leaf' if golden else 'Copper roof',16)
    f.tube((.0,.0,1.527*r),(.0,.0,3.054*r),.062*r,'Gilt',n=6)
    for z,w in ((2.693,.434),(2.351,.819)):
        f.box(.0,.0,z*r,w*r,.147*r,.119*r,'Gold leaf')
    f.beam((-.274*r,.0,2.073*r),(.274*r,.0,1.891*r),.091*r,.119*r,'Gold leaf')


def tent_roof(f,r,h,n=8):
    profile(f,[(.0,r),(.097*h,.847*r),(.611*h,.361*r),(h,.181*r)],
            'Green copper',n,pi/n)
    for j in range(n):
        a = pi*(2*j+1)/n
        f.line([radial(r,a),radial(.847*r,a,.107*h),
                radial(.361*r,a,.611*h),radial(.181*r,a,h)],.012,'Copper seam',n=4)


def brick_gable(f):
    tone = 'Katajanokka brick'
    f.box(.0,.183,1.111,1.856,.713,2.176,tone)
    f.box(.0,.147,.131,1.944,.921,.267,'Granite')
    f.prism([(-.951,2.189),(.951,2.189),(.0,2.91)],-.173,.896,tone)
    a = f.child(d=-.179)
    for j in (-1,0,1):
        top = 1.721 if j else 2.111
        glass = panes[2] if j else panes[3]
        for z,h in ((.331,.327),(.993,top-.991)):
            p = a.child(.422*j,.0,z)
            arch(p,.24,h,.171,.057,'Sandstone',glass,n=6,pointed=True)
            panel(p,.0,-.034,.449*h,.026,1.226*h,'Walnut')
            panel(p,.0,-.036,.731*h,.243,.021,'Walnut')
            panel(p,.0,-.035,.316*h,.243,.019,'Walnut')
            p.box(.0,-.046,.0,.332,.116,.061,'Maroon')
    for z in (.251,.919):
        a.box(.0,-.023,z,1.837,.11,.059,'Clay')
        a.box(.0,-.013,z+.061,1.726,.064,.039,'Maroon')
    for side in (-1,1):
        a.beam((.945*side,-.063,2.157),(.0,-.063,2.911),.071,.138,'Maroon')
        a.beam((.943*side,-.074,2.186),(.0,-.074,2.949),.053,.154,'Copper roof')
        a.beam((.674*side,-.017,2.224),(.0,-.017,2.751),.044,.113,'Clay')
        p = a.child(.847*side)
        p.box(.0,.026,1.091,.217,.254,2.199,tone)
        p.box(.0,.0,2.171,.327,.311,.139,'Maroon')
        p.box(.0,.0,1.927,.257,.289,.063,'Sandstone')
        rise = p.child(z=2.239)
        tent_roof(rise,.237,.476,4)
        onion(rise.child(z=.434),.079)
    hip(f.child(d=.539,z=2.187,turn=90.),1.661,1.934,.727,'Green copper',.073)


def brick_turret(f,bell):
    tone = 'Katajanokka brick'
    r = .536 if bell else .314
    n = 8 if bell else 6
    h = 2.594 if bell else 2.229
    profile(f,[(.0,r*1.183),(.231,r*1.186),(.279,r),(h-.921,r),
               (h-.846,r*1.071),(h-.771,r),(h-.119,r),(h,r*1.136)],tone,n,pi/n)
    for z in (.234,h-.837,h-.09):
        profile(f,[(z-.029,r*1.173),(z+.029,r*1.173)],'Clay',n,pi/n)
    for j in range(n):
        p = spoke(f,r*cos(pi/n),j*2*pi/n,h-.716)
        arch(p,.393*r,.394,.167,.036,'Maroon',
             'Arch shade' if bell else panes[3],n=6,pointed=True)
        if bell:
            p.tube((.0,-.014,.426),(.0,-.014,.186),.046,'Burnished bronze',.099,n=8)
            p.box(.174,.0,.293,.079,.093,.649,'Market brick')
            arch(p.child(z=-1.173),.216,.621,.156,.034,'Sandstone',panes[2],n=6)
            panel(p,.0,-.024,-.821,.024,.703,'Walnut')
    tent_roof(f.child(z=h),r*1.311,.661 if bell else .471,n)
    onion(f.child(z=h+(.609 if bell else .449)),.159 if bell else .107)


def uspenski():
    """A second skyline to discover on the east bank, over the sailing ships."""
    rng = Random(1868)
    x,d,z = 20.191,-7.697,2.451
    g = city.child(x,d,z,name='Katajanokka • granite outcrop')
    h = z-quay
    # Irregular granite shelf with fissured boulders and patches of moss.
    n = 43
    pts,tris = [],[]
    for i in range(n):
        a = i*2*pi/n
        r = 1.+.063*sin(5.*a)+.034*cos(8.*a)+rng.uniform(-.023,.021)
        for b,elev in ((3.443,-h-.173),(3.296,-h+.297),(2.926,-.691),
                       (2.689,-.126),(2.581,-.037)):
            px,pd = sin(a)*r*b,-cos(a)*r*b*1.054
            pts.append((px,pd,elev+rng.uniform(-.153,.146) if b>2.59 else elev))
        for j in range(4):
            k,m = 5*i+j,5*((i+1)%n)+j
            tris.extend(((k,m,m+1),(k,m+1,k+1)))
    g.shape(pts,tris,'Granite')
    g.face([pts[i*5+4] for i in range(n)],'Moss')
    for i in range(126):
        a = rng.uniform(-pi,pi)
        if abs(a)<.159:
            continue
        radius = rng.uniform(2.71,3.427)
        b = rng.uniform(.239,.657)
        elev = -.231-(radius-2.71)*1.851
        pos = (radius*sin(a),-1.077*radius*cos(a),elev)
        g.lump(*pos,.677*b,b,1.217*b,rng.choice(('Mica','Granite','Ash grey','Granite','Moss')),
               rng,n=7)
    # Cut a single flight in the granite. Each tread shares its edge with the next riser.
    stairs = [(-4.87,-h-.06)]
    for k in range(24):
        level = -h+(k+1)*h/24
        stairs.extend([(-4.87+2.51*i/24,level) for i in (k,k+1)])
    stairs.append((-2.36,-h-.06))
    rim = [(x,y,w) for y,w in stairs for x in (-.413,.413)]
    faces = [(i,i+1,i+3,i+2) for i in range(0,len(rim)-2,2)]
    faces += [tuple(range(0,len(rim),2)),tuple(range(len(rim)-1,0,-2))]
    g.shape(rim,faces,'Pavement')
    for k in range(17):
        a = .45+k*.331
        t = rng.random()
        p = g.child((2.557+.791*t)*sin(a),-(2.746+.881*t)*cos(a),-.49-t*1.446)
        linden(p,rng.uniform(.917,1.648),rng.uniform(.464,.696),rng,k%3==0)
    u = g.child(turn=-7.21,name='Katajanokka • Uspenski')
    u.box(.0,.0,-.059,3.616,3.717,.217,'Granite terrace')
    u.box(.0,.0,1.074,2.834,2.857,2.203,'Katajanokka brick')
    u.box(.0,.0,2.141,3.184,3.171,.127,'Copper roof')
    hip(u.child(z=2.164),3.307,3.307,.667,'Sea patina',.811)
    for i in range(4):
        a = i*pi*.5
        brick_gable(spoke(u,1.561,a))
        bell = i==3
        if bell:
            u.box(-1.699,-1.194,.769,.74,1.194,1.694,'Katajanokka brick')
        brick_turret(spoke(u,2.611 if bell else 2.033,a+pi*.25),bell)
    drum = u.child(z=2.576)
    profile(drum,[(.0,1.084),(.317,1.127),(.439,.871),(1.436,.869),(1.534,.873)],
            'Katajanokka brick',12,pi/12.)
    for z0,r in ((.367,.947),(.473,.997),(1.413,.919)):
        profile(drum,[(z0-.044,r*.96),(z0,r),(z0+.041,r*.979)],'Maroon',12,pi/12.)
    for j in range(12):
        p = spoke(drum,.851,j*pi/6,.537)
        arch(p,.259,.609,.177,.061,'Clay',panes[3 if j%2 else 4],n=6,pointed=True)
        panel(p,.0,-.027,.366,.029,.737,'Walnut')
        panel(p,.0,-.039,.446,.241,.031,'Walnut')
        p.tube((.207,.0,-.067),(.207,.0,.904),.044,'Maroon',n=6)
        p.box(.207,.0,.886,.117,.149,.116,'Sandstone')
    tent_roof(drum.child(z=1.451),1.054,.997,12)
    onion(drum.child(z=2.356),.269)
    for side in (-1,1):
        u.light('Katajanokka',(.83*side,-3.041,.397),14.81,.687,'ffad5c',(.0,-1.711,1.573))
    u.light('Katajanokka dome',(-2.316,-2.124,3.671),13.467,.673,'ffd389',(.0,.0,4.391))


def parasol(f,cloth,r,rng,lit=False):
    h = .467+.137*r
    f.tube((.0,.0,.0),(.0,.0,h+.157),.017,'Walnut',.011,n=6)
    f.tube((.0,.0,.0),(.0,.0,.039),.094,'Basalt',.069,n=7)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        c = (a+b)*.5
        sail = 'Sail' if i%2 else cloth
        tip = (0.,0.,h+.157)
        p,q = radial(r,a,h),radial(r,b,h)
        m = radial(.931*r,c,h+.024)
        f.face([tip,p,m,q],sail)
        f.face([p,radial(r,a,h-.053),radial(.941*r,c,h-.074),radial(r,b,h-.053),q,m],sail)
        if i%2:
            f.tube((0.,0.,h-.124),p,.008,'Pale courses',n=4)
    f.lump(0.,0.,h+.161,.019,.019,.026,'Gilt',n=6)
    f.tube((0.,0.,.144),(0.,0.,.172),.149,'White paint',n=8)
    for i in range(3):
        seat = spoke(f,.244,i*2.*pi/3)
        seat.tube((0.,0.,.0),(0.,0.,.107),.023,'Cast iron',n=4)
        seat.box(0.,0.,.107,.141,.141,.019,'Walnut')
        seat.box(0.,-.067,.161,.139,.019,.131,'Walnut')
        if rng.random()<.61:
            visitor(seat.child(z=.076,turn=175.),rng,.249,True)


def kauppahalli_end(p,rng):
    p.box(.0,.107,.714,2.293,.624,1.437,'Market brick')
    p.prism([(-1.164,1.404),(1.164,1.404),(.0,2.253)],-.203,.637,'Market brick')
    for z in (.216,.421,.89,1.037,1.174,1.363):
        p.box(.0,-.211,z,2.314,.064,.051,'Sandstone')
    p.box(.0,-.221,1.39,2.361,.091,.106,'Clay')
    for i in (-1,1):
        p.beam((1.186*i,-.214,1.421),(.0,-.214,2.297),.086,.167,'Sandstone')
        p.beam((1.213*i,-.206,1.476),(.0,-.206,2.356),.046,.197,'Old copper')
        p.beam((.934*i,-.237,1.381),(.0,-.237,2.086),.053,.128,'Clay')
        for s in (.537,1.077):
            q = p.child(s*i,-.283)
            q.box(.0,.0,.741,.183,.176,1.474,'Market brick')
            for k in range(6):
                q.box(.0,.0,.163+.219*k,.196,.191,.057,'Sandstone')
            q.box(.0,.0,1.463,.238,.234,.099,'Maroon')
            q.box(.0,.0,1.529,.219,.216,.064,'Sandstone')
            tent_roof(q.child(z=1.561),.169,.247,4)
        arch(p.child(i*.793,-.249,.276),.239,.539,.163,.051,'Sandstone',
             pane(rng,True),n=6)
    arch(p.child(d=-.259,z=.061),.774,.561,.323,.073,'Sandstone',
         'Walnut',n=9)
    for j in (-1,1):
        panel(p,.183*j,-.286,.416,.296,.334,'Boat windows')
    # A broad fanlight below the copper-capped roof.
    q = p.child(.0,-.269,1.142)
    arch(q,.887,.131,.436,.083,'Sandstone','Smoke glass',n=12)
    for j in range(-3,4):
        x = .101*j
        z = sqrt(.409**2-x*x)
        panel(q,x,-.024,(z+.113)*.5,.064,.084+z,pane(rng,True))
    q.box(.0,-.061,.0,1.041,.149,.097,'Sandstone')
    p.light('Kauppahalli',(.0,-.836,.691),3.615,.516,'ffb467',(.0,.0,1.219))


def kauppahalli():
    """Low, banded brick of the Old Market Hall along the west side of the basin."""
    rng = Random(1889)
    f = city.child(-13.47,-16.881,quay,90.,name='Kaartinkaupunki • Old Market Hall')
    f.box(.0,.0,.587,9.664,2.137,1.183,'Market brick')
    f.box(.0,.0,.107,9.731,2.231,.237,'Granite terrace')
    f.box(.0,.0,1.131,9.71,2.277,.161,'Maroon')
    hip(f.child(z=1.216),9.793,2.367,.436,'Old copper',.103)
    f.box(.0,.0,1.607,9.441,.917,.56,'Market brick')
    hip(f.child(z=1.839),9.816,1.019,.353,'Tin sheet',.071)
    for s in (-1,1):
        kauppahalli_end(f.child(4.639*s,.0,.0,90.*s),rng)
        p = f.child(d=s*1.071,turn=90.*(1+s))
        for z in (.273,.713,1.034,1.161):
            p.box(.0,.0,z,9.311,.091,.059,'Sandstone')
        for i in range(15):
            x = (i-7)*.567
            q = p.child(x)
            q.box(.277,-.024,.69,.137,.121,.936,'Market brick')
            q.box(.277,-.037,1.103,.166,.171,.091,'Sandstone')
            arch(q.child(d=-.059,z=.347),.307,.414,.173,.039,'Sandstone',
                 pane(rng,True),n=6)
            panel(q,.0,-.083,.629,.014,.536,'Walnut')
            panel(q,.0,-.084,.757,.303,.019,'Walnut')
            panel(q,.0,.594,1.683,.371,.211,'Sandstone')
            panel(q,.0,.586,1.683,.309,.167,pane(rng))
        q = p.child(.0,-.127,.0)
        q.box(.0,.037,.691,1.417,.261,1.429,'Market brick')
        q.prism([(-.713,1.377),(.713,1.377),(.0,1.891)],-.099,.749,'Market brick')
        for i in (-1,1):
            q.beam((.751*i,-.119,1.393),(.0,-.119,1.931),.089,.141,'Sandstone')
            q.beam((.773*i,-.117,1.439),(.0,-.117,1.987),.043,.17,'Old copper')
        q.box(.0,-.071,1.347,1.459,.161,.093,'Sandstone')
        arch(q.child(d=-.114,z=.059),.623,.591,.337,.094,'Sandstone',
             panes[4],n=8)
        panel(q,.0,-.146,.329,.047,.569,'Walnut')
        q.tube((.0,-.112,1.527),(.0,-.143,1.527),.106,'Gold leaf',n=9)
        if s<0:
            q.light('Kauppahalli',(.0,-.766,.651),3.707,.431,'ffb467')
    for i,x in enumerate((-4.137,-3.137,-1.961,1.263,2.53,3.667)):
        parasol(f.child(x,-1.771,.0,rng.uniform(.0,88.)),
                'Cream paint' if i%3 else 'Tangerine',.411,rng,i%2==0)
    for i in range(16):
        visitor(f.child(rng.uniform(-4.811,4.726),-2.193,.0,rng.uniform(-179,179)),rng)
    for i in range(3):
        parasol(f.child(-5.676,(i-1)*.943,.0,rng.uniform(.0,71.)),'Orange',.391,rng,i==1)
    for x,d,h,r in ((-5.603,-1.508,1.494,.529),(-5.614,1.634,2.069,.718),
                    (-.311,1.847,2.133,.739),(4.336,1.849,1.68,.619),
                    (5.527,-1.629,1.331,.561),(5.804,.736,1.997,.668)):
        linden(f.child(x,d),h,r,rng,True)


def shop(f,width,cloth,rng):
    panel(f,.0,-.027,.321,width,.543,'Walnut')
    for j in (-1,0,1):
        panel(f,.309*width*j,-.043,.343,width*.264,.386,pane(rng,True))
    panel(f,.0,-.047,.449,width,.027,'Sandstone')
    if cloth:
        for k in range(7):
            a,b = width*(k/7.-.5),width*((k+1)/7.-.5)
            mat = cloth if k%2 else 'Sail'
            f.face([(a,-.344,.476),(b,-.344,.476),(b,-.036,.667),(a,-.036,.667)],mat)
            panel(f,.5*(a+b),-.344,.451,b-a,.056,mat)


def empire_front(f,w,h,stories,rng,detail,business,accent=False):
    n = max(3,round(w/.557))
    width,step = w/n,h/stories
    cloth = rng.choice(('Emerald','Scarlet','Teal','Tangerine','Canary',None))
    for k in range(n):
        x = width*(k-(n-1)*.5)
        p = f.child(x)
        if business:
            shop(p,width-.034,cloth if 0<k<n-1 else None,rng)
        for j in range(1 if business else 0,stories):
            z = (j+.187)*step
            tall = .553 if j!=1 else .629
            casement(p.child(z=z),.429*width,tall*step,pane(rng),detail,
                     'Cream paint','Zinc' if not detail else 'White lime')
            if detail and j==1 and k%2:
                if accent:
                    p.prism([(-.314*width,z+.739*step),(.314*width,z+.739*step),
                             (0.,z+.873*step)],-.079,.087,'Limestone')
                else:
                    p.box(.0,-.054,z+.781*step,.762*width,.128,.067,'Pale courses')
            if detail and j==2 and k in (1,n-2) and accent:
                p.box(.0,-.109,z-.087,.817*width,.284,.047,'White lime')
                rail(p.child(d=-.224,z=z-.077),.761*width,.166,5,'Cast iron')
                for s in (-1,1):
                    p.box(s*.377*width,-.114,z+.066,.023,.233,.021,'Cast iron')
    if detail:
        for s in (-1,1):
            x = s*(w*.5-.061)
            f.box(x,-.027,.5*h,.123,.1,h,'Limestone')
            for j in range(6):
                f.box(x,-.057,.119+.113*j,.16 if j%2 else .19,.087,.093,'Sandstone')
        for j in range(n*3):
            f.box((j/(3*n-1)-.5)*(w-.241),-.076,h-.124,.059,.103,.071,'Limestone')


def empire(f,w,b,h,stories,mat,roof,rng,detail,shopfront,turret):
    """Painted tenements, alternating dormer ridges and Jugendstil corner bays."""
    f.box(.0,.0,.5*h-.013,w,b,h+.034,mat)
    f.box(.0,.0,.089,w+.036,b+.039,.176,'Ash grey')
    for z,proj,thick,dress in ((h/stories,.094,.067,'Limestone'),
                               (h-.161,.087,.046,'Sandstone'),
                               (h-.059,.163,.089,'Limestone'),(h,.201,.063,roof)):
        f.box(.0,.0,z,w+proj,b+proj,thick,dress)
    empire_front(f.child(d=-b*.5),w,h,stories,rng,detail,shopfront,turret)
    if detail or rng.random()<.72:
        empire_front(f.child(x=-w*.5,turn=-90.),b,h,stories,rng,False,False)
    rise = rng.uniform(.183,.28)*b
    hip(f.child(z=h+.023),w+.193,b+.193,rise,roof,.253 if not turret else None)
    for j in range(rng.randint(1,3)):
        x = rng.uniform(-.331,.329)*w
        d = rng.uniform(-.169,.207)*b
        f.box(x,d,h+rise*.69,.167,.204,rise*.97,'Tin sheet')
        f.box(x,d,h+rise*1.204,.214,.261,.064,'Lead')
    n = max(1,round(w/(1.553+.461*sin(w*7.176+h*4.156))))
    for j in range(n):
        p = f.child((j-(n-1)*.5)*w/(n+.517),-.364*b,h+.17*rise)
        p.box(.0,.11,.124,.314,.479,.266,roof)
        panel(p,.0,-.136,.133,.247,.203,'Cream paint')
        panel(p,.0,-.143,.133,.204,.17,pane(rng))
        p.prism([(-.191,.257),(.191,.257),(.0,.37)],-.194,.61,'Grey seams')
    if turret:
        tower = f.child(-w*.5+.343,-b*.5+.314,.0)
        profile(tower,[(.619,.381),(.764,.501),(h,.517),(h+.013,.543),
                       (h+.111,.541),(h+.191,.397),(h+.673,.397)],mat,8,pi/8.)
        for k in range(8):
            p = spoke(tower,.482,k*pi/4)
            for j in range(1,stories):
                z = h*(.174+j)/stories
                casement(p.child(z=z),.184,h*.581/stories,pane(rng),False)
            casement(p.child(d=.089,z=h+.269),.183,.321,pane(rng,True),False)
        profile(tower,[(h-.061,.571),(h+.066,.581)],'Cream paint',8,pi/8.)
        cap = tower.child(z=h+.643)
        if rng.random()<.54:
            tent_roof(cap,.534,.913)
            z = .913
        else:
            profile(cap,[(.0,.534),(.12,.483),(.374,.441),
                         (.514,.304),(.617,.126),(.699,.076)],'Copper roof',8,pi/8.)
            z = .699
        cap.tube((.0,.0,z-.09),(.0,.0,z+.391),.033,'Old copper',.009,n=6)
        cap.lump(.0,.0,z+.289,.04,.04,.054,'Gold leaf',n=6)


def inner_city():
    rng = Random(1461)
    walls = ('Golden ochre','Lemon','Butter','Seafoam','Cream paint','Ochre wash',
             'Empire cream','Rose','Pale blue','White lime','Celadon','Cafe brick')
    roofs = ('Tin sheet','Grey seams','Tin sheet','Sea patina','Lead','Copper roof','Maroon')
    near = city.child(z=quay,name='Kaartinkaupunki • cornices')
    # Keep the avenue behind the market and the lower Esplanadi free for the tram.
    # (x,d) is the street front centre. The house extends inland along d.
    fronts = [
        (-14.63,-9.241,4.101,2.994,3.06,7,4,0),(-18.884,-9.417,4.121,2.61,3.531,0,3,1),
        (-23.061,-9.216,4.036,2.574,2.751,5,2,0),(-27.622,-9.237,4.873,3.023,3.291,8,4,1),
        (-31.966,-9.476,3.613,2.831,2.861,2,1,0),
        (-18.676,-15.076,4.371,3.389,2.832,9,4,0),(-23.06,-15.103,4.187,3.17,3.3,3,1,0),
        (-27.287,-15.197,4.047,3.391,2.819,1,6,0),(-31.93,-15.481,5.011,3.776,3.379,6,5,0),
        (-18.531,-19.241,4.304,3.04,3.371,5,3,1),(-22.814,-19.166,4.076,2.84,2.913,8,4,0),
        (-27.349,-19.442,4.811,3.29,3.25,10,1,1),(-31.837,-19.291,3.953,3.207,2.671,4,1,0),
        (-18.567,-23.529,4.381,3.014,2.579,3,0,0),(-23.186,-23.467,4.619,2.899,3.109,7,4,0),
        (-27.724,-23.696,4.241,3.329,2.73,5,5,0),(-32.237,-23.631,4.597,3.181,3.264,2,2,0),
        (-20.296,-28.637,3.832,2.976,2.211,8,1,0),(-24.419,-28.796,4.241,3.23,2.626,2,4,1),
        (-28.964,-28.801,4.636,3.072,2.419,0,3,0),
        (-24.473,-32.74,3.816,3.019,2.576,5,1,0),(-28.474,-32.51,3.96,2.829,2.274,3,5,0),
        (10.619,-.931,3.723,2.487,3.061,8,4,0),(14.506,1.671,3.641,2.637,2.617,3,1,0),
        (18.767,-2.937,4.621,3.056,3.296,4,2,0),(23.491,-3.114,4.493,2.961,3.087,0,3,1),
        (26.746,-8.931,3.83,2.616,3.657,11,3,1),(31.243,-9.014,4.928,2.719,3.077,8,1,0),
        (26.611,-13.707,4.28,3.341,2.691,1,1,0),(31.324,-14.846,4.893,3.792,2.934,11,4,0)]
    for i,(x,d,w,b,h,wall,roof,turret) in enumerate(fronts):
        detail = i in (0,1,2,9,13,14,17,18,20,22,24,26,28,29)
        stories = 4 if h>3.134 else 3
        empire(near.child(x,d+.5*b),w,b,h,stories,walls[wall],roofs[roof],
               rng,detail,detail and i!=22,turret)
    # Streets behind the gilt domes and along the canal.
    across = city.child(z=quay,name='Kruununhaka • side streets')
    for x,d,w,b,h,wall,roof in (
            (-10.714,-.966,3.93,2.814,2.961,1,1),(-14.877,-3.942,4.206,3.041,3.631,3,5),
            (-19.611,-4.376,4.973,3.331,2.91,6,4),(-24.341,-4.611,4.289,3.461,3.339,7,4),
            (-28.821,-4.447,4.393,2.976,3.123,0,1),
            (-10.793,2.961,4.109,2.823,2.967,9,4),(10.681,2.694,3.737,3.113,2.316,4,0)):
        empire(across.child(x,d+.5*b),w,b,h,3,walls[wall],roofs[roof],
               rng,False,False,False)


def rooftops():
    """Maintain the slant of the two nearest blocks, then break up the street plan."""
    rng = Random(7123)
    roofs = ('slate','zinc','slate','copper','zinc','zinc','tile','copper')
    walls = ('cream','white','cream','ochre','rose','blue','sage','stone','white','sandstone')
    # Each tuple is the left and right limit of an infill row and its depth.
    rows = [(-39.,-31.491,-27.),(-39.,-34.7,-22.1),(-40.,-34.4,-17.7),
            (-40.,-34.6,-13.),(-41.,-34.,-8.),(-41.,-31.4,-3.),
            (29.4,39.5,-18.3),(34.1,39.6,-13.),(34.4,40.1,-8.1),(26.8,39.,-3.06)]
    for i,(left,right,d) in enumerate(rows):
        district = District('Kruununhaka %d'%i,721+i,.103 if d<9. else .21)
        x = left
        while x+2.07<right:
            w = min(right-x,rng.uniform(3.09,4.617))
            b = rng.uniform(2.114,2.693)
            a,t = x+.5*w,d+rng.uniform(-.154,.156)
            x += w+rng.uniform(.087,.561)
            u,v = world(a,t)
            if v+.5*(cs*b+sn*w)>23.791 or abs(u)>38.36:
                continue
            if t>15. and v<5.:
                continue
            fall = max(.0,min(1.,(v-10.47)*.081))
            low = exp(-((u+1.387)*.124)**2)+.719*exp(-((u-19.214)*.178)**2)
            h = rng.uniform(2.464,3.299)-fall*(.993+.583*low)
            rise = rng.uniform(.397,.714)*(1.-.231*fall)
            district.house(u,v,quay-.053,w,b,h,4 if h>2.831 else 3,rng.choice(walls),
                           rng.choice(roofs),radians(turn),style=rng.choice(('gable','hip','hip')),
                           rise=rise,bays=round(w/.624),dormers=rng.random()<.326,
                           chimneys=rng.randint(1,2))
            if (abs(u)>8. and abs(u-19.4)>4. and 9.<v<21.
                    and rng.random()<.119):
                district.lantern(u-.731,v,quay+h*.973,rng.uniform(1.07,1.77),
                                 .616,rng.choice(('rose','cream','white')),rng.choice(('slate','copper')),
                                 dome=rng.random()<.511)


def tram():
    """A cream and green car rounds the market hall on the west quay."""
    path = [(-49.77,-54.612),(-29.411,-46.761),(-26.57,-43.921),(-23.763,-38.114),
            (-21.617,-33.68),(-21.043,-32.66),(-18.806,-30.191)]
    path.extend((-17.7+2.222*cos(i*.736/6),-25.654-2.222*sin(i*.736/6))
                for i in range(6,-1,-1))
    path.extend(((-15.478,-17.247),(-15.478,-12.738)))
    path.extend((-17.838+2.36*cos(i*pi/20),-12.738+2.36*sin(i*pi/20))
                for i in range(1,11))
    path.extend(((-22.781,-10.378),(-29.339,-10.378),(-48.11,-10.378)))
    # Ease the straight approaches into the two bends at the pilot quay.
    # Keep the car on the straight section leading into the market hall.
    start,end = path[6:8]
    stations, path = path, []
    supports = set()
    for i,(x,d) in enumerate(stations):
        radius = {1:1.55,2:1.31,4:.39,5:.714}.get(i)
        if radius:
            def towards(target):
                u,v = target
                k = radius/hypot(u-x,v-d)
                return (u-x)*k,(v-d)*k
            a,b = towards(stations[i-1])
            c,e = towards(stations[i+1])
            for j in range(7):
                t = j/6.
                path.append((x+a*(1-t)**2+c*t*t,d+b*(1-t)**2+e*t*t))
        else:
            path.append((x,d))
        if i in (2,3,5,6,9,13,14,16,24,25,26):
            supports.add(len(path)-(4 if radius else 1))
    road = city.child(z=quay+.017,name='Marble tiles • tramlines')
    wire = city.child(z=quay,name='HSL • trolley wire')
    bands = [(.0,.0,.931,'Cobble II')]
    for s in (-1,1):
        bands.extend(((s*.139,.006,.047,'Basalt'), (s*.139,.008,.023,'Tin')))
    tramway(road,wire,path,bands,(.0,),1.354)
    for i,((x,d),(u,v)) in enumerate(zip(path,path[1:])):
        if i in supports:
            p = wire.child(x,d,.0,atan2(v-d,u-x)*180./pi)
            p.tube((.0,.583,.0),(.0,.583,1.579),.021,'Cast iron',n=6)
            p.tube((.0,.583,1.581),(.0,-.156,1.354),.014,'Cast iron',n=4)
            p.tube((.0,.583,1.354),(.0,-.156,1.354),.016,'Cast iron',n=4)
            p.lump(.0,-.176,1.349,.039,.039,.046,'Lamp glass',n=5)
    dx,dd = end[0]-start[0],end[1]-start[1]
    p = city.child(start[0]+.463*dx,start[1]+.463*dd,quay+.017,
                   atan2(dd,dx)*180./pi,name='HSL • green tram')
    p.box(.0,.0,.163,2.711,.437,.146,'Cast iron')
    p.box(.0,.0,.336,2.743,.573,.347,'Emerald')
    p.box(.0,.0,.631,2.719,.566,.361,'Butter')
    p.box(.0,.0,.463,2.776,.593,.031,'Canary')
    p.box(.0,.0,.814,2.831,.623,.103,'Emerald')
    p.box(.0,.0,.877,2.513,.591,.056,'Tin sheet')
    p.box(.0,.0,.929,1.957,.431,.069,'Grey seams')
    for s in (-1,1):
        side = p.child(turn=90.*(s+1))
        for k in range(11):
            x = (k-5)*.239
            if k in (1,9):
                panel(side,x,-.307,.472,.214,.551,'Cast iron')
                panel(side,x,-.317,.464,.184,.534,'Emerald')
                panel(side,x,-.326,.619,.143,.214,'Boat windows')
            else:
                panel(side,x,-.291,.623,.209,.234,'Walnut')
                panel(side,x,-.299,.617,.177,.204,
                      'Boat windows' if k%3 else 'Smoke glass')
        for x in (-.979,-.736,.736,.979):
            side.tube((x,-.134,.101),(x,-.217,.101),.093,'Tar',n=8)
            side.tube((x,-.217,.101),(x,-.229,.101),.053,'Tin',n=7)
        end = p.child(1.376*s,.0,.0,90.*s)
        for j in (-1,0,1):
            panel(end,.169*j,-.004,.614,.141,.217,'Smoke glass')
        end.box(.0,-.014,.197,.441,.117,.067,'Cast iron')
        end.tube((.0,-.007,.369),(.0,-.041,.369),.064,'Gilt',n=9)
        end.tube((.0,-.044,.369),(.0,-.063,.369),.05,'Lamp glass',n=9)
    for s in (-1,1):
        p.line([(-.437,.0,.954),(-.437+.314*s,.0,1.153),
                (-.437,.0,1.331)],.013,'Cast iron',n=5)
    p.box(-.437,.0,1.331,.035,.461,.023,'Tar')


def promenade():
    rng = Random(1357)
    f = city.child(z=quay,name='Eteläranta • park')
    # An open promenade with little cafés and lime-shaded benches beyond the tracks.
    for k in range(3):
        p = f.child(-24.731-3.441*k,-35.217-2.259*k,.0,37.)
        p.box(.0,.0,.043,3.391,1.387,.147,'Granite terrace')
        p.box(.0,.0,.137,3.267,1.271,.106,'Moss')
        for j in range(3):
            linden(p.child((j-1)*1.127,rng.uniform(-.127,.139),.116),
                   rng.uniform(1.941,2.677),rng.uniform(.679,.916),rng,True)
        for x in (-1.19,1.19):
            p.box(x,-.791,.124,.621,.141,.041,'Walnut')
            p.box(x,-.713,.206,.621,.033,.197,'Walnut')
            for s in (-1,1):
                p.box(x+.263*s,-.781,.064,.03,.129,.137,'Cast iron')
            visitor(p.child(x,-.831,.109),rng,.247,True)
        street_lamp(p.child(.0,-.741),1.073,True)
    for j,x in enumerate((-25.86,-24.75,-23.467,-22.393)):
        parasol(f.child(x,-29.716,.0,rng.uniform(.0,88.)),'Emerald',.443,rng,j%2==0)
    for x,d in ((-19.871,-29.406),(-18.273,-27.612),(-17.381,-25.769),(-21.771,-32.441),
                (-15.997,-25.776),(-13.129,-24.137),(-27.383,-34.041),(-21.336,-25.317),
                (-25.86,-25.19),(-26.6,-20.187),(-21.031,-19.786),(-24.91,-15.841),
                (-31.127,-15.843),(-24.249,-11.036),(-17.883,-11.047),(-13.831,-10.561),
                (-16.936,-5.317),(-25.467,-5.671),(-22.495,-5.601),
                (12.86,-8.071),(12.74,-4.541),(12.691,-2.717),
                (16.786,-11.621),(17.684,-12.417),(18.671,-12.91),
                (22.031,-13.271),(23.291,-13.817),(24.281,-14.614),(26.154,-15.173),
                (24.061,-10.114),(24.316,-7.831),(24.12,-5.913),(24.779,-3.976),
                (17.191,-3.641),(15.786,1.104),(13.063,1.324)):
        linden(f.child(x,d),rng.uniform(1.414,2.341),rng.uniform(.527,.866),rng,True)
    for x,d in ((-15.287,-25.647),(-19.771,-29.441),(-22.613,-33.471),
                (17.341,-12.881),(22.951,-14.696),(24.093,-9.771)):
        street_lamp(f.child(x,d),.974,True)
    for j in range(2):
        parasol(f.child(21.274+j*.941,-13.873),'Canary',.387,rng,j==1)
    for x,d,width in ((-14.921,-23.514,1.184),(-19.283,-24.051,4.176),
                      (-24.521,-33.614,3.686),(-23.918,-30.417,5.061),
                      (19.379,-13.311,2.423),(23.614,-15.107,2.717),(25.641,-16.221,2.237)):
        for j in range(9):
            visitor(f.child(x+rng.uniform(-.496,.496)*width,d+rng.uniform(-.237,.231),
                            .0,rng.uniform(-178.,178.)),rng)


group('10  •  Eteläsatama')
harbour()
shoreline()
group('11  •  Tuomiokirkko')
terrace()
cathedral()
senate()
memorials()
group('12  •  Suomenlinna ferry')
suomenlinna()
group('13  •  Kauppatori')
market()
group('14  •  Berths')
marina()
group('15  •  Lindens')
parish()
group('16  •  Katajanokka')
uspenski()
group('17  •  Vanha kauppahalli')
kauppahalli()
group('18  •  Inner city')
inner_city()
rooftops()
group('20  •  Trolley and promenade')
tram()
promenade()
# --- The city beyond the cathedral ----------------------------------------------------------
# Kruununhaka falls away to the bay that cuts the inner city in two. Pitkäsilta crosses it to
# Hakaniemi and the hill of Kallio. On the left the railway runs past Töölönlahti to the woods.

# Beyond this depth everything is part of the painted sky.
PAINT = 80.
bd.air(evening='9488ae')
# Where the water lies in the frame at each depth. The horizon stays below the cathedral's dome.
SEA = ((14,20,26,32,38,44,50,58,70,85,104,140,210),
       (.53,.498,.472,.4515,.4375,.4275,.4203,.4138,.4072,.4024,.3995,.398,.3978))
HAZE = 7.,0.,141.,.4


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def air(d):
    """The share of haze at a depth. One scale for districts, water and landmarks."""
    return HAZE[3]*min(1.,max(0.,(d-7)/134))**.8


def small(d):
    """How much a quay, a tree or a boat shrinks with its distance."""
    return float(interp(d,(12,30,50,80,110),(1.,.7,.5,.36,.27)))


def tide(d):
    """Height of the bays, which climb the frame up to the horizon."""
    return lens.at(0.,float(interp(d,*SEA)),d)[1]


# The southern and the northern shore of the bay, as the depth at each x. They meet at Kaisaniemi
# and come close to each other where the bridge stands.
def southern(x):
    return float(interp(x,(-7,-4,0,2.5,4.5,6,7.5,9,11,13,15,18,26,36,64),
                        (33.5,34,36,39,40.5,37,30.5,26.5,23.5,19.5,15.8,13.6,15,17.4,24)))


def northern(x):
    return float(interp(x,(-7,-5,-2,2,5.5,8,10,12,14,16,18,22,27,33,40,48,58),
                        (33.5,40,46,50,52,52.3,49.6,49.2,52,53.5,54,56,60,67,77,90,104)))


LAKE = -12.4,45.,6.2,8.2


def lake(x, d):
    """Distance from the middle of Töölönlahti, 1 on its shore."""
    a, b, w, l = LAKE
    t = atan2(d-b,x-a)
    return hypot((x-a)/w,(d-b)/l)/(1+.09*sin(2*t+.6)+.06*sin(3*t-1.))


def terrain(x, d):
    """Streets a little above the water, with the hills on which the northern districts stand."""
    k, z = small(d), tide(d)
    low = z+.34*k
    if d < southern(x)+.5 or x < -7:
        # Right of the cathedral the streets drop at once. On the left they sink slowly.
        reach = 26.5-18.*ease((x+9)/9)
        t = ease((d-11.8)/min(reach,max(1.5,southern(x)-12.5) if x > -7 else reach))
        low = .59*(1-t)+low*t
    if d > 34:
        inland = d-northern(x) if x > -7 else hypot(d-33.5,.6*(x+7))
        low += .55*k*ease(inland/16)
        for a,b,w,l,h in HILLS:
            low += h*exp(-((x-a)/w)**2-((d-b)/l)**2)
    if x < 0:
        low += (z+.1*k-low)*ease(2.6-1.6*lake(x,d))
    return low


# Kallio, Alppila with its fairground, Eläintarha, the rocks of Töölö and the ramps of the bridge.
HILLS = (12.3,66.,8.5,9.,.9),(5.4,79.,5.,7.,.55),(-6.5,68.,7.,10.,.45),(-27.,52.,10.,13.,.8),(27.,74.,8.,9.,.4),\
        (4.4,39.,1.7,1.5,.4),(11.,50.9,1.7,1.6,.36)


class Kaupunginosa(bd.City):
    """A district on the terrain above, seen through the common haze. pavement() draws its streets."""
    def __init__(self, name, seed, **look):
        super().__init__(name,seed,top=.41,paint=PAINT,**look)
        self.haze = HAZE

    def ground(self, x, d):
        return terrain(x,d)

    def _floor(self, *block):
        pass


STREET = bd._matter('8f867f',HAZE,.1,shade=.82,grain=.8,pools=.42)
PARK = bd._matter('5f7a3c',HAZE,.1,shade=.7,grain=1.1)
MEADOW = bd._matter('6d8440',HAZE,.1,shade=.74,grain=1.3)
QUAY = bd._matter('c4b6a4',HAZE,.1,shade=.8,grain=1.4)
BALLAST = bd._matter('75675f',HAZE,.1,shade=.7,grain=2.2)


TRACKS = (-13.2,27.),(-10.4,31.5),(-6.4,37.),(-4.6,45.),(-4.2,58.),(-3.6,76.)


def surroundings(x, d):
    """What covers the ground here: grass along the bays and in the parks, paving elsewhere."""
    if d > 25 and x < 0 and bd._apart(TRACKS,x,d)[0] < 1.5*small(d):
        return BALLAST
    if x < 1 and lake(x,d) < 1.7 and d > 34 or -7 < x < 4.6 and d < northern(x)+7 and d > northern(x)+.9:
        return MEADOW if noise.noise(Vector((.35*x,.3*d,2.))) > .12 else PARK
    if -16.5 < x < 7. and 25.5 < d < 41.:
        return MEADOW if noise.noise(Vector((.35*x,.3*d,2.))) > .1 else PARK
    if any(((x-a)/w)**2+((d-b)/l)**2 < .75 for a,b,w,l,_ in HILLS[1:5]):
        return PARK
    return PARK if noise.noise(Vector((.16*x,.12*d,7.))) > .24 else STREET


def pavement():
    """The ground on both sides of the bay in one skin of columns, and the quay on the far shore."""
    xs = [-66+1.2*i for i in range(111)]
    for name,front,back,n in (('Kruununhaka • streets',lambda x: 13.1,southern,12),
                              ('Kallio • streets',northern,lambda x: 150.,30)):
        rows = []
        for x in xs:
            a, b = front(x), back(x)
            rows.append([(x,a*(b/a)**(j/n) if n > 20 else a+(b-a)*j/n) for j in range(n+1)])
        for painted in (False,True):
            b = city_parts()
            for p,q in zip(rows,rows[1:]):
                for j in range(n):
                    face = p[j],q[j],q[j+1],p[j+1]
                    x, d = (sum(v[i] for v in face)/4 for i in (0,1))
                    if (d > PAINT) == painted and abs(x) < lens.reach(d)+2:
                        b.face([(*v,terrain(*v)) for v in face],surroundings(x,d))
            if b.fs:
                b.draw(('Valley • ' if painted else '')+name,0,0,0)
    b = city_parts()
    walls = [(x,northern(x)) for x in [-7+.8*i for i in range(77)]]
    for (x,d),(p,q) in zip(walls,walls[1:]):
        if q < PAINT:
            k = small(d)
            z, w = tide(d), tide(q)
            b.face([(x,d,z-.1),(p,q,w-.1),(p,q,terrain(p,q)+.05*k),(x,d,terrain(x,d)+.05*k)],QUAY)
            b.face([(x,d,terrain(x,d)+.05*k),(p,q,terrain(p,q)+.05*k),(p,q+.9*k,terrain(p,q+.9*k)+.04*k),
                    (x,d+.9*k,terrain(x,d+.9*k)+.04*k)],QUAY)
    b.draw('Hakaniemenranta • quay',0,0,0)


def lamplight(mat):
    """Broken streaks below the lamps on the far quay, strongest where a mesh carries 'Quay'."""
    g = bd._Graph(mat)
    at = g.node('NewGeometry').outputs['Position']
    x, d = (g.node('VectorMath',at,axis,operation='DOT_PRODUCT').outputs['Value'] for axis in ((C,-S,0.),(S,C,0.)))
    across = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),bd.focus),g.math('SUBTRACT',d,lens.d))
    post = g.node('TexVoronoi',None,across,1.05,voronoi_dimensions='1D').outputs['Distance']
    line = g.node('MapRange',post,.0,.075,1.,.0,interpolation_type='SMOOTHSTEP').outputs[0]
    chop = g.node('CombineXYZ',g.math('MULTIPLY',x,.5),g.math('MULTIPLY',d,2.3)).outputs[0]
    chop = g.node('MapRange',g.node('TexNoise',chop,None,1.,2.).outputs[0],.4,.6,.1,1.).outputs[0]
    power = g.daily(dict(night=1.15,dusk=.75,evening=.06,dawn=.2,day=.0))
    for k in (g.node('Attribute',attribute_name='Quay').outputs['Fac'],line,chop):
        power = g.math('MULTIPLY',power,k)
    out = g.nt.nodes['Material Output'].inputs['Surface']
    g.set(out,g.node('AddShader',out.links[0].from_socket,g.node('Emission',color('ffae5c'),power).outputs[0]).outputs[0])


def bays():
    """The two sheets of water. They mirror the low sky and carry the path of the sun."""
    deep = bd._open_sea(14.,110.,(.03,.42),.3,'2c5c77',1.6,lens,0.)
    lamplight(deep)
    vs, fs, quay, n = [], [], [], 26
    xs = [-7.4+.9*i for i in range(77)]
    for x in xs:
        a, b = southern(x)-.25, northern(x)+.25
        for j in range(n+1):
            d = a+(b-a)*j/n
            vs.append(xyz(x,d,tide(d)))
            quay.append(max(0.,1-(b-d)/min(9.,.6*(b-a+.1)))**1.4 if b-a > 2 else 0.)
    fs = [(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(len(xs)-1) for j in range(n)]
    ob = mesh('Pohjoissatama',vs,fs,deep,True)
    ob.data.attributes.new(name='Quay',type='FLOAT',domain='POINT').data.foreach_set('value',quay)
    ob.visible_shadow = False
    a, b, w, l = LAKE
    vs, fs = [], []
    for j in range(9):
        for i in range(48):
            t = i*pi/24
            r = j/8*(1+.09*sin(2*t+.6)+.06*sin(3*t-1.))
            x, d = a+w*r*cos(t), b+l*r*sin(t)
            vs.append(xyz(x,d,tide(d)+.17*small(d)))
    fs = [(j*48+i,j*48+(i+1)%48,j*48+48+(i+1)%48,j*48+48+i) for j in range(8) for i in range(48)]
    ob = mesh('Töölönlahti',vs,[f[::-1] for f in fs],deep,True)
    ob.visible_shadow = False


def turned(a, u, v):
    """A point u along and v out from side a of a tower. Side 0 looks towards the viewer."""
    return u*cos(a)+v*sin(a), u*sin(a)-v*cos(a)


def opening(b, a, u, v, z, w, h, tone, x=0., y=0., steps=4):
    """A round-headed opening on side a, v from the axis at (x, y)."""
    r = min(w/2,h*.45)
    outline = [(-w/2,0),(w/2,0)]+[(w/2*cos(i*pi/steps),h-r+r*sin(i*pi/steps)) for i in range(steps+1)]
    points = [(turned(a,u+p,v),z+q) for p,q in outline]
    b.face([(x+p[0],y+p[1],q) for p,q in points],tone)


def railway_station(h, tower):
    """Rautatieasema: Saarinen's pink granite under black vaults, and the clock tower with its copper head."""
    b = city_parts()
    m = h/48.5
    granite, light, copper, tin = 'c08e76', 'd9ab90', '8dbfab', '3a3d43'
    wall = bd.facade(granite,4.2*m,16*m,pane=(.44,.62),frame=light,glass=('2b3038','6f7a84'),lit=.6)
    office = bd.facade('dcb491',4.4*m,4.8*m,pane=(.4,.56),frame='ecd3b8',lit=.4)
    def vault(x0, x1, y, w, eave, rise, along=True):
        """A black tin roof, round in section."""
        ring = [(cos(k*pi/8)*w/2,eave+rise*sin(k*pi/8)) for k in range(9)]
        for (p,z),(q,t) in zip(ring,ring[1:]):
            e = [(x0,y-p,z),(x1,y-p,z),(x1,y-q,t),(x0,y-q,t)] if along else [(y+p,x0,z),(y+p,x1,z),(y+q,x1,t),(y+q,x0,t)]
            b.face([tuple(v*m for v in c) for c in e],tin)
        for u,f in ((x0,1),(x1,-1)):
            e = [(u,y-p,z) if along else (y+p,u,z) for p,z in ring]
            b.face([tuple(v*m for v in c) for c in e][::f],granite)
    for s in (-1,1):
        b.block(s*39*m,9*m,6*m,42*m,20*m,20*m,wall)
        b.block(s*39*m,9*m,16.2*m,43*m,21*m,1.*m,copper)
        vault(s*39-21,s*39+21,9,20,16.6,7.4)
        b.block(s*52*m,40*m,5*m,17*m,44*m,16*m,office)
        frieze(b,s*52*m,40*m,[(13*m,18*m,45*m),(17.5*m,13.5*m,40*m),(18.6*m,2*m,32*m)],tin)
    # The glass roof over the platforms, with white ribs.
    b.block(0,56*m,13.4*m,86*m,60*m,1.4*m,'9db2bd')
    for k in range(-4,5):
        b.block(k*10.4*m,56*m,14.4*m,1.3*m,60*m,1.1*m,'e9ebe6')
    # Entrance: the great arch between two granite piers, edged with green copper.
    b.block(0,9*m,10*m,36.6*m,23*m,26*m,granite)
    b.block(0,9*m,23.4*m,37*m,24*m,1.1*m,copper)
    vault(0,27,0,26,20,8.6,False)
    arc = [(10.5*cos(k*pi/12),9.+10.5*sin(k*pi/12)) for k in range(13)]
    for grow,out,tone in ((1.14,-2.6,copper),(1.,-2.75,'honey')):
        b.face([(grow*x*m,out*m,(9+(z-9)*grow)*m) for x,z in arc]+[(-10.5*grow*m,out*m,1*m),(10.5*grow*m,out*m,1*m)],tone)
    for x in (-7,-3.5,0,3.5,7):
        b.block(x*m,-2.9*m,10*m,.7*m,.4*m,17*m,'4c4a48')
    b.block(0,-4.6*m,6.6*m,24*m,4*m,.8*m,copper)
    for s in (-1,1):
        # Stone giants with their round lanterns stand in pairs beside the doors.
        for x in (13.4,16.4):
            b.block(s*x*m,-3.6*m,6*m,2.2*m,2.4*m,12*m,light)
            lathe(b,s*x*m,-5.2*m,[(6.8*m,.3*m),(8*m,1.5*m),(9.4*m,.3*m)],'honey',6)
    # The tower: four stout corner piers, then clocks and a faceted dome in pale copper.
    tx, ty = 47.*h/tower, 34.*h/tower
    m = tower/48.5
    def stand(rows, tone, n=4):
        lathe(b,tx*m,ty*m,[(z*m,r*m) for z,r in rows],tone,n,pi/n)
    stand([(-2,7.4),(27,7.1)],granite)
    stand([(26,6.2),(31,6.),(31.4,6.6),(41,6.5),(41.6,7.),(42.6,6.4)],copper)
    for k in range(4):
        a = k*pi/2
        p = turned(a,4.7*m,4.7*m)
        b.vertical(tx*m+p[0],ty*m+p[1],0,29*m,2.9*m,granite,2.6*m,n=4)
        p = turned(a,4.8*m,4.8*m)
        lathe(b,tx*m+p[0],ty*m+p[1],[(29*m,2.8*m),(33*m,2.7*m),(33.4*m,2.*m),(35*m,1.9*m),(36.2*m,.3*m)],copper,8,pi/8)
        opening(b,a,0,5.32*m,8*m,2.6*m,16*m,'cool',tx*m,ty*m,steps=3)
        dial = [turned(a,3.3*m*cos(i*pi/8),4.75*m) for i in range(16)]
        b.face([(tx*m+p[0],ty*m+p[1],(37.2+3.3*sin(i*pi/8))*m) for i,p in enumerate(dial)],'f6f0dc')
        for u,z in ((.3,2.4),(2.,.3)):
            p, q = turned(a,0,4.85*m), turned(a,u*m,4.85*m)
            b.tube((tx*m+p[0],ty*m+p[1],37.2*m),(tx*m+q[0],ty*m+q[1],(37.2+z)*m),.24*m,'22303c',n=3)
    stand([(42.4,4.8),(44.2,4.9),(47,3.9),(48.5,1.6),(48.9,.2)],copper,10)
    return b


def kallio_church(h):
    """Kallion kirkko: grey granite. The slender tower ends in setbacks and a small copper dome."""
    b = city_parts()
    m = h/65
    granite, light, roof = '8f867c', 'aaa092', '7c4236'
    b.block(0,30*m,8*m,30*m,46*m,20*m,granite)
    b.add([(x*m,y*m,z*m) for y in (7,53) for x,z in ((-16,17.5),(16,17.5),(0,33))],[(0,3,5,2),(4,1,2,5)],roof)
    b.face([(-15*m,52.8*m,17.5*m),(15*m,52.8*m,17.5*m),(0,52.8*m,32.6*m)][::-1],granite)
    lathe(b,0,-7.6*m,[(-2*m,7*m),(15*m,7*m)],granite,12)
    lathe(b,0,-7.6*m,[(15*m,7.4*m),(18*m,6.4*m),(20.4*m,3.6*m),(21.4*m,.3*m)],'5f9a84',12)
    lathe(b,0,0,[(-3*m,10.9*m),(46*m,10.1*m),(47*m,10.7*m),(48.4*m,9.2*m),(52*m,8.8*m),(52.6*m,9.2*m),(53.4*m,7.6*m)],
          granite,4,pi/4)
    for k in range(4):
        a = k*pi/2
        b.vertical(*turned(a,6.4*m,6.4*m),0,49*m,1.9*m,light,1.6*m,n=4)
        for u in (-3.1,0,3.1):
            opening(b,a,u*m,7.55*m,27*m,1.7*m,18*m,'smoke',steps=2)
            b.block(*turned(a,u*m+1.55*m,7.4*m),36*m,.8*m,.8*m,19*m,light)
        opening(b,a,0,7.75*m,20*m,4.4*m,5*m,'cool',steps=3)
    lathe(b,0,0,[(53*m,5.8*m),(57*m,5.5*m)],light,8,pi/8)
    for k in range(8):
        opening(b,k*pi/4,0,5.2*m,53.6*m,1.7*m,3.*m,'smoke',steps=2)
    lathe(b,0,0,[(56.8*m,6.4*m),(59.4*m,5.4*m),(61.6*m,3.4*m),(62.6*m,1.2*m),(65*m,1.*m),(65.6*m,.2*m)],'5f9a84',12)
    b.vertical(0,0,65*m,69*m,.35*m,'bronze',n=4)
    # Broad granite steps down to Siltasaarenkatu.
    for k in range(4):
        b.block(0,(-15-3*k)*m,(.8-1.1*k)*m,(22+4*k)*m,8*m,2.4*m,light)
    return b


def arena_house(l):
    """The brick block on Hakaniemi square with a round tower on each corner."""
    b = city_parts()
    m = l/70
    wall = bd.facade('8f4434',3.6*m,4.2*m,pane=(.44,.56),frame='b06a52',lit=.34)
    b.block(0,8*m,10*m,64*m,18*m,34*m,wall)
    frieze(b,0,8*m,[(27*m,66*m,20*m),(34*m,60*m,10*m),(35*m,56*m,1*m)],'33363c')
    for s in (-1,1):
        lathe(b,s*32*m,0,[(-4*m,7*m),(30*m,7*m),(30.6*m,7.8*m),(31.6*m,7.8*m)],'8f4434',14)
        for k in range(7):
            for z in (6,12,18,24):
                opening(b,(k-3)*.42,0,7.05*m,z*m,1.6*m,3.2*m,'cool',s*32*m,0,steps=2)
        lathe(b,s*32*m,0,[(31.6*m,7.2*m),(35*m,6.4*m),(38*m,4.*m),(38.6*m,3.6*m),(41.4*m,3.4*m),(43*m,1.8*m),(46*m,.2*m)],
              '39524c',12)
    return b


def stadium_tower(h):
    """Olympiastadion: a bowl clad in dark wood over white columns, and the slender white tower of 1938."""
    b = city_parts()
    m = h/72
    white = 'fbf6ec'
    n = 32
    def oval(s, z):
        return [(s*58*m*cos(k*2*pi/n),50*m+s*40*m*sin(k*2*pi/n),z*m) for k in range(n)]
    rings(b,[oval(.94,-3),oval(.94,9)],white,False)
    rings(b,[oval(1.,9),oval(1.04,19)],'8a6448',False)
    rings(b,[oval(1.05,19),oval(1.05,20.4),oval(.66,15.5)],'efe9dd',False)
    rings(b,[oval(.66,15.4),oval(.58,2)],'8d9298',False)
    b.face([(x,y,2*m) for x,y,_ in oval(.6,0)],'5f7f45')
    b.block(0,0,34*m,7.6*m,7.*m,76*m,white)
    b.block(4.9*m,.8*m,31*m,2.6*m,4.6*m,62*m,'ddd4c4')
    for k in range(17):
        for u in (-1.9,1.5):
            b.block(u*m,-3.55*m,(6+3.6*k)*m,1.7*m,.2*m,1.9*m,'smoke')
    for z in (62.5,67.2,71.8):
        b.block(0,-.7*m,z*m,10.4*m,10.6*m,1.1*m,white)
    b.vertical(0,0,72*m,80*m,.4*m,'iron',n=4)
    return b


def finlandia_hall(l):
    """Aalto's long white marble hall. The auditorium rises above it with a slanted roof."""
    b = city_parts()
    m = l/150
    marble, dark = 'fdfaf3', '4a5058'
    b.block(0,0,7*m,150*m,38*m,18*m,marble)
    b.block(-3*m,-19.3*m,4.5*m,138*m,.6*m,3.4*m,'honey')
    b.block(-3*m,-19.3*m,11.4*m,138*m,.6*m,2.2*m,dark)
    b.block(0,0,16.4*m,152*m,40*m,1.2*m,'d9d6d0')
    e = [(-30,-10),(26,-10),(34,14),(-26,20)]
    top = [(38,1),(24,1),(27,1),(43,1)]
    lo, hi = [(x*m,y*m,15*m) for x,y in e], [(x*m,y*m,z*m) for (x,y),(z,_) in zip(e,top)]
    for k in range(4):
        b.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],marble)
    b.face(hi,'5d6a70')
    b.block(52*m,4*m,21*m,18*m,20*m,12*m,marble)
    return b


def fairground():
    """Linnanmäki: the old wooden roller coaster, a yellow one, a free-fall tower and the round water tower."""
    b = city_parts()
    rng = Random(1951)
    def track(t):
        a = 2*pi*t
        x, y = -.6+2.3*cos(a)*(1+.16*cos(3*a)), .5+.8*sin(a)
        return x, y, .36+.25*sin(5*a+.7)*(.6+.4*cos(a))+.08*sin(9*a)
    n = 60
    points = [track(i/n) for i in range(n+1)]
    for p,q in zip(points,points[1:]):
        for o in (-.05,.05):
            b.tube((p[0],p[1]+o,p[2]),(q[0],q[1]+o,q[2]),.02,'c9b79c',n=3)
        b.tube((p[0],p[1],-.1),p,.018,'5d4a3e',n=3)
        b.tube((p[0],p[1],-.1),(q[0],q[1],q[2]*.92),.012,'5d4a3e',n=3)
    # Alppila's water tower is a drum of dark brick with a garden on its roof.
    lathe(b,2.35,.7,[(-.3,1.32),(.72,1.32),(.74,1.36),(.8,1.36)],'8f4a38',28,caps=False)
    lathe(b,2.35,.7,[(.76,1.3),(.84,1.2),(.86,.4),(.96,.38),(.97,.1)],'6f8a4a',20)
    loop = [(-2.75+.42*sin(a),.1,.72+.62*(1-cos(a))/2*(1.15 if a < pi else 1.)) for a in [k*2*pi/16 for k in range(17)]]
    for p,q in zip(loop,loop[1:]):
        b.tube(p,q,.04,'e8bc3a',n=4)
    b.vertical(-3.1,.15,-.1,1.5,.03,'4f5560',n=4)
    for x,y,r,h,tone,cap in ((-1.2,-.5,.34,.3,'e9d8b8','c8402f'),(.2,-.4,.28,.26,'f0ead8','d99a2b'),
                             (.95,-.75,.22,.36,'e6c7a0','3f7a8c'),(-.4,-.9,.2,.22,'f4efe4','c8402f')):
        lathe(b,x,y,[(-.1,r),(h,r)],tone,10)
        lathe(b,x,y,[(h,1.15*r),(h+.75*r,.04*r)],cap,10)
    b.vertical(3.95,.2,-.1,1.65,.055,'b9b4c4',.045,n=6)
    for k in range(4):
        b.block(3.95,.2,.35+.38*k,.16,.16,.09,'8a5f9a')
    b.block(3.95,.2,1.66,.2,.2,.08,'c8402f')
    lamp_ = bd._spark('ffc878',6.)
    for k in range(46):
        x, y, z = track(rng.random())
        r = .017
        b.face([(x-r,y-.09,z-r+.05),(x+r,y-.09,z-r+.05),(x+r,y-.09,z+r+.05),(x-r,y-.09,z+r+.05)],lamp_)
    return b


def power_station(l):
    """Hanasaari: stepped blocks of red brick at the water's edge and a very tall chimney."""
    b = city_parts()
    m = l/120
    brick = 'a4503a'
    wall = bd.facade(brick,9*m,8*m,pane=(.3,.5),frame='bf7356',lit=.16)
    for x,y,w,d,t in ((-30,0,56,40,46),(18,-4,42,46,32),(50,2,28,34,20),(-20,-24,34,16,18)):
        b.block(x*m,y*m,t*m/2-4*m,w*m,d*m,(t+8)*m,wall)
        b.block(x*m,y*m,(t+1.4)*m,(w+1.6)*m,(d+1.6)*m,2.8*m,'d8cfc4')
    for x in (-42,-20):
        b.block(x*m,0,51*m,9*m,14*m,7*m,'b9b2a8')
    b.tube((64*m,-10*m,10*m),(24*m,-8*m,30*m),2.6*m,'8d9298',n=6)
    for k in range(9):
        r, q = 5.6*(1-.05*k), 5.6*(1-.05*(k+1))
        lathe(b,4*m,18*m,[(13.8*k*m,r*m),(13.8*(k+1)*m,q*m)],'8d8680' if k < 8 else '5b5654',10)
    for z in (122,74):
        for a in (0,2.1,4.2):
            p = turned(a,0,(4.4 if z > 100 else 5.)*m)
            b.block(4*m+p[0],18*m+p[1],z*m,2.*m,2.*m,2.*m,bd._spark('ff4a30',9.))
    return b


def icebreaker(l):
    """One of the state icebreakers at its berth: dark hull, ochre house, funnel with blue bands."""
    b = city_parts()
    m = l/100
    plan = ((-49,-8),(-40,-11.5),(20,-11.5),(38,-7),(50,0),(38,7),(20,11.5),(-40,11.5),(-49,8))
    rings(b,[[(x*m*s,y*m*s,z*m) for x,y in plan] for z,s in ((-4,.93),(1.,.95),(8.5+0,1.))],'20262f')
    b.block(-4*m,0,9.4*m,86*m,19*m,1.4*m,'6b4034')
    ochre = bd.facade('e0a63c',3.6*m,3.2*m,pane=(.36,.4),frame='f3d489',lit=.4)
    for x,w,d,z,t in ((-4,52,17,9,8),(0,38,15,17,7),(4,26,13,24,6),(8,16,17,30,5)):
        b.block(x*m,0,(z+t/2)*m,w*m,d*m,t*m,ochre)
    b.block(8*m,-8.7*m,33*m,14*m,.4*m,2.2*m,'smoke')
    for z,t,tone in ((24,5,'e0a63c'),(29,3,'2f5f9a'),(32,2,'f4efe4'),(34,3,'2f5f9a')):
        b.block(-14*m,0,(z+t/2)*m,11*m,8*m,t*m,tone)
    b.vertical(8*m,0,35*m,54*m,.8*m,'e0a63c',.4*m,n=5)
    b.vertical(34*m,0,9*m,24*m,.7*m,'e0a63c',.4*m,n=4)
    b.tube((-34*m,0,10*m),(-26*m,0,28*m),.9*m,'e0a63c',n=4)
    return b


def pitkasilta(a, c):
    """The long bridge of 1912: five flat granite arches from one shore to the other."""
    (x,d),(p,q) = a, c
    l = hypot(p-x,q-d)
    b = bd.bridge(l,.9,kind='stone',width=1.15,spans=5,stone='c4b3a2',lights=False)
    za, zc = tide(d)-.1, tide(q)-.1
    b.vs = [(u,v,z+za+(zc-za)*(u/l+.5)) for u,v,z in b.vs]
    for i in range(6):
        for s in (-1,1):
            u = (i/5-.5)*.97*l
            z = za+(zc-za)*(u/l+.5)
            b.block(u,s*.6,z+.94,.17,.17,.22,'b3a291')
            b.vertical(u,s*.6,z+1.,z+1.3,.02,'iron',n=4)
            lathe(b,u,s*.6,[(z+1.28,.02),(z+1.34,.05),(z+1.4,.02)],'honey',5)
    bd.put(b,'Pitkäsilta',(x+p)/2,(d+q)/2,0.,atan2(q-d,p-x),haze=air((d+q)/2)*.8)


group('19  •  Kruununhaka and the bays')
pavement()
bays()
pitkasilta((4.6,40.2),(10.8,49.6))
# Icebreakers rest at their berths all summer. Small sails cross the bay between them.
for u,d,l,a in ((9.9,46.5,3.1,.16),(19.6,42.,3.7,pi-.1)):
    bd.put(icebreaker(l),'Jäänmurtajat',lens.at(u,float(interp(d,*SEA)),d)[0],d,tide(d),a,haze=air(d)*.6)
for u,d,l,a in ((13.1,58.,.75,.5),(16.6,50.,.95,2.6),(22.4,56.,.8,.2),(6.6,45.,.7,2.9),(17.6,68.,.6,.4)):
    bd.put(bd.ship(l,'sail'),'Purjeet',lens.at(u,float(interp(d,*SEA)),d)[0],d,tide(d),a,haze=air(d)*.5)

# Kluuvi and Kruununhaka: the end of the empire town, turned like the streets in front of it.
def inner(x, d):
    a, t = cs*(x-origin[0])+sn*(d-origin[1]), cs*(d-origin[1])-sn*(x-origin[0])
    front = -.5 if a < -13.6 else 6.6 if a < -8.3 else 7.4 if a < 8.9 else 6.4 if a < 13.4 else 5.2 if a < 16.6 else 99.
    if t < front or -25.5 < x < -7.2 and 8.4 < d < 26:
        # The last line keeps the railway square open.
        return False
    if x > -7:
        return d < min(southern(x)-1.4,25.5)
    return d < 24.5 if x > -17.6 else d < 41


town = Kaupunginosa('Kluuvi',1812,near=8.,far=60.,shrink=.42,turn=radians(turn),storey=.82,pitch=.56,
                    cell=(11.4,9.2),street=.5,start=-4.)
town.put(railway_station(6.,5.1),-15.6,18.4,radians(turn)+.06,name='Rautatieasema',haze=air(17)*.6,flood=.3,sink=.1)
town.put(bd.skyscraper(5.6,1.7,1.5,style='stone',crown='steps',tone='d8b98c',pitch=.28,storey=.42,podium=False),
         -26.6,21.5,.3,name='Hotelli Torni',haze=air(15)*.6,flood=.12)
town.put(bd.tower(4.6,1.05,wall='a3968a',trim='bfb3a4',head='needle',cap='5f9a84',share=.52,storeys=4),
         -20.4,33.,.35,name='Kansallismuseo',haze=air(33)*.6,flood=.3)
town.reserve(-20.6,35.6,5.4,4.,.35)
town.fill(kinds=('quarter',),where=inner,walls=('f0c06a','f4e0b2','e3a07c','efe6d4','d2964e','c9cdbf','dcbf90','b9614a'),
          roofs=('3b3f46','474b52','33363c','54585f','8a4636','5f9a84','6b4038'),floors=(3,4,4,5),
          roof=('hip','gable','mansard','hip'),rise=.3,parks=.04,squares=0.,leafy=.75,lit=.4,lamps=0,frame='fbf3e2')
town.stats()


# The northern shore and Töölö, small and dense, up to the edge of the woods.
def beyond(x, d):
    if x > -7:
        return d > northern(x)+1.6*small(d) and bd._apart(TRACKS,x,d)[0] > 1.6*small(d)
    return d > 43 and lake(x,d) > 1.5 and not (x > -18 and d < 58)


def quarters(x, d):
    """Tenements up the hill, slabs along the eastern shore, parks and villas to the left."""
    if any(((x-a)/w)**2+((d-b)/l)**2 < .8 for a,b,w,l,_ in HILLS[1:3]):
        return 'copse'
    chance = noise.noise(Vector((.31*x,.27*d,5.)))
    if -7 < x < 5 and d < northern(x)+9 or 1.4 < x < 9. and d > 61:
        return 'park'
    if x > 20 and d > 62:
        return 'copse' if chance > .05 else 'estate'
    if x < -12 and d < 72:
        return 'quarter' if chance > -.2 else 'park'
    return 'park' if chance > .33 else 'estate' if chance < -.3 and d > 70 else 'quarter'


group('19  •  Kallio and Töölönlahti')
hill = Kaupunginosa('Kallio',1912,near=42.,far=101.,shrink=.3,turn=.36,storey=.36,pitch=.3,
                    cell=(9.,7.2),street=.42,start=40.)
hill.put(kallio_church(3.1),12.2,66.,.1,name='Kallion kirkko',haze=air(66)*.5,flood=.5)
for k in range(8):
    # Siltasaarenkatu climbs from the bridge straight to the church.
    hill.reserve(10.9+.17*k,51.+1.75*k,1.5-.05*k,1.9,0.)
hill.put(arena_house(3.),7.3,55.6,.18,name='Hakaniemi • Arena',haze=air(55)*.7,flood=.12)
hall = city_parts()
hall.block(0,0,.2,1.9,1.1,.7,'a24a34')
frieze(hall,0,0,[(.55,2.,1.2),(.6,1.9,1.1),(.75,1.5,.5),(.8,1.4,.3)],'6f9a84')
for i in range(7):
    opening(hall,0,-.78+.26*i,.56,.14,.15,.3,'honey',steps=3)
hill.put(hall,13.3,53.4,.12,name='Hakaniemen kauppahalli',haze=air(53)*.7)
hill.put(finlandia_hall(5.4),-15.2,55.8,.08,name='Finlandia-talo',haze=air(55)*.5,flood=.3)
hill.put(stadium_tower(3.2),-10.2,76.,.1,name='Olympiastadion',haze=air(75)*.4,flood=.42)
hill.put(fairground(),6.,78.,.12,name='Linnanmäki • Vuoristorata',haze=air(78)*.6,flood=.2)
hill.put(bd.ferris_wheel(2.5,tone='5b87a6',cabins='b9473a',spokes=14),5.2,76.6,.2,name='Linnanmäki • Rinkeli',
         haze=air(76)*.4)
hill.put(power_station(4.4),21.,59.4,.3,name='Hanasaari',haze=air(59)*.6,flood=.1)
for x,d,h,tone in ((25.8,63.6,1.25,'8a5a48'),(27.9,65.2,1.05,'7d6a5f')):
    hill.put(bd.gasometer(h,tone=tone),x,d,0.,name='Suvilahti',haze=air(63)*.7,flood=.1)
for x,d,h,w in ((15.4,55.4,1.7,.9),(17.1,56.2,2.,.9),(18.6,55.4,1.6,.9),(16.3,58.4,2.2,1.)):
    hill.put(bd.skyscraper(h,w,.55,style='slab',tone='d4cec4',pitch=.15,storey=.17),x,d,.3,name='Merihaka',haze=air(56)*.7)
for x,d,h,w,tone in ((31.4,74.,3.5,.85,'dfe3e2'),(33.6,76.,2.9,.8,'c9cdd0'),(29.6,75.5,2.6,.8,'a9805f'),
                     (35.6,74.8,2.4,.75,'e6e0d6'),(37.6,77.,3.,.8,'aeb6bd'),(32.6,79.5,2.2,.8,'d7d0c6')):
    hill.put(bd.skyscraper(h,w,w,style='stone',tone=tone,pitch=.16,storey=.17,podium=False),x,d,.35,
             name='Kalasatama',haze=air(75)*.65)
hill.put(bd.church(1.8,spires=2,wall='a34a36',trim='c0725a',roof='4a3a38',cap='5f9a84',head='dome',slim=.9,nave=.7),
         18.6,73.,.3,name='Paavalinkirkko',haze=air(73)*.65,flood=.3)
# The round house at Hakaniemi.
ring = city_parts()
lathe(ring,0,0,[(0,1.),(1.05,1.)],bd.facade('d0c4b2',.2,.21,pane=(.7,.5),frame='f0e8da',lit=.4),18)
lathe(ring,0,0,[(1.05,1.03),(1.12,1.03),(1.12,.6),(1.2,.6)],'8d8a86',18)
hill.put(ring,5.2,59.,0.,name='Ympyrätalo',haze=air(59)*.7)
for j in range(64):
    # Birches and lindens around Töölönlahti, thinner on the side that faces the viewer.
    t = j*pi/32
    r = 1.12+.1*sin(3.1*j)
    x, d = LAKE[0]+LAKE[2]*r*cos(t), LAKE[1]+LAKE[3]*r*sin(t)
    if d > LAKE[1]-2 or j%7 == 0:
        hill.trees.append((x,d,terrain(x,d),.36*small(d)*(1+.35*sin(j*5.))))
for j in range(170):
    # Kaisaniemi park runs from the station to the bay. The view over the water stays open.
    x, d = town.rng.uniform(-18.,6.), town.rng.uniform(25.,36.)
    if d < southern(x)-.6 and bd._apart(TRACKS,x,d)[0] > 1.7 and (d < 29.5 or x > -5) and town.plots.fits(x,d,.3,.3):
        r = town.rng.uniform(.3,.46)
        for k in range(4):
            a = 2.4*k+j
            hill.trees.append((x+.55*r*cos(a),d+.5*r*sin(a),terrain(x,d)+(.1,.5,.25,.85)[k]*r,r*(.62,.6,.56,.5)[k]))
for j in range(70):
    x = -6.6+.72*j
    d = northern(x)+1.2*small(northern(x))
    if d < PAINT and abs(x-10.8) > 1.:
        hill.tree(x,d,.42*small(d))
        if j%2:
            hill.spark(x,d-.7*small(d),1.4)
hill.fill(kinds=quarters,where=beyond,walls=('e0a552','e3ae95','ecd9ae','d7cfc0','b3a898','efe9dc','9a5040','d39a63'),
          roofs=('33363c','44484f','3b3f46','6b4038','a9a59e','5f9a84'),floors=(4,4,5,5),roof=('hip','flat','gable','mansard'),
          rise=.3,leafy=.8,lit=.36,lamps=1,slabs=(5,6,7,9))
hill.stats()

# Railway tracks beside the bay, with the evening trains.
yard = city_parts()
def rail_point(t, side):
    i = min(len(TRACKS)-2,int(t))
    (x,d),(p,q) = TRACKS[i:i+2]
    l = hypot(p-x,q-d)
    x, d = x+(p-x)*(t-i), d+(q-d)*(t-i)
    k = small(d)
    x, d = x-(q-TRACKS[i][1])/l*side*k, d+(p-TRACKS[i][0])/l*side*k
    return x, d, terrain(x,d)+.05
for side in (-.9,-.45,0.,.45,.9):
    for j in range(20):
        yard.tube(rail_point(j/5,side),rail_point((j+1)/5,side),.018,'b9b3ad',n=3)
for t,side,n in ((.35,-.45,5),(1.9,.45,4),(1.05,.9,3)):
    for j in range(n):
        a, c = rail_point(t+j*.2,side), rail_point(t+j*.2+.185,side)
        r = .15*small(a[1])
        for z,tone,w in ((r,'eceae4',1.),(1.75*r,'4c7f57',1.02),(2.5*r,'8d9298',.9)):
            yard.tube((a[0],a[1],a[2]+z),(c[0],c[1],c[2]+z),r*w,tone,n=4)
bd.put(yard,'Pääradan junat',0,0,0,haze=air(36)*.8)

# Pasila closes the city. Beyond it lie the woods of Haltiala and Sipoo.
for u,h,w,tone in ((2.0,1.7,1.2,'b9bfc4'),(1.35,1.25,1.,'cfc6ba'),(2.75,1.2,1.1,'a89a8c')):
    x = u/lens.scale(98.,tide(98.))
    bd.put(bd.skyscraper(h,w,.8,style='ribbon',tone=tone,pitch=.17,storey=.18,podium=False),'Pasila',x,98.,terrain(x,98.),.2,
           haze=air(98)*.8,paint=True)
bd.put(bd.tv_tower(2.6,pods=1,pod=.74,tone='c9c4bc',mast='b8503c'),'Pasilan linkkitorni',-3.6/lens.scale(96.,tide(96.)),96.,
       terrain(-6.5,96.),haze=air(96)*.6,paint=True)
bd.hills('Keskuspuisto',[(-31,.42),(-22,.56),(-15,.4),(-9,.54),(-4,.42),(1,.5),(6,.36),(12,.52),(18,.4),(24,.54),(31,.42)],
         d=113.,foot=.4005,haze=.27,sky=.08,woods=('35503f','4f6748'),canopy=.1,seed=5)
bd.hills('Haltiala',[(-31,.72),(-19,.6),(-11,.8),(-5,.66),(2,.8),(8,.66),(15,.8),(22,.62),(31,.76)],
         d=158.,foot=.3995,haze=.5,sky=.14,woods=('3a5548','50685a'),canopy=.05,seed=8)


# --- Valkosaari ------------------------------------------------------------------------------
# The islet of the yacht club at the mouth of the harbour: smooth granite, pines and birches, a walled
# lawn with the white pavilion, a red boathouse and a long jetty.
surface('Pavilion white','fff5e2',.52)
surface('Pale copper','8fc0a5',.47,.18,('6f9f88',(5.,5.,9.),.011))
surface('Falun red','a33a2a',.74,texture=('7c2c21',(9.,9.,2.),.012))
surface('Skerry','b3988a',.81,texture=('695851',(1.3,1.3,2.7),.05))
surface('Gravel walk','dccaa9',.87,texture=('bca887',(7.,7.,7.),.011))
pines = '1b3022','243d2a','2f4c33','3d5e3c','4f7247','668753','7f9a62'
for i,tone in enumerate(pines):
    foliage('Pine leaf %d'%i,tone,(pines[max(0,i-1)],(14.,13.,14.),.029))

# Heather and grass grow on the granite where a mesh says so. Algae darken it along the water.
g = bd._Graph(material('Skerry'))
stone = g.bs.inputs['Base Color'].links[0].from_socket
speck = g.noise(1.9,4.)
bent = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(.52,.9,.6),operation='MULTIPLY').outputs[0]
bent = g.node('VectorMath',bent,g.node('TexNoise',bent,None,1.1,2.).outputs[1],operation='ADD').outputs[0]
crack = g.node('TexVoronoi',bent,None,1.5,feature='DISTANCE_TO_EDGE').outputs['Distance']
stone = g.blend(g.node('MapRange',crack,.003,.024,.5,0.).outputs[0],stone,color('4a3d38'))
grass = g.blend(g.node('MapRange',g.noise(.8),.35,.65,0.,1.).outputs[0],color('56743a'),color('8a9d52'))
turf = g.math('ADD',g.node('Attribute',attribute_name='Turf').outputs['Fac'],g.math('MULTIPLY_ADD',speck,.7,-.35))
tone = g.blend(g.node('MapRange',turf,.38,.62,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0],stone,grass)
level = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
damp = g.math('MULTIPLY_ADD',speck,.12,level)
damp = g.node('MapRange',damp,.09,.19,.86,0.,interpolation_type='SMOOTHSTEP').outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(damp,tone,color('3a332d')))


def outcrop(centre, edge, height, turf, n, rings):
    """An islet as rings of points, from its middle to just below the water."""
    points, green = [xyz(*centre,height(0.,0.))], [turf(0.,0.)]
    for j in range(1,rings+1):
        for i in range(n):
            t = 2*pi*i/n
            r = edge(t)*(j/rings)**.8
            x, d = r*cos(t), r*sin(t)
            points.append(xyz(centre[0]+x,centre[1]+d,height(x,d)))
            green.append(turf(x,d))
    faces = [(0,1+i,1+(i+1)%n) for i in range(n)]
    faces += [(k+i,k+n+i,k+n+(i+1)%n,k+(i+1)%n) for k in range(1,1+(rings-1)*n,n) for i in range(n)]
    ob = mesh('Outer skerry',points,faces,'Skerry',True)
    ob.data.attributes.new(name='Turf',type='FLOAT',domain='POINT').data.foreach_set('value',green)


def garden(x, d):
    """1 on the club's lawn, 0 on the rocks."""
    return ease((WALL+.95-hypot(x-LAWN[0],d-LAWN[1]))/.85)


def islet(x, d):
    """Height of the islet. Ice has worn the rock into long smooth backs."""
    reach, _ = coast(atan2(d,x))
    q = 1-hypot(x,d)/reach
    p = Vector((.31*x+.1*d,.56*d,3.7))
    rise = .24+.86*max(0.,noise.noise(p)+.32)+.24*noise.noise(2.6*p)
    rise = .55*rise+.45*(round(rise/.22)*.22)
    rock = -.16+(rise+.16)*ease(q/.38)**.75
    k = garden(x,d)
    return rock*(1-k)+k*(.42+.02*noise.noise(Vector((x,d,1.))))


def heath(x, d):
    q = 1-hypot(x,d)/coast(atan2(d,x))[0]
    return max(1.2*garden(x,d),ease((q-.2)/.25)*(.55+.75*noise.noise(Vector((.5*x,.7*d,8.)))))


def skirt(f, lower, upper, mat):
    """The four slopes of a roof between two rectangles, each as (width, depth, height)."""
    vs = [(s*w/2,t*b/2,z) for w,b,z in (lower,upper) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f.shape(vs,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6,7)],mat)


def clubhouse(f):
    """The pavilion of 1900: two floors of white verandas, a steep copper roof and a lantern."""
    rng = Random(1900)
    w, b = 3.9,2.7
    f.box(.0,.0,.02,w+.32,b+.32,.28,'Granite')
    f.box(.0,.0,.64,w,b,.98,'Pavilion white')
    f.box(.0,.0,1.6,w-.42,b-.42,.98,'Pavilion white')
    skirt(f,(w+.28,b+.28,1.1),(w-.38,b-.38,1.29),'Pale copper')
    for i in (0,1,3):
        long, out = (w,b) if i==0 else (b,w)
        for z,h,gap,inset in ((.66,.6,.39,.0),(1.66,.46,.41,.42)):
            side = spoke(f,(out-inset)/2,i*pi/2)
            run = long-inset-.14
            n = round(run/gap)
            for j in range(n):
                x = ((j+.5)/n-.5)*run
                panel(side,x,-.011,z,.8*run/n,h,pane(rng,i==0 and rng.random()<.5))
            side.box(.0,-.014,z+.13*h,run,.026,.028,'Porcelain')
            side.box(.0,-.02,z-.5*h-.03,run+.1,.05,.045,'Porcelain')
    f.box(.0,.0,2.07,w-.26,b-.26,.09,'Porcelain')
    skirt(f,(w+.04,b+.04,2.1),(w-.62,b-.62,2.27),'Pale copper')
    skirt(f,(w-.62,b-.62,2.27),(1.3,.72,3.1),'Pale copper')
    for i,wide in ((0,1.04),(1,.86),(3,.86)):
        # A gable with a round-headed window breaks the eaves on every side.
        p = spoke(f,(b if i==0 else w)/2-.2,i*pi/2,2.06)
        p.prism([(-wide/2,.0),(wide/2,.0),(wide/2,.36),(.0,.73),(-wide/2,.36)],-.05,.8,'Pavilion white')
        for s in (-1,1):
            p.face([(s*(wide/2+.1),-.14,.31),(s*(wide/2+.1),.9,.31),(.0,.9,.82),(.0,-.14,.82)][::s],'Pale copper')
        arch(p.child(d=-.06,z=.09),.46,.16,.22,.045,'Porcelain',panes[5])
    # Balcony over the steps to the lawn.
    p = f.child(d=-b/2)
    p.box(.0,-.27,1.14,1.5,.62,.07,'Porcelain')
    rail(p.child(.0,-.55,1.17),1.44,.25,9)
    for s in (-1,1):
        p.tube((.68*s,-.52,.1),(.68*s,-.52,1.12),.045,'Porcelain',n=6)
        p.box(.72*s,-.29,1.42,.02,.5,.025,'White paint')
    panel(p,.0,-.016,.55,.5,.8,panes[3])
    for k in range(4):
        p.box(.0,-.62-.15*k,.1-.09*k,1.3,.17,.12,'Pale courses')
    # The lantern keeps watch over the fairway.
    t = f.child(z=3.04)
    t.box(.0,.0,.3,.78,.78,.72,'Pavilion white')
    for i in range(4):
        arch(spoke(t,.391,i*pi/2,.12),.44,.2,.2,.045,'Porcelain','Boat windows')
    t.box(.0,.0,.68,.92,.92,.07,'Porcelain')
    skirt(t,(1.02,1.02,.71),(.5,.5,.94),'Pale copper')
    profile(t,[(.9,.26),(1.24,.25),(1.24,.33),(1.29,.33)],'Pavilion white',8,pi/8)
    for i in range(8):
        panel(spoke(t,.243,i*pi/4),.0,-.006,1.09,.1,.2,'Boat windows')
    profile(t,[(1.28,.35),(1.34,.33),(1.47,.21),(1.62,.11),(1.8,.05),(2.3,.012)],'Pale copper',12)
    t.lump(.0,.0,2.32,.04,.04,.045,'Gold leaf',n=6)
    for x,d in ((-.95,.35),(.95,.35)):
        f.box(x,d,2.98,.24,.24,.62,'Cafe brick')
        f.box(x,d,3.3,.3,.3,.06,'Pale courses')
    f.light('Klubi',(-.5,-b/2-1.5,.75),17.,.7,'ffcf93',(.0,-b/2,1.5))
    f.light('Klubi',(w/2+1.3,-.5,.6),9.,.6,'ffcf93',(w/2,.0,1.4))


def boathouse(f):
    """Red boards, white corners, a tin roof and rails that run into the water."""
    w, b, h = 1.8,2.3,1.02
    f.box(.0,.0,h/2-.1,w,b,h+.2,'Falun red')
    f.prism([(-w/2,h),(w/2,h),(.0,h+.7)],-b/2,b,'Falun red')
    for s in (-1,1):
        f.face([(s*(w/2+.15),-b/2-.15,h-.12),(s*(w/2+.15),b/2+.15,h-.12),(.0,b/2+.15,h+.77),(.0,-b/2-.15,h+.77)][::s],
               'Tin sheet')
        f.beam((s*(w/2+.15),-b/2-.16,h-.15),(.0,-b/2-.16,h+.73),.07,.03,'Porcelain')
        for t in (-1,1):
            f.box(s*w/2,t*b/2,h/2-.05,.1,.1,h+.1,'Porcelain')
        q = f.child(s*.29,-b/2)
        panel(q,.0,-.012,.42,.56,.84,'Porcelain')
        panel(q,.0,-.02,.42,.48,.76,'Falun red')
        q.beam((-.23,-.028,.06),(.23,-.028,.78),.045,.012,'Porcelain')
        side = f.child(s*w/2,turn=90.*s)
        for x in (-.7,.0,.7):
            panel(side,x,-.012,.62,.36,.36,'Porcelain')
            panel(side,x,-.02,.62,.28,.28,panes[4])
        f.line([(s*.3,-b/2,.09),(s*.3,-b/2-1.15,.03),(s*.3,-b/2-2.3,-.52)],.026,'Tin',n=5)
    for k in range(11):
        d = .1+.2*k
        f.box(.0,-b/2-d,.04-.052*min(d,1.15)-.48*max(.0,d-1.15),.84,.11,.05,'Pier planks')
    f.tube((.0,-b/2,h+.3),(.0,-b/2-.03,h+.3),.13,'Porcelain',n=12)
    f.tube((.0,-b/2-.02,h+.3),(.0,-b/2-.04,h+.3),.095,panes[5],n=12)


def yacht(f, l, paint, cover):
    """A yacht at her berth, the sail stowed under its cover."""
    hull(f,l,.29*l,paint,'Nordic blue' if paint=='White paint' else 'Sail',.68,True,
         'Varnish' if paint=='Varnish' else 'White paint','Deck' if paint=='Varnish' else 'Pale courses')
    f.box(-.02*l,.0,.115*l,.37*l,.17*l,.075*l,'White paint')
    f.box(-.02*l,.0,.156*l,.39*l,.19*l,.012*l,'Varnish')
    for s in (-1,1):
        panel(f.child(-.02*l,s*.086*l,turn=90.*(s+1)),.0,-.002*l,.118*l,.3*l,.03*l,'Smoke glass')
    f.tube((.07*l,.0,.1*l),(.07*l,.0,1.22*l),.0115*l,'White paint',.007*l,n=5)
    f.tube((.09*l,.0,.25*l),(-.37*l,.0,.265*l),.029*l,cover,.019*l,n=6)
    f.tube((.07*l,-.09*l,.74*l),(.07*l,.09*l,.74*l),.005*l,'White paint',n=4)
    for x,z in ((.49*l,.135*l),(-.48*l,.105*l)):
        f.tube((x,.0,z),(.07*l,.0,1.19*l),.0045*l,'Cord',n=3)
    for s in (-1,1):
        f.line([(.07*l,.0,1.12*l),(.07*l,.09*l*s,.74*l),(.05*l,.125*l*s,.1*l)],.004*l,'Cord',n=3)


def jetty(f, l, rng):
    """A floating pier along the x axis with finger piers, boats, white-capped piles and one lamp."""
    f.box(l/2,.0,.09,l,.52,.12,'Oak')
    for i in range(round(l/.42)):
        f.box((i+.5)*.42,.0,.18,.4,.64,.06,'Pier planks')
    for i in range(5):
        x = .7+i*(l-1.2)/4
        for s in (-1,1):
            f.box(x,s*.92,.14,.11,1.24,.06,'Pier planks')
            f.tube((x,s*1.52,-.2),(x,s*1.52,.5),.036,'Walnut',n=6)
            f.tube((x,s*1.52,.48),(x,s*1.52,.54),.045,'White paint',n=6)
    street_lamp(f.child(l-.25,-.15,.21),.86)
    for x in (.35,2.4,4.):
        f.box(x,.24,.33,.1,.09,.26,'Nordic blue')
        f.box(x,.24,.47,.12,.11,.03,'White paint')
    gap = (l-1.2)/4
    for i,s,size,paint,cover in ((0,-1,2.7,'White paint','Nordic blue'),(1,-1,3.1,'Lapis','Sail'),(2,-1,2.6,'White paint','Scarlet'),
                                 (3,-1,2.9,'White paint','Emerald'),(1,1,2.3,'Varnish','Sail'),(3,1,2.5,'White paint','Nordic blue')):
        yacht(f.child(.7+gap*(i+.5),s*(.5+.5*size),.0,-90.*s+rng.uniform(-3.,3.)),size,paint,cover)
    skiff(f.child(.7+gap*2.5,1.42,.0,87.),1.7,'Orange',rng)
    for i in range(6):
        visitor(f.child(rng.uniform(.5,l-.6),rng.uniform(-.2,.2),.21,rng.uniform(-178.,178.)),rng)


def pine(f, h, rng):
    """A shore pine with a bare red stem that leans away from the sea, and flat tufts of needles."""
    crown = f.child(name='Crown clusters • Helsinki')
    first = len(crown.parts.faces)
    lean = rng.uniform(-.13,.13)*h,rng.uniform(.0,.12)*h
    def stem(t):
        return lean[0]*t*t,lean[1]*t*t,h*t
    f.tube((.0,.0,-.12),stem(.5),.032*h,'Walnut',.024*h,n=6)
    crown.tube(stem(.48),stem(.94),.024*h,'Mast',.011*h,n=5)
    for j in range(8):
        t = .54+.43*j/7
        a = 2.4*j+rng.uniform(-.4,.4)
        reach = h*(.3-.26*(t-.5))*rng.uniform(.6,1.) if j < 7 else .0
        x,d,z = stem(t)
        tip = x+reach*cos(a),d+reach*sin(a),z+.05*h
        if reach:
            crown.tube(stem(t-.05),tip,.011*h,'Mast',.006*h,n=4)
        r = h*rng.uniform(.13,.185)
        crown.spray(*tip,r,r,.46*r,'Pine leaf %d'%min(5,1+int(3.4*t)-1+rng.randint(0,1)),rng)
    crown.finish_crown(first)


def birch(f, h, r, rng):
    crown = f.child(name='Crown clusters • Helsinki')
    first = len(crown.parts.faces)
    linden(f,h,r,rng)
    crown.finish_crown(first)


def valkosaari():
    rng = Random(1861)
    outcrop(ISLE,lambda t: coast(t)[0]+.03,islet,heath,150,19)
    f = Frame('Valkosaari',*ISLE)
    lawn = f.child(*LAWN)
    # The round wall: two courses of granite and a pale coping.
    n = 24
    for k in range(n):
        a = radians(158.+162.*(k+.5)/n)
        p = lawn.child(WALL*cos(a),WALL*sin(a),.0,a*180./pi+90.)
        for row,(z,h,out) in enumerate(((-.12,.3,.05),(.17,.27,.02))):
            p.box(.0 if row else .1,-out,z,.403,.26,h-.012,rng.choice(('Granite','Ash grey','Granite','Mica')))
        p.box(.0,-.02,.35,.402,.34,.1,'Pale courses')
    # A gravel walk leads from the jetty past the steps to the boathouse.
    way = [(-3.25,-.45),(-2.6,-1.2),(-1.5,-1.75),(-.3,-1.95),(.9,-1.85),(2.1,-1.55),(3.3,-1.2),(4.6,-.95),(6.,-.95)]
    ts = [i/4 for i in range(4*len(way)-3)]
    way = [(float(interp(t,range(len(way)),[p[0] for p in way])),float(interp(t,range(len(way)),[p[1] for p in way]))) for t in ts]
    sides = []
    for i,(x,d) in enumerate(way):
        (p,q),(u,v) = way[max(0,i-2)],way[min(len(way)-1,i+2)]
        l = hypot(u-p,v-q)
        sides.append([(LAWN[0]+x-s*(v-q)/l*.2,LAWN[1]+d+s*(u-p)/l*.2) for s in (-1,1)])
    walk = f.child(name='Gravel')
    for a,b in zip(sides,sides[1:]):
        walk.face([(*p,islet(*p)+.04) for p in (a[0],b[0],b[1],a[1])],'Gravel walk')
    clubhouse(lawn.child(.75,.55,.4,-17.))
    boathouse(f.child(4.1,-1.5,.38,14.))
    jetty(Frame('Valkosaari • laituri',ISLE[0]+LAWN[0]-WALL+.3,ISLE[1]+LAWN[1]-.6,.0,184.),5.6,rng)
    for a in (171.,193.,216.,240.,264.,288.,311.):
        x, d = (WALL-.36)*cos(radians(a)),(WALL-.36)*sin(radians(a))
        if a in (216.,288.):
            ensign(lawn.child(x,d,.41,8.),1.95,.66)
        else:
            lawn.tube((x,d,.4),(x,d,2.1),.02,'White paint',.012,n=5)
            lawn.lump(x,d,2.12,.028,.028,.03,'Gilt',n=5,bands=2)
    for x,d,cloth in ((-1.9,-1.55,'Nordic blue'),(-1.1,-2.35,'Sail'),(1.5,-2.2,'Nordic blue'),(.4,-2.65,'Sail')):
        parasol(lawn.child(x,d,.42,rng.uniform(.0,88.)),cloth,.43,rng)
    for i in range(17):
        a, r = rng.uniform(3.,5.6),rng.uniform(1.8,3.)
        visitor(lawn.child(r*cos(a),r*sin(a),.42,rng.uniform(-178.,178.)),rng)
    for x,d,s in ((-6.55,.1,.42),(-6.2,.45,.5),(-6.75,.45,.3),(-.6,-3.2,.4),(-.3,-3.45,.36),(.15,-3.35,.46),(-.05,-2.75,.3),(.6,-3.5,.3)):
        f.lump(x,d,.12,s,.8*s,.7*s,rng.choice(('Granite','Mica')),rng,n=7)
    for i in range(22):
        # Loose blocks along the shore.
        t = rng.uniform(-1.35,2.35)
        r = coast(t)[0]*rng.uniform(.9,1.02)
        x, d, s = r*cos(t),r*sin(t),rng.uniform(.1,.27)
        f.lump(x,d,max(-.04,islet(x,d))+.2*s,s,.8*s,.62*s,rng.choice(('Granite','Mica','Ash grey')),rng,n=6)
    # Lilacs beside the house.
    crown = f.child(name='Crown clusters • Helsinki')
    for x,d in ((-4.55,-1.35),(-4.3,-.9),(.0,-1.4),(.25,-.75),(-4.75,-.1)):
        first = len(crown.parts.faces)
        z = islet(x,d)
        crown.spray(x,d,z+.2,.34,.32,.3,'Lime leaf %d'%rng.choice((2,3,3)),rng)
        crown.finish_crown(first)
        for k in range(9):
            a = 2.4*k
            f.lump(x+.25*cos(a),d-.14+.18*sin(a),z+.3+.05*(k%3),.045,.045,.06,'Lilac',n=5,bands=2)
    trees = f.child(name='Valkosaari • puut')
    for x,d,h,r in ((-5.6,2.1,2.3,.72),(-4.5,2.75,2.7,.8),(-3.3,2.95,2.5,.76),(-2.1,3.2,2.8,.84),(.1,2.75,2.5,.75),
                    (1.5,2.35,2.2,.7),(2.6,.9,2.,.62)):
        birch(trees.child(x,d,islet(x,d)-.03),h,r,rng)
    for x,d,h in ((-6.2,1.2,2.1),(-1.0,3.3,3.1),(1.1,3.,2.9),(2.9,2.3,2.7),(5.9,.9,2.3),(6.3,-.2,1.8),(5.3,1.7,2.6)):
        pine(trees.child(x,d,islet(x,d)-.03),h,rng)


def ryssansaari():
    """A bare skerry with a red cabin, one pine and the white mark that shows the way in."""
    def height(x, d):
        q = 1-hypot(x,d)/skerry_coast(atan2(d,x))
        p = Vector((.5*x,.8*d,1.3))
        return -.16+(.62+.45*noise.noise(p)+.12*noise.noise(3*p))*ease(q/.6)**.8
    outcrop(SKERRY,skerry_coast,height,lambda x,d: .1+.8*noise.noise(Vector((1.1*x,1.3*d,4.))),64,9)
    rng = Random(1809)
    f = Frame('Valkosaari',*SKERRY)
    hut = f.child(.35,.12,height(.35,.12)-.04,-13.)
    hut.box(.0,.0,.24,.92,.62,.62,'Falun red')
    hut.child(turn=90.).prism([(-.31,.54),(.31,.54),(.0,.82)],-.46,.92,'Falun red')
    for s in (-1,1):
        hut.face([(-.54,-.4*s,.48),(.54,-.4*s,.48),(.54,.0,.87),(-.54,.0,.87)][::s],'Tin sheet')
        panel(hut,.27*s,-.316,.32,.22,.24,'Porcelain')
        panel(hut,.27*s,-.324,.32,.16,.18,panes[5])
    panel(hut,.0,-.316,.24,.18,.42,'Porcelain')
    hut.box(.3,.1,.86,.13,.13,.24,'Cafe brick')
    pine(f.child(-.75,.35,height(-.75,.35)-.05),1.7,rng)
    x, d = 1.5,-.1
    mark = f.child(x,d,height(x,d)-.05)
    for a in range(3):
        mark.tube((.2*cos(2.1*a),.2*sin(2.1*a),.0),(.0,.0,1.1),.02,'White paint',n=4)
    mark.face([(-.2,-.03,.72),(.2,-.03,.72),(.0,-.03,1.2)],'White paint')
    mark.face([(-.07,-.04,.74),(.07,-.04,.74),(.07,-.04,.95),(-.07,-.04,.95)],'Scarlet')
    f.box(-.2,-1.25,.12,.34,1.1,.06,'Pier planks')
    skiff(f.child(-.75,-1.45,.0,96.),1.2,'Teal',rng)


def cabin(f, x0, x1, wide, z0, z1, wall, count, glass, roof='White paint', brim=.07):
    """A deckhouse with a row of windows on both sides, one at either end, and a thin roof."""
    f.box((x0+x1)/2,.0,(z0+z1)/2,x1-x0,wide,z1-z0,wall)
    f.box((x0+x1)/2,.0,z1+.02,x1-x0+2*brim,wide+2*brim,.045,roof)
    step, z = (x1-x0-.08)/count,z0+.56*(z1-z0)
    for s in (-1,1):
        side = f.child((x0+x1)/2,s*wide/2,turn=90.*(s+1))
        for j in range(count):
            panel(side,(j-(count-1)/2)*step,-.009,z,.7*step,.46*(z1-z0),glass[j%len(glass)])
        end = f.child(x0 if s<0 else x1,turn=90.*s)
        for j in (-1,1):
            panel(end,.25*wide*j,-.009,z,.34*wide,.46*(z1-z0),glass[(j+1)//2])


def steamship():
    """An old coastal steamer on her way to Porvoo: white, two decks, a buff funnel with a black top."""
    f, l, b = afloat('Eteläsatama • höyrylaiva','steamer')
    rng = Random(1912)
    warm = 'Boat windows','Boat windows','Smoke glass'
    hull(f,l,b,'White paint','White paint',.72,True)
    cabin(f,-2.2,1.55,.88,.32,.76,'White paint',12,warm,'Varnish',.09)
    for s in (-1,1):
        rail(f.child(-.33,.5*s,.8),3.8,.2,12,wood=True)
        f.lump(-1.35,.44*s,1.34,.4,.12,.1,'White paint',n=8)
        f.lump(-1.35,.44*s,1.38,.36,.1,.09,'Canvas',n=8)
        for x in (-1.65,-1.05):
            f.line([(x,.5*s,.8),(x,.54*s,1.42),(x,.42*s,1.5)],.018,'White paint',n=4)
        f.lump(1.17,.46*s,1.32,.035,.04,.035,'Signal green' if s<0 else 'Signal red',n=6)
    cabin(f,-1.6,.2,.6,.8,1.2,'Varnish',6,warm)
    cabin(f,.75,1.35,.72,.8,1.26,'Varnish',3,('Boat windows','Smoke glass'))
    f.box(-2.15,.0,1.3,.95,.86,.03,'Canvas')
    for x in (-2.55,-1.75):
        for s in (-1,1):
            f.tube((x,.4*s,.8),(x,.4*s,1.3),.014,'White paint',n=4)
    f.tube((.42,.0,.8),(.34,.0,1.84),.19,'Mustard',n=14)
    f.tube((.34,.0,1.84),(.325,.0,2.06),.195,'Black paint',n=14)
    f.tube((.2,.0,1.1),(.1,.0,2.02),.022,'Tin',n=5)
    for s in (-1,1):
        f.tube((.98,.27*s,1.3),(.98,.27*s,1.5),.05,'White paint',n=6)
        f.tube((.98,.27*s,1.48),(1.08,.27*s,1.53),.055,'Scarlet',.075,n=6)
    f.tube((1.95,.0,.35),(1.86,.0,2.8),.034,'Mast',.017,n=6)
    f.tube((-2.35,.0,.8),(-2.45,.0,2.45),.03,'Mast',.015,n=6)
    for a,c in (((1.87,.0,2.75),(2.72,.0,.72)),((1.87,.0,2.75),(-2.45,.0,2.4)),((-2.45,.0,2.4),(-2.6,.0,.6))):
        f.tube(a,c,.008,'Cord',n=3)
    for i in range(1,12):
        t = i/12
        f.lump(1.87-4.32*t,.0,2.72-.35*t-.16*sin(pi*t),.026,.026,.032,'Lamp glass',n=5,bands=2)
    ensign(f.child(-2.62,.0,.5,170.),.85,.5)
    for i in range(9):
        visitor(f.child(rng.uniform(-2.5,1.9),rng.choice((-.41,.41))+rng.uniform(-.03,.03),.8 if i<6 else .4,
                        rng.uniform(-178.,178.)),rng)
    s = 1 if cos(radians(UNDERWAY['steamer'][2]))<0 else -1
    for x in (-1.4,.9):
        f.light('Steamer saloon',(x,.95*s,.7),3.4,.24,'ffb35f')


def shuttle():
    """The water bus between the market and the islands. The upper deck is open."""
    f, l, b = afloat('Eteläsatama • vesibussi','shuttle')
    rng = Random(1969)
    hull(f,l,b,'White paint','Nordic blue',.6,True)
    cabin(f,-1.3,.95,.8,.22,.62,'White paint',6,('Boat windows','Boat windows','Smoke glass'),brim=.09)
    f.box(-.17,.0,.27,2.27,.815,.06,'Nordic blue')
    cabin(f,.5,.98,.6,.65,1.02,'White paint',2,('Smoke glass','Boat windows'),'Nordic blue')
    for s in (-1,1):
        rail(f.child(-.5,.42*s,.66),1.86,.22,8)
    rail(f.child(-1.42,.0,.66,90.),.82,.22,4)
    for j in range(4):
        x = -1.2+.38*j
        f.box(x,.0,.76,.09,.68,.05,'Orange')
        f.box(x-.05,.0,.83,.03,.68,.13,'Orange')
        for s in (-1,1):
            if rng.random()<.8:
                visitor(f.child(x+.02,.17*s,.72,90.),rng,.23,True)
    for x in (-1.36,-.42):
        for s in (-1,1):
            f.tube((x,.38*s,.66),(x,.38*s,1.16),.014,'White paint',n=4)
    f.box(-.89,.0,1.17,1.08,.86,.035,'Nordic blue')
    f.tube((.72,.0,1.04),(.69,.0,1.52),.016,'White paint',.01,n=5)
    f.lump(.69,.0,1.53,.028,.028,.032,'Lamp glass',n=5)
    ensign(f.child(-1.6,.0,.36,165.),.7,.42)
    f.light('Vesibussi',(-.3,-.95,.6),2.6,.22,'ffb35f')


def gull(p, a, span):
    """Bent wings and a short body."""
    along, across = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
    f = Frame('Lokit')
    for s in (-1,1):
        elbow = p+across*s*span*.24+up*.09*span
        tip = p+across*s*span*.5-along*.12*span-up*.03*span
        for face in ((p+along*.09*span,elbow+along*.07*span,elbow-along*.08*span,p-along*.08*span),
                     (elbow+along*.07*span,tip,elbow-along*.08*span)):
            for k in (1,-1):
                f.parts.add(face[::k],[tuple(range(len(face)))],'White paint')
    f.parts.add([p+along*.17*span,p-along*.05*span+up*.03*span,p-along*.22*span,p-along*.05*span-up*.035*span],
                [(0,1,2,3),(3,2,1,0)],'Tin')


def tickets():
    """The kiosk for the island boats on the wide end of Eteläranta, and people waiting."""
    rng = Random(1865)
    f = Frame('Eteläranta • lippukioski',-19.5,-39.7,quay,52.)
    f.box(.0,.0,.42,1.3,.8,.84,'White paint')
    f.box(.0,.0,.12,1.33,.83,.24,'Nordic blue')
    f.box(.0,.0,.9,1.6,1.1,.08,'Nordic blue')
    for s in (-1,1):
        panel(f,.31*s,-.412,.56,.44,.36,panes[5])
        f.box(.31*s,-.47,.36,.5,.14,.03,'Varnish')
        side = f.child(.65*s,turn=90.*s)
        panel(side,.0,-.012,.5,.5,.5,'Canary')
    f.face([(-.75,-.56,.82),(.75,-.56,.82),(.75,-.95,.68),(-.75,-.95,.68)][::-1],'Canvas')
    f.light('Lippukioski',(.2,-1.2,.7),5.,.3,'ffc27a')
    for i in range(7):
        visitor(f.child(-.35+.12*(i%2),-.72-.24*i,.0,rng.uniform(150.,210.)),rng)
    for i in range(13):
        visitor(f.child(rng.uniform(-3.4,3.2),rng.uniform(-3.,1.4),.0,rng.uniform(-178.,178.)),rng)


def galeas():
    """A wooden coastal trader crossing the steamer's wake. The foremast
    carries the larger gaff sail. The smaller mizzen is tanned canvas."""
    f,l,b = afloat('Eteläsatama • kaljaasi','galeas')
    hull(f,l,b,'Tar','Canvas',.928,True)
    rng = Random(1947)
    for s in (-1,1):
        # Planking, bulwark and a short waist rail that follows the sheer.
        curve = [(-2.143,.413,.558),(-1.824,.449,.512),(-1.056,.487,.472),
                 (-.198,.497,.453),(.748,.459,.469),(1.616,.341,.575),(2.058,.151,.672),(2.366,.014,.822)]
        for h,r,m in ((0.,.028,'Varnish'),(.135,.016,'Canvas')):
            f.line([(x,s*d,z+h) for x,d,z in curve],r,m,n=5)
        for (x,d,z),(X,D,Z) in zip(curve,curve[1:]):
            for t in (0.,.333,.667):
                u,v,w = x+t*(X-x),s*(d+t*(D-d)),z+t*(Z-z)
                f.tube((u,v,w-.02),(u,v,w+.146),.011,'Varnish',n=4)
        for i in range(9):
            x = (i-4)*.354
            edge = s*(.494-.027*x*x-.027*x)
            f.tube((x,edge,.34),(x,edge+.037*s,.34),.047,'Gilt',n=9)
            f.tube((x,edge+.033*s,.34),(x,edge+.044*s,.34),.036,'Boat windows',n=7)
        lifering(f.child(-1.443,s*.485,.464),.099)
        f.lump(1.43,s*.381,.738,.033,.033,.045,'Signal red' if s>0 else 'Signal green',n=6)
    cabin(f,-1.964,-1.155,.568,.412,.846,'Varnish',4,('Smoke glass','Boat windows'),'White paint',.068)
    f.box(-.074,0,.429,1.033,.492,.137,'Varnish')
    for i in range(7):
        f.box(-.48+i*.139,0,.515,.098,.423,.055,'Smoke glass' if i%3 else 'Boat windows')
    for x in (-.766,.584,1.293):
        visitor(f.child(x,-.252,.413,rng.uniform(-39.,26.)),rng,.293)
    ensign(f.child(-2.208,0,.452,178.),.941,.584)

    def cloth(tack,clew,throat,peak,belly,colour):
        """Loft the panels from foot to head, with a hollow leech and full belly."""
        def at(i,j):
            u,v = i/8,j/8
            w = ((1.-u)*(1.-v),u*(1.-v),(1.-u)*v,u*v)
            x,y,z = [sum(k*p[axis] for k,p in zip(w,(tack,clew,throat,peak))) for axis in range(3)]
            return (x+.032*u*sin(pi*v),y-belly*sin(pi*u)*(1.-.68*v)*(.51+.49*sin(pi*v)),z-.058*sin(pi*u)*(1.-v))
        for i in range(8):
            for j in range(8):
                vs = [at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
                if j==7 and throat==peak:
                    vs.pop()
                f.face(vs,colour)
        for i in (0,2,4,6,8):
            f.line([at(i,j) for j in range(9)],.005,'Canvas' if colour=='Sail' else 'Cord',n=3)
        f.line([at(i,0) for i in range(9)],.009,'Cord',n=4)

    for x,h,w,z,colour in ((.954,4.761,1.743,1.064,'Sail'),(-.962,3.857,1.437,1.25,'Tanbark')):
        f.tube((x,0,.318),(x-.084,0,h),.057,'Mast',.024,8)
        f.tube((x-.078,0,h-.343),(x-.085,0,h+.046),.029,'White paint',.021,6)
        f.lump(x-.086,0,h+.056,.027,.027,.039,'Lamp glass',n=5)
        # Boom, gaff, throat halyard and shrouds.
        tack,clew = (x-.049,0,z),(x-w,-.316,z+.128)
        throat,peak = (x-.085,0,h*.689),(x-w*.827,-.245,h-.572)
        f.tube(tack,clew,.039,'Varnish',.026,6)
        f.tube(throat,peak,.035,'Mast',.025,6)
        f.line([throat,(x-.085,0,h-.269),peak],.009,'Cord',n=4)
        cloth(tack,clew,throat,peak,.281,colour)
        cloth((x-.112,0,h*.705),(peak[0]+.147,-.223,peak[2]-.049),
              (x-.117,0,h-.285),(x-.117,0,h-.285),.099,'Flax')
        for s in (-1,1):
            for k in range(3):
                f.tube((x-.066,0,.72*h),(x-.4+.181*k,s*.458,.473),.009,'Cord',n=4)
            f.tube((x-.085,0,h-.215),(x-.205,s*.452,.483),.006,'Cord',n=4)
    f.tube((1.523,0,.572),(3.139,0,1.033),.054,'Varnish',.023,7)
    f.line([(2.312,0,.271),(3.139,0,1.033),(.864,0,4.693),(-1.047,0,3.703),(-2.18,0,.624)],
           .009,'Cord',n=4)
    cloth((2.965,0,1.102),(1.688,-.162,1.17),(.944,0,4.472),(.944,0,4.472),.204,'Sail')
    cloth((2.131,.042,.863),(1.128,-.083,1.056),(.948,.056,3.312),(.948,.056,3.312),.173,'Flax')
    f.light('Kaljaasi • perä',(-1.698,-.29,1.002),2.96,.12,'ffd293')
    f.light('Kaljaasi • kansi',(.06,-.26,.767),2.13,.146,'ffbf7d')


def traffic():
    steamship()
    shuttle()
    galeas()
    rng = Random(552)
    f, l, _ = afloat('Eteläsatama • purjeet','launch')
    skiff(f,l,'Varnish',rng,True)
    for vessel in ('sloop','ketch','dinghy'):
        f, l, _ = afloat('Eteläsatama • purjeet',vessel)
        cutter(f,l)
    for u,top,h,a,span in ((-3.4,.86,2.2,.4,.62),(-1.9,.845,2.8,.9,.6),(5.6,.64,2.6,2.6,.55),(9.2,.67,2.9,2.9,.55),
                           (12.4,.74,2.4,.2,.58),(13.1,.752,2.7,.5,.58),(-7.2,.83,1.9,-.4,.6)):
        x, d = on_water(u,top)
        gull(xyz(x,d,h),a,span)


group('21  •  Valkosaari')
valkosaari()
ryssansaari()
group('22  •  On the water')
tickets()
traffic()
finish()
