"""Rotterdam • De Zwaan across the Maas, with a view of Wilhelminapier.

The long span runs on a skew to the river camera. The back stays, deck,
tram and anchor sit in one local coordinate system. At the foot of the
towers the quay changes direction, bringing the brick shipping offices
and passing river traffic forward into the composition.
"""
from math import atan2, radians, tau, hypot
from random import Random
from city_districts import District
from city_kit import city_bond, city_material
from country_homes import Frame, finish as finish_frames
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import aim_camera

distance,pitch,target = 243.21,8.414,5.952
aim_camera(xyz(0,-distance*cos(radians(pitch)),target+distance*sin(radians(pitch))),pitch,411.219)
sc['orbit_target'] = tuple(xyz(0,0,target))
summer = Random(1996)
uniform,choice = summer.uniform,summer.choice


def rotate(x,d,a,u,v):
    return x+u*cos(a)-v*sin(a), d+v*cos(a)+u*sin(a)


group('11  •  Nieuwe Maas')
for name,high,low,scale in [
        ('White enamel','fffafa','c8d6e5',(1.84,2.91,5.477)),
        ('Shadow steel','c8d6eb','647a95',(6.19,6.51,4.293)),
        ('Traffic','72655c','403846',(11.521,8.451,12.31)),
        ('Riverside concrete','cbb398','76685f',(4.436,3.719,3.18)),
        ('Brick walk','c28668','8e5d42',(4.716,6.671,1.31)),
        ('Bordeaux','a7483a','603020',(6.519,9.91,2.734)),
        ('Yellow brick','eeb574','b97243',(8.13,7.91,3.79)),
        ('Coping','fef4dc','cdbda1',(6.532,4.114,7.17))]:
    surface(name,high,.618,texture=(low,scale,.013))
surface('Galvanised','c1d1dc',.261,.584,('8196b6',(3.672,4.695,6.677),.008))
surface('Cables','fcfeff',.388,.181,glow=.419)
surface('Swan flood','e5f1ff',.396,.27,('bdcfe7',(2.21,3.31,4.1),.009),.193)
surface('Cab windows','4e7492',.253,.435,('182f40',(5.27,7.861,4.374),.007),.154)
surface('Yellow enamel','ffda32',.319,.217,('f58c03',(6.231,3.746,2.842),.008),.247)
surface('Green signal','35ffd1',.21,glow=3.4)
surface('Red beacon','ff4117',.19,glow=2.93)
white,steel,shadow,cable = 'White enamel','Galvanised','Shadow steel','Cables'
walk,concrete,asphalt = 'Brick walk','Riverside concrete','Traffic'
taxi,glass,bronze = 'Yellow enamel','Cab windows','20323d'
red,green = 'Red beacon','Green signal'


def river_level(x,d):
    warp = x+.336*sin(d*.622+x*.49)+.137*cos(.771*x-1.182*d)
    z = .019*cos(warp*.478+d*2.112)+.013*sin(warp*.861-d*1.593)
    z += .009*cos(warp*.74+d*6.539)+.004*sin(warp*1.374-11.83*d)
    return z


def wave(i,j):
    x,d = (i-269)*.221,-48.13+j*.166
    return xyz(x,d,river_level(x,d))


grid_mesh('Inlet',538,493,wave,'Fjord')

group('12  •  Erasmusbrug')
axis = .531
toe = -6.571,3.497
deck = 1.783


def crossing(x,y,z):
    return *rotate(*toe,axis,x,y),z


def span(b,name):
    return b.draw(name,*toe,0,axis)


# Rhomboid pier on a low fender. The legs sweep in, join and turn back on
# themselves. They form a single blade in the last 65 metres of the pylon.
pier = city_parts()
for x0,w,d,h in [(0,1.547,4.733,1.398),(7.171,1.829,4.491,1.312),
                 (13.929,1.416,4.686,1.324),(-28.41,1.642,4.464,1.332),
                 (-34.831,1.386,4.171,1.336)]:
    frieze(pier,x0,0,[(-.13,w*1.119,d*1.073),(.296,w*1.092,d*1.048),(.422,w,d)],concrete)
    frieze(pier,x0,0,[(.427,w,d),(.497,w-.115,d-.115)],'stone')
    for u in [-1,1]:
        frieze(pier,x0,u*1.467,[(.48,w*.39,.76),(h,w*.291,.537)],shadow)
        pier.block(x0,u*1.467,h,.739,.786,.142,steel)
    pier.block(x0,0,1.48,.633,3.373,.263,shadow)
    if x0!=0:
        for u in [-1,1]:
            pier.vertical(x0,2.071*u,.488,1.009,.052,'iron',n=5)
            pier.vertical(x0,2.071*u,1.,1.098,.064,green if x0<2 else red,n=6)
span(pier,'Maaspijlers')

swan = city_parts()
profile = [(.392,-.18,1.986,.646,.523),(.683,-.148,1.984,.623,.497),
           (2.42,.654,1.905,.663,.476),(6.647,2.153,.522,.775,.539),
           (7.314,2.223,.262,.778,.537)]


def facet(p):
    z,x,d,w,l = p
    return [(x+u*w,d+v*l,z) for u,v in
            [(-.5,-.284),(-.224,-.5),(.5,-.5),(.5,.5),(-.224,.5),(-.5,.284)]]


for u in [-1,1]:
    rings(swan,[facet((z,x,y*u,w,d)) for z,x,y,w,d in profile],'Swan flood')
    swan.tube((-.172,2.304*u,.418),(.547,2.159*u,2.456),.074,shadow,.044,6)
upper = [(7.305,2.224,0,.778,1.059),(7.619,2.23,0,.941,.943),
         (8.416,2.188,0,1.127,.774),(12.844,1.421,0,.839,.591),
         (13.493,1.276,0,.742,.538),(13.576,1.276,0,.697,.51)]
rings(swan,[facet(point) for point in upper],'Swan flood')
for u in [-1,1]:
    for a,b in zip(upper,upper[1:]):
        swan.tube((a[1]+.45*a[3],a[4]*.503*u,a[0]),
                  (b[1]+.45*b[3],b[4]*.503*u,b[0]),.035,shadow,.021,5)
    swan.vertical(1.239,.155*u,13.567,13.634,.046,red,n=6)
swan.vertical(1.339,0,13.55,13.846,.024,steel,n=6)
span(swan,'De Zwaan • pylonen')

# Two planes of sixteen fan cables and four return cables on each side.
def anchorage(z,side,back=False):
    """Seat the anchor just inside the flat of the tapered blade."""
    for lower,higher in zip(upper,upper[1:]):
        if lower[0]<=z<=higher[0]:
            t = (z-lower[0])/(higher[0]-lower[0])
            _,x,_,w,d = [(1-t)*a+t*b for a,b in zip(lower,higher)]
            return x+(.5*w-.024)*(1 if back else -1),.243*d*side,z
    raise ValueError('Anchor outside the pylon')


def ferrule(start,end,t,r,m):
    # Follow the cable in all three axes as the angle of the fan changes.
    tip = tuple((1-t)*a+t*b for a,b in zip(start,end))
    stay.tube(start,tip,r,m,.71*r,6)


stay = city_parts()
for u in [-1,1]:
    for j in range(16):
        t = j/15
        y0 = 1.594*u
        x0 = -2.661-t*25.317
        start = x0,y0,deck-.021
        end = anchorage(7.914+5.061*t,u)
        stay.tube(start,end,.027,cable,n=6)
        ferrule(start,end,.054,.061,steel)
        ferrule(end,start,.018,.042,steel)
        stay.block(x0,y0,deck+.022,.211,.152,.204,shadow)
    for j in range(4):
        v = j/3
        x1 = 7.65-.717*v
        y = 1.697*u
        start = x1,y,deck
        end = anchorage(13.208-1.069*v,u,True)
        stay.tube(start,end,.061,steel,n=7)
        ferrule(start,end,.104,.112,white)
        ferrule(end,start,.035,.094,steel)
        stay.block(x1,y,deck+.119,.291,.264,.241,white)
span(stay,'Veertig tuien')

