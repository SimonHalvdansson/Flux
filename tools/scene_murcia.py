"""Murcia. The limestone towers and carved altarpiece of Plaza Belluga.

The front looks west-south-west (246 degrees) and stands turned by 22 degrees, so the camera looks
due east. North is on the left, with the bell tower. The Segura comes from the right.
"""
from math import atan2, cos, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments

pitch, distance, target = 13.476, 211.437, 4.171
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd

origin, turn = (.874,.319), 21.986
cs, sn = cos(radians(turn)), sin(radians(turn))
high = .131
city = Frame('Plaza del Cardenal Belluga',*origin,high,turn)
church = city.child(z=.343,name='Catedral de Santa María')
tower = church.child(-4.197,6.061,name='Torre de la Catedral')


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def edge(x):
    """Depth at which the turned old town ends and the city behind it begins."""
    return min(16.2+.404*x,12.2)


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the stone courses with the walls, including on detached chapels."""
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


ashlar('Carrascoy stone','ebcca4','bc9164','a78261',church,.091)
ashlar('Murcia stone','f6daae','e1b78e','b5936f',church,.082)
ashlar('Belluga ashlar','dec6a7','a58269','81654d',church,.116)
ashlar('Huerta brick','dd8257','994531','cc8661',city,.046,True)
for name,tone,shade in (
        ('Porcelain','fff9e6','f4e1c2'), ('White lime','fff4df','f1d6b3'),
        ('Limestone','f7ecda','cbbca6'), ('Pale courses','eedccb','d2b697'),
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
        ('Carved stone','ffe9c7','ebc895'), ('Buff','edc99d','bf8c5f'),
        ('Cornice','ffdaae','d8a570'), ('Old stone','927154','513f33'),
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
for family,tones in (
        ('Citrus',('17331a','24461a','365b1b','42681f','678727','8a9d35','c1c443')),
        ('Mulberry',('19291a','2e4222','436323','638224','7c9230','9faf3b','ccd361'))):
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
            'Huerta brick','White lime','Blue grey'],7.,33.,.409)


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

def rail(f,w,h,n,mat='Cast iron',cap=None):
    for i in range(n+1):
        u = w*(i/n-.5)
        f.box(u,.0,.5*h,.019,.019,h,mat)
    for z in (.231*h,h):
        f.box(.0,.0,z,w+.019,.023,.023,(cap or mat) if z==h else mat)


def pediment(f,w,r,wall='Cornice',edge='Carved stone',trim=True):
    f.prism([(-.5*w,.0),(.5*w,.0),(.0,r)],.0,.097,wall)
    f.box(.0,-.033,.0,w+.067,.119,.049,edge)
    for s in (-1,1):
        f.beam((s*w*.531,-.027,-.017),(.0,-.027,r+.013),.053,.134,edge)
        if trim:
            f.beam((s*w*.449,-.064,.0),(.0,-.064,r-.037),.024,.059,'Carving')


def arched_pane(f,w,h,glass,trim='Carved stone',dark='Walnut',detail=True):
    rise = min(w*.569,h*.341)
    arch(f,w,h-rise,rise,.039 if detail else .026,trim,glass,n=8,deep=detail)
    f.box(.0,-.016,.0,w+.113,.093,.047,trim)
    if detail:
        for i in (-1,0,1):
            t = w*.23*i
            u = h-.137*abs(i)*rise
            panel(f,t,-.024,.5*u,.017 if not i else .011,u,dark)
        for i in range(1,6):
            panel(f,.0,-.021,(h-rise)*i/5.,w,.016,dark)


def pilaster(f,w,h,mat='Moulding',fine=True):
    f.box(.0,.0,.5*h,w,.736*w,h,mat)
    for z,a,b,tone in (
            (.061,1.446,.123,'Cornice'),(.151,1.216,.066,'Carved stone'),
            (h-.206,1.174,.041,'Cornice'),(h-.129,1.291,.116,'Carving'),
            (h-.034,1.444,.071,'Carved stone')):
        f.box(.0,.0,z,w*a,.783*w*a,b,tone)
    if fine:
        for s in (-1,1):
            f.tube((.47*s*w,-.387*w,h-.124),(.47*s*w,-.571*w,h-.124),
                   .184*w,mat,n=8)
            f.tube((.47*s*w,-.51*w,h-.124),(.47*s*w,-.59*w,h-.124),
                   .071*w,'Shadow',n=7)


def oculus(f,rx,rz,mat,edge='Cornice'):
    vs,fs = [],[]
    n = 14
    for j in range(n):
        a,b = j*pi*2./n,(j+1)*pi*2./n
        for u,d in ((1.,-.013),(1.07,-.046),(1.281,-.031),(1.327,.0)):
            vs.append((rx*cos(a)*u,d,rz*sin(a)*u))
        for k in range(3):
            i,t = j*4+k,((j+1)%n)*4+k
            fs.append((i,i+1,t+1,t))
    f.shape(vs,fs,edge)
    f.face(vs[::4],mat)
    f.box(.0,-.021,.0,2.*rx,.013,.013,'Hollow')
    f.box(.0,-.021,.0,.013,.013,2.*rz,'Hollow')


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

def column(f,h,r,mat='Moulding',detail=True):
    f.tube((.0,.0,.117),(.0,.0,h-.131),r,mat,.854*r,n=10 if detail else 7)
    for z,tone in ((.057,'Cornice'),(h-.049,'Carved stone')):
        f.box(.0,.0,z,2.613*r,2.613*r,.114,tone)
    for z in (.117,h-.156):
        f.tube((.0,.0,z-.047),(.0,.0,z+.039),1.257*r,'Carving',n=9)
    if detail:
        for j in range(6):
            a = j*pi/3.
            x,d,z = radial(r,a,h-.104)
            f.lump(x,d,z,.377*r,.407*r,.691*r,'Carved stone',n=6,bands=2)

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
        f.light('Farol',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Cedar')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Walnut')



def figure(f, h, mat, pose=1., ornate=False):
    """Folded robes, bent arms and an off-centre head for the statuary groups."""
    n = 16 if ornate else 9
    profile = ((.025, -.033, .166), (.214, .014, .129), (.397, -.016, .122),
               (.559, -.025, .092), (.681, .018, .118), (.757, .021, .106), (.814, .036, .038))
    vs, fs = [], []
    for j, (z, x, r) in enumerate(profile):
        for i in range(n):
            a = 2*pi*i/n
            k = j*n+i
            fold = r*(1.129 if i%2 else .867)
            vs.append((h*(x*pose+fold*cos(a)), h*(.78*fold*sin(a)+.015), z*h))
            if j:
                next_i = j*n+(i+1)%n
                fs.append((k-n, next_i-n, next_i, k))
    f.shape(vs, fs, mat)
    f.lump(.051*h*pose, .013*h, .883*h, .083*h, .083*h, h*.115, mat, n=9, bands=4)
    f.lump(.054*h*pose, .043*h, .923*h, .094*h, .088*h, h*.085, mat, n=7, bands=3)
    for side in (-1, 1):
        a = (h*.086*side, 0, h*.735)
        b = (h*.204*side, -.051*h, h*(.588 if side*pose>0 else .649))
        reach = (.341 if ornate else .153)*h
        c = (side*reach, -.151*h, (.553 if side*pose>0 else .733)*h)
        f.tube(a, b, .054*h, mat, .036*h, 6)
        f.tube(b, c, .037*h, mat, .026*h, 6)
        f.lump(*c, .032*h, .043*h, .036*h, mat, n=5, bands=2)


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



def balustrade(f,w,h=.304,count=11,stone='Cornice'):
    f.box(.0,.0,.034,w+.023,.144,.071,stone)
    f.box(.0,.0,h-.021,w+.046,.161,.054,'Carved stone')
    for i in range(count):
        x = w*((i+.5)/count-.5)
        f.tube((x,.0,.04),(x,.0,h*.531),.032,stone,.049,n=5)
        f.tube((x,.0,h*.516),(x,.0,h-.033),.049,stone,.021,n=5)


def florets(f,r,mat='Cornice'):
    for i in range(7):
        a = i*2.*pi/7
        p = (r*.71*cos(a),-.041,r*.71*sin(a))
        f.lump(*p,r*.413,r*.313,r*.419,mat,n=5,bands=2)
    f.lump(.0,-.076,.0,r*.481,r*.331,r*.481,'Carving',n=7)


def classical(f,height,r):
    """Flutes, curled stone capitals, acanthus and separate square abaci."""
    profile(f,[(.0,1.447*r),(.051,1.447*r),(.077,1.203*r),(.117,1.237*r),
               (.153,r),(height-.284,.877*r),(height-.247,r),(height-.176,r),
               (height-.084,r*1.351),(height-.051,1.39*r)],'Moulding',16)
    for j in range(9):
        a = (j-4)*pi/8
        f.tube(radial(r,a,.163),radial(.874*r,a,height-.293),
               .061*r,'Carving',.057*r,n=4)
        if j%2:
            p = radial(1.107*r,a,height-.146)
            f.lump(*p,.301*r,.373*r,.667*r,'Carved stone',n=6,bands=2)
    for s in (-1,1):
        f.tube((s*r,-.948*r,height-.107),(s*r,-1.379*r,height-.107),
               .418*r,'Carved stone',n=8)
        f.tube((s*r,-1.34*r,height-.107),(s*r,-1.464*r,height-.107),
               .141*r,'Shadow',n=7)
    f.box(.0,.0,height-.031,3.156*r,3.016*r,.066,'Carved stone')


def pinnaculum(f,h=.657):
    profile(f,[(.0,.18*h),(.106*h,.187*h),(.164*h,.113*h),(.271*h,.104*h),
               (.294*h,.154*h),(.331*h,.173*h),(.727*h,.071*h),(.773*h,.034*h)],
            'Moulding',8)
    f.lump(.0,.0,.84*h,.093*h,.097*h,.124*h,'Carved stone',n=7)
    f.tube((.0,.0,.879*h),(.0,.0,1.047*h),.046*h,'Gilt',.009*h,n=6)


def campana(f,r):
    """A cast bell, with a pronounced lip, stock and hanging clapper."""
    f.box(.0,.0,.471*r,2.49*r,.431*r,.31*r,'Walnut')
    profile(f,[(-.891*r,.931*r),(-.827*r,.991*r),(-.706*r,.967*r),
               (-.546*r,.776*r),(.057*r,.537*r),(.224*r,.439*r),(.26*r,.314*r)],
            'Bronze',12,closed=True)
    profile(f,[(-.779*r,r),(-.673*r,r*.981)],'Cast brass',12)
    f.tube((.0,.0,-.847*r),(.0,.0,-1.139*r),.083*r,'Pitch',n=6)
    f.lump(.0,.0,-1.083*r,.176*r,.176*r,.198*r,'Cast brass',n=6)


def conjuratorio(f):
    f.box(.0,.0,.443,.513,.517,.933,'Carrascoy stone')
    for i in range(4):
        face = spoke(f,.259,i*pi*.5,.147)
        arch(face,.217,.431,.137,.044,'Carving','Hollow',n=6)
        face.box(.0,-.039,.011,.316,.126,.084,'Carved stone')
        face.box(.0,-.029,.686,.537,.091,.071,'Cornice')
        face.box(-.229,-.017,.346,.067,.071,.803,'Sandstone')
    f.box(.0,.0,.93,.591,.591,.073,'Carved stone')
    profile(f,[(.957,.341),(1.086,.281),(1.131,.126),(1.191,.111)],
            'Murcia stone',8,pi/8,True)
    pinnaculum(f.child(z=1.174),.317)


def bell_room():
    """Three open apertures and five bells in each elevation."""
    f = tower.child(z=6.836)
    half = 1.047
    f.box(.0,.0,.014,2.237,2.237,.127,'Moulding')
    for i in range(4):
        g = spoke(f,half,i*pi*.5,.063)
        for x,w,h in ((-.631,.287,1.131),(.0,.611,.989),(.631,.287,1.131)):
            doorway = g.child(x)
            rise = .52*w
            spandrel(doorway,w,h,rise,.121,'Murcia stone',n=8,lintel=1.596-h-rise)
            arch(doorway,w,h,rise,.061,'Cornice',n=9)
            if x:
                for k in range(2):
                    p = doorway.child(.0,.083,.377+k*.536)
                    campana(p,.111)
            else:
                campana(doorway.child(.0,.101,.716),.244)
                doorway.light('Campanario',(.0,.091,.146),2.617,.157,
                              'ffad42',(.0,.101,1.311))
        for s in (-1,1):
            g.box(s*.396,.057,.798,.183,.121,1.596,'Carrascoy stone')
            g.box(s*.904,.081,.798,.261,.197,1.596,'Carrascoy stone')
            column(g.child(s*.402,-.044),1.411,.061,detail=False)
            column(g.child(s*.901,-.031),1.411,.089,detail=False)
            g.box(.967*s,.057,1.491,.273,.31,.116,'Carving')
            pinnaculum(g.child(.954*s,.057,1.719),.49)
        g.box(.0,-.017,1.417,2.147,.213,.061,'Buff')
        g.box(.0,-.017,1.514,2.196,.173,.074,'Cornice')
    f.box(.0,.0,1.689,2.313,2.313,.124,'Carved stone')
    for i in range(4):
        balustrade(spoke(f,1.071,i*.5*pi,1.737),1.943,.204,11)
    g = f.child(z=1.766)
    profile(g,[(.0,1.094),(.13,1.047),(.161,.957),(.679,.957),
               (.701,1.017),(.781,1.061),(.811,1.047)],'Murcia stone',8,pi/8,True)
    for i in range(8):
        v = spoke(g,.886,i*pi/4,.421)
        oculus(v,.111,.117,'Arch shade','Carving')
        v.box(.343,-.017,.0,.071,.066,.491,'Moulding')
    profile(g,[(.809,.987),(.93,.944),(1.114,.861),(1.296,.719),
               (1.417,.531),(1.476,.357),(1.511,.211)],'Carrascoy stone',24,closed=True)
    for i in range(8):
        p = g.child(turn=22.5+45.*i)
        p.line([(.0,-r,z) for r,z in ((.997,.791),(.969,.941),(.876,1.131),
                (.727,1.308),(.551,1.416),(.316,1.496))],.039,'Cornice',n=6)
    h = g.child(z=1.484)
    profile(h,[(.0,.34),(.057,.353),(.11,.317),(.149,.266)],'Cornice',16,closed=True)
    profile(h,[(.097,.183),(.349,.183)],panes[4],12)
    for i in range(8):
        u = spoke(h,.231,i*pi/4)
        u.box(.0,.0,.241,.071,.081,.281,'Moulding')
    profile(h,[(.347,.267),(.389,.316),(.417,.319),(.527,.211),(.582,.093)],
            'Murcia stone',8,pi/8,True)
    finial(h.child(z=.563),.043,.244)
    h.prism([(.0,.686),(.146,.731),(.107,.673),(.163,.64),(.0,.627)],-.017,.034,'Gilt')
    for yaw in (-.344,1.223):
        # Warm uplights at the corners of the parapet pick out the dome ribs.
        station = spoke(g,1.419,yaw)
        station.light('Cúpula',(.0,.0,.354),4.491,.339,'ffc678',(.0,.716,1.117))
        station.light('Campanas',(.0,-.276,-1.617),5.314,.411,'ffba65',
                      (.0,.461,-.811))


def campanario():
    for level,(z,w,h) in enumerate(((.0,2.946,2.17),(2.17,2.716,2.143),(4.313,2.517,1.44),
                                    (5.753,2.334,1.083))):
        f = tower.child(z=z)
        tone = 'Carrascoy stone' if level in (0,2) else 'Murcia stone'
        f.box(.0,.0,h*.5,w,w,h,tone)
        for u,a,b,m in ((.084,.137,.146,'Carving'),(h-.267,.084,.067,'Cornice'),
                        (h-.164,.149,.119,'Buff'),(h-.047,.337,.087,'Carved stone')):
            f.box(.0,.0,u,w+a,w+a,b,m)
        for i in range(4):
            face = spoke(f,.5*w,i*pi*.5)
            for s in (-1,1):
                x = (w*.5-.171)*s
                if level<2:
                    face.box(.627*x,.0,h*.47,.104,.174,h*.867,'Buff')
                    column(face.child(x,-.073,.109),h-.317,.106)
                else:
                    face.box(x,.0,h*.463,.151,.199,h*.831,'Moulding')
            if level<2:
                panel(face,.0,-.006,h*.461,.647,1.117,'Hollow')
                arched_pane(face.child(d=-.011,z=h*.227),.47,.974,panes[2 if level else 1])
                pediment(face.child(d=-.071,z=h*.701),.891,.196,'Carving','Cornice',False)
                florets(face.child(d=-.117,z=h*.831),.097)
            elif level==2:
                clock(face.child(d=-.046,z=.687),.406)
                for s in (-1,1):
                    frame = face.child(.736*s,-.017,.331)
                    arched_pane(frame,.19,.591,panes[1],detail=False)
            else:
                arch(face.child(z=.129),.487,.397,.236,.056,'Moulding',panes[2],deep=True)
                face.box(.0,-.14,.03,1.514,.444,.091,'Buff')
                balustrade(face.child(d=-.331,z=.063),1.479,.24,9)
                for s in (-1,1):
                    balustrade(face.child(.683*s,-.146,.063,turn=90.),.34,.243,3)
        if level==3:
            for i in range(4):
                x,d,z = radial(1.464,pi/4+i*pi/2)
                conjuratorio(f.child(x,d))
    bell_room()


def scroll(f,s,scale=1.,tone='Carved stone'):
    # A pair of counter-curves used above the portals and around carved cartouches.
    path = ((.024,.031),(.14,.139),(.391,.097),(.489,.13),(.551,.271),
            (.487,.377),(.383,.391),(.33,.33),(.346,.239),(.417,.231))
    f.line([(s*x*scale,-.041,z*scale) for x,z in path],.043*scale,tone,n=6)
    f.lump(.409*s*scale,-.069,.249*scale,.063*scale,.049*scale,.067*scale,'Buff',n=6)


def wings(f,h,s):
    for side in (-1,1):
        v = side*h
        reach = .457 if side*s>0 else .537
        for j in range(5):
            a = (.061*v,.071*h,.677*h)
            b = ((reach-.033*j)*v,.141*h,(1.083-.079*j)*h)
            f.tube(a,b,.057*h,'Carved stone',.016*h,n=5)


def sculpture(f,h,s=1,angel=False):
    f.box(.0,.017,.031,.473*h,.478*h,.056,'Buff')
    figure(f.child(z=.036),h,'Relief',s,angel)
    if angel:
        wings(f,h,s)
    else:
        f.tube((.183*h*s,-.157*h,.069*h),(.173*h*s,-.126*h,1.074*h),.013,'Carved stone',n=5)


def niche(f,h,s,angel=False):
    w = .661*h
    rise = .534*w
    arch(f,w,h*1.069-rise*.33,rise,.051,'Cornice','Shadow',n=10,deep=True)
    f.box(.0,-.119,.023,w+.214,.393,.116,'Carving')
    f.box(.0,-.127,.116,w+.267,.461,.076,'Carved stone')
    sculpture(f.child(d=-.143,z=.13),h,s,angel)
    f.box(.0,-.126,h*1.36,w+.231,.293,.081,'Moulding')
    for side in (-1,1):
        scroll(f.child(d=-.216,z=h*1.341),side,h*.671)
    florets(f.child(d=-.219,z=h*1.506),h*.109)


def door(f,w,h,ceremony=False):
    tone = 'Bronze' if ceremony else 'Walnut'
    f.box(.0,-.026,h*.5,w,.084,h,'Arch shade')
    for s in (-1,1):
        leaf = f.child(.249*w*s,-.074)
        leaf.box(.0,.0,h*.493,.479*w,.041,h*.979,tone)
        for i in range(4):
            z = h*(.157+.226*i)
            panel(leaf,.0,-.026,z,.384*w,.181*h,'Mast' if ceremony else 'Cedar')
            panel(leaf,.0,-.031,z,.317*w,.153*h,'Walnut' if ceremony else 'Hollow')
            panel(leaf,.0,-.035,z,.233*w,.093*h,tone)
            leaf.tube((.0,-.031,z),(.0,-.054,z),.026,'Cast brass',n=7)
        leaf.box(-s*w*.179,-.056,h*.439,.019,.046,.141,'Gilt')
        u = (.5*w+.064)*s
        f.box(u,-.056,h*.5,.137,.143,h,'Moulding')
        f.box(u,-.079,h-.097,.191,.191,.137,'Carving')
    f.box(.0,-.063,h+.036,w+.467,.241,.149,'Moulding')
    f.box(.0,-.09,h+.144,w+.543,.291,.061,'Carved stone')
    if not ceremony:
        for s in (-1,1):
            scroll(f.child(d=-.194,z=h+.116),s,.977)
        florets(f.child(d=-.196,z=h+.331),.127)


def retablo_base():
    """Three portals and their flanking pairs of fluted Corinthian shafts."""
    f = church.child(name='Puerta del Perdón')
    f.box(.0,.174,1.613,9.153,.557,3.229,'Murcia stone')
    f.box(.0,-.127,1.61,4.36,.257,3.229,'Carrascoy stone')
    door(f.child(d=-.283),1.116,1.602,True)
    chorus = f.child(d=-.301,z=1.739)
    arch(chorus,1.211,.543,.621,.093,'Cornice','Shadow',n=16,deep=True)
    sculpture(chorus.child(d=-.158,z=.123),.79,-1)
    for s in (-1,1):
        sculpture(chorus.child(.397*s,-.201,.087),.514,-s,True)
        scroll(chorus.child(d=-.15,z=.859),s,1.21)
        column(chorus.child(.644*s,-.137,.036),.883,.091)
        f.light('Perdón',(.674*s,-1.137,1.844),3.236,.311,'ffb85e',(.151*s,-.417,2.741))
    florets(chorus.child(d=-.27,z=1.206),.131)
    for s in (-1,1):
        lower = f.child(2.957*s,-.127)
        door(lower,.784,1.269)
        niche(lower.child(z=1.817),.624,s)
        for x,d,r in ((.886,-.534,.127),(1.754,-.706,.179),
                      (2.174,-.603,.153),(3.849,-.321,.159),(4.231,-.246,.126)):
            post = f.child(s*x,d)
            post.box(.0,.0,.351,3.41*r,.67,.704,'Carving')
            post.box(.0,-.071,.386,2.813*r,.587,.427,'Moulding')
            post.box(.0,-.116,.381,2.139*r,.549,.331,'Buff')
            post.box(.0,.0,.084,3.643*r,.77,.163,'Cornice')
            post.box(.0,.0,.704,3.546*r,.73,.077,'Carved stone')
            classical(post.child(z=.731),2.097,r)
            post.box(.0,.0,2.971,3.487*r,.623,.319,'Cornice')
            post.box(.0,.0,3.13,3.571*r,.731,.101,'Carved stone')
        niche(f.child(s*1.331,-.383,.927),.791,s)
        for level in (2.863,3.114,3.217):
            f.box(3.32*s,-.273,level,2.677,.671,.093,'Carved stone')
        pilaster(f.child(s*4.476,-.11,.0),.217,2.827)
        f.light('Retablo',(3.649*s,-1.516,.367),8.713,.487,
                'ffad5d',(3.1*s,-.447,2.74))
    for z,w,d,b,h,mat in ((2.884,4.612,-.519,.644,.074,'Cornice'),
                          (3.063,4.307,-.364,.77,.247,'Murcia stone'),
                          (3.187,4.791,-.514,.783,.067,'Moulding'),
                          (3.257,4.677,-.386,.847,.091,'Carved stone')):
        f.box(.0,d,z,w,b,h,mat)
    for x in (-4.067,-1.919,1.919,4.067):
        f.box(x,-.453,3.251,.971,.964,.119,'Cornice')


def half_dome(f):
    """A real concave stone canopy over the central group."""
    n = 22
    vs,fs = [],[]
    for j in range(7):
        a = j*pi/14
        for i in range(n+1):
            t = i*pi/n
            x = 1.476*cos(a)*cos(t)
            d = .534*sin(a)
            z = 1.241*cos(a)*sin(t)
            vs.append((x,d,z))
            if i and j:
                k = (n+1)*j+i
                fs.append((k-n-2,k-n-1,k,k-1))
    end = len(vs)
    vs.append((.0,.534,.0))
    fs += [(end-n-1+i,end-n+i,end) for i in range(n)]
    f.shape(vs,fs,'Carving')
    for i in range(13):
        t = i*pi/12
        path = []
        for j in range(7):
            a = j*pi/14
            path.append((1.476*cos(a)*cos(t),.534*sin(a)-.016,1.241*cos(a)*sin(t)))
        f.line(path,.022,'Moulding',n=5)
    for i in range(3):
        r = 1.449+i*.157
        f.line([(r*cos(k*pi/n),-.037+i*.027,(r-.216)*sin(k*pi/n)) for k in range(n+1)],
               (.067,.103,.051)[i],('Carved stone','Buff','Cornice')[i],n=7)


def curve_wall(g,outline,base,mat,depth=.341):
    for (x,h),(u,z) in zip(outline,outline[1:]):
        points = [(x,base),(u,base),(u,z),(x,h)]
        g.prism(points if u>x else points[::-1],.0,depth,mat)
    for offset,d,r,tone in ((.0,-.07,.097,'Cornice'),(-.134,-.043,.043,'Carved stone')):
        g.line([(x,d,z+offset) for x,z in outline],r,tone,n=7)


def vase(f):
    profile(f,[(.0,.163),(.067,.197),(.14,.074),(.161,.091),(.249,.173),
               (.333,.139),(.379,.173),(.41,.107)],'Carved stone',12,closed=True)
    for j in range(7):
        a = 2.399*j
        r = .123+.031*j
        z = .839-.043*j
        f.tube((.0,.0,.289),radial(r,a,z),.017,'Gilt',.011,n=5)
        p = f.child(*radial(r,a,z))
        for s in (-1,1):
            p.tube((.0,.0,.0),(.046*s,.0,.109),.027,'Carved stone',.047,n=5)


def retablo_crown():
    f = church.child(name='Imafronte')
    g = f.child(d=-.334)
    g.box(.0,.23,4.147,4.171,.426,1.894,'Murcia stone')
    g.box(.0,-.11,4.124,2.094,.357,1.871,'Carrascoy stone')
    arched_pane(g.child(d=-.329,z=3.437),.914,1.421,panes[2],'Cornice','Walnut')
    for s in (-1,1):
        column(g.child(.689*s,-.314,3.373),1.476,.081)
        niche(g.child(1.127*s,-.149,3.493),.731,s)
        for x in (1.596,1.993):
            classical(g.child(x*s,-.214,3.324),1.674,.147)
            g.box(s*x,-.207,5.024,.557,.717,.164,'Moulding')
        scroll(g.child(d=-.523,z=4.851),s,.989)
        arc = [(s*x,z) for x,z in ((1.946,5.311),(2.213,5.121),(2.296,4.626),
                                   (2.474,4.183),(2.773,3.916),(3.136,3.843),
                                   (3.579,3.911),(3.874,4.033),(4.106,3.819))]
        curve_wall(g,arc,3.191,'Carrascoy stone')
        scroll(g.child(2.799*s,-.114,3.589),-s,.86)
        for x,h,stand in ((4.281,.727,3.389),(3.551,.573,3.931),(2.161,.57,5.164)):
            g.box(s*x,-.184,stand,.401,.424,.251,'Moulding')
            sculpture(g.child(s*x,-.183,stand+.121),h,-s)
        balustrade(g.child(2.936*s,-.337,3.303),1.401,.353,8)
    cap = [(x,5.071+1.421*sqrt(max(.0,1.-(x/2.074)**2))) for x in
           [2.074*(j/14.-1.) for j in range(29)]]
    curve_wall(g.child(d=-.213),cap,4.993,'Murcia stone',.731)
    half_dome(g.child(d=-.664,z=5.021))
    sculpture(g.child(d=-.521,z=5.183),.839,-1,True)
    for s in (-1,1):
        sculpture(g.child(.547*s,-.529,5.157),.427,-s,True)
        scroll(g.child(d=-.331,z=6.133),s,1.29)
        pinnaculum(g.child(1.554*s,-.211,5.979),.469)
        g.light('Asunción',(1.23*s,-1.373,4.796),3.67,.371,'ffc076',(.0,-.314,5.633))
    for s in (-1,1):
        bracket = [(s*x,h) for x,h in ((.0,6.673),(.361,6.649),(.731,6.557),
                   (1.043,6.423),(1.341,6.211))]
        curve_wall(g.child(d=-.547),bracket,6.117,'Carving',.477)
        scroll(g.child(.214*s,-.674,6.263),s,.743)
    florets(g.child(d=-.741,z=6.457),.191)
    vase(g.child(d=-.414,z=6.624))


def square():
    grid_mesh('Road bed',32,36,
              lambda i,j:xyz((i-16)*4.1875,edge((i-16)*4.1875)-(36-j)*3.977,high),'Pavement')
    for i in range(8):
        width = 10.413-.14*i
        d = -1.571+i*.107
        h = (i+1)*.043
        city.box(.0,d+1.431,h*.5,width,2.879,h,'Pale courses')
        city.box(.0,d,h-.011,width+.039,.064,.027,'Limestone')

def pantiles(f,w,b,h,tone,detail=False):
    inset = min(w*.471,b*.476)
    hip(f,w,b,h,tone,inset)
    a,c = .5*w,.5*b
    f.box(.0,.0,-.041,w-.039,b-.046,.116,'Cornice')
    f.box(.0,.0,.013,w,b,.059,'Dark tile')
    f.tube((-a+inset,.0,h),(a-inset,.0,h),.049,'Sienna',n=6)
    for s in (-1,1):
        for t in (-1,1):
            f.tube((a*s,c*t,.0),((a-inset)*s,.0,h),.047,'Sienna',n=6)
        if detail:
            n = round(w/.137)
            for j in range(1,n):
                x = (2.*j/n-1.)*a
                scale = min(1.,(a-abs(x))/inset)
                edge = (x,c*s,.009)
                peak = (x,c*s*(1.-scale),h*scale+.009)
                f.tube(edge,peak,.013,'Clay',n=4)


def buttress(f,h):
    f.box(.0,.0,.467*h,.361,.397,.943*h,'Carrascoy stone')
    for z in (.267,h*.517,h*.861):
        f.box(.0,.0,z,.436,.471,.081,'Cornice')
    f.box(.0,.0,h*.944,.391,.449,.151,'Moulding')
    pinnaculum(f.child(z=h*.967),.573)


def capilla_velez():
    f = church.child(3.607,11.586,name='Capilla de los Vélez')
    profile(f,[(.0,1.749),(.277,1.749),(.363,1.627),(2.517,1.627),
               (2.643,1.703),(2.791,1.703)],'Carrascoy stone',10,.1*pi,True)
    for i in range(10):
        face = spoke(f,1.551,.2*pi*i,.0)
        arch(face.child(z=.716),.331,.971,.527,.063,'Cornice',panes[i%7],pointed=True)
        face.box(.476,-.071,1.447,.157,.213,2.61,'Murcia stone')
        face.box(.0,-.107,2.311,1.056,.14,.117,'Carving')
        # Carved chain encircling the late Gothic chapel.
        for j in range(6):
            x = .163*(j-2.51)
            face.lump(x,-.137,.537,.133,.067,.041 if j%2 else .097,
                      'Moulding',n=6,bands=2)
        balustrade(face.child(d=-.097,z=2.779),1.031,.27,7)
        pinnaculum(face.child(.493,-.071,2.811),.489)
    profile(f,[(2.813,1.456),(3.334,.184)],'Russet tile',10,.1*pi,True)


def nave():
    rng = Random(1394)
    f = church.child(name='Santa María • Naves')
    tower.box(.0,.0,-.173,3.269,3.271,.391,'Belluga ashlar')
    tower.box(.0,.0,-.061,3.319,3.32,.121,'Cornice')
    f.box(.0,6.441,-.191,8.606,12.883,.431,'Belluga ashlar')
    f.box(.0,12.217,-.193,4.451,4.113,.421,'Carrascoy stone')
    profile(f.child(3.607,11.586),[(-.389,1.791),(.0,1.791)],'Belluga ashlar',
            10,pi*.1,True)
    profile(f.child(d=12.157),[(-.376,2.48),(.0,2.48)],'Belluga ashlar',
            12,pi/12,True)
    f.box(.0,6.174,1.864,4.877,11.731,3.734,'Belluga ashlar')
    pantiles(f.child(d=6.147,z=3.744,turn=90.),11.878,5.016,.847,'Maroon',True)
    for s in (-1,1):
        for j in range(6):
            x = 2.447*s
            d = 1.367+1.851*j
            side = f.child(x,d,2.511,turn=s*90.)
            arch(side,.597,.583,.37,.047,'Moulding',pane(rng),pointed=True)
            side.box(.0,-.028,.404,.034,.077,.833,'Cornice')
            side.box(.0,-.043,.067,.711,.134,.071,'Buff')
            if (s<0 and j in (2,3)) or (s>0 and j==5):
                continue
            aisle = f.child(3.326*s,d)
            aisle.box(.0,.0,1.151,1.821,1.851,2.309,'Murcia stone')
            aisle.box(.0,.0,.207,1.917,1.886,.394,'Carrascoy stone')
            aisle.box(.0,.0,2.294,1.904,1.897,.091,'Cornice')
            g = aisle.child(turn=90.*s)
            g.face([(-.94,-.924,2.333),(.94,-.924,2.333),(.94,.906,2.784),
                    (-.94,.906,2.784)],'Clay')
            arch(g.child(d=-.921,z=.577),.614,.839,.471,.071,'Moulding',
                 pane(rng),n=9,pointed=True)
            buttress(g.child(.861,-.934),2.347)
            f.beam((4.073*s,d+.837,2.171),(2.374*s,d+.837,3.53),.229,.297,'Carving')
            f.beam((4.037*s,d+.837,2.317),(2.374*s,d+.837,3.647),.091,.326,'Cornice')
    apse = f.child(d=12.157)
    profile(apse,[(.0,2.436),(.31,2.437),(.431,2.347),(3.626,2.347),
                  (3.736,2.463)],'Murcia stone',12,pi/12,True)
    profile(apse,[(3.729,2.464),(4.577,.173)],'Maroon',12,pi/12,True)
    for i in range(3,10):
        a = i*pi/6.
        face = spoke(apse,2.284,a)
        arch(face.child(z=1.136),.549,1.374,.671,.061,'Cornice',pane(rng),pointed=True)
        buttress(spoke(apse,2.401,a+pi/12),3.53)
    capilla_velez()


def balcony(f,w,depth=.194,quality=True):
    f.box(.0,-depth*.5,-.047,w+.114,depth+.093,.081,'Pale courses')
    if quality:
        for s in (-1,1):
            x = s*w*.353
            f.beam((x,-.014,-.177),(x,-depth*.771,-.054),.054,.097,'Sandstone')
            f.lump(x,-.063,-.131,.047,.119,.083,'Moulding',n=5,bands=2)
    frame = f.child(d=-depth)
    n = max(4,round(w/.093))
    rail(frame,w,.229,n)
    for s in (-1,1):
        f.box(s*w*.5,-depth*.5,.211,.019,depth,.029,'Cast iron')
    if quality:
        for j in range(n):
            u = w*((j+.5)/n-.5)
            frame.beam((u-w*.44/n,.0,.093),(u+w*.44/n,.0,.191),.011,.014,'Cast iron')


def window(f,w,h,glass,trim='Cornice',wood='Walnut',fine=True,shutter=None):
    f.box(.0,.0,.5*h,w+.087,.059,h+.094,trim)
    panel(f,.0,-.035,.5*h,w+.027,h+.033,'Pitch')
    panel(f,.0,-.039,.5*h,w,h,glass)
    f.box(.0,-.023,-.021,w+.139,.133,.047,trim)
    if fine:
        panel(f,.0,-.048,.5*h,.017,h,wood)
        for i in range(1,4):
            panel(f,.0,-.043,h*i*.25,w,.016,wood)
        f.box(.0,-.027,h+.057,w+.154,.101,.054,trim)
    if shutter:
        for s in (-1,1):
            a = f.child(s*(w*.5+.046),-.041,h*.5,turn=s*17.)
            a.box(.224*s*w,.0,.0,.429*w,.057,h+.086,shutter)
            for z in (-.277,.277):
                panel(a,.221*s*w,-.037,z*h,.344*w,.043,'Cedar')


def arms(f):
    shield = [(-.231,.179),(-.147,.211),(.0,.166),(.147,.211),(.231,.179),
              (.186,-.144),(.0,-.274),(-.186,-.144)]
    f.prism(shield[::-1],-.073,.121,'Carving')
    f.prism([(x*.823,z*.793) for x,z in reversed(shield)],-.131,.083,'Cornice')
    f.box(.0,-.16,-.023,.051,.071,.344,'Cast brass')
    f.box(.0,-.143,.043,.287,.081,.061,'Cast brass')
    for s in (-1,1):
        scroll(f.child(.14*s,-.1,-.177),s,.491)
    f.tube((.0,.0,.12),(.0,.0,.244),.041,'Gilt',n=5)
    f.tube((.0,.0,.246),(.0,.0,.311),.231,'Wine',.134,n=9)
    f.tube((.0,.0,.29),(.0,.0,.386),.143,'Wine',.061,n=9)


def palacio_portal(f):
    g = f.child(d=-.112)
    g.box(.0,.033,1.109,2.043,.296,2.217,'Pale courses')
    g.box(.0,-.091,2.829,1.769,.193,1.913,'Sandstone')
    arch(g.child(d=-.144),.893,.763,.447,.091,'Carved stone','Walnut',n=13,deep=True)
    for s in (-1,1):
        p = g.child(.683*s,-.194)
        column(p,1.387,.106,'Carving',True)
        p.box(.0,-.071,.149,.317,.317,.29,'Cornice')
        p.box(.0,.0,1.369,.341,.39,.107,'Carved stone')
        frame = g.child(.86*s,-.141,1.429)
        pilaster(frame,.197,1.571)
        scroll(g.child(d=-.217,z=2.771),s,1.339)
    panel(g,.0,-.172,.4,.034,.791,'Cedar')
    for x in (-.33,-.116,.116,.33):
        panel(g,x,-.173,.471,.13,.583,'Hollow')
    g.box(.0,-.179,1.391,2.361,.386,.106,'Cornice')
    g.box(.0,-.161,2.847,2.178,.311,.134,'Moulding')
    g.box(.0,-.141,3.411,1.813,.197,.113,'Carved stone')
    balcony(g.child(d=-.173,z=1.476),2.119,.351)
    window(g.child(d=-.219,z=1.509),.69,1.067,panes[3])
    for s in (-1,1):
        column(g.child(.517*s,-.252,1.517),1.161,.073,'Moulding')
        sculpture(g.child(.78*s,-.177,3.443),.481,-s,True)
    curve_wall(g.child(d=-.166),[(-.729,3.417),(-.569,3.73),(-.467,3.884),
                               (-.313,4.113),(.0,4.263),(.313,4.113),(.467,3.884),
                               (.569,3.73),(.729,3.417)],3.379,'Murcia stone',.326)
    arms(g.child(d=-.206,z=3.736))
    g.light('Escudo',(.0,-.836,2.91),4.61,.261,'ffc06f',(.0,-.061,3.986))
    g.light('Palacio',(.0,-1.131,.391),7.14,.273,'ffc671',(.0,-.31,1.481))


def episcopal():
    """The palace's north façade faces into the square, with its three doors."""
    rng = Random(1752)
    g = city.child(8.119,-3.944,.0,-90.,name='Palacio Episcopal')
    w,b,h = 13.461,4.171,3.941
    g.box(.0,.0,h*.5,w,b,h,'Wine')
    g.box(.0,.0,.241,w+.069,b+.083,.457,'Belluga ashlar')
    pantiles(g.child(z=h),w+.167,b+.167,.541,'Dark tile',True)
    for i in range(5):
        x = (i-2)*2.117
        g.box(x,.597,4.437,.236,.26,.581,'Wine')
        g.box(x,.597,4.721,.276,.297,.061,'Pale courses')
    for z,width,height,tone in ((.431,.111,.067,'Sandstone'),(1.367,.161,.091,'Cornice'),
                                (2.834,.133,.071,'Buff'),(3.669,.171,.097,'Cornice'),
                                (3.826,.243,.089,'Carved stone')):
        g.box(.0,.0,z,w+width,b+width,height,tone)
    for i in range(4):
        f = spoke(g,.5*(b if i%2==0 else w),i*pi/2)
        n = 15 if i%2==0 else 5
        span = (w if i%2==0 else b)/n
        for j in range(n):
            x = (j-(n-1)*.5)*span
            if i==0 and abs(x)<1.213:
                continue
            u = f.child(x,-.011)
            if i==0 and j in (1,n-2):
                arch(u.child(d=-.066),.531,.629,.291,.091,'Moulding','Walnut',n=9,deep=True)
                pediment(u.child(d=-.144,z=.991),.773,.217)
            else:
                window(u.child(z=.517),.346,.531,pane(rng),'Sandstone',fine=i<2)
            window(u.child(z=1.514),.441,.896,pane(rng,True),'Moulding',fine=i<2)
            window(u.child(z=3.011),.317,.436,pane(rng),'Buff',fine=False)
            if i<2:
                balcony(u.child(z=1.479,d=-.034),.637,.196,i==0)
                if j%2:
                    pediment(u.child(z=2.551),.689,.146,'Cornice','Moulding',False)
                else:
                    arch(u.child(z=2.399),.614,.124,.164,.057,'Carved stone')
                    florets(u.child(d=-.043,z=2.561),.096)
                for s in (-1,1):
                    u.box(.364*s,.0,2.133,.023,.023,1.261,'Coral')
                u.box(.0,-.021,3.517,.471,.074,.046,'Moulding')
        for s in (-1,1):
            corner = f.child(s*(n*span*.5-.136),-.044)
            for j in range(16):
                corner.box(.0,.0,.511+.203*j,.326 if j%2 else .221,.111,.183,'Cornice')
            pinnaculum(corner.child(z=3.913),.56)
    palacio_portal(g.child(d=-b*.5))
    # The coat of arms wing and lower court surface remain below the cathedral dome.
    wing = g.child(-5.094,4.741)
    wing.box(.0,.0,1.523,3.113,5.441,3.047,'Wine')
    pantiles(wing.child(z=3.073,turn=90.),5.526,3.287,.551,'Maroon')
    for j in range(7):
        for k in range(3):
            window(wing.child(1.566,(j-3)*.697,.231+.959*k,90.),.336,.579,pane(rng),
                   'Buff',fine=False)


