"""Västra Hamnen, Malmö, with the Sound beyond the canal.

The camera looks west-south-west, about 239 degrees, from the harbour past Turning Torso. On the left
the shore runs from Ribersborg with its pier and bath house to the silos of Limhamn and Lernacken, with
Malmöhus and Slottsmöllan behind the lawns. There the bridge begins. It crosses to Pepparholm, where the
trains and cars go down into the tunnel. Behind it Lillgrund wind farm on the left, on the right flat
Saltholm, Kastrup and the towers of Copenhagen, and the low line of Zealand with Stevns klint at the
far left. The evening sun stands on the right.

Tower and neighbourhood share an architectural scale. The distance out to
the Øresund crossing is compressed, with a separate scale for the bridge.
Position, railings, paths and planting follow the same two bank splines.
"""
from math import atan2, hypot, radians
from random import Random
from civic import frieze, lathe, rings, strollers
from city_districts import District
from hillside import aim_camera, color, foliage, key, moments

pitch = 9.25
distance = 1.54*focus
angle = radians(pitch)
aim_camera(xyz(0,-distance*cos(angle),5.22+distance*sin(angle)),pitch,520)
import backdrop as bd  # reads the camera above
lens = bd.Lens()
site_x,site_d = -3.009,4.911
sea = -.537
front = -121.
outlet = 31.5
horizon = 83.4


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
        # to sea. Rows and samples lie closer together in the channel.
        d = front+(outlet-front)*j/657 if j<657 else outlet+(horizon-outlet)*(j-657)/143
        t = (i-168.)/168.
        expand = ease((d-22.)/9.44)
        x = channel(d)+t*(8.046+expand*54.12)
        swell = .477*cos(.627*x+.418*d)+.637*sin(.347*x-.477*d)
        chop = .013*sin(5.471*d+1.317*x+swell)+.009*cos(3.913*x-4.528*d)
        gust = sin(.173*x-.31*d+1.9*sin(.087*x+.141*d))
        a = .018*sin(2.19*d+.387*x+swell)+.008*cos(4.116*d-1.817*x)
        return xyz(x,d,sea+(.8+.19*expand)*(a*(1.-.42*expand*(1.+gust))+(1.-expand)*chop))
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .019
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .149
    grid_mesh('Inlet',336,800,waves,'Fjord')


# The scale here is independent of the canal. The four pylons taper
# continuously, with symmetrical harps outside the two truss chords.
sound = District('Öresundsbron',364,.151)
bridge_x,bridge_d = 7.8,68.
crossing = radians(14.)
span = 9.463
pier = span*.5
tower_h = 203.5*span/490.
clearance = 57.*span/490.
lane = .344
floodlit = surface('Broljus','566577',.667,glow=.131)
floodlit.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('eef4ff')


bay = 2.7                        # a span of the approach
ashore = {-1: pier+9*bay, 1: pier+4*bay}


def level(u):
    """Height of the roadway above the sea, down to the abutments at Lernacken and on Pepparholm."""
    end = ashore[1 if u>0 else -1]
    return clearance+.101-(clearance-.2)*ease((abs(u)-pier)/(end-pier))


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


def train(u,cars):
    """Öresundståg on the lower deck, seen through the truss."""
    b = city_parts()
    for i in range(cars):
        a,c = u+i*1.16,u+i*1.16+1.1
        for lo,hi,w,m in ((-.07,-.03,.2,'6d7780'),(-.03,.02,.204,gold),(.02,.045,.2,'cfd6da')):
            row = [[(p,q,level(p)+z) for p,q in ((a,-w),(c,-w),(c,w),(a,w))] for z in (lo,hi)]
            rings(b,row,m)
    sound.finish(b,bridge_x,bridge_d,sea,crossing)


