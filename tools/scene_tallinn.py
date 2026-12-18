"""Tallinn. From the old west wall across the red roofs to Tallinn Bay.

The towers have their own foundations, galleries, loopholes and roofs.
The road beneath Väike-Kloostri is continuous through the three openings.
The view compresses the distances from the towers to Lai and the harbour.
"""
from math import atan2, hypot, radians
from random import Random
from civic import lathe, polygon, rings, strollers, tricolour
from city_districts import District, ridge
from hillside import aim_camera, foliage, key, moments

pitch = 9.817
sight = radians(pitch)
distance = focus*1.252
aim_camera(xyz(0,-distance*cos(sight),4.686+distance*sin(sight)),pitch,373)
sea = -1.961
oleviste = (1.562,15.321)
church_axis = -.922
towers = ((-24.586,10.421),(-16.751,2.724),(-7.421,-2.579),
          (-1.158,2.065),(6.493,5.376),(13.612,5.911),(22.691,9.376),
          (30.247,17.523))
# Radius, wall plate, roof pitch as rise, embrasures and mortar courses.
silhouettes = ((1.16,2.763,1.29,10,13),(1.211,3.609,1.724,11,17),
               (1.691,5.151,2.326,14,23),(1.086,3.383,1.223,10,16),
               (1.253,3.776,1.413,12,17),(1.116,3.063,1.221,9,12),
               (1.057,3.117,1.277,10,13),(1.363,3.571,1.347,12,15))
limestone = 'Paekivi'
corbel = 'Rävala'
sand = 'Raehoov'
grey = 'Vöönd'
flint = 'Rändkivi'
tile = 'Katusekivi'
red = 'Punane savi'
rust = 'Keraamika'
burnt = 'Klinker'
lime = 'Lubikrohv'
ivory = 'Hiline gootika'
dark = 'Laudis'
oak = 'Tamm'
sash = 'Raam'
iron = 'Sepis'
gold = 'Lehtkuld'
lead = 'Plii'
green = 'Roheline vask'
slate = 'Paattina'
copper = 'Tornikiiver'
shade = 'Laskeava'
light = 'Laternaõli'
amber = 'Latern'
dusk = 'Vitraaž'
earth = 'Toompark'
street = 'Munakivi'
surface(limestone,'dfc69f',.814,texture=('8b847e',(5.613,5.113,16.79),.025))
surface(corbel,'e8d8b1',.816,texture=('9f917c',(8.13,7.61,16.),.026))
surface(sand,'d4a47c',.842,texture=('9d6e55',(8.14,7.12,17.),.021))
surface(grey,'bdb3a1',.813,texture=('847d6e',(7.41,7.73,16.),.023))
surface(flint,'a19c90',.869,texture=('676161',(6.13,6.1,16.),.028))
surface(tile,'da6334',.696,texture=('983524',(11,13,11),.011))
surface(red,'c94d29',.642,texture=('7b2519',(11,13,11),.014))
surface(rust,'b7442c',.688,texture=('73251c',(13,11,11),.014))
surface(burnt,'ed803c',.701,texture=('ae4324',(11,13,11),.013))
surface(lime,'fff7da',.747,texture=('dcc59c',(6,7,9),.009))
surface(ivory,'f0deba',.747,texture=('bba073',(8,11,7),.008))
surface(dark,'623821',.731,texture=('261a18',(8,12,.846),.009))
surface(oak,'94603c',.694,texture=('542c19',(9,11,.673),.011))
surface(sash,'673021',.622,texture=('391a19',(9,11,.91),.006))
surface(iron,'4b4541',.415,.506,('171e23',(6,7,12),.003))
surface(gold,'ffcd61',.316,.481,('b46c22',(11,13,7),.001),.471)
surface(lead,'505360',.387,.442,('202739',(8,11,.792),.004))
surface(green,'659789',.441,.443,('376051',(11,13,1.42),.004))
surface(slate,'344c4e',.413,.381,('192734',(8,11,.752),.004))
surface(copper,'4a6a68',.388,.439,('24313a',(11,9,1.117),.004))
surface(shade,'18161e',.777)
surface(light,'ffda83',.341,.167,glow=3.207)
surface(amber,'efa253',.315,.214,('973e14',(11,13,.849),.003),1.914)
surface(dusk,'436076',.291,.394,('1b2637',(9,8,.617),.002),.114)
surface(earth,'8e983e',.886,texture=('445623',(.818,.737,.664),.062))
surface(street,'c8ad92',.831,texture=('826c5c',(14,16,11),.013))
stone = (limestone,grey,limestone,corbel,grey,limestone,flint,sand,corbel)
clay = (tile,red,tile,tile,burnt,rust,red)
panes = ('cool','smoke',amber,'honey',dusk,'curtain','cool',amber,'smoke')


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def panel(b,p,m):
    b.add(p,[tuple(range(len(p)))],m)


def pane(b,x,y,z,w,h,m):
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z),(x+w*.5,y,z+h),(x-w*.5,y,z+h)],m)


def line(b,pts,r,m,n=5):
    for p,q in zip(pts,pts[1:]):
        b.tube(p,q,r,m,n=n)


def orb(b,x,y,z,r,m):
    lathe(b,x,y,[(z+r*h,r*w) for h,w in ((-1,.181),(-.691,.733),(0,1.),
                                          (.707,.727),(1.,.181))],m,8)


def wash(name,p,q,power,size,tint='ffca82'):
    ob = lamp(name,xyz(*p),power,size,tint,xyz(*q))
    for frame,phase in moments:
        dim = dict(day=.011,dawn=.317,evening=.117,dusk=.862,night=1.)
        key(ob.data,'energy',power*dim[phase],frame)


def street_z(x,d):
    # Lai descends toward the port. The masonry stands on a level terrace.
    coast = max(0.,min(1.,(d-7.214)/22.641))
    return -1.427*coast


def coast(x):
    return 34.634+.819*sin(x*.437)+2.473*cos(x*.111)


def landscape():
    group('06  •  Tallinna laht')
    def ground(i,j):
        x = (i-96)*.537
        d = -114.+(coast(x)+114.)*j/314
        return xyz(x,d,street_z(x,d))
    grid_mesh('Road bed',192,314,ground,earth)
    b = city_parts()
    for i in range(166):
        x = (i-83)*.648
        d = coast(x)
        q = x+.648
        v = coast(q)
        panel(b,[(x,d,sea-.371),(q,v,sea-.371),(q,v,-1.415),(x,d,-1.415)],grey)
        b.tube((x,d,-1.397),(q,v,-1.397),.107,corbel,n=6)
    b.draw('Sadama kai',0,0,0)
    def wave(i,j):
        x = (i-151)*.392
        d = coast(x)-.731+(water_end(x)+1.741-coast(x))*j/217
        a = sin(.713*x+.267*d)+.44*sin(.419*x-2.117*d)
        chop = .014*sin(8.316*d+2.479*a+1.067*x)+.011*sin(3.817*x-4.513*d)
        ripple = chop+.018*cos(3.493*d+x*.421+1.763*cos(.751*x+.114*d))
        return xyz(x,d,sea+ripple)
    def water_end(x):
        return 73.547+2.263*sin(x*.153)+1.117*cos(x*.371)
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .019
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .14
    grid_mesh('Inlet',302,217,wave,'Fjord')
    def low_bank(i,j):
        x = (i-121)*.513
        d = water_end(x)-.543+j*.316
        z = sea-.314+ease(j*.298)*(.591+.128*cos(.861*x+.127*j))
        return xyz(x,d,z)
    forest = District('Viimsi poolsaar',612,.523)
    grid_mesh('Shore turf',242,16,low_bank,forest.tone('56665a'))
    ridge('Viimsi',853,81.327,-1.663,.351,.724,('48605a','638078'),trees=221)
    ridge('Paljassaare',825,77.511,-1.634,.173,.537,('49573c','5c764f'),trees=196)


def point(x,z,r,h,t):
    """Two rising circular arcs through a pointed crown."""
    # t=0 is the apex and t=±1 gives the two springing points.
    k = max(.01,(h*h-r*r)/(2*r))
    return x+t*r,z+sqrt(max(0.,(k+r)**2-(k+r*abs(t))**2))


def pointed(b,x,y,z,w,h,rise,m,n=14):
    spring = z+h-rise
    crown = [point(x,spring,w*.5,rise,1.-2*i/n) for i in range(n+1)]
    panel(b,[(x-w*.5,y,z),(x+w*.5,y,z)]+[(u,y,t) for u,t in crown],m)


def surround(b,x,y,spring,r,h,band,m,n=14):
    for j in range(n):
        t = 2*j/n-1
        k = t+2/n
        pts = [point(x,spring,r+a*band,h+a*band,v) for a,v in
               ((0,t),(0,k),(1,k),(1,t))]
        polygon(b,pts,y,.143,m)


def lancet(b,x,y,z,w,h,m,*,trim=ivory,bars=1,band=.044):
    rise = min(h*.466,w*.811)
    spring = z+h-rise
    pointed(b,x,y-.017,z,w,h,rise,m,10)
    surround(b,x,y-.076,spring,w*.5,rise,band,trim,10)
    for s in (-1,1):
        b.block(x+s*.5*(w+band),y-.021,(z+spring)*.5,band,.106,spring-z,trim)
    b.block(x,y-.039,z,w+3*band,.144,band*1.447,trim)
    for i in range(1,bars):
        u = 2*i/bars-1.
        a,t = point(x,spring,w*.5,rise,u)
        b.block(a,y-.036,(z+t)*.5,.032,.051,t-z,trim)


