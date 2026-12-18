"""Murcia. The limestone towers and carved altarpiece of Plaza Belluga."""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, distance, target = 13.476, 211.437, 4.171
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
origin, turn = (.874,.319), 21.986
cs, sn = cos(radians(turn)), sin(radians(turn))
high = .131
city = Frame('Plaza del Cardenal Belluga',*origin,high,turn)
church = city.child(z=.343,name='Catedral de Santa María')
tower = church.child(-4.197,6.061,name='Torre de la Catedral')


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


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
              lambda i,j:xyz((i-16)*4.1875,26.137-(36-j)*3.977,high),'Pavement')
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
                paver(p,.0,1.553*s,.019,h,.067,'Sandstone')
            paver(p,1.547,1.547,.021,.471,.471,'Moulding')
            paver(p.child(1.547,1.547,turn=45.),.0,.0,.031,.261,.261,'Porphyry')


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


def elevation(py,d):
    """Convert a desired skyline elevation into the level of the distant land."""
    return target+(py*(distance+d*cos(angle))-focus*d*sin(angle))/(
        focus*cos(angle)+py*sin(angle))


def grade(x,d):
    start = 26.137
    t = min(1.,max(.0,(d-start)/36.))
    k = focus/(distance+start*cos(angle)-(high-target)*sin(angle))
    low = ((high-target)*cos(angle)+start*sin(angle))*k
    u = x*focus/(distance+d*cos(angle))
    p = 1.333+.371*sin(.431*u+.039*d)-.484*exp(-((u+2.133)*.196)**2)
    py = (1.-t)*low+t*p
    return elevation(py,d)+t*(.141*sin(.69*x+.917*d)+.123*cos(.71*x-.47*d))


def carrascoy():
    """Ochre ridges folding down to orchard country."""
    for i,name,base,tone,d,level in (
            (0,'Huerta','97a05c','4a7134',83.,3.039),
            (1,'Cresta del Gallo','a89275','665e53',114.,3.576),
            (2,'Sierra de Carrascoy','978292','79657b',157.,4.131)):
        surface(name,base,.851,texture=(tone,(1.341,1.276,1.46),.094))
        haze([name],27.,d+13.,.271+.114*i)
        def fold(a,b):
            u = (a/572.-.5)*74.
            t = 1.-b/21.
            depth = d-23.67*t+1.396*sin(u*.714+1.134*t)
            w = u+1.673*t+.451*cos(3.17*t+u*.456)
            broad = .479*sin(.276*w+i*1.674)+.296*cos(.659*w-i*1.547)
            dip = exp(-((u+2.38)*.253)**2)
            crag = noise.fractal((w*1.417,3.391*t,4.273*i),.874,2.17,4)
            grain = noise.noise((w*8.347,11.73*t,1.717*i))
            py = level-.793*dip+(broad+.181*crag+.049*grain)*(1.-.541*dip)
            py -= 1.379*t+3.156*t*t
            z = elevation(py,depth)
            x = u*(distance+depth*cos(angle)-(z-target)*sin(angle))/focus
            return xyz(x,depth,z)
        ridge = grid_mesh('Valley • %s'%name,572,21,fold,name)
        ridge.visible_shadow = ridge.visible_diffuse = ridge.visible_glossy = False


