"""Stuttgart. Across Schlossplatz to the Neues Schloss and the hillside.

The column anchors the axis of the Ehrenhof. One diagonal through the
square opens onto a music pavilion, the other onto the fountains. Farther
up the valley the blocks give way to vineyards and the television tower.
"""
from math import atan, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 9.706
sight = radians(pitch)
distance = focus*1.376
aim_camera(xyz(0,-distance*cos(sight),3.338+distance*sin(sight)),pitch,374)
axis = radians(-18.369)
hall = 16.426
front = 6.827
wing = 10.217
kiosk = (12.673,-5.773)
plinth = .128
mast = (8.991,41.317)


def rotate(x,y,a,u,v):
    return x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)


def platz(u,v):
    return rotate(-3.749,.67,axis,u,v)


def native(x,d):
    return rotate(0,0,-axis,x+3.749,d-.67)


def place(b,name,u=0.,v=0.,z=0.,a=0.):
    return b.draw(name,*platz(u,v),z,axis+a)


def palace(b,name,u=0.,v=0.,a=0.):
    return place(b,'Schloss • '+name,u,v,plinth,a)


def wash(label,p,q,power,size,tint='ffbf6c'):
    def world(u,v,z):
        return xyz(*platz(u,v),z)
    ob = lamp(label,world(*p),power,size,tint,world(*q))
    for frame,phase in moments:
        levels = dict(day=.013,dawn=.477,evening=.241,dusk=.831,night=1.)
        key(ob.data,'energy',power*levels[phase],frame)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def egg(b,x,y,z,r,h,m,n=8):
    lathe(b,x,y,[(z-h,r*.296),(z-.419*h,r*.882),(z+.179*h,r),
                 (z+.796*h,r*.618),(z+h,r*.249)],m,n)


def wire(b,path,r,m,n=5):
    for p,q in zip(path,path[1:]):
        b.tube(p,q,r,m,n=n)


stone = 'Stubensandstein'
cream = 'Sandstein'
rose = 'Gartenflügel'
light = 'Muschelkalk'
shade = 'Keuper'
base = 'Granit'
shadow = 'Schwelle'
slate = 'Schiefer'
lead = 'Blei'
bronze = 'Wappen'
gilt = 'Blattgold'
green = 'Grünspan'
patina = 'Patina'
dark = 'Gusseisen'
enamel = 'Smaragd'
fire = 'Abendlicht'
city_bond(surface(stone,'e9b976',.71,texture=('ac7959',(9,8,12),.009)),True)
surface(cream,'f4cd92',.73,texture=('c99264',(11,9,13),.009))
surface(rose,'f6bd94',.74,texture=('c8856b',(11,9,8),.009))
surface(light,'fff1d6',.68,texture=('dcc6a3',(8,7,11),.008))
surface(shade,'bb9067',.69,texture=('8c6749',(7,11,7),.008))
surface(base,'c7b6ad',.57,texture=('8e7467',(16,18,17),.011))
surface(shadow,'3f3035',.62)
surface(slate,'646580',.42,.23,('292c42',(12,14,17),.009))
surface(lead,'9090a3',.43,.46,('4a4963',(8,9,7),.006))
surface(bronze,'98673f',.39,.42,('493127',(3,5,2),.004))
surface(gilt,'ffcd58',.32,.61,('d47714',(6,7,8),.003),.357)
surface(green,'50795f',.4,.37,('293a38',(8,13,5),.006))
surface(patina,'88a580',.42,.31,('436251',(7,12,7),.004))
surface(dark,'355045',.41,.52,('102529',(6,7,4),.004))
surface(enamel,'26816a',.37,.33,('174740',(7,7,8),.003))
surface(fire,'ffbf6a',.26,.25,('a45e27',(11,11,2),.001),1.29)
windows = ('smoke','cool','cool','curtain','smoke','cool','curtain','honey',fire)


def window(b,x,z,w,h,pane_mat,*,curve=0.,rich=False,trim=cream):
    y = -.023
    mid = z+(h-curve)*.5
    if curve:
        arch(b,x,y,z,w,h,curve,shadow,8)
        arch(b,x,y-.011,z+.02,w-.047,h-.059,curve-.021,pane_mat,8)
        archivolt(b,x,y-.071,z+h-curve,w*.5,curve,.046,.131,trim,8)
        b.block(x,y-.063,z+h,.126,.151,.106,light)
        b.block(x,y-.026,z+h-curve,w,.019,.019,bronze)
    else:
        pane(b,x,y,z,w,h,shadow)
        pane(b,x,y-.013,z+.027,w-.049,h-.046,pane_mat)
        b.block(x,y-.037,z+h+.019,w+.112,.117,.061,trim)
    for s in (-1,1):
        b.block(x+s*(w*.5+.022),y-.021,mid,.044,.109,h-curve,trim)
    b.block(x,y-.048,z,w+.161,.179,.067,trim)
    b.block(x,y-.026,mid,.024,.023,h-curve,bronze)
    for j in range(1+(1 if rich else 0)):
        b.block(x,y-.028,z+(h-curve)*(.632 if j==0 else .311),w,.022,.023,bronze)
    if rich:
        for s in (-1,1):
            b.block(x+s*.374*w,y-.071,z-.053,.081,.152,.128,shade)
        if curve:
            for j in range(1,4):
                a = j*pi/4
                top = z+h-curve
                b.tube((x,y-.038,top),(x+w*.5*cos(a),y-.038,top+curve*sin(a)),.013,bronze,n=4)


def capital(b,x,y,z,r,trim):
    lathe(b,x,y,[(z,r),(z+.134*r,1.273*r),(z+.769*r,1.361*r),
                 (z+1.009*r,1.647*r)],trim,10)
    b.block(x,y,z+1.246*r,r*3.399,r*3.439,.508*r,light)
    for s in (-1,1):
        b.tube((x+s*r,y-.877*r,z+.766*r),(x+s*r,y-1.516*r,z+.766*r),
               r*.503,trim,n=9)


def order(b,x,y,z,h,r,trim=light):
    b.block(x,y,z+r*.364,r*3.028,r*3.141,r*.728,trim)
    lathe(b,x,y,[(z+.704*r,1.363*r),(z+r,1.393*r),(z+1.229*r,r*1.053),
                 (z+h-r*1.234,r*.917)],trim,10)
    capital(b,x,y,z+h-r*1.346,r*.917,trim)


def balustrade(b,x,y,z,w,m,n,h=.327):
    b.block(x,y,z+.029,w,.137,.078,m)
    b.block(x,y,z+h,w,.163,.058,m)
    for j in range(n):
        u = x+w*((j+.5)/n-.5)
        if j%5==0:
            b.block(u,y,z+h*.5,.107,.128,h,m)
        else:
            b.vertical(u,y,z+.043,z+h-.018,.048,m,.024,n=5)


def roof(b,x,y,z,w,d,h,*,dormers=0):
    a,c = w*.5+.074,d*.5+.089
    turn = min(.218*h,.323)
    frieze(b,x,y,[(z,w+.146,d+.178),(z+.766*h,w-turn*2,d-turn*2),
                  (z+h,max(.067,w-turn*5),max(.067,d-turn*5))],slate)
    b.block(x,y,z+h,w-turn*5+.049,d-turn*5+.047,.046,lead)
    if not dormers:
        return
    for i in range(dormers):
        u = x+w*((i+.5)/dormers-.5)
        width = min(.383,w/dormers*.474)
        t = y-c+.041
        b.block(u,t+.123,z+.277*h,width,.367,.571*h,lead)
        pane(b,u,t-.071,z+.111*h,width*.644,h*.364,'cool' if i%4 else 'curtain')
        b.block(u,t-.048,z+.549*h,width+.132,.176,.047,light)
        polygon(b,[(u-width*.63,z+h*.561),(u+width*.63,z+h*.561),
                   (u,z+.733*h)],t-.11,.447,slate)
    for i in range(round(w/.523)):
        u = x-a+.306+i*.523
        wire(b,[(u,y-c,z),(u,y-c+turn+.066,z+.769*h)],.014,lead,4)


def cornice(b,w,d,h):
    for z,t,k,m in ((.153,.119,.288,base),(.337,.097,.087,light),
                    (1.431,.157,.109,cream),(1.537,.183,.071,light),
                    (2.979,.142,.093,cream),(h-.243,.154,.077,shade),
                    (h-.158,.207,.098,cream),(h-.033,.287,.118,light)):
        b.block(0,d*.5,z,w+t,d+t,k,m)


def elevation(b,w,n,r,*,end=False):
    """Rusticated ground level, a piano nobile and a shorter attic storey."""
    span = w/n
    for j in range(n):
        x = ((j+.5)/n-.5)*w
        middle = end and j==n//2
        bottom = .061 if middle else .37
        window(b,x,bottom,span*(.639 if middle else .502),1.294-bottom,
               fire if middle else r.choice(windows),curve=.224,trim=light)
        window(b,x,1.729,span*.513,1.071,r.choice(windows),rich=True,trim=light)
        window(b,x,3.139,span*.447,.327,r.choice(windows),trim=cream)
        if j%2==0 or end:
            e = span*.413
            polygon(b,[(x-e,2.841),(x+e,2.841),(x,2.999)],-.137,.146,light)
        else:
            b.block(x,-.079,2.877,span*.758,.146,.068,cream)
        if j<n-1:
            u = x+span*.5
            b.block(u,-.031,.851,.138,.132,1.101,shade)
            b.block(u,-.033,2.257,.125,.094,1.375,cream)
            b.block(u,-.066,2.871,.186,.148,.126,light)
    for s in (-1,1):
        x = s*(w*.5-.096)
        b.block(x,-.041,1.845,.211,.127,3.257,cream)
        for j in range(5):
            b.block(x,-.073,.433+j*.202,.273,.158,.182,light)
    if end:
        for side in (-1,1):
            order(b,side*.522*span,-.234,1.497,1.466,.081)
        b.block(0,-.139,1.501,span*1.768,.546,.116,cream)
        balustrade(b,0,-.349,1.501,span*1.642,dark,11,.254)
        b.block(0,-.166,2.997,span*1.648,.37,.091,light)
        polygon(b,[(-span*.916,3.04),(span*.916,3.04),(0,3.387)],-.311,.339,light)