def finial(b,x,y,z,h,*,cross=False):
    b.vertical(x,y,z,z+h,h*.039,iron,h*.014,n=6)
    orb(b,x,y,z+h*.433,h*.149,gold)
    if cross:
        b.vertical(x,y,z+h*.58,z+h,h*.029,gold,n=6)
        b.tube((x-h*.244,y,z+h*.826),(x+h*.244,y,z+h*.826),h*.027,gold,n=5)
    else:
        polygon(b,[(x-h*.146,z+h*.841),(x-h*.547,z+h*.763),(x-h*.814,z+h*.817),
                   (x-h*.534,z+h*.943),(x-h*.131,z+h*.94)],y-.018,.037,iron)
        b.block(x-h*.09,y,z+h*.845,h*.21,.047,h*.055,gold)


def arc(a,r,z):
    return r*sin(a),-r*cos(a),z


def sector(b,start,end,r,depth,z,h,m,n):
    """A true opening between adjoining pieces of the parapet."""
    rows = []
    for i in range(n+1):
        a = start+(end-start)*i/n
        rows.append([arc(a,r+t,z+u) for t,u in ((0,0),(-depth,0),(-depth,h),(0,h))])
    rings(b,rows,m)


def broken_courses(b,radius,z,h,rows,r):
    """Long beds of pale limestone with shorter, cooler rubble inserts."""
    for j in range(rows):
        n = r.randint(24,34) if radius>1.36 else r.randint(18,26)
        start = r.random()*pi
        for i in range(n):
            if r.random()<.42:
                continue
            a = start+2*pi*i/n
            t = 2*pi*(i+.933)/n+start
            w = radius+r.uniform(.009,.038)
            lo = z+h*(j+.057)/rows
            hi = z+h*(j+r.uniform(.859,.996))/rows
            for k in (0,.5):
                u = a+(t-a)*k
                v = u+(t-a)*.5
                panel(b,[arc(u,w,lo),arc(v,w,lo),arc(v,w,hi),arc(u,w,hi)],r.choice(stone))


def tiled_cone(b,z,r,h,seed,rich):
    """Overlapping rows of burnt clay. The courses narrow near the ridge."""
    rng = Random(seed)
    lathe(b,0,0,[(z-.107,r*.929),(z-.064,r*1.007),(z,r*1.017)],dark,36)
    lathe(b,0,0,[(z-.019,r),(z+h*.148,r*.816),(z+h,.041)],rust,40)
    rows = round(h*7.47) if rich else 7
    def roof(t):
        return r*(1.-t-.031*sin(t*pi))+.038
    for j in range(rows):
        lo,hi = j/rows,(j+1)/rows
        t = roof(lo)
        n = max(11,round(2*pi*t/(.134 if rich else .27)))
        for i in range(n):
            a,u = 2*pi*i/n,2*pi*(i+1)/n
            drop = rng.uniform(-.02,.011)*h/rows
            p = arc(a,t+.046,z+h*lo+drop-.017)
            q = arc(u,t+.046,z+h*lo+drop-.017)
            x = arc(a,roof(hi)+.016,z+h*hi+.014)
            y = arc(u,roof(hi)+.016,z+h*hi+.014)
            panel(b,[p,q,y,x],rng.choice(clay))
    for j in range(10):
        a = pi*j/5
        line(b,[arc(a,roof(i/6)+.039,z+h*i/6) for i in range(7)],.029,rust,5)
    b.vertical(0,0,z+h-.041,z+h+.046,.092,iron,.064,n=8)
    finial(b,0,0,z+h,.364 if rich else .257)


def tower(index):
    x,d = towers[index]
    radius,top,rise,bays,count = silhouettes[index]
    base = street_z(x,d)
    rich = 1<=index<=4
    b = city_parts()
    r = Random(711+index*107)
    ledge = top-min(1.296,top*.279)
    lathe(b,0,0,[(-.319,radius+.067),(.147,radius+.071),(.681,radius),
                  (ledge-.087,radius)],limestone,40)
    broken_courses(b,radius,.579,ledge-.686,count,r)
    lathe(b,0,0,[(ledge-.116,radius),(ledge+.036,radius+.093),
                  (ledge+.174,radius+.079)],corbel,40)
    # Slots let the warm interior read as a recess at all viewing angles.
    t = radius+.041
    b.vertical(0,0,ledge+.136,top-.111,t-.287,shade,n=bays*2)
    for i in range(bays):
        u = 2*pi*i/bays
        delta = pi*.291/bays
        sector(b,u+delta,u+2*pi/bays-delta,t,.273,ledge+.143,
               top-ledge-.336,limestone,4)
        m = amber if (i*7+index)%5 in (1,2) else 'curtain' if i%3 else 'cool'
        sector(b,u-delta,u+delta,t-.19,.067,ledge+.146,top-ledge-.333,m,3)
        sector(b,u-delta-.029,u+delta+.029,t+.021,.327,ledge+.145,.071,grey,3)
        sector(b,u-delta-.056,u+delta+.056,t+.039,.337,top-.293,.104,corbel,3)
        for sign in (-1,1):
            a = u+delta*sign
            b.tube(arc(a,t-.013,ledge+.133),arc(a,t-.013,top-.226),.031,grey,n=5)
        if i%2==index%2:
            b.tube(arc(u,t-.084,ledge+.134),arc(u,t-.084,top-.276),.021,iron,n=4)
    lathe(b,0,0,[(top-.224,t+.011),(top-.079,t+.043),(top-.044,t+.079)],limestone,40)
    lathe(b,0,0,[(top-.114,t+.107),(top-.072,t+.107)],dark,40)
    for j in range(bays*2):
        a = j*pi/bays
        b.tube(arc(a,t-.046,top-.198),arc(a,t+.157,top-.069),.047,dark,n=4)
    # Narrow loopholes at staggered heights below the fighting gallery.
    for j in range(7):
        a = 2*pi*(j+.447)/7
        z = ledge-(.667 if j%2 else 1.071)
        extent = .066/radius
        sector(b,a-extent,a+extent,radius+.054,.042,z,.391,shade,1)
        sector(b,a-extent*1.81,a+extent*1.81,radius+.067,.102,z+.347,.084,corbel,2)
        if j%3==1:
            sector(b,a-extent*.421,a+extent*.421,radius+.061,.027,z+.028,.269,amber,1)
    tiled_cone(b,top,radius+.177,rise,1781+index*179,rich)
    b.draw(('Müür • Torn','Müür • Madal','Nunnatorn','Saunatorn',
            'Kuldjala torn','Nunnadetagune','Loewenschede','Köismäe')[index],x,d,base)


def passage(b,x,y,depth,w,top,rise,h):
    """Continuous pointed vault. No face across the passage to the street."""
    spring = top-rise
    n = 16
    for i in range(n):
        p,z = point(x,spring,w*.5,rise,2*i/n-1)
        q,t = point(x,spring,w*.5,rise,2*(i+1)/n-1)
        for side in (-1,1):
            v = y+depth*.5*side
            pts = [(p,v,z),(q,v,t),(q,v,h),(p,v,h)]
            panel(b,pts if side<0 else pts[::-1],limestone)
        panel(b,[(p,y-depth*.5,z),(p,y+depth*.5,z),
                 (q,y+depth*.5,t),(q,y-depth*.5,t)],grey)
    f = y-depth*.5
    surround(b,x,f-.087,spring,w*.5,rise,.129,corbel)
    for s in (-1,1):
        u = x+s*(w*.5+.064)
        b.block(u,f-.017,spring*.5,.118,.147,spring,corbel)
        b.block(u,f-.034,spring,.173,.181,.087,grey)
    b.block(x,f-.064,top+.067,.186,.122,.193,sand)


def chamber(b,w,h,k):
    dep = .719
    if k==2:
        spans = [(-1.517,.667,1.284,.481),(0.,1.933,1.976,1.079),
                 (1.517,.667,1.284,.481)]
        left = -w*.5
        for x,width,top,rise in spans:
            right = x-width*.5
            b.block((left+right)*.5,0,(h-.317)*.5,right-left,dep,h+.317,limestone)
            passage(b,x,0.,dep,width,top,rise,h)
            left = x+width*.5
        b.block((left+w*.5)*.5,0,(h-.317)*.5,w*.5-left,dep,h+.317,limestone)
        for x in (-2.221,2.221):
            b.block(x,-.416,.637,.339,.316,1.311,grey)
            b.block(x,-.433,1.298,.397,.361,.117,corbel)
            b.block(x,-.471,1.516,.244,.217,.371,sand)
            b.block(x,-.511,1.511,.199,.147,.256,amber)
            b.block(x,-.479,1.717,.287,.277,.083,iron)
    else:
        b.block(0,0,(h-.481)*.5,w,dep,h+.481,limestone)
    r = Random(723+k)
    for j in range(13):
        count = round(w/.429)
        for i in range(count):
            x = w*((i+.486+.5*(j%2))/count-.5)
            z = (j+.471)*h/13
            if (k==2 and abs(x)<2.171 and z<2.18) or r.random()<.47:
                continue
            b.block(x,-dep*.5,z,w/count*r.uniform(.671,.966),r.uniform(.031,.117),
                    h/13*r.uniform(.717,.99),r.choice(stone))
    b.block(0,0,h+.033,w,dep+.077,.116,corbel)
    bays = round(w/.618)
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        step = w/bays
        # Splayed firing slit and a recessed wooden parapet.
        b.block(x,-.23,h+.262,step*.711,.264,.386,limestone)
        b.block(x,-.217,h+.437,step*.759,.297,.069,corbel)
        b.block(x,0,h+.283,step,.053,.451,dark)
        b.block(x,dep*.5+.043,h+.259,.046,.046,.629,oak)
        b.tube((x,.316,h-.347),(x,.721,h+.036),.057,dark,n=4)
    b.block(0,.567,h+.037,w,.614,.103,dark)
    b.block(0,.691,h+.468,w,.063,.056,oak)
    b.block(0,-.119,h+.492,w,.613,.076,dark)
    # A shallow clay cap with uneven tiles on each side.
    for j in range(round(w/.201)):
        count = round(w/.201)
        x = w*(j/count-.5)
        t = x+w/count+.002
        for sign in (-1,1):
            v = .053+.539*sign
            pts = [(x,v,h+.501),(t,v,h+.501),(t,.057,h+.736),(x,.057,h+.736)]
            panel(b,pts if sign<0 else pts[::-1],r.choice(clay))
    b.tube((-w*.5,.057,h+.747),(w*.5,.057,h+.747),.044,rust,n=6)


