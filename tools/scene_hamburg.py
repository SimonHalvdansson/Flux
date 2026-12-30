"""Hamburg • Looking up the two canals from Poggenmühlenbrücke.

Holländischbrookfleet on the left and Wandrahmsfleet split around a brick peninsula.
The view is due west, so HafenCity, the port and the Harburg hills lie to the left,
the old town with its spires to the right, and the Elbe runs out between them.
Coordinates are screen-right, up-canal, elevation, in metres. The restaurant
and its window bays share a slight turn away from the main warehouse rows.
"""
from math import atan2, hypot, radians
from random import Random
from civic import frieze, lathe
from hillside import aim_camera, color, foliage, key, moments

incline=14
distance=254
eye=xyz(0,-distance*cos(radians(incline)),8.5+distance*sin(radians(incline)))
aim_camera(eye,incline,480)
import backdrop as bd  # reads the camera above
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
    d=j*.19-97
    x=(i-132)*.398*(1+d/distance)
    shear=.57*sin(.81*x+.59*d)+.97*cos(.45*x-.63*d)
    breeze=.21+.79*min(1,max(0,(-d+6)*.051))
    z=.0131*sin(.747*x+1.816*d+shear)+.007*cos(1.374*x-3.537*d-.377*shear)
    z+=.0041*sin(7.91*d+.788*x+.761*shear)+.002*cos(12.45*d+2.496*x+shear)
    return xyz(x,d,z*breeze)


grid_mesh('Holländischbrookfleet',264,806,fleet,'Fjord')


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
    # Each course of the cornice stands a little in front of the one below.
    for z,r,out,m in ((eave-.151,.119,0,accent),(eave-.031,.132,.006,'Soot'),(eave+.046,.057,.012,'Lead')):
        p.block(0,-.086,z,w+.105+out,.251+out,r,m)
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
        h=[11.367,0,8.223,6.312][i]+s*(-.514 if not i else .283)
        m=['Klinker','Rust','Bordeaux','Docks'][i if s<0 else (i+1)%4]
        x,d=move(x0,d0,angle,s*(w/2+.31),gap)
        style=(2 if s<0 else 1) if i==0 else 3 if i==2 else 0
        warehouse(x,d,angle,w,length,h,(5,0,4,3)[i],m,style,s,540+i+12*s,True)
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
brick('Kaispeicher','935a45','784636')


def elbphilharmonie(place):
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
    x,d,z=place
    bd.put(pc,'Elbphilharmonie • Kaispeicher A',x,d,z,haze=.05)
    lamp('Plaza',xyz(x+.03,d-2.82,z+6.163),39,2.284,'ffb963',xyz(x+.63,d-1.66,z+6.437))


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

group('15  •  From the old town to the port')
# The Elbe comes in from the left, bends past St Pauli and runs out to the horizon. Both canals
# open into the harbour basin in front of the Elbphilharmonie's pier.
def course(points,rounds=3):
    """Round the corners of a waterway and set it out in short steps."""
    for _ in range(rounds):
        cut=[points[0]]
        for (a,b),(u,v) in zip(points,points[1:]):
            cut+=[(a+.25*(u-a),b+.25*(v-b)),(a+.75*(u-a),b+.75*(v-b))]
        points=cut+[points[-1]]
    return points


def offing(points,x,d):
    """Distance from a waterway, and the side of it: positive on the left bank going out."""
    i=min(range(len(points)-1),key=lambda i:hypot(x-(points[i][0]+points[i+1][0])/2,d-(points[i][1]+points[i+1][1])/2))
    (a,b),(u,v)=points[i],points[i+1]
    return ((u-a)*(d-b)-(v-b)*(x-a))/hypot(u-a,v-b)


fairway=course([(-84,68),(-45,67.5),(-28,67.5),(-15,68),(-5,69),(-1.6,71),(.6,77),(1.8,84),(2.6,92),(2.9,100),
                (2.2,108),(.3,117),(-2.2,126),(-4.5,140)])
town=bd.City('Hamburg',7714,near=35.,far=125.,start=17.,top=.39,level=grade+.01,turn=.27,cell=(9.8,8.2),
             storey=.72,pitch=.5,shrink=.4,haze=(.02,.46))
for way,width in (([q for q in fairway if q[0]<-1],13.),([q for q in fairway if q[0]>-9 and q[1]<86],11.6),
                  ([q for q in fairway if 76<q[1]<101],9.4),([q for q in fairway if 91<q[1]<118],7.6),
                  ([q for q in fairway if q[1]>107],6.6),
                  # The Köhlbrand, an arm of the river that leaves for the south.
                  (course([(-13,70),(-16.5,82),(-20,95),(-22.5,108),(-28,122),(-34,140)]),6.6),
                  # Canals, the old harbour basin and the way out to the river.
                  ([(-6.73,33),(-6.73,42)],5.),(course([(7.15,33),(7.1,37),(4.4,41.5),(1.,45)]),4.9),
                  ([(-13,46.),(-1.6,46.)],11.),([(-.25,46),(-.25,66)],9.6)):
    town.river(way,width,drop=grade)
    for (x,d),(u,v) in zip(way,way[1:]):
        # No street lamps out on the water.
        town.reserve((x+u)/2,(d+v)/2,hypot(u-x,v-d)+.2,width-.5,atan2(v-d,u-x))


def quays(points,width,drop,trees,street,levels):
    """Quay walls and promenades that leave the mouths of the canals open."""
    for i,(p,q) in enumerate(zip(points,points[1:])):
        run=hypot(q[0]-p[0],q[1]-p[1])
        u,v=(q[0]-p[0])/run,(q[1]-p[1])/run
        for s in (-1,1):
            edge=[(x-v*s*width/2,d+u*s*width/2) for x,d in ((p,q) if s<0 else (q,p))]
            if any(d<(37.4 if abs(x)>9 else 34.95) or d>town.far for x,d in edge) or any(
                    abs(offing(other,x,d))<w/2 for other,w,*_ in town.rivers if other is not points for x,d in edge):
                continue
            back=[(x-v*s*1.1*town.size(d),d+u*s*1.1*town.size(d)) for x,d in edge]
            b=town.batch(edge[0][1],'quays')
            wall=bd._matter('a8988a',town.haze,town.sky)
            top=[(x,d,town.ground(x,d)+.02) for x,d in edge]
            b.face([(x,d,z-(drop+.4)*town.size(d)) for x,d,z in top[::-1]]+top,wall)
            b.face(top[::-1]+[(x,d,town.ground(x,d)+.02) for x,d in back],street)
            if i%3==0:
                town.spark(*edge[0],.9)


town._river=quays
sea=bd.water('Elbe',near=55.,far=150.,level=-.03,top=.3885,deep='1f5474',haze=(0.,.3),glitter=2.5)
surface('Nikolai stone','4b484d',.8,texture=('2f2d33',(2,2,3),.02))
surface('Verdigris','7fb39c',.55,.2,('4f8a78',(2,2,3),.008))


def katharinen(h=9.4):
    """St Catherine’s: brick, with a baroque spire in tiers and a golden crown near the top."""
    p=city_parts()
    p.block(0,-3.1,1.,2.5,4.2,2.,'Klinker')
    frieze(p,0,-3.1,[(2.,2.64,4.3),(3.4,.08,3.3)],'Verdigris')
    lathe(p,0,-5.2,[(0,1.15),(1.95,1.15)],'Klinker',8,pi/8)
    lathe(p,0,-5.2,[(1.95,1.27),(2.95,.05)],'Verdigris',8,pi/8)
    for i in range(5):
        for s in (-1,1):
            p.block(s*1.26,-4.75+.84*i,1.08,.04,.3,1.2,'Loft glass')
            p.block(s*1.32,-5.17+.84*i,.86,.2,.14,1.72,'Rust')
    k=h/9.4
    p.block(0,0,2.35*k,1.4,1.4,4.7*k,'Klinker')
    for z in (1.5,2.9,4.62):
        p.block(0,0,z*k,1.52,1.52,.11,'Sandstone trim')
    for j in range(4):
        a=j*pi/2
        def at(u,v,z):
            return u*cos(a)+v*sin(a),u*sin(a)-v*cos(a),z*k
        for u in (-.3,.3):
            p.face([at(u+x,.71,z) for x,z in ((-.15,3.1),(.15,3.1),(.15,4.0),(0,4.25),(-.15,4.0))],'Cast shadow')
        p.face([at(.27*cos(i*pi/6),.99,4.98+.27*sin(i*pi/6)) for i in range(12)],'Clock dial')
    lathe(p,0,0,[(z*k,r) for z,r in ((4.7,1.03),(4.8,1.03),(4.95,.95),(5.28,.9),(5.5,.68),(5.72,.47),(5.95,.38))],'Verdigris',8,pi/8)
    for z,r,H in ((5.95,.3,.58),(7.18,.15,.36)):
        lathe(p,0,0,[(z*k,r),((z+H)*k,r)],'Sandstone trim',8,pi/8)
        for i in range(8):
            c,q=cos(i*pi/4),sin(i*pi/4)
            p.face([(r*.95*c-t*q,r*.95*q+t*c,(z+v)*k) for t,v in ((-.2*r,.08),(.2*r,.08),(.2*r,H*.86),(-.2*r,H*.86))],'Cast shadow')
    lathe(p,0,0,[(z*k,r) for z,r in ((6.5,.5),(6.6,.5),(6.78,.43),(6.98,.26),(7.2,.18))],'Verdigris',8,pi/8)
    lathe(p,0,0,[(z*k,r) for z,r in ((7.52,.28),(7.66,.22),(9.05,.02))],'Verdigris',8,pi/8)
    lathe(p,0,0,[(z*k,r) for z,r in ((8.08,.15),(8.16,.23),(8.3,.2),(8.34,.1))],'Gold leaf',8)
    lathe(p,0,0,[(9.0*k,.02),(9.1*k,.09),(9.2*k,.02),(h,.012)],'Gold leaf',6)
    return p


def nikolai(h=8.6):
    """The blackened openwork spire of St Nikolai, left standing alone after the war."""
    p=city_parts()
    m='Nikolai stone'
    k=h/8.6
    p.block(0,0,1.95*k,1.24,1.24,3.9*k,m)
    for x in (-1,1):
        for y in (-1,1):
            p.block(.6*x,.6*y,2.1*k,.32,.32,4.2*k,m)
            lathe(p,.6*x,.6*y,[(4.2*k,.21),(5.35*k,.012)],m,4,pi/4)
    for j in range(4):
        a=j*pi/2
        def at(u,v,z):
            return u*cos(a)+v*sin(a),u*sin(a)-v*cos(a),z*k
        p.add([at(-.52,.66,3.7),at(.52,.66,3.7),at(0,.66,4.95),at(-.52,.5,3.7),at(.52,.5,3.7),at(0,.5,4.95)],
              [(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5)],m)
        for z,H,w in ((.5,1.2,.24),(2.,1.55,.3)):
            for u in (-.27,.27):
                p.face([at(u+x,.635,z+v) for x,v in ((-w/2,0),(w/2,0),(w/2,H*.74),(0,H),(-w/2,H*.74))],'Cast shadow')
    lathe(p,0,0,[(3.9*k,.6),(5.1*k,.55),(5.1*k,.6),(5.18*k,.6)],m,8,pi/8)
    for i in range(8):
        a=i*pi/4
        c,q=cos(a),sin(a)
        p.face([(.545*c-t*q,.545*q+t*c,z*k) for t,z in ((-.13,4.),(.13,4.),(.13,4.75),(0,5.),(-.13,4.75))],'Cast shadow')
        c,q=cos(a+pi/8),sin(a+pi/8)
        lathe(p,.6*c,.6*q,[(5.1*k,.08),(5.75*k,.008)],m,4)
        p.tube((.54*c,.54*q,5.18*k),(.02*c,.02*q,8.3*k),.055,m,.02,n=4)
    lathe(p,0,0,[(5.18*k,.44),(8.1*k,.02)],'Cast shadow',8,pi/8)
    for z in (5.6,6.05,6.5,6.95,7.4,7.8):
        r=.52*(8.3-z)/3.12
        lathe(p,0,0,[(z*k,r+.02),((z+.07)*k,r+.03),((z+.09)*k,r)],m,8,pi/8)
    lathe(p,0,0,[(8.2*k,.03),(8.32*k,.1),(8.4*k,.03),(h,.01)],m,6)
    return p


def michel(h=6.8):
    """St Michael’s: a broad brick hall and a tower that ends in an open rotunda of copper."""
    p=city_parts()
    k=h/6.8
    p.block(0,-2.3,.85,3.3,3.5,1.7,'Rust')
    p.block(0,-2.3,1.72,3.45,3.65,.12,'Sandstone trim')
    frieze(p,0,-2.3,[(1.78,3.4,3.6),(2.4,2.7,2.9),(2.75,.5,1.4)],'Verdigris')
    for i in range(6):
        for x,y,w,l in ((-1.65+.66*i,-4.07,.12,.06),(1.67,-4.0+.68*i,.06,.12),(-1.67,-4.0+.68*i,.06,.12)):
            p.block(x,y,.85,w,l,1.68,'Sandstone trim')
    p.block(0,0,1.78*k,1.2,1.2,3.56*k,'Rust')
    for x in (-1,1):
        for y in (-1,1):
            p.block(.55*x,.55*y,1.78*k,.2,.2,3.56*k,'Sandstone trim')
    for z in (2.2,3.56):
        p.block(0,0,z*k,1.42,1.42,.1,'Sandstone trim')
    frieze(p,0,0,[(3.6*k,1.3,1.3),(3.72*k,1.16,1.16),(4.25*k,1.06,1.06),(4.33*k,1.3,1.3),(4.4*k,1.3,1.3)],'Verdigris')
    for j in range(4):
        a=j*pi/2
        def at(u,v,z):
            return u*cos(a)+v*sin(a),u*sin(a)-v*cos(a),z*k
        p.face([at(.36*cos(i*pi/6),.6,3.98+.36*sin(i*pi/6)) for i in range(12)],'Clock dial')
        for u in (-.25,.25):
            p.block(*at(u,.61,2.85),*((.2,.05) if j%2==0 else (.05,.2)),.8*k,'Cast shadow')
    lathe(p,0,0,[(4.4*k,.27),(5.1*k,.27)],'Cast shadow',8)
    for i in range(10):
        a=i*pi/5+.1
        p.vertical(.48*cos(a),.48*sin(a),4.4*k,5.08*k,.062,'Verdigris',n=6)
    lathe(p,0,0,[(z*k,r) for z,r in ((5.05,.62),(5.17,.64),(5.2,.56),(5.4,.52),(5.58,.4),(5.72,.22))],'Verdigris',12)
    lathe(p,0,0,[(5.7*k,.17),(5.95*k,.17)],'Sandstone trim',8)
    lathe(p,0,0,[(z*k,r) for z,r in ((5.93,.25),(6.02,.2),(6.15,.09),(6.45,.02))],'Verdigris',8)
    lathe(p,0,0,[(6.42*k,.02),(6.5*k,.075),(6.58*k,.02),(h,.01)],'Gold leaf',6)
    return p


