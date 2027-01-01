"""Kraków. A carriage crosses the Rynek beneath the towers of St Mary's."""
from math import cos, hypot, pi, radians, sin, sqrt
from random import Random

from city_kit import city_bond, city_parts
from civic import frieze, lathe, rings
from country_homes import Frame, Parts, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 15.34, 185.6, 4.101
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd  # reads the camera above

# The Gothic church predates the grid of the square. The market hall
# follows the street grid, opening to the square at both its ends.
origin, turn = (-6.33, -3.381), -26.256
cs, sn = cos(radians(turn)), sin(radians(turn))
market = Frame('Hand-laid limestone paving', *origin, .061, turn)
church = Frame('Mariacki • nave', 2.436, 4.633, .061, 23.58)


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def grid(x, d):
    """The way back: metres along and across the old streets from the middle of the Rynek."""
    x,d = x-origin[0],d-origin[1]
    return cs*x+sn*d, cs*d-sn*x


def unseen(f):
    """Walls that face away from the viewer. They only keep the random numbers in step."""
    other = f.child()
    other.parts = Parts()
    other.light = lambda *_,**__: None
    return other


def masonry(name, warm, dark, mortar, frame, course):
    """Kiln-fired brick, with a fine ivory joint wrapping the corners."""
    mat = surface(name, warm, .768, texture=(dark, (5., 7., 11.), .021))
    tree = mat.node_tree
    new, link = tree.nodes.new, tree.links.new
    coords = new('ShaderNodeNewGeometry').outputs['Position']
    u = new('ShaderNodeVectorMath')
    u.operation = 'DOT_PRODUCT'
    u.inputs[1].default_value = frame.x+frame.d
    link(coords, u.inputs[0])
    split = new('ShaderNodeSeparateXYZ')
    link(coords, split.inputs[0])
    uv = new('ShaderNodeCombineXYZ')
    link(u.outputs['Value'], uv.inputs[0])
    link(split.outputs[2], uv.inputs[1])
    brick = new('ShaderNodeTexBrick')
    link(uv.outputs[0], brick.inputs[0])
    for attr,value in (('Color1',color(warm)), ('Color2',color(dark)), ('Mortar',color(mortar)),
                       ('Scale',1.), ('Brick Width',course*2.783), ('Row Height',course),
                       ('Mortar Size',course*.077), ('Mortar Smooth',.77)):
        brick.inputs[attr].default_value = value
    bs = tree.nodes['Principled BSDF']
    mix = new('ShaderNodeMixRGB')
    mix.inputs[0].default_value = .758
    link(bs.inputs['Base Color'].links[0].from_socket, mix.inputs[1])
    link(brick.outputs['Color'], mix.inputs[2])
    link(mix.outputs[0], bs.inputs['Base Color'])
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .411
    bump.inputs['Distance'].default_value = .151*course
    bump.invert = True
    link(brick.outputs['Fac'], bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    link(bump.outputs[0], bs.inputs['Normal'])


masonry('Basilica brick', 'da7544', '842f28', 'ddac88', church, .051)
masonry('Arch brick', 'c4502e', '722725', 'ae6a4c', church, .043)
masonry('Merchants brick', 'd98757', '923e2a', 'e6b991', market, .058)
masonry('Town hall brick', 'c86639', '853a2c', 'cf9462', market, .061)
for name, tone, shade in (
        ('Sandstone','f9d498','ce9b64'), ('Heraldry','ffda9b','e4ae81'),
        ('Carved limestone','fff4d8','d8bb97'), ('Gable stone','f9e5c5','ddba92'),
        ('Restored stone','cfb5a4','977e74'), ('Marble','f6ecdf','ccb19a'),
        ('Basalt','675d60','40353d'), ('Granite','91827c','645351'),
        ('Shadow','3a2022','160c16'), ('Umber','713730','4e221d'),
        ('Slates','49515f','232431'), ('Dark slate','353544','1d1925'),
        ('Ash blue','728599','3c475a'), ('Dove tile','857983','524857'),
        ('Red tile','c35732','792723'), ('Orange tile','d87537','a83d21'),
        ('Amber tile','d38a53','995237'), ('Brick tile','ae4b39','803527'),
        ('Apricot','f8ad7e','d97951'), ('Ochre','efbf62','db8c28'),
        ('Straw','ffd498','deaf65'), ('Rose','f3c0b3','cf857e'),
        ('Tarnished blue','aec9d0','7b9da7'), ('Linen','ffedca','d9c397'),
        ('Pistachio','ceedbd','96b984'), ('Mauve','dbc0bf','b9909c'),
        ('White lime','fff4e3','d3c9bd'), ('Seafoam','afd6c3','82a597'),
        ('Shutters','554849','2f2329'), ('Walnut','a66335','69381d'),
        ('Quarried stone','ccc0b9','a59193'), ('Porphyry','bd887d','8b5e61'),
        ('Vistula granite','b2a5a4','8d7e87'), ('Cool granite','aca4ae','7f727e'),
        ('Ivory flags','f3e5cf','c4b5a5'), ('Violet flags','b8a3a0','7f7178')):
    mat = surface(name, tone, .701, texture=(shade, (11.,13.,16.), .018))
    if name.endswith(' tile') or name in ('Slates','Ash blue'):
        city_bond(mat,course=.081)

surface('Coppersmith','79ad98',.419,.343,('336552',(7.,8.,9.),.018))
surface('Patina','4f8b7d',.449,.433,('153c35',(9.,11.,7.),.017))
surface('Copper rib','95bda6',.411,.458)
surface('Bronze','55482b',.428,.497,('252827',(5.,7.,13.),.013))
surface('Sculpture','43786d',.454,.586,('1c3938',(7.,8.,13.),.013))
surface('Gilt','ffca4c',.277,.598,glow=.416)
surface('Gold leaf','ffba22',.251,.473,glow=.583)
surface('Clock dial','fff4d4',.321,.261,glow=.743)
surface('Lapis','15395f',.284,.377)
surface('Enamel','231b24',.286,.234)
surface('Cast iron','362c2b',.352,.569,('20161a',(5.,7.,19.),.017))
surface('Pewter','abbaca',.312,.531)
surface('Lamp glass','ffda8b',.323,glow=6.35)
surface('Warm glass','ffa633',.341,glow=3.77)
surface('Oak','64391d',texture=('311e18',(9.,13.,3.),.021))
surface('Leaves','577324',texture=('164021',(12.,11.,14.),.021))
surface('Rose pink','ee6374',.697)
surface('Geranium','d93351',.612,glow=.139)
surface('Scarlet','d2191b',.547,glow=.128)
surface('Azure','2173cf',.382)
surface('Lemon','ffb513',.455)
surface('Wool','a1502b',.586)
surface('Pine cloth','246a4f',.653)
surface('Pearl','fffefa',.447)
surface('Ivory','fff0ca',.481)
surface('Velvet','922330',.533)
surface('Navy','212953',.623)
surface('Lilac','ab62ba',.691)
surface('Carnation','ed9f67',.539)
surface('Rosewood','5a201b',.296)
surface('Silk','fff8e1',.468,glow=.077)
surface('Mane','b8aea9',.747,texture=('6e5651',(7.,12.,4.),.018))
surface('Dapple','fffbed',.766,texture=('dbcab8',(7.,9.,12.),.014),glow=.134)
surface('Chestnut','a14824',.721,texture=('6f331e',(8.,9.,11.),.016))
for i,tone in enumerate(('233623','355023','456629','63793a','859c36','a8b74a','c4c348')):
    foliage('Linden leaf %d'%i,tone,('264521',(13.,11.,15.),.033))
haze(['Linden leaf %d'%i for i in range(7)], 9., 43., .299)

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

haze(panes+['Apricot','Ochre','Straw','Rose','Tarnished blue','Linen','Pistachio',
            'Mauve','White lime','Seafoam','Red tile','Amber tile','Orange tile','Brick tile',
            'Ash blue','Dove tile','Slates'],4.881,31.,.436)

vitrail = []
for i, (tone,lit) in enumerate((('235484','ffbb56'),('7986aa','ffcf7d'),
                               ('b3403d','ff8e30'),('358288','efcd77'))):
    name = 'Stained glass %d'%i
    shader = surface(name,tone,.226,.291).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color(lit)
    for frame,phase in moments:
        glow = {'dawn':.439,'day':.037,'evening':.785,'dusk':1.331,'night':1.908}[phase]
        key(shader.inputs['Emission Strength'],'default_value',glow*(.417+.197*i),frame)
    vitrail.append(name)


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
    for d, q, mat in ((.031,1.161,'Carved limestone'), (.051,1.093,'Enamel'),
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


def arch(f, w, h, rise, frame, mat, glass=None, *, n=8, pointed=True, deep=False):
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



def spire(f, h, r, metal='Dark slate', cross=True, gilded=True):
    profile(f,[(0.,1.14*r),(.081*h,r),(.146*h,.714*r),(.887*h,.083*r),
               (.911*h,.041*r)],metal,8,pi/8)
    cap = 'Gold leaf' if gilded else 'Bronze'
    f.lump(0.,0.,h*.873,.174*r,.174*r,.221*r,cap,n=7)
    f.tube((0.,0.,h*.862),(0.,0.,h),r*.036,cap,.011*r,n=5)
    if cross:
        f.box(0.,0.,h*.938,.549*r,.061*r,.071*r,cap)


def star(f, radius, mat='Gilt', n=8):
    points = []
    for j in range(2*n):
        a = j*pi/n
        r = radius*(.437 if j%2 else 1.)
        points.append((r*sin(a),r*cos(a)))
    f.prism(points[::-1],-.038,.046,mat)


def tracery(f, width, h, rise, panes0, mullions, ornate):
    """Paired stained-glass lancets and a circular rosette above the springing."""
    arch(f,width,h,rise,width*.091,'Gable stone','Shadow',n=12,deep=ornate)
    reveal = f.child(0.,-.023,.026)
    w = width*.891/mullions
    for i in range(mullions):
        x = (i-(mullions-1)*.5)*w
        p = reveal.child(x)
        top = rise*(.314 if mullions>2 else .42)
        arch(p,w*.891,h-.014,top,w*.064,'Sandstone',panes0[i%len(panes0)],n=6)
        if ornate:
            for j in range(1,6):
                p.box(0.,-.021,j*h/6.,w*.963,.021,.018,'Bronze')
            p.box(0.,-.022,h*.496,.013,.019,h,'Bronze')
    if ornate:
        center = f.child(0.,-.031,h+.55*rise)
        r = min(.191*width,.287*rise)
        center.tube((0.,0.,0.),(0.,-.033,0.),r,'Carved limestone',n=12)
        center.tube((0.,-.03,0.),(0.,-.052,0.),r*.824,'Lapis',n=12)
        star(center.child(d=-.066),r*.779)
    f.box(0.,-.031,.0,width*1.219,.116,.068,'Carved limestone')


def lancets(f, w, h, n, rng, dark=False, framed=True):
    p = w/n
    for i in range(n):
        x = (i-(n-1)*.5)*p
        bay = f.child(x)
        tone = 'Shadow' if dark else pane(rng)
        arch(bay,.637*p,.691*h,.309*h,.047 if framed else .024,
             'Gable stone' if framed else 'Arch brick',tone,n=8)
        if framed:
            arch(bay.child(d=-.017),.482*p,.643*h,.287*h,.022,
                 'Arch brick','Shadow' if dark else tone,n=6)
            if n<2:
                for s in (-1,1):
                    p0 = bay.child(.131*p*s,-.041)
                    arch(p0,.181*p,.538*h,.194*h,.027,'Sandstone',pane(rng),n=6)
                bay.box(0.,-.068,.278*h,.037,.066,.546*h,'Carved limestone')
            else:
                for j in (1,2):
                    bay.box(0.,-.067,j*.217*h,.485*p,.023,.027,'Cast iron')
                bay.box(0.,-.041,.338*h,.024,.041,.684*h,'Cast iron')
        bay.box(0.,-.051,-.013,.811*p,.127,.052,
                'Gable stone' if framed else 'Sandstone')


def crown(f, r, h):
    """The golden royal crown around the Bugle Call Tower's steeple."""
    profile(f,[(0.,r),(.039,r*1.038),(.076,r*.944),(.153,r*1.219)],'Gold leaf',16)
    for i in range(12):
        bay = spoke(f,r*1.09,i*pi/6,.138)
        tip = h if i%2 else h*.553
        bay.prism([(-.066,.0),(.066,.0),(.039,.068),(.0,tip),(-.039,.068)],
                  -.019,.064,'Gilt')
        bay.lump(0.,-.017,tip,.028,.028,.034,'Gold leaf',n=5,bands=2)
        if i%2:
            bay.lump(.0,-.017,-.072,.035,.028,.038,'Lapis',n=6,bands=2)


def trumpeter(f):
    """A dark uniform, peaked cap and the flared bell in the watch window."""
    f.tube((0.,0.,-.046),(.0,-.031,.103),.057,'Navy',.058,n=7)
    f.lump(0.,-.047,.147,.041,.043,.049,'Carnation',n=7)
    f.tube((0.,-.041,.174),(.0,-.041,.211),.051,'Navy',.067,n=7)
    f.tube((0.,-.041,.167),(.0,-.041,.179),.053,'Gilt',n=8)
    f.box(.0,-.093,.169,.079,.047,.011,'Cast iron')
    for s in (-1,1):
        p = (.023*s,-.144+.037*s,.118)
        f.line([(.048*s,-.016,.084),(.085*s,-.086,.034),p],.021,'Navy',n=5)
        f.lump(*p,.019,.019,.024,'Carnation',n=6)
    f.tube((.0,-.062,.141),(.0,-.313,.146),.012,'Gold leaf',.017,n=6)
    f.line([(.0,-.099,.138),(.0,-.206,.101),(.0,-.247,.11),
            (.0,-.231,.143)],.009,'Gilt',n=5)
    f.tube((0.,-.287,.146),(.0,-.369,.146),.013,'Gold leaf',.067,n=9)
    f.tube((0.,-.37,.146),(.0,-.379,.146),.059,'Bronze',n=9)


def hejnal(f):
    # The watch gallery is reached through the stone stair tower below.
    level = f.child(z=5.184)
    profile(level,[(0.,.783),(.106,.791),(.224,.733),(1.338,.733),(1.441,.887),
                   (1.504,.927),(1.588,.936)],'Basilica brick',8,pi/8)
    profile(level,[(.0,.839),(.054,.841),(.139,.787)],'Carved limestone',8,pi/8)
    for i in range(8):
        bay = spoke(level,.681,i*pi/4,.179)
        arch(bay,.383,.829,.237,.054,'Carved limestone','Arch brick',n=8)
        for k in range(2):
            hole = bay.child(0.,-.019,.051+.421*k)
            arch(hole,.176,.294,.119,.034,'Sandstone',
                 panes[2] if i in (0,6,7) and k else 'Shadow',n=6)
            if i==0 and k==1:
                trumpeter(hole.child(d=-.083,z=.059,turn=-51.))
            else:
                hole.box(0.,-.037,.141,.031,.019,.287,'Bronze')
            hole.box(0.,-.044,-.013,.286,.151,.051,'Gable stone')
        hip0 = spoke(level,.731,(i+.5)*pi/4,.139)
        hip0.box(0.,.016,.584,.074,.091,1.163,'Carved limestone')
        for j in (-1,0,1):
            u = .193*j
            bay.box(u,-.078,1.091,.088,.154,.233,'Gable stone')
            bay.box(u,-.119,1.162,.122,.244,.106,'Carved limestone')
    profile(level,[(1.344,.787),(1.414,.882),(1.477,.93),(1.554,.938),
                   (1.611,.904),(1.662,.951)],'Bronze',8,pi/8)
    for i in range(16):
        a = i*pi/8
        p = spoke(level,.861,a,1.508)
        p.lump(0.,0.,0.,.021,.026,.031,'Gilt',n=6,bands=2)
    hat = level.child(z=1.625)
    profile(hat,[(0.,.967),(.231,.68),(.661,.423),(2.735,.053),(2.766,.016)],
            'Dark slate',8,pi/8)
    for i in range(8):
        a = (i+.5)*pi/4
        # The octagonal crown is surrounded by a full ring of smaller spires.
        perch = spoke(hat,.827,a,-.091)
        profile(perch,[(0.,.188),(.062,.227),(.109,.204),(.481,.179),(.542,.241)],
                'Slates',8,pi/8)
        for j in (-1,0,1):
            arch(spoke(perch,.183,j*pi/4,.14),.076,.166,.069,.022,'Pewter',
                 'Shadow',n=4)
        spire(perch.child(z=.521),1.063,.208,cross=False)
        p = spoke(hat,.0,a)
        p.tube((0.,-.449,.543),(0.,-.046,2.746),.023,'Ash blue',.009,n=4)
        blade = spoke(hat,.651,i*pi/4,.053)
        blade.prism([(-.227,0.),(.227,0.),(.0,.619)],-.116,.351,'Slates')
        arch(blade.child(0.,-.12,.097),.162,.173,.141,.027,'Bronze',
             panes[1] if i%2 else panes[3],n=6)
        blade.tube((0.,-.106,.579),(0.,-.106,.831),.013,'Gilt',n=5)
        blade.lump(0.,-.106,.831,.041,.041,.052,'Gold leaf',n=6)
    crown(hat.child(z=1.786),.284,.227)
    hat.tube((0.,0.,2.584),(0.,0.,3.118),.038,'Bronze',.021,n=7)
    hat.lump(.0,.0,2.774,.096,.096,.103,'Gold leaf',n=9)
    hat.box(0.,0.,3.048,.274,.034,.047,'Gilt')
    hat.box(0.,0.,3.126,.039,.041,.181,'Gold leaf')
    hat.light('Crown reflection',(-.161,-1.026,1.124),14.676,.561,
              'ffcb74',(0.,0.,1.969))
    hat.light('Trumpeter gallery',(-.193,-1.647,-1.167),12.854,.761,
              'ffcb84',(0.,0.,-.517))


def campanile(f):
    level = f.child(z=5.867)
    profile(level,[(0.,1.186),(.106,1.231),(.194,1.187),(.276,1.046)],
            'Slates',4,pi/4)
    drum = level.child(z=.114)
    profile(drum,[(0.,.793),(.073,.847),(.143,.789),(.36,.743),(.398,.819)],
            'Patina',8,pi/8)
    for i in range(8):
        p = spoke(drum,.741,i*pi/4,.097)
        arch(p,.191,.107,.078,.039,'Copper rib','Shadow',pointed=False,n=6)
    onion = drum.child(z=.364)
    dome = [(0.,.787),(.064,.821),(.098,.812),(.247,.749),(.441,.706),
            (.551,.613),(.672,.484),(.737,.368),(.802,.23),(.861,.162)]
    profile(onion,dome,'Coppersmith',16,pi/16)
    for i in range(8):
        a = (i*2+.5)*pi/8
        line = [radial(r+.016,a,z) for z,r in dome[1:]]
        onion.line(line,.021,'Copper rib',n=5)
    lantern = onion.child(z=.789)
    profile(lantern,[(0.,.283),(.068,.337),(.116,.296),(.197,.251)],
            'Patina',8,pi/8,True)
    for i in range(8):
        a = i*pi/4
        col = spoke(lantern,.241,a,.176)
        col.box(0.,0.,.197,.054,.054,.428,'Copper rib')
    lantern.tube((0.,0.,.139),(0.,0.,.601),.128,'Bronze',n=8)
    profile(lantern,[(.557,.286),(.617,.316),(.713,.221),(.826,.246),(.963,.151),
                     (1.034,.051)],'Coppersmith',12)
    lantern.lump(0.,0.,1.076,.071,.07,.084,'Gilt',n=7)
    lantern.tube((0.,0.,1.118),(0.,0.,1.316),.019,'Bronze',.013,n=5)
    lantern.box(0.,0.,1.228,.137,.031,.031,'Gilt')
    for side in (-1,1):
        for depth in (-1,1):
            corner = level.child(.684*side,.684*depth,.018)
            profile(corner,[(0.,.229),(.067,.236),(.134,.213),(.379,.179),
                            (.438,.207)],'Patina',6,pi/6)
            for i in range(6):
                panel(spoke(corner,.176,i*pi/3),0.,-.022,.261,.082,.19,'Shadow')
            profile(corner,[(.417,.214),(.469,.226),(.559,.192),(.621,.137),
                            (.681,.062),(.738,.031)],'Coppersmith',12)
            corner.lump(.0,.0,.733,.044,.044,.041,'Gilt',n=6)
            corner.tube((0.,0.,.739),(0.,0.,.923),.017,'Gold leaf',.007,n=5)
    level.light('Aged copper',(-.641,-1.527,.493),19.327,.883,
                'ffdfad',(0.,0.,.943))


def towers():
    # The taller, north tower has a trumpet gallery. The other has bells.
    rng = Random(1478)
    for side in (-1,1):
        north = side<0
        x = 1.667*side
        w = 1.491 if north else 1.548
        h = 5.226 if north else 5.924
        q = w*.5
        f = church.child(x,0.,0.,name='Hejnalica' if north else 'Dzwonnica')
        f.box(0.,0.,h*.5-.031,w,w,h+.062,'Basilica brick')
        for z,lip,height,tone in ((.167,.136,.411,'Restored stone'),
                                  (.356,.182,.108,'Carved limestone'),
                                  (.421,.057,.083,'Sandstone'),
                                  (h-.121,.128,.103,'Gable stone'),
                                  (h-.036,.161,.069,'Carved limestone')):
            f.box(0.,0.,z,w+lip,w+lip,height,tone)
        levels = ([.437,1.313,1.983,2.609,3.311,3.958,4.579,5.143] if north
                  else [.437,1.417,2.349,3.13,3.986,4.813,5.816])
        for i,z in enumerate(levels[1:-1]):
            f.box(0.,0.,z-.031,w+.047,w+.047,.057,'Arch brick')
            f.box(0.,0.,z+.012,w+.106,w+.106,.047,'Gable stone')
            if i%2==1:
                f.box(0.,0.,z+.043,w+.069,w+.069,.033,'Carved limestone')
        for i in range(4):
            face = spoke(f,q+.002,i*pi/2.)
            for sign in (-1,1):
                face.box(q*.929*sign,-.018,h*.497,.094,.086,h-.144,'Arch brick')
                if i in (0,3):
                    for j in range(20):
                        if (j+sign)%3:
                            face.box(q*.936*sign,-.063,.53+j*.229,.097,.023,.079,
                                     'Gable stone' if j%2 else 'Sandstone')
            for j,(z0,z1) in enumerate(zip(levels,levels[1:])):
                if i==2 and z0<3.7 or i==(1 if north else 3) and z0<3.88:
                    continue
                p = face.child(z=z0+.102)
                dy = z1-z0-.188
                if north:
                    n = (2,2,3,2,2,2,1)[j]
                else:
                    n = (2,1,2,2,1,2)[j]
                lancets(p,w*(.709 if n>1 else .591),dy,n,rng,j in (1,4,6),
                        i!=2 or not north)
            if i in (0,3):
                for z in (1.19,3.286,h-.471):
                    face.light('Night on the brickwork',(0.,-1.049,z-.776),9.74,
                               .763,'ffb766',(0.,0.,z+.176))
        if north:
            stair = f.child(-q-.134,.263)
            stair.box(0.,0.,1.041,.413,.859,2.191,'Basilica brick')
            stair.box(0.,0.,2.087,.497,.96,.092,'Gable stone')
            hip(stair.child(z=2.123,turn=90.),1.03,.534,.377,'Dark slate')
            for j in range(3):
                arch(stair.child(d=-.437,z=.37+.533*j),.081,.271,.047,.023,'Sandstone','Shadow')
            hejnal(f)
        else:
            balcony = f.child(q,.083,1.426,90.)
            balcony.box(0.,-.168,0.,.97,.411,.131,'Carved limestone')
            for i in (-1,0,1):
                balcony.box(i*.346,-.174,-.123,.112,.214,.166,'Sandstone')
            for i in range(7):
                balcony.tube((.144*(i-3),-.301,0.),(.144*(i-3),-.301,.291),
                             .039,'Carved limestone',n=6)
            balcony.box(0.,-.301,.291,.953,.134,.077,'Gable stone')
            campanile(f)


def spandrel(f, width, head, rise, thickness, mat, pointed=True, n=10, lintel=.098):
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


def vestibule():
    """A late Baroque porch with paired columns and a patinated lantern."""
    f = church.child(0.,-.441)
    for j in range(3):
        f.box(0.,-.714,.027+.054*j,2.131-.104*j,1.929-.117*j,.057,'Restored stone')
    for s in (-1,1):
        f.box(.627*s,-.043,.752,.327,.083,1.276,'Sandstone')
    arch(f.child(0.,-.073,.161),.894,.774,.437,.128,'Gable stone','Oak',deep=True)
    arch(f.child(0.,-.099,.161),.747,.711,.397,.043,'Bronze',panes[4],n=10)
    f.box(0.,-.141,.581,.063,.073,.874,'Oak')
    # A three-bay screen. Sunlight passes between the columns to the door.
    porch = f.child(0.,-1.338,.147)
    for j in (-1,0,1):
        p = porch.child(j*.556,.0)
        spandrel(p,.551,.647,.317,.221,'Carved limestone',False,n=9)
        arch(p,.459,.608,.334,.043,'Sandstone',None,n=8,pointed=False)
    for j in range(4):
        p = porch.child((j-1.5)*.556,.027)
        p.box(0.,0.,.114,.239,.271,.231,'Gable stone')
        p.box(0.,0.,.217,.263,.317,.054,'Sandstone')
        for s in (-1,1):
            col = p.child(.051*s,-.069)
            profile(col,[(.214,.071),(.274,.064),(.299,.053),(.576,.049),
                         (.619,.076),(.681,.086)],'Carved limestone',8)
        p.box(0.,.043,.762,.164,.234,.284,'Sandstone')
        p.box(0.,.0,.699,.231,.307,.067,'Carved limestone')
        p.box(0.,.019,1.044,.261,.336,.077,'Gable stone')
    for s in (-1,1):
        p = porch.child(s*.864,.689,0.,s*90.)
        spandrel(p,1.134,.571,.371,.149,'Gable stone',False)
        arch(p,.921,.527,.398,.071,'Sandstone',None,n=10,pointed=False)
        for direction in (-1,1):
            p.box(.526*direction,-.021,.361,.176,.163,.761,'Carved limestone')
    porch.box(0.,.597,1.066,1.919,1.61,.151,'Carved limestone')
    porch.box(0.,.597,1.164,2.037,1.643,.086,'Gable stone')
    cap = porch.child(0.,.583,1.189)
    hip(cap,2.136,1.671,.391,'Patina')
    profile(cap,[(.191,.673),(.331,.476),(.417,.386),(.527,.279),(.579,.311)],
            'Coppersmith',12,pi/12)
    for i in range(8):
        a = i*pi/4
        col = spoke(cap,.236,a,.54)
        col.tube((0.,0.,0.),(0.,0.,.372),.031,'Patina',n=6)
        col.box(0.,0.,.353,.113,.116,.056,'Gilt')
    cap.tube((0.,0.,.527),(0.,0.,1.004),.123,'Warm glass',n=8)
    profile(cap,[(.898,.347),(.971,.327),(1.067,.196),(1.163,.143),(1.293,.039)],
            'Patina',12)
    cap.lump(0.,0.,1.316,.057,.057,.069,'Gold leaf')
    cap.box(0.,0.,1.458,.029,.031,.238,'Gilt')
    cap.box(0.,0.,1.513,.139,.033,.028,'Gilt')
    for s in (-1,1):
        spire(porch.child(s*.844,-.061,1.201),.466,.141,'Patina',False)
        porch.light('Pilgrims’ entry',(.499*s,.523,.536),2.65,.223,'ffac56')
        porch.light('Portico',(.79*s,-.601,.194),7.911,.517,
                    'ffc974',(.51*s,0.,.841))
    porch.light('Processional lantern',(.0,.069,1.957),1.146,.221,'ffb44d')


def buttress(f, w, h, detail):
    f.box(.0,-.061,h*.46,w,.191,h*.92,'Arch brick')
    f.box(.0,-.19,h*.286,w*.774,.179,h*.574,'Basilica brick')
    f.box(.0,-.251,h*.119,w*.91,.167,h*.238,'Basilica brick')
    for z,depth in ((.227,.364),(.571,.297),(.917,.214)):
        f.box(.0,-.107,h*z,w*1.122,depth,.087,'Gable stone')
        top = f.child(d=-.087,z=h*z+.041)
        hip(top,w*1.231,depth,.137,'Slates')
    if detail:
        spire(f.child(d=-.087,z=h*.923),.629,w*.616,'Gable stone',False,False)


def basilica():
    f = church
    f.box(0.,2.357,1.916,2.184,5.561,3.91,'Basilica brick')
    hip(f.child(0.,2.347,3.831,90.),5.833,2.397,1.514,'Slates',.081)
    f.box(0.,2.314,5.358,.074,5.839,.077,'Dark slate')
    for d in (.581,4.784):
        spire(f.child(0.,d,5.363),.641,.103,'Bronze')
    f.prism([(-1.163,3.821),(1.163,3.821),(.0,5.338)],-.47,.213,'Arch brick')
    f.box(0.,-.403,1.916,1.868,.129,3.912,'Arch brick')
    front = f.child(0.,-.475)
    tracery(front.child(z=1.781),1.162,1.039,.744,vitrail,4,True)
    for s in (-1,1):
        front.beam((s*1.109,-.016,3.839),(0.,-.016,5.354),.093,.143,'Gable stone')
        for j in range(2):
            p = front.child(s*(.086+.224*j),-.008,3.751)
            arch(p,.091,.659-.228*j,.193,.031,'Arch brick','Umber',n=6)
        front.box(s*.843,-.023,1.983,.087,.124,3.819,'Gable stone')
    front.light('Great west window',(-.624,-1.179,1.613),8.827,
                .938,'ffd486',(0.,0.,2.917))
    # Each bay of the nave has a clerestory, an outer aisle and a chapel.
    for side in (-1,1):
        long = f.child(side*1.097,2.931,0.,90.*side)
        width = 4.461
        long.box(0.,-.476,.947,width,.997,1.979,'Basilica brick')
        long.box(0.,-.973,.523,width,.433,1.079,'Arch brick')
        for i in range(4):
            bay = long.child((i-1.5)*width*.25)
            tracery(bay.child(z=2.462),.594,.697,.373,vitrail,3,side<0)
            buttress(bay.child(-.529),.194,3.829,True)
            p = bay.child(0.,-1.211)
            buttress(p.child(-.519),.16,1.716,False)
            tracery(p.child(0.,.208,.583),.623,.777,.363,vitrail[::-1],3,False)
            p.box(0.,.0,.254,.871,.111,.113,'Restored stone')
            panel(p,.0,-.017,.627,.577,.407,'Sandstone')
            panel(p,.0,-.022,.627,.393,.337,'Bronze')
        # Give each bay a brick frieze connecting the heads of the
        # lancets to the cornice. The large wall behind is mostly hidden.
        for i in range(4):
            span = width*.25
            long.box((i-1.5)*span,-.007,3.64,span-.003,.051,.25,'Arch brick')
        long.box(0.,-.037,3.794,width+.244,.151,.097,'Sandstone')
        long.box(0.,-.533,1.913,width+.123,1.103,.106,'Gable stone')
        long.face([(-2.327,-1.124,1.969),(2.327,-1.124,1.969),
                   (2.327,.0,2.521),(-2.327,.0,2.521)],'Dark slate')
        for i in range(5):
            x = (i-2)*1.127
            long.tube((x,-1.091,1.951),(x,.0,2.536),.024,'Ash blue',n=4)
        for i in range(12):
            x = (i-5.5)*.446
            long.tube((x,-.096,3.848),(x,1.09,5.351),.018,'Dark slate',n=4)
    # Polygonal apse with five glazed faces beyond the three-bay chancel.
    choir = f.child(d=6.611)
    choir.box(0.,0.,1.833,1.919,3.056,3.762,'Basilica brick')
    hip(choir.child(z=3.699,turn=90.),3.194,2.129,1.227,'Slates',.083)
    for side in (-1,1):
        long = choir.child(side*.964,0.,0.,90.*side)
        for j in (-1,0,1):
            tracery(long.child(j*.981,0.,.791),.629,1.967,.537,vitrail,3,False)
            buttress(long.child(j*.981-.458),.149,3.817,True)
    apse = choir.child(d=1.526)
    for i in range(5):
        a = pi*.5+i*pi/5
        p = radial(.963,a)
        q = radial(.963,a+pi/5)
        apse.face([p,q,(*q[:2],3.717),(*p[:2],3.717)],'Basilica brick')
        apse.face([(*p[:2],3.713),(*q[:2],3.713),(0.,0.,4.929)],'Slates')
        bay = spoke(apse,.921,a+pi/10,.757)
        tracery(bay,.348,1.917,.623,vitrail,2,False)
        buttress(spoke(apse,.927,a),.117,3.829,True)
    towers()
    vestibule()


def maszkaron(f, kind, fine=False):
    """A carved grotesque projecting under each merlon."""
    f.box(0.,-.048,.0,.197,.131,.213,'Gable stone')
    f.lump(0.,-.121,.023,.113,.076,.122,'Sandstone',n=7)
    f.lump(0.,-.133,-.041,.084,.087,.097,'Gable stone',n=6)
    f.tube((0.,-.182,.046),(0.,-.226,-.018),.023,'Carved limestone',.037,n=5)
    for s in (-1,1):
        f.lump(s*.047,-.183,.042,.031,.026,.023,'Bronze',n=5,bands=2)
        if fine:
            f.beam((.021*s,-.181,.063),(.091*s,-.174,.089),.034,.073,'Carved limestone')
            f.tube((.084*s,-.09,.027),(.12*s,-.083,.129+.034*kind),
                   .047,'Sandstone',.009,n=5)
    if fine:
        f.box(0.,-.221,-.073,.096,.031,.024,'Shadow')
        f.lump(0.,-.227,-.103,.036,.022,.044,'Sandstone',n=5,bands=2)


def acroterion(f, h, w):
    f.box(0.,0.,h*.153,.667*w,.681*w,.311*h,'Gable stone')
    f.box(0.,0.,h*.281,.917*w,.931*w,.127*h,'Carved limestone')
    profile(f,[(.304*h,.323*w),(.394*h,.251*w),(.497*h,.371*w),
               (.559*h,.414*w),(.659*h,.167*w),(.731*h,.194*w)],'Sandstone',6)
    f.lump(.0,.0,.768*h,.296*w,.306*w,.151*h,'Gable stone',n=7)
    f.tube((0.,0.,.821*h),(0.,0.,h),.143*w,'Carved limestone',.034*w,n=5)


def comb(f, width, bays, fancy):
    # The high Polish attic has its own profile above a blind arcade.
    w = width/bays
    f.box(0.,.11,.163,width,.217,.327,'Sandstone')
    f.box(0.,.039,.017,width+.089,.25,.074,'Carved limestone')
    f.box(0.,.06,.317,width+.028,.298,.059,'Carved limestone')
    for j in range(bays):
        p = f.child((j-(bays-1)*.5)*w)
        for s in (-1,1):
            q = p.child(s*w*.179)
            arch(q.child(z=.053),.231*w,.161,.091,.031,
                 'Gable stone','Restored stone',n=6,pointed=False)
        crest = [(-w*.507,.337),(w*.507,.337),(w*.507,.619),(w*.383,.593),
                 (w*.254,.463),(w*.087,.433),(.0,.544),(-w*.087,.433),
                 (-w*.254,.463),(-w*.383,.593),(-w*.507,.619)]
        p.prism(crest,-.011,.157,'Gable stone')
        for side in (-1,1):
            q = p.child(side*.279*w)
            q.tube((0.,-.017,.461),(0.,-.069,.461),.078,'Carved limestone',n=8)
            q.tube((0.,-.068,.461),(0.,-.081,.461),.034,'Sandstone',n=6)
    for j in range(bays+1):
        p = f.child((j-bays*.5)*w,-.043)
        p.box(0.,0.,.217,.101,.134,.381,'Carved limestone')
        p.box(0.,0.,.526,.133,.169,.386,'Sandstone')
        p.box(0.,0.,.661,.186,.239,.061,'Carved limestone')
        maszkaron(p.child(z=.267),j%3,fancy and j%2==0)
        if j in (0,bays) or fancy and j%2:
            acroterion(p.child(z=.69),.317,.169)
        else:
            p.lump(0.,0.,.768,.076,.077,.092,'Gable stone',n=6)


def shopfront(f, w, rng, detail):
    # Merchants and cloth windows beneath the shaded galleries.
    arch(f.child(z=.066),w*.717,.417,.246,.044,'Sandstone',pane(rng,True),
         n=8,pointed=False)
    for j in range(3):
        x = (j-1)*w*.184
        f.box(x,-.027,.314,.028,.056,.544,'Walnut')
    f.box(0.,-.027,.537,.734*w,.062,.039,'Oak')
    f.box(0.,-.166,.119,w*.837,.344,.244,'Walnut')
    f.box(0.,-.163,.236,w*.931,.379,.033,'Gable stone')
    if detail:
        for j in range(5):
            x = (j-2)*w*.147
            cloth = rng.choice(('Velvet','Scarlet','Ivory','Azure','Lemon','Silk','Pine cloth'))
            f.tube((x,-.349,.309),(x,-.093,.309),w*.081,cloth,n=6)
            if j%2==0:
                panel(f,x,-.354,.231,.153*w,.216,cloth)
        f.tube((.0,-.397,.813),(0.,-.397,.673),.011,'Bronze',n=4)
        f.lump(.0,-.397,.619,.048,.048,.071,'Lamp glass',n=6)


def pier(f, h, width, detail):
    r = width*.5
    f.box(0.,0.,.076,width*1.231,width*1.311,.171,'Restored stone')
    f.box(0.,0.,.173,width*1.264,width*1.329,.057,'Gable stone')
    profile(f,[(.187,r*1.093),(.251,r),(.277,r*.811),(h-.101,r*.671),
               (h-.079,r*.923),(h-.019,r*1.128)],'Carved limestone',8,pi/8)
    f.box(0.,0.,h-.011,width*1.223,width*1.371,.066,'Sandstone')
    f.box(0.,0.,h+.049,width*1.417,width*1.522,.054,'Carved limestone')
    if detail:
        for s in (-1,1):
            f.tube((s*.641*r,-.736*r,.231),(s*.561*r,-.697*r,h-.083),
                   .021,'Sandstone',.017,n=5)


def sukiennice_gallery(f, width, count, detail, seed):
    rng = Random(seed)
    w = width/count
    f.box(.0,.436,.036,width+.116,1.184,.077,'Marble')
    f.box(.0,.436,1.088,width+.16,1.163,.139,'Gable stone')
    f.box(.0,.44,1.166,width+.203,1.277,.084,'Carved limestone')
    f.box(.0,.439,1.203,width+.127,1.14,.029,'Violet flags')
    for i in range(count):
        x = (i-(count-1)*.5)*w
        bay = f.child(x)
        shopfront(bay.child(0.,.837,.081),w,rng,detail)
        spandrel(bay.child(d=-.107),w+.006,.673,.337,.284,'Gable stone')
        # The two arms rise out of carved capitals rather than running to ground.
        arch(bay.child(d=-.114,z=.636),w*.856,.017,.361,.053,
             'Carved limestone',None,n=8)
        for side in (-1,1):
            bay.tube((.443*w*side,.0,.679),(.0,.53,1.024),.037,'Sandstone',n=5)
            if detail:
                bay.beam((.326*w*side,-.043,1.218),
                         (-.326*w*side,-.043,1.398),.032,.061,'Carved limestone')
        bay.box(.0,-.13,1.019,.069,.123,.113,'Carved limestone')
        if i%2==0 and detail:
            bay.light('Cloth sellers',(.0,.351,.592),1.931,.273,'ffb959')
    for j in range(count+1):
        p = f.child((j-count*.5)*w)
        pier(p,.617,.178,detail)
        p.box(0.,-.043,1.259,.104,.131,.341,'Carved limestone')
        p.box(0.,-.043,1.417,.174,.203,.064,'Sandstone')
        if detail:
            p.lump(0.,-.044,1.503,.067,.076,.067,'Carved limestone',n=6)
            if j%2:
                bracket = p.child(0.,-.157,.713)
                bracket.box(0.,-.073,.149,.029,.237,.031,'Cast iron')
                bracket.tube((.0,-.178,.159),(.0,-.178,.011),.013,'Bronze',n=4)
                bracket.tube((.0,-.178,-.089),(.0,-.178,.034),.043,'Lamp glass',.067,n=6)
                bracket.tube((.0,-.178,.026),(.0,-.178,.091),.081,'Bronze',.016,n=6)
    f.box(.0,-.043,1.423,width+.131,.114,.036,'Carved limestone')


def crest(f):
    # A small spread eagle in relief above the three windows.
    panel(f,0.,-.033,.0,.357,.391,'Velvet')
    f.prism([(-.181,-.193),(.0,-.311),(.181,-.193),(.181,-.134),(-.181,-.134)],
            -.047,.073,'Velvet')
    f.lump(.0,-.083,-.037,.053,.041,.124,'Carved limestone',n=6)
    f.lump(-.021,-.093,.081,.046,.037,.051,'Carved limestone',n=6)
    f.box(-.047,-.109,.124,.083,.043,.033,'Gilt')
    for side in (-1,1):
        for j in range(4):
            f.beam((0.,-.099,-.063-.024*j),(.146*side,-.097,.122-.061*j),
                   .027,.043,'Carved limestone')
        f.beam((.0,-.097,-.091),(.097*side,-.097,-.193),.037,.051,'Gold leaf')


def crossing(f, detail):
    f.box(0.,.496,1.821,1.853,1.357,1.263,'Merchants brick')
    for s in (-1,1):
        f.box(.73*s,.357,.636,.367,.949,1.257,'Merchants brick')
        f.box(.756*s,-.096,.143,.389,.197,.281,'Restored stone')
        f.box(.756*s,-.091,.316,.416,.214,.076,'Gable stone')
        for j in range(6):
            f.box(.757*s,-.087,.417+j*.161,.233,.096,.111,
                  'Sandstone' if j%2 else 'Carved limestone')
        f.box(.837*s,-.197,1.787,.141,.197,1.376,'Gable stone')
    spandrel(f.child(d=-.186),1.138,.639,.494,.36,'Carved limestone')
    arch(f.child(d=-.191),1.041,.646,.469,.104,'Sandstone',None,n=10,deep=True)
    f.box(.0,-.119,1.273,1.971,.313,.154,'Carved limestone')
    panel(f,.0,-.197,1.297,1.616,.104,'Gable stone')
    for j in (-1,0,1):
        bay = f.child(.358*j,-.207,1.483)
        bay.box(.0,.0,.331,.401,.133,.739,'Carved limestone')
        panel(bay,0.,-.073,.336,.28,.601,panes[3] if j else 'Shadow')
        bay.box(0.,-.077,.414,.312,.064,.037,'Sandstone')
        bay.box(0.,-.083,.318,.031,.056,.611,'Cast iron')
    for j in range(4):
        p = f.child((j-1.5)*.357,-.319,1.449)
        p.box(.0,.0,.376,.061,.129,.814,'Sandstone')
        p.box(.0,.0,.783,.109,.167,.109,'Carved limestone')
    f.box(.0,-.207,1.461,1.341,.394,.101,'Gable stone')
    f.box(.0,-.227,2.319,1.494,.381,.109,'Carved limestone')
    f.box(.0,.397,2.449,2.017,1.706,.157,'Sandstone')
    # Swept cheeks on the projecting gable, with turned stone finials.
    crown0 = f.child(.0,-.326,2.491)
    gable = [(-.919,.0),(.919,.0),(.919,.307),(.719,.324),(.557,.433),(.47,.618),
             (.395,.723),(.0,1.011),(-.395,.723),(-.47,.618),(-.557,.433),
             (-.719,.324),(-.919,.307)]
    crown0.prism(gable,.0,.237,'Gable stone')
    for s in (-1,1):
        p = crown0.child(.844*s)
        acroterion(p.child(z=.283),.569,.221)
        crown0.beam((.431*s,-.037,.649),(0.,-.037,.994),.117,.117,'Carved limestone')
        p.tube((-.221*s,0.,.257),(-.221*s,-.053,.257),.131,'Carved limestone',n=9)
        p.tube((-.221*s,-.036,.257),(-.221*s,-.071,.257),.061,'Sandstone',n=8)
    acroterion(crown0.child(z=.919),.507,.286)
    if detail:
        crest(crown0.child(z=.423))
        for j in (-1,1):
            f.light('Hall floodlights',(.619*j,-1.163,.994),11.284,.619,
                    'ffbe69',(.446*j,-.127,2.57))
        f.light('East passage',(0.,.317,.848),3.678,.261,'ffae57')


def loggia(f, detail):
    # Both end faces are accessible through a two-storey gallery.
    for j in (-1,0,1):
        p = f.child(.846*j)
        spandrel(p,.851,.637,.417,.313,'Gable stone')
        arch(p.child(d=-.011,z=.647),.73,.015,.367,.063,'Carved limestone',n=8)
        spandrel(p.child(z=1.231),.851,.509,.331,.217,'Sandstone',False)
        arch(p.child(d=-.011,z=1.736),.696,.013,.342,.063,'Gable stone',None,
             n=8,pointed=False)
        arch(p.child(d=.759,z=1.261),.429,.498,.207,.061,
             'Gable stone',panes[3],n=8,pointed=False)
        if j:
            arch(p.child(d=.743,z=.097),.641,.51,.329,.091,
                 'Sandstone',panes[4],n=8)
        elif detail:
            p.light('Hall lantern',(.0,.341,.613),2.641,.231,'ffb671')
    for i in range(4):
        bay = f.child(.846*(i-1.5),.086)
        pier(bay,.617,.191,detail)
        pier(bay.child(z=1.198),.548,.15,detail)
        acroterion(bay.child(z=2.289),.697,.319)
    f.box(.0,.391,1.191,2.81,.986,.123,'Carved limestone')
    f.box(.0,.311,2.196,2.816,1.02,.144,'Carved limestone')
    comb(f.child(z=2.261),2.598,4,detail)


def sukiennice():
    f = market.child(name='Sukiennice • trade hall')
    # The main aisle and cross aisle are open from one end to the other.
    f.box(.0,.0,1.78,2.536,12.618,1.204,'Merchants brick')
    f.box(.0,.0,2.374,2.768,12.814,.109,'Gable stone')
    hip(f.child(z=2.417,turn=90.),12.461,2.286,.396,'Slates',.481)
    for s in (-1,1):
        face = f.child(1.263*s,0.,0.,s*90.)
        detail = s>0
        for side in (-1,1):
            face.box(3.519*side,.384,.601,5.681,.761,1.197,'Merchants brick')
            upper = face.child(3.517*side,.0,1.206)
            for i in range(8 if detail else 0):
                bay = upper.child((i-3.5)*.657)
                bay.box(-.291,-.041,.487,.083,.107,.976,'Gable stone')
                p = bay.child(z=.311)
                arch(p,.277,.414,.147,.067,'Carved limestone',
                     panes[2] if i%3 else panes[1],n=6,pointed=False)
                p.box(.0,-.039,.207,.029,.071,.436,'Bronze')
            comb(upper.child(0.,.003,1.217),5.588,8,detail)
            for offset in (-1.634,.613,2.134) if detail else ():
                upper.light('Attic floodlights',(offset,-.784,.197),6.76,
                            .677,'ffba62',(offset,.0,1.267))
            arcade = face.child(3.864*side,-.854,.0,name='Sukiennice • arcades')
            if detail:
                sukiennice_gallery(arcade,6.191,9,detail,1559+int(3*s+side))
            else:
                # The hall hides this side. Its arcade keeps the shape of the roof.
                arcade.box(.0,.436,.58,6.2,1.1,1.16,'Gable stone')
                arcade.box(.0,.44,1.166,6.394,1.277,.084,'Carved limestone')
        crossing(face.child(d=-.911,name='Sukiennice • eagles'),detail)
        loggia(f.child(0.,7.038*s,.0,90.+90.*s),s<0)
        for x in (-.891,.891) if s<0 else ():
            f.light('Loggia lanterns',(x,8.047*s,.719),11.12,.771,
                    'ffc675',(x,7.0*s,2.249))
    for x in (-1.682,1.682):
        for d in (-5.889,5.889):
            pavilion = f.child(x,d,1.186)
            pavilion.box(0.,0.,.572,.947,.961,1.119,'Gable stone')
            pavilion.box(0.,0.,1.078,1.086,1.149,.121,'Carved limestone')
            for i in range(4):
                p = spoke(pavilion,.493,i*pi/2,.251)
                arch(p,.34,.411,.203,.057,'Sandstone',panes[4],n=6,pointed=False)
                p.box(0.,-.039,.231,.031,.061,.466,'Bronze')
                for s in (-1,1):
                    p.box(.389*s,-.021,.263,.081,.09,.961,'Carved limestone')
                p.box(0.,0.,.936,.941,.113,.163,'Sandstone')
            for a in [(j+.5)*pi/2 for j in range(4)]:
                acroterion(spoke(pavilion,.627,a,1.192),.431,.217)
            hip(pavilion.child(z=1.126),.826,.871,.483,'Patina')
            acroterion(pavilion.child(z=1.498),.447,.191)


def paver(f,x,d,z,w,h,mat):
    f.face([(x+i*w*.5,d+j*h*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def paving():
    terrain = Frame('Hand-laid limestone paving')
    terrain.face([(-71.,-103.,.0),(71.,-103.,.0),(71.,22.,.0),(-71.,22.,.0)],
                 'Quarried stone')
    f = market.child(z=-.051,name='Marble tiles • Rynek')
    rng = Random(1257)
    # Pale, large cut flags with dark seams and granite drainage channels.
    span = .382
    for j in range(-37,37):
        d = (j+.5)*span
        for i in range(-37,37):
            x = (i+.5)*span
            if abs(x)<1.936 and abs(d)<6.869:
                continue
            if 3.819<x<11.46 and 3.819<d<7.641:
                tone = rng.choice(('Cool granite','Vistula granite','Violet flags'))
            else:
                tone = rng.choice(('Quarried stone','Ivory flags','Quarried stone',
                                   'Quarried stone','Violet flags','Vistula granite'))
            paver(f,x,d,.0,span-.009,span-.009,tone)
    for i in range(-3,4):
        paver(f,i*3.82,.0,.011,.093,27.889,'Granite')
        paver(f,.0,i*3.82,.012,27.889,.093,'Granite')
        for j in range(-3,4):
            paver(f,i*3.82,j*3.82,.014,.237,.237,'Porphyry')
            paver(f,i*3.82,j*3.82,.016,.157,.157,'Carved limestone')
    for sign in (-1,1):
        for j in range(78):
            x = (j-38.5)*.346
            paver(f,x,sign*12.863,.019,.338,.134,'Restored stone')
            paver(f,sign*12.863,x,.022,.134,.338,'Restored stone')
        paver(f,sign*12.667,0.,.031,.117,26.792,'Porphyry')
        paver(f,0.,sign*12.667,.032,26.792,.117,'Porphyry')
        paver(f,sign*12.497,0.,.034,.154,26.792,'Granite')
        paver(f,0.,sign*12.497,.036,26.792,.154,'Granite')
    # A compass rose in front of the hall. Each wedge is a separate inlay.
    mosaic = f.child(6.769,-3.157,.029)
    for i in range(64):
        a,b = i*pi/32,(i+1)*pi/32
        for r,s,tone in ((1.981,2.183,'Ivory flags' if i%2 else 'Porphyry'),
                         (1.817,1.979,'Granite'),(1.616,1.814,'Ivory flags')):
            mosaic.face([radial(r,a),radial(s,a),radial(s,b),radial(r,b)],tone)
    for i in range(16):
        a = i*pi/8
        p = radial(1.539 if i%2==0 else 1.049,a)
        for side in (-1,1):
            q = radial(.607,a+side*pi/16)
            face = [(0.,0.,0.),p,q]
            mosaic.face(face if side>0 else face[::-1],
                        'Violet flags' if side>0 else 'Granite')
    # A shallow, continuous footing below the market and church.
    market.child(name='Sukiennice • trade hall').box(.0,.0,-.014,4.913,14.736,.061,'Gable stone')
    church.box(.0,-.627,-.027,5.751,3.534,.116,'Quarried stone')


def horse(f, coat, mane, advance):
    """A harness horse in mid-step. Each hock, knee and pastern has its own pose."""
    # Deep chest, rounded quarters and a rising crest.
    f.lump(.0,.0,.239,.173,.071,.089,coat,n=10,bands=5)
    f.lump(.097,.0,.243,.089,.079,.102,coat,n=9,bands=4)
    f.lump(-.112,.0,.242,.081,.076,.104,coat,n=9,bands=4)
    f.tube((-.114,.0,.266),(-.195,.0,.396),.079,coat,.047,n=9)
    f.lump(-.191,.0,.384,.051,.048,.069,coat,n=8,bands=4)
    f.lump(-.227,.0,.379,.063,.047,.071,coat,n=8,bands=4)
    f.tube((-.235,.0,.391),(-.306,.0,.309),.043,coat,.028,n=8)
    f.lump(-.306,.0,.309,.04,.034,.03,mane,n=7)
    for side in (-1,1):
        # Forelegs bend forward at the knee, hind legs back at the hock.
        phase = side*advance
        y = .048*side
        step = .078 if phase>0 else -.046
        knee = (-.143-step*.381,y,.131+.019*(phase>0))
        ankle = (-.119-step,y,.066 if phase>0 else .053)
        toe = (ankle[0]-.016,y,ankle[2]-.032)
        elbow = (-.103,y,.217)
        f.tube((-.097,y,.263),knee,.031,coat,.016,n=7)
        f.lump(*elbow,.043,.031,.073,coat,n=6)
        f.lump(*knee,.021,.019,.021,coat,n=6)
        f.tube(knee,ankle,.016,coat,.012,n=6)
        f.tube(ankle,toe,.013,mane,.019,n=6)
        f.tube(toe,(toe[0]-.009,y,toe[2]-.023),.017,'Enamel',.023,n=6)
        hock = (.143+.029*phase,y,.137)
        ankle = (.103+.049*phase,y,.052)
        hoof = (ankle[0]-.028,y,.021)
        f.lump(.084,y,.214,.073,.041,.093,coat,n=7)
        f.tube((.076,y,.208),hock,.034,coat,.019,n=7)
        f.tube(hock,ankle,.019,coat,.012,n=6)
        f.tube(ankle,hoof,.014,mane,.018,n=6)
        f.tube(hoof,(hoof[0]-.007,y,0.),.016,'Enamel',.024,n=6)
        f.tube((-.209,y*.496,.419),(-.211,y*.641,.479),.014,coat,.002,n=5)
        f.lump(-.253,y*.883,.394,.012,.007,.013,'Enamel',n=6)
        f.lump(-.329,y*.479,.319,.009,.006,.008,'Enamel',n=5,bands=2)
        # Bridle, noseband, collar and brass rosettes.
        f.line([(-.197,y*.387,.452),(-.207,y,.404),(-.293,.86*y,.321)],.009,'Enamel',n=5)
        f.tube((-.304,.93*y,.344),(-.281,.939*y,.317),.008,'Rosewood',n=5)
        f.line([(-.093,.0,.366),(-.114,1.547*y,.284),(-.176,1.313*y,.193),
                (-.193,.0,.197)],.016,'Rosewood',n=6)
        f.line([(-.029,.0,.334),(-.026,y*1.524,.242),(-.017,.0,.153)],
               .014,'Enamel',n=5)
        for p in ((-.289,.927*y,.327),(-.129,y*1.681,.27),(-.027,y*1.581,.236)):
            f.lump(*p,.014,.011,.013,'Gilt',n=5,bands=2)
        f.line([(-.146,y*1.522,.229),(.127,y*1.749,.164),(.389,y*2.031,.144)],
               .008,'Enamel',n=4)
    for j in range(6):
        x,z = -.183+.019*j,.433-.021*j
        f.tube((x,0.,z),(x+.037,-.053,z-.051),.023,mane,.009,n=5)
    for j in range(3):
        y = (j-1)*.017
        f.line([(.154,y,.289),(.206,y,.209),(.219,y,.112),(.239,y,.081)],
               .019,mane,n=5)
    f.lump(-.21,0.,.464,.029,.033,.023,'Gold leaf',n=6)
    f.tube((-.209,.0,.458),(-.17,.0,.541),.014,'Scarlet',.031,n=6)
    f.lump(-.174,0.,.536,.039,.031,.041,'Scarlet',n=6)


def carriage_wheel(f, r, paint):
    def p(a,b,z=0.):
        return b*cos(a)*r,z,b*sin(a)*r
    n = 20
    for i in range(n):
        a,b = 2.*pi*i/n,2.*pi*(i+1)/n
        for y in (-.013,.013):
            f.face([p(a,.816,y),p(a,.977,y),p(b,.977,y),p(b,.816,y)],paint)
        f.face([p(a,1.,-.014),p(a,1.,.014),p(b,1.,.014),p(b,1.,-.014)],'Enamel')
        f.face([p(a,.841,-.013),p(a,.841,.013),p(b,.841,.013),p(b,.841,-.013)],'Gilt')
        if i%2==0:
            f.tube((0.,0.,0.),p(a,.881),.007,paint,n=4)
    f.tube((.0,-.023,.0),(.0,.023,.0),r*.18,paint,n=7)
    f.tube((.0,-.031,.0),(.0,.031,.0),r*.104,'Gold leaf',n=7)


def driver(f, coat):
    f.tube((0.,.0,.0),(-.011,.0,.13),.048,coat,.053,n=7)
    f.lump(-.016,0.,.171,.031,.032,.043,'Carnation',n=7)
    f.tube((-.013,.0,.197),(-.013,.0,.206),.057,'Enamel',n=9)
    f.tube((-.013,.0,.204),(-.013,.0,.263),.036,'Enamel',.041,n=8)
    f.tube((-.013,.0,.21),(-.013,.0,.223),.039,'Scarlet',n=8)
    for side in (-1,1):
        y = side*.034
        f.line([(.0,y,.0),(-.067,y,-.017),(-.071,y,-.094)],.023,'Enamel',n=6)
        f.line([(-.017,y,.111),(-.041,y*1.571,.046),(-.107,y,.081)],.017,coat,n=5)
        f.lump(-.109,y,.079,.021,.016,.019,'Pearl',n=5)
    f.box(-.057,.0,.096,.021,.032,.036,'Scarlet')


def dorozka(f, white=True):
    """The Kraków horse cab, with an enclosed hood, raised box and coach lamps."""
    paint = 'Pearl' if white else 'Rosewood'
    trim = 'Velvet' if white else 'Pine cloth'
    horses = ('Dapple','Mane') if white else ('Chestnut','Enamel')
    for s in (-1,1):
        horse(f.child(-.939-.039*s,.117*s),*horses,s)
    f.tube((-.237,0.,.143),(-1.121,0.,.251),.017,'Oak',.012,n=6)
    f.tube((-1.081,-.151,.246),(-1.081,.151,.246),.013,'Gilt',n=6)
    f.tube((-.551,-.224,.144),(-.551,.224,.144),.013,'Oak',n=5)
    for s in (-1,1):
        for t in (-1,1):
            b = (.117*s+.043*t)
            f.line([(-1.231-.039*s,b,.327),(-.913,b*.767,.286),
                    (-.554,s*.077,.291),(-.486,.037*s,.399)],.006,'Rosewood',n=4)
    for x,r in ((-.298,.113),(.262,.146)):
        f.tube((x,-.224,r),(x,.224,r),.021,'Cast iron',n=7)
        for s in (-1,1):
            carriage_wheel(f.child(x,s*.224,r),r,paint)
            f.line([(x-.118,s*.168,.173),(x,s*.168,r),(x+.107,s*.168,.183)],
                   .015,'Enamel',n=5)
    f.box(.0,.0,.171,.773,.351,.066,paint)
    outline = [(-.351,.179),(.276,.181),(.419,.327),(.39,.396),
               (.257,.406),(.168,.344),(-.184,.346),(-.253,.279),(-.346,.264)]
    f.prism(outline,-.176,.352,paint)
    f.box(.074,.0,.361,.369,.338,.034,trim)
    f.box(.281,.0,.414,.067,.391,.16,trim)
    f.box(-.339,.0,.299,.186,.379,.051,trim)
    f.box(-.253,.0,.349,.033,.357,.146,paint)
    f.box(-.407,.0,.191,.119,.389,.031,paint)
    driver(f.child(-.347,.0,.326),'Navy' if white else 'Velvet')
    roof = [(-.211,.509),(-.183,.601),(-.071,.627),(.213,.629),(.379,.589),
            (.407,.493),(.318,.534),(-.134,.537)]
    f.prism(roof,-.207,.414,paint)
    for side in (-1,1):
        y = side*.189
        for i in range(4):
            x = -.161+.164*i
            f.box(x,y,.43,.026,.024,.254,paint)
        f.box(.093,y,.354,.547,.031,.017,'Gold leaf')
        f.box(.091,y,.557,.54,.029,.024,'Gold leaf')
        f.box(.0,y,.295,.186,.027,.164,trim)
        f.box(.0,y*.997,.279,.151,.039,.113,paint)
        f.lump(.0,y*1.116,.281,.043,.016,.044,'Gilt',n=6)
        f.box(.0,y*1.153,.119,.183,.121,.023,'Enamel')
        for j in range(11):
            f.lump(-.151+.049*j,y,.529,.026,.023,.029,trim,n=5,bands=2)
        lamp0 = f.child(-.271,.191*side,.394)
        lamp0.tube((.0,.0,-.096),(.0,.0,.011),.011,'Bronze',n=5)
        lamp0.box(.0,.0,.017,.054,.053,.084,'Lamp glass')
        lamp0.tube((.0,.0,.051),(.0,.0,.093),.051,'Gold leaf',.017,n=4)
    f.box(.338,.0,.477,.031,.348,.233,paint)
    f.box(-.048,.0,.641,.096,.137,.031,trim)


def carriages():
    f = market.child(z=-.046,name='Rynek • dorożki')
    dorozka(f.child(8.622,5.861,.0,53.138))
    dorozka(f.child(5.663,-3.532,.0,198.146),False)
    dorozka(f.child(-7.687,4.119,.0,42.118))


def bronze_figure(f, h, pose=0):
    bronze = 'Sculpture'
    f.tube((0.,0.,.029*h),(0.,0.,.611*h),.201*h,bronze,.126*h,n=8)
    f.tube((0.,0.,.463*h),(.0,.0,.834*h),.117*h,bronze,.154*h,n=8)
    f.tube((.0,.063*h,.781*h),(.06*h,.131*h,.221*h),.129*h,bronze,.176*h,n=6)
    f.lump(.0,-.014*h,.916*h,.097*h,.114*h,.119*h,bronze,n=7)
    f.lump(.0,.017*h,.967*h,.118*h,.117*h,.077*h,'Bronze',n=7)
    for s in (-1,1):
        raised = s==1 and pose==0 or s==-1 and pose==2
        wrist = ((.014 if raised else .181)*s*h,-.177*h,(.78 if raised else .464)*h)
        f.line([(.119*s*h,.0,.773*h),(.213*s*h,-.04*h,.589*h),wrist],
               .061*h,bronze,n=6)
        f.lump(*wrist,.044*h,.061*h,.054*h,'Bronze',n=5)
        for j in range(2):
            x = s*(.081+j*.097)*h
            f.tube((.418*x,-.096*h,.469*h),(x,-.141*h,.057*h),.021*h,bronze,.034*h,n=4)


def monument():
    f = market.child(5.166,1.173,-.041,60.,name='Rynek • poet')
    for i in range(4):
        w = 1.314-.124*i
        f.box(.0,.0,.049+.081*i,w,w,.083,'Restored stone')
    f.box(0.,0.,.298,1.031,1.044,.083,'Marble')
    f.box(0.,0.,.494,.681,.681,.319,'Porphyry')
    f.box(0.,0.,.631,.757,.757,.137,'Granite')
    f.box(0.,0.,.776,.526,.526,.317,'Porphyry')
    f.box(0.,0.,1.004,.373,.373,.413,'Restored stone')
    for j in range(4):
        face = spoke(f,.191,j*pi/2,.873)
        panel(face,0.,-.016,.189,.236,.196,'Bronze')
        for i in range(3):
            panel(face,0.,-.023,.14+.041*i,.126-.023*i,.016,'Gilt')
        bronze_figure(spoke(f,.357,j*pi/2,.341),.411,j)
    f.box(.0,.0,1.243,.533,.543,.093,'Marble')
    f.box(.0,.0,1.311,.427,.431,.078,'Granite')
    bronze_figure(f.child(z=1.341),.587)
    for i in range(8):
        p = spoke(f,.994,(i+.5)*pi/4)
        p.tube((0.,0.,0.),(0.,0.,.217),.039,'Cast iron',.026,n=6)
        p.lump(0.,.0,.229,.039,.037,.042,'Gilt',n=5)
    f.light('Poet uplight',(-.237,-1.11,.327),4.11,.411,'ffce87',(0.,0.,1.466))


def town_hall():
    f = market.child(-6.353,-3.67,-.051,name='Wieża Ratuszowa')
    f.box(0.,0.,.331,1.917,1.938,.686,'Restored stone')
    f.box(0.,0.,2.861,1.838,1.838,4.847,'Town hall brick')
    for z,w,h,mat in ((.581,2.016,.143,'Marble'),(1.519,1.916,.091,'Sandstone'),
                      (2.757,1.946,.131,'Gable stone'),(4.223,2.047,.146,'Gable stone'),
                      (4.363,2.134,.148,'Carved limestone'),(5.229,1.969,.116,'Sandstone'),
                      (5.374,2.196,.214,'Carved limestone')):
        f.box(.0,.0,z,w,w,h,mat)
    for i in range(4):
        face = spoke(f,.927,i*pi/2)
        for side in (-1,1):
            x = .851*side
            face.box(x,-.031,2.391,.193,.124,3.726,'Restored stone')
            for j in range(23):
                face.box(x-.043*side,-.041,.69+j*.149,.226 if j%2 else .137,
                         .129,.137,'Carved limestone' if j%3 else 'Sandstone')
            face.box(.671*side,-.016,3.446,.093,.084,1.366,'Gable stone')
            for j in range(3):
                u = side*(.347+.217*j)
                face.box(u,-.084,4.147,.134,.21,.264,'Sandstone')
            spire(face.child(x,-.081,4.322),.811,.131,'Gable stone',False)
        if i==1:
            for j in range(6):
                face.box(.0,-.357-.107*j,.626-.116*j,1.227,1.044,.116,'Marble')
            arch(face.child(z=.642),.694,.433,.346,.101,
                 'Gable stone','Oak',n=10,deep=True)
            face.box(.0,-.137,.337,1.276,.496,.673,'Restored stone')
        else:
            arch(face.child(z=.851),.134,.343,.117,.047,'Gable stone','Shadow',n=6)
        for s in (-1,1):
            p = face.child(.287*s,0.,1.791)
            arch(p,.166,.413,.157,.057,'Gable stone','Shadow',n=6)
        tracery(face.child(z=2.931),.954,.759,.388,panes[2:5],3,i in (0,1))
        clock(face.child(z=4.821),.349,False)
        for s in (-1,1):
            face.box(.724*s,-.054,4.812,.176,.256,.877,'Restored stone')
            face.box(.724*s,-.074,5.099,.214,.313,.081,'Gable stone')
        if i in (0,1):
            for z in (1.435,3.497,4.863):
                face.light('Clock light',(.0,-1.373,z-.871),9.57,.851,
                           'ffba75',(0.,0.,z+.114))
    cap = f.child(z=5.493)
    profile(cap,[(0.,1.539),(.124,1.48),(.207,1.167),(.421,.911)],
            'Patina',4,pi/4)
    lantern = cap.child(z=.286)
    profile(lantern,[(0.,.881),(.194,.897),(.269,.834),(.377,.781),
                     (.496,.671),(.573,.474),(.626,.413)],'Coppersmith',12)
    for i in range(8):
        p = spoke(lantern,.449,i*pi/4,.517)
        p.box(0.,0.,.323,.121,.129,.634,'Patina')
        p.box(0.,0.,.084,.203,.191,.104,'Copper rib')
        p.box(0.,0.,.571,.166,.177,.089,'Copper rib')
    lantern.tube((0.,0.,.586),(0.,0.,1.163),.283,'Bronze',n=8)
    profile(lantern,[(1.109,.496),(1.151,.581),(1.224,.603),(1.281,.451),
                     (1.466,.481),(1.563,.321),(1.691,.139),(1.789,.071)],
            'Patina',12)
    lantern.lump(.0,.0,1.829,.113,.106,.111,'Gold leaf',n=8)
    lantern.tube((.0,.0,1.819),(.0,.0,2.358),.031,'Bronze',.014,n=6)
    lantern.box(.0,.0,2.21,.313,.024,.051,'Gilt')
    lantern.prism([(.141,2.104),(.391,2.204),(.141,2.289)],-.013,.027,'Gilt')
    cap.light('Old Rathaus',(-.169,-1.817,.661),12.46,.71,'ffdfb4',(0.,0.,1.419))


def flower_box(f, width, rng):
    f.box(.0,-.056,.0,width,.141,.091,'Walnut')
    f.box(.0,-.104,.039,width+.044,.083,.023,'Cast iron')
    for i in (-1,0,1):
        x = width*.307*i
        f.lump(x,-.046,.084,.231*width,.071,.057,'Leaves',rng,n=5,bands=2)
        f.lump(x,-.106,.107,.047,.049,.039,
               'Geranium' if i else 'Rose pink',rng,n=5,bands=2)


def canopy(f, width, depth, cloth):
    n = max(5,round(width/.214))
    for i in range(n):
        x = width*(i/n-.5)
        y = x+width/n
        tone = cloth if i%2==0 else 'Silk'
        f.face([(x,0.,0.),(x,-depth,-.139),(y,-depth,-.139),(y,0.,0.)],tone)
        f.face([(x,-depth,-.139),(x,-depth,-.229),((x+y)*.5,-depth,-.273),
                (y,-depth,-.229),(y,-depth,-.139)],tone)
    for s in (-1,1):
        x = width*.49*s
        f.tube((x,.0,-.349),(x,-depth,-.153),.019,'Cast iron',n=4)


def kamienica(f, w, h, floors, rng, detail, street, ornate=False):
    """Painted façades, from the covered shop doors to the attic cornice."""
    n = max(3,round(w/(.527 if detail==2 else .646)))
    step = w/n
    pitch0 = h/floors
    style = rng.randint(0,3)
    if street:
        gates = max(2,round(w/.888))
        for j in range(gates):
            p = f.child(w*((j+.5)/gates-.5))
            opening = w*.683/gates
            arch(p,opening,.573*pitch0,.291*pitch0,.084,'Gable stone',
                 'Walnut' if j==0 else pane(rng,True),n=8,pointed=False)
            p.box(.0,-.029,.33*pitch0,.046,.047,.746*pitch0,'Oak')
            p.box(.0,-.064,.559*pitch0,opening,.031,.041,'Oak')
            if j==0:
                p.box(0.,-.101,.033,opening+.143,.241,.069,'Restored stone')
        if rng.random()<.761:
            shade = rng.choice(('Scarlet','Lemon','Pine cloth','Velvet','Azure','Ivory'))
            canopy(f.child(z=pitch0+.159),w*.883,.574,shade)
            f.light('Coffee house',(.0,-.426,.371),3.436,.314,'ffc371')
    for j in range(1 if street else 0,floors):
        high = (j+.491)*pitch0
        height = pitch0*(.68 if j==1 else .594)
        for i in range(n):
            x = step*(i-(n-1)*.5)
            opening = min(.264,step*.481)
            if detail:
                panel(f,x,-.011,high,opening+.086,height+.112,'Gable stone')
            panel(f,x,-.019,high,opening,height,pane(rng))
            if not detail:
                continue
            panel(f,x,-.031,high+.091,opening,.026,'Shutters')
            panel(f,x,-.034,high,.027,height,'Shutters')
            panel(f,x,-.041,high-.533*height,opening+.139,.039,'Carved limestone')
            if detail==1:
                continue
            bay = f.child(x,-.017,high)
            bay.box(.0,-.027,-height*.579,opening+.164,.149,.057,'Carved limestone')
            if style in (1,3):
                for s in (-1,1):
                    bay.box(s*(opening*.5+.079),-.016,.0,.079,.057,height+.088,'Shutters')
            else:
                bay.box(.0,-.036,height*.574,opening+.144,.123,.049,'Carved limestone')
                if j==1:
                    bay.prism([(-opening*.739,height*.559),(opening*.739,height*.559),
                               (.0,height*.56+.109)],-.076,.13,'Gable stone')
            if j and rng.random()<.273:
                flower_box(bay.child(z=-height*.454),opening+.161,rng)
        if detail>0 and j==1 and ornate:
            balcony = f.child(0.,-.091,pitch0+.06)
            length = w*.527
            balcony.box(0.,-.091,0.,length,.337,.09,'Restored stone')
            count = round(length/.091)
            for i in range(count+1):
                x = (i/count-.5)*length
                balcony.box(x,-.231,.149,.026,.031,.269,'Cast iron')
            balcony.box(0.,-.231,.277,length+.067,.067,.041,'Cast iron')
    if detail:
        # Let both string courses stand proud of the corner strips. The old
        # cornice also shared its top with the return around the whole house.
        f.box(0.,-.038,pitch0,w+.027,.114,.056,'Gable stone')
        f.box(0.,-.044,h-.137,w+.036,.107,.061,'Sandstone')
        for s in (-1,1):
            f.box(s*(w*.5-.071),-.026,h*.5,.131,.097,h,'Gable stone')
            if detail>1:
                for j in range(7):
                    f.box(s*(w*.5-.081),-.071,h*(j+.5)/7.,.154,.048,.141,'Carved limestone')


def volute_gable(f, w, rise, tone):
    # A pair of swept scrolls supporting a segmental pediment.
    a,h = w*.5,rise
    line = [(a,.0),(a,.173*h),(.81*a,.176*h),(.68*a,.247*h),
            (.48*a,.351*h),(.421*a,.573*h),(.376*a,.676*h),
            (.251*a,.716*h),(.207*a,.831*h),(.109*a,.941*h)]
    outline = line+[(0.,h)]+[(-x,z) for x,z in line[::-1]]
    f.prism(outline,.0,.187,tone)
    for s in (-1,1):
        points = [(s*x,-.02,z) for x,z in line[1:]]+[(.0,-.02,h)]
        for a0,b0 in zip(points,points[1:]):
            f.beam(a0,b0,.081,.134,'Carved limestone')
        for x,z in ((.713*a,.163*h),(.361*a,.563*h)):
            f.tube((s*x,.0,z),(s*x,-.073,z),.139,'Gable stone',n=9)
            f.tube((s*x,-.073,z),(s*x,-.104,z),.064,'Sandstone',n=8)
        acroterion(f.child(.933*a*s,.091,.156*h),.364,.236)
    for r,mat in ((.227,'Gable stone'),(.159,'Shutters')):
        f.tube((.0,-.013,h*.414),(.0,-.146+r*.231,h*.414),r,mat,n=14)
    f.box(.0,-.133,h*.414,.031,.037,.311,'Gable stone')
    f.box(.0,-.133,h*.414,.311,.034,.031,'Gable stone')


def dormer(f, r, mat, glass):
    # Seat the cheeks below the slope. A solid front behind the glazing
    # used to bake the colour of the entire reveal from inside the room.
    u = r*.588
    f.box(.0,.144,-.011,r*1.676,.331,.119,'Linen')
    f.box(.0,.144,.257,r*1.676,.331,.049,'Linen')
    for sign in (-1,1):
        f.box(sign*r*.712,.144,.14,r*.25,.331,.19,'Linen')
    panel(f,.0,-.012,.141,2*u,.188,glass)
    f.box(.0,-.032,.142,.023,.037,.19,'Shutters')
    f.box(.0,-.028,.039,2*u+.084,.091,.029,'Gable stone')
    f.prism([(-r,.274),(r,.274),(0.,.416)],-.054,.425,mat)


def skylight(f, x, depth, rise, glass):
    # Recess a glazed pane in a lead casing pitched to the south roof.
    pitch = rise/(.5*depth+.0685)
    d = -.289*depth
    p = f.child(x,d,rise+d*pitch)
    p.d = (f.d+pitch*f.z).normalized()
    p.z = p.x.cross(p.d)
    for s in (-1,1):
        p.box(s*.114,.0,.011,.036,.451,.059,'Basalt')
        p.box(.0,s*.207,.011,.193,.037,.059,'Basalt')
    p.box(.0,.0,.0,.193,.379,.052,glass)
    p.box(.0,.0,.031,.196,.019,.016,'Basalt')


def townhouse(f, w, depth, height, rng, detail, special=0, near=False, party=()):
    tones = ('Apricot','Straw','Linen','Rose','Mauve','Pistachio','White lime',
             'Ochre','Tarnished blue','Linen','Seafoam','Straw','White lime')
    tone = rng.choice(tones)
    roof_mat = rng.choice(('Slates','Red tile','Orange tile','Ash blue','Amber tile',
                           'Red tile','Brick tile','Dove tile','Orange tile'))
    floors = max(3,round(height/.706))
    f.box(0.,0.,height*.5-.059,w,depth,height+.119,tone)
    f.box(0.,0.,height-.031,w+.093,depth+.081,.091,'Gable stone')
    if detail:
        f.box(.0,.0,.124,w+.114,depth+.134,.297,'Restored stone')
        f.box(.0,.0,height-.126,w+.053,depth+.049,.051,'Sandstone')
    for i in range(4 if detail==2 else 2):
        p = spoke(f,.5*(w if i%2 else depth),i*pi/2)
        level = (2 if i==0 or i==2 else 1) if detail==2 else detail
        if near and i==0:
            level=max(level,1)
        if i in party or p.d.dot(xyz(0.,1.,0.))<-.1:
            p = unseen(p)
        kamienica(p,depth if i%2 else w,height,floors,rng,level,
                  street=detail==2 and i==0,ornate=detail==2 and special in (0,2))
    roof = f.child(z=height)
    length = min(w,depth)
    rise = min(.971,length*rng.uniform(.223,.379))
    run = (depth+.137)*.5
    if special in (1,2):
        hip(roof.child(turn=90.),depth+.081,w+.083,rise,roof_mat,.057)
        for s in (-1,1):
            p = roof.child(.0,s*depth*.509,0.,90.+s*90.)
            if special==1:
                volute_gable(p,w+.093,rise*1.363,tone)
            else:
                # One stepped façade. Seven overlapping boxes used to leave
                # vertical slivers of coincident paint on both exposed sides.
                steps = [(-.49*w,0.),(.49*w,0.)]
                for j in reversed(range(7)):
                    x = (j-3)*w*.14
                    h = rise*(1.166-abs(j-3)*.259)
                    steps.extend(((x+.07*w,h),(x-.07*w,h)))
                    p.box(x,.0,h,w*.157,.217,.068,'Gable stone')
                p.prism(steps,-.0685,.137,tone)
                for j in (-1,0,1):
                    p0 = p.child(.237*j,-.081,.114)
                    arch(p0,.113,.19,.074,.034,'Carved limestone','Shadow',n=6)
    elif special==3:
        roof.box(0.,0.,.043,w,depth,.087,'Ash blue')
        for side in (-1,1):
            p = roof.child(.0,depth*.493*side,0.,90.+90.*side)
            p.box(.0,.0,.147,w,.131,.313,tone)
            p.box(.0,.0,.317,w+.073,.179,.089,'Gable stone')
            for j in range(7):
                acroterion(p.child((j-3)*w*.151,.0,.356),.329,.171)
        hip(roof.child(z=.057),w*.914,depth*.873,rise*.573,roof_mat)
        rise *= .677
    else:
        inset = .314*length
        half = (w+.14)*.5
        hip(roof,2*half,2*run,rise,roof_mat,inset)
        if detail or near:
            roof.box(.0,.0,rise,2*(half-inset),.061,.064,roof_mat)
            for j in (-1,1):
                for s in (-1,1):
                    roof.tube((half*s,run*j,.0),((half-inset)*s,0.,rise),.027,roof_mat,n=5)
        if detail and rng.random()<.843:
            for j in (-1,1):
                p = roof.child(.0,.359*depth*j,rise*(1-.359*depth/run),90.+90.*j)
                for i in (-1,1):
                    dormer(p.child(i*w*.197),.218,roof_mat,pane(rng))
    for side in (-1,1):
        if not detail and side<0:
            continue
        x = (side*.293+rng.uniform(-.061,.031))*w
        d = rng.uniform(-.187,.187)*depth
        if not special:
            # Keep the flue and its cap behind the dormer cheeks.
            clearance = max(0.,.359*depth-.58)
            d = max(-clearance,min(clearance,d))
        z = rise*rng.uniform(.876,1.213)+.161
        roof.box(x,d,z*.5,.174,.247,z,'Linen' if detail else tone)
        if detail:
            roof.box(x,d,z,.236,.281,.063,'Gable stone')
            roof.box(x,d,z+.066,.131,.133,.096,'Basalt')
            if side>0 and detail==2:
                roof.box(x,d+.119,z+.067,.131,.133,.096,'Brick tile')
    if not detail:
        trim = Random(round(13271*w))
        if near:
            # From the south the first few streets are seen over their
            # roofs. Mix older hipped attics with glazed and gabled bays.
            shape=trim.randrange(7)
            if shape in (1,2,3):
                n=shape if w>2.55 else min(shape,2)
                for j in range(n):
                    attic=roof.child((j-(n-1)*.5)*.213*w,-depth*.363,rise*(1-.363*depth/run))
                    dormer(attic,.206 if n>1 else .272,roof_mat,pane(trim))
            elif shape in (4,5):
                for sign in (-1,1):
                    skylight(roof,sign*w*.183,depth,rise,pane(trim))
            elif shape==6:
                p=roof.child(0.,-.493*depth)
                p.prism([(-.296*w,-.036),(.296*w,-.036),(0.,rise*.939)],-.081,.269,tone)
                for sign in (-1,1):
                    p.beam((sign*.306*w,-.091,0.),(0.,-.091,rise*.973),.064,.093,'Gable stone')
                panel(p,.0,-.089,rise*.311,.231,rise*.38,pane(trim))
            roof.box(x,d,z,.243,.296,.068,'Gable stone')
        elif trim.random()<.561:
            roof.box(.0,.0,rise,max(.161,w-.597*length),.074,.073,roof_mat)
            for j in (-1,1):
                p = roof.child(j*.237*w,-depth*.371,rise*.279)
                p.box(0.,.127,.121,.267,.354,.274,'Linen')
                p.box(0.,.074,.269,.341,.469,.057,roof_mat)
                panel(p,.0,-.053,.147,.177,.189,pane(trim))
        if trim.random()<.681:
            f.box(.0,.0,height-.119,w+.056,depth+.061,.056,'Sandstone')
            roof.box(x,d,z+.057,.137,.117,.141,'Bronze')
        if trim.random()<.049:
            lantern_roof(roof.child(z=rise*.619),.429,'Linen','Patina')


def frontage():
    """Continuous fronts with cross streets at the corners and on the long axes."""
    rng = Random(1617)
    base = market.child(z=-.049,name='Rynek • kamienice')
    for x,d,yaw,span,count in (
            # Northern frontage breaks for the older church and parish square.
            (-10.217,13.742,.0,7.132,3),(11.728,13.742,.0,6.721,3),
            (-13.793,7.647,90.,10.213,4),(-13.793,-7.334,90.,10.378,4),
            (-9.031,-14.474,180.,8.183,3),(.017,-14.474,180.,6.779,3),
            (10.434,-14.474,180.,9.712,4),
            (16.109,7.533,-90.,10.619,4),(16.109,-7.416,-90.,10.114,4)):
        row = base.child(x,d,0.,yaw)
        if yaw==0. and x<0.:
            # One storey less in the way of Kleparz and the hills behind it.
            row.z = row.z*.87
        lens = [rng.uniform(.811,1.279) for _ in range(count)]
        cursor = -.5*span
        for j,r in enumerate(lens):
            w = span*r/sum(lens)
            depth = rng.uniform(2.691,3.417)
            h = rng.uniform(2.394,3.14)
            special = rng.choice((0,0,1,1,2,3))
            if d< -7. and yaw!=90.:
                h *= .721 if x>14. else .843
                special = rng.choice((0,0,3)) if x>14. else rng.choice((0,0,1,3))
            if yaw==0. and x>0.:
                h = rng.uniform(2.385,2.793)
            p = row.child(cursor+.5*w,depth*.5,0.)
            # Party walls disappear between the neighbours: 1 is on the right, 3 on the left.
            townhouse(p,w-.039,depth,h,rng,2,special,
                      party=[3]*(j>0)+[1]*(j<count-1))
            cursor += w


def ours(v, a, b):
    """The old town of this scene. Farther back, the smaller houses of the kit take over.

    v is the depth in the picture, a and b follow the grid of the streets. The view to the
    walls and the Florian Gate stays open behind the first houses of Floriańska.
    """
    return v<14.6 and not (-4.5<a<10.5 and b>23.5)


def side_streets():
    """Rows thin out at the nearest roof line. Each block leaves a narrow lane."""
    rng = Random(1526)
    for x,d,w,depth,h,special in ((-5.211,14.496,2.32,2.693,2.311,3),
                                  (5.813,15.237,3.879,2.723,2.677,1),
                                  (7.517,12.633,1.621,1.761,1.757,1)):
        p = market.child(x,d,-.059,name='St Mary’s Square')
        townhouse(p,w,depth,h,rng,2,special)
    yards,plots = [],[]
    plants = Random(1778)
    for j in range(38):
        d = -73.413+j*3.407
        x = -43.177+rng.uniform(-1.391,1.063)
        while x<67.:
            w = rng.uniform(2.114,3.291)
            depth = rng.uniform(2.343,2.929)
            a = x+w*.5
            b = d+rng.uniform(-.124,.134)
            lane = rng.random()<.184
            gap = rng.uniform(.761,1.793) if lane else rng.uniform(.083,.183)
            x += w+gap
            u,v = world(a,b)
            if v>21.922 or v< -68.219 or abs(u)>30.944+v*.144:
                continue
            if -19.062<a<21.409 and -19.473<b<19.824:
                continue
            # Recess the garden wall or back elevation into the lot. Keep
            # the street edge and the rhythm of the adjoining houses.
            if lane and rng.random()<.641:
                recess=min(.62,w-1.884)
                w-=recess
                a-=recess*.5
                yards.append((a+w*.5+(gap+recess)*.5,b))
            elif plants.random()<.19:
                depth-=.511
                b-=.2555
                yards.append((a,b+depth*.5+.589))
            plots.append((a,b,w*.5+.106,depth*.5+.106))
            close = -32.114<v<17.847 and abs(u)<22.11 or -59.<v<-32. and abs(u)<11.
            detail = int(close and rng.random()<.347)
            h = rng.uniform(1.737,2.919)
            if -19.<v<.0 and .0<u<5.971:
                h *= .711
            if -25.<v<-13. and -18.<u<9.:
                h *= .819
            if v>13.:
                h *= .789
            special = rng.choice((0,0,0,1,2,3)) if detail else 0
            name = 'Floriańska' if v>.0 else 'Grodzka' if abs(u)<15.44 else 'Old town'
            p = market.child(a,b,-.056,turn=rng.uniform(-1.536,1.688),name=name)
            townhouse(p if ours(v,a,b) else unseen(p),w,depth,h,rng,detail,special,
                      near=-61.<v<-19. and abs(u)<14.6+.086*v)
    return yards,plots


def opening(b, a, out, u, z, w, h, mat='iron', x=0., y=0.):
    """A pointed opening on the side a of a tower whose walls stand `out` from (x, y)."""
    outline = [(-w/2,0.),(w/2,0.),(w/2,.6*h),(.27*w,.86*h),(0.,h),(-.27*w,.86*h),(-w/2,.6*h)]
    b.face([(x+(u+p)*cos(a)+out*sin(a),y+(u+p)*sin(a)-out*cos(a),z+q) for p,q in outline],mat)


def city_walls():
    """What is left of the walls: the Carpenters' tower, the Florian Gate and the Haberdashers' tower."""
    b = city_parts()
    w,brick,tiles = 1.36,'bd7450','9c4f3b'
    for start,end in ((-5.6,-.6),(.6,6.4)):
        x,l = (start+end)/2,end-start
        b.block(x,0.,.42,l,.4,.84,'stone')
        b.block(x,0.,1.05,l,.36,.42,brick)
        frieze(b,x,0.,[(1.26,l,.74),(1.5,l,.03)],tiles)
        for i in range(round(l/.46)):
            u = start+(i+.5)*l/round(l/.46)
            b.face([(u+p,-.186,1.+q) for p,q in ((-.055,0.),(.055,0.),(.055,.17),(-.055,.17))],'iron')
    # Rough limestone, a brick gallery on corbels and the baroque helm of 1660.
    b.block(0.,0.,1.33,w,w,2.66,'stone')
    for z in (.93,1.83):
        b.block(0.,0.,z,1.06*w,1.06*w,.07,'sandstone')
    b.block(0.,0.,2.98,1.24*w,1.24*w,.6,brick)
    b.block(0.,0.,3.3,1.34*w,1.34*w,.08,'sandstone')
    for i in range(4):
        a = i*pi/2
        for j in range(6):
            u = (j-2.5)*.235*w
            b.block(u*cos(a)+.56*w*sin(a),u*sin(a)-.56*w*cos(a),2.6,.1*w,.1*w,.22,'sandstone')
        for j in (-1,0,1):
            opening(b,a,.623*w,j*.36*w,2.8,.13*w,.32)
        opening(b,a,.503*w,0.,2.02,.15*w,.36)
        opening(b,a,.503*w,0.,1.16,.13*w,.3)
        opening(b,a,.504*w,0.,0.,.62*w,.92,'sandstone')
        opening(b,a,.508*w,0.,0.,.48*w,.8)
    lathe(b,0.,0.,[(3.34,.96*w),(3.44,.9*w),(3.6,.66*w),(3.8,.42*w),(3.96,.27*w)],'slate',4,pi/4)
    lathe(b,0.,0.,[(3.96,.2*w),(4.2,.2*w)],'cream',8,pi/8)
    lathe(b,0.,0.,[(4.2,.28*w),(4.29,.2*w),(4.42,.08*w),(4.82,.012*w)],'slate',8,pi/8)
    for x,sides,r in ((-2.2,8,.5),(5.9,14,.48)):
        lathe(b,x,0.,[(0.,1.1*r),(1.05,r)],'stone',sides,pi/sides)
        lathe(b,x,0.,[(1.05,r),(1.95,r),(2.08,1.18*r),(2.42,1.18*r)],brick,sides,pi/sides)
        lathe(b,x,0.,[(2.4,1.32*r),(3.22,.02)],tiles,sides,pi/sides)
        for i in range(8):
            opening(b,i*pi/4,1.17*r,0.,2.12,.11,.22,x=x)
            if i%2==0:
                opening(b,i*pi/4,r,0.,1.36,.1,.28,x=x)
    return b


def barbican():
    """The round brick fortress in front of the gate, with seven turrets above its gallery."""
    b = city_parts()
    r,brick,tiles = 1.92,'c27a54','9c4f3b'
    lathe(b,0.,0.,[(0.,1.05*r),(.3,r),(1.36,r),(1.56,1.09*r),(2.02,1.09*r)],brick,32,caps=False)
    lathe(b,0.,0.,[(1.34,1.012*r),(1.41,1.03*r),(1.48,1.03*r)],'sandstone',32,caps=False)
    # The gallery roof slopes to both sides. The courtyard shows its brick wall over the rim.
    lathe(b,0.,0.,[(1.99,1.17*r),(2.34,.93*r),(2.06,.7*r)],tiles,32,caps=False)
    n = 24
    yard = [[(.74*r*cos(-i*2*pi/n),.74*r*sin(-i*2*pi/n),z) for i in range(n)] for z in (.1,2.1)]
    rings(b,yard,'a8664a',False)
    lathe(b,0.,0.,[(.02,.76*r),(.1,.02)],'sandstone',n,caps=False)
    for i in range(30):
        a = i*2*pi/30
        opening(b,a,1.091*r,0.,1.66,.1,.22)
        if i%2:
            opening(b,a,1.002*r,0.,.86,.085,.2)
        else:
            opening(b,a,1.016*r,0.,.44,.085,.18)
    for k in range(7):
        a = (k+.32)*2*pi/7
        x,y = .97*r*sin(a),-.97*r*cos(a)
        sides = 6 if k%2 else 10
        lathe(b,x,y,[(1.9,.2),(2.24,.23),(2.86,.23),(2.86,.27),(2.93,.27)],brick,sides)
        lathe(b,x,y,[(2.93,.31),(3.05,.2),(3.4,.1),(4.2,.012)],'7f9f8d',sides)
        for i in range(4):
            opening(b,i*pi/2+a,.216,0.,2.42,.1,.28,x=x,y=y)
    # The gatehouse towards the Florian Gate, wider and taller than the ring behind it.
    w,y = 1.16*r,-1.02*r
    b.block(0.,y,.86,w,.9*r,1.72,brick)
    b.block(0.,y,2.03,1.1*w,1.02*r,.66,brick)
    for i in range(9):
        b.block((i-4)*.122*w,y-.48*r,1.63,.05*w,.09*r,.2,'sandstone')
    frieze(b,0.,y,[(2.34,1.2*w,1.14*r),(2.92,.8*w,.04)],tiles)
    front = -y+.45*r
    for i in range(6):
        opening(b,0.,-y+.51*r+.006,(i-2.5)*.17*w,1.86,.07*w,.34)
    opening(b,0.,front+.004,0.,0.,.42*w,1.16,'sandstone')
    opening(b,0.,front+.008,0.,0.,.33*w,1.02)
    for u in (-.36*w,.36*w):
        opening(b,0.,front+.006,u,.8,.05*w,.42)
    return b


def theatre():
    """The Słowacki Theatre, a Beaux-Arts opera house with a patinated cupola."""
    b = city_parts()
    b.block(0.,.3,.8,3.1,4.4,1.6,'cream')
    b.block(0.,.3,1.62,3.24,4.54,.1,'stone')
    b.block(0.,1.4,1.4,2.3,1.9,2.8,'cream')
    frieze(b,0.,1.4,[(2.8,2.42,2.02),(3.3,1.7,.1)],'copper')
    # Foyer with coupled columns between two domed pavilions.
    b.block(0.,-2.2,.95,2.,.7,1.9,'sandstone')
    b.block(0.,-2.2,1.94,2.14,.84,.12,'stone')
    for i in range(3):
        opening(b,0.,2.556,(i-1)*.58,.74,.3,.86,'honey')
        opening(b,0.,2.556,(i-1)*.58,.02,.28,.5,'smoke')
    for i in range(4):
        b.vertical((i-1.5)*.58,-2.62,.7,1.86,.05,'white',n=6)
    for s in (-1,1):
        b.block(s*1.32,-2.1,.98,.78,.94,1.96,'cream')
        b.block(s*1.32,-2.1,1.98,.88,1.04,.1,'stone')
        lathe(b,s*1.32,-2.1,[(2.02,.56),(2.2,.52),(2.38,.36),(2.48,.2),(2.62,.17),(2.8,.02)],'copper',8,pi/8)
        opening(b,0.,2.574,s*1.32,.8,.3,.7,'smoke')
        for z in (.2,.86):
            for i in range(5):
                opening(b,s*pi/2,1.556,(i-1.6)*.72*s,z,.24,.46,'smoke')
    # The auditorium.
    lathe(b,0.,-.75,[(1.66,1.44),(1.95,1.36),(2.35,1.02),(2.6,.5),(2.62,.3)],'copper',4,pi/4)
    lathe(b,0.,-.75,[(2.6,.24),(2.86,.24),(2.98,.14),(3.2,.02)],'stone',8)
    for x,y in ((-.5,-2.5),(.5,-2.5),(0.,-2.52)):
        lathe(b,x,y,[(2.,.1),(2.3,.05),(2.42,.01)],'bronze',5)
    return b


def hamlets(hills, groups, rng):
    """Farmhouses along the lanes between the fields, with a few lit windows."""
    b = city_parts()
    for u,t,count in groups:
        for _ in range(count):
            x,d,z = hills.slope(u+rng.gauss(0.,.55),max(.03,t+rng.gauss(0.,.035)))
            w,h = rng.uniform(.24,.4),rng.uniform(.16,.24)
            b.block(x,d,z+.3*h,w,.7*w,1.4*h,rng.choice(('white','cream','white')))
            frieze(b,x,d,[(z+h,1.12*w,.86*w),(z+h+.42*w,1.12*w,.02)],rng.choice(('9c4f3b','8a4636','6d6460')))
            if rng.random()<.6:
                b.block(x+rng.uniform(-.2,.2)*w,d-.36*w,z+.5*h,.2*w,.02,.42*h,'opal')
    return b


def horizon():
    """The camera looks north along the Royal Road, from the Florian Gate and the Barbican over
    Kleparz to the estates of Krowodrza and the limestone uplands with their castles. Wawel, the
    mounds and the Tatras lie behind the viewer."""
    group('10  •  Kraków po Jurę')
    axis = radians(turn)
    town = bd.City('Kleparz',1257,start=12.6,near=22.,far=104.,level=-.03,top=.4125,turn=axis,
                   cell=(9.4,8.),storey=.62,pitch=.45,shrink=.35,haze=(.05,.54),paint=58.)
    town.put(city_walls(),7.2,22.7,axis,name='Brama Floriańska',haze=.04,flood=.26,clear=.6)
    town.put(barbican(),9.6,29.7,axis,name='Barbakan',haze=.07,flood=.26,clear=.5)
    # Lawns in front of the Barbican. Nothing may grow into the view of it.
    town.reserve(8.7,26.2,8.6,3.4,axis)
    town.put(theatre(),20.6,24.4,axis,name='Teatr Słowackiego',haze=.05,flood=.34)
    town.put(bd.church(3.7,1,wall='redbrick',head='pyramid',cap='slate',slim=.8,clock=False,storeys=2),
             -6.6,27.6,.62,name='Święty Marek',flood=.3)
    def skyline(u, top, parts, angle=.4, **look):
        town.put(parts,*town.spot(u,top),angle,**look)
    skyline(9.7,.4355,bd.church(4.7,2,wall='white',head='helm',clock=False),axis,name='Święty Florian',flood=.34)
    skyline(-13.2,.4345,bd.church(3.7,1,wall='cream',head='tent',cap='copper'),.7,name='Święty Szczepan',flood=.3)
    skyline(18.4,.4275,bd.skyscraper(4.9,1.4,1.,style='glass',crown='notch',pitch=.15,storey=.17),axis,name='Unity Centre')
    skyline(-18.6,.4275,bd.skyscraper(2.5,1.8,.7,style='slab',tone='b9bfc0',pitch=.14,storey=.17),.5,name='Biprostal')
    # The white estates of the north line up under the hills, clear of the towers of the church.
    blocks = Random(1965)
    for i in range(24):
        u = -20.6+.92*i if i<14 else 9.6+1.08*(i-14)
        h = blocks.uniform(1.9,2.7)
        skyline(u+blocks.uniform(-.2,.2),blocks.uniform(.4165,.4205),
                bd.skyscraper(h,blocks.choice((1.1,1.6,2.1,2.8)),.55,style='slab',pitch=.14,storey=.13,podium=False,
                              tone=blocks.choice(('efeae0','e6dccb','f3eee4','dfe0dc','ead3c0'))),
                axis+blocks.choice((0.,.35,-.3)),name=f'Osiedle {i+1}')
    town.avenue([world(37.*sin(t),42.*cos(t)) for t in (-1.35,-1.,-.7,-.4,-.1,.2,.5,.8,1.1)],1.4)
    rng = Random(966)
    def kinds(x, d):
        a,b = grid(x,d)
        ring = hypot(a/30.,b/34.)
        u = x*town.lens.scale(d)
        if ring<.84:
            return 'old'
        if ring<1.12 or ring<1.32 and -9.<a<9.:
            return 'park'
        if d<56.:
            return rng.choice(('quarter','quarter','old','quarter','park'))
        if d<76.:
            return rng.choice(('quarter','villas','quarter','park','villas'))
        if d<90.:
            # The estates of Krowodrza and Azory keep clear of the towers of the church.
            return rng.choice(('villas','park','villas') if -5.<u<8. else ('estate','villas','park','estate'))
        return rng.choice(('field','copse','field','villas'))
    def where(x, d):
        a,b = grid(x,d)
        return not (-19.6<a<21.6 and b<20.4 or -6.<a<10.5 and b<29.)
    town.fill(kinds=kinds,where=where,leafy=.93,lit=.42,lamps=3,apron=.5,slabs=(3,4,4,5),floors=(3,3,4,4),
              walls=('efdcb6','e6c79a','dcae8a','ece3d2','cfc4b2','d9b9a4','f0e8da'),
              roofs=('ab5a40','8f4b3a','b87252','6f655f','7d7f84','9a5a46'),
              crops=('8a9a54','c9b46a','a9a85a','6f8a4c','d6c48a'))
    town.stats()
    # The plateau towards Częstochowa, the wooded valleys of the Jura and the loess fields.
    bd.mountains('Wyżyna Olkuska',[(-34,2.),(-24,2.3),(-16,2.05),(-10.5,2.3),(-5.5,1.75),(-2.5,1.05),(.5,.76),(3.5,.96),
                 (6.5,1.7),(10,2.15),(15,1.85),(21,2.2),(34,1.9)],d=196.,foot=.411,haze=.58,sky=.16,rugged=.3,soft=True,
                 treeline=1.4,seed=8)
    jura = bd.hills('Dolina Prądnika',[(-34,1.45),(-26,1.6),(-20.4,1.85),(-17,1.5),(-14.,1.3),(-10.5,1.4),(-6.9,1.85),
                    (-4.6,1.3),(-2.5,.8),(0,.55),(2.5,.56),(4.5,.78),(8,1.3),(11.5,1.6),(15,1.25),(20,1.5),(26,1.35),(34,1.1)],
                    d=160.,foot=.4113,haze=.32,sky=.11,rugged=.6,seed=5,treeline=.98,mist=.3,rock=('e2dac9','bdb2a0'))
    near = bd.hills('Zielonki',[(-34,1.),(-27,1.15),(-21,.95),(-16,1.2),(-11,.9),(-7.5,.95),(-4,.78),(-1,.48),(3,.44),(6.5,.72),
                    (10,1.05),(14,.85),(19,1.15),(24,.95),(34,.8)],d=128.,foot=.4117,haze=.17,sky=.07,seed=3,
                    woods=('4f6a3c','b3a766'),canopy=.05)
    def ridge(crest, u, parts, name, haze, angle=0., lift=0., **look):
        x,d,z = crest.crest(u)
        bd.put(parts,name,x,d-.1,z+lift,angle,haze=haze,paint=True,**look)
    ridge(jura,-6.9,bd.castle(2.7,2.5,rock=1.4,wall='white',roof='redtile'),'Korzkiew',.24,.3,-.95,flood=.24)
    ridge(jura,-20.,bd.castle(2.6,3.2,rock=1.3,wall='white',roof='redtile',style='palace'),'Pieskowa Skała',.24,-.2,-.95,flood=.24)
    ridge(near,-3.7,bd.church(1.7,1,wall='white',head='onion',storeys=2),'Zielonki • kościół',.18,.7,flood=.3)
    bd.put(hamlets(near,((-24.,.12,8),(-18.4,.08,9),(-13.2,.1,8),(-8.6,.1,8),(-3.2,.08,7),(5.4,.1,6),(8.9,.12,8),
                         (13.1,.09,9),(17.6,.13,8),(22.4,.08,8)),Random(1331)),'Zielonki • zagrody',0,0,0,haze=.16,paint=True)


def lantern_roof(f, r, stone, copper):
    """An octagonal bell cot emerging from a ridge vent."""
    profile(f,[(.0,r),(.64*r,.939*r),(.71*r,1.094*r),(.82*r,1.093*r),
               (1.317*r,.41*r)],stone,8,pi/8)
    for i in range(8):
        p = spoke(f,r*.93,i*pi/4,.087*r)
        arch(p,.316*r,.376*r,.146*r,.044,stone,'Shadow',n=6,pointed=False)
    profile(f,[(.84*r,1.161*r),(1.053*r,1.019*r),(1.267*r,r*.81),
               (1.497*r,r*.41),(1.647*r,r*.39)],copper,12)
    f.tube((0.,0.,1.614*r),(0.,0.,2.284*r),.26*r,'Bronze',n=8)
    for i in range(6):
        p = spoke(f,.341*r,i*pi/3,1.618*r)
        p.tube((.0,.0,.0),(.0,.0,.691*r),.036*r,'Copper rib',n=4)
    profile(f,[(2.233*r,.448*r),(2.346*r,.453*r),(2.619*r,.239*r),(3.181*r,.028*r)],
            copper,8)
    f.lump(0.,0.,3.153*r,.093*r,.087*r,.117*r,'Gilt',n=6)


def adalbert():
    """Tucked into the corner of the market, the small white-domed chapel."""
    f = market.child(11.584,-7.714,-.047,49.261,name='Święty Wojciech')
    f.box(.0,.0,.562,1.674,1.698,1.164,'White lime')
    f.box(.0,.0,.189,1.753,1.781,.394,'Restored stone')
    f.box(.0,.0,1.11,1.831,1.861,.131,'Carved limestone')
    for i in range(4):
        p = spoke(f,.862,i*pi/2)
        if i==0:
            arch(p,.421,.616,.161,.076,'Sandstone','Walnut',pointed=False,deep=True)
            for j in range(3):
                p.box(.0,-.097-.061*j,.137-.051*j,.667,.48,.067,'Gable stone')
        else:
            for s in (-1,1):
                q = p.child(s*.337,.0,.547)
                arch(q,.174,.296,.119,.056,'Gable stone',panes[4],pointed=False)
                q.box(.0,-.057,.173,.027,.053,.357,'Cast iron')
        for s in (-1,1):
            p.box(s*.736,.0,.711,.121,.133,.714,'Gable stone')
    apse = f.child(.0,1.153)
    apse.box(.0,.0,.439,1.127,1.036,.884,'Linen')
    hip(apse.child(z=.884,turn=90.),1.182,1.317,.477,'Coppersmith')
    profile(f,[(1.121,1.231),(1.233,1.011),(1.257,.847)],'Patina',4,pi/4)
    levels = [(1.131,.889),(1.276,.892),(1.419,.871),(1.639,.791),
              (1.786,.694),(1.914,.561),(2.017,.367),(2.081,.207)]
    profile(f,levels,'Coppersmith',24)
    for j in range(8):
        points = [radial(r+.017,j*pi/4,z) for z,r in levels]
        f.line(points,.017,'Copper rib',n=5)
    lantern_roof(f.child(z=2.033),.203,'Patina','Coppersmith')
    f.box(.0,.0,2.701,.031,.026,.297,'Bronze')
    f.box(.0,.0,2.764,.168,.026,.023,'Gold leaf')
    f.light('Chapel lantern',(-.116,-1.466,.489),5.757,.663,'ffd381',(0.,0.,1.677))


def linden(f, h, r, rng, close=False, shown=True):
    """Split limbs support a loose crown over the paved square."""
    if shown:
        crown = f.child(name='Crown clusters • lindens')
    else:
        f = crown = unseen(f)
    lean = (rng.uniform(-.173,.176),rng.uniform(-.114,.137),h*.612)
    fork = (lean[0]*.811,lean[1]*.811,h*.427)
    f.tube((.0,.0,-.136),fork,h*.034,'Oak',h*.024,n=6)
    crown.tube(fork,lean,h*.024,'Oak',h*.017,n=6)
    count = 13 if close else 7
    summer = rng.choice((0,0,1,1,2))
    start = rng.random()*2.*pi
    for i in range(count):
        t = (i+.5)/count
        a = start+i*2.399
        radius = rng.uniform(.493,.819)*r*(1.-.637*t)
        x = lean[0]+radius*cos(a)
        d = lean[1]+radius*sin(a)
        z = h*(.531+.411*t)+rng.uniform(-.059,.069)
        size = rng.uniform(.427,.717)*r*(1.-.237*t)
        if t<.597:
            crown.tube(fork,(x,d,z),.021*h,'Oak',.009*h,n=5)
        tone = min(6,summer+int(2.781*t)+rng.randint(0,2))
        mat = 'Linden leaf %d'%tone
        crown.spray(x,d,z,size,.863*size,1.034*size,mat,rng,close=close)
        if close:
            for j in range(10):
                q = a+j*2.393
                p = (x+size*.723*cos(q),d+size*.697*sin(q),z+rng.uniform(-.11,.11))
                leaf(crown,p,rng.uniform(.103,.17),.049,q,rng.uniform(-.143,.083),mat)


def gardens(yards,plots):
    rng = Random(1893)
    f = market.child(z=-.051,name='Rynek • branches')
    def tree_in_gap(x,d,h,limit):
        # Fit each irregular crown inside the free radius measured from
        # the projecting eaves of this block and its neighbours.
        room=min(hypot(max(0.,abs(a-x)-w),max(0.,abs(b-d)-depth))
                 for a,b,w,depth in plots)
        r=min(limit,.695*room)
        if r>.311:
            linden(f.child(x,d),h,r,rng,shown=ours(world(x,d)[1],x,d))
    for x,d in yards:
        u,v = world(x,d)
        h = rng.uniform(2.413,3.777)
        if v<.0 and v>-24. and abs(u)<12.:
            h *= .721
        tree_in_gap(x,d,h,rng.uniform(.649,1.19))
    for x,d,h,r in ((-5.819,11.334,2.387,.811),(-4.316,11.776,1.931,.694),
                    (-3.718,12.982,2.746,.864),(7.966,10.117,1.626,.563),
                    (10.668,11.389,2.041,.716),(11.856,11.133,1.671,.504),
                    (13.682,7.727,2.157,.711),(14.171,6.713,1.783,.534),
                    (12.621,-4.131,1.873,.593),(10.033,-8.697,1.941,.694),
                    (11.617,-10.069,2.318,.819),(13.669,-8.913,1.677,.556),
                    (2.316,-11.86,1.889,.638),(-2.078,-11.951,2.014,.643),
                    (-10.984,-7.331,1.817,.659),(-11.449,-5.041,2.271,.627),
                    (-10.721,7.391,1.971,.62),(-8.486,9.831,1.686,.531)):
        tree = f.child(x,d)
        tree.box(.0,.0,.069,.613,.611,.116,'Restored stone')
        paver(tree,.0,.0,.136,.459,.467,'Oak')
        linden(tree,h,r,rng,True)
    for lane in ((-9.348,17.83,-.386,.041,16),(4.193,18.329,.769,.094,18),
                 (-17.398,9.881,.0,-1.361,18),(19.691,13.723,.017,-.813,7),
                 (-10.611,-18.378,1.396,.012,17),(15.983,-17.179,1.217,-.023,17)):
        x,d,dx,dy,count = lane
        for j in range(count):
            a,b = x+j*dx,d+j*dy
            u,v = world(a,b)
            if v>23. or v< -36.:
                continue
            h = rng.uniform(2.217,3.431)
            tree_in_gap(a,b,h,rng.uniform(.683,1.131))


def street_light(f, twin, active):
    h = .837 if twin else .754
    profile(f,[(0.,.083),(.084,.079),(.097,.061),(.199,.054),(.241,.037),
               (.694,.023),(.727,.046),(h,.029)],'Cast iron',8)
    for j in ((-1,1) if twin else (0,)):
        if twin:
            f.line([(.0,.0,.564),(.13*j,0.,.624),(.164*j,.0,.758),(.164*j,.0,h)],
                   .017,'Cast iron',n=5)
        head = f.child(.164*j,0.,h)
        head.tube((0.,0.,-.073),(0.,0.,.0),.024,'Gold leaf',.044,n=6)
        head.lump(0.,0.,.063,.064,.064,.084,'Lamp glass',n=7,bands=4)
        head.tube((0.,0.,.123),(0.,0.,.186),.073,'Cast iron',.017,n=6)
        head.lump(0.,0.,.19,.016,.016,.029,'Gold leaf',n=5,bands=2)
    if active:
        f.light('Gaslight',(0.,-.081,h-.066),8.76 if twin else 6.827,.241,'ffbc68')


def parasol(f, cloth, r, detail=True):
    h = .518+.139*r
    f.tube((.0,.0,.0),(.0,.0,h+.167),.017,'Walnut',.011,n=6)
    f.tube((.0,.0,.0),(.0,.0,.076),.116,'Restored stone',.087,n=7)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        c = (a+b)*.5
        sail = 'Silk' if i%2 and cloth=='Velvet' else cloth
        tip = (0.,0.,h+.157)
        p,q = radial(r,a,h),radial(r,b,h)
        m = radial(.931*r,c,h+.024)
        f.face([tip,p,m,q],sail)
        f.face([p,radial(r,a,h-.064),radial(.941*r,c,h-.09),radial(r,b,h-.064),q,m],sail)
        if detail and i%2:
            f.tube((0.,0.,h-.124),p,.007,'Gable stone',n=4)
    f.lump(0.,0.,h+.167,.026,.026,.029,'Gilt',n=6)
    f.tube((0.,0.,.144),(0.,0.,.172),.149,'Pearl',n=8)
    for i in range(3):
        seat = spoke(f,.263,i*2.*pi/3)
        seat.tube((0.,0.,.0),(0.,0.,.107),.023,'Cast iron',n=4)
        seat.box(0.,0.,.107,.141,.141,.019,'Walnut')
        seat.box(0.,-.067,.161,.139,.019,.131,'Walnut')


def cart(f, rng, flowers=False):
    w = .744 if flowers else .617
    tone = 'Pine cloth' if flowers else 'Azure'
    f.box(.0,.0,.14,w,.354,.259,tone)
    f.box(.0,.0,.264,w+.057,.386,.047,'Ivory')
    for j in (-1,1):
        f.tube((.263*j,.0,.274),(.263*j,.0,.679),.019,'Walnut',n=5)
        f.tube((.217*j,-.191,.077),(.217*j,-.214,.077),.079,'Enamel',n=8)
        f.tube((.217*j,-.211,.077),(.217*j,-.219,.077),.059,'Gilt',n=7)
    hip(f.child(z=.597),w+.127,.607,.137,tone)
    for j in range(7):
        x = (j-3)*(w+.127)/7
        panel(f,x,-.304,.557,(w+.127)/7,.097,tone if j%2 else 'Silk')
    if flowers:
        for j in range(5):
            x = (j-2)*.14
            f.tube((x,-.099,.273),(x,-.099,.383),.041,'Brick tile',.066,n=6)
            f.lump(x,-.099,.394,.079,.074,.079,'Leaves',rng,n=6)
            shade = rng.choice(('Rose pink','Geranium','Scarlet','Lemon','Ivory','Lilac'))
            for k in range(4):
                f.lump(x+rng.uniform(-.046,.049),-.124+rng.uniform(-.061,.063),
                       rng.uniform(.41,.496),.037,.041,.032,shade,rng,n=5,bands=2)
    else:
        # Little rings of obwarzanek bread stacked in the blue pushcart.
        for j in range(4):
            x = (j-1.5)*.137
            f.tube((x,-.097,.288),(x,-.097,.477),.009,'Walnut',n=4)
            for k in range(2+j%2):
                z = .302+.047*k
                f.tube((x,-.097,z),(x,-.097,z+.043),.063,'Amber tile',.057,n=7)


def person(f, rng, small=False):
    h = rng.uniform(.214,.272)*(.739 if small else 1.)
    coat = rng.choice(('Navy','Scarlet','Lemon','Mauve','Wool','Ivory','Navy',
                       'Pearl','Azure','Pine cloth','Velvet','Lilac','Seafoam','Apricot'))
    shoe = rng.choice(('Navy','Cast iron','Wool','Bronze'))
    hair = rng.choice(('Bronze','Walnut','Enamel','Wool','Linen'))
    walk = rng.uniform(-.061,.149)
    for s in (-1,1):
        f.tube((.082*s*h,walk*s*h,.006),(.063*s*h,0.,.499*h),h*.061,shoe,n=4)
        f.tube((.133*s*h,.0,.746*h),(.173*s*h,-.711*walk*s*h,.473*h),.046*h,coat,n=4)
    f.tube((.0,.0,.393*h),(.0,.0,.78*h),.154*h,coat,.124*h,n=6)
    f.lump(.0,-.016*h,.869*h,.111*h,.119*h,.143*h,'Carnation',n=6)
    f.lump(.0,.011*h,.927*h,.129*h,.146*h,.114*h,hair,n=6,bands=2)
    if rng.random()<.271:
        f.tube((.0,.0,.937*h),(.0,.0,1.049*h),.214*h,
               rng.choice(('Ivory','Cast iron','Scarlet')),.113*h,n=6)
    if not small and rng.random()<.177:
        f.box(.201*h,.0,.331*h,.159*h,.271*h,.341*h,rng.choice(('Linen','Lemon','Lilac')))


def krakowiak(f, cloth, skirt):
    """Turning partners. The skirts flare outwards, the men wear red caps."""
    for s in (-1,1):
        f.tube((.044*s,.036*s,.014),(.02*s,0.,.138),.017,'Navy' if skirt else 'Pearl',.02,n=5)
        f.tube((.029*s,0.,.207),(.109*s,-.036,.222+.022*s),.019,'Silk',.011,n=5)
    if skirt:
        f.tube((0.,.0,.058),(.0,.014,.144),.107,cloth,.038,n=9)
        f.tube((0.,.0,.044),(.0,.0,.058),.109,'Silk',.107,n=9)
        f.tube((0.,.0,.142),(.0,.0,.221),.038,'Pine cloth',.048,n=7)
    else:
        f.tube((0.,.0,.092),(.0,.0,.216),.061,'Navy',.049,n=7)
        f.tube((0.,.0,.136),(.0,.0,.159),.062,'Scarlet',.06,n=7)
    f.lump(.0,.0,.258,.036,.033,.044,'Carnation',n=6,bands=3)
    f.tube((0.,.0,.271),(.0,.0,.323),.049,'Scarlet' if not skirt else cloth,.024,n=7)
    if not skirt:
        f.tube((.033,0.,.286),(.079,.0,.398),.008,'Pine cloth',.016,n=4)


def folk_fair():
    """An open dance floor and embroidered awnings at the summer craft fair."""
    surface('Maple boards','cd8c52',.55,texture=('b96e42',(6.,1.2,2.),.007))
    f = market.child(z=-.042,name='Rynek • targi sztuki ludowej')
    rng = Random(472)
    circle = f.child(8.61,1.52)
    circle.tube((.0,.0,-.01),(.0,.0,.066),1.37,'Walnut',n=16)
    circle.tube((.0,.0,.066),(.0,.0,.089),1.39,'Maple boards',n=16)
    for i in range(8):
        a = 2*pi*i/8+.17
        circle.face([(r*cos(a+t),r*sin(a+t),.096) for r,t in
                     ((.19,0.),(.56,-.225),(1.21,0.),(.56,.225))],'Scarlet' if i%2 else 'Ivory')
        pair = circle.child(cos(a),sin(a),.09,45*i+8.)
        krakowiak(pair.child(.094,.11,.0,-27.),('Scarlet','Azure','Lemon','Geranium')[i%4],True)
        krakowiak(pair.child(-.071,-.144,.0,149.),'Navy',False)
        # The band on the front of the dais is broken at each angle.
        for k in (0,1):
            r = 2*pi*(i*2+k+.5)/16
            rail = circle.child(1.358*cos(r),1.358*sin(r),.044,r*180/pi+90)
            rail.box(.0,.0,.0,.516,.024,.044,'Scarlet' if k else 'Ivory')
    for i in range(3):
        a = 2*pi*i/3
        p = circle.child(.279*cos(a),.279*sin(a),.09,120*i+90.)
        person(p,rng)
        p.lump(.0,-.053,.164,.086,.031,.056,'Lemon' if i else 'Velvet',n=7,bands=3)
        p.tube((.06,-.063,.17),(.161,-.06,.229),.011,'Bronze',n=5)

    # The west side stays open for the carriages. Hang a warm light below
    # each painted roof, leaving gaps between the stalls for the footpaths.
    for i,(x,d,a) in enumerate(((11.28,1.93,-90.),(11.28,.57,-90.),(11.28,-.79,-90.),
                                (11.28,-2.15,-90.),(11.28,-3.51,-90.),(6.42,-6.5,180.),(7.78,-6.5,180.))):
        q = f.child(x,d,0.,a)
        tone = ('Scarlet','Pine cloth','Azure','Lemon')[i%4]
        for s in (-1,1):
            for t in (-1,1):
                q.box(.51*s,.35*t,.319,.033,.035,.652,'Walnut')
        q.box(.0,-.295,.085,1.03,.127,.15,tone)
        q.box(.0,-.295,.166,1.105,.208,.039,'Oak')
        for j in range(5):
            u = (j-2)*.228
            colour = 'Silk' if j%2 else tone
            for s in (-1,1):
                q.face([(u-.114,0.,.856),(u+.114,0.,.856),(u+.114,s*.478,.607),(u-.114,s*.478,.607)][::s],colour)
            q.face([(u-.114,-.478,.607),(u,-.478,.484),(u+.114,-.478,.607)],colour)
            q.lump(u,-.274,.238,.061,.055,.072,('Ivory','Lemon','Geranium','Azure','Silk')[j],n=6,bands=2)
            q.lump(u,-.481,.57,.018,.023,.021,'Lamp glass',n=5,bands=2)
        q.light('Targi',(.0,-.553,.451),3.8,.087,'ffb76d')
        person(q.child(.08,.061,0.,6.),rng)
    for i in range(20):
        a = .1+i*.297
        r = rng.uniform(1.52,1.711)
        person(circle.child(r*cos(a),r*sin(a),.0,a*180./pi-90.),rng,i%4 == 1)
    for i in range(3):
        a = 2*pi*i/3+.34
        post = circle.child(1.82*cos(a),1.82*sin(a))
        post.tube((.0,.0,.0),(.0,.0,1.11),.031,'Pine cloth',.021,n=5)
        post.lump(.0,.0,1.175,.087,.087,.105,'Lamp glass',n=8,bands=4)
        post.light('Taniec',(-.31*cos(a),-.31*sin(a),1.05),11.6,.16,'ffcd86')
        b = a+2*pi/3
        def garland(t):
            return (1.82*((1-t)*cos(a)+t*cos(b)),1.82*((1-t)*sin(a)+t*sin(b)),1.08-.86*t*(1-t))
        for j in range(10):
            circle.tube(garland(j/10),garland((j+1)/10),.011,'Walnut',n=4)
            u,v,z = garland((j+.5)/10)
            circle.lump(u,v,z-.045,.031,.031,.054,'Warm glass' if j%2 else 'Lamp glass',n=5,bands=2)


def passersby():
    f = market.child(z=-.042,name='Rynek • promenades')
    rng = Random(1621)
    # Reserve the sightline in front of the white team, the statue and the doors.
    groups = ((4.573,-6.119,5),(4.271,-2.014,4),(4.991,2.879,3),
              (4.481,5.738,5),(5.541,7.111,3),(6.483,4.772,2),
              (6.312,.785,4),(7.649,-.783,3),(9.07,-3.211,3),
              (9.013,3.862,4),(9.839,6.627,2),(9.117,8.714,3),
              (11.691,5.927,3),(11.19,3.47,2),(13.427,.719,3),
              (12.944,-1.971,4),(9.231,-1.412,2),(6.191,-4.911,2),
              (5.393,-7.268,4),(4.314,-9.061,3),(7.736,-9.811,3),
              (.269,-8.977,4),(-2.237,-9.827,5),(-4.871,-8.119,2),
              (-6.913,-9.717,4),(-8.614,-6.516,3),(-9.511,-3.324,5),
              (-5.891,-1.871,3),(-4.967,.469,2),(-4.251,3.119,5),
              (-6.426,5.221,4),(-7.831,7.674,3),(-4.774,8.467,4),
              (-2.293,8.856,2),(-.313,10.291,4),(-10.019,4.271,5))
    for x,d,n in groups:
        party = f.child(x,d,.0,rng.uniform(-36.,59.))
        for j in range(n):
            a,b = .213*(j%3-1),.226*(j//3)-.074
            person(party.child(a,b+rng.uniform(-.051,.031),.0,rng.uniform(-156.,156.)),
                   rng,j>1 and rng.random()<.291)
    for x,d in ((5.81,3.261),(8.782,-2.077),(-9.173,-.344),(4.027,-7.719)):
        for i in range(6):
            p = f.child(x+rng.uniform(-.537,.511),d+rng.uniform(-.431,.497),
                        .0,rng.uniform(0.,357.))
            p.lump(.0,.0,.033,.019,.041,.019,'Ash blue',n=5,bands=2)
            p.lump(.0,-.024,.056,.014,.017,.019,'Slates',n=5,bands=2)


def terraces():
    f = market.child(z=-.047,name='Rynek • garden cafés')
    for sign in (-1,1):
        for d in (-5.759,-1.371,1.341,5.961):
            street_light(f.child(2.977*sign,d,.0,90.),True,True)
        for x in (-2.443,2.517):
            street_light(f.child(x,8.034*sign),True,True)
    for x,d in ((8.021,8.721),(10.217,4.763),(13.011,-.126),(11.861,-4.639),
                (9.497,-10.36),(1.347,-10.97),(-6.163,-8.981),(-9.681,-5.613),
                (-10.964,1.557),(-9.376,5.446),(-7.661,10.881),(-2.081,11.636)):
        street_light(f.child(x,d),False,True)
    for x,d,n,yaw,shade in (
            (3.212,3.913,2,90.,'Ivory'),(3.181,-3.971,2,90.,'Silk'),
            (-3.331,-.917,3,90.,'Velvet'),(-3.461,4.513,2,90.,'Ivory'),
            (-9.513,12.239,4,.0,'Silk'),(-12.293,-6.831,3,90.,'Ivory'),
            (-12.173,4.119,5,90.,'Velvet'),(10.567,9.981,3,.0,'Ivory'),
            (14.37,4.129,3,90.,'Silk'),(14.607,-9.712,3,90.,'Ivory'),
            (-5.441,-12.637,3,.0,'Ivory'),(6.113,-11.853,4,.0,'Velvet')):
        row = f.child(x,d,.0,yaw)
        for i in range(n):
            p = row.child((i-(n-1)*.5)*1.043)
            parasol(p,shade,.454,abs(x)<11. and abs(d)<11.)
    rng = Random(1817)
    for x,d,yaw in ((3.297,2.063,86.),(3.769,-5.289,94.),(8.704,9.712,16.),
                    (-6.117,9.341,19.),(-9.138,-1.177,33.),(12.459,2.217,-31.)):
        cart(f.child(x,d,0.,yaw),rng,x<4.)
    folk_fair()
    passersby()


group('10  •  Rynek Główny')
paving()
group('11  •  Bazylika Mariacka')
basilica()
group('12  •  Sukiennice')
sukiennice()
group('13  •  Dorożki')
carriages()
group('14  •  Rynek')
monument()
town_hall()
frontage()
courts = side_streets()
group('15  •  Old town')
adalbert()
gardens(*courts)
terraces()
finish()
horizon()