def wall_frame(i):
    a,b = towers[i]
    x,d = towers[i+1]
    return (a+x)*.5,(b+d)*.5,atan2(d-b,x-a),hypot(x-a,d-b)


def walls():
    group('07  •  Tornide väljak')
    for i in range(len(towers)):
        tower(i)
    for i in range(len(towers)-1):
        x,d,a,width = wall_frame(i)
        b = city_parts()
        chamber(b,width,(1.791,2.017,2.179,1.957,1.842,1.913,2.114)[i],i)
        b.draw('Linnamüür • Kaitsekäik',x,d,street_z(x,d),a)
    wash('Nunna',(-10.973,-6.738,.914),(-7.411,-2.61,3.13),127,3.737)
    wash('Sauna',(-.117,-1.163,.673),(-1.13,2.056,2.26),76,3.021)
    wash('Kuldjala',(5.419,1.548,.574),(6.428,5.351,2.474),99,3.116)
    wash('Väike-Kloostri',(-2.696,-2.749,2.974),(-4.238,-.173,1.413),56,2.741)
    for i,power in ((2,84.),(3,39.),(4,61.)):
        x,d = towers[i]
        radius,height,rise = silhouettes[i][:3]
        lamp_z = height+rise*.363
        wash('Katusevalgus',(x-1.993,d-radius-1.714,lamp_z),
             (x,d,lamp_z-.087),power,2.379,'ffcb8a')


def tiled_spire(b,x,d,z,r,h,mats,seed):
    """Eight steep copper planes with standing seams and weathered repairs."""
    lathe(b,x,d,[(z,r*.979),(z+.038*h,r),(z+h,.009)],mats[0],8,pi/8)
    rng = Random(seed)
    def p(a,t):
        rad = r*(1.-t+.048*(1.-t)**2)+.017
        return x+cos(a)*rad,d+sin(a)*rad,z+h*t
    for i in range(8):
        a = (i+.5)*pi/4
        k = a+pi/4
        n = max(4,round(h*2.481))
        for j in range(n):
            t,u = j/n,(j+1)/n
            panel(b,[p(a,t),p(k,t),p(k,u),p(a,u)],rng.choice(mats))
        b.tube(p(a,0),p(a,1),r*.026,lead,r*.013,n=5)


def church_part(b,u=0.,v=0.,a=0.):
    x,d = rotate(*oleviste,church_axis,u,v)
    b.draw('Oleviste kirik',x,d,street_z(*oleviste),church_axis+a)


def rosette(b,x,y,z,r):
    b.tube((x,y+.039,z),(x,y,z),r,dusk,n=14)
    for j in range(7):
        a = j*pi*2/7
        b.tube((x,y-.019,z),(x+r*cos(a),y-.019,z+r*sin(a)),.014,lime,n=4)
    line(b,[(x+r*cos(i*pi/9),y-.019,z+r*sin(i*pi/9)) for i in range(19)],
         .024,ivory,5)


def olafs_tower():
    b = city_parts()
    w = 1.781
    top = 4.773
    b.block(0,0,2.127,w,w,5.194,lime)
    for z,dep,m in ((.38,.144,ivory),(1.193,.078,lime),(3.236,.073,ivory),
                    (4.541,.047,ivory),(4.651,.108,lime),(4.722,.101,ivory),
                    (4.791,.089,lead)):
        b.block(0,0,z,w+dep*1.49,w+dep*1.49,dep,m)
    for sx in (-1,1):
        for sy in (-1,1):
            x,d = sx*.827,sy*.827
            b.block(x,d,4.617,.229,.229,.537,lime)
            b.vertical(x,d,4.811,4.944,.156,lead,n=8)
            tiled_spire(b,x,d,4.929,.166,1.026,(slate,copper,lead),17+sx+sy)
            orb(b,x,d,5.971,.039,gold)
    # Dark octagonal steeple with a narrow observation rail below the eaves.
    tiled_spire(b,0,0,4.789,.914,4.966,(slate,slate,copper,lead,slate),263)
    for i in (1,3,6):
        a = (i+.5)*pi/4
        for j in (2,7,9):
            t = (j+.217)/12
            r = .963*(1.-t)+.036
            pts = [(cos(v)*(r-h*.183),sin(v)*(r-h*.183),4.789+t*4.966+h)
                   for h,v in ((0,a),(0,a+.373),(.311,a+.373),(.311,a))]
            panel(b,pts,green)
    finial(b,0,0,9.723,.373,cross=True)
    church_part(b)
    for i in range(4):
        b = city_parts()
        y = -w*.5
        for j in (-1,0,1):
            x = .411*j
            lancet(b,x,y,3.611,.236,.751,shade,trim=ivory,band=.051)
            for k in range(4):
                b.block(x,y-.036,3.661+k*.116,.219,.051,.044,dark)
            for k in range(2):
                b.block(x+(k-.5)*.166,y-.061,3.887,.017,.038,.447,sash)
        if i==0:
            lancet(b,0,y,.076,.846,1.224,dark,trim=ivory,band=.109)
            lancet(b,0,y,1.424,.987,1.576,dusk,trim=ivory,bars=5,band=.061)
            rosette(b,0,y-.087,2.531,.243)
        else:
            for j in (-1,1):
                lancet(b,.277*j,y,2.553,.321,.531,dusk,trim=ivory,band=.047)
                lancet(b,.277*j,y,1.514,.301,.743,dusk,trim=ivory,band=.047)
        for k in range(9):
            x = (k-4)*.184
            b.block(x,y-.071,4.609,.057,.103,.128,ivory)
            b.vertical(x,y-.099,4.831,4.976,.014,iron,n=4)
        b.block(0,y-.101,4.974,1.617,.033,.031,iron)
        church_part(b,a=i*pi/2)


def roof(b,half,a,c,eave,top,m,trim):
    for sign in (-1,1):
        x = half*sign
        outline = [(x,a,eave),(x,c,eave),(0,c,top),(0,a,top)]
        panel(b,outline if sign>0 else outline[::-1],m)
        b.block(x,.5*(a+c),eave,.079,c-a,.081,trim)
        n = round((c-a)/.211)
        for j in range(n+1):
            t = a+(c-a)*j/n
            b.tube((x,t,eave),(0,t,top),.016,trim,n=4)
    for i,d in enumerate((a,c)):
        pts = [(-half,d,eave),(half,d,eave),(0,d,top)]
        panel(b,pts if i==0 else pts[::-1],lime)
    b.tube((0,a,top),(0,c,top),.041,trim,n=6)


