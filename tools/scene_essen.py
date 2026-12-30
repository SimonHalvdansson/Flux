"""Essen. The winding wheels and glowing museum entrance above Zollverein's rail park."""
from math import atan2, ceil, cos, pi, radians, sin, sqrt
from random import Random

from city_kit import city_parts
from civic import lathe, rings
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 13.547, 216.147, 4.894
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 446.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd  # reads the camera above
origin, turn = (-2.624,2.743), 10.173
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Zollverein', *origin, .0, turn)
plaza = .271
yard = city.child(z=plaza)
town = bd.City('Katernberg',1847,start=22.4,near=25.,far=83.2,level=plaza-.04,top=.402,turn=.34,shrink=.42,
               cell=(8.6,6.4),storey=.56,pitch=.42,haze=(.02,.31))


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Turn the bond with the brick infill between the steel columns."""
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


ashlar('Sinter brick','9b4c37','452321','98604e',city,.049,True)
ashlar('Coke brick','804239','421c17','935842',city,.043,True)
ashlar('Brick infill','a65237','72311d','a66252',city,.047,True)
ashlar('Stack brick','c57143','8a472e','aa6d52',city,.053,True)
ashlar('Dark clinker','744139','331a18','834738',city,.041,True)
ashlar('Sandstone wall','c09f7d','835744','ad8677',city,.116)
for name,tone,shade in (
        ('Stone','c6b4a3','8e6f57'), ('Concrete','b7aca6','7f7771'),
        ('Pale courses','d3c6ba','9e998d'), ('Ash grey','aea49d','696465'),
        ('Granite','82746a','4c433e'), ('Anthracite','493c36','251f22'),
        ('Slate','63595a','34334a'), ('Clinker','73605a','554136'),
        ('Paving','cebab1','968475'), ('Ballast','7c7168','3b3738'),
        ('Cinders','615853','33302d'), ('Marl','a89a75','625947'),
        ('Sleeper','57443b','302722'), ('Chestnut','723f1b','3d2010'),
        ('Oak','9e653a','5b311e'), ('Mast','e8b359','9b6324'),
        ('Walnut','723a23','321913'), ('Tar','302b2b','101017'),
        ('Zinc','bbb9b4','767179'), ('Copper','497367','244638'),
        ('Bitumen','454650','25253c'), ('Shingle','71717b','3f4151'),
        ('Carbon panels','535767','212b3a'), ('Cement panels','a9b4bb','757c87'),
        ('Sage','8b998a','4f735c'), ('Muted blue','778eaf','46557b'),
        ('Honey wash','e3ab75','cb7c4b'), ('Warm plaster','f2e3cf','dfc5ab'),
        ('Tin sheet','8b959d','555769'), ('Grey seams','656576','2c2f3d'),
        ('Pale bark','e4ded0','b7b29e'), ('Cork','564b45','23242b')):
    surface(name,tone,.747,texture=(shade,(12.,12.,16.),.021))
for name,tone,shade in (
        ('Red lead','d14828','891b0c'), ('Red steel','b54226','682210'),
        ('Red flange','e86138','a12a0d'), ('Crane red','e96031','ad3018'),
        ('Rust','a55133','6a2318'), ('Mill scale','612c23','321712'),
        ('Old iron','423a39','1d1c26'), ('Boilerplate','7c7c79','3b3b39'),
        ('Iron angle','673d31','2e201f'), ('Corten','be5e36','743221'),
        ('Motor casing','5b7573','2c4141'), ('Hematite','484651','222025'),
        ('Shaft paint','963422','52180f'), ('Oxide','772c1e','381512'),
        ('Handrail','eb7339','be3524'), ('Wagon','84503c','5f281e'),
        ('Shunting green','27634e','152d27'), ('Industrial blue','426d83','264656')):
    surface(name,tone,.413,.317,(shade,(8.,13.,6.),.011))
surface('Ivory','f4efe0',.511)
surface('Lamp glass','ffc150',.41,glow=5.371)
surface('Opal','ffda9b',.37,glow=3.966)
surface('Fluorescent','fff4db',.319,glow=3.57)
surface('Brake light','ff3324',.347,glow=4.911)
surface('Green light','47fdab',.367,glow=4.611)
surface('Warm silver','ffe5b2',.33,.19,glow=.239)
surface('Tin','cacbc6',.263,.616)
surface('Steel','878995',.291,.644)
surface('Guards','38333d',.463,.45)
surface('Headlight','fff3c1',.42,glow=4.861)
surface('Safety yellow','ffa713',.461)
surface('Copper orange','dd5211',.359,.197,glow=.294)
surface('Amber glass','ff4503',.254,.097,glow=1.241)
surface('Orange strip','ff810c',.267,.13,glow=5.337)
surface('Sidelight','ffbd57',.317,glow=3.247)
surface('Smoked mirror','433831',.168,.633)
surface('Casing','48271f',.31,.147)
surface('Dark bronze','302520',.297,.441)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Rail steel','6a655e',.297,.679)
surface('Gilt','ffcd5e',.319,.541,glow=.414)
surface('Enamel','14141e',.26,.157)
surface('Display','121928',.223,.471)
surface('Canary','ffb21c',.428)
surface('Scarlet','c83123',.534)
surface('Emerald','1a7656',.561)
surface('Teal','166d84',.47)
surface('Orange','ff691e',.491)
surface('Wool','9e5945',.624)
surface('Skin','e8a670',.57)
surface('Canvas','ecd5b1',.531)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
# A dry meadow on coal waste. Broad patches of cinders show through the
# greener swathes where the old drainage bed holds a little more water.
turf = surface('Meadow','91a553',.811,texture=('424a18',(4.,7.,8.),.083))
tree = turf.node_tree
add, link = tree.nodes.new, tree.links.new
coords = add('ShaderNodeNewGeometry').outputs['Position']
variation = add('ShaderNodeTexNoise')
link(coords,variation.inputs['Vector'])
variation.inputs['Scale'].default_value = .347
variation.inputs['Detail'].default_value = 5.713
variation.inputs['Roughness'].default_value = .714
patches = add('ShaderNodeValToRGB')
link(variation.outputs[0],patches.inputs[0])
colors = patches.color_ramp
colors.elements[0].color = color('504334')
colors.elements[1].color = color('cba973')
for u,t in ((.257,'524124'),(.411,'42662d'),(.543,'94a647'),(.621,'9d9447'),(.711,'be994d')):
    colors.elements.new(u).color = color(t)
base = tree.nodes['Principled BSDF'].inputs['Base Color']
merge = add('ShaderNodeMixRGB')
merge.inputs[0].default_value = .647
link(base.links[0].from_socket,merge.inputs[1])
link(patches.outputs[0],merge.inputs[2])
link(merge.outputs[0],base)
surface('Tansy','ffd026',.713,glow=.21)
surface('Mallow','ed61b1',.689,glow=.21)
surface('Fireweed','b953a1',.643,glow=.16)
surface('Vetch','9664c9',.647,glow=.143)
surface('Poppy','ef3723',.619,glow=.149)
surface('Yarrow','fff6c8',.611,glow=.187)
for family,tones in (
        ('Birch',('253926','344c27','496519','678827','97ae49','b4c657','cadd69')),
        ('Alder',('183629','265338','45723d','53854a','77a635','8eb640','bfd868')),
        ('Oak',('193723','27402b','264826','3c632b','5c8e27','789e47','a6c252')),
        ('Grass',('2b3e1b','405629','546621','739136','99ac39','bcc75f','d3c465'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(17.,14.,14.),.041))
        leaves.append(name)
    haze(leaves,12.,49.,.367)

panes = []
for i, (base, shade, tint, gain) in enumerate((
        ('405463', '182331', '986549', .026), ('584b46', '241f27', 'c78747', .072),
        ('394d58', '222635', 'ffc065', .547), ('35444a', '17171e', 'ffbe73', 1.69),
        ('514139', '251d23', 'ef8b35', 1.226), ('605957', '262331', 'ffd291', 1.694),
        ('584c48', '2d2120', 'ffb36c', .213))):
    panes.append('Glazing %d' % i)
    mat = surface(panes[-1], base, .247, .218, (shade, (13., 14., 2.), .001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn': .631, 'day': .021, 'evening': .812, 'dusk': .913, 'night': 1.01}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)
haze(panes+['Sinter brick','Coke brick','Brick infill','Stack brick','Dark clinker','Oxide',
            'Corten','Boilerplate','Industrial blue','Shingle','Carbon panels','Motor casing',
            'Tin sheet','Grey seams','Red steel','Pale courses','Warm plaster'],12.,49.,.347)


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


def paver(f,x,d,z,width,depth,mat):
    f.face([(x+width*i*.5,d+depth*j*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def visitor(f,rng,h=.346,seated=False,child=False):
    h *= rng.uniform(.86,1.121)*(.737 if child else 1.)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint','Emerald',
                        'Orange','Wool','Lapis','Sage','Black paint','Muted blue'))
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
    hair = rng.choice(('Walnut','Walnut','Mast','Black paint','Oak','Enamel','Zinc'))
    body.lump(.0,.017*h,.931*h,.149*h,.149*h,.137*h,hair,n=6)
    if rng.random()<.177:
        body.tube((.0,.0,.964*h),(.0,.0,1.049*h),.184*h,cloth,.116*h,n=6)
    if rng.random()<.251 and not child:
        body.box(.187*h,-.087*h,.309*h,.176*h,.263*h,.267*h,'Canvas')


def hoop(f,r,t,b,mat,n=48):
    """An extruded ring in the plane of the elevation."""
    pts = [(u*cos(2.*pi*i/n),d,u*sin(2.*pi*i/n)) for i in range(n)
           for u,d in ((r,-b*.5),(r-t,-b*.5),(r-t,b*.5),(r,b*.5))]
    faces = []
    for i in range(n):
        for j in range(4):
            k,a = i*4+j,i*4+(j+1)%4
            faces.append((k,(k+4)%(n*4),(a+4)%(n*4),a))
    f.shape(pts,faces,mat)


def railing(f,w,h=.231,tone='Red steel',n=None):
    n = n or max(2,round(w/.391))
    for k in range(n+1):
        f.box(w*(k/n-.5),.0,h*.5,.014,.021,h,tone)
    for z in (.517*h,h):
        f.box(.0,.0,z,w+.017,.019,.017,'Handrail' if tone=='Red steel' else tone)


def ladder(f,h,w=.174,cage=False):
    for s in (-1,1):
        f.box(.5*w*s,.0,.5*h,.021,.027,h,'Red steel')
    n = max(1,round(h/.096))
    for j in range(n):
        f.box(.0,.0,h*(j+.5)/n,w,.017,.019,'Steel')
    if cage:
        for j in range(1,round(h/.371)):
            z = j*.371
            points = [(w*.634*cos(k*pi/9.),-w*.893*sin(k*pi/9.),z) for k in range(10)]
            f.line(points,.009,'Red steel',n=4)
        for s in (-1,1):
            f.box(w*.347*s,-w*.739,.5*h,.012,.017,h,'Red steel')


def sheave(f,r,spokes):
    """A grooved cast wheel with paired rims, gusseted hub and tension spokes."""
    hoop(f,r,.036,.121,'Mill scale')
    for s in (-1,1):
        hoop(f.child(d=.069*s),r+.021,.053,.023,'Red flange')
        hoop(f.child(d=.039*s),.194*r,.036,.051,'Shaft paint',24)
    for i in range(spokes):
        a = i*2.*pi/spokes
        u,z = cos(a),sin(a)
        f.beam((u*.114*r,.0,z*.114*r),(u*.977*r,.0,z*.977*r),.027,.044,'Red lead')
        if i%2:
            for s in (-1,1):
                q = a+.131*s
                f.beam((u*.726*r,.0,z*.726*r),(r*.943*cos(q),.0,r*.943*sin(q)),
                       .013,.033,'Red steel')
        f.tube((u*.163*r,-.047,z*.163*r),(u*.163*r,-.079,z*.163*r),.014,'Tin',n=5)
    f.tube((.0,-.094,.0),(.0,.094,.0),.137*r,'Red steel',n=20)
    f.tube((.0,-.489,.0),(.0,.489,.0),.076*r,'Steel',n=12)
    for s in (-1,1):
        q = f.child(d=.394*s)
        q.prism([(-.169,-.131),(.167,-.131),(.127,.019),(.079,.093),
                 (-.079,.093),(-.127,.019)],-.054,.108,'Oxide')
        q.tube((.0,-.079,.0),(.0,.079,.0),.104,'Red lead',n=8)
        q.box(.0,.0,-.146,.407,.164,.051,'Red flange')


def girder(f,w,b,h,mat='Red steel'):
    f.box(.0,.0,.0,w*.989,b*.467,h,mat)
    for s in (-1,1):
        f.box(.0,.0,s*h*.466,w,b,h*.104,'Red flange')


foot,seat,shaft = 4.746,1.576,1.173


def bent(f,s):
    """The plate depth and flange widths grow towards the upper sheave floor."""
    p = f.child(s*foot)
    p.box(.0,.0,.231,.873,.817,.457,'Concrete')
    p.box(.0,.0,.478,.781,.813,.083,'Boilerplate')
    p.box(.0,.0,.553,.621,.483,.107,'Oxide')
    p.tube((.0,-.269,.657),(.0,.269,.657),.164,'Mill scale',n=12)
    p.tube((.0,-.307,.657),(.0,.307,.657),.083,'Steel',n=8)
    low,high = .686,8.513
    def point(t,u,d=.0):
        x = s*(foot*(1.-t)+seat*t)
        return x+u*(.13+.161*t),d,low+(high-low)*t
    contour = [point(t,u) for t,u in ((.0,-1.),(.0,1.),(1.,1.),(1.,-1.))]
    f.prism([(x,z) for x,_,z in contour],-.157,.314,'Red lead')
    for k in (-1,1):
        f.beam(point(.0,k),point(1.,k),.046,.462,'Red flange')
        for j in range(43):
            t = (j+.5)/43.
            f.tube(point(t,k*.771,-.146),point(t,k*.771,-.171),
                   .017,'Red flange',n=5)
    for t in (.031,.331,.623,.913):
        w = .31+.331*t
        f.box(s*(foot*(1.-t)+seat*t),.0,low+(high-low)*t,w,.421,.036,'Red steel')
    # Fillets at the two moment connections and the square crane-rail post.
    g = f.child(x=seat*s,z=8.537)
    g.box(.0,.0,1.161,.379,.319,2.381,'Red lead')
    for k in (-1,1):
        g.box(.191*k,.0,1.161,.041,.449,2.364,'Red flange')
        lower = [(k*.0,-.313),(k*.174,-.231),(k*.251,-.189),
                 (k*.377,-.156),(k*.377,.159),(k*.0,.294)]
        g.prism(lower if k>0 else lower[::-1],-.171,.342,'Red lead')
        upper = [(k*.0,1.863),(k*.191,1.841),(k*.221,1.969),
                 (k*.274,2.049),(k*.416,2.124),(k*.681,2.139),
                 (k*.681,2.381),(k*.0,2.366)]
        g.prism(upper if k>0 else upper[::-1],-.171,.342,'Red steel')
        g.line([(x,-.197,z) for x,z in upper[1:6]],.029,'Red flange',n=5)
    for j in range(12):
        for k in (-1,1):
            x = .137*k
            z = .197+j*.161
            g.tube((x,-.144,z),(x,-.179,z),.013,'Crane red',n=5)


def leg_brace(f,s):
    """K bracing in the narrow face of each pair of raking columns."""
    def p(t,b):
        return s*(foot*(1.-t)+seat*t),b,.686+7.827*t
    for j in range(3):
        t,u = j/3.,(j+1)/3.
        side = -1 if j%2 else 1
        q = p((t+u)*.5,side*shaft)
        f.tube(p(t,-shaft),p(t,shaft),.073,'Red steel',n=4)
        for v in (t,u):
            f.tube(p(v,-shaft*side),q,.087,'Red steel',n=4)
            f.tube(p(v,-shaft*side+.117*side),p((t+u)*.5,side*(shaft-.113)),
                   .021,'Red flange',n=4)
        f.box(*q,.267,.497,.311,'Red steel')


def headframe():
    """Schacht XII has a pair of sheaves above a second recessed pair."""
    f = yard.child(name='Doppelbock • Schacht XII')
    for s in (-1,1):
        g = f.child(d=s*shaft)
        for side in (-1,1):
            bent(g,side)
        girder(g.child(z=8.513),3.319,.417,.417,'Red lead')
        girder(g.child(z=10.857),6.309,.447,.324,'Crane red')
        g.box(.0,.0,11.027,6.391,.357,.076,'Red steel')
        railing(g.child(d=s*.126,z=11.073),6.347,.191,n=19)
        leg_brace(f,s)
        for x in (1.594*s,3.061*s):
            girder(f.child(x,.0,10.847,90.),2.361,.317,.239)
            railing(f.child(x,.0,11.056,90.),2.337,.209,n=7)
    for j in range(8):
        x = (j-3.5)*.797
        f.tube((x,-shaft,10.894),(x,shaft,10.894),.036,'Red steel',n=4)
    for s in (-1,1):
        f.box(.0,s*1.079,11.069,6.387,.594,.034,'Shaft paint')
        f.lump(3.113*s,-1.303,11.301,.033,.033,.044,'Brake light',n=6)
    # A little travelling crane, its drum and the hanging hook.
    f.box(.774,.0,11.123,.613,2.341,.133,'Red lead')
    f.tube((.789,-.229,11.227),(.789,.229,11.227),.147,'Oxide',n=12)
    for x in (.693,.881):
        f.tube((x,.0,11.109),(.786,.0,10.463),.009,'Guards',n=4)
    f.line([(.786,.0,10.479),(.766,.0,10.394),(.817,.0,10.349),
            (.869,.0,10.391)],.021,'Safety yellow',n=5)
    wheels = f.child(name='Doppelbock • Seilscheiben')
    for level,x,d,r,width in ((8.754,1.017,-.367,.759,3.391),
                              (6.901,1.027,.323,.717,3.979)):
        for s in (-1,1):
            sheave(wheels.child(x*s,d,level),r,20)
            girder(wheels.child(.0,d+s*.394,level-.266),width,.189,.221)
            girder(wheels.child(s*width*.473,.0,level-.266,90.),2.193,.173,.197)
        if level<7.:
            girder(wheels.child(d=-.894,z=level-.294),width,.287,.166)
            wheels.box(.0,.0,level-.19,width,1.967,.037,'Old iron')
            railing(wheels.child(d=-.936,z=level-.157),width,.186,n=16)
            for s in (-1,1):
                wheels.box(s*1.596,.0,level-1.306,.117,1.49,2.169,'Red steel')
            ladder(wheels.child(-1.781,-.791,level-.147),1.947,.141,True)
    ladder(f.child(-.269,-1.043,6.564),4.526,.161)
    for s in (-1,1):
        f.light('Seilscheiben',(.627*s,-1.421,8.677),2.916,.291,'ffc491',
                (1.017*s,-.371,8.964))
        f.light('Strebe',(4.647*s,-1.689,.746),9.276,.489,'ff9353',
                (3.134*s,-1.137,3.674))
        f.light('Kranbahn',(1.57*s,-2.143,8.791),9.861,.433,'ffbd87',
                (1.533*s,-1.176,10.831))
        # Two small uplighters on the lower hall pick out the inclined legs.
        f.box(2.827*s,-2.337,3.547,.311,.196,.147,'Guards')
        f.light('Doppelbock',(2.827*s,-2.337,3.647),14.713,.537,'ffaf79',
                (2.346*s,-1.169,6.117))


def glass(f,w,h,nx,ny,rng,warm=False,heavy=False):
    """Steel-framed industrial glass. Slightly different cast or light in each pane."""
    panel(f,.0,.0,.0,w+.117,h+.109,'Old iron')
    t = .031 if heavy else .019
    shared = pane(rng,warm)
    for i in range(nx):
        if not i%5 and rng.random()<.396:
            shared = pane(rng,warm)
        for j in range(ny):
            x = w*((i+.5)/nx-.5)
            z = h*((j+.5)/ny-.5)
            adjacent = (3,3,4,5,5) if shared in panes[3:6] else (0,1,2,6,6)
            mat = shared if rng.random()<.72 else panes[rng.choice(adjacent)]
            panel(f,x,-.019,z,w/nx-.007,h/ny-.009,mat)
    for i in range(nx+1):
        x = w*(i/nx-.5)
        bold = .07 if not i%5 else t
        f.box(x,-.029,.0,bold,.049,h+.047,'Iron angle' if heavy else 'Old iron')
    for i in range(ny+1):
        z = h*(i/ny-.5)
        f.box(.0,-.038,z,w+.044,.039,t,'Old iron')
    for s in (-1,1):
        f.box(.0,-.041,s*.5*h,w+.129,.094,.051,'Iron angle')


def personnel_door(f,rng,w=.694,h=.827,lit=True):
    f.box(.0,-.019,h*.5,w+.11,.081,h+.054,'Iron angle')
    for s in (-1,1):
        q = f.child(x=w*.25*s,d=-.063)
        q.box(.0,.0,h*.5,w*.486,.044,h,'Motor casing')
        panel(q,.0,-.029,h*.664,w*.391,h*.466,pane(rng,lit))
        for z in (.053,.426,.681,.889):
            q.box(.0,-.034,h*z,w*.446,.037,.026,'Tin sheet')
        x = -.141*w*s
        q.tube((x,-.061,.33*h),(x,-.061,.471*h),.013,'Steel',n=5)
    f.box(.0,-.129,h+.061,w+.261,.393,.073,'Mill scale')
    f.box(.0,-.271,h+.023,w*.931,.073,.039,'Opal' if lit else 'Zinc')
    f.box(.0,-.233,.023,w+.271,.453,.061,'Concrete')


def frame_grid(f,w,b,h,nx,ny,mat='Brick infill',roof='Bitumen',web='Iron angle'):
    f.box(.0,.0,h*.5,w,b,h,mat)
    f.box(.0,.0,.089,w+.061,b+.069,.181,'Concrete')
    f.box(.0,.0,h-.039,w+.131,b+.137,.113,'Mill scale')
    f.box(.0,.0,h+.043,w+.087,b+.074,.066,roof)
    for j in range(4):
        a,depth = (w,b) if j%2==0 else (b,w)
        g = spoke(f,.5*depth,j*pi*.5)
        n = nx if j%2==0 else max(2,round(nx*b/w))
        for k in range(n+1):
            g.box(a*(k/n-.5),-.009,h*.5,.053,.053,h+.044,web)
        for k in range(ny+1):
            g.box(.0,-.024,h*k/ny,a+.061,.066,.059,web)


def inscription(f):
    """Broken, angular strokes of the surviving Zollverein sign below the eaves."""
    letters = {
        'Z': (8, [[(.0,8),(1,9),(3,9),(5,8.7),(7,9),(7.6,8.3),
                  (1.6,.4),(4,.9),(6.7,.3),(8,1.3)],
                  [(1.4,9),(1.4,7),(2.3,6.2)],[(3.1,5),(5.9,5)],
                  [(1.7,.6),(.8,1.4),(.3,.8),(.6,-.4),(1.8,-.8)]]),
        'o': (5, [[(.4,1.6),(.4,5.3),(2.5,6.3),(4.7,5.1),
                   (4.7,1.3),(2.3,.1),(.3,1.3)]]),
        'l': (3, [[(.1,8.5),(1.6,9.4),(1.6,1.1),(2.4,.1),(3.1,.9)]]),
        'v': (5, [[(.0,5.4),(1,6.1),(1,1.2),(2.7,.2),(4.9,2.),(4.9,5.9),(4.1,6.8)]]),
        'e': (5, [[(4.8,1.1),(3,.1),(.6,1.4),(.6,5.1),(3.1,6.2),
                   (4.9,4.1),(.7,2.9)]]),
        'r': (4, [[(.1,5.1),(1,6.),(1.4,5.4),(1.4,.0)],
                  [(1.3,4.1),(3.1,6.1),(4.1,5.3)]]),
        'i': (3, [[(.1,5.6),(1.4,6.2),(1.4,1.1),(2.3,.1),(3.2,1.1)],
                  [(.6,8.3),(1.3,8.9),(2.1,8.3),(1.4,7.8),(.6,8.3)]]),
        'n': (6, [[(.1,5.1),(1.4,6.),(1.4,.1)],[(1.4,4.7),(3.6,6.3),
                   (5,5.1),(5,1.),(6,.1),(6.7,.9)]])}
    name = 'Zollverein'
    x = -.5*(sum(letters[ch][0]+1.446 for ch in name)-1.446)
    size = .0417
    for ch in name:
        for path in letters[ch][1]:
            for (u,z),(v,h) in zip(path,path[1:]):
                w = .057 if abs(h-z)>2. else .047
                f.beam(((x+u)*size,.0,z*size),((x+v)*size,.0,h*size),
                       w,.057,'Warm silver')
        x += letters[ch][0]+1.446


def shaft_hall():
    rng = Random(1931)
    f = yard.child(name='Schachthalle')
    frame_grid(f,2.876,2.011,6.39,5,8,'Dark clinker',web='Shaft paint')
    for side in (-1,1):
        x = 1.413*side
        f.box(x,.0,3.167,.141,2.071,6.334,'Shaft paint')
        s = f.child(x=1.501*side,z=4.437,turn=side*90.)
        glass(s,1.394,2.114,6,9,rng)
    front = f.child(d=-1.066)
    glass(front.child(z=4.363),1.716,2.277,8,11,rng,True,True)
    for s in (-1,1):
        front.box(.937*s,-.014,4.399,.071,.144,2.473,'Red steel')
        front.box(1.319*s,-.021,4.793,.077,.089,2.967,'Red steel')
    front.box(.0,-.017,5.943,2.601,.116,.607,'Coke brick')
    inscription(front.child(d=-.121,z=5.763))
    f.box(.0,.0,6.43,3.047,2.193,.117,'Shaft paint')
    # The loading hall under the winding house, lower than the central shaft.
    g = f.child(.0,-1.907)
    frame_grid(g,5.986,1.817,3.423,9,3,'Coke brick')
    g = g.child(d=-.971)
    for x in (-1.819,.0,1.819):
        glass(g.child(x,.0,2.679),1.517,.889,7,4,rng,x<.0,True)
    for s in (-1,1):
        glass(g.child(s*1.903,.0,1.073),1.493,1.191,6,5,rng,True,True)
        g.box(s*.921,-.064,1.67,.099,.161,3.296,'Red steel')
        g.box(s*2.91,-.064,1.679,.091,.161,3.341,'Red steel')
        for x in (1.194,2.713):
            g.box(s*x,-.231,.256,.139,.149,.536,'Safety yellow')
            g.box(s*x,-.231,.367,.146,.157,.097,'Cast iron')
        g.light('Hängebank',(s*1.944,-.271,1.467),1.036,.227,'ffbb77')
    personnel_door(g.child(d=-.054),rng,1.074,1.367)
    glass(g.child(z=1.694),.971,.311,5,1,rng,True)
    g.box(.0,-.123,2.044,6.171,.31,.151,'Shaft paint')
    g.box(.0,-.126,3.451,6.141,.277,.117,'Red steel')
    railing(g.child(d=-.036,z=3.533),6.047,.194,n=15)
    for side in (-1,1):
        q = f.child(x=side*3.051,d=-1.914,turn=side*90.)
        glass(q.child(z=2.644),1.364,.936,6,4,rng,False)
        glass(q.child(z=1.135),1.364,1.224,6,5,rng,True)
    # Tensioned hoist ropes lead from either pair of sheaves into the hall.
    for x,d,r in ((1.017,-.367,.759),(1.027,.323,.717)):
        for s in (-1,1):
            z = 8.754 if d<.0 else 6.901
            f.tube(((x-r)*s,d,z),((x-r)*s,d,6.471),.013,'Cast iron',n=4)
    for x in (-1.03,1.03):
        front.light('Schrift',(x,-.584,6.127),.717,.264,'ffe9bd',(.0,.0,5.911))


def forecourt():
    f = city.child(name='Road bed')
    # Clip the hard stand to a line of fixed camera depth. The sloping
    # woodland behind it takes over exactly at this boundary.
    f.face([(x,d,plaza) for x,d in (
        (-56.,-7.476),(56.,-7.476),
        (56.,(22.6-origin[1]-sn*56.)/cs),(-56.,(22.6-origin[1]+sn*56.)/cs))],
        'Paving')


def rolling_stair(f,run,rise,rng):
    """The museum's twin escalators sit in an orange glazed steel channel."""
    # A continuous tray under two independent stair flights.
    profile = [(-.644,.043),(.147,.043),(run,rise-.279),
               (run+1.139,rise-.279),(run+1.139,rise),
               (run,rise),(.0,.193),(-.644,.193)]
    f.prism(profile,-.671,1.342,'Shaft paint')
    for j in range(11):
        u = (j+.5)/11.
        f.box(u*run,.0,.057+(rise-.171)*u,.117,1.497,.13,'Red steel')
    for j in range(91):
        t = (j+.5)/91.
        z = .227+(rise-.171)*t
        for s in (-1,1):
            f.box(t*run,.304*s,z,run/91.+.004,.493,.083,'Grey seams')
            f.box((j+.051)*run/91.,.304*s,z+.046,.027,.48,.017,'Tin')
    f.box(-.321,.0,.236,.641,1.193,.047,'Tin sheet')
    f.box(run+.557,.0,rise+.087,1.123,1.191,.039,'Tin sheet')
    for y in (-.554,.0,.554):
        a,b = (.0,y,.371),(run,y,rise+.216)
        for k,tone in ((-.058,'Tin sheet'),(.123,'Black paint')):
            f.beam((a[0],y,a[2]+k),(b[0],y,b[2]+k),.061,.044,tone)
        for x,z in ((.0,.433),(run,rise+.284)):
            f.tube((x,y-.029,z),(x,y+.029,z),.073,'Black paint',n=7)
    # Glowing panes and folds of the silver canopy share the same module.
    for s in (-1,1):
        for j in range(25):
            x,dx = run*j/25.,run/25.
            z = .139+(rise-.171)*j/25.
            h = (rise-.171)/25.
            pane_tone = 'Amber glass' if j%4 else 'Copper orange'
            outer = .653*s
            f.prism([(x,z),(x+dx,z+h),(x+dx,z+h+.699),(x,z+.699)],
                    outer-.009,.018,pane_tone)
            if j%2==0:
                f.box(x,outer,z+.367,.033,.069,.931,'Casing')
                f.box(x,outer*1.043,z+.639,.023,.029,.273,'Orange strip')
        for z,h,thick,tone in (
                (.047,.0,.096,'Mill scale'),(.117,.0,.043,'Orange strip'),
                (.757,.0,.064,'Sidelight'),(.863,.0,.084,'Casing'),
                (.939,.0,.059,'Tin')):
            f.beam((.0,.687*s,z),(run,.687*s,z+rise-.171+h),thick,.099,tone)
        for x,z,w in ((-.334,.0,.669),(run+.584,rise-.171,1.163)):
            f.box(x,.638*s,z+.456,w,.069,.747,'Amber glass')
            for k,tone in ((.056,'Mill scale'),(.117,'Orange strip'),
                           (.801,'Casing'),(.917,'Tin')):
                f.box(x,.667*s,z+k,w,.091,.069,tone)
            f.box(x-.481*w,.644*s,z+.469,.076,.091,.913,'Shaft paint')
        f.box(-.611,.727*s,.431,.263,.157,.867,'Oxide')
        f.box(-.763,.727*s,.644,.051,.169,.124,'Lamp glass')
    f.beam((.0,.0,.934),(run,.0,rise+.766),.071,1.434,'Smoked mirror')
    for y in (-.581,.0,.581):
        f.beam((.0,y,.979),(run,y,rise+.811),.023,.021,'Steel')
    for j in range(14):
        t = j/14.
        f.box(run*t,.0,.971+t*(rise-.171),.031,1.461,.056,'Steel')
    f.box(-.309,.0,.919,.697,1.51,.123,'Steel')
    f.box(run+.531,.0,rise+.774,1.291,1.517,.113,'Tin sheet')
    for u in (.191,.42,.726):
        z = (rise-.171)*u+.044
        f.box(u*run,.0,.123,.539,1.431,.247,'Concrete')
        for side in (-1,1):
            f.box(u*run,.527*side,z*.5,.149,.13,z,'Shaft paint')
            f.tube((u*run,-side*.521,.237),(u*run,side*.521,z),
                   .034,'Red steel',n=4)
        f.light('Glühband',(u*run,-.812,z+.314),.864,.273,'ff7522')
    for j in range(2):
        z = .257-j*.116
        f.box(-.776-.236*j,.0,z*.5,.314,1.447,z,'Pale courses')
    for j in range(3):
        d = -.454+j*.429
        f.box(-1.049,d,.147,.089,.113,.287,'Tin sheet')
        f.box(-1.049,d,.303,.113,.113,.047,'Copper orange')
    for u,s in ((.127,-1),(.369,1),(.757,-1),(.814,-1)):
        visitor(f.child(run*u,.294*s,.274+u*(rise-.171),90.*s),rng,.313)


