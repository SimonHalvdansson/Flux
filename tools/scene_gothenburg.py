"""Göteborg. The four masts of Viking, across Lilla Bommen from the opera quay.

The camera looks north by west, about 348 degrees: the opera lies in the west and so on the left,
Läppstiftet on the right. Behind them the panorama from the top of Läppstiftet is folded into the
picture in its true order, from Masthugget (225 degrees) round to Backa (8 degrees). The river
mouth, the Älvsborg bridge, the crane of Eriksberg and the church of Masthugget stand up to 85
degrees left of the axis in reality, Karlatornet 41 and Ramberget 32.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

import bpy
from mathutils import noise, Vector
import numpy as np

from city_districts import District
from city_plots import tramway
from country_homes import Frame, finish, haze, street_linden
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 13.637, 163.81, 3.116
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 427.)
import backdrop as bd    # measures the frame with the camera above
lens = bd.Lens()
sc['orbit_target'] = tuple(xyz(0., 0., target))

# Along the starboard quay, from the river mouth towards the head of the basin.
origin, turn = (-2.061,-2.429), 18.719
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Lilla Bommen', *origin, .0, turn)
quay = .333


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
ashlar('Foundry brick','c1542e','813027','d18068',city,.054,True)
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
        ('Oak','9e653a','5b311e'), ('Mast','e8b359','9b6324'),
        ('Walnut','723a23','321913'), ('Pier planks','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

surface('Green copper','387769',.423,.317,('19463f',(6.,8.,12.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Burnished bronze','64462b',.382,.474,('2a2926',(5.,7.,11.),.011))
surface('Bronze figure','3b625d',.397,.456,('182624',(14.,13.,16.),.013))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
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
surface('Snow paint','fffef6',.356,.119,glow=.067)
surface('Ship white','fff2dd',.379,.157,('fffdf5',(9.,11.,24.),.006),glow=.083)
surface('Keel red','cb412b',.531)
surface('Topmast','e7b364',.417,.197,glow=.08)
surface('Varnished spruce','eabd78',.439,.243,glow=.116)
surface('Stays','72533c',.519)
surface('Festival lights','ffe195',.325,glow=5.716)
surface('Flag yellow','ffcc00',.423)
surface('Flag blue','00659c',.497)
surface('Sky red','ed2422',.328,.181,('b62329',(6.,11.,18.),.007),glow=.056)
surface('Coral red','ff4828',.314,.197)
surface('Red shadow','9d2328',.321,.196)
surface('Studio white','fffbeb',.346,.197)
surface('Aluminium','d6e4e9',.243,.457)
surface('Office blue','275377',.264,.243)
surface('Glazed blue','4182ac',.228,.207)
surface('Dark glass','1c344c',.269,.123)
surface('Blue visor','185687',.296,.237)
surface('Tram blue','076ca0',.319,.211)
surface('Spindrift','9ec7d6',.329,.384)
surface('Command deck','2e4d6c',.189,.337)
surface('Glazed steel','577998',.261,.41)
surface('May grass','809632',.861,texture=('475e26',(17.,13.,9.),.019))
surface('Port red','e17c4b',.431,.144)
surface('Steel red','cb4d23',.443,.134)
surface('Quay concrete','b6a6a1',.669,texture=('8d8789',(6.,7.,9.),.019))
surface('Bridge steel','f4f2e8',.331,.18)
haze(['Port red','Steel red','Quay concrete','Bridge steel'],4.,22.,.261)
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
        ('426789', '24354d', '986549', .026), ('5a6673', '262534', 'c78747', .072),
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
    return u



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



def visitor(f,rng,h=.181,seated=False):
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
    f.tube((.0,.0,.0),(.0,.0,h),.013,'Tin',.007,n=6)
    f.lump(.0,.0,h,.019,.019,.024,'Gold leaf',n=5,bands=2)
    def cloth(i,j):
        u,v = i/16.,j/10.
        return f.p(u*w,w*u*(.141*sin(7.319*u+.639*v)-.071*u),
                   h-.036-w*(10./16.*(1.-v)+.077*u*u-.083*u*sin(6.312*u)))
    obj = grid_mesh('Svenska flaggan',16,10,cloth,['Flag blue','Flag yellow'])
    for k,p in enumerate(obj.data.polygons):
        p.material_index = int(5<=k//10<7 or 4<=k%10<6)
    obj['breeze'] = 1.


def hull(f,length,beam,paint,stripe,sheer=1.,transom=False):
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
                                         'Varnish','Varnish','Varnish')):
                    face = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(face[::-1] if k else face,tone)
            f.face([last[0][-1],points[0][-1],points[1][-1],last[1][-1]],'Deck')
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


def linden(f,h,r,rng,close=False):
    street_linden(f,h,r,rng,close,name='Göteborg')


def curtain(f,lower,upper,z0,z1,mat,rng=None):
    """Stitch successive perimeter sections. Vary the panes within a glazing ribbon."""
    for i,(x,d) in enumerate(lower):
        j = (i+1)%len(lower)
        a,b = lower[j]
        u,v = upper[i]
        c,t = upper[j]
        if rng is None:
            f.face([(x,d,z0),(a,b,z0),(c,t,z1),(u,v,z1)],mat)
            continue
        count = max(1,round(.5*(hypot(a-x,b-d)+hypot(c-u,t-v))/.139))
        glass = rng.choice((mat,'Dark glass','Office blue','Glazed steel'))
        def edge(r,k):
            if k:
                return u+r*(c-u),v+r*(t-v),z1
            return x+r*(a-x),d+r*(b-d),z0
        for k in range(count):
            left,right = k/count,(k+1)/count
            if k%3==0:
                glass = rng.choice((mat,mat,'Dark glass','Glazed steel',panes[0],
                                    panes[0],panes[1],panes[2],panes[6]))
            tone = glass if rng.random()>.061 else pane(rng,True)
            split = right-.049/count
            f.face([edge(left,0),edge(split,0),edge(split,1),edge(left,1)],tone)
            f.face([edge(split,0),edge(right,0),edge(right,1),edge(split,1)],'Aluminium')


def office_tower(p,s,rng):
    """The two shrouds slope back from the quay to the central bridge."""
    def perimeter(z,offset=.0):
        t = min(1.,max(.0,(z-4.399)/1.869))
        outer = 1.993-.739*t
        lip = .263+.051*t
        near,far = -1.579+.877*t,1.597-.189*t
        corner = .281-.117*t
        loop = [(lip-offset,near+.114),(lip+.093,near-offset),
                (outer-corner,near-offset),(outer+offset,near+corner),
                (outer+offset,far-.311),(outer-.291,far+offset),
                (lip+.111,far+offset),(lip-offset,far-.093)]
        return [(s*x,d) for x,d in loop[::s]]
    # The ground floor is glazed and recessed above a colonnade.
    step = .303
    f0 = .489
    curtain(p,perimeter(.0,-.213),perimeter(f0,-.213),.009,f0,'Dark glass',rng)
    for x,d in ((.498,-1.363),(1.493,-1.448),(1.873,-.637),(1.873,.197),(1.873,1.039)):
        p.tube((s*x,d,.0),(s*x,d,.511),.063,'Aluminium',.044,n=8)
    for k in range(19):
        z = f0+step*k
        red = k<4 or k>11
        mat = ('Coral red' if k in (3,12) else 'Sky red') if red else 'Studio white'
        for z0,z1,a,b,finish in (
                (.0,.033,.0,.026,'Red shadow' if red else 'Aluminium'),
                (.033,.176,.026,.026,mat),
                (.176,.189,.026,.0,mat),
                (.189,.314,.0,.0,'Office blue'),
                (.314,.319,.0,.0,'Dark glass')):
            curtain(p,perimeter(z+z0,a),perimeter(z+z1,b),z+z0,z+z1,finish,
                    rng if finish=='Office blue' else None)
    top = f0+19*step
    floor = perimeter(top)
    lip = perimeter(top+.083,.016)
    curtain(p,floor,lip,top,top+.083,'Sky red')
    p.face([(x,d,top+.083) for x,d in lip],'Grey seams')
    for x in (.471,.966):
        p.box(s*x,.574,top+.174,.396,.761,.193,'Aluminium')
        p.box(s*x,.574,top+.287,.407,.777,.036,'Tin sheet')
    for x,d in ((.41,.961),(1.071,.131),(.946,1.274)):
        p.tube((s*x,d,top+.074),(s*x,d,top+.411),.037,'Tin sheet',n=6)
        p.tube((s*x,d,top+.396),(s*x,d,top+.427),.067,'White paint',n=6)
    for x in (.441,.641):
        p.box(s*x,-.516,top+.103,.101,.111,.231,'Studio white')


def lookout(f,z,r,depth,mat,rng):
    """Circular decks and the wrap-around bridge windows of GöteborgsUtkiken."""
    profile(f,((z-.061,r*.886),(z,r*1.049),(z+.047,r*1.031)),mat,24)
    profile(f,((z+depth,r*1.049),(z+depth+.041,r*1.026),(z+depth+.063,r*.911)),
            mat,24,closed=True)
    for k in range(24):
        a,b = k*pi/12.,(k+1)*pi/12.
        p,q = radial(r,a,z+.041),radial(r,b,z+.041)
        u,v = radial(r*1.041,a,z+depth),radial(r*1.041,b,z+depth)
        f.face([p,q,v,u],pane(rng) if rng.random()<.247 else 'Command deck')
        f.tube(p,u,.009,'Aluminium',n=5)


def lappstiftet():
    """White services core inserted between the two red, raking office wings."""
    rng = Random(1989)
    f = city.child(8.766,4.516,quay,-4.371,name='Läppstiftet • kontor')
    for s in (-1,1):
        office_tower(f,s,rng)
    f.box(.0,.193,3.139,.673,2.639,6.278,'Dark glass')
    # Ladder of warm windows up the recessed lift tower.
    for s in (-1,1):
        f.box(s*.214,-1.173,2.917,.049,.439,5.836,'Red shadow')
        for k in range(17):
            p = f.child(s*.093,-1.133,.163+.319*k)
            panel(p,.0,-.024,.0,.134,.219,pane(rng,k%5 in (1,2)))
            panel(p,.0,-.029,.153,.171,.031,'Aluminium')
        q = f.child(s*.108,-.71)
        h = 7.324 if s<0 else 7.507
        q.tube((.0,.0,4.543),(.0,.0,h),.139,'Studio white',n=12)
        for t in (.0,.076):
            q.tube((.0,.0,h-.117-t),(.0,.0,h-.076-t),.147,'Aluminium',n=12)
    # The radial glazed links mark a change in section above the red belt.
    hub = f.child(.0,-.867)
    profile(hub,((4.417,.279),(4.604,.421),(5.626,.364),(6.94,.333)),
            'Studio white',18,closed=True)
    lookout(hub,4.898,.459,.254,'Aluminium',rng)
    lookout(hub,5.231,.399,.236,'Studio white',rng)
    for k in range(4):
        profile(hub,((5.917+.243*k,.379),(5.952+.243*k,.373)),'Aluminium',16)
    lookout(hub,6.875,.591,.31,'Studio white',rng)
    profile(hub,((7.211,.464),(7.341,.381),(7.509,.371)),'Studio white',20,closed=True)
    # A cantilevered white visor and mast above the observation deck.
    hub.box(.227,-.007,7.496,.714,.407,.211,'Studio white')
    hub.box(.287,-.006,7.618,.843,.413,.034,'White paint')
    hub.tube((-.244,.0,7.29),(-.244,.0,7.759),.04,'Aluminium',n=8)
    hub.tube((-.244,.0,7.691),(-.244,.0,7.876),.013,'Tin',n=6)
    hub.lump(-.244,.0,7.771,.043,.043,.039,'Signal red',n=6)
    hub.tube((.469,-.017,7.533),(.469,-.017,7.751),.023,'Studio white',n=8)
    # Round stair drums on either side of the atrium. Low roofs step down the quay.
    for s in (-1,1):
        p = f.child(s*1.949,.597)
        profile(p,((.0,.324),(4.317,.324),(4.361,.361),(4.411,.337)),
                'Studio white',14,closed=True)
        for k in range(13):
            profile(p,((.293+.308*k,.333),(.394+.308*k,.333)),
                    'Sky red' if k<5 else 'Command deck',14)
        f.light('Älvfasad',(s*1.173,-2.376,.233),5.447,.617,'ffc887',
                (s*1.271,-.947,1.371))
        f.light('Brönet',(s*2.237,-2.441,4.344),8.114,.709,'ffcf9f',
                (s*.946,-.567,6.226))
    hub.light('Utkiken',(.0,-1.187,6.087),2.763,.641,'ffe1b2',(.0,.0,7.073))


# A station table for the fine bow, near-parallel waist and lifting counter stern.
# Each station gives position aft of midships, moulded half beam, and freeboard.
stations = (
    (-4.37,.014,.779),(-4.213,.111,.766),(-3.943,.227,.721),(-3.519,.369,.673),
    (-3.086,.479,.631),(-2.617,.566,.597),(-2.031,.617,.563),(-1.499,.644,.549),
    (-.671,.659,.537),(.0,.661,.534),(1.121,.653,.543),(1.796,.639,.561),
    (2.245,.611,.574),(2.771,.576,.609),(3.18,.53,.641),(3.675,.457,.661),
    (4.001,.361,.683),(4.177,.273,.69),(4.287,.174,.691),(4.333,.024,.692))


def station(x):
    for (a,u,v),(b,q,t) in zip(stations,stations[1:]):
        if a<=x<=b:
            k = (x-a)/(b-a)
            return u+k*(q-u),v+k*(t-v)
    return stations[0 if x<.0 else -1][1:]


def freeboard(x):
    # The raised forecastle and full poop deck break the sheer.
    b,z = station(x)
    return b,z+(.123 if x<=-3.518 or x>=1.796 else .0)


def steel_hull(f):
    rng = Random(1906)
    for s in (-1,1):
        last = None
        for x,b,z in stations:
            overshoot = (.223*max(.0,-x-3.3)-.376*max(.0,x-3.45))
            deck = freeboard(x)[1]
            rail = [(x+1.617*overshoot,.0,-.397),(x+1.289*overshoot,s*.719*b,-.176),
                    (x+overshoot,s*.933*b,.037),(x+.871*overshoot,s*.97*b,.127),
                    (x+.831*overshoot,s*.979*b,.144),(x,s*b,z-.076),(x,s*b,z-.056),
                    (x,s*b,z),(x,s*b,deck),(x,s*(b+.012),deck+.019),
                    (x,s*(b-.017),deck+.021),(x,s*(b-.02),deck-.033)]
            if last is not None:
                tones = ('Hull red','Keel red','Keel red','Waterline','Ship white',
                         'Mast','White paint','Ship white','Varnish','Varnish','Oak')
                for i,tone in enumerate(tones):
                    if i==7 and rail[i]==rail[i+1] and last[i]==last[i+1]:
                        continue
                    face = [last[i],rail[i],rail[i+1],last[i+1]]
                    f.face(face[::-s],tone)
                f.face([last[-1],(last[-1][0],.0,last[-1][2]),(x,.0,deck-.033),
                        rail[-1]][::s],'Deck')
            if x in (-4.37,4.333):
                f.face(rail[:-2]+[(x,.0,deck+.019)],'Ship white')
            last = rail
        # Portlights follow the turn of the hull. A narrow bronze rim picks up the sun.
        for j in range(42):
            x = -3.339+.174*j
            b,z = station(x)
            u,h = station(x+.023)
            direction = atan2(s*(u-b),.023)*180./pi+(180. if s>0 else .0)
            p = f.child(x,s*(b-.002),z-.157,direction)
            glass = 'Boat windows' if rng.random()<.314 else 'Enamel'
            p.tube((.0,.041,.0),(.0,-.013,.0),.028,'Cast iron',n=7)
            p.tube((.0,-.013,.0),(.0,-.019,.0),.021,glass,n=7)
            if 2<=j<=32 and j%2:
                p.box(.0,.003,-.161,.051,.027,.031,'Enamel')
            if j%7==1:
                f.tube((x,s*(b-.017),z-.102),(x,s*(b+.02),z-.09),.02,'Tin',n=5)
        # Two courses of rail and polished timber capping over the bulwark.
        last = None
        for k in range(47):
            x = -4.191+k*.183
            b,z = freeboard(x)
            a = (x,s*(b-.023),z+.128)
            y = (a[0],a[1],z+.074)
            f.tube((a[0],a[1],z-.01),a,.009,'White paint',n=5)
            if last:
                f.tube(last[0],a,.013,'Varnish',n=5)
                f.tube(last[1],y,.007,'White paint',n=4)
            last = a,y
        for x,d in ((-2.341,.618),(.733,.654),(2.918,.543)):
            _,z = freeboard(x)
            lifering(f.child(x,s*d,z+.069),.044)
        # Stockless anchor and hawse pipe set into the flare of the bow.
        p = f.child(-3.784,s*.303,.471,-18.*-s)
        p.tube((.0,-s*.067,.067),(.0,s*.037,.067),.053,'Varnish',n=8)
        p.tube((.0,-s*.029,.067),(.0,s*.044,.067),.036,'Black paint',n=7)
        p.tube((.0,s*.039,.069),(-.082,s*.051,-.139),.019,'Black paint',n=7)
        p.line([(-.161,s*.049,-.064),(-.156,s*.049,-.151),(-.046,s*.049,-.136),
                (.011,s*.049,-.117),(.009,s*.049,-.057)],.017,'Cast iron',n=5)
        # Moor along one side only, leaving a short clear gangway into the hotel.
        if s>0:
            for x,u in ((-3.969,-4.531),(-3.484,-3.016),(3.676,4.487),(3.137,2.953)):
                b,z = freeboard(x)
                f.line([(x,b,z-.077),(.5*(x+u),.5*(b+1.319),.394),(u,1.319,quay+.093)],
                       .016,'Stays',n=6)
    # Gold carving on the stem, the forward timbers and the bobstay.
    p = f.child(-4.327,.0,.753)
    p.line([(.219,.0,-.597),(.0,.0,-.023),(-.217,.0,.133)],.037,'Varnish',n=7)
    p.line([(.237,.0,-.549),(-.014,.0,-.076),(-.216,.0,.156)],.021,'Gilt',n=7)
    p.lump(-.204,.0,.121,.061,.046,.079,'Gold leaf',n=7)
    f.tube((-3.904,.0,.924),(-5.564,.0,1.354),.067,'Mast',.022,n=9)
    for k in range(12):
        t = k/11.
        a = (-3.904-1.66*t,.0,.924+.43*t)
        f.tube(a,(a[0]-.043,.0,a[2]+.011),.073-.041*t,
               'Snow paint' if k%2 else 'Stays',n=8)
    f.tube((-4.917,.0,1.177),(-4.949,.0,.671),.024,'Topmast',.014,n=6)
    for s in (-1,1):
        f.line([(-4.193,s*.027,.347),(-4.949,s*.017,.671),(-5.564,s*.011,1.354)],
               .009,'Black paint',n=5)
        f.line([(-3.936,s*.257,.611),(-4.591,s*.276,.821),(-5.534,.0,1.331)],
               .008,'Cord',n=5)


def deckhouse(f,x,z,w,b,h,cabins,rng):
    p = f.child(x,.0,z)
    p.box(.0,.0,h*.5,w,b,h,'Varnish')
    p.box(.0,.0,h+.011,w+.063,b+.037,.037,'White paint')
    p.box(.0,.0,h+.041,w+.067,b+.054,.043,'Deck')
    for s in (-1,1):
        q = p.child(.0,s*b*.5,.0,180. if s>0 else .0)
        for k in range(cabins):
            u = ((k+.5)/cabins-.5)*w
            q.box(u,.0,.527*h,w/cabins*.863,.036,.694*h,'White paint')
            panel(q,u,-.026,.539*h,w/cabins*.687,.559*h,pane(rng,True))
            panel(q,u,-.034,.55*h,.013,.566*h,'Walnut')
        q.box(.0,-.011,h-.017,w+.033,.043,.027,'Mast')
    rail(p.child(z=h+.047,d=-b*.5),w,.096,cabins+1,wood=True)
    rail(p.child(z=h+.047,d=b*.5),w,.096,cabins+1,wood=True)


def decks(f):
    rng = Random(1916)
    deckhouse(f,-1.941,.503,1.171,.531,.174,6,rng)
    deckhouse(f,.111,.487,1.413,.741,.234,8,rng)
    deckhouse(f,.076,.769,.682,.646,.193,4,rng)
    deckhouse(f,2.281,.626,1.043,.671,.186,5,rng)
    deckhouse(f,3.431,.681,.556,.539,.143,3,rng)
    for x in (-2.663,-1.184,.95,1.813,3.041,3.869):
        b,z = freeboard(x)
        for s in (-1,1):
            p = f.child(x,s*b*.594,z-.033)
            # Bent brass ventilators with dark internal throats.
            p.tube((.0,.0,.0),(.0,.0,.219),.027,'White paint',n=6)
            p.tube((.0,.0,.211),(-.077,.0,.211),.031,'White paint',.067,n=8)
            p.tube((-.076,.0,.211),(-.086,.0,.211),.047,'Red shadow',n=8)
    for x in (-1.883,1.491):
        for s in (-1,1):
            p = f.child(x,s*.544,.83)
            hull(p,.621,.244,'White paint','Varnish',.751)
            for u in (-.211,.176):
                p.line([(u,-s*.197,-.29),(u,-s*.153,.153),(u,s*.023,.163),
                        (u,s*.021,.044)],.014,'White paint',n=5)
    for k in range(21):
        x = rng.choice((-3.496,-2.039,-1.571,.031,.627,1.673,2.357,2.721))
        x += rng.uniform(-.097,.116)
        b,z = freeboard(x)
        s = rng.choice((-1,1))
        visitor(f.child(x,(b-.124)*s,z-.031,rng.uniform(-167.,137.)),rng,.167)
    for x in (-3.134,-.743,.78,2.937):
        f.light('Barken', (x,-.671,.857),.461,.177,'ffbe68')
    # A broad paired boarding stair reaches up from the granite landing.
    stair = f.child(.0,.0,.0)
    for x,level in ((-.583,.539),(2.274,.714)):
        width = .413
        for k in range(8):
            z = quay+(level-quay)*(1.-k/8.)
            stair.box(x,.663+.079*k,z-.023,width,.093,.041,'Deck')
            if k%2==0:
                for s in (-1,1):
                    stair.box(x+s*width*.5,.663+.079*k,z+.057,.013,.019,.161,'White paint')
        for s in (-1,1):
            stair.tube((x+s*width*.5,.611,level+.141),(x+s*width*.5,1.279,quay+.161),
                       .014,'White paint',n=6)
    ensign(f.child(4.039,.0,.791,-11.),.713,.597)


# Fock, stor, kryss and mesan. Only the first three carry square yards.
masts = ((-2.891,5.761),(-.884,5.987),(1.128,5.749),(2.996,4.727))


def ratlines(p,a,b,h0,h1,n,steps,mat,rng):
    ends = []
    for i in range(n+1):
        q = i/n-.5
        left = (a[0]+a[2]*q,a[1],h0)
        right = (b[0]+b[2]*q,b[1],h1)
        ends.append((left,right))
        p.tube(left,right,.008 if i in (0,n) else .005,mat,n=4)
        if h0<1.:
            p.tube(left,tuple(x*.931+y*.069 for x,y in zip(left,right)),.017,
                   rng.choice(('Walnut','Varnish')),n=5)
    for i in range(1,steps):
        u = i/steps
        rungs = [tuple(x*(1.-u)+y*u for x,y in zip(*ends[k])) for k in (0,-1)]
        p.tube(*rungs,.004,'Stays',n=4)


def square_yard(p,h,index,length,rng):
    """A braced yard with lifts, footropes and lashed canvas under the spar."""
    angle = radians(116.791+index*.817)
    width = .5*length
    y = p.child(x=.017,d=.013,z=h,turn=angle*180./pi)
    gauge = .031-.0027*index
    for s in (-1,1):
        y.tube((.0,.0,.0),(s*width,.0,.0),gauge,'Topmast',gauge*.631,n=7)
        y.tube((s*width*.953,.0,.0),(s*width,.0,.0),gauge*.749,'White paint',n=6)
        y.tube((s*width*.891,.0,.0),(.0,.0,.596*width),.006,'Stays',n=4)
        y.tube((s*width*.736,.0,.0),(.0,.0,.427*width),.004,'Cord',n=4)
        points = [(s*width*u,.03,-.023-.069*sin(u*pi)) for u in (0.,.25,.5,.75,1.)]
        y.line(points,.005,'Stays',n=4)
        if index in (0,2,4):
            y.lump(s*width,.0,.0,.025,.025,.025,'Festival lights',n=5,bands=2)
    if index not in (0,1,3):
        return
    # Individual tapered rolls keep the canvas bundled rather than filled with wind.
    count = round(length/.181)
    for i in range(count):
        x = (.5-(i+.5)/count)*length*.929
        r = .5*length*.937/count
        if i%3==0:
            y.tube((x-r,.0,.031),(x-r,.0,-.071),.008,'Stays',n=5)
        y.lump(x,.018,-.019,r*1.167,.041,rng.uniform(.031,.057),
               'Sail' if i%5 else 'Canvas',rng,n=6,bands=3)


def standing_rig(f,j,rng):
    x,top = masts[j]
    base = freeboard(x)[1]-.043
    p = f.child(x)
    levels = (base,top*.481,top*.719,top*.871,top)
    taper = (.061,.049,.039,.026,.014)
    for k,(a,b) in enumerate(zip(levels,levels[1:])):
        p.tube((.0,.0,a-.083),(.0,.0,b),taper[k],
               'Varnished spruce' if k<2 else 'Topmast',taper[k+1],n=9)
        for u in (.133,.519,.95):
            z = a+u*(b-a)
            p.tube((.0,.0,z),(.0,.0,z+.029),taper[k]+.007,
                   'White paint' if k else 'Walnut',n=6)
    p.lump(.0,.0,top,.029,.029,.036,'Gold leaf',n=6)
    for k,z in enumerate(levels[1:-1]):
        r = (.149,.114,.073)[k]
        p.box(.0,.0,z,.136,r*2,.046,'Varnish')
        for s in (-1,1):
            p.tube((.0,.0,z-.119),(.0,r*s,z-.013),.014,'Stays',n=5)
            p.tube((.0,r*s,z-.017),(.0,r*s,z+.069),.009,'White paint',n=4)
        p.tube((.0,.0,z-.027),(.0,.0,z+.086),r*.687,'Mast',r*.761,n=9)
    for s in (-1,1):
        b = station(x)[0]
        ratlines(p,(.131,(b-.017)*s,.51),(.0,.139*s,.144),
                 base+.014,levels[1]-.019,5,23,'Black paint',rng)
        ratlines(p,(.0,.141*s,.224),(.0,.082*s,.091),
                 levels[1]+.01,levels[2],3,14,'Cord',rng)
        for k in range(3):
            u = .303+.193*k
            b,z = freeboard(x+u)
            p.tube((u,s*(b-.023),z-.016),(.0,.0,levels[k+2]),.007,'Stays',n=4)
            p.tube((-.267,s*(b-.026),base+.054),(.0,.0,levels[k+1]),.005,'Varnish',n=4)
        p.tube((.0,.143*s,levels[1]),(.0,.0,top-.016),.005,'Cord',n=4)
    if j==3:
        # The mizzen carries a double spanker, with fore-and-aft booms.
        for k,(z,slope,w) in enumerate(((1.415,.011,1.313),(.581*top,.357,1.043),
                                       (.763*top,.423,.831))):
            p.tube((.0,.0,z),(w,.0,z+slope),.031-.004*k,'Mast',.024-.003*k,n=7)
            p.tube((w,.0,z+slope),(.0,.0,top-.171),.007,'Stays',n=4)
            for s in (-1,1):
                p.tube((w,.0,z+slope),(1.041,s*.166,.831),.005,'Cord',n=4)
        return
    for i,(v,length) in enumerate(((.451,2.576),(.551,2.407),(.663,2.113),
                                   (.761,1.891),(.849,1.539),(.923,1.197))):
        square_yard(p,top*v,i,length*(1.-.047*abs(1-j)),rng)


def bunting(f,points,rng):
    colors = ('Flag blue','White paint','Scarlet','Flag yellow','Sail','Nordic blue','Canary')
    for start,end in zip(points,points[1:]):
        x,h = start
        a,t = end
        length = hypot(a-x,t-h)
        n = round(length/.291)
        def knot(u):
            return x+(a-x)*u,-.047*sin(pi*u),h+(t-h)*u-.033*length*sin(pi*u)
        for k in range(n):
            p,q = knot(k/n),knot((k+1)/n)
            f.tube(p,q,.006,'Cord',n=4)
            f.lump(*p,.026,.026,.028,'Festival lights',n=6,bands=3)
            r = knot((k+.773)/n)
            tip = (p[0]+rng.uniform(.062,.197),p[1]-.103,p[2]-rng.uniform(.169,.243))
            ink = colors[(k+round(7*t))%len(colors)]
            f.face([p,r,tip],ink)
            if k%4==1:
                f.face([p,tip,(p[0]+.018,p[1]-.143,tip[2]-.018)],'White paint')


def viking():
    rng = Random(1907)
    f = city.child(name='Barken Viking • skrov')
    steel_hull(f)
    decks(f)
    rig = city.child(name='Barken Viking • rigg')
    for j,(x,h) in enumerate(masts):
        standing_rig(rig,j,rng)
        if j==0:
            for a,z,t in ((-4.416,.966,.499),(-4.856,1.167,.719),
                          (-5.169,1.237,.871),(-5.556,1.354,.96)):
                rig.tube((a,.0,z),(x,.0,t*h),.009,'Stays',n=5)
        else:
            x0,h0 = masts[j-1]
            for v,w in ((.141,.488),(.481,.741),(.719,.891),(.873,.981)):
                rig.tube((x0,.0,h0*v),(x,.0,h*w),.007,'Cord',n=4)
    bunting(rig,((-5.559,1.364),)+masts+((4.286,1.462),),rng)
    ensign(rig.child(-.884,.0,5.966,4.),.316,.627)
    ensign(rig.child(2.996,.0,4.641,1.),.271,.479)
    for x,h in masts:
        rig.light('Mast light',(x,-.37,1.231),6.81,.144,'ffc579',(x,.0,h*.763))
        rig.light('Deck light',(x,-.611,1.419),1.53,.163,'ffca75',(x,-.555,.631))


def alvsnabben():
    """An Älv-Snabben harbour ferry in blue and white, with an open upper deck."""
    rng = Random(1994)
    f = city.child(5.927,-3.082,.0,-27.361,name='Älv-Snabben • passagerarbåt')
    sections = ((-1.458,.273,.224),(-1.374,.366,.237),(-1.163,.389,.237),
                (.871,.389,.237),(1.189,.364,.254),(1.414,.213,.294),(1.487,.113,.313))
    for s in (-1,1):
        last = None
        for x,b,z in sections:
            q = [(x*.947,s*.066,-.123),(x*.981,s*.739*b,-.071),
                 (x*.993,s*.914*b,.074),(x,s*.976*b,z-.056),(x,s*b,z-.039),
                 (x,s*(b+.013),z-.011),(x,s*b,z),(x,.0,z)]
            if last:
                for j,tone in enumerate(('Hull red','Lapis','Nordic blue','Snow paint',
                                         'Black paint','Snow paint','Grey seams')):
                    f.face([last[j],q[j],q[j+1],last[j+1]][::-s],tone)
            if x in (-1.458,1.487):
                f.face(q,'Nordic blue')
            last = q
    f.box(-.051,.0,.376,2.143,.673,.281,'Snow paint')
    f.box(-.054,.0,.509,2.193,.696,.029,'Nordic blue')
    f.box(-.057,.0,.547,2.227,.724,.043,'White paint')
    for s in (-1,1):
        p = f.child(-.047,s*.339,.0,180. if s>0 else .0)
        p.box(.0,-.011,.387,2.043,.023,.18,'Command deck')
        for j in range(13):
            x = (j-6)*.155
            panel(p,x,-.031,.387,.137,.156,'Boat windows' if j in (0,1,2,5,6,9,11)
                  else pane(rng))
            if j%3==0:
                panel(p,x-.076,-.039,.383,.012,.169,'White paint')
        p.box(.0,-.016,.286,2.121,.039,.033,'Flag blue')
        p.box(.0,-.035,.561,2.209,.026,.033,'Black paint')
        p.box(.0,-.043,.596,2.187,.026,.059,'Nordic blue')
        rail(p.child(z=.611,d=-.046),2.171,.091,13)
        for x in (-.819,.724):
            lifering(p.child(x,-.053,.641),.044)
        for x in (-1.211,1.211):
            p.line([(x,-.016,.229),(x,-.016,.349),
                    (x*.861,-.016,.349)],.011,'White paint',n=5)
        for u in (-1.,-.751,.861,1.):
            f.tube((u,s*.393,.296),(u,s*.401,.106),.037,'Black paint',.029,n=7)
        # The bridge is set to the forward end. Yellow stripe below its dark visor.
        p = f.child(.506,.318*s,.0,180. if s>0 else .0)
        for j in range(4):
            panel(p,(j-1.5)*.18,-.017,.766,.161,.143,'Command deck' if j!=2 else 'Boat windows')
        p.box(.0,-.021,.666,.746,.027,.044,'Flag yellow')
    for s in (-1,1):
        f.box(s*.449-.314,.0,.607,.087,.114,.039,'White paint')
        for j in range(4):
            visitor(f.child(-.749+j*.217,.221*s,.563,13.*s),rng,.174,True)
    f.box(.504,.0,.707,.741,.643,.283,'Snow paint')
    f.box(.506,.0,.867,.817,.706,.046,'Blue visor')
    f.box(.506,.0,.894,.841,.739,.026,'White paint')
    for j in range(4):
        f.box(.883,(j-1.5)*.154,.764,.029,.141,.144,'Command deck')
        f.box(1.033,(j-1.5)*.154,.384,.017,.143,.169,'Boat windows')
    for x,s in ((.683,1),(-.841,-1)):
        flag = f.child(x,.0,.917 if s>0 else .591,turn=165.)
        if s>0:
            flag.tube((.0,.0,.0),(.0,.0,.199),.017,'White paint',.011,n=6)
            flag.box(.0,.0,.181,.141,.023,.029,'Aluminium')
            flag.lump(.0,.0,.213,.019,.019,.021,'Lamp glass',n=6)
        else:
            ensign(flag,.37,.26)
    for s in (-1,1):
        f.box(1.291,.173*s,.279,.29,.031,.073,'White paint')
        f.tube((1.439,.174*s,.279),(1.439,.174*s,.397),.014,'Aluminium',n=4)
        f.box(1.447,.111*s,.281,.027,.167,.043,'Canary')
        f.lump(.844,s*.317,.889,.026,.026,.023,'Signal green' if s<0 else 'Signal red',n=6)
    f.light('Älvljus',(.127,-.43,.439),.471,.227,'ffb657')
    # Churn at the waterline. The wake breaks into short blue-white flecks aft.
    for s in (-1,1):
        for j in range(94):
            t = (j+.443)/94.
            x = 1.424-4.349*t
            width = .253+.517*t+.427*t*t
            d = s*(width+rng.uniform(-.117,.167)*(.297+t))
            if x<-.941 and rng.random()<.439:
                d = s*width*rng.random()
            length = rng.uniform(.063,.229)*(1.-t*.617)
            f.lump(x,d,.011,length,.023,.021,rng.choice(('Spindrift','Snow paint')),
                   rng,n=4,bands=2)


def canal_launch():
    """A low, open sightseeing launch with the helm aft, passing under the bowsprit."""
    rng=Random(1939)
    f=city.child(-.657,-5.536,0.,-31.37,name='Paddan • kanalbåt')
    hull(f,2.418,.581,'Canary','White paint',.58,True)
    for j in range(9):
        x=-.719+.171*j
        half=.229-.122*max(0,x-.18)
        f.box(x,0,.174,.089,2*half,.051,'White paint')
        f.box(x-.052,0,.207,.023,2*half,.094,'Canary')
        for i in (-1,0,1):
            if rng.random()<.16:
                continue
            visitor(f.child(x,.625*i*half,.154,91+rng.uniform(-18,21)),rng,.201,True)
    # The wheel and the skipper stand above the backrest of the last row.
    f.box(-.936,0,.233,.152,.336,.216,'White paint')
    f.box(-.937,0,.351,.163,.354,.037,'Varnish')
    f.tube((-1.011,0,.307),(-1.059,0,.333),.061,'Cast iron')
    visitor(f.child(-1.077,0,.166,89.),rng,.211)
    ensign(f.child(-1.124,.147,.151,174),.418,.214)
    for s in (-1,1):
        f.lump(-.941,.189*s,.363,.024,.022,.021,'Signal red' if s>0 else 'Signal green')
        f.box(-.944,s*.185,.291,.191,.032,.031,'Tram blue')
        lifering(f.child(-.959,.229*s,.243),.069)
        for j in range(6):
            f.tube((-.741+j*.273,.262*s,.132),(-.749+j*.273,.29*s,.082),.023,'White paint')
            f.lump(-.741+j*.273,.267*s,.149,.023,.016,.014,'Festival lights')
        # Churn meets the chine, then leaves an open V with a hollow middle.
        for j in range(97):
            t=rng.random()
            x=.993-4.431*t
            y=.117+.162*sin(min(1.,t*5.7)*pi*.5)+.771*t*t
            if t>.497 and j%3:
                y*=rng.uniform(.047,.397)
            d=s*(y+rng.uniform(-.049,.057))
            f.lump(x,d,.007,rng.uniform(.051,.203)*(1.-.54*t),.021,.012,
                   rng.choice(('Spindrift','Snow paint','Spindrift')),rng,n=5,bands=2)
    f.box(.996,0,.216,.071,.124,.057,'White paint')
    f.lump(1.044,0,.229,.031,.029,.027,'Lamp glass')
    f.light('Bow light',(1.12,0,.238),.249,.091,'ffdb9e')
    f.light('Helm',(-.81,-.189,.413),.831,.129,'ffc678')
    f.light('Reading lights',(.41,-.24,.392),.471,.211,'ffd588')


# Shore lines on both sides of the guest harbour, from the river into the city.
wharf = ((-5.381,1.147),(4.311,1.147),(5.043,.371),(9.611,.371),(10.637,-.487),
         (12.837,-.487),(12.891,-3.751),(15.114,-4.941),(17.551,-4.941),
         (17.916,-7.113),(19.641,-8.937),(24.141,-9.181),(27.293,-11.937),
         (39.617,-11.937),(48.186,-14.767))
landward = ((-5.381,4.113),(-4.347,5.371),(-2.116,6.197),(2.161,6.197),(4.249,8.133),
            (12.461,8.133),(14.041,9.047),(23.417,8.213),(31.899,4.371),
            (42.929,2.143),(48.186,-1.113))
south = ((-57.647,13.641),(-28.132,6.941),(-24.347,1.951),(-19.739,.781),
         (-14.197,-.667),(-12.671,-2.347),(-11.459,-6.431),(-10.719,-8.186),
         (-7.983,-10.347),(-5.236,-11.457),(-.861,-14.071),(4.763,-15.919),
         (11.323,-16.911),(19.947,-18.641),(22.117,-15.414),(31.173,-15.414),
         (48.186,-22.143))


def coast(route,x):
    for (a,d),(b,v) in zip(route,route[1:]):
        if a<=x<=b:
            return d+(v-d)*(x-a)/(b-a)
    raise ValueError(x)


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
        f.light('Kajljus',(.0,.0,h+.057),1.717 if twin else 1.069,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Deck')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Varnish')


def bollard(f):
    f.box(.0,.0,.017,.123,.076,.039,'Tar')
    f.tube((.0,.0,.031),(.0,.0,.111),.043,'Cast iron',.031,n=6)
    f.box(.0,.0,.111,.143,.061,.037,'Mustard')


def granite(path,side,facing):
    # Long running stones and timber rubbing strakes. No extra plane above the water.
    f = city.child(name='Lilla Bommen • kajer')
    curb = city.child(name='Marble tiles • kajsten')
    for (x,d),(a,t) in zip(path,path[1:]):
        w = hypot(a-x,t-d)
        if w<.011:
            continue
        heading = atan2(t-d,a-x)*180./pi
        p = f.child(.5*(x+a),.5*(d+t),.0,heading)
        p.box(.0,.041*side,.027,w+.073,.129,.59,'Granite embankment')
        # Carry the joints and paver colour in the cap's continuous land map.
        p.child(name='Quay coping').box(.0,.013*side,quay-.011,w+.017,.169,.051,'Pale courses')
        n = max(2,round(w/.441))
        for k in range(n):
            q = (k+.5)/n-.5
            z = quay+.017
            tone = ('Cobble I','Pale courses','Cobble III','Pale courses')[k%4]
            paver(curb.child(.5*(x+a),.5*(d+t),.0,heading),q*w,.016*side,z,
                  w/n-.014,.174,tone)
        if not facing:
            continue
        p.box(.0,-.046*side,.219,w+.023,.077,.084,'Pier planks')
        m = max(1,round(w/.851))
        for i in range(m):
            u = ((i+.5)/m-.5)*w
            p.box(u,-.056*side,.167,.071,.094,.347,'Walnut')
            p.box(u,-.056*side,.321,.079,.103,.033,'Zinc')
            if i%2==1:
                bollard(p.child(u,.117*side,quay))
            else:
                # Old tyres between the piles and the hull.
                for j in range(8):
                    a1,a2 = .25*j*pi,.25*(j+1)*pi
                    p.tube((u+.069*cos(a1),-.126*side,.136+.069*sin(a1)),
                           (u+.069*cos(a2),-.126*side,.136+.069*sin(a2)),.022,'Tar',n=4)
            if i%5==4:
                for k in (-1,1):
                    p.box(u+.214+.063*k,-.103*side,.164,.017,.024,.444,'Tin')
                for j in range(5):
                    p.box(u+.214,-.103*side,.076*j,.146,.031,.017,'Tin')


def shores():
    road = city.child(name='Road bed')
    pave = city.child(z=quay+.013,name='Marble tiles • hamnpromenaden')
    # The island supporting Läppstiftet has an independent back wall on the river.
    stations = sorted(set(x for x,d in wharf+landward))
    for a,b in zip(stations,stations[1:]):
        road.face([(x,coast(path,x),quay) for x,path in (
            (a,wharf),(b,wharf),(b,landward),(a,landward))],'Cobble II')
        pave.face([(x,coast(wharf,x)+r,.0) for x,r in ((a,.07),(b,.07),(b,.986),(a,.986))],
                  'Pavement')
    granite(wharf,1,True)
    granite(landward,-1,False)
    granite(((-5.381,4.113),(-5.381,1.147)),1,True)
    for (x,d),(a,t) in zip(south,south[1:]):
        road.face([(x,-81.,quay),(a,-81.,quay),(a,t,quay),(x,d,quay)],'Pavement')
        pave.face([(x,d-1.596,.0),(a,t-1.596,.0),(a,t-.087,.0),(x,d-.087,.0)],'Cobble II')
        pave.face([(x,d-1.731,.0),(a,t-1.731,.0),(a,t-1.617,.0),(x,d-1.617,.0)],'Pale courses')
    granite(south,-1,True)
    p = city.child(z=quay,name='Lilla Bommen • hamnpromenaden')
    rng = Random(1699)
    for x in (-4.531,-3.016,4.487,2.953):
        bollard(p.child(x,1.319))
    for x in (-4.944,-3.217,-1.481,.371,1.449,3.169,4.781,6.913,
              8.687,10.687,12.247,14.759,17.253,18.864,21.614,24.441):
        d = coast(wharf,x)
        lamp(p.child(x,d+.356),.834,abs(x)>4.631,abs(x)<17.)
        for j in range(rng.randint(2,5)):
            u = x+.414+rng.uniform(-.239,.327)
            v = coast(wharf,u)+rng.uniform(.21,.793)
            visitor(p.child(u,v,.0,rng.uniform(-169.,171.)),rng)
    for i in range(28):
        x = -26.811+1.924*i
        d = coast(south,x)
        lamp(p.child(x,d-.541),.917,i%3==1,i%2==1 and abs(x)<18.)
        bench(p.child(x+.639,coast(south,x+.639)-1.127,.0,162.))
        for j in range(3):
            u = x+rng.uniform(-.797,.161)
            v = coast(south,u)-rng.uniform(.469,1.519)
            visitor(p.child(u,v,.0,rng.uniform(-172.,171.)),rng)
    for x in (-11.143,-9.631,-7.513,-4.974,-2.931,-.667,1.133,4.379,6.567,
              9.991,12.314,14.337,17.113,18.949,21.843,24.236):
        d = coast(south,x)-1.948
        linden(p.child(x,d),rng.uniform(1.471,2.113),rng.uniform(.437,.707),rng,True)
    for x in (5.187,6.367,8.617,10.061):
        d = coast(wharf,x)+1.176
        q = p.child(x,d)
        q.box(.0,.0,.117,.551,.501,.243,'Granite')
        q.box(.0,.0,.249,.587,.543,.057,'Pale courses')
        linden(q.child(z=.217),rng.uniform(1.047,1.417),.457,rng,True)
    for x in (-4.017,-2.471,-.931,.471,1.946,3.447):
        bench(p.child(x,2.841))
    for j,x in enumerate((10.847,11.534)):
        ensign(p.child(x,.461),1.829+.238*(j%2),.493)


# --- Downriver and across the river ------------------------------------------------------
# Land and water follow one curve to the horizon. Hisingen begins at Frihamnen and forms the
# right-hand bank of the reach down to the sea, Masthugget and Majorna the left-hand bank.
class Riverside(bd.City):
    """A part of the town whose streets, trees and lamps end at a bank. The river itself is drawn below."""
    def _river(self,*_):
        pass

    def quay(self,bank):
        """bank runs with the water on its right-hand side."""
        way = bd._walk(bank,.9)
        return self.river([(x+4.*v,d-4.*u) for x,d,u,v in way],8.)


hisingen = Riverside('Hisingen',1621,near=20.,far=104.,top=.412,level=.25,turn=.34,shrink=.42,
                     cell=(6.7,5.3),storey=.31,pitch=.25,street=.48,haze=(.05,.5),paint=54.,start=19.6)
majorna = Riverside('Majorna',1868,near=20.,far=104.,top=.412,level=.25,turn=-.41,shrink=.42,
                    cell=(5.7,4.5),storey=.31,pitch=.25,street=.44,haze=(.05,.5),paint=54.,start=12.)
veil = hisingen.haze
stonework = (bd._matter('9c8a80',veil,.1,shade=.72,grain=2.3),
             bd._matter('d5c6b8',veil,.1,shade=.86))
sea_road = 56.5     # the modelled river ends here, the painted one starts a little nearer


def frihamnen(x):
    return float(np.interp(x,(-4.6,-4.5,-3.4,-.6,4.,10.,17.,25.7,61.),
                           (22.7,21.2,20.3,20.2,20.8,21.6,22.5,23.35,23.9)))


def strand(d):
    """The right-hand bank, from Lindholmen past Eriksberg to the open skerries."""
    return float(np.interp(d,(21.,23.,27.,32.,38.,45.,53.,62.,70.,80.,92.,106.),
                           (-4.6,-4.55,-4.1,-3.6,-3.35,-3.4,-3.75,-4.2,-4.2,-3.4,-1.,3.)))


def landing(d):
    """The left-hand bank with the rock of Masthugget."""
    return float(np.interp(d,(6.,12.5,16.4,19.6,23.,28.,34.,40.,45.,50.,55.,62.,71.,84.,95.,106.),
                           (-64.,-36.,-27.,-22.6,-19.6,-16.4,-13.9,-11.8,-9.9,-8.9,-8.9,-9.7,
                            -11.4,-14.6,-19.,-25.)))


def level(d):
    """The river. It leaves the flat of the harbour in a long bend, so that its reflections change slowly."""
    run = [d+k for k in range(-9,10)]
    return sum(hisingen.base(v)-.25*hisingen.size(v) for v in run)/len(run)


def low_light(g):
    """Water at a shallow angle: the low sky, streaks of wind and the path of the evening sun."""
    at = g.node('NewGeometry').outputs['Position']
    x,d = (g.node('VectorMath',at,tuple(xyz(*v)),operation='DOT_PRODUCT').outputs['Value']
           for v in ((1.,0.,0.),(0.,1.,0.)))
    def grain(u,v,detail):
        spot = g.node('CombineXYZ',g.math('MULTIPLY',x,u),g.math('MULTIPLY',d,v)).outputs[0]
        return g.node('TexNoise',spot,None,1.,detail,.6).outputs[0]
    share = g.node('MapRange',d,20.,104.,0.,1.).outputs[0]
    shine = g.math('ADD',g.math('MULTIPLY',share,.31),
                   g.node('MapRange',grain(.19,.67,5.),.32,.68,.11,.47).outputs[0])
    tones = []
    for k in (0,1):
        tone = g.node('RGB')
        for frame,phase in moments:
            use = color('2b5c78',dict(day=1.04,evening=.83,dawn=.71,dusk=.31,night=.12)[phase])
            key(tone.outputs[0],'default_value',bd._low_sky(phase) if k else use,frame)
        tones.append(tone.outputs[0])
    body = g.node('Emission',g.blend(shine,*tones),1.)
    # The sun stands over the river mouth in the evening. Its path breaks up on the swell.
    ray = g.math('DIVIDE',g.math('MULTIPLY',g.math('SUBTRACT',x,lens.x),bd.focus/lens.c),
                 g.math('SUBTRACT',d,lens.d))
    side = g.daily({p: bd.sunrise if p=='dawn' else bd.sunset for p in bd.lighting})
    off = g.math('DIVIDE',g.math('SUBTRACT',ray,side),2.3)
    band = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',off,off),-1.))
    chop = g.node('MapRange',grain(1.4,4.1,2.),.49,.66,0.,1.).outputs[0]
    gold = g.node('Emission',color('ffcf96'))
    g.set(gold.inputs[1],g.math('MULTIPLY',g.math('MULTIPLY',band,chop),
                                g.daily(dict(evening=1.5,dusk=.12,dawn=.9,day=.08,night=.03))))
    air = g.node('Emission')
    for frame,phase in moments:
        key(air.inputs[0],'default_value',bd._air(phase,.4),frame)
    haze = g.math('MULTIPLY',g.math('POWER',share,.75),.43)
    lit = g.node('AddShader',body.outputs[0],gold.outputs[0])
    return d, g.node('MixShader',haze,lit.outputs[0],air.outputs[0]).outputs[0]


def harbour():
    """The basin, the river and its long reach between the two banks."""
    mat = material('Fjord')
    tree = mat.node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('0f3453'),color('396685')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .114
    bs.inputs['Metallic'].default_value = .273
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    # The far reach turns away from the lens and would mirror the ground beyond the horizon.
    g = bd._Graph(mat)
    out = tree.nodes['Material Output'].inputs['Surface']
    d,sheen = low_light(g)
    share = g.node('MapRange',d,17.,45.,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0]
    tree.links.new(g.node('MixShader',share,out.links[0].from_socket,sheen).outputs[0],out)
    mat.cycles.emission_sampling = 'NONE'
    def ripple(x,d):
        swell = .711*sin(.746*x+.681*d)+.417*cos(1.413*x-.841*d)
        z = .0124*sin(1.076*x+3.781*d+swell)+.0071*cos(.947*x-5.894*d+.671*swell)
        return xyz(x,d,level(d)+z+.0046*sin(.794*x+11.718*d+swell))
    grid_mesh('Göta älv',252,190,lambda i,j: ripple(-33.264+.264*i,-17.6+.223*j),mat)
    def reach(i,j):
        d = 24.3+(sea_road-24.3)*(j/98.)**1.13
        a,b = landing(d)-.7,strand(d)+.7
        return ripple(a+(b-a)*i/72.,d)-xyz(0.,0.,.02*(1.-j/98.))
    grid_mesh('Göta älv • farled',72,98,reach,mat)
    # The painted sheet runs on behind the bridge to the horizon.
    far = surface('Distance • Göta älv','2b5c78',.3)
    g = bd._Graph(far)
    tree = far.node_tree
    tree.links.new(low_light(g)[1],tree.nodes['Material Output'].inputs['Surface'])
    far.cycles.emission_sampling = 'NONE'
    def open_sea(i,j):
        d = 43.+61.*(j/44.)**1.2
        a = lens.reach(d)
        return xyz((i/24.-.5)*2.*a,d,level(d)-.09*max(0.,1.-(d-43.)/24.))
    sheet = grid_mesh('Valley • Rivö fjord',24,44,open_sea,far)
    sheet.visible_shadow = False


def embankment(label,route,lift=.02):
    """Granite walls with a pale coping along the water."""
    f = Frame(label)
    for (a,b),(x,d) in zip(route,route[1:]):
        k,q = hisingen.size(b),hisingen.size(d)
        p,r = hisingen.base(b)+lift*k,hisingen.base(d)+lift*q
        f.face([(a,b,level(b)-.23),(x,d,level(d)-.23),(x,d,r),(a,b,p)],stonework[0])
        n = hypot(x-a,d-b)
        u,v = -(d-b)/n,(x-a)/n
        f.face([(a-.03*u,b-.03*v,p+.018*k),(x-.03*u,d-.03*v,r+.018*q),
                (x+.17*q*u,d+.17*q*v,r+.018*q),(a+.17*k*u,b+.17*k*v,p+.018*k)],stonework[1])
        f.face([(a-.03*u,b-.03*v,p-.04*k),(x-.03*u,d-.03*v,r-.04*q),
                (x-.03*u,d-.03*v,r+.018*q),(a-.03*u,b-.03*v,p+.018*k)],stonework[1])


def crag(label,x,d,z,rx,rd,h,seed,*,flat=.36,heath=.42,tone='b39d92',n=26,m=8):
    """A bare granite back, split by the ice, with heather in the hollows. Also returns its slope."""
    rng = Random(seed)
    phase = rng.uniform(0.,50.)
    def slope(r,a):
        wide = 1.+.23*noise.noise((1.3*cos(a)+phase,1.3*sin(a),phase))+.09*noise.noise((4.1*cos(a),4.1*sin(a)+phase,.7))
        fall = max(0.,(r-flat)/(1.-flat))
        step = .1*noise.noise((3.1*r*cos(a)+phase,3.1*r*sin(a),r*2.3))+.06*noise.noise((7.*r*cos(a),7.*r*sin(a)+phase,1.9))
        return x+rx*r*wide*cos(a),d+rd*r*wide*sin(a),z+h*(1.-1.18*fall**1.35+step*(1.-r**6))
    points,faces,slots = [xyz(x,d,z+h)],[],[]
    for j in range(1,m+1):
        points.extend(xyz(*slope((j/m)**.8,2.*pi*(i+.5*(j%2))/n)) for i in range(n))
    def tint(row):
        return int(rng.random()<heath*(1.-row/m)*1.5)
    for i in range(n):
        faces.append((0,1+i,1+(i+1)%n))
        slots.append(tint(0))
    for j in range(1,m):
        lo,hi = 1+(j-1)*n,1+j*n
        for i in range(n):
            k = (i+1)%n
            pair = ((lo+i,hi+i,lo+k),(lo+k,hi+i,hi+k)) if j%2 else ((lo+i,hi+i,hi+k),(lo+i,hi+k,lo+k))
            faces.extend(pair)
            slots.extend(tint(j) for _ in pair)
    mats = [bd._matter(tone,veil,.1,shade=.64,grain=3.1,bump=.04),bd._matter('75804f',veil,.1,shade=.66,grain=3.4)]
    ob = mesh(label,points,faces,mats,False,slots)
    ob.visible_shadow = not label.startswith('Valley ')
    return ob,slope


def karlatornet(h):
    """Four slim shafts that turn by a quarter of a circle about two thirds of the way up."""
    b = bd.city_parts()
    skin = bd.facade('c3c9cb',.105,.098,pane=(.74,.64),frame='edf0ee',glass=('3a5266','a9c3d2'),
                     lit=.3,haze=None)
    side = ((-1.,-1.),(-.13,-1.),(-.13,-.8),(.13,-.8),(.13,-1.))
    plan = [(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a)) for a in (0.,.5*pi,pi,1.5*pi) for u,v in side]
    heights = [0.,.3,.54]+[.54+.017*k for k in range(1,17)]+[.9,1.]
    last = None
    for z in heights:
        t = min(1.,max(0.,(z-.54)/.272))
        turn = .5*pi*t*t*(3.-2.*t)
        w = .073*h*(1.-.17*abs(sin(2.*turn))-.05*t)
        row = [(w*(x*cos(turn)-y*sin(turn)),w*(x*sin(turn)+y*cos(turn)),z*h) for x,y in plan]
        for j in range(20) if last else ():
            k = (j+1)%20
            b.face([last[j],last[k],row[k],row[j]],'5b6b79' if j%5 in (1,2,3) else skin)
        last = row
    b.face(last,'8d979d')
    b.block(0.,0.,1.008*h,.08*h,.08*h,.016*h,'aeb7bb')
    for s in (-1,1):
        b.block(s*.05*h,-.05*h,1.012*h,*([.011*h]*3),bd._spark('ff4a30',9.))
    return b


def kuggen(h):
    """The cogwheel of Lindholmen. Each floor overhangs the one below, in six reds and a green."""
    b = bd.city_parts()
    reds = ('c8402f','a52b2a','dd6238','8d2431','e2794a','b8352c','7d9150')
    n = 18
    for j in range(5):
        r,z = h*(.43+.035*j),.2*h*j
        for k in range(n):
            a,c,e = (2.*pi*(k+t)/n for t in (0.,.5,1.))
            p,q,s = (r*cos(a),r*sin(a)),(1.1*r*cos(c),1.1*r*sin(c)),(r*cos(e),r*sin(e))
            for m,(v,w) in enumerate(((p,q),(q,s))):
                b.face([(*v,z),(*w,z),(*w,z+.2*h),(*v,z+.2*h)],
                       'cool' if (k+j)%3==0 and m else reds[(3*k+2*j+m)%7])
    b.face([(1.05*r*cos(2.*pi*k/n),1.05*r*sin(2.*pi*k/n),h) for k in range(n)],'8a4038')
    b.block(0.,0.,1.05*h,.4*h,.4*h,.1*h,'d8d3cb')
    return b


def masthugg_church(h):
    """Hand-made red brick and red tiles, a copper spire. The choir in the east faces the harbour."""
    b = bd.city_parts()
    w,l = .3*h,.62*h
    b.block(0.,.06*h,.11*h,w,l,.22*h,'redbrick')
    b.block(0.,-.13*h,.11*h,1.62*w,.2*h,.22*h,'redbrick')
    for x,y,a,c in ((0.,.06*h,w,l),(0.,-.13*h,.2*h,1.62*w)):
        along = l==c
        def at(u,v,z):
            return (x+u,y+v,z) if along else (x+v,y+u,z)
        o = .54*a
        for s in (-1,1):
            face = [at(s*o,-.51*c,.21*h),at(s*o,.51*c,.21*h),at(0.,.51*c,.4*h),at(0.,-.51*c,.4*h)]
            b.face(face if (s>0)==along else face[::-1],'redtile')
        for s in (-1,1):
            face = [at(-.5*a,s*.5*c,.215*h),at(.5*a,s*.5*c,.215*h),at(0.,s*.5*c,.39*h)]
            b.face(face if (s<0)==along else face[::-1],'redbrick')
    bd.lathe(b,0.,-.25*h,[(0.,.13*h),(.2*h,.13*h)],'redbrick',6,pi/6)
    bd.lathe(b,0.,-.25*h,[(.2*h,.145*h),(.34*h,.01*h)],'redtile',6,pi/6)
    for k in range(4):
        for s in (-1,1):
            bd._pane(b,0.,.06*h,s*.5*pi,.5*w+.004*h,(k-1.5)*.13*h,.05*h,.045*h,.12*h,'honey')
    x,y,q = .235*h,.31*h,.175*h
    bd._square(b,x,y,[(0.,q),(.74*h,.93*q),(.755*h,1.03*q),(.77*h,1.03*q)],'redbrick')
    for k in range(4):
        for u in (-.24,0.,.24):
            bd._pane(b,x,y,.5*pi*k,.475*q,u*q,.57*h,.15*q,.12*h,'cool')
    bd._square(b,x,y,[(.77*h,1.05*q),(.82*h,.66*q),(.98*h,.03*q)],'copper')
    b.tube((x,y,.97*h),(x,y,1.03*h),.006*h,'Gold leaf',n=4)
    return b


def nya_alvsborg(w):
    """The island fortress in the river mouth: low granite bastions round a square tower."""
    b = bd.city_parts()
    stone,ring = '9b9490',[]
    for k in range(5):
        a = 2.*pi*k/5.+.3
        for r,o in ((.4,-.36),(.56,-.13),(.56,.13),(.4,.36)):
            ring.append((r*w*cos(a+o),.72*r*w*sin(a+o)))
    for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):
        b.face([(x,y,0.),(u,v,0.),(.94*u,.94*v,.17*w),(.94*x,.94*y,.17*w)],stone)
    b.face([(.94*x,.94*y,.17*w) for x,y in ring],'8c8f6d')
    for x,y,l in ((-.2,.05,.3),(.24,.09,.24),(.04,-.13,.2)):
        b.block(x*w,y*w,.22*w,l*w,.09*w,.12*w,'e8d9b6')
        bd.frieze(b,x*w,y*w,[(.275*w,(l+.02)*w,.11*w),(.35*w,l*w,.012*w)],'a3503b')
    bd._square(b,-.02*w,.1*w,[(.1*w,.17*w),(.5*w,.16*w)],stone)
    bd._square(b,-.02*w,.1*w,[(.5*w,.18*w),(.57*w,.09*w)],'slate')
    bd.lathe(b,-.02*w,.1*w,[(.56*w,.035*w),(.65*w,.035*w),(.72*w,.005*w)],'slate',6)
    return b


def hammerhead(p,h,rng):
    """Red luffing cranes across the river, with splayed legs and a braced boom."""
    a,b = .143*h,.094*h
    for s in (-1,1):
        for t in (-1,1):
            p.box(s*a,t*b,.056,.213,.223,.121,'Cast iron')
            p.beam((s*a,t*b,.097),(s*.056*h,t*.043*h,.381*h),.046*h,.043*h,'Port red')
        p.beam((s*a,-b,.137),(s*a,b,.137),.037*h,.031*h,'Steel red')
        p.tube((s*a,-b,.247),(s*.053*h,b*.35,.376*h),.019,'Steel red',n=4)
    p.box(.0,.0,.369*h,.203*h,.143*h,.049*h,'Port red')
    p.tube((.0,.0,.381*h),(.0,.0,.496*h),.069*h,'Steel red',.057*h,n=8)
    p.box(-.047*h,.0,.467*h,.297*h,.155*h,.051*h,'Port red')
    p.box(-.119*h,.0,.531*h,.149*h,.121*h,.126*h,'Steel red')
    p.box(.057*h,-.073*h,.539*h,.089*h,.076*h,.101*h,'Pale courses')
    panel(p,.057*h,-.119*h,.551*h,.074*h,.046*h,pane(rng,True))
    for s in (-1,1):
        def at(t,edge):
            return (.061+.313*t)*h,s*.046*h*(1.-.496*t),(.49+.491*t+edge*.026)*h
        p.beam(at(.0,-1),at(1.,-1),.031,.036,'Steel red')
        p.beam(at(.0,1),at(1.,1),.031,.036,'Port red')
        for i in range(13):
            p.tube(at(i/13.,(-1)**i),at((i+1)/13.,(-1)**(i+1)),.013,'Steel red',n=4)
        pivot = (-.159*h,s*.044*h,.761*h)
        p.tube((-.131*h,s*.071*h,.581*h),pivot,.039,'Port red',n=5)
        p.tube((.0,.0,.483*h),pivot,.027,'Steel red',n=5)
        p.tube(pivot,at(.89,1),.013,'Cast iron',n=4)
        p.tube(at(1.,1),(.374*h,.0,.499*h),.009,'Cast iron',n=4)
        p.tube((-.18*h,s*.059*h,.411*h),pivot,.017,'Steel red',n=4)
    p.box(.374*h,.0,.476*h,.079,.079,.133,'Mustard')
    p.box(.369*h,.0,.989*h,.117,.171,.086,'Port red')
    p.lump(.371*h,.0,1.011*h,.027,.027,.031,'Signal red',n=6)


def north_shore():
    """Frihamnen and Ringön on the quay, Lindholmen at the bend and Kvillebäcken behind them."""
    rng = Random(1911)
    front = [(x,frihamnen(x)) for x in (-4.6,-4.5,-4.1,-3.4,-2.,-.6)]
    front += [(1.4+1.9*k,frihamnen(1.4+1.9*k)) for k in range(20)]
    embankment('Frihamnen • kajmur',[(strand(d),d) for d in range(56,22,-2)]+front)
    embankment('Valley • Eriksberg • kajmur',[(strand(d),d) for d in range(104,55,-2)])
    hisingen.quay([(strand(d),d) for d in range(104,22,-3)]+front)
    paving = bd._matter('aa9d92',veil,.1,shade=.82,grain=.8,pools=.5)
    def ground(i,j):
        s,t = i/46.,j/26.
        x = -4.55+46.*s**1.5
        d = frihamnen(x)+t*(56.-frihamnen(x))
        x += (strand(d)+4.55)*(1.-s)**4
        return xyz(x,d,hisingen.ground(x,d)-.035)
    grid_mesh('Northern shore',46,26,ground,paving)
    def mark(i,j):
        d = 45.+61.*j/30.
        a = strand(d)
        x = a+(lens.reach(d)+3.-a)*i/20.
        return xyz(x,d,hisingen.ground(x,d)-.14*hisingen.size(d))
    grid_mesh('Valley • Hisingen • mark',20,30,mark,paving).visible_shadow = False
    # The pier behind the stern of Viking, with its sheds and one of the last luffing cranes.
    f = Frame('Frihamnen • pir',1.43,18.03,.0,-3.)
    f.box(.0,.0,-.17,2.31,5.1,.86,'Granite embankment')
    f.box(.0,.0,.263,2.38,5.17,.034,'Pale courses')
    for x,d,l in ((-.36,.41,1.94),(-.36,-1.55,1.53)):
        q = f.child(x,d,.28)
        q.box(.0,.0,.21,.93,l,.42,'Market brick')
        q.prism([(-.49,.41),(.49,.41),(.0,.63)],-.5*l,l,'Market brick')
        for s in (-1,1):
            q.face([(.0,-.53*l,.665),(s*.53,-.53*l,.4),(s*.53,.53*l,.4),(.0,.53*l,.665)][::s],'Grey seams')
        for k in range(5):
            panel(q,(k-2)*.171,-.5*l-.006,.17,.117,.24,'Maroon' if k%2 else pane(rng,True))
    for k in range(8):
        f.box(1.08,-2.2+.63*k,.31,.06,.06,.09,'Cast iron')
    for x,d,h,a in ((2.27,17.2,2.43,-17.),(10.37,22.7,2.63,-21.)):
        hammerhead(Frame('Frihamnen • kranar',x,d,.27,a),h,rng)
    put = hisingen.put
    put(karlatornet(4.35),-.13,44.6,.52,name='Karlatornet')
    for name,x,d,h,w,tone in (('Cassiopeja',-1.03,46.9,2.21,.55,'c9bfb0'),('Auriga',.79,47.6,1.79,.5,'a9b2b7'),
                              ('Virgo',-1.81,45.1,1.27,.57,'b98a72')):
        put(bd.skyscraper(h,w,.84*w,style='fins' if h>1.6 else 'stone',tone=tone,pitch=.115,
                          storey=.11,podium=False),x,d,.52,name='Karlastaden • '+name)
    put(kuggen(.63),-2.77,33.4,.3,name='Lindholmen • Kuggen',haze=.08)
    put(bd.gantry(1.31,1.47,tone='e2641a',trolley='f3efe6'),-2.79,50.3,-.53,name='Eriksbergskranen',haze=.1)
    # Backa kyrka: whitewashed, the choir on the right, a pyramid on the tower.
    put(bd.church(2.33,1,wall='white',roof='5b4a4c',cap='4a4d57',head='pyramid',storeys=2),
        9.17,30.7,-1.31,name='Backa kyrka',haze=.07,flood=.45)
    hisingen.reserve(8.9,27.6,3.9,4.1)
    for k in range(13):
        hisingen.tree(7.31+.29*k+.21*(k%2),29.3-1.27*(k%3),.27+.05*(k%4))
    for x,d,h in ((19.4,46.,1.72),(21.3,48.1,1.72),(23.2,50.2,1.72)):
        put(bd.skyscraper(h,1.9,.42,style='slab',tone='d9cdbb',pitch=.14,storey=.145),x,d,.2,name='Backa • lameller %d'%x)
    blocks = Random(1919)
    def quarters(x,d):
        if d<25.4 or (x>14. and d<32.):
            return 'industry'
        if x<6.:
            return 'quarter' if d<37. else blocks.choice(('villas','villas','copse'))
        if d<37.:
            return blocks.choice(('quarter','quarter','villas','park'))
        return blocks.choices(('quarter','villas','estate','copse'),
                              (max(.0,7.-.1*d),3.,1.2,max(.3,.06*d-1.6)))[0]
    hisingen.fill(quarters,walls=('efe3cd','dcbf93','c98463','e9e0d6','b4593f','cfc6bb','b7bfb8','f3ead9'),
                  roofs=('8c4334','4a4f59','a2543f','5b606a','3f434d','7a3c33'),
                  roof=('hip','gable','flat'),floors=(3,4,4,5),slabs=(5,6,8),leafy=.6,lamps=0,lit=.31,
                  trees=('33513a','4b6b3c','2b4634','66813f'),
                  where=lambda x,d: x>strand(d)-.6 and d>frihamnen(x)-.6)
    hisingen.stats()


def south_shore():
    """Masthugget with its church on the rock, the ferries to Denmark and the wooden Majorna."""
    embankment('Masthuggskajen • kajmur',[(landing(d),d) for d in range(12,57,2)])
    embankment('Valley • Majnabbe • kajmur',[(landing(d),d) for d in range(56,105,2)])
    majorna.quay([(landing(d),d) for d in range(9,105,3)])
    paving = bd._matter('aa9d92',veil,.1,shade=.82,grain=.8,pools=.5)
    majorna.hill(-22.,47.,9.,.93,8.).hill(-13.1,51.,3.3,.72,5.)
    def ground(i,j):
        d = 12.+44.*j/30.
        b = landing(d)
        x = b-(lens.reach(d)+5.+b)*i/18.
        return xyz(x,d,majorna.ground(x,d)-.035)
    grid_mesh('Shore',18,30,ground,paving)
    def mark(i,j):
        d = 45.+61.*j/30.
        b = landing(d)
        x = b-(lens.reach(d)+3.+b)*i/20.
        return xyz(x,d,majorna.ground(x,d)-.14*majorna.size(d))
    grid_mesh('Valley • Majorna • mark',20,30,mark,paving).visible_shadow = False
    x,d = -10.35,50.2
    z = majorna.base(d)
    _,slope = crag('Masthugget • berget',x,d,z-.1,2.05,2.9,1.41,1914)
    majorna.reserve(x,d,3.5,4.7)
    bd.put(masthugg_church(1.87),'Masthuggskyrkan',x-.31,d+.1,z+1.21,.41,haze=.1,flood=.4)
    for k in range(23):
        majorna.trees.append((*slope(.7+.07*(k%4),1.35+.163*k),.15+.04*(k%3)))
    majorna.put(bd.column(1.43,tone='a89c94',figure='4c6a62'),-14.1,49.4,name='Sjömanstornet',haze=.16)
    # The ferry to Frederikshavn lies along the quay, another one is on her way out.
    majorna.put(bd.skyscraper(.74,2.9,.7,style='ribbon',tone='ece8e0',pitch=.16,storey=.18,podium=False),
                -19.3,25.6,1.05,name='Danmarksterminalen')
    ferry = dict(hull='f4f1ea',tone='fbf9f4')
    bd.put(bd.ship(3.5,'ferry',**ferry),'Stena Danica',-17.05,25.4,level(25.4),1.03,haze=.05)
    bd.put(bd.ship(2.7,'ferry',**ferry),'Stena Jutlandica',-7.63,37.1,level(37.1),2.35,haze=.07)
    for u,d,l,turn in ((-9.9,33.,.47,.5),(-5.1,30.4,.51,2.7),(-6.9,45.,.4,.3),(-4.2,41.,.4,2.2)):
        bd.put(bd.ship(l,'sail'),'Segelbåt',u/lens.scale(d,level(d)),d,level(d),turn,haze=.06)
    streets = Random(1870)
    def quarters(x,d):
        return 'industry' if x>landing(d)-2.6 and d<31. else streets.choices(('old','villas','copse','park'),
                                                                            (5.,2.4,max(.3,.05*d-1.1),.7))[0]
    majorna.fill(quarters,walls=('f0d58e','dfae5f','d3d7ad','f3e6cb','bf5f4d','c9b48e','e9c9a8','aebfae'),
                 roofs=('8c4334','4f3936','454a54','9a4f3c','3a3e46','6d5a52'),roof=('gable','hip'),old=('gable',),floors=(3,3,3),
                 leafy=.85,lamps=0,lit=.31,trees=('33513a','4b6b3c','2b4634','66813f'),
                 where=lambda x,d: x<landing(d)+.6)
    majorna.stats()


def bohus(w):
    """The border fortress on its rock, with the thick round tower that is called Fars hatt."""
    b = bd.city_parts()
    for x,y,l,q in ((0.,-.3,1.,.07),(0.,.3,1.,.07),(-.47,0.,.07,.6),(.47,0.,.07,.6)):
        b.block(x*w,y*w,.13*w,l*w,q*w,.26*w,'bfb2a3')
    for x,y,r,h in ((.07,.04,.17,.62),(-.47,-.3,.1,.36),(.47,-.3,.1,.33),(.47,.3,.09,.3)):
        bd.lathe(b,x*w,y*w,[(0.,1.12*r*w),(.8*h*w,r*w),(h*w,r*w)],'cbbfb0',14)
        bd.lathe(b,x*w,y*w,[(h*w,1.08*r*w),((h+.45*r)*w,.05*r*w)],'6c5f5e',14)
    return b


def outer_reach():
    """The bridge, the skerries and the open Kattegat, all of it on the painted sky."""
    def at(u,d):
        return u/lens.scale(d,level(d)),d,level(d)
    x,d,z = at(-4.53,62.)
    bd.put(bd.bridge(6.5,2.31,'suspension',width=.25,tone='5f9a80',deck=.45),'Älvsborgsbron',
           x,d,z,-.2,haze=.15,paint=True)
    for k,(u,d,w,h) in enumerate(((-5.62,88.,.95,.16),(-5.05,97.,1.7,.2),(-3.72,79.,1.5,.17),(-3.05,86.,1.5,.3),
                                  (-4.31,100.,1.3,.2),(-6.31,82.,1.3,.26),(-2.61,95.,2.2,.42),(-6.8,98.,2.4,.35),
                                  (-7.9,93.,2.6,.45),(-3.45,99.,1.2,.23))):
        x,d,z = at(u,d)
        crag('Valley • skerry %d'%k,x,d,z-.03,w,.6*w,h,41+k,flat=.2,heath=.25,tone='c0a79c',n=14,m=5)
    x,d,z = at(-3.72,78.7)
    bd.put(nya_alvsborg(1.27),'Nya Älvsborg',x,d,z+.13,.2,haze=.27,paint=True)
    x,d,z = at(-5.62,88.)
    bd.put(bd.lighthouse(.83),'Skärgårdsfyr',x,d,z+.1,haze=.22,paint=True)
    x,d,z = at(-4.63,92.)
    bd.put(bd.ship(1.35,'container',hull='2f5878'),'Containerfartyg',x,d,z,3.,haze=.3,paint=True)
    # Wooded rock on every side, and the opening to the sea between them.
    bd.hills('Bohuslän',[(-24,.9),(-17,1.2),(-12,.85),(-9.7,.4),(-8.7,-.7),(-2.4,-.7),(-1.5,.35),(1,.7),(5,1.),
                         (9,1.25),(12.7,1.55),(16,1.2),(20,1.6),(24,1.5)],152.,.4135,haze=.6,seed=5)
    ridge = bd.hills('Angered',[(-24,.6),(-19,.95),(-14.5,.7),(-11,.45),(-8.9,.1),(-8.2,-.8),(-2.1,-.8),(-1.3,.2),
                                (2,.4),(6,.55),(9.4,.8),(11.6,1.05),(13.4,.7),(15.7,.9),(19,1.15),(22,.95),(25,1.)],
                     114.,.4155,haze=.36,woods=('35523f','6a7f4c'),seed=8)
    bd.hills('Ramberget',[(-24,1.5),(-20.5,1.95),(-17.2,1.75),(-14.4,2.05),(-12.1,1.3),(-9.2,.4),(-7.6,.1),(-7.,-.9),(-2.75,-.9),
                          (-2.45,.45),(-1.7,.5),(-.7,.62),(.05,.85),(.55,1.4),(1.1,1.72),(1.9,1.83),(2.8,1.77),(3.7,1.5),
                          (5.1,1.),(7.3,.6),(10,.45),(16,.55),(24,.5)],
             67.,.4245,haze=.17,woods=('2a4635','587040'),rock=('b39e92','877a7b'),treeline=.95,rugged=.42,
             spread=3.6,canopy=.09,seed=3)
    bd.put(bohus(1.5),'Bohus fästning',*ridge.crest(11.6),.25,haze=.35,flood=.4,paint=True)
    for k,u in enumerate((17.3,18.,18.7,19.6,20.3)):
        bd.put(bd.skyscraper(.62+.13*(k%2),1.15,.3,style='slab',tone='d9cdbb',pitch=.17,storey=.15),
               'Hammarkullen %d'%k,*ridge.crest(u),.1,haze=.36,paint=True)


def parasol(f,rng,r,cloth):
    h = .269+.14*r
    f.tube((.0,.0,.0),(.0,.0,h+.106),.013,'White paint',.009,n=5)
    f.tube((.0,.0,.044),(.0,.0,.103),.051,'Varnish',.089,n=6)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        m = .5*(a+b)
        mat = cloth if i%2 else 'Snow paint'
        u,v = radial(r,a,h),radial(r,b,h)
        f.face([(.0,.0,h+.094),u,v],mat)
        f.face([u,radial(r,a,h-.031),radial(.976*r,m,h-.046),radial(r,b,h-.031),v],mat)
    for i in range(3):
        q = spoke(f,.159,i*2.*pi/3.)
        q.tube((.0,.0,.0),(.0,.0,.071),.023,'Black paint',n=4)
        q.box(.0,.0,.066,.081,.081,.024,'Deck')
        q.box(.0,-.043,.087,.071,.013,.079,'Varnish')
        if rng.random()<.667:
            visitor(q.child(z=.049,turn=179.),rng,.166,True)


def harbour_houses():
    """Steel-framed cafés at the foot of the mast yard, room for the two gangways."""
    rng = Random(1884)
    p = city.child(z=quay,name='Bommens kaj • hamnkrog')
    for x in (-3.639,-2.296,-.953,.39,1.733):
        f = p.child(x,4.534)
        w,b = 1.277,1.567
        h = rng.uniform(.641,.683)
        f.box(.0,.0,h*.5,w,b,h,'Market brick')
        wall = f.child(.0,-b*.5)
        wall.prism([(-w*.5,h),(w*.5,h),(.0,h+.343)],-.003,b,'Market brick')
        for s in (-1,1):
            f.face([(.0,-b*.5-.07,h+.389),(s*.684,-b*.5-.07,h+.023),
                    (s*.684,b*.5+.041,h+.023),(.0,b*.5+.041,h+.389)][::s],'Grey seams')
            wall.beam((s*.683,-.057,h+.019),(.0,-.057,h+.387),.044,.059,'White lime')
            wall.box(s*.617,-.019,h*.5,.094,.089,h,'Maroon')
        for j in (-1,0,1):
            a = wall.child(j*.339,.0,.066)
            arch(a,.293,.327,.117,.021,'Pale courses',pane(rng,True),n=5)
            panel(a,.0,-.029,.171,.014,.343,'Lapis')
        wall.box(.0,-.093,.579,1.193,.231,.031,'White paint')
        wall.box(.0,-.207,.543,1.193,.021,.066,'Canvas')
        wall.box(.0,-.031,h,.227,.033,.231,'White lime')
        panel(wall,.0,-.056,h,.153,.173,pane(rng))
        wall.light('Hamnkrog',(.0,-.541,.311),.443,.143,'ffbf78')
    for i in range(11):
        x = -4.734+i*.749
        parasol(p.child(x,3.287),rng,.296,'Sail' if i%4 else 'Canary')
    for x,d in ((-4.979,3.447),(3.191,5.497),(3.993,4.747),(3.836,5.771),
                (4.736,6.76),(5.944,6.447)):
        linden(p.child(x,d),rng.uniform(.877,1.673),.409,rng)
    for j in range(30):
        x = rng.uniform(-4.87,3.988)
        d = rng.uniform(1.841,2.551)
        visitor(p.child(x,d,.0,rng.uniform(-173.,171.)),rng)
    # A low glass gallery connects the west side of the office campus.
    p.box(5.733,4.414,.541,1.178,2.384,1.093,'Dark glass')
    p.box(5.733,4.414,1.117,1.287,2.446,.096,'Studio white')
    for k in range(7):
        q = p.child(5.223+.174*k,3.207)
        panel(q,.0,.0,.569,.157,.843,pane(rng))
        q.box(.084,-.013,.571,.019,.043,.996,'Aluminium')


def atrium(p,rng):
    """The striped side wing, split into sections around projecting glazed stairs."""
    for i,(x,w,b,layers) in enumerate(((1.364,2.727,2.716,5),(4.113,2.678,2.917,7),
                                      (6.919,2.864,2.739,6),(9.319,1.796,2.587,4))):
        f = p.child(x,.0)
        top = .291*(layers+1)
        f.box(.0,.0,.5*top,w,b,top,'Studio white')
        for j in range(layers+1):
            z = .291*j+.149
            f.box(.0,.0,z,w+.029,b+.033,.149,'Office blue')
            if j in (1,layers):
                f.box(.0,.0,z+.097,w+.039,b+.046,.061,'Sky red')
            for y,span,angle in ((-b*.5,w,.0),(.0,b,-90.)):
                side = f.child(.0 if not angle else -w*.5,y,z,angle)
                count = round(span/.169)
                for k in range(count):
                    u = ((k+.5)/count-.5)*span
                    panel(side,u,-.023,.0,.907*span/count,.126,
                          pane(rng) if rng.random()<.271 else
                          rng.choice(('Command deck','Glazed blue','Dark glass')))
                    if k%5==0:
                        side.box(u+.472*span/count,-.027,.0,.016,.031,.239,'Aluminium')
        f.box(.0,.0,top+.047,w+.169,b+.149,.106,'Aluminium')
        f.box(.0,.0,top+.11,w+.046,b+.047,.051,'Grey seams')
        for k in (-1,1):
            f.box(k*.264*w,.211,top+.209,.537,.633,.186,'White lime')
            f.box(k*.264*w,.211,top+.307,.549,.667,.044,'Grey seams')
            f.tube((k*.137*w,-.363,top+.116),(k*.137*w,-.363,top+.471),.033,'Aluminium',n=6)
        stair = f.child(w*.393,-b*.5+.061)
        profile(stair,((.0,.309),(top+.237,.309),(top+.311,.323),(top+.336,.289)),
                'Studio white',12,phase=pi/12,closed=True)
        for j in range(layers+1):
            z = .291*j+.091
            profile(stair,((z,.319),(z+.144,.319)),'Command deck',12,phase=pi/12)
        for s in (-1,1):
            stair.box(s*.149,-.282,.5*top,.026,.109,top+.196,'Aluminium')
        if i<3:
            f.light('Atrium',(.0,-b*.5-.719,.397),2.321,.317,'ffbb71',(.0,.0,.814))


def offices():
    rng = Random(1978)
    p = city.child(z=quay,name='Läppstiftet • kontorslänga')
    atrium(p.child(11.347,4.734),rng)
    # Sloping zinc arcade roof and full-height gallery lights along the quay.
    f = p.child(16.416,2.319)
    f.box(.0,.0,.443,10.127,1.141,.919,'Pale courses')
    f.box(.0,-.573,.431,10.048,.061,.719,'Command deck')
    for i in range(36):
        x = (i-17.5)*.277
        panel(f,x,-.607,.433,.267,.687,pane(rng,i%7==0))
        f.box(x+.131,-.618,.446,.017,.043,.741,'Aluminium')
        if i%3==1:
            f.tube((x,-.869,.0),(x,-.793,.949),.036,'Studio white',.047,n=7)
            f.tube((x,-.791,.817),(x,-1.157,1.049),.029,'Sky red',n=6)
    f.face([(-5.147,-1.173,1.041),(5.147,-1.173,1.041),
            (5.147,.671,.934),(-5.147,.671,.934)],'Tin sheet')
    f.box(.0,-1.153,1.027,10.343,.074,.076,'Studio white')
    for j in range(19):
        x = (j-9)*.564
        f.beam((x,-1.16,1.053),(x,.613,.953),.031,.027,'Aluminium')
    # Shops, offices and the path down to the small-craft berths.
    town = District('Lilla Bommen',1982,.079)
    plots = ((13.593,-1.696,1.107,1.641,1.421),(15.634,-1.163,2.583,2.861,1.789),
             (18.637,-.887,2.936,2.614,2.076),(21.736,-.83,2.949,2.361,2.617),
             (18.851,-3.997,1.411,2.147,1.947),(21.25,-5.347,3.17,2.841,2.123))
    for x,d,w,b,h in plots:
        u,v = world(x,d)
        town.house(u,v,quay-.019,w,b,h,round(h/.389),rng.choice(('cream','white','stone')),
                   rng.choice(('copper','zinc','slate')),radians(turn),style='hip',
                   rise=.341,bays=round(w/.341),chimneys=1,dormers=True)
    for x,d in ((24.441,-.923),(27.747,-.947),(30.184,-.761)):
        for k in range(2):
            linden(p.child(x+k*.861,d),1.617,.587,rng)
    for x in (13.391,14.874,16.153,17.717,19.063,20.431,22.341):
        linden(p.child(x,.969),rng.uniform(.849,1.431),.453,rng)
    for x in (13.741,14.613,15.411,16.476):
        parasol(p.child(x,-3.841),rng,.344,'Sail')
    for j in range(31):
        x = rng.uniform(13.059,22.319)
        visitor(p.child(x,rng.uniform(.63,1.016),.0,rng.uniform(-171.,174.)),rng)
    for d in (-6.671,-2.931,1.176,4.831):
        for k in range(5):
            x = 25.217+3.421*k
            u,v = world(x,d)
            if d+1.613>=coast(landward,x):
                continue
            w = rng.uniform(2.673,3.226)
            h = rng.uniform(1.789,3.664)
            town.house(u,v,quay-.034,w,2.781,h,round(h/.393),
                       rng.choice(('cream','white','stone','sage','ochre','redbrick')),
                       rng.choice(('slate','zinc','copper','tile')),radians(turn),
                       style=rng.choice(('flat','gable','hip')),rise=.42,bays=8,
                       dormers=rng.random()<.417,chimneys=2)


def lift_bridge():
    """The white lift towers of Hisingsbron over the channel beyond Läppstiftet."""
    p = Frame('Hisingsbron',13.923,14.627,.0,38.)
    width = 2.667
    for s in (-1,1):
        a = p.child(2.716*s)
        a.box(.0,.0,.436,.691,width+.31,1.407,'Quay concrete')
        a.box(.0,.0,1.048,.811,width+.41,.229,'Aluminium')
        for side in (-1,1):
            b = a.child(d=side*1.377)
            # The lift towers flare slightly at their shoulders and splay outwards.
            edge = [(0.,.0,.611,.314,.296),(.0,.0,1.119,.253,.226),
                    (.0,.14*side,2.311,.174,.196),(.0,.356*side,3.346,.143,.167),
                    (.0,.396*side,3.451,.124,.173)]
            last = None
            for x,d,z,w,l in edge:
                row = [(x+u*w,d+v*l,z) for u,v in
                       ((-.56,-1.),(.61,-1.),(1.,-.47),(1.,.479),
                        (.61,1.),(-.61,1.),(-1.,.471),(-1.,-.471))]
                if last:
                    for j in range(8):
                        b.face([last[j-1],last[j],row[j],row[j-1]],'Bridge steel')
                last = row
            b.face(last,'Quay concrete')
            b.lump(.0,.376*side,3.473,.033,.033,.036,'Signal red',n=5)
            b.tube((s*.181,side*.371,3.347),(s*.394,side*.117,1.141),
                   .044,'Quay concrete',n=5)
            for k in range(3):
                b.tube((-s*(.143+.026*k),side*.317,3.243),
                       (-s*(.117+.026*k),side*.091,1.217),.012,'Grey seams',n=4)
            b.beam((s*.136,side*.273,2.927),(s*.784,.0,1.144),.087,.127,'Bridge steel')
    # Center deck and sloping approaches. Track lines are on the middle reservation.
    for a,b,z,t in ((-9.613,-2.717,.464,1.347),(-2.717,2.717,1.347,1.347),
                    (2.717,14.933,1.347,.339)):
        for j in range(10):
            d = (j/10.-.5)*width
            tone = 'Bridge steel' if j in (0,9) else 'Lead' if j in (1,8) else 'Grey seams'
            p.face([(a,d,z),(b,d,t),(b,d+width*.1,t),(a,d+width*.1,z)],tone)
        for s in (-1,1):
            p.beam((a,s*width*.5,z-.069),(b,s*width*.5,t-.069),.141,.171,'Bridge steel')
            p.tube((a,s*width*.5,z+.073),(b,s*width*.5,t+.073),.019,'Bridge steel',n=4)
            for j in range(round((b-a)/.317)):
                r = (j+.5)/round((b-a)/.317)
                p.box(a+r*(b-a),s*width*.5,z+r*(t-z)+.023,.017,.017,.116,'Bridge steel')
            p.tube((a,s*.349,z+.011),(b,s*.349,t+.011),.016,'Tin',n=4)
            if a>2.:
                for x in (6.11,10.166):
                    h = z+(x-a)/(b-a)*(t-z)
                    p.box(x,s*.916,h*.5-.327,.246,.281,h+.691,'Quay concrete')
        if a<.0 and b<.0:
            p.box(-6.314,.0,.407,.271,2.237,.914,'Quay concrete')
    for j in range(16):
        x = -7.347+j*1.271
        z = 1.347-max(.0,x-2.717)*.083-max(.0,-x-2.717)*.128
        for side in (-1,1):
            a = p.child(x,1.169*side,z)
            a.tube((.0,.0,.0),(.0,-.053*side,.497),.011,'Aluminium',n=4)
            a.box(.0,-.104*side,.491,.036,.153,.027,'Lamp glass')


def opera():
    """GöteborgsOperan. A brick fly tower, sweeping glass foyer and a folded metal roof."""
    rng = Random(1994)
    f = city.child(-18.716,-5.483,quay,-6.717,name='GöteborgsOperan • scen')
    f.box(-1.947,.164,.984,7.396,5.771,1.983,'Market brick')
    skylight = f.child(-1.469,.0)
    skylight.box(.0,.0,2.444,3.694,3.686,3.294,'Foundry brick')
    # Deep cornices, the raking machinery roof and its weatherproof vertical cladding.
    for s in (-1,1):
        q = skylight.child(s*1.014,.0,3.764)
        q.box(.0,.0,.179,1.819,3.779,.536,'Maroon')
        q.box(.0,.0,.469,1.903,3.847,.083,'Tin sheet')
        q.face([(x*s,d,z) for x,d,z in
                ((-.934,-1.976,.73),(.971,-1.976,.491),(.971,1.976,.491),(-.934,1.976,.73))][::s],
               'Grey seams')
        for k in range(14):
            d = (k-6.5)*.276
            q.beam((-.934*s,d,.751),(.971*s,d,.5),.027,.031,'Tin sheet')
    for k in range(17):
        x = (k-8)*.221
        t = skylight.child(x,-1.857,.0)
        t.box(.0,.0,3.279,.064,.091,1.854,'Clay')
        panel(t,.0,-.063,3.611,.159,.111,pane(rng))
        panel(t,.0,-.061,3.291,.161,.183,pane(rng))
    q = f.child(-4.969,-.01)
    q.box(.0,.0,1.096,1.574,5.497,2.239,'Cold lime')
    q.box(.0,.0,2.247,1.693,5.656,.114,'Lead')
    for i in range(5):
        q.box(.0,(i-2)*1.016,2.471,.716,.569,.437,'Zinc')
    for side in (-1,1):
        for i in range(14):
            x = -5.377+.487*i
            p = f.child(x,side*2.887)
            for j in range(3):
                p.box(.0,side*.179,.409+.523*j,.431,.051,.337,pane(rng))
            p.box(.221,side*.176,1.001,.046,.111,1.973,'Clay')
        f.box(-2.031,side*2.981,2.016,7.717,.311,.167,'Lead')
    # The glazed end turns in a broad half ellipse to face the guest harbour.
    p = f.child(.431,.0)
    profile(p,((.0,2.243),(1.971,2.243),(2.017,2.314),(2.101,2.271)),
            'Foundry brick',32,closed=True)
    def edge(a,r,z=.0):
        return .811+3.049*r*cos(a),3.14*r*sin(a),z
    def ridge(a):
        return 2.051+.684*cos(a)+.194*sin(a)
    for i in range(30):
        a,b = pi*(i/30.-.5),pi*((i+1)/30.-.5)
        for j in range(6):
            t,u = j/6.,(j+1)/6.
            v = [edge(a,1.,ridge(a)*t),edge(b,1.,ridge(b)*t),
                 edge(b,1.,ridge(b)*u),edge(a,1.,ridge(a)*u)]
            tone = pane(rng,j==1) if rng.random()<.43 else rng.choice(
                ('Office blue','Command deck','Glazed steel'))
            f.face(v,tone)
            f.tube(v[2],v[3],.021,'Aluminium',n=4)
        if i%3==0:
            f.tube(edge(a,1.041),edge(a,1.041,ridge(a)),.071,'Clay',n=8)
        f.tube(edge(a,1.),edge(a,1.,ridge(a)),.017,'White paint',n=4)
        f.face([edge(a,.683,2.839),edge(a,1.113,ridge(a)+.094),
                edge(b,1.113,ridge(b)+.094),edge(b,.683,2.839)],'Tin sheet')
        f.tube(edge(a,.683,2.839),edge(a,1.113,ridge(a)+.113),.021,'Aluminium',n=4)
        f.tube(edge(a,1.113,ridge(a)+.091),edge(b,1.113,ridge(b)+.091),
               .053,'White paint',n=6)
    profile(f.child(.817,.0),((2.041,2.041),(2.791,2.171),(2.861,2.171),
                             (3.307,1.317),(3.421,.914)),'Maroon',30,closed=True)
    for i in range(26):
        a = i*2*pi/26.
        p = f.child(.817,.0)
        p.tube(radial(2.177,a,2.869),radial(.927,a,3.424),.023,'Clay',n=5)
    for s in (-1,1):
        # Triangular outriggers and the two white rigging poles at the east entrance.
        d = 2.643*s
        q = f.child(.0,d,.0)
        q.tube((2.736,.0,.0),(1.791,-s*.334,4.181),.063,'Studio white',.017,n=8)
        q.line([(-1.871,.0,2.131),(1.791,-s*.334,4.133),(3.886,-1.14*s,2.779)],
               .019,'White paint',n=5)
        q.lump(1.794,-.334*s,4.183,.029,.029,.036,'Lamp glass',n=6)
        f.light('Foyer',(3.436,s*2.181,.576),4.31,.431,'ffbf73',(.911,.0,1.111))
    for i in range(6):
        a = -.953+i*.381
        u,d,z = edge(a,1.253)
        ensign(f.child(u,d),1.37,.361)
    for i in range(29):
        a = rng.uniform(-1.361,1.314)
        u,d,z = edge(a,rng.uniform(1.193,1.437))
        visitor(f.child(u,d,z,rng.uniform(-171.,171.)),rng)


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
        f.light('Pilot boat',(.076*l,.0,.266*l),.937,.143,'ffaf62')
        ensign(f.child(-.417*l,.0,.104*l,174.),.249*l,.127*l)
        visitor(f.child(.18*l,.0,.119*l,-39.),rng,.178)
    else:
        for j in range(2):
            visitor(f.child((-.201+.202*j)*l,.0,.099*l,93.),rng,.164,True)
        f.tube((-.23*l,-.216*l,.017),(-.059*l,.171*l,.261*l),.017,'Mast',n=5)
        f.lump(-.223*l,-.199*l,.061,.071,.149,.024,'Oak',n=5)
        f.box(-.476*l,.0,.121*l,.076*l,.079*l,.086*l,'Tar')


def cutter(f,l):
    hull(f,l,.281*l,'White paint','Nordic blue',.717,True)
    f.box(-.034*l,.0,.094*l,.413*l,.194*l,.074*l,'White paint')
    f.box(-.047*l,.0,.143*l,.266*l,.16*l,.044*l,'Smoke glass')
    f.box(-.059*l,.0,.173*l,.282*l,.179*l,.024*l,'White paint')
    f.tube((.086*l,.0,.089*l),(.086*l,.0,1.217*l),.016,'Tin',.011,n=6)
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
    f.lump(.086*l,.0,1.217*l,.017,.017,.021,'Signal red',n=6)


def yachts(f,l,accent,rng):
    hull(f,l,.316*l,'White paint',accent,.857,True)
    f.box(.03*l,.0,.116*l,.579*l,.226*l,.077*l,'White paint')
    f.box(.071*l,.0,.17*l,.291*l,.184*l,.054*l,'Command deck')
    f.box(.069*l,.0,.211*l,.324*l,.204*l,.029*l,'White paint')
    f.tube((.121*l,.0,.176*l),(.123*l,.0,1.273*l),.013,'Aluminium',.008,n=5)
    f.tube((.123*l,.0,.326*l),(-.326*l,.0,.339*l),.027,accent,.014,n=6)
    f.line([(-.434*l,.0,.131*l),(.123*l,.0,1.211*l),(.499*l,.0,.166*l)],
           .004,'Cord',n=4)
    for s in (-1,1):
        f.tube((.123*l,.0,1.017*l),(.046*l,s*.137*l,.093*l),.004,'Cord',n=4)
        for k in range(4):
            a = (k-1.5)*.099*l
            f.tube((a,.079*l*s,.129*l),(a,.133*l*s,.129*l),.014,'Glazed blue',n=6)
        f.tube((.137*l,.0,.826*l),(.137*l,s*.139*l,.819*l),.009,'Tin',n=5)
    f.box(-.301*l,.0,.146*l,.213*l,.221*l,.034*l,accent)
    if rng.random()<.41:
        visitor(f.child(-.274*l,.0,.166*l,71.),rng,.177,True)
    f.lump(.123*l,.0,1.271*l,.016,.016,.023,'Lamp glass',n=5,bands=2)


def steamer(f):
    """A small steam excursion boat alongside the opera-house quay."""
    rng = Random(1915)
    hull(f,3.137,.767,'White paint','Black paint',.771,True)
    f.box(-.064,.0,.397,1.891,.549,.316,'White lime')
    for s in (-1,1):
        p = f.child(-.064,.279*s,.0,90.*(1+s))
        p.box(.0,.0,.461,1.807,.036,.166,'Varnish')
        for j in range(11):
            panel(p,(j-5)*.164,-.029,.461,.126,.137,pane(rng,True))
        p.box(.0,-.017,.543,1.843,.049,.031,'Tin')
        p.tube((-.929,-.041,.581),(.939,-.041,.581),.019,'Varnish',n=5)
        rail(p.child(d=-.056,z=.631),1.994,.107,12,wood=True)
        lifering(p.child(.471,-.063,.639),.061)
        for j in range(3):
            visitor(p.child(-.83+.269*j,.056,.617),rng)
    f.box(-.064,.0,.589,2.131,.687,.069,'Deck')
    f.box(.61,.0,.782,.484,.483,.356,'Varnish')
    for k in range(3):
        for s in (-1,1):
            panel(f.child(.61,s*.243,.0,90.*(1+s)),(k-1)*.147,-.011,.847,.113,.154,
                  'Boat windows')
    f.box(.617,.0,.967,.537,.557,.057,'Snow paint')
    for j in range(2):
        p = f.child(-.437+j*.447,.0,.621)
        profile(p,((.0,.109),(.273,.131),(.419,.136)),'Canary',12)
        profile(p,((.374,.142),(.401,.139),(.49,.149)),'Tar',12,closed=True)
        profile(p,((.311,.141),(.354,.141)),'White paint',12)
    f.tube((1.137,.0,.334),(1.087,.0,1.476),.029,'Mast',.013,n=7)
    f.tube((-1.187,.0,.371),(-1.211,.0,1.261),.019,'Topmast',.011,n=6)
    bunting(f,((-1.211,1.261),(1.087,1.476)),rng)
    ensign(f.child(-1.127,.0,.679,163.),.393,.274)


def marina():
    p = city.child(name='Gästhamnen • båtar')
    rng = Random(1805)
    # Floating guest piers run out from the east side of the basin.
    for x,top,bottom,count in ((9.484,.237,-8.746,9),(15.811,-5.071,-11.849,7)):
        f = p.child(x)
        b = top-bottom
        middle = .5*(top+bottom)
        f.box(.0,middle,.009,.337,b,.226,'Tar')
        f.box(.0,middle,.149,.411,b,.071,'Pier planks')
        for j in range(round(b/.147)):
            f.box(.0,top-.073-j*.147,.193,.399,.131,.021,'Deck')
        for s in (-1,1):
            for j in range(count):
                d = top-.964-.853*j
                f.tube((.143*s,d+.343,-.111),(.143*s,d+.343,.356),
                       .039,'Walnut',n=6)
                f.tube((.143*s,d+.343,.317),(.143*s,d+.343,.377),.043,'White paint',n=6)
                if j%4==2:
                    lamp(f.child(.143*s,d+.343,.357),.413,False,False)
                if s<0 and x<12 and j in (2,3,4,5):
                    continue
                if s>0 and x>12 and j<4:
                    continue
                if rng.random()<.117:
                    continue
                l = rng.uniform(.949,1.643)
                a = (.371+l*.5)*s
                boat = f.child(a,d,.0,(0. if s>0 else 180.)+rng.uniform(-7.,7.))
                tone = rng.choice(('Teal','Nordic blue','Scarlet','Seafoam','Golden ochre'))
                if j%3:
                    yachts(boat,l,tone,rng)
                else:
                    skiff(boat,l*.896,tone,rng,j%2==1)
                f.line([(.137*s,d+.343,.271),(.263*s,d+.19,.127),
                        ((.457 if s>0 else -.457),d,.111)],.009,'Stays',n=4)
        for k in range(3):
            visitor(f.child(.0,middle-.747*k,.197,191.),rng)
        for j in range(4):
            f.box(.0,top-.096+j*.071,.184+.041*j,.431,.103,.059,'Pier planks')
    cutter(p.child(-9.674,3.417,.0,14.731),1.553)
    cutter(p.child(-16.471,11.614,.0,123.417),.966)
    steamer(p.child(-9.984,-5.734,.0,-72.617))
    skiff(p.child(-11.297,-1.376,.0,-81.),1.181,'Teal',rng,True)
    for j,x in enumerate((6.141,7.847,11.171,13.443,18.717,20.741)):
        f = p.child(x,coast(south,x)+.819,.0,-7.+j*2.2 if j<5 else 52.)
        tone = rng.choice(('White paint','Scarlet','Nordic blue','Orange'))
        if j%3:
            yachts(f,1.247,tone,rng)
        else:
            skiff(f,1.021,tone,rng,j==3)
    # A pair of timber jetty fingers and a short run of lights by the ticket booth.
    for j,x in enumerate((-5.493,-2.579)):
        d = coast(south,x)+.863
        q = p.child(x,d,.0,26.)
        q.box(.0,-.071,.041,.361,2.171,.177,'Tar')
        q.box(.0,-.071,.166,.413,2.177,.083,'Deck')
        for k in (-1,1):
            for u in (-.844,.0,.811):
                q.box(k*.149,u,.154,.074,.071,.416,'Oak')
                q.box(k*.149,u,.351,.081,.079,.053,'Canary')
        visitor(q.child(.0,.617,.199),rng)
        skiff(q.child(-.659,.707,.0,90.),1.203,'Sail' if j else 'Nordic blue',rng,j==0)


def tramcar(p,leader,rng):
    """Cream clerestory and cobalt skirts on a pair of Gothenburg tramcars."""
    p.box(.0,.0,.116,1.483,.246,.103,'Cast iron')
    p.box(.0,.0,.176,1.449,.317,.147,'Tram blue')
    p.box(.0,.0,.316,1.451,.316,.156,'Cream paint')
    p.box(.0,.0,.234,1.471,.337,.031,'White paint')
    p.box(.0,.0,.399,1.471,.343,.051,'White paint')
    p.box(.0,.0,.434,1.319,.331,.033,'Nordic blue')
    p.box(.0,.0,.461,.976,.259,.037,'Tin sheet')
    for s in (-1,1):
        wall = p.child(turn=90.*(s+1))
        for k in range(9):
            x = (k-4)*.159
            if k in (1,7):
                panel(wall,x,-.177,.243,.141,.271,'Cast iron')
                panel(wall,x,-.186,.243,.121,.269,'Tram blue')
                panel(wall,x,-.193,.313,.093,.106,'Boat windows')
            else:
                panel(wall,x,-.164,.317,.141,.117,'Varnish')
                panel(wall,x,-.169,.313,.109,.101,pane(rng,True))
        for x in (-.511,-.359,.359,.511):
            wall.tube((x,-.093,.064),(x,-.137,.064),.053,'Tar',n=8)
            wall.tube((x,-.137,.064),(x,-.146,.064),.031,'Tin',n=7)
        end = p.child(.729*s,.0,.0,90.*s)
        for j in (-1,0,1):
            panel(end,.101*j,-.004,.307,.091,.107,'Command deck')
        end.box(.0,-.011,.091,.253,.076,.047,'Cast iron')
        end.box(.0,-.011,.387,.129,.041,.051,'Lapis')
        panel(end,.0,-.039,.386,.077,.023,'Boat windows')
        if (leader and s<0) or (not leader and s>0):
            for k in (-1,1):
                tone = 'Lamp glass' if leader else 'Signal red'
                end.tube((.084*k,-.017,.171),(.084*k,-.033,.171),.024,'Tin',n=8)
                end.tube((.084*k,-.037,.171),(.084*k,-.041,.171),.019,tone,n=8)
            if leader:
                end.light('Vagn',(.0,-.187,.221),.94,.116,'ffcc81')
    for s in (-1,1):
        p.line([(.141,.0,.473),(.141+.171*s,.0,.579),
                (.141,.0,.691)],.009,'Cast iron',n=5)
    p.box(.141,.0,.694,.029,.227,.023,'Tar')


def trolley():
    """Two tracks follow the inner quay and bend past the stage door at the opera."""
    path = [(-45.33,-4.416),(-31.131,-9.217),(-26.643,-10.147),(-21.633,-10.811),
            (-16.126,-11.247),(-14.121,-11.574),(-12.177,-12.456),(-9.398,-14.036),
            (2.317,-19.30),(6.617,-20.849),(10.141,-21.387),(14.237,-21.839),
            (19.149,-22.717),(23.473,-22.714),(30.913,-23.311),(42.813,-28.437)]
    street = city.child(z=quay+.017,name='Marble tiles • spårvägen')
    wire = city.child(z=quay,name='Spårvägen • trådar')
    # Ease the alignment into each curve, retaining the straight platform.
    route = [path[0]]
    for (u,v),(x,d),(a,b) in zip(path,path[1:],path[2:]):
        r = min(1.47,.36*hypot(u-x,v-d),.36*hypot(a-x,b-d))
        start = r/hypot(u-x,v-d)
        end = r/hypot(a-x,b-d)
        for j in range(5):
            s,t = start*(1-j/4.)**2,end*(j/4.)**2
            route.append((x+(u-x)*s+(a-x)*t,d+(v-d)*s+(b-d)*t))
    route.append(path[-1])
    bands = [(.0,.0,1.511,'Cobble II')]
    for s in (-1,1):
        bands.append((.769*s,.003,.073,'Pale courses'))
        for k in (-1,1):
            y = .291*s+k*.097
            bands.extend(((y,.009,.041,'Basalt'),(y,.014,.026,'Tin')))
    tramway(street,wire,route,bands,(-.291,.291),.727)
    rng = Random(1943)
    for i,((x,d),(a,b)) in enumerate(zip(path,path[1:])):
        heading = atan2(b-d,a-x)*180./pi
        w = hypot(a-x,b-d)
        p = street.child(.5*(x+a),.5*(d+b),.0,heading)
        q = wire.child(.5*(x+a),.5*(d+b),.0,heading)
        count = max(1,round(w/3.931))
        for j in range(count):
            pole = q.child(((j+.513)/count-.5)*w,.861)
            pole.tube((.0,.0,.0),(.0,.0,.954),.023,'Glazed steel',.013,n=5)
            pole.tube((.0,.0,.917),(.0,-1.361,.759),.009,'Cast iron',n=4)
            pole.tube((.0,.0,.756),(.0,-1.369,.756),.019,'Glazed steel',n=4)
            for t in (-.571,-1.153):
                pole.box(.0,t,.746,.026,.041,.041,'Enamel')
            pole.lump(.0,.0,.973,.019,.019,.031,'Gilt',n=5)
        if 3<=i<=11:
            for j in range(round(w*1.29)):
                u = rng.uniform(-.427,.419)*w
                v = rng.choice((-1.,1.))*rng.uniform(.936,1.493)
                visitor(q.child(u,v,.0,rng.uniform(-171.,171.)),rng)
        if i==7:
            car = q.child(-1.881,-.291,.020,name='Spårvägen • Göteborgsblå')
            tramcar(car.child(-.781),True,rng)
            tramcar(car.child(.781),False,rng)
            car.box(.0,.0,.077,.133,.069,.033,'Tar')
            for u in (-4.062,2.418):
                for k in range(7):
                    paver(p,u,k*.187-.57,.003,.743,.079,'Pale courses')
            seat = q.child(.97,-1.414)
            seat.box(.0,.0,.21,1.913,.029,.431,'Glazed steel')
            for j in range(5):
                panel(seat,(j-2)*.377,-.019,.221,.353,.357,pane(rng))
            seat.box(.0,.111,.443,1.957,.43,.039,'Tram blue')
            seat.box(-.993,.114,.239,.026,.286,.399,'Aluminium')
            seat.box(.993,.114,.239,.026,.286,.399,'Aluminium')


def quayside():
    """A line of small booths, bike stands and outdoor tables on the promenade."""
    rng = Random(1955)
    f = city.child(z=quay,name='Lilla Bommen • hamnkaféer')
    for j,x in enumerate((-9.017,-7.834,-6.017,-2.731,-1.371,1.171,3.631,6.713,7.717)):
        d = coast(south,x)-2.741
        a = -27. if x<-.993 else -17.
        p = f.child(x,d,.0,a)
        if j%3:
            parasol(p,rng,.301,'Canary' if j%2 else 'Teal')
            continue
        p.box(.0,.0,.224,.911,.576,.479,'White lime')
        p.box(.0,.0,.297,.941,.587,.204,'Varnish')
        for k in (-1,1):
            q = p.child(d=k*.296,turn=90.*(1+k))
            for i in (-1,0,1):
                panel(q,i*.28,-.017,.297,.237,.159,pane(rng,True))
            q.box(.0,-.071,.181,.987,.209,.027,'Varnish')
            q.box(.0,-.097,.409,.996,.229,.033,'Sail')
        p.box(.0,.0,.493,1.134,.741,.057,'Tram blue')
        hip(p.child(z=.517),1.139,.766,.164,'Tin sheet')
        p.light('Kiosk',(.0,-.379,.361),.443,.131,'ffcf81')
    for x in (-23.971,-21.661,-20.173,-18.367,-16.547,-14.367,-12.241):
        d = -9.397-.361*cos(.73*x)
        parasol(f.child(x,d),rng,.311,'Canvas' if x<-19 else 'Sail')
    for x in (-22.616,-18.916,-15.816,-11.216,-8.336,-5.661,-2.417,1.749,4.611,7.711,
              11.641,14.117,17.728,20.776):
        d = min(-10.,coast(south,x)-2.561)
        if x<-12.:
            d = -8.761
        for k in range(4):
            visitor(f.child(x+.193*k,d+rng.uniform(-.211,.261),.0,rng.uniform(-171.,171.)),rng)


def block(f,w,b,h,wall,roof,rng,corner=False):
    """A raised brick ground storey, painted upper floors and saw-cut timber trim."""
    floors = 4 if h>1.701 else 3
    step = h/floors
    f.box(.0,.0,step*.5,w,b,step,'Market brick')
    f.box(.0,.0,step+.5*(h-step),w,b,h-step,wall)
    f.box(.0,.0,step-.011,w+.089,b+.091,.053,'Pale courses')
    f.box(.0,.0,h-.047,w+.046,b+.047,.026,'White lime')
    f.box(.0,.0,h+.006,w+.137,b+.139,.064,'Pale courses')
    for angle,span in ((.0,w),(90.,b),(180.,w),(-90.,b)):
        u = radians(angle)
        r = .5*(b if angle in (.0,180.) else w)
        p = f.child(sin(u)*r,-cos(u)*r,.0,angle)
        count = round(span/.459)
        gap = span/count
        for j in range(count):
            x = (j+.5)*gap-.5*span
            for k in range(floors):
                t = p.child(x,.0,(k+.243)*step)
                width = .554*gap
                if not k:
                    arch(t,width,.399*step,.189*step,.019,'Cream paint',
                         pane(rng,True) if j!=count//2 else 'Varnish',n=5)
                else:
                    panel(t,.0,-.009,.273*step,width+.041,.557*step+.039,'White lime')
                    panel(t,.0,-.017,.271*step,width,.557*step,pane(rng))
                    panel(t,.0,-.024,.271*step,.016,.557*step,'Cream paint')
                    panel(t,.0,-.026,.337*step,width,.019,'White lime')
                if angle in (.0,-90.) and k:
                    t.box(.0,-.017,-.011,width+.089,.054,.031,'Cream paint')
                if k<1 and j%3 in (0,1) and angle!=180.:
                    cloth = ('Teal','Canary','Scarlet')[j//2%3]
                    for i in range(6):
                        x0,x1 = ((i/6.-.5)*gap,((i+1)/6.-.5)*gap)
                        t.face([(x0,.0,.661*step),(x0,-.177,.519*step),
                                (x1,-.177,.519*step),(x1,.0,.661*step)],
                               'Sail' if i%2 else cloth)
        for s in (-1,1):
            p.box(s*(span*.5-.047),-.019,.5*(step+h),.074,.046,h-step,'White lime')
    rise = rng.uniform(.417,.656)
    g = f.child(z=h+.029)
    a,t = .5*(w+.167),.5*(b+.173)
    end = hip(g,2*a,2*t,rise,roof)
    # On a short ridge, the outside seams stop at the diagonal hip.
    metal = 'Roof ribs' if roof=='Copper roof' else 'Zinc'
    g.tube((-end,.0,rise),(end,.0,rise),.026,metal,n=6)
    for s in (-1,1):
        for side in (-1,1):
            g.tube((side*a,s*t,.0),(side*end,.0,rise),.019,metal,n=5)
        if roof!='Clay':
            n = round(a/.217)
            for k in range(1-n,n):
                x = a*k/n
                u = min(1.,(a-abs(x))/(a-end))
                g.tube((x,s*t,.003),(x,s*t*(1.-u),u*rise+.003),.011,metal,n=4)
    for s in (-1,1):
        x = s*w*.289
        q = f.child(x,.131,h)
        q.box(.0,.0,.387,.159,.159,.821,'Foundry brick')
        q.box(.0,.0,.79,.19,.196,.054,'Pale courses')
        q.box(.0,.0,.867,.157,.173,.096,'Market brick')
        q.box(.0,.0,.926,.203,.207,.041,'Lead')
        p = f.child(.163*s*w,-.369*b,h)
        p.box(.0,.0,.174,.339,.361,.349,'White lime')
        arch(p.child(d=-.193,z=.057),.227,.149,.089,.021,'Cream paint',pane(rng),n=6)
        hip(p.child(z=.347),.376,.417,.117,roof,.183)
    if corner:
        p = f.child(-w*.5+.177,-b*.5+.189)
        profile(p,((.0,.294),(step,.293),(step+.041,.329),(h+.397,.331)),
                wall,8,phase=pi/8.,closed=True)
        for i in range(8):
            q = spoke(p,.309,i*pi/4.)
            for j in range(floors+1):
                arch(q.child(z=.101+step*j),.151,.137,.081,.019,
                     'White lime',pane(rng),n=5)
        profile(p,((h+.397,.397),(h+.576,.327),(h+.746,.213),(h+.984,.031)),
                'Green copper',8,phase=pi/8.)
        p.tube((.0,.0,h+.859),(.0,.0,h+1.186),.027,'Gilt',.009,n=6)
        p.lump(.0,.0,h+1.139,.041,.041,.049,'Gilt',n=6)


def city_front():
    p = city.child(z=quay,name='Hamnkvarteren • gårdshus')
    rng = Random(1880)
    plots = ((-21.631,-14.327,3.653,2.281,1.616,'Rose','Grey seams',-3.,False),
             (-17.367,-14.721,4.211,2.341,1.873,'Ochre wash','Copper roof',-6.,True),
             (-13.567,-15.861,2.776,2.261,1.511,'Cold lime','Grey seams',-23.,False),
             (-10.417,-17.649,3.153,2.213,1.473,'Cream paint','Clay',-24.,False),
             (1.676,-22.891,4.216,2.041,1.713,'Rose','Grey seams',-23.,False),
             (5.443,-24.173,3.381,2.307,1.747,'Cream paint','Clay',-14.,False),
             (9.461,-24.747,4.374,2.393,1.881,'Seafoam','Grey seams',-8.,True),
             (13.473,-25.176,3.181,2.247,1.634,'Sandstone','Copper roof',-7.,False))
    for x,d,w,b,h,face,roof,a,corner in plots:
        block(p.child(x,d,.0,a),w,b,h,face,roof,rng,corner)
    for x,d in ((-23.377,-12.494),(-18.614,-12.527),(-15.717,-13.141),
                (-11.64,-14.563),(-9.073,-16.323),(-2.183,-19.341),
                (-.441,-20.176),(2.181,-21.433),(7.364,-22.674),(12.217,-23.373)):
        linden(p.child(x,d),rng.uniform(1.196,1.671),.493,rng)
    for i in range(45):
        x = rng.uniform(-11.631,2.864)
        d = -20.341-.451*x
        visitor(p.child(x,d+rng.uniform(-.36,.271),.0,rng.uniform(-174.,171.)),rng)
    for x in (-12.179,-9.213,-6.461,-2.614,.541,3.631):
        d = -20.223-.447*x
        lamp(p.child(x,d),.864,False,True)


def streets():
    """Workshops past the theatre and increasingly fine-grained blocks inland."""
    rng = Random(1898)
    area = District('Stadskärnan',1878,.033,spaced_dormers=True,roof_course=.109)
    walls = ('sandstone','cream','ochre','stone','white','rose','redbrick','sage','cream')
    roofs = ('redtile','slate','zinc','tile','copper','slate','tile')
    def row(left,right,d):
        x = left
        while x+2.196<right:
            w = min(rng.uniform(2.464,4.037),right-x)
            b = rng.uniform(1.847,2.171)
            u,v = world(x+w*.5,d+rng.uniform(-.186,.216))
            h = rng.uniform(1.313,2.419)
            tall = h>1.813
            area.house(u,v,quay-.017,w,b,h,5 if tall else 4,rng.choice(walls),
                       rng.choice(roofs),radians(turn),style=rng.choice(('hip','hip','gable','terrace')),
                       rise=rng.uniform(.346,.616),bays=round(w/.461),
                       dormers=rng.random()<.641,chimneys=rng.randint(1,3),
                       roof_detail=d>-45. and abs(u)<27.)
            x += w+rng.uniform(.174,.374)
    row(-41.87,-27.36,2.316)
    row(-41.87,-25.319,-1.213)
    row(-41.87,-25.391,-4.467)
    row(-31.77,-25.761,-7.119)
    row(-43.941,-24.186,-13.474)
    row(-43.941,-16.417,-17.977)
    row(-43.941,-11.134,-21.313)
    row(-42.741,-10.991,-24.646)
    row(-3.431,.0,-25.547)
    row(16.143,32.447,-26.291)
    f = city.child(z=quay,name='Stadskärnan • esplanad')
    grass = city.child(z=quay+.011,name='Marble tiles • esplanad')
    for k in range(12):
        d = -29.687-3.631*k
        avenue = -6.347-.271*k
        row(-44.131,avenue-2.334,d)
        row(avenue+2.414,25.691,d)
        if k%3!=2:
            paver(grass,avenue,d,.0,2.617,3.473,'May grass')
        for side in (-1,1):
            for j in range(2):
                q = f.child(avenue+1.059*side,d-.837+1.671*j)
                linden(q,rng.uniform(1.167,1.746),rng.uniform(.469,.789),rng)
                if j==1:
                    lamp(q.child(x=-.496*side),.747,False,False)
    for x,d in ((-26.719,-2.981),(-23.811,-.873),(-22.153,-.947),
                (-20.911,-1.373),(-18.317,-1.319),(-16.617,-1.377)):
        linden(f.child(x,d),1.413,.57,rng)


def square():
    """Keep an open garden in front of the tram stop between the shops."""
    rng = Random(1974)
    p = city.child(z=quay,name='Hamnkvarteren • parken')
    f = city.child(z=quay+.011,name='Marble tiles • parken')
    for x,d,w,b,a in ((-5.411,-21.314,5.97,1.603,-24.),(-7.176,-23.547,6.291,1.481,-24.),
                      (-7.623,-26.979,5.769,2.017,.0)):
        q = f.child(x,d,.0,a)
        paver(q,.0,.0,.0,w,b,'May grass')
        for s in (-1,1):
            paver(q,.0,s*b*.5,.004,w,.071,'Pale courses')
    for j,(x,d) in enumerate(((-8.916,-20.471),(-9.731,-21.719),(-10.111,-23.411),
                             (-3.419,-22.634),(-2.111,-22.116),(-1.641,-23.079),
                             (-9.777,-26.934),(-7.377,-27.047),(-5.717,-26.917))):
        linden(p.child(x,d),rng.uniform(.733,1.263),.469,rng)
        if j%3==0:
            lamp(p.child(x+.693,d+.143),.731,False,False)
    for j in range(4):
        x,d = -6.669+1.14*j,-19.693-.517*j
        seat = p.child(x,d,.0,157.)
        bench(seat)
        visitor(seat.child(z=.077),rng,.183,True)
    for j in range(28):
        x = rng.uniform(-8.441,-3.367)
        d = -25.029-.449*x+rng.uniform(-.156,.156)
        visitor(p.child(x,d,.0,rng.uniform(-171.,171.)),rng)
    for k in range(2):
        for j in range(19):
            x = -9.066+.254*j
            d = -26.707+.37*sin(.967*j)+.63*k
            p.lump(x,d,.079,.216,.18,.137,'Moss',n=6,bands=2)
            for i in range(6):
                p.lump(x+rng.uniform(-.137,.156),d+rng.uniform(-.116,.147),.173,
                       .067,.071,.076,('Carnation','Berries','Sail','Lilac')[(j//4+2*k)%4],
                       rng,n=5,bands=2)


group('10  •  Göta älv')
harbour()
shores()
group('11  •  Läppstiftet')
lappstiftet()
group('12  •  Barken Viking')
viking()
group('13  •  Hamnfärjan')
alvsnabben()
canal_launch()
group('14  •  Hisingen')
north_shore()
south_shore()
outer_reach()
group('15  •  Bommens kaj')
harbour_houses()
offices()
group('16  •  Hisingsbron & GöteborgsOperan')
lift_bridge()
opera()
group('17  •  Gästhamnen')
marina()
group('18  •  Hamnpromenaden')
trolley()
quayside()
group('19  •  Hamnkvarteren')
city_front()
streets()
square()
finish()

# Houses of the old town that stand more than a block outside the picture.
for ob in [ob for ob in sc.objects if ob.name.startswith('Stadskärnan') and ob.type=='MESH']:
    side = []
    for corner in ob.bound_box:
        x,y,z = ob.matrix_basis@Vector(corner)
        x,d = bd.C*x-bd.S*y,bd.S*x+bd.C*y
        u,top = lens.see(x,d,z)
        k = lens.scale(d,z)
        side.append((u/k,24.6/k,(top-1.03)*lens.rise/k))
    if min(x-w for x,w,_ in side)>6. or min(-x-w for x,w,_ in side)>6. or min(v for *_,v in side)>6.:
        bpy.data.objects.remove(ob)
