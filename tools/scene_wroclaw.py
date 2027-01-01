"""Wrocław. Looking diagonally across the Rynek to the Old Town Hall.

Positive u follows the eastern facade to the right. Positive v goes back
along the long wall of oriels. The clock, gabled traceries, tiled ridges
and projecting balconies share the same building in both orientations.
"""
from math import hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from city_kit import city_pantiles
from hillside import aim_camera, foliage, key, moments

pitch = 9.814
sight = radians(pitch)
distance = focus*1.318
aim_camera(xyz(0,-distance*cos(sight),4.387+distance*sin(sight)),pitch,480)
import backdrop as bd
axis = radians(31.449)
terrace = .086


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def rynek(u,v):
    return rotate(1.884,-1.83,axis,u,v)


def place(b,label,u,v,z=0.,a=0.):
    return b.draw(label,*rynek(u,v),z,axis+a)


def hall(b,label,x=0.,y=0.,a=0.):
    return place(b,'Ratusz • '+label,x,y,terrace,a)


def wash(name,p,q,power,size,colour='ffc06e'):
    def world(u,v,z):
        return xyz(*rynek(u,v),z)
    ob = lamp(name,world(*p),power,size,colour,world(*q))
    for frame,phase in moments:
        dim = dict(dawn=.407,day=.012,evening=.219,dusk=.837,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def panel(b,verts,m):
    b.add(verts,[tuple(range(len(verts)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)


brick = 'Silesian brick'
carved = 'Fired moulding'
soot = 'Patinated brick'
sand = 'Żerkowice stone'
light = 'Cut sandstone'
milk = 'Limewash'
ochre = 'Gold plaster'
shade = 'Deep niche'
lead = 'Lead seam'
patina = 'Old copper'
copper = 'Salt green'
gilt = 'Gilding'
glass = 'Late sun'
cobalt = 'Blown glass'
clock = 'Clock enamel'
blue = 'Clock blue'
tiles = ('Burnt orange','Oxide','Graphite','Moss','Honey glaze','Ivory glaze')
city_bond(surface(brick,'c96c49',.74,texture=('872f22',(14,12,16),.009)))
city_bond(surface(soot,'94442d',.79,texture=('4e251f',(8,11,9),.011)))
surface(carved,'ad4831',.65,texture=('632719',(9,9,12),.006))
surface(sand,'dbaf89',.7,texture=('a57c59',(7,12,9),.008))
surface(light,'f8e2bd',.72,texture=('ba9e79',(9,8,12),.006))
surface(milk,'fff6df',.67,texture=('e8cc9f',(7,8,9),.006))
surface(ochre,'e9b373',.71,texture=('bd744b',(8,12,11),.006))
surface(shade,'231d23',.71)
surface(lead,'534f4d',.44,.38,('383237',(14,6,9),.003))
surface(patina,'569c8a',.4,.41,('215158',(8,12,5),.006))
surface(copper,'88b79b',.38,.44,('396d70',(11,7,4),.005))
surface(gilt,'f0b73a',.34,.52,glow=.517)
surface(glass,'efa44f',.27,.25,('833b1e',(11,11,2),.001),1.126)
surface(cobalt,'516987',.31,.34,('2a3348',(9,11,1.5),.001),.095)
surface(clock,'f8e5b8',.34,.13,glow=.316)
surface(blue,'29364e',.39,.33)
for m,t,d in zip(tiles,
                 ('dd703c','a24929','4e514c','457065','f1aa3e','f7dd9a'),
                 ('ad371e','7e2c23','22272e','264538','c8792e','c89051')):
    surface(m,t,.41,.07,(d,(16,14,16),.006))


def pointed(w,h,n=6):
    """Symmetric arcs meeting at an acute apex."""
    off = (h*h-w*w*.25)/w
    radius = off+w*.5
    turn = atan2(h,off)
    side = [(radius*cos(i*turn/n)-off,radius*sin(i*turn/n)) for i in range(n+1)]
    return side+[(-u,v) for u,v in side[-2::-1]]


def vault(b,x,y,z,w,h,t,depth,m,steps=6):
    rows = []
    for (u,v),(p,q) in zip(pointed(w,h,steps),pointed(w+2*t,h+1.311*t,steps)):
        rows.append([(x+u,y,z+v),(x+p,y,z+q),(x+p,y+depth,z+q),(x+u,y+depth,z+v)])
    rings(b,rows,m)


def cusp(b,x,y,z,r,count,m,inner):
    b.tube((x,y+.053,z),(x,y,z),r,m,n=12)
    for i in range(count):
        a = i*2*pi/count+pi/2
        u,v = x+r*.469*cos(a),z+r*.469*sin(a)
        b.tube((u,y+.017,v),(u,y-.014,v),r*.376,inner,n=8)
    b.tube((x,y,z),(x,y-.022,z),.286*r,inner,n=7)


def lancet(b,x,y,z,w,h,glazing,*,ornate=True,trim=light):
    rise = w*.746
    spring = z+h-rise
    band = w*.079
    panel(b,[(x-w/2,y,z),(x+w/2,y,z)]+[(x+u,y,spring+v) for u,v in pointed(w,rise)],shade)
    panel(b,[(x-.423*w,y-.008,z+.05),(x+.423*w,y-.008,z+.05)]+
          [(x+u,y-.008,spring+v) for u,v in pointed(w*.846,rise*.824,5)],glazing)
    vault(b,x,y-.063,spring,w,rise,band,.128,trim)
    b.block(x,y-.043,z,w*1.251,.142,.099*w,sand)
    for side in (-1,1):
        b.block(x+side*(w+band)*.5,y-.026,(z+spring)/2,band,.113,spring-z,trim)
        if ornate:
            vault(b,x+side*.206*w,y-.046,spring-.076*w,w*.347,w*.286,
                  .053*w,.048,trim,4)
    b.block(x,y-.033,(z+spring)/2,.057*w,.055,spring-z+.104*w,trim)
    if ornate:
        cusp(b,x,y-.061,spring+.328*w,w*.154,3,trim,cobalt)
        for j in (1,2):
            b.block(x,y-.021,z+(spring-z)*j*.335,.837*w,.023,.033*w,lead)


def dial():
    """The eastern sun dial has a lunar globe and a single pointer."""
    b = city_parts()
    z = 4.092
    b.block(0,-.179,z,1.897,.361,1.872,sand)
    b.block(0,-.362,z,1.736,.077,1.749,blue)
    for side in (-1,1):
        b.block(0,-.433,z+.858*side,1.748,.083,.053,gilt)
        b.block(.856*side,-.436,z,.047,.077,1.746,gilt)
        for updown in (-1,1):
            cusp(b,.682*side,-.458,z+.684*updown,.116,4,gilt,blue)
    def disc(r,y,k,m,a=0.,u=z,n=40):
        b.tube((a,-y,u),(a,-y-k,u),r,m,n=n)
    disc(.84,.398,.056,gilt)
    disc(.788,.454,.018,clock)
    disc(.596,.472,.018,gilt)
    disc(.556,.49,.017,blue)
    for i in range(24):
        a = i*pi/12
        def point(r,y,t=a):
            return r*sin(t),y,z+r*cos(t)
        panel(b,[point(.177,-.518,a-.131),point(.536 if i%2==0 else .422,-.518),
                 point(.177,-.518,a+.131)],gilt)
        b.tube(point(.629,-.491),point(.749 if i%2==0 else .692,-.491),
               .026 if i%2==0 else .014,shade,n=5)
        if i%6==0:
            b.tube(point(.64,-.488,a+.086),point(.748,-.488,a+.086),.016,shade,n=4)
    disc(.213,.507,.043,gilt,n=24)
    disc(.191,.55,.012,tiles[4],n=24)
    disc(.114,.518,.04,clock,0,z+.413,16)
    disc(.079,.558,.012,blue,.035,z+.427,12)
    for eye in (-.077,.077):
        disc(.019,.561,.011,shade,eye,z+.047,8)
    a = .928
    b.tube((-.224*cos(a),-.586,z-.224*sin(a)),(.694*cos(a),-.586,z+.694*sin(a)),
           .059,lead,.028,n=7)
    disc(.077,.592,.041,gilt,n=14)
    disc(.054,.592,.014,gilt,.587*cos(a),z+.587*sin(a),8)
    hall(b,'sun and moon')


def ratusz():
    group('06  •  Stary Ratusz')
    east_wall()
    dial()
    roofs()
    campanile()
    south_wall()


def fleuron(b,x,y,z,h,finish=sand,*,ornate=False):
    w = h*.171
    frieze(b,x,y,[(z,w,w),(z+.227*h,.891*w,.891*w),(z+.251*h,1.339*w,1.339*w),
                  (z+.321*h,1.149*w,1.149*w),(z+.751*h,.297*w,.297*w)],finish)
    if ornate:
        for j in range(2):
            u = w*(.739-.164*j)
            v = z+h*(.423+.126*j)
            b.block(x,y,v,u*2,u*2,w*.289,finish)
    b.vertical(x,y,z+h*.701,z+h*.853,w*.148,finish,w*.429,6)
    b.vertical(x,y,z+h*.842,z+h,w*.488,finish,w*.094,6)


def traceries():
    """The pale field carries three tiers of interlaced brick arcades."""
    b = city_parts()
    bottom = 3.748
    height = 3.944
    half = 2.574
    polygon(b,[(-half,bottom),(half,bottom),(0,bottom+height)],-.131,.296,brick)
    polygon(b,[(-half+.118,bottom+.077),(half-.118,bottom+.077),
               (0,bottom+height-.208)],-.166,.048,milk)
    # Build in decreasing widths. The clock interrupts the centre of
    # the lower arches, whose outer lights continue down to the ledge.
    for tier,(n,z,rise) in enumerate(((6,4.151,.692),(4,5.221,.661),(2,6.286,.617))):
        width = .691
        for i in range(n):
            x = width*(i+.5-n*.5)
            foot = z-(.368 if tier==0 else .398)
            vault(b,x,-.254,z,width-.114,rise,.056,.101,carved,7)
            for side in (-1,1):
                x1 = x+side*.153
                vault(b,x1,-.251,z+.006,.244,.232,.037,.093,carved,5)
                # One shared jamb on each division between adjacent lancets.
                if i==0 or side>0:
                    b.block(x+side*width*.5,-.219,(z+foot)/2+.028,.078,.137,z-foot+.061,carved)
            cusp(b,x,-.252,z+.357,.131,3,carved,milk)
            b.block(x,-.219,(z+foot)/2,.047,.116,z-foot+.116,carved)
            if tier>0:
                vault(b,x+.346,-.267,foot+.066,.577,.663,.056,.12,carved,6)
    for s in (-1,1):
        b.tube((s*half,-.236,bottom),(0,-.236,bottom+height),.124,soot,n=6)
        b.tube((s*(half-.186),-.251,bottom),(0,-.251,bottom+height-.289),
               .039,light,n=6)
        for i in range(5):
            x = s*half*(1-i/5)
            z = bottom+height*i/5
            h = 1.264 if i==0 else .998
            # These pinnacles and little trefoils break the roofline.
            b.block(x,-.213,z+.171,.169,.259,.651,carved)
            fleuron(b,x,-.217,z+.366,h*.721,sand,ornate=True)
            b.vertical(x,-.217,z+.364+h*.718,z+.389+h*.788,.036,gilt,n=6)
            b.tube((x,-.148,z+.288),(x-half*s/5,-.148,z+1.07),.029,carved,n=5)
            cusp(b,x-s*.271,-.192,z+.56,.099,3,brick,light)
            for j in (.267,.694):
                b.vertical(x-s*half*j/5,-.147,z+height*j/5,
                           z+height*j/5+.317,.026,carved,n=5)
    b.block(0,-.204,7.532,.246,.321,.611,carved)
    fleuron(b,0,-.216,7.677,.906,sand,ornate=True)
    b.vertical(0,-.216,8.542,8.722,.029,gilt,.012,6)
    b.tube((-.081,-.216,8.672),(.081,-.216,8.672),.021,gilt,n=5)
    hall(b,'east gable')


def stepped_gable(x,z,w,h,*,right=False):
    b = city_parts()
    count = 5
    dx = w/count
    for i in range(count):
        u = (i-2)*dx
        t = h*(1-.261*abs(i-2))
        b.block(u,-.053,z+t*.491,dx+.003,.181,t,brick)
        b.block(u,-.076,z+t,dx+.037,.257,.071,light)
        pane(b,u,-.152,z+.103,.639*dx,t-.221,milk)
        if t>1.126:
            lancet(b,u,-.175,z+.216,.393*dx,t-.617,cobalt,ornate=False,trim=carved)
        for j in range(2):
            q = u+dx*(j-.5)
            if j==1 and i!=4:
                continue
            height = z+h*(1-.261*max(0,abs(i-2)-int(i>2)))
            b.block(q,-.194,(height+z)*.5,.081,.121,height-z+.084,carved)
            fleuron(b,q,-.178,height,.453,sand)
    fleuron(b,0,-.098,z+h,.711,carved,ornate=True)
    for j in range(1,3):
        b.block(0,-.192,z+h*.257*j,w-.872*dx*(j-1),.094,.073,light)
    if right:
        b.block(0,-.094,z-.146,w+.137,.308,.176,light)
        cusp(b,0,-.241,z+h*.754,.136,4,sand,cobalt)
    hall(b,'stepped brick gable',x)


def main_doors(b,x,y,z):
    w = 1.144
    h = .687
    spring = z+1.142
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z)]+[(x+u,y,spring+t) for u,t in pointed(w,h)],shade)
    pane(b,x,y-.007,z,w*.816,1.142,'timber')
    for i in range(7):
        b.block(x+(i-3)*.121,y-.031,z+.501,.019,.023,.974,'bronze')
    for i in range(3):
        vault(b,x,y-.067-i*.047,spring,w+i*.126,h+i*.079,.076,.192,
              (sand,light,carved)[i])
        for s in (-1,1):
            b.vertical(x+s*(.611+i*.066),y-.048-i*.052,z,spring,
                       .051,(sand,light,carved)[i],n=7)
    cusp(b,x,y-.076,spring+.234,.179,4,light,glass)
    for s in (-1,1):
        b.block(x+s*.701,y-.122,spring,.287,.238,.097,light)
        b.block(x+s*.718,y-.114,z+.121,.293,.261,.242,sand)


def east_wall():
    b = city_parts()
    # Three contiguous ranges with slightly different cornice heights.
    for x,w,z in ((0,5.089,3.756),(-3.591,2.092,3.434),(3.514,1.939,3.671)):
        b.block(x,5.18,z*.5,w,10.36,z,brick)
        b.block(x,5.181,.164,w+.048,10.462,.327,sand)
        b.block(x,5.17,z-.079,w+.093,10.566,.144,light)
        b.block(x,5.177,z+.018,w+.166,10.638,.091,carved)
        b.block(x,-.039,1.791,w+.057,.132,.091,sand)
    main_doors(b,-1.373,-.041,.059)
    for i in range(5):
        x = i*.902-1.853
        lancet(b,x,-.022,2.083,.516,1.282 if i!=2 else 1.02,
               (glass,cobalt,'curtain',glass,cobalt)[i])
    for x,m in ((.113,cobalt),(1.151,'curtain'),(2.014,glass)):
        lancet(b,x,-.018,.437,.453,1.073,m,ornate=False)
    for i in range(3):
        for j in range(3):
            x = 3.497+.527*(i-1)
            z = .421+1.116*j
            lancet(b,x,-.027,z,.286,.747,(cobalt,'curtain',glass,'cool')[((i+1)*2+j)%4],
                   ornate=False,trim=sand)
        b.block(3.514,-.064,.247+1.109*i,1.991,.117,.072,light)
    for x in (-3.982,-3.217):
        lancet(b,x,-.026,.321,.409,1.148,'curtain')
    for x in (-2.46,2.462,-4.568,4.416):
        b.block(x,-.098,1.836,.171,.222,3.657,soot)
        b.block(x,-.163,1.759,.226,.229,.166,light)
        b.block(x,-.169,.386,.234,.233,.21,sand)
    hall(b,'Council chamber')
    stepped_gable(-3.591,3.411,2.147,1.71)
    stepped_gable(3.514,3.668,1.993,2.011,right=True)
    traceries()


def tiled_roof(b,x,width,eaves,peak,length,start,cols,rows,seed):
    """Small lozenges in the glazed courses, flashing on the top ridges."""
    random = Random(seed)
    for side in (-1,1):
        def point(i,j):
            t = j/rows
            return (x+side*width*.5*(1-t),start+length*i/cols,eaves+(peak-eaves)*t)
        for i in range(cols):
            for j in range(rows):
                a,p = (i+seed)%8, (j+seed)%8
                r = abs(a-4)+abs(p-4)
                if r==0:
                    m = tiles[5]
                elif r==2:
                    m = tiles[4]
                elif r in (1,3,7):
                    m = random.choice((tiles[2],tiles[2],tiles[3]))
                else:
                    m = random.choice((tiles[0],tiles[0],tiles[1]))
                quad = [point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)]
                panel(b,quad if side<0 else quad[::-1],m)
        for j in range(1,rows):
            b.tube(point(0,j),point(cols,j),.009,tiles[1],n=4)
        b.tube(point(0,0),point(cols,0),.043,lead,n=7)
    b.tube((x,start,peak),(x,start+length,peak),.064,tiles[1],n=8)
    polygon(b,[(x-width*.5+.037,eaves),(x+width*.5-.037,eaves),(x,peak-.044)],
            start+length-.141,.128,brick)