# The centre strip is reserved for the tram. A dash of blue on the road
# separates the steel gutter from the two lines of cycle traffic.
lane = city_parts()
length,mid = 62.991,-8.503
lane.block(mid,0,deck-.146,length,3.546,.268,white)
lane.block(mid,0,deck-.302,length,2.813,.114,shadow)
lane.block(mid,0,deck-.012,length,3.013,.048,asphalt)
for u in [-1,1]:
    for y in (.167,.326):
        lane.block(mid,y*u,deck+.017,length,.029,.017,steel)
    for y in (.45,.79,1.141):
        lane.block(mid,y*u,deck+.017,length,.028,.019,'joinery')
    lane.block(mid,1.347*u,deck+.024,length,.319,.047,walk)
    lane.block(mid,1.532*u,deck+.053,length,.079,.113,white)
    lane.block(mid,1.73*u,deck+.17,length,.031,.041,steel)
    lane.block(mid,1.769*u,deck-.108,length,.032,.047,'honey')
    for i in range(125):
        lane.vertical(-39.78+i*.504,1.717*u,deck-.019,deck+.188,.018,steel,n=4)
for i in range(19):
    x = -39.16+3.376*i
    lane.vertical(x,0,deck,deck+.971,.031,steel,.018,5)
    lane.block(x,0,deck+.726,.032,.768,.031,white)
    for u in [-1,1]:
        lane.vertical(x,.2465*u,deck+.737,deck+.762,.012,bronze,n=4)
        lane.tube((x,0,deck+.693),(x,.721*u,deck+1.16),.024,steel,.019,5)
        lane.block(x,u*.721,deck+1.143,.091,.208,.046,'opal')
    for k in range(4):
        lane.block(x+.842*k,-1.817,deck-.112,.094,.041,.058,'opal')
for u in [-1,1]:
    lane.block(mid,.2465*u,deck+.757,length,.015,.014,bronze)
span(lane,'Trambaan')
for u in [-1,1]:
    for x in range(-25,23,4):
        lamp('Overloop',xyz(*crossing(x,.716*u,deck+1.109)),1.34,.411,'ffdbaf',
             xyz(*crossing(x+.367,.891*u,deck)))
for x in [-26.823,-16.143,-11.343,-3.824,-1.36,4.294,6.432,9.128,11.834,15.931]:
    y = choice([-1,1])*choice([.627,.934])
    saloon('De oversteek',*crossing(x,y,deck+.009),.541,axis+(0 if y<0 else pi),
           choice(['234870','a93825','edf0ea','78959f','492d27']))
for x,d,z,dx,dy,dz,power in [
        (1.632,-2.687,.76,.961,-1.941,3.31,8.711),
        (1.964,2.539,.789,.967,1.789,3.6,7.716),
        (2.823,-1.077,6.628,1.734,-.311,11.231,18.33),
        (1.528,.823,6.69,1.784,.177,10.716,21.082)]:
    lamp('Lichtboog',xyz(*crossing(x,d,z)),power,1.373,'cce1ff',xyz(*crossing(dx,dy,dz)))


group('13  •  De Rotterdam')
for name,high,low,glow in [
        ('Aqua','6389a2','365367',.081),('Morgen','98bad2','4b7298',.093),
        ('Keerlicht','d5b696','7c8496',.134),('Langs de Maas','4c7187','314455',.072),
        ('Westerlicht','aabfc9','6187ac',.121),('Haven','517096','476384',.062),
        ('Kantoor','e8d6bc','b8a487',.982),('Lux','fdd888','ae5c41',1.977)]:
    surface(name,high,.219,.549,(low,(2.627,2.915,4.39),.002),glow)
neon = ['Kantoor','Lux']
office = ['Aqua','Morgen','Aqua','Langs de Maas','Morgen','Keerlicht','Aqua']


def glass_wall(b,w,d,low,high,floors,cols,*,back=False,strip=False,shade=None):
    """Panelled planes on two faces with recessed mullions and balcony ends."""
    b.block(0,0,(low+high)*.5,w,d,high-low,shade or 'Aqua')
    step = (high-low)/floors
    for side in range(4 if back else 2):
        span = d if side%2 else w
        bevel = (w if side%2 else d)*.5
        number = max(3,round(span/w*cols))

        def at(offset,z,depth):
            return [(offset,-bevel-depth,z),(-bevel-depth,-offset,z),
                    (-offset,bevel+depth,z),(bevel+depth,offset,z)][side]

        # Adjoining rooms on the same floor stay lit in small groups.
        tenancies=Random(501+round(w*708+d*273+low*71)+side)
        for i in range(floors):
            h = low+i*step
            rowlights={}
            if tenancies.random()<.66:
                for _ in range(1+int(tenancies.random()<.32)):
                    start=tenancies.randrange(number)
                    glow=tenancies.choice(('Kantoor','Kantoor','Lux','Keerlicht'))
                    for k in range(start,start+tenancies.randint(1,4)):
                        rowlights[k]=glow
            if i%6==0:
                luminous = summer.randint(0,number-1)
            if i==0:
                # The long reflections continue across adjacent bays.
                glazing = []
                for k in range(number):
                    if k%4==0:
                        pane = choice(['Morgen','Westerlicht','Morgen'] if side%2==0
                                      else ['Aqua','Haven','Aqua','Langs de Maas'])
                    glazing.append(pane if summer.random()<.937 else choice(['Aqua','Morgen']))
            for j in range(number):
                x = span*(j/number-.5)
                # Run the glazing into the reveals. Even a narrow gap
                # above the sill exposes the unlit core at a grazing angle.
                left,right = x+.001,x+span/number-.001
                bottom,top = h+.006,h+step-.006
                bright = (abs(j-luminous)<=1 and .42<summer.random()<.566) or summer.random()<.009
                m = choice(neon) if bright else glazing[j]
                if not bright and summer.random()<.056:
                    m = choice(office)
                if shade and not bright and (shade=='Langs de Maas' or (side%2==0 and i%13<7)):
                    m = shade
                m=rowlights.get(j,m)
                b.add([at(left,bottom,.018),at(right,bottom,.018),
                       at(right,top,.018),at(left,top,.018)],[(0,1,2,3)],m)
        for j in range(number+1):
            x = span*(.5-j/number)
            m = steel if side%2 else white
            b.add([at(x-.013,low,.031),at(x+.013,low,.031),
                   at(x+.013,high,.031),at(x-.013,high,.031)],[(0,1,2,3)],m)
    for i in range(floors+1):
        h = low+i*step
        edge = .094 if strip or i==0 else .057
        b.block(0,0,h,w+edge,d+edge,.037 if strip or i==0 else .024,shadow if strip else steel)
    if strip:
        # The projecting aluminium fins cap the joints between windows.
        # A fin through the centre of a pane bakes its glass almost black.
        for j in range(cols+1):
            x = (j/cols-.5)*w
            b.block(x,-.5*d-.052,(low+high)*.5,.041,.095,high-low,shadow)


# Six-storey podium, lift cores and three doubly offset stacks on the
# Wilhelminakade. The corners overhang the recessed intermediate levels.
cluster = (3.937,17.989)
alignment = -.314
base = city_parts()
for i in range(3):
    base.block(0,-.183,.661+.051*i,9.831-.18*i,4.658-.14*i,.061,concrete)
glass_wall(base,9.267,3.681,.786,2.274,6,31,back=True,shade='Langs de Maas')
for u in range(-15,16,2):
    base.block(u*.289,-1.94,1.543,.147,.402,1.52,shadow)
base.block(0,-1.986,2.249,9.46,.584,.146,steel)
base.block(0,0,2.299,9.41,3.822,.127,shadow)
base.draw('De Rotterdam • plint',*cluster,0,alignment)
for i,(x,d,w,dx,dy,top) in enumerate([
        (-3.332,.052,2.46,-.414,-.439,11.083),
        (-.342,.132,3.127,-.293,.288,11.517),
        (3.046,-.373,2.959,.554,-.264,11.364)]):
    for stage in [0,1]:
        b = city_parts()
        first,high = (6.519,top) if stage else (2.318,6.367)
        glass_wall(b,w,2.351,first,high,19 if stage else 16,round(w/.216),
                   back=True,strip=i==0,shade='Morgen' if stage else 'Aqua')
        b.block(0,0,first-.121,w*.79,1.928,.289,'Langs de Maas')
        b.block(0,0,high+.034,w+.074,2.418,.069,steel)
        if stage:
            b.block(dx,0,high+.139,w*.574,1.496,.157,'zinc')
            for j in [-1,1]:
                b.vertical(j*w*.389,.97,high+.063,high+.261,.016,steel,n=4)
                b.vertical(j*w*.389,.97,high+.259,high+.294,.034,red,n=5)
            for k in range(3):
                b.block((k-1)*.434+dx,.349,high+.253,.317,.301,.167,shadow)
        b.draw('De Rotterdam • torens',*rotate(*cluster,alignment,x+dx*stage,d+dy*stage),0,alignment)

