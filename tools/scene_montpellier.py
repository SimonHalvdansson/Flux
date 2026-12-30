"""Place de la Comédie, Montpellier. The oval and the Three Graces.

The opera clock and its winged allegories look across the fountain towards
the Esplanade. The rounded corner of the Lonjon building and the wrought
iron café galleries frame the plaza, with a spill of colour onto the tramway.
Beyond the roofs lie the lagoons, Mont Saint-Clair and the Gardiole.

In front lies the promenade on a summer evening: the old carousel, a juggler, a
bandstand, a long basin with jets, book and flower stalls, players of boules and
a café under tall planes. The things are those of the real promenade, but where
they stand here is invented.
"""
from math import atan2, hypot, radians, tau
from random import Random
from civic import arch, archivolt, frieze, lathe, palm_stem, polygon, rings, strollers
from city_districts import District
from hillside import Batch, TreeSpan, aim_camera, foliage, key, moments
import numpy as np

pitch = 15.
distance = 1.996*focus
eye = radians(pitch)
aim_camera(xyz(.0,-distance*cos(eye),5.8+distance*sin(eye)),pitch,551)
import backdrop as bd  # reads the camera

turn = -.1534
origin = 4.741,3.317
basin = -7.684,-15.617
water_radius = 4.317
street = .076


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def world(u,v):
    return rotate(*origin,turn,u,v)


def point(u,v,z):
    return xyz(*world(u,v),z)


def place(b,name,u=.0,v=.0,z=.0,a=.0):
    return b.draw(name,*world(u,v),z,a+turn)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,v,z,w,h,m):
    panel(b,[(x-w*.5,v,z),(x+w*.5,v,z),(x+w*.5,v,z+h),(x-w*.5,v,z+h)],m)


def wire(b,pts,r,m,n=5):
    for p,q in zip(pts,pts[1:]):
        b.tube(p,q,r,m,n=n)


def wash(name,p,q,power,size,tint='ffc98d'):
    ob = lamp(name,point(*p),power,size,tint,point(*q))
    for frame,phase in moments:
        dim = dict(day=.0,evening=.147,dusk=.933,night=1.,dawn=.473)
        key(ob.data,'energy',power*dim[phase],frame)


def egg(b,x,v,z,w,h,m,n=7,aspect=.891):
    lathe(b,x,v,[(z+t*h,w*k) for t,k in
                 ((-.961,.287),(-.539,.856),(.03,1.),(.741,.671),(.977,.217))],
          m,n,stretch=aspect)


def ball_top(b,x,v,z,w,m):
    lathe(b,x,v,[(z,.137*w),(z+w*.153,w*.169),(z+w*.211,w*.099),
                 (z+w*.391,w*.094),(z+w*.436,w*.171),(z+w*.571,w*.197),
                 (z+w*.631,w*.163),(z+w*.763,w*.057),(z+w*.837,w*.037)],m,9)
    egg(b,x,v,z+w*.883,w*.091,w*.117,m)


sand = 'Castries'
limestone = 'Pierre de Beaulieu'
gold = 'Feuille d’or'
pearl = 'Nacre'
ivory = 'Ivoire'
champagne = 'Calcaire'
tint = 'Bistre'
slate = 'Ardoises'
zinc = 'Zinc'
bronze = 'Bronze'
iron = 'Ferronnerie'
oak = 'Chêne'
stone = 'Pavés'
curtain = 'Rideau'
smalt = 'Vitrail'
bulb = 'Bec de gaz'
surface(sand,'edd0a9',.729,texture=('bd9971',(7,8,9),.021))
city_bond(surface(limestone,'f1cf9c',.741,texture=('b18969',(7,9,7),.013)),True)
surface(gold,'e5b454',.263,.67,('885024',(6,9,11),.009))
surface(pearl,'fff3dd',.609,texture=('d7d0bf',(7,9,11),.009))
surface(ivory,'fff1ce',.736,texture=('dbc29f',(9,8,9),.019))
surface(champagne,'ddbc97',.711,texture=('a77e61',(6,5,9),.024))
surface(tint,'92725b',.737,texture=('574135',(6,9,9),.017))
surface(slate,'505369',.483,.234,('232437',(7,9,14),.013))
surface(zinc,'738294',.414,.449,('43505c',(7,9,9),.007))
surface(bronze,'896242',.421,.487,('35241b',(9,7,9),.007))
surface(iron,'363239',.463,.371,('171721',(7,8,9),.013))
surface(oak,'693520',.587,texture=('351c11',(8,6,.911),.011))
surface(stone,'cebaa9',.743,texture=('917a70',(11,9,11),.019))
surface(curtain,'be7f51',.334,.279,('503529',(9,8,2),.006),.197)
surface(smalt,'694239',.317,.246,('202534',(7,7,2),.007),.157)
surface(bulb,'ffdb83',.287,glow=4.717)


def landscape():
    group('06  •  L’Écusson')
    def ground(i,j):
        # The town takes over behind the stage door.
        x = (i-98)*.871
        back = min(19.,origin[1]+(14.4+(x-origin[0])*sin(turn))/cos(turn))
        return xyz(x,-162.+(back+162.)*j/194,street)
    grid_mesh('Road bed',196,194,ground,stone)


def rail(b,x,v,z,width,h,*,stonework=False):
    n = round(width/(.267 if stonework else .146))
    rail_m = ivory if stonework else iron
    b.block(x,v,z+h,width+.097,.171 if stonework else .059,.077 if stonework else .041,rail_m)
    b.block(x,v,z+.037,width+.067,.154 if stonework else .047,.071,rail_m)
    for i in range(n+1):
        u = x+width*(i/n-.5)
        if stonework:
            lathe(b,u,v,[(z,.059),(z+.144*h,.079),(z+.447*h,.063),
                          (z+.746*h,.037),(z+h,.061)],sand,6)
        else:
            b.block(u,v,z+h*.5,.031,.034,h,iron)
            if i%3==0:
                b.vertical(u,v,z+h,z+h+.059,.031,bronze,n=5)


def tympanum(b,x,v,z,w,h,m=ivory):
    for j,paint in enumerate((m,champagne,sand)):
        width = w*(.5-.077*j)
        bottom = z+.087*h*j
        polygon(b,[(x-width,bottom),(x+width,bottom),(x,z+h*(1.-.104*j))],
                v-.037*j,.153,paint)
    b.block(x,v-.034,z,w+.084,.269,.089,m)
    for s in (-1,1):
        b.tube((x,v-.044,z+h),(x+s*.51*w,v-.044,z),.059,m,n=6)


def ionic(b,x,v,z,h,r):
    lathe(b,x,v,[(z,r*1.337),(z+.031*h,r*1.34),(z+.051*h,r),
                 (z+.071*h,r*1.139),(z+.117*h,r),(z+.821*h,r*.861),
                 (z+.844*h,r*.974),(z+.88*h,r*.921),(z+.951*h,r*1.316)],ivory,12)
    for j in range(7):
        a = (j-3)*pi/7
        b.tube((x+r*.967*sin(a),v-r*.967*cos(a),z+.106*h),
               (x+r*.843*sin(a),v-r*.843*cos(a),z+.817*h),.017,champagne,n=4)
    for s in (-1,1):
        b.tube((x+s*.883*r,v-r*.191,z+.919*h),
               (x+s*.883*r,v-r*1.073,z+.919*h),r*.396,sand,n=9)
        b.tube((x+s*.883*r,v-r*1.049,z+.919*h),
               (x+s*.883*r,v-r*1.16,z+.919*h),r*.17,tint,n=7)
    b.block(x,v,z+h*.971,r*2.861,r*2.671,h*.057,ivory)


def pilaster(b,x,v,z,h,w):
    b.block(x,v,z+h*.5,w,.261,h,sand)
    b.block(x,v-.129,z+h*.419,w*.759,.047,h*.717,champagne)
    b.block(x,v-.164,z+h*.419,w*.547,.031,h*.661,sand)
    for t,k in ((.043,1.21),(.126,1.09),(.811,1.177),(.879,1.061),(.976,1.391)):
        b.block(x,v-.039,z+t*h,w*k,.411,h*.051,ivory)
    for i in (-1,0,1):
        b.tube((x+i*w*.161,v-.13,z+.839*h),
               (x+i*w*.317,v-.214,z+.943*h),w*.116,champagne,w*.071,n=6)


def shell(b,x,v,z,k,m):
    for j in range(-4,5):
        a = j*.269
        b.tube((x,v,z),(x+.44*k*sin(a),v-.051*k,z+.379*k*cos(a)),
               .021*k,m,.069*k,n=6)
    egg(b,x,v-.039*k,z,.149*k,.124*k,sand)


def grand_window(b,x,v,z,w,h):
    """Fanned iron tracery above the four tall panes of the foyer."""
    r = w*.5
    spring = z+h-r
    arch(b,x,v,z,w,h,r,'reveal',16)
    for i,m in enumerate((smalt,curtain,'honey',smalt)):
        u = x+(i-1.5)*w/4
        pane(b,u,v-.027,z+.047,w*.236,spring-z-.083,m)
        if i:
            b.block(u-w/8,v-.048,(spring+z)*.5,.041,.059,spring-z,bronze)
    for i in range(10):
        a,c = i*pi/10,(i+1)*pi/10
        p = x,v-.026,spring
        q = x+.981*r*cos(a),v-.026,spring+.981*r*sin(a)
        t = x+.981*r*cos(c),v-.026,spring+.981*r*sin(c)
        panel(b,[p,q,t],curtain if i in (1,6,7) else smalt)
        b.tube((x,v-.073,spring),(q[0],v-.073,q[2]),.021,bronze,n=5)
    for t in (.0,.113,.691,.777,1.):
        b.block(x,v-.071,z+(spring-z)*t,w,.077,.041 if t else .094,bronze)
    for rr in (.327,r-.067):
        archivolt(b,x,v-.094,spring,rr,rr,.043,.064,bronze,12)
    for s in (-1,1):
        b.block(x+s*(r+.093),v-.083,z+(spring-z)*.5,.169,.211,spring-z+.111,ivory)
        b.block(x+s*(r+.091),v-.177,spring,.276,.257,.131,champagne)
    for i in range(15):
        archivolt(b,x,v-.186,spring,r,r,.177,.201,
                  ivory if i%3 else sand,2,pi*(i+.017)/15,pi*(i+.987)/15)
    archivolt(b,x,v-.164,spring,r+.181,r+.181,.066,.221,champagne,16)
    polygon(b,[(x-.09,z+h-.049),(x+.09,z+h-.049),(x+.147,z+h+.289),
               (x-.147,z+h+.289)],v-.221,.327,ivory)


def doors(b,x,v,z,w,h):
    b.block(x,v-.033,z+h*.5,w+.139,.177,h+.177,champagne)
    pane(b,x,v-.131,z,w,h,oak)
    for i in range(4):
        u = x+(i-1.5)*w*.25
        pane(b,u,v-.151,z+.367,w*.196,h*.553,'honey' if i!=1 else curtain)
        b.block(u,v-.171,z+.197,w*.191,.041,.247,bronze)
        b.block(u,v-.191,z+.197,w*.151,.021,.171,oak)
        b.block(u,v-.171,z+h*.876,w*.207,.049,h*.154,smalt)
        b.block(u,v-.214,z+h*.876,.027,.043,h*.157,gold)
        b.block(u+.199,v-.184,z+.413*h,.026,.017,.216,gold)
    b.block(x,v-.217,z+h*.781,w,.127,.077,sand)
    b.block(x,v-.144,z+h+.084,w+.401,.386,.131,ivory)
    for s in (-1,1):
        b.block(x+s*(w*.5+.133),v-.104,z+h*.5,.217,.191,h+.119,ivory)
        b.block(x+s*(w*.5+.133),v-.151,z+.139,.281,.283,.287,sand)


pitch_x = 3.427
arch_width = 2.291
floor = 3.613
foyer = 4.063
crown = 8.096
attic = 9.181


def opera():
    group('07  •  Opéra Comédie')
    b = city_parts()
    b.block(.0,6.779,crown*.5,18.997,11.776,crown,limestone)
    b.block(.0,.683,attic*.5,11.596,1.414,attic,sand)
    for j in range(7):
        w = 11.487-.147*j
        b.block(.0,-2.171+.314*j,.039+.133*j,w,.341,.237,champagne)
        b.block(.0,-2.196+.314*j,.139+.133*j,w,.336,.071,ivory)
    for i in range(8):
        z = .223+.419*i
        b.block(.0,-.046,z,11.913,.131,.387,limestone if i%2 else sand)
    for i in (-1,0,1):
        x = pitch_x*i
        doors(b,x,-.149,.971,2.103,2.027)
        shell(b,x,-.234,3.114,.826,ivory)
        grand_window(b,x,-.077,foyer,arch_width,3.556)
        rail(b,x,-.643,foyer-.281,2.647,.437,stonework=True)
        for s in (-1,1):
            u = x+s*1.261
            b.block(u,-.677,foyer-.114,.263,.267,.641,sand)
            b.block(u,-.683,foyer+.191,.314,.347,.091,ivory)
            b.block(u,-.43,floor-.217,.26,.567,.317,champagne)
    for i in (-1.5,-.5,.5,1.5):
        x = i*pitch_x
        pilaster(b,x,-.123,foyer-.171,crown-foyer+.097,.47)
        ionic(b,x,-.533,foyer-.219,crown-foyer+.164,.246)
        b.block(x,-.196,1.743,.596,.311,3.399,sand)
        for j in range(6):
            b.block(x,-.351,.396+j*.491,.653,.229,.463,ivory if j%3 else sand)
    for z,w,d,h,m in ((3.49,11.931,.966,.191,champagne),(3.617,12.18,1.191,.13,ivory),
                      (3.713,11.991,1.041,.103,sand),(8.073,11.984,1.131,.217,ivory),
                      (8.231,12.117,1.217,.133,champagne),(8.429,12.187,1.391,.257,sand),
                      (8.641,12.474,1.671,.151,ivory),(8.807,12.279,1.393,.091,champagne)):
        b.block(.0,-.149,z,w,d,h,m)
    for j in range(36):
        x = (j-17.5)*.331
        b.block(x,-.857,8.543,.146,.164,.113,ivory)
    rail(b,.0,-.537,8.849,11.476,.607,stonework=True)
    place(b,'Opéra • Grand Foyer')
    b = city_parts()
    for s in (-1,1):
        x = s*7.731
        b.block(x,.763,4.069,3.487,.634,8.143,sand)
        for j in range(8):
            b.block(x,.391,.217+.407*j,3.543,.141,.373,sand if j%2 else limestone)
        for z in (floor-.137,floor,crown+.039,crown+.234):
            b.block(x,.394,z,3.761,.551,.153,ivory)
        for side in (-1,1):
            u = x+1.491*side
            pilaster(b,u,.331,floor,crown-floor,.464)
            b.block(u,.346,1.71,.53,.294,3.459,ivory)
            b.block(u,.124,1.857,.513,.283,2.74,sand)
            ball_top(b,u,.311,crown+.706,1.037,ivory)
        doors(b,x,.27,.491,1.557,2.481)
        for j in range(4):
            b.block(x,-.827+.317*j,.011+j*.123,2.961,.34,.267,champagne)
        grand_window(b,x,.317,4.163,1.397,2.473)
        b.block(x,.171,6.844,1.957,.37,.151,ivory)
        tympanum(b,x,.017,6.947,2.173,.647)
        shell(b,x,-.091,7.011,.831,ivory)
        rail(b,x,.039,3.797,1.891,.463)
        rail(b,x,.39,crown+.311,3.296,.677,stonework=True)
    place(b,'Opéra • Travées')
    for x in (-pitch_x,.0,pitch_x):
        wash('Opéra • Perron',(x,-.637,3.116),(x,-1.031,.37),9.631,.846)
    for x in (-5.177,-1.72,1.714,5.167):
        wash('Opéra • Foyer',(x,-1.071,4.247),(x,-.117,6.137),19.37,.73)


clock_z = 9.747


def allegory(b,s):
    """A pair of perched messengers either side of the clock."""
    def p(x,h,v=.0):
        return s*x,v-.464,h+9.041
    for i in range(5):
        b.tube(p(1.393,.812,.084),p(1.94+.183*i,1.743-.117*i,.151),
               .154,ivory,.039,n=7)
    b.tube(p(1.589,.287),p(1.327,.974),.256,sand,.186,n=9)
    egg(b,*p(1.313,1.176),.163,.199,ivory)
    egg(b,*p(1.369,1.27,.063),.177,.133,sand)
    b.tube(p(1.591,.357),p(2.397,.216),.289,ivory,.176,n=7)
    for j in range(3):
        b.tube(p(1.537,.27-.053*j,-.194),p(2.671+.207*j,.513-.173*j,-.107),
               .161,sand,.042,n=6)
    wire(b,[p(1.44,.841),p(1.827,.693,-.133),p(1.99,.274,-.1)],.09,ivory)
    wire(b,[p(1.281,.793),p(1.164,1.147,-.137),p(.866,1.32,-.187)],.079,ivory)