def koehlbrand(a,b,h=5.4):
    """The Köhlbrand bridge between two (x, d) piers: needle pylons, fans of cables, long ramps."""
    p=city_parts()
    tone='7fa0b4'
    span=hypot(b[0]-a[0],b[1]-a[1])
    u,v=(b[0]-a[0])/span,(b[1]-a[1])/span
    low=min(town.ground(*a),town.ground(*b))
    deck=.4*h
    def at(t,o,z):
        """t along the deck from the first pylon, o across it, z above the port."""
        away=max(0,-t,t-span)
        side=o+max(0,away-.45*span)**1.6*.16
        return a[0]+u*t-v*side,a[1]+v*t+u*side,low+z
    def road(t):
        away=max(0,-t-.4*span,t-1.4*span)/(1.25*span)
        return deck*max(0,1-away**1.3)
    n=44
    line=[(k/n*4.3-1.65)*span for k in range(n+1)]
    for t,q in zip(line,line[1:]):
        p.add([at(t,-.3,road(t)),at(q,-.3,road(q)),at(q,.3,road(q)),at(t,.3,road(t)),
               at(t,-.3,road(t)-.17),at(q,-.3,road(q)-.17)],[(0,1,2,3),(4,5,1,0)],'c3d0d6')
    for t in line[::2]:
        z=town.ground(*at(t,0,0)[:2])-low
        if not -.45*span<t<1.45*span and road(t)>z+.3:
            p.tube(at(t,0,z-.3),at(t,0,road(t)-.1),.09,'b9b4ab',n=4)
    for t in (0,span):
        z=town.ground(*at(t,0,0)[:2])-low
        for o in (-.42,.42):
            p.tube(at(t,o,z-.3),at(t,o*.9,deck),.11,tone,.1,n=5)
            p.tube(at(t,o*.9,deck),at(t,0,.84*h),.1,tone,.08,n=5)
            for j in range(1,8):
                for g in (-1,1):
                    p.tube(at(t,.1*o,h*(.71+.034*j)),at(t+g*span*.066*j,o*.6,deck),.018,'dfe6e8',n=3)
        p.tube(at(t,0,.82*h),at(t,0,h),.09,tone,.035,n=6)
        p.block(*at(t,0,h),.12,.12,.12,bd._spark('ff4a30',9.))
    return p


def dock(l=5.2):
    """A floating dock of Blohm+Voss with a freighter in it."""
    p=bd.ship(.82*l,'cargo',hull='8a3a30')
    p.vs=[(x,y,z+.12*l) for x,y,z in p.vs]
    p.block(0,0,.03*l,l,.34*l,.09*l,'5b6e7c')
    for s in (-1,1):
        p.block(0,s*.15*l,.16*l,l,.045*l,.26*l,'6d8496')
        for x in (-.32,.1,.36):
            p.block(x*l,s*.15*l,.31*l,.05*l,.03*l,.05*l,'d9dcd8')
    p.block(0,-.174*l,.2*l,.62*l,.004*l,.075*l,'eef0ec')
    return p


def boxes(w,rows,tiers):
    """Stacks of containers."""
    p=city_parts()
    for i in range(round(w/.62)):
        for j in range(rows):
            for k in range(port.randint(1,tiers)):
                p.block((i+.5)*.62-w/2,j*.36,.13+k*.26,.58,.26,.25,port.choice(('b5502f','3f6d8a','c9a23c','5f7f57','8d8a86','a23a35','d8d2c6')))
    return p


def landing_stages():
    """St Pauli Landungsbrücken: tuff arcades, green domes and the clock tower of the tide gauge."""
    p=city_parts()
    p.block(.4,0,.42,4.6,.9,.84,'cdb698')
    frieze(p,.4,0,[(.84,4.75,1.),(1.18,4.3,.35)],'Verdigris')
    for i in range(11):
        p.block(-1.7+.42*i,-.46,.36,.2,.03,.5,'Cast shadow')
    for x in (-.9,2.2):
        p.block(x,0,.6,.8,1.1,1.2,'cdb698')
        lathe(p,x,0,[(1.2,.44),(1.38,.42),(1.6,.3),(1.75,.12),(1.98,.02)],'Verdigris',10)
    p.block(-2.35,0,1.15,.62,.62,2.3,'c2a98a')
    for a in (0,pi/2):
        p.face([(-2.35+.2*cos(t*pi/5)*cos(a)-.33*sin(a),-.33*cos(a)-.2*cos(t*pi/5)*sin(a),1.95+.2*sin(t*pi/5)) for t in range(10)],'Clock dial')
    frieze(p,-2.35,0,[(2.3,.76,.76),(2.42,.62,.62)],'Verdigris')
    lathe(p,-2.35,0,[(2.42,.36),(2.62,.34),(2.86,.2),(3.02,.07),(3.4,.01)],'Verdigris',8,pi/8)
    return p


def windjammer(l=4.4):
    """Rickmer Rickmers: a green steel hull with a white band and three masts of bare yards."""
    p=city_parts()
    plan=((-.5,-.05),(-.42,-.07),(.25,-.07),(.42,-.035),(.52,0),(.42,.035),(.25,.07),(-.42,.07),(-.5,.05))
    for z,h,k,m in ((-.03,.055,.95,'8f3a2e'),(.025,.045,.98,'2f6b52'),(.07,.022,1.,'efe9dc')):
        p.add([(x*l*k,y*l*k,c*l) for c in (z,z+h) for x,y in plan],
              [(i,(i+1)%9,(i+1)%9+9,i+9) for i in range(9)]+[tuple(range(9,18))],m)
    for x,h in ((.24,.6),(-.02,.64),(-.28,.54)):
        p.vertical(x*l,0,.08*l,h*l,.011*l,'d8b98a',.004*l,n=5)
        for z,w in ((.24,.17),(.35,.145),(.45,.115),(.53,.08)):
            if z<h-.03:
                p.tube((x*l,-w*l*.72,z*l),(x*l,w*l*.72,z*l),.0055*l,'e9dcc0',n=4)
        for y in (-.07,.07):
            p.tube(((x-.05)*l,y*l,.09*l),(x*l,0,(h-.08)*l),.003*l,'5b5450',n=3)
    for a,b in (((.24,.58),(-.02,.42)),((-.02,.62),(-.28,.4)),((.24,.58),(.64,.15))):
        p.tube((a[0]*l,0,a[1]*l),(b[0]*l,0,b[1]*l),.003*l,'5b5450',n=3)
    p.tube((.45*l,0,.08*l),(.66*l,0,.16*l),.009*l,'d8b98a',n=4)
    return p


def marina(a,b,x0,x1,d):
    """A pontoon with moored yachts, their sails stowed."""
    p=city_parts()
    p.block((x0+x1)/2,0,.12,x1-x0,.34,.16,'c4ad8c')
    x=x0+.5
    while x<x1-.3:
        for s in (-1,1):
            l=a.uniform(.95,1.45)
            y=s*(.24+l/2)
            hull=a.choice(('f4efe4','f4efe4','31577e','8f3a2e','d9e0e0'))
            deck=[(x+u*l,y-s*v*l) for u,v in ((-.14,.46),(.14,.46),(.15,.02),(0,-.54),(-.15,.02))]
            if s<0:
                deck.reverse()
            p.add([(u,v,z) for z in (-.05,.2) for u,v in deck],
                  [(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)]+[tuple(range(5,10))],hull)
            p.block(x,y+s*.02*l,.24,.15*l,.3*l,.09,'c9b18d')
            p.vertical(x,y-s*.08*l,.2,.2+1.25*l,.022,'f6f1e6',.012,n=4)
            p.tube((x,y-s*.08*l,.42),(x,y+s*.32*l,.42),.022,b,n=4)
        x+=a.uniform(.72,.98)
    for i in range(7):
        p.block(x0+.6+1.35*i,-.02,.55,.07,.07,.07,bd._spark('ffcf8c',5.))
    afloat(p,0,d,0.,haze=.03)


def landmark(b,u,top,turn=0.,**look):
    town.put(b,*town.spot(u,top),turn,**look)


def afloat(b,x,d,turn,haze=None,flood=0.):
    """Ships are models, not part of the painted river, because the quays behind them are too."""
    bd.put(b,'Elbe • Schiff',x,d,sea.ground(x,d),turn,haze=sea.air(d)+.04 if haze is None else haze,flood=flood)


port=Random(4711)
elbphilharmonie((-10.3,56,town.ground(-10.3,56)-1.82))
town.reserve(-9.9,56.2,9.4,5.6)
town.put(katharinen(),8.75,51.3,-.3,name='St. Katharinen',flood=.3,haze=.03)
town.put(nikolai(),14.3,56.5,-.25,name='Mahnmal St. Nikolai',flood=.28,haze=.06)
town.put(michel(),6.7,72.,-.35,name='Hauptkirche St. Michaelis',flood=.32,haze=.12)
town.put(landing_stages(),7.5,66.2,.1,name='St. Pauli Landungsbrücken',flood=.3,haze=.1)
landmark(bd.tv_tower(5.9,pods=2,pod=.56,wide=1.25),8.1,.4015,name='Heinrich-Hertz-Turm',haze=.2)
landmark(bd.church(8.2,wall='a8553c',roof='6f8f80',cap='copper',head='needle',storeys=4),11.6,.4195,-.4,name='St. Petri',flood=.3)
landmark(bd.church(7.4,wall='a8553c',roof='5b6068',cap='copper',head='spire',storeys=4),17.2,.42,.5,name='St. Jacobi',flood=.3)
bd.put(koehlbrand((-18.4,104.),(-26.6,112.)),'Köhlbrandbrücke',0,0,0,haze=.17,flood=.2)
for x,d in ((-18.4,104.),(-26.6,112.)):
    town.reserve(x,d,1.6,1.6)
# Container bridges on the quays across the river, with ships and stacks beside them.
for x,d,h,tone,turn,raised in ((-47,76.6,6.,'3c6e8f',.12,True),(-43.4,76.6,6.,'3c6e8f',.12,False),(-39.8,76.6,6.,'3c6e8f',.12,True),
        (-34,76.6,5.6,'c2503a',.1,False),(-30.6,76.6,5.6,'c2503a',.1,True),(-27.2,76.6,5.6,'c2503a',.1,False),
        (-5.7,88.,5.2,'c2503a',-.1,True),(-3.7,95.,5.,'3c6e8f',-.1,False),(-2.6,103.,4.7,'c2503a',-.06,True)):
    town.put(bd.crane(h,'harbour',tone=tone,raised=raised),x,d,turn-(.72 if x<-9 else 0),name='Containerbrücke',haze=.13 if x<-9 else .2,flood=.14 if x<-9 else .3)
for x,d,w in ((-45,80.5,7),(-37,80,5),(-31,80.5,6),(-23.5,79,3.6),(-9.4,79.4,4.4),(-8.6,93,3.6),(-7.2,100,3),(-6.4,107,3)):
    town.put(boxes(w,3,4),x,d,.12,name='Containerlager')
town.put(bd.crane(3.9,'slewing',tone='5e8a86'),-5.5,77.6,2.6,name='Blohm+Voss • Kran',flood=.25,haze=.13)
town.put(bd.crane(3.6,'slewing',tone='5e8a86'),-4.6,84.2,.5,name='Blohm+Voss • Kran',flood=.25,haze=.16)
afloat(dock(),-3.3,81.2,1.2,flood=.3)
afloat(bd.ship(9.,'container',hull='2c4f74'),-40,72.6,.02)
afloat(bd.ship(8.4,'cruise',hull='f0ece4'),-25.5,64.2,.03)
afloat(windjammer(4.2),3.2,67.4,.95)
afloat(windjammer(3.2),-7.6,49.6,.06)
afloat(bd.ship(6.2,'container',hull='31577e'),1.3,92.5,4.35)
afloat(bd.ship(2.5,'ferry',hull='d8a93a'),-1.4,70.6,2.75)
afloat(bd.ship(1.7,'tug'),.7,78.6,4.4)
afloat(bd.ship(1.9,'ferry',hull='b23c31'),-2.7,47.2,1.9)
afloat(bd.ship(1.3,'sail'),1.7,61.2,.5)
marina(port,'31577e',-5.,4.4,55.5)


for (x,d),(u,v) in zip(fairway,fairway[1:]):
    if 74<d<118:
        for w in (-6.9,6.9):
            w*=1.-.45*(d-74)/44
            town.spark(x-(v-d)/hypot(u-x,v-d)*w,d+(u-x)/hypot(u-x,v-d)*w,1.2)