def roofs():
    b = city_parts()
    tiled_roof(b,0,5.213,3.776,7.422,10.474,-.026,41,21,0)
    tiled_roof(b,-3.591,2.244,3.509,5.026,10.517,-.039,43,10,3)
    tiled_roof(b,3.514,2.087,3.741,5.549,10.467,-.041,42,11,1)
    for x in (-3.585,-1.776,1.774,3.517):
        for j in range(5):
            y = .611+j*2.036
            z = (5.173 if x<0 else 5.662) if abs(x)>2 else 5.043
            b.tube((x,y,z-.866),(x,y,z-.193),.079,lead,n=6)
    for y in (1.972,5.137,8.433):
        b.block(-.648,y,6.934,.33,.482,.912,soot)
        b.block(-.648,y,7.422,.374,.564,.153,sand)
        b.block(-.648,y,7.541,.379,.561,.083,brick)
    hall(b,'glazed lozenges')


def gold_ball(b,x,y,z,r):
    lathe(b,x,y,[(z+r*t,r*w) for t,w in
                 ((-.966,.291),(-.471,.932),(.314,.983),(.93,.396))],gilt,9)


def campanile():
    x,y = -2.947,9.787
    b = city_parts()
    b.block(0,0,3.179,1.987,1.987,6.431,brick)
    b.block(0,0,6.374,2.117,2.117,.147,light)
    for face in (0,-pi/2):
        p = city_parts()
        for offset in (-.357,.357):
            lancet(p,offset,-1.005,5.334,.211,.652,shade,ornate=False,trim=sand)
        p.block(0,-1.003,6.113,2.037,.076,.071,sand)
        hall(p,'watch room',x,y,face)
    frieze(b,0,0,[(6.42,2.114,2.114),(6.632,1.736,1.736)],tiles[1])
    lathe(b,0,0,[(6.548,.958),(7.931,.949)],brick,8,pi/8)
    for z,r,h,m in ((6.567,.973,.121,sand),(6.694,1.021,.082,light),
                    (7.686,1.021,.121,light),(7.806,1.082,.184,soot),
                    (7.962,1.107,.122,sand),(8.059,1.172,.082,light)):
        b.vertical(0,0,z,z+h,r,m,n=8)
    for i in range(8):
        a = pi*i/4
        u,v = cos(a),sin(a)
        p,q = cos(a+pi/8),sin(a+pi/8)
        b.vertical(.924*p,.924*q,6.682,7.788,.056,sand,n=6)
        b.vertical(1.019*p,1.019*q,7.947,8.259,.057,light,n=5)
        if i%2==0:
            def disc(r,f,g,m):
                b.tube((u*f,v*f,7.242),(u*g,v*g,7.242),r,m,n=16)
            disc(.371,.846,.907,blue)
            disc(.338,.901,.921,gilt)
            disc(.294,.919,.932,clock)
            for du,dz in ((-.164,.142),(.057,.264)):
                b.tube((u*.951,v*.951,7.242),(u*.951-du*v,v*.951+du*u,7.242+dz),
                       .022,shade,n=4)
        else:
            p = city_parts()
            lancet(p,0,-.884,6.871,.247,.622,glass,ornate=False)
            hall(p,'octagonal clock chamber',x,y,a+pi/2)
    # Hooded gallery. A second, much narrower belfry carries the final needle.
    lathe(b,0,0,[(8.131,.954),(8.184,1.023),(8.281,.796),(8.387,.664)],patina,8,pi/8)
    b.vertical(0,0,8.369,8.933,.371,shade,n=8)
    for i in range(8):
        a = pi*(i+.5)/4
        u,v = cos(a),sin(a)
        b.vertical(u*.574,v*.574,8.323,8.933,.087,copper,.066,6)
        b.vertical(u*.499,v*.499,8.331,8.417,.119,patina,n=6)
        b.vertical(u*.607,v*.607,8.851,8.954,.108,patina,n=6)
    lathe(b,0,0,[(8.886,.727),(8.979,.763),(9.147,.611),(9.218,.416),
                 (9.382,.279),(9.461,.322)],patina,16)
    for i in range(8):
        a = pi*(i+.5)/4
        u,v = cos(a),sin(a)
        b.tube((.741*u,.741*v,8.964),(.291*u,.291*v,9.393),.024,copper,n=5)
        b.vertical(.224*u,.224*v,9.442,9.718,.039,copper,n=5)
    lathe(b,0,0,[(9.683,.322),(9.749,.266),(9.849,.204),(9.953,.122),
                 (10.36,.038)],patina,12)
    b.vertical(0,0,10.267,11.019,.023,patina,.018,6)
    gold_ball(b,0,0,10.409,.094)
    gold_ball(b,0,0,10.915,.081)
    hall(b,'copper lantern',x,y)
    wash('Copper',(x-2.299,y-1.946,7.013),(x,y,8.569),19.331,.883,'ffdcac')