def clock():
    b = city_parts()
    z = clock_z
    b.block(.0,-.159,9.207,5.063,.811,.697,sand)
    b.block(.0,-.196,9.47,6.817,.95,.179,ivory)
    for s in (-1,1):
        allegory(b,s)
        for x in (3.417,5.39):
            b.block(s*x,-.457,9.227,.476,.547,.823,ivory)
            b.block(s*x,-.457,9.596,.616,.603,.141,champagne)
            ball_top(b,s*x,-.46,9.66,.867,ivory)
    for y,r,m in ((-.578,.983,sand),(-.694,.841,ivory),(-.739,.739,iron),
                  (-.786,.697,gold),(-.807,.649,pearl)):
        b.tube((.0,-.3,z),(.0,y,z),r,m,n=32)
    for i in range(12):
        a = i*pi/6
        b.tube((.512*sin(a),-.834,z+.512*cos(a)),(.626*sin(a),-.834,z+.626*cos(a)),
               .038 if i%3 else .056,bronze,n=4)
    for a,r in ((-1.063,.371),(.919,.513)):
        b.tube((-.073*sin(a),-.857,z-.073*cos(a)),(r*sin(a),-.857,z+r*cos(a)),
               .053,iron,.031,n=6)
    b.tube((.0,-.84,z),(.0,-.947,z),.088,gold,n=9)
    shell(b,.0,-.529,10.59,.846,ivory)
    place(b,'Opéra • Les Renommées')
    wash('Opéra • Horloge',(.0,-1.72,8.957),(.0,-.764,10.271),15.137,1.31)
    wash('Opéra • Lyre',(.0,.617,11.79),(.0,1.517,12.816),7.917,1.217)


def mansard(b,x,d,rows,trim):
    frieze(b,x,d,rows,slate)
    for s in (-1,1):
        for a in (-1,1):
            wire(b,[(x+s*w*.491,d+a*depth*.491,z+.06) for z,w,depth in rows],
                 .066,trim)
    steps = round(rows[0][1]/.857)
    for j in range(1,steps):
        wire(b,[(x+w*(j/steps-.5),d-depth*.5,z+.031) for z,w,depth in rows],
             .023,zinc)


def roof():
    b = city_parts()
    b.block(.0,6.691,8.134,19.213,12.314,.34,ivory)
    b.block(.0,6.661,8.33,19.12,12.137,.136,champagne)
    b.block(.0,6.661,8.413,19.327,12.331,.161,zinc)
    mansard(b,.0,5.926,[(8.349,13.319,11.757),(9.832,13.013,11.14),
                         (10.811,12.23,10.363),(11.669,10.897,9.017)],zinc)
    b.block(.0,5.926,11.681,11.09,9.143,.227,slate)
    b.block(.0,5.926,11.799,11.264,9.23,.096,zinc)
    rail(b,.0,1.407,11.843,10.801,.333)
    for s in (-1,1):
        ball_top(b,s*5.231,1.393,11.874,.767,ivory)
        mansard(b,s*7.997,6.713,[(8.451,3.071,11.787),(9.197,2.346,11.463),
                                  (9.48,1.607,10.897)],zinc)
    # The return of the pediment is a long, low-pitched hipped roof.
    frieze(b,.0,5.819,[(11.788,10.487,8.329),(12.871,.143,4.467)],zinc)
    polygon(b,[(-5.173,11.832),(5.173,11.832),(.0,12.866)],1.732,1.983,slate)
    for s in (-1,1):
        for j in range(7):
            line = 1.779+1.179*j
            b.tube((s*5.21,line,11.847),(.0,3.483+.674*j,12.891),.026,slate,n=4)
    tympanum(b,.0,1.616,11.813,10.414,1.159,sand)
    for j in range(-5,6):
        h = .743-.127*abs(j)
        egg(b,.771*j,1.54,11.847+.417*h,.33,h*.47,ivory)
    for s in (-1,1):
        wire(b,[(.0,1.623,12.767),(s*.367,1.623,13.073),(s*.207,1.623,13.393),
                (s*.336,1.623,13.667)],.069,gold)
    for j in range(-2,3):
        b.vertical(.081*j,1.623,12.847,13.43,.021,gold,n=5)
    b.block(.0,1.623,13.437,.627,.117,.093,gold)
    place(b,'Opéra • Toit de scène')
    for s in (-1,1):
        b = city_parts()
        for j in range(7):
            u = (j-3)*1.636
            for z,h in ((.471,2.43),(4.06,2.971)):
                arch(b,u,-.043,z,1.014,h,.507,'reveal')
                arch(b,u,-.054,z+.056,.876,h-.139,.461,curtain if j%3 else smalt)
                archivolt(b,u,-.139,z+h-.507,.509,.509,.084,.173,sand)
                b.block(u,-.075,z+.481*h,.049,.067,h-.121,bronze)
                b.block(u,-.115,z+h-.507,1.179,.083,.057,ivory)
                b.block(u,-.091,z,1.19,.23,.126,ivory)
        for z in (3.317,3.617,7.817):
            b.block(.0,-.067,z,11.977,.216,.14,ivory)
        place(b,'Opéra • Rue Molière',9.499*s,6.779,.0,s*pi*.5)
    clock()


lagoon = 'Fontaine'
current = 'Fontaine • Jet'
ripple = 'Fontaine • Carré'
surface(lagoon,'78b9c4',.188,.237,('205068',(4,4,12),.034),.151)
surface(current,'dbfafe',.176,.221,('7fcbdb',(12,12,8),.01),.547)
surface(ripple,'89bcbf',.24,.183,('417d93',(5,8,8),.027),.251)


def grace(x,v,z,a,s):
    """Pleated gowns, pinned hair and the raised arms linking the three figures."""
    b = city_parts()
    outline = [(.0,.33,.0),(.319,.256,.041),(.61,.19,-.008),(.994,.273,-.067),
               (1.32,.174,.011),(1.614,.237,.038),(1.747,.211,.0)]
    rows = []
    for h,r,c in outline:
        rows.append([(s*c+r*cos(j*pi/7),.813*r*sin(j*pi/7),h) for j in range(14)])
    rings(b,rows,pearl)
    for j in range(7):
        pts = [(s*c+r*sin(j*.436-1.493+.246*h),-.791*r*cos(j*.436-1.493+.246*h),h)
               for h,r,c in outline[:5]]
        wire(b,pts,.031,ivory,4)
    b.tube((.0,.0,1.646),(-s*.044,-.011,1.906),.126,pearl,.089,n=8)
    egg(b,-s*.056,-.037,1.991,.163,.211,pearl,9,1.063)
    egg(b,-s*.04,.027,2.077,.181,.157,ivory,9,1.07)
    egg(b,.043*s,.187,2.114,.116,.109,ivory)
    egg(b,-s*.136,-.141,1.983,.04,.061,pearl)
    for sign in (-1,1):
        q = sign*.569,-.081,1.677+.194*sign*s
        b.tube((sign*.173,.0,1.627),q,.117,pearl,.071,n=7)
        p = sign*.607,.257,1.833+.17*sign*s
        b.tube(q,p,.081,pearl,.059,n=7)
        egg(b,*p,.073,.089,ivory)
    place(b,'Les Trois Grâces • Carrare',x,v,z,a)


def pedestal():
    b = city_parts()
    lathe(b,.0,.0,[(.471,1.99),(.673,2.017),(.783,1.773),
                   (1.137,1.673),(1.197,1.711),(1.239,1.63)],champagne,28)
    lathe(b,.0,.0,[(1.196,1.689),(1.353,1.846),(1.457,1.85)],lagoon,28)
    lathe(b,.0,.0,[(1.381,.977),(1.784,.903),(2.64,.529),(2.749,.637),
                   (2.873,.783),(2.973,.797)],ivory,16)
    lathe(b,.0,.0,[(2.881,.817),(3.019,.963),(3.164,.967),(3.233,.81)],pearl,24)
    r = Random(757)
    for j in range(14):
        a = j*pi/7
        for radius,z,width,h in ((1.843,.791,.429,.496),(.953,1.697,.423,.531),
                                 (.657,2.363,.276,.427)):
            egg(b,radius*cos(a),radius*sin(a),z+r.uniform(-.16,.11),width,
                h*r.uniform(.791,1.3),r.choice((champagne,limestone,tint,sand)))
        for i in range(r.randint(2,4)):
            t = a+.061*i
            p = [(d*cos(t),d*sin(t),z) for d,z in
                 ((1.813,1.437),(1.964,1.319),(2.113,.986),(2.197,.5))]
            wire(b,p,r.uniform(.021,.073),r.choice((ripple,current)),5)
    for i in range(3):
        a = i*2*pi/3+.163
        x,v = basin
        grace(x+.377*sin(a),v-.377*cos(a),3.217,a,1 if i!=1 else -1)
    place(b,'Les Trois Grâces • Rocailles',*basin)


def fountain():
    group('08  •  La fontaine d’Antoine')
    b = city_parts()
    radius = water_radius
    lathe(b,.0,.0,[(.048,radius+.327),(.214,radius+.327),(.276,radius+.193),
                   (.347,radius+.17),(.43,radius-.036),(.526,radius-.046)],sand,56)
    lathe(b,.0,.0,[(.512,radius-.126),(.561,radius-.126)],lagoon,56)
    for i in range(48):
        a = (i+.016)*pi/24
        c = (i+.988)*pi/24
        rows = [[(d*cos(t),d*sin(t),z) for d,t in ((r0,a),(r1,a),(r1,c),(r0,c))]
                for z,r0,r1 in ((.319,radius-.373,radius-.016),(.621,radius-.331,radius),
                                (.667,radius-.43,radius+.049),(.783,radius-.434,radius+.053))]
        rings(b,rows,ivory if i%3 else sand)
    for j in range(8):
        a = j*pi/4+.174
        for sign in (-1,1):
            u,v = 3.781*cos(a+sign*.17),3.781*sin(a+sign*.17)
            x,d = 1.427*cos(a-sign*.413),1.427*sin(a-sign*.413)
            pts = []
            for i in range(13):
                t = i/12
                p = u+(x-u)*t,v+(d-v)*t,.546+.899*t+1.093*(4*t*(1-t))
                pts.append(p)
            wire(b,pts,.037,current)
            b.vertical(u,v,.537,.67,.073,bronze,n=6)
            for i in range(4):
                r = 3.62-.24*i
                t = a+(.113-.064*i)*sign
                egg(b,r*cos(t),r*sin(t),1.106+.097*i,.036,.057,current,5)
        if j%2:
            dx,dv = cos(a),sin(a)
            wash('Ressac',(basin[0]+2.846*dx,basin[1]+2.846*dv,1.063),
                 (basin[0]+1.52*dx,basin[1]+1.52*dv,1.533),8.241,.974,'63ccff')
            wash('Margelle',(basin[0]+4.26*dx,basin[1]+4.26*dv,.413),
                 (basin[0]+4.941*dx,basin[1]+4.941*dv,.161),5.137,1.047,'86d9ff')
    place(b,'Les Trois Grâces • Calandons',*basin)
    pedestal()
    x,d = basin
    wash('Carrare',(x-.937,d-1.61,3.51),(x,d,4.916),17.614,1.017,'ffe2b6')


lonjon = -16.771,-11.413
corner_radius = 3.337
cornice = 9.751
drum_z = 10.21
crest_z = 13.971


def balcony(b,a,c,r,z,h,n):
    for i in range(n+1):
        t = a+(c-a)*i/n
        b.vertical(r*sin(t),-r*cos(t),z,z+h+.036,.026,iron,n=4)
        if i:
            for k in (.036,h):
                b.tube((r*sin(t),-r*cos(t),z+k),
                       (r*sin(t-(c-a)/n),-r*cos(t-(c-a)/n),z+k),.028,iron,n=5)


def french_window(b,x,v,z,w,h,g,detail=0):
    b.block(x,v-.037,z+.493*h,w+.237,.117,h+.147,ivory)
    pane(b,x,v-.104,z,w,h,'reveal')
    pane(b,x,v-.119,z+.039,w*.893,h-.076,g)
    b.block(x,v-.137,z+h*.519,.047,.037,h*.919,oak)
    for t in (.37,.706):
        b.block(x,v-.14,z+h*t,w*.927,.039,.037,oak)
    b.block(x,v-.1,z+.013,w+.259,.247,.089,pearl)
    if detail:
        b.block(x,v-.074,z+h+.063,w+.367,.301,.117,ivory)
        if detail==2:
            tympanum(b,x,v-.191,z+h+.171,w+.349,.266)
        elif detail==3:
            archivolt(b,x,v-.198,z+h+.121,w*.513,.17,.087,.164,ivory)


def pavilion():
    group('09  •  Immeuble Lonjon')
    b = city_parts()
    r = corner_radius
    lathe(b,.0,.0,[(.056,r),(cornice,r)],limestone,32,pi/32)
    for z,width,height,m in ((.097,.086,.111,champagne),(2.137,.214,.107,sand),
                              (2.31,.417,.137,ivory),(4.371,.137,.123,ivory),
                              (6.161,.139,.121,ivory),(6.273,.417,.113,sand),
                              (8.077,.103,.139,champagne),(9.673,.119,.136,sand),
                              (9.81,.221,.117,ivory),(9.934,.161,.137,champagne),
                              (10.037,.289,.131,ivory),(10.147,.337,.11,zinc)):
        b.vertical(.0,.0,z,z+height,r+width,m,n=32)
    for z in (2.431,6.369):
        balcony(b,-.267,1.81,r+.373,z,.48,48)
    dome = [(drum_z,3.614),(10.63,3.491),(11.141,3.54),(11.947,3.316),
            (12.673,2.946),(13.139,2.461),(13.627,1.621),(crest_z,.81)]
    lathe(b,.0,.0,dome,slate,40)
    for i in range(16):
        a = (i-.5)*pi/8
        wire(b,[((k+.027)*sin(a),-(k+.027)*cos(a),z) for z,k in dome],
             .037,zinc)
    lathe(b,.0,.0,[(13.797,.83),(13.943,.901),(14.11,.91),(14.157,.581),
                   (14.211,.533),(14.289,.594)],zinc,16)
    lathe(b,.0,.0,[(14.297,.316),(14.973,.316)],smalt,10)
    for i in range(8):
        a = i*pi/4
        b.vertical(.453*cos(a),.453*sin(a),14.239,14.96,.071,ivory,n=7)
    lathe(b,.0,.0,[(14.916,.614),(15.014,.669),(15.097,.53),(15.396,.241),
                   (15.457,.103)],slate,16)
    ball_top(b,.0,.0,15.437,.873,gold)
    place(b,'Lonjon • Le Scaphandrier',*lonjon)
    x,v = lonjon
    wash('Lonjon • Lucarnes',(x+1.957,v-3.826,10.417),(x+.131,v-2.477,12.413),
         17.361,1.817,'ffce97')
    for i in range(-1,6):
        a = i*pi/8
        b = city_parts()
        for j,z in enumerate((2.491,4.531,6.447,8.264)):
            h = (1.347,1.269,1.186,.929)[j]
            m = ('cool',smalt,curtain,'amber','smoke','honey')[(i+j*2)%6]
            french_window(b,.0,-r,z,.676,h,m,3-j if j<3 else 1)
        arch(b,.0,-r-.036,.164,1.077,1.801,.38,'smoke')
        archivolt(b,.0,-r-.174,1.585,.53,.38,.099,.141,ivory)
        for j in (-1,0,1):
            pane(b,.311*j,-r-.073,.246,.263,1.374,'honey' if j else smalt)
        if i%2==0:
            z = 11.387
            b.block(.0,-3.231,11.157,.969,1.067,.933,slate)
            b.tube((.0,-2.909,z),(.0,-3.747,z),.563,ivory,n=18)
            b.tube((.0,-3.646,z),(.0,-3.779,z),.449,'reveal',n=16)
            b.tube((.0,-3.747,z),(.0,-3.811,z),.379,'smoke',n=16)
            archivolt(b,.0,-3.841,z,.416,.416,.069,.147,gold,18,.0,2*pi)
            b.block(.0,-3.844,z,.041,.06,.767,sand)
            for s in (-1,1):
                b.block(s*.461,-3.604,z-.376,.146,.243,.666,ivory)
            b.block(.0,-3.647,z-.637,1.371,.331,.119,ivory)
            shell(b,.0,-3.811,z+.457,.701,ivory)
        place(b,'Lonjon • Fenêtres',*lonjon,.0,a)


butter = 'Salon de thé'
canvas = 'Banne'
rouge = 'Tentures'
bottle = 'Volets'
tiles = 'Tuile canal'
surface(butter,'f6ca87',.777,texture=('ca925b',(7,7,11),.024))
surface(canvas,'fff6de',.754,texture=('dfc5a2',(6,6,4),.021))
surface(rouge,'b34b33',.746,texture=('64231d',(5,7,9),.019))
surface(bottle,'426565',.721,texture=('203837',(6,7,9),.021))
surface(tiles,'d98158',.771,texture=('964534',(11,8,5),.031))


def awning(b,x,z,w,m,reach,striped):
    count = round(w/.376)
    for j in range(count):
        u = x+w*(j/count-.5)
        x2 = x+w*((j+1)/count-.5)
        coat = canvas if striped and j%2 else m
        panel(b,[(u,-reach,z-.316),(x2,-reach,z-.316),
                 (x2,-.057,z),(u,-.057,z)],coat)
        b.block((u+x2)*.5,-reach,z-.393,w/count,.037,.174,coat)
    for s in (-1,1):
        u = x+.486*w*s
        b.tube((u,-.121,z-.947),(u,-reach+.044,z-.337),.027,iron,n=5)
        b.tube((u,-.116,z-.036),(u,-reach,z-.319),.021,iron,n=5)
    b.block(x,-reach+.123,z-.433,w-.12,.047,.061,bulb)