def urn(b,x,y,z,h,m):
    lathe(b,x,y,[(z,h*.233),(z+h*.094,h*.253),(z+h*.263,h*.152),
                 (z+h*.516,h*.349),(z+h*.766,h*.269),(z+h*.837,h*.339),
                 (z+h*.893,h*.106),(z+h,h*.046)],m,8)


def wings():
    w = 3.851
    length = hall-front
    depth = 3.913
    width = 2*wing+w
    b = city_parts()
    b.block(0,depth*.5,1.861,width,depth,3.749,stone)
    cornice(b,width,depth,3.72)
    roof(b,0,depth*.5,3.732,width,depth,1.084,dormers=26)
    palace(b,'Corps de logis',0,hall)
    r = Random(917)
    for s in (-1,1):
        x = wing*s
        span = wing-w*.5-2.252
        side = city_parts()
        elevation(side,span,7,r)
        palace(side,'Ehrenhof',s*(2.252+.5*span),hall)
        main = city_parts()
        main.block(0,length*.5,1.838,w,length+.048,3.731,rose if s<0 else stone)
        cornice(main,w,length,3.72)
        elevation(main,w,3,r,end=True)
        balustrade(main,0,-.042,3.735,w+.129,cream,21,.231)
        for i in (-1,0,1):
            urn(main,i*1.374,-.053,3.941,.463,light)
        for i in range(5):
            main.block(0,-.109-.107*i,.013-.026*i,1.684+.181*i,.331,.054,light)
        palace(main,'Gartenflügel' if s<0 else 'Stadtflügel',x,front)
        can = city_parts()
        roof(can,0,0,3.723,length+.453,w,1.027,dormers=9)
        palace(can,'Seitenflügel',x,front+.5*length,-s*pi/2)
        for side in (1,-1):
            face = city_parts()
            elevation(face,length,9,r)
            palace(face,'Hoffassade',x-s*side*w*.5,front+.5*length,-s*side*pi/2)
        flank = city_parts()
        elevation(flank,depth,4,r)
        palace(flank,'Rückflügel',s*(wing+.5*w),hall+depth*.5,s*pi/2)


def figure(b,x,y,z,h,m,*,pose=0):
    """Draped seated figures clustered about the plinth and tympanum."""
    def p(u,v,t):
        return x+h*u,y+h*v,z+h*t
    b.tube(p(.05,-.116,.019),p(0,-.259,.343),h*.157,m,h*.17,n=7)
    b.tube(p(0,-.259,.327),p(-.037,.014,.39),h*.17,m,h*.166,n=7)
    b.tube(p(-.031,0,.387),p(0,-.058,.767),h*.132,m,h*.169,n=8)
    b.tube(p(0,-.06,.718),p(.029,-.089,.874),h*.117,m,h*.096,n=7)
    egg(b,*p(.027,-.106,.879),h*.089,h*.121,m,7)
    for s in (-1,1):
        elbow = p(s*.213,-.146,.538)
        b.tube(p(.125*s,-.067,.73),elbow,h*.074,m,h*.066,n=6)
        b.tube(elbow,p(s*.143,-.318,.522+.14*s*pose),h*.064,m,h*.041,n=6)


def gable(b,y):
    for i,(w,k,m) in enumerate(((4.896,.957,light),(4.217,.786,shade),(3.764,.689,cream))):
        polygon(b,[(-.5*w,4.033),(.5*w,4.033),(0,4.033+k)],y-.037*i,.226,m)
    b.block(0,y+.031,4.011,4.898,.379,.114,light)
    for s in (-1,1):
        b.tube((s*2.459,y-.067,4.017),(0,y-.067,5.008),.074,light,n=7)
        figure(b,s*.716,y-.119,4.086,.447,light,pose=s)
        for i in range(6):
            u = s*(1.026+.143*i)
            b.tube((u,y-.117,4.105),(u-.181*s,y-.106,4.419-.046*i),.061,light,.016,n=6)
        for i in range(3):
            u = s*(.126+.474*i)
            urn(b,u,y,4.973-abs(u)*.398,.271,light)
    b.tube((0,y-.1,4.367),(0,y-.215,4.367),.317,light,n=16)
    b.tube((0,y-.193,4.367),(0,y-.229,4.367),.25,gilt,n=14)
    for i in (-1,0,1):
        b.block(0,y-.232,4.346+.126*i,.354-.066*abs(i),.042,.049,bronze)
    urn(b,0,y-.146,4.661,.173,gilt)


def flag(b,x,y,z,w):
    b.vertical(x,y,z-1.661*w,z,.024,bronze,n=7)
    egg(b,x,y,z,.048,.066,gilt,7)
    def point(t,s):
        return (x+w*t,y+w*.144*sin(t*pi*2.5),z-w*(.091+.106*t+s*.631+.028*sin(t*5)))
    for i in range(9):
        for j,m in enumerate(('222331',gilt)):
            panel(b,[point(i/9,j/2),point(i/9,(j+1)/2),point((i+1)/9,(j+1)/2),
                     point((i+1)/9,j/2)],m)


def portal():
    b = city_parts()
    d = .952
    b.block(0,d*.5,1.961,4.469,d+.071,3.932,stone)
    cornice(b,4.469,d,3.962)
    for i in (-1,0,1):
        x = i*1.292
        window(b,x,.061,.856,1.176,('curtain',fire,'smoke')[i+1],curve=.391,rich=True)
        window(b,x,1.71,.877,1.816,('honey','cool',fire)[i+1],curve=.427,rich=True,trim=light)
        for j in (-1,1):
            b.block(x+j*.107,-.046,2.457,.023,.071,1.341,bronze)
    b.block(0,-.517,1.427,4.536,1.168,.197,cream)
    b.block(0,-.528,1.56,4.714,1.174,.106,light)
    for i in (-2.048,-1.779,-.648,.648,1.779,2.048):
        order(b,i,-.846,.009,1.337,.114)
        order(b,i,-.353,1.567,2.198,.117)
    b.block(0,-.213,3.827,4.643,.633,.157,cream)
    balustrade(b,0,-.973,1.559,4.417,light,31,.316)
    gable(b,-.52)
    for s in (-1,1):
        b.block(s*2.294,-1.062,.343,.46,.59,.659,cream)
        b.block(s*2.294,-1.063,.712,.524,.632,.114,light)
        figure(b,s*2.294,-1.022,.779,.787,light,pose=-s)
    for i in range(4):
        b.block(0,-1.134-i*.144,-.014-.032*i,4.182+.181*i,.323,.054,light)
    lathe(b,0,1.531,[(4.141,1.562),(4.789,1.512),(4.811,1.628),(4.969,1.647)],cream,
          20,pi/20,stretch=.934)
    lathe(b,0,1.531,[(4.964,1.637),(5.292,1.583),(5.517,1.257),
                      (5.713,.833),(5.77,.198)],slate,24,stretch=.934)
    for i in range(16):
        a = 2*pi*i/16
        wire(b,[(r*cos(a),1.531+r*.934*sin(a),z)
                for r,z in ((1.647,4.971),(1.601,5.294),(1.276,5.534),
                            (.841,5.729),(.119,5.786))],.026,lead)
    b.vertical(0,1.531,5.73,5.874,.172,cream,n=10)
    flag(b,0,1.531,6.941,.801)
    palace(b,'Mittelrisalit',0,hall-d)


def schloss():
    group('08  •  Neues Schloss')
    b = city_parts()
    y = (front+hall+3.963)*.5
    b.block(0,y,.045,24.882,hall-front+4.684,.097,base)
    b.block(0,y,.109,24.781,hall-front+4.551,.038,light)
    place(b,'Ehrenhof • Fundament')
    wings()
    portal()
    for s in (-1,1):
        wash('Ehrenhof',(s*5.748,hall-3.432,.459),(s*5.36,hall,2.34),167,2.943)
        wash('Seitenflügel',(s*5.233,11.971,.603),(s*8.163,11.884,2.524),187,2.914)
        wash('Risalte',(s*wing,front-3.712,.397),(s*wing,front,2.538),176,2.271)
    wash('Portal',(-.569,hall-5.456,.352),(0,hall-1.438,3.31),294,3.797)


