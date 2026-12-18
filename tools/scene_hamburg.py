"""Hamburg • Looking up the two canals from Poggenmühlenbrücke.

Wandrahmsfleet and Holländischbrookfleet split around a brick peninsula.
Coordinates are screen-right, up-canal, elevation, in metres. The restaurant
and its window bays share a slight turn away from the main warehouse rows.
"""
from math import atan2, hypot, radians
from random import Random
from hillside import aim_camera, color, foliage, key, moments

incline=9.1
distance=243
eye=xyz(0,-distance*cos(radians(incline)),6.78+distance*sin(radians(incline)))
aim_camera(eye,incline)
grade=1.89
turn=radians(-9.4)
origin=(.481,5.007)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def inn(u,v,z):
    return xyz(*move(*origin,turn,u,v),z)


def panel(p,shape,y,depth,m,side=False):
    """Extrude a profile along the depth axis, or across the building."""
    n=len(shape)
    if (sum(x*shape[(i+1)%n][1]-z*shape[(i+1)%n][0] for i,(x,z) in enumerate(shape))<0)!=side:
        shape=shape[::-1]
    vs=[(d,x,z) if side else (x,d,z) for d in (y-depth/2,y+depth/2) for x,z in shape]
    fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    p.add(vs,fs+[(i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n)],m)


def bar(p,x,z,X,Z,y,w,t,m,side=False):
    k=.5*w/hypot(X-x,Z-z)
    a,b=k*(Z-z),k*(x-X)
    panel(p,[(x+a,z+b),(X+a,Z+b),(X-a,Z-b),(x-a,z-b)],y,t,m,side)


def cap(p,x,y,z,w,d,h,top,depth,m):
    vs=[(x+a*u/2,y+b*v/2,H) for u,v,H in [(w,d,z),(top,depth,z+h)] for b in (-1,1) for a in (-1,1)]
    p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)


def column8(p,x,d,z,r,h,R,m,n=8):
    # Rotate one half-segment to present a flat face to the clock.
    vs=[(x+k*sin((2*i+1)*pi/n),d-k*cos((2*i+1)*pi/n),v) for k,v in ((r,z),(R,z+h)) for i in range(n)]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    p.add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,n*2))],m)


def brick(name,light,shade,stone=False):
    return city_bond(surface(name,light,.693,texture=(shade,(2.1,2.74,1.138),.013)),stone)


group('09  •  Speicherstadt')
brick('Kontor','b57350','874631')
brick('Teekontor','bf7548','944c36')
brick('Klinker','ad472c','78321f')
brick('Rust','974834','793021')
brick('Bordeaux','923c2e','6c271c')
brick('Docks','c16138','92452a')
brick('Wet red brick','723c30','401f1c')
brick('Quay wall','a57d63','754735',True)
brick('Sandstone','d9bb93','af916c',True)
brick('Soot','563631','412623')
surface('Waterline','4e4b3e',texture=('232523',(6,3,.718),.043))
surface('Sandstone trim','efcc99',texture=('c5a278',(3,2,7),.019))
surface('Glazed brick','296052',.231,.251,('174539',(3,3,5),.007))
surface('Turquoise','65ad91',.441,.377,('457b69',(3,4,1),.012))
surface('Oxidised copper','498671',.437,.398,('2c6256',(3,4,1.31),.008))
surface('Green flashing','224940',.341,.373,('162e29',(2,3,1),.004))
surface('Graphite','444958',.491,.289,('222632',(2,3,6),.014))
surface('Grey slate','626270',.48,.211,('333541',(1,4,6),.016))
surface('Ironwork','283534',.316,.584,('151e24',(2,2,2),.012))
surface('Wrought iron','55645e',.457,.364,('2f4242',(1,1,2),.013))
surface('Girder face','8c9684',.465,.326,('535a52',(2,3,6),.018))
surface('Lead','63534b',.436,.423,('372b2d',(4,4,4),.017))
surface('Gold leaf','ebae52',.26,.724)
surface('Cast shadow','1f1a1e')
surface('Chalk trim','fff0d6',.583,texture=('e1ccaa',(3,4,7),.015))
surface('Oiled oak','8f5736',.54,texture=('532c20',(6,8,.527),.014))
surface('Fender','453331',.662,texture=('201b19',(6,5,.642),.021))
surface('Gas mantle','ffd996',.197,glow=8.1)
surface('Restaurant','ffbc5b',.239,.251,('af5a25',(3.81,2,.91),.002),2.777)
surface('Pantry','ffc979',.22,.211,('de8f53',(4,2,1.52),.002),1.751)
surface('Ember','c86625',.264,.393,('72321a',(4,3,.92),.001),1.257)
surface('Loft glass','455364',.217,.492,('263041',(4,5,1),.001))
surface('Empty window','354d52',.184,.51,('1a2229',(1,3,1),.001))
surface('Clock dial','ffe6a6',.271,.137,glow=1.31)
surface('Canvas','fff4d5',.878,texture=('dec5a4',(3,6,7),.009))
surface('Awning','527762',.788,texture=('284432',(4,2,8),.011))
surface('Setts','b39e8f',.79,texture=('705a4e',(7,9,.917),.025))
surface('Granite edge','dad1bc',.75,texture=('aea694',(3,3,2),.012))
surface('Road','625c5b',.78,texture=('454044',(6,5,.71),.016))
for m in ('Restaurant','Pantry','Ember'):
    tree=material(m).node_tree
    bs=tree.nodes['Principled BSDF']
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])

# A sheltered harbour. Keep long shafts of reflected light in the foreground
# and smaller, slower wrinkles on the two narrow stretches behind the castle.
tree=material('Fjord').node_tree
bs=tree.nodes['Principled BSDF']
tree.nodes['Bump'].inputs['Distance'].default_value=.016
bs.inputs['Roughness'].default_value=.093
bs.inputs['Metallic'].default_value=.657
ramp=bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('142838')
ramp.elements[1].color=color('335664')


def fleet(i,j):
    d=j*.154-128
    x=(i-204)*.251*(1+d/distance)
    shear=.57*sin(.81*x+.59*d)+.97*cos(.45*x-.63*d)
    breeze=.21+.79*min(1,max(0,(-d+6)*.051))
    z=.0131*sin(.747*x+1.816*d+shear)+.007*cos(1.374*x-3.537*d-.377*shear)
    z+=.0041*sin(7.91*d+.788*x+.761*shear)+.002*cos(12.45*d+2.496*x+shear)
    return xyz(x,d,z*breeze)


grid_mesh('Holländischbrookfleet',408,1195,fleet,'Fjord')


def quay(p,shape,level=grade):
    # Continuous watertight retaining wall. The shallow bands meet flush at
    # the corners. Fenders and dressed stone follow the same surveyed edges.
    n=len(shape)
    for z,h,m in [(-.58,.924,'Waterline'),(.343,.392,'Wet red brick'),(.732,level-.837,'Quay wall'),
                  (level-.107,.099,'Granite edge'),(level-.013,.013,'Setts')]:
        vs=[(x,d,t) for t in (z,z+h) for x,d in shape]
        fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        fs.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n+n))])
        p.add(vs,fs,m)


def revet(x,d,u,v,bays,rail=True):
    length=hypot(u-x,v-d)
    p=city_parts()
    p.block(0,0,grade-.043,length+.044,.183,.136,'Granite edge')
    p.block(0,-.014,grade-.23,length,.073,.061,'Sandstone')
    for z in (.761,1.37):
        p.block(0,-.019,z,length,.057,.043,'Wet red brick')
    for i in range(bays):
        k=length*((i+.5)/bays-.5)
        if i%3==1:
            p.block(k+.155,-.072,.634,.123,.163,1.687,'Fender')
        p.block(k,-.072,.761,.148,.183,1.956,'Fender')
        p.block(k,-.076,.022,.16,.201,.72,'Waterline')
        p.block(k,-.077,1.743,.173,.202,.075,'Lead')
        for z in (.566,1.516):
            p.block(k,-.091,z,.188,.211,.058,'Ironwork')
        if i%3==2:
            p.tube((k,0,1.313),(k,-.264,1.313),.046,'Lead',n=6)
            for j in range(8):
                def link(angle):
                    return (k+.106*cos(angle),-.214,1.21+.106*sin(angle))
                p.tube(link(j*pi/4),link((j+1)*pi/4),.021,'Girder face',n=4)
    if rail:
        for z,h in ((.271,.032),(.506,.032),(.713,.063)):
            p.block(0,0,grade+z,length+.028,h,h,'Ironwork')
        for i in range(bays*2+1):
            k=length*(i/(2*bays)-.5)
            p.vertical(k,0,grade,grade+.754,.033,'Ironwork',n=6)
            p.vertical(k,0,grade+.724,grade+.809,.049,'Lead',.024,6)
    p.draw('Mooring wall',(x+u)/2,(d+v)/2,0,atan2(v-d,u-x))


nose=[(-3.629,-5.781),(-3.166,-6.171),(.992,-6.301),(1.392,-5.953),
      (4.287,.317),(4.712,6.821),(4.731,12.953),(4.731,34.916),
      (-4.248,34.916),(-4.248,12.613),(-4.643,2.144),(-4.137,-2.629)]