def naranjo(f,h,rng,fruit=True,box=True,lush=True):
    """A loose umbrella of citrus cut through with bright individual fruits."""
    if box:
        f.box(.0,.0,.126,.553,.549,.237,'Sienna')
        f.box(.0,.0,.246,.583,.587,.057,'Clay')
        f.box(.0,.0,.284,.493,.468,.036,'Pitch')
        f.box(.0,.0,.046,.596,.597,.049,'Cedar')
    x,d = rng.uniform(-.091,.061),rng.uniform(-.077,.137)
    trunk = (x,d,h*.467)
    f.tube((.0,.0,.013),trunk,.041*h,'Bark',.029*h,n=7)
    crown = f.child(x,d,h*.756,name='Crown clusters • Huerta de Murcia')
    # Street trees are clipped narrower than the oranges in the plazas.
    span = rng.uniform(.326,.429)*h*(.693 if not (lush or fruit) else 1.)
    family = 'Citrus' if fruit else 'Mulberry'
    crown.lump(.0,.0,.0,span*.78,span*.69,span*.741,family+' leaf 1',rng,n=7)
    n = 14 if lush else 9
    for j in range(n):
        a = 2.399*j
        dz = rng.uniform(.486,.673)-1.066*j/n
        r = span*(.347+.411*cos(dz*2.387)+rng.uniform(-.081,.117))
        b = span*rng.uniform(.33,.537)
        p = (r*cos(a),r*sin(a),span*dz)
        if j>n-6:
            f.tube(trunk,(x+p[0],d+p[1],h*.756+p[2]),.024*h,'Trunk',.011*h,n=5)
        c = min(6,max(0,int(2.81+2.919*dz)+rng.randint(-1,1)))
        crown.lump(*p,b,b*.949,b*rng.uniform(.823,1.147),family+' leaf %d'%c,rng,n=6)
        for k in range(12 if lush else 3):
            q = rng.uniform(-.537,.547)*pi
            u = a+2.413*k
            tip = p[0]+b*cos(u)*cos(q),p[1]+b*sin(u)*cos(q),p[2]+b*sin(q)
            mat = family+' leaf %d'%min(6,c+rng.randint(-1 if c else 0,2))
            if lush or k==1:
                leaf(crown,tip,.107,.041,u,rng.uniform(-.113,.114),mat)
            if fruit and k<4 and rng.random()<.49:
                tone = rng.choice(('Tangerine glaze','Marmalade','Orange'))
                size = rng.uniform(.033,.056)
                crown.lump(*tip,size,size*.98,size*1.122,tone,n=6,bands=2)
            elif lush and k%4==3:
                crown.lump(*tip,.114,.134,.117,mat,rng,n=5,bands=2)