def concordia():
    """Folded bronze gown, outstretched wings and gilt olive branch."""
    b = city_parts()
    # The folds twist around the standing leg, revealing the forward foot.
    rows = []
    for z,x,y,r in ((.012,.019,-.053,.278),(.223,.039,-.034,.219),
                    (.616,.032,.026,.177),(.817,.024,.004,.137),
                    (1.051,-.011,-.026,.206),(1.138,0,-.033,.148)):
        row = []
        for j in range(22):
            a = (j+.633*z)*pi/11
            w = r*(1.137 if j%2 else .911)
            row.append((x+w*cos(a),y+w*.873*sin(a),z))
        rows.append(row)
    rings(b,rows,green)
    b.tube((.01,-.053,1.102),(.047,-.081,1.296),.073,green,n=7)
    egg(b,.053,-.084,1.316,.116,.149,patina)
    egg(b,.039,-.031,1.382,.119,.119,green)
    lathe(b,.046,-.062,[(1.351,.131),(1.391,.143),(1.42,.136)],gilt,10)
    for s in (-1,1):
        for j in range(8):
            # The tapered tips fan away from the shoulders.
            start = (s*.089,.066,.714+j*.047)
            end = (s*(.42+j*.042),.157+j*.021,.809+.114*j)
            collar = (s*(.32+j*.021),.171+j*.016,.836+.089*j)
            m = patina if j%3==0 else green
            b.tube(start,collar,.079,m,.071,n=6)
            b.tube(collar,end,.071,m,.012,n=6)
        wire(b,[(s*.093,.086,1.073),(s*.327,.151,1.361),
                (s*.63,.253,1.574),(s*.729,.311,1.629)],.026,gilt)
        elbow = (.293*s,-.115,1.096+.135*s)
        hand = (.488*s,-.229,1.123+.344*s)
        b.tube((s*.133,-.037,1.048),elbow,.098,green,.064,n=8)
        b.tube(elbow,hand,.061,patina,.032,n=7)
        egg(b,*hand,.051,.066,patina)
    b.tube((.416,-.199,1.382),(.727,-.263,1.79),.022,gilt,n=5)
    for j in range(6):
        u = .472+.046*j
        z = 1.458+.062*j
        s = 1 if j%2 else -1
        b.tube((u,-.251,z),(u+s*.091,-.283,z+.091),.034,gilt,.006,n=5)
    archivolt(b,-.493,-.237,.621,.136,.139,.047,.046,gilt,16,0,2*pi)
    place(b,'Concordia',0,0,9.034,.392)


def column():
    group('09  •  Jubiläumssäule')
    b = city_parts()
    for j in range(4):
        w = 3.362-.217*j
        b.block(0,0,.058+.096*j,w,w,.108,base if j%2 else light)
    frieze(b,0,0,[(.389,2.207,2.207),(.471,2.284,2.284),(.532,2.184,2.184),
                  (.631,1.451,1.451),(1.904,1.408,1.408)],cream)
    b.block(0,0,1.964,1.644,1.644,.129,light)
    b.block(0,0,2.046,1.496,1.496,.087,shade)
    lathe(b,0,0,[(2.07,.829),(2.193,.847),(2.274,.718),(2.462,.623)],light,12,pi/12)
    lathe(b,0,0,[(2.453,.674),(2.511,.672),(2.57,.547),(2.636,.487)],bronze,24)
    lathe(b,0,0,[(2.594,.529),(2.647,.531),(2.711,.449)],gilt,24)
    lathe(b,0,0,[(2.669,.436),(3.082,.448),(7.977,.366),(8.183,.39)],base,28)
    lathe(b,0,0,[(8.169,.448),(8.238,.451),(8.266,.403),(8.638,.582),
                 (8.717,.641),(8.804,.594)],green,20)
    for z,r in ((8.207,.457),(8.699,.651),(8.828,.609)):
        b.vertical(0,0,z-.047,z+.047,r,gilt,n=24)
    for i in range(15):
        a = 2*pi*i/15
        p = (.452*cos(a),.452*sin(a),8.237)
        q = (.537*cos(a),.537*sin(a),8.588)
        b.tube(p,q,.037,gilt,.089,n=6)
        egg(b,*q,.114,.099,gilt,7)
    b.vertical(0,0,8.837,9.048,.381,bronze,.292,n=14)
    place(b,'Säule • Granit')
    for i in range(4):
        a = i*pi/2
        c = city_parts()
        c.block(0,-.731,1.231,.978,.083,.819,shade)
        c.block(0,-.764,1.231,.891,.078,.737,green)
        for j in range(7):
            x = (j-3)*.116
            h = .291+.133*cos(j*3.1)
            c.vertical(x,-.831,.996,1.01+h,.061,patina,.039,n=5)
            egg(c,x,-.833,1.032+h,.056,.069,patina,6)
        for s in (-1,1):
            c.block(s*.566,-.736,1.263,.132,.137,1.137,light)
            c.block(0,-.748,1.267+s*.506,1.156,.146,.061,light)
        c.block(.884,-.891,.534,.581,.593,.149,cream)
        place(c,'Reliefs',0,0,0,a)
        statue = city_parts()
        figure(statue,0,0,.589,.904,green,pose=1 if i%2 else -1)
        place(statue,'Stände',*rotate(0,0,a,.884,-.891),0,a+pi/4)
    concordia()
    b = city_parts()
    for i in range(12):
        th = i*pi/6
        x,y = 2.739*cos(th),2.739*sin(th)
        b.vertical(x,y,.012,.398,.038,dark,n=7)
        egg(b,x,y,.427,.058,.071,green)
        if i%3!=1:
            wire(b,[(2.739*cos(th+u*pi/42),2.739*sin(th+u*pi/42),
                     .357-.163*sin(u*pi/7)) for u in range(8)],.014,dark,4)
    place(b,'Kettengeländer')
    wash('Postament',(1.18,-2.951,.209),(0,0,2.28),68,1.369)
    wash('Concordia',(-1.194,-2.363,7.891),(0,0,9.811),173,1.627,'ffd07d')


def pavilion(b,name,a=0):
    return place(b,'Musikpavillon • '+name,*kiosk,0,a)


def musikpavillon():
    """Octagonal ironwork, horseshoe arches and a folded verdigris roof."""
    group('10  •  Musikpavillon')
    b = city_parts()
    lathe(b,0,0,[(.016,2.151),(.143,2.159),(.227,2.038),(.596,2.038),
                 (.667,2.138),(.716,2.138)],base,8,pi/8)
    b.vertical(0,0,.714,.746,2.043,'timber',n=8)
    for j in range(8):
        a = pi/4*(j+.5)
        x,y = 1.921*cos(a),1.921*sin(a)
        lathe(b,x,y,[(.716,.119),(.956,.106),(1.013,.073),(2.069,.059),
                     (2.176,.136),(2.484,.139)],dark,8)
        for z,k in ((.994,.102),(2.093,.086),(2.171,.133)):
            b.vertical(x,y,z-.026,z+.026,k,gilt,n=8)
    profile = [(2.443,2.214),(2.497,2.247),(2.609,2.181),
               (2.842,1.487),(3.069,.869),(3.214,.624),(3.249,.492)]
    lathe(b,0,0,[(2.346,2.062),(2.449,2.254),(2.511,2.229)],dark,8,pi/8)
    lathe(b,0,0,profile,green,8,pi/8)
    for i in range(8):
        a = pi/4*(i+.5)
        wire(b,[(r*cos(a),r*sin(a),z+.018) for z,r in profile],.034,patina,6)
        egg(b,2.216*cos(a),2.216*sin(a),2.598,.068,.119,gilt)
    lathe(b,0,0,[(3.229,.511),(3.296,.558),(3.363,.318),
                 (3.414,.183),(3.479,.053)],dark,8,pi/8)
    egg(b,0,0,3.537,.103,.131,gilt)
    b.vertical(0,0,3.597,3.862,.024,dark,n=5)
    b.tube((-.181,0,3.81),(.187,0,3.81),.023,gilt,n=5)
    pavilion(b,'Kupferdach')
    for i in range(8):
        p = city_parts()
        y = -1.776
        for z in (2.236,2.371):
            p.block(0,y,z,1.551,.115,.073,dark)
        archivolt(p,0,y-.044,1.744,.609,.592,.061,.088,dark,14)
        archivolt(p,0,y-.043,1.744,.583,.555,.019,.043,gilt,14)
        for s in (-1,1):
            p.tube((s*.666,y,1.692),(s*.534,y,1.771),.046,dark,n=5)
            for j in range(3):
                u = (.361+.141*j)*s
                archivolt(p,u,y-.031,2.221-.121*j,.093,.104,.026,.071,enamel,8,0,2*pi)
            p.tube((s*.296,y,2.289),(s*.631,y,1.992),.027,green,n=6)
        for j in range(9):
            u = (j-4)*.157
            p.tube((u,y-.059,2.302),(u,y-.091,2.302),.033,gilt,n=6)
        if i==0:
            for j in range(6):
                h = .128+j*.103
                p.block(0,-2.731+j*.147,.5*h,1.036,.253,h,cream)
            for s in (-1,1):
                p.tube((s*.507,-2.76,.514),(s*.507,-1.981,1.089),.033,dark,n=6)
                p.vertical(s*.507,-2.739,.118,.533,.027,dark,n=6)
        else:
            for level in (.788,1.143):
                p.block(0,y,level,1.434,.089,.067,dark)
            for j in range(6):
                x = (j-2.5)*.227
                p.tube((x-.117,y,.792),(x+.117,y,1.143),.016,dark,n=4)
                p.tube((x+.117,y,.792),(x-.117,y,1.143),.016,dark,n=4)
                p.tube((x,y,.986),(x,y-.04,.986),.044,gilt,n=6)
        p.vertical(0,-1.47,2.029,2.452,.017,dark,n=5)
        egg(p,0,-1.47,1.992,.084,.104,'opal')
        pavilion(p,'Bogen',i*pi/4)
    wash('Pavillon',(*kiosk,2.322),(*kiosk,.801),43,1.911,'ffac45')