def olafs_nave():
    b = city_parts()
    b.block(0,2.427,.819,3.394,5.667,2.443,lime)
    b.block(0,2.871,1.976,1.841,4.927,1.617,lime)
    roof(b,1.041,.278,5.343,2.712,4.09,slate,copper)
    for s in (-1,1):
        outline = [(1.784*s,-.472,2.),(1.784*s,5.327,2.),
                   (.772*s,5.327,2.774),(.772*s,-.472,2.774)]
        panel(b,outline if s>0 else outline[::-1],copper)
        for y in (-.468,5.316):
            pts = [(.773*s,y,2.),(1.784*s,y,2.),(.773*s,y,2.774)]
            panel(b,pts if s*y<0 else pts[::-1],ivory)
        b.block(1.743*s,2.429,2.017,.101,5.871,.066,ivory)
        for j in range(17):
            y = -.466+j*.362
            b.tube((1.781*s,y,2.),(.772*s,y,2.779),.021,slate,n=4)
        for j in range(6):
            y = -.348+j*1.101
            for z,dep,h in ((.181,.356,.981),(.983,.271,.767),(1.587,.213,.512)):
                b.block(s*1.697,y,z,dep,.183,h,ivory)
            b.block(s*1.697,y,.667,.381,.204,.067,lime)
            b.block(s*1.697,y,1.348,.293,.201,.054,lime)
        tiled_spire(b,1.619*s,-.298,2.096,.164,.926,(slate,lead,copper),336)
        orb(b,1.619*s,-.298,3.076,.053,gold)
        lancet(b,1.291*s,-.411,.519,.391,1.217,dusk,bars=2)
    # Polygonal choir and the tiny chapel with its own roof lantern.
    choir = [(cos(j*pi/6),sin(j*pi/6)) for j in range(7)]
    rings(b,[[(1.477*x,5.193+1.568*y,z) for x,y in choir]
             for z in (-.436,2.331)],lime)
    for a,c in zip(choir,choir[1:]):
        panel(b,[(a[0]*1.569,5.193+1.683*a[1],2.287),
                 (c[0]*1.569,5.193+1.683*c[1],2.287),(0,5.134,3.893)],slate)
        b.vertical(1.461*a[0],5.216+1.581*a[1],-.346,2.171,.137,ivory,n=5)
    b.block(1.671,4.698,.891,1.019,1.783,2.386,lime)
    b.vertical(1.687,4.413,1.972,2.279,.477,ivory,n=8)
    tiled_spire(b,1.687,4.413,2.268,.556,.771,(slate,green,copper),841)
    tiled_spire(b,1.687,4.413,2.941,.117,.711,(slate,copper),148)
    finial(b,1.687,4.413,3.629,.194,cross=True)
    church_part(b)
    for sign in (-1,1):
        b = city_parts()
        for i in range(5):
            y = sign*(.203+1.101*i)
            lancet(b,y,-1.696,.429,.619,1.317,amber if i in (0,3) else dusk,bars=3)
            if sign>0 and i>2:
                lancet(b,y,-2.18,.361,.499,1.341,dusk,bars=2)
        church_part(b,a=sign*pi/2)


def church():
    group('08  •  Oleviste')
    olafs_tower()
    olafs_nave()
    wash('Oleviste',(1.77,11.376,2.636),(1.413,15.186,3.127),143,3.673,'ffda94')
    wash('Kabel',(7.824,13.314,.84),(5.973,16.277,1.138),73,2.547)


sail = 'Purjeriie'
hull = 'Piire'
sea_blue = 'Laev'
surface(sail,'fff9db',.712,texture=('c4c1b8',(3,7,.911),.009))
surface(hull,'1f3448',.462,.367,('0c1d29',(1.31,7,11),.004))
surface(sea_blue,'2676a9',.357,.366,('163659',(1.456,7,11),.004))
bay = District('Tallinna laht • Purjekad',819,.179)


def yacht(x,d,k,a,colour):
    b = city_parts()
    outline = [(-.917,.216),(-1.014,0),(-.917,-.216),(-.273,-.259),
               (.521,-.171),(1.112,0),(.521,.171),(-.273,.259)]
    def plank(z,s):
        return [(u*k*s,v*k*s,z*k) for u,v in outline]
    rings(b,[plank(-.047,.736),plank(.073,.919)],hull)
    rings(b,[plank(.069,.919),plank(.172,1.)],sail)
    b.block(-.191*k,0,.183*k,.734*k,.41*k,.174*k,colour)
    b.block(-.197*k,0,.311*k,.683*k,.334*k,.117*k,sail)
    b.vertical(.141*k,0,.157*k,2.739*k,.023*k,iron,.014*k,n=5)
    for sign in (-1,1):
        foot = .339 if sign>0 else .436
        tack = 2.146 if sign>0 else 2.67
        beam = .861 if sign>0 else 1.107
        # Seams share vertices on a gently filled sail. The narrow slot
        # between jib and mainsail stays open from either camera.
        def cloth(i,j):
            t,u = i/9,j/7
            px = .141+sign*(.03+beam*t*(1.-u)**.917)
            depth = -.243*sin(pi*t)*(1.-u)-.187*t*(1.-u)
            z = foot+(tack-foot)*u+.067*sin(pi*t)*(1.-u)
            return px*k,depth*k,z*k
        for j in range(7):
            for i in range(9):
                pts = [cloth(i,j),cloth(i+1,j),cloth(i+1,j+1),cloth(i,j+1)]
                if j==6:
                    pts.pop()
                panel(b,pts if sign>0 else pts[::-1],colour if j==1 and sign<0 else sail)
        line(b,[cloth(9,i) for i in range(8)],.013*k,'linen',4)
        b.tube(((.141+sign*beam)*k,0,.192*k),(.141*k,0,2.614*k),.009*k,'linen',n=4)
    b.vertical(.141*k,0,2.717*k,2.81*k,.032*k,light,n=5)
    bay.finish(b,x,d,sea,a)


def ferry(x,d,a):
    """White island ferry with side ports, an open stern and a blue funnel."""
    b = city_parts()
    shape = [(-3.248,-.681),(1.616,-.729),(2.927,-.494),(3.341,0),
             (2.927,.494),(1.616,.729),(-3.248,.681)]
    def section(k,z):
        return [(u*k,v*k,z) for u,v in shape]
    rings(b,[section(.916,-.124),section(1.,.081),section(1.,.387)],sea_blue)
    rings(b,[section(1.,.351),section(1.,.829)],sail)
    for y in (-.713,.713):
        for i in range(19):
            b.block(-2.934+i*.236,y,.651,.136,.137,.101,hull)
    for z,w,q in ((.949,5.211,-.313),(1.216,4.721,-.084),(1.474,2.942,.443)):
        b.block(q,0,z,w,1.133,.269,sail)
        for sign in (-1,1):
            b.block(q,sign*.581,z,w-.387,.044,.114,'cool')
            for i in range(17):
                u = q+(i/16-.5)*(w-.424)
                b.block(u,sign*.601,z,.067,.052,.137,
                        'honey' if i%4 in (1,2) else sail)
    b.block(-1.341,0,1.598,.641,.69,.619,sea_blue)
    b.block(-1.341,0,1.889,.672,.696,.144,hull)
    b.vertical(1.417,0,1.528,2.221,.039,ivory,.016,n=6)
    b.block(1.417,0,2.013,.391,.13,.086,sail)
    b.vertical(1.417,0,2.237,2.291,.044,light,n=5)
    bay.finish(b,x,d,sea,a)


def shipping():
    group('09  •  Meri')
    for x,d,k,a,m in ((-31.417,57.331,.633,.134,sea_blue),
                      (-8.394,60.431,.779,-.191,sea_blue),(-5.951,67.118,.477,.237,sail),
                      (8.135,65.723,.661,2.897,sea_blue),(11.718,58.941,.509,.223,red),
                      (24.641,59.329,.737,-.234,sail),(37.174,58.427,.624,2.661,sail)):
        yacht(x,d,k,a,m)
    ferry(-22.617,61.837,.138)


hall = (15.761,13.983)
hall_axis = -.276
raekoda = District('Tallinna raekoda',443,.086)


def old_thomas(b,x,d,h):
    b.vertical(x,d,h-.207,h+.664,.026,iron,.016,n=6)
    orb(b,x,d,h+.087,.096,gold)
    for s in (-1,1):
        b.tube((x+s*.081,d,h+.149),(x,d,h+.291),.031,iron,n=5)
    b.vertical(x,d,h+.247,h+.426,.087,iron,.063,n=6)
    orb(b,x,d,h+.511,.063,gold)
    b.tube((x-.247,d,h+.393),(x+.213,d,h+.382),.024,gold,n=5)
    b.vertical(x+.197,d,h+.244,h+.773,.017,gold,n=5)
    polygon(b,[(x+.21,h+.564),(x+.427,h+.548),(x+.651,h+.676),
               (x+.383,h+.703),(x+.21,h+.753)],d-.013,.027,gold)


def town_hall():
    group('10  •  Raekoja plats')
    b = city_parts()
    w,dep = 6.671,2.719
    y = -dep*.5
    b.block(0,.231,1.267,w,dep-.462,3.136,limestone)
    b.block(0,0,2.016,w,dep,1.614,limestone)
    for i in range(8):
        x = ((i+.5)/8-.5)*w
        lancet(b,x,y+.024,.061,.673,1.071,shade,trim=corbel,band=.091)
        b.block(x-.41,y-.097,.544,.158,.391,1.363,corbel)
        b.block(x-.41,y-.173,.864,.241,.347,.093,grey)
        b.block(x-.41,y-.187,.096,.25,.311,.294,sand)
        lancet(b,x,y-.013,1.666,.374,.741,panes[(i+2)%9],trim=ivory,bars=2)
    b.block(w*.5-.067,y-.097,.562,.147,.393,1.331,corbel)
    for s in (-1,1):
        b.block(0,y*s,2.801,w,.196,.121,corbel)
        for i in range(23):
            b.block(w*((i+.5)/23-.5),y*s,2.933,.177,.236,.271,limestone)
        pts = [(-w*.5,y*s,2.731),(w*.5,y*s,2.731),(w*.5,0,4.286),(-w*.5,0,4.286)]
        panel(b,pts if s>0 else pts[::-1],tile)
        for i in range(39):
            x = w*((i+.5)/39-.5)
            b.tube((x,y*s,2.731),(x,0,4.287),.023,red,n=4)
        x = w*.5*s
        pts = [(x,y,2.74),(x,-y,2.74),(x,0,4.327)]
        panel(b,pts if s>0 else pts[::-1],limestone)
        for j in (-1,1):
            b.tube((x,y*j,2.719),(x,0,4.327),.083,corbel,n=6)
    # Slender octagonal bell turret, open timber lantern and weather vane.
    x,d = -2.989,-1.166
    lathe(b,x,d,[(.946,.361),(1.416,.414),(1.61,.367),
                 (4.726,.361),(5.014,.491)],corbel,8,pi/8)
    for i in range(8):
        a = i*pi/4
        u,v = x+.337*cos(a),d+.337*sin(a)
        b.vertical(u,v,4.263,4.746,.069,dark,n=6)
        b.vertical(u,v,5.417,5.947,.046,green,n=5)
    lathe(b,x,d,[(4.983,.579),(5.076,.581),(5.361,.359),
                 (5.464,.447)],lead,8,pi/8)
    lathe(b,x,d,[(5.893,.436),(5.97,.46),(6.219,.286),
                 (6.383,.101),(6.447,.206),(6.571,.126),(6.797,.044)],copper,8)
    b.vertical(x,d,5.489,5.741,.146,iron,.081,n=8)
    old_thomas(b,x,d,6.727)
    raekoda.finish(b,*hall,street_z(*hall),hall_axis)
    wash('Raekoda',(12.271,11.499,2.887),(12.66,14.267,3.776),77,3.861)


