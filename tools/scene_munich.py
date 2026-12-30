"""Marienplatz at the hour of the carillon, from its south side.

The front of the Neues Rathaus faces south, so the view goes due north, bearing 357 degrees:
the cathedral stands to the left, the Altes Rathaus to the right, and the Alps lie behind the
viewer. Beyond the old town come the Theatine Church and Ludwigstraße, the Olympic park at 338
degrees, the arena at 21, the English Garden with the Isar from 25 on, and the low hills of
Dachau and Freising. The evening sun stands on the left.
"""
from math import cos, pi, radians, sin, sqrt
from random import Random

from city_kit import city_parts
from civic import frieze, lathe, polygon, rings
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 16.81, 203., 4.157
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 432.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd  # reads the camera
bd.air(evening='bcaecb')

# The clock tower projects forward from the wings, facing the column in the square.
origin, turn = (2.824, -.167), -15.74
ground = Frame('Hand-laid limestone paving', *origin, .061, turn)
hall = ground.child(name='Neues Rathaus • Marienplatz')
column = ground.child(-4.161, -6.157, name='Mariensäule')
cs, sn = cos(radians(turn)), sin(radians(turn))

for name, tone, shade in (
        ('Kelheim', 'eadbc7', 'a98d77'), ('Carved limestone', 'f7e9d8', 'c7ad92'),
        ('Bavarian ashlar', 'd8c0a3', '997964'), ('Yellow stone', 'eac48a', 'a37854'),
        ('Cavetto', 'aa8a72', '665448'), ('Gateway', '72544a', '3e2b2a'),
        ('Shadow', '342e32', '130e12'), ('Rose marble', 'efc2ab', 'aa7368'),
        ('Granite', 'af9f96', '705b55'), ('Dark slate', '585462', '292a38'),
        ('Tiles', 'bd5634', '743522'), ('Fired clay', 'db7848', '983525'),
        ('Red brick', 'de8a5f', '923f30'), ('Band course', 'f8d6aa', 'daae8d'),
        ('Oyster plaster', 'fff7e5', 'ded1c3'), ('Clove plaster', 'ecae7f', 'bc7552'),
        ('Blush plaster', 'f4c0af', 'cd8171'), ('Sage plaster', 'aeccb0', '73927a'),
        ('Saffron plaster', 'f3ca76', 'ce8743'), ('Painted lime', 'f8e4ad', 'cd9d6e'),
        ('Shutters', '536358', '334339'), ('Chestnut wood', '9b633b', '5d2a16'),
        ('Cobbles', 'aea5aa', '736868'), ('Quarried stone', 'cdc0b7', '988582'),
        ('Stone sett', 'e4d9cb', 'b09d8f'), ('Cross band', 'aa9791', '7b6968')):
    surface(name, tone, .692, texture=(shade, (13., 12., 19.), .013))

surface('Coppersmith', '61a38e', .458, .367, ('335f56', (7., 7., 14.), .011))
surface('Patina', '367e6d', .473, .416, ('124541', (11., 12., 16.), .015))
surface('Copper rib', '81b4a1', .374, .416)
surface('Bronze work', '423d31', .417, .513, ('272b27', (13., 12., 13.), .009))
surface('Gilt', 'ffc847', .288, .502, glow=.428)
surface('Gold leaf', 'ffb916', .328, .379, glow=.567)
surface('Clock dial', 'fff0ba', .343, .14, glow=.739)
surface('Lapis', '1e3967', .274, .27)
surface('Enamel', '292335', .313, .236)
surface('Lamp glass', 'ffdc8c', .37, glow=6.46)
surface('Oak', '54341f', texture=('211d18', (11., 11., 3.), .023))
surface('Geranium', 'dd214b', .603, glow=.122)
surface('Rose pink', 'f56d9b', .672)
surface('Leaves', '516823', .693, texture=('1c3916', (15., 16., 13.), .013))
surface('Velvet', 'c71e23', .462, glow=.162)
surface('Sky blue', '1f93df', .367, glow=.14)
surface('Ivory', 'fff2d2', .467)
surface('Navy', '22324e', .542)
surface('Wool', '984a31', .534)
surface('Ochre', 'f59820', .526)
surface('Tin', 'a3b6ba', .307, .543)
surface('Carnation', 'f5ad7c', .513)
surface('Chequer', '608d52', .663)
surface('Setts I', 'cbbdb2', texture=('948583',(12.,12.,7.),.008))
surface('Setts II', 'c8bdbb', texture=('a1948f',(12.,12.,7.),.008))
surface('Setts III', 'c3b7b6', texture=('998b88',(12.,12.,7.),.008))
surface('Fountain enamel','4b9b96',.166,.341,('1f4359',(16.,13.,5.),.062))
surface('Fountain spray','b7dfde',.284,.334,glow=.173)
for i,tone in enumerate(('233e21','38581e','456a20','65842b','86a134','a9bf3f','cecf47')):
    foliage('Chestnut leaf %d'%i,tone,('2f4d23',(9.,11.,8.),.047))
haze(['Chestnut leaf %d'%i for i in range(7)],8.,64.,.326)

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


def in_view(f):
    """True where the frame shows the street. Real lamps are few, none is spent beside the picture."""
    x, d = bd.C*f.origin.x-bd.S*f.origin.y, bd.S*f.origin.x+bd.C*f.origin.y
    return d<4. and abs(x)*bd.Lens().scale(d)<20.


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


def crocket(f, h, r, fine=False, metal=False):
    limestone, tip = ('Patina', 'Copper rib') if metal else ('Kelheim', 'Carved limestone')
    profile(f, [(0.,r), (.095*h,r), (.127*h,.77*r), (.39*h,.77*r), (.448*h,r),
                (.513*h,.806*r), (.901*h,.149*r), (.93*h,.327*r), (h,.031*r)], limestone, 5)
    if fine:
        for z,k in ((.553,.842), (.691,.619), (.811,.392)):
            profile(f, [(z*h,k*r), ((z+.032)*h,k*r*1.117), ((z+.05)*h,k*r*.709)], tip, 5)
        f.lump(0.,0.,h,.316*r,.316*r,.319*r,'Gilt', n=6, bands=2)


def tracery(f, width, height, bays, mat='Carved limestone', dark=False):
    for z in (.083,.91):
        f.box(0.,0.,z*height,width+.048,.108,height*.172,mat)
    for i in range(bays+1):
        x = (i/bays-.5)*width
        f.box(x,0.,height*.5,.036,.067,height*.856,mat)
        if i==bays:
            continue
        cell = f.child(x+width*.5/bays,0.,.128*height)
        arch(cell, .74*width/bays, .374*height, .289*height, .026, mat,
             'Shadow' if dark else None, n=4)
        cell.tube((0.,-.044,.671*height), (0.,-.072,.671*height), .039, mat, n=6)


def flowerbox(f, width, rng):
    f.box(0.,-.043,.0,width,.124,.089,'Chestnut wood')
    f.box(0.,-.064,.074,width*.971,.138,.091,'Leaves')
    for j in range(round(width*16.9)):
        x = rng.uniform(-.458,.458)*width
        f.lump(x,-rng.uniform(.064,.156),rng.uniform(.012,.16),.044,.042,.046,
               rng.choice(('Geranium','Geranium','Rose pink','Leaves')),rng,n=5,bands=2)


def courtier(f, h, cloth, role):
    """Painted wooden figures of the court, musicians and barrel makers."""
    hat = 'Velvet' if role=='cooper' else 'Navy'
    for s in (-1,1):
        f.tube((s*.129*h,0.,.059*h),(s*.069*h,0.,.436*h),.047*h,'Ivory',.073*h,n=5)
        f.box(s*.129*h,-.02*h,.037*h,.117*h,.195*h,.087*h,'Enamel')
    f.tube((0.,0.,.374*h),(0.,0.,.741*h),.172*h,cloth,.124*h,n=8)
    f.tube((0.,0.,.539*h),(0.,0.,.578*h),.154*h,'Gilt',n=7)
    f.lump(0.,-.02*h,.819*h,.104*h,.109*h,.131*h,'Carnation')
    f.tube((0.,0.,.884*h),(0.,0.,.987*h),.156*h,hat,.092*h,n=7)
    for s in (-1,1):
        raised = role in ('cooper','horn')
        hand = (s*.242*h,-.153*h,(.941 if raised else .477)*h)
        f.tube((s*.098*h,0.,.719*h),hand,.054*h,cloth,.037*h,n=5)
    if role=='cooper':
        f.line([(.276*h*cos(i*pi/6),-.153*h,h*(.921+.243*sin(i*pi/6))) for i in range(7)],
               h*.042,'Chequer',n=4)
    if role=='horn':
        f.tube((0.,-.119*h,.813*h),(.119*h,-.46*h,.931*h),.027*h,'Gilt',.118*h,n=7)


def jouster(f, cloth, horse):
    f.lump(0.,0.,.148,.154,.057,.079,horse,n=8)
    for s in (-1,1):
        for end in (-1,1):
            f.tube((s*.099,end*.022,.141),(s*.129,end*.037,.006),.022,horse,.011,n=5)
        f.tube((.017,s*.037,.212),(.064,s*.069,.091),.023,'Tin',n=5)
    f.tube((.104,0.,.169),(.149,0.,.277),.06,horse,.039,n=6)
    f.lump(.175,0.,.261,.07,.041,.035,horse)
    f.tube((.005,0.,.188),(-.02,0.,.303),.047,cloth,.059,n=6)
    f.lump(-.016,0.,.354,.046,.036,.064,'Tin')
    f.tube((-.017,0.,.386),(-.056,0.,.452),.033,cloth,.012,n=5)
    f.tube((-.149,-.071,.186),(.409,-.069,.333),.009,'Gilt',n=4)
    f.tube((0.,-.028,.281),(.086,-.069,.253),.025,'Tin',n=5)


def glockenspiel():
    gallery = hall.child(0.,-1.179,3.797,name='Glockenspiel • copper gallery')
    gallery.box(0.,.059,.743,1.369,.146,1.507,'Patina')
    for i in range(2):
        tier = gallery.child(z=.059+i*.693)
        tier.box(0.,-.073,.324,1.231,.149,.613,'Shadow')
        for y, w, d, h0, height, metal in (
                (-.291,1.484,.573,-.039,.109,'Patina'), (-.296,1.553,.614,.022,.046,'Copper rib'),
                (-.551,1.473,.061,.143,.038,'Gilt'), (-.552,1.498,.042,.097,.034,'Coppersmith')):
            tier.box(0.,y,h0,w,d,height,metal)
        for j in range(15):
            tier.box(.101*(j-7),-.551,.103,.018,.034,.117,'Patina')
        for s in (-1,1):
            for d in (-.124,-.523):
                tier.tube((s*.681,d,0.),(s*.681,d,.696),.047,'Coppersmith',n=8)
                for z in (.211,.619):
                    tier.box(s*.681,d,z,.113,.121,.039,'Gilt')
            tier.box(s*.683,-.318,.117,.044,.419,.061,'Copper rib')
        cast = tier.child(z=.053,name='Glockenspiel • players')
        if i:
            for j,(cloth,role) in enumerate((('Velvet','horn'), ('Ivory','guest'),
                                           ('Sky blue','guest'), ('Ochre','guest'),
                                           ('Ivory','guest'), ('Velvet','horn'))):
                courtier(cast.child(.192*(j-2.5),-.201,.114,turn=(j-2.5)*-13.),
                         .34,cloth,role)
            jouster(cast.child(-.309,-.418),'Sky blue','Ivory')
            jouster(cast.child(.321,-.432,turn=180),'Velvet','Wool')
        else:
            for j in range(5):
                courtier(cast.child(.246*(j-2),-.385+.037*(j-2)**2,turn=(j-2)*-14.),
                         .405,'Velvet','cooper')
        tier.light('Under the canopy', (0.,-.789,.478),1.317,.311,'ffbd69',(0.,-.198,.331))
    gallery.box(0.,-.291,1.477,1.576,.741,.153,'Copper rib')
    for k in (-1,0,1):
        bay = gallery.child(.471*k,-.661,1.318)
        arch(bay,.376,0.,.218,.055,'Patina',n=6)
        bay.prism([(-.249,.219),(.249,.219),(0.,.47 if k else .568)],-.023,.573,'Patina')
        for s in (-1,1):
            bay.beam((s*.247,-.054,.204),(0.,-.052,.481 if k else .583),.043,.044,'Copper rib')
        crocket(bay.child(z=.371 if k else .511),.282,.061,metal=True)
    for s in (-1,1):
        crocket(gallery.child(.701*s,-.49,1.398),.516,.076,True,True)
        gallery.tube((s*.534,-.518,-.054),(s*.534,-.013,-.513),.057,'Coppersmith',n=6)


def hood(f, width, h, mat='Carved limestone', drips=False):
    for s in (-1,1):
        f.beam((s*width*.5,-.02,0.),(0.,-.02,h),.056,.072,mat)
        if drips:
            for t in (.24,.57,.83):
                f.lump(s*(1.-t)*width*.5,-.02,t*h,.057,.051,.056,mat,n=5,bands=2)
    f.tube((0.,-.026,h-.102),(0.,-.026,h+.172),.046,mat,.004,n=5)
    f.box(0.,-.032,h+.078,.136,.084,.034,mat)


def mullions(bay, width, h, brass=False):
    trim = 'Gilt' if brass else 'Carved limestone'
    bay.box(0.,-.038,h*.481,.039,.047,h*.991,trim)
    bay.box(0.,-.041,h*.681,width,.059,.034,trim)
    bay.box(0.,-.052,.013,width+.098,.111,.057,'Carved limestone')