def fernsehturm():
    """A tapering concrete shaft and the four-storey observation basket."""
    group('11  •  Hoher Bopser')
    tower = District('Fernsehturm',368,.206)
    b = city_parts()
    lathe(b,0,0,[(-.711,.417),(.051,.355),(.957,.267),(2.216,.179),
                 (3.361,.137),(4.208,.117)],light,20)
    lathe(b,0,0,[(4.059,.104),(4.184,.344),(4.324,.405),
                 (4.373,.408)],'zinc',20)
    for j in range(4):
        z = 4.367+j*.142
        b.vertical(0,0,z,z+.108,.387+.011*j,'cool' if j<2 else fire,n=20)
        b.vertical(0,0,z+.104,z+.143,.419+.012*j,light,n=20)
    for i in range(16):
        a = i*pi/8
        b.vertical(.406*cos(a),.406*sin(a),4.367,4.929,.016,lead,n=5)
    b.vertical(0,0,4.933,5.021,.439,'zinc',.327,n=20)
    b.vertical(0,0,5.005,5.123,.191,light,.159,n=16)
    for i in range(11):
        z = 5.106+.132*i
        b.vertical(0,0,z,z+.134,.079-.004*i,'c1392d' if i%2==0 else light,n=8)
    egg(b,0,0,6.561,.027,.033,'ff4c29')
    tower.finish(b,*mast,-1.116)


def grade(x,d):
    return -max(0.,d-25.)*.099


def ground():
    group('12  •  Schlossplatz')
    surface('Schlossplatz','c4b5a3',.73,texture=('8f8378',(8,9,13),.009))
    setts()
    def road(i,j):
        x,d = 2*i-65,2*j-119
        return xyz(x,d,grade(x,d))
    grid_mesh('Road bed',65,81,road,'Schlossplatz')


def front_roofs():
    """Dormer cheeks meet the lower pitch of the two narrow wings."""
    for s in (-1,1):
        b = city_parts()
        for j in (-1,0,1):
            u = j*1.144
            z = 3.759
            b.block(u,.056,z+.258,.511,.619,.466,lead)
            pane(b,u,-.263,z+.078,.349,.381,light)
            pane(b,u,-.278,z+.092,.266,.316,'cool' if j else 'curtain')
            b.block(u,-.278,z+.467,.603,.178,.065,light)
            polygon(b,[(u-.337,z+.487),(u+.337,z+.487),(u,z+.701)],-.33,.787,slate)
        palace(b,'Stirngauben',s*wing,front)
        if s<0:
            continue
        along = city_parts()
        for j in range(9):
            u = (j-4)*(hall-front)/9
            z = 3.797
            along.block(u,.115,z+.194,.391,.334,.469,lead)
            pane(along,u,-.061,z+.04,.243,.283,'smoke')
            along.block(u,-.054,z+.394,.512,.168,.058,light)
            polygon(along,[(u-.284,z+.437),(u+.284,z+.437),(u,z+.641)],-.111,.463,slate)
        palace(along,'Stadtflügel • Dach',wing+1.929,.5*(hall+front),pi/2)


def wappentier(sign):
    """Rearing stag and lion, cast in iron on granite plinths."""
    b = city_parts()
    frieze(b,0,0,[(0,1.217,.716),(.196,1.146,.682),(.279,.991,.546),
                  (1.042,.924,.536),(1.129,1.132,.712),(1.243,1.166,.703)],base)
    b.block(0,0,1.292,1.089,.592,.103,cream)
    def p(x,z,y=0.):
        return -x*sign,y,z+1.343
    egg(b,*p(-.272,.416),.126,.163,dark,7)
    b.tube(p(-.27,.423),p(.063,.587),.139,dark,.147,n=8)
    b.tube(p(.051,.587),p(.164,.846),.134,dark,.089,n=7)
    egg(b,*p(.183,.883),.116,.139,dark if sign<0 else green,7)
    b.tube(p(.198,.883),p(.373,.84),.093,dark,.052,n=7)
    for s in (-1,1):
        t = s*.081
        b.tube(p(-.233,.394,t),p(-.367,.179,t),.067,dark,.043,n=6)
        b.tube(p(-.367,.179,t),p(-.299,.019,t),.042,dark,.033,n=5)
        b.tube(p(.063,.567,t),p(.237,.526,t),.062,dark,.047,n=6)
        b.tube(p(.237,.526,t),p(.367,.414,t),.043,dark,.036,n=6)
        if sign<0:
            wire(b,[p(.137,.958,t),p(-.013,1.067,t),p(-.048,1.211,t)],.022,dark)
            for j in range(3):
                b.tube(p(-.013,1.044+.05*j,t),p(.104-.087*j,1.183+.046*j,t),
                       .019,dark,.006,n=5)
        else:
            for j in range(3):
                egg(b,*p(.121-.042*j,.891-.068*j,t),.103,.122,dark,7)
    egg(b,*p(.294,.247,-.109),.182,.242,green)
    for j in (-1,0,1):
        b.block(*p(.294,.253+.079*j,-.276),.152,.029,.024,gilt)
    if sign>0:
        wire(b,[p(-.321,.446),p(-.511,.483),p(-.572,.714),p(-.446,.815)],.025,dark)
    place(b,'Hirsch' if sign<0 else 'Löwe',sign*3.448,5.759)


def court():
    front_roofs()
    for s in (-1,1):
        wappentier(s)
        rail = city_parts()
        for j in range(4):
            x = (4.156+1.169*j)*s
            rail.block(x,5.759,.272,.219,.233,.561,base)
            rail.block(x,5.759,.537,.281,.27,.093,light)
            if j:
                wire(rail,[(x-s*t*1.169/7,5.759,.445-.237*sin(pi*t/7)) for t in range(8)],
                     .019,dark,4)
        place(rail,'Ehrenhof • Kette')
        wash('Wappentiere',(s*3.131,4.161,.133),(s*3.448,5.759,1.496),26,1.089)


def hillside(x,d):
    # A shallow saddle between two vineyard slopes.
    roll = .472*sin(x*.313)+.246*sin(.893*x+d*.181)
    lo = exp(-((x-7.739)/8.446)**2)
    return (.683+1.037*(1.-lo)+roll-.038*max(0.,23.-abs(x))
            -.032*(d-51.278+2.834*sin(x*.214))**2)


def vineyards():
    group('14  •  Weinberge')
    ridge('Schurwald',685,78,-4.876,1.479,.714,('677681','747183'),trees=127)
    ridge('Bopser',268,64,-2.449,.981,.501,('557046','676749'),trees=281)
    hill = District('Wooded ridge • Reben',753,.304)
    r = hill.rng
    soil = surface('Weinberg','a5a053',.78,texture=('737134',(1.41,2.42,1.72),.021))
    def land(i,j):
        x,d = -67+.25*i,36.+.5*j
        return xyz(x,d,hillside(x,d)+.109*cos(x*4.153-d*.364))
    grid_mesh(hill.name,536,43,land,hill.tone(soil))
    b = city_parts()
    for i in range(172):
        x = (i-86)*.584
        if -2.73<x<8.23 or 24.313<x<28.753 or -31.347<x< -26.461:
            continue
        start = 42.614+.963*cos(x*.282)+.862*sin(x*.923)
        end = 51.163+1.839*sin(x*.425)
        pigment = r.choice(('6c7928','808b32','627024','546422','707c29'))
        def point(t,off):
            u = x+.174*(t-.5)+.249*t+off
            d = start+(end-start)*t
            z = hillside(u,d)
            return u,d,z+.233-.844*abs(off)
        for j in range(12):
            for side in (-1,1):
                c = [point(j/12,0.),point(j/12,.209*side),
                     point((j+1)/12,.209*side),point((j+1)/12,0.)]
                panel(b,c if side>0 else c[::-1],pigment)
    hill.finish(b,0,0,0)
    # Tree silhouettes keep their irregular crowns where the fields stop.
    trees = city_parts()
    for i in range(1347):
        x = r.uniform(-54,54)
        d = r.uniform(48.921,54.234) if i%7 else r.uniform(43.597,47.136)
        if abs(x)<9.176:
            d = r.uniform(46.719,52.381)
        h = r.uniform(.314,1.101)
        z = hillside(x,d)-.137
        tint = r.choice(('385338','455a33','466135','5e702d','727c43','7e8641'))
        egg(trees,x,d,z+.34*h,h*r.uniform(.327,.556),.641*h,tint,6)
    hill.finish(trees,0,0,0)


town = [District(name,seed,fog,spaced_dormers=True) for name,seed,fog in (
    ('Planie',825,.073),('Karlsplatz',752,.154),('Dobel',301,.25),
    ('Heusteig',376,.332),('Bopserwald',182,.406))]
walls = ('ebd5b3','f5deae','dcb185','e5bd87','dba791','dcc4b0','e6b76f',
         'dfbc92','e59c71','f4ebdb','ccd0ac','d0b891','e7ccad')
roofs = ('b74e30','c35e3d','a05139','974c39','bd6040','825147','9e503a','slate','625353')


def suburbs():
    group('15  •  Hanglagen')
    r = Random(534)
    for row in range(17):
        v = 22.863+row*2.816
        u = -54+r.uniform(-.196,.378)
        while u<44:
            w = r.uniform(1.581,2.991)
            m = u+w*.5
            u += w+r.uniform(.212,.587)+(1.092 if r.random()<.136 else 0.)
            line = v+r.uniform(-.119,.104)
            dep = r.uniform(1.599,2.157)
            a = axis+r.uniform(-.067,.068)
            x,d = platz(m,line)
            if d>41.1 or abs(x)>39.81:
                continue
            if hypot(x-mast[0],d-mast[1])<2.46:
                continue
            floors = r.randint(3,5)
            rise = r.uniform(.369,.667)
            z = grade(x,d+.52*hypot(w,dep))-.049
            h = floors*r.uniform(.457,.619)+grade(x,d)-z
            if -9.761<x<12.616:
                h = min(h,3.761-.097*(d-27.)-rise)
            tier = max(0,min(4,int(d/9.07)))
            town[tier].house(x,d,z,w,dep,h,floors,r.choice(walls),r.choice(roofs),a,
                             style=r.choice(('hip','front','gable')),rise=rise,bays=max(2,round(w*1.79)),
                             dormers=tier<2,chimneys=int(r.random()<.649),trim=r.choice(('cream','white')))


