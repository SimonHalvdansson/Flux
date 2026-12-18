"""Place de la Comédie, Montpellier. The oval and the Three Graces.

The opera clock and its winged allegories look across the fountain towards
the Esplanade. The rounded corner of the Lonjon building and the wrought
iron café galleries frame the plaza, with a spill of colour onto the tramway.
"""
from math import radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 12.647
distance = 1.996*focus
eye = radians(pitch)
aim_camera(xyz(.0,-distance*cos(eye),4.733+distance*sin(eye)),pitch,551)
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
    grid_mesh('Road bed',196,211,lambda i,j: xyz((i-98)*.871,-162.+j*.93,street),stone)
    ridge('Pic Saint-Loup',724,71.183,-1.941,1.637,.724,('526167','665c56'),trees=187)
    ridge('La Gardiole',809,58.731,-.36,1.217,.53,('4f5546','5d6247'),trees=221)
    ridge('Arceaux',627,49.817,.839,1.191,.441,('354222','525f35'),trees=261)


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


hauts = District('Saint-Pierre',939,.347)
centre = District('Rue Foch',519,.26)
loge = District('Rue de la Loge',382,.177)
hall = District('Halles Laissac',791,.116)
galleries = District('Fabre',339,.081)


def spires():
    """A pair of conical turrets in the distant gap between roofs."""
    b = city_parts()
    b.block(.0,.0,3.167,4.147,6.117,6.334,sand)
    polygon(b,[(-2.071,6.317),(2.071,6.317),(.0,7.537)],-3.094,6.197,tiles)
    for s in (-1,1):
        x = 1.753*s
        h = 8.273 if s<0 else 7.864
        b.block(x,-2.61,h*.5,1.294,1.512,h,limestone)
        for j in (-1,1):
            arch(b,x+.213*j,-3.391,h-1.737,.317,1.487,.217,'reveal',5)
        b.block(x,-2.617,h-.073,1.453,1.696,.207,ivory)
        for u in (-.547,.547):
            for v in (-3.207,-2.013):
                b.vertical(x+u,v,h-.17,h+.671,.089,limestone,.049,n=5)
        u = 1.013*s
        lathe(b,u,-4.198,[(.0,.409),(5.491,.438),(5.556,.503),
                          (5.747,.504),(6.111,.439)],limestone,10)
        b.vertical(u,-4.198,6.071,7.673,.504,tint,.017,n=10)
    archivolt(b,.0,-4.561,4.083,1.041,1.243,.413,.936,sand,12)
    b.block(.0,-3.426,5.619,2.044,1.617,.236,limestone)
    hauts.finish(b,-7.047,31.31,street,.377)


def surrounding_roofs():
    group('10  •  Languedoc')
    spires()
    r = Random(567)
    for depth,zone,base,ranges in (
            (31.179,hauts,3.044,[(-65.67,-11.473),(-3.21,65.57)]),
            (25.209,centre,3.966,[(-61.267,62.438)]),
            (19.017,loge,4.176,[(-59.462,59.317)])):
        for left,right in ranges:
            x = left
            while x<right-2.071:
                w = min(right-x,r.uniform(3.196,6.337))
                z = r.uniform(.0,.063)
                h = base+r.uniform(-.84,1.176)
                zone.house(x+w*.5,depth+r.uniform(-.41,.57),z,w,4.146,h,3,
                           r.choice((ivory,'cream',sand,'white',butter,champagne)),
                           r.choice((tiles,tiles,'tile','redtile','terracotta')),
                           r.uniform(-.161,.19),style='hip',bays=3,
                           chimneys=r.randrange(3),rise=r.uniform(.517,.893),trim=ivory)
                x += w+r.uniform(.037,.714)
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
            if v<-41.:
                spray(c,p,w*.837,y*.871,kind,r,.271)
                tassels(c,p,w,y,kind,r)
            else:
                spray(c,p,w,y,kind,r,detail)
    if well:
        b.vertical(.0,.0,.0,.117,.734,champagne,n=12)
        b.vertical(.0,.0,.079,.121,.644,'earth',n=12)
        for i in range(11):
            a = 2*i*pi/11
            b.tube((.176*cos(a),.176*sin(a),.133),(.649*cos(a),.649*sin(a),.133),
                   .023,iron,n=4)
    place(b,'Platane • Écorce',u,v,street)
    if v>10:
        zone = loge if v<17 else centre
        c.slots = {zone.tone(m):i for m,i in c.slots.items()}
    ob = place(c,'Linden canopy • Platane',u,v,street)
    ob['breeze'] = .331