def arcade(bay, w, rng, tall=False):
    spring, rise = (.873,.613) if tall else (.721,.481)
    arch(bay,w,spring,rise,.131,'Carved limestone','Gateway',deep=True)
    shop = bay.child(0.,-.023)
    arch(shop,w*.87,spring,rise*.83,.036,'Bronze work',pane(rng,True),n=6)
    for s in (-1,1):
        shop.box(s*w*.361,-.039,spring*.5,.053,.067,spring,'Bronze work')
        shop.beam((s*w*.361,-.039,spring*.96),(0.,-.039,spring+rise*.703),.037,.051,'Bronze work')
    shop.box(0.,-.036,(spring+rise*.468)*.5,.059,.038,spring+rise*.468,'Bronze work')
    shop.box(0.,-.056,spring*.816,w*.821,.048,.058,'Bronze work')
    shop.lump(0.,-.122,spring+rise*.286,.052,.057,.078,'Lamp glass',n=6)
    if tall:
        for s in (-1,1):
            for i in range(2):
                p = bay.child(s*(w*.5+.034+i*.101),-.126)
                profile(p, [(0.,.123),(.154,.114),(.185,.074),(spring-.12,.068),
                            (spring-.025,.118),(spring,.104)], 'Kelheim',7)


def monument(f, h, mat, cloak=False, gold=False):
    """A standing figure on a plinth. The crest of the tower has outstretched arms."""
    f.tube((0.,0.,0.),(0.,0.,h*.68),.186*h,mat,.119*h,n=8)
    f.lump(0.,-.006,.824*h,.116*h,.12*h,.151*h,mat)
    for s in (-1,1):
        x = s*h*(.474 if cloak else .179)
        z = h*(.769 if cloak or s==1 else .349)
        f.tube((.079*h*s,0.,.648*h),(x,-.129*h,z),h*.093,mat,h*.049,n=6)
        if gold:
            f.tube((x,-.011*h,.853*h),(x,-.011*h,1.057*h),.017*h,mat,n=5)
    if gold:
        f.tube((0.,0.,h*.917),(0.,0.,h*1.013),.086*h,'Gilt',.16*h,n=8)


def lantern_stage(f, radius, height, top, side=8):
    # Octagonal belfry. The gaps between the ribs and louvres carry the light.
    trim = 'Carved limestone'
    r, h = radius, height
    profile(f, [(0.,r*.936),(.057,r*1.054),(.133,r*.918),(.197,r*.938)],
            trim,side,pi/side)
    profile(f, [(h-.159,r*.934),(h-.107,r*1.051),(h-.049,r*1.063),(h,r*.934)],
            'Kelheim',side,pi/side)
    profile(f, [(.046,r*.579),(h-.088,r*.552)],'Shadow',side,pi/side)
    for i in range(side):
        a = 2*pi*i/side
        face = spoke(f, r*cos(pi/side), a, .156)
        width = 1.411*r*sin(pi/side)
        arch(face,width,h*.513,h*.228,.057,trim,n=6,deep=not top)
        face.box(0.,-.008,h*.317,.042,.051,h*.663,trim)
        face.box(0.,.007,h*.458,width,.05,.039,trim)
        p = spoke(f,r,a+pi/side)
        p.tube((0.,0.,0.),(0.,0.,h),.083 if top else .097,'Kelheim',n=6)
        for z in (.237,h-.223):
            p.box(0.,0.,z,.204,.203,.068,trim)
        crocket(p.child(0.,-.073,h-.269),.764 if top else .596,.087,not top)
        if not top:
            hood(face.child(z=h*.518),width+.138,h*.318,drips=True)
        if abs(sin(a))<.94 and cos(a)>0.:
            for j in range(4):
                face.box(0.,r*.196,h*(.211+j*.097),width,.064,.038,'Bronze work')
    f.light('Bell chamber', (0.,-r*.736,h*.315),1.181,.177,'ffb35b')


def rathausturm():
    rng = Random(1908)
    f = hall.child(name='Rathausturm • clock')
    f.box(0.,0.,3.741,2.222,2.291,7.482,'Kelheim')
    for z,w,h,mat in ((.127,2.389,.238,'Granite'), (1.453,2.368,.104,'Carved limestone'),
                      (2.541,2.324,.061,'Cavetto'), (2.63,2.391,.087,'Carved limestone'),
                      (3.666,2.433,.124,'Carved limestone'), (5.388,2.327,.08,'Bavarian ashlar'),
                      (6.011,2.349,.093,'Carved limestone'), (7.351,2.394,.119,'Carved limestone'),
                      (7.443,2.472,.065,'Kelheim'), (7.511,2.486,.089,'Carved limestone')):
        f.box(0.,0.,z,w,w+.068,h,mat)
    gate = f.child(0.,-1.148)
    arcade(gate,1.127,rng,True)
    for level in range(2):
        f0 = gate.child(z=1.632+level*1.053)
        for s in (-1,1):
            bay = f0.child(s*.236)
            arch(bay,.374,.485,.268,.068,'Carved limestone',pane(rng),deep=True)
            mullions(bay,.331,.612)
        hood(f0.child(0.,-.083,.456),1.132,.615,drips=True)
        tracery(f0.child(0.,-.201,-.149),1.194,.314,5)
        flowerbox(f0.child(0.,-.262,.182),1.049,rng)
    for i in (0,1,2,3):
        a = i*pi/2
        face = spoke(f,1.148 if i%2==0 else 1.114,a)
        if i!=0:
            for z in (1.541,2.64,3.774,4.843):
                for j in (-1,0,1):
                    opening = face.child(j*.431,z=z)
                    arch(opening,.289,.531,.254,.06,'Carved limestone',pane(rng),n=6)
                    mullions(opening,.279,.604)
        for j in range(5):
            arch(face.child(.288*(j-2),z=5.526),.213,.198,.153,.037,
                 'Carved limestone','Gateway',n=4)
        clock(face.child(z=6.674),.523)
        for s in (-1,1):
            for height in (6.205,7.109):
                face.lump(s*.598,-.036,height,.098,.073,.115,'Yellow stone',n=6)
        tracery(face.child(0.,-.082,7.523),1.853,.357,7)
        if i in (0,1,3):
            face.light('Clock wash', (0.,-.662,5.932),4.811,.519,'ffd397',(0.,0.,6.893))
        for s in (-1,1):
            buttress = face.child(s*.813,-.052)
            buttress.box(0.,0.,3.82,.186,.202,7.43,'Carved limestone')
            for z in (1.437,2.587,3.681,5.435,6.012,7.323):
                buttress.box(0.,0.,z,.238,.249,.136,'Kelheim')
            if i==0:
                for z in (1.577,2.72,4.021,5.571):
                    p = buttress.child(0.,-.104,z)
                    p.box(0.,0.,0.,.247,.206,.074,'Bavarian ashlar')
                    monument(p.child(z=.035),.424,'Carved limestone')
                    crocket(p.child(z=.498),.46,.132)
    for x in (-1.,1.):
        for y in (-1.,1.):
            p = f.child(x*1.078,y*1.091)
            profile(p, [(0.,.213),(.218,.207),(.442,.146),(5.166,.136),
                        (5.294,.196),(5.417,.144),(7.313,.163),(7.628,.171)],'Kelheim',8)
            for z in (1.516,2.627,3.684,6.025,7.436):
                p.box(0.,0.,z,.398,.381,.133,'Carved limestone')
            crocket(p.child(z=7.482),1.801,.195,True)
            if y<0:
                p.light('Spire lamps', (-x*.247,-.497,8.329),8.873,.489,'ffc674',
                        (-x*.561,-y*.411,9.138))
    glockenspiel()
    stage = f.child(z=7.55,name='Rathausturm • open lantern')
    lantern_stage(stage,.903,1.61,False)
    lantern_stage(stage.child(z=1.595),.634,1.129,True)
    profile(stage, [(2.675,.541),(2.789,.631),(2.909,.471),(3.926,.064)],
            'Dark slate',8,pi/8.)
    for i in range(8):
        a = (i+.5)*pi/4
        stage.tube(radial(.563,a,2.761),radial(.034,a,3.931),.037,'Carved limestone',.016,n=5)
    for z,r in ((2.957,.511),(3.196,.401),(3.417,.303),(3.635,.201),(3.847,.127)):
        profile(stage,[(z-.028,r*.829),(z,r),(z+.049,r*.826)],'Kelheim',8,pi/8.)
    stage.lump(0.,0.,3.965,.089,.089,.097,'Gilt',n=9)
    monument(stage.child(z=4.037),.389,'Gilt',True)
    stage.light('Roof light', (-.839,-1.526,2.093),7.633,.847,'ffd093',(0.,0.,2.898))


def dormer(f, w, mat='Dark slate'):
    f.prism([(-.5*w,0.),(.5*w,0.),(.5*w,.692*w),(0.,1.187*w),(-.5*w,.692*w)],0.,1.64*w,mat)
    panel(f,0.,-.011,.344*w,.591*w,.513*w,'Shadow')
    for s in (-1,1):
        f.beam((s*.578*w,-.047,.627*w),(0.,-.047,1.21*w),.032,.131,'Carved limestone')


def bay_window(f, w, height, rng):
    """Small polygonal oriel with three windows below each tier of stone lace."""
    r = w*.5
    profile(f, [(-.454,r*.083),(-.178,r*.787),(-.097,r*.948),(0.,r*1.12),
                (.044,r),(height,r)],'Bavarian ashlar',8,pi/8.)
    for j in range(3):
        y = height*j/3.
        profile(f,[(y,r),(y+.042,r*1.144),(y+.11,r*1.144),(y+.133,r)],'Kelheim',8,pi/8.)
        for i in (-1,0,1):
            face = spoke(f,r*.927,i*pi/4,y+.143)
            arch(face,w*.241,height*.174,height*.049,.038,'Carved limestone',pane(rng),n=4)
    profile(f,[(height,r),(height+.074,r*1.146),(height+.131,r*.986),
               (height+.831,r*.079)],'Dark slate',8,pi/8.)
    crocket(f.child(z=height+.721),.431,.077,True)


def hall_wing(side, count):
    rng = Random(1867+side)
    step, height, depth = 1.164,4.141,3.384
    width = count*step
    wing = hall.child(side*(.947+width*.5),-.721,name='Neues Rathaus • Ratskeller')
    wing.box(0.,depth*.5,height*.5,width,depth,height,'Bavarian ashlar')
    for z,h,mat in ((.112,.218,'Granite'), (1.247,.105,'Carved limestone'),
                    (1.361,.117,'Kelheim'), (2.269,.083,'Carved limestone'),
                    (3.114,.104,'Kelheim'), (4.015,.218,'Carved limestone')):
        wing.box(0.,depth*.5,z,width+.152,depth+.239,h,mat)
    roof = wing.child(0.,depth*.5,height-.051,name='Neues Rathaus • slate')
    hip(roof,width+.461,depth+.357,1.558,'Dark slate',.893)
    roof.box(0.,0.,1.547,width-1.581,.139,.103,'Bronze work')
    for k in range(2*count-3):
        x = (k-count+2)*step*.501
        crocket(roof.child(x,0.,1.569),.262 if k%2 else .463,.043,metal=True)
    for i in range(count):
        u = step*(i+.5-count*.5)
        bay = wing.child(u)
        arcade(bay,.883,rng)
        for j in range(3):
            z = 1.483+.845*j
            for s in (-1,1):
                face = bay.child(s*.216,z=z)
                glazing = pane(rng,warm=j==0)
                if j==2:
                    arch(face,.321,.469,.239,.053,'Carved limestone',glazing,n=6)
                else:
                    panel(face,0.,-.009,.327,.331,.635,glazing)
                    for end in (-1,1):
                        face.box(.182*end,-.021,.317,.042,.058,.694,'Kelheim')
                    face.box(0.,-.037,.658,.391,.107,.069,'Carved limestone')
                mullions(face,.307,.617)
            if j==0 or (i+2*j)%4==0:
                flowerbox(bay.child(0.,-.137,z-.054),.868,rng)
        tracery(bay.child(0.,-.155,4.037),step,.387,4)
        n = i if side>0 else count-1-i
        if n in (2,5):
            bay_window(bay.child(0.,-.161,1.498),.948,2.818,rng)
        elif n==count-1:
            gable = bay.child(0.,-.024,4.086)
            gable.prism([(-.673,0.),(.673,0.),(0.,1.486)],-.096,1.834,'Kelheim')
            arch(gable.child(0.,-.102,.177),.487,.391,.391,.071,'Carved limestone','Gateway')
            hood(gable.child(0.,-.147,.114),1.327,1.431,drips=True)
            crocket(gable.child(0.,-.144,1.498),.516,.057)
        else:
            dormer(roof.child(u,-1.53,.231),.437)
            if i%2:
                dormer(roof.child(u,-.81,.839),.297)
        if i%2==0:
            bay.light('Arcade pool', (0.,-.446,.923),4.27,.261,'ffbf71')
            bay.light('Limestone wash', (0.,-.727,1.742),8.816,.561,'ffbe70',(0.,0.,3.834))
    for i in range(count+1):
        pier = wing.child(step*(i-count*.5),-.112)
        pier.box(0.,0.,2.122,.189,.236,4.212,'Kelheim')
        for z in (.239,.831,1.263,2.301,3.142,4.085):
            pier.box(0.,-.016,z,.264,.304,.12,'Carved limestone')
        if 0<i<count:
            crocket(pier.child(z=4.173),.651 if i%2 else 1.034,.119,True)
            monument(pier.child(0.,-.128,2.342),.438,'Carved limestone')
            crocket(pier.child(0.,-.143,2.812),.391,.123)
        pier.lump(0.,-.177,.918,.059,.067,.103,'Lamp glass',n=7)
    for k in (0,1):
        corner = wing.child(side*width*.5,depth*k)
        profile(corner,[(.1,.291),(3.993,.291),(4.139,.394),(4.288,.318),(4.996,.31),
                        (5.122,.367)],'Kelheim',8,pi/8.)
        for j in (-1,0,1,2):
            face = spoke(corner,.29,j*pi/4,4.29)
            arch(face,.143,.406,.179,.047,'Carved limestone','Shadow',n=4)
        profile(corner,[(5.064,.378),(5.228,.291),(6.239,.018)],'Dark slate',8)
        for j in range(8):
            crocket(spoke(corner,.302,j*pi/4,4.974),.52,.071)
        corner.lump(0.,0.,6.239,.067,.067,.074,'Gilt')
    end = wing.child(side*width*.5,depth*.5,turn=90.*side)
    for i in (-1,0,1):
        for level in range(3):
            opening = end.child(i*.904,z=1.399+level*.882)
            arch(opening,.511,.434,.274,.064,'Carved limestone',pane(rng))
            mullions(opening,.494,.536)
        arcade(end.child(i*.904),.675,rng)