gate_x,gate_d,gate_axis,_ = wall_frame(2)


def gate(y):
    return rotate(gate_x,gate_d,gate_axis,0,y)


# The approach is straight where the three paths pass under the wall.
turns = ((-4.63,-119.),(-4.17,-107.),(-4.,-91.),(1.821,-78.),(2.17,-69.),
         (-4.14,-59.),(-3.62,-52.),(1.771,-41.),(2.526,-32.742),(-2.223,-25.08),
         (-2.546,-21.4),(-.79,-17.094),(1.357,-12.674),(1.428,-9.427),
         gate(-6.1),gate(-3.7),gate(0),gate(3.4),gate(8.4),gate(12.))


def avenue(d):
    for i,((x,v),(u,w)) in enumerate(zip(turns,turns[1:])):
        if d<=w:
            a,b = turns[max(0,i-1)]
            p,q = turns[min(len(turns)-1,i+2)]
            l,r = (u-a)/(w-b),(p-x)/(q-v)
            t = (d-v)/(w-v)
            return (x+(u-x)*ease(t)+(w-v)*t*(1.-t)*(l*(1.-t)-r*t))
    return turns[-1][0]


def heading(d):
    return atan2(avenue(d-.025)-avenue(d+.025),.05)


def along(d,offset):
    return rotate(avenue(d),d,heading(d),offset,0)


def intersects(one,two,margin=.142):
    """Separating axes for the plots, ramparts and curving right of way."""
    x,d,w,dep,a = one
    u,v,width,depth,b = two
    dx,dy = x-u,d-v
    if abs(dx)>10 or abs(dy)>10:
        return False
    c,s = abs(cos(a-b)),abs(sin(a-b))
    for h,k,half,side,angle in ((w,width*c+depth*s,dep,depth*c+width*s,a),
                                 (width,w*c+dep*s,depth,dep*c+w*s,b)):
        if 2.*abs(dx*cos(angle)+dy*sin(angle))>h+k+2.*margin:
            return False
        if 2.*abs(dy*cos(angle)-dx*sin(angle))>half+side+2.*margin:
            return False
    return True


def landmarks():
    result = [(*rotate(*oleviste,church_axis,.233,2.871),4.376,7.916,church_axis),
              (*hall,6.803,3.146,hall_axis)]
    for i,(x,d) in enumerate(towers):
        extent = 2.*silhouettes[i][0]+.261
        result.append((x,d,extent,extent,0.))
        if i:
            a,b,angle,w = wall_frame(i-1)
            result.append((a,b,w,1.819,angle))
    for i in range(-112,9,2):
        result.append((avenue(i),i,4.514,3.226,heading(i)))
    return result


facades = ('white','rose','cream','white','sage','ochre','blue','cream',
           'redbrick','terracotta','stone','white','ochre','white')
rooftops = (red,tile,tile,rust,burnt,'redtile','tile',red,red,'slate',tile)
upper = District('Toompea',35,.013,spaced_dormers=True)
inner = District('Vanalinn',151,.067,spaced_dormers=True)
merchants = District('Lai ja Pikk',912,.153,spaced_dormers=True)
harbour = District('Sadama',711,.251)


def high_gable(region,foot,z,h,rise,wall,stepped):
    x,d,w,dep,a = foot
    b = city_parts()
    f = -.5*dep-.041
    trim = ivory if wall=='white' else lime
    if stepped:
        for j in range(5):
            height = rise*(j+.879)/5
            width = (1.001-j*.196)*w
            b.block(0,f,h+height-.104*rise,width,.104,.252*rise,wall)
            for s in (-1,1):
                b.block((.459-j*.098)*w*s,f,h+height+.027*rise,.126*w,.14,.038*rise,trim)
    else:
        for s in (-1,1):
            b.tube((.504*w*s,f,h),(0,f,h+rise),.042,trim,n=4)
    # Door to the loft with a projecting oak lifting beam.
    pane(b,0,f-.066,h+.092*rise,.164*w,.369*rise,sash)
    b.block(0,f-.084,h+.314*rise,.02,.023,.441*rise,oak)
    b.block(0,f-.129,h+.647*rise,.058,.356,.071,dark)
    pane(b,0,f-.068,h+.767*rise,.091*w,.143*rise,shade)
    for s in (-1,1):
        pane(b,.218*w*s,f-.063,h+.094*rise,.062*w,.183*rise,shade)
    region.finish(b,x,d,z,a)


def building(foot,h,rise,style,r):
    x,d,w,dep,a = foot
    region = harbour if d>24 else merchants if d>11 else inner if d>-10 else upper
    floors = max(1,round(h/(.914 if d>15 else 1.153)))
    wall = r.choice(facades)
    roof = r.choice(rooftops)
    z = street_z(x,d)-(.117 if d>5 else .039)
    region.house(x,d,z,w,dep,h,floors,wall,roof,a,style=style,rise=rise,
                 dormers=d<23 and r.random()<.616,chimneys=r.choice((1,1,1,2)),
                 trim=lime if r.random()<.67 else ivory)
    if style=='front' and -101.<d<23.:
        variant = r if d>-68. else Random(round(x*1282+d*968))
        high_gable(region,foot,z,h,rise,wall,variant.random()<.313)
    if d<-2. and abs(x)<27. or (abs(x)<14. and d<15.):
        details(region,foot,z,h,floors,rise,style,roof)


def colonnade(plots,seed,y,x0,x1,angle,scale):
    r = Random(seed)
    x = x0
    while x<x1:
        w = r.uniform(1.91,3.297)*scale
        dep = r.uniform(2.13,2.981)*scale
        u = x+w*.5
        d = y+(u-(x0+x1)*.5)*sin(angle)+r.uniform(-.23,.19)
        a = angle+r.uniform(-.07,.07)
        x += w+r.uniform(.27,.613)
        candidate = (u,d,w,dep,a)
        if d+1.627>min(coast(u-w*.5),coast(u+w*.5)):
            continue
        if any(intersects(candidate,other) for other in plots):
            continue
        h = r.uniform(1.917,3.167)*scale
        rise = r.uniform(1.081,1.793)*scale
        style = r.choice(('front','front','gable','gable','gable','hip'))
        if d>21.:
            h *= .913+.187*sin(.274*u+.411*d)
            rise *= .961+.141*cos(d+.749*u)
        if abs(u-2.8)<4.367 and 5.<d<15.:
            h,rise = h*.579,rise*.673
        if abs(u-14.1)<5.36 and 5.<d<13.:
            h,rise = h*.714,rise*.716
        if (-18.4<u<-12. and -17.<d<-.7) or (17.9<u<24.7 and -8.<d<4.):
            h,rise = h*.57,rise*.623
        if -10.<u<-4. and -30.<d<-18.:
            h,rise = h*.671,rise*.786
        plots.append(candidate)
        building(candidate,h,rise,style,r)


def old_town(plots):
    group('11  •  Vanalinn')
    for i,(d,x0,x1,a,k) in enumerate((
            (4.78,-26.,-8.,-.257,1.),(6.3,-8.,6.,.251,.916),(9.43,4.,21.,.157,.934),
            (12.77,19.,27.,.271,.833),(9.704,-24.,-3.,-.216,.913),
            (13.917,-29.,-1.,.061,.973),(17.481,-33.,-7.,.103,.807),
            (17.626,-9.,21.,-.147,.916),(17.433,20.,29.,.069,.941),
            (20.863,-23.,11.,.119,.91),(21.11,11.,41.,-.034,.843),
            (24.771,-15.,21.,.091,.813),(24.318,21.,42.,.017,.762),
            (27.617,-27.,-3.,-.136,.787),(27.419,-6.,32.,.043,.753),
            (30.283,-37.,39.,.012,.697),(33.33,-11.,14.,.053,.629),
            (10.283,-42.,-25.,.147,1.071),(15.56,-38.,-29.,-.322,1.061),
            (18.042,-36.,-21.,-.073,.887),(22.715,-41.,-14.,.161,.816),
            (25.917,-42.,-23.,.018,.742),(17.417,31.,41.,-.174,1.))):
        colonnade(plots,459+i,d,x0,x1,a,k)


def street_level(d,offset,h):
    x,y = along(d,offset)
    return (x,y,street_z(x,y)+h)