def washery():
    """A light visitor deck is suspended above the deep screening floors."""
    rng = Random(2006)
    f = yard.child(13.496,.643,name='Kohlenwäsche')
    w,b,h = 14.497,6.286,6.343
    frame_grid(f.child(d=.413),w-.749,b-.827,1.516,12,2,'Dark clinker')
    frame_grid(f.child(z=1.413),w,b,h-1.413,12,4,'Sinter brick')
    for j in range(4):
        a,depth,n = (w,b,6) if j%2==0 else (b,w,3)
        g = spoke(f,.5*depth,j*pi*.5)
        for k in range(n):
            x = a*((k+.5)/n-.5)
            q = g.child(x,-.077)
            width = a/n-.269
            for z,height,ny in ((2.211,.864,4),(3.419,.793,3),(5.031,1.139,5)):
                if j==0 and k==1 and z>4.:
                    continue
                glass(q.child(z=z),width,height,8,ny,rng,z>4. or k%3==1)
            if j==0 and k in (0,3,5):
                glass(q.child(d=.839,z=.716),width-.161,.753,6,3,rng,True)
        for k in range(n+1):
            x = a*(k/n-.5)
            g.box(x,-.049,3.876,.096,.141,4.981,'Oxide')
            g.box(x,.114,.681,.149,.219,1.457,'Mill scale')
            g.box(x,.114,.167,.294,.371,.334,'Concrete')
            if k<n:
                g.tube((x,.12,.121),(x+a/n,.12,1.347),.061,'Oxide',n=4)
        for z in (1.451,3.986,6.31):
            g.box(.0,-.109,z,a+.213,.171,.111,'Mill scale')
        if j==0:
            g.box(.0,-.327,4.471,w+.22,.677,.131,'Rust')
            railing(g.child(d=-.657,z=4.529),w,.196,'Guards')
            g.box(-3.007,-.17,5.041,2.117,.278,1.183,'Casing')
            glass(g.child(-3.013,-.331,5.076),1.864,.87,7,3,rng,True)
    # The sawtooth in the roofline, clerestories and the museum's slender railing.
    top = f.child(-.63,.317,h+.071)
    frame_grid(top,11.641,4.311,1.481,10,1,'Dark clinker')
    for x in (-4.514,-1.526,1.526,4.514):
        glass(top.child(x,-2.247,.693),2.557,.773,11,3,rng)
    for s in (-1,1):
        glass(top.child(5.937*s,.0,.719,90.*s),3.813,.737,17,3,rng)
        railing(top.child(d=s*2.093,z=1.574),11.703,.211,'Steel')
        railing(top.child(s*5.819,.0,1.574,90.),4.283,.211,'Steel')
    for i in range(7):
        q = top.child(-4.713+i*1.57,.309,1.557)
        q.box(.0,.0,.087,.914,1.317,.183,'Tin sheet')
        for k in (-1,1):
            q.prism([(-.437,.0),(.437,.0),(.437,.231),(-.437,.071)],
                    k*.61,.063,'Steel')
        q.beam((-.446,.0,.071),(.447,.0,.237),.024,1.237,'Display')
    # The unmistakable diagonal rises to the former +24 m level.
    rise,run,angle = 4.464,9.301,10.913
    q = yard.child(1.311,-5.147,.0,angle,name='Kohlenwäsche • Rolltreppen')
    rolling_stair(q,run,rise,rng)
    balcony = yard.child(10.846,-2.987,rise)
    balcony.box(.0,.0,.027,2.417,1.394,.149,'Corten')
    balcony.box(.0,.0,.894,2.417,1.394,.163,'Carbon panels')
    balcony.box(.569,.0,.483,.369,1.217,.731,'Amber glass')
    balcony.light('Museumseingang',(.491,-.797,.391),2.669,.381,'ffb356')
    for s in (-1,1):
        balcony.box(1.157*s,-.061,.454,.074,1.276,.804,'Shaft paint')
    for j in range(8):
        p = yard.child(1.726+rng.random()*1.637,-6.961+rng.random()*.78,
                       turn=rng.uniform(-86.,114.))
        visitor(p,rng)