def mariensaeule():
    f = column
    for z,w,h,mat in ((.061,1.721,.123,'Granite'),(.156,1.512,.086,'Carved limestone'),
                      (.231,1.25,.086,'Kelheim'),(.333,.834,.153,'Rose marble'),
                      (.469,.663,.21,'Rose marble'),(.637,.536,.246,'Rose marble'),
                      (.768,.617,.083,'Carved limestone')):
        f.box(0.,0.,z,w,w,h,mat)
    profile(f,[(.797,.273),(.893,.224),(.957,.164),(2.632,.111),(2.688,.171),
               (2.733,.173)],'Rose marble',18)
    for i in range(4):
        cherub = spoke(f,.478,(i+.5)*pi/2,.291)
        cherub.box(0.,0.,.113,.312,.312,.227,'Rose marble')
        monument(cherub.child(z=.219),.331,'Bronze work',True)
        for s in (-1,1):
            cherub.tube((0.,.043,.336),(s*.163,.128,.637),.043,'Bronze work',.014,n=5)
        cherub.tube((.114,-.127,.223),(.139,-.147,.683),.014,'Bronze work',n=5)
    profile(f,[(2.704,.157),(2.831,.221),(2.884,.226),(2.949,.148),(2.978,.177)],
            'Bronze work',14)
    for i in range(10):
        p = spoke(f,.147,i*pi/5,2.721)
        p.tube((0.,0.,0.),(0.,-.087,.141),.031,'Gilt',.021,n=6)
    f.lump(0.,0.,3.03,.16,.147,.109,'Gold leaf',n=10)
    # The gilded mantle, child and sceptre read in silhouette from the street.
    profile(f,[(3.071,.187),(3.284,.142),(3.489,.098),(3.573,.136),(3.628,.071)],
            'Gold leaf',10)
    f.lump(0.,-.019,3.714,.081,.077,.117,'Gold leaf',n=8)
    f.tube((0.,0.,3.769),(0.,0.,3.876),.073,'Gilt',.136,n=9)
    for i in range(7):
        a = i*2*pi/7
        f.tube(radial(.083,a,3.773),radial(.143,a,3.923),.026,'Gilt',.007,n=4)
    f.lump(-.224,-.073,3.629,.068,.068,.089,'Gilt')
    f.tube((-.224,-.072,3.576),(-.196,-.078,3.412),.048,'Gilt',.078,n=7)
    f.tube((-.073,-.047,3.482),(-.196,-.101,3.416),.071,'Gold leaf',n=6)
    f.line([(.076,0.,3.552),(.207,-.053,3.423),(.284,-.071,3.577)],.049,'Gold leaf')
    f.tube((.266,-.093,3.351),(.329,-.069,3.85),.019,'Gilt',n=6)
    f.lump(.329,-.069,3.852,.041,.041,.04,'Gilt')
    f.light('Madonna', (.331,-.733,2.717),7.877,.376,'ffbf66',(0.,0.,3.498))
    f.light('Marble shaft', (-.294,-.599,.671),2.839,.321,'ffbe81',(0.,0.,1.773))


def grade(d):
    return -.186*max(0.,d-7.)-.045*max(0.,d-34.)-.018*max(0.,d-74.)


def frauenkirche():
    # The square brick towers turn octagonal at the bells. The two copper
    # Welsche Hauben are radially ribbed, just visible above the old town.
    rng = Random(1525)
    choir = Frame('Frauenkirche • brick nave',-8.612,26.178,grade(26.178)+.377,-37.53)
    for axis in (choir.x,choir.d,choir.z):
        axis *= .852
    choir.box(0.,5.787,1.772,4.384,10.828,4.17,'Red brick')
    choir.box(0.,5.787,3.843,4.53,10.971,.174,'Band course')
    roof = choir.child(0.,5.787,3.909)
    hip(roof.child(turn=90.),11.168,4.763,1.972,'Tiles',.459)
    roof.box(0.,0.,1.956,.156,10.629,.123,'Fired clay')
    for u in (.367,1.332,2.117):
        roof.box(u,0.,1.972*(1.-u/2.3815)+.013,.044,10.426,.037,'Fired clay')
    for side in (-1,1):
        wall = choir.child(2.209*side,5.787,turn=90.*side)
        for i in range(10):
            face = wall.child((i-4.5)*1.018)
            face.box(-.479,.023,1.638,.148,.316,3.792,'Red brick')
            arch(face.child(z=1.256),.53,1.641,.58,.073,'Band course',pane(rng),n=6)
            face.box(0.,-.042,2.196,.055,.071,1.877,'Band course')
            face.box(0.,-.042,2.898,.547,.071,.067,'Band course')
        if side>0:
            for i in range(9):
                dormer(wall.child((i-4.)*1.021,.228,4.207),.347,'Tiles')
    for s in (-1,1):
        f = choir.child(s*1.426,0.,name='Frauenkirche • Welsche Hauben')
        f.box(0.,0.,2.439,1.573,1.585,6.139,'Red brick')
        for z in (1.239,2.362,3.741,4.711,5.421):
            f.box(0.,0.,z,1.677,1.681,.081,'Band course')
        profile(f,[(5.487,1.097),(5.787,.895),(7.66,.895),(7.78,.978),
                   (7.871,.895),(8.162,.884)],'Red brick',8,pi/8.)
        for z in (5.518,5.793,6.723,7.71,8.092):
            profile(f,[(z-.062,.893),(z,.962),(z+.058,.963),(z+.103,.89)],'Band course',8,pi/8.)
        for j in range(8):
            a = j*pi/4.
            face = spoke(f,.831,a)
            if j%2==0:
                for z in (2.626,4.182,4.989):
                    panel(face,0.,.023,z,.084,.258,'Gateway')
                clock(face.child(z=6.245),.312,False)
                if j in (0,2):
                    face.light('Towers in red', (0.,-1.961,4.739),22.469,.919,
                               'ffd69e',(0.,.32,6.694))
            else:
                arch(face.child(z=5.899),.188,.397,.164,.062,'Band course','Gateway',n=6)
            arch(face.child(z=6.85),.398,.453,.214,.073,'Band course','Gateway',n=6,pointed=False)
            face.box(0.,-.022,7.048,.056,.06,.497,'Red brick')
            face.box(.351,-.016,6.721,.058,.064,1.902,'Band course')
            for k in (-1,0,1):
                panel(face,k*.183,-.013,7.952,.111,.16,'Gateway')
        bulb = f.child(z=8.114+s*.012)
        dome = [(0.,.987),(.201,1.053),(.433,1.027),(.707,.891),(.898,.636),
                (1.027,.362),(1.087,.116),(1.143,.093)]
        profile(bulb,dome,'Coppersmith',24)
        for i in range(12):
            a = i*pi/6
            bulb.line([radial(r+.009,a,z) for z,r in dome],.018,'Copper rib',n=4)
        bulb.tube((0.,0.,1.117),(0.,0.,1.494),.035,'Bronze work',.012,n=6)
        bulb.lump(0.,0.,1.292,.073,.073,.078,'Gilt')
        bulb.light('Copper roofs', (1.147,-1.583,-.047),6.491,.636,'ffefbd',(0.,0.,.673))
    choir.light('Brickwork', (4.218,5.818,1.231),29.737,1.717,'ffb865',(2.11,5.983,3.616))
    haze(['Red brick','Band course','Coppersmith','Tiles','Copper rib'],8.,38.,.111)


def theatiner(h):
    """St Cajetan's from the side: ochre nave, green dome, and two towers that end in snail-shell volutes."""
    p = city_parts()
    wall, trim, pale, copper, tiles = 'f7bd45', 'ffeab0', 'ffd980', '64a38d', 'b4532f'
    w, l = .34*h, .98*h
    p.block(0.,.5*l,.1*h,1.62*w,.9*l,.2*h,wall)
    p.block(0.,.5*l,.2*h,1.7*w,.92*l,.02*h,trim)
    p.block(0.,.5*l,.2*h,w,l,.4*h,wall)
    p.block(0.,.66*l,.2*h,1.86*w,.32*h,.4*h,wall)
    p.block(0.,.5*l,.4*h,1.06*w,1.01*l,.022*h,trim)
    p.add([(x,y,z) for y in (0.,l) for x,z in ((-.56*w,.4*h),(.56*w,.4*h),(0.,.53*h))],
          [(0,2,5,3),(1,4,5,2),(0,1,2),(4,3,5)],tiles)
    p.add([(x,.66*l+y,z) for x in (-.97*w,.97*w) for y,z in ((-.18*h,.4*h),(.18*h,.4*h),(0.,.52*h))],
          [(0,3,5,2),(1,2,5,4),(0,2,1),(3,4,5)],tiles)
    for s in (-1,1):
        for i in range(6):
            y = (.12+.15*i)*l
            bd._pane(p,0.,y,s*pi/2,.81*w+.004*h,0.,.05*h,.045*h,.11*h,'cool')
            if abs(y-.66*l)>.17*h:
                bd._pane(p,0.,y,s*pi/2,.5*w+.004*h,0.,.25*h,.05*h,.11*h,'cool')
        bd._pane(p,0.,.66*l,s*pi/2,.93*w+.004*h,0.,.2*h,.09*h,.17*h,'cool')
    y = .66*l
    lathe(p,0.,y,[(.44*h,.185*h),(.5*h,.185*h),(.5*h,.168*h),(.69*h,.168*h),(.69*h,.186*h),(.71*h,.186*h)],wall,16)
    for k in range(8):
        bd._pane(p,0.,y,(k+.5)*pi/4,.168*h,0.,.53*h,.062*h,.13*h,'cool')
        p.vertical(*bd._turned(0.,y,k*pi/4,0.,.174*h),.5*h,.69*h,.016*h,trim,n=4)
    lathe(p,0.,y,[(.71*h,.182*h)]+[(.71*h+.215*h*sin(a),.18*h*cos(a)) for a in (.22,.48,.75,1.02,1.28)],copper,20)
    lathe(p,0.,y,[(.915*h,.05*h),(.985*h,.046*h)],wall,8)
    lathe(p,0.,y,[(.985*h,.058*h),(1.02*h,.036*h),(1.06*h,.006*h)],copper,8)
    p.vertical(0.,y,1.05*h,1.11*h,.007*h,'d8a83c',n=4)
    # The gable between the towers, with the arms of the elector.
    p.block(0.,-.03*h,.26*h,.36*h,.1*h,.52*h,wall)
    for z in (.27,.51):
        p.block(0.,-.03*h,z*h,.38*h,.13*h,.022*h,trim)
    polygon(p,[(-.18*h,.52*h),(.18*h,.52*h),(.1*h,.58*h),(0.,.635*h),(-.1*h,.58*h)],-.08*h,.1*h,wall)
    for x in (-.105,0.,.105):
        bd._pane(p,x*h,-.03*h,0.,.055*h,0.,.06*h,.055*h,.15*h,'smoke')
        bd._pane(p,x*h,-.03*h,0.,.055*h,0.,.32*h,.055*h,.14*h,'cool')
    for x in (-.275*h,.275*h):
        y, q = .015*h, .165*h
        bd._square(p,x,y,[(0.,q),(.705*h,q)],wall)
        for z in (.27,.51,.7):
            p.block(x,y,z*h,1.16*q,1.16*q,.024*h,trim)
        bd._square(p,x,y,[(.7*h,.88*q),(.81*h,.8*q)],pale)
        p.block(x,y,.815*h,1.02*q,1.02*q,.02*h,trim)
        for k in range(4):
            a = k*pi/2.
            for z,e,t in ((.07,.3,.14),(.32,.36,.15),(.55,.44,.13)):
                bd._pane(p,x,y,a,.5*q+.004*h,0.,z*h,e*q,t*h,'cool')
            bd._pane(p,x,y,a,.44*q+.004*h,0.,.72*h,.34*q,.075*h,'cool')
            for s in (-1,1):
                p.block(*bd._turned(x,y,a,s*.41*q,.505*q),.35*h,.13*q,.13*q,.7*h,pale)
            # A volute rolls out at every corner below the cap.
            c = bd._turned(x,y,a+pi/4.,0.,.6*q)
            lathe(p,*c,[(.715*h,.02*h),(.735*h,.034*h),(.765*h,.034*h),(.79*h,.012*h)],trim,6)
        lathe(p,x,y,[(.825*h,.58*q),(.85*h,.6*q),(.885*h,.5*q),(.91*h,.26*q),(.925*h,.2*q)],copper,12)
        lathe(p,x,y,[(.925*h,.17*q),(.965*h,.17*q)],pale,8)
        lathe(p,x,y,[(.965*h,.25*q),(.985*h,.18*q),(1.01*h,.02*q)],copper,8)
        p.vertical(x,y,1.*h,1.05*h,.006*h,'d8a83c',n=4)
    return p


