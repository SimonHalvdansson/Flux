"""Dortmund • spring evening at the Westfalenstadion.

Four steep stands, eight suspended roof pylons, the old brick ground at
the side and the parkland leading to the city centre. The roof and bowl
have separate contours. In the near corner the rows can be seen below
the clear strip of the roof as the camera passes the leading pylon.

The camera looks north-east from the Bolmke woods. Behind the stadium lie
the churches of the centre, the Westfalenpark and Phoenix West, and at the
edge of the plain the winding towers of Gneisenau and the Lanstrop water tower.
"""
from math import atan2, hypot, tau, radians
from random import Random
from city_districts import District
from civic import lathe, rings, frieze, arch, archivolt, strollers, saloon
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments

distance,pitch,focus = 299.14,24.892,3.391
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),pitch,472.59)
sc['orbit_target'] = tuple(xyz(0,0,focus))
import backdrop as bd  # reads the camera above

town = bd.City('Innenstadt-Ost',1899,start=17.,near=26.,far=112.,level=-.1,top=.366,turn=.52,shrink=.4,
               cell=(9.2,7.2),storey=.54,pitch=.42,haze=(.02,.38))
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
# Two teams in open play. At park scale the kits and the running poses
# are visible long before individual faces would be.
match = Random(1966)
for side,shirt in ((1,yellow),(-1,cream)):
    for x,y in ((5.07,.31),(3.12,-2.35),(3.28,-.85),(2.98,.57),(3.13,2.51),
                (1.42,-2.87),(1.18,-.106),(.96,1.81),(-.45,2.72),(-1.82,.31),(-1.39,-2.41)):
        u = side*(x+match.uniform(-.28,.28))
        v = side*(y+match.uniform(-.15,.15))
        kit = ('d63e37' if side>0 else '238c98') if x>4 else shirt
        shorts = black if side>0 else '2462a8'
        for s in (-1,1):
            pitchside.tube((u+s*.048,v+s*.022,.13),(u,v+s*.018,.213),.016,shorts,n=4)
        pitchside.vertical(u,v,.207,.284,.029,kit,.044,5)
        pitchside.vertical(u,v,.286,.327,.024,'74463a',n=5)
pitchside.vertical(-1.721,.492,.126,.165,.026,cream,n=6)
place(pitchside,'Spielfeld')


def octagon(x,y,c,z):
    return [(-x+c,-y,z),(x-c,-y,z),(x,-y+c,z),(x,y-c,z),
            (x-c,y,z),(-x+c,y,z),(-x,y-c,z),(-x,-y+c,z)]


def interpolate(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))


def stand_flags(b,base,along,pattern):
    x,y,z=base
    dx,dy=along
    b.vertical(x,y,z,z+.956,.018,black,n=4)
    def flag_corner(i,j):
        u=i*.204
        v=.16*sin(6.*u+2.4*x)
        return (x+u*dx-v*dy,y+u*dy+v*dx,z+.946-.217*j-.15*u+.55*v)
    for i in range(6):
        for j in range(3):
            shade=(j==1, i//2==1, (j+i//2)%2==1, False)[pattern]
            b.face([flag_corner(i,j+1),flag_corner(i+1,j+1),flag_corner(i+1,j),flag_corner(i,j)],
                   'Trikot' if shade else 'Fahne')


def stand_row(b,i,j,a,c):
    """Small, uneven groups of shoulders follow the rake of each occupied row."""
    length=hypot(c[0]-a[0],c[1]-a[1])
    dx,dy=(c[0]-a[0])/length,(c[1]-a[1])/length
    count=round(length/.176)
    sectors=2 if j%2 else 6
    for k in range(count):
        t=(k+.5)/count
        # Keep the vertical aisles and the tunnel entrances open.
        aisle=abs((t*sectors)%1-.5)*length/sectors
        if aisle<(.239 if i%5 in (0,1) else .094) or match.random()<.048:
            continue
        x,y,z=interpolate(a,c,t)
        x,y=x+.062*dy,y-.062*dx
        w=length*.445/count
        h=match.uniform(.137,.214)
        # Fans hold up yellow and black cards in a wave across the far
        # stands. A few empty places break the edge of the choreography.
        wave=(t*2.5 if j%2==0 else t)
        centre=7.5+3.86*sin(wave*tau)
        dark=abs(i-centre)<2.67 or abs(i-16-centre)<2.67
        if j==2:
            dark=i in (7,8,9,21,22,23)
        shade=match.choice(('Trikot','Trikot',black)) if dark else match.choice(('Fahne','Fahne',yellow))
        if match.random()<.034:
            shade=match.choice((foot,black,cream))
        if j==5 and i>17:
            shade=match.choice((cream,'2462a8','294d77',black))
        # Trapezoids rise out of the treads, facing into the pitch.
        b.face([(x-w*dx,y-w*dy,z+.003),(x-.84*w*dx,y-.84*w*dy,z+h),
                (x+.84*w*dx,y+.84*w*dy,z+h),(x+w*dx,y+w*dy,z+.003)],shade)
        if (k+3*i)%7==1:
            b.face([(x-w*.46*dx,y-w*.46*dy,z+h),(x,y,z+h+.072),
                    (x+w*.46*dx,y+w*.46*dy,z+h)],match.choice(('6a4330','c38048',black)))
        elif (k+5*i)%13==2:
            b.face([(x+s*1.5*w*dx,y+s*1.5*w*dy,z+h+r) for s,r in
                    ((-1,.017),(-1,.063),(1,.081),(1,.035))],yellow if shade!='Fahne' else black)


surface('Fahne','ffe838',.56,texture=('eba400',(43.,37.,51.),.007),glow=.124)
surface('Trikot','212831',.78,texture=('0b1119',(32.,29.,43.),.008))
fans = city_parts()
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
        if i>1 and i not in (14,15) and j not in (0,1):
            stand_row(fans,i,j,rows[0][j],rows[0][(j+1)%8])
        if i in (3,19) and j in (2,3,4,5,6):
            a,c = rows[0][j],rows[0][(j+1)%8]
            length=hypot(c[0]-a[0],c[1]-a[1])
            along=((c[0]-a[0])/length,(c[1]-a[1])/length)
            flags=1 if j%2 else (5 if j==2 else 3)
            for k in range(flags):
                u=(k+match.uniform(.12,.6))/flags
                if j==2 or match.random()>.22:
                    stand_flags(fans,interpolate(a,c,u),along,match.randrange(3))
        if i==15:
            # Curved perimeter strip with bright chevrons at the halfway break.
            n=12 if j%2 else 32
            a,c=rows[0][j],rows[0][(j+1)%8]
            def led(t,h):
                x_,y_,z_=interpolate(a,c,t)
                return x_*.984,y_*.984,z_+h
            for k in range(n):
                u,v=k/n,(k+.95)/n
                bowl.face([led(u,.021),led(u+.006,.196),led(v,.196),led(v-.006,.021)],
                          (glow,yellow,black,glow,glow,black)[k%6])
place(bowl,'Ränge und Logen')
place(fans,'Heimspiel • Schwarzgelb')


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
# The camera looks north-east from the Bolmke woods. The city centre lies to
# the left, the Westfalenpark and the furnaces of Phoenix West to the right.
palette = ['brick','sandstone','white','cream','e1c3aa','874837',
           'aa735c','c6b2a3','ebe3d8','bb9177','ba6437','c1b0a1']
roofs = ['slate','zinc','5a6170','tile','redtile','slate','ac7156']
landmarks = [(-13.562,23.861,2.053)]
# The planting below keeps its place in the shared stream of random numbers.
ruhr.getrandbits(32*3665)

# Everything beyond this line, from the back of the exhibition halls to the
# park, belongs to the far city. The lawn of the foreground ends there.
seam = (-88.,27.),(-46.,27.4),(-39.4,35.8),(-20.,27.8),(-3.2,27.4),(8.8,21.2),(14.,20.6),(88.,20.6)
gardens = [(2.4,25.4),(4.2,31.),(9.4,36.),(14.4,42.),(21.,45.),(29.,43.),(35.,36.),(41.,30.),(48.,28.),(48.,18.),(24.,18.),(8.8,20.)]
lake = 15.9,21.9,4.7,2.4


def beyond(x):
    """Depth of the seam at x."""
    for (a,b),(p,q) in zip(seam,seam[1:]):
        if x <= p:
            break
    return b+(q-b)*min(1.,max(0.,(x-a)/(p-a)))


def in_gardens(x,d):
    hit = False
    for (a,b),(p,q) in zip(gardens,gardens[1:]+gardens[:1]):
        if (b > d) != (q > d) and x < a+(p-a)*(d-b)/(q-b):
            hit = not hit
    return hit


def on_lake(x,d):
    """0 in the middle of the pond and 1 at the water's edge."""
    u,v = (x-lake[0])/lake[2],(d-lake[1])/lake[3]
    a = atan2(v,u)
    return hypot(u,v)/(1.+.09*sin(2.*a+2.)+.08*sin(3.*a+.4))


def buildable(x,d,r):
    u,v = rotate(0,0,-yaw0,x-field[0],d-field[1])
    if -49.38-r<u<-27.86+r and 2.66-r<v<12.46+r:
        return False
    if -13.1-r<u<-.781+r and 12.893-r<v<19.998+r:
        return False
    return all(hypot(x-X,d-D)>r+R for X,D,R in landmarks)


def meadow_height(i,j):
    x,d = -87.135+3.795*i,-139.21+2.351*j
    return xyz(x,d,-.047 if d < beyond(x)-.4 else town.ground(x,d)-.5)


grid_mesh('Road bed',46,86,meadow_height,lawn)

# The old brewery's illuminated U.
inner = District('Wallring',1012,.05)
brew = city_parts()
plinth = 1.9
brew.block(0,0,.5*plinth-.04,3.02,1.93,plinth+.1,'brick')
brew.block(0,0,2.111+plinth,2.94,1.85,4.382,'brick')
for i in range(7):
    brew.block((i-3)*.372,-.936,2.291+.5*plinth,.219,.108,3.699+plinth,'303144')
    for side in (-1,1):
        brew.block(side*1.471,(i-3)*.231,2.291+.5*plinth,.043,.144,3.699+plinth,glass)
for j in range(10):
    brew.block(0,0,.361+.588*j+(plinth-1.764),3.06,2.01,.084,concrete)
brew.block(0,0,4.424+plinth,3.079,1.989,.367,concrete)
brew.block(0,0,4.849+plinth,2.03,1.534,.579,black)
brew.block(0,0,5.139+plinth,2.117,1.723,.101,skin)
for i in range(4):
    for side in [-1,1]:
        a = i*pi*.5
        x,y = rotate(0,0,a,side*.344,-.412)
        brew.block(x,y,5.939+plinth,.188,.193,1.146,yellow)
    for j in range(8):
        a,b = pi+j*pi/8,pi+(j+1)*pi/8
        brew.tube((*rotate(0,0,i*pi*.5,.346*cos(a),-.412),5.401+plinth+.317*sin(a)),
                  (*rotate(0,0,i*pi*.5,.346*cos(b),-.412),5.401+plinth+.317*sin(b)),.093,yellow,n=6)
inner.finish(brew,-13.562,23.861,0,.321)
lamp('U • Leuchtfeuer',xyz(-13.106,22.699,5.711+plinth),5.172,.573,
     'ffce51',xyz(-13.56,23.579,5.863+plinth))

# The television tower of the park, 209 m high.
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
florian.vs = [(1.14*x,1.14*y,1.35*z) for x,y,z in florian.vs]
florian.draw('Florianturm',10.083,13.116,0)
for side in [-1,1]:
    lamp('Westfalenpark • Turm',xyz(10.327+side*1.744,12.296,3.649),
         5.861,.819,'ffdbaf',xyz(10.083,13.116,8.6))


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


stems = city_parts()


def broadleaf(x,d,z,h,spread,well):
    """The street tree of the kit as it looks from high up.

    An eighth of the leaves, each of them broader, and none on the far side of the crown.
    """
    span = TreeSpan(x,d,z,leaves)
    rng = Random(round(x*371)+round(d*1531)+round(h*79))
    root = Vector((x,d,z))
    if well:
        stems.vertical(x,d,z,z+h*.034,h*.139,'stone',n=10)
    fork = root+Vector((rng.uniform(-.028,.028)*h,0.,h*.406))
    stems.tube(root,fork,.025*h,'Bark',.014*h,5)
    for i in range(9):
        a = 2.4*i+rng.uniform(-.19,.19)
        out = (.137 if i<5 else .079 if i<8 else .016)*spread*h
        end = fork+Vector((cos(a)*out,sin(a)*out,h*(.146+i*.041)))
        if i<5:
            stems.tube(fork,end,.012*h,'Bark',.004*h,3)
        for j in range(5):
            t = a+2.4*j
            r = rng.uniform(.028,.084)*h*spread
            bud = end+Vector((cos(t)*r,sin(t)*r,rng.uniform(.013,.09)*h))
            for k in range(8):
                angle = t+2.399*k+rng.uniform(-.5,.5)
                slope = rng.uniform(-1.1,1.25)
                axis = Vector((cos(angle)*spread,sin(angle)*spread,slope)).normalized()
                base = bud+axis*h*rng.uniform(-.02,.045)
                tip = base+axis*h*rng.uniform(.062,.092)
                shade = (0,4,2)[k] if k<3 else 2 if slope<-.4 else rng.choice((0,1,1,2,3,4))
                if tip.y-d > .1*h*spread and tip.z < z+.8*h:
                    continue
                rib = base.lerp(tip,.52)+Vector((0.,0.,.012*h))
                side = Vector((-sin(angle),cos(angle),rng.uniform(-.5,.5)))*h*.031
                leaves.face([xyz(*p) for p in (base,rib-side,tip,rib+side)],shade)
    span.finish()


def plant(x,d,z,h,spread,well=False):
    if any((x-X)**2+(d-D)**2<(.137*(H+h))**2 for X,D,H in groves):
        return
    groves.append((x,d,h))
    # Neither the tabs nor the tilt show more ground than this. The lawn in front of the pond stays open.
    if d < -80. or abs(x) > town.lens.reach(d)+1. or 9.6<x<22.4 and 14.<d<town.far:
        return
    broadleaf(x,d,z,h,spread,well)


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
# The park in front of the tracks on the evening of a home match. The red path brings the fans from the
# lower edge to the crossing. Left of it lie the boating pond and the rose garden, right of it a pitch,
# the beer garden and the allotments, and the lawns between them stay open towards the stadium.
# What stood here before took this many words from the shared stream of random numbers.
ruhr.getrandbits(32*5845)
soil = -.047
for name,tone,dark,grain,bump in [
        ('Mähbahn hell','93b557','7a9f45',(2.4,2.4,2.4),.01),
        ('Mähbahn dunkel','83a84d','68903c',(2.4,2.4,2.4),.01),
        ('Langes Gras','a8ac57','6b853a',(2.2,6.4,3.),.03),
        ('Hahnenfuß','bdb94a','7b953d',(6.,6.,6.),.02),
        ('Margeriten','a9ba74','7a9545',(6.,6.,6.),.02),
        ('Wiesenklee','a89a76','748d42',(6.,6.,6.),.02),
        ('Trampelpfad','c9b485','9da05e',(3.3,3.3,3.3),.01),
        ('Splitt','dccdab','bba985',(7.,7.,7.),.01),
        ('Spielsand','ecd8a8','d2ba86',(4.,4.,4.),.02),
        ('Gartenerde','6d4e39','49331f',(6.,6.,6.),.02)]:
    surface(name,tone,.88,texture=(dark,grain,bump))


def curve(points,step=.6,closed=False):
    """A smooth line through points, sampled about every step metres."""
    p = list(points)
    p = [p[-1],*p,*p[:2]] if closed else [tuple(2*a-b for a,b in zip(p[0],p[1])),*p,tuple(2*a-b for a,b in zip(p[-1],p[-2]))]
    line = []
    for a,b,c,e in zip(p,p[1:],p[2:],p[3:]):
        n = max(2,round(hypot(c[0]-b[0],c[1]-b[1])/step))
        for i in range(n):
            t = i/n
            line.append(tuple(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-E)*t*t+(3*B-A-3*C+E)*t**3) for A,B,C,E in zip(a,b,c,e)))
    return line if closed else line+[p[-2]]