p=city_parts()
quay(p,nose)
p.draw('Dienerreihe peninsula',0,0,0)
for i in (0,1,2,3,4,9,10,11):
    a,b=nose[i],nose[(i+1)%len(nose)]
    revet(*a,*b,max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.59)),i!=9)

group('10  •  Wasserschloss')


def arch(p,x,y,z,w,h,glass,trim='Chalk trim',detail=1,head=.34):
    """A glazed arch with its own jambs, transom and radial brick voussoirs."""
    r=w/2
    rise=head*w
    t=z+h-rise
    n=9 if detail else 5
    def curve(i,k):
        a=i*pi/n
        return (x+(r+k)*cos(a),t+(rise+k)*sin(a))
    def inset(k,Y,m):
        vs=[(u,Y,v) for u,v in [(x-r-k,z-k),(x+r+k,z-k)]+[curve(i,k) for i in range(n+1)]]
        p.add(vs,[tuple(range(len(vs)))],m)
    inset(.048,y-.018,'Cast shadow')
    inset(.012,y-.036,trim)
    inset(-.037,y-.053,glass)
    if detail:
        for s in (-1,1):
            p.block(x+s*(r+.072),y-.051,(z+t)/2,.094,.143,t-z,'Teekontor')
            p.block(x+s*(r+.065),y-.068,t-.021,.166,.19,.109,'Sandstone trim')
        for i in range(n):
            panel(p,[curve(i,.021),curve(i,.181),curve(i+1,.181),curve(i+1,.021)],
                  y-.079,.133,'Sandstone trim' if i in (0,4,8) else 'Rust' if i%2 else 'Docks')
        p.block(x,y-.076,z-.063,w+.337,.278,.117,'Sandstone trim')
        p.block(x,y-.038,z-.14,w+.231,.112,.049,'Glazed brick')
        for i in (-1,0,1):
            a=i*pi/4
            bar(p,x,t,x+sin(a)*(r-.016),t+cos(a)*(rise-.016),y-.094,.037,.041,trim)
        p.block(x,y-.091,z+(t-z)*.421,w-.051,.031,.033,trim)
    p.block(x,y-.094,t,w,.067,.053,trim)
    p.block(x,y-.086,(z+t)*.5,.053,.053,t-z,trim)


def clockface(p,x,y,z,r):
    for k,s,m in ((.022,1.19,'Sandstone trim'),(.063,1.123,'Ironwork'),
                  (.089,.963,'Gold leaf'),(.113,.871,'Clock dial')):
        p.tube((x,y-k,z),(x,y-k-.029,z),r*s,m,n=24)
    for j in range(12):
        a=pi*j/6
        c,s=cos(a)*r,sin(a)*r
        b=.53 if j%3==0 else .62
        bar(p,x+b*s,z+b*c,x+.812*s,z+.812*c,y-.153,.077*r,.031,'Ironwork')
    for a,l in ((-.812,.52),(1.039,.757)):
        bar(p,x-.106*sin(a)*r,z-.106*cos(a)*r,x+l*sin(a)*r,z+l*cos(a)*r,y-.176,
            .083*r,.033,'Ironwork')
    p.tube((x,y-.149,z),(x,y-.219,z),r*.091,'Gold leaf',n=8)


def dormer(p,x,y,z,lit):
    profile=[(x-.426,z-.31),(x+.426,z-.31),(x+.426,z+.866),(x,z+1.288),(x-.426,z+.866)]
    panel(p,profile,y+.891,1.795,'Graphite')
    for s in (-1,1):
        bar(p,x,z+1.286,x+.513*s,z+.794,y+.876,.108,1.966,'Oxidised copper')
        bar(p,x,z+1.286,x+.513*s,z+.794,y-.112,.062,.067,'Turquoise')
        p.block(x+.345*s,y-.047,z+.441,.074,.123,.839,'Green flashing')
    p.block(x,y-.071,z+.424,.598,.092,.771,'Chalk trim')
    p.block(x,y-.135,z+.424,.481,.06,.673,'Pantry' if lit else 'Loft glass')
    p.block(x,y-.176,z+.424,.038,.035,.693,'Chalk trim')
    p.block(x,y-.172,z+.476,.535,.032,.036,'Chalk trim')
    p.block(x,y-.145,z+.023,.799,.171,.063,'Turquoise')


def clock_turret():
    u,v=2.627,-2.681
    x,d=move(*origin,turn,u,v)
    p=city_parts()
    column8(p,0,0,grade,1.029,.416,.966,'Sandstone')
    column8(p,0,0,2.284,.951,6.575,.951,'Kontor')
    column8(p,0,0,8.816,1.047,1.284,1.047,'Sandstone')
    for z,h,r,m in [(2.29,.143,1.027,'Sandstone trim'),(3.957,.101,1.02,'Glazed brick'),
                    (4.206,.108,1.031,'Sandstone trim'),(6.186,.076,1.006,'Glazed brick'),
                    (6.341,.136,1.022,'Sandstone trim'),(8.436,.094,1.015,'Glazed brick'),
                    (8.61,.174,1.067,'Sandstone trim'),(8.788,.148,1.146,'Oxidised copper'),
                    (9.957,.16,1.136,'Green flashing'),(10.107,.087,1.187,'Turquoise')]:
        column8(p,0,0,z,r,h,r,m)
    for i in range(8):
        a=(i+.5)*pi/4
        u,v=.966*sin(a),-.966*cos(a)
        p.vertical(u,v,2.24,8.52,.046,'Sandstone trim',n=5)
        p.vertical(1.093*u,1.093*v,8.907,10,.068,'Teekontor',n=6)
    for i in (-1,0,1,2):
        f=city_parts()
        for j,z in enumerate((2.563,4.594,6.761)):
            arch(f,0,-.885,z,.435,1.318,
                 'Pantry' if (i+j)%3 else 'Restaurant' if j==1 else 'Loft glass','Oiled oak',0,.474)
            f.block(0,-.913,z-.041,.561,.125,.086,'Sandstone trim')
        if i in (0,2):
            clockface(f,0,-.985,9.462,.359)
        else:
            arch(f,0,-.972,9.043,.347,.773,'Loft glass','Teekontor',0,.336)
        f.draw('Clock bay',x,d,0,turn+i*pi/4)
    # A seamed copper roof and a tiny gilded merchant ship on the vane.
    for z,h,r,R,m in [(10.179,.338,1.252,.923,'Oxidised copper'),
                      (10.509,1.251,.928,.166,'Turquoise'),
                      (11.743,.289,.181,.019,'Green flashing')]:
        column8(p,0,0,z,r,h,R,m)
        for i in range(8):
            a=(i+.5)*pi/4
            p.tube((r*sin(a),r*cos(a),z),(R*sin(a),R*cos(a),z+h),.023,'Green flashing',.014,5)
    p.vertical(0,0,11.99,12.739,.024,'Gold leaf',.011,6)
    p.vertical(0,0,12.052,12.139,.064,'Gold leaf',.104,8)
    p.vertical(0,0,12.139,12.211,.104,'Gold leaf',.033,8)
    panel(p,[(-.28,12.345),(.253,12.345),(.146,12.266),(-.159,12.266)],0,.044,'Gold leaf')
    panel(p,[(0,12.651),(.186,12.389),(0,12.389)],0,.024,'Gold leaf')
    panel(p,[(-.028,12.552),(-.064,12.393),(-.214,12.393)],0,.027,'Gold leaf')
    p.draw('Copper clock turret',x,d,0,turn,.005)