def paving():
    group('12  •  Väike-Kloostri')
    b = city_parts()
    # Paved town behind the park. It comes up to the inner face of the wall.
    for i in range(-83,83):
        x = i*.53
        def edge(u,j):
            start = .476+3.941*ease((u+4.231)/10.)
            d = start+(coast(u)-start)*j/12.
            return (u,d,street_z(u,d)+.016)
        for j in range(12):
            panel(b,[edge(x,j),edge(x+.53,j),edge(x+.53,j+1),edge(x,j+1)],street)
    b.draw('Ground cover • Pikk',0,0,0)
    b = city_parts()
    pavement = ((-2.11,-1.159,limestone),(-1.159,-1.099,ivory),
                (-1.099,1.099,'stone'),(1.099,1.159,ivory),(1.159,2.11,limestone))
    for i in range(-570,38):
        v,w = i*.2,(i+1)*.2
        for low,high,m in pavement:
            panel(b,[street_level(v,low,.031),street_level(v,high,.031),
                     street_level(w,high,.031),street_level(w,low,.031)],m)
    b.draw('Ground cover • Nunne',0,0,0)
    r = Random(744)
    b = city_parts()
    palette = ('998678','8b8078','988874','ae997f','8d8178','afa393',
               'b4a190','998b84','b6a38e','a9a29a','8d8885')
    for i in range(-759,48):
        v = i*.15
        shift = (i%2)*.098
        for j in range(-5,6):
            u = j*.197+shift
            width = r.uniform(.159,.196)
            q = u+width*.5
            l = u-width*.5
            h = r.uniform(.036,.044)
            pts = [street_level(v+.006,l,h),street_level(v+.006,q,h),
                   street_level(v+.143,q,h),street_level(v+.143,l,h)]
            panel(b,pts,r.choice(palette))
    b.draw('Ground cover • Munakivid',0,0,0)


def gardens(plots):
    group('13  •  Toompea nõlv')
    for i,(y,x0,x1,angle,k) in enumerate((
            (5.84,-37.,-25.,.146,1.21),(2.11,-39.,-23.,.261,1.13),
            (-2.63,-38.,-17.,-.127,1.18),(-6.614,-34.,-17.,.194,1.16),
            (-11.33,-37.,-15.,-.181,1.14),(-16.77,-32.,-12.1,.268,1.14),
            (4.761,24.,42.,-.211,1.26),(.111,21.,37.,.191,1.09),
            (-5.483,18.,38.,-.186,1.137),(-10.412,11.,39.,.173,1.074),
            (-15.175,9.,31.,-.146,1.11),(-20.14,7.,32.,.216,1.173),
            (-20.87,-34.,-13.,-.182,1.196),(-27.72,-31.,-9.,.224,1.234),
            (-25.97,4.,32.,-.241,1.219),(-31.43,12.,31.,-.126,1.313),
            (-33.82,-31.,-2.,.179,1.314),(-37.673,8.,34.,.199,1.271),
            (-39.45,-33.,-3.,.264,1.191),(-44.841,8.,31.,-.296,1.26),
            (-46.25,-31.,-7.,-.17,1.248),(-51.6,-25.,-11.,-.214,1.218),
            (-50.719,1.,26.,.187,1.204),(-57.1,1.,26.,.177,1.211),
            (-58.7,-28.,-11.,.101,1.206),(-64.83,-24.,23.,.048,1.228),
            (-73.84,6.,24.,.195,1.09),(-71.2,-26.,-3.,-.212,1.263),
            (-79.87,-22.,19.,.073,1.196),(-86.991,2.,21.,0,1.22),
            (-85.33,-22.,-7.,-.191,1.21),(-93.,-17.,19.,.126,1.231),
            (-99.03,-16.,18.,-.079,1.21))):
        colonnade(plots,1182+i,y,x0,x1,angle,k)


palette = {
    'oak': ('1b3322','2d441c','4d6422','798435','a8a637'),
    'lime': ('294020','476126','70852b','96a12c','b6be3c'),
    'birch': ('3c4c21','666d29','8c9236','b1b542','d8c347'),
    'rose': ('922134','c0354c','eb576c','f68c86','ffbc9c'),
    'bush': ('173227','264024','3a5620','607c23','8b9d2c'),
    'spirea': ('b98d69','d8ab7b','f1d297','fff0c6','fffbe4'),
    'lilac': ('542f6a','884f8d','b376ae','e897cb','ffc8e7')}
for values in palette.values():
    for color_code in values:
        foliage('Toompea '+color_code,color_code)


def pigment(kind,i):
    return 'Toompea '+palette[kind][i]


def leaves(b,r,p,kind,w,h,detail):
    """A round mass, then loose sprays extending from the lit edge."""
    rows = []
    for j,(z,t) in enumerate(((-.873,.416),(-.137,.941),(.564,.756),(.912,.331))):
        row = []
        for i in range(6):
            a = (i+.433*j)*pi/3
            radius = w*t*r.uniform(.813,1.252)
            row.append(p+Vector((radius*cos(a),radius*sin(a),h*(z+r.uniform(-.114,.109)))))
        rows.append(row)
    rings(b,rows,pigment(kind,r.choice((0,1,1,2,2))))
    for i in range((11,32,84)[detail]):
        z = r.uniform(-.971,1.)
        a = 2.399*i+r.uniform(-.383,.179)
        t = sqrt(1.-z*z)
        end = Vector((w*t*cos(a),w*t*sin(a),h*z))*r.uniform(.914,1.179)
        mid = p+end*.813+up*h*.142
        side = Vector((-.257*w*sin(a),.257*w*cos(a),.142*h*sin(a*3.79)))
        step = r.choice((0,1,1,2,2,3)) if z<-.057 else r.choice((1,2,2,3,3,4))
        panel(b,[p+end*.353,mid-side,p+end,mid+side],pigment(kind,step))
        if detail>0:
            for j in range(detail):
                q = p+end*.911+side*(j-.721)
                tip = q+end*r.uniform(.116,.472)
                t = (q+tip)*.5+up*h*.061
                scale = side*r.uniform(.197,.364)
                panel(b,[q,t-scale,tip,t+scale],pigment(kind,min(4,step+(i+j)%2)))


def tree(x,d,h,kind,detail):
    r = Random(round(x*1841+d*483+h*221))
    b,c = city_parts(),city_parts()
    slender = kind=='birch'
    bark = grey if slender else dark
    root = Vector((.023*h,-.021*h,.391*h))
    b.tube((0.,0.,-.073),root,.042*h,bark,.027*h,n=7)
    c.tube(root,(.013*h,.022*h,.846*h),.024*h,bark,.006*h,n=6)
    n = (7,11,17)[detail]
    for i in range(n):
        f = i/(n-1)
        a = i*2.399+r.uniform(-.273,.226)
        ray = Vector((cos(a),sin(a),0.))
        rad = h*(.147 if slender else .224)*r.uniform(.863,1.16)
        reach = rad*(1.+.236*sin(pi*f)-.797*f**3)
        p = ray*reach+up*h*(.447+.413*f+r.uniform(-.044,.058))
        start = root*r.uniform(.919,1.021)
        fork = start.lerp(p,.573)-up*h*.046
        if detail:
            c.tube(start,fork,.014*h,bark,.008*h,n=5)
            c.tube(fork,p,.009*h,bark,.004*h,n=4)
        else:
            c.tube(start,p,.012*h,bark,.005*h,n=4)
        w = h*r.uniform(.127,.183)
        leaves(c,r,p,kind,w*(.813 if slender else 1.12),w*1.197,detail)
        if detail==2 and i%3==0:
            q = p+ray*h*.087-up*h*.064
            c.tube(fork,q,.007*h,bark,.003*h,n=4)
            leaves(c,r,q,kind,w*.636,w*.772,detail-1)
    if d>7.:
        region = harbour if d>22 else merchants if d>12 else inner
        for part in (b,c):
            part.slots = {region.tone(m):i for m,i in part.slots.items()}
    z = street_z(x,d)
    b.draw('Toompea • Tüved',x,d,z)
    ob = c.draw('Linden canopy • Toompark',x,d,z)
    ob['breeze'] = .421 if detail==2 else .296


def courtyard_tree(plots,x,d,h,kind):
    # The stepped gables turn their whole broad face to the street.
    # Allow for the mature canopy, including the flank of each roof.
    if d>=-19.:
        return x,d,h
    spread = .66 if kind=='birch' else .854
    for scale in (1.,.821,.659,.498):
        width = h*scale*spread
        for j in range(17):
            r = 0. if j==0 else h*(.239 if j<=8 else .431)
            a = (j-1)*pi*.25
            u,v = x+r*cos(a),d+r*sin(a)
            parcel = (u,v,width,width,0.)
            if not any(intersects(parcel,p,.06) for p in plots):
                return u,v,h*scale
    return None