for i in range(8):
    town.spark(-14.6+1.35*i,52.2,1.1)


def quarters(x,d):
    if offing(fairway,x,d)>0:
        return 'industry'
    if d>35 and x<0 and d<75:
        return None
    if 35<d<48 and x<5:
        return None
    if d>103 and x<13:
        return 'park'
    if d<76 and x<14:
        return 'old'
    return town.rng.choice(('quarter','quarter','quarter','quarter','park') if d<80 else ('quarter','quarter','villas','park'))


def ashore(x,d):
    return d>(36 if abs(x)<9.4 else 39 if abs(x)<19.8 else 17)


# HafenCity: brick, glass and pale stone in rows down to the river, and a promenade of trees.
cubes=Random(812)
for j,(d,x0,x1) in enumerate(((41.5,-50,-20),(46.4,-52,-17),(51.4,-54,-17.5),(56.4,-56,-17))):
    x=x0+j*1.3
    while x<x1:
        w=cubes.uniform(2.5,3.8)
        h=cubes.uniform(1.7,2.9) if d<56 else cubes.uniform(1.4,2.1)
        if town.free(x+w/2,d,w,2.5,.05):
            style,tone=cubes.choice((('stone','c98a6c'),('stone','a95f47'),('ribbon','d9d6cf'),('glass','6f8ea3'),('stone','d8bd9c'),('fins','b9a892'),('stone','8c4c3c'),('glass','5d8791')))
            town.put(bd.skyscraper(h,w,2.5,style=style,tone=tone,pitch=.32,storey=.42,podium=False,lit=.42),x+w/2,d,.05,name='HafenCity')
        x+=w+cubes.uniform(.9,1.7)
town.put(bd.skyscraper(4.3,2.2,style='round',tone='e6e2d8',pitch=.32,storey=.4,podium=False,lit=.45),-24.5,59.4,.2,name='Marco-Polo-Tower')
for i in range(34):
    town.tree(-56+1.25*i,60.4,.36*cubes.uniform(.8,1.2))
town.fill(quarters,where=ashore,walls=('ecdfc8','e2c9a4','d9b592','c98a6a','efe6d8','d8cbb8','b96a50'),
          roofs=('5f8578','55606c','a65a41','8c4c3a','4a5662'),roof=('gable','mansard','hip'),lamps=5,lit=.35,paving='b3a28c')
town.stats()
# Ground below the ragged edge of the first streets.
for s in (-1,1):
    edges=[(34.6,10.2 if s>0 else 19.6),(41,10.2 if s>0 else 19.6),(50,10.6 if s>0 else 19.6),(62,12. if s>0 else 19.6)]
    mesh('Hamburg • ground',[xyz(s*x,d,town.ground(0,d)-.09) for d,a in edges for x in (a,64)],
         [(2*i,2*i+1,2*i+3,2*i+2)[::s] for i in range(3)],bd._matter('b3a28c',town.haze,town.sky,shade=.82,grain=.8))
bd.hills('Harburger Berge',[(-34,1.),(-25,1.25),(-20,1.5),(-16.4,1.15),(-13,1.4),(-9.5,1.1),(-6.5,.75),(-3.5,.4),(-1.5,.12),(.5,-.1),(34,-.2)],
         d=165.,foot=.3885,haze=.52,lights=16)
bd.hills('Elbhang',[(-34,-.2),(1.8,-.2),(3.4,.1),(5.4,.42),(9,.62),(13,.5),(18,.75),(24,.6),(34,.7)],
         d=155.,foot=.3892,haze=.45,seed=5,lights=24)

group('16  •  Terrace and linden walks')
for x,d,h,spread in [(-3.828,1.068,4.038,.922),(3.23,-.387,3.442,.907),
                     (-3.86,5.611,3.198,.915),(4.24,2.179,2.964,.877),
                     (-3.307,12.723,5.216,1.18),(2.266,13.47,5.362,1.093),
                     (-3.353,21.468,4.927,.952),(3.428,21.551,5.333,1.18),
                     (-3.31,30.969,4.15,.832),(3.611,30.013,4.393,.917)]:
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
        spread=square.uniform(.864,1.12)
        if d<12:
            city_tree(x*s,d,grade,height,spread,well=d<0)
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


group('19  •  Vor dem Schloss')
# The basin between the viewer and the peninsula. In the lower left corner a quay head
# with its hand crane, the dockers' canteen and a landing stage, on the right an old
# Elbe sailing barge at her dolphins, and between them launches, lighters and rowers.
hafen=Random(1888)
for name_,tone,rough,metal,grain_,share in [
        ('Kaigranit','cfc6b6',.72,0,('a59c8d',(3.,3.,2.),.012),.6),
        ('Kaifuß','3b4238',.55,0,('20261f',(5.,5.,2.),.03),.4),
        ('Dalbenholz','7a5a3d',.8,0,('4a3524',(6.,6.,.8),.02),.4),
        ('Dalben nass','352c25',.5,0,('1c1815',(6.,6.,.8),.02),.4),
        ('Gusseisen','2b3236',.45,.5,None,.3),
        ('Krangrün','2f6656',.42,.3,('1f4a3e',(2.,2.,2.),.006),.6),
        ('Kranrot','c23b2a',.42,.2,None,.5),
        ('Jute','cda871',.86,0,('9c7a48',(9.,9.,9.),.02),.5),
        ('Jute dunkel','b18b57',.86,0,('83643a',(9.,9.,9.),.02),.5),
        ('Kistenholz','cf9a5e',.72,0,('9b6a38',(2.,2.,12.),.01),.6),
        ('Fassholz','96602f',.6,0,('6b4020',(9.,9.,1.),.008),.5),
        ('Pontonstahl','2a3f50',.45,.3,None,.5),
        ('Stegplanke','c6a377',.72,0,('967349',(3.,3.,3.),.008),.55),
        ('Stegplanke hell','d8bb92',.72,0,('ab8659',(3.,3.,3.),.008),.55),
        ('Stegplanke grau','ab9880',.74,0,('7d6c58',(3.,3.,3.),.008),.55),
        ('Barkassenblau','17395c',.3,.25,('0f2a47',(1.,1.,3.),.004),.7),
        ('Barkassenrot','bd3427',.34,.2,('93271d',(1.,1.,3.),.004),.7),
        ('Unterwasserrot','8c3226',.5,.05,None,.5),
        ('Bootsweiß','f8f1e2',.36,.05,('e4d9c4',(1.3,2.,4.),.003),.7),
        ('Mahagoni','a5592c',.27,.1,('733818',(1.2,8.,10.),.004),.6),
        ('Decksholz','d3a878',.6,0,('a97f52',(1.1,9.,9.),.004),.6),
        ('Reifen','20211f',.85,0,None,.3),
        ('Markise rot','cf4030',.76,0,('a93024',(3.,3.,2.),.004),.6),
        ('Ewer Teer','372c26',.6,0,('221a16',(1.1,2.,7.),.01),.6),
        ('Ewer Grün','2f7a58',.42,.08,None,.6),
        ('Lohe','a4492a',.82,0,('7d331b',(2.,2.,1.4),.008),.6),
        ('Lohe hell','b75a35',.82,0,('8f4022',(2.,2.,1.4),.008),.6),
        ('Persenning','4d6b57',.8,0,('35503f',(2.,2.,2.),.01),.5),
        ('Tau','d9c092',.7,0,None,.3),
        ('Kaffeeziegel','b75a3a',.7,0,('8a3f28',(2.1,2.7,1.1),.012),.7),
        ('Wartehausglas','86a9b4',.12,.35,None,.4),
        ('Waggonbraun','7d4630',.7,0,('573020',(8.,8.,1.),.01),.6),
        ('Waggondach','8d9296',.6,.2,('6d7276',(3.,3.,3.),.006),.5),
        ('Gischt','cbd9db',.5,0,None,.3),
        ('Gischt blass','87a2ad',.5,0,None,.3),
        ('Gischt fein','547686',.5,0,None,.3)]:
    surface(name_,tone,rough,metal,grain_)['bake_density']=share
city_paving(surface('Kopfstein','958577',.8,texture=('6b5d52',(5.,5.,3.),.02)),.25,.15)['bake_density']=.6
city_bond(surface('Kaimauer','a9563b',.74,texture=('7c3a28',(2.1,2.74,1.138),.014)))['bake_density']=.7
city_bond(material('Kaffeeziegel'))
def fugen(name,breit,hoch,fuge,zweiter,tief):
    """Wider joints and stronger tones than the kit gives to walls farther off."""
    muster=next(n for n in material(name).node_tree.nodes if n.type=='TEX_BRICK')
    for slot,value in (('Brick Width',breit),('Row Height',hoch),('Mortar Size',fuge),('Mortar Smooth',.35),('Color2',color(zweiter)),('Mortar',color(tief))):
        muster.inputs[slot].default_value=value
fugen('Kopfstein',.31,.2,.017,'b3a79b','4a4038')
fugen('Kaimauer',.36,.13,.0105,'b48a7c','6a4a42')
fugen('Kaffeeziegel',.3,.108,.009,'bb9385','71524a')
surface('Lichterkette','ffd894',.3,glow=6.2)['bake_density']=.4


def nachtglas(name,glass,light,**levels):
    """Glass with its own colour by day, lit from inside after sunset."""
    m=surface(name,light,.25,.12,glow=1.)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=color(glass)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',levels[phase],frame)
    m['bake_density']=.6


nachtglas('Bootsfenster','4d6a78','ffc26e',day=.01,evening=.4,dusk=1.4,night=1.5,dawn=.25)
nachtglas('Kaffeefenster','6d5a43','ffb95e',day=.05,evening=1.1,dusk=2.1,night=2.2,dawn=.5)
jacken=('f3c32f','23425f','bb3b2e','ece5d4','4d7f79','da7a30','6f8191','313c4a','cdb88d','8d4d3c','e9a13b','5c7f9e')
hosen=('2d3747','4b4139','707b87','35506f','bca685','252a30')
gesichter=('e2ab81','d49a6b','c58a60','a86c44','ecc09a','885a3f')
haare=('3b2b25','2b2321','6d4932','b08850','938c84','4b362c')


def meter(d):
    return .46+.05*min(1.,max(0.,(-12.-d)/40.))


def welle(x,d):
    """Height of the water, as in the fleet above."""
    shear=.57*sin(.81*x+.59*d)+.97*cos(.45*x-.63*d)
    z=.0131*sin(.747*x+1.816*d+shear)+.007*cos(1.374*x-3.537*d-.377*shear)
    z+=.0041*sin(7.91*d+.788*x+.761*shear)+.002*cos(12.45*d+2.496*x+shear)
    return z*(.21+.79*min(1,max(0,(-d+6)*.051)))


class Deck(city_parts):
    """Axes of a boat or a quay in a shared batch, in units of k: u ahead, v to port, w up.
    Heel lifts the port side, pitch the bow."""
    def __init__(self,into,x,d,z=0.,turn=0.,k=1.,heel=0.,pitch=0.):
        super().__init__()
        self.into,self.origin=into,(x,d,z)
        c,s,a,b,e,f=cos(turn),sin(turn),cos(heel),sin(heel),cos(pitch),sin(pitch)
        self.axes=[(k*(c*i-s*j),k*(s*i+c*j),k*h) for i,j,h in ((e,0,f),(-b*f,a,b*e),(-a*f,-b,a*e))]

    def place(self,u,v,w):
        return tuple(o+u*i+v*j+w*h for o,i,j,h in zip(self.origin,*self.axes))

    def where(self,u,v,w=0.):
        p=self.place(u,v,w)
        return self.into.where(*p) if isinstance(self.into,Deck) else p

    def add(self,vs,fs,m):
        self.into.add([self.place(*p) for p in vs],fs,m)

    def haut(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def leib(self,ringe,m):
        """A closed body through rings with the same number of points."""
        self.haut(ringe,m,True)
        self.face(ringe[0][::-1],m)
        self.face(ringe[-1],m)

    def säule(self,rows,m,n=6):
        """Rings of (u, v, w, radius along u, radius along v), from below."""
        kreis=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.leib([[(u+a*c,v+b*s,w) for c,s in kreis] for u,v,w,a,b in rows],m)

    def spindel(self,rows,m,n=7):
        """Rings of (u, v, w, half width, half height), from the tail."""
        kreis=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
        self.leib([[(u,v+a*c,w+b*s) for c,s in kreis] for u,v,w,a,b in rows],m)

    def leine(self,path,r,m,n=4):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)


def mensch(q,u,v,w,turn=0.,sitzt=False,h=None,jacke=None,hose=None,hut=None,arme=True):
    """Somebody who stands at height w or sits on a seat of that height and looks along turn."""
    f=Deck(q,u,v,w,turn,h or hafen.uniform(1.6,1.86))
    gesicht,jacke,hose=hafen.choice(gesichter),jacke or hafen.choice(jacken),hose or hafen.choice(hosen)
    if sitzt:
        for s in (-1,1):
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.054,hose,.045,5)
            f.tube((.25,s*.07,.065),(.275,s*.065,-.21),.042,hose,.032,5)
    else:
        schritt=hafen.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*schritt,s*.055,0),(0,s*.05,.48),.038,hose,.057,5)
    z=-.42*sitzt
    f.säule([(0,0,z+.42,.082,.108),(0,0,z+.58,.072,.095),(.006,0,z+.76,.076,.13),(0,0,z+.84,.036,.052)],jacke,5)
    for s in (-1,1) if arme else ():
        f.tube((0,s*.125,z+.79),(hafen.uniform(.02,.17),s*.155,z+.51),.036,jacke,.026,4)
    f.säule([(.012,0,z+.82,.03,.032),(.02,0,z+.89,.056,.051),(.016,0,z+.96,.043,.04)],gesicht,5)
    f.säule([(-.013,0,z+.88,.058,.059),(-.004,0,z+.955,.061,.059),(0,0,z+1.005,.03,.03)],hut or hafen.choice(haare),5)
    return f