def parasol(f,cloth,r,rng,lit=False):
    h = .421+.129*r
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
            visitor(seat.child(z=.076,turn=175.),rng,.201,True)
    if lit:
        f.light('Café',(.011,-.067,.31),.707,.124,'ffd883')



def paving():
    surface('Mármol I','a9978e',.469,.11,('6b5957',(4.,6.,11.),.143))
    surface('Mármol II','bcb1a6',.41,.114,('776968',(4.,9.,12.),.161))
    surface('Mármol III','a6948e',.341,.126,('6f5e52',(7.,9.,13.),.141))
    rng = Random(1266)
    f = city.child(-1.547,-11.319,name='Marble tiles • Belluga')
    h = 3.167
    for i in range(5):
        for j in range(7):
            p = f.child((i-2)*h,(j-3)*h)
            paver(p,.0,.0,.009,h,h,'Pale courses')
            paver(p,.0,.0,.011,h-.087,h-.087,'Slate')
            paver(p,.0,.0,.014,h-.187,h-.187,'Limestone')
            for u in range(5):
                for v in range(5):
                    tone = rng.choice(('Mármol I','Mármol II','Mármol III','Mármol II'))
                    paver(p,(u-2)*.566,(v-2)*.566,.017,.559,.559,tone)
            for s in (-1,1):
                paver(p,.0,1.553*s,.019,h-.003,.058,'Sandstone')
            paver(p,1.547,1.547,.021,.471,.471,'Moulding')
            paver(p.child(1.547,1.547,turn=45.),.0,.0,.031,.261,.261,'Porphyry')