surface('Rynek paving','c6b3a6',.72,texture=('9a8f89',(18,18,12),.011))


def square():
    group('07  •  Rynek')
    grid_mesh('Road bed',62,42,lambda i,j:xyz(*rynek(3.5*i-108.5,j*3.5-137.8),0.),'Rynek paving')
    b = city_parts()
    b.block(0,5.021,.023,10.628,11.835,.041,sand)
    b.block(0,5.057,.063,10.417,11.619,.046,light)
    place(b,'Ratusz • terrace',0,0)


def turret(b,z,r,h,n=8):
    # Scale the roof meridians to a polygonal cone so every panel has
    # a ridge and the courses close as they approach the gilded knob.
    for j in range(n):
        a = (j+.5)*2*pi/n
        def point(i,t):
            k = r*((1-t)**1.243+.031)
            angle = a+2*pi*i/n
            return k*cos(angle),k*sin(angle),z+h*t
        for k in range(9):
            t = k/9
            q = t+1/9
            m = tiles[(0,2,1,4,0,3)[(j*3+k)%6]]
            panel(b,[point(0,t),point(1,t),point(1,q),point(0,q)],m)
            b.tube(point(0,t),point(0,q),.016,carved,n=4)
    b.vertical(0,0,z+h*.942,z+h+.427,.03,gilt,.013,6)
    gold_ball(b,0,0,z+h+.196,.074)


def oriel(x,y,z,r,h,a,*,front=False,full=False):
    b = city_parts()
    lathe(b,0,0,[(z-.714,r*.16),(z-.514,r*.257),(z-.362,r*.71),
                 (z-.104,r*.99),(z,r*1.086)],light,8,pi/8)
    lathe(b,0,0,[(z,r*.957),(z+h*.284,r*.964),(z+h*.907,r*.939),
                 (z+h,r*.992)],brick if full else ochre,8,pi/8)
    for k,t in ((0,1.067),(.242,1.056),(.859,.981),(.995,1.101)):
        b.vertical(0,0,z+(k-.034)*h,z+(k+.026)*h,r*t,light,n=8)
    for i in range(-2,3):
        angle = a+pi*i/4
        q = angle-pi/2
        u,v = rotate(x,y,q,.871*r,0)
        p = city_parts()
        if i in (-1,0,1):
            w = r*.435
            lancet(p,0,-.019,z+h*.297,w,h*.518,cobalt if i==0 else glass,trim=light)
            cusp(p,0,-.069,z+h*.123,r*.126,4,light,carved)
            p.block(0,-.079,z+h*.906,r*.434,.078,.107,light)
            hall(p,'bay windows',u,v,angle)
        t = q+pi/8
        s,w = .961*r*cos(t),.961*r*sin(t)
        b.vertical(s,w,z-.013,z+h,.063,light,.049,6)
        b.vertical(s,w,z+h*.777,z+h*.888,.067,sand,.089,6)
        fleuron(b,s,w,z+h,.367,light)
    if front:
        lathe(b,0,0,[(z+h,.731),(z+h+.328,.116)],patina,8,pi/8)
    else:
        turret(b,z+h+.021,r*1.094,1.706 if full else 1.428)
    hall(b,'oriel',x,y)


def cellar():
    b = city_parts()
    b.block(0,-.216,1.572,1.738,.613,3.136,soot)
    main_doors(b,0,-.524,0.)
    frieze(b,0,-.261,[(1.546,1.391,.721),(1.971,2.026,1.343),
                      (2.103,2.033,1.414)],light)
    b.block(0,-.224,2.939,1.864,1.197,1.697,ochre)
    for x in (-.539,0,.539):
        lancet(b,x,-.836,2.362,.369,.971,cobalt if x==0 else glass)
        for i in (-1,1):
            b.block(x+.257*i,-.873,2.913,.068,.121,1.522,light)
        cusp(b,x,-.919,2.209,.103,4,carved,light)
    for z in (2.244,3.533,3.752):
        b.block(0,-.281,z,1.992,1.36,.107,light)
    polygon(b,[(-.974,3.797),(.974,3.797),(0,5.171)],-.932,.873,ochre)
    for s in (-1,1):
        b.tube((s*.974,-.953,3.743),(0,-.953,5.171),.096,light,n=7)
        b.tube((s*.773,-.959,3.782),(0,-.959,4.877),.052,carved,n=5)
        fleuron(b,s*.859,-.886,3.778,.859,light,ornate=True)
        for y in (-.91,-.34):
            b.block(s*.938,y,2.91,.135,.126,1.857,sand)
        panel(b,[(s*1.021,-.871,3.76),(s*1.027,.637,3.76),
                 (0,.637,5.16),(0,-.889,5.16)],tiles[1])
    fleuron(b,0,-.942,5.021,.588,light)
    b.tube((0,-.919,4.216),(0,-1.041,4.216),.316,lead,n=24)
    b.tube((0,-1.029,4.216),(0,-1.067,4.216),.252,clock,n=24)
    b.tube((0,-1.087,4.216),(.167,-1.087,4.363),.021,lead,n=5)
    b.tube((0,-1.089,4.216),(-.106,-1.089,4.314),.024,lead,n=5)
    hall(b,'Piwnica Świdnicka',-4.633,5.187,-pi/2)


def south_wall():
    b = city_parts()
    b.block(0,-.047,1.872,10.347,.096,3.188,ochre)
    for z in (.374,1.671,1.9,3.331):
        b.block(0,-.101,z,10.476,.117,.124,light)
    for k in range(11):
        u = (k-5)*.933
        b.block(u,-.134,1.277,.106,.191,1.741,sand)
        if k<10:
            lancet(b,u+.462,-.112,.618,.469,.918,'curtain' if k%3 else glass,ornate=False)
            lancet(b,u+.462,-.112,2.061,.528,1.076,cobalt if k%2 else glass)
        fleuron(b,u,-.166,3.317,.617,light)
    hall(b,'south range',-4.641,5.186,-pi/2)
    oriel(-3.592,.109,1.811,.617,1.514,0.,front=True)
    oriel(-4.647,1.081,1.287,.876,2.446,-pi/2,full=True)
    oriel(-4.633,9.223,1.361,.806,2.353,-pi/2)
    cellar()
    for y in (1.193,3.277,5.236,7.446,9.376):
        wash('South range',(-6.613,y-.137,.594),(-4.526,y,3.016),18.046,.907)
    for x in (-3.467,-1.73,.443,2.036,3.763):
        wash('Brickwork',(x,-2.083,.337),(x,0,2.337),17.694,1.316)
    wash('Clock',(0,-2.74,3.687),(0,0,5.427),29.373,1.841,'ffda89')
    wash('Spire',(-3.826,6.854,5.448),(-2.947,9.787,7.034),38.484,1.231,'ffcf84')


glazing = ('curtain','glass pane','cool','smoke','honey','amber',cobalt,glass)
surface(glazing[1],'425667',.23,.37,('24314a',(7,8,1.4),.002))
surface('Dried blossom','d73939',.52,texture=('933b36',(7,11,6),.007))
surface('Box leaves','4d7339',.7,texture=('355134',(8,8,5),.007))


def window_box(b,x,y,z,w,random):
    b.block(x,y-.084,z,w,.161,.111,'terracotta')
    b.block(x,y-.087,z+.067,w+.028,.186,.047,'tile')
    b.block(x,y-.096,z+.099,w*.996,.189,.071,'Box leaves')
    for j in range(10):
        u = x+w*(j-4.5)*.083
        v = y-random.uniform(.069,.21)
        dz = z+random.uniform(.094,.149)
        m = random.choice(('Dried blossom','a8131e','f04636','e85458','Box leaves'))
        b.vertical(u,v,dz-.056,dz+.052,.048,m,.071,5)


def casement(b,x,y,z,w,h,m,trim,*,detail=False,cap=False):
    pane(b,x,y-.009,z,w+.107,h+.098,trim)
    pane(b,x,y-.019,z+.06,w-.013,h-.023,shade)
    pane(b,x,y-.029,z+.083,w*.891,h-.069,m)
    b.block(x,y-.047,z+.537*h,.029,.034,h-.037,trim)
    b.block(x,y-.047,z+.682*h,w,.034,.029,trim)
    b.block(x,y-.046,z+.031,w+.151,.134,.084,trim)
    if detail:
        b.block(x,y-.046,z+h+.116,w+.183,.114,.084,trim)
        for s in (-1,1):
            b.block(x+s*(w*.5+.026),y-.024,z+.562*h,.063,.096,h+.136,trim)
            b.block(x+s*.386*w,y-.042,z-.018,.083,.097,.118,trim)
    if cap:
        polygon(b,[(x-w*.673,z+h+.15),(x+w*.673,z+h+.15),(x,z+h+.323)],y-.096,.144,trim)


def stall(b,x,z,w,h,r,*,ornate=True):
    m = r.choice(('smoke','honey','curtain','amber',glass))
    band = w*.073
    arch(b,x,-.039,z,w,h,.384*w,shade,10)
    arch(b,x,-.046,z+.087,w*.842,h-.147,.349*w,m,9)
    b.block(x,-.059,z+.456*h,.041,.081,.799*h,'timber')
    b.block(x,-.079,z+h-.364*w,.942*w,.083,.061,'timber')
    b.block(x,-.091,z+.127,w+.062,.104,.214,'timber')
    if ornate:
        t = z+h-.384*w
        archivolt(b,x,-.123,t,w*.5,.384*w,band,.147,light,8)
        for s in (-1,1):
            b.block(x+s*(w+band)*.5,-.063,(z+t)/2,band,.122,t-z,sand)
        b.block(x,-.119,z+h,.141,.163,.161,light)


def volute(b,x,y,z,r,side,m):
    def p(t):
        a = t*1.674*pi
        reach = r*(1-.847*t)
        return x+side*reach*cos(a),y,z+reach*sin(a)
    for i in range(10):
        b.tube(p(i/10),p((i+1)/10),r*.191,m,n=5)


