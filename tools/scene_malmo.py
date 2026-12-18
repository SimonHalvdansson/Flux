"""Västra Hamnen, Malmö, with the Sound beyond the canal.

Tower and neighbourhood share an architectural scale. The distance out to
the Øresund crossing is compressed, with a separate scale for the bridge.
Position, railings, paths and planting follow the same two bank splines.
"""
from math import atan2, hypot, radians
from random import Random
from civic import frieze, lathe, rings, strollers
from city_districts import District, ridge
from hillside import aim_camera, color, foliage, key, moments

pitch = 9.25
distance = 1.54*focus
angle = radians(pitch)
aim_camera(xyz(0,-distance*cos(angle),5.22+distance*sin(angle)),pitch,403)
site_x,site_d = -3.009,4.911
sea = -.537
front = -121.
outlet = 31.5
horizon = 72.78


def ease(t):
    x = min(1.,max(0.,t))
    return x*x*(3.-2.*x)


def panel(b,vs,m):
    b.add(vs,[tuple(range(len(vs)))],m)


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)


def wire(b,vs,r,m,n=5):
    for p,q in zip(vs,vs[1:]):
        b.tube(p,q,r,m,n=n)


def orb(b,x,d,z,r,m,n=7):
    lathe(b,x,d,[(z+t*r,s*r) for t,s in ((-1.,.12),(-.519,.87),(.116,1.),
                                          (.719,.677),(.981,.166))],m,n)


def lamp_at(name,p,q,watts,radius,col='ffcc87'):
    ob = lamp(name,xyz(*p),watts,radius,col,xyz(*q) if q else None)
    dim = dict(day=.018,dawn=.318,evening=.144,dusk=.787,night=1.)
    for frame,phase in moments:
        key(ob.data,'energy',watts*dim[phase],frame)


pearl = 'Pärlvit'
porcelain = 'Fältspat'
enamel = 'Emalj'
nickel = 'Borstad stål'
marine = 'Havsblå'
glass = 'Himmelspegel'
skyblue = 'Sund'
cobalt = 'Kobolt'
indigo = 'Midnatt'
gold = 'Lykta'
ruby = 'Lanterna'
wood = 'Brygga'
stone = 'Kalksten'
grey = 'Granit'
quay = 'Kaj'
way = 'Kvartersgata'
lawn = 'Sedum'
surface(pearl,'faf8ed',.379,.164,('b4c2c8',(12,11,2.31),.002))
surface(porcelain,'fff9e8',.407,.126,('dde2e6',(11,12,3.12),.002))
surface(enamel,'f2f2ed',.372,.267,('d1d8da',(6,5,11),.002))
surface(nickel,'bed2d8',.297,.558,('69798a',(8,6,.57),.003))
surface(marine,'496373',.34,.471,('213343',(7,11,16),.003))
surface(glass,'8bb1c4',.233,.51,('4d7084',(11,8,1.469),.002))
surface(skyblue,'7194ad',.217,.537,('435a6a',(9,10,1.24),.002))
surface(cobalt,'4d7892',.227,.484,('21384a',(9,8,.731),.002))
surface(indigo,'344957',.294,.381,('182638',(9,6,.531),.003))
surface(gold,'ffe1a3',.312,.209,glow=3.467)
surface(ruby,'ff5542',.23,.246,glow=2.614)
surface(wood,'c1946e',.623,texture=('704225',(12,3,.683),.009))
city_bond(surface(stone,'e2d6bf',.782,texture=('ab9985',(12,14,9),.014)),True)
city_bond(surface(grey,'938881',.826,texture=('554d47',(13,16,11),.021)),True)
surface(quay,'dbceb8',.819,texture=('9c9187',(13,13,19),.018))
surface(way,'a29386',.838,texture=('655f5b',(16,17,13),.018))
surface(lawn,'a6a83a',.872,texture=('3b5627',(16,15,8),.029))


def channel(d):
    return .176+3.329*sin(.0559*d+.793)+.916*cos(.112*d-1.384)


def radius(d):
    # A slightly larger basin at the coast and a reed-lined pool inland.
    return 3.171+1.681*ease((d-17.61)/13.8)+.943*ease((-d-34.)/25.)


def edge(side,d,back=0.):
    return channel(d)+side*(radius(d)+back)


def bearing(side,d,back=0.):
    return atan2(edge(side,d+.1,back)-edge(side,d-.1,back),.2)


def shore():
    for side in (-1,1):
        def bank(i,j):
            d = front+(outlet-front)*j/436
            t = i/128 if side>0 else 1.-i/128
            return xyz(edge(side,d,57.*t),d,0.)
        grid_mesh('Road bed',128,436,bank,quay)
        b = city_parts()
        for j in range(224):
            d = front+(outlet-front)*j/224
            y = front+(outlet-front)*(j+1)/224
            for z0,z1,v,m in ((sea-.156,-.143,0.,grey),(-.144,.012,-.079,stone)):
                lo = [(edge(side,u,v),u,z0) for u in (d,y)]
                hi = [(edge(side,u,v),u,z1) for u in (d,y)]
                panel(b,(lo+hi[::-1])[::-side],m)
                if v:
                    panel(b,(hi+[(edge(side,u,.263),u,z1) for u in (y,d)])[::-side],stone)
                    panel(b,(lo+[(edge(side,u,0),u,z0) for u in (y,d)])[::side],grey)
        a,c = sorted((edge(side,outlet),edge(side,outlet,57.)))
        b.block((a+c)*.5,outlet-.073,-.448,c-a,.151,.89,grey)
        b.block((a+c)*.5,outlet-.07,-.066,c-a,.214,.152,stone)
        b.draw('Sundspromenaden • Mur',0,0,0)


def landscape():
    group('06  •  Öresund')
    shore()
    def waves(i,j):
        # Use the same ripple field in the narrow, sheltered canal and out
        # to sea. Allocate more samples to the channel along the near rows.
        d = front+(horizon-front)*j/834
        t = (i-173.)/173.
        expand = ease((d-22.)/9.44)
        x = channel(d)+t*(8.046+expand*54.12)
        swell = .477*cos(.627*x+.418*d)+.637*sin(.347*x-.477*d)
        chop = .013*sin(5.471*d+1.317*x+swell)+.009*cos(3.913*x-4.528*d)
        a = .018*sin(2.19*d+.387*x+swell)+.008*cos(4.116*d-1.817*x)
        return xyz(x,d,sea+(.8+.19*expand)*(a+chop))
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .019
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .149
    grid_mesh('Inlet',346,834,waves,'Fjord')
    coast = District('Amager',743,.712)
    def lowland(i,j):
        x = (i-146)*.417
        d = horizon-2.128+j*.426+.443*sin(x*.378)+.829*cos(x*.207)
        z = sea-.371+ease(j*.39)*(.47+.066*cos(.773*x-.183*d))
        return xyz(x,d,z)
    grid_mesh('Shore turf',292,13,lowland,coast.tone('687670'))
    ridge('Køge Bugt',391,74.67,-.513,.051,.754,('718579','5e6c72'),trees=26)


# The scale here is independent of the canal. The four pylons taper
# continuously, with symmetrical harps outside the two truss chords.
sound = District('Öresundsbron',364,.151)
bridge_x,bridge_d = 7.647,59.621
crossing = radians(-9.78)
span = 9.463
pier = span*.5
tower_h = 203.5*span/490.
clearance = 57.*span/490.
lane = .344
floodlit = surface('Broljus','566577',.667,glow=.131)
floodlit.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('eef4ff')


def level(u):
    return clearance+.101-.869*ease((abs(u)-pier)/66.842)