# Keep a low receiving pier under the bridge, extending right to the lift
# span. The cut-back on its left leaves a band of water below the deck.
group('14  •  Wilhelminapier')
quay_level = .639
corners = [(-46.123,17.91),(-14.758,18.922),(-8.434,22.12),(-4.823,17.114),
           (4.351,13.911),(4.017,9.852),(2.949,9.246),
           (1.922,2.107),(1.081,-2.032),(2.772,-3.817),
           (18.839,-6.189),(30.328,-3.663),(63.611,2.114),
           (68.45,41.137),(-74.928,41.137),(-61.928,17.912)]
dock = city_parts()
rings(dock,[[(x,y,z) for x,y in corners] for z in (-.627,quay_level)],concrete,caps=False)
top = city_parts()
top.add([(x,y,quay_level) for x,y in corners],[tuple(range(len(corners)))],concrete)
top.draw('Road bed',0,0,0)
dock.draw('Kop van Zuid',0,0,0)


def kerb_joint(corner):
    """Cut the stone coping to meet on the bisector of every bend."""
    if corner in (0,12):
        return 0.
    x,y=corners[corner]
    u,v=corners[corner-1]
    X,Y=corners[corner+1]
    half=(atan2(Y-y,X-x)-atan2(y-v,x-u))*.5
    return sin(half)/cos(half)


for segment,(a,b) in enumerate(zip(corners[:12],corners[1:])):
    w = hypot(b[0]-a[0],b[1]-a[1])
    n = max(2,round(w/.721))
    angle = atan2(b[1]-a[1],b[0]-a[0])
    curb = city_parts()
    start,end=kerb_joint(segment),kerb_joint(segment+1)
    outline=[(-.0725*start,-.0725),(w+.0725*end,-.0725),
             (w-.6445*end,.6445),(.6445*start,.6445)]
    rings(curb,[[(x,y,z) for x,y in outline] for z in (.585,.671)],'Coping')
    curb.block(w*.5,-.037,.121,w+.031,.119,.176,bronze)
    for i in range(n):
        u = (i+.5)*w/n
        curb.block(u,-.073,.553,w/n-.016,.178,.143,choice(['stone','linen','Coping']))
        if i%3==1:
            curb.vertical(u,.057,.671,.807,.036,bronze,n=6)
            curb.vertical(u,.057,.806,.843,.067,bronze,n=6)
            curb.block(u,-.188,.289,.114,.099,.511,'timber')
    curb.draw('Maaskade',*a,0,angle)
for u in [-1,1]:
    approach = city_parts()
    approach.block(19.627,u*1.537,1.086,7.651,.32,1.121,concrete)
    approach.draw('Oprit',*toe,0,axis)
crossroad = city_parts()
crossroad.block(19.451,0,1.101,7.152,2.892,.973,'stone')
crossroad.draw('Landhoofd',*toe,0,axis)


group('15  •  Hotel New York')
hotel = 8.375,.324
facade = .226
brick,yellow,tufa = 'Bordeaux','Yellow brick','Coping'
patina,seam,sign = 'copper','6faa9b','fddf83'
windows = ['honey','smoke','Cab windows','cool','Kantoor','curtain','amber','Aqua']
entry = city_parts()
entry.block(0,0,1.446,7.741,3.814,2.893,'brick')
entry.block(0,0,.178,7.837,3.919,.356,concrete)
for k in range(2):
    entry.block(0,0,2.847+.084*k,7.92+k*.087,3.871+k*.089,.067,tufa)
entry.block(0,0,2.992,7.788,3.823,.076,'zinc')
for z in [.966,1.697,2.363]:
    entry.block(0,0,z,7.792,3.868,.076,tufa if z==.966 else yellow)
for u in [-1,1]:
    for i in range(3):
        entry.block((2.379+.692*i)*u,.776,3.144,.381,.707,.294,brick)
        entry.block((2.379+.692*i)*u,.776,3.306,.442,.752,.071,tufa)
        entry.vertical((2.379+.692*i)*u,.798,3.306,3.537,.073,'iron',n=6)
    entry.block(u*2.441,-1.969,1.541,.971,.573,3.086,brick)
    entry.block(u*2.441,-1.992,2.949,1.14,.694,.114,tufa)
    for j in range(4):
        entry.block(u*2.441,-1.984,.343+j*.662,1.066,.636,.066,yellow)
    for v in [-1,1]:
        entry.block(2.441*u+.458*v,-2.287,1.552,.116,.123,2.948,brick)
        entry.block(2.441*u+.458*v,-2.273,3.044,.142,.159,.146,tufa)

# The HAL sign is a small brass relief on the brick lintel. Five-row
# letters stay readable when the hotel moves right up into view.
letters = dict(H='55755',O='25552',L='44447',A='25755',N='57775',D='65556',
               M='57755',E='74647',R='65655',I='72227',K='55655',J='11152')
legend = 'HOLLAND-AMERIKA LIJN'
for j,ch in enumerate(legend):
    code = letters.get(ch,'00200' if ch=='-' else '00000')
    x = (j-len(legend)/2+.5)*.174
    for h,row in enumerate(code):
        for dx in range(3):
            if int(row) & (4>>dx):
                u,z = x+.039*(dx-1),2.957-.037*h
                entry.add([(u-.019,-2.012,z-.018),(u+.019,-2.012,z-.018),
                           (u+.019,-2.012,z+.018),(u-.019,-2.012,z+.018)],[(0,1,2,3)],sign)
entry.block(0,-1.949,2.88,3.839,.101,.258,'4b3529')


def hotel_face(b,u,y,z,w,h,arched,mat):
    if arched:
        arch(b,u,y-.019,z,w,h,.179,mat,6)
        archivolt(b,u,y-.041,z+h-.179,w*.5,.179,.034,.049,yellow,6)
    else:
        b.block(u,y-.015,z+h*.5,w,.041,h,mat)
    b.block(u,y-.023,z-.032,w+.091,.088,.041,tufa)
    b.block(u,y-.042,z+.691*h,w,.02,.018,'linen')
    b.block(u,y-.044,z+.467*h,.026,.019,.897*h,bronze)


for i in range(-11,12):
    x = i*.335
    column = 6<=abs(i)<=8
    y = -2.278 if column else -1.913
    for j in range(4):
        z = [.228,1.064,1.787,2.442][j]
        if j==3 and abs(i)<6:
            continue
        hotel_face(entry,x,y,z,.211 if column else .213,[.638,.496,.427,.303][j],
                   j==0,choice(windows))
    q = x+.17
    if q<=3.82 and not column:
        entry.block(q,y-.034,1.451,.046,.088,2.411,brick)
for u in [-1,1]:
    for j in range(4):
        for i in range(10):
            v = (i-4.5)*.374
            z = [.589,1.343,2.034,2.605][j]
            entry.block(3.888*u,v,z,.058,.221,.478 if j<3 else .31,choice(windows))
            entry.block(3.919*u,v,z-.252,.073,.297,.042,tufa)
            entry.block(3.932*u,v,z,.031,.022,.431 if j<3 else .301,bronze)
for i in range(-3,4):
    entry.block(i*.451,-2.071,.974,.422,.481,.074,patina)
    entry.block(i*.451,-2.283,.916,.411,.046,.072,seam)
    if i%2:
        entry.vertical(i*.451,-2.234,.015,.979,.031,bronze,n=5)
for u in [-1,1]:
    for k in range(9):
        x = 3.381*u+(k-4)*.093
        m = 'ca3d31' if k%2 else tufa
        entry.add([(x-.051,-2.518,.653),(x+.051,-2.518,.653),
                   (x+.051,-1.909,.943),(x-.051,-1.909,.943)],[(0,1,2,3)],m)
        entry.block(x,-2.507,.618,.098,.034,.097,m)
entry.draw('Koninginnenhoofd',*hotel,quay_level,facade)