def loading_bridge(f,w,rise=.0,enclosed=False,supports=()):
    """A Warren truss with a walk on either side of the belt."""
    n = max(4,2*round(w/1.47))
    def point(t,d,z):
        return w*t,d,z+t*rise
    f.beam(point(.0,.0,.0),point(1.,.0,.0),.091,.867,'Mill scale')
    f.beam(point(.0,.0,.106),point(1.,.0,.106),.087,.493,'Tar')
    for side in (-1,1):
        d = .42*side
        for z in (-.019,.646):
            a,b = point(.0,d,z),point(1.,d,z)
            f.beam(a,b,.071,.089,'Red steel')
            f.beam(point(.0,d,z+.039),point(1.,d,z+.039),.017,.123,'Red flange')
        for j in range(n):
            a,b = j/n,(j+1)/n
            z = .646 if j%2 else .0
            f.beam(point(a,d,z),point(b,d,.646-z),.053,.049,'Red steel')
            f.box(*point(a,d,z),.133,.067,.107,'Oxide')
            if not j%2:
                f.box(*point(a,d,.337),.039,.047,.671,'Red flange')
            if enclosed:
                g = d*.891
                f.face([point(a,g,.013),point(b,g,.013),
                        point(b,g,.617),point(a,g,.617)],'Carbon panels')
                f.box(*point(a,g,.391),.019,.051,.539,'Grey seams')
            else:
                f.box(*point(a,d,.739),.014,.031,.191,'Guards')
        if not enclosed:
            f.beam(point(.0,d,.841),point(1.,d,.841),.017,.023,'Handrail')
    for j in range(n+1):
        f.box(*point(j/n,.0,.117),.056,.673,.131,'Boilerplate')
        f.box(*point(j/n,.0,.647),.046,.874,.041,'Red steel')
    if enclosed:
        f.beam(point(.0,.0,.683),point(1.,.0,.683),.047,1.011,'Tin sheet')
    for u,h in supports:
        q = f.child(u,.0,u*rise/w)
        length = h+u*rise/w
        q.box(.0,.0,-.143,.374,1.451,.271,'Red steel')
        for s in (-1,1):
            q.box(.0,s*.543,-length+.156,.513,.381,.317,'Concrete')
            q.box(.0,s*.543,-length*.5,.141,.114,length,'Mill scale')
            q.tube((.0,.516*s,-length*.314),(.0,-.516*s,-length*.916),
                   .031,'Oxide',n=4)
            for a in (-1.,1.):
                q.beam((.0,.543*s,-.61),(a*.446,.543*s,-.071),
                       .074,.071,'Red steel')