def deck(a,c):
    b = city_parts()
    h0,h1 = level(a),level(c)
    def slab(width,z0,z1,m):
        def row(z):
            return [(a,-width,h0+z),(c,-width,h1+z),
                    (c,width,h1+z),(a,width,h0+z)]
        rings(b,[row(z0),row(z1)],m)
    slab(.318,.046,.095,'b8bdba')
    slab(.311,.002,.048,'5e6a76')
    slab(.273,-.111,-.066,'515864')
    for s in (-1,1):
        for i in range(6):
            p = a+i*(c-a)/6.
            q = a+(i+.5)*(c-a)/6.
            t = a+(i+1)*(c-a)/6.
            y = s*.277
            panel(b,[(p,y,level(p)+.021),(p+.061,y,level(p)+.021),
                     (q+.033,y,level(q)-.091),(q-.03,y,level(q)-.091)],'526171')
            panel(b,[(q-.041,y,level(q)-.091),(q+.017,y,level(q)-.091),
                     (t+.031,y,level(t)+.021),(t-.031,y,level(t)+.021)],'566170')
    for j in range(4):
        u = a+(j+.5)*(c-a)*.25
        b.block(u,-.293,level(u)+.124,.057,.049,.052,gold)
    sound.finish(b,bridge_x,bridge_d,sea,crossing)


def pylon(side):
    b = city_parts()
    center = side*pier
    frieze(b,center,0,[(-.08,.683,1.246),(.087,.652,1.226),(.174,.442,1.134)],'47596c')
    b.block(center,0,.58,.247,.912,.209,'7d8590')
    for s in (-1,1):
        y = s*(lane+.087)
        frieze(b,center,y,[(.094,.303,.232),(.66,.231,.191),(1.433,.214,.159),
                           (tower_h,.136,.121)],floodlit)
        b.vertical(center,y,tower_h,tower_h+.048,.031,ruby,n=6)
        for direction in (-1,1):
            for j in range(10):
                delta = .597+j*.448
                x = center+delta*direction
                z = 1.515+.494*delta
                b.tube((center,y-.082*s,z),(x,lane*s,level(x)+.031),
                       .017,'374c63',n=4)
    sound.finish(b,bridge_x,bridge_d,sea,crossing)


def crossing_pier(x):
    b = city_parts()
    h = level(x)-.077
    frieze(b,x,0,[(-.147,.393,.51),(.03,.331,.496),(.111,.183,.393),
                  (h-.071,.147,.383),(h,.163,.568)],'64707b')
    if h>.334:
        b.block(x,0,h-.023,.241,.63,.063,'9da8ac')
    sound.finish(b,bridge_x,bridge_d,sea,crossing)


def bridge():
    group('07  •  Flintrännan')
    for side in (-1,1):
        pylon(side)
        # Keep the main span open, with the first piers at the side spans.
        for i in range(2):
            deck(*sorted((side*pier*i/2,side*pier*(i+1)/2)))
        for i in range(19):
            u = pier+(i+1)*2.847
            deck(*sorted((side*(u-2.847),side*u)))
            if i:
                crossing_pier(u*side)
    for u in (-18.93,-6.75,5.671,21.647):
        x,d = rotate(bridge_x,bridge_d,crossing,u,-.212)
        lamp_at('Farled',(x,d,sea+level(u)-.142),(x,d,sea-.31),
                .726,.23,'ffc979')


base = .444
stack = 1.439
room = .236
cap = base+8*stack+5*room
plan = ((-.817,-.858),(.821,-.858),(.821,.858),(-.817,.858),(-1.497,0.))
bays = (11,12,11,8,8)


def twist(x,d,z):
    a = radians(-63.42)-.5*pi*(z-base)/(cap-base)
    return 1.056*(x*cos(a)-d*sin(a)),1.056*(x*sin(a)+d*cos(a)),z


def plate(z,scale=1.):
    return [twist(x*scale,d*scale,z) for x,d in plan]


def curtain(b,i,z,r):
    """Set the panes into a rotating aluminium skin, one storey at a time."""
    x,d = plan[i]
    y,e = plan[(i+1)%5]
    length = hypot(y-x,e-d)
    nx,nd = (e-d)/length,(x-y)/length
    n = bays[i]
    def pt(t,h,thick=0.):
        return twist(x+(y-x)*t+thick*nx,d+(e-d)*t+thick*nd,z+h)
    def sheet(lo,hi,bot,top,m,t=0.):
        panel(b,[pt(lo,bot,t),pt(hi,bot,t),pt(hi,top,t),pt(lo,top,t)],m)
    paint = pearl if i in (1,4) else porcelain
    start,end = (.044,.207) if i<3 else (.023,.218)
    sheet(0.,1.,0.,start,paint)
    sheet(0.,1.,end,room,paint)
    zone = r.choice((cobalt,indigo,skyblue,'cool',glass))
    for j in range(n):
        lo = (j+(.191 if i<3 else .071))/n
        hi = (j+(.812 if i<3 else .933))/n
        pane = r.choice((zone,zone,zone,skyblue,cobalt,indigo,glass,'cool','smoke'))
        if r.random()<.164:
            pane = r.choice(('amber','honey','curtain'))
        sheet(lo,hi,start,end,pane,-.016)
        sheet(j/n,lo,start,end,paint)
        sheet(hi,(j+1)/n,start,end,paint)
        # Reveal and the sunlit sill, visible even between strips of glass.
        for u in (lo,hi):
            vs = [pt(u,start),pt(u,start,-.016),pt(u,end,-.016),pt(u,end)]
            panel(b,vs if u==lo else vs[::-1],enamel)
        for h in (start,end):
            vs = [pt(lo,h),pt(hi,h),pt(hi,h,-.016),pt(lo,h,-.016)]
            panel(b,vs if h==start else vs[::-1],nickel if h==end else porcelain)
        if i>=3 and not j%3:
            sheet(lo,hi,.081,.093,nickel,-.014)


def torso_segment(index):
    b = city_parts()
    z = base+stack*index
    top = z+5*room
    r = Random(624+index)
    for row in range(5):
        for i in range(5):
            curtain(b,i,z+room*row,r)
    # Slender service storeys sit in shadow, between the nine white units.
    if index:
        rings(b,[plate(z-.24,.91),plate(z-.109,.894),plate(z-.019,.899)],marine)
        for i in range(5):
            x,d = plan[i]
            y,e = plan[(i+1)%5]
            for j in range(1,7):
                t = j/7.
                a,c = .927*(x+(y-x)*t),.927*(d+(e-d)*t)
                b.tube(twist(a,c,z-.237),twist(a,c,z-.011),.014,nickel,n=4)
    rings(b,[plate(z-.124,.921),plate(z-.038,1.019),plate(z+.003)],pearl)
    rings(b,[plate(top-.003),plate(top+.041,1.017),plate(top+.063,.986)],porcelain)
    for x,d in plan[:-1]:
        wire(b,[twist(x,d,z+j*room) for j in range(6)],.023,porcelain,5)
    b.draw('Turning Torso • Fasadelement',site_x,site_d,0)


def spine():
    # Box truss. At each transfer slab a pair of diagonal ties runs back
    # from the projecting steel spine. Short links brace the glazed prow.
    b = city_parts()
    def node(z):
        return twist(-1.764,0.,z)
    for k in range(9):
        z = base+k*stack
        top = z+5*room
        low = z-.245 if k else -.017
        b.tube(node(low),node(top+.025),.055,enamel,n=8)
        for j in range(6):
            h = z+j*room
            for s in (-1,1):
                b.tube(node(h),twist(-1.301,s*.237,h),.012,enamel,n=5)
        for s in (-1,1):
            p = twist(-.811,s*.864,top)
            b.tube(node(top),p,.025,porcelain,n=6)
            b.tube(node(low),p,.024,enamel,n=6)
            b.tube(node(top),twist(-.806,s*.87,low),.017,pearl,n=5)
        orb(b,*node(top),.074,porcelain)
    b.draw('Turning Torso • Rygg',site_x,site_d,0)