def boulevard(u,v,a,w,depth,h,bays,wall,shade,*,wing=False):
    """Rows of shopfronts, wrought iron galleries and slate dormers."""
    rng = Random(round(301*u+91*v))
    b = city_parts()
    b.block(.0,depth*.5,(h+.03)*.5,w,depth,h-.03,wall)
    step = w/bays
    courses = (2.441,4.507,6.433,8.217) if wing else (2.389,4.364,6.269)
    b.block(.0,depth*.5,h-.033,w+.171,depth+.167,.23,ivory)
    b.block(.0,depth*.5,h+.167,w+.369,depth+.331,.134,champagne)
    b.block(.0,depth*.5,h+.283,w+.4,depth+.391,.111,ivory)
    for i,z in enumerate(courses):
        wide = i in (0,2)
        b.block(.0,-.081,z-.184,w,.489 if wide else .213,.109,champagne)
        b.block(.0,-.122,z-.069,w,.617 if wide else .266,.113,ivory)
        if wide:
            rail(b,.0,-.403,z,w-.194,.443)
        for j in range(bays):
            x = (j+.5)*step-w*.5
            g = rng.choice((smalt,'honey','cool','cool','smoke',curtain,'amber'))
            tall = (.997 if i==3 else 1.291)
            width = .727 if wing else .857
            french_window(b,x,-.013,z+.079,width,tall,g,(2 if j%2 else 3) if i==0 else 1)
            if i==1 and j%2==0:
                rail(b,x,-.373,z+.067,width+.307,.367)
                b.block(x,-.211,z+.04,width+.441,.447,.11,ivory)
            if not wing and step>1.473:
                for sign in (-1,1):
                    b.block(x+sign*.599,-.131,z+.069+.5*tall,.243,.053,tall,bottle)
    for i in range(bays):
        x = (i+.5)*step-w*.5
        pane(b,x,-.047,.137,step-.173,1.924,'reveal')
        for j in (-1,0,1):
            pane(b,x+(step-.218)*j/3,-.071,.347,(step-.296)/3,1.369,
                 'honey' if j else curtain)
        b.block(x,-.131,.214,step-.053,.126,.27,oak)
        b.block(x,-.131,1.713,step-.066,.126,.109,oak)
        b.block(x,-.118,1.941,step-.069,.121,.314,shade)
        b.block(x-.5*step,-.126,1.137,.206,.286,2.149,ivory)
    awning(b,.0,2.111,w-.186,shade,1.533 if wing else 1.811,not wing)
    if wing:
        mansard(b,.0,depth*.5,[(h+.311,w+.079,depth+.057),
                                (h+1.847,w-.647,depth-1.161),
                                (h+2.216,w-1.411,depth-2.417)],zinc)
        for j in range(0,bays,2):
            x = (j+.654)*step-w*.5
            b.block(x,.315,h+.991,.98,.891,1.157,slate)
            french_window(b,x,-.163,h+.481,.593,.923,'cool')
            tympanum(b,x,-.351,h+1.543,1.219,.311)
    else:
        frieze(b,.0,depth*.5,[(h+.319,w+.33,depth+.357),
                               (h+1.419,w-2.871,.164)],tiles)
        b.block(.0,depth*.5,h+1.447,w-2.764,.19,.127,'terracotta')
    for s in (-1,1):
        x = s*w*.327
        b.block(x,depth*.483,h+1.439,.631,.531,2.499,wall)
        b.block(x,depth*.483,h+2.704,.751,.669,.113,sand)
        b.vertical(x,depth*.483,h+2.753,h+3.061,.153,tiles,n=7)
    place(b,'Comédie • Façades',u,v,.0,a)
    for sign in (-1,1):
        x,d = rotate(u,v,a,sign*w*.263,-1.037)
        wash('Terrasse',(x,d,1.513),(x,d,.193),9.117,1.379)


def streets():
    x,d = lonjon
    boulevard(x-6.1,d-corner_radius,.0,12.2,7.917,cornice,8,limestone,canvas,wing=True)
    boulevard(x+corner_radius,d+5.623,pi*.5,11.246,4.781,cornice-.117,7,limestone,canvas,wing=True)
    boulevard(x-17.76,d-corner_radius+.231,.0,11.12,7.601,8.434,7,butter,rouge)
    boulevard(x-28.571,d-corner_radius-.12,.0,10.481,8.731,8.11,6,sand,bottle)
    boulevard(25.623,-21.138,.0,12.613,7.406,7.96,7,butter,rouge)
    boulevard(37.467,-21.041,.0,11.027,7.341,8.247,7,limestone,bottle)
    boulevard(49.236,-21.173,.0,12.419,7.571,8.137,7,sand,bottle)
    boulevard(19.376,-6.031,-pi*.5,15.31,6.97,7.87,9,limestone,rouge)
    side = city_parts()
    for i in range(4):
        for j in range(4):
            x = (j-1.5)*1.794
            french_window(side,x,.0,.369+i*1.984,.816,1.311,
                          'cool' if (i+j)%2 else curtain,1)
        side.block(.0,-.131,.232+i*1.984,7.319,.377,.107,ivory)
    place(side,'Comédie • Angle',19.287,-17.435,.0,-pi*.5)


hall = District('Halles Laissac',791,.116)
galleries = District('Fabre',339,.081)


def surrounding_roofs():
    group('10  •  Rue Boussairolles')
    r = Random(567)
    r.getrandbits(42272)
    for depth,zone,extent in ((10.477,hall,((-64.,-11.793),(13.317,56.316))),
                              (3.796,galleries,((-59.237,-11.477),(12.147,56.397))),
                              (-3.171,galleries,((-57.177,-18.777),))):
        for left,right in extent:
            u = left
            while u<right-2.263:
                w = min(right-u,r.uniform(4.473,7.49))
                d = depth+r.uniform(-.611,.773)
                h = r.uniform(4.367,7.351)
                _,back = world(u+.5*w,d)
                if back>13.996:
                    u += w+.217
                    continue
                zone.house(*world(u+.5*w,d),.041,w,5.047,h,4,
                           r.choice((ivory,champagne,sand,butter,'cream')),
                           r.choice((tiles,'redtile','tile','slate')),turn+r.uniform(-.111,.117),
                           style='hip',rise=r.uniform(.83,1.316),bays=4,
                           dormers=r.random()<.266,chimneys=r.randrange(3),trim=ivory)
                u += w+r.uniform(.079,.617)


peach = 'Marbre rose'
clay = 'Bordure'
setts = 'Granite'
surface(peach,'d9b99e',.759,texture=('95796b',(8,8,7),.017))
surface(clay,'c7aa99',.743,texture=('85685b',(11,11,4),.012))
surface(setts,'a1928c',.796,texture=('665859',(9,11,7),.021))


def stripe(b,x,v,z,l,w,a,m):
    panel(b,[(*rotate(x,v,a,l*u*.5,w*t*.5),street+z)
             for u,t in ((-1,-1),(1,-1),(1,1),(-1,1))],m)


def ellipse(b,x,v,z,wx,wv,width,count,colours):
    for i in range(count):
        def p(j,r):
            a = 2*pi*j/count
            return x+(wx+r)*cos(a),v+(wv+r)*sin(a),street+z
        panel(b,[p(i,.0),p(i,width),p(i+1,width),p(i+1,.0)],colours[i%len(colours)])


def square():
    """Paving inlays trace the long oval. Fan courses lead to the central basin."""
    group('11  •  L’Œuf')
    b = city_parts()
    for i in range(123):
        stripe(b,.0,-153.37+i*1.279,.002,124.133,.039,.0,clay)
    for i in range(84):
        stripe(b,-59.847+i*1.416,-76.139,.0027,156.737,.036,pi*.5,clay)
    for i in range(22):
        stripe(b,.0,-124.41+i*5.613,.0036,133.,.136,.0,peach)
    for j in range(19):
        stripe(b,-54.+6.741*j,-76.237,.004,164.941,.174,pi*.5,peach)
    for k,width,palette in ((.0,.137,(setts,)),(.141,.383,(peach,peach,sand,peach)),
                            (.534,.149,(setts,)),(1.21,.307,(clay,peach)),
                            (1.76,.126,(pearl,)),(1.89,.467,(setts,clay,clay))):
        ellipse(b,-1.87,-18.371,.005,10.737+k,13.361+k,width,128,palette)
    for j in range(3):
        ellipse(b,*basin,.007,4.773+j*.269,4.773+j*.269,.249,72,
                (clay,peach,peach,stone) if j==1 else (setts,clay))
    ellipse(b,*basin,.008,5.731,5.731,.171,96,(peach,sand))
    for j in range(32):
        a = j*pi/16
        stripe(b,basin[0]+6.277*cos(a),basin[1]+6.277*sin(a),
               .009,.726,.087,a,clay)
    for u in (-29.617,-18.137,19.663,31.273):
        for v in (-23.456,-33.471):
            ellipse(b,u,v,.008,1.866,1.866,.253,32,(setts,clay))
    place(b,'Ground cover • L’Œuf')


leaves = {
    'plane': ('263419','425322','758323','96a543','c8b854'),
    'elm': ('163121','284627','48632e','799338','a8b549'),
    'cypress': ('102419','1a3020','214128','395722','577d29'),
    'laurel': ('1d341e','3b512e','5b6c3e','829353','a8ac62'),
    'pink': ('58203b','962749','c8284d','ea4459','ff9694'),
}
crowns = {name:[foliage('Écusson • '+h,h,texture=(colours[max(i-1,0)],(7,8,9),.024))
                for i,h in enumerate(colours)] for name,colours in leaves.items()}


def spray(b,p,w,h,m,r,detail=False):
    palette = crowns[m]
    rings_v = []
    for i,(t,k) in enumerate(((-.942,.377),(-.367,.914),(.394,.986),(.84,.617),(.99,.241))):
        pts = []
        for j in range(7):
            a = 2*j*pi/7+.317*i
            radius = w*k*r.uniform(.739,1.247)
            pts.append(p+Vector((radius*cos(a),radius*sin(a),h*(t+.146*cos(3*a)))))
        rings_v.append(pts)
        if i:
            for j in range(7):
                panel(b,[before[j-1],before[j],pts[j],pts[j-1]],r.choice(palette[i-1:i+1]))
        before = pts
    panel(b,rings_v[0][::-1],palette[0])
    panel(b,rings_v[-1],palette[4])
    for j in range(8+round(44*detail)):
        a = j*2.399
        t = r.uniform(-.947,.981)
        reach = sqrt(1.-t*t)*w
        arm = Vector((reach*cos(a),reach*sin(a),h*t))
        root = p+arm*r.uniform(.717,1.083)
        perp = Vector((-sin(a),cos(a),r.uniform(-.371,.337)))*w*.331
        index = r.choice((0,1,2)) if t<0 else r.choice((1,2,3,4))
        fan = int(detail>=1 or (detail and j%3==0))
        for k in range(-fan,1+fan):
            base = root+perp*(.431*k)
            tip = base+(arm+perp*k+up*h*.413)*r.uniform(.183,.433)
            shade = min(4,index+r.randrange(2))
            panel(b,[base,base*.47+tip*.53-perp*.317,tip,base*.47+tip*.53+perp*.317],
                  palette[shade])


def tree(u,v,h,kind='plane',detail=1,*,well=False):
    x,d = world(u,v)
    if d < -131. or abs(x) > 46.8:
        return   # below or beside every view
    r = Random(round(u*1157+v*873+h*371))
    b,c = city_parts(),city_parts()
    stem = Vector((r.uniform(-.047,.047),r.uniform(-.061,.061),.377))*h
    b.tube((.0,.0,-.041),stem,h*.029,tint,h*.016,n=7)
    if kind=='cypress':
        for j in range(9):
            a = j*2.399
            t = j/8
            p = Vector((.04*cos(a),.04*sin(a),.167+.736*t))*h
            spray(c,p,h*(.111-.081*t*t),h*(.18-.073*t),kind,r)
    else:
        for j in range(8+4*detail):
            a = j*2.399
            t = j/(8+4*detail)
            k = h*r.uniform(.216,.307)*(1.-t**2)
            p = Vector((k*cos(a),k*sin(a),h*(.587+.271*t+r.uniform(-.077,.063))))
            fork = stem*.383+p*.617-up*.073*h
            c.tube(stem,fork,h*.014,tint,h*.008,n=5)
            c.tube(fork,p,h*.008,oak,h*.003,n=5)
            w,y = h*r.uniform(.143,.206),h*r.uniform(.116,.193)
            spray(c,p,w,y,kind,r,detail)
    if well:
        b.vertical(.0,.0,.0,.117,.734,champagne,n=12)
        b.vertical(.0,.0,.079,.121,.644,'earth',n=12)
        for i in range(11):
            a = 2*i*pi/11
            b.tube((.176*cos(a),.176*sin(a),.133),(.649*cos(a),.649*sin(a),.133),
                   .023,iron,n=4)
    place(b,'Platane • Écorce',u,v,street)
    ob = place(c,'Linden canopy • Platane',u,v,street)
    ob['breeze'] = .331


def luminaire(x,v,twins=False,power=None):
    b = city_parts()
    h = 2.46 if twins else 2.157
    lathe(b,.0,.0,[(.0,.167),(.076,.159),(.13,.113),(.631,.086),(.667,.116),
                   (.713,.071),(h-.107,.043),(h-.044,.084)],iron,7)
    b.vertical(.0,.0,.671,.718,.107,gold,n=7)
    for k in ((-.243,.243) if twins else (.0,)):
        if k:
            wire(b,[(.0,.0,h-.409),(k*.826,.0,h-.169),(k,.0,h-.049)],.041,iron)
            b.tube((.0,.0,h-.09),(k,.0,h-.057),.027,bronze,n=5)
        b.vertical(k,.0,h-.106,h+.027,.107,iron,.133,n=6)
        b.vertical(k,.0,h+.024,h+.349,.121,bulb,.183,n=6)
        b.vertical(k,.0,h+.354,h+.491,.217,iron,.059,n=6)
        b.vertical(k,.0,h+.484,h+.56,.051,bronze,.021,n=6)
    place(b,'Réverbère',x,v,street+.016)
    wash('Boulevard',(x,v,street+h-.116),(x,v-.679,street),
         power or (8.641 if twins else 4.476),.51,'ffb25e')


def amphora(x,v,h):
    b,c = city_parts(),city_parts()
    lathe(b,.0,.0,[(.0,.231),(.061,.271),(.313,.257),(.447,.359),(.531,.341),
                   (.611,.267),(.677,.307)],tiles,9)
    b.vertical(.0,.0,.664,.706,.301,champagne,n=9)
    r = Random(round(x*361-v*31))
    for j in range(6):
        a = j*2.399
        t = j/6
        p = Vector((.263*(1.-t)*cos(a),.241*(1.-t)*sin(a),.774+(h-.941)*t))
        spray(c,p,.303,.366,'laurel',r)
        if j>1:
            spray(c,p+up*.091,.197,.19,'pink',r)
    place(b,'Vase d’Anduze',x,v,street+.014)
    ob = place(c,'Linden canopy • Laurier-rose',x,v,street+.014)
    ob['breeze'] = .276


def brasserie(guests,x,v,tone,covered=False):
    b = city_parts()
    paint = crowd.choice(CHAIRS)
    b.vertical(.0,.0,.014,.079,.187,iron,.066,n=6)
    b.vertical(.0,.0,.051,.417,.046,iron,n=6)
    b.vertical(.0,.0,.409,.443,.297,sand,n=8)
    if covered:
        b.vertical(.0,.0,.43,1.877,.031,oak,n=6)
        for j in range(10):
            a = j*pi/5
            t = a+pi/5
            def tip(theta,z):
                return .956*cos(theta),.956*sin(theta),z
            p,q = tip(a,1.443),tip(t,1.443)
            panel(b,[p,q,(.0,.0,1.817)],canvas if j%2 else tone)
            panel(b,[p,tip(a,1.331),tip(t,1.331),q],tone)
            b.tube(p,(.0,.0,1.816),.013,canvas,n=4)
    else:
        b.vertical(.037,.0,.44,.556,.054,tiles,n=5)
        b.vertical(-.127,-.059,.44,.514,.051,pearl,n=6)
    for j in range(3):
        a = 2*j*pi/3+x
        u,d = .463*cos(a),.463*sin(a)
        b.vertical(u,d,.013,.237,.067,iron,.042,n=4)
        b.vertical(u,d,.231,.261,.149,paint,n=6)
        b.vertical(1.276*u,1.276*d,.201,.497,.047,paint,.104,n=5)
        if crowd.random()<.62:
            person(guests,*world(x+u,v+d),street+.016,a+pi+turn,'chair')
    place(b,'Café • Guéridon',x,v,street+.016)