def gast(q,u,v,w,turn=0.):
    """A passenger on a bench, seen from above: shoulders, head and knees."""
    f=Deck(q,u,v,w,turn,hafen.uniform(1.62,1.82))
    f.säule([(0,0,0,.08,.11),(0,0,.3,.076,.135),(0,0,.42,.034,.05)],hafen.choice(jacken),5)
    f.block(.15,0,.05,.26,.2,.09,hafen.choice(hosen))
    f.säule([(.015,0,.41,.045,.045),(.02,0,.48,.055,.052),(.015,0,.54,.045,.042)],hafen.choice(gesichter),5)
    f.säule([(-.012,0,.47,.058,.06),(-.004,0,.54,.06,.058),(0,0,.59,.03,.03)],hafen.choice(haare),5)


def rumpf(q,plan,gänge,fall=lambda u,w: 0.):
    """A hull with its bow at +u. plan lists (u, half beam) from the stern. The strakes run up from the keel as
    (share of the beam, height, paint of the strake above). The last pair is the inside of the bulwark."""
    gänge=[(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in gänge]
    rows=[[[(u+fall(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in gänge]
    for i,(a,b,(_,_,m)) in enumerate(zip(rows,rows[1:],gänge)):
        q.haut([a[0],b[0]],m)
        q.haut([b[1],a[1]],m)
        if i<len(gänge)-2:
            q.face([a[0][0],b[0][0],b[1][0],a[1][0]],m)
            q.face([a[1][-1],b[1][-1],b[0][-1],a[0][-1]],m)


def breite(plan):
    return lambda u: next((b+(c-b)*(u-a)/(e-a) for (a,b),(e,c) in zip(plan,plan[1:]) if u<=e),plan[-1][1])


class Gischt:
    """White water in slivers that follow the waves. Those that touch lie at heights of their own."""
    def __init__(self):
        self.b,self.lage=city_parts(),[]

    def strich(self,x,d,l,w,a,ton):
        nah={h for u,v,r,h in self.lage if hypot(x-u,d-v)<l+r}
        rang=next(h for h in range(99) if h not in nah)
        self.lage.append((x,d,l,rang))
        c,s=cos(a),sin(a)
        rim=[(x+l*u*c-w*v*s,d+l*u*s+w*v*c) for u,v in ((-1,0),(0,-1),(1,0),(0,1))]
        z=max(welle(x,d),sum(welle(*p) for p in rim)/4)+.017+.0065*rang
        self.b.add([(*p,z) for p in rim],[(0,1,2,3)],('Gischt','Gischt blass','Gischt fein')[min(2,max(0,int(3*ton)))])

    def draw(self,name):
        ob=self.b.draw(name,0,0,0)
        ob.visible_shadow=ob.visible_glossy=False


def kielwasser(name,x,d,turn,L,B,n=60,k=1.,bug=1.):
    """Broken water at the stem, two waves that open out and a churned trail that thins out astern."""
    r,f=Random(round(100*L+n)),Gischt()
    def strich(u,v,t,l,w,a):
        f.strich(*move(x,d,turn,u,v),l,w,turn+a,t)
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.5*t)*r.uniform(.6,1.3)*k
            strich((.4-2.*t)*L,s*B*(.3+1.5*t**.85)*bug+r.uniform(-.08,.08)*(.4+t)*B,1.2*t+r.uniform(-.05,.2),.36*e,(.036+.016*t)*e,pi-s*atan2(1.5*B*bug,2.*L)+r.uniform(-.12,.12))
    for i in range(round(3.4*n)):
        t=r.random()**1.35
        e=(1-.55*t)*r.uniform(.5,1.2)*k
        strich(-.5*L-2.2*L*t,B*r.uniform(-.34,.34)*(1+.5*t),1.25*t+r.uniform(-.15,.3),.27*e,.05*e,r.uniform(-.16,.16))
    f.draw(name)


def flagge(name,x,d,z,l,h,turn,ton,n=6,spitz=0.):
    """A flag with its hoist at (x, d) and its top at z, blown out along turn. A pennant narrows by the share spitz."""
    b,c,s=city_parts(),cos(turn),sin(turn)
    def at(i,j):
        t=i/n
        welle_=.075*l*t*sin(6.6*t+.8*j/n)
        return x+c*l*t-s*welle_,d+s*l*t+c*welle_,z-h*(.5+(j/n-.5)*(1-spitz*t))-.12*l*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],ton(i,j))
    b.draw(name,0,0,0)['breeze']=1.


# The white castle with its gate and towers on red, as far as nine by nine pieces of cloth can show it.
burg=('.........','.........','...#.#...','.#.###.#.','.#######.','.###.###.','.###.###.','.........','.........')
hammaburg=lambda i,j: 'f7f0e2' if burg[j][i]=='#' else 'c9302a'


def kette(q,a,b,tief,n,r=.1):
    """Bulbs on a wire between two points."""
    a,b=Vector(a),Vector(b)
    at=lambda t: a.lerp(b,t)-up*4*tief*t*(1-t)
    m=max(4,round(n/3))
    q.leine([at(i/m) for i in range(m+1)],.022,'Gusseisen',3)
    for i in range(n):
        p=at((i+.5)/n)-up*.1
        q.add([p+up*r,p-up*r,*(p+Vector((.9*r*cos(t*pi/2),.9*r*sin(t*pi/2),0)) for t in range(4))],
              [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],'Lichterkette')


def ring_(q,u,v,w,r,m='Bootsweiß',m2='Life ring',turn=0.):
    """A life ring that hangs upright and shows its face along -v."""
    f=Deck(q,u,v,w,turn)
    for i in range(8):
        a,c=i*pi/4,(i+1)*pi/4
        f.haut([[(R*r*cos(t),y*r,R*r*sin(t)) for t in (a,c)] for R,y in ((.5,-.1),(.75,-.25),(1.,-.1),(.75,.15))],m if i%2 else m2)


def möwe(q,u,v,w,turn=0.,k=1.):
    """A gull that rests, head at +u."""
    f=Deck(q,u,v,w,turn,k)
    f.spindel([(-.34,0,.14,.015,.02),(-.2,0,.15,.06,.05),(0,0,.16,.1,.09),(.14,0,.2,.07,.075),(.2,0,.27,.045,.05)],'Bootsweiß',6)
    f.spindel([(.15,0,.3,.05,.05),(.23,0,.31,.05,.05),(.28,0,.3,.02,.02)],'Bootsweiß',5)
    f.tube((.27,0,.3),(.36,0,.285),.018,'Flag gold',.006,4)
    for s in (-1,1):
        f.face([(.1,s*.09,.22),(-.1,s*.12,.2),(-.42,s*.03,.16),(-.12,s*.05,.255)][::s],'Lead')
        f.tube((.0,s*.04,0),(.0,s*.04,.1),.012,'Flag gold',n=3)


def sack(q,u,v,w,turn=0.,m='Jute',k=1.):
    f=Deck(q,u,v,w,turn,k)
    f.spindel([(-.47,0,.15,.13,.05),(-.28,0,.16,.29,.16),(.27,0,.16,.3,.16),(.47,0,.15,.14,.05)],m,5)


def sackstapel(q,u,v,w,nu,nv,lagen,turn=0.):
    """Sacks laid crosswise in layers that shrink towards the top."""
    f=Deck(q,u,v,w,turn)
    for l in range(lagen):
        for i in range(nu-l//2):
            for j in range(nv-(l+1)//2):
                f_u,f_v=(i-(nu-l//2-1)/2)*.95,(j-(nv-(l+1)//2-1)/2)*.6
                sack(f,f_u+hafen.uniform(-.05,.05),f_v+hafen.uniform(-.04,.04),.27*l,hafen.uniform(-.09,.09),'Jute' if hafen.random()<.6 else 'Jute dunkel')


def kiste(q,u,v,w,a,b,h,turn=0.):
    f=Deck(q,u,v,w,turn)
    f.block(0,0,h/2,a,b,h,'Kistenholz')
    for s in (-1,1):
        f.block(s*(a/2-.06),0,h/2+.01,.1,b+.06,h+.03,'Fassholz')


def fass(q,u,v,w,k=1.,liegt=False,turn=0.):
    f=Deck(q,u,v,w,turn,k)
    if liegt:
        f.spindel([(-.46,0,.34,.25,.25),(-.16,0,.34,.33,.33),(.16,0,.34,.33,.33),(.46,0,.34,.25,.25)],'Fassholz',8)
        for z in (-.36,.3):
            f.tube((z,0,.34),(z+.06,0,.34),.31,'Gusseisen',n=8)
        return
    f.säule([(0,0,z,r,r) for z,r in ((0,.25),(.3,.33),(.62,.33),(.92,.25))],'Fassholz',8)
    for z in (.12,.74):
        f.vertical(0,0,z,z+.06,.312,'Gusseisen',n=8)


def dalben(q,h=3.6,kopf=True):
    """Posts driven into the bed of the harbour and bound with an iron band."""
    for i in range(6):
        a=i*pi/3+.3
        unten,oben=Vector((.62*cos(a),.62*sin(a),-1.5)),Vector((.24*cos(a),.24*sin(a),h*(.9+.05*(i%3))))
        mitte=unten.lerp(oben,(1.5+.45)/(oben[2]+1.5))
        q.tube(unten,mitte,.2,'Dalben nass',.19,5)
        q.tube(mitte,oben,.19,'Dalbenholz',.17,5)
    q.vertical(0,0,0,h*1.14,.19,'Dalbenholz',.18,6)
    if kopf:
        q.vertical(0,0,h*1.14,h*1.19,.23,'Bootsweiß',.1,7)
    q.vertical(0,0,h*.74,h*.8,.54,'Gusseisen',.52,9)


def barkasse(q,farbe='Barkassenblau',offen=True,besatz=.62):
    """A harbour launch of 17 metres: tyres along her sides, a glazed wheelhouse, benches under a striped roof or a closed saloon."""
    plan=[(-8.3,1.3),(-7.7,1.7),(-6.2,2.02),(-3.2,2.18),(1.,2.18),(4.,1.98),(6.1,1.5),(7.7,.82),(8.5,.3),(8.8,.05)]
    livet=lambda u: 1.2+.62*max(0.,(u-1.)/7.8)**2+.14*max(0.,(-u-4.)/4.3)**2
    b=breite(plan)
    fall=lambda u,w: (w-livet(u))*(.55*max(0.,(u-3.)/5.8)**1.4-.3*max(0.,(-u-5.)/3.3))
    rumpf(q,plan,[(.45,-.5,'Unterwasserrot'),(.9,.1,'Bootsweiß'),(.92,.2,farbe),(1.,lambda u:livet(u)-.42,'Bootsweiß'),(1.003,lambda u:livet(u)-.33,farbe),
                  (1.02,livet,'Mahagoni'),(1.06,lambda u:livet(u)+.02,'Mahagoni'),(1.06,lambda u:livet(u)+.1,'Mahagoni'),(.93,lambda u:livet(u)+.1,'Bootsweiß'),(.93,.6,'')],fall)
    q.haut([[(u,s*.93*b(u),.6) for u in (-8.2,-7.7,-6.2,-3.2,1.,4.,6.1)] for s in (-1,1)],'Decksholz')
    q.haut([[(u+fall(u,livet(u)),s*.93*b(u),livet(u)-.05) for u in (5.7,6.1,7.7,8.5,8.75)] for s in (-1,1)],'Decksholz')
    q.face([(5.7,-1.45,.6),(5.7,-1.45,livet(5.7)-.05),(5.7,1.45,livet(5.7)-.05),(5.7,1.45,.6)],'Bootsweiß')
    q.säule([(7.1,0,livet(7.1)-.05+z,r,r) for z,r in ((0,.16),(.3,.14),(.32,.22),(.4,.2))],'Gusseisen',7)
    for i in range(6):
        u=-6.3+2.05*i
        for s in (-1,1):
            q.tube((u,s*(b(u)+.03),.72),(u,s*(b(u)+.23),.7),.36,'Reifen',n=9)
    # The wheelhouse, large panes between white posts.
    q.block(4.2,0,1.2,2.3,2.5,1.2,'Bootsweiß')
    q.block(4.2,0,2.17,2.16,2.36,.74,'Bootsfenster')
    for u in (3.09,4.2,5.31):
        for s in (-1,1):
            q.block(u,s*1.21,2.17,.1,.09,.74,'Bootsweiß')
    for v in (-.42,.42):
        for u in (3.09,5.31):
            q.block(u,v,2.17,.08,.09,.74,'Bootsweiß')
    q.block(4.1,0,2.61,2.95,2.95,.14,'Bootsweiß')
    q.block(4.1,0,2.72,2.6,2.6,.08,farbe)
    q.vertical(4.,0,2.7,4.5,.05,'Bootsweiß',n=5)
    q.block(4.,0,3.5,.12,1.1,.1,'Bootsweiß')
    q.säule([(4.,0,z,r,r) for z,r in ((4.5,.07),(4.6,.12),(4.74,.05))],'Lichterkette',6)
    ring_(q,4.2,-1.42,1.32,.36)
    ring_(q,4.2,1.42,1.32,.36,turn=pi)
    mensch(q,3.95,.35,.75,.1,jacke='23364a')
    # Benches for the round trip through the canals.
    for i,u in enumerate((-6.7,-5.5,-4.3,-3.1,-1.9,-.7,.5,1.7)):
        for s in (-1,1):
            q.block(u,s*1.12,1.02,.44,1.36,.08,'Decksholz')
            q.block(u-.25,s*1.12,1.34,.07,1.36,.52,'Mahagoni')
            for v in (.78,1.44):
                if hafen.random()<(besatz if u>-1.3 or not offen else .55*besatz):
                    gast(q,u-.02,s*v,1.07,hafen.uniform(-.5,.5))
    if offen:
        quer=[(-2.04,2.48),(-1.25,2.78),(0,2.88),(1.25,2.78),(2.04,2.48)]
        for i in range(11):
            u,U=-7.7+.6*i,-7.7+.6*(i+1)
            m='Bootsweiß' if i%2 else 'Markise rot'
            q.haut([[(u,v,w),(U,v,w)] for v,w in quer],m)
            for s in (-1,1):
                q.face([(u,s*2.04,2.48),(U,s*2.04,2.48),(U/2+u/2,s*2.05,2.24)][::-s],m)
        for u in (-7.6,-5.45,-3.3,-1.15):
            for s in (-1,1):
                q.vertical(u,s*1.92,.7,2.52,.04,'Bootsweiß',n=4)
        for s in (-1,1):
            kette(q,(-7.6,s*2.1,2.5),(-1.15,s*2.1,2.5),.06,11,.075)
    else:
        q.block(-2.6,0,1.02,9.9,3.62,.86,'Bootsweiß')
        q.block(-2.6,0,1.84,9.7,3.46,.78,'Bootsfenster')
        for i in range(9):
            for s in (-1,1):
                q.block(-7.45+1.21*i,s*1.75,1.84,.13,.08,.78,'Bootsweiß')
        q.block(-2.6,0,2.31,10.4,4.,.16,'Bootsweiß')
        q.block(-2.6,0,2.42,9.9,3.5,.08,farbe)
        for u in (-5.9,-2.6,.7):
            q.block(u,0,2.49,1.5,1.5,.1,'Bootsfenster')
    q.tube((-8.1,0,livet(-8.1)),(-8.75,0,3.),.045,'Mahagoni',n=5)


def ewer(q):
    """An Elbe sailing barge: flat and full, leeboards on her sides, tanned sails, the main hoisted to dry."""
    plan=[(-9.4,1.2),(-8.8,1.8),(-7.4,2.3),(-5.,2.58),(0,2.66),(4.6,2.5),(7.,1.95),(8.5,1.15),(9.3,.42),(9.6,.07)]
    livet=lambda u: 1.3+.95*max(0.,(u-.5)/9.1)**2+.6*max(0.,(-u-3.)/6.4)**2
    b=breite(plan)
    fall=lambda u,w: (w-livet(u))*(.45*max(0.,(u-5.)/4.6)-.25*max(0.,(-u-7.)/2.4))
    rumpf(q,plan,[(.72,-.5,'Ewer Teer'),(.96,.4,'Ewer Teer'),(1.,lambda u:livet(u)-.52,'Bootsweiß'),(1.004,lambda u:livet(u)-.44,'Ewer Grün'),(1.02,lambda u:livet(u)-.06,'Mahagoni'),
                  (1.07,lambda u:livet(u)-.04,'Mahagoni'),(1.07,lambda u:livet(u)+.07,'Mahagoni'),(.94,lambda u:livet(u)+.07,'Ewer Grün'),(.94,lambda u:livet(u)-.48,'')],fall)
    deck=lambda u: livet(u)-.48
    q.haut([[(u+fall(u,deck(u)),k*e,deck(u)+(.06 if k==0 else 0)) for u,e in plan] for k in (-.94,0,.94)],'Decksholz')
    # Hatch under a tarpaulin, low cabin aft with lights in it, windlass, companion.
    w=deck(0)
    q.block(.2,0,w+.2,4.6,2.9,.5,'Mahagoni')
    q.leib([[(u,-1.5,w+.44),(u,-1.5,w+.52),(u,0,w+.78),(u,1.5,w+.52),(u,1.5,w+.44)] for u in (-2.2,2.6)][::-1],'Persenning')
    q.block(-5.,0,w+.42,2.7,2.7,.9,'Bootsweiß')
    q.block(-5.,0,w+.92,3.,3.,.12,'Ewer Grün')
    for u in (-5.7,-4.4):
        for s in (-1,1):
            q.block(u,s*1.36,w+.5,.7,.05,.36,'Bootsfenster')
    for v in (-.6,.6):
        q.block(-3.63,v,w+.5,.05,.6,.36,'Bootsfenster')
    q.tube((7.3,-.8,deck(7.3)+.5),(7.3,.8,deck(7.3)+.5),.2,'Mahagoni',n=8)
    for s in (-1,1):
        q.block(7.3,s*.86,deck(7.3)+.35,.3,.14,.75,'Fassholz')
    # Leeboards, pivoted at the rail and drawn up along the hull.
    for s in (-1,1):
        brett=[(2.1,1.5),(2.,1.2),(-.5,.42),(-2.,.26),(-2.75,.55),(-2.75,1.2),(-2.1,1.6),(0.,1.62)]
        v=s*2.86
        q.leib([[(u,v+e*s,w_) for u,w_ in brett][::s] for e in ((-.06,.06) if s>0 else (.06,-.06))][::-1],'Mahagoni')
        q.tube((1.7,s*2.7,1.36),(1.7,s*3.,1.36),.13,'Gusseisen',n=7)
        q.haut([[(u,v+.07*s,z) for u in (-2.6,-2.3)] for z in (.5,1.3)][::-s],'Gusseisen')
    # Spars. The hoisted mainsail hangs in soft folds between gaff and boom.
    for u,h,r in ((3.5,15.6,.19),(-7.1,10.2,.13)):
        q.tube((u,0,deck(u)),(u-.25,0,h),r,'Mahagoni',.5*r,7)
        q.tube((u-.25,0,h),(u-.27,0,h+1.3),.5*r,'Bootsweiß',.35*r,6)
        q.säule([(u-.27,0,h+1.3+z,e,e) for z,e in ((0,.08),(.09,.14),(.2,.04))],'Flag gold',6)
        for s in (-1,1):
            for e in (.5,1.2):
                q.leine([(u-.24,0,.9*h),(u-e,s*(b(u-e)-.05),livet(u-e)+.07)],.03,'Gusseisen',3)
    wind=-1.
    hals,klau,piek,schot=Vector((3.24,0,2.95)),Vector((3.2,0,10.4)),Vector((-2.7,wind,14.)),Vector((-4.7,wind*1.35,3.1))
    n,m=9,8
    def tuch(i,j):
        s,t=i/n,j/m
        p=hals.lerp(schot,s).lerp(klau.lerp(piek,s),t)
        return p+Vector((0,wind*(.5*sin(pi*s)*sin(pi*(.15+.8*t))+.09*sin(5.2*s*pi+1.2*t)*(1-.5*t)),-.1*sin(pi*s)*(1-t)))
    for i in range(n):
        for j in range(m):
            q.face([tuch(i,j),tuch(i,j+1),tuch(i+1,j+1),tuch(i+1,j)],'Lohe hell' if (i+(j>5))%3==1 else 'Lohe')
    q.tube(hals-up*.16,schot-up*.12,.11,'Mahagoni',.07,6)
    q.tube(klau+up*.12,piek+up*.16,.1,'Mahagoni',.06,6)
    q.leine([(3.26,0,14.6),piek.lerp(klau,.35)+up*.15],.028,'Gusseisen',3)
    q.leine([(3.26,0,13.2),piek.lerp(klau,.7)+up*.15],.028,'Gusseisen',3)
    # The mizzen furled on its boom over the stern, the jib on the bowsprit.
    a,c=Vector((-7.3,0,3.3)),Vector((-12.2,0,3.7))
    q.tube(a,c,.09,'Mahagoni',.05,6)
    q.spindel([(*a.lerp(c,t)+up*.24,r,r*1.15) for t,r in ((.94,.05),(.7,.15),(.35,.21),(.06,.12))],'Lohe',7)
    q.tube((8.6,0,livet(8.6)+.12),(13.4,0,3.55),.13,'Mahagoni',.07,6)
    q.spindel([(u,0,2.32+(u-8.6)*.256+.12+r,r,r) for u,r in ((9.6,.05),(10.4,.17),(11.8,.19),(13.,.06))],'Lohe hell',6)
    for p,r in (((3.3,0,14.2),(13.3,0,3.6)),((3.28,0,12.),(9.5,0,livet(9.5)+.1)),((13.3,0,3.5),(9.5,0,.5)),((-7.35,0,10.),(3.28,0,13.)),((-7.35,0,9.6),(-12.1,0,3.7))):
        q.leine([p,r],.028,'Gusseisen',3)
    # Rudder and tiller, riding light, people.
    q.block(-9.85,0,.55,.8,.12,2.1,'Ewer Teer')
    q.tube((-9.7,0,1.75),(-7.6,.35,2.35),.07,'Mahagoni',n=5)
    q.tube((3.36,0,9.1),(4.,0,9.1),.05,'Gusseisen',n=5)
    q.säule([(3.95,0,8.56+z,r,r) for z,r in ((0,.12),(.12,.2),(.34,.2),(.46,.08))],'Lichterkette',7)
    mensch(q,-8.,-.6,deck(-8.),.4,jacke='23364a',hut='22314a')
    mensch(q,2.,-1.1,w+.6,-1.4,True)
    mensch(q,1.2,-1.1,w+.6,-1.7,True)
    mensch(q,6.2,.5,deck(6.2),2.6,jacke='f3c32f')


def schute(q,ladung=0):
    """A lighter without an engine, tarred, her open hold full of goods."""
    plan=[(-8.,1.2),(-7.2,1.75),(-5.6,2.1),(0,2.2),(5.4,2.1),(7.,1.75),(7.8,1.2),(8.2,.7)]
    livet=lambda u: 1.2+.55*abs(u/8.2)**3
    b=breite(plan)
    fall=lambda u,w: .5*(w-livet(u))*(u/8.2)**3
    rumpf(q,plan,[(.8,-.5,'Ewer Teer'),(.98,.3,'Ewer Teer'),(1.,lambda u:livet(u)-.34,'Bootsweiß'),(1.004,lambda u:livet(u)-.26,'Barkassenrot'),(1.02,livet,'Dalbenholz'),
                  (1.06,lambda u:livet(u)+.02,'Dalbenholz'),(1.06,lambda u:livet(u)+.08,'Dalbenholz'),(.95,lambda u:livet(u)+.08,'')],fall)
    rand=lambda u,k,w: (u+fall(u,w),k*b(u),w)
    for us in ((-7.98,-7.2,-5.6),(5.4,7.,7.8,8.18)):
        q.haut([[rand(u,k,livet(u)+.07) for u in us] for k in (-.96,.96)],'Stegplanke')
    raum=(-5.6,-3.,0,3.,5.4)
    for s in (-1,1):
        rows=[[rand(u,s*k,livet(u)+.07) for u in raum] for k in (.96,.74)]
        q.haut(rows if s<0 else rows[::-1],'Stegplanke')
        wand=[[rand(u,s*.74,.7) for u in raum],[rand(u,s*.74,livet(u)+.3) for u in raum]]
        q.haut(wand if s>0 else wand[::-1],'Dalbenholz')
        q.haut([[rand(u,s*.76,livet(u)+z) for u in raum] for z in (.05,.3)][::1 if s<0 else -1],'Dalbenholz')
    q.haut([[rand(u,k,.72) for u in raum] for k in (-.74,.74)],'Dalbenholz')
    for u,e in ((-5.6,1),(5.4,-1)):
        y=.74*b(u)
        q.face([(u,-y,.7),(u,y,.7),(u,y,1.5),(u,-y,1.5)][::e],'Dalbenholz')
    for u in (-6.7,6.5):
        for s in (-1,1):
            q.vertical(u,.62*s,livet(u),livet(u)+.5,.09,'Gusseisen',n=6)
    if ladung==0:
        sackstapel(q,-3.9,-.05,.72,3,4,4)
        sackstapel(q,-.9,.05,.72,3,4,3)
        for i,(u,v,h) in enumerate([(1.7,-.75,1.),(1.75,.55,1.25),(3.05,-.6,1.3),(3.1,.7,1.)]):
            kiste(q,u,v,.72,1.1,1.05,h,hafen.uniform(-.06,.06))
        kiste(q,2.45,-.6,1.97,.9,.85,.75,.2)
        for i in range(3):
            fass(q,4.55,-1.+.95*i,.72,1.15)
        mensch(q,-6.75,.1,livet(-6.7)+.07,.5,jacke='3f5f7c')
    else:
        for i in range(6):
            fass(q,-4.7+1.02*i,-.75,.72,1.15); fass(q,-4.7+1.02*i,.35,.72,1.15)
        kiste(q,2.4,-.4,.72,1.3,1.3,1.4)
        sackstapel(q,4.1,0,.72,2,4,3)
        mensch(q,6.3,.2,livet(6.4)+.07,2.7,jacke='3f5f7c')
        mensch(q,.9,.9,.72,-2.2,jacke='ece5d4')


def festmacher(q):
    """The boat of the linesmen: short, black, a white wheelhouse forward and tyres round her bow."""
    plan=[(-4.1,1.),(-3.7,1.25),(-2.2,1.45),(.6,1.45),(2.2,1.2),(3.3,.75),(4.,.3),(4.25,.05)]
    livet=lambda u: .95+.45*max(0.,(u-.2)/4.)**2
    b=breite(plan)
    rumpf(q,plan,[(.5,-.45,'Unterwasserrot'),(.9,.12,'Ewer Teer'),(1.,lambda u:livet(u)-.2,'Bootsweiß'),(1.01,lambda u:livet(u)-.12,'Ewer Teer'),(1.04,livet,'Mahagoni'),(1.04,lambda u:livet(u)+.06,'Mahagoni'),(.9,lambda u:livet(u)+.06,'Kranrot'),(.9,.45,'')],
          lambda u,w: .5*(w-livet(u))*max(0.,u/4.2))
    q.haut([[(u,k*b(u),.45) for u in (-4.05,-3.7,-2.2,.6,2.2,3.3,4.)] for k in (-.9,.9)],'Decksholz')
    for u in (-2.9,-1.2,.5,2.):
        for s in (-1,1):
            q.tube((u,s*(b(u)+.02),.62),(u,s*(b(u)+.19),.6),.31,'Reifen',n=8)
    q.tube((3.9,-.25,.95),(3.9,.25,.95),.34,'Reifen',n=8)
    q.block(1.,0,.95,1.7,1.6,1.05,'Bootsweiß')
    q.block(1.,0,1.78,1.6,1.5,.62,'Bootsfenster')
    for u in (.2,1.8):
        for v in (-.76,0,.76):
            q.block(u,v,1.78,.09,.09,.62,'Bootsweiß')
    q.block(.9,0,2.15,2.1,1.9,.12,'Kranrot')
    q.vertical(.8,0,2.2,3.3,.04,'Bootsweiß',n=5)
    q.säule([(.8,0,z,r,r) for z,r in ((3.3,.06),(3.38,.11),(3.5,.04))],'Lichterkette',6)
    q.block(-2.,0,.75,1.,.9,.55,'Kranrot')
    mensch(q,-1.05,.35,.45,.3,jacke='da7a30'); mensch(q,-3.1,-.45,.45,-.4,jacke='f3c32f')
    q.säule([(-3.2,.5,z,r,r) for z,r in ((.45,.4),(.6,.42),(.72,.3))],'Tau',9)


def jolle(q):
    """The work boat: two on the thwarts, one at the oars."""
    plan=[(-2.6,.55),(-2.,.82),(-.6,.98),(.8,.9),(1.8,.58),(2.4,.22),(2.65,.04)]
    livet=lambda u: .62+.3*max(0.,u/2.6)**2+.1*max(0.,(-u-1.)/1.6)
    b=breite(plan)
    rumpf(q,plan,[(.3,-.25,'Ewer Teer'),(.86,.14,'Ewer Grün'),(1.,lambda u:livet(u)-.12,'Bootsweiß'),(1.04,livet,'Mahagoni'),(1.04,lambda u:livet(u)+.05,'Mahagoni'),(.92,lambda u:livet(u)+.05,'Decksholz'),(.84,.2,'')],
          lambda u,w: .4*(w-livet(u))*max(0.,u/2.6))
    q.haut([[(u,k*b(u),.2) for u,_ in plan[:-1]] for k in (-.84,.84)],'Decksholz')
    for u in (-1.75,-.35,1.1):
        q.block(u,0,.46,.28,1.75*b(u),.06,'Mahagoni')
    f=mensch(q,-.35,0,.49,pi,True,jacke='ece5d4',hose='35506f',hut='22314a')
    mensch(q,-1.75,.05,.49,.1,True,jacke='f3c32f')
    for s in (-1,1):
        q.tube((-.95,s*.35,.95),(-.15,s*.98,.74),.035,'Decksholz',n=4)
        q.tube((-.15,s*.98,.74),(.9,s*2.3,.16),.035,'Decksholz',n=4)
        q.tube((.75,s*2.12,.25),(1.25,s*2.72,-.04),.03,'Bootsweiß',.1,4)
    sack(q,1.6,0,.3,.4)
    fass(q,1.05,.1,.5,.7)


def kajak(q,m):
    plan=[(-2.4,.03),(-1.7,.2),(-.5,.31),(.6,.31),(1.7,.19),(2.45,.03)]
    rang=lambda k,w: [(u,s*k*b,w+.12*(u/2.4)**4) for s,row in ((-1,plan),(1,plan[::-1])) for u,b in row]
    q.leib([rang(.6,-.1),rang(1.,.08),rang(.9,.17),rang(.3,.25)],m)
    q.säule([(-.1,0,z,r,.8*r) for z,r in ((.18,.42),(.3,.36))],'Reifen',8)
    f=Deck(q,-.15,0,.2,0,1.72)
    f.säule([(0,0,0,.08,.11),(0,0,.3,.076,.135),(0,0,.42,.034,.05)],hafen.choice(('f3c32f','da7a30','bb3b2e')),5)
    f.säule([(.015,0,.41,.045,.045),(.02,0,.48,.055,.052),(.015,0,.54,.045,.042)],hafen.choice(gesichter),5)
    f.säule([(-.012,0,.47,.058,.06),(-.004,0,.54,.06,.058),(0,0,.59,.03,.03)],hafen.choice(haare),5)
    q.tube((.42,-1.05,.98),(.42,1.05,.36),.022,'Gusseisen',n=4)
    for s,w in ((-1,.98),(1,.36)):
        q.tube((.42,s*1.02,w),(.42,s*1.42,w+.12*-s),.05,'Bootsweiß',.1,4)
        f.tube((0,s*.13,.36),(.3,s*.27,.33-.06*s),.036,'e9e0cc',.026,4)


def schwan(q,jung=False):
    m='Lead' if jung else 'Bootsweiß'
    q.spindel([(-.62,0,.34,.03,.03),(-.42,0,.22,.17,.13),(0,0,.18,.24,.2),(.3,0,.16,.17,.15),(.44,0,.16,.06,.06)],m,7)
    q.leine([(.36,0,.2),(.5,0,.42),(.42,0,.68),(.52,0,.84)],.055,m,5)
    q.spindel([(.44,0,.84,.05,.05),(.56,0,.85,.065,.06),(.66,0,.82,.03,.03)],m,5)
    q.tube((.64,0,.82),(.77,0,.78),.03,'Life ring',.012,4)


def ablegen(name,x,d,turn,bau,k=None,heel=0.,pitch=0.):
    b=city_parts()
    bau(Deck(b,x,d,0,turn,k or meter(d),heel,pitch))
    return b.draw(name,0,0,0)


# The quay head. Its axes run along the wall towards the lower left (u), out over the water (v)
# and up, in metres from the corner. Drawn in its own axes, so the brick courses follow the wall.
ecke,richtung,massstab,tief=(-.28,-59.07),radians(222),.5,56.
h=grade/massstab
def am_kai(name,bau):
    b=city_parts()
    bau(Deck(b,0,0,0,0,massstab))
    return b.draw(name,*ecke,0,richtung)
def welt(u,v,w=0.):
    return *move(*ecke,richtung,massstab*u,massstab*v),massstab*w
planken=('Stegplanke','Stegplanke hell','Stegplanke','Stegplanke grau','Stegplanke hell')


def kaistück(q,i):
    u=14.*i+7.
    q.block(u,-(tief+.74)/2,h-.2,13.98,tief-.74,.4,'Kopfstein')
    q.block(u,-.3,-.58,13.98,.76,2.06,'Kaifuß')
    q.block(u,-.36,1.92,13.98,.72,2.92,'Kaimauer')
    q.block(u,-.33,3.24,13.98,.78,.2,'Kaigranit')
    for j in range(8):
        q.block(14.*i+.875+1.75*j,-.32,h-.21,1.71,.82,.46,'Kaigranit')
    for v in (-8.3,-9.8):                                                 # the track ends at the crane
        q.block(u+1.6*(i==0),v,h+.015,13.98-3.2*(i==0),.11,.05,'Gusseisen')
    for j in range(4):
        q.block(u-5.25+3.5*j,.2,1.75,.3,.32,2.9,'Dalbenholz')
        q.block(u-5.25+3.5*j,.21,-.5,.32,.34,1.6,'Dalben nass')
        q.block(u-5.25+3.5*j,.21,2.95,.33,.35,.09,'Gusseisen')
    for u0 in (u-3.5,u+3.5):
        q.block(u0,.04,2.72,.34,.1,.34,'Gusseisen')
        eisen=[(u0+.27*sin(a*pi/4),.15,2.44+.27*cos(a*pi/4)) for a in range(9)]
        q.leine(eisen,.045,'Gusseisen',4)
        q.säule([(u0-1.1,-1.35,h+z,r,r) for z,r in ((0,.32),(.1,.32),(.15,.2),(.48,.18),(.56,.32),(.7,.29),(.77,.12))],'Gusseisen',8)
    if i in (1,3):
        for s in (-.24,.24):
            q.vertical(u+5.2+s,.18,-.9,h+.02,.04,'Kranrot',n=4)
        for j in range(12):
            q.tube((u+4.96,.18,-.5+.36*j),(u+5.44,.18,-.5+.36*j),.03,'Kranrot',n=4)
for i in range(6):
    am_kai('Kai',lambda q: kaistück(q,i))


def geländer(q,path,pas=2.4,m='Gusseisen'):
    for teil,(a,c) in enumerate(zip(path,path[1:])):
        a,c=Vector(a),Vector(c)
        n=max(1,round((c-a).length/pas))
        for i in range(teil>0,n+1):
            p=a.lerp(c,i/n)
            q.vertical(p[0],p[1],p[2],p[2]+1.1,.055,m,n=4)
        for z in (.55,1.08):
            q.leine([a+up*z,c+up*z],.04,m,4)
def rand(q):
    q.block(.2,-tief/2,h-.2,.7,tief-1.5,.46,'Kaigranit')
    for i in range(6):
        q.block(14.*i+7.+.3*(i==0),.25-tief,h-.2,13.98-.6*(i==0),.7,.46,'Kaigranit')
    geländer(q,[(.25,-5.8,h+.02),(.25,.3-tief,h+.02),(64.,.3-tief,h+.02)],2.65)
    for u,v,a in ((1.9,-13.,pi),(1.9,-19.,pi),(20.4,2.1-tief,-pi/2),(33.,2.1-tief,-pi/2)):        # benches that face the castle
        f=Deck(q,u,v,h,a)
        for x in (-.16,.02,.2):
            f.block(x,0,.46,.15,1.8,.05,'Stegplanke hell')
        for z in (.68,.86):
            f.block(-.3,0,z,.05,1.8,.14,'Stegplanke hell')
        for y in (-.72,.72):
            f.block(0,y,.22,.5,.07,.44,'Gusseisen')
            f.block(-.32,y,.62,.05,.07,.62,'Gusseisen')
am_kai('Kai • Rand',rand)


def kran(q):
    """The hand crane: iron post, curved jib of two cheeks, gears with cranks, and a net of sacks on the hook."""
    f=Deck(q,5.,-4.,h,radians(76),1.4)
    f.säule([(0,0,z,r,r) for z,r in ((-.05,1.15),(.28,1.1),(.32,.95))],'Kaigranit',11)
    f.säule([(0,0,z,r,r) for z,r in ((.3,.66),(.5,.6),(.62,.42),(2.7,.27),(2.8,.36),(3.05,.34),(3.4,.16))],'Krangrün',9)
    ausleger=[(-.5,.95),(.55,1.15),(1.7,1.95),(3.,3.4),(4.3,4.95),(5.4,6.),(6.1,6.4)]
    y=lambda t: .42-.055*t
    for s in (-1,1):
        f.leine([(u,s*y(i),w) for i,(u,w) in enumerate(ausleger)],.115,'Krangrün',5)
        f.leine([(-.05,s*.2,3.1),(6.,s*.1,6.5)],.04,'Gusseisen',4)
        f.leine([(-.05,s*.2,3.1),(-1.5,s*.35,1.2)],.05,'Gusseisen',4)
        f.leine([(-.5,s*.42,.95),(-1.5,s*.42,1.)],.1,'Krangrün',5)
    for i,((u,w),(U,W)) in enumerate(zip(ausleger,ausleger[1:])):
        f.tube((U,-y(i+1),W),(U,y(i+1),W),.06,'Krangrün',n=4)
        f.tube((u,-y(i),w),(U,y(i+1),W),.04,'Krangrün',n=4)
    f.block(-1.75,0,1.05,.75,1.1,1.05,'Gusseisen')
    f.tube((.15,-.62,1.55),(.15,.62,1.55),.24,'Fassholz',n=8)
    for s,r,x,z in ((1,.66,.15,1.55),(-1,.5,-.35,1.7)):                 # gear wheels with their spokes and cranks
        kranz=[(x+r*cos(a*pi/7),s*.66,z+r*sin(a*pi/7)) for a in range(15)]
        f.leine(kranz,.06,'Kranrot',4)
        for a in range(5):
            f.tube((x,s*.66,z),(x+r*cos(1.257*a),s*.66,z+r*sin(1.257*a)),.035,'Kranrot',n=3)
        f.leine([(x,s*.62,z),(x,s*.95,z),(x+.42,s*.95,z-.3),(x+.42,s*1.35,z-.3)],.04,'Gusseisen',4)
    f.tube((6.1,-.12,6.4),(6.1,.12,6.4),.26,'Kranrot',n=9)
    f.leine([(.15,0,1.8),(5.9,0,6.62),(6.36,0,6.4),(6.36,0,3.)],.035,'Gusseisen',4)
    f.tube((6.36,0,3.),(6.36,0,2.72),.09,'Kranrot',n=6)
    netz=Vector((6.36,0,2.75))
    for a in range(6):
        f.leine([netz,(6.36+.72*cos(a*pi/3),.72*sin(a*pi/3),1.75),(6.36+.6*cos(a*pi/3),.6*sin(a*pi/3),1.1),(6.36,0,.88)],.028,'Tau',3)
    for i,(u,v,w,a) in enumerate(((0,-.28,.95,0),(0,.28,.95,.1),(-.05,0,1.2,1.5),(.02,-.2,1.46,.3),(-.02,.24,1.47,.2))):
        sack(f,6.36+u,v,w,a,'Jute' if i%2 else 'Jute dunkel')
am_kai('Kai • Handkran',kran)


def stückgut(q):
    sackstapel(q,11.,-4.9,h,3,4,3,.06)
    for u,v,a,b_,c,t in ((14.9,-4.5,1.3,1.1,1.1,.05),(16.3,-4.4,1.2,1.1,1.3,-.08),(15.1,-5.9,1.4,1.2,.95,.1),(16.7,-5.8,1.1,1.1,1.1,.3)):
        kiste(q,u,v,h,a,b_,c,t)
    kiste(q,14.95,-4.55,h+1.13,1.,.9,.8,.35)
    for u,v in ((18.6,-4.4),(19.4,-4.7),(18.8,-5.3),(19.7,-5.6)):
        fass(q,u,v,h,1.15)
    fass(q,18.4,-6.7,h,1.15,True,.3)
    f=Deck(q,9.1,-7.,h,2.5)                                            # the hand truck
    for s in (-1,1):
        f.leine([(0,s*.24,.12),(-.55,s*.24,1.3),(-.82,s*.24,1.36)],.04,'Kranrot',4)
        f.tube((-.05,s*.34,.2),(-.05,s*.26,.2),.2,'Reifen',n=8)
    f.block(.2,0,.06,.46,.56,.05,'Gusseisen')
    sack(f,.12,0,.12,pi/2); sack(f,.1,0,.42,pi/2,'Jute dunkel'); sack(f,.03,0,.7,pi/2)
    möwe(q,2.4,-1.35,h+.77,2.6)
am_kai('Kai • Stückgut',stückgut)


# The canteen of the dockers, a small brick house with stepped gables.
def kaffeeklappe(q):
    f=Deck(q,8.7,-47.2,h)
    f.block(0,0,.22,10.3,6.7,.5,'Kaigranit')
    f.block(0,0,1.93,10.,6.4,2.94,'Kaffeeziegel')
    f.block(0,0,3.45,10.3,6.8,.14,'Sandstone trim')
    f.leib([[(u,-3.55,3.5),(u,3.55,3.5),(u,3.55,3.62),(u,0,5.95),(u,-3.55,3.62)] for u in (-4.9,4.9)],'Oxidised copper')
    stufen=[(3.35,3.5),(3.35,4.15),(2.6,4.15),(2.6,4.95),(1.75,4.95),(1.75,5.7),(.9,5.7),(.9,6.5)]
    giebel=stufen+[(-v,w) for v,w in stufen[::-1]]
    for u in (-5.,5.):
        f.leib([[(u+e,v,w) for v,w in giebel] for e in (-.24,.24)],'Kaffeeziegel')
        for (v,w),(V,W) in zip(stufen[1::2],stufen[2::2]+[(0,0)]):
            for s in (-1,1):
                if V:
                    f.block(u,s*(v+V)/2,w+.05,.62,v-V+.12,.1,'Sandstone trim')
        f.block(u,0,6.55,.62,1.92,.1,'Sandstone trim')
    def fenster(x,y,z,w,h_,seite=0):
        """An arched window that glows, in sandstone, on the front (0) or on the gable to the left (1)."""
        g=Deck(f,x,y,0,-pi/2*seite+pi)                               # its face looks along -v of this frame
        bogen=lambda r,e: [(-r,z-e),(r,z-e)]+[(r*cos(a*pi/7),z+h_-w/2+r*sin(a*pi/7)) for a in range(8)]
        for r,e,v,m in ((w/2+.14,.1,-.03,'Sandstone trim'),(w/2,0,-.07,'Kaffeefenster')):
            g.face([(a,v,b_) for a,b_ in bogen(r,e)],m)
        g.block(0,-.09,z+h_*.44,.07,.08,h_*.88,'Krangrün')
        g.block(0,-.09,z+h_-w/2,w,.08,.07,'Krangrün')
        g.block(0,-.12,z-.1,w+.5,.26,.12,'Sandstone trim')
    fenster(3.5,3.2,.95,1.25,1.95)
    for y in (-1.55,1.55):
        g=Deck(f,5.24,y,0,pi/2)
        for r,e,v,m in ((.76,.1,-.03,'Sandstone trim'),(.62,0,-.07,'Kaffeefenster')):
            g.face([(-r,v,.95-e),(r,v,.95-e)]+[(r*cos(a*pi/7),v,2.28+r*sin(a*pi/7)) for a in range(8)],m)
        g.block(0,-.09,1.9,.07,.08,1.9,'Krangrün'); g.block(0,-.09,2.28,1.24,.08,.07,'Krangrün'); g.block(0,-.12,.84,1.8,.26,.12,'Sandstone trim')
    g=Deck(f,5.24,0,0,pi/2)
    g.face([(.42*cos(a*pi/6),-.03,4.85+.42*sin(a*pi/6)) for a in range(12)],'Sandstone trim')
    g.face([(.32*cos(a*pi/6),-.07,4.85+.32*sin(a*pi/6)) for a in range(12)],'Kaffeefenster')
    # Serving hatch under a striped awning, the green door, a board with a cup.
    f.face([(-1.6,3.24,1.05),(1.9,3.24,1.05),(1.9,3.24,2.5),(-1.6,3.24,2.5)][::-1],'Kaffeefenster')
    f.block(.15,3.42,1.02,4.,.62,.1,'Mahagoni')
    for u in (-1.66,.15,1.96):
        f.block(u,3.26,1.78,.12,.12,1.5,'Krangrün')
    for i in range(10):
        u,U=-2.05+.44*i,-2.05+.44*(i+1)
        m='Bootsweiß' if i%2 else 'Awning'
        f.face([(u,4.75,2.28),(U,4.75,2.28),(U,3.22,2.72),(u,3.22,2.72)][::-1],m)
        f.face([(u,4.75,2.28),(U,4.75,2.28),(u/2+U/2,4.76,2.02)],m)
    f.block(-3.5,3.24,1.4,1.05,.1,2.2,'Krangrün')
    f.block(-3.5,3.27,2.05,.6,.1,.6,'Kaffeefenster')
    f.block(.15,3.27,3.06,2.7,.12,.56,'Krangrün')
    f.säule([(.05,3.36,z,r,.03) for z,r in ((2.86,.16),(2.94,.22),(3.24,.25))],'Bootsweiß',8)
    f.leine([(.3,3.36,3.18),(.46,3.36,3.12),(.44,3.36,2.98),(.26,3.36,2.95)],.03,'Bootsweiß',4)
    f.block(-2.6,-.9,5.7,.95,.8,3.4,'Kaffeeziegel')
    f.block(-2.6,-.9,7.42,1.15,1.,.14,'Sandstone trim')
    for v in (-.18,.18):
        f.vertical(-2.6,-.9+v,7.48,7.9,.13,'Kaffeeziegel',.1,n=6)
    for u in (-2.55,2.95):
        f.vertical(u,3.36,2.2,2.6,.05,'Gusseisen',n=4)
        f.säule([(u,3.5,2.3+z,r,r) for z,r in ((0,.1),(.12,.17),(.3,.06))],'Lichterkette',7)
am_kai('Kai • Kaffeeklappe',kaffeeklappe)


def schirm(q,u,v,w,r,hoch,stoffe,n=8):
    q.vertical(u,v,w-.05,w+hoch,.045,'Mahagoni',n=5)
    for i in range(n):
        a,c=i*2*pi/n+.2,(i+1)*2*pi/n+.2
        e,f=((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m=stoffe[i%len(stoffe)]
        q.face([(*e,w+.8*hoch),(*f,w+.8*hoch),(u,v,w+1.02*hoch)],m)
        q.face([(*e,w+.7*hoch),(*f,w+.7*hoch),(*f,w+.8*hoch),(*e,w+.8*hoch)],m)


def stuhl(q,u,v,w,turn,m='Krangrün'):
    f=Deck(q,u,v,w,turn)
    f.block(0,0,.45,.44,.46,.05,'Stegplanke hell')
    f.block(-.24,0,.78,.05,.46,.3,'Stegplanke hell')
    for s in (-1,1):
        f.tube((.2,s*.2,0),(-.2,s*.2,.45),.025,m,n=3)
        f.tube((-.25,s*.2,0),(-.24,s*.2,.92),.025,m,n=3)


sitze=[]
def terrasse(q):
    for i,(u,v) in enumerate([(2.6,-39.4),(6.2,-37.4),(10.4,-39.2),(14.6,-37.2),(18.4,-40.)]):
        q.säule([(u,v,h+z,r,r) for z,r in ((0,.26),(.06,.06))],'Gusseisen',6)
        q.vertical(u,v,h+.05,h+.7,.05,'Gusseisen',n=4)
        q.säule([(u,v,h+z,r,r) for z,r in ((.7,.5),(.76,.5))],'Mahagoni',9)
        q.säule([(u+.1,v,h+z,r,r) for z,r in ((.77,.08),(.88,.11),(1.,.06))],'Lichterkette',6)
        for a in (1.2,3.9):
            q.vertical(u+.3*cos(a),v+.3*sin(a),h+.76,h+.88,.06,'Bootsweiß',.075,6)
        for j,a in enumerate((.4,.4+2.1,.4+4.2)):
            x,y=u+.98*cos(a),v+.98*sin(a)
            stuhl(q,x,y,h,a+pi)
            if (2*i+j)%3<2:
                sitze.append((x,y,h+.48,a+pi))
        if i%2==0:
            schirm(q,u,v,h,1.75,2.6,('Canvas','Awning'))
    masten=[(1.3,-34.4),(9.8,-34.),(19.6,-34.6)]
    for u,v in masten:
        q.vertical(u,v,h,h+4.1,.06,'Krangrün',n=5)
    for a,b in ((0,(4.4,-44.)),(1,(4.4,-44.)),(1,(13.5,-44.)),(2,(13.5,-44.))):
        kette(q,(*masten[a],h+4.05),(*b,h+3.6),.55,12,.12)
    for u,v in ((1.7,-43.),(16.4,-43.2),(20.4,-36.6)):                     # tubs with box
        q.säule([(u,v,h+z,r,r) for z,r in ((0,.36),(.55,.44))],'Fassholz',8)
        q.säule([(u,v,h+z,r,r) for z,r in ((.5,.34),(.8,.52),(1.15,.5),(1.42,.2))],'Persenning',8)
am_kai('Kai • Terrasse',terrasse)


# The landing stage below the wall: a pontoon between two piles, a shelter, and the brow that leads up to the quay.
def anleger(q):
    q.block(28.5,4.4,.08,13.,4.6,1.5,'Pontonstahl')
    q.block(28.5,6.72,.62,13.1,.12,.22,'Bootsweiß')
    for i in range(26):
        u=22.02+.5*i
        q.face([(u,2.08,.9),(u+.455,2.08,.9),(u+.455,6.8,.9),(u,6.8,.9)],planken[(i*i+i//2)%5])
    for i in range(5):
        q.tube((23.4+2.55*i,6.76,.42),(23.4+2.55*i,6.98,.4),.38,'Reifen',n=9)
    for u in (21.55,35.45):
        q.vertical(u,4.2,-1.5,.5,.27,'Dalben nass',n=8)
        q.vertical(u,4.2,.5,4.9,.265,'Dalbenholz',n=8)
        q.vertical(u,4.2,4.9,5.25,.3,'Bootsweiß',.08,8)
        q.vertical(u,4.2,1.02,1.2,.4,'Gusseisen',n=8)
    geländer(q,[(22.1,6.5,.9),(22.1,2.2,.9),(32.6,2.2,.9)],2.1,'Bootsweiß')
    f=Deck(q,25.6,3.1,.9)                                                 # the shelter
    for u in (-2.,0.,2.):
        f.block(u,-.7,1.2,.1,.1,2.4,'Barkassenblau')
    for u in (-2.,2.):
        f.block(u,.75,1.2,.1,.1,2.4,'Barkassenblau')
        f.block(u,0,1.25,.04,1.36,1.7,'Wartehausglas')
    f.block(0,-.7,1.3,3.9,.04,1.8,'Wartehausglas')
    f.leib([[(u,-1.05,2.4),(u,1.3,2.62),(u,1.3,2.76),(u,-1.05,2.54)] for u in (-2.5,2.5)],'Barkassenblau')
    f.block(0,-.35,.46,3.4,.42,.07,'Stegplanke hell')
    f.block(0,0,2.38,2.6,.12,.07,'Lichterkette')
    for u in (-1.5,1.5):
        f.block(u,-.35,.22,.08,.36,.44,'Gusseisen')
    ring_(q,31.,2.1,1.75,.36,turn=pi)
    q.block(29.2,2.3,2.3,1.5,.08,.9,'Barkassenblau'); q.block(29.2,2.36,2.3,1.2,.04,.6,'Bootsweiß')
    # The brow.
    q.block(46.2,1.9,h-.08,2.2,3.7,.18,'Stegplanke grau')
    for u in (45.3,47.1):
        q.vertical(u,3.4,-1.5,h-.1,.17,'Dalbenholz',n=6)
    oben,unten=(45.3,3.2,h+.02),(34.2,3.4,1.02)
    q.leib([[(p[0],p[1]+e,p[2]+z) for e,z in ((-.75,-.16),(.75,-.16),(.75,0),(-.75,0))] for p in (unten,oben)],'Stegplanke')
    a,c=Vector(unten),Vector(oben)
    for s in (-.72,.72):
        off=Vector((0,s,0))
        pts=[a.lerp(c,i/6)+off for i in range(7)]
        for p in pts:
            q.vertical(p[0],p[1],p[2],p[2]+1.1,.05,'Bootsweiß',n=4)
        q.leine([pts[0]+up*1.08,pts[-1]+up*1.08],.05,'Bootsweiß',4)
        for p,r in zip(pts,pts[1:]):
            q.leine([p+up*.06,r+up*1.05],.028,'Bootsweiß',3)
    geländer(q,[(47.1,.4,h),(47.1,3.6,h),(45.3,4.1,h)],1.6,'Bootsweiß')
am_kai('Kai • Anleger',anleger)

def laternen(q):
    for u,v in ((13.2,-1.9),(31.5,-1.9),(49.5,-1.9)):
        lamppost(q,u,v,h,4.4)
am_kai('Kai • Laternen',laternen)

def waggon(q,u,offen=False):
    """A goods wagon of the old harbour line, closed or loaded with casks."""
    f=Deck(q,u,-9.05,h+.04)
    f.block(0,0,1.02,8.5,2.3,.24,'Gusseisen')
    for x in (-2.5,2.5):
        for s in (-1,1):
            f.tube((x,s*.68,.47),(x,s*.84,.47),.47,'Gusseisen',n=10)
            f.block(x,s*.95,.72,1.5,.1,.16,'Gusseisen')
    for x in (-4.3,4.3):
        for y in (-.75,.75):
            f.tube((x,y,1.02),(x*1.09,y,1.02),.09,'Gusseisen',n=5)
            f.tube((x*1.09,y,1.02),(x*1.11,y,1.02),.22,'Gusseisen',n=8)
    if offen:
        f.block(0,0,1.2,8.3,2.6,.12,'Stegplanke grau')
        for s in (-1,1):
            f.block(0,s*1.28,1.5,8.3,.08,.5,'Waggonbraun')
            f.block(s*4.12,0,1.5,.08,2.6,.5,'Waggonbraun')
        for i in range(6):
            for y in (-.62,.62):
                fass(f,-3.45+1.05*i,y,1.26,1.2,True,pi/2)
        kiste(f,3.1,0,1.26,1.3,1.7,1.3)
        return
    f.block(0,0,2.36,8.2,2.5,2.44,'Waggonbraun')
    for s in (-1,1):
        for i in range(9):
            if i not in (4,5):
                f.block(-4.+i,s*1.27,2.36,.1,.07,2.44,'Dalbenholz')
        f.block(.1,s*1.31,2.3,1.9,.08,2.15,'Fassholz')
        for x in (-.85,1.05):
            f.block(x,s*1.36,2.3,.08,.05,2.15,'Gusseisen')
        f.block(.1,s*1.33,3.46,4.6,.1,.08,'Gusseisen')
    f.block(-2.6,1.29,2.9,1.1,.05,.42,'Bootsweiß')
    f.leib([[(x,y,z) for y,z in ((-1.42,3.56),(1.42,3.56),(1.42,3.64),(.8,3.92),(0,4.02),(-.8,3.92),(-1.42,3.64))] for x in (-4.25,4.25)],'Waggondach')
def hafenbahn(q):
    waggon(q,44.,True)
    waggon(q,53.6)
    waggon(q,63.2)
    f=Deck(q,3.7,-9.05,h)                                                 # buffer stop at the end of the track
    for y in (-.75,.75):
        f.tube((-.9,y,0),(.3,y,1.25),.12,'Kranrot',n=5)
        f.vertical(.3,y,0,1.3,.1,'Kranrot',n=5)
    f.block(.4,0,1.1,.24,2.4,.34,'Dalbenholz')
    for u,v,a in ((41.5,-15.4,.1),(44.4,-15.6,-.05)):                     # timber in stacks
        for z in range(3):
            for y in range(4-z%2):
                q.block(u,v+.42*(y-1.5+.5*(z%2)),h+.18+.3*z,2.5,.36,.24,planken[(y+z)%5])
        for x in (-.9,.9):
            q.block(u+x,v,h+.03,.14,1.8,.08,'Gusseisen')
    kiste(q,48.6,-6.4,h,1.2,1.1,1.1,.2); kiste(q,50.,-6.2,h,1.1,1.1,.9,-.1)
    for u,v in ((46.4,-6.2),(47.2,-6.6)):
        fass(q,u,v,h,1.15)
am_kai('Kai • Hafenbahn',hafenbahn)


def lagerplatz(q):
    """A handcart as the porters of the harbour pushed them, casks, and goods under a tarpaulin."""
    f=Deck(q,22.4,-17.6,h,.55)
    for s in (-1,1):
        kranz=[(.64*cos(a*pi/6),s*.62,.64+.64*sin(a*pi/6)) for a in range(13)]
        f.leine(kranz,.05,'Fassholz',4)
        for a in range(6):
            f.tube((0,s*.62,.64),(.64*cos(a*pi/3+.3),s*.62,.64+.64*sin(a*pi/3+.3)),.032,'Fassholz',n=3)
        f.tube((-1.1,s*.42,.8),(2.35,s*.36,.62),.05,'Kranrot',n=4)
        f.tube((-.95,s*.42,.8),(-.95,s*.42,.0),.04,'Kranrot',n=4)
    f.tube((0,-.7,.64),(0,.7,.64),.06,'Gusseisen',n=5)
    f.block(-.05,0,.88,2.1,.98,.07,'Stegplanke')
    sackstapel(f,-.05,0,.92,2,2,2,pi/2)
    for z,n in ((0,4),(1,3),(2,2)):
        for i in range(n):
            fass(q,28.4+.8*(i+z/2),-18.4,h+.68*z,1.15,True,pi/2)
    f=Deck(q,31.4,-25.4,h,.08)
    f.leib([[(u,-1.5,0),(u,1.5,0),(u,1.42,1.5),(u,0,1.86),(u,-1.42,1.5)] for u in (-2.1,2.1)],'Persenning')
    for u in (-1.3,0.,1.3):
        f.leine([(u,-1.53,.1),(u,-1.45,1.52),(u,0,1.89),(u,1.45,1.52),(u,1.53,.1)],.03,'Tau',3)
    kiste(q,34.9,-24.6,h,1.2,1.1,1.1,.25)
    kiste(q,25.,-24.2,h,1.3,1.1,1.,-.1); kiste(q,26.5,-24.5,h,1.1,1.,1.2,.1); kiste(q,25.1,-24.2,h+1.03,1.,.9,.8,.3)
    mensch(q,24.8,-17.,h,pi+.5,jacke='5c7f9e',hut='4a4139'); mensch(q,20.6,-19.2,h,.7,jacke='da7a30',hut='22314a')
    mensch(q,29.4,-21.6,h,1.9); mensch(q,30.3,-21.4,h,2.4)
am_kai('Kai • Lagerplatz',lagerplatz)


def leute(q):
    for x,y,z,a in sitze:
        mensch(q,x,y,z,a+hafen.uniform(-.12,.12),True)
    for u,v,a,s in ((1.8,-12.5,pi,True),(1.8,-13.4,pi,True),(20.,2.2-tief,-pi/2,True),(32.6,2.2-tief,-pi/2,True),(33.4,2.2-tief,-pi/2+.3,True)):
        mensch(q,u,v,h+.49,a,s)
    for u,v,a,j,hu in ((2.6,-6.2,1.,'35506f','22314a'),(8.,-3.,-.9,'5c7f9e','4a4139'),(12.6,-3.,2.,'bb3b2e','22314a'),
                       (22.7,-1.6,1.4,None,None),(23.5,-1.7,1.7,None,None),(27.4,-6.4,3.0,None,None),(28.4,-6.6,.1,None,None),(36.8,-5.1,.2,None,None),(37.7,-4.9,3.,None,None),(42.,-3.2,2.9,None,None),
                       (8.8,-42.9,-pi/2,None,None),(9.8,-42.6,-pi/2+.4,None,None),(22.,-11.6,.3,None,None),(9.6,-16.,2.6,None,None),(10.4,-16.5,2.4,None,None),
                       (38.,-13.4,-2.8,None,None),(46.1,1.4,1.6,None,None),(47.6,-4.9,-2.,'5c7f9e','4a4139'),(49.4,-4.6,-1.4,'da7a30','22314a'),(56.,-3.4,.2,None,None),(56.9,-3.6,.3,None,None),
                       (47.,-19.,2.4,None,None),(47.8,-19.4,2.7,None,None),(40.6,-23.,-1.2,None,None),(52.6,-14.,.4,None,None)):
        mensch(q,u,v,h,a,False,jacke=j,hut=hu)
    mensch(q,7.9,-36.,h,-1.2,jacke='f8f1e2',hose='313c4a')
    for u,v,a,s in ((24.6,2.75,pi/2,True),(25.7,2.75,pi/2-.2,True),(26.9,4.6,.9,False),(28.,5.5,1.2,False),(28.7,5.3,2.3,False),(30.6,5.7,1.4,False),(31.4,4.,2.8,False),(33.2,5.2,1.7,False),(24.,5.6,1.,False)):
        mensch(q,u,v,.9+.49*s,a,s)
    mensch(q,39.7,3.3,.0+2.42,pi,False)
am_kai('Kai • Leute',leute)


# The lighter under the crane, made fast to the bollards.
def löschen(q):
    f=Deck(q,10.4,3.45,0,pi)
    schute(f)
    for (u,v),p in (((6.5,-.62),(2.45,-1.35,h+.5)),((-6.7,-.62),(16.4,-1.35,h+.5))):
        a,c=Vector(f.where(u,v,1.9)),Vector(q.where(*p))
        b=q.into
        for t,T in ((0,.5),(.5,1.)):
            b.tube(a.lerp(c,t)-up*.12*(t==.5),a.lerp(c,T)-up*.12*(T==.5),.02,'Tau',n=3)
am_kai('Schute am Kran',löschen)


for u,v,g_,s in ((21.4,-50.,5.,1.),(2.3,-26.,4.6,.95)):
    x,d,_=welt(u,v)
    city_tree(x,d,grade,g_,s,True)


# On the water. The open launch has just left the stage, the closed one comes out of the canal.
bark=(5.7,-66.6,radians(27))
ablegen('Barkasse • offen',*bark,lambda q: barkasse(q,'Barkassenblau',True,.8),.53,pitch=.02)
kielwasser('Kielwasser • offen',*bark,8.9,2.35,96,1.3)
f=Deck(city_parts(),*bark[:2],0,bark[2],.53)
flagge('Barkasse • Flagge',*f.where(-8.72,0,2.95),1.15,.74,bark[2]+pi+.3,hammaburg,9)
fleetfahrt=(-6.9,-4.4,radians(-74))
ablegen('Barkasse • Salon',*fleetfahrt,lambda q: barkasse(q,'Barkassenrot',False,.4),.46,pitch=.02)
kielwasser('Kielwasser • Salon',*fleetfahrt,7.7,2.05,46,.66,.8)

ewerplatz,mass=(19.26,-36.16,radians(204)),.48
ablegen('Ewer',*ewerplatz,ewer,mass)
f=Deck(city_parts(),*ewerplatz[:2],0,ewerplatz[2],mass)
flagge('Ewer • Wimpel',*f.where(3.23,0,16.85),1.9,.3,-.35,lambda i,j: 'Barkassenrot' if i<3 else 'Bootsweiß',6,.85)
flagge('Ewer • Flagge',*f.where(-7.37,0,11.4),.9,.6,-.35,hammaburg,9)
b=city_parts()
pfähle=[f.where(8.6,-4.4)[:2],f.where(-9.2,-4.3)[:2],(28.8,-37.),(22.9,-60.2),(-16.5,-26.3),(-31.2,-33.)]
for i,(x,d) in enumerate(pfähle):
    dalben(Deck(b,x,d,0,.7*i,.5),3.4+.3*(i%3))
    if i in (1,2,4):
        möwe(Deck(b,x,d,0,2.6-i,.5),0,0,(3.4+.3*(i%3))*1.19)
for (u,v,w),i in (((7.2,-1.7,1.9),0),((-8.6,-1.7,2.),1)):
    a,c=Vector(f.where(u,v,w)),Vector((*pfähle[i],1.45))
    b.tube(a,a.lerp(c,.5)-up*.14,.022,'Tau',n=3)
    b.tube(a.lerp(c,.5)-up*.14,c,.022,'Tau',n=3)
b.draw('Dalben',0,0,0)

ablegen('Schute am Speicher',-18.2,-11.15,radians(173.3),lambda q: schute(q,1),.46)
leinen=(5.4,-19.6,radians(141))
ablegen('Festmacherboot',*leinen,festmacher,.49,pitch=.03)
kielwasser('Kielwasser • Festmacher',*leinen,4.1,1.42,44,.82)
ruder=(-6.2,-33.8,radians(24))
ablegen('Arbeitsboot',*ruder,jolle,.52)
kielwasser('Kielwasser • Ruderer',*ruder,2.5,.7,14,.55,.7)
ablegen('Kajak',7.9,-6.2,radians(97),lambda q: kajak(q,'Flag gold'),.47)
ablegen('Kajak',9.8,-10.6,radians(112),lambda q: kajak(q,'Barkassenrot'),.47)
b=city_parts()
for i,(u,v,a) in enumerate([(0,0,.5),(-1.5,.9,.35),(-1.9,-.5,.6),(-2.7,.2,.4),(-3.3,-.6,.7)]):
    schwan(Deck(b,-12.2+u*.8,-31.4+v*.8,0,a,.56 if i<2 else .34),i>1)
b.draw('Schwäne',0,0,0)


# Eight lamps: the lanterns on the wall, the canteen and its terrace, the shelter, the open launch and the barge.
for u,v,w,power,size,tint in ((13.2,-1.3,h+3.5,150,.34,'ffc477'),(31.5,-1.3,h+3.5,140,.34,'ffc477'),(49.5,-1.5,h+3.5,140,.34,'ffc477'),
                              (8.9,-41.6,h+2.4,90,.6,'ffb45e'),(10.,-36.6,h+3.7,110,.8,'ffbe6c'),(25.6,3.9,3.1,34,.3,'ffcf8a')):
    lamp('Kai • Licht',xyz(*welt(u,v,w)),power,size,tint)
lamp('Barkasse • Licht',xyz(*Deck(city_parts(),*bark[:2],0,bark[2],.53).where(-4.3,0,2.25)),4.5,.3,'ffb246')
lamp('Ewer • Licht',xyz(*Deck(city_parts(),*ewerplatz[:2],0,ewerplatz[2],mass).where(-2.7,0,3.3)),7,.35,'ffb860')