def planes():
    group('12  •  Les platanes')
    r = Random(334)
    for x,v,h in ((-11.391,-3.077,4.579),(-17.537,-18.917,4.539),
                  (-25.597,-18.711,5.951),(-34.89,-18.367,6.41),
                  (-42.63,-18.713,5.041),(11.347,-1.37,4.411),
                  (13.176,-8.679,5.651),(15.893,-17.064,5.861),
                  (23.614,-25.476,5.417),(31.433,-25.497,4.41),
                  (41.167,-25.373,7.371),(49.177,-25.419,5.813)):
        tree(x,v,h,r.choice(('elm','plane','plane')),well=True)
    for x in (-48.1,-39.4,-29.47,-22.49,-14.33,10.83,18.734,26.91,35.44,47.71):
        tree(x,r.uniform(-31.891,-29.443),r.uniform(4.961,7.39),'plane',1,well=True)
    for x in (-41.9,-32.,-19.,-14.63,-12.049,13.27,17.943,24.,31.,39.8):
        tree(x,r.uniform(11.07,14.57),r.uniform(5.39,8.37),
             r.choice(('laurel','elm','cypress')),0)
    for x in (-51.3,-42.91,-35.43,-23.39,-18.89,-14.27,9.417,15.07,19.27,24.281,31.7,44.56):
        tree(x,16.713+.149*x,r.uniform(6.47,9.431),'cypress',0)


def luminaire(x,v,twins=False):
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
         8.641 if twins else 4.476,.51,'ffb25e')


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


def brasserie(x,v,tone,covered=False):
    b = city_parts()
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
        b.vertical(u,d,.231,.261,.149,oak,n=6)
        b.vertical(1.276*u,1.276*d,.201,.497,.047,oak,.104,n=5)
    place(b,'Café • Guéridon',x,v,street+.016)


def terrace():
    group('13  •  Cafés et jardins')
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
        brasserie(x,-16.977,bottle if i>10 else canvas,i%3!=2)
        if i%2:
            brasserie(x+.21,-20.681,rouge)
        if i%4==1:
            amphora(x-.313,-21.911,1.316)
    for i in range(14):
        x = 19.813+2.311*i
        brasserie(x,-23.726,rouge if i%4==2 else canvas,i%3!=1)
        if i%3:
            brasserie(x,-26.469,bottle)
        if i%4==1:
            amphora(x+.587,-27.947,1.537)
    for j in range(6):
        brasserie(17.116,-1.817-2.241*j,canvas,j%2==0)
    for x,v in ((-13.163,-21.817),(-21.273,-29.017),(-8.931,-34.437),
                (6.311,-31.936),(13.037,-23.817),(11.776,-15.916),
                (-3.947,-9.571),(1.167,-6.931),(1.761,-13.917)):
        amphora(x,v,1.247)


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
    strollers('Promenade • Matinée',493,[(*world(x,d),street+.017,n)
                                         for x,d,n in paths],summer,1.013)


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
    for x in (-37.239,20.871,44.713):
        for j in range(10):
            stripe(b,x,(j-4.5)*.431,.018,2.21,.233,.0,sand)
    place(b,'Ground cover • Tramway',*route,.0,crossing)
    c = city_parts()
    for i in range(-3,4):
        x = i*19.417+6.437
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


def cab(b,s):
    def section(x,v,h):
        return s*x,v,h
    for m,z0,z1,x0,x1,w0,w1 in ((deep,.171,.31,11.116,11.319,.614,.687),
                                (cerulean,.31,.819,11.319,11.357,.687,.661),
                                ('cool',.819,1.611,11.357,11.016,.661,.557),
                                (cerulean,1.611,1.817,11.016,10.811,.557,.583)):
        rows = []
        for z,x,w in ((z0,x0,w0),(z1,x1,w1)):
            ring = [section(a,v,z) for a,v in ((10.239,-.68),(x-.21,-w),
                    (x,-.821*w),(x+.081,.0),(x,.821*w),(x-.21,w),(10.239,.68))]
            rows.append(ring if s==1 else ring[::-1])
        rings(b,rows,m)
    for j in (-1,1):
        b.tube(section(11.39,j*.48,.796),section(11.061,j*.417,1.634),
               .031,cerulean,n=5)
        b.tube(section(11.327,j*.437,.597),section(11.46,j*.437,.576),
               .066,bulb if s==1 else rouge,n=7)
        b.tube(section(11.001,j*.699,1.391),section(11.103,j*.843,1.419),
               .054,iron,n=5)
    b.block(s*11.041,.0,1.661,.051,.641,.141,iron)
    b.block(s*11.084,.0,1.661,.039,.523,.057,'amber')
    b.block(s*11.337,.0,.379,.109,.537,.127,deep)