def trees(plots):
    group('14  •  Toompark')
    for x,d,h,kind,detail in (
            (-10.371,-4.51,2.617,'oak',2),
            (-11.743,-2.66,2.14,'lime',1),
            (-6.713,-5.562,1.67,'birch',2),
            (0.576,-1.407,2.198,'oak',2),
            (3.431,-1.777,2.127,'lime',2),
            (5.974,2.175,1.413,'birch',1),
            (9.07,0.293,3.348,'oak',2),
            (-4.551,8.97,3.751,'oak',1),
            (-7.61,10.621,3.44,'birch',1),
            (8.467,12.237,3.14,'lime',1),
            (12.486,2.219,2.83,'lime',1),
            (16.271,2,3.182,'birch',1),
            (17.763,2.17,2.69,'oak',1),
            (21.77,6.572,3.177,'lime',1),
            (-16.1,-1.253,3.16,'oak',1),
            (-20.13,2.562,3.178,'lime',1),
            (-24.814,7.517,3.367,'birch',1),
            (-8.235,-11.663,3.917,'lime',2),
            (-5.78,-14.427,2.836,'oak',2),
            (-5.953,-8.33,1.817,'oak',2),
            (6.132,-9.081,3.781,'birch',2),
            (9.773,-7.222,2.936,'lime',1),
            (3.313,-16.688,3.643,'oak',2),
            (8.318,-14.173,4.71,'lime',2),
            (1.573,-22.834,4.216,'lime',2),
            (-7.588,-20.19,3.707,'oak',2),
            (-4.516,-29.621,3.911,'lime',2),
            (6.413,-31.357,4.483,'oak',2),
            (2.917,-25.941,3.218,'birch',1),
            (7.11,-36.1,4.253,'birch',2)):
        tree(x,d,h,kind,detail)
        plots.append((x,d,h*.43,h*.43,0.))
    proposals = plots.copy()
    r = Random(143)
    for low,high,amount,ext,small,tall in (
            (7.6,32.,151,37.,2.261,3.497),(-21.,3.,81,29.,2.31,4.873),
            (-54.,-19.,112,26.,2.519,4.916),(-101.,-51.,104,19.,2.834,4.87)):
        for _ in range(amount):
            x,d,h = r.uniform(-ext,ext),r.uniform(low,high),r.uniform(small,tall)
            if d>coast(x)-1.023 or (abs(x)<10. and -24.<d<7.):
                continue
            span = h*.241
            plot = (x,d,span,span,0.)
            if any(intersects(plot,p) for p in proposals):
                continue
            detail = int(-98.<d<6. and abs(x)<16.)
            kind = r.choice(('oak','oak','birch','lime'))
            if .021<x<3.17 and 8.<d<14.:
                h *= .421
            proposals.append((x,d,h*.56,h*.56,0.))
            spot = courtyard_tree(plots,x,d,h,kind)
            if spot is not None:
                u,v,height = spot
                tree(u,v,height,kind,detail)
                plots.append((u,v,height*.56,height*.56,0.))


def lantern(d,side):
    b = city_parts()
    x,y = along(d,side*1.951)
    lathe(b,0,0,[(0,.103),(.116,.103),(.189,.063),(.311,.061),
                 (.363,.042),(1.289,.031),(1.334,.091)],iron,8)
    lathe(b,0,0,[(1.321,.084),(1.357,.113),(1.631,.154)],light,6)
    for i in range(6):
        a = i*pi/3
        b.tube((.113*cos(a),.113*sin(a),1.349),(.158*cos(a),.158*sin(a),1.657),.014,iron,n=4)
    lathe(b,0,0,[(1.621,.171),(1.674,.19),(1.797,.029),(1.874,.022)],iron,6)
    b.draw('Toompark • Latern',x,y,.029)
    wash('Jalgrada',(x,y,1.182),(x,y,0.),8.63,1.181,'ffbc62')


def bench(d,side):
    x,y = along(d,side*2.034)
    b = city_parts()
    for i in range(4):
        b.block(0,(i-1.5)*.052,.167,1.02,.047,.039,oak)
    for i in range(3):
        b.block(0,.096+.013*i,.248+.054*i,1.02,.034,.046,'bottle')
    for s in (-1,1):
        u = s*.397
        b.block(u,0,.144,.041,.244,.027,iron)
        for y0 in (-.083,.083):
            b.tube((u,y0*1.39,0),(u,y0,.168),.021,iron,n=5)
        b.tube((u,.059,.138),(u,.132,.387),.019,iron,n=5)
    b.draw('Toompark • Pink',x,y,.023,heading(d)-side*pi*.5)


def walking():
    group('15  •  Teel')
    for i,d in enumerate((-3.927,-6.411,-11.17,-17.81,-22.942,-29.162,-34.513,
                          -40.869,-48.943,-56.104,-64.377,-71.612,-79.361,-86.971,-93.411)):
        lantern(d,1 if i%2 else -1)
    for d,s in ((-2.783,-1),(-8.74,1),(-12.728,-1),(-15.317,1),(-19.,-1),
                (-24.931,1),(-32.6,1),(-41.2,-1),(-51.267,1),(-67.237,-1),(-78.614,-1)):
        bench(d,s)
    people = [(0.273,.155,2),(-2.227,-.323,2),(-3.75,1.496,1),(-5.689,.024,3),
              (-8.768,-1.501,1),(-10.115,1.387,2),(-14.39,.417,1),(-16.76,-.198,3),
              (-20.293,1.47,2),(-22.617,.141,1),(-25.39,-1.391,1),(-29.59,-.776,2),
              (-34.1,.61,3),(-36.718,-1.336,1),(-44.935,.341,2),(-45.93,1.37,1),
              (-52.319,-1.612,2),(-54.831,.411,2),(-62.161,-.177,3),(-67.,1.43,1),
              (-73.91,-1.387,2),(-81.44,.314,2),(-86.421,1.32,1),(-91.384,-.360,3)]
    strollers('Toompark • Jalutajad',711,
              [(*along(d,u),.044,n) for d,u,n in people],
              ('30416d','eff2cc','984341','9ec2c5','4c6c57','db773e','fec941'),.487)


def roof_courses(b,w,dep,s,h,rise,style,roof,r):
    x = w*.5+.04*s
    y = dep*.5+.044*s
    e = h+.008*s
    end = x-min(.86*y,.82*x) if style=='hip' else x
    count = round(rise/.216)
    if style=='front':
        def slope(side,u,t):
            return (side*(x+.008)*(1.-t),u*y,e+rise*t+.014)
        sides = (-1,1)
    else:
        def slope(side,u,t):
            return ((x+(end-x)*t)*u,side*y*(1.-t),e+rise*t+.014)
        sides = (-1,)
    for side in sides:
        for i in range(count):
            low = (i+.143)/count
            high = (i+.364)/count
            for u,v in ((-1.,-.347),(-.347,.379),(.379,1.)):
                pts = [slope(side,u,low),slope(side,v,low),slope(side,v,high),slope(side,u,high)]
                m = lead if roof=='slate' else r.choice((tile,red,rust,tile,'redtile','tile'))
                flip = (style=='front' and side<0)
                panel(b,pts[::-1] if flip else pts,m)
    x0,y0,x1,y1 = (-end,0,end,0) if style!='front' else (0,-y,0,y)
    b.tube((x0,y0,e+rise),(x1,y1,e+rise),.053,roof,n=6)


def details(region,foot,z,h,floors,rise,style,roof):
    """Pane tracery, the painted street door and overlapping courses of clay."""
    x,d,w,dep,a = foot
    b = city_parts()
    r = Random(round(d*349+x*677))
    s = h/floors
    bays = max(2,round(w/(s*.82)))
    width = min(.46*w/bays,.45*s)
    f = -dep*.5-.023*s
    door = r.randrange(bays)
    trim = r.choice((lime,ivory,lime,sash,oak))
    paint = r.choice(('bottle','terracotta',sash,'redbrick','slate'))
    b.block(0,0,.117,w+.047,dep+.067,.214,ivory)
    for j in range(floors):
        low,top = (j+.22)*s,(j+.77)*s
        for i in range(bays):
            u = (i+.5)*w/bays-w*.5
            if j==0 and i==door:
                h0 = .887*s
                b.block(u,f-.044,h0*.5,.736*w/bays,.089,h0,trim)
                b.block(u,f-.092,h0*.471,.613*w/bays,.031,.917*h0,paint)
                pane(b,u,f-.113,.611*h0,.409*w/bays,.217*h0,r.choice((amber,'cool')))
                b.block(u,f-.151,.086,.856*w/bays,.287,.138,limestone)
            else:
                pane(b,u,f,low,.037*s,top-low,trim)
                pane(b,u,f-.004,low+.657*(top-low),width,.031*s,trim)
                if d<-15.:
                    b.block(u,f-.021,low-.027*s,width+.121*s,.092*s,.067*s,trim)
                if d<-29. and r.random()<.297:
                    for sign in (-1,1):
                        pane(b,u+sign*(width*.731+.048),f,low,.392*width,top-low,paint)
    roof_courses(b,w,dep,s,h,rise,style,roof,r)
    region.finish(b,x,d,z,a)


def banner():
    b = city_parts()
    x,d = towers[2]
    b.tube((.83,-1.33,2.843),(1.214,-2.034,2.946),.037,iron,n=6)
    b.tube((.83,-1.33,2.507),(1.214,-2.034,2.941),.027,iron,n=6)
    b.vertical(1.214,-2.034,2.864,3.932,.024,oak,n=6)
    orb(b,1.214,-2.034,3.947,.054,gold)
    b.draw('Nunnatorn • Lipuvarras',x,d,0)
    tricolour('Nunnatorn • Eesti lipp',x+1.214,d-2.034,3.873,1.154,
              ('1862ac','10121b','fffef0'),-.151)