def frontispiece(b,w,h,rise,kind,body,trim,random):
    """A shaped wall in front of the pitched merchant-house roof."""
    profiles = (
        ((.514,0),(.514,.161),(.417,.161),(.384,.249),(.343,.418),
         (.314,.631),(.291,.717),(.218,.814),(.151,.819),(.121,.894),(.061,.982)),
        ((.51,0),(.514,.108),(.448,.122),(.419,.292),(.341,.364),(.319,.514),
         (.253,.546),(.251,.782),(.144,.791),(.106,.934)),
        ((.521,0),(.513,.224),(.391,.233),(.346,.471),(.296,.659),
         (.333,.706),(.248,.797),(.218,.904),(.122,.979)),
        ((.527,0),(.512,.113),(.417,.124),(.367,.249),(.361,.687),
         (.267,.701),(.281,.803),(.149,.899),(.087,.987)))
    profile = [(w*u,h+rise*v) for u,v in profiles[kind]]
    profile.append((0,h+rise))
    outline = profile+[(-x,z) for x,z in profile[-2::-1]]
    polygon(b,outline,-.12,.297,body)
    for p,q in zip(outline,outline[1:]):
        b.tube((p[0],-.128,p[1]),(q[0],-.128,q[1]),.054,trim,n=6)
    for s in (-1,1):
        x = s*w*.162
        if w>2.671:
            casement(b,x*.754,-.126,h+.189*rise,.271,.326*rise,
                     random.choice(('curtain','cool','smoke')),trim)
        b.block(s*.241*w,-.154,h+.351*rise,.101,.102,.563*rise,trim)
        b.block(s*.241*w,-.157,h+.598*rise,.166,.146,.121,trim)
        if kind in (0,2,3):
            volute(b,s*w*.39,-.171,h+.242*rise,min(.181,w*.061),s,trim)
        if kind in (1,3):
            fleuron(b,s*.438*w,-.092,h+.129*rise,.47,trim)
        if kind==1:
            fleuron(b,s*.251*w,-.08,h+.759*rise,.363,trim)
    if w<=2.671:
        casement(b,0,-.126,h+.157*rise,.433,.357*rise,'curtain',trim,detail=True)
    b.block(0,-.131,h+.099*rise,w*.963,.199,.097,trim)
    b.block(0,-.116,h+.616*rise,w*.592,.161,.071,trim)
    cusp(b,0,-.178,h+.764*rise,rise*.107,4,trim,sand)
    if kind in (0,1):
        b.vertical(0,-.061,h+rise-.031,h+rise+.198,.031,'bronze',n=6)
        gold_ball(b,0,-.061,h+rise+.179,.072)


def kamienica(u,v,a,w,depth,h,storeys,bays,kind,tone,roof,seed,*,detail=True):
    b = city_parts()
    r = Random(seed)
    trim = r.choice((light,'cream','white',milk))
    rise = r.uniform(1.414,1.977)
    pitch = w/bays
    floor = (h-1.184)/(storeys-1)
    b.block(0,depth/2,h*.5,w,depth,h,tone)
    b.block(0,depth/2,.119,w+.062,depth+.096,.238,sand)
    b.block(0,depth*.5,1.157,w+.074,depth+.132,.113,trim)
    for s in (-1,1):
        x = s*(w*.5-.117)
        b.block(x,-.028,(h+1.03)*.5,.124,.139,h-1.057,trim)
        b.block(x,-.043,h-.178,.207,.192,.162,trim)
        if kind%2:
            for i in range(5):
                b.block(x,-.036,.112+.194*i,.169,.121,.18,trim)
        else:
            b.block(x,-.033,.553,.166,.138,1.109,trim)
    for i in range(bays):
        x = pitch*(i-(bays-1)*.5)
        stall(b,x,.013,.694*pitch,.991,r,ornate=detail)
        for j in range(storeys-1):
            z = 1.123+floor*(j+.141)
            casement(b,x,0,z,pitch*r.uniform(.446,.491),floor*.552,r.choice(glazing),
                     trim,detail=detail,cap=j==0 and kind in (0,2))
            if j==0 and detail and r.random()<.817:
                window_box(b,x,-.039,z,.616*pitch,r)
    for s in (-1,1):
        x = s*(w*.5+.019)
        for i in range(4):
            y = depth*(i+.5)/4
            for j in range(storeys):
                z = .306 if j==0 else 1.16+floor*(j-.774)
                h0 = .641 if j==0 else floor*.48
                panel(b,[(x,y+q*s,z+d) for q,d in ((-.186,0),(.186,0),(.186,h0),(-.186,h0))],
                      r.choice(glazing))
    b.block(0,depth/2,h-.081,w+.088,depth+.251,.193,trim)
    b.block(0,depth/2,h+.073,w+.113,depth+.267,.053,sand)
    p = h+rise*.869
    end = w*.494
    for s in (-1,1):
        panel(b,[(s*end,.098,h+.106),(s*end,depth+.078,h+.106),
                 (0,depth+.078,p),(0,.098,p)],roof)
        b.tube((s*end,.104,h+.103),(s*end,depth+.064,h+.103),.044,lead,n=6)
    polygon(b,[(-end,h),(end,h),(0,p)],depth-.088,.092,tone)
    b.tube((0,.076,p),(0,depth+.093,p),.061,'tile',n=6)
    for j in range(2 if detail else 1):
        x = (.236 if j else -.219)*w
        y = depth*r.uniform(.287,.841)
        z = p-rise*.321
        b.block(x,y,z,.263,.376,.868,'brick')
        b.block(x,y,z+.412,.317,.429,.137,light)
    frontispiece(b,w,h,rise,kind,tone,trim,r)
    place(b,'Rynek • kamienica',u,v,-.017,a)


def merchants():
    group('09  •  Kamienice')
    west = ((3.219,4.117,4,3,0,'de9442'),(2.883,3.716,4,3,3,'8eb0a4'),
            (3.371,4.284,4,4,2,'d8645b'),(3.164,3.367,3,3,0,'edc379'),
            (2.912,4.211,4,3,1,'a88574'),(3.169,3.799,4,3,2,'eda25b'),
            (3.618,4.087,4,4,0,'a76a5a'),(2.664,3.218,3,3,3,'c6c193'),
            (3.12,4.33,4,3,1,'d89158'),(3.04,3.977,4,4,2,'b9ae94'))
    east = ((2.726,3.779,4,3,2,'ddae60'),(3.183,4.073,4,3,0,'c96051'),
            (2.673,3.391,3,3,1,'86ada1'),(3.463,3.947,4,4,3,'efb955'),
            (3.311,3.416,3,3,0,'dca09c'),(3.51,4.063,4,4,2,'ab6f59'),
            (2.933,3.751,4,3,3,'92a09a'),(2.86,3.691,3,3,0,'ed8655'),
            (3.187,3.56,3,3,1,'e2b08d'),(3.512,4.11,4,4,2,'b8866a'),
            (3.216,3.847,4,3,3,'d98c67'))
    for side,facades in ((-1,west),(1,east)):
        corner = (-11.86,-2.657,radians(-9.884)) if side<0 else (5.811,1.277,radians(-2.361))
        position = 0.
        for i,(w,h,n,bays,kind,tint) in enumerate(facades):
            u,v = rotate(*corner,side*(position+.5*w),.159*sin(i*3.27))
            roof = ('tile','redtile','a3573c','a8412a','tile')[i%5]
            kamienica(u,v,corner[2],w,4.914+.341*sin(i*.917),h,n,bays,kind,
                      tint,roof,761+31*i+side,detail=i<6)
            position += w+.134+(1.883 if i==3 else 0)


walls = ('cream','e8b987','e29877','efdcad','a2b59c','d2aca6','ddad83',
         'f3b069','white','e4cdb2','bb8766','ce875b','c6aa7a','c7796a')
street_roofs = ('tile',city_pantiles('Dachówka • jasna','b56043','7f3d28'),city_pantiles('Dachówka • ciemna','9a452d','662a1c'),
                city_pantiles('Dachówka • miodowa','bd6b43','86452a'),'slate',city_pantiles('Dachówka • stara','9e5240','6d3426'),
                'tile',city_pantiles('Dachówka • brunatna','985540','673626'))
quarters = [District('Sukiennice',461,.084,roof_course=.12,clear=(-46.,20.))]
town = bd.City('Stare Miasto',3614,start=-24.,near=16.,far=100.,level=-.03,top=.437,turn=axis,
               cell=(9.4,8.3),storey=.6,pitch=.43,haze=(.05,.5))


def horizon():
    """The camera looks west-north-west. The south, with Sky Tower and the Sobótka massif,
    lies on the left. St Elizabeth's and the Odra are on the right."""
    group('10  •  Wrocław po Sudety')
    for u,v,w,l,a in ((0,5.4,13.4,17.4,0),(25.5,3.4,42.,9.6,0),(-30.,2.4,38.,8.4,-.1725)):
        town.reserve(*rynek(u,v),w,l,axis+a)
    # The river runs straight away from the viewer behind the northern houses. Only that
    # reach of it clears their roofs.
    town.river([(62.,24.),(26.,24.),(16.,30.),(13.4,44.),(13.4,60.),(12.4,75.),(2.,87.),(-22.,93.),(-60.,95.)],8.6)
    town.island(14.6,69.5,5.,6.4,.1,trees=16)
    town.avenue([(-44.,14.),(-17.,27.),(3.,34.),(10.,40.),(28.,49.),(60.,52.)],1.5)
    st_elizabeth()
    island_spires()
    def skyline(u,top,parts,turn=.4,**look):
        town.put(parts,*town.spot(u,top),turn,**look)
    skyline(-8.2,.4415,bd.skyscraper(6.6,1.2,style='round',pitch=.13,storey=.17),name='Sky Tower')
    skyline(-7.45,.4425,bd.skyscraper(2.9,1.4,.9,pitch=.13,storey=.17),name='Sky Tower • biura')
    skyline(-12.6,.452,bd.church(4.6,2,wall='brick',head='needle',cap='slate'),1.1,name='Św. Jan Chrzciciel',flood=.3)
    skyline(-6.1,.4555,bd.tower(3.9,.9,head='tent',top=1.25,cap='tile',clock=False),name='Wieża Ciśnień',flood=.4)
    skyline(-5.5,.4445,bd.stadium(3.2,2.6,.6,masts=0,tone='dcdcd8'),name='Stadion',flood=.5)
    for i in range(6):
        skyline(11.4+1.15*i,.4475-.0008*(i%3),bd.skyscraper(2.9+.2*(i%2),.95,.8,style='slab',tone='d8cbb9',pitch=.13,storey=.16),
                axis,name='Manhattan')
    for u,h in ((4.4,3.6),(4.9,4.)):
        skyline(u,.4405,bd.chimney(h),name='Elektrociepłownia')
    town.put(bd.bridge(9.6,1.9,'suspension',tone='5f7480',pylon='c2b29a',deck=.3),13.4,58.,.02,name='Most Grunwaldzki',sink=.3,flood=.5)
    town.put(bd.church(2.9,1,wall='brick',head='tent',cap='tile'),8.4,71.,.7,name='Najświętsza Maria na Piasku',flood=.35)
    x,d = town.spot(2.9,.4385)
    town.put(bd.bridge(8.,3.6,'stayed',tone='d9d7d2',deck=.2),x,d,.12,name='Most Rędziński',flood=.3)
    r = Random(3614)
    def kinds(x,d):
        # The promenade on the old ramparts rings the medieval town.
        if d<21.+.12*x:
            return 'old'
        if d<30.+.12*x:
            return r.choice(('park','park','quarter'))
        if d<66.:
            return r.choice(('quarter','quarter','quarter','quarter','park','square'))
        return r.choice(('estate','villas','estate','villas','park','industry'))
    town.fill(kinds=kinds,where=lambda x,d: local(x,d)[1] > 9.,leafy=.8,
              walls=('f0dcb8','e8b987','d9967a','efe6d6','c7796a','cbb58f','b3b8a4'),lamps=7,apron=.5)
    town.stats()
    # Ślęża stands alone on the plain, in front of the Owl and the Giant Mountains.
    bd.mountains('Karkonosze',[(-34,1.5),(-27,2.1),(-22,1.7),(-17.5,2.4),(-14,1.9),(-10.4,2.9),(-9.4,2.2),(-5.4,2.1),
                 (-3.2,2.5),(-1.2,2.),(1.6,2.2),(5,1.5),(7.4,1.6),(10,1.05),(15,.65),(21,.4),(34,.3)],d=205.,foot=.4345,
                 haze=.5,sky=.14,rugged=.62,snow=1.8,treeline=.55,seed=11)
    bd.hills('Góry Sowie',[(-34,1.2),(-25,1.5),(-19,1.05),(-15.5,1.3),(-12,.8),(-3.5,1.),(0,1.2),(5,.75),(9,.35),(34,.3)],
             d=180.,foot=.4355,haze=.43,sky=.1,seed=4)
    bd.hills('Ślęża',[(-34,.15),(-16,.3),(-13.4,.9),(-11.6,.7),(-9.4,1.6),(-6.8,2.75),(-5.2,1.7),(-2.6,.6),(.5,.25),
             (8,.2),(12.5,.45),(17,.65),(22,.4),(34,.5)],d=160.,foot=.4365,haze=.3,seed=2,rugged=.42,lights=70,spread=3.4)