def ofrenda():
    """The spring procession reaches the cathedral. A tide of red and white
    carnations spreads from the image on the steps towards the square."""
    rng = Random(1739)
    altar = city.child(.0,-1.261,.061,name='Ofrenda • Manto de claveles')
    for i in range(3):
        altar.box(0,-.32,.086*i,2.86-.14*i,1.31-.1*i,.109,'Porphyry' if i<2 else 'Moulding')
    altar.box(0,-.28,.427,1.447,.617,.642,'Scarlet')
    altar.box(0,-.28,.741,1.631,.721,.083,'Gold leaf')
    # Full skirt with stripes radiating from the small gilt reliquary.
    for j in range(10):
        s = (j+.5)/10
        n = 27-2*j
        for i in range(n):
            t = (i+.5)/n*2-1
            a = t*1.27
            x = (1.336-.982*s)*sin(a)
            d = -.31-(.612-.377*s)*cos(a)
            z = .191+.681*s+.053*abs(t)
            m = 'Sail' if j in (0,8) or abs(round(4*t))%2 else ('Berries' if i%3 else 'Scarlet')
            altar.lump(x,d,z,.098,.079,rng.uniform(.064,.09),m,rng,n=6,bands=2)
    figure(altar.child(0,-.284,.817),.432,'Gold leaf',1,True)
    for i in range(21):
        a = i*pi/20
        r = .271 if i%2==0 else .222
        altar.tube((.164*cos(a),-.217,1.177+.164*sin(a)),(r*cos(a),-.217,1.177+r*sin(a)),
                   .014,'Gilt',.004,n=4)
    for s in (-1,1):
        altar.light('Luz de la ofrenda',(s*.857,-1.31,.627),3.9,.239,'ffca84',(.137*s,-.431,.816))
        for i in range(3):
            c = altar.child((1.473+.219*i)*s,-.166,.106)
            h = .797-.156*i
            profile(c,[(0,.089),(.074,.071),(.147,.023),(h-.189,.02),(h-.137,.061)],'Cast brass',7)
            profile(c,[(h-.137,.04),(h,.057),(h+.034,.007)],'Lamp glass',7)

    # Invented arch at the square entrance, after the spring flower arches
    # elsewhere in the centre. The centre stays open along the procession.
    arco = city.child(-1.481,-13.817,.029,name='Arco de primavera')
    for s in (-1,1):
        q = arco.child(1.641*s)
        q.box(0,0,.207,.556,.571,.413,'Porphyry')
        q.box(0,0,.425,.607,.61,.047,'Cornice')
        q.tube((0,0,.449),(0,0,1.167),.134,'Moss',n=9)
        for i in range(18):
            a = i*2.4
            q.lump(.114*cos(a),.109*sin(a),.472+i*.039,.118,.121,.108,
                   rng.choice(('Lemon grass','Moss','Berries','Carnation','Sail')),rng,n=5,bands=2)
        q.light('Primavera',(s*-.412,-.214,.563),4.65,.244,'ffcd80',(0,0,1.586))
    for i in range(39):
        a,b = i*pi/39,(i+1)*pi/39
        p = (1.641*cos(a),0,1.149+.977*sin(a))
        q = (1.641*cos(b),0,1.149+.977*sin(b))
        arco.tube(p,q,.124,'Moss',n=6)
        for j in range(6):
            t = j*pi/3+.37*i
            arco.lump(p[0]+.111*cos(a)*cos(t),.121*sin(t),p[2]+.107*sin(a)*cos(t),
                      .119,.117,.104,rng.choice((('Berries','Scarlet','Carnation'),('Sail','Sail','Canary'),
                      ('Bougainvillea','Bougainvillea light','Carnation'))[(i//4)%3]),rng,n=5,bands=2)
        if i%2==1:
            arco.lump(p[0]-.19*cos(a),-.13,p[2]-.189*sin(a),.036,.035,.04,'Lamp glass',n=6,bands=2)

    fila = city.child(z=.033,name='Peñas huertanas • Desfile')
    for i in range(43):
        d = -2.719-.291*i
        x = -1.45+1.31*max(0,1-i/27)+.31*sin(.21*i)
        for side in (-1,1):
            if rng.random()<.15:
                continue
            u = x+side*rng.uniform(.163,.342)
            v = d+rng.uniform(-.063,.062)
            f = fila.child(u,v,0,rng.uniform(153,194))
            visitor(f,rng,.248)
            if (i+side)%3:
                # A flared embroidered skirt and a shallow basket of flowers.
                mat = ('Emerald','Berries','Canary','Scarlet','Azure')[(i//6)%5]
                profile(f,[(.022,.085),(.046,.076),(.101,.039)],mat,8)
                profile(f,[(.033,.084),(.047,.079)],'Sail',8)
                f.tube((0,-.066,.123),(0,-.071,.164),.041,'Wicker',.064,n=6)
                f.lump(0,-.073,.185,.073,.064,.051,rng.choice(('Sail','Carnation','Berries')),rng,n=6,bands=2)
            if i in (2,12,22,33):
                t = .119*side
                f.tube((t,0,.024),(t,0,.741),.011,'Gilt',n=5)
                f.box(t,0,.656,.283,.014,.017,'Cast brass')
                panel(f,t,0,.512,.247,.288,'Scarlet' if i%2 else 'Teal')
                panel(f,t,-.009,.397,.244,.023,'Gilt')
                f.lump(t,-.013,.529,.051,.013,.061,'Gold leaf',n=6,bands=2)
    for i in range(32):
        d = rng.uniform(-12.87,-3.173)
        for side in (-1,1):
            x = (-2.823 if side<0 else .001)+rng.uniform(-.223,.253)
            visitor(fila.child(x,d,0,-75*side),rng,.218)
        if i%8==0:
            d = -3.46-i*.357
            for x in (-3.424,.761):
                lamp(fila.child(x,d),.654,False)


def square_life():
    rng = Random(1923)
    f = city.child(z=.021,name='Terrazas de Belluga')
    for x,d,h in ((4.617,-2.691,1.994),(3.614,-5.173,1.937),(3.687,-8.891,1.717),
                  (3.819,-12.774,2.161),(-6.629,-1.431,2.011),(-6.357,-3.293,1.871),
                  (-6.041,-5.347,1.741),(-6.133,-8.853,1.613),(-6.327,-12.117,1.763),
                  (-6.791,-15.61,1.913)):
        naranjo(f.child(x,d),h,rng)
    for x,d,yaw in ((2.117,-4.867,-90.),(-4.483,-8.421,90.),(-7.891,-9.161,90.)):
        row = f.child(x,d,.0,yaw)
        for i in range(3):
            parasol(row.child(i*1.231),rng.choice(('Butter','White lime','Cream paint')),
                    .584,rng,i!=1)
        for u in (-.74,3.197):
            lamp(row.child(u,-.287),.827,True,True)
    for i in range(29):
        x,d = rng.uniform(-3.776,1.361),rng.uniform(-18.917,-2.141)
        if d > -14.374 and -3.41 < x < .774:
            continue
        g = f.child(x,d,.0,rng.uniform(-130.,131.))
        visitor(g,rng,.233)
        if i%3:
            visitor(g.child(.147,-.061),rng,.211)
    for x,d in ((-5.823,-10.341),(-5.936,-4.243),(3.193,-13.761),(4.743,-4.317),
                (-5.411,-.443),(5.391,-.636)):
        lamp(f.child(x,d),.856,True)
    for x,d in ((-5.96,-6.647),(3.653,-10.617),(-5.861,-14.31),(3.677,-14.871)):
        g = f.child(x,d,.0,-90. if x>0 else 90.)
        bench(g)
        visitor(g.child(z=.063),rng,.202,True)


def cafe_fronts():
    """A shallow row on the north side leaves the carved portals open to view."""
    rng = Random(1903)
    street = city.child(-10.587,-6.871,turn=90.,name='Calle de la Frenería')
    for i,(tone,h) in enumerate((('Ochre wash',2.561),('Rose',2.964),
                                  ('Butter',2.711),('Cream paint',3.417),
                                  ('Coral',2.97),('Blue grey',3.731))):
        b,w = 2.543,2.849
        f = street.child((i-2.5)*2.927)
        f.box(.0,.0,h*.5,w,b,h,tone)
        f.box(.0,.0,.081,w+.077,b+.051,.157,'Belluga ashlar')
        if i in (1,4):
            f.box(.0,.0,h,w+.077,b+.117,.114,'Moulding')
            for j in range(4):
                edge = spoke(f,b*.5 if j%2==0 else w*.5,j*pi/2,h+.037)
                balustrade(edge,w if j%2==0 else b,.244,14)
            pergola(f.child(.33,-.071,h+.057),1.673,1.211,'Cornice')
        else:
            roof = ('Russet tile','Clay','Sienna','Maroon','Fresh tile','Dark tile')[i]
            pantiles(f.child(z=h),w+.091,b+.171,.427,roof,True)
            f.box(.711,.417,h+.421,.273,.217,.521,'Huerta brick')
            f.box(.711,.417,h+.69,.31,.267,.086,'Buff')
        for j in range(4):
            wall = spoke(f,(.5*b if j%2==0 else .5*w),j*pi/2)
            wall.box(.0,-.016,h*.34,b+.117,.067,.056,'White lime')
            for k in range(3):
                x = .817*(k-1)
                arch(wall.child(x,d=-.049,z=.041),.533,.53,.227,.061,'Buff',
                     pane(rng,True) if k else 'Walnut')
                for level in (1,2):
                    g = wall.child(x,-.009,(level+.147)*h/3.)
                    window(g,.353,.61,pane(rng),'Cream paint',fine=j in (0,2,3),
                           shutter='Blue grey' if j==0 or j==2 and i%2 else None)
                    if j==0 or level==1 and (j==2 or j==3 and not i):
                        balcony(g.child(d=-.036),.601,.13,False)
        for k in range(8):
            x = (k-3.5)*w/8.
            end = f.child(x,-b*.5,h*.309)
            cloth = 'Wine' if k%2 else 'Cream paint'
            end.face([(-.178,-.477,-.097),(.178,-.477,-.097),(.178,.0,.0),(-.178,.0,.0)],cloth)
            panel(end,.0,-.477,-.137,.357,.076,cloth)


def barrios():
    rng = Random(1559)
    town = District('Casco antiguo',1405,.02)
    for i in range(9):
        d = 13.491-i*3.39
        if i<4:
            west,east = -6.413,6.317
        else:
            west = -12.527
            east = 16.091 if i==4 else 11.743 if i<8 else 7.047
        for x,stop in ((-46.481,west),(east,43.114)):
            while x<stop:
                w,b = min(stop-x,rng.uniform(1.983,3.761)),rng.uniform(1.631,2.517)
                if w<1.661:
                    break
                u,v = x+w*.5,d+rng.uniform(-.193,.219)
                x += w+rng.uniform(.241,.534)
                bx,bd = world(u,v)
                if bd>25.871-(w*abs(sn)+b*cs)*.5 or abs(bx)>41.731:
                    continue
                if i<2 and ((-23.287<u<-15.697) or (15.337<u<21.811)):
                    continue
                if i in (5,6,7) and -28.<u<-15.:
                    continue
                h = rng.uniform(1.887,3.334)
                if abs(u)<11.:
                    h -= .57
                wall = rng.choice(('cream','white','rose','sandstone','ochre','white','brick'))
                roof = rng.choice(('redtile','tile','tile','zinc','redtile'))
                angle = radians(turn)+rng.uniform(-.046,.034)
                style,rise = rng.choice(('hip','flat','hip')),rng.uniform(.341,.591)
                count = rng.randint(0,2)
                if i==3 and 5.77<u<16.453:
                    continue
                if bd>edge(bx)-(w*abs(sn)+b*cs)*.5 or (u>0 and i<4):
                    # The riverside gardens open here, behind the palace.
                    continue
                town.house(bx,bd,high,w,b,h,3,wall,roof,angle,
                           style=style,bays=max(3,round(w*1.56)),
                           rise=rise,chimneys=count)
                if abs(bx)<35.:
                    block = Frame('Casas • Miradores',bx,bd,high,angle*180./pi)
                    detail_row(block,w,b,h,rise,style=='flat',round(400*bx+bd),bd<3.7 and abs(bx)<17.)
    for x in (-23.661,-21.37,-19.181,-16.767,-14.176,-8.414,7.471,10.317,13.226):
        naranjo(city.child(x,8.39),rng.uniform(1.371,2.637),rng,False,False,False)


def pergola(f,w,b,mat):
    for s in (-1,1):
        for t in (-1,1):
            f.box(.497*s*w,.497*t*b,.297,.061,.061,.611,mat)
        f.box(.49*s*w,.0,.587,.061,b+.134,.074,'Walnut')
    for i in range(9):
        f.box(.0,b*.133*(i-4),.633,w+.186,.069,.037,mat)
    for j in range(4):
        x = (j-1.5)*w*.23
        f.lump(x,.417*b,.681,.237*w,.204,.087,'Moss',n=7)
        f.lump(x,.491*b,.709,.176*w,.137,.063,'Bougainvillea',n=6,bands=2)


def detail_row(f,w,b,h,rise,flat,seed,near):
    rng = Random(seed)
    if flat:
        # Set parapets in from the edge of the roof slab. A proportional
        # offset used to put several faces flush with the tiles below.
        for s in (-1,1):
            f.box(.0,(.5*b-.064)*s,h+.119,w-.117,.077,.172,'Pale courses')
            f.box((.5*w-.067)*s,.0,h+.123,.081,b-.044,.187,'Limestone')
        if rng.random()<.47:
            pergola(f.child(-.163*w,-.087*b,h+.074),w*.473,b*.63,'Sandstone')
    else:
        x = w*.233
        f.box(x,-.074*b,h+.411,.173,.224,.693,'Huerta brick')
        f.box(x,-.074*b,h+.774,.244,.261,.061,'Pale courses')
        f.tube((-.287*w,.0,h+rise),(.287*w,.0,h+rise),.041,'Clay',n=6)
    face = f.child(d=-.5*b-.044)
    count = max(3,round(w*1.56))
    glass = rng.choice(('Pale blue','White lime','Celadon','Blue grey','Oxblood'))
    for j in range(count):
        u = w*((j+.5)/count-.5)
        if near:
            for level in (1,2):
                p = face.child(u,z=(level+.2)*h/3.)
                cap = 'White lime' if j%2 else 'Buff'
                p.box(.0,.011,.0,w*.667/count,.091,.051,cap)
                p.box(.0,.011,h*.197,w*.613/count,.081,.031,cap)
                if level==1 and rng.random()<.39:
                    balcony(p,w*.671/count,.134,False)
                for s in (-1,1):
                    p.box(.314*w/count*s,.029,h*.099,w*.136/count,.071,h*.191,glass)
        if j==0:
            p = face.child(u)
            p.box(.0,.0,h*.151,w*.737/count,.057,h*.307,'Carving')
            panel(p,.0,-.033,h*.141,w*.58/count,h*.29,'Walnut')
            panel(p,.0,-.039,h*.137,.017,h*.276,'Cedar')
        elif rng.random()<.381:
            g = face.child(u,z=h*.316)
            a = w*.467/count
            g.face([(-a,-.229,-.074),(a,-.229,-.074),(a,.0,.0),(-a,.0,.0)],glass)
            panel(g,.0,-.229,-.111,2.*a,.077,glass)


class Unseen:
    """Takes the place of a frame, so that a tree left out still uses its random numbers."""
    def __getattr__(self, name):
        return lambda *args, **options: self


def old_town_gardens():
    rng = Random(1778)
    f = city.child(name='Alamedas')
    for j in range(8):
        d = 11.781-3.391*j
        for k in range(19):
            x = -29.571+3.251*k+rng.uniform(-.713,.74)
            if j>=3 and -12.951<x<16.581:
                continue
            if j<=2 and -6.67<x<6.338:
                continue
            if j<2 and (-23.864<x<-15.831 or 15.184<x<22.141):
                continue
            if j in (4,5,6,7) and -27.83<x<-15.:
                continue
            u,v = world(x,d)
            if rng.random()<.447 or v>25.067:
                continue
            here = f.child(x,d) if v<edge(u)-.7 else Unseen()
            naranjo(here,rng.uniform(2.184,3.651),rng,False,False,False)
    for x,d,h in ((6.77,3.761,2.914),(8.571,3.78,3.171),(11.461,3.986,2.79),
                  (14.111,4.031,3.671),(-6.831,1.049,1.96),(-7.717,1.439,2.537),
                  (-13.034,-4.947,2.546),(-12.581,-11.921,2.749),
                  (5.371,6.747,2.913),(5.234,8.773,2.631)):
        naranjo(f.child(x,d),h,rng,False,False)


def romea():
    """The pale theatre front and three small busts above the upper gallery."""
    rng = Random(1862)
    f = city.child(-21.137,-3.987,name='Teatro Romea')
    f.box(.0,.0,1.679,7.81,4.199,3.361,'Cream paint')
    pantiles(f.child(z=3.354),7.941,4.307,.577,'Maroon')
    g = f.child(d=-2.11)
    g.box(.0,-.171,1.761,4.317,.381,3.534,'White lime')
    for s in (-1,1):
        for j in range(3):
            wall = f.child(s*3.917,(j-1)*1.193,.0,s*90.)
            for k in range(3):
                window(wall.child(z=.261+1.047*k),.431,.661,pane(rng),fine=False)
        for j in range(2):
            side = g.child(s*(2.637+.831*j))
            for k in range(3):
                window(side.child(z=.23+1.063*k),.436,.689,pane(rng),'Pale courses')
        pilaster(g.child(s*3.769),.176,3.317,'White lime',False)
    for i in range(5):
        u = (i-2)*.837
        door = g.child(u,-.374)
        arch(door,.49,.637,.289,.086,'Pale courses',panes[4],deep=True)
        arched_pane(door.child(z=1.384),.484,.921,pane(rng),'Pale courses','Cast iron')
        balcony(door.child(z=1.384),.627,.169,False)
    for i in range(6):
        column(g.child((i-2.5)*.827,-.447,1.353),1.269,.057,'White lime',False)
    for i in range(9):
        window(g.child((i-4)*.436,-.381,2.794),.227,.443,pane(rng),'Limestone',fine=False)
    for z,w,tone in ((1.187,7.834,'Pale courses'),(2.537,4.479,'Moulding'),
                     (2.641,4.617,'Porcelain'),(3.347,4.341,'Limestone'),
                     (3.546,4.661,'White lime')):
        g.box(.0,-.257,z,w,.627,.113,tone)
    g.box(.0,-.634,1.117,4.391,.981,.043,'Old copper')
    rail(g.child(d=-1.117,z=1.107),4.377,.141,32,'Cast iron')
    for s in (-1,1):
        for i in range(3):
            x = s*(.44+i*.817)
            g.tube((x,-.486,.714),(x,-1.107,1.093),.029,'Cast iron',n=5)
    for x in (-1.36,.0,1.36):
        bust = g.child(x,-.29,3.58)
        bust.box(.0,.0,.076,.329,.277,.169,'Buff')
        bust.lump(.0,.0,.186,.164,.119,.134,'Porcelain',n=7)
        bust.lump(.0,.0,.341,.096,.091,.139,'White lime',n=8)
        bust.lump(.0,.041,.394,.116,.091,.113,'Pale courses',n=7)
    for i in range(3):
        for s in (-1,1):
            x,d = 4.453*s,-3.093-i*1.779
            naranjo(f.child(x,d),rng.uniform(1.873,2.476),rng,False,True)
            parasol(f.child(x-.981*s,d),'Wine',.531,rng,i==1)
    for i in range(22):
        visitor(f.child(rng.uniform(-2.967,2.967),rng.uniform(-8.13,-3.31),
                        .0,rng.uniform(-91.,91.)),rng,.226)
    f.light('Teatro',(.0,-3.431,.217),9.745,.419,'ffad57',(.0,-2.361,2.441))


def santo_domingo():
    """The red-brick east end with its twin towers and small bellcote."""
    f = city.child(-19.571,11.863,name='Santo Domingo')
    f.box(.0,.0,1.619,4.157,4.641,3.257,'Huerta brick')
    pantiles(f.child(z=3.267),4.269,4.763,.651,'Maroon')
    for s in (-1,1):
        p = f.child(1.543*s,-1.891)
        p.box(.0,.0,1.941,1.073,1.137,3.896,'Huerta brick')
        g = p.child(z=3.871)
        for i in range(4):
            wall = spoke(g,.524,i*pi*.5)
            arch(wall.child(z=.156),.381,.474,.203,.041,'Carving','Hollow')
            for u in (-1,1):
                wall.box(.421*u,.0,.479,.091,.079,.911,'Clay')
        g.box(.0,.0,.476,1.041,1.041,.971,'Huerta brick')
        for z in (.043,.954):
            g.box(.0,.0,z,1.213,1.213,.134,'Sienna')
        profile(g,[(.977,.589),(1.179,.43),(1.314,.414),(1.391,.167)],
                'Maroon',8,pi/8,True)
        finial(g.child(z=1.37),.047,.364)
    g = f.child(d=-2.366)
    pediment(g.child(z=3.614),2.266,.913,'Huerta brick','Clay')
    g.box(.0,.0,3.413,2.161,.361,.634,'Huerta brick')
    arch(g.child(d=-.227,z=3.469),.429,.487,.29,.074,'Sienna','Hollow')
    campana(g.child(d=-.276,z=3.874),.134)
    oculus(g.child(z=2.871),.371,.371,panes[2],'Cornice')


def oval_dome():
    f = city.child(22.6,6.27,-.05,name='San Juan de Dios')
    levels = ((.0,1.967),(2.517,1.967),(2.579,2.044),(2.701,2.043),
              (2.833,1.81),(3.391,1.679),(3.553,1.78),(3.731,1.641),
              (4.041,1.37),(4.277,.977),(4.461,.66),(4.513,.24))
    for i in range(32):
        a,b = i*pi/16,(i+1)*pi/16
        for j,((z,r),(h,t)) in enumerate(zip(levels,levels[1:])):
            tone = ('Huerta brick','Sandstone','Cornice','Clay','Ochre wash','Buff',
                    'Dark tile','Maroon','Russet tile','Maroon','Dark tile')[j]
            def oval(r,a,z):
                return r*sin(a),-1.311*r*cos(a),z
            f.face([oval(r,a,z),oval(r,b,z),oval(t,b,h),oval(t,a,h)],tone)
            if i%4==0 and j>=6:
                f.tube(oval(r,a,z),oval(t,a,h),.041,'Sienna',n=5)
    profile(f,[(4.39,.331),(4.541,.283),(4.841,.26),(4.931,.117)],'Cream paint',12,closed=True)
    finial(f.child(z=4.89),.047,.296)
    face = f.child(d=-2.467)
    face.box(.0,.0,1.184,2.771,.497,2.393,'Coral')
    pediment(face.child(d=-.167,z=2.353),2.997,.65,'Huerta brick','Sandstone')
    door(face.child(d=-.271),.713,1.161)
    for s in (-1,1):
        pilaster(face.child(1.119*s,-.267),.186,2.337,'Sandstone',False)


def moneo():
    """An irregular rhythm of slender stone piers on the town hall annex."""
    rng = Random(1998)
    f = city.child(1.396,-23.941,name='Ampliación del Ayuntamiento')
    f.box(.0,.0,1.341,8.143,2.471,2.707,'Sandstone')
    f.box(.0,.0,2.707,8.117,2.443,.079,'Slate')
    f.box(1.561,.074,2.841,3.681,1.277,.261,'Limestone')
    for side in (0.,180.):
        face = f.child(turn=side).child(d=-1.233)
        for i,z in enumerate((.013,.849,1.467,2.081)):
            h = .811 if i==0 else .587
            face.box(.0,-.144,z,8.144,.341,.061,'Pale courses')
            for j in range(19):
                x = (j-9)*.419
                panel(face,x,-.013,z+h*.5,.421,h,'Old copper')
                panel(face,x,-.021,z+h*.5,.394,h-.061,pane(rng))
                if (i==1 and 6<=j<=11) or (i==2 and j in (2,3,13,14,15)) or (i==3 and j%3==0):
                    continue
                face.box(x+.191,-.166,z+h*.5,.081,.31,h,'Sandstone')
            for x in (-4.003,4.003):
                face.box(x,-.14,z+h*.5,.141,.33,h,'Pale courses')
            if i in (0,2):
                face.box(rng.uniform(-2.951,2.951),-.137,z+h*.5,1.313,.344,h,'Buff')
        face.box(.0,-.13,2.713,8.121,.358,.196,'Sandstone')
        for x in (-4.037,4.037):
            face.box(x,.613,2.741,.087,1.289,.121,'Carved stone')
        face.box(-.357,-.34,.916,2.817,.744,.117,'Carved stone')
        rail(face.child(-.357,-.663,.961),2.804,.231,18)
        face.light('Portal',(-.319,-.447,.731),2.114,.337,'ffc579')
        edge = f.child(turn=side+90.).child(d=-4.074)
        for x in (-.676,.214):
            panel(edge,x,-.013,1.329,.237,2.513,'Hollow')
            for j in range(4):
                panel(edge,x,-.021,.426+.617*j,.196,.507,pane(rng))
        for j in range(8):
            edge.box(.0,-.016,.086+.331*j,2.397,.047,.013,'Old stone')
        for j in range(3):
            lamp(f.child(turn=side).child(3.67-3.706*j,-2.073),.917,True)
    for j in range(17):
        visitor(f.child(rng.uniform(-3.491,3.511),rng.uniform(-3.91,-2.047),
                        turn=rng.uniform(-137.,172.)),rng,.217)


def florista(f,shade,rng):
    f.box(.0,.0,.147,1.461,.624,.259,'Cedar')
    f.box(.0,.0,.291,1.571,.714,.054,'Limestone')
    for x in (-.691,.691):
        for d in (-.219,.219):
            f.box(x,d,.531,.036,.031,.531,'White paint')
    for i in range(11):
        x = .144*(i-5)
        tone = shade if i%2==0 else 'White paint'
        f.face([(x-.072,-.551,.583),(x+.072,-.551,.583),
                (x+.072,.311,.846),(x-.072,.311,.846)],tone)
        panel(f,x,-.558,.543,.144,.081,tone)
    for i in range(7):
        x = .187*(i-3)
        flower = rng.choice(('Bougainvillea','Berries','Sail','Lilac','Canary','Orange'))
        f.tube((x,-.377,.011),(x,-.377,.167),.073,'Wicker',.096,n=7)
        for j in range(3):
            a = 2.094*j
            p = x+cos(a)*.066,-.379+sin(a)*.077,.246+rng.uniform(-.013,.031)
            f.tube((x,-.377,.123),p,.047,'Moss',.039,n=4)
            f.lump(*p,.074,.069,.063,flower,rng,n=5,bands=2)
    f.light('Flores',(.015,.011,.493),.877,.146,'ffc482')
    visitor(f.child(-.834,-.537),rng,.231)


def las_flores():
    f = city.child(-9.71,-20.591,.026,name='Puestos de flores')
    rng = Random(1957)
    for i,cloth in enumerate(('Berries','Butter','Emerald','Rose')):
        florista(f.child((i-1.5)*2.191,d=rng.uniform(-.111,.086)),cloth,rng)
    for j in range(3):
        parasol(f.child(-3.331+1.541*j,-2.381),('Rose','Butter','Wine')[j],.676,rng,j==1)
    for x,d in ((-5.743,-1.379),(-3.417,2.777),(4.783,1.261),(5.676,-1.397),
                (-8.111,-2.217),(-6.376,-3.173),(-1.959,2.849),(3.073,2.691)):
        naranjo(f.child(x,d),rng.uniform(1.596,2.739),rng,True,True,abs(d)<2.111)
    for x in (-4.891,.719,4.447):
        lamp(f.child(x,-1.873),.911,True)
    for j in range(13):
        visitor(f.child(rng.uniform(-4.331,4.231),rng.uniform(-1.493,-.714),
                        turn=rng.uniform(-137.,172.)),rng,.217)


def caserio():
    rng = Random(1878)
    town = District('Calles y azoteas',1291,.0)
    rows = [(-17.781,-46.029,-15.987),(-17.697,7.173,36.971),
            (-22.671,-46.361,-20.691),(-23.094,6.617,37.261),
            (-27.493,-47.191,-26.314),(-27.361,5.261,35.131)]
    for i in range(7):
        rows.append((-47.618-4.669*i,-52.814,16.71))
    for i,(d,x,stop) in enumerate(rows):
        while x<stop:
            w,b = min(stop-x,rng.uniform(2.84,4.731)),rng.uniform(2.421,3.317)
            if w<2.037:
                break
            u,v = x+.5*w,d+rng.uniform(-.263,.26)
            x += w+rng.uniform(.291,.547)
            bx,bd = world(u,v)
            if abs(bx)>36. or (abs(bx)>27. and bd<-52.) or bd<-84.:
                continue
            tone = rng.choice(('cream','rose','white','sandstone','ochre','sage','white'))
            roof = rng.choice(('redtile','tile','tile','zinc'))
            h = rng.uniform(1.697,3.216)
            theta = radians(turn)+rng.uniform(-.033,.046)
            style = 'hip' if rng.random()<.66 else 'flat'
            rise = rng.uniform(.476,.67)
            town.house(bx,bd,high,w,b,h,3,tone,roof,theta,style=style,
                       rise=rise,chimneys=rng.randint(0,1),bays=max(3,round(w*1.56)))
            if bd>-62.:
                f = Frame('Azoteas de la Glorieta',bx,bd,high,theta*180./pi)
                detail_row(f,w,b,h,rise,style=='flat',round(317.*bx+bd),bd>-49. and abs(bx)<17.)
                if style=='hip':
                    for s in (-1,1):
                        for t in (-1,1):
                            f.tube((w*.499*s,b*.499*t,h),((w*.5-b*.364)*s,.0,h+rise),
                                   .043,'Clay',n=5)
    f = city.child(name='Plátanos de sombra')
    for row,d in enumerate((-15.676,-20.307,-25.261,-45.391,-49.931,-54.617,-59.314,
                            -63.926,-68.577,-73.291)):
        for i in range(20):
            x = -46.731+i*3.914+rng.uniform(-.643,.614)
            if row<3 and -22.<x<7.509:
                continue
            bx,bd = world(x,d)
            if abs(bx)>29. or bd<-79. or rng.random()<.38:
                continue
            naranjo(f.child(x,d),rng.uniform(2.237,3.571),rng,False,False,False)


def palm(f,h,rng,near=True):
    """Arching fan of pinnate fronds, opening progressively around the crown."""
    tilt = rng.uniform(-.127,.112)
    r = h*.034
    f.tube((.0,.0,-.029),(tilt,.034,h),r,'Bark',r*.647,n=7)
    if near:
        for j in range(9):
            z = h*(j+1)*.103
            f.tube((tilt*z/h,.034*z/h,z),(tilt*z/h,.034*z/h,z+.041),
                   r*(1.107-.036*j),'Bark',r*(.916-.037*j),n=6)
    crown = f.child(tilt,.034,h,name='Crown clusters • palms')
    crown.lump(.0,.0,.0,.106,.103,.156,'Bark',rng)
    for i in range(17 if near else 12):
        a = i*2.39996
        length = h*rng.uniform(.351,.509)
        side = 1 if i%2 else -1
        y = i/(16. if near else 11.)
        mat = 'Mulberry leaf %d'%(int(y*2.9)+rng.randint(1,4))
        reach = length*(1.-.408*y)
        def point(t):
            radius = reach*t
            theta = a+t*.163*side
            z = length*((.846+y*.481)*t-(1.443-y*.881)*t*t)
            return radius*cos(theta),radius*sin(theta),z
        prev = point(.0)
        if near:
            strip = [(prev,prev)]
            for j in range(1,10):
                p = point(j/9.)
                x,d,z = p
                u = .079*length*sin(pi*j/9.)
                strip.append(((x-u*sin(a),d+u*cos(a),z-.031),(x+u*sin(a),d-u*cos(a),z-.031)))
                v,w = strip[-2],strip[-1]
                if j==1:
                    crown.face([v[0],w[1],w[0]],mat)
                elif j==9:
                    crown.face([v[0],v[1],w[0]],mat)
                else:
                    crown.face([v[0],v[1],w[1],w[0]],mat)
                if j%3==0:
                    crown.tube(prev,p,.014,mat,.009,4)
                    prev = p
                for s in (-1,1):
                    b = length*(.279-.017*j)*rng.uniform(.874,1.161)
                    leaf(crown,p,b,.056,a+s*(1.336-j*.066),-.047-.053*cos(j*.233),mat)
        else:
            strips = []
            for j in range(5):
                x,d,z = point(.25*j)
                w = length*(.016+.163*sin(.25*pi*j))
                strips.append([(x+s*w*sin(a),d-s*w*cos(a),z-abs(s)*.054)
                               for s in (-1,0,1)])
                if j:
                    for k in (0,1):
                        crown.face([strips[-2][k],strips[-1][k],
                                    strips[-1][k+1],strips[-2][k+1]],mat)

def parterre(f,w,b,rng,bloom,detail):
    """Raised beds lined by low box hedges, with banks of bright geraniums."""
    f.box(.0,.0,.049,w,b,.116,'Carved stone')
    f.box(.0,.0,.134,w-.147,b-.147,.069,'Moss')
    for s in (-1,1):
        f.box(.0,.413*s*b,.172,w-.143,.178,.166,'Citrus leaf 2')
        f.box(.456*s*w,.0,.166,.149,b-.187,.139,'Citrus leaf 3')
    n = max(5,int(3.27*w))
    for i in range(n):
        x = w*.834*((i+.5)/n-.5)
        d = rng.uniform(-.161,.166)*b
        size = rng.uniform(.184,.293)
        f.lump(x,d,.203,size,size*1.371,size*.631,'Citrus leaf 4',rng,n=6,bands=2)
        f.lump(x,d,.291,size*.857,size,size*.46,bloom,rng,n=6,bands=2)
        if detail:
            for j in range(5):
                a = 2.399*j
                tone = bloom if j%3 else 'Sail' if bloom=='Canary' else 'Carnation'
                f.lump(x+cos(a)*size*.747,d+sin(a)*size,.347,.061,.069,.046,tone,n=5,bands=2)


def alberca(f,n,rng,at):
    """A shallow, glazed fountain with clipped corners and small arcing jets."""
    a,b = .93*n+.374,1.227
    rim = [(-a+.394,-b),(a-.394,-b),(a,-b+.394),(a,b-.394),
           (a-.394,b),(-a+.394,b),(-a,b-.394),(-a,-b+.394)]
    for z,r,mat in ((.061,.177,'Porphyry'),(.106,.057,'Pale courses'),
                    (.119,.0,'Fountain tile')):
        f.face([(x*(1.+r/a),d*(1.+r/b),z) for x,d in rim],mat)
    f.line([(x,d,.127) for x,d in rim+rim[:1]],.069,'Limestone',n=6)
    f.line([(x*1.016,d*1.084,.081) for x,d in rim+rim[:1]],.066,'Sandstone',n=6)
    for i in range(n):
        x = 1.859*(i-(n-1)*.5)
        g = f.child(x)
        top = .573+.413*(i==n//2)+.163*cos(x)
        g.tube((.0,.0,.104),(.0,.0,.164),.154,'Cast brass',.091,n=9)
        g.tube((.0,.0,.16),(.0,.0,top),.039,'Foam',.011,n=6)
        for j in range(5):
            a = j*2.*pi/5.
            size = .391+.124*sin(x+a)
            pts = [radial(t*size,a,.124+(top-.147)*3.473*t*(1.-t)) for t in
                   (.0,.211,.41,.593,.787,1.)]
            g.line(pts,.013,'Foam',n=4)
            for k in range(3):
                p = radial(rng.uniform(.243,.479),a,rng.uniform(.166,.449))
                g.lump(*p,.016,.016,.037,'Foam',n=4,bands=2)
        if i%2==0 and abs(at)<13. or i==n//2:
            g.light('Surtidor',(.127,-.03,.304),.823,.147,'86d8ff')
    for j in range(26*n):
        x,d = rng.uniform(-a+.33,a-.33),rng.uniform(-.947,.947)
        paver(f,x,d,.123,rng.uniform(.061,.296),.024,'Riffle')


def glorieta():
    surface('Fountain tile','399b9c',.276,.193,('0d5462',(9.,11.,9.),.013))
    surface('Riffle','8cc8c3',.276,.239)
    surface('Foam','d4f0f2',.347,.137,glow=.247)
    surface('Box lawn','8ba441',.761,texture=('49672d',(6.,8.,13.),.053))
    surface('Adoquín','cbac8e',.633,texture=('a68770',(14.,8.,4.),.031))
    tile = city.child(-14.39,-36.911,name='Ground cover • Glorieta')
    rng = Random(1758)
    paver(tile,.0,.0,.013,75.21,14.624,'Adoquín')
    for x in range(-37,38):
        paver(tile,x,.0,.017,.031,14.579,'Pale courses')
    for j in range(8):
        paver(tile,.0,(j-3.5)*1.963,.019,75.173,.077,'Carved stone')
    for s in (-1,1):
        paver(tile,.0,s*7.17,.023,74.919,.316,'Limestone')
        paver(tile,.0,s*7.619,.031,74.919,.479,'Porphyry')
        for x in (-27.,-17.966,-8.913,.0,8.913,17.966,27.):
            paver(tile,x,s*4.441,.027,7.267,3.461,'Box lawn')

    f = city.child(-14.39,-36.911,.027,name='Jardines de la Glorieta')
    for x,n in ((-24.,5),(-11.76,5),(.0,5),(11.76,5),(24.,5)):
        alberca(f.child(x),n,rng,x)
    for s in (-1,1):
        for i,x in enumerate((-27.,-17.966,-8.913,.0,8.913,17.966,27.)):
            g = f.child(x,s*4.441)
            for side in (-1,1):
                u = side*1.847
                bright = ('Berries','Butter','Bougainvillea','Canary','Bougainvillea light')
                hue = bright[(i+s+side)%5]
                parterre(g.child(u,-.79*s),3.127,1.351,rng,hue,abs(x)<12.)
                if i in (2,3,4) and (s==1 or side==1):
                    palm(g.child(u,.607*s),rng.uniform(2.573,3.773),rng,abs(x)<9.)
                else:
                    naranjo(g.child(u,.716*s),rng.uniform(1.341,2.117),rng,
                            i in (1,5),False,False)
            for u in (-.847,.847):
                bench(g.child(u,-2.146*s,turn=0. if s==1 else 180.))
            lamp(g.child(.0,-2.113*s),.997,True,abs(x)<20.)
            if abs(x)<13.:
                visitor(g.child(-.794,-2.146*s,.071,turn=0. if s==1 else 180.),rng,.197,True)
        for j in range(17):
            x = -32.+j*4.023
            d = s*6.899+.187
            h = rng.uniform(1.47,2.83)
            if j==8 and s==1:
                # A gap in the trees opens to the flower market.
                continue
            if j%4==1:
                palm(f.child(x,d),h+.671,rng,False)
            elif j%4!=0:
                naranjo(f.child(x,d),h,rng,False,False,abs(x)<8.)
    for j in range(47):
        x = rng.uniform(-22.,23.)
        d = rng.choice((-1.,1.))*rng.uniform(1.639,2.027)
        visitor(f.child(x,d,.0,rng.uniform(-186.,190.)),rng,.214)
    # Terraces beside the market, shaded by vines.
    for x in (-8.711,-5.311,5.317):
        g = f.child(x,9.951 if x<-8. else 10.531)
        pergola(g,2.817,1.841,'Carved stone')
        for u in (-.933,.0,.933):
            g.tube((u,.0,.0),(u,.0,.161),.021,'Cast iron',n=5)
            g.tube((u,.0,.161),(u,.0,.189),.169,'Sail',n=8)
            for d in (-.261,.261):
                g.box(u,d,.061,.131,.104,.131,'Walnut')
                if rng.random()<.73:
                    visitor(g.child(u,d,.086,turn=180. if d<.0 else .0),rng,.211,True)
        g.light('Terraza',(.017,-.036,.456),1.514,.304,'ffd672')
    for i in range(11):
        x = -21.17+4.246*i
        lamp(f.child(x,8.394),1.167,True,abs(x)<13.)
        bench(f.child(x-.61,8.394))
    for j in range(19):
        x,d = rng.uniform(-17.,16.),rng.uniform(8.717,9.494)
        if -10.241<x<-7.197:
            d = 8.794
        visitor(f.child(x,d,turn=rng.uniform(-186.,190.)),rng,.211)


group('10  •  Belluga')
square()
campanario()
retablo_base()
retablo_crown()
nave()
episcopal()
paving()
square_life()
ofrenda()
cafe_fronts()
group('30  •  Casco antiguo')
barrios()
old_town_gardens()
romea()
santo_domingo()
oval_dome()
group('50  •  La Glorieta')
moneo()
las_flores()
caserio()
glorieta()
finish()


group('60  •  Hacia el este')
# Downstream from the cathedral: the bullring, the riverside gardens and the bridges, Vistabella, the
# lemon groves of the huerta. Monteagudo closes the view in the north-east, the Cresta del Gallo in the
# south-east, both drawn in from outside the frame. La Fuensanta, the mills and the Carrascoy range stay
# out: they lie beside or behind the viewer.
bd.air(evening='b7a3b4',day='a6c3de')
vega = bd.City('Murcia',1266,start=.6,near=12.,far=104.,top=.412,level=high-.03,turn=radians(turn),
               shrink=.4,cell=(11.6,9.2),storey=.79,pitch=.56,street=.5,warp=.2,haze=(.015,.26),sky=.07,paint=70.)
azulejo = '2f6f9c'
segura = [(33.,12.2),(26.,15.5),(19.5,20.),(15.6,27.),(13.,35.),(10.8,45.),(8.8,56.),(6.6,65.),
          (2.5,73.),(-4.,79.5),(-14.,84.),(-28.,87.),(-54.,89.5)]


def cauce(d):
    """The middle of the Segura at depth d."""
    for (a,b),(p,q) in zip(segura,segura[1:]):
        if d<=q:
            return a+(p-a)*max(0.,(d-b)/(q-b))
    return -60.


def stand(name,parts,x,d,turn=0.,**look):
    vega.put(parts,x,d,turn,name=name,**look)


def at(u,top):
    return vega.spot(u,top)


def tone(name,shade=.6):
    return bd._matter(name,vega.haze,vega.sky,shade=shade)


def palmera(x,d,h,rng,z=None):
    """A slim trunk under two ragged stars of fronds."""
    b = vega.batch(d,'palmeras')
    z = vega.ground(x,d) if z is None else z
    b.vertical(x,d,z-.1,z+h,.034*h,tone('7a6047'),.022*h,n=5)
    n,a = 9,rng.uniform(0.,1.)
    for reach,tip,dip,leaves in ((.37,.79,.97,tone('54713a')),(.27,1.12,1.01,tone('7b9447'))):
        star = [(x,d,z+1.05*h)]
        for i in range(2*n):
            r = reach*h*(1. if i%2==0 else .38)*rng.uniform(.88,1.12)
            t = a+i*pi/n
            star.append((x+r*cos(t),d+r*sin(t),z+h*(tip if i%2==0 else dip)))
        b.add(star,[(0,1+i,1+(i+1)%(2*n)) for i in range(2*n)],leaves)
        a += .5*pi/n


def plaza_de_toros(w,h):
    """La Condomina: brick arcades around the sand, with a tiled gallery on top."""
    b,n = bd.city_parts(),32
    def ring(r,z):
        return [(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)]
    r = w/2
    bd.rings(b,[ring(r,0.),ring(r,.88*h)],'c08560',False)
    for z in (.44,.88):
        bd.rings(b,[ring(1.02*r,(z-.03)*h),ring(1.02*r,(z+.03)*h)],'ecd3ab',False)
    for i in range(n):
        for z,mat in ((.05,'cool'),(.5,'honey' if i%3 else 'cool')):
            bd._pane(b,0,0,(i+.5)*2*pi/n,r*cos(pi/n)*1.004,0,z*h,.115*r,.32*h,mat)
    bd.rings(b,[ring(1.05*r,.92*h),ring(.92*r,1.1*h),ring(.78*r,.97*h)],'b98d5f',False)
    bd.rings(b,[ring(.78*r,.86*h),ring(.5*r,.16*h)],'c27a62',False)
    bd.rings(b,[ring(.5*r,.3*h),ring(.495*r,.3*h),ring(.495*r,.06*h)],'a23b2a',False)
    b.face(ring(.5*r,.14*h),'d6a35e')
    return b


def join(p,q,x=0.,y=0.,z=0.):
    """Add one batch of parts to another."""
    k,names = len(p.vs),list(q.slots)
    p.vs.extend((x+u,y+v,z+h) for u,v,h in q.vs)
    p.fs.extend(tuple(k+i for i in face) for face in q.fs)
    p.ids.extend(p.slots.setdefault(names[i],len(p.slots)) for i in q.ids)
    return p


def parroquia(h,towers,wall,brick,glaze,roof):
    """A parish church with a dome in glazed tile. The towers stand at its front."""
    b = bd.domed(h,.6*h,wall=wall,cap=glaze,wings=1.2,portico=False,drum=.15)
    # Only the dome is glazed. The roofs around it have ordinary tiles.
    blue,tiles = b.slots[glaze],b.slots.setdefault('tile',len(b.slots))
    b.ids = [tiles if i==blue and max(b.vs[v][2] for v in face)<.46*h else i for i,face in zip(b.ids,b.fs)]
    for s in (-1,1)[2-towers:]:
        join(b,bd.tower(1.02*h,.17*h,wall=brick,trim='stone',head='pyramid',cap=roof,share=.86,clock=False),
             .4*h*s,-.26*h)
    return b


def monteagudo(r,h):
    """A bare crag with the Moorish castle around its top and the great white Christ above."""
    b,rng,n = bd.city_parts(),Random(1078),20
    cut = [rng.uniform(.78,1.22) for i in range(n)]
    rows = []
    for j,(q,t) in enumerate(((1.15,0.),(.9,.12),(.72,.22),(.62,.5),(.5,.6),(.42,.86),(.33,1.))):
        rows.append([(q*r*c*(1.+.09*sin(5.*i+3.7*j))*cos(2*pi*i/n),.8*q*r*c*sin(2*pi*i/n),
                      h*t*(1.+(.11*sin(2.3*i+j) if 0<j<6 else 0.))) for i,c in enumerate(cut)])
    bd.rings(b,rows[:3],'76794b',False)
    bd.rings(b,rows[2:],'8d7767',True)
    wall,k = 'dcae7c',.33*r
    ward = [(k*c*cos(2*pi*i/7.),.75*k*c*sin(2*pi*i/7.)) for i,c in enumerate((1.1,.9,1.05,.95,1.1,.9,1.))]
    for (x,y),(u,v) in zip(ward,ward[1:]+ward[:1]):
        b.add([(x,y,.8*h),(u,v,.8*h),(u,v,1.07*h),(x,y,1.07*h)],[(0,1,2,3)],wall)
        b.block(x,y,.97*h,.09*r,.09*r,.32*h,wall)
    b.block(0.,0.,1.05*h,.18*r,.15*r,.2*h,wall)
    # The statue stands 14 metres tall, arms opened over the valley.
    z,k,white = 1.14*h,.46*h,'fdf9f1'
    b.block(0.,0.,z+.03*k,.24*k,.24*k,.1*k,white)
    bd.lathe(b,0.,0.,[(z+.06*k,.14*k),(z+.4*k,.11*k),(z+.68*k,.13*k),(z+.77*k,.05*k)],white,8)
    bd.lathe(b,0.,0.,[(z+.76*k,.03*k),(z+.84*k,.08*k),(z+.93*k,.065*k),(z+.98*k,.01*k)],white,8)
    for s in (-1,1):
        b.tube((.08*k*s,0.,z+.68*k),(.35*k*s,-.05*k,z+.79*k),.05*k,white,.035*k,n=5)
    return b


def agua(way,half,drop):
    """The Segura is green and slow. It takes less light from the sky than the kit's rivers."""
    def bank(p,o):
        x,d = p[0]-p[3]*o,p[1]+p[2]*o
        return x,d,vega.base(min(vega.far,max(vega.near,d)))-drop*vega.size(d)
    for p,q in zip(way,way[1:]):
        if vega.near<=p[1]<=vega.far and vega.near<=q[1]<=vega.far:
            vega.batch(p[1],'river').face([bank(p,-half),bank(q,-half),bank(q,half),bank(p,half)],water)


water = surface('Segura','6f8562',.33,0.,('566b52',(.7,.7,.2),.02))
sheen = water.node_tree.nodes['Principled BSDF'].inputs
for frame,phase in moments:
    key(sheen['Emission Color'],'default_value',bd._low_sky(phase),frame)
    key(sheen['Emission Strength'],'default_value',dict(dawn=.11,day=.05,evening=.11,dusk=.1,night=.07)[phase],frame)
bd._fade(water,vega.haze,vega.sky)
vega._water = agua
# The river first, with its bridges. Everything else keeps clear of it.
vega.reserve(19.5,14.6,4.6,5.8,radians(turn))   # San Juan de Dios
vega.river(segura,6.2,drop=.5,trees=False)
vega.avenue([(cauce(d)-6.2,d) for d in (15.,20.,28.,36.,45.,56.,65.)],1.5,trees=False)
vega.avenue([(-34.,43.),(-12.,41.),(2.,38.),(12.3,37.6),(26.,39.),(46.,44.)],1.5,trees=False)
vega.avenue([(-46.,63.),(-20.,60.),(-2.,58.5),(8.3,59.),(24.,62.),(44.,69.)],1.3,trees=False)


def puente(name,parts,d,**look):
    """A bridge squarely across the Segura."""
    a,b = cauce(d-2.),cauce(d+2.)
    vega.put(parts,cauce(d),d,atan2(a-b,4.),name=name,sink=.5*vega.size(d),clear=0.,**look)


puente('Puente Nuevo',bd.bridge(9.4,2.,'arch',width=1.1,tone='71807d',stone='b8a68c',deck=.4),22.5,haze=.02)
puente('Pasarela de Vistabella',bd.bridge(9.8,2.9,'arch',width=.8,tone='f6f3ec',stone='e6dfd2',deck=.27),48.,haze=.05,flood=.3)
puente('Puente de la ronda',bd.bridge(8.6,1.3,'beam',width=1.,tone='d9d2c6',stone='c9bda9',deck=.6,spans=3),71.)

stand('Plaza de toros de la Condomina',plaza_de_toros(7.4,1.9),*at(-7.7,.4545),.2,haze=.05,flood=.25)
stand('Estadio de la Condomina',bd.stadium(9.4,7.,1.7,tone='d8cdbb',roof='ece5d8',masts=4),*at(-13.9,.447),.5,haze=.08)
stand('Santa Eulalia',parroquia(4.6,1,'d9a37c','c98a68','6d8f84','b98a5e'),*at(-11.4,.472),.5,haze=.03,flood=.3)
stand('San Juan Bautista',parroquia(4.4,2,'ecd2a6','dfb287',azulejo,azulejo),*at(4.3,.4745),radians(turn),haze=.03,flood=.3)
stand('Nuestra Señora de Vistabella',bd.church(4.,1,wall='ecd2a6',trim='stone',roof='redtile',cap='b9764f',head='pyramid',slim=1.2),
      *at(-1.4,.4375),.7,haze=.08,flood=.3)
b = bd.skyscraper(2.3,5.4,1.7,style='ribbon',tone='ecd9bd',lit=.24,podium=False)
join(b,bd.skyscraper(2.,2.1,style='round',tone='dfc4a0',lit=.24,podium=False),3.4,.4)
stand('Hospital Reina Sofía',b,*at(1.9,.4415),.25,haze=.07)

# In the north the river passes between the city and the rock.
stand('Monteagudo',monteagudo(4.1,2.7),-15.2,96.5,haze=.1,flood=.35,sink=.15)


def manzana(quad,m,look):
    """A block of flats, now and then with a tall palm in its courtyard."""
    bd.City._quarter(vega,quad,m,look)
    x,d = (sum(q[i] for q in quad)/4 for i in (0,1))
    if rng.random()<.4 and vega.free(x,d,.5,.5):
        palmera(x,d,m.storey*rng.uniform(3.4,4.5),rng)


def barrio(x,d):
    shore,u = cauce(d)-x,x*vega.lens.scale(d)
    if 0.<shore<9.5 and d<40.:
        return 'park'
    if d>68. and -10.5<u<-3.5:
        return 'field'
    if d>58. or (d>52. and abs(x)>26.):
        return rng.choice(('field','field','field','villas','field'))
    if d>49.:
        return 'villas'
    if shore<0.:
        return rng.choice(('estate','quarter','quarter'))
    return rng.choice(('quarter','old','quarter'))


def jardines(quad,m,look):
    """Riverside lawns with palms and a few low trees."""
    vega._planting(quad,m,.9,rng.randint(2,4),.6)
    for k in range(rng.randint(3,5)):
        a,c = rng.random(),rng.random()
        x,d = (quad[0][i]*(1-a)*(1-c)+quad[1][i]*a*(1-c)+quad[2][i]*a*c+quad[3][i]*(1-a)*c for i in (0,1))
        if vega.free(x,d,.7,.7):
            palmera(x,d,m.storey*rng.uniform(2.3,3.3),rng)


def huerto(quad,m,look):
    """Lemon trees in straight rows, a palm or two beside the ditch."""
    grove = rng.random()<.72
    for i in range(4 if grove else 0):
        for j in range(7):
            a,c = (i+.5)/4,(j+.5)/7
            x,d = (quad[0][k]*(1-a)*(1-c)+quad[1][k]*a*(1-c)+quad[2][k]*a*c+quad[3][k]*(1-a)*c for k in (0,1))
            if rng.random()<.9 and vega.free(x,d,.3,.3):
                vega.tree(x,d,.52*m.storey)
    if rng.random()<.5:
        x,d = quad[rng.randrange(4)]
        if vega.free(x,d,.5,.5):
            palmera(x,d,m.storey*rng.uniform(2.6,3.6),rng)


def farola(x,d,height=1.):
    """The lamps in the open gardens and on the quays stand on posts."""
    bd.City.spark(vega,x,d,height)
    if d<50. and abs(cauce(d)-x)<10. and vega.sparks and vega.sparks[-1][:2]==(x,d):
        z = vega.sparks[-1][2]
        vega.batch(d,'lamps').vertical(x,d,vega.ground(x,d)-.1,z,.028,tone('4a4643'),.02,n=3)


rng = Random(1394)
vega.spark = farola
vega._park,vega._field,vega._quarter = jardines,huerto,manzana
for d in range(14,72,2):
    k = vega.size(d)
    for side in (-1,1) if d%6==0 or d>44 else (1,):
        x = cauce(d)+side*(3.1+.6*k)
        if vega.plots.fits(x,d,.4,.4):
            palmera(x,d+rng.uniform(-.3,.3),k*rng.uniform(1.9,2.7),rng)
vega.fill(kinds=barrio,where=lambda x,d: d>edge(x)+.2,
          walls=('ebcfa6','dfae82','d98f6c','efdfc4','cc8058','e8bf8e','d6a986'),
          roofs=('b8643f','c97a50','a9583a','d08a5e','b9775a'),floors=(2,3,3),rise=.17,
          roof=('flat','flat','hip'),old=('flat','hip','flat'),lamps=5,lit=.33,pines=.05,cypress=.03,
          crops=('7d8f4a','94a058','6d8444','b7a566'),lawn='7f9450',leafy=.6,slabs=(4,5,6),apron=.5)
vega.stats()


def plane(name,tops,d,foot,make=bd.mountains,**look):
    """A range from the (u, top) points of its skyline."""
    return make(name,[(u,(foot-t)*vega.lens.rise) for u,t in tops],d=d,foot=foot,**look)


plane('Cresta del Gallo',[(-31,.411),(-4,.411),(-1,.4075),(1.5,.4045),(3.2,.4015),(4.4,.397),(5.4,.3935),
      (6.2,.3925),(6.7,.3895),(7.1,.3912),(7.6,.3868),(8.1,.3895),(8.5,.3862),(9,.3893),(9.6,.3878),
      (10.3,.389),(11.4,.3905),(12.6,.3875),(13.8,.3905),(15.5,.3885),(18,.3925),(20.5,.3905),(24,.3945),
      (31,.393)],128.,.4125,haze=.15,rugged=.95,treeline=.42,rock=('ad6a50','7c4a3e'),
      cover=('5b6a42','83804c'),seed=4,lights=40)
plane('Sierra de Orihuela',[(-31,.4),(-24,.3975),(-20,.3945),(-17.5,.3965),(-15,.3925),(-13.2,.395),
      (-11.6,.3915),(-10.4,.3945),(-8.4,.3935),(-6.8,.3975),(-5,.4015),(-3,.405),(0,.409),(4,.4115),
      (31,.412)],150.,.4122,haze=.24,rugged=.85,treeline=.3,rock=('9c8f8c','756d76'),cover=('8a8a62','74805a'),seed=9)
plane('Sierra de Miravete',[(-31,.412),(-7,.412),(-4,.4095),(-2,.4065),(-.6,.4045),(.8,.4025),(2,.4),
      (3,.3975),(4.2,.3995),(6,.3985),(9,.3965),(14,.396),(20,.398),(31,.399)],158.,.4122,haze=.3,
      rugged=.5,treeline=.5,rock=('b08a72','8a7468'),cover=('7c8354','8d8a5c'),seed=6)
plane('Sierra de Callosa',[(-31,.409),(-8,.409),(-4.6,.405),(-3.2,.4025),(-2.2,.3985),(-1.5,.3965),(-.9,.4),
      (.4,.4035),(2.5,.4065),(5,.409),(31,.41)],176.,.4118,haze=.38,rugged=.7,treeline=.3,
      rock=('a09aa0','7f7b88'),cover=('86885f','76805c'),seed=13)
plane('Sierra de Escalona',[(-31,.4065),(-10,.407),(-4,.4062),(0,.4052),(3,.4045),(6,.4055),(10,.406),
      (31,.4065)],196.,.4115,make=bd.hills,haze=.48,seed=2)