def terrace():
    group('13  •  Cafés et jardins')
    guests = city_parts()
    for sign in (-1,1):
        luminaire(sign*5.487,-2.981,True)
        luminaire(sign*8.971,-1.787)
        amphora(sign*6.437,-1.836,1.411)
    for x,v in ((-11.597,-8.357),(-14.046,-15.991),(-13.917,-24.366),
                (8.713,-10.221),(11.433,-21.179),(7.493,-31.444),
                (-8.373,-32.431),(-18.734,-24.673),(-27.437,-24.113),
                (-37.179,-23.43),(-46.843,-23.561),(19.516,-27.386),
                (26.796,-27.571),(36.013,-27.937),(45.174,-28.919)):
        luminaire(x,v)
    for i in range(16):
        x = -18.836-i*2.173
        brasserie(guests,x,-16.977,bottle if i>10 else canvas,i%3!=2)
        if i%2:
            brasserie(guests,x+.21,-20.681,rouge)
        if i%4==1:
            amphora(x-.313,-21.911,1.316)
    for i in range(14):
        x = 19.813+2.311*i
        brasserie(guests,x,-23.726,rouge if i%4==2 else canvas,i%3!=1)
        if i%3:
            brasserie(guests,x,-26.469,bottle)
        if i%4==1:
            amphora(x+.587,-27.947,1.537)
    for j in range(6):
        brasserie(guests,17.116,-1.817-2.241*j,canvas,j%2==0)
    for x,v in ((-13.163,-21.817),(-21.273,-29.017),(-8.931,-34.437),
                (6.311,-31.936),(11.776,-15.916),
                (-3.947,-9.571),(1.167,-6.931)):
        amphora(x,v,1.247)
    guests.draw('Café • Clients',0,0,0)


summer = ('ebc780','296074','a23c24','d6d9d2','d89a42','405866','733336',
          'f5dfbf','6b752e','cb5665','425457','a4764a','59677b','f5bd7b')


def visitors():
    paths = [(-3.24,-3.168,2),(.063,-3.791,3),(4.473,-4.31,2),
             (-7.619,-2.496,2),(7.477,-2.219,1),(-10.277,-1.019,1),
             (-4.647,-6.517,3),(2.947,-8.277,1),(4.369,-8.827,2),
             (7.447,-6.173,2),(9.779,-9.463,1),(-10.769,-5.787,1),
             (-11.281,-6.231,2),(-10.391,-9.961,2),(-12.391,-12.236,1),
             (-8.761,-10.411,1),(-6.317,-10.617,2),(-2.481,-12.493,2),
             (.197,-17.39,1),(-2.716,-15.713,1),(-.146,-12.037,2),
             (5.391,-12.893,2),(6.673,-13.631,1),(11.381,-15.,2),
             (3.47,-17.84,2),(4.733,-17.761,1),(8.723,-18.07,3),
             (-14.437,-17.917,2),(-12.497,-17.137,1),(-11.139,-19.973,2),
             (-9.436,-20.541,1),(-5.674,-20.343,3),(-3.46,-19.137,2),
             (-14.819,-22.7,2),(-.014,-24.49,2),(5.971,-21.333,2),
             (7.036,-22.43,1),(11.483,-24.917,2),(-8.009,-26.081,2),
             (-9.184,-28.136,2),(-3.341,-30.246,3),(5.973,-27.316,2),
             (13.471,-27.927,3),(-17.74,-27.017,2),(2.677,-31.112,1),
             (7.613,-29.119,1),(-11.374,-33.544,3),(.489,-35.967,2)]
    r = Random(111)
    for v in (-22.614,-27.154,-33.363):
        for x in (-43.14,-33.3,-26.9,-22.7,-20.61):
            paths.append((x+r.uniform(-.697,.671),v+r.uniform(-.417,.579),r.randint(1,3)))
    for u in (14.887,16.146):
        for v in (-3.237,-10.41,-14.343,-18.31,-22.911):
            paths.append((u+r.uniform(-.239,.241),v+r.uniform(-.731,.657),r.randint(1,2)))
    for u in (22.674,27.331,32.731,35.719,42.331):
        for v in (-28.76,-34.773):
            paths.append((u+r.uniform(-.376,.491),v+r.uniform(-.531,.716),r.randint(1,3)))
    groups = [(*world(x,d),street+.017,n) for x,d,n in paths]
    strollers('Promenade • Matinée',493,[p for p in groups if all(hypot(p[0]-x,p[1]-d)>r for (x,d),r in
                                         ((manege_at,4.2),(juggling,4.3)))],summer,1.013)


route = .0,-43.417
crossing = -.1691
cerulean = 'Méditerranée'
deep = 'Tramway'
chrome = 'Inox'
surface(cerulean,'316cb7',.313,.41,('153f89',(8,6,7),.004))
surface(deep,'233b69',.261,.327,('162237',(11,8,7),.011))
surface(chrome,'d1d3d4',.216,.623,('7a818f',(7,11,7),.004))


def track(x,v):
    return rotate(*route,crossing,x,v)


def tramway():
    group('14  •  Ligne 1')
    b = city_parts()
    stripe(b,.0,.0,.013,125.273,5.076,.0,clay)
    for sign in (-1,1):
        stripe(b,.0,sign*2.48,.017,125.183,.36,.0,sand)
        stripe(b,.0,sign*2.76,.018,125.941,.097,.0,setts)
        for j in (-1,1):
            v = sign*1.04+j*.394
            stripe(b,.0,v,.019,125.689,.167,.0,tint)
            stripe(b,.0,v,.022,125.69,.069,.0,zinc)
    for x in (-37.239,1.9,4.5,7.1,44.713):
        for j in range(10):
            stripe(b,x,(j-4.5)*.431,.018,2.21,.233,.0,sand)
    place(b,'Ground cover • Tramway',*route,.0,crossing)
    c = city_parts()
    for i in range(-3,4):
        x = i*19.417-2.7
        c.vertical(x,3.819,.019,3.969,.076,iron,.047,n=6)
        c.vertical(x,3.819,.017,.711,.13,bronze,.091,n=6)
        c.tube((x,3.817,3.773),(x,-1.337,3.417),.037,iron,n=5)
        c.tube((x,3.817,2.696),(x,1.846,3.629),.024,iron,n=5)
        for s in (-1,1):
            c.vertical(x,1.04*s,3.328,3.622 if s>0 else 3.466,.039,iron,n=5)
    for sign in (-1,1):
        c.tube((-61.7,sign*1.04,3.348),(64.,sign*1.04,3.348),.017,iron,n=4)
    place(c,'Caténaire',*route,street,crossing)


def swallow(b,x,v,z,k,s):
    for sign in (-1,1):
        points = [(x+k*s*a,z+sign*k*t) for a,t in
                  ((-.371,.009),(.24,-.041),(.671,.099),(.06,.057),(-.307,.26))]
        polygon(b,points if s*sign>0 else points[::-1],v,.009,pearl if sign>0 else chrome)


def daisy(b,x,v,z,k,j):
    """Big flowers for the second line."""
    tone = ('fbf6ea','f6cf52','e8779e','5fa8d3','7fb253','c8362f')[j%6]
    def leaf(a,r0,r1,w):
        return [(x+k*(r*cos(a)-u*sin(a)),z+k*(r*sin(a)+u*cos(a))) for r,u in ((r0,-.3*w),(.75*r1,-w),(r1,0),(.75*r1,w),(r0,.3*w))]
    for i in range(6):
        polygon(b,leaf(i*pi/3+.4*j,.16,.62,.2),v,.009,tone)
    polygon(b,[(x+.19*k*cos(i*pi/4),z+.19*k*sin(i*pi/4)) for i in range(8)],v-.006,.009,'f6cf52' if j%6!=1 else 'c8362f')


def cab(b,s,coat,dark):
    def section(x,v,h):
        return s*x,v,h
    for m,z0,z1,x0,x1,w0,w1 in ((dark,.171,.31,11.116,11.319,.614,.687),
                                (coat,.31,.819,11.319,11.357,.687,.661),
                                ('cool',.819,1.611,11.357,11.016,.661,.557),
                                (coat,1.611,1.817,11.016,10.811,.557,.583)):
        rows = []
        for z,x,w in ((z0,x0,w0),(z1,x1,w1)):
            ring = [section(a,v,z) for a,v in ((10.239,-.68),(x-.21,-w),
                    (x,-.821*w),(x+.081,.0),(x,.821*w),(x-.21,w),(10.239,.68))]
            rows.append(ring if s==1 else ring[::-1])
        rings(b,rows,m)
    for j in (-1,1):
        b.tube(section(11.39,j*.48,.796),section(11.061,j*.417,1.634),
               .031,coat,n=5)
        b.tube(section(11.327,j*.437,.597),section(11.46,j*.437,.576),
               .066,bulb if s==1 else rouge,n=7)
        b.tube(section(11.001,j*.699,1.391),section(11.103,j*.843,1.419),
               .054,iron,n=5)
    b.block(s*11.041,.0,1.661,.051,.641,.141,iron)
    b.block(s*11.084,.0,1.661,.039,.523,.057,'amber')
    b.block(s*11.337,.0,.379,.109,.537,.127,dark)


def carriage(at,lane,coat=cerulean,dark=deep,motif=swallow):
    b = city_parts()
    for i in range(-2,3):
        x = i*4.211
        b.block(x,.0,.679,3.976,1.381,.976,coat)
        b.block(x,.0,.303,3.991,1.41,.163,dark)
        b.block(x,.0,1.24,3.969,1.393,.79,iron)
        frieze(b,x,.0,[(1.607,4.013,1.411),(1.852,3.879,1.221)],coat)
        b.block(x,.047,1.913,2.147,.813,.171,zinc)
        for j in (-1,1):
            for k in (-1,1):
                u = x+1.217*j
                b.tube((u,k*.327,.18),(u,.53*k,.18),.173,iron,n=9)
        for j in range(5):
            u = x+(j-2)*.774
            m = ('smoke',curtain,'cool','smoke',smalt)[(i+j)%5]
            if j in (1,2):
                b.block(u,-.691,.913,.743,.05,1.382,dark)
                pane(b,u,-.726,.443,.641,1.076,m)
                b.block(u,-.733,.837,.67,.021,.043,coat)
            else:
                pane(b,u,-.719,.873,.677,.639,m)
                if (j+i)%3==1:
                    pane(b,u,-.726,1.462,.659,.036,'honey')
                if motif is swallow:
                    swallow(b,u,-.743,.51+.11*sin(j+i),.49,1)
                else:
                    for k in (-1,1):
                        motif(b,u+.19*k,-.743,.52+.09*k*sin(2.*j+i),.36+.06*sin(3*j+k),2*i+j+3*(k>0))
        b.block(x,-.701,1.621,3.951,.049,.039,chrome)
        if i<2:
            for k in range(4):
                b.block(x+2.007+k*.062,.0,1.023,.043,1.317,1.433,iron if k%2 else zinc)
    for s in (-1,1):
        cab(b,s,coat,dark)
        wire(b,[(-.886,s*.237,1.997),(.191,s*.237,2.613),
                (-.614,s*.237,3.243)],.031,iron)
    b.block(-.614,.0,3.291,.166,.979,.084,iron)
    place(b,'Comédie • Hirondelles',*track(at,lane),street+.017,crossing)
    for side in (-1,1):
        x,v = track(at+side*6.7,lane-.67)
        wash('Hirondelles',(x,v,1.439),(x,v-1.647,.34),4.437,.791,'ffcf81')