def bridge():
    group('07  •  Flintrännan')
    for side in (-1,1):
        pylon(side)
        # Keep the main span open, with the first piers at the side spans.
        for i in range(2):
            deck(*sorted((side*pier*i/2,side*pier*(i+1)/2)))
        for i in range(9 if side<0 else 4):
            u = pier+(i+1)*bay
            deck(*sorted((side*(u-bay),side*u)))
            if u<ashore[side]-.1:
                crossing_pier(u*side)
        b = city_parts()             # the abutment
        b.block(side*(ashore[side]+.16),0,.02,.56,.74,.24,'a7a69f')
        sound.finish(b,bridge_x,bridge_d,sea,crossing)
    train(-22.1,5)
    for u in (-18.93,-6.75,5.671,13.4):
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
                u = .163+i*.34 if i else .272
                v = .492+i*.34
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


# Everything that stands in the Sound or on its near shore is modelled. Whatever lies behind the far edge
# of the water belongs to the painted sky.
def rounded(points):
    for _ in range(3):
        cuts = [(.75*p[0]+.25*q[0],.75*p[1]+.25*q[1]) for p,q in zip(points,points[1:])]
        backs = [(.25*p[0]+.75*q[0],.25*p[1]+.75*q[1]) for p,q in zip(points,points[1:])]
        points = [points[0],*(v for pair in zip(cuts,backs) for v in pair),points[-1]]
    return points


turf = sea+.19
coast = rounded([(-62.,45.6),(-36.,48.5),(-28.,51.),(-23.5,54.),(-20.5,57.5),(-19.,61.),(-21.,64.),
                 (-26.,66.5),(-35.,68.5),(-62.,70.)])
sand = 'e2cc9c'
meadow = '8f9f4e'
plaster = 'efe8d8'
tile = '9e4430'


def inland(x,d):
    """Distance from the water's edge, negative at sea. The coast bulges outwards all along."""
    return min(((p-a)*(d-b)-(q-b)*(x-a))/hypot(p-a,q-b) for (a,b),(p,q) in zip(coast,coast[1:]))


def beach():
    def row(back,z):
        found = []
        for i,(x,d) in enumerate(coast):
            (a,c),(p,q) = coast[max(0,i-1)],coast[min(len(coast)-1,i+1)]
            k = back/hypot(p-a,q-c)
            found.append((x-(q-c)*k,d+(p-a)*k,z))
        return found
    b = city_parts()
    rows = [row(-.35,sea-.07),row(.3,sea+.075),row(.86,turf-.03)]
    rings(b,rows[:2],'c4aa7c',False)
    rings(b,rows[1:],sand,False)
    b.face(rows[-1],meadow)
    bd.put(b,'Ribersborg • strand',0,0,0,haze=.12)


def gabled(b,x,y,w,l,h,rise,wall,roof,steps=0,base=0.):
    """A house with its ridge along x, and stepped gables if wanted."""
    b.block(x,y,base+h*.5,w,l,h,wall)
    h += base
    a,c,e,f = x-.5*w,x+.5*w,y-.54*l,y+.54*l
    b.face([(a,e,h),(c,e,h),(c,y,h+rise),(a,y,h+rise)],roof)
    b.face([(c,f,h),(a,f,h),(a,y,h+rise),(c,y,h+rise)],roof)
    for s in (-1,1):
        p = x+s*.5*w
        b.face([(p,y-s*.5*l,h),(p,y+s*.5*l,h),(p,y,h+rise)],wall)
        for i in range(steps):
            t = 1.-i/steps
            b.block(p,y,h+rise*(i+.62)/steps,.07,l*t,rise*1.24/steps,wall)


