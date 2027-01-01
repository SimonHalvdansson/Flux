"""Szczecin. From Łasztownia, looking west across the Odra.

The museum, pavilions, crescent stairs, embankment and rigged ship all
share one tilted frame. Positive u follows the river north, v runs uphill.
The city is compressed in depth beyond the museum and along the two quays.
"""
from math import atan2, hypot, radians
from random import Random
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from city_districts import District
from hillside import aim_camera, foliage, key, moments

pitch = 9.047
sight = radians(pitch)
distance = focus*1.389
aim_camera(xyz(0,-distance*cos(sight),2.773+distance*sin(sight)),pitch,393)
import backdrop as bd  # reads the camera above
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
        u = -47.+i*.352
        v = island-.372+(shore-island+.744)*j/228
        grain = cos(.417*u+1.614*v)+.437*sin(2.216*u-.614*v)
        peak = sin(.571*u+3.836*v+.714*grain)
        rough = cos(6.716*v-1.377*u)+.386*cos(4.14*u+5.71*v)
        ripple = .014*peak+.009*rough+.004*sin(11.36*v+2.78*grain+4.78*u)
        return point(u,v,river+ripple)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .021
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .102
    grid_mesh('Inlet',240,228,wave,'Fjord')


def landscape():
    group('06  •  Odra')
    river_grid()
    def strip(name,a,b,front,back,height,m,nx,ny):
        def vertex(i,j):
            v = front+(back-front)*j/ny
            return point(a+(b-a)*i/nx,v,height(v))
        grid_mesh(name,nx,ny,vertex,m)
    strip('Road bed',-57.,57.,shore,upper_edge+.28,lambda v:quay,paving,171,14)
    strip('Open forum',-57.,57.,upper_edge,24.,lambda v:grade(v)-.006,paving,114,22)
    for a,b in ((-57.,-7.43),(7.43,57.)):
        strip('Sloping meadow',a,b,-4.026,upper_edge,slope,meadow,85,24)
    strip('Channel',-61.,61.,-134.,island,lambda v:walk,setts,61,35)
    b = city_parts()
    for y,z in ((shore,quay),(island,walk)):
        direction = 1. if y==shore else -1.
        # Just under the paving behind it, or its covered top bakes black and flickers through.
        b.block(0,y+.178*direction,river,116.,.391,(z-river)*2-.024,basalt)
        b.block(0,y,z-.073,116.,.491,.157,stone)
        for i in range(88):
            u = (i-43.5)*.964
            b.block(u,y,z-.014,.943,.57,.089,masonry[i%len(masonry)])
            if i%4==1:
                end = y-.226*direction
                b.block(u,end,river+.094,.107,.12,.743,timber)
                b.block(u,end,z-.216,.126,.143,.079,iron)
    place(b,'Bulwar • Nabrzeże')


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
    b.block(center,y+.016,.381,w-.023,.139,.991,dusk)
    for z,h,m in ((.201,.223,stone),(.916,.117,cream),(1.037,.091,light),
                  (2.781,.132,ochre),(2.912,.196,cream),(3.073,.134,light)):
        # Project the cornice and its drip edge beyond the frieze.
        outset = .032 if m == light else .017 if m == cream else 0.
        b.block(center,y-.083-outset,z,w+outset,.243,h,m)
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
    b.block(x,y,.386,w-.023,.233,.987,dusk)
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
    b.block(0,f,.584,w+.024,.179,1.303,brown)
    for z,h,span,m in ((.066,.133,4.926,stone),(1.167,.131,4.931,cream),
                       (1.261,.093,4.982,light),(3.418,.109,4.987,brown),
                       (3.519,.197,5.021,cream),(3.663,.119,5.196,light)):
        outset = .044 if m == light else .021 if m == cream else 0.
        b.block(0,f-.081-outset,z,span,.267,h,m)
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
    # The cornice and fountain shell frame a row of deep stone voussoirs.
    # Carry these back into the bank so the narrow strip above the niche
    # survives from a low angle as well as from the painted camera.
    b.block(0,-1.16,1.385,4.21,.48,.612,stone)
    for i in range(-6,7):
        x = i*.284
        b.block(x,-1.427-.024*cos(i*.52),1.468,.282,.158,.389,stone if i%3 else cream)
    b.block(0,-1.452,1.666,3.874,.169,.062,light)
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
    # Dressed overall for the finish of the Tall Ships Races. A line of
    # signal flags from the bowsprit to the stern passes over all three masts.
    line = [(-6.477,1.337),(-2.705,5.248),(.015,5.248),(2.407,4.93),(4.319,1.71)]
    flags = ((scarlet,white),(sky,sunny),(white,navy),(sunny,scarlet),(mint,white),(navy,orange))
    k = 0
    for (x,z),(q,h) in zip(line,line[1:]):
        count = round(hypot(q-x,h-z)/.418)
        def cord(t):
            return Vector((x+(q-x)*t,-.06-.159*sin(pi*t),z+(h-z)*t-.23*sin(pi*t)))
        for j in range(count):
            p,r = cord(j/count),cord((j+1)/count)
            b.tube(p,r,.012,rope,n=4)
            orb(b,*p,.044,opal,n=6)
            for level,shade0 in enumerate(flags[k%len(flags)]):
                def end(t,level):
                    return p.lerp(r,t)+Vector((.031*level,-.059*level,-.114*level))
                panel(b,[end(.14,level),end(.86,level),end(.86,level+1),end(.14,level+1)],shade0)
            k += 1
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
    for x in (-2.4,.0,2.4):
        beam('Gala',(u+x,v-1.28,river+2.323),(u+x,v,river+4.54),11.34,.697,'ffe4a1')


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


def uphill(x,d):
    """Distance of a place from the river wall, v in the museum's frame."""
    return d*cos(axis)-(x-1.958)*sin(axis)


town = bd.City('Śródmieście',300,near=16.,far=94.,top=.392,level=crest-.03,turn=-.46,shrink=.36,
               cell=(12.4,9.8),storey=.8,pitch=.5,street=.7,haze=(.05,.42),sky=.1,start=6.)


def ducal_castle():
    """Four wings behind a crested attic. The bell tower stands over the northern one."""
    b = city_parts()
    wall = bd.facade('f4e7cd',.46,.7,pane=(.4,.56),lit=.34)
    for x,y,w,l in ((0,-1.9,7.4,1.5),(0,1.9,7.4,1.5),(-3.,0,1.4,2.4),(3.,0,1.4,2.4)):
        b.block(x,y,1.05,w,l,2.1,wall)
        b.block(x,y,2.16,w+.14,l+.14,.13,'d9b48c')
        frieze(b,x,y,[(2.2,w-.1,l-.1),(2.62,w-.9,l-.9)],'copper')
    for i in range(15):
        x = (i-7)*.5
        for y in (-2.66,1.14):
            arc = [(x+.21*cos(k*pi/6),y,2.22+.36*sin(k*pi/6)) for k in range(7)]
            b.face(arc,'f4e7cd')
            b.face([(p,q+.08,z) for p,q,z in arc[::-1]],'f4e7cd')
    for x,y,w,z,h in ((2.3,1.7,1.35,4.3,2.7),(-.75,1.8,1.1,3.7,2.2),(-3.3,-1.8,.95,2.7,1.6)):
        bd._shaft(b,x,y,0,z,w,'f4e7cd','d9b48c',storeys=3,clock=x<0)
        bd._head(b,x,y,z,w,h,'helm','copper','f4e7cd')
    return b


snow = 'Szkło filharmonii'
frost = 'Połacie filharmonii'
surface(snow,'eef1f7',.42,glow=.26)
surface(frost,'cdd6e4',.46,glow=.16)


def philharmonic():
    """Ranks of steep white gables of uneven height, lit from inside after dark."""
    b = city_parts()
    def shed(x,y,w,l,eave,top):
        def at(u,v,z):
            return x+u,y+v,z
        for v,s in ((-l/2,1),(l/2,-1)):
            b.face([at(s*u,v,z) for u,z in ((-w/2,0),(w/2,0),(w/2,eave),(0,top),(-w/2,eave))],snow)
        for s in (-1,1):
            b.face([at(s*w/2,s*-l/2,0),at(s*w/2,s*l/2,0),at(s*w/2,s*l/2,eave),at(s*w/2,s*-l/2,eave)],snow)
            b.face([at(s*w/2,s*-l/2,eave),at(s*w/2,s*l/2,eave),at(0,s*l/2,top),at(0,s*-l/2,top)],frost)
        for i in range(1,4):
            u = w*(i/4-.5)
            b.block(*at(u,-l/2-.01,(eave+.1)/2),.03,.05,eave-.1,frost)
    for y,x,row in ((1.1,-1.75,((.9,1.8,3.),(.8,1.7,2.6),(1.,1.9,3.5),(.8,1.7,2.7))),
                    (-.5,-2.1,((.86,1.7,2.72),(.7,1.6,2.3),(.98,1.86,3.2),(.7,1.6,2.4),(.92,1.74,2.9)))):
        for w,eave,top in row:
            shed(x+w/2,y,w,1.7,eave,top)
            x += w
    return b


def pazim():
    """The round glass tower at Plac Rodła, with the white hotel at its foot."""
    b = city_parts()
    drum = bd.facade('8fb0c6',.2,.24,pane=(.92,.62),frame='f1efe8',glass=('3f6e8e','8fbad2'),lit=.4)
    hotel = bd.facade('efeae0',.24,.24,pane=(.6,.5),lit=.4)
    ring = [(.62*cos(k*pi/9),.62*sin(k*pi/9)) for k in range(18)]
    for p,q in zip(ring,ring[1:]+ring[:1]):
        b.face([(*p,0),(*q,0),(*q,4.7),(*p,4.7)],drum)
    lathe(b,0,0,[(4.7,.7),(4.84,.7),(4.84,.5),(5.16,.5)],'f1efe8',18)
    b.block(-.5,.3,2.5,.62,.9,5.,'e9e4da')
    b.block(1.3,.3,1.05,1.9,1.1,2.1,hotel)
    b.block(-1.5,.2,.8,1.5,1.2,1.6,hotel)
    b.vertical(0,0,5.16,6.1,.04,'f1efe8',.015,n=5)
    return b


def districts(x,d):
    u = x*town.lens.scale(d)
    chance = Random(round(97*x+61*d)).random()
    if (d>64 and -7.6<u<1.4) or (d>70 and u<-16.5):
        return 'park'   # Jasne Błonia with its plane trees, the great cemetery to the west
    if u<-5.5 and d<60:
        return 'old'
    if chance<.1:
        return 'park' if chance<.07 else 'square'
    if d>82:
        return 'estate' if chance>.8 else 'villas'
    return 'quarter'


def boulevard(points,width,r):
    """One of the avenues that leave the star squares, under two rows of tall planes."""
    town.avenue(points,width,trees=False)
    k = 0.
    for x,d,e,n in bd._walk(points,.5):
        k -= .5
        if k<=0:
            size = r*town.size(d)
            for s in (-1,1):
                town.tree(x-s*n*(.5*width-.1),d+s*e*(.5*width-.1),size)
            k = 1.7*size


def horizon():
    """The city between the castle hill and the shipyard, then the moraine to the north-west."""
    group('12  •  Śródmieście')
    bricks = 'ab5136'
    hill = town.spot(-7.3,.437)
    town.hill(*hill,8.,1.3)
    town.put(ducal_castle(),*hill,.14,name='Zamek Książąt Pomorskich',haze=.08,flood=.4,scale=.86)
    town.reserve(hill[0]-.4,hill[1]-6.6,8.,8.,.14)   # the green terraces below the walls
    for i in range(11):
        town.tree(hill[0]-4.2+.84*i,hill[1]-3.9-1.5*sin(2.4*i),.42+.1*sin(5.*i))
    town.put(bd.church(7.4,1,wall=bricks,roof='b2583f',head='spire',slim=1.25,nave=.95,storeys=4),
             *town.spot(-10.1,.422),2.6,name='Katedra św. Jakuba',haze=.12,flood=.3)
    town.put(bd.church(9.6,0,wall=bricks,roof='a9503a',crossing='turret',nave=.52),*town.spot(-15.6,.434),1.15,
             name='Kościół św. Jana',haze=.08,flood=.2)
    hall = town.spot(-3.95,.4235)
    town.put(philharmonic(),*hall,.16,name='Filharmonia',haze=.05,scale=1.12)
    town.reserve(hall[0]+.6,hall[1]-7.,6.4,10.)     # Plac Solidarności
    town.put(pazim(),*town.spot(2.05,.414),.3,name='Pazim',haze=.14)
    town.put(bd.skyscraper(5.6,1.7,1.,style='glass',crown='sail',tone='5d7488'),*town.spot(5.,.408),.35,
             name='Hanza Tower',haze=.16)
    town.put(bd.church(4.6,1,wall=bricks,roof='a9503a',head='needle'),*town.spot(-13.1,.4075),.5,
             name='Kościół św. Wojciecha',flood=.2)
    boulevard([(-5.,28.),(2.,45.),(11.,66.),(22.,93.)],2.2,1.25)
    boulevard([(10.,30.),(8.,48.),(4.,70.),(-2.,93.)],2.,1.2)
    boulevard([(-30.,38.),(-22.,62.),(-13.,93.)],1.9,1.2)
    for u,h,tone,a in ((14.4,6.,'3d6f93',.4),(16.2,6.6,'d39a2f',2.8),(22.,6.2,'3d6f93',.2)):
        town.put(bd.crane(h,'slewing',tone=tone),*town.spot(u,.405),a,name='Stocznia • żuraw',haze=.18,flood=.2)
    town.put(bd.gantry(5.,6.2,tone='3d6f93'),*town.spot(19.6,.402),.2,name='Stocznia • suwnica',haze=.18,flood=.2)
    town.fill(districts,walls=('ead9bb','d9b48c','c98a6a','efe6d6','b9b4a2','e3c79a','a9614a'),
              roofs=('b4553d','a5503c','8c4c3a','c26a48','6d6a72'),old=('gabled','gabled','gable'),
              roof=('mansard','gable','hip'),floors=(3,4,4,5),lit=.32,lamps=0,leafy=.9,slabs=(4,5,8),
              where=lambda x,d:uphill(x,d)>23.,apron=.5)
    town.stats()
    near = bd.hills('Wzgórza Warszewskie',[(-24,.5),(-20,.36),(-15,.62),(-11,.4),(-7,.66),(-3,.55),(0,.62),(3.4,1.05),
                    (7,1.62),(10.5,1.2),(14,1.75),(18,1.1),(21,1.45),(24,1.1)],d=116.,foot=.3905,haze=.22,canopy=.12,lights=40,detail=.8)
    bd.hills('Puszcza Wkrzańska',[(-24,1.05),(-18,1.3),(-13,1.),(-7,1.18),(-2,1.05),(3,1.5),(12,2.05),(17,2.),(24,1.7)],
             d=138.,foot=.3905,haze=.42,detail=.7)
    for u,h,a in ((-19.4,3.1,.3),(-17.2,2.8,1.),(-15.4,2.9,.6),(-5.6,2.9,.7),(-3.9,2.6,.1),(9.4,2.6,.9),(11.4,2.4,.5)):
        bd.put(bd.turbine(h,angle=a),'Wiatraki',*near.crest(u),haze=.3,paint=True)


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


def crown(b,r,p,w,h,kind,detail,behind=False):
    """Loose leaf sprays around a dark, nearly spherical core.

    Sprays that the core hides from every camera position are left out,
    and half of the others on the far side of a tree.
    """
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
        hidden = t*sin(a+axis)>.5 and z<.6 or behind and i%2
        tip = Vector((w*t*cos(a),w*t*sin(a),h*z))*r.uniform(.934,1.223)
        side = Vector((-w*.243*sin(a),w*.243*cos(a),.081*h*cos(a*3.)))
        mid = p+tip*.79+up*h*.124
        shade_i = r.choice((1,2,2,3,3,4)) if z>.073 else r.choice((0,1,1,2,3))
        if not hidden:
            panel(b,[p+tip*.297,mid-side,p+tip,mid+side],leaf(kind,shade_i))
        for j in range(detail):
            q = p+tip*.864+side*(1.091*j-.613)
            t = q+tip*r.uniform(.113,.393)
            v = (q+t)*.5+up*h*.087
            u = side*r.uniform(.236,.397)
            if not hidden:
                panel(b,[q,v-u,t,v+u],leaf(kind,min(4,shade_i+j)))


