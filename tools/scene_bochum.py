"""Bochum. Europaplatz, the Germania headframe and the park to the east.

One local grid follows the museum axis. The two rows of houses bend away
from that grid near the camera. The museum turns its back to the east, so the
picture looks over its halls to the Stadtpark, the Ruhrstadion on Castroper
Straße and the Ardey hills. The distances are far shorter than on a map.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 11.447
distance = focus*1.49
a0 = radians(pitch)
aim_camera(xyz(0,-distance*cos(a0),4.947+distance*sin(a0)),pitch,448)
turn = radians(-13.42)
plan = .731,4.317
level = .317
facade_d = -7.284

import backdrop as bd  # reads the camera above

east = bd.City('Grumme',1843,start=3.,near=24.,far=93.6,level=-.28,top=.41,turn=.24,shrink=.42,
               cell=(8.8,7.),storey=.56,pitch=.42,haze=(.02,.33))


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def world(u,v):
    return rotate(*plan,turn,u,v)


def point(u,v,z):
    return xyz(*world(u,v),z)


def place(b,label,u=0.,v=0.,z=0.,a=0.):
    return b.draw(label,*world(u,v),z,turn+a)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,d,z,w,h,m):
    panel(b,[(x-w*.5,d,z),(x+w*.5,d,z),(x+w*.5,d,z+h),(x-w*.5,d,z+h)],m)


def orb(b,x,d,z,r,m,n=8):
    lathe(b,x,d,[(z+t*r,k*r) for t,k in
                 ((-.983,.136),(-.612,.831),(.077,1.),(.724,.692),(.979,.191))],m,n)


def wire(b,vs,r,m,n=5):
    for p,q in zip(vs,vs[1:]):
        b.tube(p,q,r,m,n=n)


def wash(label,p,q,watts,size,tint='ffcb87'):
    ob = lamp(label,point(*p),watts,size,tint,point(*q))
    dim = dict(night=1.,dawn=.383,day=.009,evening=.154,dusk=.879)
    for frame,phase in moments:
        key(ob.data,'energy',watts*dim[phase],frame)


def ease(t):
    q = max(0.,min(1.,t))
    return q*q*(3.-2.*q)


germania = 'Germaniagrün'
sage = 'Sonnenseite'
jade = 'Schattenseite'
dark = 'Laufrost'
rim = 'Seilkranz'
brass = 'Messing'
nickel = 'Nickel'
iron = 'Gusseisen'
ruby = 'Warnlicht'
cream = 'Kalkweiß'
brick = 'Klinker'
russet = 'Ofenziegel'
black = 'Gussasphalt'
saffron = 'Flöz'
rust = 'Walzstahl'
glass = 'Stahlglas'
warm = 'Goldbraun'
blue = 'Nordlicht'
lampglass = 'Lampe'
granite = 'Werkstein'
plaza = 'Naturstein'
street = 'Straße'
lawn = 'Stadtpark'
bark = 'Borke'
surface(germania,'9cd1ad',.442,.293,('4f8b70',(6,7,2.21),.004))
surface(sage,'b0dac0',.397,.289,('78ac89',(7,11,13),.003))
surface(jade,'437a69',.407,.391,('244c46',(7,9,2.12),.005))
surface(dark,'3b504a',.581,.471,('182724',(9,7,8),.006))
surface(rim,'495b58',.386,.489,('1a292c',(9,11,16),.003))
surface(brass,'d79b4b',.403,.522,('915226',(11,7,19),.004))
surface(nickel,'c7c9c4',.338,.566,('646f71',(7,8,1.66),.004))
surface(iron,'484543',.472,.541,('161719',(7,7,12),.006))
surface(ruby,'ff6641',.271,.291,glow=3.683)
surface(cream,'fff9df',.592,texture=('dbd0b9',(13,9,16),.008))
city_bond(surface(brick,'ae6947',.763,texture=('693520',(9,11,17),.017)))
city_bond(surface(russet,'914025',.753,texture=('56241a',(9,11,13),.019)))
surface(black,'433d3a',.712,.119,('15171c',(14,13,17),.026))
surface(saffron,'ffae38',.583,.142,('cc4c14',(11,8,9),.007),.471)
surface(rust,'b56237',.643,.491,('48291e',(9,7,4),.016))
surface(glass,'628993',.259,.62,('223f43',(7,9,1.77),.002))
surface(warm,'b68656',.245,.53,('523620',(13,11,.91),.003),.216)
surface(blue,'597793',.271,.48,('222f3f',(8,9,.719),.003))
surface(lampglass,'ffe6ac',.21,.14,glow=4.312)
city_bond(surface(granite,'c8b9a1',.813,texture=('887663',(8,11,19),.024)),True)
surface(plaza,'dfc6a6',.81,texture=('b1a18e',(12,8,16),.019))
surface(street,'726866',.783,texture=('3b393c',(15,17,13),.019))
surface(lawn,'9fa844',.841,texture=('405e20',(6,8,13),.022))
surface(bark,'603d24',.897,texture=('28221b',(7,9,.68),.029))


def terrain(v):
    return -1.591*ease((v-9.31)/21.)


def landscape():
    group('06  •  Bochumer Rücken')
    def ground(i,j):
        u,v = (i-31)*2.02,-106.+1.66*j
        return point(u,v,terrain(v))
    grid_mesh('Road bed',62,74,ground,lawn)


# The sheave platforms are at 50 m and just over 62 m on the real frame.
scale = .176
lower = 50.*scale
upper = 62.13*scale
summit = 71.4*scale
radius = 4.*scale
knee = lower+.853
top_d = .956


def beam(b,p,q,w,h,m,*,lip=None,end=None):
    """Loft a rolled section along a brace, including its projecting flanges."""
    p,q = Vector(p),Vector(q)
    axis = (q-p).normalized()
    edge = axis.cross(Vector((0,-1,0)))
    if edge.length<.01:
        edge = up
    edge = edge.normalized()
    width = axis.cross(edge)
    w2 = w if end is None else end
    def rect(t,lo,hi,d):
        return [t+u*edge+v*width for u,v in ((lo,-d),(hi,-d),(hi,d),(lo,d))]
    rings(b,[rect(p,-w*.5,w*.5,h*.5),rect(q,-w2*.5,w2*.5,h*.5)],m)
    if lip:
        r = .024 if w>.211 else .013
        for s in (-.5,.5):
            rings(b,[rect(p,s*w-r,s*w+r,h*.591),rect(q,s*w2-r,s*w2+r,h*.591)],lip)


def rail(b,x,y,z,w,h=.231,steps=12,*,side=False,paint=jade):
    def at(t,k):
        return (x,y+t,z+k) if side else (x+t,y,z+k)
    for i in range(steps+1):
        t = w*(i/steps-.5)
        b.tube(at(t,0),at(t,h),.013,paint,n=4)
    for t,r in ((.467*h,.009),(h,.019)):
        b.tube(at(-w*.5,t),at(w*.5,t),r,paint,n=5)


def ladder(b,x,d,z,h,w=.263,n=19):
    for s in (-.5,.5):
        b.vertical(x+s*w,d,z,z+h,.022,jade,n=5)
    for i in range(n):
        k = z+(i+.5)*h/n
        b.tube((x-w*.51,d,k),(x+w*.51,d,k),.014,germania,n=4)


def foot(side,back,t):
    return side*(6.489-4.471*t),back*(2.266-1.302*t),t*knee


def leg(b,side,back):
    p,q = foot(side,back,0.),foot(side,back,1.)
    beam(b,p,q,.724,.521,germania,lip=sage,end=.533)
    beam(b,q,(side*2.018,back*top_d,summit-.306),.397,.429,germania,lip=sage)
    # Splice plates, bolt heads and tapered concrete shoes.
    for i in range(1,12):
        t = i/12.
        u,v,z = foot(side,back,t)
        width = .724-.191*t
        beam(b,foot(side,back,t-.004),foot(side,back,t+.004),
             width,.556,jade if i%3==0 else germania)
        if back<0:
            for j in (-1,1):
                x = u+j*.358*width
                b.tube((x,v-.264,z),(x,v-.312,z),.023,sage,n=6)
    for i in (-1,0,1):
        b.block(side*2.018,back*top_d,upper+.279+i*.983,.423,.479,.073,jade)
    frieze(b,p[0]-.171*side,p[1],[(0.,1.27,1.164),(.427,1.041,.977)],granite)
    b.block(p[0]-.207*side,p[1],.49,.941,.741,.159,dark)


def sheave(x,d,z):
    b = city_parts()
    # Each pulley is a grooved rim with twin lips, a hub and radial flanges.
    def ring(r,t,width,m,n=48):
        pts = [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
        for j,(a,c) in enumerate(pts):
            b0,b1 = pts[j-1]
            outline = [(b0*u,y,b1*u) for u,y in
                       ((r-t,-width),(r,-width),(r,width),(r-t,width))]
            next_outline = [(a*u,y,c*u) for u,y in
                            ((r-t,-width),(r,-width),(r,width),(r-t,width))]
            rings(b,[outline,next_outline],m,caps=False)
    ring(radius,.081,.073,rim)
    ring(radius+.026,.026,.093,iron)
    ring(.313,.024,.044,jade,32)
    b.tube((0,-.194,0),(0,.194,0),.124,rim,n=14)
    for i in range(22):
        a = i*pi/11
        ray = Vector((cos(a),0.,sin(a)))
        b.tube(ray*.076,ray*(radius-.047),.028,rim,.016,n=5)
    b.tube((0,-.67,0),(0,.811,0),.071,nickel,n=12)
    b.tube((0,-.671,0),(0,-.735,0),.106,brass,n=12)
    for s in (-1,1):
        frieze(b,0,.476*s,[(-.391,.467,.326),(-.211,.357,.261),(.061,.229,.197)],jade)
    place(b,'Germania • Seilscheibe',x,d,z)


def pulley_floor(z,low):
    b = city_parts()
    w = 5.07 if low else 4.414
    depth = 2.861 if low else 2.259
    b.block(0,0,-.083,w,depth,.163,dark)
    for side in (-1,1):
        beam(b,(-w*.5,side*.5*depth,-.161),(w*.5,side*.5*depth,-.161),
             .321,.177,germania,lip=sage)
        beam(b,(w*.5*side,-depth*.5,-.191),(w*.5*side,depth*.5,-.191),
             .227,.161,germania,lip=sage)
        rail(b,0,side*depth*.5,0.,w,.243,12)
        rail(b,side*w*.5,0,0.,depth,.243,7,side=True)
    for i in range(7):
        x = (i-3)*w*.151
        beam(b,(x,-depth*.5,-.189),(x,depth*.5,-.189),.141,.146,jade)
        if not low:
            b.block(x,-depth*.534,-.136,.117,.067,.177,sage)
    if low:
        b.block(0.,.213,.61,1.317,1.374,1.226,glass)
        for x in (-.614,-.317,.0,.317,.614):
            b.block(x,-.486,.61,.039,.039,1.23,germania)
        for h in (.31,.831,1.21):
            b.block(.0,-.489,h,1.316,.031,.039,jade)
        b.block(0,.213,1.261,1.447,1.512,.121,germania)
        for s in (-1,1):
            beam(b,(s*1.907,-1.199,.0),(s*.862,-1.078,1.923),.103,.127,jade)
            beam(b,(s*.846,-1.167,.0),(s*1.904,-1.039,1.923),.113,.119,germania)
    place(b,'Germania • Bühne',z=z)


def shaft():
    b = city_parts()
    w = .751
    for x in (-w,w):
        for v in (-w,w):
            b.block(x,v,lower*.5,.19,.216,lower,jade)
    for i in range(8):
        z = lower*i/8
        for side in (-1,1):
            v = side*w
            beam(b,(-w,v,z),(w,v,z),.118,.157,germania)
            beam(b,(v,-w,z),(v,w,z),.117,.157,jade)
            for s in (-1,1):
                beam(b,(-w*s,v+.061,z),(w*s,v+.061,z+lower/8),.059,.057,germania)
                beam(b,(v,-w*s,z),(v,w*s,z+lower/8),.061,.067,jade)
    b.block(0,0,lower*.5,.917,.881,lower,glass)
    for x in (-.431,-.147,.147,.431):
        b.block(x,-.483,lower*.5,.027,.049,lower,nickel)
    for i in range(14):
        z = i*lower/14.
        b.block(0,-.472,z,.897,.077,.073,jade)
        if i in (6,7,8,11,12):
            pane(b,0,-.452,z,.733,.449,warm if i%2 else 'honey')
    for z in (3.237,4.937,6.637,8.327):
        b.block(0,.0,z,2.344,2.193,.131,germania)
        rail(b,0,-1.091,z+.041,2.337,.216,8)
        for s in (-1,1):
            rail(b,s*1.147,0.,z+.041,2.19,.216,6,side=True)
    ladder(b,-.953,-.94,2.17,lower-2.17,.173,37)
    place(b,'Germania • Spurlatten')


def frame():
    group('07  •  Zeche Germania')
    b = city_parts()
    for x in (-1,1):
        for side in (-1,1):
            leg(b,x,side)
        for t in (.206,.529,.791,.983):
            p,q = foot(x,-1,t),foot(x,1,t)
            beam(b,p,q,.206,.317,germania,lip=sage)
            if t<.8:
                beam(b,p,foot(x,1,t+.171),.131,.153,jade)
        u = 2.018*x
        for z in (upper-.161,summit-.387):
            beam(b,(u,-top_d,z),(u,top_d,z),.231,.267,germania)
        x0 = 2.741*x
        p = x0-1.149*x
        beam(b,(p,-1.09,summit-.414),(p,1.09,summit-.414),.124,.146,jade)
        for s in (-1,1):
            beam(b,(u,top_d*s,summit-.873),(x0,top_d*s,summit-.441),.144,.171,jade)
        rail(b,x0,0.,summit-.196,2.407,.188,6,side=True)
        orb(b,x0,-1.133,summit-.16,.042,ruby)
    for s in (-1,1):
        y = 1.154*s
        beam(b,(-2.814,y,summit-.347),(2.814,y,summit-.347),.291,.227,germania,lip=sage)
        rail(b,0.,y,summit-.196,5.532,.196,17)
        b.block(0,y*.811,summit-.217,5.596,.587,.043,jade)
        for i in range(8):
            x = (i-3.5)*.674
            b.block(x,y,summit-.341,.049,.284,.237,sage)
    b.block(.49,0.,summit-.21,.663,1.939,.174,germania)
    b.tube((.513,-.331,summit-.106),(.513,.331,summit-.106),.111,dark,n=9)
    ladder(b,-1.571,-1.173,lower+.087,summit-lower-.334,.233,23)
    place(b,'Germania • Doppelbock')
    shaft()
    pulley_floor(lower,True)
    pulley_floor(upper,False)
    for s in (-1,1):
        sheave(s*.884,-.166,upper+.304)
        wash('Seilscheiben',(s*1.327,-2.723,upper-.447),(s*.967,0.,upper+.341),
             13.131,.791,'d0f5e7')
        wash('Kranbahn',(s*2.897,-2.136,9.937),(s*2.014,-.951,11.649),
             12.76,.461,'f4fff3')
        wash('Streben',(s*5.46,-3.436,3.237),(s*3.771,-1.641,5.737),
             23.13,.569,'bbffe4')
        wash('Spurlatten',(s*1.887,-2.173,3.327),(s*.786,-.777,5.774),
             12.948,.713,'ffd690')


def glazing(b,u,v,z,w,h,n,l,trim,rng,lit=False):
    # Backlit glass in a bronze grid, set behind the leading edge of the brick.
    pitch,dy = w/n,h/l
    pane(b,u,v+.01,z,w,h,iron)
    for i in range(n):
        x = u+(i+.5-n*.5)*pitch
        tint = rng.choice((warm,warm,'curtain','honey') if lit else
                          (warm,glass,glass,blue,glass,'smoke'))
        for j in range(l):
            y = z+dy*j
            m = tint
            if lit and j==0:
                m = rng.choice(('honey','amber','curtain'))
            elif rng.random() < (.19 if lit else .093):
                m = rng.choice((warm,'honey','curtain'))
            pane(b,x,v,y+.012,pitch-.019,dy-.022,m)
    for i in range(n+1):
        x = u+(i-n*.5)*pitch
        b.block(x,v-.017,z+h*.5,.024,.041,h,trim)
    for i in range(l+1):
        y = z+dy*i
        b.block(u,v-.021,y,w+.026,.041,.024,trim)


def entrance():
    b = city_parts()
    r = Random(622)
    width = 1.259
    lintel = 2.631
    b.block(0,1.617,1.533,7.293,1.745,3.09,russet)
    for i in range(5):
        u = (i-2)*width
        glazing(b,u,.271,.031,width-.203,.746,3,2,iron,r,True)
        glazing(b,u,.284,.827,width-.176,lintel-.788,4,6,iron,r,True)
        b.block(u,.173,.793,width-.174,.357,.097,brass)
        b.block(u,.26,1.143,width-.171,.069,.069,brass)
        for s in (-1,1):
            b.block(u+s*.071,.223,.271,.017,.016,.169,nickel)
        b.block(u,.176,.736,.621,.054,.061,lampglass)
    for i in range(6):
        u = (i-2.5)*width
        b.block(u,.391,lintel*.5,.241,.808,lintel+.143,brick)
        b.block(u,-.021,lintel*.5,.2,.073,lintel+.147,brick)
        b.block(u,.177,.113,.284,.557,.194,granite)
    for s in (-1,1):
        b.block(s*3.451,.384,1.537,.436,.894,3.161,brick)
        b.block(s*3.653,.226,1.569,.111,.417,3.201,russet)
    b.block(.0,.324,2.893,7.331,.871,.513,brick)
    b.block(.0,.276,2.626,7.374,.956,.117,russet)
    b.block(.0,1.157,3.139,7.417,2.694,.113,granite)
    b.block(.0,1.163,3.198,7.396,2.681,.049,dark)
    b.block(.0,1.263,3.241,7.117,2.384,.046,black)
    place(b,'Ehrenhof • Hauptportal',0,facade_d,level)
    for s in (-1,1):
        wash('Portal',(s*2.443,facade_d-1.773,.591),(s*1.814,facade_d,2.331),23.,.859)
    wash('Eingang',(0,facade_d-1.16,2.967),(0,facade_d,1.679),13.,.683)


def hall():
    group('08  •  Deutsches Bergbau-Museum')
    entrance()
    b = city_parts()
    r = Random(412)
    for s in (-1,1):
        x = s*6.617
        b.block(x,2.626,1.106,5.943,4.347,2.884,brick)
        b.block(x,2.647,.196,5.993,4.537,.317,russet)
        b.block(x,2.623,2.531,6.117,4.563,.134,granite)
        b.block(x,2.637,2.623,6.071,4.527,.071,dark)
        b.block(x,2.637,2.681,5.746,4.247,.071,black)
        b.block(x,3.161,2.836,4.081,1.476,.361,glass)
        b.block(x,3.161,3.04,4.171,1.519,.071,nickel)
        for i in range(11):
            b.block(x+(i-5)*.376,2.417,2.834,.071,.049,.343,iron)
        for j in range(6):
            u = x+(j-2.5)*.789
            glazing(b,u,.427,.466,.427,1.623,2,5,dark,r)
            b.block(u,.381,.433,.506,.123,.094,granite)
            b.block(u,.389,2.127,.509,.139,.094,russet)
        b.block(s*9.407,7.61,.976,3.81,12.487,2.624,russet)
        b.block(s*9.407,7.61,2.321,3.953,12.566,.077,nickel)
        b.block(s*9.407,7.61,2.391,3.767,12.276,.097,dark)
        wash('Halle',(s*6.117,facade_d-.684,.676),(s*6.419,facade_d+.443,1.637),
             13.67,.58)
    b.block(0,12.63,1.279,16.177,4.183,3.21,brick)
    b.block(0,12.63,2.926,16.313,4.284,.083,granite)
    b.block(0,12.63,2.994,15.971,4.041,.093,dark)
    for i in range(13):
        glazing(b,(i-6)*1.037,10.481,.517,.731,1.997,2,5,jade,r)
    for i in range(7):
        depth = .491+i*.31
        width = 7.291+i*.179
        z = -.0445*i
        b.block(0,-depth,z-.091,width,.333,.19,granite)
        b.block(0,-depth,z-.007,width+.07,.341,.037,cream)
    b.block(0,.032,-.156,7.139,.836,.321,granite)
    place(b,'Ehrenhof • Hallen',0,facade_d,level)


# Condensed metal capitals assembled as strokes, with no dependence on a
# system font or an unconverted text curve in the model export.
letters = {
    'A': ('00 39 60','12 52'),
    'B': ('00 09 49 68 65 44 04','44 63 61 40 00'),
    'C': ('68 59 19 08 01 10 50 61',),
    'D': ('00 09 49 68 61 40 00',),
    'E': ('69 09 00 60','04 54'),
    'G': ('68 59 19 08 01 10 50 61 64 34',),
    'H': ('00 09','60 69','04 64'),
    'M': ('00 09 33 69 60',),
    'R': ('00 09 49 68 65 44 04','34 60'),
    'S': ('68 59 19 08 06 15 54 63 61 50 10 01',),
    'T': ('09 69','39 30'),
    'U': ('09 01 10 50 61 69',),
    '-': ('14 54',),
    ' ': (),
}


def lettering():
    b = city_parts()
    caption = 'DEUTSCHES BERGBAU-MUSEUM'
    for i,ch in enumerate(caption):
        x = (i-.5*(len(caption)-1))*.223
        for path in letters[ch]:
            line = [(x+.023*(int(u)-3),-.129,2.782+int(z)*.024) for u,z in path.split()]
            wire(b,line,.017,cream,5)
    place(b,'Hauptportal • Schriftzug',0,facade_d,level)


def grounds():
    group('09  •  Europaplatz')
    b = city_parts()
    b.block(0,-10.127,-.119,22.318,8.164,.281,plaza)
    b.block(0,-1.443,-.091,18.113,13.169,.257,street)
    place(b,'Ground cover • Vorplatz')
    b = city_parts()
    for s in (-1,1):
        b.block(9.186*s,-8.327,.041,3.896,2.728,.137,granite)
        b.block(9.186*s,-8.327,.13,3.751,2.597,.061,lawn)
    place(b,'Europaplatz • Vorplatz')
    p = city_parts()
    r = Random(616)
    for j in range(29):
        y = -14.173+.257*j
        for i in range(47):
            x = (i-23)*.473
            m = r.choice(('cebca7','d7c7ab','c1b3a2','d2c4af'))
            if i in (3,4,12,34,42,43) or not j%12:
                m = 'af9c8c'
            panel(p,[(x+t,y+q,.031) for t,q in
                     ((-.231,0),(.231,0),(.231,.241),(-.231,.241))],m)
    place(p,'Ground cover • Europaplatz')


def annex():
    """DBM+ exposes the cut and the incline of a mine gallery."""
    group('10  •  DBM+')
    b = city_parts()
    heights = ((-3.31,1.057),(-1.366,1.057),(.413,2.192),(2.31,2.192),(3.31,2.928))
    top = 3.547
    b.block(0,.473,1.716,6.613,3.436,3.603,black)
    polygon(b,[(-3.31,-.037),(3.31,-.037)]+list(heights[::-1]),-2.26,1.14,black)
    polygon(b,[(u,z+.534) for u,z in heights]+[(3.31,top),(-3.31,top)],-2.26,1.14,black)
    for (a,p),(c,q) in zip(heights,heights[1:]):
        polygon(b,[(a,p),(c,q),(c,q+.534),(a,p+.534)],-2.033,.314,saffron)
        polygon(b,[(a,p+.09),(c,q+.09),(c,q+.409),(a,p+.409)],-2.051,.071,glass)
        polygon(b,[(a,p-.043),(c,q-.043),(c,q+.046),(a,p+.046)],-2.294,.279,saffron)
        for j in range(4):
            u = a+(c-a)*j*.25
            z = p+(q-p)*j*.25
            b.block(u,-2.073,z+.269,.024,.037,.523,black)
    b.block(-2.281,-2.196,.509,2.076,.213,1.036,saffron)
    glazing(b,-2.317,-2.316,.038,1.729,.927,5,2,dark,Random(137),True)
    b.block(0,.0,top+.028,6.677,4.584,.071,iron)
    b.block(.0,.0,top+.071,6.491,4.391,.031,'slate')
    for i in range(4):
        b.block(1.847-i*.624,.571,top+.16,.424,1.341,.229,black)
    b.block(-3.867,-.471,1.37,1.823,1.137,.716,saffron)
    b.block(-3.913,-1.059,1.349,1.789,.049,.543,glass)
    b.block(-3.911,-.469,1.767,1.771,1.297,.121,iron)
    place(b,'DBM+ • Gussasphalt',15.871,-.91)
    wash('Stollen',(14.139,-4.373,.471),(14.037,-3.194,1.076),8.44,.571,'ff8a37')


marine_tint = '6a787e'


def planetarium():
    group('11  •  Zeiss Planetarium')
    u,v = 24.363,3.381
    b = city_parts()
    lathe(b,0,0,[(-.081,4.161),(.09,4.117),(.431,3.786)],granite,60)
    lathe(b,0,0,[(.391,3.17),(1.741,3.17)],glass,60)
    lathe(b,0,0,[(1.619,3.616),(1.734,3.594)],nickel,60)
    r = Random(194)
    for i in range(60):
        a,c = i*pi/30,(i+1.)*pi/30
        if i%6==0:
            b.vertical(3.237*cos(a),3.237*sin(a),.39,1.793,.061,nickel,n=6)
        b.vertical(3.204*cos(a),3.204*sin(a),.416,1.696,.029,dark,n=5)
        for j in range(3):
            z = .458+.397*j
            m = r.choice((glass,warm,blue,'honey',warm,'curtain'))
            panel(b,[(3.193*cos(t),3.193*sin(t),k) for t,k in
                     ((a,z),(c,z),(c,z+.366),(a,z+.366))],m)
    for i in range(3):
        a = pi*.5+i*2*pi/3
        beam(b,(3.984*cos(a),3.984*sin(a),.121),
             (3.283*cos(a),3.283*sin(a),1.784),.341,.37,granite,end=.191)
    # Three-point support, stainless skin with fine radial standing seams.
    def profile(t):
        return 1.676+2.831*(1.-t*t),3.536*t
    lathe(b,.0,.0,[profile(1.-.0499*i) for i in range(21)],nickel,60)
    for i in range(60):
        a = i*pi/30
        z,foot_r = profile(1.)
        b.tube((foot_r*cos(a),foot_r*sin(a),z),
               (.991*foot_r*cos(a),.991*foot_r*sin(a),z+.064),.031,marine_tint,n=4)
        pts = []
        for j in range(12):
            z,t = profile(1.-.0862*j)
            pts.append((t*cos(a),t*sin(a),z+.016))
        wire(b,pts,.014,marine_tint,4)
    b.block(-2.541,2.493,.737,3.141,2.814,1.516,granite)
    b.block(-2.541,2.493,1.529,3.172,2.914,.091,nickel)
    glazing(b,0,-3.279,.392,1.71,1.054,6,3,dark,r,True)
    b.block(0,-3.314,1.48,2.33,.861,.127,cream)
    for i in range(7):
        b.block(0,-3.429-i*.24,.389-i*.061,2.016+i*.174,.291,.093,granite)
    place(b,'Sternentheater',u,v)
    for s in (-1,1):
        wash('Planetarium',(u+s*2.947,v-4.714,.681),(u+s*1.771,v-2.089,2.557),
             24.86,.83,'fee1b1')


def plinth(b,w,depth):
    frieze(b,0,0,[(.017,w+.134,depth+.107),(.181,w+.081,depth+.064),
                  (.221,w,depth)],granite)
    b.block(0,0,.234,w,depth,.031,iron)
    b.block(w*.414,-depth*.56,.293,.291,.061,.159,iron)
    pane(b,w*.414,-depth*.56-.036,.287,.223,.069,cream)


def drum():
    b = city_parts()
    plinth(b,2.663,1.351)
    for x in (-.913,.913):
        frieze(b,x,0,[(.261,.364,.991),(.877,.321,.421),(.979,.287,.373)],jade)
        b.tube((x-.179,0,.881),(x+.179,0,.881),.192,rust,n=12)
    b.tube((-1.281,0,.881),(1.284,0,.881),.103,iron,n=12)
    b.tube((-.726,0,.881),(.726,0,.881),.441,rim,n=32)
    for x in (-.711,-.597,-.021,.317,.611,.717):
        t = .524 if abs(x)>.7 else .469
        b.tube((x-.026,0,.881),(x+.026,0,.881),t,rust,n=28)
    for j in range(16):
        a = j*pi/8
        for x in (-.761,.761):
            vs = [(x,.157*cos(a),.881+.157*sin(a)),(x,.476*cos(a),.881+.476*sin(a))]
            b.tube(*vs,.034,brass,n=5)
        p = .512*cos(a)
        z = .881+.512*sin(a)
        b.tube((-.699,p,z),(.699,p,z),.026,iron,n=5)
    place(b,'Freigelände • Seiltrommel',-5.919,-9.077,.0,-.33)
    wash('Seiltrommel',(-6.271,-10.217,.811),(-5.886,-9.071,1.013),4.861,.317)


def mine_cars():
    b = city_parts()
    plinth(b,2.968,1.137)
    for y in (-.291,.291):
        b.block(0,y,.284,2.966,.059,.081,rust)
    for center in (-.764,.756):
        x = center
        for t in (-.396,.396):
            for y in (-.341,.341):
                b.tube((x+t,y-.074,.449),(x+t,y+.074,.449),.147,dark,n=12)
                b.tube((x+t,y-.089,.449),(x+t,y+.089,.449),.063,rust,n=10)
        b.block(x,0,.531,1.376,.587,.106,dark)
        frieze(b,x,0,[(.57,1.063,.394),(.816,1.276,.784),(1.136,1.276,.809)],rust)
        frieze(b,x,0,[(1.137,1.34,.879),(1.197,1.326,.853)],iron)
        for s in (-1,1):
            b.block(x+s*.437,-.417,.967,.066,.041,.383,brass)
        pane(b,x,-.417,.899,.341,.161,black)
        for i in range(6):
            for j in range(3):
                orb(b,x+(i-2.5)*.177,(j-1)*.227,1.183,.146,black if (j+i)%3 else iron,5)
    place(b,'Freigelände • Förderwagen',5.813,-9.224,.0,.119)
    wash('Förderwagen',(5.743,-10.141,.864),(5.813,-9.224,.757),4.16,.379)


def banners():
    b = city_parts()
    cloth = (germania,saffron,jade)
    for s in (-1,1):
        for j in range(3):
            u = s*(7.843+j*.944)
            y = -10.294
            b.vertical(u,y,.0,2.484,.027,nickel,.017,n=6)
            orb(b,u,y,2.5,.04,brass,6)
            b.tube((u,y,2.453),(u+.571,y,2.453),.016,nickel,n=5)
            def flag(t,z):
                return (u+.029+.511*t,y+.087*sin(6.*t+z+j),z)
            for i in range(8):
                a,c = i/8,(i+1)/8
                for low,high,m in ((1.073,1.241,cream),(1.241,1.377,cloth[j]),
                                   (1.377,1.424,cream),(1.424,2.447,cloth[j])):
                    panel(b,[flag(a,low),flag(c,low),flag(c,high),flag(a,high)],m)
    place(b,'Europaplatz • Fahnen')


def exhibits():
    group('12  •  Freigelände')
    drum()
    mine_cars()
    banners()


near = District('Gründerzeit',713,.043,roof_course=.115,clear=(-40.,10.))
town = District('Stadtparkviertel',617,.128,roof_course=.115,clear=(-66.,16.))
walls = ('redbrick',brick,russet,'brick','white','rose','cream','sage','ochre',
         'stone',brick,'sandstone','white')
roofs = ('slate','tile','redtile','slate','tile','zinc','slate')


def church():
    # The old pointed west tower and folded walls of the postwar nave.
    b = city_parts()
    b.block(0,0,2.144,1.613,1.671,4.597,russet)
    for top in (1.961,2.471,4.162,4.497):
        b.block(0,0,top,1.771,1.813,.106,granite)
    for side in (-1,1):
        for v in (-.794,.794):
            frieze(b,side*.749,v,[(-.18,.33,.31),(1.894,.297,.323),
                                     (2.074,.241,.237),(4.249,.167,.153)],brick)
        arch(b,side*.317,-.846,2.712,.421,1.267,.317,dark,7)
        archivolt(b,side*.317,-.94,3.664,.234,.336,.067,.12,granite,9)
        for s in (-1,1):
            b.block(side*.317+s*.247,-.891,3.179,.073,.151,1.017,granite)
        b.block(side*.317,-.897,3.364,.046,.076,1.186,brick)
        b.vertical(side*.791,-.731,4.197,5.223,.174,russet,.019,n=5)
    arch(b,0,-.857,.039,.917,1.627,.461,dark,8)
    lathe(b,0,0,[(4.476,.818),(4.687,.883),(6.921,.137),(7.273,.024)],brick,8,.393)
    for i in range(8):
        a = i*pi/4+.393
        b.tube((.879*cos(a),.879*sin(a),4.691),(.073*cos(a),.073*sin(a),7.127),
               .026,granite,n=5)
    b.vertical(0,0,7.214,7.561,.019,brass,n=6)
    b.block(0,0,7.461,.234,.031,.037,brass)
    b.block(-2.969,1.374,1.075,4.769,3.627,2.496,granite)
    for j in range(6):
        u = -5.379+j*.774
        v = -.773
        triangle = [(u,-.37),(u+.407,v),(u+.861,-.37)]
        rings(b,[[(x,y,z) for x,y in triangle] for z in (-.141,2.396)],granite)
        b.block(u+.39,v,1.287,.131,.076,2.267,glass)
        polygon(b,[(u,2.296),(u+.789,2.296),(u+.399,2.671)],v-.081,4.121,'zinc')
    town.finish(b,*world(-19.479,7.413),terrain(7.413),turn-.179)


def roofscape():
    group('13  •  Hinter den Hallen')
    church()
    r = Random(411)
    rows = (
        (12.249,3.064,town,((-54.,-26.5),(11.4,54.))),
        (8.64,2.793,town,((-54.,-26.5),(-17.61,-12.09),(11.891,19.187),(29.1,54.))),
        (3.813,3.53,town,((-54.,-26.16),(-17.737,-12.),(12.21,19.11),(29.3,54.))),
        (-1.12,3.541,near,((-54.,-13.727),(31.,54.))),
        (-6.371,3.813,near,((-54.,-14.91),(32.,54.))),
        (-11.117,3.146,near,((-54.,-15.163),(32.,54.))),
    )
    for v,depth,zone,ranges in rows:
        for start,end in ranges:
            u = start
            while end-u>2.117:
                w = min(r.uniform(2.173,4.841),end-u-.11)
                style = r.choice(('front','gable','hip','flat','gable','hip'))
                n = r.randint(3,6 if abs(u)>16. else 5)
                h = r.uniform(.514,.676)*n
                roof = 'zinc' if style=='flat' else r.choice(roofs)
                x,y = world(u+w*.5,v)
                base = terrain(v+depth*.563)-.081
                zone.house(x,y,base,w,depth,h,n,r.choice(walls),roof,
                           turn+r.uniform(-.07,.069),style=style,rise=r.uniform(.519,1.074),
                           bays=max(3,round(w/.689)),dormers=zone in (near,town) and n<5,
                           chimneys=int(style!='flat'))
                u += w+r.uniform(.317,1.194)


def spine_u(v):
    t = max(.0,-v-15.657)
    return .247*(t-11.*(1.-exp(-t/11.)))+1.561*sin(t*.103)*ease(t/26.)


def avenue_angle(v):
    return atan2(.2,spine_u(v+.1)-spine_u(v-.1))


def avenue_spot(v,distance_from_axis):
    x = spine_u(v)
    return rotate(x,v,avenue_angle(v)-pi*.5,distance_from_axis,0)


def border(b,a,c,y,z,m,h=.019):
    panel(b,[(a,y,h),(c,y,h),(c,z,h),(a,z,h)],m)


crossings = (-16.397,-42.18,-69.341,-96.12)


def roadbed():
    group('14  •  Die Allee')
    b = city_parts()
    # Stagger the kerbs at intersections. A double ribbon of planting
    # separates the pavement from the red cycle track under the trees.
    lanes = ((.0,1.293,street),(1.293,1.324,cream),(1.324,1.716,'ad5942'),
             (1.716,1.813,'bea990'),(1.813,2.037,'988772'),
             (2.037,2.109,granite),(2.109,3.379,lawn),
             (3.379,3.471,granite),(3.471,4.624,plaza),(4.624,4.691,granite))
    for j in range(374):
        v = -15.163-.276*j
        y = v-.276
        for s in (-1,1):
            for lo,hi,m in lanes:
                panel(b,[(*avenue_spot(t,s*u),.013) for t,u in
                         ((y,lo),(y,hi),(v,hi),(v,lo))][::s],m)
        if j%6<3:
            panel(b,[(*avenue_spot(t,u),.017) for t,u in
                     ((y,-.021),(y,.021),(v,.021),(v,-.021))],cream)
    for q in crossings:
        width = 1.459 if q==crossings[0] else 1.074
        border(b,-51.,60.,q-width,q+width,street,.042)
        for s in (-1,1):
            y = q+s*(width+.517)
            a,c = sorted((spine_u(q)+s*2.,s*51.))
            border(b,a,c,y-.511,y+.511,plaza,.035)
            border(b,a,c,q+width*s-.084,q+width*s+.084,granite,.047)
            for i in range(11):
                x = spine_u(q)+s*2.781
                y = q+(i-5.31)*width*.171
                border(b,x-.431,x+.431,y,y+.119,cream,.048)
        if q==crossings[0]:
            y = q+width
            border(b,-11.153,11.153,y,y+.781,plaza,.038)
            for i in range(13):
                x = (i-6.286)*.376
                border(b,x,x+.211,q-width,q+width,cream,.051)
    place(b,'Ground cover • Schillerstraße')


def autos():
    colors = ('294961','b4b5b4','ad3523','e5dacf','376477','34454a','6f777a','e6b74e')
    for i,(v,side) in enumerate(((-21.77,1),(-28.91,-1),(-33.41,1),
                                  (-48.671,-1),(-54.61,1),(-58.427,-1),
                                  (-62.718,1),(-75.62,-1),(-83.61,1),
                                  (-91.99,-1),(-101.773,1),(-111.133,-1))):
        x,y = world(*avenue_spot(v,side*.671))
        a = turn+avenue_angle(v)+(0. if side>0 else pi)
        saloon('Schillerstraße • Pkw',x,y,.022,1.169+.093*cos(i*.71),a,colors[i%8])
    for i,u in enumerate((-29.11,-14.37,13.41,19.07,33.67)):
        s = 1 if i%2 else -1
        saloon('Europaplatz • Pkw',*world(u,crossings[0]+s*.674),.046,
               1.196,turn+(pi if s>0 else 0),colors[(i+4)%8])


def terraces():
    group('15  •  Wohnviertel')
    r = Random(716)
    for i,v0 in enumerate(crossings):
        c = crossings[i+1] if i<3 else -119.
        for side in (-1,1):
            for col in range(5):
                setback = 5.63+6.886*col
                n = 5 if i<3 else 4
                step = (v0-c-5.866)/n
                for j in range(n):
                    v = v0-2.989-step*(j+.487)
                    d = r.uniform(3.741,4.817)
                    x = spine_u(v)+side*(setback+.51*d)
                    if x>51. or abs(world(x,v)[0])>43.+min(0.,v)*.102:
                        continue
                    w = step*r.uniform(.781,.925)
                    h = r.uniform(.647,.813)
                    floors = r.choice((3,3,4,4,5))
                    if i==0 and col==0 and j<2:
                        floors = 2+j
                    style = r.choice(('gable','hip','gable','front','gable'))
                    roof = r.choice(roofs)
                    paint = r.choice(walls)
                    if col and r.random()<.109:
                        continue
                    if not col:
                        a = avenue_angle(v) - (pi if side>0 else 0.)
                        w *= .951
                        d = min(d,4.29)
                        x = spine_u(v)+side*(5.311+.54*d)
                    else:
                        a = -side*pi*.5
                    zone = near if col<2 else town
                    rise = r.uniform(.731,1.397)
                    zone.house(*world(x,v),-.041,w,d,h*floors,floors,paint,
                               roof,turn+a,style=style,rise=rise,
                               bays=max(4,round(w/.713)),dormers=col<2,
                               chimneys=1+int(j%2==0))
                    if j==0 and col<3 and i<3:
                        corner(x,v,a,side,w,d,h,floors,style,rise,16*i+4*col+side)


tones = {
    'kastanie':('1b2a12','2e431a','4f6b1f','81982b','aab048'),
    'birke':('1d3a1b','406426','637f30','8ea03c','bac560'),
    'ahorn':('1f2a14','2f4020','526229','706e2d','ac9848'),
    'linde':('163229','284c24','4c7327','728d39','a3a947'),
    'buche':('2e181b','501f1c','742b1b','9e4425','c77035'),
}
colors = {kind:[foliage(kind.title()+' • '+h,h) for h in shades]
          for kind,shades in tones.items()}


# All crowns, stems and roses share three meshes. Every tree keeps its own root for the wind.
crowns,stems,roses = city_parts(),city_parts(),city_parts()


def gather(part,batch,u,v,z,a=0.):
    """Add a finished part to one of the shared meshes at museum coordinates."""
    x,d = world(u,v)
    c,s = cos(turn+a),sin(turn+a)
    first,k = len(batch.fs),len(batch.vs)
    batch.vs.extend((x+p[0]*c-p[1]*s,d+p[0]*s+p[1]*c,z+p[2]) for p in part.vs)
    batch.fs.extend(tuple(k+i for i in f) for f in part.fs)
    slots = [batch.slots.setdefault(m,len(batch.slots)) for m in part.slots]
    batch.ids.extend(slots[i] for i in part.ids)
    if batch is not stems:
        batch.crown_faces.append((first,len(batch.fs),xyz(x,d,z)))


def beside(x,d,margin=1.):
    """True where neither the tabs nor the tilt of the phone ever look."""
    return d < -99. or abs(x) > east.lens.reach(d)+margin


def shoot(b,r,p,span,rise,leaves,n,sides=7):
    """A folded branch tip with a solid shadow and small paired leaflets."""
    m = colors[leaves]
    rows = []
    for i,(z,width) in enumerate(((-1.,.117),(-.671,.691),(.014,1.),(.687,.713),(.967,.124))):
        row = []
        for j in range(sides):
            a = j*pi*2/sides+i*.514
            v = width*r.uniform(.877,1.174)
            row.append(p+Vector((span*v*cos(a),span*v*sin(a),rise*(z+.086*sin(4.*a)))))
        if i in (0,4):
            row = [p+up*rise*z]*sides    # both ends close in a point
        if i:
            prev = rows[-1]
            for j in range(sides):
                vs = ([prev[j],row[j],row[j-1]] if i==1 else [prev[j-1],prev[j],row[j]] if i==4 else
                      [prev[j-1],prev[j],row[j],row[j-1]])
                panel(b,vs,m[r.choice((i-1,i-1,i))])
        rows.append(row)
    for i in range(11+n*34):
        a = 2.399*i
        z = r.uniform(-.794,.986)
        axis = Vector((cos(a),sin(a),.0))
        reach = sqrt(1.-z*z)
        end = p+axis*span*reach*r.uniform(.837,1.1)+up*z*rise
        t = axis*.361*span*reach+up*rise*(z*.241+.127)
        u = Vector((-sin(a),cos(a),r.uniform(-.49,.581)))*span*.261
        k = r.choice((1,1,2,2,3,4)) if z<.0 else r.choice((1,2,3,3,4))
        if reach*sin(a) > .26 and z < .8:
            continue    # behind the tip, where no camera of the app goes
        panel(b,[end-t*.447,end-u,end+t,end+u],m[k])
        if n:
            q = end+t*.431+u*(.6 if i%2 else -.6)
            panel(b,[q,q-u*.42+t*.48,q+t,q+u*.44+t*.4],m[min(k+1,4)])


def tree(x,d,h,species,detail=1,w=1.):
    if beside(*world(x,d)):
        return
    r = Random(round(x*124+d*531+h*239))
    b,c = city_parts(),city_parts()
    trunk = cream if species=='birke' else bark
    fork = Vector((r.uniform(-.027,.027),r.uniform(-.018,.017),.327))*h
    b.tube((0.,0.,-.137),fork,.038*h,trunk,.022*h,n=7)
    b.tube(fork,fork+up*h*.477,.023*h,bark,.007*h,n=5)
    n = 6+4*detail
    for i in range(n):
        k = i/(n-1)
        a = 2.399*i+r.uniform(-.326,.183)
        p = Vector((cos(a),sin(a),0.))
        t = h*r.uniform(.139,.253)*w*(1.-.846*k**4)
        q = fork+p*t+up*h*(.171+.371*k+r.uniform(-.044,.067))
        if detail or i%2==0:
            c.tube(fork*(.831+.514*k),q,.017*h,trunk,.005*h,n=5)
        scale_h = h*r.uniform(.144,.204)
        # The far side of the crown only has to close the outline.
        shoot(c,r,q,w*scale_h,scale_h*1.146,species,0 if p.y>.55 and k<.6 else detail)
    gather(b,stems,x,d,terrain(d))
    gather(c,crowns,x,d,terrain(d))


def behind():
    group('16  •  Gärten')
    r = Random(243)
    kinds = ('ahorn','birke','kastanie','linde','kastanie','ahorn','linde')
    for d,intervals in ((10.456,((-51.,-26.8),(12.4,47.))),
                         (6.334,((-46.,-27.),(-17.6,-11.77),(12.4,19.6),(29.6,46.7))),
                         (1.341,((-46.,-26.1),(-17.3,-12.1),(30.,46.))),
                         (-3.576,((-46.,-14.7),(31.,46.))),
                         (-8.943,((-46.,-15.8),(32.,46.)))):
        for a,end in intervals:
            u = a+r.random()
            while u<end:
                h = r.uniform(1.816,3.507)
                tree(u,d+r.uniform(-.211,.169),h,r.choice(kinds),int(d<9.))
                u += r.uniform(2.16,4.771)
    for x,d,h,kind in ((-12.97,-3.92,3.03,'kastanie'),(-13.64,.06,3.91,'linde'),
                       (-12.86,4.311,2.77,'ahorn'),(-15.388,6.436,3.014,'linde'),
                       (20.234,4.683,2.857,'birke'),(18.837,7.724,3.721,'kastanie'),
                       (15.874,6.496,2.71,'ahorn'),(28.931,3.75,3.742,'kastanie')):
        tree(x,d,h,kind,1)


def walk(b,spline,width1,width2,z):
    p,q,t,u = [Vector(v) for v in spline]
    for j in range(33):
        a = j/32
        k = 1.-a
        m = p*k**3+3*q*a*k*k+3*t*a*a*k+u*a**3
        d = ((q-p)*k*k+2.*(t-q)*a*k+(u-t)*a*a).normalized()
        side = Vector((-d.y,d.x))*.5*(width1*k+width2*a)
        row = [m-side*1.067,m-side,m+side,m+side*1.067]
        if j:
            for i,paint in enumerate((granite,plaza,granite)):
                panel(b,[(*v,z) for v in (prev[i],row[i],row[i+1],prev[i+1])],paint)
        prev = row


def park():
    group('17  •  Stadtpark')
    b = city_parts()
    # A broad connecting promenade and two winding footpaths reach the steps.
    walk(b,((13.534,-3.064),(13.611,-6.527),(15.971,-7.27),(10.941,-11.714)),2.214,2.777,.018)
    walk(b,((24.363,-1.52),(24.297,-10.783),(13.571,-2.23),(10.827,-12.199)),2.971,2.051,.023)
    walk(b,((22.97,-5.57),(21.63,-9.447),(24.856,-9.97),(25.072,-14.051)),1.231,1.761,.032)
    walk(b,((22.171,-5.683),(29.574,-6.897),(27.764,-3.949),(32.43,-2.74)),.983,.931,.027)
    walk(b,((24.227,-11.686),(19.136,-13.786),(18.439,-10.074),(10.841,-12.077)),1.316,1.1,.026)
    walk(b,((-12.09,4.611),(-12.119,-4.963),(-14.619,-8.136),(-10.996,-12.197)),.97,1.214,.023)
    place(b,'Ground cover • Promenade')
    trees = (
        (-14.014,-11.881,2.441,'ahorn'),(-11.791,-8.683,3.47,'kastanie'),
        (-10.431,-7.797,3.019,'linde'),(-13.937,-6.43,3.749,'birke'),
        (-12.541,-13.016,2.727,'linde'),(-9.347,-13.201,2.974,'kastanie'),
        (-7.334,-12.873,1.773,'birke'),
        (10.614,-8.017,2.637,'ahorn'),(12.047,-6.547,2.907,'linde'),
        (11.777,-4.866,2.114,'birke'),(15.857,-4.269,2.216,'linde'),
        (16.581,-8.217,2.843,'kastanie'),(14.341,-9.883,3.117,'linde'),
        (12.451,-10.679,2.664,'buche'),(12.471,-13.343,2.994,'linde'),
        (10.417,-13.307,2.261,'ahorn'),(8.439,-13.107,1.517,'kastanie'),
        (18.027,-9.913,2.171,'birke'),(18.47,-12.972,2.977,'ahorn'),
        (20.344,-1.16,3.861,'linde'),(20.14,-3.813,2.571,'birke'),
        (21.741,-2.591,2.071,'kastanie'),(20.047,-7.986,2.136,'kastanie'),
        (21.441,-9.421,1.877,'birke'),(22.043,-12.987,2.387,'ahorn'),
        (26.383,-4.386,2.248,'buche'),(27.894,-2.117,3.311,'linde'),
        (29.923,.04,3.777,'kastanie'),(30.393,-1.783,2.886,'birke'),
        (28.74,-6.214,3.014,'ahorn'),(26.94,-7.246,2.371,'linde'),
        (26.797,-12.667,2.771,'birke'),(28.961,-11.037,3.471,'linde'),
        (30.816,-8.327,2.811,'ahorn'),(31.14,-12.027,2.761,'kastanie'),
    )
    for x,v,h,k in trees:
        tree(x,v,h,k,2,.843 if k=='birke' else 1.)


def allee():
    group('18  •  Baumallee')
    r = Random(343)
    for j,cross in enumerate(crossings):
        stop = crossings[j+1] if j<3 else -119.
        count = 6 if j<3 else 5
        delta = (cross-stop-5.07)/count
        for s in (-1,1):
            for i in range(count):
                v = cross-2.537-delta*(i+r.uniform(.417,.567))
                u,v = avenue_spot(v,s*r.uniform(2.493,2.851))
                h = r.uniform(2.63,3.571)
                if j==0:
                    h *= (.487,.716,.851,.941,1.,1.)[i]
                tree(u,v,h,r.choice(('kastanie','linde','linde','ahorn')),2,1.064)
            for col in range(1,5):
                offset = 4.491+6.886*col
                if abs(world(spine_u(cross)+s*offset,cross)[0])>41.:
                    continue
                d = cross-r.uniform(2.621,4.731)
                while d>stop+2.676:
                    # Use the centreline at the house, even where the street turns.
                    step = (cross-stop-5.866)/(5 if j<3 else 4)
                    edge = cross-2.989
                    index = max(0,round((edge-d)/step-.487))
                    along = edge-step*(index+.487)
                    x = spine_u(along)+s*(offset+r.uniform(-.291,.316))
                    h = r.uniform(2.496,3.917)
                    m = r.choice(('linde','ahorn','kastanie','birke','linde','buche'))
                    tree(x,d,h,m,1 if col<3 else 0)
                    d -= r.uniform(2.983,4.574)


def lantern(u,v,z,h,laneway=False):
    b = city_parts()
    w = h/1.243
    b.vertical(0,0,0,h,.021*w,iron,.014*w,n=6)
    b.vertical(0,0,0,h*.19,.039*w,dark,.029*w,n=6)
    if laneway:
        direction = 1 if u<spine_u(v) else -1
        b.tube((0.,0.,h*.91),(.369*direction,0.,h),.017,dark,n=5)
        b.block(.377*direction,0.,h,.307,.127,.046,iron)
        b.block(.379*direction,0.,h-.037,.269,.114,.037,lampglass)
    else:
        b.vertical(0,0,h-.167,h-.057,.043,iron,.066,n=7)
        b.vertical(0,0,h-.061,h+.027,.057,lampglass,.089,n=8)
        b.vertical(0,0,h+.021,h+.049,.112,iron,.074,n=8)
    place(b,'Parkleuchte',u,v,z)
    if v>-49. and (not laneway or u>spine_u(v)):
        wash('Parkleuchte',(u,v,h-.09),(u,v,.047),1.23*h,1.167,'ffb05b')


def bench(x,y,z,a):
    b = city_parts()
    for s in (-1,1):
        b.block(s*.293,.0,.053,.046,.167,.116,dark)
        b.block(s*.297,.092,.177,.03,.034,.174,iron)
    for i in range(4):
        b.block(0.,i*.047-.077,.117,.827,.039,.034,'timber')
        b.block(0.,.074,.141+i*.041,.816,.027,.033,'timber')
    place(b,'Parkbank',x,y,z,a)


def rambles():
    group('19  •  Abendspaziergang')
    for s in (-1,1):
        for x,v in ((3.484,-10.277),(6.943,-11.284),(2.461,-13.884)):
            lantern(s*x,v,.028,1.239)
        for x,v,a in ((4.624,-12.641,.5),(8.961,-12.371,.0)):
            bench(s*x,v,.031,a*pi*s)
        for j,first in enumerate(crossings):
            stop = crossings[j+1] if j<3 else -119.
            delta = (first-stop-5.07)/(6 if j<3 else 5)
            for i in (1,3,5):
                u,v = avenue_spot(first-2.54-delta*i,s*2.197)
                lantern(u,v,.017,1.483,True)
    for u,v in ((12.347,-4.306),(15.627,-6.717),(19.666,-5.666),(22.797,-3.281),
                (25.973,-2.427),(22.423,-7.213),(23.664,-12.389),(26.734,-5.389)):
        lantern(u,v,.017,1.196)
    for u,v,a in ((15.136,-8.511,1.36),(19.016,-7.643,2.912),(21.246,-3.51,-.771),
                  (25.813,-8.221,-.857),(23.617,-13.326,-1.157)):
        bench(u,v,.0,a)
    visitors = [
        (-3.014,-7.367,level,1),(-2.153,-8.614,.191,2),(-1.164,-9.117,.11,1),
        (.566,-7.721,level,3),(1.478,-8.351,.246,2),(2.647,-7.407,level,1),
        (-5.173,-10.694,.031,2),(-3.987,-10.163,.031,1),(-1.999,-10.597,.031,2),
        (-.789,-10.244,.031,3),(1.164,-10.676,.031,2),(2.217,-11.681,.031,1),
        (5.674,-10.411,.031,3),(6.669,-10.219,.031,1),(-4.977,-11.714,.031,2),
        (3.443,-12.732,.031,1),(-3.156,-12.684,.031,3),(-.386,-11.937,.031,1),
        (-.876,-13.411,.031,2),(.734,-12.916,.031,3),(1.617,-13.841,.031,2),
        (13.389,-4.261,.018,2),(14.221,-6.383,.019,1),(15.146,-7.049,.024,3),
        (24.447,-1.878,.023,2),(24.116,-3.121,.023,1),(21.883,-5.711,.023,3),
        (19.771,-6.438,.024,2),(23.741,-9.339,.031,1),(24.819,-12.349,.032,2),
    ]
    paths = [(*world(x,v),z,n) for x,v,z,n in visitors]
    for i,v in enumerate((-21.6,-24.8,-27.1,-31.1,-36.41,-47.2,-52.1,-57.2,-64.4,
                          -74.3,-78.6,-86.7,-91.74,-104.3,-109.41)):
        u,y = avenue_spot(v,3.987*(-1 if i%3==1 or i%5==0 else 1))
        paths.append((*world(u,y),.013,1+i%3))
    strollers('Besucher',341,paths,('901f27','283c53','30443c','f9c244','525575',
              'aa653c','de4331','257e9e','f8e9cb','d8dce4'),scale=.351)


def rosebed(u,v,w,d,palette,z=.0,a=.0):
    if beside(*world(u,v)):
        return
    r = Random(round(u*714+v*521))
    b = city_parts()
    for i in range(round(14*w*d)+7):
        x,y = w*r.uniform(-.5,.5),d*r.uniform(-.5,.5)
        h = r.uniform(.157,.341)
        shoot(b,r,Vector((x,y,h*.54)),.211,h*.631,'linde',0,5)
        for j in range(9):
            t = 2.399*j
            y0 = y+r.uniform(.091,.247)*sin(t)
            x0 = x+r.uniform(.091,.247)*cos(t)
            z0 = h*r.uniform(.917,1.417)-.041
            m = r.choice(palette)
            p = Vector((x0,y0,z0))
            k = r.uniform(.03,.061)
            ring = [p+Vector((cos(q*pi/3),sin(q*pi/3),.061*(q%2)))*k for q in range(6)]
            cap = p+Vector((0.,0.,.961*k))
            for q in range(6):
                panel(b,[ring[q-1],ring[q],cap],m if q%2 else r.choice(palette))
    gather(b,roses,u,v,z,a)


def garden():
    pink = ('f15e73','ae2846','e54857','f8aba3')
    gold = ('ffa934','ffcf5a','b5521b','db6321')
    white = ('a6a7ee','eaf2e8','a3a4e4','eeefae')
    for s in (-1,1):
        rosebed(s*8.947,-9.217,2.783,.47,pink,.161)
        rosebed(s*8.219,-8.073,.286,1.069,white,.161)
        rosebed(s*4.686,-13.413,2.473,.571,gold,.029)
        rosebed(s*8.556,-13.636,2.683,.484,pink,.029)
        rosebed(24.363+s*2.263,-1.34,.723,1.431,pink)
    for u,v,w,a,palette in ((17.77,-5.656,1.714,.143,pink),
                             (17.446,-7.676,1.271,.043,white),
                             (23.814,-5.127,1.171,.117,gold),
                             (22.156,-9.374,1.549,1.117,pink),
                             (13.584,-11.093,1.847,.517,gold),
                             (-11.427,-10.794,1.836,1.107,pink)):
        rosebed(u,v,w,.556,palette,.007,a)
    for j,first in enumerate(crossings):
        stop = crossings[j+1] if j<3 else -119.
        delta = (first-stop-5.07)/(6 if j<3 else 5)
        for i in (0,2,4):
            for s in (-1,1):
                u,v = avenue_spot(first-2.63-delta*i,s*2.734)
                rosebed(u,v,1.471,.642,pink if i==0 else gold,.016,avenue_angle(v))


def corner(x,v,a,side,width,depth,storey,floors,style,rise,seed):
    """Shops face each cross street, with narrow projecting bays above."""
    b = city_parts()
    r = Random(seed+143)
    h = storey*floors
    trim = r.choice((jade,dark,russet,'blue',brick,'bottle'))
    cloth = r.choice(('be5627','446f5c','d8a447','db7541','983832'))
    bays = 7
    span = (depth-.361)/bays
    b.block(0,-.036,storey*.507,depth-.164,.094,storey*.976,trim)
    b.block(0,-.083,.079,depth,.137,.133,granite)
    for j in range(bays):
        p = span*(j-3)
        z = .013 if j==3 else .117
        pane(b,p,-.094,z,span-.046,storey*.737-z,
             r.choice((warm,'cool','curtain',glass,'honey')))
        b.block(p,-.096,storey*.629,span-.027,.031,.021,trim)
        if j==3:
            b.block(p,-.121,.216,.016,.061,.13,brass)
    b.block(0,-.136,storey,depth+.031,.251,.079,cream)
    for j in range(22):
        p = (j/22-.5)*(depth-.237)
        q = p+(depth-.237)/22
        mat = cloth if j%2 else cream
        panel(b,[(p,-.431,.671*storey),(q,-.431,.671*storey),
                 (q,-.116,.941*storey),(p,-.116,.941*storey)],mat)
        pane(b,.5*(p+q),-.431,.671*storey-.066,q-p,.066,mat)
    w = depth*.294
    for i in range(1,floors):
        z = i*storey
        b.block(0,-.111,z+.48*storey,w,.246,storey,cream)
        b.block(0,-.12,z+.084,w+.093,.311,.069,granite)
        for j in (-1,0,1):
            p = j*w*.297
            pane(b,p,-.244,z+storey*.231,w*.244,storey*.581,
                 r.choice(('cool','curtain','smoke',glass,blue)))
            b.block(p,-.254,z+storey*.676,w*.261,.024,.031,cream)
        for s in (-1,1):
            u = depth*.367*s
            b.block(u,-.093,z+.076,.771,.239,.077,granite)
            for j in range(7):
                b.block(u+(j-3)*.117,-.213,z+.164,.021,.029,.214,dark)
            b.block(u,-.214,z+.281,.773,.046,.041,trim)
            b.block(u,-.203,z+.237,.419,.122,.091,russet)
            for j in range(4):
                b.block(u+(j-1.49)*.106,-.221,z+.309,.127,.137,.067,
                        r.choice(('a93729','354d1e','6a7b26','c64236','ed9e5e')))
    b.block(0,-.126,h,w+.077,.343,.083,trim)
    if style=='gable':
        arch(b,0,-.049,h+.155,.329,rise*.419,.119,dark,7)
        archivolt(b,0,-.081,h+.036+rise*.419,.164,.119,.054,.094,cream,7)
        b.block(0,-.069,h+.136,.427,.119,.07,cream)
    sx,sv = rotate(x,v,a,side*width*.5,0.)
    place(b,'Eckladen',sx,sv,-.041,a+side*pi*.5)


def planting():
    """Hand the shared leaves and stems to Blender."""
    crowns.draw('Linden canopy • Stadtpark',0,0,0)['breeze'] = .397
    roses.draw('Linden canopy • Rosenparterre',0,0,0)['breeze'] = .193
    stems.draw('Baum • Stamm',0,0,0)


# The museum turns its back to the east. The Stadtpark climbs to the left of the
# headframe, Castroper Straße runs out to the right of it, past the stadium.
pond = -11.2,39.6,6.4,4.9
summit_lawn = -10.2,54.8
meadow = [(-39.,30.6),(-20.,27.),(-9.,24.8),(.4,25.2),(3.,33.),(1.8,44.),(.2,54.),(-5.,62.),
          (-15.,65.),(-27.,63.),(-37.,55.),(-44.,43.)]
east.hill(*summit_lawn,8.6,1.45,6.2)
open_ground = east.ground
pond_level = open_ground(*pond[:2])-.1


def behind_museum(x,d):
    return (d-plan[1])*cos(turn)-(x-plan[0])*sin(turn)


def inside(x,d):
    """True in the park, by counting the crossings of its outline."""
    hit = False
    for (a,b),(p,q) in zip(meadow,meadow[1:]+meadow[:1]):
        if (b > d) != (q > d) and x < a+(p-a)*(d-b)/(q-b):
            hit = not hit
    return hit


def shoreline(a,k=1.):
    x,d,w,l = pond
    k *= 1.+.1*sin(2.*a+.6)+.07*sin(3.*a-1.1)
    return x+k*w*cos(a),d+k*l*sin(a)


def bank(x,d):
    """0 in the middle of the pond and 1 at the water's edge."""
    p,q = (x-pond[0])/pond[2],(d-pond[1])/pond[3]
    a = atan2(q,p)
    return hypot(p,q)/(1.+.1*sin(2.*a+.6)+.07*sin(3.*a-1.1))