def utility(f,w,b,h,levels,rng,*,mat='Brick infill',clerestory=True):
    """Coal handling buildings, with continuous ribbons of factory glazing."""
    n = max(2,round(w/2.41))
    frame_grid(f,w,b,h,n*2,levels,mat)
    for j in (0,1,3):
        span,depth = (w,b) if j==0 else (b,w)
        m = n if j==0 else max(2,round(b/2.619))
        bay = span/m
        g = spoke(f,depth*.5+.067,j*pi*.5)
        for k in range(m):
            x = bay*(k+.5-.5*m)
            for i in range(levels):
                if i==0 and j==0 and k==0:
                    personnel_door(g.child(x),rng,.694,min(1.217,h/levels*.831))
                    continue
                z = h*(i+.5)/levels
                yy = h*.541/levels
                glass(g.child(x,.0,z),bay-.214,yy,
                      max(4,round(bay/.334)),max(2,round(yy/.307)),rng,
                      j==0 and rng.random()<.414)
        g.box(.0,-.091,h,.181+span,.173,.097,'Shaft paint')
    # A projecting high truss, dark roof strips and ridge lanterns.
    t = f.child(z=h+.076)
    if clerestory:
        for j in range(n):
            x = w*((j+.5)/n-.5)
            q = t.child(x)
            q.box(.0,.0,.137,.791,.693*b,.273,'Iron angle')
            q.box(.0,.0,.224,.674,.697*b,.124,'Muted blue')
            q.box(.0,.0,.297,.88,.736*b,.063,'Tin sheet')
    for side in (-1,1):
        x = w*.434*side
        q = t.child(x,.347*b)
        q.tube((.0,.0,.0),(.0,.0,.716),.134,'Tin sheet',n=9)
        q.tube((.0,.0,.71),(.0,.0,.87),.207,'Boilerplate',.064,n=9)


def stack(f,h,r,banded=False):
    """Tapered flues with iron hoops and a small maintenance gallery."""
    profile(f,[(.0,r*1.134),(.113*h,r*1.134),(.139*h,r),
               (.981*h,r*.67),(h,r*.746),(h,r*.517),(.913*h,r*.493)],
            'Stack brick',24)
    f.tube((.0,.0,h*.916),(.0,.0,.937*h),r*.533,'Tar',n=18)
    for j in range(11):
        z = h*(.17+j*.077)
        s = (1.-.33*(z/h-.139)/.842)*r+.017
        profile(f,[(z,s-.046),(z,s),(z+.017,s),(z+.024,s-.029)],'Old iron',20)
    if banded:
        for j in range(2):
            z = .729+.117*j
            profile(f,[(z*h,r*(.829-.043*j)),((z+.057)*h,r*(.817-.043*j))],
                    'Pale courses',20)
    z = h*.869
    profile(f,[(z,r*.691),(z,r*1.343),(z+.066,r*1.343),(z+.066,r*.69)],
            'Old iron',20)
    for j in range(20):
        a,b = j*pi*.1,(j+1)*pi*.1
        f.tube(radial(1.277*r,a,z),radial(1.277*r,a,z+.197),.011,'Old iron',n=4)
        f.tube(radial(1.277*r,a,z+.197),radial(1.277*r,b,z+.197),.011,'Old iron',n=4)
    f.lump(.0,-r*.624,h+.041,.041,.043,.059,'Brake light',n=6)


def converter():
    rng = Random(1934)
    f = yard.child(name='Fördermaschinenhaus')
    utility(f.child(-10.921,-.553),6.497,5.616,4.497,2,rng,mat='Sinter brick')
    utility(f.child(-10.671,6.779),7.363,4.357,5.371,3,rng,mat='Coke brick')
    utility(f.child(-5.151,6.373),2.877,3.747,4.196,2,rng,
            mat='Brick infill',clerestory=False)
    # Loading gallery, a long run of daylight through the triangulated truss.
    loading_bridge(f.child(-8.447,-2.471,2.031),5.617,.08,supports=((1.794,2.031),))
    loading_bridge(f.child(2.874,-2.013,2.657),3.523,1.747,True)
    loading_bridge(f.child(-7.389,4.973,3.117),7.832,1.66,True)
    utility(f.child(.681,6.043),3.647,4.253,4.719,2,rng,mat='Sinter brick')
    utility(f.child(3.957,7.117),2.447,2.414,3.837,2,rng,mat='Dark clinker')
    g = f.child(-14.917,1.356)
    stack(g,8.316,.589)
    stack(f.child(-5.361,9.571),6.331,.447)
    ladder(f.child(-7.564,-.136,.176,90.),4.544,.183,True)
    ladder(f.child(6.103,.143,.176,-90.),6.381,.183,True)
    for x in (-12.671,-9.641):
        f.light('Maschinenhaus',(x,-3.847,1.187),1.944,.391,'ffc083')
    # Ribbed ducts tying the boiler and converter to the washery.
    for j in range(3):
        d = 2.911+.183*j
        f.line([(-10.174,d,1.074),(-10.174,d,2.857),
                (-4.341,d,2.857),(-4.341,d,2.471),(6.631,d,2.471)],
               .081,'Rust' if j==1 else 'Boilerplate',n=8)
    for x in (-9.327,-6.727,-3.476,.0,3.876):
        q = f.child(x,3.097)
        z = 2.733 if x<-4.4 else 2.367
        q.box(.0,.0,z,.171,1.036,.11,'Oxide')
        for s in (-1,1):
            q.box(.0,.414*s,z*.5,.103,.089,z,'Rust')
            q.box(.0,.414*s,.134,.271,.214,.274,'Concrete')