def beside(line,s):
    """The same line, s metres further to its left."""
    out = []
    for i,(x,d) in enumerate(line):
        a,b = line[max(0,i-1)],line[min(len(line)-1,i+1)]
        u,v = b[0]-a[0],b[1]-a[1]
        n = hypot(u,v) or 1.
        out.append((x-v/n*s,d+u/n*s))
    return out


def ribbon(b,rows,m):
    """Quads between rows of equal length."""
    n = len(rows[0])
    b.add([p for row in rows for p in row],
          [(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)],m)


def band(b,line,half,z,m):
    ribbon(b,[[(*p,z) for p in beside(line,s*half)] for s in (-1,1)],m)


def patch(b,outline,z,m):
    area = sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(outline,outline[1:]+outline[:1]))
    b.face([(*p,z) for p in (outline if area>0 else outline[::-1])],m)


def blob(x,d,a,c,turn=0.,ragged=.12,n=22,seed=0.):
    """A closed line around a drift of flowers or a sand pit, a by c metres."""
    line = []
    for i in range(n):
        t = i*tau/n
        k = 1.+ragged*(sin(2*t+seed)+.7*sin(3*t+1.7*seed)+.5*sin(5*t+2.9*seed))
        line.append(rotate(x,d,turn,.5*a*k*cos(t),.5*c*k*sin(t)))
    return line


def mown(b,outline,turn,width,z):
    """The stripes of the mower inside a closed line, or one even lawn if they have no width."""
    if not width:
        return patch(b,outline,z,'Mähbahn dunkel')
    ring = [rotate(0,0,-turn,x,d) for x,d in outline]
    low,high = min(v for _,v in ring)+.002,max(v for _,v in ring)-.002
    n = max(2,round((high-low)/width))
    for i in range(n):
        rows = []
        for j in range(5):
            v = low+(high-low)*(i+j/4)/n
            hits = [p[0]+(q[0]-p[0])*(v-p[1])/(q[1]-p[1]) for p,q in zip(ring,ring[1:]+ring[:1]) if (p[1]>v)!=(q[1]>v)]
            rows.append([(*rotate(0,0,turn,u,v),z) for u in (min(hits),max(hits))])
        ribbon(b,rows,('Mähbahn hell','Mähbahn dunkel')[i%2])


# Centre lines of the ways, from the crossings of the road towards the viewer.
fan_way = curve([(-11.40,-21.34),(-12.77,-25.61),(-14.00,-32.03),(-12.35,-39.04),(-8.68,-45.32),(-5.30,-51.34),(-3.68,-57.73),(-4.29,-64.08),(-6.06,-70.25),(-7.01,-76.36),(-6.36,-82.71),(-4.24,-89.15)])
pond_way = curve([(-25.86,-14.95),(-22.07,-19.57),(-18.90,-25.30),(-17.57,-31.73),(-18.91,-37.61),(-22.55,-42.00),(-27.52,-44.77),(-32.75,-46.68),(-37.99,-48.02),(-43.08,-50.02)])
garden_way = curve([(4.06,-29.62),(2.16,-34.40),(1.56,-40.46),(3.02,-46.14),(6.45,-50.28),(10.61,-53.41),(14.11,-57.48),(15.75,-62.88),(16.37,-69.22),(17.17,-75.93),(19.35,-82.30),(22.28,-89.15)])
side_ways = [curve(line) for line in (
    [(-5.16,-51.60),(-1.44,-49.23),(3.15,-46.27)],
    [(-4.17,-63.84),(-7.55,-65.74),(-12.16,-64.55),(-16.00,-59.72),(-19.03,-53.16),(-21.89,-41.58)],
    [(-6.90,-75.71),(-13.05,-74.40),(-20.11,-70.14),(-26.79,-65.50),(-33.32,-63.84),(-39.62,-64.32)],
    [(15.86,-63.12),(19.37,-62.28),(23.12,-63.36),(28.86,-65.62),(34.88,-67.96),(41.35,-70.59)])]
trails = [curve(line) for line in (
    [(-13.54,-34.11),(-15.59,-40.74),(-19.15,-45.46),(-23.17,-47.89)],
    [(-6.39,-81.68),(-0.21,-75.71),(6.59,-71.50),(16.01,-68.99)],
    [(1.85,-38.18),(-3.02,-39.32),(-8.41,-45.18)],
    [(-27.42,-65.50),(-28.44,-73.51),(-31.18,-81.05)])]


# Drifts of flowers in the long grass: place, length, width, bearing and kind.
drifts = [(*p,a,c,turn,m) for p,a,c,turn,m in (
    ((-15.56,-77.45),5.4,1.5,.35,'Hahnenfuß'),((-9.08,-79.58),4.6,1.7,-.1,'Margeriten'),((-12.68,-81.68),6.,1.4,.1,'Wiesenklee'),
    ((-28.24,-73.07),5.2,1.6,-.25,'Margeriten'),((-22.39,-75.27),5.,1.4,-.1,'Hahnenfuß'),((-26.19,-77.45),5.6,1.5,.15,'Wiesenklee'),
    ((3.17,-77.45),5.6,1.6,.2,'Hahnenfuß'),((9.42,-78.52),5.,1.8,-.1,'Margeriten'),((5.88,-80.63),6.4,1.4,0.,'Wiesenklee'),
    ((-15.04,-40.74),2.4,.9,.6,'Margeriten'),((-14.16,-44.63),2.2,.8,.4,'Hahnenfuß'),((13.59,-74.62),1.6,4.,.4,'Hahnenfuß'),
    ((-34.92,-54.19),3.4,1.2,.2,'Hahnenfuß'),((-33.49,-57.23),3.2,1.1,0.,'Margeriten'),((-0.58,-72.62),3.6,1.,.35,'Margeriten'),
    ((29.89,-43.53),3.6,.9,-.45,'Hahnenfuß'),((35.07,-46.00),4.2,1.,-.42,'Margeriten'),((-1.69,-29.01),1.8,.7,-.4,'Hahnenfuß'))]


def ground_plan():
    """Lawns with the stripes of the mower, long grass, drifts of flowers, ways and worn trails."""
    b = city_parts()
    for k,(outline,turn,width) in enumerate((
            ([(-8.96,-26.55),(-3.15,-26.86),(0.89,-30.83),(0.31,-38.18),(0.85,-44.91),(-2.93,-48.43),(-7.02,-46.27),(-10.94,-39.32),(-12.62,-32.62),(-11.35,-28.39)],.95,1.05),
            ([(-2.89,-51.86),(3.13,-48.69),(9.65,-54.44),(14.27,-59.47),(15.06,-65.97),(9.74,-69.68),(1.02,-70.59),(-4.08,-69.68),(-2.43,-59.47)],-.3,1.2),
            ([(-15.34,-29.31),(-14.61,-38.18),(-10.25,-47.08),(-5.76,-54.70),(-5.60,-62.40),(-9.13,-64.08),(-13.69,-61.91),(-17.71,-53.16),(-19.79,-46.00),(-16.85,-40.46),(-16.50,-31.73)],0.,0.),
            ([(4.02,-32.33),(11.01,-35.57),(21.84,-41.30),(28.36,-45.18),(25.95,-49.23),(17.22,-49.23),(9.15,-49.76),(3.85,-45.18),(2.83,-38.18)],yaw0,1.2),
            ([(-21.08,-43.26),(-19.92,-51.86),(-17.05,-59.47),(-19.15,-66.21),(-26.27,-64.32),(-33.47,-62.64),(-39.04,-59.47),(-40.51,-49.23),(-32.58,-48.16),(-26.06,-45.73)],0.,0.),
            ([(-39.62,-13.27),(-31.82,-15.62),(-26.42,-17.28),(-21.53,-23.09),(-18.84,-30.83),(-19.73,-36.74),(-24.40,-41.30),(-31.68,-44.08),(-40.94,-46.27),(-45.43,-14.95)],0.,0.))):
        mown(b,curve(outline,1.1,True),turn,width,soil+.004)
    for k,(x,d,a,c,turn) in enumerate((
            (*(-12.84,-78.52),15.,7.,.2),(*(-25.87,-74.62),13.,6.4,-.15),(*(5.80,-78.94),17.,6.6,.1),(*(-14.66,-42.70),4.2,6.4,.4),(*(13.72,-76.80),5.4,8.,.5),
            (*(-34.07,-55.72),7.,6.,.1),(*(-0.34,-73.07),8.,3.6,.35),(*(33.81,-45.18),9.,3.4,-.42),(*(27.90,-80.00),14.,6.,-.2),(*(-1.55,-29.31),3.4,2.2,-.4))):
        patch(b,blob(x,d,a,c,turn,.08,30,k*1.3),soil+.008,'Langes Gras')
    for k,(x,d,a,c,turn,m) in enumerate(drifts):
        patch(b,blob(x,d,a,c,turn,.16,24,k*1.7),soil+.012,m)
    patch(b,blob(*(-5.37,-32.18),10.4,3.9,yaw0,.06,26,.4),soil+.012,'Splitt')
    b.draw('Ground cover • Wiesen',0,0,0)
    b = city_parts()
    for k,(line,half,m) in enumerate([(t,.2,'Trampelpfad') for t in trails]+[(t,.4,'Splitt') for t in side_ways]+[(pond_way,.54,'Splitt'),(garden_way,.54,'Splitt')]):
        band(b,line,half,soil+(.016 if half<.3 else .02 if half<.5 else .024),m)
    for half,z,m in ((.98,.028,'Asphalt'),(.86,.032,'Rotasche')):
        band(b,fan_way,half,soil+z,m)
    b.draw('Ground cover • Radweg',0,0,0)


ground_plan()


def sun_leaves(label,tones,power=.5):
    """Foliage with a little light of its own, so that no crown turns into a dark lump."""
    result = [foliage(label+' '+tone,tone) for tone in tones]
    for m,tone in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone)
        for frame,phase in moments:
            key(shader.inputs['Emission Strength'],'default_value',power*dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase],frame)
    return result


surface('Birkenrinde','ddd8c9',.72,texture=('87806f',(6,6,22),.003))
# Middle of the crown, half its width and half its height as shares of the tree, boughs, leaves on
# each and their length, bark, then the tones from the shade up to the light.
species = {
    'linde':     (.60,.29,.37,44,30,.043,'Bark',('3f5f2a','557831','6f9139','8ba546','a9b957')),
    'ahorn':     (.62,.36,.33,50,31,.042,'Bark',('4a692a','648431','809b3b','9db048','bac55f')),
    'birke':     (.60,.20,.38,34,28,.038,'Birkenrinde',('5b7544','78945a','96ad72','b1c38c','cbd6aa')),
    'pappel':    (.545,.095,.465,42,25,.036,'Bark',('3e5e29','55762f','6e8d38','88a146','a5b658')),
    'erle':      (.58,.22,.38,40,29,.041,'Bark',('355228','486a30','5e8038','769442','8fa850')),
    'blutbuche': (.60,.33,.35,48,30,.042,'Bark',('4a272b','673637','834840','a05f4e','bb7d64')),
    'kirsche':   (.61,.34,.31,40,30,.041,'Bark',('a65a7f','c2759c','d995b4','eab6cb','f7d6e2')),
    'weißdorn':  (.60,.32,.31,36,30,.041,'Bark',('70875a','a2b287','d6d9c3','efecdf','fcfaf2')),
}
crowns = {kind: Batch(sun_leaves('Bolmke '+kind,row[-1])) for kind,row in species.items()}
crowns['weide'] = Batch(sun_leaves('Bolmke weide',('6d8434','869d3e','9fb34a','b8c55c','d0d577')))
petals = ('c23a5c','e0647f','f2a0ae','fbd3d6'),('d9a02c','efc544','f8dd74','fdf0b4'),('e6e0cc','f3eede','faf7ec','ffffff'),('8a4d8e','ab6fb0','cb9bcd','e6cbe6')
crowns['strauch'] = Batch(sun_leaves('Bolmke strauch',('41602c','587834','708f3d','8ca54b','a9b85c')+sum(petals,())))
trunks = city_parts()
wood = Random(1909)