def wasserschloss():
    p=city_parts()
    w,l=6.51,5.436
    front=-l/2
    p.block(0,0,(grade+8.613)/2,w,l,8.613-grade,'Kontor')
    for z,h,over,m in [(2.042,.352,.093,'Sandstone'),(2.38,.121,.135,'Sandstone trim'),
                       (4.082,.057,.055,'Glazed brick'),(4.217,.113,.128,'Sandstone trim'),
                       (4.386,.054,.022,'Glazed brick'),(6.209,.071,.053,'Glazed brick'),
                       (6.358,.111,.104,'Sandstone trim'),(6.593,.061,.074,'Glazed brick'),
                       (8.346,.068,.048,'Glazed brick'),(8.521,.139,.137,'Sandstone trim'),
                       (8.635,.112,.261,'Green flashing')]:
        p.block(0,0,z,w+2*over,l+2*over,h,m)
    for i,x in enumerate((-2.547,-1.379,-.119,1.053)):
        for j,z in enumerate((2.573,4.753,6.782)):
            m=('Pantry','Restaurant','Ember','Loft glass')[(i+2*j+i*j)%4]
            arch(p,x,front,z,.846,1.341,m,'Oiled oak' if j!=2 else 'Chalk trim')
    for x in (-3.163,-.743,1.716):
        p.block(x,front-.069,5.398,.164,.151,5.91,'Teekontor')
        for z in (4.166,6.314,8.36):
            p.block(x,front-.116,z,.285,.229,.151,'Sandstone trim')
        for z in (4.496,6.646):
            p.block(x,front-.143,z,.175,.097,.117,'Glazed brick')
    for s in (-1,1):
        for j in range(3):
            for i in range(4):
                y=(i-1.5)*1.157
                p.block(s*(w/2+.022),y,3.183+2.113*j,.079,.771,1.311,'Sandstone trim')
                p.block(s*(w/2+.067),y,3.197+2.113*j,.057,.616,1.138,
                        'Pantry' if (i+j)%3==1 else 'Loft glass')
                p.block(s*(w/2+.107),y,3.197+2.113*j,.036,.052,1.176,'Oiled oak')
                p.block(s*(w/2+.107),y,3.361+2.113*j,.042,.684,.059,'Oiled oak')
        p.vertical(s*(w/2+.124),front+.116,2.023,8.682,.061,'Green flashing',n=7)
    # A true hipped slate roof with staggered courses and cap flashing.
    W,L,H=7.134,6.015,2.324
    cap(p,0,0,8.682,W,L,H,2.996,.101,'Graphite')
    for j in range(1,14):
        t=j/14
        x=W+(2.996-W)*t
        y=L+(.101-L)*t
        cap(p,0,0,8.68+t*H,x+.048,y+.047,.035,x-.06,y-.061,'Grey slate')
    for a in (-1,1):
        for b in (-1,1):
            p.tube((a*W/2,b*L/2,8.691),(a*1.499,b*.046,11.007),.054,'Green flashing',n=7)
    p.block(0,0,11,3.037,.179,.118,'Green flashing')
    for i,x in enumerate((-1.971,-.498,.944)):
        dormer(p,x,-2.69,8.894,i!=1)
    for x,y in [(-1.096,.471),(.687,.186)]:
        p.block(x,y,10.858,.464,.574,1.633,'Klinker')
        for z,m in ((11.346,'Glazed brick'),(11.617,'Sandstone trim'),(11.722,'Rust')):
            p.block(x,y,z,.536,.618,.096,m)
        p.block(x,y,11.782,.448,.514,.033,'Cast shadow')
    p.draw('Wasserschloss',*origin,0,turn,.006)
    clock_turret()


def tea_house():
    p=city_parts()
    x,v=-.426,-5.681
    p.block(x,-4.181,3.057,4.44,3.002,2.339,'Teekontor')
    panel(p,[(x-2.22,4.199),(x+2.22,4.199),(x,4.987)],-4.181,3.011,'Teekontor')
    for sign in (-1,1):
        bar(p,x,4.991,x+sign*2.386,4.158,-4.137,.142,3.481,'Graphite')
        bar(p,x,5.03,x+sign*2.388,4.193,v-.211,.119,.139,'Lead')
        p.vertical(x+sign*2.263,v+.094,1.884,4.189,.05,'Green flashing',n=7)
    for i,y in enumerate((-1.609,-.462,.507,1.583)):
        if i in (1,2):
            p.block(x+y,v-.043,2.837,.945,.095,1.897,'Oiled oak')
            p.block(x+y,v-.101,2.994,.76,.027,1.367,'Restaurant')
            p.block(x+y,v-.137,2.994,.057,.044,1.464,'Oiled oak')
            for z in (2.703,3.232,3.659):
                p.block(x+y,v-.141,z,.811,.044,.046,'Oiled oak')
            p.block(x+y,v-.141,2.103,.783,.079,.278,'Lead')
        else:
            arch(p,x+y,v,2.407,.768,1.292,'Pantry','Oiled oak',1,.139)
    for xx in (-1.047,0,1.047):
        p.block(x+xx,v-.042,4.219,.741,.078,.348,'Oiled oak')
        p.block(x+xx,v-.089,4.219,.617,.042,.238,'Pantry')
        p.block(x+xx,v-.119,4.219,.058,.024,.266,'Oiled oak')
    p.block(x,v-.116,3.936,4.467,.262,.086,'Glazed brick')
    p.block(x,v-.179,3.845,2.158,.536,.099,'Awning')
    p.draw('Teekontor',*origin,0,turn,.009)
    lamp('Tea room lantern',inn(x,v-.52,3.433),21,.74,'ffae47')
    for u in (-2.64,.57,2.652):
        lamp('Amber uplight',inn(u,-4.91,3.129),77,1.337,'ffc674',inn(u,-2.68,6.552))
    lamp('Copper wash',inn(4.76,-5.2,7.384),82,1.94,'ffcd83',inn(2.81,-2.69,9.63))


wasserschloss()
tea_house()

group('11  •  Two fleets')
# Both canals open out into the lower basin. The returned façades and their
# loading bays share actual corners with their quays and the bridge abutments.
banks={-1:[(-13.28,-10.13),(-10.22,8.57),(-10.18,12.321),(-9.256,23.89),(-9.213,37.238)],
        1:[(12.68,-7.61),(10.31,9.37),(10.31,13.22),(9.447,23.23),(9.573,37.351)]}
for s,line in banks.items():
    face=[(s*x,d) for x,d in [(62,-21.196),(38,-15.093),(33.464,-13.78),
          (30.664,-13.714),(24.214,-12.73),(23.164,-8.961 if s<0 else -6.572)]]
    pts=face+line+[(s*62,37.45)]
    p=city_parts()
    quay(p,pts if s<0 else pts[::-1])
    p.draw('Warehouse wharf',0,0,0)
    for a,b in zip(pts,pts[1:]):
        if a==line[-1]:
            continue
        n=round(hypot(b[0]-a[0],b[1]-a[1])/1.617)
        revet(*(a+b if s<0 else b+a),max(1,n),a in face[:4])
p=city_parts()
p.block(0,43.403,.661,133.22,17.041,2.431,'Wet red brick')
p.block(0,43.422,1.827,133.16,17.113,.147,'Road')
p.draw('Road bed',0,0,0)


def lamppost(p,x,d,z,h=2):
    p.vertical(x,d,z,z+h*.21,h*.053,'Ironwork',h*.029,n=7)
    p.vertical(x,d,z+h*.194,z+h*.846,h*.023,'Wrought iron',h*.019,7)
    for k in (.194,.752):
        p.vertical(x,d,z+h*k,z+h*(k+.062),h*.036,'Gold leaf' if k>.5 else 'Lead',h*.031,7)
    p.vertical(x,d,z+h*.791,z+h*.839,h*.093,'Ironwork',h*.069,6)
    p.vertical(x,d,z+h*.833,z+h*.996,h*.061,'Gas mantle',h*.092,6)
    for j in range(6):
        a=pi*j/3
        c,s=cos(a)*h,sin(a)*h
        p.tube((x+c*.064,d+s*.064,z+h*.818),(x+c*.097,d+s*.097,z+h*.999),h*.007,'Lead',n=4)
    p.vertical(x,d,z+h*.99,z+h*1.029,h*.116,'Ironwork',n=6)
    p.vertical(x,d,z+h*1.023,z+h*1.113,h*.113,'Wrought iron',h*.015,6)
    p.vertical(x,d,z+h*1.096,z+h*1.171,h*.014,'Gold leaf',.004,6)


def bridge(x,d,w,deep=False):
    p=city_parts()
    half=1.184 if not deep else .78
    count=12 if not deep else 8
    def arc(i):
        t=i/count
        return (w*(t-.5),grade+.351+w*.241*(4*t*(1-t))**.911)
    p.block(0,0,grade-.052,w+.412,2*half,.197,'Road')
    p.block(0,0,grade-.194,w+.146,2*half+.089,.139,'Ironwork')
    for s in (-1,1):
        v=s*half
        p.block(0,v,grade-.043,w+.211,.206,.346,'Wrought iron')
        p.block(0,v+s*.084,grade+.129,w+.236,.081,.051,'Girder face')
        p.block(0,v+s*.116,grade-.214,w+.123,.077,.069,'Girder face')
        p.block(0,v,grade+.379,w+.137,.061,.046,'Ironwork')
        for i in range(count):
            u,z=arc(i)
            U,Z=arc(i+1)
            bar(p,u,z,U,Z,v,.146,.181,'Wrought iron')
            for k in (-1,1):
                bar(p,u,z+k*.085,U,Z+k*.085,v,.045,.257,'Girder face')
            if i:
                p.block(u,v,(z+grade+.076)*.5,.083,.132,z-grade-.076,'Wrought iron')
                p.block(u,v,grade+.184,.133,.162,.224,'Ironwork')
            if i%2:
                bar(p,u,z-.047,U,grade+.167,v,.061,.128,'Girder face')
            else:
                bar(p,u,grade+.167,U,Z-.047,v,.061,.128,'Girder face')
            if not deep:
                for dz in (grade-.032,z):
                    p.tube((u,v-.126,dz),(u,v+.126,dz),.028,'Lead',n=5)
                p.block(u,v,grade+.052,.045,.099,.057,'Gold leaf')
        # Walkway corners on their own cut-stone bearings, with lamps on
        # the two outer pilasters of the nearest bridge.
        for k in (-1,1):
            u=(w*.5+.074)*k
            p.block(u,v,grade-.177,.466,.473,1.578,'Klinker')
            p.block(u,v,grade+.568,.592,.576,.124,'Sandstone trim')
            p.block(u,v,grade+.698,.457,.469,.163,'Ironwork')
            if s<0 and not deep:
                lamppost(p,u,v,grade+.756,1.647)
                lamp('Bridge lantern',xyz(u+x,d+v-.16,grade+2.084),18,.326,'ffba60')
    for i in range(count):
        a,z=arc(i)
        y,h=arc(i+1)
        p.block((a+y)/2,0,grade-.195,.089,half*1.943,.224,'Ironwork')
    p.draw('Canal truss',x,d,0)
    lamp('Bridge soffit',xyz(x,d-half-.647,1.053),25,.481,'ffb356',xyz(x,d,1.776))
    lamp('Lit bowstring',xyz(x,d-half-2.614,1.538),85 if deep else 187,2.313,
         'ffdb99',xyz(x,d-half,3.243))