def turning_torso():
    group('08  •  Turning Torso')
    b = city_parts()
    b.vertical(0,0,-.03,.481,.811,indigo,n=30)
    for i in range(26):
        a = 2*pi*i/26
        b.vertical(.826*cos(a),.826*sin(a),0.,.403,.029,nickel,n=5)
    b.block(.014,-.772,.142,.531,.394,.274,glass)
    b.block(.014,-.913,.298,1.147,.859,.067,enamel)
    for x in (-.219,0.,.219):
        b.vertical(x,-.983,.007,.266,.017,enamel,n=5)
    b.block(.014,-.984,.13,.408,.019,.257,'honey')
    b.vertical(0,0,cap+.046,cap+.217,.52,pearl,n=24)
    b.vertical(0,0,cap+.212,cap+.231,.531,enamel,n=24)
    for i in range(17):
        a = i*2*pi/17
        b.vertical(.519*cos(a),.519*sin(a),cap+.031,cap+.231,.012,nickel,n=5)
    for x,d in ((.381,-.162),(-.314,.247),(-.234,-.353)):
        b.vertical(x,d,cap+.226,cap+.372,.014,nickel,n=6)
        orb(b,x,d,cap+.375,.019,ruby)
    b.draw('Turning Torso • Entré och krön',site_x,site_d,0)
    for k in range(9):
        torso_segment(k)
    spine()
    for u,v,h in ((-2.571,-1.941,3.746),(1.443,-2.263,4.621),
                  (-2.761,-1.584,8.935),(2.492,-2.647,9.146)):
        lamp_at('Turning Torso',(site_x+u,site_d+v,h-2.731),(site_x,site_d,h),
                31.,1.971,'cce7ff' if u<0 else 'ffe5b8')


clothes = ('efce66','eee2c2','823e30','b7c9cf','5a748d','872b25','3d4e42',
           'f6eeeb','384655','fff3e2','bf782a','60899c','a0523e','d3331f')
footways = ((19.171,.85,.247,marine),(-5.126,1.147,.524,pearl),
            (-29.372,1.533,.374,marine),(-64.637,1.147,.541,enamel),
            (-97.566,1.389,.397,marine))


def footbridge(index,d,width,rise,finish):
    x = channel(d)
    a = -atan2(channel(d+.1)-channel(d-.1),.2)
    span_h = radius(d)*cos(a)+.754
    b = city_parts()
    def z(u):
        return .027+rise*(1.-(u/span_h)**2)
    def row(u,w):
        return [(u,-w,z(u)-.171),(u,w,z(u)-.171),
                (u,w,z(u)-.047),(u,-w,z(u)-.047)]
    # The cambered deck, parapets and timber boards use the same grade.
    rail_z = .346 if index else .29
    segments = 24
    half = .5*width
    span_points = [-span_h+2*span_h*i/segments for i in range(segments+1)]
    rings(b,[row(u,half) for u in span_points],finish)
    for i in range(segments*3):
        p = -span_h+2*span_h*i/(segments*3)
        q = p+2*span_h/(segments*3)-.006
        panel(b,[(p,-half,z(p)),(q,-half,z(q)),(q,half,z(q)),(p,half,z(p))],
              wood if i%5 else 'ab805f')
    for side in (-1,1):
        v = side*half
        for i,u in enumerate(span_points):
            if not i%2:
                b.vertical(u,v,z(u)-.07,z(u)+rail_z,.021,marine,n=5)
        for h,r,m in ((-.046,.047,marine),(.112,.011,nickel),(.224,.011,nickel),
                      (rail_z,.026,wood)):
            wire(b,[(u,v,z(u)+h) for u in span_points],r,m)
        foot = side*(span_h-.912)
        b.block(foot,0,-.326,.311,width+.123,.732,grey)
        b.block(foot,0,.014,.327,width+.174,.107,stone)
    b.draw('Gångbro • Räcke och farbana',x,d,0,a)
    people = []
    r = Random(655+index)
    for j in range(7 if index else 4):
        u = (j-3.112)*span_h*.264
        v = r.uniform(-half*.571,half*.601)
        people.append((*rotate(x,d,a,u,v),z(u),r.choice((1,2))))
    strollers('Gångbro • Promenad',917+index,people,clothes,.301 if index else .241)
    for u in (-span_h*.614,span_h*.614):
        xp,dp = rotate(x,d,a,u,-half)
        lamp_at('Bryggljus',(xp,dp,z(u)-.221),(xp,dp-.213,sea),
                2.146,.301,'ffd189')


def footbridges():
    group('09  •  Gångbroar')
    for i,design in enumerate(footways):
        footbridge(i,*design)


basin = 'Svart granit'
surface(basin,'496576',.103,.607,('1b2834',(8,11,4),.002))


def plaza():
    group('10  •  Lilla Varvsgatan')
    b = city_parts()
    # Shallow black granite pool and causeway to the glazed entrance.
    lathe(b,0,0,[(.009,2.193),(.041,2.174),(.046,2.131)],stone,52,stretch=1.021)
    lathe(b,0,0,[(.049,2.031),(.064,2.011)],basin,52,stretch=1.021)
    lathe(b,0,0,[(.071,1.117),(.083,1.046)],grey,36)
    for i in range(6):
        y = -1.023-i*.211
        b.block(0,y,.054,.693,.206,.071,grey)
        for s in (-1,1):
            b.block(s*.344,y,.069,.043,.206,.037,pearl)
    for i in range(14):
        a = (i-3.17)*pi/7.
        if sin(a)<-.961:
            continue
        x,d = 2.124*cos(a),2.156*sin(a)
        b.vertical(x,d,.034,.166,.033,marine,n=6)
        b.vertical(x,d,.141,.191,.031,gold,n=6)
    for i in range(33):
        a = 2*pi*i/33.
        t = a+.174
        for j in range(4):
            inner = 2.228+.23*j
            outer = inner+.066
            panel(b,[(r*cos(h),r*sin(h),.016)
                     for r,h in ((inner,a),(outer,a),(outer,t),(inner,t))],grey)
    b.draw('Torget • Spegeldamm',site_x,site_d,0)
    lamp_at('Lobby',(site_x,site_d-1.309,.483),(site_x,site_d-2.837,.0),2.83,.441)


def garage():
    b = city_parts()
    b.block(0,0,1.019,3.157,4.367,2.113,indigo)
    for i in range(7):
        z = .129+i*.327
        b.block(0,0,z,3.31,4.512,.083,enamel)
        for s in (-1,1):
            b.block(s*1.644,0,z+.079,.034,4.51,.117,nickel)
    for i in range(24):
        x = (i-11.5)*.137
        for s in (-1,1):
            b.vertical(x,s*2.287,.053,2.181,.024,nickel,n=5)
    for i in range(12):
        for s in (-1,1):
            b.vertical(s*1.681,(i-5.5)*.403,.0,2.137,.038,enamel,n=5)
    b.block(0,0,2.131,3.147,4.368,.066,lawn)
    b.block(-.811,.673,2.279,.981,1.191,.239,pearl)
    b.block(2.676,.417,.634,2.173,.646,.337,glass)
    for z in (.476,.793):
        b.block(2.676,.417,z,2.184,.686,.057,porcelain)
    for i in range(11):
        x = 1.764+.187*i
        b.vertical(x,.081,.436,.796,.014,nickel,n=5)
    b.draw('Turning Torso • Anslutning',site_x-4.326,site_d,0)