def malmohus():
    """The castle in its moat, low red wings between two squat gun towers."""
    b = city_parts()
    red = 'ad6350'
    def oval(w,l,z):
        return [(w*cos(i*pi/14),l*sin(i*pi/14),z) for i in range(28)]
    rings(b,[oval(3.55,2.1,0.),oval(3.5,2.05,.03)],'6d8fa3')
    rings(b,[oval(2.95,1.5,.0),oval(2.85,1.4,.1)],meadow)
    gabled(b,.1,.55,2.9,.74,.78,.56,red,tile,5)
    gabled(b,-1.35,-.3,1.5,.5,.46,.31,red,tile,4)
    gabled(b,1.5,-.35,1.3,.5,.46,.31,red,tile,4)
    b.block(0,-.62,.22,2.6,.12,.36,red)
    for x,y in ((-2.05,-.66),(2.1,-.6)):
        lathe(b,x,y,[(0,.6),(.72,.57),(.75,.63),(.8,.63)],red,16)
        lathe(b,x,y,[(.8,.67),(1.42,.03)],tile,16)
        for k in range(5):
            a = -pi*(.14+.18*k)
            b.block(x+.585*cos(a),y+.585*sin(a),.5,.07,.07,.1,'honey')
    for k in range(9):
        for z in (.3,.58):
            b.block(-1.15+.31*k,.175,z,.09,.03,.13,'honey')
    b.vertical(.1,.55,1.3,1.86,.014,'e9e4da',n=4)
    b.face([(.11,.55,1.68),(.42,.53,1.67),(.42,.53,1.85),(.11,.55,1.86)],'d0392b')
    b.face([(.11,.56,1.86),(.42,.54,1.85),(.42,.54,1.67),(.11,.56,1.68)],'d0392b')
    return b


def silos():
    """Limhamn's cement silos, three wide ones and three slim ones."""
    b = city_parts()
    for i in range(3):
        lathe(b,.72*i,0,[(0,.35),(1.78,.35),(1.86,.29)],'d9d3c7',14)
        lathe(b,-.68-.4*i,.05,[(0,.19),(1.12,.19),(1.17,.15)],'c6bfb1',10)
    b.block(.72,0,1.99,1.86,.32,.27,'aeb0ad')
    b.block(1.5,0,1.1,.16,.24,2.2,'bcb9b1')
    b.tube((-1.3,.05,1.2),(.1,0,2.),.045,'8b9196',n=4)
    b.block(.2,-.66,.2,2.3,.6,.4,'c98a6c')
    return b