def tetrahedron(h):
    """Bottrop's open pyramid of steel tubes, on concrete posts."""
    b = city_parts()
    side, foot = 1.03*h, .15*h
    base = [(side/sqrt(3.)*sin(a),-side/sqrt(3.)*cos(a),foot) for a in (.3,.3+pi*2/3,.3+pi*4/3)]

    def cell(p, k):
        if k:
            for q in p:
                cell([tuple((u+v)/2 for u,v in zip(q,r)) for r in p],k-1)
            return
        for i in range(4):
            for j in range(i):
                b.tube(p[i],p[j],.012*h,'6d7a84',n=4)
    cell(base+[(0.,0.,h)],2)
    for i,p in enumerate(base):
        b.tube(p,(0.,0.,h),.021*h,'7d8a94',n=5)
        b.tube(p,base[i-1],.021*h,'7d8a94',n=5)
        b.vertical(p[0],p[1],0.,foot,.03*h,'a59d92',n=8)
    for z,w in ((.36,.21),(.55,.15),(.67,.11)):
        b.block(0.,0.,z*h,w*h,w*h,.022*h,'59656d')
    # Yellow tubes of light trace the uppermost cell after dark.
    neon = [tuple((u+v)/2 for u,v in zip(p,(0.,0.,h))) for p in base]
    for i,p in enumerate(neon):
        b.tube(p,(0.,-.02*h,h),.011*h,bd._spark('ffd45a',6.),n=4)
        b.tube(p,neon[i-1],.011*h,bd._spark('ffd45a',6.),n=4)
    return b


def heap(w, l, h, steps, crown='7d756d', seed=1):
    """A spoil heap: planted banks, a gravel berm on every step and a bare crown."""
    b, rng = city_parts(), Random(seed)
    phase = [rng.uniform(0.,2*pi) for _ in range(3)]

    def ring(r, z):
        k = [1+.045*sin(2*a+phase[0])+.03*sin(3*a+phase[1])+.018*sin(5*a+phase[2])
             for a in (i*pi/32 for i in range(64))]
        return [(.5*w*r*q*cos(i*pi/32),.5*l*r*q*sin(i*pi/32),z) for i,q in enumerate(k)]
    lawn = [bd._matter(t,shade=.76,grain=1.1) for t in ('6b8347','78894b','5c7842')]
    shrubs = [bd._matter(t,shade=.6,grain=3.) for t in ('3f5a34','4f6a38','66803f')]
    r, step = 1., .56/steps
    rings(b,[ring(1.12,-.5*h),ring(1.,.0)],lawn[1],False)
    for i in range(steps):
        low, high = h*i/steps, h*(i+1)/steps
        rings(b,[ring(r,low),ring(r-.68*step,high)],lawn[i%3],False)
        for _ in range(round(46*r)):
            a, t = rng.uniform(pi,2*pi), rng.random()
            q, s = r-.68*step*t, h*rng.uniform(.045,.1)
            x, y, z = .5*w*q*cos(a), .5*l*q*sin(a), low+(high-low)*t
            lathe(b,x,y,[(z,.5*s),(z+.7*s,s),(z+1.7*s,.2*s)],rng.choice(shrubs),5)
        r -= .68*step
        rings(b,[ring(r,high),ring(r-.32*step,high)],bd._matter('b3a68e',shade=.86),False)
        r -= .32*step
    rings(b,[ring(r,h),ring(.8*r,1.1*h),ring(.4*r,1.16*h),ring(.02,1.17*h)],bd._matter(crown,shade=.8,grain=1.3))
    return b


def nordstern(h):
    """The brick winding tower of Horst with its glass storeys and the blue-haired Hercules."""
    b = city_parts()
    w, wall = .36*h, bd.facade('9a4a32',.055*h,.052*h,pane=(.42,.62),frame='6d3527',lit=.2)
    glass = bd.facade('8397a3',.045*h,.045*h,pane=(.88,.8),frame='c4ccd0',lit=.62)
    b.block(.0,.0,.33*h,w,.72*w,.66*h,wall)
    b.block(.62*w,.05*w,.27*h,.5*w,.5*w,.54*h,wall)
    b.block(.0,.0,.735*h,w*1.03,.75*w,.15*h,glass)
    b.block(.0,.0,.815*h,w*1.06,.78*w,.014*h,'dfe2e0')
    b.block(-.64*w,.0,.42*h,.16*w,.2*w,.84*h,'c9c4bb')
    for s in (-1,1):
        b.tube((s*.035*h,.0,.82*h),(s*.022*h,.0,.89*h),.017*h,'e9e4da',n=5)
    b.tube((.0,.0,.885*h),(.0,.0,.955*h),.034*h,'e9e4da',.026*h,n=6)
    b.tube((.03*h,.0,.945*h),(.058*h,.0,.9*h),.012*h,'e9e4da',n=4)
    lathe(b,.0,.0,[(.95*h,.012*h),(.972*h,.022*h),(h,.008*h)],'3f6fb4',7)
    return b


def double_arch(w):
    """The leaning red twin arches of the footbridge over the canal in the Nordsternpark."""
    b = city_parts()
    b.block(.0,.0,.105*w,w*1.12,.085*w,.018*w,'d9d2c6')
    for s in (-1,1):
        arch = [(.5*w*cos(a),s*(.05+.075*sin(a))*w,(.09+.27*sin(a))*w) for a in (pi*i/16 for i in range(17))]
        for p,q in zip(arch,arch[1:]):
            b.tube(p,q,.0145*w,'d8402a',n=5)
        for p in arch[2:-2]:
            b.tube(p,(p[0],s*.042*w,.105*w),.0035*w,'d8402a',n=3)
        b.block(s*.53*w,.0,.045*w,.05*w,.12*w,.13*w,'b8aa98')
    for i in range(9):
        b.block((i-4)*.12*w,-.045*w,.13*w,.012*w,.012*w,.012*w,'honey')
    return b


def barge(l):
    """A motor barge deep in the water with coal under its open hatches."""
    b = city_parts()
    side = [(-.5,-.045),(-.47,-.058),(.4,-.058),(.47,-.036),(.5,.0),(.47,.036),(.4,.058),(-.47,.058),(-.5,.045)]
    rings(b,[[(x*l*k,y*l*k,z*l) for x,y in side] for z,k in ((-.02,.97),(.034,1.),(.042,1.))],'2e4357')
    b.block(-.02*l,.0,.05*l,.68*l,.088*l,.022*l,'b8b4a8')
    for i in range(5):
        b.block((-.29+.135*i)*l,.0,.062*l,.12*l,.076*l,.012*l,'3b3a3d')
    b.block(-.43*l,.0,.06*l,.09*l,.082*l,.045*l,'f0ece2')
    b.block(-.425*l,.0,.097*l,.055*l,.06*l,.034*l,'f0ece2')
    b.block(-.397*l,.0,.1*l,.004*l,.05*l,.018*l,'honey')
    for y in (-.031,.031):
        b.block(-.425*l,y*l,.1*l,.04*l,.002*l,.018*l,'cool')
    b.block(.45*l,.0,.07*l,.005*l,.005*l,.06*l,'e8e2d4')
    return b


def emscher():
    """North-west from the shaft: Katernberg, the canal, then heaps and power stations."""
    rng = town.rng

    def quarter(x, d):
        if d < 27.8:
            return 'copse'
        if d < 38.:
            return 'villas' if rng.random() < .8 else 'park'
        if d < 47.5:
            return 'field'
        return rng.choice(('copse','villas','quarter','park','industry','villas'))
    # The washery hides the first rows, even in the last tab with the phone tilted.
    def seen(x, d):
        u = town.lens.see(x,d,.0)[0]
        return d > (35. if 4.6 < u < 11.4 else 23.4)
    town.river([(-60.,48.),(-32.,49.),(-12.,51.),(8.,56.),(30.,64.),(60.,74.)],7.8,trees=False)
    town.put(double_arch(9.),-19.,49.8,1.2,name='Doppelbogenbrücke',sink=.4,flood=.3)
    town.put(bd.church(5.6,1,wall='8a4634',trim='b8705a',roof='6d3a30',cap='5d6a66',head='tent',nave=.9),
             *town.spot(19.6,.452),.55,name='Bergmannsdom',flood=.25)
    town.put(nordstern(4.1),*town.spot(12.4,.4085),.35,name='Nordsternturm',haze=.2,flood=.25)
    town.fill(quarter,walls=('9c4f38','ad5f45','b8704f','d9c3a0','c9ab88','e6dcc8'),
              roofs=('8a4030','6e3a30','a35440','564a50','4b4650'),trees=('4f6d35','67833d','3f5d33','86984a','97a04c'),
              floors=(2,2,3),leafy=.5,lit=.3,lamps=0,paving='8d8a74',crops=('8aa052','7a9749','9aa95a'),apron=.5,where=seen)
    town.stats()
    canal = bd._fade(surface('Kanalwasser','3f7596',.12,texture=('2b5f7c',(.35,1.3,1.),.004)),town.haze,town.sky,.6)
    for ob in list(sc.objects):
        if ob.name.startswith('Katernberg • river'):
            ob.data.materials[0] = canal
    x, d = town.spot(-6.5,.4236)
    bd.put(barge(6.8),'Binnenschiff',x,d,town.ground(x,d)-.43*town.size(d),-.09,haze=.1)

    def far(parts, name, u, top, d, turn=.0, **look):
        x, z = town.lens.at(u,top,d)
        bd.put(parts,name,x,d,z,turn,paint=True,**look)
    bd.hills('Haard',[(-31,.5),(-22,.8),(-15,.6),(-8,.8),(-1,.55),(5,.85),(12,1.05),(18,.85),(24,1.),(31,.6)],
             d=124.,foot=.4005,haze=.42,detail=.6)
    far(heap(12.6,10.,2.15,4,'8a8462',3),'Halde Beckstraße',-6.7,.3985,110.,haze=.24)
    far(tetrahedron(2.75),'Tetraeder',-6.45,.3718,110.,haze=.14,flood=.35)
    far(heap(10.6,10.,1.95,3,'77706c',8),'Schurenbachhalde',3.7,.4005,102.,haze=.16)
    plate = city_parts()
    plate.add([(x+.035*z,y,z) for z in (.0,1.1) for y in (-.04,.04) for x in (-.15,.15)],
              ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'6b3f30')
    far(plate,'Bramme',3.5,.3735,102.,haze=.08,flood=.4)
    for u,h,r in ((6.75,4.9,.14),(7.45,4.5,.14),(8.95,3.8,.12)):
        far(bd.chimney(h,r=r),'Scholven',u,.3995,118.,haze=.3)
    for u in (7.05,8.3):
        far(bd.cooling_tower(2.7,steam=3.1),'Scholven • Kühlturm',u,.3995,117.,haze=.32)
    far(bd.gasometer(3.1,tone='5f5a5e'),'Gasometer Oberhausen',-16.3,.3995,112.,haze=.26)
    far(bd.chimney(3.4,tone='9a5a44',bands=None,steam=3.),'Kokerei Prosper',-12.9,.3995,111.,haze=.26)
    twin = heap(8.6,8.,1.2,2,'6f6a6b',5)
    for s in (-1,1):
        lathe(twin,s*1.05,.0,[(1.25,1.15),(2.35,.03)],bd._matter('6f6a6b',shade=.8,grain=1.3),4,.5)
    far(twin,'Rungenberghalde',17.,.4,112.,haze=.3)


