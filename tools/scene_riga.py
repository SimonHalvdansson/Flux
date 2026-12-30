"""Rīga. The two guild-house gables on Rātslaukums, facing the Roland.

The square has its own coordinates. The clock lies on u=0, the guild
hall runs along positive v, and the old lanes lead towards the viewer.
The rooflines, weather vanes and tracery are drawn in the round so the
view can shift across the square.
"""
from math import radians
from random import Random
from numpy import interp
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 10.4
sight = radians(pitch)
distance = focus*1.168
aim_camera(xyz(0,-distance*cos(sight),4.1+distance*sin(sight)),pitch,480)
import backdrop as bd

axis = radians(6.968)
svabe = (-6.741,.319)
knight = (-3.921,-6.481)
dial_height = 6.935
church = (-8.419,22.99)


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def square(u,v):
    return rotate(2.678,.367,axis,u,v)


def local(x,d):
    return rotate(0,0,-axis,x-2.678,d-.367)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*square(u,v),z,axis+a)


def wash(label,p,q,power,size,tint='ffca83'):
    def point(u,v,z):
        return xyz(*square(u,v),z)
    ob = lamp(label,point(*p),power,size,tint,point(*q))
    for frame,phase in moments:
        dim = dict(dawn=.463,day=.009,evening=.224,dusk=.821,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def face(b,outline,m):
    b.add(outline,[tuple(range(len(outline)))],m)


def pane(b,x,y,z,w,h,m):
    face(b,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],m)


def disc(b,x,y,z,r,m,n=16,t=.038):
    b.tube((x,y+t,z),(x,y,z),r,m,n=n)


def oval(b,x,y,z,r,h,m,n=8):
    lathe(b,x,y,[(z-h,.281*r),(z-.482*h,.849*r),(z+.187*h,r),
                 (z+.749*h,.781*r),(z+h,.174*r)],m,n)


def wire(b,path,r,m,n=5):
    for p,q in zip(path,path[1:]):
        b.tube(p,q,r,m,n=n)


brick = 'Rīgas ķieģelis'
clay = 'Sarkans'
relief = 'Māls'
smoke = 'Niša'
sand = 'Smilšakmens'
shell = 'Pērle'
lime = 'Kaļķis'
plinth = 'Granīts'
tin = 'Alva'
zinc = 'Cinks'
ink = 'Kaltais dzelzs'
gold = 'Zelts'
blue = 'Kobalts'
skyblue = 'Emalja'
ruby = 'Karmīns'
black = 'Lakots ozols'
larch = 'Lapegle'
silver = 'Apsudrabojums'
teal = 'Vara jumts'
jade = 'Patina'
lead = 'Skārds'
glass = 'Sveces'
warm = 'Dzintars'
purple = 'Vakara stikls'
city_bond(surface(brick,'e4724c',.73,texture=('96311f',(13,12,9),.013)))
city_bond(surface(clay,'cf593b',.72,texture=('812818',(12,9,11),.009)))
surface(relief,'b74a2b',.66,texture=('622119',(11,12,7),.005))
surface(smoke,'431d1d',.74)
surface(sand,'deb48f',.68,texture=('92654b',(6,13,11),.007))
surface(shell,'fff1d2',.71,texture=('d9b693',(8,11,8),.007))
surface(lime,'fffbe9',.73,texture=('ead0ab',(7,12,11),.005))
surface(plinth,'c8b7ac',.61,texture=('87726a',(15,11,12),.009))
surface(tin,'c7b6a2',.51,.23,('674d4c',(11,8,13),.003))
surface(zinc,'ede9d8',.44,.27,('938989',(13,9,8),.006))
surface(ink,'374042',.39,.49,('13141f',(9,11,6),.004))
surface(gold,'ffd658',.29,.62,('b87319',(9,13,14),.002),.604)
surface(blue,'213b8b',.33,.19,('071544',(12,10,11),.003),.249)
surface(skyblue,'4091c7',.36,.27,('214487',(9,11,7),.002),.227)
surface(ruby,'b71c2c',.54,texture=('69142a',(11,12,9),.004))
surface(black,'603429',.54,texture=('250f19',(15,8,.6),.009))
surface(larch,'aa6942',.53,texture=('543320',(11,9,.66),.009))
surface(silver,'f0e0b8',.35,.43,glow=.217)
surface(teal,'55a292',.46,.37,('1f5c59',(9,7,5),.007))
surface(jade,'8bc1a5',.45,.29,('37786d',(7,11,6),.007))
surface(lead,'515365',.48,.41,('2a2636',(11,12,13),.006))
surface(glass,'ffc15f',.25,.21,('9d461d',(14,11,1.6),.001),1.463)
surface(warm,'e99a4b',.24,.34,('662821',(11,13,1.7),.001),.766)
surface(purple,'6e5274',.27,.34,('27253e',(9,14,1.3),.002),.109)
panes = ('cool','smoke','cool','curtain',warm,purple,glass,'smoke','honey')


def scroll(b,x,y,z,r,s,m=shell):
    """One outward curling volute with a gold pin."""
    points = []
    for j in range(19):
        a = pi*(1.12+j*.121)
        t = r*(1.01-.791*j/18)
        points.append((x+s*t*cos(a),y,z+t*sin(a)))
    wire(b,points,.17*r,m,6)
    disc(b,x,y-.053,z,r*.233,gold,9,.136)


def vane(b,x,y,z,h,style=0):
    """Fine wrought-iron leaves over a gilded ball and pennant."""
    def p(u,v):
        return x+u*h,y,z+v*h
    b.vertical(x,y,z,z+h,.019*h,ink,.014*h,n=6)
    for v,r in ((.074,.081),(.463,.053),(.876,.047)):
        oval(b,*p(0,v),h*r,h*r*1.147,gold)
    for s in (-1,1):
        for j in range(2):
            v = .164+j*.29
            a = .141-.037*j
            wire(b,[p(0,v),p(s*a*.61,v+.026),p(s*a,v+.11),
                    p(s*a*.71,v+.159),p(s*a*.27,v+.099)],.013*h,gold)
            b.tube(p(s*a,v+.111),p(s*a*1.21,v+.207),.021*h,gold,.006*h,n=5)
    if style==1:
        polygon(b,[(x,z+.701*h),(x+.261*h,z+.767*h),(x+.213*h,z+.818*h),
                   (x+.278*h,z+.862*h),(x,z+.892*h)],y-.017,.036,gold)
    elif style==2:
        b.tube(p(-.123,.741),p(.124,.741),.022*h,gold,n=6)
    b.vertical(x,y,z+.914*h,z+1.032*h,.03*h,gold,.003*h,n=6)


def gabled(b,w,d,h,rise,wall,roof):
    """Full-length ridge with two masonry returns and a thin eave."""
    a = w/2
    b.block(0,d*.5,h*.5,w,d,h,wall)
    polygon(b,[(-a,h),(a,h),(0,h+rise)],.043,d-.043,wall)
    for s in (-1,1):
        p = [(0,.169,h+rise+.048),(s*(a+.042),.169,h+.02),
             (s*(a+.042),d+.133,h+.02),(0,d+.133,h+rise+.048)]
        face(b,p if s>0 else p[::-1],roof)
        b.block(s*a,d*.5,h,w*.024,d+.17,.13,lead)
    b.tube((0,.139,h+rise+.04),(0,d+.178,h+rise+.04),.081,lead,n=8)


def stages(b,profile,m):
    """Separately loft the solid steps so all corners have depth."""
    points = [(0,profile[0][1])]
    for x,z in profile:
        points.append((x,z))
    points.extend([(-x,z) for x,z in profile[::-1]])
    polygon(b,points,-.011,.266,m)


def lancet(w,h,n):
    # Two circular arcs, pointed at the apex.
    f = (h*h-w*w*.25)/w
    radius = f+w*.5
    angle = atan2(h,f)
    side = [(radius*cos(angle*i/n)-f,radius*sin(angle*i/n)) for i in range(n+1)]
    return side+[(-x,z) for x,z in side[-2::-1]]


def blind(b,x,z,w,h):
    """The six slender Gothic recesses behind the clock and allegories."""
    spring = z+h-w*.822
    for off,y,m in ((0.,-.019,smoke),(.081,-.026,relief),(.136,-.033,clay)):
        inner = lancet(w-2*off,.822*w-off*1.146,8)
        face(b,[(x-w*.5+off,y,z),(x+w*.5-off,y,z)]+
                [(x+p,y,spring+q) for p,q in inner],m)
    for r,t,y,m in ((0.,.083,-.097,brick),(.092,.027,-.082,sand)):
        lower = lancet(w+2*r,w*.822+r*1.129,8)
        upper = lancet(w+2*(r+t),w*.822+(r+t)*1.129,8)
        rows = [[(x+a,y,spring+c),(x+p,y,spring+q),
                 (x+p,.014,spring+q),(x+a,.014,spring+c)] for (a,c),(p,q) in zip(lower,upper)]
        rings(b,rows,m)
        for s in (-1,1):
            b.block(x+s*(w*.5+r+t*.5),y*.44,(z+spring)*.5,t,-y+.042,spring-z,m)
    b.block(x,-.067,z,w+.25,.161,.064,sand)
    for side in (-1,1):
        arc = [(x+side*.189*w+a,-.088,spring-.049+c)
               for a,c in lancet(.363*w,.301*w,6)]
        wire(b,arc,.018,lime)
    b.block(x,-.061,spring-.436,.036,.058,.796,sand)
    disc(b,x,-.093,spring+.353*w,.122*w,shell,10)
    disc(b,x,-.102,spring+.353*w,.068*w,smoke,8)


def melngalvju():
    group('06  •  Melngalvju nams')
    b = city_parts()
    gabled(b,7.701,11.179,4.056,3.086,brick,lead)
    stages(b,[(3.861,3.348),(3.861,4.73),(3.013,4.73),(3.013,6.113),
              (2.233,6.113),(2.233,7.726),(.778,7.726),(.778,8.557)],brick)
    for i in range(6):
        x = (i-2.5)*.971
        h = 2.129 if i in (0,5) else 3.891
        blind(b,x,3.633,.701,h)
    for z,h,t,m in ((.189,.316,.119,plinth),(1.776,.091,.163,shell),
                    (3.436,.081,.21,sand),(3.541,.123,.188,blue),
                    (3.638,.038,.174,lime)):
        b.block(0,-.023,z,7.727,t,h,m)
    place(b,'Melngalvju nams • Ķieģeļi')



def numeral(b,angle,value,radius,y):
    def point(u,v):
        return (u*cos(angle)+(radius+v)*sin(angle),y,
                dial_height-u*sin(angle)+(radius+v)*cos(angle))
    width = .059
    for j,glyph in enumerate(value):
        x = (j-.5*(len(value)-1))*width
        if glyph=='I':
            b.tube(point(x,-.065),point(x,.066),.012,gold,n=4)
        else:
            for sign in (-1,1):
                u = sign*.026
                b.tube(point(x+u,.067),point(x-(u if glyph=='X' else 0),-.064),
                       .011,gold,n=4)