def shore(x,d):
    t = ease((1.85-bank(x,d))/.5)
    return open_ground(x,d)*(1.-t)+(pond_level+.05)*t


east.ground = shore


def bismarck_tower(h):
    """Three hexagonal terraces, a round shaft of Ruhr sandstone and a rotunda on the platform."""
    b = city_parts()
    stone,dark_stone = 'b8a27c','8d7b60'
    k = h/34.
    for z0,z1,r in ((-2.,2.6,13.8),(2.4,4.8,9.),(4.6,6.9,6.6)):
        lathe(b,0,0,[(z0*k,1.03*r*k),(z1*k,r*k)],dark_stone if r > 10. else stone,6,.26)
    lathe(b,0,0,[(6.6*k,5.*k),(8.*k,4.5*k),(24.*k,4.1*k)],stone,16)
    lathe(b,0,0,[(24.*k,4.1*k),(25.2*k,5.1*k),(27.*k,5.1*k),(27.*k,4.6*k)],stone,16)
    for i in range(12):
        a = i*pi/6
        b.block(4.35*k*cos(a),4.35*k*sin(a),20.8*k,.55*k,.55*k,4.4*k,dark_stone)
    for i in range(8):
        a = (i+.5)*pi/4
        b.vertical(2.5*k*cos(a),2.5*k*sin(a),26.*k,31.4*k,.42*k,stone,n=5)
    lathe(b,0,0,[(26.*k,1.5*k),(31.*k,1.5*k)],'5b5045',8)
    lathe(b,0,0,[(31.2*k,3.2*k),(32.4*k,3.3*k),(33.2*k,2.4*k),(34.*k,1.1*k)],stone,12)
    for z in (11.,15.,19.):
        for a in (-1.9,-1.2):
            x,y = 4.42*k*cos(a),4.42*k*sin(a)
            b.block(x,y,z*k,.6*k,.6*k,1.9*k,dark)
    return b