brick = 'Tegel'
ochre = 'Bärnsten'
silver = 'Tenn'
claret = 'Falu'
cedar = 'Ceder'
chalk = 'Krita'
willow = 'Pil'
orange = 'Bär'
city_bond(surface(brick,'c9562c',.76,texture=('762f20',(7,8,16),.018)))
surface(ochre,'f5b935',.734,texture=('cb6923',(12,8,16),.009))
surface(silver,'a7b3b8',.628,.123,('53606c',(9,7,1.47),.007))
surface(claret,'b73927',.711,texture=('821f16',(7,9,.873),.013))
surface(cedar,'ea9c4f',.715,texture=('83431f',(9,9,.573),.009))
surface(chalk,'fff8ec',.741,texture=('dccfbf',(11,9,14),.009))
surface(willow,'aeae9d',.711,texture=('727974',(8,11,.983),.009))
surface(orange,'fd7331',.344,.271,('ab2713',(7,8,11),.004))
walls = (brick,chalk,claret,ochre,'terracotta',silver,chalk,cedar,'redbrick',willow)
glazing = (skyblue,cobalt,indigo,'smoke','cool','curtain',glass,indigo,cobalt,
           'amber','honey','cool','curtain',glass,'cool',skyblue)
farther = District('Daniaparken',775,.112)
west = District('Varvsstaden',176,.043)
soundside = District('Sundspromenaden',577,.222)


def finish(b,name,x,d,z,a=0.):
    zone = soundside if d>23. else farther if d>13. else west if d>6.5 else None
    if zone:
        b.slots = {zone.tone(m):i for m,i in b.slots.items()}
    return b.draw(name,x,d,z,a)


class Wall:
    """Facade in horizontal, outward and height coordinates."""
    def __init__(self,b,w,depth,side):
        self.b,self.side = b,side
        self.span = depth if side else w
        self.radius = .5*(w if side else depth)

    def at(self,t,out,z):
        y = self.radius+out
        if self.side:
            return self.side*y,self.side*t,z
        return t,-y,z

    def box(self,t,out,z,w,d,h,m):
        self.b.block(*self.at(t,out,z),*((d,w) if self.side else (w,d)),h,m)

    def pane(self,t,out,z,w,h,m):
        panel(self.b,[self.at(t+i*w,out,z+j*h)
                      for i,j in ((-.5,0),(.5,0),(.5,1),(-.5,1))],m)

    def balcony(self,t,z,w,paint,tier):
        back = .341 if tier>=2 else .247
        self.box(t,.5*back,z,w,back,.058,pearl)
        self.box(t,back,z+.229,w,.03,.037,paint)
        if tier>=2:
            for k in range(7):
                p = t+(k/6.-.5)*w
                self.pane(p,back,z,.026,.223,marine)
            for s in (-1,1):
                u = t+s*(w*.5-.014)
                self.box(u,back*.5,z+.227,.034,back,.04,paint)
            if tier==3:
                self.box(t-w*.29,back*.89,z+.116,.34,.147,.126,cedar)
                self.box(t-w*.29,back*.89,z+.194,.369,.164,.081,lawn)
        else:
            self.pane(t,back,z+.031,w,.197,glass)


def facade(b,r,side,w,depth,h,floors,paint,tier,style):
    face = Wall(b,w,depth,side)
    bays = max(2,round(face.span/(.514 if tier else .721)))
    stride = face.span/bays
    pitch = h/floors
    trim = marine if paint in (chalk,silver,willow) else pearl
    for iy in range(floors):
        z = iy*pitch
        frontage = iy==0 and not side and tier>0
        start = z+(.029 if frontage else .133*pitch)
        ht = pitch*(.81 if frontage else .681)
        for ix in range(bays):
            u = (ix+.5-bays*.5)*stride
            run = .839 if frontage else .71 if style in (1,3) else .583
            width = stride*run
            if style==4 and iy and ix%4==1:
                width *= .609
            m = r.choice(glazing)
            if tier>=1:
                face.pane(u,.009,start-.021,width+.047,ht+.042,trim)
                face.pane(u,.013,start,width,ht,m)
                if tier>=2 and (ix%2 or frontage):
                    face.pane(u-.128*width,.016,start,.024,ht,trim)
                if tier==3 and not frontage:
                    face.box(u,.031,start-.015,width+.069,.079,.029,pearl)
            else:
                face.pane(u,.012,start,width,ht,m)
        if not iy or not tier:
            continue
        if style==1 and side==0:
            u = (.5*bays-1.17)*stride
            face.balcony(u,z+.034,2.011*stride,trim,tier)
            if bays>=6:
                face.balcony(-u,z+.034,2.011*stride,trim,tier)
        elif style in (2,4) and ((style==4 and side==0) or (style==2 and side)):
            face.balcony(0.,z+.036,face.span*.476,trim,tier)
        elif style==3 and tier>=2:
            face.box(0,.089,z+.018,face.span,.21,.056,pearl)
    if style==3 and tier>=2:
        for u in range(1,bays):
            face.box((u-bays*.5)*stride,.071,h*.501,.043,.16,h,cedar)
    if not side and tier>=2:
        face.box(0.,.163,pitch*.961,face.span*.953,.337,.057,trim)
        for j in (-1,1):
            face.box(j*face.span*.451,.146,pitch*.48,.057,.074,pitch*.941,nickel)


def solar_roof(b,w,depth,z):
    for j in (-1,1):
        v = .236*depth*j
        for i in range(5):
            u = (i-2)*.163*w
            panel(b,[(u+s*.077*w,v+t*depth*.139,z+.086+t*.084)
                     for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],cobalt)
        b.block(0,v+.11*depth,z+.073,.809*w,.056,.147,nickel)


def roof(b,r,w,depth,h,paint,tier,style):
    b.block(0,0,h+.021,w+.073,depth+.073,.093,porcelain if style%2 else nickel)
    top = h+.076
    if not tier:
        b.block(0,0,top,w-.117,depth-.117,.029,r.choice((lawn,way,'zinc')))
        u = r.choice((-1,1))*r.uniform(.171,.286)*w
        v = r.uniform(-.27,.27)*depth
        b.block(u,v,top+.114,w*.241,depth*.314,.269,r.choice((paint,pearl)))
        b.block(u,v,top+.251,w*.261,depth*.34,.038,nickel)
        if style in (1,2,3):
            for s in (-1,1):
                b.block(-u,-v+s*.292,top+.083,w*.218,.283,.147,cobalt if style==1 else lawn)
        return
    b.block(0,0,top,w-.123,depth-.123,.024,lawn if style in (0,1,4) else way)
    if style==3:
        solar_roof(b,w*.846,depth*.816,top+.033)
        return
    if style==2:
        n = 2 if w<4.5 else 3
        for j in range(n):
            x = (j+.5-n*.5)*w*.947/n
            pitch = (.312 if j%2 else .376)*w/n
            front_z = h+.421
            b.block(x,.014,h+.225,.924*w/n,.914*depth,.411,paint)
            frieze(b,x,.014,[(front_z,w*.944/n,depth*.934),
                             (front_z+pitch,.046,depth*.934)],marine)
            panel(b,[(x+u*w/n,-depth*.467,front_z+v*pitch) for u,v in
                     ((-.324,-.357),(.324,-.357),(.324,.047),(.017,.839),(-.324,.047))],glass)
            b.block(x,-.468*depth,front_z+.231*pitch,.043,.052,1.216*pitch,enamel)
            b.block(x,-.469*depth,front_z,.739*w/n,.052,.037,pearl)
        return
    if style==4:
        b.block(.166*w,.151*depth,top+.172,.29*w,.44*depth,.361,paint)
        b.block(.166*w,.151*depth,top+.356,.33*w,.466*depth,.05,'zinc')
        for j in (-1,1):
            b.block(-.272*w,j*.172*depth,top+.075,w*.191,depth*.247,.169,wood)
            b.block(-.272*w,j*.172*depth,top+.183,w*.216,depth*.259,.131,lawn)
        if tier>1:
            for s in (-1,1):
                b.block(s*.441*w,-.211*depth,top+.187,.029,.476*depth,.328,skyblue)
            b.block(0,-.443*depth,top+.187,.887*w,.039,.328,skyblue)
        return
    c = (.166 if style==1 else -.13)*w
    b.block(c,.136*depth,top+.239,w*.483,depth*.51,.497,glass)
    for s in (-1,1):
        b.block(c+s*.237*w,.136*depth,top+.231,.113,depth*.526,.51,paint)
    b.block(c,.143*depth,top+.513,w*.536,.563*depth,.071,pearl)
    for j in range(5):
        b.block(c+(j-2)*.113*w,-.126*depth,top+.23,.033,.043,.527,porcelain)
    if tier>1:
        b.block(-.29*w,-.31*depth,top+.114,.324*w,.133*depth,.213,cedar)
        b.block(-.29*w,-.31*depth,top+.227,.34*w,.144*depth,.135,lawn)
        for s in (-1,1):
            b.block(s*(w*.5-.047),0,top+.116,.037,depth,.17,nickel)
        b.block(0,-.5*depth+.047,top+.127,w,.041,.184,glass)