# Clock faces, copper ribs and weather vanes over the flanking turrets.
for u in [-1,1]:
    x,d = rotate(*hotel,facade,u*2.441,-1.704)
    tower = city_parts()
    lathe(tower,0,0,[(2.924,.472),(3.108,.563),(3.663,.508)],brick,8,pi/8)
    lathe(tower,0,0,[(3.571,.531),(3.66,.604),(3.723,.551)],patina,12,pi/12)
    for i in range(8):
        a = i*pi/4
        for r,radius,m in [(.472,.163,'bronze'),(.496,.129,'honey')]:
            tower.tube((.386*sin(a),-.386*cos(a),3.322),
                       (r*sin(a),-r*cos(a),3.322),radius,m,n=10)
        q = a+pi/8
        tower.vertical(.529*sin(q),.529*cos(q),3.068,3.636,.049,tufa,n=5)
    head = [(3.703,.526),(3.785,.513),(3.991,.469),(4.187,.349),
            (4.291,.237),(4.326,.161),(4.433,.111)]
    lathe(tower,0,0,head,patina,12)
    for i in range(12):
        a = i*pi/6
        for (z,r),(h,s) in zip(head,head[1:]):
            tower.tube((r*cos(a),r*sin(a),z),(s*cos(a),s*sin(a),h),.021,seam,n=4)
    tower.vertical(0,0,4.342,4.911,.034,sign,.016,n=6)
    tower.vertical(0,0,4.479,4.627,.105,sign,.031,n=7)
    tower.tube((-.149,0,4.828),(.151,0,4.828),.032,sign,.014,5)
    tower.draw('Hotel New York • koepel',x,d,quay_level,facade)
    lamp('Koninginnenhoofd',xyz(x,d-1.081,quay_level+1.181),9.25,.669,'ffce93',
         xyz(x,d,quay_level+2.474))
    lamp('Avondlicht',xyz(x,d-.871,quay_level+3.329),4.51,.39,'ffdea2',
         xyz(x,d,quay_level+4.187))
pole = city_parts()
pole.vertical(0,0,2.958,4.753,.021,white,.012,n=5)
pole.draw('Vlaggenmast',*hotel,quay_level)
tricolour('Rood wit blauw',*hotel,quay_level+4.694,.923,('bf3229','f6f5eb','205092'),facade+.141)

group('16  •  Watertaxi')
surface('Maas foam','deedf1',.39,glow=.17)
surface('Maas spray','9ebec7',.42)


def wake(x,d,a,length,beam,seed):
    """Follow the chine, then spread into a V and a foaming propeller wash."""
    r=Random(seed)
    foam=Frame('Maas • hekgolf')
    for s in (-1,1):
        for i in range(98):
            t=(i+r.uniform(.17,.83))/98
            u=length*(.439-1.419*t)
            radius=beam*(.127+.419*min(1.,5*t)+.449*t+.571*t*t)
            v=radius*s*r.uniform(.861,1.263)
            if t>.66 and i%3:
                v*=r.uniform(.018,.373)
            px,pd=rotate(x,d,a,u,v)
            h=river_level(px,pd)
            fleck=foam.child(px,pd,h+.008,a*180/pi)
            fleck.lump(0,0,0,r.uniform(.041,.127)*(1.-.34*t),r.uniform(.016,.054),
                       .023,r.choice(('Maas foam','Maas spray','Maas spray')),r,n=5,bands=2)


def launch(x,d,a,L,paint):
    b = city_parts()
    def hull(h,w,l):
        return [(L*l*i,L*w*j,h*L) for i,j in
                [(-.488,-.126),(.103,-.134),(.329,-.106),(.524,0),
                 (.329,.106),(.103,.134),(-.488,.126)]]
    rings(b,[hull(-.037,.759,.941),hull(.067,1.,1.),hull(.084,1.,1.)],bronze)
    rings(b,[hull(.082,1.,1.),hull(.093,1.029,1.),hull(.108,.987,.986)],paint)
    b.block(-.057*L,0,.118*L,.783*L,.244*L,.061*L,paint)
    frieze(b,-.068*L,0,[(.138*L,.711*L,.234*L),(.253*L,.566*L,.213*L)],glass)
    for s in [-1,1]:
        for i in range(5):
            u = -.393+i*.163
            b.tube((L*u,L*s*.119,.142*L),(L*u*.845,L*s*.112,.259*L),.0066*L,paint,n=5)
        for i in range(3):
            b.block(L*(-.267+.17*i),L*s*.115,.181*L,.124*L,.012*L,.067*L,
                    choice(['curtain','honey','Aqua']))
        b.tube((.354*L,s*.09*L,.142*L),(.466*L,0,.159*L),L*.006,white,n=5)
    b.block(-.069*L,0,.258*L,.634*L,.251*L,.032*L,paint)
    b.block(-.061*L,0,.291*L,.264*L,.138*L,.049*L,paint)
    b.block(-.067*L,0,.318*L,.126*L,.031*L,.018*L,bronze)
    b.vertical(-.116*L,0,.293*L,.357*L,.009*L,white,n=4)
    b.vertical(-.116*L,0,.353*L,.374*L,.012*L,'opal',n=6)
    for s in (-1,1):
        b.block(-.071*L,.136*L*s,.084*L,.612*L,.013*L,.017*L,bronze)
        b.block(.218*L,.101*L*s,.258*L,.043*L,.031*L,.026*L,red if s>0 else green)
    b.draw('Watertaxi',x,d,0,a)
    if d<0 and L>2.5:
        wake(x,d,a,L,L*.262,409)


launch(-1.417,-3.217,-.44,2.652,taxi)
launch(19.493,-13.069,2.418,2.724,taxi)


def binnenvaart(x,d,a):
    """A low Rhine freighter with corrugated containers and a raised wheelhouse aft."""
    f=Frame('Binnenvaart • dek',x,d,0,a*180/pi)
    b=city_parts()
    def hull(w,z):
        return [(u,w*v,z) for u,v in ((-3.93,-.61),(-3.643,-.934),(-3.227,-1.),
                 (2.987,-1.),(3.544,-.792),(3.96,-.258),(3.96,.258),(3.544,.792),
                 (2.987,1.),(-3.227,1.),(-3.643,.934),(-3.93,.61))]
    rings(b,[hull(.501,-.137),hull(.55,.127)],'923826')
    rings(b,[hull(.55,.119),hull(.572,.34)],bronze)
    rings(b,[hull(.581,.339),hull(.578,.376)],white)
    b.draw('Binnenvaart • romp',x,d,0,a)
    f.box(.41,0,.412,5.88,1.077,.093,bronze)
    colours=('ad392d','426f82','ddb052','9c3a23','354763','508a89','b7653c')
    for i in range(7):
        u=-2.021+.813*i
        for j in (-1,0,1):
            v=.334*j
            for k in range(2 if (i in (0,1,4,5) or (i==2 and j)) else 1):
                h=.625+.341*k
                m=colours[(6*i+j+k*2)%len(colours)]
                f.box(u,v,h,.797,.324,.337,m)
                for s in (-1,1):
                    f.box(u+.401*s,v,h,.012,.289,.283,m)
                if j==1:
                    for rib in range(12):
                        f.box(u+.061*(rib-5.5),v+.165,h,.022,.023,.275,m)
                    f.box(u+.236,v+.182,h+.061,.125,.014,.069,'e1cfb6')
    f.box(-3.107,0,.481,1.111,.901,.223,white)
    f.box(-3.091,0,.638,.933,.836,.141,'255876')
    f.box(-3.097,0,.718,1.056,.911,.083,white)
    f.box(-3.158,0,.823,.384,.503,.312,shadow)
    f.box(-3.163,0,1.037,.611,.737,.241,glass)
    f.box(-3.163,0,1.178,.693,.834,.064,white)
    for s in (-1,1):
        for j in range(4):
            f.box(-3.163+.196*(j-1.5),s*.377,1.037,.028,.021,.241,white)
        f.box(-3.151,s*.383,1.049,.141,.017,.186,city_material('honey'))
        f.box(-2.853,s*.391,1.19,.063,.052,.048,red if s>0 else green)
        f.line([(3.02,s*.511,.511),(3.426,s*.461,.511),(3.824,s*.191,.511)],.017,white,n=5)
        for u,v in ((3.022,.511),(3.426,.461),(3.824,.191)):
            f.tube((u,s*v,.365),(u,s*v,.518),.014,white,n=4)
        for j in range(8):
            u=-3.267+.874*j
            f.tube((u,.574*s,.166),(u+.071,.574*s,.416),.064,'1c2526',n=8)
    f.tube((-3.164,0,1.19),(-3.164,0,1.557),.018,steel)
    f.box(-3.164,0,1.51,.231,.037,.037,white)
    f.lump(-3.164,0,1.584,.037,.036,.039,city_material('opal'))
    f.box(3.641,0,.47,.271,.261,.19,bronze)
    f.box(3.643,0,.589,.277,.092,.064,city_material('opal'))
    f.light('Deklicht',(3.521,.089,.711),1.771,.131,'ffd28b')
    for i in (-1.744,.331,2.383):
        f.box(i,.59,.386,.097,.071,.049,city_material('opal'))
        f.light('Laadruim',(i,.824,.53),.82,.119,'ffc378',(i,.473,.731))
    f.light('Stuurhuis',(-3.153,.484,1.146),.753,.143,'ffbe64')
    wake(x,d,a,7.91,1.137,1996)


binnenvaart(5.31,-9.481,pi+.059)


# The southern approach descends towards the street on a fill. The north
# shore curves away from the camera at the opposite end of the bridge.
group('17  •  Over de Maas')