def carriage():
    b = city_parts()
    for i in range(-2,3):
        x = i*4.211
        b.block(x,.0,.679,3.976,1.381,.976,cerulean)
        b.block(x,.0,.303,3.991,1.41,.163,deep)
        b.block(x,.0,1.24,3.969,1.393,.79,iron)
        frieze(b,x,.0,[(1.607,4.013,1.411),(1.852,3.879,1.221)],cerulean)
        b.block(x,.047,1.913,2.147,.813,.171,zinc)
        for j in (-1,1):
            for k in (-1,1):
                u = x+1.217*j
                b.tube((u,k*.327,.18),(u,.53*k,.18),.173,iron,n=9)
        for j in range(5):
            u = x+(j-2)*.774
            m = ('smoke',curtain,'cool','smoke',smalt)[(i+j)%5]
            if j in (1,2):
                b.block(u,-.691,.913,.743,.05,1.382,deep)
                pane(b,u,-.726,.443,.641,1.076,m)
                b.block(u,-.733,.837,.67,.021,.043,cerulean)
            else:
                pane(b,u,-.719,.873,.677,.639,m)
                if (j+i)%3==1:
                    pane(b,u,-.726,1.462,.659,.036,'honey')
                swallow(b,u,-.743,.51+.11*sin(j+i),.49,1)
        b.block(x,-.701,1.621,3.951,.049,.039,chrome)
        if i<2:
            for k in range(4):
                b.block(x+2.007+k*.062,.0,1.023,.043,1.317,1.433,iron if k%2 else zinc)
    for s in (-1,1):
        cab(b,s)
        wire(b,[(-.886,s*.237,1.997),(.191,s*.237,2.613),
                (-.614,s*.237,3.243)],.031,iron)
    b.block(-.614,.0,3.291,.166,.979,.084,iron)
    place(b,'Comédie • Hirondelles',*track(3.616,-1.04),street+.017,crossing)
    for side in (-1,1):
        x,v = track(3.616+side*6.7,-1.71)
        wash('Hirondelles',(x,v,1.439),(x,v-1.647,.34),4.437,.791,'ffcf81')


lawn = 'Parterre'
gravel = 'Gravier'
surface(lawn,'929244',.863,texture=('525c27',(2,2,8),.043))
surface(gravel,'efd5af',.823,texture=('b09473',(9,9,11),.03))


def avenue(x,t):
    axis = 5.811+.297*t+4.019*sin(t*.087-.91)
    return track(axis+x,-10.117-t)


def beds():
    b = city_parts()
    def strip(u0,u1,t0,t1,z,m):
        panel(b,[(*avenue(x,t),street+z) for x,t in
                 ((u0,t0),(u0,t1),(u1,t1),(u1,t0))],m)
    for i in range(145):
        t = i*.859
        strip(-41.,41.,t,t+.859,.011,lawn)
        strip(-5.176,5.176,t,t+.859,.018,gravel)
        for s in (-1,1):
            for u,w,m in ((5.031,.271,peach),(5.317,.197,setts),
                           (13.467,2.711,peach),(14.796,.159,setts),
                           (22.173,3.331,gravel),(29.517,.213,peach)):
                strip(u*s-.5*w,u*s+.5*w,t,t+.859,.022,m)
        if i%33 in (21,22,23,24):
            strip(-41.,41.,t,t+.859,.024,peach)
    place(b,'Ground cover • Esplanade')


def bench(x,v,a):
    b = city_parts()
    for s in (-1,1):
        b.block(.643*s,.0,.191,.109,.367,.387,iron)
        b.block(.643*s,.153,.426,.059,.079,.449,iron)
    for k in range(3):
        b.block(.0,(k-1)*.127,.361,1.839,.113,.071,oak)
        b.block(.0,.183,.461+.094*k,1.851,.076,.081,'timber')
    place(b,'Banc',x,v,street+.016,a)


def oleander(x,v,h,scale=1.):
    b = city_parts()
    r = Random(round(x*1933-v*916))
    flowers = ('d54536','ce3852','e65e5a','f59991','fbdbbf','c72558')
    for j in range(11):
        a = j*2.399
        k = j/11
        w = (.833-.46*k)*scale
        rise = h*(.361+.519*k)
        p = Vector((w*cos(a),w*sin(a),rise))
        spray(b,p,.611*scale,h*.373,'laurel',r,False)
        if j%3==0:
            continue
        for i in range(32):
            theta = r.uniform(.0,2*pi)
            u = r.uniform(-.89,1.)
            side = sqrt(1.-u*u)*scale
            root = p+Vector((.587*side*cos(theta),.584*side*sin(theta),h*.363*u))
            cross = Vector((.097*cos(theta),.103*sin(theta),r.uniform(-.073,.091)))*scale
            ortho = Vector((sin(theta)*.037,-cos(theta)*.089,.107))*scale
            m = flowers[r.randrange(len(flowers))]
            panel(b,[root-cross,root-ortho,root+cross,root+ortho],m)
    ob = place(b,'Linden canopy • Bougainvillée',x,v,street+.036)
    ob['breeze'] = .361