def block(x,d,w,depth,h,floors,paint,style,tier,a=0.):
    b = city_parts()
    r = Random(round(973*x+351*d))
    b.block(0,0,.5*h-.029,w,depth,h+.058,paint)
    roof(b,r,w,depth,h,paint,tier,style)
    facade(b,r,0,w,depth,h,floors,paint,tier,style)
    if tier or abs(a)>.041:
        side = 1 if x<channel(d) else -1
        facade(b,r,side,w,depth,h,floors,paint,tier,style)
        if tier>=2 or abs(a)>.16:
            facade(b,r,-side,w,depth,h,floors,paint,max(0,tier-1),style)
    finish(b,'Hamnen • Kvarter',x,d,0.,a)


# Plot centres follow the meander. The offset is measured to the closest
# corner of the actual footprint, including its rotation.
left_quarter = (
    (27.27,3.44,3.77,2.47,6,chalk,1,1, .091,2.31),
    (21.88,4.71,3.38,2.23,5,brick,0,1, .141,2.17),
    (16.04,3.81,4.06,1.41,3,cedar,2,1, .163,2.41),
    (10.94,3.39,3.06,1.88,4,chalk,4,2, .012,2.716),
    (-1.31,4.07,4.17,2.16,5,brick,1,3,-.208,4.17),
    (-9.12,4.77,4.43,1.87,4,chalk,3,3,-.276,2.96),
    (-15.48,3.63,4.18,2.34,5,claret,1,3,-.169,2.37),
    (-21.69,4.84,4.94,1.86,4,ochre,4,3,-.172,2.76),
    (-27.55,4.39,3.85,2.57,5,chalk,0,2,-.084,3.83),
    (-33.96,3.73,5.23,2.11,4,silver,2,2, .019,2.86),
    (-41.51,4.46,4.86,2.74,6,brick,3,2, .079,3.67),
    (-48.13,5.13,4.68,1.97,4,chalk,1,2, .091,2.47),
    (-54.48,4.01,5.11,2.36,5,cedar,0,2, .042,2.84),
    (-61.38,4.77,4.54,2.11,4,claret,2,2, .034,4.09),
    (-70.42,3.83,5.26,2.73,5,chalk,1,2, .223,3.11),
    (-78.91,4.37,4.16,2.06,4,brick,4,2, .174,3.74),
    (-87.18,4.81,5.41,2.31,5,ochre,0,2, .218,4.61),
    (-94.91,4.16,4.53,1.64,3,chalk,2,2, .044,3.94),
    (-103.76,4.94,6.13,1.76,4,cedar,4,1,-.111,3.32),
    (-113.14,5.64,4.46,1.71,4,silver,1,1,-.197,3.52),
)
right_quarter = (
    (26.98,4.72,3.19,2.11,5,brick,1,1, .074,2.91),
    (21.84,4.09,3.66,1.74,4,willow,2,1, .119,2.57),
    (16.03,4.16,3.71,2.21,5,chalk,4,2, .094,2.57),
    (10.63,3.97,4.11,2.01,4,claret,0,2,-.087,2.73),
    (4.48,4.68,4.84,1.91,4,ochre,1,3,-.177,2.99),
    (-2.43,4.17,3.26,2.247,5,brick,0,3,-.192,3.16),
    (-10.06,3.93,4.19,1.924,4,chalk,2,3,-.274,2.73),
    (-16.61,4.66,4.07,2.367,5,cedar,3,3,-.221,2.87),
    (-23.71,4.62,5.14,2.136,4,claret,1,3,-.112,2.39),
    (-29.87,4.34,3.74,1.96,4,willow,0,2,-.118,3.32),
    (-35.83,3.97,3.91,1.815,4,chalk,3,2,-.052,2.76),
    (-42.61,4.23,5.89,2.374,5,ochre,1,2, .051,2.65),
    (-49.82,4.03,4.18,2.41,5,brick,4,2, .067,3.11),
    (-56.47,4.84,4.85,2.08,4,chalk,2,2, .033,2.47),
    (-63.53,5.07,4.84,2.06,4,cedar,0,2, .106,3.97),
    (-71.64,4.39,5.04,2.316,5,brick,4,2, .153,4.31),
    (-80.12,5.18,5.96,2.41,5,silver,3,2, .213,2.93),
    (-88.72,3.81,4.62,1.96,4,ochre,0,2, .171,3.34),
    (-97.27,4.18,4.76,2.63,5,chalk,2,2, .048,3.87),
    (-105.11,3.64,5.61,1.81,4,brick,1,1,-.139,3.97),
    (-113.37,4.56,5.49,2.09,4,willow,3,1,-.181,4.11),
)


def siting(s,d,w,depth,a,back):
    corners = [rotate(0,d,a,u*w,v*depth)
               for u in (-.5,0.,.5) for v in (-.5,0.,.5)]
    return s*max(s*(edge(s,y,back)-x) for x,y in corners)


def plots():
    for side,designs in ((-1,left_quarter),(1,right_quarter)):
        for d,w,depth,h,floors,paint,style,tier,a,back in designs:
            x = siting(side,d,w,depth,a,back)
            yield x,d,w,depth,h,floors,paint,style,tier,a


def apartments():
    group('11  •  Västra Hamnen')
    for design in plots():
        block(*design)


def street_plots():
    r = Random(163)
    rows = list(plots())+[(-7.335,site_d,3.377,4.507,2.13,7,silver,0,2,0.)]
    for x,d,w,depth,_,_,_,_,_,a in rows:
        side = -1 if x<channel(d) else 1
        high = abs(x)+.5*(w*abs(cos(a))+depth*abs(sin(a)))
        limit = 40.7+min(0.,d)*.126+max(d,0.)*.139
        pos = high+r.uniform(1.317,2.631)
        lane = 0
        while pos<limit:
            width = r.uniform(3.221,5.497)
            reach = min(depth+.211,r.uniform(3.391,5.649))
            u = side*(pos+.5*width)
            # Open up a few courts behind the two rows of canal houses.
            if lane and (lane+round(d))%6==2:
                yield u,d,width,reach,0,0,lawn,0,0,0.
            else:
                floors = r.randint(3,6 if d>15. else 7)
                h = floors*r.uniform(.376,.476)
                if 5.<d<26. and abs(u)>22. and r.random()<.22:
                    h += 1.383
                    floors += 3
                color = r.choice(walls)
                style = r.randrange(5)
                if d>24. and style==2 and floors>4:
                    h *= (floors-1.)/floors
                    floors -= 1
                rich = int(lane==0 and -36.<d<21. or abs(u)<21. and d>=-14.)
                yield u,d,width,reach,h,floors,color,style,rich,r.uniform(-.046,.036)
            pos += width+r.uniform(.791,2.116)
            lane += 1