def causeway(u,v):
    top = quay_level+.021
    run = city_parts()
    rings(run,[[(x,y,z) for y,z in [(-1.777,.382),(1.777,.382),
                                   (1.777,h),(-1.777,h)]]
               for x,h in sorted([(u,deck+.01),(v,top-.002)])],concrete)
    for y,l,h,m in [(0,3.476,0,asphalt),(.326,.029,.013,steel),(.167,.029,.013,steel),
                    (.45,.028,.011,tufa),(.79,.028,.011,tufa),(1.141,.028,.011,tufa),
                    (1.347,.319,.035,walk),(1.532,.079,.079,white)]:
        for sign in ([-1,1] if y else [1]):
            k = sign*y
            run.add([(u,k-l*.5,deck+.012+h),(v,k-l*.5,top+h),(v,k+l*.5,top+h),
                     (u,k+l*.5,deck+.012+h)],[(0,1,2,3)] if v>u else [(3,2,1,0)],m)
    for i in range(21):
        for sign in [-1,1]:
            run.vertical(u+(v-u)*i/20,1.693*sign,.629,deck+.21+(top-deck)*i/20,.024,steel,n=4)
    for sign in [-1,1]:
        run.tube((u,1.693*sign,deck+.21),(v,1.693*sign,top+.21),.029,steel,n=5)
    span(run,'Doorsteek')


causeway(22.986,35.883)
causeway(-39.983,-49.982)
tram = city_parts()
blue = '23649d'
for i in range(-2,3):
    x = i*.798
    for u in [-1,1]:
        # Bogies sit on the two rails. The underframe clears the tarmac.
        tram.block(x+u*.183,0,.089,.153,.196,.064,bronze)
        for side in (-1,1):
            tram.tube((x+u*.183,side*.064,.051),(x+u*.183,side*.095,.051),
                      .049,bronze,n=8)
        y = u*.141
        for j in [-1,0,1]:
            tram.block(x+.228*j,y,.279,.187,.014,.158,choice(['honey',glass,glass,'amber']))
        tram.block(x-.313,y,.224,.109,.024,.279,blue)
        tram.block(x+.093,y,.169,.507,.036,.041,blue)
    tram.block(x,0,.211,.787,.286,.249,white)
    tram.block(x,0,.279,.791,.287,.148,glass)
    tram.block(x,0,.383,.779,.311,.078,white)
    tram.block(x,0,.433,.518,.198,.051,shadow)
for u in [-1,1]:
    x = 1.994*u
    tram.block(x,0,.263,.129,.286,.291,white)
    tram.block(x+u*.071,0,.277,.033,.285,.188,bronze)
    tram.block(x+u*.092,0,.337,.026,.141,.039,'Lux')
    for v in [-1,1]:
        tram.block(x+u*.079,.092*v,.158,.017,.06,.033,'opal')
    tram.tube((.824*u,0,.431),(1.024*u,0,.614),.016,bronze,n=4)
    tram.tube((1.024*u,0,.614),(.816*u,0,.717),.016,bronze,n=4)
    tram.block(.816*u,0,.722,.047,.209,.015,bronze)
tram.draw('Lijn 25',*crossing(-6.568,-.2465,deck+.0235),axis)


group('18  •  Noordereiland en de havens')
terrace = [brick,'brick','943f2c','b06446','dfa570','b77048','b8a698',
           '7d5b4b','733b2b',yellow,'969a9e','dbac82']
zincs = ['505a72','6e727a','657784','8d604e','b15139','zinc']


def skyline(label,x,d,base,w,t,h,stacks,angle,haze,style,offset=0):
    """Slim strips of glass sit between spandrels. In the far skyline only
    a handful of opening lights need separate faces."""
    block = city_parts()
    s = h/stacks
    sky = District(label,1142+int(x*14),haze)
    trim,pane = style
    block.block(0,0,h*.5,w,t,h,pane)
    block.block(.043*w,.062*t,h+s*.405,w*.684,t*.681,s*.79,trim)
    for i in range(stacks+1):
        z = s*i
        thick = (.272 if offset==0 else .439)*s
        if not offset or i%offset==0 or i==stacks:
            block.block(0,0,z,w+.066,t+.066,thick,trim)
        if i==stacks:
            break
        if summer.random()<.826:
            col = summer.randint(-4,3)/10
            width = uniform(.076,.169)*w
            m = choice(['Kantoor','Keerlicht','Morgen','Langs de Maas','Lux'])
            block.add([(col*w+dx*width,-t*.5-.014,z+s*dz)
                       for dx,dz in [(0,.252),(1,.252),(1,.82),(0,.82)]],[(0,1,2,3)],m)
    for i in range(-5,6):
        if i%2==1 or i in [-4,4] or offset:
            block.block(i*w*.1,0,h*.5,.037 if offset!=3 else .076,t+.087,h,trim)
    for u in [-1,1]:
        block.vertical(.377*w*u,t*.39,h,h+.311,.031,steel,n=4)
        block.vertical(.377*w*u,t*.39,h+.308,h+.363,.04,red,n=4)
    sky.finish(block,x,d,base,angle)


# Keep the tower footprints clear. Fit the low offices between them,
# accounting for the projection of each rotated corner onto the street.
offices = []
for i,(d,fade) in enumerate([(57.291,.53),(50.633,.374),(39.714,.263),(32.334,.151)]):
    row = District(f'Rotterdam Zuid • kade {i+1}',408+i,fade)
    x = -58.+i*1.562
    while x<56:
        w = uniform(2.817,6.86)
        floors = summer.randint(4,9)
        top = floors*uniform(.334,.556)
        if not i:
            top *= 1.184
        if abs(x+4)<17:
            top *= .832
        rot = uniform(-.121,.103)
        v = d+uniform(-.443,.463)
        depth = uniform(3.127,4.866)
        width = (w-depth*abs(sin(rot))-.057)/cos(rot)
        offices.append((row,x,v,w,width,depth,top,min(6,floors),
                        choice(terrace),choice(zincs),rot,summer.randint(3,7)))
        x += w+.086
towers = []
for i,(x,d,w,t,z,stories) in enumerate([
        (-52.,55.,4.,6.,11.,17),(-43.,38.,7.,5.,6.32,14),(-35.,47.,4.,4.,8.16,20),
        (-27.,34.,4.,3.,7.136,18),(-23.,56.,3.,3.,8.216,17),(-17.,73.,3.,4.,8.07,19),
        (-11.73,31.,3.64,3.018,6.481,15),(-7.824,63.,3.42,2.872,7.547,21),
        (-5.17,36.,3.27,4.212,7.82,20),(-1.131,45.,2.745,2.872,6.95,16),
        (8.71,47.,5.21,3.754,7.929,20),(12.639,35.428,3.727,4.196,8.839,21),
        (26.528,48.,4.517,3.516,10.78,20),(32.,64.,6.,4.,7.429,13),(43.,31.2,6.,5.,8.219,16)]):
    style = choice([(steel,'Langs de Maas'),('b0b5b1','Aqua'),(brick,'Aqua'),('e0ceb9','Haven'),
                    ('d3d6df','Morgen'),('7595a4','Haven')])
    if -18.8<x<12.74:
        z *= .779 if x< -9.96 else .592
        d = min(d,47.)
        stories = round(.728*stories)
    a = uniform(-.463,.441)
    skyline('Zuid • kantoren',x,d,.589,w,t,z,stories,a,d*.0057+.055,style,i%4)
    right = .5*(w*cos(a)+t*abs(sin(a)))+.17
    far = .5*(t*cos(a)+w*abs(sin(a)))+.17
    towers.append((x-right,x+right,d-far,d+far))
for row,x,d,lot,w,t,h,levels,wall,roof,a,bays in offices:
    reach = .5*(t*cos(a)+w*abs(sin(a)))
    if any(x<right and x+lot>left and d-reach<far and d+reach>near
           for left,right,near,far in towers):
        continue
    row.house(x+lot*.5,d,.573,w,t,h,levels,wall,roof,a,style='flat',bays=bays,chimneys=0)

# Low brick apartments across the channel and the port elevators.
island = District('Noordereiland',341,.118)
for i in range(31):
    w = 1.625
    x = -.94-i*w
    h = uniform(1.873,3.492)
    # A small inset in the terrace leaves a forecourt at the bridge.
    line = 25.795 if i in (2,3,4) else 24.618
    island.house(x,line+uniform(-.238,.842),.621,w-.151,3.17,h,round(h/.506),
                 choice(terrace),choice(zincs),-.059,style=choice(['front','flat','flat','gable']),
                 bays=3,chimneys=1)