def distant_roof(b,w,h,r,length,patterned=False):
    for s in (-1,1):
        def point(i,j):
            return w*.5*s*(1-j/9),length*(i/19-.5),h+r*j/9
        for i in range(19):
            for j in range(9):
                m = ('tile',patina)[(i+j//2)%2] if patterned else 'slate'
                face = [point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)]
                panel(b,face if s<0 else face[::-1],m)
        polygon(b,[(-w*.5+.03,h),(w*.5-.03,h),(0,h+r-.043)],s*(length*.5-.077),.101,brick)


def st_elizabeth():
    b = city_parts()
    b.block(.247,0,1.361,4.116,7.762,3.862,brick)
    b.block(0,0,2.077,2.537,7.887,4.783,brick)
    b.block(0,0,4.462,2.637,7.918,.096,light)
    distant_roof(b,2.778,4.49,1.549,7.941,True)
    for j in range(6):
        y = (j-2.5)*1.269
        b.block(-1.298,y,3.556,.061,.412,1.344,cobalt)
        b.block(-1.328,y,3.551,.057,.064,1.407,sand)
        b.block(-1.332,y+.524,3.596,.118,.137,1.668,soot)
    for i in range(4):
        lancet(b,-1.094+i*.851,-3.929,.884,.479,2.115,'curtain',ornate=False)
    p,q = town.spot(2.9,.5035)
    town.put(b,*rotate(p,q,axis,2.38,2.04),axis,name='Św. Elżbieta • nawa',haze=.16,flood=.2,scale=1.1)
    b = city_parts()
    b.block(0,0,3.266,1.653,1.657,6.842,brick)
    for z in (3.077,4.643,5.117,6.421,6.596):
        b.block(0,0,z,1.782,1.781,.094,sand)
    for x in (-.338,.338):
        lancet(b,x,-.836,5.233,.301,.873,shade,ornate=False,trim=soot)
        lancet(b,x,-.836,3.507,.258,.931,'curtain',ornate=False,trim=soot)
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.799,j*.799,5.261,.151,.156,2.531,carved)
            fleuron(b,i*.799,j*.799,6.584,.468,light)
    lathe(b,0,0,[(6.616,1.037),(6.774,.937),(7.11,.871),(7.42,.596),
                 (7.523,.363),(7.607,.391)],patina,12)
    b.vertical(0,0,7.601,7.967,.217,glass,n=8)
    for i in range(8):
        b.vertical(.3*cos(pi*i/4),.3*sin(pi*i/4),7.597,7.993,.041,copper,n=5)
    lathe(b,0,0,[(7.976,.378),(8.146,.347),(8.324,.136),(8.548,.054)],patina,12)
    gold_ball(b,0,0,8.593,.073)
    town.put(b,p,q,axis,name='Św. Elżbieta • wieża',haze=.13,flood=.35,scale=1.2)


def island_spires():
    b = city_parts()
    b.block(0,0,1.229,4.372,7.329,3.713,brick)
    b.block(0,0,3.241,2.544,7.441,2.734,brick)
    distant_roof(b,2.647,4.633,1.837,7.618)
    for j in range(6):
        y = (j-2.5)*1.206
        b.block(-1.275,y,3.764,.068,.354,1.068,shade)
        b.block(-1.306,y+.548,3.729,.116,.211,1.892,soot)
        b.block(-1.013,y,4.971,.539,.387,.618,brick)
        b.block(-1.29,y,5.104,.044,.173,.267,glass)
        b.block(-1.023,y,5.294,.627,.488,.086,lead)
    lathe(b,0,.581,[(6.059,.292),(6.683,.257),(6.796,.292),
                    (7.487,.044)],patina,8,pi/8)
    gold_ball(b,0,.581,7.538,.077)
    for s in (-1,1):
        x = 1.654*s
        b.block(x,-3.239,2.557,1.294,1.252,6.256,brick)
        for z in (2.913,4.118,5.343,5.629):
            b.block(x,-3.24,z,1.396,1.387,.084,sand)
        for i in (-1,1):
            lancet(b,x+i*.243,-3.892,4.326,.206,.831,shade,ornate=False,trim=soot)
            for j in (-1,1):
                fleuron(b,x+i*.536,-3.239+j*.54,5.647,.874,patina)
        lathe(b,x,-3.239,[(5.649,.729),(6.081,.421),(8.61,.063)],patina,8,pi/8)
        b.vertical(x,-3.239,8.547,8.932,.023,gilt,n=6)
    town.put(b,14.9,69.,axis+.2,name='Katedra na Ostrowie Tumskim',flood=.45,scale=.56)


def local(x,d):
    return rotate(0,0,-axis,x-1.884,d+1.83)


def streets():
    group('11  •  Zaułki')
    r = Random(643)
    # Two short back streets and the shops around the near-side café.
    # Leave a deep view up the middle of the Rynek between the parasols.
    for side,x,d,a in ((-1,-10.463,-24.819,.243),(1,11.583,-18.573,.318),
                       (-1,-9.764,-43.116,.117),(1,13.236,-40.64,-.371),
                       (-1,-10.357,-64.915,.319),(1,9.413,-63.281,-.143)):
        start = 0
        for i in range(6):
            w = r.uniform(3.257,4.136)
            pos = side*(start+w*.5)
            p,q = rotate(x,d,a,pos,.141*sin(i*.63))
            u,v = local(p,q)
            height = r.uniform(3.784,5.37)
            kamienica(u,v,a-axis,w,5.143,height,4,r.randint(3,4),r.randrange(4),
                      r.choice(walls),r.choice(street_roofs),r.getrandbits(16),detail=False)
            start += w+.168
    for side in (-1,1):
        for j in range(10):
            t = -31.731-j*6.821
            for i in range(3):
                x = side*(12.634+i*5.218)
                if j in (1,2,4,5):
                    continue
                d = t+r.uniform(-.257,.256)
                w,h = r.uniform(3.864,4.594),r.uniform(3.343,4.826)
                tint,roof = r.choice(walls),r.choice(street_roofs)
                if (i+j)%3 != 2:
                    # Gabled merchants' houses, like the rows in the middle.
                    u,v = local(x,d-2.22)
                    kamienica(u,v,.037*side-axis,w,4.447,h,4,4,(3*i+j)%4,tint,roof,911+37*i+101*j+side,detail=False)
                else:
                    quarters[0].house(x,d,-.016,w,4.447,h,4,tint,roof,.037*side,style='hip',bays=4,dormers=True)


surface('Rose granite','bd9084',.72,texture=('7e645c',(9,14,4),.006))
surface('Silesian granite','d7cdc1',.72,texture=('a99e92',(12,15,3),.007))
surface('Dark setts','756861',.71,texture=('4b4948',(11,11,4),.009))
surface('Warm pavers','bf9f83',.72,texture=('816653',(17,19,8),.008))


def setts():
    nt = material('Rynek paving').node_tree
    bs = nt.nodes['Principled BSDF']
    bond = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],bond.inputs['Vector'])
    for slot,value in (('Scale',1.),('Brick Width',.433),('Row Height',.274),
                       ('Mortar Size',.009),('Mortar Smooth',.79)):
        bond.inputs[slot].default_value = value
    bond.inputs['Color1'].default_value = (.958,.921,.853,1)
    bond.inputs['Color2'].default_value = (.53,.563,.562,1)
    bond.inputs['Mortar'].default_value = (.267,.251,.244,1)
    tint = nt.nodes.new('ShaderNodeMixRGB')
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = .803
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    nt.links.new(bond.outputs['Color'],tint.inputs[2])
    nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
    joints = nt.nodes.new('ShaderNodeBump')
    joints.invert = True
    joints.inputs['Distance'].default_value = .017
    joints.inputs['Strength'].default_value = .421
    nt.links.new(bond.outputs['Fac'],joints.inputs['Height'])
    nt.links.new(bs.inputs['Normal'].links[0].from_socket,joints.inputs['Normal'])
    nt.links.new(joints.outputs[0],bs.inputs['Normal'])


def rosette(x,d,r):
    """Granite fans set into the courts between the café terraces."""
    b = city_parts()
    def ray(radius,k):
        a = 2*pi*k
        return radius*r*cos(a),radius*r*sin(a),.018
    for i in range(16):
        a,c = i/16,(i+1)/16
        v = .636 if i%2 else .873
        panel(b,[ray(0,0),ray(.319,a),ray(v,(a+c)/2)],'Silesian granite')
        panel(b,[ray(0,0),ray(v,(a+c)/2),ray(.319,c)],'Warm pavers')
        panel(b,[ray(.319,a),ray(.834,a),ray(v,(a+c)/2)],'Dark setts')
        panel(b,[ray(.319,c),ray(v,(a+c)/2),ray(.834,c)],'Rose granite')
    for i in range(64):
        a,c = i/64,(i+1)/64
        panel(b,[ray(.898,a),ray(.947,a),ray(.947,c),ray(.898,c)],
              'Silesian granite' if i%2 else 'Dark setts')
        panel(b,[ray(.951,a),ray(1,a),ray(1,c),ray(.951,c)],'Warm pavers')
    b.draw('Ground cover • stone mosaic',x,d,0.)