def backstreets():
    group('12  •  Gårdarna')
    for design in street_plots():
        x,d,w,depth,h,*_ = design
        if h:
            block(*design)
        else:
            b = city_parts()
            b.block(0,0,.004,w+.141,depth+.149,.019,lawn)
            b.block(0,0,.016,.387,depth+.149,.017,quay)
            b.draw('Ground cover • Trädgård',x,d,0.)


def paving():
    group('13  •  Strandpromenad')
    r = Random(776)
    b = city_parts()
    for side in (-1,1):
        for j in range(441):
            d = front+(outlet-front)*j/441
            y = front+(outlet-front)*(j+1)/441
            for i in range(6):
                u = .163+i*.34
                v = u+.329
                m = stone if i in (0,5) else r.choice(('c6b9a6','b5a596','cabead','d2c1b1'))
                panel(b,[(edge(side,t,s),t,.018) for t,s in
                         ((d,u),(d,v),(y-.009,v),(y-.009,u))][::side],m)
            for u,v,m in ((2.238,2.269,grey),(.482,.509,grey),(1.773,1.812,grey)):
                panel(b,[(edge(side,t,s),t,.022) for t,s in
                         ((d,u),(d,v),(y,v),(y,u))][::side],m)
        for design in plots():
            x,d,w,depth,h,_,_,_,_,a = design
            if (x<channel(d))!=(side<0):
                continue
            dy = .5*(depth*abs(cos(a))+w*abs(sin(a)))
            y = d-dy-.513
            lo = edge(side,y,2.309)
            end = side*51.
            for v0,v1,m in ((-.33,.33,way),(-.396,-.33,stone),(.33,.396,stone)):
                panel(b,[(u,y+v,.011) for u,v in
                         ((lo,v0),(end,v0),(end,v1),(lo,v1))][::side],m)
            for i in range(10):
                p = lo+side*(i+.31)*.243
                panel(b,[(p+u,y+v,.017) for u,v in
                         ((0,-.31),(.13,-.31),(.13,.31),(0,.31))],enamel)
    b.draw('Ground cover • Gångstråk',0,0,0)


def yacht(x,d,a,k,hull,sail=False):
    b = city_parts()
    def outline(z,w,m):
        edgepoints = ((-1.917,.019),(-1.284,.353),(-.481,.479),(.423,.486),
                      (1.267,.367),(1.619,.297))
        return [(p*m*k,s*r*w*k,(z+.03*p*p)*k)
                for s,row in ((-1,edgepoints),(1,edgepoints[::-1])) for p,r in row]
    rows = [outline(*p) for p in ((-.347,.686,.844),(.111,.897,.917),
                                  (.247,.97,.973),(.306,1.,1.),(.356,1.,1.))]
    for j,m in enumerate(('bottle',hull,pearl,hull)):
        rings(b,rows[j:j+2],m,caps=False)
    panel(b,rows[-1],wood)
    b.block(-.116*k,0,.408*k,1.286*k,.669*k,.154*k,chalk)
    b.block(-.093*k,0,.503*k,1.091*k,.674*k,.134*k,glass)
    b.block(-.137*k,0,.581*k,1.245*k,.734*k,.069*k,enamel)
    b.tube((-.317*k,0,.471*k),(-.184*k,0,3.587*k),.027*k,enamel,.018*k,n=5)
    b.tube((-.269*k,0,1.083*k),(1.369*k,0,1.098*k),.051*k,hull,n=6)
    for p in (-1.716,1.531):
        b.tube((p*k,0,.417*k),(-.184*k,0,3.561*k),.009*k,marine,n=4)
    if sail:
        for t in (-1,1):
            u = 1.274 if t==1 else -1.531
            sheet = [(-.176*k,0,3.52*k),(u*k,.036*k,1.114*k),(-.277*k,0,1.117*k)]
            c = (-.317*k+t*.46*k,.239*k,1.79*k)
            for i in range(3):
                panel(b,[sheet[i],sheet[(i+1)%3],c],chalk if t>0 else pearl)
    else:
        for s in (-1,1):
            b.tube((-.184*k,0,3.513*k),(0,s*.443*k,.351*k),.008*k,marine,n=4)
    finish(b,'Segelbåt',x,d,sea,a)


def harbor_light(side):
    x = edge(side,outlet,.319)
    b = city_parts()
    r = claret if side>0 else 'bottle'
    b.block(0,1.717,-.437,.673,3.781,.698,grey)
    b.block(0,1.717,-.092,.743,3.781,.086,stone)
    d = 3.263
    lathe(b,0,d,[(-.174,.483),(.14,.44),(.237,.376)],grey,12)
    lathe(b,0,d,[(.223,.297),(.748,.261)],pearl,12)
    lathe(b,0,d,[(.741,.261),(1.237,.196),(1.298,.28)],r,12)
    lathe(b,0,d,[(1.293,.139),(1.576,.131)],gold,10)
    lathe(b,0,d,[(1.569,.183),(1.614,.177),(1.736,.031)],marine,10)
    for j in range(6):
        a = j*pi/3
        b.vertical(.144*cos(a),d+.144*sin(a),1.263,1.598,.014,marine,n=5)
    finish(b,'Hamnfyr',x,outlet,0.)
    lamp_at('Ledljus',(x,outlet+d-.271,1.483),None,1.177,.311)


def strait():
    group('14  •  Småbåtshamnen')
    for s in (-1,1):
        harbor_light(s)
    for x,d,a,k,m in ((-41.,44.,.177,.673,'bottle'),(-31.,47.,.591,.479,brick),
                      (-21.,38.,2.741,.557,marine),(-13.,42.,.117,.465,claret),
                      (-8.31,49.,-.611,.298,marine),(.61,42.,-.49,.484,marine),
                      (8.391,48.666,-.147,.412,claret),(22.,41.,2.937,.601,marine),
                      (31.,43.,-.544,.439,brick),(41.17,46.,-.411,.386,marine)):
        yacht(x,d,a,k,m,True)


canopies = {}
for species,tones in {
        'lind':('203b1a','4a6523','678321','91a136','b4bc53'),
        'pil':('1c3830','375434','526b38','86935c','a7ab75'),
        'rönn':('25321d','33491c','495c24','657225','809132'),
        'oxbär':('273328','324927','45602c','5c842e','88a74c')}.items():
    canopies[species] = [foliage(species+' • '+t,t) for t in tones]


def clump(b,r,p,w,h,kind,detail):
    palette = canopies[kind]
    twist_z = r.random()*pi
    prev = None
    for k,(z,rad) in enumerate(((-.93,.197),(-.423,.899),(.198,1.),(.761,.697),(1.,.147))):
        row = []
        for j in range(7):
            a = j*pi*2/7+twist_z+.37*k
            t = rad*r.uniform(.823,1.163)
            row.append(p+Vector((w*t*cos(a),w*t*sin(a),h*(z+.141*cos(a)))))
        if k:
            for j in range(7):
                panel(b,[prev[j-1],prev[j],row[j],row[j-1]],palette[r.choice((k-1,k,k))])
        else:
            panel(b,row[::-1],palette[0])
        prev = row
    panel(b,prev,palette[4])
    for i in range(detail*35+7):
        a = i*2.399+twist_z
        tip = r.uniform(-.881,1.)
        axis = Vector((cos(a),sin(a),0))
        q = p+up*tip*h+axis*r.uniform(.736,1.04)*sqrt(1.-tip*tip)*w
        reach = axis*w*.364+up*h*(.183+.217*tip)
        cross = Vector((-sin(a),cos(a),r.uniform(-.381,.419)))*w*.219
        k = r.choice((0,1,1,2,3) if tip<-.18 else (1,2,3,3,4))
        panel(b,[q-reach*.316,q-cross,q+reach,q+cross],palette[k])
        if detail>1:
            leaf = q+reach*.713+cross*.496
            panel(b,[leaf,leaf+cross*.371,leaf+reach*.871,leaf-cross*.534],palette[k])