def arena(w,l,h):
    """Four straight stands under one roof, concrete ribs and a floodlight frame on every corner."""
    b = city_parts()
    def plot(s,z):
        a,c,k = .5*w-s,.5*l-s,max(.14,.72-.3*s)
        return [(x,y,z) for x,y in ((-a+k,-c),(a-k,-c),(a,-c+k),(a,c-k),
                                    (a-k,c),(-a+k,c),(-a,c-k),(-a,-c+k))]
    concrete,steel,white = 'cbc6bb','6d747b','ecebe6'
    rings(b,[plot(.46,-.4),plot(.46,.0),plot(.2,.72*h)],concrete,False)
    rings(b,[plot(.2,.72*h),plot(.2,.85*h)],'honey',False)
    rings(b,[plot(.2,.85*h),plot(-.05,.86*h),plot(-.05,.93*h),plot(1.28,1.08*h)],white,False)
    rings(b,[plot(1.28,1.08*h),plot(1.28,1.*h),plot(.32,.86*h)],steel,False)
    rings(b,[plot(.32,.86*h),plot(1.62,.14*h)],'2f63b8',False)
    b.face(plot(1.62,.14*h),'5d9444')
    for n,long,side in ((15,w-1.7,0),(11,l-1.7,1)):
        for i in range(n):
            t = (i/(n-1)-.5)*long
            for s in (-1,1):
                if side:
                    b.block(s*(.5*w-.16),t,.4*h,.3,.06,.86*h,white)
                else:
                    b.block(t,s*(.5*l-.16),.4*h,.06,.3,.86*h,white)
    beam_light = bd._spark('eef4ff',7.)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y = sx*(.5*w-.12),sy*(.5*l-.12)
            ax,ay = -sy*.707,sx*.707    # along the frame
            nx,ny = -sx*.05,-sy*.05     # towards the pitch
            for t in (-.3,.3):
                b.vertical(x+t*ax,y+t*ay,.0,2.5*h,.042,white,n=4)
            for z in (.9,1.3,1.62,2.05,2.48):
                b.tube((x-.3*ax,y-.3*ay,z*h),(x+.3*ax,y+.3*ay,z*h),.03,white,n=4)
            for i in range(3):
                for z in (1.72,1.94,2.16,2.38):
                    t = (i-1)*.18
                    p = [(x+(t+u)*ax+nx,y+(t+u)*ay+ny,(z+v)*h) for u,v in
                         ((-.07,-.07),(.07,-.07),(.07,.07),(-.07,.07))]
                    b.face(p,beam_light)
                    b.face([(q[0]-nx,q[1]-ny,q[2]) for q in p[::-1]],steel)
    return b