def tree(x,d,h,kind,r=wood,detail=1.):
    """One tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,_ = species[kind]
    leaf = crowns[kind]
    boughs,per,size = round(boughs*(h/2.6)**.9*detail**.5),round(per*detail**.5),size*(2.6/h)**.4/detail**.45
    span = TreeSpan(x,d,soil,leaf)
    root,base = xyz(x,d,soil),Vector((x,d,soil))
    fork = base+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall))*h
    trunks.tube(base-up*.04,base.lerp(fork,.12),.028*h,bark,.021*h,6)
    trunks.tube(base.lerp(fork,.12),fork,.021*h,bark,.015*h,5)
    for i in range(6):
        a = 2.399*i+r.uniform(-.2,.2)
        end = base+Vector((.64*wide*cos(a),.64*wide*sin(a),mid+tall*(.14*i-.38)))*h
        trunks.tube(fork,end,.01*h,bark,.003*h,3)
    turn = r.uniform(0,6.)
    for i in range(boughs):
        t = 1-2*(i+.5)/boughs
        a = 2.399*i+turn
        ring = (1-t*t)**.5*(1-.22*max(0.,t))
        f = r.uniform(.72,1.)
        c = root+Vector((wide*f*ring*cos(a),wide*f*ring*sin(a),mid+f*tall*t))*h
        shades = (2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        for j in range(per):
            angle = r.uniform(0,tau)
            way = Vector((cos(angle),sin(angle),r.uniform(-.8,1.05)))
            stem = c+way*h*r.uniform(.006,.05+.1*wide)
            tip = stem+way*h*size*r.uniform(.75,1.1)-up*h*.006
            leaf.leaf(stem,tip,r.uniform(.4,.55)*size*h,angle+pi/2,r.choice(shades),h*.008)
    span.finish()


def willow(x,d,h,r=wood):
    """A weeping willow: a low crown from which curtains of narrow leaves hang almost to the ground."""
    leaf = crowns['weide']
    span = TreeSpan(x,d,soil,leaf)
    root,base = xyz(x,d,soil),Vector((x,d,soil))
    fork = base+Vector((.03,.02,.42))*h
    trunks.tube(base-up*.05,fork,.036*h,'Bark',.022*h,6)
    for i in range(6):
        a = 2.399*i
        trunks.tube(fork,base+Vector((.2*cos(a),.2*sin(a),.74+.03*(i%3)))*h,.014*h,'Bark',.004*h,3)
    for i in range(84):
        t = (i+.5)/84
        a,ring = 2.399*i,.42*t**.5*r.uniform(.86,1.1)
        top = .95-.62*ring*ring/.16*.32
        low = max(.05,.62*(1-t)**.5+r.uniform(-.06,.1)) if t<.55 else r.uniform(.05,.24)
        n = max(3,round((top-low)*13))
        for j in range(n):
            e = j/n
            out = ring*(1+.16*sin(pi*min(1.,1.3*e)))
            p = root+Vector((out*cos(a),out*sin(a),top+(low-top)*e))*h
            for k in range(2):
                b = a+r.uniform(-1.4,1.4)+pi*k
                tip = p+Vector((.028*cos(b),.028*sin(b),-.08))*h
                leaf.leaf(p,tip,.0135*h,b+pi/2,min(4,max(0,int(4.6*(1-e)*(.45+t*.6)+r.uniform(0,1.3)))),.002*h)
    span.finish()


def bush(x,d,h,wide=1.,flower=None,r=wood):
    """A shrub: loose shoots, darker below, with flowers at the tips of some."""
    leaf = crowns['strauch']
    span = TreeSpan(x,d,soil,leaf)
    root = xyz(x,d,soil)
    for i in range(30):
        t = (i+.5)/30
        a,ring = 2.399*i,.62*wide*t**.5
        c = root+Vector((ring*cos(a),ring*sin(a),.95-.62*t*t+r.uniform(-.08,.08)))*h
        for j in range(5):
            b = r.uniform(0,tau)
            stem = c+Vector((.09*cos(b),.09*sin(b),-.42*r.random()))*h
            tip = stem+Vector((.16*cos(b),.16*sin(b),.15))*h
            leaf.leaf(stem,tip,.062*h,b+pi/2,min(4,int(5*(1-.75*t)*r.uniform(.45,1.))),.012*h)
        if flower is not None and i%3!=1:
            for j in range(3):
                b = j*tau/3+i
                leaf.leaf(c+up*.03*h,c+Vector((.13*cos(b),.13*sin(b),.09))*h,.065*h,b+pi/2,5+4*flower+r.randrange(4),.01*h)
    span.finish()


def grove():
    """Loose groups of two or three kinds. Between them the park opens towards the stadium."""
    for kind,p,h in (
            # Between the road and the pond.
            ('pappel',(-39.44,-21.82),4.6),('pappel',(-38.27,-20.54),4.),('pappel',(-40.85,-23.41),4.2),('erle',(-36.32,-15.62),2.2),('erle',(-34.69,-16.78),1.9),
            ('ahorn',(-32.42,-15.62),2.6),('linde',(-30.68,-16.45),2.1),('birke',(-28.66,-17.28),2.),('birke',(-24.05,-21.82),2.4),('birke',(-22.71,-22.94),2.),
            # Between the pond way and the red path.
            ('birke',(-16.31,-21.82),2.2),('birke',(-15.35,-23.41),1.9),('kirsche',(-17.24,-23.73),1.6),('birke',(-17.19,-20.70),1.7),('linde',(-16.41,-30.83),2.2),('kirsche',(-15.84,-33.52),1.6),
            ('ahorn',(-16.30,-42.98),3.),('linde',(-14.55,-44.91),2.5),('kirsche',(-17.57,-44.63),2.),('linde',(-9.25,-52.77),2.6),('birke',(-8.08,-54.06),2.3),('kirsche',(-16.13,-51.86),2.),
            ('linde',(-25.66,-37.89),2.4),('kirsche',(-24.39,-38.90),1.8),('birke',(-32.08,-40.46),2.3),('birke',(-30.88,-41.30),1.9),('linde',(-17.45,-70.82),2.8),('birke',(-16.21,-71.84),2.4),
            # Rose garden.
            ('ahorn',(-33.13,-56.98),3.2),('weißdorn',(-31.52,-58.48),2.1),('linde',(-35.02,-54.44),2.6),('linde',(-19.40,-60.94),2.8),('kirsche',(-20.38,-62.40),2.1),
            ('linde',(-30.22,-50.02),2.2),('ahorn',(-36.47,-42.98),2.7),('kirsche',(-35.03,-44.08),1.9),('linde',(-23.35,-48.96),2.4),('kirsche',(-22.06,-50.02),1.9),
            # Beside the garden way and round the pitch.
            ('linde',(-0.17,-39.89),2.7),('kirsche',(-1.21,-41.58),1.9),('weißdorn',(-1.18,-31.13),1.7),('linde',(0.53,-32.33),2.2),('linde',(6.86,-32.62),1.9),('erle',(7.98,-33.37),1.6),
            ('linde',(17.20,-38.18),2.2),('birke',(18.26,-39.04),2.),('ahorn',(18.40,-45.46),2.7),('linde',(19.69,-46.54),2.3),('kirsche',(17.20,-46.27),1.9),
            ('blutbuche',(13.28,-50.28),3.),('linde',(14.69,-51.34),2.6),('weißdorn',(12.03,-51.34),1.9),('linde',(23.55,-44.08),2.1),('erle',(24.58,-44.77),1.8),
            ('ahorn',(17.30,-54.44),2.7),('linde',(18.34,-55.59),2.2),('pappel',(19.48,-53.41),4.4),('pappel',(20.42,-54.06),3.8),('linde',(22.18,-40.46),2.4),('birke',(23.21,-41.44),2.),('linde',(26.14,-47.08),2.4),('kirsche',(27.32,-48.16),1.8),('ahorn',(19.14,-65.50),2.7),('birke',(20.06,-66.68),2.4),
            # The old chestnuts of the beer garden.
            ('ahorn',(-0.43,-54.19),2.9),('linde',(0.89,-52.90),2.5),('ahorn',(10.83,-56.22),3.),('linde',(11.64,-58.73),2.5),('linde',(10.77,-64.32),2.8),('ahorn',(9.49,-66.32),2.5),
            ('kirsche',(-0.91,-66.21),2.2),('linde',(0.35,-67.61),2.8),
            # Above the allotments.
            ('pappel',(31.33,-47.89),4.2),('pappel',(32.44,-48.83),4.8),('pappel',(33.67,-49.76),4.3),('linde',(35.58,-51.07),2.6),('birke',(35.14,-48.69),2.4),
            # Between playground and red path, and in the long grass below.
            ('linde',(-6.80,-63.12),2.5),('kirsche',(-5.81,-64.32),1.8),('birke',(-11.84,-71.50),2.7),('birke',(-10.75,-72.51),2.4),('erle',(-12.66,-72.40),2.2),
            # The lower edge, where the crowns are close enough to frame the view.
            ('linde',(-33.11,-71.50),3.3),('ahorn',(-31.16,-73.29),3.9),('linde',(-29.39,-74.84),3.3),('kirsche',(-28.24,-73.07),2.4),('blutbuche',(-21.05,-76.80),3.9),('linde',(-19.59,-75.27),3.1),('birke',(-22.35,-75.71),2.9),
            ('ahorn',(-13.54,-78.94),4.2),('birke',(-12.05,-77.45),3.4),('birke',(-11.04,-78.52),3.),('linde',(-1.41,-78.52),3.9),('kirsche',(0.15,-76.80),2.6),
            ('ahorn',(5.82,-78.09),4.3),('linde',(7.55,-76.36),3.4),('weißdorn',(4.40,-76.58),2.4),('birke',(12.63,-76.80),3.5),('birke',(13.53,-78.09),3.1),('erle',(11.84,-78.09),2.6),
            ('ahorn',(19.31,-78.09),3.9),('kirsche',(20.76,-76.58),2.5),('linde',(24.91,-80.00),3.8),('blutbuche',(29.75,-79.58),4.),
            # Beyond the sides and the lower edge, where the last tabs still look.
            ('ahorn',(-41.49,-42.42),3.),('linde',(-36.43,-68.99),3.3),('linde',(38.64,-54.44),2.8),('ahorn',(36.58,-77.87),3.4),
            ('linde',(-22.26,-87.37),3.8),('ahorn',(3.27,-88.16),4.),('linde',(18.27,-88.76),3.8),('ahorn',(-30.29,-88.16),4.)):
        tree(*p,h,kind,wood,.5 if p[1]>-79. else .34)
    willow(*(-20.15,-34.70),2.7)
    willow(*(-36.04,-34.11),2.5)
    for p,h,wide,flower in (
            ((-35.20,-17.61),.5,1.3,None),((-31.20,-17.28),.55,1.4,2),((-20.71,-25.46),.5,1.2,0),((-15.89,-24.36),.45,1.2,3),((-15.55,-44.08),.6,1.3,0),((-16.84,-45.46),.5,1.2,2),
            ((-0.79,-42.42),.55,1.3,3),((0.18,-33.52),.5,1.2,0),((13.85,-52.12),.65,1.4,2),((12.51,-52.38),.55,1.2,0),((18.84,-47.08),.6,1.3,3),((-8.66,-54.70),.55,1.2,2),
            ((-32.11,-58.97),.6,1.3,0),((-19.79,-62.64),.6,1.3,2),((18.07,-39.89),.5,1.2,1),((-30.07,-75.27),.75,1.4,3),((-20.29,-77.23),.75,1.4,2),((-12.56,-79.37),.8,1.4,0),
            ((-0.57,-78.52),.75,1.4,3),((6.66,-78.09),.8,1.4,2),((13.01,-78.73),.75,1.4,0),((20.04,-78.09),.75,1.4,1),((29.46,-78.94),.8,1.4,3),((7.25,-34.11),.45,1.2,3),
            ((11.15,-59.72),.55,1.3,0),((0.17,-53.93),.55,1.3,3),((9.97,-66.91),.55,1.3,2),((32.88,-50.81),.6,1.4,0)):
        bush(*p,h,wide,flower)
    # Single heads stand above the drifts.
    leaf = crowns['strauch']
    for x,d,a,c,turn,m in drifts:
        span = TreeSpan(x,d,soil,leaf)
        tone = {'Hahnenfuß':9,'Margeriten':13,'Wiesenklee':17}[m]
        for i in range(56):
            t,w = wood.uniform(0,tau),wood.random()**.5
            u,v = rotate(x,d,turn,.52*a*w*cos(t),.55*c*w*sin(t))
            p,g = xyz(u,v,soil+wood.uniform(.05,.1)),wood.uniform(0,pi)
            way = Vector((cos(g),sin(g),.2))*wood.uniform(.028,.045)
            leaf.leaf(p-way,p+way,.03,g+pi/2,tone+wood.randrange(4),.008)
        span.finish()


grove()


# Who and what stands in the park is measured in life size. The scale grows towards the viewer.
for name,tone,rough in (('Lack weiß','f3f0e6',.4),('Lack schwarz','26272c',.45),('Lack rot','c5382c',.45),('Lack blau','2d629c',.45),
                        ('Lack grün','3c7a55',.5),('Plane creme','f6ead0',.75),('Plane gelb','f7c81e',.7),('Zinkblech','a7afb4',.5)):
    surface(name,tone,rough)['bake_density'] = .55
surface('Bierbank','cf9446',.62,texture=('ab7330',(12.,2.,4.),.004))
surface('Lattenholz','a9764a',.7,texture=('80532f',(3.,3.,14.),.006))


def evening_glass(name,glass,light,**levels):
    """Panes that keep their own colour by day and warm up from dusk."""
    shader = surface(name,light,.22,.2,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('Laubenfenster','4a5d66','ffb560',day=.02,evening=.5,dusk=1.7,night=1.8,dawn=.6)
evening_glass('Budenlicht','ffe6b4','ffc877',day=.1,evening=.75,dusk=2.1,night=2.2,dawn=.8)
bulb = bd._spark('ffc985',7.)
lantern = bd._spark('ffd9a0',10.)


class Fleck(city_parts):
    """Local axes inside a shared batch: x ahead, y to the left and z up, at scale k."""
    def __init__(self,into,x=0.,y=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k = into,(x,y,z),k
        self.c,self.s = cos(turn)*k,sin(turn)*k

    def where(self,x,y,z=0.):
        u,v,w = self.origin
        p = u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z
        return self.into.where(*p) if isinstance(self.into,Fleck) else p

    def add(self,vs,fs,m):
        u,v,w = self.origin
        self.into.add([(u+self.c*x-self.s*y,v+self.s*x+self.c*y,w+self.k*z) for x,y,z in vs],fs,m)


def near(d):
    return .128+.0015*max(0.,-22.-d)


def spot(b,x,d,turn=0.,z=0.):
    """A frame in life size on the ground of the park."""
    return Fleck(b,x,d,soil+z,turn,near(d))


def along(line,s):
    """Place and bearing s metres along a line."""
    for a,c in zip(line,line[1:]):
        w = hypot(c[0]-a[0],c[1]-a[1])
        if s<w or c is line[-1]:
            t = s/w
            return a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t,atan2(c[1]-a[1],c[0]-a[0])
        s -= w


def rounds(q,rows,m,n=4):
    """An upright body through rings of (x, y, z, radius along x, radius along y), from below. It is open at its foot."""
    disc = [(cos(tau*(i+.5)/n),sin(tau*(i+.5)/n)) for i in range(n)]
    rows = [[(x+a*u,y+c*v,z) for u,v in disc] for x,y,z,a,c in rows]
    rings(q,rows,m,False)
    q.face(rows[-1],m)


def tuft(q,x,y,z,r,m):
    """A flower head, a bulb, a ball."""
    q.add([(x,y,z+r),(x,y,z-r),*((x+r*cos(i*pi/2+x*9),y+r*sin(i*pi/2+x*9),z) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


coats = ('b8402f','ece5d5','2f5d86','d9a441','4d6b52','7a4a78','c97b52','f4efe4','33415c','8fb3c4')
kit = ('f7c600','f7c600','ffd21f','f2bd0c','24262c','24262c','2f3138','f3eedd')
skins = ('d19a76','b57a55','8a5a40','ebb890')
hairs = ('3a2a22','241f1d','c79b62','6a4a34','8f8a84')
trousers = ('2f3a4c','443b3a','4a5a66','594236','8b7f6b')
idle = Random(1965)


def person(q,x,y,z=0.,turn=0.,pose='stand',h=1.85,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands or walks at z, or sits on an edge or on the ground at that height, looking along turn."""
    f = Fleck(q,x,y,z,turn,h*r.uniform(.93,1.07))
    coat,legs,skin_ = coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    up_ = pose in ('stand','walk')
    low = 0. if up_ else -.42
    step = .12*r.choice((-1,1)) if pose=='walk' else .02
    for s in (-1,1):
        if up_:
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.045,legs,.062,3)
        else:
            f.tube((0,s*.055,.045),(.25,s*.07,.05),.058,legs,.048,3)
            f.tube((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.045,legs,.032,3)
    rounds(f,[(0,0,low+.43,.085,.11),(0,0,low+.77,.08,.135),(0,0,low+.84,.036,.05)],coat)
    if hands:
        for s,(u,v,w) in zip((-1,1),hands):
            f.tube((0,s*.122,low+.79),(u,v,low+w),.037,coat,.027,3)
    tuft(f,.012,0,low+.91,.078,skin_)
    rounds(f,[(-.016,0,low+.89,.07,.07),(0,0,low+1.01,.045,.045)],hat or r.choice(hairs))
    return f


def guest(q,x,y,z,turn=0.,h=1.85,r=idle,coat=None):
    """The part of a seated person that shows above a table, a bench or a gunwale."""
    f = Fleck(q,x,y,z,turn,h*r.uniform(.94,1.06))
    rounds(f,[(0,0,0,.09,.11),(0,0,.33,.08,.135),(0,0,.41,.036,.05)],coat or r.choice(coats))
    tuft(f,.012,0,.49,.075,r.choice(skins))
    rounds(f,[(-.014,0,.47,.068,.068),(0,0,.59,.042,.042)],r.choice(hairs))


def supporter(q,x,y,turn,r,z=0.):
    """A fan in yellow and black. Some hold a scarf between their raised hands."""
    f = Fleck(q,x,y,z,turn+r.uniform(-.25,.25),r.choice((1.85,1.85,1.8,1.95,1.45))*r.uniform(.95,1.05))
    coat,lean = r.choice(kit),r.uniform(-.05,.05)
    disc = [(cos(tau*(i+.5)/4),sin(tau*(i+.5)/4)) for i in range(4)]
    rows = [[(u+a*c,v*s,w) for c,s in disc] for u,v,w,a in ((lean,.1,0.,.1),(0.,.11,.45,.085),(0.,.14,.78,.075),(0.,.05,.86,.04))]
    rings(f,rows[:2],r.choice(('24262c','2f3a4c','24262c','4a5a66')),False)
    rings(f,rows[1:],coat,False)
    tuft(f,.01,0,.92,.08,r.choice(skins))
    hat = r.choice(('f7c600','24262c',*hairs))
    f.add([(.075*c-.012,.075*s,.93) for c,s in disc]+[(-.01,0,1.05)],[(i,(i+1)%4,4) for i in range(4)],hat)
    if r.random()<.3:
        for s in (-1,1):
            f.tube((0,s*.12,.79),(.08,s*.3,1.16),.037,coat,.027,3)
        for i in range(4):
            u,w = -.4+.2*i,1.16+.02*(i%2)
            f.face([(.09,u,w-.07),(.09,u+.2,w-.07),(.09,u+.2,w+.07),(.09,u,w+.07)],'Süd' if i%2 else 'Lack schwarz')
    else:
        rings(f,[[(a*c,1.25*a*s,w) for c,s in disc] for w,a in ((.78,.082),(.87,.06))],r.choice(('Süd','Lack schwarz')),False)


def flag(name,p,long,high,turn,paint,n=6,m=4):
    """A cloth with its hoist at p, blown out along turn. paint gives the colour of each square."""
    b = city_parts()
    c,s = cos(turn),sin(turn)
    def at(i,j):
        t = i/n
        fold = .075*long*t*sin(6.6*t+.8*j/m)
        return p[0]+c*long*t-s*fold,p[1]+s*long*t+c*fold,p[2]-high*j/m-.12*long*t*t
    for i in range(n):
        for j in range(m):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    b.draw('Bolmke • Fahne '+name,0,0,0)['breeze'] = 1.


gold,ink = 'Süd','Lack schwarz'
patterns = (lambda i,j: gold if j<2 else ink,lambda i,j: gold if 1<=j<3 else ink,lambda i,j: gold if (i//2+j)%2 else ink,
            lambda i,j: gold if i<3 else ink,lambda i,j: gold if j in (0,3) else ink,lambda i,j: ink if i+1.5*j<3.6 else gold)
wind = -.5


def mast(b,x,d,high,long,wide,paint,tone='Lack weiß'):
    """A pole with a flag, in life-size metres."""
    q = spot(b,x,d)
    q.vertical(0,0,-.3,high,.075,tone,.045,5)
    tuft(q,0,0,high+.12,.17,gold)
    flag('am Mast',q.where(.06,0,high-.15),long*q.k,wide*q.k,wind,paint)


def festoon(q,a,b,sag,n,r=.13):
    """Bulbs on a wire between two points."""
    a,b = Vector(a),Vector(b)
    at = lambda t: a.lerp(b,t)-up*4*sag*t*(1-t)
    for i in range(5):
        q.tube(at(i/5),at((i+1)/5),.17*r,'Lack schwarz',n=3)
    for i in range(n):
        tuft(q,*(at((i+.5)/n)-up*r),r,bulb)


def way_lamp(b,x,d,power=0.,high=4.4):
    """A plain post with a flat head. Only some of them carry a light of their own."""
    q = spot(b,x,d)
    q.vertical(0,0,-.2,high,.075,'iron',.05,5)
    q.vertical(0,0,high,high+.42,.24,lantern,.34,6)
    q.vertical(0,0,high+.42,high+.54,.44,'iron',.14,6)
    if power:
        lamp('Bolmke • Weglicht',xyz(*q.where(0,0,high-.2)),power,.22,'ffc27a')


def parasol(q,x,y,z,r,high,tones,n=8):
    q.vertical(x,y,z,z+high,.05,'Lattenholz',n=4)
    for i in range(n):
        a,c = i*tau/n+.2,(i+1)*tau/n+.2
        e,f = ((x+r*cos(t),y+r*sin(t)) for t in (a,c))
        m = tones[i%len(tones)]
        q.face([(*e,z+.8*high),(*f,z+.8*high),(x,y,z+1.05*high)],m)
        q.face([(*e,z+.72*high),(*f,z+.72*high),(*f,z+.8*high),(*e,z+.8*high)],m)


def bench(q,x,y,turn,long=2.2,sitters=0,r=idle):
    """A park bench. Whoever sits on it looks along turn."""
    f = Fleck(q,x,y,0,turn)
    f.block(0,0,.46,.5,long,.07,'Lattenholz')
    f.block(-.3,0,.78,.07,long,.36,'Lattenholz')
    for s in (-1,1):
        f.block(-.04,s*long*.38,.2,.42,.08,.44,'iron')
    for i in range(sitters):
        person(f,.02,(i-(sitters-1)/2)*.72,.5,r.uniform(-.3,.3),'sit',r=r)


def dog(q,x,y,turn,tone,k=1.):
    f = Fleck(q,x,y,0,turn,k)
    f.tube((-.4,0,.5),(.35,0,.54),.15,tone,.18,5)
    f.tube((.35,0,.62),(.62,0,.84),.13,tone,.12,4)
    f.tube((.62,0,.84),(.86,0,.78),.1,tone,.05,4)
    for u in (-.32,.3):
        for s in (-1,1):
            f.tube((u,s*.1,.46),(u+.02,s*.1,0),.05,tone,.04,3)
    f.tube((-.4,0,.56),(-.66,0,.86),.045,tone,.02,3)


def bicycle(q,x,y,turn,tone,rider=None,r=idle):
    """A bicycle on its stand, or with somebody in the saddle."""
    f = Fleck(q,x,y,0,turn,1.1)
    p = lambda u,z,v=0.: (u,v+(0. if rider else .1*z),z)
    for c in (-.55,.55):
        for i in range(8):
            a,e = i*pi/4,(i+1)*pi/4
            f.face([p(c+.36*cos(a),.36+.36*sin(a)),p(c+.36*cos(e),.36+.36*sin(e)),p(c+.27*cos(e),.36+.27*sin(e)),p(c+.27*cos(a),.36+.27*sin(a))],'Lack schwarz')
    for a,c,w in (((-.55,.36),(-.06,.32),.035),((-.06,.32),(-.2,.95),.04),((-.06,.32),(.38,.85),.04),((-.14,.7),(.36,.92),.04),((.55,.36),(.34,1.1),.035)):
        f.tube(p(*a),p(*c),w,tone,n=3)
    f.tube(p(.3,1.12,-.28),p(.3,1.12,.28),.035,'Lack schwarz',n=3)
    f.block(*p(-.22,1.),.3,.16,.08,'Lack schwarz')
    if rider:
        person(f,-.2,0,.98,0,'sit',1.7,rider,hands=((.27,-.13,.52),(.27,.13,.52)),r=r)


def booth(q,stripe,r,grill=False):
    """A stand 6 m long with a striped roof. Its counter looks along +y."""
    q.block(0,-1.9,1.4,6.,.1,2.9,'Lack weiß')
    for s in (-1,1):
        q.block(s*2.95,-.5,1.4,.1,2.8,2.9,'Lack weiß')
        q.block(s*2.95,1.7,1.5,.12,.12,3.1,'Lattenholz')
    q.block(0,1.6,.58,6.1,.8,1.24,stripe)
    q.block(0,1.65,1.25,6.4,1.1,.1,'Bierbank')
    q.block(0,-1.76,2.05,5.4,.1,1.3,'Budenlicht')
    n = 9
    for i in range(n):
        a,c = -3.4+6.8*i/n,-3.4+6.8*(i+1)/n
        m = 'Lack weiß' if i%2 else stripe
        rings(q,[[(a,-2.3,z),(c,-2.3,z),(c,3.,z-.75),(a,3.,z-.75)] for z in (3.7,3.8)],m)
        q.face([(c,3.02,2.45),(a,3.02,2.45),(a,3.02,3.),(c,3.02,3.)],m)
    for i in range(6):
        q.vertical(-2.5+i,1.6,1.3,1.75,.17,('e9b04a','c5382c','ece5d5')[i%3],n=5)
        if i%2==0:
            tuft(q,(a+c)/2,3.1,2.42,.13,bulb)
    for x in (-1.6,.9):
        person(q,x,.3,0,pi/2,'stand',coat='f4efe4',r=r)
    if grill:
        q.block(4.6,1.2,.9,1.9,1.1,.2,ink)
        q.block(4.6,1.2,1.02,1.7,.9,.05,'c0562c')
        for s in (-1,1):
            q.block(4.6+s*.75,1.2,.4,.09,.9,.84,'iron')
        person(q,4.6,.2,0,pi/2,'stand',coat='f4efe4',hat='f4efe4',r=r)


def bar_table(q,x,y,r,n=3,shade=None):
    """A standing table with its guests."""
    q.vertical(x,y,0,1.1,.06,'iron',n=4)
    q.vertical(x,y,1.1,1.17,.42,'Lack weiß',n=7)
    for i in range(n):
        a = i*tau/n+r.uniform(0,.8)
        person(q,x+.72*cos(a),y+.72*sin(a),0,a+pi,'stand',coat=r.choice(kit) if r.random()<.7 else None,r=r)
        tuft(q,x+.24*cos(a),y+.24*sin(a),1.27,.08,'e9b04a')
    if shade:
        parasol(q,x,y,1.1,1.7,1.75,shade)


def on_the_way():
    """The fans on the red path, the arch they pass, their flags and the stalls at the road."""
    group('22  •  Fans auf dem Weg')
    r = Random(1909)
    b = city_parts()
    s = 1.4
    while s<64.:
        x,d,a = along(fan_way,s)
        k = near(d)
        side = r.uniform(-.58,.58)
        size = r.choice((1,2,3,3,4,5,6))
        q = Fleck(b,x-side*sin(a),d+side*cos(a),soil+.03,a+pi,k)
        for i in range(size):
            t = 2.4*i+r.uniform(0,.8)
            w = .62*i**.6
            supporter(q,1.3*w*cos(t),max(-(.76-side)/k,min((.76+side)/k,w*sin(t))),0,r)
        if size>2 and r.random()<.5:
            # One of them swings a flag on a long stick.
            e = r.choice((-1,1))*r.uniform(.3,.7)
            q.tube((.3,e,.9),(.75,e*1.4,4.4),.035,'Lattenholz',n=3)
            flag('geschwenkt',q.where(.62,e*1.28,4.3),2.5*k,1.7*k,wind+r.uniform(-.5,.5),r.choice(patterns))
        s += r.uniform(.4,.95)
    b.draw('Bolmke • Fans',0,0,0)

    # Between the crossing and the gates the groups close up. Whoever stood there before keeps the place.
    b = city_parts()
    taken = [(*ground(u,v),w) for u,v,w in groups]
    n = 0
    while n<34:
        u = r.uniform(-.95,.95) if n<10 else r.uniform(-11.,11.)
        v = r.uniform(-21.4,-17.4) if n<10 else r.uniform(-13.1,-10.7)
        if min(abs(u-w) for w in stalls)<1. and n>9:
            continue
        x,d = ground(u,v)
        size = r.choice((3,4,5,6))
        if any(hypot(x-X,d-D)<w+.05*size+.05 for X,D,w in taken):
            continue
        taken.append((x,d,.05*size+.1))
        q = Fleck(b,x,d,.03,yaw0+pi/2,.118)
        for i in range(size):
            t = 2.4*i+r.uniform(0,.8)
            supporter(q,.75*i**.6*cos(t),.75*i**.6*sin(t),0,r)
        if n%2:
            q.tube((.3,.4,.9),(.5,.6,4.2),.035,'Lattenholz',n=3)
            flag('am Stadion',q.where(.49,.58,4.1),2.6*.118,1.8*.118,wind+r.uniform(-.4,.4),r.choice(patterns))
        n += 1
    b.draw('Bolmke • Fans am Einlass',0,0,0)

    # The arch, blown up in rings of yellow and black.
    b = city_parts()
    x,d,a = along(fan_way,3.4)
    q = Fleck(b,x,d,soil,a+pi/2,1.)
    path = [(-1.12,0,-.02),(-1.12,0,.34),*((-1.12*cos(i*pi/10),0,.42+.92*sin(i*pi/10)) for i in range(1,10)),(1.12,0,.34),(1.12,0,-.02)]
    for i,(p,e) in enumerate(zip(path,path[1:])):
        q.tube(p,e,.155,gold if i%2 else ink,n=8)
    for s in (-1,1):
        q.tube((s*1.12,0,.4),(s*1.5,-.5,0),.008,'Lack weiß',n=3)
        q.tube((s*1.12,0,.4),(s*1.5,.5,0),.008,'Lack weiß',n=3)
    # Masts on both sides of the path.
    for i,s in enumerate((6.4,10.,13.6,17.2,20.8,24.4,28.,31.6)):
        x,d,a = along(fan_way,s)
        for e in (-1,1):
            mast(b,x-e*1.32*sin(a),d+e*1.32*cos(a),8.5,4.4,2.8,patterns[(2*i+(e>0))%6])
    b.draw('Bolmke • Bogen und Masten',0,0,0)

    # Sausages, drinks and scarves, with their backs to the road.
    b = city_parts()
    for i,(p,stripe) in enumerate((((-9.85,-27.93),'Lack rot'),((-8.17,-28.85),gold),((-6.49,-29.77),'Lack grün'),((-4.76,-30.68),'Lack rot'),((-3.03,-31.58),gold),((-1.32,-32.48),'Lack blau'))):
        q = spot(b,*p,yaw0+pi)
        booth(q,stripe,r,i in (0,3))
        for j in range(4):
            supporter(q,-1.3+(j//3)*2.4+r.uniform(-.2,.2),2.9+.85*(j%3),-pi/2,r)
    for i,p in enumerate(((-9.33,-30.98),(-8.02,-31.73),(-6.72,-32.48),(-5.43,-32.92),(-4.14,-33.81),(-2.86,-34.25),(-8.70,-32.77),(-6.11,-34.40),(-3.56,-35.43))):
        bar_table(spot(b,*p,.4*i),0,0,r,3+i%2,(('Plane gelb','Lack weiß'),('Plane creme',),None)[i%3])
    # Bulbs hang from pole to pole in front of the hatches.
    poles = []
    for i,p in enumerate(((-10.85,-30.37),(-8.54,-30.98),(-7.33,-33.66),(-4.95,-31.73),(-4.33,-35.57),(-1.52,-33.81))):
        q = spot(b,*p)
        q.vertical(0,0,-.2,5.4,.1,'Lattenholz',.07,5)
        poles.append(q.where(0,0,5.3))
    q = Fleck(b,0,0,0,0,1.)
    for i,j in ((0,1),(1,2),(1,3),(2,3),(3,4),(3,5),(4,5)):
        festoon(q,poles[i],poles[j],.09,8,.024)
    b.draw('Bolmke • Buden',0,0,0)
    for p in ((-7.51,-32.03),(-3.50,-33.81)):
        lamp('Bolmke • Budenlicht',xyz(*p,.66),8.,.3,'ffbf70')


on_the_way()


for name,tone,dark in (('Kunstrasen hell','6cb35c','559c4b'),('Kunstrasen dunkel','559f4d','438a40'),('Asche','c98a63','a8694a')):
    surface(name,tone,.9,texture=(dark,(4.,4.,4.),.005))


def pitch():
    """A small pitch beside the garden way. Yellow plays red, the parents stand along the line."""
    r = Random(1956)
    x,d = (10.28,-40.46)
    k = near(d)
    b = city_parts()
    q = Fleck(b,x,d,soil,yaw0,k)
    L,B = 50.,32.
    q.face([(-29,-19,.1),(29,-19,.1),(29,19,.1),(-29,19,.1)],'Asche')
    for i in range(10):
        a = -L/2+L*i/10
        q.face([(a,-B/2,.135),(a+L/10,-B/2,.135),(a+L/10,B/2,.135),(a,B/2,.135)],'Kunstrasen dunkel' if i%2 else 'Kunstrasen hell')
    w = .17
    def line(u0,v0,u1,v1):
        q.face([(u0-w,v0-w,.165),(u1+w,v0-w,.165),(u1+w,v1+w,.165),(u0-w,v1+w,.165)],'Lack weiß')
    for s in (-1,1):
        line(-L/2,s*B/2,L/2,s*B/2)
        line(s*L/2,-B/2+2*w,s*L/2,B/2-2*w)
        for v in (-9,9):
            line(*sorted((s*(L/2-9),s*(L/2-2*w)))[:1],v,sorted((s*(L/2-9),s*(L/2-2*w)))[1],v)
        line(s*(L/2-9),-9+2*w,s*(L/2-9),9-2*w)
    line(0,-B/2+2*w,0,B/2-2*w)
    for i in range(20):
        a,c = i*tau/20,(i+1)*tau/20
        q.face([(m*cos(t),m*sin(t),.195) for t,m in ((a,4.7),(a,5.05),(c,5.05),(c,4.7))],'Lack weiß')
    b.draw('Ground cover • Bolzplatz',0,0,0)

    b = city_parts()
    q = Fleck(b,x,d,soil,yaw0,k)
    for s in (-1,1):
        g = Fleck(q,s*25.2,0,0,0 if s>0 else pi)
        for v in (-2.6,2.6):
            g.vertical(0,v,-.2,2.3,.1,'Lack weiß',n=4)
            g.tube((0,v,2.25),(1.7,v,.05),.05,'Lack weiß',n=3)
        g.tube((0,-2.7,2.3),(0,2.7,2.3),.1,'Lack weiß',n=4)
        for i in range(9):
            v = -2.4+.6*i
            g.tube((.06,v,2.24),(1.68,v,.06),.022,'Lack weiß',n=3)
        for t in (.3,.62,.94):
            g.tube((1.7*t,-2.55,2.27*(1-t)+.04),(1.7*t,2.55,2.27*(1-t)+.04),.022,'Lack weiß',n=3)
        # The fence that stops the ball.
        for i in range(9):
            g.vertical(4.4,-12+3*i,-.2,4.6,.07,'Zinkblech',n=4)
        for z in (.4,1.8,3.2,4.55):
            g.tube((4.4,-12,z),(4.4,12,z),.04,'Zinkblech',n=3)
        person(g,-1.2,r.uniform(-.8,.8),0,pi,'stand',1.55,'3c7a55','26272c',hands=((.2,-.3,.7),(.2,.3,.7)),r=r)
    ball = 5.5,-3.
    for i,(u,v) in enumerate(((4.4,-2.6),(6.6,-4.6),(2.2,3.4),(-3.6,-5.8),(-6.4,2.2),(12.4,-1.6),(11.2,6.4),(8.4,1.2),(-12.8,-2.6),(16.2,-6.4),(-1.4,-11.),(1.8,10.2))):
        way = atan2(ball[1]-v,ball[0]-u)
        person(q,u,v,.1,way+r.uniform(-.3,.3),'walk',1.6,'f7c600' if i%2 else 'c5382c','24262c' if i%2 else 'f3f0e6',hands=((.22,-.2,.62),(-.12,.22,.6)),r=r)
    tuft(q,*ball,.42,.24,'Lack weiß')
    for i in range(11):
        u = -21+4.1*i+r.uniform(-1.2,1.2)
        person(q,u,-17.6+r.uniform(-.5,.5),0,pi/2+r.uniform(-.3,.3),'stand',r=r)
        if i%3==0:
            person(q,u+1.,-17.8,0,pi/2+.4,'stand',1.2,r=r)
    for u in (-12,-6,8):
        bench(q,u,18.6,-pi/2,3.4,3,r)
    for u,v,a,m in ((-26,-18,.2,'c5382c'),(-24.4,-18.6,.3,'2d629c'),(24,-18.4,2.8,'f7c600'),(25.6,-17.8,2.9,'3c7a55')):
        bicycle(q,u,v,a,m)
    for u,v in ((-27.6,16.6),(27.6,16.6),(-27.6,-16.8),(27.6,-16.8)):
        q.vertical(u,v,-.2,9.6,.13,'Zinkblech',.08,5)
        q.block(u,v,9.8,1.5,.5,.5,lantern)
    for u,v in ((-27.6,16.6),(27.6,-16.8)):
        lamp('Bolzplatz',xyz(*q.where(.7*u,.5*v,9.)),24.,.3,'ffe2b4')
    b.draw('Bolmke • Bolzplatz',0,0,0)


def beer_garden():
    """Long tables under parasols, a band in its pavilion and strings of bulbs beside the red path."""
    group('22  •  Biergarten')
    r = Random(1873)
    x,d = (4.68,-59.96)
    k = near(d)
    b = city_parts()
    q = Fleck(b,x,d,soil,-.12,k)
    outline = lambda m: [(u*m,v*m,0) for u,v in curve([(-25,-16),(-10,-20.5),(12,-20),(25.5,-14),(26.5,4),(24,19),(6,23),(-14,22.5),(-25.5,15),(-27.5,0)],3.,True)]
    for m,z,tone in ((1.022,.21,'Lattenholz'),(1.,.23,'Splitt')):
        q.face([(u,v,z) for u,v,_ in outline(m)],tone)
    q.face([(-40.5,-3.2,.2),(-26,-3.4,.2),(-26,2.4,.2),(-40.5,1.8,.2)],'Splitt')
    b.draw('Ground cover • Biergarten',0,0,0)

    b = city_parts()
    q = Fleck(b,x,d,soil,-.12,k)
    for i in range(5):
        for j in range(4):
            u,v = -20.+9.6*i+1.8*(j%2),-14.6+7.6*j
            if j==3 and i!=2:
                continue
            f = Fleck(q,u,v,.02,r.uniform(-.05,.05))
            f.block(0,0,.8,5.,1.1,.1,'Bierbank')
            for e in (-1.9,1.9):
                f.block(e,0,.38,.12,.9,.76,'iron')
            for s in (-1,1):
                f.block(0,s*1.25,.46,5.,.42,.09,'Bierbank')
                for e in (-1.9,1.9):
                    f.block(e,s*1.25,.21,.1,.34,.42,'iron')
                for w in (-2.,-1.2,-.4,.4,1.2,2.):
                    if r.random()<.62:
                        guest(f,w,s*1.25,.5,-s*pi/2+r.uniform(-.4,.4),1.9,r,r.choice(kit) if r.random()<.35 else None)
            for w in (-1.7,-.8,.1,.9,1.8):
                f.vertical(w,r.uniform(-.3,.3),.85,1.13,.1,r.choice(('e9b04a','e9b04a','ece5d5')),n=5)
            if (i+j)%3!=2:
                parasol(f,0,0,.02,2.75,3.5,(('Plane gelb','Lack weiß'),('Plane creme',),('Plane creme','Lack rot'))[(i+2*j)%3])
    # The house with the taps: a hatch over its whole front, a tiled roof and barrels.
    f = Fleck(q,11.5,17.6,0,-.04)
    f.block(0,.6,1.6,12.,5.,3.2,'Lattenholz')
    f.block(0,-1.94,1.95,10.4,.1,1.5,'Budenlicht')
    f.block(0,-2.4,.6,11.,.7,1.2,'Lack grün')
    f.block(0,-2.45,1.25,11.4,1.,.1,'Bierbank')
    rings(f,[[(-6.8,-3.6,z),(6.8,-3.6,z),(6.8,4.,z),(-6.8,4.,z)] for z in (3.15,3.3)]+[[(-5.4,.1,5.4),(5.4,.1,5.4),(5.4,.3,5.4),(-5.4,.3,5.4)]],'ac5a3c')
    f.block(4.2,1.2,5.,.9,.9,2.4,'brick')
    for i in range(5):
        f.vertical(7.8+.95*(i%3),-1.2+1.1*(i//3),0,1.05,.44,'timber',n=7)
        person(f,-4.4+2.2*i,-3.9-.8*(i%2),0,pi/2+r.uniform(-.3,.3),'stand',coat=r.choice(kit) if i%2 else None,r=r)
    for u in (-3.4,0,3.2):
        guest(f,u,-1.72,1.3,-pi/2,1.8,r,'f4efe4')
    # The band plays under a round roof.
    f = Fleck(q,-14.5,16.4,0,.1,1.15)
    f.vertical(0,0,-.2,.6,3.5,'Lack weiß',n=10)
    f.vertical(0,0,.6,.66,3.3,'Lattenholz',n=10)
    for i in range(10):
        a = (i+.5)*tau/10
        f.vertical(3.15*cos(a),3.15*sin(a),.6,3.5,.09,'Lack weiß',n=4)
    lathe(f,0,0,[(3.45,3.85),(3.62,3.85),(4.7,1.5),(5.6,.16),(6.3,.05)],'Lack grün',10,tau/20)
    for i in range(6):
        a = 1.05*i+.3
        person(f,1.7*cos(a),1.5*sin(a),.66,-pi/2+.5*cos(a),'stand',1.8,'2b2d33','2b2d33',hat='f7c600',hands=((.3,-.1,.72),(.3,.12,.66)),r=r)
        f.block(1.7*cos(a)+.1,1.5*sin(a)-.5,1.9,.5,.4,.5,'d9a441')
    # Hedges in tubs along the edge and bulbs between tall poles.
    edge = outline(.985)
    for i,(u,v,_) in enumerate(edge):
        if i%2 or abs(v+.6)<4. and u<0:
            continue
        a = edge[(i+1)%len(edge)]
        f = Fleck(q,u,v,0,atan2(a[1]-v,a[0]-u))
        f.block(0,0,.3,3.6,1.,.6,'Lattenholz')
        f.block(0,0,.85,3.5,.95,.7,('4f7a34','5f8b3c')[i%4//2])
        for t in range(3):
            tuft(f,-1.2+1.2*t,r.uniform(-.2,.2),1.28,.26,('e0647f','f8dd74','faf7ec','c23a5c')[(i//2+t)%4])
    poles = []
    for u,v in ((-24,-14),(-25.5,13),(-6,20.5),(25,14),(24,-12),(0,-19.4),(2,1.2)):
        q.vertical(u,v,-.2,6.2,.12,'Lattenholz',.08,5)
        poles.append((u,v,6.1))
    for i,j,m in ((0,6,13),(1,6,13),(2,6,9),(3,6,12),(4,6,12),(5,6,9),(0,5,12),(5,4,12)):
        festoon(q,poles[i],poles[j],.9,m,.17)
    b.draw('Bolmke • Biergarten',0,0,0)
    for u,v,p in ((-11,2,6.4),(12,-3,6.4),(11,13,4.6)):
        lamp('Biergarten',xyz(*q.where(u,v,4.6)),p,.4,'ffbe72')


def playground():
    """A tower with a slide, swings, a net to climb, a roundabout and a sand pit, with parents on the benches."""
    group('22  •  Spielplatz')
    r = Random(1978)
    x,d = (-11.72,-56.98)
    k = 1.15*near(d)
    b = city_parts()
    q = Fleck(b,x,d,soil,.1,k)
    for m,z,tone in ((1.03,.1,'Lattenholz'),(1.,.13,'Spielsand')):
        q.face([(*p,z) for p in blob(0,0,33.*m,27.*m,0.,.05,28,1.1)],tone)
    b.draw('Ground cover • Spielplatz',0,0,0)

    b = city_parts()
    q = Fleck(b,x,d,soil,.1,k)
    child = lambda f,u,v,z,a,pose='stand',**more: person(f,u,v,z,a,pose,r.uniform(1.15,1.45),r=r,**more)
    # Two towers with a rope bridge between them.
    f = Fleck(q,-7.5,6.,0,.25)
    for c,high,roof in ((-2.4,2.3,'Lack rot'),(2.6,1.7,'Lack blau')):
        for u in (-.85,.85):
            for v in (-.85,.85):
                f.vertical(c+u,v,-.2,high+2.1,.1,'Lattenholz',n=4)
        f.block(c,0,high,1.9,1.9,.12,'Lattenholz')
        for v in (-.85,.85):
            f.block(c,v,high+.5,1.6,.07,.6,'Plane gelb')
        rings(f,[[(c-1.2,-1.2,high+1.95),(c+1.2,-1.2,high+1.95),(c+1.2,1.2,high+1.95),(c-1.2,1.2,high+1.95)],
                 [(c-.1,-.1,high+3.4),(c+.1,-.1,high+3.4),(c+.1,.1,high+3.4),(c-.1,.1,high+3.4)]],roof)
        child(f,c,.1,high+.06,r.uniform(0,6))
    for i in range(6):
        t = (i+.5)/6
        f.block(-1.45+3.1*t,0,2.3-.6*t-.5*sin(pi*t),.4,1.2,.07,'Bierbank')
    for v in (-.62,.62):
        f.tube((-1.5,v,3.1),(1.7,v,2.5),.035,'Lack schwarz',n=3)
    slide = [(3.6+4.*t,1.72-1.6*t**.85) for t in (0,.2,.45,.7,.9,1.)]
    ribbon(f,[[(u,v,z+e) for u,z in slide] for v,e in ((-.55,.3),(-.45,0),(.45,0),(.55,.3))],'Plane gelb')
    f.block(7.3,0,.02,.7,1.,.12,'Plane gelb')
    child(f,5.2,0,1.05,0,'ground')
    child(f,8.6,.6,0,2.6,'walk')
    for i in range(5):
        f.block(-3.5-.13*(4-i),0,.3+.45*i,.12,1.1,.09,'Lattenholz')
    # Swings for four.
    f = Fleck(q,8.5,8.,0,-.12)
    for u in (-4.6,0,4.6):
        for v in (-1.3,1.3):
            f.tube((u,v,-.1),(u,0,3.3),.1,'Lack rot',n=4)
    f.tube((-4.8,0,3.3),(4.8,0,3.3),.11,'Lack rot',n=5)
    for u,s in ((-3.3,.5),(-1.4,-.35),(1.3,.1),(3.2,-.7)):
        for e in (-.32,.32):
            f.tube((u+e,0,3.25),(u+e,s,.72),.03,'Lack schwarz',n=3)
        f.block(u,s,.7,.8,.36,.07,'Lack schwarz')
        if u!=1.3:
            child(f,u,s,.74,pi/2 if s>0 else -pi/2,'sit')
    person(f,-3.3,-1.9,0,pi/2,'stand',r=r)
    # The net on its mast.
    f = Fleck(q,9.5,-4.,0,.3)
    f.vertical(0,0,-.2,5.8,.13,'Lack blau',.09,6)
    ring = [[(m*cos(i*pi/3),m*sin(i*pi/3),z) for i in range(6)] for m,z in ((4.1,.05),(3.,1.55),(1.95,3.),(.95,4.4))]
    for i in range(6):
        f.tube(ring[0][i],(0,0,5.7),.05,'Lack rot',n=3)
        for row in ring[1:]:
            f.tube(row[i],row[(i+1)%6],.04,'Lack rot',n=3)
    for u,v,z,a in ((2.2,.4,1.5,pi),(-1.,1.6,2.2,-1.),(-.4,-1.,3.6,1.2)):
        child(f,u,v,z,a)
    # Roundabout, seesaw and sand pit.
    f = Fleck(q,.6,-1.6)
    f.vertical(0,0,.1,.32,1.7,'Lack grün',n=10)
    f.vertical(0,0,.3,1.2,.09,'Zinkblech',n=4)
    for i in range(5):
        a = i*tau/5
        f.tube((.2*cos(a),.2*sin(a),1.15),(1.5*cos(a),1.5*sin(a),1.05),.05,'Zinkblech',n=3)
        if i in (0,2,3):
            child(f,1.15*cos(a+.5),1.15*sin(a+.5),.32,a+.5+pi)
    f = Fleck(q,-9.,-8.4,0,.5)
    f.vertical(0,0,-.1,.75,.2,'Zinkblech',n=5)
    f.tube((-2.6,0,.45),(2.6,0,1.1),.12,'Lack blau',n=4)
    child(f,-2.3,0,.56,0,'sit')
    child(f,2.3,0,1.14,pi,'sit')
    f = Fleck(q,1.5,-9.6)
    for i in range(12):
        a = i*tau/12
        Fleck(f,3.3*cos(a),2.5*sin(a),0,a+pi/2).block(0,0,.2,1.6,.35,.44,'Bierbank')
    rounds(f,[(.4,.3,.1,.9,.8),(.4,.3,.75,.3,.3)],'d9b77c',6)
    for u,v,a in ((-1.2,.2,.2),(1.5,-.4,2.6),(.2,-1.2,1.4)):
        child(f,u,v,.13,a,'ground')
    for u,v,a,n in ((-15.4,2.,0,2),(-3.5,13.,-pi/2,3),(14.6,1.4,pi,2),(9.,-12.4,pi/2,2)):
        bench(q,u,v,a,3.2,n,r)
    for u,v,a in ((3.4,3.6,2.),(-2.8,-5.4,.6),(5.2,-10.4,1.2),(-11.8,-2.4,4.)):
        child(q,u,v,.1,a,'walk')
    for u,v,a in ((-10.4,-10.8,1.),(12.6,3.8,3.4),(1.2,4.4,5.)):
        person(q,u,v,.1,a,'stand',r=r)
    # A pram and two small bicycles.
    f = Fleck(q,-14.8,-1.4,0,.6)
    f.block(0,0,.85,1.1,.6,.5,'2d629c')
    for u in (-.4,.4):
        for v in (-.3,.3):
            f.tube((u,v-.04,.24),(u,v+.04,.24),.24,'Lack schwarz',n=7)
    f.tube((-.5,0,1.),(-1.,0,1.4),.05,'iron',n=3)
    bicycle(q,14.4,-7.,1.,'c5382c')
    bicycle(q,15.4,-6.,1.2,'f7c600')
    b.draw('Bolmke • Spielplatz',0,0,0)
    lamp('Spielplatz',xyz(*q.where(1.,1.,5.)),6.,.4,'ffcf94')


pitch()
beer_garden()
playground()


still = material('Fjord').copy()
still.name = 'Teichwasser'
still.node_tree.nodes['Bump'].inputs['Distance'].default_value = .008
still.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .06
tones = still.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp.elements
tones[0].color,tones[1].color = color('2f6470'),color('5d96a0')
shore = curve([(-36.81,-26.55),(-36.31,-22.14),(-33.46,-19.89),(-29.30,-20.05),(-25.90,-21.66),(-22.46,-24.36),(-21.03,-28.09),(-21.78,-31.73),(-24.63,-33.52),(-27.40,-32.62),(-30.04,-34.70),(-33.28,-34.70),(-35.68,-31.13)],.8,True)
level = soil+.03


def swan(q,x,y,turn,k=1.):
    f = Fleck(q,x,y,0,turn,k)
    rings(f,[[(u*a,v*a,z) for u,v in ((-.62,0),(-.3,-.26),(.2,-.24),(.42,0),(.2,.24),(-.3,.26))] for z,a in ((-.04,.7),(.12,1.),(.34,.62))],'Lack weiß')
    f.tube((.34,0,.2),(.44,0,.66),.07,'Lack weiß',.05,4)
    f.tube((.42,0,.66),(.66,0,.6),.07,'Lack weiß',.03,4)


def duck(q,x,y,turn,drake,k=1.):
    f = Fleck(q,x,y,0,turn,k)
    f.tube((-.3,0,.12),(.18,0,.1),.13,'cfc6b6' if drake else '9a7a55',.12,5)
    tuft(f,.24,0,.28,.1,'2f6b4f' if drake else '8a6a48')


def rowing_boat(q,x,y,turn,tone,crew=0,r=idle):
    """An open boat of 4.6 m. Its crew is one at the oars and one or two in the stern."""
    f = Fleck(q,x,y,0,turn,1.15)
    plan = ((-2.2,.5),(-1.,.78),(.4,.8),(1.5,.5),(2.35,.04))
    hull = lambda a,z: [(u*a,-v*a,z+.1*abs(u/2.3)**2.4) for u,v in plan]+[(u*a,v*a,z+.1*abs(u/2.3)**2.4) for u,v in reversed(plan)]
    rings(f,[hull(.86,-.14),hull(1.,.42)],tone,False)
    rings(f,[hull(1.,.42),hull(.9,.42),hull(.84,.12)],'Lattenholz',False)
    f.face(hull(.85,.13),'Lattenholz')
    for u in (-1.4,-.2,.9):
        f.block(u,0,.34,.34,1.3,.06,'Bierbank')
    if crew:
        guest(f,-.1,0,.38,pi,1.85,r)
        for s in (-1,1):
            f.tube((-.35,s*.4,.75),(-.2,s*2.9,.02),.04,'Bierbank',n=3)
        for i in range(crew-1):
            guest(f,-1.4+.02*i,(.3 if i else -.3) if crew>2 else 0,.38,0,1.75,r)


def pedal_boat(q,x,y,turn,r):
    """Two people pedal between the wings of a white swan."""
    f = Fleck(q,x,y,0,turn,1.25)
    rings(f,[[(u*a,v*a,z) for u,v in ((-1.7,-.5),(-1.2,-.9),(.9,-.9),(1.5,-.4),(1.5,.4),(.9,.9),(-1.2,.9),(-1.7,.5))] for z,a in ((-.1,.84),(.42,1.))],'Lack weiß')
    for s in (-1,1):
        f.block(-.3,s*.82,.72,1.7,.12,.6,'Lack weiß')
        guest(f,-.25,s*.36,.5,0,1.8,r)
    f.tube((1.15,0,.4),(1.5,0,1.7),.2,'Lack weiß',.13,5)
    f.tube((1.42,0,1.75),(2.05,0,1.62),.17,'Lack weiß',.05,5)


def pond():
    """The boating pond: a jetty with a hut for the boats, swans to pedal, an island and reeds."""
    group('22  •  Bootsteich')
    r = Random(1905)
    b = city_parts()
    b.face([(*p,level) for p in shore],still)
    # The bank: a course of stone at the water, earth and grass behind it.
    rows = [[(*p,z) for p in beside(shore,s)] for s,z in ((.12,level-.02),(.0,level+.05),(-.16,level+.055),(-.42,soil-.01))]
    for row in rows:
        row.append(row[0])
    ribbon(b,rows[:2][::-1],'Waschbeton')
    ribbon(b,rows[1:3][::-1],'Waschbeton')
    ribbon(b,rows[2:][::-1],'Langes Gras')
    # An island with a hut for the ducks.
    x,d = (-31.81,-27.16)
    k = near(d)
    q = Fleck(b,x,d,level,.3,k)
    isle = lambda a,z: [(a*u,a*v,z) for u,v in blob(0,0,13.,9.,0.,.1,18,.7)]
    rings(q,[isle(1.06,-.2),isle(1.,.3),isle(.8,.75)],'Langes Gras')
    q.block(3.2,-1.6,1.3,1.7,1.4,1.1,'Lattenholz')
    rings(q,[[(2.2,-2.5,1.85),(4.2,-2.5,1.85),(4.2,-.7,1.85),(2.2,-.7,1.85)],[(2.2,-1.62,2.5),(4.2,-1.62,2.5),(4.2,-1.58,2.5),(2.2,-1.58,2.5)]],'ac5a3c')
    q.block(3.2,-2.31,1.2,.6,.05,.6,'Lack schwarz')
    b.draw('Bolmke • Bootsteich',0,0,0)

    # Hut and jetty lie on the right bank beside the pond way.
    b = city_parts()
    x,d = (-21.09,-29.31)
    q = Fleck(b,x,d,soil,pi+.12,near(d))
    q.block(5.15,0,.62,12.7,3.,.16,'Lattenholz')
    q.block(13.,0,.62,3.,15.,.16,'Lattenholz')
    for u,v in ((2.,1.3),(2.,-1.3),(8.,1.3),(8.,-1.3),*((14.3,w) for w in (-7.2,-3.6,0,3.6,7.2)),*((11.7,w) for w in (-7.2,-3.6,3.6,7.2))):
        q.vertical(u,v,-.3,1.35,.16,'timber',n=5)
    for i,(v,tone) in enumerate(((-6.4,'Lack weiß'),(-4.3,'Lack rot'),(-2.2,'Lack weiß'),(2.2,'Lack blau'),(4.3,'Lack weiß'),(6.4,'Lack grün'))):
        rowing_boat(Fleck(q,0,0,(level-soil)/q.k),17.4,v,r.uniform(-.12,.12),tone)
    for i,(u,v,tone) in enumerate(((8.4,-3.4,'Lack blau'),(8.2,3.6,'Lack rot'))):
        rowing_boat(Fleck(q,0,0,(level-soil)/q.k),u,v,pi/2,tone)
    f = Fleck(q,-4.6,1.4)
    f.block(0,0,1.5,5.4,7.,3.,'Lack weiß')
    for z in (.2,1.5,2.85):
        f.block(0,0,z,5.5,7.1,.22,'Lattenholz')
    rings(f,[[(-3.5,-4.4,2.96),(3.5,-4.4,2.96),(3.5,4.4,2.96),(-3.5,4.4,2.96)],[(-.12,-3.4,4.9),(.12,-3.4,4.9),(.12,3.4,4.9),(-.12,3.4,4.9)]],'7d3f33')
    f.block(2.76,-.6,1.75,.1,3.6,1.2,'Budenlicht')
    f.block(2.95,-.6,1.02,.7,4.,.12,'Bierbank')
    for v in (-2.2,1.2):
        f.face([(v-.8,-3.56,1.),(v+.8,-3.56,1.),(v+.8,-3.56,2.2),(v-.8,-3.56,2.2)],'Laubenfenster')
        f.face([(v+.8,3.56,1.),(v-.8,3.56,1.),(v-.8,3.56,2.2),(v+.8,3.56,2.2)],'Laubenfenster')
    for i,(u,v) in enumerate(((0.,-6.),(-4.4,-6.8),(-8.6,-4.2),(-9.,1.4),(1.4,8.6))):
        g = Fleck(q,u,v,.03,.3*i)
        g.vertical(0,0,0,.78,.08,'iron',n=4)
        g.vertical(0,0,.78,.86,.75,'Lack weiß',n=8)
        parasol(g,0,0,0,2.2,3.3,(('Lack blau','Lack weiß'),('Plane creme',))[i%2])
        for j in range(3):
            a = 2.1*j+i
            person(g,1.15*cos(a),1.15*sin(a),.46,a+pi,'sit',r=r)
    for u,v,a,p in ((1.6,.4,0,'stand'),(4.8,-.5,.2,'walk'),(10.2,.6,.1,'walk'),(13.,-5.,.4,'stand'),(13.2,3.,-.3,'stand')):
        person(q,u,v,.7 if u>.5 else 0,a,p,r=r)
    festoon(q,(-1.6,-4.,4.8),(14.,-7.2,3.6),.5,11,.16)
    festoon(q,(-1.6,5.,4.8),(14.,7.2,3.6),.5,11,.16)
    for v in (-7.2,7.2):
        q.vertical(14.,v,.6,3.7,.07,'timber',n=4)
    b.draw('Bolmke • Bootsverleih',0,0,0)
    lamp('Bootsverleih',xyz(*q.where(4.,-2.,3.6)),7.,.3,'ffc27a')

    b = city_parts()
    q = Fleck(b,0,0,level,0,1.)
    for p,a,tone,crew in (((-33.82,-23.41),.4,'Lack weiß',2),((-28.77,-24.04),2.7,'Lack rot',3),((-34.46,-29.31),1.2,'Lack blau',2),((-27.77,-30.22),3.5,'Lack weiß',3)):
        rowing_boat(Fleck(q,*p,0,a,near(p[1])),0,0,0,tone,crew,r)
    for p,a in (((-31.21,-23.09),.2),((-26.39,-26.23),2.4),((-29.28,-30.83),-.4)):
        pedal_boat(Fleck(q,*p,0,a,near(p[1])),0,0,0,r)
    for i in range(16):
        x,d = (-31.62,-31.73) if i<7 else (-24.73,-23.41) if i<12 else (-35.25,-24.99)
        f = Fleck(q,x+r.uniform(-1.1,1.1),d+r.uniform(-.9,.9),0,r.uniform(0,6),near(d)*1.25)
        swan(f,0,0,0) if i in (0,1,7,12) else duck(f,0,0,0,i%2)
    b.draw('Bolmke • Boote',0,0,0)

    # Reeds on the far and the left bank, all of them with their feet in the water.
    leaf = crowns['strauch']
    wet = lambda x,d: sum((a[1]>d)!=(e[1]>d) and x<a[0]+(d-a[1])*(e[0]-a[0])/(e[1]-a[1]) for a,e in zip(shore,shore[1:]+shore[:1]))%2
    for p,wide in (((-36.64,-23.09),1.5),((-35.28,-20.86),1.6),((-36.00,-30.83),1.4),((-34.37,-33.81),1.6),((-27.15,-20.86),1.3),((-23.37,-33.22),1.2),((-30.92,-25.92),.7)):
        span = TreeSpan(*p,level,leaf)
        for i in range(110):
            a,w = r.uniform(0,tau),r.random()**.5
            u,v = p[0]+wide*w*cos(a),p[1]+.55*wide*w*sin(a)
            if not wet(u,v):
                continue
            stem = xyz(u,v,level-.02)
            tip = stem+Vector((r.uniform(-.06,.06),r.uniform(-.06,.06),r.uniform(.3,.52)))
            leaf.leaf(stem,tip,.022,r.uniform(0,3),r.choice((1,2,3,3,4)),.01)
        span.finish()


def roses():
    """A round rose garden: hedges, eight beds, four arches and a basin in the middle."""
    group('22  •  Rosengarten')
    r = Random(1913)
    x,d = (-25.89,-56.22)
    k = near(d)*1.12
    b = city_parts()
    q = Fleck(b,x,d,soil,.2,k)
    disc = lambda m,z,n=40: [(m*cos(i*tau/n),m*sin(i*tau/n),z) for i in range(n)]
    q.face(disc(21.5,.1),'Splitt')
    b.draw('Ground cover • Rosengarten',0,0,0)
    b = city_parts()
    q = Fleck(b,x,d,soil,.2,k)
    leaf = crowns['strauch']
    for i in range(8):
        a,e = i*tau/8+.13,(i+1)*tau/8-.13
        arc = [a+(e-a)*j/5 for j in range(6)]
        for (m0,m1),z,m in (((7.6,14.4),.3,'4c5c33'),((18.4,20.2),1.5,'4d7a35')):
            ring = [(m0*cos(t),m0*sin(t)) for t in arc[::-1]]+[(m1*cos(t),m1*sin(t)) for t in arc]
            rings(q,[[(u,v,w) for u,v in ring] for w in (-.1,z)],m)
        tones = ((0,3),(2,1),(1,2),(3,0),(0,2),(2,0),(1,0),(3,2))[i]
        for j in range(20):
            t,m = a+.05+(e-a-.1)*r.random(),r.uniform(8.2,13.8)
            u,v,w = q.where(m*cos(t),m*sin(t),.25)
            root = xyz(u,v,w)
            span = TreeSpan(u,v,soil,leaf)
            h = r.uniform(.2,.27)
            for n in range(7):
                g,o = 2.399*n+r.random(),r.random()
                stem = root+Vector((.26*cos(g)*o,.26*sin(g)*o,.2+.4*r.random()))*h
                leaf.leaf(stem,stem+Vector((.45*cos(g),.45*sin(g),r.uniform(-.1,.25)))*h,.17*h,g+pi/2,r.choice((0,1,1,2,3)),.03*h)
            for n in range(6):
                g,o = 2.399*n+r.random(),((n+.5)/6)**.5
                c = root+Vector((.5*o*cos(g),.5*o*sin(g),1.-.42*o*o))*h
                way = Vector((cos(g),sin(g),r.uniform(-.25,.25)))*.2*h
                leaf.leaf(c-way,c+way,.17*h,g+pi/2,5+4*tones[j%2]+r.choice((0,1,1,2,2,3)),.04*h)
            span.finish()
    # Four arches full of roses over the ways into the garden.
    for i in range(4):
        a = i*tau/4
        f = Fleck(q,19.3*cos(a),19.3*sin(a),0,a+pi/2)
        for s in (-.9,.9):
            path = [(-2.3,s,-.1),(-2.3,s,2.6),*((-2.3*cos(j*pi/6),s,2.6+2.*sin(j*pi/6)) for j in range(1,6)),(2.3,s,2.6),(2.3,s,-.1)]
            for p,e in zip(path,path[1:]):
                f.tube(p,e,.09,'Lack weiß',n=3)
        for j in range(26):
            t = pi*(j+.5)/26
            u,v,w = f.where(-2.4*cos(t),r.uniform(-1.,1.),1.4+3.3*sin(t)**.8)
            c = xyz(u,v,w)
            span = TreeSpan(u,v,soil,leaf)
            for n in range(6):
                g = 2.399*n+j
                way = Vector((cos(g),sin(g),r.uniform(-.6,.6)))*.075
                leaf.leaf(c,c+way*1.5,.03,g+pi/2,(0,1,2)[n%3] if n<3 else (5,13)[i%2]+r.randrange(1,4),.02)
            span.finish()
    # The basin with a bowl, benches between the hedges and those who walk here.
    lathe(q,0,0,[(-.1,4.2),(.75,4.2),(.75,3.7),(.42,3.65)],'Waschbeton',20,caps=False)
    q.face(disc(3.72,.5,20),still)
    lathe(q,0,0,[(.3,.5),(1.7,.32),(1.9,1.5),(2.12,1.6),(2.05,1.3),(1.95,.2),(2.9,.16),(3.1,.5),(3.,.1)],'Waschbeton',10)
    for i in range(8):
        a = (i+.5)*tau/8
        if i%2:
            bench(q,17.*cos(a),17.*sin(a),a+pi,2.6,i%3,r)
    for i in range(14):
        a,m = r.uniform(0,tau),r.choice((5.6,6.2,15.6,16.2))
        person(q,m*cos(a),m*sin(a),.08,a+r.choice((-pi/2,pi/2,pi)),r.choice(('walk','stand')),r=r)
    b.draw('Bolmke • Rosengarten',0,0,0)
    lamp('Rosengarten',xyz(*q.where(0,0,5.)),7.,.4,'ffcf94')


def allotments():
    """Plots with their summer houses on both sides of the lane."""
    group('22  •  Kleingarten Bolmke')
    r = Random(1919)
    b = city_parts()
    n = 0
    for (x,d),turn,columns,rows in (((19.09,-58.97),yaw0+.05,6,3),((19.98,-71.05),yaw0+.05,5,2)):
        k = near(d)*.92
        for i in range(columns):
            for j in range(rows):
                q = Fleck(b,*rotate(x,d,turn,(i+.5)*3.9,(j+.5)*(3.35 if rows==3 else 3.6)),soil,turn+(pi if j==1 else 0),k)
                W,D = 1.86/k,1.55/k
                hedge = ('4f7a34','5b8638','456d30')[n%3]
                for u,v,w,e in ((-W,0,.7,2*D),(0,D,2*W-1.,.7),(W-.4,D-1.6,.0,.0)):
                    if w:
                        q.block(u,v,.6,w,e,1.4,hedge)
                q.block(-.62*W,-D,.55,.72*W,.6,1.2,hedge)
                q.block(.56*W,-D,.55,.8*W,.6,1.2,hedge)
                # The house: timber walls, a gable or a flat roof, a lit window and a terrace.
                f = Fleck(q,-.38*W,.42*D,0,r.choice((0,0,pi/2)))
                wall,roof = r.choice(('Lattenholz','7a5038','Lack grün','c9a878','8a4a35','ece5d5')),r.choice(('8a4537','5b6068','9c5a40','6d5647'))
                f.block(0,0,1.3,4.8,3.8,2.7,wall)
                if n%4:
                    rings(f,[[(-2.9,-2.5,2.62),(2.9,-2.5,2.62),(2.9,2.5,2.62),(-2.9,2.5,2.62)],[(-2.9,-.06,4.4),(2.9,-.06,4.4),(2.9,.06,4.4),(-2.9,.06,4.4)]],roof)
                else:
                    f.block(0,0,2.75,5.8,4.8,.2,roof)
                for s in (-1,1):
                    f.face([(s*-1.7,s*-1.93,1.),(s*-.3,s*-1.93,1.),(s*-.3,s*-1.93,2.1),(s*-1.7,s*-1.93,2.1)],'Laubenfenster')
                    f.block(s*1.1,s*-1.93,1.1,1.,.06,2.1,'Lack weiß')
                q.block(-.38*W,-.18*D,.06,5.4,3.2,.16,'Waschbeton')
                if n%3!=1:
                    parasol(q,-.38*W,-.2*D,.1,1.7,2.7,(('Lack rot','Lack weiß'),('Plane creme',),('Plane gelb','Lack weiß'),('Lack grün','Plane creme'))[n%4],7)
                for s in range(r.choice((0,1,2,2))):
                    person(q,-.38*W-1.3+2.6*s,-.22*D,.5,pi*s,'sit',r=r)
                # Beds in rows.
                for t in range(4):
                    u = .16*W+t*.2*W
                    q.block(u,.1*D,.08,.14*W,1.25*D,.24,'Gartenerde')
                    q.block(u,.1*D,.3,.085*W,1.15*D,r.choice((.3,.45,.7)),r.choice(('5e8f3a','7aa845','4c7a38','8fae4a')))
                    if t%2==n%2:
                        for e in range(4):
                            tuft(q,u,(-.4+.3*e)*D,r.uniform(.7,.95),.3,r.choice(('e0647f','f7c600','f4efe0','c5382c','ab6fb0')))
                if n%5==2:
                    g = Fleck(q,.45*W,.72*D)
                    g.block(0,0,.9,3.8,2.2,1.8,'Fenster')
                    rings(g,[[(-1.95,-1.15,1.8),(1.95,-1.15,1.8),(1.95,1.15,1.8),(-1.95,1.15,1.8)],[(-1.95,-.04,2.7),(1.95,-.04,2.7),(1.95,.04,2.7),(-1.95,.04,2.7)]],'Rauch')
                else:
                    q.vertical(.12*W,.8*D,-.1,1.,.42,'Lack blau',n=6)
                if r.random()<.7:
                    person(q,.08*W,r.uniform(-.5,.3)*D,0,r.uniform(0,6),'stand',hat='e3cf9a',r=r)
                if n%4==1:
                    mast(b,*q.where(.86*W,-.8*D)[:2],7.4,3.,1.9,patterns[n%6])
                if n%7!=3:
                    x_,d_,_ = q.where(.78*W,.62*D)
                    tree(x_,d_,r.uniform(1.,1.35),r.choice(('kirsche','weißdorn','linde','kirsche')),r,.4)
                n += 1
    b.draw('Bolmke • Kleingärten',0,0,0)


pond()
roses()
allotments()


def picnic(b,x,d,turn,people,tone,trim,r,extra=''):
    """A blanket with a basket and those who sit round it."""
    q = spot(b,x,d,turn)
    q.block(0,0,.05,3.6,2.8,.1,trim)
    q.block(0,0,.075,3.1,2.3,.1,tone)
    q.block(.5,.3,.3,.7,.5,.36,'Bierbank')
    for i in range(3):
        q.vertical(-.4+.45*i,-.3+.2*(i%2),.12,.42,.09,('e9b04a','f4efe4','c5382c')[i],n=5)
    for i in range(people):
        a = i*tau/people+r.uniform(-.3,.3)
        person(q,1.25*cos(a),.95*sin(a),.1,a+pi+r.uniform(-.5,.5),'ground',r.choice((1.85,1.8,1.4)),r.choice(kit) if r.random()<.4 else None,r=r)
    if extra=='hund':
        dog(q,2.6,-.6,r.uniform(0,6),r.choice(('8a5a35','3a2f28','d9c4a0')),1.2)
    if extra=='rad':
        bicycle(q,2.7,.7,1.2,r.choice(('2d629c','c5382c','3c7a55')))
        bicycle(q,3.3,.2,1.35,r.choice(('f7c600','26272c')))


def lie(q,x,y,turn,r):
    """Somebody stretched out in the grass."""
    f = Fleck(q,x,y,0,turn,1.85)
    for s in (-1,1):
        f.tube((-.5,s*.07,.035),(-.04,s*.05,.06),.04,'2f3a4c',.06,3)
    f.tube((-.08,0,.07),(.34,0,.075),.09,r.choice(coats),.11,5)
    tuft(f,.46,0,.09,.08,r.choice(skins))


def on_the_lawns():
    """Picnics, walkers, cyclists, benches and lamps between the larger places."""
    group('22  •  Im Park')
    r = Random(1997)
    b = city_parts()
    for (x,d),a,n,tone,trim,extra in (
            ((-8.35,-37.61),.4,4,'c5382c','f4efe0','hund'),((-5.62,-41.30),1.7,3,'2d629c','8fb3c4',''),((-3.05,-37.03),.9,4,'f7c600','26272c','rad'),((-4.46,-45.18),2.3,3,'3c7a55','f4efe0',''),
            ((-1.59,-46.27),.3,2,'e0a0ae','f4efe0',''),((-9.92,-40.74),1.1,3,'f7c600','26272c',''),((-2.17,-41.58),.5,5,'8fb3c4','c5382c',''),
            ((-12.35,-48.43),.2,4,'c5382c','f7c81e','rad'),((-10.29,-49.76),1.4,3,'2d629c','f4efe0',''),((-17.32,-48.69),.8,3,'3c7a55','f4efe0','hund'),
            ((3.77,-51.07),.4,3,'f7c600','26272c',''),((7.72,-52.90),1.2,4,'8fb3c4','f4efe0',''),((1.03,-68.53),.1,4,'c5382c','f4efe0',''),((5.40,-68.76),1.9,3,'2d629c','f7c81e','rad'),
            ((12.73,-64.55),.6,3,'f7c600','f4efe0','hund'),((13.48,-59.72),1.,2,'c5382c','8fb3c4',''),((-33.76,-37.89),.3,3,'2d629c','f4efe0',''),((-28.73,-39.32),1.2,4,'f7c600','26272c','hund'),
            ((-24.06,-37.03),2.,2,'c5382c','f4efe0',''),((20.38,-42.42),.5,3,'3c7a55','f4efe0',''),((-27.36,-62.40),.4,3,'8fb3c4','f4efe0',''),((-17.49,-68.30),.7,4,'c5382c','f4efe0','rad'),
            ((3.47,-73.51),.2,3,'2d629c','8fb3c4',''),((-25.10,-69.91),1.5,3,'f7c600','f4efe0','')):
        picnic(b,x,d,a,n,tone,trim,r,extra)
    for (x,d),a in (((-7.19,-39.32),.6),((-3.95,-42.98),2.5),((-9.42,-43.53),1.1),((8.29,-68.53),.3),((-26.06,-38.18),2.),((-12.94,-50.28),.2)):
        lie(spot(b,x,d,a),0,0,0,r)
    # Children after a ball, two at badminton, one with a kite that lies on the grass.
    q = spot(b,*(-0.51,-43.81))
    for u,v,a,h in ((-3.,0,.3,1.3),(-1.,2.4,4.4,1.25),(2.,1.,3.4,1.4),(1.,-2.,2.,1.8)):
        person(q,u,v,0,a,'walk',h,r=r)
    tuft(q,.2,.3,.25,.25,'f4efe4')
    q = spot(b,*(-21.09,-39.32),.2)
    for s in (-1,1):
        person(q,s*3.4,0,0,pi/2+s*pi/2,'stand',hands=((.2,-.2,.6),(.4,.2,1.)),r=r)
        q.vertical(0,s*2.6,-.1,1.6,.06,'Zinkblech',n=4)
    for z in (.9,1.2,1.5):
        q.tube((0,-2.6,z),(0,2.6,z),.03,'Lack weiß',n=3)
    q = spot(b,*(9.35,-63.12),.5)
    q.face([(-1.6,0,.12),(0,-1.1,.12),(1.8,0,.14),(0,1.1,.12)],'Lack rot')
    q.face([(-1.6,0,.125),(0,-1.1,.125),(0,1.1,.125)],'Plane gelb')
    for i in range(6):
        tuft(q,-2.-.55*i,.25*sin(1.9*i),.12,.16,('f7c600','2d629c')[i%2])
    person(q,1.4,2.,0,-2.,'stand',1.4,r=r)
    person(q,3.,1.4,0,-2.6,'stand',r=r)

    # Who walks, rides or runs on the ways, and the benches beside them.
    n = 0
    for line,start,end,step in ((pond_way,1.,46.,1.9),(garden_way,1.5,48.,2.),(side_ways[0],1.,9.,2.4),(side_ways[1],1.,24.,2.3),(side_ways[2],2.,30.,2.8),(side_ways[3],1.,24.,2.6)):
        s = start
        while s<end:
            x,d,a = along(line,s)
            e = r.uniform(-.3,.3)
            back = r.random()<.5
            q = Fleck(b,x-e*sin(a),d+e*cos(a),soil+.022,a+pi*back,near(d))
            what = n%9
            if what in (2,6):
                bicycle(q,0,0,0,r.choice(('2d629c','c5382c','26272c','3c7a55')),r.choice(coats),r)
                if what==6:
                    bicycle(q,-2.2,.7,0,r.choice(('f7c600','c5382c')),r.choice(coats),r)
            elif what==4:
                person(q,0,0,0,0,'walk',r=r)
                dog(q,1.5,-.6,.2,r.choice(('8a5a35','3a2f28','d9c4a0','f0e8da')),1.15)
            elif what==7:
                # A runner with bent arms.
                person(q,0,0,0,0,'walk',1.85,r.choice(('e0792c','2d9c8a','c5382c')),'26272c',hands=((.22,-.14,.62),(-.06,.16,.6)),r=r)
            else:
                for i in range(r.choice((1,2,2,3))):
                    person(q,r.uniform(-.3,.3),-.75+.8*i,0,r.uniform(-.2,.2),'walk',1.85 if i<2 else 1.2,r=r)
            s += step*r.uniform(.7,1.3)
            n += 1
    for line,s,e in ((pond_way,9.,.95),(pond_way,13.5,.95),(pond_way,19.,.95),(pond_way,29.,.95),(pond_way,34.,-.95),(garden_way,6.,.95),(garden_way,12.,-.95),
                     (garden_way,17.5,.95),(garden_way,23.,-.95),(garden_way,29.,-.95),(side_ways[1],6.,.8),(side_ways[1],16.,.8),(side_ways[2],12.,.8),(side_ways[2],20.,.8),
                     (fan_way,17.,-1.35),(fan_way,38.,1.35),(fan_way,46.,-1.35)):
        x,d,a = along(line,s)
        bench(spot(b,x-e*sin(a),d+e*cos(a),a-(pi/2 if e>0 else -pi/2)),0,0,0,2.4,r.choice((0,1,2,2,3)),r)
    # Bicycles in their racks at the beer garden and where the red path begins.
    for p,a,count in (((-1.00,-60.70),1.3,9),((-10.57,-25.92),yaw0+pi/2,8),((3.10,-38.18),1.2,6)):
        q = spot(b,*p)
        for i in range(count):
            f = Fleck(q,.85*i*cos(a-pi/2),.85*i*sin(a-pi/2),0,a)
            bicycle(f,0,0,0,r.choice(('2d629c','c5382c','26272c','3c7a55','f7c600','8a8f96')))
    b.draw('Bolmke • Parkleben',0,0,0)

    b = city_parts()
    lit = 0
    for line,start,end,step,off in ((fan_way,8.,62.,5.6,1.28),(pond_way,4.,44.,7.4,-.84),(garden_way,4.5,46.,7.2,.84),(side_ways[1],5.,22.,7.6,-.7),(side_ways[3],4.,20.,7.4,.7),(side_ways[2],6.,28.,8.,.7)):
        s,k = start,0
        while s<end:
            x,d,a = along(line,s)
            e = off if line is not fan_way or k%2 else -off
            power = (14. if line is fan_way else 9.) if d>-73. and (line is fan_way or k%2==0) and lit<13 else 0
            lit += power>0
            way_lamp(b,x-e*sin(a),d+e*cos(a),power)
            s += step
            k += 1
    b.draw('Bolmke • Weglampen',0,0,0)


on_the_lawns()


trunks.draw('Bolmke • Stämme',0,0,0)
for kind,batch in crowns.items():
    batch.flush('Linden canopy • Bolmke '+kind)['breeze'] = .3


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

stems.draw('Town • street tree',0,0,0)


# --- The view to the north-east ----------------------------------------------------------

def lens_tower(h):
    """The black office tower by the main station, a lens on plan."""
    b = city_parts()
    w,t = .4*h,.2*h
    arc = [(-.5*w+w*i/9,-.5*t*(1.-(2.*i/9-1.)**2)) for i in range(10)]
    plan = arc+[(-x,-y) for x,y in arc[1:-1]]
    night = bd.facade('30333c',.2,.2,pane=(.6,.5),frame='4a4e58',lit=.4)
    rings(b,[[(x,y,z) for x,y in plan] for z in (0.,.93*h)],night)
    rings(b,[[(k*x,k*y,z) for x,y in plan] for k,z in ((1.02,.93*h),(1.02,.95*h),(.8,.95*h),(.8,h))],'23262d')
    b.block(.55*w,.1*t,.09*h,.7*w,1.1*t,.18*h,night)
    return b


def office(nx,ny,floors,tone,*,pitch=.3,storey=.23,pane=(1.,.5),glass=('33424c','8397a3'),crown='6d7276',lit=.36):
    """Flat-roofed office block with a set-back plant floor."""
    b = city_parts()
    w,t,h = nx*pitch,ny*pitch,floors*storey
    skin_ = bd.facade(tone,pitch,storey,pane=pane,glass=glass,frame='d8d5cc',lit=lit)
    b.block(0,0,.5*h-.5,w,t,h+1.,skin_)
    b.block(0,0,h+.03,1.02*w,1.03*t,.06,crown)
    b.block(.06*w,0,h+.16,.52*w,.56*t,.24,crown)
    b.lattice = pitch,storey,nx,ny
    return b


def furnace(h,whole=True):
    """Blast furnace of Phoenix West: shell and frame, skip bridge, downcomer, stoves and stack."""
    b = city_parts()
    rust,umber,sand = '7f4a35','533a33','a07656'
    b.block(-.02*h,-.08*h,.1*h,.66*h,.42*h,.24*h,umber)
    b.block(-.02*h,-.08*h,.24*h,.7*h,.22*h,.05*h,'zinc')
    lathe(b,0,.05*h,[(.2*h,.1*h),(.36*h,.125*h),(.62*h,.08*h),(.7*h,.07*h),(.76*h,.04*h)],rust,12)
    for s in (-1,1):
        for t in (-1,1):
            b.tube((s*.17*h,(.05+t*.14)*h,.2*h),(s*.12*h,(.05+t*.1)*h,.9*h),.013*h,umber,n=4)
        b.tube((s*.05*h,.05*h,.7*h),(s*.09*h,.05*h,1.*h),.02*h,sand,n=6)
    for z in (.36,.5,.63,.76,.89):
        b.block(0,.05*h,z*h,(.4-.14*z)*h,(.34-.12*z)*h,.016*h,sand)
    b.tube((-.09*h,.05*h,1.*h),(.09*h,.05*h,1.*h),.024*h,sand,n=6)
    b.tube((.09*h,.05*h,1.*h),(.42*h,0.,.55*h),.026*h,sand,n=6)
    lathe(b,.42*h,0,[(.12*h,.02*h),(.26*h,.075*h),(.48*h,.075*h),(.56*h,.025*h)],rust,10)
    for s in (-1,1):
        b.tube((-.64*h,-.12*h+s*.03*h,0.),(-.03*h,.02*h+s*.03*h,.93*h),.012*h,umber,n=4)
        b.tube((-.64*h,-.12*h+s*.03*h,.07*h),(-.05*h,.02*h+s*.03*h,.99*h),.01*h,umber,n=4)
        b.vertical((.42+s*.06)*h,-.04*h,0,.28*h,.01*h,umber,n=4)
    for i in range(3 if whole else 0):
        lathe(b,(.62+.16*i)*h,.08*h,[(0,.064*h),(.46*h,.064*h),(.54*h,.045*h),(.575*h,.01*h)],rust,10)
    b.tube((.56*h,.0,.16*h),(1.*h,.0,.16*h),.022*h,sand,n=6)
    b.vertical(1.12*h,.12*h,0,1.02*h,.034*h,'a8674b',.024*h,n=8)
    b.vertical(1.12*h,.12*h,.94*h,.98*h,.036*h,'e6dccb',n=8)
    return b


def steel_egg(h):
    """Water tower of Lanstrop: a riveted egg on lattice legs."""
    b = city_parts()
    iron = '59656d'
    foot_ring = [(.2*h*cos(i*tau/6),.2*h*sin(i*tau/6),0.) for i in range(6)]
    head_ring = [(.13*h*cos(i*tau/6),.13*h*sin(i*tau/6),.56*h) for i in range(6)]
    for i in range(6):
        b.tube(foot_ring[i],head_ring[i],.012*h,iron,n=4)
        for t in (.3,.62):
            p,q = (Vector(foot_ring[k%6]).lerp(Vector(head_ring[k%6]),t) for k in (i,i+1))
            b.tube(p,q,.008*h,iron,n=3)
    lathe(b,0,0,[(.47*h,.02*h),(.52*h,.1*h),(.6*h,.17*h),(.7*h,.2*h),(.8*h,.18*h),(.89*h,.1*h),(.92*h,.05*h),
                 (.98*h,.04*h),(h,.005*h)],iron,14)
    b.vertical(0,0,0,.5*h,.02*h,iron,n=5)
    return b


def park_east():
    """Pond, rose beds and the timber sail of the Westfalenpark around the television tower."""
    rng = Random(1959)
    look = dict(haze=town.haze,sky=town.sky)
    turf = bd._matter('7f9b45',shade=.7,grain=.7,**look)
    gravel = bd._matter('dccaa6',shade=.86,pools=.3,**look)
    def lawn_point(i,j):
        x,d = 1.8+1.13*i,17.6+1.13*j
        return xyz(x,d,town.ground(x,d)-(.02 if in_gardens(x,d) else .2))
    grid_mesh('Westfalenpark • Rasen',42,27,lawn_point,turf)

    def edge(a,k=1.):
        k *= 1.+.09*sin(2.*a+2.)+.08*sin(3.*a+.4)
        return lake[0]+k*lake[2]*cos(a),lake[1]+k*lake[3]*sin(a)
    b = city_parts()
    level = 0.
    b.face([(*edge(i*pi/36),level+.06) for i in range(72)],bd._wet(town.haze,town.sky,'2f5b63'))
    rings(b,[[(*edge(i*pi/36,k),level+z) for i in range(72)] for k,z in ((1.12,-.02),(1.08,.1),(1.,.1),(.995,.03))],
          bd._matter('a9a282',shade=.75,**look),False)
    spray = surface('Fontäne','eef5f7',.4,glow=.12)
    for u,v,h in ((-1.5,.1,.95),(-.2,.45,1.35),(1.2,.05,.95)):
        lathe(b,lake[0]+u,lake[1]+v,[(level,.035),(level+.55*h,.045),(level+.88*h,.085),(level+h,.01)],spray,6)
    b.draw('Westfalenpark • Teich',0,0,0)
    town.reserve(lake[0],lake[1],2.3*lake[2],2.4*lake[3])

    walks = [[edge(i*pi/12,1.3) for i in range(25)],
             [(12.4,24.9),(11.4,29.),(13.4,34.),(17.6,38.),(24.,41.)],
             [(11.4,29.),(8.2,27.4),(6.4,29.8),(8.4,34.4)],
             [(21.6,24.),(25.,27.5),(31.,28.),(37.,25.)],
             [(25.,27.5),(22.4,32.),(17.6,38.)],
             [(13.4,34.),(19.,30.6),(25.,27.5)]]
    for points in walks:
        way = bd._walk(points,.9)
        for p,q in zip(way,way[1:]):
            row = [(e[0]-e[3]*s*.3,e[1]+e[2]*s*.3) for e,s in ((p,-1),(q,-1),(q,1),(p,1))]
            town.batch(p[1],'Wege').face([(x,d,town.ground(x,d)+.05 if d > 25.6 else .0) for x,d in row],gravel)
        for x,d,u,v in way[2::3]:
            town.spark(x-.45*v,d+.45*u,1.)
    everywhere = [p for points in walks for p in bd._walk(points,.9)]

    # Rose beds in rows, a rectangle of colour below the pines.
    b = city_parts()
    tones = 'c93148','ef8f9b','e8b13c','d8455a','f2d9a0','e8742f'
    for i in range(6):
        for j in range(3):
            x,d = 27.6+1.*i+.35*j,31.6+1.05*j
            z = town.ground(x,d)
            rings(b,[[(x+u,d+v,z+h) for u,v in ((-.36,-.3),(.36,-.3),(.36,.3),(-.36,.3))] for h in (-.3,.12)],
                  bd._matter(rng.choice(tones),shade=.55,grain=6.,**look))
    # The sail: a square of timber, two corners up and two down.
    x0,d0 = 16.2,28.7
    z0 = town.ground(x0,d0)
    def sail(u,v):
        return x0+1.5*(u+.35*v),d0+1.3*(v-.35*u),z0+.75+.62*(u*u-v*v)
    n = 6
    for i in range(n):
        for j in range(n):
            quad = [sail(2.*(i+a)/n-1.,2.*(j+c)/n-1.) for a,c in ((0,0),(1,0),(1,1),(0,1))]
            b.face(quad,'e9e1cf')
            b.face([(x,d,z-.05) for x,d,z in quad[::-1]],'a88b66')
    for u in (-1.,1.):
        x,d,z = sail(0.,u)
        b.vertical(x,d,z0-.6,z,.06,'7c6a55',n=5)
    b.draw('Westfalenpark • Rosarium',0,0,0)
    town.reserve(x0,d0,3.6,3.4)
    town.reserve(30.4,32.8,7.2,3.6)

    crowd = []
    for _ in range(3000):
        if len(crowd) > 104:
            break
        x,d = rng.uniform(2.6,39.),rng.uniform(19.,45.)
        shore = on_lake(x,d)
        if not in_gardens(x,d) or shore < 1.16 or min(hypot(x-p[0],d-p[1]) for p in everywhere) < .7:
            continue
        if hypot(x-x0,d-d0) < 2.5 or abs(x-30.4) < 3.9 and abs(d-32.8) < 2.1:
            continue
        if any(hypot(x-a,d-c) < 1.1 for a,c in crowd) or shore < 1.6 and d < lake[1]+.6:
            continue
        clump = sin(.36*x+.4)+sin(.41*d+1.9)+.7*sin(.27*(x-d))
        if rng.random() > (.95 if clump > .1 else .22):
            continue
        crowd.append((x,d))
        town.tree(x,d,rng.uniform(.6,1.05)*town.size(d))


def north_east():
    """The centre with its churches, the B1, Phoenix West, and the plain of the Lippe."""
    rng = town.rng

    def quarter(x,d):
        u = town.lens.see(x,d,town.ground(x,d))[0]
        if d < 40.:
            kind = rng.choice(('quarter','quarter','villas') if u < 4. else ('villas','quarter','copse'))
        elif d < 60.:
            kind = rng.choice(('quarter','quarter','square','quarter','estate') if u < 4.5 else
                              ('villas','quarter','copse','villas','copse'))
        elif d < 82.:
            kind = rng.choice(('quarter','industry','villas','quarter','estate') if u < 4.5 else
                              ('villas','copse','copse','park'))
        else:
            kind = rng.choice(('villas','quarter','copse','villas','copse') if u < 4.5 else ('copse','copse','park'))
        # Slabs stand where they hide none of the towers.
        return 'quarter' if kind == 'estate' and (d < 54. and u > -7.5 or u > 2.2) else kind
    ruhrschnellweg = [(-48.,31.),(-39.4,38.4),(-20.,29.7),(-3.2,29.2),(1.3,30.),(4.4,35.4),(9.,42.),(11.2,50.),(20.,61.),(31.,86.)]
    town.avenue(ruhrschnellweg,2.6,trees=False)
    town.avenue([(-3.6,26.),(-6.4,36.),(-9.6,48.),(-12.,66.)],1.6)
    town.hill(34.,98.,22.,2.6,13.)
    x,d = town.spot(-1.,.3962)
    town.put(bd.church(5.5,1,wall='bfa67c',trim='d6c6a4',roof='6b6d72',cap='5f9181',head='tiers',nave=.8),
             x,d,.75,name='St. Reinoldi',flood=.4)
    x,d = town.spot(-3.6,.3979)
    town.put(bd.church(5.9,1,wall='ab9168',trim='cbb78f',roof='5d6068',cap='6a9484',head='needle',nave=.62,clock=False),
             x,d,.75,name='St. Petri',flood=.35)
    town.put(lens_tower(4.4),*town.spot(-5.1,.3835),.5,name='RWE-Turm',flood=.05)
    # The high-rise at the B1 beside the park, 23 floors behind reflecting glass.
    town.put(office(6,3,23,'8296a0',pane=(1.,.64),glass=('4a6a7e','7896a7'),crown='8b979d',lit=.2),
             *town.spot(3.55,.3985),.3,name='Westnetz-Tower',flood=.03)
    for u,top,nx,ny,floors,tone in ((-6.35,.3862,8,4,9,'d9d3c6'),(-4.05,.3845,6,3,8,'8d6a55'),(-2.3,.3838,9,3,7,'cfc8ba'),
                                    (.35,.3868,7,3,9,'a7b0b3'),(1.75,.3842,9,3,6,'d8c9ab'),(-7.6,.3835,7,3,11,'b9b4aa')):
        town.put(office(nx,ny,floors,tone),*town.spot(u,top),town.rng.choice((.52,.52-.5*pi)),name='Wallring • Büro')
    for u,top,h,whole in ((7.5,.3888,5.,True),(10.7,.3862,4.2,False)):
        town.put(furnace(h,whole),*town.spot(u,top),.12,name='Phoenix West',flood=.35)
    town.put(bd.hall(8.6,4.6,1.1,naves=4,wall='8a6a58',roof='9fb0b8'),*town.spot(1.2,.3755),.35,name='Westfalenhütte')
    # Traffic on the B1, two lanes in each direction.
    autos = Random(1962)
    paints = [bd._matter(t,town.haze,town.sky,shade=.8) for t in ('e8e8e4','2c3036','8f979c','9c2f2a','2f4d6e','d9b23a')]
    pane = bd._matter('38444c',town.haze,town.sky,shade=.8)
    for x,d,u,v in bd._walk(ruhrschnellweg,.62):
        for lane in (-.55,-.2,.2,.55):
            if autos.random() > .3 or not -23. < x < 10.:
                continue
            k,s = .5*town.size(d),-1. if lane > 0 else 1.
            a,c,z = x-lane*v,d+lane*u,town.ground(x-lane*v,d+lane*u)+.09
            car = town.batch(d,'Autos')
            for (p,q,w),(z0,z1),taper,tone in (((-.5,.5,.21),(.05,.17),.98,autos.choice(paints)),
                                               ((-.32,.26,.19),(.17,.3),.82,pane)):
                rings(car,[[(a+k*g*(e*u-f*v),c+k*g*(e*v+f*u),z+k*h) for e,f in ((p,-w),(q,-w),(q,w),(p,w))]
                           for g,h in ((1.,z0),(taper,z1))],tone)
            if autos.random() < .4:
                town.sparks.append((a+k*.5*s*u,c+k*.5*s*v,z+.08*k))

    # Trees along it, few on the side of the stadium. On the right a row closes the lawn.
    for x,d,u,v in bd._walk(ruhrschnellweg,1.25):
        for side,share in ((1.68,.7),(-1.68,.16 if -19. < x < 2. else .5)):
            a,c = x-side*v,d+side*u
            if autos.random() < share and c > beyond(a)+.4 and not in_gardens(a,c):
                town.tree(a,c,autos.uniform(.5,.85)*town.size(c))
    for i in range(12):
        x = 38.8+.8*i
        town.tree(x,beyond(x)+autos.uniform(.9,3.4),autos.uniform(.55,.95))
    town.fill(quarter,walls=('ecd9a8','dcb87e','f0e4c6','c98f62','d6a877','ddd8ca','b9785a'),
              roofs=('a85c3c','8f5038','bb7448','7c5145','74757a','98603f'),
              trees=('486a35','5d7c3b','3a5a31','728a45','50733a'),floors=(3,4,4),leafy=.44,lit=.42,glow=.6,lamps=0,
              slabs=(3,4,5,6),paving='a49a8b',apron=.5,
              where=lambda x,d: d > beyond(x)+.6 and not in_gardens(x,d))
    town.stats()

    def far(parts,name,u,top,d,a=0.,**look):
        x,z = town.lens.at(u,top,d)
        bd.put(parts,name,x,d,z,a,paint=True,**look)
    bd.hills('Lippe',[(-31,.3),(-20,.22),(-12,.32),(-5,.2),(1,.34),(6,.3),(10,.42),(15,.7),(20,1.),(25,.85),(31,1.)],
             d=150.,foot=.3665,haze=.52,detail=.6)
    bd.hills('Haarstrang',[(-31,.0),(3,.0),(6,.4),(9,.62),(12.5,.98),(16,1.12),(20,1.35),(25,1.2),(31,1.5)],
             d=142.,foot=.3672,haze=.4,detail=.6)
    bd.hills('Schwerter Wald',[(-31,.0),(1.5,.0),(4.5,.2),(7,.42),(9.5,.5),(12.5,.7),(16,.98),(20,.82),(24,1.05),(31,.7)],
             d=130.,foot=.3675,haze=.24,detail=.6)
    far(steel_egg(2.9),'Lanstroper Ei',2.35,.3675,126.,haze=.16)
    for u,h,a in ((.5,2.8,.4),(1.05,2.1,-.5)):
        far(bd.headframe(h,tone='5d5552'),'Zeche Gneisenau',u,.3675,124.,a,haze=.2)
    for u,h in ((-7.9,2.9),(-9.4,3.2)):
        far(bd.turbine(h,angle=.7*u),'Windrad',u,.3675,134.,haze=.26)


group('24  •  Nach Nordosten')
park_east()
north_east()