def pulkstenis():
    """Calendar, lunar ball and the blue hour ring over a twelve-point star."""
    b = city_parts()
    z = dial_height
    for y,r,m in ((-.217,1.038,black),(-.249,1.003,gold),(-.278,.947,blue),
                  (-.297,.727,gold),(-.311,.692,skyblue),(-.334,.597,blue)):
        disc(b,0,y,z,r,m,64,.136 if y==-.217 else .039)
    for j in range(12):
        a = j*pi/6
        numeral(b,a,('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')[j],.833,-.299)
        def mark(t,r,y):
            return r*sin(t),y,z+r*cos(t)
        for i in range(1,5):
            q = a+i*pi/30
            b.tube(mark(q,.915,-.292),mark(q,.943,-.292),.009,silver,n=4)
        p,q,t = mark(a,.574,-.349),mark(a+.182,.17,-.349),mark(a-.182,.17,-.349)
        middle = mark(a,.168,-.368)
        face(b,[p,t,middle],gold)
        face(b,[p,middle,q],sand)
        disc(b,.484*sin(a+.262),-.351,z+.484*cos(a+.262),.035,silver,6)
        disc(b,.645*sin(a),-.334,z+.645*cos(a),.031,gold,6)
        if not j%3:
            disc(b,1.028*sin(a),-.233,z+1.028*cos(a),.073,gold,9)
            disc(b,1.028*sin(a),-.244,z+1.028*cos(a),.036,blue,8)
    disc(b,0,-.381,z,.223,gold,24,.074)
    disc(b,0,-.398,z,.169,skyblue,24)
    for a,r,m in ((-.993,.554,silver),(.903,.776,gold)):
        b.tube(mark(a,-.29,-.414),mark(a,r,-.417),.027,m,.043,n=6)
        b.tube(mark(a,r-.118,-.417),mark(a,r+.081,-.417),.071,m,.008,n=6)
    disc(b,0,-.459,z,.079,gold,12,.113)
    for dz,r in ((1.226,.229),(-1.222,.198)):
        disc(b,0,-.201,z+dz,r,gold,24,.164)
        disc(b,0,-.218,z+dz,r*.816,blue,24)
        if dz>0:
            oval(b,0,-.262,z+dz,.137,.137,gold,16)
            oval(b,.056,-.286,z+dz+.023,.104,.111,blue,16)
        else:
            for i in range(7):
                a = i*2*pi/7
                disc(b,.11*cos(a),-.243,z+dz+.107*sin(a),.023,gold,6)
            b.tube((0,-.248,z+dz),(-.064,-.248,z+dz+.096),.02,silver,n=5)
    place(b,'Pulkstenis • Kalendārs')
    wash('Zilā ciparnīca',(-1.364,-2.378,6.329),(0.,0.,z),72,1.789,'ffe5b1')


def shield(b,x,y,z,r,style):
    p = [(-1.,.924),(-.996,.114),(-.792,-.473),(0,-1.129),
         (.791,-.465),(.996,.114),(1.,.924)]
    def draw(scale,t,m):
        polygon(b,[(x+a*scale*r,z+c*scale*r) for a,c in p],y+t,.079,m)
    draw(1.216,.037,gold)
    draw(1.,0,(skyblue,ruby,lime,ruby)[style])
    def line(a,c,u,v,m):
        b.tube((x+a*r,y-.033,z+c*r),(x+u*r,y-.033,z+v*r),.086*r,m,n=5)
    if style in (0,3):
        for j in (-1,0,1):
            k = 1.116 if j==0 else .836
            b.block(x+.514*j*r,y-.026,z+.094*r,r*.273,.033,r*k,lime)
            b.block(x+.514*j*r,y-.022,z+(.094+.47*k)*r,r*.414,.039,.192*r,lime)
        b.block(x,y-.028,z-.191*r,r*1.392,.039,r*.496,lime)
        disc(b,x,y-.061,z-.306*r,r*.242,blue,7)
    elif style==1:
        line(-.657,-.567,.394,.487,lime)
        disc(b,x+.414*r,y-.044,z+.467*r,.307*r,silver,10)
        line(-.56,-.491,-.332,-.716,lime)
    else:
        polygon(b,[(x+a*r,z+c*r) for a,c in
                   [(-.97,.123),(-.791,-.466),(0,-1.119),(.791,-.461),(.97,.123)]],
                y-.021,.036,ruby)


def sculpture(b,x,y,z,h,style,*,finish=zinc):
    """Zinc figures on consoles. Neptune's trident and Mercury's caduceus."""
    def p(u,v,t=0.):
        return x+h*u,y+h*t,z+h*v
    def bar(u,v,r,m=finish,tip=None):
        b.tube(p(*u),p(*v),h*r,m,None if tip is None else h*tip,n=6)
    def head(u,v,r,s,m=finish):
        oval(b,*p(u,v),r*h,s*h,m)
    sign = -1 if style%2 else 1
    for side in (-1,1):
        k = side*sign
        foot = (.071*side,.046,.043*k)
        knee = (.062*side,.238,-.027+.054*k)
        hip = (.057*side-.014*sign,.466,0.)
        bar(foot,knee,.038,tip=.058)
        bar(knee,hip,.058,tip=.074)
        bar(foot,(foot[0],.028,foot[2]-.11),.041)
    if style in (1,2):
        lathe(b,x,y,[(z+h*v,h*r) for v,r in
                     ((.066,.152),(.21,.116),(.436,.129),(.539,.089))],finish,9)
        for j in range(4):
            u = .07*(j-1.5)
            bar((u*1.164,.058,-.091),(u*.69,.438,-.071),.024,shell)
    bar((-.018*sign,.435),(.024*sign,.736),.107,tip=.133)
    bar((.028*sign,.741),(.044*sign,.873),.062)
    head(.041*sign,.901,.077,.094)
    head(.037*sign,.948,.084,.058,finish if style<4 else ink)
    for s in (-1,1):
        t = s*sign
        elbow = (.174*s,.644,-.046)
        hand = (.228*s,.769,-.088) if t<0 else (.108*s,.521,-.136)
        bar((.092*s+.019*sign,.726),elbow,.049,tip=.041)
        bar(elbow,hand,.041,tip=.033)
        if t>0:
            continue
        u = hand[0]
        if style==0:
            bar((u,.07,-.086),(u,1.17,-.086),.016,gold)
            for k in (-1,1):
                bar((u,.968,-.086),(u+.068*k,1.033,-.086),.013,gold)
                bar((u+.068*k,1.033,-.086),(u+.068*k,1.156,-.086),.013,gold)
        elif style==3:
            bar((u,.481,-.1),(u,1.076,-.1),.017,gold)
            for k in (-1,1):
                bar((u,.911,-.101),(u+.078*k,1.021,-.09),.033,silver,.009)
        else:
            bar((u,.714,-.097),(u+s*.039,1.086,-.088),.031,gold,.009)
    if style>=4:
        bar((.014*sign,.758,-.107),(-.142*sign,.498,-.117),.019,gold)
        head(.057*sign,1.033,.041,.064,gold)


def allegories():
    b = city_parts()
    for i in range(4):
        x = (i-1.5)*.971
        frieze(b,x,-.237,[(3.619,.197,.216),(3.837,.461,.39),(3.887,.511,.436)],shell)
        sculpture(b,x,-.319,3.89,1.061,i)
        shield(b,x,-.208,5.341,.223,i)
        for s in (-1,1):
            scroll(b,x+s*.273,-.136,5.372,.099,s,sand)
        disc(b,x,-.159,5.639,.068,gold,9)
    place(b,'Neptūns, Vienprātība, Miers un Merkurs')



def cornice(b,x,y,z,w):
    for t,a,h,depth,m in ((-.098,-.082,.038,.109,sand),(-.043,0.,.057,.174,shell),
                          (.016,.093,.047,.209,lime),(.055,.136,.022,.224,lead)):
        b.block(x,y,z+t,w+a,depth,h,m)


def coping(b,x,y,z,w,h,m=shell):
    polygon(b,[(x-w*.5,z),(x+w*.5,z),(x,z+h)],y,.176,m)
    polygon(b,[(x-w*.352,z+.033),(x+w*.352,z+.033),(x,z+h*.731)],
            y-.013,.077,sand)
    for s in (-1,1):
        b.tube((x+s*w*.517,y,z),(x,y,z+h),.046,m,n=6)
    b.block(x,y+.024,z,w+.144,.176,.083,m)


def profile(b,s,x,z,u,v,r):
    """Carved cheek with a large scroll at the foot and a small return."""
    a,c = x*s,u*s
    points = [(a,z-.047),(c,z-.047),(c,v),
              (a*.331+c*.669,v-.126),(a*.484+c*.516,z+.31*(v-z)),
              (a*.873+c*.127,z+.164)]
    polygon(b,points if s<0 else points[::-1],-.097,.264,brick)
    path = []
    for j in range(19):
        t = j/18
        p = a+(c-a)*t
        q = z+(v-z)*(.88*t*t+.12*t)+.073
        path.append((p,-.159,q))
    wire(b,path,.054,shell,6)
    scroll(b,s*(x-r*.737),-.213,z+r*.978,r,s)
    scroll(b,s*(u+r*.266),-.217,v-.152,.583*r,-s)
    for j in range(3):
        t = .424+.168*j
        b.vertical(s*(x+(u-x)*t),-.124,z+.038,z+(v-z)*t*t,.039,shell,n=6)


def pinnacle(b,x,z,h,y=-.064):
    frieze(b,x,y,[(z,.214,.201),(z+.182*h,.226,.234),
                  (z+.263*h,.167,.177),(z+.786*h,.064,.074)],shell)
    oval(b,x,y-.015,z+.791*h,.058,.071,gold)
    b.vertical(x,y-.015,z+.829*h,z+h,.036,gold,.009,n=5)


def gable_trim():
    b = city_parts()
    for s in (-1,1):
        for u,z,w,v,r in ((3.896,4.728,3.016,5.979,.338),
                          (3.036,6.112,2.228,7.559,.301),
                          (2.137,7.724,.756,8.429,.32)):
            profile(b,s,u,z,w,v,r)
        for u,z,w in ((3.455,4.733,.862),(2.646,6.116,.791),(1.545,7.742,1.451)):
            cornice(b,s*u,-.103,z,w)
        for k in range(11):
            b.block(3.731*s,-.076,3.573+.105*k,.26 if k%2 else .33,.136,.1,shell)
        pinnacle(b,s*3.819,4.761,.638)
        pinnacle(b,s*3.02,6.142,.656)
        vane(b,s*2.108,-.068,7.799,.914)
        vane(b,s*.748,-.122,8.624,.801,2)
        b.block(s*.661,-.121,8.106,.118,.19,.936,shell)
        sculpture(b,s*1.571,-.196,7.815,.64,4+(s>0))
        for index in range(4):
            z = (4.223,5.77,6.482,7.456)[index]
            x = s*(3.448,2.921,1.971,1.986)[index]
            disc(b,x,-.109,z,.097,shell,12)
            disc(b,x,-.134,z,.056,blue,10)
    cornice(b,0,-.114,8.589,1.436)
    coping(b,0,-.164,8.639,1.523,.406)
    # Arthur above the moon dial.
    b.vertical(0,-.138,8.307,8.433,.091,sand,.191,n=9)
    oval(b,0,-.166,8.455,.104,.133,lime)
    b.vertical(0,-.173,8.508,8.588,.115,gold,.131,n=8)
    vane(b,0,-.091,9.047,1.041,1)
    place(b,'Volūtas • Karalis Arturs')



def portal_window(b,x,y,z,w,h,m,*,arched=True,trim=shell,bars=2):
    rise = w*.499 if arched else 0.
    top = z+h-rise
    if arched:
        arch(b,x,y-.011,z,w,h,rise,smoke,12)
        arch(b,x,y-.023,z+.042,w-.101,h-.091,rise-.05,m,12)
        archivolt(b,x,y-.113,top,w*.5,rise,.08,.144,trim,12)
        b.block(x,y-.083,z+h+.017,.117,.18,.156,lime)
        for j in range(5):
            a = pi*(j+1)/6
            b.tube((x,y-.038,top),(x+cos(a)*w*.445,y-.038,top+rise*.895*sin(a)),
                   .014,larch,n=4)
    else:
        pane(b,x,y-.011,z,w,h,smoke)
        pane(b,x,y-.023,z+.033,w-.076,h-.078,m)
        b.block(x,y-.041,z+h,w+.137,.126,.081,trim)
    b.block(x,y-.051,z,w+.211,.166,.071,trim)
    for s in (-1,1):
        b.block(x+s*(w+.108)*.5,y-.04,(z+top)*.5,.121,.112,top-z,trim)
        b.block(x+s*(w+.098)*.5,y-.071,top-.033,.193,.164,.081,trim)
    b.block(x,y-.037,(z+top)*.5,.053,.043,top-z,black)
    for j in range(bars+1):
        b.block(x,y-.037,z+(top-z)*(j+1)/(bars+1),w,.037,.041,black)