def express_hall(r):
    """The low round theatre beside the stadium, with a line of blue light under its roof."""
    b = city_parts()
    lathe(b,0,0,[(-.3,r),(.62,r)],'d5d8dc',12,.2)
    lathe(b,0,0,[(.62,1.03*r),(.74,1.03*r)],bd._spark('4f8dff',3.2),12,.2)
    lathe(b,0,0,[(.74,1.05*r),(.86,1.04*r),(1.2,.34*r),(1.32,.3*r),(1.36,.05*r)],'3d4d66',12,.2)
    b.block(0,-1.08*r,.24,.9*r,.4*r,.5,glass)
    return b


def university():
    """Ranks of long concrete slabs on the southern ridge, with the shell of the main hall."""
    b = city_parts()
    wall = bd.facade('a8a398',.24,.125,pane=(1.,.46),lit=.34)
    for y,z,xs in ((2.2,.66,(-3.3,-1.1,2.9)),(1.1,.33,(-4.2,-2.,2.,4.2)),(0.,.0,(-5.1,-2.9,1.2,3.4))):
        for x in xs:
            b.block(x,y,z+.36,1.72,.42,1.52,wall)
            b.block(x+.3,y,z+1.17,.62,.3,.13,'8f8c85')
    lathe(b,-.8,-.2,[(-.4,.62),(.1,.66),(.42,.34),(.5,.05)],'d9d4c8',10)
    return b