def zeltdach():
    """The acrylic net roofs of 1972: a long sweep over the west stand, then the hall and the baths."""
    p = city_parts()
    # x, y and height of each peak, the reach of its slope, and the lean of its mast.
    peaks = ((-4.1,.5,1.3,1.2,-.4),(-3.,.35,1.75,1.3,-.42),(-1.75,.2,2.05,1.45,-.36),(-.4,.2,1.72,1.25,-.26),
             (.8,.1,1.42,1.15,.22),(2.2,0.,2.,1.45,.36),(3.5,0.,1.5,1.2,.4))
    def net(x, y):
        return .56+max((top-.56)*(1.-min(1.,sqrt((x-a)**2+(.8*(y-b))**2)/r))**1.6 for a,b,top,r,_ in peaks)
    nx, ny = 76, 8
    grid = []
    for i in range(nx+1):
        x = -5.2+9.9*i/nx
        # The rim swings up between its anchors, and both ends come down to the lawn.
        wave = .5+.5*cos(x*4.4)
        ends = min(1.,1.7*(1.-abs(x+.25)/4.95)+.1)
        grid.append([(x,(-1.05-.2*wave+(2.2+.3*wave)*j/ny)*(.4+.6*ends),
                      (net(x,-1.05+2.2*j/ny)-(.2-.26*wave if j in (0,ny) else 0.))*(.35+.65*ends)) for j in range(ny+1)])
    for i in range(nx):
        for j in range(ny):
            p.face([grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]],('dfe7ea','aebfc9')[(i//3+j//2)%2])
    for x,y,top,r,lean in peaks:
        tip = x+lean,y+.45,top+.62
        p.tube((x+.4*lean,y+.9,-.6),tip,.055,'5c6771',.035,n=5)
        for q in ((x,y,top),(x+2.2*lean,y+1.4,.1)):
            p.tube(tip,q,.017,'8a949c',n=3)
    # Dark glass under the net, on banks that run down into the hill.
    for x,w in ((-2.2,4.6),(2.3,3.4)):
        p.block(x,.05,-.2,w,1.7,1.36,bd.facade('4d5f69',.2,.3,pane=(.9,.8),frame='6c7f89',lit=.7))
    return p


def vierzylinder(h):
    """The BMW tower: four clustered cylinders hung from a core, a dark joint, and the bowl of the museum."""
    p = city_parts()
    wall = bd.facade('c3ccd2',.2,.27,pane=(1.1,.5),frame='e6ebee',glass=('3c5261','9db6c4'),lit=.5)
    r = .17*h
    p.block(0.,0.,.5*h,.2*h,.2*h,h,'98a3ab')
    for i in (-1,1):
        for j in (-1,1):
            x, y = .165*h*i, .165*h*j
            for z0,z1 in ((.12,.7),(.74,.95)):
                ring = [(x+r*cos(k*pi/8.),y+r*sin(k*pi/8.)) for k in range(16)]
                for a,b in zip(ring,ring[1:]+ring[:1]):
                    p.face([(*a,z0*h),(*b,z0*h),(*b,z1*h),(*a,z1*h)],wall)
                lathe(p,x,y,[(z1*h-.01*h,1.02*r),(z1*h+.008*h,1.02*r)],'dfe5e8',16)
            lathe(p,x,y,[(.7*h,.88*r),(.75*h,.88*r)],'4b5861',12)
            lathe(p,x,y,[(.95*h,.62*r),(1.0*h,.62*r)],'c8d0d5',12)
    lathe(p,-.72*h,-.15*h,[(0.,.13*h),(.05*h,.15*h),(.22*h,.27*h),(.24*h,.27*h)],'d3dadd',18)
    for i,j in ((-1,-1),(1,-1)):
        p.block(.165*h*i,.165*h*j-.63*r,.976*h,.4*r,.02*h,.3*r,bd._spark('d9ecff',3.))
    return p


def arena(w):
    """The cushion of rhombic air pillows: white by day, red once it is dark and Bayern play."""
    p = city_parts()
    h, n = .27*w, 44
    tones = []
    for tone,red,power in (('f4f5f6','ff0c06',1.),('e4e8ec','ee0402',.7)):
        mat = bd._matter(tone,shade=.94,grain=2.,rough=.45)
        if not mat.get('arena'):
            mat['arena'] = 1
            g = bd._Graph(mat)
            base = g.bs.inputs['Base Color']
            g.set(base,g.blend(g.daily(dict(night=.95,dusk=.85,evening=0.,dawn=.3,day=0.)),
                               base.links[0].from_socket,color('8c0503')))
            g.bs.inputs['Emission Color'].default_value = color(red)
            g.set(g.bs.inputs['Emission Strength'],
                  g.daily(dict(night=.62*power,dusk=.56*power,evening=.0,dawn=.2*power,day=0.)))
        tones.append(mat)
    rows = [(0.,.87),(.14,.945),(.32,.99),(.52,1.),(.7,.975),(.85,.91),(.95,.8),(1.,.64),(.98,.46)]
    def at(j, k):
        z, r = rows[j]
        a = (k+.5*(j%2))*2.*pi/n
        c, s = cos(a), sin(a)
        q = (abs(c)**2.6+abs(s)**2.6)**(-1./2.6)
        return .5*w*r*q*c,.44*w*r*q*s,z*h
    for j in range(len(rows)-1):
        for k in range(n):
            # Rhombi: every pillow spans two courses of the ring.
            o = j%2
            p.face([at(j,k),at(j,k+1),at(j+1,k+o)],tones[j%2])
            p.face([at(j,k+1),at(j+1,k+1+o),at(j+1,k+o)] if not o else [at(j,k+1),at(j+1,k+2),at(j+1,k+1)],tones[1-j%2])
    lathe(p,0.,0.,[(.9*h,.23*w),(.93*h,.23*w)],'5b6168',24)
    p.block(0.,-.47*w,.03*h,1.15*w,.1*w,.06*h,'b9b2a8')
    return p


def pinakothek(w):
    """Klenze's long brick gallery with its tall arched windows, one piece mended in plain brick."""
    p = city_parts()
    wall, trim = 'c98d62', 'e7cda3'
    l, h = .2*w, .16*w
    p.block(0.,0.,.5*h,w,l,h,wall)
    for s in (-1,1):
        p.block(s*.46*w,0.,.52*h,.12*w,1.55*l,1.04*h,wall)
        frieze(p,s*.46*w,0.,[(1.04*h,.13*w,1.62*l),(1.36*h,.03*w,1.1*l)],'8f8580')
    for z in (.45,1.):
        p.block(0.,0.,z*h,1.005*w,1.03*l,.045*h,trim)
    frieze(p,0.,0.,[(1.02*h,1.01*w,1.06*l),(1.38*h,.94*w,.14*l)],'8f8580')
    for i in range(21):
        u = (i-10)*.0405*w
        bd._pane(p,u,0.,0.,.503*l,0.,.53*h,.022*w,.38*h,'cool')
        bd._pane(p,u,0.,0.,.503*l,0.,.1*h,.018*w,.24*h,'cool')
    return p


def nationaltheater(w):
    """The opera from its long side: a columned porch to the left, a pediment above, a green stage house."""
    p = city_parts()
    tone, trim, copper = 'ecd9ae', 'f8eed6', '6ea08e'
    l, h = 1.7*w, .62*w
    p.block(0.,0.,.4*h,w,l,.8*h,tone)
    p.block(0.,.02*l,.98*h,.66*w,.92*l,.5*h,tone)
    for z,q in ((.8,1.03),(1.23,.7)):
        p.block(0.,.0,z*h,q*w,q*l if q>1. else .95*l,.05*h,trim)
    for x,y,a,b,z,t in ((0.,.02*l,.72*w,.97*l,1.25*h,.24*h),(0.,0.,1.04*w,1.02*l,.82*h,.16*h)):
        p.add([(x+u,y+v,q) for v in (-.5*b,.5*b) for u,q in ((-.5*a,z),(.5*a,z),(0.,z+t))],
              [(0,2,5,3),(1,4,5,2),(0,1,2),(4,3,5)],copper)
    for i in range(8):
        p.vertical((i-3.5)*.12*w,-.5*l-.13*w,0.,.62*h,.028*w,trim,.023*w,n=7)
    p.block(0.,-.5*l-.09*w,.68*h,.98*w,.24*w,.12*h,trim)
    polygon(p,[(-.5*w,.74*h),(.5*w,.74*h),(0.,1.02*h)],-.5*l-.21*w,.2*w,trim)
    polygon(p,[(-.35*w,1.26*h),(.35*w,1.26*h),(0.,1.52*h)],-.46*l,.06*w,trim)
    for s in (-1,1):
        for i in range(11):
            for z,t in ((.1,.24),(.44,.26)):
                bd._pane(p,0.,0.,s*pi/2.,.503*w,(i-5)*.085*l,z*h,.045*l,t*h,'honey' if (i+s)%3==0 else 'cool')
    return p


def monopteros(h):
    """Klenze's round temple on its little hill: ten Ionic columns under a copper dome."""
    p = city_parts()
    tone = 'f1e8d4'
    lathe(p,0.,0.,[(0.,.52*h),(.05*h,.52*h),(.05*h,.46*h),(.1*h,.46*h)],tone,18)
    for k in range(10):
        p.vertical(*bd._turned(0.,0.,k*pi/5.,0.,.36*h),.1*h,.62*h,.037*h,tone,.03*h,n=6)
    lathe(p,0.,0.,[(.62*h,.42*h),(.72*h,.42*h),(.74*h,.45*h),(.77*h,.45*h)],tone,20)
    lathe(p,0.,0.,[(.77*h,.4*h)]+[(.77*h+.2*h*sin(a),.4*h*cos(a)) for a in (.3,.65,1.,1.35)],'5f9a86',20)
    p.vertical(0.,0.,.95*h,1.05*h,.02*h,'d8a83c',.005*h,n=5)
    return p


def chinesischer_turm(h):
    """The wooden pagoda above the beer garden, five eaves that turn up at the edge."""
    p = city_parts()
    wood, eave = '7a4a2e', '5a3a2a'
    z = 0.
    for k in range(5):
        r, t = (.31-.045*k)*h, (.2-.018*k)*h
        for j in range(8):
            p.vertical(*bd._turned(0.,0.,j*pi/4.,0.,.86*r),z,z+t,.016*h,wood,n=4)
        lathe(p,0.,0.,[(z,.55*r),(z+t,.55*r)],'a06a40',8)
        lathe(p,0.,0.,[(z+.74*t,1.32*r),(z+.8*t,1.22*r),(z+1.08*t,.62*r)],eave,16)
        z += t
    lathe(p,0.,0.,[(z,.1*h),(z+.05*h,.03*h),(z+.1*h,.004*h)],eave,8)
    return p


def staatskanzlei(h):
    """The dome of the old army museum between the glass wings of the state chancellery."""
    p = bd.domed(h,.5*h,wall='e8dcc4',cap='6ea08e',wings=1.25)
    glass = bd.facade('9fb4bf',.24,.3,pane=(.9,.8),frame='cfdadf',glass=('46647c','a9c6d4'),lit=.5)
    for s in (-1,1):
        x = s*1.12*h
        for k in range(5):
            z0, z1, q0, q1 = .075*h*k, .075*h*(k+1), .4*h*(1.-.17*k), .4*h*(1.-.17*(k+1))
            p.face([(x-.78*h,-q0,z0),(x+.78*h,-q0,z0),(x+.78*h,-q1,z1),(x-.78*h,-q1,z1)],glass)
        p.block(x,.12*h,.17*h,1.56*h,.5*h,.34*h,'d9d6cc')
    return p


def flieger():
    """A short-haul jet on its way down to the Erdinger Moos."""
    p = city_parts()
    white = 'f4f5f7'
    rows = [[(x,r*cos(k*pi/4.),z+r*sin(k*pi/4.)) for k in range(8)]
            for x,r,z in ((-1.,.02,.07),(-.72,.075,.03),(-.4,.1,0.),(.62,.1,0.),(.86,.075,-.01),(1.,.015,-.035))]
    rings(p,rows,white)
    for s in (-1,1):
        p.add([(.22,.06*s,-.05),(-.12,.06*s,-.05),(-.48,.98*s,.05),(-.34,.98*s,.05)],[(0,1,2,3),(3,2,1,0)],'c9d0d8')
        p.add([(-.72,.03*s,.06),(-.94,.03*s,.06),(-1.04,.36*s,.1),(-.94,.36*s,.1)],[(0,1,2,3),(3,2,1,0)],'c9d0d8')
        p.tube((.06,.34*s,-.1),(-.2,.34*s,-.1),.055,'dfe4ea',n=7)
        p.block(-.42,.99*s,.05,.05,.03,.04,bd._spark('ff3a28' if s>0 else '54ff88',12.))
    p.add([(-.66,0.,.09),(-.96,0.,.07),(-1.08,0.,.42),(-.95,0.,.42)],[(0,1,2,3),(3,2,1,0)],'24407c')
    for y in (-.08,.08):
        p.block(.5,y,-.13,.05,.05,.05,bd._spark('fff3d6',16.))
    return p


def fluegel(p, x, y, w, l, h, wall, roof):
    """One wing of the Residenz: windows in the wall, a hipped roof."""
    ring = [(x-w/2.,y-l/2.),(x+w/2.,y-l/2.),(x+w/2.,y+l/2.),(x-w/2.,y+l/2.)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        p.face([(*a,0.),(*b,0.),(*b,h),(*a,h)],wall)
    q = min(w,l)
    frieze(p,x,y,[(h-.04,w+.16,l+.16),(h+.34*q,max(w-q,.03),max(l-q,.03))],roof)


def residenz():
    """Courts of the Residenz behind the opera square: the Königsbau in front, copper and tiles above."""
    p = city_parts()
    wall = bd.facade('e4c795',.46,.62,pane=(.44,.6),frame='f7e8c8',lit=.4)
    grey = bd.facade('d9cdb8',.46,.62,pane=(.44,.6),frame='f3ead9',lit=.36)
    for x,y,w,l,h,m,r in ((0.,0.,9.2,1.7,2.1,wall,'6ea08e'),(-4.,3.1,1.5,5.,1.7,grey,'a9502f'),
                          (4.,3.1,1.5,5.,1.7,grey,'a9502f'),(0.,3.,1.4,4.6,1.6,grey,'b1583a'),
                          (0.,6.,9.6,1.6,1.7,grey,'a9502f')):
        fluegel(p,x,y,w,l,h,m,r)
    return p


def nordblick():
    """Everything beyond the town hall, seen towards the north: Maxvorstadt, Schwabing, the Olympic park,
    the English Garden along the Isar, and the gravel plain up to the hills of Dachau and Freising."""
    rng = Random(1255)
    town = bd.City('Altstadt',1158,near=18.,start=8.7,far=128.,top=.409,level=grade(18.)-.03,turn=-.27,
                   shrink=.3,cell=(11.2,9.4),storey=.71,pitch=.57,street=.66,haze=(.02,.5),paint=81.)
    plain = town.base
    town.base = lambda d: plain(d) if d>18. else grade(d)-.03
    scale = town.lens.scale

    def spot(u, d):
        """The place at depth d that appears u metres right of the middle of the frame."""
        return u/scale(d,town.base(d)),d

    def across(x, d):
        return x*scale(d,town.base(d))

    def clearing(x, d):
        return 69.<d<94. and -5.9<across(x,d)<-.3

    # Plots of the town hall, the cathedral and the houses on Weinstraße.
    town.reserve(3.45,4.44,20.5,12.3,radians(turn))
    town.reserve(-16.1,9.15,11.,4.8,-.058)
    town.reserve(-5.9,29.7,6.3,13.4,radians(-37.53))
    for i in range(14):
        x, d = -16.374+2.592*i, 11.917+rng.uniform(-.516,.516)
        if -4.<x<0.:
            d += .917
        town.reserve(x,d,1.7,1.7)
        chestnut(Frame('Lehel • bark',x,d,town.ground(x,d)),rng.uniform(3.318,4.873),1.367,rng)

    # The Olympiaberg, piled up from the rubble of the war, lifts the tents over the cathedral roof.
    town.hill(*spot(-3.2,80.),8.6,2.1,6.)
    for name,parts,u,d,yaw,air,flood in (
            ('Theatinerkirche',theatiner(5.5),6.,39.,.95,.03,.42),
            ('Residenz',residenz(),9.6,27.,-.27,.04,.2),
            ('Nationaltheater',nationaltheater(3.3),12.2,24.,-1.45,.03,.34),
            ('Ludwigskirche',bd.church(3.4,2,wall='f4ead6',roof='b98a5a',cap='d9ccb4',head='spire',storeys=4,
                                       slim=.86),7.35,50.,-.95,.1,.35),
            ('Alte Pinakothek',pinakothek(9.4),-.2,55.,-.2,.1,.22),
            ('Justizpalast',bd.domed(4.8,2.7,wall='e9d3a6',cap='8fb3bd',turrets=2,wings=2.),-15.2,33.,.35,.05,.3),
            ('St. Benno',bd.church(3.3,2,wall='d8cdb9',roof='8f6a58',cap='7c8a86',head='helm',crossing='tower',
                                   pointed=False),-12.6,60.,.8,.14,.3),
            ('Staatskanzlei',staatskanzlei(3.5),14.2,31.,-.32,.05,.3),
            ('Nationalmuseum',bd.tower(3.8,1.1,wall='e2d5bd',trim='c9b698',head='helm',cap='6ea08e'),17.6,30.,.2,.05,.3),
            ('Schloss Nymphenburg',bd.castle(2.1,6.2,wall='f6efdf',roof='b5553a',style='palace'),-17.4,77.,.1,.2,.3),
            ('Löwenbräu',bd.chimney(2.9,tone='b97a58',bands=None),-11.4,55.,0.,.12,0.),
            ('Uptown',bd.skyscraper(3.7,1.2,1.2,style='round',podium=False),-7.75,76.,0.,.16,0.),
            ('Olympiaturm',bd.tv_tower(4.7,tone='c9c4bc',wide=1.7),-.86,80.5,0.,.06,.35),
            ('Vierzylinder',vierzylinder(2.7),.42,79.,.5,.1,0.),
            ('Heizkraftwerk Nord',bd.chimney(2.8,steam=2.2),16.2,82.,0.,.16,0.),
            ('Heizkraftwerk Nord',bd.chimney(2.5,steam=1.7),17.,82.,0.,.16,0.)):
        town.put(parts,*spot(u,d),yaw,name=name,haze=air,flood=flood)
    town.put(zeltdach(),*spot(-3.6,80.),name='Zeltdach',haze=.05,flood=.3,sink=-.95,scale=.9)
    # Ludwigstraße and Leopoldstraße run dead straight from Odeonsplatz to the edge of the city.
    town.avenue([spot(u,d) for u,d in ((7.0,33.),(6.95,44.),(6.75,54.),(6.75,64.),(6.9,79.))],2.3)

    def border(d):
        """West side of the English Garden in the frame. It narrows towards the horizon."""
        return 7.6-.012*(d-48.)+max(0.,42.-d)*.8

    def district(x, d):
        u = across(x,d)
        if d<44.:
            return 'old' if d<30. or rng.random()<.5 else 'quarter'
        if clearing(x,d) or -3.6<u<2.4 and 45.<d<62.:
            return 'field'  # lawns round the Pinakothek and below the tents
        if d<66.:
            return rng.choice(('quarter','quarter','quarter','quarter','park'))
        return rng.choice(('quarter','villas','villas','park'))

    def thinned(plant):
        """Keep hedges out of the lawns below the tents."""
        return lambda x, d, r, z=None: None if clearing(x,d) else plant(x,d,r,z)

    town.tree = thinned(town.tree)
    row = town._row
    def lower(a, b, deep, floors, m, style, **more):
        """Keep the roofs down in front of the cathedral and the Theatine church."""
        x, d = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        u = across(x,d)
        if (-9.<u<0. and d<27.) or (2.<u<7.6 and 25.<d<39.) or (u>11. and d>16.):
            floors = 2,2,3
        row(a,b,deep,floors,m,style,**more)
    town._row = lower
    glim = Random(1972)
    for _ in range(420):
        # Lit windows under the eaves, all that is left of the farther streets at night.
        x, d = spot(glim.uniform(-23.,7.),40.+41.*glim.random()**.8)
        if not clearing(x,d):
            town.spark(x,d,glim.uniform(1.8,3.2))
    walls = 'f3e2bd','ecca8e','e9d3b4','f4ebdb','dfb287','d9cba6','cbd3bb'
    roofs = 'c65c37','b84e30','d06c43','a94a31','64606b','b5583a'
    town.fill(district,where=lambda x,d: d<81. and across(x,d)<border(d),
              floors=(3,3,4,4),roof=('gable','hip','gable','mansard'),old=('gable','gable','gabled'),
              walls=walls,roofs=roofs,trees=('4f6f2c','71903a','3e5f2a','92a040'),lawn='7f9a4c',
              lit=.42,glow=.6,lamps=0,apron=.5,crops=('86a050',))
    town.stats()

    # Meadows, groves and streams between the university and the river, villas on the far bank.
    garden = bd.City('Englischer Garten',1789,near=18.,start=30.,far=128.,top=.409,level=town.level,turn=.42,
                     shrink=.3,cell=(8.6,6.8),storey=.62,pitch=.5,street=.12,warp=.24,haze=(.02,.5),paint=81.)
    garden.base = town.base
    garden.spark = lambda *place: None
    course = ((26.,26.),(23.,32.),(19.8,38.),(16.8,44.),(14.2,50.),(12.2,57.),(10.9,64.),(10.4,72.),(10.6,81.),
              (10.9,92.),(10.7,106.),(10.,127.))
    garden.river([spot(u,d) for u,d in course],5.6,trees=False)
    for name,parts,u,d,bump,air,flood in (
            ('Monopteros',monopteros(2.),8.45,48.,1.5,.05,.6),
            ('Chinesischer Turm',chinesischer_turm(2.5),10.2,53.,0.,.08,.35)):
        x, d = spot(u,d)
        if bump:
            garden.hill(x,d,2.3,bump)
        garden.put(parts,x,d,name=name,haze=air,flood=flood,clear=.9)

    def meadows(x, d):
        """Lawns along the water and in front of the arena, groves elsewhere, houses on the far bank."""
        u = across(x,d)
        bank = next((a+(b-a)*(d-p)/(q-p) for (a,p),(b,q) in zip(course,course[1:]) if p<=d<=q),10.)
        if abs(u-bank)<3. or d>76. and u<10.:
            return 'field'
        if u>bank:
            return rng.choice(('villas','copse','copse')) if d<92. else 'field'
        return rng.choice(('field','copse','park','field'))
    garden.fill(meadows,where=lambda x,d: across(x,d)>border(d) and d>31.,
                walls=walls,roofs=roofs,trees=('4d6e2c','6f8f38','3b5c2a','8f9f3e'),
                crops=('8fae52','7fa048','9ab75c'),paving='8aa84e',lawn='86a64c',lamps=0,glow=.0,floors=(2,3))
    garden.stats()

    # The gravel plain with its fields, up to the first hills.
    land = bd.City('Münchner Ebene',1810,near=80.,far=128.,top=.409,turn=-.2,shrink=.5,cell=(6.6,8.),
                   storey=.34,pitch=.27,street=.08,warp=.2,haze=(.26,.5),paint=79.)
    land.base = town.base
    land.bumps = town.bumps
    land.spark = lambda *place: None
    mesh('Valley • Münchner Ebene',[xyz(x,d,town.base(d)-.12) for d in range(78,134,4) for x in (-92.,92.)],
         [(2*i,2*i+1,2*i+3,2*i+2) for i in range(13)],bd._matter('8c9a5a',land.haze,land.sky))
    land.tree = thinned(land.tree)
    draw = Random(1714)
    land.fill(lambda x,d: draw.choices(('field','copse','villas'),(.62,.28,.1))[0],
              where=lambda x,d: across(x,d)<border(d) and not clearing(x,d),
              crops=('93a358','cbb56c','7c9550','b8a860','a5a85a'),paving='8f9560',lawn='81935a',
              walls=('f1e6d2','e6c894'),roofs=('b5553a','94503c'),floors=(1,2,2),leafy=.7,lamps=0,glow=.05)

    # Beyond the ring road: the arena beside its green hill of rubble with the wind turbine.
    x, d = spot(8.05,90.)
    bd.put(arena(4.),'Allianz Arena',x,d,town.base(d)+.25,.3,haze=.06,paint=True)
    lens = town.lens
    bd.hills('Fröttmaninger Berg',[(-40.,-2.),(9.,-2.),(9.4,.12),(9.9,.5),(10.4,.56),(11.1,.2),(11.7,-2.),(40.,-2.)],
             d=100.,foot=.4115,haze=.2,woods=('5f7d45','86994f'),canopy=.02,seed=11,detail=.6)
    x, z = lens.at(10.05,.4005,100.)
    bd.put(bd.turbine(3.1,angle=.5),'Windrad Fröttmaning',x,100.,z,.2,haze=.08,paint=True)

    # Four folds of soft country, each paler than the last. They sink towards the Isar on the right.
    ampertal = bd.hills('Ampertal',[(-34,.34),(-27,.18),(-22,.36),(-16.5,.14),(-12.4,.36),(-11.,.6),(-10.,.58),(-8.4,.26),
                                    (-4,.3),(0,.08),(5,.18),(10,.08),(16,.2),(22,.08),(34,.2)],
                        d=146.,foot=.4095,haze=.34,sky=.04,lights=12,seed=5)
    domberg = bd.hills('Freising',[(-34,.76),(-26,.5),(-20,.86),(-15,.42),(-10.5,.7),(-6,.36),(-2,.54),(2.5,.2),(7,.34),
                                   (11.4,.36),(12.5,.7),(13.6,.68),(15.,.28),(21,.42),(27,.2),(34,.34)],
                       d=164.,foot=.4095,haze=.54,sky=.08,seed=9)
    bd.hills('Dachauer Hügelland',[(-34,1.),(-28,.88),(-22.5,1.32),(-17.5,.82),(-13,1.16),(-8.5,.68),(-4,.96),(0,.5),(4,.72),
                                   (8.5,.42),(13.5,.76),(19,.44),(24,.7),(34,.5)],
             d=184.,foot=.4095,haze=.7,sky=.18,seed=14)
    bd.hills('Hallertau',[(-34,1.5),(-30,1.94),(-25,1.3),(-20,1.78),(-15.5,1.16),(-11,1.62),(-6.5,1.),(-2,1.26),(2,.74),(6,1.1),
                          (11,.72),(16,1.14),(21,.8),(27,1.08),(34,.8)],
             d=206.,foot=.4095,haze=.82,sky=.36,seed=21)
    bd.put(bd.castle(.75,1.7,wall='f0e4cb',roof='a9593f',style='palace'),'Schloss Dachau',*ampertal.crest(-10.5),
           .2,haze=.56,flood=.3,paint=True)
    bd.put(bd.church(1.7,2,wall='f2ead9',roof='a9593f',cap='7f8c88',head='pyramid',nave=1.),'Freisinger Dom',
           *domberg.crest(13.1),1.1,haze=.56,flood=.3,paint=True)
    x, z = lens.at(4.4,.3645,190.)
    bd.put(flieger(),'Landeanflug',x,190.,z,.12,haze=.06,paint=True,scale=1.25)


def back_courts():
    """Close the Rathaus block around a pair of interior courtyards."""
    for sign in (-1,1):
        flank = 7 if sign<0 else 6
        end = (.947+flank*1.164)*sign
        for x,d,w,depth,height,turn0 in ((end-sign*1.138,5.247,5.637,2.466,3.762,90.),
                                        (end*.5,8.611,abs(end),2.761,3.317,0.)):
            face = hall.child(x,d,0.,turn0,'Neues Rathaus • courtyards')
            face.box(0.,0.,height*.5,w,depth,height,'Kelheim')
            face.box(0.,0.,height,w+.127,depth+.141,.13,'Carved limestone')
            hip(face.child(z=height+.027),w+.224,depth+.168,1.16,'Dark slate')
            for j in range(int(w)):
                u = ((j+.5)/int(w)-.5)*w
                dormer(face.child(u,-depth*.462,height+.18),.361)
                for k in range(3):
                    panel(face,u,-depth*.5-.018,height-.853-.848*k,.367,.581,'Shadow')
    back = hall.child(0.,5.217,0.,90.,'Neues Rathaus • courtyards')
    back.box(0.,0.,1.865,6.23,2.043,3.911,'Kelheim')
    hip(back.child(z=3.794),6.48,2.339,1.064,'Dark slate')


def stepped_gable(f, w, depth, rise, steps, wall, tiles, fancy=False):
    """A roof set between masonry gables. Each riser has its own stone coping."""
    front = f.child(0.,-.058)
    for s in (-1,1):
        f.face([(s*u,d,z) for u,d,z in (
            (w*.524,.019,0.),(w*.524,depth+.069,0.),(0.,depth+.069,rise),(0.,.019,rise)
        )][::s], tiles)
        f.box(w*.503*s,depth*.5,-.041,.094,depth+.138,.128,'Carved limestone')
    f.box(0.,depth*.5,rise,.092,depth+.197,.065,tiles)
    for d in (0.,depth-.014):
        f.prism([(-w*.5,-.051),(w*.5,-.051),(0.,rise)],d,.104,wall)
    if steps:
        dx = w/(2*steps+1)
        for i in range(-steps,steps+1):
            height = rise*(1.-abs(i)/(steps+.81))+.104
            x = i*dx
            front.box(x,0.,height*.5,dx+.006,.133,height,wall)
            front.box(x,-.026,height,dx+.064,.218,.072,'Carved limestone')
            if fancy and abs(i)%2==0:
                front.lump(x,-.034,height+.081,.049,.049,.06,'Gilt',n=6,bands=2)
    else:
        for s in (-1,1):
            f.beam((s*w*.531,-.037,-.038),(0.,-.037,rise+.061),.118,.131,'Carved limestone')
    for i in (-1,0,1):
        u = i*w*.165
        if fancy:
            arch(front.child(u,-.072,.108),.097*w,.324*rise,.144*rise,.053,
                 'Carved limestone','Shadow',n=6)
            panel(front,u,-.11,.157*rise,.088*w,.099*rise,'Gilt')
        else:
            panel(front,u,-.075,.238*rise,.073*w,.211*rise,'Gateway')
    if rise>1.77:
        for i in (-1,1):
            panel(front,i*w*.057,-.072,.654*rise,.061*w,.173*rise,'Shadow')


def bayern(f, w, h):
    # Blue and white lozenges in the enamel of the coat of arms.
    outline = [(-.521*w,-.168*h),(0.,-.584*h),(.521*w,-.168*h),(.521*w,.536*h),(-.521*w,.536*h)]
    f.prism(outline,-.049,.067,'Gilt')
    f.prism([(x*.848,z*.848) for x,z in outline],-.068,.043,'Ivory')
    for i in (-1,0,1):
        for j in range(3 if i else 4):
            x = i*.252*w
            z = (.343-.195*j)*h
            f.face([(x-.076*w,-.073,z), (x+.031*w,-.073,z-.116*h),
                    (x+.093*w,-.073,z-.008*h), (x-.029*w,-.073,z+.116*h)],'Sky blue')
    for s in (-1,1):
        f.lump(s*w*.682,0.,h*.097,.147*w,.044,.231*h,'Gilt')
        f.line([(s*w*.677,-.04,h*.129),(s*w*.919,-.04,h*.229),
                (s*w*.883,-.04,h*.358)],.029,'Gilt',n=5)
    f.tube((0.,0.,h*.582),(0.,0.,h*.681),w*.16,'Gilt',w*.246,n=7)


def altes_rathaus():
    """Stepped white ballroom gable and the gateway at the east end of the square."""
    rng = Random(1475)
    f = ground.child(12.92,-4.083,turn=-22.31,name='Altes Rathaus • Saalbau')
    w, depth, h = 4.047,6.348,3.771
    f.box(0.,depth*.5,h*.5,w,depth,h,'Oyster plaster')
    for z,t in ((.112,.191),(1.043,.137),(3.62,.118)):
        f.box(0.,depth*.5,z,w+.151,depth+.089,t,'Carved limestone')
    stepped_gable(f.child(z=h-.102),w,depth,2.062,7,'Oyster plaster','Fired clay',True)
    for i in (-1,0,1):
        u = 1.101*i
        arcade(f.child(u),.767,rng)
        pane0 = f.child(u,z=1.457)
        arch(pane0,.462,.886,.437,.089,'Yellow stone',pane(rng,True))
        mullions(pane0,.438,1.113)
        hood(pane0.child(0.,-.068,.929),.721,.446)
        bayern(pane0.child(0.,-.037,-.153),.321,.274)
        if i:
            arch(f.child(u,z=3.071),.282,.231,.171,.048,'Kelheim','Gateway',n=4)
    bayern(f.child(0.,-.074,3.337),.709,.607)
    for i in (-1,1):
        side = f.child(i*w*.5,depth*.5,turn=i*90.)
        for j in range(6):
            gate = side.child(j-2.5)
            arcade(gate,.701,rng)
            arch(gate.child(z=1.413),.451,1.046,.386,.068,'Yellow stone',pane(rng))
            mullions(gate.child(z=1.41),.417,1.242)
            dormer(gate.child(0.,.191,4.007),.372,'Fired clay')
    f.light('Festsaal', (-.731,-1.281,1.509),16.76,.693,'ffc879',(0.,0.,3.69))
    gate = f.child(2.667,1.789,name='Altes Rathaus • Talburgtor')
    gate.box(0.,0.,2.887,1.693,1.693,5.774,'Oyster plaster')
    for z in (.143,1.417,3.744,4.179,5.387,5.724):
        gate.box(0.,0.,z,1.828,1.828,.132,'Carved limestone')
    for i in range(4):
        face = spoke(gate,.847,i*pi/2)
        arch(face,1.023,.673,.576,.151,'Kelheim','Gateway',deep=True)
        for j in (-1,1):
            for z in (1.973,2.864,3.487):
                panel(face,.477*j,-.013,z,.107,.241,'Gateway')
        bayern(face.child(z=2.131),.421,.486)
        clock(face.child(z=4.828),.452,False)
        if i<2:
            face.light('Altes Rathaus clock', (0.,-.919,3.882),4.419,.637,'ffce7b',(0.,0.,4.927))
        p = face.child(.796,.074,5.682)
        p.tube((0.,0.,0.),(0.,0.,.388),.147,'Oyster plaster',n=8)
        p.tube((0.,0.,.346),(0.,0.,1.183),.183,'Coppersmith',.009,n=8)
        p.lump(0.,0.,1.179,.044,.044,.048,'Gilt')
    profile(gate,[(5.751,1.246),(6.243,.694),(6.379,.639)],'Patina',4,pi/4)
    for i in range(8):
        a = i*pi/4
        p = spoke(gate,.378,a,6.343)
        p.box(0.,0.,.304,.082,.098,.609,'Coppersmith')
    gate.tube((0.,0.,6.339),(0.,0.,6.951),.173,'Clock dial',n=8)
    profile(gate,[(6.893,.534),(7.223,.354),(7.342,.378),(7.472,.241),
                  (8.534,.031)],'Coppersmith',8,pi/8)
    gate.lump(0.,0.,8.538,.08,.08,.083,'Gilt')
    gate.tube((0.,0.,8.519),(0.,0.,8.853),.022,'Bronze work',n=5)


def awning(f, w, cloth, depth=.653):
    n = 2*round(w*2.66)+1
    for i in range(n):
        x, v = w*(i/n-.5), w*((i+1)/n-.5)
        mat = cloth if i%2==0 else 'Ivory'
        f.face([(x,-depth,-.23),(v,-depth,-.23),(v,0.,0.),(x,0.,0.)],mat)
        f.face([(x,-depth,-.23),(x,-depth,-.313),(.5*(x+v),-depth,-.351),
                (v,-depth,-.313),(v,-depth,-.23)],mat)
    for s in (-1,1):
        f.tube((w*s*.474,0.,-.574),(w*s*.474,-depth,-.241),.016,'Bronze work',n=4)


def eaves(f, w, depth, rise, mat, rng, detail):
    """Clay tile roofs with dormers, chimneys and metal snow stops."""
    inset = min(w*.191,depth*.213)
    hip(f,w+.162,depth+.146,rise,mat,inset)
    f.box(0.,0.,rise,w+.231-inset*2,.111,.078,mat)
    for s in (-1,1):
        f.box(0.,s*(depth*.5+.037),0.,w+.197,.102,.083,'Carved limestone')
        if detail:
            f.box(0.,s*(depth*.39+.062),rise*.217,w-.148,.044,.046,'Bronze work')
            count = max(2,int(w/1.112))
            face = f.child(turn=90.-90.*s)
            if int(w*71)%3:
                for i in range(count):
                    x = w*((i+.5)/count-.5)*.863
                    dormer(face.child(x,-depth*.393,.211*rise),.356,mat)
            else:
                face.box(0.,-depth*.271,rise*.411,w*.647,depth*.221,.314,'Kelheim')
                face.box(0.,-depth*.271,rise*.411+.163,w*.695,depth*.241,.048,'Dark slate')
                for i in range(count+1):
                    x = w*(i/count-.5)*.514
                    panel(face,x,-depth*.382,rise*.411,.316,.228,'Gateway')
    for j in range(rng.randint(1,2)):
        x,d = (1.-2*j)*w*.284, depth*rng.uniform(-.236,.234)
        h = rise+rng.uniform(.13,.419)
        f.box(x,d,.5*h,.247,.276,h,'Clove plaster')
        f.box(x,d,h,.318,.327,.083,'Kelheim')
        if detail:
            f.box(x,d,h+.062,.193,.19,.051,'Shadow')


shades = ('Oyster plaster','Clove plaster','Blush plaster','Sage plaster',
          'Saffron plaster','Painted lime','Oyster plaster','Painted lime')


def house(f, w, depth, height, rng, *, floors=4, detail=0, gable=False, wall=None,
          shop=False, watch=0, lane=False):
    """Parcels off the square. The model's front edge is the pavement line."""
    wall = wall or rng.choice(shades)
    roof = rng.choice(('Tiles','Tiles','Fired clay','Fired clay','Dark slate'))
    decor=Random(round(11331*w))
    if lane and decor.random()<.31:
        roof=decor.choice(('Dark slate','Red brick','Tiles'))
    trim = 'Kelheim' if wall=='Oyster plaster' else 'Oyster plaster'
    rise = min(w*.473,depth*.451,rng.uniform(.936,1.753))
    eave = f.child(z=height)
    f.box(0.,depth*.5,height*.5-.062,w,depth,height+.124,wall)
    f.box(0.,depth*.5,height-.061,w+.072,depth+.093,.147,trim)
    if gable:
        steps = rng.choice((0,0,4,5,6))
        stepped_gable(eave,w,depth,rise,steps,wall,roof)
        if steps and detail:
            bayern(eave.child(0.,-.109,rise*.644),.354,.314)
    else:
        eaves(eave.child(d=depth*.5),w,depth,rise,roof,rng,detail)
        if lane and not detail and decor.random()<.89:
            # On the older houses a single raised gable faces the lane.
            width=min(1.41,w*.36)
            g=eave.child(0.,-.043)
            g.prism([(-width*.5,-.041),(width*.5,-.041),(width*.5,.299),
                     (.0,.886),(-width*.5,.299)],0.,1.196,wall)
            hood(g.child(0.,-.022,.292),width+.073,.604,trim)
            for x in (-.183,.183):
                panel(g,x,-.012,.218,.243,.312,trim)
                panel(g,x,-.023,.218,.148,.211,pane(decor))
    count = max(3,round(w/.749))
    step = w/count
    floor = height/floors
    if detail:
        f.box(0.,depth*.5,floor,w+.092,depth+.076,.101,trim)
        for s in (-1,1):
            f.box(s*(w*.5-.086),-.024,.488*height,.147,.077,height*.958,trim)
    for j in range(1 if shop else 0,floors):
        z = (j+.478)*floor
        for i in range(count):
            x = step*(i+.5-.5*count)
            glass = pane(rng)
            u, h = min(.412*step,.398*floor), .563*floor
            if detail or lane:
                panel(f,x,-.009,z,u+.095,h+.099,trim)
            panel(f,x,-.016,z,u,h,glass)
            if lane:
                panel(f,x,-.028,z-h*.597,u+.157,.046,'Carved limestone')
                panel(f,x,-.03,z+h*.126,u,.028,trim)
                if j==floors-1 and i%2==1 and decor.random()<.57:
                    flowerbox(f.child(x,-.063,z-h*.52),u+.121,decor)
            if detail==1 and (j==1 or int(w*811)%3==1):
                for sign in (-1,1):
                    panel(f,x+sign*(u*.733+.056),-.026,z,.358*u,h,'Shutters')
                panel(f,x,-.024,z,.031,h,trim)
            if detail>1:
                f.box(x,-.031,z,.026,.037,h,trim)
                f.box(x,-.031,z+h*.16,u,.036,.024,trim)
                f.box(x,-.055,z-h*.51,u+.127,.114,.053,trim)
                if i%2==j%2 and j==1:
                    flowerbox(f.child(x,-.063,z-h*.5),u+.105,rng)
    if shop:
        bays = max(2,int(w/1.108))
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            arch(f.child(x),w*.731/bays,floor*.598,floor*.31,.073,trim,pane(rng,True),n=6,
                 pointed=False)
            f.box(x,-.048,floor*.373,.035,.077,floor*.742,'Bronze work')
        awning(f.child(0.,-.051,floor+.011),w*.862,
               rng.choice(('Velvet','Sky blue','Chequer','Ochre')),rng.uniform(.53,.936))
        if in_view(f):
            f.light('Tavern', (0.,-.631,.517),5.413,.334,'ffd08e')
    if watch:
        face = f.child(w*.5*watch,depth*.5,turn=watch*90.)
        n = max(3,round(depth/.809))
        for i in range(n):
            x = ((i+.5)/n-.5)*depth
            for j in range(floors):
                z = (j+.462)*floor
                if detail:
                    panel(face,x,-.009,z,.397,.651*floor,trim)
                panel(face,x,-.016,z,.298,.532*floor,pane(rng))
                if lane:
                    panel(face,x,-.037,z,.027,.536*floor,trim)
                    panel(face,x,-.038,z+.089,.296,.028,trim)
                    if j==2 and i%2==0:
                        flowerbox(face.child(x,-.061,z-.29*floor),.431,decor)


def merchants():
    """Weinstraße, the shops on the west side, and shops east of the old gate."""
    rng = Random(1741)
    for name,x,d,yaw,widths in (
            ('Weinstraße',-12.174,-5.713,67.71,(3.42,4.254,3.328,4.311)),
            ('Marienplatz • west',-22.393,-8.667,27.371,(3.621,4.218,3.581)),
            ('Marienplatz • north',-20.257,1.784,12.418,(3.492,3.631,3.102)),
            ('Marienplatz • east',16.371,4.817,-3.573,(4.271,3.33,4.234,3.108)),
            ('Tal',28.263,-8.267,11.376,(4.737,3.648,3.512,4.357))):
        row = ground.child(x,d,turn=yaw,name=name)
        u = -.5*sum(widths)
        for i,w in enumerate(widths):
            h = rng.uniform(3.39,4.187)
            face = row.child(u+w*.5,rng.uniform(-.047,.197))
            house(face,w,3.967,h,rng,detail=2,gable=i%3 in (0,1),shop=True,
                  watch=-1 if not i else (1 if i==len(widths)-1 else 0))
            u += w+.062


def paver(f, x, d, w, depth, z, mat):
    f.face([(x+a*w*.5,d+b*depth*.5,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def paving():
    rng = Random(1855)
    p = ground.child(name='Marble tiles • Marienplatz')
    for j in range(54):
        d = -16.371+j*.313
        for i in range(54):
            u = (i-26.5)*.544+(.136 if j%2 else -.136)
            tone = rng.choice(('Quarried stone','Setts I','Setts II','Setts II','Setts III'))
            paver(p,u,d,.534,.304,.001,tone)
    for j in range(5):
        d = -2.183-j*3.316
        paver(p,0.,d,29.771,.156,.006,'Stone sett')
        paver(p,0.,d-.134,29.771,.059,.008,'Cross band')
        paver(p,0.,d+.134,29.771,.059,.008,'Cross band')
    for i in range(-4,5):
        x = -1.372+3.114*i
        paver(p,x,-7.843,.084,17.072,.011,'Stone sett')
        for s in (-1,1):
            paver(p,x+.133*s,-7.843,.097,17.085,.012,'Stone sett')
        for j in range(5):
            d = -2.183-j*3.316
            paver(p,x,d,.453,.455,.014,'Cross band')
            paver(p.child(x,d,.016,45.),0.,0.,.223,.223,0.,'Stone sett')
    for x,d,r in ((-4.161,-6.157,2.076),(5.437,-4.393,1.276)):
        stone = p.child(x,d,.018)
        for i in range(48):
            a, b = i*pi/24., (i+1)*pi/24.
            for inner,outer,tone in ((.0,.697,'Setts II'),(.697,.752,'Stone sett'),
                                     (.752,.909,'Setts I' if i%2 else 'Cross band'),
                                     (.909,.957,'Stone sett'),(.957,1.,'Cross band')):
                if inner==0.:
                    stone.face([(0.,0.,0.),radial(outer*r,a),radial(outer*r,b)],tone)
                else:
                    stone.face([radial(q*r,t) for q,t in ((inner,a),(outer,a),(outer,b),(inner,b))],tone)
        for i in range(16):
            a = i*pi/8.
            stone.face([radial(.329*r,a-pi/16,.002),radial(.69*r,a,.002),
                        radial(.329*r,a+pi/16,.002)],'Stone sett')


def fish_fountain():
    """The bronze fish and small still pool on the east side of the square."""
    f = ground.child(5.437,-4.393,.018,name='Fischbrunnen')
    profile(f,[(0.,1.106),(.079,1.106),(.128,.987),(.271,1.017),
               (.312,1.064),(.376,1.064),(.387,.917),(.298,.917)],'Granite',24)
    profile(f,[(.311,.922),(.321,.922)],'Fountain enamel',24,closed=True)
    profile(f,[(.301,.417),(.361,.413),(.426,.286),(.877,.216),(.976,.29),
               (1.041,.326),(1.093,.282)],'Bronze work',10)
    for i in range(4):
        face = spoke(f,.223,i*pi/2,.686)
        face.lump(0.,-.017,.0,.117,.123,.116,'Patina')
        face.tube((0.,-.051,.016),(0.,-.189,.016),.041,'Gilt',n=6)
        face.line([(0.,-.187-.31*t,.017-.376*t*t) for t in (0.,.29,.586,.822,1.)],
                  .011,'Fountain spray',n=4)
    f.lump(.0,0.,1.267,.288,.097,.128,'Patina')
    for s in (-1,1):
        f.tube((.235,.0,1.267),(.428,.0,1.271+.147*s),.021,'Coppersmith',.074,n=5)
        f.lump(-.197,.079*s,1.298,.022,.013,.019,'Gilt')
    f.light('Basin glow', (.381,-.324,.461),1.627,.244,'9cd9e3')


def lanterne(f, h, arms=False, shine=True):
    profile(f,[(0.,.079),(.083,.083),(.126,.052),(.233,.048),
               (.272,.027),(h,.021)],'Bronze work',7)
    for i in ((-1,0,1) if arms else (0,)):
        z = h-.17*abs(i)
        if i:
            f.line([(0.,0.,h-.291),(i*.152,0.,h-.263),(i*.174,0.,z)],.018,'Bronze work',n=5)
        shade = f.child(i*.174,0.,z)
        shade.tube((0.,0.,0.),(0.,0.,.057),.034,'Gilt',.066,n=6)
        shade.lump(0.,0.,.118,.079,.079,.103,'Lamp glass')
        shade.tube((0.,0.,.194),(0.,0.,.269),.069,'Bronze work',.013,n=6)
    if shine:
        f.light('Marienplatz lanterns',(0.,0.,h-.061),8.391 if arms else 4.244,.281,'ffbf72')


def seats(f, rng, awn):
    if awn:
        f.tube((0.,0.,0.),(0.,0.,.791),.016,'Chestnut wood',n=5)
        for j in range(10):
            a,b = j*pi/5.,(j+1)*pi/5.
            mat = awn if j%2 else 'Ivory'
            f.face([(0.,0.,.773),radial(.581,a,.602),radial(.581,b,.602)],mat)
            f.face([radial(.581,a,.602),radial(.581,a,.553),radial(.581,b,.553),
                    radial(.581,b,.602)],mat)
        f.lump(0.,0.,.788,.032,.032,.032,'Gilt',n=5,bands=2)
    f.tube((0.,0.,0.),(0.,0.,.181),.039,'Bronze work',n=5)
    f.tube((0.,0.,.174),(0.,0.,.203),.224,'Chestnut wood',n=9)
    f.tube((.064,.082,.205),(.064,.082,.269),.019,'Ivory',n=5)
    for i in range(3):
        chair = spoke(f,.284,i*2*pi/3+rng.uniform(-.174,.179))
        chair.box(0.,0.,.123,.151,.164,.044,'Chestnut wood')
        chair.box(0.,0.,.066,.089,.113,.121,'Bronze work')
        chair.box(0.,-.077,.189,.149,.024,.161,'Chestnut wood')


def stall(f, shade, rng):
    # Painted produce stand with a pitched wooden roof and scalloped canvas.
    f.box(0.,0.,.193,1.833,.797,.359,'Chestnut wood')
    for s in (-1,1):
        for t in (-1,1):
            f.box(.903*s,.352*t,.483,.068,.074,.97,'Oak')
    f.box(0.,-.416,.351,1.974,.342,.083,'Clove plaster')
    for i in range(5):
        x = (i-2)*.349
        f.box(x,-.416,.417,.318,.289,.092,'Chestnut wood')
        fruit = rng.choice(('Ochre','Velvet','Chequer','Rose pink','Geranium'))
        for j in range(7):
            f.lump(x+rng.uniform(-.121,.121),-.41+rng.uniform(-.117,.117),.489,
                   .047,.046,.061,fruit,rng,n=5,bands=2)
    f.box(0.,0.,.96,1.997,.977,.141,'Oak')
    hip(f.child(z=1.017),2.166,1.131,.335,'Tiles',.243)
    awning(f.child(0.,-.473,1.041),2.038,shade,.496)
    for x in (-.744,.744):
        f.lump(x,-.487,.727,.068,.063,.081,'Lamp glass',n=6)
    f.light('Market lamps',(0.,-.748,.679),4.383,.229,'ffb55e')


def visitor(f, rng, child=False):
    h = rng.uniform(.217,.291)*(.732 if child else 1.)
    coat = rng.choice(('Navy','Ivory','Velvet','Chestnut wood','Enamel','Ochre',
                       'Sky blue','Lapis','Wool','Sage plaster','Enamel','Ivory'))
    hair = rng.choice(('Enamel','Gilt','Wool','Oak'))
    gait = rng.uniform(-.116,.107)
    for side in (-1,1):
        f.tube((side*.083*h,side*gait*h,.022),(side*.071*h,0.,.457*h),.06*h,'Navy',n=4)
        f.tube((side*.132*h,0.,.674*h),(side*.167*h,-side*gait*h,.429*h),.046*h,coat,n=4)
    f.tube((0.,0.,.343*h),(0.,0.,.759*h),.164*h,coat,.129*h,n=5)
    f.lump(0.,0.,.854*h,.123*h,.12*h,.139*h,'Carnation',n=5,bands=2)
    f.tube((0.,0.,.869*h),(0.,0.,h),.126*h,hair,.056*h,n=5)


def morning_market():
    rng = Random(1832)
    plaza = ground.child(z=.021,name='Marienplatz • stalls')
    for i in range(5):
        stall(plaza.child(2.714+i*2.277,-13.731+.074*i*i,turn=3.05+i*2.637),
              ('Velvet','Chequer','Ochre','Velvet','Sky blue')[i],rng)
    for i in range(4):
        stall(plaza.child(-15.82+i*2.213,-14.38-.367*i,turn=-9.41),
              ('Velvet','Chequer','Sky blue','Velvet')[i],rng)
    for i in range(4):
        for j in range(2):
            seats(plaza.child(-9.447-i*.602-j*1.159,-3.537-i*1.366+j*.599,turn=17.4),
                  rng,'Ivory' if j==0 else 'Ochre')
    for i in range(5):
        seats(plaza.child(-4.872+i*1.29,-11.931,turn=24.771),rng,'Velvet' if i%2 else 'Ivory')
    for x,d in ((-9.657,-2.341),(-5.756,-2.323),(-1.799,-2.381),
                (2.197,-2.367),(7.571,-2.533),(-7.428,-7.638),
                (-7.731,-10.879),(-.517,-10.628),(7.912,-8.316)):
        lanterne(plaza.child(x,d,name='Marienplatz • ironwork'),.837,d<-6.)
    for i in range(10):
        lanterne(plaza.child(2.471*i-12.,-16.129,name='Marienplatz • ironwork'),.731,
                 shine=i%3==0)
    crowd = plaza.child(name='Marienplatz • pedestrians')
    for i in range(123):
        x,d = rng.uniform(-9.11,10.308),rng.uniform(-11.411,-1.372)
        if ((x+4.161)**2+(d+6.157)**2<1.687 or (x-5.437)**2+(d+4.393)**2<2.052
                or x<-8.344 and d>-9. or abs(x)<1.54 and d>-1.917):
            continue
        direction = rng.uniform(-170.,165.)
        n = rng.choice((1,1,1,2,2,3))
        for k in range(n):
            visitor(crowd.child(x+k*.164,d+rng.uniform(-.084,.081),turn=direction),
                    rng,child=k==2)
    for i in range(37):
        x,d = rng.uniform(-15.,13.),rng.uniform(-19.337,-14.497)
        visitor(crowd.child(x,d,turn=rng.uniform(0.,359.)),rng)


def chestnut(f, h, radius, rng, detail=1, far=False):
    crown = f.child(name='Valley • chestnuts' if far else 'Crown clusters • horse chestnuts')
    trunk = f if detail else crown
    dx, dy = rng.uniform(-.076,.063), rng.uniform(-.041,.073)
    trunk.tube((0.,0.,-.073),(dx,dy,.536*h),h*.027,'Oak',h*.014,n=6)
    summer = rng.choice((0,0,1,1,2))
    azimuth = rng.uniform(0.,2.*pi)
    clusters = (5,8,12)[detail]
    for k in range(clusters):
        angle0 = azimuth+2.404*k
        t = (k+.5)/clusters
        spread = radius*rng.uniform(.557,.871)*(1.-.733*t)
        x, y = dx+spread*cos(angle0),dy+spread*sin(angle0)
        z = (.479+.432*t)*h+rng.uniform(-.037,.066)
        r = radius*rng.uniform(.486,.742)*(1.-.169*t)
        if detail and t<.517:
            crown.tube((dx*.67,dy*.67,.398*h),(x,y,z),h*.017,'Oak',.006*h,n=5)
        index = min(6,summer+int(2.617*t)+rng.choice((0,1,2)))
        crown.lump(x,y,z,r,r*.914,r*1.126,'Chestnut leaf %d'%index,rng,
                   n=7,bands=4 if detail!=1 else 3)
        for j in range((0,11,31)[detail]):
            a,b = rng.uniform(-pi,pi),rng.uniform(-1.113,1.209)
            edge = x+r*cos(a)*cos(b),y+r*sin(a)*cos(b),z+r*1.112*sin(b)
            light = max(0,min(6,index+rng.choice((-1,0,0,1,2))))
            leaf(crown,edge,.334*r,.169*r,a+.339,rng.uniform(-.233,.151)*r,
                 'Chestnut leaf %d'%light)


def gardens():
    rng = Random(1887)
    trunks = ground.child(name='Marienplatz • bark')
    for x,d,h,r in (
            (-10.286,-1.897,2.593,1.161),(-9.736,-3.149,1.994,.874),
            (-9.257,-8.937,2.457,1.024),(-6.119,-13.714,2.084,.893),
            (-4.536,-14.986,1.529,.754),(-14.624,-12.732,2.563,1.041),
            (9.434,-2.745,2.441,1.016),(9.216,-8.519,2.237,1.027),
            (8.063,-9.866,1.813,.809),(7.267,-15.317,2.314,1.051),
            (11.719,-15.678,2.826,1.231),(13.287,-14.537,2.112,.893),
            (-17.523,-12.111,2.516,1.127),(-20.371,-9.542,2.412,1.019),
            (-23.231,-10.342,1.897,.83),(17.816,-10.309,2.718,1.06),
            (18.316,-11.931,2.145,.971),(19.241,-1.914,2.626,1.173)):
        base = trunks.child(x,d)
        chestnut(base,h,r,rng,2)
        profile(base,[(.0,.284),(.106,.338),(.172,.369),(.199,.349),(.192,.269)],
                'Granite',10)
        base.tube((0.,0.,.129),(0.,0.,.181),.321,'Leaves',n=8)
        for i in range(12):
            p = spoke(base,.213,i*pi/6,.196)
            p.lump(0.,0.,0.,.039,.057,.068,rng.choice(('Geranium','Leaves','Rose pink')),
                   rng,n=5,bands=2)


def mansard(f, width, depth, height, rng, twin):
    """A raised pavilion on the corner of a courtyard."""
    f.box(0.,0.,height*.5,width,depth,height,'Painted lime')
    for z in (.216,1.171,height-.077):
        f.box(0.,0.,z,width+.143,depth+.142,.144,'Oyster plaster')
    for i in (0,1,3):
        face = spoke(f,(width if i else depth)*.5,i*pi/2)
        span = width if i==0 else depth
        for j in range(4):
            bay = face.child(span*(j-1.5)*.249)
            arcade(bay,.576,rng)
            for k in range(3):
                window = bay.child(z=1.407+k*(height-1.41)/3.)
                arch(window,.376,.389,.244,.056,'Oyster plaster',pane(rng),n=4,pointed=False)
                mullions(window,.343,.516)
    top = f.child(z=height)
    hip(top,width+.199,depth+.164,1.363,'Tiles')
    if not twin:
        peak = top.child(0.,-depth*.359)
        peak.prism([(-1.026,0.),(1.026,0.),(.573,.922),(.0,1.373),(-.573,.922)],
                   -.717,1.222,'Painted lime')
        hood(peak.child(0.,-.751),2.187,1.422,'Oyster plaster')
        clock(peak.child(0.,-.723,.519),.361,False)
        return
    for s in (-1,1):
        p = top.child(s*(width*.5-.382),-depth*.5+.364)
        profile(p,[(-.132,.553),(.287,.548),(.368,.611),(.452,.561),(1.123,.552)],
                'Oyster plaster',8,pi/8.)
        for i in range(8):
            face = spoke(p,.514,i*pi/4.,.517)
            arch(face,.23,.301,.117,.05,'Kelheim',pane(rng),n=4,pointed=False)
        profile(p,[(1.077,.657),(1.191,.618),(1.662,.192),(1.796,.217),(1.929,.142),
                   (2.361,.011)],'Patina',8,pi/8.)
        p.lump(0.,0.,2.381,.049,.047,.054,'Gilt')
    for j in (-1,0,1):
        dormer(top.child(j*.674,-depth*.5+.397,.271),.414)


def corner_shops():
    """The little triangular block west of the awnings."""
    rng = Random(1817)
    for x,d,yaw,widths in (
            (-27.233,-14.097,-11.62,(3.957,3.611,4.256,3.839)),
            (-26.177,-22.958,12.836,(4.379,4.313,3.413,4.37,3.761)),
            (-31.629,-4.738,14.317,(4.019,3.953)),
            (28.253,-6.819,22.917,(3.417,4.221,4.028))):
        row = Frame('Hackenviertel • gables',x,d,.0,yaw)
        offset = -.5*sum(widths)
        for j,w in enumerate(widths):
            face = row.child(offset+w*.5)
            house(face,w,3.679,rng.uniform(3.016,3.774),rng,detail=1,
                  gable=j%2==1,watch=1 if j==len(widths)-1 else 0,shop=j%2==0)
            offset += w+.112
    for x,d in ((-18.52,-12.993),(-17.821,-14.632),(-17.324,-17.76),
                (-20.529,-17.597),(-24.259,-6.776),(-29.923,-15.133)):
        chestnut(Frame('Hackenviertel • trees',x,d),rng.uniform(2.237,3.384),1.126,rng)
    for x,d in ((-17.623,-11.771),(-19.163,-16.771),(-14.317,-17.696)):
        lanterne(Frame('Hackenviertel • metalwork',x,d),.899,True)


def carriageway(street):
    """Staggered grey granite courses give way to paving stones at the square."""
    rng = Random(1234)
    for row in range(186):
        d = 4.774-row*.338
        for k in range(8):
            x = (k-3.5)*.549+.138*(-1 if row%2 else 1)
            paver(street,x,d,.541,.331,.005,
                  rng.choice(('Quarried stone','Setts III','Setts I','Setts II')))
        if row%20!=6:
            continue
        for side in (-1,1):
            paver(street,0.,d+.159*side,4.65,.113,.008,'Stone sett')
        for k in range(-5,6):
            stone = street.child(k*.401,d,.014,45.)
            paver(stone,0.,0.,.197,.197,0.,'Cross band')
    for side in (-1,1):
        paver(street,side*2.199,-26.634,.162,63.104,.009,'Setts III')
        paver(street,side*2.341,-26.634,.097,63.104,.012,'Stone sett')
    for j in range(36):
        v = 1.114-j*1.677
        x = 2.001 if j%2 else -1.984
        lanterne(street.child(x,v,.017,name='Sendling • metalwork'),.693,
                 shine=j%3==1 and j<14)


def alleys():
    """Stepped gables facing small courts along the lane from the market."""
    green = Random(1570)
    rng = Random(1827)
    base = Frame('Sendling • houses',-2.651,-22.278,0.,11.963)
    street = base.child(name='Marble tiles • Sendling')
    carriageway(street)
    plots=[]
    trees=[]
    for row in range(9):
        d = -5.479-row*6.635
        w0 = 2.497+.718*cos(.811*row)
        for side in (-1,1):
            x = w0
            limit = (35.381 if row<6 else 23.161) if side<0 else (31.87 if row<5 else 16.818)
            for i in range(10):
                if x>limit:
                    break
                w = rng.uniform(3.281,5.031)
                depth = rng.uniform(3.617,4.567)
                height = rng.uniform(2.469,3.514)
                u = (x+w*.5)*side
                v = d+rng.uniform(-.344,.251)
                if row==0 and side>0:
                    height -= .674
                    v -= .562
                tilt=rng.uniform(-2.18,2.32)
                house0 = base.child(u,v,turn=tilt)
                plots.append((u,v,w*.5,depth,cos(radians(tilt)),sin(radians(tilt))))
                detail = 1 if rng.random()<.581 else 0
                if i==0 and (row,side) in ((2,-1),(4,1)):
                    mansard(house0.child(d=depth*.5),w,depth,height+.649,rng,row==2)
                else:
                    house(house0,w,depth,height,rng,floors=rng.choice((3,4)),
                          detail=detail,gable=rng.random()<.298,watch=-side if i==0 else 0,
                          lane=abs(u)<14. and row<7)
                if i==0:
                    edge = base.child(side*(w0-.286),v+.28,name='Sendling • metalwork')
                    lanterne(edge,.833,shine=row<4)
                if i==0 or rng.random()<.277:
                    trees.append((u,v-1.064,green.uniform(2.124,3.488),1.074))
                gap = rng.uniform(.173,.414)
                if (i+row)%3==0:
                    gap += rng.uniform(1.579,2.836)
                    trees.append((side*(x+w+gap*.5),v+2.43,green.uniform(2.557,4.078),1.213))
                x += w+gap
        if row%2:
            for s in (-1,1):
                trees.append((s*(w0*.603),d+2.442,green.uniform(1.752,2.798),.947))
    # Sample the actual gaps in the rotated row houses. Keep the broadest
    # chestnuts in courts and trim the trees on the narrow pavements.
    def room(x,d):
        space=9.
        for a,b,w,depth,c,s in plots:
            if abs(a-x)>5. or abs(b-d)>7.:
                continue
            u=(x-a)*c+(d-b)*s
            v=(d-b)*c-(x-a)*s
            space=min(space,max(.0,abs(u)-w-.146)**2+
                      max(.0,abs(v-depth*.5)-depth*.5-.146)**2)
        return sqrt(space)
    for x,d,h,limit in trees:
        spots=((x+dx,d+dy) for dx,dy in ((0.,0.),(.32,0.),(-.32,0.),(0.,.27),(0.,-.27)))
        a,b=max(spots,key=lambda p:room(*p)-.17*(abs(x-p[0])+abs(d-p[1])))
        radius=min(limit,.679*room(a,b))
        if radius>.378:
            chestnut(base.child(a,b,name='Sendling • bark'),h,radius,green)
    for i in range(71):
        x = rng.uniform(-1.19,1.19)
        d = rng.uniform(-42.31,3.717)
        visitor(base.child(x,d,turn=rng.uniform(0.,359.),name='Sendling • visitors'),rng)


def terrain():
    grid_mesh('Road bed',8,87,lambda i,j: xyz((i-4)*16.,j-78.,grade(j-78.)),'Cobbles')
    ground.box(0.,-7.839,-.062,29.921,17.72,.118,'Quarried stone')
    paving()


group('10  •  Marienplatz')
terrain()
rathausturm()
hall_wing(-1,7)
hall_wing(1,6)
back_courts()
mariensaeule()
fish_fountain()
morning_market()
altes_rathaus()
merchants()
group('11  •  Dom')
frauenkirche()
group('12  •  Blick nach Norden')
nordblick()
group('13  •  Chestnuts and courtyards')
gardens()
corner_shops()
alleys()
finish()