def paving():
    group('12  •  Granite and porphyry')
    setts()
    b = city_parts()
    for i in range(18):
        y = -5.273-5.017*i
        for j in range(16):
            x = -30.4+j*3.743
            panel(b,[(x,y,.004),(x+3.726,y,.004),(x+3.726,y+.116,.004),
                     (x,y+.116,.004)],'Dark setts')
            panel(b,[(x,y+.121,.004),(x+3.72,y+.121,.004),
                     (x+3.72,y+.281,.004),(x,y+.281,.004)],'Silesian granite')
    for side in (-1,1):
        for k in range(7):
            x = side*(4.563+4.141*k)
            for j in range(122):
                if j%7==6:
                    continue
                y = -4.932-j*.7167
                u = x+.087
                tint = ('Silesian granite','Warm pavers','Silesian granite','Rose granite')[j%4]
                panel(b,[(u,y,.006),(u,y-.687,.006),(u+.344,y-.687,.006),(u+.344,y,.006)],tint)
    b.draw('Ground cover • paver ribbons',0,0,0)
    for x,d,r in ((-.571,-15.421,3.143),(.217,-36.916,3.169),(-.316,-61.336,3.456)):
        rosette(x,d,r)


def stone_pillar():
    """The Pręgierz marks the old line of entry from the east."""
    b = city_parts()
    lathe(b,0,0,[(0,.451),(.071,.451),(.071,.347),(.164,.347),
                 (.164,.283),(.217,.283),(.349,.146),(.401,.148)],sand,8,pi/8)
    lathe(b,0,0,[(.376,.176),(.426,.18),(.564,.104),(1.227,.094),
                 (1.36,.163),(1.398,.233),(1.463,.24)],light,8,pi/8)
    for k in range(6):
        a = 2*pi*k/6
        x,y = .177*cos(a),.177*sin(a)
        b.vertical(x,y,1.437,1.857,.029,light,n=5)
        fleuron(b,x,y,1.724,.308,sand)
        b.tube((x,y,1.751),(.083*cos(a),.083*sin(a),1.936),.026,sand,n=5)
    lathe(b,0,0,[(1.841,.131),(1.954,.143),(2.144,.068),(2.186,.091)],sand,8)
    for s in (-1,1):
        b.tube((s*.029,0,2.172),(s*.023,0,2.264),.013,light,n=5)
        b.tube((s*.039,0,2.313),(s*.103,-.043,2.32+s*.034),.012,sand,n=5)
    b.vertical(0,0,2.236,2.344,.063,light,.041,7)
    b.vertical(0,0,2.333,2.406,.037,sand,.03,7)
    place(b,'Rynek • Pręgierz',3.873,-3.761,.014)
    wash('Stone lantern',(4.497,-4.573,.17),(3.873,-3.761,1.727),6.144,.427)


def fans():
    b = city_parts()
    r = Random(848)
    for j in range(283):
        d = -4.336-j*.311
        for i in range(79):
            x = -13.12+.337*i+.1685*(j%2)
            def point(u,v):
                return u,d+v+.238*cos(1.807*u+.226*d),.002
            m = r.choice(('Silesian granite','Warm pavers','Rynek paving','Rynek paving',
                          'Silesian granite','Rose granite','Rynek paving'))
            panel(b,[point(x,.011),point(x+.322,.011),point(x+.322,.294),point(x,.294)],m)
    b.draw('Ground cover • curved courses',0,0,0)


cloth = 'Cream linen'
red = 'Maroon cloth'
pine = 'Café green'
iron = 'Cast iron'
wood = 'Bent wood'
halo = 'Milk glass'
surface(cloth,'fff7df',.78,texture=('edc285',(15,19,13),.004),glow=.143)
surface(red,'bf332c',.73,texture=('882319',(11,12,18),.006))
surface(pine,'397a67',.74,texture=('1a4a40',(8,9,12),.006))
surface(iron,'41403a',.41,.47,('1a1c21',(6,6,4),.003))
surface(wood,'c2844a',.58,texture=('713922',(1,11,9),.005))
surface(halo,'ffe7ad',.28,glow=5.817)
surface('Beeswax','ffab38',.31,glow=4.179)


def chair(b,x,y,a,colour,detail):
    def p(u,v,z):
        return (*rotate(x,y,a,u,v),z)
    b.vertical(x,y,.099,.127,.106,wood,n=9)
    for s in (-1,1):
        b.tube(p(s*.088,.093,0),p(s*.065,.066,.114),.011,iron,n=4)
        b.tube(p(s*.083,-.089,0),p(s*.069,-.084,.254),.013,iron,n=5)
    b.tube(p(-.086,-.086,.234),p(.086,-.086,.234),.027,colour,n=6)
    if detail:
        b.tube(p(-.074,-.087,.178),p(.074,-.087,.178),.018,colour,n=5)


def cafe(x,d,s,a,stripes=None,*,detail=True):
    r = Random(round(981*x+651*d))
    b = city_parts()
    lathe(b,0,0,[(0,.141),(.037,.124),(.054,.024),(1.096,.021)],wood,7)
    # Ten sagging panels and a scalloped valance below the spokes.
    for k in range(10):
        m = stripes if stripes and k%2==1 else cloth
        def arc(t,w,h):
            angle = (k+t)*pi/5
            sag = sin(pi*t)
            return w*cos(angle),w*sin(angle),h-w*.032*sag
        edge = [arc(j*.5,.913,.807) for j in range(3)]
        fold = [arc(j*.5,.547,.941) for j in range(3)]
        for j in range(2):
            panel(b,[(0,0,1.072),fold[j],fold[j+1]],m)
            panel(b,[fold[j],edge[j],edge[j+1],fold[j+1]],m)
            panel(b,[edge[j],arc(j*.5,.913,.733),arc((j+1)*.5,.913,.733),edge[j+1]],m)
        if detail:
            b.tube((0,0,.989),edge[0],.011,wood,n=5)
    gold_ball(b,0,0,1.096,.039)
    for i in range(3):
        t = 2*pi*i/3
        u,v = .519*cos(t),.519*sin(t)
        b.vertical(u,v,0,.063,.096,iron,.037,n=7)
        b.vertical(u,v,.047,.229,.019,iron,n=5)
        b.vertical(u,v,.207,.244,.194,r.choice((wood,cloth,'sandstone')),n=12)
        b.vertical(u,v,.241,.291,.023,'Beeswax',n=6)
        for side in (-1,1):
            q = t+side*1.231
            chair(b,u+.269*cos(q),v+.269*sin(q),q+pi/2,r.choice((pine,wood,red)),detail)
    ob = b.draw('Rynek • parasols',x,d,.017,a)
    ob.scale = (s,s,s)
    if detail:
        lamp('Parasol',xyz(x+.064,d-.14,.651*s),1.776*s,.254*s,'ffac4d')


def terrace_group(x,d,a,scale,n,tint,detail=True):
    for i in range(n):
        u,v = rotate(x,d,a,i*scale*2.074,.11*sin(i*2.177))
        stripe = tint if i%3!=1 else None
        cafe(u,v,scale*(1+.061*cos(i*4.31)),a+.32*i,stripe,detail=detail)


def terraces():
    group('13  •  Terasy')
    terrace_group(-14.341,-15.041,.431,.981,5,red)
    terrace_group(-25.65,-19.39,.384,1.113,4,None)
    terrace_group(8.941,.021,.476,.869,4,None)
    terrace_group(17.681,4.391,.518,.954,4,pine)
    terrace_group(-8.909,-30.713,.155,1.112,3,None)
    terrace_group(8.945,-21.817,.251,1.113,6,red)
    terrace_group(6.943,-36.48,-.048,1.207,3,pine,False)
    terrace_group(-17.283,-46.557,.182,1.286,4,None,False)
    terrace_group(5.233,-54.242,-.098,1.247,2,None,False)
    terrace_group(-8.348,-70.322,.391,1.267,3,red,False)
    terrace_group(5.524,-74.557,-.171,1.368,2,pine,False)


bronze = 'Street bronze'
warm = 'Polished bronze'
surface(bronze,'876440',.45,.57,('2b332f',(9,8,8),.008))
surface(warm,'cd9358',.31,.61,('65462f',(8,11,7),.005))


def bulb(b,x,y,z,w):
    # A hexagonal metal frame round an opal pane.
    lathe(b,x,y,[(z,.728*w),(z+1.393*w,w)],halo,6)
    lathe(b,x,y,[(z+1.36*w,1.19*w),(z+1.633*w,1.178*w),
                 (z+2.29*w,.271*w)],iron,6)
    for i in range(6):
        u,v = w*cos(i*pi/3),w*sin(i*pi/3)
        b.tube((x+u*.716,y+v*.716,z),(x+u,y+v,z+1.461*w),.093*w,iron,n=4)
    gold_ball(b,x,y,z+2.337*w,w*.171)


def standard(x,d,h,*,twin=False):
    b = city_parts()
    lathe(b,0,0,[(0,.081),(.077,.079),(.123,.049),(.249,.048),
                 (.292,.062),(.331,.032),(.709,.019),(.764,.04),(.8,.036)],iron,8)
    for k in (.109,.288,.754):
        b.vertical(0,0,k,k+.021,.059 if k<.7 else .037,warm,n=8)
    if twin:
        b.vertical(0,0,.783,.973,.023,iron,.012,6)
        for s in (-1,1):
            b.tube((0,0,.671),(s*.141,0,.787),.021,iron,n=5)
            b.tube((0,0,.787),(s*.146,0,.787),.022,iron,n=5)
            bulb(b,s*.146,0,.792,.071)
    else:
        bulb(b,0,0,.783,.087)
    ob = b.draw('Rynek • latarnie',x,d,.006,.221)
    ob.scale = (h,h,h)
    lamp('Lamp light',xyz(x-.082,d-.043,.846*h),2.694*h*h,.126*h,'ffbe5b')


def lanterns():
    group('14  •  Latarnie')
    for x,d,h in ((-4.941,-7.017,1.364),(5.691,-5.41,1.492),
                  (-10.012,-15.184,1.296),(15.123,1.762,1.387),
                  (-19.616,-19.872,1.482),(22.319,5.396,1.494)):
        standard(x,d,h,twin=True)
    for side in (-1,1):
        for i in range(10):
            d = -13.17-i*7.452+side*1.738
            x = side*(4.092+1.528*cos(i*2.537+.617*side))
            if side<0 and i in (2,7):
                d += 2.266
            standard(x,d,1.387+.189*sin(i),twin=i%4==1)
    for u,v in ((-13.018,-4.541),(-15.978,-3.791),(-19.054,-3.582),
                (-22.577,-2.892),(7.399,-.72),(10.22,-.886),(13.421,-1.023),(17.213,-1.267)):
        wash('Window light',(u,v,.414),(u,v+2.153,1.738),16.413,.933)
    wash('Enamel',(-5.749,4.317,6.163),(-1.651,4.437,5.761),59.228,2.746,'ffdac4')