def planted_heap(w,l,h,steps,seed=1):
    """A spoil heap with green banks and a gravel berm on every step."""
    b,rng = city_parts(),Random(seed)
    phase = [rng.uniform(0.,2.*pi) for _ in range(3)]
    def ring(r,z):
        out = []
        for i in range(56):
            a = i*pi/28
            q = r*(1.+.05*sin(2.*a+phase[0])+.03*sin(3.*a+phase[1])+.018*sin(5.*a+phase[2]))
            out.append((.5*w*q*cos(a),.5*l*q*sin(a),z))
        return out
    bankside = [bd._matter(t,shade=.76,grain=1.1) for t in ('6b8347','78894b','5c7842')]
    r,step = 1.,.6/steps
    rings(b,[ring(1.12,-.5*h),ring(1.,.0)],bankside[1],False)
    for i in range(steps):
        rings(b,[ring(r,h*i/steps),ring(r-.7*step,h*(i+1)/steps)],bankside[i%3],False)
        r -= .7*step
        rings(b,[ring(r,h*(i+1)/steps),ring(r-.3*step,h*(i+1)/steps)],bd._matter('b3a68e',shade=.86),False)
        r -= .3*step
    rings(b,[ring(r,h),ring(.7*r,1.1*h),ring(.02,1.14*h)],bd._matter('8d9458',shade=.8,grain=1.3))
    return b