def outside(u,v,margin):
    """True beyond the widest view of the tabs and the tilt."""
    x,d = site(u,v)
    return abs(x)>town.lens.reach(d)+margin


def tree(u,v,z,h,kind,detail):
    if outside(u,v,.5*h):
        return
    b,c = city_parts(),city_parts()
    r = Random(round(369*u+157*v+873*h))
    trunk = Vector((.026*h,.013*h,.366*h))
    b.tube((0.,0.,-.171),trunk,.047*h,bark,.031*h,n=8)
    b.tube(trunk,(-.029*h,.039*h,.836*h),.033*h,bark,.009*h,n=6)
    n = (7,12,18)[detail]
    for i in range(n):
        f = i/(n-1.)
        a = i*2.399+r.uniform(-.247,.123)
        behind = sin(a+axis)>.4 and f<.7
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
                crown(c,r,q,h*.119,h*.116,kind,1,behind)
        else:
            b.tube(start,p,.016*h,bark,.006*h,n=4)
        w = h*r.uniform(.147,.197)
        crown(c,r,p,w*1.073,w*1.119,kind,detail,behind)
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
            hidden = t*sin(a+axis)>.7
            q = Vector((t*w*cos(a),t*w*sin(a),z0))
            for i in range(5):
                theta = a+i*pi*.4
                width = w*r.uniform(.101,.214)
                ray = Vector((cos(theta),sin(theta),r.uniform(-.141,.793)))*width
                side = Vector((-sin(theta),cos(theta),.137))*.619*width
                tone = leaf(flower,r.choice((1,2,2,3,3,4)))
                if not hidden:
                    panel(b,[q-up*width*.473,q+ray-side,q+ray*1.766,q+ray+side],tone)
    if outside(u,v,w):
        return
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


def streetlight(u,v,z,h,*,triple=False,power=True):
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
    if power:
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

# --- Łasztownia, the near bank ---------------------------------------------------------------
# Along this quay u still runs north. Inland, towards the viewer, places are given as q metres from the edge.
setts = 'Bruk'
girder = 'Dźwig'
steel = 'Dźwig • stal'
sail = 'Żagiel'
tar = 'Smoła'
wine = 'Wiśnia'
sky = 'Błękit'
mint = 'Mięta'
sunny = 'Słonecznik'
pebble = 'Żwir'
surface(setts,'b8aa98',.84,texture=('97897b',(.31,.37,.9),.012))
city_paving(material(setts),.62,.31,axis-yaw)
surface(girder,'dd9a35',.56,.14,('a8611f',(3.1,3.3,.61),.006))
surface(steel,'50565a',.51,.42,('30363b',(6,7,1.3),.005))
surface(sail,'fdf3dd',.81,texture=('ead9b4',(1.3,1.6,.77),.009),glow=.12)
surface(tar,'2c2b2f',.58,.1,('17171b',(6,8,9),.006))
surface(wine,'8e2734',.55,.08,('5d1722',(4,5,3),.005))
surface(sky,'3f86b8',.47,.1,('2a5f8c',(4,5,3),.004))
surface(mint,'8cc7ae',.52,.08,('669f8a',(4,5,3),.004))
surface(sunny,'f2b632',.49,.08,('cf8a1f',(4,5,3),.004))
surface(pebble,'dcb676',.88,texture=('a8794a',(7,7,7),.03))
mown = 'Murawa'
surface(mown,'a7ad52',.867,texture=('7f8f3c',(.93,1.07,.8),.03))
turf = 'Wysoka trawa'
surface(turf,'8c9a41',.867,texture=('5d7431',(1.7,1.9,.8),.05))
neon = ('Neon • błękit','Neon • fiolet','Neon • róż')
for tube_light,tint in zip(neon,('6fb4ff','b98cff','ff8f86')):
    surface(tube_light,tint,.3,glow=3.1)
trousers = ('27303f','3d3733','4c5a63','5c4636','6f7c8d','d8cdb6')
skins = ('efb592','e3a27c','d3916a','b97a55')
hairs = ('46301f','2c2320','c69a66','8c5a35','dcc79c','a39d96')
shirts = ('f6f1e4','c9423a','2f5f93','f0b43c','4b8f7d','dd8fa0','5b6d94','e7dbc1','ef8439','3b4a66')
crowd = Random(1926)


class Kadr(city_parts):
    """Local axes inside a shared batch: x ahead, y to the left and z up, all k times as large."""
    def __init__(self,b,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.b,self.o,self.c,self.s,self.k = b,(x,y,z),k*cos(a),k*sin(a),k

    def spot(self,x,y,z=0.):
        u,v,w = self.o
        p = u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z
        return self.b.spot(*p) if isinstance(self.b,Kadr) else p

    def add(self,vs,fs,m):
        u,v,w = self.o
        self.b.add([(u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z) for x,y,z in vs],fs,m)


def bulb(b,x,y,z,r=.03,m=opal):
    b.add([(x-r,y,z),(x+r,y,z),(x,y-r,z),(x,y+r,z),(x,y,z-r),(x,y,z+r)],
          [(0,2,5),(2,1,5),(1,3,5),(3,0,5),(2,0,4),(1,2,4),(3,1,4),(0,3,4)],m)


def garland(b,p,q,n,sag=.25,colours=(opal,)):
    """A string of bulbs that hangs between two points."""
    a,c = Vector(p),Vector(q)
    path = [a.lerp(c,i/n)-up*(4.*sag*(i/n)*(1.-i/n)) for i in range(n+1)]
    wire(b,path[::2] if n%2==0 else path,.007,tar,3)
    for i,p in enumerate(path[1:-1]):
        bulb(b,p.x,p.y,p.z-.035,.034,colours[i%len(colours)])


def person(b,x,y,z,a,pose='stands',h=None,coat=None,r=crowd):
    """Somebody who looks along a. Whoever sits or lies has the seat at height z."""
    f = Kadr(b,x,y,z,a,h or r.uniform(.48,.56))
    coat,legs = coat or r.choice(shirts),r.choice(trousers)
    low = 0. if pose=='stands' else .42
    lean = -.21 if pose=='lies' else 0.
    for s in (-1,1):
        if pose=='stands':
            f.tube((r.uniform(-.09,.09),s*.056,0),(0,s*.048,.48),.04,legs,.056,n=4)
        elif pose=='sits':
            f.tube((-.02,s*.056,.05),(.25,s*.07,.05),.053,legs,.046,n=4)
            f.tube((.25,s*.07,.07),(.28,s*.066,-.24),.042,legs,.032,n=4)
        else:
            f.tube((-.02,s*.056,.06),(.24,s*.06,.12),.053,legs,.046,n=4)
            f.tube((.24,s*.06,.12),(.49,s*.05,-.05),.043,legs,.031,n=4)
        f.tube((lean,s*.115,.79-low),(lean+r.uniform(.04,.2),s*.145,.5-low),.032,coat,.024,n=3)
    lathe(f,lean*.5,0,[(.43-low,.071),(.61-low,.065),(.77-low,.073),(.835-low,.03)],coat,5,stretch=1.6)
    lathe(f,lean+.016,0,[(.82-low,.03),(.895-low,.053),(.96-low,.041)],r.choice(skins),5)
    lathe(f,lean-.008,0,[(.875-low,.055),(.95-low,.058),(1.-low,.026)],r.choice(hairs),5)


def group_of(b,x,y,z,n,spread=.25,r=crowd):
    """People who stand together and talk."""
    turn = r.uniform(0,2*pi)
    for i in range(n):
        a = turn+2*pi*i/n+r.uniform(-.3,.3)
        d = spread*(1.+.32*(n-2))*r.uniform(.8,1.25)
        person(b,x+d*cos(a),y+d*sin(a),z,a+pi,h=r.uniform(.31,.39) if n>2 and i==n-1 else None)


def curve(points,n=6,closed=False):
    """A smooth line through a few points."""
    k = len(points)
    at = (lambda i: points[i%k]) if closed else (lambda i: points[min(k-1,max(0,i))])
    line = []
    for i in range(k if closed else k-1):
        p,q,r,s = at(i-1),at(i),at(i+1),at(i+2)
        for j in range(n):
            t = j/n
            line.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p,q,r,s)))
    return line if closed else line+[tuple(points[-1])]


def patch(b,points,m,lift):
    """Something painted on the ground. The outline is given in u and q."""
    pts = [(u,island-q,walk+lift) for u,q in points]
    turn = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(pts,pts[1:]+pts[:1]))
    panel(b,pts if turn>0 else pts[::-1],m)


def ribbon(b,line,width,m,lift):
    """A path of even width along a line in u and q."""
    sides = []
    for i,(u,q) in enumerate(line):
        (x,y),(s,t) = line[max(0,i-1)],line[min(len(line)-1,i+1)]
        k = .5*width/hypot(s-x,t-y)
        sides.append(((u-(t-y)*k,q+(s-x)*k),(u+(t-y)*k,q-(s-x)*k)))
    for (p,q),(r,s) in zip(sides,sides[1:]):
        patch(b,[p,q,s,r],m,lift)


def lattice(b,knots,n,m,r=.034,thin=.0145):
    """A girder of four chords through evenly spaced knots (x, z, half width, half height)."""
    dx,dz = knots[-1][0]-knots[0][0],knots[-1][1]-knots[0][1]
    dx,dz = dx/hypot(dx,dz),dz/hypot(dx,dz)
    def corner(t,s,j):
        k = min(int(t*(len(knots)-1)+1e-9),len(knots)-2)
        f = t*(len(knots)-1)-k
        x,z,w,h = (p+(q-p)*f for p,q in zip(knots[k],knots[k+1]))
        return x-dz*j*h,s*w,z+dx*j*h
    parts = len(knots)-1
    for s in (-1,1):
        for j in (-1,1):
            for k in range(parts):
                b.tube(corner(k/parts,s,j),corner((k+1)/parts,s,j),r,m,n=4)
    for i in range(n):
        t,u,z = i/n,(i+1)/n,(-1)**i
        for s in (-1,1):
            b.tube(corner(t,s,z),corner(u,s,-z),thin,m,n=3)
            b.tube(corner(t,z,s),corner(u,-z,s),thin,m,n=3)
        if i%2==0:
            for s in (-1,1):
                b.tube(corner(t,s,-1),corner(t,s,1),thin,m,n=3)
                b.tube(corner(t,-1,s),corner(t,1,s),thin,m,n=3)