def krasnal(x,d,h,turn,job):
    """Miniature bronze tradespeople with bent hats and burnished noses."""
    b = city_parts()
    # The nose, boots and accessories have lighter metal where handled.
    for s in (-1,1):
        u = s*.082
        b.tube((u,0,.064),(u,.022,.223),.048,bronze,.059,7)
        b.tube((u,.045,.047),(u,-.127,.047),.053,bronze,.051,7)
        b.tube((u,-.124,.046),(u,-.171,.076),.052,warm,.036,7)
    lathe(b,0,0,[(.166,.147),(.181,.167),(.249,.138),
                 (.387,.123),(.436,.093)],bronze,12,stretch=.881)
    lathe(b,0,0,[(.394,.104),(.448,.149),(.544,.147),(.604,.113)],warm,12)
    for i in range(7):
        u = (i-3)*.031
        b.tube((u,-.104,.462),(u*.637,-.154,.297+abs(u)),.037,bronze,.012,6)
    b.tube((0,-.124,.464),(0,-.183,.458),.047,warm,.032,8)
    b.tube((0,-.177,.462),(0,-.197,.461),.033,warm,.018,7)
    for side in (-1,1):
        b.tube((side*.053,-.116,.509),(side*.055,-.145,.507),.014,shade,n=6)
        b.vertical(side*.137,.017,.409,.499,.023,warm,.032,6)
    hat = [(-.003,.178,.527),(-.001,.187,.574),(-.013,.139,.593),
           (.016,.106,.689),(.072,.076,.754),(.143,.043,.789),(.19,.013,.761)]
    rings(b,[[(u+r*cos(i*pi/5),r*sin(i*pi/5),z-.19*r*sin(i*pi/5))
              for i in range(10)] for u,r,z in hat],bronze)
    gold_ball(b,.189,0,.751,.024)
    for s in (-1,1):
        z = .353 if s==1 and job=='clock' else .286
        b.tube((s*.099,.016,.387),(s*.182,-.046,z),.049,bronze,.042,7)
        b.tube((s*.182,-.046,z),(s*.199,-.168,z+.024),.042,bronze,.031,7)
        b.tube((s*.196,-.159,z+.024),(s*.199,-.206,z+.032),.036,warm,n=7)
    if job=='clock':
        # A toy replica of the clock held in the clockmaker's right hand.
        b.tube((.216,-.189,.446),(.216,-.246,.446),.131,warm,n=16)
        b.tube((.216,-.237,.446),(.216,-.263,.446),.109,clock,n=16)
        b.tube((.216,-.271,.446),(.256,-.271,.537),.014,lead,n=5)
    elif job=='garden':
        lathe(b,.216,-.192,[(.076,.081),(.216,.093),(.241,.133)],warm,8)
        b.tube((.247,-.18,.106),(.383,-.211,.256),.042,bronze,.023,7)
        archivolt(b,.208,-.198,.214,.07,.093,.018,.026,bronze,8)
    else:
        b.tube((-.217,-.191,.314),(-.217,-.19,.232),.023,warm,n=6)
        bulb(b,-.217,-.197,.112,.062)
    ob = b.draw('Rynek • krasnal '+job,x,d,.016,turn)
    ob.scale = (h,h,h)


def dwarves():
    krasnal(-2.517,-6.646,.619,.371,'clock')
    krasnal(5.243,-24.934,.747,-.629,'garden')
    krasnal(-3.477,-43.897,.821,.517,'lantern')
    krasnal(.879,-68.316,.861,-.194,'clock')


greens = [('354426','53672e','739532','a4b22f','c9cd59'),
          ('20382d','3e6331','6f8d2d','97ae46','a4ba49'),
          ('263f31','325337','607937','789541','97af58'),
          ('494528','6b762c','89932f','b7b442','d6bc43')]
blossoms = [('971f3c','d92146','e84571','fa7278'),('af224c','cb4984','f18faa','f7a8a2'),
            ('dab834','ecb036','ffdf53','ffeb83'),('d4cd8e','f7dfc3','fff8c3','fff4de')]
for colors in greens+blossoms:
    for c in colors:
        foliage('Rynek '+c,c)
surface('Chestnut wood','826049',.72,texture=('38281e',(8,11,1),.014))
canopies = [District('Linden canopy • streets',813+i,.047+.095*i) for i in range(5)]


def bunch(b,p,r,palette,random,detail):
    rows = []
    for j,(k,w) in enumerate(((-.699,.318),(-.192,.779),(.418,.658),(.763,.286))):
        row = []
        for i in range(7):
            t = pi*2*(i+.271*j)/7
            a = r*w*random.uniform(.699,1.041)
            row.append(p+Vector((a*cos(t),a*sin(t),r*(k+.063*sin(t*3)))))
        rows.append(row)
    rings(b,rows,random.choice(palette[:2]))
    for j in range((29,73,151)[detail]):
        t = j*2.399+random.uniform(-.26,.26)
        z = random.uniform(-.96,.947)
        w = sqrt(1-z*z)
        step = Vector((w*cos(t),w*sin(t),z))
        lateral = Vector((-sin(t),cos(t),.237))
        stem = p+step*r*random.uniform(.467,.798)
        reach = random.uniform(.313,.518)*r
        tip = stem+(step-up*.181)*reach
        mid = stem.lerp(tip,.533)+up*r*.063
        side = reach*lateral*.249
        tint = random.choice(palette[1:]) if z>0 else random.choice(palette[:3])
        panel(b,[stem,mid-side,tip,mid+side],tint)
        if j%3==1:
            panel(b,[stem,mid+side*.168,tip+side*1.637,mid+side*2.042],palette[2])


def chestnut(x,d,z,h,tone,*,detail=1,pot=False):
    wood,leaves = city_parts(),city_parts()
    palette = ['Rynek '+c for c in greens[tone]]
    r = Random(round(123*x+337*d))
    if pot:
        k = .126*h
        lathe(wood,0,0,[(0,k*.841),(.114,k*.954),(.193,k*.964),
                        (.237,k*1.063),(.298,k*1.065)],'terracotta',12)
        wood.vertical(0,0,.296,.31,k*.974,'earth',n=12)
    base = Vector((h*r.uniform(-.019,.028),0,h*.357))
    wood.tube((0,0,-.119),base,.023*h,'Chestnut wood',.017*h,7)
    count = (6,9,11)[detail]
    for j in range(count):
        a = j*2.399+r.uniform(-.211,.229)
        t = j/(count-1)
        w = h*(.178-.152*t*t)
        stem = base+Vector((w*cos(a),w*sin(a),(.143+.373*t)*h))
        wood.tube(base,stem,.014*h,'Chestnut wood',.006*h,5)
        for k in range(1 if detail==0 else 2):
            u = a+pi*(k+.5)
            p = stem+h*Vector((.063*cos(u),.063*sin(u),r.uniform(-.051,.033)))
            bunch(leaves,p,h*r.uniform(.133,.193),palette,r,detail)
    wood.draw('Rynek • chestnuts',x,d,z)
    if d>1.387:
        ob = canopies[min(4,int(d/7.31))].finish(leaves,x,d,z)
    else:
        ob = leaves.draw('Linden canopy • chestnuts',x,d,z)
    faces = ob.data.polygons
    faces.foreach_set('use_smooth',[True]*len(faces))
    ob['breeze'] = .337


def chestnuts():
    group('15  •  Chestnut trees')
    near = ((-6.251,-8.783,2.103),(-16.541,-15.36,2.321),(-18.086,-18.597,2.676),
            (6.782,-.862,1.827),(10.614,-2.749,2.08),(15.779,2.218,2.278),
            (-7.453,-17.317,2.884),(-12.861,-17.889,2.117),(8.096,-14.718,2.531),
            (11.821,-12.283,2.821),(-6.926,-23.613,3.191),(6.998,-25.592,2.713),
            (-15.683,-27.716,2.887),(15.224,-25.475,3.144),(8.279,-31.174,2.824),
            (-7.782,-36.91,3.136),(5.423,-41.487,3.376),(-9.816,-48.841,3.496),
            (-6.863,-52.787,3.743),(8.369,-48.813,3.724),(-5.036,-58.712,3.824),
            (6.186,-61.338,3.081),(-7.228,-65.613,3.746),(9.214,-68.749,4.079),
            (-6.161,-75.226,4.023),(7.484,-79.845,4.219),(-6.891,-85.383,4.176),
            (8.361,-88.171,3.891))
    for i,(x,d,h) in enumerate(near):
        chestnut(x,d,0,h,i%4,detail=2 if d< -15.344 else 1,pot=True)
    r = Random(84)
    for x,d,h in ((-8.791,2.24,3.17),(-11.416,3.617,4.026),(-15.216,.717,4.097),
                  (-17.163,-4.543,4.354),(-14.811,-5.67,3.621),(-11.422,-1.035,3.627),
                  (-23.714,-10.762,3.183),(-26.068,-9.853,4.34),(-9.233,-1.677,2.71)):
        chestnut(x,d,.0,h,r.randrange(4),detail=1)


def bouquet(x,d,z,size,tone,seed):
    b = city_parts()
    r = Random(seed)
    palette = ['Rynek '+c for c in greens[1]]
    colours = ['Rynek '+c for c in blossoms[tone]]
    for i in range(8):
        a = i*2.399
        w = size*r.uniform(.21,.34)
        p = Vector((size*.431*cos(a),size*.396*sin(a),size*r.uniform(.107,.349)))
        bunch(b,p,w,palette,r,1)
        for j in range(6):
            t = 2.399*j+r.uniform(-.246,.241)
            k = r.uniform(.236,1.181)
            v = p+Vector((w*k*cos(t),w*k*sin(t),w*(1.412-.619*k)))
            h = w*r.uniform(.172,.377)
            for j in range(5):
                angle = a+2*pi*j/5
                step = h*Vector((cos(angle),sin(angle),.423))
                side = h*Vector((-sin(angle),cos(angle),.217))*.603
                panel(b,[v,v+step-side,v+step*1.417,v+step+side],r.choice(colours))
    ob = b.draw('Linden canopy • pelargoniums',x,d,z)
    ob['breeze'] = .341


def tub(x,d,h,tone,seed):
    b = city_parts()
    lathe(b,0,0,[(0,h*.411),(.166*h,.527*h),(.618*h,.61*h),
                 (.651*h,.671*h),(.77*h,.671*h)],'terracotta',12)
    b.vertical(0,0,.738*h,.802*h,.603*h,'earth',n=12)
    b.draw('Rynek • flowerpot',x,d,.016)
    bouquet(x,d,h*.803,h,tone,seed)


def bench(x,d,a):
    b = city_parts()
    for i in range(5):
        b.block(0,.066*(i-2),.187,1.166,.059,.034,wood)
    for s in (-1,1):
        for j in (-1,1):
            b.block(s*.431,j*.127,.094,.054,.055,.188,iron)
        b.tube((s*.43,-.118,.069),(s*.431,-.187,.494),.029,iron,n=6)
        b.tube((s*.496,-.141,.309),(s*.496,.16,.297),.024,iron,n=5)
    for i in range(3):
        b.block(0,-.167-.016*i,.301+.078*i,1.136,.054,.069,wood)
    b.draw('Rynek • benches',x,d,.014,a)