def esplanade():
    """Cooler planes along the Charles de Gaulle promenade beyond the crossing."""
    group('15  •  L’Esplanade')
    beds()
    r = Random(498)
    for x in (-36.647,-26.047,-19.437,-10.351,11.147,18.367,27.681,34.267,45.141):
        u,v = track(x,-6.131)
        bench(u,v,crossing)
        if x not in (-10.351,11.147):
            oleander(*track(x+2.41,-6.143),r.uniform(1.267,2.041))
    for s in (-1,1):
        for t in (.9,7.7,14.3,23.4,31.9,39.7,45.3,54.7,61.9,69.7,79.4,84.9,94.7):
            x = r.uniform(6.433,7.976)*s
            # Keep the low flower beds by the tram clear of the avenue's canopy.
            h = r.uniform(5.071,8.717)
            m = r.choice(('elm','plane','plane'))
            if t>.9:
                tree(*avenue(x,t+1.131),h*min(.817,.261+t*.033),m,int(t<23))
            if t<87:
                oleander(*avenue(x,t-.19),r.uniform(1.139,2.074),r.uniform(.931,1.436))
            if t in (.9,14.3,31.9,54.7,69.7):
                luminaire(*avenue(4.716*s,t+.056),True)
                bench(*avenue(4.689*s,t+1.957),-s*pi*.5+.197)
        for k in range(11):
            t = k*8.676+2.419
            for u in (10.477,17.64,26.673,32.443):
                if u>19 and t>71:
                    continue
                pos = avenue(u*s+r.uniform(-.52,.497),t+r.uniform(-2.37,2.867))
                h = r.uniform(5.793,9.667)
                m = r.choice(('laurel','plane','elm'))
                if k or u>13:
                    tree(*pos,h*min(.773,.421+.2*k),m,0)
        for j in range(8):
            t = j*3.473+3.176
            for u in (10.677,16.44,19.137):
                oleander(*avenue(u*s,t),r.uniform(1.161,2.374),r.uniform(.873,1.717))
    groups = []
    for k in range(19):
        t = k*4.537+r.uniform(-1.336,1.661)
        u = r.uniform(-3.317,3.161)
        groups.append((*world(*avenue(u,t)),street+.024,r.randint(1,3)))
    for x in (-38.,-31.,-23.,-19.,-13.1,-9.2,-4.5,3.1,8.7,13.7,19.2,27.8,36.3):
        groups.append((*world(*track(x,r.uniform(-8.981,-3.647))),street+.017,r.randint(1,3)))
    strollers('Esplanade • Voyageurs',732,groups,summer,.987)


def tassels(b,p,w,h,m,r):
    """Small offset leaf masses break the sun-facing cheeks of the close planes."""
    palette = crowns[m]
    for j in range(17):
        a = .481+j*2.399
        t = r.uniform(-.707,1.)
        reach = sqrt(1.-t*t)
        direction = Vector((w*reach*cos(a),w*reach*sin(a),h*t))
        q = p+direction*r.uniform(.783,.983)
        k = w*r.uniform(.17,.347)
        sides = [q+Vector((cos(i*1.257+a),sin(i*1.257+a),
                            r.uniform(-.357,.541)))*k for i in range(5)]
        top = q+up*(k*r.uniform(.674,1.314))
        underside = q-up*(k*.951)
        index = r.choice((0,1,1,2)) if t<-.11 else r.choice((1,2,2,3))
        for i in range(5):
            tip = sides[i]
            tint_index = min(4,index+r.randrange(3))
            panel(b,[sides[i-1],tip,top],palette[tint_index])
            panel(b,[tip,sides[i-1],underside],palette[index])
            if i%2==0:
                # A little upward-facing highlight, broad enough to survive the leaf atlas.
                z = tip+up*k*.337
                axis = tip-q
                ortho = Vector((-axis.y,axis.x,r.uniform(-.27,.31)*k))
                panel(b,[z-axis*.454,z-ortho*.366,z+axis*.438+up*.311*k,z+ortho*.326],
                      palette[min(4,tint_index+1)])


landscape()
opera()
roof()
fountain()
pavilion()
streets()
surrounding_roofs()
square()
planes()
terrace()
visitors()
tramway()
carriage()
esplanade()