for i in range(13):
    x = 17.927+i*3.04
    island.house(x,8.957+uniform(-.121,.224),.623,2.879,3.826,uniform(3.267,5.791),7,
                 choice(terrace),choice(zincs),.117,style='flat',bays=5,chimneys=0)


# KPN's sharply leaning screen, with the white diagonal prop and a scatter
# of green pixels, fronts the dock between the quay and De Rotterdam.
surface('KPN matrix','96da5a',.27,.29,glow=1.36)
kpn = city_parts()
dot = 'KPN matrix'
for i in range(18):
    z = i*.295
    v = -.149*z
    kpn.block(0,v,z+.131,2.942,2.773,.266,'Aqua')
    kpn.block(0,v,z+.288,2.981,2.791,.047,'Haven')
    for j in range(12):
        u = (j-5.5)*.245
        if (abs((j-5.5)**2*.711+(i-9)**2-17)<6.1 or (i-9)**2+(j-5.5)**2<3.4):
            kpn.block(u,v-1.401,z+.163,.113,.037,.106,dot)
for u in [-1,1]:
    kpn.tube((u*1.461,-1.415,.027),(u*1.461,-2.169,5.34),.078,steel,n=5)
kpn.tube((0,-4.291,0),(0,-2.056,3.853),.146,steel,.102,n=7)
kpn.block(0,-.74,5.368,3.12,2.94,.178,shadow)
kpn.draw('KPN • Kop van Zuid',10.877,8.265,quay_level,-.312)
skyline('New Orleans',15.619,3.417,.622,3.378,4.29,9.638,31,.167,.039,('b8a993','Aqua'),3)
skyline('Montevideo',19.371,-.661,.634,4.614,5.026,10.936,31,.319,.038,(brick,'Aqua'),2)
skyline('Montevideo',23.814,.347,.638,3.161,4.121,5.317,15,.319,.038,(steel,'Haven'),3)
m = city_parts()
m.vertical(0,0,11.481,12.287,.057,steel,n=6)
for sign in [-1,1]:
    m.vertical(.387*sign,0,12.138,12.973,.061,white,n=5)
    m.tube((.387*sign,0,12.973),(0,0,12.367),.067,white,n=5)
m.draw('Montevideo • M',19.371,-.661,0,.319)

# The red double portal comes over Noordereiland to the left. Small
# fragments of trusswork remain visible between the white stays.
verm = 'cc3219'
red_origin = -32.826,6.392
red_axis = .508
willem = city_parts()
willem.block(0,0,1.688,45.21,2.467,.328,verm)
willem.block(0,0,1.852,45.21,1.867,.026,asphalt)
for y in (-1.166,1.166):
    willem.block(0,y,1.912,45.21,.076,.157,verm)
    for sign in (-1,1):
        for i in range(5):
            u = sign*(12.329+9.76-.934*i)
            willem.block(u,y,1.918,.153,.149,.174,verm)
for x in [-12.329,12.329]:
    willem.block(x,0,.669,1.823,2.662,1.762,concrete)
    for z in [5.162,5.589,5.997]:
        willem.block(x,0,z,.496,2.913,.322,verm)
    for y in [-1.166,1.166]:
        willem.block(x,y,3.761,.611,.454,4.811,verm)
        for u in [-1,1]:
            for i in range(5):
                willem.tube((x,y,5.928-i*.197),(x+u*(9.76-.934*i),y,1.804),.038,verm,n=4)
        for z in [5.162,5.589]:
            willem.tube((x,y,z),(x,-y,z+.428),.065,verm,n=4)
# The outer stays land on the edge girders, before either descent.
for start,stop in [(-22.605,-46.3),(22.605,32.04)]:
    levels = [(start,1.865),(stop,.659)]
    rings(willem,[[(x,y,h-z) for y,z in [(-1.233,.301),(1.233,.301),
                    (1.233,.014),(-1.233,.014)]] for x,h in sorted(levels)],verm)
    willem.add([(x,y,h) for x,h in levels for y in (-.934,.934)],
               [(0,2,3,1) if start>0 else (1,3,2,0)],asphalt)
    for t in ((0,.34,.68,1.) if start<0 else (0,.5,1.)):
        x = start+t*(stop-start)
        h = 1.865-1.206*t
        willem.block(x,0,(h-.474)/2,.614,2.173,h-.084,concrete)
    for y in (-1.166,1.166):
        willem.tube((start,y,1.931),(stop,y,.725),.073,verm,n=5)
willem.draw('Willemsbrug',*red_origin,0,red_axis)


def on_approach(x,d):
    # Reserve both bridge openings in the lines of street trees.
    return any(abs((d-v)*cos(a)-(x-u)*sin(a)) < width
               for (u,v),a,width in [(toe,axis,2.28),(red_origin,red_axis,1.92)])


for i in range(32):
    x = -49.148+i*2.273
    if x< -9.64 or x> -2.687:
        h = uniform(1.372,2.124)
        if not on_approach(x,21.894):
            city_tree(x,21.894,quay_level,h,1.49)
for i in range(14):
    x = 11.417+i*1.859
    if i%4!=2:
        h = uniform(1.547,2.611)
        if x>18.3:
            city_tree(x,5.827,quay_level,h,1.247)

group('19  •  De Boompjes')
front = [(72.,-24.56),(43.,-23.414),(31.733,-19.413),(20.481,-18.476),
         (13.415,-20.317),(-.133,-23.817),(-11.419,-24.486),(-23.411,-23.993),
         (-33.831,-20.712),(-38.569,-16.628),(-43.218,-14.317),(-81.411,-14.669)]
precinct = front+[(-83.,-156.),(76.,-156.)]
shoreline = city_parts()
shoreline.add([(x,d,quay_level) for x,d in precinct],[tuple(range(len(precinct)))],concrete)
shoreline.draw('Road bed',0,0,0)
facings = city_parts()
rings(facings,[[(x,d,z) for x,d in precinct] for z in [-.69,quay_level]],'stone',caps=False)
facings.draw('Boompjes • kademuur',0,0,0)
def miter(i):
    """Horizontal section of the quay, cut on the bisector of each bend."""
    if i==0 or i==len(front)-1:
        return 0.
    p,q,r = front[i-1:i+2]
    turn = atan2(r[1]-q[1],r[0]-q[0])-atan2(q[1]-p[1],q[0]-p[0])
    return sin(turn)/(1+cos(turn))


for edge,(a,b) in enumerate(zip(front,front[1:])):
    angle = atan2(b[1]-a[1],b[0]-a[0])
    length = hypot(b[0]-a[0],b[1]-a[1])
    line = city_parts()
    paving = city_parts()
    for low,high,level,finish in [(-.11,.322,.729,tufa),(.322,2.966,.702,walk)]:
        # Use the same joint at both ends of a slab. The brick walk is
        # continuous around the bends, without dark overlapping triangles.
        left,right = miter(edge),miter(edge+1)
        rings(paving,[[(left*low,low,h),(length-right*low,low,h),
                       (length-right*high,high,h),(left*high,high,h)]
                      for h in (.633,level)],finish)
    paving.draw('Boompjes • walk',*a,0,angle)
    line.block(length*.5,.206,.884,length,.041,.046,bronze)
    for i in range(round(length/.372)):
        u = (i+.5)*length/round(length/.372)
        line.vertical(u,.206,.631,.893,.017,bronze,n=4)
    for i in range(round(length/2.016)):
        u = (i+.5)*length/round(length/2.016)
        if -37<a[0]-u<40 and (i+2)%5:
            x,d = rotate(*a,angle,u,2.277+uniform(-.178,.143))
            h = uniform(1.649,3.411)
            # Leave a viewing terrace on the bend opposite the hotel.
            if .18<x<9.61:
                city_planter(x,d,.704,1.48,.419,.331,brick,angle)
                city_lamp(x,d-.593,.704,1.31,'modern',power=1.743)
            elif not on_approach(x,d):
                city_tree(x,d,.7,h,1.36,well=True)
        elif i%2==0:
            x,d = rotate(*a,angle,u,1.611)
            if not on_approach(x,d):
                city_lamp(x,d,.701,1.209,'modern',power=1.677)
    line.draw('Boompjes • promenade',*a,0,angle)


group('20  •  Watertaxi steiger en het terras')
clothing = ['255876','ede1bc','162a4c','6e2d3e','c75525','8e9eb5','485e59','e4a032']
guests = []
for j in range(7):
    u,v = rotate(*hotel,facade,-2.134+j*.744,-2.872)
    if j in (1,3,6):
        city_planter(u,v,quay_level,.588,.201,.153,'timber',facade)
    else:
        guests.append((u,v,quay_level,choice([1,2])))