def entry_pier(b,s):
    """Polychrome jamb reliefs either side of the portal."""
    u = s*.921
    frieze(b,u,-.387,[(.024,.624,.633),(.169,.612,.617),(.268,.566,.547),
                      (2.487,.535,.513),(2.596,.656,.612),(2.684,.591,.537)],shell)
    for x in (-.193,.193):
        b.vertical(u+x,-.674,.314,2.421,.033,sand,n=6)
    pane(b,u,-.656,.471,.34,1.582,blue)
    for i in range(2):
        b.block(u,-.663,.481+1.529*i,.402,.056,.043,gold)
    for y in (.637,1.667):
        disc(b,u,-.692,y,.127,gold,14)
    lathe(b,u,-.706,[(.653,.123),(.894,.112),(1.243,.071),(1.443,.107)],
          ruby if s<0 else silver,8,stretch=.574)
    oval(b,u,-.723,1.514,.067,.093,black if s>0 else shell)
    if s<0:
        oval(b,u+.086,-.789,1.297,.061,.081,shell)
        b.tube((u-.061,-.729,1.423),(u+.139,-.747,1.12),.044,gold,n=6)
    else:
        b.tube((u-.103,-.783,.793),(u-.087,-.783,1.652),.021,gold,n=6)
        shield(b,u+.073,-.811,1.071,.103,0)
    arch(b,u,-.661,1.784,.387,.221,.172,gold)
    shield(b,u,-.707,2.262,.177,0 if s<0 else 3)
    coping(b,u,-.695,2.666,.669,.29)
    pinnacle(b,u,2.937,.478,-.429)


def portals():
    b = city_parts()
    for j in range(3):
        b.block(0,-.916+.216*j,.038+j*.079,1.383,.919-j*.136,.087,plinth)
    b.block(0,-.307,.126,1.431,.679,.237,shell)
    arch(b,0,-.031,.229,1.343,1.773,.505,smoke,12)
    arch(b,0,-.042,.256,1.219,1.684,.429,black,12)
    arch(b,0,-.059,1.388,1.124,.502,.417,glass,12)
    archivolt(b,0,-.231,1.446,.671,.519,.122,.255,shell,14)
    b.block(0,-.093,.838,.057,.054,1.196,gold)
    for s in (-1,1):
        for j in range(3):
            b.block(s*.293,-.087,.491+.357*j,.431,.078,.298,larch)
            b.block(s*.293,-.124,.491+.357*j,.353,.029,.226,black)
        disc(b,s*.099,-.173,.938,.037,gold,8,.099)
        entry_pier(b,s)
        for j in range(2):
            x = s*(1.837+1.264*j)
            shadow = s<0 and j==1
            portal_window(b,x,0,.322,.915,1.369,'cool' if shadow else (glass if j else 'curtain'))
            portal_window(b,x,0,1.941,.936,1.351,'cool' if shadow else ('honey' if s<0 else 'smoke'))
        for i in range(2):
            b.block(s*2.462,-.137,1.736+.159*i,2.436,.173,.07,lime)
        for i in range(11):
            x = s*(1.317+.226*i)
            b.vertical(x,-.118,1.732,1.897,.046,sand,.024,n=6)
        b.block(s*3.728,-.058,1.798,.173,.151,3.291,shell)
    portal_window(b,0,0,2.133,1.167,1.143,warm,trim=lime)
    for i in range(6):
        a = (i+.5)*pi/6
        b.tube((0,-.118,1.456),(.592*cos(a),-.118,1.456+.461*sin(a)),.018,larch,n=5)
    place(b,'Melngalvju nams • Svērtais portāls')
    for s in (-1,1):
        wash('Melngalvju nams',(s*2.637,-3.927,.391),(s*1.928,-.171,4.41),
             319,3.696,'ffbb7e')
    wash('Frontons',(.731,-3.141,6.201),(0,0,8.492),105,2.821,'ffe1b1')


def schwabe():
    group('07  •  Švābes nams')
    b = city_parts()
    gabled(b,5.673,9.184,4.312,2.146,clay,'redtile')
    stages(b,[(2.869,3.977),(2.869,4.593),(2.361,4.593),(2.361,5.569),
              (1.449,5.569),(1.449,6.539),(.813,6.539),(.813,7.295)],clay)
    for z,w in ((.191,5.696),(1.469,5.64),(2.919,5.665),(4.533,5.728),
                (5.546,4.783),(6.548,2.978),(7.296,1.677)):
        cornice(b,0,-.076,z,w)
    for s in (-1,1):
        for i in range(13):
            b.block(s*2.743,-.052,.296+i*.317,.287+.118*(i%2),.166,.297,shell)
        for j in range(3):
            x = s*(2.013-.051*j)
            z = 1.47*j+.221
            portal_window(b,x,0,z,.954,1.029,panes[1+j*2+(s>0)],arched=False)
            coping(b,x,-.151,z+1.071,1.133,.153)
        for x,z,w,v,r in ((2.913,4.594,2.341,5.414,.227),
                          (2.37,5.558,1.414,6.476,.277),
                          (1.481,6.546,.797,7.218,.219)):
            profile(b,s,x,z,w,v,r)
        portal_window(b,s*.514,-.024,5.739,.651,.671,'cool')
        portal_window(b,s*.832,-.024,4.686,.897,.703,'curtain',arched=False)
        sculpture(b,s*1.959,-.158,5.641,.859,4+(s>0))
        pinnacle(b,s*2.841,4.677,.823)
        pinnacle(b,s*1.483,6.619,.656)
        vane(b,s*.772,-.064,7.356,.722)
    for j in range(3):
        z = 1.47*j+.221
        portal_window(b,0,0,z,1.191,1.023,(warm,'honey','smoke')[j],arched=False)
        coping(b,0,-.153,z+1.066,1.383,.186)
    disc(b,0,-.131,6.918,.251,shell,16,.16)
    disc(b,0,-.137,6.918,.172,black,16)
    coping(b,0,-.135,7.367,1.726,.399)
    vane(b,0,-.085,7.792,.849,1)
    place(b,'Švābes nams • Divi kareivji',*svabe)
    wash('Švābes nams',(-6.313,-3.431,1.413),(-6.712,.26,3.566),277,3.97)


def ground():
    group('09  •  Rātslaukums')
    surface('Bruģis','bdad9d',.72,texture=('796e65',(11,13,12),.018))
    grid_mesh('Road bed',59,62,lambda i,j: xyz(2*i-59,2*j-113,0),'Bruģis')



def roland():
    """The well head and knight, scaled together at roughly 3 : 3.3."""
    group('10  •  Rolands')
    b = city_parts()
    for i,m in enumerate((plinth,sand,shell)):
        b.vertical(0,0,.011+i*.07,.081+i*.07,.936-.103*i,m,n=16)
    lathe(b,0,0,[(.214,.724),(.264,.717),(.337,.599),(.437,.576)],plinth,8,pi/8)
    frieze(b,0,0,[(.423,.983,.983),(.503,.974,.974),(.606,.826,.826),
                  (1.224,.777,.777),(1.282,.896,.896)],sand)
    for z,w,h,m in ((.552,.933,.081,shell),(1.21,.909,.079,shell),
                    (1.314,.988,.112,plinth),(1.393,1.041,.052,lime),
                    (1.453,.804,.061,shell)):
        b.block(0,0,z,w,w,h,m)
    for s in (-1,1):
        b.block(s*.34,-.399,.896,.091,.076,.571,shell)
        b.block(-.401,s*.341,.896,.077,.093,.568,shell)
        disc(b,s*.334,-.465,1.086,.046,sand,9)
    b.block(0,-.402,.886,.536,.062,.496,shell)
    shield(b,0,-.456,.923,.163,0)
    b.vertical(0,0,1.463,1.529,.371,shell,n=12)
    # A spread stance, armoured boots and the flared skirt of the tunic.
    for s in (-1,1):
        y = .096*s
        foot = (s*.141,y,1.588)
        knee = (s*.127,y-.049,1.917)
        hip = (s*.084,.011,2.174)
        b.tube(foot,(s*.176,y-.167,1.571),.076,lime,.052,n=8)
        b.tube(foot,knee,.057,shell,.084,n=8)
        b.tube(knee,hip,.09,lime,.111,n=8)
        oval(b,*knee,.088,.098,lime)
        b.vertical(s*.138,y,1.677,1.718,.081,sand,n=7)
    rows = []
    for z,width,flute in ((1.973,.267,.037),(2.161,.236,.023),(2.27,.158,.006)):
        rows.append([((width+flute*(-1)**j)*cos(pi*j/11),
                      (width+flute*(-1)**j)*sin(pi*j/11)*.73,z) for j in range(22)])
    rings(b,rows,shell)
    lathe(b,0,0,[(2.179,.189),(2.269,.162),(2.571,.236),(2.631,.157)],
          lime,14,stretch=.732)
    lathe(b,0,0,[(2.207,.201),(2.266,.192)],sand,14,stretch=.807)
    disc(b,.01,-.164,2.237,.051,gold,8)
    for j in range(5):
        x = .046*(j-2)
        b.tube((x,-.138,2.287),(x*1.47,-.151,2.551),.018,shell,n=5)
    # Mantle held by two small brooches at the shoulders.
    for s in (-1,1):
        b.tube((s*.178,.036,2.588),(s*.246,.116,1.907),.099,shell,.068,n=8)
        oval(b,s*.209,0,2.563,.127,.108,lime)
        disc(b,s*.172,-.107,2.584,.046,sand,9)
    b.vertical(0,0,2.583,2.767,.094,shell,n=8)
    oval(b,-.013,-.044,2.814,.139,.164,lime)
    for s in (-1,1):
        oval(b,s*.134,.011,2.802,.046,.117,sand)
        b.tube((s*.018,-.179,2.857),(s*.098,-.151,2.861),.015,sand,n=5)
    b.tube((-.013,-.181,2.838),(-.019,-.2,2.79),.021,shell,.028,n=5)
    lathe(b,0,0,[(2.911,.157),(2.96,.149),(3.013,.098),(3.032,.016)],shell)
    b.vertical(0,0,2.907,2.946,.166,sand,n=12)
    for j in range(9):
        a = j*2*pi/9
        b.vertical(.144*cos(a),.144*sin(a),2.933,3.011,.027,lime,.018,n=6)
    path = [(-.234,-.029,2.566),(-.303,-.088,2.299),(-.386,-.27,2.423)]
    wire(b,path,.069,lime,7)
    oval(b,-.386,-.27,2.429,.074,.087,shell)
    b.vertical(-.386,-.277,2.258,2.663,.026,ink,n=6)
    b.block(-.386,-.283,2.529,.314,.056,.042,sand)
    polygon(b,[(-.425,2.551),(-.349,2.551),(-.356,3.141),(-.386,3.262),(-.419,3.141)],
            -.302,.064,silver)
    b.vertical(-.386,-.312,2.541,3.151,.011,tin,n=5)
    wire(b,[(.224,0,2.563),(.337,-.096,2.391),(.34,-.246,2.204)],.079,shell,7)
    oval(b,.34,-.245,2.211,.069,.081,lime)
    points = [(-.191,.124),(-.153,-.157),(0,-.316),(.163,-.151),
              (.187,.131),(.171,.212),(-.172,.212)]
    for scale,y,m in ((1.156,-.263,sand),(1.,-.291,shell)):
        polygon(b,[(.344+x*scale,1.956+z*scale) for x,z in points],y,.083,m)
    shield(b,.344,-.334,1.982,.127,0)
    place(b,'Rolands • Zobens un vairogs',*knight,0,-.214)
    b = city_parts()
    for i in range(12):
        def post(t,z):
            a = pi*t/6
            return 1.561*cos(a),1.561*sin(a),z
        x,y,z = post(i,.388)
        b.vertical(x,y,0,z,.042,ink,n=7)
        b.vertical(x,y,.044,.123,.066,ink,.056,n=7)
        oval(b,x,y,.411,.061,.066,ink,7)
        b.vertical(x,y,.353,.374,.051,gold,n=7)
        if i not in (3,9):
            wire(b,[post(i+k/8,.334-.172*sin(pi*k/8)) for k in range(9)],.013,ink,4)
    place(b,'Rolands • Ķēdes',*knight)
    u,v = knight
    wash('Rolands',(u-.826,v-1.884,.291),(u,v,1.914),49,1.293,'ffe4b4')