for s,mid,d,width in [(-1,-7.249,10.363,5.932),(1,7.498,11.286,5.653)]:
    bridge(mid,d,width)
    bridge(-6.776 if s<0 else 7.061,26.738 if s<0 else 27.42,4.98 if s<0 else 4.807,True)

group('12  •  Brick warehouses')


def cargo_opening(p,x,z,w,h,m,lit):
    p.block(x,-.078,z+h*.478,w,.169,h,'Cast shadow')
    for s in (-1,1):
        a=x+s*w*.226
        p.block(a,-.166,z+h*.469,w*.44,.084,h*.874,m)
        p.block(a,-.222,z+h*.532,w*.326,.043,h*.552,lit)
        for t in (.193,.728):
            p.block(a,-.25,z+h*t,w*.378,.05,.043,'Ironwork')
    p.block(x,-.187,z,w+.22,.44,.087,'Ironwork')
    for s in (-1,1):
        p.block(x+s*.505*w,-.318,z+.242,.049,.052,.536,'Lead')
    for v in (.264,.509):
        p.block(x,-.343,z+v,w*1.055,.057,.043,'Girder face')


def pinnacle(p,x,y,z,r,h,tone,roof):
    p.block(x,y,z+.304*h,r*1.471,r*1.47,h*.648,tone)
    p.block(x,y,z+.604*h,r*1.724,r*1.718,h*.059,'Sandstone trim')
    column8(p,x,y,z+.622*h,r*1.311,.083*h,r*.858,roof)
    column8(p,x,y,z+.686*h,r*.871,h*.41,.019,roof)
    p.vertical(x,y,z+h,z+h*1.22,.023,'Gold leaf',.009,6)


def front_gable(p,x,z,w,h,tone,roof,step):
    # A pulley projects over the freight doors under a small copper hood.
    r=w*.5
    if step:
        profile=[(x-r,z-.34),(x+r,z-.34)]
        for s in (1,-1):
            for j in (range(4) if s==1 else reversed(range(4))):
                u=x+s*r*(1-j*.234)
                a=z+h*(.197+j*.217)
                v=x+s*r*(.766-j*.234)
                profile.extend([(u,a),(v,a)] if s==1 else [(v,a),(u,a)])
                p.block((u+v)*.5,-.119,a+.033,abs(v-u)+.073,.401,.085,'Sandstone trim')
                if s==1 and j==3:
                    profile.append((x,z+h*.966))
        panel(p,profile,-.104,.274,tone)
    else:
        panel(p,[(x-r,z-.23),(x+r,z-.23),(x+r,z+.29),(x,z+h),(x-r,z+.29)],-.104,.246,tone)
        for s in (-1,1):
            bar(p,x,z+h,x+s*(r+.081),z+.206,-.144,.099,.371,'Lead')
    for s in (-1,1):
        pinnacle(p,x+s*(r-.058),-.156,z-.32,.189,1.517,tone,roof)
        p.block(x+s*.308*w,-.236,z+.086,.116,.105,1.349,tone)
    p.block(x,-.264,z+.281,.897,.113,.887,'Cast shadow')
    for side in (-1,1):
        p.block(x+side*.21,-.329,z+.294,.389,.042,.779,'Glazed brick')
        bar(p,x,z+1.339,x+side*.723,z+.792,-.537,.106,.812,roof)
    p.block(x,-.632,z+.897,.109,.877,.146,'Ironwork')
    p.tube((x-.099,-1.073,z+.863),(x+.099,-1.073,z+.863),.087,'Lead',n=7)
    p.vertical(x,-1.073,z-1.552,z+.852,.013,'Ironwork',n=5)