def castle_tower(b,x,y,r,h):
    b.vertical(x,y,-.041,h,r,shade,n=24)
    for i in range(4):
        z = h*(.269+.184*i)
        b.vertical(x,y,z-.107,z-.036,r+.051,cream,n=24)
        for j in range(12):
            a = pi*j/6
            if cos(a)<-.587:
                continue
            def point(u,k):
                return (*rotate(x,y,a,u,-r-.019),z+k)
            panel(b,[point(-.092,.172),point(.092,.172),point(.092,.472),point(-.092,.472)],
                  'cool' if (j+i)%5 else fire)
    lathe(b,x,y,[(h-.264,r),(h-.151,r+.097),(h-.013,r+.113)],cream,24)
    lathe(b,x,y,[(h-.01,r+.24),(h+.129,r+.191),(h+.493,r*.592),
                 (h+1.38,.041)],'tile',16)
    b.vertical(x,y,h+1.363,h+1.682,.037,bronze,n=6)
    egg(b,x,y,h+1.477,.093,.11,gilt,6)


def altes_schloss():
    group('16  •  Altes Schloss')
    b = city_parts()
    u,v = 21.474,7.986
    r = Random(137)
    b.block(0,0,1.937,9.891,7.243,3.977,stone)
    for z in (.224,1.167,3.669,3.951):
        b.block(0,0,z,9.993,7.311,.131,cream)
    frieze(b,0,0,[(4.008,10.124,7.461),(5.572,8.487,2.113)],'tile')
    b.block(0,0,5.583,8.611,2.17,.081,shade)
    for i in range(12):
        x = (i-5.5)*.723
        b.block(x,-2.961,4.416,.373,.783,.513,'tile')
        polygon(b,[(x-.221,4.644),(x+.221,4.644),(x,4.906)],-3.392,.796,'redtile')
        pane(b,x,-3.358,4.343,.246,.238,r.choice(windows))
    for s in (-1,1):
        castle_tower(b,s*4.718,-3.342,1.063,5.272)
    castle_tower(b,4.711,3.108,1.024,5.117)
    place(b,'Dürnitz',u,v)
    for a,n,span,y in ((0.,10,7.418,3.622),(pi/2,7,5.307,4.949)):
        p = city_parts()
        for j in range(n):
            x = ((j+.5)/n-.5)*span
            for k in range(4):
                z = .34+.877*k
                window(p,x,z,.304,.511,r.choice(windows))
        place(p,'Schlosshof',*rotate(u,v,a,0,-y),0,a)
    wash('Altes Schloss',(u+.418,v-7.014,.83),(u,v-3.021,2.733),184,3.724)


def kunstgebaeude():
    group('17  •  Kunstgebäude')
    u,v = -20.425,8.673
    b = city_parts()
    b.block(0,3.611,1.466,11.539,5.497,3.011,cream)
    b.block(0,2.792,.097,11.918,7.311,.231,base)
    b.block(0,2.913,2.772,11.682,6.817,.519,cream)
    b.block(0,2.951,3.087,11.831,7.163,.156,light)
    frieze(b,0,3.087,[(3.169,11.966,7.272),(3.478,11.481,6.676)],patina)
    for j in range(12):
        x = (j-5.5)*.999
        b.block(x,-.192,1.117,.242,.627,1.873,stone)
        b.block(x,-.192,1.879,.326,.772,.101,light)
        if j==11:
            break
        archivolt(b,x+.499,-.557,1.906,.379,.576,.117,.684,light,10)
        arch(b,x+.499,.837,.217,.696,2.148,.517,fire if j%3==1 else 'cool',8)
        b.block(x+.499,.814,1.189,.038,.061,1.876,bronze)
    x,y = .147,3.633
    lathe(b,x,y,[(3.459,2.356),(4.991,2.136),(5.071,2.233)],stone,24)
    for i in range(26):
        a = i*2*pi/26
        p = (x+2.283*cos(a),y+2.283*sin(a),3.579)
        b.tube(p,(x+2.133*cos(a),y+2.133*sin(a),5.114),.072,light,n=6)
    lathe(b,x,y,[(5.071,2.273),(5.184,2.336),(5.296,2.216),
                 (5.677,1.634),(5.902,.881),(5.956,.217)],green,24)
    for i in range(12):
        a = i*pi/6
        wire(b,[(x+r*cos(a),y+r*sin(a),z) for r,z in
                ((2.336,5.203),(2.216,5.312),(1.634,5.709),(.881,5.921),(.217,5.977))],
             .034,patina)
    # Golden stag above the cupola.
    b.vertical(x,y,5.934,6.136,.189,bronze,n=8)
    b.tube((x-.214,y,6.314),(x+.174,y,6.349),.096,gilt,n=7)
    b.tube((x+.153,y,6.334),(x+.259,y,6.537),.071,gilt,n=6)
    egg(b,x+.307,y,6.573,.088,.073,gilt)
    for s in (-1,1):
        b.tube((x+.159*s,y,6.317),(x+s*.209,y,6.053),.038,gilt,n=5)
        b.tube((x+.247,y,6.557),(x+.121,y+s*.144,6.792),.032,gilt,.012,n=5)
    place(b,'Kunstgebäude • Arkaden',u,v)
    flank = city_parts()
    for i in range(5):
        window(flank,(i-2)*.973,.716,.411,1.392,'curtain',curve=.236,trim=light)
    place(flank,'Kunstgebäude • Ostflügel',u+5.774,v+3.613,0.,pi/2)
    wash('Arkaden',(u+.613,v-3.322,.66),(u,v,1.547),163,3.721)


basin = 'Bronzebecken'
water = 'Schlossbrunnen'
spray = 'Fontäne'
foam = 'Gischt'
surface(basin,'537868',.38,.47,('283b3c',(9,8,14),.007))
surface(water,'72a9a9',.21,.39,('326c68',(11,9,12),.014))
surface(spray,'b6d4d3',.24,.24,('7397ab',(3,4,17),.003),.264)
surface(foam,'fffee4',.31,.13,glow=.444)


def fountain(u,v,seed):
    """Continuous parabolic jets, a lower curtain of droplets and four figures."""
    b = city_parts()
    r = Random(seed)
    lathe(b,0,0,[(.024,2.024),(.109,2.043),(.176,1.963),
                 (.311,1.923),(.327,1.739),(.207,1.72)],base,40)
    b.vertical(0,0,.207,.268,1.741,water,n=40)
    lathe(b,0,0,[(.228,.718),(.354,.736),(.573,.613),(.725,.429),
                 (1.194,.303),(1.317,.401),(1.49,.743)],basin,16)
    lathe(b,0,0,[(1.428,.543),(1.537,.863),(1.64,.903),(1.688,.939)],green,32)
    b.vertical(0,0,1.689,1.714,.891,water,n=32)
    lathe(b,0,0,[(1.614,.901),(1.637,.936),(1.714,.939)],gilt,32)
    for i in range(4):
        c = city_parts()
        figure(c,0,-.466,.38,.753,green,pose=(-1)**i)
        c.vertical(0,-.509,.291,.513,.226,basin,n=10)
        place(c,'Flussgenien',u,v,0,i*pi/2)
    for j in range(23):
        a = 2*pi*j/23
        rise = r.uniform(.086,.199)
        reach = r.uniform(.304,.593)
        start = .941
        def fall(t):
            distance = start+reach*t
            return distance*cos(a),distance*sin(a),1.672+rise*t-(1.398+rise)*t*t
        wire(b,[fall(i/6) for i in range(7)],r.uniform(.012,.027),spray,5)
        for k in (0,1):
            x,y,z = fall(r.uniform(.479,.916))
            egg(b,x+.059*k,y,z,.018,.034,foam,5)
        x,y,z = fall(1.)
        b.vertical(x,y,z-.013,z+.027,.112,foam,.07,n=7)
    for j in range(13):
        a = 2*pi*j/13
        h = r.uniform(.391,.729)
        reach = r.uniform(.246,.541)
        jet = [(cos(a)*reach*i/8,sin(a)*reach*i/8,1.706+4*h*(i/8)*(1.-i/8))
               for i in range(9)]
        wire(b,jet,.021,foam if j%4==1 else spray,5)
    b.vertical(0,0,1.686,2.513,.092,spray,.037,n=8)
    for i in range(17):
        egg(b,r.uniform(-.1,.09),r.uniform(-.1,.1),r.uniform(2.333,2.661),.027,.059,foam,5)
    place(b,'Schlossplatz • Springbrunnen',u,v)
    wash('Wasserspiel',(u+.73,v-1.141,.448),(u,v,1.757),16,.91,'b4e5ff')


fountain_v = -.979
fountain_u = 6.723


def fountains():
    group('18  •  Wasser und Musik')
    fountain(-fountain_u,fountain_v,374)
    fountain(fountain_u,fountain_v,731)