def peteris():
    """The copper galleries on the skyline, separated by open lanterns."""
    group('11  •  Pēterbaznīca')
    far = District('Pēterbaznīca',738,.07)
    x,d = square(*church)
    b = city_parts()
    b.block(0,0,1.058,1.579,1.582,3.076,clay)
    b.block(0,0,2.565,1.719,1.721,.187,relief)
    for s in (-1,1):
        b.block(s*.714,-.728,1.176,.226,.239,2.671,brick)
        b.block(s*.71,.73,1.176,.228,.239,2.673,brick)
    for i in range(3):
        u = (i-1)*.382
        arch(b,u,-.814,1.745,.241,.709,.132,ink,7)
        archivolt(b,u,-.842,2.326,.12,.13,.038,.06,brick,7)
    lathe(b,0,0,[(2.592,.973),(2.671,1.063),(2.744,.882),(3.143,.786),
                 (3.242,.684),(3.319,.489)],teal,8,pi/8)
    disc(b,0,-.873,2.933,.286,gold,24,.313)
    disc(b,0,-.881,2.933,.253,ink,24)
    for i in range(12):
        a = i*pi/6
        disc(b,.215*cos(a),-.897,2.933+.215*sin(a),.019,gold,6)
    wire(b,[(-.133,-.903,2.989),(0,-.903,2.933),(.06,-.903,3.129)],.017,gold)
    for index,(z,h,r) in enumerate(((3.273,.953,.557),(4.226,.822,.439),
                                    (5.048,.629,.312))):
        profile = [(z+h*t,r*w) for t,w in ((-.03,.832),(.046,1.113),
                   (.113,1.116),(.186,.946),(.278,.713))]
        lathe(b,0,0,profile,teal,8,pi/8)
        profile = [(z+h*t,r*w) for t,w in ((.59,.71),(.617,.916),(.733,.871),
                   (.884,.599),(.967,.529),(1.033,.531))]
        lathe(b,0,0,profile,jade if index==2 else teal,8,pi/8)
        for j in range(8):
            a = (j+.5)*pi/4
            u,v = .683*r*cos(a),.683*r*sin(a)
            b.vertical(u,v,z+.241*h,z+.628*h,.049-index*.006,jade,n=6)
            wire(b,[(w*cos(a),w*sin(a),q) for q,w in profile],.016,jade)
    lathe(b,0,0,[(5.657,.212),(5.741,.23),(5.816,.183),
                 (6.912,.057),(7.117,.016)],teal,8,pi/8)
    for j in range(8):
        a = j*pi/4
        b.tube((.22*cos(a),.22*sin(a),5.789),(.027*cos(a),.027*sin(a),7.011),
               .017,jade,.006,n=5)
    b.vertical(0,0,7.081,7.377,.024,ink,n=6)
    oval(b,0,0,7.154,.074,.088,gold)
    oval(b,0,0,7.289,.091,.066,gold)
    oval(b,.089,0,7.348,.046,.054,gold)
    for j in range(3):
        b.tube((-.041,0,7.29),(-.181+j*.044,0,7.356+.032*j),.036,gold,.012,n=6)
    b.vs = [tuple(1.32*q for q in v) for v in b.vs]
    far.finish(b,x,d,-.05,axis-.383)
    wash('Pēterbaznīca',(-9.512,19.69,5.6),(*church,6.7),410,3.87,'ffd79e')
    b = city_parts()
    gabled(b,4.1,8.7,2.45,1.75,clay,lead)
    far.finish(b,*square(church[0],church[1]+1.03),-.05,axis)



def roofscape():
    """Steep sheeted slopes and low eyebrow dormers behind both gables."""
    for i,(u,v,w,d,z,h) in enumerate(((0.,0.,7.701,11.179,4.056,3.086),
                                      (*svabe,5.673,9.184,4.312,2.146))):
        b = city_parts()
        n = 28-6*i
        for j in range(n):
            x = (j-(n-1)*.5)*(d-.668)/n
            b.tube((x,.016,z+.071),(x,w/2,z+h+.061),.019,
                   'b75535' if i else '6b6a7a',n=4)
        for j in range(6-i):
            x = (j-(5-i)*.5)*1.742
            y = .754
            k = z+.045+h*2*y/w
            b.block(x,y+.378,k+.184,.617,.778,.488,lead)
            arch(b,x,y-.026,k+.052,.384,.312,.139,'curtain' if j%3==1 else 'cool',8)
            archivolt(b,x,y-.051,k+.208,.301,.271,.041,.842,tin,10)
            b.block(x,y-.027,k+.04,.721,.171,.051,sand)
            b.block(x,y-.028,k+.176,.036,.048,.289,shell)
        for j in (0,1):
            x = 1.742*(-2.+.5*i+2*j)
            y = .227*w
            k = z+.044+h*y*2/w
            b.block(x,y,k+.113,.381,.464,.937,clay)
            b.block(x,y,k+.581,.474,.521,.091,sand)
            b.block(x,y,k+.661,.406,.412,.092,ink)
        place(b,'Jumti • Skursteņi',u-w*.5,v+d*.5,0.,-pi/2)
    b = city_parts()
    for j in range(7):
        x = (j-3)*1.249
        for k in range(3):
            portal_window(b,x,0,.304+k*1.32,.592,.837,panes[(j+2*k)%len(panes)],
                          arched=False,trim=sand)
    for z in (1.353,2.682,4.191):
        b.block(0,-.088,z,9.188,.192,.068,shell)
    for s in (-1,1):
        x = s*4.332
        b.vertical(x,-.146,.031,4.247,.039,ink,n=7)
    place(b,'Švābes nams • Svaru iela',svabe[0]-2.8365,svabe[1]+4.592,0,-pi/2)



near = District('Tirgoņu iela',549,.041,spaced_dormers=True)
facades = ('efcf9d','db8d65','f0d2a8','cf9f7d','e7a356','e9dbb9','adc0b6',
           'ce9974','d9b8a1','dfc1a1','e8dbc3','d8b39c','e6bc7f',
           '9fae99','efd8a8','db7863','dfcfaa','e7ab75','a1b7c1')
roofs = ('b64734','c14933','ad432c','96393a','c4623a','8c4135','8a5141',
         '69606a','ba5534','624546','a34437','86482e','slate')


# Behind the square the layout follows the frame, as on a chart drawn from the lens: u in
# metres right of the centre and `top` from its upper edge. The Daugava comes from the horizon
# between the gables and widens towards the right.
krastmala = ((-30,.4235),(-6.4,.4237),(-4.6,.4290),(-2.6,.4360),(.5,.4430),(3,.4560),(6,.4740),(9,.4840),
             (13,.4940),(18,.5040),(24,.5140),(34,.5280))
pardaugava = ((-30,.4236),(-6.4,.4237),(-3.6,.4262),(-2,.4280),(.4,.4289),(3,.4290),(5,.4310),(6.8,.4345),(8.2,.4405),
              (9.5,.4445),(11,.4490),(13,.4545),(16,.4625),(20,.4720),(24,.4800),(34,.4970))


def bank(line,u):
    return float(interp(u,*zip(*line)))


class Town(bd.City):
    """The kit's city with a river that is given by its two banks in the frame."""
    def chart(self,u,top):
        a,b = 0.,self.far
        for _ in range(24):
            d = (a+b)/2
            a,b = (d,b) if self.lens.see(0,d,self.base(d))[1]>top else (a,d)
        return u/self.lens.scale(d,self.base(d)),d

    def ashore(self,x,d,near=0.,far=0.):
        u,top = self.lens.see(x,d,self.base(d))
        return top>bank(krastmala,u)+near or top<bank(pardaugava,u)-far

    def free(self,x,d,*size):
        return super().free(x,d,*size) and self.open(x,d)

    def spark(self,x,d,*height,**look):
        if self.ashore(x,d):
            super().spark(x,d,*height,**look)

    def _floor(self,quad,*looks):
        if all(self.ashore(*q) for q in quad):
            super()._floor(quad,*looks)

    def _house(self,*plan):
        m = plan[-2]
        m.plain = m.walls    # windows in the gables too
        super()._house(*plan)

    def _lights(self):
        super()._lights()
        iron = bd._matter('4c4d52',self.haze,self.sky)
        for x,d,z in self._visible(self.sparks):
            if self.start<d<60 and self.plots.fits(x,d,.1,.1):
                k = self.size(d)
                self.batch(d,'lamps').vertical(x,d+.04*k,self.base(d),z,.032*k,iron,.02*k,n=4)

    def sheet(self,what,us,rows,low,mat):
        """Ground or water between lines of the frame, a little below the streets."""
        def at(u,row):
            x,d = self.chart(u,row(u))
            return x,d,self.base(d)-low*self.size(d)
        for u,v in zip(us,us[1:]):
            for a,b in zip(rows,rows[1:]):
                p,q,r,s = at(u,a),at(v,a),at(v,b),at(u,b)
                self.batch(p[1],what).face([p,q,r,s],mat)


town = Town('Vecrīga',1201,near=14.,far=104.,top=.424,level=-.03,turn=axis+.21,start=2.,shrink=.38,
            storey=.8,pitch=.48,cell=(10.6,8.6),haze=(.04,.4))


def akademija(h):
    """The Academy of Sciences: a stepped tower of 1958 with a small temple and a spire."""
    b = city_parts()
    skin = bd.facade('d0a873',.031*h,.04*h,pane=(.42,.62),frame='ecd9b4',lit=.4)
    for w,l,z in ((.66,.3,.3),(.4,.5,.36),(.43,.23,.56),(.28,.28,.7),(.2,.2,.82)):
        x,y = w*h/2,l*h/2
        ring = [(-x,-y),(x,-y),(x,y),(-x,y)]
        for p,q in zip(ring,ring[1:]+ring[:1]):
            face(b,[(*p,0),(*q,0),(*q,z*h),(*p,z*h)],skin)
        b.block(0,0,z*h,(w+.02)*h,(l+.02)*h,.014*h,'cream')
        for i in (-1,1):
            for j in (-1,1):
                b.vertical(.92*i*x,.92*j*y,z*h,(z+.05)*h,.009*h,'cream',.002*h,n=4)
    bd._square(b,0,0,[(.82*h,.13*h),(.88*h,.13*h),(.885*h,.15*h),(.9*h,.09*h),(.93*h,.05*h)],'d0a873')
    b.vertical(0,0,.93*h,h,.012*h,'zinc',.002*h,n=5)
    return b