def flowering(x,d,w,h,kind,r):
    b = city_parts()
    p = Vector((0.,0.,.471*h))
    leaves(b,r,p,'bush',w,h*.548,1)
    for j in range(5):
        a = j*2.399+r.uniform(-.571,.411)
        u = sin(a)*w*.761
        v = cos(a)*w*.761
        q = Vector((u,v,r.uniform(.327,.694)*h))
        leaves(b,r,q,'bush',w*.461,h*.369,0)
    if kind:
        for i in range(14):
            a = i*2.399+r.uniform(-.238,.214)
            t = r.uniform(.24,1.12)
            h0 = h*(1.213-.763*t*t+r.uniform(-.14,.137))
            q = Vector((w*t*cos(a),w*t*sin(a),h0))
            for j in range(5):
                theta = j*pi*.4+a
                ray = Vector((cos(theta),sin(theta),r.uniform(-.3,.8)))
                n = Vector((-sin(theta),cos(theta),r.uniform(-.4,.6)))
                width = w*r.uniform(.124,.224)
                center = q+ray*width
                panel(b,[q-up*width*.414,center-n*width*.691,q+ray*width*1.794,
                         center+n*width*.691],pigment(kind,r.choice((1,2,2,3,3,4))))
    ob = b.draw('Quayside planting • Roosid',x,d,street_z(x,d))
    ob['breeze'] = .239


def flowerbeds(plots):
    group('16  •  Tornide väljaku aed')
    r = Random(1271)
    for i,(start,end,side,kind) in enumerate((
            (-4.276,-7.184,-1,'rose'),(-4.013,-7.73,1,'spirea'),(-8.017,-11.82,-1,'lilac'),
            (-11.187,-14.63,1,'rose'),(-13.247,-19.22,-1,'spirea'),(-18.284,-21.26,1,'lilac'),
            (-22.739,-26.867,-1,'rose'),(-25.189,-28.639,1,'spirea'),
            (-32.514,-36.313,-1,'lilac'),(-36.371,-42.723,1,'rose'),
            (-39.21,-42.248,-1,'spirea'),(-47.094,-53.712,1,'rose'),
            (-54.227,-57.873,-1,'lilac'),(-59.36,-63.694,1,'spirea'),
            (-63.102,-68.779,-1,'rose'),(-72.164,-74.717,1,'lilac'),
            (-78.138,-82.478,-1,'spirea'),(-83.471,-87.079,1,'rose'),
            (-89.651,-96.313,-1,'spirea'))):
        n = round(abs(start-end)/.487)
        for j in range(n):
            t = j/n
            x,d = along(start+t*(end-start),side*r.uniform(2.48,2.771))
            if any(intersects((x,d,.34,.34,0.),plot,.021) for plot in plots):
                continue
            h = r.uniform(.294,.673)
            flowering(x,d,r.uniform(.343,.523),h,kind if j%4 else None,r)
    for center,d0,w,n in ((-9.6,-5.014,3.64,9),(-6.734,-5.433,1.86,5),
                          (1.722,-.793,3.14,7),(5.386,1.897,4.27,11),
                          (9.616,-.147,5.34,13),(-11.7,-6.084,4.74,9),
                          (15.71,1.617,4.58,9),(-18.12,-1.76,5.,9)):
        for j in range(n):
            x = center+w*(j/n-.5)
            d = d0+r.uniform(-.4,.55)
            m = r.choice((None,None,'spirea','rose','lilac'))
            flowering(x,d,r.uniform(.431,.733),r.uniform(.391,.944),m,r)


def squares(plots):
    group('17  •  Hoovid')
    r = Random(481)
    # Doorsteps meet the main lane along the shared lanes between the houses.
    b = city_parts()
    for x,d,w,dep,a in plots[len(landmarks()):]:
        if d>=1.314:
            continue
        z = r.uniform(.004,.011)
        outline = [(*rotate(x,d,a,u*w,v*dep),z)
                   for u,v in ((-.77,-1.04),(.77,-1.04),(.77,.81),(-.77,.81))]
        panel(b,outline,street)
    for i,(x0,x1,y,width) in enumerate(((-38.,-17.,-8.071,1.779),(17.,36.,-8.163,1.973),
            (-32.,-2.,-19.4,1.417),(-2.,31.,-18.98,1.621),(-36.,-2.,-24.3,2.117),
            (-3.4,33.,-24.46,1.942),(-33.,3.,-30.331,1.821),(1.7,31.,-31.568,1.379),
            (-31.,29.,-41.236,2.161),(-26.,28.,-47.2,1.761),(-27.,26.,-55.1,1.76),
            (-21.,32.,-61.831,1.71),(-20.,16.,-67.811,1.862),(-22.,21.,-76.81,1.773),
            (-18.,19.,-82.983,1.846),(-17.,7.,-89.782,1.717),(-13.,14.,-96.271,1.918))):
        for j in range(36):
            def alley(t,side):
                x = x0+(x1-x0)*t/36
                d = y+.926*sin(.217*x+i*1.278)+side*width*.5
                return x,d,.013
            panel(b,[alley(j,-1),alley(j+1,-1),alley(j+1,1),alley(j,1)],street)
    b.draw('Ground cover • Hoovid',0,0,0)
    b = city_parts()
    for x,d,w,dep,a in ((-4.792,-40.628,11.217,6.187,.161),(3.317,-61.913,10.061,4.439,.139),
                        (-3.433,-83.746,8.169,5.126,.117),(4.336,-18.933,7.918,3.873,-.041)):
        nx = round(w/.372)
        ny = round(dep/.277)
        for j in range(ny):
            for i in range(nx):
                u = w*((i+.5+.5*(j%2))/nx-.5)
                v = dep*((j+.5)/ny-.5)
                h = r.uniform(.017,.024)
                pts = [(*rotate(x,d,a,u+.481*w*m/nx,v+.47*dep*n/ny),h)
                       for m,n in ((-1,-1),(1,-1),(1,1),(-1,1))]
                panel(b,pts,r.choice(('b7a390','a89380','b7a390','bca992','c9ba9d','a29788')))
    b.draw('Ground cover • Kohvik',0,0,0)


def parasol(x,d,k,a,paint):
    b = city_parts()
    b.vertical(0,0,0,.133*k,.091*k,iron,.071*k,n=8)
    b.vertical(0,0,.029*k,1.318*k,.021*k,oak,n=8)
    b.vertical(0,0,.291*k,.341*k,.297*k,oak,n=14)
    for j in range(4):
        angle = pi*.5*j
        u,v = .461*k*cos(angle),.461*k*sin(angle)
        b.vertical(u,v,0,.147*k,.042*k,iron,n=5)
        b.vertical(u,v,.143*k,.174*k,.147*k,paint,n=8)
        b.vertical(1.23*u,1.23*v,.152*k,.374*k,.024*k,oak,n=5)
    for j in range(12):
        color = paint if j%2 else lime
        t = [((j+i)*pi/6) for i in range(2)]
        rim = [(.874*k*cos(theta),.874*k*sin(theta),1.074*k) for theta in t]
        panel(b,[*rim,(0,0,1.306*k)],color)
        fringe = [(u,v,z-.103*k) for u,v,z in rim]
        panel(b,[*fringe,*rim[::-1]],color)
        b.tube(rim[0],(0,0,1.306*k),k*.009,ivory,n=4)
    b.draw('Vanalinn • Suvekohvik',x,d,.024,a)


def kiosks():
    for x,d,k,m in ((-7.163,-39.877,.911,'linen'),(-4.911,-39.672,.861,'linen'),
                    (-2.237,-39.41,.91,'linen'),(-1.824,-41.621,.928,'linen'),
                    (1.501,-61.787,.923,'terracotta'),(3.143,-62.573,.867,'terracotta'),
                    (5.128,-61.584,.977,'terracotta'),(5.847,-18.091,.934,'linen'),
                    (7.721,-18.297,.93,'linen'),(-4.963,-84.524,.916,'bottle')):
        parasol(x,d,k,.411*x,m)
    strollers('Toompea • Kohvikud',613,[
        (-6.182,-41.119,.026,2),(-2.47,-40.814,.026,2),(-.261,-41.633,.026,1),
        (.293,-63.714,.027,3),(4.246,-62.667,.026,2),(6.67,-19.118,.026,2),
        (-4.19,-83.77,.024,2)],('3d6a68','ed6d43','29527a','ffce47','fdf3d9'),.479)
    r = Random(167)
    for x,d in ((-8.43,-40.33),(-7.437,-41.328),(-4.146,-41.957),(-.747,-38.446),
                (1.851,-63.463),(3.872,-63.183),(6.611,-62.914),
                (4.437,-18.812),(6.17,-20.361),(-3.971,-83.313),
                (-4.138,-44.262),(-3.421,-44.129),(-2.841,-44.267),
                (-5.397,-45.762),(-5.493,-46.291),(-5.33,-46.943),
                (-2.639,-81.362),(-2.343,-80.991),(-2.017,-80.716)):
        flowering(x,d,.441,.621,r.choice(('rose','lilac','spirea')),r)
    for x,d in ((-3.821,-40.53),(3.129,-62.05),(-4.68,-84.),(6.46,-19.41)):
        wash('Vabaõhukohvik',(x,d-.731,2.377),(x,d,0.),28.62,2.134,'ffb46c')


landscape()
walls()
church()
shipping()
town_hall()
plots = landmarks()
old_town(plots)
paving()
gardens(plots)
squares(plots)
trees(plots)
walking()
banner()
flowerbeds(plots)
kiosks()