grass = 'Rasen'
stripe = 'Sommerwiese'
border = 'Granitkante'
buxus = 'Buchs'
surface(grass,'94a838',.83,texture=('57752b',(16,13,8),.019))
surface(stripe,'a1b743',.81,texture=('638129',(17,13,7),.019))
surface(border,'f3dcc1',.77,texture=('ceb197',(11,11,14),.006))
surface(buxus,'62802a',.81,texture=('374f20',(13,16,9),.012))
foliage_colors = {
    'lime': ('1f381f','364e25','5a7528','85902b','b8b749'),
    'chestnut': ('203421','2a4a22','477025','768c2e','a7a838'),
    'copper': ('332627','533229','7c4231','ae5e27','ca8436'),
    'oak': ('25381e','394d1d','627221','98902b','bcad42'),
    'privet': ('1e3619','2d471d','406621','617e2a','809136'),
    'rose': ('802334','b6222b','da2326','f04738','ff7d56'),
    'blush': ('a53345','d53359','eb457a','fc6994','ffa5a7'),
    'lily': ('b7a788','d3bc88','f1d9ad','fff0c7','fff7df'),
    'amber': ('b84220','dd5917','ed8119','ffbf23','ffda4b')}
for palette in foliage_colors.values():
    for c in palette:
        foliage('Schlossgarten '+c,c)


def leaf(family,i):
    return 'Schlossgarten '+foliage_colors[family][i]


def canopy(b,label,u,v,z):
    ob = place(b,'Linden canopy • '+label,u,v,z)
    ob['breeze'] = .311
    return ob


def topiary(u,v,h,z=.029):
    r = Random(round(u*2431+v*376))
    b = city_parts()
    lathe(b,0,0,[(h*t,h*w) for t,w in ((.027,.264),(.376,.266),(.68,.218),
                                       (.876,.139),(.967,.067))],buxus,10)
    for i in range(293):
        t = r.uniform(.033,.924)
        a = i*2.399
        w = h*(.298-.224*t**2.633)*r.uniform(.917,1.127)
        p = Vector((w*cos(a),w*sin(a),h*t))
        edge = h*Vector((-.056*sin(a),.056*cos(a),r.uniform(-.03,.041)))
        delta = h*Vector((.037*cos(a),.037*sin(a),.072))
        panel(b,[p-delta*.773,p+edge,p+delta,p-edge],leaf('privet',r.choice((0,1,1,2,2,3,4))))
    canopy(b,'Formschnitt',u,v,z)


def rosebed(points,shade='rose',*,seed=391,width=.431):
    """Continuous ribbons of blooms, along a curved or straight edge."""
    b = city_parts()
    r = Random(seed)
    for i,((u,v),(x,y)) in enumerate(zip(points,points[1:])):
        a = atan2(y-v,x-u)
        for j in range(3):
            p,q = rotate(u,v,a,0,(j-1)*width*.326)
            e,f = rotate(x,y,a,0,(j-1)*width*.326)
            h = r.uniform(.081,.113)
            crown = max(.115,width*.183)
            b.tube((p,q,h),(e,f,h),crown,leaf('privet',r.randint(0,2)),n=5)
            count = max(2,round(hypot(x-u,y-v)/.114))
            for k in range(count):
                t = k/count
                px = p+(e-p)*t+r.uniform(-.034,.037)
                py = q+(f-q)*t+r.uniform(-.035,.036)
                pz = h+crown+r.uniform(-.009,.049)
                radius = r.uniform(.066,.106)
                pigment = shade if r.random()<.934 else 'lily'
                b.vertical(px,py,pz-.067,pz,radius,leaf(pigment,r.randint(1,4)),radius*.786,n=5)
    canopy(b,'Rosen',0,0,.037)


def round_walk(b,x,y,inside,outside,z,m,n=64):
    def point(i,w):
        a = i*2*pi/n
        return x+w*cos(a),y+w*sin(a),z
    for i in range(n):
        panel(b,[point(i,inside),point(i,outside),point(i+1,outside),point(i+1,inside)],m)


def lawn(b,x,y,w,d,r):
    def corners(i,t=0.):
        a = i%6
        j = i//6
        sx,sy = ((1,1),(-1,1),(-1,-1),(1,-1))[j%4]
        theta = pi*(j+.2*a)/2
        return (x+sx*(w*.5-r)+(r+t)*cos(theta),y+sy*(d*.5-r)+(r+t)*sin(theta),.027)
    for i in range(24):
        panel(b,[corners(i),corners(i,.102),corners(i+1,.102),corners(i+1)],border)
    panel(b,[corners(i) for i in range(24)],grass)


def schlossplatz():
    group('19  •  Blumeninseln')
    b = city_parts()
    for rad,width,m in ((2.823,.128,shade),(2.961,.152,light),
                        (3.171,.051,shade),(3.238,.158,cream)):
        round_walk(b,0,0,rad,rad+width,.024,m)
    for s in (-1,1):
        u,v = s*fountain_u,fountain_v
        round_walk(b,u,v,2.121,2.236,.021,border)
        round_walk(b,u,v,2.271,2.326,.021,shade)
        for j in range(4):
            a = j*pi/2
            def point(t,r):
                angle = a+t*(pi/2-.287)+.1435
                return u+r*cos(angle),v+r*sin(angle)
            for lo,hi,m in ((2.496,2.611,border),(2.611,3.74,grass),(3.74,3.859,border)):
                for k in range(15):
                    q,t = k/15,(k+1)/15
                    panel(b,[(*point(q,lo),.026),(*point(q,hi),.026),
                             (*point(t,hi),.026),(*point(t,lo),.026)],m)
            rosebed([point(.042+.756*i/11,3.196) for i in range(12)],
                    ('rose','blush','rose','amber')[j],seed=j+61)
            topiary(*point(.921,3.246),.716)
        lawn(b,s*13.271,.179,4.171,5.328,.596)
        rosebed([(s*12.163,-1.841),(s*12.163,1.941)],'rose')
        for v in (-1.641,1.676):
            topiary(s*14.433,v,1.142)
    for u in (-5.914,5.914):
        lawn(b,u,-8.02,6.849,4.079,.68)
        rosebed([(u-2.657,-7.404),(u+2.657,-7.404)],'rose')
        rosebed([(u-2.383,-9.488),(u+2.383,-9.488)],'lily')
        for s in (-1,1):
            topiary(u+s*2.617,-8.509,1.008)
    lawn(b,-12.698,-7.473,3.981,5.121,.596)
    topiary(-12.613,-7.527,1.883)
    place(b,'Ground cover • Schlossplatz')


def setts():
    nt = material('Schlossplatz').node_tree
    bs = nt.nodes['Principled BSDF']
    bond = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],bond.inputs['Vector'])
    for slot,value in (('Scale',1.),('Brick Width',.667),('Row Height',.413),
                       ('Mortar Size',.009),('Mortar Smooth',.79)):
        bond.inputs[slot].default_value = value
    bond.inputs['Color1'].default_value = (.958,.921,.853,1)
    bond.inputs['Color2'].default_value = (.681,.636,.619,1)
    bond.inputs['Mortar'].default_value = (.267,.251,.244,1)
    tint = nt.nodes.new('ShaderNodeMixRGB')
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = .667
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    nt.links.new(bond.outputs['Color'],tint.inputs[2])
    nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
    joints = nt.nodes.new('ShaderNodeBump')
    joints.invert = True
    joints.inputs['Distance'].default_value = .017
    joints.inputs['Strength'].default_value = .387
    nt.links.new(bond.outputs['Fac'],joints.inputs['Height'])
    nt.links.new(bs.inputs['Normal'].links[0].from_socket,joints.inputs['Normal'])
    nt.links.new(joints.outputs[0],bs.inputs['Normal'])


sections = ((1.4,11.1),(14.141,25.241),(29.231,38.633),(41.956,54.364),
            (57.266,67.643),(70.943,82.315),(85.331,96.871))


def avenue(u,t):
    """The promenade turns away from the court over its first few metres."""
    x = u-.891-4.79*exp(-.081*t)+.917*sin(.087*t-.366)
    d = -14.886-t-.331*x*max(0.,1.-t/47.)**2
    return x,d


def path(u,t):
    return native(*avenue(u,t))


def lawn_edge(t):
    return 2.312+.382*sin(.141*t)-.233*cos(.279*t)


def parterre(b,s,top,bottom,outer=False):
    inner = 12.677
    cap = 21.38 if outer else 9.468
    span = bottom-top
    def edge(t,offset):
        inset = min(t-top,bottom-t)
        shift = .97*(1.-sqrt(max(0.,1.-max(0.,1.-inset/1.12)**2)))
        lo = inner if outer else lawn_edge(t)
        hi = cap+.291*cos(.213*t)
        return lo+shift-offset,hi-shift+offset
    def step(t,w):
        return (*avenue(s*w,t),.031)
    count = round(span/.269)
    for i in range(count):
        t = top+span*i/count
        q = top+span*(i+1)/count
        a,c = edge(t,0)
        p,r = edge(q,0)
        sod = grass if i//4%2 else stripe
        for m,j,k in ((border,-.097,0),(sod,0,1),(border,1,1.097)):
            def band(x,y,z):
                if m==sod:
                    return x+(y-x)*z
                return x+z if z<=0 else y+z-1
            face = [step(t,band(a,c,j)),step(q,band(p,r,j)),
                    step(q,band(p,r,k)),step(t,band(a,c,k))]
            panel(b,face if s>0 else face[::-1],m)