def bath_house():
    """Ribersborgs kallbadhus on its piles, one open court on each side of the hall."""
    b = city_parts()
    for x in (-1.25,-.75,-.25,.25,.75,1.25):
        for y in (-.62,.62):
            b.vertical(x,y,-.09,.17,.024,'6a5543',n=4)
    b.block(0,0,.18,2.72,1.42,.03,'a5825c')
    for s in (-1,1):
        for y in (-.56,.56):
            gabled(b,s*.82,y,1.,.2,.24,.09,plaster,'6f8a7c',base=.19)
        b.block(s*1.27,0,.31,.16,1.3,.24,plaster)
        b.block(s*1.27,0,.45,.2,1.34,.04,'6f8a7c')
        for k in range(4):
            b.block(s*(.5+.21*k),-.665,.33,.06,.02,.08,'honey')
    b.block(0,0,.36,.6,1.3,.36,plaster)
    rings(b,[[(x*w,y*l,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for z,w,l in ((.54,.35,.7),(.72,.1,.3))],'6f8a7c')
    b.block(0,0,.78,.16,.3,.14,plaster)
    b.block(0,-.66,.35,.18,.02,.18,'honey')
    b.vertical(0,0,.84,1.16,.012,'e9e4da',n=4)
    return b


def ribersborg():
    group('15  •  Ribersborg och Limhamn')
    beach()
    town = bd.City('Limhamn',1840,near=49.,far=67.6,level=turf,top=lens.see(0,67.6,turf)[1],turn=-.32,shrink=.8,
                   cell=(4.3,3.3),storey=.2,pitch=.17,street=.28,haze=(.1,.2),start=46.)
    town.avenue([(-20.2,61.),(-23.4,61.2),(-28.,62.),(-40.,63.6),(-62.,64.6)],.5,trees=False)
    town.reserve(-32.3,52.6,7.,2.6,.2)
    town.put(malmohus(),-32.3,55.2,.18,flood=.36,name='Malmöhus')
    town.put(bd.windmill(2.),-27.7,55.3,-.35,flood=.35,name='Slottsmöllan')
    town.put(bd.skyscraper(3.1,2.1,.46,style='slab',tone='9db9ca',pitch=.17,storey=.13,podium=False),
             -37.9,58.6,.12,name='Kronprinsen')
    town.put(bd.church(2.35,wall='brick',head='needle'),-25.7,59.4,.9,flood=.34,name='Limhamns kyrka')
    town.put(silos(),-22.9,58.4,.1,name='Limhamns silor')
    town.put(bd.crane(1.7,'slewing'),-20.6,58.9,.5,name='Limhamns hamnkran')
    toll = city_parts()
    toll.block(0,0,.33,.3,1.24,.045,'f2f0ea')
    for y in (-.5,-.17,.17,.5):
        toll.block(0,y,.16,.06,.05,.32,'8b9196')
        toll.block(.1,y,.12,.05,.05,.1,'honey')
    town.put(toll,-23.1,61.1,.05,name='Lernackens betalstation')
    draw = Random(27)
    def kind(x,d):
        if inland(x,d) < 1.9:
            return 'park'
        if x > -25.5 and d < 61.:
            return 'industry'
        return draw.choice(('estate','estate','estate','quarter') if d < 59.5 else ('villas','quarter','villas','estate'))
    town.fill(kinds=kind,where=lambda x,d: inland(x,d) > .8,fit=True,slabs=(4,5,6,8),lamps=0,
              walls=('f1e9d8','e9dcc2','c98a6c','b96f51','efe6d6','d9c3a0'),roofs=('9b5140','7a6f68','b0634a'),
              lawn='8a9a50',paving='b3a898',leafy=.8)
    town.stats()
    # The long pier over the shallow water.
    b = city_parts()
    (x,d),(p,q) = (-26.2,53.5),(-20.4,52.)
    n = 12
    for i in range(n):
        u,v,s,t = (e+(f-e)*k/n for k in (i,i+1) for e,f in ((x,p),(d,q)))
        rings(b,[[(u,v-.09,z),(s,t-.09,z),(s,t+.09,z),(u,v+.09,z)] for z in (.17,.205)],'b08d64')
        for y in (-.07,.07):
            b.vertical(s,t+y,-.09,.17,.018,'6a5543',n=4)
        if i%3 == 1:
            b.vertical(s,t+.08,.2,.43,.009,'54606b',n=4)
            b.block(s,t+.08,.45,.045,.045,.045,'honey')
    bd.put(b,'Ribersborg • brygga',0,0,sea,haze=.1)
    bd.put(bath_house(),'Ribersborgs kallbadhus',-19.1,51.7,sea,-.25,haze=.1,flood=.4)
    # Limhamn's harbour moles.
    for x,d,l,a in ((-17.7,58.9,2.6,-.2),(-17.2,60.3,1.9,-.75)):
        b = city_parts()
        b.block(0,0,.03,l,.24,.2,'a39c92')
        bd.put(b,'Limhamn • pir',x,d,sea,a,haze=.13)
    bd.put(bd.lighthouse(.72),'Limhamn • pirfyr',-16.5,58.64,sea+.12,haze=.1)


def isle(name,x,d,w,l,turn,h,haze,green,bushes,extra=None):
    """A flat island. extra(b) adds roads and houses in its own metres."""
    b,r = city_parts(),Random(bushes)
    n = 40
    wild = [1.+.07*sin(3*i*2*pi/n+1.)+.05*sin(7*i*2*pi/n) for i in range(n)]
    def row(s,z):
        return [(w*s*wild[i]*cos(i*2*pi/n),l*s*wild[i]*sin(i*2*pi/n),z) for i in range(n)]
    rings(b,[row(1.02,-.06),row(.985,.05)],'bfae8d',False)
    rings(b,[row(.985,.05),row(.93,.75*h),row(.72,h)],green)
    for _ in range(bushes):
        a,t = r.uniform(0,2*pi),r.uniform(.2,.88)
        s = r.uniform(.07,.15)
        lathe(b,w*t*cos(a),l*t*sin(a),[(.7*h,.7*s),(.7*h+.7*s,s),(.7*h+1.7*s,.3*s)],r.choice(('6d8243','56703c','7c8b4b')),6)
    if extra:
        extra(b)
    bd.put(b,name,x,d,sea,turn,haze=haze)


def tunnel(b):
    """Road and railway across Pepparholm, down into the tunnel under Drogden."""
    b.block(-1.7,-.12,.2,14.6,.34,.03,'77736f')
    b.block(-1.7,.24,.2,14.6,.18,.03,'94826f')
    for y in (-.36,.06,.4):
        b.block(6.4,y,.27,1.7,.07,.2,'c9c3b7')
    b.block(7.1,.02,.36,.5,.86,.09,'d8d2c6')
    b.block(6.86,.02,.27,.03,.74,.12,'2c3238')


def lillgrund():
    """The 48 turbines of the wind farm, in staggered rows."""
    b,r = city_parts(),Random(48)
    for i in range(48):
        column,line = i%8,i//8
        x,d = -21.+1.98*column+.47*line+r.uniform(-.1,.1),74.1+1.42*line
        h,a = 1.02,r.uniform(0,2.1)
        b.tube((x,d,-.05),(x,d,h),.024,'c3cacd',.014,n=4)
        b.block(x,d,h,.05,.1,.045,'c3cacd')
        for k in range(3):
            c,s = cos(a+k*2*pi/3),sin(a+k*2*pi/3)
            at = lambda t,u: (x+t*c-u*s,d-.07,h+t*s+u*c)
            blade = [at(.02,-.014),at(.17,-.024),at(.54,0.),at(.17,.014),at(.02,.014)]
            b.face(blade,'cbd1d3')
            b.face(blade[::-1],'cbd1d3')
        if i%4 == 1:
            b.block(x,d,h+.045,.035,.035,.035,ruby)
    bd.put(b,'Lillgrund',0,0,sea,haze=.17)


def shipping():
    group('16  •  Trafiken på Sundet')
    isle('Pepparholm',30.7,73.7,9.6,1.5,crossing,.2,.15,'7f9a48',60,tunnel)
    isle('Saltholm',42.,79.4,12.,1.25,.03,.14,.22,'7d9750',34)
    lillgrund()
    for name,kind,l,x,d,a,hull in (
            ('Containerfartyg','container',3.1,8.2,65.3,1.05,'35506e'),
            ('Finlandsfärjan','ferry',2.7,-7.7,56.6,.12,'3b6796'),
            ('Tankfartyg','cargo',2.7,19.2,61.2,.21,'9a3a2c'),
            ('Tankfartyg på redden','cargo',2.3,25.4,66.4,.12,'2f4a42'),
            ('Lotsbåt','tug',.62,13.4,57.,2.6,'d9572f'),
            ('Bulkfartyg','cargo',2.2,-13.7,70.4,3.02,'4c4f58')):
        bd.put(bd.ship(l,kind,hull=hull),name,x,d,sea,a,haze=.1+.004*(d-50.),
               flood=.35 if kind=='ferry' else .09)
    for x,d,l,a in ((-15.6,57.8,.7,.4),(-10.6,60.4,.6,2.6),(1.9,55.4,.8,.3),(4.4,59.6,.62,2.9),
                    (16.6,55.8,.8,.5),(20.6,57.4,.66,2.7),(29.,60.2,.7,.2),(34.,63.6,.62,2.8)):
        bd.put(bd.ship(l,'sail'),'Segel på Sundet',x,d,sea,a,haze=.1)


def airliner(l):
    """A narrow-body on its approach, nose towards +x."""
    b = city_parts()
    white,fin = 'f1f2f3','35598c'
    b.tube((-.3*l,0,0),(.4*l,0,0),.055*l,white,n=8)
    b.tube((.4*l,0,0),(.5*l,0,-.012*l),.055*l,white,.012*l,n=8)
    b.tube((-.3*l,0,0),(-.5*l,0,.03*l),.055*l,white,.012*l,n=8)
    def both(points,m):
        b.face(points,m)
        b.face([(x,y,z-.004*l) for x,y,z in points[::-1]],m)
    for s in (-1,1):
        both([(.1*l,s*.04*l,-.03*l),(-.12*l,s*.46*l,.01*l),(-.17*l,s*.46*l,.01*l),(-.09*l,s*.04*l,-.03*l)][::s],'d9dde0')
        both([(-.38*l,s*.02*l,.03*l),(-.47*l,s*.17*l,.04*l),(-.51*l,s*.17*l,.04*l),(-.48*l,s*.02*l,.03*l)][::s],'d9dde0')
        b.tube((.05*l,s*.16*l,-.055*l),(-.06*l,s*.16*l,-.055*l),.026*l,'8d969d',n=7)
    for s in (-1,1):
        b.face([(-.36*l,s*.004*l,.045*l),(-.46*l,s*.004*l,.2*l),(-.52*l,s*.004*l,.2*l),(-.48*l,s*.004*l,.045*l)][::s],fin)
    b.block(.36*l,0,-.07*l,.016*l,.016*l,.05*l,'honey')
    return b


def copenhill():
    """The waste-to-energy plant with a ski slope down its roof."""
    b = city_parts()
    side = [(-.62,0),(.4,0),(.4,.4),(.2,.42),(-.62,.1)]
    for y,s in ((-.17,1),(.17,-1)):
        b.face([(x,y,z) for x,z in side][::s],'aeb7bc')
    for (x,z),(p,q) in zip(side[1:],side[2:]+side[:1]):
        b.face([(x,-.17,z),(x,.17,z),(p,.17,q),(p,-.17,q)],'7f9b58' if p<.3 and q>0 else 'aeb7bc')
    b.vertical(.31,.06,.36,.68,.035,'c3c9cc',n=8)
    return b


def zealand():
    """The far coast in the painted sky, from the chalk cliffs of Stevns to the wind farm at Middelgrunden."""
    # Close behind the edge of the water, where the sky card hangs in the app.
    foot = lens.see(0.,horizon,sea)[1]+.0002
    bd.hills('Själland',[(-31.,.2),(-22.,.24),(-16.,.27),(-10.5,.2),(-7.,.1),(-2.,.13),(3.,.11),(8.,.14),(18.,.17),(31.,.2)],
             d=95.,foot=foot,haze=.6,skirt=0,woods=('41607c','5b7b95'),canopy=.02,seed=14)
    bd.hills('Amager',[(-31.,0.),(7.6,0.),(8.7,.07),(13.,.12),(18.3,.13),(19.2,0.),(31.,0.)],
             d=92.,foot=foot,haze=.47,skirt=0,canopy=.03,seed=21,lights=(34,8.6,18.4))
    def place(u,h,d):
        x,z = lens.at(u,foot-h/lens.rise,d)
        return x,d,z
    b,r = city_parts(),Random(41)
    us = [-23.+.21*i for i in range(60)]
    top = [(.2+.025*sin(1.9*u)+r.uniform(-.012,.012))*ease((-10.2-u)/2.6) for u in us]
    for i in range(59):
        for low,high,m in ((0.,.72,'f3efe4' if i%4 else 'dcd6c8'),(.72,1.12,'7f8f62')):
            b.face([place(us[i],low*top[i],89.6),place(us[i+1],low*top[i+1],89.6),
                    place(us[i+1],high*top[i+1],89.6),place(us[i],high*top[i],89.6)],m)
    bd.put(b,'Stevns klint',0,0,0,haze=.4,paint=True)

    def stand(parts,name,u,haze=.36,turn=0.,flood=0.,d=88.2,h=0.):
        x,d,z = place(u,h,d)
        bd.put(parts,name,x,d,z,turn,haze=haze,flood=flood,paint=True,scale=1./lens.scale(d,z))
    b = city_parts()
    for i in range(64):
        u = r.uniform(11.,18.2) if i%5 else r.uniform(8.6,11.)
        w,h = r.uniform(.12,.4),r.uniform(.12,.25)*(1. if u>11. else .6)
        b.block(u-14.,r.uniform(-.2,.2),h*.5,w,.1,h,r.choice(('d8c6ab','c59a7c','b9806a','e3d9c8','cfc4b4')))
        b.block(u-14.,0.,h+.01,w*1.02,.12,.03,r.choice(('9b5a47','7d6a63','6f8f83')))
        for _ in range(2):
            b.block(u-14.+r.uniform(-.4,.4)*w,-.27,h*r.uniform(.35,.8),.022,.01,.026,'honey')
    stand(b,'Köpenhamn • hus',14.,.42)
    b = city_parts()
    for _ in range(54):
        b.block(r.uniform(-22.,8.4),0,r.uniform(.02,.075),.02,.01,.013,'honey')
    stand(b,'Själland • kustljus',0.,.3)
    # Kastrup with its control tower, and the leaning towers in Ørestad.
    b = city_parts()
    b.block(0,0,.07,1.5,.12,.12,'cdd3d6')
    b.block(-.3,-.07,.08,.6,.01,.05,'honey')
    lathe(b,.52,0,[(0,.03),(.3,.026),(.33,.075),(.4,.085),(.43,.05)],'dfe2e2',10)
    stand(b,'Kastrup',9.5)
    b = city_parts()
    for s in (-1,1):
        rings(b,[[(s*(.13+.07*t)+x*.075,y*.05,.42*t) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (0.,1.)],'cfd8dc')
    b.block(0,0,.36,.3,.05,.03,'aebac0')
    for x,w,h in ((-.62,.22,.3),(-.95,.16,.24),(.62,.14,.36),(.9,.2,.22)):
        b.block(x,0,h*.5,w,.1,h,'9fb0ba')
        b.block(x,-.06,h*.55,w*.7,.01,h*.5,'honey')
    stand(b,'Ørestad',11.7)
    stand(bd.tower(.82,.1,wall='brick',head='tent',share=.76),'Københavns Rådhus',13.1,flood=.8)
    stand(bd.tower(.78,.11,wall='brick',head='tiers',cap='bronze',share=.6),'Vor Frelsers Kirke',13.9,flood=.8)
    stand(bd.tower(.86,.15,wall='stone',head='helm',share=.6),'Christiansborg',14.75,flood=.8)
    stand(bd.tower(.72,.1,wall='brick',head='needle',share=.5),'Nikolaj Kirke',15.5,flood=.6)
    stand(bd.domed(.52,.42,wall='stone',cap='copper',portico=False),'Marmorkirken',16.3,flood=.8)
    stand(copenhill(),'Copenhill',17.5)
    b = city_parts()
    for i in range(20):
        t = i/19.
        x,h,a = -2.2+4.6*t,.36-.05*sin(pi*t),r.uniform(0,2.1)
        y = .5*sin(pi*t)
        b.tube((x,y,0),(x,y,h),.011,'b4bcc0',.006,n=4)
        for k in range(3):
            c,s = cos(a+k*2*pi/3),sin(a+k*2*pi/3)
            b.face([(x+p*c-q*s,y-.02,h+p*s+q*c) for p,q in ((0,-.007),(.05,-.012),(.17,0.),(.05,.008))],'bcc4c8')
        if i%3 == 1:
            b.block(x,y-.03,h+.02,.016,.01,.016,ruby)
    stand(b,'Middelgrunden',21.1,.22)
    for u,v,l,a in ((12.6,.4035,.62,pi-.5),(17.6,.387,.5,pi-.62)):
        stand(airliner(l),'Inflygning mot Kastrup',u,.16,a,h=(foot-v)*lens.rise)


landscape()
bridge()
ribersborg()
shipping()
zealand()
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