def stadtpark():
    """The boating pond with its jet, winding paths and the Bismarck tower on the highest lawn."""
    group('20  •  Stadtpark im Osten')
    rng = Random(1876)
    look = dict(haze=east.haze,sky=east.sky)
    grass = bd._matter('8b9f49',shade=.72,grain=.7,**look)
    gravel = bd._matter('e0cfae',shade=.88,pools=.3,**look)
    def turf(i,j):
        x,d = -47.+1.06*i,19.4+1.06*j
        low = .1 if bank(x,d) < 1.4 else .03 if inside(x,d) else .09
        return xyz(x,d,shore(x,d)-low)
    grid_mesh('Stadtpark • Wiesen',52,45,turf,grass)
    b = city_parts()
    edge = [[(*p,pond_level+z) for p in (shoreline(i*pi/40,k) for i in range(80))]
            for k,z in ((1.,-.05),(1.,.03),(1.035,.05),(1.5,.05))]
    b.face([(*shoreline(i*pi/40,1.01),pond_level) for i in range(80)],bd._wet(east.haze,east.sky,'2c5866'))
    # Seen from above the outline runs counterclockwise, so the rows go outwards to face up.
    rings(b,edge[2::-1],bd._matter('b9ad96',shade=.8,**look),False)
    rings(b,edge[:1:-1],grass,False)
    b.draw('Stadtpark • Gondelteich',0,0,0)

    walks = [
        [shoreline(i*pi/12,1.26) for i in range(25)],
        [(4.4,24.6),(.6,26.8),(-2.6,30.),(-3.4,34.8)],
        [(-10.8,46.4),(-14.6,49.),(-14.,52.8),(-12.,54.)],
        [(-8.4,54.),(-5.2,55.4),(-1.6,52.2),(.8,47.4),(4.,46.)],
        [(-19.4,40.4),(-25.2,42.8),(-31.8,40.6),(-41.,43.4)],
        [(-17.8,34.8),(-23.6,31.8),(-31.,34.),(-37.6,31.8)],
        [(-14.6,49.),(-21.6,54.6),(-29.6,52.2),(-38.,53.4)],
        [(-10.6,56.6),(-12.2,60.4),(-18.,64.8)],
        [(-3.4,38.),(-1.2,42.6),(-3.6,46.4),(-9.6,46.8)],
    ]
    for points in walks:
        way = bd._walk(points,.9)
        east._strip(way,-.34,.34,.045,gravel,'Wege')
        for x,d,u,v in way[2::3]:
            east.spark(x-.5*v,d+.5*u,1.)

    parts = bismarck_tower(3.8)
    x,d = summit_lawn
    east.put(parts,x,d,.2,name='Bismarckturm',flood=.4,clear=.1)

    # The jet of the pond is up to 22 m high.
    b = city_parts()
    spray = surface('Fontäne','eef5f7',.4,glow=.12)
    x,d = pond[0]+1.5,pond[1]+.4
    lathe(b,x,d,[(pond_level-.05,.04),(pond_level+1.1,.05),(pond_level+1.8,.1),
                 (pond_level+2.15,.06),(pond_level+2.3,.01)],spray,7)
    lathe(b,x,d,[(pond_level+1.95,.09),(pond_level+1.3,.15),(pond_level+.7,.12)],spray,9,caps=False)
    lathe(b,x,d,[(pond_level+.005,.55),(pond_level+.05,.3)],spray,14)
    for u,v,a,tone in ((-3.2,-.9,.3,'c8412f'),(-4.4,.8,-.5,'f0ece2'),(-1.6,-2.2,.9,'e8b440'),
                       (3.6,-1.2,-.2,'f0ece2'),(2.6,2.3,.6,'3d73a8')):
        hull = [(pond[0]+u+p*cos(a)-q*sin(a),pond[1]+v+p*sin(a)+q*cos(a)) for p,q in
                ((-.3,-.12),(.22,-.12),(.42,0.),(.22,.12),(-.3,.12))]
        rings(b,[[(*p,pond_level+z) for p in hull] for z in (-.02,.15)],tone)
    b.draw('Stadtpark • Fontäne',0,0,0)

    # Round rose garden between the pond and the rise.
    b = city_parts()
    middle = -6.2,48.8
    for r,n,tones in ((.45,3,('e8b13c','f0e6cf')),(.95,8,('d8455a','ef8f9b','c23048','f2d9a0')),
                      (1.45,12,('e8742f','d8455a','f0c9b8','b52c48'))):
        for i in range(n):
            a,c = (i+.16)*2.*pi/n,(i+.84)*2.*pi/n
            quad = [(q*cos(t),q*sin(t)) for q,t in ((r-.11,a),(r+.11,a),(r+.11,c),(r-.11,c))]
            z = shore(middle[0]+r*cos(a),middle[1]+r*sin(a))
            rings(b,[[(middle[0]+p,middle[1]+q,z+h) for p,q in quad] for h in (-.25,.1)],
                  bd._matter(rng.choice(tones),shade=.55,grain=6.,**look))
    b.draw('Stadtpark • Rosengarten',0,0,0)
    # The dairy bar by the water, a favourite café.
    b = city_parts()
    b.block(0,0,.3,1.5,.95,.8,'white')
    for i in range(5):
        pane(b,(i-2)*.27,-.485,.14,.19,.4,'honey')
    rings(b,[[(s*x,s*y,z) for x,y in ((-.95,-.7),(.95,-.7),(.95,.7),(-.95,.7))]
             for s,z in ((1.,.68),(1.02,.74),(.3,1.16))],'slate')
    east.put(b,-1.6,35.,.25,name='Milchhäuschen',clear=.1)

    everywhere = [p for points in walks for p in bd._walk(points,.9)]
    crowd = []
    for _ in range(4000):
        if len(crowd) > 165:
            break
        x,d = rng.uniform(-45.,4.),rng.uniform(24.6,66.)
        near_pond = bank(x,d)
        if not inside(x,d) or near_pond < 1.12 or behind_museum(x,d) < 14.9:
            continue
        if 1.18 < near_pond < 1.36 or min(hypot(x-p[0],d-p[1]) for p in everywhere) < .72:
            continue
        if hypot(x-summit_lawn[0],d-summit_lawn[1]) < 1.9 or hypot(x-middle[0],d-middle[1]) < 2.1:
            continue
        if hypot(x+1.6,d-35.) < 1.5 or any(hypot(x-a,d-c) < 1.05 for a,c in crowd):
            continue
        # Open lawns between groups, and nothing tall between the museum and the water.
        group_here = sin(.31*x+1.3)+sin(.37*d-.6)+.8*sin(.23*(x+d)+2.)
        front = d < 35.6 and -20. < x < -3.
        if rng.random() > (.16 if front else .95 if group_here > .35 else .13):
            continue
        r = rng.uniform(.6,1.02)*east.size(d)*(.5 if front else 1.)
        if near_pond < 1.2 and d < pond[1]:
            r *= .5
        crowd.append((x,d))
        east.tree(x,d,r)