def crane(u,turn,lift,haul,tone,neon_m):
    """One of the three harbour cranes that the town calls crane dinosaurs: a riveted portal on rails,
    a house that slews on it, and a long neck with a beak."""
    b = city_parts()
    p = Kadr(b,u,island-2.85,walk+.027)
    for s in (-1,1):
        p.block(0,s*1.35,.262,2.96,.19,.17,steel)
        for x in (-1.24,-.87,.87,1.24):
            p.tube((x,s*1.35-.07,.134),(x,s*1.35+.07,.134),.131,iron,n=9)
        for t in (-1,1):
            rings(p,[[(t*x+i*w,s*y+j*w,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                     for x,y,w,z in ((1.04,1.35,.125,.346),(1.01,1.29,.135,1.45),(.94,1.17,.17,2.62))],girder)
            p.tube((t*1.,s*1.27,1.62),(t*.18,s*1.19,2.6),.05,girder,n=4)
            p.tube((t*1.,s*1.26,1.62),(t*.95,s*.2,2.6),.05,girder,n=4)
        p.block(0,s*1.17,2.75,2.24,.3,.27,girder)
        p.block(0,s*1.33,2.75,2.26,.03,.06,steel)
    for t in (-1,1):
        p.block(t*.94,0,2.75,.3,2.04,.27,girder)
    p.block(0,0,2.913,2.62,3.02,.05,steel)
    for s in (-1,1):
        for z in (.17,.33):
            p.tube((-1.28,s*1.48,2.94+z),(1.28,s*1.48,2.94+z),.013,sunny,n=3)
            p.tube((s*1.28,-1.48,2.94+z),(s*1.28,1.48,2.94+z),.013,sunny,n=3)
        for i in range(5):
            p.vertical(-1.28+.64*i,s*1.48,2.93,3.28,.014,sunny,n=3)
        for i in (-1,0,1):
            p.vertical(s*1.28,.74*i,2.93,3.28,.014,sunny,n=3)
        p.tube((-1.2+.12*s,-1.5,.35),(-1.12+.12*s,-1.42,2.9),.015,steel,n=3)        # the ladder on the southern leg
    for i in range(11):
        t = (i+.5)/11
        p.tube((-1.32+.08*t,-1.5+.08*t,.35+2.55*t),(-1.08+.08*t,-1.5+.08*t,.35+2.55*t),.011,steel,n=3)
    q = Kadr(p,0,0,2.938,turn)
    lathe(q,0,0,[(0,.66),(.1,.66),(.1,.52),(.21,.52)],steel,16)
    q.block(-.34,0,.262,2.42,1.2,.1,steel)
    q.block(-.62,0,.87,1.48,1.06,1.12,girder)
    q.block(-.62,0,.41,1.52,1.1,.12,wine)
    frieze(q,-.62,0,[(1.43,1.66,1.24),(1.5,1.66,1.24),(1.73,1.5,.34)],slate)
    q.block(-1.53,0,.64,.34,.98,.66,steel)
    for s in (-1,1):
        for i,x in enumerate((-1.1,-.62,-.14)):
            q.block(x,s*.534,1.02,.29,.03,.4,white)
            q.block(x,s*.546,1.02,.235,.03,.34,(amber,'honey','curtain')[i])
    # The driver sits in front, beside the foot of the neck.
    q.block(.46,-.36,.74,.62,.44,.86,girder)
    q.block(.46,-.36,.9,.66,.47,.38,'honey')
    for x in (.14,.46,.78):
        for y in (-.59,-.13):
            q.block(x,y,.9,.035,.035,.42,white)
    q.block(.46,-.36,1.18,.76,.56,.06,slate)
    # The trestle on the roof holds the neck by two rods from the back of the beak.
    top = (-.24,3.42)
    for s in (-1,1):
        q.tube((.06,s*.45,1.4),(top[0],s*.13,top[1]),.05,girder,.036,n=5)
        q.tube((-1.24,s*.45,1.4),(top[0],s*.13,top[1]),.045,girder,.034,n=5)
        q.tube((-.045,s*.35,2.05),(-.92,s*.35,2.05),.022,girder,n=4)
    for x,z in ((-.045,2.05),(-.92,2.05)):
        q.tube((x,-.35,z),(x,.35,z),.022,girder,n=4)
    q.tube((top[0],-.2,top[1]+.02),(top[0],.2,top[1]+.02),.1,steel,n=8)
    foot,reach = (.6,.42),6.15
    way = cos(lift),sin(lift)
    def neck(t,off=0.):
        return foot[0]+way[0]*reach*t-way[1]*off,foot[1]+way[1]*reach*t+way[0]*off
    lattice(q,[(*neck(0),.32,.1),(*neck(1/3),.27,.29),(*neck(2/3),.2,.23),(*neck(1.),.12,.1)],16,girder)
    q.tube((-.045,0,2.05),(neck(.2,.24)[0],0,neck(.2,.24)[1]),.05,steel,n=6)
    q.tube((neck(.2,.24)[0],-.24,neck(.2,.24)[1]),(neck(.2,.24)[0],.24,neck(.2,.24)[1]),.03,steel,n=5)
    x,z = neck(1.)
    q.tube((x,-.17,z),(x,.17,z),.12,steel,n=9)
    tip,brow,nape = (x+2.05,z-.24),(x+.16,z+.62),(x-.98,z+.44)
    for s in (-1,1):
        a,c,e,g = (x,s*.13,z),(tip[0],s*.05,tip[1]),(brow[0],s*.1,brow[1]),(nape[0],s*.11,nape[1])
        for i,j in ((a,c),(e,c),(a,g),(e,g)):
            q.tube(i,j,.034,girder,n=4)
        q.tube(a,e,.024,girder,n=4)
        for t,h in ((.3,.3),(.3,.62),(.62,.62)):
            low,high = Vector(a).lerp(Vector(c),t),Vector(e).lerp(Vector(c),h)
            q.tube(low,high,.017,girder,n=3)
        q.tube(g,(top[0],s*.13,top[1]),.017,steel,n=4)
    q.tube((nape[0],-.13,nape[1]),(nape[0],.13,nape[1]),.05,steel,n=6)
    q.tube((tip[0],-.08,tip[1]),(tip[0],.08,tip[1]),.1,steel,n=8)
    low = haul-2.96
    for s in (-1,1):
        q.tube((tip[0]+.08,s*.035,tip[1]),(tip[0]+.08,s*.035,low+.2),.009,tar,n=3)
    q.tube((brow[0],0,brow[1]),(top[0],0,top[1]+.1),.009,tar,n=3)
    q.block(tip[0]+.08,0,low+.14,.13,.15,.2,sunny)
    wire(q,[(tip[0]+.08,0,low+.05),(tip[0]+.08,0,low-.06),(tip[0]+.14,0,low-.12),(tip[0]+.19,0,low-.05)],.02,iron,4)
    # Coloured bulbs follow the outline, with red lights on the highest points.
    for i in range(1,11):
        x,z = neck(i/11.,.33-.16*i/11.)
        for s in (-1,1):
            bulb(q,x,s*(.29-.016*i),z,.034,neon_m)
    for t in (.25,.55,.85):
        for s in (-1,1):
            bulb(q,.06+(top[0]-.06)*t,s*(.5-.32*t),1.4+(top[1]-1.4)*t,.034,neon_m)
        x,z = nape[0]+(brow[0]-nape[0])*t,nape[1]+(brow[1]-nape[1])*t
        bulb(q,x,-.15,z+.03,.034,neon_m)
        x,z = brow[0]+(tip[0]-brow[0])*t,brow[1]+(tip[1]-brow[1])*t
        bulb(q,x,-.13+.05*t,z+.03,.034,neon_m)
    for i in range(7):
        for s in (-1,1):
            bulb(p,-1.2+.4*i,s*1.54,2.95,.034,neon_m)
    for x,z in ((tip[0],tip[1]+.14),(brow[0],brow[1]+.09)):
        bulb(q,x,0,z,.05,scarlet)
    place(b,'Dźwigozaury • żuraw portowy')
    beam('Dźwigozaury',(u+2.1,island-5.25,walk+.25),(u+.4,island-2.85,3.6),110,.7,tone)
    beam('Dźwigozaury',(u+.9,island-5.4,3.6),(u+2.1*cos(turn),island-2.85+2.1*sin(turn),7.4),150,.8,tone)


def pontoon(u,length,light=True):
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
    streetlight(u,island+length-.396,dock,1.153,power=light)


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


moorings = ((-23.36,8.973,-.091),(3.942,7.192,-.116))


def marina():
    group('17  •  Marina')
    for u,length,turn in moorings:
        pontoon(u,length)
        b = city_parts()
        for j,side in enumerate((-1,1)):
            x = u+side*1.527
            d = island+length-2.736
            a = -.5*pi+turn
            scale = .891+.117*j+.073*sin(u)
            paint = 'bottle' if side<0 else scarlet if u<-20 else navy
            launch(x,d,a,scale,paint,sailing=side>0 if u<-13 else side<0)
            for sign in (-1,1):
                p,q = rotate(x,d,a,1.311*sign*scale,-side*.324*scale)
                stay(b,(p,q,river+.497*scale),(u+side*.467,d-sign*1.613,dock+.04),
                     .016,timber,.104)
        place(b,'Łasztownia • Cumy')


# The lawn with the deck chairs, the path that crosses it on the way to the pontoon, and the green in the south-east.
lane = curve([(-26.6,47.),(-25.2,36.),(-22.3,27.),(-20.9,18.5),(-22.,9.5),(-23.3,4.4)],7)
lawn = curve([(-33.6,10.4),(-28.6,8.6),(-24.6,8.9),(-23.1,12.6),(-22.3,18.4),(-24.2,24.),(-28.8,26.2),(-33.8,24.6),(-35.6,17.6)],7,True)
terrace_lawn = curve([(-20.6,9.),(-16.8,8.2),(-13.6,9.6),(-13.2,15.),(-14.4,21.6),(-18.,25.4),(-20.7,24.2),(-19.1,18.4),(-19.6,13.)],7,True)
common = curve([(-11.4,17.2),(-4.,15.6),(5.,14.4),(16.,13.6),(20.,26.),(16.,50.),(-4.,52.),(-15.6,49.),(-18.4,38.),(-16.2,28.)],8,True)

stroll = curve([(-7.7,10.6),(-8.7,14.6),(-9.9,19.4),(-9.4,24.4),(-7.7,29.4),(-6.4,36.),(-6.,44.)],7)

mown_places = ((-29.2,17.5,5.2,7.1),(-3.6,20.4,4.9,3.1),(-12.5,26.4,2.5,4.),(-3.4,29.6,3.4,3.6))


def island_ground():
    """Granite flags along the river, setts and crane rails behind them, lawns farther inland."""
    b = city_parts()
    r = Random(263)
    for j in range(15):
        for i in range(98):
            u = (i-61)*.471+.234*(j%2)
            v = island-j*.311
            m = r.choice(('c8b6a1','baaa98','cebc9e','b8a999','b5a38d'))
            if j in (5,14):
                m = stone
            panel(b,[(u,v-.291,walk+.021),(u+.451,v-.291,walk+.021),
                     (u+.451,v,walk+.021),(u,v,walk+.021)],m)
    for q,end in ((1.5,-26.4),(4.2,-26.4),(6.6,-27.),(6.92,-27.)):
        # The rail lies in a dark groove between the setts.
        patch(b,[(-60.,q-.07),(end,q-.07),(end,q+.07),(-60.,q+.07)],tar,.02)
        patch(b,[(-60.,q-.03),(end,q-.03),(end,q+.012),(-60.,q+.012)],zinc,.0245)
    # Bands of pale granite divide the square into large fields.
    for q in (9.4,13.8,18.2,22.6,27.,31.4,35.8,40.2):
        patch(b,[(-60.,q-.12),(31.,q-.12),(31.,q+.12),(-60.,q+.12)],'cdbfa9',.0045)
    for i in range(16):
        u = -57.6+5.4*i
        patch(b,[(u-.12,5.05),(u+.12,5.05),(u+.12,50.),(u-.12,50.)],'cdbfa9',.0085)
    patch(b,around(-4.4,8.3,4.6,3.05,48),pebble,.0125)
    patch(b,around(-10.3,13.2,2.4,1.75,36,.08,4),pebble,.0165)
    patch(b,around(-16.5,22.7,4.5,2.4,42,.07,5),pebble,.0285)
    ribbon(b,lane,1.92,light,.0205)
    ribbon(b,lane,1.6,paving,.0245)
    ribbon(b,stroll,1.5,light,.0325)
    ribbon(b,stroll,1.24,paving,.0365)
    for shape,edge,lift in ((lawn,.12,.0165),(terrace_lawn,.1,.0125),(common,.14,.0165)):
        us,qs = [p[0] for p in shape],[p[1] for p in shape]
        mu,mq = sum(us)/len(us),sum(qs)/len(qs)
        w,h = max(us)-min(us),max(qs)-min(qs)
        patch(b,[(mu+(u-mu)*(1.+2.*edge/w),mq+(q-mq)*(1.+2.*edge/h)) for u,q in shape],'dccbb0',lift)
        patch(b,shape,turf if shape is not terrace_lawn else mown,lift+.004+.008*(shape is terrace_lawn))
    # The middle of each lawn is mown, the grass stays long along the edges.
    for i,(u,q,a,c) in enumerate(mown_places):
        patch(b,around(u,q,a,c,60,.08,40+i),mown,.0245)
    place(b,'Ground cover • Łasztownia')


def harbor_rail():
    """The railing begins where the crane quay ends."""
    b = city_parts()
    gaps = [u for u,_,_ in moorings]
    for i in range(-22,14):
        x = i*1.143
        if min(abs(x-u) for u in gaps)<1.173:
            continue
        y = island-.191
        b.vertical(x-.5715,y,0,.471,.024,iron,n=6)
        for z in (.189,.424):
            b.tube((x-.5715,y,z),(x+.5715,y,z),.024,iron,n=5)
        if i==13 or min(abs(x+1.143-u) for u in gaps)<1.173:
            b.vertical(x+.5715,y,0,.471,.027,iron,n=6)
    place(b,'Łasztownia • Reling',z=walk)


def quay_edge():
    """Bollards below the cranes, lamps and benches on the promenade."""
    b = city_parts()
    for i in range(13):
        u = -53.6+2.21*i
        lathe(b,u,island-.62,[(walk+.02,.19),(walk+.08,.18),(walk+.18,.105),(walk+.29,.15),(walk+.33,.11)],iron,8)
    place(b,'Łasztownia • Polery')
    for i,u in enumerate((-25.3,-19.4,-15.1,-10.6,.6,8.4)):
        streetlight(u,island-1.287,walk,1.781,triple=True,power=u<4.)
    for u in (-25.9,-17.9,-16.4,-12.7,-9.3,-1.4,1.7):
        bench(u,island-1.021,walk,pi,1.146)


def deck_chair(b,u,q,a,stripe,guest=False,r=crowd):
    """Striped cloth on a folding frame. It faces the river, so the viewer looks over its back."""
    f = Kadr(b,u,island-q,walk+.024,a,.56)
    for s in (-1,1):
        y = .27*s
        f.tube((.62,y,.02),(-.52,y,.92),.02,timber,n=4)
        f.tube((-.5,y,.02),(.42,y,.46),.02,timber,n=4)
    for y,w,m in ((-.17,.18,stripe),(0,.16,canvas),(.17,.18,stripe)):
        path = ((.45,.43),(.1,.24),(-.2,.36),(-.5,.88))
        for (x,z),(s,t) in zip(path,path[1:]):
            f.face([(x,y-w*.5,z),(x,y+w*.5,z),(s,y+w*.5,t),(s,y-w*.5,t)],m)
    if guest:
        person(f,-.13,0,.35,0,'lies',1.12,r=r)


def rug(b,u,q,a,m,n,r=crowd):
    """A blanket on the grass and those who share it."""
    f = Kadr(b,u,island-q,walk+.022,a)
    f.block(0,0,.012,.9,.72,.02,m)
    f.block(0,0,.0235,.9,.14,.006,canvas)
    for i in range(n):
        t = 2*pi*i/n+r.uniform(-.3,.3)
        person(f,.27*cos(t),.23*sin(t),.05,t+r.uniform(-.4,.4),r.choice(('sits','lies','sits')),r=r)
    if n>1:
        f.block(.02,.02,.075,.12,.08,.09,timber)


def chair(f,x,y,a):
    g = Kadr(f,x,y,0,a)
    g.block(0,0,.185,.17,.17,.018,timber)
    g.block(-.08,0,.29,.015,.17,.17,timber)
    for s in (-1,1):
        g.tube((.07,s*.07,0),(-.08,s*.07,.2),.01,iron,n=3)
        g.tube((-.09,s*.07,0),(.07,s*.07,.19),.01,iron,n=3)


def table(b,u,q,colour,a,guests=3,r=crowd):
    """A café table below a parasol in two colours."""
    f = Kadr(b,u,island-q,walk+.024,a,1.34)
    f.vertical(0,0,0,.98,.017,timber,n=5)
    f.vertical(0,0,.29,.315,.27,decking,n=10)
    for i in range(4):
        t = i*pi/2+.4
        chair(f,.41*cos(t),.41*sin(t),t+pi)
        if i<guests:
            person(f,.41*cos(t),.41*sin(t),.195,t+pi,'sits',r.uniform(.37,.42),r=r)
    for x,y,m in ((.1,.05,sunny),(-.09,.08,white),(.02,-.12,sky)):
        f.vertical(x,y,.315,.385,.022,m,n=5)
    n = 10
    for i in range(n):
        t,s = 2*pi*i/n,2*pi*(i+1)/n
        p,c = [(.6*cos(k),.6*sin(k)) for k in (t,s)]
        m = colour if i%2 else canvas
        f.face([(*p,.83),(*c,.83),(0,0,1.02)],m)
        f.face([(*p,.77),(*c,.77),(*c,.83),(*p,.83)],m)
    bulb(f,0,0,1.04,.022,gold)


def cycle(b,u,q,a,paint,lean=.12,rider=None,r=crowd):
    """A bicycle on its stand, or on its way."""
    f = Kadr(b,u,island-q,walk+.024,a,.31)
    def at(x,y,z):
        return x,y+lean*z,z
    for c in (-.53,.53):
        for i in range(9):
            t,s = 2*pi*i/9,2*pi*(i+1)/9
            f.tube(at(c+.33*cos(t),0,.35+.33*sin(t)),at(c+.33*cos(s),0,.35+.33*sin(s)),.026,tar,n=3)
        for t in (.3,1.35,2.4):
            f.tube(at(c-.31*cos(t),0,.35-.31*sin(t)),at(c+.31*cos(t),0,.35+.31*sin(t)),.008,zinc,n=3)
    for p,c in (((-.53,0,.35),(-.06,0,.3)),((-.06,0,.3),(-.2,0,.9)),((-.06,0,.3),(.36,0,.8)),((-.16,0,.72),(.35,0,.86)),((-.53,0,.35),(-.15,0,.72)),((.53,0,.35),(.32,0,1.06))):
        f.tube(at(*p),at(*c),.026,paint,n=4)
    f.tube(at(.26,-.28,1.09),at(.26,.28,1.09),.022,iron,n=4)
    f.block(*at(-.22,0,.95),.28,.16,.07,tar)
    if rider:
        g = Kadr(f,-.2,0,.98,0.,1.72)
        for s in (-1,1):
            g.tube((0,s*.055,.02),(.21,s*.06,-.05-.06*s),.052,'27303f',.042,n=4)
            g.tube((.21,s*.06,-.04-.06*s),(.1,s*.055,-.31-.06*s),.04,'27303f',.03,n=4)
            g.tube((.06,s*.11,.36),(.27,s*.15,.08),.03,rider,.023,n=3)
        lathe(g,.02,0,[(0.,.07),(.18,.066),(.35,.075),(.415,.03)],rider,5,stretch=1.5)
        lathe(g,.07,0,[(.4,.03),(.47,.053),(.54,.041)],r.choice(skins),5)
        lathe(g,.05,0,[(.455,.055),(.53,.058),(.58,.026)],r.choice(hairs),5)


def dog(b,u,q,a,m='7a5434'):
    f = Kadr(b,u,island-q,walk+.024,a,.27)
    f.tube((-.36,0,.46),(.3,0,.5),.13,m,.15,n=6)
    f.tube((.3,0,.56),(.48,0,.8),.1,m,.09,n=5)
    f.tube((.44,0,.82),(.74,0,.74),.1,m,.045,n=5)
    f.tube((-.36,0,.5),(-.62,0,.78),.035,m,.02,n=4)
    for x in (-.3,.26):
        for s in (-1,1):
            f.tube((x,s*.08,0),(x,s*.08,.45),.035,m,.05,n=4)


sea_glass = 'Butelki'
surface(sea_glass,'3f7d5a',.23,.2,glow=.12)


def container(f,x,y,z,a,w,m,front=True):
    """A sea container with corrugated sides. The long side towards -y is open as a bar."""
    g = Kadr(f,x,y,z,a)
    l,h = .82,.86
    g.block(0,0,h*.5,w,l,h,m)
    n = round(w/.13)
    for i in range(n):
        u = w*((i+.5)/n-.5)
        for s in (-1,1):
            if s>0 or not front or abs(u)>.36*w:
                g.block(u,s*(l*.5+.012),h*.5,.05,.024,h-.12,m)
    for s in (-1,1):
        for i in range(5):
            g.block(s*(w*.5+.012),l*((i+.5)/5-.5),h*.5,.024,.07,h-.12,m)
        for t in (-1,1):
            for k in (.03,h-.03):
                g.block(s*w*.5,t*l*.5,k,.09,.09,.075,steel)
    if front:
        g.block(0,-l*.5-.006,.52,.68*w,.02,.46,'honey')
        g.block(0,-l*.5-.1,.27,.72*w,.2,.035,decking)
        # Shelves with bottles behind the bar, and somebody who serves.
        for z in (.47,.62):
            g.block(0,-l*.5-.03,z,.64*w,.045,.014,timber)
            for i in range(13):
                if (5*i+int(20*z))%7:
                    g.vertical(.6*w*(i/12-.5),-l*.5-.03,z+.007,z+.1,.017,(sunny,sea_glass,wine,mint,orange)[(i+int(10*z))%5],n=4)
        person(g,.14*w,-l*.5-.12,.02,-pi/2,h=.56,coat='f6f1e4')
        # The flap stands open above the counter, held by two stays.
        rows = [(-l*.5-.02,.78),(-l*.5-.42,.93)]
        k = 8
        for i in range(k):
            s,t = .36*w*(2*i/k-1),.36*w*(2*(i+1)/k-1)
            g.face([(s,rows[1][0],rows[1][1]),(t,rows[1][0],rows[1][1]),(t,*rows[0]),(s,*rows[0])],canvas if i%2 else m)
    return g


def container_bar():
    """Three containers with a terrace on top, the summer bar on the lawn."""
    b = city_parts()
    f = Kadr(b,-15.7,island-15.2,walk+.02,.35)
    f.block(-.1,-1.05,.03,5.6,2.5,.09,decking)
    container(f,-1.2,.55,.05,0,2.7,navy)
    container(f,1.35,.45,.05,-.12,2.1,orange)
    container(f,-1.05,.5,.925,.03,2.4,mint,False)
    g = Kadr(f,1.35,.45,.925,-.12)
    g.block(0,0,.02,2.16,.88,.05,decking)
    for p,c in (((-1.05,-.42),(1.05,-.42)),((1.05,-.42),(1.05,.42)),((1.05,.42),(-1.05,.42))):
        for z in (.19,.34):
            g.tube((*p,z),(*c,z),.012,white,n=3)
        for i in range(4+(p==(1.05,.42))):
            t = i/4
            g.vertical(p[0]+(c[0]-p[0])*t,p[1]+(c[1]-p[1])*t,.04,.35,.013,white,n=3)
    for x,y,a in ((-.62,-.2,-1.2),(-.3,.12,2.),(.55,-.2,-1.7),(.8,.1,-2.4)):
        person(g,x,y,.045,a)
    for i in range(4):
        # Windows of the upper container.
        f.block(-1.95+.6*i,.5-.427,1.42,.38,.02,.34,'honey' if i%2 else amber)
    for x,y in ((-2.75,-2.2),(2.55,-2.2),(-2.75,.95),(2.55,1.05)):
        f.vertical(x,y,.05,1.95,.024,timber,n=5)
    for p,c in (((-2.75,-2.2,1.93),(2.55,-2.2,1.93)),((-2.75,-2.2,1.93),(-2.2,.3,1.83)),((2.55,-2.2,1.93),(2.3,.4,1.75))):
        garland(f,p,c,11 if p[0]<c[0]-3 else 6,.2)
    for x,y,a,n in ((-1.75,-1.35,.4,2),(.25,-1.5,1.2,2),(1.95,-1.3,2.1,3)):
        t = Kadr(f,x,y,.075,a)
        t.vertical(0,0,0,.4,.028,iron,n=5)
        t.vertical(0,0,.4,.425,.17,white,n=8)
        for i in range(n):
            k = 2*pi*i/n+a
            person(t,.33*cos(k),.33*sin(k),0.,k+pi)
    for x in (-1.5,-.8,1.1):
        person(f,x,-.25,.075,pi/2+crowd.uniform(-.3,.3))
    place(b,'Łasztownia • Bar w kontenerach')
    beam('Bar',(-15.3,island-17.6,2.1),(-15.7,island-15.3,.1),16,.9,'ffc070')


def food_truck(b,u,q,a,paint,trim):
    """A van with an open hatch on the side that looks at the viewer."""
    f = Kadr(b,u,island-q,walk+.024,a,.95)
    for x in (-.62,.72):
        for s in (-1,1):
            f.tube((x,s*.36,.15),(x,s*.44,.15),.15,tar,n=9)
            f.tube((x,s*.44,.15),(x,s*.448,.15),.07,zinc,n=7)
    f.block(-.16,0,.63,1.75,.86,.92,paint)
    f.block(-.16,0,.24,1.8,.9,.12,trim)
    f.block(-.16,0,1.11,1.66,.78,.05,white)
    rings(f,[[(x,y,z) for x,y in ((.71,-.41),(e,-.38),(e,.38),(.71,.41))] for z,e in ((.2,1.3),(.55,1.27),(.95,.98))],paint)
    f.face([(1.278,-.33,.57),(1.278,.33,.57),(1.015,.31,.9),(1.015,-.31,.9)],glass)
    f.block(-.2,-.436,.75,1.1,.02,.42,'honey')
    f.block(-.2,-.52,.52,1.16,.17,.03,zinc)
    for i in range(6):
        s,t = -.78+1.16*i/6,-.78+1.16*(i+1)/6
        f.face([(s,-.86,1.08),(t,-.86,1.08),(t,-.44,1.),(s,-.44,1.)],trim if i%2 else canvas)
    for i in range(5):
        bulb(f,-.7+.25*i,-.86,1.05,.026)
    person(f,-.35,-.2,.3,-pi/2,coat='f6f1e4')


def ferris_wheel(u,q,a,radius=2.72,hub=3.5,n=16):
    """The big wheel beside the river: two rims, sixteen gondolas, bulbs all round."""
    b = city_parts()
    f = Kadr(b,u,island-q,walk+.02,a)
    f.block(0,0,.07,5.6,2.6,.14,decking)
    f.block(0,-1.34,.05,1.3,.24,.1,stone)
    def at(r,y,k,m=n):
        return r*cos(2*pi*k/m),y,hub+r*sin(2*pi*k/m)
    for y in (-.2,.2):
        for r in (radius,.9*radius):
            for k in range(32):
                f.tube(at(r,y,k,32),at(r,y,k+1,32),.027,white,n=3)
        for k in range(n):
            f.tube(at(.16,1.5*y,k),at(radius,y,k),.012,white,n=3)
            f.tube(at(.9*radius,y,k),at(radius,y,k+.5),.012,white,n=3)
    colours = (scarlet,sunny,sky,mint)
    for k in range(n):
        f.tube(at(radius,-.2,k),at(radius,.2,k),.02,white,n=4)
        x,_,z = at(radius,0,k)
        g = Kadr(f,x,0,z,0.,1.24)
        lathe(g,0,0,[(-.47,.1),(-.44,.155),(-.29,.17),(-.285,.15)],colours[k%4],7)
        lathe(g,0,0,[(-.115,.185),(-.05,.12),(-.02,.03)],white if k%2 else colours[k%4],7)
        for s in (-1,1):
            g.tube((0,s*.13,-.3),(0,s*.13,-.1),.012,iron,n=3)
        if k%3!=1:
            lathe(g,.03,0,[(-.3,.055),(-.2,.06),(-.19,.03),(-.125,.034)],crowd.choice(shirts),5)
    for k in range(48):
        bulb(f,*at(radius+.035,-.225,k,48),.03,(opal,opal,'honey')[k%3])
    for k in range(n):
        for t in (.36,.6,.8):
            x,_,z = at(radius*t,0,k)
            bulb(f,x,-.2-.1*(1.-t),z,.024,opal)
    for s in (-1,1):
        for t in (-1,1):
            f.tube((t*1.72,s*.86,.12),(t*.05,s*.42,hub),.075,white,.055,n=6)
        f.tube((-.86,s*.64,1.83),(.86,s*.64,1.83),.03,white,n=5)
    f.tube((0,-.52,hub),(0,.52,hub),.1,steel,n=9)
    f.tube((0,-.54,hub),(0,-.52,hub),.2,gold,n=12)
    # Ticket office and the queue.
    f.block(2.1,-.75,.54,.62,.56,.8,scarlet)
    f.block(2.1,-1.04,.66,.4,.02,.3,'honey')
    frieze(f,2.1,-.75,[(.94,.8,.74),(1.,.8,.74),(1.24,.08,.08)],canvas)
    for s in (-1,1):
        for z in (.3,.46):
            f.tube((s*.62,-1.26,z),(s*2.7,-1.26,z),.012,white,n=3)
        for i in range(5):
            f.vertical(s*(.62+.52*i),-1.26,.13,.47,.014,white,n=3)
    place(b,'Łasztownia • Koło widokowe')
    c,s = cos(a),sin(a)
    beam('Koło widokowe',(u+2.6*s,island-q-2.6*c,1.2),(u,island-q,walk+hub),44,1.2,'ffc27a')


tiles = city_pantiles('Dachówka • holenderka','cf6236','8f3a22',rib=.19,course=.13)


def slaughterhouse():
    """The old slaughterhouse beside the cranes, a house of culture today: brick, round-headed windows, clay tiles."""
    b = city_parts()
    w,d,h,top = 13.4,4.7,1.92,3.36
    f = -.5*d
    b.block(0,0,.5*h-.08,w,d,h+.16,clay)
    b.block(0,0,.16,w+.1,d+.1,.36,stone)
    for z,k,m in ((.36,.167,light),(1.665,.084,rose),(1.84,.231,light)):
        b.block(0,0,z,w+k,d+k,.07,m)
    n = 9
    for i in range(n+1):
        x = w*(i/n-.5)*.985
        if abs(x)>1.1:
            b.block(x,f-.035,1.,.17,.15,1.6,clay)
    for i in range(n):
        x = w*((i+.5)/n-.5)*.985
        if abs(x)<.9:
            continue
        for s in (-.33,.33):
            arcade(b,x+s,f-.006,.56,.4,.92,.2,('honey',amber,'honey','curtain')[(3*i+int(s>0))%4],band=.07,bars=2,trim=light,n=6)
    # Middle bay with a stepped gable and the gate.
    b.block(0,f-.12,1.36,2.3,.36,2.76,clay)
    polygon(b,[(-1.2,2.7),(1.2,2.7),(1.2,2.98),(.86,2.98),(.86,3.3),(.5,3.3),(.5,3.62),(-.5,3.62),(-.5,3.3),(-.86,3.3),(-.86,2.98),(-1.2,2.98)],f-.29,.34,clay)
    for x,z,l in ((-1.03,3.,.4),(1.03,3.,.4),(-.68,3.32,.42),(.68,3.32,.42),(0,3.65,1.08)):
        b.block(x,f-.12,z,l,.42,.07,light)
    b.block(0,f-.31,1.82,2.36,.08,.08,light)
    arcade(b,0,f-.305,.0,1.02,1.42,.42,timber,band=.11,bars=2,trim=light,n=9)
    for s in (-1,1):
        arcade(b,s*.87,f-.305,.62,.28,.86,.14,'honey',band=.06,bars=1,trim=light,n=5)
        arcade(b,s*.42,f-.305,2.02,.3,.6,.15,'honey',band=.06,bars=1,trim=light,n=5)
    disc(b,0,f-.33,3.06,.23,light,.06,14)
    disc(b,0,f-.345,3.06,.165,'honey',.03,14)
    # Two slopes of clay tiles between stepped end walls, louvred lanterns on the ridge.
    z0 = h+.02
    for s in (-1,1):
        q = [(-.5*w+.12,s*(.5*d+.2),z0-.06),(.5*w-.12,s*(.5*d+.2),z0-.06),(.5*w-.12,0,top),(-.5*w+.12,0,top)]
        panel(b,q if s<0 else q[::-1],tiles)
        b.tube((-.5*w,s*(.5*d+.21),z0-.07),(.5*w,s*(.5*d+.21),z0-.07),.045,zinc,n=5)
        e = .5*w-.02
        polygonal = [(e*s-.13,-.5*d-.1,h-.1),(e*s+.13,-.5*d-.1,h-.1),(e*s+.13,.5*d+.1,h-.1),(e*s-.13,.5*d+.1,h-.1)]
        rings(b,[polygonal,[(x,y,h+.22) for x,y,_ in polygonal]],clay)
        ridge = [(e*s-.13,-.16,top+.2),(e*s+.13,-.16,top+.2),(e*s+.13,.16,top+.2),(e*s-.13,.16,top+.2)]
        rings(b,[[(x,y,h+.22) for x,y,_ in polygonal],ridge],clay)
        b.block(e*s,0,top+.22,.34,.42,.06,light)
    b.tube((-.5*w+.1,0,top+.02),(.5*w-.1,0,top+.02),.06,tile,n=6)
    for x in (-4.1,4.1):
        b.block(x,0,top+.12,.9,.6,.44,timber)
        for z in (.02,.14,.26):
            b.block(x,0,top+z,.95,.66,.035,cream)
        frieze(b,x,0,[(top+.33,1.1,.84),(top+.38,1.1,.84),(top+.62,.9,.05)],tile)
    for x,y in ((-2.2,.75),(5.4,.8)):
        b.block(x,y,top+.05,.42,.42,1.1,clay)
        b.block(x,y,top+.62,.52,.52,.08,light)
        b.vertical(x,y,top+.62,top+.84,.1,tile,.08,n=7)
    for i in range(6):
        # Skylights in the slope that the viewer sees.
        x = (-5.3,-3.4,-1.75,1.75,3.4,5.3)[i]
        y,z = f*.52,z0+(top-z0)*.46
        t = (top-z0+.06)/(.5*d+.2)
        p = [(x+i_*.24,y+j*.34,z+j*.34*t+.035) for i_,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        rings(b,[[(u,v,k-.05) for u,v,k in p],p],zinc)
        panel(b,[(x+i_*.19,y+j*.28,z+j*.28*t+.045) for i_,j in ((-1,-1),(1,-1),(1,1),(-1,1))],'honey' if i%3==1 else glass)
    place(b,'Łasztownia • Stara Rzeźnia',-45.,island-24.4,walk)
    beam('Stara Rzeźnia',(-41.8,island-31.4,.4),(-43.,island-26.8,1.3),46,1.4,'ffb970')
    beam('Stara Rzeźnia',(-37.2,island-30.,.4),(-39.4,island-26.8,1.2),30,1.,'ffb970')



# --- Green ------------------------------------------------------------------------------------
near_leaves = {
    'linden': ('4a6326','68812f','8a9f3b','aeb949','d6d36c'),
    'poplar': ('466330','64843c','88a54c','abbf60','d2da8b'),
    'willow': ('647a35','879b44','a9b655','c7ca6c','e5e19a'),
    'maple': ('5b722b','7f9233','a5ac3a','c9be45','e8d673'),
    'bloom': ('5f7636','8b9b4e','f3c6bd','fbe3d8','fff6ec')}
for pigments in near_leaves.values():
    for tint in pigments:
        foliage('Odra '+tint,tint)


def bough(c,r,p,w,h,kind,many,core=1,size=1.,middle=None):
    """One bough of a near tree: a small core and many single leaves, light on top and darker below."""
    tones = ['Odra '+t for t in near_leaves[kind]]
    for i in range(22):
        # Larger leaves in the shade inside keep the sky from showing through.
        a,z = 2.399*i+r.uniform(-.4,.4),r.uniform(-.8,.75)
        t = sqrt(1.-z*z)
        way = Vector((t*cos(a),t*sin(a),z))
        q = p+Vector((way.x*w,way.y*w,way.z*h))*r.uniform(.12,.62)
        side = Vector((-sin(a),cos(a),r.uniform(-.5,.5)))*w*r.uniform(.22,.33)
        tip = (way.cross(side).normalized()+way*r.uniform(-.4,.4))*w*r.uniform(.4,.62)
        panel(c,[q-tip*.5,q-side*.5,q+tip*.5,q+side*.5],tones[max(0,core-(i%3==0)+(i%5==0))])
    for i in range(many):
        z = 1.-2.*(i+.5)/many
        a = 2.399*i+r.uniform(-.4,.4)
        t = sqrt(1.-z*z)
        way = Vector((t*cos(a),t*sin(a),z))
        if way.y>.66 and z<.45 or middle is not None and (p-middle).dot(way)<-.55*(p-middle).length:
            continue                                        # behind the bough, or inside the crown
        q = p+Vector((way.x*w,way.y*w,way.z*h))*r.uniform(.78,1.13)
        across = Vector((-sin(a),cos(a),0.))
        tip = way*r.uniform(.2,.8)+across*r.uniform(-.9,.9)+up*r.uniform(-.7,.25)
        tip = tip.normalized()*size*r.uniform(.105,.17)
        side = tip.cross(way+up*.3).normalized()*size*r.uniform(.034,.052)
        k = 1.75+1.5*z+r.uniform(-1.15,1.15)
        panel(c,[q,q+tip*.45-side,q+tip,q+tip*.45+side],tones[max(0,min(4,round(k)))])


def near_tree(u,q,h,kind='linden',wide=1.,foot=.29,puffs=12,many=118,size=1.):
    """A tree close to the viewer, with single leaves that catch the light."""
    if outside(u,island-q,.5*h):
        return
    b,c = city_parts(),city_parts()
    r = Random(round(311*u+173*q+911*h))
    fork = Vector((r.uniform(-.03,.03)*h,r.uniform(-.02,.02)*h,foot*h))
    b.tube((0,0,-.05),fork,.031*h,bark,.022*h,n=7)
    rx,rz = .275*wide*h,.5*(1.-foot)*h
    middle = Vector((fork.x,fork.y,h-rz))
    b.tube(fork,middle+up*rz*.4,.02*h,bark,.007*h,n=5)
    for i in range(puffs):
        f = (i+.5)/puffs
        z = -.84+1.7*f
        t = sqrt(max(0.,1.-z*z*.94))
        a = 2.399*i+r.uniform(-.35,.35)
        p = middle+Vector((.68*rx*t*cos(a),.68*rx*t*sin(a),.74*rz*z))
        w = rx*r.uniform(.45,.6)
        b.tube(fork.lerp(middle,.55*f),p,.011*h,bark,.004*h,n=4)
        bough(c,r,p,w,w*r.uniform(.8,.98)*(1. if wide>.6 else 1.5),kind,many,1 if f<.7 else 2,size,middle)
    place(b,'Łasztownia • Pień',u,island-q,walk+.02)
    ob = place(c,'Linden canopy • Łasztownia',u,island-q,walk+.02)
    ob['breeze'] = .36


def near_willow(u,q,h):
    """A willow whose long shoots hang down almost to the grass."""
    if outside(u,island-q,.5*h):
        return
    b,c = city_parts(),city_parts()
    r = Random(round(97*u+13*q))
    tones = ['Odra '+t for t in near_leaves['willow']]
    fork = Vector((.04*h,0,.33*h))
    b.tube((-.03*h,0,-.05),fork,.05*h,bark,.034*h,n=8)
    for i in range(9):
        a = 2*pi*i/8+r.uniform(-.2,.2)
        s = .24 if i<8 else 0.
        end = Vector((s*h*cos(a),s*h*sin(a),h*(r.uniform(.68,.78) if i<8 else .84)))
        b.tube(fork,end,.02*h,bark,.007*h,n=5)
        bough(c,r,end,.17*h,.14*h,'willow',84,1)
    for i in range(300):
        a = 2.399*i+r.uniform(-.2,.2)
        s = sqrt(.12+.88*(i+.5)/300.)
        x,y = .42*h*s*cos(a),.42*h*s*sin(a)
        if y>.16*h and i%2:
            continue
        top = h*(1.-.42*s*s)+r.uniform(-.06,.04)
        low = max(.09*h,top-h*r.uniform(.34,.66)*(.45+.6*s))
        n = max(3,int((top-low)/.13))
        lean = Vector((cos(a),sin(a),0.))*.022
        for j in range(n):
            p = Vector((x,y,top-(top-low)*j/n))+lean*(j-.045*j*j)
            way = Vector((.55*cos(a+2.4*j),.55*sin(a+2.4*j),-1.5)).normalized()*r.uniform(.15,.21)
            side = Vector((-sin(a+1.3*j),cos(a+1.3*j),0.))*.031
            k = 2.7-1.2*j/n+r.uniform(-1.2,1.2)
            panel(c,[p,p+way*.4-side,p+way,p+way*.4+side],tones[max(0,min(4,round(k)))])
    place(b,'Łasztownia • Pień',u,island-q,walk+.02)
    ob = place(c,'Linden canopy • Łasztownia',u,island-q,walk+.02)
    ob['breeze'] = .43


petals = {'rose': ('e2506c','f58a98','ffc1b4'), 'sun': ('f0a92a','ffd046','ffe98f'),
          'lilac': ('8d5aa0','b98ac8','e2bfe4'), 'cream': ('f6e3b6','fff6d8','ffffff'), 'poppy': ('d6402c','ef6a3c','ffa25a')}
for pigments in petals.values():
    for tint in pigments:
        foliage('Odra '+tint,tint)


def within(p,shape):
    x,y = p
    hit = False
    for (a,b),(c,d) in zip(shape,shape[1:]+shape[:1]):
        if (b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b):
            hit = not hit
    return hit


def drift(shape,n,seed,kinds,tall=.26):
    """Perennials in bands of colour. The outline is given in u and q."""
    r = Random(seed)
    b = city_parts()
    us,qs = [p[0] for p in shape],[p[1] for p in shape]
    mu,mq = sum(us)/len(us),sum(qs)/len(qs)
    greens = ['Odra '+t for t in near_leaves['linden']]
    done = 0
    while done<n:
        u,q = r.uniform(min(us),max(us)),r.uniform(min(qs),max(qs))
        if not within((u,q),shape):
            continue
        done += 1
        kind = kinds[int(1.9*u+1.1*q+.6*sin(3.*q+u))%len(kinds)]
        h = tall*r.uniform(.6,1.25)
        x,y = u-mu,mq-q
        for i in range(4):
            a = 2*pi*i/4+r.uniform(-.5,.5)
            tip = Vector((.55*h*cos(a),.55*h*sin(a),h*r.uniform(.4,.85)))
            side = Vector((-sin(a),cos(a),0.))*.034
            o = Vector((x,y,0.))
            panel(b,[o,o+tip*.5-side,o+tip,o+tip*.5+side],greens[r.choice((0,1,1,2,3))])
        for i in range(3):
            o = Vector((x+r.uniform(-.09,.09),y+r.uniform(-.09,.09),h*r.uniform(.75,1.15)))
            tone = 'Odra '+r.choice(petals[kind])
            s = r.uniform(.036,.056)
            t = r.uniform(0,pi)
            e,g = Vector((cos(t),sin(t),.35))*s,Vector((-sin(t),cos(t),.35))*s
            panel(b,[o-e+up*s*.5,o-g,o+e+up*s*.5,o+g],tone)
            panel(b,[o-e*.7-up*s*.7,o-e*.7+up*s*.7,o+e*.7+up*s*.7,o+e*.7-up*s*.7],tone)
    ob = place(b,'Quayside planting • Łasztownia',mu,island-mq,walk+.02)
    ob['breeze'] = .24


def around(u,q,a,b,n=26,wobble=0.,seed=1,turn=0.):
    """An outline round a place, a little uneven when asked for."""
    r = Random(seed)
    k = [r.uniform(1.-wobble,1.+wobble) for _ in range(6)]
    pts = []
    for i in range(6):
        t = 2*pi*i/6
        x,y = a*k[i]*cos(t),b*k[i]*sin(t)
        pts.append((u+x*cos(turn)-y*sin(turn),q+x*sin(turn)+y*cos(turn)))
    return curve(pts,max(2,n//6),True)


# --- Things on the bank -----------------------------------------------------------------------
def wagon(b,u,kind,m):
    """An old two-axle goods wagon on the siding."""
    f = Kadr(b,u,island-6.76,walk+.03)
    for x in (-.62,.62):
        for s in (-1,1):
            f.tube((x,s*.135,.125),(x,s*.185,.125),.122,iron,n=11)
            f.tube((x,s*.186,.125),(x,s*.2,.125),.05,steel,n=7)
            f.block(x,s*.24,.24,.32,.04,.07,steel)
    f.block(0,0,.31,2.08,.58,.085,steel)
    for s in (-1,1):
        for y in (-.17,.17):
            f.tube((s*1.04,y,.31),(s*1.13,y,.31),.022,iron,n=5)
            f.tube((s*1.13,y,.31),(s*1.15,y,.31),.055,iron,n=8)
    if kind=='box':
        f.block(0,0,.72,1.96,.6,.74,m)
        for s in (-1,1):
            for i in range(9):
                x = 1.9*(i/8-.5)
                f.block(x,s*.306,.72,.022,.018,.74,steel if i in (0,8) else m)
            f.block(.02,s*.312,.7,.52,.03,.64,m)
            for x in (-.24,0,.28):
                f.block(x,s*.33,.7,.026,.012,.62,iron)
            f.block(-.68,s*.31,.95,.28,.025,.13,shade)
        w = [(-.36,1.09),(-.24,1.19),(0,1.235),(.24,1.19),(.36,1.09)]
        rings(f,[[(x,y,z) for y,z in w] for x in (-1.04,1.04)],zinc)
    else:
        for s in (-1,1):
            f.block(0,s*.29,.52,1.98,.035,.34,m)
            f.block(s*.99,0,.52,.035,.58,.34,m)
            for i in range(6):
                f.block(1.86*(i/5-.5),s*.315,.52,.03,.02,.36,steel)
        for i in range(8):
            x,y = -.72+.48*(i%4),-.13+.26*(i//4)
            lathe(f,x,y,[(.36,.095),(.5,.118),(.64,.095)],timber,9)
            lathe(f,x,y,[(.44,.119),(.46,.119)],iron,9)


def sundries(b):
    """Crates, barrels, coiled rope and an anchor beside the cranes."""
    for u,q,a,s,m in ((-42.6,5.35,.2,.42,timber),(-42.15,5.5,-.3,.34,decking),(-42.45,5.4,.5,.3,timber),(-37.9,5.4,.1,.44,decking),(-37.4,5.45,.5,.36,timber),(-33.3,5.3,-.2,.4,timber)):
        f = Kadr(b,u,island-q,walk+.024+(.42 if (u,s)==(-42.45,.3) else 0.),a)
        f.block(0,0,.5*s,s,s,s,m)
        for t in (-1,1):
            for z in (.12*s,.88*s):
                f.block(0,t*(.5*s+.006),z,s,.014,.09*s,wood)
                f.block(t*(.5*s+.006),0,z,.014,s,.09*s,wood)
    for u,q in ((-38.35,5.7),(-38.1,5.35),(-33.8,5.55),(-34.05,5.25),(-29.2,5.1)):
        lathe(b,u,island-q,[(walk+.024,.13),(walk+.2,.16),(walk+.38,.13)],navy if u<-38 else wine,10)
        lathe(b,u,island-q,[(walk+.12,.152),(walk+.15,.156)],zinc,10)
    for u,q in ((-41.2,.95),(-34.4,.95)):
        for i in range(4):
            c = [(u+.2*cos(2*pi*k/11),island-q+.2*sin(2*pi*k/11),walk+.05+.05*i) for k in range(12)]
            wire(b,c,.027,rope,4)
    # The anchor stands on a slab where the promenade begins.
    f = Kadr(b,-26.7,island-6.,walk+.024,.35)
    f.block(0,0,.11,1.25,.62,.22,stone)
    f.tube((0,0,.3),(-.12,0,1.5),.055,iron,.042,n=8)
    f.tube((-.12,-.42,1.33),(-.1,.42,1.33),.03,iron,n=6)
    for s in (-1,1):
        path = [(0,0,.3),(s*.25,0,.33),(s*.44,0,.47),(s*.54,0,.68)]
        for p,q,rr in zip(path,path[1:],(.055,.05,.042)):
            f.tube(p,q,rr,iron,rr*.88,n=7)
        f.face([(s*.4,-.1,.6),(s*.4,.1,.6),(s*.6,0,.86)],iron)
        f.face([(s*.4,-.1,.6),(s*.62,0,.62),(s*.4,.1,.6)],iron)
    ring = [(-.13,.11*cos(2*pi*k/10),1.62+.11*sin(2*pi*k/10)) for k in range(11)]
    wire(f,ring,.02,iron,4)


def playground(b,u,q):
    """Swings, a slide from a little tower, and a sandpit."""
    f = Kadr(b,u,island-q,walk+.024,.2)
    for x in (-1.2,.1):
        for s in (-1,1):
            f.tube((x,s*.42,0),(x,0,1.12),.026,scarlet,n=5)
    f.tube((-1.3,0,1.12),(.2,0,1.12),.028,scarlet,n=5)
    for x,swing in ((-.86,.17),(-.28,-.12)):
        for s in (-1,1):
            f.tube((x+s*.09,0,1.12),(x+s*.09,swing,.32),.007,zinc,n=3)
        f.block(x,swing,.31,.24,.11,.022,sunny)
    person(f,-.86,.17,.33,pi/2,'sits',.35)
    person(f,-.86,-.42,0,pi/2)
    for x in (.95,1.5):
        for y in (-.27,.27):
            f.vertical(x,y,0,1.36,.03,sky,n=5)
    f.block(1.22,0,.62,.6,.6,.045,decking)
    rings(f,[[(1.22+i*.4,j*.4,1.3) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(1.22+i*.02,j*.02,1.66) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]],sunny)
    for s in (-1,1):
        f.tube((1.22+s*.18,-.32,.64),(1.22+s*.18,-1.25,.06),.022,mint,n=4)
    f.face([(1.04,-.3,.625),(1.4,-.3,.625),(1.4,-1.25,.045),(1.04,-1.25,.045)],zinc)
    for i in range(4):
        f.tube((1.02,.5-.06*i,.12+.14*i),(1.42,.5-.06*i,.12+.14*i),.014,timber,n=4)
    for x in (1.,1.44):
        f.tube((x,.56,0),(x,.28,.64),.02,timber,n=4)
    person(f,1.22,.02,.645,-pi/2,h=.36)
    for x,y,a,p in ((-.2,-1.05,.4,'sits'),(.25,-1.2,2.8,'sits')):
        person(f,x,y,.09,a,p,.34)
    for x,y,m in ((0.,-.95,scarlet),(.08,-1.12,sky)):
        lathe(f,x,y,[(0,.03),(.07,.042)],m,6)


def ice_cream(b,u,q,a):
    """A tricycle that sells ice cream under a striped sunshade."""
    f = Kadr(b,u,island-q,walk+.024,a)
    f.block(0,0,.34,.56,.36,.34,'fdeef0')
    f.block(0,0,.52,.6,.4,.03,scarlet)
    f.block(0,0,.2,.58,.38,.05,mint)
    for s in (-1,1):
        f.tube((-.12,s*.2,.14),(-.12,s*.23,.14),.14,tar,n=10)
    f.tube((.55,-.012,.15),(.55,.012,.15),.15,tar,n=10)
    f.tube((.25,0,.3),(.6,0,.36),.02,scarlet,n=4)
    f.tube((.55,0,.15),(.52,0,.55),.018,scarlet,n=4)
    f.vertical(0,.05,.5,1.12,.016,zinc,n=4)
    for i in range(8):
        t,s = 2*pi*i/8,2*pi*(i+1)/8
        f.face([(.46*cos(t),.05+.46*sin(t),.98),(.46*cos(s),.05+.46*sin(s),.98),(0,.05,1.16)],white if i%2 else 'f58a98')
    person(f,-.1,.42,0,-pi/2,coat='f6f1e4')


def lawn_life():
    """Deck chairs, blankets, tables and people on the grass."""
    r = Random(2612)
    b = city_parts()
    stripes = (scarlet,sky,sunny,mint,orange,wine)
    for i,(u,q,a) in enumerate(((-32.6,12.4,1.7),(-31.4,12.1,1.5),(-30.1,11.9,1.62),(-28.7,11.5,1.4),(-27.3,11.2,1.7),(-25.9,11.4,1.8),
                                (-31.9,15.2,1.3),(-30.6,14.9,1.55),(-28.2,14.7,1.75),(-26.9,14.5,1.45),
                                (-29.4,18.1,1.6),(-28.1,17.9,1.8),(-26.3,18.3,1.35),(-25.1,18.0,1.5),(-32.4,18.6,1.4),
                                (-19.6,10.9,1.5),(-18.3,10.6,1.7),(-16.9,10.5,1.45))):
        deck_chair(b,u,q,a,stripes[i%6],i%7 not in (2,5),r)
    place(b,'Łasztownia • Leżaki')
    b = city_parts()
    for u,q,a,m,n in ((-30.7,21.2,.3,wine,3),(-27.4,21.8,-.2,sky,2),(-33.6,21.4,.5,mint,2),(-25.2,14.4,.4,sunny,2),(-28.8,24.2,.1,scarlet,4),(-24.9,22.3,-.3,mint,2),
                      (-6.9,18.9,.3,sky,3),(-4.6,17.8,-.4,scarlet,2),(-12.8,22.9,.2,sunny,3),(-11.6,26.,.5,mint,2),(-13.9,26.6,-.2,scarlet,2),(-7.3,27.6,.3,wine,3)):
        rug(b,u,q,a,m,n,r)
    for u,q,a,h in ((-12.2,24.4,.4,.37),(-11.2,23.6,2.7,.39),(-6.4,29.6,1.,.36),(-7.2,30.4,-.6,.38)):
        person(b,u,island-q,walk+.024,a,h=h,r=r)
    lathe(b,-11.7,island-24.1,[(walk+.024,.02),(walk+.07,.062),(walk+.13,.02)],sunny,7)
    # A game with a ball, a dog that wants to join in, somebody with a guitar.
    for u,q,a,h in ((-32.4,24.,.4,.38),(-31.,23.1,2.6,.4),(-31.6,24.9,1.4,.35)):
        person(b,u,island-q,walk+.024,a,h=h,r=r)
    lathe(b,-31.8,island-23.8,[(walk+.024,.02),(walk+.07,.062),(walk+.13,.02)],scarlet,7)
    dog(b,-30.4,24.4,2.5)
    dog(b,-22.3,16.6,-1.2,'e8dcc0')
    dog(b,-12.4,4.1,.4,'3b3330')
    dog(b,-10.5,24.9,1.9,'c99a5c')
    for u,q,m,a,n in ((-19.7,22.6,scarlet,.3,4),(-17.9,23.6,sky,.9,3),(-16.1,22.7,sunny,.1,4),(-14.2,22.3,scarlet,.6,3),(-15.9,24.5,mint,.4,4),(-40.9,11.6,wine,.4,3),(-38.7,12.2,sky,.1,4),(-43.4,12.4,sunny,.8,3)):
        table(b,u,q,m,a,n,r)
    place(b,'Łasztownia • Piknik')
    # Posts with strings of bulbs round the deck chairs, and from there to the bar.
    b = city_parts()
    posts = [(-34.4,11.6),(-30.6,10.2),(-26.4,9.7),(-24.2,13.6),(-23.9,19.2),(-26.8,23.),(-31.6,22.6),(-34.7,17.4)]
    for u,q in posts:
        b.vertical(u,island-q,walk,walk+1.52,.026,timber,.02,n=5)
        b.vertical(u,island-q,walk+.02,walk+.12,.06,stone,n=6)
    for (u,q),(s,t) in zip(posts,posts[1:]+posts[:1]):
        garland(b,(u,island-q,walk+1.5),(s,island-t,walk+1.5),12,.3,(opal,opal,'honey'))
    for i,j in ((0,4),(2,6),(1,5)):
        (u,q),(s,t) = posts[i],posts[j]
        garland(b,(u,island-q,walk+1.5),(s,island-t,walk+1.5),20,.42,('honey',opal,opal))
    place(b,'Łasztownia • Girlandy')
    beam('Łąka z leżakami',(-29.2,island-19.8,2.6),(-29.2,island-15.2,walk),26,2.2,'ffc070')


def bank_people():
    """People on the promenade, under the cranes, on the paths and round the big wheel."""
    r = Random(1945)
    b = city_parts()
    z = walk+.026
    for u,q,n in ((-45.2,4.9,2),(-41.6,.85,1),(-38.4,3.3,2),(-37.9,.9,3),(-36.4,5.55,2),(-33.9,3.1,2),(-33.5,.8,2),(-31.9,5.2,3),(-29.4,1.6,2),(-30.1,3.5,4),
                  (-25.4,2.3,2),(-25.1,3.9,2),(-21.4,2.6,3),(-20.1,.9,1),(-18.8,3.4,2),(-16.9,2.,2),(-14.6,3.6,1),(-13.6,1.7,3),(-11.7,3.,2),(-9.4,1.8,2),
                  (-7.9,3.7,2),(-6.4,2.2,3),(-4.4,3.4,2),(-2.7,1.9,2),(-.6,3.1,3),(1.6,1.5,2),(3.6,2.7,2),
                  (-23.4,6.4,2),(-22.6,10.4,2),(-21.5,14.2,1),(-21.9,20.7,2),(-22.8,25.4,2),(-24.2,29.6,2),(-12.8,6.9,2),(-7.4,9.4,2),(-5.4,9.8,4),(-3.4,9.9,3),(-1.9,9.6,2),(-10.9,8.8,3),
                  (-30.6,7.6,2),(-34.6,8.1,1),(-26.3,7.5,3),(-9.2,16.3,2),(-9.8,21.4,2),(-8.6,27.6,2),(-41.8,9.8,2),(-37.6,9.6,3),(-45.6,9.2,2),(-17.6,28.,2),(-19.8,29.4,1),(-20.4,26.4,2)):
        if n==1:
            person(b,u,island-q,z,r.uniform(0,2*pi),r=r)
        elif n==2 and r.random()<.6:
            # A couple that walks along.
            a = r.choice((0.,pi))+r.uniform(-.3,.3)
            for s in (-1,1):
                person(b,u-s*.13*sin(a),island-q+s*.13*cos(a),z,a,r=r)
        else:
            group_of(b,u,island-q,z,n,r=r)
    for u,a in ((-25.9,pi/2),(-17.7,pi/2),(-16.6,pi/2),(-12.9,pi/2),(-9.1,pi/2),(-1.6,pi/2)):
        person(b,u,island-1.05,walk+.225,a,'sits',r=r)
    place(b,'Łasztownia • Spacerowicze')
    b = city_parts()
    for u,q,a,m,lean,coat in ((-20.,4.55,.05,sunny,.05,'2f5f93'),(-15.4,4.35,3.1,scarlet,-.05,'f6f1e4'),(-31.4,4.75,.1,mint,.05,'c9423a'),(-8.6,4.6,3.2,sky,.04,'f0b43c')):
        cycle(b,u,q,a,m,lean,coat,r)
    for i in range(7):
        # A row of bicycles beside the path to the lawn.
        cycle(b,-24.9+.27*i,7.4+.05*(i%2),1.45,(scarlet,sky,white,sunny,mint,navy,orange)[i],.1,r=r)
    b.block(-24.1,island-7.42,walk+.12,2.1,.03,.03,zinc)
    place(b,'Łasztownia • Rowery')


def crane_yard():
    b = city_parts()
    wagon(b,-39.35,'box','8a3b2a')
    wagon(b,-37.0,'open','6b7f56')
    wagon(b,-34.65,'box','5e6d74')
    place(b,'Łasztownia • Wagony')
    b = city_parts()
    sundries(b)
    place(b,'Łasztownia • Skrzynie i kotwica')


def fairground():
    b = city_parts()
    playground(b,-10.5,13.4)
    place(b,'Łasztownia • Plac zabaw')
    b = city_parts()
    food_truck(b,-9.9,7.1,.1,'f3c343',scarlet)
    food_truck(b,1.5,7.6,-.15,'7fc4b4','fdeef0')
    ice_cream(b,-12.5,6.1,.4)
    ice_cream(b,-23.1,12.9,2.6)
    table(b,-12.3,8.4,sky,.4,2)
    table(b,2.9,10.4,scarlet,.2,3)
    table(b,.8,10.9,sunny,.7,2)
    place(b,'Łasztownia • Food trucki')


def daisies(n,seed=71):
    """Small flowers in the long grass between the mown middle and the edge of the lawns."""
    r,b = Random(seed),city_parts()
    done = 0
    while done<n:
        shape = r.choice((lawn,lawn,common))
        us,qs = [p[0] for p in shape],[p[1] for p in shape]
        u,q = r.uniform(min(us),min(max(us),-4.)),r.uniform(min(qs),min(max(qs),34.))
        if not within((u,q),shape) or any(((u-x)/a)**2+((q-y)/c)**2<1.1 for x,y,a,c in mown_places) or sin(1.7*u+.6*q)+sin(1.1*q-.4*u)<-.1:
            continue
        if min(hypot(u-x,q-y) for x,y in stroll)<.95:
            continue
        done += 1
        kind = ('cream','sun','poppy','cream','lilac')[int(.9*u+.7*q)%5]
        o = Vector((u+29.,18.-q,r.uniform(.07,.15)))
        s,t = r.uniform(.03,.05),r.uniform(0,pi)
        e,g = Vector((cos(t),sin(t),.4))*s,Vector((-sin(t),cos(t),.4))*s
        panel(b,[o-e,o-g,o+e,o+g],'Odra '+r.choice(petals[kind]))
        panel(b,[o-up*o.z-e*.3,o-up*o.z+e*.3,o],'Odra '+near_leaves['linden'][1])
    ob = place(b,'Quayside planting • Łasztownia',-29.,island-18.,walk+.02)
    ob['breeze'] = .2


def greenery():
    """Trees in groups of different kinds and sizes, and flower beds along the paths."""
    groups = (((-36.4,13.4,2.1,'maple',1.),(-37.5,15.2,2.95,'linden',1.05),(-36.2,16.6,2.3,'bloom',1.15),(-37.9,18.2,2.6,'linden',1.1),(-36.4,20.,2.5,'maple',1.1)),
              ((-36.2,27.8,3.1,'linden',1.1),(-34.5,29.,2.4,'bloom',1.2),(-37.4,30.4,3.5,'maple',1.05),(-34.9,31.4,3.,'linden',1.1),(-32.6,31.2,2.2,'maple',1.2)),
              ((-26.6,30.6,2.1,'bloom',1.2),(-28.1,32.6,3.,'linden',1.1),(-25.4,33.,2.5,'maple',1.1)),
              ((-12.2,28.6,2.6,'maple',1.15),(-10.9,30.3,3.3,'linden',1.05),(-13.2,30.8,2.9,'linden',1.1),(-10.3,28.2,2.,'bloom',1.2)),
              ((-6.5,22.4,2.5,'maple',1.15),(-5.5,24.,3.3,'linden',1.05),(-6.9,24.4,2.,'bloom',1.2),(-5.1,21.6,2.9,'linden',1.05)),
              ((-13.2,11.2,1.7,'maple',1.15),(-14.4,11.9,2.1,'linden',1.05),(-12.3,12.4,1.5,'bloom',1.2)),
              ((-24.9,5.5,1.75,'linden',1.05),(-7.1,12.5,1.8,'bloom',1.15)),
              ((-7.7,33.4,2.9,'linden',1.1),(-9.,34.8,3.4,'maple',1.05),(-6.6,35.,2.3,'bloom',1.2)))
    for stand in groups:
        for u,q,h,kind,wide in stand:
            near_tree(u,q,h,kind,wide)
    for u,q,h in ((-2.3,11.7,3.5),(-1.5,12.7,4.1),(-.6,11.9,3.8)):
        near_tree(u,q,h,'poplar',.42,.1,15,84,.95)
    near_willow(-17.4,31.8,3.1)
    beds_near = ((around(-22.95,21.6,.42,2.3,24,.1,3,.0),90,('rose','cream','lilac')),
                 (around(-19.9,17.2,.36,2.5,24,.1,4,.08),90,('sun','cream','poppy')),
                 (around(-28.4,8.,2.6,.36,24,.1,5,-.05),110,('lilac','rose','cream')),
                 (around(-15.8,8.5,1.9,.34,24,.1,6,-.08),80,('poppy','sun','cream')),
                 (around(-4.9,14.5,2.7,.42,24,.12,7,-.1),110,('rose','lilac','cream')),
                 (around(-17.2,28.9,1.5,1.1,24,.05,8),170,('rose','sun','lilac','cream')),
                 (around(-30.8,27.6,2.6,.5,24,.1,9,.05),120,('sun','cream','lilac')),
                 (around(-12.6,20.4,1.6,.45,24,.1,10,-.1),80,('poppy','cream','rose')),
                 (around(-13.4,33.6,2.1,1.2,24,.14,11,-.2),150,('poppy','sun','cream','lilac')))
    for i,(shape,n,kinds) in enumerate(beds_near):
        drift(shape,n,431+i,kinds)
    daisies(420)
    b = city_parts()
    for shape,_,_ in beds_near:
        patch(b,shape,'74573b',.0365)
    place(b,'Ground cover • Rabaty na Łasztowni')
    for u,q,a in ((-23.6,20.6,-pi/2),(-19.2,15.6,pi/2),(-18.2,26.9,.3),(-10.9,17.2,1.25),(-8.1,25.4,-1.9),(-40.,14.6,.1),(-43.2,8.4,pi)):
        bench(u,island-q,walk+.02,a,1.05)
    for u,q in ((-24.7,25.6),(-19.2,19.8),(-7.4,14.8),(-11.4,20.6),(-8.3,26.8),(-35.2,8.4)):
        streetlight(u,island-q,walk+.02,1.5,power=False)


# --- The river --------------------------------------------------------------------------------
foam = ('f2f8f7','c3d6de','8fb0c2')
sea_green = 'Zieleń burtowa'
surface(sea_green,'2f6a58',.47,.08,('1e4c3f',(4,5,3),.004))


def half_beam(t,tail,bow):
    if t>.02:
        return max(.035,(1.-((t-.02)/.48)**bow)**.62)
    return 1.-(1.-tail)*(max(0.,-.1-t)/.4)**2


def hulk(f,l,w,lines,floor,tail=.74,bow=2.3,rake=.35):
    """A hull with its bow at +x. Its lines run upwards as (share of the beam, height, lift at the bow, paint above)."""
    plan = (-.5,-.47,-.38,-.2,0.,.17,.29,.38,.445,.485,.5)
    def loop(k,z,lift):
        side = []
        for t in plan:
            h = z+lift*max(0.,(t-.02)/.48)**2+.22*lift*max(0.,(-.2-t)/.3)**2
            side.append((t*l+rake*max(0.,h)*max(0.,(t-.28)/.22)**2,-.5*w*k*half_beam(t,tail,bow),h))
        return side+[(x,-y,h) for x,y,h in side[::-1]]
    rows = [loop(*p[:3]) for p in lines]
    for low,high,p in zip(rows,rows[1:],lines):
        rings(f,[low,high],p[3],caps=False)
    panel(f,rows[-1],floor)


def wake(u,v,a,l,w,n=60,k=1.,trail=1.3):
    """White water at the bow, two low waves that open out, and a churned trail."""
    b,r = city_parts(),Random(round(100*l+n))
    f = Kadr(b,0,0,0,0)
    def sliver(x,y,t,s,h,a):
        c,e,z = cos(a),sin(a),.034+.0021*(7*len(b.fs)%17)
        f.face([(x-s*c,y-s*e,z),(x+h*e,y-h*c,z),(x+s*c,y+s*e,z),(x-h*e,y+h*c,z)],foam[min(2,int(3*t))])
    for side in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1.-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-1.9*t)*l,side*w*(.3+1.5*t**.85)+r.uniform(-.13,.13)*t*w,1.1*t,.38*e,(.034+.018*t)*e,pi-side*atan2(1.5*w,1.9*l))
    for i in range(round(1.7*n)):
        t = r.random()**1.5
        e = (1.-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*l-trail*l*t,w*r.uniform(-.36,.36)*(1.+.6*t),t*r.uniform(.6,1.25),.33*e,.045*e,r.uniform(-.1,.1))
    place(b,'Odra • Kilwater',u,v,river,a)


def set_sail(f,low,high,belly,m,n=8,rows=5):
    """A sail between two spars, each given by its ends, with the wind in it."""
    (a,c),(e,g) = [(Vector(p),Vector(q)) for p,q in (low,high)]
    grid = []
    for j in range(rows+1):
        t = j/rows
        line = []
        for i in range(n+1):
            s = i/n
            p = a.lerp(c,s).lerp(e.lerp(g,s),t)
            line.append(p+Vector(belly)*sin(pi*s)*sin(pi*(.14+.76*t)))
        grid.append(line)
    for p,q in zip(grid,grid[1:]):
        for i in range(n):
            f.face([p[i],p[i+1],q[i+1],q[i]],m)


def jib(f,tack,clew,head,belly,m,n=5):
    """A triangular sail."""
    a,c,e = Vector(tack),Vector(clew),Vector(head)
    grid = []
    for j in range(n+1):
        t = .97*j/n
        grid.append([a.lerp(c,i/3)*(1.-t)+e*t+Vector(belly)*sin(pi*i/3)*(1.-t)*sin(pi*min(1.,.25+.75*t)) for i in range(4)])
    for p,q in zip(grid,grid[1:]):
        for i in range(3):
            f.face([p[i],p[i+1],q[i+1],q[i]],m)


def square_mast(f,x,top,fractions,sails,spanker=False):
    """A mast with its yards braced round. Sails hang between the yards whose number is listed."""
    def centre(h):
        return Vector((x+.027*h,0.,h))
    for a,k,r,t in ((.561/top,.543,.078,.057),(.537,.817,.057,.043),(.811,1.,.043,.021)):
        f.tube(centre(top*a),centre(top*k),r,wood,t,n=8)
    for fraction,r in ((.536,.196),(.817,.131)):
        u,v,z = centre(top*fraction)
        f.vertical(u,v,z-.067,z+.011,r*.36,wood,r,n=8)
        f.vertical(u,v,z,z+.037,r,white,n=8)
    way = Vector((-.8,.6,.02))
    yards = []
    for t in fractions:
        p = centre(top*t)+Vector((-.09,-.05,0.))
        r = 1.42-1.02*(t-.36)
        a,c = p-way*r,p+way*r
        yards.append((a,c))
        f.tube(a,p,.018,wood,.034,n=5)
        f.tube(p,c,.034,wood,.018,n=5)
        for end in (a,c):
            f.tube(end,centre(min(top*.99,p.z+top*.16)),.008,rope,n=3)
    for i,(low,high) in enumerate(zip(yards,yards[1:])):
        if i in sails:
            a,c = low
            e,g = high
            set_sail(f,((a+up*.05),(c+up*.05)),(e.lerp(g,.03)-up*.05,g.lerp(e,.03)-up*.05),(-.2,-.24,0.),sail)
        else:
            a,c = high
            for j in range(7):
                f.tube(a.lerp(c,(j+.1)/7)-up*.04,a.lerp(c,(j+.93)/7)-up*.04,.05*(1.-.1*cos(3.9*j)),sail,n=5)
    a,c = yards[0]
    for j in range(8):
        f.tube(a.lerp(c,(j+.1)/8)-up*.05,a.lerp(c,(j+.93)/8)-up*.05,.06*(1.-.1*cos(3.9*j)),sail,n=5)
    if spanker:
        p = centre(1.02)
        boom,gaff = Vector((x+1.95,-.32,1.1)),Vector((x+1.42,-.26,top*.62))
        throat = centre(top*.5)
        f.tube(p,boom,.034,wood,.022,n=5)
        f.tube(throat,gaff,.028,wood,.016,n=5)
        set_sail(f,(p+up*.05,boom+up*.05),(throat-up*.03,gaff-up*.03),(0.,-.2,0.),sail)
        f.tube(gaff,centre(top*.95),.009,rope,n=3)
    for side in (-1,1):
        q = centre(top*.538)+Vector((0,side*.117,0))
        feet = []
        for j in range(4):
            u = x+(j-1.5)*.216+.1
            width,h = ship_plans(u)
            feet.append(Vector((u,side*width,h)))
            f.tube(feet[-1],q,.012,rope,n=3)
        for k in range(8):
            t = k*.095+.08
            f.tube(feet[0].lerp(q,t),feet[3].lerp(q,t),.007,rope,n=3)
        f.tube(centre(top*.531)+Vector((0,side*.156,0)),centre(top*.817),.012,rope,n=3)
    orb(f,*centre(top),.04,opal,6)


def tall_ship(u,v,a,k):
    """A big white sail training ship on her way up the river, with some of her sails set."""
    b = city_parts()
    f = Kadr(b,0,0,0,0,k)
    hull(f)
    cabins(f)
    towers = ((-2.847,5.35,(.36,.5,.64,.77,.89),(1,2,3)),(-.126,5.62,(.36,.5,.64,.77,.89),(0,1,2,3)),(2.283,4.93,(.42,.57,.72,.86),(1,)))
    for i,(x,z,yards,sails) in enumerate(towers):
        square_mast(f,x,z,yards,sails,i==2)
    for (x,z,_,_),(s,h,_,_) in zip(towers,towers[1:]):
        for t in (.547,.817,.983):
            f.tube((x+.027*t*z,0,t*z),(s+.027*t*h-.05,0,t*h*.8),.011,timber,n=3)
    f.tube((-4.006,0,.797),(-6.477,0,1.337),.061,wood,.024,n=8)
    f.tube((-4.713,0,.29),(-6.476,0,1.336),.018,bronze,n=4)
    fore = lambda t: (-2.847+.027*5.35*t,0.,5.35*t)
    for foot,t,clew in ((-6.4,.93,(-4.55,-.3,1.95)),(-5.7,.74,(-3.95,-.32,1.55)),(-4.9,.56,(-3.4,-.3,1.3))):
        z = .797+.2186*(-4.006-foot)
        f.tube((foot,0,z),fore(t),.011,rope,n=3)
        jib(f,(foot,0,z+.1),clew,Vector((foot,0,z)).lerp(Vector(fore(t)),.88),(0.,-.24,0.),sail)
    for s in (-1,1):
        f.tube((2.413,0,4.783),(4.319,.357*s,.897),.011,rope,n=3)
    r = Random(45)
    for i in range(17):
        x = r.uniform(-4.1,4.3)
        w,h = ship_plans(x)
        if -2.4<x<-.8 or .3<x<1.6 or 2.6<x<4.3:
            y = -w*.86
        else:
            y = r.uniform(-.8,.2)*w
        person(f,x,y,h-.06,r.choice((-pi/2,-pi/2,pi,0.,2.)),h=r.uniform(.33,.37)/k*1.15,coat=r.choice(('f6f1e4','2f5f93','263548','c9423a')),r=r)
    place(b,'Odra • Żaglowiec pod żaglami',u,v,river,a)
    c,s = cos(a),sin(a)
    tricolour('Żaglowiec • Bandera',*site(u+k*4.66*c,v+k*4.66*s),river+1.83*k,.72,('fffbee','e52946'),axis-.18)
    wake(u,v,a+pi,10.4*k,1.55*k,84,1.2,.62)
    beam('Żagle',(u-.6,v-4.4,.35),(u-.8,v,2.9),40,2.6,'ffdfb2')
    beam('Burta w drodze',(u,v-4.2,.7),(u,v,-.3),16,2.8,'ffdfb2')


def water_tram(u,v,a,l=6.1):
    """The city's water tram: long, low and mostly glass."""
    b = city_parts()
    f = Kadr(b)
    w = 1.32
    hulk(f,l,w,((.8,-.2,0.,navy),(.95,.04,.02,scarlet),(.98,.1,.03,white),(1.,.38,.12,sky),(1.,.44,.13,white),(1.02,.5,.14,white),(.93,.5,.14,white),(.93,.4,.1,white)),decking,.86,3.2,.5)
    # Glass from the wheelhouse to the stern, below a white roof.
    x0,x1 = -.33*l,.27*l
    rings(f,[[(x,y,z) for x,y in ((x0-e,-.5*w*.8*n),(x1+g,-.5*w*.8*n),(x1+g+.22,-.5*w*.45*n),(x1+g+.22,.5*w*.45*n),(x1+g,.5*w*.8*n),(x0-e,.5*w*.8*n))]
             for z,e,g,n in ((.4,0.,.16,1.),(.56,0.,.13,1.))],white)
    n = 11
    for s in (-1,1):
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n
            f.block(x,s*.5*w*.79,.77,(x1-x0)/n-.05,.03,.4,('honey',glass,'honey',amber,'cool')[(i*2+int(s>0))%5])
            f.block(x0+(x1-x0)*i/n,s*.5*w*.8,.77,.045,.04,.42,white)
    f.face([(x1+.13,-.5*w*.76,.57),(x1+.35,-.5*w*.43,.57),(x1+.2,-.5*w*.41,.98),(x1+.02,-.5*w*.72,.98)],glass)
    f.face([(x1+.35,-.5*w*.43,.57),(x1+.35,.5*w*.43,.57),(x1+.2,.5*w*.41,.98),(x1+.2,-.5*w*.41,.98)],glass)
    f.face([(x1+.35,.5*w*.43,.57),(x1+.13,.5*w*.76,.57),(x1+.02,.5*w*.72,.98),(x1+.2,.5*w*.41,.98)],glass)
    f.block(x0-.01,0,.75,.04,.5*w*1.5,.4,'honey')
    rings(f,[[(x,y,z) for x,y in ((x0-.24,-.5*w*.84*k),(x1+.06,-.5*w*.84*k),(x1+.33,-.5*w*.5*k),(x1+.33,.5*w*.5*k),(x1+.06,.5*w*.84*k),(x0-.24,.5*w*.84*k))] for z,k in ((.975,.98),(1.02,1.),(1.06,.94))],white)
    for i in range(3):
        f.block(-.2*l+i*.62,0,1.075,.42,.62,.03,slate)
    f.vertical(.17*l,0,1.05,1.62,.022,white,n=5)
    bulb(f,.17*l,0,1.66,.045,opal)
    f.tube((.17*l,-.2,1.38),(.17*l,.2,1.38),.014,white,n=4)
    r = Random(8)
    for x,y,t in ((-.4*l,-.3,-1.7),(-.4*l,.22,2.6),(-.44*l,-.05,3.),(-.365*l,.3,-1.),(.38*l,-.16,.2),(.4*l,.12,.4)):
        person(f,x,y,.4,t,h=r.uniform(.4,.44),r=r)
    for s in (-1,1):
        f.tube((-.36*l,s*.55,.5),(-.485*l,s*.52,.66),.012,white,n=3)
        for x in (-.28,-.05,.18):
            f.tube((x*l,s*.655,.33),(x*l,s*.7,.33),.055,tar,n=7)
    f.tube((-.487*l,-.5,.66),(-.487*l,.5,.66),.012,white,n=3)
    place(b,'Odra • Tramwaj wodny',u,v,river,a)
    wake(u,v,a,l,w,58,1.)
    beam('Tramwaj wodny',(u,v-2.3,.7),(u,v,-.2),8,1.6,'ffe0b0')


def rowing_four(u,v,a,k=.36):
    """A coxed four at work."""
    b = city_parts()
    f = Kadr(b,0,0,0,0,k)
    l = 8.2
    rings(f,[[(x*l,s*w,z) for s,z in ((-1.,.27),(-.62,-.08),(.62,-.08),(1.,.27),(0.,.33))] for x,w in ((-.5,.02),(-.4,.13),(-.2,.27),(0.,.31),(.2,.27),(.4,.12),(.5,.02))],'f4efe2')
    r = Random(4)
    for i in range(4):
        x,s = 1.75-1.13*i,(-1)**i
        g = Kadr(f,x,0,.3,pi,1.)
        lathe(g,-.18,0,[(0.,.2),(.38,.2),(.7,.23),(.86,.09)],'f6f1e4',6,stretch=1.35)
        lathe(g,-.12,0,[(.84,.09),(1.02,.155),(1.18,.12)],r.choice(skins),6)
        lathe(g,-.16,0,[(.98,.16),(1.14,.17),(1.25,.08)],r.choice(hairs),6)
        for t in (-1,1):
            g.tube((-.1,t*.26,.68),(.42,t*.12-s*.1,.42),.06,r.choice(skins),n=4)
            g.tube((0,t*.12,.1),(.48,t*.12,.3),.1,'27303f',.08,n=4)
            g.tube((.48,t*.12,.3),(.8,t*.12,.02),.08,skins[0],n=4)
        f.tube((x-.42,s*.02,.74),(x-.86,s*2.55,.12),.03,'f1e6d2',n=4)
        f.face([(x-.78,s*2.2,.24),(x-.96,s*2.24,.24),(x-1.08,s*2.98,.05),(x-.84,s*2.96,.05)],wine)
        f.tube((x-.35,s*.28,.3),(x-.56,s*.86,.5),.022,zinc,n=3)
    g = Kadr(f,-3.05,0,.22,0,1.)
    lathe(g,0,0,[(0.,.2),(.4,.2),(.68,.22),(.82,.08)],wine,6,stretch=1.3)
    lathe(g,.02,0,[(.8,.09),(.96,.15),(1.1,.11)],skins[0],6)
    lathe(g,0,0,[(.95,.16),(1.08,.17),(1.18,.08)],white,6)
    place(b,'Odra • Czwórka ze sternikiem',u,v,river,a)
    wake(u,v,a,l*k,.42,16,.55,.7)


def tug_and_barge(u,v,a):
    """A small tug that tows a barge with gravel and a digger."""
    b = city_parts()
    f = Kadr(b,3.4,0,0,0,1.18)
    l,w = 3.5,1.32
    hulk(f,l,w,((.78,-.26,0.,scarlet),(.94,.05,.05,tar),(1.,.34,.24,white),(1.02,.4,.26,tar),(1.03,.52,.3,tar),(.92,.52,.3,tar),(.92,.34,.2,tar)),decking,.84,2.4,.4)
    f.block(.2,0,.57,1.5,.74,.42,sunny)
    f.block(.2,0,.8,1.58,.82,.05,white)
    f.block(.5,0,1.02,.72,.62,.42,white)
    for x in (.23,.5,.77):
        for s in (-1,1):
            f.block(x,s*.316,1.08,.19,.02,.24,('honey',amber,'honey')[round((x-.23)/.27)])
    for y in (-.19,.0,.19):
        f.block(.868,y,1.08,.02,.15,.24,glass)
    f.block(.5,0,1.25,.84,.74,.045,tar)
    for x in (-.28,.02):
        for s in (-1,1):
            f.tube((x,s*.36,.6),(x,s*.385,.6),.07,'honey',n=8)
    f.vertical(-.3,0,.8,1.52,.15,tar,.13,n=10)
    f.vertical(-.3,0,1.16,1.34,.146,scarlet,.14,n=10)
    f.vertical(.42,0,1.25,2.05,.022,white,n=5)
    bulb(f,.42,0,2.09,.045,opal)
    bulb(f,.42,0,1.82,.035,'honey')
    f.tube((-.86,0,.36),(-.86,0,.62),.09,iron,n=8)
    for s in (-1,1):
        for x in (-1.15,-.5,.15,.8):
            f.tube((x,s*.66,.35),(x,s*.745,.35),.1,iron,n=8)
    f.tube((1.78,-.32,.6),(1.98,0,.68),.1,iron,n=7)
    f.tube((1.98,0,.68),(1.78,.32,.6),.1,iron,n=7)
    person(f,-1.25,.1,.34,.2,h=.42,coat='ef8439')
    person(f,1.2,-.2,.4,.4,h=.42,coat='f0b43c')
    # The barge follows at the end of a slack line.
    g = Kadr(b,-3.0,0,0,0)
    rings(g,[[(x,y,z) for x,y in ((-3.3*n,-.86*m),(3.1*n,-.86*m),(3.45*n,-.7*m),(3.45*n,.7*m),(3.1*n,.86*m),(-3.3*n,.86*m))] for z,n,m in ((-.3,.95,.96),(.1,1.,1.))],scarlet)
    rings(g,[[(x,y,z) for x,y in ((-3.3,-.86*m),(3.1,-.86*m),(3.45,-.7*m),(3.45,.7*m),(3.1,.86*m),(-3.3,.86*m))] for z,m in ((.1,1.),(.4,1.02))],sea_green)
    for s in (-1,1):
        g.block(-.05,s*.8,.5,6.1,.05,.2,tar)
        for i in range(9):
            g.block(-3.+.74*i,s*.885,.27,.05,.04,.26,tar)
    for x in (-3.08,3.0):
        g.block(x,0,.5,.05,1.6,.2,tar)
    g.block(-.05,0,.415,6.1,1.56,.03,decking)
    r = Random(31)
    for x,h,w in ((-2.15,.62,.72),(-.95,.5,.66),(.2,.66,.74)):
        rows = [[(x+(w*k*1.12)*cos(2*pi*i/11)*r.uniform(.93,1.06),w*k*cos(pi*.5-2*pi*i/11)*r.uniform(.93,1.04),.42+h*z) for i in range(11)] for z,k in ((0.,1.),(.42,.68),(.8,.3),(1.,.07))]
        rings(g,rows,pebble)
    # A yellow digger waits at the forward end.
    for s in (-1,1):
        rings(g,[[(2.02+x,s*.27+y,z) for x,z in ((-.42,.52),(-.34,.43),(.34,.43),(.42,.52),(.34,.62),(-.34,.62))] for y in (-.075,.075)],tar)
    g.block(1.98,0,.78,.72,.5,.28,sunny)
    g.block(2.14,.12,1.03,.34,.26,.3,'honey')
    g.block(2.14,.12,1.2,.4,.32,.04,sunny)
    g.tube((2.3,-.1,.85),(1.72,-.1,1.62),.055,sunny,n=5)
    g.tube((1.72,-.1,1.62),(1.05,-.1,1.24),.045,sunny,n=5)
    g.face([(1.05,-.24,1.26),(1.05,.04,1.26),(.86,.04,1.02),(.86,-.24,1.02)],iron)
    g.face([(.86,-.24,1.02),(.86,.04,1.02),(1.08,.04,1.),(1.08,-.24,1.)],iron)
    stay(b,(1.75,0,.66),(.5,0,.5),.016,tar,.07)
    g.vertical(-3.05,.0,.5,1.15,.018,white,n=4)
    bulb(g,-3.05,0,1.19,.04,'honey')
    place(b,'Odra • Holownik z barką',u,v,river,a)
    wake(u+3.4*cos(a),v+3.4*sin(a),a,4.1,1.5,44,1.)
    wake(u-3.*cos(a),v-3.*sin(a),a,6.7,1.6,40,.9,.8)


def yacht(u,v,a,band,wind,l=2.3,crew=2):
    """A sailing yacht with main and jib."""
    b = city_parts()
    f = Kadr(b)
    w = .31*l
    hulk(f,l,w,((.7,-.1,0.,band),(.9,.03,.03,white),(1.,.2,.09,band),(1.01,.235,.1,white),(1.,.26,.1,white),(.9,.26,.1,white),(.86,.22,.08,white)),decking,.72,2.1,.4)
    f.block(.06*l,0,.31,.36*l,.5*w,.12,white)
    f.block(.07*l,0,.325,.29*l,.51*w,.05,glass)
    m = 1.36*l
    f.tube((.12*l,0,.24),(.1*l,0,m),.022,white,.012,n=5)
    end = Vector((-.36*l,.1*l*wind,.31*l))
    f.tube((.12*l,0,.29*l),end,.018,white,n=4)
    jib(f,(.105*l,0,.31*l),end+up*.02,(.1*l,0,.99*m),(0.,.13*l*wind,0.),sail,6)
    jib(f,(.52*l,0,.17*l),(.07*l,.14*l*wind,.25*l),(.13*l,0,.86*m),(0.,.12*l*wind,0.),sail,6)
    f.tube((.52*l,0,.16*l),(.1*l,0,.9*m),.006,rope,n=3)
    f.tube((-.47*l,0,.13*l),(.1*l,0,m),.006,rope,n=3)
    r = Random(round(17*l+31*u))
    for i in range(crew):
        person(f,(-.24-.1*i)*l,(.22-.4*(i%2))*w*-wind,.27,pi*(i%2)+.3,'sits',.43,r=r)
    bulb(f,.1*l,0,m+.04,.03,opal)
    place(b,'Odra • Jacht',u,v,river,a)
    wake(u,v,a,l,.8*w,18,.6,.7)


def kayak(u,v,a,paint,coat,phase=1):
    b = city_parts()
    f = Kadr(b,0,0,0,0,.31)
    rings(f,[[(x,s*w,z) for s,z in ((-1.,.12),(-.6,-.1),(.6,-.1),(1.,.12),(0.,.24*k))] for x,w,k in ((-1.95,.02,1.),(-1.4,.18,1.),(-.5,.31,1.15),(.5,.31,1.15),(1.4,.18,1.),(1.95,.02,1.))],paint)
    lathe(f,-.05,0,[(.18,.2),(.55,.2),(.82,.23),(.95,.09)],coat,6,stretch=1.35)
    lathe(f,.0,0,[(.93,.09),(1.09,.15),(1.24,.11)],skins[0],6)
    lathe(f,-.03,0,[(1.07,.16),(1.2,.17),(1.29,.08)],hairs[0],6)
    p,q = (.45,-1.05,.62-.4*phase),(.45,1.05,.62+.4*phase)
    f.tube(p,q,.025,'f1e6d2',n=4)
    for e,s in ((p,-1),(q,1)):
        d = .12*s*phase
        f.face([(e[0],e[1]-.09,e[2]+.06),(e[0],e[1]+.32*s,e[2]+d-.05),(e[0]+.05,e[1]+.4*s,e[2]+d+.06),(e[0],e[1]+.05,e[2]+.12)],sunny)
    for s in (-1,1):
        f.tube((0,s*.24,.78),(.42,s*.42,.62+.16*s*phase),.05,coat,.04,n=4)
    place(b,'Odra • Kajak',u,v,river,a)
    wake(u,v,a,1.25,.24,9,.4,.8)


def swan(b,u,v,a,k=.32,young=False):
    f = Kadr(b,u,v,river,a,k*(.6 if young else 1.))
    m = 'b9a894' if young else 'fffdf6'
    rows = [[(x,w*cos(2*pi*i/8),z+h*sin(2*pi*i/8)) for i in range(8)] for x,w,h,z in ((-.78,.05,.05,.32),(-.5,.24,.18,.18),(0.,.34,.26,.14),(.4,.25,.2,.12),(.62,.08,.09,.16))]
    rings(f,rows,m)
    neck = [(.55,0,.2),(.72,0,.42),(.66,0,.7),(.72,0,.92),(.86,0,.97)]
    for p,q,r in zip(neck,neck[1:],(.09,.075,.06,.07)):
        f.tube(p,q,r,m,r*.92,n=6)
    f.tube((.86,0,.96),(1.06,0,.9),.05,tar if young else orange,.02,n=5)


def birds():
    b = city_parts()
    for u,v,a,y in ((-14.6,-57.3,.4,0),(-13.7,-57.9,.8,0),(-13.95,-57.05,.55,1),(-13.45,-57.35,.6,1),(-13.2,-56.95,.3,1),(-15.9,-58.4,2.7,0)):
        swan(b,u,v,a,young=bool(y))
    place(b,'Odra • Łabędzie')
    # Gulls over the river and on the bollards.
    b,r = city_parts(),Random(9)
    for px,z in (((-33.4,-47.),4.8),((-31.7,-45.),5.4),((-27.6,-39.),3.6),((-20.2,-52.),2.6),((-18.9,-50.6),3.1),((-6.3,-55.),2.2),((-12.4,-36.),2.4),((-8.9,-59.),1.3),((3.4,-52.),4.4),((-24.4,-28.),2.1),((-36.8,-55.),7.4)):
        u,v = px
        a,s,bank = r.uniform(0,2*pi),r.uniform(.3,.38),r.uniform(-.35,.35)
        f = Kadr(b,u,v,z+river,a,s)
        f.tube((-.36,0,0),(.3,0,.03),.06,'fffdf6',.075,n=5)
        f.tube((.3,0,.03),(.48,0,.02),.05,'fffdf6',.02,n=4)
        lift = r.uniform(.12,.3)
        for t in (-1,1):
            p = lambda x,y,z: (x,t*y,z+t*y*bank)
            f.face([p(.2,.04,.04),p(.24,.5,lift+.05),p(-.04,.52,lift),p(-.14,.04,.02)],'fffdf6')
            f.face([p(.24,.5,lift+.05),p(-.04,1.14,lift*.8),p(-.1,1.1,lift*.75),p(-.04,.52,lift)],'b9c3c8')
    for u in (-45.86,-41.44,-32.6):
        f = Kadr(b,u,island-.62,walk+.33,r.uniform(1,3),.34)
        f.tube((-.4,0,.16),(.2,0,.24),.1,'b9c3c8',.12,n=6)
        f.tube((.2,0,.26),(.32,0,.46),.085,'fffdf6',.075,n=5)
        f.tube((.36,0,.46),(.54,0,.42),.03,sunny,n=4)
        for s in (-1,1):
            f.tube((0,s*.05,0),(0,s*.05,.12),.015,orange,n=3)
    place(b,'Odra • Mewy')


def barge_at_the_cranes(u,v):
    """An old river barge that has become a café, moored below the hooks."""
    b = city_parts()
    f = Kadr(b)
    l,w = 11.6,1.86
    hulk(f,l,w,((.9,-.3,0.,scarlet),(.97,.06,0.,tar),(1.,.5,.26,white),(1.01,.56,.28,sea_green),(1.01,.7,.3,sea_green),(.94,.7,.3,sea_green),(.94,.56,.22,sea_green)),decking,.8,3.4,.3)
    # The long hold is a glass room below a striped awning.
    f.block(-.3,0,.74,6.3,1.24,.38,white)
    for s in (-1,1):
        for i in range(11):
            f.block(-3.17+.574*i,s*.632,.77,.42,.02,.24,('honey',amber,'honey','curtain')[i%4])
    f.block(-.3,0,.95,6.42,1.36,.05,decking)
    r = Random(52)
    for x,y in ((-3.1,-.55),(-1.6,-.6),(0.,-.55),(1.6,-.6),(2.7,-.5),(-2.4,.4),(-.8,.45),(.9,.4),(2.2,.42)):
        f.vertical(x,y,.975,1.29,.02,iron,n=4)
        f.vertical(x,y,1.29,1.31,.16,white,n=7)
        for i in range(r.choice((1,2,2))):
            t = r.uniform(0,2*pi)+pi*i
            person(f,x+.3*cos(t),y+.2*sin(t),.975,t+pi,r=r)
    for s in (-1,1):
        for z in (1.15,1.32):
            f.tube((-3.45,s*.64,z),(2.85,s*.64,z),.012,white,n=3)
        for i in range(10):
            f.vertical(-3.45+.7*i,s*.64,.97,1.34,.014,white,n=3)
    # Wheelhouse aft, a mast at the bow, flower boxes and tyres.
    f.block(-4.55,0,.86,1.5,1.2,.62,white)
    f.block(-4.55,0,1.2,1.62,1.32,.06,sea_green)
    f.block(-4.4,0,1.42,.9,.9,.42,wood)
    f.block(-4.4,0,1.66,1.04,1.04,.06,sea_green)
    for s in (-1,1):
        for x in (-4.95,-4.55,-4.15):
            f.block(x,s*.61,.92,.24,.02,.26,'honey')
        for x in (-4.6,-4.2):
            f.block(x,s*.456,1.46,.28,.02,.24,'honey')
    f.vertical(3.9,0,.6,3.3,.045,wood,.02,n=6)
    garland(f,(-4.4,0,1.95),(3.9,0,3.2),26,.5,('honey',opal,opal))
    f.vertical(-4.4,0,1.68,1.97,.02,wood,n=4)
    garland(f,(3.9,0,3.2),(5.7,0,.95),8,.16,('honey',opal))
    for i in range(9):
        f.tube((-4.9+1.15*i,-.94,.3),(-4.9+1.15*i,-1.03,.3),.13,tar,n=9)
    f.tube((4.7,-.3,.78),(4.7,.3,.78),.09,iron,n=8)
    place(b,'Łasztownia • Barka',u,v,river,0.)
    b = city_parts()
    for x,p in ((-5.2,-6.3),(-4.6,-3.4),(4.9,6.2),(4.5,3.1)):
        stay(b,(u+x,v-.8,river+.66),(u+p,island-.55,walk+.2),.017,rope,.08)
    seat(b,(u+2.35,island-.25,walk+.02),(u+2.35,v-.75,river+.72),.6,.05,decking)
    place(b,'Łasztownia • Trap')


def river_life():
    group('22  •  Odra')
    tall_ship(10.4,-28.6,.1,1.17)
    water_tram(-2.35,-18.1,pi+.02)
    rowing_four(-11.8,-16.6,.06)
    tug_and_barge(-13.5,-47.3,.05)
    yacht(-.9,-46.9,2.75,scarlet,-1.,2.5)
    yacht(-15.2,-31.6,.42,navy,1.,2.2)
    kayak(-5.6,-54.2,3.3,orange,'2f5f93')
    kayak(-4.1,-55.3,3.2,sunny,'c9423a',-1)
    birds()
    barge_at_the_cranes(-38.6,island+1.16)


landscape()
museum()
terrace()
promenade()
fountain()
training_ship()
maritime_office()
navigation_tower(16.891,False)
navigation_tower(28.429,True)
horizon()
river_avenue()
beds()
promenade_lamps()
visitors()
marina()
group('18  •  Łasztownia')
island_ground()
harbor_rail()
quay_edge()
crane_yard()
bank_people()
group('19  •  Dźwigozaury')
# The nearest crane stands inside the upright phone's picture.
crane(-36.15,.62,1.1,3.4,'9ab6ff',neon[0])
crane(-32.,.86,1.05,5.2,'c58cff',neon[1])
crane(-27.85,1.05,1.17,4.1,'ff9d6c',neon[2])
group('20  •  Lato na Łasztowni')
lawn_life()
container_bar()
ferris_wheel(-4.4,8.2,.12)
fairground()
slaughterhouse()
group('21  •  Zieleń Łasztowni')
greenery()
river_life()