def gaismas_pils(w):
    """The National Library: a glass mountain, w metres long, with a lantern on its peak."""
    b = city_parts()
    skin = bd.facade('8fa3b0',.034*w,.034*w,pane=(.66,.6),frame='c9d5dc',glass=('2f4a5c','7fa6bc'),lit=.55)
    y = .15*w
    ridge = [(-.5,.06),(-.42,.075),(.08,.53),(.2,.57),(.29,.54),(.37,.24),(.43,.16),(.5,.15)]
    for s in (-1,1):
        wall = [(x*w,s*y,0) for x in (-.5,.5)]+[(x*w,s*y,z*w) for x,z in ridge[::-1]]
        face(b,wall if s<0 else wall[::-1],skin)
    for x,s in ((-.5,1),(.5,-1)):
        z = ridge[0 if s>0 else -1][1]
        face(b,[(x*w,s*y,0),(x*w,-s*y,0),(x*w,-s*y,z*w),(x*w,s*y,z*w)],skin)
    for (x,z),(u,v) in zip(ridge,ridge[1:]):
        for a,c,m in ((-1.03,-.55,'b4c1c9'),(-.55,.55,'557488'),(.55,1.03,'b4c1c9')):
            face(b,[(x*w,a*y,z*w),(u*w,a*y,v*w),(u*w,c*y,v*w),(x*w,c*y,z*w)],m)
    lathe(b,.2*w,0,[(.56*w,.05*w),(.62*w,.034*w),(.67*w,.004*w)],'honey',4,pi/4)
    return b