def warehouse_face(x,d,rotation,w,eave,floors,tone,kind,seed,front=True):
    p=city_parts()
    local=Random(seed)
    height=(eave-grade-.423)/floors
    n=max(3,round(w/(2.41 if front and kind==1 else 2.06 if front else 2.349)))
    step=w/n
    roof='Oxidised copper' if kind in (1,3,4) else 'Graphite'
    accent='Docks' if tone!='Docks' else 'Klinker'
    door='Glazed brick' if kind in (0,2,3) else 'Bordeaux'
    for j in range(n+1):
        u=step*(j-n/2)
        p.block(u,-.026,(grade+eave)/2,.167,.246,eave-grade,accent)
        p.block(u,-.169,(grade+eave)*.5,.089,.047,eave-grade-.36,tone)
        if front and j%2==1:
            for k in range(2,floors):
                L=k*height+grade+.174
                for s in (-1,1):
                    bar(p,u-.117,L+.119*s,u+.117,L-.119*s,-.213,.044,.058,'Ironwork')
        if j in (0,n):
            p.block(u,-.117,eave-.066,.313,.28,.546,'Soot')
            if front:
                pinnacle(p,u,-.074,eave-.511,.189,1.664,tone,roof)
        for y in (grade+.291,eave-.341):
            p.block(u,-.106,y,.235,.237,.133,'Sandstone trim')
    for i in range(floors):
        z=grade+.402+i*height
        p.block(0,-.062,z-.128,w,.147,.073,'Soot' if i%2 else 'Glazed brick')
        if i in (0,floors-1):
            p.block(0,-.078,z-.205,w,.184,.067,'Sandstone trim')
        for j in range(n):
            u=step*(j-(n-1)/2)
            bright=local.choice(['Ember','Loft glass','Loft glass','Empty window','smoke','honey'])
            if not front and j%3==i%2 and not seed%2:
                bright='Pantry'
            if j==n//2 and kind!=4:
                cargo_opening(p,u,z-.052,step*.592,height*.878,door,
                              bright if local.random()<.31 else 'Green flashing' if door=='Glazed brick' else 'Rust')
            else:
                twin=(front or kind in (0,2)) and step>1.399
                for offset in (-.216,.216) if twin else (0,):
                    a=u+step*offset
                    glass=local.choice([bright,bright,'Empty window','Loft glass','amber'])
                    size=step*(.303 if twin else .521)
                    sash='Girder face' if kind in (1,3) and i%3!=1 else 'Ironwork'
                    arch(p,a,-.016,z+.075,size,height*.692,glass,sash,0,.314)
                    if front:
                        p.block(a,-.109,z+height*.379,size,.044,.029,sash)
                        if i%3==2:
                            p.block(a,-.11,z+height*.803,size+.151,.076,.044,'Glazed brick')
                    p.block(a,-.119,z+.033,size+.129,.203,.068,'Docks' if i%2 else 'Sandstone trim')
                    if front and i in (0,floors-1):
                        # Relief brickwork above the principal arches.
                        for k in range(5):
                            def corner(t):
                                return a+(size*.5+.061)*cos(t),z+.108+height*.692-size*.314+(size*.314+.042)*sin(t)
                            bar(p,*corner(pi*k/5),*corner(pi*(k+1)/5),-.128,.079,.104,
                                'Sandstone trim' if k==2 else accent)
    for z,r,m in ((eave-.151,.119,accent),(eave-.031,.132,'Soot'),(eave+.046,.057,'Lead')):
        p.block(0,-.086,z,w+.105,.251,r,m)
    if not front and n>=6:
        for x0 in (-w*.34,w*.34):
            front_gable(p,x0,eave,step*1.127,2.067,tone,roof,False)
    if kind!=4:
        g=step*(n//2-(n-1)/2)
        front_gable(p,g,eave,step*(1.353 if kind==2 else 1.203),2.616 if front else 2.117,tone,roof,kind==2)
    if front and kind in (1,2,4):
        for s in (-1,1):
            p.vertical(s*(w/2-.174),-.171,grade+.02,eave,.05,'Lead',n=6)
    p.draw('Speicher • bays',x,d,0,rotation)


def warehouse(x,d,rotation,w,l,eave,floors,tone,kind,bank,seed,both=False):
    # The frontage is centred at the near eave. Side elevations use the
    # same structure, turned through a right angle along the loading berth.
    p=city_parts()
    p.block(0,l/2,(grade+eave)*.5,w,l,eave-grade,tone)
    p.block(0,l/2,grade+.132,w+.043,l+.041,.282,'Wet red brick')
    roof=['Graphite','Grey slate','Graphite','Graphite','Old roof'][kind]
    r=min(2.318,w*.308)*(.889 if kind in (1,4) else 1)
    cap(p,0,l/2,eave,w+.127,l+.198,r,.248,l*.69,roof)
    p.block(0,l/2,eave+r,.301,l*.701,.098,'Lead')
    if kind in (1,3,4):
        for t in (-.284,.258):
            panel(p,[(t*w-.419,eave-.05),(t*w+.419,eave-.05),(t*w,eave+1.57)],.352,.835,'Klinker')
            p.block(t*w,-.103,eave+.413,.326,.061,.57,'Loft glass')
            for s in (-1,1):
                bar(p,t*w,eave+1.55,t*w+s*.49,eave-.046,.294,.089,1.083,'Oxidised copper')
    for s in (-1,1):
        for j in range(1,9):
            y=l*.076+j*l*.085
            p.tube((s*(w*.5+.054),y,eave+.021),(s*.146,l*.156+.687*y,eave+r+.038),
                   .024,'Lead',n=4)
        for y in ((.433*l,) if s*bank>0 else (.271*l,.708*l)):
            u=s*w*.18
            p.block(u,y,eave+r*.753,.4,.504,1.444,'Klinker')
            p.block(u,y,eave+r*.753+.744,.493,.622,.144,'Sandstone')
            for j in (-1,1):
                p.vertical(u,y+j*.117,eave+r*.753+.768,eave+r*.753+.983,.087,'Soot',n=6)
    if kind in (0,1,2,3):
        # A projecting octagonal stair turret turns the nearest corner.
        u=-bank*(w/2-.086)
        v=.359
        column8(p,u,v,grade,.482,eave-grade+.464,.482,tone)
        for j in range(floors):
            top=eave+.311-(eave-grade-.386)*j/floors
            column8(p,u,v,top,.507,.129,.507,'Sandstone trim' if j%2==0 else 'Glazed brick')
            p.block(u,v-.464,top-.798,.176,.063,.711,'Ember' if j%2 else 'Loft glass')
        column8(p,u,v,eave+.446,.762,.236,.508,'Green flashing')
        column8(p,u,v,eave+.679,.529,1.562,.041,'Oxidised copper')
        p.vertical(u,v,eave+2.19,eave+2.602,.039,'Gold leaf',.021,6)
    p.draw('Speicher • lofts',x,d,0,rotation)
    warehouse_face(x,d,rotation,w,eave,floors,tone,kind,seed)
    if both:
        a,v=move(x,d,rotation,-bank*w*.5,l*.5)
        warehouse_face(a,v,rotation-bank*pi/2,l,eave,floors,tone,kind,seed+3,False)


surface('Old roof','804637',.693,texture=('482c28',(3,2,3),.012))
for s,path in banks.items():
    for i in (0,2,3):
        x0,d0=path[i]
        x1,d1=path[i+1]
        angle=atan2(x0-x1,d1-d0)
        gap=.341 if i==0 else 5.943 if i==3 else .831
        length=hypot(x1-x0,d1-d0)-gap-.437
        w=9.41 if i==0 else 7.611
        h=[11.367,0,9.223,7.312][i]+s*(-.514 if not i else .283)
        m=['Klinker','Rust','Bordeaux','Docks'][i if s<0 else (i+1)%4]
        x,d=move(x0,d0,angle,s*(w/2+.31),gap)
        style=(2 if s<0 else 1) if i==0 else 3 if i==2 else 0
        warehouse(x,d,angle,w,length,h,5 if i==0 else 4,m,style,s,540+i+12*s,True)
    for j,(x,d,w,l,h,tone,kind) in enumerate([(27.027,-6.571,6.786,11.632,9.674,'Bordeaux',0),
                                           (35.192,-8.734,7.771,10.747,8.157,'Docks',2),
                                           (43.686,-7.149,8.411,11.328,8.044,'Rust',4)]):
        if s>0 and j==0:
            warehouse(s*x,d,-.121*s,w,l,8.571,4,'Rust',4,s,341,False)
        else:
            warehouse(s*x,d,-.121*s,w,l,h+s*(.916 if j==1 else -.321),4,tone,kind,s,329+s+j,False)

group('13  •  HafenCity')
# The broad concert hall is seen beyond the nearer canal bridges. Model its
# curved roof as a sequence of shallow saddles between actual glass corners.
glass=[]
for i,(tone,shade) in enumerate([('a7bfda','627e98'),('7191bb','435475'),('bfd4e3','7d9abc'),
                                  ('8daed3','4c667f'),('d9d9ce','849ebe'),('7797b1','405e79')]):
    glass.append(surface('Sky glass '+str(i),tone,.238,.38,(shade,(.48,.61,.83),.003)))
surface('Crystal seam','b7ccd7',.17,.547)
surface('Recess','273955',.233,.287)
surface('Blue shadow','536379',.431,.218)
surface('Frit','dde5eb',.347,.19)
surface('Concert lights','ffdf9f',.237,.24,glow=1.972)
brick('Kaispeicher','a66a50','884e3b')


def elbphilharmonie():
    pc=city_parts()
    gen=Random(53918)
    front=[(-3.898,-1.141,9.584),(-2.458,-1.38,9.751),(-.592,-1.684,10.164),
           (2.246,-2.091,10.937),(3.43,-.612,10.232),(4.648,.91,9.811)]
    perimeter=front+[(2.461,2.59,9.899),(-2.951,2.067,9.332)]
    centre=(.42,.238,9.204)
    count=len(perimeter)
    for z,h,r,m in [(1.79,3.739,1,'Kaispeicher'),(5.519,.157,1.016,'Blue shadow'),
                    (5.671,.421,.966,'Recess'),(6.081,.131,1.012,'Frit')]:
        vs=[(a*r,b*r,c) for c in (z,z+h) for a,b,_ in perimeter]
        fs=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
        pc.add(vs,fs+[tuple(range(count,count*2)),tuple(reversed(range(count)))],m)
    for j,(x,y,z) in enumerate(perimeter):
        X,Y,Z=perimeter[(j+1)%count]
        length=hypot(X-x,Y-y)
        n=round(length/.311)
        dx,dy=(Y-y)/length,(x-X)/length
        def corner(t,level,push=.0):
            return (x+t*(X-x)+push*dx,y+t*(Y-y)+push*dy,level)
        def top(t):
            return z*(1-t)+Z*t-(.286+.067*length)*(1-(t*2-1)**2)
        for k in range(n):
            a,b=k/n,(k+1)/n
            left,right=corner(a,top(a)),corner(b,top(b))
            pc.tube(left,right,.031,'Crystal seam',n=4)
            pc.add([centre,left,right],[(0,1,2)],'Frit')
            if j>=5:
                pc.add([corner(a,6.212),corner(b,6.212),right,left],[(0,1,2,3)],'Sky glass 3')
                continue
            # Floors stay level under the wave. Fluted panels have a thick
            # outer lip with a small, darker pane set into the curved glass.
            for i in range(13):
                low=6.211+i*.372
                h,H=top(a),top(b)
                if low>=min(h,H):
                    continue
                finish=gen.choice(glass[2:] if j>=3 else glass[:4])
                u,v=min(low+.372,h),min(low+.372,H)
                if low+.372>=min(h,H):
                    u,v=h,H
                sw,se,ne,nw=corner(a,low),corner(b,low),corner(b,v),corner(a,u)
                pc.add([sw,se,ne,nw],[(0,1,2,3)],finish)
                if low+.266<min(h,H) and gen.random()>.197:
                    size=gen.uniform(.206,.33)
                    p=a+(b-a)*size
                    q=b-(b-a)*.171
                    lift=.041*gen.random()+.033
                    pc.add([corner(p,low+.068,.01),corner(q,low+.068,lift),
                            corner(q,low+.249,lift),corner(p,low+.248,.011)],[(0,1,2,3)],
                           gen.choice(['Concert lights','Blue shadow','Recess','Sky glass 1','Ember','Sky glass 2']))
                if i:
                    pc.tube(corner(a,low,.007),corner(b,low,.007),.014,'Crystal seam',n=4)
            pc.tube(corner(a,6.198,.006),corner(a,top(a),.006),.016,'Crystal seam',n=4)
            pc.tube(corner(a,5.638),corner(a,6.094),.029,'Blue shadow',n=4)
            if k%3!=1:
                pc.add([corner(a,5.726),corner(b,5.726),corner(b,6.04),corner(a,6.04)],
                       [(0,1,2,3)],gen.choice(['Concert lights','Pantry','Blue shadow']))
            if k%2:
                p=a+.161/n
                q=a+.452/n
                for i in range(4):
                    h=3.23+.432*i
                    pc.add([corner(p,h,.022),corner(q,h,.022),corner(q,h+.162,.022),corner(p,h+.162,.022)],
                           [(0,1,2,3)],'Recess')
    pc.draw('Elbphilharmonie • Kaispeicher A',7.911,41.582,0)
    lamp('Plaza',xyz(7.94,38.767,6.163),39,2.284,'ffb963',xyz(8.543,39.922,6.437))


def spire():
    p=city_parts()
    # Dark sandstone lancets and paired pinnacles on St Nikolai.
    p.block(0,0,3.969,1.716,1.714,4.382,'Soot')
    p.block(0,0,6.713,1.407,1.396,2.551,'Rust')
    for s in (-1,1):
        for v in (-1,1):
            p.block(.773*s,.771*v,4.346,.247,.266,5.371,'Klinker')
            pinnacle(p,.713*s,.741*v,6.507,.149,1.886,'Soot','Graphite')
        for j in (0,1):
            a=s*(.16+.271*j)
            arch(p,a,-.713,6.237,.201,1.378,'Cast shadow','Sandstone trim',0,.711)
        p.block(.478*s,-.879,5.057,.107,.112,1.681,'Sandstone trim')
    for z,w in [(5.94,1.914),(7.883,1.639),(8.074,1.564)]:
        p.block(0,0,z,w,w,.133,'Sandstone')
    clockface(p,0,-.898,5.428,.278)
    for z,h,r,R in [(8.122,.683,.961,.696),(8.806,2.456,.694,.104),(11.254,.139,.115,.036)]:
        column8(p,0,0,z,r,h,R,'Graphite')
        for j in range(8):
            a=(j+.5)*pi*.25
            p.tube((cos(a)*r,sin(a)*r,z),(cos(a)*R,sin(a)*R,z+h),.029,'Blue shadow',.011,5)
    p.vertical(0,0,11.299,11.726,.026,'Gold leaf',.008,6)
    p.block(0,0,11.584,.178,.026,.024,'Gold leaf')
    p.draw('St Nikolai',-7.021,36.186,0,-.188)
    lamp('Nikolai flood',xyz(-7.216,33.541,3.474),61,1.927,'ffb563',xyz(-7.017,35.41,7.64))


def rathaus():
    p=city_parts()
    p.block(0,0,3.126,6.717,2.01,2.497,'Sandstone')
    cap(p,0,0,4.352,6.869,2.337,1.156,5.614,.124,'Oxidised copper')
    for i in range(-4,5):
        p.block(i*.687,0,4.635,.342,1.98,.816,'Klinker')
        p.block(i*.687,-.934,4.73,.16,.231,.33,'Pantry' if i%3 else 'Cast shadow')
        cap(p,i*.687,-.373,5.02,.441,1.471,.364,.064,.514,'Old roof')
    p.block(0,-.313,4.534,1.146,1.491,5.55,'Sandstone')
    for u in (-.511,.511):
        for v in (-.936,.189):
            p.block(u,v,5.478,.152,.244,4.496,'Sandstone trim')
            pinnacle(p,u,v,7.307,.127,1.051,'Sandstone','Green flashing')
    for z in (5.361,5.919,6.962,7.417):
        p.block(0,-.313,z,1.363,1.663,.107,'Green flashing')
    for i in (-1,0,1):
        arch(p,i*.267,-1.081,5.359,.195,.451,'Cast shadow','Lead',0,.454)
    clockface(p,0,-1.131,6.52,.332)
    for z,h,r,R,m in [(7.381,.443,.952,.457,'Oxidised copper'),(7.81,.669,.453,.423,'Sandstone'),
                       (8.472,.346,.587,.318,'Green flashing'),(8.811,1.342,.326,.042,'Turquoise')]:
        column8(p,0,-.309,z,r,h,R,m)
    p.vertical(0,-.306,10.047,10.525,.029,'Gold leaf',.007,6)
    p.draw('Hamburger Rathaus',-2.925,41.334,0,.133)
    lamp('Town clock',xyz(-2.1,38.198,6.434),26,1.22,'ffd47a',xyz(-2.91,40.76,7.713))


elbphilharmonie()
spire()
rathaus()

group('14  •  Tea and cake')
surface('Parchment','efd3a8',.816,texture=('cfaa7b',(2,2,3),.021))
surface('Apron','28384e')
surface('Teapot','fee5bd',.277,.153)
surface('Coffee','5a2b15')
surface('Jacket','577772')
surface('Raincoat','dc8b24')
surface('Coral','af4134')
surface('Copper hair','813a22')
surface('Nut brown','41271d')
surface('Skin','d79973')
surface('Linen','f4e6cd')
surface('Boots','32282a')


def roundel(p,x,y,z,r,h,m):
    p.vertical(x,y,z,h*.218+z,r*.58,m,r,n=7)
    p.vertical(x,y,h*.218+z,h*.743+z,r,m,r*.943,n=7)
    p.vertical(x,y,h*.743+z,h+z,r*.943,m,r*.377,n=7)


def visitor(x,d,z,orientation,coat,seated=False):
    p=city_parts()
    waist=.448 if seated else .621
    p.vertical(0,0,waist-.027,waist+.314,.133,coat,.151,n=8)
    p.vertical(0,0,waist+.298,waist+.371,.163,coat,.078,n=8)
    roundel(p,0,.028,waist+.372,.094,.199,'Skin')
    roundel(p,0,-.021,waist+.453,.1,.136,'Nut brown' if coat!='Jacket' else 'Copper hair')
    for s in (-1,1):
        a=s*.074
        joint=(a,.209 if seated else s*.044+.044,.288)
        foot=(a*1.12,.246 if seated else s*.133,.047)
        p.tube((a,0,waist),joint,.064,'Apron',.051,6)
        p.tube(joint,foot,.048,'Apron',.036,6)
        p.tube(foot,(a*1.12,foot[1]+.117,.044),.039,'Boots',n=6)
        elbow=(a*2.126,.087,waist+.116)
        hand=(a*1.844,.309 if seated else .112-s*.077,waist+(.118 if seated else -.074))
        p.tube((a*1.563,0,waist+.298),elbow,.054,coat,.042,6)
        p.tube(elbow,hand,.043,coat,.032,6)
        roundel(p,*hand,.036,.068,'Skin')
    p.draw('HafenCity visitors',x,d,z,orientation)


def parasol(x,d,r,chairs):
    p=city_parts()
    # Eight panels sag a little between the spars, with a folded valance.
    p.vertical(0,0,0,2.217,.029,'Oiled oak',n=7)
    p.vertical(0,0,2.149,2.247,.046,'Gold leaf',.017,7)
    for j in range(8):
        a=j*pi/4
        vs=[(0,0,2.149)]
        for t,z in ((.473,2.027),(1,1.859),(1,1.804)):
            for k in range(3):
                b=a+k*pi/8
                v=t*r*(.921 if k==1 else 1)
                vs.append((v*cos(b),v*sin(b),z-(.046 if k==1 else 0)))
        p.add(vs,[(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,8,5),(5,8,9,6)],
              'Canvas' if j%3 else 'Parchment')
        p.tube((0,0,1.693),vs[1],.013,'Lead',n=5)
    p.vertical(0,0,.026,.124,.213,'Lead',.106,9)
    p.vertical(0,0,.089,.599,.053,'Wrought iron',n=7)
    p.vertical(0,0,.589,.656,.43,'Oiled oak',n=12)
    p.vertical(0,0,.653,.666,.427,'Sandstone trim',n=12)
    for i,a in enumerate(chairs):
        c,s=cos(a),sin(a)
        u,v=.629*c,.629*s
        p.vertical(u,v,.334,.389,.18,'Oiled oak',n=8)
        for k in (-1,1):
            for j in (-1,1):
                l,h=u+k*s*.127+j*c*.101,v-k*c*.127+j*s*.101
                p.vertical(l,h,0,.356 if j<0 else .771,.022,'Ironwork',n=5)
        p.tube((u+.109*c-.14*s,v+.109*s+.14*c,.737),
               (u+.109*c+.14*s,v+.109*s-.14*c,.737),.051,'Oiled oak',n=6)
        p.vertical(.277*c,.277*s,.659,.686,.099,'Teapot',n=10)
        p.vertical(.277*c,.277*s,.677,.782,.049,'Teapot',.063,9)
        p.vertical(.277*c,.277*s,.778,.788,.052,'Coffee',n=8)
        if i==0 or len(chairs)==3 and i==2:
            visitor(x+u,d+v,grade+.013,a+pi*.5,['Jacket','Coral','Linen'][i],True)
    p.draw('Terrace café',x,d,grade+.013)
    lamp('Parasol glow',xyz(x+.188,d-.087,grade+1.508),6.3,.381,'ffa841')


for spec in [(-2.519,-4.714,.887,[.314,2.821]),(-.913,-3.413,1.018,[-.781,.891,2.871]),
             (.654,-4.685,.884,[-2.877,.293])]:
    parasol(*spec)
for i,(x,d) in enumerate([(-3.348,-5.546),(1.111,-5.84),(-3.59,-1.017),(3.322,-.621),
                        (-3.711,4.296),(4.263,3.78)]):
    p=city_parts()
    lamppost(p,0,0,grade+.01,1.72 if i<2 else 1.857)
    p.draw('Quayside lantern',x,d,0)
    lamp('Quayside lantern',xyz(x,d-.154,grade+1.443),12,.233,'ffc477')
for x,d,w,t in [(-1.164,-5.961,2.247,-.031),(-3.347,-3.11,1.514,1.474),
                (1.753,-3.926,1.148,1.063),(2.931,-1.693,1.572,1.121),
                (-3.748,.174,1.577,1.457),(3.864,.766,1.621,1.207)]:
    city_planter(x,d,grade+.012,w,.417,.341,'Fender',t)
visitor(-2.676,-1.929,grade+.013,2.901,'Apron')
visitor(1.709,-1.992,grade+.013,1.494,'Raincoat')
visitor(2.327,-1.681,grade+.013,1.827,'Linen')
visitor(-6.846,10.346,grade+.066,-1.603,'Coral')
visitor(7.081,11.248,grade+.066,1.603,'Jacket')
visitor(7.827,11.111,grade+.066,1.612,'Raincoat')

group('15  •  The city behind the fleets')
# The city falls away beyond the towers. Desaturate its roofs into the
# harbour haze while retaining the broken outline of individual chimneys.
haze_rng=Random(413)
roof_rng=Random(62481)


def haze(tone,k):
    m=surface('Distant '+tone,tone,.86)
    tree=m.node_tree
    base=tree.nodes['Principled BSDF']
    base.inputs['Specular IOR Level'].default_value=.116
    tint=tree.nodes.new('ShaderNodeEmission')
    tones=dict(dawn='bba0a5',day='a7bfdb',evening='b49d92',dusk='926d7b',night='394568')
    for frame,phase in moments:
        key(tint.inputs[0],'default_value',color(tones[phase]),frame)
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=k
    tree.links.new(base.outputs[0],mix.inputs[1])
    tree.links.new(tint.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    return m


sand=[haze(t,.489) for t in ('af8a77','867161','c6a788','be8869','d4c3a6','ccb49b')]
lead=[haze(t,.436) for t in ('4b5c65','715449','355851','864c39','42434b')]
dust=[haze(t,.711) for t in ('5f575b','826760','465264','745e58')]
hull=haze('9a5943',.387)
boom=haze('52595f',.376)
harbour=city_parts()
harbour.block(0,70,-1.896,142,3.87,4.454,dust[0])
for j,d in enumerate((68,62,54)):
    x=-69
    while x<69:
        w=haze_rng.uniform(.791+j*.344,2.465+j*.816)
        h=haze_rng.uniform(-.36,.706)+1.556+1.081*j+.296*cos(x*1.371)
        h+=.017*abs(x)
        l=haze_rng.uniform(1.358,3.861)
        m=haze_rng.choice(sand if j==2 else dust)
        roof=haze_rng.choice(lead if j==2 else dust)
        harbour.block(x,d,(h-.72)*.5,w,l,h+.72,m)
        if haze_rng.random()<.841:
            cap(harbour,x,d,h,w+.063,l+.084,.556+.152*j,.652*w,.041,roof)
            harbour.block(x+w*.247,d,h+.514,.117,.146,1.128,roof)
        else:
            harbour.block(x,d,h+.226,w*.631,l*.592,.512,roof)
        if j>0:
            for u in range(max(2,round(w/.519))):
                for k in range(2):
                    X=x-w/2+(u+.5)*w/max(2,round(w/.519))
                    window=haze_rng.choice([roof,roof,roof,boom,'curtain','Ember'])
                    harbour.block(X,d-l/2,h-.349-k*.546,.178,.045,.247,window)
        x+=w+haze_rng.uniform(.027,.267)


def crane(x,d,w,h,sign):
    # Jibs, counterweights and wire falls cut into the distant harbour sky.
    base=h*.621
    tip=(x+w*sign,d-.545,h)
    crown=(x+.459*sign,d,h*.913)
    heel=(x-.457*w*sign,d+.124,base+.337)
    for a in (-1,1):
        for b in (-1,1):
            harbour.tube((x+a*.972,d+b*.706,1.494),(x+a*.427,d+b*.433,base),.116,boom,n=5)
        v=(x+.31*sign,d+a*.422,base+.239)
        harbour.tube(v,tip,.107,hull,.061,5)
        harbour.tube(v,crown,.092,boom,.069,5)
        harbour.tube(heel,v,.106,hull,n=5)
    harbour.block(x,d,base,1.597,1.34,.362,hull)
    harbour.block(x+.314*sign,d-.164,base+.459,.634,.783,.626,boom)
    harbour.block(*heel,.818,1.011,.516,boom)
    harbour.tube(heel,crown,.036,boom,n=5)
    harbour.tube(crown,tip,.029,boom,n=5)
    harbour.vertical(tip[0],tip[1],base-.811,h,.019,boom,n=4)
    for i in range(8):
        t=i/8
        a=(x+.311*sign)*(1-t)+tip[0]*t
        z=(base+.239)*(1-t)+h*t
        harbour.tube((a,d-.533*t,z),(a+w*sign*.104,d-.533*t,z+.112*(h-base)),.031,boom,n=4)


for spec in [(-41,53,4.232,9.342,-1),(-34.26,52.717,3.161,8.099,1),
             (29.927,54.137,4.913,9.111,1),(39.282,54.912,3.556,8.447,-1)]:
    crane(*spec)
harbour.draw('Wooded ridge • Hamburg harbour',0,0,0)


def backstreet(x,d,w,l,h,deep=False):
    shape=roof_rng.choice(['hip','mansard','gable','front','hip'])
    tone=roof_rng.choice(['brick','cream','Klinker','sandstone','Rust','stone','white','Docks'])
    roof=roof_rng.choice(['slate','Oxidised copper','tile','Graphite','Grey slate'])
    r=roof_rng.uniform(.592,.91) if deep else roof_rng.uniform(.769,1.352)
    city_house(x,d,grade,w,l,h,tone,shape,roof_rng.uniform(-.164,.164),roof_h=r,
               detail=0,roof_mat=roof,floors=2 if h<3.683 else 3,bays=max(3,round(w/.797)))


x=-58
while x<58:
    w=roof_rng.uniform(2.261,3.778)
    backstreet(x+w/2,49,w,3.371,roof_rng.uniform(1.176,2.019),True)
    x+=w+roof_rng.uniform(.28,.791)
for s in (-1,1):
    for x,d in [(21,14),(27,12),(33,9),(39,6),(46,9),(23,21),(32,21),(41,25),
                (20,29),(27,30),(34,31),(39,32),(47,31),(15,41),(21,42),(29,39),(36,42),(44,41)]:
        height=roof_rng.uniform(4.294,6.177) if d<20 else roof_rng.uniform(3.144,5.277)
        backstreet(s*x,d,roof_rng.uniform(3.687,5.21),4.814,height)
for x,d,w,l,h in [(-1.816,17.583,3.351,4.057,3.107),(2.036,17.561,3.393,4.339,3.734),
                  (-.26,22.706,5.187,3.072,4.051),(-.183,30.158,5.264,3.737,3.891),
                  (-10.304,41,4.144,3.244,3.902),(-5.144,36.891,1.716,2.11,1.714),
                  (8.16,37.171,5.862,3.039,2.611)]:
    backstreet(x,d,w,l,h)

group('16  •  Terrace and linden walks')
for x,d,h,spread in [(-3.828,1.068,4.038,.922),(3.23,-.387,3.442,.907),
                     (-3.86,5.611,3.198,.915),(4.24,2.179,2.964,.877),
                     (-3.307,12.723,5.216,1.18),(2.266,13.47,5.362,1.093),
                     (-3.353,21.468,4.927,.952),(3.428,21.551,5.333,1.18),
                     (-3.31,30.969,4.15,.832),(3.611,30.013,4.393,.917),
                     (-7.983,35.276,3.144,1.131),(-3.368,35.279,4.327,.984),
                     (1.667,35.693,4.221,1.163),(4.359,36.023,4.615,1.022),
                     (7.614,35.116,3.119,1.004),(10.514,35.374,3.723,1.137)]:
    city_tree(x,d,grade,h,spread,well=d<15)

square=Random(13281)
for s in (-1,1):
    for x,d in [(25.269,-10.113),(30.255,-10.794),(33.98,-12.368),(39.775,-11.271),
                (20.14,6.718),(23.17,3.111),(26.09,4.636),(29.421,3.361),(32.81,3.523),
                (37.328,2.2),(41.464,.117),(12.064,10.699),(15.122,10.841),(18.812,18.781),
                (14.191,26.228),(10.672,26.813),(23.68,26.94),(29.971,25.118),
                (37.615,25.672),(41.718,25.869),(19.336,36.288),(24.717,35.713),
                (30.671,34.458),(35.443,36.414),(41.038,35.514)]:
        height=square.uniform(3.928,5.519) if d<0 else square.uniform(4.716,6.391)
        city_tree(x*s,d,grade,height,square.uniform(.864,1.12),well=d<0)
    for x,d in [(24.811,-11.973),(29.59,-12.948),(34.473,-13.417),(39.471,-14.707)]:
        city_lamp(x*s,d,grade,2.717,power=26)
    for x,d in [(26.832,-12.715),(31.181,-13.108),(37.264,-13.949)]:
        city_planter(x*s,d,grade,2.551,.621,.481,'Fender',s*-.138)
    for u,v,z in [(14.9,-12.81,2.731),(18.679,-12.511,2.689),(12.672,.917,2.911),
                  (13.491,-6.729,3.471),(12.942,1.927,4.711)]:
        # Warm the deep arches on the inside of the canal, which would
        # otherwise be lit almost exclusively by the cool sky at dusk.
        lamp('Arcade',xyz(s*u*.673,v,z),156,2.72,'ffac54',xyz(s*u,v+3.211,z+2.877))
    lamp('Lifting bays',xyz(s*6.312,-6.217,1.731),233,3.173,'ffc77b',xyz(s*11.669,-2.321,5.13))
    lamp('Canal glow',xyz(s*7.426,3.355,1.421),117,1.954,'ffb651',xyz(s*10.756,4.386,3.326))

group('17  •  Window boxes and hanging baskets')
gardener=Random(7322)
vine=Batch([foliage('Ivy '+h,h) for h in ('264030','3d6335','688132','9fa83c')])
blooms=Batch([surface('Geranium '+h,h,glow=.132) for h in ('d92d2f','f66a74','ffe091','fdf9d6','e43d64')])


def flowers(x,d,z,w,drop,rot,tint):
    p=city_parts()
    p.block(0,.026,0,w,.237,.214,'Fender')
    for j in (-1,1):
        p.block(w*.329*j,.024,-.031,.048,.302,.288,'Wrought iron')
    p.draw('Rail basket',x,d,z,rot)
    for i in range(round(w*27)):
        a=gardener.uniform(-.481,.481)*w
        pos=xyz(*move(x,d,rot,a,-.153),z+.089)
        length=gardener.uniform(.268,.977)*drop
        for j in range(9):
            k=j/8
            theta=i*2.4+j*2.81
            u,v=cos(theta),sin(theta)
            f=pos+xyz(.086*u,.06*v,.119*(1-k)-length*k)
            tip=f+xyz(.097*u,.141*v,.176*(.573-k))
            vine.leaf(f,tip,.063-.029*k,theta+pi/2,gardener.choice((0,1,1,2,2,3)),.057)
        if i%3==0:
            pos+=xyz(.071*sin(i),-.037,gardener.uniform(.107,.316))
            for j in range(13):
                a=j*2.4
                f=pos+xyz(.087*cos(a),.067*sin(a),.009*j)
                blooms.leaf(f,f+up*.059,.047,a,tint+gardener.randrange(2),.012)


for spec in [(-2.49,-6.218,2.516,1.064,.68,-.031,0),(-.171,-6.329,2.508,1.342,.42,-.031,3),
             (1.612,-5.367,2.484,1.024,.704,1.14,2),(-3.502,-4.671,2.578,1.743,.893,1.741,0),
             (3.582,-.832,2.738,1.181,.614,1.146,0)]:
    flowers(*spec)
for x in (-1.956,.292):
    flowers(*move(*origin,turn,x,-2.957),6.564,1.951,.308,turn,0 if x<0 else 2)
for x,d,s in [(-3.712,.238,-1),(3.26,-1.137,1)]:
    for j in range(4):
        flowers(x+s*.104*j,d+.399*j,2.234+.277*j,.604,.43,s*1.417,j%3)
vine.flush('Crown clusters • climbing ivy')['breeze']=.279
blooms.flush('Trailing flowers')


group('18  •  Harbour launches')
surface('Elbe navy','143852',.267,.313,('0e2440',(1,2,4),.007))
surface('Hull white','fae8ca',.28,.26,('ecd8bb',(1,2,3),.004))
surface('Brightwork','cc843c',.29,.218,('814221',(.962,7,8),.008))
surface('Boat roof','cf7023',.33,.156,('a94311',(2,2,5),.011))
surface('Tug red','b32e23',.361,.195)
surface('Life ring','ee5c18')
surface('Lamp black','141727')
surface('Flag gold','ffb709')
surface('Flag red','b72b20')


def ensign(x,d,z,rotation):
    p=city_parts()
    for j,m in enumerate(('Lamp black','Flag red','Flag gold')):
        for i in range(8):
            def corner(u,v):
                return (-.093*u,.138*sin(.917*u+.118*v)*u/8,-.147*v-.003*u+.009*u*sin(.653*u+v))
            p.add([corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)],[(0,1,2,3)],m)
    p.draw('Elbe colours',x,d,z,rotation)['breeze']=1.


def launch(x,d,rotation,side,covered):
    p=city_parts()
    # The round bilge runs into a small counter stern. The strakes sit on
    # the same stations as the deck and rail stanchions.
    stations=[(-4.276,.518,.748),(-3.914,.916,.704),(-3.179,1.082,.671),
              (-1.781,1.117,.625),(.216,1.128,.603),(1.719,1.082,.622),
              (2.912,.928,.693),(3.869,.591,.791),(4.497,.017,.943)]
    def point(i,k,s):
        u,r,z=stations[i]
        a,b,v=[(.891,.164,-.357),(.95,.694,-.121),(.967,.859,.108),
               (.974,.912,.175),(.995,1,z-.092),(1,.995,z)][k]
        return (a*u,b*r*s,v)
    for i in range(len(stations)-1):
        for s in (-1,1):
            for j,m in enumerate(['Tug red','Tug red','Hull white','Elbe navy' if covered else 'Tug red','Hull white']):
                p.add([point(i,j,s),point(i+1,j,s),point(i+1,j+1,s),point(i,j+1,s)],
                      [(0,1,2,3) if s<0 else (0,3,2,1)],m)
            p.tube(point(i,5,s),point(i+1,5,s),.055,'Brightwork',n=6)
            u,v,z=point(i,5,s)
            if i<2 or i>=6:
                U,V,Z=point(i+1,5,s)
                p.vertical(u,v,z,z+.319,.021,'Lead',n=5)
                p.tube((u,v,z+.319),(U,V,Z+.319),.023,'Lead',n=5)
        p.add([point(i,5,-1),point(i+1,5,-1),point(i+1,5,1),point(i,5,1)],[(0,1,2,3)],'Brightwork')
    for i in (0,len(stations)-1):
        for j in range(5):
            p.add([point(i,j,-1),point(i,j,1),point(i,j+1,1),point(i,j+1,-1)],[(0,1,2,3)],'Elbe navy')
    for u in (-2.749,2.837):
        p.vertical(u,side*1.718,-.33,1.391,.116,'Fender',n=7)
        p.vertical(u,side*1.718,1.359,1.476,.127,'Sandstone trim',n=7)
        p.vertical(u,side*1.718,-.191,.283,.122,'Waterline',n=7)
        p.tube((u*.927,side*.893,.781),(u,side*1.718,1.119),.028,'Canvas',n=5)
        p.vertical(u*.928,side*.892,.605,.831,.061,'Lead',n=6)
    for u in (-2.844,-1.921,-.998,-.075,.848):
        p.block(u,0,.764,.318,1.654,.231,'Brightwork')
        p.block(u-.196,0,1.023,.096,1.632,.394,'Oiled oak')
        for s in (-1,1):
            p.vertical(u,.96*s,.562,1.088,.042,'Lead',n=5)
            if covered:
                p.vertical(u,.963*s,1.073,1.803,.043,'Hull white',n=5)
                p.block(u+.407,.929*s,1.412,.768,.028,.577,'Blue glass')
    if covered:
        cap(p,-.679,0,1.761,5.013,2.114,.172,4.497,1.941,'Boat roof')
        p.block(-.669,0,1.769,5.204,2.15,.061,'Hull white')
    else:
        for s in (-1,1):
            p.block(-.849,.966*s,1.103,4.626,.078,.063,'Hull white')
    p.block(2.098,0,1.029,1.522,1.697,.968,'Hull white')
    cap(p,2.087,0,1.427,1.381,1.526,.613,1.106,1.288,'Blue glass')
    p.block(2.046,0,2.024,1.644,1.784,.089,'Boat roof' if covered else 'Hull white')
    for s in (-1,1):
        p.block(2.078,.787*s,1.706,.082,.085,.638,'Hull white')
        p.vertical(2.741,.863*s,.727,1.26,.043,'Lead',n=5)
        p.vertical(1.31,1.002*s,.521,.951,.096,'Hull white',.061,n=6)
    p.vertical(2.631,0,2.014,2.777,.029,'Ironwork',n=6)
    p.vertical(2.631,0,2.737,2.853,.062,'Gas mantle',n=7)
    p.vertical(-3.852,0,.654,2.217,.023,'Brightwork',n=6)
    ensign(*move(x,d,rotation,-3.852,0),2.172,rotation)
    for i in range(16):
        def cork(j):
            return (2.059+.276*cos(j*pi/8),-.883*side,1.119+.276*sin(j*pi/8))
        p.tube(cork(i),cork(i+1),.076,'Hull white' if i%4==1 else 'Life ring',n=6)
    p.draw('Barkasse',x,d,0,rotation,.006)
    lamp('Boat light',xyz(*move(x,d,rotation,.447,0),1.544),3.2,.271,'ffb246')


launch(27.437,-15.133,pi-.13,-1,True)
launch(-27.182,-15.279,.118,1,False)