def promenade():
    group('20  •  Promenade')
    b = city_parts()
    for s in (-1,1):
        for j,(p,q) in enumerate(sections):
            parterre(b,s,p,q)
            parterre(b,s,p,q,True)
            for end in (p+.861,q-.861):
                low = lawn_edge(end)+1.414
                rosebed([path(s*low,end),path(s*7.26,end)],
                        ('rose','amber','blush','rose')[j%4],seed=175+j,width=.614)
                topiary(*path(s*(low-.646),end),1.071)
            def planter(t):
                x = lawn_edge(t)+1.02+.416*sin((t-p)*pi/(q-p))
                return path(s*x,t)
            tint = ('lily','rose','blush')[j%3]
            if (j+(s<0))%3==1:
                t = (p+q)*.5
                for radius,color in ((1.934,tint),(1.227,'amber')):
                    ring = [path(s*(5.61+radius*cos(i*pi/15)),t+radius*sin(i*pi/15))
                            for i in range(31)]
                    rosebed(ring,color,seed=269*j,width=.472)
                topiary(*path(s*5.61,t),1.933)
            else:
                nodes = [planter(p+2.221+(q-p-4.442)*k/19) for k in range(20)]
                rosebed(nodes,tint,width=.815)
                for k in range(2):
                    t = (q+p)*.5+(k-.5)*2.66
                    topiary(*path(s*6.218,t),1.559+.244*cos(j+k))
            if j>=4:
                continue
            for k in range(2):
                t = (q+p)*.5+(k-.5)*3.716
                rosebed([path(s*14.366,t),path(s*18.236,t+.211)],'rose',width=.661)
                topiary(*path(s*13.525,t),1.391)
    b.draw('Ground cover • Rabatten',0,0,0)


surface('Kastanienrinde','76503a',.83,texture=('432f23',(13,13,1.238),.019))


def cluster(b,p,radius,h,r,species,n):
    crown = []
    for i,(k,z) in enumerate(((.471,-.741),(.812,-.269),(.766,.356),(.377,.839))):
        row = []
        for j in range(7):
            a = pi*(2*j+i*.49)/7
            w = radius*k*r.uniform(.757,1.129)
            row.append(p+Vector((w*cos(a),w*sin(a),h*(z+.109*sin(3*a)))))
        crown.append(row)
    rings(b,crown,leaf(species,r.choice((0,1,1,2))))
    for j in range(n):
        a = j*2.399+r.uniform(-.389,.324)
        t = r.uniform(-.918,1.)
        e = radius*sqrt(1.-t*t)
        span = Vector((e*cos(a),e*sin(a),t*h))*r.uniform(.819,1.143)
        side = Vector((-sin(a),cos(a),r.uniform(-.463,.53)))
        edge = side*r.uniform(.113,.247)*radius
        m = p+span*.737+up*.111*h
        shade = r.choice((1,1,2,2,3)) if t<0. else r.choice((1,2,2,3,3,4))
        panel(b,[p+span*.486,m-edge,p+span,m+edge],leaf(species,shade))


def tree(u,v,h,*,detail=1,species='lime',z=0.):
    r = Random(round(u*1181+v*607))
    trunk,leaves = city_parts(),city_parts()
    bark = 'Kastanienrinde'
    root = Vector((0.,0.,-.049))
    fork = h*Vector((r.uniform(-.033,.033),r.uniform(-.03,.036),.366))
    trunk.tube(root,fork,.039*h,bark,.024*h,8)
    leaves.tube(fork,fork+up*.467*h,.021*h,bark,.007*h,7)
    count = (8,13,19)[detail]
    for j in range(count):
        t = j/(count-1)
        a = j*2.399+r.uniform(-.33,.36)
        out = h*(.201+.053*sin(pi*t)-.218*t**3)*r.uniform(.731,1.021)
        tip = Vector((out*cos(a),out*sin(a),h*(.487+.457*t)))
        branch = fork.lerp(tip,.511)-up*.027*h
        leaves.tube(fork,branch,.013*h,bark,.009*h,5)
        leaves.tube(branch,tip,.009*h,bark,.004*h,5)
        w = h*r.uniform(.129,.198)
        cluster(leaves,tip,w,w*1.126,r,species,(21,64,121)[detail])
    place(trunk,'Kastanien • Äste',u,v,z)
    canopy(leaves,'Kastanien',u,v,z)