def horizon():
    """The old town, the Moscow suburb, the Daugava and Pārdaugava in front of the pine forests."""
    group('12  •  Vecrīga')
    lens = town.lens
    for u,w,l in ((0.,8.6,11.8),(svabe[0],6.4,9.8)):
        town.reserve(*square(u,.5*l-.3),w,l,axis)
    town.reserve(*square(church[0],church[1]+4.2),5.4,13.,axis)

    def put(parts,u,top,turn,name,**look):
        return town.put(parts,*town.chart(u,top),turn,name=name,**look)

    put(bd.hall(9.6,7.,1.9,naves=4,wall='e6d3a8',roof='8d9a98'),-10.9,.456,.12,'Centrāltirgus',flood=.3,haze=.1)
    x,d = town.chart(-10.9,.456)
    b = city_parts()
    for i in range(44):
        u,v = .82*(i%11-5)+town.rng.uniform(-.05,.05),-4.6-1.15*(i//11)
        b.block(u,v,.15,.5,.4,.3,'cream')
        frieze(b,u,v,[(.36,.66,.6),(.53,.66,.02)],town.rng.choice(('c94f3d','f2e6cf','3f7d6a','e0a13c')))
    bd.put(b,'Centrāltirgus • Galdi',x,d,town.base(d-6.),.12,haze=.08)
    put(akademija(5.4),-8.15,.44,.2,'Zinātņu akadēmija',flood=.3,haze=.08)
    put(bd.tv_tower(6.7,legs=3,wide=1.3,tone='c3bbb0'),-1.1,.4268,.2,'Zaķusala',haze=.12)
    put(gaismas_pils(5.2),7.4,.4335,-.2,'Gaismas pils',haze=.08)
    town.reserve(*town.chart(7.4,.437),7.2,6.)
    for u,top,h,turn,look in (
            (-14.6,.439,4.6,.6,dict(wall='f3efe4',head='onion',cap='bronze')),
            (-12.2,.4335,4.2,-.5,dict(wall='c9785a',head='needle',cap='slate')),
            (11.6,.4395,4.3,.5,dict(wall='a9503a',head='spire',cap='slate')),
            (15.2,.446,3.6,-.6,dict(wall='9fb8c9',head='onion',cap='6f8fa6'))):
        put(bd.church(h,**look),u,top,turn,'Baznīcas',flood=.3)
    (x,d),(u,v) = town.chart(-.85,.4405),town.chart(8.,.4405)
    b = bd.bridge(u-x,1.7,'arch',spans=5,width=.8,tone='4b575f')
    for s in (-1,1):
        b.block(s*((u-x)/2-.3),0,.17,1.1,1.1,.6,'b3a38d')
    for i in range(5):
        for k in range(1,12):
            # A string of lights on each arch. The deck lies at .35 of the height.
            q = (u-x)*((i-2)*.1648+.16*(k/12-.5))
            b.block(q,-.46,1.7*(.38+.65*(1-(k/6-1)**2)),.05,.05,.05,bd._spark('dfe8ff',5.,.1))
    bd.put(b,'Dzelzceļa tilts',(x+u)/2,d,town.base(d)-.42*town.size(d),.02,haze=.05)

    group('21  •  Daugava')
    us = [-30+2*i for i in range(33)]
    town.sheet('river',us,[lambda u,t=t: bank(krastmala,u)+.004+(bank(pardaugava,u)-.0002-bank(krastmala,u)-.004)*t/8
                           for t in range(9)],.42,bd._wet(town.haze,town.sky))
    town.sheet('quays',us,[lambda u,t=t: bank(krastmala,u)+t for t in (.036,.022,.0095,.003,0)],.05,
               bd._matter('a59a90',town.haze,town.sky,shade=.82,grain=.8,pools=.5))
    town.sheet('quays',us,[lambda u,t=t: bank(krastmala,u)+t for t in (.0095,.003)],-.05,
               bd._matter('6f6a6c',town.haze,town.sky,shade=.85,grain=.8,pools=.7))
    town.sheet('quays',us,[lambda u,t=t: bank(pardaugava,u)-.005*t for t in range(3)],.05,
               bd._matter('7b8c55',town.haze,town.sky,shade=.7,grain=.9))

    # Nothing in front may hide the foot of the market halls, the academy or the river.
    views = (-13.8,-7.4,lambda u: .455),(-9.4,-7.3,lambda u: .438),(-15.3,-13.9,lambda u: .4345),\
           (-3.,34.,lambda u: bank(krastmala,u)-.005*(u<1)),(5.9,9.4,lambda u: .4325)

    def clear(x,d):
        z,k = town.base(d),town.size(d)
        u,foot = lens.see(x,d,z)
        crown = lens.see(x,d,z+4.4*k)[1]
        return (local(x,d)[1]>6.6 and town.ashore(x,d,.0035,.0026) and
                not any(a<u<b and crown<line(u)<foot for a,b,line in views))
    town.open = clear

    stone = bd._matter('9f9282',town.haze,town.sky)
    quay = [town.chart(u,bank(pardaugava,u)) for u in us]
    for p,q in zip(quay,quay[1:]):
        face(town.batch(p[1],'quays'),[(x,d,town.base(d)-low*town.size(d)) for (x,d),low in
                                       ((p,.5),(q,.5),(q,-.02),(p,-.02))],stone)
    for i in range(40):
        u = -3+.8*i
        town.spark(*town.chart(u,bank(pardaugava,u)-.001))
        town.spark(*town.chart(u,bank(krastmala,u)+.002))
    b = city_parts()
    for i in range(44):
        u,lane = -3+.3*i+town.rng.uniform(-.08,.08),i%2
        x,d = town.chart(u,bank(krastmala,u)+.0045+.003*lane)
        z,k = town.base(d)+.05,town.size(d)
        b.block(x,d,z+.1*k,.24*k,.52*k,.14*k,town.rng.choice(('c94f3d','f2e6cf','3a5f7d','343a42','d9dde0')))
        b.block(x,d,z+.21*k,.2*k,.3*k,.1*k,'cool')
        b.block(x,d-.27*k,z+.1*k,.18*k,.02*k,.04*k,bd._spark(*(('ff4a2c',3.),('fff1d6',4.))[lane]))
    bd.put(b,'11. novembra krastmala • satiksme',0,0,0,haze=.06)

    def kinds(x,d):
        u,top = lens.see(x,d,town.base(d))
        r = town.rng
        if top<bank(pardaugava,u):
            return ('park' if u<2 else r.choice(('villas','villas','park')) if d<84 else
                    r.choice(('villas','park','quarter')))
        return ('old' if d<44 else r.choice(('quarter','quarter','old','villas')) if d<76 else
                r.choice(('villas','villas','quarter','park')) if d<92 else r.choice(('villas','park')))

    for u,top,ship,turn in ((6.4,.4555,bd.ship(1.8,'ferry',hull='31506f'),.25),(8.7,.4595,bd.ship(1.3,'sail'),.4),
                            (14.6,.4655,bd.ship(3.4,'cruise'),-.55)):
        x,d = town.chart(u,top)
        bd.put(ship,'Daugava • kuģis',x,d,town.base(d)-.42*town.size(d),turn,haze=.08)

    town.avenue([town.chart(-17.6,.472),town.chart(-15.6,.4262)],4.2)
    town.fill(kinds,where=lambda x,d: d>4. and town.ashore(x,d),leafy=.6,floors=(3,4,4),rise=.55,
              roof=('gable','hip','mansard'),old=('gabled','gabled','gable'),lit=.55,lamps=10,glow=.9,
              walls=('efcf9d','e9dbb9','db8d65','dfc1a1','adc0b6','e7ab75','d9b8a1'),
              roofs=('b64734','c4623a','a34437','8c4135','69606a','86482e','56646c','74877c'))
    town.stats()

    group('22  •  Mežs')
    bd.hills('Rīgas meži',[(-31,.66),(-22,.72),(-14,.63),(-6,.71),(2,.62),(9,.69),(17,.62),(24,.71),(31,.66)],
             122.,.4235,haze=.24,woods=('2f4a3c','55704e'),canopy=.05,seed=3)
    bd.hills('Olaines sils',[(-31,.88),(-20,.82),(-10,.91),(0,.84),(11,.92),(20,.83),(31,.88)],
             146.,.4225,haze=.44,woods=('2f4a3c','55704e'),canopy=.04,seed=8)


def roof_tiles(b,w,d,h,rise,m):
    """Rolls on the tiles and an overhanging ridge cap."""
    for side in (-1,1):
        for i in range(20):
            y = .227+i*(d-.261)/19
            b.tube((0,y,h+rise+.052),(side*(w*.5+.037),y,h+.039),.018,m,n=5)


def pediment(b,w,h,rise,style,wall):
    def shelf(z,k):
        b.block(0,-.131,z,w*k,.151,.081,shell)
    if style==1:
        profile = [(w*.502,h-.265),(w*.502,h+.09),(w*.426,h+.09),
                   (w*.426,h+.711*rise),(w*.19,h+.711*rise),(w*.19,h+1.103*rise)]
        stages(b,profile,wall)
        for s in (-1,1):
            for x,z,u,v,r in ((.501*w,h+.09,.391*w,h+.596*rise,.167),
                              (.421*w,h+.692*rise,.168*w,h+1.034*rise,.246)):
                scroll(b,s*(x-r),-.192,z+r,r,s)
                wire(b,[(s*x,-.175,z),(s*(x-.087),-.175,z+.023),
                        (s*(u+.129),-.175,v-.069),(s*u,-.175,v)],.061,shell)
            b.block(.419*s*w,-.106,h+.401*rise,.104,.14,rise*.599,shell)
        shelf(h+.696*rise,.873)
        coping(b,0,-.161,h+1.107*rise,.402*w,.269)
    elif style==2:
        steps = [(w*.505,h-.139),(w*.505,h+.171*rise)]
        for j in range(4):
            k = .872-.199*j
            z = h+(.171+.214*j)*rise
            steps.extend([(k*w*.5,z),(k*w*.5,z+.214*rise)])
            for s in (-1,1):
                b.block(s*k*w*.5,-.097,z+.111*rise,.094,.157,.216*rise,sand)
            shelf(z,k+.192)
        steps.extend([(.082*w,h+1.03*rise),(.082*w,h+1.221*rise)])
        stages(b,steps,wall)
        shelf(h+1.034*rise,.283)
        shelf(h+1.223*rise,.174)
    else:
        polygon(b,[(-w*.501,h-.087),(w*.501,h-.087),(0,h+rise+.119)],
                -.038,.316,wall)
        for s in (-1,1):
            b.tube((s*(w*.5+.061),-.086,h-.039),(0,-.086,h+rise+.139),.071,shell,n=5)
    for s in (-1,1):
        portal_window(b,s*w*.142,-.046,h+.138,.137*w,.366*rise,
                      'cool' if s>0 else 'curtain',arched=False,trim=sand,bars=0)
    disc(b,0,-.128,h+.78*rise,.152,plinth,14,.11)
    disc(b,0,-.154,h+.78*rise,.091,black,10,.081)


def merchant(u,v,w,stories,style,wall,roof,seed,*,a=0):
    b = city_parts()
    d = 4.796
    r = Random(seed)
    h = 1.294+(stories-1)*r.uniform(.984,1.176)
    rise = w*r.uniform(.292,.371) if a else w*r.uniform(.371,.461)
    gabled(b,w,d,h,rise,wall,roof)
    roof_tiles(b,w,d,h,rise,roof)
    pediment(b,w,h,rise,style,wall)
    b.block(0,-.016,.123,w+.062,.231,.267,plinth)
    b.block(0,-.089,1.281,w+.117,.218,.076,sand)
    b.block(0,-.021,h-.031,w+.108,.238,.116,shell)
    for side in (-1,1):
        x = side*(w*.5-.091)
        b.block(x,-.086,h*.5,.172,.141,h,shell)
        for j in range(round(h/.246)):
            if (j+style)%3==0:
                b.block(x-side*.041,-.104,.117+j*.246,.208,.171,.168,sand)
    for i in range(3):
        x = w*(i-1)*.286
        z = .194 if i!=1 else .036
        portal_window(b,x,0,z,.211*w,1.143-z,r.choice(panes) if i!=1 else black,
                      arched=True,trim=sand,bars=1)
        if i==1:
            b.block(0,-.168,.058,.927,.391,.111,plinth)
            b.block(0,-.066,.429,.546,.056,.543,larch)
            b.block(0,-.083,.429,.488,.067,.479,black)
            disc(b,.177,-.165,.474,.046,gold,7,.104)
        for j in range(stories-1):
            interval = (h-1.294)/(stories-1)
            z = 1.487+j*interval
            portal_window(b,x,0,z,w*.134,interval*.597,r.choice(panes),arched=False,
                          trim=shell,bars=1)
            if style==0:
                for s in (-1,1):
                    b.block(x+s*w*.111,-.077,z+interval*.31,w*.047,.074,interval*.61,teal)
    for s in (-1,1):
        x = s*(w*.5+.013)
        b.block(x,d*.5,h*.98,.117,d+.07,.104,sand)
    b.block(w*.191,d*.693,h+rise*.731,w*.098,.411,rise*.641,clay)
    b.block(w*.191,d*.693,h+rise*1.089,w*.131,.492,.109,sand)
    place(b,'Vecrīga • Tirgotāju nami',u,v,0,a)
    if a and abs(a)>1.:
        side = city_parts()
        for i in range(4):
            for j in range(stories):
                interval = h/stories
                portal_window(side,(i-1.5)*1.049,.029,.235+interval*j,.556,interval*.594,
                              r.choice(panes),arched=False,trim=sand,bars=1)
        sign = -1 if a>0 else 1
        x,y = rotate(u,v,a,sign*w*.5,d*.5)
        for j in range(3):
            m = (j-1)*1.486
            y0 = .714
            k = h+rise*2*y0/w+.06
            side.block(m,y0+.323,k+.12,.593,.737,.343,lead)
            pane(side,m,y0-.053,k+.013,.428,.217,'cool')
            side.block(m,y0+.231,k+.338,.729,.774,.073,sand)
        place(side,'Vecrīga • Šķērsiela',x,y,0,a+sign*pi/2)


def fronts():
    group('13  •  Tirgotāju nami')
    # Sliver of Svaru iela to the left. Closer pitched roofs return on both sides.
    for i,(x,y,w,n,k,m,t) in enumerate((
        (-14.397,-.143,4.231,3,1,'efd997','bd4432'),
        (-18.273,.157,3.242,4,0,'ca7558','853f31'),
        (-22.016,-.041,3.849,3,2,'a8b79e','995138'),
        (-26.06,.794,3.81,4,0,'abb5c6','863d2d'),
        (6.036,.641,3.991,3,0,'ecd8b6','b45435'),
        (10.393,.316,4.183,3,1,'d79265','953723'),
        (14.638,-.343,3.942,4,2,'e9bd69','c05136'),
        (18.356,.222,3.116,4,0,'97b3b9','ad5234'),
        (22.151,.443,4.019,3,1,'f4d9a9','6d5661'),
        (26.233,-.086,3.698,4,0,'c87b59','934c3b'))):
        merchant(x,y,w,n,k,m,t,452+i)
    for s in (-1,1):
        for i in range(4):
            x = 12.221 if s>0 else -16.937
            y = -4.472-4.124*i
            roof = (teal,roofs[6+i+3*s],lead,'redtile')[i] if s<0 else roofs[6+i+3*s]
            merchant(x,y,3.899,3+(i==1),i%3,facades[i+5+4*s],roof,86+17*s+i,
                     a=-s*pi/2)



def outer_blocks():
    """Short, intersecting side streets lead away from the square."""
    group('14  •  Krāmu iela')
    r = Random(816)
    for s in (-1,1):
        for i in range(4):
            for j in range(4):
                u = (20.832+4.191*i) if s>0 else (-25.112-4.191*i)
                v = -4.293-4.126*j
                x,d = square(u,v)
                if abs(x)>33.116:
                    continue
                st = r.randint(3,5)
                near.house(x,d,-.038,3.832,3.68,st*r.uniform(.828,1.012),st,
                                   r.choice(facades),r.choice(roofs),axis+r.uniform(-.061,.054),
                                   style=r.choice(('front','hip','gable')),rise=r.uniform(.846,1.329),
                                   bays=4,chimneys=2,dormers=True)


def lane(t):
    return -.238+1.796*sin(.113*t-.673)+.486*cos(.157*t)


def lane_span(t):
    return 3.826+8.76*exp(-.073*(t-24.31))+.356*sin(.294*t)


def lane_roof(x,d,w,dep,h,angle,stories,form,rise,roof,pots):
    """Standing seams, tile courses and little hoods along the folded roofs."""
    b = city_parts()
    r = Random(round(x*177+d*916))
    unit = h/stories
    e = h+.008*unit
    peak = e+rise
    ax = w*.5+(.047 if form=='front' else .04)*unit
    by = dep*.5+(.04 if form=='front' else .044)*unit
    end = ax-min(.86*by,.82*ax) if form=='hip' else ax
    metal = roof in ('slate','445364','6a5555',teal)
    seam = (jade if roof==teal else '404152') if metal else '9c462e'
    ridge = ink if metal else relief
    trim = r.choice((sand,sand,shell,lime))

    # A shadow line below the projecting lip, and lintels over the attics.
    b.block(0,-by,e-.081,w+.131,.141,.064,trim)
    b.block(0,-by-.042,e-.021,w+.108,.097,.042,ink)
    bays = round(w*1.24)
    for i in range(bays):
        u = ((i+.5)/bays-.5)*w
        y = -dep*.5
        b.block(u,y-.041,h-.219*unit,.52*unit,.094,.059,trim)
        pane(b,u,y-.024,h-.774*unit,.032,.534*unit,shell)

    def cover(surface_point):
        # Keep the seams parallel in the sheet metal and stop them at
        # the diagonal hip. Clay courses run across the pitch instead.
        n = max(7,round((w if metal else by*1.43)/.306))
        for i in range(1,n):
            t = i/n
            if metal and form=='hip':
                u = ax*(2*t-1)
                high = min(1.,(ax-abs(u))/(ax-end))
                edge = Vector((u,-by,e))
                tip = Vector((u,by*(high-1),e+rise*high))
                step = Vector((.029,0,.023))
            elif metal:
                edge = Vector(surface_point(t,0))
                tip = Vector(surface_point(t,1))
                step = Vector(surface_point(t+.009,0))-edge+up*.022
            else:
                edge = Vector(surface_point(0,t))
                tip = Vector(surface_point(1,t))
                step = Vector(surface_point(0,t+.013))-edge+up*.024
            face(b,[edge,tip,tip+step,edge+step],seam)

    if form=='front':
        b.tube((0,-by,peak),(0,by,peak),.063,ridge,n=6)
        for side in (-1,1):
            cover(lambda f,g: (side*ax*(1-g),by*(2*f-1),e+rise*g))
            # Limewashed verges and shutters around the hoist window.
            y = -by-.037
            b.tube((side*ax,y,e),(0,y,peak),.052,trim,n=5)
            b.block(side*.241*unit,y,e+.291*rise,.128*unit,.065,.39*rise,
                    teal if x>0 else ruby)
        b.block(0,-by-.022,e+.507*rise,.603*unit,.104,.059,trim)
        b.block(0,-by-.022,e+.093*rise,.619*unit,.118,.077,trim)
        b.block(0,-by-.031,e+.291*rise,.041,.035,.376*rise,trim)
    else:
        b.tube((-end,0,peak),(end,0,peak),.069,ridge,n=6)
        cover(lambda f,g: ((2*f-1)*(ax+(end-ax)*g),by*(g-1),e+rise*g))
        for side in (-1,1):
            b.tube((side*ax,-by,e),(side*end,0,peak),.059,ridge,n=6)
            if form=='hip':
                b.tube((side*end,0,peak),(side*ax,by,e),.059,ridge,n=6)

        n = r.choice((1,1,2) if form=='hip' else (2,2,3))
        room = w*(.54 if form=='hip' else .861)
        hood = ink if metal else r.choice((lead,relief,lead))
        for j in range(n):
            u = ((j+.5)/n-.5)*room
            half = unit*r.uniform(.213,.294)
            y = -.749*by
            base,top = e+.233*rise,e+.568*rise
            rear = -.421*by
            pane(b,u,y,base,2*half,top-base,trim)
            pane(b,u,y-.013,base+.021,1.467*half,top-base-.063,
                 r.choice(('cool','curtain','smoke','amber')))
            pane(b,u,y-.022,base+.018,.029,top-base-.067,shell)
            for side in (-1,1):
                a = u+side*half
                face(b,[(a,y,base),(a,y,top),(a,rear,top)],trim)
            b.block(u,(y+rear)*.5-.033,top,2.474*half,rear-y+.168,.066,hood)
            b.block(u,y-.019,base+.006,2.26*half,.101,.046,trim)

    for i in range(pots):
        side = 1 if i else -1
        if form=='front':
            u,v = side*.172*ax,side*.521*by
        else:
            u = side*(end*.674 if form=='hip' else ax*.536)
            v = r.uniform(-.167,.187)*by
        crown = peak+r.uniform(.219,.48)*unit
        foot = e+.498*rise
        block = r.choice((clay,relief,tin))
        b.block(u,v,(foot+crown)/2,.247,.263,crown-foot,block)
        b.block(u,v,crown+.043,.307,.323,.086,trim)
        b.block(u,v,crown+.107,.261,.281,.042,ink)
    near.finish(b,x,d,-.021,angle)


def lane_rows():
    group('15  •  Šaurās ielas')
    r = Random(927)
    for j in range(17):
        t = 24.591+j*5.068
        for s in (-1,1):
            start = lane(t)+s*lane_span(t)
            row = 0
            while abs(start)<28.864-.219*max(0,t-28.):
                w = r.uniform(3.079,4.587)
                if j>12 and row:
                    break
                x = start+s*w*.5
                dep = r.uniform(3.667,4.157)
                angle = r.uniform(-.099,.096)
                st = r.choice((3,3,3,4))
                h = st*r.uniform(.716,.963)
                roof = r.choice(('slate','445364','6a5555',teal,'bd5b38','c65c2f',
                                 'ab3e26','8f4932','c96036','993630','704137','ab4329','93573e'))
                wall = r.choice(facades)
                form = r.choice(('front','hip','gable','gable'))
                if j%3==0 and not row:
                    form = 'hip'
                rise,pots = r.uniform(.82,1.321),r.randint(1,2)
                if row and (7*j+row*3+s)%9==2:
                    tree(*local(x,-t),4.663+.499*sin(t),'oak' if j%2 else 'lime',1)
                else:
                    detailed = abs(x)<26.4*(1.-t/distance)
                    near.house(x,-t,-.021,w,dep,h,st,wall,roof,angle,
                                       style=form,rise=rise,bays=round(w*1.24),
                                       chimneys=0 if detailed else pots,dormers=not detailed)
                    if detailed:
                        lane_roof(x,-t,w,dep,h,angle,st,form,rise,roof,pots)
                if not row:
                    lane_front(s,x,-t,w,dep,h,angle,j)
                start += s*(w+.396)
                row += 1


def lane_front(s,x,d,w,dep,h,angle,index):
    """Shop windows cut in under the eaves with a return canopy."""
    b = city_parts()
    for i in range(3):
        u = (i-1)*dep*.311
        arch(b,u,-.041,.087,dep*.244,.916,.267,(warm,black,'curtain')[i],9)
        archivolt(b,u,-.086,.736,dep*.122,.267,.048,.114,sand,9)
        b.block(u,-.053,.484,.035,.042,.756,black)
    b.block(0,-.006,1.081,dep+.041,.164,.109,shell)
    if index%4!=1:
        for k in range(11):
            x0 = (k/11-.5)*dep*.919
            x1 = x0+dep*.919/11
            m = ((ruby,teal,ink)[(index+s)%3] if k%2 else shell)
            face(b,[(x0,-.733,.849),(x1,-.733,.849),(x1,0,1.106),(x0,0,1.106)],m)
            pane(b,(x0+x1)*.5,-.733,.744,x1-x0,.105,m)
    for side in (-1,1):
        b.vertical(side*dep*.46,-.082,0,h,.034,ink,n=6)
    b.draw('Krāmu iela • Veikaliņi',*rotate(x,d,angle,-s*w*.5,0),0,angle-s*pi/2)



granite = 'Pelēkais granīts'
cream = 'Kaļķakmens'
umber = 'Bruģakmeņi'
terracotta = 'Laukakmeņi'
surface(granite,'8d8180',.68,texture=('524751',(13,12,8),.008))
surface(cream,'eaddc3',.63,texture=('c1a887',(12,11,9),.008))
surface(umber,'b0927e',.72,texture=('7c5848',(11,13,11),.009))
surface(terracotta,'cf9072',.66,texture=('825046',(12,14,7),.008))


def cobbles():
    nt = material('Bruģis').node_tree
    n,link = nt.nodes.new,nt.links.new
    bs = nt.nodes['Principled BSDF']
    coords = nt.nodes['Texture Coordinate'].outputs['Object']
    turn = n('ShaderNodeVectorRotate')
    turn.inputs['Angle'].default_value = -.194
    link(coords,turn.inputs['Vector'])
    tex = n('ShaderNodeTexBrick')
    link(turn.outputs['Vector'],tex.inputs['Vector'])
    for slot,value in (('Scale',1.),('Brick Width',.277),('Row Height',.209),
                       ('Mortar Size',.011),('Mortar Smooth',.829),('Bias',-.196)):
        tex.inputs[slot].default_value = value
    for slot,value in (('Color1',(.911,.901,.877,1)),('Color2',(.442,.491,.533,1)),
                       ('Mortar',(.204,.189,.211,1))):
        tex.inputs[slot].default_value = value
    mix = n('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .78
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(tex.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump = n('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Distance'].default_value = .018
    bump.inputs['Strength'].default_value = .619
    link(tex.outputs['Fac'],bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])


def pave_well():
    """Courses of dressed stones turn into fan paving around the pedestal."""
    b = city_parts()
    r = Random(584)
    for row in range(14):
        radius = .858+row*.188
        count = round((radius+.088)*2*pi/.296)
        def point(i,rho):
            a = 2*pi*(i+.518*(row%2))/count
            return rho*cos(a),rho*sin(a),.023
        for i in range(count):
            m = (cream if row in (1,5,8) else granite if row in (0,2,7,13)
                 else r.choice((plinth,umber,terracotta,sand)) if row!=9
                 else cream if i%2 else umber)
            face(b,[point(i,radius),point(i,radius+.175),point(i+.951,radius+.175),
                    point(i+.951,radius)],m)
    place(b,'Ground cover • Rolanda aka',*knight)


def street_paving():
    group('16  •  Laukakmeņi')
    cobbles()
    pave_well()
    # An inner band along the square's edges.
    b = city_parts()
    for i in range(48):
        u = -16.837+i*.597
        for v in (-2.514,-15.977):
            for k in range(3):
                y = v+.148*k
                m = (granite,cream if i%3 else umber,granite)[k]
                face(b,[(u,y,.014),(u+.583,y,.014),(u+.583,y+.134,.014),(u,y+.134,.014)],m)
    for i in range(23):
        y = -15.503+i*.563
        for u in (-14.876,9.753):
            for k in range(3):
                x = u+.148*k
                m = (granite,cream if i%3 else umber,granite)[k]
                face(b,[(x,y,.013),(x+.135,y,.013),(x+.135,y+.546,.013),(x,y+.546,.013)],m)
    place(b,'Ground cover • Rātslaukums')
    # Herringbone and running bond along a meandering, narrowing street.
    b = city_parts()
    r = Random(348)
    for i in range(353):
        t = 18.43+.236*i
        def tile(dt,sign,offset,edge=False):
            k = t+dt
            line = min(2.684,.462*lane_span(k))
            return (lane(k)+sign*(offset+(line if edge else 0)),-k,.018)
        for s in (-1,1):
            for a,c,m in ((0,.136,granite),(.144,.312,cream),(.321,.452,granite)):
                p = [tile(0,s,a,True),tile(.221,s,a,True),
                     tile(.221,s,c,True),tile(0,s,c,True)]
                face(b,p if s>0 else p[::-1],m)
            # Two narrow courses of angled blocks along the central drain.
            for j in (0,1):
                m = r.choice((plinth,umber,sand,granite))
                a = j*.316
                p = [tile(.166+a*.547,s,a),tile(.383+a*.547,s,a),
                     tile(.549+a*.547,s,a+.299),tile(.33+a*.547,s,a+.299)]
                face(b,p if s>0 else p[::-1],m)
    b.draw('Ground cover • Tirgoņu iela',0,0,0)



bark = 'Liepas miza'
surface(bark,'69432e',.86,texture=('35211b',(12,13,.741),.017))
leaves = {
    'lime': ('243827','425328','68742a','8ba52e','b7b851'),
    'oak': ('212e25','2c4627','4a6728','708829','91aa39'),
    'rowan': ('223624','385824','718024','9a8f26','caae3b'),
    'copper': ('382523','612a25','8d4329','b6532a','d98639'),
    'foliage': ('1d3325','2b4629','426032','619231','94ae31'),
    'red': ('771d35','a82431','dd2e34','f5403a','ff855a'),
    'pink': ('a91951','c82b5a','ee5787','ff80a4','ffadbd'),
    'white': ('ccac8a','e2c2a4','f6dfbe','fff1d7','fffee7'),
    'gold': ('ae4d20','dd6719','e88821','ffbf36','ffdc5b')}
for family in leaves.values():
    for pigment in family:
        foliage('Vecrīga '+pigment,pigment)


def tint(kind,i):
    return 'Vecrīga '+leaves[kind][i]


street_obstacles = []


def tree(u,v,height,kind='lime',detail=1):
    """Small, irregular crowns around the edges of the paved courtyards."""
    street_obstacles.append((*square(u,v),.119*height))
    r = Random(round(u*1127+v*1213))
    b = city_parts()
    c = city_parts()
    h = height
    trunk = Vector((.023*h,-.011*h,.362*h))
    b.tube((0,0,-.044),trunk,.041*h,bark,.024*h,n=9)
    c.tube(trunk,trunk+Vector((-.047*h,.051*h,.477*h)),.021*h,bark,.006*h,n=6)
    for j in range(9+6*detail):
        a = j*2.399+r.uniform(-.211,.228)
        t = j/(8+6*detail)
        dist = h*(.213+.043*sin(pi*t)-.184*t**3)*r.uniform(.683,1.114)
        p = Vector((dist*cos(a),dist*sin(a),h*(.485+.421*t)))
        fork = p.lerp(trunk,.409)-up*.079*h
        c.tube(trunk,fork,.013*h,bark,.008*h,n=6)
        c.tube(fork,p,.008*h,bark,.003*h,n=5)
        w = h*r.uniform(.119,.206)
        rows = []
        for i,(z,k) in enumerate(((-.777,.39),(-.146,.804),(.519,.711),(.88,.294))):
            side = []
            for m in range(7):
                q = 2*pi*(m+.22*i)/7
                rad = w*k*r.uniform(.881,1.076)
                side.append(p+Vector((cos(q)*rad,sin(q)*rad,w*(z+.069*cos(q*3)))))
            rows.append(side)
        rings(c,rows,tint(kind,r.choice((0,1,1,2))))
        for m in range(22+53*detail):
            q = 2.399*m+r.uniform(-.37,.41)
            z = r.uniform(-.946,1.)
            rad = w*sqrt(1.-z*z)
            ray = Vector((rad*cos(q),rad*sin(q),w*z))*r.uniform(.937,1.167)
            side = w*Vector((-.22*sin(q),.22*cos(q),r.uniform(-.116,.134)))
            mid = p+ray*.746+up*w*.149
            mat = r.choice((1,2,2,3,3,4)) if z>.071 else r.choice((0,1,1,2,3))
            face(c,[p+ray*.329,mid-side,p+ray,mid+side],tint(kind,mat))
    place(b,'Liepas • Zari',u,v)
    ob = place(c,'Linden canopy • Vecpilsēta',u,v)
    ob['breeze'] = .357


def gardens():
    group('17  •  Liepas')
    for u,v,h,k in ((-11.541,2.128,3.617,'oak'),(-10.776,5.943,3.403,'rowan'),
                    (-13.881,-2.683,3.498,'lime'),(6.769,-2.888,3.623,'lime'),
                    (8.741,-1.512,2.767,'rowan'),(10.354,-7.384,4.217,'oak'),
                    (-15.031,-10.717,3.817,'oak'),(-8.351,-14.946,2.833,'rowan'),
                    (3.913,-14.394,3.162,'oak')):
        tree(u,v,h,k,2)
    r = Random(339)
    for s in (-1,1):
        for i in range(10):
            t = 20.563+7.485*i+r.uniform(-1.669,1.397)
            delta = lane_span(t)-1.881
            if i==0:
                delta = 9.682
            x = lane(t)+s*delta
            h = r.uniform(3.087,4.329)
            species = r.choice(('lime','oak','copper' if i in (4,8) else 'lime','rowan'))
            tree(*local(x,-t),h,species,2)
        for i in range(4):
            tree(-22.371 if s<0 else 17.887,-5.231-i*4.109,r.uniform(3.381,4.463),'lime',1)



def bouquet(u,v,z,width,kind='red',*,cascade=False):
    """A spreading canopy of leaves around a compact cluster of blossoms."""
    b = city_parts()
    r = Random(round(381*u+1281*v+123*z))
    radius = width*.5
    for i in range(108):
        a = 2.399*i
        level = r.uniform(-.771,1.)
        k = sqrt(1.-level*level)
        w = k*radius
        x,y = w*cos(a),w*sin(a)
        p = Vector((x,y,width*level*.321))
        side = Vector((-sin(a),cos(a),.142*level))*radius*.221
        m = .773*p+.177*radius*up
        face(b,[p*.28,m-side,p,m+side],tint('foliage',r.randint(0,4)))
    for i in range(29):
        a = i*2.399
        t = r.uniform(.067,.967)
        x,y = t*radius*cos(a),t*radius*sin(a)
        level = (.311-.146*t*t+r.uniform(-.068,.093))*width
        size = width*r.uniform(.048,.111)
        color = kind if r.random()<.849 else r.choice(('gold','white'))
        b.vertical(x,y,level-size*.873,level+size*.466,size,tint(color,r.randint(1,4)),
                   size*.789,n=5)
    if cascade:
        for j in range(7):
            a = 2.399*j
            w = radius*r.uniform(.771,.971)
            for i in range(r.randint(4,9)):
                x,y = w*cos(a+i*.131),w*sin(a+i*.131)
                p = Vector((x,y,-width*i*.056))
                side = Vector((-sin(a),cos(a),.069))*width*.103
                face(b,[p-.133*width*up,p+side,p+.071*width*up,p-side],
                     tint('foliage',r.randint(1,4)))
                if i%2==1:
                    b.vertical(x*1.039,y*1.039,p.z-.04,p.z+.03,width*.057,
                               tint(kind,r.randint(2,4)),n=5)
    ob = place(b,'Linden canopy • Ziedi',u,v,z)
    ob['breeze'] = .273


def urn_box(u,v,s,kind):
    street_obstacles.append((*square(u,v),s*.647))
    b = city_parts()
    lathe(b,0,0,[(h*s,r*s) for h,r in ((0,.291),(.087,.323),(.193,.186),(.31,.239),
                  (.514,.444),(.763,.481),(.809,.543),(.869,.538))],plinth,10)
    b.vertical(0,0,.751*s,.832*s,.548*s,shell,n=10)
    b.vertical(0,0,.117*s,.183*s,.316*s,sand,n=10)
    place(b,'Puķu vāzes',u,v)
    bouquet(u,v,.967*s,1.433*s,kind,cascade=True)


def lamp_post(u,v,*,double=False,flowers=True):
    street_obstacles.append((*square(u,v),.252))
    b = city_parts()
    lathe(b,0,0,[(.016,.133),(.097,.124),(.152,.093),(.46,.078),(.547,.048),
                 (1.424,.034),(1.486,.064),(1.577,.039),(1.651,.036)],ink,8)
    for h,r in ((.073,.134),(.483,.092),(1.486,.073),(1.633,.061)):
        b.vertical(0,0,h-.016,h+.016,r,gold,n=7)
    for s in ((-1,1) if double else (0,)):
        u0 = s*.391
        if double:
            wire(b,[(0,0,1.362),(s*.192,0,1.433),(u0,0,1.619),
                    (u0,0,1.728)],.028,ink,6)
            archivolt(b,s*.142,-.028,1.578,.087,.081,.023,.046,ink,10,0,2*pi)
            b.tube((0,0,1.691),(u0,0,1.691),.021,ink,n=5)
            if s>0:
                oval(b,0,0,1.759,.067,.091,gold)
        b.vertical(u0,0,1.626,1.717,.071,ink,.104,n=6)
        b.vertical(u0,0,1.699,1.941,.113,'opal',.152,n=6)
        for j in range(6):
            a = pi*j/3
            b.tube((u0+.114*cos(a),.114*sin(a),1.701),
                   (u0+.153*cos(a),.153*sin(a),1.937),.012,ink,n=4)
        lathe(b,u0,0,[(1.93,.163),(1.973,.187),(2.057,.086),(2.143,.019)],ink,6)
        oval(b,u0,0,2.128,.029,.044,gold,6)
    if flowers:
        b.tube((-.331,0,1.232),(.331,0,1.232),.023,ink,n=6)
        for s in (-1,1):
            x = s*.306
            for k in (-1,1):
                b.tube((x,0,1.257),(x+k*.147,0,1.015),.013,ink,n=4)
            b.vertical(x,0,.834,1.004,.082,black,.16,n=7)
            bouquet(u+x,v,1.039,.461,'pink' if s<0 else 'red',cascade=True)
    place(b,'Rātslaukums • Laternas',u,v)
    lamp('Laterna',xyz(*square(u,v),1.656),17.9 if double else 11.8,.377,'ffbd73')


def landscaping():
    group('18  •  Vasaras ziedi')
    for u,v in ((-8.444,-2.197),(3.818,-2.153),(-13.466,-6.276),(8.837,-5.197),
                (-8.969,-10.736),(1.016,-11.114),(-10.571,-16.213),(6.837,-16.921)):
        lamp_post(u,v,double=True)
    for u,v,w,k in ((-1.612,-.778,.493,'red'),(1.629,-.756,.531,'pink'),
                    (-7.824,-.163,.492,'red'),(-5.63,-.131,.449,'gold'),
                    (-10.491,-.176,.561,'pink'),(4.776,-.112,.526,'red'),
                    (-12.958,-3.426,.728,'pink'),(5.523,-3.497,.696,'white'),
                    (-11.477,-10.016,.738,'red'),(5.845,-12.276,.627,'red'),
                    (-6.026,-12.895,.667,'gold'),(-2.281,-13.951,.639,'pink')):
        urn_box(u,v,w,k)
    for s in (-1,1):
        for j in range(10):
            t = 24.305+7.485*j
            width = min(5.891,.564*lane_span(t))
            lamp_post(*local(lane(t)+s*width,-t),flowers=j%3!=1)
            if j%2:
                urn_box(*local(lane(t+1.027)+s*width,-t-1.027),.721,'red' if j<4 else 'pink')



def flag(u,v,s):
    """Crimson-white-crimson with the narrower stripe across the middle."""
    b = city_parts()
    b.tube((0,0,1.772),(.383*s,-.974,3.086),.027,larch,n=6)
    b.block(0,-.041,1.769,.153,.119,.196,ink)
    oval(b,.383*s,-.974,3.086,.039,.049,gold)
    place(b,'Karoga kāts',u,v)
    b = city_parts()
    for j in range(5):
        def node(i,k):
            t = i/21
            curl = sin(8*t+.091*k)+.32*sin(16.127*t)
            return (1.247*t-.028*k,.182*curl*t+s*.082*k,
                    -.128*k-.063*t*curl-.071*t)
        for i in range(21):
            face(b,[node(i,j),node(i,j+1),node(i+1,j+1),node(i+1,j)],
                 lime if j==2 else '9c1233')
    ob = place(b,'Latvijas karogs',u+.367*s,v-.964,3.026,-.197 if s>0 else pi+.197)
    ob['breeze'] = 1.


def places():
    for i in range(3):
        yield -12.121+i*1.932,-4.714-.262*i,.851,shell
        yield -12.018+i*1.887,-7.931-.036*i,.853,shell if i%2 else cream
        yield 4.28+i*1.796,-6.563-.179*i,.782,shell
        yield 3.081+i*1.967,-9.763+.144*i,.842,shell if i!=1 else teal
        yield -13.787+.261*i,-11.864-i*1.829,.77,ruby if i!=1 else shell
        yield 10.537-i*.447,-10.246-i*2.127,.815,teal
    for i in range(3):
        yield -11.627+i*2.143,-19.131-.311*i,.893,shell if i%2 else teal
    for i in range(3):
        yield 3.821+i*1.886,-19.253+.147*i,.843,shell if i==1 else ruby
    for j,s in ((0,-1),(1,1),(3,-1),(6,1),(7,-1),(8,1),(10,-1),(12,1)):
        t = 24.591+5.068*j
        sides = (-1,1) if j<2 else ((-1,) if j in (3,6,12) else (1,))
        for k in sides:
            x,d = lane(t)+s*(lane_span(t)-1.774),-t+k*.83
            yield *local(x,d),.716,shell if k>0 else teal


def cafe(u,v,radius,finish):
    b = city_parts()
    b.vertical(0,0,0,.088,.155,ink,.081,n=8)
    b.vertical(0,0,0,1.021,.022,black,n=7)
    for j in range(10):
        def arc(t,r,z):
            a = (j+t)*pi/5
            return r*cos(a),r*sin(a),z-.036*r*sin(t*pi)
        m = shell if j%2 else finish
        for k in (0,1):
            a,c = k/2,(k+1)/2
            face(b,[(0,0,1.097),arc(a,.519,.986),arc(c,.519,.986)],m)
            face(b,[arc(a,.519,.986),arc(a,1,.849),arc(c,1,.849),arc(c,.519,.986)],m)
            face(b,[arc(a,1,.753),arc(c,1,.753),arc(c,1,.849),arc(a,1,.849)],m)
        b.tube((0,0,1.016),arc(0,1,.846),.012,sand,n=4)
    oval(b,0,0,1.112,.031,.049,gold)
    for j in range(3):
        a = j*2*pi/3
        x,y = .547*cos(a),.547*sin(a)
        b.vertical(x,y,.047,.311,.028,ink,n=5)
        b.vertical(x,y,0,.068,.147,ink,.031,n=7)
        b.vertical(x,y,.259,.298,.243,larch,n=10)
        b.vertical(x,y,.297,.367,.027,'opal',n=6)
        for s in (-1,1):
            q = a+s*1.368
            cx,cy = x+.336*cos(q),y+.336*sin(q)
            b.vertical(cx,cy,0,.167,.044,ink,.023,n=5)
            b.vertical(cx,cy,.149,.188,.121,larch,n=8)
            bx,by = cx+.105*cos(q),cy+.105*sin(q)
            b.vertical(bx,by,.16,.313,.023,ink,n=5)
            b.tube((bx-.118*sin(q),by+.118*cos(q),.296),
                   (bx+.118*sin(q),by-.118*cos(q),.296),.032,black,n=6)
    ob = place(b,'Rātslaukums • Kafejnīcas',u,v,.019,.713*u)
    ob.scale = (radius,radius,radius)
    lamp('Sveces',xyz(*square(u,v),radius*.627),2.31*radius,.236,'ffa752')


def cafes():
    group('19  •  Kafejnīcas')
    flag(-9.377,svabe[1],-1)
    flag(3.761,0,1)
    for u,v,r,m in places():
        cafe(u,v,r,m)



def walkers():
    group('20  •  Pastaiga')
    r = Random(205)
    seats = list(places())
    groups = []
    def row(u,v):
        if ((u-knight[0])**2+(v-knight[1])**2<1.978**2 or
                any((u-a)**2+(v-c)**2<(size+.374)**2 for a,c,size,m in seats)):
            return
        x,d = square(u,v)
        if all((x-a)**2+(d-c)**2>.786**2 for a,c,_,_ in groups):
            groups.append((x,d,.018,r.choice((1,1,2,2,2,3))))
    for i in range(27):
        row(r.uniform(-13.628,10.802),r.uniform(-3.748,-1.946))
    for i in range(39):
        row(r.uniform(-8.013,6.527),r.uniform(-13.634,-3.293))
    for i in range(10):
        a = i*.713
        row(knight[0]+2.438*cos(a),knight[1]+2.438*sin(a))
    for i in range(11):
        row(r.uniform(-15.434,-9.134),r.uniform(-15.491,-3.519))
        row(r.uniform(6.059,11.673),r.uniform(-15.066,-1.672))
    for i in range(23):
        row(r.uniform(-12.774,8.933),r.uniform(-20.724,-15.719))
    for i in range(74):
        t = 21.783+i*.926+r.uniform(-.353,.28)
        width = min(3.61,lane_span(t)*.281)
        row(*local(lane(t)+r.uniform(-width,width),-t))
    clothes = ('203757','743f35','29373b','f7e3a1','648492','3e4158',
               'f3dcb2','f8eee1','bc4038','f68844','f0ae48','255c5d','ac3b55')
    clear = [(x,d,z,n) for x,d,z,n in groups
             if all((x-a)**2+(d-b)**2>(radius+.103*n+.093)**2
                    for a,b,radius in street_obstacles)]
    strollers('Pastaiga',472,clear,clothes,scale=.483)


melngalvju()
pulkstenis()
allegories()
gable_trim()
portals()
schwabe()
ground()
roland()
peteris()
roofscape()
horizon()
fronts()
outer_blocks()
lane_rows()
street_paving()
gardens()
landscaping()
cafes()
walkers()