for x,y in [(2.458,-1.043),(2.772,1.421),(3.668,5.366),(5.351,2.717),
            (10.614,-3.113),(12.687,-2.671),(15.914,-3.971),(22.416,-3.483)]:
    city_tree(x,y,quay_level,uniform(1.41,2.239),1.512,well=True)
    guests.append((x+.407,y-.157,quay_level,2))
for x,y in [(2.981,-2.888),(1.959,-.077),(3.281,3.751),
            (6.147,-3.737),(9.924,-4.197),(13.644,-4.649),(16.531,-4.933),
            (.68,16.094),(-4.571,18.41),(-11.838,19.844)]:
    city_lamp(x,y,quay_level,.987,'modern',power=1.56)
for x,y in [(5.566,-3.337),(7.451,-3.233),(9.621,-3.684),
            (13.761,-3.155),(3.327,-1.528),(3.312,1.559)]:
    guests.append((x+.365,y-.154,quay_level,2))
    table = city_parts()
    table.vertical(0,0,0,.679,.017,bronze,n=5)
    table.vertical(0,0,.121,.152,.211,'timber',n=8)
    for i in range(12):
        a = i*tau/12
        ribs = [[(r*cos(q),r*sin(q),h) for q in (a,a+tau/12)]
                for h,r in [(.487,.571),(.556,.581),(.651,.297),(.687,.036)]]
        for low,high in zip(ribs,ribs[1:]):
            table.add([*low,*reversed(high)],[(0,1,2,3)],tufa if i%2 else 'b62d24')
        if i%3==0:
            table.block(.265*cos(a),.265*sin(a),.061,.129,.129,.123,'timber')
    table.draw('Hotel New York • parasol',x,y,quay_level,.09)
for j in range(21):
    x = -21.91+j*1.691
    guests.append((*crossing(x,-1.317,deck+.0475),choice([1,2])))
strollers('Op de kade',2253,guests,clothing,.241)

station = city_parts()
station.block(0,0,.091,1.324,4.292,.284,bronze)
station.block(0,0,.284,1.313,4.398,.105,'timber')
station.block(0,.61,.682,.783,1.717,.71,taxi)
station.block(0,.61,.893,.802,1.741,.264,glass)
station.block(0,.61,1.112,1.191,2.011,.189,taxi)
for sign in [-1,1]:
    for y in [-1.899,1.98]:
        station.vertical(sign*.629,y,-.168,.791,.077,bronze,n=7)
        station.vertical(sign*.629,y,.791,.974,.087,tufa,.026,n=7)
station.draw('Watertaxi • ponton',1.518,3.624,0,-.099)
ramp = city_parts()
ramp.add([(-.15,-.39,.32),(1.141,-.39,.682),(1.141,.39,.682),(-.15,.39,.32)],[(0,1,2,3)],steel)
for sign in [-1,1]:
    ramp.tube((-.15,.382*sign,.55),(1.141,.382*sign,.912),.024,white,n=5)
    for i in range(5):
        h = .319+i*.092
        ramp.vertical(-.15+i*.322,.382*sign,h,h+.234,.017,white,n=4)
ramp.draw('Ponton • toegangsbrug',1.663,2.317,0)
for x,y in [(-6.231,2.116),(-1.247,5.863),(-13.632,1.413),(-31.73,4.714)]:
    p = city_parts()
    p.vertical(0,0,-.22,.441,.11,red if x<-4 else green,.048,n=6)
    p.block(0,0,.299,.161,.178,.082,tufa)
    p.draw('Markering',x,y,0)


group('21  •  Maasboulevard')
# At this height the waterfront path, cycle lanes and two carriageways
# read in turn. The next few blocks come forward when the chart is hidden.
bearing = -.112
origin = 0,-34.128
street = city_parts()
surface('Fietspad','cd6552',.62,texture=('7c3c38',(7.461,5.268,12.),.013))
surface('Lawn','94ad50',.724,texture=('315c36',(4.667,3.847,1.776),.029))
street.block(0,0,.68,107.,9.043,.114,concrete)
street.block(0,0,.741,107.,1.077,.061,'Lawn')
for u in [-1,1]:
    street.block(0,u*2.092,.749,107.,2.731,.041,asphalt)
    street.block(0,u*3.871,.753,107.,.652,.054,'Fietspad')
    street.block(0,u*2.291,.763,107.,.041,.027,white)
    for i in range(-48,49):
        street.block(i+.372,u*1.396,.767,.468,.031,.034,tufa)
        street.block(i+.239,u*2.885,.767,.367,.025,.034,tufa)
    for j in range(-3,4):
        x = 11.714*j
        for p in range(8):
            street.block(x+(p-3.5)*.161,u*2.092,.769,.076,2.416,.039,tufa)
        if u > 0:
            street.block(x,0,.771,1.247,.989,.032,walk)
street.draw('Ground cover • fietspad',*origin,0,bearing)

for j in range(-14,15):
    if not j%4:
        continue
    x = 2.93*j
    u,v = rotate(*origin,bearing,x,0)
    city_tree(u,v,.771,uniform(1.291,2.111),1.34,well=True)
    if j%2:
        city_lamp(*rotate(*origin,bearing,x+1.369,.311),.776,1.461,'modern',
                  power=2.411 if abs(x)<25 else 0)
    for sign in [-1,1]:
        if summer.random()<.673:
            for y in [1.048,1.898,2.621]:
                if summer.random()<.634:
                    saloon('Boompjes',*rotate(*origin,bearing,x+uniform(-.81,.61),y*sign),
                           .771,uniform(.691,.944),bearing+(pi if sign==1 else 0),
                           choice(['f2e9dc','b94833','314466','4d5b64','6a998c','1c2836']))
walkers = []
for j in range(-23,24):
    x = j*1.558
    v = 5.66+uniform(-.158,.23)
    u,d = rotate(*origin,bearing,x,v)
    if j%2 and -31.71<u<26.41:
        if x<0 or j%4==1:
            # Follow the river on the raised, mitred paving. Leave room
            # between the handrail and both rows of lights and trees.
            a,b = next((a,b) for a,b in zip(front,front[1:]) if b[0]<=x<=a[0])
            angle = atan2(b[1]-a[1],b[0]-a[0])
            u,d = rotate(*a,angle,(x-a[0])/cos(angle),.98+.49*(v-5.66))
            z = .702
        else:
            z = quay_level
        walkers.append((u,d,z,choice([1,2,2,3])))
    if j%3==0 and j%15:
        city_planter(*rotate(*origin,bearing,x,4.857),quay_level,.941,.421,.316,brick,bearing)

# The quay fans out to the east. A series of low gardens fills the
# widening strip, with a clear path from each crossing to the river.
grove = Random(541)
for j,(v,half,length) in enumerate([(7.44,.691,6.879),(9.038,1.467,8.231),(9.823,1.702,8.221)]):
    u = (j+.5)*11.714
    bed = city_parts()
    bed.block(0,0,.057,length,2*half,.139,concrete)
    bed.block(0,0,.122,length-.216,2*half-.219,.061,'Lawn')
    for sign in (-1,1):
        bed.block(.5*sign*(length-.101),0,.145,.101,2*half,.037,tufa)
        bed.block(0,sign*(half-.048),.145,length-.202,.096,.037,tufa)
        # Slatted seats on the two sides facing the water and the lamps.
        for side in (-1,1):
            x = side*length*.266
            for dx in (-.41,.41):
                bed.block(x+dx,sign*(half+.13),.061,.066,.213,.129,bronze)
            for k in range(3):
                bed.block(x,sign*(half+.053+.08*k),.137,1.117,.067,.036,'timber')
    bed.draw('Boompjes • plantsoen',*rotate(*origin,bearing,u,v),quay_level,bearing)
    for i in (-1,0,1):
        x = u+i*length*.312
        y = v+half*grove.uniform(-.34,.34)
        city_tree(*rotate(*origin,bearing,x,y),quay_level+.149,grove.uniform(1.562,2.619),1.299)
    for side in (-1,1):
        walkers.append((*rotate(*origin,bearing,u+side*1.847,v+half+.937),quay_level,2))
    walkers.append((*rotate(*origin,bearing,u-5.857,v-.211),quay_level,3))
strollers('Wandelaars',1413,walkers,clothing,.313)