def tree(x,d,h,kind,detail):
    b,c = city_parts(),city_parts()
    r = Random(round(x*613+d*151))
    t = Vector((r.uniform(-.023,.021),r.uniform(-.017,.019),.393))*h
    b.tube((0,0,-.011),t,h*.026,'Bark',.017*h,n=7)
    b.tube(t,t+up*.431*h,.018*h,'Bark',.006*h,n=5)
    n = 5+detail*3
    for j in range(n):
        a = 2.399*j+r.uniform(-.197,.331)
        s = j/(n-1)
        w = r.uniform(.156,.196)*h*(1.-.836*s**3)
        ray = Vector((cos(a),sin(a),0))
        p = t+ray*w+up*h*(.157+.353*s+r.uniform(-.04,.023))
        if detail or j%2==0:
            b.tube(t*(.831+.286*s),p,.012*h,'Bark',.004*h,n=4)
        radius = h*r.uniform(.137,.181)
        clump(c,r,p,radius,radius*1.163,kind,detail)
    finish(b,'Lind • Stam',x,d,0.)
    ob = finish(c,'Linden canopy • Allé',x,d,0.)
    ob['breeze'] = .527 if detail else .29


def bridge_gap(s,d):
    def landing(q):
        a = -atan2(channel(q+.1)-channel(q-.1),.2)
        return q+sin(a)*s*(radius(q)*cos(a)+.719)
    return min(abs(landing(u)-d)-.5*w for u,w,_,_ in footways)


def street_trees():
    group('15  •  Planteringar')
    r = Random(474)
    kinds = ('lind','lind','rönn','pil')
    for side in (-1,1):
        d = 29.775
        while d>front+1.:
            back = 1.922+r.uniform(-.169,.016)
            x = edge(side,d,back)
            if bridge_gap(side,d)>.834 and (side>0 or d<1.017 or d>7.951):
                h = r.uniform(1.33,2.031)+.149*sin(d)
                detail = 2 if -17.<d<17. or -81.<d<-57. else 1
                if side<0 and -1.391<d<1.317:
                    h *= .477
                tree(x,d,h,r.choice(kinds),detail)
                b = city_parts()
                b.vertical(0,0,.017,.043,.296,grey,n=12)
                b.vertical(0,0,.041,.049,.251,'earth',n=11)
                b.draw('Ground cover • Trädgaller',x,d,0.)
            d -= r.uniform(2.56,3.66)
    for x,d,h,k in ((-1.616,-1.493,1.131,'lind'),(-3.93,-2.36,1.214,'rönn'),
                    (-4.89,2.137,1.396,'pil'),(-5.484,8.361,2.131,'rönn')):
        tree(x,d,h,k,2)
    for x,d,w,depth,h,floors,paint,style,tier,a in street_plots():
        side = 1 if x>0 else -1
        if not h:
            for j in range(5):
                u = r.choice((-1.,1.))*r.uniform(.191,.384)*w
                tree(x+u,d+r.uniform(-.341,.35)*depth,r.uniform(1.327,2.679),r.choice(kinds),0)
        else:
            u = x-side*(w*.5+.591)
            if r.random()>.226:
                tree(u,d+depth*.287,r.uniform(1.814,2.869),r.choice(kinds),0)
            if r.random()>.241:
                tree(u,d-depth*.293,r.uniform(1.844,2.943),r.choice(kinds),0)
    for i in range(41):
        x = -41.4+2.113*i
        if -4.<x<7.:
            continue
        tree(x,30.284,r.uniform(.931,1.763),r.choice(kinds),0)


landings = ((1,8.814,4.131),(-1,-13.624,4.969),(1,-21.517,4.148),
            (-1,-39.628,5.311),(1,-54.014,4.814),(-1,-76.018,5.716),
            (1,-87.391,4.417),(-1,-106.636,4.794))


def jetty(s,d,length):
    b = city_parts()
    t = sea+.204
    half = length*.5
    b.block(-s*.349,0,t-.064,.731,length,.117,wood)
    n = round(length/.161)
    for j in range(n):
        v = (j+.5-n*.5)*length/n
        b.block(-s*.396,v,t,.844,length/n-.011,.031,wood if j%4 else 'b97951')
    for v in (-half+.103,.0,half-.103):
        p = -s*.797
        b.vertical(p,v,sea-.171,t+.217,.061,marine,n=7)
        b.vertical(p,v,t+.184,t+.226,.067,pearl,n=7)
    for j in range(4):
        b.block(-s*(.056+j*.107),half-.41,-.051-.083*j,.126,.734,.109,stone)
    for j in (-1,1):
        b.tube((-s*.061,half-.41+j*.356,.237),(-s*.457,half-.41+j*.356,-.071),
               .027,nickel,n=5)
    finish(b,'Brygga',edge(s,d),d,0,-bearing(s,d))


def canoe(x,d,a,k,paint,occupied=False):
    b = city_parts()
    def seat(m,w,z):
        return [(p*m*k,w*s*q*k,(z+.116*(abs(p)**3))*k)
                for s,seq in ((-1,range(13)),(1,range(12,-1,-1)))
                for i in seq for p in ((i-6)*.177,) for q in
                (.219*sqrt(max(.003,1.-(p/1.063)**2)),)]
    rows = [seat(*v) for v in ((.896,.643,-.114),(.987,.931,.017),(1.,1.,.137))]
    rings(b,rows,paint,caps=False)
    panel(b,rows[0][::-1],marine)
    panel(b,rows[-1],paint)
    lathe(b,0,0,[(.129*k,.34*k),(.149*k,.36*k)],marine,12,stretch=.426)
    if occupied:
        r = Random(round(x*312))
        b.vertical(.056,0,.142*k,.421*k,.096*k,r.choice((claret,'bottle',cobalt)),.139*k,n=6)
        orb(b,.041,0,.511*k,.086*k,'db9d72')
        b.vertical(.041,0,.546*k,.618*k,.091*k,enamel,.049*k,n=6)
        for j in (-1,1):
            end = (-.182*k,j*.479*k,(.236+.137*j)*k)
            b.tube((.039*k,j*.116*k,.384*k),(-.183*k,j*.176*k,(.241+.051*j)*k),
                   .036*k,'d29171',n=5)
            b.tube((-.182*k,0,.236*k),end,.017*k,grey,n=4)
            b.tube(end,(-.167*k,j*.69*k,(.236+.211*j)*k),.028*k,ochre,.057*k,n=5)
    finish(b,'Kajak',x,d,sea,a)


def reeds(s,d,length):
    r = Random(round(d*173))
    b = city_parts()
    colors = ('51732c','36562f','759532','8baf42','afba46','a7a847','c7bf61')
    for j in range(round(length*12)):
        v = d+r.uniform(-.5,.5)*length
        w = .74*(1.-((v-d)*1.786/length)**2)
        u = edge(s,v,-.123-w*r.random())
        tall = r.uniform(.417,.981)*(.571+.453*w)
        for i in range(13):
            a = i*2.399+r.random()
            t = tall*r.uniform(.673,1.136)
            x,y = u+r.uniform(-.073,.079),v+r.uniform(-.091,.092)
            p = Vector((x,y,sea-.067))
            normal = Vector((cos(a),sin(a),0.))
            lateral = Vector((-sin(a),cos(a),0.))*.029
            lean = r.uniform(.037,.254)
            mid = p+normal*lean*.257+up*t*.711
            tip = p+normal*lean+up*t
            panel(b,[p-lateral,p+lateral,mid+lateral,tip,mid-lateral],
                  colors[r.randrange(1,7) if i<4 else r.randrange(5)])
            if not i:
                panel(b,[tip-lateral,tip+lateral,tip+up*.156],'924721')
    ob = b.draw('Linden canopy • Vass',0,0,0)
    ob['breeze'] = .684