def chestnuts():
    group('21  •  Kastanien')
    r = Random(931)
    for u,v,h in ((-6.437,-11.922,3.799),(-13.572,.626,3.817),(-13.816,6.397,2.765),
                  (13.475,1.021,2.772),(14.667,7.441,3.273),(18.924,-11.618,3.59),
                  (20.635,-7.776,3.916),(17.414,-.336,3.423),(-16.146,-3.397,3.762),
                  (-19.364,-4.399,4.216),(-21.321,-2.746,4.171)):
        tree(u,v,h,detail=2,species='chestnut' if u>0 else 'oak')
    for side in (-1,1):
        for j,(top,bottom) in enumerate(sections):
            for i in range(3):
                if side>0 and j==0 and i==0:
                    continue
                t = top+.881+i*(bottom-top-1.861)*.5
                h = r.uniform(2.648,3.881)
                if j==0 and side>0:
                    h = 1.84+.184*i
                tree(*path(8.367*side,t),h,species=r.choice(('oak','lime','chestnut')),
                     detail=2 if j>3 or j==0 else 1)
            for i in range(3):
                t = top+1.426+i*.361*(bottom-top)
                tree(*path(side*(18.439+1.188*sin(i+j)),t),r.uniform(3.53,5.101),
                     species=r.choice(('oak','lime','chestnut','copper')),detail=int(j<4))
    for side in (-1,1):
        for j in range(12):
            u = side*(14.88+3.491*(j//3)+r.uniform(-.573,.562))
            v = 16.804+(j%3)*1.745
            x,d = platz(u,v)
            tree(u,v,r.uniform(2.341,4.168),z=grade(x,d),detail=0)



def colonnade():
    """A long portico to enclose the square on the Königsbau side."""
    b = city_parts()
    span = 13.695
    b.block(0,2.2355,2.153,span,4.471,4.314,stone)
    for i in range(16):
        x = span*((i+.5)/16-.5)
        for j in range(3):
            window(b,x,.176+1.414*j,.414,.896,windows[(7*i+4*j)%len(windows)],
                   curve=.199 if j==0 else 0,trim=light)
    # Set the shopfront behind the order. Draw in its own local frame.
    place(b,'Königsbau • Passagen',-23.49,-5.237,0,pi/2)
    b = city_parts()
    for j in range(3):
        b.block(0,.341+.171*j,.037+.074*j,span+.433-.129*j,2.133-.313*j,.078,base)
    for i in range(17):
        x = span*(i-8)/16
        order(b,x,.105,.222,3.691,.124)
    for z,w,d,h,m in ((3.995,span+.466,2.124,.296,cream),
                      (4.167,span+.546,2.198,.093,light),
                      (4.295,span+.711,2.266,.083,stone)):
        b.block(0,.883,z,w,d,h,m)
    roof(b,0,3.064,4.341,span+.09,6.214,.523)
    for s in (-1,1):
        x = s*4.18
        polygon(b,[(x-2.214,4.298),(x+2.214,4.298),(x,4.998)],-.222,1.366,cream)
        for side in (-1,1):
            b.tube((x+side*2.316,-.257,4.319),(x,-.257,5.042),.073,light,n=5)
        egg(b,x,-.237,4.566,.207,.244,gilt)
    place(b,'Königsbau • Kolonnaden',-22.643,-5.237,0,pi/2)
    wash('Säulen',(-20.122,-4.249,1.484),(-22.756,-5.13,1.573),208,4.978)
    wing_end = city_parts()
    for i in range(5):
        x = (i-2)*.824
        for j in range(3):
            window(wing_end,x,.211+1.317*j,.398,.832,windows[(i+3*j)%len(windows)],
                   curve=.187 if j==0 else 0)
    place(wing_end,'Königsbau • Südflügel',-25.725,-12.084)


def schillerplatz():
    """Low shopfronts keep the corner towers of the Old Castle in view."""
    for i in range(4):
        w = 3.669
        u,v = 23.814,-10.536+i*(w+.128)
        h = 1.72+.123*(i%3)
        b = city_parts()
        finish = (cream,rose,light,stone)[i]
        b.block(0,1.887,h*.5,w,3.774,h,finish)
        b.block(0,1.887,h,w+.107,3.888,.083,light)
        b.block(0,1.887,.146,w+.058,3.812,.296,base)
        for k in range(4):
            x = (k-1.5)*.882
            window(b,x,.121,.648,1.231,windows[i+k],curve=.256)
        roof(b,0,1.887,h+.059,w-.066,3.774,.511,dormers=5)
        for k in range(13):
            x = w*(k/13-.5)
            m = ('ac3736',enamel)[i%2] if k%2 else 'linen'
            panel(b,[(x,-.611,1.056),(x+w/13,-.611,1.056),(x+w/13,0,1.413),(x,0,1.413)],m)
            pane(b,x+w/26,-.611,.944,w/13,.113,m)
        place(b,'Schillerplatz • Ladengasse',u,v,0,-pi/2)
        g = city_parts()
        for j in range(4):
            window(g,(j-1.5)*.889,.143,.447,1.231,windows[i+j],curve=.209)
        place(g,'Schillerplatz • Ecken',u+1.887,v-w*.5)


def hotel(x,d,z,w,dep,h,floors,a,style,rise,haze):
    """Shop windows and stone surrounds on the blocks behind Schillerplatz."""
    b = city_parts()
    s = h/floors
    f = -dep*.5
    n = round(w*1.31)
    bay = w/n
    width = min(.46*bay,.45*s)
    trim = (stone,light,cream)[round(d*.73)%3]
    b.block(0,f-.074,h-.131,w+.117,.144,.087,trim)
    b.block(0,f-.039,s+.016,w+.119,.124,.098,cream)
    for side in (-1,1):
        b.block(side*(w*.5-.086),f-.033,h*.5,.127,.114,h,trim)
    for i in range(n):
        u = (i-(n-1)*.5)*bay
        for j in range(floors):
            low = (j+.22)*s
            b.block(u,f-.049,low-.024,width+.109,.137,.057,trim)
            pane(b,u,f-.022,low,.032,.547*s,trim)
            pane(b,u,f-.023,low+.348*s,width,.035,trim)
            if j in (0,1):
                b.block(u,f-.057,(j+.811)*s,width+.132,.112,.055,trim)
        if 0<i<n-1:
            cap = enamel if (i+round(x))%2==0 else 'linen'
            panel(b,[(u+t*bay,f+v*s,k*s) for t,v,k in
                     ((-.5,-.39,.64),(.5,-.39,.64),(.5,-.02,.91),(-.5,-.02,.91))],cap)
            pane(b,u,f-.39*s,.537*s,bay,.105*s,cap)
    ax,by = w*.5+.04*s,dep*.5+.044*s
    end = ax-min(.86*by,.82*ax) if style=='hip' else ax
    peak = h+.008*s+rise
    b.tube((-end,0,peak),(end,0,peak),.064,'885242',n=6)
    for side in (-1,1):
        b.tube((ax*side,-by,h),(end*side,0,peak),.057,'885242',n=6)
    town[haze].finish(b,x,d,z,a)


def edge_blocks():
    """Small hotels, businesses and mansards either side of the gardens."""
    group('22  •  Königstraße')
    r = Random(142)
    def house(x,d,w,dep,a,haze):
        floors = r.randint(3,5)
        z = grade(x,d+.554*hypot(w,dep))-.034
        h = floors*r.uniform(.667,.859)+grade(x,d)-z
        wall,tiles = r.choice(walls),r.choice(roofs)
        style,rise = r.choice(('gable','hip')),r.uniform(.59,1.196)
        town[haze].house(x,d,z,w,dep,h,floors,wall,tiles,a,style=style,rise=rise,
                         bays=round(w*1.31),chimneys=2,dormers=True)
        if abs(x)<30+.103*d and d<1.5:
            hotel(x,d,z,w,dep,h,floors,a,style,rise,haze)
    schillerplatz()
    for s in (-1,1):
        for j in range(8):
            v = -10.537+j*4.22
            for k in range(4):
                u = s*(31.668+4.938*k)
                x,d = platz(u,v)
                if abs(x)<41.363 and d<38.183:
                    house(x,d,4.579,3.831,axis,1)
        for j in range(12):
            x = s*(25.233+(4.97*exp(-.359*j) if s<0 else 0.))
            d = -20.459-.331*x-5.186*j
            for k in range(3):
                house(x+k*s*4.633,d,4.942,4.143,-s*pi/2,min(k,1))



def bench(u,v,a):
    b = city_parts()
    for i in range(3):
        b.block(0,i*.078-.078,.158,.879,.069,.032,'timber')
        b.block(0,.111+i*.012,.219+i*.061,.879,.036,.052,'timber')
    for s in (-1,1):
        x = .347*s
        b.block(x,0,.124,.054,.252,.037,dark)
        b.tube((x,.094,.123),(x,.149,.369),.022,dark,n=5)
        for k in (-1,1):
            b.tube((x,k*.119,0),(x,k*.084,.161),.026,dark,n=5)
    place(b,'Gartenbank',u,v,0.,a)


def lantern(u,v):
    b = city_parts()
    lathe(b,0,0,[(0,.091),(.061,.096),(.074,.072),(.328,.051),(.368,.037),
                 (1.243,.029),(1.284,.061),(1.331,.063),(1.373,.043)],dark,8)
    b.vertical(0,0,1.359,1.408,.041,gilt,.104,n=6)
    b.vertical(0,0,1.383,1.636,.084,'opal',.128,n=6)
    for j in range(6):
        a = j*pi/3
        b.tube((.09*cos(a),.09*sin(a),1.384),(.139*cos(a),.139*sin(a),1.656),.012,dark,n=4)
    lathe(b,0,0,[(1.626,.136),(1.659,.161),(1.721,.063),(1.811,.018)],dark,6)
    place(b,'Parklaterne',u,v)
    lamp('Promenade',xyz(*platz(u,v),1.329),17.938,.329,'ffba61')


def furnishings():
    group('23  •  Spaziergang')
    for u,v in ((-9.971,-4.684),(-8.412,-11.116),(1.996,-11.36),
                (-1.971,-11.36),(9.613,-11.29),(15.725,-8.877),(-15.481,-8.86),
                (-12.834,3.512),(12.993,3.619),(-2.746,3.286),(2.746,3.286)):
        lantern(u,v)
    for s in (-1,1):
        for j,(p,q) in enumerate(sections):
            t = (p+q)*.5
            u,v = path(s*(lawn_edge(t)-.269),t)
            # Follow the tangent of the central walk.
            x,d = path(s*(lawn_edge(t+.1)-.269),t+.1)
            a = atan2(d-v,x-u)
            bench(u,v,a+(pi if s<0 else 0.))
            for e in (p+1.623,q-1.831):
                lantern(*path(s*(lawn_edge(e)-.176),e))
            if j<4:
                bench(*path(s*10.057,t+1.814),s*pi/2-axis)
                lantern(*path(s*10.136,t-1.591))
            if j<3:
                lantern(*path(s*12.148,p+1.79))
                lantern(*path(s*12.148,q-1.62))



def terrace(u,v,paint):
    b = city_parts()
    b.vertical(0,0,0,.894,.027,dark,n=6)
    for j in range(8):
        a,c = j*pi/4,(j+1)*pi/4
        def brim(t,z=.722):
            return .664*cos(t),.664*sin(t),z
        m = paint if j%2 else 'linen'
        panel(b,[(0,0,.911),brim(a),brim(c)],m)
        panel(b,[brim(a,.647),brim(c,.647),brim(c),brim(a)],m)
    b.vertical(0,0,.197,.233,.226,'timber',n=10)
    for i in range(3):
        a = i*2*pi/3
        x,y = .34*cos(a),.34*sin(a)
        b.vertical(x,y,0,.116,.042,dark,n=6)
        b.vertical(x,y,.111,.143,.093,paint,n=8)
        b.vertical(1.21*x,1.21*y,.121,.281,.023,dark,n=6)
        b.vertical(1.21*x,1.21*y,.242,.286,.059,paint,n=6)
    place(b,'Sonnenschirme',u,v)


def cafe():
    for s in (-1,1):
        for i in range(5):
            u = 22.21 if s>0 else -17.892
            terrace(u,-10.644+i*1.987,'b43732' if s<0 else enamel)
            if i<3 and not (s>0 and i==1):
                terrace(u-s*1.914,-9.83+i*1.734,'e2a144' if s<0 else green)
        for j in (1,3):
            start,end = sections[j]
            for i in range(4):
                terrace(*path(11.513*s,start+3.27+i*1.61),green if s<0 else 'b43531')


def quartet():
    # Players and music stands inside the bandstand.
    b = city_parts()
    guests = []
    for i,(x,y) in enumerate(((-.861,.129),(-.313,.427),(.284,.427),(.821,.113))):
        guests.append((*platz(kiosk[0]+x,kiosk[1]+y),.746,1))
        b.vertical(x,y-.217,.746,1.048,.014,dark,n=5)
        b.block(x,y-.217,1.043,.137,.038,.107,'linen')
        if i==0:
            egg(b,x+.106,y-.037,.897,.068,.111,bronze)
            b.tube((x+.109,y-.041,.77),(x+.106,y-.104,1.166),.019,gilt,n=5)
        else:
            b.tube((x,y-.068,1.066),(x+.151,y-.143,1.078),.038,gilt,.057,n=7)
    pavilion(b,'Kammermusik')
    strollers('Musiker',972,guests,(dark,'222633','243545'),scale=.417)


def stroll():
    group('24  •  Schlossplatz am Abend')
    r = Random(316)
    guests = []
    def walk(u,v,z=0):
        x,d = platz(u,v)
        if all((a-x)**2+(b-d)**2>.56**2 for a,b,_,_ in guests):
            guests.append((x,d,z,r.choice((1,1,2,2,2,3))))
    for i in range(24):
        walk(r.uniform(-7.161,7.144),r.uniform(7.408,13.242),plinth)
    for i in range(23):
        walk(r.uniform(-11.634,11.766),r.uniform(3.319,4.859))
    for s in (-1,1):
        for i in range(8):
            walk(s*r.uniform(.12,1.96),r.uniform(-10.721,-3.592))
            walk(s*r.uniform(3.161,12.14),r.uniform(-11.986,-10.762))
        for i in range(7):
            walk(s*r.uniform(3.836,9.733),r.uniform(-5.529,-5.029))
        for i in range(6):
            walk(s*r.uniform(2.717,12.866),-12.627)
        for i in range(7):
            walk(s*r.uniform(10.963,14.684),r.uniform(4.286,5.413))
    for i in range(10):
        walk(r.uniform(10.217,14.634),r.uniform(-9.812,-9.112))
    for j,(p,q) in enumerate(sections):
        for i in range(6+(j%3)):
            walk(*path(r.uniform(-1.166,1.195),r.uniform(p,q)))
        if j>4:
            continue
        for s in (-1,1):
            for i in range(8):
                walk(*path(s*r.uniform(4.176,17.515),q+r.uniform(.488,1.97)))
            for i in range(5):
                walk(*path(s*(10.485 if j in (1,3) else 11.15),r.uniform(p,q)))
    strollers('Sonntagsausflug',928,guests,('f8dc95','f7e7d4','b23e2a','de7644',
              '235840','347591','493b40','313745','a63f53','363956'),scale=.391)


schloss()
court()
column()
musikpavillon()
fernsehturm()
ground()
vineyards()
suburbs()
altes_schloss()
kunstgebaeude()
fountains()
schlossplatz()
promenade()
chestnuts()
edge_blocks()
colonnade()
furnishings()
cafe()
quartet()
stroll()
