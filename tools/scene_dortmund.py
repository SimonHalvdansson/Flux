"""Dortmund • spring evening at the Westfalenstadion.

Four steep stands, eight suspended roof pylons, the old brick ground at
the side and the parkland leading to the city centre. The roof and bowl
have separate contours. In the near corner the rows can be seen below
the clear strip of the roof as the camera passes the leading pylon.
"""
from math import hypot, tau, radians
from random import Random
from city_districts import District, ridge
from city_plots import fit_plot
from civic import lathe, rings, frieze, arch, archivolt, strollers, saloon
from hillside import aim_camera

distance,pitch,focus = 299.14,24.892,3.391
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),pitch,472.59)
sc['orbit_target'] = tuple(xyz(0,0,focus))
ruhr = Random(1909)
pick,uniform,random = ruhr.choice,ruhr.uniform,ruhr.random


def rotate(x,y,a,u,v):
    return x+cos(a)*u-sin(a)*v, y+sin(a)*u+cos(a)*v


yaw0 = -.456
field = -.086,1.137


def ground(u,v):
    return rotate(*field,yaw0,u,v)


def place(b,label,x=0,y=0,z=0,rotation=0):
    return b.draw(label,*ground(x,y),z,yaw0+rotation)


group('11  •  Strobelallee')
for name,a,b,rough,metal,glow in [
        ('Süd','ffcf00','ec9300',.401,.106,.171),
        ('Süd • Sockel','ffb600','bd6100',.481,.196,.108),
        ('Elfenbein','fdfbee','bdbac1',.451,.193,.072),
        ('Schwarz','445068','0e1724',.38,.27,.029),
        ('Verzinkt','b4bdc9','657087',.364,.533,.058),
        ('Faszie','ecefef','a1a7b3',.527,.26,.044),
        ('Waschbeton','aeada7','797364',.725,0.,0.),
        ('Solarzellen','435f82','1d304f',.319,.381,.062),
        ('Walmdach','74879b','3a5264',.479,.317,.016),
        ('Fenster','6885ac','203349',.231,.42,.097),
        ('Saal','dfab55','643d28',.28,.265,.845),
        ('Rauch','adacb5','574d49',.342,.194,.169),
        ('Fanshop','ffed9b','c68737',.329,.318,2.391),
        ('Rotasche','ce7443','8a4236',.73,0.,0.),
        ('Laufbahn','a54a2b','572e1f',.872,0.,0.),
        ('Rasen','7fb748','327535',.929,0.,0.),
        ('Torf','6c9d49','185634',.868,0.,0.),
        ('Wiese','8fa847','375325',.871,0.,0.),
        ('Platten','beb5a8','7c7162',.72,0.,0.),
        ('Asphalt','77767c','433f44',.781,0.,0.)]:
    surface(name,a,rough,metal,(b,(6.241,7.313,4.612),.005 if metal else .021),glow)
surface('Flutlicht','d8eeff',.26,glow=4.12)
surface('Torlicht','fff3d7',.31,glow=2.183)
surface('Warnlicht','ff4516',.18,glow=2.713)
yellow,foot,concrete,cream = 'Süd','Süd • Sockel','Waschbeton','Elfenbein'
steel,black,skin = 'Verzinkt','Schwarz','Faszie'
glass,warm,glow = 'Fenster','Saal','Fanshop'
windows = [glass,glass,glass,'Rauch',warm,'Rauch',glow,black,glass,glass]
lawn,pavers = 'Wiese','Platten'
grid_mesh('Road bed',46,78,lambda i,j:xyz(-87.135+3.795*i,-139.21+2.351*j,-.047),lawn)
podium = city_parts()
podium.block(0,0,-.053,30.842,26.019,.192,pavers)
podium.block(0,0,.042,25.833,22.743,.021,concrete)
place(podium,'Ground cover • Vorplatz')

group('12  •  Die Südtribüne')
# Lip of the terracing, back of the upper deck and the four chamfered
# corners, measured at the goal lines. The pitch stripes continue across
# the hard margins until the edge of the advertising boards.
pitchside = city_parts()
pitchside.block(0,0,.069,13.992,10.341,.073,'Torf')
for j in range(16):
    pitchside.block((j-7.5)*.804,0,.108,.801,9.051,.033,'Rasen' if j%2 else 'Torf')
pitchside.block(0,0,.132,.034,7.21,.014,cream)
for j in range(34):
    a,c = j*tau/34,(j+1)*tau/34
    pitchside.tube((.967*cos(a),.967*sin(a),.126),(.967*cos(c),.967*sin(c),.126),.019,cream,n=4)
for u in [-1,1]:
    pitchside.block(0,u*3.607,.126,11.135,.049,.022,cream)
    pitchside.block(u*5.559,0,.126,.046,7.234,.023,cream)
    for x,w in [(1.746,4.266),(.582,1.951)]:
        pitchside.block(u*(5.559-x),0,.131,.046,w,.022,cream)
        for v in [-1,1]:
            pitchside.block(u*(5.559-x*.5),.5*w*v,.131,x,.031,.023,cream)
    pitchside.block(u*5.575,0,.402,.032,.828,.037,cream)
    for v in [-1,1]:
        pitchside.vertical(5.575*u,.396*v,.111,.407,.021,cream,n=4)
        pitchside.tube((5.575*u,.396*v,.406),(5.879*u,.369*v,.133),.012,cream,n=4)
place(pitchside,'Spielfeld')


def octagon(x,y,c,z):
    return [(-x+c,-y,z),(x-c,-y,z),(x,-y+c,z),(x,y-c,z),
            (x-c,y,z),(-x+c,y,z),(-x,y-c,z),(-x,-y+c,z)]


def interpolate(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))