# People and furniture of the promenade. An adult stands one metre tall, like the strollers on the square.
crowd = Random(1891)
H = 1.
SKIN = ['a36643','c1845a','ebad87','875644','dca07a']
HAIR = ['49342a','322a23','c9a279','6b4a30','8f8a84']
TOPS = ['f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','f2c94e']
TROUSERS = ['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
RUGS = [('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8')]
CLOTHS = [('c23b3a','f8ecd6'),('2f5f9a','f4ead8'),('2f6b52','f6efdc'),('e2a53a','fff3d8'),('8d3a4c','f6e6e0'),('e1713a','fbefd9')]
CHAIRS = ['e4b72e','2f86a8','d9512f','5d9a4c','c94f7c','2f5f9a']
snow,cream,black = 'f7f3ea','fbf3e2','23252c'
# Legs, trunk and arms in units of the body's height, looking along x.
POSES = {
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'reach':([(0,.05,.48),(0,.07,0)],(0,.46,.02,.81),[(0,.13,.79),(.12,.12,1.08)]),
    'spread':([(0,.05,.48),(0,.09,0)],(0,.46,0,.81),[(0,.13,.79),(.05,.43,.88)]),
    'blow':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.07,.83)]),
    'squat':([(-.02,.06,.17),(.19,.09,.27),(.07,.09,0)],(-.02,.17,.12,.52),[(.1,.13,.5),(.3,.11,.27)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'play':([(0,.06,.27),(.25,.09,.27),(.26,.1,0)],(0,.25,.01,.62),[(.01,.13,.6),(.2,.12,.5)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Corner(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k = into,(x,y,z),k
        self.c,self.s = cos(a)*k,sin(a)*k
        self.size = k*getattr(into,'size',1.)

    def add(self,vs,fs,m):
        x,y,z = self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def near(f,x,d,z=0.,a=0.):
    """A frame for furniture, which is drawn for people .375 m tall."""
    return Corner(f,x,d,z,a,H/.375/getattr(f,'size',1.))


def person(f,u,v,w=0.,a=0.,pose='stand',h=H,top=None,legs=None,hat=None):
    g = Corner(f,u,v,w,a,h*crowd.uniform(.93,1.07)/getattr(f,'size',1.))
    leg,(x0,z0,x1,z1),(p,q) = POSES[pose]
    top,legs,skin = top or crowd.choice(TOPS),legs or crowd.choice(TROUSERS),crowd.choice(SKIN)
    if legs=='bare':
        legs = skin
    for s in (-1,1):
        k = s if pose=='walk' else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t,e = Vector((x1-x0,0,z1-z0)).normalized(),Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,hat or crowd.choice(HAIR),.05,n=5)
    return g


def child(f,u,v,w=0.,a=0.,pose='stand',**dress):
    return person(f,u,v,w,a,pose,crowd.uniform(.57,.72)*H,**dress)


def group_of(f,u,v,w,a,count,spread=.45*H):
    """A few people walking side by side, a child among them now and then."""
    for i in range(count):
        t = (i-(count-1)/2)*spread
        (child if i==2 else person)(f,u-t*sin(a)+crowd.uniform(-.1,.1),v+t*cos(a)+crowd.uniform(-.1,.1),w,
                                      a+crowd.uniform(-.2,.2),'walk')


def chat(f,u,v,w,count,r=.45*H):
    """People standing in a ring."""
    a = crowd.uniform(0,tau)
    for i in range(count):
        t = a+i*tau/count+crowd.uniform(-.3,.3)
        person(f,u+r*cos(t),v+r*sin(t),w,t+pi,crowd.choice(('stand','stand','point')))


def audience(f,x,d,z,r,a0,a1,count,rows=2):
    """People round a performer, the children sitting in front."""
    for i in range(count):
        t = a0+(a1-a0)*(i+crowd.uniform(.2,.8))/count
        k = i%(rows+1)
        q = r+.62*k+crowd.uniform(-.1,.12)
        u,v = x+q*cos(t),d+q*sin(t)
        if k==0:
            child(f,u,v,z,t+pi,'sit')
        else:
            (child if i%7==4 else person)(f,u,v,z,t+pi+crowd.uniform(-.2,.2),crowd.choice(('stand','stand','stand','reach')))


def blanket(f,u,v,w=0.,a=0.,count=3,kids=0):
    """People on a rug in the grass."""
    g = near(f,u,v,w,a)
    m,s = crowd.choice(RUGS)
    g.block(0,0,.007,.62,.5,.014,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0165,.05,.48,.005,s)
    for k,(i,j) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.36,-.24),(.4,-.14)][:count]):
        person(g,i,j,.02,pi/2-a+crowd.uniform(-1.2,1.2),'lie' if k==1 and crowd.random()<.45 else 'sit')
    for k in range(kids):
        child(g,.5+.2*k,.12-.3*k,0,crowd.uniform(0,tau),crowd.choice(['sit','stand']))
    g.block(.02,.13,.05,.1,.07,.07,'a9743f')
    g.vertical(-.02,-.03,.014,.1,.018,'4c6b3a',.01,5)


def dog(f,u,v,w=0.,a=0.,m='8a5a34',k=.47*H):
    g = Corner(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def parasol(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring = [(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q,c = ring[k],ring[k+1],m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,w,count=3,cloth=cream,a=0.,chair=None):
    """A small round table with four chairs, each table in one bright colour, and a candle."""
    paint = chair or crowd.choice(CHAIRS)
    f.vertical(u,v,w,w+.15,.016,iron,n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.016,'Ampoules',.02,n=5)
    for k in range(4):
        t = a+k*pi/2
        g = Corner(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.105,.115,.014,paint)
        for z in (.13,.17):
            g.block(-.062,0,z,.012,.115,.022,paint)
        for j in (-.05,.05):
            g.block(-.062,j,.1,.014,.014,.2,paint)
            g.block(.036,j,.04,.014,.014,.08,paint)
        if k<count:
            person(g,-.02,0,0,0,'chair')


def seat(f,u,v,w,a,count=2,l=.66):
    """A park bench looking along x."""
    g = near(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,iron)
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.21+.03,0,crowd.uniform(-.3,.3),'chair')


def bicycle(f,u,v,w,a,m,rider=True):
    g = Corner(f,u,v,w,a,.95*H)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


surface('Ampoules','ffe2ae',.3,glow=3.6)


def bulbs(f,p,q,count,sag,r=.06):
    """A string of bulbs that glow at night."""
    last = p
    for k in range(1,count+1):
        t = k/count
        now = tuple(i+(j-i)*t for i,j in zip(p,q))
        now = (*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.011,iron,n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],'Ampoules',5)
        last = now


taken = []


def free(x,d,r):
    """Claim a round spot unless somebody or something stands there already."""
    if any(hypot(x-a,d-b)<r+c for a,b,c in taken):
        return False
    taken.append((x,d,r))
    return True


# Planes, olives and palms: a spray of small leaves at the end of every branch, the light ones on top.
TINTS = ['6f9a3d','93b64c','b4cd60','d3e280','7b9b3b','a2ba4c','c1ce62','dde38a','708564','93a381','b1bd9b','d0d6ba',
         '4f7138','6f8f43','93aa52','b2be68','fbf4e6','d8323c','e8779e','f6cf52','f08a3a','9a78b4','a88752','8f7cc4']
PLANE,SYCAMORE,OLIVE,PALM = (0,1,2,3),(4,5,6,7),(8,9,10,11),(12,13,14,15)
WHITE,RED,PINK,YELLOW,ORANGE,VIOLET,STRAW,LAVENDER = range(16,24)


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m = foliage('Esplanade • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value = .47
    return m


leafage = Batch([leaf_tone(h) for h in TINTS])
twigs,trunks,wood = city_parts(),city_parts(),Random(1720)
BARK = ('e9e0c6','d6ccab','c9c5a2','a7a67f','8c8a66','e2d5b0','b8b08a')


def leafy(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u = 2.4*j+wood.uniform(-.4,.4),wood.uniform(-.9,1.)
        out,side = xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end = p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way = (out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        shade = tint[1:] if u>.02 else tint[:2]
        root,t = end-way,way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid = root.lerp(end,.5)+up*.07*size
        leafage.face([root,mid-t,end,mid+t],wood.choice(shade))
        for s in (-1,1):
            q = p.lerp(end,wood.uniform(.45,1.1))
            e = q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t = (e-q).cross(up).normalized()*size*.17
            m = q.lerp(e,.55)+up*.05*size
            leafage.face([q,m-t,e,m+t],wood.choice(shade))


def inner(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t = 2.4*j,(j+.5)/count
        w = wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side = xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        leafage.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def platane(x,d,h,tint=PLANE,wide=1.,clouds=8,sprays=20,n=12,z=street):
    """A tall plane: a trunk with flaking, spotted bark under a light crown of a few loose clouds."""
    row = TreeSpan(x,d,z,leafage,twigs)
    r,sides,levels = .019*h,9,10
    lean = wood.uniform(-.045,.045)*h
    def bark(k):
        t = k/levels
        w = r*(1.2-.42*t)*(1.+.35*max(0.,1.-5.*t))
        return [(x+lean*t*t+w*cos(i*tau/sides+.2*k),d+w*sin(i*tau/sides+.2*k),z-.05+.47*h*t) for i in range(sides)]
    for k in range(levels):
        a,b = bark(k),bark(k+1)
        for i in range(sides):
            j = (i+1)%sides
            trunks.face([a[i],a[j],b[j],b[i]],BARK[wood.randrange(7)])
    fork,turned = (x+.55*lean,d,z+.36*h),wood.uniform(0,tau)
    for j in range(clouds):
        t,a = j/(clouds-1),2.4*j+turned
        w = wide*h*(.235-.2*t)*wood.uniform(.75,1.2)
        q = h*wood.uniform(.1,.15)*(1.08-.2*t)
        c = x+lean+w*cos(a),d+w*sin(a),z+h*(.5+.34*t+wood.uniform(-.045,.045))
        knee = tuple(i+(j_-i)*.5 for i,j_ in zip(fork,(*c[:2],c[2]-.03*h)))
        twigs.tube(fork,knee,.011*h,BARK[j%3],.008*h,5)
        twigs.tube(knee,c,.008*h,BARK[2+j%3],.003*h,4)
        for k in range(sprays):
            u,e = 1.-1.5*(k+.5)/sprays,2.4*k+j
            m = q*sqrt(max(.05,1.-u*u))*wood.uniform(.85,1.12)
            leafy(xyz(c[0]+m*cos(e),c[1]+m*sin(e),c[2]+.86*q*u),.075*h*wide**.5,.05*h,tint,n,.026*h+.12)
        inner(c[0],c[1],c[2]-q,2*q,.4,.22,.86,24,tint,.031*h)
    row.finish()


def olive(x,d,h,z=street):
    """An old olive tree: a short, twisted trunk under a silver crown."""
    row = TreeSpan(x,d,z,leafage,twigs)
    for s in (-1,1):
        trunks.tube((x+.09*s*h*.3,d,z-.05),(x-.05*s*h*.4,d+.02*s,z+.2*h),.05*h,'8d8069',.036*h,6)
        trunks.tube((x-.05*s*h*.4,d+.02*s,z+.2*h),(x+.16*s*h,d-.03*s,z+.48*h),.036*h,'9a8c72',.016*h,5)
    for j in range(40):
        t,a = (j+.5)/40,2.4*j+wood.uniform(-.2,.2)
        w = h*.36*sin(pi*(.22+.72*t))*(1. if j%3 else .45)
        leafy(xyz(x+w*cos(a),d+w*sin(a),z+h*(.42+.5*t)),.13*h,.09*h,OLIVE,9,.05*h+.05)
    inner(x,d,z,h,.27,.46,.88,40,OLIVE,.07*h)
    row.finish()


surface('Date palm','9a7859',.813,texture=('63452e',(1.172,1.377,4.187),.061))
surface('Dry frond','927342',.781,texture=('6e5431',(1.417,1.513,3.661),.043))


def palm(x,d,h,count=25,z=street):
    """A feather palm. Each rib sweeps up out of the crown before it drops, the paired leaflets hang below."""
    row = TreeSpan(x,d,z,leafage)
    root = Vector((x,d,z-.044))
    tilt = Vector((wood.uniform(-.06,.06),wood.uniform(-.04,.04),1))*h
    top = root+tilt*.817
    palm_stem(trunks,root,tilt,.024*h)
    trunks.tube(top-tilt*.1,top+tilt*.04,.036*h,'Dry frond',.046*h,n=9)
    for j in range(count):
        t,u = 2.399*j+wood.uniform(-.17,.17),(j+.1)/count
        rise,drop = wood.uniform(.134,.21)+.33*u,.433-.169*u
        length = (.181+.16*sin((u+.2)*pi))*wood.uniform(.913,1.117)
        body = STRAW if u<.1 else wood.choice(PALM[:2] if u<.4 else PALM[:3])
        tip = wood.choice(PALM[1:3] if u<.3 else PALM[2:])
        across,out = xyz(-sin(t),cos(t),0),xyz(cos(t),sin(t),0)
        def stem(v):
            return xyz(*top)+h*(up*((rise-drop*v)*v+.027*u)+out*(v*length))
        size = wood.uniform(.047,.068)*h
        for i in range(6):
            a,b = stem(i/6),stem((i+1)/6)
            w = across*h*(.009-.001*i)
            leafage.face([a-w,b-w*.72,b+w*.72,a+w],tip if i>4 else body)
        for k in range(16):
            s = .141+.859*k/16
            w = size*(.923+.171*sin(4.427*s)-.614*s*s)*wood.uniform(.857,1.121)
            base = stem(s)
            for side in (-1,1):
                end = base+w*(out*(.486+.667*s)+across*side-up*(.261+.91*s))
                mid = base.lerp(end,.421)+up*.179*w
                q = out*(.29*w)
                leafage.face([base,mid-q,end,mid+q],body if k%4 else tip)
    row.finish()


def tub(f,x,d,bloom,k=1.,box='f0e9d8',z=street+.02):
    """An oleander in a painted timber box."""
    f.block(x,d,z+.24*k,.56*k,.56*k,.48*k,box)
    for s in (-1,1):
        for t in (-1,1):
            f.block(x+.27*s*k,d+.27*t*k,z+.29*k,.09*k,.09*k,.58*k,'5f7f6b')
            ball_top_z = z+.58*k
            f.vertical(x+.27*s*k,d+.27*t*k,ball_top_z,ball_top_z+.07*k,.05*k,'5f7f6b',.02*k,5)
    row = TreeSpan(x,d,z,leafage)
    for j in range(8):
        a,t = 2.4*j,(j+.5)/8
        w = .34*k*sin(pi*(.25+.6*t))
        leafy(xyz(x+w*cos(a),d+w*sin(a),z+k*(.62+.75*t)),.27*k,.2*k,PALM[:3],7,.2*k)
    for j in range(46):
        a,e = 2.4*j,wood.uniform(-.2,1.4)
        p = xyz(x+.52*k*cos(a)*cos(e),d+.52*k*sin(a)*cos(e),z+k*(.92+.6*sin(e)))
        s,t = xyz(.075*k,0,0),xyz(0,.03*k,.07*k)
        leafage.face([p-s,p-t,p+s,p+t],bloom if j%5 else WHITE)
    row.finish()


def blossom(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a = wood.uniform(0,pi)
        s = xyz(cos(a),sin(a),0)
        tip = p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        leafage.face([p-s*.03,p.lerp(tip,.55)+s*.055,tip,p.lerp(tip,.55)-s*.055],wood.choice((0,1,4,13)))
    for k in range(2):
        q = p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.1,.1),wood.uniform(-.09,.09),0)
        s,t = xyz(wood.uniform(.065,.095),0,0),xyz(0,.035,wood.uniform(.06,.085))
        leafage.face([q-s,q-t,q+s,q+t],bloom)


def bed(ring,tones,height=.34,step=.3,z=street+.02):
    """A flower bed along a line of (x, d, half width), with rows of flowers in one colour each."""
    for a,b in zip(ring,ring[1:]):
        length,t = hypot(b[0]-a[0],b[1]-a[1]),atan2(b[1]-a[1],b[0]-a[0])
        row = TreeSpan((a[0]+b[0])/2,(a[1]+b[1])/2,z,leafage)
        n = max(1,round(length/step))
        for i in range(n):
            for j,tone in enumerate(tones):
                s = (i+wood.random())/n
                o = ((j+.5)/len(tones)-.5)*2*a[2]+wood.uniform(-.07,.07)
                blossom(xyz(a[0]+(b[0]-a[0])*s-o*sin(t),a[1]+(b[1]-a[1])*s+o*cos(t),z),height*wood.uniform(.8,1.15),tone)
        row.finish()


lawn = 'Parterre'
gravel = 'Gravier'
surface(lawn,'9db556',.863,texture=('76903c',(2,2,8),.03))
surface('Pelouse tondue','b1c566',.86,texture=('8ba34a',(2,2,8),.03))
surface('Herbe haute','8aa347',.87,texture=('657f33',(3,3,8),.04))
surface(gravel,'efd9b8',.823,texture=('c9ae8a',(9,9,11),.03))
surface('Terrain de boules','e3b98a',.85,texture=('c4966a',(5,5,9),.03))
surface('Terre','86603f',.88,texture=('634430',(5,5,9),.03))


def onto(x,d):
    """From the camera's metres to those of the square, the inverse of world()."""
    x,d = x-origin[0],d-origin[1]
    return x*cos(turn)+d*sin(turn),d*cos(turn)-x*sin(turn)


def rails(x,v):
    """A place along the tramway, v metres beyond its middle, in the camera's metres."""
    return world(*track(x,v))


def beyond(x,d):
    """How far a place lies beyond the middle of the tramway."""
    u,v = onto(x,d)
    return (v-route[1])*cos(crossing)-(u-route[0])*sin(crossing)


rail_turn = turn+crossing
heading = atan2(1.,.0585)


def by(o,d):
    """A place o metres to the right of the middle of the promenade, which points at the door of the opera."""
    return 4.55+.0585*d+o,d


def meet(o,v):
    """Where a line along the promenade meets one along the tramway."""
    a,b = -90.,-10.
    for _ in range(40):
        m = .5*(a+b)
        a,b = (a,m) if beyond(*by(o,m))>v else (m,b)
    return by(o,a)


def curve(points,step=1.2):
    """A smooth line through the points, as (x, d, direction)."""
    p = np.array([points[0],*points,points[-1]],float)
    out = []
    for i in range(1,len(p)-2):
        n = max(2,round(float(np.hypot(*(p[i+1]-p[i])))/step))
        for t in (np.arange(n)/n).tolist():
            q = .5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3)
            out.append(q.tolist())
    out.append(list(points[-1]))
    return [(x,d,atan2(out[min(k+1,len(out)-1)][1]-out[max(k-1,0)][1],out[min(k+1,len(out)-1)][0]-out[max(k-1,0)][0]))
            for k,(x,d) in enumerate(out)]


def patch(b,points,lift,m):
    """A flat piece of ground, facing up whichever way its outline runs."""
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(points,points[1:]+points[:1]))
    panel(b,[(x,d,street+lift) for x,d in (points if area>0 else points[::-1])],m)


def disc(b,x,d,r,lift,m,r0=.0,stretch=1.,a=.0,rough=.0,n=48):
    def p(i,q):
        t = i*tau/n
        k = q*(1.+rough*(sin(3*t+x)+.6*sin(5*t+d)))
        return rotate(x,d,a,k*stretch*cos(t),k*sin(t))
    if r0:
        for i in range(n):
            patch(b,[p(i,r0),p(i,r),p(i+1,r),p(i+1,r0)],lift,m)
    else:
        patch(b,[p(i,r) for i in range(n)],lift,m)


def band(b,line,o0,o1,lift,m):
    """Paving between two offsets to the right of a line."""
    side = [[(x+o*sin(a),d-o*cos(a)) for o in (o0,o1)] for x,d,a in line]
    for p,q in zip(side,side[1:]):
        patch(b,[p[0],p[1],q[1],q[0]],lift,m)


kiosk = -13.6,-61.
courts = 15.4,-65.4
cafe = 13.6,-86.
stage = by(.0,-96.)
juggling = 1.2,-15.4
manege_at = 12.7,-25.2
verge = -11.6                                            # the grass begins here, beyond the stalls by the tramway
paths = [curve(p) for p in (
    [(-17.8,-62.),(-25.,-64.2),(-34.,-66.),(-48.,-66.4)],
    [by(-6.4,-86.6),(-13.,-88.4),(-21.,-93.4),(-29.,-102.),(-35.,-118.)],
    [by(6.4,-75.4),(14.,-75.6),(24.,-73.6),(34.,-70.4),(50.,-67.)],
    [(18.6,-89.),(26.,-94.6),(33.,-104.),(37.,-118.)],
    [by(-6.4,-60.6),(-9.4,-60.8)],
    [by(6.4,-85.2),(9.6,-85.6)])]


def sols():
    """Pale gravel down the middle, lawns with paths and round places at the sides."""
    b = city_parts()
    for s in (-1,1):
        round_corner = []
        for k in range(7):
            t = k*pi/12
            round_corner.append(meet(s*(7.+2.6*(1.-cos(t))),verge-2.6*(1.-sin(t))))
        far = rails(48.*s-(4. if s<0 else 0.),verge)
        patch(b,[by(7.*s,-119.),*round_corner,far,(48.*s,-119.)],.011,lawn)
        patch(b,[by(6.2*s,-119.),meet(6.2*s,-3.),meet(6.6*s,-3.),by(6.6*s,-119.)],.02,peach)
        patch(b,[by(6.6*s,-119.),meet(6.6*s,-3.),meet(6.8*s,-3.),by(6.8*s,-119.)],.02,setts)
    patch(b,[by(-6.2,-119.),meet(-6.2,-3.),meet(6.2,-3.),by(6.2,-119.)],.016,gravel)
    for k in range(14):
        d = -50.-5.2*k
        patch(b,[by(-6.2,d),by(6.2,d),by(6.2,d+.26),by(-6.2,d+.26)],.019,peach)
    for k,(x,d,r,s,a,m) in enumerate(((-24.,-50.,5.6,1.7,-.3,'Pelouse tondue'),(-28.,-74.,6.4,1.4,.1,'Pelouse tondue'),
                                      (-25.6,-82.,4.2,1.3,.2,'Herbe haute'),(-20.6,-103.,5.4,1.4,-.2,'Pelouse tondue'),
                                      (-35.,-87.,6.,1.3,.4,'Herbe haute'),(28.6,-61.,6.2,1.3,-.3,'Pelouse tondue'),
                                      (30.,-82.,6.4,1.5,.2,'Pelouse tondue'),(19.6,-102.,6.,1.3,.1,'Herbe haute'),
                                      (39.,-74.,5.4,1.4,.0,'Herbe haute'))):
        disc(b,x,d,r,.0125+.0012*(k%4),m,.0,s,a,.06)
    for line,w in zip(paths,(1.3,1.25,1.3,1.25,1.7,1.7)):
        band(b,line,-w,w,.021,gravel)
        for s in (-1,1):
            band(b,line,s*w,s*(w+.16),.021,peach)
    for (x,d),r in ((kiosk,5.1),(cafe,6.6)):
        disc(b,x,d,r,.026,gravel)
        disc(b,x,d,r+.24,.027,peach,r)
        disc(b,x,d,r-.9,.029,setts,r-1.06)
    for r in (4.9,3.9,2.9):
        disc(b,*stage,r,.026,peach,r-.22)
    disc(b,*juggling,2.5,.0105,peach,2.24)
    disc(b,*juggling,1.9,.0105,setts,1.74)
    for r,m in ((4.6,peach),(4.,setts)):
        disc(b,*manege_at,r,.0105,m,r-.26)
    for s in (-1,1):                                     # two lanes for the boules
        x,d = rotate(*courts,-.06,.0,1.72*s)
        patch(b,[rotate(x,d,-.06,u,v) for u,v in ((-5.9,-1.6),(5.9,-1.6),(5.9,1.6),(-5.9,1.6))],.024,'Terrain de boules')
    b.draw('Ground cover • Esplanade',0,0,0)


def manege(x,d,r=2.9):
    """The old carousel of the square: two storeys of horses under a striped tent."""
    f = city_parts()
    g = Corner(f,x,d,street,.24)
    floor,first,deck,second = .3,2.4,2.62,4.2
    red,sea,ivory_,boards = 'b7352f','3f8a99','fff3da','d3a974'
    lathe(g,0,0,[(-.05,1.12*r),(.16,1.12*r),(.16,1.06*r),(.28,1.06*r)],red,36)
    lathe(g,0,0,[(.281,1.04*r),(floor,1.04*r)],boards,36)
    n = 24
    ray = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n+1)]
    def ring(i,r0,z0,r1,z1,m):
        p,q = ray[i],ray[i+1]
        g.face([(r1*p[0],r1*p[1],z1),(r1*q[0],r1*q[1],z1),(r0*q[0],r0*q[1],z0),(r0*p[0],r0*p[1],z0)],m)
    for i in range(12):                                  # the drum with its mirrors and painted panels
        p,q = ray[2*i],ray[2*i+2]
        for z0,z1,k in ((floor,first,0),(deck,second,2)):
            for w0,w1,m in ((z0,z0+.5,(red,sea)[i%2]),(z0+.5,z1,('d8e8ec','ffdf9a',ivory_,'f3c1a0')[(i+k)%4])):
                g.face([(.34*r*p[0],.34*r*p[1],w0),(.34*r*q[0],.34*r*q[1],w0),(.34*r*q[0],.34*r*q[1],w1),(.34*r*p[0],.34*r*p[1],w1)],m)
            g.tube((.35*r*p[0],.35*r*p[1],z0),(.35*r*p[0],.35*r*p[1],z1),.035,gold,n=5)
    e = 1.05*r
    for i in range(n):
        p,q = ray[i],ray[i+1]
        o = cos((i+.5)*tau/n),sin((i+.5)*tau/n)
        ring(i,.34*r,deck,e,deck,boards)
        g.face([(.34*r*q[0],.34*r*q[1],first),(.34*r*p[0],.34*r*p[1],first),(e*p[0],e*p[1],first),(e*q[0],e*q[1],first)],'f6e2b2')
        g.face([(.34*r*q[0],.34*r*q[1],second),(.34*r*p[0],.34*r*p[1],second),(e*p[0],e*p[1],second),(e*q[0],e*q[1],second)],'f6e2b2')
        for z,h,k,tones in ((first,.34,e,(ivory_,gold)),(second,.46,1.1*r,(red,ivory_))):
            g.face([(k*p[0],k*p[1],z-.06),(k*o[0],k*o[1],z-.2),(k*q[0],k*q[1],z-.06),(k*q[0],k*q[1],z+h),(k*p[0],k*p[1],z+h)],tones[i%2])
            lathe(g,1.02*k*p[0],1.02*k*p[1],[(z-.1,.03),(z-.03,.085),(z+.05,.03)],'Ampoules',5)
            if i%2:
                g.tube((1.012*k*o[0],1.012*k*o[1],z+.5*h-.02),(1.03*k*o[0],1.03*k*o[1],z+.5*h-.02),.11,(sea,gold)[z>3.],n=8)
        lathe(g,1.13*r*p[0],1.13*r*p[1],[(second+.46,.03),(second+.53,.085),(second+.61,.03)],'Ampoules',5)
        tone = (red,ivory_)[i%2]
        ring(i,.66*r,second+1.,1.13*r,second+.46,tone)
        ring(i,.2*r,second+1.62,.66*r,second+1.,tone)
        for t in (0.,.5):                                # the balustrade of the gallery
            c = (i+t)*tau/n
            g.vertical(.99*r*cos(c),.99*r*sin(c),deck,deck+.46,.022,(ivory_,gold)[t>0],n=4)
        g.tube((.99*r*p[0],.99*r*p[1],deck+.46),(.99*r*q[0],.99*r*q[1],deck+.46),.032,gold,n=4)
        if i%2:
            g.tube((.97*r*p[0],.97*r*p[1],floor),(.97*r*p[0],.97*r*p[1],first),.045,gold,n=6)
            g.tube((.95*r*p[0],.95*r*p[1],deck),(.95*r*p[0],.95*r*p[1],second),.038,ivory_,n=6)
    lathe(g,0,0,[(second+1.6,.24*r),(second+1.72,.24*r),(second+1.95,.08),(second+2.02,.16),(second+2.14,.16),(second+2.26,.03),(second+2.6,.012)],gold,10)
    coats = ('fbf6ea','7a4a30','f3e3c4','35343a','d29a62')
    for z,q,count,k in ((floor,.79*r,13,.98),(floor,.55*r,8,.86),(deck,.72*r,11,.86)):
        for i in range(count):
            a = i*tau/count+q
            u,v,w = q*cos(a),q*sin(a),z+.36+.16*sin(2.3*i)
            g.tube((u,v,z),(u,v,first if z<1. else second),.026,gold,n=5)
            horse(g,u,v,w,a+pi/2,coats[i%5],(red,sea,'e2a53a')[i%3],k)
            if i%3!=1:
                child(g,u,v,w+.36*k,a+pi/2,'sit')
    b = Corner(f,x+4.1,d-1.5,street,.3)                  # the ticket booth
    b.block(0,0,.86,1.,1.,1.72,sea)
    b.block(0,-.5,1.14,.66,.05,.66,'honey')
    b.block(0,-.56,.76,.86,.22,.06,ivory_)
    lathe(b,0,0,[(1.72,.82),(1.8,.9),(2.4,.09),(2.56,.05)],red,4,pi/4)
    for k in range(60):                                  # families round about
        a,q = crowd.uniform(-pi,pi),crowd.uniform(3.75,5.4)
        u,v = x+q*cos(a),d+q*sin(a)
        if free(u,v,.34) and hypot(u-x-4.1,v-d+1.5)>1.1:
            (child if k%3==1 else person)(f,u,v,street+.03,a+pi+crowd.uniform(-.5,.5),crowd.choice(('stand','stand','point','walk')))
    f.draw('Manège de la Comédie',0,0,0)
    u,v = onto(x,d)
    for s in (-1,1):
        wash('Manège',(u+2.6*s,v-5.6,street+3.4),(u+.6*s,v,street+2.4),44.,1.2,'ffcf8e')


def horse(f,u,v,w,a,m,saddle,k=1.):
    """A carved horse in full stride."""
    g = Corner(f,u,v,w,a,k)
    g.tube((-.26,0,.24),(.24,0,.27),.1,m,.1,n=8)
    g.tube((.2,0,.28),(.38,0,.52),.08,m,.048,n=6)
    g.tube((.35,0,.53),(.52,0,.42),.052,m,.034,n=6)
    g.tube((.17,0,.38),(.34,0,.58),.026,gold,.02,n=4)
    g.tube((-.28,0,.3),(-.42,0,.12),.04,gold,.014,n=4)
    for s in (-1,1):
        for (x,z),(p,q) in (((.2,.2),(.38,.12)),((.38,.12),(.36,-.04)),((-.22,.2),(-.36,.08)),((-.36,.08),(-.46,-.05))):
            g.tube((x,.05*s,z),(p,.055*s,q),.036,m,.024,n=4)
    g.block(-.02,0,.35,.2,.21,.04,saddle)


def kiosque(x,d,r=2.35):
    """The iron bandstand with an evening concert of wind players."""
    f = city_parts()
    z = street
    pale,roof,trim = 'f3ead6','6f9aa6','e9dfc6'
    lathe(f,x,d,[(z-.05,r+.24),(z+.1,r+.24),(z+.1,r+.1),(z+.5,r+.1)],limestone,8,pi/8)
    lathe(f,x,d,[(z+.5,r+.18),(z+.57,r+.18)],ivory,8,pi/8)
    lathe(f,x,d,[(z+.571,r+.08),(z+.59,r+.08)],'c79c6a',8,pi/8)
    low,h = z+.59,z+2.75
    def corner(i,e=r):
        return x+e*cos(pi/8+tau*i/8),d+e*sin(pi/8+tau*i/8)
    for i in range(8):
        f.vertical(*corner(i),low,h,.055,pale,.042,8)
        f.vertical(*corner(i),low,low+.24,.09,pale,.08,8)
        f.vertical(*corner(i),h-.24,h-.12,.055,gold,.11,8)
        p,q = corner(i,r+.01),corner(i+1,r+.01)
        if i!=5:                                         # the steps lead up on our side
            for t in (.12,.46):
                f.tube((*p,low+t),(*q,low+t),.024,pale,n=4)
            for k in range(1,8):
                u,v = (a+(b-a)*k/8 for a,b in zip(p,q))
                f.vertical(u,v,low,low+.46,.015,pale,n=4)
        for k in range(6):                               # a lace of iron below the eaves
            a,b = [tuple(m+(n-m)*t/6 for m,n in zip(p,q)) for t in (k,k+1)]
            m = (a[0]+b[0])/2,(a[1]+b[1])/2
            f.face([(*a,h),(*a,h-.14),(*m,h-.3),(*b,h-.14),(*b,h)],pale)
            lathe(f,*m,[(h-.42,.018),(h-.36,.058),(h-.3,.018)],'Ampoules',5)
    slopes = [(h-.02,r+.3),(h+.07,r+.34),(h+.3,.86*r),(h+.66,.42*r),(h+.84,.33*r),(h+1.08,.31*r)]
    lathe(f,x,d,slopes,roof,8,pi/8)
    for i in range(8):
        for (a,s),(b,t) in zip(slopes[1:],slopes[2:]):
            f.tube((*corner(i,s),a),(*corner(i,t),b),.036,trim,n=4)
    lathe(f,x,d,[(h+1.08,.4*r),(h+1.14,.42*r),(h+1.32,.24*r),(h+1.7,.04)],roof,8,pi/8)
    lathe(f,x,d,[(h+1.66,.05),(h+1.75,.11),(h+1.87,.11),(h+1.94,.03),(h+2.3,.012)],gold,8)
    a = pi/8+tau*5.5/8
    for i in range(3):
        c = Corner(f,x+(.93*r+.36+.24*(2-i))*cos(a),d+(.93*r+.36+.24*(2-i))*sin(a),z-.05,a)
        c.block(0,0,.5*(.24+.17*i),.26,1.3,.24+.17*i,limestone)
    for k in range(9):                                   # the players and their conductor
        t = .15+(k%5)*.62 if k<5 else .5+(k-5)*.7
        q = 1.62 if k<5 else .95
        if k==8:
            t,q = -pi/2,1.
        u,v = x+q*cos(t),d+q*sin(t)
        way = atan2(d-1.-v,x-u) if k<8 else pi/2
        person(f,u,v,low+.01,way,'blow' if k<8 else 'spread',H,'fbf6ea','2b2f3d')
        if k<8:
            g = Corner(f,u,v,low+.01,way)
            g.tube((.12,0,.86),(.42,0,.8 if k%3 else .6),.03,gold if k%3 else black,.12 if k%2 else .05,n=8)
            g.vertical(.52,0,0,.62,.012,iron,n=4)
            g.block(.54,0,.68,.03,.3,.2,'fdfaf0')
    audience(f,x,d,street+.04,3.75,-2.75,-1.95,9)
    audience(f,x,d,street+.04,3.75,-1.3,-.35,11)
    f.draw('Kiosque à musique',0,0,0)
    wash('Kiosque',(*onto(x-1.2,d-2.6),street+2.3),(*onto(x,d+.6),street+1.),26.,.8,'ffcf8e')
    taken.append((x,d,5.2))


def bassin(d0=-58.6,d1=-83.4):
    """The long, shallow basin. Children wade between its jets, their parents sit on the rim."""
    d = .5*(d0+d1)
    f = city_parts()
    g = Corner(f,*by(.0,d),street,heading)
    straight = .5*(d0-d1)-1.6
    def outline(r):
        return [(s*straight+r*cos(t),r*sin(t)) for s,start in ((1,-pi/2),(-1,pi/2)) for t in (start+k*pi/12 for k in range(13))]
    def wall(r0,z0,r1,z1,m):
        p,q = outline(r0),outline(r1)
        for i in range(len(p)):
            j = (i+1)%len(p)
            g.face([(*p[i],z0),(*p[j],z0),(*q[j],z1),(*q[i],z1)],m)
    wall(2.02,-.02,2.02,.22,sand)
    wall(2.08,.22,2.08,.3,ivory)
    wall(2.08,.3,1.62,.3,ivory)
    wall(1.62,.3,1.62,.14,champagne)
    g.face([(*p,.16) for p in outline(1.625)],lagoon)
    for i in range(10):
        u = -straight+(i+.5)*2*straight/10
        for s in (-1,1):
            pts = [(u+.12*s,s*(1.5-1.36*t),.2+1.*4*t*(1-t)) for t in (k/9 for k in range(10))]
            wire(g,pts,.032,current)
            lathe(g,u+.12*s,s*.14,[(.162,.2),(.19,.14),(.21,.05)],'f2fcff',8)
    for i in range(15):                                  # children in the water
        u,v = crowd.uniform(-straight,straight),crowd.uniform(-1.1,1.1)
        child(g,u,v,.12,crowd.uniform(0,tau),crowd.choice(('stand','point','walk','reach')),
              top=crowd.choice(('f2c94e','2f86a8','d9512f','c94f7c','f7f3ea')),legs='bare')
    for i in range(24):                                  # and people along the rim
        s = -1 if i%2 else 1
        u = -straight+(i+crowd.uniform(.1,.9))*2*straight/24
        if i%5!=3:
            person(g,u,1.86*s,.03,s*pi/2 if i%3 else -s*pi/2,'chair')
    f.draw('Bassin de l’Esplanade',0,0,0)
    for s in (-1,1):
        u,v = onto(*by(.0,d+7.4*s))
        wash('Bassin',(u,v,street+.34),(u,v+.01,street+2.),9.,1.1,'8fe0ff')
    for k in range(int((d0-d1)/1.4)+1):
        taken.append((*by(.0,d1+1.4*k),2.5))


def etal(f,x,d,a,cloth,kind):
    """A stall of the book market or a florist's. Its customers stand on the side of -y."""
    g = Corner(f,x,d,street+.02,a,1.75)
    for u in (-.72,.72):
        for y,h in ((-.36,1.02),(.36,1.18)):
            g.vertical(u,y,-.02,h,.02,snow,n=5)
    n = 9
    for i in range(n):
        x0,x1 = -.84+1.68*i/n,-.84+1.68*(i+1)/n
        g.face([(x0,-.6,.96),(x1,-.6,.96),(x1,.46,1.24),(x0,.46,1.24)],cloth[i%2])
        g.face([(x0,-.6,.86),(x1,-.6,.86),(x1,-.6,.96),(x0,-.6,.96)],cloth[i%2])
    for u in (-.5,.5):
        lathe(g,u,-.52,[(.66,.02),(.7,.05),(.77,.05),(.81,.02)],'Ampoules',6)
    if kind=='livres':
        g.block(0,-.14,.36,1.56,.62,.03,'9a6a40')
        for u in (-.6,.6):
            g.block(u,-.14,.17,.05,.5,.34,'7c5233')
        for row in range(3):                             # spines, spines, spines
            for k in range(13):
                g.block(-.68+.113*k,-.34+.2*row,.42+.02*crowd.random(),.085,.13,.1+.05*crowd.random(),
                        crowd.choice(('b3383a','2f5f9a','e9dfc6','3e7d68','d9a441','6b4a30','7d5a8c','fbf6ea')))
        for k in range(5):                               # old prints and maps
            g.block(-.56+.28*k,.4,.74,.2,.02,.27,('f4ead2','cfe0dc','ecc79a')[k%3])
    else:
        for row in range(3):                             # buckets on steps, a bunch in each
            for k in range(7):
                u,v,z = -.63+.21*k,-.42+.24*row,.02+.17*row
                g.vertical(u,v,0,z+.14,.062,('8fa3a8','5f7f6b')[k%2],.078,6)
                tone = ('d8323c','e8779e','f6cf52','fbf4e6','9a78b4','f08a3a')[(2*k+row+round(x))%6]
                lathe(g,u,v,[(z+.14,.05),(z+.22,.11),(z+.3,.125),(z+.37,.07)],tone,7)
                g.vertical(u,v,z+.13,z+.2,.105,'5d8a45',.1,6)
    person(g,crowd.uniform(-.3,.3),.52,0,-pi/2,'stand')
    for u in (-.5,.0,.5)[:crowd.choice((2,3,3))]:
        person(g,u,-.86+crowd.uniform(-.14,.05),0,pi/2+crowd.uniform(-.3,.3),crowd.choice(('stand','stand','point')))
    taken.append((x,d,1.9))


def etals():
    f = city_parts()
    for k,x in enumerate((-30.2,-26.6,-23.,-19.4,-15.8,-12.2)):
        etal(f,*rails(x,-8.6),rail_turn,CLOTHS[(2,4,1,2,3,4)[k]],'livres')
    for k,x in enumerate((13.2,16.8,20.4,24.,27.6,31.2)):
        etal(f,*rails(x,-8.6),rail_turn,CLOTHS[(0,5,3,0,2,5)[k]],'fleurs')
    f.draw('Bouquinistes et fleuristes',0,0,0)


def petanque():
    """Two lanes with timber edges, the players and those who know better."""
    f = city_parts()
    g = Corner(f,*courts,street,-.06)
    for s in (-1,1):
        for v in (.14,3.34):
            g.block(0,s*v,.05,12.,.08,.14,'8a6038')
        for u in (-5.96,5.96):
            g.block(u,1.74*s,.05,.08,3.2,.14,'8a6038')
        jack = 2.4*s,1.7*s
        lathe(g,*jack,[(.03,.03),(.07,.06),(.11,.03)],'f08a3a',6)
        for k in range(8):
            u,v = jack[0]+crowd.gauss(0,.8),jack[1]+crowd.gauss(0,.42)
            lathe(g,u,v,[(.03,.04),(.08,.085),(.13,.04)],('aeb4b8','7d868c')[k%2],7)
        foot = -4.6*s
        way = 0. if s>0 else pi
        person(g,foot,1.7*s,.03,way,'point')
        for k,(u,v,pose) in enumerate(((3.6,.9,'squat'),(3.3,2.6,'stand'),(1.1,2.8,'stand'),(-5.2,2.5,'stand'),(-5.4,.9,'stand'),(4.4,1.8,'stand'))):
            x,y = u*s,v*s
            person(g,x,y,.03,atan2(jack[1]-y,jack[0]-x),pose)
    for u in (-4.2,-1.4,1.4,4.2):
        seat(g,u,4.3,.03,-pi/2,(2,3,1,2)[round((u+4.2)/2.8)])
    for k in range(9):
        person(g,-5.2+1.25*k+crowd.uniform(-.3,.3),-4.1+crowd.uniform(-.3,.2),.03,pi/2+crowd.uniform(-.4,.4),crowd.choice(('stand','stand','point')))
    f.draw('Boulodrome',0,0,0)
    for u in (-4.4,.0,4.4):
        taken.append((*rotate(*courts,-.06,u,.0),4.4))


def buvette(x,d):
    """The café of the promenade: a green timber kiosk among tables with coloured chairs."""
    f = city_parts()
    g = Corner(f,x,d,street+.02,-.05)
    green,pale = '3f6b5a','f2e8d2'
    g.block(0,.2,.5,3.4,2.1,1.,green)
    g.block(0,.2,1.36,3.3,2.,.76,'honey')
    g.block(0,.2,1.86,3.5,2.2,.24,green)
    for u in (-1.7,-.57,.57,1.7):
        for v in (-.85,1.25):
            g.block(u,v,1.36,.1,.1,.78,green)
    g.block(0,-.98,1.02,3.3,.36,.07,pale)
    frieze(g,0,.2,[(1.98,4.,2.7),(2.05,4.,2.7),(2.62,1.7,.9),(2.62,1.4,.7),(2.86,1.4,.7),(2.9,1.6,.9),(3.2,.3,.2)],zinc)
    for k in range(10):                                  # a striped awning over the counter
        u0,u1 = -1.8+.36*k,-1.44+.36*k
        m = ('d9512f',pale)[k%2]
        g.face([(u0,-1.75,1.52),(u1,-1.75,1.52),(u1,-.9,1.94),(u0,-.9,1.94)],m)
        g.face([(u0,-1.75,1.4),(u1,-1.75,1.4),(u1,-1.75,1.52),(u0,-1.75,1.52)],m)
    for k in range(9):
        lathe(g,-1.6+.4*k,-1.72,[(1.3,.02),(1.35,.055),(1.41,.02)],'Ampoules',5)
    for u in (-.7,.6):
        person(g,u,-.5,.12,-pi/2,'stand',top=snow)
    for u,v in ((-1.1,-1.5),(-.2,-1.45),(.9,-1.55)):
        person(g,u,v,.02,pi/2+crowd.uniform(-.3,.3),'point')
    for k,(u,v) in enumerate(((-4.6,-1.2),(-3.1,-3.),(-1.,-4.1),(1.3,-3.6),(3.2,-2.7),(4.9,-1.1),(-4.4,1.4),(4.7,1.3),
                              (-2.7,3.6),(-.1,4.4),(2.6,3.7),(-3.3,-5.),(.4,-5.7),(3.7,-4.8))):
        t = near(g,u,v,.02,crowd.uniform(0,1.5))
        table(t,0,0,0,crowd.choice((1,2,3,4)),chair=CHAIRS[k%6])
        if k%5 in (0,2,3):
            parasol(t,.02,.02,0,.44,.76,*(CLOTHS[(5,1,3)[k%3]]))
    f.draw('Buvette de l’Esplanade',0,0,0)
    u,v = onto(x,d)
    wash('Buvette',(u,v-3.2,street+2.4),(u,v-3.6,street),24.,1.,'ffcf8e')
    taken.append((x,d,6.9))


def play(f,x,d,a,part):
    """A street musician."""
    z = street+.045
    person(f,x,d,z,a,{'accordéon':'point','guitare':'stand','contrebasse':'reach','violon':'reach'}[part],top=black if part!='guitare' else 'b3383a')
    g = Corner(f,x,d,z,a,2.)
    if part=='violon':
        g.tube((.05,.05,.47),(.24,.12,.46),.036,'8a4522',.014,n=5)
        g.tube((.14,-.1,.44),(.17,.16,.51),.007,'e8d3a8',n=3)
    elif part=='accordéon':
        for k in range(5):
            g.block(.13,-.1+.05*k,.33,.1,.04,.2,('c23b3a',snow)[k%2])
    elif part=='guitare':
        g.tube((.09,.08,.26),(.13,.08,.26),.085,'b0702f',n=9)
        g.tube((.094,-.03,.3),(.126,-.03,.3),.066,'b0702f',n=9)
        g.tube((.115,-.06,.3),(.115,-.3,.4),.013,'5a3a22',n=4)
    else:
        lathe(g,.17,0,[(.03,.03),(.06,.1),(.2,.105),(.27,.07),(.36,.085),(.42,.03)],'8a4522',9,stretch=1.15)
        g.vertical(.17,0,.42,.72,.014,'4a2c1a',n=4)
    if part=='accordéon':
        lathe(g,.42,-.1,[(.0,.09),(.02,.09),(.05,.055),(.055,.05)],'4a3a30',8)


def spectacles():
    """The juggler on the square and the band at the lower end of the promenade."""
    f = city_parts()
    x,d = juggling
    lathe(f,x,d,[(street-.02,.5),(street+.34,.42),(street+.38,.46)],'b7352f',12)
    for k in range(6):
        t = k*tau/6
        lathe(f,x+.46*cos(t),d+.46*sin(t),[(street+.12,.02),(street+.18,.06),(street+.24,.02)],gold,5)
    person(f,x,d,street+.38,-pi/2,'spread',1.06*H,'f6cf52','2f3f7a','b7352f')
    for s in (-1,1):                                     # three clubs in either hand
        for k in range(3):
            c = (k-1)*.32
            f.tube((x+.47*s,d-.05,street+1.32),(x+s*(.47+.36*sin(c+.2)),d-.05-.1*k,street+1.32+.42*cos(c)),.022,('c8362f',snow,'2f86a8')[k],.055,6)
    f.block(x+1.05,d-.3,street+.14,.6,.36,.24,'6b4028')
    lathe(f,x-.9,d-.75,[(street+.02,.2),(street+.05,.2),(street+.1,.12),(street+.2,.11)],'2b2f3d',9)
    audience(f,x,d,street+.03,1.95,-3.5,.36,38)
    x,d = stage
    for k,(u,v,part) in enumerate(((-1.1,.5,'violon'),(-.35,.9,'accordéon'),(.5,.85,'guitare'),(1.3,.45,'contrebasse'))):
        play(f,x+u,d+v,-pi/2+.25*(1.5-k),part)
    audience(f,x,d,street+.05,2.1,-3.3,.16,34)
    f.draw('Musiciens et jongleur',0,0,0)
    taken.extend([(*juggling,4.),(*stage,4.3)])


def flaneurs():
    """More life between the fountain, the opera and the cafés of the square."""
    f = city_parts()
    here = [(*world(*basin),6.),(*juggling,4.4),(*manege_at,5.6)]
    for k in range(260):
        x,d = crowd.uniform(-34.,36.),crowd.uniform(-33.,-3.5)
        u,v = onto(x,d)
        if beyond(x,d)<4.6 or v>-4. or v>-21.5 and (u<-14. or u>14.) or v>-25. and u>17.:
            continue
        if any(hypot(x-a,d-b)<r+1.6 for a,b,r in here):
            continue
        here.append((x,d,.4))
        kind = k%7
        if kind==0:
            chat(f,x,d,street+.02,crowd.choice((3,4)))
        elif kind==3:
            person(f,x,d,street+.02,crowd.uniform(0,tau),'walk')
            dog(f,x+.6,d+.1,street+.02,crowd.uniform(0,tau),crowd.choice(('8a5a34','d8c3a0','3a3430')))
        elif kind==5:
            bicycle(f,x,d,street+.02,crowd.choice((.2,2.9,-.4)),crowd.choice(('b3383a','2f5f9a','e2b24a','3e7d68')))
        else:
            group_of(f,x,d,street+.02,crowd.uniform(0,tau),crowd.choice((1,2,2,3)))
    f.draw('Flâneurs de la Comédie',0,0,0)


def arbres():
    """A few tall planes at the sides, palms round the bandstand, olives in the grass."""
    f = city_parts()
    for u,v,h in ((-11.391,-3.077,4.4),(11.347,-1.37,4.5),(13.4,-8.9,5.),(-41.4,-19.6,6.3),(-28.6,-19.8,5.6),(28.4,-26.6,5.7),(42.8,-26.8,6.5)):
        x,d = world(u,v)
        platane(x,d,h,SYCAMORE,1.1,6,15,10)
        lathe(f,x,d,[(street,.72),(street+.14,.72),(street+.14,.6),(street+.1,.6)],champagne,14)
        taken.append((x,d,.9))
    f.draw('Entourages',0,0,0)
    for x,d,h,tint in ((-33.4,-59.4,9.4,PLANE),(-29.2,-66.6,11.8,SYCAMORE),(-26.6,-86.4,10.2,PLANE),(-30.8,-92.6,12.4,SYCAMORE),(-20.6,-103.6,9.2,PLANE),
                       (31.8,-58.6,11.4,SYCAMORE),(35.8,-66.8,9.4,PLANE),(28.4,-83.4,9.8,SYCAMORE),(32.6,-91.2,12.6,PLANE),(22.8,-103.8,10.4,PLANE)):
        platane(x,d,h,tint,wood.uniform(.9,1.15))
        taken.append((x,d,.9))
    for x,d,h in ((-19.4,-55.8,6.),(-7.9,-54.6,5.7),(-20.,-66.6,6.5),(-8.3,-68.2,6.2),(20.9,-80.4,6.2),(21.6,-91.8,6.7),(38.6,-63.,6.4),(-38.,-56.,6.2)):
        palm(x,d,h)
        taken.append((x,d,.6))
    for x,d,h in ((-23.4,-52.4,3.9),(-27.4,-56.,3.4),(-12.6,-75.2,3.9),(-17.4,-77.2,3.5),(-13.6,-81.4,3.7),(-19.4,-82.2,3.3),(24.2,-60.4,3.8),(26.4,-77.4,3.4),(36.4,-84.,3.9)):
        olive(x,d,h)
        taken.append((x,d,1.1))
    f = city_parts()
    for k in range(9):
        d = -53.4-5.2*k
        for s in (-1,1):
            x,y = by(5.55*s,d)
            if any(hypot(x-a,y-b)<c-1.9 for a,b,c in taken) or k==1 and s<0 or k==6:
                continue
            tub(f,x,y,(PINK,RED,WHITE,ORANGE)[(k+(s>0))%4],1.25)
            taken.append((x,y,.6))
    for x in (-33.2,-9.4,-1.6,8.6,34.6):
        u,v = rails(x,-9.2)
        tub(f,u,v,(RED,PINK)[round(x)%2],1.35)
        taken.append((u,v,.7))
    f.draw('Caisses à oranger',0,0,0)
    for s in (-1,1):                                     # flowers between the gravel and the grass
        for d0,d1,tones in ((-51.,-57.4,(PINK,WHITE)),(-64.6,-72.6,(RED,YELLOW)),(-78.,-83.,(VIOLET,WHITE)),(-90.,-99.,(YELLOW,ORANGE)),(-102.,-112.,(PINK,RED))):
            n = max(2,round((d0-d1)/1.6))
            bed([(*by(7.75*s,d0+(d1-d0)*k/n),.42) for k in range(n+1)],tones)
    for (x,d),r,a0,a1,tones in ((kiosk,5.9,-2.7,-1.8,(RED,WHITE)),(kiosk,5.9,-1.3,-.5,(RED,WHITE)),(kiosk,5.9,.5,2.6,(YELLOW,PINK)),
                                (cafe,7.4,.35,2.5,(PINK,WHITE)),(cafe,7.4,-2.6,-1.7,(ORANGE,YELLOW))):
        n = max(3,round(r*abs(a1-a0)/1.4))
        bed([(x+r*cos(a0+(a1-a0)*k/n),d+r*sin(a0+(a1-a0)*k/n),.42) for k in range(n+1)],tones)
    for k in range(7):                                   # lavender between the olives
        x,d = -20.6+.5*k,-84.6+1.62*k
        bed([(x+1.5*j,d+.1*j,.26) for j in range(7)],(LAVENDER,LAVENDER),.5,.24)
        taken.extend((x+1.5*j,d+.1*j,.7) for j in range(7))


def promeneurs():
    """Strollers, cyclists and dogs on the walks, picnics in the grass."""
    f = city_parts()
    walk = street+.045
    for line in paths[:4]:
        for x,d,_ in line[::2]:
            taken.append((x,d,1.1))
    for o,d,s in ((-4.5,-62.,1),(4.5,-62.6,-1),(-4.5,-70.2,1),(4.5,-70.8,-1),(-4.5,-78.2,1),(4.5,-79.,-1)):
        x,y = by(o,d)                                    # benches along the basin
        seat(f,x,y,street+.03,0. if s>0 else pi,crowd.choice((1,2,3)))
        taken.append((x,y,.9))
    for k in range(9):                                   # bicycles left at the stand
        x,d = rails(5.6+.62*k,-5.4)
        bicycle(f,x,d,street+.02,rail_turn+pi/2+crowd.uniform(-.06,.06),crowd.choice(('b3383a','2f5f9a','e2b24a','3e7d68','e9e4da','2b2d33')),False)
    f.tube((*rails(5.2,-5.4),street+.3),(*rails(11.,-5.4),street+.3),.025,chrome,n=5)
    taken.append((*rails(6.6,-5.4),1.4))
    taken.append((*rails(9.6,-5.4),1.4))
    for x,v,s in ((-35.,-4.3,1),(-17.4,-4.6,-1),(-4.4,-4.4,1),(17.8,-4.5,-1),(19.6,-4.9,-1),(33.,-4.4,1)):
        u,d = rails(x,v)
        bicycle(f,u,d,street+.02,rail_turn+(0. if s>0 else pi),crowd.choice(('b3383a','2f5f9a','e2b24a','3e7d68','e9e4da')))
        taken.append((u,d,.8))
    for o,d,s in ((3.4,-55.,1),(-3.2,-87.6,-1),(4.7,-105.,1),(-4.9,-74.4,-1)):
        x,y = by(o,d)
        bicycle(f,x,y,walk,heading+(0. if s>0 else pi),crowd.choice(('b3383a','2f5f9a','e2b24a','3e7d68')))
        taken.append((x,y,.8))
    for k in range(120):                                 # up and down the promenade
        o,d = crowd.uniform(-5.6,5.6),-46.-68.*(k+crowd.random())/120
        x,y = by(o,d)
        if beyond(x,y)>-3.6 or not free(x,y,.62):
            continue
        a = heading+(0. if o>0 else pi)
        if k%11==5:
            person(f,x,y,walk,a,'walk')
            dog(f,x+.55,y+.1,walk,a,crowd.choice(('8a5a34','d8c3a0','3a3430')))
        else:
            group_of(f,x,y,walk,a,crowd.choice((1,2,2,2,3)))
    for k in range(90):                                  # and along the tramway
        x,v = crowd.uniform(-44.,40.),crowd.uniform(-6.,-3.5) if k%4 else crowd.uniform(-11.4,-10.8)
        u,d = rails(x,v)
        if free(u,d,.6):
            group_of(f,u,d,street+.03,rail_turn+(0. if k%2 else pi),crowd.choice((1,2,2,3)))
    for line in paths[:4]:
        for x,d,a in line[2::4]:
            if crowd.random()<.72:
                group_of(f,x,d,walk,a+(pi if crowd.random()<.5 else 0.),crowd.choice((1,2,2,3)))
    placed = 0
    for k in range(700):                                 # rugs in the grass
        x,d = crowd.uniform(-38.,40.),crowd.uniform(-112.,-46.)
        if beyond(x,d)>-13. or abs(x-by(0.,d)[0])<9.4 or not free(x,d,1.45):
            continue
        placed += 1
        if placed%6==0:
            chat(f,x,d,street+.03,3)
        elif placed%9==4:
            for s in (-1,1):
                child(f,x+.7*s,d+.3*s,street+.03,pi/2-s*pi/2,'walk')
            dog(f,x,d-.5,street+.03,.4,crowd.choice(('8a5a34','d8c3a0','3a3430')))
        else:
            blanket(f,x,d,street+.03,crowd.uniform(-.5,.5),crowd.choice((2,2,3,4)),crowd.choice((0,0,1,2)))
        if placed>92:
            break
    f.draw('Promeneurs de l’Esplanade',0,0,0)


def esplanade():
    """The promenade on a summer evening, seen towards the square and the opera."""
    group('15  •  L’Esplanade')
    sols()
    for d in (-52.2,-64.4,-75.6,-87.8,-101.):
        for s in (-1,1):
            u,v = onto(*by(6.9*s,d))
            luminaire(u,v,True,38.)
            taken.append((*by(6.9*s,d),.4))
    manege(*manege_at)
    kiosque(*kiosk)
    bassin()
    etals()
    petanque()
    buvette(*cafe)
    spectacles()
    flaneurs()
    arbres()
    promeneurs()
    trunks.draw('Troncs des platanes',0,0,0)
    twigs.draw('Crown clusters • branches',0,0,0)
    leafage.flush('Crown clusters • Esplanade')


# Everything behind the opera, looking south-southwest: the old town and the quarters around the
# station, fields, the lagoons behind their sand bar, the sea with Mont Saint-Clair, the Gardiole.
ville = bd.City('Montpellier',985,near=18.,far=122.,top=.4145,level=street-.03,start=8.,turn=.37,
                cell=(15.4,12.6),storey=.88,pitch=.65,street=.9,haze=(.01,.24),paint=90.)
horizon = .382


def babote(h):
    """The observatory that was built onto a tower of the old town wall."""
    b,k = city_parts(),h/26.
    b.block(.0,.0,7.4*k,9.8*k,8.6*k,14.8*k,limestone)
    for a,w,out in ((.0,9.8,4.33),(pi*.5,8.6,4.93),(-pi*.5,8.6,4.93)):
        bd._pane(b,.0,.0,a,out*k,.0,.0,5.4*k,11.4*k,champagne)
        bd._pane(b,.0,.0,a,(out+.03)*k,.0,.0,3.3*k,5.6*k,'reveal')
        bd._pane(b,.0,.0,a,(out+.03)*k,.0,7.*k,1.5*k,2.6*k,'reveal')
        for i in range(9):
            b.block(*bd._turned(.0,.0,a,(i-4)*w*.115*k,(out+.3)*k),13.4*k,.5*k,.7*k,1.3*k,sand)
            b.block(*bd._turned(.0,.0,a,(i-4)*w*.118*k,(out+.62)*k),15.6*k,.3*k,.3*k,1.1*k,ivory)
    b.block(.0,.0,14.7*k,11.1*k,9.9*k,.7*k,ivory)
    for s in (-1,1):
        b.block(.0,s*4.93*k,16.2*k,11.1*k,.36*k,.28*k,ivory)
        b.block(s*5.53*k,.0,16.2*k,.36*k,9.48*k,.28*k,ivory)
    b.block(.0,.0,17.9*k,7.8*k,6.6*k,5.9*k,sand)
    for a,out in ((.0,3.33),(pi*.5,3.93),(-pi*.5,3.93)):
        bd._pane(b,.0,.0,a,out*k,.0,15.5*k,2.1*k,4.1*k,smalt)
        for i in (-1,1):
            b.block(*bd._turned(.0,.0,a,i*2.5*k,out*k),17.8*k,.7*k,.4*k,5.8*k,ivory)
    b.block(.0,.0,21.*k,8.6*k,7.4*k,.7*k,ivory)
    b.block(.0,.0,23.*k,3.9*k,3.7*k,3.6*k,sand)
    for a in (.0,pi*.5,-pi*.5):
        bd._pane(b,.0,.0,a,1.98*k,.0,21.9*k,1.1*k,1.9*k,'reveal')
    b.block(.0,.0,25.*k,4.6*k,4.4*k,.5*k,ivory)
    frieze(b,.0,.0,[(25.2*k,4.4*k,4.2*k),(26.3*k,.3*k,.3*k)],tiles)
    return b


def higher_roch(h):
    """Seventeen floors of flats between terraces that sway like contour lines."""
    b,step = city_parts(),h/17.6
    r = Random(17)
    def ring(k,i,z):
        return [(step*(k*3.7+.3*sin(3*a+i*.8)+.2*sin(5*a-i*1.7))*cos(a),
                 step*(k*3.+.26*sin(3*a+i*.8)+.18*sin(4*a+i*1.3))*sin(a),z)
                for a in (2*pi*j/18 for j in range(18))]
    for i in range(17):
        z = (i+.4)*step
        core = [ring(.76,i,z),ring(.76,i,z+step)]
        for j in range(18):
            panel(b,[core[0][j],core[0][(j+1)%18],core[1][(j+1)%18],core[1][j]],
                  'honey' if r.random()<.22 else 'smoke' if r.random()<.4 else 'cool')
        rings(b,[ring(1.,i,z-.1*step),ring(1.,i,z+.26*step)],pearl)
    rings(b,[ring(.8,17,17.3*step),ring(.8,17,17.6*step)],pearl)
    return b


def maguelone(l):
    """The cathedral on its island between the lagoons, more fortress than church."""
    b = city_parts()
    b.block(.0,.0,.17*l,.36*l,l,.34*l,sand)
    frieze(b,.0,.0,[(.34*l,.38*l,1.02*l),(.42*l,.02*l,1.02*l)],champagne)
    b.block(.0,-.36*l,.25*l,.46*l,.24*l,.5*l,limestone)
    return b


def low_roofs(city):
    """Canal tiles lie too flat for dormers, so take the kit's out before the houses are drawn."""
    crowns = city._crowns
    def trimmed(mats):
        for (_,what,_),b in city.batches.items():
            if what=='blocks' and 'cool' in b.slots:
                pane = b.slots['cool']
                gone = {i+k for i,m in enumerate(b.ids) if m==pane for k in range(-1,6)}
                b.fs,b.ids = ([v for i,v in enumerate(row) if i not in gone] for row in (b.fs,b.ids))
        crowns(mats)
    city._crowns = trimmed


def languedoc():
    group('16  •  Languedoc')
    lens = ville.lens
    draw = Random(1204)
    def square_to(x,d):
        return ((x-origin[0])*cos(turn)+(d-origin[1])*sin(turn),
                (d-origin[1])*cos(turn)-(x-origin[0])*sin(turn))
    def clear(x,d):
        # The roofs that the scene keeps end here, on both sides of the opera.
        u,v = square_to(x,d)
        return v > (14.3 if u>-10.7 else 8.4)
    # The street beside the opera. Its first planes are the scene's own, the others the kit's.
    ville.avenue([(-6.2,17.),(-6.87,29.)],2.6,trees=False)
    ville.avenue([(-6.87,29.),(-8.6,60.),(-10.8,100.)],2.6)
    for d,h,kind in ((18.6,3.1,'plane'),(22.4,2.9,'elm'),(26.2,2.7,'plane')):
        tree(*square_to(-5.04-.056*(d-17.),d),h,kind,0)
    ville.put(babote(8.3),*ville.spot(8.2,.4875),-.28,name='Tour de la Babote',flood=.35)
    ville.put(higher_roch(7.6),*ville.spot(-9.9,.4445),.4,name='Higher Roch')
    ville.put(bd.hall(5.4,12.,3.6,wall='e2d6c0',roof='e0ddd5',trim='b9c4c9',glass='cool'),
              *ville.spot(-15.2,.452),1.15,name='Gare Saint-Roch')
    ville.put(bd.church(11.,1,wall=sand,roof='slate',cap=limestone,trim=ivory,pointed=True,clock=False),
              *ville.spot(20.2,.47),.75,name='Sainte-Anne',flood=.35)
    ville.put(bd.church(8.4,0,wall=limestone,roof='slate',trim=ivory,pointed=True,nave=.95),
              *ville.spot(16.3,.472),.6,name='Saint-Roch',flood=.2)
    ville.put(bd.church(6.,0,wall=sand,roof='a9683f',trim=ivory,nave=.85),*ville.spot(13.1,.455),.45,name='Saint-Denis')
    ville.put(bd.stadium(7.4,6.,1.7),*ville.spot(15.4,.419),.2,name='Stade Yves-du-Manoir')
    for u,t,h,w,l,a,tone in ((-6.2,.4275,2.1,3.2,1.2,.4,'dccbb0'),(-4.7,.4235,2.4,1.4,1.2,.2,'e6d6bb'),
                             (1.6,.4205,2.5,1.3,1.3,.5,'e0cfb4'),(3.4,.421,1.9,3.2,1.1,.25,'d8c6aa'),
                             (6.9,.4215,2.5,1.4,1.2,.1,'e3d3b8'),(10.2,.4205,2.,3.,1.1,.4,'d9c7ab'),
                             (11.8,.4195,2.6,1.3,1.3,.3,'e6d8c0'),(18.4,.42,2.,3.,1.1,-.2,'dccdb4')):
        ville.put(bd.skyscraper(h,w,l,style='slab',tone=tone,pitch=.34,storey=.36,podium=False,lit=.24),
                  *ville.spot(u,t),a,name='Croix d’Argent')
    def quartier(x,d):
        u,chance = x*lens.scale(d),draw.random()
        if d < 48:
            return 'square' if chance < .06 else 'old'
        if d < 76:
            return 'park' if chance < .12 else 'estate' if chance > .96 else 'quarter'
        if d < 100:
            return 'villas' if chance < .55 else 'estate' if chance < .63 else 'park' if chance < .78 else 'quarter'
        return 'villas' if chance < (.45 if u < 1 else .62) else 'field' if chance < .84 else 'copse'
    low_roofs(ville)
    ville.fill(quartier,walls=('ecd8b4','e3c799','efe1c8','d8bd92','e0be97','cdb999','e9cfae'),
               roofs=('b9774f','a9683f','b57f58','9c5f40','c08c66','a87c5c'),roof=('hip','flat','hip'),
               old=('hip','gable','hip'),rise=.2,slabs=(4,4,5),lit=.3,lamps=6,cypress=.1,pines=.2,
               where=clear,apron=.6)
    ville.stats()
    littoral(lens)


def littoral(lens):
    """One sheet of land and water beyond the last houses, laid out by height in the frame."""
    coast = bd.Site('Littoral',1,ville.far,214.,ville.base(ville.far),horizon)
    def at(u,top,lift=.0):
        a,b = coast.near,coast.far
        for _ in range(26):
            d = .5*(a+b)
            a,b = (d,b) if lens.see(lens.x,d,coast.base(d))[1]>top else (a,d)
        z = coast.base(a)
        return lens.x+u/lens.scale(a,z),a,z+lift
    def sheet(name,near,far,m,lift=.0,u0=-34.,u1=34.,n=136,rows=6):
        vs = [xyz(*at(u,near(u)+(far(u)-near(u))*j/rows,lift))
              for u in (u0+(u1-u0)*i/n for i in range(n+1)) for j in range(rows+1)]
        k = rows+1
        fs = [(i*k+j,i*k+j+k,i*k+j+k+1,i*k+j+1) for i in range(n) for j in range(rows)]
        ob = mesh('Valley • '+name,vs,fs,m,True)
        ob.visible_shadow = False
    def rim(u):
        # The north shore of the lagoons, until the Gardiole comes down to the plain.
        wave = .0009*sin(.8*u+1.)+.0006*sin(2.1*u)+.0004*sin(4.3*u+2.)
        t = min(1.,max(0.,(u-.8)/4.2))
        return .4022+wave*(1-t)+(.3892-.4022)*t*t*(3-2*t)
    def bar(u):
        return .3914+.0005*sin(.6*u)+.0003*sin(1.9*u+.7)
    sea = bd._open_sea(150.,620.,(.03,.7),.2,'1a5587',1.,lens,0.)
    calm = bd._open_sea(40.,180.,(.05,.24),.25,'4b8ca6',1.6,lens,0.)
    sheet('Méditerranée',lambda u: .3925,lambda u: horizon,sea,u1=8.,n=40,rows=30)
    sheet('Étang de Vic',lambda u: .4055,lambda u: .3905,calm,.02,u1=7.,n=40,rows=12)
    sheet('Lido',lambda u: bar(u)+.0013,lambda u: bar(u)-.0007,bd._matter('d8bd8c',.2,.1),.05,u1=2.6)
    sheet('Plaine',lambda u: .4165,rim,bd._matter('7f8a4c',.24,.1),.03,rows=10)
    plain = bd.plain('Plaine de Lattes',34,near=ville.far,far=at(0.,.3893)[1],level=ville.base(ville.far),top=.3893,
                     haze=(.16,.34),sky=.12,cell=(19.,9.),fill=False)
    plain.base = lambda d: coast.base(d)+.06
    def dry(x,d):
        u,top = lens.see(x,d,coast.base(d))
        return top > rim(u)+.001
    bd.put(maguelone(3.4),'Maguelone',*at(-18.6,.3917),1.1,haze=.22,paint=True)
    for i in range(16):
        u = -18.6+(.35+.11*i)*(-1)**i
        x,d,z = at(u,.3917+.0006*sin(5*i))
        plain.tree(x,d,.42+.12*sin(3*i),z)
    fields = Random(77)
    plain.fill(lambda x,d: fields.choices(('field','copse','villas'),(.78,.13,.09))[0],
               crops=('6f8240','a39a4e','55753a','bf9d58','7f8f47','94a457'),paving='8f8a56',
               walls=('e9dcc2','e0c9a0'),roofs=('a9683f','b57f58'),lamps=0,glow=.12,
               cypress=.25,pines=.35,where=dry)
    for u,top,l,kind in ((-16.4,.387,.75,'sail'),(-13.4,.3968,.95,'sail'),(-8.4,.3975,.85,'sail'),
                         (-7.7,.3885,.8,'sail'),(-6.3,.3836,2.7,'ferry'),(1.2,.3965,.9,'sail')):
        bd.put(bd.ship(l,kind,hull='31506e'),'Voiles',*at(u,top),.6 if kind=='sail' else .15,
               haze=.12,paint=True)
    clair = bd.hills('Mont Saint-Clair',[(-34,-1),(-5.8,-1),(-4.9,.02),(-4.,.32),(-3.1,.64),(-2.2,.74),
                                         (-1.3,.55),(-.4,.2),(.4,.0),(1.2,-1),(34,-1)],
                     d=213.,foot=horizon+.0002,haze=.38,detail=.6)
    port,b = Random(1666),city_parts()
    for i in range(110):
        x,d,z = clair.slope(port.gauss(-2.5,.95),port.uniform(.5,.93)**.7)
        w,h = port.uniform(.16,.34),port.uniform(.12,.24)
        b.block(x,d-.1,z+.4*h,w,.2,h,port.choice(('efe2cc','e0cba9','d9b797','b57f58')))
        if i%4==0:
            b.block(x+.05,d-.22,z+.5*h,.06,.02,.06,bd._spark('ffc27a',5.))
    bd.put(b,'Sète',.0,.0,.0,haze=.34,sky=.05,paint=True)
    bd.hills('Collines de la Moure',[(-34,-1),(8.,-1),(10,.05),(13,.42),(17,.72),(21,.62),(26,.84),(34,.7)],
             d=164.,foot=.3868,haze=.58,detail=.5,seed=4)
    bd.hills('La Gardiole',[(-34,-1),(.6,-1),(1.8,-.05),(3.4,.2),(4.8,.42),(6.6,.62),(8.3,.8),(10.4,.98),(12,.92),(13.6,.78),
                            (15.2,.82),(17.2,.55),(19.4,.25),(21.5,.05),(23.,-1),(34,-1)],
             d=152.,foot=.3906,haze=.22,mist=.05,rugged=.42,treeline=1.1,rock=('b5ab98','948a78'),
             woods=('40563a','737a4a'),canopy=.05,detail=.8,seed=2)


landscape()
opera()
roof()
fountain()
pavilion()
streets()
surrounding_roofs()
square()
terrace()
visitors()
tramway()
carriage(-13.2,-1.04)
carriage(24.6,1.04,'ef8230','a63d2c',daisy)
esplanade()
languedoc()