def la_huerta():
    rng = Random(825)
    def bank(i,j):
        x,d = (i-87)*.871,26.129+j*.941
        return xyz(x,d,grade(x,d))
    grid_mesh('Valley • Vega Media',174,84,bank,'Huerta')
    far = Frame('Valley • Barracas')
    for j in range(10):
        dist = 29.731+4.313*j
        block = District('Valley • Segura %d'%j,1472+j,.281+j*.044)
        x = -61.571+rng.uniform(-1.814,1.771)
        while x<60.:
            w,b = rng.uniform(1.263,3.417),rng.uniform(1.474,2.394)
            u,d = x+.5*w,dist+rng.uniform(-.459,.581)
            gap = rng.uniform(.327,.821+.197*j)
            x += w+gap
            z = grade(u,d)-.789
            h = rng.uniform(1.759,3.353)-.065*j
            style = rng.choice(('hip','flat','gable','flat','hip'))
            wall = rng.choice(('cream','rose','ochre','white','stone','white'))
            roof = rng.choice(('tile','redtile','tile','redtile','zinc'))
            block.house(u,d,z,w,b,h,3,wall,roof,rng.uniform(-.231,.177),
                        style=style,rise=rng.uniform(.29,.471),bays=max(3,round(w*1.66)),
                        chimneys=rng.randint(0,1),dormers=False)
            if rng.random()<.718:
                p = far.child(x-gap*.5,d,grade(x,d)-.273)
                kind = rng.choice(('Citrus','Mulberry'))
                for k in range(5):
                    a = k*2.399
                    r = rng.uniform(.319,.741)
                    p.lump(.517*cos(a),.517*sin(a),1.633-.193*k,r,.91*r,r*1.17,
                           kind+' leaf %d'%rng.randint(1,5),rng,n=5)
        if j in (1,5):
            for u in (-38.13,-21.341,17.741,39.51):
                q = u+rng.uniform(-4.821,5.217)
                block.lantern(q,dist,grade(q,dist),4.151,.841,'stone','tile',dome=j==5)


def distant_centre():
    """Connect the turned cathedral precinct to more distant, low-lying roofs."""
    rng = Random(1321)
    town = District('Barrio de San Juan',1642,.176)
    for j in range(11):
        x = -53.317
        while x<45.:
            w,b = rng.uniform(1.719,3.741),rng.uniform(1.671,2.517)
            u,d = x+.5*w,16.967+j*3.263+rng.uniform(-.227,.249)
            x += w+rng.uniform(.227,.391)
            a = rng.uniform(-.043,.037)
            bx,bd = world(u,d)
            if bd>25.847-(w*abs(sn)+b*cs)*.5 or abs(bx)>43.657:
                continue
            h = rng.uniform(1.736,2.96)
            if abs(bx)<4.831:
                h -= .293
            wall = rng.choice(('cream','white','stone','rose','sandstone','ochre','white'))
            roof = rng.choice(('tile','tile','redtile','zinc','redtile'))
            town.house(bx,bd,high,w,b,h,3,wall,roof,radians(turn)+a,
                       style=rng.choice(('hip','flat','hip','gable')),bays=max(3,round(1.7*w)),
                       rise=rng.uniform(.287,.51),chimneys=rng.randint(0,1))


def barrios():
    rng = Random(1559)
    town = District('Casco antiguo',1405,.091)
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
                town.house(bx,bd,high,w,b,h,3,wall,roof,angle,
                           style=style,bays=max(3,round(w*1.56)),
                           rise=rise,chimneys=count)
                if abs(bx)<35.:
                    block = Frame('Casas • Miradores',bx,bd,high,angle*180./pi)
                    detail_row(block,w,b,h,rise,style=='flat',round(400*bx+bd),bd<3.7)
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
        f.box(.0,-.486*b,h+.097,w,.077,.217,'Pale courses')
        f.box(.0,.486*b,h+.097,w,.077,.217,'Pale courses')
        for s in (-1,1):
            f.box(.486*w*s,.0,h+.097,.081,b,.234,'Limestone')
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
            if rng.random()<.447 or world(x,d)[1]>25.067:
                continue
            naranjo(f.child(x,d),rng.uniform(2.184,3.651),rng,False,False,False)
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
    f = city.child(19.311,11.834,name='San Juan de Dios')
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
                detail_row(f,w,b,h,rise,style=='flat',round(317.*bx+bd),bd>-49.)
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


def alberca(f,n,rng):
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
        g.light('Surtidor',(.127,-.03,.304),.494,.134,'86d8ff')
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
        alberca(f.child(x),n,rng)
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
cafe_fronts()
group('30  •  La Huerta')
carrascoy()
la_huerta()
distant_centre()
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