bowl = city_parts()
for i in range(32):
    t = i/32
    h = .276+2.873*t
    x,y,c = 6.51+4.124*t,4.419+4.146*t,1.056+1.371*t
    rows = [octagon(x,y,c,h),octagon(x+.133,y+.133,c+.043,h),octagon(x+.133,y+.133,c+.043,h+.091)]
    for j in range(8):
        for k in [0,1]:
            a,b = rows[k],rows[k+1]
            q = (j+1)%8
            mat = black if i in [0,1,14,15,17] else yellow if j==2 or (i//4+j)%3 else foot
            bowl.add([a[j],a[q],b[q],b[j]],[(0,1,2,3)],mat)
        if i and i%5==0:
            for k in range(2 if j%2 else 6):
                a = (k+.5)/(2 if j%2 else 6)
                p = interpolate(rows[0][j],rows[0][(j+1)%8],a)
                bowl.block(*p,.228,.227,.142,black)
place(bowl,'Ränge und Logen')


group('13  •  Haupttribüne')
# Local x along a stand, local negative y outwards.
x_span,y_span = 10.874,8.779
cut = 2.481
walls = octagon(x_span,y_span,cut,0)
panes = [black,glass,glass,warm,glass,glow,glass,'Rauch',glass]
for j in range(8):
    ax,ay,_ = walls[j]
    bx,by,_ = walls[(j+1)%8]
    leg = hypot(bx-ax,by-ay)
    angle = atan2(by-ay,bx-ax)
    bays = max(4,round(leg/.726))
    a = city_parts()
    panel = leg/bays
    # Four different eras of construction meet at the corners. The
    # wraparound glass switches to perforated steel on the steep stands.
    a.block(0,.36,1.729,leg,.686,3.238,black)
    for i in range(bays):
        x = -leg*.5+panel*(i+.5)
        edge = i in (0,bays-1)
        end = not j%2 and i in (1,2,bays-2,bays-3)
        stair = j%2 or end
        skin_depth = .29 if stair else .13 if j%4 else .19
        for row in range(5):
            z = row*.586+.486
            m = pick(panes)
            if stair:
                m = 'Rauch' if i%2 else glass
            if row==0:
                m = pick([warm,glass,glow,black])
            a.block(x,-skin_depth*.64,z+.217,panel-.019,skin_depth,.508,m)
            for k in (1,2):
                a.block(x+panel*(k/3-.5),-skin_depth*1.181,z+.222,
                        .019,.024,.504,steel if stair else black)
            if row==3 and not j%2:
                a.block(x,-skin_depth*1.387,z+.218,panel*.956,.082,.417,
                        pick([steel,concrete,'Walmdach']))
            if stair and row!=0:
                for t in [-1,1]:
                    a.tube((x-t*panel*.473,-.371,z-.013),(x+t*panel*.473,-.371,z+.519),
                           .024,steel,n=4)
            elif row%2==0 and j in (2,6):
                for k in range(3):
                    a.block(x,-.197,z+.084+.128*k,panel-.029,.039,.054,steel)
        a.block(x-panel*.497,-skin_depth*.97,1.742,.056,.142,3.286,
                skin if edge or i%3==0 else steel)
        if i%2==0:
            a.block(x,-.166,.192,panel*.644,.391,.257,black)
            a.block(x,-.417,.336,panel*.816,.169,.083,yellow)
            a.block(x,-.396,.206,.036,.061,.327,yellow)
        if i%4==1:
            a.block(x,-.323,.671,panel,.613,.093,steel)
            a.block(x,-.611,.645,panel-.014,.037,.046,'Torlicht')
    for row in range(6):
        h = row*.586+.42
        a.block(0,-.241,h,leg,.249,.087,steel)
        a.block(0,-.366,h-.021,leg,.042,.043,black)
    a.block(0,-.341,1.272,leg+.048,.137,.243,black)
    if j in (0,2,4):
        a.block(0,-.424,1.331,leg-.018,.038,.052,yellow)
    a.block(0,-.226,3.342,leg+.077,.518,.227,skin)
    a.block(0,-.516,3.326,leg,.044,.051,black)
    # The two stair cores at the ends stand proud of the glazed wall.
    if not j%2:
        for s in [-1,1]:
            o = s*(leg*.5-.939)
            a.block(o,-.489,1.863,1.251,.687,3.598,concrete)
            a.block(o,-.781,1.716,.877,.213,3.334,glass)
            for k in range(8):
                h = .439+k*.392
                a.block(o,-.885,h,.919,.056,.049,steel)
                a.tube((o-.391,-.919,h),(o+.391,-.919,h+.366),.019,skin,n=4)
                a.tube((o+.391,-.919,h),(o-.391,-.919,h+.366),.019,skin,n=4)
                if k%3==0:
                    a.block(o,-.904,h+.143,.578,.028,.179,warm)
            a.block(o,-.473,3.666,1.318,.937,.116,'Walmdach')
            for k in [-1,1]:
                a.block(o+k*.434,-.921,1.79,.083,.084,3.361,concrete)
    place(a,'Stadion • Glasfassade',.5*(ax+bx),.5*(ay+by),rotation=angle)

group('14  •  Stahlfachwerk')
# The inside edge is translucent. Individual strips of photovoltaics
# cover the upper slopes, clear of the ribs and perimeter gutter.
outer = octagon(11.391,9.293,2.515,3.604)
inner = octagon(6.646,4.788,.794,4.033)


def roof_point(j,u,v,h=0):
    """Interpolate along a stand, then inwards from the gutter to the lip."""
    nxt = (j+1)%8
    a = interpolate(outer[j],outer[nxt],u)
    b = interpolate(inner[j],inner[nxt],u)
    x,y,z = interpolate(a,b,v)
    return x,y,z+h+.116*sin(pi*v)


roof = city_parts()
for j in range(8):
    def plane(u,v,h=0):
        return roof_point(j,u,v,h)

    steps = [0,.179,.371,.542,.691,.802,.943,1.]
    for lo,hi in zip(steps,steps[1:]):
        roof.add([plane(u,v) for u,v in [(0,lo),(1,lo),(1,hi),(0,hi)]],
                 [(0,1,2,3)],'c1cfdb' if lo>.76 else skin)
    for u,v,r,m in [(0,.023,.086,steel),(0,.771,.069,steel),(0,1.,.112,black)]:
        roof.tube(plane(u,v),plane(1,v),r,m,n=5)
    spans = 7 if j%2 else 23 if j%4==0 else 18
    for k in range(spans):
        u = k/spans
        if not j%2 and j!=6 and 1<k<spans-2:
            for i in range(5):
                v = .047+i*.137
                shade = 'Solarzellen' if (k+5*i)%9 else 'Walmdach'
                roof.add([plane(u+t/spans,v+q,.031)
                          for t,q in [(.03,0),(.97,0),(.97,.124),(.03,.124)]],
                         [(0,1,2,3)],shade)
        for i in range(len(steps)-1):
            v,w = steps[i],steps[i+1]
            roof.tube(plane(u,v,.053),plane(u,w,.053),
                      .044 if k%4==0 else .021,steel if k%3 else cream,n=4)
        if not j%2 and k%4==0 and k:
            for v in [.023,.163,.873]:
                roof.tube(plane(u,v,-.022),plane(u,v,-.351),.036,steel,n=4)
            roof.tube(plane(u,.026,-.351),plane(u,.92,-.359),.051,steel,n=4)
        end = (k+.79)/spans
        roof.tube(plane(u,.967,-.212),plane(end,.967,-.212),.047,'Flutlicht',n=5)
        for hanger in (u,end):
            roof.tube(plane(hanger,.967,-.212),plane(hanger,1.),.018,steel,n=4)
    # A triangulated edge girder joins the radial trusses.
    for h in (0.,.337):
        roof.tube(plane(0,.654,h),plane(1,.654,h),.053,steel,n=5)
    for k in range(spans):
        high = .337*(k%2)
        roof.tube(plane(k/spans,.654,high),plane((k+1)/spans,.654,.337-high),.026,steel,n=4)
place(roof,'Dachbinder')


# The eight roof masts stand OUTSIDE the bowl, two per corner. The
# diagonal backstays tie into the lower buttresses. Pairs of inclined
# yellow hangers suspend the inner ring, well above the spectators.
for j in [0,2,4,6]:
    u,v,_ = outer[j]
    t,w,_ = outer[j+1]
    angle = atan2(w-v,t-u)
    length = hypot(t-u,w-v)
    def shoe(fraction,run,offset=0):
        # Express a point on the curved roof in the pylon's local axes.
        X,Y,Z = roof_point(j,fraction,run,offset)
        x,y = rotate(0,0,-angle,X-(u+t)*.5,Y-(v+w)*.5)
        return x,y,Z

    pylons = city_parts()
    for sign in [-1,1]:
        x = sign*(length*.5-.483)
        y = -.851
        cap = (x,y,6.402)
        z = 4.121
        frieze(pylons,x,y,[(.043,.858,.936),(.487,.856,.958),(.848,.469,.568)],concrete)
        frieze(pylons,x,y,[(.842,.332,.474),(4.063,.478,.553),(6.578,.288,.389)],yellow)
        for s in [-1,1]:
            pylons.block(x+s*.172,y,3.546,.053,.531,5.428,yellow)
        for dz,size in [(.947,.489),(3.676,.557),(4.114,.762),(6.29,.402),(6.417,.408)]:
            pylons.block(x,y,dz,size,size+.148,.127,foot)
        pylons.vertical(x,y,6.554,6.674,.071,'Warnlicht',n=6)
        # Steel plate forks and anchor shoes are visibly wider than the
        # individual tension rods. The outer yellow A meets the perimeter.
        for s in [-1,1]:
            a = x+s*1.936
            b = (a,y+.115,z-.407)
            pylons.tube(cap,b,.096,yellow,n=6)
            pylons.tube(b,(x,y,1.236),.083,yellow,n=6)
            pylons.tube(b,(x,y,z-.118),.135,yellow,n=6)
            pylons.block(a,y+.119,z-.407,.217,.256,.248,foot)
        for along in [.071,.228]:
            fraction = .5+sign*(.5-along)
            end = shoe(fraction,1.)
            pylons.tube((x,y,6.363),end,.086,yellow,n=6)
            pylons.tube((x,y,6.514),shoe(fraction,1.,.139),.026,steel,n=5)
            pylons.block(*end,.224,.233,.343,foot)
        # The short stay lands on the upper chord of the transverse
        # girder. The lower pair fan inwards as the roof narrows.
        fraction = .5+x/length
        head = shoe(fraction,.654,.337)
        pylons.tube((x,y,6.363),head,.118,yellow,.078,n=6)
        pylons.block(*head,.221,.214,.188,foot)
        pylons.tube((x,y,3.481),(x,y+.997,3.494),.169,steel,n=5)
        for side in [-1,1]:
            a = x+side*.254
            pylons.tube((a,y,3.803),shoe(.5+a/length,.371),.061,steel,n=5)
        # Aim the amber uplight at the pylon. The fixture is shielded
        # below the first cross-bar.
        a,b = rotate((u+t)*.5,(v+w)*.5,angle,x,y-.82)
        c,d = rotate((u+t)*.5,(v+w)*.5,angle,x,y)
        lamp('Pylon • Uplight',xyz(*ground(a,b),1.051),7.163,.523,'fff293',xyz(*ground(c,d),4.117))
    place(pylons,'Stahlpylone',(u+t)*.5,(v+w)*.5,rotation=angle)


group('15  •  Letzter Anpfiff')
# The translucent rim is suspended between open triangular brackets.
# Smaller concourse lights and floodlights run on separate colour keys.
arches = city_parts()
for j in range(8):
    nxt = (j+1)%8
    p,q = outer[j],outer[nxt]
    s,t = inner[j],inner[nxt]
    for h in [-.046,-.429]:
        arches.tube((p[0],p[1],p[2]+h),(q[0],q[1],q[2]+h),.051,steel,n=5)
    count = 5 if j%2 else 21
    for i in range(count):
        u,v = interpolate(p,q,i/count),interpolate(p,q,(i+1)/count)
        arches.tube((*u[:2],u[2]-.051),(*v[:2],v[2]-.416),.023,steel,n=4)
        arches.tube((*v[:2],v[2]-.044),(*u[:2],u[2]-.42),.023,steel,n=4)
        if i%4==2:
            a = interpolate(u,v,.5)
            arches.block(a[0],a[1],a[2]-.254,.193,.176,.087,'Torlicht')
    if j%2:
        for h in [-.261,-.146]:
            arches.tube((s[0],s[1],s[2]+h),(t[0],t[1],t[2]+h),.046,steel,n=4)
    else:
        # Cross-ties support the upswept cantilevers over the crowd.
        for u in [.023,.188,.48,.621,.862]:
            a,b = interpolate(p,q,u),interpolate(s,t,u)
            c,d = interpolate(p,q,u+.118),interpolate(s,t,u+.117)
            point = interpolate(a,b,.491)
            arches.tube(interpolate(a,b,.057),(point[0],point[1],point[2]+.614),.063,skin,n=5)
            arches.tube((point[0],point[1],point[2]+.614),interpolate(c,d,.921),.049,steel,n=5)
        for u in [.228,.612,.881]:
            k = interpolate(s,t,u)
            lamp('Rasen • Standlicht',xyz(*ground(*k[:2]),3.827),74.622,1.87,
                 'bfd9ff',xyz(*ground(k[0]*.341,k[1]*.34),.882))
place(arches,'Stahlbinder • Vorderkante')

# Dark fins shade the lower foyer behind the entrances. Stairways and
# ramps bridge the change in elevation outside each turnstile.
for side in [-1,1]:
    gate = city_parts()
    for i in [-3,-2,-1,0,1,2,3]:
        x = i*1.988
        gate.block(x,-.319,.62,1.816,.417,.711,black)
        for t in range(4):
            a = x+(t-1.5)*.401
            gate.block(a,-.541,.636,.379,.049,.613,pick([glass,'Rauch',warm,glow]))
            gate.block(a-.201,-.57,.627,.037,.047,.671,steel)
            gate.block(a,-.663,.966,.329,.161,.053,yellow)
        gate.block(x,-.646,1.126,1.971,1.371,.137,steel)
        gate.block(x,-1.329,1.087,1.843,.061,.118,black)
        gate.block(x,-1.363,1.121,1.877,.036,.053,yellow)
        gate.block(x,-1.311,.975,1.847,.084,.046,'Torlicht')
        gate.vertical(x-.934,-1.078,.071,1.136,.043,steel,n=5)
        for n in range(5):
            gate.block(x,-.977-n*.153,.301-n*.051,1.978,.619,.079,concrete)
        for t in [-.91,.91]:
            gate.tube((x+t,-1.02,.619),(x+t,-1.923,.413),.017,steel,n=4)
        for k in [0,1,2]:
            # Short chrome crowd control gates with yellow safety stripes.
            u = x+(k-1)*.61
            gate.vertical(u,-2.383,.041,.372,.022,steel,n=4)
            gate.vertical(u,-2.891,.041,.372,.022,steel,n=4)
            gate.block(u,-2.641,.31,.031,.537,.056,yellow)
    place(gate,'Einlass',0,side*y_span,rotation=pi if side>0 else 0)
    for x in [-6.173,-2.367,1.076,5.245]:
        lamp('Drehkreuz',xyz(*ground(x,side*10.187),1.516),1.886,.717,
             'ffdc91',xyz(*ground(x,side*11.739),.014))
for s in [-1,1]:
    for i in range(24):
        x = s*(10.554+uniform(.17,.531))
        y = -5.891+i*.51
        z = 1.394+.162*(i%4)
        ribs = city_parts()
        ribs.block(0,0,z,.121,.267,.263,pick([steel,black,yellow,glass]))
        place(ribs,'Nord und Süd • Brüstung',x,y)
# Names of the home and away ends are picked out in yellow along the
# black entrance canopy. A physical board keeps the letter relief small.
def stand_sign(x,y,text,a,scale):
    font = dict(N='9db99',D='e999e',O='69996',R='e9ea9',S='78e1e',U='99996',
                T='f6666',E='f8e8f',W='99ff9',B='e9e9e',L='8888f',A='69f99',
                F='f8e88',I='f666f',P='e9e88')
    b = city_parts()
    b.block(0,0,0,(len(text)*5+.549)*scale,.083,scale*7.319,black)
    for k,c in enumerate(text):
        pattern = font[c]
        for i,char in enumerate(pattern):
            for t in range(4):
                if int(char,16)&(8>>t):
                    x0 = ((k+.5-len(text)/2)*5-2+t)*scale
                    z = (1.5-i)*scale
                    b.add([(x0+dx*scale,-.056,z+dz*scale) for dx,dz in
                           [(0,0),(1,0),(1,1),(0,1)]],[(0,1,2,3)],yellow)
    place(b,'Schwarzgelb',x,y,2.397,a)


stand_sign(0,-9.304,'WESTFALENSTADION',0,.079)
stand_sign(x_span+.446,0,'SUED',pi/2,.108)


group('16  •  Westfalenpark')
# On the north side the railway embankment is fringed with chestnuts
# and backs onto the older houses of Kreuzviertel. Keep the last row
# low and warm in haze above the tapering lower roofs.
palette = ['brick','sandstone','white','cream','e1c3aa','874837',
           'aa735c','c6b2a3','ebe3d8','bb9177','ba6437','c1b0a1']
roofs = ['slate','zinc','5a6170','tile','redtile','slate','ac7156']
# The three rows face two taller lines of flats. Reserve the exhibition
# halls and the landmarks on the same plan before placing smaller houses.
landmarks = [(-1.262,31.226,1.076),(-6.389,30.496,1.076),
             (25.287,28.523,1.132),(-13.562,23.861,2.053)]


def buildable(x,d,r):
    u,v = rotate(0,0,-yaw0,x-field[0],d-field[1])
    if -49.38-r<u<-27.86+r and 2.66-r<v<12.46+r:
        return False
    if -13.1-r<u<-.781+r and 12.893-r<v<19.998+r:
        return False
    return all(hypot(x-X,d-D)>r+R for X,D,R in landmarks)


for k,(d,haze) in enumerate([(39.416,.506),(31.512,.321),(23.143,.176)]):
    row = District('Kreuzviertel • Dachlandschaft',1914-k,haze,roof_course=.064)
    x = -69.061
    while x<69.:
        u = uniform(1.482,3.168)
        v = d+uniform(-.771,.787)
        storeys = ruhr.randint(3,6)
        h = storeys*uniform(.382,.596)+(.476 if k==0 else 0.)
        rot = uniform(-.159,.176)
        w,L = fit_plot(u,uniform(1.667,3.377),rot)
        wall,cover,bays = pick(palette),pick(roofs),ruhr.randint(3,5)
        style,rise = pick(['gable','hip','flat','hip']),uniform(.416,.738)
        if buildable(x+.5*u,v,hypot(w,L)*.5+.081):
            row.house(x+.5*u,v,-.096,w,L,h,storeys,wall,cover,rot,bays=bays,
                      style=style,rise=rise,chimneys=1)
        x += u+uniform(.031,.362)
    if k<2:
        for j in range(5):
            x = -39.388+j*19.34+k*4.417
            height,wall,cover=uniform(3.873,5.382),pick(['847471','9da0a9','ac957b']),pick(roofs)
            if buildable(x,d-4.016,2.119):
                row.house(x,d-4.016,-.117,3.261,2.311,height,10,wall,cover,
                          .187,bays=6,style='flat',chimneys=0)

# The tower of St Reinoldi, the old brewery's illuminated U, and the
# thin double deck of the Florian punctuate the otherwise low skyline.
inner = District('Wallring',1012,.311)
for i,(x,d,_) in enumerate(landmarks[:3]):
    church = city_parts()
    church.block(0,0,.737,1.718,2.369,1.612,('brick','sandstone','brick')[i])
    frieze(church,0,0,[(1.532,1.82,2.447),(2.351,.128,1.981)],'slate')
    for sign in (-1,1):
        arch(church,sign*.494,-1.207,.378,.251,.814,.193,glass,6)
        for j in range(4):
            church.block(sign*.866,(j-1.5)*.546,.942,.037,.254,.783,warm if i==j else glass)
    inner.finish(church,x,d,-.001)
inner.lantern(-1.262,31.226,-.063,5.907,.947,'b8a891','copper',dome=True)
inner.lantern(-6.389,30.496,-.063,5.046,.981,'b19169','slate')
inner.lantern(25.287,28.523,-.063,5.776,1.137,'ce9557','slate')
brew = city_parts()
brew.block(0,0,2.111,2.94,1.85,4.382,'brick')
for i in range(7):
    brew.block((i-3)*.372,-.936,2.291,.219,.108,3.699,'303144')
    for side in (-1,1):
        brew.block(side*1.471,(i-3)*.231,2.291,.043,.144,3.699,glass)
for j in range(7):
    brew.block(0,0,.361+.588*j,3.01,1.967,.084,concrete)
brew.block(0,0,4.424,3.079,1.989,.367,concrete)
brew.block(0,0,4.849,2.03,1.534,.579,black)
brew.block(0,0,5.139,2.117,1.723,.101,skin)
for i in range(4):
    for side in [-1,1]:
        a = i*pi*.5
        x,y = rotate(0,0,a,side*.344,-.412)
        brew.block(x,y,5.939,.188,.193,1.146,yellow)
    for j in range(8):
        a,b = pi+j*pi/8,pi+(j+1)*pi/8
        brew.tube((*rotate(0,0,i*pi*.5,.346*cos(a),-.412),5.401+.317*sin(a)),
                  (*rotate(0,0,i*pi*.5,.346*cos(b),-.412),5.401+.317*sin(b)),.093,yellow,n=6)
inner.finish(brew,-13.562,23.861,0,.321)
lamp('U • Leuchtfeuer',xyz(-13.106,22.699,5.711),5.172,.573,
     'ffce51',xyz(-13.56,23.579,5.863))

florian = city_parts()
lathe(florian,0,0,[(-.059,.529),(1.233,.467),(6.281,.283),(7.158,.249)],concrete,20)
for z,r in [(6.382,.678),(6.823,.697),(7.174,.597),(7.523,.431)]:
    florian.vertical(0,0,z-.115,z+.052,r,steel,n=20)
    if z<7.174:
        florian.vertical(0,0,z+.047,z+.401,r-.074,glass,r-.023,n=20)
        for i in range(20):
            a = i*tau/20
            florian.vertical(cos(a)*(r-.047),sin(a)*(r-.047),z+.041,z+.393,.029,
                             warm if i%3==1 else concrete,n=5)
    florian.vertical(0,0,z+.022,z+.063,r+.031,cream,n=20)
florian.vertical(0,0,7.129,8.319,.191,skin,.153,n=12)
for i in range(7):
    z = 8.263+i*.209
    florian.vertical(0,0,z,z+.217,.103-i*.008,cream if i%2 else 'b83223',n=7)
florian.vertical(0,0,9.731,9.843,.044,'Warnlicht',n=6)
florian.draw('Florianturm',10.083,13.116,0)
for side in [-1,1]:
    lamp('Westfalenpark • Turm',xyz(10.327+side*1.744,12.296,3.649),
         5.861,.819,'ffdbaf',xyz(10.083,13.116,6.961))

ridge('Ardey',1924,41.716,1.385,.596,.646,('658161','3c5446'),trees=284)
ridge('Ruhrhöhen',1909,51.414,1.633,.971,.785,('7e8a7a','515961'),trees=149)


group('17  •  Rote Erde')
# East of the new ground the old oval still has its cinder track and
# brick entrance gates. The low terracing runs under a covered grandstand.
old = -6.881,15.761
oval = city_parts()
for r,k,h,mat in [(5.626,2.729,.021,concrete),(5.461,2.594,.058,'Rotasche'),
                   (5.379,2.512,.074,'Laufbahn'),(4.796,2.028,.087,'Rasen')]:
    lathe(oval,0,0,[(h-.088,r),(h,r)],mat,56,stretch=k/r)
for j in range(64):
    a,b = j*tau/64,(j+1)*tau/64
    for i in range(4):
        x,y = (4.88+.142*i),(2.098+.11*i)
        oval.tube((x*cos(a),y*sin(a),.089),(x*cos(b),y*sin(b),.089),.009,cream,n=4)
    for i in range(3):
        x,y = 5.511+.163*i,2.636+.163*i
        if 16<j<29 or 40<j<54:
            oval.tube((x*cos(a),y*sin(a),.14+.117*i),(x*cos(b),y*sin(b),.14+.117*i),
                      .136,'brick',n=4)
for sign in [-1,1]:
    oval.block(3.119*sign,0,.106,.028,3.113,.023,cream)
    oval.block(0,1.553*sign,.106,6.228,.024,.023,cream)
    for u in [-1,1]:
        oval.vertical(3.146*sign,.215*u,.078,.317,.017,cream,n=4)
    oval.block(3.134*sign,0,.324,.039,.464,.028,cream)
oval.block(0,0,.099,.027,3.142,.036,cream)
oval.block(-.33,3.519,.34,6.76,1.118,.773,'brick')
oval.block(-.33,3.619,1.013,6.842,.928,.659,'815143')
oval.block(-.33,3.126,1.388,7.046,2.414,.169,'zinc')
oval.block(-.33,2.061,1.37,7.18,.317,.239,cream)
for j in range(14):
    x = -3.241+j*.449
    oval.vertical(x,2.651,.089,1.319,.038,black,n=4)
    oval.block(x,3.111,.963,.351,.143,.47,pick(panes))
for u in [-1,1]:
    for v in [-1,1]:
        x,y = 4.227*u,2.417*v
        oval.vertical(x,y,0,2.873,.034,steel,n=5)
        oval.block(x,y,2.881,.461,.147,.246,concrete)
        for j in range(3):
            oval.block(x+.14*(j-1),y-.078,2.893,.128,.043,.207,'Torlicht')
place(oval,'Stadion Rote Erde',*old)


# The circular Westfalenhalle, parallel barrel vaults, and old stone gate
# on the exhibition site sit beyond the north entrances of the stadium.
group('18  •  Westfalenhallen')
hall = city_parts()
lathe(hall,0,0,[(-.061,5.517),(1.613,5.533)],'brick',34,stretch=.779)
lathe(hall,0,0,[(1.432,5.493),(2.032,5.531)],'Fenster',34,stretch=.789)
lathe(hall,0,0,[(1.946,5.589),(2.191,5.032),(2.493,3.789),(2.68,2.314),
                (2.738,.681)],'zinc',34,stretch=.782)
for i in range(34):
    a = i*tau/34
    x,y = 5.526*cos(a),4.31*sin(a)
    hall.vertical(x,y,.057,1.976,.091,concrete,n=5)
    if i%2:
        hall.tube((x,y,1.989),(.618*x,.618*y,2.59),.039,steel,n=5)
    hall.block(.987*x,.987*y,1.59,.278,.23,.318,pick(panes))
for sign in [-1,1]:
    hall.block(4.354*sign,-3.983,.461,1.928,2.221,1.108,'brick')
    hall.block(4.354*sign,-3.983,1.083,2.042,2.462,.173,steel)
place(hall,'Westfalenhalle 1',-22.716,.456)
for i in range(5):
    b = city_parts()
    b.block(0,0,.818,4.112,9.621,1.744,concrete if i%2 else 'brick')
    for k in range(9):
        x = -1.59+k*.399
        b.block(x,-4.831,1.319,.301,.05,.482,pick(windows))
    for k in range(14):
        a,c = k*pi/14,(k+1)*pi/14
        b.add([(2.102*cos(x),y,1.606+.791*sin(x))
               for x,y in [(a,-4.881),(a,4.881),(c,4.881),(c,-4.881)]],[(0,1,2,3)],skin)
        for sign in [-1,1]:
            b.add([(2.102*cos(x),sign*4.882,1.606+.793*sin(x)) for x in (a,c)]+
                  [(0,sign*4.882,1.604)],[(0,1,2) if sign<0 else (2,1,0)],'brick')
        # Narrow zinc ribs follow the barrel vault all the way down
        # to its spring line. Two runs of roof lights sit between ribs.
        for j in range(7):
            y=(j-3)*1.579
            b.tube((2.102*cos(a),y,1.606+.791*sin(a)),
                   (2.102*cos(c),y,1.606+.791*sin(c)),.029,steel,n=5)
        if k in (4,5,8,9):
            for j in range(6):
                y=(j-2.5)*1.579
                b.add([(2.102*cos(t),y+offset,1.625+.791*sin(t))
                       for t,offset in ((a,-.582),(a,.582),(c,.582),(c,-.582))],
                      [(0,1,2,3)],glass if (i+j)%3 else 'Rauch')
    place(b,'Messe • Halle',-30.037-i*4.296,7.56)
gate = city_parts()
for i in range(-3,4):
    x = i*1.377
    gate.block(x,0,.644,1.364,.953,1.284,'brick')
    arch(gate,x,-.49,.036,.922,1.089,.421,black,8)
    archivolt(gate,x,-.532,.704,.469,.441,.107,.073,'Rotasche',8)
gate.block(0,0,1.332,9.721,1.147,.152,concrete)
for sign in [-1,1]:
    gate.block(sign*4.583,0,.897,.638,1.163,1.776,'brick')
    gate.block(sign*4.583,0,1.824,.731,1.221,.103,cream)
place(gate,'Kampfbahn • Tore',-18.471,8.398,-.053,rotation=-.371)

# Small club buildings and the training ground on the far side. Their
# pitched roofs are lower than the floodlights around the old stadium.
for i in range(9):
    u,v = ground(21.316+i*4.518,2.294+.841*sin(i*1.646))
    row = District('Am Stadion',1991+i,.011,roof_course=.073)
    row.house(u,v,.031,4.276,2.531,1.724,3,
              pick(['d89462','white','brick','93614d']),
              pick(roofs),yaw0,style='hip',bays=6,rise=.687,roof_detail=True)
    s = city_parts()
    s.block(0,0,.083,4.37,2.881,.268,'brick')
    s.draw('Clubhaus • Sockel',u,v,0,yaw0)


group('19  •  Anreise')
# Widths in stadium coordinates. The tram reservation changes grade
# slightly before the platforms, then continues under two lines of trees.
route,kerb = city_parts(),city_parts()
for n,(x,y,dx,dy) in enumerate([(0,-15.446,136,6.526),(0,-24.244,127,4.872),
                  (17.146,-8.142,3.453,35.671),(-16.,-11.291,3.26,31.081),
                  (0,-19.591,2.282,18.5),(-27.634,-5.921,24.917,1.861)]):
    route.block(x,y,-.066-.001*n,dx,dy,.182,pavers)
# Continue the entrance walks from the tram stops to the hall doors,
# and between the forecourt and the allotments on the east side.
route.block(-22.861,-5.431,-.021,12.611,1.384,.081,pavers)
route.block(-39.734,-1.461,-.017,1.103,9.428,.069,pavers)
route.block(-39.016,2.441,-.017,19.914,.615,.062,pavers)
route.block(32.384,4.799,-.025,29.872,.897,.083,pavers)
route.block(34.953,-1.231,-.028,32.926,1.033,.085,pavers)
for y in [-16.372,-24.926]:
    route.block(0,y,.027,146,2.023,.023,'Asphalt')
    for t in (-1,1):
        route.block(0,y+.922*t,.05,133,.031,.034,cream)
    for i in range(-45,46):
        route.block(i*1.233,y,.053,.587,.027,.016,cream)
    for x in [-16.,.117,17.13]:
        for j in range(7):
            route.block(x+(j-3)*.143,y,.046,.084,1.731,.021,cream)
for x in [-16.223,17.321]:
    route.block(x,-7.756,.049,1.317,15.298,.023,'Asphalt')
    for t in [-1,1]:
        route.block(x+.612*t,-7.752,.057,.039,15.303,.037,cream)
    for i in range(12):
        route.block(x,-14.669+1.228*i,.072,.031,.519,.014,cream)
    for y in [-4.613,-11.781,-15.884]:
        for i in range(8):
            route.block(x,y+.134*(i-4),.08,1.27,.077,.025,cream)
for x in (-9.6,-5.541,6.934,11.317):
    route.block(x,-14.984,.047,1.654,.566,.067,concrete)
    route.block(x,-14.937,.091,1.454,.342,.013,cream)
    for u in [-.633,.633]:
        kerb.vertical(x+u,-14.71,.056,.569,.024,'iron',n=5)
    kerb.block(x,-14.64,.276,1.376,.043,.471,glass)
    kerb.block(x,-14.883,.579,1.533,.589,.048,yellow)
    kerb.block(x,-14.765,.231,1.072,.156,.046,'timber')
    kerb.block(x,-14.619,.432,.873,.052,.093,black)
    kerb.block(x,-14.659,.439,.417,.027,.051,'Torlicht')
for j in range(14):
    u = (j-6.5)*4.416
    kerb.vertical(u,-15.02,.051,.947,.018,black,n=5)
    kerb.tube((u,-15.018,.895),(u,-15.458,1.037),.014,black,n=4)
    kerb.block(u,-15.45,1.046,.112,.143,.044,steel)
    kerb.block(u,-15.45,1.021,.093,.137,.013,'Torlicht')
    lamp('Strobelallee',xyz(*ground(u,-15.427),.981),2.266,.32,
         'ffc980',xyz(*ground(u-.081,-15.683),.031))
place(route,'Ground cover • Strobelallee')
place(kerb,'Haltestellen')


def coach_stop(x,y,angle,paint):
    coach = city_parts()
    coach.block(0,0,.154,1.544,.34,.126,black)
    coach.block(0,0,.228,1.577,.359,.178,paint)
    coach.block(0,0,.361,1.587,.349,.192,black)
    coach.block(0,0,.47,1.604,.37,.047,paint)
    coach.block(.206,0,.514,.583,.274,.061,steel)
    coach.block(-.397,0,.511,.387,.269,.052,skin)
    for j in range(5):
        coach.block(.095+.059*j,0,.55,.014,.244,.019,black)
    for t in [-1,1]:
        coach.block(-.019,.182*t,.267,1.527,.025,.047,cream)
        for i in range(10):
            coach.block(-.703+i*.156,.18*t,.374,.144,.022,.132,
                        pick([glass,'Rauch',glass,warm]))
        for i in [-.486,.109,.628]:
            coach.block(i,.191*t,.267,.133,.017,.289,black)
            coach.block(i,.205*t,.294,.117,.016,.209,glass)
        for i in [-.501,.487]:
            coach.tube((i,.126*t,.112),(i,.196*t,.112),.079,'252639',n=16)
            coach.tube((i,.194*t,.112),(i,.207*t,.112),.049,steel,n=8)
        coach.block(.795,t*.13,.191,.051,.067,.048,'Flutlicht')
        coach.block(-.796,t*.141,.196,.038,.042,.08,'Warnlicht')
    coach.block(.794,0,.346,.034,.327,.161,'Rauch')
    coach.block(.812,0,.436,.031,.293,.043,black)
    coach.block(.836,0,.439,.028,.156,.033,'Torlicht')
    place(coach,'Mannschaftsbus',x,y,.0385-(.112-.079),angle)


for u in [-9.654,-5.729,6.873,11.461]:
    coach_stop(u,-15.899,0,pick([yellow,foot,yellow]))
coach_stop(3.093,-16.803,pi,'f9f5e7')
traffic = []
for i in range(28):
    x,y = uniform(-38.91,32.019),pick([-25.365,-24.469,-16.819])
    if min(abs(x-u) for u in [-16.,0.,3.,17.134])<1.154:
        continue
    L = uniform(.491,.653)
    paint = pick(['7f2017','40969b','fcf4ee','24303c','4698cb','c1bdbe','093a58'])
    if any(y==d and abs(x-u)<(L+w)*.5+.341 for u,d,w in traffic):
        continue
    traffic.append((x,y,L))
    saloon('Auf der B1',*ground(x,y),.0385,L,yaw0+(pi if y!=-24.469 else 0),paint)

# Lines U45 and U46 • red-and-white articulated cars. The ties and
# ballast are part of the paving. The contact wire and rails stand proud.
tracks = city_parts()
tracks.block(0,-22.962,.058,144,1.451,.091,concrete)
for i in range(-244,244):
    tracks.block(i*.159,-22.962,.104,.063,1.213,.034,'timber')
place(tracks,'Ground cover • Schotter')
rail = city_parts()
for v in (-23.262,-22.661):
    for t in (-1,1):
        rail.block(0,v+.099*t,.127,109,.026,.034,steel)
    rail.block(0,v,.958,109,.011,.011,black)
for i in range(-11,12):
    u=i*3.661
    rail.vertical(u,-22.952,.041,1.162,.024,steel,n=5)
    rail.block(u,-22.954,1.046,.042,.963,.041,black)
    for t in [-1,1]:
        rail.vertical(u,-22.9615+t*.3005,.956,1.06,.02,steel,n=4)
place(rail,'Oberleitung')
for j in range(6):
    tram = city_parts()
    tram.block(0,0,.138,1.847,.329,.103,'b72c2b')
    tram.block(0,0,.318,1.832,.327,.259,skin)
    tram.block(0,0,.308,1.848,.339,.159,black)
    tram.block(0,0,.189,1.872,.341,.066,'d6382a')
    tram.block(0,0,.467,1.809,.328,.067,skin)
    tram.block(.014,0,.509,.783,.291,.036,concrete)
    for i in range(10):
        x=(i-4.5)*.181
        tram.block(x,0,.313,.158,.351,.123,pick([glass,'Rauch',warm]))
    for x in [-.701,.62]:
        tram.block(x,0,.299,.176,.367,.346,'c42528')
        tram.block(x,0,.341,.134,.373,.179,glass)
        tram.block(x,0,.081,.263,.281,.077,'iron')
        for side in (-1,1):
            tram.tube((x-.093,.099*side,.062),(x+.093,.099*side,.062),.027,steel,n=6)
            for wheel in (-.086,.086):
                tram.tube((x+wheel,.079*side,.062),(x+wheel,.126*side,.062),
                          .062,'iron',n=16)
    if j%2:
        for u,z,dx,dz in [(-.216,.511,.061,.659),(.061,.659,-.166,.7965)]:
            tram.tube((u,0,z),(dx,0,dz),.013,'iron',n=5)
        tram.block(-.158,0,.7965,.061,.394,.024,'iron')
    if j<5:
        tram.block(.9695,0,.294,.076,.304,.267,'iron')
    else:
        tram.block(.927,0,.363,.046,.332,.173,glass)
        for t in [-1,1]:
            tram.block(.947,t*.131,.208,.029,.084,.037,'Torlicht')
    place(tram,'Stadtbahn',-.578+j*1.939,-23.262,.144)

# Flags hang from the outer gate poles, with straight hoists and a
# flutter in the cloth at the free corners. No billboard sprites.
group('20  •  Schwarzgelb')
flags = city_parts()
flagpoles = [-14.521,-12.334,-9.421,-6.96,-3.804,3.804,6.96,9.421,12.334,14.521]
for x in flagpoles:
    y = -12.361
    flags.vertical(x,y,.015,1.686,.023,steel,.012,n=5)
    flags.vertical(x,y,.047,.189,.071,black,n=6)
    flags.vertical(x,y,1.653,1.71,.031,yellow,n=5)
    for j,shade in enumerate((yellow,black,yellow)):
        def textile(i,v):
            f=i*.129
            return (x+f,y+.081*sin(f*11+.71*x)-f*.31,
                    1.621-v*.201-.21*f+.062*sin(f*11.07)*f)
        for k in range(6):
            flags.add([textile(i,v) for i,v in [(k,j+1),(k+1,j+1),(k+1,j),(k,j)]],
                      [(0,1,2,3)],shade)
place(flags,'Fahnen')
stalls = (-13.736,-7.57,-4.616,7.516,13.736)
for u in stalls:
    stand=city_parts()
    stand.block(0,0,.174,1.049,.489,.384,black)
    stand.block(0,0,.343,1.144,.559,.058,yellow)
    stand.block(0,.161,.494,1.046,.127,.323,'Fanshop')
    for i in range(8):
        stand.block((i-3.5)*.114,.096,.488,.079,.076,.197,pick([foot,cream,black]))
    for t in (-1,1):
        stand.vertical(t*.471,-.229,.059,.681,.019,steel,n=4)
    for i in range(10):
        mat = yellow if i%3!=0 else black
        stand.block((i-4.5)*.124,0,.695,.125,.84,.071,mat)
        stand.block((i-4.5)*.124,-.395,.639,.125,.053,.092,mat)
    stand.block(0,-.277,.21,.701,.048,.158,'Süd')
    stand.block(0,-.314,.213,.474,.057,.046,black)
    place(stand,'Fanshop • Schals',u,-13.674,.028)
    lamp('Imbiss',xyz(*ground(u,-14.064),.472),1.213,.261,'ffce83',
         xyz(*ground(u,-13.661),.262))

fans = []
groups = []


def supporters(u,v,z,n):
    # Account for the full group width, including a hand's breadth to
    # either side. Gate barriers, tree pits and platforms stay clear.
    r = .04*n
    if any(hypot(u-x,v-y)<r+radius for x,y,radius in groups):
        return
    groups.append((u,v,r))
    fans.append((*ground(u,v),z,n))


for j in range(142):
    u,v = uniform(-14.557,14.413),uniform(-14.021,-10.912)
    if v< -13.033 and min(abs(u-n) for n in stalls)<.818:
        continue
    if -13.19<v< -12.834 or (-12.634<v< -12.081 and min(abs(u-n) for n in flagpoles)<.32):
        continue
    if v> -11.887 and abs(u)<7.139:
        continue
    supporters(u,v,.025 if v< -13 else .043,ruhr.randint(1,4))
for i in range(57):
    u,v = uniform(-.773,.773),uniform(-21.527,-14.486)
    if abs(abs(v+16.372)-1.)<.217:
        continue
    z = .049 if abs(v+16.372)<1. else .025 if v> -18.709 else .021
    supporters(u,v,z,ruhr.randint(1,3))
for i in range(76):
    u,v = uniform(13.137,14.72)*pick([-1,1]),uniform(-10.14,7.711)
    if u<0 and v>5.76:
        continue
    supporters(u,v,.043,ruhr.randint(1,3))
strollers('Auf dem Weg',1909,fans,[yellow,yellow,foot,cream,black,black,'333749','efc21b'],scale=.196)


group('21  •  An den Westfalenhallen')
# Beyond the club grounds the block edges meet the broad horse-
# chestnut avenues of the park, with gaps for the tower and U.
groves = []


def plant(x,d,z,h,spread,well=False):
    if any((x-X)**2+(d-D)**2<(.137*(H+h))**2 for X,D,H in groves):
        return
    groves.append((x,d,h))
    city_tree(x,d,z,h,spread,well=well,twigs=False)


def chestnut(x,y,height,well=False):
    if well:
        z=.042 if abs(x)<15.4 and y>-12.96 else .022
    else:
        z=-.059
    plant(*ground(x,y),z,height,uniform(.963,1.492),well)


for sign in [-1,1]:
    for j in range(7):
        u,v = sign*(15.123 if sign<0 else 15.482),-12.106+j*1.928
        chestnut(u,v,uniform(1.31,1.98),well=True)
    for j in range(8):
        u,v=sign*(j*2.032+1.891),-18.254
        if abs(u)<15.02:
            chestnut(u,v,uniform(1.37,2.035),well=True)
            city_lamp(*ground(u+.638*sign,v),.024,.838,'modern',power=1.78)
for j in range(39):
    u=-41.618+j*2.261
    if min(abs(u),abs(u-17.4),abs(u+16))<1.541:
        continue
    chestnut(u,-21.844,uniform(1.181,1.912))
    if abs(u)>18.833:
        chestnut(u,-13.827,uniform(1.632,2.683),well=True)
for j in range(116):
    x,d=uniform(-39.211,39.01),uniform(16.617,20.429)
    u,v = rotate(0,0,-yaw0,x-field[0],d-field[1])
    if -39.469<u<-29.024 and -3.322<v<2.539:
        continue
    if (-26.37<u<-12.61 and 4.12<v<11.63) or not buildable(x,d,.477):
        continue
    plant(x,d,-.06,uniform(1.548,3.037),uniform(.891,1.341))
for j in range(104):
    u,v=uniform(4.851,38.249),uniform(11.861,32.116)
    x,d=ground(u,v)
    if d>18.391 or hypot(x-10.083,d-13.116)<1.456:
        continue
    if v<13.22 and u<15.803: continue
    chestnut(u,v,uniform(2.122,3.634))
for j in range(10):
    u,v=uniform(-12.5,-1.181),uniform(12.311,12.711)
    chestnut(u,v,uniform(1.044,1.677),True)


# A second line of turn-of-the-century apartment buildings is glimpsed
# behind the south-east terraces and the side entrances of the Messe.
for sign in [-1,1]:
    for y in [-4.06,-9.944]:
        for j in range(8):
            u=sign*(21.317+3.519*j)
            if u<0 and y== -4.06:
                continue
            x,d=ground(u,y)
            if abs(x)>40 or d>17.91:
                continue
            row=District('Strobelallee',1917+j,.037,roof_course=.073)
            row.house(x,d,-.063,3.401,2.478,uniform(1.256,2.231),
                      3,pick(palette),pick(roofs),yaw0,style='hip',bays=6,rise=.782,
                      roof_detail=True)
            chestnut(u+1.81,y-1.922,uniform(1.301,2.078))

group('22  •  Bolmke')
# A ribbon of woodland with intersecting paths, rising away from the
# platform. Low, varied planting lets the rails show through the gaps.
def footpath(d):
    return .133+5.351*sin((d+26.2)*.176)-.392*(d+26.2)


def branch(sign,u):
    return 17.09*sign+sin(u*.251)*2.231+u*.185,-25.617-u


def side_of_path(x,d,gradient,offset):
    # Offset perpendicular to the local path instead of narrowing it
    # where the turns are steepest.
    r=offset/hypot(1,gradient)
    return x+r,d-r*gradient


def cycleway(d,offset):
    slope=.176*5.351*cos((d+26.2)*.176)-.392
    return side_of_path(footpath(d),d,slope,offset)


def forest_walk(sign,u,offset):
    slope=-.251*2.231*cos(u*.251)-.185
    return side_of_path(*branch(sign,u),slope,offset)


cycle = city_parts()
for i in range(157):
    a,b=-25.467-.491*i,-25.467-.491*(i+1)
    for m,w,z in [('Asphalt',.976,-.031),('Rotasche',.838,-.021)]:
        cycle.add([(*cycleway(d,t*w),z) for t,d in [(-1,a),(-1,b),(1,b),(1,a)]],
                  [(0,1,2,3)],m)
    if i%4==0 and i>0:
        x,d=ground(*cycleway(b,1.293))
        city_lamp(x,d,-.056,.861,'modern',power=1.849)
    if i%7==0 and a< -29:
        for j in range(2):
            chestnut(*cycleway(a+j*.831,-uniform(1.825,2.652)),uniform(1.53,2.788))
place(cycle,'Ground cover • Radweg')
meadow = city_parts()
for i in range(172):
    u,v=uniform(-37.1,58.415),uniform(-94.618,-29.166)
    s,t=uniform(1.879,5.511),uniform(.417,2.971)
    grass = pick(['Rasen','Torf',lawn])
    gap = min(abs(footpath(v)-u),
              *(abs(branch(sign,-25.617-v)[0]-u) for sign in [-1,1]))
    if gap>s+2.716:
        lathe(meadow,u,v,[(-.169,s),(-.044,s*.89),(.08+.023*sin(i),s*.51),
                         (.131+.029*cos(i),s*.162)],grass,15,stretch=t/s)
    for j in range(ruhr.randint(1,5)):
        x,d=u+uniform(-s,s),v+uniform(-t,t)
        px,py=ground(x,d)
        if (abs(px)>35.943 or abs(footpath(d)-x)<1.592 or d> -27.1 or
                any(abs(branch(sign,-25.617-d)[0]-x)<1.03 for sign in [-1,1])):
            continue
        chestnut(x,d,uniform(2.546,4.063))
for j in range(41):
    x=-19.817+j*1.635
    if abs(x)>.961 and abs(x-17.143)>1.863:
        chestnut(x,-27.514+uniform(-.467,.342),uniform(1.691,2.716))
place(meadow,'Ground cover • Wiesen')


group('23  •  Kleingärten und Stadionbad')
# Roofs in the allotments sit below the fruit trees. An old swimming
# club, playing courts, and outdoor terraces close the park on the east.
garden = city_parts()
for i in range(6):
    for j in range(3):
        x,y=12.392+i*3.718,6.133+j*1.991
        if x<16.431 or abs(x-17.122)<1.254:
            continue
        shed=city_parts()
        shed.block(0,0,.238,.878,.738,.543,pick(['896852','brick','9c4134','f0cf98']))
        shed.block(0,-.367,.221,.257,.081,.443,black)
        shed.block(.279,-.366,.322,.193,.059,.182,pick(windows))
        shed.block(0,0,.546,1.045,.918,.076,pick(roofs))
        shed.block(0,0,.588,.711,.351,.036,'Solarzellen')
        place(shed,'Schrebergärten',x,y)
        for k in range(6):
            garden.block(x+.681+.351*k,y,.011,.238,1.453,.161,
                         pick(['a4a838','547621','795e3b','49783b','776c27']))
        garden.block(x+1.156,y-.831,.094,3.651,.21,.291,'426329')
        chestnut(x-.868,y+.192,uniform(1.141,1.488))
poolx,pooly=-34.267,-.414
garden.block(poolx,pooly,.017,9.851,5.219,.121,'stone')
garden.block(poolx,pooly,.063,8.986,4.031,.119,'74a6ae')
for i in range(6):
    garden.block(poolx,pooly+(i-2.5)*.63,.127,8.936,.041,.014,cream)
    for u in [-1,1]:
        garden.block(poolx+4.534*u,pooly+(i-2.5)*.621,.169,.138,.234,.157,'white')
for i in range(9):
    chestnut(poolx+(i-4)*1.147,pooly-3.316,uniform(1.542,2.873))
place(garden,'Kleingärten')
for i in range(19):
    x=-.481+i*1.621
    v=14.241+.609*sin(x*.216)
    if 7.413<x<12.319:
        continue
    u,d = rotate(0,0,-yaw0,x-field[0],v-field[1])
    if (d>13.33 or u>15.91) and buildable(x,v,.213):
        plant(x,v,-.051,uniform(1.372,2.291),uniform(1.,1.392))

for sign in [-1,1]:
    x,y=-13.854*sign,-14.921
    city_planter(*ground(x,y),.025,2.115,.384,.143,rot=yaw0)
    for j in range(6):
        x,y=sign*(3.177+j*2.032),-18.253
        city_planter(*ground(x,y),.025,.676,.364,.156,rot=yaw0)
    # Wickets on brick plinths mark the break in the avenue.
    wicket = city_parts()
    for i in range(5):
        wicket.vertical(i*.242,0,.041,.349,.041,black,n=6)
        wicket.vertical(i*.242,0,.287,.371,.046,yellow,n=6)
    place(wicket,'Schranken',sign*3.756,-17.696)

# The paths through the wooded area branch off at the foot of the steps.
ways = city_parts()
for line in [1,-1]:
    for i in range(61):
        ways.add([(*forest_walk(line,j,t*.572),-.027+.003*line)
                  for j,t in [(i,-1),(i+1,-1),(i+1,1),(i,1)]],[(0,1,2,3)],pavers)
        if i%3==0 and i>1:
            chestnut(*forest_walk(line,i,1.192*line),uniform(2.54,3.741))
place(ways,'Ground cover • Waldwege')