def small_boats():
    group('16  •  Kanalen')
    for i,(s,d,length) in enumerate(landings):
        jetty(s,d,length)
        a = pi*.5-bearing(s,d)
        canoe(edge(s,d,-1.178),d-.347,a+.027,.638,claret if i%2 else orange)
        if i%3!=1:
            canoe(edge(s,d,-1.617),d+.319,a-.073,.549,ochre if i%3 else 'bottle')
    for d,x,a,k,m in ((6.341,.117,1.214,.69,orange),(-17.41,-.157,.947,.78,'bottle'),
                      (-43.633,-.471,-1.284,.861,claret),(-46.041,.743,-.924,.769,ochre),
                      (-84.136,.771,1.514,.814,orange)):
        canoe(channel(d)+x,d,a,k*.841,m,True)
    for s,d,length in ((1,23.,3.031),(-1,13.07,2.671),(1,3.673,2.99),
                       (-1,1.31,3.963),(1,-9.236,2.787),(-1,-19.03,4.313),
                       (1,-25.22,1.714),(-1,-34.663,2.586),(1,-38.,5.31),
                       (-1,-46.47,5.27),(1,-58.923,2.237),(-1,-68.713,3.674),
                       (1,-71.72,4.431),(-1,-81.316,3.734),(1,-91.67,2.613),
                       (-1,-101.31,1.831),(1,-106.,4.137)):
        reeds(s,d,length)


def landing_gap(side,d):
    return min(abs(v-d)-width*.5 for s,v,width in landings if s==side)


def post(side,d):
    x = edge(side,d,.314)
    b = city_parts()
    b.vertical(0,0,0,.147,.066,marine,n=7)
    b.vertical(0,0,.13,1.091,.033,marine,.021,n=7)
    lathe(b,0,0,[(1.076,.051),(1.103,.097),(1.211,.109)],gold,9)
    lathe(b,0,0,[(1.209,.144),(1.244,.12),(1.286,.031)],marine,9)
    b.draw('Strandljus',x,d,0)
    lamp_at('Ljus',(x-.096*side,d,1.084),(x-.051*side,d,.0),4.861,.451)


def rail(s):
    b = city_parts()
    last = None
    for j in range(157):
        d = 30.41-.942*j
        if bridge_gap(s,d)<.507 or landing_gap(s,d)<.346:
            last = None
            continue
        x = edge(s,d,.071)
        b.vertical(x,d,-.016,.284,.018,marine,n=5)
        if last:
            for z,r,m in ((.143,.011,nickel),(.274,.019,wood)):
                b.tube((*last,z),(x,d,z),r,m,n=4)
        last = x,d
    b.draw('Kaj • Räcke',0,0,0)


def avenue():
    group('17  •  Promenaden')
    r = Random(161)
    people = []
    for s in (-1,1):
        rail(s)
        for j in range(27):
            d = 29.39-j*5.377+.426*s
            if bridge_gap(s,d)<.43 or landing_gap(s,d)<.31:
                continue
            post(s,d)
        for i in range(51):
            d = 29.127-2.834*i+r.uniform(-.923,.851)
            if bridge_gap(s,d)<.376:
                continue
            x = edge(s,d,r.uniform(.691,1.374))
            people.append((x,d,.023,r.choice((1,1,2,2,3))))
    strollers('Bo01 • Strandstråk',391,people,clothes,.314)


def bicycle(x,d,a,k,paint):
    b = city_parts()
    for s in (-1,1):
        u = s*.143*k
        for m,r,w in (('iron',.087,.019),(nickel,.069,.009)):
            inner = [(u+r*k*cos(i*pi/6),0,.106*k+r*k*sin(i*pi/6)) for i in range(12)]
            outer = [(u+(r+w)*k*cos(i*pi/6),0,.106*k+(r+w)*k*sin(i*pi/6))
                     for i in range(12)]
            for j in range(12):
                panel(b,[outer[j-1],outer[j],inner[j],inner[j-1]],m)
    def at(t,h):
        return t*k,-.014*k,h*k
    for points in (((-.143,.106),(-.047,.223),(.097,.219),(.143,.106)),
                   ((-.143,.106),(.0,.104),(.097,.211),(.119,.278)),
                   ((.0,.104),(-.061,.273))):
        wire(b,[at(*p) for p in points],.011*k,paint,4)
    b.block(-.061*k,0,.269*k,.081*k,.042*k,.029*k,marine)
    b.block(.108*k,0,.277*k,.024*k,.137*k,.019*k,nickel)
    finish(b,'Promenad • Cykel',x,d,.021,a)


def trough(x,d,z,a,length,r):
    b,c = city_parts(),city_parts()
    frieze(b,0,0,[(0.,.29,length*.939),(.161,.343,length)],wood)
    b.block(0,0,.167,.361,length+.034,.046,stone)
    b.block(0,0,.194,.307,length-.031,.031,'earth')
    flower = r.choice(('f34f34','eaaa39','dd4361','975ea6','ecead6'))
    for j in range(10):
        y = length*(j-4.5)*.091
        p = Vector((r.uniform(-.091,.097),y,.309))
        clump(c,r,p,.157,.14,'oxbär',0)
        for i in range(5):
            t = i*2.399+.441
            q = p+Vector((.131*cos(t),.136*sin(t),r.uniform(.062,.174)))
            orb(c,*q,r.uniform(.037,.067),flower if i%3 else 'ffe3c4',5)
    finish(b,'Promenad • Låda',x,d,z,a)
    ob = finish(c,'Linden canopy • Plantering',x,d,z,a)
    ob['breeze'] = .38


def flowers():
    group('18  •  Terrasser')
    r = Random(612)
    for x,d,w,depth,h,floors,paint,style,tier,a in plots():
        if style in (0,1):
            u,v = rotate(x,d,a,w*.277,-depth*.317)
            trough(u,v,h+.093,a+.5*pi,.316*w,r)
        if style in (0,1,4):
            for i in range(3):
                u = i*.103*w
                t = w*.154 if style==4 else w*.292
                c = -1. if style==1 else 1.
                q,v = rotate(x,d,a,c*(t-u)-.036,-depth*.297)
                b = city_parts()
                z = h+.123
                p = Vector((.0,.0,r.uniform(.093,.274)))
                clump(b,r,p,.219,.237,'lind' if style==1 else 'rönn',1)
                finish(b,'Linden canopy • Sedum',q,v,z)
    for s,d in ((1,16.37),(-1,13.2),(-1,2.747),(1,1.28),(1,-9.21),(-1,-8.39),
                (-1,-19.17),(1,-25.46),(-1,-32.71),(1,-42.37),(-1,-50.41),
                (1,-57.613),(-1,-70.31),(1,-80.41),(-1,-91.13),(1,-107.63)):
        if bridge_gap(s,d)>1.117 and landing_gap(s,d)>.696:
            trough(edge(s,d,.34),d,.018,-bearing(s,d),r.uniform(.897,1.491),r)
    for s,d in ((1,22.),(-1,10.11),(1,4.5),(-1,-.917),(-1,-10.8),(1,-12.97),
                (-1,-22.141),(1,-32.881),(-1,-46.367),(1,-49.123),(-1,-74.21),
                (1,-85.41),(-1,-94.11)):
        for j,m in enumerate((claret,marine,pearl)):
            y = d+.611*j
            if bridge_gap(s,y)>.339 and landing_gap(s,y)>.276:
                a = pi*.5-bearing(s,y)-s*.546
                bicycle(edge(s,y,.341),y,a,1.217,m)


landscape()
bridge()
turning_torso()
footbridges()
plaza()
garage()
apartments()
backstreets()
paving()
strait()
street_trees()
small_boats()
avenue()
flowers()