def horizon():
    """The eastern districts and Castroper Straße, then the hills above the Ruhr."""
    group('21  •  Nach Osten')
    rng = east.rng

    def quarter(x,d):
        kind = rng.choice(('quarter','quarter','villas') if d < 38. else
                          ('villas','quarter','villas','park','estate') if d < 58. else
                          ('villas','estate','copse','industry','villas','quarter') if d < 76. else
                          ('copse','villas','copse','park','villas'))
        # Blocks of flats only at the sides, away from the towers of the skyline.
        return 'villas' if kind == 'estate' and -10. < east.lens.see(x,d,.0)[0] < 11. else kind
    east.avenue([(23.,20.),(16.4,29.),(13.2,39.),(12.9,50.),(13.2,62.),(10.6,76.),(4.,96.)],2.1)
    east.put(arena(7.6,6.,1.2),8.,55.4,-.16,name='Ruhrstadion',flood=.3)
    east.reserve(8.,50.8,9.6,3.6)
    east.put(express_hall(2.),17.2,58.6,.2,name='Starlight-Halle')
    east.put(bd.church(3.,1,wall='c4b28f',roof='4c5058',cap='4c5058',head='pyramid',nave=.85),
             *east.spot(-3.6,.4215),.6,name='St. Vinzentius Harpen',flood=.25)
    east.put(bd.headframe(2.7,tone='66756f'),*east.spot(8.5,.4165),.5,name='Robert Müser')
    east.fill(quarter,walls=('f1ead8','ead9b6','dfe3dc','e8cfae','cfd8d2','dcbd9c','b4705a'),
              roofs=('4b5561','5a6471','3f4954','6a5d5c','8d4d3e'),
              trees=('4f6d35','67833d','3f5d33','86984a','7a4432'),floors=(3,3,4),leafy=.5,lit=.3,
              lamps=0,slabs=(4,5,5,6),paving='a39a8e',apron=.5,
              where=lambda x,d: behind_museum(x,d) > 15.2 and not inside(x,d))
    east.stats()

    def far(parts,name,u,top,d,a=0.,**look):
        x,z = east.lens.at(u,top,d)
        bd.put(parts,name,x,d,z,a,paint=True,**look)
    bd.hills('Ardey',[(-31,.42),(-23,.3),(-14,.38),(-6,.3),(0,.42),(5,.75),(10,1.25),(15,1.7),(20,1.95),(26,1.7),(31,1.8)],
             d=134.,foot=.4105,haze=.52,detail=.6)
    ridge = bd.hills('Querenburg',[(-31,.0),(-4,.0),(3,.12),(8,.42),(12,.8),(16,1.),(21,.86),(31,.5)],
                     d=112.,foot=.4115,haze=.3,detail=.6)
    x,d,z = ridge.crest(15.6)
    # The crest hides the foot of the slabs.
    bd.put(university(),'Ruhr-Universität',x,d+1.4,z-.62,-.06,haze=.2,paint=True)
    far(planted_heap(11.,9.,1.7,3,4),'Halde Schwerin',-13.8,.4105,106.,haze=.22)
    b = city_parts()
    for i in range(24):
        a = i*pi/12
        b.vertical(1.25*cos(a),1.*sin(a),.0,.62,.03,'c9ced3',n=4)
    far(b,'Sonnenuhr',-13.8,.3905,106.,haze=.1)
    for u,h in ((-19.3,3.2),(-17.6,2.9),(-9.9,2.6)):
        far(bd.turbine(h,angle=.5*u),'Windrad',u,.4085,116.,haze=.3)


landscape()
frame()
hall()
lettering()
grounds()
annex()
planetarium()
exhibits()
roofscape()
roadbed()
autos()
terraces()
behind()
park()
allee()
rambles()
garden()
planting()
stadtpark()
horizon()