def coke_works():
    """A line of flues, lit oven doors and a crossing belt on the left skyline."""
    rng = Random(1961)
    f = yard.child(-19.41,17.183,name='Kokerei')
    frame_grid(f,25.473,3.713,2.417,33,3,'Dark clinker')
    for i in range(52):
        q = f.child((i-25.5)*.476,-1.917,.0)
        q.box(.0,.0,1.317,.354,.147,1.894,'Old iron')
        for s in (-1,1):
            q.box(s*.211,-.133,1.213,.071,.133,2.747,'Oxide')
        q.box(.0,-.096,1.296,.211,.114,1.453,'Mill scale')
        q.box(.0,-.176,1.917,.33,.053,.074,'Red steel')
        q.box(.0,-.139,.341,.217,.247,.147,'Amber glass' if i%5==3 else 'Corten')
    for j in range(6):
        g = f.child(-10.543+j*4.379,2.786)
        # The flues on the battery chimney line have matching section and cap.
        stack(g,7.953,.421,True)
        g.light('Kokerei',(.0,-.847,3.667),4.719,.347,'ff5231',(.0,.0,6.117))
        p = f.child(-10.043+j*4.127,-2.611,2.341)
        p.light('Ofen',(.0,.0,.0),3.114,.392,'ff571e')
        p.light('Laufsteg',(.0,-.931,-1.813),2.996,.461,'3a61ff')
    for s in (-1,1):
        g = f.child(6.316*s,.0,2.47)
        frame_grid(g,1.441,2.33,1.811,3,2,'Brick infill')
        glass(g.child(d=-1.23,z=1.167),1.173,.614,5,3,rng,True)
    loading_bridge(f.child(-12.436,-1.007,3.036),24.891,.0,True)
    loading_bridge(f.child(9.771,-1.627,3.426,-23.14),9.716,.894,True,
                   supports=((2.767,3.426),(7.876,3.426)))
    q = yard.child(-1.346,12.103)
    frame_grid(q,3.494,3.741,4.784,4,3,'Brick infill')
    for z in (1.343,2.719,4.041):
        glass(q.child(d=-1.951,z=z),2.771,.619,9,3,rng,z<2.)
    q.box(.0,.0,5.086,2.111,1.984,.571,'Carbon panels')
    loading_bridge(yard.child(-.443,12.371,3.361),14.116,.51,True,
                   supports=((4.173,3.361),(10.617,3.361)))


def field_level(x,d):
    return plaza-.113+.024*sin(x*1.11+.397*d)+.028*cos(.361*x-.741*d)


def earth():
    def ground(i,j):
        x,d = (i-47.5)*1.172,-118.713+j*1.1463
        return city.p(x,d,field_level(x,d))
    grid_mesh('Field',95,100,ground,'Meadow')
    f = yard.child(name='Zechenplatz')
    f.box(.0,-7.443,-.106,99.73,.173,.217,'Concrete')


def route(t,branch=0):
    """A shallow reverse curve and two tangential switches in the abandoned yard."""
    x = -1.637-.173*t+4.217*sin(.0687*(t-6.))
    if branch==2:
        return 13.614-.143*t+.741*sin(.079*t+.239)
    if branch:
        origin,length,spread = (12.691,28.319,-11.416) if branch<0 else (19.177,24.871,7.319)
        u = max(.0,min(1.,(t-origin)/length))
        x += spread*u*u*(3.-2.*u)
    return x


def track_pos(t,which):
    x = route(t,which)
    slope = (route(t+.031,which)-route(t-.031,which))/.062
    return x,atan2(slope,1.)


def track(t,which,name,z=.0):
    x,a = track_pos(t,which)
    return yard.child(x,-t,z,180.*a/pi,name)


def ballast(f,start,end,which):
    """Stone shoulders spread beneath the wooden sleepers. The outer stones
    disappear into the tussocks rather than ending on an exposed mesh edge.
    """
    n = ceil((end-start)/.343)
    height = .003*(which+1)
    section = ((-.621,-.201),(-.414,-.017),(-.326,height),
               (.326,height),(.414,-.017),(.621,-.201))
    vs,faces = [],[]
    for j in range(n+1):
        t = start+(end-start)*j/n
        x,a = track_pos(t,which)
        for k,(u,z) in enumerate(section):
            vs.append((x+cos(a)*u,-t+sin(a)*u,z))
            if j and k:
                index = len(vs)-1
                faces.append((index-7,index-1,index,index-6))
    f.shape(vs,faces,'Ballast' if which!=2 else 'Cinders')


def steel_rail(f,start,end,which,s):
    n = ceil((end-start)/.294)
    # Model the base, narrow web and polished head as separate continuous strips.
    section = ((-.026,.039),(-.026,.048),(-.009,.051),(-.009,.071),
               (-.019,.071),(-.019,.087),(.019,.087),(.019,.071),
               (.009,.071),(.009,.051),(.026,.048),(.026,.039))
    points = []
    for j in range(n+1):
        t = start+(end-start)*j/n
        x,a = track_pos(t,which)
        v = min(1.,(t-start)*.976) if which in (1,-1) else 1.
        u = s*.189
        points.append([(x+(u+v*w)*cos(a),-t+(u+v*w)*sin(a),
                        z+.002*which+.007*(v-1.)) for w,z in section])
    for j in range(n):
        a,b = points[j],points[j+1]
        for k in range(len(section)-1):
            mat = 'Steel' if k==5 else 'Rail steel' if 3<=k<=7 else 'Mill scale'
            f.face([a[k],b[k],b[k+1],a[k+1]],mat)


def stop_block(f):
    for s in (-1,1):
        d = .189*s
        f.tube((d,-.231,.063),(d,.173,.417),.036,'Red steel',n=4)
        f.tube((d,.241,.071),(d,.173,.417),.031,'Red steel',n=4)
    f.box(.0,.191,.397,.771,.114,.141,'Shaft paint')
    for j in (-1,0,1):
        f.box(j*.294,.126,.397,.111,.031,.117,'White paint')
    f.box(.0,.206,.537,.034,.039,.224,'Guards')
    f.box(.0,.191,.676,.173,.044,.149,'Ivory')
    f.box(.0,.159,.679,.131,.023,.046,'Scarlet')


def rails():
    rng = Random(1941)
    f = yard.child(name='Gleispark • Gleiskörper')
    rails = yard.child(name='Gleispark • Walzstahl')
    for j,start,end in ((0,7.691,104.),(-1,13.777,97.),
                        (1,20.216,101.),(2,7.711,42.731)):
        ballast(f,start,end,j)
        for s in (-1,1):
            steel_rail(rails,start,end,j,s)
        t = start+.073
        while t<end:
            if j in (0,2) or abs(route(t,j)-route(t))>.583:
                g = track(t,j,'Gleispark • Schwellen')
                w = .673 if j or min(abs(t-15.439),abs(t-22.737))>2.047 else 1.091
                g.box(.0,.0,.017,w,rng.uniform(.059,.076),.049,
                      rng.choice(('Sleeper','Sleeper','Mill scale','Walnut')))
                if t<36.741:
                    for s in (-1,1):
                        g.box(.189*s,.0,.043,.094,.063,.013,'Old iron')
            # Space the sleepers along the rails, including the diverging
            # curve where a step in depth covers more ground.
            t += .169*cos(track_pos(t,j)[1])
    for t,j in ((7.746,0),(7.797,2)):
        stop_block(track(t,j,'Gleispark • Prellböcke'))
    stop_block(track(42.61,2,'Gleispark • Prellböcke').child(turn=180.))
    for t,j in ((14.347,-1),(21.719,1)):
        p = track(t,0,'Gleispark • Weichenantriebe')
        p.box(.737*j,.0,.086,.244,.427,.211,'Corten')
        p.tube((.737*j,.0,.137),(.737*j,.0,.679),.019,'Cast iron',n=6)
        p.box(.737*j,.0,.616,.176,.176,.193,'Guards')
        p.box(.737*j,-.094,.616,.074,.023,.161,'Opal')
        p.tube((.0,.0,.047),(.741*j,.0,.047),.014,'Steel',n=5)
    for t in (8.976,9.943,11.164,12.366):
        q = track(t,0,'Gleispark • Rangierweg')
        q.box(.0,.0,.017,1.141,.227,.071,'Oak')
        q.box(.0,.0,.066,.247,.226,.037,'Oak')


def hopper(f,rng,loaded=True):
    """Small end-tipping coal tub, with a riveted hopper and two wheelsets."""
    f.box(.0,.0,.294,.47,1.431,.086,'Old iron')
    for d in (-.461,.461):
        f.tube((-.276,d,.183),(.276,d,.183),.031,'Steel',n=8)
        for s in (-1,1):
            x = .189*s
            p = f.child(x,d,.183,90.*s)
            hoop(p,.099,.029,.046,'Rail steel',16)
            p.tube((.0,-.017,.0),(.0,.017,.0),.077,'Old iron',n=10)
            p.tube((.0,-.051,.0),(.0,.051,.0),.047,'Rust',n=8)
            f.box(.233*s,d,.223,.063,.12,.147,'Oxide')
    for d in (-.733,.733):
        f.box(.0,d,.319,.627,.119,.129,'Red steel')
        f.tube((.0,d,.336),(.0,d*1.193,.336),.031,'Steel',n=6)
        f.tube((.0,d*1.179,.336),(.0,d*1.211,.336),.086,'Old iron',n=7)
    for s in (-1,1):
        x = .331*s
        outline = [(-.497,.334),(.497,.334),(.73,.904),(-.73,.904)]
        q = f.child(x=x,turn=90.*s)
        q.prism(outline,-.023,.046,'Wagon')
        q.box(.0,.0,.919,1.553,.079,.059,'Corten')
        for k in (-1,1):
            q.beam((k*.483,-.027,.367),(k*.717,-.027,.889),.049,.063,'Rust')
            q.box(k*.214,-.039,.637,.044,.031,.526,'Mill scale')
        q.box(.0,-.044,.719,.297,.021,.131,'Ivory')
        for r in range(4):
            q.box((r-1.5)*.044,-.057,.713,.019,.013,.077,'Tar')
        f.tube((x,-.469,.307),(x,.469,.307),.061,'Boilerplate',n=7)
        f.face([(-.331,s*.497,.334),(.331,s*.497,.334),
                (.331,s*.731,.911),(-.331,s*.731,.911)],'Rust')
    f.box(.0,.0,.353,.661,1.07,.051,'Anthracite')
    if loaded:
        f.box(.0,.0,.681,.616,1.142,.37,'Tar')
        for j in range(67):
            a = rng.uniform(-.261,.261)
            b = rng.uniform(-.587,.581)
            z = .991-.418*abs(a)-.139*abs(b)
            r = rng.uniform(.049,.144)
            f.lump(a,b,z,r,r,r*.826,rng.choice(('Anthracite','Tar','Slate')),rng,n=5,bands=2)


def wagons():
    rng = Random(1952)
    f = yard.child(name='Gleispark • Förderwagen')
    for branch,cars in ((-1,(22.147,23.794,25.396)),(2,(14.741,16.637))):
        previous = None
        # Top of rail plus wheel radius, less the axle height in the tub.
        z = .087+.002*branch+.099-.183
        for i,t in enumerate(cars):
            # Fit the rigid wheelbase to the chord between its two axles.
            _,a = track_pos(t,branch)
            dt = .461*cos(a)
            first,last = route(t-dt,branch),route(t+dt,branch)
            x,a = .5*(first+last),atan2(last-first,2.*dt)
            p = f.child(x,-t,z,180.*a/pi)
            hopper(p,rng,i<2 if branch<0 else i>0)
            if previous:
                # The short drawbar pivots between the two buffer heads.
                pin = x-.86*sin(a),-t+.86*cos(a),z+.336
                f.tube(previous,pin,.027,'Steel',n=6)
            previous = x+.86*sin(a),-t-.86*cos(a),z+.336


