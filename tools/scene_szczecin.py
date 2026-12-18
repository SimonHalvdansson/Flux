"""Szczecin. From Łasztownia, looking west across the Odra.

The museum, pavilions, crescent stairs, embankment and rigged ship all
share one tilted frame. Positive u follows the river north, v runs uphill.
The city is compressed in depth beyond the museum and along the two quays.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 9.047
sight = radians(pitch)
distance = focus*1.389
aim_camera(xyz(0,-distance*cos(sight),2.773+distance*sin(sight)),pitch,393)
axis = radians(15.21)
river = -.774
quay = -.363
crest = 1.727
floor_z = 1.964
tower_z = floor_z+.574
upper_edge = 1.316
shore = -7.132
island = -64.622
walk = -.217
hall = (0.,11.926)
berth = (-8.441,-8.826)


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def site(u,v):
    return rotate(1.958,0.,axis,u,v)


def point(u,v,z):
    return xyz(*site(u,v),z)


def place(b,name,u=0.,v=0.,z=0.,a=0.):
    return b.draw(name,*site(u,v),z,axis+a)


def panel(b,points,m):
    b.add(points,[tuple(range(len(points)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def disc(b,x,y,z,r,m,depth=.044,n=12):
    b.tube((x,y+depth,z),(x,y,z),r,m,n=n)


def orb(b,x,y,z,r,m,n=8,*,lift=1.):
    lathe(b,x,y,[(z+h*r*lift,w*r) for h,w in
                 ((-.997,.128),(-.517,.861),(.066,1.),(.616,.771),(.986,.171))],m,n)


def wire(b,pts,r,m,n=5):
    for p,q in zip(pts,pts[1:]):
        b.tube(p,q,r,m,n=n)


def beam(name,p,q,watts,size,tone='ffc47b'):
    ob = lamp(name,point(*p),watts,size,tone,point(*q))
    for frame,phase in moments:
        brightness = dict(day=.013,dawn=.327,evening=.136,dusk=.849,night=1.)
        key(ob.data,'energy',watts*brightness[phase],frame)


def ease(t):
    x = max(0.,min(1.,t))
    return x*x*(3.-2.*x)


brown = 'Gmach'
ochre = 'Piaskowiec'
cream = 'Jasny piaskowiec'
light = 'Wapień'
basalt = 'Bazalt'
stone = 'Cokół'
paving = 'Płyty'
dusk = 'Piaskowiec w cieniu'
clay = 'Cegła'
rose = 'Mur pruski'
slate = 'Łupek'
tile = 'Dachówka'
copper = 'Patyna'
green = 'Zielona blacha'
bronze = 'Brąz'
zinc = 'Cynk'
iron = 'Żelazo'
gold = 'Złocenie'
timber = 'Dąb'
shade = 'Podcień'
amber = 'Światło'
opal = 'Klosz'
glass = 'Szkło'
meadow = 'Trawnik'
surface(brown,'cc9165',.728,texture=('815038',(9,13,18),.013))
surface(ochre,'e5b581',.762,texture=('ae7651',(11,12,17),.012))
surface(cream,'f5d5a4',.743,texture=('b88964',(11,9,16),.009))
surface(light,'fff1cb',.726,texture=('d9b189',(9,11,19),.008))
city_bond(surface(basalt,'786766',.836,texture=('3d3438',(11,12,14),.022)),True)
city_bond(surface(stone,'cbb79c',.819,texture=('84716b',(9,11,16),.021)),True)
surface(paving,'dec5a2',.842,texture=('a38f7c',(13,17,11),.013))
surface(dusk,'b48b71',.746,texture=('725345',(11,12,19),.013))
city_bond(surface(clay,'bb5834',.758,texture=('803527',(11,8,16),.017)))
city_bond(surface(rose,'d5845c',.737,texture=('984634',(11,9,13),.013)))
surface(slate,'536677',.501,.231,('273343',(9,8,11),.004))
surface(tile,'d86534',.619,texture=('8d311b',(9,12,17),.014))
surface(copper,'5f9688',.376,.443,('265553',(7,11,.817),.007))
surface(green,'7dada0',.415,.424,('417267',(11,8,13),.007))
surface(bronze,'746653',.437,.542,('232b27',(7,8,11),.004))
surface(zinc,'939594',.389,.557,('4d4e52',(13,14,1.94),.007))
surface(iron,'434442',.418,.537,('151c23',(9,11,7),.004))
surface(gold,'ffd779',.358,.437,('bd7129',(11,9,6),.003),.37)
surface(timber,'955738',.773,texture=('422114',(9,13,.867),.014))
surface(shade,'221919',.761)
surface(amber,'ef9636',.379,.331,('8d3f11',(8,11,.776),.003),2.626)
surface(opal,'ffdb8e',.297,.133,glow=3.512)
surface(glass,'53819b',.277,.444,('242d46',(10,8,.914),.003),.064)
surface(meadow,'929e43',.867,texture=('415528',(1.036,1.141,.721),.048))
panes = ('curtain',amber,'smoke',glass,'honey','curtain',glass,'cool','curtain')
masonry = (cream,ochre,cream,stone,light,cream)


def slope(v):
    return quay+(crest-quay)*ease((v+4.043)/(upper_edge+4.043))


def grade(v):
    return crest+.117*ease((v-16.)/5.)-.137*max(0.,v-23.)-.156*max(0.,v-30.)


def river_grid():
    def wave(i,j):
        u = (i-222)*.282
        v = island-.372+(shore-island+.744)*j/296
        grain = cos(.417*u+1.614*v)+.437*sin(2.216*u-.614*v)
        peak = sin(.571*u+3.836*v+.714*grain)
        rough = cos(6.716*v-1.377*u)+.386*cos(4.14*u+5.71*v)
        ripple = .014*peak+.009*rough+.004*sin(11.36*v+2.78*grain+4.78*u)
        return point(u,v,river+ripple)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .021
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .102
    grid_mesh('Inlet',444,296,wave,'Fjord')


def landscape():
    group('06  •  Odra')
    river_grid()
    def strip(name,a,b,front,back,height,m,nx,ny):
        def vertex(i,j):
            v = front+(back-front)*j/ny
            return point(a+(b-a)*i/nx,v,height(v))
        grid_mesh(name,nx,ny,vertex,m)
    strip('Road bed',-57.,57.,shore,upper_edge+.28,lambda v:quay,paving,171,14)
    strip('Open forum',-57.,57.,upper_edge,43.814,grade,paving,193,83)
    for a,b in ((-57.,-7.43),(7.43,57.)):
        strip('Sloping meadow',a,b,-4.026,upper_edge,slope,meadow,85,24)
    strip('Channel',-61.,61.,-134.,island,lambda v:walk,paving,183,97)
    b = city_parts()
    for y,z in ((shore,quay),(island,walk)):
        direction = 1. if y==shore else -1.
        b.block(0,y+.178*direction,river,116.,.391,(z-river)*2,basalt)
        b.block(0,y,z-.073,116.,.491,.157,stone)
        for i in range(88):
            u = (i-43.5)*.964
            b.block(u,y,z-.014,.943,.57,.089,masonry[i%len(masonry)])
            if i%4==1:
                end = y-.226*direction
                b.block(u,end,river+.094,.107,.12,.743,timber)
                b.block(u,end,z-.216,.126,.143,.079,iron)
    place(b,'Bulwar • Nabrzeże')
    ridge('Puszcza Wkrzańska',811,54.71,.738,.579,.693,('536960','636e5b'),trees=267)
    ridge('Las Arkoński',172,49.32,.754,.427,.487,('446143','62824c'),trees=341)


def molding(b,x,y,z,w,h,m):
    b.block(x,y,z,w,.123,h,m)


def sill(b,x,y,z,w,m):
    b.block(x,y-.037,z,w,.154,.057,m)
    b.block(x,y-.059,z+.045,w+.067,.17,.034,light)


def rectangle(b,x,y,z,w,h,m,*,trim=cream,cross=True):
    pane(b,x,y-.014,z-.041,w+.089,h+.091,trim)
    pane(b,x,y-.026,z,w,h,m)
    if cross:
        pane(b,x,y-.037,z,.019,h,bronze)
        pane(b,x,y-.042,z+.611*h,w,.023,bronze)
    sill(b,x,y-.026,z-.067,w+.154,trim)


def arcade(b,x,y,z,w,h,rise,m,*,band=.061,bars=2,trim=light,n=12):
    arch(b,x,y-.021,z,w,h,rise,m,n)
    spring = z+h-rise
    archivolt(b,x,y-.093,spring,w*.5,rise,band,.128,trim,n)
    for s in (-1,1):
        b.block(x+s*(w+band)*.5,y-.041,(spring+z)*.5,band,.122,spring-z,trim)
    for i in range(1,bars):
        f = 2.*i/bars-1.
        k = spring-z+rise*sqrt(1.-f*f)
        b.block(x+f*w*.5,y-.049,z+k*.5,.029,.039,k,bronze)
    b.block(x,y-.046,spring,w,.051,.039,bronze)
    sill(b,x,y,z-.04,w+band*2.,trim)


def pilaster(b,x,y,z,h,w):
    b.block(x,y,z+h*.5,w,.126,h,cream)
    for t,ratio,dep,thick,m in ((.031,1.371,.231,.061,stone),(.072,1.16,.179,.032,ochre),
                                 (.91,1.11,.174,.028,ochre),(.958,1.37,.223,.069,cream),
                                 (.993,1.51,.249,.026,light)):
        b.block(x,y,z+t*h,w*ratio,dep,h*thick,m)
    for s in (-1,1):
        b.block(x+s*w*.317,y-.069,z+.491*h,.023,.024,h*.757,light)


def hip(b,x,y,z,w,dep,h,top_w,top_d,m,*,divisions=0):
    frieze(b,x,y,[(z-.046,w,dep),(z,w+.114,dep+.112),(z+h,top_w,top_d)],m)
    for s in (-1,1):
        for j in (-1,1):
            b.tube((x+s*(w*.5+.067),y+j*(dep*.5+.063),z),
                   (x+s*top_w*.5,y+j*top_d*.5,z+h+.017),.031,copper,n=5)
        for i in range(1,divisions):
            t = i/divisions-.5
            b.tube((x+w*t,y+s*(dep*.5+.079),z),
                   (x+top_w*t,y+s*(top_d*.5+.021),z+h),.018,green,n=4)


def museum_tower():
    """Four carved faces beneath the roof and the open observation gallery."""
    b = city_parts()
    b.block(0,0,3.917,2.761,2.963,2.217,ochre)
    for z,w,h,m in ((3.416,2.813,.109,brown),(4.681,2.897,.127,cream),
                    (4.754,3.081,.061,light),(4.856,2.988,.167,ochre),
                    (4.978,3.196,.087,cream),(5.057,3.276,.061,copper)):
        b.block(0,0,z,w,w+.213,h,m)
    hip(b,0,0,5.071,3.133,3.337,.986,1.331,1.431,copper,divisions=11)
    b.block(0,0,6.059,1.517,1.577,.083,green)
    b.block(0,0,6.119,1.394,1.443,.044,bronze)
    b.block(0,0,6.279,.781,.812,.327,glass)
    for i in range(4):
        angle = i*pi/2
        half = .713 if i%2==0 else .691
        for j in range(7):
            x,y = rotate(0,0,angle,(j-3)*.211,-half)
            b.vertical(x,y,6.121,6.46,.014,iron,n=5)
        x,y = rotate(0,0,angle,-.711,-half)
        u,v = rotate(0,0,angle,.711,-half)
        for z in (6.224,6.439):
            b.tube((x,y,z),(u,v,z),.018,bronze,n=5)
    hip(b,0,0,6.419,1.041,1.061,.314,.213,.231,copper)
    b.vertical(0,0,6.729,7.013,.032,bronze,.016,n=8)
    orb(b,0,0,6.787,.079,gold)
    place(b,'Muzeum • Wieża widokowa',*hall,tower_z)
    for i in range(4):
        b = city_parts()
        y = -1.491 if i%2==0 else -1.389
        for s in (-1,1):
            pilaster(b,s*1.192,y,3.317,1.379,.169)
            pilaster(b,s*.866,y,3.317,1.379,.161)
            for j in range(3):
                b.block(s*(.461+.171*j),y-.048,4.841,.085,.127,.154,light)
        for j in (-1,0,1):
            arcade(b,j*.454,y,3.818,.296,.681,.144,
                   amber if j==0 else 'curtain',bars=1,band=.051,n=7)
        for j in range(17):
            b.block((j-8)*.158,y-.081,4.914,.083,.178,.093,cream)
        place(b,'Muzeum • Płyciny',*hall,tower_z,i*pi*.5)


def gallery(b,side):
    """The two galleries with term figures and tall round-headed lights."""
    y = -2.339
    n = 5
    center = side*4.674
    w = 4.686
    b.block(center,.043,1.407,w,4.764,3.169,brown)
    b.block(center,y+.016,.381,w,.139,.991,dusk)
    for z,h,m in ((.201,.223,stone),(.916,.117,cream),(1.037,.091,light),
                  (2.781,.132,ochre),(2.912,.196,cream),(3.073,.134,light)):
        b.block(center,y-.083,z,w,.243,h,m)
    for j in range(n):
        u = center+w*((j+.5)/n-.5)
        rectangle(b,u,y-.081,.337,.463,.427,panes[j+side])
        arcade(b,u,y-.018,1.149,.539,1.446,.291,panes[(j+side)%4],band=.067,bars=3)
        b.block(u,y-.097,1.819,.534,.057,.039,bronze)
        b.block(u,y-.131,2.663,.127,.101,.15,light)
        if j:
            pilaster(b,u-.5*w/n,y-.107,1.032,1.757,.116)
        for k in (-1,0,1):
            b.block(u+.276*k,y-.191,2.937,.077,.094,.089,light)
    hip(b,center,.043,3.138,w+.179,5.023,.739,w-.476,.521,copper,divisions=14)
    b.block(center,.043,3.886,w-.467,.537,.047,green)


def side_bay(b,sign):
    """End pavilions and the two rear bars of the E-shaped plan."""
    x = sign*8.109
    w = 2.326
    y = -2.794
    b.block(x,.914,1.437,w,7.416,3.293,ochre)
    b.block(x,y,.386,w,.233,.987,dusk)
    for z,h,m in ((.016,.139,stone),(.913,.117,cream),(1.037,.107,light),
                  (2.746,.086,cream),(2.936,.183,ochre),(3.096,.131,light)):
        b.block(x,.882,z,w+.217,7.637,h,m)
    for j in (-1,0,1):
        u = x+.547*j
        rectangle(b,u,y-.14,.276,.273,.493,panes[j+sign])
        rectangle(b,u,y,1.246,.319,1.191,panes[j+2])
        b.block(u,y-.047,2.636,.363,.104,.149,brown)
    for s in (-1,1):
        pilaster(b,x+.953*s,y-.131,.158,2.776,.208)
    polygon(b,[(x-1.169,3.137),(x+1.169,3.137),(x,3.787)],y-.196,.423,cream)
    polygon(b,[(x-.877,3.211),(x+.877,3.211),(x,3.677)],y-.203,.031,ochre)
    wire(b,[(x-1.263,y-.191,3.113),(x,y-.191,3.844),(x+1.263,y-.191,3.113)],
         .064,light,6)
    disc(b,x,y-.277,3.396,.139,light,.102,16)
    hip(b,x,.913,3.181,w+.127,7.704,.663,.172,6.284,green)
    # The end return faces side streets on both sides of the hill.
    for j in range(11):
        q = y+.437+.647*j
        p = x+sign*(.5*w+.021)
        for z,h in ((.228,.52),(1.311,1.134)):
            b.block(p,q,z+h*.5,.037,.369,h+.11,light)
            b.block(p+sign*.024,q,z+h*.5,.031,.271,h,panes[(j+2)%9])


def entrance():
    b = city_parts()
    f = -3.236
    w = 4.731
    b.block(0,.491,1.729,w,7.454,3.739,ochre)
    b.block(0,f,.584,w,.179,1.303,brown)
    for z,h,span,m in ((.066,.133,4.926,stone),(1.167,.131,4.931,cream),
                       (1.261,.093,4.982,light),(3.418,.109,4.987,brown),
                       (3.519,.197,5.021,cream),(3.663,.119,5.196,light)):
        b.block(0,f-.081,z,span,.267,h,m)
    for s in (-1,1):
        pilaster(b,s*2.14,f-.163,.134,3.321,.281)
        pilaster(b,s*1.706,f-.131,.169,3.271,.211)
        for i in range(10):
            b.block(s*2.3,f-.054,.214+.311*i,.116,.141,.109,light)
    # Three deeply shaded doorways beneath the high arched window.
    for j in (-1,0,1):
        u = j*.939
        arcade(b,u,f-.113,.049,.699,1.014,.341,shade,band=.123,bars=1)
        for s in (-1,1):
            pane(b,u+.147*s,f-.153,.071,.272,.613,timber)
            pane(b,u+.147*s,f-.157,.338,.211,.277,amber if j==0 else glass)
        arch(b,u,f-.161,.757,.584,.241,.224,'curtain')
        b.block(u,f-.233,1.117,.179,.203,.177,light)
    arcade(b,0,f-.013,1.398,2.361,1.894,.979,glass,band=.174,bars=1,n=24)
    archivolt(b,0,f-.217,2.313,1.343,1.153,.037,.177,light,24)
    for i in range(13):
        a = i*pi/12
        b.tube((1.189*cos(a),f-.119,2.313+.983*sin(a)),
               (1.341*cos(a),f-.119,2.313+1.146*sin(a)),.018,light,n=4)
    for i in range(-5,6):
        x = i*.207
        h = 2.313+.947*sqrt(1-(x/1.181)**2)
        b.block(x,f-.081,(h+1.421)*.5,.026,.061,h-1.421,bronze)
        if i%3==0:
            b.block(x,f-.153,(h+1.421)*.5,.066,.143,h-1.421,cream)
        if i<5 and (i+1)%3==0:
            pane(b,x+.103,f-.062,1.451,.177,.832,amber)
    for z in (1.731,2.012,2.321,2.604,2.871,3.117):
        t = max(0.,(z-2.313)/.961)
        b.block(0,f-.089,z,2.377*sqrt(1.-t*t),.061,.027,bronze)
    polygon(b,[(-2.498,3.671),(2.498,3.671),(0,4.592)],f-.241,.631,cream)
    polygon(b,[(-2.001,3.757),(2.001,3.757),(0,4.481)],f-.256,.039,ochre)
    wire(b,[(-2.633,f-.281,3.641),(0,f-.281,4.654),
            (2.633,f-.281,3.641)],.084,light,6)
    for s in (-1,1):
        for j in range(6):
            x = s*(.477+j*.201)
            z = 3.834+(5-j)*.027
            b.tube((x,f-.306,z),(x-s*.161,f-.28,z+.132),.077,cream,.04,n=5)
    disc(b,0,f-.374,4.074,.273,light,.163,18)
    disc(b,0,f-.395,4.074,.177,gold,.071,16)
    hip(b,0,.512,3.71,4.949,7.603,.733,.614,6.136,copper)
    place(b,'Muzeum Narodowe • Wejście',*hall,floor_z)


def museum():
    group('07  •  Muzeum Narodowe')
    b = city_parts()
    b.block(0,.917,-.177,18.651,7.441,.387,stone)
    for side in (-1,1):
        gallery(b,side)
        side_bay(b,side)
    place(b,'Muzeum Narodowe • Skrzydła',*hall,floor_z)
    entrance()
    museum_tower()
    b = city_parts()
    for i in range(5):
        v = 6.512+i*.264
        h = crest+(floor_z-crest)*(i+1)/5
        b.block(0,(v+10.416)*.5,(h+crest)*.5,12.37-i*.231,10.416-v,h-crest,stone)
        b.block(0,v,h,12.377-i*.231,.097,.036,cream)
    place(b,'Muzeum • Granitowe stopnie')
    for side in (-1,1):
        beam('Prawobrzeże',(5.118*side,7.416,2.874),(4.811*side,9.494,3.866),81,2.341)
    beam('Fronton',(-.91,6.281,3.137),(0,8.613,4.337),119,3.173)
    beam('Wieża',(2.814,7.814,8.443),(0,11.67,7.814),146,3.116,'ffda96')
    beam('Taras widokowy',(-2.93,9.617,9.061),(0,11.83,8.446),57,2.283,'9dc9ff')


step_count = 32
stair_width = .859
join = .4375


def stair_x(t):
    return 3.516+3.013*sin(.5*pi*t)


def stair_y(t):
    return -4.833+(upper_edge+4.833)*t


def stair_z(t):
    return quay+(crest-quay)*t


def seat(b,p,q,width,h,m):
    """A stone riser or sloping balustrade cap along a change of level."""
    x,y,z = p
    u,v,w = q
    dx,dy = u-x,v-y
    k = width*.5/hypot(dx,dy)
    pts = [(a-s*dy*k,c+s*dx*k,t) for a,c,t,s in
           ((x,y,z,-1),(u,v,w,-1),(u,v,w,1),(x,y,z,1))]
    rings(b,[pts,[(a,c,t+h) for a,c,t in pts]],m)


def railing(b,p,q,n,*,wall=False):
    x,y,z = p
    u,v,w = q
    seat(b,p,q,.186,.093,stone)
    if wall:
        seat(b,(x,y,z+.075),(u,v,w+.075),.124,.227,cream)
    else:
        for j in range(n):
            t = (j+.5)/n
            a,c,h = (1-t)*x+t*u,(1-t)*y+t*v,(1-t)*z+t*w
            lathe(b,a,c,[(h+.086,.062),(h+.143,.066),(h+.211,.038),
                         (h+.268,.041),(h+.299,.062)],cream,6)
    seat(b,(x,y,z+.293),(u,v,w+.293),.211,.074,light)


def stair(side):
    b = city_parts()
    for i in range(step_count):
        t,u = i/step_count,(i+1)/step_count
        x0,y0 = side*stair_x(t),stair_y(t)
        x1,y1 = side*stair_x(u),stair_y(u)
        h = stair_z(u)
        corners = [(x0-stair_width,y0),(x0+stair_width,y0),
                   (x1+stair_width,y1),(x1-stair_width,y1)]
        rings(b,[[(x,d,z) for x,d in corners] for z in (quay-.121,h)],paving)
        b.block(x0,y0-.019,h,2*stair_width,.073,.041,cream)
        if i%2==0:
            for s in (-1,1):
                v = (i+2)/step_count
                def anchor(r):
                    return side*(stair_x(r)+s*stair_width),stair_y(r),stair_z(r)+.034
                p,q = anchor(t),anchor(v)
                seat(b,(p[0],p[1],quay-.097),(q[0],q[1],quay-.097),.161,
                     p[2]-quay+.117,dusk)
                railing(b,p,q,2,wall=(s<0 and i>=14))
                if i%8==0:
                    x,y,z = p
                    b.block(x,y,z+.143,.277,.296,.594,stone)
                    b.block(x,y,z+.441,.311,.331,.064,light)
    place(b,'Wały • Bieg schodów')


def crescent(u):
    return stair_y(join)+.993*(1.-ease(abs(u)/3.643))


def terrace():
    """Recess for the fountain between the two swept flights of stairs."""
    group('08  •  Wały Chrobrego')
    b = city_parts()
    edge = stair_x(join)-stair_width
    boundary = [(edge*i/24,crescent(edge*i/24)) for i in range(-24,25)]
    for i in range(15,33):
        t = i/step_count
        a = stair_x(t)-stair_width
        boundary.insert(0,(-a,stair_y(t)))
        boundary.append((a,stair_y(t)))
    for i,((x,y),(u,v)) in enumerate(zip(boundary,boundary[1:])):
        panel(b,[(x,y,quay-.081),(u,v,quay-.081),(u,v,crest),(x,y,crest)],stone)
        panel(b,[(x,y,crest),(u,v,crest),(u,upper_edge+.02,crest-.002),
                 (x,upper_edge+.02,crest-.002)],paving)
        for z,w,h,m in ((quay,.23,.187,basalt),(crest-.379,.116,.119,cream),
                        (crest-.152,.169,.097,ochre),(crest-.077,.241,.104,light)):
            seat(b,(x,y,z),(u,v,z),w,h,m)
        if 18<=i<66 or i%2==0:
            # The rail of the high terrace returns along the inner cheeks.
            n = 2 if i<18 or i>=66 else 1
            q,r = boundary[i+2] if n==2 else (u,v)
            railing(b,(x,y,crest),(q,r,crest),n)
        if i%6==0:
            b.block(x,y,crest+.177,.277,.263,.424,stone)
            b.block(x,y,crest+.397,.303,.296,.077,cream)
    # Shallow sculpted shields beneath the lip of the concave wall.
    for i in range(-8,9):
        x = .472*i
        y = crescent(x)-.124
        polygon(b,[(x-.106,crest-.416),(x,crest-.517),(x+.106,crest-.416),
                   (x+.111,crest-.221),(x-.111,crest-.221)],y,.157,cream)
        disc(b,x,y-.012,crest-.334,.054,bronze)
    # Enclose the two small wedges between the stair parapets and lawn.
    b.block(0,upper_edge+.093,(crest+quay)*.5,14.87,.197,crest-quay,stone)
    place(b,'Wały • Taras')
    for side in (-1,1):
        stair(side)
        beam('Schody',(side*4.142,-5.243,1.062),(side*5.736,-1.431,.69),38,2.141)


def pavilion(side):
    b = city_parts()
    depth = .811
    lathe(b,0,0,[(-.041,1.369),(.086,1.372),(.087,1.263),(.174,1.264),
                 (.179,1.186),(.224,1.184)],stone,28,stretch=depth)
    for i in range(10):
        a = i*pi*.2
        x,y = 1.028*cos(a),depth*1.028*sin(a)
        lathe(b,x,y,[(.219,.143),(.316,.139),(.339,.109),(.414,.109),
                     (.451,.084),(1.394,.077),(1.426,.117),(1.483,.113),
                     (1.518,.147),(1.567,.143)],cream,8,pi/8)
        for s in (-1,1):
            disc(b,x+.089*s,y-.114,1.471,.046,light,.217,8)
    lathe(b,0,0,[(1.547,1.136),(1.636,1.177),(1.791,1.177),
                 (1.817,1.283),(1.872,1.283)],cream,32,stretch=depth)
    for j in range(28):
        a = pi*j/14
        b.vertical(1.177*cos(a),1.177*depth*sin(a),1.633,1.781,.037,ochre,n=5)
    dome = ((1.863,1.336),(1.946,1.317),(2.183,.852),(2.296,.472),
            (2.321,.197),(2.361,.163),(2.433,.101))
    lathe(b,0,0,dome,copper,32,stretch=depth)
    for j in range(16):
        a = j*pi/8
        wire(b,[(r*cos(a),depth*r*sin(a),z+.011) for z,r in dome],.019,green)
    b.vertical(0,0,2.421,2.617,.031,bronze,.021,n=6)
    orb(b,0,0,2.486,.073,gold)
    place(b,'Wały • Pawilon widokowy',side*7.36,2.537,crest)
    beam('Pawilon',(side*7.36,2.024,2.452),(side*7.36,2.613,3.484),11,.681)


def monument():
    """The stone sculptural group at the head of the terrace."""
    b = city_parts()
    frieze(b,0,0,[(0,1.234,.791),(.173,1.234,.791),(.211,.936,.647),(.791,.857,.631),
                  (.804,1.037,.729),(.911,1.124,.736)],stone)
    b.block(0,-.331,.517,.63,.033,.311,bronze)
    # Low rearing body, four legs articulated at the knee and a flowing tail.
    b.tube((.374,0,1.196),(-.179,0,1.387),.167,cream,.153,n=9)
    for s in (-1,1):
        y = s*.106
        wire(b,[(.367,y,1.229),(.463,y,1.061),(.359+s*.126,y,.912)],.054,cream,6)
        wire(b,[(-.174,y,1.376),(-.287,y,1.187),(-.516,y,1.291+s*.101)],.041,cream,6)
    wire(b,[(.511,.014,1.237),(.629,.016,1.097),(.579,.017,.942)],.057,light,6)
    b.tube((-.149,0,1.371),(-.253,0,1.671),.094,light,.142,n=8)
    orb(b,-.241,0,1.796,.084,light,lift=1.186)
    for s in (-1,1):
        wire(b,[(-.217,s*.077,1.63),(-.341,s*.103,1.537),(-.478,s*.081,1.515)],.039,light)
    for p in ((-.721,-.061,.91),(-.337,-.117,.915)):
        wire(b,[p,(-.609,-.071,1.194),(-.567,-.081,1.342)],.056,cream,6)
    b.tube((-.576,-.079,1.297),(-.579,-.117,1.551),.089,cream,.129,n=8)
    orb(b,-.549,-.121,1.721,.087,light,lift=1.284)
    wire(b,[(-.547,-.217,1.559),(-.314,-.179,1.704),(-.224,-.121,1.68)],.041,cream)
    wire(b,[(-.602,-.13,1.556),(-.773,-.047,1.766),(-.713,.041,1.914)],.039,light)
    place(b,'Wały • Herkules i Centaur',0,2.683,crest,.171)


def promenade():
    monument()
    for s in (-1,1):
        pavilion(s)
        b = city_parts()
        for i in range(24):
            start = -4.026+(upper_edge+4.026)*i/24
            end = -4.026+(upper_edge+4.026)*(i+1)/24
            x = 7.427*s
            p = [(x,start,quay-.067),(x,end,quay-.067),
                 (x,end,slope(end)),(x,start,slope(start))]
            panel(b,p if s<0 else p[::-1],stone)
            seat(b,(x,start,slope(start)),(x,end,slope(end)),.133,.129,cream)
        place(b,'Wały • Skarpa')


spray = 'Piana'
basin = 'Basen'
surface(spray,'c6edff',.213,.319,('5397c9',(13,11,17),.007),.731)
surface(basin,'659eaf',.187,.374,('2d5471',(6,13,4),.027),.146)


def mariner(side):
    """The two navigators in the smaller wall niches."""
    b = city_parts()
    arcade(b,0,0,.126,.779,1.314,.391,shade,bars=1,band=.117,trim=ochre)
    frieze(b,0,-.103,[(.016,.786,.386),(.133,.74,.371),(.211,.463,.298),
                      (.291,.701,.387)],cream)
    for s in (-1,1):
        b.tube((s*.114,-.173,.281),(s*.067,-.143,.673),.054,stone,.061,n=6)
    lathe(b,0,-.174,[(.53,.203),(.764,.113),(.966,.18),(1.061,.064)],
          cream,9,stretch=.65)
    orb(b,0,-.197,1.132,.096,light,lift=1.21)
    b.vertical(0,-.197,1.192,1.264,.133,stone,.089,n=9)
    for s in (-1,1):
        wire(b,[(s*.113,-.179,.974),(s*.211,-.257,.789),
                (s*.167,-.337,.831+.094*s*side)],.049,light)
    b.tube((side*.202,-.343,.464),(side*.176,-.343,1.327),.024,cream,n=5)
    x = side*2.527
    place(b,'Fontanna • Żeglarze',x,crescent(x)-.107,quay,-side*.346)


def lighthouse(side):
    b = city_parts()
    frieze(b,0,0,[(0,.688,.688),(.153,.706,.706),(.163,.577,.577),
                  (.57,.54,.54),(.627,.641,.641),(.683,.641,.641)],stone)
    lathe(b,0,0,[(.681,.303),(.757,.317),(.827,.237),(2.284,.209),
                 (2.391,.311),(2.527,.314),(2.611,.411)],ochre,16)
    for z,r in ((.841,.257),(1.058,.241),(1.567,.236),(2.117,.226),(2.247,.258),
                (2.417,.362),(2.629,.446)):
        b.vertical(0,0,z,z+.057,r,cream,n=16)
    for i in range(10):
        a = i*pi/5
        b.vertical(.371*cos(a),.371*sin(a),2.657,2.911,.016,bronze,n=5)
        b.vertical(.217*cos(a),.217*sin(a),2.691,3.143,.014,iron,n=5)
    lathe(b,0,0,[(2.641,.443),(2.691,.453),(2.729,.314)],bronze,16)
    b.vertical(0,0,2.717,3.096,.209,opal,n=10)
    lathe(b,0,0,[(3.064,.286),(3.143,.261),(3.247,.104),(3.331,.044)],copper,10)
    orb(b,0,0,3.356,.067,gold)
    place(b,'Wały • Latarnia',5.973*side,-4.736,quay)
    beam('Latarnia',(side*5.751,-5.613,1.036),(side*5.973,-4.763,1.239),5.616,1.137)


def fountain():
    group('09  •  Fontanna')
    b = city_parts()
    f = -1.612
    b.block(0,f+.303,.879,3.054,.634,1.757,dusk)
    arch(b,0,f-.027,.099,2.429,1.511,.981,shade,18)
    archivolt(b,0,f-.169,.629,1.226,.979,.169,.279,ochre,18)
    archivolt(b,0,f-.227,.629,1.393,1.131,.059,.176,light,18)
    for i in range(17):
        a = i*pi/16
        b.tube((1.237*cos(a),f-.187,.628+.987*sin(a)),
               (1.371*cos(a),f-.187,.628+1.116*sin(a)),.021,light,n=4)
    for s in (-1,1):
        pilaster(b,s*1.318,f-.123,0.,.628,.16)
    # Radial shell carved into the concave central niche.
    for i in range(19):
        a = i*pi/18
        b.tube((0,f-.213,.437),(1.153*cos(a),f-.067,.613+.914*sin(a)),
               .044,cream if i%2 else ochre,.105,n=7)
    polygon(b,[(-.191,1.639),(0,1.489),(.191,1.639),(.191,1.917),(-.191,1.917)],
            f-.29,.229,light)
    disc(b,0,f-.309,1.761,.124,bronze,.061,12)
    lathe(b,0,-2.061,[(0,.543),(.619,.387),(.756,1.106),(.836,1.154)],
          stone,24,stretch=.527)
    lathe(b,0,-2.064,[(.827,1.036),(.847,1.054)],basin,24,stretch=.506)
    lathe(b,0,-3.543,[(0,2.984),(.094,2.981),(.126,2.806),
                      (.214,2.777),(.273,2.916)],stone,48,stretch=.453)
    lathe(b,0,-3.543,[(.273,2.911),(.303,2.871)],cream,48,stretch=.452)
    lathe(b,0,-3.543,[(.299,2.716),(.307,2.72)],basin,48,stretch=.451)
    for j in range(-6,7):
        u = j/6
        path = []
        for i in range(11):
            t = i*.1
            x = .576*u+t*u*1.542
            y = -2.257-(1.674-.362*u*u)*t
            z = .839-.543*t+2.466*t*(1.-t)*(.644+.361*cos(j*2.72))
            path.append((x,y,z))
        wire(b,path,.021 if j%2 else .024,spray,4)
        orb(b,*path[-1],.083,spray,6,lift=.623)
    for j in range(15):
        a = pi*(j+1)/16
        x,y = 2.504*cos(a),-3.537-1.076*sin(a)
        b.tube((x,y,.307),(.93*x,y+.127,.663+.134*sin(a*5.71)),.028,spray,.009,n=4)
    place(b,'Fontanna • Muszla',z=quay)
    for side in (-1,1):
        mariner(side)
        lighthouse(side)
        beam('Fontanna',(1.126*side,-3.317,.386),(side*1.476,-1.697,.811),11,.814,'ffd89a')
    beam('Źródło',(0,-4.317,.723),(0,-2.63,.213),8.711,1.636,'8bc6ff')


white = 'Burta'
scarlet = 'Minia'
navy = 'Linia wodna'
rope = 'Takielunek'
brass = 'Okucia'
wood = 'Maszt'
canvas = 'Płótno'
orange = 'Tratwy'
surface(white,'fffcef',.471,.123,('dbdad1',(11,13,1.761),.004))
surface(scarlet,'ce3527',.492,.097,('84191b',(11,17,3.413),.004))
surface(navy,'263548',.327,.313,('101625',(9,11,14),.004))
surface(rope,'513d31',.644)
surface(brass,'ebbb68',.397,.526,('a66b2b',(9,7,8),.003))
surface(wood,'eda95c',.627,texture=('9a5b23',(7,11,.651),.007),glow=.193)
surface(canvas,'fff8de',.776,texture=('d3bc8c',(7,13,17),.013),glow=.457)
surface(orange,'eb6d21',.491,.153,('b53a13',(11,8,6),.003))

# Stations run from the stem to the transom. The raised bow and quarterdeck
# share their top edge with the railings, deck, hawse and mooring lines.
stations = ((-4.963,.021,.876),(-4.614,.211,.823),(-4.131,.411,.769),
            (-3.484,.589,.711),(-2.854,.691,.646),(-2.047,.741,.596),
            (-1.116,.752,.571),(.193,.752,.574),(1.424,.749,.607),
            (2.459,.721,.663),(3.427,.631,.724),(4.093,.522,.791),
            (4.662,.388,.834),(4.967,.219,.866))


def ship_plans(x):
    for (u,r,h),(v,s,k) in zip(stations,stations[1:]):
        if x<=v:
            t = (x-u)/(v-u)
            return r+(s-r)*t,h+(k-h)*t
    return stations[-1][1:]


def ship_row(k,extent,beam_width):
    return [(x*extent,s*w*beam_width,k*h)
            for s,parts in ((-1,stations),(1,stations[::-1])) for x,w,h in parts]


def hull(b):
    profile = ((-.713,.881,.428),(-.073,.937,.847),(.056,.951,.904),(.138,.962,.943),
               (.194,.971,.966),(.823,.998,1.),(.921,1.,1.013),(1.,1.,1.))
    rows = [ship_row(*t) for t in profile]
    colors = (scarlet,scarlet,scarlet,navy,white,white,white)
    for i,m in enumerate(colors):
        rings(b,rows[i:i+2],m,caps=False)
    panel(b,rows[0][::-1],navy)
    panel(b,rows[-1],wood)
    for sign in (-1,1):
        for i in range(38):
            x = -4.68+.253*i
            w,h = ship_plans(x)
            b.vertical(x,sign*w,h-.011,h+.166,.013,white,n=5)
            if 1<i<36 and i not in (6,16,19,27):
                y = sign*(w+.003)
                z = h*(.571 if i<30 else .604)
                b.tube((x,y-sign*.076,z),(x,y+sign*.034,z),.059,brass,n=9)
                b.tube((x,y+sign*.031,z),(x,y+sign*.047,z),.044,navy,n=9)
        for h0,r,m in ((.0,.029,timber),(.081,.011,white),(.17,.019,white)):
            wire(b,[(x,sign*w,z+h0) for x,w,z in stations],r,m)
        for x in (-3.81,-2.497,-1.069,1.143,2.187,3.371,4.117):
            w,z = ship_plans(x)
            b.vertical(x,sign*(w-.076),z,z+.096,.042,iron,n=6)
        b.tube((-4.316,sign*.314,.619),(-4.316,sign*.407,.619),.097,iron,n=12)
        b.tube((-4.316,sign*.403,.619),(-4.316,sign*.411,.619),.073,shade,n=12)
    for x,w,z in (stations[0],stations[-1]):
        for h in (0,.084,.17):
            b.tube((x,-w,z+h),(x,w,z+h),.014,white,n=5)


def cabins(b):
    """Teak deckhouses, bridge glazing, lifebuoys and a pair of orange boats."""
    for x,z,w,d,h,n in ((-1.597,.559,1.434,.741,.311,4),(.946,.581,1.061,.769,.286,4),
                        (3.461,.636,1.486,.824,.423,6),(3.271,1.057,.911,.711,.249,4)):
        b.block(x,0,z+h*.5,w,d,h,white)
        b.block(x,0,z+h,w+.076,d+.071,.051,wood)
        for s in (-1,1):
            for j in range(n):
                u = x+((j+.5)/n-.5)*w
                b.block(u,s*(d*.5+.021),z+h*.527,w/n*.667,.066,h*.461,
                        amber if (j+int(x*7))%4==1 else navy)
    for s in (-1,1):
        y = s*.579
        for x in (2.79,3.471):
            wire(b,[(x,y*.824,.766),(x,y*.914,1.156),(x,y*1.319,1.156)],.021,white)
        x = 3.127
        rings(b,[[(x+r*cos(i*pi/6),y*1.136+w*sin(i*pi/6),h) for i in range(12)]
                 for h,r,w in ((.807,.379,.093),(.916,.519,.154),(.967,.533,.147))],orange)
        b.block(x,1.136*y,.984,.761,.193,.066,canvas)
        for x in (-2.41,1.89):
            w,h = ship_plans(x)
            b.tube((x,s*w,h+.064),(x,s*(w+.025),h+.064),.086,scarlet,n=10)
            b.tube((x,s*(w+.024),h+.064),(x,s*(w+.03),h+.064),.046,white,n=10)
    b.vertical(4.637,0,.831,1.843,.024,white,.017,n=6)
    orb(b,4.637,0,1.871,.036,gold,6)


def stay(b,p,q,r=.011,m=rope,sag=.061):
    a,c = Vector(p),Vector(q)
    points = []
    for i in range(6):
        t = i*.2
        points.append(a.lerp(c,t)-up*(4.*sag*t*(1.-t)))
    wire(b,points,r,m,4)


def mast(b,x,top,count):
    # The mast rakes slightly toward the stern. All yards have a folded
    # sail bent to their forward face, with braces to the after stay.
    def center(h):
        return Vector((x+.027*h,0.,h))
    for a,k,r,t in ((.561/top,.543,.078,.057),(.537,.817,.057,.043),(.811,1.,.043,.021)):
        b.tube(center(top*a),center(top*k),r,timber if count==4 else wood,t,n=8)
    for t in (.221,.363,.531,.796,.969):
        p = center(t*top)
        b.tube(p,p+up*.056,.057,white,n=7)
    for fraction,r in ((.536,.196),(.817,.131)):
        u,v,z = center(top*fraction)
        b.vertical(u,v,z-.067,z+.011,r*.36,wood,r,n=9)
        b.vertical(u,v,z,z+.037,r,white,n=9)
    for i in range(count):
        t = i/(count-1)
        p = center(top*(.398+.507*t))
        radius = (1.331-.476*t-.117*t*t)*(1. if count==5 else .854)
        axis_yard = Vector((-.704,.711,.033))
        a,c = p-axis_yard*radius,p+axis_yard*radius
        b.tube(a,c,.033 if i<3 else .027,wood,n=6)
        for j in range(8):
            low = a.lerp(c,(j+.092)/8)-up*.033
            end = a.lerp(c,(j+.939)/8)-up*.033
            b.tube(low,end,(.061-.021*t)*(1.-.12*cos(3.979*j)),canvas,n=6)
        for end in (a,c):
            b.tube(end,center(min(top*.99,p.z+top*.223)),.009,rope,n=4)
        if i in (0,count-1):
            stay(b,a,center(p.z-.176),.009,timber,.118)
            stay(b,c,center(p.z-.176),.009,timber,.118)
    for side in (-1,1):
        for j in range(4):
            u = x+(j-1.5)*.216
            width,h = ship_plans(u)
            p = Vector((u,side*width,h))
            q = center(top*.538)+Vector((0,side*.117,0))
            b.tube(p,q,.013,rope,n=4)
            if j==0:
                a = p
            elif j==3:
                for k in range(9):
                    t = k*.091+.076
                    b.tube(a.lerp(q,t),p.lerp(q,t),.007,rope,n=4)
        b.tube(center(top*.531)+Vector((0,side*.156,0)),center(top*.817),.013,rope,n=4)
    if count==4:
        p = center(top-.041)
        panel(b,[p,p+Vector((.013,0,-.219)),p+Vector((.527,-.047,-.169))],scarlet)
    orb(b,*center(top),.036,opal,6)


def rigging(b):
    towers = ((-2.847,5.248,5),(-.126,5.248,5),(2.283,4.93,4))
    for x,z,n in towers:
        mast(b,x,z,n)
    for (x,z,_),(u,h,_) in zip(towers,towers[1:]):
        for t in (.547,.817,.983):
            stay(b,(x+.027*t*z,0,t*z),(u+.027*t*h,0,t*h),.012,timber,.127)
        b.tube((x+.139,0,z*.936),(u+.037,0,1.178),.012,rope,n=4)
    b.tube((-4.006,0,.797),(-6.477,0,1.337),.061,wood,.024,n=8)
    b.tube((-4.713,0,.29),(-6.476,0,1.336),.018,bronze,n=5)
    for i in range(3):
        t = i*.5
        stay(b,(-5.634-.842*t,0,1.149+.188*t),
             (-2.774+.056*t,0,2.884+2.236*t),.013,rope,.029)
    for s in (-1,1):
        stay(b,(2.413,0,4.783),(4.319,.357*s,.897),.012,rope,.041)
    b.tube((2.31,0,1.679),(3.96,0,1.851),.033,wood,n=6)
    b.tube((2.351,0,2.883),(3.619,0,3.169),.027,wood,n=6)
    b.tube((3.619,0,3.169),(3.96,0,1.851),.013,rope,n=5)
    b.tube((3.619,0,3.169),(2.414,0,4.116),.013,rope,n=5)


def bollard(b,u,v):
    lathe(b,u,v,[(quay,.151),(quay+.061,.143),(quay+.153,.089),
                 (quay+.214,.126),(quay+.246,.091)],iron,8)


def training_ship():
    group('10  •  Żaglowiec')
    u,v = berth
    b = city_parts()
    hull(b)
    cabins(b)
    rigging(b)
    place(b,'Odra • Fregata szkolna',u,v,river)
    tricolour('Żaglowiec • Bandera',*site(u+4.637,v),river+1.816,.641,
              ('fffbee','e52946'),axis-.251)
    b = city_parts()
    for side in (-1,1):
        for j in range(2):
            x = side*(4.139-j*.671)
            w,h = ship_plans(x)
            p = u+side*(5.562-3.083*j)
            bollard(b,p,shore+.187)
            stay(b,(u+x,v+w,river+h+.113),(p,shore+.187,quay+.168),.022,rope,.09)
    place(b,'Odra • Cumy')
    beam('Burta',(u+.146,v-2.761,.319),(u,v,-.431),36.76,3.573,'ffdfb2')
    for s in (-1,1):
        beam('Pokład',(u+s*3.764,v-1.661,.719),(u+s*3.346,v,-.271),9.21,1.817,'ffce89')
    for x in (-2.71,1.931):
        beam('Takielunek',(u+x,v-.663,.139),(u+x,v-.077,3.517),7.713,.719,'ffbd73')


campus = District('Politechnika Morska',881,.103)
office = District('Urząd Wojewódzki',718,.106)


def regional(b,area,u,v,z=crest,a=0.):
    return area.finish(b,*site(u,v),z,axis+a)


def volute_gable(b,x,f,z,w,h,m):
    """Stepped brick shoulders with pale bands and a masonry volute."""
    body = ((.5,0.),(.5,.071),(.421,.071),(.421,.149),(.354,.219),(.347,.333),
            (.281,.333),(.281,.404),(.214,.472),(.193,.596),(.151,.596),(.143,.713),
            (.08,.786),(.08,.841))
    outline = [(x+w*s,z+h*k) for s,k in body]
    pts = outline+[(x,z+h)]+[(2*x-u,v) for u,v in reversed(outline)]
    polygon(b,pts,f,.704,m)
    wire(b,[(u,f-.017,v+.026) for u,v in pts],.046,cream,5)
    for j in range(-1,2):
        rectangle(b,x+j*.179*w,f-.031,z+.061*h,w*.091,h*.184,panes[(j+2)%9])
    molding(b,x,f-.071,z+.344*h,w*.617,.063,light)
    disc(b,x,f-.12,z+.552*h,.111*w,light,.176,14)
    disc(b,x,f-.127,z+.552*h,.078*w,shade,.017,14)
    for s in (-1,1):
        for u,v in ((.421,.113),(.269,.367),(.142,.651)):
            disc(b,x+s*u*w,f-.086,z+v*h,.073,cream,.193,8)
    orb(b,x,f,z+h+.064,.089,cream)


def segmental_gable(b,x,y,z,w,h,wall):
    """An arched hood flanked by curved shoulders over the older wings."""
    p = [(.5,0.),(.5,.137),(.442,.147),(.411,.274),(.297,.366),(.278,.579)]
    outline = [(x+w*u,z+h*k) for u,k in p]
    cap = [(x+.279*w*cos(i*pi/16),z+h*(.579+.421*sin(i*pi/16))) for i in range(1,16)]
    profile = outline+cap+[(2*x-u,t) for u,t in reversed(outline)]
    polygon(b,profile,y,.641,wall)
    wire(b,[(u,y-.047,t+.027) for u,t in profile],.063,light,6)
    arcade(b,x,y-.071,z+.159*h,.274*w,.547*h,.217*h,'curtain',band=.087,n=8)
    disc(b,x,y-.11,z+.837*h,.086,bronze,.121,8)
    for s in (-1,1):
        u = x+.451*s*w
        b.vertical(u,y,z+.136*h,z+.317*h,.047,cream,n=6)
        orb(b,u,y,z+.334*h,.097,light)


def campus_wing(area,u,f,w,depth,h,n,m,roof,style):
    r = Random(round(137*u))
    b = city_parts()
    b.block(0,depth*.5,(h-.174)*.5,w,depth,h+.174,m)
    b.block(0,depth*.5,.314,w+.128,depth+.143,.659,stone)
    for z,span,ht,finish in ((.704,.17,.107,light),(h*.538,.123,.071,ochre),
                             (h-.19,.179,.107,cream),(h-.037,.284,.133,light)):
        b.block(0,depth*.5,z,w+span,depth+span,ht,finish)
    hip(b,0,depth*.5,h,w+.327,depth+.347,1.427,w-1.487,.439,roof)
    for i in range(n):
        x = w*((i+.5)/n-.5)
        width = min(.349,.491*w/n)
        for j in range(3):
            z = .873+j*(h-1.117)/3.
            height = .616*(h-1.117)/3.
            pane(b,x,-.027,z-.046,width+.086,height+.077,cream)
            pane(b,x,-.037,z,width,height,r.choice(panes))
            pane(b,x,-.044,z,.023,height,bronze)
            pane(b,x,-.047,z+height*.681,width,.021,bronze)
            if j==2:
                b.block(x,-.054,z+height+.059,width+.137,.113,.057,light)
        if i%4==2:
            b.block(x,-.051,(h+.537)*.5,.139,.156,h-.863,ochre)
        if i%2==0 and abs(x)<.5*w-.851:
            b.block(x,depth*.179,h+.473,.437,.811,.46,m)
            pane(b,x,depth*.179-.417,h+.326,.213,.273,r.choice(panes))
            b.block(x,depth*.179,h+.723,.549,.97,.061,slate)
    for s in (-1,1):
        for i in range(6):
            y = depth*(i+.5)/6
            for j in range(3):
                z = 1.106+j*(h-1.117)/3.
                b.block(s*(w*.5+.009),y,z,.049,.354,.479,r.choice(panes))
    for q in style:
        x = w*q
        b.block(x,-.14,h*.5,2.273,.311,h,m)
        for j in (-1,1):
            pilaster(b,x+j*.943,-.317,.224,h-.307,.179)
        for j in range(3):
            x0 = x+(j-1)*.539
            for k in range(3):
                rectangle(b,x0,-.313,.719+k*.914,.307,.591,r.choice(panes),trim=cream)
        if u<-22.6 or 0<u<16.:
            segmental_gable(b,x,-.346,h-.047,2.717,1.441,ochre if u<0 else m)
        elif u>0 and q==0:
            volute_gable(b,x,-.346,h-.047,2.879,2.317,rose)
        else:
            volute_gable(b,x,-.346,h-.047,2.416,1.781 if u<0 else 1.481,m)
        if q==0:
            arcade(b,x,-.413,.023,.85,1.517,.416,shade,band=.097,bars=2)
            for s in (-1,1):
                pilaster(b,x+s*.671,-.417,.117,1.481,.144)
            b.block(x,-.436,1.687,1.867,.426,.143,light)
        if area==campus and q>.1:
            x0 = x+.293
            b.vertical(x0,.351,h+.544,h+1.98,.096,green,.041,n=6)
            orb(b,x0,.351,h+1.97,.066,gold)
    regional(b,area,u,f)


def maritime_office():
    group('11  •  Wały Chrobrego 1–4')
    # The Customs Directorate to the south, then the older insurance offices.
    campus_wing(campus,-16.693,10.217,11.567,4.463,3.177,16,rose,tile,(-.34,.287))
    campus_wing(campus,-29.55,11.578,13.893,5.362,3.637,19,brown,slate,(-.336,0,.336))
    campus_wing(campus,-41.283,13.056,9.07,3.96,3.086,11,rose,tile,(-.29,.24))
    # Towers of the provincial office rise from either end of its central wing.
    campus_wing(office,13.241,10.341,4.418,5.364,2.967,6,ochre,tile,(0.,))
    campus_wing(office,22.678,10.514,14.027,6.449,3.248,21,clay,tile,(-.237,0,.237))
    campus_wing(office,36.314,11.277,12.931,4.613,3.271,17,clay,tile,(-.313,.309))
    for x in (-25.39,-14.261,14.49,22.317,31.692):
        beam('Wały',(x,7.731,2.309),(x,10.364,3.776),87.63,3.416,'ffca8a')


def navigation_tower(x,signal):
    """The southern roof carries a sailor, the northern one a signal mast."""
    b = city_parts()
    w,dep = 2.173,2.283
    b.block(0,0,2.376,w,dep,4.979,clay)
    for z,q,h,m in ((.274,.071,.633,stone),(.631,.179,.133,cream),
                    (3.129,.146,.103,cream),(3.94,.126,.071,ochre),
                    (4.717,.11,.214,cream),(4.867,.267,.079,light)):
        b.block(0,0,z,w+q,dep+q,h,m)
    for s in (-1,1):
        for j in (-1,1):
            u = s*w*.453
            y = j*dep*.459
            b.vertical(u,y,2.83,4.964,.246,rose,.201,n=8)
            b.vertical(u,y,4.961,5.477,.244,copper,.047,n=8)
            orb(b,u,y,5.487,.049,gold,6)
    for k in range(4):
        d = city_parts()
        f = -dep*.5 if k%2==0 else -w*.5
        for j in (-1,0,1):
            u = j*.431
            arcade(d,u,f-.011,4.089,.231,.479,.096,panes[(k+j)%9],bars=1,n=7)
            if k==0 or k==3:
                for z in (.931,1.777,2.511,3.367):
                    rectangle(d,u,f,z,.266,.379,panes[(j+round(z*3))%9])
        regional(d,office,x,10.146,a=k*pi/2)
    hip(b,0,0,4.971,2.357,2.441,.621,1.44,1.512,copper,divisions=7)
    lathe(b,0,0,[(5.547,.807),(5.691,.777),(5.749,.681),
                  (5.993,.651),(6.041,.799)],rose,8,pi/8)
    for j in range(8):
        a = j*pi/4
        b.vertical(.641*cos(a),.641*sin(a),5.729,6.049,.081,light,n=6)
    if signal:
        lathe(b,0,0,[(6.043,.831),(6.181,.721),(6.33,.537),(6.469,.463)],copper,8,pi/8)
        b.vertical(0,0,6.39,7.681,.064,zinc,.028,n=7)
        for h,r in ((6.779,.721),(7.423,.391)):
            b.tube((-r,0,h),(r,0,h),.034,iron,n=4)
        orb(b,.513,0,6.779,.131,scarlet)
        for s in (-1,1):
            b.tube((s*.716,0,6.779),(0,0,7.514),.021,bronze,n=4)
    else:
        lathe(b,0,0,[(6.007,.83),(6.167,.681),(6.337,.436),(6.619,.419),
                     (6.781,.481),(6.973,.339),(7.107,.144),(7.247,.093)],copper,16)
        orb(b,0,0,7.211,.129,gold)
        b.vertical(0,0,7.246,7.613,.061,bronze,.103,n=6)
        orb(b,0,0,7.686,.081,bronze)
        b.tube((.193,0,7.297),(.121,0,7.631),.026,bronze,n=5)
    regional(b,office,x,10.146)
    beam('Urząd Wojewódzki',(x+1.731,7.936,5.316),(x,10.014,6.294),63,2.87)


town = District('Stare Miasto',739,.231)
back_streets = District('Śródmieście',736,.346)
outer = District('Pogodno',671,.434)
walls = ('stone','cream','sage','terracotta','white','cream','redbrick','linen',
         'terracotta','ochre','rose','brick','white')
roofs = ('redtile','tile','slate','tile','redtile','zinc','redtile','tile','slate')


def street_row(area,v,left,right,seed):
    r = Random(seed)
    x = left
    while x<right-1.8:
        w = min(right-x,r.uniform(1.864,3.117))
        depth = r.uniform(1.776,2.111)
        u = x+w*.5
        d = v+.174*cos(.3*u+.29*v)+r.uniform(-.083,.083)
        a = r.uniform(-.13,.127)
        h = r.uniform(1.847,3.473)+.329*sin(.537*u)-.284*cos(1.178*d)
        if abs(u-4.61)<3.167:
            h *= .793
        z = grade(d+depth*.614)-.047
        area.house(*site(u,d),z,w,depth,h,3,r.choice(walls),r.choice(roofs),axis+a,
                   style=r.choice(('gable','gable','hip','front','hip')),
                   rise=r.uniform(.536,1.073),bays=r.randint(3,5),
                   dormers=d<28 and r.random()<.429,chimneys=r.randint(0,2))
        x += w+r.uniform(.364,.631)


def cathedral():
    b = city_parts()
    x,d = -6.813,25.817
    z = grade(d)-.226
    b.block(0,.846,1.063,2.217,3.113,2.486,clay)
    hip(b,0,.846,2.231,2.34,3.313,1.026,.097,2.146,slate)
    b.block(0,0,1.569,1.267,1.264,3.663,clay)
    b.block(0,0,3.364,1.436,1.416,.121,cream)
    for s in (-1,1):
        for k in (-1,1):
            b.vertical(s*.567,k*.567,2.416,3.476,.116,clay,n=8)
            b.vertical(s*.567,k*.567,3.467,3.974,.158,slate,.021,n=8)
    for j in (-1,0,1):
        arch(b,.271*j,-.647,2.547,.183,.627,.161,shade,6)
    disc(b,0,-.669,2.261,.217,light,n=12)
    disc(b,0,-.68,2.26,.184,iron,n=12)
    lathe(b,0,0,[(3.437,.787),(3.716,.541),(4.177,.414),
                 (5.327,.049),(5.559,.017)],copper,8,pi/8)
    orb(b,0,0,5.393,.049,gold,6)
    regional(b,town,x,d,z,-.293)


def philharmonic():
    b = city_parts()
    x,d = 10.647,26.083
    z = grade(d+2.)-.073
    b.block(0,0,1.471,6.486,3.611,3.117,'white')
    for j,h in enumerate((.779,.743,.483,.536,.913,.943,.627,.483,.879)):
        u = (j-4)*.721
        rows = [(u+q,y,k) for y in (-1.817,1.817)
                for q,k in ((-.362,3.012),(.362,3.012),(.024,3.037+h))]
        b.add(rows,[(0,1,2),(3,5,4),(0,2,5,3),(2,1,4,5)],'white')
        for i in range(4):
            v = (i-1.5)*.166
            b.block(u+v,-1.821,1.549,.027,.113,2.927,'linen')
        if j%3:
            pane(b,u,-1.839,.357,.546,1.627,'joinery')
    regional(b,back_streets,x,d,z,-.139)


def pazim():
    b = city_parts()
    x,d = 18.876,38.446
    z = grade(d+1.274)-.113
    b.vertical(0,0,0,6.186,.697,glass,n=16)
    b.block(-.461,.181,3.09,.833,1.038,6.441,'stone')
    for i in range(18):
        a = .331*(i+1)
        b.vertical(0,0,a,a+.064,.723,'white',n=16)
    b.vertical(0,0,6.109,6.209,.787,'white',n=16)
    b.vertical(0,0,6.161,6.667,.526,slate,n=12)
    b.vertical(0,0,6.617,7.177,.037,zinc,n=6)
    regional(b,outer,x,d,z)


def skyline():
    group('12  •  Śródmieście')
    for j,(v,runs) in enumerate((
            (18.771,((-42.,45.),)),(22.219,((-42.,42.),)),
            (25.583,((-37.,-8.961),(-4.423,6.77),(14.471,46.))),
            (29.37,((-41.,-10.654),(-8.213,49.))),
            (32.749,((-38.,49.),)),(36.263,((-39.,16.217),(21.671,48.))),
            (39.69,((-40.,16.734),(20.633,48.))), (42.387,((-41.,51.),)))):
        area = town if j<3 else back_streets if j<5 else outer
        for i,(a,b) in enumerate(runs):
            street_row(area,v,a,b,517+j*53+i*7)
    cathedral()
    philharmonic()
    pazim()


bark = 'Pień'
surface(bark,'6c5036',.767,texture=('342823',(17,9,.913),.013))
foliage_palette = {
    'lime': ('273e1a','3f511a','637920','81902d','b2b43c'),
    'chestnut': ('162d1b','28411c','40591d','687b24','989731'),
    'plane': ('3c4b20','53641d','77872b','9fa235','bdb949'),
    'ash': ('21412a','365337','566826','778439','a3ae33'),
    'pine': ('18372a','21442c','37552d','4c7029','849133'),
    'cream': ('b1895c','d0ab78','fadd9b','fff8cc','fffcec'),
    'pink': ('922839','b52f47','e64664','fa768a','ffb29e'),
    'lavender': ('66347a','8d4583','b376ad','df9dd4','ffcaef'),
    'yellow': ('9a4a12','d27214','eb951f','ffd33a','ffea9e')}
for pigments in foliage_palette.values():
    for tint in pigments:
        foliage('Odra '+tint,tint)


def leaf(kind,i):
    return 'Odra '+foliage_palette[kind][i]


def crown(b,r,p,w,h,kind,detail):
    """Loose leaf sprays around a dark, nearly spherical core."""
    rows = []
    for j,(z,t) in enumerate(((-.914,.387),(-.283,.891),(.493,.851),(.873,.334))):
        row = []
        for i in range(7):
            a = 2*pi*(i+.241*j)/7
            ray = t*w*r.uniform(.867,1.179)
            row.append(p+Vector((ray*cos(a),ray*sin(a),h*(z+r.uniform(-.113,.128)))))
        rows.append(row)
    rings(b,rows,leaf(kind,r.choice((0,1,1,1,2))))
    for i in range((13,34,76)[detail]):
        a = 2.399*i+r.uniform(-.247,.197)
        z = r.uniform(-.903,1.)
        t = sqrt(1.-z*z)
        tip = Vector((w*t*cos(a),w*t*sin(a),h*z))*r.uniform(.934,1.223)
        side = Vector((-w*.243*sin(a),w*.243*cos(a),.081*h*cos(a*3.)))
        mid = p+tip*.79+up*h*.124
        shade_i = r.choice((1,2,2,3,3,4)) if z>.073 else r.choice((0,1,1,2,3))
        panel(b,[p+tip*.297,mid-side,p+tip,mid+side],leaf(kind,shade_i))
        for j in range(detail):
            q = p+tip*.864+side*(1.091*j-.613)
            t = q+tip*r.uniform(.113,.393)
            v = (q+t)*.5+up*h*.087
            u = side*r.uniform(.236,.397)
            panel(b,[q,v-u,t,v+u],leaf(kind,min(4,shade_i+j)))


def tree(u,v,z,h,kind,detail):
    b,c = city_parts(),city_parts()
    r = Random(round(369*u+157*v+873*h))
    trunk = Vector((.026*h,.013*h,.366*h))
    b.tube((0.,0.,-.171),trunk,.047*h,bark,.031*h,n=8)
    b.tube(trunk,(-.029*h,.039*h,.836*h),.033*h,bark,.009*h,n=6)
    n = (7,12,18)[detail]
    for i in range(n):
        f = i/(n-1.)
        a = i*2.399+r.uniform(-.247,.123)
        reach = h*r.uniform(.184,.294)*(1.+.131*sin(f*pi)-.717*f*f*f)
        ray = Vector((cos(a),sin(a),0.))
        p = reach*ray+up*h*(.447+.443*f+r.uniform(-.038,.061))
        start = trunk*r.uniform(.816,1.441)
        if detail:
            fork = start.lerp(p,.516)-up*h*.039
            b.tube(start,fork,.021*h,bark,.013*h,n=6)
            b.tube(fork,p,.014*h,bark,.006*h,n=5)
            if detail==2 and i%4==1:
                q = p+ray*.083*h-up*.036*h
                b.tube(fork,q,.009*h,bark,.004*h,n=4)
                crown(c,r,q,h*.119,h*.116,kind,1)
        else:
            b.tube(start,p,.016*h,bark,.006*h,n=4)
        w = h*r.uniform(.147,.197)
        crown(c,r,p,w*1.073,w*1.119,kind,detail)
    if v>16.:
        region = town if v<29. else back_streets
        for batch in (b,c):
            batch.slots = {region.tone(m):i for m,i in batch.slots.items()}
    place(b,'Platan • Pień',u,v,z)
    ob = place(c,'Linden canopy • Wały',u,v,z)
    ob['breeze'] = .426 if detail else .262


def lawns():
    b = city_parts()
    for side in (-1,1):
        k = 1 if side>0 else -1
        for front,depth,start,end in ((1.357,2.12,8.86,42.1),(4.881,2.614,7.239,41.981)):
            corners = [(x*side,y,crest+.017) for x,y in
                       ((start,front),(end,front),(end,front+depth),(start,front+depth))]
            panel(b,corners[::k],meadow)
    for x in (-2.477,2.477):
        corners = [(x+1.326*cos(i*pi/18),2.947+1.572*sin(i*pi/18),crest+.018)
                   for i in range(36)]
        panel(b,corners,meadow)
        wire(b,corners+[corners[0]],.041,cream)
    place(b,'Ground cover • Gazony')


def river_avenue():
    group('13  •  Park nad Odrą')
    lawns()
    for x,d,h,kind in ((-9.826,-1.743,2.963,'chestnut'),(-8.189,-2.841,1.933,'ash'),
                       (-11.813,-2.794,2.716,'lime'),(-13.781,-1.819,3.397,'plane'),
                       (-10.151,.273,3.237,'plane'),(-12.451,.583,3.491,'ash'),
                       (8.371,-2.371,2.241,'lime'),(9.971,-.427,3.167,'chestnut'),
                       (12.243,-2.793,2.416,'plane'),(11.723,.234,2.917,'ash')):
        tree(x,d,slope(d),h,kind,2)
    for x,d,h,kind in ((-10.677,2.581,3.813,'lime'),(-8.971,6.076,2.838,'ash'),
                       (-12.683,5.617,3.719,'chestnut'),(10.237,2.214,3.171,'plane'),
                       (9.147,5.936,3.279,'lime'),(12.47,5.39,3.934,'ash')):
        tree(x,d,crest,h*(.63 if x>12 else 1.),kind,2)
    r = Random(618)
    kinds = ('lime','ash','chestnut','plane','chestnut')
    for s in (-1,1):
        for v0,x0,lo,hi in ((-2.37,15.963,2.136,3.819),(.137,14.891,2.171,3.673),
                            (2.36,14.476,2.743,4.211),(6.27,15.981,2.837,4.191)):
            u = x0
            while u<47.:
                v = v0+r.uniform(-.553,.449)
                gap = min(abs(u*s-q) for q in (-32.317,-21.117,14.647,23.591,34.314))
                factor = .433+.551*ease(gap/3.116)
                tree(u*s,v,crest if v>1 else slope(v),r.uniform(lo,hi)*factor,
                     r.choice(kinds),int(u<36.))
                u += r.uniform(1.983,3.394)
    for v0,start in ((20.49,-34.),(23.76,-27.),(31.,-38.),(37.948,-34.)):
        u = start
        while u<41.:
            v = v0+r.uniform(-.16,.17)
            tree(u,v,grade(v),r.uniform(2.117,3.164),r.choice(kinds),0)
            u += r.uniform(2.67,4.27)


def bush(r,u,v,z,w,h,flower=None):
    b = city_parts()
    p = Vector((0,0,.431*h))
    crown(b,r,p,w,h*.613,'pine',1)
    for j in range(4):
        a = j*pi*.5+.179
        q = Vector((w*.696*cos(a),w*.696*sin(a),r.uniform(.317,.563)*h))
        crown(b,r,q,w*.467,h*.556,'chestnut',0)
    if flower:
        for j in range(18):
            a = j*2.399+r.uniform(-.174,.273)
            t = r.uniform(.176,1.097)
            z0 = h*(1.157-.561*t*t+r.uniform(-.111,.123))
            q = Vector((t*w*cos(a),t*w*sin(a),z0))
            for i in range(5):
                theta = a+i*pi*.4
                width = w*r.uniform(.101,.214)
                ray = Vector((cos(theta),sin(theta),r.uniform(-.141,.793)))*width
                side = Vector((-sin(theta),cos(theta),.137))*.619*width
                panel(b,[q-up*width*.473,q+ray-side,q+ray*1.766,q+ray+side],
                      leaf(flower,r.choice((1,2,2,3,3,4))))
    ob = place(b,'Quayside planting • Park Żeromskiego',u,v,z)
    ob['breeze'] = .233


def beds():
    group('14  •  Rabaty')
    r = Random(173)
    for s in (-1,1):
        u = 7.986
        flowers = ('pink','cream',None,'lavender','pink','cream',None,'yellow')
        while u<43.:
            v = r.uniform(-3.89,-3.173)
            bloom = r.choice(flowers)
            bush(r,s*u,v,slope(v),r.uniform(.473,.919),r.uniform(.451,.986),bloom)
            u += r.uniform(.627,1.371)
            if r.random()<.123:
                u += r.uniform(.857,2.197)
        for i in range(16):
            t = i*pi/8
            u = s*2.477+1.06*cos(t)
            v = 2.947+1.264*sin(t)
            bush(r,u,v,crest,.231,.221,'pink' if i%3 else 'cream')
        for i in range(9):
            t = i*2.399
            u = s*2.477+.117*i*cos(t)
            v = 2.947+.122*i*sin(t)
            bush(r,u,v,crest,.279,.343,'yellow' if i%2 else None)


def streetlight(u,v,z,h,*,triple=False):
    b = city_parts()
    lathe(b,0,0,[(0,.051*h),(.091*h,.051*h),(.114*h,.031*h),(.203*h,.031*h),
                 (.241*h,.023*h),(.831*h,.018*h),(.873*h,.034*h)],iron,7)
    b.vertical(0,0,.226*h,.249*h,.033*h,brass,n=7)
    if triple:
        for s in (-1,1):
            x = s*.194*h
            wire(b,[(0,0,.63*h),(x*.521,0,.684*h),(x,0,.711*h),(x,0,.779*h)],
                 .016*h,iron)
            b.vertical(x,0,.751*h,.801*h,.043*h,bronze,n=6)
            orb(b,x,0,.837*h,.066*h,opal,8,lift=1.141)
    orb(b,0,0,.934*h,.077*h,opal,9,lift=1.146)
    place(b,'Bulwar • Latarnie',u,v,z)
    beam('Aleja',(u,v,z+h*.79),(u,v-.11,z),7.41*h,1.067*h,'ffbd63')


def bench(u,v,z,a,k=1.):
    b = city_parts()
    for j in range(4):
        b.block(0,(j-1.5)*k*.046,.141*k,.911*k,.039*k,.033*k,timber)
    for s in (-1,1):
        x = s*k*.371
        for t in (-1,1):
            b.tube((x,t*k*.117,0),(x,t*k*.051,k*.149),.018*k,iron,n=4)
        b.tube((x,k*.076,k*.12),(x,k*.121,k*.31),.017*k,iron,n=4)
    for i in range(2):
        b.block(0,k*(.093+i*.017),k*(.237+.057*i),.911*k,.029*k,.046*k,timber)
    place(b,'Bulwar • Ławka',u,v,z,a)


def promenade_lamps():
    group('15  •  Latarnie')
    for s in (-1,1):
        streetlight(s*4.336,1.717,crest,1.294,triple=True)
        streetlight(s*3.517,-1.76,crest,.972)
        streetlight(s*7.447,7.116,crest,1.371,triple=True)
        for u in (11.661,16.977,22.814,28.261,34.611):
            streetlight(s*u,3.974,crest,1.544,triple=True)
        for u in (9.441,15.213,20.461,26.261,31.713,36.81):
            streetlight(u*s,-6.467,quay,1.366,triple=True)
        streetlight(s*2.973,-5.437,quay,1.331,triple=True)
        for u in (8.817,12.983,18.313,25.717,30.91):
            bench(u*s,-4.236,quay,0.,.817)
        for u in (4.711,5.717):
            bench(u*s,4.673,crest,0.,.834)
    for u in (-18.27,-16.34,-14.64,-7.9,-5.21,-.91,1.663,3.488,6.191,8.853,11.243,
              13.711,16.322,18.846,21.693,24.711,27.513,30.144,32.726,35.313):
        b = city_parts()
        bollard(b,u,shore+.217)
        place(b,'Bulwar • Poler')
    b = city_parts()
    for side in (-1,1):
        for j in range(23):
            u = (3.51+j*.619)*side
            y = shore-.036
            b.block(u,y,quay-.143,.079,.031,.067,amber if j%3==0 else zinc)
    place(b,'Bulwar • Światła')


clothes = ('173a5c','ac363b','fac747','eff4e9','36616e','926053','6472a8','ef8439')


def visitors():
    group('16  •  Zwiedzający')
    r = Random(719)
    plaza = [(-4.921,1.146,crest,2),(-.747,.147,crest,3),(.691,1.641,crest,1),
             (-.627,4.141,crest,1),(1.917,5.763,crest,2),(-3.167,5.916,crest,1),
             (4.174,3.113,crest,3),(5.913,1.966,crest,1),(-5.237,4.049,crest,2),
             (4.043,-.531,crest,2),(-3.279,-1.217,crest,1),(-.893,8.141,floor_z,2)]
    walkers = [(-11.164,-5.781,quay,2),(-6.23,-6.167,quay,2),(-4.711,-5.13,quay,1),
               (-2.077,-5.426,quay,2),(.581,-5.713,quay,2),(1.136,-6.471,quay,1),
               (4.621,-5.296,quay,2),(6.681,-5.761,quay,1)]
    for s in (-1,1):
        for t in (.231,.693):
            z = stair_z(round(t*step_count+.5)/step_count)
            walkers.append((s*stair_x(t),stair_y(t),z,1))
        for i in range(13):
            u = s*(8.221+i*1.981+r.uniform(-.473,.594))
            v = r.uniform(-6.181,-4.863)
            walkers.append((u,v,quay,r.randint(1,3)))
    for name,paths,scale in (('Wały • Tarasy',plaza,.341),('Bulwar • Spacer',walkers,.353)):
        strollers(name,397,[(*site(u,v),z,n) for u,v,z,n in paths],clothes,scale)


dock = river+.259
decking = 'Pomost'
surface(decking,'bf8c58',.78,texture=('6c442a',(.581,12,9),.017))


def pontoon(u,length):
    """Floating finger with a sloped gangway to the higher promenade."""
    b = city_parts()
    n = round(length/.184)
    b.block(0,length*.5,dock-.131,1.067,length,.151,navy)
    for j in range(n):
        b.block(0,(j+.5)*length/n,dock-.033,1.14,length/n-.009,.067,decking)
    for side in (-1,1):
        b.block(.537*side,length*.5,dock-.1,.096,length,.127,timber)
        for v in (1.71,length*.5,length-.44):
            b.vertical(side*.589,v,river-.326,dock+.439,.077,timber,n=8)
            b.vertical(side*.589,v,dock+.297,dock+.427,.086,white,n=8)
            b.vertical(side*.589,v,dock+.43,dock+.487,.096,zinc,.051,n=8)
        for j in (3,19,n-2):
            b.block(side*.431,j*length/n,dock+.049,.044,.174,.036,iron)
            b.vertical(side*.431,j*length/n,dock,dock+.047,.023,iron,n=5)
    seat(b,(0,-.211,walk-.064),(0,1.457,dock-.059),.973,.081,decking)
    for s in (-1,1):
        for v,z in ((-.211,walk),(.631,(walk+dock)*.5),(1.457,dock)):
            b.vertical(s*.454,v,z,z+.31,.021,iron,n=5)
        b.tube((s*.454,-.211,walk+.311),(s*.454,1.457,dock+.311),.021,white,n=6)
    place(b,'Łasztownia • Pomost',u,island)
    streetlight(u,island+length-.396,dock,1.153)


def launch(u,v,a,k,m,*,sailing=False):
    b = city_parts()
    def row(t,w,z):
        edge = ((-1.954,.033),(-1.556,.341),(-1.173,.49),(-.371,.581),
                (.483,.543),(1.254,.463),(1.691,.344),(1.766,.269))
        return [(x*t*k,side*r*w*k,(z+.046*x*x)*k) for side,sequence in
                ((-1,edge),(1,edge[::-1])) for x,r in sequence]
    rows = [row(*p) for p in ((.834,.614,-.391),(.917,.899,-.034),(.946,.926,.011),
                              (.993,1.,.279),(.998,1.019,.337),(1.,1.,.376))]
    for i,paint in enumerate((navy,scarlet,m,white,m)):
        rings(b,rows[i:i+2],paint,caps=False)
    panel(b,rows[0][::-1],navy)
    panel(b,rows[-1],decking)
    wire(b,rows[-1]+[rows[-1][0]],.024*k,white)
    for side in (-1,1):
        for j in range(4):
            dx = (j-1.5)*.311*k
            b.tube((dx,side*.431*k,.216*k),(dx,side*.587*k,.216*k),
                   .039*k,navy,n=7)
        for j in (-1,1):
            x = j*.816*k
            b.vertical(x,side*.521*k,.213*k,.391*k,.049*k,white,n=7)
    b.block(-.154*k,0,.487*k,1.384*k,.754*k,.236*k,white)
    b.block(-.05*k,0,.573*k,1.04*k,.766*k,.136*k,glass)
    b.block(-.114*k,0,.667*k,1.337*k,.813*k,.094*k,white)
    b.block(.991*k,0,.476*k,.617*k,.621*k,.137*k,m)
    if sailing:
        b.tube((-.321*k,0,.641*k),(-.147*k,0,4.137*k),.043*k,white,.024*k,n=6)
        b.tube((-.246*k,0,1.314*k),(1.413*k,0,1.418*k),.087*k,m,n=8)
        for side in (-1,1):
            b.tube((side*1.619*k,0,.534*k),(-.148*k,0,4.126*k),.012*k,rope,n=4)
            b.tube((0,side*.536*k,.39*k),(-.16*k,0,3.754*k),.011*k,rope,n=4)
            b.tube((-.224*k,0,2.804*k),(-.224*k,.444*side*k,2.813*k),.024*k,white,n=5)
        orb(b,-.147*k,0,4.143*k,.033*k,opal,6)
    else:
        b.block(1.819*k,0,.337*k,.279*k,.231*k,.34*k,iron)
        b.tube((-.23*k,0,.714*k),(.16*k,0,.996*k),.024*k,white,n=6)
        b.vertical(.157*k,0,.983*k,1.198*k,.026*k,iron,n=5)
    place(b,'Łasztownia • Jacht',u,v,river,a)


def marina():
    group('17  •  Marina')
    for u,length,turn in ((-39.47,7.941,.12),(-23.36,8.973,-.091),(-7.163,6.711,.136),
                          (3.942,7.192,-.116)):
        pontoon(u,length)
        b = city_parts()
        for j,side in enumerate((-1,1)):
            x = u+side*1.527
            d = island+length-2.736
            a = -.5*pi+turn
            scale = .891+.117*j+.073*sin(u)
            paint = 'bottle' if side<0 else scarlet if u<-20 else navy
            sailing = side>0 if u<-13 else side<0
            launch(x,d,a,scale,paint,sailing=sailing)
            for sign in (-1,1):
                p,q = rotate(x,d,a,1.311*sign*scale,-side*.324*scale)
                stay(b,(p,q,river+.497*scale),(u+side*.467,d-sign*1.613,dock+.04),
                     .016,timber,.104)
        place(b,'Łasztownia • Cumy')
    for u,v,k,m in ((-31.74,-62.739,.87,white),(-15.881,-63.134,.724,navy),
                    (-1.991,-62.938,.741,'bottle')):
        launch(u,v,-.036,k,m)


def island_path(v):
    t = v-island
    return (v*sin(axis)-1.958)/cos(axis)+3.981*sin(t*.151+1.966)


def island_ground():
    """A broad stone promenade curves away into the trees on Łasztownia."""
    b = city_parts()
    r = Random(263)
    for j in range(26):
        for i in range(148):
            u = (i-111)*.471+.234*(j%2)
            v = island-j*.311
            m = r.choice(('c8b6a1','baaa98','cebc9e','b8a999','b5a38d'))
            if j in (5,19,23):
                m = stone
            panel(b,[(u,v-.291,walk+.021),(u+.451,v-.291,walk+.021),
                     (u+.451,v,walk+.021),(u,v,walk+.021)],m)
    for j in range(238):
        v = island-8.088-.253*j
        t = v-.253
        a,c = island_path(v),island_path(t)
        for lo,hi,m in ((-60.,-2.28,meadow),(-2.28,-2.137,stone),(-2.137,2.137,paving),
                        (2.137,2.28,stone),(2.28,60.,meadow)):
            p = [(max(-60.,x),y,walk+.019)
                 for x,y in ((c+lo,t),(c+hi,t),(a+hi,v),(a+lo,v))]
            panel(b,p,m)
        if not j%2:
            for u in (-1.963,1.963):
                panel(b,[(c+u-.041,t,walk+.026),(c+u+.041,t,walk+.026),
                         (a+u+.041,v,walk+.026),(a+u-.041,v,walk+.026)],cream)
    place(b,'Ground cover • Łasztownia')


def table(u,v,color,angle):
    b = city_parts()
    b.vertical(0,0,0,.186,.136,iron,.061,n=8)
    b.vertical(0,0,.033,1.611,.027,white,n=8)
    b.vertical(0,0,.317,.389,.353,decking,n=12)
    for i in range(10):
        a,t = i*pi/5,(i+1)*pi/5
        p,q = [(1.103*cos(k),1.103*sin(k),1.311) for k in (a,t)]
        m = color if i%2 else canvas
        panel(b,[p,q,(0,0,1.608)],m)
        panel(b,[(p[0],p[1],1.171),(q[0],q[1],1.171),q,p],m)
        b.tube(p,(0,0,1.619),.011,cream,n=4)
    for j in range(4):
        a = (j+.287)*pi*.5
        x,y = .578*cos(a),.578*sin(a)
        b.vertical(x,y,.026,.229,.041,iron,n=5)
        b.vertical(x,y,.223,.274,.176,timber,n=8)
        b.tube((1.24*x,1.24*y,.241),(1.34*x,1.34*y,.456),.037,iron,n=5)
    place(b,'Łasztownia • Kawiarnia',u,v,walk+.019,angle)


def harbor_rail():
    b = city_parts()
    for i in range(-42,11):
        x = i*1.143
        if min(abs(x-u) for u in (-39.47,-23.36,-7.163,3.942))<1.173:
            continue
        y = island-.191
        b.vertical(x-.5715,y,0,.471,.024,iron,n=6)
        for z in (.189,.424):
            b.tube((x-.5715,y,z),(x+.5715,y,z),.024,iron,n=5)
        if i==10 or min(abs(x+1.143-u) for u in (-39.47,-23.36,-7.163,3.942))<1.173:
            b.vertical(x+.5715,y,0,.471,.027,iron,n=6)
    place(b,'Łasztownia • Reling',z=walk)


def island_walk():
    group('18  •  Łasztownia')
    island_ground()
    harbor_rail()
    for u in (-43.4,-37.62,-31.47,-25.26,-19.16,-13.31,-8.61,-2.48,2.661,8.71):
        streetlight(u,island-1.287,walk,1.781,triple=True)
    for u in (-38.511,-35.83,-29.184,-24.78,-18.129,-14.073,-10.636,-4.11,.37):
        bench(u,island-1.021,walk,pi,1.146)
    for u in (-36.411,-30.218,-27.336,-24.857,-14.891,-11.347,-7.971,-3.321):
        table(u,island-5.866+.496*sin(u*1.62),'bottle' if u<-15. else scarlet,.267*u)
    r = Random(146)
    people = []
    for i in range(21):
        u = 5.871-2.236*i+r.uniform(-.341,.527)
        v = island-r.uniform(1.664,3.84)
        people.append((*site(u,v),walk+.021,r.randint(1,3)))
    for v in range(-76,-113,-3):
        u = island_path(v)+r.uniform(-1.56,1.43)
        people.append((*site(u,v),walk+.021,r.randint(1,2)))
    strollers('Łasztownia • Bulwar',751,people,clothes,.406)


def island_gardens():
    group('19  •  Ogrody')
    r = Random(196)
    kinds = ('lime','plane','chestnut','ash')
    flowers = ('cream','lavender','pink','yellow',None)
    for i in range(28):
        u = -47.614+2.047*i
        v = island-7.187
        if abs(u-island_path(v))<3.61:
            continue
        if i%3!=1:
            tree(u,v,walk,r.uniform(1.147,1.796),r.choice(kinds),2 if -30<u<-11 else 1)
        for j in range(2):
            bush(r,u+j*.761,v+.314,walk,.486,.479,r.choice(flowers))
    for i in range(16):
        v = island-10.316-2.661*i
        u = island_path(v)
        for s in (-1,1):
            for j in range(5):
                x = u+(3.917+j*3.746)*s+r.uniform(-.338,.277)
                y = v+r.uniform(-.961,.719)
                if x<-57. or r.random()<.347:
                    continue
                # Keep the first row low so the boats read against the floating docks.
                h = r.uniform(1.583,2.18)+3.124*ease(i/7.)
                tree(x,y,walk,h,r.choice(kinds),int(j<=2))
            if s==(-1 if i%2==0 else 1):
                streetlight(u+1.934*s,v,walk,1.611)
            else:
                bench(u+1.947*s,v,walk,-s*pi*.5,1.078)
            for j in range(3):
                y = v-.731*j
                x = island_path(y)+2.826*s
                bush(r,x,y,walk,.573,r.uniform(.416,.73),r.choice(flowers))


landscape()
museum()
terrace()
promenade()
fountain()
training_ship()
maritime_office()
navigation_tower(16.891,False)
navigation_tower(28.429,True)
skyline()
river_avenue()
beds()
promenade_lamps()
visitors()
marina()
island_walk()
island_gardens()