# Port warehouses converted to apartments. Raised skylights, stepped end
# parapets, a rooftop water tank and iron hoisting beams above each lane.
clay = []
for tone,shade in [('b45b3e','893529'),('b77857','9f5238'),('994432','7c3428'),
                   ('aa6754','8b4e3f'),('edd4af','ceaf8c'),('9a483e','742827'),('aa705a','864231')]:
    name = 'Waalsteen '+tone
    wall = city_bond(surface(name,tone,.72,texture=(shade,(1.273,2.46,3.184),.006)))
    brickwork = next(n for n in wall.node_tree.nodes if n.type=='TEX_BRICK')
    brickwork.inputs['Brick Width'].default_value = .203
    brickwork.inputs['Row Height'].default_value = .084
    brickwork.inputs['Mortar Size'].default_value = .003
    clay.append(name)
for j in range(6):
    depth = -20.217-j*12.418
    h = 5.324 if j else 3.683
    wh = District('Wijnhaven',418+j,0,roof_course=.098)
    for i in range(-12,13):
        x = 3.318*i+[0.,1.349,-1.732][j%3]
        if (i+2)%6==0 or (-6.<x<8.5 and j==0):
            continue
        height = h*uniform(.691,1.084)
        levels = max(3,round(height/.709))
        ux,vy = rotate(*origin,bearing,x,depth+uniform(-.363,.259))
        if vy< -104:
            continue
        face = bearing
        gable = (i+2*j)%7 in (0,1,3,4)
        rise = uniform(.832,1.263)
        stone = choice(clay)
        wh.house(ux,vy,quay_level,3.216,6.541,height,levels,stone,
                 choice(['zinc','tile','slate','redtile','6e727a']),face,
                 style='front' if gable else 'terrace',bays=4,
                 rise=rise,chimneys=1+(i+j)%3,roof_detail=True)
        b = city_parts()
        if gable:
            for s in [-1,1]:
                b.tube((s*1.601,-3.301,height),(0,-3.301,height+rise+.038),.043,tufa,n=4)
                for level in range(1,levels):
                    b.block(s*1.561,-3.316,height*level/levels,.166,.132,.17,tufa)
            b.block(0,-3.447,height+.704,.081,.692,.096,'iron')
            b.block(0,-3.458,height+.771,.247,.792,.077,'zinc')
            b.vertical(0,-3.697,height+.327,height+.687,.017,'iron',n=4)
            # Set the roof lights flush with the actual rafters. The
            # chimney stacks occupy the clear strip behind the middle bay.
            s = height/levels
            eave = 1.608+.047*s
            b.block(0,0,height+rise+.017,.085,6.648,.074,'zinc')
            for side in [-1,1]:
                for y in (-2.141,-.601,2.035):
                    corners = [(side*x,y+v,height+.008*s+(1-x/eave)*rise+.019)
                               for x,v in [(.53,-.216),(1.24,-.216),(1.24,.216),(.53,.216)]]
                    b.add(corners,[(0,1,2,3) if side>0 else (3,2,1,0)],'506682')
                    for a,c in zip(corners,corners[1:]+corners[:1]):
                        b.tube(a,c,.024,'zinc',n=4)
        else:
            for level in range(levels):
                b.block(0,-3.344,height*(level+.03)/levels,3.251,.121,.081,tufa)
            b.block(-.632,-1.711,height+.077,.426,.436,.089,'zinc')
            b.vertical(-.632,-1.711,height+.099,height+.629,.173,'timber',n=9)
            for z in (.19,.547):
                b.vertical(-.632,-1.711,height+z,height+z+.033,.18,'iron',n=9)
            b.vertical(-.632,-1.711,height+.613,height+.714,.184,'zinc',.036,n=9)
        b.draw('Spanten • Wijnhaven',ux,vy,quay_level,face)
    walkways = city_parts()
    vx,vy = rotate(*origin,bearing,0,depth-5.944)
    walkways.block(0,0,.661,89.,4.436,.032,walk)
    walkways.block(0,0,.693,89.,2.18,.035,asphalt)
    walkways.draw('Ground cover • Wijnhaven',vx,vy,0,bearing)
    for i in range(-9,10):
        if j and i%3==0:
            continue
        city_tree(*rotate(vx,vy,bearing,3.772*i,1.546),.675,uniform(2.21,4.219),1.249)
square = city_parts()
square.block(1.297,-19.678,.667,11.412,10.628,.034,'Lawn')
square.block(1.31,-19.678,.703,1.326,11.481,.036,walk)
square.block(1.297,-19.79,.709,11.492,1.639,.053,walk)
square.draw('Ground cover • park',*origin,0,bearing)
for u in [-1,1]:
    for i in range(4):
        for d in [-17.19,-22.58]:
            x = 1.31+u*(1.621+i*.988)
            city_tree(*rotate(*origin,bearing,x,d+uniform(-1.151,1.341)),.681,
                      uniform(2.763,4.311),1.26)


# A low excursion boat, with an open afterdeck and the wheelhouse above
# the glazed salon. Its white side catches a long streak of reflected sun.
def spido(x,d,a,length):
    cabin = city_parts()
    def sheer(u):
        return [(-3.604,-.612,u),(-3.312,-.714,u),(.969,-.714,u),(2.671,-.583,u),
                (3.579,-.279,u+.097),(3.793,0,u+.139),(3.579,.279,u+.097),
                (2.671,.583,u),(.969,.714,u),(-3.312,.714,u),(-3.604,.612,u)]
    rings(cabin,[sheer(-.196),sheer(.202)],bronze)
    rings(cabin,[sheer(.194),sheer(.309)],white)
    cabin.block(-.253,0,.397,6.178,1.327,.211,white)
    cabin.block(-.147,0,.601,5.371,1.261,.337,'205279')
    cabin.block(-.156,0,.794,5.551,1.311,.113,white)
    cabin.block(.734,0,.85,3.137,1.187,.163,white)
    cabin.block(1.147,0,1.027,2.232,1.101,.343,glass)
    cabin.block(1.184,0,1.221,2.396,1.179,.064,white)
    for u in [-1,1]:
        for j in range(14):
            cabin.block(-2.641+j*.38,u*.644,.616,.023,.042,.364,white)
            if j%4==1:
                cabin.block(-2.471+j*.38,u*.639,.617,.214,.022,.237,'honey')
        for j in range(8):
            cabin.block(.146+j*.279,u*.56,1.067,.029,.041,.331,white)
        for j in range(8):
            cabin.vertical(-2.97+j*.311,u*.619,.851,1.021,.016,white,n=4)
        cabin.block(-1.899,u*.619,1.017,2.213,.031,.033,white)
        for j in range(6):
            cabin.tube((-3.238+.916*j,.697*u,.173),(-3.178+.916*j,.697*u,.36),.063,bronze,n=5)
    cabin.vertical(1.596,0,1.239,1.919,.021,steel,n=6)
    cabin.vertical(1.596,0,1.916,1.981,.046,'opal',n=6)
    cabin.block(1.596,0,1.546,.079,.42,.064,white)
    h = cabin.draw('Rondvaart',x,d,0,a)
    h.scale *= length/7.4


spido(-8.517,-8.433,.198,5.784)
wake(-8.517,-8.433,.198,5.784,1.113,717)
finish_frames()
spido(28.117,-10.305,pi+.213,5.912)
for j in range(11):
    x = 15.94+j*2.049
    city_lamp(x,-4.773+(x-17.141)*.169,.681,1.239,'modern',power=1.41)
    if j%3:
        y = -3.686+(x-17.141)*.17
        h = uniform(1.611,2.641)
        if j>2:
            city_tree(x,y,quay_level,h,1.429,well=True)
        city_planter(x-.574,y-.811,quay_level,.697,.275,.177,brick,.19)
for j in range(26):
    u = -39.71+3.12*j
    v = -13.678 if -31.5<u< -15. else -10.227
    x,y = rotate(*origin,bearing,u,v)
    if j%6:
        city_tree(x,y,quay_level,uniform(2.634,4.451),1.321,well=True)
    if j%3==1:
        city_lamp(*rotate(*origin,bearing,u-1.714,v),quay_level,1.46,'modern',power=1.471)
for i in range(3):
    skyline('Wijnhaven • pakhuis',-28.782+i*4.18,-40.392,.628,3.512,4.782,4.7+i*.518,
            8,-.131,.022,('ce815e','Langs de Maas'),1)
for u,v,ht,aim,watts in [(2.914,15.862,1.671,6.619,3.323),(3.774,-2.926,1.919,2.312,3.171),
                          (11.31,12.793,1.518,4.919,5.611),(13.214,-1.936,1.113,4.315,4.847),
                          (-10.421,16.712,1.27,3.173,5.426),(-15.112,15.676,1.18,4.971,4.517)]:
    lamp('Maas • wandlicht',xyz(u,v,ht),watts,.867,'ffd0a4',xyz(u,v+2.824,aim))

