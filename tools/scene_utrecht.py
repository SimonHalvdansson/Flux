"""Utrecht. The Domtoren and Oudegracht, with cafés on the medieval wharves."""
from math import cos, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from city_kit import city_parts
from civic import lathe
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, distance, target = 12.127, 231.471, 5.343
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd
origin, turn = (-2.789,.191), 26.191
cs, sn = cos(radians(turn)), sin(radians(turn))
high, low = 1.273, .183
channel, edge = 2.284, 3.713
city = Frame('Oudegracht',*origin,.0,turn)
dom = city.child(6.467,2.213,high,name='Domtoren')
joint, swing = -17.416, -34.33
miter = sin(radians(swing*.5))/cos(radians(swing*.5))
bend = city.child(d=joint,turn=swing,name='Twijnstraat')


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the stone courses with the walls, including on the bend."""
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


ashlar('Drachenfels','dab995','ae7c57','79513c',dom,.079)
ashlar('Tuff','e1ba92','99684b','665342',dom,.091)
ashlar('Weser stone','ffe0b3','ce9e71','986845',dom,.077)
ashlar('Yellow glaze','d6a464','a77741','785331',dom,.061,True)
ashlar('Wharf brick','b96041','783b2e','bf9882',city,.047,True)
ashlar('Baksteen','bf5731','872e1f','81523e',city,.049,True)
ashlar('Spiegel','8d3726','542723','a0846e',city,.053,True)
ashlar('Pink brick','d3876e','ad6041','d8b497',city,.051,True)
ashlar('Wharf bend','a75635','763427','b88e7b',bend,.051,True)
for name,tone,shade in (
        ('Porcelain','fff9e6','f4e1c2'), ('White lime','fff4df','f1d6b3'),
        ('Limestone','eacdb3','b39887'), ('Pale courses','eedccb','d2b697'),
        ('Sandstone','f5d6a9','bd9067'), ('Ash grey','a49b96','77706b'),
        ('Porphyry','a0675a','704033'), ('Basalt','73677a','473f48'),
        ('Arch shade','342325','151119'), ('Pitch','3d2f29','231e19'),
        ('Maroon','b9472b','743121'), ('Clay','d47444','a35329'),
        ('Ochre wash','f0c998','ce9978'), ('Pale blue','bfd7e1','86a6b4'),
        ('Rose','f2a68b','d57c60'), ('Seafoam','c1d0bf','7d9784'),
        ('Celadon','a3bfa4','688775'), ('Cream paint','fff1cc','f2d39d'),
        ('Butter','fff1bd','efb965'), ('Blue grey','829bad','4d6475'),
        ('Coral','e77056','c43d2c'), ('Wine','bd402a','7d221f'),
        ('Albero','f6bc47','d89429'), ('Oxblood','922c20','581c1c'),
        ('Pavement','b5a6a1','867b74'), ('Slate','7a6f6d','4d484d'),
        ('Cobble','c4b8b0','958b88'), ('Grey stone','9e9391','6b615d'),
        ('Mast','c88943','7b4828'), ('Cedar','ae7648','874e2a'),
        ('Walnut','72401f','2e1810'), ('Wicker','bf7848','734023')):
    surface(name,tone,.732,texture=(shade,(9.,11.,18.),.021))

for name,tone,shade in (
        ('Carved stone','ffe4ca','e1c8a6'), ('Buff','edc99d','bf8c5f'),
        ('Cornice','f7ddba','d0ad88'), ('Old stone','927154','513f33'),
        ('Moulding','ffe4b9','dcb481'), ('Carving','eabe8a','af8157'),
        ('Shadow','a4805d','765137'), ('Hollow','684b38','2b2627'),
        ('Russet tile','d35c2e','923619'), ('Dark tile','b05539','722b20'),
        ('Fresh tile','e0723a','b64923'), ('Sienna','ce8651','a06441'),
        ('Bark','645139','392725'), ('Trunk','47352e','2a201c')):
    surface(name,tone,.729,texture=(shade,(13.,12.,19.),.017))

surface('Bronze','846439',.347,.569,('3a3128',(7.,6.,12.),.013))
surface('Old copper','445a4e',.417,.373,('273932',(7.,8.,11.),.019))
surface('Cast brass','d5a953',.337,.449)
surface('Relief','ffdfaf',.698,texture=('c9a17e',(11.,13.,12.),.023))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Clock dial','fff0b7',.396,.128,glow=.438)
surface('Enamel','1b2232',.258,.293)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Smoke glass','273746',.269,.467)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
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
surface('Azure','5678ca',.571)
surface('Indigo','3a467f',.426)
surface('Tangerine glaze','ff7b0f',.443,glow=.196)
surface('Marmalade','f4a925',.433,glow=.173)
surface('Bougainvillea','d71066',.479,glow=.133)
surface('Bougainvillea light','ff4f79',.494,glow=.19)
surface('Lemon grass','a1ab33',.743)
surface('Green shutters','265b46',.684,texture=('122f27',(3.,8.,26.),.012))
surface('Terracotta','ba633d',.614,texture=('894226',(8.,8.,11.),.022))
for family,tones in (
        ('Linden',('12311f','21461d','3a6222','4b6b28','6d8f31','a2b338','d7d854')),
        ('Elm',('19291a','2e4222','436323','638224','7c9230','9faf3b','ccd361'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(14.,13.,14.),.029))
        leaves.append(name)
    haze(leaves,7.,33.,.262)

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

haze(panes+['Rose','Ochre wash','Pale blue','Butter','Seafoam','Celadon','Cream paint',
            'Fresh tile','Clay','Dark tile','Russet tile','Wine','Albero','Coral','Maroon',
            'White lime','Blue grey'],7.,33.,.421)

surface('Clock green','143e34',.293,.268)
surface('Lead','45495a',.41,.257,('1d2532',(7.,6.,14.),.021))
surface('Mortar','ba9277',.661)
surface('Geranium','ee1833',.545,glow=.143)
surface('Parasol','d42436',.687,glow=.103)
surface('Old green','134135',.423)
surface('Canal blue','153752',.446)
surface('Cornflower','2963a9',.521)
surface('Petrol','487d81',.373)
haze(['Baksteen','Spiegel','Pink brick','Wharf bend','Lead','Wharf brick'],8.,33.,.349)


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



def rail(f,w,h,n,mat='Cast iron',cap=None):
    for i in range(n+1):
        u = w*(i/n-.5)
        f.box(u,.0,.5*h,.019,.019,h,mat)
    for z in (.231*h,h):
        f.box(.0,.0,z,w+.019,.023,.023,(cap or mat) if z==h else mat)


def visitor(f,rng,h=.201,seated=False):
    h *= rng.uniform(.857,1.134)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint',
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

def lamp(f,h=.799,twin=False,light=True):
    tone = 'Cast iron'
    profile(f,[(.0,.059),(.061,.059),(.073,.046),(.149,.031),(.177,.032),
               (.193,.023),(.243,.019),(h-.077,.011),(h,.013)],tone,7)
    for s in ((-1,1) if twin else (0,)):
        if s:
            f.line([(.0,.0,h-.207),(.116*s,.0,h-.147),(.134*s,.0,h+.019)],.012,tone,n=5)
            f.tube((.0,.0,h-.11),(.133*s,.0,h-.08),.009,'Tin',n=4)
        cap = f.child(.134*s,.0,h)
        cap.tube((.0,.0,-.014),(.0,.0,.019),.024,tone,.044,n=6)
        cap.tube((.0,.0,.019),(.0,.0,.131),.039,'Lamp glass',.057,n=6)
        cap.tube((.0,.0,.131),(.0,.0,.173),.071,tone,.016,n=6)
        cap.lump(.0,.0,.181,.014,.014,.023,'Gilt',n=5,bands=2)
    if light:
        f.light('Lantaarn',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Cedar')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Walnut')



def spandrel(f, width, head, rise, thickness, mat, pointed=False, n=10, lintel=.098):
    """Solid stone above a passable opening, including the curved soffit."""
    z1 = head+rise+lintel
    mesh, faces = [], []
    for i in range(n+1):
        t = 2.*i/n-1.
        h = (1.-abs(t)**1.31)**.793 if pointed else sqrt(max(0.,1.-t*t))
        z = head+rise*h
        x = t*width*.5
        mesh.extend(((x,0.,z),(x,0.,z1),(x,thickness,z1),(x,thickness,z)))
        if i:
            for j in range(4):
                a,b = 4*(i-1)+j,4*(i-1)+(j+1)%4
                faces.append((a,a+4,b+4,b))
    faces += [(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)]
    f.shape(mesh,faces,mat)


def clock(f, r, warm=True):
    # Ring of gold mosaic, enamel marks and two separately turned hands.
    field, ink = ('Clock dial', 'Enamel') if warm else ('Clock green', 'Gilt')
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


def bell(f,r):
    """A cast bell, with a pronounced lip, stock and hanging clapper."""
    f.box(.0,.0,.471*r,2.49*r,.431*r,.31*r,'Walnut')
    profile(f,[(-.891*r,.931*r),(-.827*r,.991*r),(-.706*r,.967*r),
               (-.546*r,.776*r),(.057*r,.537*r),(.224*r,.439*r),(.26*r,.314*r)],
            'Bronze',12,closed=True)
    profile(f,[(-.779*r,r),(-.673*r,r*.981)],'Cast brass',12)
    f.tube((.0,.0,-.847*r),(.0,.0,-1.139*r),.083*r,'Pitch',n=6)
    f.lump(.0,.0,-1.083*r,.176*r,.176*r,.198*r,'Cast brass',n=6)


def pin(f,z,h,r,main=False):
    f.box(.0,.0,z+h*.311,1.27*r,1.27*r,h*.664,'Tuff')
    f.box(.0,.0,z+h*.551,1.51*r,1.51*r,h*.069,'Carved stone')
    f.tube((0.,0.,z+h*.594),(0.,0.,z+h),r,'Weser stone',.061*r,n=4)
    if main:
        f.lump(.0,.0,z+h,r*.167,r*.167,r*.21,'Carving',n=5,bands=2)
        for i in range(3):
            v = z+(.661+.099*i)*h
            f.box(.0,.0,v,(1.341-i*.379)*r,.334*r,.05*h,'Cornice')


def parapet(f,w,height,n,major=True):
    """Pierced gutter rail. Corner shafts are shared between adjacent sides."""
    for z in (.029,height-.029):
        f.box(.0,.0,z,w,.073,.054,'Cornice')
    pitch = w/n
    for i in range(n):
        x = -.5*w+pitch*i
        if i==0:
            pin(f.child(x),-.057,.632 if major else .469,.107 if major else .069,major)
        elif i==n//2:
            pin(f.child(x),-.03,.399,.061)
        else:
            f.box(x,.0,height*.481,.033,.036,height-.049,'Carved stone')
        for s in (-1,1):
            f.beam((x+(.5+s*.482)*pitch,.0,height*.523),
                   (x+pitch*.5,.0,height-.043),.021,.032,'Moulding')


def upper_square():
    """Four pierced galleries above the central bell chamber and its oak baffles."""
    f = dom.child(z=4.103)
    r, a = .911, .281
    f.box(.0,.0,.071,2*r,2*r,.141,'Tuff')
    f.box(.0,.0,2.979,2*r,2*r,.189,'Tuff')
    for s in (-1,1):
        for q in (-1,1):
            f.box((r+a)*.5*s,(r+a)*.5*q,1.561,r-a,r-a,2.961,'Drachenfels')
    for i in range(4):
        g = f.child(turn=i*90.)
        ac = g.child(d=-r,z=.102)
        spandrel(ac,.563,2.357,.427,.587,'Weser stone',True,10,.116)
        arch(ac,.556,2.349,.436,.071,'Cornice',pointed=True,deep=True)
        for j in range(5):
            z = .309+.166*j
            ac.box(.0,.054,z,.556,.087,.064,'Pitch')
            ac.box(.0,-.007,z-.016,.561,.044,.034,'Cedar')
        for s in (-1,1):
            p = ac.child(.562*s)
            arch(p,.369,2.411,.363,.053,'Moulding','Tuff',n=8,pointed=True)
            panel(p,0.,-.014,.449,.364,.819,'Yellow glaze')
            p.box(0.,-.037,1.211,.039,.045,2.329,'Limestone')
            for q in (-1,1):
                a1 = p.child(q*.086,-.025,2.113)
                arch(a1,.153,.157,.119,.017,'Limestone','Hollow',n=4,pointed=True)
            ac.box(.327*s,-.053,1.371,.054,.087,2.693,'Weser stone')
            ac.box(.796*s,-.043,1.348,.053,.079,2.681,'Weser stone')
            ac.box(.327*s,-.067,2.334,.078,.124,.053,'Carved stone')
            panel(ac,.144*s,.156,1.569,.269,1.141,'Arch shade')
        ac.box(.0,-.079,.948,1.597,.101,.061,'Carved stone')
        ac.box(.0,-.057,2.243,.541,.081,.036,'Cornice')
        ac.box(.0,-.013,2.431,.031,.056,.351,'Moulding')
        for s in (-1,1):
            arch(ac.child(.129*s,-.029,2.241),.219,.106,.174,.024,'Cornice',
                 n=6,pointed=True)
        clock(ac.child(d=-.137,z=1.402),.326,False)
        ac.box(-.884,-.017,1.331,.123,.131,2.743,'Drachenfels')
        ac.box(-.861,-.059,1.334,.047,.093,2.757,'Carved stone')
        parapet(g.child(d=-.957,z=3.161),1.914,.237,10)
        if i in (0,3):
            ac.light('Klokkenstoel',(-.39,-1.241,.729),12.47,.576,'ffbe78',(.0,.0,1.891))
    for z,w,h,mat in ((.139,1.931,.143,'Tuff'),(2.914,1.911,.063,'Buff'),
                      (2.991,1.993,.093,'Tuff'),(3.083,2.013,.061,'Carved stone'),
                      (3.134,2.079,.051,'Limestone')):
        f.box(.0,.0,z,w,w,h,mat)
    # A compact stair turret opposite the vast nave of the cathedral.
    stair = f.child(-.747,.817)
    stair.box(.0,.0,1.461,.284,.453,2.924,'Tuff')
    for j in range(6):
        panel(stair.child(turn=180.),.0,-.231,.497+.377*j,.051,.171,'Hollow')


def lower_square():
    """Three broad courses of masonry over a walk-through west portal."""
    f = dom
    r = 1.127
    main = f.child(turn=-90.)
    for s in (-1,1):
        main.box(.786*s,.0,.667,.682,2*r,1.334,'Tuff')
        main.box(.819*s,.0,.117,.787,2.321,.234,'Weser stone')
    spandrel(main.child(d=-r),.897,.643,.573,2*r,'Tuff',True,12,.123)
    f.box(.0,.0,2.644,2*r,2*r,2.661,'Drachenfels')
    for j,z in enumerate((1.369,2.603,3.949,4.056)):
        w = 2*r+(.097 if j<2 else .147+j*.019)
        f.box(.0,.0,z,w,w,.085 if j<2 else .119,'Cornice' if j!=2 else 'Tuff')
    for i in range(4):
        g = f.child(turn=i*90.)
        side = g.child(d=-r)
        if i%2:
            arch(side,.898,.629,.591,.091,'Cornice',pointed=True,deep=True)
            arch(side.child(d=-.061),1.151,.671,.609,.049,'Carved stone',
                 pointed=True)
        else:
            for x in (-.296,.296):
                arch(side.child(x,z=.291),.371,.603,.311,.053,'Weser stone',panes[1],
                     pointed=True)
        for j,z in enumerate((1.491,2.719)):
            opening = side.child(z=z)
            for x,w,mat in ((-.629,.366,'Tuff'),(.0,.684,panes[(i+3*j)%7]),
                             (.629,.366,'Tuff')):
                p = opening.child(x)
                arch(p,w,.737,.331,.066,'Limestone',mat,n=8,pointed=True,deep=not x)
                p.box(.0,-.047,.426,.047,.067,.833,'Weser stone')
                if not x:
                    for s in (-1,1):
                        p.box(.159*s,-.043,.361,.027,.061,.704,'Limestone')
                        arch(p.child(.159*s,-.024,.637),.269,.081,.163,.025,
                             'Cornice',n=6,pointed=True)
                else:
                    p.box(.0,-.029,.091,.354,.059,.183,'Carving')
        for x in (-.932,.932,-.462,.462):
            side.box(x,-.041,2.651,.106,.143,2.543,'Tuff')
            side.box(x,-.119,2.651,.063,.056,2.547,'Carved stone')
        side.box(-1.039,-.017,2.029,.147,.151,3.759,'Drachenfels')
        parapet(g.child(d=-1.157,z=4.111),2.314,.217,12)
        for x in (-.654,.654):
            g.box(x,-1.227,3.914,.082,.237,.079,'Old stone')
        if i in (0,3):
            side.light('Michaëlskapel',(.637,-1.279,.571),13.371,.461,'ffbb72',(.0,.0,1.981))


def martin(f):
    """St Martin, on horseback, sharing his cloak above the cross."""
    f.tube((.0,.0,-.167),(.0,.0,.669),.031,'Old copper',.013,n=7)
    f.lump(.0,.0,.107,.081,.079,.084,'Gilt',n=8)
    f.box(.0,.0,.313,.376,.039,.038,'Bronze')
    outline = [(-.293,.423),(-.237,.496),(-.181,.603),(-.109,.653),(-.061,.543),
               (.043,.546),(.173,.598),(.249,.561),(.223,.497),(.143,.517),
               (.121,.432),(.077,.393),(.117,.334),(.066,.324),(.014,.413),
               (-.119,.436),(-.171,.341),(-.243,.349),(-.183,.429)]
    f.prism(outline[::-1],-.019,.039,'Gold leaf')
    f.lump(-.141,.0,.677,.056,.041,.061,'Gilt',n=6)


def lantern():
    f = dom.child(z=7.263)
    radius = .839
    edge_length = 2.*radius*sin(pi/8.)
    face_r = radius*cos(pi/8.)
    profile(f,[(.0,.86),(.134,.86),(.159,.819),(.247,.819)],'Weser stone',
            8,pi/8.,True)
    for i in range(8):
        post = spoke(f,radius-.036,(i+.5)*pi/4.)
        post.box(.0,.0,1.323,.147,.213,2.483,'Drachenfels')
        post.box(.0,-.107,1.293,.073,.071,2.471,'Cornice')
        for z in (.254,1.283,2.168):
            post.box(.0,-.061,z,.161,.181,.062,'Carved stone')
        side = spoke(f,face_r,i*pi/4.,.149)
        spandrel(side,edge_length,1.936,.451,.136,'Weser stone',True,8,.109)
        arch(side,.503,1.973,.398,.054,'Cornice',pointed=True,deep=True)
        side.box(.0,.047,1.034,.037,.064,1.987,'Moulding')
        side.box(.0,.049,1.282,.503,.069,.051,'Weser stone')
        for s in (-1,1):
            arch(side.child(.123*s,.016,1.873),.199,.067,.169,.023,'Carved stone',
                 n=6,pointed=True)
        parapet(spoke(f,.827,i*pi/4.,2.789),.683,.211,4,False)
        if i%2==0:
            side.light('Speelklok',(.0,-.641,.447),3.436,.336,'ffc778',(.0,.0,1.41))
        profile(spoke(f,.369,i*pi/4.),[(.0,.034),(2.631,.034)],'Walnut',5)
        if i%2:
            bell(spoke(f,.341,i*pi/4.,1.731),.139)
        bell(spoke(f,.431,i*pi/4.,.767),.154)
        bell(spoke(f,.394,i*pi/4.,.349),.091)
    for z in (.301,.871,1.793):
        profile(f,[(z,.49),(z+.051,.49)],'Walnut',8,pi/8.,True)
    f.light('Carillon',(.0,.0,1.373),2.947,.283,'ffac54')
    profile(f,[(2.557,.831),(2.633,.873),(2.671,.849),(2.711,.893),
               (2.783,.895),(2.789,.811)],'Weser stone',8,pi/8.,True)
    profile(f,[(2.777,.803),(2.871,.801),(2.963,.674),(4.016,.047)],'Lead',
            8,pi/8.,True)
    for i in range(8):
        rafter = spoke(f,.0,(i+.5)*pi/4.)
        rafter.tube((.0,-.693,2.949),(.0,-.024,4.066),.019,'Tin',.017,n=5)
        pin(rafter.child(d=-.681),2.781,.621,.066)
    martin(f.child(z=3.997))


def toren():
    lower_square()
    upper_square()
    lantern()


def bounds(x,near=False):
    if near:
        return -113.,-miter*x
    return joint+miter*x,(26.137-origin[1]-sn*x)/cs


def canal():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('163b47'),color('538a82')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .134
    bs.inputs['Metallic'].default_value = .227
    tree.nodes['Bump'].inputs['Distance'].default_value = .011
    def ripple(i,j):
        x = (i-22)*.133
        near = j<=320
        a,b = bounds(x,near)
        u = j/320. if near else (j-320)/145.
        d = a+(b-a)*u
        v = d+(joint if near else .0)
        swell = .617*sin(.791*x+.519*v)+.717*cos(.913*x-.631*v)
        z = .0061*sin(1.091*x+4.121*v+swell)+.0037*cos(.947*x-5.894*v+.671*swell)
        return (bend if near else city).p(x,d,z)
    grid_mesh('Oudegracht • water',44,465,ripple,'Fjord')


def quays():
    """A miter through the turn keeps the two levels continuous at the bend."""
    for s in (-1,1):
        for at_quay in (True,False):
            a,b,n,z = (channel,edge,3,low) if at_quay else (edge,61.5,32,high)
            name = {(-1,True):'Canal bank',(1,True):'Towpath',
                    (-1,False):'Road bed',(1,False):'Hand-laid limestone paving'}[(s,at_quay)]
            def level(i,j):
                x = s*(a+(b-a)*(i/n if s>0 else 1.-i/n))
                near = j<=64
                start,end = bounds(x,near)
                v = j/64. if near else (j-64)/48.
                return (bend if near else city).p(x,start+(end-start)*v,z)
            grid_mesh(name,n,112,level,'Cobble' if at_quay else 'Pavement')
        for x,base,top,tint in ((channel,-.411,low,'Grey stone'),
                                (edge,low-.01,high,'Wharf brick')):
            # The coping stands a little proud and the wall ends under it. Level with the paving they would flicker on the phone.
            for w,z,h,mat in ((.0,base,top-base-.03,tint),(.051,top-.087,.1,'Pale courses'),
                              (.02,top-.163,.073,'Old stone' if x==channel else 'Spiegel')):
                for near in (False,True):
                    frame = bend if near else city
                    q = (x-w)*s
                    start,end = bounds(q,near)
                    m = 'Wharf bend' if near and mat=='Wharf brick' else mat
                    a,b = q*1.,q+.101*s
                    p,r = bounds(b,near)
                    corners = [(a,start),(b,p),(b,r),(a,end)]
                    if s<0:
                        corners = corners[::-1]
                    frame.shape([(u,v,H) for H in (z,z+h-.001) for u,v in corners],
                                [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)
                                                         for i in range(4)],m)


def brug(f,main=True):
    """Single-span brick bridge with a crown of pale voussoirs and granite curbs."""
    depth = 1.537 if main else 1.187
    width, foot, rise = 3.637,.217,.869
    wall = high-.072
    g = f.child(d=-depth*.5)
    spandrel(g,width,foot,rise,depth,'Wharf brick',n=24,lintel=wall-foot-rise)
    for s in (-1,1):
        r = (edge+width*.5)*.5
        g.box(s*r,depth*.5,.5*wall-.123,edge-width*.5,depth,wall+.246,'Wharf brick')
        g.box(s*r,depth*.5,.169,edge-width*.5+.031,depth+.067,.159,'Grey stone')
        g.box(s*2.337,depth*.5,.631,.281,depth+.093,1.133,'Baksteen')
        g.box(s*2.337,depth*.5,1.09,.337,depth+.141,.097,'Cornice')
    f.box(.0,.0,wall+.032,edge*2.,depth+.107,.079,'Pale courses')
    f.box(.0,.0,high+.003,edge*2.,depth-.16,.027,'Porphyry')
    for i in range(2):
        side = f.child(turn=i*180.).child(d=-depth*.5)
        arch(side,width,foot,rise,.061,'Limestone',n=24)
        if not i:
            for j in range(23):
                def wedge(k,out):
                    a = pi*(.5-k/23.)
                    w = .136 if j==11 else .093
                    return (sin(a)*(width*.5+w*out),-.076-.017*out,foot+cos(a)*(rise+w*out))
                tint = 'Cornice' if j==11 else 'Pale courses' if j%3 else 'Limestone'
                side.face([wedge(j,0),wedge(j,1),wedge(j+.95,1),wedge(j+.95,0)],tint)
        top = side.child(d=-.019,z=high+.021)
        rail(top,2.*edge,.241,49 if main else 27,cap='Old green')
        for k in range(-4,5):
            x = k*edge/4.
            top.box(x,.0,.117,.037,.046,.231,'Cast iron')
            top.lump(x,.0,.266,.033,.033,.031,'Gilt',n=5,bands=2)
        for s in (-1,1):
            lamp(top.child(s*2.337,.059),.834 if main else .596,False,main)
            if main:
                side.light('Bruggehoofd',(s*2.093,-.291,.313),1.051,.133,
                           'ff9c47',(s*.981,.0,1.031))


def maarten():
    brug(city.child(name='Maartensbrug'))
    brug(city.child(d=12.721,name='Vismarkt'),False)
    brug(bend.child(d=-3.541,name='Geertebrug'),False)
    brug(bend.child(d=-27.149,name='Bijlhouwersbrug'),False)
    brug(bend.child(d=-53.314,name='Vollersbrug'),False)


def wimpel(f):
    f.tube((.0,.0,.0),(.0,.0,.331),.009,'Cast iron',n=6)
    f.lump(.0,.0,.331,.013,.013,.014,'Gilt',n=5,bands=2)
    def point(i,j):
        u,v = i/6.,j/3.
        return -.243*u,.061*u*sin(u*5.72+v*1.613),.309-.137*v-.034*u
    for i in range(6):
        for j,tone in enumerate(('Scarlet','White paint','Indigo')):
            f.face([point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],tone)


def boot(f):
    """An arched glass-roof launch with open foredeck and varnished fenders."""
    stations = [(-1.53,.246,.197),(-1.431,.387,.184),(-1.097,.422,.179),
                (.791,.426,.176),(1.151,.381,.193),(1.363,.287,.217),
                (1.529,.131,.247),(1.583,.019,.26)]
    last = None
    for x,r,z in stations:
        contour = [(x,.0,-.097),(x,.81*r,-.057),(x,r,.059),(x,1.031*r,.079),
                   (x,r,.093),(x,.997*r,z-.031),(x,1.026*r,z-.023),(x,r,z),(x,r*.921,z)]
        sections = [[(u,s*v,h) for u,v,h in contour] for s in (-1,1)]
        if x in (-1.53,1.583):
            face = sections[0]+sections[1][:0:-1]
            f.face(face if x<0. else face[::-1],'White paint')
        if last:
            for j,tint in enumerate(('Wine','Canal blue','Scarlet','Scarlet','White paint',
                                    'Cast iron','White paint','Mast')):
                for k,side in enumerate(sections):
                    face = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(face[::-1] if k else face,tint)
            f.face([last[0][-1],sections[0][-1],sections[1][-1],last[1][-1]],'Cedar')
        last = sections
    body = f.child(x=-.103)
    body.box(.0,.0,.207,2.457,.744,.084,'White paint')
    body.box(.0,.0,.238,2.469,.756,.032,'Canal blue')
    body.box(.0,.0,.363,2.421,.721,.231,panes[2])
    for s in (-1,1):
        for j in range(8):
            panel(body.child(turn=90.*(1+s)),(j-3.5)*.301,-.366,.362,.297,.201,
                  panes[(1,0,2,4,0,0,6,3)[j]])
        for j in range(9):
            body.box((j-4)*.302,s*.367,.371,.029,.031,.241,'White paint')
        body.box(.0,s*.387,.193,2.431,.033,.032,'Gilt')
        body.box(.0,s*.361,.491,2.473,.069,.057,'White paint')
        for x in (-.94,.24,.937):
            f.tube((x,.447*s,.173),(x-.01,.449*s,.044),.033,'Canal blue',n=7)
        side = body.child(turn=s*90.)
        for x in (-.217,.0,.217):
            side.box(x,-1.217,.353,.027,.027,.223,'White paint')
        side.box(.0,-1.209,.487,.751,.041,.054,'White paint')
    def curve(i,j):
        t = j/4.-1.
        return (i-4)*.313,.389*t,.493+.076*(1.-t*t)
    for i in range(9):
        arc = [curve(i,j) for j in range(9)]
        body.line(arc,.016,'White paint',n=5)
        if i<8:
            for j in range(8):
                body.face([curve(i,j),curve(i+1,j),curve(i+1,j+1),curve(i,j+1)],
                          'Smoke glass' if 1<=i<6 and 1<=j<7 else 'White paint')
        else:
            body.face(arc,'White paint')
    f.box(1.241,.0,.259,.161,.287,.093,'White paint')
    f.lump(1.329,.0,.231,.033,.043,.036,'Lamp glass',n=6)
    f.light('Koplicht',(1.381,.0,.263),.174,.093,'ffcc87')
    wimpel(f.child(-1.471,.0,.194))


def rondvaart():
    boot(city.child(-.117,-4.294,.0,-86.211,'Rondvaartboot'))


def stadskantoor(h):
    """The city offices: two white slabs, shifted along each other and tied together by a bridge."""
    b = city_parts()
    wall = bd.facade('f4f2ee',.07*h,.05*h,pane=(1.1,.4),frame='ffffff',glass=('3f5268','8fa6ba'),lit=.42)
    for x,d in ((-.21,-.07),(.21,.09)):
        b.block(x*h,d*h,.5*h,.2*h,.46*h,h,wall)
        b.block(x*h,d*h,1.004*h,.17*h,.4*h,.02*h,'c9cdd2')
    b.block(.0,.01*h,.62*h,.24*h,.2*h,.1*h,wall)
    b.block(.0,.0,.09*h,.78*h,.62*h,.18*h,wall)
    return b


def rabotoren(h):
    """Two round towers of teal glass that lean on each other, which the city calls its binoculars."""
    b = city_parts()
    wall = bd.facade('5f9390',.05*h,.036*h,pane=(1.1,.66),frame='a9c4c0',glass=('2f6468','86b9b5'),lit=.4)
    for x,d,top in ((-.15,.02,.84),(.13,-.02,1.)):
        for z0,z1,r0,r1 in ((.0,.7*top,.158,.158),(.7*top,.93*top,.158,.146)):
            b.vertical(x*h,d*h,z0*h,z1*h,r0*h,wall,r1*h,n=18)
        b.vertical(x*h,d*h,.93*top*h,top*h,.146*h,'d3dad8',.12*h,n=18)
    b.block(-.02*h,.03*h,.4*h,.2*h,.22*h,.8*h,wall)
    b.block(.0,.0,.03*h,.95*h,.5*h,.06*h,'b9c0c0')
    return b


def tivoli(h):
    """TivoliVredenburg, a glass box behind a grey screen of white discs, with a red edge under its roof."""
    b = city_parts()
    screen = bd.facade('50545b',.062*h,.054*h,pane=(.64,.64),frame='50545b',glass=('dcdedc','f6f5f0'),lit=.3,glow=.9)
    glass = bd.facade('6f7980',.1*h,.07*h,pane=(.94,.9),frame='98a2a8',glass=('48565f','a3b3bb'),lit=.35)
    b.block(.0,.0,.13*h,1.42*h,1.3*h,.26*h,glass)
    b.block(.0,.02*h,.6*h,1.5*h,1.36*h,.7*h,glass)
    b.block(.0,-.68*h,.62*h,1.56*h,.05*h,.76*h,screen)
    b.block(.0,.02*h,.965*h,1.53*h,1.38*h,.035*h,'b23b2c')
    b.block(.0,.0,.994*h,1.59*h,1.45*h,.024*h,'c6cacc')
    b.block(.25*h,.2*h,1.03*h,.6*h,.5*h,.07*h,'aab0b4')
    return b


def neudeflat(h):
    """The tower block on the Neude: white bands round a many-sided plan, a dark top floor and a mast."""
    b = city_parts()
    bands = bd.facade('eceae4',.1*h,.0665*h,pane=(1.1,.46),frame='f6f5f1',glass=('38424c','8f9ca7'),lit=.42)
    plan = [(-.2,-.05),(-.12,-.16),(.14,-.18),(.21,-.08),(.21,.1),(.12,.17),(-.14,.17),(-.2,.07)]
    def storeys(z0,z1,size,mats):
        for i,(x,d) in enumerate(plan):
            u,v = plan[(i+1)%8]
            b.face([(size*x*h,size*d*h,z0*h),(size*u*h,size*v*h,z0*h),(size*u*h,size*v*h,z1*h),(size*x*h,size*d*h,z1*h)],
                   mats[i%2])
    storeys(.0,.925,1.,(bands,bands))
    storeys(.925,.965,.92,('3b3f45','3b3f45'))
    storeys(.965,.98,1.03,('d9d7d1','d9d7d1'))
    b.face([(1.03*x*h,1.03*d*h,.98*h) for x,d in plan],'8f8a82')
    b.block(-.13*h,.08*h,.99*h,.12*h,.14*h,.06*h,'70747a')
    b.vertical(-.05*h,.02*h,.98*h,1.16*h,.004*h,'8f9499',n=4)
    return b


def postkantoor(h):
    """The post office on the Neude: brown brick in two masses under steep roofs of dark glazed tiles."""
    b = city_parts()
    for x,d,w,l,z,top in ((-.12,.1,1.3,.98,.6,1.),(.52,-.06,.7,1.12,.54,.9)):
        x,d,w,l,z,top = (v*h for v in (x,d,w,l,z,top))
        b.block(x,d,.5*z,w,l,z,'8d6b4c')
        for i in range(round(w/(.17*h))):
            b.block(x-.5*w+(i+.5)*.17*h,d-.505*l,.5*z,.07*h,.02*h,.62*z,'honey' if i%3 else 'smoke')
        b.block(x,d,z+.01*h,1.04*w,1.04*l,.03*h,'cdbb9b')
        a,c = .53*w,.53*l
        b.add([(x-a,d-c,z+.02*h),(x+a,d-c,z+.02*h),(x+a,d+c,z+.02*h),(x-a,d+c,z+.02*h),
               (x-.45*a,d,top),(x+.45*a,d,top)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'62504c')
        b.block(x+.2*w,d-.2*l,top-.1*h,.07*h,.09*h,.2*h,'8d6b4c')
    return b


def stellingmolen(h):
    """Rijn en Zon, a tall brick tower mill. The stage from which the sails are set runs round its waist."""
    b = city_parts()
    lathe(b,0,0,[(.0,.15*h),(.45*h,.108*h),(.74*h,.076*h)],'b5663f',12)
    lathe(b,0,0,[(.4*h,.112*h),(.455*h,.185*h),(.47*h,.185*h)],'4a4038',12)
    lathe(b,0,0,[(.485*h,.187*h),(.497*h,.187*h)],'efe9dc',12)
    lathe(b,0,0,[(.74*h,.088*h),(.79*h,.082*h),(.83*h,.05*h),(.845*h,.01*h)],'3f4a44',10)
    for z,a in ((.12,-.3),(.12,.5),(.28,.1),(.6,-.1)):
        r = (.15-.093*z)*h
        b.face([(r*sin(a+u),-r*cos(a+u),(z+v)*h) for u,v in ((-.12,0),(.12,0),(.12,.06),(-.12,.06))],'efe9dc')
    y,z = -.125*h,.775*h
    b.tube((0,0,z),(0,y,z),.014*h,'iron',n=5)
    for k in range(4):
        a = .42+k*pi/2
        def at(t,u):
            return (t*cos(a)-u*sin(a))*h,y,z+(t*sin(a)+u*cos(a))*h
        b.tube(at(0,0),at(.37,0),.0075*h,'efe9dc',n=4)
        vane = [at(.07,.004),at(.37,.004),at(.37,.062),at(.07,.062)]
        b.face(vane,'d8d2c4')
        b.face(vane[::-1],'d8d2c4')
    return b


class Binnenstad(bd.City):
    """A kit city whose canals carry the water of the Oudegracht."""
    def _water(self, way, half, drop):
        if not hasattr(self,'wet'):
            self.wet = material('Fjord').copy()
            self.wet.name = 'Oudegracht • haze'
            bd._fade(self.wet,self.haze,self.sky)
        def at(p, o):
            x,d = p[0]-p[3]*o,p[1]+p[2]*o
            return x,d,self.base(min(self.far,max(self.near,d)))-drop*self.size(d)
        for p,q in zip(way,way[1:]):
            if self.near<=p[1]<=self.far and self.near<=q[1]<=self.far:
                self.batch(p[1],'river').face([at(p,-half),at(q,-half),at(q,half),at(p,half)],self.wet)


def dakramen(town):
    """Attic windows on the slopes that face the viewer. The roofs hide the lit fronts behind them."""
    rng = Random(1122)
    glows = []
    for tone in ('ffb765','ffcf8c','ffa24f'):
        mat = bd._spark(tone,4.6,town.haze,town.sky).copy()
        mat.name = f'Distance • attic {tone}'
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color('a78d86')
        glows.append(mat)
    b = city_parts()
    for d,left,right,eave in town.roofs:
        if rng.random()>.78:
            continue
        k = town.size(d)
        q = d-.95*k
        x,z = town.lens.at(rng.uniform(.8*left+.2*right,.2*left+.8*right),eave-rng.uniform(.0014,.0046)*k,q)
        w,h = .07*k**.6,.085*k**.6
        b.face([(x-w,q,z-h),(x+w,q,z-h),(x+w,q,z+h),(x-w,q,z+h)],rng.choice(glows))
    b.draw('Noordelijke binnenstad • dakramen',0.,0.,0.)


def horizon():
    """North down the Oudegracht: the old town, the moat in its park, later quarters, polder and Heuvelrug."""
    town = Binnenstad('Noordelijke binnenstad',1636,near=26.13,far=98.,top=.4315,level=high-.03,
                      turn=radians(turn),shrink=.4,cell=(9.6,8.),storey=.74,pitch=.52,street=.6,
                      warp=.15,haze=(.13,.48))
    def stand(u,d,parts,rot=.3,view=0.,**look):
        """Put a landmark at u in the frame, d metres away, with a low square of `view` metres before it."""
        x = u/town.lens.scale(d,town.base(d))
        if view:
            town.reserve(x*(1.-.5*view/(d+226.)),d-.5*view,3.4,view)
        town.put(parts,x,d,rot,**look)
    def singel(x):
        return 66.-.0065*x*x
    # Past the market the canal runs straight away from the viewer, so that its water shows as far as the moat.
    way = [(-15.3,25.),(-14.3,29.),(-13.1,33.),(-12.9,40.),(-13.2,50.),(-13.6,60.),(-14.1,72.),(-14.9,90.)]
    for i,width in enumerate((3.8,3.6,3.3,2.95,2.6,2.2,1.8)):
        town.river(way[i:i+2],width,trees=False)
    for a,b in ((-64.,-16.6),(-11.1,64.)):
        xs = [a+(b-a)*i/8. for i in range(9)]
        town.river([(x,singel(x)) for x in xs],2.4,trees=False)
    for i,(x,d,w) in enumerate(((-12.93,41.5,3.3),(-13.43,55.,2.7))):
        k = town.size(d)
        bd.put(bd.bridge(w+1.9*k,1.12*k,'stone',spans=1,width=1.3*k,stone='a8644c'),f'Oudegracht • brug {i+1}',
               x,d,town.base(d)-.45*k,.03,haze=town.air(d))
        town.reserve(x,d,w+3.*k,1.5*k)
    for x,d,u,v in bd._walk(way,1.9):
        k = town.size(d)
        for s in (-1,1):
            if d>27. and town.rng.random()<.84:
                o = 1.35*k+1.95*k**.75
                town.tree(x-s*v*o,d+s*u*o,k*town.rng.uniform(.72,1.))
    # Zocher's park follows the moat: a belt of tall old trees between the old town and the later quarters.
    for o,step,share in ((-3.1,.95,.95),(-1.9,1.3,.6),(2.6,1.2,.85),(4.2,1.5,.7)):
        for i in range(round(104./step)):
            x = -52.+i*step+town.rng.uniform(-.3,.3)
            d = singel(x)+o+town.rng.uniform(-.5,.5)
            # The mills and the water tower beyond the moat look out through gaps in the belt.
            clear = all(abs(x*town.lens.scale(d)-u)>.66 for u in (-14.2,-.85,8.1))
            if clear and town.rng.random()<share:
                town.tree(x,d,town.rng.uniform(.72,1.16))
    stand(-5.6,60.,bd.church(4.8,1,wall='brick',roof='slate',cap='5d6a75',head='spire',slim=1.15,nave=.7),.7,6.,
          name='Jacobikerk',haze=.12,flood=.35)
    stand(-.85,77.,stellingmolen(3.5),.3,8.,name='Molen Rijn en Zon',haze=.16,flood=.25)
    stand(-3.65,43.5,neudeflat(4.3),.12,5.,name='Neudeflat',haze=.18,flood=.1)
    stand(-1.9,46.,postkantoor(2.5),.2,5.,name='Postkantoor Neude',haze=.17,flood=.2)
    stand(4.4,38.,bd.church(7.4,0,wall='brick',roof='slate',crossing='turret',cap='7d9a90',nave=.72),-1.05,5.,
          name='Willibrordkerk',haze=.12,flood=.15)
    stand(8.1,69.,bd.tower(3.2,.84,wall='brick',sides=16,top=1.4,head='tent',cap='5d6a75',clock=False),.2,6.,
          name='Watertoren',haze=.18,flood=.25)
    stand(14.6,56.,bd.church(4.8,1,wall='brick',roof='slate',cap='5d6a75',head='spire'),.8,6.,
          name='Sint-Josephkerk',haze=.14,flood=.3)
    stand(-11.2,50.,tivoli(2.5),.35,5.,name='TivoliVredenburg',haze=.12,flood=.2)
    stand(-14.2,73.,bd.windmill(3.,wall='6f4a35'),.2,7.,name='Molen De Ster',haze=.2,flood=.25)
    stand(-8.6,87.,stadskantoor(3.4),.2,7.,name='Stadskantoor',haze=.24,flood=.12)
    stand(-17.2,84.,rabotoren(3.7),.1,7.,name='Rabotoren',haze=.26,flood=.1)
    def kinds(x,d):
        off = abs(d-singel(x)-.6)
        if off<4.6:
            return 'park' if off>3. else None
        if d<singel(x):
            return 'old' if town.rng.random()<.86 else 'quarter'
        if d>83. and -7.<x*town.lens.scale(d)<13.:
            return 'estate' if town.rng.random()<.5 else 'villas'
        return 'quarter' if town.rng.random()<.45 else 'villas'
    town.fill(kinds=kinds,old=('gable','gabled','gabled','hip'),roof=('gable','hip','gable'),rise=.44,
              floors=(2,2,3,3),slabs=(3,4,5),lit=.46,glow=.8,lamps=2,leafy=.55,
              walls=('b06c52','c08a6c','efe6d6','96584a','d8bc9c','f2ede2','b98a78'),
              roofs=('cf6d50','d88463','bd5b45','74859a','66707c','8b8f96','7a6660'),
              trees=('5f7c3e','789447','4c6c3a','8ca553'))
    town.stats()
    dakramen(town)
    # The panes of the larger dormers come without haze and would stand out as black dots.
    for ob in sc.objects:
        if ob.name.startswith(town.name+' • blocks'):
            for slot in ob.material_slots:
                if slot.material.name=='Town • cool':
                    slot.material = bd._veiled('cool',.34)

    polder = bd.plain('Vechtstreek',45,near=98.,far=196.,level=town.base(98.)-.04,top=.4122,turn=.12,
                      cell=(7.,15.),woods=.07,haze=(.28,.54),paint=84.,fill=False)
    # The Amsterdam-Rhine canal draws a bright line towards the north-west, the Vecht lakes another across it.
    polder.river([(-25.,92.),(-24.5,110.),(-22.5,135.),(-20.,165.),(-18.5,196.)],5.2,trees=False)
    polder.river([(-14.,171.),(-6.,173.),(4.,172.),(13.,174.)],7.,trees=False)
    def far(u,top,parts,rot=0.,**look):
        x,d = polder.spot(u,top)
        polder.reserve(x,d,1.,1.)
        bd.put(parts,look.pop('name'),x,d,polder.ground(x,d),rot,paint=True,**look)
    for u in (-13.4,-12.6):
        far(u,.4175,bd.chimney(2.9 if u<-13. else 2.5,steam=1.6),name=f'Lage Weide {u}',haze=.42)
    for u,h in ((-20.,2.8),(-18.3,2.9),(-10.6,2.8),(-6.9,2.6),(-4.6,2.7),(12.4,2.6),(17.8,2.7)):
        far(u,.4152,bd.turbine(h,angle=.3+u),.2,name=f'Windmolen {u}',haze=.46)
    for u,top,h in ((-3.7,.4172,1.5),(2.6,.4186,1.7),(9.6,.4166,1.4),(-15.6,.4178,1.6),(16.2,.4182,1.6)):
        far(u,top,bd.church(h,1,wall='brick',roof='slate',cap='5d6a75',head='needle',storeys=2),.8,
            name=f'Dorpskerk {u}',haze=.42)
    far(5.6,.4142,bd.tv_tower(3.8,mast='b06a5c'),name='Zendtoren Hilversum',haze=.5)
    def land(x,d):
        kind = polder.farmland(x,d)
        return 'villas' if kind=='village' else kind
    polder.fill(kinds=land,paving='8fa062',lamps=0,glow=.1,leafy=.3,
                crops=('86ab4a','98bc55','a9c862','74993f','b4c96c','c9c878'),
                roofs=('b5654a','9c5644','7c5650'),walls=('efe6d6','e6d3b0','d9b48e'))
    bd.hills('Utrechtse Heuvelrug',[(-24.,.1),(-14.,.08),(-6.,.1),(0.,.16),(4.,.3),(8.,.46),(12.,.58),(17.,.7),(21.,.62),(24.,.74)],
             d=204.,foot=.4122,haze=.52)


def flowerbox(f,w,rng):
    f.box(.0,-.077,.0,w,.131,.117,'Old green')
    f.box(.0,-.077,.047,w+.019,.149,.024,'Cornice')
    tone = rng.choice(('Geranium','Geranium','Berries','White paint','Carnation'))
    for j in range(6):
        x = w*(j/6.-.411)
        f.lump(x,-.111,.101,.137*w,.066,.064,'Moss',rng,n=5,bands=2)
        f.lump(x+.017,-.161,.133,.089*w,.053,rng.uniform(.036,.063),tone,rng,n=5,bands=2)


def sash(f,w,h,glass,rng,detail=True):
    panel(f,.0,-.014,h*.5,w+.057,h+.053,'Arch shade')
    panel(f,.0,-.021,h*.5,w,h,glass)
    f.box(.0,-.041,.0,w+.111,.103,.039,'White lime')
    if detail:
        for s in (-1,1):
            f.box(w*.517*s,-.031,h*.5,.029,.045,h+.039,'White paint')
        f.box(.0,-.041,h,w+.073,.047,.034,'Cornice')
        panel(f,.0,-.036,h*.5,.018,h,'White paint')
        if rng.random()<.127:
            flowerbox(f.child(d=-.051),w+.047,rng)
    panel(f,.0,-.039,h*.611,w,.029,'White paint')


def gable(f,w,h,rise,style,wall,rng,compact=False):
    """Stepped parapet, neck gable, bell gable and simple pulled apex."""
    g = f.child(z=h)
    top = rise+.153
    n = 3 if compact else 5 if w>1.917 else 4
    if style==0:
        outline = [(-.5*w,-.053)]
        for i in range(n):
            x = .5*w*(i/n-1.)
            z = top*(i+1)/n
            outline.extend(((x,z),(x+.5*w/n,z)))
        outline.pop()
        outline += [(-u,v) for u,v in reversed(outline)]
    elif style in (1,2):
        h0 = .189 if style==1 else .193
        h1 = .547 if style==1 else .764
        path = [(-.5*w,-.051),(-.5*w,.163),(-.461*w,.171)]
        steps = 3 if compact else 8
        for k in range(steps+1):
            t = k/steps
            curve = (1.-t)**2 if style==1 else (1.-t**.73)**.873
            path.append((-(.173+.28*curve)*w,top*(h0+(h1-h0)*t)))
        path += [(-.166*w,.941*top),(-.193*w,top)]
        outline = path+[(-u,v) for u,v in reversed(path)]
    else:
        outline = [(-.5*w,-.061),(-.5*w,.061),(-.067*w,top),(.067*w,top),
                   (.5*w,.061),(.5*w,-.061)]
    g.prism(outline[::-1],-.061,.126,wall)
    for (x,z),(u,v) in zip(outline,outline[1:]):
        if abs(x-u)>.001:
            g.beam((x-.016,-.082,z),(u+.016,-.082,v),.057,.171,'White lime')
    if compact:
        panel(g,.0,-.076,.37*rise,.283,.319,'White paint')
        panel(g,.0,-.085,.37*rise,.211,.261,pane(rng))
        return
    if style in (1,2):
        for s in (-1,1):
            for u,v,r in ((.431,.223,.091),(.197,.711,.057)):
                x,z = u*s*w,v*top
                g.tube((x,-.041,z),(x,-.141,z),r,'Limestone',n=11)
                g.tube((x,-.131,z),(x,-.151,z),r*.67,'Old stone',n=9)
        crown = (.411 if style==1 else .353)*w
        g.prism([(-.5*crown,top),(.5*crown,top),(.0,top+.169)],-.143,.228,'Cornice')
    if style==0:
        for k in range(n):
            z = top*(k+1)/n
            for s in (-1,1):
                g.box(s*(.5*w)*(1.-k/n),-.092,z-.081,.077,.071,.101,'Pale courses')
    sash(g.child(d=-.061,z=.091),.244,.373,pane(rng),rng,False)
    g.box(.0,-.169,.611,.071,.394,.077,'Walnut')
    g.tube((.0,-.293,.616),(.0,-.119,.783),.019,'Cast iron',n=5)


def warehouse(f,w,b,h,floors,style,wall,tile,seed,side=0,compact=False):
    """Tall, narrow bays. Shophouses retain their hoists and little attic lights."""
    rng = Random(seed)
    rise = w*rng.uniform(.497,.641)
    if compact:
        rise = min(1.201,rise)
    f.box(.0,.5*b,.5*h,w,b,h,wall)
    f.box(.0,.5*b,.103,w+.047,b+.071,.189,'Grey stone')
    f.box(.0,.5*b,h-.051,w+.093,b+.083,.093,'White lime')
    for s in (-1,1):
        f.face([(.0,.027,h+rise),(.0,b+.027,h+rise),(.5*w*s+.041*s,b+.027,h),
                (.5*w*s+.041*s,.027,h)][::(-s)],tile)
        if compact:
            continue
        for j in range(1,7):
            q = j/7.
            v = (.5*w+.043)*s*(1.-q)
            f.box(v,.5*b,h+rise*q,.023,b,.029,'Dark tile' if tile!='Lead' else 'Slate')
    f.tube((.0,.0,h+rise),(.0,b+.041,h+rise),.056,tile,n=7)
    f.prism([(-.5*w,h-.016),(.5*w,h-.016),(.0,h+rise)],b-.036,.041,wall)
    stack = f.child(-.201*w,.703*b,h+.477*rise)
    stack.box(.0,.0,.201,.223,.196,.681,'Baksteen')
    stack.box(.0,.0,.534,.279,.237,.061,'Limestone')
    stack.tube((.0,.0,.541),(.0,.0,.697),.057,'Dark tile',n=7)
    gable(f,w,h,rise,style,wall,rng,compact)
    n = 3 if w>1.669 else 2
    p = w/n
    floor = h/(floors+.193)
    sign = rng.choice(('Old green','Canal blue','Wine','Black paint'))
    if compact:
        # Keep the two exposed elevations on each house along the bend.
        for front,span in ((f,w),(f.child(.5*w*side,.5*b,turn=side*90.),b)):
            bays = 4 if span>2.592 else 3
            step = span/bays
            shutters = rng.random()<.39
            for k in range(floors):
                z = (k+.572)*floor
                for j in range(bays):
                    x = (j-.5*(bays-1))*step
                    if not j and not k and front is f:
                        panel(front,x,-.02,.451*floor,.683*step,.902*floor,sign)
                        panel(front,x,-.03,.673*floor,.49*step,.299*floor,pane(rng,True))
                        continue
                    panel(front,x,-.012,z,.574*step,.67*floor,'White paint')
                    panel(front,x,-.024,z,.481*step,.593*floor,pane(rng,k==0))
                    panel(front,x,-.03,z+.049*floor,.492*step,.034,'White paint')
                    if shutters and k:
                        for s in (-1,1):
                            panel(front,x+.362*s*step,-.024,z,.128*step,.619*floor,sign)
            panel(front,.0,-.016,floor*1.018,span,.054,sign)
        return
    for k in range(floors):
        z = floor*(k+.197)
        for j in range(n):
            x = p*(j-(n-1)*.5)
            if k:
                sash(f.child(x,z=z+.154*floor),.497*p,.586*floor,pane(rng),rng)
            elif not j:
                f.box(x,-.031,.49*floor,p*.741,.053,.941*floor,sign)
                sash(f.child(x,-.047,.414*floor),p*.413,.426*floor,pane(rng,True),rng,False)
                f.box(x,-.111,.054,p*.901,.231,.096,'Limestone')
            else:
                sash(f.child(x,z=.147*floor),.784*p,.756*floor,pane(rng,True),rng)
        if side:
            for j in range(4):
                g = f.child(w*.5*side,b*(.145+.233*j),z+.14*floor,side*90.)
                sash(g,.341,.601*floor,pane(rng),rng,False)
    f.box(.0,-.051,floor*1.039,w-.079,.141,.151,sign)
    f.box(.0,-.069,floor*1.129,w-.023,.169,.057,'White lime')
    for j in range(5):
        f.box((j-2)*.107,-.124,floor*1.051,.061,.019,.051,'Gilt')
    if rng.random()<.613:
        for j in range(9):
            x0,x1 = w*(j/9.-.481),w*((j+1)/9.-.481)
            cloth = 'Sail' if j%2 else rng.choice((sign,sign,'White lime'))
            f.face([(x0,-.36,.807*floor),(x1,-.36,.807*floor),
                    (x1,-.031,.97*floor),(x0,-.031,.97*floor)],cloth)
            panel(f,.5*(x0+x1),-.36,.807*floor-.033,x1-x0,.071,cloth)


def terraces():
    rng = Random(461)
    fronts = ('Baksteen','Pink brick','Spiegel','White lime','Wharf brick','Spiegel',
              'Ochre wash','Baksteen','Spiegel','Baksteen')
    roofs = ('Russet tile','Lead','Dark tile','Fresh tile','Lead','Russet tile')
    for i,(start,count,setback,z0,facing) in enumerate((
            (-5.613,6,-2.191,2.557,.0),(-7.451,6,-6.337,2.671,.0),
            (-2.813,8,5.499,2.691,-90.),(4.011,4,5.546,2.631,-90.))):
        point = start
        for j in range(count):
            w = rng.uniform(1.514,2.07)
            b = z0+rng.uniform(-.071,.063)
            k = point+(.5*w if i==3 else -.5*w)
            if not facing:
                front = city.child(k,setback,high,name='Steenweg')
            else:
                front = city.child(setback,k,high,facing,name='Grachtpanden')
            h = rng.uniform(2.053,2.877)
            if i==1:
                h -= .627
            if i==2 and j<2:
                h -= .319
            if i==3:
                h -= .327
            wall = fronts[(i*2+j)%len(fronts)]
            style = (j+2*i)%4
            tile = roofs[(j+3*i+1)%len(roofs)]
            side = 1 if i==1 and j==0 else -1 if i==2 and j==count-1 else 0
            warehouse(front,w,b,h,3 if h>2.091 else 2,style,wall,tile,473+i*18+j,side)
            point += (w+.087)*(1 if i==3 else -1)


def dormer_ridge(f,w,b,h,a,mat):
    f.box(.0,.0,.5*h,w,b,h,'Drachenfels')
    f.box(.0,.0,h,w+.161,b+.163,.127,'Weser stone')
    f.prism([(-w*.5,h),(.5*w,h),(.0,h+a)],-.5*b,b,'Drachenfels')
    for s in (-1,1):
        f.face([(.0,-.5*b-.099,h+a),(.0,.5*b+.099,h+a),
                (.5*w*s+.087*s,.5*b+.099,h),(.5*w*s+.087*s,-.5*b-.099,h)][::(-s)],mat)
    f.tube((.0,-.5*b-.117,h+a),(.0,.5*b+.113,h+a),.049,'Old copper',n=7)


def domkerk():
    """The transept and choir stand across Domplein, detached from the tower."""
    f = city.child(13.946,2.213,high,name='Domkerk')
    dormer_ridge(f,2.041,6.279,3.949,1.251,'Lead')
    end = f.child(d=-3.151)
    for g in (end,f.child(d=3.151,turn=180.)):
        w = g.child(z=1.049)
        arch(w,1.361,1.917,.617,.113,'Weser stone',panes[0],pointed=True,deep=True)
        for i in range(-2,3):
            w.box(i*.243,-.024,.981,.037,.057,1.939,'Carved stone')
        for s in (-1,1):
            arch(w.child(s*.311,-.067,1.691),.537,.131,.473,.061,'Cornice',
                 n=6,pointed=True)
            g.box(.899*s,-.071,2.111,.237,.247,4.279,'Tuff')
            pin(g.child(.897*s,-.111),3.939,.831,.106,True)
            g.beam((1.014*s,-.116,3.984),(.0,-.116,5.219),.081,.071,'Carved stone')
        arch(g,.479,.637,.206,.091,'Cornice','Pitch',pointed=True,deep=True)
        arch(g.child(z=4.034),.467,.056,.527,.051,'Limestone','Hollow',pointed=True)
    west = f.child(x=-1.021,turn=-90.)
    for i in range(-2,3):
        g = west.child(i*1.241)
        arch(g.child(z=.931),.769,1.966,.593,.091,'Cornice',panes[(i+4)%7],
             pointed=True,deep=True)
        g.box(.0,-.034,2.124,.061,.073,2.291,'Weser stone')
        g.box(-.504,-.123,1.946,.221,.329,4.031,'Tuff')
        pin(g.child(-.507,-.141),3.714,.771,.083)
        if i==-1:
            g.light('Domplein',(.0,-1.046,.411),7.17,.461,'ffb866',(.0,.0,2.11))
    nave = f.child(2.539,.0,.0,-90.)
    dormer_ridge(nave,1.916,5.291,3.918,1.253,'Lead')
    for s in (-1,1):
        f.box(3.089,1.451*s,1.031,4.171,1.021,2.077,'Tuff')
        f.box(3.091,1.447*s,2.066,4.244,1.099,.159,'Slate')
        for j in range(5):
            x = 1.449+.817*j
            g = f.child(x,.959*s,.0,180. if s>0 else .0)
            for z,d in ((.351,-1.003),(2.326,.0)):
                arch(g.child(d=d,z=z),.486,.921,.371,.061,'Limestone',panes[(j+3)%7],
                     pointed=True)
                g.box(0.,d-.044,z+.521,.037,.047,1.013,'Cornice')
            g.box(.39,-1.044,1.257,.141,.279,2.549,'Weser stone')
            pin(g.child(.391,-1.047),2.437,.657,.083)
            g.tube((.39,-1.046,2.487),(.39,-.031,3.531),.09,'Tuff',.079,n=4)
    altar = f.child(5.171)
    profile(altar,[(.0,1.927),(2.071,1.927),(2.117,1.001),(3.939,1.001)],
            'Tuff',10,pi/10.,True)
    profile(altar,[(3.914,1.117),(5.17,.011)],'Lead',10,pi/10.)
    for i in range(5):
        side = spoke(altar,1.836,i*pi/5.)
        arch(side.child(z=.397),.631,.936,.441,.057,'Cornice',panes[i],
             pointed=True)
        side.box(.541,-.046,1.331,.169,.311,2.651,'Tuff')
        pin(side.child(.537,-.051),2.483,.517,.113)


def block_local(x,d,near):
    if not near:
        return world(x,d)
    u,v = world(.0,joint)
    a = radians(turn+swing)
    return u+cos(a)*x-sin(a)*d,v+sin(a)*x+cos(a)*d


def occupied(x,d,b,w,near):
    a0,a1 = x-b*.5,x+b*.5
    d0,d1 = d-w*.5,d+w*.5
    if near:
        return (a1>.0 and d1>0.) or (-13.143<a1<.0 and d1>-14.729)
    if x<.0:
        return a1>-19.617 and d0<1.491 and d1>-17.481
    if a0<8.818 and d0<12.779:
        return True
    return a0<21.741 and d1>-1.627 and d0<6.711


def districts():
    rng = Random(235)
    plots = {True:[],False:[]}
    for near in (False,True):
        town = District('Buurkerkhof' if not near else 'Zeven stegen',
                        1789 if near else 1933,.011 if near else .107)
        angle = turn+(swing if near else .0)
        for side in (-1,1):
            for row in range(15):
                b0 = 5.591+row*3.882
                x = (b0+1.24)*side
                start,end = bounds(x,near)
                u = max(start+(1.483 if not near else .671),-98.51)
                while u<end-2.731:
                    b = rng.uniform(2.323,3.19)
                    if near and row<2:
                        b -= .215
                    x = side*(b0+.5*b)
                    w = rng.uniform(2.167,3.619) if row>1 else rng.uniform(1.694,2.462)
                    if near and row>=2:
                        w += .522
                    d = u+w*.5
                    u += w+rng.uniform(.141,.293)
                    if rng.random()<.224:
                        u += rng.uniform(.631,1.317)
                    if occupied(x,d,b,w,near):
                        continue
                    ux,ud = block_local(x,d,near)
                    if abs(ux)>39.6+.133*ud or ud>26.117-.5*(b*sn+w*cs):
                        continue
                    if d+.5*w>end-.671:
                        continue
                    if d-.5*w<bounds(x,near)[0]+.711:
                        continue
                    h = rng.uniform(1.816,3.321)
                    if ux<2.516 and ux>-4.913 and ud<-.0:
                        h *= .821
                    if near and x<0 and d>-22.718:
                        h *= .86
                    if ud>17.813:
                        h *= .871
                    wall = rng.choice(('white','brick','redbrick','stone','cream',
                                       'redbrick','brick','brick'))
                    roof = rng.choice(('slate','tile','redtile','slate','tile','zinc'))
                    dec = rng.random()
                    style = 'front' if dec<.469 else 'gable' if dec<.731 else 'hip'
                    street = near and (row==0 or (13*row+int(u*9))%4!=0)
                    rotation = radians(angle if street else angle-90.)
                    width,length = (b,w) if street else (w,b)
                    rise = rng.uniform(.471,.981)
                    plots[near].append((x,d,.5*b+.079,.5*w+.079))
                    if near and row<2 and -94.<ud<-31. and abs(ux)<14.13+.041*ud and dec<.724:
                        # The narrow stepped fronts follow the water. Some
                        # face the alleys that cut across the wharves.
                        front = dec<.457
                        face = bend.child(x,d,high,.0 if front else -side*90.,'Zeven stegen • pakhuizen')
                        width,length = (b,w) if front else (w,b)
                        seed = int((100.+d)*6151+339*x)
                        bricks = ('Baksteen','Spiegel','White lime','Wharf brick','Pink brick','Baksteen')
                        tiles = ('Dark tile','Russet tile','Lead','Fresh tile','Russet tile')
                        warehouse(face.child(d=-.5*length),width,length,h,3 if h>2.249 else 2,
                                  (seed//5)%4,bricks[seed%6],tiles[seed%5],seed,
                                  -side if front else side,True)
                        continue
                    town.house(ux,ud,high,width,length,h,3 if h>2.223 else 2,wall,roof,
                               rotation,style=style,bays=3 if width<2.561 else 4,
                               rise=rise,chimneys=1,
                               dormers=near and row==0 and dec>.532)
    return plots


def noord():
    """The canal runs under an unusually broad paved crossing at the market."""
    f = city.child(d=22.251,name='Ganzenmarkt')
    brug(f,False)
    # Carry the crossing as far as the low town behind it.
    corners = [(-edge,.567),(edge,.567),(edge,bounds(edge)[1]-22.251),
               (-edge,bounds(-edge)[1]-22.251)]
    f.shape([(x,d,z) for z in (1.019,high) for x,d in corners],
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Pavement')
    f.box(.0,2.891,.476,2.*edge,.097,1.214,'Arch shade')
    for i in range(3):
        g = f.child(-2.037+2.119*i,1.021,high)
        for x in (-.841,.841):
            g.box(x,.0,.386,.061,.061,.781,'Walnut')
        g.box(.0,.0,.257,1.763,.529,.457,'Baksteen' if i else 'Old green')
        g.prism([(-.974,.643),(.974,.643),(.687,.876),(-.687,.876)],-.491,.961,
                'Sail' if i%2 else 'Scarlet')


def kelder(f,rng,accent,lit):
    w,h = .789,.421
    glass = rng.choice((panes[3],panes[4],panes[5])) if lit else 'Old green'
    arch(f,w,h,.367,.076,'Old stone','Arch shade',n=10,deep=lit)
    arch(f.child(d=-.024),w-.167,h,.281,.037,accent,glass,n=8)
    f.box(.0,-.081,.264,.044,.049,.536,accent)
    f.box(.0,-.076,h,.631,.046,.039,'Moulding')
    if lit:
        for j in range(-2,3):
            a = pi*.143*j
            f.tube((.0,-.058,h),(.27*sin(a),-.058,h+.272*cos(a)),.011,'Moulding',n=4)
        for s in (-1,1):
            f.box(s*.142,-.067,.081,.241,.051,.161,accent)
            f.box(s*.456,-.107,h,.124,.073,.071,'Pale courses')
            f.box(s*.457,-.111,.139,.131,.141,.287,'Grey stone')
        f.box(.0,-.107,.817,.117,.091,.143,'Limestone')
        f.light('Werfkelder',(.0,-.31,.299),.796,.191,'ffb455')
    else:
        for x in range(-2,3):
            f.box(x*.114,-.077,.193,.014,.037,.379,'Walnut')


def stair(f):
    h = high-low
    for i in range(10):
        z = h*(i+1)/10.
        x = (4.5-i)*.151
        f.box(x,-.301,.5*z-.007,.151,.611,z-.014,'Wharf brick')
        f.box(x,-.337,z-.011,.177,.673,.034,'Cobble')
        if not i%3:
            f.box(x,-.623,z+.086,.027,.027,.204,'Cast iron')
    f.tube((.679,-.623,.291),(-.731,-.623,h+.221),.017,'Cast iron',n=5)
    for j in range(4):
        f.box(-.891,-.161*j,h+.103,.027,.021,.197,'Cast iron')
    f.box(-.891,-.277,h+.21,.039,.681,.034,'Cast iron')
    f.box(-.837,-.307,.5*h,.184,.641,h,'Grey stone')


def parasol(f,cloth,r,rng,lit=False):
    h = .409+.119*r
    f.tube((.0,.0,.0),(.0,.0,h+.157),.017,'Walnut',.011,n=6)
    f.tube((.0,.0,.0),(.0,.0,.039),.094,'Basalt',.069,n=7)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        c = (a+b)*.5
        sail = ('Wine' if cloth=='Parasol' else 'Sail') if i%2 else cloth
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
        if rng.random()<.47:
            visitor(seat.child(z=.076,turn=175.),rng,.201,True)
    if lit:
        f.light('Café',(.011,-.067,.31),.707,.124,'ffd883')



def cellar_street(block,s,start,end,count,stairs,coffee,fine=True):
    rng = Random(1733+int(357*start)+s)
    spacing = (end-start)/count
    for i in range(count):
        d = start+(i+.5)*spacing
        g = block.child(s*edge,d,low,-s*90.,'Werfkelders')
        upper = g.child(d=.067,z=high-low,name='Hekwerk')
        if i in stairs:
            stair(g)
            continue
        rail(upper,spacing,.183,5 if fine else 3,cap='Old green')
        if fine or i%2==0:
            if fine:
                kelder(g,rng,('Old green','Wine','Canal blue')[i%3],i%4!=1)
            else:
                arch(g,.784,.461,.297,.039,'Limestone',panes[i%7],n=6)
                g.box(.0,-.041,.253,.047,.075,.499,'Pitch')
        if fine and i%3==1 and s>0:
            flowerbox(upper.child(d=-.091,z=.133),.731,rng)
        if i%2==0 and (fine or i%4==0):
            lamp(upper.child(-spacing*.439,.141),.731,False,fine and s>0)
        if i in coffee:
            c = g.child(d=-.891,turn=rng.uniform(-33.,33.),name='Terrassen')
            cloth = 'Parasol' if i%5 else ('Canary' if i%2 else 'White paint')
            parasol(c,cloth,rng.uniform(.413,.526),rng,True)
        elif fine and rng.random()<.551:
            visitor(g.child(.171,-.714,turn=rng.uniform(-94.,89.),name='Kade'),rng,.253)
        if fine and i%2:
            g.box(.0,-1.359,.057,.119,.119,.114,'Cast iron')
            g.tube((-.111,-1.357,.117),(.111,-1.357,.117),.037,'Cast iron',n=6)


def werven():
    noord()
    cellar_street(city,1,-18.361,-.771,10,(3,),{0,1,4,6,7,8})
    cellar_street(city,1,.771,12.093,7,(3,),{0,1,4,5})
    cellar_street(city,-1,.771,12.093,7,(1,),{0,3,4,5},False)
    cellar_street(city,-1,-16.151,-.771,9,(6,),set(),False)
    for s in (-1,1):
        cellar_street(city,s,13.346,21.594,5,(),{1,2},False)
        cellar_street(bend,s,-25.991,-4.213,12,(6,),{2,3,7,10},False)
        cellar_street(bend,s,-52.617,-27.843,12,(3,),{1,7,8},False)
        cellar_street(bend,s,-78.137,-54.147,10,(),set(),False)


def linden(f,h,rng,lush=True):
    """Elms and small-leaved lindens. Crooked fork, open edge, patches of pale leaves."""
    kind = rng.choice(('Linden','Linden','Elm'))
    tone = 'Trunk' if kind=='Elm' else 'Bark'
    trunk = (.026*h*rng.uniform(-1.,1.),.017*h*rng.uniform(-1.,1.),.419*h)
    f.tube((.0,.0,-.034),trunk,.039*h,tone,.024*h,n=7)
    crown = f.child(name='Crown clusters • Linde' if kind=='Linden' else 'Crown clusters • Iep')
    radial_extent = (.271 if kind=='Elm' else .317)*rng.uniform(.813,1.082)*h
    hue = rng.choice((-.141,.0,.0,.697,.941))
    count = 19 if lush else 11
    detail = Random(int(h*73613))
    for j in range(count):
        a = 2.399963*j
        depth = sqrt((j+.21)/count)*rng.uniform(.837,1.081)
        r = radial_extent*depth
        branch = (trunk[0]+r*cos(a),trunk[1]+r*sin(a),h*(.914-.231*depth**2+rng.uniform(-.093,.051)))
        x,d,z = branch
        extent = h*rng.uniform(.099,.186)
        index = min(5,max(1,int((z/h-.724)*11.97+2.461+hue+rng.uniform(-.893,.894))))
        if j%4==1:
            base = (.636*x,.627*d,.823*z)
            crown.tube(trunk,base,.021*h,tone,.012*h,n=5)
            crown.tube(base,branch,.013*h,tone,.007*h,n=4)
        mat = '%s leaf %d'%(kind,index)
        crown.lump(x,d,z,.843*extent,.789*extent,extent*.939,mat,rng,n=6)
        for k in range(8 if lush else 4):
            phi = detail.uniform(-.831,1.619)
            t = k*2.399+phi*.371
            r = extent*detail.uniform(.591,.916)
            at = x+cos(t)*r*cos(phi),d+sin(t)*r*cos(phi),z+r*sin(phi)
            tint = max(0,min(6,index+detail.choice((-1,0,0,1))+(1 if phi>.546 else 0)))
            shade = '%s leaf %d'%(kind,tint)
            v = extent*detail.uniform(.216,.469)
            crown.lump(*at,v,.867*v,1.041*v,shade,detail,n=5,bands=2)
            for tip in (-1,1):
                leaf(crown,at,v*1.487,v*.759,t+.718*tip,v*detail.uniform(-1.3,1.),shade)
        for k in range(11 if lush else 2):
            q = 2.39996*k
            b = rng.uniform(-1.34,1.279)
            position = (x+cos(q)*cos(b)*extent,d+sin(q)*cos(b)*extent,z+sin(b)*extent)
            shade = max(0,min(6,index+rng.choice((-1,0,0,1))+(1 if b>.77 else 0)))
            mat = '%s leaf %d'%(kind,shade)
            if lush and k%3==1:
                m = rng.uniform(.147,.299)*extent
                crown.lump(*position,m,m,m*1.247,mat,rng,n=5,bands=2)
            leaf(crown,position,h*.039,h*.017,q,.033*h*sin(b),mat)


def promenade(plots):
    rng = Random(5384)
    p = city.child(name='Kades')
    for x,d,h in ((-4.193,-1.031,3.947),(-4.153,2.571,2.941),(-4.437,6.731,3.461),
                  (-4.057,9.813,3.153),(-4.391,15.061,3.863),(-4.274,18.127,3.27),
                  (-4.147,21.174,3.29),(-4.321,25.919,3.617),
                  (4.217,24.613,3.475),(4.097,20.151,3.211),(4.293,16.069,3.61),
                  (4.133,11.213,2.71),(4.177,7.846,3.719),(4.164,4.686,2.314),
                  (4.239,-7.291,2.373),(4.116,-12.391,2.881),(4.283,-17.326,3.387),
                  (8.493,-.623,3.047),(9.413,2.177,3.157),(10.361,5.219,3.583),
                  (11.076,-.816,2.961),(13.684,-1.389,1.879),(16.941,-.791,2.373),
                  (19.321,-.847,2.219)):
        q = p.child(x,d,high)
        q.box(.0,.0,.034,.431,.431,.081,'Limestone')
        q.box(.0,.0,.077,.343,.343,.024,'Moss')
        linden(q,h,rng)
    b = bend.child(name='Lindebomen')
    for s in (-1,1):
        d = -11.979 if s<0 else -.741
        while d>-91.:
            if min(abs(d-t) for t in (-3.541,-27.149,-53.314))>1.216:
                h = rng.uniform(2.499,3.654) if d<-16. or s>0 else 2.143
                x = rng.uniform(4.121,4.469)
                q = b.child(s*x,d,high)
                q.x *= min(1.,(5.421-x)/(.521*h))
                linden(q,h,rng,d>-63.)
            d -= rng.uniform(3.714,5.173)
    for near in (True,False):
        yard = (bend if near else city).child(name='Binnenhoven')
        for s in (-1,1):
            for j in range(10):
                x = s*(9.096+j*3.882)
                a,b = bounds(x,near)
                d = min(b-.741,26.)-rng.uniform(.076,5.841)
                while d>max(a+1.16,-84.):
                    u,v = block_local(x,d,near)
                    free = near or not occupied(x,d,.191,.19,False)
                    if free and abs(u)<36.+.119*v:
                        if s<0. and j<2 and near and d>-14.471:
                            d -= 5.141
                            continue
                        # Find a pocket between the eaves. The rows vary in
                        # depth and their alleys do not line up across plots.
                        walls = [(i,k,w,l) for i,k,w,l in plots[near]
                                 if abs(x-i)<4. and abs(d-k)<6.]
                        options = []
                        for dx in (-.36,-.18,.0,.18,.36):
                            for dy in (-1.29,-.61,.0,.61,1.29):
                                if occupied(x+dx,d+dy,.42,.42,near):
                                    continue
                                room = min((sqrt(max(.0,abs(x+dx-i)-w)**2+max(.0,abs(d+dy-k)-l)**2)
                                            for i,k,w,l in walls),default=2.)
                                options.append((room-.079*abs(dy)-.099*abs(dx),room,dx,dy))
                        if options:
                            _,room,dx,dy = max(options)
                            if room>.439:
                                tree = yard.child(x+dx,d+dy,high)
                                height = min(rng.uniform(2.816,4.317),2.317+room*1.341)
                                # An alley often has much more space along
                                # its length than between the houses.
                                across = .924*room
                                along = min((max(.0,abs(d+dy-k)-l) for i,k,w,l in walls
                                             if abs(x+dx-i)-w<across),default=2.)
                                tree.x *= min(1.,across/(.521*height))
                                tree.d *= min(1.,max(room,along)/(.521*height))
                                linden(tree,height,rng,False)
                    d -= rng.uniform(4.841,10.716)


def fiets(f,paint,rider=False):
    # The rims are open. Little step-through frames, panniers and wicker baskets.
    for x in (-.116,.116):
        for i in range(12):
            def point(k,r):
                a = k*pi/6.
                return x+sin(a)*r,.0,.071+cos(a)*r
            f.face([point(i,.071),point(i,.053),point(i+1,.053),point(i+1,.071)],
                   'Cast iron')
            if i%3==0:
                f.face([(x,.0,.071),point(i,.061),point(i+.159,.061)],'Tin')
    for a,b in (((-.117,.071),(-.051,.157)),((-.117,.071),(.0,.069)),
                ((-.051,.157),(.0,.069)),((.0,.069),(.074,.147)),
                ((.116,.071),(.063,.191))):
        f.beam((a[0],.0,a[1]),(b[0],.0,b[1]),.016,.017,paint)
    f.box(-.043,.0,.161,.076,.041,.021,'Walnut')
    f.box(-.114,.0,.161,.087,.041,.014,'Cast iron')
    f.tube((.064,-.054,.193),(.064,.054,.193),.007,'Tin',n=4)
    if rider:
        f.tube((-.051,.0,.149),(-.004,.0,.264),.039,paint,.033,n=6)
        f.lump(.009,.0,.298,.029,.033,.039,'Skin',n=6)
        f.lump(.009,.0,.323,.034,.037,.026,'Walnut',n=6)
        for s in (-1,1):
            f.tube((-.003,.026*s,.237),(.067,.044*s,.197),.016,'Skin',n=5)
            f.line([(-.053,.014*s,.143),(.037,.026*s,.091+.036*s),
                    (-.013,.031*s,.079+.029*s)],.018,'Lapis',n=4)
    else:
        f.box(.147,.0,.171,.074,.083,.064,'Wicker')


def on_the_bridge():
    rng = Random(1405)
    f = city.child(z=high+.019,name='Fietsen')
    for i,x in enumerate((-3.179,-2.721,-1.983,-1.464,-.279,.23,.974,1.487,2.78,3.141)):
        g = f.child(x,-.679,turn=rng.uniform(-13.,19.)+(180. if i%3 else .0))
        fiets(g,rng.choice(('Enamel','Cornflower','Canary','Emerald','Scarlet')))
    for i,x in enumerate((-1.781,-.191,.841,2.376)):
        g = f.child(x,.311 if i%2 else -.141,turn=180. if i%2 else .0)
        fiets(g,('Parasol','Emerald','Canary','Teal')[i],True)
    for i in range(13):
        x = rng.uniform(-3.539,3.421)
        d = .643 if i%3 else -.396
        visitor(f.child(x,d,turn=90. if i%2 else -71.),rng,.279)
    for s in (-1,1):
        for i in range(16):
            d = rng.uniform(-17.191,19.611) if s>0 else rng.uniform(-4.46,14.337)
            g = city.child(4.769*s,d,high,rng.uniform(-146.,99.),'Wandelaars')
            visitor(g,rng,.261)
    for i in range(18):
        g = city.child(rng.uniform(7.691,12.011),rng.uniform(-.594,3.494),high,
                       rng.uniform(-141.,179.),'Wandelaars')
        visitor(g,rng,.259)


def minituin(f,width,tint,rng,open_air=True):
    f.box(.0,.0,.073,width,.293,.141,'Limestone' if open_air else 'Walnut')
    f.box(.0,.0,.134,width+.034,.331,.059,'Pale courses' if open_air else 'Cedar')
    f.box(.0,.0,.164,width-.057,.273,.081,'Moss')
    flora = f.child(name='Tulpen')
    count = round(width*9)
    for j in range(count):
        g = flora.child(width*((j+.5)/count-.5),rng.uniform(-.091,.077),.201)
        for i in range(4):
            head = rng.uniform(.117,.193)
            a = i*pi*.5
            leaf(g,(.0,.0,.0),.149,.061,a,rng.uniform(.06,.141),'Linden leaf %d'%(i+1))
            g.lump(.071*cos(a),.057*sin(a),head*.593,.063,.049,.071,
                   tint if i%3 else 'Carnation',rng,n=5,bands=2)


def market(f,rng,cloth,bloom):
    for x in (-.581,.581):
        for d in (-.227,.227):
            f.box(x,d,.254,.037,.039,.531,'Walnut')
    f.box(.0,.0,.151,1.254,.517,.244,'Mast')
    f.box(.0,-.269,.174,1.207,.036,.131,cloth)
    for s in (-1,1):
        f.box(.0,.277*s,.523,1.269,.043,.061,'Walnut')
        for j in range(8):
            a = -.697+.174*j
            tint = cloth if j%2 else 'Sail'
            f.face([(a,.0,.673),(a+.174,.0,.673),(a+.174,.347*s,.537),
                    (a,.347*s,.537)][::s],tint)
            panel(f,a+.087,.347*s,.497,.174,.081,tint)
    for x in (-.34,.341):
        minituin(f.child(x,.0,.249),.529,bloom,rng,False)
    visitor(f.child(.119,.384),rng,.264)
    if rng.random()<.497:
        f.light('Marktkraam',(.0,-.319,.421),.236,.113,'ffbc57')


def bloemenmarkt():
    """The sight line across the flower market stays low enough to see the boat."""
    rng = Random(837)
    stalls = city.child(z=high,name='Bloemenmarkt')
    paving = stalls.child(name='Marble tiles • Straatklinkers')
    paver(paving,-11.541,-8.889,.007,13.971,3.893,'Porphyry')
    for j in range(8):
        x = -17.011+1.539*j
        f = stalls.child(x,-7.661,turn=rng.uniform(-1.761,1.16))
        market(f,rng,('Parasol','Canary','Emerald','Cornflower')[j%4],
               ('Geranium','Canary','Carnation','Lilac','Marmalade')[j%5])
        for i in range(rng.randint(2,4)):
            visitor(f.child(-.53+i*.367,rng.uniform(-1.041,-.617),turn=173.),rng,.261)
        paver(paving,x,-9.437,.011,1.441,.094,'Cobble')
    for j in range(2):
        q = stalls.child(-6.287,-3.913-1.626*j,turn=-87.34)
        market(q,rng,'Canary' if j else 'Parasol','Geranium')
    for i in range(7):
        x = -17.633+1.681*i
        if i%3:
            minituin(stalls.child(x,-10.047),1.457,'Berries' if i<4 else 'Canary',rng)
        else:
            lamp(stalls.child(x,-10.041),.839,True,True)
    for j in range(3):
        x = -12.247+2.071*j
        f = stalls.child(x,-11.551,turn=-1.39)
        for u in (-.461,.49):
            parasol(f.child(u),'White paint' if j%2 else 'Canary',.427,rng,True)
    for i in range(29):
        q = stalls.child(rng.uniform(-10.491,-5.491),rng.uniform(-13.473,-12.417),
                         turn=rng.uniform(-179.,181.))
        visitor(q,rng,.269)
    for x,d in ((-16.639,-10.871),(-13.917,-11.361),(-6.991,-11.361)):
        q = stalls.child(x,d)
        q.tube((.0,.0,.0),(.0,.0,.191),.203,'Limestone',.241,n=8)
        linden(q.child(z=.143),rng.uniform(1.593,1.837),rng)
    for i in range(5):
        q = stalls.child(-5.016,-6.713-i*1.717,turn=-90.)
        if i%2:
            bench(q)
            visitor(q.child(z=.079),rng,.227,True)
        else:
            minituin(q,.976,'White paint' if i==2 else 'Geranium',rng)
    jardin = bend.child(z=high,name='Oude tuin')
    paving = jardin.child(name='Marble tiles • Tuinpad')
    for j in range(3):
        x = -10.891+j*2.613
        paver(paving,x,-8.387,.006,1.681,8.973,'Moss')
        for i in range(4):
            q = jardin.child(x,-5.067-i*2.191)
            if not i%2:
                linden(q,rng.uniform(1.493,2.176),rng)
            else:
                minituin(q,1.419,'Carnation' if j==1 else 'Canary',rng)
            if j==2:
                bench(q.child(x=1.231,turn=90.))
    for j in range(5):
        lamp(jardin.child(-4.716,-4.991-j*3.29),.697,False,j%2==1)
    for i in range(24):
        q = jardin.child(rng.uniform(-5.123,-4.071),rng.uniform(-13.313,-3.981),
                         turn=rng.uniform(-177.,181.))
        visitor(q,rng,.271)


def sloep(f,paint,rng,crew=False):
    # Low open dinghies nestle along the wharf, with a strip of exposed timber.
    contour = [(-.846,-.17),(-.361,-.241),(.414,-.203),(.771,-.093),(.903,.0),
               (.771,.093),(.414,.203),(-.361,.241),(-.846,.17)]
    for z,r,h,q,tone in ((-.087,.861,.119,1.,paint),(.119,1.,.149,1.043,'Cream paint'),
                         (.149,1.043,.163,1.041,'Walnut'),(.163,1.041,.067,.861,'Mast')):
        for (x,y),(u,v) in zip(contour,contour[1:]+contour[:1]):
            f.face([(x*r,y*r,z),(u*r,v*r,z),(u*q,v*q,h),(x*q,y*q,h)],tone)
    f.face([(x*.861,y*.861,.069) for x,y in contour],'Walnut')
    for j in range(3):
        x = -.631+.447*j
        f.box(x,.0,.129,.141,.359,.027,'Mast')
        if crew:
            visitor(f.child(x,.0,.137,-86.),rng,.269,True)
    if crew:
        f.tube((.0,-.431,.021),(.293,.471,.161),.016,'Tin',n=5)
        f.tube((-.046,-.573,.027),(.0,-.441,.049),.031,'Canary',n=5)
    else:
        f.box(-.641,.0,.171,.193,.141,.116,'White paint')
        for x in (-.493,.237):
            f.tube((x,-.184,.117),(x,-.317,.176),.011,'Walnut',n=5)


def bierboot(f):
    """Electric delivery barge. A folding crane lifts the loads onto the wharf."""
    f.box(.0,.0,.031,3.341,.681,.163,'Old green')
    f.box(.0,.0,.113,3.393,.713,.079,'Canal blue')
    f.box(.0,.0,.151,3.354,.673,.043,'Slate')
    f.box(-1.247,.0,.261,.586,.591,.213,'White paint')
    f.box(-1.247,.0,.464,.539,.564,.243,'Smoke glass')
    for i in range(4):
        f.box(-1.513+i*.177,.0,.476,.026,.583,.269,'White paint')
    f.box(-1.237,.0,.587,.593,.631,.059,'Sail')
    wimpel(f.child(-1.534,.0,.584))
    for s in (-1,1):
        f.box(.0,s*.34,.189,3.354,.036,.083,'White paint')
        for j in range(4):
            x = j*.811-1.241
            f.lump(x,.374*s,.137,.084,.031,.081,'Pitch',n=6)
    for x in (-.591,-.294,.017,.339,.691):
        for d in (-.139,.139):
            f.tube((x,d,.164),(x,d,.439),.117,'Tin',n=8)
            for z in (.189,.39):
                f.tube((x,d,z),(x,d,z+.021),.121,'Cast iron',n=8)
    f.tube((1.214,.0,.161),(1.214,.0,.593),.099,'Canary',.077,n=7)
    f.beam((1.217,.0,.537),(.843,.0,.858),.089,.11,'Canary')
    f.beam((.831,.0,.849),(-.437,.0,.696),.079,.081,'Canary')
    f.tube((-.416,.0,.711),(-.416,.0,.527),.011,'Cast iron',n=5)
    f.lump(-.416,.0,.529,.031,.029,.027,'Bronze',n=5,bands=2)
    f.lump(1.573,.0,.226,.056,.041,.039,'Lamp glass',n=5,bands=2)


def boats():
    rng = Random(773)
    for u,d in ((1.883,7.416),(1.883,10.126),(-1.876,15.671),(1.876,-14.319)):
        g = city.child(u,d,.0,90. if u>0 else -90.,'Sloepen')
        sloep(g,rng.choice(('Teal','Lapis','Parasol')),rng)
    bierboot(bend.child(-1.671,-12.71,.0,-90.,'Bierboot'))
    for u,d in ((1.891,-6.611),(1.891,-8.539),(-1.896,-17.413),(-1.896,-19.443),
                (-1.896,-21.471),(1.891,-32.701),(1.891,-39.378),(-1.899,-47.43),
                (1.891,-59.433),(1.891,-61.416),(-1.876,-66.917)):
        g = bend.child(u,d,.0,90. if u>0 else -90.,'Sloepen')
        sloep(g,rng.choice(('Wine','Old green','White paint','Indigo')),rng)
    for u,d in ((.37,-16.127),(-.71,-35.403),(.381,-56.711)):
        g = bend.child(u,d,.0,rng.uniform(-114.,-72.),'Roeiboten')
        sloep(g,rng.choice(('Scarlet','Canary','Emerald')),rng,True)
    boot(bend.child(.461,-43.097,.0,85.671,'Veerboot'))


group('10  •  Domtoren')
canal()
quays()
toren()
maarten()
rondvaart()
group('20  •  Binnenstad')
horizon()
terraces()
domkerk()
plots = districts()
group('30  •  Werven')
werven()
promenade(plots)
on_the_bridge()
bloemenmarkt()
boats()
finish()