def cart(x,d,a,stripe=red):
    b = city_parts()
    for s in (-1,1):
        v = s*.443
        b.tube((-.731,v,.298),(-.731,v+s*.051,.298),.286,iron,n=14)
        b.tube((-.731,v+s*.046,.298),(-.731,v+s*.061,.298),.213,wood,n=12)
        b.tube((-.731,v+s*.043,.298),(-.731,v+s*.091,.298),.081,iron,n=10)
        b.tube((.813,v*.79,.336),(.813,v*.79,.013),.036,iron,n=6)
        b.tube((.814,v*.79,.341),(1.493,v*.79,.411),.046,wood,n=6)
        for t in (-1,1):
            b.vertical(.916*t,v*.846,.283,1.647,.044,wood,n=6)
    b.block(0,0,.381,2.039,.904,.133,wood)
    for i in range(7):
        u = (i-3)*.319
        m = cloth if i%2 else stripe
        for side in (-1,1):
            v = side*.707
            panel(b,[(u-.16,0,1.817),(u+.16,0,1.817),
                     (u+.16,v,1.541),(u-.16,v,1.541)],m)
            b.block(u,v,1.481,.317,.031,.134,m)
    for j in range(4):
        u = (j-1.5)*.442
        b.block(u,-.118,.521,.446,.467,.228,wood)
        p,q = rotate(x,d,a,u,-.118)
        bouquet(p,q,.621,.423,(j+1)%4,round(516*p+441*q))
    b.draw('Rynek • flower cart',x,d,.013,a)
    lamp('Flower stand',xyz(x,d,1.296),3.384,.311,'ffb668')


def flower_market():
    group('16  •  Kwiaciarki')
    for x,d,a in ((-5.712,-20.631,.496),(6.796,-46.177,-.341),(-6.026,-62.427,.637)):
        cart(x,d,a)
    for i,(x,d) in enumerate(((-4.008,-6.993),(-5.223,-10.291),(-5.199,-15.733),
                              (5.593,-6.618),(7.671,-8.843),(8.746,-3.62),
                              (-3.771,-18.74),(4.381,-19.13),(-7.582,-26.349),
                              (6.378,-31.633),(-4.835,-34.811),(6.482,-38.981),
                              (-3.636,-44.939),(3.941,-48.815),(-5.513,-50.14),
                              (-4.047,-60.789),(4.467,-62.72),(-3.583,-71.47),
                              (3.852,-73.44),(4.842,-80.125),(-4.354,-80.957))):
        tub(x,d,.536+.121*sin(i*.466),i%4,i)
    for j,(x,d) in enumerate(((-5.148,-11.83),(6.495,-11.783),(-6.983,-22.433),
                              (-4.437,-36.419),(4.219,-37.67),(5.334,-50.973),
                              (-4.837,-56.482),(4.289,-58.383),(-5.437,-66.484),
                              (5.931,-65.268),(-4.561,-73.367),(5.381,-71.677))):
        bench(x,d,(-1 if x<0 else 1)*(1.221+.226*cos(j)))


# A midsummer fair down the open side of the square. Keep an aisle through
# the middle and a longer clear view of the Town Hall behind the first pair.
swieto = [(-2.34,-14.33,.54,pine),(2.91,-17.47,-.14,red),
          (2.77,-25.03,-.66,'Blue canvas'),(-1.98,-31.27,.78,'Honey canvas'),
          (-2.53,-41.87,.27,red),(2.31,-45.25,-.39,pine),
          (2.28,-57.87,-.71,'Honey canvas'),(-1.84,-60.45,.43,'Blue canvas')]


def garlands():
    group('16  •  Jarmark Świętojański')
    surface('Blue canvas','3c7a9c',.69,texture=('325378',(10,11,10),.005))
    surface('Honey canvas','de882f',.71)
    surface('Pitch boards','865537',.74,texture=('513523',(12,11,1),.01))
    b = city_parts()
    # Lantern strings bridge the gaps between the herbs and the flower carts.
    for i,(x0,x1,y0,y1) in enumerate(((-3.43,3.19,-18.6,-15.41),(-3.28,3.83,-34.79,-31.75),
                                       (-3.17,4.03,-51.74,-53.37))):
        h = 2.23+.19*i
        for s,(x,d) in enumerate(((x0,y0),(x1,y1))):
            b.vertical(x,d,.01,h+.16,.053,wood,.034,7)
            b.vertical(x,d,.02,.22,.16,iron,n=8)
            b.vertical(x,d,h+.15,h+.29,.082,gilt,.016,6)
            for j,m in enumerate((red,pine,cloth)):
                r = 1 if s else -1
                u = x+r*.42
                z = h+.109-.157*j
                panel(b,[(x,d,z),(u,d-.106,z-.181),(x,d,z-.137)],m)
        def cord(t):
            return Vector((x0+(x1-x0)*t,y0+(y1-y0)*t,h-.44*4*t*(1.-t)))
        for j in range(20):
            a,v = cord(j/20),cord((j+1)/20)
            b.tube(a,v,.016,'Pitch boards',n=4)
            x,d,z = a.lerp(v,.5)
            b.vertical(x,d,z-.106,z,.017,iron,n=5)
            lathe(b,x,d,[(z-.204,.019),(z-.16,.05),(z-.117,.039),(z-.098,.018)],halo if j%3 else 'Beeswax',6)
        if i==1:
            for j in range(9):
                x,d,z = cord(.1+.1*j)
                shade = (red,pine,'Honey canvas')[j%3]
                panel(b,[(x-.18,d,z),(x+.21,d,z),(x+.1,d-.06,z-.41)],shade)
            continue
        # Suspended wreath with radiating petals, leaves and streaming ribbons.
        x,d,z = cord(.5)
        z -= .52
        for j in range(26):
            t = 2*pi*j/26
            def rim_point(a,r):
                return (x+r*cos(a),d+.085*sin(a),z+r*sin(a))
            b.tube(rim_point(t,.41),rim_point(t+2*pi/26,.41),.074,pine,n=5)
            for a in (-.142,.142):
                panel(b,[rim_point(t,.4),rim_point(t+a,.476),rim_point(t+a,.626)],'Rynek '+greens[2][j%3+1])
            q,w,e = rim_point(t,.411)
            b.tube((q,w-.054,e),(q,w-.134,e),.087,'Rynek '+blossoms[(j//2+i)%4][2],.049,7)
        for j,m in enumerate((red,cloth,'Honey canvas',pine,red)):
            q = x+(j-2)*.13
            panel(b,[(q-.045,d,z-.324),(q+.045,d,z-.324),(q+.12,d-.11,z-.694-.071*(j%2)),(q+.03,d-.11,z-.82)],m)
        lamp('Jarmark • wianek',xyz(x,d-.32,z+.12),3.44,.27,'ffc067',xyz(x,d,z-.3))
    b.draw('Rynek • wianki i lampiony',0,0,.016)

    # Painted timber huts, with two open shutters and a striped awning.
    queue = []
    r = Random(1543)
    for index,(x,d,a,m) in enumerate(swieto):
        for j in range((6,4,3,8,6,6,3,5)[index]):
            q,v = rotate(x,d,a,r.uniform(-.96,.96),-1.22-.27*j)
            queue.append((q,v,.017,r.choice((1,1,2,2,3))))
        if index in (2,5,7):
            cart(x,d,a,m)
            for s in (-1,1):
                q,v = rotate(x,d,a,s*1.29,-.61)
                tub(q,v,.309,index%4,index*37+s)
            continue
        b = city_parts()
        b.block(0,0,.247,2.03,1.29,.463,'Pitch boards')
        b.block(0,.58,.975,1.99,.094,1.056,wood)
        for j in range(11):
            b.block((j-5)*.182,-.659,.256,.17,.063,.399,m if j%2 else wood)
        for s in (-1,1):
            b.block(.986*s,0,.974,.09,1.266,1.026,wood)
            b.block(1.016*s,-.832,.962,.462,.069,.936,m)
            b.block(1.016*s,-.872,.95,.39,.026,.05,wood)
            # Broad planks below a peaked roof with cream bargeboards.
            panel(b,[(0,-.876,1.962),(s*1.218,-.876,1.328),(s*1.218,.807,1.328),(0,.807,1.962)],m)
            b.tube((0,-.886,1.962),(s*1.218,-.886,1.328),.058,cloth,n=5)
            b.tube((s*1.218,-.876,1.328),(s*1.218,.807,1.328),.042,wood,n=5)
        panel(b,[(-1.,-.648,1.408),(1.,-.648,1.408),(0.,-.648,1.946)],'Pitch boards')
        b.tube((0.,-.93,1.967),(0.,.89,1.967),.053,wood,n=7)
        b.block(0,-.61,.526,1.871,.413,.11,wood)
        for j in range(9):
            left = (j-4.5)*.211
            shade = cloth if j%2 else m
            panel(b,[(left,-.646,1.414),(left+.211,-.646,1.414),(left+.211,-.933,1.218),(left,-.933,1.218)],shade)
            b.block(left+.104,-.933,1.178,.208,.024,.08,shade)
            b.vertical(left+.105,-.982,1.108,1.171,.031,halo,n=5)
        for j in range(5):
            u = (j-2)*.35
            b.vertical(u,-.674,.573,.776,.094,'Pitch boards',.138,8)
            q,v = rotate(x,d,a,u,-.71)
            bouquet(q,v,.763,.318,(index+j)%4,index*31+j)
        b.draw('Jarmark • drewniane domki',x,d,.016,a)
        q,v = rotate(x,d,a,0.,-1.294)
        lamp('Jarmark • flowers',xyz(q,v,1.083),12.41,.26,'ffca73',xyz(x,d,.32))
    strollers('Jarmark • kupujący',373,queue,('ae4735','457861','325987','f5dfba','ffba55','d0a577','554239'),.421)


def walkers():
    group('17  •  Rynek')
    r = Random(4181)
    clusters = []
    def family(x,d,count):
        if any(abs(x-u)<1.41 and abs(d-v)<1.18 for u,v,_,_ in swieto):
            return
        if any(hypot(x-u,d-v)<.526 for u,v,z,n in clusters):
            return
        clusters.append((x,d,.018,count))
    for i in range(46):
        d = -.941-1.714*i+r.uniform(-.327,.367)
        if d< -5.813:
            family(r.uniform(-2.853,2.316),d,r.choice((1,1,2,2,2,3)))
    for i in range(38):
        d = r.uniform(-73.126,-8.652)
        family(r.uniform(-2.493,2.194),d,r.choice((1,2,3)))
    for i in range(19):
        family(*rynek(r.uniform(-4.016,3.341),r.uniform(-3.662,-1.697)),r.choice((1,1,2,3)))
    for i in range(15):
        family(*rynek(r.uniform(-8.742,-6.326),r.uniform(-.788,7.879)),r.choice((1,1,2,3)))
    for i in range(15):
        family(8.583+i*1.023,(-5.096+i*.473)+r.uniform(-.564,.527),r.choice((1,2,2,3)))
    for i in range(11):
        family(-9.136-i*.817,-15.141-i*.382+r.uniform(-.464,.487),r.choice((1,1,2,3)))
    strollers('Rynek • passers-by',153,clusters,('355986','2a4546','de4836','eddccc',
              'd9b85d','ece8e1','f1b17a','365456','a23d4c','5a86a1','db7d42'),.353)


ratusz()
square()
merchants()
horizon()
streets()
paving()
stone_pillar()
fans()
terraces()
lanterns()
dwarves()
chestnuts()
flower_market()
garlands()
walkers()