def cube_face(f,w,rng,n,entrance=False):
    """Lay out a field of differently sized square openings and build the
    actual concrete reveals. All the windows share one glazing plane.
    """
    panes = []
    if entrance:
        panes.append((-.113,.073,1.813,1.493))
    sizes = (1.136,.864,.633,.414,.244)
    for j in range(n):
        for k in range(200):
            size = sizes[min(4,(j*5)//n+k//35)]
            x = round(rng.uniform(-.5*(w-size)+.149,.5*(w-size)-.149)*27.)/27.
            z = round(rng.uniform(.231,w-.23-size)*27.)/27.
            if all(abs(x-u)>(s+size)*.5+.107 or z>v+t+.107 or z+size<v-.107
                   for u,v,s,t in panes):
                panes.append((x,z,size,size))
                break
    levels = sorted({.0,w,*(z for _,z,_,_ in panes),*(z+h for _,z,_,h in panes)})
    for a,b in zip(levels,levels[1:]):
        gaps = sorted((x-s*.5,x+s*.5) for x,z,s,h in panes
                      if z<=a+.00001 and z+h>=b-.00001)
        left = -.5*w
        for right,end in gaps+[(w*.5,w*.5)]:
            if right-left>.001:
                panel(f,(right+left)*.5,.0,(a+b)*.5,right-left,b-a,'Sichtbeton')
            left = end
    for x,z,s,h in panes:
        p = f.child(x,.0,z+h*.5)
        outline = [(-s*.5,-h*.5),(s*.5,-h*.5),(s*.5,h*.5),(-s*.5,h*.5)]
        for (u,a),(v,b) in zip(outline,outline[1:]+outline[:1]):
            p.face([(u,.0,a),(v,.0,b),(v,.114,b),(u,.114,a)],'Concrete')
        if h>1.3:
            glass(p.child(d=.103),s,h,4,3,rng,True)
        else:
            panel(p,.0,.113,.0,s,h,pane(rng))
            for side in (-1,1):
                p.box(.459*s*side,.103,.0,.024,.021,h,'Steel')
                p.box(.0,.106,.469*h*side,s,.021,.026,'Steel')


def school():
    """The pale SANAA cube across the court breaks up the older brick grid."""
    surface('Sichtbeton','ded9d4',.779,texture=('ada59e',(4.1,3.9,6.),.027))
    rng = Random(2005)
    f = yard.child(26.934,1.624,.0,11.381,name='SANAA')
    w = 6.436
    for j in range(4):
        cube_face(spoke(f,.5*w,j*pi*.5),w,rng,(34,32,34,34)[j],not j)
    f.box(.0,.0,.091,w-.127,w-.127,.187,'Stone')
    f.box(.0,.0,w-.177,w-.046,w-.046,.069,'Pale courses')
    p = f.child(z=w-.137)
    p.box(-.346,.497,.234,2.314,1.414,.486,'Zinc')
    p.box(-.346,.497,.473,2.423,1.519,.061,'Tin sheet')
    for x in (-2.03,.0,2.03):
        p.box(x,-1.746,.037,1.472,1.079,.097,'Concrete')
        p.box(x,-1.746,.103,1.377,.996,.019,'Display')
    for s in (-1,1):
        q = f.child(1.456*s,-3.773)
        q.box(.0,.0,.167,.137,.113,.387,'Steel')
        q.box(.0,.0,.374,.121,.121,.079,'Lamp glass')
        q.light('Hochschule',(.0,.0,.47),1.437,.19,'ffdfa6')


def boiler_house():
    rng = Random(1928)
    f = yard.child(name='Kesselhaus')
    utility(f.child(-20.647,-1.347),7.513,5.931,5.727,3,rng,
            mat='Brick infill',clerestory=False)
    top = f.child(-20.647,-1.347,5.787)
    frame_grid(top,5.973,3.431,1.437,4,1,'Sinter brick')
    glass(top.child(d=-1.803,z=.676),5.397,.819,23,3,rng,True)
    for j in range(5):
        p = top.child((j-2)*1.183,.0,1.474)
        p.box(.0,.0,.103,.949,2.044,.253,'Carbon panels')
        p.box(.0,.0,.254,1.04,2.117,.057,'Tin sheet')
    utility(f.child(-19.306,6.189),6.717,4.071,3.047,2,rng,mat='Sinter brick')
    utility(f.child(-28.111,3.186),6.141,6.441,3.573,2,rng)
    utility(f.child(-13.719,-6.124),4.943,2.347,2.913,2,rng,clerestory=False)
    loading_bridge(f.child(-18.171,-4.146,3.482,-12.04),5.811,-1.041,True)
    for j in range(4):
        d = -5.19-.224*j
        f.line([(-22.839,d,1.237),(-22.839,d,2.041),(-20.157,d,2.041),
                (-19.481,d,1.677),(-15.516,d,1.677)],.09,
               ('Corten','Boilerplate','Rust','Industrial blue')[j],n=7)
    for x in (-22.813,-19.339,-16.831):
        q = f.child(x,-5.531)
        z = 1.934 if x<-22. else 1.561
        q.box(.0,.0,z,.193,1.271,.117,'Red steel')
        for side in (-1,1):
            q.box(.0,.521*side,z*.5,.127,.107,z,'Red steel')
            q.box(.0,.521*side,.137,.341,.264,.279,'Concrete')
    for x,d,h,r in ((-25.74,-4.763,5.816,.491),(-23.147,4.673,6.899,.437)):
        stack(f.child(x,d),h,r,True)


def workshop():
    rng = Random(1932)
    f = yard.child(name='Werkstatt')
    utility(f.child(19.964,-5.763),6.57,3.013,2.634,2,rng,mat='Brick infill')
    utility(f.child(24.941,8.634),8.344,4.397,3.616,2,rng,mat='Coke brick')
    utility(f.child(14.73,10.76),4.631,4.77,4.619,2,rng)
    for s in (-1,1):
        h = 4.976
        p = f.child(18.939+.919*s,9.141)
        profile(p,[(.0,.446),(.573,.729),(h,.729),(h+.241,.336)],
                'Tin sheet',18,closed=True)
        for z in (1.041,2.613,4.919):
            profile(p,[(z,.737),(z+.047,.737)],'Old iron',18)
        ladder(p.child(d=-.784),h,.169)
    loading_bridge(f.child(14.711,12.937,3.479,-12.77),7.413,-.643,
                   supports=((3.547,3.479),))


def birch(f,h,rng,width=.254,kind='Birch',rich=False):
    """Little silver birches on the railway ballast. White bark, dark flecks,
    asymmetric branches, drooping outer leaves and lighter new growth.
    """
    bark = 'Pale bark' if kind=='Birch' else 'Cork'
    q = f.child(name='Crown clusters • Birken')
    lean = rng.uniform(-.094,.097)
    def trunk(t):
        x = lean*t+.014*sin(pi*t*2.416)
        return x*h,.031*h*sin(pi*t*1.433),h*t
    for j in range(6):
        a,b = j*.153-.016,(j+1)*.153-.016
        wood = f if j<3 else q
        wood.tube(trunk(a),trunk(b),(.021-.017*a)*h,bark,(.021-.017*b)*h,n=7)
    if rich and kind=='Birch':
        for j in range(19):
            t = rng.uniform(.0,.741)
            x,d,z = trunk(t)
            r = h*(.024-.019*t)
            u = rng.uniform(-.357,.433)*pi
            b = rng.uniform(.311,1.476)
            wood = f if t<.443 else q
            wood.tube((x+sin(u-b*.5)*r,d-cos(u-b*.5)*r,z-.013),
                      (x+sin(u+b*.5)*r,d-cos(u+b*.5)*r,z+.017),
                      rng.uniform(.007,.029),'Cork',.009,n=4)
    base = rng.random()*pi
    n = 17 if rich else 9
    tips = Random(int(h*10137))
    for j in range(n):
        t = j/n
        a = base+2.39996*j
        r = h*width*rng.uniform(.674,1.149)*(1.-.694*t*t)
        start = trunk(.281+.483*t)
        target = trunk(.421+.529*t)
        x,d = target[0]+r*cos(a),target[1]+r*sin(a)
        z = target[2]+rng.uniform(-.071,.051)*h
        elbow = (.537*start[0]+.463*x,.527*start[1]+.473*d,start[2]+.671*(z-start[2]))
        if rich or not j%2:
            q.tube(start,elbow,h*.011,bark,.014,n=5)
            q.tube(elbow,(x,d,z),.019,'Cork',.007,n=4)
        shade = min(5,rng.randint(0,3)+round(t*2.411))
        mat = kind+' leaf %d'%shade
        size = h*width*rng.uniform(.417,.707)*(1.-.391*t)
        q.spray(x,d,z,size,size*.891,size*1.044,mat,rng,n=6 if rich else 5,close=rich)
        if not rich:
            for i in range(3):
                phi = a+i*2.094
                b = size*tips.uniform(.317,.547)
                p = (x+size*.713*cos(phi),d+size*.731*sin(phi),
                     z+size*tips.uniform(-.621,.827))
                m = kind+' leaf %d'%min(6,shade+tips.randint(0,1))
                q.lump(*p,b,b*.876,b*1.136,m,tips,n=5,bands=2)
                leaf(q,p,b*1.397,b*.317,phi,-b*.387,m)
        if rich:
            for i in range(4):
                phi = a+i*1.537
                b = size*rng.uniform(.281,.569)
                p = (x+size*.737*cos(phi),d+size*.727*sin(phi),
                     z+size*rng.uniform(-.817,.579))
                m = kind+' leaf %d'%max(0,min(6,shade+rng.randint(-1,1)))
                q.lump(*p,b,b*.839,b*1.279,m,rng,n=5,bands=2)
                for k in range(5):
                    u = phi+rng.uniform(-1.797,1.391)
                    v = (p[0]+b*cos(u),p[1]+b*sin(u),p[2]+rng.uniform(-b,b))
                    leaf(q,v,b*.933,.046,u,-b*rng.uniform(.014,1.374),m)


def pioneer_wood():
    rng = Random(1987)
    f = city.child(name='Gleispark • Stämme')
    # Frame the opening, keeping the lettering and the prow of the escalator clear.
    for x,d,h in (
            (-9.974,-8.941,4.749),(-8.451,-12.447,4.294),(-8.947,-12.703,3.507),
            (-8.016,-12.937,2.413),(-9.949,-16.516,3.671),(-10.437,-16.976,4.419),
            (-5.843,-9.341,1.654),(-6.103,-17.491,1.973),
            (11.271,-9.717,3.369),(10.773,-10.57,2.831),(9.134,-15.73,3.361),
            (8.613,-15.876,2.683),(8.968,-16.376,3.083),
            (-12.777,-24.76,4.633),(-11.873,-25.77,5.231),(-12.912,-25.24,3.416),
            (8.677,-23.197,4.691),(7.633,-24.61,3.317),
            (5.771,-26.966,3.116),(-14.997,-45.147,3.716),
            (-14.113,-45.76,4.291),(-13.941,-44.127,2.831),
            (1.069,-51.463,3.614),(.676,-51.914,3.351)):
        birch(f.child(x,d,field_level(x,d)),h,rng,.211,rich=True)
    for x,d,h in (
            (-25.251,-1.37,3.671),(-19.734,-6.811,3.141),
            (-18.91,-6.713,2.737),(-17.717,-6.51,3.791),
            (-10.191,-4.967,3.017),(-9.646,-5.373,2.817),
            (14.364,-5.773,3.207),(15.913,-6.379,2.743),
            (23.986,-3.371,3.727),(24.851,-3.671,3.461),
            (29.627,-3.149,3.714),(6.184,5.967,3.683),
            (-6.63,3.567,2.843),(-5.346,3.761,2.843),
            (-15.611,9.781,3.637),(1.139,8.837,2.99)):
        p = f.child(x,d,plaza)
        profile(p,((-.031,.367),(.093,.367),(.094,.336)),'Stone',12)
        profile(p,((.013,.331),(.087,.331)),'Meadow',12,closed=True)
        birch(p,h,rng,.261,kind=rng.choice(('Alder','Oak')),rich=True)
    # Beyond the near switch small clumps of alder have colonised the verge.
    for k in range(197):
        x,d = rng.uniform(-32.416,24.397),rng.uniform(-67.211,-9.716)
        if abs(world(x,d)[0])<12.764 and d>-29.531:
            continue
        if min(abs(x-route(-d,j)) for j in (-1,0,1,2))<1.231:
            continue
        h = rng.uniform(.969,3.323)
        birch(f.child(x,d,field_level(x,d)),h,rng,rng.uniform(.211,.371),
              rng.choice(('Birch','Oak','Alder')))
    for j in range(9):
        x,d = 31.771+2.119*(j%3),-1.741+3.174*(j//3)
        p = f.child(x,d+.791*sin(j*1.74),plaza)
        profile(p,((-.014,.427),(.067,.427),(.071,.363)),'Stone',10)
        profile(p,((.013,.357),(.056,.357)),'Meadow',10,closed=True)
        birch(p,rng.uniform(2.657,4.349),rng,.331,kind='Oak')


def meadow():
    """Alder scrub spreads over the sidings, with rosebay willowherb taking
    root in rubble and strips of tansy and yarrow spilling over the ballast.
    """
    rng = Random(1986)
    f = city.child(name='Ground cover • Gleispark')
    def clear(x,d,limit):
        return d< -7.617 and all(abs(x-route(-d,j))>limit for j in (-1,0,1,2))
    def tuft(x,d,height,shade,blades):
        base = (x,d,field_level(x,d)-.017)
        for j in range(blades):
            a = rng.uniform(.0,2.*pi)
            length = height*rng.uniform(.311,1.117)
            rise = height*rng.uniform(.331,1.361)
            leaf(f,base,length,rng.uniform(.063,.161)*height,a,rise,
                 'Grass leaf %d'%rng.randint(shade,shade+2))
    for j in range(2243):
        d = rng.uniform(-78.643,-7.641)
        x = rng.uniform(-26.411,25.163)+(d+17.)*.176
        if clear(x,d,.549):
            tuft(x,d,rng.uniform(.117,.394),rng.randint(0,4),rng.randint(5,9))
    # Edge growth is denser, with some of last year's yellow grass.
    for j,end in ((0,82.),(-1,61.),(1,81.),(2,42.73)):
        for s in (-1,1):
            t = 7.873 if j>=0 else 15.371
            if j==1:
                t = 23.481
            while t<end:
                t += rng.uniform(.21,.781)
                x = route(t,j)+s*rng.uniform(.523,1.279)
                if clear(x,-t,.494):
                    tuft(x,-t,rng.uniform(.169,.337),rng.randint(1,4),10)
    for j in range(461):
        d = rng.uniform(-75.737,-7.813)
        if j%2==0:
            branch = rng.choice((-1,0,1,2) if d>-41.61 else (0,1))
            x = route(-d,branch)+rng.choice((-1,1))*rng.uniform(.716,2.973)
        else:
            x = rng.uniform(-23.131,21.741)+(d+17.)*.176
        width = rng.uniform(.497,1.963)
        kind = rng.choice(('Yarrow','Yarrow','Tansy','Tansy','Mallow','Poppy','Vetch','Fireweed'))
        spike = kind in ('Mallow','Fireweed','Vetch')
        height = rng.uniform(.311,.456) if spike else rng.uniform(.227,.364)
        for k in range(rng.randint(8,26)):
            a = 2.39996*k
            r = width*sqrt(rng.random())
            u,v = x+.719*cos(a)*r,d+1.176*sin(a)*r
            if not clear(u,v,.561):
                continue
            z = field_level(u,v)
            h = height*rng.uniform(.577,1.211)
            p,q = u+.211*h*sin(a)+.036,v+.269*h*cos(a)
            radius = rng.uniform(.031,.069)
            tone = 'Grass leaf %d'%rng.randint(1,5)
            f.face([(u-.037,v,z-.029),(u+.033,v,z-.029),(p+.011,q,z+h),(p-.013,q,z+h)],tone)
            if k%3==0:
                tuft(u,v,.43*h,rng.randint(0,3),6)
            if spike:
                leaf(f,(p,q,z+.91*h),radius*.78,.897*radius,a+1.13,.393*h,kind)
                leaf(f,(p,q,z+.867*h),radius,.84*radius,a-.33,.276*h,kind)
            else:
                f.face([(p+radius*cos(i*pi*.4),q+radius*sin(i*pi*.4),
                         z+h+radius*cos(a+i*pi*.4)*.743) for i in range(5)],kind)


def bike(f,paint):
    r = .084
    for s in (-1,1):
        q = f.child(.137*s,z=r)
        hoop(q,r,.014,.021,'Enamel',12)
        for k in range(3):
            x,z = .081*cos(k*pi/3),.081*sin(k*pi/3)
            q.tube((-x,.0,-z),(x,.0,z),.003,'Tin',n=3)
    saddle,handlebars = (-.061,.0,.201),(.107,.0,.209)
    pedal = (-.029,.0,.074)
    f.line([(-.137,.0,r),saddle,pedal,(-.137,.0,r)],.009,paint,n=4)
    f.line([saddle,handlebars,pedal],.009,paint,n=4)
    f.tube((.137,.0,r),(.097,.0,.237),.009,'Tin',n=4)
    f.box(.091,.0,.234,.033,.107,.013,'Guards')
    f.box(-.061,.0,.211,.061,.041,.024,'Walnut')


def trailhead(f,side):
    # Orange wayfinding to the A14 entrance under the museum escalator.
    f.box(.0,.0,.391,.576,.131,.791,'Corten')
    f.box(.0,-.069,.491,.531,.017,.542,'Orange')
    f.box(.0,-.061,.711,.549,.011,.019,'Opal')
    for points in (
            ((-.211,.481),(-.144,.639),(-.089,.481)),
            ((-.179,.541),(-.117,.541)),
            ((-.057,.607),(-.017,.641),(-.017,.481)),
            ((.117,.644),(.061,.537),(.191,.537)),
            ((.143,.476),(.143,.613))):
        f.line([(x,-.081,z) for x,z in points],.011,'White paint',n=4)
    f.box(.0,-.079,.354,.371,.014,.033,'Warm silver')
    for s in (-1,1):
        f.tube((.087*side,-.081,.354+s*.084),(.201*side,-.081,.354),
               .021,'White paint',n=4)


def park():
    rng = Random(2001)
    f = yard.child(name='Marble tiles • Zechenplatz')
    for j in range(6):
        d = -7.163+j*.331
        for i in range(98):
            x = (i-49)*.627+(j%2)*.31
            if -16.173<x<-11.086 or 16.554<x<23.314:
                continue
            tone = rng.choice(('Ash grey','Concrete','Pale courses','Stone','Paving'))
            paver(f,x,d,.009,.611,.309,tone)
    for d in (-7.271,-5.243):
        paver(f,.0,d,.013,61.127,.041,'Granite')
        for i in range(101):
            paver(f,(i-50)*.611,d+.057,.013,.594,.061,'Clinker')
    for j in range(8):
        paver(f,-.214,-3.277-.614*j,.016,.053,.317,'Warm silver')
    g = yard.child(name='Zechenplatz • Bänke')
    for x,d in ((-23.961,-6.977),(-8.277,-6.834),(-4.953,-6.861),
                (4.946,-6.943),(9.041,-6.967),(25.493,-6.747),(27.691,-6.831)):
        q = g.child(x,d,turn=180.)
        for s in (-1,1):
            q.box(s*.434,.0,.073,.097,.241,.136,'Cast iron')
            q.box(s*.434,.13,.191,.059,.051,.327,'Iron angle')
        for i in range(4):
            q.box(.0,-.103+i*.061,.141,1.173,.053,.043,'Oak')
        for h in (.239,.316):
            q.box(.0,.121,h,1.179,.047,.061,'Mast')
        if rng.random()<.611:
            visitor(q.child(x=rng.uniform(-.411,.411),z=.097),rng,seated=True)
    trailhead(g.child(-1.434,-5.877),1)
    trailhead(g.child(8.226,-5.711),-1)
    for x,d in ((-8.969,-4.967),(-4.911,-4.347),(10.031,-5.627),(26.319,-4.444)):
        q = g.child(x,d)
        for j in range(5):
            u = j*.231-.462
            q.box(u,.0,.101,.029,.348,.203,'Boilerplate')
            if j!=2:
                bike(q.child(u+.061,.031,turn=83.),rng.choice(('Sage','Orange','Scarlet','Teal')))
    for x,d in ((-26.31,-6.886),(-17.174,-7.041),(-6.977,-7.034),(-3.791,-6.946),
                (.736,-6.953),(6.017,-7.013),(11.97,-6.89),(16.141,-6.942),
                (24.459,-6.943),(29.617,-6.973)):
        q = g.child(x,d)
        q.box(.0,.0,.059,.214,.197,.123,'Concrete')
        q.box(.0,.0,.597,.047,.047,1.096,'Iron angle')
        q.box(.0,.093,1.181,.123,.263,.041,'Iron angle')
        q.box(.0,.129,1.134,.091,.157,.067,'Opal')
        q.light('Forum',(.0,.141,1.039),1.167,.209,'ffbe74')
    for x,d,n in ((-23.37,-6.07,4),(-8.417,-5.819,2),(-6.177,-5.073,3),
                  (-3.673,-3.973,2),(-2.031,-5.413,2),(-.627,-4.121,3),
                  (.211,-6.619,2),(4.396,-6.389,2),(7.017,-6.143,4),
                  (10.18,-6.327,2),(11.036,-4.517,3),(14.673,-4.576,2),
                  (24.739,-5.616,4),(27.244,-3.764,3),(28.461,-5.061,3)):
        a = rng.uniform(-157.,177.)
        for k in range(n):
            t = (k-.5*(n-1))
            visitor(g.child(x+t*.251,d+.131*sin(2.37*k),turn=a+rng.uniform(-76.,76.)),
                    rng,child=k>1 and rng.random()<.513)


group('10  •  Schacht XII')
headframe()
shaft_hall()
forecourt()
washery()
group('11  •  Fördermaschinenhaus')
converter()
group('12  •  Emschertal')
emscher()
coke_works()
earth()
group('13  •  Gleispark')
rails()
wagons()
group('14  •  SANAA und Werkstätten')
school()
boiler_house()
workshop()
pioneer_wood()
meadow()
park()
finish()
